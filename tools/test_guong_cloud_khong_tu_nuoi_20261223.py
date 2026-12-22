#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vòng tự nuôi của gương Cloud (23/12/2026): 105 commit «chore(do-song)» trong ngày 22/12, cỡ 8–10 phút một lần.

Bảng việc trong gương chở trạng thái CI/PR/việc máy; mỗi lần đẩy sinh một lượt CI trên master, lượt đỏ vì GitHub không cấp
máy macOS lại làm gương đổi ⇒ đẩy tiếp. Luật mới: tin khẩn ghi ngay, tin nền chỉ ghi khi gương quá NHIP_TIN_NEN_GIO giờ.
"""
from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
_sp = importlib.util.spec_from_file_location("xuat_trang_thai_cloud_t20261223", HERE / "xuat_trang_thai_cloud.py")
XC = importlib.util.module_from_spec(_sp)
sys.modules[_sp.name] = XC
_sp.loader.exec_module(XC)

LUC = dt.datetime(2026, 12, 23, 4, 0, 0)
GOC = {
    "sinh_luc": LUC.isoformat(), "may": "Mac", "co_du_lieu_dashboard_that": True,
    "bo_dem": {
        "do_tuoi_chung_cu": {"ma_thoat": 0, "stdout": "152 chủ đề", "stderr": ""},
        "tu_de_xuat_viec": {"ma_thoat": 0, "stderr": "2026-12-23 04:00:00 | nạp 32159 PMID", "stdout":
                            "Giác quan đo được: 299/300\n👤 C1a: 0/6 cổng cứng có chữ ký\n🔴 CI repo gốc FAILURE\n2 PR chờ gộp"},
    },
    "so_da_duyet": {"quyet_dinh_da_duyet": {"quyet_dinh": ["QD-01"]}},
}


@pytest.fixture
def tep(tmp_path):
    p = tmp_path / "guong.json"
    p.write_text(json.dumps(GOC, ensure_ascii=False), encoding="utf-8")
    return p


def _doi(**kw) -> dict:
    m = copy.deepcopy(GOC)
    m["bo_dem"]["tu_de_xuat_viec"].update(kw)
    return m


NEN = _doi(stdout="Giác quan đo được: 303/304\n👤 C1a: 0/6 cổng cứng có chữ ký\n🟢 CI xanh\n5 PR chờ gộp\nWorktree tạm: 9",
           stderr="2026-12-23 04:10:00 | nạp 32200 PMID")


@pytest.mark.parametrize("phut", [1, 10, 120, 359])
def test_tin_nen_doi_trong_nhip_thi_khong_ghi(tep, phut):
    ghi, ly_do = XC.can_ghi(NEN, tep, LUC + dt.timedelta(minutes=phut))
    assert ghi is False, ly_do


@pytest.mark.parametrize("gio", [6, 7, 30])
def test_tin_nen_doi_qua_nhip_thi_ghi(tep, gio):
    assert XC.can_ghi(NEN, tep, LUC + dt.timedelta(hours=gio))[0] is True


def test_mot_ngay_mo_phien_lien_tuc_ghi_toi_da_bon_lan(tep):
    """Mô phỏng 22/12: 150 lượt hook trong 24 giờ, lượt nào chữ tin nền cũng khác."""
    lan = 0
    for i in range(1, 151):
        luc = LUC + dt.timedelta(minutes=9.6 * i)
        moi = _doi(stdout=f"👤 C1a: 0/6 cổng cứng có chữ ký\n{i} PR chờ gộp")
        moi["sinh_luc"] = luc.isoformat()
        if XC.can_ghi(moi, tep, luc)[0]:
            tep.write_text(json.dumps(moi, ensure_ascii=False), encoding="utf-8")
            lan += 1
    assert 1 <= lan <= 4, lan


def _khan_chu_ky():
    return _doi(stdout=GOC["bo_dem"]["tu_de_xuat_viec"]["stdout"].replace("0/6 cổng", "1/6 cổng"))


def _khan_bo_dem_khac():
    m = copy.deepcopy(GOC)
    m["bo_dem"]["do_tuoi_chung_cu"]["stdout"] = "153 chủ đề"
    return m


def _khan_duyet():
    m = copy.deepcopy(GOC)
    m["so_da_duyet"]["quyet_dinh_da_duyet"]["quyet_dinh"].append("QD-02")
    return m


@pytest.mark.parametrize("ten,dung", [("chữ ký cổng", _khan_chu_ky), ("mã thoát", lambda: _doi(ma_thoat=2)),
                                      ("bộ đếm khác", _khan_bo_dem_khac), ("quyết định đã duyệt", _khan_duyet)])
def test_tin_khan_doi_thi_ghi_ngay(tep, ten, dung):
    ghi, ly_do = XC.can_ghi(dung(), tep, LUC + dt.timedelta(minutes=1))
    assert ghi is True and "tin khẩn" in ly_do, (ten, ly_do)


def test_guong_mang_gio_tuong_lai_thi_ghi_lai(tep):
    ghi, ly_do = XC.can_ghi(copy.deepcopy(GOC), tep, LUC - dt.timedelta(hours=3))
    assert ghi is True and "tương lai" in ly_do


def test_khong_doi_gi_thi_van_giu_bay_ngay(tep):
    assert XC.can_ghi(copy.deepcopy(GOC), tep, LUC + dt.timedelta(days=6))[0] is False
    assert XC.can_ghi(copy.deepcopy(GOC), tep, LUC + dt.timedelta(days=7))[0] is True
