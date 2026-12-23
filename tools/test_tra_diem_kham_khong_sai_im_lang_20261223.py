#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Năm câu «trả lời sai mà không nói» của bộ 280 câu thử (23/12/2026). Ngoại tuyến, thẻ giả theo tiêu đề thẻ thật, không PII.

Mỗi ca giữ cả thẻ từng đứng nhầm chỗ lẫn thẻ đúng, và khoá một nguyên nhân: thể bệnh khác, không dung nạp khác thất bại, chọn thuốc khác thời hạn,
đích viết bằng số thập phân, chữ «tăng» thuộc về từ đứng trước."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import tra_diem_kham as tdk  # noqa: E402
import y_dinh_diem_kham as yd  # noqa: E402
from test_tra_diem_kham_tieu_de_viet_lai_20261223 import DEM, the  # noqa: E402

GIAP = "Bệnh tuyến giáp người lớn ngoại trú — suy giáp, cường giáp, nhân giáp"
TIMNOITIET = "Suy tim và bệnh lý nội tiết: cường giáp · suy giáp · suy thượng thận"
LIPID = "Rối loạn lipid máu ở người lớn ngoại trú: đo gì, ai cần thuốc, đích LDL-C bao nhiêu"
NAO = "Bệnh lý mạch máu não: dự phòng, đột quỵ thiếu máu cấp, TIA, dự phòng tái phát"
KHOP = "Viêm khớp dạng thấp — phác đồ điều trị DMARD hiện hành"
PHOI = "Viêm phổi cộng đồng (CAP) — cập nhật ATS 2025"

KHO = DEM + [
    the("GIAP_CAOTUOI", GIAP, "Suy giáp dưới lâm sàng ở NGƯỜI CAO TUỔI: TSH tăng ≤10 mU/L thì theo dõi chờ; nếu điều trị levothyroxin thì liều thấp",
        "Người trên 80 tuổi không kê levothyroxin thường quy; nếu kê thì bắt đầu liều thấp 25 mcg"),
    the("GIAP_TIM", TIMNOITIET, "Suy giáp gây cơ tim bệnh giãn — hồi phục được với levothyroxin", "Khởi đầu levothyroxin 12,5–25 mcg/ngày ở người cao tuổi"),
    the("GIAP_LAPLAI", GIAP, "TSH tăng với FT4 bình thường: không chẩn đoán suy giáp dưới lâm sàng từ một lần đo — lặp TSH và FT4 kèm anti-TPO sau 2–3 tháng",
        "Hẹn đo lại TSH, FT4 và anti-TPO sau 2–3 tháng", qt="Người lớn có TSH tăng, FT4 bình thường"),
    the("GIAP_BMJ", GIAP, "BMJ 2019: khuyến cáo mạnh không dùng hormone giáp cho người lớn SCH, trừ TSH >20 mIU/L", "Không điều trị SCH thường quy", "consider",
        "Người lớn SCH (TSH tăng, FT4 bình thường)"),
    the("GIAP_FT4", GIAP, "Cường giáp: TSH thấp kèm tăng FT4 thì đo TRAb", "Đo TRAb"),
    the("GIAP_TSH2", GIAP, "TSH tăng ở người đang uống levothyroxin: hỏi cách uống thuốc trước", "Hỏi cách uống thuốc"),
    dict(the("LDL_CHUNG", LIPID, "Đã có bệnh tim mạch do xơ vữa: statin mạnh; nguy cơ rất cao đích LDL-C dưới 55 mg/dL (1,4 mmol/L), thêm ezetimibe rồi ức chế PCSK9",
             "Nguy cơ rất cao là có từ 2 biến cố lớn (hội chứng vành cấp trong 12 tháng, từng nhồi máu, từng đột quỵ thiếu máu). Nhóm này: giảm từ 50% và dưới 55 mg/dL"), gradeLevel="na"),
    the("LDL_DOTQUY", NAO, "Statin cường độ cao đưa LDL-C <1,8 mmol/L sau đột quỵ xơ vữa", "Khởi trị statin cường độ cao ngay sau đột quỵ xơ vữa; thêm ezetimibe nếu chưa đạt LDL <1,8 mmol/L"),
    the("LDL_NGUNG", NAO, "Bệnh lý mạch máu não: đích LDL-C cho người đang uống statin", "Đo LDL sau 4–12 tuần; áp dụng cả sau đột quỵ"),
    the("MTX_THATBAI", KHOP, "Thất bại MTX + tiên lượng xấu → thêm bDMARD (hoặc JAKi sau cân nhắc nguy cơ)",
        "Tự kháng thể dương, bào mòn sớm: thêm b/tsDMARD vào MTX. Ưu tiên duy trì MTX nền cùng sinh học", qt="VKDT đáp ứng không đủ với MTX sau 3–6 tháng"),
    dict(the("MTX_CAM", KHOP, "Khi MTX chống chỉ định/kém dung nạp: leflunomide hoặc sulfasalazine", "Khi không dùng được MTX, chọn leflunomide hoặc sulfasalazine", "consider",
             "VKDT không dùng được MTX (bệnh gan, kém dung nạp)"), gradeLevel="low"),
    the("CAP_NGAY", PHOI, "ATS 2025, viêm phổi cộng đồng: kháng sinh ít nhất 3 ngày khi đạt ổn định lâm sàng", "Ngừng kháng sinh sau ít nhất 3 ngày ở người ngoại trú không nặng"),
]
CAP_THUOC = the("CAP_THUOC", PHOI, "Viêm phổi cộng đồng ngoại trú không bệnh nền: amoxicilin 1 g ba lần mỗi ngày", "Kháng sinh đầu tay là amoxicilin")


def dung(q: str, kho: list[dict] | None = None) -> list[str]:
    """Mã các thẻ mà máy đưa ra NHƯ câu trả lời đúng ý."""
    return [x["id"] for x in tdk.tra_chi_tiet(q, KHO if kho is None else kho)[0] if x["_dung_y"]]


class TheBenhKhac(unittest.TestCase):
    def test_hoi_suy_giap_khong_ra_the_duoi_lam_sang(self):
        for q in ("suy giáp bắt đầu levothyroxine liều bao nhiêu", "suy giáp dùng levothyroxin liều nào"):
            ra = dung(q)
            self.assertNotIn("GIAP_CAOTUOI", ra, q)
            self.assertIn("GIAP_TIM", ra, q)

    def test_hoi_dung_the_duoi_lam_sang_thi_van_ra(self):
        self.assertIn("GIAP_CAOTUOI", dung("suy giáp dưới lâm sàng người cao tuổi điều trị levothyroxin"))

    def test_chi_nhan_chu_dung_ngay_sau_ten_benh(self):
        kem = [tuple(x[1] for x in yd.tach("suy giáp"))]
        for s, mong in (("Suy giáp dưới lâm sàng ở người già", True), ("Suy giáp cận lâm sàng", True), ("Suy giáp: đánh giá lâm sàng", False), ("Cường giáp dưới lâm sàng", False),
                        ("Suy giáp dưới", False)):
            self.assertEqual(mong, yd._the_khac_benh(yd.tach(s), kem, 1), s)


class KhongDungNap(unittest.TestCase):
    def test_khong_dung_duoc_khac_that_bai(self):
        for q in ("viêm khớp dạng thấp không dùng được methotrexate", "viêm khớp dạng thấp không dung nạp methotrexate", "viem khop dang thap khong dung duoc methotrexate"):
            self.assertEqual("MTX_CAM", (dung(q) or [""])[0], q)

    def test_nhan_cau_hoi_khong_go_dau(self):
        for s in ("khong dung duoc methotrexat", "khong dung nap statin", "kem dung nap metformin", "không dung nạp statin", "không dùng được aspirin"):
            self.assertTrue(yd._RE_HOI_CAM.search(s), s)
        self.assertFalse(yd._RE_HOI_CAM.search("dùng methotrexat thế nào"))

    def test_chong_chi_dinh_cua_thuoc_khac_khong_duoc_cong_diem(self):
        """Hỏi «không dùng được allopurinol»: thẻ canakinumab có chữ «chống chỉ định» nhưng của NSAID, không được chen lên trước."""
        gut = "Gút ở người lớn ngoại trú: cắt cơn, hạ urat, dự phòng"
        kho = DEM + [the("CANA", gut, "Canakinumab cho cơn gút khi NSAID và colchicin chống chỉ định", "Người bệnh gút đang uống allopurinol mà còn cơn: cân nhắc canakinumab"),
                     the("FEBU", gut, "Febuxostat: chỉ dùng khi allopurinol thất bại hoặc không dung nạp", "Người bệnh gút không dung nạp allopurinol: cân nhắc febuxostat", "consider")]
        self.assertEqual("FEBU", (dung("gút không dùng được allopurinol", kho) or [""])[0])

    def test_khong_chong_chi_dinh_khong_phai_the_can_tim(self):
        self.assertFalse(yd._RE_THE_CAM.search("Người lớn tuổi không chống chỉ định với aspirin"))
        self.assertTrue(yd._RE_THE_CAM.search("Methotrexat chống chỉ định"))


class ChonKhangSinh(unittest.TestCase):
    def test_the_chi_neu_so_ngay_khong_tra_loi_cau_chon_khang_sinh(self):
        for q in ("viêm phổi cộng đồng kháng sinh ngoại trú", "viêm phổi cộng đồng dùng thuốc gì"):
            self.assertEqual([], dung(q), q)

    def test_the_goi_ten_khang_sinh_thi_la_cau_tra_loi(self):
        self.assertIn("CAP_THUOC", dung("viêm phổi cộng đồng kháng sinh ngoại trú", KHO + [CAP_THUOC]))

    def test_the_goi_ten_khang_sinh_khong_bi_loai_o_buoc_loc(self):
        kho = KHO + [CAP_THUOC]
        ra = yd.xep("viêm phổi cộng đồng kháng sinh ngoại trú", kho, list(range(len(kho))), giu_het=True)
        self.assertEqual("CAP_THUOC", kho[ra[0][0]]["id"])

    def test_nhan_ten_khang_sinh_theo_cach_viet_o_viet_nam(self):
        for s in ("amoxicilin", "amoxicillin", "penicilin", "cefuroxim", "cephalexin", "doxycyclin", "azithromycin", "levofloxacin"):
            self.assertTrue(yd._RE_TEN_THUOC.search(s), s)
        self.assertFalse(yd._RE_TEN_THUOC.search("kháng sinh ít nhất 3 ngày khi đạt ổn định lâm sàng"))

    def test_the_du_phong_dot_cap_khong_tra_loi_cau_dieu_tri_dot_cap(self):
        """Azithromycin DỰ PHÒNG đợt cấp gọi tên một kháng sinh nhưng không phải thuốc điều trị đợt cấp."""
        copd = "COPD — chẩn đoán và điều trị"
        kho = DEM + [the("AZI", copd, "Azithromycin dự phòng: giảm đợt cấp, đánh đổi bằng thính lực", "Cân nhắc ở người còn đợt cấp; kháng sinh dùng kéo dài"),
                     the("AZI2", copd, "Azithromycin dài hạn phòng đợt cấp: hiệu quả ở người chọn lọc", "Đo QTc trước khi dùng kháng sinh này"),
                     the("CORTI", copd, "Đợt cấp COPD: corticoid uống 5 ngày", "Prednisolon 40 mg trong 5 ngày")]
        for q in ("COPD đợt cấp kháng sinh mấy ngày", "COPD đợt cấp kháng sinh"):
            ra = yd.xep(q, kho, list(range(len(kho))), giu_het=True)
            self.assertFalse({"AZI", "AZI2"} & {kho[i]["id"] for i, m in ra if m["_dung_y"]}, q)

    def test_hoi_bao_lau_hay_co_can_thi_the_so_ngay_van_dung(self):
        for q in ("viêm phổi cộng đồng dùng kháng sinh mấy ngày", "viêm phổi cộng đồng kháng sinh mấy ngày", "viem phoi cong dong khang sinh may ngay"):
            self.assertIn("CAP_NGAY", dung(q), q)
        kho = KHO + [the("TUY", "Viêm tuỵ cấp ở người lớn", "Viêm tuỵ cấp nhẹ: không dùng kháng sinh dự phòng", "Không kê kháng sinh khi chưa có nhiễm trùng")]
        self.assertIn("TUY", dung("viêm tuỵ cấp có cần kháng sinh không", kho))


class DichDieuTri(unittest.TestCase):
    def test_ldl_sau_dot_quy_ra_the_sau_dot_quy(self):
        for q in ("sau đột quỵ LDL mục tiêu", "LDL mục tiêu sau đột quỵ"):
            self.assertEqual("LDL_DOTQUY", (dung(q) or [""])[0], q)

    def test_dich_viet_bang_so_thap_phan_la_dich(self):
        for s in ("LDL-C <1,8 mmol/L", "LDL-C ≤ 1.4 mmol/L", "HbA1c <6,5%", "huyết áp <130/80 mmHg", "LDL-C <55 mg/dL"):
            self.assertIn("dich", yd._vi_tri_y(s), s)
        self.assertNotIn("dich", yd._vi_tri_y("dùng 1,8 g mỗi ngày"))


class ChuTangThuocVeTuDungTruoc(unittest.TestCase):
    def test_tsh_tang_ft4_binh_thuong_ra_the_do_lai(self):
        for q in ("TSH tăng nhẹ FT4 bình thường làm gì", "TSH tăng, FT4 bình thường"):
            self.assertEqual("GIAP_LAPLAI", (dung(q) or [""])[0], q)

    def test_the_khong_viet_cap_ben_trai_thi_khong_keo_vao(self):
        """«ALT tăng nhẹ, bilirubin bình thường»: thẻ theo dõi men gan của một thuốc hiếm có nhắc ALT và bilirubin không phải câu trả lời."""
        kho = DEM + [the("G%d" % n, "Men gan tăng ở người lớn", "ALT tăng ở người %s: tìm nguyên nhân" % x) for n, x in enumerate(("béo phì", "uống rượu", "viêm gan"))]
        avaco = the("AVACO", "Viêm mạch ANCA", "Avacopan: xét nghiệm gan ALT, AST, bilirubin trước và trong khi dùng; tăng thì ngừng", "Đo ALT và bilirubin mỗi 4 tuần")
        q = "ALT tăng nhẹ bilirubin bình thường"
        ma = [(kho + [avaco])[i]["id"] for i, _m in yd.xep(q, kho + [avaco], list(range(len(kho) + 1)), giu_het=True)]
        self.assertNotIn("AVACO", ma)
        self.assertTrue(ma and ma[0].startswith("G"), ma)

    def test_tien_dai_thao_duong_van_la_mot_benh_rieng(self):
        """Luật mới không được mở lại lỗi cũ: gõ tên một bệnh mà sổ chưa có thì không đưa thẻ của bệnh khác ra."""
        kho = DEM + [the("GAN", "Gan nhiễm mỡ do rối loạn chuyển hoá", "Đo FIB-4 cho người đái tháo đường", "Đo FIB-4", qt="Người đái tháo đường típ 2 hoặc tiền đái tháo đường"),
                     the("DTD", "Đái tháo đường típ 2", "Đái tháo đường: metformin là thuốc đầu tay", "Kê metformin")]
        self.assertEqual([], dung("tiền đái tháo đường", kho))


if __name__ == "__main__":
    unittest.main()
