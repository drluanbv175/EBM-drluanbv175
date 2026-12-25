#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GOM TOÀN VĂN OA CHO DASHBOARD LÂM SÀNG — kho DÙNG CHUNG theo PMID (nâng cấp A, 15/08/2026).

Vì sao: bộ máy toàn văn (gom → hỏi → đối chiếu số) đã chạy cho đề tài nghiên cứu
(C1a); phía lâm sàng `kiem_so_lieu` vẫn chỉ đọc TÓM TẮT nên tồn cả lớp ⚪ «không
thấy» dù con số nằm ngay trong thân bài. Tool này phủ kho toàn văn sang lâm sàng.

Khác bản nghiên cứu (`medical-ebm-automation/tools/gom_toan_van_oa.py` — kho THEO
ĐỀ TÀI): kho ở đây DÙNG CHUNG toàn thư mục `EBM-Dashboards/toan_van_oa/`, khoá theo
PMID, tải một lần dùng cho mọi dashboard. TÁI DÙNG nguyên hàm của bản nghiên cứu
(qua importlib — không chép đôi logic, kế thừa luôn bộ lọc `pubmed_pmc` của BH53).

P5 giữ nguyên: chỉ PMC Open Access + bản thảo tác giả PMC phát cho khai thác văn bản
(TDM) — không cào nguồn trả phí. Bài không-OA được ghi rõ, KHÔNG đoán. Chạy lại an
toàn: PMID đã có XML thì bỏ qua (idempotent).

Dùng:  python3 tools/gom_toan_van_dashboard.py            # mọi dashboard
       python3 tools/gom_toan_van_dashboard.py --file EBM-Dashboards/WebDashboard_X.html
Mã thoát: 0 = chạy trọn · 2 = KHÔNG ĐO ĐƯỢC (hạ tầng PMC chết toàn phần · kho `toan_van_oa/` vắng — không tự tạo ·
thiếu engine medical-ebm-automation).
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlparse

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]


def _goc_du_lieu(ten: str) -> Path:
    """Gốc dữ liệu ngoài git qua `ban_sao_tran.duong_goc` (lồng rồi anh em — TT-07, 15/10/2026: cùng cách định vị với mọi công
    cụ của kho toàn văn). Không thấy ⇒ vị trí lồng; `main` rào `KHO.is_dir()` và KHÔNG tự tạo kho (TT-05/W9)."""
    try:
        sp = importlib.util.spec_from_file_location("_bst_gtvd_goc", Path(__file__).resolve().parent / "ban_sao_tran.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m.duong_goc(ten, REPO) or (REPO / ten)
    except Exception:  # noqa: BLE001 — thiếu bộ định vị ⇒ vị trí lồng như trước
        return REPO / ten


DASH = _goc_du_lieu("EBM-Dashboards")
KHO = DASH / "toan_van_oa"


def _ghi_nguyen_tu(dich: Path, du_lieu: bytes) -> None:
    """Ghi qua tệp tạm rồi `os.replace` (TT-01, 15/10/2026): đứt giữa chừng (hết đĩa, tiến trình bị giết) không để lại tệp CỤT
    mang tên hợp lệ — tệp cụt từng được tính là «có toàn văn». Lỗi ⇒ gỡ tệp tạm rồi ném lại (người gọi xử lý như lỗi một bài)."""
    tam = dich.with_name(dich.name + f".tam-{os.getpid()}")
    try:
        tam.write_bytes(du_lieu)
        os.replace(tam, dich)
    except OSError:
        try:
            tam.unlink(missing_ok=True)
        except OSError:
            pass
        raise


_NGUON = None


def _nap_nguon_su_that():
    """`doc_toan_van_co_nguoi` — NGUỒN SỰ THẬT độ phủ (`bao_phu_cuc_bo`), nạp RIÊNG với `_nap_dtv` (bảng điều khoản, test thay được).
    Lỗi ⇒ None: người gọi báo «KHÔNG ĐO ĐƯỢC», không lùi về đếm tên tệp."""
    global _NGUON
    if _NGUON is None:
        try:
            sp = importlib.util.spec_from_file_location("_dtv_gom_nguon", REPO / "tools" / "doc_toan_van_co_nguoi.py")
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
            _NGUON = mod
        except Exception:  # noqa: BLE001
            _NGUON = False
    return _NGUON or None


def _email_lich_su() -> str:
    """Email định danh lịch sự cho API (Unpaywall/NCBI đòi) — đọc theo đúng chuỗi
    ưu tiên của app/config.py: biến môi trường → kho secrets ngoài OneDrive."""
    import os
    e = os.environ.get("NCBI_EMAIL") or os.environ.get("UNPAYWALL_EMAIL")
    if e:
        return e
    sec = Path.home() / ".ebm-secrets" / "medical-ebm-automation.env"
    if sec.exists():
        for d in sec.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\s*NCBI_EMAIL\s*=\s*(\S+)", d)
            if m:
                return m.group(1).strip("'\"")
    return ""


def _chu_tho(vb: str) -> str:
    """Chữ thô của một đoạn HTML (bỏ script/style/thẻ, giải mã thực thể, gộp khoảng trắng)."""
    import html as _h
    vb = re.sub(r"<script.*?</script>|<style.*?</style>", " ", vb, flags=re.S | re.I)
    return re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", " ", vb)))


def _van_ban_tho(du_lieu: bytes) -> str:
    """Chữ thô CẢ TRANG — MÙ cấu trúc đề mục. Cổng toàn văn phải nhận NGUYÊN VĂN HTML (`la_toan_van_html`), không nhận chuỗi này."""
    return _chu_tho(du_lieu.decode("utf-8", errors="replace"))


_DTV = None
# Giá trị `license` của Unpaywall được coi là GIẤY PHÉP MỞ (mọi biến thể CC BY*, CC0, phạm vi công cộng).
GIAY_PHEP_MO_DUNG = ("cc0", "pd", "public-domain")
GIAY_PHEP_MO_TIEN_TO = ("cc-by",)
# PMID bị cổng điều khoản chặn ở lượt gần nhất: (pmid, doi, lý do) — để báo cáo, không phải để thử lại mù.
BO_QUA_UNPAYWALL: list[tuple[str, str, str]] = []
# Bản bị cổng ĐỊNH DANH từ chối ở lượt gần nhất (02/11/2026): (pmid, doi, url, lý do) — gồm cả URL bỏ qua vì sổ dưới đây.
SAI_BAI_UNPAYWALL: list[tuple[str, str, str, str]] = []
# Sổ URL đã trả bản SAI BÀI / không kiểm được định danh, nằm trong kho: lượt sau KHÔNG tải lại (mỗi lượt bộ năm ⑦ từng tải lại
# đúng PDF sai của PMID 38099896). Có HẠN — cùng nhịp sổ «không-OA»: kho lưu trữ có thể sửa tệp đính kèm.
SO_URL_SAI_BAI = "upw-sai-bai.json"
HAN_URL_SAI_BAI = 30  # ngày
SO_TU_TOI_THIEU_DINH_DANH = 50  # ba trang đầu ít chữ hơn ⇒ PDF ảnh/hỏng: KHÔNG kiểm được (không phải «sai bài»)
SO_TU_MOT_TRANG_HTML = 800  # HTML/JATS không có trang: cắt thân bài thành «trang» cỡ một trang tạp chí để dùng chung luật «3 trang đầu»


def _nap_dtv():
    """Nạp `tools/doc_toan_van_co_nguoi.py` (bảng điều khoản NXB + uỷ quyền bác sĩ). Lỗi ⇒ None: cổng ĐÓNG với mọi bản
    không mang giấy phép mở (fail-closed), không lặng lẽ cho qua."""
    global _DTV
    if _DTV is None:
        try:
            sp = importlib.util.spec_from_file_location("_dtv_gom_tv", REPO / "tools" / "doc_toan_van_co_nguoi.py")
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
            _DTV = mod
        except Exception:  # noqa: BLE001
            _DTV = False
    return _DTV or None


def la_giay_phep_mo(license: str | None) -> bool:
    lic = (license or "").strip().lower()
    return lic in GIAY_PHEP_MO_DUNG or lic.startswith(GIAY_PHEP_MO_TIEN_TO)


def quyet_dinh_unpaywall(doi: str, url: str, license: str | None, *, dtv=None, hom_nay=None) -> tuple[bool, str]:
    """CỔNG ĐIỀU KHOẢN của tầng 2 (04/10/2026) — trả (được LƯU tự động?, lý do). Trước bản vá, tầng này lưu MỌI bản «is_oa»
    (kể cả bản đọc-miễn-phí không giấy phép của NXB đã kết luận «cấm» dùng với AI), trái doctrine §2septies.

    CHỈ bản mang GIẤY PHÉP MỞ (CC BY*, CC0, phạm vi công cộng) được lưu tự động — chính giấy phép cho phép dùng.
    Bản không có giấy phép mở thì KHÔNG lưu, kể cả NXB «cấm» mà bác sĩ đã uỷ quyền: uỷ quyền 03/10 là uỷ quyền ĐỌC («KHÔNG lưu
    toàn văn»); lưu bản sao chỉ trong phiên uỷ quyền có lời bác sĩ, trần mỗi miền và nhịp nghỉ (`phien_uy_quyen_chrome.py`) —
    tải tự động hàng loạt là đúng thứ điều khoản NXB cấm. Lý do trả về phân loại để định tuyến:
    «cam_co_uq» → làn trình duyệt có phiên; «cam_khong_uq» → bác sĩ đọc trực tiếp; «chua_kiem» → đọc trang điều khoản trước.

    Giấy phép mở khai ở CẤP NXB (18/10/2026, `GIAY_PHEP_MO_CAP_NXB`): Unpaywall không ghi giấy phép nhưng bản OA nằm trên MIỀN
    CỦA CHÍNH NXB mà trang điều khoản (đã đọc, có nguồn + ngày) khai mọi nội dung trên miền đó mang giấy phép mở ⇒ được lưu. Xét
    SAU nhánh «cấm» — NXB «cấm» không bao giờ được hưởng nhánh này."""
    lic = (license or "").strip().lower()
    if la_giay_phep_mo(lic):
        return True, f"giấy phép mở ({lic})"
    dtv = dtv if dtv is not None else _nap_dtv()
    if dtv is None:
        return False, "khong_nap_bang: không nạp được bảng điều khoản NXB — chỉ lưu bản có giấy phép mở"
    ten, dk = dtv.nxb_cua(doi=doi or "", url=url or "")
    if ten and (dk or {}).get("ket_luan") == "cam":
        if dtv.uy_quyen_bac_si(ten, hom_nay):
            return False, (f"cam_co_uq: NXB «cấm» {ten}, bản đọc-miễn-phí không giấy phép mở — uỷ quyền ĐỌC không gồm lưu tự "
                           "động; đọc qua làn trình duyệt (phiên uỷ quyền lưu bản sao)")
        return False, f"cam_khong_uq: NXB «cấm» {ten}, chưa có uỷ quyền của bác sĩ — bác sĩ đọc trực tiếp"
    ten_cc, cc = dtv.giay_phep_mo_cap_nxb(url or "") if hasattr(dtv, "giay_phep_mo_cap_nxb") else (None, None)
    gp = tuple((cc or {}).get("giay_phep") or ())
    if ten_cc and gp and all(la_giay_phep_mo(g) for g in gp):
        return True, (f"giấy phép mở cấp NXB {ten_cc} ({', '.join(gp)}; điều khoản đọc {cc.get('doc_luc')}) — Unpaywall không "
                      "ghi giấy phép, bản nằm trên miền của chính NXB")
    if ten:
        return False, f"khac: NXB {ten} — kết luận điều khoản «{(dk or {}).get('ket_luan')}» tầng này chưa nhận"
    return False, ("chua_kiem: NXB chưa có trong DIEU_KHOAN_NXB/GIAY_PHEP_MO_CAP_NXB và bản OA không mang giấy phép mở — đọc "
                   "trang điều khoản trước")


# Dấu hiệu TRANG GIỚI THIỆU của cổng kho lưu trữ (Pure/Research Explorer, kho đại học): chỉ tóm tắt + metadata + nút tải.
# Đo 04/10/2026: 15/27 tệp `_UPW.html` trong kho là loại này (gồm 4 mục apply: CHA₂DS₂-VASc 19762550, HAS-BLED 20299623,
# EMPOWER 24733354, SUMMIT 27203508) — vượt ngưỡng 500 từ nên lọt vào kho với nhãn «toàn văn».
DAU_TRANG_GIOI_THIEU = ("Fingerprint", "Access to Document", "Link to publication", "Research output", "Accéder au contenu principal")
DE_MUC_TOAN_VAN = ("Methods", "Results", "Discussion", "Introduction", "METHODS", "RESULTS", "DISCUSSION", "INTRODUCTION")
SO_TU_TOAN_VAN_KHONG_DE_MUC = 6000  # guideline/khuyến cáo dài thường không có đề mục IMRaD (vd Tiêu chuẩn ADA: 18–26 nghìn từ)
SO_TU_TOAN_VAN_IMRAD = 2500
# Ngưỡng trên THÂN BÀI (đã bỏ References/hậu bài) — hiệu chỉnh 15/10/2026 trên 303 tệp HTML của kho: trang tường phí/giới thiệu
# có 575–1 463 từ thân bài và ≤ 5 mục nội dung; toàn văn thật KHÔNG IMRaD (tổng quan, báo cáo lâm sàng, cập nhật thực hành) có
# 4 054–5 764 từ thân bài và 10–22 mục — trước đây chúng chỉ qua ngưỡng 6000 nhờ danh mục tham khảo thổi số từ.
SO_TU_MOT_MUC = 40  # một «mục thân bài có nội dung»: đề mục ngoài tóm tắt/hậu bài, theo sau ≥ 40 từ chữ riêng
SO_MUC_TONG_QUAN = 8  # bài không IMRaD: ≥ 2500 từ thân bài + ≥ 8 mục nội dung
SO_TU_IMRAD_NGAN, SO_MUC_IMRAD_NGAN = 1500, 5  # bài ngắn: ≥ 3 nhóm IMRaD bằng THẺ đề mục + ≥ 1500 từ thân bài + ≥ 5 mục

# TÓM LƯỢC GUIDELINE (13/12/2026 — sự cố `audit/nhat-ky/2026-12-13-cong-toan-van-loai-nham-tom-luoc-guideline.md`). Ba lượt làn
# Chrome (14/11 · 20/11 · 13/12) từ chối PMID 39903866 — Annals «…Synopsis of the 2024 VA/DoD Clinical Practice Guidelines»,
# PubMed ghi «Journal Article; Practice Guideline» — với «3570 từ thân bài, 2 nhóm đề mục IMRaD, 5 mục»: toàn văn THẬT của một
# bản tóm lược guideline (đề mục theo chủ đề khuyến cáo, không IMRaD), nằm giữa hai luật cấu trúc (bài không IMRaD đòi ≥ 8 mục).
# Ngoại lệ có CĂN CỨ METADATA, không nới ngưỡng chung: CHỈ khi metadata thật (PubMed publication type, hoặc tiêu đề PubMed mang dấu
# thể loại) nói đây là guideline/tóm lược/tuyên bố khoa học/đồng thuận thì nhận thân bài ≥ 2500 từ + ≥ 3 mục nội dung ngoài tóm
# tắt. Chốt chống trang không phải toàn văn GIỮ NGUYÊN và xét TRƯỚC: đề mục tường phí · dấu trang giới thiệu kho; sàn 2500 từ
# cao gấp ~1,7 lần trang tường phí/giới thiệu dài nhất đã đo (1 463 từ), trang chỉ có tóm tắt đo được 1–233 từ và 0–1 đề mục.
# Metadata tới cổng bằng tham số, hoặc bằng DẤU LOẠI BÀI mà `phien_uy_quyen_chrome.py --nhan` nhúng ngay sau dấu phiên khi chính
# nó tra PubMed — để lúc kiểm kho ngoại tuyến (`doc_toan_van_co_nguoi.la_html_toan_van`, BH161 `verify_dashboard`) kết luận
# GIỐNG lúc nhận. Dấu chỉ có hiệu lực khi tệp mang dấu phiên CÙNG PMID; tầng Unpaywall (`_UPW.html`, không có dấu phiên) giữ luật
# chặt — không mang được căn cứ loại bài tới lúc kiểm kho.
LOAI_BAI_GUIDELINE = frozenset({"practice guideline", "guideline", "consensus development conference",
                                "consensus development conference, nih"})
TIEU_DE_GUIDELINE = re.compile(
    r"\b(?:synopsis|(?:clinical\s+)?practice\s+guidelines?|guidelines?\s+(?:update|summary|synopsis)|scientific\s+statement"
    r"|consensus\s+(?:statement|report|recommendations?|guidelines?|document)|expert\s+consensus|position\s+(?:statement|paper)"
    r"|best\s+practice\s+advice)\b", re.I)
SO_MUC_GUIDELINE = 3  # tóm lược guideline: ≥ SO_TU_TOAN_VAN_IMRAD từ thân bài + ≥ 3 mục nội dung ngoài tóm tắt
VUNG_DAU_TEP = 4000  # dấu phiên + dấu loại bài phải nằm ở đầu tệp
_DAU_PHIEN_TV = re.compile(r"<!--\s*ebm-phien:[0-9A-Za-z_-]+\s+pmid:(\d{1,9})\b[^>]*?-->")
_DAU_LOAI_BAI = re.compile(r"<!--\s*ebm-loai-bai\s+(\{.*?\})\s*-->", re.S)


def loai_tom_luoc_guideline(loai_bai=None, tieu_de: str | None = None) -> str:
    """Căn cứ metadata «đây là guideline/tóm lược/tuyên bố/đồng thuận» — chuỗi căn cứ, hoặc "" khi không có. PubMed publication
    type xét trước tiêu đề; tiêu đề chỉ khớp cụm chỉ THỂ LOẠI (synopsis, clinical practice guideline, scientific statement…)."""
    pt = [str(x).strip() for x in (loai_bai or ()) if str(x).strip()]
    khop = [x for x in pt if x.lower() in LOAI_BAI_GUIDELINE]
    if khop:
        return f"PubMed pubtype «{khop[0]}»"
    m = TIEU_DE_GUIDELINE.search(tieu_de or "")
    return f"tiêu đề PubMed có «{m.group(0)}»" if m else ""


def dau_loai_bai(pmid: str, meta: dict) -> str:
    """Chú thích HTML mang metadata loại bài (pubtype · tiêu đề · nguồn · lúc tra) — JSON thuần ASCII, không chứa «--»."""
    d = {"pmid": str(pmid), "pubtype": [str(x) for x in (meta.get("pubtype") or [])], "tieu_de": str(meta.get("tieu_de") or ""),
         "nguon": str(meta.get("nguon") or ""), "luc": str(meta.get("luc") or "")}
    s = json.dumps(d, ensure_ascii=True, sort_keys=True).replace("--", "-\\u002d")
    return f"<!-- ebm-loai-bai {s} -->"


def chen_dau_loai_bai(html: str, pmid: str, meta: dict) -> str:
    """Nhúng `dau_loai_bai` ngay SAU dấu phiên của chính PMID này. Không có dấu phiên đúng PMID ⇒ trả nguyên văn (dấu không có
    hiệu lực ngoài tệp phiên Chrome)."""
    m = _DAU_PHIEN_TV.search(html[:VUNG_DAU_TEP])
    if not m or m.group(1) != str(pmid):
        return html
    return html[:m.end()] + "\n" + dau_loai_bai(pmid, meta) + html[m.end():]


def doc_dau_loai_bai(vb: str) -> dict | None:
    """{pubtype, tieu_de} từ dấu loại bài ở đầu tệp — CHỈ khi tệp mang dấu phiên CÙNG PMID với dấu loại bài; hỏng ⇒ None."""
    dau = vb[:VUNG_DAU_TEP]
    mp, ml = _DAU_PHIEN_TV.search(dau), _DAU_LOAI_BAI.search(dau)
    if not mp or not ml:
        return None
    try:
        d = json.loads(ml.group(1))
    except ValueError:
        return None
    if not isinstance(d, dict) or str(d.get("pmid")) != mp.group(1) or not isinstance(d.get("pubtype"), list):
        return None
    return {"pubtype": [x for x in d["pubtype"] if isinstance(x, str)],
            "tieu_de": d["tieu_de"] if isinstance(d.get("tieu_de"), str) else ""}

# ĐỌC CẤU TRÚC ĐỀ MỤC (15/10/2026 — sự cố `audit/nhat-ky/2026-10-15-cong-toan-van-tuong-phi-dai.md`). Trước đó cổng nhận chữ thô
# cả trang và trả «toàn văn» cho MỌI trang ≥ 6000 từ, trước cả khi xét dấu nào: trang Nature Reviews Cardiology KHÔNG có quyền
# (PMID 27811932) chỉ có Key Points · Abstract · «Access options» — thân bài ~540 từ — nhưng danh mục tham khảo kéo tổng lên
# 8 743 từ ⇒ lọt vào kho `_CHR.html` qua phiên Chrome (TT-04 dùng chung cổng này) và có thể bị BH161 tính «đã đọc toàn văn».
# Chiều ngược (âm tính giả): CMAJ (PMID 16129869, 5 189 từ) đặt đề mục Methods · Results · Interpretation — «Interpretation» thay
# «Discussion», mở bài không đề mục — nên chỉ đếm được 2 đề mục IMRaD ⇒ toàn văn thật rơi vào sổ nợ BH161.
# Nay: (1) số từ chỉ tính THÂN BÀI — bỏ khối hậu bài (References · Author information · Rights and permissions · About this
# article…) cùng mọi tiểu mục của nó; (2) đề mục TƯỜNG PHÍ (thẻ h1–h6 — KHÔNG xét chuỗi toàn trang: trang Nature có quyền vẫn có
# «Subscribe to this journal» ở thanh bên) xét TRƯỚC mọi ngưỡng số từ: có đề mục đó mà thân bài KHÔNG tự chứng minh cấu trúc toàn
# văn ⇒ không phải toàn văn. Không dùng đề mục tường phí làm án tuyệt đối: đo 15/10, trang SAGE CÓ quyền (toàn văn đủ IMRaD —
# 40277321, 42084558, 42751933) vẫn có h4 «Access options» trong menu «View options»; (3) đề mục IMRaD đếm theo NHÓM, nhận đồng
# nghĩa (Background ≈ Introduction; Interpretation/Comment/Conclusions ≈ Discussion) nhưng CHỈ khi là thẻ đề mục nằm NGOÀI khối
# tóm tắt — tóm tắt có cấu trúc (Background/Methods/Results/Interpretation ~300 từ) không tự đủ ba nhóm; (4) bài không IMRaD được
# nhận bằng số MỤC nội dung (ngưỡng ở trên), không bằng số từ cả trang.
_LA_HTML = re.compile(r"<\s*(?:html|body|article|section|main|div|p|h[1-6])\b", re.I)
_THE_DE_MUC = re.compile(r"<(h[1-6])\b[^>]*>(.*?)</\1\s*>", re.S | re.I)
# ĐỀ MỤC DẠNG DIV (13/12/2026 — sự cố `audit/nhat-ky/2026-12-13-cong-toan-van-de-muc-div-jama.md`). JAMA Network (nền Silverchair)
# KHÔNG dùng thẻ h1–h6: đề mục là `<div class="h3 cb section-type-section">…<div class="heading-text">Practice Considerations</div>`
# (cấp nằm ở lớp h2–h5). Làn Chrome 13/12 từ chối PMID 35608574 (USPSTF «Screening for Primary Open-Angle Glaucoma», toàn văn thật,
# 26 đề mục div) với «4937 từ thân bài, 0 nhóm đề mục IMRaD, 0 mục» — cổng mù cấu trúc ⇒ không luật cấu trúc nào đạt, và References
# cũng không bị bỏ (trang tường phí JAMA có danh mục tham khảo dài sẽ lọt qua ngưỡng 6000 từ). Nay đổi khối đó thành thẻ `<hN>` TRƯỚC
# khi đọc cấu trúc — HẸP: chỉ khi lớp của khối bọc có ĐỦ một lớp `h1`–`h6` VÀ một lớp `section-type-*`, và đề mục là khối
# `heading-text` đầu tiên sau nó (không chứa div lồng, trong 3000 ký tự, trước khối bọc kế tiếp). `div.h3` trơn (kiểu chữ Bootstrap ở
# thanh bên/quảng cáo) KHÔNG phải đề mục. Ngưỡng không đổi; đề mục div đi qua ĐÚNG các luật của thẻ h (tường phí · hậu bài · tóm tắt).
_KHOI_BOC_DE_MUC_DIV = re.compile(r"""<div\b[^>]*?\bclass\s*=\s*["']([^"']*)["'][^>]*>""", re.I)
_CHU_DE_MUC_DIV = re.compile(
    r"""<div\b[^>]*?\bclass\s*=\s*["'][^"']*\bheading-text\b[^"']*["'][^>]*>((?:(?!<div\b).)*?)</div\s*>""", re.S | re.I)
VUNG_DE_MUC_DIV = 3000
_DANH_SO = r"(?:(?:\d+(?:\.\d+)*|[IVXivx]+)[.):]?\s+)?"  # «3.», «IV.», «2.1» đứng đầu đề mục
_DUOI = r"(?:\s*\(\d+\))?\s*[:.]?"  # «References (52)», «Methods:»


def _mau_de_muc(*cum: str) -> re.Pattern:
    return re.compile(_DANH_SO + "(?:" + "|".join(cum) + ")" + _DUOI, re.I)


DE_MUC_TUONG_PHI = _mau_de_muc(
    r"access options", r"buy (?:this )?article(?: pdf)?", r"rent or buy(?: this article)?", r"purchase (?:this )?(?:pdf|article)",
    r"purchase access", r"get access(?: to (?:this|the full) article)?", r"access through your institution")
DE_MUC_HAU_BAI = _mau_de_muc(
    r"references?(?: and notes)?", r"notes and references", r"reference list", r"bibliography", r"literature cited", r"works cited",
    r"cited literature", r"tài liệu tham khảo", r"author information", r"article information", r"authors? and affiliations",
    r"acknowledge?ments?", r"footnotes", r"ethics declarations", r"additional information", r"rights and permissions",
    r"about this article", r"cite this article", r"share this article", r"this article is cited by", r"cited by", r"citing articles",
    r"similar content being viewed by others", r"related articles", r"recommended articles")
DE_MUC_TOM_TAT = _mau_de_muc(r"abstract", r"structured abstract", r"summary", r"key points", r"highlights", r"graphical abstract")
NHOM_IMRAD = (
    ("mo_bai", _mau_de_muc(r"introduction", r"background")),
    ("phuong_phap", _mau_de_muc(r"methods?", r"(?:materials?|patients?|subjects|participants) and methods?", r"methodology",
                                r"study design(?: and (?:setting|participants|methods?))?")),
    ("ket_qua", _mau_de_muc(r"results?", r"results and discussion", r"findings")),
    ("ban_luan", _mau_de_muc(r"discussion", r"results and discussion", r"interpretation", r"comments?", r"conclusions?",
                             r"general discussion")),
)
# Từ khoá cũ (chuỗi trong chữ thân bài) ánh xạ vào nhóm — giữ mọi kết luận «toàn văn» cũ không phụ thuộc đề mục thẻ.
_NHOM_TU_KHOA_CU = {"Introduction": "mo_bai", "Methods": "phuong_phap", "Results": "ket_qua", "Discussion": "ban_luan"}

# CHỮ CJK — TIẾNG TRUNG/NHẬT/HÀN (13/12/2026 — sự cố `audit/nhat-ky/2026-12-13-cong-toan-van-cjk.md`). Làn Chrome từ chối PMID
# 35435192 (Beijing Da Xue Xue Bao Yi Xue Ban, toàn văn tiếng Trung PMC9069046, đề mục «1. 资料与方法 · 2. 结果 · 3. 讨论») với
# «1270 từ thân bài, 2 nhóm đề mục IMRaD, 5 mục». Hai gốc: (1) chữ Hán không có khoảng trắng nên `len(x.split())` đếm cả một câu
# tiếng Trung là MỘT «từ» — ở thân bài, ở mỗi mục (`SO_TU_MOT_MUC`) và ở nhánh chữ thô; (2) đề mục IMRaD chỉ có tiếng Anh (2 nhóm
# đếm được là từ khoá cũ «Methods/Results» trong tóm tắt tiếng Anh). Nay: MỌI chỗ cổng đếm từ dùng `dem_tu`; đề mục IMRaD tiếng
# Trung (giản thể/phồn thể) vào đúng nhóm CHỈ khi là THẺ đề mục (fullmatch) — KHÔNG thêm vào `_NHOM_TU_KHOA_CU` (khớp chuỗi trong
# thân bài: «方法/结果/讨论» có trong câu văn thường ⇒ nới). Chiều chặt đi kèm: chữ Hán nay được đếm nên danh mục tham khảo tiếng
# Trung («参考文献») phải bị bỏ khỏi thân bài như References, và «摘要» là tóm tắt như Abstract. Ngưỡng không đổi.
_KY_TU_CJK = re.compile(r"[\u1100-\u11ff\u3040-\u309f\u30a0-\u30ff\u3130-\u318f\u31f0-\u31ff\u3400-\u4dbf\u4e00-\u9fff"
                        r"\uac00-\ud7af\uf900-\ufaff\uff66-\uff9f\U00020000-\U000323af]")  # Hán · Kana · Hangul
_DAU_CAU_CJK = re.compile(r"[\u3000-\u303f\uff01-\uff0f\uff1a-\uff20\uff3b-\uff40\uff5b-\uff65]")  # 、。「」，：（）… — không phải từ
_DANH_SO_CJK = r"(?:(?:\d+(?:\.\d+)*|[IVXivx]+)[.):．、：]?\s*|[一二三四五六七八九十]+\s*[、.．]\s*)?"  # «1.» «1 » «1» «一、»
_DUOI_CJK = r"(?:\s*[(（]\d+[)）])?\s*[:.：。]?"


def _mau_de_muc_cjk(*cum: str) -> re.Pattern:
    return re.compile(_DANH_SO_CJK + "(?:" + "|".join(cum) + ")" + _DUOI_CJK, re.I)


NHOM_IMRAD_CJK = (
    ("mo_bai", _mau_de_muc_cjk(r"引言", r"前言", r"背景")),
    ("phuong_phap", _mau_de_muc_cjk(r"(?:资料|資料|材料|对象|對象)[与與和]方法", r"方法")),
    ("ket_qua", _mau_de_muc_cjk(r"结果", r"結果")),
    ("ban_luan", _mau_de_muc_cjk(r"讨论", r"討論")),
)
DE_MUC_HAU_BAI_CJK = _mau_de_muc_cjk(r"参考文献", r"參考文獻")
DE_MUC_TOM_TAT_CJK = _mau_de_muc_cjk(r"摘要", r"中文摘要", r"英文摘要")


def dem_tu(vb: str) -> int:
    """Số TỪ TƯƠNG ĐƯƠNG của một đoạn chữ thô — đơn vị của MỌI ngưỡng số từ trong cổng (thân bài, mỗi mục, chữ thô).

    Chữ Hán/Kana/Hangul không tách từ bằng khoảng trắng (tiếng Hàn chỉ tách theo cụm), nên `len(x.split())` đếm cả câu là một
    «từ». Ở đây: token khoảng trắng của phần KHÔNG phải CJK (ký tự CJK và dấu câu CJK thay bằng khoảng trắng; dấu câu CJK không
    tính) + số ký tự CJK // 2. Chia 2 là ước BẢO THỦ — đo trên chính ca thật 35435192: tóm tắt tiếng Trung (332 chữ Hán + token
    Latin) ra 282 từ tương đương, trong khi tóm tắt tiếng Anh song song có 394 từ. Trang CJK phải dài hơn trang tiếng Anh mới
    chạm cùng ngưỡng, nên ngưỡng không bị nới. Không có ký tự CJK ⇒ đúng bằng `len(vb.split())` (hành vi cũ: trang không có chữ
    CJK giữ nguyên kết luận)."""
    so_cjk = len(_KY_TU_CJK.findall(vb))
    if not so_cjk:
        return len(vb.split())
    return len(_DAU_CAU_CJK.sub(" ", _KY_TU_CJK.sub(" ", vb)).split()) + so_cjk // 2


def chuan_hoa_de_muc_div(html: str) -> str:
    """Đổi đề mục dạng div của JAMA/Silverchair (`<div class="h3 … section-type-…">` + `<div class="heading-text">chữ</div>`) thành
    thẻ `<h3>chữ</h3>` để `phan_tich_trang_html` đọc được cấu trúc. Khối bọc thiếu lớp `hN` hoặc lớp `section-type-*`, hay không có
    `heading-text` trong vùng của nó ⇒ để nguyên. Chỉ thay khối `heading-text`; mọi chữ khác giữ nguyên chỗ."""
    boc = []
    for m in _KHOI_BOC_DE_MUC_DIV.finditer(html):
        lop = m.group(1).split()
        cap = [t.lower() for t in lop if re.fullmatch(r"h[1-6]", t, re.I)]
        if cap and any(t.lower().startswith("section-type-") for t in lop):
            boc.append((m.start(), m.end(), cap[0]))
    ra, vi_tri = [], 0
    for i, (_dau, cuoi, cap) in enumerate(boc):
        het = min(boc[i + 1][0] if i + 1 < len(boc) else len(html), cuoi + VUNG_DE_MUC_DIV)
        c = _CHU_DE_MUC_DIV.search(html, cuoi, het)
        if not c or c.start() < vi_tri:
            continue
        ra += [html[vi_tri:c.start()], f"<{cap}>{c.group(1)}</{cap}>"]
        vi_tri = c.end()
    ra.append(html[vi_tri:])
    return "".join(ra)


def phan_tich_trang_html(html: str) -> dict:
    """Tách THÂN BÀI của một trang HTML theo thẻ đề mục h1–h6. Trả {than_bai (chữ thô), tuong_phi [đề mục], hau_bai [đề mục đã bỏ],
    nhom_imrad {nhóm}, so_de_muc}. Khối hậu bài kéo tới đề mục kế tiếp CÙNG CẤP hoặc cao hơn; đề mục rỗng không phải ranh giới."""
    html = chuan_hoa_de_muc_div(re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", html, flags=re.S | re.I))
    than, tuong_phi, hau_bai, nhom = [], [], [], set()
    vi_tri, cap_bo, cap_tom_tat, so_de_muc, so_muc, muc_cho = 0, None, None, 0, 0, False
    for m in _THE_DE_MUC.finditer(html):
        doan = html[vi_tri:m.start()]
        if muc_cho and dem_tu(_chu_tho(doan)) >= SO_TU_MOT_MUC:
            so_muc += 1
        muc_cho = False
        if cap_bo is None:
            than.append(doan)
        vi_tri = m.end()
        chu = _chu_tho(m.group(2)).strip()
        if not chu:
            continue
        so_de_muc += 1
        cap = int(m.group(1)[1])
        if DE_MUC_TUONG_PHI.fullmatch(chu):
            tuong_phi.append(chu)
        if cap_bo is not None and cap > cap_bo:
            continue  # tiểu mục của khối hậu bài (Authors and Affiliations, Cite this article…)
        cap_bo = None
        if cap_tom_tat is not None and cap <= cap_tom_tat:
            cap_tom_tat = None
        if DE_MUC_HAU_BAI.fullmatch(chu) or DE_MUC_HAU_BAI_CJK.fullmatch(chu):
            cap_bo = cap
            hau_bai.append(chu)
            continue
        than.append(f" {chu} ")
        if cap_tom_tat is not None:
            continue  # tiểu mục TRONG tóm tắt có cấu trúc — không tính đề mục thân bài
        if DE_MUC_TOM_TAT.fullmatch(chu) or DE_MUC_TOM_TAT_CJK.fullmatch(chu):
            cap_tom_tat = cap
            continue
        if not DE_MUC_TUONG_PHI.fullmatch(chu):
            muc_cho = True
        nhom.update(ten for ten, mau in NHOM_IMRAD + NHOM_IMRAD_CJK if mau.fullmatch(chu))
    if muc_cho and dem_tu(_chu_tho(html[vi_tri:])) >= SO_TU_MOT_MUC:
        so_muc += 1
    if cap_bo is None:
        than.append(html[vi_tri:])
    return {"than_bai": _chu_tho(" ".join(than)), "tuong_phi": tuong_phi, "hau_bai": hau_bai, "nhom_imrad": nhom,
            "so_de_muc": so_de_muc, "so_muc_noi_dung": so_muc}


def la_toan_van_html(vb: str, *, loai_bai=None, tieu_de: str | None = None) -> tuple[bool, str]:
    """(có phải TOÀN VĂN?, lý do). `vb` nên là NGUYÊN VĂN HTML của trang — cổng đọc cấu trúc đề mục, mọi ngưỡng tính trên THÂN
    BÀI (đã bỏ References/hậu bài). Thứ tự: đề mục tường phí mà thân bài không tự chứng minh cấu trúc toàn văn (≥ 3 nhóm IMRaD
    bằng thẻ + ≥ 2500 từ, hoặc một trong hai luật cấu trúc cuối) ⇒ KHÔNG · ≥ 6000 từ (guideline
    dài) ⇒ CÓ · dấu trang giới thiệu kho ⇒ KHÔNG · ≥ 2500 từ + ≥ 3 nhóm IMRaD ⇒ CÓ · bài ngắn ≥ 1500 từ + ≥ 3 nhóm IMRaD bằng thẻ +
    ≥ 5 mục ⇒ CÓ · bài không IMRaD ≥ 2500 từ + ≥ 8 mục ⇒ CÓ · TÓM LƯỢC GUIDELINE có căn cứ metadata (`loai_tom_luoc_guideline`)
    ≥ 2500 từ + ≥ 3 mục ⇒ CÓ. Chữ thô không thẻ (tương thích ngược) thì MÙ cấu trúc: luật cũ.

    `loai_bai` (PubMed publication type) / `tieu_de` (tiêu đề PubMed): metadata THẬT do người gọi tra. Cả hai vắng ⇒ đọc dấu
    loại bài nhúng ở đầu tệp phiên Chrome (`doc_dau_loai_bai`); không có ⇒ luật chặt."""
    if not _LA_HTML.search(vb):
        so_tu = dem_tu(vb)
        de_muc = sum(1 for k in DE_MUC_TOAN_VAN if k in vb)
        dau = [k for k in DAU_TRANG_GIOI_THIEU if k in vb]
        if so_tu >= SO_TU_TOAN_VAN_KHONG_DE_MUC:
            return True, f"{so_tu} từ (chữ thô — không đọc được cấu trúc đề mục)"
        if dau:
            return False, f"trang giới thiệu kho lưu trữ ({', '.join(dau[:2])}; {so_tu} từ)"
        if so_tu >= SO_TU_TOAN_VAN_IMRAD and de_muc >= 3:
            return True, f"{so_tu} từ, {de_muc} đề mục"
        return False, f"không đủ dấu hiệu toàn văn ({so_tu} từ, {de_muc} đề mục IMRaD)"
    pt = phan_tich_trang_html(vb)
    than = pt["than_bai"]
    so_tu, muc, nhom_the = dem_tu(than), pt["so_muc_noi_dung"], pt["nhom_imrad"]
    bo = f"; bỏ {len(pt['hau_bai'])} khối hậu bài" if pt["hau_bai"] else ""
    imrad_the = len(nhom_the) >= 3 and so_tu >= SO_TU_TOAN_VAN_IMRAD
    imrad_ngan = len(nhom_the) >= 3 and so_tu >= SO_TU_IMRAD_NGAN and muc >= SO_MUC_IMRAD_NGAN
    tong_quan = so_tu >= SO_TU_TOAN_VAN_IMRAD and muc >= SO_MUC_TONG_QUAN
    if pt["tuong_phi"] and not (imrad_the or imrad_ngan or tong_quan):
        return False, f"tường phí — đề mục «{pt['tuong_phi'][0]}», thân bài không có cấu trúc toàn văn ({so_tu} từ, {muc} mục{bo})"
    if so_tu >= SO_TU_TOAN_VAN_KHONG_DE_MUC:
        return True, f"{so_tu} từ thân bài{bo}"
    dau = [k for k in DAU_TRANG_GIOI_THIEU if k in _chu_tho(vb)]
    if dau:
        return False, f"trang giới thiệu kho lưu trữ ({', '.join(dau[:2])}; {so_tu} từ thân bài)"
    nhom = nhom_the | {n for k, n in _NHOM_TU_KHOA_CU.items() if k in than or k.upper() in than}
    if so_tu >= SO_TU_TOAN_VAN_IMRAD and len(nhom) >= 3:
        return True, f"{so_tu} từ thân bài, {len(nhom)} nhóm đề mục IMRaD{bo}"
    if imrad_ngan:
        return True, f"bài ngắn có cấu trúc IMRaD ({so_tu} từ thân bài, {len(nhom_the)} nhóm, {muc} mục{bo})"
    if tong_quan:
        return True, f"bài không IMRaD có cấu trúc ({so_tu} từ thân bài, {muc} mục nội dung{bo})"
    if loai_bai is None and tieu_de is None:
        nhung = doc_dau_loai_bai(vb)
        if nhung:
            loai_bai, tieu_de = nhung["pubtype"], nhung["tieu_de"]
    can_cu = loai_tom_luoc_guideline(loai_bai, tieu_de)
    if can_cu and so_tu >= SO_TU_TOAN_VAN_IMRAD and muc >= SO_MUC_GUIDELINE:
        return True, f"tóm lược guideline có cấu trúc ({can_cu}; {so_tu} từ thân bài, {muc} mục nội dung{bo})"
    them = (f"; {can_cu} nhưng chưa đủ sàn tóm lược guideline ≥ {SO_TU_TOAN_VAN_IMRAD} từ + ≥ {SO_MUC_GUIDELINE} mục"
            if can_cu else "")
    return False, f"không đủ dấu hiệu toàn văn ({so_tu} từ thân bài, {len(nhom)} nhóm đề mục IMRaD, {muc} mục{bo}{them})"


def cho_qua_neu_la_guideline(vb: str) -> bool:
    """Metadata loại bài có ĐỔI được kết luận của cổng cho trang này không: luật chặt từ chối, nhưng nếu là tóm lược guideline thì
    nhận. Người gọi chỉ tra PubMed khi True — trang tường phí / chỉ tóm tắt / giới thiệu kho không bao giờ kéo theo lượt tra."""
    return not la_toan_van_html(vb, loai_bai=(), tieu_de="")[0] and la_toan_van_html(vb, loai_bai=("Guideline",))[0]


def tra_loai_bai_pubmed(pmid: str, *, mo=None) -> tuple[dict | None, str]:
    """Metadata loại bài THẬT của MỘT PMID: ({pubtype, tieu_de, nguon, luc}, "") hoặc (None, lý do). NCBI esummary trước; NCBI
    chặn/lỗi ⇒ Europe PMC (SRC:MED, resultType=core — `pubTypeList`). Bản ghi phải mang ĐÚNG PMID đã hỏi. Không tra được ⇒ None:
    cổng giữ luật chặt (chưa biết ≠ guideline). Không gửi email/định danh người dùng. `mo` thay `urlopen` (test)."""
    import urllib.parse as _up
    import urllib.request as _rq
    from datetime import datetime, timezone
    mo = mo or _rq.urlopen
    pm = str(pmid).strip()
    if not pm.isdigit():
        return None, f"PMID không hợp lệ «{pm}»"
    luc = datetime.now(timezone.utc).isoformat(timespec="seconds")
    loi = []
    try:
        du_lieu = mo("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pm,
                     timeout=20).read()
        if la_trang_chan_ncbi(du_lieu):
            loi.append("NCBI đang chặn IP")
        else:
            r = json.loads(du_lieu)["result"][pm]
            if str(r.get("uid")) == pm and isinstance(r.get("pubtype"), list):
                return {"pubtype": [str(x) for x in r["pubtype"]], "tieu_de": str(r.get("title") or ""),
                        "nguon": "PubMed esummary", "luc": luc}, ""
            loi.append("esummary không có bản ghi đúng PMID")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:  # URLError/timeout là OSError
        loi.append(f"NCBI {type(e).__name__}")
    try:
        q = _up.quote(f"EXT_ID:{pm} AND SRC:MED")
        js = json.loads(mo("https://www.ebi.ac.uk/europepmc/webservices/rest/search?resultType=core&format=json&pageSize=1"
                           f"&query={q}", timeout=25).read())
        kq = (js.get("resultList") or {}).get("result") or []
        if kq and str(kq[0].get("pmid")) == pm:
            pt = (kq[0].get("pubTypeList") or {}).get("pubType") or []
            pt = [pt] if isinstance(pt, str) else pt
            return {"pubtype": [str(x) for x in pt], "tieu_de": str(kq[0].get("title") or ""), "nguon": "Europe PMC (MED)",
                    "luc": luc}, ""
        loi.append("Europe PMC không có bản ghi đúng PMID")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        loi.append(f"Europe PMC {type(e).__name__}")
    return None, "không tra được loại bài (" + "; ".join(loi) + ")"


def dem_toan_van(kho: Path) -> dict[str, set[str]]:
    """PMID có toàn văn trong kho theo LOẠI tệp ở gốc kho (XML JATS · PDF/HTML Unpaywall · _CHR phiên Chrome · TDM…) cộng
    `trinh_duyet/` (đọc qua làn trình duyệt có bác sĩ — hồ sơ trích xuất, KHÔNG lưu bản). Trước 04/10 sổ phủ chỉ đếm `*.xml`
    nên báo thấp hơn thật (203/676 trong khi 337/676 PMID đã có toàn văn hoặc đã được đọc toàn văn). Từ 15/10 (W8) chỉ là THÔNG
    TIN PHỤ theo tên tệp — số tổng độ phủ đi qua `doc_toan_van_co_nguoi.pmid_da_phu` (nguồn sự thật `bao_phu_cuc_bo`)."""
    loai: dict[str, set[str]] = {}
    for q in kho.glob("PMID-*"):
        m = re.match(r"PMID-(\d+)(?:_([A-Za-z]+))?", q.name)
        if not m or not q.is_file():
            continue
        nhan = "XML" if q.suffix.lower() == ".xml" else (m.group(2) or "khác").upper()
        loai.setdefault(nhan, set()).add(m.group(1))
    td = kho / "trinh_duyet"
    if td.is_dir():
        for q in td.glob("PMID-*"):
            m = re.match(r"PMID-(\d+)", q.name)
            if m:
                loai.setdefault("TRINH_DUYET", set()).add(m.group(1))
    return loai


def la_trang_chan_ncbi(du_lieu: bytes) -> bool:
    """NCBI chặn IP thì trả HTML «NCBI - WWW Error Blocked Diagnostic» với mã 200 — không phải JSON."""
    dau = du_lieu[:3000].lower()
    return b"blocked diagnostic" in dau or b"blocked for possible abuse" in dau


EPMC_REST = "https://www.ebi.ac.uk/europepmc/webservices/rest"


def la_jats_toan_van(du_lieu: bytes | None) -> bool:
    """JATS có thân bài — KHÔNG phải trang HTML (trang chặn NCBI cũng chứa «<body»: chỉ xét «<body» là lưu nhầm trang chặn)."""
    if not du_lieu:
        return False
    dau = du_lieu[:3000].lower()
    if b"<html" in dau or b"<!doctype html" in dau or la_trang_chan_ncbi(du_lieu):
        return False
    return b"<article" in dau and b"<body" in du_lieu


def _lay(url: str, timeout: int = 60) -> bytes:
    import urllib.request as _rq
    return _rq.urlopen(url, timeout=timeout).read()


def lien_ket_pmc_epmc(pmids: list[str], lay=None) -> dict[str, tuple[str, bool]]:
    """PMID → (PMCID chỉ phần số, có thuộc tập truy cập mở không) qua Europe PMC — đường dự phòng khi NCBI elink hỏng.

    Đo 11/10/2026: NCBI chặn IP ⇒ elink trả trang HTML ⇒ JSONDecodeError ⇒ bước gom DỪNG, bỏ cả tầng Unpaywall: lượt toàn văn
    63 chủ đề báo 49 bài «có bản truy cập mở mà chưa gom». Lỗi mạng của Europe PMC ném ra (người gọi báo hạ tầng)."""
    import json as _json
    import urllib.parse as _up
    lay = lay or _lay
    ra: dict[str, tuple[str, bool]] = {}
    for i in range(0, len(pmids), 80):
        lo = pmids[i:i + 80]
        q = _up.quote("(" + " OR ".join(f"EXT_ID:{p}" for p in lo) + ") AND SRC:MED")
        js = _json.loads(lay(f"{EPMC_REST}/search?resultType=lite&format=json&pageSize=1000&query={q}"))
        for r in (js.get("resultList") or {}).get("result") or []:
            pm, pmc = str(r.get("pmid") or ""), str(r.get("pmcid") or "")
            if pm in lo and pmc.upper().startswith("PMC"):
                ra[pm] = (pmc[3:], r.get("isOpenAccess") == "Y")
    return ra


def tai_jats(gom, pmcid: str, la_oa: bool | None, trang: dict, lay=None) -> tuple[bytes | None, str]:
    """Toàn văn JATS của một PMCID: NCBI efetch trước, NCBI chặn/lỗi/trả HTML ⇒ Europe PMC.

    Trả (JATS, "ok") · (None, "khong_oa") khi NCBI TRẢ LỜI là bài không thuộc tập OA (ghi sổ 30 ngày như cũ) ·
    (None, "khong_oa_epmc") khi Europe PMC nói không OA — KHÔNG ghi sổ (NCBI có thể có bản thảo tác giả khi hết chặn) ·
    (None, "rut_bai_pmc") khi PMC Cloud ghi bài đã rút · (None, "loi") khi chưa tải được (lượt sau thử lại).
    Trang chặn NCBI chứa «<body» ⇒ không bao giờ được lưu làm toàn văn.

    Europe PMC «không OA» trong lúc NCBI chặn/lỗi ⇒ thử PMC Cloud S3 (13/10/2026): bản thảo tác giả NIH bị Europe PMC ghi
    `isOpenAccess="N"` nhưng PMC phát cho khai thác văn bản — đúng thứ efetch NCBI vẫn trả khi không bị chặn. NCBI không chặn
    thì giữ nguyên hành vi cũ (không gọi gì)."""
    if la_oa is False:
        return tai_jats_pmc_s3(pmcid, lay) if trang.get("ncbi_chan") else (None, "khong_oa_epmc")
    if not trang.get("ncbi_chan"):
        try:
            xml = gom.tai_toan_van(pmcid)
        except Exception:  # noqa: BLE001 — lỗi mạng NCBI ⇒ thử Europe PMC
            xml = b""
        if xml is None:
            return None, "khong_oa"
        if la_jats_toan_van(xml):
            return xml, "ok"
        if xml and la_trang_chan_ncbi(xml):
            trang["ncbi_chan"] = True
            print("  ⚠ NCBI đang chặn IP này (trang «Blocked Diagnostic») — tải toàn văn qua Europe PMC cho phần còn lại")
    try:
        b = tai_jats_epmc(pmcid, lay)
    except Exception:  # noqa: BLE001
        return None, "loi"
    return (b, "ok") if b else (None, "loi")


def tai_jats_epmc(pmcid: str, lay=None) -> bytes | None:
    """JATS toàn văn của bài truy cập mở từ Europe PMC; trả về không phải JATS ⇒ None. Lỗi mạng/HTTP ném ra (chưa tải được)."""
    b = (lay or _lay)(f"{EPMC_REST}/PMC{pmcid}/fullTextXML")
    return b if la_jats_toan_van(b) else None


# PMC Cloud Service (bucket S3 công khai của NIH, không cùng hạ tầng với NCBI nên không dính lệnh chặn IP). Đo 13/10/2026 ca
# PMID 22591294 (Ray, NEJM 2012, PMC3374857, NIHMS381524): Europe PMC ghi «N», bucket có `PMC3374857.1/` với
# `license_code: "TDM"`, `is_manuscript: true`; md5 của bản XML lưu tay trùng md5 trong siêu dữ liệu.
PMC_S3 = "https://pmc-oa-opendata.s3.amazonaws.com"
# README.txt của bucket: `license_code` là mã Creative Commons, hoặc «TDM» cho bản thảo tác giả có toàn văn dùng được cho
# khai thác văn bản. Mã khác/rỗng ⇒ không lưu.
GIAY_PHEP_PMC_TDM = "TDM"


def giay_phep_pmc_s3_cho_phep(license_code: str | None) -> bool:
    """«TDM» hoặc giấy phép mở (cùng tập với cổng Unpaywall: CC BY*, CC0, phạm vi công cộng). PMC ghi «CC BY-NC» có khoảng
    trắng nên chuẩn hoá về dạng gạch nối trước khi so."""
    lic = (license_code or "").strip()
    if lic.upper() == GIAY_PHEP_PMC_TDM:
        return True
    return la_giay_phep_mo(re.sub(r"[\s_]+", "-", lic.lower()))


def _co_khong(v) -> bool | None:
    """Cờ trong JSON của PMC: true/false (tài liệu PMC có chỗ viết «yes»/«no») — còn lại ⇒ None, tức KHÔNG BIẾT."""
    if isinstance(v, bool):
        return v
    s = v.strip().lower() if isinstance(v, str) else ""
    return True if s in ("yes", "true") else False if s in ("no", "false") else None


def phien_ban_pmc_s3(pmcid: str, lay=None) -> list[int]:
    """Các phiên bản `PMC<id>.<n>/` có trong bucket, tra bằng DANH MỤC (ListObjectsV2; tiền tố «PMC<id>.» có dấu chấm để không
    lẫn PMC<id>0…). Không thử «.1» mò: tài liệu PMC Cloud nói có bài có bản 2 mà không có bản 1. Trả về không phải danh mục S3
    hoặc danh mục bị cắt ⇒ NÉM lỗi; [] chỉ khi danh mục khẳng định bài không có trong bucket."""
    vb = (lay or _lay)(f"{PMC_S3}/?list-type=2&prefix=PMC{pmcid}.&delimiter=/").decode("utf-8", errors="replace")
    if "<ListBucketResult" not in vb:
        raise ValueError("trả về không phải danh mục S3")
    if re.search(r"<IsTruncated>\s*true", vb, flags=re.I):
        raise ValueError("danh mục S3 bị cắt — chưa chắc đã thấy mọi phiên bản")
    return sorted({int(n) for n in re.findall(rf"<Prefix>PMC{pmcid}\.(\d+)/</Prefix>", vb)})


def chon_ban_pmc_s3(pmcid: str, ds: list[tuple[int, dict]]) -> tuple[tuple[int, dict] | None, str]:
    """Chọn phiên bản được LƯU từ siêu dữ liệu MỌI phiên bản (không gọi mạng). Trả ((n, meta), "ok") ·
    (None, "loi") khi siêu dữ liệu lệch khoá (pmcid/version) hoặc cờ `is_retracted` không rõ — KHÔNG BIẾT không phải «chưa rút» ·
    (None, "rut_bai_pmc") khi BẤT KỲ phiên bản nào ghi đã rút — tín hiệu dương, không lưu bản nào ·
    (None, "khong_oa_epmc") khi không phiên bản nào mang giấy phép cho phép.

    Nhiều bản được phép ⇒ bản công bố chính thức trước bản thảo tác giả, rồi số phiên bản lớn hơn (tài liệu PMC: số lớn hơn
    KHÔNG có nghĩa là mới hơn, nên không chọn chỉ theo số)."""
    for n, md in ds:
        if not isinstance(md, dict) or md.get("pmcid") != f"PMC{pmcid}" or str(md.get("version")) != str(n):
            return None, "loi"
    rut = [_co_khong(md.get("is_retracted")) for _, md in ds]
    if any(rut):
        return None, "rut_bai_pmc"
    if None in rut:
        return None, "loi"
    duoc = [(n, md) for n, md in ds if giay_phep_pmc_s3_cho_phep(md.get("license_code"))]
    if not duoc:
        return None, "khong_oa_epmc"
    return max(duoc, key=lambda c: (_co_khong(c[1].get("is_manuscript")) is False, c[0])), "ok"


def tai_jats_pmc_s3(pmcid: str, lay=None) -> tuple[bytes | None, str]:
    """JATS từ PMC Cloud S3 cho bài Europe PMC ghi «không OA» trong lúc NCBI chặn/lỗi. Chỉ lưu khi `license_code` cho phép,
    `is_retracted` là false, md5 tệp khớp tham số `md5` trong `xml_url`, và tệp là JATS có thân bài.

    Trả (JATS, "ok") · (None, "khong_oa_epmc") khi giấy phép không cho phép hoặc bài không có trong bucket (như cũ, không ghi
    sổ) · (None, "rut_bai_pmc") · (None, "loi") khi lỗi mạng, siêu dữ liệu lạ, md5 lệch hoặc tệp không phải JATS (lượt sau
    thử lại)."""
    lay = lay or _lay
    if not re.fullmatch(r"\d{1,10}", pmcid or ""):
        return None, "loi"
    try:
        ds = [(n, json.loads(lay(f"{PMC_S3}/PMC{pmcid}.{n}/PMC{pmcid}.{n}.json"))) for n in phien_ban_pmc_s3(pmcid, lay)]
    except Exception:  # noqa: BLE001 — lỗi mạng/JSON hỏng ⇒ chưa tải được
        return None, "loi"
    if not ds:
        return None, "khong_oa_epmc"
    chon, ket_luan = chon_ban_pmc_s3(pmcid, ds)
    if chon is None:
        if ket_luan == "rut_bai_pmc":
            print(f"  ⛔ PMC Cloud ghi PMC{pmcid} ĐÃ RÚT — không lưu bản nào")
        return None, ket_luan
    n, md = chon
    m = re.fullmatch(rf"s3://pmc-oa-opendata/(PMC{pmcid}\.{n}/PMC{pmcid}\.{n}\.xml)\?md5=([0-9a-fA-F]{{32}})",
                     str(md.get("xml_url") or ""))
    if not m:
        return None, "loi"
    try:
        b = lay(f"{PMC_S3}/{m.group(1)}")
    except Exception:  # noqa: BLE001
        return None, "loi"
    if hashlib.md5(b, usedforsecurity=False).hexdigest() != m.group(2).lower():
        print(f"  ⚠ PMC Cloud PMC{pmcid}.{n}: md5 tệp XML lệch siêu dữ liệu — không lưu, lượt sau thử lại")
        return None, "loi"
    if not la_jats_toan_van(b):
        return None, "loi"
    loai = {True: "bản thảo tác giả", False: "bản công bố"}.get(_co_khong(md.get("is_manuscript")), "loại bản không rõ")
    print(f"  ✓ PMC Cloud S3: PMC{pmcid}.{n} ({loai}, giấy phép {md.get('license_code')})")
    return b, "ok"


def doi_cua_pmid(pm: str, email: str, trang_thai: dict) -> str:
    """DOI của một PMID ("" = bài KHÔNG có DOI). NCBI esummary trước, rồi Europe PMC (EXT_ID:<pmid> AND SRC:MED).

    Đo 11/10/2026: NCBI trả trang chặn cho MỌI esummary ⇒ cả 13 bài của chủ đề COPD báo «JSONDecodeError — chưa lấy
    được» như thể Unpaywall hỏng, tầng 2 không chạy được bài nào. Thấy trang chặn MỘT lần thì cả lượt không gọi NCBI nữa
    (`trang_thai["ncbi_chan"]` — gọi tiếp vào IP đang bị chặn chỉ kéo dài lệnh chặn). Lỗi mạng/JSON hỏng lẻ tẻ chỉ chuyển
    bài đó sang Europe PMC. Cả hai nguồn không trả lời được ⇒ NÉM lỗi, không trả "" (rỗng là khẳng định «không có DOI»)."""
    import json as _json
    import urllib.parse as _up
    import urllib.request as _rq
    if not trang_thai.get("ncbi_chan"):
        u = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
             f"?db=pubmed&id={pm}&retmode=json&email={email}")
        try:
            du_lieu = _rq.urlopen(u, timeout=20).read()
            if la_trang_chan_ncbi(du_lieu):
                trang_thai["ncbi_chan"] = True
                print("  ⚠ NCBI đang chặn IP này (trang «Blocked Diagnostic») — lấy DOI qua Europe PMC cho phần còn lại")
            else:
                ids = _json.loads(du_lieu)["result"][pm].get("articleids", [])
                return next((x["value"] for x in ids if x.get("idtype") == "doi"), "")
        except (OSError, ValueError, KeyError, TypeError):  # URLError/timeout là OSError; JSON hỏng là ValueError
            pass
    q = _up.quote(f"EXT_ID:{pm} AND SRC:MED")
    js = _json.loads(_rq.urlopen("https://www.ebi.ac.uk/europepmc/webservices/rest/search"
                                 f"?resultType=lite&format=json&pageSize=1&query={q}", timeout=25).read())
    kq = (js.get("resultList") or {}).get("result") or []
    if not kq:
        raise LookupError(f"Europe PMC không có bản ghi PMID {pm}")
    return kq[0].get("doi") or ""


MIEN_PHAN_GIAI_DOI = ("doi.org", "dx.doi.org")


def _phan_giai_doi_mac_dinh(doi: str) -> str:
    """URL đích ĐÃ ĐĂNG KÝ của DOI qua API handle của doi.org (`doc_toan_van_co_nguoi.tra_doi_dich`) — KHÔNG tải trang NXB.
    Lỗi/không nạp được bảng ⇒ "" (người gọi giữ URL doi.org như cũ: cổng vẫn đóng, không lặng lẽ cho qua)."""
    try:
        return _nap_dtv().tra_doi_dich(doi) or ""
    except Exception:  # noqa: BLE001 — bảng vắng (None)/lỗi mạng ⇒ không phân giải được, KHÔNG kết luận gì về giấy phép
        return ""


def vi_tri_oa_duoc_luu(uj: dict, doi: str, *, dtv=None, phan_giai_doi=None) -> tuple[list[str], str]:
    """Các URL OA mà CỔNG ĐIỀU KHOẢN cho lưu, theo thứ tự thử: `best_oa_location` trước, rồi các vị trí còn lại của
    `oa_locations` (18/10/2026). Trước đó tầng này chỉ xét best ⇒ bài có bản CC ở kho trường (vd PMID 42240859: best là bản
    không giấy phép, kho Glasgow có bản CC BY-SA) bị bỏ. Mỗi vị trí qua CÙNG `quyet_dinh_unpaywall` — không nới cổng.
    Trả (danh sách URL được lưu, lý do từ chối của vị trí ĐẦU TIÊN bị chặn — để định tuyến như cũ khi không vị trí nào được).

    VỊ TRÍ «doi.org» (13/12/2026 — `audit/nhat-ky/2026-12-13-unpaywall-vi-tri-doi-org-bo-qua-giay-phep-cap-nxb.md`): vị trí NXB
    của bài Gold OA thường chỉ là `https://doi.org/<DOI>` (East Asian Arch Psychiatry 10.12809/eaap2507, Am J Transl Res
    10.62347/SMMI7857, MMWR 10.15585/…). `GIAY_PHEP_MO_CAP_NXB` xét theo MIỀN của URL nên doi.org KHÔNG BAO GIỜ khớp miền NXB ⇒ bài
    của NXB đã đọc điều khoản (EASAP, e-Century) vẫn bị «chua_kiem» và rơi xuống hàng chờ làn Chrome. `phan_giai_doi` (DOI → URL
    đích đã đăng ký; vắng ⇒ không phân giải, hành vi cũ) thay URL doi.org bằng URL đích TRƯỚC khi xét cổng và trước khi tải — cổng
    giữ nguyên, chỉ được xét đúng miền thật. Phân giải lỗi/rỗng/không phải http(s) ⇒ giữ URL doi.org (cổng đóng như cũ)."""
    if not uj.get("is_oa"):
        return [], ""
    best = uj.get("best_oa_location") or {}
    duoc: list[str] = []
    ly_dau, thay = "", set()
    for loc in [best] + list(uj.get("oa_locations") or []):
        url = (loc or {}).get("url_for_pdf") or (loc or {}).get("url")
        if not url or url in thay:
            continue
        thay.add(url)
        if phan_giai_doi is not None and urlparse(url).hostname in MIEN_PHAN_GIAI_DOI:
            doi_url = unquote(urlparse(url).path.lstrip("/")) or doi
            try:
                dich = phan_giai_doi(doi_url) or ""
            except Exception:  # noqa: BLE001 — resolver hỏng ⇒ giữ doi.org, cổng đóng như cũ
                dich = ""
            # URL đích lại là doi.org (hay miền lạ) thì cổng phía dưới tự đóng — không cần nhánh riêng
            if urlparse(dich).scheme in ("http", "https"):
                if dich in thay:
                    continue
                thay.add(dich)
                url = dich
        ok, ly = quyet_dinh_unpaywall(doi, url, loc.get("license"), dtv=dtv)
        if ok:
            duoc.append(url)
        elif not ly_dau:
            ly_dau = ly
    return duoc, ly_dau


_TTCC = None


def _nap_ttcc():
    """Nạp `tools/tom_tat_chung_cu_word.py` để dùng CHUNG phép kiểm định danh của bước ⑨ (`tach_trang` + `khop_dinh_danh`) —
    không viết logic song song. Lỗi ⇒ None: người gọi KHÔNG lưu (fail-closed)."""
    global _TTCC
    if _TTCC is None:
        try:
            sp = importlib.util.spec_from_file_location("_ttcc_gom_tv", REPO / "tools" / "tom_tat_chung_cu_word.py")
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
            _TTCC = mod
        except Exception:  # noqa: BLE001
            _TTCC = False
    return _TTCC or None


def kiem_dinh_danh_upw(du_lieu: bytes, *, loai: str, doi: str, tieu_de: str) -> tuple[str, str]:
    """CỔNG ĐỊNH DANH của tầng 2 (02/11/2026 — `audit/nhat-ky/2026-11-02-unpaywall-pdf-sai-bai.md`): bản tải về có đúng là bài
    của DOI này không, xét TRƯỚC khi ghi kho. Ca thật: PMID 38099896 (ISHLT 2023 frailty) nhận PDF một bài JMIR khác hẳn từ kho
    KU Leuven (Unpaywall ghi cc-by) — tầng này chỉ kiểm 5 byte «%PDF-» nên tệp sai vào kho với tên hợp lệ, cổng BH161 tính «đã
    đọc toàn văn», EndNote gắn nhầm. Luật là CỦA BƯỚC ⑨ (`khop_dinh_danh`): DOI có trong văn bản, hoặc ≥ 60% từ (≥ 4 chữ) của
    tiêu đề có ở 3 trang đầu. `loai` ∈ {"pdf", "html", "jats"}; HTML/JATS dùng THÂN BÀI cắt thành «trang» `SO_TU_MOT_TRANG_HTML` từ.

    Trả (kết luận, lý do): «dung» (chỉ kết luận này được lưu) · «sai_bai» (đọc được chữ mà không khớp) · «khong_kiem_duoc» (PDF
    hỏng/không có lớp chữ, Unpaywall không có tiêu đề) · «thieu_cong_cu» (không nạp được bước ⑨/pypdf — lỗi MÁY, không ghi sổ)."""
    tt = _nap_ttcc()
    if tt is None:
        return "thieu_cong_cu", "không nạp được phép kiểm định danh của bước ⑨ (tools/tom_tat_chung_cu_word.py)"
    if loai == "pdf":
        try:
            trang = tt.tach_trang(du_lieu)
        except ImportError as exc:
            return "thieu_cong_cu", f"thiếu thư viện đọc PDF ({exc.name or 'pypdf'})"
        except Exception as exc:  # noqa: BLE001 — pypdf ném nhiều loại lỗi với tệp hỏng
            return "khong_kiem_duoc", f"không đọc được PDF ({type(exc).__name__})"
    else:
        vb = du_lieu.decode("utf-8", errors="replace")
        tu = (phan_tich_trang_html(vb)["than_bai"] if loai == "html" else _chu_tho(vb)).split()
        trang = [" ".join(tu[i:i + SO_TU_MOT_TRANG_HTML]) for i in range(0, len(tu), SO_TU_MOT_TRANG_HTML)]
    if len(" ".join(trang[:3]).split()) < SO_TU_TOI_THIEU_DINH_DANH:
        return "khong_kiem_duoc", "ba trang đầu gần như không có chữ (PDF ảnh/hỏng) — không đối chiếu được tiêu đề"
    khop, ly_do = tt.khop_dinh_danh(trang, doi, tieu_de)
    if khop:
        return "dung", ly_do
    return ("sai_bai" if (tieu_de or "").strip() else "khong_kiem_duoc"), ly_do


def dinh_danh_jats(du_lieu: bytes) -> dict[str, str]:
    """PMID/DOI mà CHÍNH tệp JATS khai trong `<article-meta>` — không lấy ở danh mục tham khảo, bài liên quan hay `<sub-article>`."""
    m = re.search(r"<article-meta\b.*?</article-meta>", du_lieu.decode("utf-8", errors="replace"), re.S | re.I)
    ra: dict[str, str] = {}
    for the, gia_tri in re.findall(r"<article-id\b([^>]*)>\s*([^<]+?)\s*</article-id>", m.group(0) if m else "", re.I):
        loai = re.search(r"pub-id-type\s*=\s*[\"'](pmid|doi)[\"']", the, re.I)
        if loai:
            ra.setdefault(loai.group(1).lower(), re.sub(r"^https?://(dx\.)?doi\.org/", "", gia_tri.strip(), flags=re.I).lower())
    return ra


def kiem_jats_dung_bai(du_lieu: bytes, *, pmid: str, doi: str = "", tra_doi=None) -> tuple[str, str]:
    """Tệp JATS có đúng là bài `pmid` không, theo định danh TỰ KHAI của tệp (22/12/2026 —
    `audit/nhat-ky/2026-12-22-toan-van-pmc-sai-phien-ban.md`). Tiêu đề không phân biệt được đề cương/bản cũ Cochrane với bản mới, hay
    tiền ấn phẩm với bài đã đăng; PMID/DOI ở article-meta thì được. PMID trùng, hoặc DOI trùng (hai bản ghi PubMed của MỘT bài — ca
    43038311/41212824) ⇒ «dung». `tra_doi()` chỉ được gọi khi cần DOI mà chưa có.

    Trả: «dung» · «sai_bai» · «khong_kiem_duoc» (khai PMID khác mà chưa lấy được DOI để loại trừ trùng bản ghi) · «khong_khai»
    (tệp không khai gì so được — người gọi dùng phép so tiêu đề)."""
    k = dinh_danh_jats(du_lieu)
    if k.get("pmid") and k["pmid"] == str(pmid):
        return "dung", "article-meta khai đúng PMID"
    if not k.get("pmid") and not k.get("doi"):
        return "khong_khai", "tệp không khai PMID/DOI ở article-meta"
    khai = " · ".join(f"{t.upper()} {k[t]}" for t in ("pmid", "doi") if k.get(t))
    if k.get("doi") and not doi and tra_doi is not None:
        try:
            doi = tra_doi() or ""
        except (OSError, ValueError, LookupError) as exc:
            return "khong_kiem_duoc", f"tệp khai {khai}; chưa lấy được DOI của PMID {pmid} để đối chiếu ({type(exc).__name__})"
    if k.get("doi") and doi and k["doi"] == doi.strip().lower():
        return "dung", "article-meta khai đúng DOI"
    if k.get("pmid") or doi:
        return "sai_bai", f"tệp là bài khác — article-meta khai {khai}, cần PMID {pmid}" + (f" (DOI {doi})" if doi else "")
    return "khong_khai", f"tệp chỉ khai {khai}, bản ghi không có DOI để so"


def doc_so_url_sai_bai(kho: Path) -> dict:
    """Sổ `SO_URL_SAI_BAI`: {pmid: {url: {ngay, loai, ly_do, doi}}}. Vắng/hỏng ⇒ {} — mất sổ chỉ làm tải lại một lần, cổng định
    danh vẫn chặn bản sai."""
    try:
        so = json.loads((kho / SO_URL_SAI_BAI).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return so if isinstance(so, dict) else {}


def url_sai_bai_con_han(so: dict, pm: str, url: str, hom_nay: date | None = None) -> dict | None:
    """Mục sổ của (PMID, URL) nếu còn hạn `HAN_URL_SAI_BAI` ngày; ngày hỏng/tương lai/hết hạn ⇒ None (thử lại)."""
    muc = (so.get(pm) if isinstance(so.get(pm), dict) else {}).get(url)
    if not isinstance(muc, dict):
        return None
    try:
        tuoi = ((hom_nay or date.today()) - date.fromisoformat(str(muc.get("ngay")))).days
    except ValueError:
        return None
    return muc if 0 <= tuoi < HAN_URL_SAI_BAI else None


def ghi_url_sai_bai(kho: Path, pm: str, url: str, *, doi: str, loai: str, ly_do: str, hom_nay: date | None = None) -> None:
    """Ghi (PMID, URL) vào sổ, bỏ mục hết hạn; ghi nguyên tử. Lỗi ghi ném OSError (người gọi chỉ cảnh báo)."""
    hom_nay = hom_nay or date.today()
    cu = doc_so_url_sai_bai(kho)
    so = {p: {u: m for u, m in d.items() if url_sai_bai_con_han(cu, p, u, hom_nay)} for p, d in cu.items() if isinstance(d, dict)}
    so.setdefault(pm, {})[url] = {"ngay": hom_nay.isoformat(), "loai": loai, "ly_do": ly_do, "doi": doi}
    _ghi_nguyen_tu(kho / SO_URL_SAI_BAI, json.dumps({p: d for p, d in so.items() if d}, ensure_ascii=False, indent=1,
                                                    sort_keys=True).encode("utf-8"))


def _tu_choi_dinh_danh(pm: str, url: str, doi: str, ket_luan: str, ly_do: str, ten_ban: str) -> str:
    """Bản bị cổng định danh từ chối: vào SAI_BAI_UNPAYWALL; «sai_bai»/«khong_kiem_duoc» vào sổ URL (lỗi MÁY thì không — lượt
    sau thử lại). Trả dòng ⚠ cho người gọi in."""
    SAI_BAI_UNPAYWALL.append((pm, doi, url, f"{ket_luan}: {ly_do}"))
    ghi = ""
    if ket_luan in ("sai_bai", "khong_kiem_duoc"):
        try:
            ghi_url_sai_bai(KHO, pm, url, doi=doi, loai=ket_luan, ly_do=f"{ten_ban}: {ly_do}")
            ghi = f" — ghi sổ {SO_URL_SAI_BAI} ({HAN_URL_SAI_BAI} ngày không tải lại URL này)"
        except OSError as exc:
            ghi = f" — ⚪ chưa ghi được sổ {SO_URL_SAI_BAI} ({type(exc).__name__})"
    nhan = {"sai_bai": "KHÔNG phải bài này", "khong_kiem_duoc": "không kiểm được định danh",
            "thieu_cong_cu": "không kiểm được định danh trên máy này"}.get(ket_luan, ket_luan)
    return f"  ⚠ Unpaywall {pm}: {ten_ban} ở {url[:80]} {nhan} ({ly_do}) — không lưu{ghi}"


def _tai_vi_tri_upw(pm: str, url: str, gom, _rq, *, doi: str = "", tieu_de: str = "") -> tuple[bool, str]:
    """Tải MỘT vị trí OA đã qua cổng điều khoản và ghi kho nếu đúng là toàn văn CỦA BÀI NÀY (cổng định danh `kiem_dinh_danh_upw`
    với `doi` + `tieu_de` của Unpaywall, cho cả JATS, PDF lẫn HTML). Trả (đã lưu?, thông điệp)."""
    req = _rq.Request(url, headers={"User-Agent": "Mozilla/5.0 (EBM-OA-fetch)"})
    phan_hoi = _rq.urlopen(req, timeout=40)
    du_lieu = phan_hoi.read()
    url_cuoi = phan_hoi.geturl() or url
    # Link trỏ về PMC → lấy JATS CHUẨN qua đúng đường PMC (doc_sau/RAG
    # parse được), không giữ bản HTML trang web
    m_pmc = (re.search(r"pmc\.ncbi\.nlm\.nih\.gov/articles/PMC(\d+)", url_cuoi)
             or re.search(r"/articles/PMC(\d+)/", du_lieu[:4000].decode(
                 "utf-8", errors="replace")))
    bo_jats = ""
    if m_pmc and gom is not None:
        xml = gom.tai_toan_van(m_pmc.group(1))
        if xml:
            # PMCID có thể chỉ là một liên kết trong trang ⇒ cùng cổng định danh; không khớp thì xét chính trang tải về
            kl, ly = kiem_jats_dung_bai(xml, pmid=pm, doi=doi)
            if kl == "sai_bai" and "/articles/PMC" in url_cuoi:  # chính trang đang mở là bài khác ⇒ không xét tiếp bản HTML của nó
                return False, _tu_choi_dinh_danh(pm, url, doi, kl, ly, "JATS")
            if kl == "khong_khai":
                kl, ly = kiem_dinh_danh_upw(xml, loai="jats", doi=doi, tieu_de=tieu_de)
            if kl == "dung":
                _ghi_nguyen_tu(KHO / f"PMID-{pm}_PMC{m_pmc.group(1)}.xml", xml)
                return True, f"  ✓ Unpaywall→PMC JATS: {pm} (PMC{m_pmc.group(1)}; định danh: {ly})"
            bo_jats = f" [bỏ JATS PMC{m_pmc.group(1)}: {kl} — {ly}]"
    if du_lieu[:5] == b"%PDF-":
        kl, ly = kiem_dinh_danh_upw(du_lieu, loai="pdf", doi=doi, tieu_de=tieu_de)
        if kl != "dung":
            return False, _tu_choi_dinh_danh(pm, url, doi, kl, ly, "PDF") + bo_jats
        _ghi_nguyen_tu(KHO / f"PMID-{pm}_UPW.pdf", du_lieu)
        return True, f"  ✓ Unpaywall: {pm} → PDF ({len(du_lieu)//1024} KB; định danh: {ly})"
    # CỔNG NỘI DUNG THẬT (bẫy đo được 19/08: trang chặn-cookie 15 từ suýt
    # vào kho làm «toàn văn» — tuần sau máy đọc rác mà tưởng đã thẩm định)
    vb = _van_ban_tho(du_lieu)
    la_tv, vi_sao = la_toan_van_html(du_lieu.decode("utf-8", errors="replace"))  # NGUYÊN VĂN HTML: cổng đọc đề mục
    if not la_tv or "Cookies must be enabled" in vb:
        return False, f"  ⚠ Unpaywall {pm}: trang trả về KHÔNG phải toàn văn ({vi_sao}) — từ chối, không lưu" + bo_jats
    # Toàn văn THẬT nhưng có thể của bài KHÁC (02/11/2026) — cùng cổng định danh với PDF
    kl, ly = kiem_dinh_danh_upw(du_lieu, loai="html", doi=doi, tieu_de=tieu_de)
    if kl != "dung":
        return False, _tu_choi_dinh_danh(pm, url, doi, kl, ly, "HTML") + bo_jats
    _ghi_nguyen_tu(KHO / f"PMID-{pm}_UPW.html", du_lieu)
    return True, f"  ✓ Unpaywall: {pm} → HTML ({dem_tu(vb)} từ chữ thật; định danh: {ly})"


SO_UPW_DA_THU = "upw-da-thu.txt"
HAN_SO_UPW_NGAY = 30


def ghi_so_upw_da_thu(kho: Path, ket_qua: dict[str, str], hom_nay: date | None = None) -> None:
    """Sổ «Unpaywall ĐÃ HỎI» — dòng «PMID yyyy-mm-dd kết-luận» (bác sĩ 13/12/2026: «Kết hợp làn Chrome và Pubmed,làn Chrome chỉ
    thực hiện khi các kết nối khác không thể có được trích dẫn và toàn văn»). Cổng `phien_uy_quyen_chrome.ket_noi_may` đọc sổ này
    cùng `khong-oa.txt`: chỉ PMID mà PubMed/PMC VÀ Unpaywall đã hỏi trong 30 ngày mà không cho toàn văn mới vào làn Chrome. Chỉ ghi
    kết luận CHẮC (không DOI · Unpaywall không có DOI [API 404] · không vị trí được lưu · chỉ URL sai bài · tải về không qua
    cổng · HTTP 4xx dứt khoát · lỗi tạm lặp ≥ LOI_TAM_SO_NGAY ngày [`loi_tam_lap`, 14/12/2026] · ok) — lỗi mạng tạm MỘT lần không
    ghi (lượt sau hỏi lại). Mục quá hạn rơi khỏi sổ; ghi nguyên tử."""
    if not ket_qua:
        return
    hom_nay = hom_nay or date.today()
    han = (hom_nay - __import__("datetime").timedelta(days=HAN_SO_UPW_NGAY)).isoformat()
    tep = kho / SO_UPW_DA_THU
    so: dict[str, tuple[str, str]] = {}
    if tep.exists():
        for dong in tep.read_text(encoding="utf-8").splitlines():
            phan = dong.split()
            if len(phan) >= 2 and phan[1] >= han:
                so[phan[0]] = (phan[1], phan[2] if len(phan) > 2 else "")
    for pm, kl in ket_qua.items():
        so[pm] = (hom_nay.isoformat(), kl)
    _ghi_nguyen_tu(tep, ("\n".join(f"{pm} {ngay} {kl}".rstrip() for pm, (ngay, kl) in sorted(so.items())) + "\n").encode("utf-8"))


# LỖI TẠM LẶP Ở VỊ TRÍ OA (14/12/2026). Đo: 5 PMID (35347488 · 35604435 · 38148269 · 39179115 · 41930660) nằm mãi ở dòng ① «chưa
# hỏi kết nối máy» của `lan_chrome.py hang-cho` từ 13/12: API Unpaywall TRẢ LỜI (có vị trí OA — kho lưu trữ đại học), nhưng tải
# mọi vị trí đều URLError/5xx ở cả ba lượt gom 13/12 (×2) và 14/12. Lỗi tạm không ghi sổ «Unpaywall đã hỏi» ⇒ cổng `ket_noi_may`
# không bao giờ cho vào làn Chrome ⇒ bài không bao giờ có toàn văn, trái lời bác sĩ («…làn Chrome chỉ thực hiện khi các kết nối
# khác không thể có được trích dẫn và toàn văn»). Sửa: mỗi lượt mà MỌI vị trí OA chỉ hỏng vì lỗi tạm thì ghi một dòng «PMID ngày»
# vào sổ riêng; lỗi lặp ở ≥ LOI_TAM_SO_NGAY NGÀY KHÁC NHAU trong HAN_SO_UPW_NGAY ngày ⇒ kết luận `loi_tam_lap` (kết nối máy không
# lấy được). Một ngày nhiều lượt không đủ (sự cố mạng/VPN trong ngày). CHỈ đếm khâu TẢI vị trí — API Unpaywall lỗi (422/429/5xx)
# hay NCBI lỗi khi tra DOI thì Unpaywall CHƯA thật sự được hỏi ⇒ không đếm. Có kết luận chắc thì xoá dòng lỗi tạm của PMID đó.
SO_UPW_LOI_TAM = "upw-loi-tam.txt"
LOI_TAM_SO_NGAY = 2


def ghi_so_loi_tam(kho: Path, pmids_loi: list[str], da_ket_luan=(), hom_nay: date | None = None) -> dict[str, str]:
    """Ghi một dòng «PMID yyyy-mm-dd» cho mỗi PMID lượt này chỉ hỏng vì lỗi tạm ở MỌI vị trí OA; bỏ dòng quá HAN_SO_UPW_NGAY ngày và
    dòng của PMID vừa có kết luận chắc (`da_ket_luan`). Trả {PMID: "loi_tam_lap"} cho PMID đã lỗi ở ≥ LOI_TAM_SO_NGAY ngày khác
    nhau — người gọi gộp vào sổ «Unpaywall đã hỏi»; dòng của các PMID đó cũng xoá (đã thành kết luận). Ghi nguyên tử."""
    hom_nay = hom_nay or date.today()
    han = (hom_nay - __import__("datetime").timedelta(days=HAN_SO_UPW_NGAY)).isoformat()
    tep = kho / SO_UPW_LOI_TAM
    if not pmids_loi and not tep.exists():
        return {}
    bo = set(da_ket_luan)
    dong: list[tuple[str, str]] = []
    if tep.exists():
        for d in tep.read_text(encoding="utf-8").splitlines():
            phan = d.split()
            if len(phan) >= 2 and phan[1] >= han and phan[0] not in bo:
                dong.append((phan[0], phan[1]))
    dong += [(pm, hom_nay.isoformat()) for pm in pmids_loi if pm not in bo]
    ngay: dict[str, set[str]] = {}
    for pm, ng in dong:
        ngay.setdefault(pm, set()).add(ng)
    ket = {pm: "loi_tam_lap" for pm, ds in ngay.items() if pm in set(pmids_loi) and len(ds) >= LOI_TAM_SO_NGAY}
    con = [(pm, ng) for pm, ng in dong if pm not in ket]
    _ghi_nguyen_tu(tep, ("\n".join(f"{pm} {ng}" for pm, ng in con) + "\n" if con else "").encode("utf-8"))
    return ket


HTTP_TAM = frozenset({408, 425, 429})   # 4xx mang nghĩa «thử lại sau» — KHÔNG phải kết luận


def tu_choi_http_dut_khoat(exc: BaseException) -> int:
    """Mã HTTP 4xx máy chủ trả DỨT KHOÁT cho máy (403 chặn bot, 404/410 mất trang, 401 cần đăng nhập…); 0 khi là lỗi TẠM (5xx,
    408/425/429, URLError, hết giờ). Đo 13/12/2026: 54/58 PMID hàng chờ chỉ vướng 4xx (sciencedirect 403, hdl.handle.net…) — xếp
    chung với lỗi mạng tạm thì sổ «Unpaywall đã hỏi» không bao giờ ghi, cổng làn Chrome giữ bài ngoài làn mãi."""
    import urllib.error as _ue
    ma = exc.code if isinstance(exc, _ue.HTTPError) else None
    return ma if isinstance(ma, int) and 400 <= ma < 500 and ma not in HTTP_TAM else 0


def upw_khong_co_doi(exc: BaseException) -> bool:
    """API Unpaywall trả 404 cho `/v2/<doi>` = Unpaywall KHÔNG có DOI này ⇒ không biết vị trí OA nào — kết luận CHẮC về bài.
    Đo 13/12/2026: 8/13 PMID dòng ① (CJCMM, Chin Med J, Eur Rev Med Pharmacol Sci, Praxis, Arerugi — DOI CNKI/10.3760/10.26355…)
    nhận 404 ở cả hai lượt 19:15 và 19:40 ⇒ xếp chung «lỗi tạm» thì sổ «Unpaywall đã hỏi» không bao giờ ghi, cổng làn Chrome giữ
    bài ngoài làn mãi. Mã 4xx KHÁC ở API (422 email/định dạng yêu cầu, 429) nói về YÊU CẦU của máy, không về bài ⇒ vẫn là lỗi tạm."""
    import urllib.error as _ue
    return isinstance(exc, _ue.HTTPError) and exc.code == 404


def tang_unpaywall(pmids: list[str], gom=None) -> tuple[int, list[str]]:
    """TẦNG 2 OA — Unpaywall (bác sĩ duyệt gói ② 19/08): bài không có bản PMC vẫn
    thường có bản OA HỢP PHÁP ở repository (bản tác giả tự lưu, Gold OA ngoài PMC).
    Chỉ tải vị trí OA do Unpaywall xác nhận — KHÔNG cào nguồn trả phí. Thử best_oa_location
    trước rồi các vị trí khác ĐÃ QUA cổng điều khoản (18/10/2026), dừng ở vị trí đầu tiên lưu được. Mọi bản qua cổng ĐỊNH DANH
    (`kiem_dinh_danh_upw`, 02/11/2026) trước khi ghi; URL từng trả bản sai bài nằm trong sổ `SO_URL_SAI_BAI` thì không tải lại.
    Lưu PMID-<n>_UPW.pdf|.html (doc_sau không parse được PDF — phiên Claude đọc
    trực tiếp bằng skill pdf khi thẩm định). Trả (số tải được, danh sách còn thiếu)."""
    import json as _json
    import urllib.error as _ue
    import urllib.request as _rq
    email = _email_lich_su()
    if not email:
        print("  ⚠ Unpaywall cần email định danh (NCBI_EMAIL trong ~/.ebm-secrets) — bỏ tầng 2.")
        return 0, pmids
    moi_tai, con_thieu = 0, []
    BO_QUA_UNPAYWALL.clear()
    SAI_BAI_UNPAYWALL.clear()
    so_sai_bai = doc_so_url_sai_bai(KHO)
    trang_thai: dict = {}
    da_hoi: dict[str, str] = {}   # PMID → kết luận CHẮC của Unpaywall (sổ upw-da-thu.txt)
    loi_tam: list[str] = []        # PMID mà API Unpaywall trả vị trí OA nhưng MỌI vị trí chỉ hỏng vì lỗi tạm (14/12/2026)
    for pm in pmids:
        try:  # DOI qua NCBI esummary, NCBI chặn/lỗi ⇒ Europe PMC
            doi = doi_cua_pmid(pm, email, trang_thai)
            if not doi:
                da_hoi[pm] = "khong_doi"
                con_thieu.append(pm)
                continue
            try:
                uj = _json.loads(_rq.urlopen(
                    f"https://api.unpaywall.org/v2/{doi}?email={email}", timeout=25).read())
            except _ue.HTTPError as exc:
                if not upw_khong_co_doi(exc):
                    raise   # 422 (email/định dạng yêu cầu), 429, 5xx… là lỗi TẠM của lượt — không phải kết luận về bài
                da_hoi[pm] = "khong_co_trong_upw"
                print(f"  ⛔ Unpaywall {pm}: DOI {doi} không có trong Unpaywall (HTTP 404) — kết luận, không hỏi lại trong 30 ngày")
                con_thieu.append(pm)
                continue
            # CỔNG ĐIỀU KHOẢN — xét TRƯỚC khi mở nội dung (04/10/2026), cho TỪNG vị trí OA (18/10/2026)
            ds_url, ly_do = vi_tri_oa_duoc_luu(uj, doi, phan_giai_doi=_phan_giai_doi_mac_dinh)
            if not ds_url:
                if ly_do:
                    BO_QUA_UNPAYWALL.append((pm, doi, ly_do))
                    print(f"  ⛔ Unpaywall {pm}: KHÔNG lưu — {ly_do}")
                da_hoi[pm] = "dieu_khoan" if ly_do else "khong_vi_tri_oa"
                con_thieu.append(pm)
                continue
            # SỔ URL SAI BÀI (02/11/2026): URL đã trả bản sai bài/không kiểm được định danh còn hạn ⇒ không tải lại
            for url in [u for u in ds_url if url_sai_bai_con_han(so_sai_bai, pm, u)]:
                muc = url_sai_bai_con_han(so_sai_bai, pm, url)
                SAI_BAI_UNPAYWALL.append((pm, doi, url, f"đã ghi sổ {muc.get('ngay')}: {muc.get('loai')} — {muc.get('ly_do')}"))
                print(f"  ⏭ Unpaywall {pm}: bỏ {url[:80]} — sổ {SO_URL_SAI_BAI} ghi {muc.get('loai')} ngày {muc.get('ngay')}")
                ds_url.remove(url)
            if not ds_url:
                da_hoi[pm] = "sai_bai"
                con_thieu.append(pm)
                continue
            tieu_de = str(uj.get("title") or "")
            luu, bao, co_loi, co_4xx = False, [], False, False
            for url in ds_url:
                try:
                    luu, tin = _tai_vi_tri_upw(pm, url, gom, _rq, doi=doi, tieu_de=tieu_de)
                except Exception as exc:  # noqa: BLE001 — vị trí này hỏng thì thử vị trí kế
                    ma_http = tu_choi_http_dut_khoat(exc)
                    if ma_http:   # 403/404/410… máy chủ trả DỨT KHOÁT cho máy ⇒ kết luận chắc, không phải lỗi mạng tạm
                        co_4xx = True
                        luu, tin = False, f"  ⚠ Unpaywall {pm}: HTTP {ma_http} ở {url[:80]} — máy chủ từ chối máy, thử vị trí kế"
                    else:
                        co_loi = True
                        luu, tin = False, f"  ⚠ Unpaywall {pm}: {type(exc).__name__} ở {url[:80]} — thử vị trí kế"
                bao.append(tin)
                if luu:
                    break
            print("\n".join(bao[-1:] if luu else bao))
            if luu:
                da_hoi[pm] = "ok"
                moi_tai += 1
                time.sleep(0.4)
            else:
                if not co_loi:   # mọi vị trí đã thử: từ chối dứt khoát (4xx) hoặc không qua cổng ⇒ kết luận chắc; lỗi tạm ⇒ hỏi lại
                    da_hoi[pm] = "http_4xx" if co_4xx else "khong_qua_cong"
                else:            # lỗi tạm ⇒ đếm vào sổ lỗi tạm; lặp ≥ LOI_TAM_SO_NGAY ngày ⇒ kết luận `loi_tam_lap`
                    loi_tam.append(pm)
                con_thieu.append(pm)
        except Exception as exc:  # noqa: BLE001 — lỗi MỘT bài không giết cả lượt
            print(f"  ⚠ Unpaywall {pm}: {type(exc).__name__} — chưa lấy được, lần sau thử lại")
            con_thieu.append(pm)
    try:
        lap = ghi_so_loi_tam(KHO, loi_tam, da_ket_luan=da_hoi)
        for pm in lap:
            print(f"  ⛔ Unpaywall {pm}: vị trí OA hỏng vì lỗi tạm ở ≥ {LOI_TAM_SO_NGAY} ngày khác nhau — kết luận «loi_tam_lap» "
                  "(kết nối máy không lấy được ⇒ bài được vào làn Chrome)")
        da_hoi.update(lap)
    except OSError as exc:   # sổ lỗi tạm hỏng: bài vẫn là «chưa hỏi» như trước — không bao giờ tự thành kết luận
        print(f"  ⚠ không ghi được sổ {SO_UPW_LOI_TAM} ({type(exc).__name__}) — lỗi tạm lượt này không được đếm")
    try:
        ghi_so_upw_da_thu(KHO, da_hoi)
    except OSError as exc:   # sổ phụ hỏng không làm hỏng lượt gom — nhưng phải hiện ra
        print(f"  ⚠ không ghi được sổ {SO_UPW_DA_THU} ({type(exc).__name__}) — làn Chrome sẽ coi các bài này là CHƯA hỏi Unpaywall")
    return moi_tai, con_thieu


def pmid_co_pdf(kho: Path) -> set[str]:
    """PMID có ít nhất một tệp PDF trong kho (`PMID-<n>_<NGUỒN>.pdf`)."""
    ra: set[str] = set()
    if kho.is_dir():
        for q in kho.glob("PMID-*_*.pdf"):
            m = re.fullmatch(r"PMID-(\d{1,9})_[A-Za-z]+\.pdf", q.name, flags=re.I)
            if m:
                ra.add(m.group(1))
    return ra


def gan_vao_endnote(pmids: list[str], kho: Path, nap=None) -> None:
    """PDF mới của lượt gom ⇒ gắn ngay vào bản ghi cùng PMID trong EndNote (11/10/2026; `nap_endnote_chu_de.py --gan-kho`).

    Chỉ khi thư viện ĐANG mở (không tự bật EndNote); chưa cấu hình/không phải Mac ⇒ một dòng ⚪; mọi lỗi chỉ thành một dòng ⚪
    — lượt gom đã ghi kho không bao giờ hỏng vì bước phụ này."""
    if not pmids:
        return
    try:
        if nap is None:
            sp = importlib.util.spec_from_file_location("_nap_endnote_gom", Path(__file__).resolve().parent
                                                        / "nap_endnote_chu_de.py")
            nap = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(nap)
        nap.main(["--gan-kho", "--pmid", *pmids, "--kho-toan-van", str(kho), "--ap-dung",
                  "--chi-khi-dang-mo", "--im-khi-chua-cau-hinh"])
    except Exception as e:  # noqa: BLE001
        print(f"  ⚪ EndNote: chưa gắn được — {type(e).__name__}")


def _nap_gom():
    import importlib.util as _ilu_mea
    _sp_mea = _ilu_mea.spec_from_file_location("_bst_gtvd", Path(__file__).resolve().parent / "ban_sao_tran.py")
    _bst_mea = _ilu_mea.module_from_spec(_sp_mea)
    _sp_mea.loader.exec_module(_bst_mea)
    duong = (_bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")) / "tools" / "gom_toan_van_oa.py"
    sp = importlib.util.spec_from_file_location("gom_tv_nc", duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules["gom_tv_nc"] = m
    sp.loader.exec_module(m)
    return m


def pmids_tu_dashboard(f: Path) -> set[str]:
    t = f.read_text(encoding="utf-8", errors="replace")
    return set(re.findall(r"pmid['\"]?\s*[:=]\s*['\"](\d{6,9})['\"]", t, re.I))


def main() -> int:
    ap = argparse.ArgumentParser(description="Gom toàn văn PMC-OA dùng chung cho dashboard")
    ap.add_argument("--file", nargs="*", help="dashboard cụ thể (mặc định: tất cả)")
    ap.add_argument("--queue", nargs="*",
                    help="file queue/tuan-*.md — gom PMID trong thẻ gói tuần "
                         "(mở rộng 18/08: dây chuyền tuần từng thẩm định 100%% từ tóm tắt)")
    ap.add_argument("--pmid", nargs="*", help="PMID chỉ định thêm")
    ap.add_argument("--unpaywall", action="store_true",
                    help="tầng 2 OA: bài không-PMC thử Unpaywall (bản OA hợp pháp ngoài PMC)")
    ap.add_argument("--gioi-han", type=int, default=0,
                    help="chỉ xử lý N PMID chưa có mỗi lần chạy (0 = không giới hạn)")
    ap.add_argument("--khong-endnote", action="store_true",
                    help="chỉ gom vào kho, KHÔNG gắn PDF mới vào EndNote (lượt lịch, hoặc phiên được dặn không ghi EndNote)")
    a = ap.parse_args()
    chi_dinh = bool(a.queue or a.pmid)
    files = ([Path(p) for m in a.file for p in glob.glob(m)] if a.file
             else [] if chi_dinh else sorted(DASH.glob("WebDashboard_*.html")))
    files = [f for f in files if f.exists()]
    if not files and not chi_dinh:
        print("✗ Không thấy dashboard nào.")
        return 2
    pmids: set[str] = set()
    for f in files:
        pmids |= pmids_tu_dashboard(f)
    for m in (a.queue or []):
        for q in glob.glob(m):
            qt = Path(q).read_text(encoding="utf-8", errors="replace")
            pmids |= set(re.findall(r"PMID[ :]?(\d{6,9})", qt))
    pmids |= {pm for pm in (a.pmid or []) if re.fullmatch(r"\d{6,9}", pm)}
    # KHÔNG tự tạo kho (TT-05/W9, 15/10/2026): trước đó `KHO.mkdir(parents=True)` dựng `EBM-Dashboards/toan_van_oa` ngay trong cây
    # git của bản sao trần/worktree ⇒ cờ «bản sao trần» đảo, các chốt ⚪ thành FAIL, và lượt sau ghi vào kho ma không ai đọc.
    if not KHO.is_dir():
        print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {KHO} (EBM-Dashboards/ vắng ở cây này) — KHÔNG tự tạo kho, KHÔNG gom. "
              "Máy thật lần đầu: tạo thư mục kho bằng tay rồi chạy lại.")
        return 2
    da_co = {re.search(r"PMID-(\d+)_", p.name).group(1) for p in KHO.glob("PMID-*.xml")}
    # Sổ «không lấy được» CÓ HẠN DÙNG 30 ngày (vá 15/08 chiều — bản đầu là danh
    # sách trần, tức SỔ ĐEN VĨNH VIỄN: một bài vào PMC-OA muộn (embargo hết,
    # tác giả nộp bản OA…) sẽ không bao giờ được thử lại. Tập OA là tập LỚN DẦN
    # theo thời gian — sổ nhớ phải già đi cùng nó. Dòng: «PMID yyyy-mm-dd»;
    # dòng cũ chỉ có PMID (không ngày) = hết hạn ngay, thử lại lượt này.
    ghi_chu = KHO / "khong-oa.txt"
    khong_pmc_cu: dict[str, str] = {}
    if ghi_chu.exists():
        for dong in ghi_chu.read_text(encoding="utf-8").split("\n"):
            phan = dong.split()
            if phan:
                khong_pmc_cu[phan[0]] = phan[1] if len(phan) > 1 else ""
    han = (date.today() - __import__("datetime").timedelta(days=30)).isoformat()
    con_han = {pm for pm, ngay in khong_pmc_cu.items() if ngay and ngay > han}
    can = sorted(pmids - da_co - con_han)
    if a.gioi_han:
        can = can[: a.gioi_han]
    print(f"Kho chung: {len(da_co)} toàn văn sẵn có · {len(pmids)} PMID trong "
          f"{len(files)} dashboard · cần tra lần này: {len(can)}")
    if not can and not a.unpaywall:
        print("✓ Không có gì mới để gom.")
        return 0
    # (họ lỗi return-sớm 12/08: khi --unpaywall bật, KHÔNG thoát ở đây — tầng 2
    # nằm sau và xét tập thiếu độc lập với sổ back-off của tầng PMC)
    try:
        gom = _nap_gom()
    except Exception as exc:  # noqa: BLE001 — vắng engine ⇒ một dòng ⚪, không traceback (W9, 15/10/2026)
        print(f"⚪ KHÔNG ĐO ĐƯỢC — thiếu engine medical-ebm-automation/tools/gom_toan_van_oa.py ({type(exc).__name__}) — "
              "bỏ gom, KHÔNG kết luận độ phủ.")
        return 2
    # NCBI hỏng/chặn ⇒ Europe PMC (11/10/2026). Trước đây elink hỏng là `return 2` NGAY — bỏ luôn tầng Unpaywall.
    ha_tang_loi, qua_epmc = False, False
    anh_xa: dict[str, tuple[str, bool | None]] = {}
    if can:
        try:
            anh_xa = {pm: (pmc, None) for pm, pmc in gom.lien_ket_pmc(can).items()}
        except Exception as exc:  # noqa: BLE001
            print(f"  ⚠ NCBI elink không trả lời ({type(exc).__name__}) — đổi PMID→PMCID qua Europe PMC")
            qua_epmc = True
            try:
                anh_xa = lien_ket_pmc_epmc(can)
            except Exception as exc2:  # noqa: BLE001
                print(f"🔴 HẠ TẦNG: cả NCBI elink lẫn Europe PMC không trả lời ({type(exc2).__name__}) — tầng PMC chưa "
                      "gom, KHÔNG kết luận độ phủ (tầng Unpaywall vẫn chạy).")
                ha_tang_loi = True
    moi, khong_oa, khong_pmc, rut_bai_pmc, sai_bai_pmc = 0, [], [], [], []
    so_sai, tt_doi = doc_so_url_sai_bai(KHO), {}
    loi_mang = 0
    trang = {"ncbi_chan": qua_epmc}
    for pm in ([] if ha_tang_loi else can):
        pmcid, la_oa = anh_xa.get(pm, (None, None))
        if not pmcid:
            if not qua_epmc:   # Europe PMC thiếu bản ghi ≠ «không có bản PMC» — không ghi sổ 30 ngày
                khong_pmc.append(pm)
            continue
        if url_sai_bai_con_han(so_sai, pm, f"PMC{pmcid}"):  # lượt trước đã thấy PMCID này là bài khác — không tải lại
            sai_bai_pmc.append(f"{pm} (PMC{pmcid}, theo sổ)")
            continue
        # Lỗi MỘT bài không được giết CẢ lượt (đo thật 15/08: IncompleteRead ở file
        # 17/600 làm mất trọn lượt chạy dài). Bài lỗi mạng KHÔNG vào danh sách
        # «không-OA» — đó là CHƯA TẢI ĐƯỢC, lần chạy sau thử lại (idempotent).
        xml, ket_luan = tai_jats(gom, pmcid, la_oa, trang)
        if ket_luan == "ok":
            # PMC nối PMID với PMCID của ĐỀ CƯƠNG/bản cũ/tiền ấn phẩm trùng tiêu đề (22/12/2026) ⇒ xét định danh tệp tự khai
            kl, ly = kiem_jats_dung_bai(xml, pmid=pm, tra_doi=lambda p=pm: doi_cua_pmid(p, _email_lich_su(), tt_doi))
            if kl in ("sai_bai", "khong_kiem_duoc"):
                sai_bai_pmc.append(f"{pm} (PMC{pmcid}: {ly})")
                if kl == "sai_bai":
                    try:
                        ghi_url_sai_bai(KHO, pm, f"PMC{pmcid}", doi="", loai=kl, ly_do=f"JATS: {ly}")
                    except OSError as exc:
                        print(f"  ⚪ chưa ghi được sổ {SO_URL_SAI_BAI} ({type(exc).__name__})")
                continue
            _ghi_nguyen_tu(KHO / f"PMID-{pm}_PMC{pmcid}.xml", xml)
            moi += 1
            time.sleep(0.34)
        elif ket_luan == "khong_oa":
            khong_oa.append(pm)
        elif ket_luan == "loi":
            loi_mang += 1
        elif ket_luan == "rut_bai_pmc":
            rut_bai_pmc.append(pm)
    if loi_mang:
        print(f"  ⚠ {loi_mang} bài lỗi mạng lượt này — CHƯA tải được (không phải "
              "không-OA); chạy lại tool sẽ thử tiếp.")
    if rut_bai_pmc:
        print(f"  ⛔ PMC Cloud ghi ĐÃ RÚT {len(rut_bai_pmc)} bài ({', '.join(rut_bai_pmc)}) — không lưu; tra lại bằng "
              "chuỗi rút bài 3 tầng trước khi dùng.")
    if sai_bai_pmc:
        print(f"  ⚠ {len(sai_bai_pmc)} bản PMC KHÔNG phải bài cần lấy — không lưu: " + "; ".join(sai_bai_pmc))
    # ghi sổ «không lấy được» KÈM NGÀY — mục vừa tra nhận ngày hôm nay; mục còn
    # hạn giữ nguyên ngày cũ; mục hết hạn mà lượt này không tra tới thì rơi khỏi sổ
    if a.unpaywall:
        # Tầng 2 xét TRỰC TIẾP tập còn thiếu trong kho — KHÔNG để sổ 30-ngày của
        # tầng PMC chặn (sổ đó ghi «không có bản PMC»; Unpaywall là nguồn KHÁC
        # chưa từng thử — back-off của nguồn này không được gác cửa nguồn kia).
        # Bỏ qua CHỈ PMID mà kho đã có TỆP toàn văn thật theo nguồn sự thật `bao_phu_cuc_bo` (W3, 15/10/2026): trước đó mọi tệp
        # `PMID-<n>_*.*` — kể cả `_MCP.md`, tệp tạm, trang giới thiệu kho `_UPW.html` — loại PMID khỏi tầng Unpaywall VĨNH VIỄN.
        nguon = _nap_nguon_su_that()
        if nguon is not None:
            da_bat_ky = {pm for pm, t in nguon.bao_phu_cuc_bo(sorted(pmids), KHO).items()
                         if t in nguon.TRANG_THAI_CO_TEP_TOAN_VAN}
        else:  # không nạp được nguồn sự thật ⇒ giữ quy tắc thận trọng cũ (không thử lại PMID đã có bất kỳ tệp nào)
            da_bat_ky = {re.search(r"PMID-(\d+)_", q.name).group(1) for q in KHO.glob("PMID-*_*.*")}
        thu = sorted(pmids - da_bat_ky)
        if thu:
            print(f"  Tầng 2 Unpaywall: thử {len(thu)} bài không có bản PMC…")
            pdf_truoc = pmid_co_pdf(KHO)
            upw_moi, _ = tang_unpaywall(thu, gom=gom)
            moi += upw_moi
            pdf_moi = sorted(pmid_co_pdf(KHO) - pdf_truoc)
            if pdf_moi and a.khong_endnote:
                print(f"  ⚪ EndNote: KHÔNG gắn {len(pdf_moi)} PDF mới (--khong-endnote) — PMID {', '.join(pdf_moi)}")
            elif pdf_moi and not os.environ.get("PYTEST_CURRENT_TEST"):  # dưới pytest không chạm EndNote thật
                gan_vao_endnote(pdf_moi, KHO)
    hom_nay = date.today().isoformat()
    so_moi = {pm: ngay for pm, ngay in khong_pmc_cu.items() if pm in con_han}
    for pm in list(khong_pmc) + list(khong_oa):
        so_moi[pm] = hom_nay
    ghi_chu.write_text("\n".join(f"{pm} {ngay}" for pm, ngay in sorted(so_moi.items()))
                       + "\n", encoding="utf-8")
    loai = dem_toan_van(KHO)
    # Số TỔNG đi qua nguồn sự thật `bao_phu_cuc_bo` (W8, 15/10/2026) — trước đó là hợp mọi tên tệp `PMID-*` (trang giới thiệu kho
    # lưu trữ, `_MCP.md`, tệp tạm đều thành «có toàn văn»; «bác sĩ đã đọc» lại không được đếm) ⇒ sổ báo phủ cao hơn thật.
    # Đếm theo loại tệp giữ làm THÔNG TIN PHỤ. Không nạp được nguồn sự thật ⇒ «KHÔNG ĐO ĐƯỢC», không lùi về đếm tên tệp.
    nguon = _nap_nguon_su_that()
    da_co_sau = nguon.pmid_da_phu(KHO, pmids) if nguon is not None else None
    tong_co = len(da_co_sau) if da_co_sau is not None else "KHÔNG ĐO ĐƯỢC"
    phu_quet = len(pmids & da_co_sau) if da_co_sau is not None else "?"
    chi_tiet = " · ".join(f"{k} {len(v)}" for k, v in sorted(loai.items()))
    bo_qua = "".join(f"  - {pm} (doi:{d}) — {ly}\n" for pm, d, ly in BO_QUA_UNPAYWALL)
    sai_bai = "".join(f"  - {pm} (doi:{d}) {u[:100]} — {ly}\n" for pm, d, u, ly in SAI_BAI_UNPAYWALL)
    (KHO / "DO-PHU-OA.md").write_text(
        f"# ĐỘ PHỦ TOÀN VĂN — kho dùng chung dashboard — {date.today().isoformat()}\n\n"
        f"- Kho có toàn văn (hoặc đã đọc toàn văn qua làn trình duyệt / bác sĩ đã đọc trực tiếp) cho **{tong_co}** PMID; "
        f"tập vừa quét phủ **{phu_quet}/{len(pmids)}** — theo nguồn sự thật `doc_toan_van_co_nguoi.bao_phu_cuc_bo`\n"
        f"- Theo loại TÊN tệp (thông tin phụ, KHÔNG phải độ phủ — một PMID có thể nhiều loại): {chi_tiet or '—'}\n"
        f"- Lượt này: +{moi} tải mới · {len(khong_oa)} có PMC nhưng không-OA · "
        f"{len(khong_pmc)} không có bản PMC\n"
        + (f"- PMC Cloud ghi ĐÃ RÚT — không lưu, tra chuỗi rút bài: {', '.join(rut_bai_pmc)}\n" if rut_bai_pmc else "")
        + (f"- Tầng 2 Unpaywall — KHÔNG lưu vì điều khoản NXB ({len(BO_QUA_UNPAYWALL)}):\n{bo_qua}" if BO_QUA_UNPAYWALL else "")
        + (f"- Tầng 2 Unpaywall — KHÔNG lưu vì định danh không khớp/không kiểm được ({len(SAI_BAI_UNPAYWALL)}; sổ "
           f"{SO_URL_SAI_BAI}):\n{sai_bai}" if SAI_BAI_UNPAYWALL else "")
        + "\n> Phần không-OA cần quyền truy cập của bác sĩ — độ phủ thấp là SỰ THẬT về OA,\n"
        "> không phải lỗi. Cần bác sĩ kiểm chứng.\n", encoding="utf-8")
    print(f"  +{moi} toàn văn mới · không-OA {len(khong_oa)} · không-PMC {len(khong_pmc)} "
          f"→ kho {tong_co}/{len(pmids)} PMID")
    return 2 if ha_tang_loi else 0   # tầng PMC chưa gom được ⇒ người gọi KHÔNG được kết luận độ phủ


if __name__ == "__main__":
    raise SystemExit(main())
