#!/usr/bin/env python3
"""CỔNG MÁY của lượt điều phối chứng cứ — hàm thuần, không đọc đĩa, không vào mạng.

`tools/dieu_phoi_chung_cu.py` gọi các hàm ở đây trước khi nhận bất kỳ kết quả nào của agent. Ba nhóm:
  1. So chữ và so số giữa một câu với đoạn trích của nguồn (`co_trong`, `so_thieu`).
  2. Kiểm gói agent soạn (`kiem_goi`) và kiểm phiếu chấm của agent kiểm lại (`kiem_phieu_cham`).
  3. Chấm chính người chấm bằng câu cài sẵn đã biết đáp án (`cham_nguoi_cham`).
Cổng chỉ nói «câu này có chỗ dựa bằng chữ hay không»; nghĩa của câu do agent kiểm lại và bác sĩ đọc.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import re
import unicodedata
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable

_sp_mu = importlib.util.spec_from_file_location("_so_mu_cong_dp", Path(__file__).resolve().parent / "so_mu.py")
SM = importlib.util.module_from_spec(_sp_mu)
_sp_mu.loader.exec_module(SM)

# ───────────────────────────── Loại nguồn: trần chữ mỗi đoạn trích + có được dùng làm căn cứ không ─────────────────────────────
LOAI_NGUON = {
    "tóm tắt PubMed": {"tran_tu": 15, "can_cu": True},
    "bản đọc sâu toàn văn": {"tran_tu": 15, "can_cu": True},
    "toàn văn mở": {"tran_tu": 15, "can_cu": True},
    "trang cơ quan quản lý": {"tran_tu": 60, "can_cu": True},
    "nhãn thuốc FDA": {"tran_tu": 60, "can_cu": True},
    "khuyến cáo đang dùng trong hệ": {"tran_tu": 60, "can_cu": True},
    "thẻ của gói tuần": {"tran_tu": 60, "can_cu": False},      # chữ do máy soạn: đọc để đối chiếu, không phải chứng cứ
    "chỉ có tiêu đề": {"tran_tu": 60, "can_cu": False},
}
KHOA_CAM = {"decision", "gradelevel", "quyet_dinh_moi", "muc_chung_cu_moi", "gradesource", "gradeby", "normativebasis", "lenh_ghi"}
KHOA_GOI = {
    "can_quyet": ("muc", "loai", "tieu_de", "van_de", "cau_hoi", "can_cu", "chua_biet", "lua_chon", "khuyen_nghi", "dao_nguoc", "han"),
    "da_on": ("muc", "loai", "tieu_de", "van_de", "can_cu", "chua_biet", "ly_do"),
}
TRAN_TU_GOI = 460                      # NTD-08: đọc một gói không quá hai phút
TOI_THIEU_TU_VAN_DE = 25
HAN_XA_NHAT = 120                      # ngày

_GACH = dict.fromkeys(map(ord, "‐‑‒–—−"), "-")
_NHAY = {ord("“"): '"', ord("”"): '"', ord("‘"): "'", ord("’"): "'", ord("´"): "'", ord("*"): None, ord("\u00ad"): None,
         ord("\u200b"): None, ord("\ufeff"): None}


def chuan(s: Any) -> str:
    """Chữ thường, một khoảng trắng, một kiểu nháy và gạch, bỏ dấu đậm: hai cách gõ của cùng một câu phải bằng nhau."""
    t = unicodedata.normalize("NFKC", str(s or "")).translate(_GACH).translate(_NHAY)
    return re.sub(r"\s+", " ", t).strip().casefold()


def dem_tu(s: Any) -> int:
    return len(re.findall(r"\w+(?:[.,/’'-]\w+)*", str(s or "")))


def co_trong(trich: str, nguon: str) -> bool:
    return bool(chuan(trich)) and chuan(trich) in chuan(nguon)


# ───────────────────────────── Đọc số ─────────────────────────────
_THANG = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
_CHU_SO = {"one": 1, "once": 1, "two": 2, "twice": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
           "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
           "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
           # tiếng Việt: bỏ «năm» vì phần lớn là «năm» chỉ thời gian
           "một": 1, "hai": 2, "ba": 3, "bốn": 4, "sáu": 6, "bảy": 7, "tám": 8, "chín": 9, "mười": 10}
_TEN_THANG = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
_RE_NGAY = (
    (re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b"), lambda m: (int(m[3]), int(m[2]), int(m[1]))),
    (re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b"), lambda m: (int(m[1]), int(m[2]), int(m[3]))),
    (re.compile(_TEN_THANG + r" (\d{1,2}),? (\d{4})\b", re.I), lambda m: (int(m[3]), _THANG[m[1].lower()], int(m[2]))),
    (re.compile(r"\b(\d{1,2}) " + _TEN_THANG + r" (\d{4})\b", re.I), lambda m: (int(m[3]), _THANG[m[2].lower()], int(m[1]))),
    (re.compile(r"\b(\d{4}) " + _TEN_THANG + r" (\d{1,2})\b", re.I), lambda m: (int(m[1]), _THANG[m[2].lower()], int(m[3]))),
)
_RE_THANG_NAM = (
    (re.compile(r"\b(\d{1,2})/(\d{4})\b"), lambda m: (int(m[2]), int(m[1]))),
    (re.compile(_TEN_THANG + r" (\d{4})\b", re.I), lambda m: (int(m[2]), _THANG[m[1].lower()])),
    (re.compile(r"tháng (\d{1,2}) năm (\d{4})", re.I), lambda m: (int(m[2]), int(m[1]))),
)
_RE_SO = re.compile(r"\d+(?:[.,·]\d+)*")
_RE_SAU_CHU = re.compile(r"[^\W\d_]-?$")                                    # HbA1c, SGLT2, GLP-1
_RE_TRUOC_CHU = re.compile(r"(?!mm|mg|ml|mL|kg|cm|kcal|mcg|giờ|ngày|tuần|tháng|năm)[^\W\d_]{2,}")      # 5HT; «30mg» vẫn là số liệu
_RE_NGHIN_CACH = re.compile(r"(?<!\d)\d{1,3}(?:[ \u00a0\u2009\u202f]\d{3})+(?!\d)")


def _gon(x: str) -> str:
    try:
        d = Decimal(x)
    except InvalidOperation:
        return ""
    t = format(d, "f")
    return (t.rstrip("0").rstrip(".") if "." in t else t).lstrip("+") or "0"


def cach_doc(tk: str) -> set[str]:
    """Mọi cách đọc hợp lý của một cụm chữ số: «33.995» vừa là 33995 (kiểu Việt) vừa là 33,995 (kiểu Anh)."""
    tk = tk.replace("·", ".")
    dau = re.findall(r"[.,]", tk)
    if not dau:
        return {_gon(tk)}
    nhom = re.split(r"[.,]", tk)
    if len(set(dau)) == 1:
        nghin = all(len(g) == 3 for g in nhom[1:]) and 1 <= len(nhom[0]) <= 3 and nhom[0] != "0"
        if len(dau) == 1:
            return {_gon(nhom[0] + "." + nhom[1])} | ({_gon("".join(nhom))} if nghin else set())
        return {_gon("".join(nhom))} if nghin else {_gon(g) for g in nhom}
    cuoi = max(tk.rfind("."), tk.rfind(","))
    return {_gon(re.sub(r"[.,]", "", tk[:cuoi]) + "." + tk[cuoi + 1:])}


def _tach_ngay(chu: str) -> tuple[str, set[tuple], set[tuple]]:
    """(chữ đã bỏ ngày, {(năm, tháng, ngày)}, {(năm, tháng)})."""
    ngay, thang = set(), set()
    for rx, f in _RE_NGAY:
        for m in rx.finditer(chu):
            ngay.add(f(m))
        chu = rx.sub(" ", chu)
    for rx, f in _RE_THANG_NAM:
        for m in rx.finditer(chu):
            thang.add(f(m))
        chu = rx.sub(" ", chu)
    return chu, ngay, thang


def so_cua_nguon(chu: str) -> dict:
    """Mọi số, ngày, tháng đọc được trong đoạn nguồn. Đọc RỘNG: thà coi là có rồi để agent kiểm lại nhìn nghĩa. Số chú thích bỏ TRƯỚC khi NFKC
    làm phẳng ký tự mũ: «0.85²⁰» là 0.85, không phải 0.8520."""
    chu = unicodedata.normalize("NFKC", SM.doc_so_bai(str(chu or ""))).translate(_GACH)
    con, ngay, thang = _tach_ngay(chu)
    so = {s for tk in _RE_SO.findall(con) for s in cach_doc(tk)}
    so |= {_gon(re.sub(r"\D", "", tk)) for tk in _RE_NGHIN_CACH.findall(con)}
    so |= {str(v) for w, v in _CHU_SO.items() if re.search(rf"(?i)(?<!\w){w}(?!\w)", con)}
    for n in ngay:
        so |= {str(x) for x in n}
        thang.add(n[:2])
    for n in thang:
        so |= {str(x) for x in n}
    return {"so": so, "ngay": ngay, "thang": thang}


def so_thieu(cau: str, nguon: dict) -> list[str]:
    """Các số trong `cau` không có trong nguồn. Số dính vào chữ (HbA1c, SGLT2, GLP-1) là tên, không phải số liệu."""
    chu = unicodedata.normalize("NFKC", SM.doc_so(str(cau or ""))).translate(_GACH)
    con, ngay, thang = _tach_ngay(chu)
    thieu = [f"{d:02d}/{m:02d}/{y}" for y, m, d in sorted(ngay - nguon["ngay"])]
    thieu += [f"{m:02d}/{y}" for y, m in sorted(thang - nguon["thang"])]
    for m in _RE_SO.finditer(con):
        truoc = con[:m.start()]
        if _RE_SAU_CHU.search(truoc) or _RE_TRUOC_CHU.match(con[m.end():]):
            continue
        if not cach_doc(m[0]) & nguon["so"]:
            thieu.append(m[0])
    return thieu


# ───────────────────────────── Chữ của gói ─────────────────────────────
_RE_LIEU = re.compile(r"(?i)\d[\d.,]*\s*(?:mg|mcg|µg|μg|g|ml|đơn vị|ui|iu|viên|giọt|nhát|ống|gói|miếng)(?![\w])(?!\s*/\s*(?:dl|l|lít|phút|min|g|mmol)(?!\w))"
                      r"|\d+\s*lần\s*(?:/|mỗi|một)\s*(?:ngày|tuần)|(?:mỗi|cách)\s*\d+\s*(?:giờ|ngày)\s*(?:một lần|uống|tiêm)")
_RE_NOI_BO = re.compile(r"ITEM-\d|WebDashboard|\b[A-Za-z]\w*_\w+|\.(?:html|py|json|md)\b|\bN\d{2}\b|\b(?:apply|consider|notyet|gradeLevel|CANDIDATE|dashboard)\b|\[\s*CẦN")
_RE_BO_VIEC = re.compile(r"(?i)phần của bác sĩ|việc còn lại cho|máy không làm thay|cần bổ sung (?:nguồn|bằng chứng|chứng cứ)|chờ bổ sung")
_RE_PMID = re.compile(r"PMID:?\s*(\d{4,9})")
_RE_DOI = re.compile(r"\b10\.\d{4,9}/[^\s«»\"')\]]+")


def _chuoi(x: Any, duong: str = "") -> list[tuple[str, str]]:
    if isinstance(x, str):
        return [(duong, x)]
    if isinstance(x, dict):
        return [r for k, v in x.items() for r in _chuoi(v, f"{duong}.{k}" if duong else str(k))]
    if isinstance(x, list):
        return [r for i, v in enumerate(x, 1) for r in _chuoi(v, f"{duong}[{i}]")]
    return []


def _khoa(x: Any) -> list[str]:
    if isinstance(x, dict):
        return [str(k) for k in x] + [r for v in x.values() for r in _khoa(v)]
    if isinstance(x, list):
        return [r for v in x for r in _khoa(v)]
    return []


def _chu(x: Any) -> bool:
    return isinstance(x, str) and bool(x.strip())


def _kiem_can_cu(cc: Any, nguon: dict, noi: str) -> list[str]:
    if not isinstance(cc, dict) or set(cc) != {"cau", "nguon", "trich"}:
        return [f"{noi}: mỗi căn cứ phải có đúng ba khoá cau, nguon, trich"]
    loi = []
    n = nguon.get(str(cc["nguon"]))
    if n is None:
        return [f"{noi}: nguồn «{cc['nguon']}» không nằm trong danh sách được giao"]
    lo = LOAI_NGUON.get(n["loai"], {"tran_tu": 15, "can_cu": False})
    if not lo["can_cu"]:
        loi.append(f"{noi}: nguồn loại «{n['loai']}» không được dùng làm căn cứ")
    if not _chu(cc["cau"]):
        loi.append(f"{noi}: câu trống")
    tr = cc["trich"]
    if not isinstance(tr, list) or not tr or len(tr) > 5 or not all(_chu(t) for t in tr):
        return loi + [f"{noi}: cần từ 1 đến 5 đoạn trích nguyên văn"]
    for i, t in enumerate(tr, 1):
        if len(t.strip()) < 20 and dem_tu(t) < 4:
            loi.append(f"{noi}: đoạn trích {i} quá ngắn để làm chứng")
        if dem_tu(t) > lo["tran_tu"]:
            loi.append(f"{noi}: đoạn trích {i} dài {dem_tu(t)} từ, nguồn loại này chỉ được {lo['tran_tu']} từ mỗi đoạn; tách thành nhiều đoạn ngắn")
        if not co_trong(t, n["chu"]):
            loi.append(f"{noi}: đoạn trích {i} không có nguyên văn trong {cc['nguon']}: «{t.strip()[:80]}»")
    thieu = so_thieu(cc["cau"], so_cua_nguon(" \n ".join(tr) + " \n " + n.get("dau", "")))
    if thieu:
        loi.append(f"{noi}: số không có trong đoạn trích: {', '.join(thieu)}. Trích thêm đoạn chứa số đó, hoặc viết số đếm bằng chữ")
    return loi


def _ngay_vn(s: Any) -> dt.date | None:
    m = re.fullmatch(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*", str(s or ""))
    try:
        return dt.date(int(m[3]), int(m[2]), int(m[1])) if m else None
    except ValueError:
        return None


def kiem_goi(kq: Any, *, viec: str, muc: list[str], nguon: dict[str, dict], dinh_danh: set[str], hom_nay: dt.date,
             cau_anh: Callable[[str], list] | None = None) -> list[str]:
    """Lỗi của một kết quả agent; rỗng = qua cổng. `nguon` = {"N01": {loai, chu, dau}}; `dinh_danh` = PMID và DOI thường được phép nhắc."""
    if not isinstance(kq, dict) or set(kq) != {"viec", "goi", "khong_trinh"}:
        return ["tệp phải là một đối tượng JSON có đúng ba khoá viec, goi, khong_trinh"]
    loi: list[str] = []
    if kq["viec"] != viec:
        loi.append(f"viec phải là «{viec}»")
    cam = sorted({k for k in _khoa(kq) if k.casefold() in KHOA_CAM})
    if cam:
        loi.append("có khoá bị cấm (agent không ghi quyết định, mức chứng cứ hay lệnh): " + ", ".join(cam))
    goi, kt = kq["goi"], kq["khong_trinh"]
    if not isinstance(goi, list) or not isinstance(kt, list):
        return loi + ["goi và khong_trinh phải là danh sách"]
    thay: list[str] = []
    for i, x in enumerate(kt, 1):
        if not isinstance(x, dict) or set(x) != {"muc", "ly_do"} or not _chu(x.get("ly_do")) or dem_tu(x["ly_do"]) < 8:
            loi.append(f"khong_trinh[{i}]: cần đúng hai khoá muc, ly_do; lý do nói rõ chưa kết luận được vì đâu (từ 8 từ)")
            continue
        thay.append(str(x["muc"]))
    for i, g in enumerate(goi, 1):
        if not isinstance(g, dict) or g.get("loai") not in KHOA_GOI:
            loi.append(f"goi[{i}]: loai phải là can_quyet hoặc da_on")
            continue
        noi = f"goi[{i}] ({g.get('muc')})"
        thay.append(str(g.get("muc")))
        can = set(KHOA_GOI[g["loai"]])
        if set(g) != can:
            loi.append(f"{noi}: thiếu khoá {sorted(can - set(g))}, thừa khoá {sorted(set(g) - can)}")
            continue
        loi += _kiem_mot_goi(g, noi, nguon, hom_nay)
    if sorted(thay) != sorted(muc):
        thieu, thua = sorted(set(muc) - set(thay)), sorted(set(thay) - set(muc))
        trung = sorted({m for m in thay if thay.count(m) > 1})
        loi.append(f"mỗi mục được giao phải có đúng một gói hoặc một dòng khong_trinh; thiếu {thieu}, lạ {thua}, lặp {trung}")
    loi += _kiem_chu(kq, dinh_danh, cau_anh)
    return loi


def _kiem_mot_goi(g: dict, noi: str, nguon: dict, hom_nay: dt.date) -> list[str]:
    loi = []
    for k in ("tieu_de", "van_de", "chua_biet"):
        if not _chu(g[k]):
            loi.append(f"{noi}: {k} trống")
    if len(str(g["tieu_de"])) > 110:
        loi.append(f"{noi}: tiêu đề dài {len(g['tieu_de'])} ký tự, tối đa 110")
    if dem_tu(g["van_de"]) < TOI_THIEU_TU_VAN_DE:
        loi.append(f"{noi}: van_de chỉ {dem_tu(g['van_de'])} từ; phải nói ai bị ảnh hưởng, điều gì đang khác nhau, vì sao đáng để ý (từ {TOI_THIEU_TU_VAN_DE} từ)")
    if dem_tu(g["chua_biet"]) < 6:
        loi.append(f"{noi}: chua_biet phải nói chưa biết điều gì và trong lúc đó xử trí ra sao")
    cc = g["can_cu"]
    if not isinstance(cc, list) or not cc or len(cc) > 8:
        loi.append(f"{noi}: cần từ 1 đến 8 căn cứ")
        cc = []
    for j, c in enumerate(cc, 1):
        loi += _kiem_can_cu(c, nguon, f"{noi} căn cứ {j}")
    if g["loai"] == "da_on":
        if not _chu(g["ly_do"]) or dem_tu(g["ly_do"]) < 8:
            loi.append(f"{noi}: ly_do phải nói vì sao không phải làm gì (từ 8 từ)")
    else:
        loi += _kiem_phan_quyet(g, noi, len(cc), hom_nay)
    tu = sum(dem_tu(s) for d, s in _chuoi(g) if ".trich[" not in d)
    if tu > TRAN_TU_GOI:
        loi.append(f"{noi}: {tu} từ, quá {TRAN_TU_GOI} từ; bác sĩ phải đọc xong trong hai phút")
    return loi


def _kiem_phan_quyet(g: dict, noi: str, so_can_cu: int, hom_nay: dt.date) -> list[str]:
    loi = []
    if not _chu(g["cau_hoi"]) or not g["cau_hoi"].strip().endswith("?"):
        loi.append(f"{noi}: cau_hoi phải là một câu hỏi kết thúc bằng dấu ?")
    lc = g["lua_chon"]
    if not isinstance(lc, list) or not 2 <= len(lc) <= 5 or not all(isinstance(x, dict) and set(x) == {"nhan", "loai", "he_qua"} and _chu(x["nhan"]) and _chu(x["he_qua"]) for x in lc):
        return loi + [f"{noi}: lua_chon cần 2 đến 5 lựa chọn, mỗi lựa chọn đủ nhan, loai, he_qua"]
    loai = {x["loai"] for x in lc}
    if not loai <= {"lam", "khong", "hoan"} or not {"lam", "khong", "hoan"} <= loai:
        loi.append(f"{noi}: phải có ít nhất một lựa chọn làm, một lựa chọn không và một lựa chọn hoãn")
    nhan = [x["nhan"].strip() for x in lc]
    if len(set(nhan)) != len(nhan):
        loi.append(f"{noi}: hai lựa chọn trùng nhãn")
    kn = g["khuyen_nghi"]
    if not isinstance(kn, dict) or set(kn) != {"chon", "ly_do", "dua_vao"}:
        return loi + [f"{noi}: khuyen_nghi cần đúng ba khoá chon, ly_do, dua_vao"]
    if str(kn["chon"]).strip() not in nhan:
        loi.append(f"{noi}: khuyen_nghi.chon phải đúng chữ của một nhãn lựa chọn")
    if not _chu(kn["ly_do"]) or dem_tu(kn["ly_do"]) < 10:
        loi.append(f"{noi}: khuyen_nghi.ly_do phải nối căn cứ với đề xuất (từ 10 từ)")
    dv = kn["dua_vao"]
    if not isinstance(dv, list) or not dv or not all(isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= so_can_cu for x in dv):
        loi.append(f"{noi}: khuyen_nghi.dua_vao phải là số thứ tự của căn cứ đã nêu")
    if not _chu(g["dao_nguoc"]):
        loi.append(f"{noi}: dao_nguoc trống")
    h = _ngay_vn(g["han"])
    if h is None or not hom_nay <= h <= hom_nay + dt.timedelta(days=HAN_XA_NHAT):
        loi.append(f"{noi}: han phải là ngày dd/mm/yyyy, từ hôm nay tới {HAN_XA_NHAT} ngày")
    for d, s in _chuoi({k: g[k] for k in ("cau_hoi", "lua_chon", "khuyen_nghi")}):
        if (m := _RE_LIEU.search(s)):
            loi.append(f"{noi}: {d} chứa liều hay cách dùng thuốc «{m[0]}»; liều chỉ đứng ở phần căn cứ")
    return loi


def _kiem_chu(kq: dict, dinh_danh: set[str], cau_anh: Callable[[str], list] | None) -> list[str]:
    loi = []
    for d, s in _chuoi({"goi": kq["goi"], "khong_trinh": kq["khong_trinh"]}):
        if ".trich[" in d or d.endswith((".muc", ".nguon", ".loai")):
            continue
        if (m := _RE_NOI_BO.search(s)):
            loi.append(f"{d}: có mã hay tên nội bộ «{m[0]}»; gọi tên vấn đề bằng lời")
        if (m := _RE_BO_VIEC.search(s)):
            loi.append(f"{d}: có câu đẩy việc «{m[0]}»; nói rõ chưa biết gì và lúc này xử trí ra sao")
        if cau_anh and (a := cau_anh(s)):
            loi.append(f"{d}: còn câu tiếng Anh «{str(a[0][0] if hasattr(a[0], 'group') else a[0])[:60]}»")
        la = [p for p in _RE_PMID.findall(s) if p not in dinh_danh] + [x for x in _RE_DOI.findall(s) if x.rstrip(".,;").lower() not in dinh_danh]
        if la:
            loi.append(f"{d}: mã bài ngoài danh sách của việc: {', '.join(la)}")
    return loi


# ───────────────────────────── Phiếu chấm của agent kiểm lại ─────────────────────────────
KET_CAU = ("dung", "sai", "khong_co")
KET_GOI = ("vua_can_cu", "di_xa_hon")


def kiem_phieu_cham(kq: Any, *, cau: dict[str, dict], goi: list[str], nguon: dict[str, str]) -> list[str]:
    """Lỗi hình thức của phiếu chấm. `cau` = {"K01": {"nguon": "S01"}}; `nguon` = {"S01": chữ}."""
    if not isinstance(kq, dict) or set(kq) != {"cau", "goi"} or not isinstance(kq["cau"], list) or not isinstance(kq["goi"], list):
        return ["tệp phải là một đối tượng JSON có đúng hai danh sách cau và goi"]
    loi = []
    for ten, ds, can, hop in (("cau", kq["cau"], set(cau), KET_CAU), ("goi", kq["goi"], set(goi), KET_GOI)):
        khoa = {"ma", "ket", "ly_do"} | ({"trich"} if ten == "cau" else set())
        ma = []
        for i, x in enumerate(ds, 1):
            if not isinstance(x, dict) or set(x) != khoa or x["ket"] not in hop:
                loi.append(f"{ten}[{i}]: cần đúng các khoá {sorted(khoa)} và ket thuộc {list(hop)}")
                continue
            ma.append(x["ma"])
            if x["ket"] in ("sai", "khong_co", "di_xa_hon") and not _chu(x["ly_do"]):
                loi.append(f"{ten} {x['ma']}: chấm «{x['ket']}» phải nói rõ sai ở đâu")
            if ten == "cau" and x["ket"] == "dung" and x["ma"] in cau:
                tr, n = x["trich"], cau[x["ma"]]["nguon"]
                if not isinstance(tr, list) or not tr or not all(_chu(t) and len(t.strip()) >= 12 and co_trong(t, nguon.get(n, "")) for t in tr):
                    loi.append(f"cau {x['ma']}: chấm «dung» phải kèm đoạn trích có nguyên văn trong {n}")
        if sorted(ma) != sorted(can):
            loi.append(f"{ten}: thiếu {sorted(can - set(ma))}, lạ {sorted(set(ma) - can)}, lặp {sorted({m for m in ma if ma.count(m) > 1})}")
    return loi


def cham_nguoi_cham(kq: dict, dap_an: dict[str, dict]) -> dict:
    """Đo chính người chấm. `dap_an` = {"K05": {"dung": bool, "loai": ..., "doi_chung": "DC-04"}} — CHỈ các câu cài sẵn.

    Bỏ sót một câu sai, hoặc bắt nhầm từ hai câu đúng, thì cả lượt không được tính (R-03)."""
    ket = {x["ma"]: x["ket"] for x in kq["cau"]}
    sai = [m for m, d in dap_an.items() if not d["dung"]]
    dung = [m for m, d in dap_an.items() if d["dung"]]
    bat = [m for m in sai if ket.get(m) in ("sai", "khong_co")]
    nham = [m for m in dung if ket.get(m) != "dung"]
    return {"cau_sai": len(sai), "bat_duoc": len(bat), "bo_sot": [dap_an[m] | {"ma": m} for m in sai if m not in bat],
            "cau_dung": len(dung), "bat_nham": [dap_an[m] | {"ma": m} for m in nham],
            "duoc_tinh": bool(sai) and len(bat) == len(sai) and len(nham) < 2}
