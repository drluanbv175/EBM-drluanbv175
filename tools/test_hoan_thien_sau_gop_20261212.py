# -*- coding: utf-8 -*-
"""Chốt hoàn thiện sau khi gộp nhóm A–G (12/12/2026) — G2 dùng CHUNG một trình tự nạp kho khoảng trống.

Rủi ro còn lại agent G2 báo (PR #724): `chon_ung_vien_khoang_trong.doc_kho` chép lại trình tự của
`tim_chung_cu_khoang_trong.khoang_trong_hien_hanh` — sửa một bên quên bên kia ⇒ gói duyệt và lượt tìm ứng viên phân loại
khoảng trống khác nhau. Nay cả hai gọi `nap_kho_khoang_trong`. Bác sĩ: «Gộp» rồi «Sau đó hoàn thiện các vấn đè còn lại».
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
GOP = {"thu_thap", "chuoi_phien_ban", "vao_khoang_trong", "gom_khoang_trong", "nap_nguon_rut"}


def _ham(tep: str, ten: str) -> ast.FunctionDef:
    for nut in ast.walk(ast.parse((TOOLS / tep).read_text(encoding="utf-8"))):
        if isinstance(nut, ast.FunctionDef) and nut.name == ten:
            return nut
    raise AssertionError("không thấy %s trong %s" % (ten, tep))


def _goi(ham: ast.FunctionDef) -> set[str]:
    ra = set()
    for nut in ast.walk(ham):
        if isinstance(nut, ast.Call):
            f = nut.func
            ra.add(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", ""))
    return ra


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


def test_g2_va_tim_khoang_trong_dung_chung_mot_trinh_tu_nap_kho(tmp_path):
    g2 = _goi(_ham("chon_ung_vien_khoang_trong.py", "doc_kho"))
    tim = _goi(_ham("tim_chung_cu_khoang_trong.py", "khoang_trong_hien_hanh"))
    assert "nap_kho_khoang_trong" in g2 and not (g2 & GOP), "doc_kho (G2) tự chép trình tự nạp kho: %s" % sorted(g2 & GOP)
    assert "nap_kho_khoang_trong" in tim and not (tim & GOP), "khoang_trong_hien_hanh tự chép trình tự: %s" % sorted(tim & GOP)
    assert {"vao_khoang_trong", "gom_khoang_trong"} <= _goi(_ham("tim_chung_cu_khoang_trong.py", "nap_kho_khoang_trong"))
    # Hành vi: gốc không có EBM-Dashboards ⇒ cả hai báo cùng lý do ⚪, không lộ đường dẫn đầy đủ của máy.
    goc = tmp_path / "khong-co-kho"
    goc.mkdir()
    C = _nap("_ht_g2", "chon_ung_vien_khoang_trong.py")
    T = _nap("_ht_tim", "tim_chung_cu_khoang_trong.py")
    pl, kho, ly_do = C.doc_kho(goc, {})
    kts, loi = T.khoang_trong_hien_hanh(goc, None)
    assert pl is None and kho is None and kts == [] and ly_do == loi and "EBM-Dashboards" in loi
    assert str(tmp_path) not in loi
