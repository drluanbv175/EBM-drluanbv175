"""Biên nhận toàn văn không báo 🔴 «phải loại» cho TLTK được giữ hợp lệ — 29/11/2026.

Ca thật đo 29/11/2026 trên đề tài C1a: biên nhận đo lại cho 7 TLTK «không lấy được toàn văn», cả 7 được giữ hợp lệ theo
lời bác sĩ 18/11 (trạng thái DAT_CO_GIU, G10-AUTO-12 PASS), mà `nap_endnote_de_tai.py --ghi-bien-nhan-toan-van` vẫn in
«🔴 Có TLTK không lấy được toàn văn ⇒ loại» — báo đỏ giả, trái với lệnh `loai-bo` của repo y khoa (bỏ qua bài được giữ).
Test khoá:
  • đếm theo đúng tập `duoc_giu` của bộ chốt y khoa: «giu» ⇒ 🟢 không loại; «cho_kiem» ⇒ 🟡 chưa đạt, chưa loại; giữ
    «vo_hieu»/«khong_dat»/không có quyền giữ ⇒ 🔴 phải loại;
  • kết quả đánh giá thiếu danh sách từng TLTK ⇒ giữ cách báo cũ (mọi bài «không lấy được» là phải loại — fail-closed);
  • tập `duoc_giu` của `toan_van_trich_dan.danh_gia` (mã sống) đúng là {«giu», «cho_kiem»} — lệch thì đỏ.
Ngoại tuyến: mô-đun y khoa giả, EndNote giả.
"""
from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _nap(rel: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, ROOT / rel)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


T = _nap("tools/nap_endnote_de_tai.py", "_nap_endnote_de_tai_giu_test")
S = "NC-GIU"


def _tltk(so: int, ket_luan: str, giu):
    return {"so": so, "ket_luan": ket_luan, "giu": giu}


def test_dem_theo_tap_duoc_giu():
    kq = {"dem": {"khong_lay_duoc": 6}, "tltk": [
        _tltk(1, "co", None),
        _tltk(2, "khong_lay_duoc", "giu"),
        _tltk(3, "khong_lay_duoc", "giu"),
        _tltk(4, "khong_lay_duoc", "cho_kiem"),
        _tltk(5, "khong_lay_duoc", "vo_hieu"),     # bài giữ đã bị rút ⇒ quyền giữ mất hiệu lực ⇒ phải loại
        _tltk(6, "khong_lay_duoc", "khong_dat"),   # không đạt ba tiêu chí ⇒ phải loại
        _tltk(7, "khong_lay_duoc", None),          # không có quyền giữ ⇒ phải loại
        _tltk(8, "chua_thu_het", "giu"),           # không thuộc nhóm «không lấy được» ⇒ không đếm ở đây
    ]}
    assert T.dem_phai_loai(kq) == (3, 2, 1)


def test_thieu_danh_sach_tung_tltk_thi_fail_closed():
    assert T.dem_phai_loai({"dem": {"khong_lay_duoc": 4}}) == (4, 0, 0)
    assert T.dem_phai_loai({"dem": {"khong_lay_duoc": 2}, "tltk": None}) == (2, 0, 0)
    assert T.dem_phai_loai({}) == (0, 0, 0)


def _chay(tmp_path: Path, monkeypatch, capsys, kq: dict) -> str:
    d = tmp_path / "exports" / S
    d.mkdir(parents=True)
    tvt = SimpleNamespace(ghi_bien_nhan=lambda out, s, bn: Path(out) / f"TOAN_VAN_TLTK_{s}.json",
                          danh_gia=lambda out, s: kq)
    monkeypatch.setattr(T, "nap_tvt", lambda _t: tvt)
    monkeypatch.setattr(T, "bien_nhan_toan_van", lambda *a, **k: {"muc": [{}] * len(kq.get("tltk") or [])})
    T._chay_bien_nhan(S, d, endnote=object(), kho=None, bc={})
    return capsys.readouterr().out


def test_moi_bai_khong_lay_duoc_deu_giu_thi_khong_bao_do(tmp_path, monkeypatch, capsys):
    kq = {"trang_thai": "DAT_CO_GIU", "giu_tep": f"GIU_TRICH_DAN_CHUAN_{S}.json",
          "dem": {"co": 1, "khong_lay_duoc": 2},
          "tltk": [_tltk(1, "co", None), _tltk(2, "khong_lay_duoc", "giu"), _tltk(3, "khong_lay_duoc", "giu")]}
    ra = _chay(tmp_path, monkeypatch, capsys, kq)
    assert "🔴" not in ra and "loai-bo" not in ra
    assert "🟢 2 TLTK không lấy được toàn văn được GIỮ hợp lệ" in ra and f"GIU_TRICH_DAN_CHUAN_{S}.json" in ra


def test_bai_khong_duoc_giu_van_bao_do_dung_so(tmp_path, monkeypatch, capsys):
    kq = {"trang_thai": "VI_PHAM", "dem": {"khong_lay_duoc": 3},
          "tltk": [_tltk(1, "khong_lay_duoc", "giu"), _tltk(2, "khong_lay_duoc", None),
                   _tltk(3, "khong_lay_duoc", "cho_kiem")]}
    ra = _chay(tmp_path, monkeypatch, capsys, kq)
    assert "🔴 1 TLTK không lấy được toàn văn và không được giữ hợp lệ ⇒ loại" in ra
    assert f"loai-bo --study {S} --ap-dung" in ra
    assert "🟡 1 TLTK" in ra and "CHỜ kiểm lại rút bài" in ra
    assert "🟢 1 TLTK" in ra


def test_mo_dun_cu_khong_co_danh_sach_van_bao_do(tmp_path, monkeypatch, capsys):
    ra = _chay(tmp_path, monkeypatch, capsys, {"trang_thai": "GIA", "dem": {"khong_lay_duoc": 2}})
    assert "🔴 2 TLTK" in ra and "🟢" not in ra


MOD_THAT = ROOT / "medical-ebm-automation" / "tools" / "toan_van_trich_dan.py"


@pytest.mark.skipif(not MOD_THAT.is_file(), reason="cần repo y khoa có tools/toan_van_trich_dan.py (cây OneDrive)")
def test_tap_duoc_giu_khop_ma_song_cua_bo_chot_y_khoa():
    cay = ast.parse(MOD_THAT.read_text(encoding="utf-8"))
    ham = next(n for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and n.name == "danh_gia")
    gan = [n for n in ast.walk(ham) if isinstance(n, ast.Assign)
           and any(isinstance(t, ast.Name) and t.id == "duoc_giu" for t in n.targets)]
    assert len(gan) == 1, "danh_gia phải có đúng một phép gán duoc_giu"
    assert set(ast.literal_eval(gan[0].value)) == {"giu", "cho_kiem"}
