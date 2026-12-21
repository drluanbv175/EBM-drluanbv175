# -*- coding: utf-8 -*-
"""Hòm việc gọn (21/12/2026, D1 + C1): gộp dòng EndNote chờ vào nhóm; dòng xung đột vault kèm thao tác người."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("_tdx_gon", GOC / "tools" / "tu_de_xuat_viec.py")
tdx = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = tdx
spec.loader.exec_module(tdx)


def test_mot_nhom_giu_dong_cu_co_ten_trong_lenh():
    ra = tdx.dong_cho_vao_nhom([{"ten": "EBM · A", "rec": [1, 2]}])
    assert len(ra) == 1 and ra[0][1] == "🛎" and "2 bản ghi" in ra[0][2] and '"EBM · A"' in ra[0][3]


def test_nhieu_nhom_gop_thanh_mot_dong():
    cho = [{"ten": f"EBM · Nhóm {i} " + "x" * 50, "rec": [i]} for i in range(5)]
    ra = tdx.dong_cho_vao_nhom(cho)
    assert len(ra) == 1
    assert "5 bản ghi EndNote chờ đưa vào 5 nhóm" in ra[0][2] and "+2 nhóm" in ra[0][2]
    assert ra[0][3] == "python3 tools/nap_endnote_chu_de.py --cho-vao-nhom"


def test_rong_khong_co_dong():
    assert tdx.dong_cho_vao_nhom([]) == [] and tdx.dong_cho_vao_nhom([{"rec": [1]}]) == []


def test_xung_dot_workspace_noi_ro_vo_hai_va_thung_rac():
    xd = [{"rel": ".obsidian/workspace-PC-2.json", "goc": ".obsidian/workspace.json"},
          {"rel": ".obsidian/workspace-PC.json", "goc": ".obsidian/workspace.json"}]
    uu, ai, viec, _lenh = tdx.dong_xung_dot_vault(xd)
    assert ai == "👤" and "bố cục tab" in viec and "Thùng rác" in viec


def test_xung_dot_ghi_chu_doi_so_noi_dung():
    xd = [{"rel": "03 Chủ đề/A-PC.md", "goc": "03 Chủ đề/A.md"}]
    viec = tdx.dong_xung_dot_vault(xd)[2]
    assert "so nội dung" in viec and "bố cục tab" not in viec


def test_dong_xung_dot_qua_duoc_tru_thao_tac_nguoi_cua_ntd():
    """Tiêu chí THẬT của NTD-00 (không chép lại mẫu): dòng mới phải đạt «thao tác cần người» ⇒ hết dòng 🤖 «hoàn thiện gói»."""
    nt = importlib.util.spec_from_file_location("_ntd_gon", GOC / "tools" / "nguyen_tac_duyet.py")
    m = importlib.util.module_from_spec(nt)
    sys.modules[nt.name] = m
    nt.loader.exec_module(m)
    _uu, _ai, viec, lenh = tdx.dong_xung_dot_vault([{"rel": ".obsidian/workspace-PC.json", "goc": ".obsidian/workspace.json"}])
    ket, _cc = m.TIEU_CHI["thao_tac_nguoi"][1]({"viec": viec, "lenh": lenh, "goi": {}})
    assert ket == "đạt", (ket, _cc)
