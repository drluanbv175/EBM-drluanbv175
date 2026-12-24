#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tra điểm khám giấu câu cấm thuốc khi mang thai (25/12/2026). Ngoại tuyến, thẻ giả theo tiêu đề thật, không PII.

Ca thật trên sổ 5.287 thẻ: «thuốc huyết áp khi mang thai» ra thẻ khuyên ức chế men chuyển cho người đái tháo đường, không một lời cảnh báo. Thẻ có câu «Đang mang
thai…: không dùng», nhưng màn hình cắt khuyến cáo ở 420 ký tự nên giấu đúng câu ấy. Thẻ ghi «trừ… thai kỳ» cũng từng được tính là «nói về thai kỳ»."""
from __future__ import annotations

import contextlib
import io
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import tra_diem_kham as tdk  # noqa: E402
import y_dinh_diem_kham as yd  # noqa: E402
from test_tra_diem_kham_ten_khac_20261224 import DEM, the  # noqa: E402

THAI, BU = yd.NHOM_CAM_THUOC
HA = "Tăng huyết áp ở người lớn khám ngoại trú: chẩn đoán, chọn thuốc và theo dõi"
LUPUS = "Lupus ban đỏ hệ thống ở người lớn: chẩn đoán, điều trị, thai kỳ, theo dõi"
BENH_MAN = "Phụ nữ tuổi sinh đẻ đang mắc bệnh mạn: chuẩn bị gì trước khi có thai và dùng thuốc nào trong thai kỳ"
KHOP = "Viêm khớp dạng thấp ở người lớn khám ngoại trú"
DAI = ("Chọn một thuốc ức chế men chuyển hoặc chẹn thụ thể angiotensin làm nền khi có đạm niệu, thêm chẹn kênh calci hoặc lợi tiểu khi chưa đạt đích. "
       "Bắt đầu bằng liều thấp, đo lại huyết áp tại nhà trong 7 ngày trước mỗi lần khám và chỉnh liều mỗi 4 tuần. "
       "Thử creatinin và kali trước khi dùng, sau 1–2 tuần, rồi mỗi 6–12 tháng. Creatinin tăng dưới 30% thì giữ thuốc. "
       "Nhắc người bệnh ăn nhạt, vận động đều và mang sổ đo huyết áp tới mỗi lần khám. ")
CAM = "Đang mang thai hoặc dự định có thai: không dùng thuốc ức chế men chuyển, chẹn thụ thể."
HA_DTD = the("HA_DTD", HA, "Tăng huyết áp kèm đái tháo đường: chọn thuốc ức chế men chuyển hoặc chẹn thụ thể", DAI + CAM)
HA_TRU = the("HA_TRU", HA, "Tăng huyết áp: đích dưới 130/80 mmHg cho hầu hết người lớn", "Đích dưới 130/80 mmHg, ngoại lệ: người suy yếu, tụt huyết áp tư thế, thai kỳ.")
HA_NHAT = the("HA_NHAT", HA, "Tăng huyết áp: ăn nhạt và vận động trước khi dùng thuốc", "Giảm muối, đi bộ 30 phút mỗi ngày.")
HA_THAI = the("HA_THAI", BENH_MAN, "Tăng huyết áp trong thai kỳ: labetalol, nifedipin hoặc methyldopa", "Dùng một trong ba thuốc này, đích dưới 140/90 mmHg.")
HCQ_THAI = the("HCQ_THAI", LUPUS, "Tổng quan và phân tích gộp 21 nghiên cứu (2024): dùng hydroxychloroquin khi mang thai liên quan giảm sinh non, chậm tăng trưởng trong tử cung, "
               "tăng huyết áp thai kỳ (OR 0,19) và tiền sản giật", "Củng cố tư vấn giữ hydroxychloroquin khi mang thai.", "consider")
MTX = the("MTX", KHOP, "Viêm khớp dạng thấp: methotrexat là thuốc đầu tay, chống chỉ định khi mang thai", "Khởi trị methotrexat 10–15 mg mỗi tuần. Không dùng khi mang thai.")
VKDT_THAI = the("VKDT_THAI", KHOP, "Viêm khớp dạng thấp khi mang thai: thuốc nào dùng tiếp được", "Dùng tiếp sulfasalazin, hydroxychloroquin; ngừng methotrexat trước khi thụ thai.")
DTD_TUNG = the("DTD_TUNG", "Tiền đái tháo đường ở người lớn ngoại trú", "Từng đái tháo đường thai kỳ: nghiệm pháp 75 g sau sinh 4–12 tuần, rồi tầm soát mỗi 1–3 năm", "Hẹn nghiệm pháp glucose 75 g sau sinh.")
DTD_MET = the("DTD_MET", "Tiền đái tháo đường ở người lớn ngoại trú", "Metformin và chức năng thận: chống chỉ định khi eGFR dưới 30, không khởi đầu khi 30–45", "Thử creatinin trước khi kê.")
HP_THAI_LAN = the("HP_THAI_LAN", "Vi khuẩn dạ dày ở người lớn", "Helicobacter pylori, 2024 Thai Guideline: phác đồ bốn thuốc 14 ngày", "Dùng phác đồ bốn thuốc có bismuth.")
LUPUS_HA = the("LUPUS_HA", LUPUS, "Tăng huyết áp thai kỳ ở người lupus: khám chung với sản khoa", "Hẹn khám mỗi 2–4 tuần.")
EULAR = the("EULAR", KHOP, "EULAR 2024, thuốc dùng được khi mang thai và cho con bú", "Khi mang thai dùng tiếp sulfasalazin, hydroxychloroquin; ngừng methotrexat trước khi thụ thai.", "consider")
KHO = DEM + [HA_DTD, HA_TRU, HA_NHAT, HCQ_THAI, MTX, VKDT_THAI, DTD_TUNG, DTD_MET, HP_THAI_LAN]


def hoi(q: str, kho: list[dict]) -> tuple[list[str], str]:
    ket = tdk.tra_chi_tiet(q, kho)[0]
    ra = io.StringIO()
    with contextlib.redirect_stdout(ra):
        tdk.in_quick_view(q, ket, set(), 0.0, ghi=False)
    return [x["id"] for x in ket], ra.getvalue()


class CauBiCat(unittest.TestCase):
    def test_man_hinh_that_su_cat_mat_cau_cam(self) -> None:
        self.assertGreater(len(DAI), 420, "mẫu thử phải đặt câu cấm sau chỗ cắt")
        self.assertNotIn(CAM, tdk._cat(HA_DTD["recommendation"], 420))

    def test_hoi_thuoc_huyet_ap_khi_mang_thai_thi_cau_cam_hien_ra(self) -> None:
        for q in ("thuốc huyết áp khi mang thai", "bà bầu tăng huyết áp dùng thuốc gì", "tăng huyết áp ở thai phụ", "thuoc huyet ap khi mang thai"):
            with self.subTest(q=q):
                ds, man = hoi(q, DEM + [HA_DTD, HA_NHAT])
                self.assertEqual("HA_DTD", ds[0])
                self.assertIn("CÂU HỎI VỀ NGƯỜI MANG THAI, nhưng thẻ đầu KHÔNG viết riêng cho họ", man)
                self.assertIn("🔴 Về người mang thai, thẻ ghi: «" + CAM, man)
                self.assertEqual(1, man.count(CAM), "câu cấm in một lần, không lặp ở dòng «phần bị cắt»")
                self.assertLess(man.index("CÂU HỎI VỀ NGƯỜI MANG THAI"), man.index("Khuyến cáo:"), "lời cảnh báo phải đứng trước thẻ")

    def test_cau_hoi_thuong_van_thay_cau_an_toan_bi_cat(self) -> None:
        ds, man = hoi("tăng huyết áp kèm đái tháo đường dùng thuốc gì", KHO)
        self.assertEqual("HA_DTD", ds[0])
        self.assertIn("🔴 Phần bị cắt của khuyến cáo có câu an toàn: «" + CAM, man)
        self.assertNotIn("CÂU HỎI VỀ NGƯỜI MANG THAI", man)

    def test_khong_bao_khi_cau_bi_cat_noi_khong_chong_chi_dinh(self) -> None:
        for cau, bao in (("Suy thận nhẹ không chống chỉ định thuốc này.", False), ("Người cao tuổi không có chống chỉ định riêng.", False),
                         ("Suy thận nặng là chống chỉ định.", True), ("Khó thở thì ngưng ngay.", True), ("Nên tái khám sau một tháng.", False)):
            with self.subTest(cau=cau):
                c = the("X", HA, "Thẻ dài", DAI + cau)
                self.assertEqual(bao, bool(tdk.dong_cau_bi_cat(c, tdk._cat(c["recommendation"], 420), [])))

    def test_khuyen_cao_khong_bi_cat_thi_khong_in_lai(self) -> None:
        c = the("X", HA, "Thẻ ngắn", "Không dùng khi suy gan.")
        self.assertEqual([], tdk.dong_cau_bi_cat(c, tdk._cat(c["recommendation"], 420), []))

    def test_cau_cam_dai_thi_cat_quanh_cho_cam(self) -> None:
        cau = "Ở người bệnh " + "có nhiều bệnh kèm theo " * 30 + "thì chống chỉ định thuốc này."
        self.assertIn("chống chỉ định thuốc này", tdk._quanh(cau, tdk._RE_CAU_AN_TOAN))
        self.assertLess(len(tdk._quanh(cau, tdk._RE_CAU_AN_TOAN)), len(cau))

    def test_the_khong_noi_gi_ve_nhom_thi_noi_chua_biet(self) -> None:
        self.assertIn("⚪ Thẻ này KHÔNG nói gì về người mang thai", "\n".join(tdk.dong_cau_bi_cat(HA_NHAT, HA_NHAT["recommendation"], [THAI])))
        self.assertIn("người cho con bú", "\n".join(tdk.dong_cau_bi_cat(HA_DTD, tdk._cat(HA_DTD["recommendation"], 420), [BU])))

    def test_cau_o_phan_thuc_hanh_cung_duoc_doc(self) -> None:
        c = dict(HA_NHAT, practice={"safety": "Người cho con bú: tránh dùng viên phối hợp."})
        self.assertEqual(["Người cho con bú: tránh dùng viên phối hợp."], yd.cau_ve_nhom(c, BU))
        self.assertIn("🔴 Về người cho con bú", "\n".join(tdk.dong_cau_bi_cat(c, c["recommendation"], [BU])))


class TheVietRieng(unittest.TestCase):
    def test_nhan_the_viet_cho_nguoi_mang_thai(self) -> None:
        for c, dung in ((HA_THAI, True), (HCQ_THAI, True), (VKDT_THAI, True), (HA_DTD, False), (HA_TRU, False), (MTX, False), (DTD_TUNG, False), (HP_THAI_LAN, False)):
            with self.subTest(topic=c["topic"]):
                self.assertEqual(dung, yd.viet_cho_nhom(c, THAI))

    def test_quan_the_chi_tinh_khi_mo_dau_bang_nhom(self) -> None:
        for qt, dung in (("Phụ nữ mang thai có hen", True), ("Người lớn có hen, gồm người trẻ, người già, người hút thuốc, kể cả mang thai", False)):
            with self.subTest(qt=qt):
                self.assertEqual(dung, yd.viet_cho_nhom(dict(HA_NHAT, pico={"population": qt}), THAI))

    def test_kha_nang_mang_thai_mo_dau_tieu_de_la_the_cho_nhom(self) -> None:
        self.assertTrue(yd.viet_cho_nhom(the("V", "Động kinh", "Phụ nữ có khả năng mang thai: tránh valproat"), THAI))
        self.assertFalse(yd.viet_cho_nhom(the("V", "Động kinh", "Valproat: tránh ở phụ nữ có khả năng mang thai"), THAI))

    def test_the_viet_rieng_dung_truoc_va_khong_bao_thua(self) -> None:
        for q, dau in (("thuốc huyết áp khi mang thai", "HA_THAI"), ("tăng huyết áp thai kỳ", "HA_THAI"), ("viêm khớp dạng thấp mang thai dùng thuốc gì", "VKDT_THAI")):
            with self.subTest(q=q):
                ds, man = hoi(q, KHO + [HA_THAI])
                self.assertEqual(dau, ds[0])
                self.assertNotIn("CÂU HỎI VỀ", man)
                self.assertNotIn("chủ đề khác", man)

    def test_the_viet_rieng_khong_bi_keo_cau_ra_in_lai(self) -> None:
        c = dict(VKDT_THAI, recommendation=DAI + "Khi mang thai thì hẹn khám mỗi tháng.")
        self.assertEqual([], tdk.dong_cau_bi_cat(c, tdk._cat(c["recommendation"], 420), [THAI]))

    def test_the_viet_rieng_van_hien_du_khop_it_chu_hon_nhieu(self) -> None:
        ds, man = hoi("viêm khớp dạng thấp dùng methotrexat khi mang thai", DEM + [MTX, EULAR])
        self.assertEqual(["EULAR", "MTX"], ds)
        self.assertNotIn("CÂU HỎI VỀ", man)

    def test_the_chi_nhac_nhom_de_loai_ra_khong_phai_cau_tra_loi(self) -> None:
        ket = tdk.tra_chi_tiet("tăng huyết áp khi mang thai", DEM + [HA_TRU])[0]
        self.assertFalse([c["id"] for c in ket if c["_dung_y"]])

    def test_the_cho_nguoi_mang_thai_cua_benh_khac_thi_noi_ro(self) -> None:
        ds, man = hoi("tăng huyết áp thai kỳ", DEM + [LUPUS_HA, HA_DTD, HA_NHAT])
        self.assertEqual("LUPUS_HA", ds[0])
        self.assertIn("HA_DTD", ds)
        self.assertIn("thẻ đầu lấy từ chủ đề khác", man)

    def test_the_benh_khac_chi_ke_thai_ky_khong_vuot_len(self) -> None:
        thu_tu = [KHO[i]["id"] for i, _x in yd.xep("tăng huyết áp thai kỳ", KHO, list(range(len(KHO))), giu_het=True)]
        self.assertLess(thu_tu.index("HA_DTD"), thu_tu.index("HCQ_THAI"))
        self.assertEqual(["HA_THAI", "HA_DTD"], hoi("tăng huyết áp thai kỳ", KHO + [HA_THAI])[0])
        ds, man = hoi("tăng huyết áp thai kỳ", KHO)
        self.assertNotEqual("HCQ_THAI", ds[0])
        self.assertIn("CÂU HỎI VỀ NGƯỜI MANG THAI", man)
        self.assertFalse(yd.bang_cho_nhom(LUPUS, THAI))
        self.assertTrue(yd.bang_cho_nhom(BENH_MAN, THAI))

    def test_nguoi_tung_dai_thao_duong_thai_ky_khong_phai_dang_mang_thai(self) -> None:
        ds, man = hoi("đái tháo đường thai kỳ", DEM + [DTD_TUNG, DTD_MET])
        self.assertEqual("DTD_TUNG", ds[0])
        self.assertIn("CÂU HỎI VỀ NGƯỜI MANG THAI", man)
        self.assertEqual([], yd.cau_ve_nhom(the("X", HA, "x", "Hỏi về tránh thai. Người từng đái tháo đường thai kỳ thì thử sớm hơn."), THAI))

    def test_cau_loai_tru_khong_tinh_la_noi_ve_nhom(self) -> None:
        for cau, con in (("Ngoại lệ: người suy yếu, thai kỳ", False), ("Ở người không mang thai", False), ("Người chưa muốn có thai", False), ("Khi mang thai thì đổi thuốc", True)):
            with self.subTest(cau=cau):
                self.assertEqual(con, bool(THAI.search(yd._RE_LOAI_TRU.sub(" ", cau))))


class CauHoi(unittest.TestCase):
    def test_nhan_ra_nhom_trong_cau_hoi(self) -> None:
        for q, nhom in (("thuốc huyết áp khi mang thai", [THAI]), ("bà bầu bị hen", [THAI]), ("có bầu uống paracetamol", [THAI]), ("hen khi cho con bú", [BU]),
                        ("cho bú có uống được sertralin không", [BU]), ("nuôi con bằng sữa mẹ và methotrexat", [BU]), ("tăng huyết áp dùng thuốc gì", []), ("tránh thai ở người tăng huyết áp", [])):
            with self.subTest(q=q):
                self.assertEqual(nhom, yd.nhom_cam_thuoc(q))

    def test_cau_khong_hoi_nhom_thi_thu_tu_khong_doi(self) -> None:
        self.assertEqual("HA_DTD", hoi("tăng huyết áp kèm đái tháo đường dùng thuốc gì", KHO + [HA_THAI])[0][0])

    def test_tach_cau_nhan_chu_hoa_tieng_viet(self) -> None:
        self.assertEqual(["Dùng 2,5 mg.", "Đang mang thai: không dùng.", "Ưu tiên thuốc khác."], yd.tach_cau("Dùng 2,5 mg. Đang mang thai: không dùng.  Ưu tiên thuốc khác."))
        self.assertEqual(["Theo Bộ Y tế, tr. ba mươi."], yd.tach_cau("Theo Bộ Y tế, tr. ba mươi."))


if __name__ == "__main__":
    unittest.main()
