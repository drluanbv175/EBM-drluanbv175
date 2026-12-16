#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt «làn Chrome mở ĐÚNG trang của NXB» — chuẩn hoá URL ứng viên (16/12/2026).

Hai lỗi định tuyến đo thật trong phiên uỷ quyền 20261216-063443 và 20261216-080326 làm bác sĩ bấm Cloudflare VÔ ÍCH trên 8 trang
hiệp hội:
  (1) Bài Elsevier (DOI 10.1016/…) mà doi.org/linkinghub chuyển tới trang HIỆP HỘI `…/retrieve/pii/<PII>` hoặc
      `…/article/<PII>/fulltext` (strokejournal.org, heartandlung.org, eu-focus.europeanurology.com, oarsijournal.com,
      dldjournalonline.com, arthroplastyjournal.org, www.jtcvs.org): miền không có trong bảng miền Elsevier lẫn cấu hình làn ⇒
      `lan_chrome.py toan-van` trả 3 SAU KHI bác sĩ đã qua Cloudflare. Cùng bài trên ScienceDirect
      /science/article/pii/<PII gọn> đi cấu hình `sciencedirect` đã kiểm và LƯU ĐƯỢC — PMID 38878052, 39343691, 37394226,
      40912974 (URL đã lưu ghi trong dấu phiên của bản lưu `EBM-Dashboards/toan_van_oa/PMID-*_CHR.html`).
  (2) Bài Wiley (Diabetes Obes Metab) có URL phiếu `dom-pubs.pericles-prod.literatumonline.com/doi/<DOI>` (ngoài miền); bản
      `dom-pubs.onlinelibrary.wiley.com/doi/<DOI>` thuộc cấu hình `wiley` và LƯU ĐƯỢC — PMID 38922731, 32700442.

Bất biến được chốt (bảng điều khoản THẬT `doc_toan_van_co_nguoi.py` + cấu hình làn THẬT `tools/lan_chrome/cau_hinh.json`):
  • PII Elsevier (dạng gọn hoặc gạch–ngoặc) trên trang CHƯA có cấu hình đã kiểm ⇒ đúng URL ScienceDirect đã lưu được;
  • `*.pericles-prod.literatumonline.com` + DOI Wiley ⇒ đúng URL `*.onlinelibrary.wiley.com` đã lưu được;
  • CHỈ khi NXB theo DOI khớp; trang hiệp hội ĐÃ có cấu hình (www.ajkd.org), ScienceDirect, DOI của NXB khác, thiếu DOI, ISSN sai
    số kiểm ⇒ giữ nguyên; KHÔNG thêm miền hiệp hội nào vào DIEU_KHOAN_NXB/cấu hình làn;
  • Elsevier mà URL chưa mang PII (doi.org, DOI kiểu j.xxx) ⇒ giữ URL + lời nhắc đọc location.href, không để bác sĩ bấm Cloudflare;
  • `toan-van` chuẩn hoá TRƯỚC `--kiem` (phép kiểm phạm vi THẬT `pham_vi_trang` từ chối trang hiệp hội, nhận ScienceDirect) và in
    URL mới cho cả mã JS lẫn lệnh `nhan`; `nhan` cùng phép; `--cau-hinh` tay ⇒ không đổi URL;
  • `hang-cho` (phiếu dashboard) và `hang-cho --khoang-trong` (ứng viên khoảng trống) mang URL chuẩn hoá, nhóm theo miền MỚI, giữ
    `url_goc`, và IN dòng «↪ URL đã chuẩn hoá» kèm URL để Claude mở đúng trang.
Ngoại tuyến hoàn toàn: phiên giả/kho trong thư mục tạm; bảng điều khoản và cấu hình làn là tệp thật trong repo (không mạng).

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_lan_chrome_chuan_hoa_url_20261216.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


L = _nap("_lan_chrome_chuan_hoa_url_20261216", "lan_chrome.py")
P = _nap("_puq_chuan_hoa_url_20261216", "phien_uy_quyen_chrome.py")
DTV = _nap("_dtv_chuan_hoa_url_20261216", "doc_toan_van_co_nguoi.py")
CH = L.doc_cau_hinh()

# (PMID, DOI, URL trang hiệp hội mà doi.org/linkinghub dẫn tới, URL ScienceDirect ĐÃ LƯU ĐƯỢC trong phiên 20261216-063443).
ELSEVIER_DA_DO = [
    ("38878052", "10.1016/j.jtcvs.2024.02.026", "https://www.jtcvs.org/article/S0022-5223(24)00361-1/fulltext",
     "https://www.sciencedirect.com/science/article/pii/S0022522324003611"),
    ("39343691", "10.1016/j.euf.2024.09.012", "https://eu-focus.europeanurology.com/article/S2405-4569(24)00181-0/fulltext",
     "https://www.sciencedirect.com/science/article/pii/S2405456924001810"),
    ("37394226", "10.1016/j.joca.2023.05.015", "https://www.oarsijournal.com/article/S1063-4584(23)00832-4/fulltext",
     "https://www.sciencedirect.com/science/article/pii/S1063458423008324"),
    ("40912974", "10.1016/j.ard.2025.08.021", "https://linkinghub.elsevier.com/retrieve/pii/S0003496725043201",
     "https://www.sciencedirect.com/science/article/pii/S0003496725043201"),
]
# Bốn miền hiệp hội còn lại trong danh sách đo 16/12 — dạng URL như trang thật; ISSN thật của tạp chí (số kiểm đúng), số bài giả.
ELSEVIER_HOI_KHAC = [
    ("https://www.strokejournal.org/article/S1052-3057(24)00123-4/fulltext", "S1052305724001234"),
    ("https://www.heartandlung.org/article/S0147-9563(24)00045-6/fulltext", "S0147956324000456"),
    ("https://www.dldjournalonline.com/article/S1590-8658(23)00987-1/fulltext", "S1590865823009871"),
    ("https://www.arthroplastyjournal.org/retrieve/pii/S0883540324001234", "S0883540324001234"),
]
# (PMID, DOI, URL phiếu, URL ĐÃ LƯU ĐƯỢC trong phiên 20261216-080326).
WILEY_DA_DO = [
    ("38922731", "10.1111/dom.15724", "https://dom-pubs.pericles-prod.literatumonline.com/doi/10.1111/dom.15724",
     "https://dom-pubs.onlinelibrary.wiley.com/doi/10.1111/dom.15724"),
    ("32700442", "10.1111/dom.14148", "https://dom-pubs.pericles-prod.literatumonline.com/doi/10.1111/dom.14148",
     "https://dom-pubs.onlinelibrary.wiley.com/doi/10.1111/dom.14148"),
]
WILEY_TEN = next(t for t in DTV.DIEU_KHOAN_NXB if t.startswith("Wiley"))
DUOC = {"Elsevier", WILEY_TEN}


def _chuan(url: str, doi: str) -> tuple[str, str, str]:
    return L.chuan_hoa_url(url, doi, dtv=DTV, cau_hinh=CH)


def _pham_vi(url: str, doi: str) -> str:
    """Phép kiểm phạm vi THẬT của `--kiem` (bảng điều khoản + cấu hình làn thật), phiên coi như có uỷ quyền Elsevier + Wiley."""
    return P.pham_vi_trang(url, doi, dtv=DTV, cau_hinh=CH, duoc=DUOC)[0]


# ───────────────────────── tiền đề: hằng tên NXB khớp bảng thật ─────────────────────────

def test_ten_nxb_cua_luat_khop_bang_dieu_khoan_that():
    assert L.NXB_ELSEVIER in DTV.DIEU_KHOAN_NXB and L.NXB_WILEY in DTV.DIEU_KHOAN_NXB
    assert DTV.nxb_cua(doi="10.1016/j.jtcvs.2024.02.026")[0] == L.NXB_ELSEVIER
    assert DTV.nxb_cua(doi="10.1111/dom.15724")[0] == L.NXB_WILEY


def test_mien_hiep_hoi_khong_duoc_them_vao_bang_nxb_hay_cau_hinh_lan():
    """Luật: sửa bằng chuẩn hoá URL, KHÔNG mở rộng miền — mỗi miền hiệp hội có điều khoản riêng (vd uroweb cấm AI)."""
    for url, _ in ELSEVIER_HOI_KHAC + [(u, "") for _, _, u, _ in ELSEVIER_DA_DO[:3]]:
        host = L.urlparse(url).hostname
        assert L.tim_nxb(host, CH) == (None, None), host
        assert _pham_vi(url, "10.1016/j.x.2024.01.001") == P.PV_NGOAI_MIEN, f"{host}: trang hiệp hội phải còn bị --kiem chặn"


# ───────────────────────── PII ─────────────────────────

@pytest.mark.parametrize("chuoi, mong", [
    ("/article/S0022-5223(24)00361-1/fulltext", "S0022522324003611"),
    ("/article/S0022-5223%2824%2900361-1/fulltext", "S0022522324003611"),       # ngoặc mã hoá %28/%29
    ("/retrieve/pii/S0022522324003611", "S0022522324003611"),
    ("/science/article/pii/s1530891x26000224", "S1530891X26000224"),            # ISSN có số kiểm X, chữ thường
    ("10.1016/S0140-6736(24)01234-5", "S0140673624012345"),                       # hậu tố DOI cũ
    ("/retrieve/pii/S0022522424003611", ""),                                      # ISSN 0022-5224: sai số kiểm ⇒ không đoán
    ("/retrieve/pii/S00225223240036112", ""),                                     # dài hơn PII ⇒ không cắt giữa chuỗi
    ("/doi/10.1016/j.jtcvs.2024.02.026", ""),
    ("", ""),
])
def test_pii_elsevier(chuoi, mong):
    assert L.pii_elsevier(chuoi) == mong


# ───────────────────────── chuẩn hoá: ca đã đo ─────────────────────────

@pytest.mark.parametrize("pmid, doi, url_hoi, url_luu", ELSEVIER_DA_DO)
def test_elsevier_trang_hiep_hoi_ve_dung_url_sciencedirect_da_luu(pmid, doi, url_hoi, url_luu):
    assert _pham_vi(url_hoi, doi) != P.PV_DUOC or L.tim_nxb(L.urlparse(url_hoi).hostname, CH)[0] is None, \
        f"{pmid}: tiền đề — trang hiệp hội bị --kiem từ chối / linkinghub không có cấu hình trang (toan-van trả 3)"
    moi, ly, nhac = _chuan(url_hoi, doi)
    assert moi == url_luu and "ScienceDirect" in ly and not nhac, (pmid, moi, ly)
    assert L.tim_nxb(L.urlparse(moi).hostname, CH)[0] == "sciencedirect"
    assert _pham_vi(moi, doi) == P.PV_DUOC, f"{pmid}: URL chuẩn hoá phải qua phép kiểm phạm vi thật"


@pytest.mark.parametrize("url_hoi, pii", ELSEVIER_HOI_KHAC)
def test_elsevier_bon_mien_hiep_hoi_con_lai(url_hoi, pii):
    moi, ly, _ = _chuan(url_hoi, "10.1016/j.jstrokecerebrovasdis.2024.107600")
    assert moi == L.URL_SCIENCEDIRECT.format(pii=pii) and ly


@pytest.mark.parametrize("pmid, doi, url_phieu, url_luu", WILEY_DA_DO)
def test_wiley_pericles_ve_dung_onlinelibrary_da_luu(pmid, doi, url_phieu, url_luu):
    assert _pham_vi(url_phieu, doi) == P.PV_NGOAI_MIEN, f"{pmid}: tiền đề — pericles-prod ngoài miền Wiley"
    moi, ly, nhac = _chuan(url_phieu, doi)
    assert moi == url_luu and "Wiley" in ly and not nhac, (pmid, moi)
    assert L.tim_nxb(L.urlparse(moi).hostname, CH)[0] == "wiley" and _pham_vi(moi, doi) == P.PV_DUOC


def test_wiley_pericles_giu_duong_dan_va_truy_van():
    moi, _, _ = _chuan("http://dom-pubs.pericles-prod.literatumonline.com/doi/full/10.1111/dom.15724?af=R", "10.1111/dom.15724")
    assert moi == "https://dom-pubs.onlinelibrary.wiley.com/doi/full/10.1111/dom.15724?af=R"
    moi, _, _ = _chuan("https://pericles-prod.literatumonline.com/doi/10.1002/x.1", "10.1002/x.1")
    assert moi == "https://onlinelibrary.wiley.com/doi/10.1002/x.1"


# ───────────────────────── chuẩn hoá: không được đổi ─────────────────────────

@pytest.mark.parametrize("url, doi, vi_sao", [
    ("https://www.ajkd.org/article/S0272-6386(25)00039-3/fulltext", "10.1053/j.ajkd.2024.10.013",
     "miền hiệp hội Elsevier ĐÃ có cấu hình làn đã kiểm (elsevier_hoi)"),
    ("https://www.sciencedirect.com/science/article/pii/S0022522324003611", "10.1016/j.jtcvs.2024.02.026", "đã ở ScienceDirect"),
    ("https://www.jtcvs.org/article/S0022-5223(24)00361-1/fulltext", "10.1097/JU.0000000000004321", "DOI không phải Elsevier"),
    ("https://www.jtcvs.org/article/S0022-5223(24)00361-1/fulltext", "", "thiếu DOI — không xác định được NXB"),
    ("https://www.jtcvs.org/article/S0022-5224(24)00361-1/fulltext", "10.1016/j.jtcvs.2024.02.026", "ISSN sai số kiểm"),
    ("https://dom-pubs.pericles-prod.literatumonline.com/doi/10.1080/x.1", "10.1080/x.1", "pericles nhưng DOI không phải Wiley"),
    ("https://journals.lww.com/a/b", "10.1097/JU.0000000000004321", "NXB khác"),
])
def test_khong_doi_khi_khong_du_dieu_kien(url, doi, vi_sao):
    moi, ly, _ = _chuan(url, doi)
    assert (moi, ly) == (url, ""), vi_sao


def test_thieu_bo_dieu_khoan_thi_giu_nguyen():
    assert L.chuan_hoa_url(ELSEVIER_DA_DO[0][2], ELSEVIER_DA_DO[0][1], dtv=None, cau_hinh=CH) == (ELSEVIER_DA_DO[0][2], "", "")
    assert L.chuan_hoa_url(ELSEVIER_DA_DO[0][2], ELSEVIER_DA_DO[0][1], dtv=object(), cau_hinh=CH)[1] == ""


def test_elsevier_doi_org_doi_kieu_cu_co_pii_ve_sciencedirect():
    moi, ly, _ = _chuan("https://doi.org/10.1016/S0140-6736(24)01234-5", "10.1016/S0140-6736(24)01234-5")
    assert moi == "https://www.sciencedirect.com/science/article/pii/S0140673624012345" and ly


def test_elsevier_doi_org_chua_co_pii_thi_nhac_doc_href_khong_doan():
    url = "https://doi.org/10.1016/j.jtcvs.2024.02.026"
    moi, ly, nhac = _chuan(url, "10.1016/j.jtcvs.2024.02.026")
    assert moi == url and ly == ""
    assert "location.href" in nhac and "Cloudflare" in nhac and "toan-van --url <href> --doi 10.1016/j.jtcvs.2024.02.026" in nhac


# ───────────────────────── toan-van · nhan ─────────────────────────

class _PhienPhamViThat:
    """Phiên giả mà `kiem` dùng phép kiểm phạm vi THẬT — đúng như `--kiem` trên phiên có uỷ quyền Elsevier + Wiley."""

    def __init__(self):
        self.url_kiem: list[str] = []
        self.goi_main: list[list[str]] = []

    def ket_noi_may(self, pmid):
        return True, "kết nối máy không cho toàn văn (giả)"

    def kiem(self, pmid, url, doi="", **_):
        self.url_kiem.append(url)
        loai = _pham_vi(url, doi)
        return (0, "được") if loai == P.PV_DUOC else (3, f"từ chối: {loai}")

    def phien_mo(self):
        return {"ma": "20261216-1"}

    def main(self, argv):
        self.goi_main.append(argv)
        return 0


@pytest.mark.parametrize("pmid, doi, url_hoi, url_luu", ELSEVIER_DA_DO + WILEY_DA_DO)
def test_toan_van_chuan_hoa_truoc_kiem_va_in_url_moi(capsys, pmid, doi, url_hoi, url_luu):
    ph = _PhienPhamViThat()
    assert L.lenh_toan_van(pmid, url_hoi, doi, None, 0, phien=ph, cau_hinh=CH, dtv=DTV) == L.MA_OK
    ra = capsys.readouterr().out
    assert ph.url_kiem == [url_luu], "--kiem phải xét URL đã chuẩn hoá, không xét trang hiệp hội/pericles"
    assert f"↪ {pmid}: URL chuẩn hoá {url_luu}" in ra and "Mở URL NÀY trong Chrome" in ra
    assert f'await window.__ebmTai("20261216-1", "{pmid}", "{url_luu}"' in ra
    assert f"lan_chrome.py nhan --pmid {pmid} --url {json.dumps(url_luu)}" in ra


def test_toan_van_khong_chuan_hoa_thi_bi_tu_choi_dung_nhu_su_co(capsys, monkeypatch):
    """Tái hiện sự cố 16/12: không có bước chuẩn hoá ⇒ trang hiệp hội bị --kiem chặn (mã 3)."""
    monkeypatch.setattr(L, "chuan_hoa_url", lambda url, doi, **k: (url, "", ""))
    pmid, doi, url_hoi, _ = ELSEVIER_DA_DO[0]
    assert L.lenh_toan_van(pmid, url_hoi, doi, None, 0, phien=_PhienPhamViThat(), cau_hinh=CH, dtv=DTV) == L.MA_TU_CHOI


def test_toan_van_cau_hinh_tay_khong_doi_url(capsys):
    ph = _PhienPhamViThat()
    pmid, doi, url_hoi, _ = ELSEVIER_DA_DO[0]
    L.lenh_toan_van(pmid, url_hoi, doi, '{"chon": "article", "min": 12000}', 0, phien=ph, cau_hinh=CH, dtv=DTV)
    assert ph.url_kiem == [url_hoi] and "↪" not in capsys.readouterr().out


def test_toan_van_elsevier_chua_pii_in_loi_nhac(capsys):
    ph = _PhienPhamViThat()
    url = "https://doi.org/10.1016/j.jtcvs.2024.02.026"
    assert L.lenh_toan_van("38878052", url, "10.1016/j.jtcvs.2024.02.026", None, 0, phien=ph, cau_hinh=CH, dtv=DTV) == L.MA_TU_CHOI
    ra = capsys.readouterr().out
    assert "⚠ 38878052:" in ra and "location.href" in ra and "__ebmTai" not in ra


def test_nhan_dung_cung_url_chuan_hoa(tmp_path):
    pmid, doi, url_hoi, url_luu = ELSEVIER_DA_DO[1]
    (tmp_path / f"PMID-{pmid}_phien.html").write_text("x", encoding="utf-8")
    ph = _PhienPhamViThat()
    assert L.lenh_nhan(pmid, url_hoi, doi, tmp_path, phien=ph, dtv=DTV, cau_hinh=CH) == 0
    assert ph.goi_main[0][ph.goi_main[0].index("--url") + 1] == url_luu


# ───────────────────────── hàng chờ ─────────────────────────

def _phieu(*bai: tuple[str, str]) -> str:
    return "\n".join(f"| {i} | PMID {p} | ✗ chưa đọc toàn văn (trinh_duyet) | Làn Chrome có uỷ quyền: mở {u} trong Chrome hồ sơ "
                     f"«Dr» (miền {L.urlparse(u).hostname}) |" for i, (p, u) in enumerate(bai, 1)) + "\n"


def test_dung_hang_cho_chuan_hoa_url_mien_va_giu_url_goc():
    pm_e, doi_e, _, sd = ELSEVIER_DA_DO[0]
    pm_w, doi_w, peri, wiley = WILEY_DA_DO[0]
    lh = "https://linkinghub.elsevier.com/retrieve/pii/S0022522324003611"
    ds = {x["pmid"]: x for x in L.dung_hang_cho([_phieu((pm_e, lh), (pm_w, peri))], set(), set(), {}, {pm_e: doi_e, pm_w: doi_w},
                                                chuan_hoa=L._ham_chuan_hoa(DTV, CH))}
    assert (ds[pm_e]["url"], ds[pm_e]["mien"], ds[pm_e]["url_goc"]) == (sd, "www.sciencedirect.com", lh)
    assert (ds[pm_w]["url"], ds[pm_w]["mien"], ds[pm_w]["url_goc"]) == (wiley, "dom-pubs.onlinelibrary.wiley.com", peri)
    khong = L.dung_hang_cho([_phieu((pm_w, peri))], set(), set(), {}, {pm_w: doi_w})
    assert khong[0]["url"] == peri and "url_goc" not in khong[0], "không truyền chuan_hoa ⇒ như cũ"


def test_dung_hang_cho_khoang_trong_chuan_hoa_va_nhac():
    hc = {"toan_van": {"do_duoc": True}, "phieu": [{"chu_de": "A_20261216", "khoang_trong": [{"ung_vien": [
        {"pmid": "40000001", "doi": "10.1016/S0140-6736(24)01234-5", "toan_van": "chua"},
        {"pmid": "38878052", "doi": "10.1016/j.jtcvs.2024.02.026", "toan_van": "chua"},
        {"pmid": "40000003", "doi": "10.1123/jpah.2025-0207", "toan_van": "chua"}]}]}]}
    ds = {x["pmid"]: x for x in L.dung_hang_cho_khoang_trong(hc, chuan_hoa=L._ham_chuan_hoa(DTV, CH))}
    assert ds["40000001"]["url"] == "https://www.sciencedirect.com/science/article/pii/S0140673624012345"
    assert ds["40000001"]["url_goc"] == "https://doi.org/10.1016/S0140-6736(24)01234-5"
    assert ds["38878052"]["url"] == "https://doi.org/10.1016/j.jtcvs.2024.02.026" and "location.href" in ds["38878052"]["nhac_url"]
    assert ds["40000003"]["url"] == "https://doi.org/10.1123/jpah.2025-0207" and not ({"url_goc", "nhac_url"} & set(ds["40000003"]))


def test_in_url_chuan_hoa(capsys):
    L.in_url_chuan_hoa([{"pmid": "1", "url": "https://a.org/x", "url_goc": "https://b.org/y"},
                        {"pmid": "2", "url": "https://doi.org/10.1016/j.x", "nhac_url": "nhắc"}, {"pmid": "3", "url": "u"}])
    ra = capsys.readouterr().out
    assert "↪ URL đã chuẩn hoá" in ra and "(1 bài)" in ra and "PMID 1: https://a.org/x  (gốc b.org)" in ra
    assert "⚠ 1 bài Elsevier chưa có PII" in ra and ": 2" in ra and "PMID 3" not in ra
    L.in_url_chuan_hoa([{"pmid": "3", "url": "u"}])
    assert capsys.readouterr().out == "", "không bài nào đổi ⇒ không in"


class _NapCoDoi:
    """`nap_endnote_chu_de._nap_doc_data` giả: một dashboard mang DOI của hai bài đo thật."""

    @staticmethod
    def _nap_doc_data():
        items = [{"pmid": p, "doi": d, "decision": "apply"} for p, d, _, _ in (ELSEVIER_DA_DO[0], WILEY_DA_DO[0])]
        return lambda f: {"items": items}


def test_lenh_hang_cho_that_in_url_chuan_hoa_va_nhom_theo_mien_moi(tmp_path, monkeypatch, capsys):
    goc = tmp_path / "EBM-Dashboards"
    kho = goc / "toan_van_oa"
    (goc / "derivatives").mkdir(parents=True)
    kho.mkdir()
    (goc / "WebDashboard_ViDu.html").write_text("<html></html>", encoding="utf-8")
    pm_e, _, _, sd = ELSEVIER_DA_DO[0]
    pm_w, _, peri, wiley = WILEY_DA_DO[0]
    lh = "https://linkinghub.elsevier.com/retrieve/pii/S0022522324003611"
    (goc / "derivatives" / "Vi-du_toan-van.md").write_text(_phieu((pm_e, lh), (pm_w, peri)), encoding="utf-8")
    # Fixture hợp lệ theo luật 13/12/2026 (làn Chrome là cửa cuối): hai bài đã hỏi PubMed/PMC + Unpaywall hôm nay, không có bản mở.
    hom_nay = date.today().isoformat()
    (kho / P.SO_PMC_DA_THU).write_text(f"{pm_e} {hom_nay}\n{pm_w} {hom_nay}\n", encoding="utf-8")
    (kho / P.SO_UPW_DA_THU).write_text(f"{pm_e} {hom_nay} khong_vi_tri_oa\n{pm_w} {hom_nay} khong_vi_tri_oa\n", encoding="utf-8")
    monkeypatch.setattr(DTV, "_khong_truy_cap", lambda k, h: {})
    monkeypatch.setattr(P, "KHO", kho)
    monkeypatch.setattr(P, "_nap_dtv", lambda: DTV)
    monkeypatch.setattr(P, "nxb_duoc_luu", lambda d, hom_nay=None: sorted(DUOC))
    mo_dun = {"phien_uy_quyen_chrome": P, "doc_toan_van_co_nguoi": DTV, "nap_endnote_chu_de": _NapCoDoi}
    monkeypatch.setattr(L, "_nap", lambda ten: mo_dun[ten])
    monkeypatch.setattr(L, "_hang_cho_khoang_trong", lambda da_co: ([], ""))
    ra = tmp_path / "hang-cho.json"
    assert L.lenh_hang_cho(None, ra) == L.MA_OK
    in_ra = capsys.readouterr().out
    dong = in_ra.splitlines()
    assert any(d.startswith("www.sciencedirect.com") and "sciencedirect" in d and d.rstrip().endswith("✓") for d in dong), in_ra
    assert any(d.startswith("dom-pubs.onlinelibrary.wiley.") and "wiley" in d and d.rstrip().endswith("✓") for d in dong), in_ra
    assert not any(d.startswith(("linkinghub.", "dom-pubs.pericles")) for d in dong), "không còn nhóm theo miền gốc"
    assert "↪ URL đã chuẩn hoá — mở ĐÚNG URL dưới, KHÔNG mở URL gốc (2 bài):" in in_ra
    assert f"PMID {pm_e}: {sd}" in in_ra and f"PMID {pm_w}: {wiley}" in in_ra
    bai = {x["pmid"]: x for x in json.loads(ra.read_text(encoding="utf-8"))}
    assert bai[pm_e]["url"] == sd and bai[pm_e]["url_goc"] == lh and bai[pm_e]["pham_vi"] == "✓"
    assert bai[pm_w]["url"] == wiley and bai[pm_w]["url_goc"] == peri and bai[pm_w]["pham_vi"] == "✓"


class _HcbGia:
    """`hang_cho_ban_noi_tiep` giả: trả nguyên hàng chờ ứng viên khoảng trống đã đánh dấu toàn văn."""

    def __init__(self, hc: dict):
        self.hc = hc

    def _tim(self):
        return self

    def _x(self):
        return self

    def goc_du_lieu(self, _):
        return "goc-gia"

    def doc_so_da_xem(self, _):
        return {}

    def thu_thap(self, _):
        return [], None, [], None

    def lap_hang_cho(self, *_):
        return self.hc

    def kho_toan_van(self, _):
        return set()

    def danh_dau_toan_van(self, hc, _):
        return hc


HC_KT = {"toan_van": {"do_duoc": True}, "phieu": [{"chu_de": "A_20261216", "khoang_trong": [{"ung_vien": [
    {"pmid": "40000001", "doi": "10.1016/S0140-6736(24)01234-5", "toan_van": "chua"},
    {"pmid": "38878052", "doi": "10.1016/j.jtcvs.2024.02.026", "toan_van": "chua"}]}]}]}


def test_hang_cho_khoang_trong_tu_dung_bo_chuan_hoa_khi_nguoi_goi_khong_truyen(monkeypatch):
    """`lenh_hang_cho` gọi `_hang_cho_khoang_trong(da_co)` KHÔNG truyền gì — hàm phải tự dựng CÙNG luật chuẩn hoá."""
    monkeypatch.setattr(L, "_nap", lambda ten: {"hang_cho_ban_noi_tiep": _HcbGia(HC_KT), "doc_toan_van_co_nguoi": DTV}[ten])
    kt, loi = L._hang_cho_khoang_trong(set())
    ds = {x["pmid"]: x for x in kt}
    assert loi == "" and ds["40000001"]["url"] == "https://www.sciencedirect.com/science/article/pii/S0140673624012345"
    assert ds["40000001"]["mien"] == "www.sciencedirect.com" and "nhac_url" in ds["38878052"]


def test_lenh_hang_cho_khoang_trong_in_url_chuan_hoa(tmp_path, monkeypatch, capsys):
    goc = tmp_path / "EBM-Dashboards"
    kho = goc / "toan_van_oa"
    (goc / "derivatives").mkdir(parents=True)
    kho.mkdir()
    hom_nay = date.today().isoformat()
    (kho / P.SO_PMC_DA_THU).write_text(f"40000001 {hom_nay}\n38878052 {hom_nay}\n", encoding="utf-8")
    (kho / P.SO_UPW_DA_THU).write_text(f"40000001 {hom_nay} khong_vi_tri_oa\n38878052 {hom_nay} khong_vi_tri_oa\n",
                                       encoding="utf-8")
    monkeypatch.setattr(DTV, "_khong_truy_cap", lambda k, h: {})
    monkeypatch.setattr(P, "KHO", kho)
    monkeypatch.setattr(P, "_nap_dtv", lambda: DTV)
    monkeypatch.setattr(P, "nxb_duoc_luu", lambda d, hom_nay=None: sorted(DUOC))
    mo_dun = {"phien_uy_quyen_chrome": P, "doc_toan_van_co_nguoi": DTV, "nap_endnote_chu_de": _NapCoDoi,
              "hang_cho_ban_noi_tiep": _HcbGia(HC_KT)}
    monkeypatch.setattr(L, "_nap", lambda ten: mo_dun[ten])
    assert L.lenh_hang_cho(None, None, True) == L.MA_OK
    in_ra = capsys.readouterr().out
    assert "↪ URL đã chuẩn hoá — mở ĐÚNG URL dưới, KHÔNG mở URL gốc (1 bài):" in in_ra, in_ra
    assert "PMID 40000001: https://www.sciencedirect.com/science/article/pii/S0140673624012345  (gốc doi.org)" in in_ra
    assert "⚠ 1 bài Elsevier chưa có PII trong URL" in in_ra and ": 38878052" in in_ra
