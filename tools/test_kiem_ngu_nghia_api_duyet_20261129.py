# -*- coding: utf-8 -*-
"""Lời duyệt của bác sĩ cho bước ④-quinquies (29/11/2026). OFFLINE, không gọi API thật, không ghi sổ thật.

Bối cảnh: từ 22/11/2026 chính sách để `tu_chay.ngu_nghia_xuat_goi` = false («gọi Claude API khi tôi duyệt») nhưng chỉ
`api_khi_can.py` có `--duyet` (PR #492) ⇒ bước xuất gói không chạy được kể cả khi bác sĩ đã duyệt trong chat (đo 29/11 trên
4 dashboard tiêu hoá: «Tổng: không chạy (chính sách tắt)»).

Chốt: (1) chính sách false + không lời duyệt ⇒ không gọi, có gợi ý --duyet; (2) chính sách false + lời duyệt ⇒ chạy và GHI
NGUYÊN VĂN lời duyệt vào sổ (khoá riêng, không đụng `luot`); (3) chính sách vắng/hỏng ⇒ TẮT HẲN kể cả có lời duyệt;
(4) lời duyệt rỗng ⇒ từ chối, kể cả chính sách true; (5) chính sách true không cần lời duyệt và không ghi sổ duyệt;
(6) chạy khô không ghi sổ; (7) CLI --duyet chỉ đi cùng --dashboard.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent


def _nap(ten, tep):
    sp = importlib.util.spec_from_file_location(ten, _TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


A = _nap("_kndy_api", "kiem_ngu_nghia_api.py")
H = _nap("_kndy_helper", "test_kiem_ngu_nghia_api_xuat_goi_20261120.py")   # dùng lại cầu nối/DATA giả, không gọi mạng
K = _nap("_kndy_akc", "api_khi_can.py")
LOI = "Chạy kiểm API"


def _cs(tmp_path, gia_tri):
    cs = tmp_path / "cs.json"
    if gia_tri is None:
        cs.unlink(missing_ok=True)
    elif isinstance(gia_tri, str):
        cs.write_text(gia_tri, encoding="utf-8")
    else:
        cs.write_text(json.dumps({"tu_chay": {"ngu_nghia_xuat_goi": gia_tri}}), encoding="utf-8")
    return cs


def _chay(tmp_path, gia_tri_cs, duyet, goi_api=True):
    dash = tmp_path / "WebDashboard_X.html"
    dash.write_text("<html></html>", encoding="utf-8")
    so = tmp_path / "so.json"
    so.write_text(json.dumps({"lan_xet_cuoi": "2026-11-29T08:00:00", "luot": [{"luc": "x", "viec": {}}]}),
                  encoding="utf-8")
    cn = H._cau_noi(H.ON)
    ma = A.chay_buoc_xuat(dash, online=True, goi_api=goi_api, tep_cs=_cs(tmp_path, gia_tri_cs), duyet=duyet,
                          tep_so=so, akc=K, cau_noi=cn, bv=H.BV, tep_dem=tmp_path / "dem.json",
                          tep_tt=tmp_path / "tt.json", tep_dem_bv=tmp_path / "dem_bv.json", kqtc=H._kqtc(), bvk=H.B)
    return ma, cn, json.loads(so.read_text(encoding="utf-8"))


def test_chinh_sach_false_khong_loi_duyet_thi_khong_goi_va_goi_y_duyet(tmp_path, capsys):
    ma, cn, so = _chay(tmp_path, False, None)
    out = capsys.readouterr().out
    assert ma == 2 and cn._goi == [] and "TẮT" in out and "--duyet" in out
    assert "duyet_xuat_goi" not in so


def test_chinh_sach_false_co_loi_duyet_thi_chay_va_ghi_nguyen_van(tmp_path, capsys):
    ma, cn, so = _chay(tmp_path, False, f"  {LOI} ")
    out = capsys.readouterr().out
    assert cn._goi, "có lời duyệt mà không gọi API"
    assert ma in (0, 1) and "Tổng:" in out and f"«{LOI}»" in out
    ghi = so["duyet_xuat_goi"]
    assert len(ghi) == 1 and ghi[0]["loi"] == LOI and ghi[0]["dashboard"] == "WebDashboard_X.html"
    assert ghi[0]["viec"] == "ngu_nghia_xuat_goi" and ghi[0]["ma"] == ma
    assert so["luot"] == [{"luc": "x", "viec": {}}], "không được đụng `luot` mà hòm việc đọc"


def test_chinh_sach_vang_hong_thi_tat_han_ke_ca_co_loi_duyet(tmp_path, capsys):
    for gia_tri in (None, "{hỏng", '{"tu_chay": {"ngu_nghia_xuat_goi": "false"}}'):
        ma, cn, so = _chay(tmp_path, gia_tri, LOI)
        assert ma == 2 and cn._goi == [] and "vắng/hỏng" in capsys.readouterr().out
        assert "duyet_xuat_goi" not in so


def test_loi_duyet_rong_bi_tu_choi_ke_ca_chinh_sach_true(tmp_path, capsys):
    for gia_tri in (False, True):
        for duyet in ("", "  ", "x"):
            ma, cn, so = _chay(tmp_path, gia_tri, duyet)
            assert ma == 2 and cn._goi == [] and "rỗng" in capsys.readouterr().out
            assert "duyet_xuat_goi" not in so


def test_chinh_sach_true_khong_can_loi_duyet_va_khong_ghi_so_duyet(tmp_path, capsys):
    ma, cn, so = _chay(tmp_path, True, None)
    assert cn._goi and ma in (0, 1) and "duyet_xuat_goi" not in so
    capsys.readouterr()


def test_chay_kho_co_loi_duyet_khong_goi_khong_ghi_so(tmp_path, capsys):
    ma, cn, so = _chay(tmp_path, False, LOI, goi_api=False)
    assert cn._goi == [] and "duyet_xuat_goi" not in so
    capsys.readouterr()


def test_cli_duyet_chi_di_cung_dashboard(capsys):
    assert A.main(["--duyet", LOI]) == 2
    assert "--dashboard" in capsys.readouterr().out
