"""Ô «Mức chứng cứ · Quyết định» trong PDF: mỗi huy hiệu giữ nền và màu chữ của nó, không tô cả ô (25/12/2026).

Lỗi thật: nền sẫm của huy hiệu đầu bị lấy làm nền cả ô, chữ trắng của Word mất ⇒ PDF in chữ đen trên nền sẫm, huy hiệu
quyết định mất màu.
"""
import importlib.util
import re
from pathlib import Path

import pytest

docx = pytest.importorskip("docx")
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import RGBColor  # noqa: E402

TEP = Path(__file__).resolve().parent / "docx_sang_pdf_giu_mau.py"
_spec = importlib.util.spec_from_file_location("_pdf_giu_mau", TEP)
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def _nen(cha, mau):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), mau)
    cha.append(shd)


@pytest.fixture()
def tep_word(tmp_path):
    tl = docx.Document()
    bang = tl.add_table(rows=1, cols=2)
    trai, phai = bang.rows[0].cells
    trai.text = "Mức chứng cứ"
    _nen(trai._tc.get_or_add_tcPr(), "EEF0F7")
    doan = phai.paragraphs[0]
    for chu, mau in (("  Nguồn không phân hạng  ", "6B7094"), ("  Cân nhắc & theo dõi  ", "B45309")):
        r = doan.add_run(chu)
        r.font.color.rgb = RGBColor.from_string("FFFFFF")
        _nen(r._element.get_or_add_rPr(), mau)
        doan.add_run(" ")
    phai.add_paragraph("Nguồn không phân hạng nghĩa là nguồn không dùng thang GRADE")
    ra = tmp_path / "x.docx"
    tl.save(str(ra))
    return ra


HTML = ("<table><tr><td>Mức chứng cứ</td><td><p><strong>Nguồn không phân\nhạng</strong> <strong>Cân nhắc &amp; theo dõi"
        "</strong></p><p>Nguồn không phân hạng nghĩa là nguồn không dùng thang GRADE</p></td></tr></table>")


def test_nen_huy_hieu_khong_thanh_nen_o(tep_word):
    assert M.mau_tung_o(tep_word) == [[["EEF0F7", None]]]


def test_hai_huy_hieu_giu_nen_va_chu_trang(tep_word):
    ra, so_o = M.bom_mau(HTML, M.mau_tung_o(tep_word), M.huy_hieu_tung_o(tep_word))
    assert so_o == 1
    assert ra.count("background-color:#6B7094;color:#FFFFFF") == 1
    assert ra.count("background-color:#B45309;color:#FFFFFF") == 1
    assert "Cân nhắc &amp; theo dõi</span>" in ra
    assert "<p>Nguồn không phân hạng nghĩa là" in ra  # câu giải thích không bị tô
    assert '<td style="background-color:#6B7094' not in ra
    bo_the = re.compile(r"<[^>]+>")
    assert bo_the.sub("", ra) == bo_the.sub("", HTML)  # chỉ thêm màu, không thêm, bớt hay lặp chữ


def test_khong_co_huy_hieu_thi_html_nhu_cu(tep_word):
    mau = M.mau_tung_o(tep_word)
    assert M.bom_mau(HTML, mau) == M.bom_mau(HTML, mau, [[[[], []]]])


def test_lenh_in_pdf_co_to_huy_hieu(tep_word, tmp_path, monkeypatch):
    """Đi qua main(): HTML đưa cho trình duyệt phải mang màu huy hiệu, không chỉ hàm con đúng."""
    html = tmp_path / "x.html"
    html.write_text("<html><head></head><body>" + HTML + "</body></html>", encoding="utf-8")
    ra_pdf = tmp_path / "x.pdf"
    nhan = []

    def trinh_duyet_gia(lenh, **_):
        nhan.append(Path(lenh[-1][len("file://"):]).read_text(encoding="utf-8"))
        ra_pdf.write_bytes(b"%PDF-1.4")
        return type("KQ", (), {"returncode": 0, "stderr": "", "stdout": ""})()

    monkeypatch.setattr(M, "tim_trinh_duyet", lambda: "trinh-duyet-gia")
    monkeypatch.setattr(M.subprocess, "run", trinh_duyet_gia)
    monkeypatch.setattr("sys.argv", ["x", str(tep_word), "--html-co-san", str(html), "--ra", str(ra_pdf)])
    assert M.main() == 0
    assert "background-color:#6B7094;color:#FFFFFF" in nhan[0]
