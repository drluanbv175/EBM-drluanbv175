"""Lệnh gợi ý chạy Research Governor trong hòm việc phải dùng venv có `cryptography` (03/12/2026).

Sự cố: hòm việc gợi ý `python3 medical-ebm-automation/tools/governor_nghien_cuu.py luot --ghi`; làm đúng theo gợi ý trên Mac
⇒ Python hệ thống thiếu `cryptography` ⇒ chữ ký sổ cái không kiểm được ⇒ lượt ghi đè lượt đúng bằng số đo lệch (C1a bảng
điểm 74,7 thay vì 83,3, 2 «cổng chặn» giả). SKILL tác vụ lịch `ebm-governor-nghien-cuu-tuan` vốn đã dùng
`~/.ebm-venv/bin/python` — chỉ lệnh gợi ý lệch. Dựng tệp lượt giả trong thư mục tạm; không đọc dữ liệu đề tài thật.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
GOC = HERE.parent
BAY_GIO = dt.datetime(2026, 12, 7, 9, 0, tzinfo=dt.timezone.utc)
LENH = "~/.ebm-venv/bin/python medical-ebm-automation/tools/governor_nghien_cuu.py luot"


@pytest.fixture
def tdx():
    sp = importlib.util.spec_from_file_location("_tdx_governor_venv", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_governor_venv"] = m
    sp.loader.exec_module(m)
    m._GIAC_QUAN_CHET.clear()
    m._CHUA_DO.clear()
    return m


def _mea(tmp_path: Path, kq: dict) -> Path:
    goc = tmp_path / "mea"
    (goc / "state" / "governor").mkdir(parents=True)
    (goc / "state" / "governor" / "luot-gan-nhat.json").write_text(json.dumps(kq, ensure_ascii=False), encoding="utf-8")
    return goc


def test_lenh_theo_de_tai_dung_venv(tmp_path, tdx):
    st = {"study": "c1a", "vo_khoa": [], "viec_he": [], "goi_ky": [], "khong_do": [], "cong_chan_bao": [],
          "cho_nguoi": [{"mo_ta": "G2 chờ IRB", "vai": "IRB"}]}
    kq = {"schema": "ebm.governor_luot/1", "luc": "2026-12-06T11:40:00+00:00", "de_tai": [st],
          "khong_do_chung": [], "viec_he_chung": []}
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, kq), bay_gio=BAY_GIO)
    (v,) = [x for x in viec if "chờ người" in x[2]]
    assert v[3] == f"{LENH} --study c1a"


def test_lenh_luot_tong_dung_venv(tmp_path, tdx):
    """Việc chung không mang lệnh riêng ⇒ lệnh lượt tổng (`--ghi`)."""
    kq = {"schema": "ebm.governor_luot/1", "luc": "2026-12-06T11:40:00+00:00", "de_tai": [],
          "khong_do_chung": [], "viec_he_chung": [{"mo_ta": "chụp sổ khoá"}]}
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, kq), bay_gio=BAY_GIO)
    assert viec and viec[0][3] == f"{LENH} --ghi"


def test_cung_lenh_voi_skill_tac_vu_lich(tdx):
    """Hai nơi nói cùng một lệnh: SKILL tác vụ lịch tuần chạy đúng chuỗi venv mà hòm việc gợi ý."""
    skill = (GOC / "sync" / "scheduled-tasks" / "ebm-governor-nghien-cuu-tuan" / "SKILL.md").read_text(encoding="utf-8")
    assert f"`{tdx.PY_VENV_GOVERNOR} medical-ebm-automation/tools/governor_nghien_cuu.py luot --ghi`" in skill


def test_khong_con_dong_thi_hanh_goi_python3():
    """Khớp DÒNG THI HÀNH (bình luận/docstring không tính)."""
    dong = [x.strip() for x in (HERE / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines()]
    assert not any("python3 medical-ebm-automation/tools/governor_nghien_cuu.py" in x and not x.startswith("#")
                   for x in dong)
