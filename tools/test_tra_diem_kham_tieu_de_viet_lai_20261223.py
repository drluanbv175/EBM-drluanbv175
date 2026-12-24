#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tiêu đề thẻ được viết lại ở bản nối tiếp không được làm mất câu trả lời (23/12/2026). Ngoại tuyến, thẻ giả, không PII.

Ca thật: nạp thử 35 dashboard nối tiếp trên bản sao sổ, 1.224 thẻ đổi chữ ⇒ bộ vàng 80 → 78/80, «sai mà không nói» 5 → 9 câu. Mỗi ca dưới đây dùng tiêu
đề MỚI của thẻ thật, kèm thẻ từng đứng nhầm chỗ, và khoá một nguyên nhân."""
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


def the(ma: str, dash: str, topic: str, rec: str = "", decision: str = "apply", qt: str = "") -> dict:
    _SO[0] += 1
    return {"id": ma, "topic": topic, "pico_question": "", "recommendation": rec or topic, "decision": decision, "pico": {"population": qt}, "gradeLevel": "mod",
            "provenance": "from_dashboard_master", "verification_status": "đã xác minh", "date_added": "2026-01-01", "source": {"title": dash, "pmid": str(8000 + _SO[0])}}


# Thẻ đệm cho các từ có độ hiếm giống sổ thật.
_BENH_DEM = ("Gút", "COPD", "Hen", "Loãng xương", "Trầm cảm", "Thiếu máu thiếu sắt", "Vảy nến", "Glôcôm", "Zona", "Sỏi thận", "Mày đay", "Parkinson")
DEM = [the("D%d%d" % (i, n), "%s — chẩn đoán và điều trị" % b, "%s: %s số %d" % (b, v, n)) for i, b in enumerate(_BENH_DEM)
       for n, v in enumerate(("tiêu chuẩn chẩn đoán", "thuốc khởi trị", "theo dõi định kỳ", "tư vấn lối sống", "chuyển chuyên khoa"), 1)]
SUYTIM = "Người suy tim ở phòng khám: chẩn đoán thế nào, dùng thuốc gì"
CANH = "Bệnh lý mạch máu não & động mạch cảnh — phân tầng, dự phòng"
CHIDUOI = "Bệnh động mạch chi dưới (PAD) ở người lớn khám ngoại trú — ai cần đo ABI"
DONGKINH = "Động kinh ở người lớn khám ngoại trú — định nghĩa và phân loại"
LYDO = "Lý do khám ngoại trú thường gặp ở người lớn — tiếp cận chẩn đoán"
DENGUE = the("DENGUE", LYDO, "WHO 2025, bệnh do muỗi truyền (Dengue, chikungunya, Zika, sốt vàng) thể nhẹ: bù nước uống theo phác đồ, hạ sốt bằng paracetamol",
             "Xử trí như Dengue, chỉ dùng paracetamol", "consider")
KHO = DEM + [
    the("EMPEROR", SUYTIM, "Empagliflozin giảm nhập viện ở suy tim phân suất tống máu trên 40% (EMPEROR-Preserved)", "Kê empagliflozin 10 mg mỗi ngày"),
    the("ESC2023", SUYTIM, "ESC 2023 Focused Update — thuốc ức chế SGLT2 loại I cho mọi kiểu hình phân suất tống máu (suy tim phân suất tống máu bảo tồn không còn trơ)",
        "Kê dapagliflozin hoặc empagliflozin cho mọi người suy tim có triệu chứng"),
    the("SHIFT", SUYTIM, "Ivabradin giảm nhập viện khi nhịp xoang còn từ 70 lần/phút dù đã dùng chẹn beta tối đa (SHIFT)", "Bắt đầu 5 mg hai lần mỗi ngày", "consider"),
    the("INTERACT3", "Xuất huyết não tự phát — xử trí cấp", "Gói chăm sóc tích hợp INTERACT3 cải thiện kết cục chức năng", "Hạ huyết áp sớm, kiểm soát glucose và sốt; điều trị xuất huyết não"),
    the("CANH_CO", CANH, "Hẹp động mạch cảnh 50–99% có triệu chứng: tái thông sớm, ưu tiên bóc nội mạc", "CEA trong 14 ngày; CAS cho giải phẫu khó"),
    the("CANH_KHONG", CANH, "Hẹp động mạch cảnh từ 70% chưa có triệu chứng: stent kèm nội khoa giảm đột quỵ, bóc nội mạc chưa rõ lợi ích (CREST-2)", "Có thể bàn đặt stent", "consider"),
    the("CANH_70", "Bệnh ĐM cảnh do xơ vữa: tầm soát, điều trị nội khoa tối ưu & tái thông", "Lựa chọn CEA vs CAS/TCAR: tuổi >70 ưu tiên CEA", "", "consider"),
    the("BANCHAN", CHIDUOI, "Bệnh động mạch chi dưới: khám bàn chân ở mỗi lần khám và đánh giá toàn diện ít nhất mỗi năm", "Cởi giày tất, xem kẽ ngón"),
    the("ABI", CHIDUOI, "ABI là xét nghiệm đầu tay, không xâm nhập, để tìm bệnh động mạch chi dưới (ESC 2024, loại I)"),
    the("KHANGTHUOC", DONGKINH, "Động kinh kháng thuốc: đã dùng đúng và đủ hai phác đồ mà vẫn còn cơn (ILAE 2010)", "Đã thử đủ 2 thuốc phù hợp"),
    the("TRANGTHAI", DONGKINH, "Trạng thái động kinh co giật: benzodiazepin là điều trị ban đầu, tiêm bắp midazolam"),
    the("DAUTAY", DONGKINH, "Thuốc đầu tay cho động kinh cục bộ: lamotrigin hoặc levetiracetam", "Động kinh cục bộ mới chẩn đoán: lamotrigin hoặc levetiracetam"),
    the("PHAUTHUAT", DONGKINH, "Động kinh thuỳ thái dương kháng thuốc: phẫu thuật là khuyến cáo mạnh"),
    the("STENT_RIENG", "Điều trị rung nhĩ ở người có stent động mạch vành: phác đồ kháng huyết khối", "Rung nhĩ + hội chứng vành mạn được đặt stent: aspirin một tuần, rồi kháng đông + clopidogrel tới 6 tháng"),
    the("STENT_KHAC", "Bệnh mạch vành: chẩn đoán và điều trị", "Rung nhĩ sau đặt stent: rút phối hợp kháng đông và kháng tiểu cầu xuống 1 tháng giảm chảy máu", "", "consider"),
    the("OSA_THA", "Ngưng thở khi ngủ ở người lớn khám ngoại trú — ai cần đánh giá", "Tăng huyết áp kháng trị kèm ngưng thở khi ngủ: CPAP hạ khoảng 5/4 mmHg huyết áp 24 giờ", "", "consider"),
    the("MTX_CUM", "Viêm khớp dạng thấp: bắt đầu thuốc gì, khi nào đổi thuốc", "Tạm ngừng methotrexat ngay sau khi tiêm vắc xin giúp vắc xin hiệu quả hơn", "", "consider"),
    the("LUNG", LYDO, "Hướng dẫn đa ngành 2026, đau lưng cấp dưới 6 tuần: không chụp phim thường quy", "", "consider"),
    DENGUE,
]


def ma(q: str, kho: list[dict] | None = None) -> list[str]:
    return [x["id"] for x in tdk.tra_chi_tiet(q, KHO if kho is None else kho)[0]]


def dau(q: str, kho: list[dict] | None = None) -> str:
    return (ma(q, kho) or [""])[0]


class TenKhacCuaCungMotDieu(unittest.TestCase):
    def test_dengue_va_sot_xuat_huyet_la_mot_benh(self):
        for q in ("sốt xuất huyết dengue ngoại trú dấu hiệu cảnh báo", "sốt xuất huyết điều trị ngoại trú", "sot xuat huyet dieu tri tai nha", "dengue điều trị"):
            self.assertEqual("DENGUE", dau(q), q)

    def test_so_khong_co_the_dengue_thi_khong_dua_the_xuat_huyet_nao_ra_nhu_dap_an(self):
        kho = [c for c in KHO if c["id"] != "DENGUE"]
        for q in ("sốt xuất huyết điều trị ngoại trú", "sot xuat huyet dieu tri"):
            self.assertFalse([x["id"] for x in tdk.tra_chi_tiet(q, kho)[0] if x["_dung_y"]], q)

    def test_kieu_hinh_suy_tim_ghi_bang_con_so(self):
        self.assertEqual(["EMPEROR"], ma("suy tim phân suất tống máu bảo tồn empagliflozin"))
        self.assertIn("giảm", yd._thay_viet("phân suất tống máu từ 35% trở xuống"))
        for s in ("phân suất tống máu từ 40% trở xuống", "phân suất tống máu từ 50% trở xuống", "phân suất tống máu ≤40%"):
            self.assertNotIn("bảo tồn", yd._thay_viet(s), s)

    def test_nhip_xoang_tu_70_la_nhip_nhanh_trong_suy_tim(self):
        self.assertEqual("SHIFT", dau("suy tim nhịp nhanh dùng ivabradine"))

    def test_ngung_va_ngung_co_dau_huyen_la_mot(self):
        self.assertEqual("MTX_CUM", dau("viêm khớp dạng thấp tiêm vắc xin có ngưng methotrexate không"))
        self.assertIn("ngưng thở", yd._thay_viet("ngưng thở khi ngủ"))

    def test_dau_that_lung_la_dau_lung(self):
        self.assertEqual("LUNG", dau("đau thắt lưng cấp có nên chụp phim"))


class DungNguoiBenh(unittest.TestCase):
    def test_khong_trieu_chung_khong_ra_the_cua_nguoi_co_trieu_chung(self):
        ra = ma("hẹp động mạch cảnh không triệu chứng đặt stent hay mổ")
        self.assertEqual("CANH_KHONG", (ra or [""])[0])
        self.assertNotIn("CANH_CO", ra)

    def test_co_trieu_chung_khong_ra_the_cua_nguoi_khong_trieu_chung(self):
        """Luật phải ĐỐI XỨNG: bản sửa đầu chỉ chặn một chiều nên câu «có triệu chứng» nhận thẻ CREST-2 của người chưa có triệu chứng."""
        self.assertEqual("CANH_CO", dau("hẹp động mạch cảnh có triệu chứng"))
        for q in ("hẹp động mạch cảnh có triệu chứng", "hẹp động mạch cảnh có triệu chứng mổ hay đặt stent", "hep dong mach canh co trieu chung"):
            self.assertNotIn("CANH_KHONG", [x["id"] for x in tdk.tra_chi_tiet(q, KHO)[0] if x["_dung_y"]], q)
        self.assertNotIn("CANH_CO", [x["id"] for x in tdk.tra_chi_tiet("hep dong mach canh khong trieu chung", KHO)[0] if x["_dung_y"]])

    def test_so_chi_co_the_cua_nhom_nguoc_lai_thi_khong_moi_the_ay_vao(self):
        for co, q in (("CANH_KHONG", "hẹp động mạch cảnh có triệu chứng khi nào mổ"), ("CANH_CO", "hẹp động mạch cảnh không triệu chứng có cần mổ")):
            self.assertEqual([], ma(q, DEM + [c for c in KHO if c["id"] == co]), q)

    def test_nhom_trieu_chung_doc_dung_cach_viet(self):
        for s, mong in (("Hẹp CÓ triệu chứng 50–69%", {"co"}), ("người KHÔNG triệu chứng", {"khong"}), ("chưa có triệu chứng", {"khong"}), ("không có triệu chứng", {"khong"}),
                        ("có/không triệu chứng", {"co", "khong"}), ("có hoặc không có triệu chứng", {"co", "khong"}), ("co trieu chung", {"co"}),
                        ("viêm gan có triệu chứng gì", set()), ("trào ngược có triệu chứng không", set()), ("giảm triệu chứng", set())):
            self.assertEqual(mong, set(yd.nhom_trieu_chung(s)), s)

    def test_tieu_de_khong_noi_nhom_thi_doc_quan_the_cua_the(self):
        """Thẻ khác nhóm mà bộ khớp cũ đưa sang vẫn hiện, nhưng phải mang cờ chưa đúng ý."""
        for qt, dung in (("Người hẹp động mạch cảnh chưa có triệu chứng", False), ("Người hẹp động mạch cảnh có triệu chứng", True), ("Người lớn", True)):
            kho = DEM + [the("CREST", CANH, "Hẹp động mạch cảnh: đặt stent kèm nội khoa giảm đột quỵ", "Bàn đặt stent; hỏi triệu chứng", qt=qt)]
            ra = [x["id"] for x in tdk.tra_chi_tiet("hẹp động mạch cảnh có triệu chứng đặt stent", kho)[0] if x["_dung_y"]]
            self.assertEqual(["CREST"] if dung else [], ra, qt)

    def test_con_so_phan_tram_khong_phai_tuoi(self):
        self.assertEqual("CANH_70", dau("hẹp động mạch cảnh trên 70 tuổi mổ hay đặt stent"))
        self.assertTrue(yd._nhac_tuoi("Người ≥70 tuổi", {"70"}))
        for s in ("hẹp từ 70% trở lên", "liều 70 mg", "nhịp 70 lần/phút", "LDL 1,70", "170 người"):
            self.assertFalse(yd._nhac_tuoi(s, {"70"}), s)

    def test_benh_khang_thuoc_khong_tra_loi_cau_chon_thuoc_lan_dau(self):
        ra = ma("động kinh mới chẩn đoán chọn thuốc")
        self.assertEqual("DAUTAY", (ra or [""])[0])
        self.assertEqual("PHAUTHUAT", dau("động kinh kháng thuốc khi nào phẫu thuật"))
        self.assertTrue(tdk.tra_chi_tiet("động kinh kháng thuốc khi nào phẫu thuật", KHO)[0][0]["_dung_y"])


    def test_hoi_chung_ve_benh_thi_the_khang_thuoc_va_trang_thai_dong_kinh_khong_dung_dau(self):
        self.assertEqual("DAUTAY", dau("động kinh điều trị"))
        self.assertNotIn("KHANGTHUOC", ma("động kinh dùng thuốc gì"))
        self.assertEqual("TRANGTHAI", dau("trạng thái động kinh xử trí"))

    def test_moi_chan_doan_la_hoi_thuoc_dau_tay(self):
        for q in ("động kinh mới chẩn đoán chọn thuốc", "tăng huyết áp mới được chẩn đoán chọn thuốc gì", "dong kinh moi chan doan"):
            self.assertTrue(yd._RE_HOI_DAU_TAY.search(q), q)
        kho = KHO + [the("SANAD", DONGKINH, "SANAD II — động kinh cục bộ: levetiracetam không đạt không-kém-hơn lamotrigin về lui bệnh 12 tháng",
                         "Lamotrigin là lựa chọn đầu tay ở động kinh cục bộ mới chẩn đoán", "consider"),
                     the("PHUNU", DONGKINH, "Phụ nữ dùng thuốc chống động kinh cảm ứng men: chọn vòng tránh thai", "Tránh thuốc uống phối hợp; chọn vòng tránh thai")]
        self.assertNotIn("PHUNU", ma("động kinh mới chẩn đoán chọn thuốc", kho))


class DungViecDangHoi(unittest.TestCase):
    def test_kham_lai_moi_nam_khong_phai_chan_doan(self):
        self.assertEqual("ABI", dau("bệnh động mạch chi dưới chẩn đoán"))
        self.assertNotIn("chan_doan", yd._vi_tri_y("đánh giá toàn diện ít nhất mỗi năm"))
        self.assertIn("chan_doan", yd._vi_tri_y("đánh giá xơ hoá gan bằng FIB-4"))

    def test_goi_dich_danh_cpap_thi_the_ve_cpap_la_cau_tra_loi(self):
        ra = tdk.tra_chi_tiet("ngưng thở khi ngủ kèm tăng huyết áp kháng trị dùng CPAP", KHO)[0]
        self.assertEqual("OSA_THA", ra[0]["id"] if ra else "")
        self.assertTrue(ra[0]["_dung_y"])

    def test_goi_ten_thuoc_van_thay_ten_dashboard_noi_dung_benh(self):
        """Câu có chữ «chống đông» từng làm bộ xếp bỏ qua chữ «rung nhĩ», «stent» nằm ngay ở tên dashboard."""
        self.assertEqual(["STENT_RIENG"], ma("rung nhĩ đặt stent uống thuốc chống đông thế nào"))


class BoCham(unittest.TestCase):
    def test_vac_xin_viet_co_hay_khong_gach_noi_la_mot(self):
        for nhan in ("(?i)vắc xin", "(?i)vắc-xin"):
            for chu in ("Tiêm vắc-xin cúm", "Tiêm vắc xin cúm"):
                self.assertTrue(ch._thoa(the("X", "Viêm khớp dạng thấp", chu), {"dashboard": "(?i)viêm khớp", "the": nhan}), (nhan, chu))
        self.assertFalse(ch._thoa(the("X", "Viêm khớp dạng thấp", "Tiêm cúm"), {"dashboard": "(?i)viêm khớp", "the": "(?i)vắc xin"}))


if __name__ == "__main__":
    unittest.main()
