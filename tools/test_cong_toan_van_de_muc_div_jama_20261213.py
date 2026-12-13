# -*- coding: utf-8 -*-
"""Cổng nội dung toàn văn đọc ĐỀ MỤC DẠNG DIV của JAMA/Silverchair (13/12/2026 —
`audit/nhat-ky/2026-12-13-cong-toan-van-de-muc-div-jama.md`).

Ca thật: làn Chrome từ chối PMID 35608574 (JAMA 2022, USPSTF «Screening for Primary Open-Angle Glaucoma: Recommendation
Statement») với «4937 từ thân bài, 0 nhóm đề mục IMRaD, 0 mục». Trang JAMA không có thẻ h1–h6: 26 đề mục nằm trong
`<div class="h3|h4|h5 cb section-type-…">` + `<div class="heading-text">…</div>` ⇒ bộ đếm mục (chỉ nhận thẻ h) ra 0, References
không bị bỏ. Sửa HẸP: chỉ khối bọc có ĐỦ lớp `hN` + lớp `section-type-*` và khối `heading-text` gần nó mới là đề mục; ngưỡng
không đổi; đề mục div đi qua đúng các luật của thẻ h (tường phí · hậu bài · tóm tắt).

Mọi fixture là HTML TỔNG HỢP cùng HÌNH đề mục với trang thật (không chép nội dung bài có bản quyền); mạng giả hoàn toàn. Mỗi
fixture cô lập ĐÚNG MỘT lớp để kiểm đột biến làm đỏ đúng test của lớp đó.
"""
from __future__ import annotations

import importlib.util
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(rel: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / rel)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


g = _nap("tools/gom_toan_van_dashboard.py", "_gom_dmd1213")
vd = _nap("sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py", "_vd_dmd1213")
dtv = _nap("tools/doc_toan_van_co_nguoi.py", "_dtv_dmd1213")
P = _nap("tools/phien_uy_quyen_chrome.py", "_puq_dmd1213")

PMID = "35608574"
URL = "https://jamanetwork.com/journals/jama/fullarticle/2792609"
DOI = "10.1001/jama.2022.7013"


def _tu(n: int, goc: str) -> str:
    return " ".join(f"{goc}{i % 97}" for i in range(n))


def _de_muc_div(cap: str, loai: str, chu: str) -> str:
    """Khối đề mục ĐÚNG HÌNH trang JAMA đo 13/12: neo + khối bọc `hN cb section-type-…` + widget rỗng + `heading-text`."""
    return (f'<a class="article-section-id-anchor" id="s-{loai}-{len(chu)}"></a>\n'
            f'<div class="{cap} cb section-type-{loai}  ">\n  <div class="research-summary-link-2026">\n'
            f'    <div class="widget-ResearchSummaryLink" data-widget-name="ResearchSummaryLink"> </div>\n  </div>\n'
            f'  <div class="heading-text thm-col sb-sc">\n    {chu}\n  </div>\n</div>\n')


def _muc(cap: str, chu: str, so_tu: int, goc: str, loai: str = "section") -> str:
    return _de_muc_div(cap, loai, chu) + (f"<p>{_tu(so_tu, goc)}</p>\n" if so_tu else "")


def _trang(*khoi: str, quyen: str = "True") -> str:
    return ('<!doctype html><html><head><meta charset="utf-8"><title>PMID x</title></head><body>\n<div class="article-body">'
            f'<div class="article-full-text" data-userhasaccess="{quyen}">\n' + "".join(khoi) + "</div></div></body></html>")


# Tóm tắt có cấu trúc kiểu JAMA: nhãn là <strong> trong đoạn, KHÔNG phải đề mục.
TOM_TAT = _muc("h3", "Abstract", 0, "ab", "abstract") + "".join(
    f"<p><strong>{n}</strong>&nbsp; <span>{_tu(60, n[:2].lower())}</span></p>"
    for n in ("Importance", "Objective", "Population", "Evidence Assessment", "Recommendation"))
HAU_BAI = (_muc("h3", "Article Information", 500, "ai", "acknowledgements")
           + _muc("h3", "References", 900, "rf", "references"))
# Cùng HÌNH trang 35608574: 8 mục h3 (vài mục chỉ là mục cha) + h4 + h5, ≈ 3 200 từ thân bài, không IMRaD, hậu bài ≈ 1 400 từ —
# trước khi sửa: «0 mục» ⇒ bị từ chối như lượt thật.
JAMA_TOAN_VAN = _trang(
    TOM_TAT,
    _muc("h3", "Summary of Recommendation", 60, "su"), _muc("h3", "Importance", 150, "im"),
    _muc("h3", "Assessment of Magnitude of Net Benefit", 150, "as"), _muc("h3", "Practice Considerations", 0, "pc"),
    _muc("h4", "Patient Population Under Consideration", 120, "pp"), _muc("h4", "Definitions", 100, "de"),
    _muc("h4", "Suggestions for Practice", 0, "sp"),
    *(_muc("h5", f"Practice Topic {i}", 150, f"t{i}") for i in range(5)),
    _muc("h4", "Other Related Recommendations", 80, "or"), _muc("h3", "Update of Previous Recommendation", 100, "up"),
    _muc("h3", "Supporting Evidence", 0, "se"), *(_muc("h4", f"Evidence Question {i}", 200, f"e{i}") for i in range(6)),
    _muc("h3", "Research Needs and Gaps", 200, "rn"), _muc("h3", "Recommendations of Others", 150, "ro"),
    HAU_BAI)
# Trang JAMA KHÔNG có quyền: chỉ tóm tắt + danh mục tham khảo dài (≈ 6 500 từ) — trước khi sửa References không bị bỏ ⇒ lọt qua
# ngưỡng 6000 từ «guideline dài» như một toàn văn.
JAMA_TUONG_PHI_THAM_KHAO_DAI = _trang(TOM_TAT, _muc("h3", "References", 6500, "rf", "references"), quyen="False")
# Trang JAMA KHÔNG có quyền có đề mục tường phí dạng div + chữ dài không cấu trúc (bản xem trước) ≥ 6000 từ.
JAMA_TUONG_PHI_DE_MUC_DIV = _trang(TOM_TAT, _muc("h3", "Get Access", 6300, "ga", "access"), quyen="False")
# HẸP: `div.h2` trơn (thanh bên/quảng cáo — KHÔNG có lớp section-type-*) trên trang chỉ có tóm tắt: không phải đề mục. Cùng cấp với
# «Abstract» để nếu bị nhận nhầm thì nó đóng khối tóm tắt và thành 9 mục (≈ 2 900 từ) — tức là lọt cổng.
DIV_TRON = ('<!doctype html><html><body><article><h2>Abstract</h2><p>' + _tu(230, "ab") + "</p></article><aside>"
            + "".join(f'<div class="h2 widget-title"><div class="heading-text">Trending {i}</div></div><p>{_tu(300, f"tr{i}")}</p>'
                      for i in range(9)) + "</aside></body></html>")
# HẸP: khối bọc đúng lớp nhưng KHÔNG có `heading-text` trong vùng của nó (vd khung hình/bảng) không mượn chữ ở xa làm đề mục.
BOC_KHONG_CHU = _trang(
    _muc("h3", "Abstract", 230, "ab", "abstract"),
    *(f'<div class="h3 cb section-type-figure"><img src="f{i}.png"></div><p>{_tu(550, f"figure{i}x")}</p>'
      f'<div class="heading-text">Related item {i}</div><p>{_tu(45, f"r{i}")}</p>' for i in range(9)))


# ── 1. Cổng: bài JAMA có cấu trúc qua cổng bằng LUẬT CHUNG, hai bản cổng cùng kết luận ─────────────────────────────────
def test_bai_jama_de_muc_div_qua_cong_bang_luat_chung():
    ok, ly = g.la_toan_van_html(JAMA_TOAN_VAN)
    assert ok and "bài không IMRaD có cấu trúc" in ly, ly
    assert vd._la_toan_van_kho(JAMA_TOAN_VAN)
    assert g.la_toan_van_html(JAMA_TOAN_VAN, loai_bai=(), tieu_de="")[0], "không cần metadata guideline"


def test_dem_dung_cap_muc_va_bo_hau_bai_div():
    pt = g.phan_tich_trang_html(JAMA_TOAN_VAN)
    assert pt["so_de_muc"] == 26 and pt["so_muc_noi_dung"] == 20, pt
    assert pt["hau_bai"] == ["Article Information", "References"]
    assert "rf5" not in pt["than_bai"] and "ai5" not in pt["than_bai"], "hậu bài phải bị bỏ khỏi thân bài"
    assert "ob5" in pt["than_bai"] and "e55" in pt["than_bai"], "tóm tắt và mục thân bài giữ trong thân bài"


def test_tom_tat_div_khong_tinh_la_muc():
    cung_cap = _trang(TOM_TAT, *(_muc("h3", f"Key Item {i}", 300, f"k{i}") for i in range(9)))
    pt = g.phan_tich_trang_html(cung_cap)
    assert pt["so_muc_noi_dung"] == 9 and pt["nhom_imrad"] == set(), "đề mục cùng cấp đóng khối tóm tắt"
    tieu_muc = _trang(TOM_TAT, *(_muc("h4", f"Key Item {i}", 300, f"k{i}") for i in range(9)))
    assert g.phan_tich_trang_html(tieu_muc)["so_muc_noi_dung"] == 0, "tiểu mục TRONG tóm tắt không phải mục thân bài"


# ── 2. Không nới: trang tường phí JAMA bị chặn (kể cả trước đây lọt) ────────────────────────────────────────────────────
def test_tuong_phi_jama_danh_muc_tham_khao_dai_bi_chan():
    ok, ly = g.la_toan_van_html(JAMA_TUONG_PHI_THAM_KHAO_DAI)
    assert not ok and "không đủ dấu hiệu toàn văn" in ly, ly
    assert not vd._la_toan_van_kho(JAMA_TUONG_PHI_THAM_KHAO_DAI)


def test_tuong_phi_jama_de_muc_div_bi_chan():
    ok, ly = g.la_toan_van_html(JAMA_TUONG_PHI_DE_MUC_DIV)
    assert not ok and ly.startswith("tường phí — đề mục «Get Access»"), ly
    assert not vd._la_toan_van_kho(JAMA_TUONG_PHI_DE_MUC_DIV)


def test_div_tron_khong_co_section_type_khong_la_de_muc():
    assert g.chuan_hoa_de_muc_div(DIV_TRON) == DIV_TRON
    assert g.phan_tich_trang_html(DIV_TRON)["so_muc_noi_dung"] == 0
    assert not g.la_toan_van_html(DIV_TRON)[0] and not vd._la_toan_van_kho(DIV_TRON)


def test_khoi_boc_khong_co_heading_text_gan_khong_muon_chu_o_xa():
    assert g.phan_tich_trang_html(BOC_KHONG_CHU)["so_muc_noi_dung"] == 0
    assert not g.la_toan_van_html(BOC_KHONG_CHU)[0] and not vd._la_toan_van_kho(BOC_KHONG_CHU)


def test_chuan_hoa_chi_thay_khoi_heading_text_va_giu_moi_chu_khac():
    trang = _trang(_muc("h3", "Practice Considerations", 50, "pc"))
    ra = g.chuan_hoa_de_muc_div(trang)
    assert "<h3>\n    Practice Considerations\n  </h3>" in ra
    assert g._chu_tho(ra).split() == g._chu_tho(trang).split(), "không mất/không thêm chữ nào"
    assert g.chuan_hoa_de_muc_div("<p>không có đề mục div</p>") == "<p>không có đề mục div</p>"


def test_article_information_la_hau_bai_ca_the_h():
    for chu in ("Article Information", "ARTICLE INFORMATION", "Article information:"):
        assert g.DE_MUC_HAU_BAI.fullmatch(chu) and vd._DE_MUC_HAU_BAI_KHO.fullmatch(chu), chu


# ── 3. Hai bản cổng cùng luật ──────────────────────────────────────────────────────────────────────────────────────────
def test_hai_ban_cong_cung_luat_de_muc_div():
    assert g._KHOI_BOC_DE_MUC_DIV.pattern == vd._KHOI_BOC_DE_MUC_DIV_KHO.pattern
    assert g._CHU_DE_MUC_DIV.pattern == vd._CHU_DE_MUC_DIV_KHO.pattern
    assert g.DE_MUC_HAU_BAI.pattern == vd._DE_MUC_HAU_BAI_KHO.pattern
    assert g.VUNG_DE_MUC_DIV == 3000
    for html in (JAMA_TOAN_VAN, JAMA_TUONG_PHI_THAM_KHAO_DAI, JAMA_TUONG_PHI_DE_MUC_DIV, DIV_TRON, BOC_KHONG_CHU):
        assert g.chuan_hoa_de_muc_div(html) == vd._chuan_hoa_de_muc_div_kho(html)
        assert g.la_toan_van_html(html)[0] is vd._la_toan_van_kho(html)


def test_hai_ban_verify_dashboard_trung_byte():
    a = REPO / "sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py"
    assert a.read_bytes() == (REPO / "sync/skills/dark-analyst/tools/verify_dashboard.py").read_bytes()


# ── 4. Phiên Chrome `--nhan`: bài JAMA vào kho không cần tra PubMed; kiểm kho ngoại tuyến kết luận giống lúc nhận ──────────
T0 = datetime(2026, 12, 13, 10, 0, 0, tzinfo=timezone(timedelta(hours=7)))
LOI = "uỷ quyền phiên: đọc và lưu toàn văn các bài trong phiếu hôm nay"


def _dtv_gia():
    bang = {"American Medical Association": {"ket_luan": "cam", "doi": ("10.1001/",), "mien": ("jamanetwork.com",)}}

    def nxb_cua(doi="", url="", tieu_de=""):
        h = P._mien(url)
        return (("American Medical Association", bang["American Medical Association"]) if h.endswith("jamanetwork.com")
                else (None, None))
    return types.SimpleNamespace(DIEU_KHOAN_NXB=bang, nxb_cua=nxb_cua, uy_quyen_bac_si=lambda ten, hom_nay=None: {"nxb": ten})


def _phien(tmp_path):
    so, kho = tmp_path / "state" / "phien.json", tmp_path / "kho"
    kho.mkdir()
    assert P.mo(LOI, bay_gio=T0, tep=so, dtv=_dtv_gia())[0] == 0
    return so, kho, P.doc_phien(so)["ma"]


def _tai(tmp_path, ma, than):
    t = tmp_path / f"PMID-{PMID}_phien.html"
    t.write_text(f"<!-- ebm-phien:{ma} pmid:{PMID} url:{URL} -->\n{than}", encoding="utf-8")
    return t


def _khong_tra(pm):
    raise AssertionError("trang đã quyết được bằng luật chung — không tra PubMed")


def test_nhan_bai_jama_vao_kho_va_kiem_kho_dong_y(tmp_path):
    so, kho, ma = _phien(tmp_path)
    t = _tai(tmp_path, ma, JAMA_TOAN_VAN)
    ma_ra, tb = P.nhan(PMID, t, URL, DOI, bay_gio=T0, so=so, kho=kho, dtv=_dtv_gia(), tra_loai_bai=_khong_tra)
    assert ma_ra == 0, tb
    q = kho / f"PMID-{PMID}_CHR.html"
    assert q.is_file() and dtv.la_html_toan_van(q) and vd.co_toan_van_trong_kho(PMID, kho)


@pytest.mark.parametrize("html", [JAMA_TUONG_PHI_THAM_KHAO_DAI, JAMA_TUONG_PHI_DE_MUC_DIV], ids=["tham_khao_dai", "de_muc_div"])
def test_nhan_trang_tuong_phi_jama_bi_tu_choi(tmp_path, html):
    so, kho, ma = _phien(tmp_path)
    t = _tai(tmp_path, ma, html)
    ma_ra, tb = P.nhan(PMID, t, URL, DOI, bay_gio=T0, so=so, kho=kho, dtv=_dtv_gia(), tra_loai_bai=_khong_tra)
    assert ma_ra == 3 and not list(kho.iterdir()), tb
    assert t.exists(), "tệp tải về giữ nguyên chỗ cho bác sĩ xem"
