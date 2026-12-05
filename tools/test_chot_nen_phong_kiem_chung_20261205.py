#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy M5 (kiểm toán hệ nghiên cứu 05/12/2026): hook chốt hồi quy nền NHÂN TIỆN phóng tách rời
`medical-ebm-automation/tools/kiem_chung_he_thong.py lam-moi-nen` để lớp kiểm chứng hệ thống (R-01…R-28 của Research
Governor) không cũ âm thầm.

Lỗi gốc đo được: Governor 04/12 có 16/28 yêu cầu ⚪ «chưa kiểm» chỉ vì không ai chạy lại kiểm chứng sau khi tệp đổi;
chạy lại 05/12 thì 28/28 đạt. Kiểm HÀNH VI của bộ phóng: đúng lệnh, đúng Python (venv, có pytest), đúng thư mục/biến
môi trường, tách rời; không phóng chồng (khoá của lượt con, dấu phóng 30 phút); không bao giờ làm hỏng hook.
Offline — Popen bị thay, không chạy công cụ thật."""
from __future__ import annotations

import importlib.util as _ilu
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
_spec = _ilu.spec_from_file_location("chot_nen_m5", REPO / "tools" / "chot_hoi_quy_nen.py")
nen = _ilu.module_from_spec(_spec)
sys.modules["chot_nen_m5"] = nen
_spec.loader.exec_module(nen)


@pytest.fixture()
def moi_truong(tmp_path, monkeypatch):
    """Repo y khoa giả có công cụ hỗ trợ `lam-moi-nen`, venv giả, thư mục khoá tạm, Popen bị ghi lại."""
    y_khoa = tmp_path / "medical-ebm-automation"
    (y_khoa / "tools").mkdir(parents=True)
    cong_cu = y_khoa / "tools" / "kiem_chung_he_thong.py"
    cong_cu.write_text('LENH_LAM_MOI = "lam-moi-nen"\n', encoding="utf-8")
    py = tmp_path / "venv" / "python"
    py.parent.mkdir()
    py.write_text("", encoding="utf-8")
    khoa = tmp_path / "khoa"
    monkeypatch.setattr(nen, "TEP_KIEM_CHUNG_Y_KHOA", cong_cu)
    monkeypatch.setattr(nen, "THU_MUC_KHOA", khoa)
    monkeypatch.setattr(nen, "python_venv", lambda: py)
    da_phong: list = []
    monkeypatch.setattr(nen.subprocess, "Popen", lambda *a, **k: da_phong.append((a, k)))
    return {"y_khoa": y_khoa, "cong_cu": cong_cu, "py": py, "khoa": khoa, "da_phong": da_phong}


def _bay_gio():
    return datetime.now(timezone.utc)


def _cham(tep: Path, giay_truoc: float) -> None:
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text("x\n", encoding="utf-8")
    t = time.time() - giay_truoc
    os.utime(tep, (t, t))


# ---- phóng đúng ----------------------------------------------------------------------------------------------------
def test_phong_dung_lenh_dung_python_dung_thu_muc_va_bien(moi_truong, monkeypatch):
    # Biến có sẵn trong môi trường hook trỏ chỗ khác (vd phiên trên worktree) ⇒ bộ phóng phải GHI ĐÈ bằng REPO của hook.
    monkeypatch.setenv("EBM_WORKSPACE_ROOT", str(moi_truong["y_khoa"] / "sai-goc"))
    monkeypatch.setenv("EBM_KHOA_DIR", str(moi_truong["y_khoa"] / "sai-khoa"))
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "phong"
    assert len(moi_truong["da_phong"]) == 1
    (lenh,), kw = moi_truong["da_phong"][0]
    assert lenh == [str(moi_truong["py"]), str(moi_truong["cong_cu"]), "lam-moi-nen"]
    assert kw["cwd"] == str(moi_truong["y_khoa"])
    assert kw["env"]["EBM_WORKSPACE_ROOT"] == str(nen.REPO)
    assert kw["env"]["EBM_KHOA_DIR"] == str(moi_truong["khoa"])
    assert kw["env"]["PYTHONIOENCODING"] == "utf-8"
    assert kw["stdin"] is subprocess.DEVNULL and kw["stdout"] is subprocess.DEVNULL
    assert kw["stderr"] is subprocess.DEVNULL
    if os.name == "nt":
        assert kw["creationflags"]
    else:
        assert kw["start_new_session"] is True
    assert (moi_truong["khoa"] / nen.TEN_DAU_PHONG_KIEM_CHUNG).is_file()


def test_khong_dung_python_he_thong(moi_truong):
    """Python hệ thống thiếu pytest ⇒ mọi test «không đo được»; bộ phóng phải dùng venv, KHÔNG sys.executable."""
    nen.phong_kiem_chung_y_khoa(_bay_gio())
    (lenh,), _ = moi_truong["da_phong"][0]
    assert lenh[0] == str(moi_truong["py"]) and lenh[0] != sys.executable


# ---- không phóng ---------------------------------------------------------------------------------------------------
def test_vang_repo_y_khoa_khong_phong(moi_truong):
    moi_truong["cong_cu"].unlink()
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "khong_co_y_khoa"
    assert moi_truong["da_phong"] == []


def test_ban_y_khoa_chua_ho_tro_lenh_khong_phong(moi_truong):
    moi_truong["cong_cu"].write_text("# bản cũ, chưa có lệnh làm mới\n", encoding="utf-8")
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "chua_ho_tro"
    assert moi_truong["da_phong"] == []


def test_vang_venv_khong_phong(moi_truong, monkeypatch):
    monkeypatch.setattr(nen, "python_venv", lambda: None)
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "khong_co_venv"
    assert moi_truong["da_phong"] == []


def test_khoa_luot_con_con_han_khong_phong_chong(moi_truong):
    _cham(moi_truong["khoa"] / nen.TEN_KHOA_KIEM_CHUNG, 10 * 60)
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "dang_chay"
    assert moi_truong["da_phong"] == []


def test_khoa_mo_coi_qua_han_thi_van_phong(moi_truong):
    _cham(moi_truong["khoa"] / nen.TEN_KHOA_KIEM_CHUNG, (nen.KHOA_KIEM_CHUNG_HET_HAN_PHUT + 5) * 60)
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "phong"


def test_vua_phong_trong_30_phut_khong_phong_lai(moi_truong):
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "phong"
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "vua_phong"
    assert len(moi_truong["da_phong"]) == 1


def test_dau_phong_cu_hon_30_phut_thi_phong_lai(moi_truong):
    _cham(moi_truong["khoa"] / nen.TEN_DAU_PHONG_KIEM_CHUNG, (nen.NGHI_PHONG_KIEM_CHUNG_PHUT + 1) * 60)
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "phong"


def test_popen_loi_tra_loi_khong_nem(moi_truong, monkeypatch):
    def hong(*a, **k):
        raise OSError("không phóng được")
    monkeypatch.setattr(nen.subprocess, "Popen", hong)
    assert nen.phong_kiem_chung_y_khoa(_bay_gio()) == "loi"


# ---- nối vào hook ---------------------------------------------------------------------------------------------------
@pytest.fixture()
def hook(moi_truong, tmp_path, monkeypatch):
    """Chế độ hook với kết quả bộ chốt XANH còn mới ⇒ bộ chốt không phóng `--chay`, chỉ còn bộ phóng M5."""
    st = tmp_path / "state"
    st.mkdir()
    monkeypatch.setattr(nen, "THU_MUC_STATE", st)
    monkeypatch.setattr(nen, "TEP_KET_QUA", st / "kq.json")
    monkeypatch.setattr(nen, "TEP_KHOA", st / "khoa")
    monkeypatch.setattr(nen, "head_hien_tai", lambda: "aaa")
    bay_gio = _bay_gio()
    monkeypatch.setattr(nen, "_bay_gio", lambda: bay_gio)
    kq = {"trang_thai": "XANH", "ket_thuc": bay_gio.isoformat(), "head": "aaa", "bao_cao": ""}
    (st / "kq.json").write_text(json.dumps(kq), encoding="utf-8")
    return moi_truong


def test_hook_xanh_van_phong_kiem_chung_va_im_lang(hook, capsys):
    assert nen.doc_va_bao(True) == nen.MA_XANH
    assert capsys.readouterr().out == ""
    assert len(hook["da_phong"]) == 1
    (lenh,), _ = hook["da_phong"][0]
    assert lenh[-1] == "lam-moi-nen"


def test_bo_phong_hong_khong_lam_hong_hook(hook, monkeypatch, capsys):
    def hong(_):
        raise RuntimeError("lỗi bất ngờ")
    monkeypatch.setattr(nen, "phong_kiem_chung_y_khoa", hong)
    assert nen.doc_va_bao(True) == nen.MA_XANH
    assert capsys.readouterr().out == ""


# ---- hằng khớp công cụ y khoa ---------------------------------------------------------------------------------------
def _cong_cu_y_khoa_that():
    ung_vien = [REPO / "medical-ebm-automation" / "tools" / "kiem_chung_he_thong.py"]
    if os.environ.get("EBM_Y_KHOA_DIR"):
        ung_vien.insert(0, Path(os.environ["EBM_Y_KHOA_DIR"]) / "tools" / "kiem_chung_he_thong.py")
    for p in ung_vien:
        if p.is_file() and "TEN_KHOA" in p.read_text(encoding="utf-8"):
            return p
    return None


def test_ten_va_han_khoa_khop_cong_cu_y_khoa():
    """Bộ phóng nhận diện «lượt con đang chạy» qua khoá của CHÍNH công cụ y khoa — tên/hạn lệch là phóng chồng."""
    p = _cong_cu_y_khoa_that()
    if p is None:
        pytest.skip("không có bản công cụ y khoa hỗ trợ lam-moi-nen trên máy (repo y khoa vắng hoặc chưa kéo)")
    s = p.read_text(encoding="utf-8")
    ten = re.search(r'^TEN_KHOA\s*=\s*"([^"]+)"', s, re.M)
    han = re.search(r"^KHOA_HET_HAN_PHUT\s*=\s*(\d+)", s, re.M)
    assert ten and han
    assert ten.group(1) == nen.TEN_KHOA_KIEM_CHUNG
    assert int(han.group(1)) == nen.KHOA_KIEM_CHUNG_HET_HAN_PHUT
    assert nen.TEP_KIEM_CHUNG_Y_KHOA.parts[-3:] == ("medical-ebm-automation", "tools", "kiem_chung_he_thong.py")
