#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""`tra_diem_kham.py` — vá 29/11/2026: QUẦN THỂ của thẻ, nhãn LĨNH VỰC và cặp kề ĐÚNG DẤU. Ngoại tuyến, không PII.

Đo sống trên sổ thật (3.249 thẻ đã duyệt), bản master:
- «COPD bạch cầu ái toan» ra 3 thẻ HEN / EGPA / viêm dạ dày ái toan (SAI QUẦN THỂ) và đẩy thẻ GOLD «bạch cầu ái toan định
  hướng ICS» — quần thể «COPD đang dùng thuốc giãn phế quản…» — ra khỏi top 3;
- «viêm khớp dạng thấp JAK inhibitor người cao tuổi nguy cơ tim mạch» ra RỖNG dù có thẻ ORAL Surveillance (tên bệnh chỉ nằm
  ở quần thể); «hội chứng ruột kích thích điều trị» cũng rỗng dù có 28 thẻ nhãn «Hội chứng ruột kích thích»;
- «viêm da» ra thẻ viêm ĐA khớp / viêm ĐA dây vì phép «kề nhau» chạy trên dạng gấp dấu.
Bộ vàng 74/80 → 80/80 sau vá (4 dòng sửa đồ gá vì sổ đã thêm thẻ — ghi trong `sua_sau_duyet` của bộ vàng). Kho giả dưới đây
dựng đúng HÌNH DẠNG sổ thật nên chạy được ở mọi máy (không cần EBM_MASTER.json).
"""
from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tra_diem_kham as tdk  # noqa: E402
from test_tra_diem_kham_20260921 import the  # noqa: E402


def the_qt(i: int, topic: str, quan_the: str = "", linh_vuc: str = "", ngay: str = "2026-01-01") -> dict:
    """Thẻ giả mang quần thể (`pico.population`) và tên chủ đề dashboard nguồn (`source.title`) như sổ thật."""
    c = the(i, topic, ngay=ngay)
    c["pico"] = {"population": quan_the}
    if linh_vuc:
        c["source"]["title"] = f"{linh_vuc} — cập nhật 2026-11-01"
    return c


def ids(ket: list[dict]) -> set[str]:
    return {c["id"] for c in ket}


# «COPD» PHỔ BIẾN trong kho (như sổ thật: 69 thẻ nhãn COPD) nên không làm neo; «ái toan» hiếm hơn.
KHO_AI_TOAN = [
    the_qt(1, "Dùng bạch cầu ái toan máu để định hướng thêm hoặc ngừng ICS; cân nhắc nguy cơ viêm phổi",
           "COPD đang dùng thuốc giãn phế quản tác dụng dài", "COPD", "2026-01-01"),
    the_qt(2, "Thuốc sinh học cho hen nặng kiểu hình tăng bạch cầu ái toan", "Hen nặng không kiểm soát", "Hen phế quản",
           "2026-06-01"),
    the_qt(3, "Viêm dạ dày tăng bạch cầu ái toan: nội soi sinh thiết nhiều mảnh", "Người lớn đau thượng vị kéo dài",
           "Bệnh dạ dày", "2026-06-02"),
    the_qt(4, "EGPA: bạch cầu ái toan máu và mepolizumab", "Viêm mạch có hen", "Viêm mạch", "2026-06-03"),
    the_qt(5, "COPD: giãn phế quản kép LAMA/LABA khi còn khó thở", "COPD có triệu chứng", "COPD"),
    the_qt(6, "COPD đợt cấp: corticoid uống 5 ngày", "COPD đợt cấp ngoại trú", "COPD"),
    the_qt(7, "COPD: phục hồi chức năng hô hấp sau đợt cấp", "COPD", "COPD"),
    the_qt(8, "COPD: tiêm vắc xin phế cầu và cúm", "COPD", "COPD"),
    the_qt(9, "COPD và suy tim: chẹn beta chọn lọc", "COPD kèm suy tim", "COPD"),
    the_qt(10, "COPD: đo chức năng hô hấp để chẩn đoán", "Người hút thuốc có triệu chứng hô hấp", "COPD"),
    the_qt(11, "Hen: ICS-formoterol theo nhu cầu", "Hen nhẹ", "Hen phế quản"),
]

# «viêm da» ≠ «viêm đa»: hai vế gấp dấu trùng nhau. Hình dạng sổ thật (EVID-2026-3930, 2214): tiêu đề có «viêm ĐA …» kề nhau
# VÀ chữ «da» đúng dấu ở CHỖ KHÁC («loét da», «tổn thương da») ⇒ qua được phép từ-đơn-đúng-dấu, chỉ phép kề-đúng-dấu chặn.
KHO_VIEM_DA = [
    the_qt(1, "Viêm da cơ địa: corticoid bôi theo bậc", "Người lớn viêm da cơ địa", "Viêm da cơ địa"),
    the_qt(2, "Viêm khớp vảy nến: methotrexate cho viêm đa khớp khi có tổn thương da đáng kể", "Người lớn viêm khớp vảy nến",
           "Viêm khớp vảy nến"),
    the_qt(3, "Viêm mạch do thấp: loét da và viêm đa dây thần kinh là dấu hiệu cảnh báo", "Viêm khớp dạng thấp lâu năm",
           "Viêm khớp dạng thấp"),
    the_qt(4, "Viêm da tiếp xúc: tránh dị nguyên", "Người lớn", "Viêm da cơ địa"),
    the_qt(5, "Viêm phổi cộng đồng: amoxicillin ngoại trú", "Người lớn", "Viêm phổi"),
    the_qt(6, "Viêm gan B mạn: tenofovir", "Người lớn HBsAg dương", "Viêm gan"),
]

# Tên bệnh CHỈ ở quần thể (thẻ ORAL Surveillance) và thẻ có tên bệnh ở tiêu đề nhưng khác câu hỏi.
KHO_JAK = [
    the_qt(1, "Thuốc ức chế JAK: tăng biến cố tim mạch lớn và ung thư so với kháng TNF (ORAL Surveillance)",
           "Viêm khớp dạng thấp ≥50 tuổi có ≥1 yếu tố nguy cơ tim mạch", "Viêm khớp dạng thấp"),
    the_qt(2, "Methotrexate là thuốc nền đầu tay", "Viêm khớp dạng thấp mới chẩn đoán", "Viêm khớp dạng thấp"),
    the_qt(3, "Viêm khớp dạng thấp: siêu âm khớp khi lâm sàng không rõ", "Viêm khớp dạng thấp", "Viêm khớp dạng thấp"),
    the_qt(4, "Nguy cơ tim mạch: SCORE2 cho người 40–69 tuổi", "Người không có bệnh tim mạch", "Dự phòng tim mạch"),
    the_qt(5, "Statin cho dự phòng tiên phát khi nguy cơ tim mạch cao", "Người 40–75 tuổi", "Dự phòng tim mạch"),
    the_qt(6, "Viêm cột sống dính khớp: kháng TNF khi NSAID thất bại", "Người lớn", "Viêm cột sống"),
]

# IBS: tên bệnh chỉ nằm ở QUẦN THỂ; thẻ Crohn và thẻ mất ngủ nhắc IBS như BỆNH KÈM và MỚI hơn (thắng khi hoà điểm).
KHO_IBS = [
    the_qt(1, "Chế độ ăn ít FODMAP giảm đau bụng và chướng bụng", "Người lớn hội chứng ruột kích thích",
           "Hội chứng ruột kích thích (IBS)", "2026-01-01"),
    the_qt(2, "Thuốc chống trầm cảm ba vòng liều thấp giảm đau bụng", "Người lớn hội chứng ruột kích thích đau nhiều",
           "Hội chứng ruột kích thích (IBS)", "2026-01-02"),
    the_qt(3, "Calprotectin phân giúp phân biệt bệnh viêm ruột", "Người lớn nghi bệnh Crohn hoặc hội chứng ruột kích thích",
           "Bệnh Crohn", "2026-09-01"),
    the_qt(4, "Liệu pháp nhận thức hành vi cho mất ngủ", "Mất ngủ kèm bệnh mạn (ung thư, đau mạn, hội chứng ruột kích thích)",
           "Mất ngủ ở người lớn", "2026-09-02"),
    the_qt(5, "Trào ngược dạ dày thực quản kháng trị: đo pH 24 giờ", "Người lớn GERD, có thể kèm hội chứng ruột kích thích",
           "Trào ngược dạ dày thực quản", "2026-09-03"),
    the_qt(6, "Viêm đại tràng thể vi thể: budesonide", "Người lớn tiêu chảy mạn", "Viêm đại tràng"),
]

# Lượt TIÊU ĐỀ đã ra thẻ thì quần thể KHÔNG được chen vào (bộ vàng tụt 74 → 62/80 khi gộp ngang hàng).
KHO_THA = [
    the_qt(1, "Tăng huyết áp: chọn thuốc đầu tay ức chế men chuyển, chẹn thụ thể, chẹn canxi hoặc lợi tiểu",
           "Người lớn tăng huyết áp", "Tăng huyết áp"),
    the_qt(2, "Dự phòng migraine bằng candesartan", "Migraine ở người tăng huyết áp chọn thuốc dự phòng", "Migraine",
           "2026-10-01"),
    the_qt(3, "Đích huyết áp tâm thu dưới 130 mmHg", "Người lớn tăng huyết áp", "Tăng huyết áp"),
    the_qt(4, "Đau đầu căng cơ: paracetamol", "Người lớn", "Đau đầu"),
]


class SaiQuanThe(unittest.TestCase):
    def test_copd_bach_cau_ai_toan_khong_ra_the_hen_egpa_da_day(self):
        ket, loai = tdk.tra_chi_tiet("COPD bạch cầu ái toan", KHO_AI_TOAN)
        self.assertEqual(loai, "khop")
        self.assertIn("T1", ids(ket))
        self.assertFalse(ids(ket) & {"T2", "T3", "T4"}, [c["topic"] for c in ket])

    def test_khong_the_nao_phu_tron_thi_giu_nguyen(self):
        # Bỏ thẻ COPD đúng ⇒ không thẻ nào phủ trọn ⇒ luật lọc KHÔNG được xoá sạch kết quả của lượt cũ.
        kho = [c for c in KHO_AI_TOAN if c["id"] != "T1"]
        ket_moi, _ = tdk.tra_chi_tiet("hen bạch cầu ái toan", kho)
        self.assertIn("T2", ids(ket_moi))


class CapKeDungDau(unittest.TestCase):
    def test_viem_da_khong_ra_viem_da_khop_hay_viem_da_day(self):
        ket, _ = tdk.tra_chi_tiet("viêm da", KHO_VIEM_DA)
        self.assertIn("T1", ids(ket))
        self.assertFalse(ids(ket) & {"T2", "T3"}, [c["topic"] for c in ket])

    def test_viem_da_khop_van_ra_the_dung(self):
        ket, _ = tdk.tra_chi_tiet("viêm đa khớp", KHO_VIEM_DA)
        self.assertEqual(ids(ket), {"T2"}, [c["topic"] for c in ket])

    def test_cap_khong_rang_buoc_dau_giu_phep_gap_dau(self):
        # «điều trị viêm da» không có từ ≤4 ký tự gõ CÓ dấu ở vế đầu ⇒ phép kề vẫn chạy được; không làm rơi thẻ đúng.
        ket, _ = tdk.tra_chi_tiet("viêm da cơ địa", KHO_VIEM_DA)
        self.assertIn("T1", ids(ket))


class LuotQuanThe(unittest.TestCase):
    def test_ten_benh_chi_o_quan_the_van_ra_the_va_gan_co(self):
        ket, loai = tdk.tra_chi_tiet("viêm khớp dạng thấp JAK nguy cơ tim mạch", KHO_JAK)
        self.assertEqual(loai, "khop")
        self.assertEqual(ids(ket), {"T1"}, [c["topic"] for c in ket])
        self.assertTrue(all(c.get("_khop_quan_the") for c in ket))

    def test_man_hinh_noi_ro_khop_qua_quan_the(self):
        ket, loai = tdk.tra_chi_tiet("viêm khớp dạng thấp JAK nguy cơ tim mạch", KHO_JAK)
        ket = [dict(c, _khop=["jak"]) for c in ket]
        buf = io.StringIO()
        with redirect_stdout(buf):
            # ghi=False: lượt tra trong test không phải lượt tra thật — không được ghi vào state/nhat-ky-tac-dong.jsonl
            tdk.in_quick_view("viêm khớp dạng thấp JAK nguy cơ tim mạch", ket, set(), 0.01, loai, ghi=False)
        self.assertIn("qua QUẦN THỂ", buf.getvalue())

    def test_luot_tieu_de_da_ra_the_thi_quan_the_khong_chen_vao(self):
        ket, _ = tdk.tra_chi_tiet("tăng huyết áp chọn thuốc", KHO_THA)
        self.assertIn("T1", ids(ket))
        self.assertNotIn("T2", ids(ket), "thẻ migraine chỉ nhắc tăng huyết áp ở QUẦN THỂ")
        self.assertFalse(any(c.get("_khop_quan_the") for c in ket))

    def test_ibs_ra_the_dung_linh_vuc_khong_ra_the_benh_kem(self):
        ket, loai = tdk.tra_chi_tiet("hội chứng ruột kích thích điều trị", KHO_IBS)
        self.assertEqual(loai, "khop")
        self.assertTrue(ids(ket), "phải ra thẻ IBS")
        self.assertTrue(ids(ket) <= {"T1", "T2"}, [c["topic"] for c in ket])

    def test_ibs_tu_o_tieu_de_khong_bi_doi_nam_trong_nhan_linh_vuc(self):
        # «chế độ ăn» nằm ở TIÊU ĐỀ thẻ T1 — chỉ token khớp NHỜ quần thể mới phải nằm trong nhãn lĩnh vực.
        ket, _ = tdk.tra_chi_tiet("hội chứng ruột kích thích chế độ ăn", KHO_IBS)
        self.assertIn("T1", ids(ket), [c["topic"] for c in ket])

    def test_luot_quan_the_khong_doi_tu_o_tieu_de_nam_trong_nhan_linh_vuc(self):
        # Lượt QUẦN THỂ, hai thẻ cùng phủ trọn: T1 có «đau bụng» ở TIÊU ĐỀ (nhãn chỉ là tên bệnh), T2 có mọi từ ở quần thể và
        # nhãn. Đòi CẢ từ ở tiêu đề phải nằm trong nhãn thì T1 — thẻ trả lời thẳng câu hỏi — bị loại oan.
        kho = [
            the_qt(1, "Mebeverine giảm đau bụng", "Người lớn hội chứng ruột kích thích", "Hội chứng ruột kích thích"),
            # quần thể KHÔNG đặt «kích thích» kề «đau»: kề ở 1/2 tiêu đề là đủ ngưỡng «từ ghép» (`_la_tu_ghep`) ⇒ đồ gá sai.
            the_qt(2, "Theo dõi triệu chứng hằng tuần", "Người lớn đau bụng có hội chứng ruột kích thích",
                   "Đau bụng chức năng và hội chứng ruột kích thích"),
            the_qt(3, "Đau bụng cấp: siêu âm tại giường", "Người lớn cấp cứu", "Đau bụng cấp"),
            the_qt(4, "Đau bụng kinh: NSAID", "Phụ nữ trẻ", "Phụ khoa"),
            the_qt(5, "Đau bụng ở trẻ em: dấu hiệu báo động", "Trẻ em", "Nhi khoa"),
            the_qt(6, "Viêm tụy cấp: đau bụng thượng vị lan sau lưng", "Người lớn", "Viêm tụy"),
        ]
        ket, loai = tdk.tra_chi_tiet("hội chứng ruột kích thích đau bụng", kho)
        self.assertEqual(loai, "khop")
        self.assertIn("T1", ids(ket), [c["topic"] for c in ket])
        self.assertFalse(ids(ket) & {"T3", "T4", "T5", "T6"}, [c["topic"] for c in ket])

    def test_chi_muc_doi_khi_quan_the_bi_sua_tai_cho(self):
        kho = [dict(c, pico=dict(c["pico"])) for c in KHO_JAK]
        ket, _ = tdk.tra_chi_tiet("viêm khớp dạng thấp JAK nguy cơ tim mạch", kho)
        self.assertEqual(ids(ket), {"T1"})
        kho[0]["pico"]["population"] = "Người lớn vảy nến mảng"
        ket2, _ = tdk.tra_chi_tiet("viêm khớp dạng thấp JAK nguy cơ tim mạch", kho)
        self.assertNotIn("T1", ids(ket2), "chỉ mục CŨ — khoá không theo quần thể")


class ChiMucHaiLuot(unittest.TestCase):
    def test_luot_quan_the_chi_dung_lai_chi_muc_cua_dung_kho(self):
        # Lượt quần thể dùng lại token khuyến cáo/nhãn lĩnh vực của lượt tiêu đề — CHỈ khi cùng khoá (cùng kho thẻ).
        tdk._dung_chi_muc(KHO_VIEM_DA)
        ci = tdk._dung_chi_muc(KHO_IBS, quan_the=True)
        self.assertEqual(len(ci["the"]), len(KHO_IBS))
        self.assertIn("ruot", ci["the"][0]["lv"])
        self.assertNotIn("da", ci["the"][0]["lv"])

    def test_bo_dau_co_bo_dem_van_dung(self):
        self.assertEqual(tdk._bo_dau("Đau ĐẦU"), "dau dau")
        self.assertEqual(tdk._bo_dau("CHA₂DS₂-VASc"), "cha2ds2-vasc")
        self.assertEqual(tdk._bo_dau(""), "")


class LinhVuc(unittest.TestCase):
    def test_nhan_linh_vuc_cat_dung_phan_dau(self):
        self.assertEqual(tdk._linh_vuc({"source": {"title": "COPD — cập nhật 2026"}}), "COPD")
        self.assertEqual(tdk._linh_vuc({"source": {"title": "Hội chứng ruột kích thích (IBS) ở người lớn"}}),
                         "Hội chứng ruột kích thích")
        self.assertEqual(tdk._linh_vuc({"source": {"title": "Đau thần kinh: nhận diện"}}), "Đau thần kinh")
        self.assertEqual(tdk._linh_vuc({"source": "chuỗi"}), "")
        self.assertEqual(tdk._linh_vuc({}), "")


if __name__ == "__main__":
    unittest.main()
