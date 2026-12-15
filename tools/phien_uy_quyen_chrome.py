#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PHIÊN UỶ QUYỀN CHROME — bác sĩ nói MỘT câu mỗi phiên, Claude đọc và LƯU bản sao toàn văn trong phiên đó (04/10/2026).

VÌ SAO CÓ. Làn trình duyệt có bác sĩ (`tools/doc_toan_van_co_nguoi.py`) hỏi bác sĩ cho TỪNG tệp trước khi lưu, nên một buổi
vượt chặn Cloudflare chỉ lưu được vài bài. Bác sĩ yêu cầu 04/10: «khi tôi đăng nhập làn Chrome thì uỷ quyền truy cập toàn văn và
tải trong phiên làm việc đó luôn», chọn LƯU «HTML thân bài + PDF nếu có», phiên kéo dài «đến khi bác sĩ nói "dừng"».

GIỚI HẠN — không mở rộng được bằng cờ:
  • Phiên chỉ mở bằng LỜI BÁC SĨ trong chat, cho TỪNG phiên (`--mo "<nguyên văn>"`). Agent KHÔNG suy uỷ quyền từ việc bác sĩ đã
    đăng nhập và KHÔNG tự mở phiên. Quyền tải là của phiên đó; hết ngày phiên tự đóng, phiên sau phải có lời mới — NGOẠI LỆ
    bác sĩ quyết 04/10/2026: lời uỷ quyền THƯỜNG TRỰC «… và cho tất cả các vấn đề tương tự khác không hỏi lại tôi nữa»
    (doctrine `_CONNECTOR-CHUNG-CU.md` §2septies mục 8) được dùng làm lời mở phiên, vẫn ghi nguyên văn kèm ngày nói.
  • Uỷ quyền đọc ngày 03/10 (`dieu-khoan-bac-si-uy-quyen.json`) ghi phạm vi «tóm tắt… KHÔNG lưu toàn văn». Lưu bản sao là phạm vi
    RỘNG HƠN ⇒ cần lời phiên này; và CHỈ áp cho NXB đã có uỷ quyền đọc còn hiệu lực — tính LÚC KIỂM từng bài, nên uỷ quyền
    thêm/rút giữa phiên có hiệu lực ngay. NXB chưa kiểm điều khoản ⇒ không lưu. NGOẠI LỆ 12/11/2026 (bác sĩ: «Thêm Cambridge vào
    làn Chrome»): NXB mà CHÍNH điều khoản cho phép tải-lưu-đánh chỉ mục để TDM phi thương mại (`TDM_CHO_PHEP_LUU` của
    doc_toan_van_co_nguoi.py — Cambridge University Press) thuộc phạm vi phiên không cần uỷ quyền, CHỈ với trang trên miền của
    NXB đó (cambridge.org); vẫn cần lời mở phiên, trần và nhịp như mọi NXB.
    Cơ sở dữ liệu (DynaMed/EBSCO, Scopus, Web of Science) KHÔNG BAO GIỜ thuộc phiên — điều khoản cấm dùng nội dung với AI.
  • Điều khoản nhà xuất bản KHÔNG đổi: tài khoản cá nhân cho phép đọc cá nhân; tải nhiều tự động có thể bị NXB khoá tài khoản.
    Trách nhiệm điều khoản thuộc bác sĩ. Vì vậy có TRẦN mỗi miền (TRAN_MOI_MIEN bài/phiên) và NHỊP (≥ NGHI_TOI_THIEU_GIAY giây
    giữa hai bài cùng miền) như một người đọc — không dùng cờ để tắt.
  • Claude KHÔNG bấm xác minh chống bot, KHÔNG giải CAPTCHA, KHÔNG gõ tài khoản/mật khẩu — bác sĩ tự làm trên trang.
  • Lưu CHỈ thân bài (`<article>`/`<main>`, bỏ đầu trang có thông tin tài khoản) và PDF của NXB; tệp ngoài git
    (`EBM-Dashboards/toan_van_oa/PMID-<n>_CHR.html|pdf`), dùng cá nhân, không phân phối lại. Hậu tố `_CHR` ≠ `_UPW` (OA): kho và
    bộ đọc sâu gắn nhãn «có bản quyền, KHÔNG phải OA».

QUY TRÌNH (Claude làm; bác sĩ chỉ vượt chặn/đăng nhập và nói câu uỷ quyền):
  1. Bác sĩ nói trong chat, ví dụ «uỷ quyền phiên: đọc và lưu toàn văn các bài trong phiếu» ⇒
     `python3 tools/phien_uy_quyen_chrome.py --mo "<nguyên văn lời bác sĩ>"`.
  2. Trước MỖI bài: `--kiem <PMID> --url <URL> [--doi <DOI>]` (mã 0 = được; 3 = dừng/đợi — đọc lý do).
  3. Trên tab, trong MỘT lần nạp trang: tạo Blob của thân bài (dòng đầu `<!-- ebm-phien:<mã phiên> pmid:<n> url:<URL> -->`);
     PDF của NXB (fetch cùng nguồn) NHÚNG vào chính tệp HTML đó dạng `<script type="application/pdf;base64" id="ebm-pdf">…`
     ⇒ mỗi bài chỉ MỘT lần tải. Đo 04/10: Chrome chặn lặng lẽ lần tải tự động thứ hai trên cùng trang và GHI NHỚ lệnh chặn cho
     miền; nạp lại trang để tải tiếp làm Cloudflare chặn lại (ahajournals). Rồi `--nhan <PMID> --tep <tệp> --url <URL>
     [--doi <DOI>]` (kiểm loại, cỡ, dấu phiên, không ghi đè; tách PDF nhúng ra `_CHR.pdf`; chuyển vào kho; nhật ký kèm SHA-256).
     Từ 17/10/2026 bước 2–3 đóng gói ở `tools/lan_chrome.py` (`toan-van` in mã JS `tools/lan_chrome/bo_luu.js` đã điền cấu hình
     NXB đã kiểm · `pdf` · `nhan` · `hang-cho`) — mọi luật kiểm tệp vẫn nằm ở `--nhan` của công cụ này.
  4. `python3 tools/doc_sau_toan_van.py --pmid <PMID…>` sinh bản đọc sâu từ PDF `_CHR`.
  5. Bác sĩ nói «dừng» ⇒ `--dung`. `--trang-thai` xem phiên đang mở.
Mã thoát: 0 được/xong · 2 KHÔNG ĐO ĐƯỢC / không đọc-ghi được tệp (kho vắng — không tự tạo; sổ phiên hỏng — không ghi đè) · 3 bị
từ chối (ngoài phạm vi, hết phiên, quá trần, chưa đủ nhịp, tệp sai). Phiên cũ được LƯU TRỮ ở `state/phien-uy-quyen-chrome/<mã>.json`
khi mở phiên mới (không ghi đè nhật ký SHA-256 + lời bác sĩ).
Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parent.parent


def _goc_du_lieu(ten: str) -> Path:
    """Gốc dữ liệu ngoài git qua `ban_sao_tran.duong_goc` (lồng rồi anh em — TT-07, 15/10/2026: cùng cách định vị với mọi công
    cụ của kho toàn văn). Không thấy ⇒ vị trí lồng; `--mo`/`--nhan` rào `is_dir()` và KHÔNG tự tạo kho (TT-05)."""
    try:
        sp = importlib.util.spec_from_file_location("_bst_puq", Path(__file__).resolve().parent / "ban_sao_tran.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m.duong_goc(ten, REPO) or (REPO / ten)
    except Exception:  # noqa: BLE001 — thiếu bộ định vị ⇒ vị trí lồng như trước
        return REPO / ten


SO_PHIEN = REPO / "state" / "phien-uy-quyen-chrome.json"
KHO = _goc_du_lieu("EBM-Dashboards") / "toan_van_oa"
HAU_TO = "_CHR"
TRAN_MOI_MIEN = 20            # bài (PMID khác nhau) mỗi miền trong một phiên
NGHI_TOI_THIEU_GIAY = 60      # giữa hai bài cùng miền
CAN_CU_MIN = 20               # ký tự tối thiểu của lời bác sĩ
CO_HTML = (5_000, 30_000_000)  # byte của HTML SAU KHI tách PDF nhúng (thân bài ngắn nhất … trần an toàn)
CO_TEP_TAI = 120_000_000       # trần tệp tải về (HTML + PDF nhúng base64)
CO_PDF = (20_000, 60_000_000)
# Cơ sở dữ liệu tra cứu — điều khoản cấm dùng nội dung với AI; KHÔNG BAO GIỜ thuộc phiên dù có uỷ quyền khác.
KHONG_BAO_GIO = ("EBSCO (DynaMed)", "Scopus (Elsevier)", "Clarivate (Web of Science)")
# Dấu giao diện tài khoản/đầu trang lọt vào tệp ⇒ từ chối (chỉ lưu thân bài).
_DAU_TAI_KHOAN = re.compile(r"\b(sign out|log ?out|my account|đăng xuất|tài khoản của tôi)\b", re.I)
_DAU_PHIEN = re.compile(r"<!--\s*ebm-phien:(?P<ma>[0-9A-Za-z_-]+)\s+pmid:(?P<pmid>\d{1,9})\b")
_PDF_NHUNG = re.compile(r'<script type="application/pdf;base64" id="ebm-pdf">(?P<b64>[A-Za-z0-9+/=\s]+)</script>')


def tach_pdf_nhung(van_ban: str) -> tuple[str, bytes | None, str]:
    """(HTML đã gỡ khối PDF nhúng, byte PDF | None, lý do lỗi). Khối nhúng hỏng/không phải PDF ⇒ lỗi (không im lặng bỏ)."""
    import base64
    import binascii
    m = _PDF_NHUNG.search(van_ban)
    if not m:
        if '<script type="application/pdf;base64" id="ebm-pdf">' in van_ban:
            return van_ban, None, "khối PDF nhúng hỏng (có thẻ mở nhưng nội dung không phải base64/thiếu thẻ đóng)"
        return van_ban, None, ""
    try:
        pdf = base64.b64decode(re.sub(r"\s+", "", m.group("b64")), validate=True)
    except (binascii.Error, ValueError):
        return van_ban, None, "khối PDF nhúng không phải base64 hợp lệ"
    if not pdf.startswith(b"%PDF-") or not CO_PDF[0] <= len(pdf) <= CO_PDF[1]:
        return van_ban, None, f"khối nhúng không phải PDF hợp lệ ({len(pdf)} byte)"
    return van_ban[:m.start()] + van_ban[m.end():], pdf, ""


def _nap_dtv():
    sp = importlib.util.spec_from_file_location("_dtv_phien", Path(__file__).resolve().parent / "doc_toan_van_co_nguoi.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = m
    sp.loader.exec_module(m)
    return m


def _bay_gio() -> datetime:
    return datetime.now().astimezone()


def doc_so(tep: Path | None = None) -> tuple[str, dict | None]:
    """(«vang» | «hong» | «ok», phiên). «hong» = tệp CÓ mà không đọc được / sai khuôn — khác «vang» (TT-02, 15/10/2026): sổ hỏng
    không bao giờ bị coi như «không có phiên» để rồi bị `--mo` ghi đè (mất nhật ký SHA-256 và lời bác sĩ)."""
    tep = tep or SO_PHIEN
    if not tep.exists():
        return "vang", None
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "hong", None
    if not (isinstance(d, dict) and d.get("ma") and isinstance(d.get("lich_su", []), list)):
        return "hong", None
    return "ok", d


def doc_phien(tep: Path | None = None) -> dict | None:
    """Phiên trong sổ (mở hay đã đóng), hoặc None khi sổ vắng/hỏng — hỏng ⇒ None (fail-closed: không có phiên để KIỂM/NHẬN; còn
    `--mo`/`--dung`/`--trang-thai` báo «KHÔNG ĐO ĐƯỢC» mã 2 và không ghi đè — xem `doc_so`)."""
    trang, d = doc_so(tep)
    return d if trang == "ok" else None


def phien_mo(bay_gio: datetime | None = None, tep: Path | None = None) -> dict | None:
    """Phiên CÒN HIỆU LỰC: chưa đóng và mở trong CÙNG ngày (hết ngày tự đóng)."""
    d = doc_phien(tep)
    if not d or d.get("dong_luc"):
        return None
    bay_gio = bay_gio or _bay_gio()
    try:
        mo = datetime.fromisoformat(d["mo_luc"])
    except (KeyError, ValueError, TypeError):
        return None
    return d if mo.date() == bay_gio.date() and mo <= bay_gio else None


def _go(*tep: Path) -> None:
    """Gỡ tệp (bỏ qua tệp vắng/lỗi) — dọn tệp tạm và tệp dở của một lượt ghi hỏng."""
    for t in tep:
        try:
            t.unlink(missing_ok=True)
        except OSError:
            pass


def _ghi(d: dict, tep: Path | None = None) -> None:
    tep = tep or SO_PHIEN
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_name(tep.name + f".tam-{os.getpid()}")
    try:
        tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        os.replace(tam, tep)
    except OSError:
        _go(tam)
        raise


def thu_muc_luu_tru(tep: Path | None = None) -> Path:
    """Nơi lưu trữ các phiên CŨ: `state/phien-uy-quyen-chrome/<mã>.json` (cạnh sổ, cùng tên gốc)."""
    tep = tep or SO_PHIEN
    return tep.parent / tep.stem


def luu_tru_phien(d: dict, tep: Path | None = None) -> Path:
    """Chép phiên cũ sang thư mục lưu trữ TRƯỚC khi sổ nhận phiên mới (TT-02, 15/10/2026 — trước đó `--mo` ghi đè, mất nhật ký
    SHA-256 + lời bác sĩ của phiên trước mà docstring hứa giữ). Đã có bản trùng nội dung ⇒ giữ nguyên; trùng tên khác nội dung ⇒
    thêm hậu tố, không ghi đè. Lỗi ⇒ ném (người gọi KHÔNG mở phiên mới)."""
    thu_muc = thu_muc_luu_tru(tep)
    ten = re.sub(r"[^0-9A-Za-z_-]", "_", str(d.get("ma") or "khong-ro-ma"))[:40]
    noi_dung = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
    for i in range(100):
        dich = thu_muc / (f"{ten}.json" if i == 0 else f"{ten}-{i}.json")
        if not dich.exists():
            _ghi(d, dich)
            return dich
        try:
            if dich.read_text(encoding="utf-8") == noi_dung:
                return dich
        except OSError:
            continue
    raise OSError(f"không tìm được tên lưu trữ trống cho phiên {ten}")


def nxb_duoc_luu(dtv, hom_nay=None) -> list[str]:
    """NXB thuộc phạm vi lưu, không thuộc KHONG_BAO_GIO: (1) có uỷ quyền đọc CÒN HIỆU LỰC (khoá «cam» của DIEU_KHOAN_NXB), hoặc
    (2) NXB mà CHÍNH điều khoản cho phép lưu bản sao để TDM phi thương mại (`TDM_CHO_PHEP_LUU` — 12/11/2026, Cambridge) — không cần
    uỷ quyền vì NXB cho phép; trang vẫn phải nằm trên miền của NXB (xét ở `kiem`), hoặc (3) NXB khai giấy phép mở cho nội dung
    trên miền (`GIAY_PHEP_MO_CAP_NXB` — 13/12/2026), khớp theo URL trang. Bộ điều khoản thiếu bảng (2)/(3) ⇒ bỏ bảng đó."""
    ra = [ten for ten in dtv.DIEU_KHOAN_NXB if ten not in KHONG_BAO_GIO and dtv.uy_quyen_bac_si(ten, hom_nay)]
    ra += [ten for ten in (getattr(dtv, "TDM_CHO_PHEP_LUU", None) or {}) if ten not in KHONG_BAO_GIO and ten not in ra]
    return ra + [ten for ten in (getattr(dtv, "GIAY_PHEP_MO_CAP_NXB", None) or {}) if ten not in KHONG_BAO_GIO and ten not in ra]


def nxb_cua_lan(dtv, doi: str = "", url: str = "", tap_chi: str = "") -> tuple[str | None, tuple[str, ...], bool]:
    """(tên NXB, miền đã khai của NXB, có phải mục TDM_CHO_PHEP_LUU) cho một bài của làn lưu bản sao.

    Bảng «cấm» (`nxb_cua`) xét TRƯỚC: bài khớp một NXB «cấm» thì theo luật uỷ quyền của NXB đó, dù trang ở đâu. Không khớp ⇒ tra
    `nxb_tdm_cho_phep` (12/11/2026). Bộ điều khoản không có hàm tra TDM (bộ giả trong test cũ) ⇒ coi như bảng TDM rỗng."""
    ten, d = dtv.nxb_cua(doi=doi, url=url)
    if ten:
        return ten, tuple((d or {}).get("mien") or ()), False
    tra = getattr(dtv, "nxb_tdm_cho_phep", None)
    ten, d = tra(doi=doi, url=url) if tra else (None, None)
    if ten:
        return ten, tuple((d or {}).get("mien") or ()), True
    # Giấy phép mở khai ở CẤP NXB (13/12/2026 — «Giải quyết hết hàng chờ Chrome»): nội dung trên MIỀN (và tiền tố đường dẫn, nếu
    # khai) của NXB mang giấy phép mở ⇒ lưu bản sao như dây chuyền OA, cho cả bài KHÔNG có DOI (tầng Unpaywall cần DOI). Khớp theo
    # URL TRANG, không theo DOI ⇒ trang luôn nằm trên miền NXB; trả cờ «chỉ miền NXB» như mục TDM (miền nền tảng của cấu hình làn
    # — PMC, Europe PMC… — không được tính).
    tra = getattr(dtv, "giay_phep_mo_cap_nxb", None)
    ten, d = tra(url) if tra and url else (None, None)
    if ten:
        return ten, tuple((d or {}).get("mien") or ()), True
    # 14/12/2026 (35 ứng viên khoảng trống bị chặn «chưa kiểm điều khoản»/«chưa có DOI»): URL hàng chờ là doi.org/trang PubMed nên
    # không khớp miền nào. (a) mục giấy phép mở khai `doi` ⇒ NHẬN DIỆN NXB (cờ «chỉ miền NXB»; `pham_vi_trang` còn đòi URL trang
    # khớp đúng mục đó). (b) bài KHÔNG DOI ⇒ tên tạp chí (NXB_THEO_TAP_CHI) — DOI luôn thắng, tên tạp chí chỉ là đường cuối.
    tra = getattr(dtv, "nxb_giay_phep_mo_theo_doi", None)
    ten, d = tra(doi) if tra and doi else (None, None)
    if ten:
        return ten, tuple((d or {}).get("mien") or ()), True
    tra = getattr(dtv, "nxb_theo_tap_chi", None)
    ten = (tra(tap_chi)[0] if tra and tap_chi and not doi else None)
    for bang, la_tdm in (("DIEU_KHOAN_NXB", False), ("TDM_CHO_PHEP_LUU", True), ("GIAY_PHEP_MO_CAP_NXB", True)):
        d = (getattr(dtv, bang, None) or {}).get(ten) if ten else None
        if d is not None:
            return ten, tuple(d.get("mien") or ()), la_tdm
    return None, (), False


def mo(can_cu: str, *, bay_gio: datetime | None = None, tep: Path | None = None, dtv=None) -> tuple[int, str]:
    """Mở phiên bằng NGUYÊN VĂN lời bác sĩ. Đã có phiên mở cùng ngày ⇒ từ chối (đóng trước rồi mở lại)."""
    can_cu = (can_cu or "").strip()
    if len(can_cu) < CAN_CU_MIN:
        return 3, f"lời bác sĩ phải ghi NGUYÊN VĂN, ≥ {CAN_CU_MIN} ký tự — agent không tự mở phiên"
    bay_gio = bay_gio or _bay_gio()
    trang, cu = doc_so(tep)
    if trang == "hong":
        return 2, (f"⚪ KHÔNG ĐO ĐƯỢC — sổ phiên {(tep or SO_PHIEN).name} CÓ mà không đọc được — KHÔNG ghi đè (nhật ký phiên "
                   "cũ ở trong đó); bác sĩ xem/chuyển tệp đi rồi mở lại")
    if phien_mo(bay_gio, tep):
        return 3, "đã có phiên đang mở hôm nay — `--dung` trước nếu muốn mở phiên mới"
    dtv = dtv or _nap_dtv()
    nxb = nxb_duoc_luu(dtv, bay_gio.date())
    if not nxb:
        return 3, "không NXB nào có uỷ quyền đọc còn hiệu lực — phiên không có gì để lưu (ghi uỷ quyền trước, đúng lời bác sĩ)"
    if cu is not None:
        try:
            luu_tru_phien(cu, tep)
        except OSError as e:
            return 2, f"không lưu trữ được phiên cũ {cu.get('ma')} ({type(e).__name__}) — KHÔNG mở phiên mới (không ghi đè nhật ký)"
    d = {"ma": bay_gio.strftime("%Y%m%d-%H%M%S"), "mo_luc": bay_gio.isoformat(timespec="seconds"), "can_cu": can_cu,
         "pham_vi": "đọc và LƯU bản sao (HTML thân bài + PDF của NXB) vào kho ngoài git, dùng cá nhân, không phân phối lại",
         "nxb": nxb, "tran_moi_mien": TRAN_MOI_MIEN, "nghi_toi_thieu_giay": NGHI_TOI_THIEU_GIAY,
         "ghi_chu": "Điều khoản NXB KHÔNG đổi — trách nhiệm thuộc bác sĩ. Hết ngày tự đóng; bác sĩ nói «dừng» ⇒ --dung.",
         "lich_su": []}
    _ghi(d, tep)
    return 0, f"đã mở phiên {d['ma']} — {len(nxb)} NXB: " + "; ".join(nxb)


def _mien(url: str) -> str:
    from urllib.parse import urlparse
    return (urlparse(url or "").hostname or "").lower()


CAU_HINH_LAN_CHROME = Path(__file__).resolve().parent / "lan_chrome" / "cau_hinh.json"

# Miền có điều khoản/thông báo RIÊNG cấm đưa nội dung vào công cụ AI — chặn TRƯỚC mọi danh sách cho phép (kể cả khi miền nằm
# trong cấu hình làn Chrome, vốn chỉ chứng nhận CẤU TRÚC trang đã kiểm, không chứng nhận điều khoản). Mỗi mục kèm căn cứ.
MIEN_CAM_AI_RIENG: dict[str, str] = {
    "uroweb.org": "EAU — điều khoản trang cấm đưa nội dung guideline vào công cụ AI khi chưa có văn bản cho phép "
                  "(agent dựng dashboard BPH đọc 06/11/2026)",
    "auajournals.org": "AUA (J Urol) — trang hiển thị thông báo cấm dùng nội dung với công cụ AI "
                       "(agent dựng dashboard Té ngã–tiểu không tự chủ ghi nhận 06/11/2026)",
}


def mien_lan_chrome(cau_hinh: dict | None = None) -> tuple[str, ...]:
    """Miền nền tảng NXB/trạm nguồn ĐÃ KIỂM THẬT của làn Chrome (`cau_hinh.json` → «nxb».*.«mien»; «*.» bỏ thành hậu tố).

    Đọc không được ⇒ () (fail-closed: chỉ còn miền của DIEU_KHOAN_NXB)."""
    if cau_hinh is None:
        try:
            cau_hinh = json.loads(CAU_HINH_LAN_CHROME.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return ()
    ra: list[str] = []
    for c in ((cau_hinh or {}).get("nxb") or {}).values():
        for m in (c.get("mien") or []) if isinstance(c, dict) else []:
            m = str(m).strip().lower()
            ra.append(m[2:] if m.startswith("*.") else m)
    return tuple(x for x in ra if x)


def mien_duoc_phep(mien: str, *nhom_mien: tuple[str, ...]) -> bool:
    """`mien` đúng bằng hoặc là miền con (ngăn bằng dấu chấm) của một miền trong các nhóm — không so chuỗi con."""
    mien = (mien or "").lower()
    return bool(mien) and any(mien == m or mien.endswith("." + m) for nhom in nhom_mien for m in nhom if m)


# Loại kết quả của phép kiểm TĨNH `pham_vi_trang` — `lan_chrome.py hang-cho` dịch sang nhãn cột bằng NHAN_PHAM_VI, KHÔNG so
# chuỗi lý do. Thêm loại mới thì thêm nhãn cùng lúc; loại không có nhãn ⇒ bảng in «✗ <loại>» (không bao giờ «✓»).
PV_DUOC, PV_CAM_AI, PV_THIEU_URL = "duoc", "cam_ai", "thieu_url"
PV_CHUA_KIEM, PV_NGOAI_PHAM_VI, PV_NGOAI_MIEN = "chua_kiem_dieu_khoan", "ngoai_pham_vi", "ngoai_mien_nxb"
PV_CHUA_RO = "chua_ro_dieu_khoan"   # 14/12/2026: đã thử đọc điều khoản mà chưa kết luận được (NXB_CHUA_RO) — kèm lý do
NHAN_PHAM_VI: dict[str, str] = {
    PV_DUOC: "✓",
    PV_CAM_AI: "✗ cấm AI — bác sĩ tự đọc",
    PV_THIEU_URL: "✗ thiếu URL",
    PV_CHUA_KIEM: "✗ chưa kiểm điều khoản",
    PV_NGOAI_PHAM_VI: "✗ ngoài phạm vi",
    PV_NGOAI_MIEN: "✗ ngoài miền NXB",
    PV_CHUA_RO: "✗ chưa rõ điều khoản",
}


def pham_vi_trang(url: str, doi: str = "", *, dtv=None, cau_hinh: dict | None = None, hom_nay=None,
                  duoc: set[str] | None = None, tap_chi: str = "") -> tuple[str, str, str | None, bool]:
    """Phần TĨNH của `kiem` — trang này (URL + DOI) có thuộc phạm vi lưu bản sao không, KHÔNG xét phiên/trần/nhịp.

    Trả (loại PV_*, lý do, tên NXB, có phải mục TDM). MỘT nguồn sự thật cho cả `--kiem` lẫn cột «phạm vi phiên» của
    `lan_chrome.py hang-cho` (13/12/2026: bảng in «✓» cho 13 bài www.auajournals.org trong khi `--kiem` từ chối vì AUA cấm AI —
    bảng từng chép lại một phần luật, bỏ sót miền cấm AI riêng và luật trang bên thứ ba). Thứ tự giữ nguyên như `kiem` trước khi
    tách: miền cấm AI riêng → NXB → thiếu URL → phạm vi NXB → miền của NXB/cấu hình làn. `duoc` = `nxb_duoc_luu` đã tính sẵn
    (người gọi lặp nhiều bài); vắng ⇒ tính tại chỗ theo `hom_nay`."""
    mien = _mien(url)
    # Miền cấm AI riêng xét TRƯỚC mọi thứ — bất kể NXB/DOI/uỷ quyền nào.
    cam = [m for m in MIEN_CAM_AI_RIENG if mien_duoc_phep(mien, (m,))]
    if cam:
        return PV_CAM_AI, (f"trang ở {mien} có điều khoản RIÊNG cấm dùng với AI ({MIEN_CAM_AI_RIENG[cam[0]]}) — không đọc/lưu; "
                           "xếp bài cho bác sĩ đọc trực tiếp hoặc tìm bản trên miền của NXB"), None, False
    dtv = dtv or _nap_dtv()
    ten, mien_nxb, la_tdm = nxb_cua_lan(dtv, doi, url, tap_chi=tap_chi)
    if not ten:
        # 14/12/2026: NXB đã thử đọc điều khoản mà chưa kết luận được ⇒ ✗ kèm LÝ DO, không lẫn vào «chưa kiểm» vô danh.
        tra = getattr(dtv, "nxb_chua_ro", None)
        cr, dcr = tra(doi=doi, tap_chi="" if doi else tap_chi) if tra else (None, None)
        if cr:
            return PV_CHUA_RO, (f"NXB {cr}: CHƯA RÕ điều khoản ({(dcr or {}).get('thu_luc', '')}) — {(dcr or {}).get('ly_do', '')}; "
                                "không đọc/lưu tới khi đọc được điều khoản (dời mục sang bảng đúng qua PR)"), cr, False
    # Phạm vi tính LÚC KIỂM, không chỉ theo ảnh chụp lúc mở: NXB có uỷ quyền đọc CÒN HIỆU LỰC ngay bây giờ. Bác sĩ uỷ quyền thêm
    # NXB khi phiên đang mở (04/10: «J Rheumatol uỷ quyền») thì áp ngay; rút uỷ quyền (xoá mục/het_han) thì dừng ngay.
    # `d["nxb"]` chỉ còn là ảnh chụp lúc mở để đối chiếu. KHONG_BAO_GIO đã bị loại sẵn trong nxb_duoc_luu.
    if not ten and not mien:
        # 20/11/2026: thiếu URL mà tiền tố DOI không có trong bảng (vd 10.1207 — tiền tố cũ của T&F, 10.1191 — SAGE) thì KHÔNG
        # xác định được NXB; báo «không thuộc phạm vi» ở đây từng làm agent suýt kết luận T&F/SAGE chưa có uỷ quyền. Vẫn fail-closed.
        return PV_THIEU_URL, "thiếu URL trang bài — chỉ PMID/DOI chưa xác định được NXB; thêm --url rồi kiểm lại", None, False
    if duoc is None:
        duoc = set(nxb_duoc_luu(dtv, hom_nay))
    if not ten or ten not in duoc:
        return (PV_NGOAI_PHAM_VI if ten else PV_CHUA_KIEM,
                f"NXB của bài ({ten or 'chưa kiểm điều khoản'}) KHÔNG thuộc phạm vi phiên — đọc theo làn thường, không lưu",
                ten, la_tdm)
    if not mien:
        return PV_THIEU_URL, "thiếu URL trang bài", ten, la_tdm
    # NXB cho phép TDM (12/11/2026): quyền lưu đến từ điều khoản của CHÍNH NXB cho nội dung trên nền tảng của nó ⇒ trang PHẢI nằm
    # trên miền của NXB; miền nền tảng của cấu hình làn Chrome (PMC, Europe PMC…) KHÔNG được tính — bản ở đó theo điều khoản/giấy
    # phép riêng của nơi lưu (bản OA đi dây chuyền OA).
    if la_tdm and not mien_duoc_phep(mien, mien_nxb):
        return PV_NGOAI_MIEN, (f"trang ở {mien} KHÔNG thuộc miền của {ten} ({', '.join(mien_nxb) or 'chưa khai miền'}) — quyền lưu "
                               "để TDM chỉ áp cho nội dung trên nền tảng của chính NXB; mở bài trên miền đó hoặc đi làn "
                               "thường/dây chuyền OA"), ten, la_tdm
    # Giấy phép mở cấp NXB mà NXB được NHẬN DIỆN theo DOI/tên tạp chí (14/12/2026): giấy phép chỉ áp khi chính URL trang khớp
    # đúng mục đó — miền, tiền tố đường dẫn, phần loại trừ (pagepressjournals.org lưu nhiều tạp chí; IMR Press loại BJHM).
    gp = getattr(dtv, "giay_phep_mo_cap_nxb", None)
    if ten in (getattr(dtv, "GIAY_PHEP_MO_CAP_NXB", None) or {}) and (gp(url)[0] if gp else None) != ten:
        return PV_NGOAI_MIEN, (f"trang {url} không nằm trong phần miền/đường dẫn mà {ten} khai giấy phép mở — giấy phép cấp NXB "
                               "chỉ áp cho đúng phần đã khai; mở bài trên trang của chính tạp chí"), ten, la_tdm
    # TRANG phải nằm trên MIỀN đã khai của chính NXB đó (06/11/2026). `nxb_cua` xét tiền tố DOI TRƯỚC miền, nên bài Elsevier
    # (DOI 10.1016/…) mở trên trang của HIỆP HỘI (uroweb.org — EAU) vẫn được báo «được» theo uỷ quyền Elsevier, trong khi chính
    # trang hiệp hội có điều khoản RIÊNG cấm đưa nội dung guideline vào công cụ AI (agent lô 3 tầng C2 phát hiện, 06/11/2026).
    # DOI chỉ cho biết NXB của bài, không cho biết điều khoản của trang bên thứ ba ⇒ ngoài miền đã khai thì fail-closed.
    if not la_tdm and not mien_duoc_phep(mien, mien_nxb, mien_lan_chrome(cau_hinh)):
        return PV_NGOAI_MIEN, (
            f"trang ở {mien} KHÔNG thuộc miền đã khai của {ten} ({', '.join(mien_nxb) or 'chưa khai miền'}) và không có trong cấu "
            "hình làn Chrome đã kiểm (tools/lan_chrome/cau_hinh.json) — DOI chỉ cho biết NXB của bài, không cho biết điều khoản "
            "của trang bên thứ ba (hiệp hội, kho lưu trữ; vd uroweb.org cấm dùng với AI). Đọc điều khoản riêng của miền này; "
            "miền thuộc chính NXB thì thêm vào DIEU_KHOAN_NXB hoặc cau_hinh.json qua PR"), ten, la_tdm
    return PV_DUOC, "", ten, la_tdm


def kiem(pmid: str, url: str, doi: str = "", *, bay_gio: datetime | None = None, tep: Path | None = None,
         dtv=None, cau_hinh: dict | None = None, tap_chi: str = "") -> tuple[int, str]:
    """Được đọc/lưu bài này NGAY BÂY GIỜ không: phiên mở · trang trong phạm vi (`pham_vi_trang`) · chưa quá trần miền · đủ nhịp."""
    bay_gio = bay_gio or _bay_gio()
    d = phien_mo(bay_gio, tep)
    if not d:
        return 3, "không có phiên uỷ quyền đang mở hôm nay — bác sĩ nói câu uỷ quyền phiên rồi `--mo`"
    if not re.fullmatch(r"\d{1,9}", str(pmid or "")):
        return 3, "PMID sai dạng"
    loai, ly, ten, la_tdm = pham_vi_trang(url, doi, dtv=dtv, cau_hinh=cau_hinh, hom_nay=bay_gio.date(), tap_chi=tap_chi)
    if loai != PV_DUOC:
        return 3, ly
    mien = _mien(url)
    cua_mien = [x for x in d["lich_su"] if x.get("mien") == mien]
    if str(pmid) not in {x.get("pmid") for x in cua_mien} and len({x.get("pmid") for x in cua_mien}) >= d["tran_moi_mien"]:
        return 3, f"đã đủ {d['tran_moi_mien']} bài ở {mien} trong phiên này — dừng miền này (tránh bị NXB khoá tài khoản)"
    if cua_mien:
        cuoi = max(datetime.fromisoformat(x["luc"]) for x in cua_mien)
        con = d["nghi_toi_thieu_giay"] - (bay_gio - cuoi).total_seconds()
        if con > 0:
            return 3, f"chưa đủ nhịp ở {mien} — đợi thêm {int(con) + 1} giây"
    if la_tdm and ten in (getattr(dtv or _nap_dtv(), "GIAY_PHEP_MO_CAP_NXB", None) or {}):
        return 0, (f"được — phiên {d['ma']}, {ten}, {mien} (nội dung trên miền này mang giấy phép mở khai ở cấp NXB — giữ đúng "
                   "điều kiện giấy phép: ghi nguồn, không thương mại khi là NC)")
    if la_tdm:
        # Điều kiện RIÊNG của điều khoản từng NXB (13/12/2026 — De Gruyter: chỉ lưu qua chức năng NXB cung cấp, không đưa bên thứ
        # ba) in kèm, để người chạy làn thấy đúng điều khoản của NXB đó chứ không chỉ điều kiện chung của Cambridge.
        rieng = ((getattr(dtv or _nap_dtv(), "TDM_CHO_PHEP_LUU", None) or {}).get(ten) or {}).get("dieu_kien") or ()
        return 0, (f"được — phiên {d['ma']}, {ten}, {mien} (chính NXB cho phép lưu để TDM phi thương mại — giữ điều kiện: kèm "
                   "liên kết bài gốc, xoá bản lưu khi dự án kết thúc, không tải hàng loạt"
                   + (f"; điều kiện của chính điều khoản: {' · '.join(rieng)}" if rieng else "") + ")")
    return 0, f"được — phiên {d['ma']}, {ten}, {mien}"


# ───────── CỔNG «KẾT NỐI MÁY TRƯỚC» (bác sĩ 13/12/2026 chiều) ─────────
# Lời bác sĩ (nguyên văn): «Kết hợp làn Chrome và Pubmed,làn Chrome chỉ thực hiện khi các kết nối khác không thể có được trích dẫn
# và toàn văn». Trước đó `lan_chrome hang-cho` chỉ IN gợi ý «① gom OA trước» — không ai kiểm, nên một lượt làn Chrome chạy theo NXB
# mà chưa hỏi PubMed/PMC/Unpaywall cho cả hàng chờ (tốn nhịp và trần 20 bài/miền cho bài có thể đã có bản mở). Nay làn Chrome là
# CỬA CUỐI: PMID chỉ vào làn khi kết nối máy đã được hỏi trong HAN_KET_NOI_MAY_NGAY ngày và không cho toàn văn.
LOI_BAC_SI_KET_NOI_MAY = ("Kết hợp làn Chrome và Pubmed,làn Chrome chỉ thực hiện khi các kết nối khác không thể có được trích dẫn "
                          "và toàn văn")
HAN_KET_NOI_MAY_NGAY = 30
SO_PMC_DA_THU = "khong-oa.txt"     # `gom_toan_van_dashboard` ghi «PMID yyyy-mm-dd»: PubMed/PMC (NCBI · Europe PMC) không cho bản mở
SO_UPW_DA_THU = "upw-da-thu.txt"   # `gom_toan_van_dashboard.tang_unpaywall` ghi «PMID yyyy-mm-dd kết-luận» khi Unpaywall có kết luận
KHONG_CAN_CHROME = "không cần làn Chrome"   # đuôi lý do khi kết nối máy ĐÃ cho toàn văn
_XML_PMC = re.compile(r"PMID-(\d{1,9})_PMC\d+\.xml", re.I)
_SO_DEM: dict = {}


_DEM_TOI_THIEU_NS = 2_000_000_000   # tệp sửa trong 2 giây gần nhất KHÔNG đệm (đồng hồ tệp Windows thô ~15 ms)


def doc_so_ngay(tep: Path) -> dict[str, tuple[str, str]]:
    """{PMID: (ngày ISO, kết luận)} của một sổ dòng «PMID yyyy-mm-dd [kết-luận]». Vắng sổ ⇒ {}. Đệm theo (đường dẫn, mtime, cỡ)
    vì `hang-cho` hỏi hàng trăm PMID một lượt — nhưng tệp vừa sửa (< 2 giây) luôn đọc lại, không đệm: ghi lại sổ ngay sau khi
    đọc có thể giữ nguyên mtime (CI Windows 13/12/2026 đọc trúng bản đệm cũ)."""
    try:
        st = tep.stat()
    except OSError:
        return {}
    khoa = (st.st_mtime_ns, st.st_size)
    dem = _SO_DEM.get(str(tep))
    if dem and dem[0] == khoa:
        return dem[1]
    ra: dict[str, tuple[str, str]] = {}
    for dong in tep.read_text(encoding="utf-8").splitlines():
        phan = dong.split()
        if phan and re.fullmatch(r"\d{1,9}", phan[0]):
            ra[phan[0]] = (phan[1] if len(phan) > 1 else "", phan[2] if len(phan) > 2 else "")
    if time.time_ns() - st.st_mtime_ns >= _DEM_TOI_THIEU_NS:
        _SO_DEM[str(tep)] = (khoa, ra)
    else:
        _SO_DEM.pop(str(tep), None)
    return ra


def ket_noi_may(pmid: str, *, kho: Path | None = None, hom_nay: date | None = None) -> tuple[bool, str]:
    """(được vào làn Chrome không, lý do). ĐƯỢC chỉ khi CẢ HAI kết nối máy đã hỏi PMID này trong HAN_KET_NOI_MAY_NGAY ngày mà không
    cho toàn văn: PubMed/PMC (sổ `khong-oa.txt`) và Unpaywall (sổ `upw-da-thu.txt`, kết luận khác «ok»). Kho đã có XML PMC hoặc sổ
    Unpaywall ghi «ok» ⇒ KHÔNG cần làn Chrome. Kho vắng ⇒ không xác minh được ⇒ không được (fail-closed)."""
    kho = kho or KHO
    hom_nay = hom_nay or date.today()
    pm = str(pmid or "")
    if not kho.is_dir():
        return False, f"⚪ không thấy kho {kho} — không xác minh được kết nối máy (fail-closed)"
    co_xml = sorted(q.name for q in kho.glob(f"PMID-{pm}_PMC*.xml") if _XML_PMC.fullmatch(q.name))
    if co_xml:
        return False, f"đã có toàn văn từ PubMed/PMC ({co_xml[0]}) — {KHONG_CAN_CHROME}"
    han = (hom_nay - timedelta(days=HAN_KET_NOI_MAY_NGAY)).isoformat()
    pmc = doc_so_ngay(kho / SO_PMC_DA_THU).get(pm, ("", ""))[0]
    upw_ngay, upw_kl = doc_so_ngay(kho / SO_UPW_DA_THU).get(pm, ("", ""))
    if upw_kl == "ok" and upw_ngay >= han:
        return False, f"Unpaywall đã cho toàn văn ngày {upw_ngay} — {KHONG_CAN_CHROME}"
    thieu = [ten for ten, ngay in (("PubMed/PMC", pmc), ("Unpaywall", upw_ngay)) if not ngay or ngay < han]
    if thieu:
        return False, (f"chưa hỏi kết nối máy {' + '.join(thieu)} trong {HAN_KET_NOI_MAY_NGAY} ngày — chạy trước: "
                       f"python3 tools/gom_toan_van_dashboard.py --pmid {pm} --unpaywall (bác sĩ 13/12: «{LOI_BAC_SI_KET_NOI_MAY}»)")
    return True, f"kết nối máy không cho toàn văn (PubMed/PMC {pmc} · Unpaywall {upw_ngay}: {upw_kl or '—'}) ⇒ làn Chrome"


_GOM_TV = None


def _cong_noi_dung():
    """Cổng nội dung toàn văn dùng chung (`gom_toan_van_dashboard.la_toan_van_html`, BH160). Lỗi nạp ⇒ None (fail-closed)."""
    global _GOM_TV
    if _GOM_TV is None:
        try:
            sp = importlib.util.spec_from_file_location("_gom_tv_puq", Path(__file__).resolve().parent / "gom_toan_van_dashboard.py")
            m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
            _GOM_TV = m
        except Exception:  # noqa: BLE001
            _GOM_TV = False
    return _GOM_TV or None


def kiem_tep(tep: Path, pmid: str, ma_phien: str, *, meta: dict | None = None) -> tuple[str | None, str]:
    """(loại 'html' | 'pdf' | 'pdf_nhung' | None, lý do). HTML phải mang dấu phiên ĐÚNG mã + PMID ở đầu tệp, không có giao diện tài
    khoản, và thân bài phải là TOÀN VĂN theo CÙNG cổng nội dung với `_UPW.html` (TT-04, 15/10/2026 — trước đó chỉ đòi ≥ 5 000
    byte nên trang chỉ có tóm tắt + «Purchase PDF» lọt vào kho rồi qua cổng BH161). Thân bài KHÔNG phải toàn văn mà có PDF nhúng
    hợp lệ ⇒ 'pdf_nhung': chỉ giữ PDF (mỗi bài chỉ MỘT lần tải — không bỏ phí PDF thật).

    `meta` (13/12/2026): metadata loại bài THẬT đã tra PubMed (`_tra_loai_bai_khi_can`) — nhúng dấu loại bài vào HTML TRƯỚC khi
    chấm, đúng bản sẽ lưu vào kho, nên lúc kiểm kho ngoại tuyến cổng kết luận giống lúc nhận."""
    try:
        co = tep.stat().st_size
        dau = tep.read_bytes()[:4096]
    except OSError as e:
        return None, f"không đọc được tệp: {e}"
    if dau.startswith(b"%PDF-"):
        if not CO_PDF[0] <= co <= CO_PDF[1]:
            return None, f"PDF {co} byte ngoài khoảng {CO_PDF} — trang lỗi/bìa?"
        return "pdf", ""
    if co > CO_TEP_TAI:
        return None, f"tệp {co} byte vượt trần {CO_TEP_TAI}"
    try:
        van_ban = tep.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None, "không phải PDF cũng không phải HTML UTF-8"
    m = _DAU_PHIEN.search(van_ban[:2000])
    if not m or m.group("ma") != ma_phien or m.group("pmid") != str(pmid):
        return None, "HTML thiếu dấu phiên đúng (<!-- ebm-phien:<mã> pmid:<n> … -->) — tệp không do phiên này tạo"
    van_ban, pdf, loi = tach_pdf_nhung(van_ban)
    if loi:
        return None, loi
    if _DAU_TAI_KHOAN.search(van_ban):
        return None, "HTML có giao diện tài khoản (Sign out/My account…) — chỉ lưu thân bài, bỏ đầu trang"
    if meta:
        cong = _cong_noi_dung()
        if cong is None:
            return None, "không nạp được cổng nội dung toàn văn (gom_toan_van_dashboard) — không nhận HTML (fail-closed)"
        van_ban = cong.chen_dau_loai_bai(van_ban, pmid, meta)
    co = len(van_ban.encode("utf-8"))
    if co > CO_HTML[1]:
        return None, f"HTML {co} byte vượt trần {CO_HTML[1]}"
    if co < CO_HTML[0]:
        ly_do = f"HTML {co} byte ngoài khoảng {CO_HTML} — thân bài quá ngắn (chỉ tóm tắt/trang chặn?)"
    else:
        cong = _cong_noi_dung()
        if cong is None:
            ly_do = "không nạp được cổng nội dung toàn văn (gom_toan_van_dashboard) — không nhận HTML (fail-closed)"
        else:
            la_tv, vi_sao = cong.la_toan_van_html(van_ban)  # NGUYÊN VĂN HTML — cổng đọc đề mục tường phí/hậu bài
            if la_tv:
                return "html", ""
            ly_do = f"thân bài KHÔNG phải toàn văn ({vi_sao}) — chỉ tóm tắt/tường phí?"
    if pdf:
        return "pdf_nhung", ly_do + " — chỉ giữ PDF nhúng, bỏ HTML"
    return None, ly_do


def _tra_loai_bai_khi_can(tep: Path, pmid: str, ma_phien: str, tra=None) -> tuple[dict | None, str]:
    """(metadata loại bài để chấm lại, ghi chú). Chỉ tra PubMed khi HTML đúng dấu phiên mà luật chặt từ chối VÀ metadata «tóm lược
    guideline» ĐỔI được kết luận (`cho_qua_neu_la_guideline`) — trang tường phí/chỉ tóm tắt không bao giờ kéo theo lượt tra.
    Metadata phải tự nói là guideline/tóm lược/tuyên bố/đồng thuận (`loai_tom_luoc_guideline`); tra hỏng ⇒ None (luật chặt)."""
    try:
        van_ban = tep.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None, ""
    m = _DAU_PHIEN.search(van_ban[:2000])
    cong = _cong_noi_dung()
    if not m or m.group("ma") != ma_phien or m.group("pmid") != str(pmid) or cong is None:
        return None, ""
    van_ban = tach_pdf_nhung(van_ban)[0]
    if not cong.cho_qua_neu_la_guideline(van_ban):
        return None, ""
    meta, ly = (tra or cong.tra_loai_bai_pubmed)(pmid)
    if not meta:
        return None, f"⚪ {ly or 'không tra được loại bài PubMed'} — giữ luật chặt"
    if not cong.loai_tom_luoc_guideline(meta.get("pubtype"), meta.get("tieu_de")):
        return None, (f"metadata {meta.get('nguon') or 'PubMed'} không nói là guideline/tóm lược (pubtype: "
                      f"{', '.join(meta.get('pubtype') or []) or 'trống'}) — giữ luật chặt")
    return meta, ""


def nhan(pmid: str, tep: Path, url: str, doi: str = "", *, bay_gio: datetime | None = None, so: Path | None = None,
         kho: Path | None = None, dtv=None, tra_loai_bai=None, tap_chi: str = "") -> tuple[int, str]:
    """Kiểm lại phạm vi + tệp ⇒ chuyển vào kho `PMID-<n>_CHR.<ext>` (không ghi đè) ⇒ ghi nhật ký phiên kèm SHA-256.
    `tra_loai_bai(pmid) -> (meta | None, lý do)` thay lượt tra PubMed thật (test). `tap_chi` (viết tắt NLM, CHỈ cho bài không DOI)
    chuyển nguyên cho `kiem` — 15/12/2026: thiếu tham số này thì bài không DOI qua `--kiem --tap-chi` nhưng bị `--nhan` từ chối
    «chưa kiểm điều khoản» (BMJ Clin Evid, Pain Physician)."""
    bay_gio = bay_gio or _bay_gio()
    d = phien_mo(bay_gio, so)
    if not d:
        return 3, "không có phiên uỷ quyền đang mở hôm nay"
    dtv = dtv or _nap_dtv()
    ma, ly_do = kiem(pmid, url, doi, bay_gio=bay_gio, tep=so, dtv=dtv, tap_chi=tap_chi)
    da_co = any(x.get("pmid") == str(pmid) and x.get("mien") == _mien(url) for x in d["lich_su"])
    if ma != 0 and not (da_co and "chưa đủ nhịp" in ly_do):
        return ma, ly_do                      # cùng bài (HTML rồi PDF) không phải đợi nhịp lần hai
    loai, ly = kiem_tep(tep, pmid, d["ma"])
    meta = None
    if loai in (None, "pdf_nhung"):
        meta, ghi_chu = _tra_loai_bai_khi_can(tep, pmid, d["ma"], tra_loai_bai)
        if meta:
            loai, ly = kiem_tep(tep, pmid, d["ma"], meta=meta)
        elif ghi_chu:
            ly = f"{ly} — {ghi_chu}"
    if not loai:
        return 3, ly
    kho = kho or KHO
    if not kho.is_dir():   # TT-05 (15/10/2026): trước đó `kho.mkdir(parents=True)` dựng kho ma ở worktree/bản sao trần
        return 2, (f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {kho} (EBM-Dashboards/ vắng ở cây này) — KHÔNG tự tạo kho; tệp tải về "
                   "giữ nguyên")
    if loai == "pdf":
        cac_tep = {"pdf": tep.read_bytes()}
    else:
        html, pdf, _loi = tach_pdf_nhung(tep.read_text(encoding="utf-8"))
        if meta and loai == "html":
            html = _cong_noi_dung().chen_dau_loai_bai(html, pmid, meta)  # ĐÚNG bản `kiem_tep(meta=…)` đã chấm
        cac_tep = ({} if loai == "pdf_nhung" else {"html": html.encode("utf-8")}) | ({"pdf": pdf} if pdf else {})
    dich = {k: kho / f"PMID-{pmid}{HAU_TO}.{k}" for k in cac_tep}
    co_san = [x.name for x in dich.values() if x.exists()]
    if co_san:
        return 3, f"kho đã có {', '.join(co_san)} — không ghi đè (xoá tay nếu thật sự muốn thay)"
    tb, da_chuyen = [], []
    for k, noi_dung in cac_tep.items():
        tam = dich[k].with_name(dich[k].name + f".tam-{os.getpid()}")
        try:
            tam.write_bytes(noi_dung)
            os.replace(tam, dich[k])
        except OSError as e:
            # TT-01 (15/10/2026): gỡ tệp tạm VÀ tệp đã chuyển xong trong cùng lượt — tệp tạm sót lại từng bị cổng BH161 tính
            # «đã đọc», còn tệp dở chặn lượt thử lại bằng «không ghi đè» trong khi sổ phiên không ghi gì.
            _go(tam, *da_chuyen)
            return 2, f"không ghi được {dich[k].name} vào kho: {e} — đã gỡ tệp dở của lượt này, thử lại được"
        da_chuyen.append(dich[k])
        sha = hashlib.sha256(noi_dung).hexdigest()
        muc = {"luc": bay_gio.isoformat(timespec="seconds"), "pmid": str(pmid), "url": url, "doi": doi,
               "mien": _mien(url), "tep": dich[k].name, "byte": len(noi_dung), "sha256": sha, "loai": k}
        if meta and k == "html":
            muc["loai_bai"] = {x: meta.get(x) for x in ("pubtype", "tieu_de", "nguon", "luc")}
        d["lich_su"].append(muc)
        tb.append(f"{dich[k].name} ({len(noi_dung)} byte, sha256 {sha[:16]}…"
                  + (f"; tóm lược guideline theo {meta.get('nguon')}" if meta and k == "html" else "") + ")")
    try:
        _ghi(d, so)
    except OSError as e:
        # Sổ và kho phải khớp (TT-02): tệp trong kho mà sổ không có làm trần 20 bài/miền và nhịp 60 giây đếm thiếu.
        _go(*da_chuyen)
        return 2, f"không ghi được sổ phiên ({e}) — đã gỡ tệp vừa chuyển vào kho; thử lại được"
    try:
        tep.unlink()                     # tệp tải về đã vào kho — không để bản sao thứ hai trong Downloads
    except OSError:
        pass
    return 0, f"đã lưu {' + '.join(tb)} — phiên {d['ma']}"


def dung(*, bay_gio: datetime | None = None, tep: Path | None = None) -> tuple[int, str]:
    trang, d = doc_so(tep)
    if trang == "hong":
        return 2, "⚪ KHÔNG ĐO ĐƯỢC — sổ phiên CÓ mà không đọc được — KHÔNG ghi; bác sĩ xem tệp"
    if not d or d.get("dong_luc"):
        return 0, "không có phiên đang mở"
    d["dong_luc"] = (bay_gio or _bay_gio()).isoformat(timespec="seconds")
    _ghi(d, tep)
    n = len({x["pmid"] for x in d["lich_su"]})
    return 0, f"đã đóng phiên {d['ma']} — {n} bài, {len(d['lich_su'])} tệp"


def gan_vao_endnote(pmids: list[str], kho: Path, nap=None) -> None:
    """PDF vừa vào kho ⇒ gắn ngay vào bản ghi cùng PMID trong EndNote (11/10/2026; `nap_endnote_chu_de.py --gan-kho`).

    Chỉ khi thư viện ĐANG mở (không tự bật EndNote); chưa cấu hình/không phải Mac ⇒ một dòng ⚪. Không bao giờ làm hỏng
    lượt nhận: mọi lỗi chỉ thành một dòng ⚪ — lần nạp chủ đề sau vẫn gắn được."""
    if not pmids:
        return
    try:
        if nap is None:
            sp = importlib.util.spec_from_file_location("_nap_endnote_phien", Path(__file__).resolve().parent
                                                        / "nap_endnote_chu_de.py")
            nap = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(nap)
        nap.main(["--gan-kho", "--pmid", *pmids, "--kho-toan-van", str(kho), "--ap-dung",
                  "--chi-khi-dang-mo", "--im-khi-chua-cau-hinh"])
    except Exception as e:  # noqa: BLE001 — bước phụ, không được làm hỏng lượt nhận đã ghi kho
        print(f"⚪ EndNote: chưa gắn được — {type(e).__name__}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Phiên uỷ quyền Chrome: đọc và lưu toàn văn trong phiên bác sĩ đã nói")
    nhom = ap.add_mutually_exclusive_group(required=True)
    nhom.add_argument("--mo", metavar="LOI_BAC_SI", help="mở phiên bằng NGUYÊN VĂN lời bác sĩ trong chat")
    nhom.add_argument("--kiem", metavar="PMID")
    nhom.add_argument("--nhan", metavar="PMID")
    nhom.add_argument("--dung", action="store_true")
    nhom.add_argument("--trang-thai", action="store_true")
    ap.add_argument("--url", default="")
    ap.add_argument("--doi", default="")
    ap.add_argument("--tap-chi", default="", help="tên tạp chí (viết tắt NLM) — CHỈ dùng khi bài không có DOI")
    ap.add_argument("--tep", type=Path)
    a = ap.parse_args(argv)
    if a.mo is not None:
        if not KHO.is_dir():   # TT-05 (15/10/2026): không mở phiên lưu khi không có kho thật để lưu vào
            print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy kho {KHO} (EBM-Dashboards/ vắng ở cây này) — không mở phiên, không tự tạo kho")
            return 2
        ma, tb = mo(a.mo)
    elif a.kiem:
        if a.tap_chi:   # 14/12/2026: bài KHÔNG DOI — NXB theo tên tạp chí (NXB_THEO_TAP_CHI)
            ma, tb = kiem(a.kiem, a.url, a.doi, tap_chi=a.tap_chi)
        else:
            ma, tb = kiem(a.kiem, a.url, a.doi)
        if ma == 0:   # làn Chrome là CỬA CUỐI (bác sĩ 13/12): kết nối máy chưa hỏi/đã cho toàn văn ⇒ từ chối
            duoc, ly_kn = ket_noi_may(a.kiem)
            if not duoc:
                ma, tb = 3, ly_kn
    elif a.nhan:
        if not a.tep:
            print("✗ --nhan cần --tep")
            return 3
        if a.tap_chi:   # 15/12/2026: bài KHÔNG DOI — cùng tên tạp chí như lượt `--kiem --tap-chi`
            ma, tb = nhan(a.nhan, a.tep, a.url, a.doi, tap_chi=a.tap_chi)
        else:
            ma, tb = nhan(a.nhan, a.tep, a.url, a.doi)
        if ma == 0:
            print("✓ " + tb)
            # Dưới pytest không bao giờ chạm EndNote thật (EndNoteMac cũng tự chặn — hai lớp).
            if (KHO / f"PMID-{a.nhan}{HAU_TO}.pdf").is_file() and not os.environ.get("PYTEST_CURRENT_TEST"):
                gan_vao_endnote([a.nhan], KHO)
            return 0
    elif a.dung:
        ma, tb = dung()
    else:
        if doc_so()[0] == "hong":
            print(f"⚪ KHÔNG ĐO ĐƯỢC — sổ phiên {SO_PHIEN} CÓ mà không đọc được — bác sĩ xem tệp")
            return 2
        d = phien_mo()
        if not d:
            print("Không có phiên uỷ quyền đang mở hôm nay.")
            return 0
        so_bai = len({x["pmid"] for x in d["lich_su"]})
        hien_hanh = nxb_duoc_luu(_nap_dtv())
        print(f"Phiên {d['ma']} mở {d['mo_luc']} — {len(d['nxb'])} NXB lúc mở · {len(hien_hanh)} NXB hiện hành, {so_bai} bài, "
              f"{len(d['lich_su'])} tệp. Lời bác sĩ: "
              f"«{d['can_cu'][:160]}»")
        return 0
    print(("✓ " if ma == 0 else "✗ ") + tb)
    return ma


if __name__ == "__main__":
    sys.exit(main())
