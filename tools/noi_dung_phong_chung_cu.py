#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""noi_dung_phong_chung_cu.py — NỘI DUNG thật đang nằm ở từng phòng của hệ chứng cứ (bác sĩ 28/12/2026: «Bản đồ phải thể hiện một cách
chi tiết các vấn đề và nội dung;Giao việc trực tiếp trên bản đồ»).

Mỗi phòng một danh sách hồ sơ gọi bằng TÊN: vấn đề nào có bài mới và bài gì, cảnh báo thuốc nào chạm vấn đề nào, nghiên cứu nào bị ghi
khác nhau, thẻ tuần nào chưa có quyết định, câu hỏi nào sổ trả chưa đúng. CHỈ ĐỌC ảnh chụp `state/` và gói tuần; không đổi quyết định.
Ảnh chụp vắng hay hỏng ⇒ phòng đó `None` («chưa đọc được»), không bao giờ là danh sách rỗng («không có gì»).

Một hồ sơ: `ten` · `chu` (một câu) · `chi` (các dòng chi tiết: chữ, và nơi mở `cd`/`muc` nếu có) · `lam` (câu giao việc).
  python3 tools/noi_dung_phong_chung_cu.py [--goc <cây chính>]     # in ra chữ
Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

QUYET = {"apply": "Nên áp dụng", "consider": "Cân nhắc từng người", "notyet": "Chưa nên làm"}
MUC = {"high": "tin cậy cao", "mod": "tin cậy vừa", "low": "tin cậy thấp", "vlow": "tin cậy rất thấp", "na": "nguồn không chấm mức GRADE"}
DOI_CHIEU = {"da_co": "đã đối chiếu, bảng có nói tới", "xong": "đã đối chiếu và bổ sung", "khong_lien_quan": "đã đối chiếu, không liên quan", "can_bo_sung": "bảng còn thiếu, phải bổ sung"}
MAT = {"toan_van": "toàn văn PDF", "ban_viet": "bản tiếng Việt", "endnote": "EndNote", "obsidian": "Obsidian", "hinh_anh": "hình ảnh"}
TRAN_CHI = 6  # số dòng chi tiết mang theo mỗi hồ sơ; phần dư nói rõ còn bao nhiêu

Ho = Dict[str, Any]


def _chu(x: Any) -> str:
    return re.sub(r"\s+", " ", str(x or "")).strip()


def _hoa(s: str) -> str:
    return s[:1].upper() + s[1:]


def _ngay(s: Any) -> str:
    m = re.match(r"(\d{4})-?(\d\d)-?(\d\d)", str(s or ""))
    return f"{m[3]}/{m[2]}/{m[1]}" if m else ""


def _json(p: Path) -> Any:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def ten_van_de(v: Dict[str, Any]) -> str:
    """Câu hỏi của vấn đề. Sổ độ phủ ghi trước 28/12/2026 cắt cụt ở ký tự 200, giữa chữ; ở đây lùi về chữ trọn."""
    h = _chu(v.get("hoi"))
    return h.rsplit(" ", 1)[0].rstrip(" ,;:") + "…" if len(str(v.get("hoi") or "")) == 200 and " " in h else h


def _ho(ten: str, chu: str, lam: str, chi: List[Dict[str, Any]], **them: Any) -> Ho:
    du = len(chi) - TRAN_CHI
    return {"ten": _chu(ten), "chu": _hoa(_chu(chu)), "lam": _chu(lam), "chi": chi[:TRAN_CHI] + ([{"chu": f"và {du} mục nữa"}] if du > 0 else []), **them}


class Kho:
    """Ảnh chụp dùng chung của một lượt: sổ độ phủ cho biết bảng nào thuộc vấn đề nào."""

    def __init__(self, goc: Path):
        self.goc, self.st = goc, goc / "state"
        s = _json(self.st / "so-do-phu-van-de.json")
        self.van_de: Optional[List[Dict[str, Any]]] = [v for v in s["van_de"] if isinstance(v, dict) and v.get("khoa")] if isinstance(s, dict) and isinstance(s.get("van_de"), list) else None
        self.theo_tep = {v.get("tep"): v for v in self.van_de or []}

    def mo(self, tep: Any, muc: Any = None) -> Dict[str, Any]:
        """Nơi mở của một bảng: khoá vấn đề, mã khuyến cáo. Bảng lạ ⇒ không có nơi mở."""
        v = self.theo_tep.get(tep)
        return {"cd": v["khoa"], **({"muc": muc} if muc else {})} if v else {}

    def ten(self, tep: Any) -> str:
        v = self.theo_tep.get(tep)
        return ten_van_de(v) if v else re.sub(r"^WebDashboard_|(_\d{8})?\.html$", "", str(tep or "")).replace("_", " ")


def quet(k: Kho) -> Optional[List[Ho]]:
    """Vấn đề có bài mới chưa đọc, nhiều bài nhất đứng trước."""
    h = _json(k.st / "hang-cho-ban-noi-tiep.json")
    if not isinstance(h, dict) or not isinstance(h.get("phieu"), list):
        return None
    ra = []
    for p in h["phieu"]:
        bai: Dict[str, Dict[str, Any]] = {}
        cham: Dict[str, str] = {}
        for kt in p.get("khoang_trong") or []:
            for u in kt.get("ung_vien") or []:
                bai.setdefault(str(u.get("pmid")), u)
                cham.setdefault(str(u.get("pmid")), _chu(kt.get("tieu_de_muc")))
        if not bai:
            continue
        chi = [{"chu": f"{_chu(u.get('tieu_de')).rstrip('.')} ({_chu(u.get('loai')) or 'chưa rõ loại'}, {u.get('nam')}, PMID {m})", "phu": f"có thể chạm: {cham[m]}" if cham[m] else ""} for m, u in bai.items()]
        ra.append(_ho(k.ten(p.get("dashboard")), f"{len(bai)} bài mới chưa đọc, chạm {len(p.get('khoang_trong') or [])} khuyến cáo",
                      f"Đọc {len(bai)} bài mới (PMID {', '.join(list(bai)[:12])}{' và các bài còn lại trong hàng chờ' if len(bai) > 12 else ''}), nói bài nào đúng câu hỏi và có làm đổi khuyến cáo không.", chi, so=len(bai), **k.mo(p.get("dashboard"))))
    return sorted(ra, key=lambda x: -x["so"])


def thuoc(k: Kho) -> Optional[List[Ho]]:
    """Cảnh báo của cơ quan quản lý chạm một khuyến cáo đang dùng; chưa đối chiếu đứng trước, rồi mới nhất."""
    c = _json(k.st / "canh-bao-thuoc-khuyen-cao.json")
    if not isinstance(c, dict) or not isinstance(c.get("canh_bao"), list):
        return None
    da: Dict[str, str] = {}
    try:
        for ln in (k.st / "canh-bao-thuoc-da-doi-chieu.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(ln)
                da[d["ma"]] = d.get("ket_luan")
            except (ValueError, KeyError, TypeError):
                continue
    except OSError:
        pass
    ra = []
    for x in c["canh_bao"]:
        dung = sorted((d for d in x.get("dung") or []), key=lambda d: d.get("decision") != "apply")
        if not dung:
            continue
        kl, bang = da.get(x.get("ma")), {}
        for d in dung:
            bang.setdefault(d.get("tep"), d)
        chi = [{"chu": k.ten(t), "phu": QUYET.get(d.get("decision"), ""), **k.mo(t, d.get("ma"))} for t, d in bang.items()]
        nc = ", ".join(_chu(n) for n in x.get("nguy_co") or [])
        ra.append(_ho(x.get("tieu_de"), _hoa(f"{_chu(x.get('co_quan'))}, {_ngay(x.get('ngay')) or 'không ghi ngày'}. Thuốc: {', '.join(_chu(t) for t in x.get('thuoc') or []) or 'chưa rõ'}{'. Nguy cơ: ' + nc if nc else ''}. Chạm {len(dung)} khuyến cáo ở {len(bang)} vấn đề, {DOI_CHIEU.get(kl, 'chưa đối chiếu')}"),
                      f"Đối chiếu cảnh báo này (mã {x.get('ma')}) với các khuyến cáo đang dùng thuốc, soạn câu bổ sung nếu bảng còn thiếu.", chi, ho=kl in (None, "can_bo_sung"), luc=str(x.get("ngay") or "")))
    ra.sort(key=lambda h: h["luc"], reverse=True)
    return sorted(ra, key=lambda h: not h["ho"])


def toan_van(k: Kho) -> Optional[List[Ho]]:
    """Bài mới đáng đọc mà kho chưa có toàn văn, gom theo vấn đề."""
    h = _json(k.st / "hang-cho-ban-noi-tiep.json")
    if k.van_de is None or not isinstance(h, dict) or not isinstance(h.get("phieu"), list):
        return None
    ra = [_ho(ten_van_de(v), "Mục Áp dụng còn nguồn chưa có toàn văn", "Tìm toàn văn cho nguồn của mục Áp dụng.", [], cd=v["khoa"], uu=0) for v in k.van_de if ((v.get("truc") or {}).get("toan_van") or {}).get("tt") == "thieu"]
    for p in h["phieu"]:
        bai = {str(u.get("pmid")): u for kt in p.get("khoang_trong") or [] for u in kt.get("ung_vien") or [] if u.get("toan_van") == "chua"}
        if bai:
            ra.append(_ho(k.ten(p.get("dashboard")), f"{len(bai)} bài mới chưa có toàn văn", f"Tìm bản toàn văn mở hợp lệ cho {len(bai)} bài (PMID {', '.join(list(bai)[:12])}), bài nào có thì đọc và trích con số.",
                          [{"chu": f"{_chu(u.get('tieu_de')).rstrip('.')} ({_chu(u.get('tap_chi'))}, {u.get('nam')}, PMID {m})"} for m, u in bai.items()], uu=1, so=len(bai), **k.mo(p.get("dashboard"))))
    return sorted(ra, key=lambda x: (x["uu"], -x.get("so", 0)))


def tham_dinh(k: Kho) -> Optional[List[Ho]]:
    """Một nghiên cứu, nhiều cách ghi: đặt cạnh nhau, không phán bên nào đúng."""
    n = _json(k.st / "nhat-quan-lien-bang.json")
    if not isinstance(n, dict) or not isinstance(n.get("lech"), list):
        return None
    ra = []
    for d in n["lech"]:
        muc = [m for m in d.get("muc") or [] if isinstance(m, dict)]
        if not muc:
            continue
        kh = [t for q, t in QUYET.items() if any(m.get("decision") == q for m in muc)]
        ra.append(_ho(muc[0].get("title"), f"{_chu(d.get('nguon'))}: {len(muc)} khuyến cáo ghi khác nhau" + (f" ({' · '.join(kh)})" if len(kh) > 1 else " về mức chứng cứ"),
                      f"Đặt cạnh các khuyến cáo cùng dẫn {_chu(d.get('nguon'))}, xem có cùng một câu hỏi không, rồi đề xuất một cách ghi thống nhất.",
                      [{"chu": k.ten(m.get("bang")), "phu": f"{QUYET.get(m.get('decision'), 'chưa rõ quyết định')}, {MUC.get(m.get('gradeLevel'), 'chưa rõ mức')}", **k.mo(m.get("bang"), m.get("id"))} for m in muc]))
    return ra


def rut_bai(k: Kho) -> Optional[List[Ho]]:
    """Nguồn của mục Áp dụng mang dấu đã rút."""
    b = _json(k.st / "doi-chieu-ba-noi.json")
    hang = ((b or {}).get("bang") or {}).get("hang") if isinstance(b, dict) else None
    if not isinstance(hang, list):
        return None
    return [_ho(h.get("tieu_de") or h.get("id"), f"{_chu(h.get('id'))} mang dấu đã rút mà còn làm nguồn của mục Áp dụng", f"Tìm nguồn còn đứng vững thay {_chu(h.get('id'))}, hoặc đề xuất gỡ khuyến cáo.",
                [{"chu": k.ten(t), **k.mo(t)} for t in h.get("chu_de") or []]) for h in hang if h.get("rut_bai")]


def the_tuan(k: Kho, chua: Callable[[], Optional[List[str]]], tep: Optional[Path]) -> Optional[List[Ho]]:
    """Thẻ của gói tuần chưa có quyết định: tên thẻ, điều gì thay đổi, nguồn."""
    ma = chua()
    if ma is None or tep is None:
        return None
    try:
        khoi = re.split(r"(?m)^(?=\*\*\[W\d\d-\d\d\])", tep.read_text(encoding="utf-8"))
    except OSError:
        return None
    ra = []
    for x in khoi:
        m = re.match(r"\*\*\[(W\d\d-\d\d)\]\s*(.+?)\*\*", x)
        if not m or m[1] not in ma:
            continue
        lay = lambda nhan: _chu((re.search(rf"(?m)^{nhan}:\s*(.+)$", x) or ["", ""])[1]).replace("*", "")  # noqa: E731
        ra.append(_ho(m[2], lay("Điều gì thay đổi") or "Thẻ chưa có quyết định của bác sĩ", f"Kiểm lại thẻ {m[1]} với nguồn, chốt sẵn một phương án để tôi xác thực.",
                      [{"chu": f"{n}: {lay(n)}"} for n in ("Nguồn", "Hiệu số như nguồn báo cáo", "Ai bị ảnh hưởng") if lay(n)], xac_thuc=True, ma=m[1]))
    return ra


def dong_bo(k: Kho) -> Optional[List[Ho]]:
    """Vấn đề còn thiếu ở một trong ba nơi, hoặc thiếu toàn văn, bản tiếng Việt, hình."""
    if k.van_de is None:
        return None
    ra = []
    for v in k.van_de:
        t = v.get("truc") or {}
        th = [(n, _chu((t.get(m) or {}).get("ly_do"))) for m, n in MAT.items() if (t.get(m) or {}).get("tt") == "thieu"]
        if th:
            ra.append(_ho(ten_van_de(v), "Còn thiếu " + ", ".join(n for n, _ in th), "Bù phần còn thiếu: " + ", ".join(n for n, _ in th) + ".", [{"chu": f"{_hoa(n)}: {ly}"} for n, ly in th if ly], cd=v["khoa"]))
    return ra


def tra_kham(k: Kho) -> Optional[List[Ho]]:
    """Câu hỏi thử mà sổ trả chưa đúng: trả sai mà không nói đứng trước."""
    t = _json(k.st / "cham-tra-diem-kham.json")
    ds = ((t or {}).get("the_dau") or {}).get("cau_chua_dat") if isinstance(t, dict) else None
    if not isinstance(ds, list):
        return None
    nghia = {"sai_im_lang": "Sổ trả một thẻ không đúng câu hỏi mà không nói", "co_ma_noi_chua_co": "Sổ có thẻ gần đúng nhưng báo chưa có"}
    ra = [_ho(f"«{_chu(c.get('q'))}»", nghia.get(c.get("ket_cuc"), "Chưa trả đúng"), f"Sửa cách tra để câu «{_chu(c.get('q'))}» ra đúng thẻ, hoặc nói rõ sổ chưa có.",
              [{"chu": f"Thẻ đang đứng đầu: {_chu(c.get('the_dau'))}"}] if c.get("the_dau") else [], uu=c.get("ket_cuc") != "sai_im_lang") for c in ds if isinstance(c, dict) and c.get("q")]
    return sorted(ra, key=lambda x: x["uu"])


def dung(goc: Path, tep_tuan: Optional[Path] = None, chua: Callable[[], Optional[List[str]]] = lambda: None) -> Dict[str, Optional[List[Ho]]]:
    """Nội dung của tám phòng. `tep_tuan`/`chua`: gói tuần và hàm đếm thẻ chưa quyết của công cụ ghi quyết định."""
    k = Kho(goc)
    return {"quet": quet(k), "thuoc": thuoc(k), "toan_van": toan_van(k), "tham_dinh": tham_dinh(k), "rut_bai": rut_bai(k), "dung_bang": the_tuan(k, chua, tep_tuan), "dong_bo": dong_bo(k), "tra_kham": tra_kham(k)}


def main(argv: Optional[List[str]] = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="In nội dung đang nằm ở từng phòng của hệ chứng cứ (chỉ đọc).")
    ap.add_argument("--goc", type=Path, default=Path(__file__).resolve().parent.parent)
    a = ap.parse_args(argv)
    for p, ds in dung(a.goc).items():
        print(f"\n== {p}: {'chưa đọc được' if ds is None else len(ds)}")
        for h in (ds or [])[:3]:
            print(f"- {h['ten']}\n    {h['chu']}\n    Giao: {h['lam']}\n" + "\n".join(f"      · {c['chu']}{' — ' + c['phu'] if c.get('phu') else ''}" for c in h["chi"]))
    print("\nCần bác sĩ kiểm chứng.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
