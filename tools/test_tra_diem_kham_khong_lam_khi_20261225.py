#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Thẻ viết «không làm khi …» là câu trả lời cho câu hỏi chống chỉ định (25/12/2026). Ngoại tuyến, thẻ giả, không PII.

Ca thật ngay sau khi nạp chủ đề đo chức năng hô hấp: hỏi «test methacholin chống chỉ định», sổ có đúng thẻ «Test methacholin: không làm khi FEV1
dưới 60% …» mà công cụ in «SỔ CHƯA CÓ THẺ TRẢ LỜI ĐÚNG ĐIỀU ĐANG HỎI (an toàn, chống chỉ định)» và gắn nhãn «khác ý» cho chính thẻ đó."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import tra_diem_kham as tdk  # noqa: E402
import y_dinh_diem_kham as yd  # noqa: E402
from test_y_dinh_diem_kham_20261223 import DEM, the  # noqa: E402

BANG = "Đo chức năng hô hấp ở phòng khám — đo cho ai, đọc kết quả ra sao"
CAM = the(BANG, "Test methacholin: không làm khi FEV1 dưới 60% dự đoán hoặc dưới 1,5 lít, đang khò khè, hoặc có thai", "Xem FEV1 gần nhất trước khi gửi.")
KHAC = the(BANG, "Test methacholin: nơi làm báo kết quả bằng PD20, không phải PC20", "Ghi rõ đơn vị trên phiếu.")


class TestKhongLamKhi(unittest.TestCase):
    def test_the_khong_lam_khi_tra_loi_cau_hoi_chong_chi_dinh(self):
        ket, _ = tdk.tra_chi_tiet("test methacholin chống chỉ định", DEM + [KHAC, CAM])
        self.assertEqual(ket[0]["id"], CAM["id"])
        self.assertTrue(ket[0].get("_dung_y", True), "thẻ nêu khi nào không được làm phải được coi là đúng ý")
        self.assertNotIn("CHƯA CÓ THẺ TRẢ LỜI ĐÚNG", " ".join(tdk.dong_chua_dung_y("test methacholin chống chỉ định", ket)))

    def test_the_khong_neu_dieu_cam_thi_khong_duoc_coi_la_dung_y(self):
        ket, _ = tdk.tra_chi_tiet("test methacholin chống chỉ định", DEM + [KHAC])
        self.assertFalse(any(x.get("_dung_y", True) for x in ket), "thẻ chỉ cùng tên test, không nêu khi nào không làm")

    def test_ranh_gioi_cua_mau(self):
        mau = yd._RE_Y_THE["tranh"]
        for co in ("không làm khi có thai", "không làm BIA khi mang máy tạo nhịp", "Không nên làm khi đang khò khè"):
            self.assertTrue(mau.search(co), co)
        for khong in ("không làm khi không có cờ đỏ", "không làm thường quy; đo khi nghi bệnh phổi", "không làm giảm tử vong", "làm khi có triệu chứng"):
            self.assertFalse(mau.search(khong), khong)


if __name__ == "__main__":
    unittest.main()
