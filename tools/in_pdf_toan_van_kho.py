#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""in_pdf_toan_van_kho.py — IN TOÀN VĂN HTML/XML ĐÃ ĐỌC trong kho thành PDF để EndNote gắn được (18/10/2026).

VÌ SAO CÓ. Bác sĩ báo 18/10/2026 «Các trích dẫn trong EndNote vẫn chưa đầy đủ về toàn văn». Đo cùng ngày trên 873 bản ghi của
60 nhóm «EBM · …»: 370 đã có tệp, nhưng **320 bản ghi có toàn văn THẬT trong kho dưới dạng XML JATS (PMC) hoặc HTML (Unpaywall,
phiên Chrome có uỷ quyền) mà EndNote vẫn trống** — `nap_endnote_chu_de.py` chỉ gắn `PMID-<n>_*.pdf`. Toàn văn đã đọc, đã qua cổng
nội dung, chỉ thiếu một bản PDF để đính kèm.

LÀM GÌ. Với mỗi PMID mà kho có toàn văn thật (`doc_toan_van_co_nguoi.tep_toan_van_that` — HTML phải qua cổng nội dung) nhưng
CHƯA có PDF nào: dựng HTML in (JATS → HTML tối giản; HTML lưu sẵn → bỏ script/ảnh/khung nhúng/tài nguyên ngoài), in bằng Chrome
headless (cùng cách `docx_sang_pdf_giu_mau.py`) ra `PMID-<n>_BANIN.pdf`. `nap_endnote_chu_de.py` nhận hậu tố `BANIN` với ưu tiên
THẤP NHẤT (PDF gốc của NXB/Unpaywall/TDM luôn thắng).

KHÔNG LÀM GÌ.
  • Không tạo toàn văn mới: `BANIN` KHÔNG khớp `TEN_TEP_TOAN_VAN` ⇒ sổ toàn văn (`bao_phu_cuc_bo`) và cổng BH161 không đếm nó —
    độ phủ chỉ tính từ tệp nguồn đã qua cổng.
  • Không in trang chỉ có tóm tắt/tường phí: HTML không qua cổng nội dung bị bỏ (fail-closed).
  • Không gọi mạng: mọi `<script>`, `<img>`, `<iframe>`, `<link>`, `<object>`, `<video>`, `<audio>`, `<source>` bị gỡ trước khi in
    (bản lưu phiên Chrome còn nhúng PDF base64 trong `<script>` — cũng gỡ).
  • Bản in từ `_CHR.html` là nội dung CÓ BẢN QUYỀN lưu trong phiên uỷ quyền của bác sĩ: dải đầu trang ghi rõ nguồn và «dùng nội
    bộ, không phân phối lại» (doctrine §2septies).

Chạy:  python3 tools/in_pdf_toan_van_kho.py                       # chạy khô: liệt kê bài sẽ in
       python3 tools/in_pdf_toan_van_kho.py --ap-dung             # in thật vào kho
       python3 tools/in_pdf_toan_van_kho.py --file <dashboard> --ap-dung   # chỉ PMID của một dashboard (bộ năm ⑧)
       python3 tools/in_pdf_toan_van_kho.py --pmid 123 456 --ap-dung
Sau khi in: `python3 tools/nap_endnote_chu_de.py --gan-kho --ap-dung` gắn PDF vào bản ghi chưa có tệp.
Mã thoát: 0 xong (hoặc không có gì để in) · 1 có bài in lỗi · 2 không đo được (thiếu kho/trình duyệt) · 3 tham số sai.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import html as _html
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
HAU_TO = "BANIN"
MA_OK, MA_LOI, MA_KHONG_DO, MA_THAM_SO = 0, 1, 2, 3
CO_TOI_THIEU = 2048            # PDF nhỏ hơn mức này coi như in hỏng (trang trắng)
THOI_GIAN_IN = 180

_TAG_GO = re.compile(r"<(script|style|iframe|object|video|audio|noscript|svg|template)\b[^>]*>.*?</\1\s*>", re.I | re.S)
_TAG_DON_GO = re.compile(r"<(img|link|source|embed|meta|base|input|iframe|script)\b[^>]*/?>", re.I)
_TAG_HTML_MO = re.compile(r"<\s*(html|head|body)\b[^>]*>", re.I)
_TAG_HTML_DONG = re.compile(r"<\s*/\s*(html|head|body)\s*>", re.I)
_DOCTYPE = re.compile(r"<!doctype[^>]*>", re.I)
_CHU_THICH_PHIEN = re.compile(r"<!--\s*ebm-phien:.*?-->", re.S)
# Khai báo ẨN ghi thẳng trong thuộc tính style (NIHR Journals Library 10/11/2026: mỗi chương báo cáo là
# <div class="section_wrapper" style="display: none;"> — JS của trang chỉ mở một chương khi bấm). Bản lưu không còn JS ⇒ phải bỏ
# khai báo ẩn, nếu không PDF in ra chỉ còn phần tóm tắt (đo: 2 trang / 4.839 ký tự thay vì 86.891 ký tự thân bài).
_AN_TRONG_STYLE = re.compile(r"(display\s*:\s*none|visibility\s*:\s*hidden)\s*(!important)?\s*;?", re.I)
_THUOC_TINH_STYLE = re.compile(r"(\sstyle\s*=\s*)(\"[^\"]*\"|'[^']*')", re.I)

CSS = """
@page { size: A4; margin: 14mm 13mm; }
@page ngang { size: A4 landscape; margin: 13mm 14mm; }
body { font: 10.5pt/1.45 "Times New Roman", Georgia, serif; color: #111; overflow-wrap: anywhere; }
body * { max-width: 100%; }
.ngang { page: ngang; }
pre, code { white-space: pre-wrap; }
a { color: inherit; text-decoration: none; }
.banin { font: 9pt/1.35 "Times New Roman", Georgia, serif; color: #444; border: 1px solid #bbb;
         background: #f4f4f4; padding: 6px 8px; margin-bottom: 12px; }
h1 { font-size: 15pt; line-height: 1.25; margin: 4px 0 6px; }
h2 { font-size: 12.5pt; margin: 14px 0 4px; }
h3 { font-size: 11pt; margin: 10px 0 3px; }
h4, h5, h6 { font-size: 10.5pt; margin: 8px 0 2px; }
.meta { font-size: 9pt; color: #333; margin: 2px 0; }
table { border-collapse: collapse; font-size: 8.5pt; margin: 6px 0; max-width: calc(100% - 1px); }
td, th { border: 1px solid #999; padding: 2px 4px; vertical-align: top; overflow-wrap: break-word; }
.bang, .hinh, .hop { margin: 8px 0; page-break-inside: avoid; }
.chu-thich { font-size: 9pt; }
.chu-thich p { margin: 2px 0; }
ol.tltk { font-size: 8.5pt; }
ol.tltk li.khong-so { list-style: none; }
blockquote { margin: 6px 18px; color: #333; }
sup, sub { line-height: 0; }
""" + """
.mixed-citation, .mixed-citation *, .cit-auth-list, .cit-auth-list li, .biblioentry .label, .biblioentry .citations, .biblioentry .citation, .citation-content, .citation-content > div,
.info-card-affilitation .aff *, .keyword, .display-inline { display: inline; }
.cit-auth-list { padding: 0; }
.ref-content > .label, .biblioentry .label, .citation-content > div { margin-right: .35em; }
cite { font-style: normal; }
div.heading-text, span.heading-text, div.h3, div.h4, div.h5 { display: block; font-weight: bold; font-size: 11pt; margin: 10px 0 3px; }
div.h3, span.h3 { font-size: 12.5pt; }
"""  # kiểu chữ của trang gốc mà bản in từ HTML không mang theo: thiếu nó thì mỗi mảnh của một tài liệu tham khảo (Oxford, BMJ, NEJM, Lancet) rơi một dòng, đề mục JAMA lẫn vào bài

# Một bảng rộng hơn trang thì Chrome co chữ của CẢ bài cho vừa: đo 27/12/2026, 378 trong 4.230 bản in có chữ thân bài dưới 8,4 pt, nhỏ nhất 5,7 pt. Trước khi in,
# thu nhỏ riêng từng bảng quá rộng; bảng phải thu quá một phần tư thì sang trang ngang. Số đo là px ở 96 dpi: vùng in A4 đứng 184 mm, A4 ngang 269 mm.
CO_BANG = """
(function () {
  var DUNG = 695, NGANG = 1016;
  document.body.style.cssText += ';margin:0;width:' + DUNG + 'px';
  document.querySelectorAll('td,th').forEach(function (o) { if (/[^\\s\\-\\/]{25}/.test(o.textContent)) o.style.overflowWrap = 'anywhere'; });
  document.querySelectorAll('table').forEach(function (t) {
    var cho = Math.min(DUNG, t.parentElement.clientWidth || DUNG), rong = t.offsetWidth;
    if (rong <= cho + 1) return;
    if (cho / rong < 0.75) { (t.closest('.bang,figure') || t).classList.add('ngang'); cho = NGANG; }
    if (rong > cho - 6) t.style.zoom = (cho - 6) / rong;        // chừa 6 px cho viền, vì Chrome làm tròn lên khi thu nhỏ
  });
  document.body.style.width = '';
})();
"""


# ───────────────────────── nạp mô-đun anh em ─────────────────────────

def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


_SM = None


def _sm():
    """Số mũ, số chú thích giữ đúng dạng khi rút chữ của công thức, tên bài, danh mục tham khảo."""
    global _SM
    if _SM is None:
        _SM = _nap("_so_mu_in_pdf", "so_mu.py")
    return _SM


_DTV = None


def dtv():
    """Mô-đun `doc_toan_van_co_nguoi` — nguồn sự thật DUY NHẤT về «tệp toàn văn thật» và vị trí kho."""
    global _DTV
    if _DTV is None:
        _DTV = _nap("_dtv_in_pdf", "doc_toan_van_co_nguoi.py")
    return _DTV


# ───────────────────────── JATS → HTML ─────────────────────────

def _ten(el: ET.Element) -> str:
    """Tên thẻ bỏ không gian tên ({mml}math → math)."""
    return el.tag.rsplit("}", 1)[-1] if isinstance(el.tag, str) else ""


def _e(s: str | None) -> str:
    return _html.escape(s or "", quote=False)


_THE_NOI_TUYEN = {"italic": "i", "bold": "b", "sup": "sup", "sub": "sub", "underline": "u", "sc": "span", "monospace": "code"}
_BO_QUA = {"graphic", "inline-graphic", "media", "alternatives-graphic", "object-id", "permissions", "custom-meta-group",
           "funding-group", "history", "kwd-group", "counts", "article-categories", "self-uri", "related-article",
           "processing-meta"}
_LIEN_NHAU = {"ext-link", "uri", "email", "inline-supplementary-material"}
_DIA_CHI = r"(?:https?://|www\.|NCT\d|[\w.+-]+@|[\w-]+\.(?:gov|org|com|net|edu)\b)"
_THE_BANG = {"table", "thead", "tbody", "tfoot", "tr", "td", "th", "col", "colgroup"}


def _dich(c: ET.Element) -> str:
    return next((v for k, v in c.attrib.items() if k.endswith("href")), None) or _chu(c)


def _ngan_lien_ket(truoc: str, sau: str) -> str:
    """Hai liên kết khác đích đứng sát nhau từng in dính («clinicaltrials.govNCT03313453»): hai địa chỉ thì ngăn bằng «; », chữ thường thì một khoảng trắng.
    Một cụm chữ bị tách thành nhiều liên kết CÙNG đích («children aged 5» «to» «16», NICE) thì để nguyên."""
    a, b = (re.sub(r"<[^>]+>", "", x) for x in (truoc, sau))
    if not (a[-1:].isalnum() or a[-1:] == "/") or not b[:1].isalnum():
        return ""
    return "; " if re.search(_DIA_CHI + r"\S*\Z", a) and re.match(_DIA_CHI, b) else " "


def _con(el: ET.Element, sau: int) -> str:
    """Nội dung bên trong một phần tử: text + từng con (kèm tail)."""
    out, truoc = [_e(el.text)], None
    for c in el:
        h = _dung(c, sau)
        if _ten(c) == "xref" or c.get("ref-type"):                      # số chú thích được nâng đã đổi tên thẻ thành <sup>
            h = re.sub(rf"\A{_NGAT}|{_NGAT}\Z", "", h)
            if h[:1].isdecimal() and "".join(out[-2:])[-1:].isdecimal():
                h = ("," if _ten(el) == "sup" else " ") + h        # «[<xref>1</xref><xref>2</xref>]» từng in thành «[12]»
            elif h and c.get("ref-type") in _sm()._LOAI_CHU_THICH and (_ten(el) == "sup" or h.startswith("<sup>")):
                h = _MOC + h
        elif h and truoc is not None and _ten(c) in _LIEN_NHAU and _dich(truoc) != _dich(c):
            h = _ngan_lien_ket("".join(out), h) + h
        truoc = None if (c.tail or "").strip() or _ten(c) not in _LIEN_NHAU else c if h else truoc
        out.append(h)
        out.append(_e(c.tail))
    return "".join(out)


def _dung(el: ET.Element, sau: int = 2) -> str:
    """Một phần tử JATS → HTML (không gồm tail). `sau` = cấp đề mục cho tiêu đề phần kế tiếp."""
    t = _ten(el)
    if t in _BO_QUA:
        return ""
    if t in ("sup", "sub"):                # «<sup>⏎7⏎</sup>»: khoảng trắng trong thẻ cũng hiện ra trước số
        x = _con(el, sau)
        if t == "sup":                     # thẻ lồng nhau thì số bị nâng hai lần; «4⏎–6», «1 - 3» là một dãy
            x = re.sub(rf"(?<=[\d>])[{_TR}]*([{_GA}])[{_TR}]*(?=(?:<\w+>|{_MOC})*\d)", r"\1", re.sub(r"</?sup>", "", x))
        return f"<{t}>{x.strip()}</{t}>" + (" " if x[-1:] == " " and (el.tail or "")[:1].isalnum() else "")
    if t in _THE_NOI_TUYEN:
        h = _THE_NOI_TUYEN[t]
        return f"<{h}>{_con(el, sau)}</{h}>"
    if t == "p":
        return f"<p>{_con(el, sau)}</p>"
    if t == "sec" or t == "app" or t == "ack":
        tieu_de = el.find("./{*}title") if el.find("./{*}title") is not None else el.find("title")
        cap = min(max(sau, 2), 6)
        dau = f"<h{cap}>{_con(tieu_de, sau + 1)}</h{cap}>" if tieu_de is not None else ""
        than = "".join(_dung(c, sau + 1) + _e(c.tail) for c in el if c is not tieu_de)
        return f"<div class='muc'>{dau}{than}</div>"
    if t == "title":
        cap = min(max(sau, 2), 6)
        return f"<h{cap}>{_con(el, sau)}</h{cap}>"
    if t in ("list",):
        loai = "ol" if (el.get("list-type") or "").startswith(("order", "alpha", "roman")) else "ul"
        return f"<{loai}>" + "".join(_dung(c, sau) for c in el if _ten(c) == "list-item") + f"</{loai}>"
    if t == "list-item":
        return f"<li>{_con(el, sau)}</li>"
    if t == "disp-quote":
        return f"<blockquote>{_con(el, sau)}</blockquote>"
    if t == "table-wrap":
        nhan = el.find("./{*}label") if el.find("./{*}label") is not None else el.find("label")
        tom = el.find("./{*}caption") if el.find("./{*}caption") is not None else el.find("caption")
        dau = (f"<b>{_con(nhan, sau)}</b> " if nhan is not None else "") + (_con(tom, sau) if tom is not None else "")
        bang = "".join(_dung(c, sau) for c in el.iter() if _ten(c) == "table")
        chan = "".join(f"<div class='chu-thich'>{_con(c, sau)}</div>" for c in el if _ten(c) == "table-wrap-foot")
        return f"<div class='bang'><div class='chu-thich'>{dau}</div>{bang}{chan}</div>"
    if t in _THE_BANG:
        thuoc = "".join(f' {k}="{_html.escape(v)}"' for k, v in el.attrib.items() if k in ("colspan", "rowspan"))
        return f"<{t}{thuoc}>{_con(el, sau)}</{t}>"
    if t == "fig":
        nhan = el.find("./{*}label") if el.find("./{*}label") is not None else el.find("label")
        tom = el.find("./{*}caption") if el.find("./{*}caption") is not None else el.find("caption")
        dau = (f"<b>{_con(nhan, sau)}</b> " if nhan is not None else "") + (_con(tom, sau) if tom is not None else "")
        return f"<div class='hinh chu-thich'>[Hình — chỉ giữ chú thích] {dau}</div>"
    if t == "supplementary-material":
        x = _con(el, sau).strip()
        return f"<div>{x}</div>" if x else ""
    if t == "boxed-text":
        return f"<div class='hop'>{_con(el, sau)}</div>"
    if t in ("label", "caption"):
        return _con(el, sau)
    if t in ("xref", "ext-link", "uri", "named-content", "styled-content", "abbrev", "email"):
        return _con(el, sau)
    if t in ("disp-formula", "inline-formula", "math"):
        ngan = "\n" if t == "disp-formula" else ""
        return f"{ngan}<span>{_e(_sm().chu_xml(el))}</span>{ngan}"
    if t in ("fn",):
        con = list(el)
        if len(con) > 1 and _ten(con[0]) == "label" and _ten(con[1]) == "p":            # nhãn đứng liền trước chữ của chú thích, in nhỏ phía trên
            nhan = " ".join(_con(con[0], sau).split())
            nhan = f"<sup>{nhan}</sup>" if _sm()._NHAN_CHU_THICH.fullmatch(nhan) else nhan
            return f"<div class='chu-thich'>{nhan} {_con(con[1], sau).strip()}{''.join(_dung(c, sau) for c in con[2:])}</div>"
        return f"<div class='chu-thich'>{_con(el, sau)}</div>"
    if t == "break":
        return "<br>"
    return _con(el, sau)


def _tim(goc: ET.Element, ten: str) -> ET.Element | None:
    for e in goc.iter():
        if _ten(e) == ten:
            return e
    return None


def _chu(e: ET.Element | None) -> str:
    return " ".join(_sm().chu_xml(e).split())


def _muc_tham_khao(r: ET.Element) -> str:
    """Một mục của danh mục tham khảo. Số thứ tự lấy đúng số của bài: `<label>` nằm trong chữ mà danh sách lại tự đánh số thì in thành «1. 1. Guan W»."""
    nhan = " ".join(_chu(c) for c in r if _ten(c) == "label")
    chu = _e(" ".join(x for x in (_chu(c) for c in r if _ten(c) != "label") if x))
    so = re.fullmatch(r"[\[(]?(\d{1,4})[\])]?\.?", nhan)
    return f'<li value="{so[1]}">{chu}</li>' if so else f"<li class='khong-so'>{_e(nhan)}{' ' if nhan else ''}{chu}</li>"


_MOC = "\ue000"                          # đánh dấu số tài liệu tham khảo trong lúc dựng, bỏ trước khi in
_NT, _TR, _GA = r"(?:i|b|u|span|code)", " \\t\\r\\n\\xa0\\u2009\\u200a\\u202f", "–−‐‑-"
_NGAT = rf"[{_TR}]*\n[{_TR}]*"            # dấu xuống dòng do tệp XML tự ngắt quanh thẻ; trình duyệt hiện thành khoảng trắng
_MO, _DONG = rf"(?:<{_NT}>)*", r"(?:</(?:i|b|u|span|code|sup|sub)>)*"
_DINH = [(re.compile(m.replace("MOC", _MOC)), t) for m, t in (
    (rf"((?:<{_NT}>)+)([{_TR}]+)", r"\2\1"), (rf"([{_TR}]+)((?:</{_NT}>)+)", r"\2\1"),                       # khoảng trắng ra ngoài thẻ đậm, nghiêng
    (rf"</sup>[{_TR}]*(MOC?)<sup>(?=[+,;:)\]{_GA}])|(?<=[,;(\[{_GA}])</sup>[{_TR}]*(MOC?)<sup>", r"\1\2"),       # «<sup>(</sup>⏎<sup>2</sup>⏎<sup>)</sup>»: một cụm
    (rf"</sup>[{_TR}]*([{_GA}])[{_TR}]*(MOC?)<sup>|</sup>[{_TR}]*(,)[{_TR}]*(?:(MOC)<sup>|<sup>(?=(?:<\w+>)*MOC))", r"\1\2\3\4"),    # «³» – «⁵», «²⁰» , «²¹»: dấu ngăn cũng in nhỏ
    (rf"(</sup>)[{_TR}]+(?=MOC?<sup>)", "\\1\ue001"),                                                       # «¹² ¹³»: khoảng trắng là dấu ngăn của bài
    (rf"((?:[\w.,;:!?)\]%*†‡”\"’'»/↔]){_DONG})[{_TR}]+(?={_MO}(?:MOC{_MO}<sup>|<sup>(?:<\w+>|[(\[,])*MOC))", r"\1"),    # «trial. ¹⁴ The»
    (rf"([\w)\]%]{_DONG}){_NGAT}(?={_MO}<su[pb]>(?:(?!</su[pb]>).)*</su[pb]>(?![^\W\d_]))", r"\1"),            # «I⏎² = 90%»
    (rf"{_NGAT}(?={_DONG}(?:[,;:)\]†‡§¶]|\.(?!\d)))|(?<=[\[(]){_NGAT}", ""),                                      # «²⁰⏎,», «[⏎13»
    (r"(</sup>)(?=<sup>[a-z]</sup>[^\W\d_])", "\\1\ue001"),                                                      # «al.²⁵ ᵇOnly patients»: chú thích mới
    (r"([\da-z](?:</\w+>)*</sup>(?:</\w+>)*|[⁰¹²³⁴⁵⁶⁷⁸⁹])(MOC?<sup>(?:<\w+>|MOC)*)(?=[\da-z])", r"\1\2,"),              # «³⁰» «³¹» từng in thành «³⁰³¹»
    (r"(MOC(?:<\w+>)*<sup>(?:(?!</sup>).)*</sup>|<sup>[^<]*MOC(?:(?!</sup>).)*</sup>)(?=[^\W\d_])", r"\1 "),    # «reflux.⁴⁶A trial»
)]


def _dinh_so_mu(h: str) -> str:
    """Số mũ, số chú thích đứng sát chữ đứng trước như trên trang của tạp chí; hai số chú thích liền nhau vẫn có dấu ngăn."""
    h = _sm().ha_chi_so(h)                                                      # «CO<sup>2</sup>»; số tham khảo có `_MOC` đứng trước nên không bị nhầm
    for mau, thay in _DINH:
        h = mau.sub(thay, h)
    return h.replace("\ue001", " ").replace(_MOC, "")


def jats_sang_html(du_lieu: bytes) -> str:
    """XML JATS (PMC) → thân HTML in được: tiêu đề · tác giả · tạp chí/năm/định danh · Abstract · thân bài · tài liệu tham khảo.
    Không tải tài nguyên ngoài (hình chỉ giữ chú thích). XML hỏng ⇒ ValueError (người gọi bỏ bài đó, không in trang rỗng)."""
    try:
        goc = ET.fromstring(du_lieu)
    except ET.ParseError as e:
        raise ValueError(f"XML JATS hỏng: {e}") from e
    for x in _sm().chu_thich_mu(goc):
        x.tag = "sup"                      # số tham khảo dính sau chữ mà XML không đặt trong <sup>: «2008» + «64» từng in thành «200864»
    meta = _tim(goc, "article-meta")
    phan: list[str] = []
    tieu_de = _tim(meta, "article-title") if meta is not None else None
    if tieu_de is not None:
        phan.append(f"<h1>{_con(tieu_de, 2)}</h1>")
    if meta is not None:
        ten_tg = []
        for c in meta.iter():
            if _ten(c) == "contrib" and (c.get("contrib-type") in (None, "author")):
                ho = _chu(_tim(c, "surname"))
                ten = _chu(_tim(c, "given-names"))
                nhom = _chu(_tim(c, "collab"))
                if ho or ten or nhom:
                    ten_tg.append(nhom or f"{ten} {ho}".strip())
        if ten_tg:
            phan.append(f"<p class='meta'>{_e(', '.join(ten_tg))}</p>")
        tap_chi = _chu(_tim(goc, "journal-title"))
        nam = _chu(_tim(meta, "year"))
        tap = _chu(_tim(meta, "volume"))
        so = _chu(_tim(meta, "issue"))
        trang = "-".join(x for x in (_chu(_tim(meta, "fpage")), _chu(_tim(meta, "lpage"))) if x)
        dong = ", ".join(x for x in (tap_chi, nam, f"tập {tap}" if tap else "", f"số {so}" if so else "",
                                     f"tr. {trang}" if trang else "") if x)
        if dong:
            phan.append(f"<p class='meta'>{_e(dong)}</p>")
        dd = []
        for c in meta.iter():
            if _ten(c) == "article-id" and c.get("pub-id-type") in ("pmid", "pmc", "pmcid", "doi"):
                dd.append(f"{c.get('pub-id-type').upper()}: {_chu(c)}")
        if dd:
            phan.append(f"<p class='meta'>{_e(' · '.join(dd))}</p>")
        for c in meta:
            if _ten(c) == "abstract":
                tieu = c.get("abstract-type")
                dau_tien = next((x for x in c if _ten(x) in ("title", "sec", "p")), None)
                co_tieu_de = any(_ten(x) == "title" for x in c) or (      # abstract tự có <title>, hoặc bọc cả bài trong một <sec> tên «ABSTRACT» ⇒ không thêm đề mục trùng
                    dau_tien is not None and _ten(dau_tien) == "sec"
                    and re.fullmatch(r"\W*(?:abstract|summary)\W*", _chu(next((x for x in dau_tien if _ten(x) == "title"), None)), re.I) is not None)
                dau = "" if co_tieu_de else f"<h2>Abstract{' (' + _e(tieu) + ')' if tieu else ''}</h2>"
                phan.append(f"{dau}{_con(c, 2 if co_tieu_de else 3)}")
    than = _tim(goc, "body")
    if than is not None:
        phan.append(_con(than, 2))
    sau_bai = _tim(goc, "back")
    if sau_bai is not None:
        for c in sau_bai:
            t = _ten(c)
            if t == "ref-list":
                refs = [_muc_tham_khao(r) for r in c.iter() if _ten(r) == "ref"]
                phan.append("<h2>References</h2><ol class='tltk'>" + "".join(refs) + "</ol>")
            elif t in ("ack", "app-group", "fn-group", "sec", "notes", "glossary"):
                phan.append(_dung(c, 2))
    khai = _khai_bao_tac_gia(meta) if meta is not None else ""
    if khai:
        phan.append(khai)
    cuoi = _bang_hinh_cuoi_tep(goc)
    if cuoi:
        phan.append(cuoi)
    return _sm().nang_so_tran(_dinh_so_mu("\n".join(phan)))


def _bang_hinh_cuoi_tep(goc: ET.Element) -> str:
    """Bảng, hình, hộp nằm trong `floats-group` — con trực tiếp của `article`, NGOÀI `body`/`back` (kiểu bản thảo tác giả NIH).

    Đo 26/12/2026: trước bản vá khối này bị bỏ hẳn ⇒ 558 bản in trong kho thiếu sạch bảng, trong khi thân bài vẫn viết
    «xem Bảng 1» (vd PMID 40418812: liều trần statin theo thuốc kháng virus chỉ có ở Bảng 4). In ở CUỐI bản, sau mọi phần
    khác, để số trang của các phần đã in trước đây không đổi (tóm tắt chứng cứ dẫn theo số trang)."""
    bai = goc if _ten(goc) == "article" else _tim(goc, "article")      # tệp tải từ PMC bọc <pmc-articleset> ngoài <article>
    if bai is None:
        return ""
    muc = [_dung(x, 3) for fg in bai if _ten(fg) == "floats-group" for x in fg]
    than = "".join(m for m in muc if m)
    return f"<h2>Tables and figures (placed at the end of the source file)</h2>{than}" if than else ""


def _khai_bao_tac_gia(meta: ET.Element) -> str:
    """Khai báo nằm trong `article-meta`: `author-notes/fn|p` (xung đột lợi ích, đóng góp, ghi chú tác giả) và `funding-group`
    (câu khai tài trợ, hoặc tên nhà tài trợ + mã tài trợ). Bỏ `corresp` (địa chỉ liên hệ).

    Đo 26/10/2026: trước bản vá hai khối này bị bỏ hẳn ⇒ 267/752 bản in từ JATS thiếu `author-notes/fn`, 288 thiếu
    `funding-group`; tóm tắt ⑨ đọc bản in nên ghi «bài không khai xung đột lợi ích» trong khi bài CÓ khai (PMID 42799440,
    42914541) — kéo theo chấm sai AMSTAR-2 mục 16 / AGREE II Miền 6."""
    muc: list[str] = []
    for c in meta:
        if _ten(c) == "author-notes":
            # `fn` (BMJ, Springer…) và `p` đặt thẳng trong author-notes (JAMA «Article Information»: COI, tài trợ, vai trò nhà
            # tài trợ — đo 27/10/2026: 22 XML trong kho); bỏ `corresp` (địa chỉ liên hệ) và `title` (đã có đề mục riêng).
            muc += [_dung(x, 3) for x in c if _ten(x) in ("fn", "p")]
    for fg in (c for c in meta if _ten(c) == "funding-group"):
        cau = [f"<p>{_con(x, 3)}</p>" for x in fg.iter() if _ten(x) == "funding-statement"]
        if not cau:
            for ag in (x for x in fg.iter() if _ten(x) == "award-group"):
                ten = " · ".join(_chu(x) for x in ag.iter() if _ten(x) == "funding-source" and _chu(x))
                ma = ", ".join(_chu(x) for x in ag.iter() if _ten(x) == "award-id" and _chu(x))
                if ten:
                    cau.append(f"<p>Funding: {_e(ten)}{' (' + _e(ma) + ')' if ma else ''}</p>")
        muc += cau
    if not muc:
        return ""
    return "<h2>Author notes and funding (article metadata)</h2>" + "".join(muc)


# ───────────────────────── HTML lưu sẵn → HTML in ─────────────────────────

# Đồ dùng của trang web, không phải chữ của bài: thực đơn, ô chọn, nút bấm, thanh chia sẻ, bài gợi ý (OUP, Springer, Elsevier).
_DO_TRANG = re.compile(r"<(nav|select|button|div|ul|section|aside|header)\b([^>]*)>", re.I)
_LOP_DO_TRANG = re.compile(r"\bclass=[\"'](?:[^\"']*\s)?(?:toolbar-outer-wrap|widget-SitePageHeader|ai-onboarding-discovery-tooltip|related-topic-tags"
                           r"|c-article-recommendations|c-article-share-box|c-article-sidebar|app-masthead__access-container|app-explore-related-subjects"
                           r"|article-tools|navigation-menu-share|info-panel__article_tools|concept-badge-large|recommended-articles|related-content-area|share-popover"
                           r"|below_the_abstract_content_recommendations|widget-RelatedTags|core-collateral-(?:share|metrics)|share-self|tab-metrics-inner"
                           r"|axel-related-articles|app-article-metrics-bar|plumX-metrics|omni-advertisement\S*|omni-ovid-banner"
                           r"|gen-ai|js-left-nav-col|info-card-name|info-card-search(?:-label)?|issue-navigation|submitCommentPlaceHolder|cit-extra|external-links|share-buttons|plum-x"
                           r"|omni-article-tool-button-group|omni-ovid-footer|omni-skip-to-content-wrapper|citation-link-group|publication-control-bar|c-ad|c-status-message)(?=[\s\"'])"
                           r"|\brole=[\"']navigation[\"']|\bid=[\"']onetrust-[\w-]+[\"']", re.I)
_TU_TOI_DA_DO_TRANG, _TU_TOI_DA_KHOI = 300, 3000            # khối gọi đúng tên thì dài vẫn bỏ: «Recommended articles» của ScienceDirect chép cả tóm tắt của bài khác
# Nhãn của nút điều khiển. Nút khác nhãn này là chữ của bài: tên tác giả (Elsevier, MDPI), số tài liệu tham khảo (LWW), tên mục.
_NHAN_NUT = re.compile(
    r"(?:(?:show|hide|view|open|close|download|add|search|share|cite|save|copy|get|sign|log|manage|toggle|back|submit|cancel)\b.{0,60}"
    r"|more(?: actions| menu items)?|outline|pdf|permissions|favorite|metrics|menu|issues|media|journals|topics|information|about(?: journal)?|for authors"
    r"|collections|permalink|figure viewer|recommended articles|special issue articles|similar articles|cited by other articles|links to ncbi databases"
    r"|article figures \(\d+\)|this journal|privacy settings|your privacy choices.{0,40}|here.s how you know|what do these dates mean\?"
    r"|\d+\.\d\d(?: [^\w\s])?|connexion|voir tous .{0,40}|autoriser tous .{0,40}|enregistrer les param.{0,20}|×|)", re.I)


def bo_do_dung_trang(s: str) -> str:
    """Bỏ thực đơn, nút bấm, thanh chia sẻ của trang web khỏi thân bài. Đo 27/12/2026: khoảng 100 trong 594 bản in từ HTML có «Download PDF», «Share»
    chen vào bài. Nút chỉ bị bỏ khi nhãn nằm trong `_NHAN_NUT` và không ở trong đề mục; thực đơn dài quá 300 từ thì giữ, vì có thể là chữ của bài."""
    ra, i = [], 0
    for m in _DO_TRANG.finditer(s):
        ten, lop = m[1].lower(), _LOP_DO_TRANG.search(m[2]) is not None
        if m.start() < i or not (lop or ten in ("nav", "select", "button")):
            continue
        sau, cuoi = 0, -1
        for t in re.compile(rf"<(/?){ten}\b[^>]*>", re.I).finditer(s, m.start()):
            sau += -1 if t[1] else 1
            if sau == 0:
                cuoi = t.end()
                break
        chu = _html.unescape(re.sub(r"<[^>]+>", " ", s[m.start():cuoi])).split() if cuoi > 0 else []
        if cuoi < 0 or len(chu) > (_TU_TOI_DA_KHOI if lop else _TU_TOI_DA_DO_TRANG):
            continue
        if ten == "button" and not lop and (not _NHAN_NUT.fullmatch(" ".join(chu))
                                            or re.search(r"<h[1-6]\b[^>]*>\s*(?:<[^>]+>\s*)*\Z", s[max(0, m.start() - 300):m.start()], re.I)):
            continue
        ra.append(s[i:m.start()])
        i = cuoi
    return "".join(ra) + s[i:]


# Nhãn của liên kết và nhãn dành cho máy đọc màn hình: chữ của giao diện, không phải của bài.
_NHAN_TRANG = re.compile(
    r"(?:download:? )?download(?: (?:(?:high-res|full-size) image|slide|all slides|source data|powerpoint|pdf|(?:[\w-]+ ){1,3}(?:document|file|spreadsheet)))?(?: \([\d.,]+ ?[kmg]b\))?"
    r"|\(?,? ?opens? in (?:a )?(?:new (?:tab|window)|separate window|table viewer|figure viewer)\)?|view (?:pdf|article|large|in scopus|in article|\d+ citations)|back to top"
    r"|go to (?:figure|table) in article|navigate to (?:figure|table) in review|get rights and content|(?:e?pmc )?copyright notice|empty cell|openurl placeholder text"
    r"|author links open overlay panel|learn more\.?|loading\.*|external link|digital object identifier \(doi\)|close figure [\d.]+|google preview|quiz ref id|cited here"
    r"|what.s this\?|↵|skip to (?:main )?content|view author publications", re.I)
# Nhãn tra cứu trong danh mục tham khảo; chỉ bỏ khi liên kết trỏ ra trang tra cứu, vì «PubMed» trong phần phương pháp là chữ của bài.
_NHAN_TRA_CUU = re.compile(r"\[?(?:google scholar|pubmed|medline|crossref|doi|(?:europe )?pmc free article|pmc|worldcat|scopus(?: \(\d+\))?|search ads|full text(?: pdf)?|abstract|article|cas"
                           r"|web of science|isi)\]?", re.I)
_TRANG_TRA_CUU = re.compile(r"scholar\.google|pubmed[^\"' ]*?/\??\D{0,40}\d{5,}|nlm\.nih\.gov/pmc/articles|doi\.org/10\.|scopus\.com|worldcat\.org|europepmc\.org|adsabs|webof(?:knowledge|science)|linkout"
                            r"|crossref|external-ref|getaccess|ncbi\.nlm\.nih\.gov/entrez", re.I)
_LIEN_KET = re.compile(r"<a\b([^>]*)>((?:(?!<a\b|</a\s*>).)*)</a\s*>", re.I | re.S)
_NHAN_AN = re.compile(r"<(span|strong|div|p)\b[^>]*\bclass=[\"'][^\"']*(?<![\w-])(?:show-for-sr|sr-only|screen-?reader(?:-only|-?text)?|visually-?hidden|off-?screen)(?![\w-])[^>]*>"
                      r"([^<]*)</\1\s*>", re.I)
_BO, _THE_K = "\ue002", r"(?:\s|&nbsp;|\xa0|</?[a-z][^>]*>)"


def bo_nhan_trang(s: str) -> str:
    """Bỏ chữ của giao diện web nằm trong liên kết và trong nhãn ẩn. Đo 27/12/2026 trên 594 bài nguồn HTML: «Download full-size image» ở 160 bài, «Empty Cell» trong ô
    trống của bảng ở 62 bài, dãy «PubMed · Google Scholar · Crossref» sau từng tài liệu tham khảo ở khoảng 370 bài. JAMA để chữ của bảng dạng ảnh trong nhãn ẩn, nên
    nhãn ẩn chỉ bị bỏ khi đúng là nhãn giao diện."""
    def chu(x: str) -> str:
        return " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", x)).replace(_BO, " ").split())
    s = _NHAN_AN.sub(lambda m: _BO if _NHAN_TRANG.fullmatch(chu(m[2])) else m[0], s)
    s = _LIEN_KET.sub(lambda m: _BO if _NHAN_TRANG.fullmatch(chu(m[2])) or _NHAN_TRA_CUU.fullmatch(chu(m[2])) and _TRANG_TRA_CUU.search(m[1]) else m[0], s)
    s = re.sub(rf"\[((?:{_THE_K})*{_BO}(?:{_THE_K}|{_BO})*)\]", r"\1", s)                                  # «[PubMed]» bỏ rồi còn «[]»
    s = re.sub(rf"({_BO}(?:{_THE_K}|{_BO})*)[|·,;/](?=(?:{_THE_K})*{_BO})", r"\1", s).replace(_BO, "")       # dấu ngăn giữa hai liên kết đã bỏ
    return re.sub(r"<li\b[^>]*>(?:\s|&nbsp;|\xa0|</?(?!li\b)[a-z][^>]*>)*</li\s*>", "", s, flags=re.I)        # mục danh sách không còn chữ: «1.» «2.» đứng trơ


def lam_sach_html(van_ban: str) -> str:
    """HTML lưu từ trang (Unpaywall/phiên Chrome) → THÂN HTML an toàn để in: gỡ mọi script/style/khung nhúng/ảnh/liên kết tài
    nguyên (không có lượt gọi mạng nào lúc in; PDF base64 nhúng trong `<script>` của bộ lưu Chrome cũng bị gỡ), gỡ vỏ
    html/head/body và chú thích dấu phiên; bỏ khai báo ẩn (display:none, visibility:hidden) trong thuộc tính style."""
    s = _CHU_THICH_PHIEN.sub("", van_ban)
    s = _DOCTYPE.sub("", s)
    s = _TAG_GO.sub("", s)
    s = _TAG_DON_GO.sub("", s)
    s = re.sub(r"<head\b[^>]*>.*?</head\s*>", "", s, flags=re.I | re.S)
    s = _TAG_HTML_MO.sub("", s)
    s = _TAG_HTML_DONG.sub("", s)
    s = re.sub(r"\s(on[a-z]+)\s*=\s*(\"[^\"]*\"|'[^']*')", "", s, flags=re.I)          # bỏ trình xử lý sự kiện
    s = re.sub(r"\s(src|srcset|data-src)\s*=\s*(\"[^\"]*\"|'[^']*')", "", s, flags=re.I)  # bỏ mọi nguồn tải còn sót
    # Hiện lại phần thân bài trang gốc ẩn bằng style ghi thẳng trên thẻ (chương thu gọn, tab chưa mở) — vùng lưu đã là thân bài.
    s = _THUOC_TINH_STYLE.sub(lambda m: m.group(1) + m.group(2)[0] + _AN_TRONG_STYLE.sub("", m.group(2)[1:-1]) + m.group(2)[-1], s)
    s = re.sub(r"<break\b[^>]*>(?:\s*</break\s*>)?", "<br>", s, flags=re.I)                  # JAMA: «Plus<break>NIV» từng in thành «PlusNIV»
    s = re.sub(r"\s+(?:&nbsp;|\xa0)\s*(?=<div\b)", " ", s)                                   # Oxford đệm ba khoảng trắng giữa họ và tên
    s = _sm().sua_so_mu_html(bo_nhan_trang(bo_do_dung_trang(s)))                              # trang in nhỏ số tham khảo bằng CSS; bản in không mang CSS đó
    return re.sub(r"</?button\b[^>]*>", "", re.sub(r"</button\s*>(?=[^\W_]|<button\b)", " ", s, flags=re.I), flags=re.I).strip()   # nút còn lại là chữ của bài


_NHOM_NGHIN = re.compile(r"(?<=\d)(?:[\u2005-\u200a\xa0]|&(?:nbsp|thinsp|#160|#8199|#820[01]|#x(?:a0|200[7-9]));)(?=\d{3}(?!\d))", re.I)


def bao_trang(than: str, pmid: str, nguon: Path, hom_nay: date | None = None) -> str:
    """Bọc thân HTML thành trang in có dải ghi nguồn ở đầu trang."""
    hom_nay = hom_nay or date.today()
    than = _NHOM_NGHIN.sub("\u202f", than)       # «100 220» có dấu cách mảnh từng gãy ở cuối dòng thành hai số 100 và 220 (PMID 41057234, 27/12/2026)
    loai = {"PMC": "XML JATS (PMC Open Access)", "UPW": "bản mang giấy phép mở (Unpaywall)",
            "CHR": "bản lưu trong phiên trình duyệt có uỷ quyền của bác sĩ — CÓ BẢN QUYỀN"}
    nhan = next((v for k, v in loai.items() if f"_{k}" in nguon.name), "kho toàn văn")
    dai = (f"<div class='banin'><b>BẢN IN TỪ KHO TOÀN VĂN EBM</b> · PMID {_e(pmid)} · nguồn: {_e(nguon.name)} ({_e(nhan)}) · "
           f"in ngày {hom_nay.strftime('%d/%m/%Y')} — không phải bản PDF của nhà xuất bản; hình không kèm; dùng nội bộ để đọc và "
           f"đối chiếu, không phân phối lại.</div>")
    return _sm().gan_phong_so_mu(
        f"<!doctype html><html><head><meta charset='utf-8'><title>PMID {_e(pmid)}</title><style>{CSS}</style></head>"
        f"<body>{dai}{than}<script>{CO_BANG}</script></body></html>")


# ───────────────────────── chọn bài ─────────────────────────

def chon_nguon(kho: Path, pmid: str) -> Path | None:
    """Tệp nguồn để in cho MỘT PMID, hoặc None khi: không có toàn văn thật · ĐÃ có PDF thật (EndNote gắn PDF đó) · đã có bản in.
    Ưu tiên: XML JATS của PMC > HTML Unpaywall > HTML phiên Chrome."""
    if (Path(kho) / f"PMID-{pmid}_{HAU_TO}.pdf").exists():
        return None
    that = dtv().tep_toan_van_that(Path(kho), str(pmid))
    if not that or any(q.suffix.lower() == ".pdf" for q in that):
        return None
    for mau in ("_PMC", "_UPW", "_CHR"):
        for q in that:
            if mau in q.name and q.suffix.lower() in (".xml", ".html"):
                return q
    return None


def pmid_trong_kho(kho: Path) -> list[str]:
    ra = set()
    for q in Path(kho).glob("PMID-*_*"):
        m = re.match(r"PMID-(\d{1,9})_", q.name)
        if m:
            ra.add(m.group(1))
    return sorted(ra, key=int)


def pmid_cua_dashboard(tep: Path) -> list[str]:
    """PMID của các mục trong khối DATA một dashboard (khoá `pmid:` của mục và mọi trường nguồn)."""
    s = Path(tep).read_text(encoding="utf-8", errors="replace")
    i = s.find("const DATA")
    j = s.find("HẾT KHỐI DATA", i) if i >= 0 else -1
    khoi = s[i:j if j > 0 else len(s)] if i >= 0 else ""
    return sorted(set(re.findall(r"pmid\s*:\s*['\"](\d{6,9})['\"]", khoi)), key=int)


def ung_vien(kho: Path, pmids: list[str] | None = None) -> list[tuple[str, Path]]:
    ds = pmids if pmids is not None else pmid_trong_kho(kho)
    ra = []
    for pm in ds:
        q = chon_nguon(kho, pm)
        if q is not None:
            ra.append((pm, q))
    return ra


# ───────────────────────── in ─────────────────────────

def html_in(pmid: str, nguon: Path) -> str:
    du_lieu = nguon.read_bytes()
    if nguon.suffix.lower() == ".xml":
        than = jats_sang_html(du_lieu)
    else:
        than = lam_sach_html(du_lieu.decode("utf-8", errors="replace"))
    if len(re.sub(r"<[^>]+>", " ", than).split()) < 300:
        raise ValueError("thân bài sau khi dựng quá ngắn (< 300 từ) — không in")
    return bao_trang(than, pmid, nguon)


def in_pdf(html: str, ra: Path, trinh_duyet: str) -> None:
    """In HTML ra PDF bằng Chrome headless; ghi NGUYÊN TỬ (tệp tạm → đổi tên). PDF hỏng/rỗng ⇒ RuntimeError, không để lại gì."""
    with tempfile.TemporaryDirectory() as tmp:
        nguon = Path(tmp) / "in.html"
        nguon.write_text(html, encoding="utf-8")
        tam = Path(tmp) / "ra.pdf"
        lenh = [trinh_duyet, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-background",
                "--disable-background-networking", "--disable-extensions", "--no-first-run",
                f"--user-data-dir={Path(tmp) / 'ho-so'}"]
        _euid = getattr(os, "geteuid", None)
        if _euid is not None and _euid() == 0:
            lenh.append("--no-sandbox")
        lenh += [f"--print-to-pdf={tam}", nguon.as_uri()]
        r = subprocess.run(lenh, capture_output=True, text=True, timeout=THOI_GIAN_IN, encoding="utf-8", errors="replace")
        if not tam.exists() or tam.stat().st_size < CO_TOI_THIEU or tam.read_bytes()[:5] != b"%PDF-":
            raise RuntimeError(f"Chrome không in được PDF hợp lệ: {(r.stderr or '').strip()[:160]}")
        ra_tam = ra.with_name(ra.name + ".dang-ghi")
        ra_tam.write_bytes(tam.read_bytes())
        os.replace(ra_tam, ra)


def tim_trinh_duyet() -> str | None:
    try:
        return _nap("_docx_pdf_tim", "docx_sang_pdf_giu_mau.py").tim_trinh_duyet()
    except Exception:  # noqa: BLE001
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--kho", type=Path, default=None, help="thư mục toan_van_oa (mặc định: kho của doc_toan_van_co_nguoi)")
    ap.add_argument("--file", nargs="*", type=Path, default=[], help="chỉ PMID của các dashboard này")
    ap.add_argument("--pmid", nargs="*", default=None, help="chỉ các PMID này")
    ap.add_argument("--gioi-han", type=int, default=0, help="in tối đa N bài mỗi lượt (0 = không giới hạn)")
    ap.add_argument("--ap-dung", action="store_true", help="in thật vào kho (mặc định chạy khô)")
    a = ap.parse_args(argv)
    if a.gioi_han < 0 or (a.pmid is not None and any(not re.fullmatch(r"\d{1,9}", p) for p in a.pmid)):
        print("✗ tham số sai: --gioi-han ≥ 0, --pmid chỉ gồm số")
        return MA_THAM_SO
    kho = a.kho or dtv().KHO
    if not Path(kho).is_dir():
        print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {kho}")
        return MA_KHONG_DO
    pmids: list[str] | None = None
    if a.file or a.pmid is not None:
        pmids = sorted({p for f in a.file for p in pmid_cua_dashboard(f)} | set(a.pmid or []), key=int)
    ds = ung_vien(Path(kho), pmids)
    if a.gioi_han:
        ds = ds[:a.gioi_han]
    loai = {}
    for _, q in ds:
        k = "PMC" if "_PMC" in q.name else ("UPW" if "_UPW" in q.name else "CHR")
        loai[k] = loai.get(k, 0) + 1
    print(f"In toàn văn kho → PDF cho EndNote: {len(ds)} bài cần in "
          f"({', '.join(f'{k} {v}' for k, v in sorted(loai.items())) or 'không có'})")
    if not a.ap_dung:
        for pm, q in ds[:15]:
            print(f"  · PMID {pm} ← {q.name}")
        print("(chạy khô — thêm --ap-dung để in)")
        return MA_OK
    if not ds:
        return MA_OK
    td = tim_trinh_duyet()
    if not td:
        print("⚪ KHÔNG ĐO ĐƯỢC — không thấy Chrome/Edge/Chromium để in PDF")
        return MA_KHONG_DO
    tot, hong = 0, []
    for pm, q in ds:
        try:
            in_pdf(html_in(pm, q), Path(kho) / f"PMID-{pm}_{HAU_TO}.pdf", td)
            tot += 1
        except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired) as e:
            hong.append(f"PMID {pm} ({q.name}): {str(e)[:120]}")
    print(f"✓ đã in {tot}/{len(ds)} bài vào kho dạng PMID-<n>_{HAU_TO}.pdf")
    for h in hong[:20]:
        print(f"  ⚠ {h}")
    if tot:
        print("Tiếp: python3 tools/nap_endnote_chu_de.py --gan-kho --ap-dung   (gắn vào bản ghi EndNote chưa có tệp)")
    print("Cần bác sĩ kiểm chứng.")
    return MA_LOI if hong else MA_OK


if __name__ == "__main__":
    raise SystemExit(main())
