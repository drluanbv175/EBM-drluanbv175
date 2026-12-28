# -*- coding: utf-8 -*-
"""md_sang_docx_times: «~~chữ bỏ~~» ra gạch ngang thật và «<br>» ra ngắt dòng thật (28/12/2026).

Các bản đặt cạnh câu cũ và câu mới đánh dấu chữ bỏ bằng «~~»; bản Word và PDF dựng từ công cụ này in nguyên hai dấu ngã và chữ
«<br>» nên người duyệt không phân biệt được chữ bỏ với chữ giữ. Fixture tự soạn, không chứa nội dung đề tài."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

pytest.importorskip("docx")
from docx.oxml.ns import qn  # noqa: E402

_spec = importlib.util.spec_from_file_location("md_docx_gach_test", Path(__file__).resolve().parent / "md_sang_docx_times.py")
M = importlib.util.module_from_spec(_spec)
sys.modules["md_docx_gach_test"] = M
_spec.loader.exec_module(M)


def _doan(md: str):
    return next(p for p in M.dung_docx(md, 12.0).paragraphs if p.text.strip())


def test_chu_bo_ra_gach_ngang_that_chu_them_ra_dam():
    p = _doan("Ghi trị số ~~theo mẫu cũ~~ **theo mẫu mới** rồi ký.")
    assert "~~" not in p.text and p.text == "Ghi trị số theo mẫu cũ theo mẫu mới rồi ký."
    assert [r.text for r in p.runs if r.font.strike] == ["theo mẫu cũ"]
    assert [r.text for r in p.runs if r.bold] == ["theo mẫu mới"]


def test_dam_nghieng_ma_ben_trong_chu_bo_van_giu():
    p = _doan("~~bỏ `ma_bien` và **chữ đậm** với *chữ nghiêng*~~ giữ.")
    assert p.text == "bỏ ma_bien và chữ đậm với chữ nghiêng giữ."
    assert "".join(r.text for r in p.runs if r.font.strike) == "bỏ ma_bien và chữ đậm với chữ nghiêng"
    assert [r.text for r in p.runs if r.bold] == ["chữ đậm"] and [r.text for r in p.runs if r.italic] == ["chữ nghiêng"]


def test_xuong_dong_trong_o_bang_la_ngat_dong_that():
    o = M.dung_docx("| Cột |\n|---|\n| dòng một<br>dòng hai **ba<br/>bốn** |\n", 12.0).tables[0].rows[1].cells[0]
    assert "<br" not in o.text and o.text.split("\n") == ["dòng một", "dòng hai ba", "bốn"]
    assert len(o._tc.findall(".//" + qn("w:br"))) == 2
    assert [r.text for r in o.paragraphs[0].runs if r.bold and r.text.strip()] == ["ba", "bốn"]


def test_ma_va_dau_nga_le_giu_nguyen_chu():
    assert _doan("Gõ `~~x~~` hoặc `<br>` trong tệp nguồn.").text == "Gõ ~~x~~ hoặc <br> trong tệp nguồn."
    p = _doan("Khoảng ~~ 5 mg, không phải chữ bỏ.")
    assert p.text == "Khoảng ~~ 5 mg, không phải chữ bỏ." and not any(r.font.strike for r in p.runs)
