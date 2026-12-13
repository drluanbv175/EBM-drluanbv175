#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đợt điều khoản NXB 13/12/2026 — bác sĩ «Giải quyết hết hàng chờ Chrome»: bài trong hàng chờ làn Chrome còn cột phạm vi
«✗ chưa kiểm điều khoản» vì NXB chưa có trong bảng nào.

Khoá:
  • 2 NXB «cấm» mới (Clinica Terapeutica `10.7417/` — đọc miễn phí nhưng không giấy phép; Il Pensiero Scientifico `10.1714/`)
    đủ trường theo khuôn, trích ≤ 15 từ, nhận đúng khoá theo DOI và theo miền;
  • 3 NXB khai giấy phép mở (CDC MMWR, Verduci, WHO) khớp theo MIỀN; CDC thêm tiền tố đường dẫn `/mmwr/` — «/mmwr/../x»,
    «/mmwrx» và trang cdc.gov khác KHÔNG khớp; bản WHO ở NCBI Bookshelf KHÔNG khớp;
  • tầng 2 Unpaywall nhận bản MMWR không ghi giấy phép, từ chối trang cdc.gov ngoài /mmwr/;
  • phiên lưu bản sao làn Chrome nhận trang trên miền NXB giấy phép mở (kể cả bài KHÔNG DOI — Verduci), từ chối kho khác;
  • doctrine §2septies nêu tên + tiền tố, bắt được khi mất tiền tố.
Ngoại tuyến.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
DOCTRINE = TOOLS.parent / ".claude" / "agents" / "_CONNECTOR-CHUNG-CU.md"


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


DTV = _nap("_dtv_hang_cho_20261213", "doc_toan_van_co_nguoi.py")
P = _nap("_puq_hang_cho_20261213", "phien_uy_quyen_chrome.py")
GOM = _nap("_gom_hang_cho_20261213", "gom_toan_van_dashboard.py")

CLIN_TER = "Clinica Terapeutica (Società Editrice Universo)"
PENSIERO = "Il Pensiero Scientifico Editore"
CDC = "CDC (MMWR Series)"
VERDUCI = "Verduci Editore (Eur Rev Med Pharmacol Sci)"
WHO = "World Health Organization (WHO)"

URL_MMWR = "http://www.cdc.gov/mmwr/volumes/73/wr/mm7332e1.htm?s_cid=mm7332e1_w"   # PMID 39146277 trong hàng chờ
URL_VERDUCI = "http://www.europeanreview.org/article/38013"                          # PMID 42961162 — không DOI


@pytest.mark.parametrize("khoa", [CLIN_TER, PENSIERO])
def test_muc_cam_moi_du_truong_va_trich_ngan(khoa) -> None:
    d = DTV.DIEU_KHOAN_NXB[khoa]
    assert d["ket_luan"] == "cam" and d["nguon"].startswith("https://") and d["doc_luc"] == "2026-12-13"
    assert d.get("duong_hop_le") and d.get("loai_nguon") and d["mien"] and d["doi"]
    assert 0 < len(d["trich"].split()) <= 15, "trích nguyên văn tối đa 15 từ"


@pytest.mark.parametrize("doi, url, khoa", [
    ("10.7417/CT.2024.5126", "", CLIN_TER),
    ("", "https://clinicaterapeutica.it/ojs/index.php/1/article/view/731", CLIN_TER),
    ("10.1714/4542.45460", "", PENSIERO),
    ("", "https://www.giornaledicardiologia.it/articoli.php?archivio=yes&vol_id=4793&id=48184", PENSIERO)])
def test_cam_moi_nhan_dung_khoa_theo_doi_va_mien(doi, url, khoa) -> None:
    assert DTV.nxb_cua(doi=doi, url=url)[0] == khoa


@pytest.mark.parametrize("url, khoa", [
    (URL_MMWR, CDC), ("https://www.cdc.gov/mmwr", CDC), ("https://www.cdc.gov/MMWR/preview/x.htm", CDC),
    (URL_VERDUCI, VERDUCI), ("https://iris.who.int/bitstream/handle/10665/1/x.pdf", WHO),
    ("https://www.who.int/publications/i/item/9789240000000", WHO)])
def test_giay_phep_mo_moi_khop_theo_mien(url, khoa) -> None:
    assert DTV.giay_phep_mo_cap_nxb(url)[0] == khoa


@pytest.mark.parametrize("url", [
    "https://www.cdc.gov/vaccines/hcp/x.html",            # cdc.gov ngoài MMWR — câu khai không phủ
    "https://www.cdc.gov/mmwr/../vaccines/x.html",        # đi vòng bằng «..»
    "https://www.cdc.gov/mmwr%2F..%2Fvaccines/x.html",    # «..» mã hoá %
    "https://www.cdc.gov/mmwrx/a.html",                   # tiền tố giống chữ nhưng không phải thư mục
    "https://www.ncbi.nlm.nih.gov/books/NBK623916",       # bản WHO ở NCBI Bookshelf
    "https://europepmc.org/books/NBK599212",              # bản WHO ở Europe PMC
    "https://cdc.gov.vi-du.org/mmwr/x"])                  # miền giả
def test_giay_phep_mo_khong_khop_ngoai_mien_hoac_duong_dan(url) -> None:
    assert DTV.giay_phep_mo_cap_nxb(url) == (None, None), url


def test_muc_giay_phep_mo_hop_le() -> None:
    for ten in (CDC, VERDUCI, WHO):
        m = DTV.GIAY_PHEP_MO_CAP_NXB[ten]
        assert m["doc_luc"] == "2026-12-13" and 0 < len(m["trich"].split()) <= 15
        assert all(GOM.la_giay_phep_mo(x) for x in m["giay_phep"]) and ten not in DTV.DIEU_KHOAN_NXB
    assert DTV.GIAY_PHEP_MO_CAP_NXB[CDC]["duong_dan"] == ("/mmwr/",)


def test_tang_unpaywall_nhan_mmwr_tu_choi_trang_cdc_khac() -> None:
    duoc, ly = GOM.quyet_dinh_unpaywall("10.15585/mmwr.mm7332e1", URL_MMWR, None, dtv=DTV)
    assert duoc and CDC in ly
    duoc, ly = GOM.quyet_dinh_unpaywall("10.15585/mmwr.mm7332e1", "https://www.cdc.gov/other/x.pdf", None, dtv=DTV)
    assert not duoc and ly.startswith("chua_kiem")


@pytest.mark.parametrize("url, doi, loai", [
    (URL_VERDUCI, "", P.PV_DUOC),                                         # không DOI vẫn xác định được qua URL
    (URL_MMWR, "10.15585/mmwr.mm7332e1", P.PV_DUOC),
    ("https://www.cdc.gov/vaccines/x.html", "", P.PV_CHUA_KIEM),
    ("https://www.ncbi.nlm.nih.gov/books/NBK623916", "", P.PV_CHUA_KIEM),
    ("https://www.giornaledicardiologia.it/articoli.php?id=48184", "", P.PV_NGOAI_PHAM_VI)])   # «cấm» chưa uỷ quyền
def test_pham_vi_phien_lan_chrome(url, doi, loai, tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(DTV, "DASH", tmp_path)                            # không có tệp uỷ quyền ⇒ chỉ bảng TDM + giấy phép mở
    assert P.pham_vi_trang(url, doi, dtv=DTV, cau_hinh={})[0] == loai


T0 = datetime(2026, 12, 13, 13, 0, 0, tzinfo=timezone(timedelta(hours=7)))


def test_kiem_cua_phien_nhan_trang_giay_phep_mo_va_cam_can_uy_quyen(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(DTV, "DASH", tmp_path)
    so = tmp_path / "state" / "phien.json"
    assert P.mo("uỷ quyền phiên: đọc và lưu toàn văn các bài trong hàng chờ hôm nay", bay_gio=T0, tep=so, dtv=DTV)[0] == 0
    ma, tb = P.kiem("42961162", URL_VERDUCI, "", bay_gio=T0, tep=so, dtv=DTV)
    assert ma == 0 and "giấy phép mở" in tb and VERDUCI in tb
    url_pensiero = "https://www.giornaledicardiologia.it/articoli.php?id=48184"
    assert P.kiem("42937164", url_pensiero, "", bay_gio=T0, tep=so, dtv=DTV)[0] == 3
    (tmp_path / DTV.TEN_TEP_UY_QUYEN).write_text(json.dumps({"muc": [{"nxb": PENSIERO, "ngay": "2026-12-13", "can_cu": (
        "«uỷ quyền riêng cho Wiley như đã làm với J Rheumatol và cho tất cả các vấn đề tương tự khác không hỏi lại tôi nữa» "
        "(bác sĩ, 04/10/2026)")}]}, ensure_ascii=False), encoding="utf-8")
    assert P.kiem("42937164", url_pensiero, "", bay_gio=T0, tep=so, dtv=DTV)[0] == 0


def test_doctrine_khop_bang_va_bat_duoc_khi_mat_tien_to() -> None:
    van_ban = DOCTRINE.read_text(encoding="utf-8")
    assert DTV.lech_doctrine(van_ban) == []
    assert any("Clinica Terapeutica" in x for x in DTV.lech_doctrine(van_ban.replace("`10.7417/`", "10.7417/")))
    assert any(PENSIERO in x for x in DTV.lech_doctrine(van_ban.replace("`10.1714/`", "10.1714/")))
    i = van_ban.find("## 2septies. ")
    muc = van_ban[i:van_ban.find("\n## ", i + 5)]
    assert all(ten in muc for ten in (CDC, VERDUCI, WHO)) and "`/mmwr/`" in muc
