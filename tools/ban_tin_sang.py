#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐỒNG BỘ «BẢN TIN Y HỌC SÁNG» VÀO HỆ EBM — ứng viên CHƯA THẨM ĐỊNH (20/12/2026, bác sĩ yêu cầu).

VÌ SAO CÓ
=========
Routine cloud `trig_01EvErsro3cD1m2xtEtV2aWv` chạy 05:01 giờ VN hằng ngày, ghi `data.json` vào artifact RIÊNG TƯ của bác sĩ
(claude-artifacts, slug `f3c89096-77c8-4e1b-986d-6b3c42af4ae7`). Khuôn: {at, headline, items:[{title, practice, url}]}, tối đa 6
tin, tiếng Việt, nguồn web CHƯA thẩm định. `practice` = tóm tắt ngắn cho thực hành lâm sàng. Khuôn CŨ {title, why, url} của
routine `trig_013ZXi7Jx19khHF6opYKuaDW` (đã tạm dừng 21/12/2026 vì chạy trùng giờ, ghi đè bản tin mới) vẫn được nhận để đọc bản
gốc cũ; có cả hai thì `practice` thắng. Mọi đầu ra giữ khoá `why` (schema `ban-tin-sang/1` không đổi) chứa ghi chú đó. Trước công cụ này, bản tin nằm ngoài hệ: không ai kiểm nguồn, không ai kiểm rút bài, tin có
thể đổi thực hành không vào hàng chờ cập nhật chứng cứ.

LẤY DỮ LIỆU
===========
Python KHÔNG gọi được MCP và URL artifact là riêng tư ⇒ chạy KHI BÁC SĨ YÊU CẦU («cập nhật tin tức y khoa»): phiên Claude
đọc `data.json` bằng `mcp__claude-artifacts__read_file`, ghi NGUYÊN VĂN vào `state/ban-tin-sang/vao.json`, rồi chạy công cụ này.
KHÔNG có tác vụ lịch trên Mac (bác sĩ 20/12/2026: «Tác vụ tin tức y khoa dùng cho Widget trên Iphone của tôi chứ không cần trên
Macbook này») — bản tin hằng ngày là việc của routine cloud + widget iPhone. Công cụ KHÔNG sửa routine cloud, KHÔNG ghi vào artifact.

LÀM GÌ (một lượt, mặc định CHẠY THỬ — `--ghi` mới ghi)
=====================================================
 1. Kiểm khuôn nghiêm (sai ⇒ mã 2, không ghi gì).
 2. Lưu bản gốc nguyên văn `EBM-Dashboards/surveillance/ban-tin-sang/goc/<ngày VN>_<sha8>.json`; cùng băm đã có ⇒ «đã đồng bộ».
 3. Mỗi tin ⇒ một dòng ỨNG VIÊN `ban-tin-sang/ung-vien.jsonl` (`trang_thai: CANDIDATE`, `chua_tham_dinh: true`, mã `BT-…` ổn định
    theo url + tiêu đề — hai tin chung một url vẫn là hai mã).
 4. KIỂM NGUỒN mỗi url: loại nguồn theo miền (cơ quan quản lý / CSDL y văn / tạp chí / báo chí / khác); miền cấm công cụ tự động
    (DynaMed/EBSCO, Scopus, Web of Science, UpToDate) KHÔNG BAO GIỜ tải. `--online`: GET một lần (UA chung, không giả trình duyệt),
    ghi mã HTTP, đọc thẻ meta `citation_doi`/`dc.identifier`/`citation_pmid` — chỉ nhận khi đúng MỘT định danh.
 5. KIỂM RÚT BÀI / ĐÍNH CHÍNH cho định danh tìm được: lấy tiêu đề Crossref theo DOI rồi đi CHÍNH bộ xác minh của làn dự phòng
    (`medical-ebm-automation/app/services/fallback_verification.py`: Crossref + cổng rút bài Crossref/Scite, fail-closed) và đọc
    `updated-by` của Crossref. Bất đối xứng: tín hiệu rút/thu hồi từ BẤT KỲ đâu là nhận; không tra được ⇒ «chưa kết luận» /
    «chưa kiểm rút bài» — công cụ KHÔNG BAO GIỜ ghi «chưa bị rút».
 6. CỜ SÀNG «có thể đổi thực hành» (tất định, chỉ là cờ): nguồn cơ quan quản lý, hoặc từ khoá phê duyệt/hướng dẫn/khuyến cáo/
    quyết định/thu hồi/cảnh báo/chống chỉ định. Tin có cờ, KHÔNG dẫn tới nguồn đã rút ⇒ HÀNG CHỜ CẬP NHẬT CHỨNG CỨ:
      • có DOI/PMID ĐÃ xác minh ⇒ `EBM-Dashboards/surveillance/ung-vien-ngoai-quet.jsonl` (cùng khoá với làn tài khoản; gói duyệt
        tuần đọc ở bước 1c, kiểm rút bài lại ở bước 4) — giữ bất biến «chỉ bản ghi xác minh được mới vào hàng này»;
      • chưa có định danh xác minh được ⇒ `ban-tin-sang/hang-cho-doi-thuc-hanh.jsonl` (`trang_thai: CAN_TIM_NGUON_GOC`) — gói duyệt
        tuần đọc ở bước 1c: tìm văn bản gốc (nhãn FDA/EMA, quyết định Bộ Y tế, bài báo) bằng công cụ rồi mới thành ứng viên.
 7. GỢI Ý LIÊN KẾT (máy, theo từ khoá — không phải kết luận): chủ đề watchlist (≤3) và mục khoảng trống còn mở của
    `state/vong-khoang-trong.json` (≤5), kèm dấu ảnh chụp (ngày đo + băm sổ vòng, băm watchlist).
 8. `--lam-moi-vault`: gọi `tools/xuat_obsidian.py --phong-nen` để Bản đồ / Vòng / Khoảng trống / Vấn đề / Việc đang chờ sinh lại
    từ CÙNG một ảnh chụp, CÙNG một lượt (luật I0). Tin chưa thẩm định KHÔNG vào trang đã qua cổng (vault chỉ dựng từ dashboard đã
    qua cổng) — liên kết tin ↔ vấn đề/khoảng trống nằm ở hàng chờ và báo cáo lượt.

RANH GIỚI: không sửa sổ/HTML/dashboard/EBM_MASTER, không đổi `decision`/`gradeLevel`, không bật cờ lâm sàng, không dữ liệu người
bệnh (khuôn chỉ có title/practice|why/url của tin công khai). Mọi đầu ra: «Cần bác sĩ kiểm chứng».

    python3 tools/ban_tin_sang.py --tep state/ban-tin-sang/vao.json                       # chạy thử, ngoại tuyến
    python3 tools/ban_tin_sang.py --tep state/ban-tin-sang/vao.json --online --ghi --lam-moi-vault
    (Windows: py -3 thay cho python3)

Mã thoát: 0 xong · 1 xong nhưng có mục cần bác sĩ chú ý (tin dẫn tới nguồn đã rút/có thông báo biên tập, bản tin không mới,
mọi url tải lỗi khi --online) · 2 đầu vào không đọc được/sai khuôn — không ghi gì · 3 engine xác minh vắng khi --online (không ghi).
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable
from urllib.parse import parse_qsl, unquote, urlencode, urlparse, urlunparse

REPO = Path(__file__).resolve().parent.parent
GIO_VN = timezone(timedelta(hours=7))
TOI_DA_TIN = 6
ROUTINE = "trig_01EvErsro3cD1m2xtEtV2aWv"        # routine cũ trig_013ZXi7Jx19khHF6opYKuaDW tạm dừng 21/12/2026
SLUG_ARTIFACT = "f3c89096-77c8-4e1b-986d-6b3c42af4ae7"
UA = "EBM-ban-tin-sang/1.0 (cong cu giam sat chung cu noi bo)"
TOI_DA_BYTE_TRANG = 2_000_000
GIO_TOI_DA_BAN_TIN = 30          # bản tin cũ hơn 30 giờ ⇒ routine cloud có thể chưa chạy hôm nay
TOI_DA_BYTE_VAO = 200_000

# ── loại nguồn theo miền ─────────────────────────────────────────────────────────────────────────────────────────────────
MIEN_CAM = ("dynamed.com", "ebsco.com", "ebscohost.com", "scopus.com", "webofscience.com", "clarivate.com", "uptodate.com")
LOAI_MIEN: dict[str, tuple[str, ...]] = {
    "co_quan_quan_ly": ("fda.gov", "ema.europa.eu", "who.int", "moh.gov.vn", "kcb.vn", "dav.gov.vn", "cdc.gov", "nih.gov",
                        "nice.org.uk", "mhra.gov.uk", "tga.gov.au", "pmda.go.jp", "hsa.gov.sg", "ecdc.europa.eu",
                        "chinhphu.vn", "vbpl.vn", "thuvienphapluat.vn"),
    "csdl_y_van": ("pubmed.ncbi.nlm.nih.gov", "ncbi.nlm.nih.gov", "doi.org", "europepmc.org", "clinicaltrials.gov",
                   "cochranelibrary.com", "medrxiv.org", "biorxiv.org"),
    "tap_chi": ("nejm.org", "thelancet.com", "jamanetwork.com", "bmj.com", "nature.com", "sciencedirect.com", "wiley.com",
                "ahajournals.org", "diabetesjournals.org", "acpjournals.org", "oup.com", "springer.com", "cell.com",
                "sciencemag.org", "science.org", "atsjournals.org", "gastrojournal.org", "kidney-international.org"),
    "bao_chi": ("ajmc.com", "medscape.com", "statnews.com", "nhandan.vn", "vnexpress.net", "tuoitre.vn", "thanhnien.vn",
                "suckhoedoisong.vn", "reuters.com", "fiercepharma.com", "fiercebiotech.com", "healio.com", "medpagetoday.com",
                "vietnamnet.vn", "dantri.com.vn", "baochinhphu.vn", "vtv.vn", "cnn.com", "bbc.com", "nytimes.com"),
}
TEN_LOAI = {"co_quan_quan_ly": "cơ quan quản lý", "csdl_y_van": "CSDL y văn", "tap_chi": "tạp chí", "bao_chi": "báo chí",
            "khac": "khác"}

# ── cờ sàng «có thể đổi thực hành» (so trên văn bản KHÔNG DẤU, chữ thường) ─────────────────────────────────────────────
_TU_DOI_THUC_HANH = re.compile(
    r"\b(phe duyet|duyet|approv\w*|chap thuan|cap phep|huong dan|guideline\w*|khuyen cao|ban hanh|quyet dinh|qd|chmp|prac|"
    r"thu hoi|recall\w*|canh bao|warning\w*|boxed|chong chi dinh|contraindicat\w*|rut khoi thi truong|dinh chi)\b")

# ── trạng thái rút bài (KHÔNG có trạng thái «chưa bị rút») ───────────────────────────────────────────────────────────────
RB_DA_RUT = "da_rut"
RB_THONG_BAO = "co_thong_bao_bien_tap"
RB_KHONG_PHAT_HIEN = "khong_phat_hien_qua_cong_crossref_scite"
RB_CHUA_KET_LUAN = "chua_ket_luan"
RB_KHONG_DINH_DANH = "chua_kiem_khong_co_dinh_danh"
RB_NGOAI_TUYEN = "chua_kiem_ngoai_tuyen"
NHAN_RB = {
    RB_DA_RUT: "🔴 nguồn ĐÃ RÚT/THU HỒI — không vào hàng chờ cập nhật",
    RB_THONG_BAO: "🟠 có thông báo biên tập (expression of concern/đính chính) — đọc kỹ",
    RB_KHONG_PHAT_HIEN: "không phát hiện rút bài qua cổng Crossref/Scite lúc nhập (không phải bảo đảm; gói tuần kiểm lại)",
    RB_CHUA_KET_LUAN: "⚪ chưa kết luận được rút bài",
    RB_KHONG_DINH_DANH: "⚪ chưa kiểm rút bài — tin không dẫn tới DOI/PMID",
    RB_NGOAI_TUYEN: "⚪ chưa kiểm rút bài — chạy ngoại tuyến",
}

# ── gợi ý liên kết ───────────────────────────────────────────────────────────────────────────────────────────────────────
VIET_TAT = {"ĐTĐ": "đái tháo đường", "THA": "tăng huyết áp", "BTM": "bệnh thận mạn", "RLLP": "rối loạn lipid",
            "BYT": "Bộ Y tế", "QĐ": "quyết định", "HD": "hướng dẫn", "SXH": "sốt xuất huyết", "TCM": "tay chân miệng",
            "BPTNMT": "bệnh phổi tắc nghẽn mạn tính", "NMCT": "nhồi máu cơ tim", "XHTH": "xuất huyết tiêu hoá",
            "VGB": "viêm gan B", "VGC": "viêm gan C", "RN": "rung nhĩ", "ĐQ": "đột quỵ"}
_CAP_CHUNG = frozenset({
    "dieu tri", "chan doan", "nguoi lon", "ngoai tru", "theo doi", "cap nhat", "tong hop", "benh nhan", "nguy co", "hieu qua",
    "an toan", "lam sang", "nghien cuu", "thu nghiem", "khuyen cao", "huong dan", "phe duyet", "bo y", "y te", "thuoc moi",
    "so voi", "co the", "dang ky", "ket qua", "bang chung", "chung cu", "tre em", "phu nu", "nguoi benh", "tinh trang",
    "cho benh", "benh vien", "quyet dinh", "ban hanh", "chap thuan", "su dung", "can nhac", "lieu dung", "tac dung",
    "co quan", "quan ly", "nguoi cao", "cao tuoi", "dieu chinh", "phong ngua", "du phong", "mot so", "nhieu hon",
    "tro len", "cho nguoi", "nguoi tu", "khong kem", "duoc duyet", "ung ho", "giai doan", "nguy hiem", "moi nhat",
})
_TU_ANH_CHUNG = frozenset({
    "approval", "approved", "approves", "guideline", "guidelines", "vaccine", "vaccines", "patients", "patient", "clinical",
    "trials", "update", "updated", "recommendation", "recommendations", "meeting", "highlights", "therapy", "treatment",
    "disease", "diseases", "health", "report", "review", "reviews", "studies", "results", "adults", "children", "injection",
    "tablet", "tablets", "weekly", "management", "prevention", "screening", "diagnosis", "factors", "associated", "effect",
    "effects", "versus", "compared", "placebo", "efficacy", "safety", "randomized", "controlled", "systematic", "analysis",
    "meta-analysis", "cohort", "outcomes", "humans", "english", "filter", "practice", "consensus", "statement", "standards",
    "medicine", "medical", "general", "primary", "adult", "elderly", "outpatient", "dosing", "people", "positive", "opinion",
})
_TOKEN = re.compile(r"[^\W_]+(?:-[^\W_]+)*", re.UNICODE)


def _ep_utf8() -> None:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def bo_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def _mo_viet_tat(s: str) -> str:
    for k, v in VIET_TAT.items():
        s = re.sub(rf"(?<![^\W_]){re.escape(k)}(?![^\W_])", v, s)
    return s


def tach_tu(van_ban: str) -> list[tuple[str, bool]]:
    """Danh sách (từ không dấu, từ GỐC thuần ASCII?) sau khi mở viết tắt; «típ» ⇒ «type»."""
    ra = []
    for t in _TOKEN.findall(_mo_viet_tat(str(van_ban or ""))):
        k = bo_dau(t)
        ra.append(("type" if k == "tip" else k, t.isascii()))
    return ra


def dac_trung(van_ban: str) -> tuple[set[str], set[str]]:
    """(cặp từ không dấu có nghĩa, từ hiếm) — cặp chung chung bị bỏ; từ hiếm = từ gốc ASCII ≥6 ký tự ngoài danh sách chung,
    hoặc từ có cả chữ lẫn số ≥4 ký tự (pcsk9, glp-1…)."""
    tu = tach_tu(van_ban)
    # Cặp có từ chỉ là số (tuổi, ngày, liều: «từ 50», «50 tuổi») là nhiễu — trừ «type 2».
    cap = {f"{a[0]} {b[0]}" for a, b in zip(tu, tu[1:])
           if not ((a[0].isdigit() or b[0].isdigit()) and a[0] != "type")} - _CAP_CHUNG
    hiem = {k for k, ascii_goc in tu
            if (ascii_goc and len(k) >= 6 and k not in _TU_ANH_CHUNG and not k.isdigit())
            or (len(k) >= 4 and re.search(r"\d", k) and re.search(r"[a-z]", k))}
    return cap, hiem


def diem_khop(dt_tin: tuple[set[str], set[str]], dt_dich: tuple[set[str], set[str]]) -> tuple[int, list[str]]:
    cap = sorted(dt_tin[0] & dt_dich[0])
    hiem = sorted(dt_tin[1] & dt_dich[1])
    if len(cap) >= 2 or hiem:
        return 2 * len(hiem) + len(cap), hiem + cap
    return 0, []


# ── đầu vào ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def doc_iso(s: object) -> datetime | None:
    if not isinstance(s, str) or not s.strip():
        return None
    try:
        d = datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def kiem_khuon(d: object) -> list[str]:
    """Danh sách lỗi khuôn (rỗng = hợp lệ). Khuôn: {at, headline, items:[{title, practice|why, url}]}, 1–6 tin."""
    loi: list[str] = []
    if not isinstance(d, dict):
        return ["gốc JSON không phải object"]
    if doc_iso(d.get("at")) is None:
        loi.append("`at` thiếu hoặc không phải thời điểm ISO-8601")
    if not isinstance(d.get("headline"), str) or not d["headline"].strip():
        loi.append("`headline` thiếu hoặc rỗng")
    tin = d.get("items")
    if not isinstance(tin, list) or not tin:
        loi.append("`items` phải là danh sách có ít nhất một tin")
        return loi
    if len(tin) > TOI_DA_TIN:
        loi.append(f"`items` có {len(tin)} tin (> {TOI_DA_TIN})")
    for i, t in enumerate(tin, 1):
        if not isinstance(t, dict):
            loi.append(f"tin {i}: không phải object")
            continue
        if not isinstance(t.get("title"), str) or not t["title"].strip():
            loi.append(f"tin {i}: `title` thiếu/rỗng")
        co_ghi_chu = False
        for k in ("practice", "why"):
            if k in t:
                if isinstance(t[k], str):
                    co_ghi_chu = True
                else:
                    loi.append(f"tin {i}: `{k}` không phải chuỗi")
        if not co_ghi_chu:
            loi.append(f"tin {i}: `practice` (hoặc `why` của khuôn cũ) thiếu")
        u = t.get("url")
        p = urlparse(u) if isinstance(u, str) else None
        if p is None or p.scheme not in ("http", "https") or not p.netloc:
            loi.append(f"tin {i}: `url` không phải http(s) hợp lệ")
    return loi


def ghi_chu(tin: dict) -> str:
    """Ghi chú thực hành của một tin: `practice` (khuôn hiện hành) nếu có chữ, không thì `why` (khuôn cũ)."""
    for k in ("practice", "why"):
        v = tin.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


def chuan_hoa_url(u: str) -> str:
    p = urlparse(u.strip())
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not k.lower().startswith(("utm_", "fbclid", "gclid"))]
    return urlunparse((p.scheme.lower(), p.netloc.lower(), p.path or "/", "", urlencode(q), ""))


def ma_tin(url: str, tieu_de: str) -> str:
    """Mã ổn định theo url chuẩn hoá + tiêu đề không dấu (hai tin chung một url — vd trang tổng hợp CHMP — vẫn hai mã)."""
    khoa = chuan_hoa_url(url) + "\n" + " ".join(bo_dau(tieu_de).split())
    return "BT-" + hashlib.sha256(khoa.encode("utf-8")).hexdigest()[:10]


def mien(url: str) -> str:
    h = (urlparse(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def _thuoc(h: str, ds: tuple[str, ...]) -> bool:
    return any(h == m or h.endswith("." + m) for m in ds)


def loai_nguon(h: str) -> str:
    # Cụ thể trước: pubmed.ncbi.nlm.nih.gov là CSDL y văn dù nih.gov là cơ quan.
    for loai in ("csdl_y_van", "co_quan_quan_ly", "tap_chi", "bao_chi"):
        if _thuoc(h, LOAI_MIEN[loai]):
            return loai
    return "khac"


_DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\"'<>?#&]+)", re.IGNORECASE)


def _sach_doi(x: str) -> str:
    return x.strip().rstrip(".,;)]}").lower()


def dinh_danh_tu_url(url: str) -> dict:
    """DOI/PMID đọc thẳng từ url (ngoại tuyến)."""
    p = urlparse(url)
    duong = unquote(p.path)
    h = mien(url)
    m = re.match(r"^/(?:pubmed/)?(\d{5,9})/?$", duong)
    if h in ("pubmed.ncbi.nlm.nih.gov", "ncbi.nlm.nih.gov") and m:
        return {"pmid": m.group(1)}
    md = _DOI_RE.search(duong) or _DOI_RE.search(unquote(p.query))
    return {"doi": _sach_doi(md.group(1))} if md else {}


_META_RE = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
_THUOC_TINH = re.compile(r"""(\w[\w.:-]*)\s*=\s*("([^"]*)"|'([^']*)'|([^\s>]+))""")


def dinh_danh_tu_trang(van_ban_html: str) -> dict:
    """Thẻ meta học thuật: citation_doi / dc.identifier (doi) / citation_pmid. Chỉ nhận khi ĐÚNG MỘT giá trị mỗi loại."""
    doi, pmid = set(), set()
    for the in _META_RE.findall(van_ban_html or ""):
        tt = {k.lower(): html.unescape(next(v for v in (a, b, c) if v is not None)) for k, _x, a, b, c in _THUOC_TINH.findall(the)}
        ten = (tt.get("name") or tt.get("property") or "").lower()
        nd = (tt.get("content") or "").strip()
        if not nd:
            continue
        if ten in ("citation_doi", "dc.identifier", "prism.doi", "bepress_citation_doi"):
            md = _DOI_RE.search(nd)
            if md:
                doi.add(_sach_doi(md.group(1)))
        elif ten == "citation_pmid" and re.fullmatch(r"\d{5,9}", nd):
            pmid.add(nd)
    ra = {}
    if len(doi) == 1:
        ra["doi"] = doi.pop()
    if len(pmid) == 1:
        ra["pmid"] = pmid.pop()
    return ra


def tai_trang(url: str, timeout: float = 20.0) -> dict:
    """GET một lần (UA chung, không giả trình duyệt). Trả {ma_http, html, loi}."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 — url đã kiểm http(s) ở kiem_khuon
            loai = (r.headers.get("Content-Type") or "").lower()
            than = r.read(TOI_DA_BYTE_TRANG)
            ma = getattr(r, "status", 200)
        vb = than.decode("utf-8", errors="replace") if ("html" in loai or not loai) else ""
        return {"ma_http": ma, "html": vb, "loi": ""}
    except urllib.error.HTTPError as e:
        return {"ma_http": e.code, "html": "", "loi": f"HTTP {e.code}"}
    except Exception as e:  # noqa: BLE001 — lỗi mạng chỉ được GHI, không bao giờ thành kết luận
        return {"ma_http": None, "html": "", "loi": f"{type(e).__name__}"}


# ── kiểm rút bài bằng engine ──────────────────────────────────────────────────────────────────────────────────────────────
def _goc_engine(goc: Path | None = None) -> Path:
    """Engine lồng trong repo (cây OneDrive), anh em (phiên Cloud), hoặc trong cây dữ liệu (worktree ngoài OneDrive)."""
    for b in (REPO, REPO.parent, *([goc] if goc else [])):
        if (b / "medical-ebm-automation" / "app" / "services" / "fallback_verification.py").exists():
            return b / "medical-ebm-automation"
    return REPO / "medical-ebm-automation"


def _phan_loai_updated_by(msg: dict) -> list[dict]:
    ra = []
    for u in msg.get("updated-by") or []:
        if isinstance(u, dict):
            ra.append({"loai": str(u.get("type") or ""), "doi": str(u.get("DOI") or "").lower(), "nhan": str(u.get("label") or "")})
    return ra


def _co_rut(dinh_chinh: list[dict]) -> bool:
    return any(re.search(r"retract|withdraw|removal", (d.get("loai", "") + " " + d.get("nhan", "")).lower()) for d in dinh_chinh)


def tao_bo_kiem_engine(goc: Path | None = None) -> Callable[[dict], dict]:
    """Bộ kiểm THẬT: tiêu đề Crossref theo DOI → bộ xác minh làn dự phòng (Crossref + cổng rút bài Crossref/Scite) + updated-by.
    Ném FileNotFoundError khi engine vắng (người gọi trả mã 3, không ghi gì)."""
    mea = _goc_engine(goc)
    if not (mea / "app" / "services" / "fallback_verification.py").exists():
        raise FileNotFoundError("không thấy medical-ebm-automation/app/services/fallback_verification.py")
    if str(mea) not in sys.path:
        sys.path.insert(0, str(mea))
    from app.services.fallback_verification import CrossrefXacMinh, tao_bo_xac_minh  # noqa: PLC0415
    from app.sources.base import RawRecord  # noqa: PLC0415
    cr = CrossrefXacMinh()
    fn = tao_bo_xac_minh(crossref_client=cr)

    def kiem(dd: dict) -> dict:
        doi, pmid = dd.get("doi") or "", dd.get("pmid") or ""
        tieu_de, dinh_chinh = str(dd.get("tieu_de_goi_y") or ""), []
        if doi:
            try:
                msg = cr.lay_theo_doi(doi)
            except Exception as exc:  # noqa: BLE001
                return {"trang_thai": RB_CHUA_KET_LUAN, "ly_do": f"lỗi tra Crossref theo DOI: {type(exc).__name__}"}
            if msg is None:
                return {"trang_thai": RB_CHUA_KET_LUAN, "ly_do": "Crossref không có bản ghi cho DOI này"}
            dinh_chinh = _phan_loai_updated_by(msg)
            ds = [t for t in (msg.get("title") or []) if isinstance(t, str) and t.strip()]
            tieu_de = re.sub(r"^\s*(retracted|withdrawn)(\s+article)?\s*[:\-–]\s*", "", ds[0], flags=re.IGNORECASE) if ds else ""
            if _co_rut(dinh_chinh):
                return {"trang_thai": RB_DA_RUT, "ly_do": "Crossref updated-by mang thông báo rút/thu hồi",
                        "dinh_chinh": dinh_chinh, "tieu_de_dang_ky": tieu_de}
            if not tieu_de:
                return {"trang_thai": RB_CHUA_KET_LUAN, "ly_do": "bản ghi Crossref không có tiêu đề", "dinh_chinh": dinh_chinh}
        kq = fn(RawRecord(source="ban_tin_sang", title=tieu_de or "(tin không có tiêu đề bài)", doi=doi or None, pmid=pmid or None))
        ra = {"ly_do": kq.ly_do, "dinh_chinh": dinh_chinh, "ket_qua_engine": kq.ket_qua}
        if kq.ket_qua == "bi_rut_bai":
            return {**ra, "trang_thai": RB_DA_RUT}
        if kq.ket_qua != "xac_minh_duoc" or kq.ban_ghi is None:
            return {**ra, "trang_thai": RB_CHUA_KET_LUAN}
        g = kq.ban_ghi
        co = list((g.raw or {}).get("co") or [])
        tt = (RB_CHUA_KET_LUAN if "chua_kiem_rut_bai" in co
              else RB_THONG_BAO if ("co_thong_bao_bien_tap" in co or dinh_chinh) else RB_KHONG_PHAT_HIEN)
        return {**ra, "trang_thai": tt, "co": co, "xac_minh_duoc": True, "doi": (g.doi or doi or "").lower(),
                "pmid": g.pmid or pmid, "tieu_de_dang_ky": g.title or tieu_de, "tap_chi": g.journal_or_organization or "",
                "study_type": g.study_type or ""}
    return kiem


# ── dữ liệu & ảnh chụp ──────────────────────────────────────────────────────────────────────────────────────────────────
def goc_du_lieu(chi_dinh: str | None) -> Path:
    """Thư mục chứa EBM-Dashboards/: chỉ định → repo này → cây chính (`git config ebm.cayChinh`)."""
    if chi_dinh:
        return Path(chi_dinh).expanduser()
    if (REPO / "EBM-Dashboards").is_dir():
        return REPO
    try:
        r = subprocess.run(["git", "-C", str(REPO), "config", "--get", "ebm.cayChinh"], capture_output=True, text=True,
                           timeout=10, check=False)
        p = Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None
        if p and (p / "EBM-Dashboards").is_dir():
            return p
    except (OSError, subprocess.SubprocessError):
        pass
    return REPO


def duong_dan(goc: Path) -> dict[str, Path]:
    bt = goc / "EBM-Dashboards" / "surveillance" / "ban-tin-sang"
    return {"bt": bt, "goc": bt / "goc", "ung_vien": bt / "ung-vien.jsonl", "bao_cao": bt / "bao-cao",
            "doi_thuc_hanh": bt / "hang-cho-doi-thuc-hanh.jsonl",
            "ngoai_quet": goc / "EBM-Dashboards" / "surveillance" / "ung-vien-ngoai-quet.jsonl",
            "watchlist": goc / "EBM-Dashboards" / "watchlist.json", "vong": goc / "state" / "vong-khoang-trong.json"}


def _sha8_tep(p: Path) -> str:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()[:8]
    except OSError:
        return ""


def nap_dich_lien_ket(dd: dict[str, Path]) -> dict:
    """Chủ đề watchlist + mục khoảng trống CÒN MỞ của sổ vòng (chỉ đọc) — kèm dấu ảnh chụp."""
    chu_de, khoang, anh = [], [], {}
    try:
        w = json.loads(dd["watchlist"].read_text(encoding="utf-8"))
        for t in w.get("topics") or []:
            if isinstance(t, dict) and t.get("topic") and t.get("active", True):
                q = " ".join(str(x.get("query") or "") for x in (t.get("queries") or []) if isinstance(x, dict))
                cap, _ = dac_trung(t["topic"])
                _, hiem = dac_trung(f"{t['topic']} {t.get('query') or ''} {q}")
                chu_de.append({"topic": t["topic"], "dt": (cap, hiem)})
        anh["watchlist_sha8"] = _sha8_tep(dd["watchlist"])
    except (OSError, ValueError):
        anh["watchlist"] = "không đọc được"
    try:
        v = json.loads(dd["vong"].read_text(encoding="utf-8"))
        for k, m in (v.get("muc") or {}).items():
            if isinstance(m, dict) and m.get("con_trong"):
                pico = " ".join(str(x[1]) for x in (m.get("pico") or []) if isinstance(x, (list, tuple)) and len(x) > 1)
                khoang.append({"khoa": k, "tieu_de": str(m.get("tieu_de") or ""), "slug": str(m.get("slug_hien_hanh") or ""),
                               "dt": dac_trung(f"{m.get('tieu_de') or ''} {pico}")})
        anh["vong_khoang_trong"] = {"do_ngay": v.get("do_ngay"), "sha8": _sha8_tep(dd["vong"]), "con_mo": len(khoang)}
    except (OSError, ValueError):
        anh["vong_khoang_trong"] = "không đọc được"
    return {"chu_de": chu_de, "khoang": khoang, "anh_chup": anh}


def goi_y_lien_ket(tin: dict, dich: dict) -> dict:
    dt = dac_trung(f"{tin['title']} {ghi_chu(tin)}")
    cd = sorted(((s, h, c["topic"]) for c in dich["chu_de"] for s, h in [diem_khop(dt, c["dt"])] if s), key=lambda x: (-x[0], x[2]))
    kt = sorted(((s, h, k) for k in dich["khoang"] for s, h in [diem_khop(dt, k["dt"])] if s), key=lambda x: (-x[0], x[2]["khoa"]))
    return {"chu_de_watchlist": [{"topic": t, "diem": s, "khop": h} for s, h, t in cd[:3]],
            "khoang_trong": [{"khoa": k["khoa"], "tieu_de": k["tieu_de"][:160], "slug": k["slug"], "diem": s, "khop": h}
                             for s, h, k in kt[:5]],
            "ghi_chu": "gợi ý máy theo từ khoá — không phải kết luận"}


def co_doi_thuc_hanh(tin: dict, loai: str) -> list[str]:
    ly_do = []
    if loai == "co_quan_quan_ly":
        ly_do.append("nguồn cơ quan quản lý")
    tu = sorted(set(_TU_DOI_THUC_HANH.findall(bo_dau(f"{tin['title']} {ghi_chu(tin)}"))))
    if tu:
        ly_do.append("từ khoá: " + ", ".join(tu))
    return ly_do


def _doc_jsonl_ma(p: Path, khoa: str = "ma_tin") -> set[str]:
    ra: set[str] = set()
    if p.exists():
        for x in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                d = json.loads(x)
            except ValueError:
                continue
            if isinstance(d, dict) and d.get(khoa):
                ra.add(str(d[khoa]))
    return ra


def _doc_ngoai_quet(p: Path) -> tuple[set[str], set[str], set[str]]:
    doi, pmid, ma = set(), set(), set()
    if p.exists():
        for x in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                d = json.loads(x)
            except ValueError:
                continue
            if isinstance(d, dict):
                if d.get("doi"):
                    doi.add(str(d["doi"]).lower())
                if d.get("pmid"):
                    pmid.add(str(d["pmid"]))
                if d.get("ma_tin"):
                    ma.add(str(d["ma_tin"]))
    return doi, pmid, ma


# ── lõi ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def xu_ly(du_lieu: dict, tho: bytes, dd: dict[str, Path], *, online: bool, tai: Callable[[str], dict] | None,
          kiem: Callable[[dict], dict] | None, bay_gio: datetime) -> dict:
    """Hàm lõi (không ghi gì). Trả báo cáo lượt."""
    at = doc_iso(du_lieu["at"])
    ngay_vn = at.astimezone(GIO_VN).date()
    sha = hashlib.sha256(tho).hexdigest()
    tep_goc = dd["goc"] / f"{ngay_vn.isoformat()}_{sha[:8]}.json"
    da_co_ma = _doc_jsonl_ma(dd["ung_vien"])
    nq_doi, nq_pmid, nq_ma = _doc_ngoai_quet(dd["ngoai_quet"])
    dtt_ma = _doc_jsonl_ma(dd["doi_thuc_hanh"])
    dich = nap_dich_lien_ket(dd)
    tuoi_gio = (bay_gio - at).total_seconds() / 3600
    bc = {"schema": "ban-tin-sang/1", "routine": ROUTINE, "artifact": SLUG_ARTIFACT, "at": du_lieu["at"],
          "ngay_ban_tin": ngay_vn.isoformat(), "headline": du_lieu["headline"], "sha256": sha, "tep_goc": tep_goc.name,
          "da_dong_bo_truoc": tep_goc.exists(), "tuoi_gio": round(tuoi_gio, 1), "ban_tin_khong_moi": tuoi_gio > GIO_TOI_DA_BAN_TIN,
          "online": online, "anh_chup_lien_ket": dich["anh_chup"], "tin": [], "ghi_ung_vien": [], "ghi_ngoai_quet": [],
          "ghi_doi_thuc_hanh": [], "can_chu_y": [], "luu_y": "Nguồn web CHƯA thẩm định. Cần bác sĩ kiểm chứng."}
    for t in du_lieu["items"]:
        url = t["url"].strip()
        h = mien(url)
        loai = loai_nguon(h)
        cam = _thuoc(h, MIEN_CAM)
        nguon = {"url": url, "mien": h, "loai_nguon": loai, "https": url.lower().startswith("https://"), "mien_cam": cam,
                 "ma_http": None, "tai_duoc": None, "loi": "", "dinh_danh_tu": ""}
        dinh = dinh_danh_tu_url(url)
        if dinh:
            nguon["dinh_danh_tu"] = "url"
        if cam:
            nguon["loi"] = "miền cấm công cụ tự động (điều khoản) — không tải"
        elif online and tai is not None:
            r = tai(url)
            nguon.update(ma_http=r.get("ma_http"), tai_duoc=bool(r.get("ma_http") and 200 <= int(r["ma_http"]) < 300),
                         loi=r.get("loi", ""))
            if not dinh and r.get("html"):
                dinh = dinh_danh_tu_trang(r["html"])
                if dinh:
                    nguon["dinh_danh_tu"] = "meta_trang"
        if not dinh:
            rb = {"trang_thai": RB_KHONG_DINH_DANH, "ly_do": "tin không dẫn tới DOI/PMID"}
        elif not online or kiem is None:
            rb = {"trang_thai": RB_NGOAI_TUYEN, "ly_do": "chạy ngoại tuyến — chưa tra Crossref/Scite"}
        else:
            rb = kiem({**dinh, "tieu_de_goi_y": ""})
        ma = ma_tin(url, t["title"])
        co = co_doi_thuc_hanh(t, loai)
        lk = goi_y_lien_ket(t, dich)
        muc = {"ma_tin": ma, "title": t["title"].strip(), "why": ghi_chu(t), "nguon": nguon,
               "dinh_danh": dinh, "rut_bai": rb, "co_doi_thuc_hanh": co, "lien_ket": lk, "da_co": ma in da_co_ma}
        bc["tin"].append(muc)
        if rb["trang_thai"] in (RB_DA_RUT, RB_THONG_BAO):
            bc["can_chu_y"].append(f"{ma}: {NHAN_RB[rb['trang_thai']]}")
        if not muc["da_co"]:
            bc["ghi_ung_vien"].append(_dong_ung_vien(muc, bc, bay_gio))
        if co and rb["trang_thai"] != RB_DA_RUT:
            doi_xm = (rb.get("doi") or "").lower() if rb.get("xac_minh_duoc") else ""
            pmid_xm = str(rb.get("pmid") or "") if rb.get("xac_minh_duoc") else ""
            if doi_xm or pmid_xm:
                if ma not in nq_ma and not (doi_xm and doi_xm in nq_doi) and not (pmid_xm and pmid_xm in nq_pmid):
                    bc["ghi_ngoai_quet"].append(_dong_ngoai_quet(muc, bay_gio))
            elif ma not in dtt_ma:
                bc["ghi_doi_thuc_hanh"].append(_dong_doi_thuc_hanh(muc, bc, bay_gio))
    if bc["ban_tin_khong_moi"]:
        bc["can_chu_y"].append(f"bản tin cũ {bc['tuoi_gio']} giờ (> {GIO_TOI_DA_BAN_TIN}) — routine cloud có thể chưa chạy hôm nay")
    if online and bc["tin"] and all(m["nguon"]["tai_duoc"] is False for m in bc["tin"] if not m["nguon"]["mien_cam"]) \
            and any(not m["nguon"]["mien_cam"] for m in bc["tin"]):
        bc["can_chu_y"].append("mọi url tải lỗi — mạng/VPN? (không kết luận gì về nguồn)")
    return bc


def _ngay_ghi(bay_gio: datetime) -> str:
    return bay_gio.astimezone(GIO_VN).strftime("%d/%m/%Y")


def _dong_ung_vien(muc: dict, bc: dict, bay_gio: datetime) -> dict:
    return {"ma_tin": muc["ma_tin"], "ngay_ban_tin": bc["ngay_ban_tin"], "at": bc["at"], "sha256_ban_tin": bc["sha256"],
            "title": muc["title"], "why": muc["why"], "url": muc["nguon"]["url"], "loai_nguon": muc["nguon"]["loai_nguon"],
            "dinh_danh": muc["dinh_danh"], "rut_bai": muc["rut_bai"]["trang_thai"], "co_doi_thuc_hanh": muc["co_doi_thuc_hanh"],
            "lien_ket": muc["lien_ket"], "trang_thai": "CANDIDATE", "chua_tham_dinh": True,
            "nguon_phat_hien": f"Bản tin y học sáng (routine cloud {ROUTINE}) — nguồn web chưa thẩm định, nhập {_ngay_ghi(bay_gio)}",
            "ghi_luc": bay_gio.astimezone(GIO_VN).isoformat(timespec="seconds")}


def _dong_ngoai_quet(muc: dict, bay_gio: datetime) -> dict:
    """Cùng khoá với `tra_cuu_co_tai_khoan.dong_hang` + url/ma_tin — CHỈ cho tin dẫn tới DOI/PMID ĐÃ xác minh."""
    rb = muc["rut_bai"]
    cd = muc["lien_ket"]["chu_de_watchlist"]
    return {"pmid": str(rb.get("pmid") or ""), "doi": (rb.get("doi") or "").lower(), "title": rb.get("tieu_de_dang_ky") or "",
            "journal": rb.get("tap_chi") or "", "pubtype": rb.get("study_type") or "", "chu_de": cd[0]["topic"] if cd else "",
            "nguon_phat_hien": f"Bản tin y học sáng (routine cloud {ROUTINE}) — nguồn web chưa thẩm định, nhập "
                               f"{_ngay_ghi(bay_gio)} · tin «{muc['title'][:120]}»",
            "lien_quan": "; ".join(muc["co_doi_thuc_hanh"]), "trang_thai": "CANDIDATE",
            "ghi_luc": bay_gio.astimezone(GIO_VN).date().isoformat(),
            "xac_minh": {"ket_qua": "xac_minh_duoc", "ly_do": rb.get("ly_do", ""), "co": rb.get("co", [])},
            "rut_bai": "đã qua cổng rút bài Crossref/Scite lúc nhập — gói tuần kiểm lại chuỗi 3 tầng (bước 4)",
            "url": muc["nguon"]["url"], "ma_tin": muc["ma_tin"]}


def _dong_doi_thuc_hanh(muc: dict, bc: dict, bay_gio: datetime) -> dict:
    return {"ma_tin": muc["ma_tin"], "ngay_ban_tin": bc["ngay_ban_tin"], "title": muc["title"], "url": muc["nguon"]["url"],
            "loai_nguon": muc["nguon"]["loai_nguon"], "ly_do_co": muc["co_doi_thuc_hanh"], "rut_bai": muc["rut_bai"]["trang_thai"],
            "goi_y_chu_de": [c["topic"] for c in muc["lien_ket"]["chu_de_watchlist"]],
            "goi_y_khoang_trong": [k["khoa"] for k in muc["lien_ket"]["khoang_trong"]],
            "trang_thai": "CAN_TIM_NGUON_GOC", "chua_tham_dinh": True,
            "viec_tiep": "Tìm văn bản GỐC (nhãn FDA/EMA, quyết định Bộ Y tế, bài báo có PMID/DOI) bằng công cụ, xác minh + kiểm rút "
                         "bài, rồi mới thành ứng viên thẻ. Không tự áp dụng; Cổng A/B nguyên vẹn.",
            "ghi_luc": bay_gio.astimezone(GIO_VN).isoformat(timespec="seconds")}


def _ghi_nguyen_tu(p: Path, noi_dung: bytes) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tam = p.with_name(p.name + f".tmp{os.getpid()}")
    tam.write_bytes(noi_dung)
    os.replace(tam, p)


def _noi_jsonl(p: Path, dong: list[dict]) -> None:
    if not dong:
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        for d in dong:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")


def ghi(bc: dict, tho: bytes, dd: dict[str, Path], bay_gio: datetime) -> Path:
    if not (dd["goc"] / bc["tep_goc"]).exists():
        _ghi_nguyen_tu(dd["goc"] / bc["tep_goc"], tho)
    _noi_jsonl(dd["ung_vien"], bc["ghi_ung_vien"])
    _noi_jsonl(dd["ngoai_quet"], bc["ghi_ngoai_quet"])
    _noi_jsonl(dd["doi_thuc_hanh"], bc["ghi_doi_thuc_hanh"])
    tep = dd["bao_cao"] / f"{bay_gio.astimezone(GIO_VN):%Y%m%d-%H%M%S}_{bc['sha256'][:8]}.json"
    _ghi_nguyen_tu(tep, (json.dumps(bc, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    return tep


def lam_moi_vault(goc: Path, chay: Callable[[list[str]], int] | None = None) -> str:
    """Phóng `xuat_obsidian.py --phong-nen` — sinh lại Bản đồ/Vòng/Khoảng trống/Vấn đề/Việc đang chờ từ CÙNG một ảnh chụp."""
    lenh = [sys.executable, str(REPO / "tools" / "xuat_obsidian.py"), "--phong-nen", "--goc-du-lieu", str(goc)]
    try:
        ma = chay(lenh) if chay else subprocess.run(lenh, cwd=str(REPO), timeout=120, check=False,
                                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    except (OSError, subprocess.SubprocessError) as e:
        return f"không phóng được xuat_obsidian --phong-nen ({type(e).__name__})"
    return f"đã gọi xuat_obsidian --phong-nen (mã {ma}) — vault tự làm mới ở nền nếu bản sao đã cũ"


def in_bao_cao(bc: dict, ghi_that: bool, tep_bc: Path | None) -> None:
    print(f"BẢN TIN Y HỌC SÁNG {bc['ngay_ban_tin']} — «{bc['headline']}» · {len(bc['tin'])} tin · băm {bc['sha256'][:8]}"
          + (" · ĐÃ ĐỒNG BỘ TRƯỚC ĐÓ" if bc["da_dong_bo_truoc"] else ""))
    print("  Nguồn web CHƯA thẩm định — mọi mục là ỨNG VIÊN. Cần bác sĩ kiểm chứng.")
    for m in bc["tin"]:
        n = m["nguon"]
        http = "miền cấm" if n["mien_cam"] else (f"HTTP {n['ma_http']}" if n["ma_http"] else (n["loi"] or "chưa tải"))
        dinh = ", ".join(f"{k.upper()} {v}" for k, v in m["dinh_danh"].items()) or "không DOI/PMID"
        print(f"  • {m['ma_tin']} [{TEN_LOAI[n['loai_nguon']]} · {n['mien']} · {http}] {m['title'][:90]}")
        print(f"      {dinh} · rút bài: {NHAN_RB[m['rut_bai']['trang_thai']]}")
        if m["co_doi_thuc_hanh"]:
            print(f"      ⚑ có thể đổi thực hành ({'; '.join(m['co_doi_thuc_hanh'])})")
        lk = m["lien_ket"]
        if lk["chu_de_watchlist"] or lk["khoang_trong"]:
            print("      ↔ chủ đề: " + (", ".join(c["topic"] for c in lk["chu_de_watchlist"]) or "—")
                  + f" · khoảng trống mở khớp: {len(lk['khoang_trong'])}")
    print(f"  Ghi: ứng viên mới {len(bc['ghi_ung_vien'])} · hàng ngoài quét (DOI/PMID đã xác minh) {len(bc['ghi_ngoai_quet'])}"
          f" · hàng chờ tìm nguồn gốc {len(bc['ghi_doi_thuc_hanh'])}")
    for c in bc["can_chu_y"]:
        print(f"  🟠 {c}")
    print(("  → ĐÃ GHI" + (f" · báo cáo {tep_bc.name}" if tep_bc else "")) if ghi_that
          else "  → CHẠY THỬ (chưa ghi; thêm --ghi)")


def main(argv: list[str] | None = None) -> int:
    _ep_utf8()
    ap = argparse.ArgumentParser(description="Đồng bộ Bản tin y học sáng thành ứng viên chưa thẩm định.")
    nguon = ap.add_mutually_exclusive_group(required=True)
    nguon.add_argument("--tep", help="tệp data.json của artifact (phiên Claude ghi ở state/ban-tin-sang/vao.json)")
    nguon.add_argument("--tu-stdin", action="store_true", help="đọc JSON từ stdin")
    ap.add_argument("--online", action="store_true", help="tải url + tra Crossref/Scite (mặc định ngoại tuyến)")
    ap.add_argument("--ghi", action="store_true", help="ghi bản gốc, ứng viên, hàng chờ, báo cáo (mặc định chạy thử)")
    ap.add_argument("--lam-moi-vault", action="store_true", help="sau khi ghi: xuat_obsidian --phong-nen (cùng một lượt)")
    ap.add_argument("--goc-du-lieu", default=None, help="thư mục chứa EBM-Dashboards/ (mặc định repo này hoặc cây chính)")
    ap.add_argument("--json", action="store_true", help="in báo cáo JSON thay cho bảng")
    a = ap.parse_args(argv)

    try:
        if a.tu_stdin:
            tho = sys.stdin.buffer.read(TOI_DA_BYTE_VAO + 1)
        else:
            p = Path(a.tep).expanduser()
            tho = p.read_bytes() if p.stat().st_size <= TOI_DA_BYTE_VAO else b""
        if not tho or len(tho) > TOI_DA_BYTE_VAO:
            print(f"🔴 đầu vào rỗng hoặc lớn hơn {TOI_DA_BYTE_VAO} byte — không ghi gì", file=sys.stderr)
            return 2
        du_lieu = json.loads(tho.decode("utf-8-sig"))
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print(f"🔴 không đọc được đầu vào ({type(e).__name__}) — không ghi gì", file=sys.stderr)
        return 2
    loi = kiem_khuon(du_lieu)
    if loi:
        print("🔴 bản tin SAI KHUÔN — không ghi gì:\n  - " + "\n  - ".join(loi), file=sys.stderr)
        return 2
    goc = goc_du_lieu(a.goc_du_lieu)
    kiem = None
    if a.online:
        try:
            kiem = tao_bo_kiem_engine(goc)
        except (FileNotFoundError, ImportError) as e:
            print(f"🔴 engine xác minh vắng ({e}) — không ghi gì; chạy lại khi có medical-ebm-automation", file=sys.stderr)
            return 3
    dd = duong_dan(goc)
    bay_gio = datetime.now(timezone.utc)
    bc = xu_ly(du_lieu, tho, dd, online=a.online, tai=tai_trang if a.online else None, kiem=kiem, bay_gio=bay_gio)
    tep_bc = ghi(bc, tho, dd, bay_gio) if a.ghi else None
    if a.ghi and a.lam_moi_vault:
        bc["vault"] = lam_moi_vault(goc)
    if a.json:
        print(json.dumps(bc, ensure_ascii=False, indent=1))
    else:
        in_bao_cao(bc, a.ghi, tep_bc)
        if bc.get("vault"):
            print(f"  Vault: {bc['vault']}")
    return 1 if bc["can_chu_y"] else 0


if __name__ == "__main__":
    sys.exit(main())
