#!/usr/bin/env python3
"""Chọn ỨNG VIÊN chứng cứ cho khoảng trống để đưa vào bước chọn thẻ của gói duyệt tháng (G2). TẤT ĐỊNH, KHÔNG MẠNG, CHỈ IN.

Vì sao có (12/12/2026), bác sĩ yêu cầu nguyên văn:
«Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên khoa đã được đồng bộ giữa hệ thống với Endnote và Obsidian;Nhưng
với những chứng cứ được cập nhật hãy xây dựng tính tự động,với các khoảng trống cũng phải tự động hoàn thiện giúp tôi.Hãy cho đề
xuất thực hiện vấn đề trên một cách tốt nhất» và «Ghép G vào».
`tools/tim_chung_cu_khoang_trong.py` đã tìm (PubMed) bài MỚI HƠN cho các khoảng trống ưu tiên và ghi
`state/khoang-trong-ung-vien.json`; nhưng tệp ấy chỉ được vault Obsidian TRÌNH BÀY — gói duyệt tháng (quy trình
`goi-duyet-tuan-ebm`, bước 5 của tác vụ tháng `cap-nhat-thang-ebm`) không đọc nó, nên ứng viên không bao giờ tới bàn duyệt.
Công cụ này là chỗ NỐI: đọc tệp ứng viên, lọc theo luật cố định dưới đây, xếp thứ tự, IN danh sách cho bước chọn thẻ.

LUẬT (cố định, đọc trường có cấu trúc — không đoán):
1. Tệp thiếu / JSON hỏng / sai khuôn (`obsidian_khoang_trong.kiem_ung_vien`) / ngày lượt tìm hỏng, ở tương lai hay cũ quá
   `HAN_TEP_NGAY` ⇒ ⚪ KHÔNG ĐO ĐƯỢC (mã 2) — KHÔNG BAO GIỜ «0 ứng viên».
2. Nguồn `do_duoc: false` (lượt tìm không hỏi được PubMed) hoặc khoá nguồn không phải «PMID:<số>» ⇒ SOURCE_UNAVAILABLE: chưa biết
   có chứng cứ mới hay không, không vào thẻ.
3. Rút bài BẤT ĐỐI XỨNG — xét TRƯỚC mọi luật khác: nhãn dương tính (🔴 / retracted / expression of concern / đã rút / quan ngại)
   ở BẤT KỲ lần xuất hiện nào của một PMID ⇒ ALERTS (chuyển `alerts/<ngày>.md` ở bước 6 của quy trình), KHÔNG vào thẻ.
4. Chỉ nhận ứng viên có PMID hợp lệ VÀ nhãn «✓ không phát hiện rút bài (tra YYYY-MM-DD)» còn hạn `HAN_RUT_NGAY` ngày (dấu vết
   rút bài phải CÒN HẠN — KN-02). «⚠️ chưa kiểm», nhãn lạ, dấu kiểm quá hạn / ngày ở tương lai, thiếu định danh ⇒
   SOURCE_UNAVAILABLE, không vào thẻ.
5. Ứng viên đã là nguồn của một dashboard trong kho ⇒ «đã có trong kho» (quy trình bước 3 loại mục `da_co_trong_kho`).
6. Thứ tự: theo LOẠI khoảng trống của NGUỒN mà ứng viên giải quyết — 🔴 `rut` rồi 🟡 `ap_dung_yeu` rồi phần còn lại
   (⛔ `chua_du`, ⚖ `bat_dinh`, ◻ nguồn không còn là khoảng trống hiện hành). Loại lấy từ CHÍNH hàm phân loại của Obsidian
   (`obsidian_khoang_trong.gom_khoang_trong` trên các dashboard đã qua cổng — một nguồn sự thật); một nguồn mang nhiều khoảng
   trống ⇒ lấy loại nặng nhất. Trong một nhóm: điểm ưu tiên khoảng trống giảm dần → Guideline > SR/MA > RCT → năm mới trước →
   PMID. Không đọc được kho ⇒ ⚪ «chưa phân loại» (mã 1): danh sách vẫn đúng luật 1–4 nhưng thứ tự 🔴→🟡 CHƯA áp — nói ra.

RANH GIỚI:
- TRẦN ≤ 7 THẺ LÀ TỔNG với mọi nguồn khác của gói (quét, OpenAlex, ngoài quét) — công cụ KHÔNG tự chiếm chỗ; bước 3 của quy
  trình chọn theo tác động lâm sàng, danh sách này chỉ là ứng viên. Ứng viên là CANDIDATE chưa thẩm định: bước 4 vẫn kiểm rút
  bài lại + đọc tóm tắt/toàn văn; không đổi `decision`/`gradeLevel`; không vào dashboard; không ghi EndNote/watchlist.
- Không ghi tệp nào, không gọi mạng, không gọi Claude API. Không in tóm tắt/toàn văn NXB — chỉ PMID · năm · loại · tiêu đề · tạp chí.

CỜ `EBM_GOI_DUYET_KHOANG_TRONG`:
- vắng / `bao` / `1` ⇒ CHỈ BÁO (mặc định): liệt kê cho bước chọn thẻ;
- `0` / `tat` / `off` / `khong` ⇒ TẮT: in «⚪ làn ứng viên khoảng trống đang TẮT», không liệt kê (mã 3);
- giá trị khác ⇒ cờ HỎNG: báo «hỏng», không liệt kê (mã 2) — cấu hình hỏng không bao giờ thành «chưa cấu hình» (KN-09).

Cách dùng:
- `python3 tools/chon_ung_vien_khoang_trong.py` — in danh sách (đọc `<gốc dữ liệu>/state/khoang-trong-ung-vien.json`).
- `--tep <tệp>` · `--goc <thư mục chứa EBM-Dashboards/>` · `--toi-da N` (số dòng ứng viên in ra, mặc định 15) · `--json`.
Mã thoát: 0 đo đủ · 1 đo được nhưng chưa phân loại khoảng trống · 2 KHÔNG đo được (tệp/cờ) · 3 làn TẮT bởi cờ.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
TEN_CO = "EBM_GOI_DUYET_KHOANG_TRONG"
HAN_TEP_NGAY = 30      # cùng `tim_chung_cu_khoang_trong.HAN_NGAY` — lượt tìm cũ hơn ⇒ ⚪ (chốt test giữ hai số bằng nhau)
HAN_RUT_NGAY = 30      # cùng `so_xac_minh_nguon.HAN_RUT_BAI_NGAY` — dấu «✓ không phát hiện rút bài» cũ hơn ⇒ không tin
TOI_DA_IN = 15
TRAN_THE = 7
CAN_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"
GHI_CHU_TRAN = ("Trần ≤ %d thẻ là TỔNG với mọi nguồn khác của gói (quét, OpenAlex, ngoài quét) — công cụ KHÔNG tự chiếm chỗ; "
                "bước 3 chọn theo tác động lâm sàng." % TRAN_THE)

# Thứ tự ưu tiên theo LOẠI khoảng trống của nguồn: 🔴 rồi 🟡 rồi phần còn lại (đặc tả G2, 12/12/2026). Khác THU_TU_LOAI của
# Obsidian (thứ tự nặng nhẹ khi trình bày: rut, chua_du, ap_dung_yeu, bat_dinh) — chốt test đòi hai tập trùng nhau.
THU_TU_UU_TIEN = ("rut", "ap_dung_yeu", "chua_du", "bat_dinh")
NHOM_KHAC = "khac"                      # nguồn có ứng viên nhưng không còn là khoảng trống hiện hành
NHOM_CHUA_PHAN_LOAI = "chua_phan_loai"  # không đọc được kho ⇒ không biết loại
THU_TU_NHOM = THU_TU_UU_TIEN + (NHOM_KHAC, NHOM_CHUA_PHAN_LOAI)
BIEU_NHOM = {"rut": "🔴", "ap_dung_yeu": "🟡", "chua_du": "⛔", "bat_dinh": "⚖", NHOM_KHAC: "◻", NHOM_CHUA_PHAN_LOAI: "⚪"}
NHAN_NHOM = {"rut": "nguồn đã rút / có quan ngại", "ap_dung_yeu": "áp dụng trên chứng cứ Thấp/Rất thấp",
             "chua_du": "chưa đủ để đổi thực hành", "bat_dinh": "còn bất định",
             NHOM_KHAC: "nguồn không còn là khoảng trống hiện hành", NHOM_CHUA_PHAN_LOAI: "chưa phân loại (không đọc được kho)"}
HANG_LOAI_BAI = {"guideline": 0, "phân tích gộp": 1, "tổng quan hệ thống": 1, "rct": 2}

RE_PMID = re.compile(r"[1-9]\d{0,8}")
RE_KHOA_NGUON = re.compile(r"PMID:([1-9]\d{0,8})")
RE_SACH = re.compile(r"✓ không phát hiện rút bài \(tra (\d{4}-\d{2}-\d{2})\)")
DAU_DUONG_TINH = ("🔴", "retracted", "retract_and_replace", "expression_of_concern", "expression of concern", "đã rút", "bị rút",
                  "quan ngại")

CO_BAO = ("", "bao", "1", "on", "co")
CO_TAT = ("0", "tat", "off", "khong")


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


def _kt():
    return _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")


# ───────────────────────────── luật thuần ─────────────────────────────
def che_do_co(gia_tri: str | None) -> str:
    """«bao» | «tat» | «hong» từ giá trị cờ môi trường (không phân biệt hoa/thường, bỏ khoảng trắng)."""
    v = (gia_tri or "").strip().lower()
    if v in CO_BAO:
        return "bao"
    if v in CO_TAT:
        return "tat"
    return "hong"


def _ngay(s) -> dt.date | None:
    try:
        return dt.date.fromisoformat(str(s or ""))
    except ValueError:
        return None


def phan_loai_rut(nhan, hom_nay: dt.date) -> tuple[str, str]:
    """(trạng thái, ghi chú) của MỘT nhãn rút bài: «duong_tinh» | «sach» | «qua_han» | «chua_kiem». Dương tính xét TRƯỚC."""
    t = unicodedata.normalize("NFC", str(nhan or "")).strip()
    thuong = t.lower()
    if t.startswith("🔴") or any(d in thuong for d in DAU_DUONG_TINH):
        return "duong_tinh", t
    m = RE_SACH.fullmatch(t)
    if m:
        ngay = _ngay(m.group(1))
        if ngay is None or ngay > hom_nay:
            return "chua_kiem", "dấu kiểm rút bài mang ngày hỏng/ở tương lai (%s) — không tin" % m.group(1)
        if (hom_nay - ngay).days > HAN_RUT_NGAY:
            return "qua_han", "dấu kiểm rút bài quá hạn (tra %s, > %d ngày)" % (m.group(1), HAN_RUT_NGAY)
        return "sach", m.group(1)
    return "chua_kiem", (t or "⚠️ chưa kiểm rút bài")


def kiem_tep(du_lieu, hom_nay: dt.date) -> str | None:
    """None khi tệp ứng viên dùng được; ngược lại là lý do ⚪ (sai khuôn / ngày hỏng / cũ)."""
    if _kt().kiem_ung_vien(du_lieu) is None:
        return "tệp ứng viên sai khuôn (cần {do_luc, ket: {«PMID:n»: {do_duoc, ung_vien: [...]}}})"
    ngay = _ngay(du_lieu.get("do_luc"))
    if ngay is None:
        return "tệp ứng viên không ghi ngày lượt tìm hợp lệ (do_luc=%r)" % (du_lieu.get("do_luc"),)
    if ngay > hom_nay:
        return "ngày lượt tìm ở tương lai (%s) — đồng hồ hay tệp hỏng" % ngay.isoformat()
    tuoi = (hom_nay - ngay).days
    if tuoi > HAN_TEP_NGAY:
        return ("tệp ứng viên CŨ: lượt tìm %s (%d ngày > %d) — chạy `python3 tools/tim_chung_cu_khoang_trong.py --ghi` trong "
                "phiên có người" % (ngay.isoformat(), tuoi, HAN_TEP_NGAY))
    return None


def loai_theo_nguon(kts) -> dict:
    """{«PMID:n»: {"loai": [loại theo THU_TU_UU_TIEN], "nhom": loại nặng nhất, "diem": điểm lớn nhất}} từ danh sách khoảng trống
    của `obsidian_khoang_trong.gom_khoang_trong` (đọc `khoa_nguon`, `loai`, `diem`). Khoảng trống không có nguồn bị bỏ."""
    gom: dict = {}
    for g in kts or ():
        k = getattr(g, "khoa_nguon", "") or ""
        if not k:
            continue
        r = gom.setdefault(k, {"loai": set(), "diem": 0})
        r["loai"].update(x for x in (getattr(g, "loai", ()) or ()) if x in THU_TU_UU_TIEN)
        r["diem"] = max(r["diem"], int(getattr(g, "diem", 0) or 0))
    ra = {}
    for k, r in gom.items():
        loai = [x for x in THU_TU_UU_TIEN if x in r["loai"]]
        if loai:
            ra[k] = {"loai": loai, "nhom": loai[0], "diem": r["diem"]}
    return ra


def _hang_loai_bai(loai) -> int:
    return HANG_LOAI_BAI.get(str(loai or "").strip().lower(), 3)


def _nam(x) -> int:
    try:
        return int(x)
    except (TypeError, ValueError):
        return 0


def chon(du_lieu, hom_nay: dt.date, phan_loai: dict | None = None, pmid_kho: set | None = None) -> dict:
    """Áp luật 1–6 (docstring mô-đun). `phan_loai`: kết quả `loai_theo_nguon` (None ⇒ chưa phân loại được); `pmid_kho`: tập
    PMID đang là nguồn của dashboard trong kho (None ⇒ không đo được, không loại gì). Thuần: không đọc/ghi tệp, không mạng."""
    ra: dict = {"do_duoc": False, "ly_do": "", "phan_loai_do_duoc": phan_loai is not None, "kho_do_duoc": pmid_kho is not None,
                "do_luc": None, "vao": [], "source_unavailable": [], "alerts": [], "da_co_trong_kho": [], "dem": {},
                "tran_the": GHI_CHU_TRAN}
    ly_do = kiem_tep(du_lieu, hom_nay)
    if ly_do:
        ra["ly_do"] = ly_do
        return ra
    ra["do_duoc"] = True
    ra["do_luc"] = du_lieu.get("do_luc")
    su: list = []
    # pmid → {"sach": [ngày tra], "duong": [nguồn], "khac": [(nguồn, ghi chú)], "nguon": [nguồn], "u": lần xuất hiện ✓ đầu tiên}
    theo_pmid: dict = {}
    so_nguon_do_duoc = 0
    so_xuat_hien = 0
    for k in sorted(du_lieu["ket"]):
        rec = du_lieu["ket"][k]
        if not RE_KHOA_NGUON.fullmatch(str(k)):
            su.append({"nguon": k, "pmid": None, "ly_do": "khoá nguồn không phải «PMID:<số>» — không truy được nguồn"})
            continue
        if not rec.get("do_duoc"):
            su.append({"nguon": k, "pmid": None,
                       "ly_do": "lượt tìm không hỏi được nguồn (%s) — chưa biết có chứng cứ mới" % (rec.get("ly_do") or "không rõ")})
            continue
        so_nguon_do_duoc += 1
        for u in rec.get("ung_vien") or []:
            so_xuat_hien += 1
            u = u if isinstance(u, dict) else {}
            pmid = str(u.get("pmid") or "").strip()
            tt, ghi = phan_loai_rut(u.get("rut"), hom_nay)
            if tt == "duong_tinh":
                ra["alerts"].append({"pmid": pmid or None, "nguon": k, "rut": ghi, "tieu_de": u.get("tieu_de") or ""})
                if pmid:
                    theo_pmid.setdefault(pmid, {"sach": [], "duong": [], "khac": [], "nguon": [], "u": None})["duong"].append(k)
                continue
            if not RE_PMID.fullmatch(pmid):
                su.append({"nguon": k, "pmid": pmid or None, "ly_do": "ứng viên không có PMID hợp lệ — không xác minh được định danh"})
                continue
            o = theo_pmid.setdefault(pmid, {"sach": [], "duong": [], "khac": [], "nguon": [], "u": None})
            if k not in o["nguon"]:
                o["nguon"].append(k)
            if tt == "sach":
                o["sach"].append(ghi)
                if o["u"] is None:
                    o["u"] = u
            else:
                o["khac"].append((k, ghi))
    for pmid in sorted(theo_pmid):
        o = theo_pmid[pmid]
        if o["duong"]:
            continue                 # bất đối xứng: đã nằm ở ALERTS
        if not o["sach"]:
            for k, ghi in o["khac"]:
                su.append({"nguon": k, "pmid": pmid, "ly_do": ghi})
            continue
        u = o["u"]
        if pmid_kho is not None and pmid in pmid_kho:
            ra["da_co_trong_kho"].append({"pmid": pmid, "nguon": list(o["nguon"]), "tieu_de": u.get("tieu_de") or ""})
            continue
        if phan_loai is None:
            nhom, loai, diem = NHOM_CHUA_PHAN_LOAI, [], 0
        else:
            pl = [phan_loai[k] for k in o["nguon"] if k in phan_loai]
            if pl:
                loai = [x for x in THU_TU_UU_TIEN if any(x in p["loai"] for p in pl)]
                nhom, diem = loai[0], max(p["diem"] for p in pl)
            else:
                nhom, loai, diem = NHOM_KHAC, [], 0
        ra["vao"].append({"pmid": pmid, "nhom": nhom, "loai_khoang_trong": loai, "diem_khoang_trong": diem,
                          "nguon": list(o["nguon"]), "loai": u.get("loai") or "", "nam": u.get("nam"),
                          "tieu_de": u.get("tieu_de") or "", "tap_chi": u.get("tap_chi") or "", "tuyen": u.get("tuyen") or "",
                          "rut": "✓ không phát hiện rút bài (tra %s)" % max(o["sach"])})
    ra["vao"].sort(key=lambda v: (THU_TU_NHOM.index(v["nhom"]), -v["diem_khoang_trong"], _hang_loai_bai(v["loai"]),
                                  -_nam(v["nam"]), v["pmid"]))
    for i, v in enumerate(ra["vao"], 1):
        v["hang"] = i
    ra["source_unavailable"] = su
    ra["dem"] = {"nguon": len(du_lieu["ket"]), "nguon_do_duoc": so_nguon_do_duoc, "xuat_hien": so_xuat_hien,
                 "pmid_khac_nhau": len(theo_pmid), "vao": len(ra["vao"]), "source_unavailable": len(su),
                 "alerts": len(ra["alerts"]), "da_co_trong_kho": len(ra["da_co_trong_kho"]),
                 "theo_nhom": {n: sum(1 for v in ra["vao"] if v["nhom"] == n) for n in THU_TU_NHOM}}
    return ra


def ma_thoat(kq: dict) -> int:
    if not kq.get("do_duoc"):
        return 2
    return 0 if kq.get("phan_loai_do_duoc") else 1


def _cat(s, n: int) -> str:
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def dinh_dang(kq: dict, toi_da: int = TOI_DA_IN, nhan_tep: str = "") -> list[str]:
    """Dòng in cho người đọc / lượt lịch. Không in giờ chạy (chạy lại cùng dữ liệu ⇒ cùng đầu ra)."""
    L = ["LÀN ỨNG VIÊN KHOẢNG TRỐNG cho gói duyệt (G2 · CHỈ BÁO · cờ %s)" % TEN_CO]
    if not kq.get("do_duoc"):
        L.append("⚪ KHÔNG ĐO ĐƯỢC — %s%s. KHÔNG có nghĩa là «0 ứng viên»." % (kq.get("ly_do"), (" · " + nhan_tep) if nhan_tep else ""))
        L.append(CAN_KIEM_CHUNG + ".")
        return L
    d = kq["dem"]
    L.append("Tệp %slượt tìm %s · %d nguồn (%d hỏi được) · %d lần xuất hiện ứng viên · %d PMID khác nhau" % (
        (nhan_tep + " · ") if nhan_tep else "", kq.get("do_luc"), d["nguon"], d["nguon_do_duoc"], d["xuat_hien"], d["pmid_khac_nhau"]))
    L.append("VÀO danh sách chọn thẻ: %d · SOURCE_UNAVAILABLE: %d · ALERTS (rút bài dương tính): %d · đã có trong kho: %s" % (
        d["vao"], d["source_unavailable"], d["alerts"],
        d["da_co_trong_kho"] if kq.get("kho_do_duoc") else "⚪ không đo được (không đọc được kho)"))
    if kq.get("phan_loai_do_duoc"):
        L.append("Theo loại khoảng trống của nguồn: " + " · ".join(
            "%s %d" % (BIEU_NHOM[n], d["theo_nhom"].get(n, 0)) for n in THU_TU_UU_TIEN + (NHOM_KHAC,)))
    else:
        L.append("⚪ CHƯA PHÂN LOẠI được khoảng trống (%s) — thứ tự 🔴 → 🟡 CHƯA áp; danh sách xếp theo loại bài/năm." % (
            kq.get("ly_do_phan_loai") or "không đọc được kho"))
    L.append("⚠ " + GHI_CHU_TRAN)
    for v in kq["vao"][: max(0, toi_da)]:
        L.append("%2d. %s PMID %s (%s) · %s · %s — %s · giải quyết nguồn %s (%s) · rút bài: %s" % (
            v["hang"], BIEU_NHOM[v["nhom"]], v["pmid"], v["nam"] or "?", v["loai"] or "?", _cat(v["tieu_de"], 110),
            _cat(v["tap_chi"], 40) or "?", ", ".join(v["nguon"]), NHAN_NHOM[v["nhom"]], v["rut"]))
    if len(kq["vao"]) > toi_da:
        L.append("    … còn %d ứng viên đủ điều kiện (dùng --toi-da để in thêm hoặc --json)." % (len(kq["vao"]) - toi_da))
    if not kq["vao"]:
        L.append("0 ứng viên đủ điều kiện vào thẻ — KHÔNG có nghĩa là không có chứng cứ mới (xem SOURCE_UNAVAILABLE ở dưới).")
    if kq["alerts"]:
        L.append("ALERTS — rút bài DƯƠNG TÍNH, chuyển alerts/<ngày>.md, KHÔNG vào thẻ:")
        L += ["  - PMID %s (nguồn %s): %s" % (a["pmid"] or "?", a["nguon"], _cat(a["rut"], 140)) for a in kq["alerts"]]
    if kq["source_unavailable"]:
        L.append("SOURCE_UNAVAILABLE — không vào thẻ (chưa biết, KHÔNG phải «sạch»):")
        L += ["  - %s%s: %s" % (s["nguon"], (" → PMID %s" % s["pmid"]) if s.get("pmid") else "", _cat(s["ly_do"], 140))
              for s in kq["source_unavailable"][: max(toi_da, 10)]]
        if len(kq["source_unavailable"]) > max(toi_da, 10):
            L.append("    … còn %d mục SOURCE_UNAVAILABLE (--json để xem hết)." % (len(kq["source_unavailable"]) - max(toi_da, 10)))
    if kq["da_co_trong_kho"]:
        L.append("Đã có trong kho (không lên thẻ mới): " + ", ".join("PMID %s" % x["pmid"] for x in kq["da_co_trong_kho"]))
    L.append("Ứng viên là CANDIDATE chưa thẩm định: bước 4 kiểm rút bài lại + đọc nguồn; không đổi decision/gradeLevel. "
             + CAN_KIEM_CHUNG + ".")
    return L


# ───────────────────────────── đọc tệp & kho (I/O chỉ đọc) ─────────────────────────────
def doc_tep(duong: Path) -> tuple[dict | None, str | None]:
    """(dữ liệu, lý do ⚪). Phân biệt thiếu tệp với tệp hỏng — cả hai đều là KHÔNG ĐO ĐƯỢC, không phải «0 ứng viên»."""
    try:
        van_ban = Path(duong).read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, "chưa có tệp ứng viên %s — chạy `python3 tools/tim_chung_cu_khoang_trong.py --ghi`" % Path(duong).name
    except OSError as e:
        return None, "không đọc được tệp ứng viên (%s)" % type(e).__name__
    try:
        return json.loads(van_ban), None
    except ValueError:
        return None, "tệp ứng viên hỏng (JSON không đọc được)"


def doc_kho(goc: Path, du_lieu) -> tuple[dict | None, set | None, str | None]:
    """(phân loại theo nguồn, tập PMID trong kho, lý do ⚪). CHỈ ĐỌC, ngoại tuyến: cùng trình tự với
    `tim_chung_cu_khoang_trong.khoang_trong_hien_hanh` (dashboard qua cổng liêm chính ngoại tuyến → `gom_khoang_trong`).
    Lỗi bất kỳ ⇒ (None, None, lý do) — lộ ra, không nuốt (KN-09)."""
    try:
        X = _nap("xuat_obsidian", "xuat_obsidian.py")
        if X.KT is None:
            return None, None, "không nạp được tools/obsidian_khoang_trong.py"
        thu_muc = Path(goc) / "EBM-Dashboards"
        if not thu_muc.is_dir() or not (thu_muc / "tools" / "verify_dashboard.py").exists():
            return None, None, "không có EBM-Dashboards (hoặc thiếu verify_dashboard.py) ở %s" % Path(goc).name
        try:
            mf = X.doc_manifest(X.vault_mac_dinh())
        except Exception:  # noqa: BLE001 — không có vault ⇒ cổng chạy lại mọi dashboard (chậm nhưng đúng)
            mf = {}
        duoc, _khong, _ = X.thu_thap(Path(goc), mf.get("nguon") or {}, dt.datetime.now())
        if not duoc:
            return None, None, "không dashboard nào qua cổng liêm chính — không phân loại được"
        pb = X.chuoi_phien_ban(duoc)
        ids = X.tat_ca_dinh_danh(duoc)
        nguon_rut = X.nap_nguon_rut(ids, Path(goc))
        de_tai = X.NC.thu_thap(Path(goc)) if X.NC is not None else None
        trich = X.trich_theo_hub(de_tai, mf.get("de_tai")) if X.NC is not None else {}
        vao = X.vao_khoang_trong(duoc, pb, nguon_rut, {}, None)
        kts = X.KT.gom_khoang_trong(vao, {k: tuple(v) for k, v in (trich or {}).items()}, du_lieu)
        return loai_theo_nguon(kts), {x for x in ids if RE_PMID.fullmatch(str(x))}, None
    except Exception as e:  # noqa: BLE001 — kho không đọc được ⇒ ⚪ có lý do
        return None, None, "lỗi khi đọc kho: %s: %s" % (type(e).__name__, _cat(e, 120))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chọn ứng viên chứng cứ cho khoảng trống vào bước chọn thẻ của gói duyệt (chỉ in)")
    ap.add_argument("--tep", default=None, help="tệp ứng viên (mặc định <gốc>/state/khoang-trong-ung-vien.json)")
    ap.add_argument("--goc", default=None, help="thư mục chứa EBM-Dashboards/ và state/ (mặc định như xuat_obsidian)")
    ap.add_argument("--toi-da", type=int, default=TOI_DA_IN, help="số dòng ứng viên in ra (mặc định %d)" % TOI_DA_IN)
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    a = ap.parse_args(argv)
    che_do = che_do_co(os.environ.get(TEN_CO))
    if che_do == "tat":
        print("⚪ Làn ứng viên khoảng trống đang TẮT (cờ %s=%s) — không liệt kê; bật lại: bỏ cờ hoặc đặt «bao»." % (
            TEN_CO, os.environ.get(TEN_CO)))
        return 3
    if che_do == "hong":
        print("⚪ Cờ %s HỎNG (giá trị «%s») — không liệt kê. Giá trị hợp lệ: bao (mặc định) · tat." % (
            TEN_CO, _cat(os.environ.get(TEN_CO), 40)))
        return 2
    if a.goc:
        goc = Path(a.goc).expanduser().resolve()
    else:
        goc = _nap("xuat_obsidian", "xuat_obsidian.py").goc_du_lieu(None)
    duong = Path(a.tep).expanduser() if a.tep else goc / "state" / _kt().TEN_TEP_UNG_VIEN
    hom_nay = dt.date.today()
    du_lieu, ly_do = doc_tep(duong)
    if ly_do is None and kiem_tep(du_lieu, hom_nay) is None:
        phan_loai, pmid_kho, ly_do_kho = doc_kho(goc, du_lieu)
    else:
        phan_loai, pmid_kho, ly_do_kho = None, None, None
    kq = chon(du_lieu, hom_nay, phan_loai, pmid_kho) if ly_do is None else {
        "do_duoc": False, "ly_do": ly_do, "phan_loai_do_duoc": False, "kho_do_duoc": False, "vao": [], "source_unavailable": [],
        "alerts": [], "da_co_trong_kho": [], "dem": {}, "tran_the": GHI_CHU_TRAN}
    if ly_do_kho:
        kq["ly_do_phan_loai"] = ly_do_kho
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=1, sort_keys=True))
    else:
        print("\n".join(dinh_dang(kq, a.toi_da, duong.name)))
    return ma_thoat(kq)


if __name__ == "__main__":
    sys.exit(main())
