# -*- coding: utf-8 -*-
"""Cấu hình làn Chrome cho miền AJKD (Am J Kidney Dis, nền Elsevier của NKF) đo thật 10/12/2026 — `tools/lan_chrome/cau_hinh.json`.

Đo thật 10/12/2026 trên Chrome macOS của bác sĩ (phiên uỷ quyền 20261210-131744): www.ajkd.org (PMID 39855535, SONG-CKD — luận
cứ G0 của đề tài BTM) chưa có cấu hình ⇒ `toan-van` báo «chưa có cấu hình ĐÃ KIỂM»; trang ghi «Access provided by Tufts
University», `article` dài 44.580 ký tự, không có «Article preview», meta citation_pdf_url trỏ /article/<PII>/pdf. Chạy thử bằng
`--cau-hinh` chép đúng khuôn `elsevier_hoi` (article · min 12000 · PDF meta · khoá «Article preview») thì cổng nội dung của
`nhan` nhận, lưu HTML + PDF nhúng. Miền nhà xuất bản đã khai sẵn ở `doc_toan_van_co_nguoi.py` (`--kiem` trả «được — Elsevier,
www.ajkd.org») — test này chỉ chốt phần CẤU HÌNH TRANG.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import lan_chrome as L  # noqa: E402

CAU_HINH = json.loads((REPO / "tools" / "lan_chrome" / "cau_hinh.json").read_text(encoding="utf-8"))


def test_khuon_hop_le_va_ajkd_vao_elsevier_hoi():
    assert L.kiem_cau_hinh(CAU_HINH) == []
    assert L.tim_nxb("www.ajkd.org", CAU_HINH)[0] == "elsevier_hoi"
    assert L.tim_nxb("WWW.AJKD.ORG", CAU_HINH)[0] == "elsevier_hoi"  # khớp không phân biệt hoa thường


def test_mien_gia_mao_khong_nhan_cau_hinh():
    for host in ("notajkd.org", "www.ajkd.org.evil.com", "ajkd.org.evil.com", "evilajkd.org"):  # khớp ĐÚNG tên miền
        assert L.tim_nxb(host, CAU_HINH) == (None, None), host


def test_dien_cau_hinh_ajkd_dung_khuon_elsevier_hoi():
    url = "https://www.ajkd.org/article/S0272-6386(25)00039-3/fulltext"
    o = L.dien_cau_hinh(CAU_HINH["nxb"]["elsevier_hoi"], url, "10.1053/j.ajkd.2024.10.013", CAU_HINH["dau_khong_quyen_url"])
    assert o["chon"] == "article" and o["min"] == 12000 and o["pdf"] == "meta"
    assert o["khoaTrang"] == "Article preview"


def test_moc_kiem_ghi_pmid_do_that():
    moc = CAU_HINH["nxb"]["elsevier_hoi"]["kiem_lan_cuoi"]
    assert "39855535" in moc and "www.ajkd.org" in moc
