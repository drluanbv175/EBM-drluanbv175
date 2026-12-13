#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đợt điều khoản NXB 13/12/2026 lượt 3 — bài còn kẹt trong hàng chờ làn Chrome sau lượt 2 (bác sĩ: «Giải quyết hết hàng chờ
Chrome»).

(1) Romanian Journal of Internal Medicine (PMID 39412516, DOI 10.2478/rjim-2024-0029): Europe PMC ghi giấy phép «cc by-nc-nd» nhưng
bài không có trên PMC; máy tải thẳng bị 403. Đọc trên Chrome của bác sĩ 13/12/2026: trang tạp chí reference-global.com/journal/RJIM
ghi «Open Access» kèm liên kết CC BY-NC-ND 3.0, trang bài in câu giấy phép và NXB N.G. Lupu Internal Medicine Foundation.

(2) De Gruyter (PMID 39422050, DOI 10.1515/dx-2024-0113): bác sĩ tự qua ô AWS WAF của degruyterbrill.com («Xong»); General Terms and
Conditions 7.6.12 cho TDM theo § 44b UrhG chỉ với mục đích phi thương mại, 7.6.10 chỉ lưu qua chức năng De Gruyter cung cấp, 7.6.9
không đưa bên thứ ba — cùng loại Cambridge ⇒ bảng `TDM_CHO_PHEP_LUU` theo lời bác sĩ «Giải quyết hết hàng chờ Chrome».

Khoá:
  • mục `GIAY_PHEP_MO_CAP_NXB` đủ trường, trích ≤ 15 từ, giấy phép là giấy phép mở;
  • reference-global.com là nền tảng DÙNG CHUNG ⇒ chỉ đường dẫn của RJIM khớp: trang bài, PDF, trang tạp chí khớp; bài tạp chí khác
    trên cùng miền, đường dẫn «rjimx», đường dẫn leo «..» ra ngoài, miền giả hậu tố, Europe PMC đều KHÔNG khớp;
  • tiền tố «*» của `duong_dan` khớp tiền tố thô trong đoạn cuối; tiền tố không «*» giữ nguyên luật theo đoạn (CDC /mmwr/);
  • không khai theo DOI: `nxb_cua`/`nxb_tdm_cho_phep` không nhận 10.2478;
  • De Gruyter CHỈ ở bảng TDM: đủ trường, trích nguyên văn ≤ 15 từ, đủ điều kiện 7.6.9/7.6.10/7.6.12, lời bác sĩ + ngày; nhận theo
    10.1515/ và degruyterbrill.com; ngoài bảng «cấm» và bảng mở; phiên nhận trang degruyterbrill.com và IN điều kiện riêng, từ chối
    bản ở Europe PMC/degruyter.com; 10.2478 (Sciendo) không thuộc De Gruyter;
  • phiên lưu bản sao: trang RJIM thuộc phạm vi (giấy phép mở, không cần uỷ quyền); trang tạp chí khác trên cùng miền thì không;
  • doctrine §2septies nêu tên + miền + đường dẫn.
Ngoại tuyến.
"""
from __future__ import annotations

import importlib.util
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


DTV = _nap("_dtv_luot3_20261213", "doc_toan_van_co_nguoi.py")
P = _nap("_puq_luot3_20261213", "phien_uy_quyen_chrome.py")
GOM = _nap("_gom_luot3_20261213", "gom_toan_van_dashboard.py")

RJIM = "N.G. Lupu Internal Medicine Foundation (Rom J Intern Med)"
BAI = "https://reference-global.com/article/10.2478/rjim-2024-0029"


def test_muc_rjim_du_truong() -> None:
    m = DTV.GIAY_PHEP_MO_CAP_NXB[RJIM]
    assert m["doc_luc"] == "2026-12-13" and m["nguon"].startswith("https://reference-global.com/")
    assert 0 < len(m["trich"].split()) <= 15, "trích nguyên văn tối đa 15 từ"
    assert m["giay_phep"] == ("cc-by-nc-nd",) and all(GOM.la_giay_phep_mo(x) for x in m["giay_phep"])
    assert m["mien"] == ("reference-global.com",) and m["duong_dan"], "nền tảng dùng chung ⇒ BẮT BUỘC giới hạn đường dẫn"
    assert RJIM not in DTV.DIEU_KHOAN_NXB and RJIM not in DTV.TDM_CHO_PHEP_LUU


@pytest.mark.parametrize("url", [
    BAI,
    "https://reference-global.com/download/article/10.2478/rjim-2024-0029.pdf",
    "https://reference-global.com/journal/RJIM",
    "https://www.reference-global.com/article/10.2478/RJIM-2025-0001"])
def test_duong_dan_rjim_khop(url) -> None:
    assert DTV.giay_phep_mo_cap_nxb(url)[0] == RJIM


@pytest.mark.parametrize("url", [
    "https://reference-global.com/article/10.2478/aoas-2024-0001",          # tạp chí khác cùng nền tảng
    "https://reference-global.com/article/10.2478/rjimx-2024-0001",         # chỉ trùng tiền tố chữ
    "https://reference-global.com/journal/RJIMX",
    "https://reference-global.com/article/10.2478/rjim-2024/../../x",       # leo «..» ra ngoài
    "https://reference-global.com/",
    "https://reference-global.com.vi-du.org/article/10.2478/rjim-2024-0029",  # miền giả hậu tố
    "https://europepmc.org/article/MED/39412516",
    "https://sciendo.com/article/10.2478/rjim-2024-0029"])                  # miền chưa đọc
def test_ngoai_duong_dan_rjim_khong_khop(url) -> None:
    assert DTV.giay_phep_mo_cap_nxb(url) == (None, None)


def test_tien_to_sao_va_tien_to_theo_doan() -> None:
    f = DTV._dung_duong_dan
    assert f("https://x.org/a/b-1", ("/a/b-*",)) and f("https://x.org/a/B-1/c", ("/a/b-*",))
    assert not f("https://x.org/a/c", ("/a/b-*",)) and not f("https://x.org/a/b-1/../../c", ("/a/b-*",))
    # Tiền tố KHÔNG «*» vẫn theo đoạn: «/mmwr/» không khớp «/mmwrx».
    assert f("https://www.cdc.gov/mmwr/volumes/73/wr/mm7301a1.htm", ("/mmwr/",))
    assert not f("https://www.cdc.gov/mmwrx/a", ("/mmwr/",)) and not f("https://www.cdc.gov/mmwr-x", ("/mmwr",))


def test_khong_khai_theo_doi_10_2478() -> None:
    for doi in ("10.2478/rjim-2024-0029", "10.2478/aoas-2024-0001"):
        assert DTV.nxb_cua(doi=doi) == (None, None) and DTV.nxb_tdm_cho_phep(doi=doi) == (None, None)


DG = "De Gruyter Brill (Walter de Gruyter GmbH)"
DG_BAI = "https://www.degruyterbrill.com/document/doi/10.1515/dx-2024-0113/html"


def test_muc_de_gruyter_du_truong() -> None:
    d = DTV.TDM_CHO_PHEP_LUU[DG]
    assert d["doi"] == ("10.1515/",) and d["mien"] == ("degruyterbrill.com",)
    assert d["nguon"] == "https://www.degruyterbrill.com/publishing/terms-conditions" and d["doc_luc"] == "2026-12-13"
    assert 0 < len(d["trich"].split()) <= 15 and "…" not in d["trich"] and "non-commercial" in d["trich"]
    dk = " ".join(d["dieu_kien"]).lower()
    for cum in ("phi thương mại", "hợp pháp", "chức năng của de gruyter", "bên thứ ba", "hàng loạt", "7.6.9", "7.6.10", "7.6.12"):
        assert cum in dk, f"thiếu điều kiện «{cum}» của điều khoản"
    assert "«Giải quyết hết hàng chờ Chrome»" in d["quyet_dinh"] and "13/12/2026" in d["quyet_dinh"]
    assert "ket_luan" not in d, "bảng TDM không mang «ket_luan» — De Gruyter KHÔNG phải «cấm»"
    for bang in (DTV.DIEU_KHOAN_NXB, DTV.GIAY_PHEP_MO_CAP_NXB):
        assert not any("Gruyter" in ten for ten in bang)


@pytest.mark.parametrize("doi, url", [("10.1515/dx-2024-0113", ""), ("10.1515/CCLM-2025-0001", ""), ("", DG_BAI),
                                      ("", "https://degruyterbrill.com/document/doi/10.1515/dx-2024-0113/pdf")])
def test_nhan_dien_de_gruyter(doi, url) -> None:
    assert DTV.nxb_tdm_cho_phep(doi=doi, url=url)[0] == DG
    assert DTV.nxb_cua(doi=doi, url=url) == (None, None), "bảng «cấm» (cổng --nap) không đổi"


@pytest.mark.parametrize("doi, url", [("10.2478/rjim-2024-0029", ""), ("10.15150/x", ""),
                                      ("", "https://www.degruyterbrill.com.vi-du.org/x"), ("", "https://notdegruyterbrill.com/x"),
                                      ("", "https://www.degruyter.com/document/doi/10.1515/dx-2024-0113/html")])
def test_khong_nhan_nham_de_gruyter(doi, url) -> None:
    assert DTV.nxb_tdm_cho_phep(doi=doi, url=url)[0] != DG


T0 = datetime(2026, 12, 13, 14, 0, 0, tzinfo=timezone(timedelta(hours=7)))


def test_phien_lan_chrome(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(DTV, "DASH", tmp_path)
    so = tmp_path / "state" / "phien.json"
    assert P.mo("uỷ quyền phiên: đọc và lưu toàn văn các bài trong hàng chờ hôm nay", bay_gio=T0, tep=so, dtv=DTV)[0] == 0
    ma, tb = P.kiem("39412516", BAI, "10.2478/rjim-2024-0029", bay_gio=T0, tep=so, dtv=DTV)
    assert ma == 0 and RJIM in tb and "giấy phép mở" in tb
    ma, _ = P.kiem("39000001", "https://reference-global.com/article/10.2478/aoas-2024-0001", "10.2478/aoas-2024-0001",
                   bay_gio=T0, tep=so, dtv=DTV)
    assert ma != 0, "tạp chí khác trên cùng nền tảng KHÔNG thuộc phạm vi phiên"


def test_phien_de_gruyter(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(DTV, "DASH", tmp_path)
    so = tmp_path / "state" / "phien.json"
    assert P.mo("uỷ quyền phiên: đọc và lưu toàn văn các bài trong hàng chờ hôm nay", bay_gio=T0, tep=so, dtv=DTV)[0] == 0
    assert DG in P.nxb_duoc_luu(DTV, T0.date())
    ma, tb = P.kiem("39422050", DG_BAI, "10.1515/dx-2024-0113", bay_gio=T0, tep=so, dtv=DTV)
    assert ma == 0 and DG in tb and "TDM phi thương mại" in tb
    assert "chức năng của De Gruyter" in tb and "7.6.9" in tb, "phiên phải IN điều kiện riêng của điều khoản De Gruyter"
    for url in ("https://europepmc.org/articles/PMC12105846",
                "https://www.degruyter.com/document/doi/10.1515/dx-2024-0113/html"):
        ma, tb = P.kiem("39422050", url, "10.1515/dx-2024-0113", bay_gio=T0, tep=so, dtv=DTV)
        assert ma == 3, (url, tb)


def test_doctrine_khop_bang() -> None:
    van_ban = DOCTRINE.read_text(encoding="utf-8")
    assert DTV.lech_doctrine(van_ban) == []
    i = van_ban.find("## 2septies. ")
    muc = van_ban[i:van_ban.find("\n## ", i + 5)]
    assert RJIM in muc and "reference-global.com" in muc and "`/article/10.2478/rjim-*`" in muc
    assert "De Gruyter Brill" in muc and "«Giải quyết hết hàng chờ Chrome»" in muc and "degruyterbrill.com" in muc
    assert any("De Gruyter" in x for x in DTV.lech_doctrine(van_ban.replace("`10.1515/`", "10.1515/")))
