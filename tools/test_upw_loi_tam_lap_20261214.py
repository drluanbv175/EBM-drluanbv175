#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lỗi tạm LẶP ở vị trí OA của Unpaywall thành kết luận `loi_tam_lap` (14/12/2026).

Đo: 5 PMID (35347488 · 35604435 · 38148269 · 39179115 · 41930660) nằm mãi ở dòng ① «chưa hỏi kết nối máy» của `lan_chrome.py
hang-cho`. API Unpaywall trả lời (vị trí OA ở kho lưu trữ đại học) nhưng tải mọi vị trí đều URLError ở cả ba lượt gom 13/12–14/12
⇒ sổ «Unpaywall đã hỏi» không bao giờ ghi ⇒ cổng `ket_noi_may` không bao giờ cho vào làn Chrome.

Khoá:
  • lỗi tạm ở MỌI vị trí ⇒ một dòng sổ lỗi tạm mỗi lượt; MỘT ngày (dù nhiều lượt) chưa phải kết luận;
  • ≥ 2 ngày khác nhau trong 30 ngày ⇒ «loi_tam_lap» vào sổ «Unpaywall đã hỏi» ⇒ cổng làn Chrome nhận; dòng lỗi tạm của PMID xoá;
  • dòng quá 30 ngày không được đếm; PMID có kết luận chắc thì xoá dòng lỗi tạm;
  • API Unpaywall lỗi (429/5xx) KHÔNG đếm (chưa thật sự hỏi được); vị trí lỗi tạm lẫn 4xx vẫn là lỗi tạm;
  • sổ lỗi tạm hỏng ⇒ không tự thành kết luận.
Ngoại tuyến.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_upw_loi_tam_lap_20261214.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
import urllib.error
from datetime import date, timedelta
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


G = _nap("_gom_loi_tam_20261214", "gom_toan_van_dashboard.py")
P = _nap("_puq_loi_tam_20261214", "phien_uy_quyen_chrome.py")
HOM_NAY = date(2026, 12, 14)


class _PhanHoi:
    def __init__(self, du_lieu: bytes, url: str):
        self._d, self.url = du_lieu, url

    def read(self, *a):
        return self._d


def _mang(monkeypatch, tmp_path, hanh_vi: list, api_loi: BaseException | None = None):
    """API Unpaywall trả len(hanh_vi) vị trí OA (hoặc ném `api_loi`); tải vị trí i làm theo hanh_vi[i]."""
    monkeypatch.setattr(G, "KHO", tmp_path)
    monkeypatch.setattr(G, "_email_lich_su", lambda: "test@example.org")
    monkeypatch.setattr(G.time, "sleep", lambda s: None)
    monkeypatch.setattr(G, "doi_cua_pmid", lambda pm, email, tt: "10.9999/x")
    urls = [f"https://kho{i}.example/a.pdf" for i in range(len(hanh_vi))]
    monkeypatch.setattr(G, "vi_tri_oa_duoc_luu", lambda uj, doi, phan_giai_doi=None: (list(urls), ""))

    def urlopen(req, timeout=None, context=None):
        url = req if isinstance(req, str) else req.full_url
        assert "api.unpaywall.org" in url, url
        if api_loi is not None:
            raise api_loi
        return _PhanHoi(json.dumps({"title": "x", "is_oa": True}).encode(), url)
    monkeypatch.setattr("urllib.request.urlopen", urlopen)

    def tai(pm, url, gom, rq, doi="", tieu_de=""):
        h = hanh_vi[urls.index(url)]
        if isinstance(h, BaseException):
            raise h
        return False, f"  ⚠ {h}"
    monkeypatch.setattr(G, "_tai_vi_tri_upw", tai)


def _ngay(monkeypatch, d: date):
    """Đặt «hôm nay» cho hai sổ (ghi_so_loi_tam / ghi_so_upw_da_thu nhận hom_nay mặc định = date.today())."""
    class _D(date):
        @classmethod
        def today(cls):
            return d
    monkeypatch.setattr(G, "date", _D)


def _url_loi():
    return urllib.error.URLError("rớt mạng")


def _http(ma: int):
    return urllib.error.HTTPError("https://kho.example/a.pdf", ma, "x", {}, None)


def _so_upw(tmp_path) -> dict:
    return P.doc_so_ngay(tmp_path / G.SO_UPW_DA_THU)


def test_mot_ngay_nhieu_luot_chua_phai_ket_luan(monkeypatch, tmp_path):
    _mang(monkeypatch, tmp_path, [_url_loi(), _url_loi()])
    _ngay(monkeypatch, HOM_NAY)
    for _ in range(3):
        assert G.tang_unpaywall(["35347488"]) == (0, ["35347488"])
    assert "35347488" not in _so_upw(tmp_path), "sự cố mạng trong MỘT ngày không phải kết luận"
    dong = (tmp_path / G.SO_UPW_LOI_TAM).read_text(encoding="utf-8").split()
    assert dong.count("35347488") == 3 and set(dong[1::2]) == {"2026-12-14"}


def test_hai_ngay_khac_nhau_thanh_ket_luan_va_lan_chrome_nhan(monkeypatch, tmp_path):
    _mang(monkeypatch, tmp_path, [_url_loi()])
    (tmp_path / P.SO_PMC_DA_THU).write_text("35347488 2026-12-14\n", encoding="utf-8")
    _ngay(monkeypatch, HOM_NAY - timedelta(days=1))
    G.tang_unpaywall(["35347488"])
    assert P.ket_noi_may("35347488", kho=tmp_path, hom_nay=HOM_NAY)[0] is False
    _ngay(monkeypatch, HOM_NAY)
    G.tang_unpaywall(["35347488"])
    assert _so_upw(tmp_path)["35347488"] == ("2026-12-14", "loi_tam_lap")
    duoc, ly = P.ket_noi_may("35347488", kho=tmp_path, hom_nay=HOM_NAY)
    assert duoc is True and "loi_tam_lap" in ly
    assert "35347488" not in (tmp_path / G.SO_UPW_LOI_TAM).read_text(encoding="utf-8"), "đã thành kết luận ⇒ xoá dòng lỗi tạm"


def test_dong_qua_han_khong_dem(tmp_path):
    cu = (HOM_NAY - timedelta(days=40)).isoformat()
    (tmp_path / G.SO_UPW_LOI_TAM).write_text(f"1 {cu}\n2 2026-12-10\n", encoding="utf-8")
    assert G.ghi_so_loi_tam(tmp_path, ["1"], hom_nay=HOM_NAY) == {}, "dòng 40 ngày trước không đếm"
    assert G.ghi_so_loi_tam(tmp_path, ["2"], hom_nay=HOM_NAY) == {"2": "loi_tam_lap"}
    assert (tmp_path / G.SO_UPW_LOI_TAM).read_text(encoding="utf-8").split() == ["1", "2026-12-14"]


def test_ket_luan_chac_xoa_dong_loi_tam(tmp_path):
    (tmp_path / G.SO_UPW_LOI_TAM).write_text("3 2026-12-12\n4 2026-12-12\n", encoding="utf-8")
    assert G.ghi_so_loi_tam(tmp_path, [], da_ket_luan={"3": "http_4xx"}, hom_nay=HOM_NAY) == {}
    assert (tmp_path / G.SO_UPW_LOI_TAM).read_text(encoding="utf-8").split() == ["4", "2026-12-12"]
    assert G.ghi_so_loi_tam(tmp_path, ["4"], da_ket_luan={"4": "ok"}, hom_nay=HOM_NAY) == {}, "lượt này có kết luận ⇒ không đếm"


@pytest.mark.parametrize("api_loi", [_http(429), _http(503), _http(422)])
def test_loi_api_unpaywall_khong_dem(monkeypatch, tmp_path, api_loi):
    _mang(monkeypatch, tmp_path, [_url_loi()], api_loi=api_loi)
    for d in (HOM_NAY - timedelta(days=1), HOM_NAY):
        _ngay(monkeypatch, d)
        G.tang_unpaywall(["38148269"])
    assert "38148269" not in _so_upw(tmp_path), "API Unpaywall chưa trả lời ⇒ chưa thật sự hỏi"
    assert not (tmp_path / G.SO_UPW_LOI_TAM).exists() or "38148269" not in (tmp_path / G.SO_UPW_LOI_TAM).read_text(encoding="utf-8")


def test_vi_tri_4xx_lan_loi_tam_van_dem_loi_tam(monkeypatch, tmp_path):
    _mang(monkeypatch, tmp_path, [_http(403), _url_loi()])
    for d in (HOM_NAY - timedelta(days=2), HOM_NAY):
        _ngay(monkeypatch, d)
        G.tang_unpaywall(["39179115"])
    assert _so_upw(tmp_path)["39179115"][1] == "loi_tam_lap"


def test_mot_lan_loi_tam_roi_4xx_thi_ket_luan_4xx(monkeypatch, tmp_path):
    _mang(monkeypatch, tmp_path, [_url_loi()])
    _ngay(monkeypatch, HOM_NAY - timedelta(days=1))
    G.tang_unpaywall(["41930660"])
    _mang(monkeypatch, tmp_path, [_http(404)])
    _ngay(monkeypatch, HOM_NAY)
    G.tang_unpaywall(["41930660"])
    assert _so_upw(tmp_path)["41930660"][1] == "http_4xx"
    assert "41930660" not in (tmp_path / G.SO_UPW_LOI_TAM).read_text(encoding="utf-8")


def test_so_loi_tam_hong_khong_tu_thanh_ket_luan(monkeypatch, tmp_path, capsys):
    _mang(monkeypatch, tmp_path, [_url_loi()])
    _ngay(monkeypatch, HOM_NAY)

    def hong(*a, **k):
        raise OSError("đĩa đầy")
    monkeypatch.setattr(G, "ghi_so_loi_tam", hong)
    G.tang_unpaywall(["35604435"])
    assert "35604435" not in _so_upw(tmp_path)
    assert G.SO_UPW_LOI_TAM in capsys.readouterr().out


def test_hang_so():
    assert G.LOI_TAM_SO_NGAY >= 2, "một ngày không đủ — sự cố mạng/VPN trong ngày"
    assert G.SO_UPW_LOI_TAM != G.SO_UPW_DA_THU


def test_chi_ket_luan_pmid_loi_trong_luot_nay(tmp_path):
    """PMID không được hỏi ở lượt này thì không tự thành kết luận dù sổ có dòng cũ ở hai ngày (vd lượt trước ghi sổ đã hỏi hỏng)."""
    (tmp_path / G.SO_UPW_LOI_TAM).write_text("9 2026-12-10\n9 2026-12-12\n", encoding="utf-8")
    assert G.ghi_so_loi_tam(tmp_path, ["8"], hom_nay=HOM_NAY) == {}
    assert G.ghi_so_loi_tam(tmp_path, ["9"], hom_nay=HOM_NAY) == {"9": "loi_tam_lap"}
