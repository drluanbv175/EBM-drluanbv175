#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — `tools/doc_sau_toan_van.py`: tách câu khi số chú thích dính ngay sau dấu chấm.

pypdf 7.x rút «treatment.20 Prognosis» (bản 6.x: «treatment. 20 Prognosis»). Mẫu cũ đòi dấu cách ngay sau dấu chấm nên nhiều câu
dính thành một khối dài quá 420 ký tự, và bản đọc sâu bỏ qua cả khối: mất hiệu số, mức khuyến cáo, hạn chế."""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

_sp = importlib.util.spec_from_file_location("_t_ds_tach_cau", Path(__file__).resolve().parent / "doc_sau_toan_van.py")
DS = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(DS)


def _cau(vb: str) -> list[str]:
    return [c for _m, _so, c, _td in DS._cau_pdf([("ket_qua", 1, vb, "")], ("ket_qua",))]


@pytest.mark.parametrize("vb,cau_hai", [
    ("Pain fell compared with minimal treatment.20 Prognosis of chronic pain is variable.", "20 Prognosis"),
    ("No difference was seen between controls.12,13 Overall survival was similar.", "12,13 Overall"),
    ("The effect was modest.13, 14 Nevertheless, risk fell.", "13, 14 Nevertheless"),
    ("Several cohorts agree.24–30 The pooled estimate was 1.2.", "24–30 The"),
    ("Events were rare (Table 2).8 Patients were followed for a year.", "8 Patients"),
    ("Response rose to 45%.9 Dropout was low.", "9 Dropout"),
    ("Pain fell compared with minimal treatment. 20 Prognosis of chronic pain is variable.", "20 Prognosis"),
])
def test_cat_cau_khi_so_chu_thich_dinh_sau_dau_cham(vb, cau_hai):
    cau = _cau(vb)
    assert len(cau) == 2 and cau[1].startswith(cau_hai)


@pytest.mark.parametrize("vb", [
    "The difference was significant at p < 0.05 In both groups",
    "Mortality was lower, P<.001 Among older adults",
    "Rates were 12.5 Per 1000 person-years",
    "Results used version 3.2 The software was updated",
    "Median time was >.99 Specificity was high",
    "The starting dose was approx.5 mg daily and was titrated",
])
def test_khong_cat_vao_giua_con_so(vb):
    assert _cau(vb) == [vb]


def test_khong_mat_ky_tu_nao_cua_bai():
    vb = ("Risk fell with treatment.20 Prognosis varied (P<.001 Among all).13, 14 Nevertheless, HR 0.72 (95% CI 0.60–0.86) held.5 "
          "The trial ended.")
    cau = _cau(vb)
    assert len(cau) == 4
    assert re.sub(r"\s+", "", "".join(cau)) == re.sub(r"\s+", "", vb)


def test_ban_doc_sau_van_lay_duoc_hieu_so():
    """Trang thật kiểu pypdf 7.x: câu mang hiệu số nằm giữa các câu nối nhau bằng số chú thích dính."""
    dem = " ".join(f"This sentence describes the study population and its follow up in some detail for reader number {c}."
                   f"{20 + i} Then" for i, c in enumerate("abcdefgh"))
    trang = ["Results\n" + dem + " the hazard ratio for death was 0.72 with treatment.31 Later sentences continue."]
    md = DS.ban_doc_tdm_md("12345678", trang, "Bài thử", "PMID-12345678_WTDM.pdf")
    assert "## Hiệu số" in md and "hazard ratio for death was 0.72" in md
