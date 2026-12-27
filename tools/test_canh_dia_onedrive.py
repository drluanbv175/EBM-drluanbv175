#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy canh đĩa + log OneDrive (02/10/2026): vòng lặp log OneDrive tái diễn lần thứ ba mà không có gì báo sớm.

Đo 02/10: log 20,7–24 GB, 24.796 tệp, ~54 tệp/phút, OneDrive 131% CPU. Kiểm HÀNH VI của hàm thuần `phan_loai` và các bảo đảm:
không đo được ⇒ KHÔNG_ĐO (không xanh); tốc độ chỉ tính khi có mẫu trước 2 phút–3 giờ; thông báo chống lặp; công cụ KHÔNG xoá gì.
27/12/2026: tác vụ nền không mở được FileProviderLogs, phiên Claude mở được ⇒ lấy tổng trừ tổng ra 🔴 giả +192 và +108 tệp/phút, còn tác
vụ nền thì 🟢 dù thiếu cả một thư mục. Phần cuối tệp dựng lại đúng ca đó trên thư mục thật.
27/12/2026 (chiều): một lần chép vài GiB từng ra 🔴 «cạn sau 0,4 giờ» kèm lời khuyên vào OneDrive. Nhóm «đĩa giảm» kiểm: giảm nhất thời thì
không báo, giảm liên tục 30 phút thì báo, lời khuyên theo đúng nguyên nhân.
Offline, không chạm OneDrive thật."""
from __future__ import annotations

import contextlib
import errno
import importlib.util as _ilu
import json
import os
import plistlib
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parent.parent
_spec = _ilu.spec_from_file_location("canh_dia", REPO / "tools" / "canh_dia_onedrive.py")
cd = _ilu.module_from_spec(_spec)
sys.modules["canh_dia"] = cd
_spec.loader.exec_module(cd)

GIB, MIB = cd.GIB, cd.MIB


LOG_CHINH = "~/Library/Logs/OneDrive"
LOG_FP = "~/Library/Group Containers/UBF8T346G9.OneDriveStandaloneSuite/FileProviderLogs"
KHONG_MO = {"mo_duoc": False, "tep": None, "byte": None, "do_do": False, "loi": "PermissionError EPERM"}


def _dem(tep, mb, do_do=False, loi=None):
    return {"mo_duoc": True, "tep": tep, "byte": int(mb * MIB), "do_do": do_do, "loi": loi}


def _mau(t=1000.0, dia_gib=100.0, log_mb=1.0, tep=10, co_log=True, do_do=False, thu_muc=None):
    """Mẫu đúng khuôn `do_mau` (chốt ở `test_mau_gia_dung_khuon_mau_that`). Không khai `thu_muc` ⇒ một thư mục giữ trọn số đo."""
    if thu_muc is None:
        thu_muc = {LOG_CHINH: _dem(tep, log_mb, do_do)} if co_log else {}
    mo = [v for v in thu_muc.values() if v["mo_duoc"]]
    return {"t": t, "dia_trong": int(dia_gib * GIB), "dia_tong": 228 * GIB, "co_log": bool(thu_muc),
            "log_tep": sum(v["tep"] for v in mo) if mo else None, "log_byte": sum(v["byte"] for v in mo) if mo else None,
            "do_do": any(v["do_do"] for v in thu_muc.values()), "thu_muc": thu_muc}


def _mau_cu(t, tep, mb, dia_gib=100.0):
    """Mẫu ghi trước 27/12/2026: chỉ có tổng, không nói đã đếm thư mục nào."""
    return {"t": t, "dia_trong": int(dia_gib * GIB), "dia_tong": 228 * GIB, "co_log": True, "log_tep": tep, "log_byte": int(mb * MIB),
            "do_do": False}


def test_mau_gia_dung_khuon_mau_that(tmp_path):
    that = cd.do_mau([tmp_path])
    assert set(that) == set(_mau())
    assert {frozenset(v) for v in that["thu_muc"].values()} == {frozenset(_dem(1, 1)), frozenset(KHONG_MO)}


# ---- ngưỡng tĩnh ----------------------------------------------------------------------------------------------------
def test_binh_thuong_la_xanh():
    assert cd.phan_loai(_mau(), None) == ("XANH", [])


@pytest.mark.parametrize("dia_gib,mong", [(9.9, "DO"), (10.0, "VANG"), (19.9, "VANG"), (20.0, "XANH"), (58.0, "XANH")])
def test_nguong_dia_trong(dia_gib, mong):
    assert cd.phan_loai(_mau(dia_gib=dia_gib), None)[0] == mong


@pytest.mark.parametrize("log_mb,mong", [(500, "XANH"), (1100, "VANG"), (8300, "DO"), (24000, "DO")])
def test_nguong_log_onedrive(log_mb, mong):
    assert cd.phan_loai(_mau(log_mb=log_mb, tep=24796), None)[0] == mong


def test_khong_do_duoc_dia_la_khong_do_khong_phai_xanh():
    m = _mau()
    m["dia_trong"] = None
    muc, ly = cd.phan_loai(m, None)
    assert muc == "KHONG_DO" and ly


def test_khong_thay_thu_muc_log_la_vang_khong_phai_xanh():
    muc, ly = cd.phan_loai(_mau(co_log=False), None)
    assert muc == "VANG" and any("KHÔNG biết" in x for x in ly)


def test_dem_do_dang_la_can_duoi_va_vang():
    muc, ly = cd.phan_loai(_mau(do_do=True), None)
    assert muc == "VANG" and any("CẬN DƯỚI" in x for x in ly)


# ---- tốc độ giữa hai mẫu ---------------------------------------------------------------------------------------------
def test_log_tang_nong_theo_tep_phut_la_do():
    truoc = _mau(t=1000.0, log_mb=10, tep=100)
    sau = _mau(t=1000.0 + 600, log_mb=12, tep=100 + 600 * 54 // 60)   # 54 tệp/phút (ca đo 02/10)
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "DO" and any("TĂNG NÓNG" in x for x in ly)


def test_log_tang_nong_theo_mb_phut_la_do():
    truoc = _mau(t=1000.0, log_mb=10, tep=100)
    sau = _mau(t=1000.0 + 300, log_mb=10 + 5 * 200, tep=105)           # 200 MB/phút
    assert cd.phan_loai(sau, truoc)[0] == "DO"


def test_log_tang_cham_khong_bao_dong():
    truoc = _mau(t=1000.0, log_mb=10, tep=100)
    assert cd.phan_loai(_mau(t=1000.0 + 600, log_mb=11, tep=110), truoc)[0] == "XANH"


def _chuoi_dia(diem, tong=228 * GIB):
    """Chạy lần lượt các lần đo [(phút, GiB trống)] qua đúng đường của `main` (hàng mốc + phân loại). Trả [(mức, lý do, giảm)]."""
    st, ra = {}, []
    for phut, gib in diem:
        mau = {**_mau(t=1_000_000.0 + phut * 60, dia_gib=gib), "dia_tong": tong}
        truoc = cd.mau_truoc(st)
        ra.append((*cd.phan_loai(mau, truoc), cd.xet_dia_giam(mau, truoc)))
        st = {"mau": mau, "lich_su_dia": cd.ghep_lich_su_dia(truoc, mau)}
    return ra


def _nhip(gib_dau, mb_phut, so_nhip, cach=5):
    """Các lần đo cách nhau `cach` phút, đĩa giảm đều `mb_phut`."""
    return [(i * cach, gib_dau - mb_phut * i * cach / 1024) for i in range(so_nhip)]


def test_dia_giam_mot_lan_khong_bao_dong():
    """Luật cũ báo 🔴 ở đúng cặp mẫu này: 800 MB/phút, còn 42 GiB ⇒ «cạn sau 0,9 giờ». Một cặp mẫu không nói được là chép một lần rồi thôi."""
    muc, ly, giam = _chuoi_dia([(0, 50.0), (10, 50.0 - 800 * 10 / 1024)])[-1]
    assert (muc, ly) == ("XANH", []) and giam["kieu"] == "ngan" and round(giam["mb_phut"]) == 800 and giam["gio_can"] < cd.DO_CAN_GIO


def test_ca_27_12_dia_tut_6_gib_roi_tu_ve_khong_lan_nao_do():
    """Đo thật 11:44–12:04: 21,3 → 15,5 → 19,4 GiB trong 10 phút. Chỉ còn 🟡 vì dưới 20 GiB, không 🔴 và không nói «cạn sau»."""
    ra = _chuoi_dia([(0, 21.4), (5, 21.3), (10, 18.4), (15, 15.5), (20, 19.4), (25, 19.6)])
    assert [muc for muc, _, _ in ra] == ["XANH", "XANH", "VANG", "VANG", "VANG", "VANG"]
    assert not any("giảm" in x or "cạn" in x for _, ly, _ in ra for x in ly)


@pytest.mark.parametrize("dai, mb_phut", [(10, 600), (20, 300), (20, 900)])
def test_mot_lan_chep_toi_20_phut_khong_bao_oan_du_nhip_do_roi_vao_dau(dai, mb_phut):
    """Một lần chép 10 phút có thể chạm tới ba khoảng đo: bản nháp đòi 15 phút vẫn báo oan nó ở hai trong năm pha."""
    for pha in range(5):
        ra = _chuoi_dia([(p, 50.0 - mb_phut * min(max(p - 10, 0), dai) / 1024) for p in range(pha, 60, 5)])
        assert {muc for muc, _, _ in ra} == {"XANH"} and any(g for _, _, g in ra), (pha, [ly for _, ly, _ in ra if ly])


def test_dia_giam_lien_tuc_30_phut_va_sap_can_thi_do():
    ra = _chuoi_dia(_nhip(60.0, 800, 8))
    assert [muc for muc, _, _ in ra] == ["XANH"] * 6 + ["DO", "DO"]
    assert ra[6][1] == ["đĩa giảm liên tục 30 phút, 800 MB/phút — cạn sau ~0.8 giờ"]
    assert "liên tục 35 phút" in ra[7][1][0], "nói đúng đã giảm bao lâu, không dừng ở 30"


def test_dia_giam_lien_tuc_nhung_con_lau_moi_can_chi_la_vang():
    muc, ly, _ = _chuoi_dia(_nhip(90.0, 200, 7))[-1]
    assert muc == "VANG" and ly == ["đĩa giảm liên tục 30 phút, 200 MB/phút (cạn sau ~7 giờ)"]


@pytest.mark.parametrize("tre, mong", [(0, "DO"), (50, "DO"), (120, "XANH")])
def test_nhip_dau_chay_tre_vai_chuc_giay_van_tinh_du_30_phut(tre, mong):
    """launchd không chạy đúng từng giây: nhịp đầu trễ 50 giây thì sáu nhịp sau chỉ dài 29 phút 10 giây. Hụt hẳn hai phút thì chờ nhịp nữa."""
    assert _chuoi_dia([(tre / 60, 60.0)] + _nhip(60.0, 800, 7)[1:])[-1][0] == mong


@pytest.mark.parametrize("giua", [44.0, 44.5, 43.9])
def test_mot_khoang_ngung_giam_thi_tinh_lai_tu_dau(giua):
    """50 → 47 → 44 rồi đứng (hoặc nhả chỗ, hoặc nhích 0,1 GiB): đoạn giảm đã đứt, phải đủ 30 phút mới sau đó."""
    ra = _chuoi_dia([(0, 50.0), (5, 47.0), (10, 44.0)] + [(15 + 5 * i, giua - 3 * i) for i in range(7)])
    assert [muc for muc, _, _ in ra] == ["XANH"] * 9 + ["DO"]


def test_mo_nhieu_phien_don_dap_khong_lam_du_30_phut_som_hon():
    """Mỗi phiên mở là thêm một lần đo. Đếm số lần đo mà không nhìn đồng hồ thì vài phiên mở liền nhau đã thành «kéo dài»."""
    ra = _chuoi_dia([(p / 2, 60.0 - 0.4 * p) for p in range(0, 70)])      # 0,5 phút một lần, 819 MB/phút
    do = [i / 2 for i, (muc, _, _) in enumerate(ra) if muc == "DO"]
    assert do and 29.0 <= do[0] <= 31.5, do[:3]


def test_lan_do_qua_gan_moc_cuoi_thi_so_voi_moc_xa_hon():
    """Mở phiên nửa phút sau nhịp nền: nửa phút đó đĩa đứng yên không có nghĩa là hết giảm, tụt 0,5 GiB cũng chưa nói lên điều gì."""
    dang_giam = _nhip(60.0, 800, 8)
    cuoi = dang_giam[-1][1]
    assert _chuoi_dia(dang_giam + [(35.5, cuoi)])[-1][0] == "DO"
    assert _chuoi_dia([(0, 50.0), (5, 50.0), (5.5, 49.5)])[-1][2] is None


def test_hang_moc_dia_gon_va_bo_moc_qua_3_gio():
    st = {}
    for giay in range(0, 5 * 3600, 60):
        mau = _mau(t=1_000_000.0 + giay)
        st = {"mau": mau, "lich_su_dia": cd.ghep_lich_su_dia(cd.mau_truoc(st), mau)}
    ds = st["lich_su_dia"]
    assert len(ds) <= 3 * 60 / 4 + 1 and all(b["t"] - a["t"] >= 240 for a, b in zip(ds, ds[1:]))
    assert mau["t"] - ds[0]["t"] <= 3 * 3600


def test_hai_lan_do_xa_nhau_thi_noi_chua_biet_khong_do():
    """Máy ngủ hoặc không có tác vụ nền: 50 → 30 GiB trong 60 phút, không ai đo ở giữa."""
    muc, ly, giam = _chuoi_dia([(0, 50.0), (60, 30.0)])[-1]
    assert muc == "VANG" and giam["kieu"] == "dut" and ly == [
        "đĩa giảm 20.0 GiB trong 60 phút, ở giữa không có lần đo nào — chưa biết còn giảm tiếp không"]
    assert _chuoi_dia([(0, 100.0), (60, 90.0)])[-1][0] == "XANH", "còn lâu mới cạn thì khỏi nói"
    assert _chuoi_dia([(0, 50.0), (181, 10.5)])[-1][2] is None, "quá 3 giờ: không so"


def test_lo_mot_nhip_nen_van_noi_duoc_lo_hai_nhip_thi_dut():
    def giam_deu(*phut):
        return _chuoi_dia([(p, 60.0 - 0.8 * p) for p in phut])[-1]
    assert giam_deu(0, 5, 15, 20, 25, 30)[0] == "DO"
    muc, _, giam = giam_deu(0, 5, 20, 25, 30, 35)
    assert muc == "XANH" and giam["kieu"] == "ngan" and round(giam["phut"]) == 15


def test_mau_cua_may_khac_khong_thanh_dia_giam():
    """`state/` nằm trong OneDrive: máy Windows ghi 200 GiB trống, vài phút sau Mac đo 40 GiB thì không phải đĩa vừa mất 160 GiB."""
    st = {"mau": {**_mau(t=1_000_000.0, dia_gib=200.0), "dia_tong": 476 * GIB}}
    st["lich_su_dia"] = cd.ghep_lich_su_dia({}, st["mau"])
    mau = _mau(t=1_000_300.0, dia_gib=40.0)
    assert cd.phan_loai(mau, cd.mau_truoc(st)) == ("XANH", []) and cd.xet_dia_giam(mau, cd.mau_truoc(st)) is None


def test_dong_ho_lui_hoac_moc_hong_khong_lam_sap():
    mau = _mau(t=1_000_000.0, dia_gib=30.0)
    for hong in ("x", [], [1, None, {"t": "a", "trong": 5}], [{"t": 2_000_000.0, "trong": 90 * GIB, "tong": 228 * GIB}]):
        truoc = {"lich_su_dia": hong}
        assert cd.xet_dia_giam(mau, truoc) is None
        assert cd.ghep_lich_su_dia(truoc, mau) == [{"t": mau["t"], "trong": mau["dia_trong"], "tong": 228 * GIB}]
    khong_do = {**mau, "dia_trong": None}
    assert cd.xet_dia_giam(khong_do, None) is None and cd.ghep_lich_su_dia(None, khong_do) == [] and cd.viec_nen_lam(khong_do, None) == []


@pytest.mark.parametrize("dt", [30, 119, 3 * 3600 + 10, -100])
def test_toc_do_chi_tinh_khi_mau_truoc_trong_cua_so_2_phut_3_gio(dt):
    truoc = _mau(t=1000.0, log_mb=1, tep=1, dia_gib=80.0)
    sau = _mau(t=1000.0 + dt, log_mb=9000, tep=900000, dia_gib=79.0)   # nhảy rất lớn nhưng khoảng cách mẫu không hợp lệ
    muc, ly = cd.phan_loai(sau, truoc)
    assert not any("TĂNG NÓNG" in x or "cạn sau" in x or "đĩa giảm" in x for x in ly), "không suy tốc độ từ hai mẫu quá gần/quá xa"
    assert muc == "DO"  # vẫn đỏ vì log tuyệt đối > 8 GiB — ngưỡng tĩnh không phụ thuộc mẫu trước


def test_mau_truoc_hong_hoac_thieu_khoa_khong_gay_sap():
    for truoc in ({}, {"t": None}, {"t": 900.0}, {"t": 900.0, "log_byte": None, "dia_trong": None}):
        assert cd.phan_loai(_mau(t=1500.0), truoc)[0] == "XANH"


# ---- lời khuyên theo đúng nguyên nhân (27/12/2026) ------------------------------------------------------------------------
def _khuyen(mau, truoc=None):
    assert cd.phan_loai(mau, truoc)[0] == "DO", "chỉ 🔴 mới có việc cho bác sĩ"
    return cd.viec_nen_lam(mau, truoc)


def _dang_can(log_mb=57, tep=538, **them):
    """(mẫu, mẫu trước) sau 30 phút giảm đều 800 MB/phút, còn 22,6 GiB: 🔴 chỉ vì đĩa giảm."""
    st = {}
    for phut, gib in _nhip(46.0, 800, 7):
        truoc, mau = cd.mau_truoc(st), _mau(t=1_000_000.0 + phut * 60, dia_gib=gib, log_mb=log_mb, tep=tep, **them)
        st = {"mau": mau, "lich_su_dia": cd.ghep_lich_su_dia(truoc, mau)}
    return mau, truoc


def test_dia_het_cho_ma_nhat_ky_nho_thi_khong_day_bac_si_sang_onedrive():
    """Đúng cảnh 27/12: nhật ký 57 MB/538 tệp, đĩa giảm vì việc khác, mà dòng đỏ vẫn khuyên vào OneDrive."""
    for mau, truoc in (_dang_can(), (_mau(dia_gib=9.0, log_mb=57, tep=538), None)):
        viec = _khuyen(mau, truoc)
        assert len(viec) == 1 and "canh_dung_luong_may.py --bao-cao" in viec[0]
        assert "Không phải do nhật ký OneDrive (chỉ 57 MB)" in viec[0] and "Sync Issues" not in viec[0]


@pytest.mark.parametrize("mau, truoc", [
    (_mau(log_mb=24000, tep=24796), None),
    (_mau(t=1600.0, log_mb=12, tep=640), _mau(t=1000.0, log_mb=10, tep=100))])
def test_nhat_ky_onedrive_phinh_thi_moi_dan_toi_onedrive(mau, truoc):
    viec = _khuyen(mau, truoc)
    assert len(viec) == 1 and "Sync Issues" in viec[0] and "KHÔNG bấm Reset" in viec[0]


def test_ca_hai_nguyen_nhan_thi_noi_ca_hai_viec():
    viec = _khuyen(_mau(dia_gib=6.0, log_mb=24000, tep=24796))
    assert len(viec) == 2 and "Sync Issues" in viec[0] and "canh_dung_luong_may.py" in viec[1]
    assert "Không phải do nhật ký" not in viec[1], "nhật ký 24 GB mà nói không phải do nó"


@pytest.mark.parametrize("them", [{"thu_muc": {LOG_CHINH: _dem(11, 0.2), LOG_FP: KHONG_MO}}, {"thu_muc": {LOG_CHINH: _dem(11, 0.2, do_do=True)}},
                                  {"thu_muc": {LOG_CHINH: _dem(11, 0.2, loi="PermissionError EACCES")}}, {"co_log": False}])
def test_chua_doc_het_nhat_ky_thi_khong_duoc_loai_tru_onedrive(them):
    """Tác vụ nền không mở được FileProviderLogs. Nói «không phải do OneDrive» ở đó là khẳng định điều không đo được."""
    viec = _khuyen(_mau(dia_gib=9.0, **them))
    assert "Chưa loại trừ được nhật ký OneDrive" in viec[0] and "Không phải do" not in viec[0]


def test_nhat_ky_vai_gib_thi_nhac_ca_onedrive():
    viec = _khuyen(_mau(dia_gib=9.0, log_mb=3072, tep=3000))
    assert "Nhật ký OneDrive chiếm 3.0 GiB" in viec[0] and "Sync Issues" in viec[0]


# ---- thông báo chống lặp -----------------------------------------------------------------------------------------------
def test_chi_thong_bao_khi_do_va_cach_nhau_60_phut():
    assert cd.can_thong_bao("DO", {}, 10_000.0) is True
    assert cd.can_thong_bao("DO", {"thong_bao_luc": 10_000.0 - 300}, 10_000.0) is False
    assert cd.can_thong_bao("DO", {"thong_bao_luc": 10_000.0 - 3700}, 10_000.0) is True
    for muc in ("VANG", "XANH", "KHONG_DO"):
        assert cd.can_thong_bao(muc, {}, 10_000.0) is False


# ---- đếm thư mục & state -----------------------------------------------------------------------------------------------
def test_dem_thu_muc_dung_so_tep_va_byte(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "x.log").write_bytes(b"1" * 100)
    (tmp_path / "y.log").write_bytes(b"2" * 50)
    d = cd.dem_thu_muc([tmp_path])
    assert (d["tep"], d["byte"], d["do_do"]) == (2, 150, False)


def test_dem_thu_muc_het_han_bao_do_do_khong_im_lang_cat(tmp_path):
    for i in range(50):
        (tmp_path / f"{i}.log").write_text("x")
    assert cd.dem_thu_muc([tmp_path], han_giay=-1)["do_do"] is True


def test_dem_thu_muc_khong_ton_tai_la_0_khong_sap(tmp_path):
    assert cd.dem_thu_muc([tmp_path / "khong-co"]) == {"tep": 0, "byte": 0, "do_do": False, "thu_muc": {}}
    assert cd.do_mau([tmp_path / "khong-co"])["co_log"] is False


def test_state_hong_thi_rong_khong_sap(tmp_path):
    p = tmp_path / "s.json"
    for noi_dung in ("", "{hỏng", "[]"):
        p.write_text(noi_dung, encoding="utf-8")
        assert cd.doc_state(p) == {}
    assert cd.doc_state(tmp_path / "khong-co.json") == {}


def test_ghi_state_nguyen_tu_va_doc_lai(tmp_path):
    p = tmp_path / "state" / "s.json"
    cd.ghi_state({"muc": "XANH", "mau": {"t": 1.0}}, p)
    assert cd.doc_state(p)["muc"] == "XANH" and list(p.parent.glob("*.tmp*")) == []


# ---- main đầu–cuối trên mẫu giả -----------------------------------------------------------------------------------------
def _chay_main(monkeypatch, tmp_path, mau, truoc_state=None, argv=()):
    monkeypatch.setattr(cd, "TEP_STATE", tmp_path / "s.json")
    monkeypatch.setattr(cd, "do_mau", lambda *a, **k: mau)
    monkeypatch.setattr(cd, "doc_state", lambda *a, **k: truoc_state or {})
    return cd.main(list(argv))


def test_main_xanh_im_lang_ma_0(monkeypatch, tmp_path, capsys):
    assert _chay_main(monkeypatch, tmp_path, _mau(t=time.time()), argv=["--im-khi-on"]) == 0
    assert capsys.readouterr().out == ""


def test_main_do_in_huong_dan_va_ma_2_khong_xoa_gi(monkeypatch, tmp_path, capsys):
    mau = _mau(t=time.time(), log_mb=24000, tep=24796)
    assert _chay_main(monkeypatch, tmp_path, mau, argv=["--im-khi-on"]) == 2
    out = capsys.readouterr().out
    assert "🔴" in out and "Sync Issues" in out and "KHÔNG bấm Reset" in out and "không xoá gì" in out


def test_main_khong_do_duoc_la_ma_3_va_in_trang(monkeypatch, tmp_path, capsys):
    m = _mau(t=time.time())
    m["dia_trong"] = None
    assert _chay_main(monkeypatch, tmp_path, m, argv=["--im-khi-on"]) == 3
    assert "⚪" in capsys.readouterr().out


def test_main_thong_bao_chi_goi_mot_lan_trong_60_phut(monkeypatch, tmp_path):
    goi = []
    monkeypatch.setattr(cd, "thong_bao_he_thong", lambda nd: goi.append(nd) or True)
    mau = _mau(t=time.time(), log_mb=24000, tep=24796)
    _chay_main(monkeypatch, tmp_path, mau, argv=["--thong-bao"])
    assert len(goi) == 1
    _chay_main(monkeypatch, tmp_path, mau, truoc_state={"thong_bao_luc": mau["t"] - 120}, argv=["--thong-bao"])
    assert len(goi) == 1, "lượt sau 2 phút không được thông báo lại"


@pytest.mark.parametrize("giay, mong", [(9, True), (45, True), (300, False)])
def test_may_nang_tai_van_gui_duoc_thong_bao(monkeypatch, giay, mong):
    """Đo 27/12/2026: osascript mất khoảng 9 giây lúc 11:49 và quá 10 giây lúc 11:43 nên thông báo rơi."""
    def chay(lenh, timeout, **_):
        if giay > timeout:
            raise cd.subprocess.TimeoutExpired(lenh, timeout)
    monkeypatch.setattr(cd.sys, "platform", "darwin")
    monkeypatch.setattr(cd.subprocess, "run", chay)
    assert cd.thong_bao_he_thong("x") is mong
    assert cd.HAN_THONG_BAO_GIAY * 2 < 300, "hai thông báo liền nhau vẫn phải xong trước lượt nền kế tiếp"


# ---- launchd ----------------------------------------------------------------------------------------------------------
def test_plist_chay_moi_5_phut_chi_do_va_bao():
    d = plistlib.loads(cd.tao_plist("/usr/bin/python3", Path("/x/tools/canh_dia_onedrive.py")))
    assert d["Label"] == cd.NHAN_LAUNCHD and d["StartInterval"] == 300 and d["RunAtLoad"] is True
    assert d["ProgramArguments"] == ["/usr/bin/python3", str(Path("/x/tools/canh_dia_onedrive.py")), "--im-khi-on", "--thong-bao"]
    assert not any(k in d for k in ("KeepAlive", "WatchPaths"))


def test_cai_launchd_mac_dinh_la_chay_kho_khong_ghi_gi(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(cd.sys, "platform", "darwin")
    monkeypatch.setattr(cd.os, "getuid", lambda: 501, raising=False)   # Windows không có os.getuid (CLAUDE.md §0.9)
    monkeypatch.setattr(cd.Path, "home", classmethod(lambda c: tmp_path))
    chay = []
    monkeypatch.setattr(cd.subprocess, "run", lambda *a, **k: chay.append(a) or None)
    assert cd.cai_launchd(False, False) == 0 and cd.cai_launchd(False, True) == 0
    assert chay == [] and not (tmp_path / "Library").exists(), "chạy khô không được ghi/gọi launchctl"
    assert "CHẠY KHÔ" in capsys.readouterr().out


def test_cai_launchd_thieu_getuid_thi_tu_choi_khong_sap(monkeypatch, capsys):
    monkeypatch.setattr(cd.sys, "platform", "darwin")
    monkeypatch.delattr(cd.os, "getuid", raising=False)
    assert cd.cai_launchd(True, False) == 3 and "uid" in capsys.readouterr().out


def test_cai_launchd_khong_phai_mac_la_mo_ta_ro_khong_gia_vo(monkeypatch, capsys):
    monkeypatch.setattr(cd.sys, "platform", "win32")
    assert cd.cai_launchd(True, False) == 3 and "Task Scheduler" in capsys.readouterr().out


def test_cong_cu_khong_co_lenh_xoa_hay_dung_tien_trinh():
    """Chốt chặn tính CHỈ ĐO: mã nguồn không được gọi xoá tệp/giết tiến trình (trừ gỡ plist của chính nó)."""
    nguon = (REPO / "tools" / "canh_dia_onedrive.py").read_text(encoding="utf-8")
    import ast
    cay = ast.parse(nguon)
    goi = {f"{n.func.value.id}.{n.func.attr}" for n in ast.walk(cay)
           if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)}
    cam = {"shutil.rmtree", "os.remove", "os.kill", "os.killpg"}
    assert not (goi & cam), goi & cam
    assert ".unlink" in nguon and nguon.count(".unlink(") <= 1, "unlink chỉ dùng để gỡ plist của chính công cụ"


def test_main_ghi_state_vao_duong_da_va_khong_dung_state_that(monkeypatch, tmp_path):
    """03/10/2026: `ghi_state(d, duong_dan=TEP_STATE)` chốt đường dẫn lúc import ⇒ test vá TEP_STATE mà main() vẫn ghi vào
    state/ THẬT của repo (phát hiện vì cây worktree bẩn sau khi chạy bộ test)."""
    tep = tmp_path / "state-gia" / "canh.json"
    monkeypatch.setattr(cd, "TEP_STATE", tep)
    mau = _mau(t=1000.0)
    monkeypatch.setattr(cd, "do_mau", lambda *a, **k: mau)
    cd.main(["--im-khi-on"])
    assert tep.exists() and cd.doc_state()["mau"]["t"] == 1000.0


# ---- 27/12/2026: hai nơi đo có quyền đọc khác nhau -----------------------------------------------------------------------
@pytest.mark.parametrize("phut, do_gia", [(504 / 192, 192), (504 / 108, 108)])
def test_ca_do_27_12_mau_nen_thieu_mot_thu_muc_khong_ra_do_gia(phut, do_gia):
    """Đúng hai lần báo giả: mẫu nền 11 tệp (không mở được FileProviderLogs), phiên đếm thêm 504 tệp ở đó."""
    nen = _mau(t=1000.0, thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: KHONG_MO})
    phien = _mau(t=1000.0 + phut * 60, thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: _dem(504, 57)})
    assert round((phien["log_tep"] - nen["log_tep"]) / phut) == do_gia, "tổng trừ tổng ra đúng con số đã báo giả"
    assert cd.phan_loai(phien, nen) == ("XANH", [])


def test_khong_co_thu_muc_chung_thi_khong_ket_luan_toc_do():
    truoc = _mau(t=1000.0, thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: KHONG_MO})
    sau = _mau(t=1300.0, thu_muc={LOG_CHINH: KHONG_MO, LOG_FP: _dem(9000, 5)})
    assert cd.toc_do_log(sau, truoc) == {}
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "THIEU" and not any("TĂNG NÓNG" in x for x in ly)


def test_khong_mo_duoc_mot_thu_muc_thi_khong_xanh_khong_do_va_noi_ro_thu_muc():
    muc, ly = cd.phan_loai(_mau(thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: KHONG_MO}), None)
    assert muc == "THIEU" and len(ly) == 1
    assert LOG_FP in ly[0] and "KHÔNG mở được" in ly[0] and "EPERM" in ly[0] and LOG_CHINH not in ly[0]


def test_thieu_quyen_khong_che_bao_do_that_o_phan_mo_duoc():
    truoc = _mau(t=1000.0, thu_muc={LOG_CHINH: _dem(100, 10), LOG_FP: KHONG_MO})
    sau = _mau(t=1600.0, thu_muc={LOG_CHINH: _dem(640, 12), LOG_FP: KHONG_MO})       # +54 tệp/phút ở thư mục cả hai cùng mở được
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "DO" and "+54 tệp/phút" in ly[0] and LOG_CHINH in ly[0]
    assert any("KHÔNG mở được" in x for x in ly), "đang đỏ vẫn phải nói còn phần chưa đo"
    assert cd.phan_loai(_mau(dia_gib=15, thu_muc=sau["thu_muc"]), None)[0] == "VANG"


def test_thu_muc_vua_duoc_don_khong_che_thu_muc_dang_tang():
    truoc = _mau(t=1000.0, thu_muc={LOG_CHINH: _dem(900, 90), LOG_FP: _dem(500, 50)})
    sau = _mau(t=1600.0, thu_muc={LOG_CHINH: _dem(10, 1), LOG_FP: _dem(1040, 104)})
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "DO" and "+54 tệp/phút" in ly[0] and LOG_FP in ly[0] and LOG_CHINH not in ly[0]


def test_lan_do_truoc_con_thieu_thi_khong_lam_moc():
    """Thiếu ở lần đo TRƯỚC (hết hạn, sót mục con) cũng ra hiệu số giả y như thiếu cả thư mục; thiếu ở lần SAU thì tốc độ chỉ thấp hơn thật."""
    sau = _mau(t=1600.0, thu_muc={LOG_FP: _dem(9000, 90)})
    for truoc in (_dem(100, 1, do_do=True), _dem(100, 1, loi="PermissionError EPERM")):
        assert cd.toc_do_log(sau, _mau(t=1000.0, thu_muc={LOG_FP: truoc})) == {}
    sau_do_dang = _mau(t=1600.0, thu_muc={LOG_FP: _dem(9000, 90, do_do=True)})
    assert cd.phan_loai(sau_do_dang, _mau(t=1000.0, thu_muc={LOG_FP: _dem(100, 1)}))[0] == "DO"


def test_mau_cu_chua_co_truong_moi_van_doc_duoc():
    """Không biết mẫu cũ đã đếm thư mục nào ⇒ không suy tốc độ log; chỗ trống của đĩa thì vẫn lấy làm mốc đầu tiên."""
    phien = _mau(t=1300.0, thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: _dem(504, 57)})
    assert cd.phan_loai(phien, _mau_cu(1000.0, 11, 0.2)) == ("XANH", [])
    giam = cd.xet_dia_giam(phien, _mau_cu(1000.0, 11, 0.2, dia_gib=103.0))
    assert giam["kieu"] == "ngan" and round(giam["gib"], 1) == 3.0


def _tu_choi(monkeypatch):
    """Tập đường dẫn bị từ chối mở: `scandir` ném EPERM còn `stat` vẫn trả lời, đúng điều tác vụ nền gặp trên macOS."""
    cam: set[str] = set()
    that = os.scandir

    def gia(duong="."):
        if str(duong) in cam:
            raise PermissionError(errno.EPERM, "Operation not permitted", str(duong))
        return that(duong)
    monkeypatch.setattr(cd.os, "scandir", gia)
    return cam


def test_thu_muc_khong_mo_duoc_la_khong_do_duoc_khong_phai_0(monkeypatch, tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    for d in (a, b):
        d.mkdir()
        (d / "x.log").write_bytes(b"1" * 100)
    _tu_choi(monkeypatch).add(str(b))
    d = cd.dem_thu_muc([a, b])
    assert d["thu_muc"][cd.khoa_thu_muc(b)] == KHONG_MO
    assert d["thu_muc"][cd.khoa_thu_muc(a)] == {"mo_duoc": True, "tep": 1, "byte": 100, "do_do": False, "loi": None}
    assert (d["tep"], d["byte"]) == (1, 100)
    ca_hai = cd.do_mau([b])
    assert ca_hai["co_log"] is True and ca_hai["log_tep"] is None and ca_hai["log_byte"] is None, "không mở được cái nào ⇒ không có tổng"
    assert cd.mo_ta_log(ca_hai) == "log KHÔNG đo được" and cd.phan_loai({**ca_hai, "dia_trong": 100 * GIB}, None)[0] == "THIEU"


def test_thu_muc_con_khong_mo_duoc_la_can_duoi_va_noi_ra(monkeypatch, tmp_path):
    con = tmp_path / "con"
    con.mkdir()
    (tmp_path / "x.log").write_bytes(b"1" * 100)
    _tu_choi(monkeypatch).add(str(con))
    v = cd.do_mau([tmp_path])["thu_muc"][cd.khoa_thu_muc(tmp_path)]
    assert v == {"mo_duoc": True, "tep": 1, "byte": 100, "do_do": False, "loi": "PermissionError EPERM"}
    muc, ly = cd.phan_loai(_mau(thu_muc={LOG_CHINH: v}), None)
    assert muc == "THIEU" and "CẬN DƯỚI" in ly[0]


@pytest.mark.parametrize("loi_tep, mong", [(PermissionError(errno.EACCES, "x"), "PermissionError EACCES"),
                                           (FileNotFoundError(errno.ENOENT, "x"), None)])
def test_tep_khong_hoi_duoc_dung_luong_la_do_thieu_tep_vua_mat_thi_khong(monkeypatch, tmp_path, loi_tep, mong):
    def hong(**k):
        raise loi_tep
    tep = SimpleNamespace(path="x", is_dir=lambda **k: False, is_file=lambda **k: True, stat=hong)
    monkeypatch.setattr(cd.os, "scandir", lambda d=".": contextlib.nullcontext([tep]))
    assert cd.dem_mot_thu_muc(tmp_path, time.monotonic() + 60)["loi"] == mong


def test_thu_muc_con_vua_bi_don_mat_thi_khong_phai_do_thieu(monkeypatch, tmp_path):
    """OneDrive dọn nhật ký ngay lúc đang đếm: không còn gì để đếm, nên không được biến thành «không đọc được»."""
    con = tmp_path / "con"
    con.mkdir()
    that = os.scandir

    def gia(duong="."):
        if str(duong) == str(con):
            raise FileNotFoundError(errno.ENOENT, "No such file or directory", str(duong))
        return that(duong)
    monkeypatch.setattr(cd.os, "scandir", gia)
    v = cd.do_mau([tmp_path])["thu_muc"][cd.khoa_thu_muc(tmp_path)]
    assert v == {"mo_duoc": True, "tep": 0, "byte": 0, "do_do": False, "loi": None}


def test_het_han_truoc_khi_toi_luot_khong_tinh_la_0(tmp_path):
    d = cd.dem_thu_muc([tmp_path], han_giay=-1)
    assert d["tep"] is None and d["thu_muc"][cd.khoa_thu_muc(tmp_path)]["mo_duoc"] is False
    mau = _mau(thu_muc=d["thu_muc"])
    muc, ly = cd.phan_loai(mau, None)
    assert muc == "VANG" and any("CẬN DƯỚI" in x for x in ly) and not any("KHÔNG mở được" in x for x in ly)
    assert cd.mo_ta_log(mau) == "log KHÔNG đo được"


def test_bi_tu_choi_hoi_van_la_thu_muc_co_that(monkeypatch, tmp_path):
    tep = tmp_path / "tep"
    tep.write_text("x")
    assert [cd._co_that(p) for p in (tmp_path, tep, tmp_path / "khong-co", tep / "con")] == [True, False, False, False]
    that = os.stat

    def gia(duong, *a, **k):
        if str(duong) == str(tmp_path):
            raise PermissionError(errno.EPERM, "Operation not permitted")
        return that(duong, *a, **k)
    monkeypatch.setattr(cd.os, "stat", gia)
    assert cd._co_that(tmp_path) is True


class _MayGia:
    """Một máy: hai thư mục log, một state chung. `nen()` là tác vụ nền 5 phút (không mở được FileProviderLogs), `phien()` là hook đầu
    phiên, `chay_tay()` là bác sĩ gõ lệnh (cả hai mở được hết). Chạy qua `main()` và phép đếm thật; chỉ giả đồng hồ, dung lượng đĩa, nội
    dung hai thư mục (đếm hàng nghìn tệp mà không ghi tệp nào ra đĩa) và quyền mở."""

    def __init__(self, monkeypatch, tmp_path, capsys):
        self.log, self.fp = tmp_path / "Logs" / "OneDrive", tmp_path / "FileProviderLogs"
        self.so_tep, self.cam = {str(self.log): 11, str(self.fp): 504}, set()
        self.capsys, self.t, self.trong_gib = capsys, 0.0, 100
        self.state, self.thong_bao = tmp_path / "state" / "canh.json", []
        do_that, quet_that = cd.do_mau, os.scandir
        tep = SimpleNamespace(path="x", is_dir=lambda **k: False, is_file=lambda **k: True, stat=lambda **k: SimpleNamespace(st_size=20))

        def quet(duong="."):
            if str(duong) in self.cam:
                raise PermissionError(errno.EPERM, "Operation not permitted", str(duong))
            return contextlib.nullcontext([tep] * self.so_tep[str(duong)]) if str(duong) in self.so_tep else quet_that(duong)
        monkeypatch.setattr(cd.os, "scandir", quet)
        monkeypatch.setattr(cd, "TEP_STATE", self.state)
        monkeypatch.setattr(cd.shutil, "disk_usage", lambda p: SimpleNamespace(total=228 * GIB, free=self.trong_gib * GIB))
        monkeypatch.setattr(cd, "do_mau", lambda: do_that([self.log, self.fp], bay_gio=1_798_000_000.0 + self.t))
        monkeypatch.setattr(cd, "thong_bao_he_thong", lambda nd, td="đỏ": self.thong_bao.append((td, nd)) or True)

    def _chay(self, phut, argv):
        self.t = phut * 60
        ma = cd.main(argv)
        return ma, self.capsys.readouterr().out, json.loads(self.state.read_text(encoding="utf-8"))

    def nen(self, phut, mo_duoc=False):
        self.cam = set() if mo_duoc else {str(self.fp)}
        try:
            return self._chay(phut, ["--im-khi-on", "--thong-bao"])
        finally:
            self.cam = set()

    def phien(self, phut):
        return self._chay(phut, ["--im-khi-on"])

    def chay_tay(self, phut):
        return self._chay(phut, [])


@pytest.fixture
def may(monkeypatch, tmp_path, capsys):
    return _MayGia(monkeypatch, tmp_path, capsys)


def test_mo_phien_ngay_sau_mau_nen_hai_lan_deu_im(may):
    """Tiêu chí xong của phiên sửa: mở phiên hai lần lúc tác vụ nền vừa ghi mẫu mà không còn đỏ giả."""
    assert may.nen(0)[0] == 3
    for nen, phien in ((5, 5 + 504 / 192), (10, 10 + 504 / 108)):
        may.nen(nen)
        assert may.phien(phien)[:2] == (0, "")


def test_tac_vu_nen_ghi_dung_su_that_vao_state(may):
    ma, out, st = may.nen(0)
    fp = cd.khoa_thu_muc(may.fp)
    assert ma == 3 and st["muc"] == "THIEU" and fp in st["ly_do"][0] and out.startswith("⚪") and "chỉ phần mở được" in out
    assert st["mau"]["log_tep"] == 11 and st["mau"]["thu_muc"][fp]["tep"] is None
    assert st["thong_bao_luc"] == 0, "thiếu quyền đọc không phải báo động đỏ"
    assert st["nhip_ket_noi"]["trang_thai"] != "nhuong_dia_chua_xanh", "tác vụ nền đo thiếu ở mọi lượt: nhường là nhịp KN-07 dừng hẳn"


def test_vong_lap_that_o_thu_muc_nen_khong_mo_duoc_van_ra_do_o_phien_sau(may):
    """Mẫu nền chen giữa không được xoá mốc: nếu chỉ so với mẫu liền trước thì FileProviderLogs không bao giờ còn tốc độ."""
    may.phien(0)
    may.nen(5)
    may.so_tep[str(may.fp)] += 54 * 8
    may.nen(6)
    ma, out, _ = may.phien(8)
    assert ma == 2 and "+54 tệp/phút" in out and cd.khoa_thu_muc(may.fp) in out


def test_moc_qua_3_gio_thi_bo(may):
    may.phien(0)
    may.so_tep[str(may.fp)] += 9000
    assert may.phien(181)[:2] == (0, "")


def test_thieu_quyen_chi_thong_bao_mot_lan_ke_ca_khi_co_phien_chen_giua(may):
    for i in range(6):
        may.nen(5 * i)
        may.phien(5 * i + 3)
    assert len(may.thong_bao) == 1
    tieu_de, noi_dung = may.thong_bao[0]
    assert "canh chưa đủ" in tieu_de and "FileProviderLogs" in noi_dung and len(noi_dung) <= 180
    may.nen(40, mo_duoc=True)
    assert len(may.thong_bao) == 1
    may.nen(45)
    assert len(may.thong_bao) == 2, "mất quyền lần nữa thì phải báo lại"


def test_dang_do_thi_nhuong_thong_bao_do_het_do_moi_bao_thieu(may):
    may.trong_gib = 9
    may.nen(0)
    assert [td for td, _ in may.thong_bao] == ["đỏ"]
    may.trong_gib = 100
    may.nen(70)
    assert len(may.thong_bao) == 2 and "canh chưa đủ" in may.thong_bao[1][0]


def test_chay_tay_noi_tac_vu_nen_dang_mu_o_dau_con_hook_thi_im(may):
    may.nen(0)
    assert may.phien(3)[1] == ""
    ma, out, _ = may.chay_tay(6)
    assert ma == 0 and "🟢" in out and "Tác vụ nền" in out and cd.khoa_thu_muc(may.fp) in out


def test_state_cu_that_chay_tron_main_va_nang_len_khuon_moi(may):
    may.state.parent.mkdir(parents=True)
    may.state.write_text(json.dumps({"mau": _mau_cu(1_798_000_000.0 - 300, 11, 0.2), "muc": "XANH", "ly_do": [], "thong_bao_luc": 5.0}),
                         encoding="utf-8", newline="\n")
    ma, out, st = may.phien(0)
    assert (ma, out) == (0, "") and set(st["moc_log"]) == {cd.khoa_thu_muc(may.log), cd.khoa_thu_muc(may.fp)}
    assert st["thong_bao_luc"] == 5.0 and st["thieu_da_bao"] == []


@pytest.mark.parametrize("hong", [{"moc_log": "x", "thieu_da_bao": "x", "mau": []}, {"moc_log": {"a": 1, "b": {"t": "x"}}, "mau": {"thu_muc": []}}])
def test_state_hong_o_truong_moi_khong_lam_sap(may, hong):
    may.state.parent.mkdir(parents=True)
    may.state.write_text(json.dumps(hong), encoding="utf-8", newline="\n")
    assert may.phien(0)[:2] == (0, "")


# ---- 27/12/2026 (chiều): đĩa giảm nhất thời, chạy trọn qua main() ----------------------------------------------------------
def test_mo_phien_luc_dang_chep_vai_gib_thi_hook_im(may):
    """Tác vụ nền đo lúc 0 và 5 phút, bác sĩ mở phiên ở phút thứ 8 giữa lúc đĩa đang giảm 1.024 MB/phút. Luật cũ ra 🔴 «cạn sau 0,4 giờ»."""
    may.trong_gib = 28
    may.nen(0)
    may.nen(5)
    may.trong_gib = 25
    assert may.phien(8)[:2] == (0, "")
    ma, out, _ = may.chay_tay(8.2)
    assert ma == 0 and "🟢" in out and "Đĩa vừa giảm 3.0 GiB trong 3 phút" in out and "chưa báo động" in out


def test_dia_giam_keo_dai_thi_nen_bao_mot_lan_va_phien_noi_dung_viec(may):
    for i in range(8):
        may.trong_gib = 60 - 4 * i
        may.nen(5 * i, mo_duoc=True)
    assert [td for td, _ in may.thong_bao] == ["đỏ"] and "đĩa giảm liên tục 30 phút" in may.thong_bao[0][1]
    may.trong_gib = 30
    ma, out, st = may.phien(37.5)
    assert ma == 2 and "đĩa giảm liên tục" in out and "canh_dung_luong_may.py --bao-cao" in out
    assert "Sync Issues" not in out and "Không phải do nhật ký OneDrive" in out and st["muc"] == "DO"


def test_dang_vang_vi_dia_thap_thi_hook_khong_ke_them_chuyen_dia_vua_giam(may):
    """Hook đầu phiên chỉ nói điều cần làm. «Chưa báo động» là chuyện của người đang tự gõ lệnh để xem."""
    may.trong_gib = 19
    may.nen(0, mo_duoc=True)
    may.trong_gib = 16
    ma, out, _ = may.phien(5)
    assert ma == 1 and out.startswith("🟡") and "đĩa trống 16.0 GiB" in out and "vừa giảm" not in out
    assert "Đĩa vừa giảm 3.0 GiB trong 5 phút" in may.chay_tay(5.2)[1]


def test_dang_giam_nhanh_thi_nhip_nen_van_nhuong(may, monkeypatch):
    """Mức xanh không có nghĩa là được chép thêm: nhịp nền có thể chép dự phòng cả thư viện EndNote vào lúc đĩa đang vơi."""
    hoi = []
    monkeypatch.setattr(cd, "nhip_ket_noi", lambda muc, st, t: hoi.append(muc))
    may.trong_gib = 40
    may.nen(0, mo_duoc=True)
    may.trong_gib = 36
    ma, _, st = may.nen(5, mo_duoc=True)
    assert (ma, st["muc"]) == (0, "XANH") and hoi[0] in cd.MUC_CHAY_NHIP and hoi[1] not in cd.MUC_CHAY_NHIP


def test_thong_bao_cho_lau_khong_de_mau_moi_hon_cua_phien(may, monkeypatch):
    """Trong lúc tác vụ nền chờ macOS nhận thông báo, một phiên mở ra và đếm trọn cả hai thư mục. Ghi đè bằng mẫu nền là mất mốc đó."""
    def cham(nd, td="đỏ"):
        may.thong_bao.append((td, nd))
        monkeypatch.setattr(cd, "thong_bao_he_thong", lambda *a: True)
        may.phien(1)
        return True
    monkeypatch.setattr(cd, "thong_bao_he_thong", cham)
    may.trong_gib = 9
    may.nen(0, mo_duoc=True)
    st = json.loads(may.state.read_text(encoding="utf-8"))
    assert st["mau"]["t"] == 1_798_000_060.0 and st["thong_bao_luc"] == 1_798_000_000.0
    assert may.nen(5)[2]["thong_bao_luc"] == 1_798_000_000.0 and len(may.thong_bao) == 1, "đã báo rồi thì 60 phút sau mới báo lại"


def test_khong_co_gi_de_bao_thi_chi_ghi_state_mot_lan(may, monkeypatch):
    """`state/` nằm trong OneDrive, mỗi lần ghi là một lần tải lên; tác vụ nền chạy 288 lượt mỗi ngày."""
    dem, that = [], cd.ghi_state
    monkeypatch.setattr(cd, "ghi_state", lambda d, *a: dem.append(1) or that(d, *a))
    may.nen(0, mo_duoc=True)
    assert len(dem) == 1


def test_state_truoc_ban_nay_chay_tron_main_va_co_hang_moc(may):
    may.state.parent.mkdir(parents=True)
    mau = {**_mau(t=1_798_000_000.0 - 300, dia_gib=104.0), "thu_muc": {}}
    may.state.write_text(json.dumps({"mau": mau, "muc": "XANH", "ly_do": []}), encoding="utf-8", newline="\n")
    ma, out, st = may.phien(0)
    assert (ma, out) == (0, "") and [round(x["trong"] / GIB) for x in st["lich_su_dia"]] == [104, 100]
