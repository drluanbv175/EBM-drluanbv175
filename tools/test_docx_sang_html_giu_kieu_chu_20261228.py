# -*- coding: utf-8 -*-
"""docx_sang_html_khong_pandoc: bản in giữ chữ gạch ngang, số mũ, ngắt dòng và chữ có liên kết (28/12/2026).

Nhánh không pandoc in ra PDF cho máy Windows và cho mọi lượt `--khong-pandoc`. Bản đầu bỏ nét gạch ngang nên chữ bỏ trông như
chữ giữ, và bỏ hẳn chữ nằm trong liên kết. Fixture tự soạn, không chứa nội dung đề tài."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

docx = pytest.importorskip("docx")
from docx.opc.constants import RELATIONSHIP_TYPE as RT  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str):
    spec = importlib.util.spec_from_file_location(f"{ten}_giu_kieu_test", TOOLS / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


H = _nap("docx_sang_html_khong_pandoc")


def _lien_ket(p, chu: str, dia_chi: str) -> None:
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), p.part.relate_to(dia_chi, RT.HYPERLINK, is_external=True))
    r, t = OxmlElement("w:r"), OxmlElement("w:t")
    t.text = chu
    r.append(t)
    h.append(r)
    p._p.append(h)


def test_chu_bo_co_net_gach_chu_giu_thi_khong():
    p = docx.Document().add_paragraph()
    p.add_run("phiên bản 1.5").font.strike = True
    p.add_run(" phiên bản 1.6").bold = True
    assert H._doan_sang_html(p) == "<p><s>phiên bản 1.5</s><strong> phiên bản 1.6</strong></p>"


def test_so_mu_va_chi_so_duoi_khong_dinh_vao_so_dung_truoc():
    p = docx.Document().add_paragraph("10")
    p.add_run("5").font.superscript = True
    p.add_run(" CO")
    p.add_run("2").font.subscript = True
    assert H._doan_sang_html(p) == "<p>10<sup>5</sup> CO<sub>2</sub></p>"


def test_ngat_dong_trong_doan_van_la_ngat_dong():
    p = docx.Document().add_paragraph()
    r = p.add_run("dòng một")
    r.add_break()
    r.add_text("dòng hai")
    assert H._doan_sang_html(p) == "<p>dòng một<br>dòng hai</p>"


def test_chu_co_lien_ket_con_nguyen_dung_cho():
    p = docx.Document().add_paragraph("Xem ")
    _lien_ket(p, "PMID 1", 'https://pubmed.ncbi.nlm.nih.gov/1/?a="b"')
    p.add_run(", mục ")
    _lien_ket(p, "tệp trong máy", "file:///a.docx")
    p.add_run(".")
    assert H._doan_sang_html(p) == ('<p>Xem <a href="https://pubmed.ncbi.nlm.nih.gov/1/?a=&quot;b&quot;">PMID 1</a>, mục '
                                    "tệp trong máy.</p>")


def test_ban_dat_canh_tu_markdown_ra_html_con_net_gach(tmp_path):
    word, web = tmp_path / "a.docx", tmp_path / "a.html"
    _nap("md_sang_docx_times").dung_docx("Ghi ~~câu cũ~~ **câu mới**.\n\n| Ô |\n|---|\n| ~~bỏ~~<br>giữ |\n", 12.0).save(str(word))
    H.dung_html_tu_docx(word, web, tieu_de="thử")
    html = web.read_text(encoding="utf-8")
    assert "<s>câu cũ</s>" in html and "<s>bỏ</s>" in html and "<s>câu mới" not in html and "~~" not in html
    assert "<br>" in html.split("<s>bỏ</s>", 1)[1].split("giữ", 1)[0]
