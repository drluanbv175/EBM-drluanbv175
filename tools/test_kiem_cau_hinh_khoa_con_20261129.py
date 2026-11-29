#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy 29/11/2026: `kiem_cau_hinh_nguoi_dung.py` khôi phục KHOÁ LỒNG (`khoa_con`).

Bác sĩ: «Làm tất cả vấn đề đảm bảo sử dụng token hiệu quả». Biến môi trường
`env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` phải sống sót khi app ghi đè settings.json —
nhưng KHÔNG được gán cả khối `env` (sẽ xoá biến môi trường riêng của máy).

Kiểm ba hành vi:
  (1) thiếu khoá con ⇒ ghi đúng khoá con, giữ khoá con khác của `env` và khoá cấp một khác;
  (2) khoá con nằm ở `settings.local.json` mà lệch ⇒ sửa ở `.local` (vì `.local` đè);
  (3) đã khớp ⇒ mã 0, không ghi gì.
Không mạng; bản khai thật của repo được đọc để biết giá trị đã khai.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KHAI = json.loads((HERE.parent / "sync/cau-hinh-nguoi-dung.json").read_text(encoding="utf-8"))
KHOA = "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"


def _nap(st: Path):
    sys.path.insert(0, str(HERE))
    spec = importlib.util.spec_from_file_location("kchnd_khoa_con", HERE / "kiem_cau_hinh_nguoi_dung.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.SETTINGS = st
    m.do_ngan_sach = lambda: None          # không quét kho skill thật
    return m


def _chay(m, *co) -> int:
    cu = sys.argv
    try:
        sys.argv = ["x", *co]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return m.main()
    finally:
        sys.argv = cu


def _du_khoa_cap_mot() -> dict:
    return {ten: muc["gia_tri"] for ten, muc in KHAI["khoa"].items()}


def test_ban_khai_co_khoa_nen_som():
    assert KHAI["khoa_con"]["env"][KHOA]["gia_tri"] == "40"


def test_thieu_khoa_con_thi_ghi_dung_khoa_con_giu_khoa_khac(tmp_path):
    st = tmp_path / "settings.json"
    goc = dict(_du_khoa_cap_mot(), env={"BIEN_RIENG_MAY": "1"}, theme="dark")
    st.write_text(json.dumps(goc), encoding="utf-8")
    m = _nap(st)
    assert _chay(m, "--ap-dung") == 0
    sau = json.loads(st.read_text(encoding="utf-8"))
    assert sau["env"][KHOA] == "40"
    assert sau["env"]["BIEN_RIENG_MAY"] == "1", "gán cả khối env là xoá biến riêng của máy"
    assert sau["theme"] == "dark"


def test_khoa_con_o_local_lech_thi_sua_o_local(tmp_path):
    st = tmp_path / "settings.json"
    st.write_text(json.dumps(dict(_du_khoa_cap_mot(), env={KHOA: "40"})), encoding="utf-8")
    loc = tmp_path / "settings.local.json"
    loc.write_text(json.dumps({"env": {KHOA: "95", "KHAC": "x"}}), encoding="utf-8")
    m = _nap(st)
    assert _chay(m) == 1, "`.local` đè giá trị hiệu lực ⇒ phải báo lệch"
    assert _chay(m, "--ap-dung") == 0
    l2 = json.loads(loc.read_text(encoding="utf-8"))
    assert l2["env"][KHOA] == "40" and l2["env"]["KHAC"] == "x"
    assert _chay(m) == 0


def test_da_khop_thi_ma_0_khong_ghi(tmp_path):
    st = tmp_path / "settings.json"
    st.write_text(json.dumps(dict(_du_khoa_cap_mot(), env={KHOA: "40"})), encoding="utf-8")
    truoc = st.read_text(encoding="utf-8")
    m = _nap(st)
    assert _chay(m, "--ap-dung") == 0
    assert st.read_text(encoding="utf-8") == truoc
    assert not list(tmp_path.glob("settings.json.bak-*"))
