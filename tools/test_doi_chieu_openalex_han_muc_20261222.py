# -*- coding: utf-8 -*-
"""Làn đối chiếu OpenAlex khi hết hạn mức (22/12/2026).

Lượt W52 nhận 429 ở cả 145 chủ đề mà thoát mã 0 ⇒ gói duyệt đọc thành «chạy sạch, không có bài mới».
"""
from __future__ import annotations

import importlib.util
import io
import json
import sys
import urllib.error
from datetime import date
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


@pytest.fixture()
def m(tmp_path, monkeypatch):
    sp = importlib.util.spec_from_file_location("doa_han_muc_20261222", TOOLS / "doi_chieu_openalex.py")
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    dash = tmp_path / "EBM-Dashboards"
    dash.mkdir()
    (dash / "watchlist.json").write_text(json.dumps({"topics": [
        {"topic": "Hen", "query": "asthma"}, {"topic": "Gút", "query": "gout"},
        {"topic": "Suy tim", "query": "heart failure"}]}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(mod, "GOC", tmp_path)
    monkeypatch.setattr(mod, "DASH", dash)
    monkeypatch.setattr(mod, "SO_LUOT", tmp_path / "state" / "doi-chieu-openalex.json")
    monkeypatch.setattr(mod, "_nap_rut_bai", lambda: None)
    monkeypatch.setattr(mod.time, "sleep", lambda _s: None)
    monkeypatch.delenv("OPENALEX_API_KEY", raising=False)
    monkeypatch.setattr(mod.Path, "home", staticmethod(lambda: tmp_path))
    return mod


class _Mang:
    """Mạng giả: trả `ket_qua` tới khi hết `suat`, sau đó 429 như OpenAlex thật."""

    def __init__(self, suat, ket_qua=None, loi=None):
        self.suat, self.ket_qua, self.loi, self.goi = suat, ket_qua or [], loi, []

    def __call__(self, req, timeout=0):
        self.goi.append(req)
        if self.loi:
            raise self.loi
        if len(self.goi) > self.suat:
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {"X-RateLimit-Reset": "13541"}, None)
        return io.BytesIO(json.dumps({"results": self.ket_qua}).encode("utf-8"))


def _chay(m, monkeypatch, mang, *them):
    monkeypatch.setattr(m.urllib.request, "urlopen", mang)
    monkeypatch.setattr(sys, "argv", ["doi_chieu_openalex.py", *(them or ("--toan-bo",))])
    return m.main()


def _so(m):
    return json.loads(m.SO_LUOT.read_text(encoding="utf-8"))["da_doi_chieu"]


def test_het_han_muc_ngay_tu_dau_khong_bao_sach(m, monkeypatch, capsys):
    mang = _Mang(0)
    assert _chay(m, monkeypatch, mang) == 2
    ra = capsys.readouterr().out
    assert "⚪ CHƯA ĐO ĐỦ: đối chiếu được 0/3 chủ đề" in ra and "sau khoảng 4 giờ" in ra
    assert "✓ Đối chiếu đủ" not in ra
    assert len(mang.goi) == 1, "hết hạn mức thì dừng, không gọi tiếp từng chủ đề"
    assert not m.SO_LUOT.exists()


def test_het_giua_chung_thi_luot_sau_lam_phan_con_lai(m, monkeypatch, capsys):
    assert _chay(m, monkeypatch, _Mang(2)) == 2
    assert _so(m) == {"Hen": date.today().isoformat(), "Gút": date.today().isoformat()}
    assert "2/3" in capsys.readouterr().out
    mang = _Mang(1)
    assert _chay(m, monkeypatch, mang) == 2
    assert "heart%20failure" in mang.goi[0].full_url, "chủ đề chưa tới lượt phải đi trước"
    assert set(_so(m)) == {"Hen", "Gút", "Suy tim"}


def test_du_moi_chu_de_moi_la_ma_0(m, monkeypatch, capsys):
    assert _chay(m, monkeypatch, _Mang(3)) == 0
    assert "✓ Đối chiếu đủ 3/3 chủ đề." in capsys.readouterr().out


def test_co_ung_vien_van_ma_1_va_noi_ro_chua_du(m, monkeypatch, capsys):
    bai = {"doi": "https://doi.org/10.1/abc", "ids": {}, "display_name": "Bài mới", "publication_date": "2026-12-20"}
    assert _chay(m, monkeypatch, _Mang(1, [bai])) == 1
    ra = capsys.readouterr().out
    assert "1/3" in ra and "CHƯA ĐO ĐỦ" in ra


def test_loi_khac_429_khong_bi_goi_la_het_han_muc(m, monkeypatch, capsys):
    mang = _Mang(9, loi=urllib.error.HTTPError("u", 500, "hỏng", {}, None))
    assert _chay(m, monkeypatch, mang) == 2
    ra = capsys.readouterr().out
    assert len(mang.goi) == 3 and "hết hạn mức" not in ra and "0/3" in ra


def test_khoa_api_gui_qua_tieu_de_khong_lo_ra_url_hay_man_hinh(m, monkeypatch, capsys, tmp_path):
    kho = tmp_path / ".ebm-secrets"
    kho.mkdir()
    (kho / "medical-ebm-automation.env").write_text("NCBI_EMAIL=a@b.c\nOPENALEX_API_KEY='khoa-gia-de-thu'\n",
                                                    encoding="utf-8")
    mang = _Mang(3)
    assert _chay(m, monkeypatch, mang) == 0
    assert mang.goi[0].get_header("Authorization") == "Bearer khoa-gia-de-thu"
    assert "khoa-gia-de-thu" not in mang.goi[0].full_url + capsys.readouterr().out


def test_khong_khoa_thi_khong_gui_tieu_de_xac_thuc(m, monkeypatch):
    mang = _Mang(3)
    _chay(m, monkeypatch, mang)
    assert mang.goi[0].get_header("Authorization") is None


def test_so_luot_hong_khong_lam_hong_luot(m, monkeypatch):
    m.SO_LUOT.parent.mkdir()
    m.SO_LUOT.write_text("{hỏng", encoding="utf-8")
    assert _chay(m, monkeypatch, _Mang(3)) == 0
    assert len(_so(m)) == 3
