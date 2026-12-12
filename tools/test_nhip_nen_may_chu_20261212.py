#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy nhóm B (12/12/2026, bác sĩ: «Làm cả A đến F») — BẬT nhịp nền KN-07, CHỈ trên máy chủ ghi vault.

Nhịp nền (`canh_dia_onedrive.nhip_ket_noi`, 09/12/2026) nay được bật bằng `sync/nhip-nen-ket-noi.json` với lời duyệt nguyên văn
(TQ-09). Vault Obsidian nằm trong OneDrive ⇒ nhịp chỉ có hiệu lực trên MÁY CHỦ ghi vault (cơ chế nhóm A, `obsidian_may_chu.py`);
máy khác — kể cả khi vault dùng chung chưa khai máy chủ — nhường và nói lý do. Offline, hermetic: không chạm vault/state thật,
hai máy giả lập bằng `EBM_TEN_MAY`/`EBM_MA_MAY`."""
from __future__ import annotations

import datetime as dt
import importlib.util as _ilu
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent


def _nap(ten: str, tep: str):
    sp = _ilu.spec_from_file_location(ten, REPO / "tools" / tep)
    m = _ilu.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


cd = _nap("canh_dia_nhip_mc", "canh_dia_onedrive.py")
MC = _nap("_obsidian_may_chu_nhip", "obsidian_may_chu.py")

BAT = {"bat": True, "chu_ky_phut": 30, "loi": None}
LOI_DUYET = "Làm cả A đến F"


@pytest.fixture(autouse=True)
def _sach(monkeypatch):
    monkeypatch.delenv("EBM_KHONG_NHIP_KET_NOI", raising=False)
    monkeypatch.delenv(MC.BIEN_CO, raising=False)


# ---- quyết định một nhịp ----------------------------------------------------------------------------------------------
def test_khong_phai_may_chu_thi_nhuong_khong_chay():
    goi = []
    r = cd.nhip_ket_noi("XANH", {"nhip_ket_noi": {"luc": 1.0}}, 10_000.0, BAT, chay=lambda: goi.append(1),
                        may_chu=lambda: (False, "may_la: máy chủ là Máy A"))
    assert goi == [] and r["trang_thai"] == "nhuong_khong_phai_may_chu" and "Máy A" in r["ly_do"]
    assert r["luc"] == 1.0, "nhường không được đè mốc lần chạy trước"


def test_may_chu_thi_chay():
    goi = []
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, BAT, chay=lambda: goi.append(1) or {"obsidian": True}, may_chu=lambda: (True, "may_chu"))
    assert goi == [1] and r["trang_thai"] == "da_chay"


def test_xet_may_chu_loi_thi_nhuong_khong_nem():
    def hong():
        raise OSError("OneDrive đang khoá")
    goi = []
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, BAT, chay=lambda: goi.append(1), may_chu=hong)
    assert goi == [] and r["trang_thai"] == "nhuong_khong_phai_may_chu" and "OSError" in r["ly_do"]


def test_rao_cu_dung_truoc_phep_xet_may_chu():
    """Chưa bật / đĩa chưa xanh / chưa tới chu kỳ ⇒ không tốn công xét máy chủ."""
    def cam():
        raise AssertionError("không được xét máy chủ khi rào trước đã chặn")
    assert cd.nhip_ket_noi("XANH", {}, 1.0, {"bat": False, "chu_ky_phut": 30, "loi": None}, may_chu=cam)["trang_thai"] == "chua_bat"
    assert cd.nhip_ket_noi("VANG", {}, 1.0, BAT, may_chu=cam)["trang_thai"] == "nhuong_dia_chua_xanh"
    assert cd.nhip_ket_noi("XANH", {"nhip_ket_noi": {"luc": 9_000.0}}, 9_100.0, BAT, may_chu=cam) is None


def test_duoi_pytest_khong_tiem_thi_khong_xet_that(monkeypatch):
    def cam():
        raise AssertionError("không được xét máy chủ thật dưới pytest")
    monkeypatch.setattr(cd, "_xet_may_chu_that", cam)
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, BAT, chay=lambda: {"obsidian": True})
    assert r["trang_thai"] == "da_chay"


# ---- phép xét thật, dùng ĐÚNG cơ chế nhóm A -----------------------------------------------------------------------------
class _XoGia:
    """xuat_obsidian giả: chỉ hai hàm nhịp dùng, phán quyết bằng mô-đun máy chủ THẬT trên vault tạm."""
    def __init__(self, vault: Path, dung_chung: bool = True):
        self.vault, self.dung_chung = vault, dung_chung

    def vault_mac_dinh(self):
        return self.vault

    def xet_may_chu(self, vault):
        return MC.xet(vault, self.dung_chung)


@pytest.mark.parametrize("may, co_dau, dung_chung, co, mong", [
    ("Máy A", True, True, None, True),            # máy chủ
    ("Máy B", True, True, None, False),           # máy lạ ⇒ nhường
    ("Máy B", False, True, None, False),          # vault dùng chung CHƯA khai máy chủ ⇒ nhường (chỉ hiệu lực trên máy chủ)
    ("Máy B", False, False, None, True),          # vault cục bộ ⇒ không cần máy chủ
    ("Máy B", True, True, "tat", True),           # cờ tắt phép xét
])
def test_xet_may_chu_that_theo_co_che_nhom_a(tmp_path, monkeypatch, may, co_dau, dung_chung, co, mong):
    vault = tmp_path / "vault"
    vault.mkdir()
    if co_dau:
        rc, tb = MC.khai(vault, LOI_DUYET, True, dt.date(2026, 12, 12), ten="Máy A", ma="aaaaaaaaaaaaaaaa")
        assert rc == 0, tb
    ma = "aaaaaaaaaaaaaaaa" if may == "Máy A" else "bbbbbbbbbbbbbbbb"
    monkeypatch.setenv("EBM_TEN_MAY", may)
    monkeypatch.setenv("EBM_MA_MAY", ma)
    if co:
        monkeypatch.setenv(MC.BIEN_CO, co)
    monkeypatch.setattr(cd, "_nap_cong_cu", lambda ten, tep: _XoGia(vault, dung_chung))
    duoc, ly_do = cd._xet_may_chu_that()
    assert duoc is mong, ly_do


def test_xet_may_chu_that_chua_bat_obsidian_va_loi_nap(tmp_path, monkeypatch):
    monkeypatch.setattr(cd, "_nap_cong_cu", lambda ten, tep: _XoGia(tmp_path / "khong-co"))
    assert cd._xet_may_chu_that() == (True, "chưa bật Obsidian")

    def hong(ten, tep):
        raise ImportError("x")
    monkeypatch.setattr(cd, "_nap_cong_cu", hong)
    duoc, ly_do = cd._xet_may_chu_that()
    assert duoc is False and "ImportError" in ly_do


def test_xet_may_chu_that_nap_dung_xuat_obsidian_cua_repo(tmp_path, monkeypatch):
    """Không giả `_nap_cong_cu`: nạp `xuat_obsidian.py` thật của repo; vault vắng ⇒ «chưa bật Obsidian» (không chạm vault thật)."""
    monkeypatch.setenv("EBM_OBSIDIAN_VAULT", str(tmp_path / "khong-co-vault"))
    assert cd._xet_may_chu_that() == (True, "chưa bật Obsidian")


# ---- cấu hình đã bật đúng thẩm quyền -------------------------------------------------------------------------------------
def test_cau_hinh_bat_mang_loi_bac_si_nguyen_van_va_pham_vi():
    d = json.loads((REPO / "sync" / "nhip-nen-ket-noi.json").read_text(encoding="utf-8"))
    assert d["bat"] is True and d["chu_ky_phut"] == 30
    duyet = d["duyet"]
    assert duyet["loi"] == LOI_DUYET, "lời duyệt phải là nguyên văn của bác sĩ"
    assert duyet["vai"] == "BAC_SI" and duyet["loai_tham_quyen"] == "TQ-09"
    assert "máy chủ ghi vault" in duyet["pham_vi"] and duyet["hoan_tac"]
    ch = cd.doc_cau_hinh_nhip()
    assert ch == {"bat": True, "chu_ky_phut": 30, "loi": None}
