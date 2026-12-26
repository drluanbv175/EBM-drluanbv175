# -*- coding: utf-8 -*-
"""Bản chép tài khoản của ứng dụng Claude (`rpm/`) — 26/12/2026. Ngoại tuyến, thư mục tạm.

Sự cố: `~/.claude/skills/synced` dừng ở 20/12 nên máy chỉ TIN SỔ GHI cho 8 skill vừa lưu, trong khi ứng dụng giữ bản chép lúc 26/12 10:46 đọc
được từng tệp. Khoá: lấy bản mới hơn; đọc đúng thư mục plugin mang tên skill; sổ ghi đã lưu mà bản chép SAU đó vẫn khác ⇒ «cập nhật»;
hơn một tài khoản ⇒ không đoán. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location("_dg_ungdung", TOOLS / "dong_goi_skill_tai_khoan.py")
DG = importlib.util.module_from_spec(sp)
sys.modules["_dg_ungdung"] = DG
sp.loader.exec_module(DG)
GIO = dt.timedelta(hours=1)
NAY = dt.datetime.now(dt.timezone.utc)


def _skill(d: Path, ten: str, than: str) -> None:
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(f"---\nname: {ten}\ndescription: Mô tả hợp lệ.\n---\n" + "Hướng dẫn dùng chung. " * 40 + than, encoding="utf-8")


def _rpm(goc: Path, luc: dt.datetime, than: str, tk: str = "tk/to-chuc") -> Path:
    r = goc / "local-agent-mode-sessions" / tk / "rpm"
    _skill(r / "plugin_khac" / "skills" / "x", "x", "Bản của plugin khác.\n")
    _skill(r / "plugin_x" / "skills" / "x", "x", than)
    (r / "manifest.json").write_text(json.dumps({"lastUpdated": int(luc.timestamp() * 1000), "plugins": [
        {"id": "plugin_khac", "name": "khac"}, {"id": "plugin_x", "name": "x"}]}), encoding="utf-8")
    return r


def _synced(goc: Path, luc: dt.datetime, than: str) -> Path:
    s = goc / "skills" / "synced" / "a_b"
    _skill(s / "x", "x", than)
    (s / "manifest.json").write_text(json.dumps({"lastUpdated": int(luc.timestamp() * 1000), "skills": []}), encoding="utf-8")
    return s


@pytest.fixture
def cau_hinh(tmp_path, monkeypatch):
    monkeypatch.setattr(DG.dcbb, "thu_muc_cau_hinh", lambda: tmp_path / "cau-hinh")
    return tmp_path


def test_lay_ban_chep_moi_hon(cau_hinh):
    app = cau_hinh / "app"
    s = _synced(cau_hinh / "cau-hinh", NAY - 5 * GIO, "Cũ.\n")
    assert DG.tim_guong(goc_app=app) == s                       # máy không có ứng dụng ⇒ như cũ
    r = _rpm(app, NAY, "Mới.\n")
    assert DG.tim_guong(goc_app=app) == r
    _rpm(app, NAY - 9 * GIO, "Mới.\n")
    assert DG.tim_guong(goc_app=app) == s                       # bản của ứng dụng cũ hơn ⇒ không lấy


def test_chi_co_ban_cua_ung_dung_van_do_duoc(cau_hinh):
    with pytest.raises(DG.KhongDoDuoc):
        DG.tim_guong(goc_app=cau_hinh / "app")
    r = _rpm(cau_hinh / "app", NAY, "Mới.\n")
    assert DG.tim_guong(goc_app=cau_hinh / "app") == r


def test_hai_tai_khoan_thi_khong_doan(cau_hinh):
    _rpm(cau_hinh / "app", NAY, "Mới.\n")
    _rpm(cau_hinh / "app", NAY, "Mới.\n", tk="tk2/to-chuc")
    assert DG.guong_ung_dung(cau_hinh / "app") is None


def _dg(hub, r, ra):
    return {m["ten"]: m for m in DG.danh_gia(hub, r, ra=ra)}


def test_so_noi_dung_that_dung_plugin_mang_ten_skill(cau_hinh):
    hub, r = cau_hinh / "hub", _rpm(cau_hinh / "app", NAY, "Mới.\n")
    _skill(hub / "x", "x", "Mới.\n")
    _skill(hub / "y", "y", "Chưa lên.\n")
    kq = _dg(hub, r, None)
    assert kq["x"]["trang_thai"] == "da_moi" and kq["y"]["trang_thai"] == "moi"


@pytest.mark.parametrize(("luu_cach_guong", "trang_thai"), [(GIO, "bac_si_da_tai"), (-GIO, "cap_nhat")])
def test_so_ghi_da_luu_phai_duoc_ban_chep_sau_do_xac_nhan(cau_hinh, luu_cach_guong, trang_thai):
    hub, ra, r = cau_hinh / "hub", cau_hinh / "ra", _rpm(cau_hinh / "app", NAY, "Cũ.\n")
    _skill(hub / "x", "x", "Mới.\n")
    DG.dong_goi(DG.danh_gia(hub, r), hub, ra, r, "test")
    DG.ghi_bac_si_da_tai(ra, "lời", ["x"])
    so = json.loads((ra / DG.SO_DA_TAI).read_text(encoding="utf-8"))
    so["lan"][0]["luc"] = (NAY + luu_cach_guong).isoformat()
    (ra / DG.SO_DA_TAI).write_text(json.dumps(so), encoding="utf-8")
    m = _dg(hub, r, ra)["x"]
    assert m["trang_thai"] == trang_thai
    assert (trang_thai == "bac_si_da_tai") or any("vẫn khác" in c for c in m["canh"])
    assert len(DG.dung_thu_muc_luu([m], cau_hinh / "luu")) == (trang_thai == "cap_nhat")   # phải lưu lại ⇒ dựng sẵn thư mục
