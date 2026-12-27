# -*- coding: utf-8 -*-
"""Đối chiếu danh mục bệnh hình ảnh với danh sách chủ đề ACR (27/12/2026, BH214). Ngoại tuyến, không PII. Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
_sp = importlib.util.spec_from_file_location("_t_acr", REPO / "tools" / "do_phu_hinh_anh_theo_benh.py")
D = importlib.util.module_from_spec(_sp)
sys.modules["_t_acr"] = D
_sp.loader.exec_module(D)
DM = {"N": [{"ten": "Viêm phổi", "muc": ["HinhAnh_X#ITEM-01"]}]}


def _doc(*x):
    return D.doc_doi_chieu(json.dumps({"chu_de": list(x)}), DM)


def test_bang_that_xep_het_chu_de_va_khong_giau_cho_chua_co():
    dc = D.doc_doi_chieu(D.DOI_CHIEU.read_text(encoding="utf-8"), D.doc_danh_muc(D.DANH_MUC.read_text(encoding="utf-8")))
    assert sum(map(len, dc.values())) == 251 and len(dc["benh"]) >= 150
    assert dc["chua"], "danh sách ACR có chủ đề hệ chưa làm; ô này rỗng thì phải kiểm lại, đừng coi là đủ"


def test_ba_o_hop_le():
    dc = _doc({"nhom": "A", "chuyen_de": "x", "benh": ["Viêm phổi"]}, {"nhom": "A", "chuyen_de": "y", "ngoai": "trẻ em"}, {"nhom": "B", "chuyen_de": "x", "chua": "chưa có mục riêng"})
    assert [len(v) for v in dc.values()] == [1, 1, 1]


@pytest.mark.parametrize("x", [
    {"nhom": "A", "chuyen_de": "x"},
    {"nhom": "A", "chuyen_de": "x", "benh": ["Viêm phổi"], "ngoai": "trẻ em"},
    {"nhom": "A", "chuyen_de": "x", "benh": ["Bệnh không có"]},
    {"nhom": "A", "chuyen_de": "x", "chua": "ít"},
    {"nhom": "A", "chuyen_de": "", "ngoai": "trẻ em"},
])
def test_khai_hong_thi_keu(x):
    with pytest.raises(ValueError):
        _doc(x)


def test_trung_chu_de_va_bang_rong_thi_keu():
    y = {"nhom": "A", "chuyen_de": "y", "ngoai": "trẻ em"}
    with pytest.raises(ValueError):
        _doc(y, y)
    with pytest.raises(ValueError):
        _doc()
