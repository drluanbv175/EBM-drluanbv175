#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tham_dinh_bay_buoc.py — cổng của mọi kết luận, khuyến nghị do ĐIỀU PHỐI TỔNG hệ chứng cứ đưa ra (bác sĩ 27/12/2026: «Điều phối
tổng khi đưa ra bất kỳ kết luận hoặc khuyến nghị nào, phải thực hiện quy trình thẩm định độc lập gồm: xác định vấn đề, kiểm chứng
dữ liệu, đánh giá chất lượng bằng chứng, phản biện giả thuyết, phân tích các phương án thay thế, nhận diện rủi ro và kiểm tra tính
nhất quán của lập luận. Chỉ đề xuất giải pháp sau khi đã so sánh các phương án theo tiêu chí khách quan […]»).

Mỗi kết luận là một HỒ SƠ JSON đủ bảy bước. Cổng từ chối khi:
  thiếu một bước · số liệu không có lệnh hay nguồn, hoặc đo quá 7 ngày · bằng chứng không nêu chất lượng, hoặc nguồn đã rút
  người phản biện cũng là người soạn · dưới hai phương án, không có «giữ nguyên» · dưới ba tiêu chí, không có tiêu chí an toàn
  bảng so sánh thiếu ô · chọn phương án thua ở mọi tiêu chí hoặc không an toàn · còn mâu thuẫn chưa giải quyết
  nói «chắc cao» khi còn điều chưa đo hay chưa kiểm rút bài · tự quyết loại việc bác sĩ còn giữ
Cổng kiểm hồ sơ có đủ và khớp nhau, KHÔNG chứng minh nội dung đúng. Hồ sơ đạt được ghi dưới tên điều phối tổng, không bao giờ thành
lời bác sĩ.

  python3 tools/tham_dinh_bay_buoc.py mau                      # in khuôn hồ sơ
  python3 tools/tham_dinh_bay_buoc.py kiem <hồ sơ.json> [--ghi] # kiểm; đạt và có --ghi thì vào sổ kết luận
  python3 tools/tham_dinh_bay_buoc.py so [--json]              # đọc sổ kết luận
Mã thoát: 0 đạt · 1 bị từ chối · 2 không đọc được. Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO = Path(__file__).resolve().parents[1]
SO = "state/ket-luan-dieu-phoi-tong.jsonl"
HAN_SO_LIEU = timedelta(days=7)
BUOC = {"van_de": "xác định vấn đề", "du_lieu": "kiểm chứng dữ liệu", "bang_chung": "đánh giá chất lượng bằng chứng", "phan_bien": "phản biện giả thuyết",
        "phuong_an": "phân tích các phương án thay thế", "rui_ro": "nhận diện rủi ro", "nhat_quan": "kiểm tra tính nhất quán của lập luận"}
CHAC = ("cao", "vừa", "thấp")
MAU: Dict[str, Any] = {
    "cau_hoi": "Câu hỏi phải trả lời, một câu", "loai": "xu_ly, hoặc mã thẩm quyền TQ-xx của việc", "nguoi_soan": "dieu-phoi-chung-cu",
    "van_de": {"mo_ta": "Chuyện gì đang sai hoặc chưa rõ", "muc_tieu": "Xong thì đạt được gì", "dieu_kien": "Giới hạn thực tế: thời gian, token, quyền"},
    "du_lieu": [{"noi_dung": "Điều đo được", "nguon": "lệnh đã chạy hoặc tệp đã đọc", "luc": "2026-12-27T18:00:00+07:00"}],
    "bang_chung": [{"nguon": "PMID, DOI, đường dẫn cơ quan ban hành, hoặc phép đo của hệ", "chat_luong": "mạnh tới đâu, vì sao", "rut_bai": "ok | da_rut | chua_kiem | khong_ap_dung"}],
    "phan_bien": {"nguoi": "agent KHÁC người soạn", "gia_thuyet": "Điều đang tin", "phan_doi": "Lý do mạnh nhất để điều đó sai", "can_cu": "dựa vào đâu", "tra_loi": "vì sao vẫn giữ, hoặc đã sửa gì"},
    "phuong_an": [{"ma": "A", "ten": "Giữ nguyên", "giu_nguyen": True}, {"ma": "B", "ten": "Cách làm khác"}],
    "tieu_chi": [{"ma": "an_toan", "ten": "An toàn người bệnh"}, {"ma": "bang_chung", "ten": "Khớp bằng chứng"}, {"ma": "kha_thi", "ten": "Làm được trong điều kiện thật"}],
    "so_sanh": {"A": {"an_toan": {"diem": 1, "can_cu": "0 kém, 1 chấp nhận được, 2 tốt; null là chưa đo được"}}},
    "rui_ro": [{"rui_ro": "Điều có thể hỏng", "phong": "cách phòng", "dung_khi": "dấu hiệu phải dừng"}],
    "nhat_quan": {"da_doi_chieu": ["những chỗ đã so với kết luận này"], "mau_thuan": [{"mo_ta": "chỗ trái nhau", "giai_quyet": "xử lý thế nào"}]},
    "ket_luan": {"chon": "B", "noi_dung": "Kết luận, một tới ba câu", "do_chac": "cao | vừa | thấp", "tu_quyet": True, "dao_nguoc": "cách quay lại"},
}


def _chu(d: Any, *khoa: str) -> List[str]:
    """Những khoá phải có chữ thật mà đang trống."""
    return [k for k in khoa if not (isinstance(d, dict) and isinstance(d.get(k), str) and len(d[k].strip()) >= 3)]


def _ds(x: Any) -> List[Dict[str, Any]]:
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def kiem(h: Any, uq: Dict[str, Any], bay_gio: Optional[datetime] = None) -> List[str]:
    """Lý do từ chối hồ sơ. Rỗng = đạt."""
    if not isinstance(h, dict):
        return ["hồ sơ không phải một đối tượng JSON"]
    bg = bay_gio or datetime.now().astimezone()
    loi = [f"thiếu bước: {t}" for k, t in BUOC.items() if not h.get(k)]
    loi += [f"thiếu {k}" for k in _chu(h, "cau_hoi", "nguoi_soan", "loai")]
    loi += [f"xác định vấn đề: thiếu {k}" for k in _chu(h.get("van_de"), "mo_ta", "muc_tieu", "dieu_kien")]
    chua_chac = []
    for i, d in enumerate(_ds(h.get("du_lieu")), 1):
        loi += [f"dữ liệu {i}: thiếu {k}" for k in _chu(d, "noi_dung", "nguon")]
        try:
            luc = datetime.fromisoformat(str(d.get("luc")).replace("Z", "+00:00")).astimezone()
            if not -timedelta(hours=1) <= bg - luc <= HAN_SO_LIEU:
                loi.append(f"dữ liệu {i}: đo ngoài 7 ngày gần nhất, phải đo lại")
        except ValueError:
            loi.append(f"dữ liệu {i}: thiếu giờ đo")
    for i, d in enumerate(_ds(h.get("bang_chung")), 1):
        loi += [f"bằng chứng {i}: thiếu {k}" for k in _chu(d, "nguon", "chat_luong")]
        rb = d.get("rut_bai")
        if rb == "da_rut":
            loi.append(f"bằng chứng {i}: nguồn đã bị rút, không dùng làm căn cứ")
        elif rb == "chua_kiem":
            chua_chac.append(f"bằng chứng {i} chưa kiểm rút bài")
        elif rb not in ("ok", "khong_ap_dung"):
            loi.append(f"bằng chứng {i}: chưa nói đã kiểm rút bài hay chưa")
    pb = h.get("phan_bien")
    loi += [f"phản biện: thiếu {k}" for k in _chu(pb, "nguoi", "gia_thuyet", "phan_doi", "can_cu", "tra_loi")]
    if isinstance(pb, dict) and str(pb.get("nguoi")).strip().lower() == str(h.get("nguoi_soan")).strip().lower():
        loi.append("phản biện: người soạn tự phản biện, không độc lập")
    kl = h.get("ket_luan") if isinstance(h.get("ket_luan"), dict) else {}
    loi += _kiem_so_sanh(h, kl, chua_chac)
    for i, d in enumerate(_ds(h.get("rui_ro")), 1):
        loi += [f"rủi ro {i}: thiếu {k}" for k in _chu(d, "rui_ro", "phong", "dung_khi")]
    nq = h.get("nhat_quan") if isinstance(h.get("nhat_quan"), dict) else {}
    if not nq.get("da_doi_chieu"):
        loi.append("nhất quán: chưa nêu đã đối chiếu với gì")
    if not isinstance(nq.get("mau_thuan"), list):
        loi.append("nhất quán: chưa nói có mâu thuẫn hay không (không có thì để danh sách rỗng)")
    loi += [f"nhất quán: mâu thuẫn {i} chưa giải quyết" for i, d in enumerate(_ds(nq.get("mau_thuan")), 1) if _chu(d, "mo_ta", "giai_quyet")]
    loi += [f"kết luận: thiếu {k}" for k in _chu(kl, "noi_dung", "dao_nguoc")]
    if kl.get("do_chac") not in CHAC:
        loi.append("kết luận: độ chắc phải là cao, vừa hoặc thấp")
    elif kl["do_chac"] == "cao" and chua_chac:
        loi.append("kết luận: không được nói chắc cao khi " + "; ".join(chua_chac))
    loai = h.get("loai")
    if not isinstance(kl.get("tu_quyet"), bool):
        loi.append("kết luận: chưa nói tự quyết hay chờ bác sĩ xác thực")
    elif kl["tu_quyet"] and loai != "xu_ly" and loai not in uq["tu_quyet"]:
        loi.append(f"kết luận: loại {loai} do bác sĩ xác thực, điều phối tổng không tự quyết")
    return loi


def _kiem_so_sanh(h: Dict[str, Any], kl: Dict[str, Any], chua_chac: List[str]) -> List[str]:
    pa, tc = [p for p in _ds(h.get("phuong_an")) if p.get("ma")], [t for t in _ds(h.get("tieu_chi")) if t.get("ma")]
    mp, mt = [str(p["ma"]) for p in pa], [str(t["ma"]) for t in tc]
    loi = []
    if len(set(mp)) < 2 or len(set(mp)) != len(mp):
        loi.append("phương án: cần ít nhất hai phương án khác nhau")
    if not any(p.get("giu_nguyen") is True for p in pa):
        loi.append("phương án: thiếu phương án giữ nguyên để so")
    if len(set(mt)) < 3 or "an_toan" not in mt:
        loi.append("tiêu chí: cần ít nhất ba tiêu chí, trong đó có an_toan")
    ss = h.get("so_sanh") if isinstance(h.get("so_sanh"), dict) else {}
    diem: Dict[str, Dict[str, Optional[int]]] = {}
    for p in mp:
        for t in mt:
            o = (ss.get(p) or {}).get(t) if isinstance(ss.get(p), dict) else None
            if not isinstance(o, dict) or "diem" not in o or o["diem"] not in (0, 1, 2, None) or isinstance(o["diem"], bool) or _chu(o, "can_cu"):
                loi.append(f"so sánh: ô {p} × {t} thiếu điểm (0, 1, 2, null) hoặc căn cứ")
                continue
            diem.setdefault(p, {})[t] = o["diem"]
            if o["diem"] is None:
                chua_chac.append(f"tiêu chí {t} của phương án {p} chưa đo được")
    c = str(kl.get("chon"))
    if c not in mp:
        return [*loi, "kết luận: phương án chọn không nằm trong các phương án đã so"]
    if loi:
        return loi
    if not diem[c].get("an_toan"):
        loi.append("kết luận: phương án chọn không an toàn hoặc chưa đo được độ an toàn")
    for p in mp:
        cap = [(diem[p][t], diem[c][t]) for t in mt]
        if p != c and all(a is not None and b is not None and a >= b for a, b in cap) and any(a > b for a, b in cap):
            loi.append(f"kết luận: phương án {p} không kém ở tiêu chí nào và hơn phương án {c} đã chọn")
    return loi


def ghi_so(h: Dict[str, Any], goc: Path, bay_gio: Optional[datetime] = None) -> Dict[str, Any]:
    """Nối một dòng vào sổ kết luận, dưới tên điều phối tổng. Hồ sơ y hệt đã có thì trả dòng cũ."""
    bam = hashlib.sha256(json.dumps(h, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    for d in doc_so(goc):
        if d.get("ma") == bam:
            return d
    kl = h["ket_luan"]
    d = {"ma": bam, "luc": (bay_gio or datetime.now().astimezone()).isoformat(timespec="seconds"), "nguoi_quyet": "Điều phối tổng hệ chứng cứ",
         "cau_hoi": h["cau_hoi"], "ket_luan": kl["noi_dung"], "do_chac": kl["do_chac"], "tu_quyet": kl["tu_quyet"], "loai": h["loai"],
         "phan_bien": h["phan_bien"]["nguoi"], "so_phuong_an": len(h["phuong_an"]), "ho_so": h}
    p = goc / SO
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")
    return d


def doc_so(goc: Path) -> List[Dict[str, Any]]:
    try:
        dong = (goc / SO).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    ra = []
    for x in dong:
        try:
            d = json.loads(x)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("ma"):
            ra.append(d)
    return ra


def main(argv: Optional[List[str]] = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Cổng thẩm định bảy bước cho kết luận của điều phối tổng hệ chứng cứ.")
    con = ap.add_subparsers(dest="lenh", required=True)
    con.add_parser("mau")
    k = con.add_parser("kiem")
    k.add_argument("tep", type=Path)
    k.add_argument("--ghi", action="store_true")
    s = con.add_parser("so")
    s.add_argument("--json", action="store_true")
    for c in (k, s):
        c.add_argument("--goc", type=Path, default=REPO)
    a = ap.parse_args(argv)
    if a.lenh == "mau":
        print(json.dumps(MAU, ensure_ascii=False, indent=1))
        return 0
    if a.lenh == "so":
        ds = doc_so(a.goc)
        print(json.dumps(ds, ensure_ascii=False, indent=1) if a.json else "\n".join(
            f"{d['luc'][:16].replace('T', ' ')} [{d['ma']}] {d['cau_hoi']} → {d['ket_luan']} (chắc {d['do_chac']}, {'tự quyết' if d['tu_quyet'] else 'chờ bác sĩ xác thực'})"
            for d in ds) or "Sổ chưa có kết luận nào.")
        return 0
    try:
        h = json.loads(a.tep.read_text(encoding="utf-8"))
        uq = json.loads((REPO / "sync" / "hien-chuong-chung-cu.json").read_text(encoding="utf-8"))["uy_quyen"]
    except (OSError, ValueError, KeyError) as e:
        print(f"⚪ Không đọc được: {e}")
        return 2
    loi = kiem(h, uq)
    if loi:
        print("🔴 TỪ CHỐI, chưa được gọi là kết luận:\n" + "\n".join("  - " + x for x in loi))
        return 1
    print("🟢 Hồ sơ đủ bảy bước." + (f" Đã ghi sổ, mã {ghi_so(h, a.goc)['ma']}." if a.ghi else " Chưa ghi sổ (thêm --ghi).") + " Cần bác sĩ kiểm chứng.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
