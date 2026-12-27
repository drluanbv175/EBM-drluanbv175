#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy NHỊP NỀN KẾT NỐI EndNote · Obsidian (09/12/2026, KN-07).

Sự cố lặp: ảnh chụp đối chiếu ba nơi quá hạn 6 giờ trong phiên dài (11 giờ ngày 05/12, 7 giờ ngày 09/12) vì mọi đường làm mới đều
theo SỰ KIỆN. Nhịp nền gắn vào agent launchd 5 phút sẵn có (`canh_dia_onedrive.py`). Kiểm HÀNH VI: tắt mặc định (TQ-09), cấu hình
hỏng báo «hỏng», đĩa chưa xanh ⇒ nhường, chu kỳ, công tắc khẩn, lỗi không ném, `main()` thật sự gọi nhịp và giữ bản ghi cũ, nhịp thật
chỉ phóng đối chiếu khi cần và luôn phóng kiểm vault với đúng đối số. Offline: không chạm EndNote/vault/state thật."""
from __future__ import annotations

import importlib.util as _ilu
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
_spec = _ilu.spec_from_file_location("canh_dia_nhip", REPO / "tools" / "canh_dia_onedrive.py")
cd = _ilu.module_from_spec(_spec)
sys.modules["canh_dia_nhip"] = cd
_spec.loader.exec_module(cd)

BAT = {"bat": True, "chu_ky_phut": 30, "loi": None}


@pytest.fixture(autouse=True)
def _khong_cong_tac_khan(monkeypatch):
    monkeypatch.delenv("EBM_KHONG_NHIP_KET_NOI", raising=False)


# ---- cấu hình ----------------------------------------------------------------------------------------------------------
def test_cau_hinh_vang_la_tat_khong_loi(tmp_path):
    ch = cd.doc_cau_hinh_nhip(tmp_path / "khong-co.json")
    assert ch["bat"] is False and ch["loi"] is None


def test_cau_hinh_json_hong_la_tat_va_bao_hong(tmp_path):
    t = tmp_path / "n.json"
    t.write_text("{hỏng", encoding="utf-8", newline="\n")
    ch = cd.doc_cau_hinh_nhip(t)
    assert ch["bat"] is False and "HỎNG" in ch["loi"]


@pytest.mark.parametrize("noi_dung", [[], {"bat": "true"}, {"chu_ky_phut": 30}, {"bat": 1}])
def test_cau_hinh_sai_khuon_la_tat_va_bao_hong(tmp_path, noi_dung):
    t = tmp_path / "n.json"
    t.write_text(json.dumps(noi_dung), encoding="utf-8", newline="\n")
    ch = cd.doc_cau_hinh_nhip(t)
    assert ch["bat"] is False and "HỎNG" in ch["loi"]


@pytest.mark.parametrize("ck, mong", [(30, 30), (15, 15), (360, 360), (14, 30), (361, 30), ("30", 30), (True, 30), (None, 30)])
def test_chu_ky_ngoai_khoang_ve_mac_dinh(tmp_path, ck, mong):
    t = tmp_path / "n.json"
    t.write_text(json.dumps({"bat": True, "chu_ky_phut": ck}), encoding="utf-8", newline="\n")
    ch = cd.doc_cau_hinh_nhip(t)
    assert ch["bat"] is True and ch["chu_ky_phut"] == mong and ch["loi"] is None


def test_tep_cau_hinh_cua_repo_dung_khuon_va_bat_phai_co_loi_duyet():
    d = json.loads((REPO / "sync" / "nhip-nen-ket-noi.json").read_text(encoding="utf-8"))
    assert d["schema"] == "nhip_nen_ket_noi/v1"
    assert isinstance(d["bat"], bool)
    assert cd.CHU_KY_TOI_THIEU_PHUT <= d["chu_ky_phut"] <= cd.CHU_KY_TOI_DA_PHUT
    if d["bat"]:  # TQ-09: bật chỉ khi có lời bác sĩ nguyên văn
        duyet = d.get("duyet") or {}
        assert isinstance(duyet.get("loi"), str) and len(duyet["loi"].strip()) >= 10, "bật nhịp nền phải kèm lời duyệt nguyên văn"
        assert not duyet["loi"].lstrip().startswith(("<", "[CẦN"))
    assert cd.doc_cau_hinh_nhip()["loi"] is None


# ---- quyết định một nhịp -----------------------------------------------------------------------------------------------
def test_chua_bat_khong_chay():
    goi = []
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, {"bat": False, "chu_ky_phut": 30, "loi": None}, chay=lambda: goi.append(1))
    assert goi == [] and r["trang_thai"] == "chua_bat"


def test_cau_hinh_hong_khong_chay_va_ghi_loi():
    goi = []
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, {"bat": False, "chu_ky_phut": 30, "loi": "cấu hình nhịp nền HỎNG: x"},
                        chay=lambda: goi.append(1))
    assert goi == [] and r["trang_thai"] == "cau_hinh_hong" and "HỎNG" in r["loi"]


def test_bat_va_dia_xanh_lan_dau_thi_chay_va_ghi_luc():
    goi = []
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, BAT, chay=lambda: goi.append(1) or {"doi_chieu": True, "obsidian": True})
    assert goi == [1]
    assert r["trang_thai"] == "da_chay" and r["luc"] == 10_000.0 and r["loi"] is None
    assert r["ket_qua"] == {"doi_chieu": True, "obsidian": True}


@pytest.mark.parametrize("muc", ["VANG", "DO", "KHONG_DO"])
def test_dia_chua_xanh_thi_nhuong(muc):
    goi = []
    r = cd.nhip_ket_noi(muc, {}, 10_000.0, BAT, chay=lambda: goi.append(1))
    assert goi == [] and r["trang_thai"] == "nhuong_dia_chua_xanh"


def test_do_thieu_vi_khong_mo_duoc_thu_muc_log_thi_nhip_van_chay():
    """27/12/2026: tác vụ nền không mở được FileProviderLogs ở MỌI lượt. Mức THIEU mà cũng nhường thì nhịp KN-07 dừng hẳn."""
    goi = []
    r = cd.nhip_ket_noi("THIEU", {}, 10_000.0, BAT, chay=lambda: goi.append(1) or {})
    assert goi == [1] and r["trang_thai"] == "da_chay"


def test_chua_toi_chu_ky_thi_giu_nguyen():
    goi = []
    st = {"nhip_ket_noi": {"luc": 10_000.0, "trang_thai": "da_chay"}}
    assert cd.nhip_ket_noi("XANH", st, 10_000.0 + 29 * 60, BAT, chay=lambda: goi.append(1)) is None
    assert goi == []


def test_toi_chu_ky_thi_chay_lai():
    goi = []
    st = {"nhip_ket_noi": {"luc": 10_000.0, "trang_thai": "da_chay"}}
    r = cd.nhip_ket_noi("XANH", st, 10_000.0 + 30 * 60, BAT, chay=lambda: goi.append(1) or {})
    assert goi == [1] and r["luc"] == 10_000.0 + 30 * 60


def test_dong_ho_lui_khong_ket_vinh_vien():
    """Giờ máy lùi (luc cũ ở TƯƠNG LAI) ⇒ không coi là «chưa tới chu kỳ» mãi mãi."""
    goi = []
    st = {"nhip_ket_noi": {"luc": 99_999.0}}
    r = cd.nhip_ket_noi("XANH", st, 10_000.0, BAT, chay=lambda: goi.append(1) or {})
    assert goi == [1] and r["trang_thai"] == "da_chay"


def test_cong_tac_khan_thang_ca_khi_bat(monkeypatch):
    monkeypatch.setenv("EBM_KHONG_NHIP_KET_NOI", "1")
    goi = []
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, BAT, chay=lambda: goi.append(1))
    assert goi == [] and r["trang_thai"] == "tat_khan"


def test_loi_cua_nhip_khong_nem_va_duoc_ghi_lai():
    def hong():
        raise RuntimeError("EndNote không đọc được")
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, BAT, chay=hong)
    assert r["trang_thai"] == "loi" and "RuntimeError" in r["loi"] and r["luc"] == 10_000.0


def test_duoi_pytest_khong_tiem_chay_thi_khong_chay_that(monkeypatch):
    def cam(*a, **k):
        raise AssertionError("không được chạy nhịp thật dưới pytest")
    monkeypatch.setattr(cd, "_chay_nhip_that", cam)
    r = cd.nhip_ket_noi("XANH", {}, 10_000.0, BAT)
    assert r["trang_thai"] == "bo_qua_kiem_thu"


# ---- nhịp thật (tiêm công cụ giả) --------------------------------------------------------------------------------------
class _DcGia:
    def __init__(self, can):
        self.can, self.phong = can, 0

    def can_phong_lai(self, goc):
        assert Path(goc) == cd.REPO
        return self.can

    def phong_nen(self):
        self.phong += 1
        return True


@pytest.mark.parametrize("can, mong_phong", [(True, 1), (False, 0)])
def test_nhip_that_chi_phong_doi_chieu_khi_can_va_luon_kiem_vault(monkeypatch, can, mong_phong):
    dc = _DcGia(can)
    monkeypatch.setattr(cd, "_nap_cong_cu", lambda ten, tep: dc)
    lenh = []
    kq = cd._chay_nhip_that(spawner=lenh.append)
    assert dc.phong == mong_phong and kq["doi_chieu"] is bool(mong_phong)
    assert len(lenh) == 1
    l = lenh[0]
    assert l[1].endswith("xuat_obsidian.py") and "--phong-nen" in l and "--im" in l
    assert l[l.index("--goc-du-lieu") + 1] == str(cd.REPO)
    assert "--ap-dung" not in l  # vault chỉ ghi qua đường tự so vân tay của xuat_obsidian


# ---- nối dây: main() thật sự gọi nhịp (KN-05) ----------------------------------------------------------------------------
def _main_gia(monkeypatch, tmp_path, st_cu, nhip_tra):
    tep_state = tmp_path / "state.json"
    if st_cu is not None:
        tep_state.write_text(json.dumps(st_cu), encoding="utf-8", newline="\n")
    monkeypatch.setattr(cd, "TEP_STATE", tep_state)
    monkeypatch.setattr(cd, "do_mau", lambda: {"t": 20_000.0, "dia_trong": 100 * cd.GIB, "dia_tong": 228 * cd.GIB,
                                               "co_log": True, "log_tep": 10, "log_byte": cd.MIB, "do_do": False})
    goi = []
    monkeypatch.setattr(cd, "nhip_ket_noi", lambda muc, st, t: goi.append((muc, t)) or nhip_tra)
    ma = cd.main(["--im-khi-on"])
    return ma, goi, json.loads(tep_state.read_text(encoding="utf-8"))


def test_main_goi_nhip_va_ghi_ban_ghi_moi(monkeypatch, tmp_path):
    ma, goi, st = _main_gia(monkeypatch, tmp_path, None, {"luc": 20_000.0, "trang_thai": "da_chay"})
    assert ma == 0 and goi == [("XANH", 20_000.0)]
    assert st["nhip_ket_noi"]["trang_thai"] == "da_chay"


def test_main_giu_ban_ghi_cu_khi_nhip_tra_none(monkeypatch, tmp_path):
    cu = {"nhip_ket_noi": {"luc": 19_000.0, "trang_thai": "da_chay"}}
    ma, goi, st = _main_gia(monkeypatch, tmp_path, cu, None)
    assert goi and st["nhip_ket_noi"] == cu["nhip_ket_noi"]


def test_nhip_loi_khong_doi_ma_thoat_bo_canh_dia(monkeypatch, tmp_path):
    ma, _goi, st = _main_gia(monkeypatch, tmp_path, None, {"luc": 20_000.0, "trang_thai": "loi", "loi": "x"})
    assert ma == 0 and st["nhip_ket_noi"]["trang_thai"] == "loi"
