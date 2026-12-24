#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Câu hỏi khởi trị phải ra thẻ khởi trị (25/12/2026). Ngoại tuyến, thẻ giả theo tiêu đề thật, không PII.

Ca thật: sau khi nạp nối tiếp 120 chủ đề, câu «COPD điều trị khởi đầu» ra thẻ CPAP, thẻ cai thuốc lá và thẻ dupilumab mà không báo gì. Thẻ trả lời nó có trong sổ
nhưng tiêu đề viết «theo nhóm ABE — GOLD 2027», không có chữ COPD; và «khởi đầu» chưa được hiểu là hỏi thuốc đầu tay."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import tra_diem_kham as tdk  # noqa: E402
import y_dinh_diem_kham as yd  # noqa: E402
from test_tra_diem_kham_ten_khac_20261224 import DEM, the  # noqa: E402

COPD = "COPD ngoại trú: chẩn đoán, chọn thuốc duy trì và phòng đợt cấp theo GOLD 2027 và các thử nghiệm chính"
KEM = "COPD: tiếp cận chẩn đoán, điều trị và bệnh kèm"
DK = "Động kinh ở người lớn khám ngoại trú"
KHO = [c for c in DEM if "COPD" not in c["topic"]] + [
    the("ABE", COPD, "Điều trị khởi đầu theo nhóm ABE — GOLD 2027 đổi nhóm A sang một LAMA", "Nhóm A: một LAMA. Nhóm B và E: LABA+LAMA, một bình hít nếu được."),
    the("XEP", COPD, "Xếp nhóm A, B, E: từ 1 đợt cấp trung bình hoặc nặng là nhóm E (GOLD 2026, 2027)", "Chấm mMRC hoặc CAAT và đếm đợt cấp 12 tháng qua."),
    the("NHOM_E", COPD, "GOLD 2027: ≥1 đợt cấp trung bình/nặng trong năm trước đã là nguy cơ cao (nhóm E) — khởi trị LABA+LAMA", "", "consider"),
    the("CPAP", KEM, "CPAP ở người chồng lấp COPD và ngưng thở khi ngủ — nhóm được điều trị không còn nguy cơ vượt trội"),
    the("THUOC_LA", KEM, "Cai thuốc lá ở người COPD: thuốc + tư vấn cường độ cao tăng tỷ lệ bỏ thuốc 2,5 lần"),
    the("DUPI", KEM, "Dupilumab cho COPD có viêm týp 2 (gộp BOREAS và NOTUS)", "", "consider"),
    the("CHEN_BETA", KEM, "KHÔNG khởi trị chẹn beta ở người COPD chưa có chỉ định tim mạch (BLOCK-COPD)", "", "notyet"),
    the("DK_1", DK, "Thuốc đầu tay cho động kinh cục bộ: lamotrigin hoặc levetiracetam", "", "consider"),
    the("DK_THAI", DK, "Phụ nữ dùng thuốc chống động kinh cảm ứng men: chọn vòng tránh thai"),
]


def tra(q: str, kho: list[dict] | None = None) -> list[dict]:
    return tdk.tra_chi_tiet(q, KHO if kho is None else kho)[0]


def dau(q: str) -> str:
    return (tra(q) or [{"id": ""}])[0]["id"]


class KhoiTri(unittest.TestCase):
    def test_cau_khoi_tri_copd_ra_the_khoi_tri_truoc(self) -> None:
        for q in ("COPD điều trị khởi đầu", "khởi trị COPD", "COPD điều trị ban đầu"):
            with self.subTest(q=q):
                self.assertEqual("ABE", dau(q))
                self.assertTrue(tra(q)[0]["_dung_y"])

    def test_cau_go_khong_dau_cung_ra_the_khoi_tri(self) -> None:
        for q in ("copd dieu tri khoi dau", "copd dieu tri ban dau"):
            with self.subTest(q=q):
                self.assertEqual("ABE", dau(q))

    def test_hoi_theo_nhom_ra_the_viet_cho_nhom(self) -> None:
        self.assertEqual("NHOM_E", dau("COPD nhóm E dùng thuốc gì"))
        self.assertEqual("XEP", dau("xếp nhóm COPD"))

    def test_the_khong_khoi_tri_khong_duoc_coi_la_the_khoi_tri(self) -> None:
        for q in ("khởi trị COPD", "COPD điều trị khởi đầu", "COPD mới chẩn đoán dùng thuốc gì"):
            with self.subTest(q=q):
                self.assertNotIn("CHEN_BETA", [c["id"] for c in tra(q)])

    def test_benh_khac_cung_huong_loi(self) -> None:
        self.assertEqual("DK_1", dau("động kinh khởi trị"))

    def test_the_canh_ben_van_giu_cau_cua_no(self) -> None:
        for q, ma in (("cai thuốc lá COPD", "THUOC_LA"), ("COPD ngưng thở khi ngủ CPAP", "CPAP"), ("dupilumab COPD", "DUPI")):
            with self.subTest(q=q):
                self.assertEqual(ma, dau(q))


class DieuTriBanDau(unittest.TestCase):
    def test_chi_doi_khi_noi_ve_dieu_tri(self) -> None:
        self.assertEqual(yd.tach("suy tim điều trị khởi đầu"), yd.tach("suy tim điều trị ban đầu"))
        for x in ("suy tim ở tuyến ban đầu", "tín hiệu ban đầu của tiotropium", "chăm sóc ban đầu", "điều trị ban đầu ở tuyến ban đầu"):
            with self.subTest(x=x):
                self.assertIn("ban", [a for a, _ in yd.tach(x)])


class TenBenhCuaGold(unittest.TestCase):
    def test_chi_them_khi_tieu_de_thieu_ten_benh(self) -> None:
        for x in ("GOLD 2027: tìm ca chủ đích", "Điều trị theo nhóm ABE", "Xếp nhóm A, B, E"):
            self.assertEqual("COPD " + x, yd.them_ten_benh(x))
        for x in ("GOLD 2027 — COPD: dùng LABA+LAMA", "Bệnh phổi tắc nghẽn mạn tính theo GOLD 2027", "Điểm Gold trong bệnh thận", "Nhóm A streptococcus"):
            self.assertEqual(x, yd.them_ten_benh(x))


if __name__ == "__main__":
    unittest.main()
