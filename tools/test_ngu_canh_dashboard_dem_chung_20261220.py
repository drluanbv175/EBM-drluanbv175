"""Chốt hồi quy: ngữ cảnh dashboard tính MỘT lần/tiến trình, dùng chung giữa các bản mô-đun (20/12/2026, YC-21).

Đo 20/12 (sau khi vá kho toàn văn): đường găng của `tu_de_xuat_viec.py` là hai giác quan — tóm tắt Word (~58 s) và gắn tag
EndNote (~65 s) — cùng gọi `tom_tat_chung_cu_word.ngu_canh_dashboard()` trên HAI bản mô-đun nạp riêng, tính lại trọn ~590
dashboard song song; mỗi dashboard lại nạp lại bộ đọc DATA (`kiem_cheo_ngu_nghia._nap_extract_data`, 587 lần/lượt). Bản vá: bộ
đệm treo ở `sys.modules` (mọi bản mô-đun dùng chung, khoá giữ trong lúc tính) + nạp bộ đọc DATA một lần. Đo trên dữ liệu thật:
kết quả TRÙNG TỪNG BYTE bản cũ (4 006 khoá); lần gọi thứ hai 21 s → 0,1 s.
"""
from __future__ import annotations

import importlib.util
import os
import sys
import threading
import time
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
_TEN_DEM = "_ebm_dem_ngu_canh_dashboard"


@pytest.fixture(autouse=True)
def _don_dem():
    sys.modules.pop(_TEN_DEM, None)
    yield
    sys.modules.pop(_TEN_DEM, None)


def _nap(rel: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / rel)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def _dung(tmp_path, monkeypatch, ten: str, dem: dict, cho: float = 0.0):
    """Một bản mô-đun tom_tat_chung_cu_word trỏ vào kho dashboard tạm, `ngu_canh` giả đếm số lần tính."""
    m = _nap("tools/tom_tat_chung_cu_word.py", ten)
    dash = tmp_path / "EBM-Dashboards"
    monkeypatch.setattr(m, "goc_du_lieu", lambda _ten: dash)

    def ngu_canh(files, doc_data):
        dem["n"] += 1
        time.sleep(cho)
        return {"pmid:1": {"pmid": "1", "ngu_canh": [{"so_tep": len(files), "co": [f.stat().st_size for f in files]}]}}

    gia = {"tt": types.SimpleNamespace(ngu_canh=ngu_canh), "nec": types.SimpleNamespace(_nap_doc_data=lambda: None)}
    monkeypatch.setattr(m, "mod", lambda k: gia[k])
    return m, dash


def _tao_dash(dash: Path, *ten_noi_dung):
    dash.mkdir(exist_ok=True)
    for ten, nd in ten_noi_dung:
        (dash / ten).write_text(nd, encoding="utf-8")


def test_hai_ban_mo_dun_dung_chung_mot_lan_tinh(tmp_path, monkeypatch):
    dem = {"n": 0}
    m1, dash = _dung(tmp_path, monkeypatch, "_ttw_dc_1", dem)
    m2, _ = _dung(tmp_path, monkeypatch, "_ttw_dc_2", dem)
    _tao_dash(dash, ("WebDashboard_A_20261201.html", "a"), ("WebDashboard_B_20261201.html", "bb"))
    assert m1.ngu_canh_dashboard() == m2.ngu_canh_dashboard()
    assert dem["n"] == 1


def test_dashboard_doi_thi_tinh_lai(tmp_path, monkeypatch):
    dem = {"n": 0}
    m, dash = _dung(tmp_path, monkeypatch, "_ttw_dc_3", dem)
    _tao_dash(dash, ("WebDashboard_A_20261201.html", "a"))
    assert m.ngu_canh_dashboard()["pmid:1"]["ngu_canh"][0]["co"] == [1]
    q = dash / "WebDashboard_A_20261201.html"
    q.write_text("abc", encoding="utf-8")
    st = os.stat(q)
    os.utime(q, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))
    assert m.ngu_canh_dashboard()["pmid:1"]["ngu_canh"][0]["co"] == [3]
    _tao_dash(dash, ("WebDashboard_C_20261201.html", "c"))
    assert m.ngu_canh_dashboard()["pmid:1"]["ngu_canh"][0]["so_tep"] == 2
    assert dem["n"] == 3


def test_moi_ben_nhan_ban_sao_rieng(tmp_path, monkeypatch):
    dem = {"n": 0}
    m, dash = _dung(tmp_path, monkeypatch, "_ttw_dc_4", dem)
    _tao_dash(dash, ("WebDashboard_A_20261201.html", "a"))
    a = m.ngu_canh_dashboard()
    a["pmid:1"]["ngu_canh"].clear()
    a["la"] = {}
    b = m.ngu_canh_dashboard()
    assert "la" not in b and b["pmid:1"]["ngu_canh"]
    assert dem["n"] == 1


def test_goi_dong_thoi_ben_sau_doi_khong_tinh_lai(tmp_path, monkeypatch):
    dem = {"n": 0}
    m1, dash = _dung(tmp_path, monkeypatch, "_ttw_dc_5", dem, cho=0.3)
    m2, _ = _dung(tmp_path, monkeypatch, "_ttw_dc_6", dem, cho=0.3)
    _tao_dash(dash, ("WebDashboard_A_20261201.html", "a"))
    kq = []
    luong = [threading.Thread(target=lambda m=m: kq.append(m.ngu_canh_dashboard())) for m in (m1, m2)]
    for t in luong:
        t.start()
    for t in luong:
        t.join()
    assert len(kq) == 2 and kq[0] == kq[1] and dem["n"] == 1


def test_khong_co_dashboard_tra_rong(tmp_path, monkeypatch):
    dem = {"n": 0}
    m, dash = _dung(tmp_path, monkeypatch, "_ttw_dc_7", dem)
    dash.mkdir()
    assert m.ngu_canh_dashboard() == {} and dem["n"] == 0


def test_bo_doc_data_nap_mot_lan(tmp_path, monkeypatch):
    kc = _nap("tools/kiem_cheo_ngu_nghia.py", "_kcnn_dc_1")
    dem = {"n": 0}

    def nap_that():
        dem["n"] += 1
        return lambda vb: {"do_dai": len(vb)}

    monkeypatch.setattr(kc, "_nap_extract_data_mot_lan", nap_that)
    for i in range(3):
        q = tmp_path / f"WebDashboard_{i}.html"
        q.write_text("x" * (i + 1), encoding="utf-8")
        assert kc.doc_data(q) == {"do_dai": i + 1}
    assert dem["n"] == 1
