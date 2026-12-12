# -*- coding: utf-8 -*-
"""Chốt: test không phụ thuộc cờ vault F/G của máy đang chạy (12/12/2026).

Bác sĩ bật cờ F (`tltk_khong_dinh_danh`) và G (`vong_khoang_trong`) trong `~/.ebm-obsidian-vault.json` («Khai máy chủ vault
(TQ-09) và Bật cờ F/G giúp tôi», 12/12/2026) ⇒ 5 chốt của xuất Obsidian đỏ trên máy này (CI xanh vì không có tệp khai): test
đọc cấu hình máy thật. `tools/conftest.py::ghim_co_vault_tat` ghim cả hai cờ về «tat»; test cần bật tự đặt biến. Không mạng,
HOME giả. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


V = _nap("_vong_kt_ghim_tat_20261212", "vong_khoang_trong.py")
NC = _nap("_obs_nc_ghim_tat_20261212", "obsidian_nghien_cuu.py")


def _home_da_bat(tmp_path: Path) -> Path:
    nha = tmp_path / "nha"
    nha.mkdir()
    (nha / ".ebm-obsidian-vault.json").write_text(json.dumps(
        {"vault": str(tmp_path / "vault"), "vong_khoang_trong": True, "tltk_khong_dinh_danh": True}), encoding="utf-8")
    return nha


def test_may_da_bat_co_f_g_van_khong_lot_vao_test(tmp_path, monkeypatch):
    nha = _home_da_bat(tmp_path)
    monkeypatch.setenv("HOME", str(nha))
    monkeypatch.setenv("USERPROFILE", str(nha))
    assert V.bat() == (False, ""), "cờ G của lời khai máy lọt vào test"
    assert NC.bat_tltk_khong_dinh_danh() == (False, ""), "cờ F của lời khai máy lọt vào test"


def test_test_can_bat_co_van_tu_bat_duoc(tmp_path, monkeypatch):
    nha = _home_da_bat(tmp_path)
    monkeypatch.setenv("HOME", str(nha))
    monkeypatch.setenv("USERPROFILE", str(nha))        # Windows: Path.home() đọc USERPROFILE, không đọc HOME
    monkeypatch.delenv(V.BIEN_CO, raising=False)
    monkeypatch.setenv(NC.BIEN_CO_TLTK_KDD, "bat")
    assert V.bat() == (True, ""), "delenv + HOME giả có cờ ⇒ test vẫn bật được G"
    assert NC.bat_tltk_khong_dinh_danh() == (True, ""), "setenv bat ⇒ test vẫn bật được F"
