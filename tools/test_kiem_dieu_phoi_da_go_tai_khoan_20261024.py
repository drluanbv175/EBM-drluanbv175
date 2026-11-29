#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""`kiem_dieu_phoi.phan_loai_runtime` — skill ĐÃ GỠ có chủ ý còn ở runtime Cowork (đến từ skill tài khoản claude.ai)
là việc 👤 của bác sĩ, không phải 🔴 «mất nguồn» (24/10/2026: BH44 đỏ sau khi gỡ aipoch). Ngoại tuyến."""
from __future__ import annotations

import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import kiem_dieu_phoi as KD  # noqa: E402


def test_skill_da_go_co_chu_y_la_viec_tai_khoan_khong_phai_mat_nguon():
    khong_nguon, cho_tk = KD.phan_loai_runtime({"dieu-phoi-aipoch", "skill-la"}, nguon=set())
    assert khong_nguon == ["skill-la"], "skill lạ không nguồn vẫn phải ĐỎ"
    assert cho_tk == ["dieu-phoi-aipoch"]


def test_skill_tro_lai_nguon_thi_khong_con_la_da_go():
    khong_nguon, cho_tk = KD.phan_loai_runtime({"dieu-phoi-aipoch"}, nguon={"dieu-phoi-aipoch"})
    assert khong_nguon == [] and cho_tk == []


def test_moi_dong_da_go_co_ly_do_va_khong_trung_skill_dung_san():
    assert all(str(v).strip() for v in KD.SKILL_DA_GO_CHO_TAI_KHOAN.values())
    assert not set(KD.SKILL_DA_GO_CHO_TAI_KHOAN) & KD.SKILL_DUNG_SAN


def test_lenh_con_cua_cong_cu_cung_dong_khong_phai_tham_chieu(tmp_path):
    """29/11/2026: `chan-doan-lm` là lệnh con của bieu_do_hoi_quy.py ⇒ không được nghi «gõ nhầm agent» (BH44 đỏ giả)."""
    cc = tmp_path / "medical-ebm-automation" / "tools"
    cc.mkdir(parents=True)
    (cc / "bieu_do_hoi_quy.py").write_text('ap.add_argument("lenh", choices=("spline", "chan-doan-lm"))\n',
                                           encoding="utf-8")
    dong = "- Hồi quy: `medical-ebm-automation/tools/bieu_do_hoi_quy.py forest` · `chan-doan-lm` (bốn đồ thị)"
    assert KD.la_lenh_con_cua_cong_cu("chan-doan-lm", dong, goc=tmp_path)
    assert not KD.la_lenh_con_cua_cong_cu("chan-doan-lm", "gọi `chan-doan-lm` để chẩn đoán", goc=tmp_path), \
        "đứng riêng, không có công cụ cùng dòng ⇒ vẫn nghi"
    assert not KD.la_lenh_con_cua_cong_cu("chan-doan-xx", dong, goc=tmp_path), "công cụ không khai token ⇒ vẫn nghi"
    assert not KD.la_lenh_con_cua_cong_cu("chan-doan-lm", dong, goc=tmp_path / "khong-co"), \
        "không đọc được công cụ (bản sao trần) ⇒ fail-closed, vẫn nghi"
