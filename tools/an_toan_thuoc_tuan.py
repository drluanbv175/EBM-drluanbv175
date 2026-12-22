#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đưa báo cáo AN TOÀN THUỐC NGOẠI TRÚ hằng tuần tới chỗ bác sĩ đọc (22/12/2026). CHỈ ĐỌC.

Bác sĩ 22/12/2026: «An toàn thuốc hằng tuần: FDA, EMA, MHRA, Bộ Y tế; chỉ báo thuốc dùng ở ngoại trú.» Bộ thu thập của repo y khoa
(`scripts/weekly_safety.sh`) đã lọc thuốc ngoại trú và ghi `data/reports/an_toan_thuoc_tuan_moi_nhat.json`, nhưng không nơi nào
bác sĩ mở hằng ngày đọc tệp đó. Tệp này đọc bản tóm tắt ấy cho hai nơi: Hòm thư (`dung_hom_thu.py`, khối riêng ngay sau gói tuần)
và bảng tự đề xuất (`tu_de_xuat_viec.py`, chỉ nhắc khi nguồn hỏng hay báo cáo cũ — cảnh báo thuốc là tin để đọc, không phải việc
chờ duyệt).

Ba trạng thái, không gộp: đọc được · chưa có bản tóm tắt (⚪) · tệp hỏng hoặc sai khuôn (⚪, nói lý do). Một cơ quan không quét
được thì «không có cảnh báo» KHÔNG kết luận được cho cơ quan đó. Không đổi `decision`, không gợi ý đổi thuốc hay liều.
"""
from __future__ import annotations

import datetime as dt
import html
import importlib.util
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCHEMA = "an-toan-thuoc-tuan/1"
TEN_TEP = "an_toan_thuoc_tuan_moi_nhat.json"
HAN_NGAY = 10   # nhịp tuần, nới 3 ngày — bằng `kiem_do_tuoi_chung_cu.HAN_AN_TOAN_NGAY` (chốt test so hai số)
LENH_CHAY_BU = "bash medical-ebm-automation/scripts/weekly_safety.sh"
GIO_VN = dt.timezone(dt.timedelta(hours=7))


def thu_muc_bao_cao(repo: Path = REPO) -> Path | None:
    """`medical-ebm-automation/data/reports` ở vị trí lồng hoặc anh em; None khi máy không có repo y khoa."""
    sp = importlib.util.spec_from_file_location("_bst_attt", Path(__file__).resolve().parent / "ban_sao_tran.py")
    bst = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(bst)
    goc = bst.duong_goc("medical-ebm-automation", repo)
    return goc / "data" / "reports" if goc else None


def doc(tep: Path | None) -> tuple[dict | None, str]:
    """(dữ liệu, lý do không đọc được). Lý do rỗng khi đọc được; tệp vắng ⇒ (None, "chưa có")."""
    if tep is None or not tep.is_file():
        return None, "chưa có"
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
        if not isinstance(d, dict) or d.get("schema") != SCHEMA:
            return None, "sai khuôn"
        luc = dt.datetime.fromisoformat(d["tao_luc"])
        d["_luc"] = luc if luc.tzinfo else luc.replace(tzinfo=dt.timezone.utc)
        if not all(isinstance(d[k], list) for k in ("ngoai_tru", "chua_ro", "nguon_hong")):
            return None, "sai khuôn"
        for m in d["ngoai_tru"]:
            _ = m["tieu_de"], m["co_quan"], m["thu_hoi"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, f"không đọc được ({type(exc).__name__})"
    return d, ""


def tuoi_ngay(d: dict, hom_nay: dt.date) -> int:
    return (hom_nay - d["_luc"].astimezone(GIO_VN).date()).days


def _ngay_vn(iso: str | None) -> str:
    try:
        return dt.date.fromisoformat(str(iso)[:10]).strftime("%d/%m/%Y")
    except ValueError:
        return "chưa rõ ngày"


def _muc(m: dict) -> str:
    chu = html.escape(str(m["tieu_de"]))
    url = str(m.get("nguon") or "")
    if url.startswith(("https://", "http://")):
        chu = f"<a href='{html.escape(url, quote=True)}'>{chu}</a>"
    return f"<li>{html.escape(str(m['co_quan']))}, {_ngay_vn(m.get('ngay'))}: {chu}</li>"


def khoi_html(d: dict | None, ly_do: str, hom_nay: dt.date, tien_to: str = "medical-ebm-automation/data/reports/") -> str:
    """Khối «An toàn thuốc ngoại trú» của Hòm thư. Chưa có bản tóm tắt cũng in một dòng, không im lặng như «không có gì»."""
    dau = ("<section><div class='dau-muc'><h2 class='muc'>An toàn thuốc ngoại trú — tuần</h2></div>")
    if d is None:
        return dau + f"<p class='mo'>⚪ Chưa đo được: bản tóm tắt tuần {html.escape(ly_do)}. Không có nghĩa là không có cảnh báo.</p></section>"
    tuoi = tuoi_ngay(d, hom_nay)
    than = [f"<p class='mo'>Quét {d['_luc'].astimezone(GIO_VN):%d/%m/%Y}, cửa sổ {html.escape(str(d.get('so_ngay')))} ngày: FDA, EMA, "
            f"MHRA, Bộ Y tế (Trung tâm DI&amp;ADR). Đã lọc thuốc chỉ dùng trong bệnh viện.</p>"]
    if tuoi > HAN_NGAY:
        than.append(f"<p>🟠 Báo cáo đã {tuoi} ngày — có thể thiếu cảnh báo mới.</p>")
    if not d.get("co_live"):
        than.append("<p>🔴 Lượt này không có dữ liệu thật — không dùng để kết luận.</p>")
    if d["nguon_hong"]:
        than.append(f"<p>🟠 Chưa đọc được: {html.escape(', '.join(map(str, d['nguon_hong'])))}. Không kết luận được là các cơ quan này "
                    "không có cảnh báo.</p>")
    dung = [m for m in d["ngoai_tru"] if not m["thu_hoi"]]
    thu = [m for m in d["ngoai_tru"] if m["thu_hoi"]]
    for ten, ds in (("Cảnh báo về cách dùng", dung), ("Thu hồi, lỗi chất lượng, hàng giả", thu)):
        than.append(f"<h4>{ten} ({len(ds)})</h4>" + ("<ul class='gach'>" + "".join(map(_muc, ds)) + "</ul>" if ds else
                                                     "<p class='mo'>Không có mục mới trong cửa sổ này ở các nguồn đã đọc được.</p>"))
    if d["chua_ro"]:
        than.append(f"<p class='mo'>{len(d['chua_ro'])} mục chưa phân loại được, xem trong báo cáo đầy đủ.</p>")
    ten_bc = Path(str(d.get("bao_cao") or "")).name
    if ten_bc:
        than.append(f"<p><a href='{html.escape(tien_to + ten_bc, quote=True)}'>Báo cáo đầy đủ</a>. Cần bác sĩ kiểm chứng.</p>")
    return dau + "".join(than) + "</section>"


def viec(d: dict | None, ly_do: str, hom_nay: dt.date) -> tuple[list[tuple[int, str, str, str]], list[str], list[str]]:
    """(việc 🛎, dòng ⓘ, dòng ⚪) cho bảng tự đề xuất."""
    if d is None:
        return [], [], [f"an toàn thuốc tuần — bản tóm tắt {ly_do}; không phải «không có cảnh báo»"]
    ra: list[tuple[int, str, str, str]] = []
    tuoi = tuoi_ngay(d, hom_nay)
    if not d.get("co_live"):
        ra.append((0, "🛎", "An toàn thuốc tuần: lượt cuối không có dữ liệu thật", "python3 tools/kiem_nguon_that.py"))
    if tuoi > HAN_NGAY:
        ra.append((1, "🛎", f"An toàn thuốc tuần: báo cáo đã {tuoi} ngày (hạn {HAN_NGAY})", LENH_CHAY_BU))
    if d["nguon_hong"]:
        ra.append((1, "🛎", f"An toàn thuốc tuần: chưa đọc được {', '.join(map(str, d['nguon_hong']))} — chưa kết luận được là không có "
                   "cảnh báo", LENH_CHAY_BU))
    tt = [f"An toàn thuốc tuần {d['_luc'].astimezone(GIO_VN):%d/%m}: {len(d['ngoai_tru'])} mục thuốc ngoại trú, "
          f"{len(d['chua_ro'])} mục chưa phân loại — đọc ở Hòm thư bác sĩ"]
    return ra, tt, []
