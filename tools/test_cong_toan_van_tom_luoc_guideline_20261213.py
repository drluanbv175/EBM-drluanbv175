# -*- coding: utf-8 -*-
"""Cổng nội dung toàn văn nhận TÓM LƯỢC GUIDELINE có căn cứ metadata (13/12/2026 —
`audit/nhat-ky/2026-12-13-cong-toan-van-loai-nham-tom-luoc-guideline.md`).

Ca thật: làn Chrome từ chối PMID 39903866 ba lượt (14/11 · 20/11 · 13/12) — Annals «…Synopsis of the 2024 VA/DoD Clinical
Practice Guidelines», PubMed ghi «Journal Article; Practice Guideline» — với «3570 từ thân bài, 2 nhóm đề mục IMRaD, 5 mục».
Thân bài là toàn văn thật nhưng đề mục theo chủ đề khuyến cáo (không IMRaD) và chỉ 5 mục (luật bài không IMRaD đòi ≥ 8).

Ngoại lệ CHỈ mở bằng metadata thật (PubMed publication type, hoặc tiêu đề PubMed mang dấu thể loại) và có sàn riêng (≥ 2500 từ
thân bài + ≥ 3 mục nội dung); tường phí, trang giới thiệu kho, trang chỉ có tóm tắt vẫn bị từ chối. Mọi fixture là HTML TỔNG HỢP
cùng cấu trúc đề mục với trang thật (không chép nội dung bài có bản quyền); mạng giả hoàn toàn. Mỗi fixture cô lập ĐÚNG MỘT lớp
phòng thủ để kiểm đột biến làm đỏ đúng test của lớp đó.
"""
from __future__ import annotations

import importlib.util
import json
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


g = _nap("tools/gom_toan_van_dashboard.py", "_gom_tlg1213")
vd = _nap("sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py", "_vd_tlg1213")
dtv = _nap("tools/doc_toan_van_co_nguoi.py", "_dtv_tlg1213")
P = _nap("tools/phien_uy_quyen_chrome.py", "_puq_tlg1213")

PMID = "39903866"
URL = "https://www.acpjournals.org/doi/10.7326/ANNALS-24-01938"
TIEU_DE = ("Assessment and Management of Patients at Risk for Suicide: Synopsis of the 2024 U.S. Department of Veterans Affairs "
           "and U.S. Department of Defense Clinical Practice Guidelines.")
META_PG = {"pubtype": ["Journal Article", "Practice Guideline"], "tieu_de": TIEU_DE, "nguon": "PubMed esummary",
           "luc": "2026-12-13T03:00:00+00:00"}
META_JA = {"pubtype": ["Journal Article"], "tieu_de": "Outcomes of an outpatient programme: a cohort study",
           "nguon": "PubMed esummary", "luc": "2026-12-13T03:00:00+00:00"}


def _tu(n: int, goc: str = "lorem") -> str:
    return " ".join(f"{goc}{i % 97}" for i in range(n))


def _muc(the: str, de_muc: str, so_tu: int, goc: str = "noi") -> str:
    return f"<{the}>{de_muc}</{the}><p>{_tu(so_tu, goc)}</p>"


def _trang(*khoi: str) -> str:
    return f"<!doctype html><html><body><article><h1>Synthetic guideline synopsis</h1>{''.join(khoi)}</article></body></html>"


TOM_TAT = (_muc("h2", "Abstract", 0) + _muc("h3", "Description:", 90, "de") + _muc("h3", "Methods:", 90, "me")
           + _muc("h3", "Recommendations:", 110, "re"))
# Cùng HÌNH với trang ACP 39903866 đo 13/12: tóm tắt có cấu trúc + 4 mục theo chủ đề khuyến cáo + Discussion (≈ 3 500 từ, 5 mục,
# 1 nhóm IMRaD bằng thẻ) — luật chặt từ chối, đúng như ba lượt thật.
TOM_LUOC = _trang(TOM_TAT, _muc("h2", "Screening and Assessment", 900, "sa"), _muc("h2", "Interventions and Treatments", 1000, "it"),
                  _muc("h2", "Post-Acute Care", 600, "pa"), _muc("h2", "Knowledge Gaps", 400, "kg"), _muc("h2", "Discussion", 400, "di"))
# Trang CHỈ có tóm tắt (log gom OA: «233 từ thân bài, 0–1 đề mục») và trang gần như trống («1 từ thân bài»).
CHI_TOM_TAT = _trang(_muc("h2", "Abstract", 230, "ab"))
MOT_TU = _trang("<p>Loading</p>")
# Tường phí: đủ chữ + đủ mục nhưng có đề mục «Access options» và KHÔNG tự chứng minh cấu trúc toàn văn.
TUONG_PHI = _trang(TOM_TAT, _muc("h2", "Access options", 30, "ac"), _muc("h2", "Figures", 900, "fi"), _muc("h2", "Tables", 900, "ta"),
                   _muc("h2", "Supplementary Material", 900, "sm"))
# Trang giới thiệu kho lưu trữ (Pure/Research Explorer) đủ chữ + đủ mục.
GIOI_THIEU = _trang(TOM_TAT, _muc("h2", "Research output", 900, "ro"), _muc("h2", "Fingerprint", 900, "fp"),
                    _muc("h2", "Link to publication", 900, "lp"))
# Sàn số từ: trang tường phí/giới thiệu dài nhất đã đo (1 463 từ thân bài, 5 mục) — không có đề mục tường phí.
DAI_NHAT_DA_DO = _trang(TOM_TAT, *(_muc("h2", f"Section {i}", 230, f"s{i}") for i in range(5)))
# Sàn số mục: đủ chữ nhưng chỉ 2 mục nội dung ngoài tóm tắt.
IT_MUC = _trang(TOM_TAT, _muc("h2", "Recommendations", 1600, "rc"), _muc("h2", "Discussion", 1200, "di"))


def _dau_phien(html: str, pmid: str = PMID, ma: str = "20261213-095203") -> str:
    return f"<!-- ebm-phien:{ma} pmid:{pmid} url:{URL} -->\n{html}"


# ── 1. Cổng: luật chặt không đổi; metadata thật mở ngoại lệ ─────────────────────────────────────────────────────────────
def test_luat_chat_van_tu_choi_tom_luoc_khi_khong_co_metadata():
    ok, ly = g.la_toan_van_html(TOM_LUOC)
    assert not ok and "không đủ dấu hiệu toàn văn" in ly
    assert not vd._la_toan_van_kho(TOM_LUOC)


@pytest.mark.parametrize("loai_bai, tieu_de", [
    (["Journal Article", "Practice Guideline"], None),
    (["Guideline"], ""),
    (["Consensus Development Conference"], ""),
    (["Consensus Development Conference, NIH"], ""),
    (["Journal Article"], TIEU_DE),                                                  # tiêu đề: «Synopsis…»
    (["Journal Article"], "Hypertension: A Scientific Statement From the American Heart Association"),
    (["Journal Article"], "Expert consensus on the management of chronic cough"),
    (["Journal Article"], "Management of chronic kidney disease: synopsis of the 2024 KDIGO recommendations"),
], ids=["pubtype_pg", "pubtype_guideline", "pubtype_consensus", "pubtype_consensus_nih", "tieu_de_acp", "tieu_de_statement",
        "tieu_de_expert_consensus", "tieu_de_chi_synopsis"])
def test_metadata_guideline_nhan_tom_luoc(loai_bai, tieu_de):
    ok, ly = g.la_toan_van_html(TOM_LUOC, loai_bai=loai_bai, tieu_de=tieu_de)
    assert ok and "tóm lược guideline" in ly, ly


@pytest.mark.parametrize("loai_bai, tieu_de", [
    (["Journal Article"], "Outcomes of an outpatient programme: a cohort study"),
    (["Review"], "Suicide risk assessment in primary care: a narrative review"),
    (["Systematic Review", "Meta-Analysis"], ""),
    ([], ""),
], ids=["cohort", "review", "sr_ma", "trong"])
def test_metadata_khong_phai_guideline_giu_luat_chat(loai_bai, tieu_de):
    assert not g.la_toan_van_html(TOM_LUOC, loai_bai=loai_bai, tieu_de=tieu_de)[0]


@pytest.mark.parametrize("ten, html", [
    ("chỉ tóm tắt (233 từ, 1 đề mục)", CHI_TOM_TAT),
    ("gần như trống (1 từ)", MOT_TU),
    ("tường phí «Access options»", TUONG_PHI),
    ("trang giới thiệu kho", GIOI_THIEU),
    ("dài nhất đã đo của trang không phải toàn văn (≈ 1 450 từ, 5 mục)", DAI_NHAT_DA_DO),
    ("đủ chữ nhưng chỉ 2 mục", IT_MUC),
], ids=["chi_tom_tat", "mot_tu", "tuong_phi", "gioi_thieu_kho", "dai_nhat_da_do", "it_muc"])
def test_trang_khong_phai_toan_van_van_bi_tu_choi_du_co_metadata_guideline(ten, html):
    ok, ly = g.la_toan_van_html(html, loai_bai=META_PG["pubtype"], tieu_de=TIEU_DE)
    assert not ok, f"{ten}: {ly}"
    co_dau = g.chen_dau_loai_bai(_dau_phien(html), PMID, META_PG)
    assert "ebm-loai-bai" in co_dau
    assert not g.la_toan_van_html(co_dau)[0] and not vd._la_toan_van_kho(co_dau), ten


def test_ly_do_tu_choi_noi_ro_san_tom_luoc():
    ly = g.la_toan_van_html(DAI_NHAT_DA_DO, loai_bai=["Practice Guideline"])[1]
    assert "PubMed pubtype «Practice Guideline»" in ly and "chưa đủ sàn tóm lược guideline" in ly


def test_tuong_phi_xet_truoc_ngoai_le_guideline():
    ly = g.la_toan_van_html(TUONG_PHI, loai_bai=["Practice Guideline"])[1]
    assert ly.startswith("tường phí"), ly


def test_cho_qua_neu_la_guideline_chi_dung_voi_tom_luoc():
    assert g.cho_qua_neu_la_guideline(TOM_LUOC)
    for html in (CHI_TOM_TAT, MOT_TU, TUONG_PHI, GIOI_THIEU, DAI_NHAT_DA_DO, IT_MUC):
        assert not g.cho_qua_neu_la_guideline(html)


# ── 2. Dấu loại bài: kho ngoại tuyến kết luận giống lúc nhận; dấu không có hiệu lực ngoài tệp phiên cùng PMID ───────────────
def test_dau_loai_bai_trong_tep_phien_duoc_ca_hai_ban_cong_nhan(tmp_path):
    html = g.chen_dau_loai_bai(_dau_phien(TOM_LUOC), PMID, META_PG)
    assert g.la_toan_van_html(html)[0] and vd._la_toan_van_kho(html)
    q = tmp_path / f"PMID-{PMID}_CHR.html"
    q.write_text(html, encoding="utf-8")
    assert dtv.la_html_toan_van(q) and dtv.bao_phu_cuc_bo([PMID], tmp_path)[PMID] == "phien_chrome"
    assert vd.co_toan_van_trong_kho(PMID, tmp_path)


@pytest.mark.parametrize("ten, sua", [
    ("dấu loại bài khác PMID dấu phiên", lambda h: h.replace(f"pmid:{PMID}", "pmid:11111111", 1)),
    ("không có dấu phiên (vd `_UPW.html`)", lambda h: h.split("-->\n", 1)[1]),
    ("JSON hỏng", lambda h: h.replace('"pubtype": [', '"pubtype": [[', 1)),
], ids=["pmid_lech", "khong_dau_phien", "json_hong"])
def test_dau_loai_bai_khong_hop_le_thi_luat_chat(ten, sua):
    html = sua(g.chen_dau_loai_bai(_dau_phien(TOM_LUOC), PMID, META_PG))
    assert not g.la_toan_van_html(html)[0], ten
    assert not vd._la_toan_van_kho(html), ten


def test_dau_loai_bai_metadata_khong_phai_guideline_thi_luat_chat():
    html = g.chen_dau_loai_bai(_dau_phien(TOM_LUOC), PMID, META_JA)
    assert not g.la_toan_van_html(html)[0] and not vd._la_toan_van_kho(html)


def test_dau_loai_bai_chi_chen_khi_dau_phien_dung_pmid():
    assert g.chen_dau_loai_bai(TOM_LUOC, PMID, META_PG) == TOM_LUOC
    assert g.chen_dau_loai_bai(_dau_phien(TOM_LUOC, "22222222"), PMID, META_PG) == _dau_phien(TOM_LUOC, "22222222")


def test_dau_loai_bai_khong_pha_chu_thich_html():
    meta = dict(META_PG, tieu_de="Guideline synopsis --> <script>x</script> -- end")
    dau = g.dau_loai_bai(PMID, meta)
    assert dau.count("-->") == 1 and "--" not in dau[4:-3]
    assert g.doc_dau_loai_bai(_dau_phien(dau + TOM_LUOC))["tieu_de"] == meta["tieu_de"]


def test_tham_so_tuong_minh_thang_dau_nhung():
    html = g.chen_dau_loai_bai(_dau_phien(TOM_LUOC), PMID, META_PG)
    assert not g.la_toan_van_html(html, loai_bai=["Journal Article"], tieu_de="")[0]


def test_hai_ban_cong_cung_luat_tom_luoc():
    assert g.LOAI_BAI_GUIDELINE == vd._LOAI_BAI_GUIDELINE_KHO
    assert g.TIEU_DE_GUIDELINE.pattern == vd._TIEU_DE_GUIDELINE_KHO.pattern
    assert g._DAU_PHIEN_TV.pattern == vd._DAU_PHIEN_KHO.pattern and g._DAU_LOAI_BAI.pattern == vd._DAU_LOAI_BAI_KHO.pattern
    assert (g.SO_MUC_GUIDELINE, g.SO_TU_TOAN_VAN_IMRAD, g.VUNG_DAU_TEP) == (3, 2500, 4000)
    for html in (TOM_LUOC, CHI_TOM_TAT, MOT_TU, TUONG_PHI, GIOI_THIEU, DAI_NHAT_DA_DO, IT_MUC):
        for meta in (META_PG, META_JA):
            h = g.chen_dau_loai_bai(_dau_phien(html), PMID, meta)
            assert g.la_toan_van_html(h)[0] is vd._la_toan_van_kho(h)


def test_hai_ban_verify_dashboard_trung_byte():
    a = REPO / "sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py"
    assert a.read_bytes() == (REPO / "sync/skills/dark-analyst/tools/verify_dashboard.py").read_bytes()


# ── 3. Tra metadata PubMed (mạng giả) ───────────────────────────────────────────────────────────────────────────────────
class _PH:
    def __init__(self, b: bytes):
        self._b = b

    def read(self):
        return self._b


def _mo_gia(ncbi=None, epmc=None, goi=None):
    def mo(u, timeout=None):
        (goi if goi is not None else []).append(u)
        if "eutils.ncbi" in u:
            if isinstance(ncbi, Exception):
                raise ncbi
            return _PH(ncbi)
        if isinstance(epmc, Exception):
            raise epmc
        return _PH(epmc)
    return mo


def _esummary(uid=PMID, pubtype=("Journal Article", "Practice Guideline"), title=TIEU_DE) -> bytes:
    return json.dumps({"result": {"uids": [PMID], PMID: {"uid": uid, "pubtype": list(pubtype), "title": title}}}).encode()


def _epmc(pmid=PMID, pubtype=("practice guideline", "journal article"), title=TIEU_DE) -> bytes:
    return json.dumps({"resultList": {"result": [{"pmid": pmid, "title": title,
                                                  "pubTypeList": {"pubType": list(pubtype)}}]}}).encode()


def test_tra_pubmed_esummary():
    goi = []
    meta, ly = g.tra_loai_bai_pubmed(PMID, mo=_mo_gia(ncbi=_esummary(), goi=goi))
    assert ly == "" and meta["pubtype"] == ["Journal Article", "Practice Guideline"] and meta["nguon"] == "PubMed esummary"
    assert meta["tieu_de"] == TIEU_DE and meta["luc"]
    assert len(goi) == 1 and "email" not in goi[0], "không gửi định danh người dùng"


def test_tra_ncbi_chan_hoac_lech_pmid_thi_qua_europe_pmc():
    for ncbi in (b"<html>NCBI - WWW Error Blocked Diagnostic</html>", _esummary(uid="11111111"), OSError("timeout")):
        meta, ly = g.tra_loai_bai_pubmed(PMID, mo=_mo_gia(ncbi=ncbi, epmc=_epmc()))
        assert meta and meta["nguon"] == "Europe PMC (MED)" and "practice guideline" in meta["pubtype"], ly


def test_tra_ca_hai_nguon_hong_thi_none():
    meta, ly = g.tra_loai_bai_pubmed(PMID, mo=_mo_gia(ncbi=OSError("x"), epmc=_epmc(pmid="22222222")))
    assert meta is None and "không tra được loại bài" in ly
    assert g.tra_loai_bai_pubmed("abc", mo=_mo_gia())[0] is None


# ── 4. Phiên Chrome `--nhan`: tóm lược guideline vào kho kèm dấu loại bài; trang không phải toàn văn không kéo lượt tra ─────
T0 = datetime(2026, 12, 13, 10, 0, 0, tzinfo=timezone(timedelta(hours=7)))
LOI = "uỷ quyền phiên: đọc và lưu toàn văn các bài trong phiếu hôm nay"


def _dtv_gia():
    bang = {"American College of Physicians": {"ket_luan": "cam", "doi": ("10.7326/",), "mien": ("acpjournals.org",)}}

    def nxb_cua(doi="", url="", tieu_de=""):
        h = P._mien(url)
        return (("American College of Physicians", bang["American College of Physicians"]) if h.endswith("acpjournals.org")
                else (None, None))
    return types.SimpleNamespace(DIEU_KHOAN_NXB=bang, nxb_cua=nxb_cua, uy_quyen_bac_si=lambda ten, hom_nay=None: {"nxb": ten})


def _phien(tmp_path):
    so, kho = tmp_path / "state" / "phien.json", tmp_path / "kho"
    kho.mkdir()
    assert P.mo(LOI, bay_gio=T0, tep=so, dtv=_dtv_gia())[0] == 0
    return so, kho, P.doc_phien(so)["ma"]


def _tai(tmp_path, ma, than, pmid=PMID):
    t = tmp_path / f"PMID-{pmid}_phien.html"
    t.write_text(_dau_phien(than, pmid, ma), encoding="utf-8")
    return t


def test_nhan_tom_luoc_guideline_vao_kho_kem_dau_loai_bai(tmp_path):
    so, kho, ma = _phien(tmp_path)
    t = _tai(tmp_path, ma, TOM_LUOC)
    goi = []

    def tra(pm):
        goi.append(pm)
        return dict(META_PG), ""
    ma_ra, tb = P.nhan(PMID, t, URL, "10.7326/ANNALS-24-01938", bay_gio=T0, so=so, kho=kho, dtv=_dtv_gia(), tra_loai_bai=tra)
    assert ma_ra == 0, tb
    assert goi == [PMID] and "tóm lược guideline" in tb
    q = kho / f"PMID-{PMID}_CHR.html"
    noi_dung = q.read_text(encoding="utf-8")
    assert g.doc_dau_loai_bai(noi_dung)["pubtype"] == META_PG["pubtype"]
    assert dtv.la_html_toan_van(q) and vd.co_toan_van_trong_kho(PMID, kho), "kiểm kho ngoại tuyến phải kết luận giống lúc nhận"
    ls = P.doc_phien(so)["lich_su"]
    assert ls[-1]["loai_bai"]["pubtype"] == META_PG["pubtype"] and ls[-1]["loai_bai"]["nguon"] == "PubMed esummary"
    import hashlib
    assert ls[-1]["sha256"] == hashlib.sha256(q.read_bytes()).hexdigest(), "sổ phải băm ĐÚNG bản đã nhúng dấu"


@pytest.mark.parametrize("ket_qua, chu", [
    ((dict(META_JA), ""), "không nói là guideline"),
    ((None, "không tra được loại bài (NCBI OSError; Europe PMC OSError)"), "giữ luật chặt"),
], ids=["metadata_cohort", "tra_hong"])
def test_nhan_tom_luoc_metadata_khong_xac_nhan_thi_tu_choi(tmp_path, ket_qua, chu):
    so, kho, ma = _phien(tmp_path)
    t = _tai(tmp_path, ma, TOM_LUOC)
    ma_ra, tb = P.nhan(PMID, t, URL, bay_gio=T0, so=so, kho=kho, dtv=_dtv_gia(), tra_loai_bai=lambda pm: ket_qua)
    assert ma_ra == 3 and chu in tb and "không đủ dấu hiệu toàn văn" in tb
    assert t.exists() and not list(kho.iterdir())


@pytest.mark.parametrize("html", [CHI_TOM_TAT, TUONG_PHI, DAI_NHAT_DA_DO, IT_MUC],
                         ids=["chi_tom_tat", "tuong_phi", "dai_nhat_da_do", "it_muc"])
def test_nhan_trang_khong_phai_toan_van_khong_tra_pubmed(tmp_path, html):
    so, kho, ma = _phien(tmp_path)
    t = _tai(tmp_path, ma, html + "<p>" + "pad " * 1500 + "</p>" if html is CHI_TOM_TAT else html)

    def tra(pm):
        raise AssertionError("không được tra PubMed cho trang không thể là toàn văn")
    ma_ra, tb = P.nhan(PMID, t, URL, bay_gio=T0, so=so, kho=kho, dtv=_dtv_gia(), tra_loai_bai=tra)
    assert ma_ra == 3 and not list(kho.iterdir()), tb


def test_nhan_bai_imrad_khong_tra_pubmed(tmp_path):
    so, kho, ma = _phien(tmp_path)
    imrad = _trang(TOM_TAT, _muc("h2", "Introduction", 700, "i"), _muc("h2", "Methods", 900, "m"), _muc("h2", "Results", 900, "r"),
                   _muc("h2", "Discussion", 700, "d"))
    t = _tai(tmp_path, ma, imrad)

    def tra(pm):
        raise AssertionError("bài đã qua luật chặt không cần tra PubMed")
    ma_ra, tb = P.nhan(PMID, t, URL, bay_gio=T0, so=so, kho=kho, dtv=_dtv_gia(), tra_loai_bai=tra)
    assert ma_ra == 0, tb
    assert "ebm-loai-bai" not in (kho / f"PMID-{PMID}_CHR.html").read_text(encoding="utf-8")
    assert "loai_bai" not in P.doc_phien(so)["lich_su"][-1]
