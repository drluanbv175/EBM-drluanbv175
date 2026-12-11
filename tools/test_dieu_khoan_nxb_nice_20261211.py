#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Điều khoản NXB đọc 11/12/2026 — NICE (National Institute for Health and Care Excellence).

Sổ nợ nguồn chính thức (hạn 20/12/2026) còn NICE NG56 ở 5 bản «Người cao tuổi đa bệnh». Trước bản vá, nice.org.uk là «chưa kiểm»
⇒ `lan_doc` trả làn trình duyệt và Claude được mở trang sau khi khai điều khoản. Trang «Use of our content internationally» ghi
NICE không cho dùng nội dung huấn luyện AI, cấm scraping; dùng ngoài Anh (trừ nghiên cứu, học tập cá nhân) cần giấy phép ⇒ «cấm».

Khoá:
  • miền nice.org.uk (kể cả cks.nice.org.uk) nhận đúng khoá NICE; miền tương tự (notnice.org.uk) KHÔNG bị nuốt;
  • mục đủ trường theo khuôn, trích ≤ 15 từ, ghi «cam», không tiền tố DOI;
  • doctrine §2septies nêu tên NICE — bắt được khi mất tên;
  • `doc_nguon_chinh_thuc.lan_doc` trả làn BÁC SĨ cho NG56 khi chưa có uỷ quyền; `nap-trinh-duyet` từ chối.
Ngoại tuyến.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
DOCTRINE = TOOLS.parent / ".claude" / "agents" / "_CONNECTOR-CHUNG-CU.md"


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


DTV = _nap("_dtv_nice_20261211", "doc_toan_van_co_nguoi.py")
D = _nap("_dnct_nice_20261211", "doc_nguon_chinh_thuc.py")

NICE = "NICE (National Institute for Health and Care Excellence)"
NG56 = "https://www.nice.org.uk/guidance/ng56"


@pytest.mark.parametrize("url, khoa", [
    (NG56, NICE),
    ("https://nice.org.uk/guidance/ng56/chapter/Recommendations", NICE),
    ("https://cks.nice.org.uk/topics/multimorbidity/", NICE),
    ("https://notnice.org.uk/x", None)])            # ranh giới dấu chấm: không nuốt miền tương tự
def test_mien_nhan_dung_khoa(url, khoa) -> None:
    assert DTV.nxb_cua(url=url)[0] == khoa, url


def test_muc_moi_du_truong_va_trich_ngan() -> None:
    d = DTV.DIEU_KHOAN_NXB[NICE]
    assert d["ket_luan"] == "cam" and d["doi"] == () and d["mien"] == ("nice.org.uk",)
    assert d["nguon"].startswith("https://www.nice.org.uk/") and d["doc_luc"] == "2026-12-11"
    assert d.get("duong_hop_le") and d.get("loai_nguon")
    assert 0 < len(d["trich"].split()) <= 15, "trích nguyên văn tối đa 15 từ"


def test_doctrine_khop_bang_va_bat_duoc_khi_mat_ten() -> None:
    van_ban = DOCTRINE.read_text(encoding="utf-8")
    assert DTV.lech_doctrine(van_ban) == []
    i = van_ban.find("## 2septies. ")
    j = van_ban.find("\n## ", i + 5)
    muc_khong_nice = van_ban[i:j].replace("NICE", "N.I.C.E")
    assert any(NICE in x for x in DTV.lech_doctrine(van_ban[:i] + muc_khong_nice + van_ban[j:]))


def _khong_uq(_ten):
    return None


def test_lan_doc_ng56_la_bac_si_va_nap_trinh_duyet_tu_choi(tmp_path) -> None:
    r = D.lan_doc(NG56, "", uy_quyen_fn=_khong_uq)
    assert (r["lan"], r["can_dieu_khoan"]) == ("bac_si", False), r
    ma, tb = D.nap_trinh_duyet(tmp_path, NG56, "Multimorbidity", 5000, "a" * 64, ghi=True, dieu_khoan="x" * 20,
                               lan_fn=lambda u, d: D.lan_doc(u, d, uy_quyen_fn=_khong_uq))
    assert ma == 1 and "từ chối" in tb
    assert not list(tmp_path.rglob("*.json")), "không được ghi bằng chứng khi làn là bác sĩ"
