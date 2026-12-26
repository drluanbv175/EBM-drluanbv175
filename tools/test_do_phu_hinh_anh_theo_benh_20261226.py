# -*- coding: utf-8 -*-
"""Độ phủ hình ảnh theo BỆNH và chốt quét chữ trên ảnh (26/12/2026, BH214). Ngoại tuyến, tệp tạm, không PII. Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import importlib.util
import json
import re
import struct
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten, tep):
    sp = importlib.util.spec_from_file_location(ten, tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


D = _nap("_t_dpb", REPO / "tools" / "do_phu_hinh_anh_theo_benh.py")
K = D.KHO
HA = _nap("_t_dpb_ha", REPO / "tools" / "obsidian_hinh_anh.py")
SO = {"a.jpg": {"w": 1200, "h": 900}, "b.jpg": {"w": 700, "h": 700}}
MUC = {"HinhAnh_X": {"ITEM-01": ["a.jpg"], "ITEM-02": ["b.jpg"], "ITEM-03": [], "ITEM-04": ["mat.jpg"]}}


def _do(*muc):
    return D.do({"Nhóm": [{"ten": "Bệnh", "muc": list(muc)}]}, MUC, SO)


# ───────────── danh mục thật ─────────────
def test_danh_muc_that_hop_le_va_bang_deu_da_khai_ten():
    dm = D.doc_danh_muc(D.DANH_MUC.read_text(encoding="utf-8"))
    bang = set(HA.doc_bang((REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8")))
    dung = {x.split("#")[0] for ds in dm.values() for b in ds for x in b.get("muc", ())}
    assert sum(map(len, dm.values())) >= 267 and dung <= bang, sorted(dung - bang)
    assert not [b["ten"] for ds in dm.values() for b in ds if b.get("thieu") == 1], "bệnh gặp hằng ngày phải có mục hình ảnh"


@pytest.mark.parametrize("b", [{"ten": "A"}, {"ten": "A", "muc": ["HinhAnh_X"]}, {"ten": "A", "thieu": 2}, {"ten": "A", "thieu": 4, "ly_do": "x" * 20},
                               {"ten": "A", "thieu": 2, "ly_do": "x" * 20, "muc": ["HinhAnh_X#ITEM-01"]}, {"ten": "", "muc": ["HinhAnh_X#ITEM-01"]}])
def test_khai_hong_thi_keu(b):
    with pytest.raises(ValueError):
        D.doc_danh_muc(json.dumps({"benh": {"N": [b]}}))


def test_trung_ten_benh_thi_keu():
    b = {"ten": "A", "muc": ["HinhAnh_X#ITEM-01"]}
    with pytest.raises(ValueError):
        D.doc_danh_muc(json.dumps({"benh": {"N": [b], "M": [{**b, "ten": "a"}]}}))


# ───────────── phép đo ─────────────
def test_co_anh_that_moi_tinh_la_co_hinh():
    assert _do("HinhAnh_X#ITEM-01")["co_hinh"] == 1
    assert [x["ten"] for x in _do("HinhAnh_X#ITEM-03")["chua_anh"]] == ["Bệnh"] and _do("HinhAnh_X#ITEM-03")["co_hinh"] == 0


@pytest.mark.parametrize("x", ["HinhAnh_X#ITEM-09", "HinhAnh_Y#ITEM-01", "HinhAnh_X#ITEM-04"])
def test_con_tro_gay_khong_tinh_la_du_du_muc_khac_con(x):
    kq = _do("HinhAnh_X#ITEM-01", x)
    assert kq["co_hinh"] == 0 and kq["gay"] == [{"ten": "Bệnh", "muc": [x]}]


def test_anh_nho_duoc_neu_ten():
    assert _do("HinhAnh_X#ITEM-02")["mo"] == ["b.jpg"] and _do("HinhAnh_X#ITEM-01")["mo"] == []


def test_lay_ban_moi_nhat_va_bo_bang_khong_doc_duoc(tmp_path):
    for n in ("HinhAnh_X_NgoaiTru_20261225", "HinhAnh_X_NgoaiTru_20261226", "HinhAnh_Z_20261226"):
        (tmp_path / ("WebDashboard_EBM_VanDeCuThe_%s.html" % n)).write_text(n, encoding="utf-8")

    def trich(t):
        if "_Z_" in t:
            raise ValueError
        return {"items": [{"id": "ITEM-01", "images": [{"file": t[-8:] + ".jpg"}]}]}
    ds = sorted(tmp_path.glob("*.html"))
    for thu_tu in (ds, ds[::-1]):                          # hệ tệp trả tên theo thứ tự nào cũng phải lấy bản mới nhất
        dash = type("Dash", (), {"glob": lambda _s, _m, t=thu_tu: iter(t)})()
        assert D.muc_hien_hanh(dash, {"HinhAnh_X_NgoaiTru", "HinhAnh_Z"}, trich) == {"HinhAnh_X_NgoaiTru": {"ITEM-01": ["20261226.jpg"]}}


def test_khong_co_du_lieu_thi_noi_khong_do_duoc(tmp_path, capsys):
    assert D.main(["--dash", str(tmp_path)]) == 2 and "KHÔNG ĐO ĐƯỢC" in capsys.readouterr().out


# ───────────── chữ trên ảnh ─────────────
@pytest.mark.parametrize("chu", ["1234567", "ID 00123456", "12/03/2019", "2019-03-12", "12-MAR-2020", "Name: Tran", "DOB : 1970", "045Y"])
def test_dau_dinh_danh_bi_bat(chu):
    assert K.dau_dinh_danh([chu]) == [chu]


@pytest.mark.parametrize("chu", ["A", "R", "5.40 cm", "13.5 mm", "SIMPLE CYST", "120 kV", "W 400 L 40", "Patient 1", "12345", "0.123456"])
def test_chu_thuong_tren_phim_khong_bi_bat(chu):
    assert K.dau_dinh_danh([chu]) == []


@pytest.fixture()
def kho(tmp_path):
    (tmp_path / "goc").mkdir()
    (tmp_path / "goc" / "a.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + struct.pack(">II", 1200, 800))
    (tmp_path / "dash").mkdir()
    return tmp_path / "dash", {**K.MAU, "tep": str(tmp_path / "goc" / "a.png"), "ten": "ct.png", "pmid": "1"}


def _them(dash, x, chu):
    ra = []
    ma = K.them(dash, [x], True, tra=lambda ds: {d: "ok" for d in ds}, noi=ra.append, lay=lambda ds: chu)
    return ma, "\n".join(ra), K.doc_so(dash)


def test_anh_lo_dinh_danh_khong_vao_kho_tru_khi_nguoi_xem_ghi_ro(kho):
    dash, x = kho
    ma, noi, so = _them(dash, x, {"a.png": ["1234567"]})
    assert ma == 1 and so == {} and "1234567" not in noi, "không in lại mã người bệnh ra màn hình"
    assert _them(dash, {**x, "chu_da_xem": "ok"}, {"a.png": ["1234567"]})[0] == 1
    ma, _n, so = _them(dash, {**x, "chu_da_xem": "thông số chụp TR và TE"}, {"a.png": ["1234567"]})
    assert ma == 0 and so["ct.png"]["chu_da_xem"] == "thông số chụp TR và TE"


@pytest.mark.parametrize("chu", [None, {}])
def test_khong_quet_duoc_thi_noi_ro(kho, chu):
    dash, x = kho
    ma, noi, _so = _them(dash, x, chu)
    assert ma == 0 and "chưa quét được chữ 1" in noi


def test_lenh_quet_chu(kho):
    dash, x = kho
    _them(dash, x, {"a.png": []})
    ra = []
    assert K.quet_chu(dash, [], lay=lambda ds: None, noi=ra.append) == 2 and "KHÔNG ĐO ĐƯỢC" in ra[-1]
    assert K.quet_chu(dash, [], lay=lambda ds: {}, noi=ra.append) == 2 and "ct.png" in ra[-1]
    assert K.quet_chu(dash, [], lay=lambda ds: {"ct.png": ["12/03/2019"]}, noi=ra.append) == 1
    assert K.quet_chu(dash, [], lay=lambda ds: {"ct.png": ["A"]}, noi=ra.append) == 0


def test_may_khong_co_vision_thi_tra_none(monkeypatch):
    monkeypatch.setattr(K.sys, "platform", "linux")
    assert K.lay_chu([Path("a.jpg")]) is None


def test_quet_ca_bon_o_phong_to():
    chu = re.sub(r"//.*", "", (REPO / "tools" / "doc_chu_anh.swift").read_text(encoding="utf-8"))
    assert "cropping(to:" in chu and "phong(o)" in chu and chu.count("- rw") == 2 and chu.count("- rh") == 2
