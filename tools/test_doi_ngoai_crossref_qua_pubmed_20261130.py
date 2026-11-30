#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DOI vắng trên Crossref được xác minh qua PubMed — cổng, sổ xác minh nguồn và kiểm rút bài (30/11/2026).

Vì sao có (đo sống 30/11/2026): 5 DOI trích trong dashboard (tiền tố 10.19723 · 10.22037 · 10.26355 · 10.36131 ·
10.7417) trả Crossref 404 nên cổng `--online` gọi chúng là «nghi DOI bịa/sai» và sổ không bao giờ nhận, dù mỗi DOI có
ĐÚNG MỘT bản ghi PubMed mà chính PubMed ghi trùng DOI. Một URL ADA (diabetesjournals.org, HTTP 403 với truy cập tự động)
trùng từng ký tự với trang đích Crossref đăng ký cho DOI của CÙNG mục mà vẫn «chưa xác minh».

Định danh trong tệp là TỔNG HỢP (DOI dưới tiền tố thử nghiệm 10.5555 của Crossref; PMID dải 3999xxxx) — không trỏ bài
thật nào. Ngoại tuyến 100%: `source_urlopen` là bộ định tuyến giả; chuỗi rút bài/Crossref là hàm giả; sổ nằm trong
tmp_path. Mỗi chốt được kiểm đột biến (ghi ở cuối tệp). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import io
import json
import sys
import types
import urllib.error
import urllib.parse
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VD_NGUON = ROOT / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
VD_DARK = ROOT / "sync" / "skills" / "dark-analyst" / "tools" / "verify_dashboard.py"
SX_NGUON = ROOT / "tools" / "so_xac_minh_nguon.py"

DOI = "10.5555/doi-ngoai-crossref-2026"
PMID = "39990101"
DOI_CR = "10.5555/doi-co-tren-crossref-2026"
TEN = "WebDashboard_EBM_VanDeCuThe_Thu_20261130.html"
URL_DICH = "https://journals.example.org/care/article/49/Supplement_1/S216/163933/10-Thu-Nghiem"


def _nap(ten: str, duong: Path):
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


VD = _nap("vd_doi_qua_pubmed_3011", VD_NGUON)
S = _nap("sx_doi_qua_pubmed_3011", SX_NGUON)


# ── Bộ giả HTTP ──────────────────────────────────────────────────────────────────────────────────────────────────────

class _PhanHoi(io.BytesIO):
    def __init__(self, than, loai="application/json"):
        super().__init__((than if isinstance(than, str) else json.dumps(than)).encode("utf-8"))
        self.headers = {"content-type": loai}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def _loi_http(url, ma):
    return urllib.error.HTTPError(url, ma, "giả", {}, None)


def _esearch(ids, count=None):
    return {"esearchresult": {"count": str(len(ids) if count is None else count), "idlist": list(ids)}}


def _esummary(pmid, doi, tieu_de="Bài thử nghiệm tổng hợp"):
    rec = {"uid": pmid, "title": tieu_de, "pubdate": "2026 Mar", "pubtype": ["Journal Article"],
           "articleids": [{"idtype": "pubmed", "value": pmid}] + ([{"idtype": "doi", "value": doi}] if doi else [])}
    return {"result": {"uids": [pmid], pmid: rec}}


class _Mang:
    """Định tuyến theo chuỗi con của URL; ghi lại mọi URL đã gọi. Phần tử là dict/str (trả 200), int (HTTPError) hoặc
    ngoại lệ (ném ra). URL không có trong bảng ⇒ AssertionError (test không được gọi mạng ngoài kịch bản)."""

    def __init__(self, bang):
        self.bang = bang
        self.da_goi = []

    def __call__(self, url, timeout=15):
        self.da_goi.append(url)
        for khoa, tra in self.bang.items():
            if khoa in url:
                if isinstance(tra, int):
                    raise _loi_http(url, tra)
                if isinstance(tra, BaseException):
                    raise tra
                return _PhanHoi(tra)
        raise AssertionError("gọi mạng ngoài kịch bản: " + url)

    def goi(self, chuoi):
        return [u for u in self.da_goi if chuoi in u]


@pytest.fixture(autouse=True)
def _sach_bo_nho():
    VD._DOI_CUA_PMID.clear()
    VD._PMID_CUA_DOI_QUA_PUBMED.clear()
    yield
    VD._DOI_CUA_PMID.clear()
    VD._PMID_CUA_DOI_QUA_PUBMED.clear()


def _chay(monkeypatch, bang, doi=DOI):
    mang = _Mang(bang)
    monkeypatch.setattr(VD, "source_urlopen", mang)
    monkeypatch.setattr(VD.time, "sleep", lambda *_a: None)
    return VD.verify_doi_online(doi, retries=0), mang


# ── 1. Cổng: verify_doi_online ───────────────────────────────────────────────────────────────────────────────────────

def test_crossref_404_pubmed_dung_mot_pmid_dung_doi_thi_nhan(monkeypatch):
    (ok, mo_ta), mang = _chay(monkeypatch, {"api.crossref.org": 404, "esearch.fcgi": _esearch([PMID]),
                                            "esummary.fcgi": _esummary(PMID, DOI)})
    assert ok is True
    assert PMID in mo_ta and "Crossref 404" in mo_ta
    assert VD.nguon_xac_minh_doi(DOI) == ("pubmed", PMID)
    term = urllib.parse.unquote(mang.goi("esearch.fcgi")[0].split("term=", 1)[1])
    assert term == '"%s"[doi]' % DOI, "phải hỏi đúng cụm DOI trong ngoặc kép với thẻ [doi]"


def test_khop_doi_khong_phan_biet_hoa_thuong(monkeypatch):
    (ok, _), _m = _chay(monkeypatch, {"api.crossref.org": 404, "esearch.fcgi": _esearch([PMID]),
                                      "esummary.fcgi": _esummary(PMID, DOI)}, doi=DOI.upper())
    assert ok is True
    assert VD.nguon_xac_minh_doi(DOI.upper()) == ("pubmed", PMID)


@pytest.mark.parametrize("ten,bang,ly_do", [
    ("0 kết quả", {"esearch.fcgi": _esearch([])}, "0 bản ghi"),
    ("2 kết quả", {"esearch.fcgi": _esearch([PMID, "39990102"])}, "2 bản ghi"),
    ("count lệch idlist", {"esearch.fcgi": _esearch([PMID], count=25)}, "báo 25 bản ghi"),
    ("DOI PubMed khác", {"esearch.fcgi": _esearch([PMID]), "esummary.fcgi": _esummary(PMID, "10.5555/bai-khac")},
     "không phải DOI cần kiểm"),
    ("PubMed không ghi DOI", {"esearch.fcgi": _esearch([PMID]), "esummary.fcgi": _esummary(PMID, None)},
     "PubMed không ghi DOI"),
    ("esearch lỗi mạng", {"esearch.fcgi": urllib.error.URLError("mất mạng")}, "esearch lỗi"),
    ("esearch 503", {"esearch.fcgi": 503}, "esearch lỗi"),
    ("esearch trang chặn HTML", {"esearch.fcgi": "<html>Blocked Diagnostic</html>"}, "esearch lỗi"),
    ("PMID không đọc được", {"esearch.fcgi": _esearch([PMID]), "esummary.fcgi": 503,
                             "europepmc": urllib.error.URLError("mất mạng")}, "không đọc được bản ghi"),
])
def test_pubmed_khong_xac_nhan_thi_giu_false_cua_crossref(monkeypatch, ten, bang, ly_do):
    """Mọi đường không nhận được ⇒ GIỮ False (Crossref 404) — không bao giờ hạ thành None («không biết»)."""
    (ok, mo_ta), _m = _chay(monkeypatch, {"api.crossref.org": 404, **bang})
    assert ok is False, ten
    assert "Crossref (404)" in mo_ta and ly_do in mo_ta, (ten, mo_ta)
    assert VD.nguon_xac_minh_doi(DOI) == ("crossref", "")


def test_crossref_200_khong_hoi_pubmed_va_xoa_dau_vet_cu(monkeypatch):
    VD._PMID_CUA_DOI_QUA_PUBMED[DOI] = PMID  # dấu vết của một lần trước
    (ok, mo_ta), mang = _chay(monkeypatch, {"api.crossref.org": {"message": {"title": ["Tiêu đề Crossref"]}}})
    assert (ok, mo_ta) == (True, "Tiêu đề Crossref")
    assert not mang.goi("eutils"), "Crossref đã nhận thì không hỏi PubMed"
    assert VD.nguon_xac_minh_doi(DOI) == ("crossref", "")


@pytest.mark.parametrize("ma", [500, 503, 429])
def test_crossref_loi_tam_thoi_van_la_none_khong_hoi_pubmed(monkeypatch, ma):
    (ok, _), mang = _chay(monkeypatch, {"api.crossref.org": ma})
    assert ok is None
    assert not mang.goi("eutils"), "chỉ 404 (Crossref TỪ CHỐI rõ) mới mở đường PubMed"


def test_khong_phai_doi_thi_khong_hoi_pubmed(monkeypatch):
    mang = _Mang({})
    monkeypatch.setattr(VD, "source_urlopen", mang)
    assert VD.tra_pmid_theo_doi("khong-phai-doi")[0] is None
    assert mang.da_goi == []


def test_ban_dark_analyst_trung_byte():
    assert VD_DARK.read_bytes() == VD_NGUON.read_bytes()


# ── 2. Sổ: xac_minh_mot ghi ĐÚNG đường nhận ─────────────────────────────────────────────────────────────────────────

class _VdPubmed:
    @staticmethod
    def verify_doi_online(doi, *a, **k):
        return True, "tiêu đề giả"

    @staticmethod
    def nguon_xac_minh_doi(doi):
        return "pubmed", PMID


class _VdCu:
    """`verify_dashboard` cũ: chưa có `nguon_xac_minh_doi`."""

    @staticmethod
    def verify_doi_online(doi, *a, **k):
        return True, "tiêu đề giả"


def test_xac_minh_mot_doi_qua_pubmed_ghi_nguon_va_pmid():
    bg = S.xac_minh_mot("doi:" + DOI, _VdPubmed)
    assert bg["nguon_xac_minh"] == "pubmed" and bg["pmid_xac_minh"] == PMID


def test_xac_minh_mot_url_doi_qua_pubmed_ghi_nguon_va_pmid():
    bg = S.xac_minh_mot("url:https://doi.org/" + DOI, _VdPubmed)
    assert bg["doi_rut_tu_url"] == DOI
    assert bg["nguon_xac_minh"] == "pubmed" and bg["pmid_xac_minh"] == PMID


def test_vd_cu_khong_co_ham_nguon_van_la_crossref():
    bg = S.xac_minh_mot("doi:" + DOI, _VdCu)
    assert bg["nguon_xac_minh"] == "crossref" and "pmid_xac_minh" not in bg


@pytest.mark.parametrize("tra", [("pubmed", "abc"), ("pubmed", ""), ("lạ", PMID), "chuỗi", None, RuntimeError("hỏng")])
def test_ham_nguon_tra_la_thi_khong_doan_pmid(tra):
    class _Vd(_VdCu):
        @staticmethod
        def nguon_xac_minh_doi(doi):
            if isinstance(tra, BaseException):
                raise tra
            return tra

    bg = S.xac_minh_mot("doi:" + DOI, _Vd)
    assert bg["nguon_xac_minh"] == "crossref" and "pmid_xac_minh" not in bg


# ── 3. Sổ: kiểm rút bài DOI qua chuỗi 3 tầng của PMID ───────────────────────────────────────────────────────────────

def _iso(ngay_truoc=0):
    return (dt.datetime.now() - dt.timedelta(days=ngay_truoc)).isoformat(timespec="seconds")


def _bg_pm(**kw):
    d = {"loai": "doi", "gia_tri": DOI, "xac_minh_luc": _iso(1), "nguon_xac_minh": "pubmed", "pmid_xac_minh": PMID,
         "cac_dashboard": [TEN]}
    d.update(kw)
    return d


def _gia_cr(monkeypatch, hoi_cr, tra="ok"):
    pkg = types.ModuleType("app")
    pkg.__path__ = []
    src = types.ModuleType("app.sources")
    src.__path__ = []
    cr = types.ModuleType("app.sources.crossref_retraction")

    class _CR:
        def __init__(self, mailto=""):
            pass

        def check(self, dois):
            hoi_cr.extend(dois)
            return {d: {"status": tra} for d in dois}

    cr.CrossrefRetraction = _CR
    for ten, mod in (("app", pkg), ("app.sources", src), ("app.sources.crossref_retraction", cr)):
        monkeypatch.setitem(sys.modules, ten, mod)
    monkeypatch.setattr(Path, "exists",
                        lambda self, _g=Path.exists: True if str(self).endswith("crossref_retraction.py") else _g(self))


def _chuoi(monkeypatch, tra):
    hoi = []
    monkeypatch.setattr(S, "kiem_rut_bai", lambda ps: hoi.extend(ps) or {p: dict(tra) for p in ps})
    return hoi


def test_theo_doi_tach_doi_pubmed_khoi_crossref_va_go_nghi_ma(monkeypatch):
    hoi_cr = []
    _gia_cr(monkeypatch, hoi_cr)
    hoi_pm = _chuoi(monkeypatch, {"status": "ok", "source": "pubmed"})
    monkeypatch.setattr(S, "ghi_so", lambda so: None)
    muc = {"doi:" + DOI: _bg_pm(ghi_chu_rut="unresolved", kiem_rut_luc=_iso(2), nghi_ma=True),
           "doi:" + DOI_CR: {"loai": "doi", "gia_tri": DOI_CR, "xac_minh_luc": _iso(1), "nguon_xac_minh": "crossref",
                             "cac_dashboard": [TEN]}}
    S.kiem_rut_bai_theo_doi(muc, {"doi:" + DOI: {TEN}, "doi:" + DOI_CR: {TEN}}, {"muc": muc})
    assert hoi_pm == [PMID], "DOI PubMed xác nhận phải đi chuỗi 3 tầng của PMID"
    assert hoi_cr == [DOI_CR], "DOI PubMed xác nhận không được đưa sang Crossref (chỉ ra «unresolved»)"
    bg = muc["doi:" + DOI]
    assert bg["ghi_chu_rut"] == "ok" and bg["kiem_rut_qua_pmid"] == PMID
    assert "nghi_ma" not in bg and PMID in bg["nghi_ma_da_go"]["ly_do"]
    assert S.con_hieu_luc(bg) == (True, "")
    assert not S._la_chua_phan_xu(bg)


def test_theo_doi_chuoi_tra_rut_bai_thi_ghi_da_rut(monkeypatch):
    _chuoi(monkeypatch, {"status": "retracted", "retract_and_replace": False, "notice_ids": ["39990199"]})
    monkeypatch.setattr(S, "ghi_so", lambda so: None)
    muc = {"doi:" + DOI: _bg_pm()}
    S.kiem_rut_bai_theo_doi(muc, {"doi:" + DOI: {TEN}}, {"muc": muc})
    bg = muc["doi:" + DOI]
    assert bg["da_rut"] is True and bg["rut_va_thay"] is False and bg["ghi_chu_rut"] == "retracted"
    assert bg["thong_bao_ids"] == ["39990199"]
    assert S.con_hieu_luc(bg) == (False, "ĐÃ BỊ RÚT")


@pytest.mark.parametrize("tt,co", [("expression_of_concern", "quan_ngai"), ("unresolved", "nghi_ma")])
def test_theo_doi_eoc_va_unresolved_gan_co(monkeypatch, tt, co):
    _chuoi(monkeypatch, {"status": tt})
    monkeypatch.setattr(S, "ghi_so", lambda so: None)
    muc = {"doi:" + DOI: _bg_pm()}
    S.kiem_rut_bai_theo_doi(muc, {"doi:" + DOI: {TEN}}, {"muc": muc})
    assert muc["doi:" + DOI][co] is True and muc["doi:" + DOI]["ghi_chu_rut"] == tt


@pytest.mark.parametrize("tt", ["unknown_fetch_error", "unknown_mock_or_no_email", "", "trang_thai_moi_la"])
def test_theo_doi_trang_thai_la_giu_chua_kiem(monkeypatch, tt):
    _chuoi(monkeypatch, {"status": tt})
    monkeypatch.setattr(S, "ghi_so", lambda so: None)
    muc = {"doi:" + DOI: _bg_pm(nghi_ma=True)}
    S.kiem_rut_bai_theo_doi(muc, {"doi:" + DOI: {TEN}}, {"muc": muc})
    bg = muc["doi:" + DOI]
    assert "kiem_rut_luc" not in bg and "ghi_chu_rut" not in bg, "không tra được ⇒ KHÔNG ghi gì (luật bất đối xứng)"
    assert bg["nghi_ma"] is True, "không tra được thì không có căn cứ gỡ cờ"
    assert S.con_hieu_luc(bg)[0] is False


@pytest.mark.parametrize("tt", ["ok", "unresolved", "expression_of_concern"])
def test_theo_doi_khong_ha_ban_ghi_da_rut(monkeypatch, tt):
    _chuoi(monkeypatch, {"status": tt, "source": "pubmed"})
    monkeypatch.setattr(S, "ghi_so", lambda so: None)
    moc = _iso(45)
    muc = {"doi:" + DOI: _bg_pm(da_rut=True, ghi_chu_rut="retracted", kiem_rut_luc=moc)}
    S.kiem_rut_bai_theo_doi(muc, {"doi:" + DOI: {TEN}}, {"muc": muc})
    bg = muc["doi:" + DOI]
    assert bg["da_rut"] is True and bg["ghi_chu_rut"] == "retracted" and bg["kiem_rut_luc"] == moc
    assert bg["kiem_khong_xac_nhan"]["ket_qua"] == tt


@pytest.fixture
def so_tam(tmp_path, monkeypatch):
    p = tmp_path / ".so-xac-minh-nguon.json"
    monkeypatch.setattr(S, "SO", p)

    def ghi(muc):
        p.write_text(json.dumps({"phien_ban": 1, "muc": muc}, ensure_ascii=False), encoding="utf-8")

    def doc():
        return json.loads(p.read_text(encoding="utf-8"))["muc"]

    return ghi, doc


def test_kiem_rut_lai_dich_danh_doi_pubmed_di_chuoi_pmid(monkeypatch, so_tam):
    ghi, doc = so_tam
    ghi({"doi:" + DOI: _bg_pm()})
    hoi_cr = []
    monkeypatch.setattr(S, "kiem_rut_doi", lambda ds: hoi_cr.extend(ds) or {})
    hoi_pm = _chuoi(monkeypatch, {"status": "ok", "source": "europepmc"})
    S.kiem_rut_lai_dich_danh(["doi:" + DOI])
    assert hoi_pm == [PMID] and hoi_cr == []
    assert doc()["doi:" + DOI]["ghi_chu_rut"] == "ok"


def test_quet_ledger_hub_doi_pubmed_di_chuoi_pmid(tmp_path, monkeypatch):
    goc = tmp_path / "goc"
    (goc / "tools").mkdir(parents=True)
    for ten in ("so_xac_minh_nguon.py", "ban_sao_tran.py"):
        (goc / "tools" / ten).write_bytes((ROOT / "tools" / ten).read_bytes())
    (goc / "EBM_MASTER").mkdir()
    (goc / "EBM_MASTER" / "EBM_MASTER.json").write_text(json.dumps({"evidence_cards": [
        {"source": {"doi": DOI}}, {"source": {"doi": DOI_CR}}]}), encoding="utf-8")
    (goc / "EBM-Dashboards").mkdir()
    so = goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json"
    so.write_text(json.dumps({"phien_ban": 1, "muc": {"doi:" + DOI: _bg_pm()}}), encoding="utf-8")
    hoi_cr, hoi_chain = [], []
    pkg = types.ModuleType("app")
    pkg.__path__ = []
    src = types.ModuleType("app.sources")
    src.__path__ = []
    cr = types.ModuleType("app.sources.crossref_retraction")
    rc = types.ModuleType("app.sources.retraction_chain")

    class _CR:
        def __init__(self, mailto=""):
            pass

        def check(self, dois):
            hoi_cr.extend(dois)
            return {d: {"status": "ok"} for d in dois}

    class _RC:
        def check(self, pmids):
            hoi_chain.extend(pmids)
            return {p: {"status": "ok", "source": "pubmed"} for p in pmids}

    cr.CrossrefRetraction, rc.RetractionChain = _CR, _RC
    for ten, mod in (("app", pkg), ("app.sources", src), ("app.sources.crossref_retraction", cr),
                     ("app.sources.retraction_chain", rc)):
        monkeypatch.setitem(sys.modules, ten, mod)
    sx = _nap("sx_hub_doi_pm_" + tmp_path.name, goc / "tools" / "so_xac_minh_nguon.py")
    monkeypatch.setattr(sx, "kiem_rut_bai", lambda ps: hoi_chain.extend(ps) or {p: {"status": "ok", "source": "pubmed"}
                                                                                 for p in ps})
    sx.quet_ledger_hub(1)
    muc = json.loads(so.read_text(encoding="utf-8"))["muc"]
    assert hoi_cr == [DOI_CR], "DOI PubMed xác nhận không được hỏi Crossref trong lượt hub"
    assert hoi_chain == [PMID]
    assert muc["doi:" + DOI]["ghi_chu_rut"] == "ok" and muc["doi:" + DOI]["kiem_rut_qua_pmid"] == PMID


# ── 4. Sổ: URL là trang đích Crossref của DOI CÙNG mục ─────────────────────────────────────────────────────────────

def _vd_trang_dich(url_dich, links=()):
    class _Vd:
        @staticmethod
        def verify_url_online(url, *a, **k):
            return None, "lỗi mạng: HTTP Error 403: Forbidden"

        @staticmethod
        def source_urlopen(url, timeout=15):
            assert "api.crossref.org/works/" in url
            return _PhanHoi({"message": {"title": ["Tiêu đề thử"], "resource": {"primary": {"URL": url_dich}},
                                         "link": [{"URL": x} for x in links]}})
    return _Vd


def test_url_trung_trang_dich_crossref_cua_doi_cung_muc_thi_nhan():
    bg = S.xac_minh_mot("url:" + URL_DICH, _vd_trang_dich(URL_DICH), {DOI_CR})
    assert bg["nguon_xac_minh"] == "crossref_trang_dich" and bg["doi_trang_dich"] == DOI_CR
    assert S.con_hieu_luc(bg) == (False, "chưa kiểm rút bài lần nào"), "URL nhận qua DOI phải chịu kiểm rút bài của DOI"


def test_url_chi_khac_dau_gach_cuoi_hoa_host_va_fragment_van_nhan():
    u = URL_DICH.replace("https://journals.example.org", "https://Journals.Example.org") + "/#tom-tat"
    assert S.xac_minh_mot("url:" + u, _vd_trang_dich(URL_DICH), {DOI_CR})["doi_trang_dich"] == DOI_CR


@pytest.mark.parametrize("ten,url_dich,links", [
    ("bài khác cùng tên miền", URL_DICH.replace("163933", "163934"), ()),
    ("đường dẫn khác hoa/thường", URL_DICH.replace("Thu-Nghiem", "thu-nghiem"), ()),
    ("chỉ trùng link toàn văn", "https://journals.example.org/khac", (URL_DICH,)),
    ("không có trang đích chính, chỉ link toàn văn trùng", "", (URL_DICH,)),
    ("Crossref không có trang đích", "", ()),
])
def test_url_khong_trung_trang_dich_chinh_thi_khong_nhan(ten, url_dich, links):
    assert S.xac_minh_mot("url:" + URL_DICH, _vd_trang_dich(url_dich, links), {DOI_CR}) is None, ten


def test_url_khong_co_doi_cung_muc_thi_khong_nhan():
    assert S.xac_minh_mot("url:" + URL_DICH, _vd_trang_dich(URL_DICH)) is None


def test_gom_nguon_dien_doi_cung_muc(tmp_path):
    p = tmp_path / TEN
    p.write_text("<script>const DATA = {meta:{}, items:[{id:'ITEM-01', pmid:'%s', doi:'%s', url:'%s'},"
                 "{id:'ITEM-02', url:'https://khac.example.org/x'}]};\n// HẾT KHỐI DATA\n</script>"
                 % (PMID, DOI_CR, URL_DICH), encoding="utf-8")
    assert "url:" + URL_DICH in S.gom_nguon([p], VD)
    assert S.gom_doi_cung_muc([p], VD) == {"url:" + URL_DICH: {DOI_CR}}, "chỉ URL đi cùng DOI hợp lệ của CÙNG mục"


def test_theo_doi_kiem_rut_url_qua_doi_trang_dich(monkeypatch):
    hoi_cr = []
    _gia_cr(monkeypatch, hoi_cr)
    monkeypatch.setattr(S, "ghi_so", lambda so: None)
    k = "url:" + URL_DICH
    muc = {k: {"loai": "url", "gia_tri": URL_DICH, "xac_minh_luc": _iso(1), "nguon_xac_minh": "crossref_trang_dich",
               "doi_trang_dich": DOI_CR, "cac_dashboard": [TEN]}}
    S.kiem_rut_bai_theo_doi(muc, {k: {TEN}}, {"muc": muc})
    assert hoi_cr == [DOI_CR] and muc[k]["ghi_chu_rut"] == "ok"
    assert S.con_hieu_luc(muc[k]) == (True, "")


# Kiểm đột biến (30/11/2026, mỗi đột biến làm ĐỎ ít nhất một test ở trên rồi phục hồi xanh):
#  verify_dashboard: bỏ `len(ids) != 1` · bỏ so DOI PubMed với DOI cần kiểm · bỏ kiểm `count` · trả None thay False khi
#    PubMed không nhận · hỏi PubMed cả khi Crossref 5xx · không xoá `_PMID_CUA_DOI_QUA_PUBMED` đầu hàm · bỏ ngoặc kép
#    quanh DOI trong term.
#  so_xac_minh_nguon: `_gan_nguon_doi` luôn «crossref» · bỏ rào isdigit · `kiem_rut_bai_theo_doi` đưa mọi DOI sang
#    Crossref · bỏ whitelist trạng thái · bỏ `giu_phan_quyet_da_rut` · không gỡ `nghi_ma` khi «ok» · `quet_ledger_hub`
#    không tách DOI PubMed · `_chuan_url` hạ chữ đường dẫn · nhận cả `link` toàn văn · `con_hieu_luc` bỏ `doi_trang_dich`
#    · `lenh_quet` không truyền DOI cùng mục · `gom_doi_cung_muc` bỏ điều kiện DOI hợp lệ · `kiem_rut_lai_dich_danh`
#    đưa DOI PubMed sang Crossref · so trang đích bỏ `_chuan_url`.


def test_lenh_quet_nhan_url_qua_doi_cung_muc(tmp_path, monkeypatch, so_tam):
    """Tích hợp: `lenh_quet` gom DOI cùng mục và truyền vào `xac_minh_mot` — URL 403 nhận qua trang đích Crossref."""
    _ghi, doc = so_tam
    _ghi({})
    p = tmp_path / TEN
    p.write_text("<script>const DATA = {meta:{}, items:[{id:'ITEM-01', pmid:'%s', doi:'%s', url:'%s', references:[]}]};\n"
                 "// HẾT KHỐI DATA\n</script>" % (PMID, DOI_CR, URL_DICH), encoding="utf-8")
    vd = _nap("vd_quet_trang_dich_" + tmp_path.name, VD_NGUON)
    monkeypatch.setattr(vd, "verify_pmid_online", lambda pm, *a, **k: (True, "tiêu đề", "2026"))
    monkeypatch.setattr(vd, "verify_doi_online", lambda d, *a, **k: (True, "tiêu đề"))
    monkeypatch.setattr(vd, "verify_url_online", lambda u, *a, **k: (None, "lỗi mạng: HTTP Error 403: Forbidden"))
    monkeypatch.setattr(vd, "source_urlopen", _vd_trang_dich(URL_DICH).source_urlopen)
    monkeypatch.setattr(S, "_nap_verify_dashboard", lambda: vd)
    monkeypatch.setattr(S, "kiem_rut_bai_theo_doi", lambda muc, nguon, so: None)
    monkeypatch.setattr(S, "kiem_rut_bai", lambda ps: {})
    S.lenh_quet([p], 1)
    bg = doc()["url:" + URL_DICH]
    assert bg["nguon_xac_minh"] == "crossref_trang_dich" and bg["doi_trang_dich"] == DOI_CR
