#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐỐI CHIẾU TỪNG CON SỐ của câu «Lợi ích đo được» với bài gốc (25/12/2026, BH207).

Vì sao có. Bác sĩ 25/12/2026: «Hãy đảm bảo tất cả chứng cứ phải trung thực, có độ tin cậy cao nhất, mới nhất và được trình bày đúng chuẩn
từng câu từng chữ và từng con số». Lượt đầu soi 751 câu số liệu với chính nguồn của mục: gần hết khớp, ba câu không tìm được con số ở đâu
cả (đã bỏ khỏi dòng số liệu), năm câu dùng số ca thô của nghiên cứu quan sát (đã thay bằng hiệu số đã hiệu chỉnh). Việc đó phải lặp lại được.

Cách đo. Lấy các số cốt lõi của câu (số thập phân, phần trăm, số nguyên từ 13; bỏ năm, ngày, số hiệu mục, chữ «95%» của khoảng tin cậy) rồi
tìm từng số trong chữ gốc: toàn văn ở kho `toan_van_oa` (xml, html, pdf), bản lưu nguồn cơ quan ở `nguon_chinh_thuc`, tóm tắt PubMed.
Mức giảm suy thẳng từ tỷ số (0,79 ⇒ 21%) được nhận. Khớp ĐỦ mọi số mới ghi `may`; thiếu một số ⇒ liệt kê để người đọc mở bài.

Cụm số (phép 2, 25/12/2026 trưa). Hỏi từng số riêng lẻ là chưa đủ: phép đầu nhận số làm tròn (24,8% khớp nhầm 0.25) và số trùng tình cờ
trong bài dài (3,1% khớp nhầm đề mục «3.1»), nên đã cho qua hai con số sai thật: EMPEROR-Reduced 24,8% (bài: 24,7%) và OPTIMAS 3,1%, chênh
0,33% (bài: 3,3%, chênh 0,000). Nay hai vế «A so với B», và hiệu số cùng hai đầu khoảng tin cậy, phải đứng cạnh nhau trong một cửa sổ hẹp
của bài, trong đó hai đầu khoảng tin cậy liền nhau và ước lượng đứng ngay trước; số phần trăm phải mang dấu phần trăm hoặc đứng trong ngoặc;
không nhận số làm tròn. Kết quả của phép 1 hết hiệu lực.

Mọi ô (`--moi-o`, chạy trong mỗi lượt dựng bộ năm). Con số ở tiêu đề, việc cần làm, đầu bảng cũng được người khám đọc, không chỉ ô kết quả. Lượt
soi đầu tiên trên 223 bảng ra năm nghiên cứu ghi sai số ở chín ô, trong đó một ô ghi mức giảm trong nhóm (−1,88) thành hiệu số so với giả dược (−1,08).

Đọc kết quả. Khớp nghĩa là cả cụm số có trong bài, không nói nó đúng kết cục hay đúng nhóm: bước đó là lượt đọc duyệt của sổ. «Thiếu» không
có nghĩa là sai: số có thể nằm trong hình, phụ lục hoặc tính từ số ca. Câu chưa có kết quả thì trang Obsidian nói thẳng là chưa đối chiếu.

Dùng:  python3 tools/doi_chieu_con_so.py                    # đo: câu nào chưa đối chiếu
       python3 tools/doi_chieu_con_so.py --chay [--bang X]   # đối chiếu câu chưa có kết quả (mạng: chỉ tóm tắt PubMed; --khong-mang để tắt)
       python3 tools/doi_chieu_con_so.py --chay --ghi        # như trên và ghi các câu khớp đủ vào sổ
       python3 tools/doi_chieu_con_so.py --doc-tay <tệp.json> --ghi   # ghi kết quả đọc tay: [{"bang","ma","cau","nguon":"đọc ở đâu, thấy gì"}]
       python3 tools/doi_chieu_con_so.py --moi-o <bảng.html> [<bảng khác>…]   # mọi con số ở MỌI ô: tiêu đề, hiệu số, kết quả, việc cần làm, đầu bảng
Mã thoát: 0 mọi câu đã đối chiếu · 1 còn câu chưa khớp · 2 sai dữ liệu nhập · 3 không đo được. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import importlib.util
import json
import re
import sys
import warnings
import xml.etree.ElementTree as ET
from pathlib import Path


def _nap(ten: str):
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, str(Path(__file__).with_name(ten + ".py")))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


CS = _nap("con_so_khuyen_cao")
SM = _nap("so_mu")                        # số mũ, số chú thích giữ đúng dạng: «10⁹/L», «0.85²⁰» không bị đọc thành 109, 0.8520
KIEU = {"may": "máy khớp đủ mọi số với toàn văn hoặc tóm tắt", "toan_van": "khớp sau khi đọc bản PDF", "nhan_openfda": "khớp nhãn hiện hành trên openFDA",
        "doc_tay": "đọc tay ở nguồn"}
NGUON_TOI_THIEU = 12
_SO = re.compile(r"(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+(?:[.,]\d+)?)(?!\d)")
_BO = re.compile(r"\d{1,2}/\d{1,2}/\d{4}|PMID:? *\d+|(?:ITEM-|mục |[Kk]huyến cáo |Bảng |Mục |CG|NG)\d+(?:\.\d+)*[a-z]?|(?:khoảng tin cậy|KTC|CI|CrI)(?: Bayes)?:? *\d\d%|9\d% ?(?:CI|CrI|KTC)")


# ───────────────────────────── so số (hàm thuần) ─────────────────────────────
def chuan_goc(t: str) -> str:
    """Đưa mọi lối viết số của bài về một dạng: 0·72 và 0,72 ⇒ 0.72; 5,441 và 5 441 ⇒ 5441; mọi dấu trừ ⇒ «-»; «× 109/L» ⇒ «× 10⁹/L»."""
    t = re.sub("[·∙]", ".", SM.chuan_ky_hieu(t))
    t = re.sub("[‐‑−–]", "-", t)
    t = re.sub("[\u2009\u00a0\u202f]", " ", t)
    t = re.sub(r"(?<![\d.,])(\d*\.\d+),(?=\d*\.\d)", r"\1 ; ", t)      # «[2.89,3.29]» viết liền là hai số
    t = re.sub(r"(?<=\d)[, ](?=\d{3}(?!\d))", "", t)
    return re.sub(r"(?<=\d),(?=\d)", ".", t)


def so_cua(cau: str) -> list:
    """[(chữ, giá trị, có dấu %)] các số cốt lõi của câu tiếng Việt (hàng nghìn dấu chấm, thập phân dấu phẩy)."""
    ra, c = [], _BO.sub("", SM.chuan_ky_hieu(cau))
    for m in _SO.finditer(c):
        x = m[1]
        v = x.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+", x) and not x.startswith("0.") else x.replace(",", ".")
        phan_tram = c[m.end():m.end() + 2].strip().startswith("%")
        if not phan_tram and (re.fullmatch(r"(19|20)\d\d", v) or ("." not in v and int(v) < 13) or (v == "1000" and re.search(r"(trên|/) ?$", c[:m.start()], re.I))):
            continue
        ra.append((x, v, phan_tram))
    return ra


def co(v: str, t: str) -> bool:
    """Số `v` có đứng riêng trong chữ gốc đã chuẩn hoá không (0.5 nhận cả 0.50 và .5; 5 không khớp trong 5.2 hay 15)."""
    ds = {v}
    if "." in v:
        a = v.rstrip("0").rstrip(".")
        ds |= {a, a + "0", a + "00", a + ".0", a + ".00"} if "." not in a else {a, a + "0", a + "00"}
        ds |= {x[1:] for x in list(ds) if x.startswith("0.")}
    else:
        ds |= {v + ".0", v + ".00"}
    return any(re.search(r"(?<!\d)%s(?!\d)" % re.escape(d) if d.startswith(".") else r"(?<![\d.])%s(?!\d|\.\d)" % re.escape(d), t) for d in ds)


def _goc(x: float) -> str:
    return ("%.3f" % x).rstrip("0").rstrip(".")


def _goc4(x: float) -> str:
    return ("%.6f" % x).rstrip("0").rstrip(".")


_N = r"(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+[.,]\d+|\d+)(?!\d|[.,]\d)"
_NGOAC = r"(?:\s*\([^()]*\))?"
_LIEU = r"(?!\s*(?:tuổi|người-năm|mg|μg|µg|mcg|g|mmHg|mmol|lần|liều|/|×|x)\b|\s*[/×])"
_CAP_NHOM = re.compile(_N + r"(\s*%)?\s+ở nhóm\b(?:(?! so với ).){1,160} so với " + _N + r"\s*%?\s+ở nhóm\b", re.I)
_CAP = re.compile(_N + _LIEU + r"(\s*%)?(?:(?!ở nhóm)[^\d;.()]){0,45}" + _NGOAC + r"[^\d;.()]{0,25}(?:so với|vs\.?)(?:(?!NNT|NNH)[^\d;.()]){0,30}" + _N + _LIEU, re.I)
_DOAN = re.compile(_N + r"\s*%?\s*(?:[–−-]|đến|tới)\s*(?:thêm |bớt )?[−-]?\s*" + _N)
_DON_VI = re.compile(r"\s*(?:năm|tháng|tuần|ngày|giờ|phút|tuổi|thuốc|nghiên cứu|thử nghiệm|mg|μg|µg|g/|mL|ml|mmHg|mmol|/)")
_THOI_GIAN = re.compile(r"\s*(?:năm|tháng|tuần|ngày|giờ|phút|tuổi|người|bệnh nhân|thử nghiệm|nghiên cứu|thuốc|đoàn hệ|biến cố|ca)\b")
_NGUONG = re.compile(r"(?:dưới|trên|đích|ngưỡng|[<>≤≥]) ?$", re.I)      # «đích dưới 55 so với 147 người»: 55 là ngưỡng, không phải một vế
_VUONG = re.compile(r"\[[^\d\[\]]*" + _N + r"\s*;\s*" + _N + r"\s*\]")
_NGHIN = re.compile(r"(?:trên|/) ?1\.?000", re.I)
RONG = {2: 320, 3: 200}
SO_XEN = 2                                 # ước lượng đứng trước khoảng tin cậy, xen nhiều nhất một số không kể số phụ (trị số p, số chú thích)
_SO_PHU = re.compile(r"1\.73 ?m ?2?|\b(?:m|cm|kg|min|m[lL]|d[lL]|L|h|day|year)\.? ?-?[12]\b(?![.\d%])|\b9[059](?:\.0)? ?% ?(?:-? ?(?:CI|CrI|UI|conf|cred|uncer)|\()|\b\d+ ?(?:/|of) ?\d+\b(?!\.\d)|\bI ?2\b")


def _gia_tri(x: str) -> float:
    return float(x.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+", x) and not x.startswith("0.") else x.replace(",", "."))


def _chu_so_le(x: str) -> int:
    """Số chữ số sau dấu thập phân của số viết trong hồ sơ («0,87» ⇒ 2, «5.441» ⇒ 0)."""
    return 0 if re.fullmatch(r"\d{1,3}(\.\d{3})+", x) and not x.startswith("0.") else len(re.split("[.,]", x + ".")[1])


def _uoc_luong(so_truoc: list, thap: float, cao: float) -> str:
    """Ước lượng của một khoảng tin cậy: số gần nhất đứng trước, nằm trong khoảng, không phải mốc thời gian («tăng 6,05 lần trong 7 ngày đầu
    (3,86–9,50)» ⇒ 6,05). Không số nào nằm trong khoảng thì lấy số gần nhất, để một ước lượng chép sai vẫn bị nêu; trừ khi trước đó chỉ có
    số ĐẾM hoặc mốc thời gian («tăng ở 21 thuốc (OR 1,37 đến 2,13)») ⇒ «?», chỉ so hai đầu khoảng. `so_truoc`: [(số, là thời gian hoặc số đếm?)]."""
    trong = [y for y in so_truoc if thap <= _gia_tri(y[0]) <= cao]
    if not trong and all(la_dem for _, la_dem in so_truoc):
        return "?"
    return ([y for y in trong if not y[1]] or trong or [y for y in so_truoc if not y[1]] or so_truoc)[-1][0]


def cum_so(cau: str) -> list:
    """[(chữ hiện, [các giá trị], là phần trăm?)] những số phải đứng CẠNH NHAU trong bài: hai vế «A so với B»; hiệu số và hai đầu khoảng tin cậy.
    Từng số riêng lẻ có thể trùng tình cờ trong bài dài («3,1%» trùng «3.1 days»); cả cụm thì không."""
    c, ra = _BO.sub("¤", SM.chuan_ky_hieu(cau)), []
    for m in list(_CAP_NHOM.finditer(c)) + list(_CAP.finditer(c)):
        if not any(re.fullmatch(r"(?:19|20)\d\d", x) for x in (m[1], m[3])) and (m[2] or not _NGUONG.search(c[:m.start()])):
            ra.append(("%s ~ %s" % (m[1], m[3]), [_gia_tri(m[1]), _gia_tri(m[3])], bool(m[2])))
    for m in list(_DOAN.finditer(c)) + list(_VUONG.finditer(c)):
        truoc = c[:m.start(1)]
        if max(truoc.rfind("("), truoc.rfind("[")) <= max(truoc.rfind(")"), truoc.rfind("]")):
            continue                       # khoảng ngoài ngoặc là tuổi, liều, thời gian, không phải khoảng tin cậy
        if not truoc.rstrip(" :[(−-").endswith("¤") and (_DON_VI.match(c[m.end():]) or re.fullmatch(r"(?:19|20)\d\d", m[2])):
            continue                       # «(2,2–3,8 năm)», «(10/2015–9/2018)» là thời gian; khoảng tin cậy có nhãn 95% thì đơn vị nào cũng nhận
        gan = re.sub(r"\([^()]*\)", lambda x: " " * len(x[0]), truoc[-90:])      # số trong ngoặc đã đóng thuộc kết quả đứng trước
        so_truoc = [(x[1], bool(_THOI_GIAN.match(gan[x.end():]))) for x in re.finditer(_N, gan)
                    if not re.search(r"(?:thang|PMID:?|mục) ?$", gan[:x.start()]) and not re.match(r"\s*m²", gan[x.end():]) and not re.fullmatch(r"(?:19|20)\d\d", x[1])]
        if so_truoc and ("," in m[1] + m[2] or "%" in m[0] or re.search(r"1\.?000", c)):
            thap, cao = sorted((_gia_tri(m[1]), _gia_tri(m[2])))
            if re.search(r"[−-]$", truoc) and not re.search(r"[−-]\s*$", re.sub(r"^\s*%?\s*[–−-]", "", c[m.end(1):m.start(2)])):
                thap = 0.0                 # «0,39 (−0,51 đến 1,29)»: khoảng vắt qua 0, ước lượng (đã bỏ dấu) nằm từ 0 trở lên
            x = _uoc_luong(so_truoc, thap, cao)
            ra.append((" ~ ".join((x, m[1], m[2])), [None if y == "?" else _gia_tri(y) for y in (x, m[1], m[2])], False))
    return ra


def _lien_so(goc: str) -> str:
    return re.sub(r"(?<=\d) (?=\.\d)", "", goc)


def _vi_tri(goc: str) -> list:
    """[(vị trí, giá trị, có dấu phần trăm hoặc đứng trong ngoặc, là số phụ?)] mọi số của bài. Số phụ là số của đơn vị (1,73 m²), của nhãn «95% CI» và cỡ
    mẫu «112/124»: chúng không tính vào thứ tự khi hỏi hai số có đứng liền nhau không. Số thứ tự đề mục («. 3.1. Stroke Scales») bị bỏ, số
    cuối câu («0.94-1.12. Sub-group analysis») thì không."""
    g = _lien_so(goc)
    phu = {i for m in _SO_PHU.finditer(g) for i in range(*m.span())}
    ra = []
    for m in re.finditer(r"(?<![\d.])(?:\d+(?:\.\d+)?|\.\d+)(?!\d)", g):
        sau = g[m.end():m.end() + 3]
        if not (re.match(r"\. ?[A-Z]", sau) and re.search(r"(?:^|[.!?:;)\]])\s*$", g[max(0, m.start() - 9):m.start()])):
            ra.append((m.start(), float(m[0]), sau.lstrip().startswith(("%", "·%", "per cent")) or g[max(0, m.start() - 1):m.start()] in ("(", "["), m.start() in phu))
    return ra


def _khop(v: float, g: float, nua: float) -> bool:
    """Số của bài `v` là số đã nêu `g`, hoặc `g` là `v` làm tròn đúng (bài 0,868, hồ sơ 0,87). `nua` là nửa đơn vị cuối của số TRONG HỒ SƠ, nên
    bài in ít chữ số hơn (0.25) không chứng minh được 24,8%."""
    return abs(v - g) <= nua + 1e-9


def co_cum(cum: tuple, vi_tri: list, nghin: bool = False) -> bool:
    """Cả cụm có nằm trong một cửa sổ hẹp của bài không. Nhận đúng số đó, số bài in chi tiết hơn mà hồ sơ làm tròn đúng, hoặc cùng số viết theo
    thang khác (phần trăm/phân số, trên 1.000 người/phần trăm). Số phần trăm phải mang dấu phần trăm hoặc đứng trong ngoặc ở bài: «3.1 days»
    không phải «3,1%»."""
    gia, phan_tram = cum[1], cum[2]
    nua = [0.5 * 10 ** -_chu_so_le(x) for x in cum[0].split(" ~ ")]
    for he in (1, 0.01) + ((0.1, 0.001) if nghin else ()):
        cho = [[p for p, v, pt, _ in vi_tri if g is None or _khop(v, g * he, n * he) and (pt or he != 1 or not phan_tram)] for g, n in zip(gia, nua)]
        if not all(cho):
            continue
        if len(cho) == 3:                  # ước lượng rồi tới hai đầu khoảng tin cậy liền nhau: không ghép đầu của kết quả này với kết quả khác
            stt = {x[0]: i for i, x in enumerate(y for y in vi_tri if not y[3])}
            cho = [[p for p in ds if p in stt] for ds in cho]
            lien = {(p, q) for p in cho[1] for q in cho[2] if abs(stt[p] - stt[q]) == 1 and abs(p - q) <= RONG[3]}
            if lien and gia[0] is None or any(abs(a - p) <= RONG[3] and 1 <= min(stt[p], stt[q]) - stt[a] <= SO_XEN for a in cho[0] for p, q in lien if a not in (p, q)):
                return True
            continue
        for p in cho[0]:
            dung = {p}
            for ds in cho[1:]:
                gan = [q for q in ds if q not in dung and abs(q - p) <= RONG[len(gia)]]
                if not gan:
                    break
                dung.add(min(gan, key=lambda q: abs(q - p)))
            else:
                return True
    return False


def thieu(cau: str, goc: str) -> list:
    """Các số của câu KHÔNG thấy trong `goc` (đã qua `chuan_goc`)."""
    ra = []
    for x, v, phan_tram in so_cua(cau):
        if co(v, goc):
            continue
        f = float(v)
        if phan_tram and any(y > 0 and co(_goc(y), goc) for y in (1 - f / 100, 1 + f / 100)):
            continue                       # «giảm 21%» suy thẳng từ 0,79; «tăng 49%» từ 1,49
        if phan_tram and co(_goc4(f / 100), goc):
            continue                       # bài ghi tỷ lệ 0.264, câu ghi 26,4%; KHÔNG làm tròn (0.248 ⇒ 0.25 từng cho qua số sai)
        ra.append(x)
    return ra


# ───────────────────────────── chữ gốc ─────────────────────────────
def _chu_tep(p: Path) -> str:
    try:
        if p.suffix == ".pdf":
            import logging
            logging.getLogger("pypdf").setLevel(logging.CRITICAL)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                from pypdf import PdfReader
                return " ".join(SM.chu_trang(t) for t in PdfReader(str(p)).pages[:150])
        t = p.read_text(encoding="utf-8", errors="replace")
        if p.suffix == ".xml":
            try:
                return SM.chu_xml(ET.fromstring(p.read_bytes()))
            except ET.ParseError:
                pass                       # XML hỏng ⇒ bỏ thẻ như HTML ở dưới
        return t if p.suffix == ".txt" else html.unescape(re.sub(r"<[^>]+>", " ", SM.doi_sup_html(re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", t))))
    except Exception:  # noqa: BLE001 — một tệp hỏng không được giết cả lượt; vắng chữ ⇒ câu ở lại danh sách chưa khớp
        return ""


def doi_khi_thieu_tom_tat(ban_ghi: str) -> str:
    """DOI của bản ghi PubMed KHÔNG có đoạn tóm tắt nào (PMID 42303374: chỉ có tên bài và tác giả, trong khi nhà xuất bản vẫn công bố tóm tắt);
    bản ghi có tóm tắt, hoặc không có DOI ⇒ chuỗi rỗng."""
    doan = [d.strip() for d in re.split(r"\n\s*\n", ban_ghi or "")]
    if any(len(d) > 300 and not re.match(r"Author information|Conflict of|Comment |Erratum|Update |©", d) and len(re.findall(r"\(\d+\)", d)) < 5 for d in doan):
        return ""
    m = re.search(r"\bdoi:\s*(10\.\d{4,9}/\S+)", ban_ghi or "")
    return m[1].rstrip(".;,") if m else ""


class Kho:
    """Chữ gốc theo PMID (toàn văn, tóm tắt) và theo URL (bản lưu nguồn cơ quan). Toàn văn đọc trước, PDF đọc sau cùng vì chậm."""

    def __init__(self, goc: Path, mang: bool = True, lay_tom_tat=None, lay_nxb=None):
        k = Path(goc) / "EBM-Dashboards" / "toan_van_oa"
        self.mang, self.tep, self.url, self._nho = mang, {}, {}, {}
        self._tom_tat, self._nxb, self._doi = lay_tom_tat or (lambda pm: _nap("kiem_so_lieu").lay_tom_tat(pm)), lay_nxb or (lambda doi: _nap("kiem_so_lieu").lay_tom_tat_nxb(doi)), {}
        for p in sorted(k.iterdir()) if k.is_dir() else []:
            m = re.match(r"PMID-(\d+)[_.]", p.name)
            if m and p.suffix in (".xml", ".html", ".pdf", ".txt"):
                self.tep.setdefault(m[1], []).append(p)
        for p in sorted((k / "nguon_chinh_thuc").glob("*.json")) if (k / "nguon_chinh_thuc").is_dir() else []:
            try:
                h = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if p.with_suffix(".txt").is_file():
                for u in {h.get("url"), h.get("url_cuoi")} - {None, ""}:
                    self.url[u] = p.with_suffix(".txt")

    def _doc(self, khoa: str, lay) -> str:
        if khoa not in self._nho:
            self._nho[khoa] = chuan_goc(lay() or "")
        return self._nho[khoa]

    def _pubmed(self, pm: str) -> str:
        t = self._tom_tat(pm) or ""
        self._doi[pm] = doi_khi_thieu_tom_tat(t)
        return t

    def cac_lop(self, pmid: list, url: str):
        """Sinh dần chữ gốc, lớp rẻ trước: chữ của kho và nguồn cơ quan ⇒ tóm tắt PubMed (PubMed không có thì của nhà xuất bản) ⇒ PDF."""
        for p in [t for pm in pmid for t in self.tep.get(pm, []) if t.suffix != ".pdf"] + ([self.url[url]] if url in self.url else []):
            yield p.name, self._doc(str(p), lambda p=p: _chu_tep(p))
        if self.mang:
            for pm in pmid:
                yield "tóm tắt PMID " + pm, self._doc("ab:" + pm, lambda pm=pm: self._pubmed(pm))
                if self._doi.get(pm):
                    yield "tóm tắt của nhà xuất bản (Crossref) PMID " + pm, self._doc("nxb:" + pm, lambda pm=pm: self._nxb(self._doi[pm]))
        for p in [t for pm in pmid for t in self.tep.get(pm, []) if t.suffix == ".pdf"]:
            yield p.name, self._doc(str(p), lambda p=p: _chu_tep(p))


def nguon_cua(it: dict, cau: str) -> tuple:
    """(PMID của mục trước, rồi PMID nêu trong câu và tài liệu tham khảo; URL của mục)."""
    chinh = re.findall(r"\d{7,8}", str(it.get("pmid") or ""))
    phu = re.findall(r"PMID:? *(\d{7,8})", "%s %s" % (cau, json.dumps([it.get(k) for k in ("references", "effectText", "gradeSource")], ensure_ascii=False)))
    return list(dict.fromkeys(chinh + phu)), str(it.get("url") or "")


def doi_chieu(cau: str, it: dict, kho: Kho) -> tuple:
    """(các số, cụm số chưa thấy; chỗ đã đọc). Gom dần qua các lớp: hiệu số ở tóm tắt, số ca ở bảng toàn văn. Không có chữ gốc nào ⇒ (None, [])."""
    con, doc, thay = None, [], set()
    pmid, url = nguon_cua(it, cau)
    cum, nghin = cum_so(cau), bool(_NGHIN.search(cau))
    if not so_cua(cau):
        return [], ["câu không có số cốt lõi"]
    for ten, chu in kho.cac_lop(pmid, url):
        if len(chu) < 50:
            continue
        doc.append(ten)
        t = thieu(cau, chu)
        con = t if con is None else [x for x in con if x in t]
        if cum:
            vt = _vi_tri(chu)
            roi = [c for c in cum if co_cum(c, vt, nghin)]
            cum, thay = [c for c in cum if c not in roi], thay | {x for c in roi for x in c[0].split(" ~ ")}
            con = [x for x in con if x not in thay]        # cả cụm đã thấy (kể cả ở thang khác) thì từng số trong đó cũng đã thấy
        if not con and not cum:
            break
    return (None if con is None else con + [c[0] for c in cum]), doc


# ───────────────────────────── mọi ô của một bảng ─────────────────────────────
O_KHONG_SOI = {"references", "source", "url", "pmid", "doi", "id", "design", "gradeLevel", "decision", "critical_appraisal", "rob", "effect", "effectText", "pico"}
_TY_SO = re.compile(r"\b(?:a|s)?(?:HR|RR|OR|IRR|SMD|SIR)\b\s*(?:gộp |hiệu chỉnh )?[=:]?\s*[−-]?(\d+[.,]\d+)")


def _chu_trong(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, (dict, list)):
        for v in (o.values() if isinstance(o, dict) else o):
            yield from _chu_trong(v)


def _cau_trong(o) -> list:
    return [c for s in _chu_trong(o) for c in re.split(r"(?<=[.;])\s+(?=[A-ZĐÀ-Ỹ(])", CS._gon(s)) if re.search(r"\d", c)]


def _so_viet(o) -> list:
    """Vị trí số của chữ TIẾNG VIỆT trong bảng (hàng nghìn dấu chấm, thập phân dấu phẩy), cùng dạng với `_vi_tri` của bài gốc."""
    t = re.sub(r"(?<![\d.,])\d{1,3}(?:\.\d{3})+(?![\d.])", lambda m: m[0] if m[0].startswith("0.") else m[0].replace(".", ""), CS._gon(" . ".join(_chu_trong(o))))
    return _vi_tri(re.sub(r"(?<=\d),(?=\d)", ".", t))


def _noi(cac: list) -> list:
    """Nối vị trí số của nhiều đoạn, cách nhau đủ xa để không cụm nào ghép được số của hai đoạn."""
    ra, lech = [], 0
    for ds in cac:
        ra += [(x[0] + lech, *x[1:]) for x in ds]
        lech += (ds[-1][0] if ds else 0) + 1000
    return ra


def cum_hieu_so(it: dict) -> tuple | None:
    """Cụm của ô hiệu số có cấu trúc, viết đủ chữ số lẻ: máy lưu 0,80 thành 0.8, để nguyên thì phép so nhận cả 0,81."""
    e = it.get("effect") if isinstance(it.get("effect"), dict) else {}
    so = [abs(e[k]) for k in ("hr", "lo", "hi") if isinstance(e.get(k), (int, float)) and not isinstance(e.get(k), bool)]
    if len(so) < 3:
        return None
    le = max(len(("%g" % x).partition(".")[2]) for x in so)
    return " ~ ".join(("%.*f" % (le, x)).replace(".", ",") for x in so), so, False


def _cum_va_ty_so(cau: str) -> list:
    cum = cum_so(cau)
    da = {x for c in cum for x in c[0].split(" ~ ")}
    return cum + [(x, [_gia_tri(x)], False) for x in dict.fromkeys(_TY_SO.findall(cau)) if x not in da]


_TU_TY_SO = re.compile(r"ratio|relative (?:risk|rate)|\b(?:a|s)?(?:HR|RR|OR|IRR|SMD|SIR)s?\b|hazard|odds|standardi[sz]ed mean|smd", re.I)
_DON_VI_SAU = re.compile(r" ?(?:%|(?:mg|g|kg|kgf|mm|cm|m|mL|ml|L|mmol|years?|months?|weeks?|days?|points?)\b)")
_TRO_MUC = re.compile(r"(?:ITEM-|\b[Mm]ục )0?(\d{1,3})\b")


def co_ty_so(cum: tuple, vi_tri: list, chu: str) -> bool:
    """Một tỷ số đứng LẺ (không kèm khoảng tin cậy) có thật là tỷ số ở bài không: ngay sau nó là hai đầu một khoảng chứa nó, hoặc ngay trước
    nó có chữ chỉ tỷ số (giữa hai bên không quá hai con số khác) và sau nó không có đơn vị đo. Một số trùng tình cờ («1.96 mg», «z = 1.96») không chứng minh được «HR 1,96»."""
    v, nua = cum[1][0], 0.5 * 10 ** -_chu_so_le(cum[0])
    so = [x for x in vi_tri if not x[3]]
    for i, x in enumerate(so):
        if _khop(v, x[1], nua):
            sau = so[i + 1:i + 3]
            if len(sau) == 2 and sau[1][0] - x[0] <= RONG[3] and min(sau[0][1], sau[1][1]) <= x[1] <= max(sau[0][1], sau[1][1]) and sau[0][1] != sau[1][1]:
                return True
            tu = [m.end() for m in _TU_TY_SO.finditer(chu, max(0, x[0] - 90), x[0])]
            if tu and sum(tu[-1] <= y[0] < x[0] for y in so) <= 2 and not _DON_VI_SAU.match(chu, x[0] + len(re.match(r"[\d.]+", chu[x[0]:])[0])):
                return True
    return False


def soi_bang(d: dict, kho: Kho) -> dict:
    """Mọi cụm số ở MỌI ô của một bảng so với bài gốc của mục; tóm tắt đầu bảng và khối khuyến nghị so với chính các mục.
    {"soi": số cụm, "thieu": [(mã, ô, câu, [cụm chưa thấy])], "tinh": [mã mục có câu trên 1.000 người do máy tính từ số ca, bài không in sẵn],
    "khong_goc": [mã mục không có chữ gốc nào để đọc]}. Chỉ nêu, không phán sai."""
    muc = [it for it in d.get("items") or [] if isinstance(it, dict)]
    ra = {"soi": 0, "thieu": [], "tinh": [], "khong_goc": []}
    chu_muc = _so_viet([[{k: v for k, v in it.items() if k not in ("references", "source", "critical_appraisal")}, (cum_hieu_so(it) or ("",))[0].replace(" ~ ", " ; ")] for it in muc])
    # Tỷ số đứng lẻ chỉ được miễn khi có ở ô kết quả của CHÍNH mục, hay của mục mà câu trỏ tới: «HR 1.96» của RA_EULAR2024 từng lọt vì một mục khác có số 1,96
    ket = {it.get("id"): _so_viet([it.get("effectText") or "", ((cum_hieu_so(it) or ("",))[0]).replace(" ~ ", " ; ")]) for it in muc}
    ket_moi_muc = _noi(list(ket.values()))

    def tro(cau: str) -> list:
        return _noi([ket["ITEM-%02d" % int(n)] for n in _TRO_MUC.findall(cau) if "ITEM-%02d" % int(n) in ket])

    for it in muc:
        can = []
        if cum_hieu_so(it):
            can.append(["ô hiệu số", CS.cau_hieu_so(it) or CS._gon("%s %s" % (it["effect"].get("measure"), it["effect"].get("ci"))), [cum_hieu_so(it)]])
        can += [["ô kết quả", c, [x for x in _cum_va_ty_so(c) if len(x[1]) > 1 or not co_cum(x, tro(c))]] for c in _cau_trong(it.get("effectText") or "")]
        for o, v in it.items():
            if o not in O_KHONG_SOI:       # số nhắc lại từ ô kết quả của mục này hay mục khác («xem ITEM-16») đã được soi ở chính ô ấy
                can += [[o, c, [x for x in _cum_va_ty_so(c) if not co_cum(x, ket_moi_muc if len(x[1]) > 1 else ket[it.get("id")] or [])
                                and not (len(x[1]) == 1 and co_cum(x, tro(c)))]] for c in _cau_trong(v)]
        can = [x for x in can if x[2]]
        ra["soi"] += sum(len(x[2]) for x in can)
        pmid, url = nguon_cua(it, json.dumps(it, ensure_ascii=False))
        doc = 0
        for _ten, chu in kho.cac_lop(pmid, url) if can else []:
            if len(chu) < 50:
                continue
            doc, vt, chu = doc + 1, _vi_tri(chu), _lien_so(chu)      # `chu` cùng toạ độ với `vt`
            for x in can:
                x[2] = [c for c in x[2] if not (co_cum(c, vt, bool(_NGHIN.search(x[1]))) if len(c[1]) > 1 else co_ty_so(c, vt, chu))]
            can = [x for x in can if x[2]]
            if not can:
                break
        if can and not doc:
            ra["khong_goc"].append(it.get("id"))
        else:
            for o, c, con in can:
                if _NGHIN.search(c):       # hiệu số và khoảng tin cậy của câu này do máy tính; phép tính đã có `loi_1000` canh
                    con, tinh = [x for x in con if not re.search(r"(?:bớt|thêm) %s\b" % re.escape(x[0].split(" ~ ")[0]), c) and not _CAP_NHOM.search(c)], con
                    if tinh and it.get("id") not in ra["tinh"]:
                        ra["tinh"].append(it.get("id"))
                if con:
                    ra["thieu"].append((it.get("id"), o, c, [x[0] for x in con]))
    for o in ("summary", "etd"):
        for c in _cau_trong(d.get(o) or {}):
            cum = _cum_va_ty_so(c)
            ra["soi"] += len(cum)
            con = [x[0] for x in cum if not co_cum(x, chu_muc, bool(_NGHIN.search(c)))]
            if con:
                ra["thieu"].append(("đầu bảng", o, c, con))
    return ra


def lenh_moi_o(tep: list, goc: Path, mang: bool) -> int:
    X, kho, ma = CS._nap("xuat_obsidian"), Kho(goc, mang=mang), 0
    for t in tep:
        d, loi = X.doc_dashboard(Path(t))
        if d is None or not kho.tep and not mang:
            print("⚪ %s: KHÔNG ĐO ĐƯỢC (%s)" % (Path(t).stem[-48:], loi or "không có kho toàn văn và không hỏi PubMed"))
            ma = max(ma, 3)
            continue
        r = soi_bang(d, kho)
        for m, o, c, con in r["thieu"]:
            print("🟠 [%s] %s · chưa thấy trong %s: %s\n    %s" % (m, o, "mục nào của bảng" if m == "đầu bảng" else "bài gốc", "; ".join(con), c[:300]))
        if r["tinh"]:
            print("ℹ Câu trên 1.000 người do máy tính từ số ca, bài không in sẵn số đó: %s" % ", ".join(map(str, r["tinh"])))
        if r["khong_goc"]:
            print("⚪ Không có chữ gốc để đọc: %s" % ", ".join(map(str, r["khong_goc"])))
        print("Tổng: %d cụm số · %d câu có số chưa thấy ở nguồn · %d mục không có chữ gốc" % (r["soi"], len(r["thieu"]), len(r["khong_goc"])))
        ma = max(ma, 1 if r["thieu"] else 0) if ma != 3 else 3
    return ma


# ───────────────────────────── ghi sổ ─────────────────────────────
def nhap_doc_tay(so: dict, ds: list, ban_ghi: list, ngay: str) -> tuple:
    """(sổ mới, lỗi). Kết quả đọc tay phải nói đọc ở đâu; câu phải là câu đang hiện của đúng mục ở bản hiện hành."""
    theo = {}
    for kk, slug, ma, cau, _it in CS.cau_hien_hanh(ds, so):
        theo.setdefault((slug, ma), []).append((kk, cau))
    moi, loi = dict(so.get("doi_chieu") or {}), []
    for i, b in enumerate(ban_ghi, 1):
        cac = [(kk, c) for kk, c in theo.get((b.get("bang"), b.get("ma")), []) if CS._chuan(c) == CS._chuan(b.get("cau") or "")]
        if not cac:
            loi.append("bản ghi %d: %s %s không có câu này ở bản hiện hành" % (i, b.get("bang"), b.get("ma")))
        elif len(CS._gon(b.get("nguon"))) < NGUON_TOI_THIEU:
            loi.append("bản ghi %d: chưa nói đọc ở nguồn nào" % i)
        else:
            moi[CS.khoa_cau(*cac[0])] = {"ngay": ngay, "kieu": "doc_tay", "nguon": CS._gon(b["nguon"])}
    return (so, loi) if loi else ({**so, "doi_chieu": moi}, [])


def main(argv: list | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description="Đối chiếu từng con số của câu số liệu với bài gốc")
    p.add_argument("--goc", default=str(Path(__file__).resolve().parents[1]))
    p.add_argument("--chay", action="store_true", help="đối chiếu các câu chưa có kết quả")
    p.add_argument("--bang", default="", help="chỉ các bảng có tên chứa chuỗi này")
    p.add_argument("--khong-mang", action="store_true", help="chỉ dùng chữ trong kho, không gọi PubMed")
    p.add_argument("--doc-tay", metavar="TỆP", help="nhập kết quả đọc tay (JSON)")
    p.add_argument("--ghi", action="store_true", help="ghi kết quả vào sổ")
    p.add_argument("--moi-o", nargs="+", metavar="BẢNG.html", help="soi mọi con số ở mọi ô của bảng với bài gốc (chỉ nêu, không ghi)")
    a = p.parse_args(argv)
    goc = Path(a.goc)
    if a.moi_o:
        return lenh_moi_o(a.moi_o, goc, not a.khong_mang)
    ds, so = CS._bang_hien_hanh(goc), CS.doc_so(goc)
    if not ds or so is None:
        print("⚪ Không đo được: thiếu bảng hoặc thiếu sổ EBM-Dashboards/%s" % CS.TEN_SO)
        return 3
    ngay, doi = dt.date.today().isoformat(), False
    if a.doc_tay:
        try:
            ban_ghi = json.loads(Path(a.doc_tay).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print("✗ Không đọc được %s: %s" % (a.doc_tay, e))
            return 2
        so, loi = nhap_doc_tay(so, ds, ban_ghi, ngay)
        if loi:
            print("✗ KHÔNG ghi: %d lỗi" % len(loi) + "".join("\n  · " + x for x in loi[:20]))
            return 2
        doi = True
        print("✓ %d kết quả đọc tay hợp lệ" % len(ban_ghi))
    if a.chay:
        kho, moi, khop = Kho(goc, mang=not a.khong_mang), dict(so.get("doi_chieu") or {}), 0
        for kk, slug, ma, cau, it in CS.cho_doi_chieu(ds, so):
            if a.bang not in slug:
                continue
            con, doc = doi_chieu(cau, it, kho)
            if con == []:
                khop += 1
                moi[CS.khoa_cau(kk, cau)] = {"ngay": ngay, "kieu": "may", "phep": CS.PHEP_MAY, "nguon": "; ".join(doc)[:200]}
            else:
                print("🟠 %s · %s · %s\n    %s" % (slug, ma, "không có chữ gốc" if con is None else "chưa thấy: " + ", ".join(con), cau))
        so, doi = {**so, "doi_chieu": moi}, doi or khop > 0
        print("Máy khớp đủ %d câu" % khop)
    if doi:
        print("✓ Đã ghi vào %s" % CS.ghi_tep(goc, so).name if a.ghi else "(chạy khô: thêm --ghi để lưu)")
    con = CS.cho_doi_chieu(ds, so)
    print("%s %d câu số liệu đang hiện · %d chưa đối chiếu với bài gốc" % ("🟠" if con else "✓", len(CS.cau_hien_hanh(ds, so)), len(con)))
    return 1 if con else 0


if __name__ == "__main__":
    raise SystemExit(main())
