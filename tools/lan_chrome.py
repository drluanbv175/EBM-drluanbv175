#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LÀN CHROME — đóng gói hai làn chạy qua Chrome thật của bác sĩ thành công cụ dùng lại được (17/10/2026).

VÌ SAO CÓ. Tới 17/10 làn toàn văn (`phien_uy_quyen_chrome.py`) chỉ mô tả quy trình bằng lời: hàm JavaScript dựng tệp, cách
lấy thân bài/PDF theo từng nhà xuất bản (ScienceDirect /pii/<PII>/pdfft, OUP silverchair, trang xem PDF của Cochrane…), dấu
«không có quyền» (OUP redirectedFrom=fulltext, Nature «Access options», LWW chuyển sang trang abstract Ovid), hàng chờ theo
ưu tiên và lệnh nhận tệp tải về đều nằm trong script TẠM của một phiên ⇒ phiên/máy khác phải dò lại từ đầu. Làn nguồn web hội
(ACC/AHA, WHO — urllib bị chặn bot) phải chạy tay, không có gì nhắc khi trạm cũ, và lượt quét urllib hằng tuần hạ trạm về
`degraded` ngay cả khi làn trình duyệt vừa nạp thành công.

LỆNH
  toan-van --pmid P --url URL [--doi D]   kiểm phiên (`--kiem`) rồi IN mã JS (bo_luu.js + lời gọi đã điền cấu hình miền) để dán
                                          vào javascript_tool; in luôn các bước kế (bấm nút đỏ · bước PDF · nhận tệp).
  pdf --pmid P [--kiem CHUỖI]             IN mã JS bước 2 cho NXB tách PDF sang trang riêng (đang đứng trên trang PDF).
  nhan --pmid P --url URL [--doi D]       nhận mọi tệp ~/Downloads/PMID-<P>_phien.* qua `phien_uy_quyen_chrome.py --nhan`.
                                          Tóm lược guideline (13/12/2026): thân bài đủ chữ mà không IMRaD ⇒ `--nhan` tự tra
                                          loại bài PubMed; Practice Guideline/Guideline/đồng thuận hoặc tiêu đề «synopsis…»
                                          ⇒ nhận và nhúng dấu loại bài vào bản lưu (tường phí/chỉ tóm tắt vẫn bị từ chối).
  … --tap-chi "<NLM>" (toan-van, nhan)    bài KHÔNG DOI (BMJ Clin Evid, Pain Physician…): tên tạp chí chuyển nguyên cho `--kiem`
                                          và `--nhan` — hai bước phải cùng phép nhận diện NXB (15/12/2026).
  CHUẨN HOÁ URL (16/12/2026)              `toan-van`, `nhan`, `hang-cho` đổi URL sang nền tảng CHÍNH của NXB khi NXB theo DOI khớp:
                                          Elsevier có PII trong URL/DOI mà trang chưa có cấu hình đã kiểm (trang hiệp hội,
                                          linkinghub, doi.org) ⇒ ScienceDirect /science/article/pii/<PII gọn>; Wiley trên
                                          *.pericles-prod.literatumonline.com ⇒ *.onlinelibrary.wiley.com. `hang-cho` in URL đã
                                          chuẩn hoá (mở ĐÚNG URL đó) — xem `chuan_hoa_url`.
  hang-cho [--mien HOST] [--json TỆP]     bài chưa có toàn văn từ phiếu xác thực, theo miền + ưu tiên (áp dụng → tham khảo),
                                          bỏ bài đã có trong kho / đã ghi «không có quyền» (90 ngày); cột: có cấu hình · trong
                                          phạm vi phiên — xét TỪNG bài bằng chính phép kiểm tĩnh của `--kiem`
                                          (`pham_vi_trang`: miền cấm AI riêng ⇒ «✗ cấm AI — bác sĩ tự đọc», NXB, miền NXB);
                                          JSON mang `pham_vi` từng bài. LUÔN in thêm dòng ỨNG VIÊN KHOẢNG TRỐNG (G5).
  hang-cho --khoang-trong                 chỉ khối ứng viên khoảng trống: theo chủ đề, URL (DOI nếu có, không thì trang PubMed)
                                          + bảng theo NXB (tiền tố DOI, cùng phép tra --kiem), tỉ lệ có DOI
                                          và trình tự ① làn gom OA ② làn Chrome trong phiên uỷ quyền. 13/12/2026 — bác sĩ nói
                                          trong chat, nguyên văn: «Đã xây dựng làn Chrome giúp hoàn thiện các chứng cứ,khoảng
                                          trống;Hãy luôn ghi nhớ không để tôi phải nhắc lại và bỏ sót». Trước đó hàng chờ chỉ đọc
                                          phiếu toàn văn của dashboard ⇒ ứng viên khoảng trống (`state/khoang-trong-ung-vien.json`)
                                          không bao giờ tới làn. Nguồn: CÙNG phiếu của `hang_cho_ban_noi_tiep.py` (ứng viên đủ
                                          điều kiện, `toan_van == chua`) — một nguồn, không tự lọc lại.
  nguon [--cat SRC-xxx TỆP]               trạm nguồn cần trình duyệt: lần nạp cuối, quá hạn chưa, điều kiện (tắt VPN…).
                                          --cat: cắt ĐÚNG vùng danh sách guideline đã phát hành từ văn bản trang (get_page_text)
                                          rồi nạp qua `giam_sat_to_chuc.py --nap-van-ban` (17/10: nạp cả trang WHO sinh 71 ứng
                                          viên giả từ bảng guideline DỰ KIẾN).

GIỚI HẠN — giữ nguyên của làn: chỉ chạy trong phiên uỷ quyền đang mở; trần 20 bài/miền và nhịp 60 giây do `--kiem` quyết; KHÔNG
bấm xác minh chống bot, KHÔNG gõ mật khẩu; DynaMed/Scopus/WoS không bao giờ thuộc làn. Công cụ này chỉ IN mã và gọi các công cụ
gốc — mọi luật kiểm tệp (dấu phiên, cổng nội dung toàn văn, không ghi đè) vẫn nằm ở `--nhan`.
Mã thoát: 0 được/xong · 1 nguon: có trạm quá hạn · 2 không đo được/không có dữ liệu · 3 bị từ chối/thiếu cấu hình.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import tempfile
import time
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlparse

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
THU_MUC = TOOLS / "lan_chrome"
CAU_HINH = THU_MUC / "cau_hinh.json"
BO_LUU = THU_MUC / "bo_luu.js"
TAI_VE = Path.home() / "Downloads"
CHO_MOI_LAN = 10          # giây — khoảng thử lại khi `--kiem` báo chưa đủ nhịp
UU_TIEN = {"apply": 0, "consider": 1, "notyet": 2, "tham_khao": 3}
UU_TIEN_KHOANG_TRONG = 4  # ứng viên khoảng trống (G5): CANDIDATE chưa duyệt — sau mọi mục của dashboard đã qua cổng
NGUON_KHOANG_TRONG = "khoang_trong"
NHOM_KHONG_DOI = "(chưa có DOI — mở trang PubMed)"          # ứng viên không mang DOI: KHÔNG đoán NXB
NHOM_CHUA_KHAI = "(NXB chưa có trong bảng điều khoản)"     # có DOI nhưng tiền tố không thuộc NXB nào đã khai
TEN_UU_TIEN = ("áp dụng", "cân nhắc", "chưa đủ", "tham khảo")
MAU_TEMPLATE = re.compile(r"\{(\w+)\}")
MA_OK, MA_QUA_HAN, MA_KHONG_DO, MA_TU_CHOI = 0, 1, 2, 3


def _nap(ten: str):
    sp = importlib.util.spec_from_file_location(f"_lan_chrome_{ten}", TOOLS / f"{ten}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


# ───────────────────────── cấu hình ─────────────────────────

def doc_cau_hinh(tep: Path | None = None) -> dict:
    """Đọc + kiểm khuôn cấu hình. Sai khuôn ⇒ ValueError (không chạy với cấu hình hỏng)."""
    d = json.loads((tep or CAU_HINH).read_text(encoding="utf-8"))
    loi = kiem_cau_hinh(d)
    if loi:
        raise ValueError("cấu hình làn Chrome sai khuôn: " + "; ".join(loi))
    return d


def kiem_cau_hinh(d: dict) -> list[str]:
    """Lỗi khuôn: mỗi NXB có `mien` + `chon` + `kiem_lan_cuoi`; mẫu regex dịch được; khuôn chỉ dùng {doi}/{pii}; mỗi trạm nguồn hoặc
    đủ (url, dong_dau, dong_cuoi, chu_ky_ngay) — làn đang chạy — hoặc khai `dieu_kien` (chưa chạy được, nói rõ vì sao)."""
    loi: list[str] = []
    for host, dich in (d.get("chuyen_huong") or {}).items():
        if dich not in (d.get("nxb") or {}):
            loi.append(f"chuyen_huong.{host}: trỏ tới «{dich}» không có trong nxb")
    for mau in d.get("dau_khong_quyen_url", []):
        try:
            re.compile(mau)
        except re.error as e:
            loi.append(f"dau_khong_quyen_url «{mau}»: {e}")
    for ten, c in (d.get("nxb") or {}).items():
        if not c.get("mien") or not c.get("chon"):
            loi.append(f"nxb.{ten}: thiếu mien/chon")
        if not c.get("kiem_lan_cuoi"):
            loi.append(f"nxb.{ten}: thiếu kiem_lan_cuoi — chỉ ghi cấu hình ĐÃ KIỂM THẬT")
        for k in ("khoa", "khoaTrang", "pdfXem"):
            if c.get(k):
                try:
                    re.compile(c[k])
                except re.error as e:
                    loi.append(f"nxb.{ten}.{k}: {e}")
        for k in ("pdf", "pdf2"):
            for bien in MAU_TEMPLATE.findall(str(c.get(k) or "")):
                if bien not in ("doi", "pii"):
                    loi.append(f"nxb.{ten}.{k}: biến lạ {{{bien}}}")
    for sid, c in (d.get("nguon") or {}).items():
        dang_chay = all(c.get(k) for k in ("url", "dong_dau", "dong_cuoi", "chu_ky_ngay"))
        if not dang_chay and not c.get("dieu_kien"):
            loi.append(f"nguon.{sid}: thiếu url/dong_dau/dong_cuoi/chu_ky_ngay mà cũng không khai dieu_kien")
        for k in ("dong_dau", "dong_cuoi"):
            if c.get(k):
                try:
                    re.compile(c[k])
                except re.error as e:
                    loi.append(f"nguon.{sid}.{k}: {e}")
    return loi


def tim_nxb(host: str, cau_hinh: dict) -> tuple[str, dict] | tuple[None, None]:
    """Cấu hình của miền: khớp đúng tên, hoặc mẫu «*.x» khớp mọi miền con của x."""
    host = (host or "").lower()
    for ten, c in (cau_hinh.get("nxb") or {}).items():
        for m in c["mien"]:
            m = m.lower()
            if host == m or (m.startswith("*.") and host.endswith(m[1:])):
                return ten, c
    return None, None


def dien_cau_hinh(c: dict, url: str, doi: str, dau_khong_quyen: list[str]) -> dict:
    """Cấu hình truyền cho `__ebmTai`: thay {doi}/{pii}; thiếu giá trị cần thiết ⇒ ValueError (không đoán)."""
    pii = (re.search(r"/pii/([A-Z0-9]+)", url or "", re.I) or [None, ""])[1]
    gia_tri = {"doi": (doi or "").strip(), "pii": pii}
    ra = {k: v for k, v in c.items() if k in ("chon", "khoa", "khoaTrang", "min", "pdf", "pdf2", "pdfXem", "khoaDeMuc")}
    for k in ("pdf", "pdf2"):
        if isinstance(ra.get(k), str):
            for bien in MAU_TEMPLATE.findall(ra[k]):
                if not gia_tri.get(bien):
                    raise ValueError(f"cấu hình cần {{{bien}}} cho «{k}» mà chưa có — " +
                                     ("truyền --doi" if bien == "doi" else "mở bài tới URL /pii/<PII> rồi truyền location.href"))
                ra[k] = ra[k].replace("{" + bien + "}", gia_tri[bien])
    ra["dauKhongQuyenUrl"] = list(dau_khong_quyen)
    return ra


def chuoi_kiem_pdf(c: dict, url: str, doi: str) -> str:
    """Chuỗi URL PDF phải chứa ở bước 2 — PII (ScienceDirect) hoặc hậu tố DOI (OUP: …/ehaf170.pdf)."""
    loai = c.get("kiem_pdf")
    if loai == "pii":
        return (re.search(r"/pii/([A-Z0-9]+)", url or "", re.I) or [None, ""])[1]
    if loai == "doi_cuoi" and doi:
        return doi.rstrip("/").split("/")[-1]
    return ""


def ma_js(lenh: str) -> str:
    """Mã dán vào javascript_tool: bộ lưu + đúng một lời gọi."""
    return BO_LUU.read_text(encoding="utf-8").rstrip() + "\n" + lenh + "\n"


# ───────────────────────── chuẩn hoá URL ─────────────────────────
# 16/12/2026 — hai lỗi định tuyến đo thật trong phiên uỷ quyền 20261216-063443 và 20261216-080326 làm bác sĩ bấm Cloudflare VÔ ÍCH
# trên 8 trang hiệp hội:
#  (1) bài Elsevier (DOI 10.1016/…) mà doi.org/linkinghub chuyển tới trang HIỆP HỘI `…/retrieve/pii/<PII>` hoặc
#      `…/article/<PII>/fulltext` (strokejournal.org, heartandlung.org, eu-focus.europeanurology.com, oarsijournal.com,
#      dldjournalonline.com, arthroplastyjournal.org, www.jtcvs.org): miền không có trong bảng miền Elsevier lẫn cấu hình làn ⇒
#      `toan-van` trả 3 SAU KHI bác sĩ đã qua Cloudflare. Cùng bài trên https://www.sciencedirect.com/science/article/pii/<PII gọn>
#      (bỏ gạch và ngoặc: S0022-5223(24)00361-1 → S0022522324003611) đi cấu hình `sciencedirect` đã kiểm và LƯU ĐƯỢC (PMID 38878052,
#      39343691, 37394226, 40912974);
#  (2) bài Wiley (Diabetes Obes Metab) có URL phiếu `dom-pubs.pericles-prod.literatumonline.com/doi/<DOI>` — đích DOI đăng ký ở
#      doi.org trỏ máy chủ nền tảng Atypon, ngoài miền Wiley; bản `dom-pubs.onlinelibrary.wiley.com/doi/<DOI>` thuộc cấu hình `wiley`
#      và LƯU ĐƯỢC (PMID 38922731, 32700442).
# Luật: CHỈ đổi khi NXB nhận theo DOI (`nxb_cua(doi=…)`, không theo miền) khớp; đích luôn là nền tảng CHÍNH của NXB đó. KHÔNG mở rộng
# DIEU_KHOAN_NXB/cấu hình làn cho miền hiệp hội — mỗi miền có điều khoản riêng (vd uroweb.org cấm AI). Elsevier chỉ đổi khi trang hiện
# tại CHƯA có cấu hình làn đã kiểm (miền hiệp hội đã kiểm như www.ajkd.org giữ nguyên). Không rút được PII hợp lệ ⇒ không đoán.
NXB_ELSEVIER = "Elsevier"
NXB_WILEY = "Wiley (Wiley Online Library · Cochrane Library)"
URL_SCIENCEDIRECT = "https://www.sciencedirect.com/science/article/pii/{pii}"
MIEN_PERICLES = ".pericles-prod.literatumonline.com"   # máy chủ nền tảng Atypon của Wiley (đích DOI đăng ký)
MIEN_WILEY_CHINH = ".onlinelibrary.wiley.com"
# PII tạp chí Elsevier = «S» + ISSN (8, ký tự cuối là số kiểm) + năm (2) + số bài (5) + số kiểm (1) — dạng gọn của ScienceDirect và
# dạng gạch–ngoặc của trang hiệp hội/DOI cũ. Ranh giới hai đầu: không cắt giữa một chuỗi chữ–số dài hơn.
_PII_GON = re.compile(r"(?<![0-9A-Z])S(\d{7}[\dX])(\d{7}[\dX])(?![0-9A-Z])", re.I)
_PII_GACH = re.compile(r"(?<![0-9A-Z])S(\d{4})-(\d{3}[\dX])\((\d{2})\)(\d{5})-([\dX])(?![0-9A-Z])", re.I)


def _issn_hop_le(issn: str) -> bool:
    """Số kiểm ISSN (mod 11, trọng số 8→2; 10 ⇒ X) — chặn chuỗi «S + 16 số» không phải PII."""
    s = sum(int(c) * w for c, w in zip(issn[:7], range(8, 1, -1)))
    kiem = (11 - s % 11) % 11
    return issn[7:8].upper() == ("X" if kiem == 10 else str(kiem))


def pii_elsevier(van_ban: str) -> str:
    """PII dạng GỌN (chữ hoa) trong một chuỗi — URL (giải mã %xx trước) hoặc hậu tố DOI cũ. Nhận cả `/pii/S0022522324003611` lẫn
    `/article/S0022-5223(24)00361-1/fulltext`. ISSN sai số kiểm ⇒ "" (không đoán)."""
    t = unquote(van_ban or "")
    for mau in (_PII_GACH, _PII_GON):
        for m in mau.finditer(t):
            gon = "S" + "".join(m.groups()).upper()
            if _issn_hop_le(gon[1:9]):
                return gon
    return ""


def chuan_hoa_url(url: str, doi: str, *, dtv, cau_hinh: dict) -> tuple[str, str, str]:
    """(URL nên mở, lý do đã đổi — "" khi giữ nguyên, lời nhắc — "" khi không có) cho MỘT bài của làn Chrome.

    Đổi URL CHỈ khi NXB theo DOI khớp (xem khối chú thích trên): Elsevier + trang chưa có cấu hình đã kiểm + rút được PII hợp lệ từ
    đường dẫn URL hoặc từ DOI ⇒ ScienceDirect; Wiley + máy chủ `*.pericles-prod.literatumonline.com` ⇒ `*.onlinelibrary.wiley.com`
    (giữ đường dẫn/truy vấn). Elsevier mà URL chưa mang PII (doi.org với DOI kiểu j.xxx) ⇒ giữ URL, trả LỜI NHẮC: đọc location.href
    ngay khi trang hiệp hội hiện (KHÔNG để bác sĩ qua Cloudflare ở đó) rồi chạy `toan-van` với href — bước này sẽ đổi sang
    ScienceDirect. Thiếu URL/DOI hoặc thiếu bộ điều khoản ⇒ giữ nguyên (fail-closed: `--kiem` vẫn là cổng)."""
    url, doi = (url or "").strip(), (doi or "").strip()
    tra = getattr(dtv, "nxb_cua", None)
    if not url or not doi or not callable(tra):
        return url, "", ""
    ten = tra(doi=doi)[0]
    p = urlparse(url)
    host = (p.hostname or "").lower()
    if ten == NXB_ELSEVIER and tim_nxb(host, cau_hinh)[0] is None:
        pii = pii_elsevier(p.path) or pii_elsevier(doi)
        if pii:
            moi = URL_SCIENCEDIRECT.format(pii=pii)
            return moi, (f"Elsevier theo DOI {doi}: trang {host or url} chưa có cấu hình làn đã kiểm — mở trên ScienceDirect theo "
                         f"PII {pii}"), ""
        return url, "", (f"Elsevier theo DOI {doi}, URL chưa mang PII: mở URL, đọc location.href NGAY khi trang hiệp hội hiện "
                         "(KHÔNG để bác sĩ bấm Cloudflare ở đó) rồi `lan_chrome.py toan-van --url <href> --doi " + doi
                         + "` — công cụ tự đổi sang ScienceDirect")
    if ten == NXB_WILEY and (host.endswith(MIEN_PERICLES) or host == MIEN_PERICLES[1:]):
        moi_host = (host[: -len(MIEN_PERICLES)] if host.endswith(MIEN_PERICLES) else "") + MIEN_WILEY_CHINH
        moi_host = moi_host.lstrip(".")
        moi = p._replace(scheme="https", netloc=moi_host).geturl()
        return moi, (f"Wiley theo DOI {doi}: {host} là máy chủ nền tảng Atypon (đích DOI đăng ký), ngoài miền Wiley — mở trên "
                     f"{moi_host}"), ""
    return url, "", ""


def in_url_chuan_hoa(ds: list[dict]) -> None:
    """Bài có URL ĐÃ chuẩn hoá (mở ĐÚNG URL in ra, không mở URL gốc) và bài Elsevier chưa có PII — in khi có, không bài nào im."""
    doi_url = [x for x in ds if x.get("url_goc")]
    if doi_url:
        print(f"↪ URL đã chuẩn hoá — mở ĐÚNG URL dưới, KHÔNG mở URL gốc ({len(doi_url)} bài):")
        for x in doi_url:
            print(f"   PMID {x['pmid']}: {x['url']}  (gốc {urlparse(x['url_goc']).hostname or x['url_goc']})")
    nhac = [x for x in ds if x.get("nhac_url")]
    if nhac:
        print(f"⚠ {len(nhac)} bài Elsevier chưa có PII trong URL: mở URL, đọc location.href NGAY khi trang hiệp hội hiện (KHÔNG để "
              "bác sĩ bấm Cloudflare ở đó) rồi `lan_chrome.py toan-van --url <href> --doi <DOI>` — tự đổi sang ScienceDirect: "
              + ", ".join(x["pmid"] for x in nhac[:12]) + (" …" if len(nhac) > 12 else ""))


def _ham_chuan_hoa(dtv=None, cau_hinh: dict | None = None):
    """`chuan_hoa(url, doi)` cho hàng chờ — mọi hàng chờ dùng chung MỘT luật `chuan_hoa_url`."""
    dtv = dtv or _nap("doc_toan_van_co_nguoi")
    ch = cau_hinh or doc_cau_hinh()
    return lambda u, d: chuan_hoa_url(u, d, dtv=dtv, cau_hinh=ch)


def _gan_url(x: dict, url: str, doi: str, chuan_hoa) -> dict:
    """Gắn `url` + `mien` cho một bài hàng chờ; có `chuan_hoa` ⇒ URL chuẩn hoá, giữ `url_goc` + lý do (`chuan_hoa`) cho tệp JSON."""
    moi, ly, nhac = chuan_hoa(url, doi) if chuan_hoa else (url, "", "")
    x["url"], x["mien"] = moi, (urlparse(moi).hostname or "").lower()
    if ly and moi != url:
        x["url_goc"], x["chuan_hoa"] = url, ly
    if nhac:
        x["nhac_url"] = nhac
    return x


# ───────────────────────── toàn văn ─────────────────────────

def _kiem_co_cho(phien, pmid: str, url: str, doi: str, cho: int, tap_chi: str = "") -> tuple[int, str]:
    """`--kiem`; chưa đủ nhịp thì đợi tối đa `cho` giây (thử lại mỗi CHO_MOI_LAN giây). `tap_chi` (bài không DOI) chuyển nguyên
    cho `phien.kiem` — chỉ khi có giá trị, để lời gọi cũ giữ đúng chữ ký."""
    het = time.monotonic() + max(0, cho)
    kw = {"tap_chi": tap_chi} if tap_chi else {}
    while True:
        ma, ly = phien.kiem(pmid, url, doi, **kw)
        if ma == 0 or "chưa đủ nhịp" not in ly or time.monotonic() >= het:
            return ma, ly
        time.sleep(CHO_MOI_LAN)


def ket_noi_may(phien, pmid: str) -> tuple[bool, str]:
    """Cổng «kết nối máy trước» (bác sĩ 13/12/2026: làn Chrome chỉ khi PubMed/PMC/Unpaywall không cho toàn văn) — gọi ĐÚNG
    `phien.ket_noi_may` (một nguồn luật). Phiên thiếu hàm ⇒ không được (fail-closed), không bao giờ coi như đã thử."""
    f = getattr(phien, "ket_noi_may", None)
    if not callable(f):
        return False, "phiên uỷ quyền thiếu cổng ket_noi_may — không xác minh được kết nối máy (fail-closed)"
    return f(str(pmid))


def lenh_toan_van(pmid: str, url: str, doi: str, cau_hinh_tay: str | None, cho: int, *, phien=None,
                  cau_hinh: dict | None = None, tap_chi: str = "", dtv=None) -> int:
    phien = phien or _nap("phien_uy_quyen_chrome")
    duoc, ly_kn = ket_noi_may(phien, pmid)
    if not duoc:
        print(f"✗ {pmid}: {ly_kn}")
        return MA_TU_CHOI
    ch = cau_hinh or doc_cau_hinh()
    if not cau_hinh_tay:   # cấu hình thử tay là ý định đo CHÍNH trang này — không đổi URL
        url_goc = url
        url, ly_ch, nhac = chuan_hoa_url(url, doi, dtv=dtv or _nap("doc_toan_van_co_nguoi"), cau_hinh=ch)
        if ly_ch:
            print(f"↪ {pmid}: URL chuẩn hoá {url} — {ly_ch}. Mở URL NÀY trong Chrome (đợi tải xong) rồi mới dán mã; không cần "
                  f"bấm xác minh trên {urlparse(url_goc).hostname or url_goc}.")
        if nhac:
            print(f"⚠ {pmid}: {nhac}")
    ma, ly = _kiem_co_cho(phien, pmid, url, doi, cho, tap_chi)
    print(f"{'✓' if ma == 0 else '✗'} {pmid}: {ly}")
    if ma != 0:
        return MA_TU_CHOI
    d = phien.phien_mo()
    if not d:
        print("✗ không đọc được phiên đang mở")
        return MA_TU_CHOI
    host = (urlparse(url).hostname or "").lower()
    if cau_hinh_tay:
        ten, c = "thủ công", json.loads(cau_hinh_tay)
    else:
        ten, c = tim_nxb(host, ch)
    if c is None and host in (ch.get("chuyen_huong") or {}):
        print(f"✗ {host} là miền CHUYỂN HƯỚNG của «{ch['chuyen_huong'][host]}» — mở URL, đợi trang bài tải xong rồi chạy lại với "
              "--url là location.href (miền thật của bài).")
        return MA_TU_CHOI
    if c is None:
        print(f"✗ chưa có cấu hình ĐÃ KIỂM cho miền {host} — xem trang rồi thử bằng --cau-hinh "
              "'{\"chon\": \"article\", \"min\": 12000, \"pdf\": \"meta\"}'; lưu được bài thật thì bổ sung "
              f"{CAU_HINH.relative_to(REPO)} kèm kiem_lan_cuoi.")
        return MA_TU_CHOI
    try:
        o = dien_cau_hinh(c, url, doi, ch.get("dau_khong_quyen_url", []))
    except ValueError as e:
        print(f"✗ {e}")
        return MA_TU_CHOI
    goi = (f"await window.__ebmTai({json.dumps(d['ma'])}, {json.dumps(str(pmid))}, {json.dumps(url)}, "
           f"{json.dumps(o, ensure_ascii=False)})")
    print(f"Cấu hình: {ten}" + (f" — {c['ghi_chu']}" if c.get("ghi_chu") else ""))
    print("───── MÃ JS — dán NGUYÊN khối vào javascript_tool trên tab bài (đã đợi trang tải xong) ─────")
    print(ma_js(goi), end="")
    print("───── HẾT MÃ ─────")
    kiem = chuoi_kiem_pdf(c, url, doi)
    print("Bước kế:\n"
          "  1. Kết quả ok:false ⇒ đọc «ly»: không quyền thì `python3 tools/doc_toan_van_co_nguoi.py --khong-truy-cap "
          f"{pmid} --ly-do \"…\"`; KHÔNG bấm gì.\n"
          "  2. ok:true ⇒ zoom vùng (0,0,400,150) thấy nút đỏ «EBM tải PMID …» rồi left_click (120,40).\n"
          + (f"  3. pdf2 có giá trị ⇒ điều hướng tới window.__pdf2, đợi trang PDF, rồi `python3 tools/lan_chrome.py pdf --pmid {pmid}"
             + (f" --kiem {kiem}" if kiem else "") + "` → dán mã → bấm nút.\n" if c.get("pdf2") else "")
          + f"  {'4' if c.get('pdf2') else '3'}. `python3 tools/lan_chrome.py nhan --pmid {pmid} --url {json.dumps(url)}"
          + (f" --doi {doi}" if doi else "") + (f" --tap-chi {json.dumps(tap_chi, ensure_ascii=False)}" if tap_chi else "")
          + "`")
    return MA_OK


def lenh_pdf(pmid: str, kiem: str) -> int:
    print("───── MÃ JS — dán vào javascript_tool khi tab ĐANG Ở trang PDF ─────")
    print(ma_js(f"await window.__ebmPdfNut({json.dumps(str(pmid))}, '', {json.dumps(kiem or '')})"), end="")
    print("───── HẾT MÃ ─────\nok:true ⇒ zoom (0,0,400,150) rồi left_click (120,40); sau đó `lan_chrome.py nhan`.")
    return MA_OK


def tep_tai_ve(pmid: str, thu_muc: Path) -> list[Path]:
    """Tệp tải về của bài: HTML trước, PDF sau; bỏ tệp Chrome đang tải dở (.crdownload)."""
    ds = [p for p in thu_muc.glob(f"PMID-{pmid}_phien*") if p.is_file() and not p.name.endswith(".crdownload")]
    return sorted(ds, key=lambda p: (p.suffix.lower() != ".html", p.name))


def lenh_nhan(pmid: str, url: str, doi: str, thu_muc: Path, *, phien=None, tap_chi: str = "", dtv=None,
              cau_hinh: dict | None = None) -> int:
    ds = tep_tai_ve(pmid, thu_muc)
    if not ds:
        print(f"✗ {pmid}: chưa thấy tệp PMID-{pmid}_phien.* trong {thu_muc} — đã bấm nút đỏ chưa?")
        return MA_KHONG_DO
    # CÙNG phép chuẩn hoá của `toan-van` (16/12/2026): URL trang hiệp hội/pericles truyền nhầm vẫn tới đúng URL mà mã JS đã dùng.
    url, ly_ch, _ = chuan_hoa_url(url, doi, dtv=dtv or _nap("doc_toan_van_co_nguoi"), cau_hinh=cau_hinh or doc_cau_hinh())
    if ly_ch:
        print(f"↪ {pmid}: nhận với URL chuẩn hoá {url} — {ly_ch}")
    phien = phien or _nap("phien_uy_quyen_chrome")
    ma_cuoi = MA_OK
    for t in ds:
        argv = (["--nhan", str(pmid), "--tep", str(t), "--url", url] + (["--doi", doi] if doi else [])
                + (["--tap-chi", tap_chi] if tap_chi else []))
        ma_cuoi = max(ma_cuoi, phien.main(argv) or 0)
    return ma_cuoi


# ───────────────────────── hàng chờ ─────────────────────────

_DONG_PHIEU = re.compile(r"^\| \d+ \| PMID (\d+) \| ✗[^|]*\| (.*)\|\s*$")
_URL_PHIEU = re.compile(r"mở (https?://\S+) trong Chrome")


def dung_hang_cho(phieu: list[str], co_trong_kho: set[str], khong_quyen: set[str], uu_tien: dict[str, int],
                  doi_cua: dict[str, str], tap_chi_cua: dict[str, str] | None = None, *, chuan_hoa=None) -> list[dict]:
    """Bài ✗ trong các phiếu (mỗi PMID một lần), trừ bài đã có trong kho / đã ghi không quyền; kèm miền + ưu tiên.
    `chuan_hoa(url, doi) -> (url, lý do, nhắc)` (16/12/2026, `chuan_hoa_url`): URL phiếu đổi sang nền tảng chính của NXB, `mien`
    theo URL MỚI (bảng nhóm theo miền sẽ mở), `url_goc` giữ cho tệp JSON."""
    ra: dict[str, dict] = {}
    for van_ban in phieu:
        for dong in van_ban.splitlines():
            m = _DONG_PHIEU.match(dong)
            if not m or m.group(1) in co_trong_kho or m.group(1) in khong_quyen or m.group(1) in ra:
                continue
            u = _URL_PHIEU.search(m.group(2))
            url = u.group(1) if u else ""
            ra[m.group(1)] = _gan_url({"pmid": m.group(1), "doi": doi_cua.get(m.group(1), ""), "uu_tien": uu_tien.get(m.group(1), 3),
                                       "goi_y": m.group(2).strip()[:160]}, url, doi_cua.get(m.group(1), ""), chuan_hoa)
            if (tap_chi_cua or {}).get(m.group(1)) and not ra[m.group(1)]["doi"]:
                ra[m.group(1)]["tap_chi"] = tap_chi_cua[m.group(1)]   # 14/12/2026: bài không DOI ⇒ NXB theo tên tạp chí
    return sorted(ra.values(), key=lambda x: (x["uu_tien"], x["mien"], x["pmid"]))


def _uu_tien_va_doi(dashboards: list[Path], doc, tap_chi: dict[str, str] | None = None) -> tuple[dict[str, int], dict[str, str]]:
    """(ưu tiên, DOI) theo PMID từ DATA các dashboard; `tap_chi` (tuỳ chọn) nhận trường `source` của mục — dùng nhận diện NXB của
    bài KHÔNG DOI (14/12/2026: Ontario HTA PMID 34055111 chỉ có «Ont Health Technol Assess Ser» trong `source`)."""
    uu: dict[str, int] = {}
    doi: dict[str, str] = {}
    for f in dashboards:
        d = doc(f) or {}
        for it in d.get("items") or []:
            p = str(it.get("pmid") or "").strip()
            if p.isdigit():
                uu[p] = min(uu.get(p, 9), UU_TIEN.get(it.get("decision"), 3))
                if it.get("doi"):
                    doi.setdefault(p, str(it["doi"]).strip())
                if tap_chi is not None and it.get("source"):
                    tap_chi.setdefault(p, str(it["source"]).strip())
            for ref in it.get("references") or []:
                for m in re.finditer(r"PMID[:\s]*(\d{6,9})", str(ref)):
                    uu[m.group(1)] = min(uu.get(m.group(1), 9), 3)
    return uu, doi


def pham_vi_nhom(phien, dtv, host: str, doi: str, url: str, duoc: set[str], *, cau_hinh: dict | None = None,
                 tap_chi: str = "") -> str:
    """Nhãn «phạm vi phiên» của MỘT bài (URL + DOI) — gọi ĐÚNG phép kiểm tĩnh của `--kiem` (`phien.pham_vi_trang`), không chép
    luật. 13/12/2026: bản cũ tự tra NXB rồi so `duoc` nên in «✓» cho www.auajournals.org (AUA cấm AI — `--kiem` từ chối) và cho
    trang bên thứ ba ngoài miền NXB. `host` giữ cho tương thích lời gọi cũ; miền xét là miền của `url` — như `--kiem`. Nhãn lấy từ
    `phien.NHAN_PHAM_VI`; loại lạ ⇒ «✗ <loại>», không bao giờ «✓»."""
    kw = {"tap_chi": tap_chi} if tap_chi and not doi else {}
    loai = phien.pham_vi_trang(url, doi, dtv=dtv, cau_hinh=cau_hinh, duoc=duoc, **kw)[0]
    return phien.NHAN_PHAM_VI.get(loai) or f"✗ {loai}"


def tom_pham_vi(nhom: list[dict], phien, dtv, duoc: set[str], *, cau_hinh: dict | None = None) -> str:
    """Cột «phạm vi phiên» của một nhóm miền: xét TỪNG bài (gắn `x["pham_vi"]` cho tệp JSON) rồi gộp. Cả nhóm cùng nhãn ⇒ nhãn đó;
    lẫn ⇒ «nhãn ×n» xếp nhiều trước — không bao giờ in «✓» trơn khi có bài `--kiem` sẽ từ chối (13/12/2026: nhóm doi.org,
    www.ncbi.nlm.nih.gov mang DOI nhiều NXB; bảng cũ chỉ xét bài đầu nhóm)."""
    dem: dict[str, int] = {}
    for x in nhom:
        x["pham_vi"] = pham_vi_nhom(phien, dtv, x.get("mien") or "", x.get("doi") or "", x.get("url") or "", duoc,
                                    cau_hinh=cau_hinh, tap_chi=x.get("tap_chi") or "")
        dem[x["pham_vi"]] = dem.get(x["pham_vi"], 0) + 1
    if len(dem) == 1:
        return next(iter(dem))
    return " · ".join(f"{nhan} ×{n}" for nhan, n in sorted(dem.items(), key=lambda kv: (-kv[1], kv[0] != "✓", kv[0])))


def dung_hang_cho_khoang_trong(hc: dict | None, da_co: set[str] | frozenset = frozenset(), *, chuan_hoa=None) -> list[dict]:
    """Ứng viên khoảng trống CHƯA có toàn văn (`toan_van == "chua"` do `hang_cho_ban_noi_tiep.danh_dau_toan_van` gắn), mỗi PMID
    một lần, bỏ PMID đã nằm trong hàng chờ dashboard (`da_co` — ưu tiên dashboard thắng). URL: DOI nếu có, không thì trang PubMed
    (KHÔNG đoán DOI; mở trang rồi theo liên kết NXB). Hàng chờ không đo được toàn văn ⇒ [] (người gọi phải nói ⚪, không nói 0).
    `chuan_hoa` như `dung_hang_cho` (16/12/2026: doi.org của DOI Elsevier kiểu cũ mang PII ⇒ ScienceDirect, không qua trang hiệp hội)."""
    ra: dict[str, dict] = {}
    if not isinstance(hc, dict) or not (hc.get("toan_van") or {}).get("do_duoc"):
        return []
    for p in hc.get("phieu") or []:
        for g in p.get("khoang_trong") or []:
            for u in g.get("ung_vien") or []:
                pm = str(u.get("pmid") or "")
                if u.get("toan_van") != "chua" or not pm.isdigit() or pm in ra or pm in da_co:
                    continue
                doi = str(u.get("doi") or "").strip()
                url = f"https://doi.org/{doi}" if doi else f"https://pubmed.ncbi.nlm.nih.gov/{pm}/"
                ra[pm] = _gan_url({"pmid": pm, "doi": doi, "tap_chi": str(u.get("tap_chi") or "").strip(),
                                   "uu_tien": UU_TIEN_KHOANG_TRONG, "nguon_hang_cho": NGUON_KHOANG_TRONG, "chu_de": p.get("chu_de"),
                                   "goi_y": f"ứng viên khoảng trống {u.get('loai') or ''} {u.get('nam') or ''} · {p.get('chu_de')}"[:160]},
                                  url, doi, chuan_hoa)
    return sorted(ra.values(), key=lambda x: (str(x["chu_de"]), x["pmid"]))


def nhom_khoang_trong_theo_nxb(kt: list[dict], phien, dtv, duoc: set[str]) -> list[tuple[str, list[dict], str]]:
    """[(nhóm, bài, phạm vi phiên)] — ứng viên khoảng trống chia theo NXB để chạy làn Chrome THEO MIỀN (trần 20 bài/miền/phiên).

    13/12/2026 (bác sĩ: «Làm ở đây» — tra DOI ra NXB cho 596 ứng viên): URL ứng viên là doi.org hoặc trang PubMed nên nhóm theo
    host (như bảng dashboard) gom tất cả vào một dòng vô nghĩa. NXB tra từ tiền tố DOI bằng CÙNG phép tra của `--kiem`
    (`phien.nxb_cua_lan`) — bảng nói «✓» thì `--kiem` cũng cho. Gắn `x["nxb"]` (tên NXB hoặc "") cho tệp JSON. Không DOI ⇒ tra
    tên tạp chí (`tap_chi`, viết tắt NLM) trong bảng ánh xạ ĐÃ ĐỌC NXB_THEO_TAP_CHI (14/12/2026) — không khớp mới vào nhóm «chưa có
    DOI», không đoán. NXB đã thử đọc mà chưa rõ điều khoản (NXB_CHUA_RO) ⇒ nhóm riêng «✗ chưa rõ điều khoản — lý do». NXB «cấm»
    chưa có uỷ quyền đọc ⇒ «✗ cấm AI — bác sĩ tự đọc» (như AUA). Thứ tự: nhóm «✓» trước, nhiều bài trước; không bài nào rơi
    khỏi bảng."""
    theo: dict[str, list[dict]] = {}
    tra_cr = getattr(dtv, "nxb_chua_ro", None)
    for x in kt:
        doi, tc = str(x.get("doi") or ""), str(x.get("tap_chi") or "")
        if doi:
            ten = phien.nxb_cua_lan(dtv, doi, str(x.get("url") or ""))[0] or ""
        else:
            ten = (phien.nxb_cua_lan(dtv, "", "", tap_chi=tc)[0] or "") if tc else ""
        x["nxb"] = ten
        cr = "" if ten or not tra_cr else (tra_cr(doi=doi, tap_chi="" if doi else tc)[0] or "")
        if cr:
            x["nxb_chua_ro"] = cr
        theo.setdefault(ten or cr or (NHOM_CHUA_KHAI if doi else NHOM_KHONG_DOI), []).append(x)
    nhan = getattr(phien, "NHAN_PHAM_VI", {}) or {}
    ra = []
    for nhom, ds in theo.items():
        ten, cr = ds[0]["nxb"], ds[0].get("nxb_chua_ro") or ""
        if cr:
            ly = ((getattr(dtv, "NXB_CHUA_RO", None) or {}).get(cr) or {}).get("ly_do") or ""
            pv = f"{nhan.get(getattr(phien, 'PV_CHUA_RO', ''), '✗ chưa rõ điều khoản')} — {ly[:90]}"
        elif nhom == NHOM_KHONG_DOI:
            pv = "— mở PubMed, theo liên kết NXB"
        elif not ten:
            pv = "✗ chưa kiểm điều khoản"
        elif ten in duoc:
            pv = "✓"
        elif ((getattr(dtv, "DIEU_KHOAN_NXB", None) or {}).get(ten) or {}).get("ket_luan") == "cam":
            pv = nhan.get(getattr(phien, "PV_CAM_AI", ""), "✗ cấm AI — bác sĩ tự đọc")
        else:
            pv = "✗ ngoài phạm vi"
        ra.append((nhom, ds, pv))
    return sorted(ra, key=lambda t: (t[2] != "✓", -len(t[1]), t[0]))


def _hang_cho_khoang_trong(da_co: set[str], chuan_hoa=None) -> tuple[list[dict], str]:
    """(ứng viên khoảng trống chưa có toàn văn, lỗi «⚪ …» hoặc ""). Đọc phiếu CÙNG cách `hang_cho_ban_noi_tiep.py` lập."""
    try:
        chuan_hoa = chuan_hoa or _ham_chuan_hoa()
        hcb = _nap("hang_cho_ban_noi_tiep")
        goc = hcb._tim()._x().goc_du_lieu(None)
        kts, tep, uv, loi = hcb.thu_thap(goc)
        if loi:
            return [], f"⚪ không có dữ liệu kho: {loi}"
        # Sổ ứng viên ĐÃ XEM + cờ ĐÃ TRÍCH (13/12/2026): ứng viên giả không vào phiếu ⇒ không tới làn Chrome.
        hc = hcb.danh_dau_toan_van(hcb.lap_hang_cho(kts, uv, tep, None, hcb._tim().doc_so_da_xem(goc)), hcb.kho_toan_van(goc))
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra, không im như 0
        return [], f"⚪ không đo được ({type(exc).__name__})"
    if hc is None:
        return [], "⚪ tệp ứng viên state/khoang-trong-ung-vien.json vắng/sai khuôn — chạy tools/tim_chung_cu_khoang_trong.py --ghi"
    if not (hc.get("toan_van") or {}).get("do_duoc"):
        return [], "⚪ không đo được kho toàn văn"
    return dung_hang_cho_khoang_trong(hc, da_co, chuan_hoa=chuan_hoa), ""


def in_khoang_trong(kt: list[dict], loi: str, chi_tiet: bool, nhom_nxb: list | None = None) -> None:
    """Khối ỨNG VIÊN KHOẢNG TRỐNG của `hang-cho` — luôn in (một dòng, kèm tỉ lệ có DOI), `--khoang-trong` in bảng theo NXB và đủ
    trình tự chạy. Có ứng viên mà KHÔNG bài nào mang DOI ⇒ cảnh báo tệp ứng viên ghi trước khi lượt tìm giữ DOI (đo 13/12/2026:
    1910/1910 ứng viên trống DOI vì tệp ghi 09:35, mã giữ DOI gộp sau) — không để bảng NXB im lặng thành một nhóm «chưa có DOI»."""
    if loi:
        print(f"Ứng viên khoảng trống (G5) chưa có toàn văn: {loi}")
        return
    chu_de = sorted({str(x["chu_de"]) for x in kt})
    co_doi = sum(1 for x in kt if x.get("doi"))
    print(f"Ứng viên khoảng trống (G5) chưa có toàn văn: {len(kt)} bài · {len(chu_de)} chủ đề · có DOI {co_doi}/{len(kt)}"
          + ("" if chi_tiet or not kt else " — chi tiết: python3 tools/lan_chrome.py hang-cho --khoang-trong"))
    if kt and not co_doi:
        print("  ⚠ không ứng viên nào mang DOI — tệp ứng viên ghi trước khi lượt tìm giữ DOI: chạy lại "
              "python3 tools/tim_chung_cu_khoang_trong.py --ghi --lam-lai --top 1000 (rồi hang_cho_ban_noi_tiep.py --ghi)")
    if not chi_tiet or not kt:
        return
    if nhom_nxb:
        print("Theo NXB (tra từ tiền tố DOI, bài không DOI theo tên tạp chí — cùng phép tra `phien_uy_quyen_chrome.py --kiem`):")
        print(f"  {'NXB':44s} {'bài':>4s}  phạm vi phiên")
        for nhom, ds, pv in nhom_nxb:
            print(f"  {nhom[:44]:44s} {len(ds):4d}  {pv}")
    for cd in chu_de:
        nhom = [x for x in kt if str(x["chu_de"]) == cd]
        print(f"  • {cd} — {len(nhom)} bài: " + ", ".join(x["pmid"] for x in nhom[:8]) + (" …" if len(nhom) > 8 else ""))
    pm = [x["pmid"] for x in kt]
    print("Trình tự (không để sót):")
    print("  ① kết nối máy trước (bác sĩ 13/12: làn Chrome chỉ khi PubMed/PMC/Unpaywall không cho toàn văn): bảng trên chỉ gồm bài "
          f"kết nối máy ĐÃ hỏi mà không cho toàn văn; bài chưa hỏi ở dòng «① Chưa vào làn Chrome» — "
          f"python3 tools/gom_toan_van_dashboard.py --pmid {' '.join(pm[:6])} --unpaywall chạy lại an toàn")
    print("  ② còn thiếu ⇒ LÀN CHROME: bác sĩ mở phiên `python3 tools/phien_uy_quyen_chrome.py --mo \"<nguyên văn lời bác sĩ>\"`, "
          "Claude mở URL trong Chrome của bác sĩ (bác sĩ tự bấm xác minh/đăng nhập), rồi "
          "`python3 tools/lan_chrome.py toan-van --pmid <P> --url <URL sau chuyển hướng>` → `nhan`; trần 20 bài/miền, nhịp 60 giây.")
    print("  ③ có toàn văn ⇒ bản nối tiếp chỉ khi bác sĩ duyệt phiếu + đặt trần token (TQ-08) — `hang_cho_ban_noi_tiep.py`.")


def tach_ket_noi_may(ds: list[dict], kt: list[dict], phien) -> tuple[list[dict], list[dict], list[dict]]:
    """(bài dashboard được vào làn, ứng viên khoảng trống được vào làn, bài CHƯA qua kết nối máy). Mỗi bài mang
    `ket_noi_may` (lý do) + `san_sang_chrome` (bool) cho tệp JSON. Bác sĩ 13/12/2026: làn Chrome là CỬA CUỐI — bài chưa hỏi
    PubMed/PMC/Unpaywall hoặc đã có toàn văn từ đó KHÔNG nằm trong bảng làn Chrome, mà ở dòng ① (không bài nào rơi mất)."""
    chua: list[dict] = []
    ra: list[list[dict]] = [[], []]
    for i, nhom in enumerate((ds, kt)):
        for x in nhom:
            duoc, ly = ket_noi_may(phien, x["pmid"])
            x["ket_noi_may"], x["san_sang_chrome"] = ly, duoc
            (ra[i] if duoc else chua).append(x)
    return ra[0], ra[1], chua


def in_chua_ket_noi_may(chua: list[dict], phien) -> None:
    """Dòng ① — bài làn Chrome CHƯA nhận: kết nối máy chưa hỏi (kèm lệnh đủ PMID) hoặc đã cho toàn văn. Có bài thì luôn in."""
    if not chua:
        return
    da_co = [x["pmid"] for x in chua if getattr(phien, "KHONG_CAN_CHROME", "không cần làn Chrome") in str(x.get("ket_noi_may"))]
    can_hoi = [x["pmid"] for x in chua if x["pmid"] not in set(da_co)]
    print(f"① Chưa vào làn Chrome — {len(chua)} bài: {len(can_hoi)} chưa hỏi kết nối máy (PubMed/PMC + Unpaywall, "
          f"{getattr(phien, 'HAN_KET_NOI_MAY_NGAY', 30)} ngày)" + (f" · {len(da_co)} đã có toàn văn từ kết nối máy" if da_co else "")
          + ".")
    if can_hoi:
        print(f"   chạy trước: python3 tools/gom_toan_van_dashboard.py --pmid {' '.join(can_hoi)} --unpaywall")


def lenh_hang_cho(mien: str | None, ra_json: Path | None, khoang_trong: bool = False) -> int:
    phien = _nap("phien_uy_quyen_chrome")
    kho = phien.KHO
    dash = kho.parent
    if not kho.is_dir():
        print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {kho}")
        return MA_KHONG_DO
    dtv = _nap("doc_toan_van_co_nguoi")
    co = {m.group(1) for p in kho.glob("PMID-*") if (m := re.match(r"PMID-(\d+)_", p.name))}
    khong = set(dtv._khong_truy_cap(kho, date.today()))
    phieu = [f.read_text(encoding="utf-8") for f in sorted((dash / "derivatives").glob("*_toan-van.md"))]
    nap = _nap("nap_endnote_chu_de")
    tap_chi: dict[str, str] = {}
    uu, doi = _uu_tien_va_doi(sorted(dash.glob("WebDashboard_*.html")), nap._nap_doc_data(), tap_chi)
    ch = doc_cau_hinh()
    ds = dung_hang_cho(phieu, co, khong, uu, doi, tap_chi, chuan_hoa=_ham_chuan_hoa(dtv, ch))
    if mien:
        ds = [x for x in ds if x["mien"] == mien.lower()]
    kt, loi_kt = _hang_cho_khoang_trong({x["pmid"] for x in ds})
    if mien:
        kt = [x for x in kt if x["mien"] == mien.lower()]
    ds, kt, chua = tach_ket_noi_may(ds, kt, phien)
    duoc = set(phien.nxb_duoc_luu(dtv, date.today()))
    nhom_kt = nhom_khoang_trong_theo_nxb(kt, phien, dtv, duoc)
    if khoang_trong:
        in_khoang_trong(kt, loi_kt, True, nhom_kt)
        in_url_chuan_hoa(kt)
        chua_kt = [x for x in chua if x.get("nguon_hang_cho") == NGUON_KHOANG_TRONG]
        in_chua_ket_noi_may(chua_kt, phien)
        if ra_json:
            ra_json.write_text(json.dumps(kt + chua_kt, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"Đã ghi {ra_json}")
        return MA_KHONG_DO if loi_kt else MA_OK
    theo: dict[str, list[dict]] = {}
    for x in ds:
        theo.setdefault(x["mien"] or "(không URL)", []).append(x)
    print(f"Hàng chờ làn Chrome — {len(ds)} bài kết nối máy không cho toàn văn (đã trừ {len(co)} có trong kho, {len(khong)} ghi "
          f"không quyền, {len(chua)} chưa qua kết nối máy).")
    print(f"{'miền':34s} {'bài':>4s}  áp/cân/chưa/tk   cấu hình   phạm vi phiên")
    for host, nhom in sorted(theo.items(), key=lambda kv: (min(x["uu_tien"] for x in kv[1]), -len(kv[1]))):
        dem = [sum(1 for x in nhom if x["uu_tien"] == i) for i in range(4)]
        cfg = tim_nxb(host, ch)[0] or ((ch.get("chuyen_huong") or {}).get(host, "") + " ↪" if host in (ch.get("chuyen_huong") or {})
                                       else "—")
        pv = tom_pham_vi(nhom, phien, dtv, duoc, cau_hinh=ch)
        print(f"{host[:34]:34s} {len(nhom):4d}  {'/'.join(map(str, dem)):14s}   {cfg[:9]:9s}  {pv}")
    in_url_chuan_hoa(ds)
    in_khoang_trong(kt, loi_kt, False)
    in_chua_ket_noi_may(chua, phien)
    if ra_json:
        ra_json.write_text(json.dumps(ds + kt + chua, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"Đã ghi {ra_json}")
    return MA_OK


# ───────────────────────── nguồn web hội ─────────────────────────

def cat_vung(van_ban: str, c: dict) -> str | None:
    """Các dòng nằm GIỮA dòng khớp `dong_dau` và dòng khớp `dong_cuoi` (không gồm hai dòng mốc), bỏ dòng khớp `bo_dong`.
    Thiếu một trong hai mốc hoặc vùng rỗng ⇒ None: không đoán vùng (đoán sai là nạp cả bảng guideline DỰ KIẾN của WHO)."""
    dong = [x.strip() for x in van_ban.replace("\r", "\n").splitlines()]
    dau = next((i for i, x in enumerate(dong) if re.search(c["dong_dau"], x)), None)
    if dau is None:
        return None
    cuoi = next((i for i, x in enumerate(dong) if i > dau and re.search(c["dong_cuoi"], x)), None)
    if cuoi is None:
        return None
    bo = [re.compile(m) for m in c.get("bo_dong", [])]
    giu = [x for x in dong[dau + 1:cuoi] if x and not any(b.search(x) for b in bo)]
    return "\n".join(giu) + "\n" if giu else None


def trang_thai_nguon(c: dict, s: dict | None, hom_nay: date) -> tuple[str, str]:
    """(ký hiệu, mô tả) cho một trạm của làn nguồn: ⚪ điều kiện chưa đạt · 🛎 quá hạn/chưa nạp lần nào · 🟢 còn hạn."""
    if c.get("dieu_kien"):
        return "⚪", f"cần điều kiện «{c['dieu_kien']}» — {c.get('ghi_chu', '')}"
    lan = (s or {}).get("last_success_at")
    if not lan:
        return "🛎", "chưa nạp thành công lần nào"
    tuoi = (hom_nay - date.fromisoformat(lan)).days
    if tuoi > int(c["chu_ky_ngay"]):
        return "🛎", f"quá hạn: nạp cuối {lan} ({tuoi} ngày > chu kỳ {c['chu_ky_ngay']})"
    return "🟢", f"nạp cuối {lan} ({tuoi} ngày, chu kỳ {c['chu_ky_ngay']})"


def lenh_nguon(cat: list[str] | None, *, giam_sat=None, cau_hinh: dict | None = None, hom_nay: date | None = None) -> int:
    ch = cau_hinh or doc_cau_hinh()
    giam_sat = giam_sat or _nap("giam_sat_to_chuc")
    if cat:
        sid, tep = cat
        c = (ch.get("nguon") or {}).get(sid)
        if not c or c.get("dieu_kien") or not c.get("dong_dau"):
            print(f"✗ {sid}: chưa có vùng cắt đã kiểm trong {CAU_HINH.relative_to(REPO)}")
            return MA_TU_CHOI
        vung = cat_vung(Path(tep).read_text(encoding="utf-8"), c)
        if vung is None:
            print(f"✗ {sid}: không thấy đủ hai mốc vùng («{c['dong_dau']}» … «{c['dong_cuoi']}») — trang đổi bố cục? KHÔNG nạp.")
            return MA_KHONG_DO
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=f"_{sid}.txt", delete=False) as f:
            f.write(vung)
        print(f"Vùng cắt {sid}: {len(vung.splitlines())} dòng ⇒ nạp qua giam_sat_to_chuc --nap-van-ban")
        try:
            return giam_sat._nap_van_ban(sid, f.name)
        finally:
            Path(f.name).unlink(missing_ok=True)
    try:
        so = json.loads(giam_sat.SO_NGUON.read_text(encoding="utf-8"))["sources"]
    except (OSError, ValueError, KeyError) as e:
        print(f"⚪ KHÔNG ĐO ĐƯỢC — sổ nguồn: {e}")
        return MA_KHONG_DO
    theo_id = {s["id"]: s for s in so}
    hom_nay = hom_nay or date.today()
    qua_han = False
    print("Trạm nguồn cần trình duyệt (làn Chrome):")
    for sid, c in (ch.get("nguon") or {}).items():
        ky, mo_ta = trang_thai_nguon(c, theo_id.get(sid), hom_nay)
        qua_han |= ky == "🛎"
        print(f"  {ky} {sid} {c['ten']} — {mo_ta}")
        if ky == "🛎":
            print(f"     → mở {c['url']} trong Chrome · get_page_text · lưu văn bản ra tệp · "
                  f"`python3 tools/lan_chrome.py nguon --cat {sid} <tệp>`")
    return MA_QUA_HAN if qua_han else MA_OK


# ───────────────────────── main ─────────────────────────

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    sub = ap.add_subparsers(dest="lenh", required=True)
    p = sub.add_parser("toan-van")
    p.add_argument("--pmid", required=True)
    p.add_argument("--url", required=True, help="URL bài ĐANG mở (location.href sau chuyển hướng)")
    p.add_argument("--doi", default="")
    p.add_argument("--cau-hinh", default=None, help="JSON cấu hình thử cho miền CHƯA có trong cau_hinh.json")
    p.add_argument("--cho", type=int, default=100, help="đợi tối đa N giây khi chưa đủ nhịp (mặc định 100)")
    p.add_argument("--tap-chi", default="", help="tên tạp chí (viết tắt NLM) — CHỈ khi bài không có DOI (chuyển cho --kiem/--nhan)")
    p = sub.add_parser("pdf")
    p.add_argument("--pmid", required=True)
    p.add_argument("--kiem", default="", help="chuỗi URL PDF phải chứa (PII / hậu tố DOI)")
    p = sub.add_parser("nhan")
    p.add_argument("--pmid", required=True)
    p.add_argument("--url", required=True)
    p.add_argument("--doi", default="")
    p.add_argument("--thu-muc", type=Path, default=TAI_VE)
    p.add_argument("--tap-chi", default="", help="tên tạp chí (viết tắt NLM) — CHỈ khi bài không có DOI (chuyển cho --kiem/--nhan)")
    p = sub.add_parser("hang-cho")
    p.add_argument("--mien", default=None)
    p.add_argument("--json", type=Path, default=None)
    p.add_argument("--khoang-trong", action="store_true", help="chỉ ứng viên khoảng trống (G5) chưa có toàn văn + trình tự chạy")
    p = sub.add_parser("nguon")
    p.add_argument("--cat", nargs=2, metavar=("SRC", "TEP"), default=None)
    a = ap.parse_args(argv)
    if a.lenh == "toan-van":
        return lenh_toan_van(a.pmid, a.url, a.doi, a.cau_hinh, a.cho, tap_chi=a.tap_chi)
    if a.lenh == "pdf":
        return lenh_pdf(a.pmid, a.kiem)
    if a.lenh == "nhan":
        return lenh_nhan(a.pmid, a.url, a.doi, a.thu_muc, tap_chi=a.tap_chi)
    if a.lenh == "hang-cho":
        return lenh_hang_cho(a.mien, a.json, a.khoang_trong)
    return lenh_nguon(a.cat)


if __name__ == "__main__":
    sys.exit(main())
