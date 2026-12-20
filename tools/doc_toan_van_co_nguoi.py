#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐỌC TOÀN VĂN BÀI KHÔNG MỞ QUA TRÌNH DUYỆT CÓ BÁC SĨ — phiếu + quy trình + nạp hồ sơ trích xuất (02/10/2026, bác sĩ yêu cầu).

VÌ SAO CÓ. Dây chuyền toàn văn hiện có (`gom_toan_van_dashboard.py` → `doc_sau_toan_van.py`) chỉ lấy được bản OA hợp pháp: gói tuần
W40 có 5/7 thẻ «CHỈ TÓM TẮT» ⇒ tối đa «Cân nhắc» (appraisalCompleteness=partial). Đo 02/10/2026 bằng yêu cầu TRUNG THỰC (không giả
trình duyệt): diabetesjournals.org (ADA), academic.oup.com (ESC/EHJ), nejm.org, thelancet.com, jamanetwork.com, ahajournals.org,
onlinelibrary.wiley.com, bmj.com trả 403 «Just a moment…» (Cloudflare); sciencedirect.com 403; link.springer.com, kdigo.org 406;
www.fda.gov 401 — máy KHÔNG đọc được, kể cả bài miễn phí. Đường đúng là làn CÓ NGƯỜI: Claude mở trang trong khung trình duyệt của
app, BÁC SĨ tự vượt kiểm tra chống bot / tự đăng nhập (Claude KHÔNG bấm, KHÔNG giải CAPTCHA, KHÔNG gõ mật khẩu), Claude đọc toàn
văn rồi ghi một HỒ SƠ TRÍCH XUẤT CÓ CẤU TRÚC — không chép nguyên văn (bản quyền nhà xuất bản).

    python3 tools/doc_toan_van_co_nguoi.py --queue queue/tuan-2026-W40.md   # phiếu: thẻ nào chưa có toàn văn, mở ở đâu (có mạng)
    python3 tools/doc_toan_van_co_nguoi.py --pmid 42377292 --ngoai-tuyen     # chỉ soi kho cục bộ, không gọi mạng
    python3 tools/doc_toan_van_co_nguoi.py --huong-dan                       # quy trình từng bước cho phiên Claude + bác sĩ
    python3 tools/doc_toan_van_co_nguoi.py --mau                             # khuôn JSON hồ sơ trích xuất
    python3 tools/doc_toan_van_co_nguoi.py --nap ho-so.json [--ghi]          # kiểm (mặc định chạy thử) rồi ghi vào kho
    python3 tools/doc_toan_van_co_nguoi.py --khong-truy-cap 42377292 --ly-do "tạp chí đòi mua bài"   # bác sĩ không có quyền đọc
    python3 tools/doc_toan_van_co_nguoi.py --bac-si-da-doc 42377292 --ghi-chu "<kết luận của bác sĩ>" [--ghi]   # NXB cấm AI: bác sĩ đã tự đọc
    python3 tools/doc_toan_van_co_nguoi.py --ghi-uy-quyen Elsevier --can-cu "<nguyên văn lời bác sĩ>" [--ghi]   # bác sĩ uỷ quyền máy đọc

Ghi vào (ngoài git, cùng kho dây chuyền OA): `EBM-Dashboards/toan_van_oa/trinh_duyet/PMID-<n>.json` + bản đọc
`EBM-Dashboards/toan_van_oa/doc_sau/PMID-<n>.md` (gói tuần bước 4b đọc đúng thư mục này). Mã thoát: phiếu 0 hết việc · 1 còn bài
chờ · 2 KHÔNG ĐO ĐƯỢC; nạp 0 đạt (đã ghi / chạy thử) · 2 không xác minh được (engine vắng) · 3 từ chối. Mọi hồ sơ là CANDIDATE —
toàn văn KHÔNG tự nâng đề xuất; nâng/hạ là thẩm quyền bác sĩ. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import atexit
import hashlib
import importlib.util
import json
import os
import posixpath
import re
import sys
import threading
import time
import unicodedata
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parent.parent


def _goc_du_lieu(ten: str) -> Path:
    """Gốc dữ liệu ngoài git qua `ban_sao_tran.duong_goc` — vị trí LỒNG rồi ANH EM (TT-07, 15/10/2026: mọi công cụ của kho toàn
    văn định vị CÙNG một cách; trước đó công cụ này cố định `REPO/EBM-Dashboards` trong khi bộ nạp EndNote dùng `duong_goc`).
    Không thấy ở đâu ⇒ vị trí lồng (người gọi tự rào `is_dir()` — KHÔNG tự tạo kho)."""
    try:
        sp = importlib.util.spec_from_file_location("_bst_dtv", Path(__file__).resolve().parent / "ban_sao_tran.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m.duong_goc(ten, REPO) or (REPO / ten)
    except Exception:  # noqa: BLE001 — thiếu bộ định vị ⇒ vị trí lồng như trước
        return REPO / ten


DASH = _goc_du_lieu("EBM-Dashboards")
KHO = DASH / "toan_van_oa"
PHIEU_DIR = REPO / "state" / "doc-toan-van"
HAN_KHONG_TRUY_CAP_NGAY = 90      # bác sĩ báo «không có quyền đọc» ⇒ không nhắc lại trong 90 ngày
HAN_DOC_LUC_NGAY = 14             # hồ sơ phải nạp trong 14 ngày kể từ lúc đọc trang
TOI_THIEU_KY_TU = 3000            # văn bản trang ngắn hơn ⇒ gần như chắc chỉ là trang đích/tóm tắt, chưa phải toàn văn
TRAN_CHUOI = 800                  # trường văn bản dài hơn ⇒ nghi chép nguyên văn
TRAN_TOM_TAT_KC = 400
TRAN_TU_TRICH = 15                # trích nguyên văn ngắn: ≤ 15 từ/lần
TRAN_SO_TRICH = 6
# Ghi chú «bác sĩ đã đọc trực tiếp» (03/10/2026): KẾT LUẬN bằng lời bác sĩ, không phải nội dung bài ⇒ ngắn có chủ ý (không có hàm
# kiểm trích nguyên văn dùng chung — trần 300 ký tự là rào chép bài). KHÔNG hết hạn: kết luận đã ghi không cũ đi như «không có quyền».
GHI_CHU_BAC_SI_MIN, GHI_CHU_BAC_SI_MAX = 5, 300
# Trạng thái kho cục bộ được tính ĐÃ PHỦ (không còn «chỉ tóm tắt» cần làm). `bac_si_da_doc_truc_tiep`: máy KHÔNG có toàn văn —
# bác sĩ tự đọc (NXB cấm AI/TDM) và ghi kết luận. Khác `cach` «bac_si_doc_truc_tiep» của phiếu = bài CHỜ bác sĩ đọc.
# «tdm_nxb» (03/10/2026): PDF tải qua kênh TDM chính thức của NXB bằng token của bác sĩ (Wiley TDM — SRC-042), lưu NGOÀI git
# dạng `PMID-<n>_WTDM.pdf`; KHÔNG gọi là OA (bài có bản quyền, chỉ dùng theo giấy phép TDM).
# «phien_chrome» (04/10/2026): HTML thân bài/PDF của NXB lưu trong PHIÊN UỶ QUYỀN của bác sĩ (`tools/phien_uy_quyen_chrome.py`),
# dạng `PMID-<n>_CHR.html|pdf` ngoài git; KHÔNG gọi là OA (tài khoản cá nhân của bác sĩ, điều khoản NXB không đổi).
TRANG_THAI_MAY_CO_TOAN_VAN = ("oa_xml", "oa_khac", "tdm_nxb", "phien_chrome", "da_doc_trinh_duyet")
TRANG_THAI_DA_PHU = TRANG_THAI_MAY_CO_TOAN_VAN + ("bac_si_da_doc_truc_tiep",)
# Trạng thái mà kho có TỆP toàn văn thật (không tính hồ sơ trích xuất/«bác sĩ đã đọc») — tầng Unpaywall của gom chỉ bỏ qua các
# PMID này (W3, 15/10/2026: trước đó bỏ qua MỌI PMID có tệp `PMID-<n>_*.*`, kể cả `_MCP.md`/trang giới thiệu ⇒ không thử lại mãi).
TRANG_THAI_CO_TEP_TOAN_VAN = ("oa_xml", "oa_khac", "tdm_nxb", "phien_chrome")
# TÊN TỆP HỢP LỆ trong kho (TT-01, 15/10/2026): chỉ tên khớp NGUYÊN mẫu mà các bộ ghi sinh ra — `_PMC<n>.xml` (gom tầng PMC,
# Unpaywall→PMC) · `_UPW.pdf|html` (Unpaywall có giấy phép mở) · `_WTDM.pdf` (kênh TDM Wiley) · `_CHR.pdf|html` (phiên uỷ quyền
# Chrome). Tệp tạm `.tam-<pid>` của lượt ghi hỏng, bản `.cu`, `PMID-<n>_MCP.md`… KHÔNG phải toàn văn (trước đó glob `_CHR.*`
# khớp cả `PMID-<n>_CHR.pdf.tam-<pid>` ⇒ cổng BH161 tính «đã đọc» một tệp mà công cụ báo ghi hỏng). Trùng byte mẫu
# `_TEN_TEP_TOAN_VAN` của verify_dashboard.py (có test chốt).
TEN_TEP_TOAN_VAN = re.compile(r"PMID-(\d{1,9})_(PMC\d+\.xml|UPW\.(?:pdf|html)|WTDM\.pdf|CHR\.(?:pdf|html))")

# Đo 02/10/2026, yêu cầu trung thực «EBM-Copilot/1.0» (scratchpad do_mien.py) — số đo, không phải luật của nhà xuất bản. Đo lại
# 03/10/2026 13:04–13:10 (35/37 miền, cùng UA trung thực; không gọi scopus.com/dynamed.com): 6 miền đổi, ghi kèm ngày bên dưới.
# VPN đổi IP thoát ⇒ mỗi dòng là ẢNH CHỤP lúc đo, không phải trạng thái cố định.
MIEN_DO_DUOC: dict[str, str] = {
    "diabetesjournals.org": "chặn bot 403 «Just a moment…» (Cloudflare) — ADA Standards of Care",
    "academic.oup.com": "chặn bot 403 «Just a moment…» (Cloudflare) — ESC/EHJ trên OUP",
    "www.nejm.org": "chặn bot 403 (Cloudflare)",
    "www.thelancet.com": "chặn bot 403 (Cloudflare)",
    "jamanetwork.com": "chặn bot 403 (Cloudflare)",
    "www.ahajournals.org": "chặn bot 403 (Cloudflare) — AHA/ACC trên AHA journals",
    "onlinelibrary.wiley.com": "chặn bot 403 (Cloudflare)",
    "www.bmj.com": "chặn bot 403 «Just a moment…» (Cloudflare) — đo 03/10/2026, trang chủ + trang bài (02/10 là «Attention Required»)",
    "www.sciencedirect.com": "chặn truy cập tự động 403 (Elsevier)",
    "link.springer.com": "từ chối truy cập tự động 406",
    "kdigo.org": "MỞ (200) — đo 03/10/2026: trang chủ, /guidelines/, trang guideline và PDF đều 200 (02/10 là 406)",
    "www.fda.gov": "chặn bot 401 «automated request»",
    "journals.sagepub.com": "chặn bot 403 (Cloudflare)",
    "www.jacc.org": "chặn bot 403 (Cloudflare) — JACC",
    "heart.bmj.com": "chặn bot 403 «Attention Required» (Cloudflare)",
    "www.tandfonline.com": "chặn bot 403 (Cloudflare)",
    "www.nature.com": "từ chối truy cập tự động 406",
    "karger.com": "chặn bot 403 (Cloudflare)",
    "www.thieme-connect.com": "trang chờ «Please wait» (thử thách JS)",
    "journals.lww.com": "chặn bot 403 (Cloudflare)",
    "www.acpjournals.org": "chặn bot 403 (Cloudflare) — Annals of Internal Medicine",
    "www.mdpi.com": "chặn truy cập tự động 403 «Access Denied»",
    "www.cochranelibrary.com": "chặn bot 403 «Just a moment…» (Cloudflare) — đo 03/10/2026, trang chủ + trang bài CDSR (02/10 là 419)",
    "www.journal-of-hepatology.eu": "chặn bot 403 (Cloudflare)",
    "publications.ersnet.org": "chặn bot 403 (Cloudflare)",
    "www.atsjournals.org": "CHUYỂN 301 → academic.oup.com/atsjournals (URL bài cũ cũng về trang chung) rồi 403 «Just a moment…» — đo 03/10/2026; DOI 10.1164/… nay phân giải sang academic.oup.com/ajrccm/…",
    "linkinghub.elsevier.com": "trang CHUYỂN HƯỚNG của Elsevier (200 «Redirecting») → trang tạp chí/ScienceDirect (đều chặn 403)",
    "www.webofscience.com": "200 → /wos/ nhưng chỉ là vỏ ứng dụng JS (~3 KB, không nội dung) + cần tài khoản bác sĩ — đo 03/10/2026 (02/10 là 403)",
    "www.scopus.com": "cần tài khoản bác sĩ",
    "www.dynamed.com": "cần tài khoản bác sĩ",
    "www.escardio.org": "MỞ (200) — trang đích ESC; toàn văn guideline nằm trên academic.oup.com",
    "www.nice.org.uk": "MỞ (200)",
    "ginasthma.org": "MỞ (200)",
    "www.frontiersin.org": "MỞ (200) — thường là OA, dây chuyền OA lấy được",
    "www.acc.org": "MỞ (200) — trang hội; toàn văn guideline nằm trên jacc.org/ahajournals.org",
    "pmc.ncbi.nlm.nih.gov": "MỞ (200) — dùng dây chuyền OA, không cần làn này",
    "europepmc.org": "web chặn bot 403 «Just a moment…» — đo 03/10/2026 (02/10 là 200); REST API www.ebi.ac.uk/europepmc/webservices/rest vẫn 200 ⇒ dây chuyền OA dùng API, không cần làn này",
}
# DynaMed/UpToDate là bản TỔNG HỢP có bản quyền: chỉ dùng để đi tới nghiên cứu gốc (tools/tra_cuu_co_tai_khoan.py), không làm «toàn văn».
MIEN_TONG_HOP = ("dynamed.com", "uptodate.com", "bestpractice.bmj.com")

# ĐIỀU KHOẢN NHÀ XUẤT BẢN về dùng NỘI DUNG với công cụ AI / khai thác văn bản (TDM) — 03/10/2026, góp ý của phiên khác + phiên này
# tự đọc lại. CHỈ ghi điều ĐÃ ĐỌC (nguồn + ngày). NXB không có trong bảng = CHƯA KIỂM ⇒ hồ sơ phải tự khai `dieu_khoan` đã đọc.
# «cam» ⇒ Claude KHÔNG đọc/xử lý bài; bác sĩ đọc trực tiếp, hoặc đi đường hợp lệ (giấy phép TDM) — TRỪ KHI bác sĩ đã ghi uỷ quyền
# máy đọc cho đúng NXB đó (`uy_quyen_bac_si`, quyết định của bác sĩ, xem dưới). Nhận diện theo TIỀN TỐ DOI (một
# NXB có hàng trăm miền tạp chí — vd JACC, J Hepatol, Clin Gastroenterol Hepatol đều là 10.1016) rồi tới miền.
DIEU_KHOAN_NXB: dict[str, dict] = {
    "Elsevier": {
        # Tiền tố DOI của các NHÁNH xuất bản Elsevier (Saunders 10.1053 — Gastroenterology, AJKD; Mosby 10.1067; Churchill
        # Livingstone 10.1054; Academic Press 10.1006…) — Crossref /prefixes xác nhận «Elsevier BV» 03/10/2026. Thiếu chúng ⇒ bài
        # Gastroenterology/AJKD rơi vào «chưa kiểm» dù cùng điều khoản Elsevier. 10.1378 (CHEST — Crossref /prefixes «Elsevier BV»,
        # đo 04/10/2026): journal.chestnet.org chạy trên nền tảng Elsevier, chân trang «Terms and Conditions» trỏ ĐÚNG trang điều
        # khoản website Elsevier ở `nguon` (đọc trên Chrome 04/10/2026) ⇒ cùng điều khoản, cùng uỷ quyền.
        # 10.1124/ (Pharmacological Reviews — ASPET) và 10.4158/ (Endocrine Practice — AACE): Crossref works ghi «Elsevier BV»,
        # DOI phân giải qua linkinghub.elsevier.com; trang chủ hai tạp chí ghi «Copyright © 2026 Elsevier Inc.» và trỏ đúng điều
        # khoản website Elsevier (đọc 11/11/2026, cùng tiền lệ CHEST).
        # 7 miền tạp chí hội trên nền Elsevier (đọc chân trang trên Chrome 13/11/2026 — mỗi miền ghi «Copyright © 2026 Elsevier
        # Inc., its licensors, and contributors.» và «Terms and Conditions» trỏ ĐÚNG trang điều khoản website Elsevier ở `nguon`;
        # DOI 10.1016/ phân giải qua linkinghub về chính miền đó): jpain.org (J Pain), jaci-inpractice.org (JACI In Practice),
        # jacionline.org (JACI), mayoclinicproceedings.org (Mayo Clin Proc), giejournal.org (GIE), amjmed.com (Am J Med),
        # heartlungcirc.org (Heart Lung Circ). Thiếu chúng ⇒ `--kiem` chặn bài của chính Elsevier vì «miền chưa khai».
        # jclinepi.com (J Clin Epidemiol — đọc chân trang trên Chrome 20/11/2026: «Copyright © 2026 Elsevier Inc.», «its
        # licensors, and contributors», liên kết điều khoản trỏ ĐÚNG trang ở `nguon`; DOI 10.1016/j.jclinepi.* phân giải về
        # miền này, còn ScienceDirect dừng ở thách thức Cloudflare) — cần cho 4 tài liệu phương pháp của đề tài BTM.
        # annemergmed.com (Ann Emerg Med — đọc chân trang trên Chrome 20/11/2026: «Copyright © 2026 Elsevier Inc., its
        # licensors, and contributors», liên kết điều khoản trỏ ĐÚNG trang ở `nguon`; DOI 10.1016/S0196-0644.* phân giải về
        # miền này) — cần cho tài liệu phương pháp Gilbert 1996 (trích hồ sơ bệnh án) của đề tài BTM.
        "ket_luan": "cam", "doi": ("10.1016/", "10.1053/", "10.1067/", "10.1054/", "10.1006/", "10.1078/", "10.1383/", "10.1157/",
                                     "10.1378/", "10.1124/", "10.4158/"),
        "mien": ("sciencedirect.com", "elsevier.com", "thelancet.com", "cell.com", "jacc.org", "journal-of-hepatology.eu",
                 "cghjournal.org", "elsevierhealth.com", "gastrojournal.org", "ajkd.org", "chestnet.org", "aspetjournals.org",
                 "endocrinepractice.org", "jpain.org", "jaci-inpractice.org", "jacionline.org", "mayoclinicproceedings.org",
                 "giejournal.org", "amjmed.com", "heartlungcirc.org", "jclinepi.com", "annemergmed.com"),
        "nguon": "https://www.elsevier.com/legal/elsevier-website-terms-and-conditions", "doc_luc": "2026-10-03",
        "trich": "may not use Content … with an artificial intelligence tool … except … relevant license",
        "ngoai_le": "giấy phép, thoả thuận thuê bao hay cho phép của Elsevier; điều khoản riêng của dịch vụ (Scopus: khoá riêng dưới) hoặc hợp đồng thuê bao của cơ sở thắng điều khoản chung",
        "duong_hop_le": "API khai thác văn bản (TDM) của Elsevier cho nhà nghiên cứu thuộc cơ sở HỌC THUẬT có thuê bao, mục đích PHI THƯƠNG MẠI; dùng cùng AI theo API Service Agreement §2.4 (môi trường đóng, không huấn luyện, không chia sẻ, không lưu cục bộ đáng kể) — "
                        "https://www.elsevier.com/about/policies-and-standards/text-and-data-mining"},
    "ADA (American Diabetes Association)": {
        "ket_luan": "cam", "doi": ("10.2337/",), "mien": ("diabetesjournals.org", "diabetes.org"),
        "nguon": "https://www.diabetesjournals.org/journals/pages/license", "doc_luc": "2026-10-03",
        "trich": "CHƯA XÁC MINH NGUYÊN VĂN — trang trả 403 cho máy này; bác sĩ mở bằng Chrome để chép câu ≤ 15 từ",
        "duong_hop_le": "xin phép bằng văn bản (kênh cụ thể chưa xác minh lại: nút «Get Permissions» trên bài hoặc permissions@diabetes.org)"},
    "EBSCO (DynaMed)": {
        "ket_luan": "cam", "doi": (), "mien": ("dynamed.com", "ebsco.com", "ebscohost.com"),
        "nguon": "https://licenses.library.ubc.ca/EBSCOPublishing_Dynamed", "doc_luc": "2026-10-03",
        "loai_nguon": "tóm tắt giấy phép của thư viện UBC (đại diện) — chưa đọc điều khoản của chính EBSCO hay hợp đồng của bác sĩ; «cam» theo luật «không rõ ⇒ dừng»",
        "trich": "AI tool: Ask (phải hỏi phép) · Text and Data Mining: No",
        "duong_hop_le": "Dyna AI của chính EBSCO hoặc giấy phép bằng văn bản của EBSCO; chỉ dùng để tìm nghiên cứu gốc — tools/tra_cuu_co_tai_khoan.py --dynamed-canh-bao (bác sĩ tự chép, thỉnh thoảng bằng tay, không đưa vào lịch nền)"},
    # Hai nền tảng TRA CỨU (không phải NXB bài báo) — khoá riêng để uỷ quyền làn Chrome của bác sĩ (tools/tra_cuu_co_tai_khoan.py)
    # không lẫn với uỷ quyền đọc toàn văn bài Elsevier. Không có tiền tố DOI: chỉ nhận diện theo miền.
    "Scopus (Elsevier)": {
        "ket_luan": "cam", "doi": (), "mien": ("scopus.com",),
        "nguon": "https://www.elsevier.com/legal/elsevier-website-terms-and-conditions/elsevier-scopus-terms-and-conditions",
        "doc_luc": "2026-10-03",
        "trich": "used in a closed hosted, enterprise-grade, environment solely for the individual use",
        "loai_nguon": "Elsevier Terms and Conditions of Sale for Scopus (sửa 16/09/2026): §1.1 cho dùng cùng công cụ AI CHỈ khi đủ (a) môi trường đóng cấp doanh nghiệp, chỉ cho cá nhân người dùng được cấp quyền (b) không huấn luyện AI bên ngoài (c) không chia sẻ cho bên thứ ba; §1.2 cấm robot/spider/crawler ⇒ «không rõ ⇒ dừng»",
        "duong_hop_le": "Export chính thức do bác sĩ xuất ⇒ tools/tra_cuu_co_tai_khoan.py --nhap; Scopus API qua Elsevier Developer Portal theo API Service Agreement §2.4 (cờ ENABLE_SCOPUS của engine — tạm tắt chờ bác sĩ quyết)"},
    "Clarivate (Web of Science)": {
        "ket_luan": "cam", "doi": (), "mien": ("webofscience.com", "webofknowledge.com", "clarivate.com"),
        "nguon": "https://clarivate.com/download/web-of-science-apis/", "doc_luc": "2026-10-03",
        "trich": "must not use and access the Web of Science API data … application of artificial intelligence",
        "loai_nguon": "Product/Service Terms — Web of Science APIs v3.8 (17/07/2024) §4(a); End User Terms (12/2018) §3(b)(iv) cấm «automatically download, text mine or index Content»; Terms of Use 3.1 (24/11/2023) trang HTML trả 403 cho máy — chưa đọc lại nguyên văn",
        "ngoai_le": "«Artificial Intelligence Addendum» hoặc thoả thuận bằng văn bản hai bên ký với Clarivate; hợp đồng giấy phép của tổ chức thắng End User Terms",
        "duong_hop_le": "Export chính thức do bác sĩ xuất ⇒ tools/tra_cuu_co_tai_khoan.py --nhap; dùng cùng AI qua API cần AI Addendum của Clarivate (Developer Portal / Sales Support)"},
    # ESC giữ quyền cấp phép AI cho GUIDELINE của mình bất kể nơi đăng (EHJ/OUP, EJHF/Wiley…): miền escardio.org + luật nhận diện
    # theo TIÊU ĐỀ «ESC … Guidelines» trong `nxb_cua` (tiền tố DOI của tạp chí đăng guideline còn chở cả bài KHÔNG phải guideline).
    "ESC (European Society of Cardiology)": {
        "ket_luan": "cam", "doi": (), "mien": ("escardio.org",),
        "nguon": "https://www.escardio.org/guidelines/clinical-practice-guidelines/esc-guidelines-licensing-for-ai-llms-and-cds-tools/",
        "doc_luc": "2026-10-03",
        "trich": "explicit permission is required for AI-related applications—even if the content is publicly accessible",
        "duong_hop_le": "giấy phép AI/LLM/CDS của ESC qua ESC Licensing Form (có phí, theo năm); tái bản/dịch: xin Oxford University Press bằng văn bản"},
    "Springer Nature": {
        "ket_luan": "cam", "doi": ("10.1007/", "10.1038/"), "mien": ("link.springer.com", "springer.com", "nature.com"),
        "nguon": "https://datasolutions.springernature.com/tdm-reservation-policy/", "doc_luc": "2026-10-03",
        "trich": "explicitly reserves all rights in the Content for any kind of text-and-data-mining",
        "ngoai_le": "bài mang giấy phép CC của CHÍNH bài: theo đúng giấy phép (đường PMC OA); BMC (10.1186/) toàn OA nên không nằm trong tiền tố cấm",
        "duong_hop_le": "TDM cho nhà nghiên cứu qua tổ chức, mục đích phi thương mại (TDM API có phí, cần khoá); hỏi datasolutions@springernature.com"},
    # Đợt đọc điều khoản 03/10/2026 (bác sĩ yêu cầu phủ các hiệp hội/tạp chí uy tín cho làn Chrome). Năm NXB cấm RÕ việc dùng
    # nội dung với công cụ AI; ba NXB còn lại chỉ cấm huấn luyện mô hình hoặc im lặng về AI ⇒ «không rõ ⇒ xử như cấm» (doctrine
    # §2septies mục 4). Guideline ESC đăng trên OUP vẫn mang khoá ESC — `nxb_cua` xét tiêu đề ESC TRƯỚC nền tảng đăng bài.
    "Oxford University Press": {
        # 10.1530/eje- (14/10/2026): European Journal of Endocrinology chuyển từ Bioscientifica sang OUP từ 01/01/2023; DOI cũ
        # 10.1530/EJE-… nay phân giải sang academic.oup.com/ejendo (đo trên Chrome) ⇒ điều khoản OUP. Đặt ở khoá OUP (đứng TRƯỚC
        # khoá Bioscientifica trong bảng) để `nxb_cua` gán EJE cho OUP cả khi chỉ có DOI, không có URL.
        # 10.1513/ (14/12/2026): Annals of the American Thoracic Society — chủ tiền tố là ATS nhưng Crossref works ghi publisher
        # «Oxford University Press (OUP)», resource academic.oup.com/annalsats (đo 10.1513/AnnalsATS.201907-528OC và các DOI
        # Annals ATS trong hàng chờ khoảng trống) ⇒ cùng điều khoản và uỷ quyền OUP như 10.1164 (AJRCCM).
        "ket_luan": "cam", "doi": ("10.1093/", "10.1210/", "10.1164/", "10.1530/eje-", "10.5665/", "10.1513/"),  # 10.5665/ SLEEP
        "mien": ("academic.oup.com", "oup.com"),
        "nguon": "https://academic.oup.com/pages/legal-notice", "doc_luc": "2026-10-03",
        "trich": "use any portion of the Content in combination with any artificial intelligence (AI) tool",
        "loai_nguon": "Legal notice của Oxford Academic, mục «Text and Data Mining, TDM Reservation Policy, and Artificial "
                      "Intelligence Systems» (đọc bằng Chrome); 10.1210 = Endocrine Society (JCEM…), 10.1164 = ATS (AJRCCM…) — "
                      "atsjournals.org chuyển 301 sang academic.oup.com (đo 03/10/2026); 10.1530/EJE- = European Journal of "
                      "Endocrinology, nay trên academic.oup.com/ejendo (DOI phân giải sang OUP, đo 14/10/2026)",
        "ngoai_le": "Subscriber Agreement của cơ sở, giấy phép CC của bài Open Access, giấy phép chính phủ cho Government Works",
        "duong_hop_le": "TDM phi thương mại theo Subscription Agreement của cơ sở có quyền truy cập hợp pháp; dùng với AI/TDM thương mại "
                        "phải có thoả thuận — data.mining@oup.com"},
    "Massachusetts Medical Society (NEJM)": {
        "ket_luan": "cam", "doi": ("10.1056/",), "mien": ("nejm.org", "nejmgroup.org"),
        "nguon": "https://www.nejmgroup.org/legal/terms-of-use.htm", "doc_luc": "2026-10-03",
        "trich": "test, process, analyze, train, generate output from, or develop any form of artificial intelligence",
        "loai_nguon": "NEJM Group Terms of Use (sửa 01/2026), §4 Prohibited Conduct — đọc qua WebFetch (bản chuyển markdown), "
                      "chưa mở bằng trình duyệt; §2 giữ mọi quyền TDM/huấn luyện AI, chỉ cho dùng cá nhân phi thương mại",
        "duong_hop_le": "xin phép bằng văn bản của NEJM Group (permissions) — chưa có kênh TDM/AI công khai"},
    "American Medical Association (JAMA Network)": {
        "ket_luan": "cam", "doi": ("10.1001/",), "mien": ("jamanetwork.com", "ama-assn.org"),
        "nguon": "https://www.ama-assn.org/about/terms-use", "doc_luc": "2026-10-03",
        "trich": "CHƯA XÁC MINH NGUYÊN VĂN — ama-assn.org chặn cứng («Sorry, you have been blocked») cả Chrome của bác sĩ",
        "loai_nguon": "jamanetwork.com/pages/terms-of-use chuyển 301 sang trang AMA; trang AMA chặn cứng 03/10/2026; hướng dẫn "
                      "biên tập JAMA Network (chỉ qua kết quả tìm kiếm, chưa đọc nguyên văn) nêu cấm đưa bài vào mô hình AI khi "
                      "chưa có giấy phép ⇒ «không rõ ⇒ dừng»",
        "duong_hop_le": "xin phép/giấy phép của AMA (JAMA Network permissions) — kênh cụ thể chưa xác minh"},
    "American Academy of Pediatrics": {
        "ket_luan": "cam", "doi": ("10.1542/",), "mien": ("publications.aap.org", "aap.org", "aappublications.org"),
        "nguon": "https://www.aap.org/en/pages/terms-of-use/", "doc_luc": "2026-10-03",
        "trich": "in conjunction with any artificial intelligence tool without the express written permission of the AAP",
        "loai_nguon": "AAP Terms of Use (sửa 24/09/2026) — đọc qua WebFetch; điều khoản phủ «websites, apps, and digital "
                      "platforms provided by AAP», không nêu đích danh publications.aap.org",
        "duong_hop_le": "văn bản cho phép của AAP"},
    "SAGE Publishing": {
        # 10.1089/ (Mary Ann Liebert, nay thuộc Sage) và 10.4997/ (J R Coll Physicians Edinb): Crossref works ghi «SAGE Publications»,
        # DOI phân giải về journals.sagepub.com (đo 11/11/2026). 10.3233/ (IOS Press, nay thuộc Sage) và 10.1922/cdh_ (Community
        # Dental Health — chủ tiền tố 10.1922 là Riset Publishing nên CHỈ nhận nhánh cdh_): Crossref works ghi «SAGE Publications»,
        # resource journals.sagepub.com (đo 10.3233/BMR-220045 và 10.1922/CDH_00109Bhadauria06, 14/12/2026).
        "ket_luan": "cam", "doi": ("10.1177/", "10.1089/", "10.4997/", "10.3233/", "10.1922/cdh_"),
        "mien": ("journals.sagepub.com", "sagepub.com", "liebertpub.com"),
        "nguon": "https://www.sagepub.com/tdm-ai-policy", "doc_luc": "2026-10-03",
        "trich": "for any AI uses including generative AI you will need … a license from Sage",
        "loai_nguon": "Sage Policy on TDM and AI (không ghi ngày) — đọc qua WebFetch; TDM phi thương mại nội dung có quyền truy "
                      "cập hợp pháp thì KHÔNG cần giấy phép, nhưng mọi việc dùng với AI (gồm RAG) cần giấy phép",
        "duong_hop_le": "giấy phép AI của Sage — permissions@sagepub.com"},
    "BMJ Publishing Group": {
        "ket_luan": "cam", "doi": ("10.1136/",), "mien": ("bmj.com", "bmjgroup.com"),
        "nguon": "https://bmjgroup.com/text-and-data-mining-tdm-policy/", "doc_luc": "2026-10-03",
        "trich": "development, training, fine-tuning or validation of AI systems or models",
        "loai_nguon": "TDM policy and licence (06/01/2026) — đọc qua WebFetch: cho TDM PHI THƯƠNG MẠI nội dung có quyền truy cập "
                      "hợp pháp, cấm TDM để phát triển/huấn luyện/kiểm định hệ AI; im lặng về dùng công cụ AI để đọc–tóm tắt "
                      "⇒ «không rõ ⇒ xử như cấm»",
        "ngoai_le": "bài Open Access theo đúng giấy phép CC của bài",
        "duong_hop_le": "TDM phi thương mại theo chính sách BMJ (không dùng cho phát triển AI); dùng với AI cần BMJ cho phép"},
    "American College of Physicians (Annals)": {
        "ket_luan": "cam", "doi": ("10.7326/",), "mien": ("acpjournals.org", "annals.org", "acponline.org"),
        "nguon": "https://www.acpjournals.org/journal/aim/conditions-of-use", "doc_luc": "2026-10-03",
        "trich": "YOU MAY NOT USE CONTENT TO TRAIN AI MODELS OR USE CONTENT FOR OTHER PURPOSES",
        "loai_nguon": "Conditions of Use của Annals.org (đọc bằng Chrome): nội dung «for personal noncommercial use», cấm rõ "
                      "huấn luyện AI; không nói về công cụ AI đọc–tóm tắt ⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "permissions@acponline.org"},
    "Wolters Kluwer Health (LWW · AHA journals · Neurology)": {
        "ket_luan": "cam", "doi": ("10.1097/", "10.1161/", "10.1212/", "10.2215/", "10.11124/"),  # CJASN · JBI Evid Synth (Crossref 11/11/2026)
        "mien": ("journals.lww.com", "lww.com", "ovid.com", "ahajournals.org", "neurology.org"),
        "nguon": "https://www.ovid.com/global/terms", "doc_luc": "2026-10-03",
        "trich": "any commercial use of any Site Materials … without the prior written consent of WKH",
        "loai_nguon": "Terms and Conditions của WKH (journals.lww.com nay chuyển sang ovid.com — đo 03/10/2026; đọc bằng Chrome): "
                      "không có điều về AI/TDM; hướng dẫn tác giả của WK và trang AHA journals (chỉ qua kết quả tìm kiếm, chưa đọc "
                      "nguyên văn) cấm tải bài vào AI tạo sinh/cào để huấn luyện AI ⇒ «không rõ ⇒ xử như cấm»; 10.1161 = AHA, 10.1212 = AAN",
        "ngoai_le": "bài Open Access theo giấy phép CC của bài (vd JAHA)",
        "duong_hop_le": "TDM qua CCC RightFind XML for Mining (Wolters Kluwer Health tham gia); dùng với AI cần WKH cho phép"},
    "The Journal of Rheumatology": {
        "ket_luan": "cam", "doi": ("10.3899/",), "mien": ("jrheum.org", "jrheum.com"),
        "nguon": "https://www.jrheum.com/terms_of_use", "doc_luc": "2026-10-04",
        "trich": "reproduce, republish, download, post, transmit, distribute, copy, publicly display, or otherwise use any Content",
        "loai_nguon": "Terms of Use của jrheum.com (cập nhật 08/12/2016; đọc 04/10/2026 bằng tải trang, 9.601 ký tự): cấm sao "
                      "chép/tải/dùng nội dung dưới mọi hình thức; không có điều nào về AI/TDM ⇒ «không rõ ⇒ xử như cấm». Trang "
                      "điều khoản của jrheum.org trả 403 cho máy",
        "duong_hop_le": "xin phép The Journal of Rheumatology Publishing Co. Ltd. (mục Permissions của jrheum.org)"},
    "CMAJ (Canadian Medical Association)": {
        "ket_luan": "cam", "doi": ("10.1503/",), "mien": ("cmaj.ca", "cma.ca"),
        "nguon": "https://www.cmaj.ca/page/copyright", "doc_luc": "2026-10-04",
        "trich": "may only be copied or shared for non-commercial educational purposes",
        "loai_nguon": "Trang «Copyright, open access, and permission to reuse» của CMAJ + Terms and Conditions của CMA (cma.ca; "
                      "đọc trên Chrome 04/10/2026; Crossref: tiền tố 10.1503 của CMA Impact Inc.): bài trước 01/01/2021 chỉ được "
                      "sao bản đơn lẻ dùng giáo dục phi thương mại, không tác phẩm phái sinh; bài từ 2021 mang CC BY-NC-ND/CC BY "
                      "(đi đường OA theo giấy phép của bài); không có điều nào về AI/TDM ⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "xin phép CMA (mục Copyright and Permissions của cmaj.ca)"},
    "Wiley (Wiley Online Library · Cochrane Library)": {
        "ket_luan": "cam", "doi": ("10.1002/", "10.1111/", "10.1046/", "10.1034/"),
        "mien": ("onlinelibrary.wiley.com", "wiley.com", "cochranelibrary.com"),
        "nguon": "https://onlinelibrary.wiley.com/terms-and-conditions", "doc_luc": "2026-10-04",
        "trich": "Use or enable artificial intelligence technologies and tools to ingest, train, test, analyze, process",
        "loai_nguon": "Terms of Use của Wiley Online Library (đọc 04/10/2026 bằng Chrome sau khi bác sĩ tự qua Cloudflare): bảo lưu "
                      "mọi quyền TDM/huấn luyện AI; CẤM dùng công cụ AI phân tích, xử lý, sinh đầu ra từ nội dung — kể cả qua "
                      "plugin/tiện ích bên thứ ba; cấm công cụ tự động; TDM chỉ theo Thoả thuận TDM của Wiley. Cochrane Library do "
                      "Wiley xuất bản (điều khoản riêng của cochranelibrary.com chưa đọc). Hindawi (10.1155/) toàn OA CC BY nên KHÔNG "
                      "chặn theo tiền tố",
        "ngoai_le": "bài Open Access theo giấy phép CC của bài",
        "duong_hop_le": "Wiley TDM API theo Thoả thuận TDM (token của bác sĩ, SRC-042) + Wiley Scholar Gateway (kênh AI có giấy phép)"},
    # Đợt đọc điều khoản 14/10/2026 — mười NXB có bài trong hàng chờ toàn văn mà `phien_uy_quyen_chrome.py --kiem` từ chối vì
    # «chưa kiểm điều khoản». Đọc bằng Chrome của bác sĩ (lớp Cloudflare do bác sĩ tự qua; Claude không bấm). Tiền tố DOI đối chiếu
    # Crossref /prefixes cùng ngày. Taylor & Francis cấm RÕ dùng với công cụ AI; Minerva Medica và ASH bảo lưu RÕ quyền TDM/huấn
    # luyện AI; bảy NXB còn lại chỉ cấm huấn luyện/phát triển AI hoặc im lặng về AI ⇒ «không rõ ⇒ xử như cấm» (doctrine §2septies).
    "Taylor & Francis (Informa UK)": {
        "ket_luan": "cam", "doi": ("10.1080/", "10.3109/", "10.2217/"),  # 10.2217/ Future Medicine, nay thuộc T&F (11/11/2026)
        "mien": ("tandfonline.com", "informahealthcare.com", "taylorandfrancis.com", "futuremedicine.com"),
        "nguon": "https://www.tandfonline.com/terms-and-conditions", "doc_luc": "2026-10-14",
        "trich": "the Materials may not be input into any artificial intelligence or large language model tool",
        "loai_nguon": "Informa Group terms of website use (tandfonline.com, đọc trên Chrome 14/10/2026): Part II §4.b.iv «Use of "
                      "Materials with AI Tools» — dùng với AI Tool cần giấy phép văn bản riêng; §4.c.iv TDM phi thương mại cho thuê "
                      "bao nhưng dùng AI Tool để TDM bị cấm; §4.a.ii giấy phép nội dung miễn phí loại trừ AI/LLM. Crossref: 10.1080 "
                      "và 10.3109 (Informa Healthcare cũ) đều của Informa UK Limited",
        "ngoai_le": "bài Open Access theo giấy phép CC của bài; thoả thuận thuê bao của cơ sở thắng điều khoản chung (§5)",
        "duong_hop_le": "giấy phép văn bản riêng của Taylor & Francis cho dùng với AI Tool (support@tandfonline.com)"},
    "Thieme (Georg Thieme Verlag)": {
        "ket_luan": "cam", "doi": ("10.1055/",), "mien": ("thieme-connect.de", "thieme-connect.com", "thieme.com", "thieme.de"),
        "nguon": "https://www.thieme.com/en-us/imprint/georg-thieme-verlag-kg", "doc_luc": "2026-10-14",
        "trich": "may not be used for the development, training and/or enrichment of AI systems",
        "loai_nguon": "Imprint của Georg Thieme Verlag KG (chân trang thieme-connect chỉ trỏ Imprint và Privacy; đọc trên Chrome "
                      "14/10/2026): bảo lưu TDM thương mại theo § 44b UrhG, cấm dùng nội dung để phát triển/huấn luyện hệ AI; im "
                      "lặng về công cụ AI đọc–tóm tắt ⇒ «không rõ ⇒ xử như cấm»",
        "ngoai_le": "bài Open Access theo giấy phép CC của bài; hợp đồng thuê bao của cơ sở",
        "duong_hop_le": "giấy phép sử dụng của Thieme — Permission@thieme.de"},
    "American Society of Hematology (Blood)": {
        "ket_luan": "cam", "doi": ("10.1182/",), "mien": ("ashpublications.org", "hematology.org", "bloodjournal.org"),
        "nguon": "https://www.hematology.org/about/terms-of-service", "doc_luc": "2026-10-14",
        "trich": "All rights are reserved, including those for text and data mining, AI training",
        "loai_nguon": "ASH Terms of Service (chân trang ashpublications.org trỏ tới; đọc trên Chrome 14/10/2026): chỉ dùng cá nhân "
                      "phi thương mại, cấm sao chép/tải lên/truyền, không có điều về AI; câu trích là dòng bản quyền in trên bài "
                      "Blood 2025 («Published by Elsevier Inc.» — Permissions của trang trỏ sang Elsevier) ⇒ bảo lưu RÕ quyền "
                      "TDM/huấn luyện AI",
        "ngoai_le": "bài trả phí công khai mang CC BY / CC BY-NC-ND theo giấy phép của bài",
        "duong_hop_le": "xin phép qua Tools > Request Permissions trên trang bài (kênh permissions của Elsevier)"},
    "Karger": {
        "ket_luan": "cam", "doi": ("10.1159/",), "mien": ("karger.com",),
        "nguon": "https://karger.com/pages/terms-of-use", "doc_luc": "2026-10-14",
        "trich": "forbidden to use any of the Karger content … for … training artificially intelligent tools",
        "loai_nguon": "Terms of Use for Karger Websites (11/2021) + Karger's AI Principles (đọc trên Chrome 14/10/2026): cấm "
                      "huấn luyện AI, Karger nhận bản quyền mọi đầu ra AI dùng nội dung Karger, cấm bot/tải có hệ thống; quyền dùng "
                      "AI CHỈ cấp cho thuê bao TỔ CHỨC HỌC THUẬT (phi thương mại) ⇒ với tài khoản của bác sĩ «không rõ ⇒ xử như cấm»",
        "ngoai_le": "thuê bao tổ chức học thuật: dùng AI trên nội dung đã thuê bao, phi thương mại (AI Principles); bài Open Access "
                    "theo giấy phép CC của bài",
        "duong_hop_le": "TDM policy for licensed content / Rights & Permissions của Karger; quyền AI qua thuê bao tổ chức học thuật"},
    "Bioscientifica": {
        "ket_luan": "cam", "doi": ("10.1530/",), "mien": ("bioscientifica.com",),
        "nguon": "https://journals.bioscientifica.com/pages/terms", "doc_luc": "2026-10-14",
        "trich": "may view, reproduce or store copies of articles … only for their personal, non-commercial use",
        "loai_nguon": "Terms & conditions của Bioscientifica Journals (đọc trên Chrome 14/10/2026): tạp chí thuê bao (Journal of "
                      "Endocrinology, J Mol Endocrinol, Endocrine-Related Cancer) chỉ dùng cá nhân phi thương mại, cấm sao chép có "
                      "hệ thống, không có điều về AI ⇒ «không rõ ⇒ xử như cấm». European Journal of Endocrinology (10.1530/EJE-) nay "
                      "trên OUP — khoá OUP nhận trước khoá này",
        "ngoai_le": "tạp chí Open Access (Endocrine Connections, European Thyroid Journal…) theo giấy phép CC của từng bài",
        "duong_hop_le": "xin phép qua mục Permissions của trang tạp chí (Copyright Clearance Center)"},
    "American Psychiatric Association (PsychiatryOnline)": {
        "ket_luan": "cam", "doi": ("10.1176/",), "mien": ("psychiatryonline.org", "psychiatry.org", "appi.org"),
        "nguon": "https://psychiatryonline.org/termsofuse", "doc_luc": "2026-10-14",
        "trich": "train, develop, fine-tune, or validate any artificial intelligence, machine learning, or large language model systems",
        "loai_nguon": "Terms of Use của PsychiatryOnline (đọc trên Chrome 14/10/2026 sau lớp Cloudflare): cấm tải có hệ thống bằng "
                      "robot, cấm dùng tài liệu để huấn luyện/phát triển/kiểm định hệ AI khi chưa có văn bản cho phép của APA; "
                      "im lặng về công cụ AI đọc–tóm tắt ⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "APA Publishing Permissions (www.appi.org/permissions); thoả thuận tổ chức qua institutions@psych.org"},
    "European Respiratory Society": {
        "ket_luan": "cam", "doi": ("10.1183/",), "mien": ("ersnet.org", "ersjournals.com"),
        "nguon": "https://publications.ersnet.org/tdm", "doc_luc": "2026-10-14",
        "trich": "users may not use ERS content to develop, train, optimise or validate AI models",
        "loai_nguon": "ERS Text and data mining policy + Publications User Licence (đều cập nhật 29/05/2026; đọc trên Chrome "
                      "14/10/2026): cho TDM học thuật/giáo dục với điều kiện BÁO TRƯỚC bằng văn bản; cấm dùng nội dung cho mô hình "
                      "AI; im lặng về công cụ AI đọc–tóm tắt ⇒ «không rõ ⇒ xử như cấm»",
        "ngoai_le": "bài CC BY / CC BY-NC (ERJ Open Research, European Respiratory Review…) theo giấy phép của bài; giấy phép "
                    "thuê bao của cơ sở",
        "duong_hop_le": "TDM học thuật phi thương mại sau khi báo trước tới permissions@ersnet.org; RightFind XML for Mining (CCC)"},
    "Edizioni Minerva Medica": {
        "ket_luan": "cam", "doi": ("10.23736/",), "mien": ("minervamedica.it",),
        "nguon": "https://www.minervamedica.it/en/sales-terms.php", "doc_luc": "2026-10-14",
        "trich": "including rights for text and data mining and training of artificial technologies",
        "loai_nguon": "Terms and conditions của minervamedica.it, mục Copyright (đọc trên Chrome 14/10/2026 sau lớp Cloudflare): bảo "
                      "lưu mọi quyền gồm TDM và huấn luyện AI; cấm tải, lưu, tái bản, truyền nội dung khi chưa có văn bản cho phép",
        "duong_hop_le": "văn bản cho phép của Edizioni Minerva Medica"},
    "COPD Foundation": {
        "ket_luan": "cam", "doi": ("10.15326/",), "mien": ("copdfoundation.org",),
        "nguon": "https://www.copdfoundation.org/Disclaimer.aspx", "doc_luc": "2026-10-14",
        "trich": "The JCOPDF maintains a traditional copyright for all works published in the Journal",
        "loai_nguon": "Terms của copdfoundation.org (trang Disclaimer) + hướng dẫn nộp bài của JCOPDF (câu trích; đọc trên Chrome "
                      "14/10/2026): tạp chí đọc miễn phí nhưng KHÔNG mang giấy phép CC — COPD Foundation giữ bản quyền; website chỉ "
                      "cho dùng cá nhân phi thương mại, cấm công cụ tự động/khai thác dữ liệu tải dữ liệu khi chưa được phép; không "
                      "có điều về AI ⇒ «không rõ ⇒ xử như cấm»",
        "ngoai_le": "bài mang giấy phép CC của CHÍNH bài (kiểm siêu dữ liệu giấy phép trên PMC) đi đường OA",
        "duong_hop_le": "văn bản cho phép của COPD Foundation (mục Copyright & Reprints của journal.copdfoundation.org)"},
    "Europa Group (PCR · EuroIntervention)": {
        "ket_luan": "cam", "doi": ("10.4244/",), "mien": ("pcronline.com", "eurointervention.org"),
        "nguon": "https://eurointervention.pcronline.com/pages/legal-notice", "doc_luc": "2026-10-14",
        "trich": "No information contained on this website can be copied",
        "loai_nguon": "Legal notice của EuroIntervention (Europa Group SAS; đọc trên Chrome 14/10/2026; Crossref: 10.4244 của Europa "
                      "Digital & Publishing): cấm sao chép, cấm robot/scraping trích dữ liệu; không có điều về AI ⇒ «không rõ ⇒ xử "
                      "như cấm»",
        "duong_hop_le": "Copyright Clearance Center (copyright.com, ISSN 1969-6213) — trang Rights & Permissions"},
    # Đọc 15/10/2026 (WebFetch phiên Cloud) — ba tổ chức ra guideline hô hấp có làn toàn văn ở engine (app/sources/gold_copd.py ·
    # gina_asthma.py · bts_guidelines.py): trang pháp lý IM LẶNG về AI/TDM ⇒ «không rõ ⇒ xử như cấm». Không có tiền tố DOI riêng
    # (báo cáo GOLD/GINA không mang DOI; guideline BTS đăng ở Thorax mang tiền tố BMJ 10.1136/ đã có khoá) ⇒ khớp theo MIỀN.
    "GOLD (Global Initiative for Chronic Obstructive Lung Disease)": {
        "ket_luan": "cam", "doi": (), "mien": ("goldcopd.org",),
        "nguon": "https://goldcopd.org/legal-policy/", "doc_luc": "2026-10-15",
        "trich": "Reproduction of material published on this website is prohibited without the express written permission",
        "loai_nguon": "Legal Policy của goldcopd.org (không ghi ngày cập nhật; văn bản ghi Copyright © 2016) + trang Copyright "
                      "Requests (đọc qua WebFetch 15/10/2026): cấm tái bản khi chưa có văn bản cho phép; không có điều nào về "
                      "AI/TDM ⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "xin phép bằng văn bản qua form Copyright Requests của GOLD (goldcopd.org/copyright-requests/)"},
    "GINA (Global Initiative for Asthma)": {
        "ket_luan": "cam", "doi": (), "mien": ("ginasthma.org",),
        "nguon": "https://ginasthma.org/legal-policy/", "doc_luc": "2026-10-15",
        "trich": "Reproduction of material published on this website is prohibited without the express written permission",
        "loai_nguon": "Legal Policy của ginasthma.org (không ghi ngày cập nhật; đọc qua WebFetch 15/10/2026): cấm tái bản khi chưa "
                      "có văn bản cho phép (kèm ngoại lệ fair use); không có điều nào về AI/TDM ⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "xin phép bằng văn bản qua Copyright Request Form của GINA (ginasthma.org/copyright-requests/)"},
    "BTS (British Thoracic Society)": {
        "ket_luan": "cam", "doi": (), "mien": ("brit-thoracic.org.uk",),
        "nguon": "https://www.brit-thoracic.org.uk/terms-and-conditions/", "doc_luc": "2026-10-15",
        "trich": "use it for any other purpose other than for your personal non-commercial use",
        "loai_nguon": "Terms and Conditions của brit-thoracic.org.uk (Last updated: May 2023; đọc qua WebFetch 15/10/2026): chỉ cho "
                      "dùng cá nhân phi thương mại, cấm tác phẩm phái sinh và cấm đăng lại/phân phối; không có điều nào về AI/TDM "
                      "⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "xin phép BTS bằng văn bản; guideline đăng ở Thorax đi theo khoá BMJ (10.1136/)"},
    # Đọc 11/12/2026 (trình duyệt phiên Cloud, trang «Use of our content internationally» của nice.org.uk) — trả sổ nợ nguồn chính
    # thức (NICE NG56 ở 5 bản «Người cao tuổi đa bệnh»): NICE CẤM RÕ dùng nội dung huấn luyện AI và cấm scraping; dùng ngoài Anh
    # (trừ nghiên cứu, học tập cá nhân) phải có văn bản cho phép và giấy phép có phí, mọi việc dùng AI trên nội dung đi qua đơn API.
    # Guideline NICE không mang tiền tố DOI riêng ⇒ khớp theo MIỀN. Bản NICE trên NCBI Bookshelf (NBK…) đã bị loại khỏi giấy phép mở.
    "NICE (National Institute for Health and Care Excellence)": {
        "ket_luan": "cam", "doi": (), "mien": ("nice.org.uk",),
        "nguon": "https://www.nice.org.uk/reusing-our-content/use-of-our-content-internationally", "doc_luc": "2026-12-11",
        "trich": "We do not licence or allow our content to be used to train AI models.",
        "loai_nguon": "Trang «Use of our content internationally» của nice.org.uk (không ghi ngày cập nhật; đọc trên trình duyệt phiên "
                      "Cloud 11/12/2026): không cấp phép dùng nội dung huấn luyện AI, cấm scraping trên website; dùng ngoài Anh, trừ "
                      "nghiên cứu và học tập cá nhân, cần văn bản cho phép và giấy phép có phí; mọi việc dùng AI trên nội dung qua đơn "
                      "NICE API ⇒ «cấm» với Claude khi chưa có giấy phép",
        "duong_hop_le": "bác sĩ đọc trực tiếp (nghiên cứu, học tập cá nhân); dùng AI cần đơn NICE syndication API hoặc đơn "
                        "international use of NICE content gửi reuseofcontent@nice.org.uk"},
    # Đọc 18/10/2026 trên Chrome của bác sĩ — sáu NXB có bài «consider» trong hàng chờ toàn văn bị phiên uỷ quyền từ chối «chưa kiểm
    # điều khoản»; tiền tố DOI đối chiếu Crossref /prefixes cùng ngày. Bài mang giấy phép CC của CHÍNH bài vẫn đi làn giấy phép
    # (`--nap` khai `giay_phep_cc`, hoặc tầng OA) — khoá «cam» ở đây chỉ chặn nội dung không mang giấy phép mở.
    "Baishideng Publishing Group": {
        "ket_luan": "cam", "doi": ("10.3748/", "10.4240/"), "mien": ("wjgnet.com", "f6publishing.com"),
        "nguon": "https://www.wjgnet.com/bpg/gerinfo/268", "doc_luc": "2026-10-18",
        "trich": "All rights reserved, including rights relating to text and data mining, AI training",
        "loai_nguon": "Terms of Use của wjgnet.com (Last updated: November 20, 2025) + dòng bản quyền chân trang (đọc trên Chrome "
                      "18/10/2026): nội dung chỉ được dùng theo giấy phép CC BY-NC và cho cá nhân phi thương mại; bảo lưu quyền "
                      "TDM, huấn luyện AI và công nghệ tương tự, nội dung OA theo giấy phép của nó; im lặng về công cụ AI đọc–tóm "
                      "tắt ⇒ «không rõ ⇒ xử như cấm»",
        "ngoai_le": "bài mang CC BY-NC 4.0 theo mục «Open-Access Policy of This Article» trên trang bài (gần như mọi bài World J "
                    "Gastroenterol / World J …) đi làn giấy phép — bản PMC của bài cũ có thể chỉ ghi «All rights reserved»",
        "duong_hop_le": "trang Permissions của BPG (wjgnet.com/bpg/gerinfo/207)"},
    "College of Family Physicians of Canada (Canadian Family Physician)": {
        "ket_luan": "cam", "doi": ("10.46747/",), "mien": ("cfp.ca",),
        "nguon": "https://www.cfp.ca/content/terms", "doc_luc": "2026-10-18",
        "trich": "Systematic downloading (by robots or other automatic processes) is prohibited without express written permission",
        "loai_nguon": "Terms of Use của cfp.ca (không ghi ngày; đọc trên Chrome 18/10/2026): CFPC giữ bản quyền; cho xem, tải, in, "
                      "lưu để nghiên cứu, giảng dạy, học tập cá nhân; cấm tải có hệ thống bằng robot, cấm tái bản/sửa/tác phẩm phái "
                      "sinh khi chưa có văn bản cho phép. «CFP AI policy» (hiệu lực 30/10/2025) chỉ dành cho tác giả, phản biện, "
                      "biên tập ⇒ với người đọc dùng công cụ AI: «không rõ ⇒ xử như cấm». Bài CFP thường KHÔNG có DOI ⇒ chỉ khớp theo "
                      "miền; bản trên PMC (không DOI) không khớp khoá này",
        "duong_hop_le": "xin phép bằng văn bản của Canadian Family Physician (cfp.ca/content/permissions)"},
    "Royal College of General Practitioners (BJGP)": {
        "ket_luan": "cam", "doi": ("10.3399/",), "mien": ("bjgp.org", "bjgpopen.org", "rcgp.org.uk"),
        "nguon": "https://bjgp.org/authors/bjgp-editorial-process-and-policies", "doc_luc": "2026-10-18",
        "trich": "You should seek permission to reproduce an article for any other purpose",
        "loai_nguon": "BJGP editorial process & policies, mục Copyright (đọc trên Chrome 18/10/2026): tác giả chuyển bản quyền cho "
                      "BJGP; chỉ cho photo tối đa 25 bản cho mục đích giáo dục, mục đích khác phải xin phép; trang Terms and "
                      "conditions của BJGP trỏ điều khoản RCGP (chỉ là miễn trừ trách nhiệm) và HighWire; không có điều về AI/TDM "
                      "⇒ «không rõ ⇒ xử như cấm»",
        "ngoai_le": "bài BJGP/BJGP Open mang giấy phép CC của CHÍNH bài (mục Open access publication) đi làn giấy phép",
        "duong_hop_le": "nút «Get Permissions» (Copyright Clearance Center) trên trang bài"},
    "NIHR Journals Library": {
        "ket_luan": "cam", "doi": ("10.3310/",), "mien": ("journalslibrary.nihr.ac.uk", "njl-admin.nihr.ac.uk"),
        "nguon": "https://www.journalslibrary.nihr.ac.uk/hta/HTA24270", "doc_luc": "2026-10-18",
        "trich": "This issue may be freely reproduced for the purposes of private research and study",
        "loai_nguon": "Tuyên bố bản quyền in trong CHÍNH báo cáo HTA 24(27), 2020 (© Queen's Printer and Controller of HMSO; đọc "
                      "trên Chrome 18/10/2026): cho tái bản để nghiên cứu, học tập cá nhân và trích vào tạp chí chuyên môn kèm ghi "
                      "nguồn, tái bản thương mại phải xin; trang web không có điều khoản chung cho người đọc; không có điều về AI/TDM "
                      "⇒ «không rõ ⇒ xử như cấm». Unpaywall ghi «cc-by» cho DOI này là SAI — câu CC BY trong bài thuộc tài liệu trích "
                      "lại (đề cương đã công bố), không phải giấy phép của báo cáo",
        "ngoai_le": "báo cáo mà tuyên bố bản quyền của CHÍNH nó ghi giấy phép Creative Commons đi làn giấy phép",
        "duong_hop_le": "xin phép NIHR Journals Library (NETSCC, Southampton) cho tái bản thương mại"},
    "Turkish Journal of Physical Medicine and Rehabilitation": {
        # 10.5606 là tiền tố của Baycinar Tibbi Yayincilik (Crossref) — dùng chung cho nhiều tạp chí ⇒ chỉ khớp tiền tố HẸP của TJPMR.
        "ket_luan": "cam", "doi": ("10.5606/tftrd.",), "mien": ("ftrdergisi.com",),
        "nguon": "https://www.ftrdergisi.com/copyright-and-licensing", "doc_luc": "2026-10-18",
        "trich": "All content published … is protected under copyright laws",
        "loai_nguon": "Trang Copyright and Licensing của ftrdergisi.com (nền tảng Galenos; không ghi ngày; đọc trên Chrome "
                      "18/10/2026): chính sách HIỆN HÀNH cấp phép CC BY-NC 4.0 cho bài được nhận đăng, nhưng bản PMC của bài 2018 "
                      "chỉ ghi «Copyright © 2018, Turkish Society of Physical Medicine and Rehabilitation», không có dòng giấy phép, "
                      "và liên kết PDF cũ trên trang tạp chí đã hỏng ⇒ giấy phép của bài cũ không xác minh được ⇒ «không rõ ⇒ xử như "
                      "cấm»",
        "ngoai_le": "bài mà CHÍNH trang/tệp của bài in dòng giấy phép CC BY-NC đi làn giấy phép",
        "duong_hop_le": "Permission Request Form của Galenos (galenos.com.tr/contact-us/permission-request)"},
    "Medscape (WebMD)": {
        "ket_luan": "cam", "doi": (), "mien": ("medscape.com", "medscape.org"),
        "nguon": "https://www.medscape.com/public/termsofuse", "doc_luc": "2026-10-18",
        "trich": "scripts, bots, spiders, scraper, crawlers, data mining tools or the like",
        "loai_nguon": "Medscape Terms of Use (Last updated: Dec 8, 2020; đọc trên Chrome 18/10/2026): cấm truy cập/tìm kiếm bằng "
                      "script, bot, công cụ khai thác dữ liệu ngoài trình duyệt thông thường; cấm sửa, phân phối, tác phẩm phái sinh "
                      "hay «scrape» nội dung; không có điều về AI ⇒ «không rõ ⇒ xử như cấm». MedGenMed (2005) trên PMC không có DOI "
                      "nên không khớp khoá này — bác sĩ đọc trực tiếp",
        "duong_hop_le": "văn bản cho phép của Medscape/WebMD"},
    # Đọc 27/10/2026 trên Chrome của bác sĩ — bài «Radiology: Cardiothoracic Imaging» (PMID 41410572) của gói Bệnh mạch vành bị
    # `phien_uy_quyen_chrome.py --kiem` từ chối «chưa kiểm điều khoản». Tiền tố 10.1148 đối chiếu Crossref /prefixes cùng ngày.
    "Radiological Society of North America (RSNA)": {
        "ket_luan": "cam", "doi": ("10.1148/",), "mien": ("pubs.rsna.org", "rsna.org"),
        "nguon": "https://www.rsna.org/about/rsna-terms-of-use", "doc_luc": "2026-10-27",
        "trich": "This website and all its contents are intended solely for personal, noncommercial use",
        "loai_nguon": "RSNA Terms of Use (đọc trên Chrome 27/10/2026; pubs.rsna.org/page/termsandconditions trả 404 và trỏ về trang "
                      "này) + trang Permissions and policies của RSNA journals: chỉ cho tải/sao chép để dùng cá nhân, cấm tái bản, "
                      "phân phối, tác phẩm phái sinh; không có điều nào về AI/TDM ⇒ «không rõ ⇒ xử như cấm». Bài Radiology: "
                      "Cardiothoracic Imaging 2026 không mang giấy phép trên Crossref",
        "duong_hop_le": "Copyright Clearance Center (marketplace.copyright.com — liên kết Permissions của pubs.rsna.org)"},
    # Đọc 30/10/2026 trên Chrome của bác sĩ — 4 bài của gói Sleep Psychiatry bị `phien_uy_quyen_chrome.py --kiem` từ chối «chưa kiểm
    # điều khoản». Tiền tố đối chiếu Crossref /prefixes cùng ngày: 10.5664 = AASM, 10.3238 = Deutscher Arzte-Verlag.
    "American Academy of Sleep Medicine (AASM)": {
        "ket_luan": "cam", "doi": ("10.5664/",), "mien": ("aasm.org",),
        "nguon": "https://go.aasm.org/Terms.html", "doc_luc": "2026-10-30",
        "trich": "used in any form in connection with generative artificial intelligence",
        "loai_nguon": "Websites Terms and Conditions of Use (hiệu lực 06/02/2026, đọc trên Chrome 30/10/2026; aasm.org/terms-of-use trả 404, "
                      "liên kết chân trang của aasm.org trỏ về trang này): mục «Artificial Intelligence terms» cấm đưa «AASM IP» vào "
                      "công cụ AI tạo sinh, cấm tác phẩm phái sinh bằng AI khi chưa có văn bản cho phép, AASM có thể ngừng quyền truy "
                      "cập nếu vi phạm; cấm robot và scrape. JCSM nay đăng trên Springer (jcsm.aasm.org chuyển sang "
                      "link.springer.com/journal/44470) nên bài trên link.springer.com mang khoá Springer Nature theo miền; bài vẫn "
                      "© AASM, không giấy phép mở, bản đọc miễn phí ở PMC mang khoá này theo DOI",
        "duong_hop_le": "văn bản cho phép của AASM (điều khoản ghi «express written permission of AASM»)"},
    "Deutscher Ärzte-Verlag (Deutsches Ärzteblatt)": {
        "ket_luan": "cam", "doi": ("10.3238/",), "mien": ("aerzteblatt.de", "aerzteverlag.de"),
        "nguon": "https://www.aerzteblatt.de/impressum", "doc_luc": "2026-10-30",
        "trich": "Nachdruck und Aufnahme in elektronische Datenbanken, auch auszugsweise, nur mit Genehmigung des Verlages",
        "loai_nguon": "Impressum của aerzteblatt.de (đọc 30/10/2026): giữ mọi quyền, đưa vào cơ sở dữ liệu điện tử phải được NXB cho phép; "
                      "không có điều nào về AI/TDM, AGB chỉ nói về đơn hàng và quảng cáo ⇒ «không rõ ⇒ xử như cấm». Bài đọc tự do "
                      "tại di.aerzteblatt.de nhưng © Deutscher Ärzte-Verlag, không giấy phép CC",
        "duong_hop_le": "văn bản cho phép của Deutscher Ärzte-Verlag"},
    # Đọc 30/10/2026 trên Chrome của bác sĩ — guideline ASCO 2020 (PMID 32663120) của gói Đau thần kinh bị
    # `phien_uy_quyen_chrome.py --kiem` từ chối «chưa kiểm điều khoản». Tiền tố 10.1200 đối chiếu Crossref /prefixes cùng ngày.
    "American Society of Clinical Oncology (ASCO)": {
        "ket_luan": "cam", "doi": ("10.1200/",), "mien": ("ascopubs.org", "asco.org"),
        "nguon": "https://www.asco.org/about-asco/legal/terms-use", "doc_luc": "2026-10-30",
        "trich": "to ingest, train, test, analyze, process, copy, distribute, make publicly accessible",
        "loai_nguon": "ASCO Terms of Use (Last updated: September 11, 2025; đọc trên Chrome 30/10/2026; ascopubs.org/terms trả trang "
                      "lỗi): cấm dùng công cụ AI để nạp, phân tích, xử lý nội dung và sinh đầu ra từ nội dung, cấm đưa nội dung vào "
                      "công cụ AI kể cả qua plugin và tiện ích, cấm mọi hình thức khai thác văn bản và dữ liệu; phạm vi nêu rõ ASCO "
                      "Publications gồm Journal of Clinical Oncology và các tạp chí JCO",
        "duong_hop_le": "văn bản cho phép của ASCO (permissions@asco.org)"},
    # Đợt đọc 11/11/2026 — NXB của bài có bản đọc miễn phí mà làn Chrome từ chối vì «chưa kiểm điều khoản» (bác sĩ 11/11: «Kiểm
    # điều khoản»). Đọc trên Chrome của bác sĩ; tiền tố DOI đối chiếu Crossref /prefixes cùng ngày.
    "Bentham Science Publishers": {
        "ket_luan": "cam", "doi": ("10.2174/",), "mien": ("benthamscience.com", "eurekaselect.com"),
        "nguon": "https://www.benthamscience.com/terms-and-conditions", "doc_luc": "2026-11-11",
        "trich": "published content be used for LLM or AI training, ingestion, or any external application",
        "loai_nguon": "Terms and Conditions của Bentham Science (không ghi ngày cập nhật; WebFetch 403, đọc trên Chrome): «Under no "
                      "circumstances…» cấm dùng nội dung để huấn luyện, nạp vào LLM/AI hay mọi ứng dụng bên ngoài; chỉ cho tải để "
                      "dùng cá nhân phi thương mại tạm thời; giữ mọi quyền",
        "duong_hop_le": "giấy phép riêng xin trực tiếp Bentham Science Publishers"},
    "Clinical and Experimental Rheumatology S.A.S.": {
        "ket_luan": "cam", "doi": ("10.55563/",), "mien": ("clinexprheumatol.org",),
        "nguon": "https://www.clinexprheumatol.org/guidelines-visitors.asp", "doc_luc": "2026-11-11",
        "trich": "The use of robots or automated downloading programs is prohibited.",
        "loai_nguon": "Conditions for the use of this site (chân trang clinexprheumatol.org; đọc trên Chrome): mọi tài liệu © Clinical "
                      "and Experimental Rheumatology S.A.S., chỉ sao chép phi lợi nhuận theo luật bản quyền, cấm robot/chương trình "
                      "tải tự động; KHÔNG có điều nào về AI/TDM ⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "văn bản cho phép của Clinical and Experimental Rheumatology (trang Contact Us)"},
    "Academy of Managed Care Pharmacy (AMCP — J Manag Care Spec Pharm)": {
        "ket_luan": "cam", "doi": ("10.18553/",), "mien": ("jmcp.org", "amcp.org"),
        "nguon": "https://www.jmcp.org/about-jmcp/reprints-and-permissions", "doc_luc": "2026-11-11",
        "trich": "may not be reproduced … without prior written permission",
        "loai_nguon": "Trang Reprints and Permissions của JMCP (đọc trên Chrome; jmcp.org không có trang Terms of Use): bài đọc miễn "
                      "phí nhưng KHÔNG mang giấy phép mở, tác giả chuyển bản quyền cho AMCP; chính sách AI chỉ nói về tác giả và "
                      "phản biện viên; KHÔNG có điều về dùng nội dung đã đăng với AI/TDM ⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "văn bản cho phép của AMCP; quyền sao chụp qua Copyright Clearance Center"},
    "American Board of Family Medicine (ABFM — J Am Board Fam Med)": {
        "ket_luan": "cam", "doi": ("10.3122/",), "mien": ("jabfm.org",),
        "nguon": "https://www.jabfm.org/page/permissions", "doc_luc": "2026-11-11",
        "trich": "Reproduced by permission of the American Board of Family Medicine.",
        "loai_nguon": "Trang Reprint and Copyright Permission Requests của jabfm.org (đọc trên Chrome; không có trang Terms of Use): "
                      "bài đọc miễn phí nhưng KHÔNG nêu giấy phép mở, mọi việc tái bản phải xin phép ABFM; KHÔNG có điều về AI/TDM "
                      "⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "văn bản cho phép của ABFM qua thư yêu cầu trên trang Permissions"},
    # Đọc 20/11/2026 trên Chrome của bác sĩ — bài Antimicrob Agents Chemother 2006 (PMID 17005808) là bằng chứng toàn văn duy nhất
    # của một mục «Áp dụng ngay»; tệp Unpaywall cũ không giấy phép mở của nó bị giữ lại khi cách ly (bác sĩ 20/11: «NXB chưa kiểm
    # (ASM) ⇒ đọc trang điều khoản trước»). Tiền tố 10.1128 đối chiếu Crossref /prefixes cùng ngày (member 235).
    "American Society for Microbiology (ASM Journals)": {
        "ket_luan": "cam", "doi": ("10.1128/",), "mien": ("journals.asm.org", "asm.org"),
        "nguon": "https://journals.asm.org/terms", "doc_luc": "2026-11-20",
        "trich": "may store or print single copies of individual articles",
        "loai_nguon": "Terms and Conditions của ASM Journals (đọc trên Chrome 20/11/2026): cá nhân chỉ được lưu/in bản đơn lẻ «solely "
                      "for the user's own use», cấm phân phối, đăng lại, sửa đổi và lưu trữ có hệ thống; trang Non-Commercial TDM "
                      "License (cập nhật 2021) chỉ cấp quyền khai thác văn bản cho nhà nghiên cứu thuộc cơ sở THUÊ BAO theo Site "
                      "License; KHÔNG có điều về AI ⇒ «không rõ ⇒ xử như cấm». Bài cũ có bản đọc miễn phí ở PMC nhưng không thuộc "
                      "tập giấy phép mở",
        "duong_hop_le": "Non-Commercial TDM License qua Site License của cơ sở thuê bao; quyền khác qua Copyright Clearance Center "
                        "(liên kết Request Permissions trên trang bài)"},
    # Đợt 13/12/2026 (bác sĩ: «Giải quyết hết hàng chờ Chrome») — NXB của bài còn «chưa kiểm điều khoản» trong hàng chờ làn Chrome;
    # trang điều khoản đọc trên Chrome của bác sĩ.
    "Clinica Terapeutica (Società Editrice Universo)": {
        "ket_luan": "cam", "doi": ("10.7417/",), "mien": ("clinicaterapeutica.it",),
        "nguon": "https://www.clinicaterapeutica.it/profile-of-the-journal/", "doc_luc": "2026-12-13",
        "trich": "all the articles of the journal will be published in Open Access",
        "loai_nguon": "Trang Profile of the journal (đọc trên Chrome 13/12/2026): từ số đầu 2017 bài đăng Open Access, tải PDF miễn "
                      "phí — nhưng KHÔNG khai giấy phép (không Creative Commons, không điều về TDM/AI), chân trang «Copyright © "
                      "2026 La Clinica Terapeutica» ⇒ đọc miễn phí ≠ giấy phép mở ⇒ «không rõ ⇒ xử như cấm». DOI đăng ký qua mEDRA",
        "duong_hop_le": "xin phép bằng văn bản toà soạn La Clinica Terapeutica"},
    "Il Pensiero Scientifico Editore": {
        "ket_luan": "cam", "doi": ("10.1714/", "10.1701/"), "mien": ("giornaledicardiologia.it", "recentiprogressi.it"),
        "nguon": "https://www.giornaledicardiologia.it/norme-editoriali/", "doc_luc": "2026-12-13",
        "trich": "Nessuna parte del materiale pubblicato potrà essere riprodotta altrove senza permesso scritto",
        "loai_nguon": "Norme editoriali của G Ital Cardiol (đọc trên Chrome 13/12/2026): tác giả chuyển bản quyền cho Il Pensiero "
                      "Scientifico Editore; không phần nào được sao chép nơi khác khi chưa có văn bản cho phép của NXB; không có "
                      "giấy phép mở, không điều về TDM/AI ⇒ «cấm». Tiền tố `10.1714/` là của NXB (nhiều tạp chí) — áp chung, chiều "
                      "chặt hơn nên an toàn; miền chỉ khai miền đã đọc. 14/12/2026: `10.1701/` (Recenti Progressi in Medicina — "
                      "chủ tiền tố là Il Pensiero Scientifico, đo doi.org/api/handles) + recentiprogressi.it: chân trang trang bài "
                      "10.1701/2681.27453 ghi «Riproduzione e diritti riservati», không giấy phép mở",
        "duong_hop_le": "xin phép bằng văn bản Il Pensiero Scientifico Editore"},
    # Đợt 13/12/2026 lượt 2 — trang điều khoản các NXB mà agent nền không đọc được (chặn bot); đọc trên Chrome của bác sĩ sau khi
    # bác sĩ tự qua ô kiểm Cloudflare (JOSPT, thejns).
    "JOSPT, Inc. (J Orthop Sports Phys Ther)": {
        "ket_luan": "cam", "doi": ("10.2519/",), "mien": ("jospt.org",),
        "nguon": "https://www.jospt.org/page/terms", "doc_luc": "2026-12-13",
        "trich": "Content available through the services is for personal noncommercial use",
        "loai_nguon": "Terms of Use của jospt.org (đọc trên Chrome 13/12/2026): nội dung có bản quyền, chỉ dùng cá nhân phi thương "
                      "mại; không có điều về TDM/AI ⇒ «không rõ ⇒ xử như cấm»",
        "duong_hop_le": "trang Permissions của JOSPT (jospt.org/page/permissions)"},
    "Physicians Postgraduate Press (J Clin Psychiatry)": {
        "ket_luan": "cam", "doi": ("10.4088/",), "mien": ("psychiatrist.com",),
        "nguon": "https://www.psychiatrist.com/terms-of-use/", "doc_luc": "2026-12-13",
        "trich": "the work may not be reproduced or transmitted in any form or by any means",
        "loai_nguon": "Terms of Use của psychiatrist.com (đọc trên Chrome 13/12/2026): Physicians Postgraduate Press, Inc. giữ bản "
                      "quyền; cấm sao chép, truyền, phân phối dưới mọi hình thức; không có điều về TDM/AI ⇒ «cấm»",
        "duong_hop_le": "Reprints & Permissions của psychiatrist.com"},
    "Chinese Medical Association Publishing House (Yiigle)": {
        "ket_luan": "cam", "doi": ("10.3760/",), "mien": ("yiigle.com",),
        "nguon": "https://www.yiigle.com/legalStatement", "doc_luc": "2026-12-13",
        "trich": "任何机构及个人未经授权，不得转载、摘编这些期刊的文章",
        "loai_nguon": "Pháp lý (法律声明) của Cơ sở dữ liệu toàn văn tạp chí Hội Y học Trung Hoa (đọc trên Chrome 13/12/2026): Hội Y học "
                      "Trung Hoa và 《中华医学杂志》社 giữ mọi bản quyền của hơn 140 tạp chí; không tổ chức/cá nhân nào được đăng lại, "
                      "trích biên khi chưa được phép; cấm sao chép, phân phát, dựng bản sao trên máy chủ khác ⇒ «cấm»",
        "duong_hop_le": "văn bản cho phép của 《中华医学杂志》社有限责任公司"},
    "JNS Publishing Group (AANS — J Neurosurg)": {
        "ket_luan": "cam", "doi": ("10.3171/",), "mien": ("thejns.org",),
        "nguon": "https://thejns.org/page/permissions", "doc_luc": "2026-12-13",
        "trich": "may not be reproduced, distributed, broadcast, displayed, republished, or transmitted in any form",
        "loai_nguon": "Trang Permissions của thejns.org (đọc trên Chrome 13/12/2026): bản quyền của American Association of "
                      "Neurological Surgeons; cấm sao chép/phân phối dưới mọi hình thức; mục «No Generative AI Training Use» cấm "
                      "dùng nội dung để huấn luyện AI khi chưa có văn bản cho phép ⇒ «cấm» (cấm HUẤN LUYỆN, không phải cấm mọi "
                      "công cụ AI như AUA/EAU — nên không vào MIEN_CAM_AI_RIENG)",
        "duong_hop_le": "văn bản cho phép của JNSPG (trang Permissions)"},
    "Journal of Peking University Health Sciences (Beijing Da Xue Xue Bao Yi Xue Ban)": {
        "ket_luan": "cam", "doi": ("10.19723/",), "mien": (),
        "nguon": "https://europepmc.org/article/PMC/9069046", "doc_luc": "2026-12-13",
        "trich": "Copyright ©2022 Journal of Peking University (Health Sciences). All rights reserved.",
        "loai_nguon": "Dòng bản quyền của bài (PMC9069046, đọc trên Chrome 13/12/2026): «版权所有» + «All rights reserved», không "
                      "giấy phép mở, không điều về TDM/AI ⇒ «không rõ ⇒ xử như cấm». Trang chủ tạp chí không mở được (máy chủ "
                      "chndoi.org/bjmu.edu.cn không phản hồi khi VPN bật) ⇒ CHƯA khai miền — chỉ khớp theo tiền tố DOI",
        "duong_hop_le": "văn bản cho phép của toà soạn 《北京大学学报(医学版)》"},
    # Đợt 14/12/2026 — NXB của 35 ứng viên khoảng trống bị chặn «chưa kiểm điều khoản»/«chưa có DOI» (đọc trên trình duyệt tích
    # hợp; NXB thật tra bằng Crossref works / doi.org API). «Không rõ ⇒ xử như cấm»: chỉ dòng bản quyền, không giấy phép mở, không
    # điều về TDM/AI. KHÔNG có uỷ quyền của bác sĩ ⇒ bảng hàng chờ in «✗ cấm AI — bác sĩ tự đọc». `mien` rỗng khi miền là nền
    # tảng dùng chung (J-STAGE) hoặc chưa đọc được trang của chính NXB; bài không DOI nhận diện qua NXB_THEO_TAP_CHI.
    # `doi_tru` (tuỳ chọn): nhánh của tiền tố KHÔNG thuộc mục (BJHM rời Mark Allen sang IMR Press từ 2025).
    "Mark Allen Group (British Journal of Nursing)": {
        "ket_luan": "cam", "doi": ("10.12968/",), "doi_tru": ("10.12968/hmed.",),
        "mien": ("magonlinelibrary.com", "markallengroup.com"),
        "nguon": "https://www.markallengroup.com/terms-and-conditions", "doc_luc": "2026-12-14",
        "trich": "All Rights are reserved, including those for text and data mining, AI training",
        "loai_nguon": "Terms and conditions của Mark Allen Group (đọc 14/12/2026): bảo lưu mọi quyền, kể cả khai thác văn bản/dữ "
                      "liệu và huấn luyện AI ⇒ «cấm». magonlinelibrary.com chặn bot (403) — chưa đọc trang bài; khai miền theo "
                      "chiều chặt. BJHM (10.12968/hmed.) loại ra — xem NXB_CHUA_RO",
        "duong_hop_le": "văn bản cho phép của Mark Allen Group"},
    "Romanian Society for Ultrasonography in Medicine and Biology (Med Ultrason)": {
        "ket_luan": "cam", "doi": ("10.11152/",), "mien": ("medultrason.ro",),
        "nguon": "https://www.medultrason.ro/medultrason/index.php/medultrason/article/view/4334", "doc_luc": "2026-12-14",
        "trich": "no parts of this publication may be reproduced, stored in a retrieval system",
        "loai_nguon": "Dòng bản quyền trên trang bài 10.11152/mu-4334 của Medical Ultrasonography (đọc 14/12/2026): cấm sao chép, "
                      "lưu vào hệ truy xuất khi chưa được phép; không giấy phép mở, không điều về TDM/AI ⇒ «cấm»",
        "duong_hop_le": "văn bản cho phép của toà soạn Medical Ultrasonography (SRUMB)"},
    "Human Kinetics": {
        "ket_luan": "cam", "doi": ("10.1123/",), "mien": ("humankinetics.com",),
        "nguon": "https://journals.humankinetics.com/page/terms-and-conditions", "doc_luc": "2026-12-14",
        "trich": "the reproduction or utilization of this work in any form or by any electronic",
        "loai_nguon": "Terms and conditions của journals.humankinetics.com (đọc 14/12/2026): cấm sao chép/sử dụng dưới mọi hình thức "
                      "điện tử khi chưa có văn bản cho phép; không điều về TDM/AI ⇒ «cấm»",
        "duong_hop_le": "văn bản cho phép của Human Kinetics (Permissions)"},
    "Japan Endocrine Society (Endocr J — J-STAGE)": {
        "ket_luan": "cam", "doi": ("10.1507/",), "mien": (),
        "nguon": "https://www.jstage.jst.go.jp/static/pages/TermsAndPolicies/ForIndividuals/-char/en", "doc_luc": "2026-12-14",
        "trich": "the approval of the copyright holders is required for reprinting, duplication",
        "loai_nguon": "Terms of Use (cá nhân) của J-STAGE + trang bài endocrj 68/7 EJ20-0808 (đọc 14/12/2026): bài chỉ mang dòng "
                      "bản quyền của hội, không giấy phép CC; J-STAGE đòi chủ bản quyền cho phép khi sao chép ⇒ «không rõ ⇒ xử như "
                      "cấm». J-STAGE là nền tảng dùng chung (mỗi tạp chí/bài một giấy phép) ⇒ KHÔNG khai miền, chỉ khớp tiền tố DOI",
        "duong_hop_le": "văn bản cho phép của Japan Endocrine Society"},
    "Japanese Society of Allergology (Arerugi — J-STAGE)": {
        "ket_luan": "cam", "doi": ("10.15036/",), "mien": (),
        "nguon": "https://www.jstage.jst.go.jp/article/arerugi/74/5/74_290/_article/-char/ja/", "doc_luc": "2026-12-14",
        "trich": "© 2025 日本アレルギー学会",
        "loai_nguon": "Trang bài 10.15036/arerugi.74.290 trên J-STAGE (đọc 14/12/2026): chỉ dòng bản quyền của Hội Dị ứng Nhật, "
                      "không giấy phép CC, không điều về TDM/AI ⇒ «không rõ ⇒ xử như cấm». Nền tảng dùng chung ⇒ KHÔNG khai miền",
        "duong_hop_le": "văn bản cho phép của 日本アレルギー学会"},
    "China Journal of Chinese Materia Medica (CNKI)": {
        "ket_luan": "cam", "doi": ("10.19540/",), "mien": ("cnki.net",),
        "nguon": "https://o.oversea.cnki.net/Register/en/UserAgreement.html", "doc_luc": "2026-12-14",
        "trich": "or conduct text mining (TDM) in any form",
        "loai_nguon": "User Agreement của CNKI (bản tiếng Anh, đọc 14/12/2026): cấm khai thác văn bản (TDM) dưới mọi hình thức ⇒ "
                      "«cấm». DOI 10.19540/j.cnki.cjcmm.* (中国中药杂志) phân giải qua link.cnki.net (trang lỗi chứng chỉ khi đọc); "
                      "tiền tố áp chung, chiều chặt hơn nên an toàn",
        "duong_hop_le": "văn bản cho phép của CNKI / toà soạn 中国中药杂志"},
    "Aerzteverlag medinfo AG (Praxis)": {
        "ket_luan": "cam", "doi": ("10.23785/",), "mien": ("medinfo-verlag.ch",),
        "nguon": "https://www.medinfo-verlag.ch/verlag/agb/", "doc_luc": "2026-12-14",
        "trich": "Einspeicherung und Verarbeitung in elektronischen Systemen",
        "loai_nguon": "AGB của Aerzteverlag medinfo (đọc 14/12/2026): lưu và xử lý nội dung trong hệ điện tử cần NXB cho phép; "
                      "không giấy phép mở, không điều về TDM/AI ⇒ «cấm». DOI 10.23785/PRAXIS.* đăng ký qua mEDRA",
        "duong_hop_le": "văn bản cho phép của Aerzteverlag medinfo AG"},
    "Health Quality Ontario (Ont Health Technol Assess Ser)": {
        "ket_luan": "cam", "doi": (), "mien": (),
        "nguon": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11423898/", "doc_luc": "2026-12-14",
        "trich": "Copyright © King's Printer for Ontario, 2024",
        "loai_nguon": "Dòng bản quyền của bài (PMC11423898 qua PMC OAI 14/12/2026; bài dashboard PMID 34055111 = PMC8129636 ghi "
                      "«Queen's Printer for Ontario, 2021»): bản quyền Chính phủ Ontario, không giấy phép CC ⇒ «không rõ ⇒ xử như "
                      "cấm». Trang ontariohealth.ca/terms-of-use trả 403 — CHƯA ĐỌC nên không khai miền. Bài không DOI ⇒ nhận "
                      "diện qua NXB_THEO_TAP_CHI",
        "duong_hop_le": "văn bản cho phép của Ontario Health"},
    "Società Italiana di Nefrologia (G Ital Nefrol)": {
        "ket_luan": "cam", "doi": (), "mien": ("giornaleitalianodinefrologia.it",),
        "nguon": "https://giornaleitalianodinefrologia.it/il-giornale/", "doc_luc": "2026-12-14",
        "trich": "© 2013-2025 Società Italiana di Nefrologia",
        "loai_nguon": "Chân trang website Giornale Italiano di Nefrologia (đọc 14/12/2026): bản quyền của hội, không giấy phép CC, "
                      "không điều về TDM/AI ⇒ «không rõ ⇒ xử như cấm». Bài trong hàng chờ không DOI ⇒ NXB_THEO_TAP_CHI",
        "duong_hop_le": "văn bản cho phép của Società Italiana di Nefrologia"},
    "Revue Médicale de Liège (Université de Liège)": {
        "ket_luan": "cam", "doi": (), "mien": ("rmlg.uliege.be",),
        "nguon": "https://rmlg.uliege.be/", "doc_luc": "2026-12-14",
        "trich": "Articles réservés aux abonnés et aux étudiants de la faculté de médecine",
        "loai_nguon": "Trang chủ Revue Médicale de Liège (đọc 14/12/2026): bài dành cho người đặt mua và sinh viên khoa y, không "
                      "giấy phép mở, không điều về TDM/AI ⇒ «không rõ ⇒ xử như cấm». Bài không DOI ⇒ NXB_THEO_TAP_CHI",
        "duong_hop_le": "văn bản cho phép của Revue Médicale de Liège"},
    "InnoVision Professional Media (Altern Ther Health Med)": {
        "ket_luan": "cam", "doi": (), "mien": ("alternative-therapies.com",),
        "nguon": "https://alternative-therapies.com/terms-and-conditions-of-use/", "doc_luc": "2026-12-14",
        "trich": "download a single copy of such material for your personal, non-commercial use",
        "loai_nguon": "Terms and conditions of use của alternative-therapies.com (đọc 14/12/2026): chỉ tải MỘT bản cho dùng cá nhân "
                      "phi thương mại; không giấy phép mở, không điều về TDM/AI ⇒ «cấm». Bài không DOI ⇒ NXB_THEO_TAP_CHI",
        "duong_hop_le": "văn bản cho phép của InnoVision Professional Media"},
}
# GIẤY PHÉP MỞ KHAI Ở CẤP NXB (18/10/2026 — bác sĩ: «Sửa cổng để chấp nhận giấy phép CC khai ở cấp NXB khi đã đọc trang điều
# khoản»). Bảng RIÊNG, KHÔNG gộp vào DIEU_KHOAN_NXB: bảng đó cố ý chỉ nhận «cấm» (mục khác sẽ miễn khai điều khoản cho mọi bài ở
# `--nap`). CHỈ tầng 2 Unpaywall (`gom_toan_van_dashboard.quyet_dinh_unpaywall`) dùng, khi Unpaywall KHÔNG ghi giấy phép cho bản
# OA: nhận khi URL bản OA nằm trên MIỀN CỦA CHÍNH NXB — không theo tiền tố DOI (10.1532 của The Heart Surgery Forum đăng ký cho
# Carden Jennings Publishing trên Crossref; IMR Press chỉ lưu hộ bài cũ). `giay_phep` liệt kê MỌI giấy phép áp cho nội dung trên
# miền đó, theo từ vựng `license` của Unpaywall; tất cả phải là giấy phép mở thì mục mới có hiệu lực. CHỈ ghi điều ĐÃ ĐỌC (nguồn +
# ngày + trích ≤ 15 từ). 14/12/2026 thêm hai trường tuỳ chọn: `doi` — tiền tố DOI CHỈ để NHẬN DIỆN NXB của bài khi URL hàng chờ là
# doi.org (`nxb_giay_phep_mo_theo_doi`); giấy phép vẫn CHỈ áp khi URL trang khớp miền/đường dẫn (`giay_phep_mo_cap_nxb`);
# `tru_duong_dan` — tiền tố đường dẫn trên miền KHÔNG thuộc câu khai (IMR Press lưu hộ BJHM mà bài cũ có thể là thuê bao).
GIAY_PHEP_MO_CAP_NXB: dict[str, dict] = {
    "IMR Press": {
        "mien": ("imrpress.com",), "tru_duong_dan": ("/journal/BJHM/",),
        "giay_phep": ("cc-by", "cc-by-nc"),
        "nguon": "https://www.imrpress.com/page/copyright-license", "doc_luc": "2026-10-18",
        "trich": "Authors grant IMR Press a license (Creative Commons Attribution License 4.0)",
        "ghi_chu": "Bài IMR Press xuất bản: CC BY 4.0 (trang Copyright & License, cập nhật 24/12/2025). The Heart Surgery Forum do "
                   "IMR Press xuất bản từ tập 28 số 8 (2025); bài cũ hơn do NXB trước đăng theo CC BY-NC, IMR Press lưu hộ trên "
                   "imrpress.com (ghi trên trang bài 10.1532/hsf.3547, đọc 18/10/2026) — cả hai đều là giấy phép mở. 14/12/2026: "
                   "LOẠI /journal/BJHM/ — trang British Journal of Hospital Medicine trên imrpress.com ghi bài cũ của NXB trước "
                   "đăng theo CC BY-NC HOẶC thuê bao ⇒ câu khai cấp NXB không phủ (xem NXB_CHUA_RO)."},
    # Đợt đọc 11/11/2026 — NXB mà toàn bộ nội dung trên miền của mình mang giấy phép mở (đọc trên Chrome của bác sĩ).
    "Psychiatria Polska (KRW PTP)": {
        "mien": ("psychiatriapolska.pl",),
        "giay_phep": ("cc-by",),
        "nguon": "https://www.psychiatriapolska.pl/For-Authors,1777.html", "doc_luc": "2026-11-11",
        "trich": "Their availability is regulated by Creative Commons CC-BY license",
        "ghi_chu": "Câu khai nằm trong Guide for Authors của tạp chí (trang chủ/About không có điều khoản sử dụng); bài đăng Open "
                   "Access tại psychiatriapolska.pl. NXB: Komitet Redakcyjno-Wydawniczy Polskiego Towarzystwa Psychiatrycznego."},
    "Hong Kong Academy of Medicine Press (East Asian Arch Psychiatry)": {
        "mien": ("easap.asia",),
        "giay_phep": ("cc-by-nc-nd",),
        "nguon": "https://www.easap.asia/", "doc_luc": "2026-11-11",
        "trich": "content on this site is licensed under a Creative Commons Attribution-NonCommercial-NoDerivatives 4.0",
        "ghi_chu": "Mục «Licencing Policy» trên trang chủ easap.asia («Except where otherwise noted…»). Tiền tố 10.12809 còn dùng cho "
                   "Hong Kong Medical Journal (hkmj.org) — KHÔNG suy rộng sang miền đó."},
    "e-Century Publishing Corporation": {
        "mien": ("e-century.us", "ajtr.org"),
        "giay_phep": ("cc-by-nc",),
        "nguon": "https://e-century.us/web/information_for_authors.php", "doc_luc": "2026-11-11",
        "trich": "the copyright will be released by the publisher under the Creative Commons Attribution Non-Commercial License",
        "ghi_chu": "Trang Information for Authors chung cho mọi tạp chí của NXB + trang e-century.us/web «All journals listed on this "
                   "page are open access». Câu giấy phép không ghi phiên bản CC BY-NC. www.ajtr.org chuyển hướng về e-century.us."},
    # Đợt 13/12/2026 — hàng chờ làn Chrome (đọc trên Chrome của bác sĩ). `duong_dan` (tuỳ chọn): câu khai chỉ phủ một PHẦN miền ⇒
    # URL phải nằm dưới một tiền tố đường dẫn đã khai (đã chuẩn hoá «..»), không thì không khớp.
    "CDC (MMWR Series)": {
        "mien": ("cdc.gov",), "duong_dan": ("/mmwr/",),
        "giay_phep": ("public-domain",),
        "nguon": "https://www.cdc.gov/mmwr/about.html", "doc_luc": "2026-12-13",
        "trich": "All material in the MMWR Series is in the public domain",
        "ghi_chu": "Câu khai chỉ phủ «MMWR Series» — các trang khác của cdc.gov có thể chứa tài liệu bên thứ ba (doctrine 11/11/2026 "
                   "để MMWR ngoài bảng vì miền rộng hơn câu khai) ⇒ khớp cdc.gov KÈM tiền tố đường dẫn /mmwr/. DOI 10.15585/mmwr.*"},
    "Verduci Editore (Eur Rev Med Pharmacol Sci)": {
        "mien": ("europeanreview.org",), "doi": ("10.26355/",),
        "giay_phep": ("cc-by-nc-sa", "cc-by-nc-nd"),
        "nguon": "https://www.europeanreview.org/journal-policies-coi-and-licensing", "doc_luc": "2026-12-13",
        "trich": "the Publisher releases all articles under a Creative Commons Attribution-NonCommercial-ShareAlike 4.0",
        "ghi_chu": "Trang Journal Policies, COI and Licensing: bài từ 01/2025 mang CC BY-NC-SA 4.0; bài trước 01/2025 giữ CC BY-NC-ND "
                   "(cùng trang). Bài trên europeanreview.org thường không có DOI trong PubMed (DOI 10.26355 qua mEDRA)."},
    "World Health Organization (WHO)": {
        "mien": ("who.int",),
        "giay_phep": ("cc-by-nc-sa",),
        "nguon": "https://www.who.int/about/policies/publishing/copyright", "doc_luc": "2026-12-13",
        "trich": "WHO’s open access applies to: all publications published by WHO CC BY-NC-SA 3.0 IGO",
        "ghi_chu": "Ấn phẩm WHO trên who.int (gồm iris.who.int): CC BY-NC-SA 3.0 IGO, không cần xin phép. Bản lưu ở NCBI Bookshelf/"
                   "Europe PMC KHÔNG khớp (khớp theo miền) — mở bản trên who.int. Nội dung bên thứ ba có ghi chú riêng thì theo "
                   "ghi chú đó."},
    "ASIPP (Pain Physician)": {
        "mien": ("painphysicianjournal.com",), "doi": ("10.36076/",),
        "giay_phep": ("cc-by-nc",),
        "nguon": "https://www.painphysicianjournal.com/journals/about", "doc_luc": "2026-12-13",
        "trich": "We operate under a Creative Commons license (CC-BY-NC)",
        "ghi_chu": "Open Access Statement trên trang About/Copyright của Pain Physician (American Society of Interventional Pain "
                   "Physicians). DOI 10.36076; doi.org chuyển thẳng tới PDF trên painphysicianjournal.com."},
    "College of Physicians and Surgeons Pakistan (JCPSP)": {
        "mien": ("jcpsp.pk",),
        "giay_phep": ("cc-by-nc-nd",),
        "nguon": "https://jcpsp.pk/policy.php", "doc_luc": "2026-12-13",
        "trich": "licensing rights with creative commons (CC BY-NC-ND 4.0), with appropriate attribution to JCPSP",
        "ghi_chu": "Open Access Policy của JCPSP: mọi bài toàn văn mở theo CC BY-NC-ND 4.0, ghi nguồn JCPSP; đăng lại cho bên thứ "
                   "ba cần JCPSP cho phép. DOI 10.29271."},
    # Lượt 3 cùng ngày — câu khai ở cấp TẠP CHÍ trên nền tảng dùng chung (reference-global.com của Paradigm lưu nhiều tạp chí của
    # nhiều NXB, mỗi tạp chí một giấy phép) ⇒ khớp miền KÈM tiền tố đường dẫn của riêng tạp chí. Tiền tố DOI 10.2478 dùng chung cho
    # mọi tạp chí trên Sciendo/Paradigm (gồm cả tạp chí của De Gruyter) — KHÔNG suy rộng ra cả tiền tố hay cả miền.
    "N.G. Lupu Internal Medicine Foundation (Rom J Intern Med)": {
        "mien": ("reference-global.com",),
        "duong_dan": ("/journal/rjim", "/article/10.2478/rjim-*", "/download/article/10.2478/rjim-*"),
        "giay_phep": ("cc-by-nc-nd",),
        "nguon": "https://reference-global.com/journal/RJIM", "doc_luc": "2026-12-13",
        "trich": "This work is licensed under the Creative Commons Attribution-NonCommercial-NoDerivatives 3.0 License.",
        "ghi_chu": "Trang tạp chí Romanian Journal of Internal Medicine trên reference-global.com (Paradigm) ghi «Open Access» kèm "
                   "liên kết giấy phép CC BY-NC-ND 3.0 ở đầu trang; câu trích ở trang bài 10.2478/rjim-2024-0029 (NXB in trên bài: "
                   "N.G. Lupu Internal Medicine Foundation). DOI 10.2478/rjim-* phân giải sang reference-global.com (trước đây "
                   "sciendo.com — miền đó CHƯA đọc nên không khai). Máy tải thẳng bị 403 ⇒ đi làn Chrome."},
    # Đợt 14/12/2026 — ứng viên khoảng trống bị chặn «chưa kiểm điều khoản» (đọc trên trình duyệt tích hợp).
    "AME Publishing Company (Ann Palliat Med)": {
        "mien": ("apm.amegroups.org", "apm.amegroups.com"), "doi": ("10.21037/apm-",),
        "giay_phep": ("cc-by-nc-nd",),
        "nguon": "https://apm.amegroups.org/article/view/78289/html", "doc_luc": "2026-12-14",
        "trich": "For all open access content, the Creative Commons licensing terms apply",
        "ghi_chu": "Open Access Statement trên trang bài 10.21037/apm-21-1564 của Annals of Palliative Medicine: CC BY-NC-ND 4.0. "
                   "Chỉ khai miền con của TẠP CHÍ này — tiền tố 10.21037 dùng cho mọi tạp chí AME, không suy rộng."},
    "PAGEPress (Arch Ital Urol Androl)": {
        "mien": ("pagepressjournals.org",), "duong_dan": ("/aiua/",), "doi": ("10.4081/aiua.",),
        "giay_phep": ("cc-by-nc",),
        "nguon": "https://www.pagepressjournals.org/aiua/about/submissions", "doc_luc": "2026-12-14",
        "trich": "PAGEPress has chosen to apply the Creative Commons Attribution NonCommercial 4.0",
        "ghi_chu": "Mục Copyright Notice của Archivio Italiano di Urologia e Andrologia (CC BY-NC 4.0). pagepressjournals.org lưu "
                   "nhiều tạp chí ⇒ khớp miền KÈM đường dẫn /aiua/ của riêng tạp chí này."},
    "IBEPEGE (Arq Gastroenterol — SciELO)": {
        "mien": ("scielo.br",), "duong_dan": ("/j/ag/", "/journal/ag/"), "doi": ("10.1590/s0004-2803",),
        "giay_phep": ("cc-by", "cc-by-nc"),
        "nguon": "https://www.scielo.br/journal/ag/about/", "doc_luc": "2026-12-14",
        "trich": "O periódico adota a Licença Creative Commons CC-BY 4.0",
        "ghi_chu": "Trang About của Arquivos de Gastroenterologia trên SciELO Brasil: CC BY 4.0; Crossref ghi CC BY-NC cho bài "
                   "10.1590/S0004-2803.24612023-154 (trước khi đổi giấy phép) — cả hai đều mở. scielo.br lưu hàng trăm tạp chí ⇒ "
                   "khớp KÈM đường dẫn của riêng tạp chí; tiền tố 10.1590 dùng chung cho SciELO ⇒ nhận diện bằng nhánh S0004-2803."},
    "Kare Publishing (Ulus Travma Acil Cerrahi Derg)": {
        "mien": ("tjtes.org",), "doi": ("10.5505/tjtes.",),
        "giay_phep": ("cc-by-nc",),
        "nguon": "https://www.tjtes.org/policies", "doc_luc": "2026-12-14",
        "trich": "all content is freely available",
        "ghi_chu": "Trang Policies của Turkish Journal of Trauma & Emergency Surgery: nội dung mở, giấy phép CC BY-NC 4.0 cấp tạp "
                   "chí; trang bài năm 2015 (10.5505/tjtes.2015.05995) không ghi giấy phép riêng. tjtes.org là site riêng của tạp "
                   "chí. DOI phân giải sang journalagent.com/travma/ — xem mục kế."},
    "Kare Publishing (Ulus Travma Acil Cerrahi Derg — bản journalagent.com)": {
        "mien": ("journalagent.com",), "duong_dan": ("/travma/",),
        "giay_phep": ("cc-by-nc",),
        "nguon": "https://www.tjtes.org/policies", "doc_luc": "2026-12-14",
        "trich": "all content is freely available",
        "ghi_chu": "Cùng câu khai của tjtes.org cho bản PDF của tạp chí trên nền journalagent.com (doi.org/10.5505/tjtes.2015.05995 "
                   "chuyển tới journalagent.com/travma/pdfs/…). journalagent.com lưu nhiều tạp chí ⇒ khớp KÈM đường dẫn /travma/."},
}
# NXB của bài KHÔNG có DOI — nhận diện theo TÊN TẠP CHÍ (viết tắt NLM, trường `tap_chi` của ứng viên khoảng trống; trường `source`
# của mục dashboard). Mỗi mục trỏ một khoá của DIEU_KHOAN_NXB / TDM_CHO_PHEP_LUU / GIAY_PHEP_MO_CAP_NXB, kèm căn cứ ánh xạ. CHỈ
# dùng khi bài không có DOI (`phien_uy_quyen_chrome.nxb_cua_lan`) — DOI luôn thắng. So sau khi chuẩn hoá (bỏ dấu, chữ thường, dấu
# câu thành khoảng trắng): bằng nhau, hoặc tên tạp chí là một CỤM TỪ TRỌN trong chuỗi nguồn dài hơn.
NXB_THEO_TAP_CHI: dict[str, dict] = {
    "BMJ Clin Evid": {"nxb": "BMJ Publishing Group",
                      "can_cu": "PMC OAI của PMC3275153 và PMC4711893 (14/12/2026): «© BMJ Publishing Group Ltd», không giấy phép "
                                "CC; tạp chí đã ngừng, toàn văn chỉ còn trên PMC"},
    "Pain Physician": {"nxb": "ASIPP (Pain Physician)",
                       "can_cu": "tạp chí của American Society of Interventional Pain Physicians; bài trong PubMed thường không DOI"},
    "Ont Health Technol Assess Ser": {"nxb": "Health Quality Ontario (Ont Health Technol Assess Ser)",
                                      "can_cu": "PMC OAI PMC11423898 · PMC8129636 (14/12/2026): bản quyền Printer for Ontario"},
    "G Ital Nefrol": {"nxb": "Società Italiana di Nefrologia (G Ital Nefrol)",
                      "can_cu": "giornaleitalianodinefrologia.it — tạp chí của Società Italiana di Nefrologia (14/12/2026)"},
    "Rev Med Liege": {"nxb": "Revue Médicale de Liège (Université de Liège)",
                      "can_cu": "rmlg.uliege.be — tạp chí của khoa y Université de Liège (14/12/2026)"},
    "Altern Ther Health Med": {"nxb": "InnoVision Professional Media (Altern Ther Health Med)",
                               "can_cu": "alternative-therapies.com/about-us — InnoVision Professional Media (14/12/2026)"},
    "Eur Rev Med Pharmacol Sci": {"nxb": "Verduci Editore (Eur Rev Med Pharmacol Sci)",
                                  "can_cu": "europeanreview.org — Verduci Editore; DOI 10.26355 qua mEDRA thường vắng trong PubMed"},
}
# NXB CHƯA RÕ ĐIỀU KHOẢN — đã thử đọc mà không kết luận được (trang chặn bot, câu khai không phủ bài). KHÔNG phải «cấm» (không vào
# DIEU_KHOAN_NXB — mục ở đó miễn khai `dieu_khoan` cho bài ở `--nap`), KHÔNG phải giấy phép mở: bài giữ ✗ kèm LÝ DO trong hàng
# chờ thay cho «NXB chưa có trong bảng điều khoản» vô danh. Đọc được điều khoản thì dời mục sang bảng đúng qua PR.
NXB_CHUA_RO: dict[str, dict] = {
    "Royal Society of Chemistry (RSC)": {
        "doi": ("10.1039/",), "thu_luc": "2026-12-14",
        "da_thu": ("https://www.rsc.org/policies-information/terms-and-conditions/", "https://pubs.rsc.org/en/content/termsofuse",
                   "https://www.rsc.org/journals-books-databases/librarians-information/products-prices/text-and-data-mining/"),
        "ly_do": "trang điều khoản rsc.org/pubs.rsc.org trả 403 (Cloudflare) cho trình duyệt tích hợp và WebFetch — chưa đọc được; "
                 "bác sĩ mở trên Chrome rồi đọc lại"},
    "British Journal of Hospital Medicine (BJHM)": {
        "doi": ("10.12968/hmed.",), "thu_luc": "2026-12-14",
        "da_thu": ("https://www.imrpress.com/journal/BJHM", "https://www.imrpress.com/journal/BJHM/86/7/10.12968/hmed.2024.0716"),
        "ly_do": "tạp chí chuyển từ Mark Allen sang IMR Press từ 2025; trang BJHM trên imrpress.com ghi bài cũ đăng theo CC BY-NC "
                 "HOẶC thuê bao, không nói bài nào ⇒ không áp giấy phép mở cấp NXB của IMR Press"},
}
# NXB mà CHÍNH điều khoản cho phép LƯU bản sao để khai thác văn bản và dữ liệu (TDM) phi thương mại (12/11/2026 — bác sĩ ra lệnh
# trong chat: «Thêm Cambridge vào làn Chrome»). Bảng RIÊNG thứ ba, KHÔNG gộp vào DIEU_KHOAN_NXB (bảng đó cố ý chỉ nhận «cấm»: mục
# khác sẽ miễn khai `dieu_khoan` cho mọi bài ở `--nap`) và KHÔNG gộp vào GIAY_PHEP_MO_CAP_NXB (nội dung ở đây KHÔNG mang giấy phép
# mở — chỉ là quyền TDM CÓ ĐIỀU KIỆN với nội dung bác sĩ truy cập hợp pháp). CHỈ phiên lưu bản sao dùng
# (`phien_uy_quyen_chrome.nxb_duoc_luu` / `kiem`): NXB vào phạm vi phiên mà KHÔNG cần uỷ quyền đọc của bác sĩ (chính NXB cho phép),
# vẫn cần lời mở phiên + trần/nhịp; TRANG phải nằm trên MIỀN của chính NXB (`mien`) — DOI chỉ cho biết NXB của bài, không cho biết
# điều khoản của bản lưu ở kho/miền khác. `--nap` và `nxb_cua` KHÔNG đọc bảng này (hồ sơ trích xuất vẫn tự khai `dieu_khoan`).
# `dieu_kien` là điều kiện của chính điều khoản — người dùng bản lưu phải giữ đúng. CHỈ ghi điều ĐÃ ĐỌC (nguồn + ngày + trích ≤ 15 từ).
TDM_CHO_PHEP_LUU: dict[str, dict] = {
    "Cambridge University Press": {
        # 10.1017/ — Crossref works ghi publisher «Cambridge University Press (CUP)» (member 56; 10.1017/S0033291721001549, đối
        # chiếu 12/11/2026). 10.1192/ — Crossref ghi publisher «Royal College of Psychiatrists» (member 170) NHƯNG content-domain
        # cambridge.org và dòng bản quyền «Published by Cambridge University Press on behalf of Royal College of Psychiatrists»
        # (10.1192/bjp.2026.10651, cùng ngày): bài BJP đọc trên Cambridge Core chịu cùng Terms of use; bản ở miền khác KHÔNG hưởng.
        "doi": ("10.1017/", "10.1192/"),
        "mien": ("cambridge.org",),
        "nguon": "https://www.cambridge.org/core/legal-notices/terms", "doc_luc": "2026-11-12",
        "trich": "You may download, extract, store and index Content to which you have lawful access",
        "loai_nguon": "Terms of use của Cambridge Core («Last Updated: March 2025»), mục «Machine Analysis (Text and Data Mining)» — "
                      "đọc trên Chrome của bác sĩ 12/11/2026. Danh sách điều cấm của cùng trang có «Create a database … by "
                      "downloading and storing any Content», nhưng mục TDM cho phép RÕ tải, trích, lưu, đánh chỉ mục để TDM "
                      "phi thương mại ⇒ không phải «cấm», cũng không phải giấy phép mở",
        "dieu_kien": (
            "chỉ mục đích PHI THƯƠNG MẠI",
            "chỉ nội dung bác sĩ truy cập HỢP PHÁP — trang tường phí («Access options») ⇒ không lưu",
            "dùng kết quả TDM phải kèm liên kết về bài gốc trên cambridge.org (dấu phiên `url:` đầu tệp _CHR và nhật ký phiên giữ URL)",
            "xoá bản lưu cục bộ khi dự án nghiên cứu kết thúc",
            "Cambridge theo dõi việc tải và có quyền đặt giới hạn ⇒ giữ trần bài/miền và nhịp của phiên, không tải hàng loạt",
        ),
        "quyet_dinh": "«Thêm Cambridge vào làn Chrome» (bác sĩ, chat 12/11/2026)"},
    "De Gruyter Brill (Walter de Gruyter GmbH)": {
        # 10.1515/ — Crossref ghi publisher «Walter de Gruyter GmbH»; doi.org phân giải sang www.degruyterbrill.com (đo trên Chrome
        # 13/12/2026, 10.1515/dx-2024-0113). Tiền tố 10.2478/ (Sciendo/Paradigm, nền tảng dùng chung) KHÔNG thuộc mục này.
        "doi": ("10.1515/",),
        "mien": ("degruyterbrill.com",),
        "nguon": "https://www.degruyterbrill.com/publishing/terms-conditions", "doc_luc": "2026-12-13",
        "trich": "German Copyright Act (UrhG) is only permitted for non-commercial purposes.",
        "loai_nguon": "General Terms and Conditions của De Gruyter Brill, mục 7.6 «Restrictions of use for contents and De Gruyter "
                      "Online» — đọc trên Chrome của bác sĩ 13/12/2026 sau khi bác sĩ tự qua ô AWS WAF. 7.6.12: TDM theo § 44b "
                      "UrhG chỉ được phép với mục đích phi thương mại, TDM thương mại dành riêng cho De Gruyter; 7.6.10 cấm lưu "
                      "vĩnh viễn TRỪ khi qua chức năng do De Gruyter cung cấp; 7.6.9 cấm đưa nội dung cho bên thứ ba/lên mạng. "
                      "Siêu dữ liệu dcterms.rights của bài cũng chỉ bảo lưu TDM THƯƠNG MẠI. Không có điều về AI (đã tìm "
                      "«artificial», «machine learning») ⇒ không phải «cấm», cũng không phải giấy phép mở",
        "dieu_kien": (
            "chỉ mục đích PHI THƯƠNG MẠI (7.6.12)",
            "chỉ nội dung bác sĩ truy cập HỢP PHÁP — trang đòi đăng nhập hay mua bài ⇒ không lưu",
            "chỉ lưu bản do chức năng của De Gruyter cung cấp — trang HTML đang hiện, nút «Download Article (PDF)» (7.6.10)",
            "không đưa bản lưu cho bên thứ ba hay lên mạng (7.6.9)",
            "không tải hàng loạt ⇒ giữ trần bài/miền và nhịp của phiên",
        ),
        "quyet_dinh": "«Giải quyết hết hàng chờ Chrome» (bác sĩ, chat 13/12/2026 — hàng chờ có bài De Gruyter PMID 39422050); "
                      "bác sĩ tự qua ô xác minh của degruyterbrill.com rồi báo «Xong» (13/12/2026)"},
}
# Tiêu đề guideline của ESC (cả guideline đồng chủ trì «ESC/EAS…», «ESC/ERS…») — xem mục ESC ở trên.
_TIEU_DE_ESC_GUIDELINE = re.compile(r"\bESC(?:/[A-Z][A-Za-z]*)*\b[^.\n]{0,40}\bGuidelines?\b")
_KET_LUAN_DIEU_KHOAN_NHAN = {"cho_phep", "giay_phep_cc"}

# BÁC SĨ UỶ QUYỀN MÁY ĐỌC (03/10/2026 — bác sĩ quyết trong chat: «Vậy hãy chỉnh sửa lại để máy đọc toàn văn và tóm tắt cho tôi»).
# Bác sĩ là chủ hệ thống có thể quyết cho Claude đọc toàn văn bài của một NXB «cam» mà bác sĩ CÓ quyền truy cập (qua Chrome của
# bác sĩ). Điều khoản của NXB KHÔNG đổi — Elsevier chỉ cho dùng Content với AI khi có giấy phép/thuê bao/sự cho phép; đây là
# QUYẾT ĐỊNH và TRÁCH NHIỆM của bác sĩ, KHÔNG phải «NXB cho phép». Tệp quyết định nằm NGOÀI git (dữ liệu của bác sĩ); công cụ chỉ
# ghi nó qua `--ghi-uy-quyen … --ghi` bằng ĐÚNG lời bác sĩ. Tệp vắng/hỏng/hết hạn ⇒ KHÔNG có uỷ quyền (fail-closed).
TEN_TEP_UY_QUYEN = "dieu-khoan-bac-si-uy-quyen.json"
KET_LUAN_UY_QUYEN = "bac_si_uy_quyen"   # CHỈ nhận ở nhánh NXB «cam» có uỷ quyền — NXB chưa kiểm vẫn chỉ cho_phep | giay_phep_cc
CAN_CU_UY_QUYEN_MIN = 10
DONG_QUYET_DINH = ("Đọc theo QUYẾT ĐỊNH của bác sĩ ngày {ngay} (điều khoản {nxb} chỉ cho dùng với AI khi có giấy phép/thuê bao/"
                   "sự cho phép — trách nhiệm điều khoản thuộc bác sĩ).")
_ABOUT_UY_QUYEN = ("Quyết định của BÁC SĨ (chủ hệ thống) cho Claude đọc toàn văn bài của NXB «cấm» trong DIEU_KHOAN_NXB mà bác sĩ CÓ "
                   "quyền truy cập, chỉ qua Chrome của bác sĩ, để tóm tắt và lập hồ sơ trích xuất có cấu trúc (trích ≤ 15 từ, không "
                   "lưu toàn văn). Điều khoản của NXB KHÔNG đổi; đây KHÔNG phải «NXB cho phép» — trách nhiệm điều khoản thuộc bác sĩ. "
                   "Ghi bằng tools/doc_toan_van_co_nguoi.py --ghi-uy-quyen (đúng lời bác sĩ, có ngày); agent KHÔNG tự ghi khi bác sĩ "
                   "chưa nói rõ trong chat. Xoá một mục (hoặc thêm het_han) = rút uỷ quyền.")


def tep_uy_quyen_mac_dinh() -> Path:
    """Đường dẫn tệp quyết định — tính LÚC GỌI từ `DASH` (test đổi được `DASH`; không chốt lúc import)."""
    return DASH / TEN_TEP_UY_QUYEN


def _ngay_iso(s) -> date | None:
    s = str(s or "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return None
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def uy_quyen_bac_si(nxb: str | None, hom_nay: date | None = None, tep: Path | None = None) -> dict | None:
    """Uỷ quyền CÒN HIỆU LỰC của bác sĩ cho đúng NXB «cam» `nxb` (khoá của DIEU_KHOAN_NXB), hoặc None.

    Fail-closed: tệp vắng / không đọc được / sai cấu trúc ⇒ None; mục khác NXB, ngày sai dạng hay ở tương lai, căn cứ quá ngắn,
    `het_han` sai dạng hoặc đã qua (hôm nay > het_han) ⇒ bỏ qua mục đó. Nhiều mục hợp lệ ⇒ mục ngày mới nhất (bằng ngày: mục sau)."""
    hom_nay = hom_nay or date.today()
    if not nxb or (DIEU_KHOAN_NXB.get(nxb) or {}).get("ket_luan") != "cam":
        return None
    tep = Path(tep) if tep else tep_uy_quyen_mac_dinh()
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    muc = d.get("muc") if isinstance(d, dict) else None
    if not isinstance(muc, list):
        return None
    tot: dict | None = None
    for m in muc:
        if not isinstance(m, dict) or m.get("nxb") != nxb:
            continue
        ngay = _ngay_iso(m.get("ngay"))
        if ngay is None or ngay > hom_nay or len(str(m.get("can_cu") or "").strip()) < CAN_CU_UY_QUYEN_MIN:
            continue
        if la_chu_giu_cho(m.get("can_cu")):
            continue  # 08/12/2026: căn cứ là chữ giữ chỗ — không phải lời bác sĩ
        if m.get("het_han") not in (None, ""):
            hh = _ngay_iso(m.get("het_han"))
            if hh is None or hom_nay > hh:
                continue
        if tot is None or ngay >= _ngay_iso(tot["ngay"]):
            tot = m
    return dict(tot) if tot else None


def nxb_cua(doi: str = "", url: str = "", tieu_de: str = "") -> tuple[str | None, dict | None]:
    """(tên NXB, mục điều khoản) theo TIÊU ĐỀ guideline ESC trước, rồi tiền tố DOI, rồi miền; không khớp ⇒ (None, None) = CHƯA KIỂM.

    Tiêu đề ESC đứng TRƯỚC (03/10/2026): từ khi OUP (nơi đăng EHJ) vào bảng, xét tiền tố trước sẽ gán guideline ESC cho OUP và
    mất luật cấp phép AI riêng của ESC (cùng là «cấm», nhưng đường hợp lệ và uỷ quyền theo khoá khác nhau)."""
    if tieu_de and _TIEU_DE_ESC_GUIDELINE.search(tieu_de):
        ten = "ESC (European Society of Cardiology)"
        return ten, DIEU_KHOAN_NXB[ten]
    doi, h = (doi or "").lower(), _mien(url)
    for ten, d in DIEU_KHOAN_NXB.items():
        # `doi_tru` (14/12/2026): nhánh của tiền tố đã rời NXB (10.12968/hmed. — BJHM sang IMR Press) KHÔNG khớp theo DOI; miền
        # của NXB vẫn khớp (bản trên nền tảng của chính NXB vẫn theo điều khoản NXB đó).
        khop_doi = any(doi.startswith(t) for t in d["doi"]) and not any(doi.startswith(t) for t in d.get("doi_tru") or ())
        if khop_doi or (h and any(h == m or h.endswith("." + m) for m in d["mien"])):
            return ten, d
    return None, None


def giay_phep_mo_cap_nxb(url: str = "") -> tuple[str | None, dict | None]:
    """(tên NXB, mục) khi `url` nằm trên miền của một NXB trong GIAY_PHEP_MO_CAP_NXB; không khớp ⇒ (None, None).

    So theo MIỀN của URL (đúng miền hoặc miền con ngăn bằng dấu chấm), KHÔNG theo tiền tố DOI: một bản lưu ở kho khác (Europe PMC,
    ResearchGate…) hay miền giả «imrpress.com.vi-du.org» không được hưởng giấy phép khai ở cấp NXB. Mục có `duong_dan` (13/12/2026 —
    CDC chỉ khai cho «MMWR Series») còn đòi đường dẫn URL nằm dưới tiền tố đã khai."""
    h = _mien(url)
    if not h:
        return None, None
    for ten, d in GIAY_PHEP_MO_CAP_NXB.items():
        if any(h == m or h.endswith("." + m) for m in d["mien"]) and _dung_duong_dan(url, d.get("duong_dan")):
            if d.get("tru_duong_dan") and _dung_duong_dan(url, d["tru_duong_dan"]):
                continue   # 14/12/2026: phần miền KHÔNG thuộc câu khai (IMR Press · /journal/BJHM/)
            return ten, d
    return None, None


def nxb_giay_phep_mo_theo_doi(doi: str = "") -> tuple[str | None, dict | None]:
    """(tên NXB, mục) của GIAY_PHEP_MO_CAP_NXB theo trường `doi` (tiền tố) — CHỈ NHẬN DIỆN NXB cho hàng chờ có URL doi.org.

    KHÔNG cấp giấy phép: người gọi (phiên lưu bản sao) vẫn đòi `giay_phep_mo_cap_nxb(url_trang)` trả ĐÚNG NXB này (14/12/2026)."""
    doi = (doi or "").lower()
    if not doi:
        return None, None
    for ten, d in GIAY_PHEP_MO_CAP_NXB.items():
        if any(doi.startswith(t) for t in d.get("doi") or ()):
            return ten, d
    return None, None


def _chuan_tap_chi(s: str) -> str:
    """Tên tạp chí chuẩn hoá để so: bỏ dấu (Liège → liege), chữ thường, mọi ký tự không phải chữ/số thành một khoảng trắng."""
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^0-9a-z]+", " ", s).split())


def nxb_theo_tap_chi(tap_chi: str = "") -> tuple[str | None, dict | None]:
    """(tên NXB, mục ánh xạ) cho bài KHÔNG DOI theo tên tạp chí (NXB_THEO_TAP_CHI). Khớp khi tên chuẩn hoá BẰNG khoá, hoặc khoá là
    một cụm từ TRỌN trong chuỗi (trường `source` của dashboard: «Ontario Health (Quality). Ont Health Technol Assess Ser. 2021»)
    — «Pain Physicians Today» không khớp «Pain Physician». Không khớp ⇒ (None, None)."""
    s = _chuan_tap_chi(tap_chi)
    if not s:
        return None, None
    for khoa, m in NXB_THEO_TAP_CHI.items():
        k = _chuan_tap_chi(khoa)
        if k and (s == k or f" {k} " in f" {s} "):
            return m["nxb"], m
    return None, None


def nxb_chua_ro(doi: str = "", tap_chi: str = "") -> tuple[str | None, dict | None]:
    """(tên, mục) của NXB_CHUA_RO theo tiền tố DOI (hoặc tên tạp chí khi mục khai `tap_chi`); không khớp ⇒ (None, None)."""
    doi, s = (doi or "").lower(), _chuan_tap_chi(tap_chi)
    for ten, d in NXB_CHUA_RO.items():
        if (doi and any(doi.startswith(t) for t in d.get("doi") or ())) or \
                (s and any(_chuan_tap_chi(t) == s for t in d.get("tap_chi") or ())):
            return ten, d
    return None, None


def _dung_duong_dan(url: str, tien_to) -> bool:
    """Mục không khai `duong_dan` ⇒ mọi đường dẫn; có khai ⇒ đường dẫn URL (giải mã %, chuẩn hoá «..», chữ thường) phải bằng hoặc
    nằm dưới một tiền tố — «/mmwr/../x» hay «/mmwrx» KHÔNG khớp «/mmwr/» (13/12/2026). Tiền tố kết thúc bằng «*» (13/12/2026 lượt
    3 — tạp chí trên nền tảng dùng chung mà DOI của bài là MỘT đoạn đường dẫn, vd «/article/10.2478/rjim-*») khớp tiền tố THÔ ngay
    trong đoạn cuối, sau khi đã chuẩn hoá «..» (nên «/article/10.2478/rjim-x/../../y» không lọt)."""
    if not tien_to:
        return True
    p = posixpath.normpath(unquote(urlparse(url or "").path or "/")).lower()
    return any(p.startswith(t[:-1].lower()) if t.endswith("*") else
               (p == t.rstrip("/").lower() or p.startswith(t.rstrip("/").lower() + "/")) for t in tien_to)


def nxb_tdm_cho_phep(doi: str = "", url: str = "") -> tuple[str | None, dict | None]:
    """(tên NXB, mục) của TDM_CHO_PHEP_LUU theo tiền tố DOI rồi miền (đúng miền hoặc miền con ngăn bằng dấu chấm); không khớp ⇒
    (None, None). CHỈ NHẬN DIỆN NXB — người gọi (phiên lưu bản sao) còn phải tự đòi TRANG nằm trên `mien` của mục, và phải xét
    bảng «cấm» (`nxb_cua`) TRƯỚC. Không thay `nxb_cua`: Cambridge vẫn là «chưa kiểm» với cổng `--nap` (12/11/2026)."""
    doi, h = (doi or "").lower(), _mien(url)
    for ten, d in TDM_CHO_PHEP_LUU.items():
        if any(doi.startswith(t) for t in d["doi"]) or (h and any(h == m or h.endswith("." + m) for m in d["mien"])):
            return ten, d
    return None, None


def lech_doctrine(van_ban: str) -> list[str]:
    """So bảng `DIEU_KHOAN_NXB` với doctrine `.claude/agents/_CONNECTOR-CHUNG-CU.md` §2septies (03/10/2026).

    Cổng (`kiem_ho_so`) chỉ chặn hồ sơ SAU khi agent đã đọc bài; doctrine mới là chỗ dạy agent dừng TRƯỚC khi mở bài
    (CLAUDE.md §6.4). Thêm một NXB «cấm» vào bảng mà quên doctrine ⇒ agent vẫn mở bài đó. Từ 12/11/2026 so cả `TDM_CHO_PHEP_LUU`
    (NXB cho phép lưu bản sao để TDM): doctrine phải nêu tên + mọi tiền tố DOI + tên bảng, không thì agent không biết NXB đó đã
    vào phiên lưu bản sao và điều kiện đi kèm. Trả danh sách chỗ lệch (rỗng = khớp)."""
    i = van_ban.find("## 2septies. ")
    if i < 0:
        return ["doctrine mất §2septies (điều khoản NXB trước toàn văn)"]
    j = van_ban.find("\n## ", i + 5)
    muc = van_ban[i:j if j > 0 else len(van_ban)]
    # Tên so phần TRƯỚC « (»: chữ đầu một mình quá lỏng — tên mở đầu bằng từ phổ biến («The Journal of Rheumatology») «khớp»
    # chỉ cần chữ «The» có ở chỗ khác trong mục (04/10/2026).
    lech = [f"§2septies không nêu NXB «cấm» {ten} kèm tiền tố DOI {d['doi']}"
            for ten, d in DIEU_KHOAN_NXB.items()
            if d.get("ket_luan") == "cam"
            and (ten.split(" (")[0].strip() not in muc or any(f"`{t}`" not in muc for t in d["doi"]))]
    lech += [f"§2septies không nêu NXB cho phép lưu bản sao để TDM {ten} kèm tiền tố DOI {d['doi']}"
             for ten, d in TDM_CHO_PHEP_LUU.items()
             if ten.split(" (")[0].strip() not in muc or any(f"`{t}`" not in muc for t in d["doi"])]
    if TDM_CHO_PHEP_LUU and "`TDM_CHO_PHEP_LUU`" not in muc:
        lech.append("§2septies không trỏ bảng `TDM_CHO_PHEP_LUU` (NXB cho phép lưu bản sao để TDM phi thương mại)")
    if "tools/doc_toan_van_co_nguoi.py" not in muc:
        lech.append("§2septies không trỏ công cụ tools/doc_toan_van_co_nguoi.py")
    if "8. **ĐIỀU KHOẢN NXB TRƯỚC TOÀN VĂN.**" not in van_ban:
        lech.append("mất luật §0.8 «ĐIỀU KHOẢN NXB TRƯỚC TOÀN VĂN»")
    return lech


_TIEU_DE_DANG_NHAP = re.compile(r"\b(sign in|sign-in|log in|login|access through your institution|purchase (pdf|article|access)|"
                                r"subscribe|đăng nhập|institutional login|get access|buy article|mua bài|truy cập qua tổ chức)\b", re.I)
_TIEU_DE_CAM_DU_PHONG = re.compile(r"automated request|not a bot|robot|captcha|just a moment|attention required|access denied|"
                                   r"forbidden|page not found|not found|\b40[1346]\b|\berror\b|please wait|one moment|"
                                   r"chờ một chút|xác minh bạn là con người|xác minh bảo mật|không phải là bot|truy cập bị từ chối|"
                                   r"không tìm thấy trang|\blỗi\b|vui lòng chờ", re.I)
_KHOA_CAM = {"toan_van", "full_text", "fulltext", "noi_dung", "noi_dung_trang", "van_ban", "text", "html"}
_NGUON_TRUY_CAP = {"trinh_duyet_co_nguoi", "tai_khoan_bac_si", "trang_mo"}
_LOAI = {"rct", "sr_ma", "guideline", "cohort", "case_control", "cat_ngang", "chan_doan", "khac"}
_TY_SO = {"HR", "RR", "OR", "IRR", "SHR", "AHR", "AOR", "ARR_RATIO", "PR", "SRR", "RATE RATIO"}
_PII = (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), re.compile(r"(?<![\w])0\d{9,10}(?![\w])"), re.compile(r"(?<![A-Za-z\d])\d{12}(?!\d)"))
# CHỮ GIỮ CHỖ của lệnh mẫu (08/12/2026, PMID 40905426): bác sĩ bấm Run nguyên lệnh mẫu `--ghi-chu "<kết luận của bác sĩ>"` mà phiên
# Claude in trong khối một dòng ⇒ sổ ghi CHỮ GIỮ CHỖ (21 ký tự, đạt ngưỡng độ dài) và thẻ thành «BÁC SĨ ĐÃ ĐỌC TRỰC TIẾP» dù chưa có kết
# luận nào. Bắt: CẢ chuỗi là «<…>»; ngoặc nhọn mở đầu bằng CHỮ và chứa NHIỀU TỪ («<kết luận của bác sĩ>»); «…»/«...» đứng một mình;
# nhãn [CẦN …]. KHÔNG bắt: toán tử quanh số («eGFR <30 và >60»), một token kỹ thuật trong lý do thật («/html/<doi>», «<article> chứa
# Get Access» — hai dòng có thật trong khong-truy-cap.jsonl, đo 08/12/2026 khi bản đầu của luật này bắt nhầm).
_GIU_CHO = (re.compile(r"^\s*<[^<>]+>\s*$"), re.compile(r"<\s*[^\W\d_][^<>]*\s[^<>]*>"),
            re.compile(r"^\s*(?:…|\.{3})\s*$"), re.compile(r"\[\s*CẦN\b", re.I))


def la_chu_giu_cho(s) -> bool:
    """True khi chuỗi còn chữ giữ chỗ của lệnh mẫu — lời bác sĩ thật không bao giờ là «<…>», «…» hay nhãn [CẦN …]."""
    return any(p.search(str(s or "")) for p in _GIU_CHO)
# Mục bắt buộc để hồ sơ được tính «full» (thiếu ⇒ partial: vẫn ghi, nhưng thẻ giữ trần «Cân nhắc»).
_MUC_DU = {
    "rct": ("thiet_ke", "quan_the", "can_thiep_so_sanh", "ket_cuc_chinh", "ngau_nhien_lam_mu"),
    "sr_ma": ("thiet_ke", "quan_the", "ket_cuc_chinh", "nguy_co_sai_lech", "di_bien"),
    "guideline": ("thiet_ke",),
}
_MUC_DU_MAC_DINH = ("thiet_ke", "quan_the", "ket_cuc_chinh")

HUONG_DAN = """QUY TRÌNH «ĐỌC TOÀN VĂN QUA TRÌNH DUYỆT CÓ BÁC SĨ» (Claude làm; bác sĩ chỉ vượt chặn/đăng nhập trên trang):
  0. `python3 tools/gom_toan_van_dashboard.py --queue <tệp> --unpaywall` trước — bài có bản OA (PMC, hoặc bản mang giấy phép mở
     qua Unpaywall — tầng 2) thì dây chuyền OA lấy, KHÔNG cần làn này.
  0b. NXB có uỷ quyền đọc của bác sĩ (hoặc NXB mà CHÍNH điều khoản cho phép lưu bản sao để TDM phi thương mại — bảng
     `TDM_CHO_PHEP_LUU`, vd Cambridge University Press 12/11/2026, chỉ trang trên miền của NXB đó, giữ đúng `dieu_kien` của mục)
     VÀ bác sĩ đã nói câu uỷ quyền phiên ⇒ phiên LƯU bản sao `tools/phien_uy_quyen_chrome.py`
     (`--mo "<nguyên văn>"` một lần; `--kiem <PMID> --url <URL>` trước MỖI bài; `--nhan <PMID> --tep <tệp> --url <URL>` từng tệp;
     `--dung` khi bác sĩ nói «dừng») — lưu `toan_van_oa/PMID-<n>_CHR.*` (có bản quyền, KHÔNG phải OA). Ngoài phiên: theo các bước dưới.
     Công cụ đóng gói (17/10/2026): `python3 tools/lan_chrome.py hang-cho` (bài chờ theo miền · ưu tiên · có cấu hình · phạm vi)
     → `toan-van --pmid <P> --url <location.href> [--doi <D>]` in SẴN mã JS theo cấu hình NXB đã kiểm
     (`tools/lan_chrome/cau_hinh.json`) → bấm nút đỏ → `pdf` (NXB tách PDF) → `nhan`. Không tự viết lại bộ lưu mỗi phiên.
  1. `python3 tools/doc_toan_van_co_nguoi.py --queue queue/tuan-<W>.md` → phiếu: bài nào chưa có toàn văn, mở ở URL nào,
     nhóm theo MIỀN (bác sĩ vượt chặn MỘT lần cho mỗi miền là đọc được cả nhóm).
  2a. ĐIỀU KHOẢN NHÀ XUẤT BẢN trước tiên (03/10/2026). NXB trong `DIEU_KHOAN_NXB` với kết luận «cấm» (Elsevier — DOI 10.1016/…,
     ADA — 10.2337/…, EBSCO/DynaMed) ⇒ Claude KHÔNG mở bài; phiếu đã xếp chúng vào «BÁC SĨ ĐỌC TRỰC TIẾP».
     Bác sĩ đọc trực tiếp xong ⇒ `python3 tools/doc_toan_van_co_nguoi.py --bac-si-da-doc <PMID> --ghi-chu "<kết luận của bác sĩ>"`
     (chạy thử) rồi thêm `--ghi`. Ghi chú là KẾT LUẬN bằng lời bác sĩ ({GHI_CHU_MIN}–{GHI_CHU_MAX} ký tự, không PII), KHÔNG chép nội
     dung bài. Bác sĩ KHÔNG dán nội dung bài Elsevier/ADA vào chat — Claude không được đọc nó. Thẻ thành «BÁC SĨ ĐÃ ĐỌC TRỰC TIẾP»
     (đã phủ, không hết hạn); máy vẫn KHÔNG có toàn văn bài đó.
     NGOẠI LỆ — BÁC SĨ UỶ QUYỀN MÁY ĐỌC (03/10/2026): bác sĩ nói rõ trong chat là cho máy đọc bài của một NXB «cấm» mà bác sĩ có
     quyền truy cập ⇒ phiên Claude ghi ĐÚNG lời bác sĩ: `--ghi-uy-quyen "<khoá NXB>" --can-cu "<nguyên văn lời bác sĩ>"` (chạy
     thử) rồi thêm `--ghi` (vào EBM-Dashboards/dieu-khoan-bac-si-uy-quyen.json). Phiếu xếp bài NXB đó vào làn trình duyệt có
     người, nhãn «BÁC SĨ UỶ QUYỀN MÁY ĐỌC (<ngày>)»; chỉ qua Chrome của bác sĩ; hồ sơ khai `dieu_khoan` {ket_luan:
     bac_si_uy_quyen, ngay_uy_quyen: <đúng ngày trong tệp>}. Điều khoản NXB KHÔNG đổi — quyết định và trách nhiệm của bác sĩ,
     KHÔNG phải «NXB cho phép». Agent KHÔNG tự ghi uỷ quyền khi bác sĩ chưa nói rõ trong chat.
  2b. NXB CHƯA KIỂM ⇒ Claude đọc trang ĐIỀU KHOẢN (không phải bài) của NXB, tìm điều về AI / text-and-data mining. Cấm hoặc không rõ
     ⇒ dừng, bác sĩ đọc trực tiếp. Cho phép rõ, hoặc bài mang giấy phép CC ⇒ ghi vào hồ sơ `dieu_khoan` {url, doc_luc, ket_luan:
     cho_phep | giay_phep_cc, trich ≤ 15 từ}; NXB đã kiểm thì đề xuất thêm vào DIEU_KHOAN_NXB bằng PR.
  2. Với từng bài được phép: Claude mở URL bằng Claude in Chrome (Chrome thật của bác sĩ, đã đăng nhập sẵn — bác sĩ dặn
     03/10/2026); vắng Chrome thì dùng trình duyệt trong app (Claude_Browser → navigate); chụp màn hình.
     • Trang chặn bot («Just a moment…», «I am not a bot», CAPTCHA) hoặc trang đăng nhập ⇒ Claude DỪNG, nhờ BÁC SĨ tự bấm/đăng
       nhập ngay trong khung trình duyệt rồi nói «xong». Claude KHÔNG bấm, KHÔNG giải CAPTCHA, KHÔNG gõ tài khoản/mật khẩu,
       KHÔNG giả dạng trình duyệt.
     • Trang đòi MUA bài / «Access through your institution» mà bác sĩ không có quyền ⇒ không đọc;
       `--khong-truy-cap <PMID> --ly-do "<…>"` (không nhắc lại 90 ngày). Thẻ giữ «chỉ tóm tắt».
     • DynaMed/UpToDate là bản tổng hợp có bản quyền ⇒ chỉ dùng để tìm nghiên cứu gốc (tools/tra_cuu_co_tai_khoan.py).
  3. Trang toàn văn đã hiện: Claude đọc bằng get_page_text (max_chars đủ lớn) — bài dài (guideline hàng trăm nghìn ký tự) thì
     lọc đoạn cần (khuyến cáo/kết quả/hạn chế) bằng javascript_tool — và tính dấu văn bản NGAY TRONG trình duyệt:
       const t=document.body.innerText; const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(t));
       ({title:document.title, len:t.length, sha_parts:[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('')
         .match(/.{8}/g).join(' ')})
     (Claude in Chrome che chuỗi hex 64 ký tự liền thành «[BLOCKED: Base64 encoded data]» — đo 03/10/2026; trả theo nhóm 8 rồi
     bỏ dấu cách khi điền `sha256_toan_van`.)
  4. Claude điền hồ sơ theo `--mau`: con số CHÉP ĐÚNG như bài báo cáo (không quy đổi HR/RR/OR), mỗi số kèm `vi_tri` (Bảng 2,
     Hình 3, Kết quả ¶4…) để bác sĩ đối chiếu; phương pháp/hạn chế/tài trợ viết bằng LỜI CỦA CLAUDE; trích nguyên văn chỉ khi
     cần và ≤ 15 từ/lần, ≤ 6 lần. KHÔNG dán toàn văn vào tệp, chat hay repo.
  5. `python3 tools/doc_toan_van_co_nguoi.py --nap <hồ sơ>.json` (chạy thử) → sửa đến khi đạt → thêm `--ghi`. Công cụ xác minh
     định danh qua cơ quan đăng ký (Crossref/PubMed), chặn bài đã rút, kiểm con số/CI, từ chối tiêu đề trang chặn/đăng nhập.
  6. Gói tuần đọc `EBM-Dashboards/toan_van_oa/doc_sau/PMID-<n>.md` như bản OA; hồ sơ «partial» (thiếu mục) vẫn giữ trần
     «Cân nhắc». Toàn văn KHÔNG tự nâng đề xuất — nâng/hạ là thẩm quyền bác sĩ. Cần bác sĩ kiểm chứng.""".replace(
    "{GHI_CHU_MIN}", str(GHI_CHU_BAC_SI_MIN)).replace("{GHI_CHU_MAX}", str(GHI_CHU_BAC_SI_MAX))

MAU = {
    "pmid": "42377292", "doi": "10.1016/j.jacc.2026.05.033",
    "tieu_de_bai": "<tiêu đề bài như trên trang>",
    "url_doc": "<URL trang toàn văn đã đọc>",
    "tieu_de_trang": "<document.title lúc đọc>",
    "doc_luc": date.today().isoformat(),
    "nguon_truy_cap": "trinh_duyet_co_nguoi | tai_khoan_bac_si | trang_mo",
    "gap_chan": True, "nguoi_vuot_chan": "bac_si",
    "so_ky_tu_toan_van": 0, "sha256_toan_van": "<64 ký tự hex tính trong trình duyệt>",
    "loai_tai_lieu": "rct | sr_ma | guideline | cohort | case_control | cat_ngang | chan_doan | khac",
    "phuong_phap": {"thiet_ke": "", "quan_the": "", "can_thiep_so_sanh": "", "ket_cuc_chinh": "", "ngau_nhien_lam_mu": "",
                    "dang_ky": "", "nguy_co_sai_lech": "", "di_bien": ""},
    "ket_qua": [{"ket_cuc": "", "chi_so": "HR", "gia_tri": 0.0, "ci_duoi": 0.0, "ci_tren": 0.0, "p": "", "nhom": "",
                 "vi_tri": "Bảng 2", "trich_ngan": ""}],
    "khuyen_cao": [{"tom_tat": "", "muc": "Class I, LOE A", "vi_tri": ""}],
    "han_che": "", "tai_tro_coi": "", "ghi_chu": "",
    "dieu_khoan": {"url": "<trang điều khoản NXB đã đọc>", "doc_luc": date.today().isoformat(),
                   "ket_luan": "cho_phep | giay_phep_cc | bac_si_uy_quyen (CHỈ NXB «cấm» có uỷ quyền của bác sĩ còn hiệu lực)",
                   "trich": "<≤ 15 từ nguyên văn điều cho phép / tên giấy phép CC>",
                   "ngay_uy_quyen": "<chỉ khi bac_si_uy_quyen: đúng ngày của mục trong EBM-Dashboards/dieu-khoan-bac-si-uy-quyen.json>"},
}


# ── tiện ích ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _nap_mo_dun(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, Path(__file__).resolve().parent / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


def _tu(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").casefold()) if len(w) >= 3}


def do_giong(a: str, b: str) -> float:
    """Jaccard theo từ (≥3 ký tự) — đủ để bắt «nhầm bài», không phải đo ngữ nghĩa."""
    x, y = _tu(a), _tu(b)
    return len(x & y) / len(x | y) if x and y else 0.0


def _mien(url: str) -> str:
    return (urlparse(url or "").hostname or "").lower()


def phan_loai_mien(url: str) -> str:
    """Mô tả miền theo SỐ ĐO 02/10/2026; miền con chưa đo thì SUY từ miền mẹ và ghi rõ là suy."""
    h = _mien(url)
    if not h:
        return "không có URL"
    if h in MIEN_DO_DUOC:
        return MIEN_DO_DUOC[h] + " — đo 02/10/2026"
    goc = h.split(".", 1)[-1] if h.count(".") >= 2 else h
    for m, mo_ta in MIEN_DO_DUOC.items():
        if m.removeprefix("www.") in (goc, h.removeprefix("www.")):
            return f"chưa đo riêng — suy từ {m}: {mo_ta}"
    return "chưa đo — mở thử trong trình duyệt"


def pmid_cua_queue(tep: Path) -> list[str]:
    """PMID trên các THẺ của gói tuần (khối «⓶ … THẺ» tới khối kế); không có khối thẻ thì cả tệp — giống doc_sau_toan_van."""
    vb = tep.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"^## [^\n]*THẺ[^\n]*$", vb, re.M)
    if m:
        sau = vb[m.end():]
        k = re.search(r"^## ", sau, re.M)
        vb = sau[:k.start()] if k else sau
    return list(dict.fromkeys(re.findall(r"PMID[ :]?(\d{6,9})", vb)))


def _khong_truy_cap(kho: Path, hom_nay: date) -> dict[str, dict]:
    tep = kho / "trinh_duyet" / "khong-truy-cap.jsonl"
    ra: dict[str, dict] = {}
    if not tep.exists():
        return ra
    for dong in tep.read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(dong)
            if la_chu_giu_cho(d.get("ly_do")):
                continue  # 08/12/2026: lý do là chữ giữ chỗ của lệnh mẫu — không tính
            if (hom_nay - date.fromisoformat(d["ngay"])).days <= HAN_KHONG_TRUY_CAP_NGAY:
                # 18/11/2026: tài liệu CHỈ có DOI (TLTK đề tài: Hu & Bentler 1999, Browne & Cudeck 1992…) ghi theo DOI ⇒
                # khoá «doi:<chữ thường>» — không bao giờ trùng khoá PMID của các nơi đọc cũ.
                ra[str(d["pmid"]) if d.get("pmid") else f"doi:{str(d['doi']).strip().lower()}"] = d
        except (ValueError, KeyError, TypeError):
            continue
    return ra


def _bac_si_da_doc(kho: Path) -> dict[str, dict]:
    """Sổ «bác sĩ đã đọc trực tiếp» (`trinh_duyet/bac-si-da-doc.jsonl`) — KHÔNG hết hạn; dòng hỏng bỏ qua; dòng sau của cùng PMID thắng."""
    tep = kho / "trinh_duyet" / "bac-si-da-doc.jsonl"
    ra: dict[str, dict] = {}
    if not tep.exists():
        return ra
    for dong in tep.read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(dong)
            if la_chu_giu_cho(d.get("ghi_chu")):
                continue  # 08/12/2026: dòng ghi chữ giữ chỗ không phải kết luận của bác sĩ — không tính, không ghi đè dòng thật trước đó
            ra[str(d["pmid"])] = d
        except (ValueError, KeyError, TypeError):
            continue
    return ra


_GOM_TV = None
_GOM_TV_TU_NAP = None   # đúng mô-đun cổng do hàm này tự nạp — chỉ khi `_GOM_TV is _GOM_TV_TU_NAP` mới dùng bộ đệm kết luận
_VAN_TAY_GOM: str | None = None

# ── Tăng tốc quét kho (vá 20/12/2026, YC-21 «hòm việc không quá giờ») ─────────────────────────────────────────────────────────
# Đo 20/12: `bao_phu_cuc_bo` mất 36 s/lượt (riêng), ~156 s khi chạy chung trong `tu_de_xuat_viec.py` (đường găng của YC-21):
#   (1) `tep_toan_van` gọi `glob` liệt kê lại CẢ thư mục kho (~8,9 nghìn tệp) cho TỪNG PMID — 3 349 lần/lượt, ~20 s;
#   (2) `la_html_toan_van` phân tích lại ~1,3 nghìn trang HTML mỗi lượt, ~15 s.
# Sửa (1): liệt kê thư mục MỘT lần, khoá theo (đường dẫn, mtime_ns của thư mục) — thêm/xoá/đổi tên tệp đổi mtime ⇒ tự dựng lại;
# kết quả y hệt `sorted(glob("PMID-<pm>_*"))`. Sửa (2): đệm kết luận cổng theo (đường dẫn tuyệt đối, cỡ, mtime_ns) + vân tay sha256
# của `gom_toan_van_dashboard.py` — tệp đổi hoặc mã cổng đổi ⇒ chấm lại. Bộ đệm chỉ TĂNG TỐC, không bao giờ đổi kết luận: hỏng /
# không đọc / không ghi được ⇒ chấm như cũ. Tệp đệm NGOÀI OneDrive (`~/.ebm-cache`, đổi bằng EBM_CACHE_DIR) để không sinh bản sao
# xung đột; dưới pytest mà không đặt EBM_CACHE_DIR ⇒ chỉ đệm trong bộ nhớ (test không ghi vào thư mục nhà).
_CHI_MUC_KHO: dict[str, tuple[int, dict[str, list[str]]]] = {}
_TEN_TEP_DEM_HTML = "cong_noi_dung_html.json"
_TRAN_DEM_HTML = 50000
_DEM_HTML: dict[str, bool] | None = None
_DEM_HTML_DA_DUNG: set[str] = set()
_DEM_HTML_DOI = False
_DEM_HTML_TEP: Path | None = None   # chốt lúc NẠP đệm — lúc thoát pytest đã gỡ PYTEST_CURRENT_TEST, tính lại sẽ trỏ về thư mục nhà
_KHOA_DEM_HTML = threading.Lock()


def _ten_theo_pmid(kho: Path) -> dict[str, list[str]]:
    """{PMID (chuỗi trước «_» đầu tiên sau «PMID-»): [tên tệp]} của thư mục kho — liệt kê MỘT lần cho mỗi mtime của thư mục."""
    try:
        mtime = os.stat(kho).st_mtime_ns
    except OSError:
        return {}
    khoa = os.path.abspath(kho)
    cu = _CHI_MUC_KHO.get(khoa)
    if cu is not None and cu[0] == mtime:
        return cu[1]
    theo: dict[str, list[str]] = {}
    try:
        with os.scandir(kho) as it:
            for e in it:
                if e.name.startswith("PMID-"):
                    pm, co_gach, _ = e.name[5:].partition("_")
                    if co_gach:
                        theo.setdefault(pm, []).append(e.name)
    except OSError:
        return {}
    _CHI_MUC_KHO[khoa] = (mtime, theo)
    return theo


def _tep_dem_html() -> Path | None:
    goc = os.environ.get("EBM_CACHE_DIR")
    if goc:
        return Path(goc) / _TEN_TEP_DEM_HTML
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return None
    return Path.home() / ".ebm-cache" / _TEN_TEP_DEM_HTML


def _nap_dem_html() -> dict[str, bool]:
    """Bộ đệm kết luận (nạp lười, một lần/tiến trình). Vân tay cổng lệch / tệp hỏng ⇒ bắt đầu rỗng."""
    global _DEM_HTML, _DEM_HTML_TEP
    with _KHOA_DEM_HTML:
        if _DEM_HTML is None:
            _DEM_HTML = {}
            tep = _DEM_HTML_TEP = _tep_dem_html()
            if tep is not None and _VAN_TAY_GOM:
                try:
                    d = json.loads(tep.read_text(encoding="utf-8"))
                    if isinstance(d, dict) and d.get("van_tay") == _VAN_TAY_GOM and isinstance(d.get("muc"), dict):
                        _DEM_HTML = {str(k): v for k, v in d["muc"].items() if isinstance(v, bool)}
                except (OSError, ValueError):
                    pass
        return _DEM_HTML


def _ghi_dem_html() -> None:
    """Ghi bộ đệm (atexit) vào ĐÚNG tệp đã chốt lúc nạp — ghi tạm rồi thay nguyên tệp; lỗi ⇒ bỏ qua (lượt sau chấm lại)."""
    tep = _DEM_HTML_TEP
    with _KHOA_DEM_HTML:
        if not _DEM_HTML_DOI or _DEM_HTML is None or tep is None or not _VAN_TAY_GOM:
            return
        muc = _DEM_HTML if len(_DEM_HTML) <= _TRAN_DEM_HTML else {k: _DEM_HTML[k] for k in _DEM_HTML_DA_DUNG if k in _DEM_HTML}
        try:
            tep.parent.mkdir(parents=True, exist_ok=True)
            tam = tep.with_name(f"{tep.name}.{os.getpid()}.tam")
            tam.write_text(json.dumps({"van_tay": _VAN_TAY_GOM, "muc": muc}, ensure_ascii=False), encoding="utf-8")
            os.replace(tam, tep)
        except OSError:
            pass


def tep_toan_van(kho: Path, pm: str) -> dict[str, list[Path]]:
    """{'PMC' | 'UPW' | 'WTDM' | 'CHR': [tệp]} của MỘT PMID — CHỈ tên khớp nguyên `TEN_TEP_TOAN_VAN` (TT-01). Chưa xét nội dung."""
    ra: dict[str, list[Path]] = {}
    for q in sorted(Path(kho) / ten for ten in _ten_theo_pmid(Path(kho)).get(str(pm), ())):
        m = TEN_TEP_TOAN_VAN.fullmatch(q.name)
        if m and m.group(1) == str(pm) and q.is_file():
            nguon = m.group(2).split(".", 1)[0]
            ra.setdefault("PMC" if nguon.startswith("PMC") else nguon, []).append(q)
    return ra


def la_html_toan_van(q: Path) -> bool:
    """HTML trong kho có phải TOÀN VĂN thật: cổng nội dung `gom_toan_van_dashboard.la_toan_van_html` (BH160 — 04/10/2026: 15/27
    `_UPW.html` là TRANG GIỚI THIỆU kho lưu trữ; TT-04 — 15/10/2026: áp cả `_CHR.html`, trước đó tính mọi `_CHR.*` dù thân bài chỉ
    có tóm tắt + «Purchase PDF»). Không nạp được cổng nội dung / không đọc được tệp ⇒ False (fail-closed: chưa biết ≠ có)."""
    global _GOM_TV, _GOM_TV_TU_NAP, _VAN_TAY_GOM, _DEM_HTML_DOI
    if _GOM_TV is None:
        try:
            _GOM_TV = _nap_mo_dun("_gom_tv_bpcb", "gom_toan_van_dashboard.py")
            _GOM_TV_TU_NAP = _GOM_TV
            _VAN_TAY_GOM = hashlib.sha256(
                (Path(__file__).resolve().parent / "gom_toan_van_dashboard.py").read_bytes()).hexdigest()
        except Exception:  # noqa: BLE001
            _GOM_TV = False
    if not _GOM_TV:
        return False
    # Bộ đệm chỉ dùng khi cổng là ĐÚNG mô-đun tự nạp (test thay `_GOM_TV` ⇒ chấm thẳng) và đã có vân tay mã cổng.
    dung_dem = _GOM_TV is _GOM_TV_TU_NAP and bool(_VAN_TAY_GOM)
    khoa = None
    if dung_dem:
        try:
            st = os.stat(q)
        except OSError:
            return False
        khoa = f"{os.path.abspath(q)}|{st.st_size}|{st.st_mtime_ns}"
        kq = _nap_dem_html().get(khoa)
        if kq is not None:
            _DEM_HTML_DA_DUNG.add(khoa)
            return kq
    try:
        kq = bool(_GOM_TV.la_toan_van_html(Path(q).read_bytes().decode("utf-8", errors="replace"))[0])
    except OSError:
        return False
    if khoa is not None:
        with _KHOA_DEM_HTML:
            if _DEM_HTML is not None:
                _DEM_HTML[khoa] = kq
                _DEM_HTML_DA_DUNG.add(khoa)
                if not _DEM_HTML_DOI:
                    _DEM_HTML_DOI = True
                    atexit.register(_ghi_dem_html)
    return kq


def tep_toan_van_that(kho: Path, pm: str) -> list[Path]:
    """Tệp toàn văn THẬT của MỘT PMID: tên hợp lệ (TT-01) và — với HTML — qua cổng nội dung (TT-04). XML/PDF giữ quy tắc cũ."""
    return [q for ds in tep_toan_van(kho, pm).values() for q in ds if q.suffix != ".html" or la_html_toan_van(q)]


def bao_phu_cuc_bo(pmids: list[str], kho: Path | None = None, hom_nay: date | None = None) -> dict[str, str]:
    """Trạng thái từng PMID chỉ từ kho cục bộ (NGOẠI TUYẾN): oa_xml · oa_khac · tdm_nxb · phien_chrome · da_doc_trinh_duyet · bac_si_da_doc_truc_tiep ·
    khong_truy_cap · chua_co. «bac_si_da_doc_truc_tiep» xét TRƯỚC «khong_truy_cap»: bác sĩ đã đọc thì không còn là «không có quyền».
    Tệp chỉ được tính khi tên khớp nguyên mẫu hợp lệ (TT-01); HTML (`_UPW`, `_CHR`) phải qua cổng nội dung toàn văn (BH160, TT-04)."""
    kho, hom_nay = kho or KHO, hom_nay or date.today()
    ktc = _khong_truy_cap(kho, hom_nay)
    bsd = _bac_si_da_doc(kho)
    ra = {}
    for pm in pmids:
        that = {q.name.split("_", 1)[1].split(".", 1)[0] for q in tep_toan_van_that(kho, pm)}
        if any(x.startswith("PMC") for x in that):
            ra[pm] = "oa_xml"
        elif "UPW" in that:
            ra[pm] = "oa_khac"
        elif "WTDM" in that:
            ra[pm] = "tdm_nxb"
        elif "CHR" in that:
            ra[pm] = "phien_chrome"
        elif (kho / "trinh_duyet" / f"PMID-{pm}.json").exists():
            ra[pm] = "da_doc_trinh_duyet"
        elif pm in bsd:
            ra[pm] = "bac_si_da_doc_truc_tiep"
        elif pm in ktc:
            ra[pm] = "khong_truy_cap"
        else:
            ra[pm] = "chua_co"
    return ra


def pmid_da_phu(kho: Path | None = None, them=(), hom_nay: date | None = None) -> set[str]:
    """Tập PMID ĐÃ PHỦ (`TRANG_THAI_DA_PHU`) theo `bao_phu_cuc_bo` — xét mọi PMID có dấu vết trong kho (tệp ở gốc kho, hồ sơ
    `trinh_duyet/PMID-<n>.json`, sổ «bác sĩ đã đọc») cộng `them`. Sổ phủ DO-PHU-OA.md của gom đếm qua hàm này (W8, 15/10/2026 —
    trước đó đếm MỌI tệp `PMID-*` ⇒ trang giới thiệu kho, `_MCP.md`, tệp tạm đều thành «có toàn văn»): MỘT nguồn sự thật."""
    kho = kho or KHO
    ung = {str(x) for x in them}
    for q in list(Path(kho).glob("PMID-*")) + list((Path(kho) / "trinh_duyet").glob("PMID-*.json")):
        m = re.match(r"PMID-(\d{1,9})(?!\d)", q.name)
        if m:
            ung.add(m.group(1))
    ung |= set(_bac_si_da_doc(Path(kho)))
    tt = bao_phu_cuc_bo(sorted(ung), Path(kho), hom_nay)
    return {pm for pm, t in tt.items() if t in TRANG_THAI_DA_PHU}


# ── mạng (tiêm được trong test) ─────────────────────────────────────────────────────────────────────────────────────────
def _lay_json(url: str, lan: int = 3) -> dict:
    """GET JSON với User-Agent TRUNG THỰC + thử lại lùi dần (5xx/429/mạng); 4xx khác thì báo ngay. Nghỉ 0,35 s trước mỗi lời gọi."""
    import urllib.error  # noqa: PLC0415
    import urllib.request  # noqa: PLC0415
    loi: Exception | None = None
    for i in range(lan):
        time.sleep(0.35)
        try:
            rq = urllib.request.Request(url, headers={"User-Agent": "EBM-Copilot/1.0 (doc_toan_van_co_nguoi; bac si ca nhan)"})
            with urllib.request.urlopen(rq, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429:   # 429 = bị giới hạn tốc độ ⇒ thử lại như lỗi tạm
                raise
            loi = e
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            loi = e
        time.sleep(1.5 * (i + 1))
    raise loi if loi else RuntimeError("không lấy được")


def tra_epmc(pmid: str = "", doi: str = "") -> dict:
    """Europe PMC (công khai): pmcid, isOpenAccess, doi, fullTextUrlList — KHÔNG đọc trang nhà xuất bản."""
    q = f"EXT_ID:{pmid} AND SRC:MED" if pmid else f'DOI:"{doi}"'
    d = _lay_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search?resultType=core&format=json&pageSize=1&query="
                  + quote(q))
    kq = (d.get("resultList") or {}).get("result") or []
    return kq[0] if kq else {}


def tra_doi_dich(doi: str) -> str:
    """URL đích của DOI qua API handle của doi.org — không tải trang nhà xuất bản."""
    d = _lay_json("https://doi.org/api/handles/" + quote(doi, safe="/"))
    for v in d.get("values") or []:
        if v.get("type") == "URL":
            return (v.get("data") or {}).get("value", "")
    return ""


def duong_doc(pm: str, trang_thai: str, epmc: Callable[..., dict] = tra_epmc,
              doi_dich: Callable[[str], str] = tra_doi_dich, *, hom_nay: date | None = None,
              tep_uy_quyen: Path | None = None) -> dict:
    """Đường đọc của MỘT bài chưa có toàn văn: OA chưa gom / trình duyệt (URL + miền đã đo) / chưa rõ (lỗi mạng ≠ «không có»).

    NXB «cam» ⇒ «bác sĩ đọc trực tiếp», TRỪ KHI bác sĩ có uỷ quyền máy đọc còn hiệu lực cho đúng NXB đó ⇒ làn trình duyệt có người,
    gắn nhãn «BÁC SĨ UỶ QUYỀN MÁY ĐỌC (<ngày>)» (điều khoản NXB không đổi — quyết định của bác sĩ)."""
    if trang_thai != "chua_co":
        return {"pmid": pm, "cach": trang_thai}
    try:
        r = epmc(pmid=pm)
    except Exception as e:  # noqa: BLE001 — lỗi mạng phải hiện ra, không đọc thành «không có toàn văn»
        return {"pmid": pm, "cach": "chua_ro", "ly_do": f"Europe PMC lỗi {type(e).__name__}"}
    doi = (r.get("doi") or "").lower()
    tieu_de = r.get("title") or ""
    if r.get("pmcid") and r.get("isOpenAccess") == "Y":
        return {"pmid": pm, "doi": doi, "tieu_de": tieu_de, "cach": "oa_chua_gom", "pmcid": r["pmcid"],
                "ly_do": "có bản OA — chạy gom_toan_van_dashboard.py, không cần trình duyệt"}
    # Bản thảo tác giả NIH trên PMC (Europe PMC `authMan: "Y"`; gói PMC Cloud ghi `license_code: "TDM"`): bác sĩ quyết 15/10/2026
    # cho máy TẢI và ĐỌC toàn văn, KỂ CẢ bài của NXB «cam» (doctrine §2septies mục 1, ngoại lệ (b)) ⇒ xét TRƯỚC điều khoản NXB.
    # `gom_toan_van_dashboard.py` tải bản này (NCBI efetch; NCBI chặn ⇒ PMC Cloud S3) — không mở trang nhà xuất bản.
    if r.get("pmcid") and r.get("authMan") == "Y":
        return {"pmid": pm, "doi": doi, "tieu_de": tieu_de, "cach": "oa_chua_gom", "pmcid": r["pmcid"],
                "ly_do": "có bản thảo tác giả trên PMC (giấy phép TDM — bác sĩ cho máy tải/đọc 15/10/2026) — chạy "
                         "gom_toan_van_dashboard.py, không cần trình duyệt"}
    urls = ((r.get("fullTextUrlList") or {}).get("fullTextUrl")) or []
    mien_phi = [u for u in urls if u.get("availabilityCode") in ("F", "OA") and u.get("url")]
    url = mien_phi[0]["url"] if mien_phi else ""
    if not url and doi:
        try:
            url = doi_dich(doi)
        except Exception as e:  # noqa: BLE001
            return {"pmid": pm, "doi": doi, "tieu_de": tieu_de, "cach": "chua_ro", "ly_do": f"doi.org lỗi {type(e).__name__}"}
    if not url:
        return {"pmid": pm, "doi": doi, "tieu_de": tieu_de, "cach": "chua_ro", "ly_do": "không có DOI/URL toàn văn trong Europe PMC"}
    ten_nxb, dk = nxb_cua(doi, url, tieu_de)
    if dk and dk["ket_luan"] == "cam":
        uq = uy_quyen_bac_si(ten_nxb, hom_nay, tep_uy_quyen)
        if not uq:
            return {"pmid": pm, "doi": doi, "tieu_de": tieu_de, "cach": "bac_si_doc_truc_tiep", "url": url, "nxb": ten_nxb,
                    "ly_do": f"điều khoản {ten_nxb} cấm xử lý nội dung bằng AI/TDM — bác sĩ đọc trực tiếp; đường hợp lệ: {dk['duong_hop_le']}"}
        return {"pmid": pm, "doi": doi, "tieu_de": tieu_de, "cach": "trinh_duyet", "url": url, "mien": _mien(url),
                "mien_do_duoc": phan_loai_mien(url), "mien_phi": bool(mien_phi), "dieu_khoan": KET_LUAN_UY_QUYEN,
                "nxb": ten_nxb, "ngay_uy_quyen": uq["ngay"], "nhan_dieu_khoan": f"BÁC SĨ UỶ QUYỀN MÁY ĐỌC ({uq['ngay']})"}
    return {"pmid": pm, "doi": doi, "tieu_de": tieu_de, "cach": "trinh_duyet", "url": url, "mien": _mien(url),
            "mien_do_duoc": phan_loai_mien(url), "mien_phi": bool(mien_phi),
            "dieu_khoan": "da_kiem" if dk else "chua_kiem"}


def lap_phieu(pmids: list[str], *, ngoai_tuyen: bool, kho: Path | None = None, hom_nay: date | None = None,
              epmc: Callable[..., dict] = tra_epmc, doi_dich: Callable[[str], str] = tra_doi_dich,
              tep_uy_quyen: Path | None = None) -> list[dict]:
    bp = bao_phu_cuc_bo(pmids, kho, hom_nay)
    if ngoai_tuyen:
        return [{"pmid": pm, "cach": t} for pm, t in bp.items()]
    return [duong_doc(pm, t, epmc, doi_dich, hom_nay=hom_nay, tep_uy_quyen=tep_uy_quyen) for pm, t in bp.items()]


def in_phieu(phieu: list[dict]) -> None:
    da = [p for p in phieu if p["cach"] in TRANG_THAI_MAY_CO_TOAN_VAN]
    bs = [p for p in phieu if p["cach"] == "bac_si_da_doc_truc_tiep"]
    # Trung thực: bài bác sĩ đọc trực tiếp được tính ĐÃ PHỦ nhưng máy KHÔNG có toàn văn — đếm tách riêng, không cộng vào «máy có».
    print(f"Đã có toàn văn: {len(da)}/{len(phieu)} bài máy có toàn văn"
          + (f" + {len(bs)} bài bác sĩ đọc trực tiếp (máy KHÔNG có toàn văn các bài này)" if bs else "") + ".")
    if bs:
        print("\nBÁC SĨ ĐÃ ĐỌC TRỰC TIẾP (kết luận của bác sĩ ở toan_van_oa/trinh_duyet/bac-si-da-doc.jsonl): "
              + " · ".join(p["pmid"] for p in bs))
    doc_truc_tiep = [p for p in phieu if p["cach"] == "bac_si_doc_truc_tiep"]
    if doc_truc_tiep:
        print("\nBÁC SĨ ĐỌC TRỰC TIẾP — điều khoản NXB cấm xử lý nội dung bằng AI/TDM (Claude KHÔNG mở bài):")
        for ten in sorted({p.get("nxb", "?") for p in doc_truc_tiep}):
            dk = DIEU_KHOAN_NXB.get(ten, {})
            print(f"  ▸ {ten} — đường hợp lệ: {dk.get('duong_hop_le', '?')}")
            for p in (x for x in doc_truc_tiep if x.get("nxb", "?") == ten):
                print(f"      PMID {p['pmid']} · {p.get('tieu_de', '')[:80]}\n        {p.get('url', '')}")
    for nhan, cach in (("BÀI OA CHƯA GOM — chạy gom_toan_van_dashboard.py", "oa_chua_gom"),
                       ("CHƯA RÕ (lỗi mạng/thiếu định danh — KHÔNG phải «không có toàn văn»)", "chua_ro"),
                       ("ĐÃ BÁO KHÔNG CÓ QUYỀN ĐỌC (≤ 90 ngày)", "khong_truy_cap"),
                       ("CHƯA CÓ (chế độ ngoại tuyến — chạy lại có mạng để biết đường đọc)", "chua_co")):
        nhom = [p for p in phieu if p["cach"] == cach]
        if nhom:
            print(f"\n{nhan}: " + " · ".join(p["pmid"] + (f" ({p['ly_do']})" if p.get("ly_do") else "") for p in nhom))
    can = [p for p in phieu if p["cach"] == "trinh_duyet"]
    if can:
        print("\nCẦN TRÌNH DUYỆT CÓ BÁC SĨ (vượt chặn/đăng nhập MỘT lần mỗi miền):")
        for mien in sorted({p["mien"] for p in can}):
            nhom = [p for p in can if p["mien"] == mien]
            print(f"  ▸ {mien} — {nhom[0]['mien_do_duoc']}")
            for p in nhom:
                print(f"      PMID {p['pmid']}{' (miễn phí)' if p['mien_phi'] else ''} · {p['tieu_de'][:80]}\n        {p['url']}")
                if p.get("dieu_khoan") == "chua_kiem":
                    print("        ⚠ điều khoản NXB về AI/TDM CHƯA KIỂM — Claude đọc trang điều khoản trước (--huong-dan bước 2b)")
                elif p.get("dieu_khoan") == KET_LUAN_UY_QUYEN:
                    print(f"        ⚖ {p.get('nhan_dieu_khoan', 'BÁC SĨ UỶ QUYỀN MÁY ĐỌC')} — điều khoản {p.get('nxb', '?')} KHÔNG đổi; "
                          "quyết định và trách nhiệm điều khoản của bác sĩ. Chỉ qua Chrome của bác sĩ; hồ sơ khai `dieu_khoan` "
                          f"{{ket_luan: {KET_LUAN_UY_QUYEN}, ngay_uy_quyen: {p.get('ngay_uy_quyen', '?')}}}")
        print("\nQuy trình: python3 tools/doc_toan_van_co_nguoi.py --huong-dan")
    print("Cần bác sĩ kiểm chứng.")


# ── kiểm hồ sơ ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def _so(x) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _duyet_chuoi(x, duong: str = ""):
    if isinstance(x, str):
        yield duong, x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _duyet_chuoi(v, f"{duong}.{k}" if duong else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _duyet_chuoi(v, f"{duong}[{i}]")


def _duyet_khoa(x):
    if isinstance(x, dict):
        for k, v in x.items():
            yield k
            yield from _duyet_khoa(v)
    elif isinstance(x, list):
        for v in x:
            yield from _duyet_khoa(v)


def kiem_ho_so(hs: dict, hom_nay: date | None = None, kiem_tieu_de: Callable[[str], str | None] | None = None,
               tep_uy_quyen: Path | None = None) -> tuple[list[str], list[str], dict]:
    """(lỗi chặn, cảnh báo, thông tin) — CHỈ cấu trúc/nội dung, chưa gọi mạng. Lỗi ⇒ không ghi.

    NXB «cam»: CHỈ nhận khi (a) bác sĩ có uỷ quyền máy đọc còn hiệu lực cho ĐÚNG NXB đó (`uy_quyen_bac_si`, tệp `tep_uy_quyen`,
    mặc định EBM-Dashboards/dieu-khoan-bac-si-uy-quyen.json) VÀ (b) hồ sơ khai `dieu_khoan.ket_luan == "bac_si_uy_quyen"` kèm
    `dieu_khoan.ngay_uy_quyen` đúng ngày của mục uỷ quyền. Thiếu một ⇒ từ chối. Mọi kiểm khác không đổi."""
    hom_nay = hom_nay or date.today()
    loi: list[str] = []
    cb: list[str] = []
    uy_quyen: dict | None = None
    if not isinstance(hs, dict):
        return ["hồ sơ không phải đối tượng JSON"], [], {}
    pm, doi = str(hs.get("pmid") or "").strip(), str(hs.get("doi") or "").strip().lower()
    if pm and not re.fullmatch(r"\d{6,9}", pm):
        loi.append(f"pmid «{pm}» sai dạng")
    if doi and not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        loi.append(f"doi «{doi}» sai dạng")
    if not pm and not doi:
        loi.append("thiếu cả pmid lẫn doi — không truy nguyên được")
    if len((hs.get("tieu_de_bai") or "").strip()) < 15:
        loi.append("thiếu tieu_de_bai (để đối chiếu đúng bài)")
    url = hs.get("url_doc") or ""
    if not re.match(r"https?://", url):
        loi.append("url_doc phải là http(s)")
    elif any(_mien(url).endswith(m) for m in MIEN_TONG_HOP):
        loi.append("url_doc là bản TỔNG HỢP có bản quyền (DynaMed/UpToDate…) — chỉ dùng để tìm nghiên cứu gốc, không phải toàn văn")
    ten_nxb, dk = nxb_cua(doi, url, " ".join(str(hs.get(k) or "") for k in ("tieu_de_bai", "tieu_de_trang")))
    if dk and dk["ket_luan"] == "cam":
        kd = hs.get("dieu_khoan") if isinstance(hs.get("dieu_khoan"), dict) else {}
        uq = uy_quyen_bac_si(ten_nxb, hom_nay, tep_uy_quyen)
        if uq and kd.get("ket_luan") == KET_LUAN_UY_QUYEN and str(kd.get("ngay_uy_quyen") or "") == uq["ngay"]:
            uy_quyen = {"nxb": ten_nxb, "ngay": uq["ngay"], "can_cu": uq.get("can_cu", ""), "pham_vi": uq.get("pham_vi", ""),
                        "het_han": uq.get("het_han") or ""}
        elif uq:
            loi.append(f"điều khoản {ten_nxb} cấm dùng nội dung với công cụ AI/TDM trừ khi có giấy phép/thuê bao/sự cho phép — bác sĩ "
                       f"ĐÃ uỷ quyền máy đọc ngày {uq['ngay']} nhưng hồ sơ phải khai `dieu_khoan` {{ket_luan: {KET_LUAN_UY_QUYEN}, "
                       f"ngay_uy_quyen: {uq['ngay']}}} (đúng ngày trong {TEN_TEP_UY_QUYEN}) — KHÔNG nạp")
        else:
            loi.append(f"điều khoản {ten_nxb} cấm dùng nội dung với công cụ AI/TDM (đọc {dk['doc_luc']}: {dk['nguon']}) — KHÔNG nạp; "
                       f"bác sĩ đọc trực tiếp, đường hợp lệ: {dk['duong_hop_le']}")
            if kd.get("ket_luan") == KET_LUAN_UY_QUYEN:
                loi.append(f"hồ sơ khai `{KET_LUAN_UY_QUYEN}` nhưng KHÔNG có uỷ quyền còn hiệu lực của bác sĩ cho {ten_nxb} trong "
                           f"EBM-Dashboards/{TEN_TEP_UY_QUYEN} — agent KHÔNG tự ghi uỷ quyền khi bác sĩ chưa nói rõ trong chat")
    elif not dk:
        kd = hs.get("dieu_khoan") if isinstance(hs.get("dieu_khoan"), dict) else {}
        if kd.get("ket_luan") not in _KET_LUAN_DIEU_KHOAN_NHAN or not re.match(r"https?://", str(kd.get("url") or "")) \
                or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(kd.get("doc_luc") or "")):
            loi.append("nhà xuất bản CHƯA KIỂM điều khoản về AI/TDM — đọc trang điều khoản trước rồi khai `dieu_khoan` "
                       "{url, doc_luc, ket_luan: cho_phep | giay_phep_cc, trich ≤ 15 từ}; cấm hoặc không rõ ⇒ dừng, bác sĩ đọc trực tiếp")
    td = (hs.get("tieu_de_trang") or "").strip()
    ly = (kiem_tieu_de(td) if kiem_tieu_de else None) or (
        None if len(td) >= 10 and not _TIEU_DE_CAM_DU_PHONG.search(td) else f"tiêu đề trang «{td[:60]}» là trang chặn/lỗi/quá ngắn")
    if ly:
        loi.append(ly)
    if _TIEU_DE_DANG_NHAP.search(td):
        loi.append(f"tiêu đề trang «{td[:60]}» là trang ĐĂNG NHẬP/MUA BÀI — toàn văn chưa hiện")
    try:
        dl = date.fromisoformat(str(hs.get("doc_luc") or "")[:10])
        if dl > hom_nay:
            loi.append("doc_luc ở tương lai")
        elif (hom_nay - dl).days > HAN_DOC_LUC_NGAY:
            loi.append(f"doc_luc cũ hơn {HAN_DOC_LUC_NGAY} ngày — đọc lại trang rồi nạp")
    except ValueError:
        loi.append("doc_luc phải là ngày ISO (YYYY-MM-DD)")
    if hs.get("nguon_truy_cap") not in _NGUON_TRUY_CAP:
        loi.append(f"nguon_truy_cap phải thuộc {sorted(_NGUON_TRUY_CAP)}")
    if hs.get("gap_chan") and hs.get("nguoi_vuot_chan") != "bac_si":
        loi.append("gap_chan=true thì nguoi_vuot_chan phải là «bac_si» — Claude KHÔNG tự vượt kiểm tra chống bot")
    if not re.fullmatch(r"[0-9a-f]{64}", str(hs.get("sha256_toan_van") or "")):
        loi.append("sha256_toan_van phải là 64 ký tự hex (tính trong trình duyệt)")
    n = _so(hs.get("so_ky_tu_toan_van"))
    if n is None or n < TOI_THIEU_KY_TU:
        loi.append(f"so_ky_tu_toan_van < {TOI_THIEU_KY_TU} — gần như chắc chỉ là trang đích/tóm tắt, chưa phải toàn văn")
    loai = hs.get("loai_tai_lieu")
    if loai not in _LOAI:
        loi.append(f"loai_tai_lieu phải thuộc {sorted(_LOAI)}")
    # Bản quyền: không chép nguyên văn dài, không có khoá chứa toàn văn.
    cam = sorted({k for k in _duyet_khoa(hs) if str(k).casefold() in _KHOA_CAM})
    if cam:
        loi.append(f"hồ sơ có khoá chứa toàn văn {cam} — chỉ ghi trích xuất có cấu trúc")
    for duong, s in _duyet_chuoi(hs):
        if len(s) > TRAN_CHUOI:
            loi.append(f"{duong} dài {len(s)} ký tự (> {TRAN_CHUOI}) — nghi chép nguyên văn; viết lại bằng lời của Claude")
        if any(p.search(s) for p in _PII) and duong not in ("url_doc", "doi", "pmid", "sha256_toan_van", "doc_luc"):
            loi.append(f"{duong} có chuỗi giống thông tin định danh (email/điện thoại/số 12 chữ) — KHÔNG PII")
    trich = [x for x in (hs.get("ket_qua") or []) if isinstance(x, dict) and (x.get("trich_ngan") or "").strip()]
    if len(trich) > TRAN_SO_TRICH:
        loi.append(f"{len(trich)} lần trích nguyên văn (> {TRAN_SO_TRICH})")
    for i, x in enumerate(trich):
        if len(x["trich_ngan"].split()) > TRAN_TU_TRICH:
            loi.append(f"ket_qua[{i}].trich_ngan > {TRAN_TU_TRICH} từ")
    # Con số.
    kq = hs.get("ket_qua") or []
    if not isinstance(kq, list):
        loi.append("ket_qua phải là danh sách")
        kq = []
    for i, x in enumerate(kq):
        if not isinstance(x, dict):
            loi.append(f"ket_qua[{i}] không phải đối tượng")
            continue
        if not (x.get("ket_cuc") or "").strip():
            loi.append(f"ket_qua[{i}] thiếu ket_cuc")
        if not (x.get("vi_tri") or "").strip():
            loi.append(f"ket_qua[{i}] thiếu vi_tri (Bảng/Hình/đoạn) — bác sĩ không đối chiếu được")
        cs = str(x.get("chi_so") or "").strip().upper()
        g, lo, hi = _so(x.get("gia_tri")), _so(x.get("ci_duoi")), _so(x.get("ci_tren"))
        if not cs or g is None:
            loi.append(f"ket_qua[{i}] thiếu chi_so hoặc gia_tri (số)")
            continue
        if (lo is None) != (hi is None):
            loi.append(f"ket_qua[{i}] CI thiếu một đầu")
        if lo is not None and hi is not None and not lo <= g <= hi:
            loi.append(f"ket_qua[{i}] gia_tri {g} nằm ngoài CI [{lo}; {hi}] — chép sai số?")
        if cs in _TY_SO and (g <= 0 or (lo is not None and lo <= 0)):
            loi.append(f"ket_qua[{i}] tỷ số {cs} phải > 0")
        p = x.get("p")
        if p not in (None, ""):
            ps = _so(p)
            if ps is not None:
                if not 0 <= ps <= 1:
                    loi.append(f"ket_qua[{i}] p={ps} ngoài [0;1]")
            elif not re.fullmatch(r"\s*[<>≤≥=]?\s*0?[.,]\d+\s*", str(p)):
                loi.append(f"ket_qua[{i}] p «{p}» sai dạng")
    kc = hs.get("khuyen_cao") or []
    for i, x in enumerate(kc if isinstance(kc, list) else []):
        if not isinstance(x, dict) or not (x.get("tom_tat") or "").strip() or not (x.get("muc") or "").strip() \
                or not (x.get("vi_tri") or "").strip():
            loi.append(f"khuyen_cao[{i}] cần đủ tom_tat · muc (mức/lớp khuyến cáo NGUYÊN BẢN) · vi_tri")
        elif len(x["tom_tat"]) > TRAN_TOM_TAT_KC:
            loi.append(f"khuyen_cao[{i}].tom_tat > {TRAN_TOM_TAT_KC} ký tự")
    # Độ đầy đủ (không chặn — quyết định trần đề xuất).
    pp = hs.get("phuong_phap") if isinstance(hs.get("phuong_phap"), dict) else {}
    thieu = [k for k in _MUC_DU.get(loai, _MUC_DU_MAC_DINH) if not (pp.get(k) or "").strip()]
    if loai == "guideline":
        if not kc:
            thieu.append("khuyen_cao")
    elif not kq:
        thieu.append("ket_qua")
    for k in ("han_che", "tai_tro_coi"):
        if not (hs.get(k) or "").strip():
            thieu.append(k)
    if thieu:
        cb.append(f"thiếu {', '.join(thieu)} ⇒ độ đầy đủ «partial» (thẻ giữ trần «Cân nhắc»)")
    if td and do_giong(td, hs.get("tieu_de_bai") or "") < 0.2:
        cb.append("tiêu đề trang ít trùng tiêu đề bài — kiểm lại đã mở đúng bài chưa")
    tt = {"do_day_du": "partial" if thieu else "full", "thieu_muc": thieu}
    if uy_quyen:
        tt["uy_quyen"] = uy_quyen
    return loi, cb, tt


def xac_minh_dinh_danh(hs: dict, xac_minh: Callable[[dict], dict]) -> tuple[str | None, dict]:
    """Định danh phải XÁC MINH ĐƯỢC qua cơ quan đăng ký và khớp tiêu đề; bài đã rút ⇒ chặn. Trả (lỗi hoặc None, kết quả)."""
    b = {"_nguon": "doc_toan_van_co_nguoi", "title": hs.get("tieu_de_bai") or "", "tac_gia": "", "journal": "",
         "year": None, "doi": (hs.get("doi") or "").lower(), "pmid": str(hs.get("pmid") or ""), "loai": ""}
    kq = xac_minh(b)
    if kq.get("ket_qua") == "bi_rut_bai":
        return "🔴 bài ĐÃ BỊ RÚT theo cơ quan đăng ký — không nạp; báo bác sĩ (alerts/)", kq
    if kq.get("ket_qua") != "xac_minh_duoc":
        return f"định danh không xác minh được ({kq.get('ket_qua')}: {kq.get('ly_do', '')}) — không nạp", kq
    tieu_de_dk = kq.get("title") or ""
    if tieu_de_dk and do_giong(tieu_de_dk, b["title"]) < 0.5:
        return f"tieu_de_bai lệch tiêu đề cơ quan đăng ký («{tieu_de_dk[:70]}») — nhầm bài?", kq
    return None, kq


def _ten_tep(hs: dict) -> str:
    pm = str(hs.get("pmid") or "").strip()
    return f"PMID-{pm}" if pm else "DOI-" + re.sub(r"[^0-9a-z]+", "_", (hs.get("doi") or "").lower()).strip("_")


def ban_doc_md(hs: dict, kiem: dict) -> str:
    pp = hs.get("phuong_phap") or {}
    nhan = {"thiet_ke": "Thiết kế", "quan_the": "Quần thể", "can_thiep_so_sanh": "Can thiệp / so sánh", "ket_cuc_chinh": "Kết cục chính",
            "ngau_nhien_lam_mu": "Ngẫu nhiên hoá / làm mù", "dang_ky": "Mã đăng ký", "nguy_co_sai_lech": "Nguy cơ sai lệch",
            "di_bien": "Dị biệt (heterogeneity)"}
    d = [f"# Đọc sâu toàn văn — {_ten_tep(hs).replace('-', ' ', 1)}"]
    uq = kiem.get("uy_quyen") or {}
    if uq:
        # Hồ sơ của NXB «cam» chỉ tới được đây qua uỷ quyền của bác sĩ ⇒ dòng ĐẦU của thân bản đọc nói rõ căn cứ (không viết như NXB cho phép).
        d.append("\n> " + DONG_QUYET_DINH.format(ngay=uq["ngay"], nxb=uq["nxb"]))
    d += [f"\n> Đọc qua TRÌNH DUYỆT CÓ BÁC SĨ ngày {hs['doc_luc']} (bài KHÔNG có bản OA; trang «{hs['tieu_de_trang'][:90]}»). "
          "Trích xuất CÓ CẤU TRÚC do phiên Claude ghi — KHÔNG nguyên văn (bản quyền nhà xuất bản); mỗi con số kèm vị trí trong bài "
          f"để đối chiếu. SHA-256 văn bản trang (tính trong trình duyệt): `{hs['sha256_toan_van'][:16]}…` · "
          f"{int(hs['so_ky_tu_toan_van'])} ký tự. Độ đầy đủ: **{kiem['do_day_du']}**"
          + (f" (thiếu: {', '.join(kiem['thieu_muc'])})" if kiem["thieu_muc"] else "") + ". **Cần bác sĩ kiểm chứng.**\n",
          f"**{hs['tieu_de_bai']}**" + (f" · doi:{hs['doi']}" if hs.get("doi") else "") + f"  \nNguồn đọc: {hs['url_doc']}"]
    co_pp = [(nhan.get(k, k), v) for k, v in pp.items() if (v or "").strip()]
    if co_pp:
        d.append("\n## Phương pháp (lời Claude, không nguyên văn)\n")
        d += [f"- **{k}:** {v}" for k, v in co_pp]
    if hs.get("ket_qua"):
        d.append("\n## Hiệu số — chép đúng như bài báo cáo\n")
        for x in hs["ket_qua"]:
            ci = f" (95% CI {x['ci_duoi']}–{x['ci_tren']})" if _so(x.get("ci_duoi")) is not None else ""
            p = f", p {x['p']}" if x.get("p") not in (None, "") else ""
            tr = f" — «{x['trich_ngan']}»" if (x.get("trich_ngan") or "").strip() else ""
            d.append(f"- {x['ket_cuc']}{' · ' + x['nhom'] if x.get('nhom') else ''}: {x['chi_so']} {x['gia_tri']}{ci}{p} "
                     f"[{x['vi_tri']}]{tr}")
    if hs.get("khuyen_cao"):
        d.append("\n## Khuyến cáo — mức/lớp NGUYÊN BẢN của nguồn\n")
        d += [f"- {x['tom_tat']} — **{x['muc']}** [{x['vi_tri']}]" for x in hs["khuyen_cao"]]
    for k, t in (("han_che", "Hạn chế"), ("tai_tro_coi", "Tài trợ & xung đột lợi ích"), ("ghi_chu", "Ghi chú")):
        if (hs.get(k) or "").strip():
            d.append(f"\n## {t}\n\n{hs[k]}")
    d.append("\n---\n*Bản trích phục vụ thẩm định — quyết định lâm sàng qua Cổng A của bác sĩ. Toàn văn KHÔNG tự nâng đề xuất. "
             "Không PII.*\n")
    return "\n".join(d)


def _tuong_doi(tep: Path) -> str:
    try:
        return str(tep.relative_to(REPO))
    except ValueError:
        return str(tep)


def _ghi_nguyen_tu(tep: Path, noi_dung: str) -> None:
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_name(tep.name + f".tam-{os.getpid()}")
    tam.write_text(noi_dung, encoding="utf-8", newline="\n")
    os.replace(tam, tep)


def nap(hs: dict, *, ghi: bool, xac_minh: Callable[[dict], dict] | None, kho: Path | None = None,
        hom_nay: date | None = None, kiem_tieu_de: Callable[[str], str | None] | None = None,
        tep_uy_quyen: Path | None = None) -> tuple[int, list[str]]:
    """Kiểm → xác minh → (nếu --ghi) ghi JSON + bản đọc. Trả (mã thoát, dòng báo)."""
    kho, hom_nay = kho or KHO, hom_nay or date.today()
    loi, cb, kiem = kiem_ho_so(hs, hom_nay, kiem_tieu_de, tep_uy_quyen)
    bao = [f"✗ {x}" for x in loi] + [f"🟡 {x}" for x in cb]
    if not loi and kiem.get("uy_quyen"):
        uq = kiem["uy_quyen"]
        bao.append(f"⚖ {uq['nxb']}: nạp theo QUYẾT ĐỊNH của bác sĩ ngày {uq['ngay']} — điều khoản NXB không đổi; trách nhiệm điều "
                   "khoản thuộc bác sĩ")
    pm = str(hs.get("pmid") or "").strip() if isinstance(hs, dict) else ""
    # Cùng nguồn sự thật `bao_phu_cuc_bo` (TT-01/TT-04, 15/10/2026): tệp tạm, trang giới thiệu kho lưu trữ `_UPW.html` KHÔNG chặn
    # làn trình duyệt — trước đó glob `_UPW.*` coi chúng là «đã có toàn văn OA» nên bài đó không bao giờ nạp được hồ sơ.
    tt_kho = bao_phu_cuc_bo([pm], kho, hom_nay)[pm] if re.fullmatch(r"\d{1,9}", pm) else ""
    if tt_kho in ("oa_xml", "oa_khac"):
        loi.append("đã có toàn văn OA trong kho — dùng doc_sau_toan_van.py, không cần làn trình duyệt")
        bao.append(f"✗ {loi[-1]}")
    elif tt_kho == "tdm_nxb":
        loi.append("đã có toàn văn qua kênh TDM của NXB (PMID-<n>_WTDM.pdf) — đọc tệp đó, không mở bài bằng trình duyệt")
        bao.append(f"✗ {loi[-1]}")
    if loi:
        return 3, bao + ["TỪ CHỐI — chưa ghi gì."]
    if xac_minh is None:
        bao.append("⚪ chưa xác minh định danh (engine vắng) — chạy thử dừng ở đây" + (", KHÔNG ghi" if ghi else ""))
        return (2 if ghi else 0), bao
    try:
        ly, kq = xac_minh_dinh_danh(hs, xac_minh)
    except Exception as e:  # noqa: BLE001 — không xác minh được ≠ đạt
        bao.append(f"⚪ xác minh lỗi {type(e).__name__} — KHÔNG ghi")
        return 2, bao
    if ly:
        return 3, bao + [f"✗ {ly}", "TỪ CHỐI — chưa ghi gì."]
    kiem = {**kiem, "ngay_nap": hom_nay.isoformat(), "cong_cu": "tools/doc_toan_van_co_nguoi.py",
            "xac_minh": {"ket_qua": kq.get("ket_qua"), "ly_do": kq.get("ly_do", ""), "pmid": kq.get("pmid", ""),
                         "doi": kq.get("doi", "")}}
    bao.append(f"✓ đạt kiểm · xác minh {kq.get('ket_qua')} · độ đầy đủ {kiem['do_day_du']}")
    if not ghi:
        return 0, bao + ["(chạy thử — thêm --ghi để ghi vào kho)"]
    ban = {**hs, "pmid": pm, "doi": (hs.get("doi") or kq.get("doi") or "").lower(), "kiem": kiem, "trang_thai": "CANDIDATE",
           "can_bac_si_kiem_chung": True}
    ten = _ten_tep(ban)
    tep = kho / "trinh_duyet" / f"{ten}.json"
    if tep.exists():
        cu = tep.with_name(f"{ten}.{datetime.now():%Y%m%d-%H%M%S}.json.cu")
        os.replace(tep, cu)
        bao.append(f"  (bản cũ giữ ở {cu.name})")
    _ghi_nguyen_tu(tep, json.dumps(ban, ensure_ascii=False, indent=2) + "\n")
    md = (kho / "doc_sau" / f"{ten}.md") if pm else (kho / "trinh_duyet" / f"{ten}.md")
    _ghi_nguyen_tu(md, ban_doc_md(ban, kiem))
    bao.append(f"✓ đã ghi {_tuong_doi(tep)}")
    bao.append(f"✓ bản đọc {md.name} — gói tuần bước 4b đọc như bản OA")
    return 0, bao


def danh_dau_khong_truy_cap(pm: str, ly_do: str, kho: Path | None = None, hom_nay: date | None = None,
                            doi: str | None = None) -> int:
    """Ghi nối «bác sĩ không có quyền đọc» vào `trinh_duyet/khong-truy-cap.jsonl`. Mã: 0 đã ghi · 2 kho vắng (KHÔNG ĐO ĐƯỢC —
    không tự tạo kho; TT-05 15/10/2026: trước đó mkdir(parents=True) dựng kho ma ở worktree/phiên Cloud, quyết định của bác sĩ rơi
    vào thư mục không ai đọc, còn chốt ⚪ của công cụ đọc bị lật thành kết quả đo — đồng nhất với `danh_dau_bac_si_da_doc`)."""
    kho, hom_nay = kho or KHO, hom_nay or date.today()
    if not kho.is_dir():
        return 2
    tep = kho / "trinh_duyet" / "khong-truy-cap.jsonl"
    tep.parent.mkdir(parents=True, exist_ok=True)
    with open(tep, "a", encoding="utf-8", newline="\n") as f:
        dong = {"pmid": pm, "ngay": hom_nay.isoformat(), "ly_do": ly_do}
        if doi:  # 18/11/2026: tài liệu chỉ có DOI — `pm` rỗng, khoá đọc lại là «doi:<chữ thường>»
            dong = {"pmid": None, "doi": doi.strip().lower(), "ngay": hom_nay.isoformat(), "ly_do": ly_do}
        f.write(json.dumps(dong, ensure_ascii=False) + "\n")
    return 0


def kiem_ghi_chu_bac_si(ghi_chu: str | None) -> list[str]:
    """Lỗi chặn của ghi chú «bác sĩ đã đọc trực tiếp» (rỗng = đạt). Ghi KẾT LUẬN của bác sĩ, không chép nội dung bài."""
    s = (ghi_chu or "").strip()
    loi = []
    if len(s) < GHI_CHU_BAC_SI_MIN:
        loi.append(f"--ghi-chu bắt buộc, ≥ {GHI_CHU_BAC_SI_MIN} ký tự — kết luận bằng lời của bác sĩ")
    elif len(s) > GHI_CHU_BAC_SI_MAX:
        loi.append(f"--ghi-chu dài {len(s)} ký tự (> {GHI_CHU_BAC_SI_MAX}) — chỉ ghi KẾT LUẬN của bác sĩ, KHÔNG chép nội dung bài")
    if la_chu_giu_cho(s):
        loi.append("--ghi-chu còn CHỮ GIỮ CHỖ của lệnh mẫu («<…>», «…», [CẦN …]) — thay bằng kết luận thật bằng lời của bác sĩ")
    if any(p.search(s) for p in _PII):
        loi.append("--ghi-chu có chuỗi giống thông tin định danh (email/điện thoại/số 12 chữ) — KHÔNG PII")
    return loi


def danh_dau_bac_si_da_doc(pm: str, ghi_chu: str | None, *, ghi: bool, kho: Path | None = None,
                           hom_nay: date | None = None) -> tuple[int, list[str]]:
    """Ghi nối «bác sĩ đã đọc trực tiếp» vào `trinh_duyet/bac-si-da-doc.jsonl`. Mặc định chạy thử; `ghi=True` mới ghi.

    Mã: 0 đạt (đã ghi / chạy thử) · 2 kho vắng (KHÔNG ĐO ĐƯỢC, không tự tạo kho) · 3 từ chối. Bản ghi KHÔNG hết hạn."""
    kho, hom_nay = kho or KHO, hom_nay or date.today()
    pm = str(pm or "").strip()
    loi = ([] if re.fullmatch(r"\d{6,9}", pm) else [f"PMID «{pm}» sai dạng (6–9 chữ số)"]) + kiem_ghi_chu_bac_si(ghi_chu)
    if loi:
        return 3, [f"✗ {x}" for x in loi] + ["TỪ CHỐI — chưa ghi gì."]
    ban = {"pmid": pm, "ngay": hom_nay.isoformat(), "ghi_chu": (ghi_chu or "").strip(), "nguon": "bac_si_doc_truc_tiep"}
    bao = [f"✓ PMID {pm}: ghi chú đạt kiểm ({len(ban['ghi_chu'])} ký tự) — thẻ sẽ thành «BÁC SĨ ĐÃ ĐỌC TRỰC TIẾP» "
           "(máy vẫn KHÔNG có toàn văn; không hết hạn)"]
    if not ghi:
        return 0, bao + ["(chạy thử — thêm --ghi để ghi vào kho)"]
    if not kho.is_dir():
        return 2, bao + [f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {kho} (EBM-Dashboards/ vắng ở cây này) — KHÔNG ghi"]
    tep = kho / "trinh_duyet" / "bac-si-da-doc.jsonl"
    tep.parent.mkdir(parents=True, exist_ok=True)
    with open(tep, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ban, ensure_ascii=False) + "\n")
    return 0, bao + [f"✓ đã ghi {_tuong_doi(tep)}"]


def ghi_uy_quyen(nxb: str, can_cu: str | None, *, pham_vi: str | None = None, het_han: str | None = None, ghi: bool = False,
                 tep: Path | None = None, hom_nay: date | None = None) -> tuple[int, list[str]]:
    """Ghi QUYẾT ĐỊNH của bác sĩ cho máy đọc toàn văn bài của một NXB «cam» (mặc định chạy thử; `ghi=True` mới ghi).

    `can_cu` = NGUYÊN VĂN lời bác sĩ trong chat (≥ 10 ký tự, không PII). Chỉ nhận khoá «cam» của DIEU_KHOAN_NXB. Mã: 0 đạt (đã ghi /
    chạy thử) · 2 thư mục EBM-Dashboards vắng (không tự tạo) · 3 từ chối (kể cả tệp quyết định có mà hỏng — KHÔNG ghi đè)."""
    hom_nay = hom_nay or date.today()
    tep = Path(tep) if tep else tep_uy_quyen_mac_dinh()
    cam = [k for k, v in DIEU_KHOAN_NXB.items() if v.get("ket_luan") == "cam"]
    loi: list[str] = []
    dk = DIEU_KHOAN_NXB.get(nxb or "")
    if not dk or dk.get("ket_luan") != "cam":
        loi.append(f"NXB «{nxb}» không phải khoá «cấm» của DIEU_KHOAN_NXB — chỉ nhận đúng một trong: " + " · ".join(f"«{k}»" for k in cam))
    cc = (can_cu or "").strip()
    if len(cc) < CAN_CU_UY_QUYEN_MIN:
        loi.append(f"--can-cu bắt buộc, ≥ {CAN_CU_UY_QUYEN_MIN} ký tự — NGUYÊN VĂN lời bác sĩ trong chat (agent không tự soạn)")
    elif any(p.search(cc) for p in _PII):
        loi.append("--can-cu có chuỗi giống thông tin định danh (email/điện thoại/số 12 chữ) — KHÔNG PII")
    if la_chu_giu_cho(cc):
        loi.append("--can-cu còn CHỮ GIỮ CHỖ của lệnh mẫu — phải là NGUYÊN VĂN lời bác sĩ trong chat")
    hh = None
    if het_han not in (None, ""):
        hh = _ngay_iso(het_han)
        if hh is None or hh < hom_nay:
            loi.append(f"--het-han «{het_han}» phải là ngày ISO (YYYY-MM-DD) từ hôm nay trở đi")
    if loi:
        return 3, [f"✗ {x}" for x in loi] + ["TỪ CHỐI — chưa ghi gì."]
    muc = {"nxb": nxb, "ngay": hom_nay.isoformat(), "can_cu": cc,
           "pham_vi": (pham_vi or "").strip() or (f"Claude đọc toàn văn bài {nxb} mà bác sĩ có quyền truy cập, chỉ qua Chrome của bác "
                                                  "sĩ, để tóm tắt và lập hồ sơ trích xuất có cấu trúc (trích ≤ 15 từ, không lưu toàn văn)")}
    if hh:
        muc["het_han"] = hh.isoformat()
    muc["dieu_khoan_nxb_khong_doi"] = {"nguon": dk.get("nguon", ""), "doc_luc": dk.get("doc_luc", ""), "trich": dk.get("trich", "")}
    muc["ghi_boi"] = "tools/doc_toan_van_co_nguoi.py --ghi-uy-quyen"
    bao = [f"⚖ Đây là quyết định của bác sĩ — trách nhiệm điều khoản thuộc bác sĩ. Điều khoản {nxb} KHÔNG đổi "
           f"(«{dk.get('trich', '')}» — {dk.get('nguon', '')}); đây KHÔNG phải «NXB cho phép».",
           "  mục sẽ ghi: " + json.dumps(muc, ensure_ascii=False)]
    if not ghi:
        return 0, bao + [f"(chạy thử — thêm --ghi để ghi vào {_tuong_doi(tep)})"]
    if not tep.parent.is_dir():
        return 2, bao + [f"⚪ KHÔNG ĐO ĐƯỢC — không thấy thư mục {tep.parent} — KHÔNG ghi (không tự tạo thư mục)"]
    if tep.exists():
        try:
            d = json.loads(tep.read_text(encoding="utf-8"))
            if not isinstance(d, dict) or not isinstance(d.get("muc"), list):
                raise ValueError("sai cấu trúc (cần {\"muc\": [...]})")
        except (OSError, ValueError) as e:
            return 3, bao + [f"✗ tệp quyết định {tep.name} có mà KHÔNG đọc được ({type(e).__name__}) — KHÔNG ghi đè; bác sĩ xem lại tệp"]
    else:
        d = {"_about": _ABOUT_UY_QUYEN, "muc": []}
    d["muc"].append(muc)
    _ghi_nguyen_tu(tep, json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    return 0, bao + [f"✓ đã ghi {_tuong_doi(tep)} — phiếu xếp bài {nxb} vào làn trình duyệt có người, nhãn "
                     f"«BÁC SĨ UỶ QUYỀN MÁY ĐỌC ({muc['ngay']})»"]


def _kiem_tieu_de_cua_cong():
    try:
        return _nap_mo_dun("_dtv_xntd", "xac_nhan_trinh_duyet.py").kiem_tieu_de
    except Exception:  # noqa: BLE001 — vắng thì dùng mẫu dự phòng trong kiem_ho_so
        return None


def _xac_minh_engine():
    try:
        return _nap_mo_dun("_dtv_tctk", "tra_cuu_co_tai_khoan.py").tao_xac_minh_engine()
    except Exception:  # noqa: BLE001 — engine vắng ⇒ None (chạy thử được, --ghi bị từ chối mã 2)
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đọc toàn văn bài KHÔNG mở qua trình duyệt có bác sĩ (phiếu · quy trình · nạp hồ sơ)")
    ap.add_argument("--queue", nargs="*", default=[], help="gói tuần queue/tuan-*.md — lấy PMID trên thẻ")
    ap.add_argument("--pmid", nargs="*", default=[])
    ap.add_argument("--ngoai-tuyen", action="store_true", help="chỉ soi kho cục bộ, không gọi Europe PMC/doi.org")
    ap.add_argument("--huong-dan", action="store_true")
    ap.add_argument("--mau", action="store_true")
    ap.add_argument("--nap", type=Path, help="hồ sơ trích xuất JSON do phiên Claude soạn")
    ap.add_argument("--ghi", action="store_true",
                    help="cùng --nap / --bac-si-da-doc / --ghi-uy-quyen: ghi thật (mặc định chạy thử)")
    ap.add_argument("--khong-truy-cap", metavar="PMID|DOI",
                    help="ghi «không có quyền đọc»; tài liệu chỉ có DOI (vd TLTK đề tài) ghi bằng DOI «10.xxxx/…»")
    ap.add_argument("--ly-do", default="")
    ap.add_argument("--bac-si-da-doc", metavar="PMID",
                    help="NXB cấm AI/TDM: bác sĩ đã tự đọc bài — ghi kết luận (cần --ghi-chu; mặc định chạy thử)")
    ap.add_argument("--ghi-chu", default=None,
                    help=f"kết luận bằng lời bác sĩ, {GHI_CHU_BAC_SI_MIN}–{GHI_CHU_BAC_SI_MAX} ký tự, không PII, KHÔNG chép nội dung bài")
    ap.add_argument("--ghi-uy-quyen", metavar="NXB",
                    help="ghi QUYẾT ĐỊNH của bác sĩ cho máy đọc bài của một NXB «cấm» (đúng khoá DIEU_KHOAN_NXB; cần --can-cu; "
                         "mặc định chạy thử) — trách nhiệm điều khoản thuộc bác sĩ")
    ap.add_argument("--can-cu", default=None, help=f"NGUYÊN VĂN lời bác sĩ trong chat (≥ {CAN_CU_UY_QUYEN_MIN} ký tự)")
    ap.add_argument("--pham-vi", default=None, help="phạm vi uỷ quyền (mặc định: đọc qua Chrome của bác sĩ, chỉ hồ sơ tóm lược)")
    ap.add_argument("--het-han", default=None, help="ngày hết hạn uỷ quyền YYYY-MM-DD (tuỳ chọn)")
    a = ap.parse_args(argv)
    if a.huong_dan:
        print(HUONG_DAN)
        return 0
    if a.mau:
        print(json.dumps(MAU, ensure_ascii=False, indent=2))
        return 0
    if a.khong_truy_cap:
        la_doi = bool(re.fullmatch(r"10\.\d{4,9}/\S+", a.khong_truy_cap))
        if not (la_doi or re.fullmatch(r"\d{6,9}", a.khong_truy_cap)) or not a.ly_do.strip():
            print("✗ cần PMID hoặc DOI đúng dạng và --ly-do (vd «tạp chí đòi mua bài, bác sĩ không có quyền»)")
            return 3
        if la_chu_giu_cho(a.ly_do):
            print("✗ --ly-do còn CHỮ GIỮ CHỖ của lệnh mẫu («<…>», «…») — ghi lý do thật (vd «tạp chí đòi mua bài») — TỪ CHỐI, chưa ghi gì")
            return 3
        if danh_dau_khong_truy_cap(None if la_doi else a.khong_truy_cap, a.ly_do.strip(),
                                   doi=a.khong_truy_cap if la_doi else None) != 0:
            print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {KHO} (EBM-Dashboards/ vắng ở cây này) — KHÔNG ghi (không tự tạo kho)")
            return 2
        print(f"✓ {'DOI' if la_doi else 'PMID'} {a.khong_truy_cap}: ghi «không có quyền đọc» — không nhắc lại "
              f"{HAN_KHONG_TRUY_CAP_NGAY} ngày.")
        return 0
    if a.bac_si_da_doc is not None:
        ma, bao = danh_dau_bac_si_da_doc(a.bac_si_da_doc, a.ghi_chu, ghi=a.ghi)
        print("\n".join(bao))
        print("Cần bác sĩ kiểm chứng.")
        return ma
    if a.ghi_uy_quyen is not None:
        ma, bao = ghi_uy_quyen(a.ghi_uy_quyen, a.can_cu, pham_vi=a.pham_vi, het_han=a.het_han, ghi=a.ghi)
        print("\n".join(bao))
        return ma
    if a.nap:
        try:
            hs = json.loads(a.nap.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"✗ không đọc được hồ sơ: {type(e).__name__}: {e}")
            return 3
        if not KHO.is_dir():
            print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {KHO} (EBM-Dashboards/ vắng ở cây này)")
            return 2
        ma, bao = nap(hs, ghi=a.ghi, xac_minh=_xac_minh_engine(), kiem_tieu_de=_kiem_tieu_de_cua_cong())
        print("\n".join(bao))
        print("Cần bác sĩ kiểm chứng.")
        return ma
    pmids = list(a.pmid)
    for q in a.queue:
        p = Path(q)
        if not p.exists():
            print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy {q}")
            return 2
        pmids += pmid_cua_queue(p)
    pmids = list(dict.fromkeys(pmids))
    if not pmids:
        print("✗ không có PMID đầu vào (--queue hoặc --pmid). Quy trình: --huong-dan")
        return 2
    if not KHO.is_dir():
        print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {KHO}")
        return 2
    phieu = lap_phieu(pmids, ngoai_tuyen=a.ngoai_tuyen)
    in_phieu(phieu)
    if not a.ngoai_tuyen:
        _ghi_nguyen_tu(PHIEU_DIR / f"phieu-{date.today():%Y%m%d}.json",
                       json.dumps({"ngay": date.today().isoformat(), "nguon": a.queue or a.pmid, "phieu": phieu},
                                  ensure_ascii=False, indent=2) + "\n")
    return 1 if any(p["cach"] in ("trinh_duyet", "oa_chua_gom", "chua_ro", "chua_co", "bac_si_doc_truc_tiep") for p in phieu) else 0


if __name__ == "__main__":
    raise SystemExit(main())
