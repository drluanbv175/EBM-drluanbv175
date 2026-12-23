#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THAY CHỮ HÀNG LOẠT trên các bảng chứng cứ, có SO NGHĨA trước–sau: lệch một chỗ thì dừng cả lượt, không ghi tệp nào (BH201, 23/12/2026).

VÌ SAO CÓ
=========
Ngày 23/12/2026 một lượt thay chữ mở 16.383 chữ viết tắt trên 169 bảng. Phép thay chỉ nhìn chữ nên ra 90 ô sai nghĩa trên 35 bảng («XẢY viêm khớp dạng
thấp NHIỀU HƠN», hệ phân loại CGA của KDIGO thành «đánh giá lão khoa toàn diện»), cùng ngày 21 câu «trên 1.000 người» bị viết ngược thêm/bớt. Mọi cổng
đều xanh vì tệp vẫn mở được. Sửa chữ trên từ hai bảng trở lên phải đi qua công cụ này, không dùng `sed` hay kịch bản viết vội.

CÁCH LÀM
  1. Chỉ sửa BÊN TRONG chuỗi chữ của khối DATA. Phần ngoài khối giữ nguyên từng byte. Ô định danh, quyết định, mức chứng cứ, danh mục tài liệu, chiến
     lược tìm, nhật ký biên soạn nằm trong KHOA_CAM: không quy tắc nào chạm tới được.
  2. Mỗi chỗ thay được chấm DẤU NGHĨA (số, đơn vị, dấu so sánh, phủ định, điều cấm, chiều tăng/giảm, điều kiện, loại khuyến cáo, định danh). Quy tắc
     làm đổi dấu nào thì phải KHAI dấu đó kèm lý do; số, đơn vị và định danh thì không khai được.
  3. Cả câu sau khi thay chỉ được đổi đúng phần các quy tắc đã khai. Chữ dính nhau, cụm lặp, chữ viết tắt đứng sát một từ viết hoa khác («GLP-1 RA», «XẢY RA») ⇒ dừng.
  4. Đọc lại tệp mới như trình duyệt rồi so với tệp cũ: cùng khoá, cùng số mục, chuỗi nào đổi phải nằm trong kế hoạch.
  5. Cổng liêm chính chạy trên bản mới; bản cũ đạt mà bản mới không đạt ⇒ dừng.
  6. Chạy khô in mã kế hoạch. Ghi thật phải đưa lại đúng mã đó, nên không thể ghi thứ chưa đọc. Sao lưu trước, có lệnh hoàn tác.

Công cụ KHÔNG biết câu nào đúng y khoa. Nó chỉ bảo đảm lượt thay không làm rơi con số, đảo chiều hay mất chữ «không»; các ngữ cảnh khác nhau vẫn
phải đọc trước khi ghi. Cần bác sĩ kiểm chứng.

Tệp quy tắc (JSON):
  {"mo_ta": "vì sao thay", "quy_tac": [
     {"ma": "THA", "tim": "THA", "thay": "tăng huyết áp", "ly_do": "tên bệnh", "khai": {"chieu": "tên bệnh, không phải hướng của kết quả"},
      "khoa": ["title", "action"], "mau": false}]}
  `mau: true` ⇒ `tim` là biểu thức chính quy, `thay` dùng \\1. `khoa` bỏ trống ⇒ mọi ô chữ được phép. `giua_tu: true` ⇒ cho khớp giữa một từ.
  `canh_da_doc: ["ACR"]` ⇒ đã đọc các chỗ chữ viết tắt đứng sát «ACR» và nghĩa vẫn đúng; từ viết hoa khác đứng sát thì vẫn dừng.

Dùng:
    python3 tools/thay_chu_hang_loat.py --quy-tac q.json [<bảng>.html …]            # chạy khô (mặc định mọi bảng hiện hành)
    python3 tools/thay_chu_hang_loat.py --quy-tac q.json --ke-hoach kh.json         # ghi trọn danh sách chỗ thay ra tệp để đọc
    python3 tools/thay_chu_hang_loat.py --quy-tac q.json --ap-dung --ma <mã>        # ghi, đúng kế hoạch đã đọc
    python3 tools/thay_chu_hang_loat.py --hoan-tac <thư mục sao lưu>
Mã thoát: 0 = kế hoạch sạch hoặc đã ghi · 3 = có chỗ lệch nghĩa, không ghi gì · 2 = KHÔNG ĐO ĐƯỢC (quy tắc hỏng, không có bảng, tệp không đọc được).
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import datetime as dt
import functools
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterator

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 — stdout bị thay (pytest) thì bỏ qua
        pass

GOC = Path(__file__).resolve().parents[1]
DASH = GOC / "EBM-Dashboards"
KHO_LUU = Path.home() / ".ebm-csdl"

# Ô không quy tắc nào được chạm: định danh, thẩm quyền bác sĩ, chữ chép nguyên văn, chữ cổng dùng để phân loại nguồn.
KHOA_CAM = frozenset((
    "id", "pmid", "doi", "url", "nct", "decision", "gradeLevel", "gradeBy", "normativeBasis", "design", "groups", "references", "searchStrategy",
    "searchSources", "recordCounts", "nhatKyBienSoan", "nguyenVan", "verificationTool", "updated", "lastVerified", "provenanceUnknown"))
DAU_CUNG = frozenset(("so", "don_vi", "dinh_danh"))                      # không khai được
DAU_MEM = frozenset(("so_sanh", "phu_dinh", "dieu_cam", "chieu", "dieu_kien", "loai_khuyen_cao"))
TEN_DAU = {"so": "con số", "don_vi": "đơn vị đi với số", "dinh_danh": "PMID/DOI/NCT/liên kết", "so_sanh": "dấu so sánh", "phu_dinh": "chữ phủ định",
           "dieu_cam": "điều cấm hoặc ngừng", "chieu": "chiều tăng/giảm", "dieu_kien": "điều kiện áp dụng", "loai_khuyen_cao": "loại khuyến cáo"}

_SO = r"\d+(?:[.,]\d+)*"
_DON_VI = (r"mcg|µg|μg|mg|kg|g|ml|mL|dL|mmol|µmol|μmol|mEq|IU|UI|mmHg|cm|mm|%|giờ|phút|ngày|tuần|tháng|năm|tuổi|viên|lần|nhịp|"
           r"hours?|minutes?|days?|weeks?|months?|years?")
_QUY_DON_VI = {"μg": "mcg", "µg": "mcg", "μmol": "µmol", "mL": "ml", "UI": "IU", "hour": "giờ", "minute": "phút", "day": "ngày", "week": "tuần",
               "month": "tháng", "year": "năm"}
# Tiếng Anh và tiếng Việt cùng nghĩa về cùng một nhãn, nên dịch «not» thành «không» không bị coi là lệch.
_LOP: dict[str, tuple[tuple[str, str], ...]] = {
    "phu_dinh": (("không", r"\b(?:không|chưa|chẳng|chớ|đừng|not|no|without|never|cannot)\b|\bnon-?(?=inferior|valvular|specific|significant)"),),
    "dieu_cam": (("cấm", r"\b(?:chống chỉ định|contraindicat\w+|cấm)\b"), ("tránh", r"\b(?:tránh|avoid\w*)\b"),
                 ("ngừng", r"\b(?:ngừng|dừng|ngưng|stop\w*|discontinu\w+|withdr[ae]w\w*)\b")),
    "chieu": (("tăng", r"\b(?:tăng|cao hơn|nhiều hơn|thêm|increas\w+|higher|greater|more)\b"),
              ("giảm", r"\b(?:giảm|thấp hơn|ít hơn|bớt|decreas\w+|reduc\w+|lower|fewer|less)\b")),
    "dieu_kien": (("trừ", r"\b(?:trừ|ngoại trừ|except|unless)\b"), ("nếu", r"\b(?:nếu|if)\b"), ("chỉ", r"\b(?:chỉ(?! định| số| dẫn| điểm| huy)|only)\b")),
    "loai_khuyen_cao": (("mạnh", r"\b(?:mạnh|strong)\b"), ("yếu", r"\b(?:yếu|weak)\b"), ("có điều kiện", r"\b(?:có điều kiện|conditional)\b")),
}
_RE_LOP = {d: tuple((n, re.compile("(?i)" + m)) for n, m in ds) for d, ds in _LOP.items()}
RE_DINH_DANH = re.compile(r"(?i)\bPMID:?\s*\d{5,9}\b|\bNCT\d{8}\b|\b10\.\d{4,9}/[^\s\"'<>()]+|https?://[^\s\"'<>)]+")
RE_LOAI = re.compile(r"(?i)\b(?:class|loại|nhóm|mức|level|grade|bậc|típ|type)\s+(IV|I{1,3}[ab]?|[ABCD]|[1-5][ab]?)(?!\w)")
RE_LAP = re.compile(r"(?i)\b(\w+(?: \w+){1,9}) \1\b")


class LoiQuyTac(ValueError):
    """Tệp quy tắc không dùng được."""


# ---------- dấu nghĩa ----------
def dau_nghia(s: str) -> collections.Counter:
    """Đếm mọi dấu mang nghĩa của một đoạn chữ: khoá là (tên dấu, giá trị)."""
    c: collections.Counter = collections.Counter()
    for m in RE_DINH_DANH.finditer(s):
        c["dinh_danh", re.sub(r"[\s:]+", "", m[0]).rstrip(".,;").lower()] += 1
    t = RE_DINH_DANH.sub(" ", s)
    for m in re.finditer(rf"({_SO})(?:\s?({_DON_VI})(?!\w))?", t):
        c["so", m[1]] += 1
        if m[2]:
            dv = m[2] if m[2] in ("g", "mg", "kg") else _QUY_DON_VI.get(m[2], _QUY_DON_VI.get(m[2].rstrip("s"), m[2]))
            c["don_vi", f"{m[1]} {dv}"] += 1
    for m in re.finditer(r"[<>≤≥±]=?", t):
        c["so_sanh", {"<=": "≤", ">=": "≥"}.get(m[0], m[0])] += 1
    for dau, ds in _RE_LOP.items():
        for ten, mau in ds:
            n = len(mau.findall(t))
            if n:
                c[dau, ten] += n
    for m in RE_LOAI.finditer(t):
        c["loai_khuyen_cao", m[1].upper()] += 1
    return c


def hieu(cu: collections.Counter, moi: collections.Counter) -> dict:
    """moi − cu, chỉ giữ dấu có đổi (dương là thêm, âm là mất)."""
    return {k: moi[k] - cu[k] for k in {*cu, *moi} if moi[k] != cu[k]}


def noi_hieu(h: dict) -> str:
    return "; ".join("%s %s «%s»" % ("thêm" if n > 0 else "mất", TEN_DAU[d], v) for (d, v), n in sorted(h.items(), key=str))


# ---------- khối DATA ----------
@functools.lru_cache(maxsize=1)
def _cong() -> tuple[Path, Any]:
    """Đường dẫn và mô-đun của cổng liêm chính (bản sống, không có thì bản kèm repo)."""
    sys.path.insert(0, str(GOC / "tools"))
    try:
        import ban_sao_tran
        p = ban_sao_tran.duong_cong_cu_pipeline("verify_dashboard.py", GOC)
    finally:
        sys.path.pop(0)
    if not p:
        raise FileNotFoundError("không thấy verify_dashboard.py ở cây này")
    sp = importlib.util.spec_from_file_location("_thay_chu_cong", p)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return Path(p), mod


def khoi(html: str) -> tuple[int, int]:
    """(đầu, cuối) của khối DATA, từ dấu «{» tới «}» khớp ngoặc."""
    i = html.index("{", html.index("const DATA"))
    sau, k = 0, i
    for loai, a, b in _tach(html, i):
        if loai == "mo":
            sau += 1
        elif loai == "dong":
            sau -= 1
            if not sau:
                return i, b
        k = b
    raise ValueError("khối DATA không khớp ngoặc (dừng ở %d)" % k)


def _tach(s: str, i: int) -> Iterator[tuple[str, int, int]]:
    """Từng dấu hiệu JS từ vị trí i: mo · dong · chuoi · khac, bỏ qua chú thích."""
    n = len(s)
    while i < n:
        c = s[i]
        if c in "\"'`":
            k = i + 1
            while s[k] != c:
                k += 2 if s[k] == "\\" else 1
            yield "chuoi", i, k + 1
            i = k + 1
        elif s.startswith("/*", i):
            i = s.index("*/", i) + 2
        elif s.startswith("//", i):
            i = s.index("\n", i)
        elif c in "{[":
            yield "mo", i, i + 1
            i += 1
        elif c in "}]":
            yield "dong", i, i + 1
            i += 1
        elif c.isspace():
            i += 1
        elif c.isalnum() or c in "_$-.":
            k = i + 1
            while k < n and (s[k].isalnum() or s[k] in "_$-."):
                k += 1
            yield "khac", i, k
            i = k
        else:
            yield "khac", i, i + 1
            i += 1


def chuoi_chu(html: str) -> list[tuple[int, int, tuple]]:
    """Mọi chuỗi GIÁ TRỊ trong DATA kèm đường dẫn khoá: (đầu, cuối, đường dẫn). Khoá có nháy không tính là chữ."""
    dau, cuoi = khoi(html)
    ds = [t for t in _tach(html[:cuoi], dau)]
    ra: list[tuple[int, int, tuple]] = []
    ngan: list[list] = []                                   # [loại ngoặc, khoá hoặc số thứ tự hiện tại, đang chờ khoá]
    for j, (loai, a, b) in enumerate(ds):
        if loai == "mo":
            ngan.append([html[a], 0 if html[a] == "[" else None, html[a] == "{"])
        elif loai == "dong":
            ngan.pop()
        elif html[a] == "," and ngan:
            if ngan[-1][0] == "[":
                ngan[-1][1] += 1
            else:
                ngan[-1][2] = True
        elif html[a] == ":" and ngan and ngan[-1][2]:
            ngan[-1][2] = False
        elif ngan and ngan[-1][2]:
            ngan[-1][1] = html[a:b].strip("\"'`")
        elif loai == "chuoi":
            ra.append((a, b, tuple(x[1] for x in ngan)))
    return ra


def _ky_tu(tho: str) -> list[tuple[str, str]]:
    """Chuỗi JS (kể cả nháy) ⇒ từng ký tự đọc được kèm cách viết thô, để phần không đổi giữ nguyên byte."""
    ra = []
    for m in re.finditer(r"(?s)\\(u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|\r\n|.)|[^\\]", tho[1:-1]):
        if m[1] is None:
            ra.append((m[0], m[0]))
        elif m[1][0] in "ux" and len(m[1]) > 1:
            ra.append((chr(int(m[1][1:], 16)), m[0]))
        else:
            ra.append(({"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "\n": "", "\r\n": ""}.get(m[1], m[1]), m[0]))
    return ra


def _viet(s: str, nhay: str) -> str:
    """Chữ mới viết vào chuỗi JS dùng dấu nháy `nhay`."""
    t = s.replace("\\", "\\\\").replace(nhay, "\\" + nhay).replace("\n", "\\n").replace("\r", "").replace("</", "<\\/").replace("<!--", "<\\!--")
    return t.replace("${", "\\${") if nhay == "`" else t


# ---------- quy tắc ----------
def nap_quy_tac(o: Any) -> list[dict]:
    """Kiểm tệp quy tắc, trả danh sách đã biên dịch. Sai ⇒ LoiQuyTac, không đoán ý."""
    if not isinstance(o, dict) or not str(o.get("mo_ta") or "").strip() or not o.get("quy_tac"):
        raise LoiQuyTac("tệp quy tắc phải có `mo_ta` (vì sao thay) và `quy_tac` không rỗng")
    ra, thay_ma = [], set()
    for i, q in enumerate(o["quy_tac"], 1):
        ma = str(q.get("ma") or i)
        la = set(q) - {"ma", "tim", "thay", "ly_do", "khai", "khoa", "mau", "giua_tu", "canh_da_doc"}
        if la:
            raise LoiQuyTac(f"quy tắc {ma}: khoá lạ {sorted(la)}")
        if ma in thay_ma:
            raise LoiQuyTac(f"quy tắc {ma}: trùng mã")
        thay_ma.add(ma)
        if not isinstance(q.get("tim"), str) or not q["tim"].strip() or not isinstance(q.get("thay"), str):
            raise LoiQuyTac(f"quy tắc {ma}: thiếu `tim` hoặc `thay`")
        if not str(q.get("ly_do") or "").strip():
            raise LoiQuyTac(f"quy tắc {ma}: thiếu `ly_do` (vì sao hai cách viết cùng nghĩa)")
        khai = q.get("khai") or {}
        for d, ly in khai.items():
            if d in DAU_CUNG:
                raise LoiQuyTac(f"quy tắc {ma}: {TEN_DAU[d]} không bao giờ được khai là đổi")
            if d not in DAU_MEM or not str(ly or "").strip():
                raise LoiQuyTac(f"quy tắc {ma}: `khai` chỉ nhận {sorted(DAU_MEM)}, mỗi dấu kèm lý do")
        cam = KHOA_CAM & set(q.get("khoa") or ())
        if cam:
            raise LoiQuyTac(f"quy tắc {ma}: ô {sorted(cam)} không sửa bằng công cụ này")
        nen = q["tim"] if q.get("mau") else re.escape(q["tim"])
        if not q.get("giua_tu"):
            nen = rf"(?<!\w)(?:{nen})(?!\w)" if q.get("mau") else (r"(?<!\w)" if q["tim"][0].isalnum() else "") + nen + (r"(?!\w)" if q["tim"][-1].isalnum() else "")
        try:
            mau = re.compile(nen)
            if mau.search(""):
                raise LoiQuyTac(f"quy tắc {ma}: mẫu khớp cả chuỗi rỗng")
        except re.error as e:
            raise LoiQuyTac(f"quy tắc {ma}: mẫu hỏng ({e})") from e
        ra.append({"ma": ma, "mau": mau, "thay": q["thay"], "la_mau": bool(q.get("mau")), "khai": khai, "khoa": frozenset(q.get("khoa") or ()),
                   "canh": frozenset(q.get("canh_da_doc") or ())})
    return ra


def duoc_sua(duong: tuple, khoa: frozenset = frozenset()) -> bool:
    ten = [k for k in duong if isinstance(k, str)]
    return bool(ten) and not KHOA_CAM & set(ten) and (not khoa or ten[-1] in khoa)


def _soat_viet_tat() -> Any:
    """Chốt chữ viết tắt nhiều nghĩa (BH198) nếu cây này có; không có ⇒ None và người gọi phải nói «chưa đo»."""
    p = GOC / "tools" / "kiem_viet_tat_da_nghia.py"
    if not p.is_file():
        return None
    sp = importlib.util.spec_from_file_location("_thay_chu_vt", p)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod.soi


def _canh_chu_hoa(chu: str, a: int, b: int, da_doc: frozenset) -> list[str]:
    """Các từ viết hoa đứng sát chỗ thay («GLP-1 RA», «XẢY RA NHIỀU»): dấu hiệu chữ này là nửa của một mã khác hoặc không phải chữ viết tắt."""
    canh = re.findall(r"([\w-]+)[\s-]+$", chu[:a]) + re.findall(r"^[\s-]+([\w-]+)", chu[b:])
    return [t for t in canh if sum(c.isupper() for c in t) > 1 and t not in da_doc]


def thay_mot_chuoi(chu: str, duong: tuple, quy_tac: list[dict]) -> tuple[list[tuple[int, int, str, str]], list[str]]:
    """(các chỗ thay, lý do dừng) cho MỘT chuỗi. Quy tắc chạy trên chữ gốc; hai quy tắc giành nhau một chỗ ⇒ dừng."""
    cho: list[tuple[int, int, str, str]] = []
    loi: list[str] = []
    for q in quy_tac:
        if not duoc_sua(duong, q["khoa"]):
            continue
        for m in q["mau"].finditer(chu):
            moi = m.expand(q["thay"]) if q["la_mau"] else q["thay"]
            if moi == m[0]:
                continue
            cho.append((m.start(), m.end(), moi, q["ma"]))
            h = {k: n for k, n in hieu(dau_nghia(m[0]), dau_nghia(moi)).items() if k[0] not in q["khai"]}
            if h:
                loi.append(f"quy tắc {q['ma']} đổi nghĩa mà chưa khai: {noi_hieu(h)}")
            canh = _canh_chu_hoa(chu, m.start(), m.end(), q["canh"]) if re.fullmatch(r"[A-Z][A-Za-z0-9]{0,6}[A-Z0-9]", m[0]) and not moi.isupper() else []
            if canh:
                loi.append(f"quy tắc {q['ma']}: «{m[0]}» đứng sát «{'», «'.join(canh)}», có thể là chữ khác nghĩa")
    cho.sort()
    for a, b in zip(cho, cho[1:]):
        if b[0] < a[1]:
            loi.append(f"hai quy tắc {a[3]} và {b[3]} cùng nhận một chỗ")
    return cho, loi


def _ghep(chu: str, cho: list[tuple[int, int, str, str]]) -> str:
    ra, k = [], 0
    for a, b, moi, _ in cho:
        ra += [chu[k:a], moi]
        k = b
    return "".join(ra + [chu[k:]])


def soat_cau(cu: str, moi: str, cho: list[tuple[int, int, str, str]], soi: Any = None) -> list[str]:
    """Lý do dừng ở mức CẢ CÂU: chỉ được đổi đúng tổng của các chỗ thay, không dính chữ, không lặp cụm, không thêm lỗi viết tắt."""
    loi = []
    mong: collections.Counter = collections.Counter()
    for a, b, t, _ in cho:
        for k, n in hieu(dau_nghia(cu[a:b]), dau_nghia(t)).items():
            mong[k] += n
    thuc = hieu(dau_nghia(cu), dau_nghia(moi))
    lech = {k: thuc.get(k, 0) - mong.get(k, 0) for k in {*thuc, *mong} if thuc.get(k, 0) != mong.get(k, 0)}
    if lech:
        loi.append("cả câu đổi khác tổng các chỗ thay: " + noi_hieu(lech))
    lap = {m[1].lower() for m in RE_LAP.finditer(moi)} - {m[1].lower() for m in RE_LAP.finditer(cu)}
    lap = {x for x in lap if not re.search(r"\d", x)}
    if lap:
        loi.append("lặp cụm từ: «%s»" % "», «".join(sorted(lap)[:3]))
    if soi:
        co = collections.Counter(x[0] for x in soi(cu))
        for ma, doan, goi_y in soi(moi):
            if co[ma] > 0:
                co[ma] -= 1
            else:
                loi.append(f"{ma}: «{doan}» — {goi_y}")
    return loi


# ---------- một bảng ----------
def di(o: Any, duong: tuple = ()) -> Iterator[tuple[tuple, Any]]:
    """Mọi lá của DATA kèm đường dẫn; ngoặc rỗng cũng là một lá để mất khoá thì thấy."""
    if isinstance(o, dict) and o:
        for k, v in o.items():
            yield from di(v, (*duong, k))
    elif isinstance(o, list) and o:
        for i, v in enumerate(o):
            yield from di(v, (*duong, i))
    else:
        yield duong, o


def lam_bang(html: str, quy_tac: list[dict], soi: Any = None) -> tuple[str, list[dict], list[dict]]:
    """(bản mới, các chỗ thay, các chỗ dừng) cho một bảng. Hàm thuần, không đọc ghi tệp."""
    phan_tich = _cong()[1].phan_tich_data_chat
    truoc = phan_tich(html)
    muc = {i: str(it.get("id") or "?") for i, it in enumerate(truoc.get("items") or []) if isinstance(it, dict)}

    def noi(d: tuple) -> dict:
        return {"muc": muc.get(d[1], "?") if len(d) > 1 and d[0] == "items" else "chung", "o": ".".join(k for k in d if isinstance(k, str) and k != "items")}

    manh, doi, dung, k = [], [], [], 0
    for a, b, duong in chuoi_chu(html):
        if not duoc_sua(duong):
            continue
        kt = _ky_tu(html[a:b])
        chu = "".join(x[0] for x in kt)
        cho, loi = thay_mot_chuoi(chu, duong, quy_tac)
        if not cho:
            continue
        moi = _ghep(chu, cho)
        loi += soat_cau(chu, moi, cho, soi)
        dung += [{**noi(duong), "ly_do": x, "truoc": chu, "sau": moi} for x in dict.fromkeys(loi)]
        doi.append({**noi(duong), "duong": list(duong), "truoc": chu, "sau": moi, "cho": [[q, chu[x:y], t, chu[max(0, x - 40):y + 40]] for x, y, t, q in cho]})
        vi_tri = [0]                                          # ký tự đọc được thứ i nằm ở phần tử nào của kt
        for x in kt:
            vi_tri.append(vi_tri[-1] + len(x[0]))
        chi_so = {v: i for i, v in enumerate(vi_tri)}
        tho, p = [html[a]], 0
        for x, y, t, _ in cho:
            i, j = chi_so[x], chi_so[y]
            tho += [z[1] for z in kt[p:i]] + [_viet(t, html[a])]
            p = j
        manh += [html[k:a], "".join(tho + [z[1] for z in kt[p:]]) + html[b - 1]]
        k = b
    moi_html = "".join(manh + [html[k:]])
    if doi:
        dung += [{"muc": "chung", "o": "", "ly_do": x, "truoc": "", "sau": ""} for x in soat_cau_truc(html, moi_html, truoc, phan_tich, doi)]
    return moi_html, doi, dung


def soat_cau_truc(cu: str, moi: str, truoc: dict, phan_tich: Any, doi: list[dict]) -> list[str]:
    """Đọc lại bản mới như trình duyệt rồi so từng lá với bản cũ, độc lập với phần đã sửa chữ."""
    try:
        sau = phan_tich(moi)
        (a0, b0), (a1, b1) = khoi(cu), khoi(moi)
    except ValueError as e:
        return [f"bản mới không đọc được như trình duyệt ({e})"]
    if cu[:a0] != moi[:a1] or cu[b0:] != moi[b1:]:
        return ["phần ngoài khối DATA bị đổi"]
    x, y = list(di(truoc)), list(di(sau))
    if [d for d, _ in x] != [d for d, _ in y]:
        return ["bộ khoá hoặc số mục khác bản cũ"]
    ke = {tuple(d["duong"]) for d in doi}
    loi = []
    for (d, u), (_, v) in zip(x, y):
        if u != v and (d not in ke or not duoc_sua(d)):
            loi.append("ô %s đổi ngoài kế hoạch" % ".".join(map(str, d)))
    return loi[:5]


def ban_hien_hanh(thu_muc: Path) -> list[Path]:
    """Bản mới nhất của từng chủ đề."""
    moi: dict[str, tuple[str, Path]] = {}
    for p in thu_muc.glob("WebDashboard_*.html"):
        m = re.match(r"(.+)_(\d{8})$", p.stem)
        goc, ngay = (m[1], m[2]) if m else (p.stem, "")
        if goc not in moi or ngay > moi[goc][0]:
            moi[goc] = (ngay, p)
    return sorted(p for _, p in moi.values())


def bam(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def ma_ke_hoach(kq: list[dict]) -> str:
    """Mã gắn với nội dung cũ và mới của từng bảng: bảng hay quy tắc đổi thì mã đổi."""
    return bam(json.dumps(sorted((k["tep"], k["cu"], k["moi"]) for k in kq)).encode())[:12]


def _mot(p: Path, quy_tac: list[dict], soi: Any) -> dict:
    tho = p.read_bytes()
    html = tho.decode("utf-8")
    if "\r\n" in html:                                        # giữ nguyên kiểu xuống dòng của tệp
        raise ValueError(f"{p.name}: tệp dùng xuống dòng kiểu Windows, chuẩn hoá trước")
    doc = re.sub(r"\\(?:u([0-9a-fA-F]{4})|([nrt])|(.))", lambda m: chr(int(m[1], 16)) if m[1] else " " if m[2] else m[3], html)
    if not any(q["mau"].search(doc) for q in quy_tac):        # lọc nhanh: bảng không có chữ cần thay thì khỏi phân tích
        return {"tep": str(p), "ten": p.name, "cu": "", "moi": "", "html": html, "doi": [], "dung": []}
    moi, doi, dung = lam_bang(html, quy_tac, soi)
    return {"tep": str(p), "ten": p.name, "cu": bam(tho), "moi": bam(moi.encode("utf-8")), "html": moi, "doi": doi, "dung": dung}


def cong_dat(html_cu: str, html_moi: str, ten: str) -> str | None:
    """Cổng liêm chính ngoại tuyến: bản cũ đạt mà bản mới không ⇒ lý do; None ⇒ không làm hỏng gì."""
    cong = _cong()[0]
    with tempfile.TemporaryDirectory() as tam:
        kq = []
        for thu_muc, h in (("moi", html_moi), ("cu", html_cu)):
            p = Path(tam) / thu_muc / ten
            p.parent.mkdir()
            p.write_text(h, encoding="utf-8", newline="\n")
            r = subprocess.run([sys.executable, "-B", str(cong), str(p)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
            kq.append(r)
            if r.returncode == 0:
                break
    if len(kq) == 1 or kq[1].returncode != 0:
        return None
    dong = [x.strip() for x in kq[0].stdout.splitlines() if x.strip().startswith(("✗", "❌", "🔴"))]
    return "cổng liêm chính đạt ở bản cũ, không đạt ở bản mới: " + (dong[0][:200] if dong else "mã %d" % kq[0].returncode)


# ---------- ghi và hoàn tác ----------
def ghi(kq: list[dict], mo_ta: str, ma: str, kho_luu: Path) -> Path:
    """Sao lưu mọi tệp rồi mới ghi; tệp nào đã đổi từ lúc đọc ⇒ dừng trước khi ghi tệp đầu tiên."""
    for k in kq:
        if bam(Path(k["tep"]).read_bytes()) != k["cu"]:
            raise RuntimeError(f"{k['ten']} vừa bị nơi khác sửa, chạy khô lại")
    luu = kho_luu / f"thay-chu-{dt.datetime.now():%Y%m%d-%H%M%S}-{ma}"
    luu.mkdir(parents=True)
    for k in kq:
        (luu / k["ten"]).write_bytes(Path(k["tep"]).read_bytes())
        if bam((luu / k["ten"]).read_bytes()) != k["cu"]:
            raise RuntimeError(f"sao lưu {k['ten']} không khớp bản gốc, chưa ghi gì")
    (luu / "ke-hoach.json").write_text(json.dumps({"mo_ta": mo_ta, "ma": ma, "tep": [{x: k[x] for x in ("tep", "ten", "cu", "moi", "doi")} for k in kq]},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    for k in kq:
        Path(k["tep"]).write_text(k["html"], encoding="utf-8", newline="\n")
        if bam(Path(k["tep"]).read_bytes()) != k["moi"]:
            raise RuntimeError(f"{k['ten']} ghi ra không khớp kế hoạch; phục hồi: --hoan-tac {luu}")
    return luu


def hoan_tac(luu: Path) -> int:
    """Trả lại bản sao lưu, chỉ khi tệp còn đúng như lúc lượt thay ghi ra."""
    kh = json.loads((luu / "ke-hoach.json").read_text(encoding="utf-8"))
    lech = [t["ten"] for t in kh["tep"] if bam(Path(t["tep"]).read_bytes()) not in (t["moi"], t["cu"])]
    if lech:
        print("🔴 KHÔNG hoàn tác: %d bảng đã được sửa tiếp sau lượt thay, trả bản cũ là mất phần sửa đó: %s" % (len(lech), ", ".join(lech[:5])))
        return 3
    for t in kh["tep"]:
        Path(t["tep"]).write_bytes((luu / t["ten"]).read_bytes())
    print("✓ Đã trả %d bảng về bản trước lượt thay." % len(kh["tep"]))
    return 0


def in_ke_hoach(kq: list[dict], tran: int) -> None:
    """Gộp theo quy tắc, mỗi ngữ cảnh khác nhau in một lần để đọc trước khi ghi."""
    theo: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for k in kq:
        for d in k["doi"]:
            for q, cu, moi, nc in d["cho"]:
                theo[f"[{q}] «{cu}» → «{moi}»"][re.sub(r"\s+", " ", nc)] += 1
    for q, nc in sorted(theo.items(), key=lambda x: -sum(x[1].values())):
        print("%s: %d chỗ, %d ngữ cảnh khác nhau" % (q, sum(nc.values()), len(nc)))
        for c, n in nc.most_common(tran):
            print("     %s%s" % (c, f"  (×{n})" if n > 1 else ""))
        if len(nc) > tran:
            print("     … còn %d ngữ cảnh nữa, xem đủ bằng --ke-hoach <tệp>" % (len(nc) - tran))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Thay chữ hàng loạt trên bảng chứng cứ, dừng khi nghĩa bị lệch.")
    ap.add_argument("bang", nargs="*", type=Path)
    ap.add_argument("--quy-tac", type=Path)
    ap.add_argument("--dash", type=Path, default=DASH)
    ap.add_argument("--ke-hoach", type=Path, help="ghi trọn danh sách chỗ thay ra tệp JSON")
    ap.add_argument("--so-ngu-canh", type=int, default=12, help="số ngữ cảnh in ra cho mỗi quy tắc")
    ap.add_argument("--ap-dung", action="store_true")
    ap.add_argument("--ma", help="mã kế hoạch do lượt chạy khô in ra")
    ap.add_argument("--luu", type=Path, default=KHO_LUU)
    ap.add_argument("--hoan-tac", type=Path)
    a = ap.parse_args(argv)
    if a.hoan_tac:
        try:
            return hoan_tac(a.hoan_tac)
        except (OSError, ValueError, KeyError) as e:
            print(f"⚪ KHÔNG hoàn tác được: {e}")
            return 2
    try:
        if not a.quy_tac:
            raise LoiQuyTac("thiếu --quy-tac <tệp>.json")
        o = json.loads(a.quy_tac.read_text(encoding="utf-8"))
        quy_tac = nap_quy_tac(o)
        bang = a.bang or ban_hien_hanh(a.dash)
        if not bang:
            raise LoiQuyTac(f"không có bảng nào ở {a.dash}")
        soi = _soat_viet_tat()
        kq = [k for k in (_mot(p, quy_tac, soi) for p in bang) if k["doi"]]
    except (OSError, ValueError) as e:
        print(f"⚪ KHÔNG ĐO ĐƯỢC: {e}")
        return 2
    if not soi:
        print("⚪ Cây này chưa có chốt chữ viết tắt nhiều nghĩa (BH198): phần đó CHƯA đo, đọc kỹ mọi ngữ cảnh của chữ viết tắt.")
    if a.ke_hoach:
        a.ke_hoach.write_text(json.dumps([{x: k[x] for x in ("ten", "doi", "dung")} for k in kq], ensure_ascii=False, indent=1), encoding="utf-8")
    dung = [(k["ten"], d) for k in kq for d in k["dung"]]
    if kq and not dung:
        with concurrent.futures.ThreadPoolExecutor(4) as ex:
            for k, x in zip(kq, ex.map(lambda k: cong_dat(Path(k["tep"]).read_text(encoding="utf-8"), k["html"], k["ten"]), kq)):
                if x:
                    dung.append((k["ten"], {"muc": "chung", "o": "", "ly_do": x, "truoc": "", "sau": ""}))
    in_ke_hoach(kq, a.so_ngu_canh)
    td = sum(1 for k in kq for d in k["doi"] if d["o"] == "title")
    print("Tổng: %d bảng, %d ô, %d chỗ thay%s." % (len(kq), sum(len(k["doi"]) for k in kq), sum(len(d["cho"]) for k in kq for d in k["doi"]),
                                                  f"; {td} ô là tiêu đề mục (sổ tra điểm khám ghép thẻ cũ theo tiêu đề, báo phiên giữ sổ)" if td else ""))
    if dung:
        print("🔴 DỪNG, không ghi tệp nào: %d chỗ lệch." % len(dung))
        for ten, d in dung[:40]:
            print(f"   {ten} {d['muc']} {d['o']}: {d['ly_do']}")
            if d["sau"]:
                print("      sau khi thay: %s" % re.sub(r"\s+", " ", d["sau"])[:220])
        if len(dung) > 40:
            print("   … còn %d chỗ nữa, xem đủ bằng --ke-hoach <tệp>" % (len(dung) - 40))
        return 3
    if not kq:
        print("Không chỗ nào khớp quy tắc.")
        return 0
    ma = ma_ke_hoach(kq)
    if not a.ap_dung:
        print(f"Chạy khô, chưa ghi gì. Đọc hết các ngữ cảnh ở trên rồi ghi bằng: --ap-dung --ma {ma}")
        return 0
    if a.ma != ma:
        print(f"🔴 DỪNG, không ghi tệp nào: mã «{a.ma}» không phải mã của kế hoạch hiện tại. Chạy khô lại, đọc, rồi dùng mã mới.")
        return 3
    try:
        luu = ghi(kq, o["mo_ta"], ma, a.luu)
    except (OSError, RuntimeError) as e:
        print(f"🔴 DỪNG: {e}")
        return 3
    print(f"✓ Đã ghi {len(kq)} bảng. Hoàn tác: python3 tools/thay_chu_hang_loat.py --hoan-tac \"{luu}\"")
    print("  Bộ năm của các bảng này đã cũ, dựng lại bằng xuat_goi_cap_nhat.py. Cần bác sĩ kiểm chứng.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
