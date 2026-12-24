#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ba thẻ đã duyệt mà câu hỏi thường gặp không tới được (24/12/2026). Ngoại tuyến, thẻ giả theo tiêu đề thật, không PII.

Ca thật, đo trên sổ thật ngay sau khi nạp mười chủ đề mới: «men gan cao» ra thẻ statin rồi thẻ thuốc lao, thẻ «tìm nguyên nhân» không hiện; «dị ứng penicillin
dùng cephalosporin được không» và «dị ứng paracetamol» bị báo «sổ không có» trong khi thẻ nằm sẵn trong sổ."""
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

GAN = "Men gan tăng, viêm gan C, xơ gan ở người lớn khám ngoại trú"
DU = "Dị ứng thuốc ở người lớn khám ngoại trú"
KHO = DEM + [
    the("TIM_NN", GAN, "Men gan bất thường lần đầu: làm luôn bộ tìm nguyên nhân, bất kể mức tăng và thời gian tăng"),
    the("MUC_TANG", GAN, "Mức tăng men gan không nói lên bệnh nặng hay nhẹ: đọc theo loại xét nghiệm và bối cảnh"),
    the("STATIN", GAN, "Statin: đo men gan một lần trước khi dùng, không đo định kỳ, kể cả ở người có bệnh gan còn bù"),
    the("THUOC_LAO", GAN, "Thuốc lao: dặn triệu chứng viêm gan cho mọi người, đo men gan nền và định kỳ ở nhóm nguy cơ cao"),
    the("PEN_NHAN", DU, "Chủ động xem lại mọi nhãn «dị ứng penicillin», vì đa số không còn hoặc chưa từng dị ứng"),
    the("PEN_THAI", DU, "Thai phụ mang nhãn dị ứng penicillin nguy cơ thấp: nên được đánh giá trong thai kỳ", "", "consider"),
    the("CHEO", DU, "Dị ứng amoxicillin hoặc ampicillin: chọn beta-lactam thay thế theo bảng phản ứng chéo của Bộ Y tế 2026"),
    the("KHANG_VIEM", DU, "Phản ứng với thuốc kháng viêm không steroid: phân loại phản ứng chéo hay chỉ một thuốc trước khi chọn thuốc thay", "", "consider"),
    the("ASPIRIN_DP", "Dự phòng tiên phát", "Người đang uống aspirin dự phòng tiên phát: rà lại chỉ định, từ khoảng 75 tuổi nên bàn ngừng", "", "consider"),
    the("DENGUE", "Sốt nhiệt đới", "Chưa loại trừ Dengue thì hạ sốt bằng paracetamol đơn chất, không dùng ibuprofen, diclofenac hay aspirin"),
    the("PARA", DU, "Người quá mẫn chéo thuốc giảm đau tại Việt Nam: đừng mặc định paracetamol là an toàn", "", "consider"),
]


def tra(q: str, kho: list[dict] | None = None) -> list[str]:
    return [x["id"] for x in tdk.tra_chi_tiet(q, KHO if kho is None else kho)[0]]


class MenGanCao(unittest.TestCase):
    def test_hoi_men_gan_cao_thi_the_tim_nguyen_nhan_dung_dau(self) -> None:
        for q in ("men gan cao", "men gan cao phải làm gì", "tăng men gan", "men gan cao nguyên nhân"):
            with self.subTest(q=q):
                self.assertEqual("TIM_NN", (tra(q) or [""])[0])

    def test_khong_trieu_chung_hay_khong_ro_nguyen_nhan_van_toi_the_tim_nguyen_nhan(self) -> None:
        for q in ("men gan cao không triệu chứng", "tăng men gan không rõ nguyên nhân"):
            with self.subTest(q=q):
                self.assertEqual("TIM_NN", (tra(q) or [""])[0])      # trước khi sửa: thẻ thuốc lao đứng đầu, hoặc không có thẻ nào

    def test_hoi_dich_danh_thuoc_thi_the_cua_thuoc_do_van_dung_dau(self) -> None:
        self.assertEqual("STATIN", tra("men gan tăng khi dùng statin")[0])
        self.assertEqual("THUOC_LAO", tra("men gan tăng khi uống thuốc lao")[0])

    def test_dong_khop_theo_chi_in_chu_nguoi_hoi_go(self) -> None:
        the_dau = tdk.tra_chi_tiet("men gan cao", KHO)[0][0]
        self.assertNotIn("tăng", the_dau["_khop"])


class DiUngThuoc(unittest.TestCase):
    def test_di_ung_penicillin_hoi_cephalosporin_ra_bang_phan_ung_cheo(self) -> None:
        self.assertEqual("CHEO", (tra("dị ứng penicillin dùng cephalosporin được không") or [""])[0])

    def test_di_ung_penicillin_van_de_the_xem_lai_nhan_dung_dau(self) -> None:
        ra = tra("dị ứng penicillin")
        self.assertEqual("PEN_NHAN", ra[0])
        self.assertIn("CHEO", ra)

    def test_di_ung_paracetamol_ra_the_qua_man_cheo(self) -> None:
        for q in ("dị ứng paracetamol", "dị ứng paracetamol dùng thuốc gì"):
            with self.subTest(q=q):
                self.assertEqual("PARA", (tra(q) or [""])[0])

    def test_di_ung_aspirin_ibuprofen_diclofenac_ra_the_phan_loai_phan_ung(self) -> None:
        for q in ("dị ứng aspirin", "dị ứng ibuprofen dùng gì thay", "dị ứng diclofenac", "dị ứng NSAID"):
            with self.subTest(q=q):
                self.assertEqual("KHANG_VIEM", (tra(q) or [""])[0])

    def test_hoi_cach_dung_thuoc_thi_the_di_ung_khong_chen_len_dau(self) -> None:
        self.assertEqual("ASPIRIN_DP", tra("aspirin dự phòng tiên phát")[0])
        self.assertEqual("DENGUE", tra("ibuprofen sốt Dengue")[0])

    def test_so_khong_co_the_thi_khong_dung_the_khac_the_cho(self) -> None:
        """Ghi thêm tên cho thẻ KHÔNG được biến câu ngoài phạm vi thành có thẻ."""
        self.assertEqual([], tra("dị ứng paracetamol", [c for c in KHO if c["id"] != "PARA"]))


THA = "Tăng huyết áp ngoại trú — chẩn đoán, phân tầng nguy cơ, đích huyết áp, khởi trị"
THA_DTD = "Tăng huyết áp khó kiểm soát/kháng trị ở người đái tháo đường típ 2 — nhận diện giả kháng trị, tìm nguyên nhân thứ phát"
KHO_THA = DEM + [
    the("CHUNG", THA, "ISH 2026 — khởi trị phần lớn người tăng huyết áp bằng viên phối hợp 2 thuốc", "", "consider"),
    the("DTD_NHA", THA_DTD, "Đo huyết áp tại nhà cho mọi người đái tháo đường có tăng huyết áp; loại trừ giả kháng trị trước khi tăng thuốc"),
    the("DTD_HAI", THA_DTD, "Tăng huyết áp từ 140/90: bắt đầu hai thuốc hoặc viên phối hợp"),
]


class BangSoanRiengChoMotNhom(unittest.TestCase):
    def test_hoi_chung_thi_the_cua_bang_chung_dung_dau(self) -> None:
        """Thẻ của bảng riêng là «Áp dụng» còn thẻ chung chỉ «Cân nhắc», nên thiếu mức trừ là thẻ riêng chiếm chỗ đầu."""
        self.assertEqual("CHUNG", tra("tăng huyết áp", KHO_THA)[0])

    def test_cau_co_nhac_nhom_ay_thi_the_rieng_van_dung_dau(self) -> None:
        self.assertEqual("DTD_NHA", tra("tăng huyết áp kháng trị đái tháo đường", KHO_THA)[0])
        self.assertFalse(yd.bang_nhom_rieng("Tăng huyết áp ở người đái tháo đường típ 2", "tăng huyết áp đái tháo đường"))
        self.assertTrue(yd.bang_nhom_rieng("Tăng huyết áp ở người đái tháo đường típ 2", "tăng huyết áp"))

    def test_ten_bang_khong_neu_nhom_mang_them_benh_thi_khong_tru(self) -> None:
        for ten in ("Tăng huyết áp", "Đái tháo đường típ 2", "Đau lưng ở người đi làm", ""):
            with self.subTest(ten=ten):
                self.assertFalse(yd.bang_nhom_rieng(ten, "đau lưng"))


if __name__ == "__main__":
    unittest.main()
