"""Chốt I2+I3 (13/12/2026) — HÒM THƯ CLAUDE DUET `tools/nhan_hop_thu_duet.py` + điểm nối «05 Claude Duet/» của `xuat_obsidian.py`.

Yêu cầu của bác sĩ (việc «Kiểm Obsidian và EndNote», 12/12/2026): schema ebm.hop_thu_duet/1 · cờ EBM_HOP_THU_DUET tắt mặc định ·
gói thiếu chủ đề hoặc mã khoảng trống/vấn đề ⇒ từ chối · một lượt = một giao dịch (lô → EndNote khoá, chạy khô → đối chiếu ba nơi →
sinh lại vault một lần) · test schema, PII, PMID giả, trùng, idempotent.

Dữ liệu GIẢ (hòm thư tạm, vault tạm, HOME giả, PubMed/Crossref/EndNote giả) — không mạng, không vault thật, không EndNote thật.
Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_hop_thu_duet_20261213.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import io
import json
import sys
import urllib.error
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


H = _nap("nhan_hop_thu_duet_t", "nhan_hop_thu_duet.py")
HOM_NAY = dt.date(2026, 12, 13)
SDT = "0912345678"
EMAIL = "nguoi.benh@vidu.vn"


# ───────────────────────────── dữ liệu giả ─────────────────────────────
def SO_KT():
    return {"muc": {"KT-aaaaaaaaaa": {"slug": "A_20261201", "chu_de": "A"}, "KT-bbbbbbbbbb": {"slug": "B_20261201", "chu_de": "B"}},
            "nhom": {"KTN-aaaaaaaaaa": {"chu_de": ["A_20261201"], "muc": ["KT-aaaaaaaaaa"]}}}


VAN_DE = {"Vấn đề A": "A_20261201", "Vấn đề B": "B_20261201"}


def NC(so_kt=..., vault=..., van_de=...):
    return H.ngu_canh(SO_KT() if so_kt is ... else so_kt, {"A_20261201", "B_20261201"} if vault is ... else vault,
                      dict(VAN_DE) if van_de is ... else van_de)


def GOI(**ghi_de):
    g = {"schema": H.SCHEMA, "ma_goi": "DUET-20261213-ab12", "chu_de": "A_20261201", "ma_khoang_trong": ["KT-aaaaaaaaaa"],
         "trich_dan": [{"pmid": "111", "doi": "10.1000/xyz1", "ghi_chu": "RCT đa trung tâm"}, {"pmid": "222"}],
         "ghi_chu": "Gợi ý từ buổi đọc báo", "nguon": "Claude Duet", "tao_luc": "2026-12-13T09:00+07:00"}
    g.update(ghi_de)
    return {k: v for k, v in g.items() if v is not None}


def tra_pm_gia(pmids):
    return {p: ({"co": False, "doi": None} if p.startswith("9999") else {"co": True, "doi": "10.1000/xyz1" if p == "111" else None})
            for p in pmids}


def tra_cr_gia(dois):
    return {d: {"co": not d.endswith("gia")} for d in dois}


def doc_tho_gia(tran):
    """Cảm biến EndNote giả theo ĐÚNG hợp đồng của `tra_dinh_danh`: nhận định danh TRẦN, trả khoá trần (mọi định danh đều có khoá)."""
    co = {"111": [{"rec": 1}], "222": [{"rec": 2, "thung_rac": True}]}
    return {"do_duoc": True, "ban_ghi": {t: co.get(t, []) for t in tran}}


def doc_en_gia(ids):
    return H.doc_endnote_theo_khoa(ids, doc_tho_gia)


class VaultGia:
    """Bước ⑥ giả: đếm số lần gọi, chép sổ mà nó nhận được, trả mã định sẵn."""

    def __init__(self, ma=0):
        self.ma, self.goi, self.so = ma, [], []

    def __call__(self, duong, ap_dung):
        self.goi.append(ap_dung)
        self.so.append(Path(duong).read_bytes())
        return self.ma


def _hop_thu(goc: Path, tep: dict[str, object]) -> Path:
    vao = goc / H.TEN_HOP_THU / H.THU_MUC_VAO
    vao.mkdir(parents=True, exist_ok=True)
    for ten, v in tep.items():
        (vao / ten).write_text(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False), encoding="utf-8")
    return vao


def _luot(goc, ap_dung=True, vault=None, kiem_khoa=lambda: "", doc_en=doc_en_gia, tra_pm=tra_pm_gia, nc=None, vn=...):
    return H.mot_luot(goc, ap_dung=ap_dung, hom_nay=HOM_NAY, nc=nc or NC(), vault_nguon={"PMID 111"} if vn is ... else vn,
                      tra_pm=tra_pm, tra_cr=tra_cr_gia, kiem_khoa=kiem_khoa, doc_en=doc_en,
                      chay_vault=vault if vault is not None else VaultGia(), env={})


# ───────────────────────────── cờ ─────────────────────────────
def test_co_tat_mac_dinh_bien_moi_truong_thang_loi_khai(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    assert H.bat({}, home) == (False, "")
    (home / ".ebm-obsidian-vault.json").write_text(json.dumps({"hop_thu_duet": True}), encoding="utf-8")
    assert H.bat({}, home)[0] is True
    assert H.bat({H.BIEN_CO: "tat"}, home)[0] is False, "biến môi trường thắng lời khai"
    (home / ".ebm-obsidian-vault.json").write_text(json.dumps({"hop_thu_duet": "true"}), encoding="utf-8")
    assert H.bat({}, home)[0] is False, "khoá khai phải đúng kiểu true"
    b, loi = H.bat({H.BIEN_CO: "co le"}, home)
    assert b is False and "không hợp lệ" in loi


def test_main_co_tat_khong_lam_gi(monkeypatch, capsys):
    monkeypatch.setenv(H.BIEN_CO, "tat")
    assert H.main([]) == 0
    assert "TẮT" in capsys.readouterr().out
    monkeypatch.setenv(H.BIEN_CO, "hong")
    assert H.main([]) == 2, "cờ hỏng báo hỏng, không im lặng"


# ───────────────────────────── ① schema ─────────────────────────────
def test_goi_hop_le_chuan_hoa():
    k = H.kiem_goi(GOI(chu_de="A"), NC())
    assert k["trang_thai"] == H.TT_HOP_LE and k["ly_do"] == []
    assert k["goi"]["chu_de"] == "A_20261201", "chuỗi chủ đề quy về slug hiện hành"
    assert [t["pmid"] for t in k["goi"]["trich_dan"]] == ["111", "222"]
    assert H.kiem_goi(GOI(ma_khoang_trong="KTN-aaaaaaaaaa"), NC())["trang_thai"] == H.TT_HOP_LE, "mã nhóm KTN cũng nhận"
    assert H.kiem_goi(GOI(ma_khoang_trong=None, ma_van_de="Vấn đề A"), NC())["trang_thai"] == H.TT_HOP_LE, "chỉ mã vấn đề cũng đủ"


@pytest.mark.parametrize("ghi_de, chu", [
    ({"schema": "ebm.hop_thu_duet/2"}, "schema"),
    ({"them": 1}, "trường lạ"),
    ({"ma_goi": "DUET-2026-x"}, "mã gói"),
    ({"ma_goi": None}, "mã gói"),
    ({"trich_dan": [{"pmid": "111", "tac_gia": "X"}]}, "trường lạ"),
    ({"trich_dan": [{"pmid": "PMID111"}]}, "PMID sai khuôn"),
    ({"trich_dan": [{"doi": "doi-khong-hop-le"}]}, "DOI sai khuôn"),
    ({"trich_dan": [{"ghi_chu": "chỉ có chữ"}]}, "thiếu cả PMID lẫn DOI"),
    ({"trich_dan": []}, "thiếu trích dẫn"),
    ({"trich_dan": [{"pmid": str(i)} for i in range(1, 52)]}, "quá 50"),
    ({"ma_khoang_trong": ["KT-XYZ"]}, "sai khuôn"),
    ({"ghi_chu": 5}, "phải là chuỗi"),
    ({"ghi_chu": "x" * 2001}, "quá dài"),
])
def test_schema_dong_sai_khuon_thi_tu_choi(ghi_de, chu):
    k = H.kiem_goi(GOI(**ghi_de), NC())
    assert k["trang_thai"] == H.TT_TU_CHOI and any(chu in x for x in k["ly_do"]), k["ly_do"]
    assert H.kiem_goi([1, 2], NC())["trang_thai"] == H.TT_TU_CHOI


@pytest.mark.parametrize("ghi_de, chu", [
    ({"chu_de": None}, "thiếu chủ đề"),
    ({"chu_de": "  "}, "thiếu chủ đề"),
    ({"ma_khoang_trong": None}, "thiếu mã khoảng trống/vấn đề"),
    ({"ma_khoang_trong": [], "ma_van_de": []}, "thiếu mã khoảng trống/vấn đề"),
    ({"chu_de": "Z_20990101"}, "chủ đề không có"),
    ({"ma_khoang_trong": ["KT-cccccccccc"]}, "không có trong sổ"),
    ({"ma_khoang_trong": ["KT-bbbbbbbbbb"]}, "thuộc chủ đề khác"),
    ({"ma_van_de": ["Vấn đề B"]}, "mã vấn đề thuộc chủ đề khác"),
    ({"ma_van_de": ["Khong_co"]}, "mã vấn đề không có"),
    ({"ma_van_de": ["A_20261201"]}, "mã vấn đề không có"),
])
def test_thieu_chu_de_hoac_ma_sai_thi_tu_choi(ghi_de, chu):
    k = H.kiem_goi(GOI(**ghi_de), NC())
    assert k["trang_thai"] == H.TT_TU_CHOI and any(chu in x for x in k["ly_do"]), k["ly_do"]


def test_chua_do_duoc_danh_muc_thi_cho_khong_tu_choi_oan():
    k = H.kiem_goi(GOI(), NC(so_kt=None, vault=None))
    assert k["trang_thai"] == H.TT_CHO, "không đo được danh mục ≠ chủ đề sai"
    k = H.kiem_goi(GOI(), NC(so_kt=None))
    assert k["trang_thai"] == H.TT_CHO and "sổ khoảng trống" in k["ly_do"][0]
    assert H.kiem_goi(GOI(ma_khoang_trong=None, ma_van_de="Vấn đề A"), NC(so_kt=None))["trang_thai"] == H.TT_HOP_LE
    k = H.kiem_goi(GOI(ma_khoang_trong=None, ma_van_de="Vấn đề A"), NC(van_de=None))
    assert k["trang_thai"] == H.TT_CHO and "hồ sơ vấn đề" in k["ly_do"][0], "không đo được hồ sơ vấn đề ≠ mã sai"


def test_doc_van_de_vault_chi_doc_va_khong_do_duoc_la_none(tmp_path):
    vd = tmp_path / "00 Vấn đề lâm sàng"
    vd.mkdir()
    (vd / "Vấn đề A.md").write_text('---\nloai: "ho-so-van-de"\nchu_de: "A_20261201"\n---\n\n# Vấn đề A\n', encoding="utf-8")
    (vd / "Ghi chú tay.md").write_text("# không thuộc manifest\n", encoding="utf-8")
    tep = ["00 Vấn đề lâm sàng/Vấn đề A.md", "03 Chủ đề/A_20261201.md"]
    truoc = {p: p.read_bytes() for p in vd.iterdir()}
    assert H.doc_van_de_vault(tmp_path, tep, "00 Vấn đề lâm sàng") == {"Vấn đề A": "A_20261201"}, "chỉ trang theo manifest"
    assert {p: p.read_bytes() for p in vd.iterdir()} == truoc, "chỉ đọc"
    assert H.doc_van_de_vault(tmp_path, None, "00 Vấn đề lâm sàng") is None, "manifest vắng ⇒ không đo được"
    assert H.doc_van_de_vault(tmp_path, tep, None) is None, "lớp vấn đề không nạp được ⇒ không đo được"
    assert H.doc_van_de_vault(tmp_path, tep + ["00 Vấn đề lâm sàng/Mất.md"], "00 Vấn đề lâm sàng") is None, "trang mất ⇒ None"
    (vd / "Vấn đề A.md").write_text("---\nloai: \"ho-so-van-de\"\n---\n", encoding="utf-8")
    assert H.doc_van_de_vault(tmp_path, tep, "00 Vấn đề lâm sàng") is None, "thiếu chu_de ⇒ không đoán"
    assert H.doc_van_de_vault(tmp_path, [], "00 Vấn đề lâm sàng") == {}, "đo được và rỗng ≠ không đo được"


# ───────────────────────────── ① PII ─────────────────────────────
def test_pii_tu_choi_chi_neu_loai_khong_chep_gia_tri(tmp_path):
    if H.QP is None:
        pytest.skip("bộ quét PII không nạp được")
    k = H.kiem_goi(GOI(ghi_chu="Gọi lại số %s" % SDT, trich_dan=[{"pmid": "111", "ghi_chu": "hỏi %s" % EMAIL}]), NC())
    assert k["trang_thai"] == H.TT_TU_CHOI and "PII" in k["ly_do"][0]
    assert SDT not in json.dumps(k, ensure_ascii=False) and EMAIL not in json.dumps(k, ensure_ascii=False)
    # PMID/DOI dài không bị nhầm là số điện thoại/CCCD
    assert H.kiem_goi(GOI(trich_dan=[{"pmid": "391234567", "doi": "10.1056/nejmoa2412345"}]), NC())["trang_thai"] == H.TT_HOP_LE
    # cả lượt: giá trị PII không lọt vào sổ, trang vault hay dòng in
    goc = tmp_path / "goc"
    _hop_thu(goc, {"nguyen-van-a.json": GOI(ghi_chu="SĐT %s" % SDT)})
    kq = _luot(goc)
    trang = H.dung_trang(kq["so"])
    ra = io.StringIO()
    H.in_ket_qua(kq, True, ra=lambda s: ra.write(s + "\n"))
    toan_bo = (goc / "state" / H.TEN_SO).read_text(encoding="utf-8") + "".join(trang.values()) + ra.getvalue()
    assert SDT not in toan_bo and "nguyen-van-a" not in toan_bo, "không chép giá trị PII, không in tên tệp hòm thư"


def test_khong_nap_duoc_bo_quet_pii_thi_cho(monkeypatch):
    monkeypatch.setattr(H, "QP", None)
    k = H.kiem_goi(GOI(), NC())
    assert k["trang_thai"] == H.TT_CHO and "PII" in k["ly_do"][0], "fail-closed: gói chưa quét PII không được nhận"


# ───────────────────────────── ③ PMID giả ─────────────────────────────
def _xm(goi, tra_pm=tra_pm_gia, tra_cr=tra_cr_gia):
    ket = [H.kiem_goi(goi, NC())]
    H.xac_minh(ket, tra_pm, tra_cr)
    return ket[0]


def test_pmid_gia_tu_choi_khong_tra_duoc_thi_cho():
    assert _xm(GOI())["trang_thai"] == H.TT_NHAN
    k = _xm(GOI(trich_dan=[{"pmid": "111"}, {"pmid": "99999999"}]))
    assert k["trang_thai"] == H.TT_TU_CHOI and "PMID 99999999" in k["ly_do"][0]
    k = _xm(GOI(), tra_pm=H.khong_mang)
    assert k["trang_thai"] == H.TT_CHO, "không tra được ≠ giả ≠ thật"
    k = _xm(GOI(trich_dan=[{"pmid": "111", "doi": "10.1000/khac"}]))
    assert k["trang_thai"] == H.TT_TU_CHOI and "không khớp" in k["ly_do"][0]
    k = _xm(GOI(trich_dan=[{"doi": "10.1000/gia"}]))
    assert k["trang_thai"] == H.TT_TU_CHOI and "DOI 10.1000/gia" in k["ly_do"][0]
    assert _xm(GOI(trich_dan=[{"doi": "10.1000/that"}]))["trang_thai"] == H.TT_NHAN


class _Tl:
    def __init__(self, body, url="https://eutils.ncbi.nlm.nih.gov/x"):
        self.body, self.url = body, url

    def read(self):
        return self.body

    def geturl(self):
        return self.url

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_tra_pubmed_doc_dung_khuon_esummary_va_thu_lai():
    """Khuôn đo thật 13/12/2026: PMID không có ⇒ «error: cannot get document summary» trong `result`."""
    body = json.dumps({"result": {"uids": ["30267080", "99999999"],
                                  "30267080": {"articleids": [{"idtype": "doi", "value": "10.1001/JAMAONCOL.2018.4070"}]},
                                  "99999999": {"error": "cannot get document summary"}}}).encode()
    lan = []

    def mo(req, timeout):
        lan.append(1)
        if len(lan) == 1:
            raise urllib.error.HTTPError(req.full_url, 503, "bận", {}, None)
        return _Tl(body)
    r = H.tra_pubmed(["30267080", "99999999", "123"], mo=mo, ngu=lambda s: None)
    assert len(lan) == 2, "503 ⇒ thử lại"
    assert r["30267080"] == {"co": True, "doi": "10.1001/jamaoncol.2018.4070"}
    assert r["99999999"] == {"co": False, "doi": None} and r["123"] is None, "vắng trong kết quả ⇒ không tra được, không phải giả"

    def hong(req, timeout):
        raise urllib.error.URLError("mất mạng")
    assert H.tra_pubmed(["111"], mo=hong, ngu=lambda s: None) == {"111": None}
    assert H.tra_pubmed(["111"], mo=lambda req, timeout: _Tl(body, "https://misuse.ncbi.nlm.nih.gov/"),
                        ngu=lambda s: None) == {"111": None}, "NCBI chặn IP ⇒ không tra được"

    def khong_co(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 404, "không có", {}, None)
    assert H.tra_crossref(["10.1/x"], mo=khong_co, ngu=lambda s: None) == {"10.1/x": {"co": False}}


# ───────────────────────────── ② trùng · idempotent ─────────────────────────────
def test_trung_trong_luot_va_voi_so():
    g = GOI()
    ket = [H.kiem_goi(g, NC(), "t1"), H.kiem_goi(dict(g), NC(), "t2"),
           H.kiem_goi(GOI(ghi_chu="khác"), NC(), "t3"), H.kiem_goi(GOI(ma_goi="DUET-20261213-cd34"), NC(), "t4")]
    H.xet_trung(ket, None)
    assert ket[0]["trang_thai"] == H.TT_HOP_LE and ket[1].get("bo_qua"), "bản sao cùng mã cùng nội dung ⇒ bỏ qua"
    assert ket[2]["trang_thai"] == H.TT_TU_CHOI and ket[2].get("theo_tep"), "cùng mã khác nội dung ⇒ từ chối"
    assert ket[3]["trang_thai"] == H.TT_TU_CHOI and "trùng nội dung" in ket[3]["ly_do"][0], "khác mã cùng nội dung ⇒ từ chối"
    so = {"goi": {"DUET-20261213-ab12": {"trang_thai": H.TT_NHAN, "bam": "khac"}}}
    ket = [H.kiem_goi(g, NC(), "t1")]
    H.xet_trung(ket, so)
    assert ket[0]["trang_thai"] == H.TT_TU_CHOI and "đã nhận với nội dung khác" in ket[0]["ly_do"][0]
    k = H.kiem_goi(GOI(trich_dan=[{"pmid": "111"}, {"pmid": "111", "ghi_chu": "lặp"}, {"doi": "10.1000/xyz1", "pmid": "111"}]), NC())
    assert len(k["goi"]["trich_dan"]) == 1, "trích dẫn trùng trong gói gộp làm một"


def test_idempotent_chay_lai_so_khong_doi_va_khong_nhan_lai(tmp_path):
    goc = tmp_path / "goc"
    _hop_thu(goc, {"a.json": GOI(), "b.json": GOI(ma_goi="DUET-20261213-x999", trich_dan=[{"pmid": "99999999"}])})
    v1 = VaultGia()
    kq1 = _luot(goc, vault=v1)
    so1 = (goc / "state" / H.TEN_SO).read_bytes()
    assert kq1["ma"] == 1 and v1.goi == [True] and v1.so == [so1], "MỘT lần sinh vault, đúng sổ sẽ được ghi"
    goi = json.loads(so1)["goi"]
    assert goi["DUET-20261213-ab12"]["trang_thai"] == H.TT_NHAN and goi["DUET-20261213-x999"]["trang_thai"] == H.TT_TU_CHOI
    dem_tra = []
    v2 = VaultGia()
    kq2 = _luot(goc, vault=v2, tra_pm=lambda p: dem_tra.append(p) or tra_pm_gia(p), doc_en=doc_en_gia)
    assert (goc / "state" / H.TEN_SO).read_bytes() == so1, "chạy lại cùng đầu vào ⇒ sổ y hệt từng byte"
    assert [k.get("cu") for k in kq2["ket"] if k["ma_goi"] == "DUET-20261213-ab12"] == [True]
    assert ["111"] not in dem_tra and all("111" not in p for p in dem_tra), "gói đã nhận không xác minh lại"
    assert v2.goi == [True] and v2.so == [so1]
    # gói đã nhận vẫn còn trong sổ dù tệp rời hòm thư
    (goc / H.TEN_HOP_THU / H.THU_MUC_VAO / "a.json").unlink()
    _luot(goc)
    assert "DUET-20261213-ab12" in json.loads((goc / "state" / H.TEN_SO).read_text(encoding="utf-8"))["goi"]


def test_chay_kho_khong_ghi_so_khong_dong_hop_thu(tmp_path):
    goc = tmp_path / "goc"
    vao = _hop_thu(goc, {"a.json": GOI()})
    truoc = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in vao.iterdir()}
    v = VaultGia()
    kq = _luot(goc, ap_dung=False, vault=v)
    assert kq["ma"] == 0 and v.goi == [False], "chạy khô ⇒ vault cũng chạy khô, đúng một lần"
    assert json.loads(v.so[0])["goi"]["DUET-20261213-ab12"]["trang_thai"] == H.TT_NHAN
    assert not (goc / "state").exists(), "chạy khô không ghi sổ"
    assert {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in vao.iterdir()} == truoc, "hòm thư chỉ đọc"


# ───────────────────────────── ④ khoá EndNote · giao dịch ─────────────────────────────
def test_endnote_dang_khoa_huy_ca_luot(tmp_path):
    goc = tmp_path / "goc"
    _hop_thu(goc, {"a.json": GOI()})
    v = VaultGia()
    kq = _luot(goc, vault=v, kiem_khoa=lambda: "một tiến trình khác đang giữ khoá ghi EndNote (pid 1)")
    assert kq["ma"] == 2 and v.goi == [] and not (goc / "state").exists(), "khoá ⇒ huỷ cả lượt, không ghi gì"
    KG = type("KG", (), {"khoa_giao_dien_khac": staticmethod(lambda: None),
                         "kiem_giao_dich_treo": staticmethod(lambda tv: (_ for _ in ()).throw(RuntimeError("treo")))})
    assert "treo" in H.kiem_khoa_endnote(KG, "x.enl")
    KG2 = type("KG2", (), {"khoa_giao_dien_khac": staticmethod(lambda: {"pid": 7}),
                           "kiem_giao_dich_treo": staticmethod(lambda tv: None)})
    assert "pid 7" in H.kiem_khoa_endnote(KG2, "x.enl")
    assert H.kiem_khoa_endnote(None, None) == ""


def test_vault_loi_thi_so_khong_doi_ma_3(tmp_path):
    goc = tmp_path / "goc"
    _hop_thu(goc, {"a.json": GOI()})
    _luot(goc)
    so = (goc / "state" / H.TEN_SO).read_bytes()
    _hop_thu(goc, {"b.json": GOI(ma_goi="DUET-20261213-ef56", ghi_chu="gói mới")})
    kq = _luot(goc, vault=VaultGia(ma=3))
    assert kq["ma"] == 3 and (goc / "state" / H.TEN_SO).read_bytes() == so, "vault lỗi ⇒ sổ cũ giữ nguyên"
    assert [p.name for p in (goc / "state").iterdir()] == [H.TEN_SO], "không để lại sổ tạm"


def test_so_hong_khong_ghi_de(tmp_path):
    goc = tmp_path / "goc"
    _hop_thu(goc, {"a.json": GOI()})
    (goc / "state").mkdir(parents=True)
    (goc / "state" / H.TEN_SO).write_text("{hỏng", encoding="utf-8")
    v = VaultGia()
    kq = _luot(goc, vault=v)
    assert kq["ma"] == 2 and v.goi == [] and (goc / "state" / H.TEN_SO).read_text(encoding="utf-8") == "{hỏng"


# ───────────────────────────── ④⑤ kế hoạch EndNote · đối chiếu ba nơi ─────────────────────────────
def test_ke_hoach_endnote_va_doi_chieu_ba_noi():
    kh = H.ke_hoach_endnote(["pmid:111", "pmid:222", "pmid:333"], doc_en_gia)
    assert kh["tt"] == {"pmid:111": "da_co", "pmid:222": "trong_thung_rac", "pmid:333": "se_nhap"}
    hong = H.ke_hoach_endnote(["pmid:111"], lambda ids: {"do_duoc": False, "ly_do": "tệp .enl vắng"})
    assert hong["tt"] == {"pmid:111": "khong_do_duoc"}, "không đọc được EndNote ⇒ không đo được, KHÔNG phải thiếu"
    g = {"DUET-20261213-ab12": {"trich_dan": [{"pmid": "111", "doi": None}, {"pmid": "222", "doi": None},
                                              {"pmid": "333", "doi": None}]}}
    dc = H.doi_chieu(g, kh, {"PMID 111"})["DUET-20261213-ab12"]
    assert [d["trang_thai"] for d in dc] == ["dong_bo", "trong_thung_rac", "thieu_endnote"]
    assert H.doi_chieu(g, kh, None)["DUET-20261213-ab12"][0]["trang_thai"] == "khong_do_duoc"
    assert H.doi_chieu(g, kh, set())["DUET-20261213-ab12"][0]["trang_thai"] == "thieu_obsidian"
    assert H.nhan_dinh_danh("doi:10.1/a/b") == "DOI 10.1_a_b", "trùng tên hồ sơ nguồn của vault (ten_hub)"


def test_cau_endnote_dung_hop_dong_cam_bien_that(tmp_path):
    """Hợp đồng THẬT: `endnote_suc_khoe.tra_dinh_danh` trên `sdb.eni` giả nhận định danh TRẦN — cầu phải bóc tiền tố `pmid:`/`doi:`.
    Bắt lỗi đo 13/12/2026: khoá có tiền tố đi thẳng xuống cảm biến ⇒ mọi nguồn thành «sẽ nhập» dù có trong EndNote."""
    import sqlite3
    sk = _nap("endnote_suc_khoe_duet_t", "endnote_suc_khoe.py")
    tv = tmp_path / "Lib.enl"
    tv.write_bytes(b"enl")
    sdb = tmp_path / "Lib.Data" / "sdb"
    sdb.mkdir(parents=True)
    kn = sqlite3.connect(sdb / "sdb.eni")
    kn.executescript("""
        CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, title TEXT, year TEXT, accession_number TEXT,
                           electronic_resource_number TEXT);
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
    """)
    kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?)", [
        (1, 0, "A", "2024", "111", ""), (2, 0, "B", "2023", "PMID: 222", ""), (3, 1, "C", "2022", "333", ""),
        (4, 0, "D", "2021", "", "10.1000/ABC")])
    kn.commit()
    kn.close()
    doc = lambda ids: H.doc_endnote_theo_khoa(ids, lambda tran: {"do_duoc": True, "ban_ghi": sk.tra_dinh_danh(tv, tran)})  # noqa: E731
    kh = H.ke_hoach_endnote(["pmid:111", "pmid:222", "pmid:333", "doi:10.1000/abc", "pmid:999"], doc)
    assert kh["tt"] == {"pmid:111": "da_co", "pmid:222": "da_co", "pmid:333": "trong_thung_rac", "doi:10.1000/abc": "da_co",
                        "pmid:999": "se_nhap"}, kh["tt"]
    hong = H.doc_endnote_theo_khoa(["pmid:111"], lambda tran: {"do_duoc": False, "ly_do": "x"})
    assert hong == {"do_duoc": False, "ly_do": "x"}, "không đo được đi nguyên, không bịa bản ghi"


# ───────────────────────────── ⑥ trang vault ─────────────────────────────
def test_trang_vault_thuan_nhan_ung_vien_va_khong_noi_chua_bi_rut(tmp_path):
    goc = tmp_path / "goc"
    _hop_thu(goc, {"a.json": GOI(), "b.json": GOI(ma_goi="DUET-20261213-x999", trich_dan=[{"pmid": "99999999"}])})
    so = _luot(goc)["so"]
    t1 = H.dung_trang(so, {"A_20261201"}, dau={"ebm_sinh_tu_dong": True})
    assert t1 == H.dung_trang(so, {"A_20261201"}, dau={"ebm_sinh_tu_dong": True}), "hàm thuần, tất định"
    assert set(t1) == {"05 Claude Duet/Hòm thư Claude Duet.md", "05 Claude Duet/DUET-20261213-ab12.md"}
    chi_muc, trang = t1["05 Claude Duet/Hòm thư Claude Duet.md"], t1["05 Claude Duet/DUET-20261213-ab12.md"]
    assert chi_muc.startswith("---\nebm_sinh_tu_dong: true\n") and "so_goi_nhan: 1" in chi_muc and "so_goi_tu_choi: 1" in chi_muc
    assert "DUET-20261213-x999" in chi_muc and "PMID 99999999" in chi_muc and "ứng viên — chưa qua cổng" in chi_muc
    assert "../03%20Chủ%20đề/A_20261201.md" in trang and "CHƯA KIỂM" in trang and "Cần bác sĩ kiểm chứng" in trang
    assert "chưa bị rút" not in "".join(t1.values()).lower()
    assert "[có hồ sơ](../04%20Bằng%20chứng/PMID%20111.md)" in trang
    assert "05 Claude Duet/DUET-20261213-x999.md" not in t1, "gói bị từ chối không có trang nội dung"
    rong = H.dung_trang(None, None, "sổ hòm thư không đọc được (ValueError)")
    assert "⚪" in rong["05 Claude Duet/Hòm thư Claude Duet.md"], "sổ hỏng ⇒ nói rõ, không giả là rỗng"


# ───────────────────────────── nối với xuat_obsidian ─────────────────────────────
T0 = _nap("test_skt_cho_duet_t", "test_so_khoang_trong_hop_nhat_20261213.py")
X = T0.X


@pytest.fixture
def vault_that_gia(tmp_path, monkeypatch):
    if X.HTD is None or X.KT is None:
        pytest.skip("lớp hòm thư/khoảng trống không nạp được")
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv(T0.S.BIEN_CO, "tat")
    monkeypatch.delenv(T0.V.BIEN_CO, raising=False)
    monkeypatch.delenv(H.BIEN_SO, raising=False)
    monkeypatch.setenv(H.BIEN_CO, "tat")
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A_20261201.html").write_text(T0._dash([
        T0._muc_dash("111", "Thuốc X giảm tử vong", "apply", "high", "ITEM-01")]), encoding="utf-8")
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    return goc, vault


def test_xuat_obsidian_co_tat_khong_trang_duet_co_bat_dung_mot_so(vault_that_gia, monkeypatch, tmp_path):
    goc, vault = vault_that_gia
    assert T0._chay(goc, vault) == 0
    tep = {p.relative_to(vault).as_posix() for p in vault.rglob("*.md")}
    assert not any(r.startswith(H.THU_MUC_VAULT + "/") for r in tep)
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    assert "hop_thu_duet" not in mf, "cờ tắt ⇒ manifest y hệt trước"
    slug = next(Path(r).stem for r in tep if r.startswith(X.THU_MUC_CHU_DE + "/"))
    van_de = H.doc_van_de_vault(vault, list(mf["tep"]), X.VD.THU_MUC)
    assert van_de and set(van_de.values()) == {slug}, "đọc được hồ sơ vấn đề của chính vault vừa sinh"
    # bật cờ + sổ đã nhận một gói của chủ đề này
    _hop_thu(goc, {"a.json": GOI(chu_de=slug, ma_khoang_trong=None, ma_van_de=sorted(van_de)[0], trich_dan=[{"pmid": "111"}])})
    kq = H.mot_luot(goc, ap_dung=True, hom_nay=HOM_NAY, nc=H.ngu_canh(None, {slug}, van_de), vault_nguon={"PMID 111"},
                    tra_pm=tra_pm_gia, tra_cr=tra_cr_gia, kiem_khoa=lambda: "", doc_en=doc_en_gia,
                    chay_vault=lambda p, ad: 0, env={})
    assert kq["ma"] == 0
    monkeypatch.setenv(H.BIEN_CO, "1")
    assert X.da_cu(vault, goc, T0.BAY_GIO)[0] is True
    assert "hòm thư Claude Duet" in X.da_cu(vault, goc, T0.BAY_GIO)[1]
    assert T0._chay(goc, vault) == 0
    trang = (vault / H.THU_MUC_VAULT / "DUET-20261213-ab12.md").read_text(encoding="utf-8")
    assert "ebm_sinh_tu_dong: true" in trang and "[%s](../03%%20Chủ%%20đề/%s.md)" % (slug, slug) in trang
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    so = json.loads((goc / "state" / H.TEN_SO).read_text(encoding="utf-8"))
    assert mf["hop_thu_duet"]["van_tay"] == so["van_tay"], "một vân tay: manifest = sổ"
    assert X.da_cu(vault, goc, T0.BAY_GIO)[0] is False
    anh = T0._anh_vault(vault)
    assert T0._chay(goc, vault) == 0 and T0._anh_vault(vault) == anh, "chạy lại 0 tệp đổi"
    # sổ TẠM của giao dịch (biến EBM_HOP_THU_DUET_SO) thắng sổ state/
    tam = tmp_path / "tam.json"
    so2 = dict(so, goi={}, van_tay="khac")
    tam.write_text(json.dumps(so2), encoding="utf-8")
    monkeypatch.setenv(H.BIEN_SO, str(tam))
    assert T0._chay(goc, vault) == 0
    assert not (vault / H.THU_MUC_VAULT / "DUET-20261213-ab12.md").exists(), "gói không còn trong sổ ⇒ trang sinh mồ côi bị gỡ"
    # tắt cờ ⇒ cả thư mục sinh được gỡ như mọi tệp sinh mồ côi
    monkeypatch.setenv(H.BIEN_CO, "tat")
    assert T0._chay(goc, vault) == 0
    assert not [p for p in vault.rglob("*.md") if p.relative_to(vault).as_posix().startswith(H.THU_MUC_VAULT + "/")]


def test_noi_day_trang_duet_cung_luot_truoc_quet_pii():
    """Nối dây trên DÒNG THI HÀNH: trang «05 Claude Duet/» được thêm vào `ban_moi` SAU `dung_ban_sao`, TRƯỚC biên quét PII."""
    thi_hanh = [d.strip() for d in (REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8").splitlines()
                if d.strip() and not d.strip().startswith("#")]
    i_dung = next(i for i, d in enumerate(thi_hanh) if d.startswith("ban_moi = dung_ban_sao(duoc, khong"))
    i_htd = next(i for i, d in enumerate(thi_hanh) if d.startswith("htd = chuan_bi_hop_thu(goc)"))
    i_them = next(i for i, d in enumerate(thi_hanh) if d.startswith("ban_moi[rel] = TBO.cua_ra_chu(TBC.chuan_hoa_md(van))"))
    i_pii = next(i for i, d in enumerate(thi_hanh) if d.startswith("ban_moi, ket_pii = ap_quet_pii(ban_moi, che_do_pii)"))
    assert i_dung < i_htd < i_them < i_pii
    assert any(d.startswith('manifest["hop_thu_duet"] = {"van_tay": htd["van_tay"]}') for d in thi_hanh)
