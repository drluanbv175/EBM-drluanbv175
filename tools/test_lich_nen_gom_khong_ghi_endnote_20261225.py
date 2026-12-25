# -*- coding: utf-8 -*-
"""Lượt lịch KHÔNG ghi EndNote (BH173): mọi lệnh gom toàn văn mà lượt lịch được phép gõ phải mang `--khong-endnote`.

25/12/2026: `gom_toan_van_dashboard.py --unpaywall` gắn PDF mới vào EndNote khi thư viện đang mở. Bước 4b của gói tuần gõ đúng lệnh đó
không có cờ. Bác sĩ duyệt nguyên văn: «Thêm cho lịch tuần». Đọc tệp thật trong `sync/`, không chạm máy, không chạm EndNote.
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CO = "--khong-endnote"
KHAI = json.loads((REPO / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))
SKILL_TUAN = REPO / "sync" / "scheduled-tasks" / "goi-duyet-tuan-ebm" / "SKILL.md"

_sp = importlib.util.spec_from_file_location("_quyen_1225", REPO / "tools" / "quyen_lich_nen.py")
Q = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(Q)


def _la_gom(lenh: str) -> bool:
    return "gom_toan_van_dashboard.py" in lenh


def test_quyen_khai_khong_con_lenh_gom_ghi_endnote():
    """Quyền khai không cờ là cho phép lượt lịch ghi EndNote, dù SKILL.md nói gì."""
    gom = [(tv, ln) for tv, k in KHAI["tac_vu"].items() for ln in [*k.get("lenh", []), *k.get("lenh_thu", [])] if _la_gom(ln)]
    assert any(tv == "goi-duyet-tuan-ebm" for tv, _ in gom), "gói tuần mất quyền gom toàn văn ⇒ lượt bị cắt ngang ở bước 4b"
    thieu = [x for x in gom if CO not in x[1].split()]
    assert not thieu, f"lệnh gom của lượt lịch thiếu {CO}: {thieu}"


def test_skill_moi_tac_vu_lich_go_lenh_gom_co_co():
    thieu, thay = [], 0
    for tep in sorted((REPO / "sync" / "scheduled-tasks").glob("*/SKILL.md")):
        for ln in re.findall(r"`([^`\n]*gom_toan_van_dashboard\.py[^`\n]*)`", tep.read_text(encoding="utf-8")):
            thay += 1
            if CO not in ln.split():
                thieu.append((tep.parent.name, ln))
    assert thay, "không SKILL nào gõ lệnh gom — phép thử này không còn đo gì"
    assert not thieu, thieu


def test_lenh_trong_skill_tuan_duoc_quyen_khai_phu():
    """SKILL và quyền phải đổi CÙNG LÚC: lệch một chữ là lượt lịch bị cắt ngang mà vẫn báo «succeeded»."""
    gom = [ln for ln in Q.lenh_trong_skill(SKILL_TUAN.read_text(encoding="utf-8")) if _la_gom(ln)]
    assert gom
    for ln in gom:
        assert Q.duoc_phu(ln, KHAI["tac_vu"]["goi-duyet-tuan-ebm"]["lenh"]), f"quyền khai không phủ: {ln}"
