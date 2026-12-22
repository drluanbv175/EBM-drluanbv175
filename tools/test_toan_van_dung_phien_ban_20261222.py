# -*- coding: utf-8 -*-
"""Toàn văn đúng BÀI và đúng PHIÊN BẢN (BH193, 22/12/2026 — `audit/nhat-ky/2026-12-22-toan-van-pmc-sai-phien-ban.md`).

Ba ca thật: PMC nối 43203273 (CD015997.pub2) và 43130039 (CD016048.pub2) với ĐỀ CƯƠNG trùng tiêu đề (40178181 · 40420832), nối
42628577 (J Affect Disord) với tiền ấn phẩm medRxiv (41867190). Phép so tiêu đề cho cả ba là «đúng bài».
Đối chứng ngược có thật: 43038311/41212824 là hai bản ghi PubMed của MỘT bài (cùng DOI); mục «Registration» của tổng quan Cochrane
mới nêu DOI đề cương/bản trước (4/209 PDF đúng bài trong kho). Hai ca này KHÔNG được báo sai. Ngoại tuyến hoàn toàn.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(tep: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


g = _nap("gom_toan_van_dashboard.py", "_gom_1222")
w = _nap("tom_tat_chung_cu_word.py", "_word_1222")

PM, DOI = "43203273", "10.1002/14651858.CD015997.pub2"
TIEU_DE = "Inhaled corticosteroids versus long acting muscarinic antagonists for chronic obstructive pulmonary disease"


def _jats(pmid: str | None, doi: str | None, *, tieu_de: str = TIEU_DE, them: str = "") -> bytes:
    ids = (f'<article-id pub-id-type="pmid">{pmid}</article-id>' if pmid else "") + (
        f'<article-id pub-id-type="doi">{doi}</article-id>' if doi else "")
    return ('<?xml version="1.0"?>\n<!DOCTYPE article PUBLIC "-//NLM//DTD JATS v1.4//EN" "x.dtd">\n<article><front><article-meta>'
            f"{ids}<title-group><article-title>{tieu_de}</article-title></title-group></article-meta></front><body><sec><title>"
            f"Methods</title><p>{them}</p></sec></body><back><ref-list><ref><pub-id pub-id-type=\"pmid\">{PM}</pub-id></ref></ref-list>"
            "</back></article>").encode()


DE_CUONG = _jats("40178181", "10.1002/14651858.CD015997")


# ── kiem_jats_dung_bai ──────────────────────────────────────────────────────────────────────────────────────────────────


def test_de_cuong_trung_tieu_de_la_sai_bai():
    kl, ly = g.kiem_jats_dung_bai(DE_CUONG, pmid=PM, doi=DOI)
    assert kl == "sai_bai" and "40178181" in ly and PM in ly


def test_dung_pmid_thi_khong_hoi_doi():
    def tra():
        raise AssertionError("PMID trùng thì không được gọi mạng")
    assert g.kiem_jats_dung_bai(_jats(PM, DOI), pmid=PM, tra_doi=tra)[0] == "dung"


def test_hai_ban_ghi_pubmed_cua_mot_bai_cung_doi_la_dung():
    b = _jats("41212824", "10.1159/000549259")
    assert g.kiem_jats_dung_bai(b, pmid="43038311", doi="10.1159/000549259")[0] == "dung"
    assert g.kiem_jats_dung_bai(b, pmid="43038311", tra_doi=lambda: "10.1159/000549259")[0] == "dung"


@pytest.mark.parametrize("loi", [OSError("mạng"), ValueError("json"), LookupError("không bản ghi")])
def test_chua_lay_duoc_doi_la_khong_kiem_duoc(loi):
    def tra():
        raise loi
    assert g.kiem_jats_dung_bai(DE_CUONG, pmid=PM, tra_doi=tra)[0] == "khong_kiem_duoc"


def test_pmid_khac_va_bai_can_khong_co_doi_van_la_sai_bai():
    assert g.kiem_jats_dung_bai(DE_CUONG, pmid=PM, tra_doi=lambda: "")[0] == "sai_bai"
    assert g.kiem_jats_dung_bai(_jats("40178181", None), pmid=PM, doi=DOI)[0] == "sai_bai"


def test_tep_khong_khai_gi_thi_nhuong_phep_so_tieu_de():
    assert g.kiem_jats_dung_bai(_jats(None, None), pmid=PM, doi=DOI)[0] == "khong_khai"
    assert g.kiem_jats_dung_bai(_jats(None, "10.1/x"), pmid=PM)[0] == "khong_khai"


def test_khong_doc_dinh_danh_o_danh_muc_tham_khao_hay_bai_lien_quan():
    b = _jats(None, None).replace(b"</article-meta>", b"</article-meta><x><article-id pub-id-type=\"pmid\">1</article-id></x>")
    assert g.dinh_danh_jats(b) == {}
    assert g.dinh_danh_jats(_jats("7", "https://doi.org/10.1/AbC")) == {"pmid": "7", "doi": "10.1/abc"}


# ── Phiên bản Cochrane trong văn bản PDF/HTML ───────────────────────────────────────────────────────────────────────────


def _trich(pub: str) -> str:
    return (f"{TIEU_DE} Cochrane Database of Systematic Reviews 2026, Issue 12. Art. No.: CD015997. "
            f"DOI: 10.1002/14651858.CD015997{pub}. www.cochranelibrary.com ")


def test_pdf_phien_ban_cu_bi_tu_choi_du_tieu_de_va_doi_moi_co_mat():
    trang = [_trich("") + "Update in: 10.1002/14651858.CD015997.pub2"]
    ok, ly = w.khop_dinh_danh(trang, DOI, TIEU_DE)
    assert not ok and "phiên bản 1" in ly and "phiên bản 2" in ly


def test_pdf_dung_phien_ban_khop():
    assert w.khop_dinh_danh([_trich(".pub2")], DOI, TIEU_DE)[0]
    assert w.lech_phien_ban_cochrane([_trich("")], "10.1002/14651858.CD015997") == ""


@pytest.mark.parametrize("dong", ["Registration Protocol: https://doi.org/10.1002/14651858.CD015997. Plain language",
                                  "Registration DOI 2018 review: 10.1002/14651858.CD015997 Plain language",
                                  "Previous versions available via doi.org/10.1002/14651858.CD015997; doi.org/10.1002/x"])
def test_muc_registration_neu_ban_truoc_khong_phai_sai_bai(dong):
    assert w.khop_dinh_danh([TIEU_DE + " " + dong], DOI, TIEU_DE)[0]


def test_dong_trich_dan_cua_tong_quan_khac_va_bai_ngoai_cochrane_khong_lam_lech():
    khac = "Smith. Cochrane Database Syst Rev 2020. Art. No.: CD000001. DOI: 10.1002/14651858.CD000001.pub4. "
    assert w.lech_phien_ban_cochrane([khac + _trich(".pub2")], DOI) == ""
    assert w.lech_phien_ban_cochrane([_trich("")], "10.1056/NEJMoa1") == ""
    assert w.lech_phien_ban_cochrane([_trich("")], None) == ""


def test_dong_trich_dan_bi_ngat_dong_van_doc_duoc():
    vb = "Art. No.: CD015997.\nDOI: 10.1002/14651858.\nCD015997.pub3."
    assert "phiên bản 3" in w.lech_phien_ban_cochrane([vb], DOI)


# ── main(): tầng PMC ────────────────────────────────────────────────────────────────────────────────────────────────────


def _main(monkeypatch, kho: Path, xml: bytes, doi=DOI, loi_doi: Exception | None = None) -> tuple[int, list[str]]:
    da_tai: list[str] = []

    def tai(pmcid):
        da_tai.append(pmcid)
        return xml

    def doi_cua(pm, email, trang_thai):
        if loi_doi:
            raise loi_doi
        return doi
    gom = types.SimpleNamespace(tai_toan_van=tai, lien_ket_pmc=lambda ds: {PM: "11967328"})
    monkeypatch.setattr(g, "KHO", kho)
    monkeypatch.setattr(g, "_nap_gom", lambda: gom)
    monkeypatch.setattr(g, "doi_cua_pmid", doi_cua)
    monkeypatch.setattr(g, "_email_lich_su", lambda: "kiem-thu@example.org")
    monkeypatch.setattr(g.time, "sleep", lambda s: None)
    monkeypatch.setattr(sys, "argv", ["gom_toan_van_dashboard.py", "--pmid", PM])
    return g.main(), da_tai


def test_main_khong_luu_de_cuong_va_luot_sau_khong_tai_lai(monkeypatch, tmp_path, capsys):
    ma, da_tai = _main(monkeypatch, tmp_path, DE_CUONG)
    assert da_tai == ["11967328"] and not list(tmp_path.glob("PMID-*"))
    assert "KHÔNG phải bài cần lấy" in capsys.readouterr().out
    so = json.loads((tmp_path / g.SO_URL_SAI_BAI).read_text(encoding="utf-8"))
    assert so[PM]["PMC11967328"]["loai"] == "sai_bai"
    ma, da_tai = _main(monkeypatch, tmp_path, DE_CUONG)
    assert da_tai == [] and "theo sổ" in capsys.readouterr().out


def test_main_luu_dung_bai(monkeypatch, tmp_path):
    b = _jats(PM, DOI)
    _main(monkeypatch, tmp_path, b)
    assert (tmp_path / f"PMID-{PM}_PMC11967328.xml").read_bytes() == b and not (tmp_path / g.SO_URL_SAI_BAI).exists()


def test_main_chua_lay_duoc_doi_thi_khong_luu_va_khong_ghi_so(monkeypatch, tmp_path, capsys):
    """Lỗi mạng không được thành «sai bài» trong sổ 30 ngày, cũng không được thành «đúng bài» trong kho."""
    _main(monkeypatch, tmp_path, DE_CUONG, loi_doi=OSError("mạng"))
    assert not list(tmp_path.glob("PMID-*")) and not (tmp_path / g.SO_URL_SAI_BAI).exists()
    assert "KHÔNG phải bài cần lấy" in capsys.readouterr().out


# ── Tầng Unpaywall dẫn về PMC ───────────────────────────────────────────────────────────────────────────────────────────


class _PhanHoi:
    def __init__(self, b: bytes, url: str):
        self.b, self.url = b, url

    def read(self):
        return self.b

    def geturl(self):
        return self.url


def test_unpaywall_dan_ve_trang_pmc_cua_de_cuong_thi_tu_choi_han(monkeypatch, tmp_path):
    monkeypatch.setattr(g, "KHO", tmp_path)
    url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC11967328/"
    rq = types.SimpleNamespace(Request=lambda u, headers=None: u, urlopen=lambda r, timeout=None: _PhanHoi(b"<html></html>", url))
    gom = types.SimpleNamespace(tai_toan_van=lambda p: DE_CUONG)
    ok, dong = g._tai_vi_tri_upw(PM, url, gom, rq, doi=DOI, tieu_de=TIEU_DE)
    assert not ok and "JATS" in dong and "40178181" in dong and not list(tmp_path.glob("PMID-*"))
    assert json.loads((tmp_path / g.SO_URL_SAI_BAI).read_text(encoding="utf-8"))[PM][url]["loai"] == "sai_bai"
    gom.tai_toan_van = lambda p: _jats(PM, DOI)
    ok, dong = g._tai_vi_tri_upw(PM, url, gom, rq, doi=DOI, tieu_de=TIEU_DE)
    assert ok and (tmp_path / f"PMID-{PM}_PMC11967328.xml").exists()
