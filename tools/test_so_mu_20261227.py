# -*- coding: utf-8 -*-
"""Số mũ và số chú thích giữ đúng dạng khi đọc bài (PDF, XML, HTML) và khi hiện ra (27/12/2026).

Lời bác sĩ 27/12/2026: «số chú thích hoặc số mũ đôi phải đúng chuẩn định dạng»; «Tất cả vấn đề chỉnh bày phải đúng chuẩn định dạng».

Kết quả mong đợi viết theo chuẩn (ký tự mũ thật), không chép từ đầu ra của mã. Mỗi mẫu đổi có mẫu đi kèm không được đổi, vì đổi nhầm
«I2» của tên nhánh thử nghiệm hay «m2» của tên biến cũng là làm sai số liệu.

`tools/so_mu.py` trùng byte với `medical-ebm-automation/tools/so_mu.py`: khi sửa thì gộp repo y khoa trước, repo gốc sau.
"""
from __future__ import annotations

import importlib.util
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _nap(ten: str, duong: Path):
    sp = importlib.util.spec_from_file_location(ten, str(duong))
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


M = _nap("_so_mu_test", ROOT / "tools" / "so_mu.py")
T = _nap("_tbc_so_mu_test", ROOT / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "trinh_bay_chuan.py")


# ───────────────────────────── bảng ký hiệu (chữ thuần) ─────────────────────────────
DOI = [
    ("giảm tiểu cầu (<50 × 109/L)", "giảm tiểu cầu (<50 × 10⁹/L)"), ("bạch cầu 4,5 x 109/L", "bạch cầu 4,5 x 10⁹/L"),
    ("HBV DNA >10^7 IU/mL", "HBV DNA >10⁷ IU/mL"), ("p = 5 × 10−8", "p = 5 × 10⁻⁸"), ("2 × 106 CFU; 3 x 103/µL", "2 × 10⁶ CFU; 3 x 10³/µL"), ("2 x 10^(-3)", "2 x 10⁻³"),
    ("platelets 150 10(9)/L", "platelets 150 10⁹/L"), ("10*9/L", "10⁹/L"), ("BMI ≥30 kg/m2", "BMI ≥30 kg/m²"),
    ("eGFR <60 mL/phút/1,73 m2", "eGFR <60 mL/phút/1,73 m²"), ("100 mm3 và 5 cm2", "100 mm³ và 5 cm²"),
    ("eGFR 45 mL·min−1·1,73 m−2", "eGFR 45 mL·min⁻¹·1,73 m⁻²"),
    ("60 mL/min/1.73 m-2", "60 mL/min/1.73 m⁻²"), ("90 ml min−1 [1.73 m]−2", "90 ml min⁻¹ [1.73 m]⁻²"), ("3,5 W·kg−1; 35 mL·kg−1·min−1", "3,5 W·kg⁻¹; 35 mL·kg⁻¹·min⁻¹"),
    ("5 mg day−1", "5 mg day⁻¹"),
    ("dị biệt I2 = 45%", "dị biệt I² = 45%"), ("I2 81%; I^2 = 0%", "I² 81%; I² = 0%"),
    ("χ2 (1) = 19,9; τ2 = 0,02", "χ² (1) = 19,9; τ² = 0,02"), ("R2 = 0,927", "R² = 0,927"), ("Ca2+ 1,1 mmol/L", "Ca²⁺ 1,1 mmol/L"),
    ("theo dõi K+ mỗi tháng", "theo dõi K⁺ mỗi tháng"), ("chụp 18F-FDG và 99mTc", "chụp ¹⁸F-FDG và ⁹⁹ᵐTc"), ("test hơi thở urê 13C", "test hơi thở urê ¹³C"),
    ("sốt 38,5 oC", "sốt 38,5 °C"),
    # các dạng còn sót khi đo trên 17.599 tóm tắt bài của kho ứng viên
    ("P = 3.1 × 10-21; p-trend = 5.1 x 10–29", "P = 3.1 × 10⁻²¹; p-trend = 5.1 x 10⁻²⁹"), ("β = 1.20 × 10−30 esu", "β = 1.20 × 10⁻³⁰ esu"),
    ("HBV DNA 2 × 103 to <1 × 107 IU/mL", "HBV DNA 2 × 10³ to <1 × 10⁷ IU/mL"), ("chỉ số cơ <41 cm²/m2, 20 mm/m2", "chỉ số cơ <41 cm²/m², 20 mm/m²"),
    ("BMI 30–42 Kg/m2", "BMI 30–42 Kg/m²"), ("15 grains/m3", "15 grains/m³"), ("2 µmol.kg−1.hr-1", "2 µmol.kg⁻¹.hr⁻¹"), ("3 µmol hr-1", "3 µmol hr⁻¹"),
    ("Nagelkerke's R2 was 3%", "Nagelkerke's R² was 3%"), ("assessed with I2. Results", "assessed with I². Results"), ("the I2 test", "the I² test"),
    ("| Kết cục | I2 | I2 |", "| Kết cục | I² | I² |"), ("|  | I2 | p |", "|  | I² | p |"), ("| I2 | 45% |", "| I² | 45% |"), ("| I2 | < 25% |", "| I² | < 25% |"),
    ("a low-K+ diet", "a low-K⁺ diet"), ("([18F]-FDG); \\[18F\\]FAPI-74", "([¹⁸F]-FDG); \\[¹⁸F\\]FAPI-74"), ("18F-choline; 13C NMR", "¹⁸F-choline; ¹³C NMR"),
]
KHONG_DOI = [
    "The I1 and I2 groups", "nhánh (I2), Can thiệp I2 40 mg", "thụ thể I2R và vitamin B2", "T2DM, CO2, SpO2, HbA1c", "biến km2_linh_vuc, 5 mg day-1, ngày 109",
    # mã mục của bảng kiểm báo cáo (ACCORD có I1, I2, I3), không phải thống kê I²
    "| Mục | Nội dung |\n|---|---|\n| I1 | Introduction |\n| I2 | Introduction |", "I2", "mục I2 của ACCORD", "Mục I2: nêu mục đích", "ACCORD I2: nêu mục đích",
    "103/µL", "khoảng 1·10–1·26", "https://x.org/18F-FDG?m2=1", "doi:10.1016/j.x.18F-FDG.m2", "mã `kg/m2` và `I2 = 45%`", "[xem](trang/18F-FDG)",
    "<a href=\"a/18F-FDG\">x</a>", "bản in «0.5×109 per litre», mất định dạng số mũ", "phương sai (1 + 1/m)B/m2",
    # tên biến trong khuôn câu của chương trình, không phải ký hiệu thống kê
    "4 x 10-12 weeks", "2 x 10–14 days", "(sau/trước × 100) là", "4 x 100 U/mL", "18F-sheath", "surveys-1 and -2, IL-1β", "phase III-1 trial",
    "I² = {i2}%, τ² = {tau2}", '{"tau2": 0.1, "chi2": 3.2}', "row['tau2']", "tối đa (14C), 14A–14C", "vitamin K+ D, HLA-B27+",
]


@pytest.mark.parametrize("vao,ra", DOI)
def test_ky_hieu_viet_dinh_thanh_so_mu(vao, ra):
    assert M.chuan_ky_hieu(vao) == ra
    assert M.chuan_ky_hieu(ra) == ra, "chạy lại phải không đổi gì thêm"


@pytest.mark.parametrize("vao", KHONG_DOI)
def test_chu_khong_phai_so_mu_giu_nguyen(vao):
    assert M.chuan_ky_hieu(vao) == vao


def test_don_vi_bi_ngat_dong_van_nhan_ra():
    assert M.chuan_ky_hieu("chỉ số khối cơ thể 32 kg/\nm2 ở nhóm chứng") == "chỉ số khối cơ thể 32 kg/\nm² ở nhóm chứng"


def _do_ca_tep(s: str) -> str:
    """Bản đối chiếu: dò mọi mẫu trên cả tệp, không lọc dòng nào."""
    phan = M._RX_GIU.split(s)
    for i in range(0, len(phan), 2):
        for rx in M._RX_KY_HIEU:
            phan[i] = rx.sub(lambda m: m[1] + m[2].translate(M._NANG), phan[i])
    return "".join(phan)


def _tep_dai() -> str:
    dem = ["Người bệnh đến khám định kỳ, không than phiền gì thêm.", "", "Kết quả ghi ở bảng dưới; bác sĩ xem lại khi tái khám."]
    dong = []
    for k, (a, _b) in enumerate(DOI):
        dong += [a] + dem * (k % 3 + 1)
    return "\n".join(dong + ["32 kg/", "m2", ""] + dem + KHONG_DOI)


def test_chi_do_dong_co_dau_hieu_cho_ket_qua_nhu_do_ca_tep():
    s = _tep_dai()
    assert M.chuan_ky_hieu(s) == _do_ca_tep(s) != s


def test_tep_dai_khong_bi_do_lai_tung_dong(monkeypatch):
    """Một dòng có dấu hiệu từng làm cả tệp bị dò qua mọi mẫu (đọc 700 tệp mất 13,8 giây thay vì 2,75 giây)."""
    dem = []

    class Dem:
        def sub(self, _f, s):
            dem.append(len(s))
            return s
    monkeypatch.setattr(M, "_RX_KY_HIEU", (Dem(),))
    s = "\n".join(["Đoạn văn không có ký hiệu nào cần đổi ở đây."] * 500 + ["BMI 30 kg/m2"] + ["Đoạn văn sau, cũng không có gì."] * 500)
    M.chuan_ky_hieu(s)
    assert dem and sum(dem) < len(s) // 50


# ───────────────────────────── PDF ─────────────────────────────
def _manh(*ds) -> list:
    """Mảnh chữ như `pypdf` trả: (chữ, cỡ, đường nền, góc, hoành độ); mỗi phần tử vào là (chữ, cỡ, độ cao so với nền 700)."""
    ra, x = [], 72.0
    for chu, co, cao in ds:
        ra.append((chu, co, 700.0 + cao, 0, x))
        x += M._be_ngang(chu) * co
    return ra


@pytest.mark.parametrize("manh,ra", [
    ([("<50 × 10", 10, 0), ("9", 6.5, 3.6), ("/L", 10, 0)], "<50 × 10⁹/L"),
    ([("treatment.", 10, 0), ("20", 6.5, 3.6), (" Prognosis", 10, 0)], "treatment.²⁰ Prognosis"),
    ([("in 2010", 10, 0), ("34", 6.5, 3.6), (" and", 10, 0)], "in 2010³⁴ and"),
    ([("HR 0.85", 10, 0), ("12,14–16", 6.5, 3.6), (" vs", 10, 0)], "HR 0.85¹²,¹⁴⁻¹⁶ vs"),
    ([("10", 10, 0), ("−3", 6.5, 3.6), (" mol", 10, 0)], "10⁻³ mol"),
    ([("30 kg/m", 10, 0), ("2", 6.5, 3.6), (")", 10, 0)], "30 kg/m²)"),
    # không phải số mũ: cùng cỡ chữ; chỉ số dưới nằm dưới nền; năm ở đầu trang; chữ «st»; phân số; số trang
    ([("dose ", 10, 0), ("20", 10, 3.6), (" mg", 10, 0)], "dose 20 mg"),
    ([("CO", 10, 0), ("2", 6.5, -2.0), (" level", 10, 0)], "CO2 level"),
    ([("NO. 10, ", 10, 0), ("2025", 6.5, 3.6)], "NO. 10, 2025"),
    ([("the 1", 10, 0), ("st", 6.5, 3.6), (" visit", 10, 0)], "the 1st visit"), ([("P ", 10, 0), ("0.05", 6.5, 3.6), (" end", 10, 0)], "P 0.05 end"),
    ([("2956", 7, 3.0), (" | MAY et al.", 10, 0)], "2956 | MAY et al."),
])
def test_ghep_manh_chu_pdf(manh, ra):
    assert M.ghep(_manh(*manh)) == ra


def test_so_mu_nho_cao_khong_bi_ngat_dong():
    """pypdf ngắt dòng quanh số mũ nhô cao: «100,000/mm⏎3⏎) associated» ⇒ «100,000/mm³) associated»."""
    x3, x4 = 72 + M._be_ngang("100,000/mm") * 10, 72 + M._be_ngang("100,000/mm") * 10 + M._be_ngang("3") * 6
    manh = [("100,000/mm", 10, 700.0, 0, 72.0), ("\n", 6, 705.5, 0, x3), ("3", 6, 705.5, 0, x3), ("\n", 10, 700.0, 0, x4), (") associated", 10, 700.0, 0, x4)]
    assert M.ghep(manh) == "100,000/mm³) associated"


def _trang_pdf(lenh: str):
    """Một trang PDF thật với phông Helvetica và dãy lệnh vẽ chữ cho trước."""
    pypdf = pytest.importorskip("pypdf", reason="pypdf chưa cài trên máy/lane này — phần ghép mảnh đã kiểm ở trên")
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    w = pypdf.PdfWriter()
    trang = w.add_blank_page(width=612, height=792)
    phong = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                              NameObject("/BaseFont"): NameObject("/Helvetica")})
    trang[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): phong})})
    st = DecodedStreamObject()
    st.set_data(lenh.encode("latin-1"))
    trang[NameObject("/Contents")] = w._add_object(st)
    bo = io.BytesIO()
    w.write(bo)
    return pypdf.PdfReader(io.BytesIO(bo.getvalue())).pages[0]


TRANG = ("BT /F1 10 Tf 72 700 Td (Platelets below 50 x 10) Tj /F1 6.5 Tf 4 Ts (9) Tj 0 Ts /F1 10 Tf (/L in the trial.) Tj /F1 6.5 Tf 4 Ts (20) Tj "
         "0 Ts /F1 10 Tf ( Prognosis was good.) Tj ET BT /F1 10 Tf 72 680 Td (Body mass index 30 kg/m) Tj /F1 6.5 Tf 1 0 0 1 184.5 684 Tm (2) Tj ET")


def test_doc_trang_pdf_that():
    s = M.chu_trang(_trang_pdf(TRANG))
    assert "50 x 10⁹/L in the trial.²⁰ Prognosis was good." in s and "30 kg/m²" in s


def test_doc_trang_pdf_khong_mat_chu():
    """Đưa ký tự mũ về số thường thì phải trùng chữ `extract_text()` thường; ghép hỏng ⇒ trả chữ rút thường, không bao giờ mất chữ."""
    thuong = _trang_pdf(TRANG).extract_text()
    assert re.sub(r"\s", "", M.ve_thuong(M.chu_trang(_trang_pdf(TRANG)))) == re.sub(r"\s", "", thuong)


@pytest.mark.parametrize("hong", ["mat_chu", "loi"])
def test_ghep_hong_thi_tra_chu_rut_thuong(monkeypatch, hong):
    def ghep(_manh):
        if hong == "loi":
            raise ValueError("trang lạ")
        return "Platelets"
    thuong = _trang_pdf(TRANG).extract_text()
    monkeypatch.setattr(M, "ghep", ghep)
    assert re.sub(r"\s", "", M.chu_trang(_trang_pdf(TRANG))) == re.sub(r"\s", "", thuong)


# ───────────────────────────── XML ─────────────────────────────
_NS = 'xmlns:mml="http://www.w3.org/1998/Math/MathML"'


@pytest.mark.parametrize("xml,ra", [
    ("<p>&lt;50 × 10<sup>9</sup>/L</p>", "<50 × 10⁹/L"), ("<p>30 kg/m<sup>2</sup> and</p>", "30 kg/m² and"), ("<p>Ca<sup>2+</sup> 1.1</p>", "Ca²⁺ 1.1"),
    ("<p>treatment.<sup>20</sup> Prognosis</p>", "treatment.²⁰ Prognosis"), ("<p>indexed to g/m<sup>2.7</sup></p>", "indexed to g/m²·⁷"),
    # số tài liệu tham khảo dính sau chữ mà bài không đặt trong <sup>
    ('<p>treatment.<xref ref-type="bibr" rid="b20">20</xref> Prognosis</p>', "treatment.²⁰ Prognosis"),
    ('<p>in 2008<xref ref-type="bibr" rid="b64">64</xref> and</p>', "in 2008⁶⁴ and"),
    ('<p>care.<xref ref-type="bibr">1</xref>–<xref ref-type="bibr">5</xref> We</p>', "care.¹⁻⁵ We"),
    ('<p>care.<xref ref-type="bibr">160</xref><xref ref-type="bibr">164</xref> We</p>', "care.¹⁶⁰,¹⁶⁴ We"),
    ('<p>care.<xref ref-type="bibr"><sup>30</sup></xref><xref ref-type="bibr"><sup>31</sup></xref> We</p>', "care.³⁰,³¹ We"),
    # một thẻ mang cả dãy số (BMJ); dãy nối tiếp ở thẻ sau; dấu xuống dòng do XML tự ngắt trước thẻ
    ('<p>TSH assays.<xref ref-type="bibr">20 21</xref> Study</p>', "TSH assays.²⁰ ²¹ Study"),
    ('<p>26 papers<xref ref-type="bibr">14–22 36</xref>\n<xref ref-type="bibr">41–43</xref> were</p>', "26 papers¹⁴⁻²² ³⁶ ⁴¹⁻⁴³ were"),
    ('<p>by Atkin <italic>et al</italic>\n<xref ref-type="bibr">32</xref> and</p>', "by Atkin et al³² and"),
    ('<p>cSDHs<xref ref-type="bibr">2</xref>,<xref ref-type="bibr">19)</xref>. We</p>', "cSDHs²,¹⁹⁾. We"),
    # số cách chữ một khoảng trắng: theo kiểu trích dẫn của cả bài
    ('<p>fell.<xref ref-type="bibr">1</xref> in RA <xref ref-type="bibr">22</xref>, <xref ref-type="bibr">23</xref>. We (ref. <xref ref-type="bibr">4</xref>)</p>', "fell.¹ in RA²², ²³. We (ref. 4)"),
    ('<p>fell [<xref ref-type="bibr">1</xref>], [<xref ref-type="bibr">3</xref>] in RA <xref ref-type="bibr">22</xref>. Rose.<xref ref-type="bibr">9</xref> We</p>', "fell [1], [3] in RA 22. Rose.⁹ We"),
    ('<p>in <xref ref-type="bibr">[7]</xref> and <xref ref-type="bibr">[8]</xref> RA <xref ref-type="bibr">22</xref>. Rose.<xref ref-type="bibr">9</xref> We</p>', "in [7] and [8] RA 22. Rose.⁹ We"),
    ('<p>in selected references.<xref ref-type="bibr">15</xref> We</p>', "in selected references.¹⁵ We"),
    ('<p>in RA <xref ref-type="bibr"><sup>22</sup></xref>. We saw <xref ref-type="bibr">23</xref>. The</p>', "in RA²². We saw²³. The"),
    ('<p>fell<sup>2</sup><sup>–</sup><xref ref-type="bibr">4</xref> We</p>', "fell²⁻⁴ We"),
    # trong thẻ <sup>
    ('<p>et al., 2018<sup><xref ref-type="bibr">97</xref></sup> fell.<sup><xref ref-type="bibr">3</xref><xref ref-type="bibr">4</xref></sup></p>', "et al., 2018⁹⁷ fell.³,⁴"),
    ('<p>NMO.<sup><xref ref-type="bibr">15</xref>–<xref ref-type="bibr">18</xref>,e24–e26</sup> The procedure<sup>.<xref ref-type="bibr">12</xref></sup> The</p>', "NMO.¹⁵⁻¹⁸,e24–e26 The procedure.¹² The"),
    ("<p>drugs.<sup>[29,36,38]</sup> BRAF<sup>V600E</sup> goal.<sup>S4.5.1-19</sup> agents<sup>22||</sup></p>", "drugs.[29,36,38] BRAF V600E goal. S4.5.1-19 agents 22||"),
    ("<p>175 × (SCr)<sup>−1.154</sup> × (Age)<sup>-0.203</sup></p>", "175 × (SCr)⁻¹·¹⁵⁴ × (Age)⁻⁰·²⁰³"),
    ("<p>TJC<sup>1/2</sup> for 1<sup>1/2</sup> months, <sup>131/123</sup>I</p>", "TJC¹/² for 1 1/2 months, ¹³¹/¹²³I"),
    # đã có ngoặc thì là số thường; hình, bảng không phải số chú thích
    ('<p>care [<xref ref-type="bibr">13</xref>, <xref ref-type="bibr">14</xref>]. We</p>', "care [13, 14]. We"),
    ('<p>care [<xref ref-type="bibr">13</xref>,<xref ref-type="bibr">14</xref>] (<xref ref-type="bibr">4</xref>) We</p>', "care [13,14] (4) We"),
    ('<p>(refs <xref ref-type="bibr">12</xref>,<xref ref-type="bibr">13–15</xref>) We</p>', "(refs 12,13–15) We"),
    ('<p>was low (<xref ref-type="bibr">8*</xref>,<xref ref-type="bibr">11</xref>,<xref ref-type="bibr">12</xref>,<xref ref-type="bibr">18**</xref>,<xref ref-type="bibr">19</xref>). We</p>',
     "was low (8*,11,12,18**,19). We"),
    ('<p>care [<xref ref-type="bibr">13</xref><xref ref-type="bibr">14</xref>], Table <xref ref-type="table">2</xref>,<xref ref-type="bibr">9</xref> We</p>', "care [13 14], Table 2,⁹ We"),
    ('<table><tr><td>HOPE<xref ref-type="bibr">44</xref></td><td><xref ref-type="bibr">45 46</xref></td></tr></table>', "HOPE⁴⁴ 45 46"),
    ('<td>HOPE<p><xref ref-type="bibr">5</xref> years</p><xref ref-type="bibr">6</xref> sites</td>', "HOPE 5 years 6 sites"),
    ('<p>care<sup>12</sup> <xref ref-type="bibr">13</xref> We</p>', "care¹² ¹³ We"),
    (r'<p>with <inline-formula><tex-math>\begin{document}$x$\end{document}</tex-math></inline-formula><xref ref-type="bibr">12</xref> We</p>', "with x¹² We"),
    ('<p>see Table<xref ref-type="table">2</xref> and</p>', "see Table2 and"), ("<p>the 1<sup>st</sup> visit</p>", "the 1st visit"),
    ("<p>CO<sub>2</sub> level</p>", "CO2 level"), ("<p>χ<sup>2</sup><sub>2</sub> = 5</p>", "χ²₂ = 5"),
    (f"<p {_NS}><mml:math><mml:msup><mml:mi>I</mml:mi><mml:mn>2</mml:mn></mml:msup></mml:math> = 45%</p>", "I² = 45%"),
    (f"<p {_NS}><mml:math><mml:msup><mml:mrow><mml:mi>d</mml:mi> </mml:mrow><mml:mn>2</mml:mn></mml:msup></mml:math></p>", "d²"),
    (f"<p {_NS}><mml:math><mml:msup><mml:mi>e</mml:mi><mml:mrow><mml:mi>a</mml:mi><mml:mo>*</mml:mo><mml:mi>b</mml:mi></mml:mrow></mml:msup></mml:math></p>", "e^(a*b)"),
    # tệp XML tự ngắt dòng quanh thẻ: số mũ, chỉ số dưới, dấu câu, ngoặc vẫn đứng sát chữ như trên trang của tạp chí
    ('<p>systems.\n<xref ref-type="bibr">\n<sup>1</sup>\n</xref> The (<italic>I</italic>\n<sup>\n<italic>2</italic>\n</sup> = 90%)</p>', "systems.¹ The (I² = 90%)"),
    ('<p>45–60.<xref ref-type="bibr">\n<sup>20</sup>\n</xref>\n, <xref ref-type="bibr">\n<sup>21</sup>\n</xref>\n,\n<xref ref-type="bibr">\n<sup>22</sup>\n</xref>\n.</p>', "45–60.²⁰, ²¹,²²."),
    ("<p>CO\n<sub>2</sub> in (\n<italic>n</italic> = 5\n) at P\n.05; a<sup>3</sup>\n–\n<sup>5</sup> b</p>", "CO2 in (n = 5) at P .05; a³⁻⁵ b"),
    ('<p>ends <italic>et al</italic>\n<xref ref-type="bibr">9</xref>\n.\nNext [\n<xref ref-type="bibr">13</xref>\n].</p>', "ends et al⁹. Next [13]."),
    # khoảng trắng của chính bài: bỏ trước số tài liệu tham khảo, giữ trước số mở đầu một từ và trước nhãn chú thích
    ('<p>trial <sup><xref ref-type="bibr">14</xref></sup> used <sup>18</sup>F-FDG and\n<sup>99m</sup>Tc. <sup>2</sup> Adjusted</p>', "trial¹⁴ used ¹⁸F-FDG and ⁹⁹ᵐTc. ² Adjusted"),
    ('<p>fell.<sup><xref ref-type="bibr">12</xref></sup><sup><xref ref-type="bibr">13</xref></sup> rose<sup>20 </sup>Then</p>', "fell.¹²,¹³ rose²⁰ Then"),
    ('<p>life,<sup>[</sup>\n<xref ref-type="bibr">\n<sup>1</sup>\n</xref>\n<sup>]</sup> steps.<xref ref-type="bibr"><sup>7</sup></xref><sup>), (</sup><xref ref-type="bibr"><sup>10</sup></xref> The</p>',
     "life,[1] steps.⁷⁾, ⁽¹⁰ The"),
    ('<p>BMI, kg/m<sup>2</sup><sup>b</sup> Nelson, 2007<sup>a</sup><sup><xref ref-type="bibr">13</xref></sup> al.<xref ref-type="bibr"><sup>25</sup></xref><sup>b</sup>Only x<sup>2</sup><sup>3</sup></p>',
     "BMI, kg/m²,ᵇ Nelson, 2007ᵃ,¹³ al.²⁵ ᵇOnly x²³"),
    ('<body><table><tr><td>$2447<sup>5</sup></td><td>‐</td></tr></table><p><sup>1</sup> Drug</p></body>', "$2447⁵ ‐ ¹ Drug"),
    ('<p>acid.<sup>(</sup>\n<xref ref-type="bibr">\n<sup>2</sup>\n</xref>\n<sup>)</sup> Na<sup>+</sup> fell.<xref ref-type="bibr"><sup>7</sup></xref> <sup>,</sup>\n<xref ref-type="bibr"><sup>11</sup></xref>A trial</p>',
     "acid.⁽²⁾ Na⁺ fell.⁷,¹¹ A trial"),
    ("<table>\n<tr>\n<td>12</td>\n<td>\n<sup>3</sup>\n</td>\n</tr>\n</table>", "12 ³"),
    # chữ cái chú thích của bảng
    ('<td>Very low<xref ref-type="table-fn">c</xref> 100%\n<sup>a,b</sup> (<xref ref-type="table-fn">a</xref>, <xref ref-type="table-fn">b</xref>)</td>', "Very lowᶜ 100%ᵃ,ᵇ (a, b)"),
    ('<td>SARs<xref ref-type="table-fn">\n<sup>a</sup>\n</xref><xref ref-type="table-fn"><sup>b</sup></xref> x<sup>1,a</sup> 5 (3%) <xref ref-type="table-fn">e</xref></td>', "SARsᵃ,ᵇ x¹,ᵃ 5 (3%)ᵉ"),
    ('<p>Kyung<xref ref-type="aff"><sup>1</sup></xref>\n<xref ref-type="corresp">*</xref> and <xref ref-type="fn">a</xref></p>', "Kyung¹* andᵃ"),
    ('<p>PTSD [<xref ref-type="bibr">[5]</xref>, <xref ref-type="bibr">[7]</xref>,<xref ref-type="bibr">11</xref>], data</p>', "PTSD [[5], [7],11], data"),
])
def test_doc_xml(xml, ra):
    assert re.sub(r"\s+", " ", M.chu_xml(ET.fromstring(xml))).strip() == ra


_TEN = "<{0}><surname>{1}</surname><given-names>{2}</given-names></{0}>"


@pytest.mark.parametrize("xml,ra", [
    # có dấu câu sẵn: chỉ tách họ với tên, thêm dấu phẩy giữa hai tác giả, gắn nhãn cho mã bài
    ("<mixed-citation><person-group>" + _TEN.format("name", "Gomes", "ER") + "\n" + _TEN.format("name", "Demoly", "P") + "</person-group>. <article-title>Title</article-title>. "
     '<source>Lancet</source><year>2005</year>;5:309–16.<pub-id pub-id-type="pmid">15985812</pub-id><pub-id pub-id-type="doi">10.1/ab.02</pub-id></mixed-citation>',
     "Gomes ER, Demoly P. Title. Lancet 2005;5:309–16. PMID: 15985812 doi: 10.1/ab.02"),
    ("<mixed-citation>" + _TEN.format("string-name", "Guan", "W.") + '<etal/>. Title. doi: <pub-id pub-id-type="doi">10.1/x</pub-id>, <pub-id pub-id-type="pmid">10543671</pub-id>'
     '<pub-id pub-id-type="doi">10.1/x</pub-id></mixed-citation>', "Guan W., et al. Title. doi: 10.1/x, PMID: 10543671"),
    # chỉ có các ô rời: ghép theo kiểu Vancouver, ô lạ giữ lại
    ("<element-citation><person-group>" + _TEN.format("name", "Guan", "W") + _TEN.format("name", "Han", "X") + "<etal/></person-group><article-title>A <italic>new</italic> burden?</article-title>"
     "<source>Eur. Respir. J.</source><year>2019</year><volume>53</volume><issue>2</issue><fpage>180</fpage><lpage>9</lpage><comment>Epub</comment>"
     '<pub-id pub-id-type="doi">10.1/y</pub-id><pub-id pub-id-type="pmid">30819807</pub-id></element-citation>',
     "Guan W, Han X, et al. A new burden? Eur. Respir. J. 2019;53(2):180–9. Epub. doi: 10.1/y; PMID: 30819807."),
    ("<element-citation><collab>WHO</collab><source>Guide</source><edition>2nd ed</edition><publisher-loc>Geneva</publisher-loc><publisher-name>WHO Press</publisher-name><year>2012</year><fpage>5</fpage>"
     "</element-citation>", "WHO. Guide. 2nd ed. Geneva: WHO Press; 2012; p. 5."),
    ("<mixed-citation>" + _TEN.format("name", "Smith", "J") + " " + _TEN.format("name", "Doe", "K") + ". Title.</mixed-citation>", "Smith J, Doe K. Title."),
    # một mục ghi hai kiểu: lấy bản có dấu câu
    ("<citation-alternatives><element-citation><source>J</source><year>2016</year></element-citation><mixed-citation>Tsang KW. Update. J. 2016.</mixed-citation></citation-alternatives>",
     "Tsang KW. Update. J. 2016."),
])
def test_muc_tham_khao(xml, ra):
    assert " ".join(M.chu_xml(ET.fromstring(f"<ref>{xml}</ref>")).split()) == ra
    assert " ".join(M.chu_xml(ET.fromstring(xml)).split()) == ra, "đọc riêng một mục cũng như đọc cả danh mục"


@pytest.mark.parametrize("tex,ra", [
    (r"\documentclass{x}\begin{document}$$\frac{{d}^{2}}{2}\times \upbeta$$\end{document}", "d²/2 × β"), (r"$50\,\mathrm{mg}/{\mathrm{m}}^{2}\pm 5\%$", "50 mg/m² ± 5%"),
    (r"$\left(1-P\right)\sqrt{\frac{a}{b+1}}$", "(1-P)√(a/(b+1))"), (r"$c={1 \over {K - 1}}\cdot {R}^{T}+{e}^{a*b}$", "c = 1/(K - 1)· R^T+e^(a*b)"),
    (r"$\begin{aligned}\mathrm{APRI}\;=&\;x_{i}\\&\geq 2\foo\end{aligned}$", "APRI = xi ≥ 2foo"),
])
def test_cong_thuc_latex(tex, ra):
    assert M._latex(tex) == ra


def test_doc_tung_doan_van_theo_kieu_trich_dan_cua_ca_bai():
    bai = ET.fromstring('<body><p>fell.<xref ref-type="bibr">1</xref></p><p>in RA <xref ref-type="bibr">22</xref>. We</p></body>')
    assert [M.chu_xml(p) for p in bai] == ["fell.¹", "in RA 22. We"]
    assert [M.chu_xml(p, M.chu_thich_mu(bai)) for p in bai] == ["fell.¹", "in RA²². We"]


def _bai_bmj(than: str, so_tai_lieu: int):
    """Bài mẫu: «{1720@17}» là thẻ mang chữ «1720» trỏ tới tài liệu 17; «{{38@38}}» là thẻ có <sup> bên trong. Danh mục xếp ngược để số lấy theo nhãn."""
    the = re.sub(r"\{\{([^@]+)@(\d+)\}\}", r'<xref ref-type="bibr" rid="R\2"><sup>\1</sup></xref>', than)
    the = re.sub(r"\{([^@]+)@(\d+)\}", r'<xref ref-type="bibr" rid="R\2">\1</xref>', the)
    return ET.fromstring(f"<article><p>{the}</p><ref-list>" + "".join(f'<ref id="R{n}"><label>{n}.</label></ref>' for n in range(so_tai_lieu, 0, -1)) + "</ref-list></article>")


@pytest.mark.parametrize("than, ra", [
    # nhóm tạp chí BMJ trên PMC: rơi khoảng trắng đầu trong thẻ và dấu gạch giữa hai thẻ
    ("adults.{1720@17}{22 32@32} We {{21 35@21}}", "adults.¹⁷ ²⁰⁻²² ³² We²¹ ³⁵"), ("included.{1@1}{717@17} Of {{5 9@5}}", "included.¹⁻⁷ ¹⁷ Of⁵ ⁹"),
    ("ten papers{89 11 12@8}{14@14} used", "ten papers⁸ ⁹ ¹¹ ¹²⁻¹⁴ used"), ("risk.{47@4}{18@18} We {{5 9@5}}", "risk.⁴ ⁷⁻¹⁸ We⁵ ⁹"),
    ("DSM{244@2}{48@48} or {{5 9@5}}", "DSM² ⁴⁴⁻⁴⁸ or⁵ ⁹"), ("80:early.{50@50}{5270@70} In {{5 9@5}}", "early.⁵⁰⁻⁵² ⁷⁰ In⁵ ⁹"),
    ("given.{1@1}{35@5} We {{5 9@5}}", "given.¹⁻³ ⁵ We⁵ ⁹"), ("shown{2021 32@20}{34@34} We", "shown²⁰ ²¹ ³²⁻³⁴ We"), ("low.{5@5}{8@8} in {10@10} of {{5 9@5}}", "low.⁵⁻⁸ in¹⁰ of⁵ ⁹"),
    ("low.{5@5}{8@8}\n{{10 12@10}}\n{14@14} In", "low.⁵⁻⁸ ¹⁰ ¹² ¹⁴ In"), ("low.{5@5}{8@8}\n{10 12@10} In", "low.⁵⁻⁸ ¹⁰ ¹² In"),
    ("given.{1@1}{37@9}{9@9} We {{5 9@5}}", "given.¹⁻³ ⁷⁻⁹ We⁵ ⁹"), ("given.{1@1}{38@9}{9@9} We {{5 9@5}}", "given.¹,³⁸,⁹ We⁵ ⁹"),      # «8–9» không phải dãy
    ("250:low.{5@5}{8@8} in{1224@12} of {{5 9@5}}", "low.⁵⁻⁸ in¹² ²⁴ of⁵ ⁹"),      # «1 224» cũng hợp lệ: mã trỏ chọn «12 24»
    # thẻ có <sup> thì còn nguyên dấu ngăn: thứ tự giảm dần không phải là số ghép
    ("low.{5@5}{8@8} high.{{38@38}}\n{{34@34}} {{5 9@5}}", "low.⁵⁻⁸ high.³⁸ ³⁴ ⁵ ⁹"), ("in HF,{6@6}{8@8}{{13@13}} with {{5 9@5}}", "in HF,⁶⁻⁸,¹³ with⁵ ⁹"),
    ("low.{5@5}{8@8} high.{38@38}\n{34@34} in {{5 9@5}}", "low.⁵⁻⁸ high.³⁸ ³⁴ in⁵ ⁹"), ("low.{12@12}{5@5} We {{5 9@5}}", "low.¹²,⁵ We⁵ ⁹"),      # không phải «1 2–5»
    # bài theo lối khác: không đủ căn cứ để điền dấu gạch
    ("low.{12@12}{13@13} high.{15@15}{18@18} We {{5 9@5}}", "low.¹²,¹³ high.¹⁵,¹⁸ We⁵ ⁹"), ("low.{15@15}{18@18} We", "low.¹⁵,¹⁸ We"),
    ("low.{15@15}{18@18} We {5 9@5} high.{2–4@2} In", "low.¹⁵,¹⁸ We⁵ ⁹ high.²⁻⁴ In"), ("low.{15@15}{18@18} We {5 9@5} high.{2@2}, {4@4} In", "low.¹⁵,¹⁸ We⁵ ⁹ high.², ⁴ In"),
    ("low.{15@15}{18@18} high.{99999@3} We {5 9@5} In", "low.¹⁵,¹⁸ high.99999 We⁵ ⁹ In"),
    ("(Smith {2017@2}; Lee {2022@20}) low.{5@5}{8@8} We {5 9@5} In", "(Smith 2017; Lee 2022) low.⁵,⁸ We⁵ ⁹ In"),
])
def test_tra_dau_ngan_bi_roi_giua_cac_so_tham_khao(than, ra):
    so, _, than = than.rpartition(":")                      # «250:» ở đầu là số tài liệu của bài, không ghi thì 52
    bai = _bai_bmj(than, int(so or 52))
    assert re.sub(r"\s+", " ", M.chu_xml(bai[0], M.chu_thich_mu(bai))).strip() == ra
    assert M.tra_dau_ngan(bai) == [], "chạy lại không đổi thêm"


@pytest.mark.parametrize("ngan", [",", ", ", " "])
def test_danh_sach_dai_trong_ngoac_vuong_la_so_thuong_toi_het(ngan):
    the = ngan.join(f'<xref ref-type="bibr">{n}</xref>' for n in range(1, 61))
    assert M.chu_xml(ET.fromstring(f"<p>care [{the}] We</p>")) == "care [" + ngan.join(map(str, range(1, 61))) + "] We"


def test_o_bang_xml_khong_dinh_nhau_chu_trong_dong_khong_bi_tach():
    s = M.chu_xml(ET.fromstring("<table><tr><td>12</td><td>3</td></tr><tr><td><bold>4</bold>5</td></tr></table>"))
    assert re.findall(r"\d+", s) == ["12", "3", "45"]


# ───────────────────────────── HTML ─────────────────────────────
@pytest.mark.parametrize("html,ra", [
    ("10<sup>9</sup>/L", "10⁹/L"), ("trial.<sup><a href='#b20'>20</a></sup> We", "trial.²⁰ We"), ("CO<sub>2</sub>", "CO2"),
    ("the 1<sup>st</sup> visit", "the 1<sup>st</sup> visit"), ("<sup class='x'>12,&#8201;14</sup>", "¹²,¹⁴"),
    # nhãn ẩn cho trình đọc màn hình không phải là chữ của bài: Taylor & Francis, Cambridge
    ('care<sup><span class="off-screen">Citation</span><a>12</a></sup>', "care¹²"),
    ('care<sup><span class="show-for-sr">Reference Fiske, Wetherell and Gatz</span>21</sup>', "care²¹"),
])
def test_doc_html(html, ra):
    assert re.sub(r"\s", "", M.doi_sup_html(html)) == re.sub(r"\s", "", ra)


_A = '<a class="xref-bibr" href="#ref-%s">%s</a>'


@pytest.mark.parametrize("html, ra", [
    # BMJ, Wiley, ScienceDirect in nhỏ số tham khảo bằng CSS, không có <sup>
    ("<p>guidelines." + _A % (2, 2) + ", " + _A % (3, 3) + "–" + _A % (5, 5) + " The aim</p>", "guidelines.<sup>2</sup><sup>,</sup><sup>3</sup><sup>–</sup><sup>5</sup> The aim"),
    ('<p>quality.<span><a href="#hep-bib-0001" class="bibLink">1</a></span> This</p>', "quality.<span><sup>1</sup></span> This"),
    ('<p>evidence.<a data-xocs-content-type="reference" href="#bib1"><span>12</span></a>Then</p>', "evidence.<sup><span>12</span></sup>Then"),
    ("<p>assays<sup>" + _A % (7, 7) + "</sup> fell</p>", "assays<sup>7</sup> fell"),                          # đã có <sup>
    ("<p>shown [" + _A % (7, 7) + ", " + _A % (8, 8) + "] and (" + _A % (9, 9) + ")</p>", "shown [7, 8] and (9)"),
    ('<p>Table<a href="#T3">3</a> and Figure<a class="link xref-fig">13</a> S<a href="#x">8</a> Figs 10 and <a class="xref-bibr" href="#ref-9">11</a></p>',
     "Table3 and Figure13 S8 Figs 10 and 11"),
    ("<p>Smith," + _A % (4, 2016) + " wrote</p>", "Smith,2016 wrote"),
    ("<td>12</td><td>" + _A % (5, 5) + "</td>", "<td>12</td><td>5</td>"),                                        # số đứng đầu ô bảng
    # số cách chữ một khoảng trắng: theo kiểu của cả bài
    ("<p>fell." + _A % (1, 1) + " Devani et al. " + _A % (276, 276) + " found</p>", "fell.<sup>1</sup> Devani et al. <sup>276</sup> found"),
    ("<p>fell [" + _A % (1, 1) + "] as Devani et al. " + _A % (276, 276) + " found</p>", "fell [1] as Devani et al. 276 found"),
    ('<p>guideline<a href="#ref-1"><span class="sr-only">Citation</span>12</a> on</p>', 'guideline<sup><span class="sr-only">Citation</span>12</sup> on'),
    ("<p>codes." + _A % (2, 2) + "<sup>–</sup>" + _A % (4, 4) + "<sup>,</sup>" + _A % (10, 10) + " We</p>", "codes.<sup>2</sup><sup>–</sup><sup>4</sup><sup>,</sup><sup>10</sup> We"),
    ('<p>panel<a class="link xref-fig" href="#x">13</a> shows</p>', "panel13 shows"),
    ("<p>fell." + _A % (1, 1) + " (ref. " + _A % (36, 36) + ") and</p>", "fell.<sup>1</sup> (ref. 36) and"),
    ("<p>fell." + _A % (1, 1) + " rose." + _A % (2, 2) + " shown [13, " + _A % (14, 14) + "] and</p>", "fell.<sup>1</sup> rose.<sup>2</sup> shown [13, 14] and"),
    ("<p>fell." + _A % (1, 1) + " rose [" + _A % (2, 2) + "] and [" + _A % (3, 3) + "] as Devani et al. " + _A % (276, 276) + " found</p>", "fell.<sup>1</sup> rose [2] and [3] as Devani et al. 276 found"),
    ("<p>fell [" + _A % (1, 1) + "] and Devani" + _A % (276, " 276") + " found</p>", "fell [1] and Devani 276 found"),
    ('<p>fell.' + _A % (1, 1) + ' See page <a href="/page/12">12</a> of</p>', "fell.<sup>1</sup> See page 12 of"),
    ('<p>fell.<button type="button" class="lww-article__citation">1</button> We</p>', "fell.<sup>1</sup> We"),       # LWW, Ovid: số tham khảo là nút bấm
    # ScienceDirect chỉ in nhỏ số đầu của dãy, các số máy tự giãn ra từ «166–171» thì để chữ thường: cả dãy theo số đầu
    ("<p>(Table S8" + _A % (50, "<sup>50</sup>") + "<sup>,</sup>" + _A % (166, 166) + ", " + _A % (167, 167) + "). We</p>", "(Table S8<sup>50</sup><sup>,</sup><sup>166</sup><sup>,</sup><sup>167</sup>). We"),
    ("<p>fell" + _A % (1, "<sup>1</sup>") + " as Devani et al. " + _A % (276, 276) + " found</p>", "fell<sup>1</sup> as Devani et al. <sup>276</sup> found"),
    # số dính sát chữ và trỏ tới tài liệu tham khảo: chữ đứng trước là «equations.» hay «Table S4» cũng vẫn là số tham khảo
    ("<p>by chained equations." + _A % (24, 24) + " The (Table S4" + _A % (26, 26) + ", " + _A % (27, 27) + ") and Table " + _A % (3, 3) + "</p>",
     "by chained equations.<sup>24</sup> The (Table S4<sup>26</sup><sup>,</sup><sup>27</sup>) and Table 3"),
    ("<p>fell." + _A % (1, 1) + ' grant (No.<a href="#x">060</a>)</p>', "fell.<sup>1</sup> grant (No.060)"),
    # tệp phụ lục và số hiệu tài trợ của ScienceDirect không phải tài liệu tham khảo
    ("<p>fell in total" + _A % (92, "92 94 95") + " and</p>", "fell in total<sup>92 94 95</sup> and"),
    ('<p>fell.' + _A % (1, 1) + ' (No.<a href="#gs1">060</a>), No.<a href="#gs2">153</a>, files <a href="#SP2">2</a>, <a href="#SP3" data-xocs-content-type="reference">3</a> and more</p>',
     "fell.<sup>1</sup> (No.060), No.153, files 2, 3 and more"),
    # dãy trong ngoặc vuông mà mỗi số lại có ngoặc riêng: số trần ở cuối dãy vẫn là số thường
    ("<p>in PTSD [" + _A % (5, "[5]") + ", " + _A % (7, "[7]") + "," + _A % (11, 11) + "], data</p>", "in PTSD [[5], [7],11], data"),
])
def test_so_tham_khao_in_nho_bang_css(html, ra):
    moi = M.nang_neo_html(html)
    assert re.sub(r"</?(?:a|p|button)\b[^>]*>", "", moi) == ra
    assert re.sub(r"<[^>]+>|\s", "", moi) == re.sub(r"<[^>]+>|\s", "", html), "không mất chữ"
    assert not re.search(r"<sup>(?:(?!</sup>).)*<sup>", moi), "thẻ mũ lồng nhau thì số bị nâng hai lần"
    assert M.nang_neo_html(moi) == moi, "chạy lại không đổi thêm"


_AS = '<a class="xref-bibr" href="#ref-%s"><sup>%s</sup></a>'


@pytest.mark.parametrize("html, ra", [
    ("fell." + _AS % (9, 9) + " &nbsp;<sup>,</sup> &nbsp;<span id='x'></span>" + _AS % (10, 10) + "</p>", "fell.^9^,^10"),                      # Oxford
    ("fell<sup>2</sup> <sup>,</sup> <sup>3</sup> and x<sup>a</sup> <sup>,</sup> <sup>b</sup>", "fell^2^,^3 and x^a^,^b"),
    ("Chen and <i>Luo</i> " + _AS % (70, 70) + " found, the Association &nbsp;<sup>" + _A % (5, 5) + "</sup>\n  . Next. " + _AS % (6, 6) + " ; and",
     "Chen and Luo^70 found, the Association^5. Next.^6; and"),
    # giữ khoảng trắng: sau chữ số («10⁵» sẽ thành luỹ thừa), sau chữ «refs», liên kết không phải tài liệu tham khảo, ký hiệu đứng đầu một từ
    ("a score of 10 " + _AS % (5, 5) + " or refs " + _AS % (7, 7) + " with <a href='/x'><sup>18</sup></a>F and <sup>13</sup>C", "a score of 10 ^5 or refs ^7 with ^18F and ^13C"),
    ("risk " + _AS % (5, 5) + " .5 more", "risk^5 .5 more"),
    # BMJ ngăn hai số bằng kiểu CSS: không có dấu ngăn thì «¹⁸¹⁹²⁰» đọc thành một số
    ("<p>SPIRIT-AI. " + _A % (18, 18) + _A % (19, 19) + _A % (20, 20) + " Given fell." + _A % (1, 1) + " and.</p>", "SPIRIT-AI.^18^,^19^,^20 Given fell.^1 and."),
    ("PTSD.<sup>" + _A % (57, 57) + _A % (58, 58) + "</sup> and", "PTSD.^57,58 and"),
    ("Wang, professor<a class='xref-aff' href='#aff-1'>1</a><a class='xref-aff' href='#aff-2'>2</a>, Yu", "Wang, professor^1^,^2, Yu"),
    ("(Figure 2" + _AS % (24, 24) + ") and 10<sup>1</sup><sup>2</sup>", "(Figure 2^24) and 10^1^2"),
    # số cuối dính vào câu sau
    ("(12%)." + _AS % (9, 9) + "For x." + _AS % (5, "38-40") + "Supplemental 5" + _AS % (6, 6) + "(see) it" + _AS % (7, 7) + "<a href='/topics/x'>Aura</a>",
     "(12%).^9 For x.^38-40 Supplemental 5^6 (see) it^7 Aura"),
    ("<b>CHANCE</b><sup><a href='#table-fn2-1' role='doc-noteref'>8</a></sup>2013, <a href='#x'><sup>18</sup>F-FDG</a>", "CHANCE^8 2013, ^18F-FDG"),
    ("<td>pressure" + _AS % (6, 6) + "</td><td>Medication</td>", "pressure^6Medication"),                                                         # hai ô bảng
    # chữ chú thích rồi số tham khảo: khoảng trắng giữa chúng là chỗ ngăn duy nhất
    ("kg/min<a class='xref-fn' href='javascript:;'><sup>a</sup></a> &nbsp;<span id='x'></span>" + _AS % (240, 240) + " up", "kg/min^a &nbsp;^240 up"),
    # khoảng trắng đứng trước dấu ngăn: JAMA đặt nó trong <sup>, BMJ đặt dấu phẩy trong một thẻ riêng
    ("intervention<sup>" + _A % (17, 17) + " </sup><sup>," + _A % (18, 18) + "</sup><sup>-" + _A % (19, 19) + "</sup>),", "intervention^17^,18^-19),"),
    ("15.2%." + _A % (373, 373) + " <span class='xref-sep'>,</span>" + _A % (374, 374) + "</p>", "15.2%.^373^,^374"),
    ("fell.<!-- a --><a class='xref-bibr' href='#ref-1'><!-- b --><sup>1</sup></a><!-- c -->Then", "fell.^1 Then"),
    ("People. GheOP" + _AS % (3, 3) + "S=Ghent, ABCD" + _AS % (2, 2) + "score", "People. GheOP^3S=Ghent, ABCD^2 score"),            # tên công cụ bị trang web gắn liên kết
    ("Cranston</span> <a href='#aff-1'><sup>1</sup></a> <a href='#fn'><sup>, ✉</sup></a>, Alan", "Cranston ^1^, ✉, Alan"),
    ("in total<sup>" + _A % (92, "92 94 95") + "</sup> ; a review<a class='tt 2022-23g'><sup>23</sup></a> ; however", "in total^92 94 95; a review^23; however"),
    ('in a trial <a href="#ref-1"><span class="sr-only">[Citation]</span><sup>12</sup></a>On <a href="#ref-1"><span class="sr-only">[Citation]</span><sup>13</sup></a>', "in a trial[Citation]^12 On[Citation]^13"),
    # số không nằm trong liên kết: chỉ khi nó đứng sau dấu chấm câu và liền sau là một từ viết hoa; ký hiệu đồng vị để nguyên
    ("the findings.<sup>3,5</sup>The trial (4.2]).<sup>3</sup>See <sup>18</sup>F and (<sup>68</sup>Ga). <sup>99m</sup>Tc.<sup>68</sup>Ga-PSMA USA;<sup>2</sup>Department",
     "the findings.^3,5 The trial (4.2]).^3 See ^18F and (^68Ga). ^99mTc.^68Ga-PSMA USA;^2Department"),
])
def test_khoang_trang_quanh_so_tham_khao_html(html, ra):
    moi = M.sua_so_mu_html(html)
    assert re.sub(r"<[^>]+>", "", re.sub(r"<sup\b[^>]*>", "^", moi)) == ra
    assert M.sua_so_mu_html(moi) == moi, "chạy lại không đổi thêm"


@pytest.mark.parametrize("nguon, ra", [
    ("a CHA<sup>2</sup>DS<sup>2</sup>-VASc and CHA<sup>2</sup> DS<sup>2</sup>-VASc score", "a CHA2DS2-VASc and CHA2 DS2-VASc score"),
    ("breath CO<sup>2</sup> of 8, 95% <i>V</i>O<sup>2</sup>max, SpO<sup>2</sup> and PaCO<sup>2</sup>, Vitamin B<sup>12</sup> low", "breath CO2 of 8, 95% VO2max, SpO2 and PaCO2, Vitamin B12 low"),
    # gõ thẳng ký tự «²» vào chữ
    ("risk (CHA² DS²-VASc 0–1), CHA²DS²-VASc, VO² max, 80%VO²peak, drop of end-tidal CO² and SpO², PaCO²", "risk (CHA2 DS2-VASc 0–1), CHA2DS2-VASc, VO2 max, 80%VO2peak, drop of end-tidal CO2 and SpO2, PaCO2"),
    ("reduce CO² and VO², SpO²³, VO²maximal, HbCO², MPaO², CHA² of kg/m²", "reduce CO² and VO², SpO²³, VO²maximal, HbCO², MPaO², CHA² of kg/m²"),
    # số tham khảo, số mũ thật giữ nguyên
    ("reduce CO<sup>2<i>a</i></sup>, CO<sup>239</sup> and CO<sup>12</sup> by kg/m<sup>2</sup>, the CHA<sup>2</sup> trial, study B<sup>12</sup>, DDS<sup>2</sup>, HbCO<sup>2</sup>, R<sup>2</sup>, χ<sup>2</sup>",
     "reduce CO²ᵃ, CO²³⁹ and CO¹² by kg/m², the CHA² trial, study B¹², DDS², HbCO², R², χ²"),
])
def test_chi_so_duoi_bi_dat_thanh_so_mu(nguon, ra):
    """Đo 27/12/2026: năm bài XML, hai bài HTML có «CHA²DS²-VASc», «CO²», «VO²max» ngay trong tệp của nhà xuất bản."""
    assert M.chu_xml(ET.fromstring(f"<p>{nguon.replace('<i>', '<italic>').replace('</i>', '</italic>')}</p>")).strip() == ra
    html = M.sua_so_mu_html(f"<p>{nguon}</p>")
    assert re.sub(r"<[^>]+>", "", M.doi_sup_html(html)) == ra and M.sua_so_mu_html(html) == html
    assert html.count("<sub>") == len(re.findall(r"(?:CHA|DS|O)2|B12", ra))


def test_so_tham_khao_sau_CO_khong_bi_ha():
    assert M.ha_chi_so('<img alt="SpO² 90%">') == '<img alt="SpO² 90%">', "chữ trong thuộc tính của thẻ giữ nguyên"
    html = "<p>may reduce CO" + _AS % (2, 2) + " and</p>"
    assert M.ha_chi_so(html) == html and "reduce CO²" in re.sub(r"<[^>]+>", "", M.doi_sup_html(html))
    x = ET.fromstring('<p>may reduce CO<sup><xref ref-type="bibr" rid="b2">2</xref></sup> and CO<xref ref-type="bibr" rid="b2">2</xref> fell</p>')
    assert M.chu_xml(x).strip() == "may reduce CO² and CO² fell"


def test_nhan_chu_thich_cuoi_bang_dung_lien_truoc_chu():
    """«<fn><label>a</label><p>Not specified.</p></fn>» từng ra hai dòng «a», «Not specified.»: đo 27/12/2026, 9.471 chú thích ở 1.894 bài."""
    fn = "<fn><label>%s</label><p>%s</p></fn>"
    xml = ("<table-wrap-foot>" + fn % ("a", "Not <italic>given</italic>.") + "\n" + fn % ("<sup>b</sup>", "x</p><p>y") + fn % ("12", "z") + fn % ("*", "\n  P&lt;0.05")
           + fn % ("1.", "w") + fn % ("", "v") + "<fn><p>NA, no data</p></fn><fn><label>c</label></fn></table-wrap-foot>")
    assert M.chu_xml(ET.fromstring(xml)).strip().split("\n") == ["ᵃ Not given.", "ᵇ x", "y", "¹² z", "* P<0.05", "1. w", "v", "NA, no data", "c"]


@pytest.mark.parametrize("chu, ra", [
    ("OAs were identified.4,9–11,14,17,20–28 Overall, custom", "OAs were identified.⁴,⁹⁻¹¹,¹⁴,¹⁷,²⁰⁻²⁸ Overall, custom"),
    ("complained of abdominal pain.18 On the other hand", "complained of abdominal pain.¹⁸ On the other hand"), ("support and hope.46", "support and hope.⁴⁶"),
    *((x, x) for x in ("1.5 patients.1,000,000 Some", "a score.4,9,11 points", "vol 4,9,11,14 A new", "Suppl.1", "doi: 10.1136/annrheumdis-2022-eular.892", "10.1002/ejhf.32 PMID", "a significance level.05 The",
                       "see https://apps.who.int/gho/data/node.main.65", "Case:49 On")),
])
def test_so_tham_khao_go_thang_trong_chu(chu, ra):
    assert M.chu_xml(ET.fromstring(f"<body><p>{chu}</p><p>Next</p></body>")).strip() == ra + "\nNext"
    assert M.doi_sup_html(f"<div><p>{chu}</p><p>Next</p></div>") == f"<div><p>{ra}</p><p>Next</p></div>"
    assert M.nang_so_tran(f'<a title="{chu} ">x</a>') == f'<a title="{chu} ">x</a>', "chữ trong thuộc tính của thẻ giữ nguyên"


def test_html_ngat_dong_truoc_so_mu():
    assert M.doi_sup_html("(<em>I</em>\n   <sup>2</sup>\n = 54%) the\n <sup>13</sup>C-UBT evidence.\n <sup>4</sup> Small") == (
        "(<em>I</em>²\n = 54%) the\n ¹³C-UBT evidence.\n ⁴ Small")


def test_bo_hop_tham_khao_chen_giua_cau():
    hop = '<div class="dropBlock__holder"><div><div class="citation"><div class="label">%s.</div><div>%s</div></div></div></div>'
    dau = '<p>free of chronic pain<span><a class="reference-citations__ctrl">15</a>' + hop % (15, "Andersson, HI <b>Increased</b> mortality") + "</span> and"
    trang = dau + '<span><a class="reference-citations__ctrl">16</a>' + hop % (16, "Lip, GY Risk") + '</span> more</p><div class="dropBlock__holder">Share</div>'
    co_danh_muc = M.doi_sup_html(trang + "<h2>References</h2><p>15. Andersson, HI Increased mortality</p><p>16. Lip, GY Risk</p>")
    assert re.sub(r"<[^>]+>", "", co_danh_muc) == "free of chronic pain¹⁵ and¹⁶ moreShareReferences15. Andersson, HI Increased mortality16. Lip, GY Risk"
    thieu = re.sub(r"<[^>]+>", "", M.bo_hop_tham_khao(trang))
    assert thieu == "free of chronic pain15 and16 moreShareReferences15.Andersson, HI Increased mortality16.Lip, GY Risk", "bài không có danh mục riêng thì dời xuống cuối"
    assert M.bo_hop_tham_khao("<p>a</p>") == "<p>a</p>"


# ───────────────────────────── rút số, tách câu, so khớp ─────────────────────────────
def test_doc_so_khong_nhan_so_chu_thich_la_so_lieu():
    so = lambda s: re.findall(r"\d+(?:[.,]\d+)?", M.doc_so(s))      # noqa: E731
    assert so("HR 0,85²⁰ và 30 kg/m²") == ["0,85", "30"]
    assert so("<50 × 10⁹/L") == so("<50 × 109/L") == so("<50 × 10^9/L") == ["50", "109"] != so("<50 × 10⁶/L")
    assert re.findall(r"\d+", M.doc_so_bai("30 kg/m² và CO₂")) == ["30", "2", "2"]


def test_tach_cau_khi_so_chu_thich_dung_sau_dau_cham():
    assert M.HET_CAU.split("Rate fell.²⁰ Prognosis improved.¹²,¹⁴⁻¹⁶ We agree. End.") == ["Rate fell.²⁰", "Prognosis improved.¹²,¹⁴⁻¹⁶", "We agree.", "End."]
    assert M.HET_CAU.split("High in EA.¹⁹ ³⁷ In the study.⁷ ²⁶ ²⁸ ³⁰ ³¹ ³³ ³⁸⁻⁴⁰ ⁴² ⁴⁵⁻¹²⁴ Then. ¹⁸F-FDG was used.¹² ¹³") == [
        "High in EA.¹⁹ ³⁷", "In the study.⁷ ²⁶ ²⁸ ³⁰ ³¹ ³³ ³⁸⁻⁴⁰ ⁴² ⁴⁵⁻¹²⁴", "Then.", "¹⁸F-FDG was used.¹² ¹³"]
    assert M.HET_CAU.split("Seen (Table 2). ¹⁴ The rate fell.") == ["Seen (Table 2).", "¹⁴ The rate fell."]
    for vb in ("Một câu. Hai câu! Ba câu? Hết.", "p = 0.05 and 3.2 mg. Next", "no end"):
        assert M.HET_CAU.split(vb) == re.split(r"(?<=[.!?])\s+", vb)


def test_nfkc_giu_ky_tu_mu():
    assert M.nfkc_giu_mu("ﬁbrosis 10⁹ và 0.85²⁰ .04ᵇ") == "fibrosis 10⁹ và 0.85²⁰ .04ᵇ"


def test_do_ma_dang_ky_dung_truoc_so_chu_thich():
    assert re.search(r"\bNCT\d{8}\b", M.khong_mu("NCT01234567²⁰")) and re.search(r"\bNCT\d{8}\b", M.khong_mu("NCT01234567ᵃ"))
    assert M.ve_thuong("SARsᵃ ⁹⁹ᵐTc") == "SARsa 99mTc"


# ───────────────────────────── phông chữ, bản dùng chung ─────────────────────────────
def test_phong_so_mu_gan_mot_lan_va_chi_cho_times_new_roman():
    trang = "<html><head><style>body{font-family:'Times New Roman'}</style></head><body>10⁹</body></html>"
    mot = M.gan_phong_so_mu(trang)
    assert mot.index("U+2070-209F") < mot.index("</head>") and M.gan_phong_so_mu(mot) == mot
    khac = trang.replace("Times New Roman", "Arial")
    assert M.gan_phong_so_mu(khac) == khac


def test_bang_ky_hieu_mot_nguon():
    assert T.KY_HIEU == M.KY_HIEU and T.KY_HIEU_GIU == M.KY_HIEU_GIU and T.KY_HIEU_CO == M.KY_HIEU_CO and T.CSS_SO_MU == M.CSS_SO_MU


def test_ban_o_repo_y_khoa_trung_byte():
    p = ROOT / "medical-ebm-automation" / "tools" / "so_mu.py"
    if not p.is_file():
        pytest.skip("cây này không có medical-ebm-automation/tools/so_mu.py — chưa đối chiếu được, không phải đạt")
    assert p.read_bytes().replace(b"\r\n", b"\n") == (ROOT / "tools" / "so_mu.py").read_bytes().replace(b"\r\n", b"\n")


# ───────────────────────────── công cụ so số dùng đúng bộ đọc ─────────────────────────────
def test_cong_cu_so_so_khong_nhan_so_mu_la_so_lieu(tmp_path):
    """Bài ghi «0.85<sup>20</sup>», «× 10<sup>9</sup>/L»: số để so phải là 0.85 và 10⁹, không phải 0.8520 hay 109."""
    D = _nap("_dccs_so_mu_test", ROOT / "tools" / "doi_chieu_con_so.py")
    (tmp_path / "a.xml").write_text("<article><p>HR 0.85<sup>20</sup> with 50 × 10<sup>9</sup>/L</p></article>", encoding="utf-8")
    (tmp_path / "a.html").write_text("<p>HR 0.85<sup>20</sup> with 50 × 10<sup>9</sup>/L</p>", encoding="utf-8")
    for ten in ("a.xml", "a.html"):
        chu = re.sub(r"\s+", " ", D._chu_tep(tmp_path / ten)).strip()
        assert chu == "HR 0.85²⁰ with 50 × 10⁹/L", ten
