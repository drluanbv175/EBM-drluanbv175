#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt TRÌNH BÀY của dashboard chứng cứ: người khám đọc vào phải hiểu ngay đang nói gì (BH196, 23/12/2026).

Lời bác sĩ 23/12/2026: «Phải giải quyết vấn đề chứ không để cần nguồn bổ sung», «Với cách trình bày vấn đề này sẽ không hiểu được chứng
cứ đó, không thể hiểu là đang trình bày gì và khi đọc vào thì thông tin rất mù mờ».

VÌ SAO CÓ. Cổng `verify_dashboard.py` kiểm nguồn, định danh, mức chứng cứ; không cổng nào đọc CHỮ. Rà 183 bảng hiện hành 23/12/2026 thấy:
nhãn «[CẦN …]» để trống chỗ kết quả, câu «trên 1.000 người» ghi ngược «thêm/bớt» ở 21 mục, ký tự `u003c` trần, chữ nội bộ của máy
(`effectText`, «làn Chrome», «(apply)») nằm giữa câu cho người đọc, ô việc cần làm chỉ chép lại kết quả nghiên cứu, ba bảng mất hẳn hàng
«Lợi ích» và «Tác hại» vì sai tên ô, và 31 bảng có câu «Mạnh cho …» mà màn hình chỉ hiện «Có điều kiện».

HAI MỨC, đo trên mọi bảng hiện hành trước khi đặt mức:
  LỖI (mã 3, bộ năm KHÔNG xuất) — câu sai hoặc trống, không cách đọc nào ra ý đúng:
    T1 nhãn thiếu nguồn còn để lại    T2 ký tự hỏng              T3 câu trên 1.000 người sai chiều hoặc sai hiệu số
    T4 trỏ tới mục không có trong bảng  T5 mục không có kết quả nào   T6 ô hiệu số sai cấu trúc
    T7 khối cân nhắc lợi–hại đặt sai tên ô nên màn hình để trống «Lợi ích», «Tác hại»
  CẢNH BÁO (mã 1, vẫn xuất) — đọc khó hoặc chưa đủ:
    C1 chữ nội bộ của máy   C2 ghi «chưa đọc toàn văn» dù kho đã có   C3 tiêu đề quá dài hoặc VIẾT HOA   C4 ô việc cần làm chỉ chép kết quả
    C5 ngoặc lệch           C6 mục «Áp dụng ngay» thiếu ô an toàn     C7 độ mạnh khuyến cáo viết thành câu (màn hình chỉ hiện «Có điều kiện»)
    C8 câu tiếng Anh còn nằm trong ô người khám đọc (bác sĩ 23/12/2026, kèm ảnh: «Trình bày lỗi ngôn ngữ»); tên bài, tên văn bản không tính
    C9 câu trên 1.000 người (số ca thô) nói «không khác» trong khi hiệu số của bài nói có khác
    C10 mục «Áp dụng» có con số mà câu số liệu chưa đọc duyệt, hoặc chưa đối chiếu với bài gốc (bác sĩ 25/12/2026: chứng cứ phải «được trình bày
        đúng chuẩn từng câu từng chữ và từng con số»); vault chỉ gọi con số là lợi ích sau hai bước ấy
    C11 tài liệu tham khảo viết dở: mở đầu bằng dấu chấm (thiếu tên tác giả), «2026;.» (thiếu tập, trang), «16():» hoặc «doi: .» (ô trống)
        — đo 25/12/2026: 44 tài liệu ở 33 bảng hiện hành

KHÔNG đọc: chữ trong danh mục tài liệu tham khảo (chỉ soát chỗ viết dở, C11), chiến lược tìm, nhật ký biên soạn (giữ nguyên văn). Nhật ký lượt tìm ở thẻ «Chuẩn & chất lượng»
(`currency`, `sourceVerification`, `gates`, `appraisal`) là hồ sơ truy vết ⇒ chỉ soát T1–T3, không soát chữ nội bộ. KHÔNG đổi chữ nào, KHÔNG phán đúng sai y khoa.
Mã thoát: 0 đạt · 1 chỉ có cảnh báo · 3 có lỗi · 2 KHÔNG ĐO ĐƯỢC. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable, Iterator

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]

DAI_TIEU_DE = 185                 # ký tự; dài hơn thì bảng chứng cứ gãy thành quá ba dòng
DAI_DO_MANH = 40                  # `etd.strength` là mã máy (strong/conditional); dài hơn là đã viết thành câu

# Ô chữ của một mục mà người đọc thấy trên bảng, bản đọc, Word hay Obsidian.
O_MUC = ("title", "effectText", "action", "safety", "monitoring", "vn", "population", "flag", "gradeSource", "gradeBy", "source", "dateVersion")
# Nhánh giữ nguyên văn hoặc chỉ máy đọc ⇒ không soát chữ.
BO_NHANH = ("meta.nhatKyBienSoan", "standards.searchStrategy", "standards.searchSources", "standards.recordCounts",
            "standards.provenanceUnknownLyDo", "standards.references", "standards.verificationTool", "standards.lastVerified")
NHANH_TRUY_VET = ("standards.currency", "standards.sourceVerification", "standards.gates", "standards.appraisal")
BO_O_MUC = ("references", "critical_appraisal", "pmid", "doi", "url", "id", "groups", "design", "decision", "gradeLevel", "normativeBasis",
            "appraisalCompleteness", "frameLabels", "haGhiChu")

RE_NHAN_THIEU = re.compile(r"\[\s*CẦN (?!XÁC NHẬN|BÁC SĨ)[^\]]*\]?")
RE_HONG = re.compile(r"(?<!\\)\bu00(?:3[ce]|26|a0)|\bundefined\b|\bNaN\b|\[object Object\]|&(?:lt|gt|amp|nbsp);|\ufffd")
RE_MAY = re.compile(
    r"_20\d{6}|làn (?:trình duyệt|Chrome)|qua Chrome|Unpaywall|effectText|gradeLevel|normativeBasis|toan_van_oa|\besummary\b|\bdoctrine\b|"
    r"ĐẶT CẠNH|CỦNG CỐ —|phân xử|Tuyệt đối \(máy|\((?:apply|consider|notyet)\b|«(?:apply|consider|notyet)»|mục (?:apply|consider|notyet)\b|"
    r"\b(?:apply|consider|notyet)/|'(?:high|mod|low|vlow|na)'|\bdecision (?=[«gknt])|quyết-định-đã-duyệt")
RE_CHUA_DOC = re.compile(r"(?i)chưa đọc (?:được )?toàn văn|chỉ (?:mới )?đọc (?:được )?tóm tắt|chờ toàn văn|chưa có toàn văn")
RE_CHEP_KET_QUA = re.compile(r"\s*(?:Kết cục|Giảm \d|HR\b|RR\b|OR\b|SMD\b|Tỷ lệ|Tử vong|So với|Nhóm (?:can thiệp|chứng|điều trị|giả dược)\b)")
RE_MUC = re.compile(r"\bITEM-(\d+)")
# Tài liệu tham khảo ghép từ bản ghi thiếu ô: chỗ trống của ô lộ ra thành dấu câu đứng trơ.
RE_THAM_KHAO_DO = re.compile(r"^\s*[.,;]\s|\b\d{4};\s*\.|\(\s*\)|\bdoi:\s*\.(?:\s|$)", re.I)
# Câu đang nói tới mục của một bảng KHÁC (đứng trước mã mục), hoặc nói rõ mục đó không còn trong bảng (quanh mã mục).
RE_BANG_KHAC = re.compile(r"(?i:\b(?:gói|dashboard)\s+(?!này))|\b[Bb]ảng (?:đó|«|[A-ZĐ])|\b[A-Z]\w*(?:_[A-Z]|[a-z][A-Z])\w*")

# Câu tiếng Anh: từ 5 chữ liền nhau không dấu, có động từ hoặc đại từ của CÂU (tên bài báo hầu như không có) và ít nhất hai từ nối.
O_TEN_GOC = ("source", "org", "dateVersion")          # ô chứa tên bài, tên tổ chức nguyên bản
RE_CUM_ANH = re.compile(r"(?<!\w)[A-Za-z][A-Za-z’'/-]*(?:[ ,;:()≥≤<>%]+[A-Za-z0-9][A-Za-z0-9’'./-]*){4,}(?!\w)")
RE_CAU_ANH = re.compile(r"(?i)\b(?:we|is|are|was|were|be|been|should|may|can|must|not|recommends?|recommended|suggests?|suggested|has|have|had|does|do|who)\b")
RE_NOI_ANH = re.compile(r"(?i)\b(?:the|of|for|with|and|in|to|or|by|on|that|than|from|as|at|this|these|an)\b")
# Trong «…» mà ngay sau là năm/PMID, hoặc ngay trước là «bản thay thế», «cập nhật», «tiêu đề» ⇒ tên bài, giữ nguyên bản.
RE_SAU_TEN = re.compile(r"\s*[(,;]?\s*(?:PMID|doi|DOI|20\d\d)")
RE_TRUOC_TEN = re.compile(r"(?i)(?:bản thay thế|cập nhật|tiêu đề|tên bài|bài|văn bản|mục)[^«».;]{0,20}$")

_SO = r"\d[\d.]*(?:,\d+)?"
RE_1000 = re.compile(
    r"Tính trên 1\.000 người[^:]*: (?P<a>" + _SO + r") ở nhóm .+? so với (?P<b>" + _SO + r") ở nhóm .+?, tức (?P<chieu>bớt|thêm) (?P<n>" + _SO +
    r") người(?: đạt kết cục)?(?: \(khoảng tin cậy 95%: (?P<ktc>[^)]*)\))?")
# Câu trên 1.000 người tính từ số ca thô nói «không khác», trong khi hiệu số của chính bài (đã hiệu chỉnh, có tính thời gian) nói có khác.
RE_NOI_KHONG_KHAC = re.compile(r"còn chứa mức không khác nhau")
RE_TI_SO_KTC = re.compile(r"\b(?:HR|OR|RR|IRR) (?:hiệu chỉnh )?" + _SO + r" \((?:khoảng tin cậy 95%:? )?(?P<x>" + _SO + r")\s*[–-]\s*(?P<y>" + _SO + r")\)")
RE_KTC_MOT = re.compile(r"(?P<c>bớt|thêm) (?P<x>" + _SO + r") đến (?P<y>" + _SO + r")$")
RE_KTC_HAI = re.compile(r"từ (?:(?P<c1>bớt|thêm) )?(?P<x>" + _SO + r") đến (?:(?P<c2>bớt|thêm) )?(?P<y>" + _SO + r")$")


def _nap(ten: str, ten_mod: str):
    sp = importlib.util.spec_from_file_location(ten_mod, REPO / "tools" / ten)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def so(chu: str) -> float:
    """«1.234,5» ⇒ 1234.5 (dấu chấm ngăn nghìn, dấu phẩy thập phân)."""
    return float(chu.rstrip(".").replace(".", "").replace(",", "."))


def di(o: Any, duong: str = "") -> Iterator[tuple[str, str]]:
    """Mọi chuỗi chữ trong `o` kèm đường dẫn dấu chấm."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from di(v, f"{duong}.{k}".lstrip("."))
    elif isinstance(o, list):
        for v in o:
            yield from di(v, duong)
    elif isinstance(o, str):
        yield duong, o


def cac_o(data: dict) -> Iterator[tuple[str, str, str]]:
    """(mã mục hoặc «chung», tên ô, chữ) cho mọi ô người đọc thấy."""
    for it in data.get("items") or []:
        for k, v in it.items():
            if k in BO_O_MUC:
                continue
            for d, s in di(v, k):
                yield str(it.get("id") or "?"), d, s
    chung = {k: v for k, v in data.items() if k != "items"}
    for d, s in di(chung):
        if not d.startswith(BO_NHANH):
            yield "chung", d, s


def doan(s: str, dau: int, cuoi: int, le: int = 45) -> str:
    return re.sub(r"\s+", " ", s[max(0, dau - le):cuoi + le]).strip()


def loi_1000(s: str) -> list[str]:
    """Câu «Tính trên 1.000 người» phải tự khớp: chiều theo hai con số, hiệu đúng, khoảng tin cậy cùng thước và chứa hiệu."""
    ra = []
    for m in RE_1000.finditer(s):
        a, b, n = so(m["a"]), so(m["b"]), so(m["n"])
        dau = -1 if m["chieu"] == "bớt" else 1
        if a != b and (a < b) != (dau < 0):
            ra.append(f"{m['a']} so với {m['b']} mà ghi «{m['chieu']}»")
        elif abs(abs(a - b) - n) > max(1.0, 0.06 * max(a, b)):
            ra.append(f"{m['a']} so với {m['b']} mà ghi {m['chieu']} {m['n']}")
        if not m["ktc"]:
            continue
        k1, k2 = RE_KTC_MOT.match(m["ktc"]), RE_KTC_HAI.match(m["ktc"])
        if k1:
            d = -1 if k1["c"] == "bớt" else 1
            lo, hi = sorted((d * so(k1["x"]), d * so(k1["y"])))
        elif k2:
            ch = {"bớt": -1, "thêm": 1, None: 0}
            lo, hi = sorted((ch[k2["c1"]] * so(k2["x"]), ch[k2["c2"]] * so(k2["y"])))
        elif re.match(_SO + " đến " + _SO + "$", m["ktc"]):
            x, y = (so(t) for t in m["ktc"].split(" đến "))
            lo, hi = sorted((dau * x, dau * y))
        else:
            continue
        lech = max(1.0, 0.06 * max(a, b))
        if not lo - lech <= dau * n <= hi + lech:
            ra.append(f"{m['chieu']} {m['n']} nằm ngoài khoảng tin cậy «{m['ktc']}»")
    return ra


def cau_anh(s: str) -> list[re.Match]:
    """Các câu tiếng Anh còn nằm trong ô chữ; tên bài báo, tên văn bản đặt trong «…» không tính."""
    ra = []
    for m in RE_CUM_ANH.finditer(s):
        if not RE_CAU_ANH.search(m[0]) or len(RE_NOI_ANH.findall(m[0])) < 2:
            continue
        mo, dong = s.rfind("«", 0, m.start()), s.find("»", m.end())
        if mo >= 0 and dong >= 0 and "»" not in s[mo:m.start()] and (RE_SAU_TEN.match(s[dong + 1:]) or RE_TRUOC_TEN.search(s[:mo])):
            continue
        ra.append(m)
    return ra


def loi_hieu_so(it: dict) -> str | None:
    """Ô hiệu số sai cấu trúc nên bảng vẽ ra «[object Object]» hoặc một con số không biết là gì."""
    e = it.get("effect")
    if e is None:
        return None
    if not isinstance(e, dict):
        return "effect không phải một đối tượng"
    if any(isinstance(v, (dict, list)) for v in e.values()):
        return "effect chứa đối tượng lồng nhau"
    if e.get("hr") not in (None, "") and not str(e.get("measure") or "").strip():
        return "có số mà không ghi thước đo (HR, RR, OR…)"
    return None


def tho_trai_bai(it: dict) -> str | None:
    """Đoạn «trên 1.000 người» kết luận không khác mà hiệu số của bài, đứng cùng câu hoặc ở ô `effect`, có khoảng tin cậy không chứa mức không khác."""
    for d in str(it.get("effectText") or "").split("Tính trên ")[1:]:
        if not RE_NOI_KHONG_KHAC.search(d):
            continue
        for t in RE_TI_SO_KTC.finditer(d):
            if so(t["x"]) > 1 or so(t["y"]) < 1:
                return t.group(0)
        e = it.get("effect")
        if isinstance(e, dict) and e.get("scale") == "difference" and "chênh" in str(e.get("measure") or "").lower():
            lo, hi = e.get("lo"), e.get("hi")
            if isinstance(lo, (int, float)) and isinstance(hi, (int, float)) and lo * hi > 0:
                return f"{e['measure']}: {e.get('hr')} ({lo} đến {hi})"
    return None


def co_ket_qua(it: dict) -> bool:
    e = it.get("effect")
    return bool(str(it.get("effectText") or "").strip()) or (isinstance(e, dict) and e.get("hr") not in (None, ""))


def ngoac_lech(s: str) -> bool:
    return any(s.count(a) != s.count(b) for a, b in (("(", ")"), ("«", "»"), ("[", "]")))


def viet_hoa(s: str) -> bool:
    tu = [t for t in re.findall(r"[^\W\d_]{2,}", s)]
    hoa = [t for t in tu if t.isupper()]
    return len(tu) >= 4 and len(hoa) > 0.6 * len(tu)


def _noi_ro(s: str, m: re.Match) -> bool:
    """Quanh mã mục có nói rõ mục đã bị loại, hoặc ngay sau mã ghi «… dashboard X»."""
    return bool(re.search(r"(?:đã |bị )loại|bản cũ", s[max(0, m.start() - 90):m.end() + 90])
                or re.match(r"\s*(?:của |ở )?(?:gói|dashboard|bảng «)", s[m.end():]))


def kiem(data: dict, *, co_toan_van: Callable[[str], bool] | None = None, so_con_so: dict | None = None) -> dict:
    """{'loi': [(mã, mục, ô, đoạn)], 'canh_bao': [...]}. Hàm thuần; `co_toan_van(pmid)` là hàm của cổng, None ⇒ không đo C2;
    `so_con_so` là sổ đọc bằng `con_so_khuyen_cao.doc_so`, None ⇒ không đo C10."""
    loi: list[tuple[str, str, str, str]] = []
    cb: list[tuple[str, str, str, str]] = []
    muc = [i for i in (data.get("items") or []) if isinstance(i, dict)]
    co = {str(i.get("id")) for i in muc}
    for ma, o, s in cac_o(data):
        for m in RE_NHAN_THIEU.finditer(s):
            loi.append(("T1", ma, o, doan(s, *m.span())))
        for m in RE_HONG.finditer(s):
            loi.append(("T2", ma, o, doan(s, *m.span())))
        for t in loi_1000(s):
            loi.append(("T3", ma, o, t))
        if o.startswith(NHANH_TRUY_VET):
            continue
        for m in RE_MUC.finditer(s):
            if m.group(0) not in co and not RE_BANG_KHAC.search(s[:m.start()]) and not _noi_ro(s, m):
                loi.append(("T4", ma, o, doan(s, *m.span())))
        for m in RE_MAY.finditer(s):
            cb.append(("C1", ma, o, doan(s, *m.span())))
        if o.split(".")[0] not in O_TEN_GOC:
            for m in cau_anh(s):
                cb.append(("C8", ma, o, doan(s, *m.span(), le=0)[:140]))
        if ngoac_lech(s):
            cb.append(("C5", ma, o, doan(s, 0, 40)))
    for it in muc:
        ma = str(it.get("id") or "?")
        if not co_ket_qua(it):
            loi.append(("T5", ma, "effectText", str(it.get("title") or "")[:80]))
        h = loi_hieu_so(it)
        if h:
            loi.append(("T6", ma, "effect", h))
        td = str(it.get("title") or "")
        if len(td) > DAI_TIEU_DE or viet_hoa(td):
            cb.append(("C3", ma, "title", f"{len(td)} ký tự: {td[:70]}"))
        if RE_CHEP_KET_QUA.match(str(it.get("action") or "")):
            cb.append(("C4", ma, "action", str(it["action"])[:90]))
        t = tho_trai_bai(it)
        if t:
            cb.append(("C9", ma, "effectText", t))
        if it.get("decision") == "apply" and not str(it.get("safety") or "").strip():
            cb.append(("C6", ma, "safety", td[:80]))
        for _, s in di(it.get("references") or []):
            m = RE_THAM_KHAO_DO.search(s)
            if m:
                cb.append(("C11", ma, "references", doan(s, *m.span())))
        pmid = str(it.get("pmid") or "").strip()
        if co_toan_van and re.fullmatch(r"\d{1,9}", pmid):
            for o in O_MUC:
                m = RE_CHUA_DOC.search(str(it.get(o) or ""))
                if m and co_toan_van(pmid):
                    cb.append(("C2", ma, o, doan(str(it[o]), *m.span())))
    if so_con_so is not None:
        cs, ds = _nap_con_so(), [("bang", muc)]
        cb += [("C10", str(it.get("id") or "?"), "effectText", "chưa đọc duyệt: " + str(it.get("effectText") or it.get("title") or "")[:90])
               for _, it in cs.cho_doc(ds, so_con_so)]
        cb += [("C10", str(ma), "effectText", "chưa đối chiếu với bài gốc: " + cau[:90]) for _, _, ma, cau, _ in cs.cho_doi_chieu(ds, so_con_so)]
    etd = data.get("etd")
    if isinstance(etd, dict):
        if len(str(etd.get("strength") or "")) > DAI_DO_MANH:
            cb.append(("C7", "chung", "etd.strength", str(etd["strength"])[:90]))
        thieu = [o for o in ("desirable", "undesirable") if not str(etd.get(o) or "").strip()]
        if thieu:
            loi.append(("T7", "chung", "etd", "không có «%s»; các ô đang có: %s" % (", ".join(thieu), ", ".join(sorted(etd)))))
    return {"loi": loi, "canh_bao": cb}


CACH_SUA = {
    "T1": "tìm nguồn rồi điền kết quả; không có thì nói thẳng chứng cứ còn thiếu điều gì",
    "T2": "sửa ký tự hỏng về chữ thật",
    "T3": "tính lại từ hai tỷ lệ của bài, viết «bớt» khi nhóm can thiệp ít hơn",
    "T4": "sửa số mục, hoặc ghi rõ tên bảng khi trỏ sang bảng khác",
    "T5": "ghi kết quả chính của nguồn vào `effectText`",
    "T6": "để `effect` chỉ gồm thước đo, số và hai cận; phần còn lại vào `effectText`",
    "T7": "đổi tên ô thành `desirable`, `undesirable`",
    "C1": "thay bằng lời người khám hiểu", "C2": "đọc toàn văn trong kho rồi viết lại câu", "C3": "viết gọn, bỏ chữ hoa",
    "C4": "viết việc cần làm: làm gì, cho ai, theo dõi gì", "C5": "đóng ngoặc", "C6": "ghi hại chính, chống chỉ định, điều phải theo dõi; câu theo nhãn thuốc: `python3 tools/o_an_toan_thuoc.py <bảng>`",
    "C9": "câu trên 1.000 người tính từ số ca thô trái với hiệu số của bài: dùng số đã hiệu chỉnh của bài, hoặc nói rõ đây là số thô",
    "C7": "để `strong` hoặc `conditional`, phần giải thích chuyển vào `recommendation`",
    "C8": "dịch sang tiếng Việt, giữ đúng chiều, độ mạnh, mức và số; ghi «dịch từ nguyên văn», câu gốc để ở `references`",
    "C11": "tra lại PubMed rồi điền tác giả hoặc tên tổ chức, tập, số, trang; bài chưa ra bản in ghi «Epub ahead of print»; bài không có DOI thì bỏ «doi:»",
    "C10": "`python3 tools/con_so_khuyen_cao.py --cho-doc --bang <bảng>` rồi `--ghi`, sau đó `python3 tools/doi_chieu_con_so.py --chay --bang <bảng> --ghi`",
}


def _nap_con_so():
    """`con_so_khuyen_cao` nạp theo tên thường: mô-đun ấy và bộ xuất Obsidian dùng chung một bản."""
    ten = "con_so_khuyen_cao"
    if ten not in sys.modules:
        sp = importlib.util.spec_from_file_location(ten, Path(__file__).with_name(ten + ".py"))
        sys.modules[ten] = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(sys.modules[ten])
    return sys.modules[ten]


def in_bao_cao(ten: str, kq: dict, *, toi_da: int = 6) -> None:
    print(f"Chốt trình bày — {ten}")
    for nhom, dau in (("loi", "🔴"), ("canh_bao", "🟠")):
        theo: dict[str, list] = {}
        for d in kq[nhom]:
            theo.setdefault(d[0], []).append(d)
        for ma in sorted(theo, key=lambda x: (x[0], int(x[1:]))):
            print(f"  {dau} {ma} · {len(theo[ma])} chỗ — {CACH_SUA[ma]}")
            for _, muc, o, t in theo[ma][:toi_da]:
                print(f"      [{muc}] {o}: {t}")
            if len(theo[ma]) > toi_da:
                print(f"      … còn {len(theo[ma]) - toi_da} chỗ (thêm --het để xem đủ)")
    print(f"Tổng: {len(kq['loi'])} lỗi · {len(kq['canh_bao'])} cảnh báo. Cần bác sĩ kiểm chứng.")


def ma_thoat(kq: dict) -> int:
    return 3 if kq["loi"] else 1 if kq["canh_bao"] else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chốt trình bày của dashboard chứng cứ")
    ap.add_argument("dashboard", nargs="+", help="WebDashboard_*.html (một hoặc nhiều)")
    ap.add_argument("--kho", help="kho toàn văn (mặc định: toan_van_oa cạnh dashboard)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--het", action="store_true", help="in mọi chỗ, không rút gọn")
    a = ap.parse_args(argv)
    kmn = _nap("kiem_moi_nhat_toan_van.py", "_kmn_tb")
    vd = kmn._nap("verify_dashboard.py", "_vd_tb")
    ham = getattr(vd, "co_toan_van_trong_kho", None) if vd is not None else None
    ma, ra = 0, {}
    for t in a.dashboard:
        dash = Path(t)
        data = kmn.doc_data(dash) if dash.is_file() else None
        if not isinstance(data, dict) or not data.get("items"):
            print(f"⚪ Không đọc được khối DATA của {dash.name} — KHÔNG ĐO ĐƯỢC (không phải đạt).")
            ma = max(ma, 2)
            continue
        kho = Path(a.kho) if a.kho else dash.parent / "toan_van_oa"
        co = (lambda p, k=kho: ham(p, k)) if ham and kho.is_dir() else None
        so_cs = _nap_con_so().doc_so(dash.resolve().parent.parent) if dash.resolve().parent.name == "EBM-Dashboards" else None
        kq = kiem(data, co_toan_van=co, so_con_so=so_cs)
        ra[dash.name] = kq
        ma = max(ma, ma_thoat(kq))
        if not a.json:
            in_bao_cao(dash.name, kq, toi_da=10**6 if a.het else 6)
            if co is None:
                print("  ⚪ C2 không đo được (không có kho toàn văn cạnh bảng).")
            if so_cs is None:
                print("  ⚪ C10 không đo được (không đọc được sổ con số cạnh bảng).")
    if a.json:
        print(json.dumps(ra, ensure_ascii=False, indent=1))
    return ma


if __name__ == "__main__":
    sys.exit(main())
