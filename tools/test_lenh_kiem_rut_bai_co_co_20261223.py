"""Mọi lệnh kiểm rút bài trong hướng dẫn phải mang cờ `--pmids`/`--pmid` — vá 23/12/2026.

`check_citation_retraction.py` bắt buộc cờ này; viết `… .py <PMIDs>` thì argparse thoát mã 2 và KHÔNG tra bài nào. Lượt lịch
tuần chạy không người nên lỗi đó biến bước kiểm rút bài thành «chưa kiểm» cho cả gói.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
VUNG = (".claude/agents", "sync/skills", "sync/scheduled-tasks")
# Đối số đứng ngay sau tên công cụ (cho phép xuống dòng) mà là mã bài, không phải cờ.
THIEU_CO = re.compile(r"check_citation_retraction\.py\s+(?:<[^\W\d_]|\d{6,})")
CO_CO = re.compile(r"check_citation_retraction\.py\s+--pmids?\b")


def cho_thieu_co(van_ban: str) -> list[int]:
    """Số dòng của từng lệnh thiếu cờ."""
    return [van_ban.count("\n", 0, m.start()) + 1 for m in THIEU_CO.finditer(van_ban)]


def test_moi_huong_dan_deu_mang_co():
    loi, dem = [], 0
    for vung in VUNG:
        for tep in sorted((GOC / vung).rglob("*.md")):
            van_ban = tep.read_text(encoding="utf-8")
            dem += len(CO_CO.findall(van_ban))
            loi += [f"{tep.relative_to(GOC).as_posix()}:{d}" for d in cho_thieu_co(van_ban)]
    assert dem >= 2, "không thấy lệnh kiểm rút bài nào — phép quét đã mù"
    assert not loi, f"lệnh kiểm rút bài thiếu --pmids: {loi}"


def test_goi_duyet_tuan_goi_dung_lenh():
    van_ban = (GOC / "sync/scheduled-tasks/goi-duyet-tuan-ebm/SKILL.md").read_text(encoding="utf-8")
    assert CO_CO.search(van_ban)


@pytest.mark.parametrize("van_ban, so", [
    ("python x/check_citation_retraction.py <PMIDs>", 1),
    ("python x/check_citation_retraction.py\n     30267080", 1),
    ("python x/check_citation_retraction.py --pmids <PMIDs>", 0),
    ("python x/check_citation_retraction.py\n     --pmid <PMID…>", 0),
    ("`check_citation_retraction.py` là công cụ kiểm", 0),
])
def test_phep_quet(van_ban, so):
    assert len(cho_thieu_co(van_ban)) == so
