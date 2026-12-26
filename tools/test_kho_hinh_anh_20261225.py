# -*- coding: utf-8 -*-
"""Cửa vào kho hình ảnh của chứng cứ (`tools/kho_hinh_anh.py`, 25/12/2026, BH210): thiếu một điều kiện là ảnh không vào kho. Ngoại tuyến, không PII."""
from __future__ import annotations

import importlib.util
import json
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


K = _nap("_t_kha", REPO / "tools" / "kho_hinh_anh.py")


def png(w=1200, h=800, them=b""):
    return b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + struct.pack(">II", w, h) + b"\x08\x02" + them


def jpg(w=1200, h=800):
    return b"\xff\xd8\xff\xe0" + struct.pack(">H", 6) + b"JFIF" + b"\xff\xc2" + struct.pack(">HBHH", 17, 8, h, w) + b"\0" * 12


@pytest.fixture()
def kho(tmp_path):
    (tmp_path / "goc").mkdir()
    (tmp_path / "goc" / "a.png").write_bytes(png())
    dash = tmp_path / "dash"
    dash.mkdir()
    x = {**K.MAU, "tep": str(tmp_path / "goc" / "a.png"), "ten": "ct-phoi.png", "pmid": "1"}
    return dash, x


def _them(dash, lo, ghi=True, tt=None):
    ra = []
    return K.them(dash, lo, ghi, tra=lambda ds: {d: (tt or "ok") for d in ds}, noi=ra.append, lay=lambda ds: {p.name: [] for p in ds}), "\n".join(ra)


def test_doc_co_anh():
    assert K.co_anh(png(700, 300)) == (700, 300) and K.co_anh(jpg(1500, 900)) == (1500, 900)
    assert K.co_anh(b"GIF89a") is None and K.co_anh(b"\xff\xd8\x00") is None and K.co_anh(b"") is None


def test_du_dieu_kien_thi_vao_kho_va_chay_kho_khong_ghi(kho):
    dash, x = kho
    assert _them(dash, [x], ghi=False)[0] == 0 and not list(dash.iterdir())
    assert _them(dash, [x])[0] == 0
    h = json.loads((dash / K.TEN_SO).read_text(encoding="utf-8"))["anh"]["ct-phoi.png"]
    assert (dash / K.THU_MUC / "ct-phoi.png").read_bytes() == png()
    assert h["w"] == 1200 and h["rut_bai"] == "ok" and h["xem"]["ket_luan"] == "dung" and h["chu_thich_goc"]


@pytest.mark.parametrize("doi, dau", [
    ({"giay_phep": "Elsevier"}, "không cho dùng lại"), ({"pmid": "", "doi": "", "pmcid": ""}, "định danh"), ({"chu_thich_goc": " "}, "chú thích gốc"),
    ({"xem": {"ai": "máy", "ngay": "2026-12-25", "ket_luan": "chua-chac"}}, "mở xem"), ({"xem": {"ngay": "2026-12-25", "ket_luan": "dung"}}, "mở xem"),
    ({"ten": "../a.png"}, "tên tệp"), ({"ten": "phổi.png"}, "tên tệp"), ({"tep": "/khong/co.png"}, "không đọc được")])
def test_thieu_mot_dieu_la_bi_tu_choi(kho, doi, dau):
    dash, x = kho
    ma, chu = _them(dash, [{**x, **doi}])
    assert ma == 1 and dau in chu and not (dash / K.TEN_SO).exists()


def test_anh_nho_bai_rut_bi_tu_choi_va_khong_tin_loi_khai(kho, tmp_path):
    dash, x = kho
    (tmp_path / "goc" / "nho.png").write_bytes(png(500, 400))
    assert "dưới 600" in _them(dash, [{**x, "tep": str(tmp_path / "goc" / "nho.png")}])[1]
    for tt in ("retracted", "expression_of_concern"):
        ma, chu = _them(dash, [{**x, "rut_bai": "ok"}], tt=tt)
        assert ma == 1 and "bị rút" in chu and not (dash / K.TEN_SO).exists()
    ra = []
    assert K.them(dash, [{**x, "rut_bai": "ok"}], True, tra=lambda ds: {}, noi=ra.append) == 0
    assert K.doc_so(dash)["ct-phoi.png"]["rut_bai"] == "chua_kiem" and "chưa kiểm được rút bài 1" in ra[-1]


def test_khong_de_anh_khac_len_cung_ten(kho, tmp_path):
    dash, x = kho
    _them(dash, [x])
    (tmp_path / "goc" / "b.png").write_bytes(png(them=b"khac"))
    y = {**x, "tep": str(tmp_path / "goc" / "b.png")}
    assert _them(dash, [y])[0] == 1 and (dash / K.THU_MUC / "ct-phoi.png").read_bytes() == png()
    assert _them(dash, [{**y, "thay": True}])[0] == 0 and (dash / K.THU_MUC / "ct-phoi.png").read_bytes() != png()


def test_so_hong_khong_bi_ghi_de(kho):
    dash, x = kho
    (dash / K.TEN_SO).write_text("{hỏng", encoding="utf-8")
    assert _them(dash, [x])[0] == 2 and (dash / K.TEN_SO).read_text(encoding="utf-8") == "{hỏng"


def test_kiem_kho(kho):
    dash, x = kho
    assert K.kiem(dash, noi=lambda *_: None) == 2
    _them(dash, [x])
    (dash / "WebDashboard_A_20261225.html").write_text("images:[{file:'ct-phoi.png'}]", encoding="utf-8")
    ra = []
    assert K.kiem(dash, noi=ra.append) == 0 and "đang dùng 1" in ra[-1]
    (dash / "WebDashboard_B_20261225.html").write_text('"images":[{"file": "vang.jpg"}]', encoding="utf-8")
    ra = []
    assert K.kiem(dash, noi=ra.append) == 1 and any("vang.jpg" in d for d in ra)
    (dash / "WebDashboard_B_20261225.html").unlink()
    la, ra = dash / K.THU_MUC / "la.png", []
    la.write_bytes(b"x")
    assert K.kiem(dash, noi=ra.append) == 1 and any("tệp không hồ sơ: 1" in d for d in ra)
    la.unlink()
    goc, ra = (dash / K.THU_MUC / "ct-phoi.png").read_bytes(), []
    (dash / K.THU_MUC / "ct-phoi.png").unlink()
    assert K.kiem(dash, noi=ra.append) == 1 and any("mất tệp: 1" in d for d in ra)
    (dash / K.THU_MUC / "ct-phoi.png").write_bytes(goc)
    assert K.kiem(dash, noi=lambda *_: None) == 0
    (dash / K.THU_MUC / "ct-phoi.png").write_bytes(b"x")
    assert K.kiem(dash, noi=lambda *_: None) == 1


def test_kiem_khong_dem_ten_mau_trong_chu_giai_khuon(kho):
    """Mọi bảng mang theo dòng chú giải của khuôn; tên mẫu «ten-tep.jpg» ở đó không phải ảnh bị mất, còn ảnh thật thiếu thì vẫn báo."""
    dash = kho[0] if isinstance(kho, tuple) else kho
    chu = "     images?:[{file:'ten-tep.jpg', kind:'CT ngực'}],\n"
    (dash / K.THU_MUC).mkdir(exist_ok=True)
    bang = dash / "WebDashboard_C_20261225.html"
    bang.write_text(chu + "const DATA = {items:[]}", encoding="utf-8")
    noi = []
    assert K.kiem(dash, noi.append) == 0, noi
    bang.write_text(chu + "images:[{file:'mat-that.jpg'}]", encoding="utf-8")
    noi = []
    assert K.kiem(dash, noi.append) == 1 and "mat-that.jpg" in "".join(noi) and "ten-tep" not in "".join(noi)


def test_giay_phep_trung_voi_cong():
    v = _nap("_t_vd_kho", REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py")
    assert {g.lower() for g in K.GIAY_PHEP} == v.GIAY_PHEP_ANH and K.CANH_TOI_THIEU == v.CANH_ANH_TOI_THIEU
