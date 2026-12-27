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
    ('<p>care [<xref ref-type="bibr">13</xref><xref ref-type="bibr">14</xref>], Table <xref ref-type="table">2</xref>,<xref ref-type="bibr">9</xref> We</p>', "care [13 14], Table 2,⁹ We"),
    ('<table><tr><td>HOPE<xref ref-type="bibr">44</xref></td><td><xref ref-type="bibr">45 46</xref></td></tr></table>', "HOPE⁴⁴ 45 46"),
    ('<td>HOPE<p><xref ref-type="bibr">5</xref> years</p><xref ref-type="bibr">6</xref> sites</td>', "HOPE 5 years 6 sites"),
    ('<p>care<sup>12</sup> <xref ref-type="bibr">13</xref> We</p>', "care¹² ¹³ We"),
    (r'<p>with <inline-formula><tex-math>\begin{document}$x$\end{document}</tex-math></inline-formula><xref ref-type="bibr">12</xref> We</p>', "with x¹² We"),
    ('<p>see Table<xref ref-type="table">2</xref> and</p>', "see Table2 and"), ("<p>the 1<sup>st</sup> visit</p>", "the 1st visit"),
    ("<p>CO<sub>2</sub> level</p>", "CO2 level"), ("<p>χ<sup>2</sup><sub>2</sub> = 5</p>", "χ²₂ = 5"),
    (f"<p {_NS}><mml:math><mml:msup><mml:mi>I</mml:mi><mml:mn>2</mml:mn></mml:msup></mml:math> = 45%</p>", "I² = 45%"),
])
def test_doc_xml(xml, ra):
    assert re.sub(r"\s+", " ", M.chu_xml(ET.fromstring(xml))).strip() == ra


def test_doc_tung_doan_van_theo_kieu_trich_dan_cua_ca_bai():
    bai = ET.fromstring('<body><p>fell.<xref ref-type="bibr">1</xref></p><p>in RA <xref ref-type="bibr">22</xref>. We</p></body>')
    assert [M.chu_xml(p) for p in bai] == ["fell.¹", "in RA 22. We"]
    assert [M.chu_xml(p, M.chu_thich_mu(bai)) for p in bai] == ["fell.¹", "in RA²². We"]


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


# ───────────────────────────── rút số, tách câu, so khớp ─────────────────────────────
def test_doc_so_khong_nhan_so_chu_thich_la_so_lieu():
    so = lambda s: re.findall(r"\d+(?:[.,]\d+)?", M.doc_so(s))      # noqa: E731
    assert so("HR 0,85²⁰ và 30 kg/m²") == ["0,85", "30"]
    assert so("<50 × 10⁹/L") == so("<50 × 109/L") == so("<50 × 10^9/L") == ["50", "109"] != so("<50 × 10⁶/L")
    assert re.findall(r"\d+", M.doc_so_bai("30 kg/m² và CO₂")) == ["30", "2", "2"]


def test_tach_cau_khi_so_chu_thich_dung_sau_dau_cham():
    assert M.HET_CAU.split("Rate fell.²⁰ Prognosis improved.¹²,¹⁴⁻¹⁶ We agree. End.") == ["Rate fell.²⁰", "Prognosis improved.¹²,¹⁴⁻¹⁶", "We agree.", "End."]
    for vb in ("Một câu. Hai câu! Ba câu? Hết.", "p = 0.05 and 3.2 mg. Next", "no end"):
        assert M.HET_CAU.split(vb) == re.split(r"(?<=[.!?])\s+", vb)


def test_nfkc_giu_ky_tu_mu():
    assert M.nfkc_giu_mu("ﬁbrosis 10⁹ và 0.85²⁰") == "fibrosis 10⁹ và 0.85²⁰"


def test_do_ma_dang_ky_dung_truoc_so_chu_thich():
    assert re.search(r"\bNCT\d{8}\b", M.khong_mu("NCT01234567²⁰"))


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
