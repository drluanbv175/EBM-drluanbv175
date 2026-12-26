#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt cảm biến worktree tạm KHÔNG báo đỏ giả (29/11/2026).

Lỗi thật đo 29/11/2026: hòm việc ghi 🛎 «36 worktree tạm có thể gỡ … vượt ngưỡng 40», trong khi lượt quét đầy đủ cùng ngày
chỉ thấy 6 worktree SẠCH (0,22 GB) — 30 cái còn việc dở của phiên khác. Ngưỡng 3 GB lại so với TỔNG dung lượng (gồm bản sao
lưu, thư mục thường, việc dở — những thứ lệnh đề xuất không bao giờ gỡ) nên chạy lệnh xong dòng 🛎 vẫn còn mãi.
Mỗi test kiểm HÀNH VI trên mã sống, ngoại tuyến. Dấu ★ = chốt chống báo đỏ giả / báo xanh giả."""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import shutil
import subprocess
import time
from pathlib import Path

import pytest

_GB = 1 << 30


def _nap():
    sp = importlib.util.spec_from_file_location("_dwt_trung_thuc", Path(__file__).resolve().parent / "don_worktree_tam.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


dwt = _nap()


def _goc(tmp: Path, so_git: int, so_sao_luu: int = 0, so_thuong: int = 0) -> Path:
    g = tmp / "wt"
    g.mkdir()
    for i in range(so_git):
        d = g / f"w{i:03}"
        d.mkdir()
        (d / ".git").write_text("gitdir: /noi/khac", encoding="utf-8")
    for i in range(so_sao_luu):
        (g / f"_saoluu_{i:03}").mkdir()
    for i in range(so_thuong):
        (g / f"thuong{i:03}").mkdir()
    return g


def _so_do(tmp: Path, **kv) -> Path:
    d = {"do_luc": dt.datetime.now().isoformat(timespec="seconds"), "tong": 0, "byte_tong": 0, "byte_sach": 0}
    d.update(kv)
    p = tmp / "so-do.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    return p


def test_ca_that_29_11_tong_vuot_nguong_nhung_it_cai_sach_la_thong_tin_khong_phai_viec(tmp_path):
    """★ Ca thật 29/11: 36 worktree git, ảnh chụp 6 sạch 0,22 GB / tổng 3,29 GB ⇒ KHÔNG 🛎; một dòng ⓘ nói số thật."""
    g = _goc(tmp_path, 36, so_sao_luu=41, so_thuong=52)
    sd = _so_do(tmp_path, tong=129, so_sach=6, so_ung_vien=36, so_ban=30,
                byte_tong=int(3.29 * _GB), byte_sach=int(0.22 * _GB))
    tt: list[str] = []
    viec, chet = dwt.giac_quan(g, tep_so_do=sd, thong_tin=tt)
    assert viec == [] and chet == []
    assert len(tt) == 1
    dong = tt[0]
    assert "3.3 GB" in dong and "chỉ 6 worktree sạch" in dong and "0.22 GB" in dong
    assert "30 worktree còn việc dở" in dong and "máy không gỡ" in dong
    assert "có thể gỡ" not in dong


def test_khong_truyen_thong_tin_van_chay_nhu_cu(tmp_path):
    """Người gọi cũ (không truyền `thong_tin`) không vỡ và không nhận việc giả."""
    g = _goc(tmp_path, 36)
    sd = _so_do(tmp_path, tong=36, so_sach=6, so_ung_vien=36, so_ban=30, byte_tong=int(3.29 * _GB),
                byte_sach=int(0.22 * _GB))
    assert dwt.giac_quan(g, tep_so_do=sd) == ([], [])


def test_so_sach_vuot_nguong_thi_bao_viec_may_va_ghi_dung_ly_do(tmp_path):
    """★ Phần gỡ được vượt ngưỡng SỐ ⇒ 🛎; lý do chỉ ghi ngưỡng số, không ghi GB."""
    n = dwt.NGUONG_SO
    g = _goc(tmp_path, n + 5)
    sd = _so_do(tmp_path, tong=n + 5, so_sach=n, so_ung_vien=n + 5, so_ban=5, byte_tong=int(1 * _GB),
                byte_sach=int(0.5 * _GB))
    viec, _ = dwt.giac_quan(g, tep_so_do=sd)
    assert len(viec) == 1
    uu, ai, dong, lenh = viec[0]
    assert uu == 2 and ai == "🛎" and "don_worktree_tam.py" in lenh
    assert f"{n} worktree tạm gỡ được" in dong and f"vượt ngưỡng {n} worktree" in dong
    assert "GB gỡ được" not in dong


def test_dung_luong_sach_vuot_nguong_thi_ly_do_la_gb_khong_phai_so(tmp_path):
    """★ Lỗi thật: dòng in «vượt ngưỡng 40» khi lý do thật là dung lượng. Nay ghi đúng ngưỡng đã vượt."""
    g = _goc(tmp_path, 10)
    sd = _so_do(tmp_path, tong=10, so_sach=4, so_ung_vien=10, so_ban=6, byte_tong=int(5 * _GB),
                byte_sach=int(dwt.NGUONG_GB * _GB) + 1)
    viec, _ = dwt.giac_quan(g, tep_so_do=sd)
    assert len(viec) == 1 and viec[0][1] == "🛎"
    assert f"vượt ngưỡng {dwt.NGUONG_GB:.1f} GB gỡ được" in viec[0][2]
    assert f"ngưỡng {dwt.NGUONG_SO} worktree" not in viec[0][2]


def test_worktree_tao_sau_luot_quet_tinh_la_co_the_go(tmp_path):
    """★ Ảnh chụp cũ không được che worktree mới: cái tạo SAU lượt quét chưa phân loại ⇒ tính là gỡ được (cận trên)."""
    n = dwt.NGUONG_SO
    g = _goc(tmp_path, n + 10)
    sd = _so_do(tmp_path, tong=10, so_sach=0, so_ung_vien=10, so_ban=10, byte_tong=int(1 * _GB), byte_sach=0)
    viec, _ = dwt.giac_quan(g, tep_so_do=sd)
    assert len(viec) == 1 and viec[0][1] == "🛎"
    assert f"{n} tạo sau lượt quét" in viec[0][2]


def test_da_go_bot_sau_luot_quet_khong_dem_cai_da_mat(tmp_path):
    """Ảnh chụp nói 50 sạch nhưng giờ chỉ còn 5 worktree ⇒ số gỡ được ≤ 5, không báo."""
    g = _goc(tmp_path, 5)
    sd = _so_do(tmp_path, tong=60, so_sach=50, so_ung_vien=60, so_ban=10, byte_tong=int(1 * _GB), byte_sach=0)
    assert dwt.giac_quan(g, tep_so_do=sd) == ([], [])


def test_tong_vuot_nguong_gap_ma_khong_go_duoc_la_viec_bac_si(tmp_path):
    """★ Tổng ≥ ngưỡng GẤP nhưng máy không gỡ được gì ⇒ 👤 ưu tiên 1 (bác sĩ quyết phần giữ lại), không im lặng, không 🛎."""
    g = _goc(tmp_path, 5)
    sd = _so_do(tmp_path, tong=50, so_sach=0, so_ung_vien=5, so_ban=5,
                byte_tong=int(dwt.NGUONG_GB_GAP * _GB) + 1, byte_sach=0)
    tt: list[str] = []
    viec, _ = dwt.giac_quan(g, tep_so_do=sd, thong_tin=tt)
    assert len(viec) == 1 and tt == []
    uu, ai, dong, _lenh, khai = viec[0]
    assert uu == 1 and ai == "👤" and "bác sĩ quyết" in dong and "GB" in dong and khai == {"tham_quyen": ["TQ-15"]}


def test_anh_chup_kieu_cu_thieu_so_ung_vien_dung_can_tren(tmp_path):
    """Ảnh chụp kiểu cũ (không có `so_ung_vien`) ⇒ không suy được cái nào mới ⇒ cận trên = số worktree git hiện có."""
    n = dwt.NGUONG_SO
    g = _goc(tmp_path, n)
    sd = _so_do(tmp_path, tong=n, so_sach=1, byte_tong=int(0.5 * _GB), byte_sach=0)
    viec, _ = dwt.giac_quan(g, tep_so_do=sd)
    assert len(viec) == 1 and "CHƯA phân loại" in viec[0][2]
    g2 = tmp_path / "b"
    g2.mkdir()
    g3 = _goc(g2, 3)
    sd3 = _so_do(g2, tong=3, so_sach=1, byte_tong=int(dwt.NGUONG_GB * _GB) + 1, byte_sach=0)
    tt: list[str] = []
    assert dwt.giac_quan(g3, tep_so_do=sd3, thong_tin=tt) == ([], [])
    assert len(tt) == 1 and "chưa phân loại phần gỡ được" in tt[0]


def test_sau_khi_go_tru_dung_so_va_byte():
    kq = {"tong": 10, "sach": ["a", "b"], "ban": ["c"], "chua_do": [], "byte_tong": 1000, "byte_sach": 300,
          "byte_sach_theo_ten": {"a": 100, "b": 200}}
    moi = dwt.sau_khi_go(kq, ["a"])
    assert moi["sach"] == ["b"] and moi["byte_sach"] == 200 and moi["byte_tong"] == 900 and moi["tong"] == 9
    assert kq["sach"] == ["a", "b"]          # không sửa kết quả gốc


@pytest.mark.skipif(shutil.which("git") is None, reason="máy không có git")
def test_ap_dung_ghi_lai_anh_chup_sau_khi_go(tmp_path, monkeypatch):
    """★ Trước đây ảnh chụp ghi TRƯỚC khi gỡ ⇒ sau `--ap-dung` cảm biến vẫn đếm cái đã gỡ. Nay ghi lại sau khi gỡ."""
    repo = tmp_path / "repo"
    repo.mkdir()

    def g(*a, cwd=repo):
        subprocess.run(["git", *a], cwd=str(cwd), check=True, capture_output=True)
    g("init", "-q", "-b", "main")
    g("config", "user.email", "k@t.vn")
    g("config", "user.name", "kiem")
    (repo / "a.txt").write_text("1", encoding="utf-8")
    g("add", "-A")
    g("commit", "-qm", "đầu")
    goc = tmp_path / "wt"
    goc.mkdir()
    g("worktree", "add", "-q", "-b", "sach", str(goc / "sach"))
    g("worktree", "add", "-q", "-b", "ban", str(goc / "ban"))
    (goc / "ban" / "moi.txt").write_text("chưa commit", encoding="utf-8")
    so_do = tmp_path / "state" / "so-do.json"
    monkeypatch.setattr(dwt, "SO_DO", so_do)
    monkeypatch.setattr(dwt, "_bay_gio", lambda: time.time() + 48 * 3600)  # 03/12: worktree vừa tạo được giữ 24 giờ
    assert dwt.main(["--goc", str(goc), "--ap-dung"]) == 0
    assert not (goc / "sach").exists()
    d = json.loads(so_do.read_text(encoding="utf-8"))
    assert d["so_sach"] == 0 and d["byte_sach"] == 0 and d["so_ung_vien"] == 1 and d["so_ban"] == 1


def test_bang_tu_de_xuat_noi_dong_thong_tin_vao_THONG_TIN():
    """Dòng ⓘ phải tới bảng: chốt DÒNG THI HÀNH trong `giac_quan_worktree_tich_tu`, không khớp bình luận."""
    nguon = (Path(__file__).resolve().parent / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    cay = ast.parse(nguon)
    ham = next(n for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and n.name == "giac_quan_worktree_tich_tu")
    goi = [ast.unparse(n) for n in ast.walk(ham) if isinstance(n, ast.Call)]
    assert any(c.startswith("dwt.giac_quan(") and "thong_tin=thong_tin" in c for c in goi)
    assert "_THONG_TIN.extend(thong_tin)" in goi
