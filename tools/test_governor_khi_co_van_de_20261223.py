# -*- coding: utf-8 -*-
"""Research Governor chạy khi có vấn đề (bác sĩ 23/12/2026) — dấu hiệu, khoá, giờ nghỉ và dây nối với hòm việc."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LUC = dt.datetime(2026, 12, 23, 12, 0, tzinfo=dt.timezone.utc)
BO = ("ebm-governor-nghien-cuu-tuan", "ebm-governor-tu-thi-cong")


def _nap(ten: str):
    spec = importlib.util.spec_from_file_location(f"_{ten}_kcv", HERE / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture()
def gv(tmp_path, monkeypatch):
    m = _nap("governor_khi_co_van_de")
    monkeypatch.setattr(m, "KHOA", tmp_path / "khoa" / "k")
    monkeypatch.setattr(m, "DAU_THU", tmp_path / "khoa" / "d")
    monkeypatch.setattr(m, "python_venv", lambda: Path("/venv/python"))
    return m


def _viet(p: Path, nd: object, luc: dt.datetime) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(nd), encoding="utf-8", newline="\n")
    os.utime(p, (luc.timestamp(), luc.timestamp()))


def _mea(tmp_path: Path, luc: dt.datetime | None = LUC - dt.timedelta(days=1)) -> Path:
    """Repo y khoa giả: đề tài A đã rà, mọi tệp cũ hơn lượt."""
    mea = tmp_path / "mea"
    cu = LUC - dt.timedelta(days=5)
    _viet(mea / "tools" / "governor_nghien_cuu.py", "", cu)
    for t in ("study_meta.json", "approval_ledger.json", "qms/SO_KHOA.json", "qms/CAPA/CAPA-1.json"):
        _viet(mea / "exports" / "A" / t, {}, cu)
    if luc is not None:
        _luot(mea, luc)
    return mea


def _luot(mea: Path, luc: dt.datetime) -> None:
    _viet(mea / "state" / "governor" / "luot-gan-nhat.json",
          {"schema": "ebm.governor_luot/1", "luc": luc.isoformat(), "de_tai": [{"study": "A"}]}, luc)


def test_khong_doi_gi_thi_khong_co_dau_hieu(gv, tmp_path):
    assert gv.dau_hieu(_mea(tmp_path), LUC) == []


@pytest.mark.parametrize("tep", ["study_meta.json", "approval_ledger.json", "qms/SO_KHOA.json", "qms/CAPA/CAPA-1.json"])
def test_ho_so_sua_sau_luot_la_dau_hieu(gv, tmp_path, tep):
    mea = _mea(tmp_path)
    _viet(mea / "exports" / "A" / tep, {}, LUC)
    ra = gv.dau_hieu(mea, LUC)
    assert len(ra) == 1 and ra[0].startswith("A: ") and tep in ra[0]


def test_de_tai_moi_la_dau_hieu_de_tai_thu_thi_khong(gv, tmp_path):
    mea = _mea(tmp_path)
    _viet(mea / "exports" / "THU" / "study_meta.json", {"study_kind": "synthetic_test"}, LUC)
    assert gv.dau_hieu(mea, LUC) == []
    _viet(mea / "exports" / "B" / "study_meta.json", {}, LUC)
    assert gv.dau_hieu(mea, LUC) == ["B: đề tài mới, chưa rà lần nào"]


def test_luot_vang_hong_hay_qua_han_la_dau_hieu(gv, tmp_path):
    mea = _mea(tmp_path, None)
    assert "chưa có lượt" in gv.dau_hieu(mea, LUC)[0]
    _viet(mea / "state" / "governor" / "luot-gan-nhat.json", {"schema": "khac", "luc": LUC.isoformat(), "de_tai": [{"study": "A"}]}, LUC)
    assert "chưa có lượt" in gv.dau_hieu(mea, LUC)[0]
    _luot(mea, LUC - dt.timedelta(days=9))
    _ra = gv.dau_hieu(mea, LUC)
    assert any("9.0 ngày (hạn 8)" in x for x in _ra)
    _viet(mea / "config" / "research_governor.json", {"nhip": {"khi_co_van_de": {"toi_da_ngay": 14}}}, LUC)
    assert not any("ngày (hạn" in x for x in gv.dau_hieu(mea, LUC))


def test_may_khong_co_repo_y_khoa_la_khong_do_duoc(gv, tmp_path):
    goi: list = []
    assert gv.dau_hieu(tmp_path / "vang", LUC) is None
    assert gv.chay(tmp_path / "vang", LUC, goi.append) == 2 and goi == []


def test_khong_co_dau_hieu_thi_khong_chay_gi(gv, tmp_path):
    goi: list = []
    assert gv.chay(_mea(tmp_path), LUC, goi.append) == 0 and goi == []


def test_co_dau_hieu_thi_ra_truoc_roi_moi_lam_moi_hom_viec(gv, tmp_path):
    mea = _mea(tmp_path)
    _viet(mea / "exports" / "A" / "study_meta.json", {}, LUC - dt.timedelta(minutes=1))
    goi: list = []

    def lenh(x):
        goi.append(x)
        if "luot" in x:
            assert gv.KHOA.exists()
            _luot(mea, LUC + dt.timedelta(minutes=3))
        return 1

    assert gv.chay(mea, LUC, lenh) == 0
    assert goi[0] == [str(Path("/venv/python")), str(mea / "tools" / "governor_nghien_cuu.py"), "luot", "--ghi"]
    assert goi[1][1].endswith("hom_viec_mot_cua.py") and goi[1][2:] == ["--lam-moi"] and len(goi) == 2
    assert not gv.KHOA.exists() and gv.dau_hieu(mea, LUC) == []


def test_luot_khong_ghi_ket_qua_thi_khong_bao_da_ra(gv, tmp_path):
    mea = _mea(tmp_path, None)
    goi: list = []
    assert gv.chay(mea, LUC, lambda x: goi.append(x) or 0) == 2 and len(goi) == 1


def test_khong_chay_chong_va_khong_chay_lai_trong_gio_nghi(gv, tmp_path):
    mea = _mea(tmp_path, None)
    goi: list = []
    _viet(gv.KHOA, "", LUC - dt.timedelta(minutes=5))
    assert gv.chay(mea, LUC, goi.append) == 1 and goi == [] and gv.KHOA.exists()
    _viet(gv.KHOA, "", LUC - dt.timedelta(minutes=gv.KHOA_HET_HAN_PHUT + 1))   # khoá của lượt đã chết
    assert gv.chay(mea, LUC, lambda x: goi.append(x) or 0) == 2 and len(goi) == 1
    _viet(gv.DAU_THU, "", LUC)
    assert gv.chay(mea, LUC + dt.timedelta(minutes=gv.NGHI_PHUT - 1), goi.append) == 1 and len(goi) == 1
    assert gv.chay(mea, LUC + dt.timedelta(minutes=gv.NGHI_PHUT + 1), lambda x: goi.append(x) or 0) == 2 and len(goi) == 2


def test_thieu_venv_thi_khong_dung_python_he_thong(gv, tmp_path, monkeypatch):
    monkeypatch.setattr(gv, "python_venv", lambda: None)
    goi: list = []
    assert gv.chay(_mea(tmp_path, None), LUC, goi.append) == 2 and goi == []


def test_hom_viec_phong_governor_va_tat_duoc(monkeypatch):
    hv = _nap("hom_viec_mot_cua")
    goi: list = []
    monkeypatch.delenv("EBM_KHONG_TU_RA_GOVERNOR", raising=False)
    assert hv.phong_governor(goi.append) is True
    assert goi[0][1].endswith("governor_khi_co_van_de.py") and goi[0][2:] == ["--chay"]
    assert hv.phong_governor() is False                      # dưới pytest không phóng thật
    monkeypatch.setenv("EBM_KHONG_TU_RA_GOVERNOR", "1")
    assert hv.phong_governor(goi.append) is False and len(goi) == 1
    dong = [x.strip() for x in (HERE / "hom_viec_mot_cua.py").read_text(encoding="utf-8").splitlines()]
    assert any(x.startswith("phong_governor()") for x in dong)


def test_hai_tac_vu_da_go_khoi_moi_so():
    goc = HERE.parent
    ky_vong = json.loads((goc / "sync" / "lich-nen-ky-vong.json").read_text(encoding="utf-8"))["tac_vu"]
    quyen = json.loads((goc / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))["tac_vu"]
    for t in BO:
        assert t not in {x["id"] for x in ky_vong} and t not in quyen
        assert not (goc / "sync" / "scheduled-tasks" / t).exists()
