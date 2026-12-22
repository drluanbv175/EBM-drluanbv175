#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lệnh tiếng Việt không được trỏ vào skill của plugin đã gỡ (13/12/2026) — ngoại tuyến, chạy được trên bản sao trần.

Bối cảnh: gỡ academic-research-skills · openmed-skills · medsci-project (bác sĩ: «Đồng ý bỏ cả ba và xoá sạch để giải
phóng dung lượng») lộ ra 9 lệnh `/…` trong `sync/commands-vi/` gọi skill của medsci (`check-reporting`, `find-journal`,
`revise`, `polish-language`, `make-figures`, `clean-data`, `generate-codebook`, `humanize`, `self-review`) — gõ ra là
«không tìm thấy skill». Thêm 2 lệnh treo từ đợt gỡ aipoch 24/10/2026 (`prospero-registration-helper`,
`table-1-generator`) chưa ai bắt suốt 7 tuần: `sinh_lenh_viet.py` chỉ kiểm đích LÚC SINH, trên catalog thô của máy, nên
lệnh đã sinh từ trước cứ nằm đó khi plugin biến mất.

Chốt (đọc tệp đã track, không cần catalog thô của máy):
1. Mọi `dich` khác rỗng trong `lenh_viet.json` phân giải được về agent ở `.claude/agents/`, skill nguồn ở `sync/skills/`,
   hoặc skill của plugin router đang khai (`plugin-catalog.json` — dựng từ `PLUGIN_IDS`).
2. Mỗi lệnh có trong bảng thì tệp `sync/commands-vi/<tên>.md` khớp TỪNG BYTE bản `sinh_lenh_viet.sinh_noi_dung` sinh ra —
   bảng là nguồn duy nhất; sửa tay tệp lệnh (như `ve-hinh-bai-bao` trước 13/12) sẽ bị lần sinh sau ghi đè âm thầm.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import sinh_lenh_viet as SLV  # noqa: E402

BANG = json.loads((HERE / "lenh_viet.json").read_text(encoding="utf-8"))
LENH = {ten: v for ten, v in BANG.items() if not ten.startswith("_")}


def _dich_hop_le() -> set[str]:
    agent = {p.stem for p in (REPO / ".claude/agents").glob("*.md") if not p.stem.startswith("_")}
    skill_nguon = {p.name for p in (REPO / "sync/skills").iterdir() if p.is_dir()}
    catalog = json.loads(
        (REPO / "sync/skills/plugin-router-chatgpt/references/plugin-catalog.json").read_text(encoding="utf-8"))
    skill_plugin = {s["name"] for s in catalog["skills"]}
    return agent | skill_nguon | skill_plugin


def test_moi_dich_phan_giai_duoc_tu_repo():
    hop_le = _dich_hop_le()
    treo = sorted(f"{ten} → {v['dich']}" for ten, v in LENH.items() if v.get("dich") and v["dich"] not in hop_le)
    assert not treo, f"lệnh tiếng Việt trỏ vào đích không còn trong hệ (plugin đã gỡ?): {treo}"


def test_skill_cua_plugin_da_go_khong_con_la_dich():
    """Ca thật 13/12: chín đích của medsci + hai đích của aipoch; 22/12: đích của humanizer và meta-pipe."""
    da_go = {"check-reporting", "find-journal", "revise", "polish-language", "make-figures", "clean-data",
             "generate-codebook", "humanize", "self-review", "prospero-registration-helper", "table-1-generator",
             "humanizer", "ma-end-to-end", "brainstorm-topic", "ma-screening-quality", "ma-publication-quality"}
    quay_lai = sorted(ten for ten, v in LENH.items() if v.get("dich") in da_go)
    assert not quay_lai, quay_lai


def test_tep_lenh_khop_bang_nguon_tung_byte():
    lech = []
    for ten, v in LENH.items():
        tep = REPO / "sync/commands-vi" / f"{ten}.md"
        assert tep.is_file(), f"thiếu {tep.relative_to(REPO).as_posix()} — chạy tools/vietnamize/sinh_lenh_viet.py"
        if tep.read_text(encoding="utf-8") != SLV.sinh_noi_dung(v["mo_ta"], v["than"]):
            lech.append(ten)
    assert not lech, f"tệp lệnh lệch bảng lenh_viet.json (sửa ở bảng rồi sinh lại): {lech}"
