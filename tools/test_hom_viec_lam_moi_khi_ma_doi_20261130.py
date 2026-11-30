#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy 30/11/2026 — hòm việc làm mới khi MÃ ĐÃ ĐỔI sau khi sinh bảng, hạn tuổi 6 giờ.

Đo thật 30/11: bảng `state/hom-viec.json` sinh 04:15 vẫn báo «7 PR chờ bác sĩ gộp» lúc mở phiên 15:37, dù cả 7 PR đã gộp lúc
04:28 và cây chính đã kéo về — hạn cũ 12 giờ chưa tới nên không lượt nào làm mới, bác sĩ đọc một hòm việc sai. Kiểm:
`dau_head` ghi lúc sinh bảng (đo TRƯỚC khi chạy), so lệch thuần, không suy «đổi» từ chỗ không đo được, `--doc` phóng làm
mới + nói rõ khi lệch, hạn 6 giờ. Ngoại tuyến; git chỉ chạy trong tmp_path.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


HV = _nap("_t_hv_head_20261130", "hom_viec_mot_cua.py")
A, B = "a" * 40, "b" * 40


def _bang(sinh: str | None = None, dau: dict | None = None) -> dict:
    d = {"sinh_luc": sinh or dt.datetime.now().isoformat(timespec="seconds"), "chet": [],
         "viec": [{"uu": 1, "ai": "👤", "viec": "7 PR chờ bác sĩ gộp", "lenh": "x"}]}
    if dau is not None:
        d["dau_head"] = dau
    return d


def test_ma_da_doi_thuan_va_khong_suy_tu_cho_khong_do_duoc():
    assert HV.ma_da_doi(_bang(dau={"goc": A}), {"goc": B}) is True
    assert HV.ma_da_doi(_bang(dau={"goc": A, "y_khoa": A}), {"goc": A, "y_khoa": B}) is True, "MỘT repo lệch là đủ"
    assert HV.ma_da_doi(_bang(dau={"goc": A}), {"goc": A}) is False
    assert HV.ma_da_doi(_bang(), {"goc": B}) is False, "bảng cũ chưa có dau_head ⇒ chỉ xét tuổi"
    assert HV.ma_da_doi(_bang(dau={"goc": A}), {}) is False, "repo không đo được ⇒ không suy là đã đổi"
    assert HV.ma_da_doi({"dau_head": "hỏng", "viec": []}, {"goc": B}) is False
    assert HV.ma_da_doi(None, {"goc": B}) is False


def test_dong_hom_noi_ro_khi_ma_doi():
    bay_gio = dt.datetime(2026, 11, 30, 5)
    d = _bang(sinh="2026-11-30T04:15:00")
    assert "mã đã đổi" in HV.dong_hom(d, bay_gio, doi_ma=True)[0]
    assert "mã đã đổi" not in HV.dong_hom(d, bay_gio)[0]


def test_han_tuoi_6_gio():
    assert HV.HAN_GIO == 6
    assert "bảng cũ 7 giờ" in HV.dong_hom(_bang(sinh="2026-11-30T04:00:00"), dt.datetime(2026, 11, 30, 11))[0]
    assert "bảng cũ" not in HV.dong_hom(_bang(sinh="2026-11-30T04:00:00"), dt.datetime(2026, 11, 30, 9))[0]


@pytest.mark.parametrize("sinh_truoc_gio, dau_bang, dau_hien, phai_phong", [
    (1, {"goc": A}, {"goc": B}, True),      # bảng tươi nhưng mã đã đổi ⇒ làm mới
    (1, {"goc": A}, {"goc": A}, False),     # tươi, mã như cũ ⇒ không đốt lượt nền
    (7, {"goc": A}, {"goc": A}, True),      # quá 6 giờ ⇒ làm mới
    (5, None, {"goc": B}, False),           # bảng cũ chưa có dau_head, chưa quá hạn ⇒ không suy
])
def test_main_doc_phong_lam_moi_dung_luc(tmp_path, monkeypatch, capsys, sinh_truoc_gio, dau_bang, dau_hien, phai_phong):
    tep = tmp_path / "hv.json"
    sinh = (dt.datetime.now() - dt.timedelta(hours=sinh_truoc_gio)).isoformat(timespec="seconds")
    tep.write_text(json.dumps(_bang(sinh=sinh, dau=dau_bang), ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(HV, "TEP", tep)
    monkeypatch.setattr(HV, "dau_head", lambda goc=None: dict(dau_hien))
    monkeypatch.setattr(HV, "dong_bo_nho", lambda: None)
    phong: list[int] = []
    monkeypatch.setattr(HV, "phong_nen", lambda: phong.append(1) or True)
    assert HV.main(["--doc", "--lam-moi-nen"]) == 0
    assert bool(phong) is phai_phong
    out = capsys.readouterr().out
    assert ("mã đã đổi" in out) is (dau_bang is not None and dau_bang != dau_hien)


def test_lam_moi_ghi_dau_head_do_truoc_khi_sinh(tmp_path, monkeypatch):
    tep = tmp_path / "state" / "hv.json"
    monkeypatch.setattr(HV, "KHOA", tmp_path / "khoa" / "hom-viec.khoa")
    lan = iter([{"goc": A}, {"goc": B}])
    monkeypatch.setattr(HV, "dau_head", lambda goc=None: next(lan))

    def _gia_run(cmd, **kw):
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(json.dumps(_bang()), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(HV.subprocess, "run", _gia_run)
    assert HV.lam_moi(tep) == 0
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["dau_head"] == {"goc": A}, "dấu HEAD đo TRƯỚC khi sinh — mã đổi trong lúc chạy thì lần đọc sau vẫn thấy lệch"
    assert d["viec"][0]["viec"] == "7 PR chờ bác sĩ gộp", "ghi thêm dau_head không được làm mất nội dung bảng"
    assert not list(tep.parent.glob("*.tam-*")), "không để lại tệp tạm"
    assert not (tmp_path / "khoa" / "hom-viec.khoa").exists()


def test_lam_moi_that_bai_thi_khong_ghi_dau_head(tmp_path, monkeypatch):
    tep = tmp_path / "hv.json"
    monkeypatch.setattr(HV, "KHOA", tmp_path / "hom-viec.khoa")
    monkeypatch.setattr(HV, "dau_head", lambda goc=None: {"goc": A})
    monkeypatch.setattr(HV.subprocess, "run", lambda cmd, **kw: subprocess.CompletedProcess(cmd, 1, "", "lỗi"))
    assert HV.lam_moi(tep) == 2 and not tep.exists()


def test_dau_head_doc_git_cuc_bo_that(tmp_path):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def _g(*args: str) -> str:
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false",
                               "-c", "core.hooksPath=/dev/null", *args], cwd=tmp_path, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env=env, check=True, timeout=60).stdout.strip()
    _g("init", "-q")
    (tmp_path / "x.txt").write_text("1\n", encoding="utf-8")
    _g("add", "x.txt")
    _g("commit", "-q", "-m", "c1")
    sha = _g("rev-parse", "HEAD")
    assert HV.dau_head(tmp_path) == {"goc": sha}, "không có medical-ebm-automation/ ⇒ chỉ repo gốc, không đoán"
    assert HV.dau_head(tmp_path / "khong-co") == {}
