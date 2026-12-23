# -*- coding: utf-8 -*-
"""Chốt cho `tools/hoan_thien_api.py` và phần `tham_dinh_trong_phien.py` nó dựa vào (17/12/2026 — bác sĩ duyệt «Gói 0, Gói
1,gói 2 với Sonnet» · «Gộp Gói 2 và Gói 3 luôn cho giảm chi phí»).

Không mạng, không khoá API: khách API và bộ tính là bản giả. Mỗi chốt khớp một rào:
- ROBINS-I V2 (bản 20/11/2025): đúng SÁU miền, miền 1 không bao giờ «thấp» trơn, tổng thể theo thuật toán (kể cả cộng dồn).
- Đơn vị do API lập chỉ kiểm trên ĐÚNG chữ đã gửi (băm `sha`); kho đổi tệp ⇒ trượt.
- Hiệu số tuyệt đối: kết cục không đạt bị loại ngay khi dựng đơn vị; đơn vị `tuyet_doi` không có `sha` bị từ chối.
- EtD `strong` phải dẫn mục «Áp dụng» có mức chứng cứ vừa/cao hoặc cơ sở quy phạm.
- Một bài chỉ chấm bằng MỘT công cụ; gói theo quyết định; nhãn khai đủ «chưa qua người kiểm» / «cần bác sĩ».
Ngoại tuyến, dữ liệu giả (không PII). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import sys
import types
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


H = _nap("htapi_test", "hoan_thien_api.py")
TD = _nap("tdtp_htapi_test", "tham_dinh_trong_phien.py")
HQ = _nap("hqtd_htapi_test", "trich_hieu_qua_tuyet_doi.py")


class _Calc:
    """Bộ tính giả — cùng công thức Wald (Altman 1998) với clinical_calc.nnt_from_counts."""

    @staticmethod
    def nnt_from_counts(events_control, n_control, events_experimental, n_experimental, alpha=0.05):
        cer, eer = events_control / n_control, events_experimental / n_experimental
        arr = cer - eer
        se = math.sqrt(cer * (1 - cer) / n_control + eer * (1 - eer) / n_experimental)
        return {"cer": cer, "eer": eer, "arr": arr, "arr_ci": [arr - 1.959964 * se, arr + 1.959964 * se]}


def _api():
    def co_nguyen_van(trich, van):
        n = lambda s: re.sub(r"\s+", " ", (s or "")).strip().lower()  # noqa: E731
        return bool(n(trich)) and n(trich) in n(van)

    def doc_json(van):
        m = re.search(r"\{.*\}", van or "", re.S)
        if not m:
            raise ValueError("không có JSON")
        return json.loads(m.group(0))
    return types.SimpleNamespace(tham_so=lambda nd, **kw: dict(kw, noi_dung=nd), doc_json=doc_json,
                                 co_nguyen_van=co_nguyen_van, uoc_toi_da=lambda p, batch=True: 1.0,
                                 uoc_chi_phi=lambda *a, **k: 1.0)


VAN = ("Results. The primary outcome occurred in 87 of 1000 patients (8.7%) in the dapagliflozin group and in "
       "120 of 1000 patients (12.0%) in the placebo group (hazard ratio, 0.72; 95% CI, 0.55 to 0.94). "
       "Patients were classified at baseline using pharmacy dispensing records from the national registry. "
       "Models were adjusted for age, sex, diabetes duration and baseline kidney function.")


def _kc(muc="ITEM-01", **doi):
    kc = {"muc_id": [muc], "ten_ket_cuc": "Biến cố chính", "thoi_diem": "2 năm", "huong": "xau",
          "nhom_can_thiep": {"ten": "dapagliflozin", "so_bien_co": 87, "so_nguoi": 1000, "ty_le_phan_tram": 8.7},
          "nhom_chung": {"ten": "giả dược", "so_bien_co": 120, "so_nguoi": 1000, "ty_le_phan_tram": 12.0},
          "hieu_qua_tuong_doi": None,
          "trich_nguyen_van": ["The primary outcome occurred in 87 of 1000 patients (8.7%) in the dapagliflozin group "
                               "and in 120 of 1000 patients (12.0%) in the placebo group"], "vi_tri": "Results"}
    kc.update(doi)
    return kc


# ── ROBINS-I V2 (20/11/2025) ───────────────────────────────────────────────────────────────────────────────────────
def _mien(**muc):
    co_ban = {"D1": "lc", "D2": "l", "D3": "l", "D4": "l", "D5": "l", "D6": "l"}
    co_ban.update(muc)
    return {k: {"muc": v} for k, v in co_ban.items()}


@pytest.mark.parametrize("muc,mong", [
    ({}, {"lc"}),
    ({"D4": "m"}, {"m"}),
    ({"D4": "m", "D5": "m"}, {"m", "s"}),
    ({"D2": "s"}, {"s"}),
    ({"D2": "s", "D3": "s"}, {"s", "c"}),
    ({"D6": "c"}, {"c"}),
    ({"D1": "m", "D3": "s"}, {"s"}),
])
def test_tong_the_robins_v2_theo_thuat_toan(muc, mong):
    assert TD.tong_the_robins(_mien(**muc))[0] == mong


def test_tong_the_robins_thieu_mien_hoac_muc_la_thi_rong():
    m = _mien()
    del m["D6"]
    assert TD.tong_the_robins(m) == (set(), "")
    assert TD.tong_the_robins(_mien(D2="x"))[0] == set()


def _robins(muc=None, tong="lc", them_mien=None):
    trich = {"D1": "Models were adjusted for age, sex, diabetes duration", "D2": "classified at baseline using pharmacy "
             "dispensing records", "D3": "Patients were classified at baseline", "D4": "The primary outcome occurred "
             "in 87 of 1000 patients", "D5": "The primary outcome occurred in 87", "D6": "Results. The primary outcome"}
    mien = {k: {"muc": v, "ly_do": "lý do", "trich": trich[k]} for k, v in (muc or
            {"D1": "lc", "D2": "l", "D3": "l", "D4": "l", "D5": "l", "D6": "l"}).items()}
    mien.update(them_mien or {})
    return {"cong_cu": "robins_i", "ket_cuc": "biến cố chính", "mien": mien, "tong_the": {"muc": tong, "ly_do": "t"}}


def test_kiem_robins_i_hop_le_dat():
    tinh, loi = TD.kiem_robins_i(_robins(), TD.VanBan(TD.chuan_hoa(VAN)))
    assert loi == [] and tinh["tong_the_hop_le"] == ["lc"]


@pytest.mark.parametrize("doi,chua", [
    ({"D1": "l"}, "D1: mức «l» không hợp lệ"),
    ({"D2": "lc"}, "D2: mức «lc» không hợp lệ"),
])
def test_kiem_robins_i_muc_sai_mien(doi, chua):
    muc = {"D1": "lc", "D2": "l", "D3": "l", "D4": "l", "D5": "l", "D6": "l"}
    muc.update(doi)
    _, loi = TD.kiem_robins_i(_robins(muc), TD.VanBan(TD.chuan_hoa(VAN)))
    assert any(chua in x for x in loi), loi


def test_kiem_robins_i_mien_thu_bay_cua_v1_bi_tu_choi():
    dv = _robins(them_mien={"D7": {"muc": "l", "ly_do": "x", "trich": "Results. The primary outcome"}})
    _, loi = TD.kiem_robins_i(dv, TD.VanBan(TD.chuan_hoa(VAN)))
    assert any("miền lạ" in x and "D7" in x for x in loi), loi


def test_kiem_robins_i_tong_the_trai_thuat_toan_va_l_tron():
    _, loi = TD.kiem_robins_i(_robins(tong="m"), TD.VanBan(TD.chuan_hoa(VAN)))
    assert any("trái thuật toán" in x for x in loi), loi
    _, loi = TD.kiem_robins_i(_robins(tong="l"), TD.VanBan(TD.chuan_hoa(VAN)))
    assert any("tổng thể: mức «l» không hợp lệ" in x for x in loi), loi


def test_kiem_robins_i_mien_thap_thieu_trich():
    dv = _robins()
    dv["mien"]["D3"]["trich"] = ""
    _, loi = TD.kiem_robins_i(dv, TD.VanBan(TD.chuan_hoa(VAN)))
    assert any(x.startswith("D3: thiếu trích dẫn") for x in loi), loi


def test_pmid_muc_cung_quy_uoc_obsidian():
    assert TD.pmid_muc({"pmid": "PMID: 12345678"}) == "12345678"
    assert TD.pmid_muc({"pmid": " 999 "}) == "999"
    assert TD.pmid_muc({"pmid": "abc"}) == ""


def test_doi_cho_muc_robins_ghi_ten_v2_va_nguoi_cua_don_vi():
    dv = dict(_robins(), dash="x", item="ITEM-01", tep="PMID-1_X.html", nguoi_danh_gia="Claude API (m) — chưa qua người kiểm")
    doi = TD.doi_cho_muc({"id": "ITEM-01"}, dv, {"tinh": {}}, "17/12/2026", False, "Người chung")
    ca = doi["critical_appraisal"]
    assert ca["cong_cu"] == "ROBINS-I V2 (20/11/2025)"
    assert ca["nguoi_danh_gia"].startswith("Claude API (m)")
    assert ca["ket_luan"] == "Tổng thể: nguy cơ thấp (trừ quan ngại về nhiễu chưa kiểm soát)"
    assert list(ca["mien"]) == list(TD.TEN_MIEN_ROBINS.values()) and len(ca["mien"]) == 6
    assert "rob" not in doi and "decision" not in doi and "gradeLevel" not in doi


# ── đơn vị do API lập: kiểm trên chữ đã gửi ───────────────────────────────────────────────────────────────────────────
@pytest.fixture
def kho(tmp_path, monkeypatch):
    k = tmp_path / "toan_van_oa"
    k.mkdir()
    f = k / "PMID-12345678_PMC.html"
    f.write_text("<html><body><p>" + VAN + "</p></body></html>", encoding="utf-8")
    monkeypatch.setattr(TD, "_HQTD", {"T": HQ, "API": _api(), "calc": _Calc})
    vb, _ = HQ.van_ban_gui(f)
    return k, f.name, HQ.sha(vb)


DATA = {"items": [{"id": "ITEM-01", "pmid": "12345678", "title": "Dapagliflozin", "decision": "consider",
                   "gradeLevel": "mod", "effectText": "HR 0,72"}]}


def test_tuyet_doi_kiem_tren_chu_da_gui(kho):
    k, tep, s = kho
    dv = {"dash": "D.html", "item": "ITEM-01", "tep": tep, "sha": s, "cong_cu": "tuyet_doi", "model": "m", "ket_cuc": [_kc()]}
    r = TD.kiem_don_vi(dv, k, lambda _t: DATA)
    assert r["dat"], r["loi"]
    assert "Tính trên 1.000 người" in r["tinh"]["cau"][0] and "tức bớt 33 người" in r["tinh"]["cau"][0] and "PMID 12345678" in r["tinh"]["cau"][0]


def test_tuyet_doi_bam_khac_thi_truot(kho):
    k, tep, s = kho
    dv = {"dash": "D.html", "item": "ITEM-01", "tep": tep, "sha": "0" * 64, "cong_cu": "tuyet_doi", "ket_cuc": [_kc()]}
    r = TD.kiem_don_vi(dv, k, lambda _t: DATA)
    assert not r["dat"] and "đã đổi từ lúc gửi" in r["loi"][0]


def test_tuyet_doi_khong_sha_bi_tu_choi(kho):
    k, tep, _ = kho
    dv = {"dash": "D.html", "item": "ITEM-01", "tep": tep, "cong_cu": "tuyet_doi", "ket_cuc": [_kc()]}
    r = TD.kiem_don_vi(dv, k, lambda _t: DATA)
    assert not r["dat"] and "sha" in r["loi"][0]


def test_robins_do_api_lap_kiem_tren_chu_da_gui(kho):
    k, tep, s = kho
    dv = dict(_robins(), dash="D.html", item="ITEM-01", tep=tep, sha=s)
    assert TD.kiem_don_vi(dv, k, lambda _t: DATA)["dat"]
    dv["sha"] = "1" * 64
    assert not TD.kiem_don_vi(dv, k, lambda _t: DATA)["dat"]


def test_doi_cho_muc_tuyet_doi_noi_effecttext_nhan_mo_hinh():
    doi = TD.doi_cho_muc({"id": "ITEM-01", "effectText": "HR 0,72", "flag": "cũ"},
                         {"cong_cu": "tuyet_doi", "model": "claude-x"}, {"tinh": {"cau": ["Câu A.", "Câu B."]}},
                         "17/12/2026", True, "n", H.NHAN_FLAG)
    assert doi["effectText"] == "HR 0,72. Câu A. Câu B. (Máy tính từ số liệu trong bài, chưa qua người kiểm.)", "câu cho người đọc đứng trước lời khai"
    assert doi["flag"].endswith("(claude-x)"), "mô hình vẫn truy được"
    assert "chưa qua người kiểm" in doi["flag"] and doi["flag"].startswith("cũ · ")
    assert set(doi) == {"effectText", "flag"}


def test_gop_doi_giu_phan_moi_cua_ca_hai():
    it = {"effectText": "HR", "flag": "cũ"}
    a = {"critical_appraisal": {"x": 1}, "flag": "cũ · nhãn"}
    b = {"effectText": "HR · Tuyệt đối …", "flag": "cũ · nhãn"}
    g = TD.gop_doi(it, a, b)
    assert g["effectText"] == "HR · Tuyệt đối …" and g["flag"] == "cũ · nhãn" and g["critical_appraisal"] == {"x": 1}


# ── hoan_thien_api: luật riêng ─────────────────────────────────────────────────────────────────────────────────────────
DATA_ETD = {"items": [{"id": "ITEM-01", "decision": "apply", "gradeLevel": "mod"},
                      {"id": "ITEM-02", "decision": "consider", "gradeLevel": "high"},
                      {"id": "ITEM-03", "decision": "apply", "gradeLevel": "na", "normativeBasis": "official-label"},
                      {"id": "ITEM-04", "decision": "apply", "gradeLevel": "low"}]}


@pytest.mark.parametrize("etd,dat", [
    ({"strength": "strong", "recommendation": "Dùng X (ITEM-01)."}, True),
    ({"strength": "strong", "recommendation": "Dùng X.", "certainty": "Vừa (ITEM-03)"}, True),
    ({"strength": "strong", "recommendation": "Dùng X (ITEM-02)."}, False),
    ({"strength": "strong", "recommendation": "Dùng X (ITEM-04)."}, False),
    ({"strength": "strong", "recommendation": "Dùng X."}, False),
    ({"strength": "conditional", "recommendation": "Cân nhắc (ITEM-04)."}, True),
])
def test_etd_manh_phai_dan_muc_apply_du_chac(etd, dat):
    assert (H.kiem_etd_manh(etd, DATA_ETD) is None) is dat


def _m(i, ho="rct", dec="apply", can_td=True, nhom="", tep="A.html"):
    return {"tep": tep, "id": i, "quyet_dinh": dec, "ho": ho, "can_td": can_td, "nhom": nhom, "tieu_de": "t" + i,
            "hieu_qua": "HR 0,72", "thiet_ke": "RCT", "quan_the": "người lớn", "pico": {}, "nguon": ""}


def test_cong_cu_nguon_theo_ho_da_so_va_bo_muc_lech_nhan():
    n = {"muc": [_m("ITEM-01"), _m("ITEM-02", tep="B.html"), _m("ITEM-03", ho="quan_sat", tep="C.html")]}
    cc, bo = H.cong_cu_nguon(n)
    assert cc == "rob2" and [m["id"] for m in bo] == ["ITEM-03"]
    assert H.cong_cu_nguon({"muc": [_m("ITEM-09", ho="tong_hop")]})[0] == "amstar2"
    assert H.cong_cu_nguon({"muc": [_m("ITEM-09", ho="quan_sat")]})[0] == "robins_i"
    assert H.cong_cu_nguon({"muc": [_m("ITEM-09", can_td=False, nhom="A")]}) == (None, [])


def test_goi_theo_quyet_dinh():
    assert H.goi_cua({"muc": [_m("ITEM-01", dec="apply"), _m("ITEM-02", dec="consider")]}) == "1"
    assert H.goi_cua({"muc": [_m("ITEM-02", dec="consider")]}) == "23"
    assert H.goi_cua({"muc": [_m("ITEM-02", dec="apply", can_td=False, nhom="A")]}) == "23"


def _n(muc, cong_cu="rob2"):
    return {"khoa": "pmid:12345678", "pmid": "12345678", "doi": "", "tep": "PMID-12345678_PMC.html", "sha": "s" * 64,
            "cat": False, "muc": muc, "van_ban": VAN, "cong_cu": cong_cu, "loai": "nguon"}


def test_noi_dung_nguon_gom_hai_viec_mot_lan_doc():
    nd = H.noi_dung_nguon(_n([_m("ITEM-01", dec="consider", nhom="A"), _m("ITEM-02", dec="consider")]))
    yc = json.loads(nd[nd.index("{"):nd.index("</yeu_cau>")])
    assert yc["cong_cu_tham_dinh"] == "rob2"
    assert [x["muc_id"] for x in yc["khuyen_cao_duoc_tham_dinh"]] == ["ITEM-01", "ITEM-02"]
    assert [x["muc_id"] for x in yc["khuyen_cao_can_so"]] == ["ITEM-01"]
    assert nd.count(VAN) == 1 and "<toan_van>" in nd
    nd = H.noi_dung_nguon(_n([_m("ITEM-01", can_td=False, nhom="B")], cong_cu=None))
    assert '"cong_cu_tham_dinh": "khong"' in nd


def test_tham_so_chon_loi_nhan_he_thong_theo_loai():
    API = _api()
    assert H.tham_so(API, {"loai": "etd", "van_ban": "x"})["he_thong"] == H.HE_THONG_ETD
    p = H.tham_so(API, _n([_m("ITEM-01")]))
    assert p["he_thong"] == H.HE_THONG_NGUON and p["model"] == "claude-sonnet-5-5" and p["effort"] == "high"


def test_don_vi_nguon_thay_dinh_chung_mot_ban_va_loai_ket_cuc_truot():
    muc = [_m("ITEM-01", dec="consider", nhom="A"), _m("ITEM-02", dec="consider", tep="B.html")]
    td = {"cong_cu": "rob2", "thiet_ke": "song_song", "ket_cuc": "x", "mien": {"D1": {"muc": "l"}},
          "tong_the": {"muc": "l"}}
    sai = _kc(trich_nguyen_van=["câu không có trong bài"])
    js = {"tham_dinh": td, "ket_cuc": [_kc(), sai, _kc(muc="ITEM-99")]}
    dv, ghi = H.don_vi_nguon(_n(muc), js, _Calc, _api(), "claude-sonnet-5-5")
    td_dv = [d for d in dv if d["cong_cu"] == "rob2"]
    assert [(d["dash"], d["item"]) for d in td_dv] == [("A.html", "ITEM-01"), ("B.html", "ITEM-02")]
    assert all(d["sha"] == "s" * 64 and d["thiet_ke"] == "song_song" and "chưa qua người kiểm" in d["nguoi_danh_gia"]
               for d in td_dv)
    k11 = [d for d in dv if d["cong_cu"] == "tuyet_doi"]
    assert len(k11) == 1 and k11[0]["item"] == "ITEM-01" and len(k11[0]["ket_cuc"]) == 1
    assert k11[0]["ket_cuc"][0]["muc_id"] == ["ITEM-01"]
    assert any("không đạt" in g for g in ghi)


def test_don_vi_nguon_sai_cong_cu_thi_khong_tham_dinh():
    js = {"tham_dinh": {"cong_cu": "amstar2", "muc": {}}, "ket_cuc": []}
    dv, ghi = H.don_vi_nguon(_n([_m("ITEM-01")]), js, _Calc, _api(), "m")
    assert dv == [] and "không thẩm định" in ghi[0]
    dv, ghi = H.don_vi_nguon(_n([_m("ITEM-01")]), {"tham_dinh": None, "khong_tham_dinh": "thiết kế thật: cắt ngang"},
                             _Calc, _api(), "m")
    assert dv == [] and "cắt ngang" in ghi[0]


def _lo(tmp_path, cid_tra_loi: dict, sha_lo: dict, model="claude-sonnet-5-5"):
    lo = {"ten": "lo_x", "model": model, "nguon": {c: {"khoa": c, "sha": s} for c, s in sha_lo.items()}, "ket_qua": {}}
    (tmp_path / "lo_x").mkdir(exist_ok=True)
    for c, v in cid_tra_loi.items():
        (tmp_path / "lo_x" / ("%s.txt" % c)).write_text(v, encoding="utf-8")
    p = tmp_path / "lo_x.json"
    p.write_text(json.dumps(lo), encoding="utf-8")
    return p


def test_dung_don_vi_tu_so_lo(tmp_path, monkeypatch):
    n1 = dict(_n([_m("ITEM-01", dec="consider", nhom="A", can_td=False)], cong_cu=None), cid="pmid_1", goi="23")
    e1 = {"loai": "etd", "goi": "1", "cid": "etd_a", "khoa": "etd:E.html", "tep": "E.html", "sha": "e" * 64,
          "data": DATA_ETD, "muc": [], "van_ban": "x"}
    e2 = dict(e1, cid="etd_b", tep="F.html", sha="f" * 64)
    n2 = dict(n1, cid="pmid_2", khoa="pmid:2", sha="t" * 64)
    monkeypatch.setattr(H, "chuan_bi", lambda goc: ([n1, e1, e2, n2], []))
    etd_tot = {k: "Nội dung (ITEM-01)" for k in ("problem", "desirable", "undesirable", "certainty", "values", "balance",
                                                  "resources", "equity", "acceptability", "feasibility",
                                                  "recommendation")}
    tra = {"pmid_1": json.dumps({"tham_dinh": None, "ket_cuc": [_kc()]}),
           "etd_a": json.dumps({"etd": dict(etd_tot, strength="strong")}),
           "etd_b": json.dumps({"etd": dict(etd_tot, strength="strong", recommendation="Không dẫn mục",
                                            certainty="Thấp (ITEM-04)")}),
           "pmid_2": "không phải JSON"}
    lo = _lo(tmp_path, tra, {"pmid_1": n1["sha"], "etd_a": e1["sha"], "etd_b": e2["sha"], "pmid_2": n2["sha"]})
    kq = H.dung_don_vi(tmp_path, [lo], None, _Calc, _api())
    loai = sorted((d["cong_cu"], d.get("dash")) for d in kq["don_vi"])
    assert loai == [("etd", "E.html"), ("tuyet_doi", "A.html")]
    assert kq["bao_cao"]["dem"]["json_hong"] == 1
    assert any("EtD bị loại" in g and "F.html" in g for g in kq["bao_cao"]["ghi"])
    for khoa, chua in (("nhan_flag", "chưa qua người kiểm"), ("nhan_etd", "cần bác sĩ")):
        assert kq[khoa].count("%s") == 1 and chua in kq[khoa]


def test_dung_don_vi_sha_lech_thi_bo(tmp_path, monkeypatch):
    n1 = dict(_n([_m("ITEM-01", dec="consider", nhom="A", can_td=False)], cong_cu=None), cid="pmid_1", goi="23")
    monkeypatch.setattr(H, "chuan_bi", lambda goc: ([n1], []))
    lo = _lo(tmp_path, {"pmid_1": json.dumps({"ket_cuc": [_kc()]})}, {"pmid_1": "khac" * 16})
    kq = H.dung_don_vi(tmp_path, [lo], None, _Calc, _api())
    assert kq["don_vi"] == [] and kq["bao_cao"]["dem"]["sha_lech"] == 1


def test_ket_qua_doc_duoc_boi_tham_dinh_trong_phien(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "chuan_bi", lambda goc: ([], []))
    kq = H.dung_don_vi(tmp_path, [], None, _Calc, _api())
    p = tmp_path / "kq.json"
    p.write_text(json.dumps(kq, ensure_ascii=False), encoding="utf-8")
    assert TD._doc_ket_qua(p)["don_vi"] == []


def test_can_trich_mo_cho_can_nhac_chi_khi_yeu_cau():
    it = {"decision": "consider", "effectText": "HR 0,72 (KTC 95% 0,55–0,94)", "design": "RCT"}
    assert HQ.can_trich(it, ("1", "")) is None
    assert HQ.can_trich(it, ("1", ""), ("consider",)) == "A"
    assert HQ.can_trich(dict(it, normativeBasis="x"), ("1", ""), ("consider",)) is None


@pytest.mark.parametrize("nhan", [{"nhan_flag": "Máy lập — chưa qua người kiểm"},
                                  {"nhan_flag": "Máy lập (%s)"},
                                  {"nhan_etd": " (Dự thảo %s)"}])
def test_ap_dung_tu_choi_nhan_thieu_ngay_hoac_thieu_canh_bao(tmp_path, capsys, nhan):
    kq = dict({"nguoi_danh_gia": "Claude API", "don_vi": []}, **nhan)
    p = tmp_path / "kq.json"
    p.write_text(json.dumps(kq, ensure_ascii=False), encoding="utf-8")
    ma = TD.main(["ap-dung", "--dash", str(tmp_path), "--ket-qua", str(p), "--ngay", "20261217"])
    assert ma == TD.MA_KHONG_DAT and "nhan_flag/nhan_etd" in capsys.readouterr().out
