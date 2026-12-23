#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cùng một bệnh mà thẻ và người hỏi gọi hai tên (24/12/2026). Ngoại tuyến, thẻ giả, không PII.

Ca thật: nạp thử 386 thẻ của mười chủ đề mới trên bản sao sổ. Sổ đã có thẻ mà «đái máu vi thể» ra «chưa giám sát»; «hạ natri máu ngoại trú» ra nhãn
tramadol; «hạ kali máu» ra thẻ rà thuốc làm TĂNG kali. Mỗi ca dưới khoá một nguyên nhân."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import cham_tra_diem_kham as ch  # noqa: E402
import tra_diem_kham as tdk  # noqa: E402
import y_dinh_diem_kham as yd  # noqa: E402

_SO = [0]


def the(ma: str, dash: str, topic: str, rec: str = "", decision: str = "apply") -> dict:
    _SO[0] += 1
    return {"id": ma, "topic": topic, "pico_question": "", "recommendation": rec or topic, "decision": decision, "pico": {"population": ""}, "gradeLevel": "na",
            "provenance": "from_dashboard_master", "verification_status": "đã xác minh", "date_added": "2026-01-01", "source": {"title": dash, "pmid": str(9000 + _SO[0])}}


_BENH_DEM = ("Gút", "COPD", "Hen", "Loãng xương", "Trầm cảm", "Thiếu máu thiếu sắt", "Vảy nến", "Glôcôm", "Zona", "Sỏi thận", "Mày đay", "Parkinson")
DEM = [the("D%d%d" % (i, n), "%s — chẩn đoán và điều trị" % b, "%s: %s số %d" % (b, v, n)) for i, b in enumerate(_BENH_DEM)
       for n, v in enumerate(("tiêu chuẩn chẩn đoán", "thuốc khởi trị", "theo dõi định kỳ", "tư vấn lối sống", "chuyển chuyên khoa", "vì sao tái phát", "vị trí tổn thương"), 1)]
DIEN_GIAI = "Người lớn khám ngoại trú có natri hoặc kali máu bất thường: ngưỡng nào phải chuyển viện"
VAI = "Đau vai, đau cổ tay, đau gân cơ ở người lớn khám ngoại trú"
THAN = "Người lớn khám ngoại trú có hồng cầu hoặc đạm trong nước tiểu, thận đa nang"      # tên dashboard thật cũng không có chữ «đái máu»
GAN = "Men gan tăng, viêm gan C, xơ gan ở người lớn khám ngoại trú"
KHO = DEM + [
    the("TRAMADOL", "Đau mạn tính ở phòng khám", "Nhãn FDA tramadol: cảnh báo đóng khung nghiện, ức chế hô hấp; hội chứng serotonin; hạ natri máu; hạ đường huyết"),
    the("NATRI_MOI", DIEN_GIAI, "Hạ natri mới phát hiện, chưa đạt ngưỡng chuyển viện: lặp xét nghiệm, ngừng thuốc nghi ngờ rồi đo lại trong vòng một tuần"),
    the("NATRI_125", DIEN_GIAI, "Natri dưới 125 mmol/L, hoặc 125–129 mmol/L kèm triệu chứng: chuyển viện"),
    the("KALI_THUOC", DIEN_GIAI, "Trước khi đổi bữa ăn hay thêm thuốc hạ kali, rà năm nhóm thuốc làm tăng kali"),
    the("KALI_65", DIEN_GIAI, "Kali máu từ 6,5 mmol/L: chuyển viện ngay để đánh giá và điều trị"),
    the("KALI_BU", DIEN_GIAI, "Hạ kali: phân mức theo con số, bù bằng đường uống khi từ 2,5 mmol/L, dưới mức đó thì chuyển viện", "", "consider"),
    the("SZC", "Bệnh thận mạn kèm bệnh kết hợp", "Natri zirconium cyclosilicate — phân tích gộp 7 thử nghiệm: hạ kali máu hiệu quả, nhưng tăng nguy cơ phù", "", "consider"),
    the("AMYLOID", "Suy tim ở người cao tuổi", "ACC 2025: bệnh cơ tim amyloid — nghĩ tới khi có hội chứng ống cổ tay hai bên", "", "consider"),
    the("OCT_NEP", VAI, "Ống cổ tay nhẹ và vừa: nẹp cổ tay thẳng ban đêm 6 tuần là bước đầu", "", "consider"),
    the("KHUYU", VAI, "Khuỷu ngoài (khuỷu tennis): khoảng 9 trong 10 người tự khỏi sau một năm", "", "consider"),
    the("DAIMAU_1", THAN, "Đái máu vi thể dai dẳng không kèm đạm, đã loại ung thư: theo dõi mỗi năm một lần"),
    the("DAIMAU_2", THAN, "Hình ảnh đầu tay cho đái máu vi thể: siêu âm trước", "", "consider"),
    the("DAIMAU_3", THAN, "Từ 55 tuổi, đái máu vi thể còn lại sau khi cấy âm tính: chuyển tiết niệu", "", "consider"),
    the("DAM", THAN, "Đạm niệu do bệnh cầu thận: ức chế men chuyển tới liều tối đa dung nạp"),
    the("GANC_TRUOC", GAN, "Trước khi điều trị viêm gan C: thử viêm gan B, HIV, creatinin, thử thai"),
    the("GANB", "Viêm gan B mạn", "Viêm gan B mạn: ai cần điều trị"),
    the("HATN", "Tăng huyết áp ngoại trú", "Xác nhận chẩn đoán bằng huyết áp ngoài phòng khám: đo huyết áp tại nhà"),
    the("ABI", "Người lớn chưa có bệnh tim mạch", "Không làm điện tâm đồ, chỉ số huyết áp cổ chân – cánh tay, siêu âm đo độ dày nội trung mạc thường quy để chẩn đoán sớm",
        "Chỉ cần đo huyết áp và tính nguy cơ", "notyet"),
]


# Sổ thật có hơn 150 thẻ mang chữ «máu» và hơn 150 thẻ mang chữ «dài» (gấp dấu trùng «đái»): chỉ ở cỡ ấy chữ mơ hồ mới kéo cả câu về «chưa giám sát».
NHIEU_MAU = [the("M%d" % n, "Xét nghiệm thường quy", "Theo dõi máu dài hạn: ca số %d" % n) for n in range(160)]


def ma(q: str, kho: list[dict] | None = None) -> list[str]:
    return [x["id"] for x in tdk.tra_chi_tiet(q, KHO if kho is None else kho)[0]]


def bo(*ma_the: str) -> list[dict]:
    return [c for c in KHO if c["id"] not in ma_the]


class ChuTranTrongCauCoDau(unittest.TestCase):
    """«vi» trong «đái máu vi thể» gõ trần vì chữ ấy không có dấu, không phải vì người hỏi bỏ dấu."""

    def test_cau_co_dau_thi_chu_tran_la_chinh_no(self):
        self.assertIn("DAIMAU_1", ma("đái máu vi thể cần làm gì", KHO + NHIEU_MAU))
        self.assertNotIn("D07", ma("đái máu vi thể"), "«vị trí», «vì sao» không phải «vi»")

    def test_cau_go_khong_dau_van_theo_duong_cu(self):
        self.assertEqual([], ma("vi"), "một chữ mơ hồ gõ trần thì chưa đủ căn cứ")


class HaKaliKhacTangKali(unittest.TestCase):
    def test_hoi_ha_kali_khong_ra_the_tang_kali(self):
        ra = ma("hạ kali máu")
        self.assertEqual("KALI_BU", ra[0])
        self.assertFalse({"KALI_THUOC", "KALI_65", "SZC"} & set(ra), ra)

        self.assertEqual([], ma("hạ kali máu", bo("KALI_BU")), "không có thẻ hạ kali thì nói chưa có, không đưa thẻ tăng kali")

    def test_hoi_tang_kali_ra_the_co_nguong_va_the_ra_thuoc(self):
        ra = ma("tăng kali máu xử trí")
        self.assertTrue({"KALI_THUOC", "KALI_65"} & set(ra), ra)
        self.assertNotIn("KALI_BU", ra)
        self.assertEqual("KALI_65", ma("tăng kali máu xử trí", bo("KALI_THUOC", "SZC"))[0], "thẻ chỉ ghi con số «kali máu từ 6,5» vẫn là thẻ tăng kali")

    def test_chi_viet_lai_de_so(self):
        self.assertIn("chữa tăng kali máu", yd.them_ten_benh("thêm thuốc hạ kali"))
        self.assertEqual("hạ kali máu do lợi tiểu", yd.them_ten_benh("hạ kali do lợi tiểu"))
        self.assertEqual("kali từ 5,0 trở xuống", yd.them_ten_benh("kali từ 5,0 trở xuống"), "5,0 chưa phải tăng kali")
        self.assertEqual("đo natri niệu", yd.them_ten_benh("đo natri niệu"))


class HaiTenMotBenh(unittest.TestCase):
    def test_ha_natri_mau_dung_truoc_nhan_thuoc(self):
        ra = ma("hạ natri máu ngoại trú")
        self.assertIn(ra[0], ("NATRI_MOI", "NATRI_125"))
        self.assertEqual("NATRI_125", ma("hạ natri máu ngoại trú", bo("NATRI_MOI"))[0], "thẻ chỉ ghi «natri dưới 125» vẫn là thẻ hạ natri")

    def test_ong_co_tay_dung_truoc_the_tim(self):
        self.assertEqual("OCT_NEP", ma("hội chứng ống cổ tay điều trị")[0])

    def test_ten_thuong_dung_cua_nguoi_benh_va_ten_tieng_anh(self):
        self.assertIn("DAIMAU_1", ma("tiểu máu"))
        self.assertIn("DAM", ma("protein niệu"))
        self.assertEqual(["KHUYU"], ma("tennis elbow điều trị"))

    def test_chi_so_co_chan_canh_tay_khong_phai_do_huyet_ap(self):
        self.assertEqual("HATN", ma("đo huyết áp tại nhà để chẩn đoán")[0])

    def test_the_khong_bi_sua(self):
        for c in KHO:
            goc = c["topic"]
            yd.tieu_de_day_du(c)
            self.assertEqual(goc, c["topic"])


class NguoiLonTruocTreEm(unittest.TestCase):
    TRE = "Sốc phản vệ ở trẻ em — adrenalin tiêm bắp kịp thời"
    THEM = [the("PV_TRE", TRE, "Phản vệ: liều adrenalin cấp cứu ở trẻ nhỏ dưới 15 kg"),
            the("PV_LON", "Người lớn nói «tôi dị ứng thuốc» tại phòng khám", "Phản vệ từ độ II: tiêm bắp adrenalin ngay, 0,5–1 ml ống 1 mg/ml ở người lớn")]

    def test_khong_nhac_tre_em_thi_the_nguoi_lon_dung_truoc(self):
        ra = ma("phản vệ xử trí adrenalin", KHO + self.THEM)
        self.assertEqual("PV_LON", ra[0])
        self.assertIn("PV_TRE", ra, "chỉ xếp lùi, không giấu")

    def test_hoi_tre_em_thi_the_tre_em_dung_truoc(self):
        self.assertEqual("PV_TRE", ma("phản vệ ở trẻ em xử trí adrenalin", KHO + self.THEM)[0])
        # Thẻ chung hai lứa tuổi cũng trả lời được, nhưng thẻ viết riêng cho trẻ em sát câu hỏi hơn: không được bị lùi khi câu hỏi ĐÃ nhắc trẻ em.
        chung = the("PV_CHUNG", "Dị ứng thuốc ở người lớn và trẻ em", "Phản vệ ở trẻ em: xử trí bằng adrenalin tiêm bắp")
        ra = ma("phản vệ ở trẻ em xử trí adrenalin", KHO + [self.THEM[0], chung])
        self.assertIn("PV_CHUNG", ra)
        self.assertEqual("PV_TRE", ra[0])

    def test_the_viet_cho_ca_hai_lua_tuoi_khong_bi_lui(self):
        self.assertFalse(yd.rieng_tre_em(the("X", "Hen ở người lớn và trẻ em", "Hen: thuốc cắt cơn")))
        self.assertTrue(yd.rieng_tre_em(self.THEM[0]))


class BoVangHieuDungLacDe(unittest.TestCase):
    CAU = {"q": "viêm gan C", "ky_vong": "khong_tra_the_lac_de", "cam_tra_the_chua": ["viem gan b"]}

    def _loi(self, ma_the: str) -> list[str]:
        return ch.loi_vang(self.CAU, [c for c in KHO if c["id"] == ma_the])

    def test_the_ve_viem_gan_c_co_nhac_viem_gan_b_la_dung_de(self):
        self.assertEqual([], self._loi("GANC_TRUOC"))

    def test_the_chi_noi_ve_viem_gan_b_van_bi_bat(self):
        self.assertEqual(1, len(self._loi("GANB")))


if __name__ == "__main__":
    unittest.main()
