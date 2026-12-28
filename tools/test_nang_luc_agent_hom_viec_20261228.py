# -*- coding: utf-8 -*-
"""Agent vừa sửa mà chưa thi lại thì hòm việc phải nói (28/12/2026): điểm của bản cũ không nói thay bản đang dùng."""
from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]


@pytest.fixture
def t(tmp_path):
    sp = importlib.util.spec_from_file_location("_test_tdxv_nlag", GOC / "tools" / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    m.chet = []
    m._ghi_chet = lambda lenh, ly_do: m.chet.append(ly_do)
    (tmp_path / "tools").mkdir()
    m.goc = tmp_path
    return m


def _doc(ket, truoc="", sau=""):
    return lambda lenh, giay, cwd: truoc + json.dumps({k: {"ket": v} for k, v in ket.items()}) + sau


def test_moi_vai_dat_thi_im(t):
    assert t.giac_quan_nang_luc_agent(t.goc, _doc({"giam-khao-cong": "dat"})) == [] and t.chet == []


def test_chua_thi_va_thi_truot_la_hai_viec_khac_nhau(t):
    ket = {"giam-khao-cong": "dat", "dieu-phoi-g3": "chua_dat", "dieu-phoi-g4": "chua_thi", "dieu-phoi-g5": "chua_thi"}
    truot, chua = t.giac_quan_nang_luc_agent(t.goc, _doc(ket, "cảnh báo thư viện\n", "\nxong"))
    assert truot[:2] == (1, "🤖") and "1 vai" in truot[2] and "dieu-phoi-g3" in truot[2] and "dieu-phoi-g4" not in truot[2]
    assert chua[:2] == (2, "🛎") and "2 trên 4 vai" in chua[2] and "dieu-phoi-g5" in chua[2] and "dieu-phoi-g3" not in chua[2]
    assert t.chet == []


@pytest.mark.parametrize("ra", ["", "{}", "không phải JSON", '{"giam-khao-cong": {"ket": "la"}}', '{"giam-khao-cong": 1}'])
def test_doc_khong_duoc_thi_bao_chet_khong_im(t, ra):
    assert t.giac_quan_nang_luc_agent(t.goc, lambda *a: ra) == [] and len(t.chet) == 1


def test_may_khong_co_kho_y_khoa_thi_im(t):
    assert t.giac_quan_nang_luc_agent(t.goc / "khong-co", lambda *a: 1 / 0) == [] and t.chet == []


def test_lenh_chi_doc_va_da_noi_vao_bang_viec(t):
    goi = []
    t.giac_quan_nang_luc_agent(t.goc, lambda lenh, giay, cwd: goi.append((lenh[1:], cwd)) or "")
    assert goi == [(["tools/thi_nang_luc_agent.py", "trang-thai", "--json"], t.goc)]
    cay = ast.parse((GOC / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8"))
    goi_o = [n for n in ast.walk(cay) if isinstance(n, ast.AugAssign) and isinstance(n.value, ast.Call)
             and getattr(n.value.func, "id", "") == "giac_quan_nang_luc_agent"]
    assert len(goi_o) == 1 and goi_o[0].target.id == "de_xuat"
