#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BH198 — mở chữ viết tắt sai nghĩa, mở dở hoặc lặp cụm phải bị bắt; câu lành phải im."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kiem_viet_tat_da_nghia as k  # noqa: E402

# Nguyên văn các câu đã ghi vào dashboard chiều 23/12/2026 (bản sao lưu trước khi sửa).
CAU_HONG = [
    ("V1", "tăng kali máu XẢY viêm khớp dạng thấp NHIỀU HƠN với nhóm thuốc mới"),
    ("V1", "phân loại nguyên nhân · mức lọc cầu thận · albumin niệu (hệ đánh giá lão khoa toàn diện) là NỀN cho mọi quyết định"),
    ("V1", "Bản thân hệ phân loại đánh giá lão khoa toàn diện là một HỆ PHÂN LOẠI CHÍNH THỨC"),
    ("V1", "đánh giá lão khoa toàn diện của KDIGO 2024"),
    ("V1", "Hẹp van hai lá: xơ cứng rải rác mức vừa trên siêu âm"),
    ("V1", "Thay van qua ống thông cho viêm cột sống dính khớp nặng"),
    ("V1", "Chấm thuốc chống trầm cảm ba vòng 80% lên sùi mào gà"),
    ("V1", "Khoảng tin cậy tuyệt đối với thai kỳ"),
    ("V1", "Định nghĩa tiểu không tự chủ theo corticoid hít năm 2002"),
    ("V1", "Tiêm huyết áp nội khớp gối không hơn giả dược"),
    ("V2", "Suy tim phân suất tống máu giảm phân suất tống máu ≤40%, NYHA II–IV"),
    ("V2", "GRADE: khuyến cáo có điều kiện (khuyến cáo có điều kiện), chứng cứ chắc chắn thấp"),
    ("V2", "loại khuyến cáo và mức chứng cứ loại khuyến cáo và mức chứng cứ"),
    ("V2", "giảm biến cố biến cố tim mạch nặng"),
    ("V3", "khuyến cáo 5a, mức chứng cứ/GoR 2a/B"),
    ("V3", "na · apply · hướng dẫn-strong-rec"),
]
CAU_LANH = [
    "Viêm khớp dạng thấp làm tăng nguy cơ tim mạch; thuốc cho viêm khớp dạng thấp ở người suy thận",
    "Người cao tuổi suy yếu: đánh giá lão khoa toàn diện trước khi quyết định lọc máu",
    "Đa xơ cứng: xơ cứng rải rác thể tái phát – thuyên giảm",
    "Viêm cột sống dính khớp có hở van động mạch chủ",
    "suy tim phân suất tống máu giảm (phân suất tống máu ≤ 40% + NYHA III/IV)",
    "không kém về biến cố tim mạch (biến cố tim mạch nặng HR 0,93)",
    "Rối loạn khí sắc: hưng cảm, hưng cảm nhẹ và trầm cảm",
    "loại khuyến cáo 1, mức chứng cứ A; khoảng tin cậy 95%: 0,70–0,86",
    "Tiêm siRNA hạ huyết áp 6 tháng một lần",
    "10 mg sau 6 giờ 10 mg sau 6 giờ",
    "hen dùng corticoid hít; tiểu không tự chủ là vấn đề khác",
]


@pytest.mark.parametrize("ma,cau", CAU_HONG)
def test_cau_hong_bi_bat(ma, cau):
    assert ma in {x[0] for x in k.soi(cau)}, cau


@pytest.mark.parametrize("cau", CAU_LANH)
def test_cau_lanh_im(cau):
    assert k.soi(cau) == [], cau


def test_soat_ca_ngoai_items_va_bo_danh_muc():
    data = {"summary": {"doNow": ["Ô phân loại albumin niệu (hệ đánh giá lão khoa toàn diện của KDIGO)"]},
            "etd": {"recommendation": "mức chứng cứ/GoR 2a"},
            "items": [{"id": "ITEM-01", "references": ["mức chứng cứ/GoR"], "pico": {"P": "suy tim phân suất tống máu giảm phân suất tống máu <50%"}}]}
    kq = k.kiem(data)
    assert {(m, muc, d) for m, muc, d, *_ in kq} == {
        ("V1", "chung", "summary.doNow"), ("V3", "chung", "etd.recommendation"), ("V2", "ITEM-01", "pico.P")}


def _bang(tam: Path, ten: str, chu: str) -> Path:
    p = tam / f"WebDashboard_EBM_{ten}.html"
    d = {"meta": {"title": "Thử"}, "summary": {"conclusion": "x"}, "items": [{"id": "ITEM-01", "title": chu}]}
    p.write_text("<script>const DATA = %s;</script>" % json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return p


def test_ma_thoat_va_ban_hien_hanh(tmp_path, capsys):
    _bang(tmp_path, "A_20260101", CAU_HONG[0][1])           # bản cũ còn lỗi, đã có bản mới ⇒ không tính
    _bang(tmp_path, "A_20260201", "Câu lành")
    assert k.main(["--tat-ca", str(tmp_path)]) == 0
    p = _bang(tmp_path, "B_20260201", CAU_HONG[0][1])
    assert k.main([str(p)]) == 3 and "V1 ITEM-01 · title" in capsys.readouterr().out


def test_khong_doc_duoc_khong_phai_dat(tmp_path, capsys):
    p = tmp_path / "WebDashboard_EBM_Hong_20260101.html"
    p.write_text("<html></html>", encoding="utf-8")
    assert k.main([str(p)]) == 2 and "KHÔNG ĐO ĐƯỢC" in capsys.readouterr().out
    assert k.main([]) == 2
