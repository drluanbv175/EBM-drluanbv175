# -*- coding: utf-8 -*-
"""Chốt cho `tools/trich_hieu_qua_tuyet_doi.py` (17/12/2026 — bác sĩ duyệt «Duyệt Opus, trần 8 USD»).

Không mạng, không khoá API, KHÔNG phụ thuộc repo y khoa: khách API và bộ tính là bản giả trong tệp này (bộ tính giả dùng
đúng công thức Wald của Altman 1998 như `clinical_calc.nnt_from_counts`; có repo y khoa thì thêm một phép so với bản thật).
Mỗi chốt khớp một rào: đoạn trích phải nguyên văn · số model khai phải nằm trong đoạn trích · % khớp biến cố/số người ·
NNT làm tròn LÊN · chiều kết cục · KTC vắt 0 ⇒ không NNT · trần chi hai lớp · cổng quyền gửi toàn văn · báo cáo là ỨNG VIÊN.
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
REPO = TOOLS.parent


def _nap():
    sp = importlib.util.spec_from_file_location("trich_hqtd_test", TOOLS / "trich_hieu_qua_tuyet_doi.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["trich_hqtd_test"] = m
    sp.loader.exec_module(m)
    return m


M = _nap()


# ── bản giả ───────────────────────────────────────────────────────────────────────────────────────────────────────────
class _Calc:
    """Bộ tính giả — cùng công thức với clinical_calc.nnt_from_counts (Wald trên hiệu hai tỷ lệ, z = 1,96)."""

    @staticmethod
    def nnt_from_counts(events_control, n_control, events_experimental, n_experimental, alpha=0.05):
        cer, eer = events_control / n_control, events_experimental / n_experimental
        arr = cer - eer
        se = math.sqrt(cer * (1 - cer) / n_control + eer * (1 - eer) / n_experimental)
        return {"cer": cer, "eer": eer, "arr": arr, "arr_ci": [arr - 1.959964 * se, arr + 1.959964 * se]}


class _LoiApi(RuntimeError):
    pass


class _HetNganSach(_LoiApi):
    pass


def _api(so_chi: list):
    """Cầu nối giả: `so_chi[0]` là số USD đã chi trong tháng (bản giả của sổ chi phí)."""
    def co_nguyen_van(trich, van):
        n = lambda s: re.sub(r"\s+", " ", (s or "")).strip().lower()  # noqa: E731
        return bool(n(trich)) and n(trich) in n(van)

    def doc_json(van):
        m = re.search(r"\{.*\}", van or "", re.S)
        if not m:
            raise ValueError("không có JSON")
        return json.loads(m.group(0))
    return types.SimpleNamespace(
        LoiApi=_LoiApi, HetNganSach=_HetNganSach,
        tham_so=lambda nd, **kw: dict(kw, noi_dung=nd),
        uoc_toi_da=lambda p, batch=True: 3.0,
        uoc_chi_phi=lambda *a, **k: 1.0,
        doc_so_chi_phi=lambda: {"usd": so_chi[0]},
        doc_json=doc_json, co_nguyen_van=co_nguyen_van)


VAN_BAN = ("Results. The primary outcome occurred in 87 of 1000 patients (8.7%) in the dapagliflozin group and in "
           "120 of 1000 patients (12.0%) in the placebo group (hazard ratio, 0.72; 95% CI, 0.55 to 0.94). "
           "[TABLE 2 — Outcomes] Death from any cause | 33/1000 (3.3%) | 35/1000 (3.5%)")


def _kc(**doi):
    kc = {"muc_id": ["ITEM-01"], "ten_ket_cuc": "Biến cố chính", "thoi_diem": "2 năm", "huong": "xau",
          "nhom_can_thiep": {"ten": "dapagliflozin", "so_bien_co": 87, "so_nguoi": 1000, "ty_le_phan_tram": 8.7},
          "nhom_chung": {"ten": "giả dược", "so_bien_co": 120, "so_nguoi": 1000, "ty_le_phan_tram": 12.0},
          "hieu_qua_tuong_doi": {"loai": "HR", "gia_tri": 0.72, "ktc_duoi": 0.55, "ktc_tren": 0.94},
          "trich_nguyen_van": ["The primary outcome occurred in 87 of 1000 patients (8.7%) in the dapagliflozin group "
                               "and in 120 of 1000 patients (12.0%) in the placebo group (hazard ratio, 0.72; 95% CI, "
                               "0.55 to 0.94)."],
          "vi_tri": "Results"}
    kc.update(doi)
    return kc


def _kiem(kc, van=VAN_BAN, hop_le=("ITEM-01",), calc=_Calc):
    return M.kiem_ket_cuc(kc, van, set(hop_le), calc, _api([0.0]).co_nguyen_van)


# ── chọn mục ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("hieu_qua,mong", [
    ("HR 0,72 (KTC 95% 0,55–0,94) cho biến cố chính", "A"),
    ("Giảm nhập viện; lợi ích nhất quán", "B"),
    ("Biến cố 36,9% (TNK) vs 34,8% (alteplase)", None),
    ("NNT 25 trong 3 năm", None),
    ("ARR 3,3 điểm phần trăm", None),
    ("87/1000 so với 120/1000 bệnh nhân", None),
    ("Đợt cấp 0,91 so với 1,21 đợt/năm", None),
    ("Bớt 33 ca trên 1.000 người", None),
])
def test_can_trich_nhan_dien_so_tuyet_doi(hieu_qua, mong):
    it = {"decision": "apply", "design": "RCT", "effectText": hieu_qua}
    assert M.can_trich(it, ("12345678", "")) == mong


@pytest.mark.parametrize("it", [
    {"decision": "consider", "design": "RCT", "effectText": "HR 0,7"},
    {"decision": "apply", "design": "Clinical practice guideline", "effectText": "HR 0,7"},
    {"decision": "apply", "design": "RCT", "effectText": "HR 0,7", "normativeBasis": {"loai": "nhan-thuoc"}},
])
def test_can_trich_bo_ngoai_pham_vi(it):
    assert M.can_trich(it, ("12345678", "")) is None


def test_can_trich_can_dinh_danh():
    assert M.can_trich({"decision": "apply", "design": "RCT", "effectText": "HR 0,7"}, ("", "")) is None


def test_so_trong_doc_cham_giua_va_phan_cach_nghin():
    s = M.so_trong("deaths 1,577 of 4·2% vs 12 345 (8.6%)")
    assert {1577.0, 4.2, 12345.0, 8.6} <= s


# ── kiểm & tính ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_dat_tinh_nnt_lam_tron_len():
    k = _kiem(_kc())
    assert k["dat"], k["loi"]
    assert k["nguy_co_can_thiep_1000"] == pytest.approx(87) and k["nguy_co_chung_1000"] == pytest.approx(120)
    assert k["loi_ich_1000"] == pytest.approx(33)
    # 1/0,033 = 30,3 ⇒ làm tròn LÊN là 31 (làm tròn gần nhất sẽ ra 30 — sai quy ước Laupacis 1988)
    assert k["nnt"] == 31 and k["loai_nnt"] == "NNT"
    assert k["nnt_chinh_xac"] == pytest.approx(30.303, abs=1e-3)
    assert k["ktc_loi_ich_1000"][0] > 0
    assert k["hieu_qua_tuong_doi"]["gia_tri"] == pytest.approx(0.72)


def test_trich_khong_nguyen_van_thi_khong_dat():
    k = _kiem(_kc(trich_nguyen_van=["The primary outcome occurred in 87 of 1000 patients versus 120 of 1000."]))
    assert not k["dat"] and any("nguyên văn" in x for x in k["loi"])


def test_so_khong_nam_trong_doan_trich_thi_khong_dat():
    kc = _kc()
    kc["nhom_can_thiep"]["so_bien_co"] = 88
    kc["nhom_can_thiep"]["ty_le_phan_tram"] = None
    k = _kiem(kc)
    assert not k["dat"] and any("88" in x and "KHÔNG có trong đoạn trích" in x for x in k["loi"])


def test_phan_tram_lech_bien_co_thi_khong_dat():
    van = VAN_BAN + " Sensitivity: 87 of 1000 patients (9.9%)."
    kc = _kc(trich_nguyen_van=["Sensitivity: 87 of 1000 patients (9.9%).",
                               "in 120 of 1000 patients (12.0%) in the placebo group"])
    kc["nhom_can_thiep"]["ty_le_phan_tram"] = 9.9
    k = _kiem(kc, van=van)
    assert not k["dat"] and any("không khớp" in x for x in k["loi"])


def test_bien_co_vuot_so_nguoi_thi_khong_dat():
    kc = _kc(trich_nguyen_van=["[TABLE 2 — Outcomes] Death from any cause | 33/1000 (3.3%) | 35/1000 (3.5%)"])
    kc["nhom_can_thiep"] = {"ten": "a", "so_bien_co": 1000, "so_nguoi": 33, "ty_le_phan_tram": None}
    kc["nhom_chung"] = {"ten": "b", "so_bien_co": 35, "so_nguoi": 1000, "ty_le_phan_tram": 3.5}

    class _CalcKhongKiem:
        """Bộ tính không tự kiểm miền — để rào «biến cố ≤ số người» của công cụ tự đứng, không dựa lỗi căn âm."""
        @staticmethod
        def nnt_from_counts(bien_co_chung, so_chung, bien_co_ct, so_ct, alpha=0.05):
            arr = bien_co_chung / so_chung - bien_co_ct / so_ct
            return {"arr": arr, "arr_ci": [arr - 0.01, arr + 0.01]}
    k = _kiem(kc, calc=_CalcKhongKiem)
    assert not k["dat"] and any("không hợp lệ" in x for x in k["loi"])


def test_chieu_tot_doi_dau_loi_ich():
    """Kết cục MONG MUỐN (lui bệnh): nhánh can thiệp cao hơn là LỢI ⇒ NNT, không phải NNH."""
    kc = _kc(huong="tot", ten_ket_cuc="Lui bệnh", hieu_qua_tuong_doi=None)   # đổi nhánh ⇒ HR 0,72 không còn đúng chiều
    kc["nhom_can_thiep"], kc["nhom_chung"] = kc["nhom_chung"], kc["nhom_can_thiep"]   # can thiệp 120 · chứng 87
    k = _kiem(kc)
    assert k["dat"] and k["loi_ich_1000"] == pytest.approx(33) and k["loai_nnt"] == "NNT"
    c = M.cau_de_xuat(k, "1")
    assert "tức thêm 33 người đạt kết cục (khoảng tin cậy 95%: thêm " in c and "điều trị khoảng 31 người thì thêm một người đạt" in c


def test_chieu_xau_nhanh_can_thiep_cao_hon_la_nnh():
    kc = _kc(hieu_qua_tuong_doi=None)
    kc["nhom_can_thiep"], kc["nhom_chung"] = kc["nhom_chung"], kc["nhom_can_thiep"]
    k = _kiem(kc)
    assert k["dat"] and k["loai_nnt"] == "NNH" and k["loi_ich_1000"] == pytest.approx(-33)
    c = M.cau_de_xuat(k, "1")
    assert "tức thêm 33 người (khoảng tin cậy 95%: thêm " in c and "cứ khoảng 31 người dùng thì thêm một người gặp" in c and "bớt" not in c


@pytest.mark.parametrize("ktc,huong,chu", [
    ([6.0, 60.0], "xau", "bớt 6,0 đến 60"), ([-60.0, -6.0], "xau", "thêm 6,0 đến 60"), ([-3.0, 20.0], "xau", "từ thêm 3,0 đến bớt 20"),
    ([6.0, 60.0], "tot", "thêm 6,0 đến 60"), ([-60.0, -6.0], "tot", "bớt 6,0 đến 60"), ([-3.0, 20.0], "tot", "từ bớt 3,0 đến thêm 20"),
    ([0.0, 20.0], "xau", "từ 0 đến bớt 20"), ([-20.0, 0.0], "tot", "từ bớt 20 đến 0")])
def test_khoang_tin_cay_noi_dung_chieu_that(ktc, huong, chu):
    """23/12/2026: khoảng tin cậy tính theo LỢI ÍCH từng được đọc thành số người gặp ⇒ 21 câu ở 17 bảng ghi ngược «thêm/bớt»."""
    assert M._khoang_chu(ktc, huong) == chu


def test_ktc_vat_qua_0_khong_co_nnt():
    kc = _kc(trich_nguyen_van=["[TABLE 2 — Outcomes] Death from any cause | 33/1000 (3.3%) | 35/1000 (3.5%)"],
             hieu_qua_tuong_doi=None)
    kc["nhom_can_thiep"] = {"ten": "a", "so_bien_co": 33, "so_nguoi": 1000, "ty_le_phan_tram": 3.3}
    kc["nhom_chung"] = {"ten": "b", "so_bien_co": 35, "so_nguoi": 1000, "ty_le_phan_tram": 3.5}
    k = _kiem(kc)
    assert k["dat"] and k["nnt"] is None and "vắt qua 0" in k["ghi_nnt"]
    assert "không có NNT/NNH đơn nhất" in M.cau_de_xuat(k, "1")


def test_chi_co_phan_tram_tinh_khong_ktc():
    kc = _kc()
    for nh in ("nhom_can_thiep", "nhom_chung"):
        kc[nh]["so_bien_co"] = kc[nh]["so_nguoi"] = None
    k = _kiem(kc)
    assert k["dat"] and k["ktc_loi_ich_1000"] is None and k["nnt"] == 31 and "không có KTC" in k["phuong_phap"]


def test_muc_id_la_bi_loai():
    k = _kiem(_kc(muc_id=["ITEM-99"]))
    assert not k["dat"] and k["muc_id"] == []


def test_khong_co_bo_tinh_thi_khong_tinh():
    k = _kiem(_kc(), calc=None)
    assert not k["dat"] and any("clinical_calc" in x for x in k["loi"])


def test_huong_la_khong_dat():
    assert not _kiem(_kc(huong="giam"))["dat"]


def test_so_tuong_doi_ngoai_trich_bi_bo_nhung_van_dat():
    k = _kiem(_kc(hieu_qua_tuong_doi={"loai": "HR", "gia_tri": 0.66, "ktc_duoi": 0.5, "ktc_tren": 0.9}))
    assert k["dat"] and "hieu_qua_tuong_doi" not in k


def test_cau_de_xuat_kieu_viet():
    c = M.cau_de_xuat(_kiem(_kc()), "12345678")
    assert c.startswith("Tính trên 1.000 người") and ": 87 ở nhóm " in c and " so với 120 ở nhóm " in c and "tức bớt 33 người (khoảng tin cậy 95%: bớt " in c
    assert "NNT 31, nghĩa là điều trị khoảng 31 người để tránh cho một người" in c and "PMID 12345678" in c and "KTC" not in c


@pytest.mark.skipif(not (M.goc_du_lieu() / "medical-ebm-automation" / "tools" / "clinical_calc.py").is_file(),
                    reason="máy không có repo y khoa — bản giả đã kiểm công thức")
def test_bo_tinh_gia_khop_clinical_calc_that():
    that = M.nap_bo_tinh(M.goc_du_lieu())
    a, b = that.nnt_from_counts(120, 1000, 87, 1000), _Calc.nnt_from_counts(120, 1000, 87, 1000)
    assert a["arr"] == pytest.approx(b["arr"]) and a["arr_ci"] == pytest.approx(b["arr_ci"], abs=1e-6)


# ── đọc câu trả lời model ─────────────────────────────────────────────────────────────────────────────────────────────
def _nguon(**doi):
    n = {"khoa": "pmid:1", "cid": "pmid_1", "pmid": "1", "doi": "", "tep": "PMID-1_PMC1.xml", "quyen": "PMC CC",
         "cat": False, "van_ban": VAN_BAN, "sha": M.sha(VAN_BAN),
         "muc": [{"tep": "WebDashboard_X_20261201.html", "id": "ITEM-01", "nhom": "A", "tieu_de": "SGLT2i",
                  "hieu_qua": "HR 0,72", "thiet_ke": "RCT", "quan_the": "", "pico": {}, "nguon": ""}]}
    n.update(doi)
    return n


def test_doc_tra_loi_json_hong():
    r = M.doc_tra_loi(_nguon(), "không phải JSON", _Calc, _api([0.0]))
    assert r["loi_doc"] and r["ket_cuc"] == []


def test_doc_tra_loi_tach_khong_tim_thay():
    van = json.dumps({"ket_cuc": [_kc()], "khong_tim_thay": [{"muc_id": "ITEM-02", "ly_do": "chỉ có HR"}]})
    r = M.doc_tra_loi(_nguon(), van, _Calc, _api([0.0]))
    assert r["ket_cuc"][0]["dat"] and r["ket_cuc"][0]["de_xuat"] and r["khong_tim_thay"][0]["ly_do"] == "chỉ có HR"


def test_noi_dung_gan_the_toan_van_va_danh_dau_cat():
    t = M.noi_dung(_nguon(), "ABC", True)
    assert '<toan_van da_cat="co">\nABC\n</toan_van>' in t and '"muc_id": "ITEM-01"' in t
    assert "<toan_van>\nABC" in M.noi_dung(_nguon(), "ABC", False)


# ── cổng quyền gửi toàn văn ───────────────────────────────────────────────────────────────────────────────────────────
def test_chon_tep_khong_duoc_phep_thi_khong_gui(tmp_path, monkeypatch):
    (tmp_path / "PMID-1_WTDM.pdf").write_bytes(b"x")
    monkeypatch.setattr(M, "van_ban_tep", lambda f: "chữ " * 5000)
    r = M.chon_tep_gui("1", "10.1/x", tmp_path, lambda f, doi: (False, "loại tệp không gửi"))
    assert r["tep"] is None and "loại tệp không gửi" in r["ly_do"]


def test_chon_tep_uu_tien_xml_duoc_phep(tmp_path, monkeypatch):
    for ten in ("PMID-1_CHR.html", "PMID-1_PMC9.xml"):
        (tmp_path / ten).write_bytes(b"x")
    monkeypatch.setattr(M, "van_ban_tep", lambda f: "chữ " * 5000)
    r = M.chon_tep_gui("1", "", tmp_path, lambda f, doi: (True, "PMC CC"))
    assert r["tep"].name == "PMID-1_PMC9.xml"


def test_chon_tep_qua_ngan_thi_bo(tmp_path, monkeypatch):
    (tmp_path / "PMID-1_PMC9.xml").write_bytes(b"x")
    monkeypatch.setattr(M, "van_ban_tep", lambda f: "ngắn")
    assert M.chon_tep_gui("1", "", tmp_path, lambda f, doi: (True, "PMC CC"))["tep"] is None


# ── trần chi & gọi API ────────────────────────────────────────────────────────────────────────────────────────────────
def test_chon_lo_con_trong_tran_va_bo_uoc_none():
    assert M.chon_lo_con([3.0, 3.0, 3.0], 0.0, 8.0) == [0, 1]
    assert M.chon_lo_con([3.0, None, 1.0], 6.5, 8.0) == [2]
    assert M.chon_lo_con([None], 0.0, 100.0) == []


@pytest.mark.parametrize("tran,duyet", [(None, "Duyệt Opus, trần 8 USD"), (0, "Duyệt Opus, trần 8 USD"),
                                        (8, ""), (8, "ok")])
def test_chay_api_thieu_tran_hoac_loi_duyet_ma_3(tmp_path, tran, duyet):
    def goi_lo(*a, **k):
        raise AssertionError("không được nộp")
    ma, lo = M.chay_api(_api([0.0]), [_nguon()], tran=tran, duyet=duyet, thu_muc_lo=tmp_path, goi_lo=goi_lo)
    assert ma == 3 and lo == {}


class _Kq:
    def __init__(self, van):
        self.van_ban, self.token_vao, self.token_ra, self.stop_reason = van, 10, 10, "end_turn"


def test_chay_api_chia_batch_theo_tran_gui_lai_mot_lan(tmp_path, monkeypatch):
    """Ước TỐI ĐA 3 USD/nguồn, trần 8: batch 1 chỉ 2 nguồn; mỗi batch tiêu thật 1 USD/nguồn; nguồn lỗi gửi lại đúng
    một lần; không batch nào làm «đã chi + tối đa» vượt trần; lớp (b) đặt trần tháng = đã chi đầu + trần."""
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)
    so_chi = [100.0]
    API = _api(so_chi)
    gui = [_nguon(cid=f"pmid_{i}", khoa=f"pmid:{i}", pmid=str(i)) for i in range(4)]
    nop = []

    def goi_lo(yc, client=None, nguon=""):
        nop.append([c for c, _ in yc])
        assert (so_chi[0] - 100.0) + 3.0 * len(yc) <= 8.0 + 1e-9
        so_chi[0] += 1.0 * len(yc)
        return {c: (_LoiApi("hỏng") if c == "pmid_3" else _Kq(json.dumps({"ket_cuc": [_kc()]}))) for c, _ in yc}
    ma, lo = M.chay_api(API, gui, tran=8.0, duyet="Duyệt Opus, trần 8 USD", thu_muc_lo=tmp_path, goi_lo=goi_lo)
    import os
    assert os.environ["EBM_API_CLAUDE_TRAN_USD_THANG"] == "108.0000"
    assert len(nop[0]) == 2
    assert sum(c == "pmid_3" for b in nop for c in b) <= 2
    assert lo["ket_qua"]["pmid_0"]["trang_thai"] == "co_tra_loi"
    assert lo["duyet"] == "Duyệt Opus, trần 8 USD" and lo["da_chi_lo_usd"] <= 8.0
    assert ma in (1, 3)                      # pmid_3 hỏng hai lần (1) hoặc bị trần chặn (3) — không bao giờ 0
    assert (tmp_path / lo["ten"] / "pmid_0.txt").is_file()


def test_chay_api_het_ngan_sach_ma_3(tmp_path):
    def goi_lo(yc, client=None, nguon=""):
        raise _HetNganSach("hết tín dụng")
    ma, _lo = M.chay_api(_api([0.0]), [_nguon()], tran=8, duyet="Duyệt Opus, trần 8 USD", thu_muc_lo=tmp_path,
                         goi_lo=goi_lo)
    assert ma == 3


# ── tổng hợp & báo cáo ────────────────────────────────────────────────────────────────────────────────────────────────
def _lo_da_chay(tmp_path, n, van):
    ten = "lo_test"
    (tmp_path / ten).mkdir()
    (tmp_path / ten / f"{n['cid']}.txt").write_text(van, encoding="utf-8")
    return {"ten": ten, "duyet": "Duyệt Opus, trần 8 USD", "model": M.MODEL, "da_chi_lo_usd": 0.5,
            "nguon": {n["cid"]: {"sha": n["sha"]}}, "ket_qua": {}}


def test_tong_hop_toan_van_doi_thi_khong_doi_chieu(tmp_path):
    n = _nguon()
    lo = _lo_da_chay(tmp_path, n, json.dumps({"ket_cuc": [_kc()]}))
    lo["nguon"][n["cid"]]["sha"] = "khac"
    th = M.tong_hop([n], [], lo, tmp_path, _Calc, _api([0.0]))
    assert th["nguon"][0]["trang_thai"] == "toan_van_da_doi"


def test_bao_cao_la_ung_vien_va_diem_bat_dong(tmp_path):
    n = _nguon()
    lo = _lo_da_chay(tmp_path, n, json.dumps({"ket_cuc": [_kc(), _kc(huong="?")]}))
    khong = [dict(_nguon(khoa="pmid:2"), ly_do="NXB chưa xác định được quyền gửi cho công cụ AI")]
    th = M.tong_hop([n], khong, lo, tmp_path, _Calc, _api([0.0]))
    md = M.dung_bao_cao(th, "17/12/2026")
    assert "Ứng viên — chưa ghi vào dashboard" in md and md.rstrip().endswith("Cần bác sĩ kiểm chứng.")
    assert "NNT 31" in md and "NXB chưa xác định" in md and "chiều kết cục" in md
    assert md == M.tbc().chuan_hoa_md(md)


# ── luật NNT bảo thủ (17/12/2026, sau lượt chạy thật: TIOSPIR · INTERACT3) ───────────────────────────────────────────
def _chi_phan_tram(kc):
    for nh in ("nhom_can_thiep", "nhom_chung"):
        kc[nh]["so_bien_co"] = kc[nh]["so_nguoi"] = None
    return kc


def test_chi_phan_tram_khong_ktc_nao_thi_khong_nnt():
    k = _kiem(_chi_phan_tram(_kc(hieu_qua_tuong_doi=None)))
    assert k["dat"] and k["nnt"] is None and "không có KTC" in k["ghi_nnt"]
    assert "NNT 31" not in M.cau_de_xuat(k, "1")


def test_chi_phan_tram_ktc_tuong_doi_vat_1_thi_khong_nnt():
    """TIOSPIR: 7,4% vs 7,7%, HR 0,96 (0,84–1,09) — không được in «NNT 334»."""
    van = VAN_BAN + " Death occurred in 7.4% and 7.7% (hazard ratio, 0.96; 95% CI, 0.84 to 1.09)."
    kc = _kc(trich_nguyen_van=["Death occurred in 7.4% and 7.7% (hazard ratio, 0.96; 95% CI, 0.84 to 1.09)."],
             hieu_qua_tuong_doi={"loai": "HR", "gia_tri": 0.96, "ktc_duoi": 0.84, "ktc_tren": 1.09})
    kc["nhom_can_thiep"] = {"ten": "a", "so_bien_co": None, "so_nguoi": None, "ty_le_phan_tram": 7.4}
    kc["nhom_chung"] = {"ten": "b", "so_bien_co": None, "so_nguoi": None, "ty_le_phan_tram": 7.7}
    k = _kiem(kc, van=van)
    assert k["dat"] and k["nnt"] is None and "vắt qua 1" in k["ghi_nnt"]


def test_ktc_tho_hep_nhung_tuong_doi_vat_1_thi_khong_nnt():
    """INTERACT3 (thử nghiệm cụm): KTC Wald trên số thô không vắt 0 nhưng OR hiệu chỉnh 0,89 (0,78–1,02) vắt 1."""
    van = VAN_BAN + " Adjusted odds ratio 0.89 (0.78 to 1.02)."
    kc = _kc(hieu_qua_tuong_doi={"loai": "OR", "gia_tri": 0.89, "ktc_duoi": 0.78, "ktc_tren": 1.02})
    kc["trich_nguyen_van"] = kc["trich_nguyen_van"] + ["Adjusted odds ratio 0.89 (0.78 to 1.02)."]
    k = _kiem(kc, van=van)
    assert k["dat"] and k["ktc_loi_ich_1000"][0] > 0 and k["nnt"] is None and "OR" in k["ghi_nnt"]


def test_chieu_tuong_doi_nguoc_chenh_lech_thi_khong_nnt():
    kc = _kc()
    kc["nhom_can_thiep"], kc["nhom_chung"] = kc["nhom_chung"], kc["nhom_can_thiep"]   # HR 0,72 nhưng can thiệp cao hơn
    k = _kiem(kc)
    assert k["dat"] and k["nnt"] is None and "ngược chiều" in k["ghi_nnt"]


def test_chi_phan_tram_tuong_doi_khong_vat_1_thi_nnt_uoc_diem():
    k = _kiem(_chi_phan_tram(_kc()))
    c = M.cau_de_xuat(k, "1")
    assert k["nnt"] == 31 and k["nnt_uoc_diem"] and "ước điểm" in c and "HR 0,72 (khoảng tin cậy 95% 0,55–0,94)" in c


def test_so_viet_bang_chu_o_dau_cau():
    van = "Thirty-five of the 73 individuals (47.9%) not prescribed a beta-blocker and 195 of 480 (40.6%) had events."
    assert {35.0, 73.0, 195.0, 480.0} <= M.so_trong(van)
    assert 10.0 in M.so_trong("Ten of 73 participants (13.7%)")


def test_hai_nhanh_bang_nhau_khong_viet_them_0():
    kc = _chi_phan_tram(_kc(hieu_qua_tuong_doi=None,
                            trich_nguyen_van=["The proportions were 4·2% in the placebo group and 4·2% overall."]))
    kc["nhom_can_thiep"]["ty_le_phan_tram"] = kc["nhom_chung"]["ty_le_phan_tram"] = 4.2
    k = _kiem(kc, van="The proportions were 4·2% in the placebo group and 4·2% overall.")
    c = M.cau_de_xuat(k, "1")
    assert k["dat"] and "không chênh lệch" in c and "thêm 0" not in c


def test_bao_cao_liet_ke_moi_muc_chua_co_so_va_thiet_ke(tmp_path):
    """Mục cùng nguồn với kết cục đạt nhưng model báo «không tìm thấy» vẫn phải hiện kèm lý do; mục model bỏ qua cũng
    hiện; cột Thiết kế cho bác sĩ thấy số nào từ nghiên cứu quan sát; tiền in kiểu Việt."""
    n = _nguon()
    n["muc"] = n["muc"] + [dict(n["muc"][0], id="ITEM-02", tieu_de="ETHOS"), dict(n["muc"][0], id="ITEM-03", tieu_de="X")]
    van = json.dumps({"ket_cuc": [_kc()], "khong_tim_thay": [{"muc_id": "ITEM-02", "ly_do": "chỉ báo IMPACT"}]})
    lo = _lo_da_chay(tmp_path, n, van)
    lo["da_chi_lo_usd"] = 2.794
    md = M.dung_bao_cao(M.tong_hop([n], [], lo, tmp_path, _Calc, _api([0.0])), "17/12/2026")
    assert "đã chi 2,79 USD" in md and "| RCT |" in md
    assert "ITEM-02 | chỉ báo IMPACT |" in md and "ITEM-03 | mô hình không trả kết cục cho mục này |" in md
    assert "da_kiem" not in md


def test_bao_cao_hien_phan_con_thieu_cua_muc_da_co_mot_phan(tmp_path):
    n = _nguon()
    van = json.dumps({"ket_cuc": [_kc()], "khong_tim_thay": [{"muc_id": "ITEM-01", "ly_do": "thiếu số ETHOS"}]})
    md = M.dung_bao_cao(M.tong_hop([n], [], _lo_da_chay(tmp_path, n, van), tmp_path, _Calc, _api([0.0])), "17/12/2026")
    assert "Đã có một phần (bảng trên); phần còn thiếu: thiếu số ETHOS" in md
