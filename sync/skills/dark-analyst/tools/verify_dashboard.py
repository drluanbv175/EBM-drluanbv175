#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_dashboard.py — Cổng kiểm liêm chính cho Web Dashboard EBM (Dark Analyst / Evidence Workbench).

Kiểm TRƯỚC KHI GIAO cho bác sĩ:
  - Mỗi item có ≥1 định danh truy nguyên (pmid hoặc doi).
  - Mỗi item có gradeLevel + decision + references.
  - (--strict-sources) Bắt buộc khai báo `DATA.standards`, ngày tìm kiếm còn mới,
    nguồn tìm kiếm, thứ bậc nguồn, chuẩn báo cáo/công cụ thẩm định; chặn `apply`
    nếu chứng cứ yếu/không phân hạng hoặc chỉ dựa đồng thuận.
  - Có disclaimer "Cần bác sĩ kiểm chứng".
  - Quét dấu hiệu PII (cảnh báo để người rà — không tự ý kết luận).
  - DOI kiểm ĐỊNH DẠNG luôn (offline, mọi lượt chạy); khi --online, còn PHÂN GIẢI THẬT
    qua Crossref API (vá 2026-07-12 — trước đây chỉ kiểm định dạng, DOI bịa/404 vẫn lọt
    qua cổng: tái hiện thật ở EBM_MASTER card EVID-2026-0270, DOI 10.1136/ard-2024-225452
    không tồn tại nhưng đúng định dạng regex nên PASS sạch).
  - (Tùy chọn --online) Tự XÁC MINH mỗi PMID phân giải đúng qua NCBI E-utilities
    (miễn phí, không cần key) → chống trích dẫn ảo PMID; đồng thời so khớp thô tiêu đề
    PubMed thật với nội dung item để dò TRÁO TRÍCH DẪN (PMID có thật nhưng lạc đề).
  - (--online) So NĂM item khai (dateVersion) với năm xuất bản THẬT của PMID (vá 2026-07-12
    — cùng ca EVID-2026-0270: PMID 41826212 có thật nhưng là bản "2025 update" (2026), item
    lại khai dateVersion "2024" — cùng họ guideline nên tiêu đề trùng đủ từ khóa để KHÔNG bị
    heuristic tráo-trích-dẫn ở trên bắt được; đây là dạng lỗi RIÊNG — "đúng họ, sai phiên
    bản/năm" — cần so năm trực tiếp mới bắt được).
  - (--online, thêm 04/10/2026) Mục ghi CẢ pmid lẫn doi: DOI mà CHÍNH PubMed ghi cho PMID (esummary
    `articleids`; Europe PMC khi NCBI chặn) phải TRÙNG DOI của mục (không phân biệt hoa/thường). Đo
    04/10 trên 72 dashboard: 10/1164 cặp trỏ HAI bài khác nhau (3 mục `apply`) — từng định danh vẫn
    «✓» riêng lẻ nên cổng cũ không thấy. Lệch ⇒ cảnh báo; --strict-sources ⇒ lỗi cứng. PubMed không
    ghi DOI cho PMID ⇒ «chưa so được» (cảnh báo, KHÔNG coi là khớp).
  - (--online, SỬA 2026-07-22, vòng lặp kiểm tra-hoàn thiện vòng 10, phát hiện MEDIUM): item
    CHỈ khai `url` (không pmid/doi) nay CŨNG được xác minh mở được thật (GET nhẹ) — trước bản
    vá này, url được chấp nhận ngang pmid/doi để qua cổng truy nguyên nhưng KHÔNG BAO GIỜ được
    xác minh online dù chạy --online, dù docstring cũ chỉ liệt kê PMID/DOI mà không nói rõ url
    bị loại hoàn toàn khỏi mọi lượt xác minh trực tuyến.

Cách dùng:
    python3 verify_dashboard.py <dashboard.html>            # chỉ kiểm cấu trúc (offline)
    python3 verify_dashboard.py <dashboard.html> --online --strict-sources
        # + xác minh PMID/DOI trên mạng + cổng nguồn nghiêm ngặt trước phát hành

Mã thoát: 0 = PASS (không lỗi cứng), 1 = FAIL.
Lỗi cứng: item thiếu cả pmid lẫn doi; PMID/DOI sai định dạng; thiếu disclaimer; item thiếu
  gradeLevel/decision; items[] rỗng (TRỪ artifact tự khai báo kind:'cong-cu' = công cụ hỗ
  trợ quyết định, không phải danh sách thẻ chứng cứ — vẫn bắt buộc disclaimer + kiểm PII/nội dung);
  khi --online: PMID KHÔNG xác minh được (kể cả do lỗi mạng) — fail-closed, không coi lỗi
  mạng là PASS (vá 2026-07-11, trước đây fail-open: PMID bịa lọt qua nếu quét đúng lúc mất mạng);
  khi --online: DOI có định dạng nhưng KHÔNG phân giải được qua Crossref — cùng nguyên tắc
  fail-closed (lỗi mạng khi tra Crossref → CẢNH BÁO, không chặn cứng — phân biệt "404 thật" và
  "Crossref tạm lỗi" bằng mã trạng thái HTTP, không đánh đồng như PMID).
Cảnh báo (không chặn): nghi PII; khi --online, PMID xác minh tồn tại nhưng tiêu đề PubMed
  không khớp nội dung item (nghi tráo trích dẫn — heuristic từ khóa, cần rà tay); khi --online,
  năm PubMed thật lệch >1 năm so với dateVersion item khai (nghi trích dẫn NHẦM PHIÊN BẢN/năm
  của cùng một họ guideline — rà tay, không tự sửa); khi --online, PMID và DOI của CÙNG một mục
  trỏ hai bản ghi khác nhau (xem khối `_DOI_CUA_PMID`). Khi bật --strict-sources, các cảnh báo
  nguồn này được nâng thành lỗi cứng để không cần bác sĩ tự dò từng nguồn trước khi đọc dashboard.
"""
import argparse
import json
import re
import ssl
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
from json import JSONDecodeError
from datetime import date, datetime
from pathlib import Path

# Windows: stdout mặc định là cp1252 → mọi print() tiếng Việt hoặc ký hiệu (✓ ⚠ →)
# ném UnicodeEncodeError và GIẾT tiến trình, thường SAU KHI công việc đã xong. Đo thật
# ngày 12/08/2026 trên dây chuyền cập nhật chứng cứ: bản Word 82 KB đã ghi ra đĩa nhưng
# tool thoát mã 1 ở đúng dòng print cuối ⇒ caller đọc mã thoát, tưởng hỏng, bỏ luôn 2
# bước sau. Cùng lớp lỗi đã vá cho tools/vietnamize/.
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


DISCLAIMER = "Cần bác sĩ kiểm chứng"
VALID_GRADE = {"high", "mod", "low", "vlow", "na"}
VALID_DECISION = {"apply", "consider", "notyet"}
# Mã miền RoB 2 hợp lệ — PHẢI TRÙNG KHÍT `RM` trong template (web-dashboard-evidence-
# workbench.html): l=thấp/s=một số lo ngại/h=cao. Thêm 2026-09-16 cùng đợt làm cứng
# template chống `rob` dạng chuỗi (ca thật CKM_TimThanChuyenHoa 28/06 — thấy ở
# CLAUDE.md, mục "Dashboard lâm sàng"): template nay KHÔNG sập nữa khi `rob` không
# phải object hợp lệ, nhưng cổng liêm chính vẫn chưa nói gì về việc đó — dashboard
# xuất bản với `rob` chuỗi hoặc mã miền lạ vẫn lọt cổng sạch sẽ. Xem kiem_rob() bên
# dưới: CHỈ cảnh báo (không chặn xuất) vì `rob` chuỗi vẫn là nội dung hợp lệ, chỉ khác
# hình thức trình bày so với chấm màu theo miền.
ROB_MA_HOP_LE = {"l", "s", "h"}
# Audit 2026-07-11: docstring hứa "DOI kiểm định dạng" nhưng trước đây chỉ kiểm
# doi không rỗng — DOI bịa/gõ sai vẫn qua cổng nếu không kèm pmid. Regex chuẩn
# DOI (registrant 4+ số + '/' + suffix bất kỳ, theo chuẩn doi.org).
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
# Vá 2026-07-11 (vòng 9): PMID trước đây KHÔNG được kiểm định dạng gì cả — chuỗi bất kỳ
# (kể cả không phải số) qua cổng nếu không rỗng. PMID là số nguyên dương thuần (PubMed
# hiện dùng tới 8 chữ số, cho phép dư tới 9 để an toàn).
PMID_RE = re.compile(r"^\d{1,9}$")
KNOWN_DESIGNS = {"Guideline", "Meta", "RCT", "Cohort", "Consensus"}

# Họ thiết kế/nguồn nhận biết được, khớp theo TIỀN TỐ (không phân biệt hoa/thường).
# Thêm 12/08/2026 sau khi đo trên toàn bộ 60 dashboard: 35 item thuộc 23 loại nằm
# NGOÀI bộ 5 giá trị trên — trong đó có những nguồn quan trọng bậc nhất cho an toàn
# kê đơn như "Nhãn thuốc" (FDA — liều theo CrCl) và "Cảnh báo dược cảnh giác"
# (MHRA/EMA PRAC). Bộ cũ quá hẹp so với thực tế nguồn EBM, nên luật này tạo dương
# tính giả hàng loạt kể từ khi dây chuyền bật --strict-sources (11/08).
#
# Cách xử lý: KHÔNG nới thành chấp nhận chuỗi tự do (làm vậy thì luật vô nghĩa),
# mà phân tầng theo hậu quả — xem `design_khong_nhan_dien()`:
#   • item chỉ mô tả  → CẢNH BÁO (việc phân tầng thật nằm ở gradeLevel/gradeSource,
#     vốn đã có luật riêng chặt hơn);
#   • item decision='apply' → CHẶN (đang định áp dụng dựa trên nguồn không phân
#     tầng được thì phải nói rõ nguồn là loại gì).
DESIGN_FAMILIES = (
    "guideline", "hướng dẫn", "khuyến cáo",
    "meta", "phân tích gộp", "tổng quan hệ thống", "systematic",
    "rct", "thử nghiệm", "trial",
    "cohort", "đoàn hệ",
    "case-control", "bệnh-chứng", "case series", "ca lâm sàng", "chuỗi ca",
    "cross-sectional", "cắt ngang",
    "consensus", "đồng thuận",
    "nhãn thuốc", "drug label", "tờ hướng dẫn sử dụng",
    "cảnh báo", "dược cảnh giác", "drug safety", "đặc tả nguy cơ",
    "rà soát an toàn", "kết luận tín hiệu an toàn", "tín hiệu an toàn",
    "phê duyệt", "regulatory",
    "pk", "dược động", "cơ chế",
    "so sánh đa-guideline", "so sánh guideline",
    # Họ «tiêu chuẩn phân loại / định nghĩa chính thức» — thêm 06/12/2026 (xem
    # OFFICIAL_CLASSIFICATION_PREFIXES ngay dưới; giữ hai nơi khớp nhau).
    "tiêu chuẩn phân loại", "phân loại chính thức", "định nghĩa chính thức",
    "classification criteria", "official classification", "official definition",
)

# HỌ «TIÊU CHUẨN PHÂN LOẠI / ĐỊNH NGHĨA CHÍNH THỨC CỦA HỘI CHUYÊN NGÀNH» — thêm 06/12/2026
# theo quyết định của bác sĩ (gói `audit/GOI-QUYET-DINH-P2A-SO-CAI-NHAN-THIET-KE_20261206.md`,
# Q2, nhãn nguyên văn «B: họ riêng cho phân loại (Recommended)»).
# Vấn đề gốc: luật miễn trừ quy phạm chỉ nhận design mở đầu bằng Guideline/Nhãn thuốc, nên mục
# `normativeBasis='official-classification'` buộc phải dán nhãn «Guideline — …» cho cả văn bản
# TỰ NHẬN không phải hướng dẫn thực hành (vd định nghĩa toàn cầu về suy tim 2026: «This document
# is not a clinical practice guideline»; tiêu chuẩn ACR/EULAR 2010 tự gọi là «classification
# criteria»). Nhãn sai bản chất làm hỏng phân tầng nguồn ở mọi bản đọc.
# Họ này được miễn luật gradeLevel CHỈ khi `normativeBasis == 'official-classification'` — không
# mở cho Consensus nói chung, không mở cho khuyến cáo điều trị (khuyến cáo điều trị phải dựa
# guideline có phân hạng). Tiền tố không trùng CONSENSUS_PREFIXES; mục «Guideline — …» cũ khai
# official-classification vẫn qua như trước (tương thích ngược).
OFFICIAL_CLASSIFICATION_PREFIXES = (
    "tiêu chuẩn phân loại", "phân loại chính thức", "định nghĩa chính thức",
    "classification criteria", "official classification", "official definition",
)


def design_khong_nhan_dien(design):
    """True nếu `design` không thuộc họ nào nhận biết được (khớp theo tiền tố)."""
    d = (design or "").strip().lower()
    if not d:
        return True
    if design in KNOWN_DESIGNS:
        return False
    return not any(d.startswith(p) for p in DESIGN_FAMILIES)


# HỌ ĐỒNG THUẬN — vá 26/09/2026 (phát hiện #1 của đợt dò nâng cấp).
# Luật «apply chỉ dựa Consensus ⇒ chặn» trước đây so `design == "Consensus"` — CHÍNH XÁC,
# phân biệt hoa/thường. Trong khi `design_khong_nhan_dien()` lại nhận 'consensus'/'đồng thuận'
# là họ HỢP LỆ theo tiền tố, nên các biến thể 'consensus', 'Consensus statement',
# 'Đồng thuận chuyên gia', 'Đồng thuận đa hội (expert consensus)' (chuỗi cuối có trong dữ liệu
# thật) mang mức mod/high + apply lọt qua CẢ HAI luật với 0 lỗi — trái luật bất biến CLAUDE.md
# §6.3 «Consensus không bao giờ đủ». Dùng TIỀN TỐ (startswith), KHÔNG dùng chuỗi con: một design
# như 'Guideline (dựa đồng thuận)' vẫn thuộc họ guideline, không bị bắt nhầm. Chuẩn hoá NFC chỉ
# ở đây (chiều CHẶT hơn): chuỗi tổ hợp NFD 'Đồng thuận' vốn đã bị luật «design không nhận diện»
# chặn khi apply, nay bị chặn thêm đúng tên.
CONSENSUS_PREFIXES = ("consensus", "đồng thuận")


def la_consensus(design):
    """True nếu `design` thuộc HỌ ĐỒNG THUẬN (khớp tiền tố, không phân biệt hoa/thường, NFC)."""
    d = unicodedata.normalize("NFC", design or "").strip().lower()
    return d.startswith(CONSENSUS_PREFIXES)


def la_phan_loai_chinh_thuc(design):
    """True nếu `design` thuộc HỌ «tiêu chuẩn phân loại / định nghĩa chính thức» (tiền tố, NFC)."""
    d = unicodedata.normalize("NFC", design or "").strip().lower()
    return d.startswith(OFFICIAL_CLASSIFICATION_PREFIXES)


STRICT_SOURCE_MAX_AGE_DAYS = 180
SOURCE_GATE_USER_AGENT = "EBM-Copilot-source-verifier/1.0"
_HTTPS_CONTEXT = None


def _certifi_bundle_path():
    """Ưu tiên kho CA `certifi`; nếu chạy ngoài venv, thử bundle trong venv chuẩn."""
    try:
        import certifi  # type: ignore
        return certifi.where()
    except Exception:
        lib_dir = Path.home() / ".ebm-venv" / "lib"
        matches = sorted(lib_dir.glob("python*/site-packages/certifi/cacert.pem"))
        return str(matches[-1]) if matches else None


def _https_context():
    global _HTTPS_CONTEXT
    if _HTTPS_CONTEXT is not None:
        return _HTTPS_CONTEXT
    cafile = _certifi_bundle_path()
    _HTTPS_CONTEXT = ssl.create_default_context(cafile=cafile) if cafile else ssl.create_default_context()
    return _HTTPS_CONTEXT


def source_urlopen(url, timeout=15):
    """Mở URL nguồn y khoa với CA rõ ràng để tránh lỗi SSL giả khi kiểm online."""
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": SOURCE_GATE_USER_AGENT})
    return urllib.request.urlopen(req, timeout=timeout, context=_https_context())


def configure_utf8_stdio():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def extract_data_block(html):
    """Lấy đoạn từ 'const DATA' tới hết khối (marker hoặc cân bằng ngoặc)."""
    i = html.find("const DATA")
    if i == -1:
        return None
    end = html.find("HẾT KHỐI DATA", i)
    return html[i:end] if end != -1 else html[i:i + 60000]


def split_items(data_block):
    """Tách từng object item theo mốc bắt đầu {id:'...' hoặc {id:"..."."""
    items_pos = data_block.find("items:")
    seg = data_block[items_pos:] if items_pos != -1 else data_block
    starts = [m.start() for m in re.finditer(r"\{\s*id\s*:\s*['\"]", seg)]
    chunks = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(seg)
        chunks.append(seg[s:e])
    return chunks


def _ky_tu_cau_truc(text, i0=0):
    """Sinh (vị trí, ký tự) của từng ký tự NGOÀI chuỗi '…' "…" `…` và ngoài chú thích // … /* … */.

    Dùng cho phép đếm mục ĐỘC LẬP với `split_items` (luật 2c): ngoặc nằm trong chuỗi (vd. «{id:'x'}» trích
    trong ghi chú) không được tính là cấu trúc."""
    i, n = i0, len(text)
    while i < n:
        c = text[i]
        if c in "'\"`":
            i += 1
            while i < n and text[i] != c:
                i += 2 if text[i] == "\\" else 1
            i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] in "/*":
            if text[i + 1] == "/":
                j = text.find("\n", i)
                i = n if j == -1 else j
            else:
                j = text.find("*/", i + 2)
                i = n if j == -1 else j + 2
            continue
        yield i, c
        i += 1


def muc_theo_ngoac(data_block):
    """Đếm đối tượng mục THẬT của mảng `items` bằng cân ngoặc — KHÔNG dùng mốc `{id:` của `split_items`.

    Vá 05/12/2026 (BH187): `split_items` (và cầu nạp sổ cái hub, build_library, make_derivatives — cùng mốc) chỉ
    cắt mục ở chỗ `{` mà NGAY SAU là `id:`. Mục khai `pmid`/`doi`/`design` TRƯỚC `id` bị GỘP vào mục đứng trước:
    vẫn hiện trên trang nhưng mọi luật cấp mục, sổ cái hub và sản phẩm phái sinh đều bỏ qua. Ca thật:
    RoiLoanTuongTacNaoRuot_VanDong_20261129 — 26 mục, bộ tách thấy 10, cổng PASS 29/11.

    Trả `(ds, dong)`: `ds` là danh sách `(id_hoặc_None, mo_dau_bang_id, khoa_co_nhay)` cho từng đối tượng cấp 1
    của mảng `items` (khoá `items` ở cấp 1 của DATA); `dong=False` khi mảng chưa đóng trong khối (khối bị cắt —
    «không đo được», không phải lỗi). Trả `(None, True)` khi không có `items` cấp 1 (dashboard công cụ)."""
    sau = 0
    k = None
    for i, c in _ky_tu_cau_truc(data_block):
        if c in "{[":
            sau += 1
        elif c in "}]":
            sau -= 1
        elif sau == 1 and c == ":" and re.search(r"(?<![\w$])items\s*$", data_block[max(0, i - 24):i]):
            k = i
            break
    if k is None:
        return None, True
    m = re.compile(r"\s*\[").match(data_block, k + 1)
    if not m:
        return None, True
    ds = []
    sau = 0
    bd = None
    for i, c in _ky_tu_cau_truc(data_block, m.end() - 1):
        if c in "{[":
            sau += 1
            if sau == 2 and c == "{":
                bd = i
        elif c in "}]":
            if sau == 2 and c == "}" and bd is not None:
                obj = data_block[bd:i + 1]
                mid = re.search(r"""(?:^|[,{\s])["']?id["']?\s*:\s*["']([^"']*)["']""", obj)
                ds.append((mid.group(1) if mid else None,
                           bool(re.match(r"""\{\s*id\s*:\s*['"]""", obj)),
                           bool(re.match(r"""\{\s*["']id["']\s*:""", obj))))
                bd = None
            sau -= 1
            if sau == 0:
                return ds, True
    return ds, False


def field(chunk, name):
    """Lấy giá trị chuỗi của khoá `name` trong một đoạn JS.

    VÁ 12/08/2026 — dương tính giả nghiêm trọng: bản cũ dùng lớp ký tự
    `[^'\"]*`, tức DỪNG ở dấu nháy loại kia nằm bên trong chuỗi. Giá trị rất
    thường gặp như

        gradeSource:'"Usually Not Appropriate" — phân loại chính thức của ACR'

    bị cắt thành chuỗi RỖNG (khớp `'` mở, 0 ký tự, rồi `\"`), khiến cổng báo
    "[ITEM-05] thiếu gradeSource" trong khi dữ liệu CÓ đầy đủ. Trích dẫn nguyên
    văn phân hạng của nguồn — đúng thứ `gradeSource` sinh ra để chứa — gần như
    luôn có dấu nháy kép, nên lỗi này nhắm thẳng vào trường quan trọng nhất.

    Bản mới bám đúng dấu nháy MỞ và cho phép dấu nháy loại kia nằm trong, có xử
    lý ký tự thoát. Hệ quả: nhiều trường trước đây bị cắt cụt nay trả về đủ —
    các luật đọc chúng vì thế mới chấm trên nội dung thật.
    """
    m = re.search(
        name + r"""\s*:\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""",
        chunk,
    )
    if not m:
        return None
    return m.group(1) if m.group(1) is not None else m.group(2)


def _find_matching_brace(text, open_idx):
    depth = 0
    instr = None
    esc = False
    for i in range(open_idx, len(text)):
        c = text[i]
        if instr:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == instr:
                instr = None
            continue
        if c in "\"'`":
            instr = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
    return -1


def object_after_key(text, key):
    m = re.search(r"(?<![\w$])" + re.escape(key) + r"\s*:\s*\{", text)
    if not m:
        return None
    start = text.find("{", m.end() - 1)
    end = _find_matching_brace(text, start)
    return text[start:end + 1] if end != -1 else None


_ROB_ENTRY_RE = re.compile(
    r"""(?:^\{|[{,])\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"|([A-Za-z_$][\w$]*))\s*:\s*"""
    r"""(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""",
    re.S,
)


def rob_entries(chunk):
    """Trích entries {miền: mã} từ `rob:{…}` của MỘT item, khuôn RÚT GỌN như `field()`/
    `object_after_key()` — không cần parser JSON đầy đủ, vì RoB 2 theo template luôn PHẲNG
    {khoá:'mã ngắn'} (xem RM trong web-dashboard-evidence-workbench.html).

    Trả `(None, None)` khi `rob` KHÔNG phải object (vắng mặt hoặc là chuỗi — kiem_rob() tự
    đọc `field(chunk, 'rob')` cho trường hợp chuỗi). Trả `(block, entries)` khi LÀ object;
    `entries` là `list[(khoá, mã)]`, mã CHƯA lọc theo `ROB_MA_HOP_LE` (việc lọc thuộc kiem_rob()
    — hàm này chỉ trích, không phán đúng/sai, đúng nguyên tắc field()/object_after_key() khác)."""
    block = object_after_key(chunk, "rob")
    if block is None:
        return None, None
    entries = []
    for m in _ROB_ENTRY_RE.finditer(block):
        key = m.group(1) if m.group(1) is not None else (m.group(2) if m.group(2) is not None else m.group(3))
        val = m.group(4) if m.group(4) is not None else m.group(5)
        if key is not None and val is not None:
            entries.append((key, val))
    return block, entries


def kiem_rob(chunk, iid, warns):
    """CẢNH BÁO (không chặn xuất) khi `rob` không phải object hợp lệ theo `ROB_MA_HOP_LE`.

    VÌ SAO CHỈ CẢNH BÁO, KHÔNG CHẶN: template (từ 2026-09-16) đã làm cứng để `rob` dạng
    chuỗi KHÔNG còn làm sập bảng/panel — nó hiện NGUYÊN VĂN, vẫn là nội dung hợp lệ, chỉ
    khác hình thức so với chấm màu theo miền. Trước bản vá đó, cổng này hoàn toàn im lặng
    về trường `rob` — một dashboard có `rob` chuỗi (ca thật: CKM_TimThanChuyenHoa
    ITEM-02/03/04) hay object mang mã miền lạ đều lọt cổng sạch sẽ dù template khi đó SẼ
    SẬP khi mở trong trình duyệt. Cảnh báo này KHÔNG hồi tố phát hiện lỗi cũ — chỉ giúp
    bản mới không lặp lại."""
    block, entries = rob_entries(chunk)
    if block is not None:
        ma_la = sorted({m for _, m in entries if m not in ROB_MA_HOP_LE})
        if ma_la:
            warns.append(
                "[%s] rob có mã miền LẠ %s (chỉ %s hợp lệ theo RM của template) — template "
                "BỎ QUA miền mang mã lạ khi vẽ (không sập trang, nhưng miền đó KHÔNG hiện được "
                "ở bảng/panel). Sửa lại mã hoặc bỏ khoá thừa."
                % (iid, ", ".join(repr(m) for m in ma_la), ", ".join(sorted(ROB_MA_HOP_LE)))
            )
        elif not entries:
            warns.append(
                "[%s] rob là object nhưng không đọc được mã miền nào (cú pháp lạ hoặc rỗng) — "
                "template hiện dấu '—' như không có RoB. RÀ TAY nếu đây là nhầm lẫn." % iid
            )
        return
    rob_str = field(chunk, "rob")
    if rob_str and rob_str.strip():
        design = (field(chunk, "design") or "").strip().lower()
        goi_y = (
            " Đây là design RCT — cân nhắc chuẩn hoá về object {miền:mã} nếu muốn có chấm "
            "màu RoB 2 theo từng miền thay vì một đoạn văn."
            if design.startswith("rct") else ""
        )
        rut_gon = rob_str if len(rob_str) <= 70 else rob_str[:70] + "…"
        warns.append(
            "[%s] rob là CHUỖI (%r), không phải object {miền:mã} — dashboard vẫn xuất được "
            "(template hiện nguyên văn, không sập), nhưng không có chấm màu theo miền RoB 2.%s"
            % (iid, rut_gon, goi_y)
        )


def _cat_mang_theo_trang_thai_chuoi(block, name):
    r"""Tra ve NOI DUNG ben trong [...] cua truong `name`, ton trong trang thai chuoi.

    VA 18/08/2026 — lop ky tu `[^\]]*` cua ban cu DUNG o ']' DAU TIEN gap duoc.
    Nhung MOI truy van PubMed deu mang ngoac vuong (`[MeSH]`, `[Title]`, `[pt]`,
    `[ta]`), nen mang `searchSources` cua bat ky dashboard nao ghi TRUNG THUC chien
    luoc tim se bi cat ngay o truy van dau tien -> chi doc ra 1 phan tu -> cong nem
    loi cung "searchSources can >=2 nguon tim kiem doc lap" TREN DU LIEU DUNG.
    Do la lop loi nguy hiem nhat cua he: cong noi SAI ve du lieu DUNG (xem bug
    field() nested-quote 12/08 va BH21 — hai parser cua cung mot du lieu bat dong).
    Nay quet tung ky tu, theo doi dang o trong chuoi nhay don hay nhay kep, va chi
    dem do sau ngoac vuong khi dang O NGOAI chuoi.
    """
    m = re.search(name + r"\s*:\s*\[", block)
    if not m:
        return None
    i = start = m.end()
    n = len(block)
    depth = 1
    quote = None
    while i < n:
        c = block[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return block[start:i]
        i += 1
    return None


def _tach_phan_tu_chuoi(noi_dung):
    """Tach cac phan tu chuoi, ton trong nhay LONG NHAU (vd "... 'chronic pain[MeSH]' ...")."""
    ket = []
    i, n = 0, len(noi_dung)
    while i < n:
        c = noi_dung[i]
        if c in "\"'":
            q = c
            i += 1
            buf = []
            while i < n:
                if noi_dung[i] == "\\" and i + 1 < n:
                    buf.append(noi_dung[i + 1])
                    i += 2
                    continue
                if noi_dung[i] == q:
                    break
                buf.append(noi_dung[i])
                i += 1
            s = "".join(buf).strip()
            if s:
                ket.append(s)
        i += 1
    return ket


def array_field(block, name):
    if not block:
        return []
    _noi_dung = _cat_mang_theo_trang_thai_chuoi(block, name)
    if _noi_dung is None:
        return []
    m = type("M", (), {"group": staticmethod(lambda _i, _v=_noi_dung: _v)})()
    # VÁ 14/08/2026 — GỘP chuỗi nối kiểu JS trước khi tách phần tử.
    # Mảng viết tay hay ngắt chuỗi dài bằng dấu cộng:
    #     references:["…EMA; 12 June 2026. "+"https://www.ema.europa.eu/…", "…"]
    # Bản cũ tách thành HAI phần tử ⇒ một tài liệu tham khảo biến thành hai, và một
    # trong hai chỉ là URL trần. Đo thật trên `AnToanThuoc_EMA_PRAC_20260614`: 4 phần
    # tử thay vì 3.
    # Quan trọng hơn con số: `build_dashboard_docx.py` ĐÃ được vá gộp chuỗi nối
    # (13/08), nên từ đó tới nay bộ dựng Word đọc 3 còn cổng đọc 4 — HAI PARSER CỦA
    # CÙNG MỘT DỮ LIỆU BẤT ĐỒNG. Đúng bài học BH20: vá một parser thì phải vá mọi
    # parser đọc cùng thứ đó.
    noi_dung = re.sub(r'"\s*\+\s*"', "", m.group(1))
    noi_dung = re.sub(r"'\s*\+\s*'", "", noi_dung)
    return _tach_phan_tu_chuoi(noi_dung)


def _parse_exact_date(text):
    m = re.search(r"\b(20\d{2})[-/](\d{1,2})[-/](\d{1,2})\b", text or "")
    if not m:
        return None
    try:
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).date()
    except ValueError:
        return None


# ── NGUỒN QUY PHẠM ───────────────────────────────────────────────────────────
# Thêm 12/08/2026. Vì sao cần: luật "apply phải có gradeLevel đủ mạnh" đúng với
# chứng cứ NGHIÊN CỨU, nhưng chặn oan một loại nguồn khác hẳn về bản chất —
# nguồn QUY PHẠM: guideline chính thức, nhãn thuốc của cơ quan quản lý, tiêu
# chuẩn phân loại. Chúng để gradeLevel='na' vì KHÔNG dùng thang GRADE, chứ
# không phải vì chứng cứ yếu.
#
# Rà 4 dashboard ngày 12/08 cho thấy hậu quả thật của việc không phân biệt: hạ
# `decision` của một CHỐNG CHỈ ĐỊNH (AASLD+APASL xác nhận độc lập) hay của NHÃN
# THUỐC FDA xuống "cân nhắc" là làm GIẢM an toàn, không phải tăng — đúng thứ mà
# cổng này sinh ra để ngăn.
#
# Chống lách: miễn trừ KHÔNG tự suy đoán hộ. Item phải hội đủ BA điều kiện, và
# hai trong số đó người soạn phải khai tường minh, kiểm toán được:
#   1) design thật sự là Guideline / Nhãn thuốc (Consensus KHÔNG BAO GIỜ đủ —
#      đồng thuận chuyên gia không phải văn bản quy phạm); HOẶC thuộc họ «tiêu chuẩn
#      phân loại / định nghĩa chính thức» và khai ĐÚNG `official-classification`
#      (06/12/2026 — xem OFFICIAL_CLASSIFICATION_PREFIXES);
#   2) normativeBasis khai đúng MỘT loại quy phạm trong danh sách dưới;
#   3) gradeSource có nội dung — phân hạng hoặc nhận định NGUYÊN BẢN của nguồn.
# Miễn trừ áp cho gradeLevel='na' (nguồn không phân hạng). Nguồn CÓ phân hạng
# mức thấp ('low'/'vlow') chỉ được miễn khi khai `guideline-strong-rec` VÀ
# `gradeSource` có bằng chứng văn bản khuyến cáo MẠNH (vá 14/08/2026 — hai trục
# GRADE: độ mạnh ≠ chất lượng chứng cứ; xem normative_exemption()). Khuyến cáo có
# điều kiện trên chứng cứ thấp vẫn chặn. (Chú thích sửa 05/12/2026 cho khớp mã.)
NORMATIVE_BASES = {
    "contraindication",           # chống chỉ định
    "drug-label",                 # nhãn thuốc cơ quan quản lý (FDA/EMA/DAV…)
    "official-classification",    # tiêu chuẩn phân loại chính thức (vd ICHD của IHS)
    "guideline-strong-rec",       # khuyến cáo MẠNH của guideline chính thức
    "guideline-explicit-criteria",  # bộ tiêu chí tường minh (Beers, STOPP/START)
}

# design được coi là văn bản quy phạm. So khớp không phân biệt hoa/thường và cho
# phép hậu tố mô tả (vd "Guideline/tổng quan") — nhưng KHÔNG nhận "Consensus".
NORMATIVE_DESIGN_PREFIXES = ("guideline", "nhãn thuốc", "nhan thuoc")


# Dấu hiệu VĂN BẢN cho thấy nguồn tuyên bố khuyến cáo MẠNH. Cố ý đòi bằng chứng
# nguyên văn thay vì tin nhãn `normativeBasis`: nhãn thì ai gõ cũng được, còn câu
# trích từ nguồn thì phải có thật. Danh sách khớp quy ước của các hệ lớn —
# Endocrine Society/ACP ("we recommend" = mạnh, "we suggest" = yếu), GRADE 1A/1B/1C,
# và cách diễn đạt tiếng Việt đã dùng trong kho.
_MANH_RE = re.compile(
    r"we recommend|strong(ly)? recommend|strong recommendation|khuyến cáo mạnh|"
    r"mức độ mạnh|grade\s*1[abc]?\b|\bcor\s*[:=]?\s*i\b",
    re.I)
# VÁ 2026-09-04 (Workflow đối kháng đa-agent vòng 3, HIGH) — "class\s*i\b"/"loại\s*i\b"/
# "1[abc]" TRẦN (không đòi ngữ cảnh) từng nằm trong _MANH_RE ở trên và khớp NHẦM mọi hệ
# phân loại lâm sàng khác dùng cùng chữ số La Mã/chữ cái ("NYHA class I" — độ suy tim,
# "ASA class I", "Killip class", bảng/phụ lục đánh số "Bảng 1A"/"Phụ lục 1C"…) — không
# liên quan gì tới ĐỘ MẠNH khuyến cáo. Ca thật: gradeSource ghi "NYHA class I" + TỰ KHAI
# "guideline không nêu rõ mức khuyến cáo" vẫn được normative_exemption() coi là ĐÃ có
# bằng chứng khuyến cáo mạnh — miễn oan luật gradeLevel cho một trích dẫn KHÔNG hề nói gì
# về độ mạnh.
#
# "Class I"/"loại I" CHỈ được tính là dấu hiệu thật khi từ "recommendation"/"khuyến cáo"
# nằm NGAY TRONG cùng cụm — ĐÒI KHỚP LIỀN MẠCH, không dùng cửa sổ khoảng cách rời rạc
# (vd "±N ký tự bất kỳ trong câu"): bản nháp đầu của bản vá này dùng cửa sổ ±40 ký tự và
# VẪN dính false positive — "NYHA class I; guideline không nêu rõ mức khuyến cáo cho
# khuyến cáo này" có "khuyến cáo" đứng đủ gần "class I" để lọt qua cửa sổ, dù câu đang
# PHỦ ĐỊNH ("KHÔNG nêu rõ") chứ không hề khẳng định độ mạnh. Khớp liền mạch (chỉ cho
# khoảng trắng/dấu hai chấm/ngoặc đơn ngắn xen giữa) buộc "khuyến cáo" phải thuộc VỀ
# cùng cụm danh từ với "class I", không phải một từ tình cờ xuất hiện đâu đó trong câu.
_CLASS_I_RE = re.compile(
    r"class(?:\s+of)?\s+recommendation\s*[:=]?\s*i\b"          # "Class (of) Recommendation: I"
    r"|class\s*i\b\s*(?:\([^)]{0,20}\)\s*)?recommendation"     # "Class I (…) recommendation"
    r"|(?:loại\s*khuyến\s*cáo|khuyến\s*cáo\s*loại)\s*[:=]?\s*i\b"  # "loại khuyến cáo I"/"khuyến cáo loại I"
    r"|\bcor\s*[:=]?\s*i\b",                                    # "COR I" (viết tắt ACC/AHA)
    re.I)


def _co_class_i_khuyen_cao(text):
    """True nếu 'class I'/'loại I' đứng LIỀN MẠCH với từ 'recommendation'/'khuyến cáo'
    (cùng một cụm, không phải chỉ 'gần' trong câu) — loại trừ mention rời rạc không
    liên quan (NYHA/ASA/Killip class, số bảng/phụ lục) VÀ trường hợp 'khuyến cáo' xuất
    hiện ở một mệnh đề khác (kể cả mệnh đề PHỦ ĐỊNH độ mạnh)."""
    return bool(_CLASS_I_RE.search(text))


# Dấu hiệu NGƯỢC LẠI — nguồn tự nói CÓ ĐIỀU KIỆN/YẾU. Xuất hiện là KHÔNG miễn, kể
# cả khi câu khác trong cùng trường có chữ "recommend".
_CO_DIEU_KIEN_RE = re.compile(
    r"có điều kiện|conditional|we suggest|weak recommendation|khuyến cáo yếu|"
    r"grade\s*2[abc]?\b", re.I)


def _co_bang_chung_khuyen_cao_manh(grade_source):
    """`gradeSource` có TRÍCH ĐƯỢC bằng chứng nguồn tuyên bố khuyến cáo MẠNH không?

    Fail-closed: không có bằng chứng → False. Có dấu hiệu CÓ ĐIỀU KIỆN → False luôn,
    vì khi hai dấu hiệu cùng xuất hiện thì mức thấp hơn mới là mức an toàn để tin.
    """
    t = grade_source or ""
    if not t.strip():
        return False
    if _CO_DIEU_KIEN_RE.search(t):
        return False
    return bool(_MANH_RE.search(t)) or _co_class_i_khuyen_cao(t)


def normative_exemption(design, grade, normative_basis, grade_source):
    """Item có được miễn luật 'apply cần gradeLevel mạnh' vì là nguồn QUY PHẠM không?

    Trả về (được_miễn, lý_do_không_miễn). Lý do dùng để báo cho người soạn biết
    còn thiếu gì, thay vì im lặng từ chối.
    """
    # VÁ 14/08/2026 — TÁCH HAI TRỤC MÀ GRADE CỐ Ý TÁCH.
    # Bản cũ: `grade != "na"` ⇒ chặn thẳng. Nhưng GRADE có HAI trục ĐỘC LẬP:
    #   • ĐỘ MẠNH khuyến cáo : strong (1) vs conditional (2)
    #   • CHẤT LƯỢNG chứng cứ: high / moderate / low / very low
    # Một khuyến cáo MẠNH trên chứng cứ chất lượng THẤP là kết quả GRADE hợp lệ và
    # phổ biến — đúng những tình huống đe doạ tính mạng mà bỏ sót thì tai hoạ.
    # Ca thật: `SuyTim_NoiTiet ITEM-05` (nhận biết khủng hoảng thượng thận). Hướng dẫn
    # Endocrine Society (PMID 26760044, doi:10.1210/jc.2015-1710) dùng GRADE và viết
    # "We recommend" = khuyến cáo MẠNH, trong khi chất lượng chứng cứ chỉ ở mức thấp.
    # Cổng cũ ép một lựa chọn SAI CẢ HAI ĐƯỜNG: giữ `low` thì bị chặn dù nguồn nói
    # MẠNH; đổi sang `na` thì NÓI SAI về nguồn (nguồn CÓ phân hạng).
    #
    # Nay: chứng cứ chất lượng thấp VẪN được miễn NẾU nguồn tuyên bố khuyến cáo MẠNH,
    # và điều đó phải có BẰNG CHỨNG VĂN BẢN trong `gradeSource` — không chấp nhận chỉ
    # dán nhãn. Khuyến cáo CÓ ĐIỀU KIỆN (ACR "conditional") vẫn bị chặn như cũ.
    # Kiểm `design` TRƯỚC mọi nhánh khác. Bản đầu của chính bản vá này đặt nhánh
    # low/vlow lên trên và trả True sớm ⇒ MỞ LẠI đúng lỗ hổng BH03 đã bịt: một văn
    # bản `Consensus` gõ thêm nhãn `guideline-strong-rec` là đi qua cổng. Bắt được
    # nhờ ca biên "Consensus → PHẢI chặn" trong bộ kiểm 7 ca.
    # HỌ PHÂN LOẠI CHÍNH THỨC (06/12/2026) — nhánh RIÊNG, kiểm TRƯỚC nhánh Guideline: họ này chỉ
    # mở đúng một cửa `official-classification` trên nguồn không phân hạng ('na'). Không có nhánh
    # low/vlow + guideline-strong-rec như Guideline: tiêu chuẩn phân loại không phát khuyến cáo,
    # nên một nhãn «phân loại» mà khai khuyến cáo mạnh là tự mâu thuẫn ⇒ chặn kèm lý do.
    if la_phan_loai_chinh_thuc(design):
        if normative_basis != "official-classification":
            return False, ("design=%r thuộc họ «tiêu chuẩn phân loại / định nghĩa chính thức» — họ "
                           "này CHỈ được miễn khi normativeBasis='official-classification' (đang khai "
                           "%r); khuyến cáo điều trị phải dựa guideline có phân hạng"
                           % (design, normative_basis))
        if grade != "na":
            return False, None
        if not grade_source:
            return False, ("có normativeBasis nhưng thiếu gradeSource — phải ghi phân hạng "
                           "hoặc nhận định NGUYÊN BẢN của nguồn")
        return True, None
    d = (design or "").strip().lower()
    if not any(d.startswith(p) for p in NORMATIVE_DESIGN_PREFIXES):
        return False, None  # không phải văn bản quy phạm → giữ luật gốc
    if grade != "na":
        if grade in ("low", "vlow") and normative_basis == "guideline-strong-rec" \
                and _co_bang_chung_khuyen_cao_manh(grade_source):
            return True, None
        return False, None  # nguồn tự phân hạng thấp mà KHÔNG tuyên bố mạnh → không miễn
    if not normative_basis:
        return False, ("thiếu normativeBasis — nguồn quy phạm muốn giữ 'apply' phải khai "
                       "tường minh loại quy phạm (%s)" % "/".join(sorted(NORMATIVE_BASES)))
    if normative_basis not in NORMATIVE_BASES:
        return False, ("normativeBasis=%r không hợp lệ (cần %s)"
                       % (normative_basis, "/".join(sorted(NORMATIVE_BASES))))
    if not grade_source:
        return False, ("có normativeBasis nhưng thiếu gradeSource — phải ghi phân hạng "
                       "hoặc nhận định NGUYÊN BẢN của nguồn")
    return True, None


# PII THEO NGỮ CẢNH (20/12/2026 — `audit/nhat-ky/2026-12-20-pii-ngay-bien-tap-va-doi-gia.md`). Bản cũ coi MỌI chuỗi dd/mm/yyyy
# là «ngày sinh» và mọi «0 + 9 chữ số» là SĐT: đo 20/12/2026 trên 596 dashboard thì 596/596 bị gắn «Nghi PII» vì ngày biên tập
# (chú thích template «06/12/2026», ngày duyệt, ngày thẩm định) và 17 vì số nằm TRONG DOI (`10.1681/ASN.0000001231`,
# `10.1212/01.wnl.0000285084…`). Cảnh báo kêu trên 100% tệp thì không còn phân biệt được tệp có PII thật (đúng lỗi BH08 — một bức
# tường vàng dạy người đọc bỏ qua). Nay: ngày chỉ tính khi NGAY TRƯỚC nó (≤ 60 ký tự) có ngữ cảnh định danh/ngày sinh; SĐT không
# tính khi dính liền ký tự định danh/DOI/URL (chữ, số, «.», «/», «-»). Email, CCCD/CMND/BHYT/mã BN/MRN giữ nguyên.
_NGU_CANH_NGAY_SINH = re.compile(
    r"(?:ngày\s*sinh|sinh\s*ngày|năm\s*sinh|\bNS\s*[:.]|\bDOB\b|date\s+of\s+birth|\bborn\b|họ\s*(?:và\s*)?tên|mã\s*BN)", re.I)
_NGAY_DMY = re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b")
_SDT_VN = re.compile(r"(?<![\w./-])0\d{9}\b")


def nghi_pii(html):
    """Danh sách chuỗi nghi PII (heuristic, chỉ để RÀ TAY) — ngày dd/mm/yyyy CHỈ khi có ngữ cảnh ngày sinh/định danh ngay trước."""
    pii = [m.group(0) for m in _NGAY_DMY.finditer(html)
           if _NGU_CANH_NGAY_SINH.search(html[max(0, m.start() - 60):m.start()])]
    pii += _SDT_VN.findall(html)                                      # SĐT VN (không tính số nằm trong DOI/URL)
    pii += re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", html)              # email
    pii += re.findall(r"\bCCCD|CMND|số\s*BHYT|mã\s*BN|MRN\b", html, re.I)
    return pii


def strict_source_checks(data_block, items, *, today=None):
    """Cổng nguồn nghiêm ngặt cho dashboard thật.

    Mục tiêu là giảm tối đa việc bác sĩ phải tự dò từng nguồn: dashboard phải khai báo
    chiến lược cập nhật, nguồn tìm kiếm và từng item phải đủ truy nguyên/chất lượng trước
    khi được phát hành. Cổng này không thay quyết định lâm sàng cuối cùng.
    """
    today = today or date.today()
    errors, warns, oks = [], [], []
    standards = object_after_key(data_block, "standards")
    # KHAI BÁO "CHƯA GHI NHẬN PROVENANCE" — thêm 14/08/2026.
    # 44/62 gói không có khối `standards`, rải đều từ 06→08/2026 (không có mốc ngày nào
    # để suy). Trước bản vá này chúng sinh 10 lỗi cứng GIỐNG HỆT một gói lẽ ra phải có
    # mà cố tình bỏ — tức cổng KHÔNG phân biệt được **chưa khai** với **có vấn đề**,
    # đúng lỗi BH08. Một bức tường 10 lỗi × 44 gói cũng dạy người đọc bỏ qua màu đỏ.
    # Nay: gói được phép khai THẲNG là provenance chưa từng ghi nhận. Đó là nói ra một
    # sự thật kiểm chứng được (file không có khối standards), KHÔNG phải bịa chiến lược
    # tìm kiếm — bịa provenance mới là thứ tuyệt đối cấm.
    # Đổi lại, cổng nói to rằng gói ấy KHÔNG tái lập và KHÔNG kiểm toán được.
    if standards and re.search(r"\bprovenanceUnknown\s*:\s*true\b", standards):
        ly_do = field(standards, "provenanceUnknownLyDo") or ""
        if not ly_do.strip():
            errors.append("Khai provenanceUnknown nhưng THIẾU `provenanceUnknownLyDo` — "
                          "phải nói rõ vì sao không ghi nhận được chiến lược tìm kiếm.")
        else:
            warns.append("PROVENANCE CHƯA GHI NHẬN (gói tự khai): không tái lập và không "
                         "kiểm toán được chiến lược tìm kiếm của gói này — %s. Đây là "
                         "'chưa biết', KHÔNG phải 'đã kiểm đủ'; gói mới BẮT BUỘC khai "
                         "DATA.standards đầy đủ." % ly_do[:120])
        # Vẫn chấm TIẾP mọi luật an toàn cấp item ở dưới (bài học 12/08) — chỉ bỏ phần
        # đòi từng trường của hợp đồng nguồn, vì gói đã khai là không có.
        bo_qua_truong = True
        standards = ""
    else:
        bo_qua_truong = False
    if not bo_qua_truong and not standards:
        errors.append("THIẾU DATA.standards — không có hợp đồng nguồn/độ mới/chuẩn thẩm định. "
                      "Gói cũ chưa từng ghi nhận provenance thì khai thẳng "
                      "`provenanceUnknown: true` + `provenanceUnknownLyDo` thay vì bịa.")
        # KHÔNG return sớm (sửa 12/08/2026). Bản cũ thoát ngay tại đây, nên với
        # dashboard thiếu khối siêu dữ liệu thì TOÀN BỘ luật an toàn cấp item —
        # `apply` trên gradeLevel yếu, `apply` chỉ dựa Consensus — KHÔNG BAO GIỜ
        # được chạy. Hậu quả là một ảo ảnh nguy hiểm: cổng báo đúng "1 lỗi cứng",
        # người đọc kết luận "chỉ thiếu siêu dữ liệu, nội dung lâm sàng không sai"
        # — trong khi cổng chưa hề đọc tới một item nào để có căn cứ nói vậy.
        # Kết luận sai đó đã bị ghi vào CLAUDE.md ngày 11/08 và lan sang cả cách
        # xuat_goi_cap_nhat.py phân loại "chỉ cảnh báo" vs "chặn xuất".
        # Nay: ghi nhận lỗi thiếu hợp đồng nguồn rồi CHẤM TIẾP, để luật an toàn
        # phủ mọi dashboard bất kể có khối standards hay không.
        standards = ""

    required_fields = {
        "frame": "khung câu hỏi",
        "sourceHierarchy": "thứ bậc nguồn",
        "reporting": "chuẩn báo cáo",
        "appraisal": "công cụ thẩm định",
        "currency": "ngày cập nhật/tìm kiếm",
        "safety": "an toàn",
        "vietnamFit": "tính phù hợp Việt Nam",
    }
    # Gói đã khai THẲNG là chưa từng ghi nhận provenance ⇒ không đòi từng trường nữa.
    # Đòi tiếp chỉ tạo 10 dòng đỏ lặp lại cùng một sự thật đã được nói ra ở trên.
    for key, label in ({} if bo_qua_truong else required_fields).items():
        if not field(standards, key):
            errors.append("DATA.standards thiếu %s (%s)." % (key, label))

    search_sources = array_field(standards, "searchSources")
    if not bo_qua_truong and len(search_sources) < 2:
        errors.append("DATA.standards.searchSources cần ≥2 nguồn tìm kiếm độc lập (vd PubMed + guideline/Cochrane/nhãn thuốc).")

    currency = field(standards, "currency") or field(data_block, "updated")
    currency_date = _parse_exact_date(currency) or _parse_exact_date(field(data_block, "updated"))
    if not currency_date:
        (warns if bo_qua_truong else errors).append(
            "Không thấy ngày tìm kiếm/cập nhật dạng YYYY-MM-DD trong DATA.standards.currency "
            "hoặc DATA.meta.updated.")
    else:
        age = (today - currency_date).days
        if age < 0:
            errors.append("Ngày tìm kiếm/cập nhật ở tương lai: %s." % currency_date.isoformat())
        elif age > STRICT_SOURCE_MAX_AGE_DAYS:
            errors.append(
                "Nguồn không còn đủ mới: ngày tìm kiếm/cập nhật %s đã %d ngày "
                "(ngưỡng strict %d ngày)." % (currency_date.isoformat(), age, STRICT_SOURCE_MAX_AGE_DAYS)
            )
        else:
            oks.append("Nguồn còn mới: ngày tìm kiếm/cập nhật %s (%d ngày)." % (currency_date.isoformat(), age))

    if not bo_qua_truong and "gates" not in standards:
        errors.append("DATA.standards thiếu gates[] — không có cổng liêm chính nguồn trước phát hành.")

    for ch in items:
        iid = field(ch, "id") or "(?)"
        design = field(ch, "design")
        grade = field(ch, "gradeLevel")
        dec = field(ch, "decision")
        source = field(ch, "source")
        org = field(ch, "org")
        date_version = field(ch, "dateVersion")
        grade_source = field(ch, "gradeSource")
        pmid = field(ch, "pmid")
        doi = field(ch, "doi")
        url = field(ch, "url")

        if not source:
            errors.append("[%s] thiếu source — không xác định được tài liệu gốc." % iid)
        if not org:
            warns.append("[%s] thiếu org — nên ghi tổ chức/tạp chí/hội chuyên môn phát hành." % iid)
        if not date_version:
            errors.append("[%s] thiếu dateVersion — không thể đánh giá phiên bản/độ mới của nguồn." % iid)
        if not design:
            errors.append("[%s] thiếu design — không thể phân tầng độ tin cậy nguồn." % iid)
        elif design_khong_nhan_dien(design):
            # Nghiêm ở chỗ có hậu quả: chỉ CHẶN khi item đang định 'apply'.
            if dec == "apply":
                errors.append("[%s] decision='apply' nhưng design=%r không thuộc họ nguồn nào "
                              "nhận diện được — ghi rõ loại nguồn (vd Guideline, RCT, Cohort, "
                              "Nhãn thuốc, Cảnh báo dược cảnh giác) hoặc hạ quyết định."
                              % (iid, design))
            else:
                warns.append("[%s] design=%r không thuộc họ nguồn nhận diện được — nên ghi rõ "
                             "loại nguồn để phân tầng được độ tin cậy." % (iid, design))
        if not grade_source:
            errors.append("[%s] thiếu gradeSource — không thấy phân hạng/nhận định nguyên bản của nguồn." % iid)
        if "references" not in ch:
            errors.append("[%s] thiếu references[] — strict-sources không cho phát hành." % iid)

        if dec == "apply" and grade in {"low", "vlow", "na"}:
            normative_basis = field(ch, "normativeBasis")
            duoc_mien, ly_do_thieu = normative_exemption(design, grade, normative_basis, grade_source)
            if duoc_mien:
                oks.append("[%s] 'apply' trên nguồn QUY PHẠM (%s, %s) — miễn luật gradeLevel, "
                           "đã khai tường minh và có phân hạng nguyên bản."
                           % (iid, design, normative_basis))
            elif ly_do_thieu:
                errors.append("[%s] decision='apply' nhưng gradeLevel=%r: %s." % (iid, grade, ly_do_thieu))
            else:
                errors.append("[%s] decision='apply' nhưng gradeLevel=%r — phải hạ xuống consider/notyet hoặc bổ sung nguồn mạnh hơn." % (iid, grade))
        # AI ĐÃ CHẤM MỨC NÀY? — thêm 14/08/2026.
        # Đo trên toàn kho: 530 item có `gradeLevel` khác 'na', trong đó **249 (47%)
        # KHÔNG truy được về một tổ chức nào đã chấm**; 128 mục lấy mô tả THIẾT KẾ
        # ("RCT đa trung tâm, mù đôi") làm lý do cho mức, và 18 mục tự khai thẳng
        # "nguồn không nêu GRADE" mà vẫn mang mức `mod`/`low`.
        # `gradeLevel` là thứ bác sĩ HÀNH ĐỘNG THEO, nên một mức không truy được nguồn
        # gây hại ở MỌI lần đọc — khác rút bài vốn hiếm.
        # KIỂM KHAI BÁO, KHÔNG DÒ TỪ KHOÁ: bản đo đầu tiên của chính luật này đã dò tên
        # tổ chức trong `gradeSource` và đếm nhầm 18 mục có tên tổ chức trong câu PHỦ
        # ĐỊNH ("CHƯA được AASLD đưa vào khuyến cáo") thành "đã có tổ chức chấm" — đúng
        # lỗi BH28. Nên đòi một trường RIÊNG `gradeBy`, giống cách `normativeBasis` làm.
        if grade and grade != "na" and not field(ch, "gradeBy"):
            thieu = ("[%s] gradeLevel=%r nhưng KHÔNG khai `gradeBy` — ai đã chấm mức này? "
                     "Khai tên tổ chức/hệ thống chấm (vd 'KDIGO 2024', 'Cochrane (GRADE)', "
                     "'EULAR LoE/SoR'). Mô tả thiết kế nghiên cứu KHÔNG phải phân hạng: "
                     "nguồn không chấm thì để gradeLevel='na'." % (iid, grade))
            # CẢNH BÁO, KHÔNG chặn — và đây là quyết định đã cân nhắc rồi SỬA LẠI.
            # Bản đầu của luật này chặn cứng mọi mục `apply` thiếu `gradeBy`: 256 mục
            # trên ~50 dashboard. Nhưng "chưa khai `gradeBy`" KHÔNG đồng nghĩa "mức sai"
            # — rất nhiều mục đã nêu hệ chấm ngay trong `gradeSource` (vd "khuyến cáo
            # COR I của AHA/ASA"), chỉ là chưa tách ra trường riêng. Chặn cứng ở đây
            # chính là biến CHƯA BIẾT thành CÓ VẤN ĐỀ (BH08), và một bức tường đỏ như
            # vậy sẽ bị vô hiệu hoá bằng cách bỏ qua — mất luôn cả cảnh báo thật.
            # Nhóm THỰC SỰ tự mâu thuẫn (gradeSource tự khai "nguồn không phân hạng" mà
            # vẫn mang mức) đã được đưa về `na` ngày 14/08 — đó mới là phần chặn được.
            # Chuyển thành lỗi cứng khi `tools/kiem_phan_hang.py` về 0.
            warns.append(thieu)
        if dec == "apply" and la_consensus(design):
            errors.append("[%s] decision='apply' chỉ dựa Consensus (design=%r, họ đồng thuận) — cần "
                          "guideline/SR-MA/RCT hoặc hạ quyết định." % (iid, design))
        # TẦNG TOÀN VĂN (PHA 4 LÔ D, 15/08/2026): thẩm định trên abstract KHÔNG
        # ngang thẩm định đầy đủ. Item tự khai `appraisalCompleteness:'partial'`
        # (chưa đọc toàn văn) thì bị CHẶN khỏi mức 'apply' — tối đa 'consider'.
        # CHỈ chặn khi khai TƯỜNG MINH 'partial'; trường VẮNG MẶT thì không suy
        # đoán (BH08 — «chưa khai» ≠ «một phần»; kho cũ chưa có trường này).
        ac = field(ch, "appraisalCompleteness")
        if dec == "apply" and ac == "partial":
            errors.append("[%s] decision='apply' nhưng appraisalCompleteness='partial' "
                          "(thẩm định CHƯA có toàn văn) — hạ xuống consider, hoặc đọc "
                          "toàn văn hợp pháp (PMC OA/Europe PMC/bản công khai của tổ "
                          "chức) rồi đổi thành 'full'." % iid)
        elif ac == "partial":
            warns.append("[%s] thẩm định MỘT PHẦN (chưa toàn văn) — nhãn này phải hiện "
                         "trên bản đọc, không giấu trong metadata." % iid)
        if dec == "apply" and not (pmid or doi) and url:
            warns.append("[%s] 'apply' chỉ có URL, không có PMID/DOI — chỉ chấp nhận nếu là guideline/label chính thức và đã ghi rõ trong standards.gates." % iid)

    oks.append("Strict source gate đã rà DATA.standards và %d item." % len(items))
    return errors, warns, oks


# SỔ CẠNH DASHBOARD — một nguồn cho cả bản sao trong hub (30/11/2026). Mọi sổ của cổng (miễn trừ rút bài, bằng chứng mở bằng
# trình duyệt, sổ nợ, kho `toan_van_oa/`) nằm cạnh dashboard ở `EBM-Dashboards/`. `EBM_MASTER/tools/sync_all.py` chép DASHBOARD
# sang `EBM_MASTER/WEB_DASHBOARDS/` nhưng KHÔNG chép sổ — đo 30/11: 4 bản sao TienLuongSuyTim trùng từng byte với bản gốc ĐẠT
# lại FAIL ở hub vì cổng không thấy `rut-bai-da-xem-xet.json` bác sĩ đã ký ⇒ phán quyết phụ thuộc chỗ đặt tệp. Không chép sổ sang
# hub (hai bản chữ ký sẽ trôi lệch): bản sao hub thiếu sổ cạnh nó thì đọc sổ của `EBM-Dashboards/` cùng gốc. Chỉ đúng bố cục hub
# `<gốc>/EBM_MASTER/WEB_DASHBOARDS/`; thư mục khác (fixture, bản sao trần) giữ hành vi cũ — vắng sổ là vắng.
def _tep_canh(duong_dashboard, ten):
    """Đường dẫn sổ/kho ``ten`` dùng cho ``duong_dashboard``: cạnh dashboard; bản sao hub thiếu thì lấy của EBM-Dashboards."""
    thu_muc = Path(duong_dashboard).resolve().parent
    tep = thu_muc / ten
    if tep.exists():
        return tep
    if thu_muc.name == "WEB_DASHBOARDS" and thu_muc.parent.name == "EBM_MASTER":
        nguon = thu_muc.parent.parent / "EBM-Dashboards" / ten
        if nguon.exists():
            return nguon
    return tep


# BẢO ĐẢM ĐỌC TOÀN VĂN (04/10/2026 — bác sĩ: «Hãy xây dựng đảm bảo việc đọc toàn văn cho tôi»). Luật «appraisalCompleteness»
# ở strict_source_checks chỉ chặn khi mục TỰ KHAI 'partial' — đo 04/10: 27 mục apply (20 PMID) không có toàn văn trong kho vẫn
# qua cổng vì không khai (hệ thống DẶN nhưng không KIỂM). Nay cổng ĐO thẳng kho `toan_van_oa/` cạnh dashboard, cùng định nghĩa
# với `tools/doc_toan_van_co_nguoi.bao_phu_cuc_bo`: ĐÃ ĐỌC = toàn văn máy đọc (XML JATS · `_UPW` thật — loại trang giới thiệu kho
# lưu trữ · `_WTDM` · `_CHR` — HTML cũng qua cổng nội dung) · hồ sơ làn trình duyệt `trinh_duyet/PMID-<n>.json` · «bác sĩ đã đọc trực tiếp»
# (`trinh_duyet/bac-si-da-doc.jsonl`). BÁNH CÓC: mục apply CHƯA ĐỌC ⇒ LỖI (chặn); riêng mục có trong SỔ NỢ
# (`no-toan-van-apply.json` cạnh dashboard, lập một lần bằng tools/so_toan_van.py với nguyên văn lời bác sĩ) ⇒ cảnh báo tới «han»,
# quá hạn ⇒ lỗi. Sổ hỏng ⇒ coi như vắng (fail-closed). Không thấy kho ⇒ ⚪ không đo (fixture, bản sao trần).
_DAU_TRANG_GIOI_THIEU_KHO = ("Fingerprint", "Access to Document", "Link to publication", "Research output",
                             "Accéder au contenu principal")
_DE_MUC_IMRAD = ("Methods", "Results", "Discussion", "Introduction", "METHODS", "RESULTS", "DISCUSSION", "INTRODUCTION")
TEN_SO_NO_TOAN_VAN = "no-toan-van-apply.json"
# TÊN TỆP HỢP LỆ trong kho (TT-01, 15/10/2026) — CHỈ tên khớp NGUYÊN mẫu của các bộ ghi: `_PMC<n>.xml` · `_UPW.pdf|html` ·
# `_WTDM.pdf` · `_CHR.pdf|html`. Tệp tạm `.tam-<pid>` của lượt ghi hỏng, bản `.cu`, `_MCP.md`… KHÔNG tính (trước đó glob
# `_CHR.*` khớp cả `PMID-<n>_CHR.pdf.tam-<pid>` ⇒ cổng tính «đã đọc» một tệp mà công cụ báo ghi hỏng). Trùng byte mẫu
# `TEN_TEP_TOAN_VAN` của tools/doc_toan_van_co_nguoi.py (có test chốt).
_TEN_TEP_TOAN_VAN = re.compile(r"PMID-(\d{1,9})_(PMC\d+\.xml|UPW\.(?:pdf|html)|WTDM\.pdf|CHR\.(?:pdf|html))")


# CẤU TRÚC ĐỀ MỤC (15/10/2026 — sự cố `audit/nhat-ky/2026-10-15-cong-toan-van-tuong-phi-dai.md`): bản sao CÙNG luật với
# `gom_toan_van_dashboard.la_toan_van_html` (test `tools/test_cong_toan_van_tuong_phi_20261015.py` khoá hai bản ra cùng kết luận).
# Trước đó MỌI trang ≥ 6000 từ là «toàn văn», trước cả khi xét dấu nào ⇒ trang Nature KHÔNG có quyền (PMID 27811932: Key Points ·
# Abstract · «Access options», thân bài ~575 từ) qua cổng nhờ danh mục tham khảo dài. Nay mọi ngưỡng tính trên THÂN BÀI (bỏ khối
# hậu bài References/Author information/…); đề mục tường phí (thẻ h1–h6) mà thân bài không có cấu trúc toàn văn ⇒ KHÔNG; nhóm
# IMRaD nhận đồng nghĩa (Background · Interpretation/Comment/Conclusions) khi là thẻ đề mục NGOÀI khối tóm tắt.
_LA_HTML_KHO = re.compile(r"<\s*(?:html|body|article|section|main|div|p|h[1-6])\b", re.I)
_THE_DE_MUC_KHO = re.compile(r"<(h[1-6])\b[^>]*>(.*?)</\1\s*>", re.S | re.I)
# ĐỀ MỤC DẠNG DIV (13/12/2026 — `audit/nhat-ky/2026-12-13-cong-toan-van-de-muc-div-jama.md`): bản sao CÙNG luật với
# `gom_toan_van_dashboard.chuan_hoa_de_muc_div` (test `tools/test_cong_toan_van_de_muc_div_jama_20261213.py` khoá hai bản ra cùng kết
# luận). JAMA/Silverchair đặt đề mục trong `<div class="h3 cb section-type-section">…<div class="heading-text">…</div>` — không thẻ h1–h6.
# HẸP: khối bọc phải có ĐỦ lớp `hN` và lớp `section-type-*`; đề mục là khối `heading-text` đầu tiên sau nó (không div lồng, ≤ 3000 ký
# tự, trước khối bọc kế tiếp). `div.h3` trơn không phải đề mục.
_KHOI_BOC_DE_MUC_DIV_KHO = re.compile(r"""<div\b[^>]*?\bclass\s*=\s*["']([^"']*)["'][^>]*>""", re.I)
_CHU_DE_MUC_DIV_KHO = re.compile(
    r"""<div\b[^>]*?\bclass\s*=\s*["'][^"']*\bheading-text\b[^"']*["'][^>]*>((?:(?!<div\b).)*?)</div\s*>""", re.S | re.I)


def _chuan_hoa_de_muc_div_kho(html):
    """Đề mục div JAMA/Silverchair ⇒ thẻ `<hN>` (cùng thuật toán `gom_toan_van_dashboard.chuan_hoa_de_muc_div`)."""
    boc = []
    for m in _KHOI_BOC_DE_MUC_DIV_KHO.finditer(html):
        lop = m.group(1).split()
        cap = [t.lower() for t in lop if re.fullmatch(r"h[1-6]", t, re.I)]
        if cap and any(t.lower().startswith("section-type-") for t in lop):
            boc.append((m.start(), m.end(), cap[0]))
    ra, vi_tri = [], 0
    for i, (_dau, cuoi, cap) in enumerate(boc):
        het = min(boc[i + 1][0] if i + 1 < len(boc) else len(html), cuoi + 3000)
        c = _CHU_DE_MUC_DIV_KHO.search(html, cuoi, het)
        if not c or c.start() < vi_tri:
            continue
        ra += [html[vi_tri:c.start()], "<%s>%s</%s>" % (cap, c.group(1), cap)]
        vi_tri = c.end()
    ra.append(html[vi_tri:])
    return "".join(ra)


def _mau_de_muc_kho(*cum):
    return re.compile(r"(?:(?:\d+(?:\.\d+)*|[IVXivx]+)[.):]?\s+)?(?:" + "|".join(cum) + r")(?:\s*\(\d+\))?\s*[:.]?", re.I)


_DE_MUC_TUONG_PHI_KHO = _mau_de_muc_kho(
    r"access options", r"buy (?:this )?article(?: pdf)?", r"rent or buy(?: this article)?", r"purchase (?:this )?(?:pdf|article)",
    r"purchase access", r"get access(?: to (?:this|the full) article)?", r"access through your institution")
_DE_MUC_HAU_BAI_KHO = _mau_de_muc_kho(
    r"references?(?: and notes)?", r"notes and references", r"reference list", r"bibliography", r"literature cited", r"works cited",
    r"cited literature", r"tài liệu tham khảo", r"author information", r"article information", r"authors? and affiliations",
    r"acknowledge?ments?", r"footnotes", r"ethics declarations", r"additional information", r"rights and permissions",
    r"about this article", r"cite this article", r"share this article", r"this article is cited by", r"cited by", r"citing articles",
    r"similar content being viewed by others", r"related articles", r"recommended articles")
_DE_MUC_TOM_TAT_KHO = _mau_de_muc_kho(r"abstract", r"structured abstract", r"summary", r"key points", r"highlights",
                                      r"graphical abstract")
_NHOM_IMRAD_KHO = (
    ("mo_bai", _mau_de_muc_kho(r"introduction", r"background")),
    ("phuong_phap", _mau_de_muc_kho(r"methods?", r"(?:materials?|patients?|subjects|participants) and methods?", r"methodology",
                                    r"study design(?: and (?:setting|participants|methods?))?")),
    ("ket_qua", _mau_de_muc_kho(r"results?", r"results and discussion", r"findings")),
    ("ban_luan", _mau_de_muc_kho(r"discussion", r"results and discussion", r"interpretation", r"comments?", r"conclusions?",
                                 r"general discussion")),
)
_NHOM_TU_KHOA_CU_KHO = {"Introduction": "mo_bai", "Methods": "phuong_phap", "Results": "ket_qua", "Discussion": "ban_luan"}

# CHỮ CJK (13/12/2026 — `audit/nhat-ky/2026-12-13-cong-toan-van-cjk.md`): bản sao CÙNG luật với `gom_toan_van_dashboard.dem_tu` +
# `NHOM_IMRAD_CJK` / `DE_MUC_HAU_BAI_CJK` / `DE_MUC_TOM_TAT_CJK` (test `tools/test_cong_toan_van_cjk_20261213.py` khoá hai bản ra cùng
# kết luận). Toàn văn tiếng Trung PMID 35435192 bị loại vì chữ Hán không có khoảng trắng (`len(x.split())` đếm cả câu là một từ) và
# đề mục IMRaD chỉ có tiếng Anh. Mọi chỗ đếm từ dùng `_dem_tu_kho` = token khoảng trắng phần không CJK + số ký tự CJK // 2 (ước bảo
# thủ); đề mục IMRaD tiếng Trung chỉ tính khi là THẺ đề mục; «参考文献» là hậu bài, «摘要» là tóm tắt. Ngưỡng không đổi.
_KY_TU_CJK_KHO = re.compile(r"[\u1100-\u11ff\u3040-\u309f\u30a0-\u30ff\u3130-\u318f\u31f0-\u31ff\u3400-\u4dbf\u4e00-\u9fff"
                            r"\uac00-\ud7af\uf900-\ufaff\uff66-\uff9f\U00020000-\U000323af]")
_DAU_CAU_CJK_KHO = re.compile(r"[\u3000-\u303f\uff01-\uff0f\uff1a-\uff20\uff3b-\uff40\uff5b-\uff65]")


def _dem_tu_kho(vb):
    """Số từ tương đương (cùng thuật toán `gom_toan_van_dashboard.dem_tu`); không có ký tự CJK ⇒ đúng bằng `len(vb.split())`."""
    so_cjk = len(_KY_TU_CJK_KHO.findall(vb))
    if not so_cjk:
        return len(vb.split())
    return len(_DAU_CAU_CJK_KHO.sub(" ", _KY_TU_CJK_KHO.sub(" ", vb)).split()) + so_cjk // 2


def _mau_de_muc_cjk_kho(*cum):
    return re.compile(r"(?:(?:\d+(?:\.\d+)*|[IVXivx]+)[.):．、：]?\s*|[一二三四五六七八九十]+\s*[、.．]\s*)?(?:" + "|".join(cum)
                      + r")(?:\s*[(（]\d+[)）])?\s*[:.：。]?", re.I)


_NHOM_IMRAD_CJK_KHO = (
    ("mo_bai", _mau_de_muc_cjk_kho(r"引言", r"前言", r"背景")),
    ("phuong_phap", _mau_de_muc_cjk_kho(r"(?:资料|資料|材料|对象|對象)[与與和]方法", r"方法")),
    ("ket_qua", _mau_de_muc_cjk_kho(r"结果", r"結果")),
    ("ban_luan", _mau_de_muc_cjk_kho(r"讨论", r"討論")),
)
_DE_MUC_HAU_BAI_CJK_KHO = _mau_de_muc_cjk_kho(r"参考文献", r"參考文獻")
_DE_MUC_TOM_TAT_CJK_KHO = _mau_de_muc_cjk_kho(r"摘要", r"中文摘要", r"英文摘要")


def _chu_tho_kho(vb):
    import html as _h
    vb = re.sub(r"<script.*?</script>|<style.*?</style>", " ", vb, flags=re.S | re.I)
    return re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", " ", vb)))


def _phan_tich_than_bai_kho(html):
    """(chữ thân bài, có đề mục tường phí?, tập nhóm IMRaD theo thẻ, số mục nội dung) — cùng thuật toán `phan_tich_trang_html`."""
    html = _chuan_hoa_de_muc_div_kho(re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", html, flags=re.S | re.I))
    than, tuong_phi, nhom = [], False, set()
    vi_tri, cap_bo, cap_tom_tat, so_muc, muc_cho = 0, None, None, 0, False
    for m in _THE_DE_MUC_KHO.finditer(html):
        doan = html[vi_tri:m.start()]
        if muc_cho and _dem_tu_kho(_chu_tho_kho(doan)) >= 40:
            so_muc += 1
        muc_cho = False
        if cap_bo is None:
            than.append(doan)
        vi_tri = m.end()
        chu = _chu_tho_kho(m.group(2)).strip()
        if not chu:
            continue
        cap = int(m.group(1)[1])
        if _DE_MUC_TUONG_PHI_KHO.fullmatch(chu):
            tuong_phi = True
        if cap_bo is not None and cap > cap_bo:
            continue
        cap_bo = None
        if cap_tom_tat is not None and cap <= cap_tom_tat:
            cap_tom_tat = None
        if _DE_MUC_HAU_BAI_KHO.fullmatch(chu) or _DE_MUC_HAU_BAI_CJK_KHO.fullmatch(chu):
            cap_bo = cap
            continue
        than.append(" %s " % chu)
        if cap_tom_tat is not None:
            continue
        if _DE_MUC_TOM_TAT_KHO.fullmatch(chu) or _DE_MUC_TOM_TAT_CJK_KHO.fullmatch(chu):
            cap_tom_tat = cap
            continue
        if not _DE_MUC_TUONG_PHI_KHO.fullmatch(chu):
            muc_cho = True
        nhom.update(ten for ten, mau in _NHOM_IMRAD_KHO + _NHOM_IMRAD_CJK_KHO if mau.fullmatch(chu))
    if muc_cho and _dem_tu_kho(_chu_tho_kho(html[vi_tri:])) >= 40:
        so_muc += 1
    if cap_bo is None:
        than.append(html[vi_tri:])
    return _chu_tho_kho(" ".join(than)), tuong_phi, nhom, so_muc


# TÓM LƯỢC GUIDELINE (13/12/2026 — sự cố `audit/nhat-ky/2026-12-13-cong-toan-van-loai-nham-tom-luoc-guideline.md`): bản sao CÙNG
# luật với `gom_toan_van_dashboard.loai_tom_luoc_guideline` + `doc_dau_loai_bai` (test
# `tools/test_cong_toan_van_tom_luoc_guideline_20261213.py` khoá hai bản ra cùng kết luận). Tệp `_CHR.html` mang dấu loại bài do
# `phien_uy_quyen_chrome.py --nhan` nhúng sau khi tra PubMed (pubtype Practice Guideline/Guideline/Consensus Development
# Conference, hoặc tiêu đề mang dấu thể loại) ⇒ thân bài ≥ 2500 từ + ≥ 3 mục nội dung là toàn văn. Dấu chỉ có hiệu lực khi tệp
# mang dấu phiên CÙNG PMID; tường phí và trang giới thiệu kho vẫn chặn trước.
_LOAI_BAI_GUIDELINE_KHO = frozenset({"practice guideline", "guideline", "consensus development conference",
                                     "consensus development conference, nih"})
_TIEU_DE_GUIDELINE_KHO = re.compile(
    r"\b(?:synopsis|(?:clinical\s+)?practice\s+guidelines?|guidelines?\s+(?:update|summary|synopsis)|scientific\s+statement"
    r"|consensus\s+(?:statement|report|recommendations?|guidelines?|document)|expert\s+consensus|position\s+(?:statement|paper)"
    r"|best\s+practice\s+advice)\b", re.I)
_DAU_PHIEN_KHO = re.compile(r"<!--\s*ebm-phien:[0-9A-Za-z_-]+\s+pmid:(\d{1,9})\b[^>]*?-->")
_DAU_LOAI_BAI_KHO = re.compile(r"<!--\s*ebm-loai-bai\s+(\{.*?\})\s*-->", re.S)


def _la_tom_luoc_guideline_kho(vb):
    """Dấu loại bài ở đầu tệp phiên Chrome (CÙNG PMID với dấu phiên) nói đây là guideline/tóm lược/tuyên bố/đồng thuận."""
    dau = vb[:4000]
    mp, ml = _DAU_PHIEN_KHO.search(dau), _DAU_LOAI_BAI_KHO.search(dau)
    if not mp or not ml:
        return False
    try:
        d = json.loads(ml.group(1))
    except ValueError:
        return False
    if not isinstance(d, dict) or str(d.get("pmid")) != mp.group(1) or not isinstance(d.get("pubtype"), list):
        return False
    if any(isinstance(x, str) and x.strip().lower() in _LOAI_BAI_GUIDELINE_KHO for x in d["pubtype"]):
        return True
    return bool(isinstance(d.get("tieu_de"), str) and _TIEU_DE_GUIDELINE_KHO.search(d["tieu_de"]))


def _la_toan_van_kho(vb):
    """Văn bản NGUYÊN VĂN HTML có phải TOÀN VĂN (cùng thứ tự luật `gom_toan_van_dashboard.la_toan_van_html`)."""
    if not _LA_HTML_KHO.search(vb):
        so_tu = _dem_tu_kho(vb)
        if so_tu >= 6000:
            return True
        if any(k in vb for k in _DAU_TRANG_GIOI_THIEU_KHO):
            return False
        return so_tu >= 2500 and sum(1 for k in _DE_MUC_IMRAD if k in vb) >= 3
    than, tuong_phi, nhom_the, muc = _phan_tich_than_bai_kho(vb)
    so_tu = _dem_tu_kho(than)
    imrad_the = len(nhom_the) >= 3 and so_tu >= 2500
    imrad_ngan = len(nhom_the) >= 3 and so_tu >= 1500 and muc >= 5
    tong_quan = so_tu >= 2500 and muc >= 8
    if tuong_phi and not (imrad_the or imrad_ngan or tong_quan):
        return False
    if so_tu >= 6000:
        return True
    if any(k in _chu_tho_kho(vb) for k in _DAU_TRANG_GIOI_THIEU_KHO):
        return False
    nhom = nhom_the | {n for k, n in _NHOM_TU_KHOA_CU_KHO.items() if k in than or k.upper() in than}
    if (so_tu >= 2500 and len(nhom) >= 3) or imrad_ngan or tong_quan:
        return True
    return so_tu >= 2500 and muc >= 3 and _la_tom_luoc_guideline_kho(vb)


def _html_la_toan_van(duong):
    """Bản HTML trong kho (`_UPW.html`, và từ 15/10/2026 cả `_CHR.html` — TT-04) có phải TOÀN VĂN không — cùng luật
    `gom_toan_van_dashboard.la_toan_van_html` (BH160; đọc cấu trúc đề mục từ 15/10/2026). Không đọc được tệp ⇒ False."""
    try:
        vb = Path(duong).read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return False
    return _la_toan_van_kho(vb)


# 08/12/2026 — chữ giữ chỗ của lệnh mẫu KHÔNG phải lời bác sĩ. Sự cố: bác sĩ bấm Run nguyên lệnh mẫu
# `--bac-si-da-doc 40905426 --ghi-chu "<kết luận của bác sĩ>" --ghi` ⇒ sổ ghi chữ giữ chỗ, thẻ thành «đã đọc trực tiếp».
# CÙNG khuôn với `tools/doc_toan_van_co_nguoi.py::_GIU_CHO` (test chốt hai bộ khuôn bằng nhau); không bắt toán tử quanh số
# («eGFR <30») hay token kỹ thuật («/html/<doi>», «<article>») — đo trên sổ thật. Nhật ký:
# audit/nhat-ky/2026-12-08-chu-giu-cho-lenh-mau-lot-so-loi-bac-si.md
_GIU_CHO_LOI_BS = (re.compile(r"^\s*<[^<>]+>\s*$"), re.compile(r"<\s*[^\W\d_][^<>]*\s[^<>]*>"),
                   re.compile(r"^\s*(?:…|\.{3})\s*$"), re.compile(r"\[\s*CẦN\b", re.I))


def la_chu_giu_cho(s):
    """True khi chuỗi còn chữ giữ chỗ của lệnh mẫu («<…>», «…», [CẦN …]) — dòng sổ mang nó KHÔNG phải lời bác sĩ."""
    return any(p.search(str(s or "")) for p in _GIU_CHO_LOI_BS)


def _bac_si_da_doc_kho(kho):
    """PMID có trong sổ «bác sĩ đã đọc trực tiếp» (dòng hỏng bỏ qua; dòng `ghi_chu` còn chữ giữ chỗ KHÔNG tính)."""
    tep = Path(kho) / "trinh_duyet" / "bac-si-da-doc.jsonl"
    ra = set()
    try:
        dong_tep = tep.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ra
    for dong in dong_tep:
        try:
            d = json.loads(dong)
            if la_chu_giu_cho(d.get("ghi_chu")):
                continue
            ra.add(str(d["pmid"]))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return ra


def co_toan_van_trong_kho(pmid, kho, bac_si_da_doc=None):
    """PMID ĐÃ ĐỌC toàn văn theo kho (định nghĩa trùng `bao_phu_cuc_bo`): tệp tên hợp lệ (TT-01) — HTML (`_UPW`, `_CHR`) phải qua
    cổng nội dung toàn văn (BH160, TT-04) —, hồ sơ làn trình duyệt, hoặc «bác sĩ đã đọc trực tiếp»."""
    kho = Path(kho)
    for q in sorted(kho.glob("PMID-%s_*" % pmid)):
        m = _TEN_TEP_TOAN_VAN.fullmatch(q.name)
        if not m or m.group(1) != str(pmid) or not q.is_file():
            continue
        if q.suffix != ".html" or _html_la_toan_van(q):
            return True
    if (kho / "trinh_duyet" / ("PMID-%s.json" % pmid)).exists():
        return True
    return str(pmid) in (bac_si_da_doc if bac_si_da_doc is not None else _bac_si_da_doc_kho(kho))


def doc_so_no_toan_van(duong_so):
    """(hạn: date | None, tập khoá (dashboard, item, pmid), cảnh báo | None). Vắng ⇒ (None, ∅, None); hỏng ⇒ coi như vắng."""
    p = Path(duong_so)
    if not p.exists():
        return None, set(), None
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        han = date.fromisoformat(d["han"])
        khoa = {(str(x.get("dashboard")), str(x.get("item")), str(x.get("pmid"))) for x in d["muc"] if isinstance(x, dict)}
        return han, khoa, None
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None, set(), "sổ nợ toàn văn %s KHÔNG đọc được (%s) — coi như không có sổ: mọi mục apply chưa đọc đều bị chặn" % (
            p.name, type(e).__name__)


def kiem_toan_van_apply(items, kho, errors, warns, oks, *, ten_dashboard="", duong_so_no=None, hom_nay=None):
    """BẢO ĐẢM ĐỌC TOÀN VĂN cho mục decision='apply' có PMID chính (xem khối chú thích phía trên)."""
    kho = Path(kho)
    if not kho.is_dir():
        oks.append("⚪ Không thấy kho toàn văn cạnh dashboard (%s) — CHƯA đo bảo đảm đọc toàn văn (không phải đạt)." % kho.name)
        return
    hom_nay = hom_nay or date.today()
    han, khoa_no, loi_so = doc_so_no_toan_van(duong_so_no or (kho.parent / TEN_SO_NO_TOAN_VAN))
    if loi_so:
        warns.append(loi_so)
    bsd = _bac_si_da_doc_kho(kho)
    tong = da_doc = 0
    for ch in items:
        if field(ch, "decision") != "apply":
            continue
        pmid = (field(ch, "pmid") or "").strip()
        if not PMID_RE.match(pmid):
            continue
        tong += 1
        if co_toan_van_trong_kho(pmid, kho, bsd):
            da_doc += 1
            continue
        iid = field(ch, "id") or "(?)"
        cach = ("đọc toàn văn hợp lệ (tools/gom_toan_van_dashboard.py · làn trình duyệt tools/doc_toan_van_co_nguoi.py --pmid %s), "
                "hoặc bác sĩ đã tự đọc thì `doc_toan_van_co_nguoi.py --bac-si-da-doc %s --ghi-chu \"<kết luận>\" --ghi`, "
                "hoặc bác sĩ hạ xuống consider" % (pmid, pmid))
        if (ten_dashboard, iid, pmid) in khoa_no and han and hom_nay <= han:
            warns.append("[%s] NỢ TOÀN VĂN: decision='apply' nhưng PMID %s CHƯA được đọc toàn văn — hạn %s (còn %d ngày; quá hạn "
                         "cổng CHẶN). Trả nợ: %s." % (iid, pmid, han.isoformat(), (han - hom_nay).days, cach))
        else:
            ly_do = ("NỢ QUÁ HẠN %s" % han.isoformat()) if (ten_dashboard, iid, pmid) in khoa_no else "mục KHÔNG có trong sổ nợ"
            errors.append("[%s] decision='apply' nhưng PMID %s CHƯA được đọc toàn văn (%s) — BẢO ĐẢM ĐỌC TOÀN VĂN chặn: %s."
                          % (iid, pmid, ly_do, cach))
    if tong:
        oks.append("Bảo đảm đọc toàn văn: %d/%d mục apply (PMID chính) đã đọc toàn văn." % (da_doc, tong))



# ── BẢO ĐẢM ĐỌC NGUỒN CHÍNH THỨC — mục apply KHÔNG có PMID (20/11/2026) ─────────────────────────────────────────────────────
# Bác sĩ (20/11/2026, «Làm 2,3,6» — mục 2: mở rộng bảo đảm toàn văn sang mục không PMID). Đo 20/11: 164/843 mục «Áp dụng
# ngay» ở bản PASS mới nhất mỗi chủ đề KHÔNG có PMID — phần lớn là trang chính thức (FDA/MHRA Drug Safety, trang guideline)
# chỉ có `url`, vài mục chỉ có `doi`. `kiem_toan_van_apply` bỏ qua cả nhóm này ⇒ chính những khuyến cáo bác sĩ áp dụng mà máy
# chưa từng chứng minh đã đọc nguồn gốc. Khoá nguồn = `doi:<doi chữ thường>` hoặc `url:<scheme>://<host>/<path>[?query đã sắp]`
# (bỏ fragment, tham số utm_*, dấu / cuối của path). BẰNG CHỨNG (một trong): hồ sơ `toan_van_oa/nguon_chinh_thuc/*.json` (máy tải trọn trang hoặc làn trình
# duyệt thật — `tools/doc_nguon_chinh_thuc.py`) hoặc dòng `nguon` trong sổ «bác sĩ đã đọc» (`trinh_duyet/bac-si-da-doc.jsonl`).
# MỨC: CHẶN (20/11/2026 — bác sĩ «Hoàn thiện tất cả vấn đề trên», chọn «Chặn, có sổ nợ»; trước đó chỉ cảnh báo). BÁNH CÓC như
# nhóm PMID (BH161): mục apply không PMID mà nguồn chưa có bằng chứng đã đọc ⇒ LỖI; riêng mục ĐÃ TỒN lúc chuyển sang chặn nằm
# trong SỔ NỢ `no-nguon-chinh-thuc-apply.json` cạnh dashboard (khoá = dashboard + item + KHOÁ NGUỒN — đổi URL/DOI là nguồn MỚI,
# không còn được nợ), lập một lần bằng `tools/doc_nguon_chinh_thuc.py so-no --tao` với nguyên văn lời bác sĩ ⇒ cảnh báo tới
# «han», quá hạn ⇒ lỗi. Sổ hỏng ⇒ coi như vắng (fail-closed). Mục apply không PMID mà không có cả DOI lẫn URL hợp lệ ⇒ lỗi
# (không truy nguyên được nguồn thì không chứng minh được đã đọc).
THU_MUC_NGUON_CHINH_THUC = "nguon_chinh_thuc"
TEN_SO_NO_NGUON = "no-nguon-chinh-thuc-apply.json"
SO_KY_TU_TOI_THIEU_NGUON = 1500
_CACH_DOC_NGUON = ("may_tai", "trinh_duyet")


def khoa_nguon_chinh_thuc(doi, url):
    """`doi:<doi>` | `url:<scheme>://<host><path>` | None — cùng một nguồn ra cùng một khoá dù viết khác nhau."""
    d = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", (doi or "").strip(), flags=re.I).strip()
    if re.match(r"^10\.\d{4,9}/\S+$", d):
        return "doi:" + d.lower()
    u = (url or "").strip()
    if re.match(r"^https?://[^/\s]+", u, re.I):
        sp = urllib.parse.urlsplit(u)
        # GIỮ query (openFDA `?search=…`, DailyMed `?setid=…` chính là định danh nhãn thuốc — bỏ đi thì 224 mục openFDA gộp
        # thành MỘT nguồn), sắp theo khoá; chỉ bỏ tham số theo dõi utm_* và fragment.
        q = sorted((k, v) for k, v in urllib.parse.parse_qsl(sp.query, keep_blank_values=True)
                   if not k.lower().startswith("utm_"))
        return "url:%s://%s%s%s" % (sp.scheme.lower(), sp.netloc.lower(), sp.path.rstrip("/") or "/",
                                    ("?" + urllib.parse.urlencode(q)) if q else "")
    return None


def bang_chung_nguon_chinh_thuc(kho):
    """Tập khoá nguồn chính thức CÓ bằng chứng đã đọc. Hồ sơ hợp lệ: JSON có `khoa` đúng khuôn, `cach` ∈ _CACH_DOC_NGUON,
    `so_ky_tu` ≥ SO_KY_TU_TOI_THIEU_NGUON, `sha256` 64 hex — thiếu/sai một trường ⇒ không tính (không đoán). Cộng dòng
    `nguon` của sổ «bác sĩ đã đọc» (dòng hỏng hoặc `ghi_chu` còn chữ giữ chỗ bỏ qua)."""
    kho = Path(kho)
    ra = set()
    for q in sorted((kho / THU_MUC_NGUON_CHINH_THUC).glob("*.json")):
        try:
            hs = json.loads(q.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(hs, dict):
            continue
        k = str(hs.get("khoa") or "")
        so = hs.get("so_ky_tu")
        if (re.match(r"^(?:doi:10\.|url:https?://)", k) and hs.get("cach") in _CACH_DOC_NGUON
                and isinstance(so, int) and so >= SO_KY_TU_TOI_THIEU_NGUON
                and re.fullmatch(r"[0-9a-f]{64}", str(hs.get("sha256") or ""))):
            ra.add(k)
    try:
        dong_tep = (kho / "trinh_duyet" / "bac-si-da-doc.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        dong_tep = []
    for dong in dong_tep:
        try:
            d = json.loads(dong)
            k = d.get("nguon")
            giu_cho = la_chu_giu_cho(d.get("ghi_chu"))
        except (ValueError, AttributeError):
            continue
        if not giu_cho and isinstance(k, str) and re.match(r"^(?:doi:10\.|url:https?://)", k):
            ra.add(k)
    return ra


def doc_so_no_nguon(duong_so):
    """(hạn: date | None, tập khoá (dashboard, item, khoá nguồn), cảnh báo | None). Vắng ⇒ (None, ∅, None); hỏng ⇒ coi như
    vắng (fail-closed: mọi mục apply không PMID chưa đọc đều bị chặn)."""
    p = Path(duong_so)
    if not p.exists():
        return None, set(), None
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        han = date.fromisoformat(d["han"])
        khoa = {(str(x.get("dashboard")), str(x.get("item")), str(x.get("khoa"))) for x in d["muc"] if isinstance(x, dict)}
        return han, khoa, None
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return None, set(), ("sổ nợ nguồn chính thức %s KHÔNG đọc được (%s) — coi như không có sổ: mọi mục apply không PMID "
                             "chưa đọc đều bị chặn" % (p.name, type(e).__name__))


def kiem_doc_nguon_chinh_thuc_apply(items, kho, errors, warns, oks, *, ten_dashboard="", duong_so_no=None, hom_nay=None):
    """Mục decision='apply' KHÔNG có PMID chính: nguồn chính thức (DOI/URL) chưa có bằng chứng đã đọc ⇒ CHẶN, trừ mục trong
    sổ nợ còn hạn (cảnh báo). Mục không có cả DOI lẫn URL hợp lệ ⇒ chặn. Không thấy kho ⇒ ⚪ (xem khối chú thích phía trên)."""
    kho = Path(kho)
    if not kho.is_dir():
        oks.append("⚪ Không thấy kho toàn văn — CHƯA đo bảo đảm đọc nguồn chính thức cho mục apply không PMID (không phải đạt).")
        return
    hom_nay = hom_nay or date.today()
    han, khoa_no, loi_so = doc_so_no_nguon(duong_so_no or (kho.parent / TEN_SO_NO_NGUON))
    if loi_so:
        warns.append(loi_so)
    co = bang_chung_nguon_chinh_thuc(kho)
    tong = da_doc = 0
    for ch in items:
        if field(ch, "decision") != "apply" or PMID_RE.match((field(ch, "pmid") or "").strip()):
            continue
        tong += 1
        iid = field(ch, "id") or "(?)"
        k = khoa_nguon_chinh_thuc(field(ch, "doi"), field(ch, "url"))
        if k is None:
            errors.append("[%s] ĐỌC NGUỒN CHÍNH THỨC: decision='apply' không có PMID, DOI hay URL hợp lệ — không truy nguyên "
                          "được nguồn để đọc (chặn): bổ sung DOI/URL nguồn chính thức, hoặc bác sĩ hạ xuống consider." % iid)
            continue
        if k in co:
            da_doc += 1
            continue
        cach = ("máy tải trọn trang/làn trình duyệt: `python3 tools/doc_nguon_chinh_thuc.py tai --ghi`; bác sĩ đã tự đọc: "
                "`python3 tools/doc_nguon_chinh_thuc.py bac-si-da-doc --nguon \"%s\" --ghi-chu \"<kết luận>\" --ghi`; hoặc bác sĩ "
                "hạ xuống consider" % k)
        if (ten_dashboard, iid, k) in khoa_no and han and hom_nay <= han:
            warns.append("[%s] NỢ NGUỒN CHÍNH THỨC: decision='apply' (không PMID) nhưng nguồn %s CHƯA có bằng chứng đã đọc — "
                         "hạn %s (còn %d ngày; quá hạn cổng CHẶN). Trả nợ: %s." % (iid, k, han.isoformat(),
                                                                               (han - hom_nay).days, cach))
        else:
            ly_do = ("NỢ QUÁ HẠN %s" % han.isoformat()) if (ten_dashboard, iid, k) in khoa_no else "mục KHÔNG có trong sổ nợ"
            errors.append("[%s] ĐỌC NGUỒN CHÍNH THỨC: decision='apply' (không PMID) nhưng nguồn %s CHƯA có bằng chứng đã đọc "
                          "(%s) — chặn: %s." % (iid, k, ly_do, cach))
    if tong:
        oks.append("Đọc nguồn chính thức (mục apply không PMID): %d/%d có bằng chứng đã đọc." % (da_doc, tong))


# ── PROVENANCE GÓI MỚI — CHẶN CÓ SỔ NỢ (21/11/2026) ──────────────────────────
# Miễn trừ `provenanceUnknown` (14/08/2026) sinh ra cho gói CŨ chưa từng ghi chiến lược tìm; cùng ngày luật PRISMA-S đòi
# «mọi gói MỚI phải khai đủ» (BH42, commit 8c469c1f). Đo 21/11/2026 (`tools/so_mien_tru.py`): bản nối tiếp dựng sau mốc chép
# nguyên khối `standards` của bản cũ — 13 tệp CHỈ CÓ CỜ, lượt tìm của chính bản (kể cả lượt thêm mục mới) không nằm trong
# trường hợp đồng nào; 2 bản viết chiến lược bằng văn xuôi trong `provenanceUnknownLyDo`. MỨC: CHẶN (bác sĩ 21/11/2026 «chặn
# có sổ nợ»; trước đó chỉ cảnh báo). Gói dựng TỪ MOC_PROVENANCE_GOI_MOI (ngày trong tên tệp; vắng thì `meta.updated`; vắng cả
# hai ⇒ coi là gói mới — fail-closed) mà khai `provenanceUnknown: true` thì PHẢI ghi lượt tìm của chính bản: `searchSources`
# ≥ 1 phần tử VÀ `currency` có ngày YYYY-MM-DD (cờ vẫn được giữ cho mục KẾ THỪA — «không hồi tố»). Thiếu ⇒ LỖI, trừ tệp có
# trong SỔ NỢ `no-provenance-goi-moi.json` cạnh dashboard (khoá = tên tệp không đuôi), lập MỘT lần bằng
# `tools/so_mien_tru.py --so-no --tao` với nguyên văn lời bác sĩ ⇒ cảnh báo tới «han», quá hạn ⇒ lỗi. Sổ hỏng ⇒ coi như vắng.
# `phan_loai_provenance` là định nghĩa DUY NHẤT — `tools/so_mien_tru.py` gọi chính hàm này (hai parser cùng dữ liệu, BH20).
MOC_PROVENANCE_GOI_MOI = date(2026, 8, 15)
TEN_SO_NO_PROVENANCE = "no-provenance-goi-moi.json"
CO_PROVENANCE_RE = re.compile(r"\bprovenanceUnknown\s*:\s*true\b")
PROV_DU, PROV_CO_GHI, PROV_CHI_CO, PROV_THIEU = "du", "mien_tru_co_ghi_luot_moi", "mien_tru_chi_co", "thieu_standards"


def phan_loai_provenance(data_block):
    """Lớp hợp đồng nguồn của một khối DATA: `du` (có standards, không cờ) · `mien_tru_co_ghi_luot_moi` (cờ + lượt tìm của
    chính bản: searchSources ≥ 1 và currency có ngày) · `mien_tru_chi_co` · `thieu_standards`."""
    st = object_after_key(data_block or "", "standards")
    if not st:
        return PROV_THIEU
    if not CO_PROVENANCE_RE.search(st):
        return PROV_DU
    if array_field(st, "searchSources") and _parse_exact_date(field(st, "currency") or ""):
        return PROV_CO_GHI
    return PROV_CHI_CO


def ngay_dung_goi(ten_tep, data_block):
    """Ngày dựng gói: hậu tố _YYYYMMDD của tên tệp; vắng thì ngày trong `meta.updated`; vắng cả hai ⇒ None."""
    m = re.search(r"_(20\d{2})(\d{2})(\d{2})$", Path(ten_tep or "").stem)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            pass
    meta = object_after_key(data_block or "", "meta") or ""
    return _parse_exact_date(field(meta, "updated") or "")


def doc_so_no_provenance(duong_so):
    """(hạn: date | None, tập tên tệp nợ, cảnh báo | None). Vắng ⇒ (None, ∅, None); hỏng ⇒ coi như vắng (fail-closed)."""
    p = Path(duong_so)
    if not p.exists():
        return None, set(), None
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        han = date.fromisoformat(d["han"])
        no = {str(x.get("dashboard")) for x in d["muc"] if isinstance(x, dict)}
        return han, no, None
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return None, set(), ("sổ nợ provenance %s KHÔNG đọc được (%s) — coi như không có sổ: mọi gói mới chỉ có cờ "
                             "provenanceUnknown đều bị chặn" % (p.name, type(e).__name__))


def kiem_provenance_goi_moi(data_block, errors, warns, oks, *, ten_tep, duong_so_no=None, hom_nay=None):
    """Gói dựng từ MOC_PROVENANCE_GOI_MOI khai provenanceUnknown mà KHÔNG ghi lượt tìm của chính bản ⇒ CHẶN, trừ tệp trong
    sổ nợ còn hạn (cảnh báo). Xem khối chú thích phía trên."""
    loai = phan_loai_provenance(data_block)
    if loai == PROV_CO_GHI:
        oks.append("Provenance: cờ provenanceUnknown chỉ cho mục kế thừa — lượt tìm của chính bản ĐÃ ghi (searchSources + "
                   "currency).")
        return
    if loai != PROV_CHI_CO:
        return
    ngay = ngay_dung_goi(ten_tep, data_block)
    if ngay is not None and ngay < MOC_PROVENANCE_GOI_MOI:
        return  # gói CŨ: miễn trừ hợp lệ (chỉ cảnh báo của strict_source_checks)
    hom_nay = hom_nay or date.today()
    ten = Path(ten_tep).stem
    han, no, loi_so = doc_so_no_provenance(duong_so_no or _tep_canh(ten_tep, TEN_SO_NO_PROVENANCE))
    if loi_so:
        warns.append(loi_so)
    cach = ("ghi lượt tìm của CHÍNH bản vào DATA.standards — searchSources:[\"<CSDL> — <truy vấn nguyên văn> (<ngày>)\"] + "
            "currency:\"YYYY-MM-DD — …\" (+ searchStrategy); giữ provenanceUnknown cho mục KẾ THỪA và viết lại lý do cho "
            "đúng; KHÔNG chép câu «bản sinh trước khi…», KHÔNG bịa chiến lược cho lần tìm đã qua")
    nhan_ngay = ngay.isoformat() if ngay else "không xác định (fail-closed)"
    if ten in no and han and hom_nay <= han:
        warns.append("NỢ PROVENANCE GÓI MỚI: gói dựng %s khai provenanceUnknown mà KHÔNG ghi lượt tìm của chính bản — hạn "
                     "%s (còn %d ngày; quá hạn cổng CHẶN). Trả nợ bằng bản nối tiếp: %s." % (
                         nhan_ngay, han.isoformat(), (han - hom_nay).days, cach))
    else:
        ly_do = ("NỢ QUÁ HẠN %s" % han.isoformat()) if ten in no else "tệp KHÔNG có trong sổ nợ"
        errors.append("PROVENANCE GÓI MỚI: gói dựng %s (từ %s luật PRISMA-S đòi gói mới khai đủ) khai provenanceUnknown "
                      "mà KHÔNG ghi lượt tìm của chính bản (%s) — chặn: %s." % (
                          nhan_ngay, MOC_PROVENANCE_GOI_MOI.isoformat(), ly_do, cach))

# Khoá cấp 1 HỢP LỆ của DATA.summary — phải khớp ĐÚNG thứ mà template và ba bộ
# sinh phái sinh đọc: evidence-workbench-template.html (s.dontDo),
# tools/build_ban_doc_chung_cu.py, EBM-Dashboards/tools/build_dashboard_docx.py và
# make_derivatives.py. Sửa danh sách này mà không sửa cả bốn nơi kia là tái lập
# đúng lỗi mà nó sinh ra để chặn.
KHOA_SUMMARY_HOP_LE = {"conclusion", "doNow", "dontDo", "redFlags"}


def _khoa_cap_mot(block):
    """Khoá cấp 1 của một object JS, bỏ qua mọi thứ nằm trong chuỗi và trong object con."""
    ks = []
    depth = 0
    quote = None
    esc = False
    buf = ""
    for ch in block:
        if esc:
            esc = False
            continue
        if ch == "\\":
            esc = True
            continue
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            buf = ""
            continue
        if ch in "{[":
            depth += 1
            buf = ""
            continue
        if ch in "}]":
            depth -= 1
            buf = ""
            continue
        if ch == ":" and depth == 1:
            ten = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*$", buf)
            if ten:
                ks.append(ten[0])
            buf = ""
            continue
        if ch == "," and depth == 1:
            buf = ""
            continue
        buf += ch
    return ks


def kiem_khoa_summary(data_block, errors, warns, oks):
    """Bắt khoá SAI TÊN trong DATA.summary — lỗi làm MẤT TRẮNG một panel an toàn.

    CA THẬT 18/08/2026 (lý do hàm này tồn tại): hai dashboard mới nhất ghi
    `notDo:` trong khi template VÀ cả ba bộ sinh phái sinh đều đọc `dontDo`
    ⇒ panel "Không nên / giới hạn" render RỖNG trên MỌI sản phẩm (dashboard,
    bản đọc, Word, Word-HTML, PDF). Thứ bị giấu là nội dung an toàn thật:
    "KHÔNG ngừng opioid ĐỘT NGỘT ở người đang dùng dài hạn" và "không bình
    thường hoá Hb bằng ESA (đích 13-13,5 g/dL) — tăng biến cố tim mạch".
    KHÔNG cổng nào bắt được, vì khối DATA vẫn đúng cú pháp và mọi luật khác
    vẫn chạy bình thường — đầu ra trông như đã soi đủ.

    Cùng HỌ lỗi với `return` sớm 12/08 (che 73 mục) và BH27 (fail-open A12):
    công cụ vẫn chạy, vẫn in kết quả hợp lệ, nhưng thứ cần kiểm thì không bao
    giờ được kiểm. Nên khoá LẠ là LỖI CỨNG chứ không phải cảnh báo: nội dung
    bị vứt âm thầm nguy hiểm hơn nội dung sai, vì không ai đi tìm thứ mình
    không biết là đã mất.
    """
    block = object_after_key(data_block, "summary")
    if block is None:
        warns.append("Không đọc được khối DATA.summary — bỏ qua kiểm khoá.")
        return
    co = set(_khoa_cap_mot(block))
    la = sorted(co - KHOA_SUMMARY_HOP_LE)
    thieu = sorted(KHOA_SUMMARY_HOP_LE - co)
    if la:
        errors.append(
            "DATA.summary có khoá LẠ %s — template và các bộ sinh phái sinh chỉ đọc %s, "
            "nên nội dung dưới khoá lạ bị VỨT ÂM THẦM (panel render rỗng trên mọi sản phẩm). "
            "Đổi lại đúng tên khoá; nếu thật sự cần trường mới thì phải nối dây ở CẢ "
            "template lẫn build_ban_doc_chung_cu.py, build_dashboard_docx.py và make_derivatives.py."
            % (", ".join(repr(k) for k in la), ", ".join(sorted(KHOA_SUMMARY_HOP_LE))))
    if thieu:
        warns.append(
            "DATA.summary THIẾU khoá %s — panel tương ứng sẽ trống."
            % ", ".join(repr(k) for k in thieu))
    if not la and not thieu:
        oks.append("DATA.summary đủ 4 khoá chuẩn, không có khoá lạ bị vứt âm thầm.")


# ===================== PARSE CHẶT KHỐI DATA =====================
# CHUYỂN VỀ ĐÂY 18/08/2026. Ba hàm dưới trước nằm trong build_dashboard_docx.py —
# nhưng file đó CHỈ có ở EBM-Dashboards/tools, trong khi verify_dashboard.py được
# đồng bộ 3 nơi, nên cổng không thể import chúng. Nay chúng sống ở file được đồng
# bộ, và build_dashboard_docx.py IMPORT NGƯỢC về đây ⇒ vẫn đúng MỘT bản cài đặt
# (BH21: nhiều parser của cùng một dữ liệu sẽ bất đồng, và lúc đó không ai biết
# bên nào đúng).


def js_object_literal_to_json(text):
    """Quét ký tự có trạng thái trong/ngoài chuỗi rồi mới quote bareword key khi CHẮC CHẮN
    đang ở ngoài chuỗi. Hỗ trợ CẢ chuỗi nháy đơn '...' (quy ước template EW/DA) LẪN nháy kép
    "...": chuỗi nháy đơn được tái mã hóa thành chuỗi JSON nháy kép — escape dấu " chưa escape
    nằm bên trong, và chuyển \\' (JS) → ' (hợp lệ JSON). KHÔNG dùng regex đơn giản kiểu
    ([{,]\\s*)(\\w+)(\\s*:) — nó bắt nhầm text như 'CDAI, SDAI: công thức' bên trong 1 title
    (dấu phẩy + từ + hai chấm y hệt vị trí key nhưng thực ra là nội dung chuỗi)."""
    out = []
    i, n = 0, len(text)
    quote = None  # None | "'" | '"' — ký tự đã MỞ chuỗi đang xét
    while i < n:
        c = text[i]
        if quote is not None:
            if c == "\\" and i + 1 < n:
                nxt = text[i + 1]
                if quote == "'" and nxt == "'":
                    out.append("'")            # \' trong JS → ' hợp lệ JSON
                else:
                    out.append(c); out.append(nxt)
                i += 2; continue
            if c == quote:
                out.append('"'); quote = None; i += 1; continue   # đóng chuỗi → luôn xuất "
            if c == '"' and quote == "'":
                out.append('\\"'); i += 1; continue               # " chưa escape bên trong '...'
            out.append(c); i += 1; continue
        if c == '"' or c == "'":
            out.append('"'); quote = c; i += 1; continue          # mở chuỗi → luôn xuất "
        if c.isalpha() or c == "_":
            j = i
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            word = text[i:j]
            k = j
            while k < n and text[k] in " \t\n\r":
                k += 1
            out.append('"' + word + '"' if (k < n and text[k] == ":") else word)
            i = j; continue
        out.append(c); i += 1
    return "".join(out)


def join_string_concatenation(text):
    """Gộp chuỗi nối kiểu JS `"a" + "b"` thành MỘT chuỗi JSON `"ab"`.

    VÌ SAO CẦN (vá 13/08/2026): dashboard được viết tay hay xuống dòng cho dễ đọc
    thường ngắt chuỗi dài bằng dấu cộng —

        source:"...PRAC 8-11 June 2026. Amsterdam: EMA; 12 June 2026. "+"https://..."

    Đó là JavaScript hợp lệ nhưng JSON KHÔNG có phép nối, nên `json.loads()` chết với
    "Expecting ',' delimiter". Đo thật hôm nay: `AnToanThuoc_EMA_PRAC_20260614` là bản
    DUY NHẤT trong 10 bản xuất lại KHÔNG ra được .docx — và vì bước ⑤ PDF dựng TỪ .docx
    nên nó mất luôn cả PDF. Dây chuyền chỉ in "⚠ Bỏ qua: chưa có file .docx", không nói
    lý do, nên lỗi trông như một bước bị bỏ chứ không như một bản thảo hỏng.

    Quét theo TRẠNG THÁI chuỗi, không dùng regex: dấu cộng nằm TRONG nội dung
    ("nguy cơ tim mạch + chuyển hoá") tuyệt đối không được đụng tới.
    """
    out = []
    i, n = 0, len(text)
    in_string = False
    while i < n:
        c = text[i]
        if in_string:
            if c == "\\" and i + 1 < n:
                out.append(c); out.append(text[i + 1]); i += 2; continue
            if c == '"':
                # Nhìn tới: `"` + khoảng trắng + `+` + khoảng trắng + `"` ⇒ nối tiếp
                k = i + 1
                while k < n and text[k] in " \t\n\r":
                    k += 1
                if k < n and text[k] == "+":
                    k += 1
                    while k < n and text[k] in " \t\n\r":
                        k += 1
                    if k < n and text[k] == '"':
                        i = k + 1        # bỏ cả `"`, `+` và `"` → vẫn đang trong chuỗi
                        continue
                out.append(c); in_string = False; i += 1; continue
            out.append(c); i += 1; continue
        if c == '"':
            in_string = True; out.append(c); i += 1; continue
        out.append(c); i += 1
    return "".join(out)


def strip_trailing_commas(text):
    """JS cho phép dấu phẩy thừa trước }/] , JSON thì không — dọn bằng cùng cơ chế quét
    trạng thái để không đụng dấu phẩy nằm trong nội dung chuỗi."""
    out = []
    i, n = 0, len(text)
    in_string = False
    while i < n:
        c = text[i]
        if in_string:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1]); i += 2; continue
            if c == '"':
                in_string = False
            i += 1; continue
        if c == '"':
            in_string = True; out.append(c); i += 1; continue
        if c == ",":
            k = i + 1
            while k < n and text[k] in " \t\n\r":
                k += 1
            if k < n and text[k] in "}]":
                i += 1; continue
        out.append(c); i += 1
    return "".join(out)


def phan_tich_data_chat(html):
    """Parse khối DATA NGHIÊM NGẶT như trình duyệt sẽ làm. Ném ValueError nếu hỏng."""
    start = html.index("const DATA = {") + len("const DATA = ")
    end = -1
    for m in ("/* ▲▲▲  HẾT KHỐI DATA  ▲▲▲ */", "/* ▲▲▲ HẾT KHỐI DATA ▲▲▲ */"):
        i = html.find(m, start)
        if i != -1:
            end = i
            break
    if end == -1:
        raise ValueError("không tìm thấy marker kết thúc khối DATA")
    block = re.sub(r";\s*$", "", html[start:end].strip())
    return json.loads(strip_trailing_commas(
        join_string_concatenation(js_object_literal_to_json(block))))


# ───────────────────────────── HÌNH ẢNH kèm mục (bác sĩ 25/12/2026, BH210) ─────────────────────────────
# «Chứng cứ hình ảnh phải luôn có hình ảnh kết hợp đi kèm … đảm bảo tính chính xác và độ sắc nét tốt nhất»; «Mỗi dấu hiệu hình ảnh cần làm rõ …».
# Một ảnh y khoa gắn sai bệnh nguy hiểm hơn thiếu ảnh ⇒ ảnh chỉ được hiện khi có hồ sơ trong EBM-Dashboards/so-hinh-anh.json: tệp đúng băm, bài nguồn
# và giấy phép mở, đủ nét, và đã được MỞ XEM đối chiếu với chú thích gốc. Khai `imaging` thì phải đủ sáu ô và đủ bối cảnh người bệnh.
GIAY_PHEP_ANH = {"cc by", "cc by-sa", "cc0", "cc by-nc", "cc by-nc-sa", "cc by-nc-nd", "cc by-nd"}
CANH_ANH_TOI_THIEU, CANH_ANH_NET = 600, 1000
O_DAU_HIEU = ("sign", "disease", "reliability", "differential", "impact", "standard")
O_BOI_CANH = ("symptoms", "history", "labs", "risks", "ddx")


def kiem_hinh_anh(html, duong_dan, errors, warns, oks):
    """Kiểm `images`/`imaging` của từng mục với sổ hình ảnh cạnh dashboard. Bảng không khai hai trường này thì bỏ qua."""
    import hashlib
    import os
    try:
        items = phan_tich_data_chat(html).get("items") or []
    except ValueError:
        return                                  # khối DATA hỏng: kiem_parse_chat đã báo
    co = [i for i in items if isinstance(i, dict) and ("images" in i or "imaging" in i)]
    if not co:
        return
    goc = os.path.dirname(os.path.abspath(duong_dan))
    try:
        with open(os.path.join(goc, "so-hinh-anh.json"), encoding="utf-8") as f:
            so = json.load(f)["anh"]
    except (OSError, ValueError, KeyError) as e:
        errors.append("HÌNH ẢNH: không đọc được sổ so-hinh-anh.json cạnh dashboard (%s) — không ảnh nào kiểm được nguồn."
                      % type(e).__name__)
        so = {}
    n_anh, mo = 0, []
    for it in co:
        ma = it.get("id") or "?"
        anh, im = it.get("images"), it.get("imaging")
        if im is not None:
            im = im if isinstance(im, dict) else {}
            bc = im.get("context") if isinstance(im.get("context"), dict) else {}
            thieu = [k for k in O_DAU_HIEU if not str(im.get(k) or "").strip()] + \
                    ["context." + k for k in O_BOI_CANH if not str(bc.get(k) or "").strip()]
            if thieu:
                errors.append("[%s] HÌNH ẢNH: `imaging` thiếu ô %s — mỗi dấu hiệu phải nói đủ đặc điểm, bệnh, độ tin cậy, giúp "
                              "phân biệt, ảnh hưởng điều trị, tiêu chuẩn và bối cảnh người bệnh." % (ma, ", ".join(thieu)))
            if not anh:
                errors.append("[%s] HÌNH ẢNH: mục mô tả dấu hiệu hình ảnh mà không có ảnh thật kèm theo." % ma)
        if anh is None:
            continue
        if not isinstance(anh, list):
            errors.append("[%s] HÌNH ẢNH: `images` phải là mảng." % ma)
            continue
        for a in anh:
            a = a if isinstance(a, dict) else {}
            tep = str(a.get("file") or "")
            n_anh += 1
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*\.(?:jpg|jpeg|png|webp)", tep):
                errors.append("[%s] HÌNH ẢNH: tên tệp «%s» không hợp lệ (chỉ chữ, số, gạch; không đường dẫn)." % (ma, tep[:60]))
                continue
            h = so.get(tep)
            if not isinstance(h, dict):
                errors.append("[%s] HÌNH ẢNH: %s chưa có hồ sơ trong so-hinh-anh.json (nguồn, giấy phép, người xem)." % (ma, tep))
                continue
            loi = []
            try:
                with open(os.path.join(goc, "hinh-anh", tep), "rb") as f:
                    if hashlib.sha256(f.read()).hexdigest() != h.get("sha256"):
                        loi.append("tệp khác băm đã ghi (ảnh bị thay sau khi xem)")
            except OSError:
                loi.append("không có tệp trong hinh-anh/")
            if str(h.get("giay_phep") or "").strip().lower() not in GIAY_PHEP_ANH:
                loi.append("giấy phép «%s» không cho dùng lại" % (h.get("giay_phep") or "trống"))
            if not (h.get("doi") or h.get("pmid") or h.get("pmcid")):
                loi.append("không có định danh bài nguồn")
            if str(h.get("rut_bai") or "").startswith("retracted"):
                loi.append("bài nguồn đã bị rút")
            elif h.get("rut_bai") != "ok":
                warns.append("[%s] HÌNH ẢNH: %s — bài nguồn chưa kiểm rút bài." % (ma, tep))
            xem = h.get("xem") if isinstance(h.get("xem"), dict) else {}
            if xem.get("ket_luan") != "dung" or not xem.get("ngay"):
                loi.append("chưa được mở xem và đối chiếu với chú thích gốc")
            canh = max([v for v in (h.get("w"), h.get("h")) if isinstance(v, (int, float))] or [0])
            if canh < CANH_ANH_TOI_THIEU:
                loi.append("cạnh dài %d px, dưới mức %d" % (canh, CANH_ANH_TOI_THIEU))
            elif canh < CANH_ANH_NET:
                mo.append(tep)
            for k, ten in (("kind", "loại hình"), ("caption", "chú thích"), ("credit", "nguồn ảnh")):
                if not str(a.get(k) or "").strip():
                    loi.append("thiếu %s" % ten)
            if loi:
                errors.append("[%s] HÌNH ẢNH: %s — %s." % (ma, tep, "; ".join(loi)))
    if mo:
        warns.append("HÌNH ẢNH: %d/%d ảnh có cạnh dài dưới %d px (bản nét nhất lấy được từ nguồn mở): %s."
                     % (len(mo), n_anh, CANH_ANH_NET, ", ".join(mo[:6]) + (" …" if len(mo) > 6 else "")))
    if n_anh:
        oks.append("Hình ảnh: %d ảnh của %d mục đã đối chiếu với so-hinh-anh.json." % (n_anh, len(co)))


def kiem_parse_chat(html, errors, warns, oks):
    """Khối DATA có parse được như TRÌNH DUYỆT không — chống TRANG TRẮNG im lặng.

    VÌ SAO Ở CỔNG (thêm 18/08/2026 theo yêu cầu của bác sĩ): field() của cổng là
    parser DUNG SAI — nó đọc từng trường bằng regex nên vẫn rút được dữ liệu từ một
    khối DATA đã vỡ cú pháp. Hệ quả đo được cùng ngày: chèn 2 mục mới làm rơi MỘT
    dấu phẩy giữa ITEM-22 và ITEM-23 ⇒ JS vỡ ⇒ trình duyệt render TRANG TRẮNG, mà
    cổng vẫn in PASS. Bước ② của bộ năm chết đúng chỗ và BH59 bắt được, nhưng ai chỉ
    chạy cổng rồi tin thì đã tin nhầm.

    Đây là lỗi CHẶN PHÁT HÀNH: gói không hiển thị được thì mọi nội dung bên trong,
    kể cả cờ đỏ, đều bằng không. Đo trước khi bật: 67/67 dashboard trong kho parse
    sạch ⇒ không báo động giả.
    """
    # TÁCH HAI HỎNG HÓC KHÁC NHAU — cổng KHÔNG được nói sai về dữ liệu.
    # Bản đầu của hàm này gộp cả hai vào một câu "trình duyệt sẽ render TRANG TRẮNG".
    # Sai với ca THIẾU MARKER: khi đó JS vẫn hợp lệ, trình duyệt vẫn hiện bình thường —
    # thứ gãy là dây chuyền phái sinh (build_dashboard_docx đòi marker để cắt khối).
    # Nói quá về hậu quả cũng là nói sai, và nó làm người đọc mất tin vào cảnh báo thật.
    try:
        data = phan_tich_data_chat(html)
    except ValueError as e:
        if "marker" in str(e):
            errors.append(
                "Khối DATA THIẾU marker kết thúc '/* ▲▲▲ HẾT KHỐI DATA ▲▲▲ */' — trình duyệt "
                "vẫn hiện bình thường, NHƯNG bước ③ (Word) và ⑤ (PDF) của bộ năm sẽ chết vì "
                "không cắt được khối. Đây là bug đã gặp 17/07/2026, khi đó cổng im lặng bỏ qua.")
        else:
            errors.append(
                "Khối DATA KHÔNG parse được như JS (%s) — trình duyệt sẽ render TRANG TRẮNG "
                "dù mọi luật khác của cổng vẫn đạt. Nguyên nhân hay gặp: thiếu dấu phẩy giữa "
                "hai mục hoặc nháy lồng chưa escape." % str(e)[:110])
        return
    except Exception as e:  # noqa: BLE001 — cổng không được chết vì dữ liệu lạ
        warns.append("Không chạy được parse chặt khối DATA: %s" % str(e)[:120])
        return
    n = len(data.get("items") or [])
    oks.append("Khối DATA parse được như trình duyệt (%d mục) — không có nguy cơ trang trắng." % n)


def meta_kind(data_block):
    """Loại artifact tự khai báo trong meta (vd kind:'cong-cu' = CÔNG CỤ HỖ TRỢ quyết định,
    KHÔNG phải danh sách thẻ chứng cứ → items[] rỗng là hợp lệ). Marker phải nằm trong meta của
    khối const DATA, do người soạn chủ động khai báo — không suy đoán hộ."""
    m = re.search(r"\bkind\s*:\s*['\"]([^'\"]*)['\"]", data_block)
    return m.group(1) if m else None


def verify_pmid_online(pmid, retries=2):
    """Tri-state (True/False/None) — xem docstring caller. Audit 2026-07-11: thêm
    retry-with-backoff cho lỗi rate-limit/server tạm thời (HTTP 429/5xx) của NCBI
    (không key → giới hạn ~3 req/s) — trước đây MỘT lần bị rate-limit là hạ ngay
    thành "lỗi mạng" không phân biệt được với hiccup thật, khiến quét nhiều PMID
    liên tiếp dễ tạo cảnh báo giả hàng loạt.
    Vá tiếp (vòng kế): lỗi mạng THÔNG THƯỜNG (timeout/DNS/URLError — ca thực tế phổ
    biến hơn rate-limit) trước đây trả None NGAY, không retry, dù cùng bản chất "hiccup
    tạm thời" như 429/5xx — giờ mọi lỗi (trừ HTTPError không nằm trong nhóm tạm thời)
    đều được thử lại giống nhau. Trả tiêu đề ĐẦY ĐỦ (không cắt 90 ký tự) — caller tự cắt
    khi hiển thị; giữ nguyên đủ để so khớp tráo trích dẫn (_title_overlap_ratio).

    Vá 2026-07-25: NCBI đôi lúc trả HTTP 200 nhưng body là HTML "Blocked Diagnostic"
    thay vì JSON; nếu vậy dùng Europe PMC MED mirror làm fallback metadata để vẫn xác minh
    PMID tồn tại + tiêu đề/năm, nhưng KHÔNG dùng fallback này cho cổng retraction.

    Vá 25/12/2026: hết lượt thử lại vì HTTP lỗi (429, 5xx, 403…) hay mất kết nối tới NCBI thì cũng hỏi Europe PMC như
    nhánh trên (`_hoi_europe_pmc_khi_ncbi_loi`). Trước đó riêng hai nhánh này trả None ngay: đo cùng ngày, bộ năm chạy
    song song ⇒ 9 trên 11 bảng ra «CHƯA XÁC MINH ĐƯỢC (mạng)» chỉ vì một, hai PMID có thật gặp 429."""
    url = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
           "?db=pubmed&retmode=json&id=" + pmid)
    last_err = None
    for attempt in range(retries + 1):
        try:
            with source_urlopen(url, timeout=15) as r:
                raw = r.read().decode("utf-8", "replace")
                content_type = (r.headers.get("content-type") or "").lower()
            if "json" not in content_type and raw.lstrip().startswith("<"):
                raise ValueError("NCBI trả HTML thay vì JSON (có thể bị block)")
            j = json.loads(raw)
            res = j.get("result") if isinstance(j, dict) else None
            rec = res.get(pmid) if isinstance(res, dict) else None
            if isinstance(rec, dict) and "title" in rec and not rec.get("error"):
                # pubdate thường dạng "2026 Mar 13" hoặc "2026" — chỉ cần năm cho so khớp
                # dateVersion (vá 2026-07-12, xem docstring module).
                _ghi_doi_cua_pmid(pmid, _doi_tu_esummary(rec), rec.get("pubtype"))
                return True, rec.get("title", ""), rec.get("pubdate", "")
            if isinstance(rec, dict) and rec.get("error"):
                # Vá 08/11/2026: CHỈ kết luận «không tồn tại» khi NCBI TỪ CHỐI RÕ cho đúng PMID này (đo: PMID không có thật
                # ⇒ {"uid": …, "error": "cannot get document summary"}). Vẫn hỏi Europe PMC trước khi chặn.
                fallback = verify_pmid_europe_pmc(pmid)
                if fallback[0] is True:
                    return fallback
                return False, "không có trong PubMed", ""
            # Vá 08/11/2026: HTTP 200 mà JSON KHÔNG có bản ghi của PMID (không phải lời từ chối) là phản hồi TẠM THỜI lúc NCBI
            # quá tải/giới hạn tần suất — đo cùng ngày: lô bộ năm chạy song song lượt gom vượt-qua ⇒ cổng chặn cứng (mã 3)
            # dashboard Gout vì PMID 20131255 và 34882311 «không có trong PubMed», trong khi cả hai có thật. Đi nhánh lỗi
            # tạm thời: thử lại, Europe PMC, cuối cùng None («không xác minh được», fail-closed) — KHÔNG bao giờ False.
            raise ValueError("NCBI trả JSON không có bản ghi cho PMID %s (nghi quá tải/giới hạn tần suất)" % pmid)
        except (ValueError, JSONDecodeError) as e:
            last_err = e
            fallback = verify_pmid_europe_pmc(pmid)
            if fallback[0] is True:
                return fallback
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None, "NCBI không trả JSON và Europe PMC fallback không xác minh được: %s" % e, ""
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return _hoi_europe_pmc_khi_ncbi_loi(pmid, e)
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return _hoi_europe_pmc_khi_ncbi_loi(pmid, e)
    return None, "lỗi mạng: hết lượt thử lại (%s)" % last_err, ""


def _hoi_europe_pmc_khi_ncbi_loi(pmid, loi):
    """NCBI hỏng hẳn sau các lượt thử lại ⇒ hỏi Europe PMC. Chỉ nhận khi Europe PMC CÓ bản ghi MED mang đúng PMID; mọi
    trường hợp khác vẫn là None («không xác minh được», fail-closed), không bao giờ thành False."""
    thay = verify_pmid_europe_pmc(pmid)
    if thay[0] is True:
        return thay
    return None, "lỗi mạng: %s; Europe PMC cũng không xác minh được: %s" % (loi, thay[1]), ""


def verify_pmid_europe_pmc(pmid):
    """Fallback metadata cho PMID khi NCBI E-utilities bị block.

    Europe PMC với `SRC:MED` phản chiếu bản ghi MEDLINE/PubMed đủ để kiểm PMID tồn tại,
    tiêu đề và năm. Không dùng kết quả này để kết luận trạng thái rút bài."""
    query = urllib.parse.quote(f"EXT_ID:{pmid} AND SRC:MED")
    url = (
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
        f"?query={query}&format=json&pageSize=1"
    )
    try:
        with source_urlopen(url, timeout=20) as r:
            j = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        return None, "lỗi Europe PMC fallback: %s" % e, ""
    results = j.get("resultList", {}).get("result", [])
    if not results:
        return None, "Europe PMC không trả bản ghi MED cho PMID", ""
    rec = results[0]
    if str(rec.get("pmid") or rec.get("id") or "") != str(pmid):
        return None, "Europe PMC trả bản ghi không khớp PMID", ""
    title = rec.get("title") or ""
    year = rec.get("pubYear") or rec.get("firstPublicationDate") or ""
    _ghi_doi_cua_pmid(pmid, rec.get("doi") or "", (rec.get("pubTypeList") or {}).get("pubType") or rec.get("pubType"))
    return True, title, year


# ── Cặp PMID–DOI của CÙNG một mục phải trỏ CÙNG một bài (thêm 04/10/2026) ────────────────────────────────────────
# Đo 04/10/2026 trên 72 dashboard: 1164 mục ghi cả PMID lẫn DOI, 10 cặp trỏ HAI bài khác nhau (3 mục `apply`): PMID
# guideline ESC 2026 đi cùng DOI một bài BMJ 1999; PMID một THƯ bạn đọc NEJM đi cùng DOI của chính thử nghiệm; PMID bản
# đồng xuất bản ở tạp chí A đi cùng DOI bản ở tạp chí B… Cổng xác minh TỪNG định danh tồn tại nên cả hai đều «✓», nhưng
# người đọc bấm PMID và bấm DOI tới hai bài khác nhau, và không ai biết số liệu của mục lấy từ bài nào. Phép so dùng DOI
# mà CHÍNH PubMed ghi cho PMID (esummary `articleids`/`elocationid`; Europe PMC SRC:MED khi NCBI chặn) — không đoán.
# PubMed không ghi DOI (bài cũ) ⇒ «chưa so được»: không phải lệch (không báo đỏ giả), cũng không phải khớp (không xanh giả).
_DOI_CUA_PMID = {}  # pmid → {"doi": DOI đã chuẩn hoá ('' nếu PubMed không ghi), "loai": loại xuất bản (chữ thường)}
_LOAI_KHONG_PHAI_BAI_GOC = {
    "letter": "thư bạn đọc (Letter)",
    "comment": "bình luận (Comment)",
    "editorial": "xã luận (Editorial)",
    "published erratum": "đính chính (Published Erratum)",
    "retraction of publication": "thông báo rút bài (Retraction of Publication)",
    "expression of concern": "thông báo quan ngại (Expression of Concern)",
    "news": "tin tức (News)",
}
_COCHRANE_PHIEN_BAN_RE = re.compile(r"^(10\.1002/14651858\.[a-z]{2}\d+)(?:\.pub\d+)?$")


def chuan_hoa_doi(doi):
    """DOI không phân biệt hoa/thường (Handle System): hạ chữ thường, bỏ tiền tố link/«doi:» và dấu câu dính cuối."""
    s = str(doi or "").strip().lower()
    for tien_to in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/", "doi:"):
        if s.startswith(tien_to):
            s = s[len(tien_to):].strip()
    return s.rstrip(".,;)")


def _doi_tu_esummary(ban_ghi):
    """DOI PubMed ghi cho một bản ghi esummary: `articleids` (idtype doi) trước, `elocationid` («doi: 10.…») sau.
    Không bao giờ ném lỗi — được gọi BÊN TRONG khối xác minh PMID, lỗi ở đây không được biến PMID thật thành lỗi mạng."""
    if not isinstance(ban_ghi, dict):
        return ""
    for a in ban_ghi.get("articleids") or ():
        if isinstance(a, dict) and str(a.get("idtype") or "").lower() == "doi" and a.get("value"):
            return str(a["value"])
    m = re.search(r"\bdoi:\s*(10\.\S+)", str(ban_ghi.get("elocationid") or ""), re.I)
    return m.group(1) if m else ""


def _ghi_doi_cua_pmid(pmid, doi, loai):
    """Nhớ DOI + loại xuất bản mà nguồn ghi cho PMID (dùng ở bước so cặp PMID–DOI). Không bao giờ ném lỗi."""
    if isinstance(loai, str):
        loai = loai.split(";")
    if not isinstance(loai, (list, tuple)):
        loai = ()
    _DOI_CUA_PMID[str(pmid)] = {
        "doi": chuan_hoa_doi(doi),
        "loai": tuple(str(x).strip().lower() for x in loai if str(x).strip()),
    }


def so_cap_pmid_doi(doi_muc, doi_cua_pmid, loai_cua_pmid=()):
    """So DOI của mục với DOI mà PubMed ghi cho PMID của CHÍNH mục đó. Trả (kết luận, ghi chú):
      "khop"          — cùng một DOI (không phân biệt hoa/thường);
      "khong_so_duoc" — PubMed không ghi DOI cho PMID ⇒ không coi là khớp, cũng không coi là lệch;
      "lech"          — hai DOI khác nhau ⇒ PMID và DOI trỏ hai bản ghi khác nhau.
    Ghi chú nói rõ hai ca hay gặp: PMID trỏ thư/bình luận/đính chính (thường PMID sai, DOI đúng) và hai PHIÊN BẢN của
    cùng một tổng quan Cochrane (.pubN) — vẫn «lech»: số liệu mỗi phiên bản khác nhau."""
    a, b = chuan_hoa_doi(doi_muc), chuan_hoa_doi(doi_cua_pmid)
    if not a or not b:
        return "khong_so_duoc", "PubMed không ghi DOI cho PMID này"
    if a == b:
        return "khop", ""
    loai = [_LOAI_KHONG_PHAI_BAI_GOC[t] for t in (str(x).strip().lower() for x in loai_cua_pmid or ())
            if t in _LOAI_KHONG_PHAI_BAI_GOC]
    if loai:
        return "lech", "PMID trỏ tới %s, không phải bài gốc — nhiều khả năng PMID sai" % ", ".join(loai)
    ca, cb = _COCHRANE_PHIEN_BAN_RE.match(a), _COCHRANE_PHIEN_BAN_RE.match(b)
    if ca and cb and ca.group(1) == cb.group(1):
        return "lech", "hai PHIÊN BẢN khác nhau của cùng một tổng quan Cochrane — số liệu mỗi phiên bản khác nhau"
    return "lech", ""


def kiem_cap_pmid_doi(pmids, ket_qua_pmid, strict, errors, warns, oks):
    """Bước 3b′ của cổng --online: mục ghi cả pmid lẫn doi (đúng định dạng) và PMID đã xác minh ĐƯỢC ⇒ so cặp.
    `pmids` là danh sách (iid, pmid, chunk, dateVersion) của main(); `ket_qua_pmid` là bộ nhớ kết quả xác minh PMID
    (pmid → (ok, tiêu đề, pubdate)). Lệch ⇒ cảnh báo, strict-sources ⇒ lỗi cứng — cùng khuôn với luật tráo trích dẫn
    và luật lệch năm. PMID chưa xác minh được thì bỏ qua: bước 3 đã báo lỗi riêng."""
    so, khop = 0, 0
    for iid, p, ch, _dv in pmids:
        doi_muc = (field(ch, "doi") or "").strip()
        if not doi_muc or not DOI_RE.match(doi_muc):
            continue
        if (ket_qua_pmid.get(p) or (None,))[0] is not True:
            continue
        so += 1
        meta = _DOI_CUA_PMID.get(str(p))
        if meta is None:
            ket_luan, ghi_chu = "khong_so_duoc", "không lấy được bản ghi PubMed đầy đủ của PMID"
        else:
            ket_luan, ghi_chu = so_cap_pmid_doi(doi_muc, meta["doi"], meta["loai"])
        if ket_luan == "khop":
            khop += 1
        elif ket_luan == "khong_so_duoc":
            warns.append("[%s] Cặp PMID %s – DOI %s CHƯA SO ĐƯỢC (%s) — không coi là đã khớp; nghi thì mở cả hai "
                         "đối chiếu tiêu đề/tạp chí/năm." % (iid, p, doi_muc, ghi_chu))
        else:
            msg = ("[%s] PMID %s và DOI %s trỏ HAI bản ghi khác nhau: PubMed ghi DOI %s cho PMID này%s. Người đọc bấm "
                   "PMID và bấm DOI sẽ tới hai bài khác nhau — sửa để cả hai cùng trỏ ĐÚNG bài mà số liệu của mục trích "
                   "ra (tra PubMed/Europe PMC, KHÔNG đoán DOI)."
                   % (iid, p, doi_muc, meta["doi"], ("; " + ghi_chu) if ghi_chu else ""))
            if strict:
                errors.append(msg + " Strict-sources: lỗi cứng, không phát hành.")
            else:
                warns.append(msg + " RÀ TAY, không tự sửa.")
    if khop:
        oks.append("Cặp PMID–DOI: %d/%d mục ghi cả hai định danh trỏ CÙNG một bài (DOI PubMed ghi cho PMID = DOI "
                   "của mục)." % (khop, so))


# ── DOI vắng trên Crossref, PubMed có ĐÚNG MỘT bản ghi mang ĐÚNG DOI đó (thêm 30/11/2026) ─────────────────────────────
# Đo 30/11/2026: 5 DOI trích trong dashboard (tiền tố 10.19723 · 10.22037 · 10.26355 · 10.36131 · 10.7417) trả Crossref
# 404 — DOI do cơ quan đăng ký khác Crossref cấp, hoặc nhà xuất bản không nộp metadata cho Crossref — nên cổng --online
# gọi chúng là «nghi DOI bịa/sai» và sổ xác minh nguồn không bao giờ nhận. Cả 5 có ĐÚNG MỘT bản ghi PubMed mà chính
# PubMed ghi DOI trùng từng ký tự (esearch `"<doi>"[doi]` → 1 PMID; esummary `articleids` → cùng DOI). Luật nhận hẹp:
# ĐÚNG MỘT PMID VÀ DOI PubMed ghi cho PMID đó = DOI cần kiểm (sau `chuan_hoa_doi`). Vì sao phải so lại DOI: PubMed dịch
# thẻ `[doi]` sang trường `[Publisher ID]` (đo cùng ngày: `querytranslation` = `"10.19723/…"[Publisher ID]`) — trường
# này còn chứa mã khác của nhà xuất bản, chỉ đếm kết quả là có thể nhận nhầm bài. 0 kết quả, nhiều kết quả, lỗi mạng,
# DOI lệch ⇒ GIỮ phán quyết Crossref (False): đường PubMed chỉ NÂNG một DOI có thật, không bao giờ biến «Crossref 404»
# thành «không biết». DOI nhận theo đường này kiểm rút bài qua CHUỖI 3 TẦNG của PMID (sổ xác minh nguồn đọc
# `nguon_xac_minh_doi`) — Crossref `updated-by` không có bản ghi nào để hỏi.
# doi chuẩn hoá → PMID PubMed xác nhận (chỉ đặt khi Crossref 404 và PubMed khớp đúng luật trên)
_PMID_CUA_DOI_QUA_PUBMED = {}
ESEARCH_PUBMED_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term="


def _esearch_pmid_theo_doi(doi, retries=2):
    """Danh sách PMID mà PubMed esearch trả cho `"<doi>"[doi]`. Trả (danh_sách | None, mô tả); None = không hỏi được.
    `count` phải khớp số PMID trả về (esearch cắt `idlist` ở 20) — lệch là không đếm được, không đoán."""
    url = ESEARCH_PUBMED_URL + urllib.parse.quote('"%s"[doi]' % doi, safe="")
    last_err = None
    for attempt in range(retries + 1):
        try:
            with source_urlopen(url, timeout=15) as r:
                raw = r.read().decode("utf-8", "replace")
            j = json.loads(raw)
            es = j.get("esearchresult") if isinstance(j, dict) else None
            ids = es.get("idlist") if isinstance(es, dict) else None
            if not isinstance(ids, list):
                raise ValueError("PubMed esearch không trả idlist (nghi trang chặn/quá tải)")
            ids = [str(x).strip() for x in ids]
            if str(es.get("count", "")).strip() != str(len(ids)):
                return None, "PubMed esearch báo %s bản ghi nhưng trả %d PMID" % (es.get("count"), len(ids))
            return ids, ""
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None, "PubMed esearch lỗi: %s" % e
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None, "PubMed esearch lỗi: %s" % e
    return None, "PubMed esearch hết lượt thử lại (%s)" % last_err


def tra_pmid_theo_doi(doi, retries=2):
    """PMID mà PubMed xác nhận cho DOI. Trả (pmid, tiêu đề) khi nhận; (None, lý do) khi không.

    Nhận khi và chỉ khi esearch trả ĐÚNG MỘT PMID VÀ DOI PubMed ghi cho PMID đó (esummary `articleids`/`elocationid`,
    hoặc Europe PMC SRC:MED khi NCBI chặn — đúng đường `verify_pmid_online`) trùng DOI cần kiểm sau `chuan_hoa_doi`."""
    dich = chuan_hoa_doi(doi)
    if not re.fullmatch(r"10\.\d{4,9}/\S+", dich):
        return None, "không phải DOI"
    ids, ly_do = _esearch_pmid_theo_doi(dich, retries=retries)
    if ids is None:
        return None, ly_do
    if len(ids) != 1:
        return None, "PubMed trả %d bản ghi cho DOI (luật nhận: đúng 1)" % len(ids)
    pmid = ids[0]
    if not pmid.isdigit():
        return None, "PubMed trả PMID lạ %r" % pmid
    ok, tieu_de, _nam = verify_pmid_online(pmid, retries=retries)
    if ok is not True:
        return None, "không đọc được bản ghi PMID %s (%s)" % (pmid, tieu_de)
    doi_pubmed = (_DOI_CUA_PMID.get(pmid) or {}).get("doi", "")
    if doi_pubmed != dich:
        return None, "PMID %s mang DOI %r, không phải DOI cần kiểm" % (pmid, doi_pubmed or "(PubMed không ghi DOI)")
    return pmid, tieu_de or ""


def _doi_vang_crossref(doi, retries=2):
    """Crossref trả 404: hỏi PubMed theo `tra_pmid_theo_doi`. Nhận ⇒ (True, mô tả kèm PMID); không ⇒ (False, …)."""
    pmid, mo_ta = tra_pmid_theo_doi(doi, retries=retries)
    if pmid:
        _PMID_CUA_DOI_QUA_PUBMED[chuan_hoa_doi(doi)] = pmid
        return True, "qua PubMed PMID %s (Crossref 404) — %s" % (pmid, mo_ta)
    return False, "DOI không tồn tại trên Crossref (404); PubMed không xác nhận: %s" % mo_ta


def nguon_xac_minh_doi(doi):
    """Lần `verify_doi_online` GẦN NHẤT của DOI này được nhận theo đường nào: ("pubmed", PMID) khi Crossref 404 và
    PubMed xác nhận; ngược lại ("crossref", ""). Chỉ có nghĩa ngay SAU một lần `verify_doi_online` trả True cho DOI
    đó."""
    pmid = _PMID_CUA_DOI_QUA_PUBMED.get(chuan_hoa_doi(doi))
    return ("pubmed", pmid) if pmid else ("crossref", "")


def verify_doi_online(doi, retries=2):
    """Tri-state (True/False/None), phân giải DOI qua Crossref API (miễn phí, không cần key).
    Vá 2026-07-12: trước đây DOI chỉ kiểm ĐỊNH DẠNG (regex), không bao giờ phân giải thật —
    DOI bịa đúng định dạng (vd '10.1136/ard-2024-225452') PASS sạch qua cổng. Tái hiện thật:
    EBM_MASTER card EVID-2026-0270 mang DOI này, 404 khi tự tay tra doi.org/Crossref.
    Cùng nguyên tắc fail-closed như verify_pmid_online — lỗi mạng KHÔNG được coi là đã xác minh.
    Vá 30/11/2026: Crossref 404 ⇒ hỏi PubMed (`_doi_vang_crossref`, xem khối `_PMID_CUA_DOI_QUA_PUBMED`); vẫn trả 2
    phần tử — muốn biết DOI đã được nhận theo đường nào thì gọi `nguon_xac_minh_doi` ngay sau đó."""
    _PMID_CUA_DOI_QUA_PUBMED.pop(chuan_hoa_doi(doi), None)
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    last_err = None
    for attempt in range(retries + 1):
        try:
            with source_urlopen(url, timeout=15) as r:
                j = json.loads(r.read().decode("utf-8"))
            title = "; ".join(j.get("message", {}).get("title", []) or [])
            return True, title
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return _doi_vang_crossref(doi, retries)
            last_err = e
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None, "lỗi mạng: %s" % e
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None, "lỗi mạng: %s" % e
    return None, "lỗi mạng: hết lượt thử lại (%s)" % last_err


# ── Miền CHẶN trình khách tự động (thêm 24/09/2026) ──────────────────────────────────────────────
# Khai báo TƯỜNG MINH kèm bằng chứng — không suy đoán theo mã lỗi. Với các miền này, HTTP MA_CHAN_TU_DONG
# của lượt kiểm tự động KHÔNG phải bằng chứng link chết: www.fda.gov trả 404 cho urllib (User-Agent
# SOURCE_GATE_USER_AGENT) với trang Drug Safety Communication về alli/orlistat, trong khi trình duyệt
# thật mở được đúng trang, đúng tiêu đề (kiểm 24/09/2026). Cổng KHÔNG giả dạng trình duyệt để lách
# chặn. Thay vào đó nó đòi bằng chứng đã mở bằng TRÌNH DUYỆT THẬT, ghi trong SO_URL_TRINH_DUYET cạnh
# dashboard, còn hạn URL_TRINH_DUYET_HAN_NGAY ngày (cùng hạn «tồn tại» của sổ xác minh nguồn). Không có
# bằng chứng ⇒ vẫn «chưa xác minh» (strict-sources: lỗi cứng) — URL bịa hay link chết THẬT trên miền
# này không được lọt qua chỉ vì miền chặn kiểm tự động. Thêm miền mới: chỉ khi đã có bằng chứng tương tự.
MIEN_CHAN_TRUY_CAP_TU_DONG = {
    "www.fda.gov": "24/09/2026 — HTTP 404 với urllib, trình duyệt mở được (trang alli/orlistat); 02/10/2026 — HTTP 401",
    "fda.gov": "như www.fda.gov",
    "www.ema.europa.eu": "21/10/2026 — HTTP 403 CloudFront «Request blocked» với urllib (VPN bật); trình duyệt mở được 3 trang PRAC, "
                         "đúng tiêu đề, khi VPN tắt",
    "ema.europa.eu": "như www.ema.europa.eu",
}
# EMA thêm 21/10/2026 (bác sĩ duyệt): KHÁC FDA ở chỗ EMA chặn theo IP THOÁT (CloudFront chặn IP của VPN, cả trình duyệt trong app
# cũng nhận «403 ERROR — Request blocked»), không theo trình khách. VPN BẬT là mặc định của bác sĩ và NCBI lại chặn IP Việt Nam ⇒
# trước bản sửa, mỗi gói EMA phải tắt VPN cho riêng bước cổng rồi bật lại (lô 20261018T143247-lo dừng 3 lần). Chiều an toàn giữ
# nguyên: 403 của miền này CHỈ đạt khi sổ trình duyệt có bằng chứng còn hạn ĐÚNG URL; lấy bằng chứng = tắt VPN, mở trang thật,
# `tools/xac_nhan_trinh_duyet.py --ghi`. Tắt VPN thì urllib nhận 200 và cổng đạt như mọi trang khác, không cần sổ.
# 401 thêm 02/10/2026: www.fda.gov đổi cách chặn — urllib nhận HTTP 401 Unauthorized và chính trình duyệt trong app cũng gặp
# trang chặn «Sorry! This resembles an automated request» (nút «I am not a bot» — KHÔNG bấm, không lách chặn). Trước bản sửa
# cổng đọc 401 thành «lỗi mạng» ⇒ lô `ops/orchestrator.py --cu-nhat 3 --online` dừng ở gói Orlistat dù bằng chứng trình duyệt
# 24/09 còn hạn. Chiều an toàn giữ nguyên: 401 của miền này vẫn CHỈ đạt khi sổ trình duyệt có bằng chứng còn hạn đúng URL;
# 401 của miền KHÔNG khai báo vẫn là «lỗi mạng» (không xác minh được), không bao giờ thành đạt.
MA_CHAN_TU_DONG = (401, 403, 404, 410)
SO_URL_TRINH_DUYET = "url-xac-minh-trinh-duyet.json"
URL_TRINH_DUYET_HAN_NGAY = 180


def mien_chan_tu_dong(url):
    """Tên máy chủ (đã khai báo trong MIEN_CHAN_TRUY_CAP_TU_DONG) của `url`; None nếu không thuộc."""
    try:
        host = (urllib.parse.urlparse(url).hostname or "").lower()
    except ValueError:
        return None
    return host if host in MIEN_CHAN_TRUY_CAP_TU_DONG else None


def xac_minh_url_bang_trinh_duyet(url, duong_dashboard, hom_nay=None):
    """Tra sổ bằng chứng mở bằng trình duyệt thật (SO_URL_TRINH_DUYET, cùng thư mục dashboard).

    Trả (True, mô tả) khi có ÍT NHẤT một mục hợp lệ còn hạn cho đúng `url`; ngược lại (None, lý do).
    Không bao giờ trả False: sổ chỉ ghi THÀNH CÔNG, vắng mục nghĩa là CHƯA xác minh, không phải link chết.
    Mục hợp lệ: `tieu_de` (tiêu đề trang thật, ≥ 10 ký tự) · `cach` (cách kiểm) · `ngay` YYYY-MM-DD
    không ở tương lai và không quá URL_TRINH_DUYET_HAN_NGAY ngày."""
    hom_nay = hom_nay or date.today()
    tep = _tep_canh(duong_dashboard, SO_URL_TRINH_DUYET)
    try:
        du_lieu = json.loads(tep.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "chưa có %s cạnh dashboard" % SO_URL_TRINH_DUYET
    except (OSError, ValueError) as e:
        return None, "%s đọc không được (%s)" % (SO_URL_TRINH_DUYET, type(e).__name__)
    ds = du_lieu.get("muc") if isinstance(du_lieu, dict) else None
    if not isinstance(ds, list):
        return None, "%s thiếu danh sách 'muc'" % SO_URL_TRINH_DUYET
    ly_do = "chưa có mục cho URL này trong %s" % SO_URL_TRINH_DUYET
    for m in ds:
        if not isinstance(m, dict) or str(m.get("url", "")).strip() != url:
            continue
        tieu_de = str(m.get("tieu_de", "")).strip()
        try:
            ngay = date.fromisoformat(str(m.get("ngay", "")).strip())
        except ValueError:
            ly_do = "mục trong %s có ngày sai định dạng (cần YYYY-MM-DD)" % SO_URL_TRINH_DUYET
            continue
        if len(tieu_de) < 10 or not str(m.get("cach", "")).strip():
            ly_do = "mục trong %s thiếu tiêu đề trang thật (≥ 10 ký tự) hoặc cách kiểm" % SO_URL_TRINH_DUYET
            continue
        if ngay > hom_nay:
            ly_do = "mục trong %s ghi ngày ở tương lai" % SO_URL_TRINH_DUYET
            continue
        if (hom_nay - ngay).days > URL_TRINH_DUYET_HAN_NGAY:
            ly_do = ("bằng chứng trình duyệt ngày %s đã quá %d ngày — mở lại để xác nhận"
                     % (ngay.isoformat(), URL_TRINH_DUYET_HAN_NGAY))
            continue
        return True, "đã mở bằng trình duyệt ngày %s («%s»)" % (ngay.isoformat(), tieu_de[:80])
    return None, ly_do


def _ket_luan_mien_chan(url, mien, ma, duong_dashboard):
    """Kết luận cho URL thuộc miền chặn kiểm tự động khi lượt kiểm tự động bị trả `ma`."""
    goc = "%s chặn trình khách tự động (HTTP %d) — KHÔNG phải bằng chứng link chết" % (mien, ma)
    if duong_dashboard is None:
        return None, goc + "; mở bằng trình duyệt thật để xác nhận"
    ok, info = xac_minh_url_bang_trinh_duyet(url, duong_dashboard)
    if ok:
        return True, "%s; %s" % (goc, info)
    return None, ("%s; %s. Mở URL bằng trình duyệt thật: đúng trang thì ghi {url, tieu_de, ngay, cach} vào "
                  "%s cạnh dashboard; trình duyệt cũng không mở được thì là link chết thật — sửa URL."
                  % (goc, info, SO_URL_TRINH_DUYET))


def verify_url_online(url, retries=2, duong_dashboard=None):
    """Tri-state (True/False/None) — kiểm URL THẬT SỰ mở được (không chỉ đúng định dạng).

    SỬA 2026-07-22 (vòng lặp kiểm tra-hoàn thiện vòng 10, phát hiện MEDIUM): trước đây một
    item chỉ khai `url` (không pmid/doi) KHÔNG BAO GIỜ được xác minh online dù chạy --online —
    toàn bộ khối --online chỉ lặp qua `pmids`/`dois`, biến `url` không xuất hiện ở đó. Nay thêm
    nhánh thứ 3 cùng nguyên tắc fail-closed như PMID/DOI: lỗi mạng/timeout KHÔNG được coi là
    "đã xác minh". Chỉ GET nhẹ (không tải toàn bộ nội dung) — đủ để xác nhận URL còn tồn tại,
    không phải 404/hỏng.

    SỬA 2026-09-24: URL thuộc MIEN_CHAN_TRUY_CAP_TU_DONG bị trả MA_CHAN_TU_DONG (401/403/404/410) thì KHÔNG kết luận link
    chết mà tra bằng chứng trình duyệt thật (`duong_dashboard` = đường dẫn dashboard để tìm sổ)."""
    last_err = None
    for attempt in range(retries + 1):
        try:
            with source_urlopen(url, timeout=15) as r:
                r.read(256)  # chỉ đọc vài trăm byte đầu — đủ xác nhận kết nối/status, không tải hết
                status = getattr(r, "status", None) or r.getcode()
            return True, "HTTP %s" % status
        except urllib.error.HTTPError as e:
            mien = mien_chan_tu_dong(url)
            if mien and e.code in MA_CHAN_TU_DONG:
                return _ket_luan_mien_chan(url, mien, e.code, duong_dashboard)
            if e.code in (404, 410):
                return False, "URL không tồn tại (HTTP %d)" % e.code
            last_err = e
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None, "lỗi mạng: %s" % e
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None, "lỗi mạng: %s" % e
    return None, "lỗi mạng: hết lượt thử lại (%s)" % last_err


def _year_of(text):
    """Trích năm 4 chữ số đầu tiên trong chuỗi (dateVersion item hoặc pubdate PubMed)."""
    m = re.search(r"\b(19|20)\d{2}\b", text or "")
    return int(m.group(0)) if m else None


def _nam_phien_ban_khai(date_version):
    """Tập năm phiên bản mà item KHAI trong dateVersion — để so với năm PubMed thật.

    Vá 16/12/2026: trước đây chỉ lấy năm ĐẦU TIÊN ⇒ item gom hai bài của cùng một thử nghiệm
    (`dateVersion:'2007-10; 2009-10'`, PMID 17890232 + 19850703) bị báo «nhầm phiên bản» cho
    bài 2009 dù chính item đã khai 2009. Chỉ mở rộng cho DANH SÁCH ở PHẦN ĐẦU chuỗi (trước «(»
    và trước ghi chú « — »): phần sau là năm KHÔNG phải phiên bản đang trích — «thay bản BSR
    2017/2018», «bản trước 2019», «đã kiểm phiên bản 07/11/2026», «tìm y văn tới 11/2024» — nhận
    các năm đó sẽ để lọt đúng lỗi trích nhầm bản cũ mà luật này bắt. Ngày dạng dd/mm/yyyy hoặc
    mm/yyyy ở phần đầu cũng bỏ (ngày kiểm/ngày tìm, không phải năm xuất bản). Năm đầu tiên của
    cả chuỗi LUÔN nằm trong tập (giữ nguyên hành vi cũ — tập mới chỉ rộng hơn, không hẹp hơn).
    """
    nam = []
    dau = _year_of(date_version)
    if dau:
        nam.append(dau)
    phan_dau = re.split(r"\(|\s[\u2014\u2013]\s", date_version or "", maxsplit=1)[0]
    phan_dau = re.sub(r"\b\d{1,2}/(?:\d{1,2}/)?(?:19|20)\d{2}\b", " ", phan_dau)
    for m in re.finditer(r"\b(19|20)\d{2}\b", phan_dau):
        y = int(m.group(0))
        if y not in nam:
            nam.append(y)
    return nam


_TITLE_STOPWORDS = {
    "with", "from", "that", "this", "were", "have", "been", "into", "their",
    "after", "among", "during", "study", "using", "versus", "associated",
    "effect", "effects", "outcomes", "outcome", "results", "patients", "adults",
    "randomized", "controlled", "clinical", "trial", "review", "systematic",
    "analysis", "cohort", "based", "compared", "comparison", "national",
}


def _significant_words(text):
    return {w for w in re.findall(r"[A-Za-z]{4,}", (text or "").lower())} - _TITLE_STOPWORDS


def _find_reference_entry_for_pmid(ch, pmid):
    """Tìm entry trong references[] của item có nhắc đúng PMID này (chuỗi số PMID
    xuất hiện nguyên vẹn trong entry). Trả về entry hoặc None nếu references[]
    không có entry nào nhắc PMID này (thiếu hẳn, không phải chỉ thiếu tiêu đề)."""
    for r in array_field(ch, "references"):
        if pmid in r:
            return r
    return None


def _reference_entry_missing_title(ref_entry, real_title):
    """True nếu entry references[] tìm được cho PMID này QUÁ NGẮN để chứa trọn tiêu
    đề gốc — dùng ĐỘ DÀI KÝ TỰ, không đếm từ, vì đếm từ dễ sai khi tác giả/tạp chí
    dài (vd nhiều đồng tác giả) tự nhiên vượt ngưỡng dù thực sự thiếu tiêu đề. Bất
    biến: nếu entry CHỨA trọn tiêu đề, entry phải dài ít nhất gần bằng tiêu đề đó
    (còn cộng thêm tác giả/tạp chí/năm/PMID) — nên entry ngắn hơn tiêu đề rõ rệt là
    bằng chứng CHẮC CHẮN (không phải suy đoán) rằng tiêu đề không nằm trong đó."""
    if not ref_entry or not real_title:
        return False
    return len(ref_entry) < len(real_title) * 0.5


def _title_overlap_ratio(real_title, item_text):
    """Tỷ lệ từ có nghĩa trong TIÊU ĐỀ THẬT (PubMed) xuất hiện đâu đó trong nội dung item
    (title/action/summary/references — references[] thường chứa nguyên văn câu trích dẫn kèm
    tiêu đề gốc). Dò TRÁO TRÍCH DẪN (PMID có thật nhưng LẠC ĐỀ) — verify_pmid_online() chỉ xác
    nhận PMID TỒN TẠI trên PubMed, KHÔNG xác nhận PMID đó nói đúng chủ đề item (audit 2026-07-11:
    tái hiện thật — PMID có thật của một bài không liên quan vẫn PASS sạch qua --online). Heuristic
    thô theo từ khóa TIẾNG ANH (không NLP/không đối chiếu ngữ nghĩa) — item viết tiếng Việt nên chỉ
    khớp qua các đoạn tiếng Anh chép nguyên văn trong references[].

    ⚠️ overlap thấp KHÔNG tự động nghĩa là "tráo trích dẫn" — nơi GỌI hàm này (main(), quanh dòng
    "overlap = _title_overlap_ratio(...)") PHẢI dùng `_title_mismatch_message()` để dựng thông điệp,
    KHÔNG tự viết "NGHI TRÁO PMID" thẳng từ overlap thấp. Hàm đó phân biệt "references[] thiếu tiêu
    đề gốc" (entry quá ngắn để chứa trọn tiêu đề — không đủ dữ liệu để phán, KHÔNG PHẢI bằng chứng
    tráo) khỏi "nghi tráo thật" (entry đủ dài mà vẫn không khớp). Vá 2026-08-24 sau khi đo thực
    nghiệm 8/8 lỗi cứng liên tiếp của một đợt quét 67 dashboard đều là trường hợp thứ nhất, 0 là
    tráo PMID thật — heuristic gốc (chỉ overlap < 0.25) đẩy CẢ HAI trường hợp vào cùng một thông
    điệp "NGHI TRÁO PMID" khiến mỗi lần đều phải điều tra tốn kém để xác nhận không phải tráo."""
    sig = _significant_words(real_title)
    if len(sig) < 2:
        return 1.0  # tiêu đề quá ngắn/toàn hư từ — không đủ tín hiệu, coi như qua (tránh cảnh báo giả)
    text_low = (item_text or "").lower()
    hits = sum(1 for w in sig if w in text_low)
    return hits / len(sig)


def _title_mismatch_message(iid, pmid, real_title, ch, overlap):
    """Dựng thông điệp khi overlap tiêu đề thấp — TÁCH riêng khỏi mức độ nghiêm trọng
    (caller tự quyết định errors/warns theo --strict-sources, hàm này KHÔNG đổi mức độ
    chặn) để hai nhánh dễ test độc lập, không cần gọi mạng. Xem docstring
    `_title_overlap_ratio()` để biết lý do có hai nhánh."""
    ref_entry = _find_reference_entry_for_pmid(ch, pmid)
    if ref_entry and _reference_entry_missing_title(ref_entry, real_title):
        return (
            "[%s] PMID %s tồn tại thật, references[] có nhắc PMID này nhưng "
            "entry quá ngắn để chứa tiêu đề gốc (%d ký tự entry vs %d ký tự "
            "tiêu đề thật) — KHÔNG ĐỦ DỮ LIỆU để xác nhận khớp chủ đề, không "
            "phải bằng chứng tráo. Tiêu đề PubMed thật: \"%s\". Sửa: bổ sung "
            "nguyên văn tiêu đề gốc (đã xác minh qua PubMed) vào references[], "
            "KHÔNG đổi pmid/doi."
            % (iid, pmid, len(ref_entry), len(real_title), real_title[:120])
        )
    return (
        "[%s] PMID %s tồn tại thật trên PubMed nhưng tiêu đề KHÔNG khớp nội dung "
        "item (trùng %.0f%% từ khóa có nghĩa) — NGHI TRÁO PMID (lạc đề). Tiêu đề "
        "PubMed thật: \"%s\"." % (iid, pmid, overlap * 100, real_title[:120])
    )


def main():
    configure_utf8_stdio()

    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--online", action="store_true",
                    help="xác minh PMID qua NCBI + DOI qua Crossref trên mạng, và so năm "
                         "PubMed thật với dateVersion item khai (vá 2026-07-12)")
    ap.add_argument("--strict-sources", action="store_true",
                    help="bật cổng nguồn nghiêm ngặt: bắt DATA.standards, ngày tìm kiếm còn mới, "
                         "nguồn tìm kiếm ≥2, references[], và chặn apply nếu chứng cứ yếu/không phân hạng")
    ap.add_argument("--check-topic", action="store_true",
                    help="gọi Claude API chấm mỗi item có đúng chủ đề dashboard không (cần "
                         "ANTHROPIC_API_KEY; tốn 1 lượt gọi API/dashboard)")
    a = ap.parse_args()

    html = open(a.file, encoding="utf-8").read()
    errors, warns, oks = [], [], []

    # 1) Disclaimer
    if DISCLAIMER in html:
        oks.append("Có disclaimer \"%s\"." % DISCLAIMER)
    else:
        errors.append("THIẾU disclaimer \"%s\"." % DISCLAIMER)

    data = extract_data_block(html)
    if not data:
        errors.append("Không tìm thấy khối const DATA.")
        return report(errors, warns, oks)

    kiem_parse_chat(html, errors, warns, oks)
    kiem_khoa_summary(data, errors, warns, oks)
    kiem_hinh_anh(html, a.file, errors, warns, oks)

    kind = meta_kind(data)
    is_tool = kind in {"cong-cu", "cong-cu-ho-tro", "tool"}

    # 2b) MỤC VÔ HÌNH (vá 17/11/2026, BH182). split_items chỉ nhận `{id:` KHÔNG nháy. Mục viết kiểu khoá có nháy
    # (`{"id": …}` / `{'id': …}`) vẫn HIỂN THỊ trên trang (trình duyệt đọc được) nhưng MỌI luật cấp mục bên dưới, quét
    # lạc chủ đề và cầu nạp sổ cái hub đều KHÔNG thấy nó — và cổng vẫn báo PASS. Ca thật: VKDT_TamThanKinh_20261113
    # ITEM-63…68 (thêm 05/11) chưa từng được kiểm PMID / rút bài / DOI. Không dạy riêng bộ tách này đọc thêm kiểu nháy:
    # còn nhiều bộ parse khác (Word, bản đọc, cầu nạp hub) cùng giả định — nên CHẶN CỨNG, buộc dữ liệu về MỘT kiểu
    # mà mọi công cụ đều đọc được.
    an = re.findall(r"""\{\s*["']id["']\s*:\s*["']([^"']*)["']""", data)
    if an:
        errors.append("%d mục viết kiểu khoá có nháy ({\"id\": …}) — cổng, quét lạc chủ đề và sổ cái hub KHÔNG nhìn "
                      "thấy, mọi luật cấp mục bỏ qua chúng: %s. Viết lại đúng kiểu {id:'…', title:'…'} như mọi mục "
                      "khác." % (len(an), ", ".join(an[:8])))

    items = split_items(data)

    # 2c) MỤC BỊ GỘP (vá 05/12/2026, BH187) — bất biến BH182 để lại: mọi đối tượng mục phải được bộ tách nhận, đếm bằng
    # một phép KHÔNG phụ thuộc bộ tách. `split_items` chỉ cắt ở `{` ngay sau là `id:`; mục khai khoá khác TRƯỚC `id`
    # bị gộp vào mục đứng trước — vẫn hiện trên trang, nhưng mọi luật cấp mục, sổ cái hub (cầu nạp cùng mốc) và sản
    # phẩm phái sinh bỏ qua. Như 2b: KHÔNG dạy riêng bộ tách này (các bộ parse khác cùng giả định) — CHẶN CỨNG, buộc
    # dữ liệu về MỘT kiểu: `id` là khoá ĐẦU TIÊN. Mục khoá có nháy đã do 2b chặn nên không đếm lại ở đây.
    muc_that, mang_dong = muc_theo_ngoac(data)
    if muc_that is not None:
        can_tach = [m for m in muc_that if not m[2]]
        gop = [(m[0] or "mục thứ %d không có id" % (k + 1)) for k, m in enumerate(can_tach) if not m[1]]
        if not mang_dong:
            warns.append("Không đếm được mục bằng cân ngoặc (mảng items chưa đóng trong khối DATA đã lấy) — luật 2c "
                         "«mục bị gộp» CHƯA ĐO ĐƯỢC trên bản này, không phải đạt.")
        elif gop:
            errors.append("%d mục trong items[] không mở đầu bằng khoá id — bộ tách của cổng, cầu nạp sổ cái hub và "
                          "sản phẩm phái sinh chỉ cắt ở `{id:` nên GỘP chúng vào mục đứng trước: mọi luật cấp mục bỏ "
                          "qua, sổ cái thiếu thẻ: %s. Đưa id lên làm khoá ĐẦU TIÊN ({id:'ITEM-xx', …}) — không đổi nội "
                          "dung." % (len(gop), ", ".join(gop[:12]) + (" …" if len(gop) > 12 else "")))
        elif len(can_tach) != len(items):
            errors.append("Bộ tách cắt items[] thành %d đoạn nhưng mảng có %d mục (đếm cân ngoặc) — có đối tượng con "
                          "hoặc chuỗi chứa `{id:` nằm TRONG một mục, làm mục đó bị cắt cụt và sinh mục ma. Đổi tên khoá id "
                          "của đối tượng con / viết lại chuỗi." % (len(items), len(can_tach)))

    if not items:
        if is_tool:
            # Chống lỗ hổng: dashboard CHỨNG CỨ đội lốt kind:'cong-cu' + items[] rỗng để né cổng truy nguyên.
            masq = re.search(r"gradeLevel|\bdecision\s*:|\bpmid\s*:|\bdoi\s*:", data, re.I)
            if masq:
                warns.append(
                    "kind=%r (miễn thẻ chứng cứ) NHƯNG khối DATA chứa dấu hiệu thẻ chứng cứ "
                    "(%r) với items[] rỗng → NGHI chứng cứ đội lốt công cụ, RÀ TAY." % (kind, masq.group(0))
                )
            oks.append("Loại CÔNG CỤ HỖ TRỢ (kind=%r): items[] rỗng là HỢP LỆ — "
                       "không bắt buộc thẻ chứng cứ (vẫn kiểm disclaimer/PII/nội dung)." % kind)
        else:
            errors.append("Không tách được item nào trong items[].")
    oks.append("Số item: %d." % len(items))

    pmids = []
    dois = []
    urls_only = []
    for ch in items:
        iid = field(ch, "id") or "(?)"
        pmid = field(ch, "pmid")
        doi = field(ch, "doi")
        url = field(ch, "url")
        grade = field(ch, "gradeLevel")
        dec = field(ch, "decision")
        date_version = field(ch, "dateVersion")
        if not (pmid or doi or url):
            errors.append("[%s] THIẾU định danh truy nguyên (pmid/doi/url)." % iid)
        if doi and not DOI_RE.match(doi.strip()):
            errors.append("[%s] DOI sai định dạng (nghi bịa/gõ sai): %r" % (iid, doi))
        if pmid and not PMID_RE.match(pmid.strip()):
            errors.append("[%s] PMID sai định dạng (nghi bịa/gõ sai): %r" % (iid, pmid))
        # Audit 2026-07-11: url được chấp nhận ngang pmid/doi để qua cổng truy nguyên
        # nhưng trước đây KHÔNG kiểm định dạng gì — chỉ kiểm scheme http(s) + có host,
        # KHÔNG phân giải thật (không đủ để xác nhận URL tồn tại, chỉ chặn chuỗi rác rõ ràng).
        if url and not pmid and not doi:
            u = urllib.parse.urlparse(url.strip())
            if u.scheme not in ("http", "https") or not u.netloc:
                errors.append("[%s] url không đúng định dạng (thiếu scheme http(s) hoặc host): %r"
                              % (iid, url))
            else:
                urls_only.append((iid, url.strip()))
        if pmid:
            pmids.append((iid, pmid, ch, date_version))
        if doi and DOI_RE.match(doi.strip()):
            dois.append((iid, doi.strip(), date_version))
        if grade not in VALID_GRADE:
            errors.append("[%s] gradeLevel không hợp lệ: %r (cần %s)." % (iid, grade, VALID_GRADE))
        if dec not in VALID_DECISION:
            errors.append("[%s] decision không hợp lệ: %r (cần %s)." % (iid, dec, VALID_DECISION))
        if "references" not in ch:
            warns.append("[%s] không thấy references[]." % iid)
        kiem_rob(ch, iid, warns)

    if a.strict_sources:
        se, sw, so = strict_source_checks(data, items)
        errors.extend(se)
        warns.extend(sw)
        oks.extend(so)
        if not a.online:
            warns.append("--strict-sources đang chạy offline: đã kiểm hợp đồng nguồn, nhưng chưa phân giải thật PMID/DOI. Dashboard thật nên chạy thêm --online.")
        kiem_toan_van_apply(items, _tep_canh(a.file, "toan_van_oa"), errors, warns, oks,
                            ten_dashboard=Path(a.file).stem)
        kiem_doc_nguon_chinh_thuc_apply(items, _tep_canh(a.file, "toan_van_oa"), errors, warns, oks,
                                        ten_dashboard=Path(a.file).stem)
        kiem_provenance_goi_moi(data, errors, warns, oks, ten_tep=a.file)

    # 2) PII (heuristic — chỉ cảnh báo)
    pii = nghi_pii(html)
    if pii:
        warns.append("Nghi PII (RÀ TAY): %s" % ", ".join(sorted(set(pii))[:8]))
    else:
        oks.append("Không thấy mẫu PII rõ ràng.")

    # 3) Xác minh PMID/DOI online
    if a.online and pmids:
        oks.append("Đang xác minh %d PMID trên PubMed…" % len(set(p for _, p, _, _ in pmids)))
        seen = {}
        net_calls = 0
        for iid, p, ch, date_version in pmids:
            if p in seen:
                ok, info, pubdate = seen[p]
            else:
                # Giãn cách ~3 req/s (NCBI E-utilities không key) để tránh TỰ gây rate-limit
                # khi quét nhiều PMID liên tiếp, thay vì chỉ phản ứng bằng retry sau đó.
                if net_calls:
                    time.sleep(0.34)
                net_calls += 1
                ok, info, pubdate = verify_pmid_online(p)
                seen[p] = (ok, info, pubdate)
            if ok is True:
                oks.append("[%s] PMID %s ✓ %s" % (iid, p, info[:90]))
                # Vá (vòng kế tiếp 2026-07-11): dò TRÁO TRÍCH DẪN — PMID có thật nhưng tiêu đề
                # PubMed KHÔNG khớp nội dung item (đã tái hiện thật: PMID không liên quan vẫn
                # PASS sạch). Tính LẠI theo TỪNG item (không dùng cache) vì cùng 1 PMID có thể bị
                # gán nhầm cho nhiều item khác chủ đề nhau. Chỉ cảnh báo — RÀ TAY, không tự chặn.
                overlap = _title_overlap_ratio(info, ch)
                if overlap < 0.25:
                    # VÁ 2026-08-24 (Sprint 10, kiểm bằng thực nghiệm 8/8 ca): overlap thấp
                    # KHÔNG chỉ do lạc đề — heuristic đếm từ khóa TIẾNG ANH, mà dashboard viết
                    # TIẾNG VIỆT, nên khi references[] chỉ ghi "Tác giả. Tạp chí. Năm. PMID X."
                    # (thiếu tiêu đề gốc) thì overlap luôn thấp DÙ PMID hoàn toàn đúng. Đo thật
                    # trên 8 lỗi cứng liên tiếp của đợt quét 67 dashboard: cả 8 đều là trường hợp
                    # này, 0 là tráo PMID thật. `_title_mismatch_message()` phân biệt bằng ĐỘ DÀI
                    # entry references chứa đúng PMID. KHÔNG nới lỏng mức độ nghiêm ngặt:
                    # strict-sources vẫn chặn ở CẢ hai nhánh — chỉ sửa THÔNG ĐIỆP cho đúng bản
                    # chất, để lần sau không cần điều tra tốn agent mới biết cách sửa (bổ sung
                    # tiêu đề) khác với cách sửa khi thật sự tráo (đổi PMID).
                    msg = _title_mismatch_message(iid, p, info, ch, overlap)
                    if a.strict_sources:
                        errors.append(msg + " Strict-sources: lỗi cứng, không phát hành.")
                    else:
                        warns.append(msg + " RÀ TAY, không tự gỡ.")
                # Vá 2026-07-12: "đúng họ guideline, sai phiên bản/năm" — overlap từ khóa cao
                # (cùng tên guideline lặp lại qua các năm) nên heuristic trên KHÔNG bắt được;
                # so trực tiếp năm PubMed thật với dateVersion item khai. Dung sai 1 năm (in
                # ấn/epub lệch nhau là bình thường). Item khai NHIỀU phiên bản ở phần đầu
                # dateVersion ('2007-10; 2009-10') ⇒ khớp khi gần MỘT năm đã khai (vá 16/12/2026).
                real_year = _year_of(pubdate)
                decl_years = _nam_phien_ban_khai(date_version)
                if real_year and decl_years and min(abs(real_year - y) for y in decl_years) > 1:
                    msg = (
                        "[%s] PMID %s xuất bản THẬT năm %d nhưng item khai dateVersion=%s — "
                        "NGHI TRÍCH DẪN NHẦM PHIÊN BẢN/năm của cùng họ guideline."
                        % (iid, p, real_year, date_version)
                    )
                    if a.strict_sources:
                        errors.append(msg + " Strict-sources: lỗi cứng, không phát hành.")
                    else:
                        warns.append(msg + " RÀ TAY, không tự sửa.")
            elif ok is False:
                errors.append("[%s] PMID %s KHÔNG phân giải: %s" % (iid, p, info))
            else:
                # Vá 2026-07-11 (vòng 9): trước đây vào warns — --online có thể PASS dù
                # KHÔNG PMID nào thực sự được xác nhận (fail-open: PMID bịa lọt qua y hệt
                # PMID thật nếu quét đúng lúc PubMed lỗi/mất mạng). Fail-closed: không xác
                # minh được = không cho qua cổng --online (đúng ý nghĩa "đã xác minh").
                errors.append("[%s] PMID %s CHƯA XÁC MINH ĐƯỢC (%s) — --online yêu cầu xác "
                              "nhận được mới PASS, không coi lỗi mạng là đã xác minh." % (iid, p, info))
    elif pmids:
        oks.append("Có %d PMID (chạy --online để xác minh phân giải)." % len(set(p for _, p, _, _ in pmids)))

    # 3b) Xác minh DOI online qua Crossref (vá 2026-07-12 — xem docstring module: DOI bịa
    # đúng định dạng trước đây PASS sạch qua cổng, kể cả với --online).
    if a.online and dois:
        oks.append("Đang xác minh %d DOI qua Crossref (404 ⇒ hỏi PubMed: đúng 1 PMID mang đúng DOI)…"
                   % len(set(d for _, d, _ in dois)))
        seen_doi = {}
        net_calls_doi = 0
        for iid, d, date_version in dois:
            if d in seen_doi:
                ok, info = seen_doi[d]
            else:
                if net_calls_doi:
                    time.sleep(0.1)  # Crossref không công bố rate-limit cứng như NCBI, giãn nhẹ
                net_calls_doi += 1
                ok, info = verify_doi_online(d)
                seen_doi[d] = (ok, info)
            if ok is True:
                oks.append("[%s] DOI %s ✓ %s" % (iid, d, info[:90]))
            elif ok is False:
                errors.append("[%s] DOI %s KHÔNG phân giải qua Crossref: %s — nghi DOI bịa/sai."
                              % (iid, d, info))
            else:
                # Fail-closed như PMID — lỗi mạng khi tra Crossref không được coi là đã xác minh.
                msg = ("[%s] DOI %s CHƯA XÁC MINH ĐƯỢC qua Crossref (%s) — mạng lỗi hoặc "
                       "Crossref tạm ngưng." % (iid, d, info))
                if a.strict_sources:
                    errors.append(msg + " Strict-sources: lỗi cứng, không phát hành.")
                else:
                    warns.append(msg + " Rà lại thủ công.")
    elif dois:
        oks.append("Có %d DOI đúng định dạng (chạy --online để xác minh phân giải qua Crossref)."
                   % len(set(d for _, d, _ in dois)))

    # 3b′) Cặp PMID–DOI của CÙNG một mục phải trỏ CÙNG một bài (thêm 04/10/2026 — xem khối `_DOI_CUA_PMID`).
    if a.online and pmids:
        kiem_cap_pmid_doi(pmids, seen, a.strict_sources, errors, warns, oks)

    # 3c) Xác minh URL online (SỬA 2026-07-22, vòng lặp kiểm tra-hoàn thiện vòng 10, phát hiện
    # MEDIUM): item CHỈ có url (không pmid/doi) trước đây KHÔNG BAO GIỜ được xác minh online dù
    # chạy --online — nhánh này trước đây hoàn toàn không tồn tại. Cùng nguyên tắc fail-closed.
    if a.online and urls_only:
        oks.append("Đang xác minh %d url mở được…" % len(set(u for _, u in urls_only)))
        seen_url = {}
        net_calls_url = 0
        for iid, u in urls_only:
            if u in seen_url:
                ok, info = seen_url[u]
            else:
                if net_calls_url:
                    time.sleep(0.1)
                net_calls_url += 1
                ok, info = verify_url_online(u, duong_dashboard=a.file)
                seen_url[u] = (ok, info)
            if ok is True:
                oks.append("[%s] url %s ✓ %s" % (iid, u, info))
            elif ok is False:
                errors.append("[%s] url %s KHÔNG mở được: %s — nghi link chết/sai." % (iid, u, info))
            else:
                # Fail-closed như PMID/DOI — lỗi mạng không được coi là đã xác minh.
                msg = "[%s] url %s CHƯA XÁC MINH ĐƯỢC (%s) — mạng lỗi hoặc trang tạm ngưng." % (iid, u, info)
                if a.strict_sources:
                    errors.append(msg + " Strict-sources: lỗi cứng, không phát hành.")
                else:
                    warns.append(msg + " Rà lại thủ công.")
    elif urls_only:
        oks.append("Có %d url đúng định dạng, chỉ dùng url làm truy nguyên (chạy --online để "
                   "xác minh mở được)." % len(set(u for _, u in urls_only)))

    # 4) CHẤT LƯỢNG NỘI DUNG — chống rác abstract NGOẠI NGỮ / placeholder (xem dashboard_content_audit.py)
    try:
        import os as _os
        import sys as _sys
        _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
        import dashboard_content_audit as DCA
        iss = DCA.audit_file(a.file).get("issues", {})
        if iss.get("summary_foreign"):
            errors.append("Tóm tắt nhồi câu NGOẠI NGỮ (%d) — cần tổng hợp tiếng Việt: %s"
                          % (len(iss["summary_foreign"]), "; ".join(iss["summary_foreign"][:3])))
        if iss.get("items_action_foreign"):
            errors.append("%d item có 'action' là abstract NGOẠI NGỮ (phải là tổng hợp tiếng Việt): %s"
                          % (len(iss["items_action_foreign"]), ", ".join(iss["items_action_foreign"][:10])))
        if iss.get("items_action_empty"):
            warns.append("%d item 'action' rỗng/—: %s"
                         % (len(iss["items_action_empty"]), ", ".join(iss["items_action_empty"][:10])))
        if iss.get("items_vn_placeholder"):
            warns.append("%d item 'vn' (Áp dụng VN) chỉ là placeholder [CẦN…]/rỗng — nên bổ sung: %s"
                         % (len(iss["items_vn_placeholder"]), ", ".join(iss["items_vn_placeholder"][:10])))
        if not any(iss.values()):
            oks.append("Nội dung sạch: không có abstract ngoại ngữ / placeholder ở action·summary.")
    except Exception as e:
        warns.append("Không chạy được kiểm chất lượng nội dung: %s" % e)

    # 5) NGHI GÁN MỨC MÁY MÓC — toàn bộ item cùng gradeLevel='high' (vi phạm liêm chính R4)
    # Audit 2026-07-11: ngưỡng >=8 trước đây bỏ sót "chế độ nhanh" (3-7 item) — vẫn cùng
    # rủi ro nhưng mẫu nhỏ hơn nên hạ xuống WARN (không auto-chặn) thay vì ERROR cứng như n>=8.
    grades = [field(ch, "gradeLevel") for ch in items]
    n = len(items)
    if n >= 8:
        n_high = sum(1 for g in grades if g == "high")
        if n_high >= 0.9 * n:
            errors.append("NGHI GÁN MỨC MÁY MÓC: %d/%d item đều gradeLevel='high' — không nguồn nào "
                          "đồng loạt 'Cao'. Rà & chấm GRADE từng nguồn (RoB/GRADE thật)." % (n_high, n))
    elif 1 <= n < 8:
        # SỬA 2026-07-22 (vòng lặp kiểm tra-hoàn thiện vòng 10, phát hiện LOW): trước đây điều
        # kiện `3 <= n < 8` bỏ sót dashboard chỉ có 1-2 item — cùng bản chất nghi vấn (gán mức
        # không qua thẩm định thật) như trường hợp 3-7 item nhưng lại đi qua cổng này êm ru,
        # không cảnh báo gì. Hạ ngưỡng xuống n>=1 để nhất quán với chính lý do đã thêm nhánh
        # "chế độ nhanh" này (audit 2026-07-11): mẫu càng nhỏ, rủi ro gán mức máy móc càng khó
        # phân biệt với ngẫu nhiên, không phải lý do để BỎ QUA hoàn toàn.
        n_high = sum(1 for g in grades if g == "high")
        if n_high == n:
            warns.append("NGHI GÁN MỨC MÁY MÓC (mẫu nhỏ, %d item): tất cả đều gradeLevel='high' — "
                         "rà lại xem có thật sự đồng loạt 'Cao' không (RoB/GRADE thật)." % n)

    # 6) (--check-topic, opt-in) ĐỘ LIÊN QUAN CHỦ ĐỀ — gate kỹ thuật ở trên KHÔNG bắt được item
    # lạc chủ đề (vd bài sản khoa/nhi khoa lọt vào dashboard Tim mạch — đã gặp thật ở
    # TimMach_20260609, chỉ phát hiện được bằng đọc tay). Luôn CẢNH BÁO, không chặn cứng — phân
    # loại LLM có sai số, quyết định cuối thuộc bác sĩ. Bỏ qua êm nếu thiếu ANTHROPIC_API_KEY.
    if a.check_topic:
        try:
            import os as _os
            import sys as _sys
            _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
            import check_topic_relevance as CTR
            topic_result = CTR.check_dashboard_topic_relevance(a.file)
            if topic_result["status"] == "skipped":
                warns.append("Kiểm chủ đề (--check-topic): BỎ QUA — %s" % topic_result["message"])
            elif topic_result["status"] == "error":
                warns.append("Kiểm chủ đề (--check-topic): lỗi — %s" % topic_result["message"])
            else:
                # VÁ 17/11/2026: «uncertain» trước đây bị NUỐT — chỉ off_topic được đọc, nên dashboard có
                # mục LLM không đủ thông tin để kết luận vẫn in «đều khớp» (báo xanh giả, CLAUDE.md §0.2).
                # Lượt chạy thật đầu tiên (17/11) có 1 mục uncertain. Nay mỗi mức một dòng riêng.
                khong_chac = topic_result.get("uncertain") or []
                if topic_result["off_topic"]:
                    ids = ", ".join(it["id"] for it in topic_result["off_topic"])
                    warns.append(
                        "NGHI %d item LẠC CHỦ ĐỀ '%s' (LLM chấm, cần bác sĩ rà, KHÔNG tự gỡ): %s"
                        % (len(topic_result["off_topic"]), topic_result["topic"], ids)
                    )
                if khong_chac:
                    warns.append(
                        "Kiểm chủ đề: %d item KHÔNG CHẮC thuộc chủ đề '%s' (LLM không đủ thông tin để kết"
                        " luận — cần bác sĩ rà, KHÔNG tự gỡ): %s"
                        % (len(khong_chac), topic_result["topic"], ", ".join(khong_chac))
                    )
                if not topic_result["off_topic"] and not khong_chac:
                    oks.append("Kiểm chủ đề: %d/%d item đều khớp chủ đề dashboard."
                               % (topic_result["total_items"], topic_result["total_items"]))
        except Exception as e:
            warns.append("Không chạy được kiểm chủ đề: %s" % e)

    kiem_nguon_da_rut(a.file, errors, warns, oks)

    return report(errors, warns, oks)


# Dấu hiệu lỗi thuộc về MÁY/MẠNG, không phải về nguồn chứng cứ.
_DAU_HIEU_LOI_MANG = (
    "getaddrinfo failed",      # DNS không phân giải được tên miền
    "timed out",
    "lỗi mạng:",
    "Name or service not known",
    "Temporary failure in name resolution",
    "có thể bị block",
)


def _canh_bao_loi_mang(errors):
    """In cảnh báo riêng khi phần lớn lỗi cứng là do MẠNG chứ không phải do nguồn.

    VÌ SAO CÓ (12/08/2026): chạy `--online` ba lần liên tiếp trên CÙNG một dashboard
    ở máy Windows cho 13 → 3 → 6 lỗi cứng. Nguyên nhân là DNS của máy chỉ trỏ một
    server đang chập chờn, không phải nguồn chứng cứ có vấn đề. Nhưng báo cáo cũ
    gộp cả hai vào "✗ ... CHƯA XÁC MINH ĐƯỢC" và chốt "FAIL — n lỗi cứng", nên
    người đọc rất dễ kết luận sai theo CẢ HAI chiều: tưởng nguồn hỏng (trong khi
    nguồn có thể vẫn tốt), hoặc — nguy hiểm hơn — chạy lại vài lần tới khi may mắn
    ra ít lỗi rồi coi đó là đã xác minh.

    Cổng vẫn fail-closed như cũ (không hạ lỗi thành cảnh báo, không đổi mã thoát):
    "chưa xác minh được" vẫn là chưa xác minh. Chỗ này chỉ nói RÕ ràng buộc đó đến
    từ đâu, để kết quả không bị đọc thành nhận định về chất lượng chứng cứ.
    """
    mang = [e for e in errors if any(d in e for d in _DAU_HIEU_LOI_MANG)]
    if not mang:
        return
    print("")
    print("  ⓘ %d/%d lỗi cứng ở trên là do MÁY/MẠNG (DNS không phân giải được, quá thời"
          " gian chờ), KHÔNG phải kết luận về nguồn chứng cứ." % (len(mang), len(errors)))
    print("    → KHÔNG dùng lần chạy này để nói nguồn sai, cũng KHÔNG chạy lại nhiều lần")
    print("      rồi lấy lần ít lỗi nhất làm bằng chứng đã xác minh — kết quả sẽ khác nhau")
    print("      mỗi lần chạy và không tái lập được.")
    print("    → Sửa mạng/DNS rồi chạy lại tới khi số lỗi ổn định thì mới kết luận được.")


def _replacement_acknowledgement(duong_dan, record):
    """Xác nhận dashboard đã khai ĐỦ một bản ``Retraction and Replacement``.

    Chỉ trả mã item khi cùng item: trỏ đúng định danh bị ảnh hưởng, khai nguồn bị
    thay + thông báo thay thế, ghi rõ đang dùng bản sửa, và bị hạ về ``notyet``.
    Thiếu bất kỳ điều kiện nào đều trả ``None`` để cổng tiếp tục chặn fail-closed.
    """
    if not record.get("rut_va_thay"):
        return None
    try:
        html = Path(duong_dan).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    data = extract_data_block(html)
    if not data:
        return None

    def norm_identifier(value):
        value = str(value or "").strip().casefold()
        for prefix in ("https://doi.org/", "http://doi.org/", "doi.org/", "doi:"):
            if value.startswith(prefix):
                value = value[len(prefix):]
                break
        return value

    affected_type = str(record.get("loai") or "").strip()
    affected_value = norm_identifier(record.get("gia_tri"))
    notice = norm_identifier(record.get("thong_bao"))
    for chunk in split_items(data):
        if affected_type not in {"pmid", "doi"}:
            continue
        replaces_pmid = field(chunk, "replacesPmid")
        # Khớp theo HAI đường (vá 15/08/2026, ca ITEM-05 ViemGanB): (a) định danh
        # CHÍNH của item; hoặc (b) bản ghi loại pmid trùng `replacesPmid` — item
        # rút-và-thay chuẩn cố ý để pmid:"" và trỏ nguồn chính bằng DOI bản thay,
        # nên PMID bài gốc CHỈ xuất hiện ở replacesPmid; đòi nó nằm ở trường pmid
        # là đòi một điều khai báo đúng không bao giờ thoả. Mọi điều kiện
        # fail-closed còn lại (notice khai đủ, notyet, chữ «bản thay thế») giữ nguyên.
        own_match = norm_identifier(field(chunk, affected_type)) == affected_value
        replaces_match = (affected_type == "pmid"
                          and norm_identifier(replaces_pmid) == affected_value)
        if not (own_match or replaces_match):
            continue
        notice_pmid = field(chunk, "replacementNoticePmid")
        notice_doi = field(chunk, "replacementNoticeDoi")
        declared_notices = {norm_identifier(notice_pmid), norm_identifier(notice_doi)} - {""}
        if not replaces_pmid or not declared_notices:
            continue
        if notice and notice not in declared_notices and notice not in norm_identifier(chunk):
            continue
        if field(chunk, "decision") != "notyet":
            continue
        # (field() or "") — vá 15/08: field() trả None khi khoá vắng mặt; item thiếu
        # một trong bốn trường làm join nổ TypeError ⇒ cổng CRASH thay vì chặn có
        # thông điệp. Fail-closed nghĩa là trả lời «không đạt», không phải chết.
        revision_text = " ".join(
            [
                field(chunk, "dateVersion") or "",
                field(chunk, "effectText") or "",
                field(chunk, "gradeSource") or "",
                field(chunk, "flag") or "",
            ]
        ).casefold()
        if not any(marker in revision_text for marker in ("bản thay thế", "bản đã sửa", "replacement")):
            continue
        if not any(value in norm_identifier(chunk) for value in declared_notices):
            continue
        return field(chunk, "id") or "(?)"
    return None


SO_RUT_BAI_DA_XEM_XET = "rut-bai-da-xem-xet.json"


def _dau_van_tay_thong_bao(ids):
    return sorted({str(x).strip().lower() for x in (ids or []) if str(x).strip()})


# Giữ chỗ / điền cho có (T4-03·P-06, siết lại sau phản biện đối kháng 20/09/2026). Sổ này là JSON thường, không chữ ký mật mã —
# rào MỀM duy nhất là làm cho «điền cho có» không lọt, KHÔNG được chặn oan lý do chân thật:
#   • giữ chỗ RÕ: «[CẦN…», «CẦN BÁC SĨ ĐIỀN», TODO, YYYY, «<tên>/<ngày>/<lý do>…» — KHÔNG chặn «...» hay «<…>» thông thường
#     (một lý do thật có thể viết «p<0.05 … OR>1» hoặc «cần bác sĩ tim mạch tái đánh giá»);
#   • chuẩn hoá khoảng trắng + ký tự vô hình (zero-width) TRƯỚC khi đếm độ dài — đệm để qua ngưỡng 20 ký tự là đường lách;
#   • da_xem_boi không được là từ điền-cho-có thường gặp (N/A, TBD, none, abc, test…) và phải có ≥ 3 chữ cái;
#   • ly_do cần ≥ 20 ký tự, ≥ 8 ký tự khác nhau, ≥ 3 TỪ có chữ cái;
#   • ngay phải là NGÀY THẬT (không 2099-13-45, 0000-00-00, 2026-02-30) và không ở tương lai.
_GIU_CHO_KY = re.compile(r"\[\s*CẦN|CẦN\s+BÁC\s+SĨ\s+ĐIỀN|\bTODO\b|YYYY|<\s*(?:tên|ngày|lý do|điền)[^>]{0,40}>", re.IGNORECASE)
_TU_DIEN_CHO_CO = re.compile(r"^(?:n/?a|tbd|none|null|nil|unknown|abc|xyz|test|todo|to do|tên|name|bs|x+)$", re.IGNORECASE)
_VO_HINH = re.compile(r"[\s\u200b-\u200f\u2060\ufeff]+")


def _chuan_khai(gia_tri):
    return _VO_HINH.sub(" ", str(gia_tri or "")).strip()


def _khai_that_su(gia_tri, toi_thieu, toi_thieu_ky_tu_khac_nhau, toi_thieu_tu=1, la_ten=False):
    x = _chuan_khai(gia_tri)
    chu_cai = re.findall(r"[^\W\d_]", x)
    tu = [t for t in x.split(" ") if re.search(r"[^\W\d_]", t)]
    if not (len(x) >= toi_thieu and not _GIU_CHO_KY.search(x) and len(set(x.lower())) >= toi_thieu_ky_tu_khac_nhau
            and len(tu) >= toi_thieu_tu and chu_cai):
        return False
    if la_ten and (len(chu_cai) < 3 or _TU_DIEN_CHO_CO.match(x)):
        return False
    return True


def _ngay_that(gia_tri):
    x = _chuan_khai(gia_tri)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x):
        return False
    try:
        d = date.fromisoformat(x)
    except ValueError:
        return False
    return date(2020, 1, 1) <= d <= date.today()


def _da_xem_xet_thong_bao_dinh_chinh(duong_dan, record):
    """Bản ghi MIỄN TRỪ do bác sĩ ký cho ca «thông báo bị rút là bản đính chính», hoặc ``None``.

    Thêm 20/09/2026 (ca ``TienLuongSuyTim_20260914`` ITEM-11: guideline CCS/CHFS 2025 bị cờ «rút
    bài» vì thông báo gắn vào nó là của MỘT BẢN ĐÍNH CHÍNH trùng lặp bị rút). Chuỗi 3 tầng không
    độc lập với lỗi này — cả ba đọc cùng một liên kết NLM — nên máy KHÔNG tự bỏ cờ. Miễn trừ chỉ
    hợp lệ khi hội đủ MỌI điều kiện, thiếu một ⇒ ``None`` ⇒ cổng tiếp tục chặn (fail-closed):
      • sổ xác minh đánh cờ ``sua_loi_bi_rut`` (chỉ khi MỌI thông báo đều đọc được tiêu đề và
        đều là đính chính bị rút, Retraction Watch không có phán quyết dương tính riêng);
      • ``rut-bai-da-xem-xet.json`` (cùng thư mục dashboard; bản sao hub đọc sổ của EBM-Dashboards — ``_tep_canh``)
        có mục khớp ``khoa``;
      • DẤU VÂN TAY khớp: tập ``thong_bao_ids`` bác sĩ ký == tập thông báo rút HIỆN TẠI. Xuất hiện
        thêm/đổi một thông báo (vd một vụ rút bài THẬT sau này) ⇒ vân tay lệch ⇒ chặn lại;
      • ``da_xem_boi`` · ``ngay`` (YYYY-MM-DD) · ``ly_do`` (≥ 20 ký tự) đều có — «đã xem xét» phải
        có người chịu trách nhiệm và có lý do, không phải một dấu tích.
    Không đọc được sổ miễn trừ ⇒ ``None`` (không bao giờ đọc thành «đã miễn»).
    """
    if not record.get("sua_loi_bi_rut"):
        return None
    van_tay = _dau_van_tay_thong_bao(record.get("thong_bao_ids"))
    if not van_tay:
        return None
    try:
        du_lieu = json.loads(_tep_canh(duong_dan, SO_RUT_BAI_DA_XEM_XET).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(du_lieu, dict):
        return None
    khoa = str(record.get("khoa") or "").strip().lower()
    for e in du_lieu.get("muc") or []:
        if not isinstance(e, dict) or str(e.get("khoa") or "").strip().lower() != khoa or not khoa:
            continue
        if _dau_van_tay_thong_bao(e.get("thong_bao_ids")) != van_tay:
            continue
        if not _khai_that_su(e.get("da_xem_boi"), 3, 2, la_ten=True):
            continue
        if not _ngay_that(e.get("ngay")):
            continue
        if not _khai_that_su(e.get("ly_do"), 20, 8, toi_thieu_tu=3):
            continue
        return e
    return None


_PMID_TRONG_THAM_KHAO = re.compile(r"\bPMID\s*:?\s*(\d{1,9})\b", re.I)
_NGUON_ANH = re.compile(r"""\bcredit["']?\s*:\s*(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)')""")


def nguon_anh_trong_muc(ch):
    """Các dòng «nguồn ảnh» (`images[].credit`) của một mục. Bài mà ta lấy ảnh cũng là nguồn đang dùng: bài ấy bị rút thì ảnh không được ở lại,
    nên PMID ở đây đi cùng đường tra rút bài với tài liệu tham khảo, cả ở cổng này lẫn ở lượt tái kiểm hằng tháng (25/12/2026, BH210)."""
    return [a or b for a, b in _NGUON_ANH.findall(ch or "")]


def pmid_trong_references(html):
    """PMID viết trong `references[]` của TỪNG item — dạng «PMID 12345678» hoặc «PMID: 12345678».

    Vá 26/09/2026 (phát hiện #13): regex tầng 2/3 cũ (`pmid` + `[:=]`) bắt buộc có ':'/'=' nên
    dạng «… PMID 34447992.» — ĐÚNG định dạng references của template EW — bị bỏ sót: một RCT hỗ trợ đã
    rút (Wakefield, PMID 9500320) nằm trong references làm cổng PASS mã 0 và không hiện cả trong đếm phạm
    vi. CHỈ quét references[] (qua chính parser của cổng), KHÔNG quét cả tệp: một ghi chú giải thích vì sao
    LOẠI một bài đã rút sẽ bị chặn oan mà không có đường miễn trừ. Chỉ bổ sung định danh cho tầng phát tín
    hiệu DƯƠNG — không thể làm xanh thêm điều gì."""
    ra = set()
    db = extract_data_block(html or "")
    if not db:
        return ra
    for ch in split_items(db):
        for r in list(array_field(ch, "references") or []) + nguon_anh_trong_muc(ch):
            for m in _PMID_TRONG_THAM_KHAO.findall(r or ""):
                if PMID_RE.match(m):
                    ra.add(m)
    return ra


_DOI_CHUA_HOI = object()  # sentinel: DOI CHƯA được hỏi nền (sổ cũ không có hàm tra theo DOI)


def _thong_diep_pham_vi_rw(chua: list[str], rw, pm_chua: list[str], rw_doi=_DOI_CHUA_HOI) -> str:
    """Chọn câu ghi thêm vào cảnh báo «Phạm vi kiểm rút bài» — TÁCH RIÊNG thành hàm thuần để
    kiểm được độc lập, không cần dựng cả `kiem_nguon_da_rut()` (nạp động `so_xac_minh_nguon.py`).

    Vá 22/09/2026 (phản biện vòng 2, review:cong-rut-bai #4): `rw is not None` chỉ phản ánh việc
    CÓ PMID nào đó trong file được hỏi nền Retraction Watch ngoại tuyến — nó KHÔNG cho biết các
    mục CÒN LẠI trong `chua` (danh sách "vd ..." được liệt kê ngay sau câu này) có chứa PMID hay
    không. Trước đây câu "đã đối chiếu nền Retraction Watch NGOẠI TUYẾN cho các PMID chưa kiểm"
    vẫn in ra dù TOÀN BỘ `chua` là DOI — nền chỉ khoá theo PMID nên KHÔNG hề được hỏi cho bất kỳ
    DOI nào; người đọc suy ra DOI đã được đối chiếu là SAI."""
    # Vá 26/09/2026 (phát hiện #31): nền nay tra được CẢ theo DOI (`rw_doi`). Ba trường hợp cho phần DOI,
    # TÁCH RIÊNG, không bao giờ in ✓: (a) đã hỏi nền theo DOI mà im lặng — vẫn là CHƯA KIỂM (nền chỉ ghi bài
    # ĐÃ rút); (b) `rw_doi is None` — nền vắng, DOI KHÔNG được đối chiếu; (c) sentinel — sổ cũ không có hàm tra
    # theo DOI, giữ nguyên câu cũ. Gọi 3 tham số như trước ⇒ hành vi cũ không đổi.
    if not chua:
        return ""
    doi_chua = [x for x in chua if not x.isdigit()]
    if not any(x.isdigit() for x in chua):
        if rw_doi is _DOI_CHUA_HOI:
            return ("; nền Retraction Watch ngoại tuyến CHỈ được hỏi cho PMID — %d DOI trong "
                    "danh sách trên CHƯA được đối chiếu ở đâu cả" % len(chua))
        return _thong_diep_doi_rw(doi_chua, rw_doi)
    if rw is not None:
        phan_pmid = ("; đã đối chiếu nền Retraction Watch NGOẠI TUYẾN cho các PMID chưa kiểm (không thấy dương "
                     "tính — nền chỉ ghi bài ĐÃ rút, im lặng ≠ sạch)")
    elif pm_chua:
        phan_pmid = "; nền Retraction Watch ngoại tuyến KHÔNG có trên máy này"
    else:
        phan_pmid = ""
    if doi_chua and rw_doi is not _DOI_CHUA_HOI:
        return phan_pmid + _thong_diep_doi_rw(doi_chua, rw_doi)
    return phan_pmid


def _thong_diep_doi_rw(doi_chua: list[str], rw_doi) -> str:
    """Câu về phần DOI khi sổ ĐÃ có hàm tra nền theo DOI (xem `_thong_diep_pham_vi_rw`)."""
    if rw_doi is None:
        return ("; %d DOI CHƯA được đối chiếu — nền Retraction Watch ngoại tuyến KHÔNG có trên máy này "
                "(hoặc bản engine chưa tra được theo DOI)" % len(doi_chua))
    return ("; %d DOI đã đối chiếu nền Retraction Watch NGOẠI TUYẾN theo DOI, không thấy dương tính — nền "
            "chỉ ghi bài ĐÃ rút nên vẫn là CHƯA KIỂM, im lặng ≠ sạch" % len(doi_chua))


def kiem_nguon_da_rut(duong_dan, errors, warns, oks, tra_cuu=None):
    """LỖI CỨNG khi sổ xác minh đã ghi nhận một nguồn của gói này ĐÃ BỊ RÚT.

    Thêm 14/08/2026 (vòng lặp kiểm tra–hoàn thiện, vòng 2). Đây KHÔNG mâu thuẫn với
    nguyên tắc "cổng này cố ý không kết luận trạng thái rút bài" ghi ở
    `verify_pmid_europe_pmc()`: chỗ đó cấm SUY RA trạng thái rút bài từ một nguồn
    metadata không đủ thẩm quyền. Ở đây cổng không suy ra gì cả — nó chỉ ĐỌC LẠI kết
    luận DƯƠNG TÍNH mà chuỗi 3 tầng (Retraction Watch → NCBI → Europe PMC) đã xác
    nhận và ghi vào sổ, theo đúng luật gộp bất đối xứng.

    Vì sao phải chặn: PMID 30267080 (JAMA Oncology, rút 2019) nằm trong
    ViemGanB_DieuTri và đi qua cổng này sạch sẽ, vì trước nay không có bước nào hỏi
    "nguồn này còn hiệu lực không". Một trích dẫn đã bị rút là lỗi nghiêm trọng hơn
    hầu hết những gì cổng đang bắt.

    KHÔNG BAO GIỜ phát tín hiệu ngược lại: sổ im lặng nghĩa là CHƯA KIỂM, không phải
    "đã kiểm và sạch" (BH08/BH27). Khi không đọc được sổ, ghi CẢNH BÁO chứ không âm
    thầm bỏ qua — bỏ qua im lặng sẽ đọc thành "đã kiểm, không có gì".
    """
    from pathlib import Path as _Path
    if tra_cuu is None:
        # DÒ NGƯỢC LÊN, không đếm cứng số bậc: file này sống ở BA nơi có độ sâu khác
        # nhau (EBM-Dashboards/tools · EBM_MASTER/skill_assets · sync/skills/…/tools)
        # cộng thêm bản trong thư mục chạy của skill. Một hằng số `parents[2]` chỉ
        # đúng ở một nơi và im lặng sai ở những nơi còn lại — đúng lớp lỗi BH06.
        _p = None
        for _t in _Path(__file__).resolve().parents:
            _u = _t / "tools" / "so_xac_minh_nguon.py"
            if _u.exists():
                _p = _u
                break
        if _p is None:
            warns.append("Chưa kiểm được rút bài: không thấy tools/so_xac_minh_nguon.py "
                         "(đây là 'chưa biết', KHÔNG phải 'không có').")
            return

        import importlib.util as _ilu
        _spec = _ilu.spec_from_file_location("so_xm_vd", _p)
        _mod_so = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_mod_so)

        def tra_cuu(ten):
            return _mod_so.nguon_da_rut(ten)
        _tra_dinh_danh = getattr(_mod_so, "dinh_danh_da_rut", None)
    else:
        # tra_cuu tiêm từ ngoài (test/BH31): giữ nguyên hợp đồng cũ, không tự ý
        # mở thêm tầng định danh mà bên tiêm không biết.
        _tra_dinh_danh = None
        _mod_so = None
    # SỔ HỎNG ≠ CHƯA KIỂM (vá 26/09/2026, phát hiện #3): sổ có trên đĩa mà không đọc được thì các dương tính
    # rút bài ĐÃ BIẾT có thể đã mất — đó là LỖI CỨNG, không phải cảnh báo «chưa biết». Sổ bản cũ không có lớp
    # `SoHongLoi` ⇒ tuple rỗng ⇒ giữ hành vi cũ.
    _loi_so_hong = (getattr(_mod_so, "SoHongLoi", None),) if _mod_so is not None else ()
    _loi_so_hong = tuple(x for x in _loi_so_hong if isinstance(x, type))

    def _bao_so_hong(e):
        errors.append("Sổ xác minh nguồn HỎNG — dương tính rút bài đã biết có thể bị mất; khôi phục sổ trước "
                      "khi phát hành (KHÔNG xoá tệp hỏng): %s" % e)

    try:
        da_rut = list(tra_cuu(_Path(duong_dan).name))
    except Exception as e:
        if _loi_so_hong and isinstance(e, _loi_so_hong):
            _bao_so_hong(e)
            return
        warns.append("Chưa kiểm được rút bài (%s) — 'chưa biết', KHÔNG phải 'không có'. "
                     "Chạy: python tools/so_xac_minh_nguon.py --quet <file>" % e)
        return

    # TẦNG 2 (PHA 4 LÔ E, 15/08/2026): tra THẲNG định danh của CHÍNH file vào sổ.
    # Lỗ hổng tìm ra bằng fixture: `nguon_da_rut` lọc theo ánh xạ cac_dashboard,
    # nên dashboard MỚI trích đúng DOI đã rút nhưng chưa từng qua vòng quét A4 sẽ
    # đi qua cổng sạch sẽ. Sổ đã BIẾT bài bị rút thì mọi file trích nó phải nghe.
    _ids = set()
    if _tra_dinh_danh is not None:
        try:
            _nd = _Path(duong_dan).read_text(encoding="utf-8", errors="replace")
            _ids = set(re.findall(r"pmid['\"]?\s*[:=]\s*['\"]?(\d{6,9})", _nd, re.I))
            # PMID dạng «PMID 12345678» trong references[] của từng item (vá #13, 26/09/2026).
            _ids |= pmid_trong_references(_nd)
            _ids |= {m.rstrip(".,;'\")”") for m in
                     re.findall(r"10\.\d{4,9}/[^\s'\"<>]+", _nd)}
            da_co = {(r["loai"], r["gia_tri"]) for r in da_rut}
            for r in _tra_dinh_danh(sorted(_ids)):
                if (r["loai"], r["gia_tri"]) not in da_co:
                    da_rut.append(r)
        except Exception as e:
            if _loi_so_hong and isinstance(e, _loi_so_hong):
                _bao_so_hong(e)
            else:
                warns.append("Chưa kiểm được rút bài theo ĐỊNH DANH (%s) — 'chưa biết', "
                             "KHÔNG phải 'không có'." % e)

    # TẦNG 3 (21/09/2026, việc #2a) — NÓI RA PHẠM VI kiểm rút bài, và hỏi nền Retraction Watch NGOẠI TUYẾN cho
    # PMID mà sổ CHƯA kiểm. Trước đây, sổ không có bản ghi dương tính thì cổng im lặng hoàn toàn: «sổ im lặng» gồm
    # cả «đã kiểm, sạch» lẫn «chưa kiểm lần nào» — tái hiện: dashboard mang PMID 9500320 (Wakefield, đã rút) PASS
    # ngoại tuyến, 0 lỗi cứng. Bất đối xứng giữ nguyên: nền chỉ phát tín hiệu DƯƠNG; vắng mặt ≠ sạch.
    if _mod_so is not None and _ids and hasattr(_mod_so, "pham_vi_kiem_rut_bai"):
        try:
            _pv = _mod_so.pham_vi_kiem_rut_bai(sorted(_ids))
            _chua = list(_pv["chua"])
            _pm_chua = [x for x in _chua if x.isdigit()]
            _pm_tat_ca = [x for x in sorted(_ids) if x.isdigit()]
            _rw = None
            if _pm_tat_ca and hasattr(_mod_so, "rut_bai_retraction_watch_ngoai_tuyen"):
                # Hỏi nền cho MỌI PMID (không chỉ PMID «chưa kiểm»): nền ngoại tuyến rẻ (~0,5 s), và một PMID có bản ghi
                # sổ `ok` còn hạn vẫn có thể là bài đã bị rút SAU lần kiểm đó — bản trước bỏ qua nhóm này.
                _rw = _mod_so.rut_bai_retraction_watch_ngoai_tuyen(_pm_tat_ca)
                da_co = {(r["loai"], r["gia_tri"]) for r in da_rut}
                for r in (_rw or []):
                    if (r["loai"], r["gia_tri"]) not in da_co:
                        da_rut.append(r)
                _dua_ra = {r["gia_tri"] for r in (_rw or [])}
                _chua = [x for x in _chua if x not in _dua_ra]
            # Hỏi nền THEO DOI (vá #31, 26/09/2026) — cùng bài đã rút phải bị chặn dù trích bằng PMID hay DOI. Sổ cũ
            # không có hàm ⇒ giữ sentinel «chưa hỏi»; `None` ⇒ nền vắng. Chỉ nhận DƯƠNG; DOI im lặng vẫn CHƯA KIỂM.
            _doi_tat_ca = [x for x in sorted(_ids) if not x.isdigit()]
            _rw_doi = _DOI_CHUA_HOI
            if _doi_tat_ca and hasattr(_mod_so, "rut_bai_retraction_watch_ngoai_tuyen_doi"):
                _rw_doi = _mod_so.rut_bai_retraction_watch_ngoai_tuyen_doi(_doi_tat_ca)
                da_co = {(r["loai"], r["gia_tri"]) for r in da_rut}
                for r in (_rw_doi or []):
                    if (r["loai"], r["gia_tri"]) not in da_co:
                        da_rut.append(r)
                _dua_ra_doi = {r["gia_tri"] for r in (_rw_doi or [])}
                _chua = [x for x in _chua if x not in _dua_ra_doi]
            if _chua:
                _nen = _thong_diep_pham_vi_rw(_chua, _rw, _pm_chua, _rw_doi)
                warns.append(
                    "Phạm vi kiểm rút bài: %d/%d định danh có dấu vết kiểm CÒN HẠN trong sổ; %d CHƯA KIỂM hoặc quá "
                    "hạn (vd %s)%s — đây là 'chưa biết', KHÔNG phải 'sạch'. Chạy: python tools/so_xac_minh_nguon.py "
                    "--quet <file> [--vong 3]" % (len(_pv["co"]), len(_ids), len(_chua), ", ".join(_chua[:4]), _nen))
            elif _ids and not da_rut:
                # `not da_rut` (vá #2, 26/09/2026): KHÔNG in ✓ «không thấy dương tính» khi bất kỳ tầng nào (sổ, nền
                # ngoại tuyến theo PMID/DOI) vừa phát dương tính — bản cũ in ✓ ngay cạnh lỗi EoC/rút bài của sổ.
                oks.append("Rút bài: %d/%d định danh có dấu vết kiểm CÒN HẠN trong sổ (hoặc đã đối chiếu nền ngoại "
                           "tuyến) — không thấy dương tính chưa xử lý." % (len(_ids), len(_ids)))
        except Exception as e:
            if _loi_so_hong and isinstance(e, _loi_so_hong):
                _bao_so_hong(e)
            else:
                warns.append("Chưa nêu được phạm vi kiểm rút bài (%s) — 'chưa biết', KHÔNG phải 'sạch'." % e)

    if not da_rut:
        # Cố ý KHÔNG ghi vào oks: sổ không có bản ghi dương tính có thể chỉ vì chưa
        # ai quét file này. Một dòng ✓ ở đây sẽ là lời bảo đảm mà dữ liệu không đỡ nổi.
        return
    for r in da_rut:
        # BA mức, KHÔNG gộp — mỗi mức đòi một việc khác hẳn:
        #   • rút rồi ĐĂNG LẠI bản đã sửa → trích dẫn vẫn dùng được, phải đối chiếu SỐ LIỆU
        #     với bản đã sửa (thường CÙNG DOI/PMID). Gọi nó là "đã bị rút, không dùng" là
        #     nói sai về một trích dẫn hợp lệ.
        #   • rút bỏ hẳn → không dùng kết luận.
        #   • Expression of Concern → chưa kết luận, đọc lại.
        if r.get("rut_va_thay"):
            nhan, viec = ("ĐÃ RÚT & ĐĂNG LẠI BẢN SỬA",
                          "trích dẫn VẪN dùng được nhưng số liệu phải lấy từ BẢN ĐÃ SỬA")
            acknowledged_item = _replacement_acknowledgement(duong_dan, r)
            if acknowledged_item:
                warns.append(
                    "[%s] NGUỒN ĐÃ RÚT & ĐĂNG LẠI BẢN SỬA đã được khai tường minh: "
                    "%s:%s; có định danh thông báo thay thế, số liệu bản sửa và "
                    "decision='notyet'. Giữ ở hàng bác sĩ rà, không tự áp dụng."
                    % (acknowledged_item, r["loai"], r["gia_tri"])
                )
                continue
        elif r["tinh_trang"] == "retracted" and r.get("sua_loi_bi_rut"):
            # KHÔNG phải «đã bị rút — không dùng»: thông báo rút gắn vào nguồn này mang tiêu đề của
            # MỘT BẢN ĐÍNH CHÍNH bị rút (nhiều khả năng bản trùng lặp), chưa chắc là bài chính. Nhưng
            # máy không tự bỏ cờ — chuỗi 3 tầng cùng đọc một liên kết NLM nên không độc lập. Chỉ bác
            # sĩ đã ĐỌC thông báo + các đính chính còn hiệu lực rồi KÝ vào sổ miễn trừ mới hạ được.
            xem = _da_xem_xet_thong_bao_dinh_chinh(duong_dan, r)
            if xem:
                warns.append(
                    "NGUỒN %s:%s có thông báo rút bài là BẢN ĐÍNH CHÍNH bị rút (thông báo %s) — "
                    "bác sĩ %s đã xem xét ngày %s: %s. Miễn trừ gắn với đúng tập thông báo này; "
                    "thêm/đổi thông báo ⇒ chặn lại."
                    % (r["loai"], r["gia_tri"], ", ".join(_dau_van_tay_thong_bao(r.get("thong_bao_ids"))),
                       xem.get("da_xem_boi"), xem.get("ngay"), str(xem.get("ly_do"))[:120]))
                continue
            nhan, viec = ("CẦN BÁC SĨ XEM (thông báo rút bài là bản ĐÍNH CHÍNH bị rút)",
                          "chưa chắc bài chính bị rút; CHẶN cho tới khi bác sĩ đọc thông báo + các "
                          "đính chính còn hiệu lực rồi ký %s (khoa=%s, thong_bao_ids=%s, da_xem_boi, "
                          "ngay, ly_do). Đã điền mà vẫn chặn? kiểm: không còn giữ chỗ, ngay là ngày THẬT "
                          "YYYY-MM-DD ≤ hôm nay, ly_do ≥ 20 ký tự và ≥ 3 từ, khoa + thong_bao_ids khớp" % (SO_RUT_BAI_DA_XEM_XET, r.get("khoa"),
                                            _dau_van_tay_thong_bao(r.get("thong_bao_ids"))))
        elif r["tinh_trang"] == "retracted":
            nhan, viec = "ĐÃ BỊ RÚT", "không dùng kết luận của bài này"
        else:
            nhan, viec = "CÓ QUAN NGẠI (EoC)", "chưa kết luận — đọc lại trước khi dùng"
        tb = f", thông báo {r['thong_bao']}" if r.get("thong_bao") else ""
        errors.append(
            "NGUỒN %s: %s:%s — %s (kiểm ngày %s, nguồn %s%s). %s; KHÔNG tự xoá mục — "
            "quyết định là của bác sĩ."
            % (nhan, r["loai"], r["gia_tri"], (r["tieu_de"] or "")[:80],
               r["kiem_luc"], r["nguon"], tb, viec))


def report(errors, warns, oks):
    print("=" * 64)
    print("CỔNG KIỂM LIÊM CHÍNH — Web Dashboard EBM")
    print("=" * 64)
    for o in oks:
        print("  ✓ " + o)
    for w in warns:
        print("  ⚠ " + w)
    for e in errors:
        print("  ✗ " + e)
    print("-" * 64)
    if errors:
        print("KẾT QUẢ: ✗ FAIL — %d lỗi cứng, %d cảnh báo. Sửa trước khi giao." % (len(errors), len(warns)))
        _canh_bao_loi_mang(errors)
        # MÃ THOÁT TÁCH HAI LOẠI THẤT BẠI (LÔ 2 PHA 2, 15/08/2026):
        #   1 = có ít nhất MỘT lỗi NỘI DUNG (nguồn/số liệu/an toàn) — phải sửa gói;
        #   2 = TOÀN BỘ lỗi cứng là MÁY/MẠNG (DNS, timeout) — gói chưa được xác
        #       minh chứ không phải gói sai; chạy lại khi mạng ổn / dùng sổ xác minh.
        # Cả hai đều nonzero: cổng vẫn fail-closed, không caller nào bị mở nhầm.
        mang = [e for e in errors if any(d in e for d in _DAU_HIEU_LOI_MANG)]
        return 2 if len(mang) == len(errors) else 1
    print("KẾT QUẢ: ✓ PASS — 0 lỗi cứng, %d cảnh báo (rà tay nếu có)." % len(warns))
    return 0


if __name__ == "__main__":
    sys.exit(main())
