#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dieu_phoi_tong_chung_cu.py — sổ trách nhiệm của ĐIỀU PHỐI TỔNG hệ chứng cứ (bác sĩ 27/12/2026: «Hãy xây dựng Máy là điều phối
tổng sẽ thay tôi và chịu trách nhiệm trước tôi về các vấn đề của hệ thống chứng cứ», «Gom Máy và điều phối chứng cứ lại thành một
Điều phối tổng», «Cập nhật củ đề cũng gom vào một điều phối tổng»
và «Đừng để các vấn đề chờ bác sĩ mà điều phối tổng giải quyết tất cả và chịu trách nhiệm trước tôi»).

Mọi việc của hệ chứng cứ thuộc MỘT người: agent `dieu-phoi-chung-cu`. Công cụ này chia hòm việc thành ba phần, theo `uy_quyen` của
hiến chương `sync/hien-chuong-chung-cu.json`:
  tự quyết và xử lý   điều phối tổng làm tới xong, kể cả việc thuộc bác sĩ mà gói chưa đủ căn cứ để trình
  bác sĩ xác thực     loại việc bác sĩ còn giữ; điều phối tổng đã chuẩn bị đủ, bác sĩ xác thực một lần cho cả gói
  thao tác tay        máy không làm được (đăng nhập, bấm vượt chặn)
Mỗi việc mang số ngày đã mở, để việc nằm lâu tự lộ ra. Không việc nào bị bỏ khỏi báo cáo; không đọc được hòm việc thì nói không biết.
CHỈ ĐỌC hệ: không đổi quyết định hay mức chứng cứ, không ghi lời duyệt. Tệp ghi duy nhất là sổ ngày mở việc trong state/.

  python3 tools/dieu_phoi_tong_chung_cu.py [--json] [--goc <cây chính>]
Mã thoát: 0 không có gì cần bác sĩ xác thực · 1 có việc cần xác thực, hoặc có khâu phải xử lý ngay · 2 không đọc được hòm việc.
Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

_O_DAY = Path(__file__).resolve().parent
SO_NGAY_MO = "dieu-phoi-tong-chung-cu.json"
PHAN = {"xac_thuc": "Bác sĩ xác thực", "tay": "Thao tác chỉ làm được bằng tay bác sĩ, khi tiện", "xu_ly": "Điều phối tổng tự quyết và xử lý"}


def uy_quyen() -> Dict[str, Any]:
    return json.loads((_O_DAY.parent / "sync" / "hien-chuong-chung-cu.json").read_text(encoding="utf-8"))["uy_quyen"]


def phan_xu(ai: str, loai: Any, chu: str, san_sang: bool, uq: Dict[str, Any]) -> str:
    """Một việc thuộc phần nào. Loại lạ hay thiếu loại ⇒ bác sĩ xác thực, không tự quyết. Gói chưa đủ bốn trụ ⇒ điều phối tổng
    làm cho đủ rồi mới trình (NTD-00)."""
    if ai != "bac_si" or not san_sang:
        return "xu_ly"
    q = uq["tu_quyet"].get(loai) if isinstance(loai, str) else None
    if q and re.search(q["khop"], chu, re.I) and not (q["tru"] and re.search(q["tru"], chu, re.I)):
        return "xu_ly"
    return "tay" if loai in uq["tay_bac_si"] else "xac_thuc"


def khoa_viec(v: Dict[str, Any]) -> str:
    """Nhận ra cùng một việc qua các lần đo: bỏ con số, ngày, phần chú sau dấu #."""
    lenh = str(v.get("lenh") or "").split("#")[0]
    return re.sub(r"[\d./:]+", "", str(v.get("viec") or ""))[:70].strip() + "|" + re.sub(r"\d+", "", lenh).strip()


def cap_nhat_ngay_mo(cu: Dict[str, str], viec: List[Dict[str, Any]], bay_gio: datetime) -> Dict[str, str]:
    """Việc còn mở giữ ngày cũ, việc mới nhận ngày hôm nay, việc đã hết thì rời sổ."""
    return {k: cu.get(k) or bay_gio.date().isoformat() for k in map(khoa_viec, viec)}


def gan_so_ngay(viec: List[Dict[str, Any]], so: Dict[str, str], bay_gio: datetime) -> None:
    for v in viec:
        try:
            v["so_ngay"] = max(0, (bay_gio.date() - datetime.fromisoformat(so[khoa_viec(v)]).date()).days)
        except (KeyError, ValueError):
            v["so_ngay"] = None


def bao_cao(dl: Dict[str, Any]) -> Dict[str, Any]:
    """Từ dữ liệu bản đồ (`ban_do_3d_chung_cu.dung_du_lieu`) thành báo cáo trách nhiệm."""
    ten = {k["id"]: k["ten"] for k in dl["cau_truc"]["khau"]}
    ra: Dict[str, Any] = {"hom_luc": dl["hom_luc"], "khan": [ten[i] for i, k in dl["khau"].items() if k["tt"] == "khan"],
                          "khong_do": [ten[i] for i, k in dl["khau"].items() if k["tt"] in ("khong_do", "so_cu")], **{p: [] for p in PHAN}}
    for i, k in dl["khau"].items():
        for v in k["viec"]:
            ra[v["phan"]].append({"khau": ten[i], **v})
    for p in PHAN:
        ra[p].sort(key=lambda v: (v["uu"], -(v.get("so_ngay") or 0)))
    return ra


def viet(b: Dict[str, Any]) -> List[str]:
    if not b["hom_luc"]:
        return ["⚪ Không đọc được hòm việc: chưa biết hệ chứng cứ còn việc gì. Không có nghĩa là hết việc."]
    ra = [f"ĐIỀU PHỐI TỔNG HỆ CHỨNG CỨ, theo hòm việc lúc {b['hom_luc'][:16].replace('T', ' ')}"]
    if b["khan"]:
        ra.append("🔴 Phải xử lý ngay: " + "; ".join(b["khan"]))
    if b["khong_do"]:
        ra.append("⚪ Khâu chưa có số đo mới: " + "; ".join(b["khong_do"]))
    for p, chu in PHAN.items():
        ra.append(f"\n{chu}: {len(b[p])} việc")
        for i, v in enumerate(b[p], 1):
            ra.append(f"  {i}. [{v['khau']}] {v['viec']}" + (f" (đã mở {v['so_ngay']} ngày)" if v.get("so_ngay") else ""))
            if p == "xac_thuc":
                ra += [f"     {a}: {v[k]}" for a, k in (("Khuyến nghị", "khuyen_nghi"), ("Hệ quả", "he_qua"), ("Hạn", "han")) if v.get(k)]
            if v["lenh"]:
                ra.append(f"     Lệnh: {v['lenh']}")
    return [*ra, "\nCần bác sĩ kiểm chứng."]


def _nap_ban_do() -> Any:
    sp = importlib.util.spec_from_file_location("_ban_do_cho_dieu_phoi_tong", _O_DAY / "ban_do_3d_chung_cu.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def mot_dong_hom(viec: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Hòm việc với mọi việc chứng cứ của bác sĩ gộp thành MỘT dòng do điều phối tổng trình (P-10, P-12). Không sửa danh sách gốc."""
    xep = [v for k, ds in _nap_ban_do().xep_viec({"viec": viec}, giu_goc=True).items() if k != "ngoai" for v in ds if v["ai"] == "bac_si"]
    if not xep:
        return viec
    bo, xt = {id(v["goc"]) for v in xep}, sorted((v for v in xep if v["phan"] == "xac_thuc"), key=lambda v: v["uu"])
    tay, lam = (sum(v["phan"] == p for v in xep) for p in ("tay", "xu_ly"))
    chu = "Điều phối tổng hệ chứng cứ: " + ", ".join(c for c in (f"{len(xt)} việc cần bác sĩ xác thực" if xt else "không có việc nào cần bác sĩ xác thực",
                                                          f"{lam} việc đang tự giải quyết thay bác sĩ" if lam else "", f"{tay} thao tác tay khi tiện" if tay else "") if c)
    dong = {"ai": "👤" if xt else "🤖", "uu": xt[0]["uu"] if xt else 3, "viec": chu + (f". Trước nhất: {xt[0]['viec']}" if xt else ""),
            "lenh": "python3 tools/dieu_phoi_tong_chung_cu.py"}
    return [v for v in viec if id(v) not in bo] + [dong]


def main(argv: Optional[List[str]] = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Báo cáo trách nhiệm của điều phối tổng hệ chứng cứ (chỉ đọc hệ).")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--goc", type=Path, help="thư mục chứa EBM-Dashboards/ và state/")
    a = ap.parse_args(argv)
    m = _nap_ban_do()
    goc = (a.goc or m.cay_chinh()).resolve()
    b = bao_cao(m.dung_du_lieu(goc))
    print(json.dumps(b, ensure_ascii=False, indent=1) if a.json else "\n".join(viet(b)))
    return 2 if not b["hom_luc"] else int(bool(b["xac_thuc"] or b["khan"]))


if __name__ == "__main__":
    raise SystemExit(main())
