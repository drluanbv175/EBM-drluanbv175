"""Chốt hồi quy 16/12/2026 — tìm ứng viên cho khoảng trống mà nguồn CHỈ có DOI.

Sự cố đo thật (bác sĩ 16/12/2026: «Việc kiểm ra hoàn thiện chứng cứ và khoảng trống sao vấn chưa hoàn thiện,việc thực hiện phải
đảm bảo đồng bộ đồng thời hệ thống,Obsidian và Endnote»): `tim_chung_cu_khoang_trong.chon_nguon` BỎ mọi nguồn khoá «DOI:…»
(«chưa tìm theo DOI») ⇒ khoảng trống TDF/ETV–HCC của ViemGanB (DOI 10.1001/jamaoncol.2018.4070) đứng mãi ở «⚪ chưa tìm» của
hàng chờ bản nối tiếp, dù PubMed có bản ghi và có 7 phân tích gộp mới hơn. Các chốt dưới khoá: chọn nguồn DOI theo hạn tìm;
phân giải DOI → PMID HAI CHIỀU (đúng một PMID và DOI của bản ghi trùng); không hỏi được ≠ không có; ghi kết quả dưới CHÍNH khoá
«DOI:…» mà hàng chờ tra; không giữ khoá PMID phụ. Không gọi mạng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
T = _nap("_tim_kt_theo_doi_20261216", "tim_chung_cu_khoang_trong.py")

HOM_NAY = dt.date(2026, 12, 16)
DOI = "10.1001/jamaoncol.2018.4070"


class _G:
    def __init__(self, khoa: str) -> None:
        self.khoa_nguon = khoa


# ───────────────────────────── chọn nguồn chỉ DOI ─────────────────────────────
def test_chon_nguon_doi_chi_lay_khoa_doi_theo_thu_tu_va_bo_trung():
    kts = [_G("PMID:1"), _G("DOI:10.1/a"), _G(""), _G("DOI:10.1/b"), _G("DOI:10.1/a"), object()]
    assert T.chon_nguon_doi(kts, {}, HOM_NAY, 10) == ["10.1/a", "10.1/b"]


def test_chon_nguon_doi_bo_nguon_da_tim_trong_han_tru_lam_lai():
    cu = {"DOI:10.1/a": {"do_duoc": True, "do_luc": "2026-12-10"},
          "DOI:10.1/b": {"do_duoc": False, "do_luc": "2026-12-10"},
          "DOI:10.1/c": {"do_duoc": True, "do_luc": "2026-10-01"}}
    kts = [_G("DOI:10.1/a"), _G("DOI:10.1/b"), _G("DOI:10.1/c")]
    assert T.chon_nguon_doi(kts, cu, HOM_NAY, 10) == ["10.1/b", "10.1/c"]
    assert T.chon_nguon_doi(kts, cu, HOM_NAY, 10, lam_lai=True) == ["10.1/a", "10.1/b", "10.1/c"]


def test_chon_nguon_doi_ton_trong_tran():
    kts = [_G("DOI:10.1/%d" % i) for i in range(5)]
    assert T.chon_nguon_doi(kts, {}, HOM_NAY, 2) == ["10.1/0", "10.1/1"]
    assert T.chon_nguon_doi(kts, {}, HOM_NAY, 0) == []


# ───────────────────────────── phân giải DOI → PMID ─────────────────────────────
def _goi(esearch, esummary=None):
    hoi: list = []

    def goi(url):
        hoi.append(url)
        if "esearch.fcgi" in url:
            return esearch
        return esummary
    return goi, hoi


def _tom(pmid: str, doi: str) -> dict:
    return {"result": {pmid: {"articleids": [{"idtype": "pubmed", "value": pmid}, {"idtype": "doi", "value": doi}]}}}


def test_doi_sang_pmid_nhan_khi_dung_mot_pmid_va_doi_trung(monkeypatch):
    monkeypatch.setattr(T, "NGHI_GIUA_LOI_GOI", 0)
    goi, hoi = _goi({"esearchresult": {"idlist": ["30267080"]}}, _tom("30267080", DOI.upper()))
    assert T.doi_sang_pmid([DOI], goi=goi) == {DOI: "30267080"}
    assert '%5Baid%5D' in hoi[0] and "esummary.fcgi" in hoi[1] and "id=30267080" in hoi[1]


def test_doi_sang_pmid_doi_ban_ghi_khac_thi_khong_nhan(monkeypatch):
    monkeypatch.setattr(T, "NGHI_GIUA_LOI_GOI", 0)
    goi, _ = _goi({"esearchresult": {"idlist": ["5"]}}, _tom("5", "10.9/khac"))
    assert T.doi_sang_pmid([DOI], goi=goi) == {DOI: ""}


def test_doi_sang_pmid_khong_hoac_nhieu_pmid_la_khong_co(monkeypatch):
    monkeypatch.setattr(T, "NGHI_GIUA_LOI_GOI", 0)
    for ids in ([], ["1", "2"]):
        goi, hoi = _goi({"esearchresult": {"idlist": ids}})
        assert T.doi_sang_pmid([DOI], goi=goi) == {DOI: ""}
        assert len(hoi) == 1, "không đúng một PMID ⇒ không hỏi esummary"


def test_doi_sang_pmid_khong_hoi_duoc_la_none_khong_phai_khong_co(monkeypatch):
    monkeypatch.setattr(T, "NGHI_GIUA_LOI_GOI", 0)
    goi, _ = _goi(None)
    assert T.doi_sang_pmid([DOI], goi=goi) == {DOI: None}
    goi, _ = _goi({"error": "x"})
    assert T.doi_sang_pmid([DOI], goi=goi) == {DOI: None}
    goi, _ = _goi({"esearchresult": {"idlist": ["7"]}}, None)
    assert T.doi_sang_pmid([DOI], goi=goi) == {DOI: None}


# ───────────────────────────── ghi dưới khoá DOI ─────────────────────────────
def test_gan_ket_qua_doi_chep_sau_va_bo_khoa_pmid_phu():
    moi = {"PMID:9": {"do_duoc": True, "nam_goc": 2019, "ung_vien": [{"pmid": "37739894"}]},
           "PMID:1": {"do_duoc": True, "ung_vien": []}}
    ra = T.gan_ket_qua_doi(moi, {DOI: "9"}, {"1"})
    assert "PMID:9" not in ra and "PMID:1" in ra
    assert ra["DOI:" + DOI]["pmid_phan_giai"] == "9" and ra["DOI:" + DOI]["nam_goc"] == 2019
    ra["DOI:" + DOI]["ung_vien"][0]["rut"] = "x"
    assert "rut" not in moi["PMID:9"]["ung_vien"][0], "bản sao sâu — không dùng chung ứng viên"


def test_gan_ket_qua_doi_giu_khoa_pmid_khi_chinh_no_la_nguon_duoc_chon():
    moi = {"PMID:9": {"do_duoc": True, "ung_vien": []}}
    ra = T.gan_ket_qua_doi(moi, {DOI: "9"}, {"9"})
    assert "PMID:9" in ra and "DOI:" + DOI in ra


def test_gan_ket_qua_doi_khong_phan_giai_co_ly_do():
    ra = T.gan_ket_qua_doi({}, {"10.1/a": "", "10.1/b": None})
    assert ra["DOI:10.1/a"]["do_duoc"] is False and "đúng một bản ghi" in ra["DOI:10.1/a"]["ly_do"]
    assert ra["DOI:10.1/b"]["do_duoc"] is False and "không hỏi được" in ra["DOI:10.1/b"]["ly_do"]


# ───────────────────────────── main: một lượt có ghi ─────────────────────────────
def _goc(tmp_path, ket: dict) -> Path:
    goc = tmp_path / "goc"
    (goc / "state").mkdir(parents=True)
    (goc / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps({"phien_ban": 1, "do_luc": "2026-12-01", "ket": ket}),
                                                     encoding="utf-8")
    return goc


def _doc(goc: Path) -> dict:
    return json.loads((goc / "state" / KT.TEN_TEP_UNG_VIEN).read_text(encoding="utf-8"))


def _gia(monkeypatch, doi_pmid: dict, tim_ra: dict | None = None):
    monkeypatch.setattr(T, "TEP_KHOA", Path("/nonexistent-khoa-kt-doi"))
    monkeypatch.setattr(T, "khoang_trong_hien_hanh", lambda goc_, cu_: ([_G("DOI:" + d) for d in doi_pmid], None))
    monkeypatch.setattr(T, "doi_sang_pmid", lambda dois, goi=None: {d: doi_pmid[d] for d in dois})
    goi_tim: list = []

    def tim(pmids, **k):
        goi_tim.append(list(pmids))
        return ({"PMID:" + p: (tim_ra or {}).get(p, {"do_duoc": True, "nam_goc": 2019, "ung_vien": []}) for p in pmids},
                len(pmids))
    monkeypatch.setattr(T, "tim", tim)
    monkeypatch.setattr(T, "gan_rut_bai", lambda ket, ham_rut=None, goc=None: None)
    return goi_tim


def test_main_tim_nguon_chi_doi_va_ghi_duoi_khoa_doi(tmp_path, monkeypatch):
    goc = _goc(tmp_path, {})
    goi_tim = _gia(monkeypatch, {DOI: "30267080"},
                   {"30267080": {"do_duoc": True, "nam_goc": 2019, "ung_vien": [{"pmid": "36648567", "nam": 2023}]}})
    assert T.main(["--ghi", "--top", "50", "--goc", str(goc)]) == 0
    assert goi_tim == [["30267080"]]
    ket = _doc(goc)["ket"]
    assert ket["DOI:" + DOI]["ung_vien"][0]["pmid"] == "36648567"
    assert ket["DOI:" + DOI]["pmid_phan_giai"] == "30267080"
    assert "PMID:30267080" not in ket


def test_main_doi_khong_co_ban_ghi_pubmed_van_ghi_ly_do_ma_0(tmp_path, monkeypatch):
    goc = _goc(tmp_path, {})
    goi_tim = _gia(monkeypatch, {DOI: ""})
    assert T.main(["--ghi", "--goc", str(goc)]) == 0
    assert goi_tim == [], "không có PMID ⇒ không gọi tìm"
    assert _doc(goc)["ket"]["DOI:" + DOI]["do_duoc"] is False


def test_main_doi_khong_hoi_duoc_ma_2_va_khong_de_ban_cu_tot(tmp_path, monkeypatch):
    goc = _goc(tmp_path, {"DOI:" + DOI: {"do_duoc": True, "do_luc": "2026-10-01", "ung_vien": [{"pmid": "1"}]}})
    _gia(monkeypatch, {DOI: None})
    assert T.main(["--ghi", "--goc", str(goc)]) == 2
    rec = _doc(goc)["ket"]["DOI:" + DOI]
    assert rec["do_duoc"] is True and rec["ung_vien"] == [{"pmid": "1"}], "không hỏi được KHÔNG đè bản cũ đã hỏi được"


def test_main_doi_da_tim_trong_han_thi_khong_hoi_lai(tmp_path, monkeypatch):
    goc = _goc(tmp_path, {"DOI:" + DOI: {"do_duoc": True, "do_luc": dt.date.today().isoformat(), "ung_vien": []}})
    hoi: list = []
    _gia(monkeypatch, {DOI: "1"})
    monkeypatch.setattr(T, "doi_sang_pmid", lambda dois, goi=None: hoi.append(list(dois)) or {})
    assert T.main(["--ghi", "--goc", str(goc)]) == 0
    assert hoi == [], "nguồn DOI vừa tìm ⇒ không phân giải lại"
