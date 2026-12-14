#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Điều khoản NXB cho 35 ứng viên khoảng trống bị chặn ở làn Chrome (14/12/2026).

Đo trên master df2ef7d5: `lan_chrome.py hang-cho --khoang-trong` có 183 bài, trong đó nhóm «NXB chưa có trong bảng điều khoản» 26 bài
và «chưa có DOI» 9 bài: không chạy làn được mà cũng không có quyết định. Đọc điều khoản từng NXB (trình duyệt tích hợp, NXB thật tra
bằng Crossref works / doi.org API) ⇒ ba loại quyết định: (1) tạp chí nay thuộc NXB ĐÃ có trong bảng (Annals ATS → OUP; IOS Press,
Community Dent Health → Sage; Recenti Prog Med → Il Pensiero); (2) giấy phép mở cấp NXB (AME, PAGEPress, SciELO, Kare) hoặc «cấm»
(11 NXB); (3) chưa rõ — đã thử mà không kết luận được (RSC chặn bot; BJHM — câu khai không phủ bài). Bài không DOI: tên tạp chí NLM.

Khoá:
  • tiền tố mới thuộc đúng NXB; `doi_tru` loại BJHM khỏi Mark Allen theo DOI nhưng miền của Mark Allen vẫn khớp; 10.1922 chỉ nhánh cdh_;
  • mục «cấm» mới đủ trường, đọc 14/12/2026, trích ≤ 15 từ; KHÔNG mục nào có uỷ quyền tự ghi;
  • giấy phép mở mới: đúng miền + đường dẫn của riêng tạp chí; IMR Press loại /journal/BJHM/; `doi` chỉ NHẬN DIỆN — trang khác phần
    miền đã khai vẫn bị từ chối;
  • tên tạp chí: chuẩn hoá dấu/chữ hoa, cụm từ TRỌN trong chuỗi nguồn dashboard; DOI luôn thắng; mọi ánh xạ trỏ khoá có thật;
  • NXB chưa rõ ⇒ mã phạm vi riêng kèm lý do, xét TRƯỚC «thiếu URL»;
  • bảng khoảng trống: không DOI ⇒ tra tên tạp chí; «cấm» chưa uỷ quyền ⇒ «✗ cấm AI — bác sĩ tự đọc»; chưa rõ ⇒ «✗ chưa rõ điều
    khoản — lý do»; hàng chờ mang `tap_chi`; dashboard lấy tên tạp chí từ `source` CHỈ cho bài không DOI;
  • CLI `--kiem … --tap-chi` chuyển tên tạp chí; doctrine §2septies khớp bảng.
Ngoại tuyến.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_dieu_khoan_nxb_khoang_trong_20261214.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
DOCTRINE = TOOLS.parent / ".claude" / "agents" / "_CONNECTOR-CHUNG-CU.md"


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


DTV = _nap("_dtv_kt_20261214", "doc_toan_van_co_nguoi.py")
P = _nap("_puq_kt_20261214", "phien_uy_quyen_chrome.py")
L = _nap("_lan_kt_20261214", "lan_chrome.py")
GOM = _nap("_gom_kt_20261214", "gom_toan_van_dashboard.py")

OUP, SAGE, PENSIERO, BMJ = "Oxford University Press", "SAGE Publishing", "Il Pensiero Scientifico Editore", "BMJ Publishing Group"
MAG = "Mark Allen Group (British Journal of Nursing)"
HQO = "Health Quality Ontario (Ont Health Technol Assess Ser)"
ASIPP, PAGE = "ASIPP (Pain Physician)", "PAGEPress (Arch Ital Urol Androl)"
RSC, BJHM = "Royal Society of Chemistry (RSC)", "British Journal of Hospital Medicine (BJHM)"
CAM_MOI = (MAG, "Romanian Society for Ultrasonography in Medicine and Biology (Med Ultrason)", "Human Kinetics",
           "Japan Endocrine Society (Endocr J — J-STAGE)", "Japanese Society of Allergology (Arerugi — J-STAGE)",
           "China Journal of Chinese Materia Medica (CNKI)", "Aerzteverlag medinfo AG (Praxis)", HQO,
           "Società Italiana di Nefrologia (G Ital Nefrol)", "Revue Médicale de Liège (Université de Liège)",
           "InnoVision Professional Media (Altern Ther Health Med)")
MO_MOI = ("AME Publishing Company (Ann Palliat Med)", PAGE, "IBEPEGE (Arq Gastroenterol — SciELO)",
          "Kare Publishing (Ulus Travma Acil Cerrahi Derg)", "Kare Publishing (Ulus Travma Acil Cerrahi Derg — bản journalagent.com)")


# ───────────────────────── tiền tố DOI → NXB ─────────────────────────

@pytest.mark.parametrize("doi, url, ky_vong", [
    ("10.1513/AnnalsATS.201907-528OC", "", OUP),
    ("10.3233/BMR-220045", "", SAGE),
    ("10.1922/CDH_00109Bhadauria06", "", SAGE),
    ("10.1922/khac.1", "", None),                       # chủ tiền tố 10.1922 là Riset Publishing — chỉ nhánh cdh_
    ("10.1701/2681.27453", "", PENSIERO),
    ("", "https://www.recentiprogressi.it/archivio/2681/articoli/27453/", PENSIERO),
    ("10.12968/bjon.2024.33.5.256", "", MAG),
    ("10.12968/hmed.2024.0716", "", None),                # BJHM rời Mark Allen — `doi_tru`
    ("10.12968/hmed.2024.0716", "https://www.magonlinelibrary.com/doi/10.12968/hmed.2024.0716", MAG),  # miền NXB vẫn khớp
    ("10.11152/mu-4334", "", "Romanian Society for Ultrasonography in Medicine and Biology (Med Ultrason)"),
    ("10.1123/jpah.2025-0207", "", "Human Kinetics"),
    ("10.1507/endocrj.EJ20-0808", "", "Japan Endocrine Society (Endocr J — J-STAGE)"),
    ("", "https://www.jstage.jst.go.jp/article/endocrj/68/7/68_EJ20-0808/_article", None),  # nền tảng dùng chung: không khai miền
    ("10.15036/arerugi.74.290", "", "Japanese Society of Allergology (Arerugi — J-STAGE)"),
    ("10.19540/j.cnki.cjcmm.20200720.501", "", "China Journal of Chinese Materia Medica (CNKI)"),
    ("10.23785/PRAXIS.2025.02.003", "", "Aerzteverlag medinfo AG (Praxis)"),
    ("10.1039/d6fo00286b", "", None),                     # RSC chưa rõ — KHÔNG vào bảng «cấm»
])
def test_tien_to_moi_dung_nxb(doi, url, ky_vong) -> None:
    assert DTV.nxb_cua(doi=doi, url=url)[0] == ky_vong


def test_muc_cam_moi_du_truong_va_khong_tu_uy_quyen(tmp_path) -> None:
    tep_rong = tmp_path / "uy-quyen.json"
    tep_rong.write_text('{"muc": []}', encoding="utf-8")
    for ten in CAM_MOI:
        m = DTV.DIEU_KHOAN_NXB[ten]
        assert m["ket_luan"] == "cam" and m["doc_luc"] == "2026-12-14" and m["nguon"].startswith("https://"), ten
        assert 0 < len(m["trich"].split()) <= 15, f"{ten}: trích tối đa 15 từ"
        assert m["loai_nguon"] and m["duong_hop_le"], ten
        assert DTV.uy_quyen_bac_si(ten, tep=tep_rong) is None, "uỷ quyền chỉ từ lời bác sĩ — không mục nào tự có"
    for ten in ("Japan Endocrine Society (Endocr J — J-STAGE)", "Japanese Society of Allergology (Arerugi — J-STAGE)", HQO):
        assert DTV.DIEU_KHOAN_NXB[ten]["mien"] == (), f"{ten}: miền dùng chung/chưa đọc ⇒ không khai"


# ───────────────────────── giấy phép mở cấp NXB ─────────────────────────

def test_muc_giay_phep_mo_moi_du_truong() -> None:
    for ten in MO_MOI:
        m = DTV.GIAY_PHEP_MO_CAP_NXB[ten]
        assert m["doc_luc"] == "2026-12-14" and m["nguon"].startswith("https://"), ten
        assert 0 < len(m["trich"].split()) <= 15, ten
        assert m["giay_phep"] and all(GOM.la_giay_phep_mo(x) for x in m["giay_phep"]), ten
        assert ten not in DTV.DIEU_KHOAN_NXB and ten not in DTV.TDM_CHO_PHEP_LUU, ten


@pytest.mark.parametrize("url, ky_vong", [
    ("https://www.imrpress.com/journal/BJHM/86/7/10.12968/hmed.2024.0716", None),   # IMR Press loại BJHM
    ("https://www.imrpress.com/journal/bjhm/86/7/x", None),                          # so chữ thường
    ("https://www.imrpress.com/journal/RCM/26/1/10.31083/x", "IMR Press"),
    ("https://www.pagepressjournals.org/aiua/article/view/12066", PAGE),
    ("https://www.pagepressjournals.org/vl/article/view/1", None),                  # tạp chí khác cùng miền
    ("https://www.scielo.br/j/ag/a/xyz/", "IBEPEGE (Arq Gastroenterol — SciELO)"),
    ("https://www.scielo.br/j/rbme/a/xyz/", None),
    ("https://www.journalagent.com/travma/pdfs/UTD-05995-RESEARCH_ARTICLE-LIN.pdf",
     "Kare Publishing (Ulus Travma Acil Cerrahi Derg — bản journalagent.com)"),
    ("https://www.journalagent.com/khac/pdfs/x.pdf", None),
    ("https://www.tjtes.org/jvi.aspx?pdir=travma&plng=eng&un=UTD-05995", "Kare Publishing (Ulus Travma Acil Cerrahi Derg)"),
    ("https://apm.amegroups.org/article/view/78289/html", "AME Publishing Company (Ann Palliat Med)"),
    ("https://jtd.amegroups.org/article/view/1/html", None),                          # tạp chí AME khác — không suy rộng
])
def test_giay_phep_mo_dung_phan_mien(url, ky_vong) -> None:
    assert DTV.giay_phep_mo_cap_nxb(url)[0] == ky_vong


@pytest.mark.parametrize("doi, ky_vong", [
    ("10.4081/aiua.2024.12066", PAGE), ("10.4081/vl.2024.1", None),
    ("10.1590/S0004-2803.24612023-154", "IBEPEGE (Arq Gastroenterol — SciELO)"), ("10.1590/1234", None),
    ("10.5505/tjtes.2015.05995", "Kare Publishing (Ulus Travma Acil Cerrahi Derg)"),
    ("10.21037/apm-21-1564", "AME Publishing Company (Ann Palliat Med)"), ("10.21037/jtd-1", None),
    ("10.26355/eurrev_202306_32620", "Verduci Editore (Eur Rev Med Pharmacol Sci)"),
    ("", None),
])
def test_doi_chi_nhan_dien_giay_phep_mo(doi, ky_vong) -> None:
    assert DTV.nxb_giay_phep_mo_theo_doi(doi)[0] == ky_vong


# ───────────────────────── tên tạp chí · chưa rõ ─────────────────────────

@pytest.mark.parametrize("tap_chi, ky_vong", [
    ("BMJ Clin Evid", BMJ), ("bmj clin evid", BMJ), ("Pain Physician", ASIPP),
    ("Ont Health Technol Assess Ser", HQO),
    ("Ontario Health (Quality). Ont Health Technol Assess Ser. 2021", HQO),   # trường `source` của dashboard
    ("Rev Med Liège", "Revue Médicale de Liège (Université de Liège)"),         # bỏ dấu
    ("Rev Med Liege", "Revue Médicale de Liège (Université de Liège)"),
    ("Pain Physicians Today", None),                                             # không phải cụm từ trọn
    ("Altern Ther", None), ("", None), ("Lancet", None),
])
def test_nxb_theo_tap_chi(tap_chi, ky_vong) -> None:
    assert DTV.nxb_theo_tap_chi(tap_chi)[0] == ky_vong


def test_anh_xa_tap_chi_tro_khoa_co_that() -> None:
    bang = set(DTV.DIEU_KHOAN_NXB) | set(DTV.TDM_CHO_PHEP_LUU) | set(DTV.GIAY_PHEP_MO_CAP_NXB)
    for khoa, m in DTV.NXB_THEO_TAP_CHI.items():
        assert m["nxb"] in bang, f"{khoa} trỏ NXB không có trong bảng nào"
        assert len(m["can_cu"]) >= 20, f"{khoa}: ánh xạ phải kèm căn cứ"


def test_nxb_chua_ro() -> None:
    assert DTV.nxb_chua_ro(doi="10.1039/d6fo00286b")[0] == RSC
    assert DTV.nxb_chua_ro(doi="10.12968/hmed.2024.0716")[0] == BJHM
    assert DTV.nxb_chua_ro(doi="10.12968/bjon.2024.1")[0] is None
    for ten, d in DTV.NXB_CHUA_RO.items():
        assert d["thu_luc"] == "2026-12-14" and d["da_thu"] and len(d["ly_do"]) >= 20, ten
        assert ten not in DTV.DIEU_KHOAN_NXB and ten not in DTV.GIAY_PHEP_MO_CAP_NXB, ten


# ───────────────────────── phiên lưu bản sao ─────────────────────────

def test_nxb_cua_lan_ten_tap_chi_chi_khi_khong_doi() -> None:
    ten, mien, la_tdm = P.nxb_cua_lan(DTV, "", "", tap_chi="BMJ Clin Evid")
    assert (ten, la_tdm) == (BMJ, False) and "bmj.com" in mien
    assert P.nxb_cua_lan(DTV, "", "", tap_chi="Pain Physician")[::2] == (ASIPP, True)
    assert P.nxb_cua_lan(DTV, "10.9999/x", "", tap_chi="BMJ Clin Evid")[0] is None, "DOI luôn thắng tên tạp chí"
    assert P.nxb_cua_lan(DTV, "10.4081/aiua.2024.12066", "https://doi.org/10.4081/aiua.2024.12066")[::2] == (PAGE, True)


def test_pham_vi_trang_giay_phep_mo_nhan_dien_theo_doi_doi_dung_phan_mien() -> None:
    duoc = set(P.nxb_duoc_luu(DTV))
    doi = "10.4081/aiua.2024.12066"
    assert P.pham_vi_trang("https://www.pagepressjournals.org/aiua/article/view/12066", doi, dtv=DTV, duoc=duoc)[0] == P.PV_DUOC
    assert P.pham_vi_trang("https://www.pagepressjournals.org/vl/article/view/1", doi, dtv=DTV, duoc=duoc)[0] == P.PV_NGOAI_MIEN
    assert P.pham_vi_trang("https://doi.org/" + doi, doi, dtv=DTV, duoc=duoc)[0] == P.PV_NGOAI_MIEN


def test_pham_vi_trang_chua_ro_truoc_thieu_url() -> None:
    loai, ly, ten, _ = P.pham_vi_trang("", "10.1039/d6fo00286b", dtv=DTV, duoc=set())
    assert (loai, ten) == (P.PV_CHUA_RO, RSC) and "403" in ly
    loai, ly, ten, _ = P.pham_vi_trang("https://www.imrpress.com/journal/BJHM/86/7/10.12968/hmed.2024.0716",
                                       "10.12968/hmed.2024.0716", dtv=DTV, duoc=set(P.nxb_duoc_luu(DTV)))
    assert (loai, ten) == (P.PV_CHUA_RO, BJHM), "trang BJHM trên imrpress.com không hưởng giấy phép mở của IMR Press"
    assert P.NHAN_PHAM_VI[P.PV_CHUA_RO].startswith("✗"), "loại mới phải có nhãn ✗"


def test_pham_vi_trang_ten_tap_chi() -> None:
    url_pmc = "https://pmc.ncbi.nlm.nih.gov/articles/PMC3275153/"
    assert P.pham_vi_trang(url_pmc, "", dtv=DTV, duoc={BMJ}, tap_chi="BMJ Clin Evid")[0] == P.PV_DUOC
    assert P.pham_vi_trang(url_pmc, "", dtv=DTV, duoc=set(), tap_chi="BMJ Clin Evid")[0] == P.PV_NGOAI_PHAM_VI
    assert P.pham_vi_trang(url_pmc, "", dtv=DTV, duoc={BMJ})[0] == P.PV_CHUA_KIEM, "không tên tạp chí ⇒ như trước"
    url_epmc = "https://europepmc.org/article/MED/34055111"
    assert P.pham_vi_trang(url_epmc, "", dtv=DTV, duoc=set(), tap_chi="Ont Health Technol Assess Ser")[:3:2] == \
        (P.PV_NGOAI_PHAM_VI, HQO)


def test_cli_kiem_chuyen_ten_tap_chi(monkeypatch) -> None:
    goi: list[dict] = []
    monkeypatch.setattr(P, "kiem", lambda *a, **k: (goi.append(k), (3, "thử"))[1])
    assert P.main(["--kiem", "39329005", "--url", "https://europepmc.org/x", "--tap-chi", "Ont Health Technol Assess Ser"]) == 3
    assert P.main(["--kiem", "39329005", "--url", "https://europepmc.org/x"]) == 3
    assert goi == [{"tap_chi": "Ont Health Technol Assess Ser"}, {}]


# ───────────────────────── bảng hàng chờ làn Chrome ─────────────────────────

def _kt():
    return [
        {"pmid": "1", "doi": "", "url": "https://pubmed.ncbi.nlm.nih.gov/1/", "tap_chi": "Pain Physician", "chu_de": "A"},
        {"pmid": "2", "doi": "", "url": "https://pubmed.ncbi.nlm.nih.gov/2/", "tap_chi": "Ont Health Technol Assess Ser",
         "chu_de": "A"},
        {"pmid": "3", "doi": "", "url": "https://pubmed.ncbi.nlm.nih.gov/3/", "tap_chi": "Tap Chi La", "chu_de": "B"},
        {"pmid": "4", "doi": "10.1039/d6fo00286b", "url": "https://doi.org/10.1039/d6fo00286b", "chu_de": "B"},
        {"pmid": "5", "doi": "10.12968/bjon.2024.33.5.256", "url": "https://doi.org/10.12968/bjon.2024.33.5.256", "chu_de": "C"},
        {"pmid": "6", "doi": "10.9999/khac.6", "url": "https://doi.org/10.9999/khac.6", "chu_de": "C"},
        {"pmid": "7", "doi": "10.4081/aiua.2024.12066", "url": "https://doi.org/10.4081/aiua.2024.12066", "chu_de": "C"},
    ]


def test_nhom_khoang_trong_quyet_dinh_moi_bai() -> None:
    kt = _kt()
    nhom = L.nhom_khoang_trong_theo_nxb(kt, P, DTV, {ASIPP, PAGE})
    theo = {n: (len(ds), pv) for n, ds, pv in nhom}
    assert theo[ASIPP] == (1, "✓"), "không DOI ⇒ NXB theo tên tạp chí"
    assert theo[PAGE] == (1, "✓"), "giấy phép mở nhận diện theo DOI"
    assert theo[HQO] == (1, "✗ cấm AI — bác sĩ tự đọc"), "NXB «cấm» chưa uỷ quyền ⇒ bác sĩ tự đọc (như AUA)"
    assert theo[MAG] == (1, "✗ cấm AI — bác sĩ tự đọc")
    assert theo[RSC][0] == 1 and theo[RSC][1].startswith("✗ chưa rõ điều khoản — ") and "403" in theo[RSC][1]
    assert theo[L.NHOM_KHONG_DOI][0] == 1, "tên tạp chí lạ ⇒ vẫn nhóm «chưa có DOI», không đoán"
    assert theo[L.NHOM_CHUA_KHAI] == (1, "✗ chưa kiểm điều khoản")
    assert sum(len(ds) for _, ds, _ in nhom) == len(kt), "không bài nào rơi khỏi bảng"
    assert [x for x in kt if x["pmid"] == "4"][0]["nxb_chua_ro"] == RSC and [x for x in kt if x["pmid"] == "4"][0]["nxb"] == ""


def test_hang_cho_khoang_trong_mang_ten_tap_chi() -> None:
    hc = {"toan_van": {"do_duoc": True}, "phieu": [{"chu_de": "X", "khoang_trong": [{"ung_vien": [
        {"pmid": "37847915", "toan_van": "chua", "tap_chi": "Pain Physician", "doi": ""},
        {"pmid": "31726017", "toan_van": "chua", "tap_chi": "Ann Am Thorac Soc", "doi": "10.1513/AnnalsATS.201907-528OC"}]}]}]}
    ra = {x["pmid"]: x for x in L.dung_hang_cho_khoang_trong(hc)}
    assert ra["37847915"]["tap_chi"] == "Pain Physician" and ra["31726017"]["tap_chi"] == "Ann Am Thorac Soc"


def test_dashboard_ten_tap_chi_tu_source_chi_cho_bai_khong_doi() -> None:
    items = {"items": [
        {"pmid": "34055111", "decision": "consider", "source": "Ontario Health (Quality). Ont Health Technol Assess Ser. 2021"},
        {"pmid": "12345678", "decision": "apply", "doi": "10.1016/j.x", "source": "Lancet. 2020"}]}
    tap_chi: dict[str, str] = {}
    L._uu_tien_va_doi([Path("gia.html")], lambda _f: items, tap_chi)
    assert tap_chi["34055111"].startswith("Ontario Health")
    phieu = ("| # | Trích dẫn | Toàn văn | Giải pháp |\n"
             "| 1 | PMID 34055111 | ✗ chưa có | Làn Chrome có uỷ quyền: mở https://europepmc.org/article/MED/34055111 trong Chrome |\n"
             "| 2 | PMID 12345678 | ✗ chưa có | Làn Chrome có uỷ quyền: mở https://doi.org/10.1016/j.x trong Chrome |\n")
    tap_chi["12345678"] = "Lancet. 2020"   # dù có tên nguồn, bài CÓ DOI không mang tên tạp chí
    ds = {x["pmid"]: x for x in L.dung_hang_cho([phieu], set(), set(), {}, {"12345678": "10.1016/j.x"}, tap_chi)}
    assert set(ds) == {"34055111", "12345678"}
    assert ds["34055111"]["tap_chi"].startswith("Ontario Health")
    assert "tap_chi" not in ds["12345678"], "bài có DOI không mang tên tạp chí (DOI luôn thắng)"
    assert "tap_chi" not in {k for x in L.dung_hang_cho([phieu], set(), set(), {}, {}) for k in x}, "không truyền ⇒ như cũ"


def test_doctrine_khop_bang() -> None:
    assert DTV.lech_doctrine(DOCTRINE.read_text(encoding="utf-8")) == []
    van = DOCTRINE.read_text(encoding="utf-8")
    for chu in ("`NXB_THEO_TAP_CHI`", "`NXB_CHUA_RO`", "`tru_duong_dan`", "`10.1513/`", "`10.12968/hmed.`", "--tap-chi"):
        assert chu in van, chu
