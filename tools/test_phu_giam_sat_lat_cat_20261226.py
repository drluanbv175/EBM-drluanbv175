#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phép đo phủ giám sát: chủ đề gốc có MỌI lát cắt đã khai riêng thì là đã khai (26/12/2026).

Ca thật: chín bảng `HinhAnh_*` đã khai chín mục giám sát mà chốt vẫn báo «HinhAnh (9 lát cắt) CHƯA KHAI BÁO»."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]


@pytest.fixture()
def chay(tmp_path, monkeypatch, capsys):
    sp = importlib.util.spec_from_file_location("kpgs_test", GOC / "tools" / "kiem_phu_giam_sat.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)

    def _chay(muc: dict, khong_can: dict | None = None, them: tuple = ()):
        bd, wl = tmp_path / "ban-do.json", tmp_path / "wl.json"
        bd.write_text(json.dumps({"muc": muc, "khong_can": khong_can or {}}), encoding="utf-8")
        wl.write_text(json.dumps({"topics": [{"topic": "Hình ảnh hô hấp"}, {"topic": "Hình ảnh tim"}, {"topic": "Hen"}]}), encoding="utf-8")
        theo_goc = {"HinhAnh": [("20261225", "HinhAnh_HoHap", Path("a")), ("20261225", "HinhAnh_TimMach", Path("b"))],
                    "Hen": [("20261225", "Hen_NgoaiTru", Path("c"))], **dict(them)}

        class DK:
            @staticmethod
            def quet_kho():
                return None, None, theo_goc

        monkeypatch.setattr(m, "BANDO", bd)
        monkeypatch.setattr(m, "WL", wl)
        monkeypatch.setattr(m, "_nap_dang_ky", lambda: DK)
        monkeypatch.setattr(sys, "argv", ["kiem_phu_giam_sat.py"])
        ma = m.main()
        return ma, capsys.readouterr().out

    return _chay


DU = {"HinhAnh_HoHap": "Hình ảnh hô hấp", "HinhAnh_TimMach": "Hình ảnh tim", "Hen": "Hen"}


def test_moi_lat_cat_da_khai_thi_goc_da_phu(chay):
    ma, ra = chay(DU)
    assert ma == 0
    assert "2 chủ đề gốc · 2 có canh · 0 cố ý không canh · 0 CHƯA KHAI BÁO" in ra


def test_thieu_mot_lat_cat_van_bao_kem_ten(chay):
    ma, ra = chay({k: v for k, v in DU.items() if k != "HinhAnh_TimMach"})
    assert ma == 1
    assert "HinhAnh  (2 lát cắt, còn thiếu 1: HinhAnh_TimMach)" in ra
    assert "1 có canh" in ra and "1 CHƯA KHAI BÁO" in ra


def test_khong_khai_gi_thi_bao_nhu_cu(chay):
    ma, ra = chay({"Hen": "Hen"})
    assert ma == 1 and "HinhAnh  (2 lát cắt)" in ra


def test_lat_cat_tro_sai_van_do(chay):
    ma, ra = chay({**DU, "HinhAnh_TimMach": "mục đã tắt"})
    assert ma == 1 and "TRỎ SAI" in ra and "HinhAnh_TimMach" in ra


def test_moi_lat_cat_co_y_khong_canh_thi_khong_dem_la_co_canh(chay):
    ma, ra = chay({"Hen": "Hen"}, {"HinhAnh_HoHap": "x", "HinhAnh_TimMach": "x"})
    assert ma == 0 and "1 có canh" in ra


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
