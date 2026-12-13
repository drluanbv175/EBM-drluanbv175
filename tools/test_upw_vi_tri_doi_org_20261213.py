# -*- coding: utf-8 -*-
"""Vị trí OA «doi.org» của Unpaywall phải được PHÂN GIẢI ra URL đích trước khi xét giấy phép cấp NXB (13/12/2026 — bác sĩ:
«Giải quyết hết hàng chờ Chrome»; nhật ký `audit/nhat-ky/2026-12-13-unpaywall-vi-tri-doi-org-bo-qua-giay-phep-cap-nxb.md`).

Ca thật: PMID 40170209 (East Asian Arch Psychiatry, DOI 10.12809/eaap2507) và PMID 42923524 (Am J Transl Res, DOI
10.62347/SMMI7857) — NXB đã đọc điều khoản, có trong `GIAY_PHEP_MO_CAP_NXB` (easap.asia · e-century.us), nhưng Unpaywall chỉ ghi vị
trí NXB là `https://doi.org/<DOI>` không kèm giấy phép ⇒ cổng so MIỀN doi.org với miền NXB, không khớp, trả «chua_kiem» ⇒ bài rơi
xuống hàng chờ làn Chrome dưới nhãn «chưa kiểm điều khoản». Khoá:
  • có `phan_giai_doi` ⇒ URL doi.org được thay bằng URL đích đã đăng ký TRƯỚC khi xét cổng và trước khi tải;
  • cổng KHÔNG nới: URL đích trên miền NXB «cấm» vẫn bị chặn và KHÔNG bao giờ được mở; miền lạ vẫn «chua_kiem»;
  • phân giải lỗi / rỗng / không phải http(s) / lại là doi.org ⇒ giữ doi.org — cổng đóng như cũ;
  • `tang_unpaywall` (dây chuyền thật) truyền bộ phân giải mặc định — không chỉ hàm thuần.
Ngoại tuyến hoàn toàn (urlopen giả, bộ phân giải giả).
"""
from __future__ import annotations

import importlib.util
import io
import json
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("_gom_upw_doi_org", REPO / "tools" / "gom_toan_van_dashboard.py")
g = importlib.util.module_from_spec(sp)
sp.loader.exec_module(g)

_sp_pdf = importlib.util.spec_from_file_location("_pdf_gia_doi_org", REPO / "tools" / "pdf_gia_kiem_thu.py")
pdf_gia = importlib.util.module_from_spec(_sp_pdf)
_sp_pdf.loader.exec_module(pdf_gia)

DOI = "10.12809/eaap2507"
DICH = "https://www.easap.asia/index.php/component/k2/item/995-2025-v35n1-p32"
TIEU_DE = "Factors associated with treatment non-adherence among patients with bipolar disorder offline fixture"
PDF = pdf_gia.pdf_co_chu(TIEU_DE + ". " + "body text " * 60, "page two " * 40)
VI_TRI_DOI = {"url": "https://doi.org/" + DOI, "license": None}

BANG_CAM = {"Oxford University Press": {"ket_luan": "cam", "doi": ("10.1093/",), "mien": ("academic.oup.com",)}}
BANG_CC = {"Hong Kong Academy of Medicine Press (East Asian Arch Psychiatry)": {"mien": ("easap.asia",),
                                                                                "giay_phep": ("cc-by-nc-nd",),
                                                                                "doc_luc": "2026-11-11"}}


def _dtv():
    def nxb_cua(doi="", url="", tieu_de=""):
        h = (g.urlparse(url).hostname or "") if url else ""
        for ten, d in BANG_CAM.items():
            if any((doi or "").lower().startswith(t) for t in d["doi"]) or any(h == m or h.endswith("." + m) for m in d["mien"]):
                return ten, d
        return None, None

    def giay_phep_mo_cap_nxb(url=""):
        h = g.urlparse(url).hostname or ""
        for ten, d in BANG_CC.items():
            if any(h == m or h.endswith("." + m) for m in d["mien"]):
                return ten, d
        return None, None
    return types.SimpleNamespace(DIEU_KHOAN_NXB=BANG_CAM, nxb_cua=nxb_cua, giay_phep_mo_cap_nxb=giay_phep_mo_cap_nxb,
                                 uy_quyen_bac_si=lambda ten, hom_nay=None: {"ngay": "2026-10-04"})


def _uj(*vi_tri):
    return {"is_oa": True, "best_oa_location": vi_tri[0], "oa_locations": list(vi_tri)}


def test_vi_tri_doi_org_phan_giai_ra_mien_nxb_co_giay_phep_cap_nxb_thi_duoc_luu():
    da_hoi: list[str] = []
    ds, ly = g.vi_tri_oa_duoc_luu(_uj(VI_TRI_DOI), DOI, dtv=_dtv(), phan_giai_doi=lambda d: da_hoi.append(d) or DICH)
    assert ds == [DICH] and ly == ""
    assert da_hoi == [DOI], "phải hỏi URL đích của ĐÚNG DOI trong đường dẫn doi.org"


def test_khong_co_bo_phan_giai_thi_giu_hanh_vi_cu():
    ds, ly = g.vi_tri_oa_duoc_luu(_uj(VI_TRI_DOI), DOI, dtv=_dtv())
    assert ds == [] and ly.startswith("chua_kiem")


def test_phan_giai_hong_rong_hoac_la_thi_cong_dong_nhu_cu():
    def loi(_d):
        raise OSError("mạng hỏng")
    for bo in (loi, lambda d: "", lambda d: None, lambda d: "ftp://easap.asia/x", lambda d: "https://dx.doi.org/" + DOI):
        ds, ly = g.vi_tri_oa_duoc_luu(_uj(VI_TRI_DOI), DOI, dtv=_dtv(), phan_giai_doi=bo)
        assert ds == [] and ly.startswith("chua_kiem"), bo


def test_dich_tren_mien_nxb_cam_van_bi_chan_cong_khong_noi():
    vi_tri = {"url": "https://doi.org/10.1093/ejhf/xuag142", "license": None}
    ds, ly = g.vi_tri_oa_duoc_luu(_uj(vi_tri), "10.1093/ejhf/xuag142", dtv=_dtv(),
                                  phan_giai_doi=lambda d: "https://academic.oup.com/ejhf/article/x")
    assert ds == [] and ly.startswith("cam_co_uq")


def test_dich_tren_mien_la_van_chua_kiem():
    ds, ly = g.vi_tri_oa_duoc_luu(_uj(VI_TRI_DOI), DOI, dtv=_dtv(), phan_giai_doi=lambda d: "https://easap.asia.vi-du.org/x")
    assert ds == [] and ly.startswith("chua_kiem")


def test_vi_tri_khong_phai_doi_org_khong_goi_bo_phan_giai():
    da_hoi: list[str] = []
    gla = {"url": "https://eprints.gla.ac.uk/1/1.pdf", "license": "cc-by"}
    ds, _ = g.vi_tri_oa_duoc_luu(_uj(gla), DOI, dtv=_dtv(), phan_giai_doi=lambda d: da_hoi.append(d) or DICH)
    assert ds == [gla["url"]] and da_hoi == []


class _PhanHoi(io.BytesIO):
    def __init__(self, du_lieu: bytes, url: str):
        super().__init__(du_lieu)
        self._url = url

    def geturl(self):
        return self._url


def test_day_chuyen_that_truyen_bo_phan_giai_va_tai_url_dich(monkeypatch, tmp_path):
    da_goi: list[str] = []

    def urlopen(req, timeout=None, context=None):
        url = req if isinstance(req, str) else req.full_url
        da_goi.append(url)
        if "esummary.fcgi" in url:
            pm = url.split("id=")[1].split("&")[0]
            return _PhanHoi(json.dumps({"result": {pm: {"articleids": [{"idtype": "doi", "value": DOI}]}}}).encode(), url)
        if "api.unpaywall.org" in url:
            return _PhanHoi(json.dumps({"title": TIEU_DE, **_uj(VI_TRI_DOI)}).encode(), url)
        if url == DICH:
            return _PhanHoi(PDF, url)
        raise AssertionError(f"mở URL ngoài dự kiến: {url}")
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    monkeypatch.setattr(g, "_email_lich_su", lambda: "test@example.org")
    monkeypatch.setattr(g.time, "sleep", lambda s: None)
    monkeypatch.setattr(g, "KHO", tmp_path)
    monkeypatch.setattr(g, "_nap_dtv", _dtv)
    monkeypatch.setattr(g, "_phan_giai_doi_mac_dinh", lambda d: DICH if d == DOI else "")
    moi, thieu = g.tang_unpaywall(["40170209"])
    assert moi == 1 and thieu == [] and (tmp_path / "PMID-40170209_UPW.pdf").exists()
    assert DICH in da_goi and not any(u.startswith("https://doi.org/") for u in da_goi)
    assert not g.BO_QUA_UNPAYWALL


def test_bo_phan_giai_mac_dinh_khong_nap_duoc_bang_thi_rong(monkeypatch):
    monkeypatch.setattr(g, "_nap_dtv", lambda: None)
    assert g._phan_giai_doi_mac_dinh(DOI) == ""
    monkeypatch.setattr(g, "_nap_dtv", lambda: types.SimpleNamespace(tra_doi_dich=lambda d: (_ for _ in ()).throw(OSError())))
    assert g._phan_giai_doi_mac_dinh(DOI) == ""
