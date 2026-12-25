"""Ô «Nhóm đặc biệt» phải in tên tiếng Việt, không in mã máy (25/12/2026).

Lỗi thật: khuôn Evidence Workbench và bộ sinh Word chỉ có tên cho sáu nhóm, nên bản Word và PDF in thẳng «thai-ky».
Khuôn Dark Analyst đã có đủ tám nhóm từ 16/09/2026; hai khuôn dùng chung một khối DATA nên danh sách tên phải bằng nhau.
"""
import re
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parent.parent / "sync" / "skills"
BO = ("cap-nhat-chung-cu-y-khoa", "dark-analyst")


def _ten_trong_khuon(tep: Path) -> dict:
    dong = [d for d in tep.read_text(encoding="utf-8").splitlines() if d.startswith("const GROUP_META={")]
    assert len(dong) == 1, tep
    return dict(re.findall(r"'([a-z-]+)':'([^']+)'", dong[0]))


def _ten_trong_word(tep: Path) -> dict:
    dong = [d for d in tep.read_text(encoding="utf-8").splitlines() if d.startswith("GROUP_LABEL = {")]
    assert len(dong) == 1, tep
    return dict(re.findall(r'"([a-z-]+)": "([^"]+)"', dong[0]))


@pytest.mark.parametrize("bo", BO)
def test_khuon_sang_va_khuon_toi_cung_danh_sach_ten(bo):
    khuon = GOC / bo / "templates"
    sang = _ten_trong_khuon(khuon / "web-dashboard-evidence-workbench.html")
    assert sang == _ten_trong_khuon(khuon / "web-dashboard-dark-analyst.html")
    assert {"thai-ky", "tre-em"} <= set(sang)


@pytest.mark.parametrize("bo", BO)
def test_ban_word_cung_danh_sach_ten_voi_khuon(bo):
    khuon = _ten_trong_khuon(GOC / bo / "templates" / "web-dashboard-evidence-workbench.html")
    assert _ten_trong_word(GOC / bo / "tools" / "build_dashboard_docx.py") == khuon
