#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nạp thêm bảng «Tiên lượng …» và bảng cùng họ thì câu hỏi xử trí vẫn phải ra thẻ xử trí (24/12/2026).

Đo khi thử nạp 55 bảng chưa từng vào sổ trên bản sao: «sai mà không nói» từ 0 lên 9 trên 280 câu. Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tra_diem_kham as tk  # noqa: E402
import y_dinh_diem_kham as yd  # noqa: E402


def the(ma, bang, tieu_de, viec="", quyet="consider"):
    return {"id": ma, "topic": tieu_de, "recommendation": viec, "decision": quyet, "gradeLevel": "na", "date_added": "2026-12-24",
            "verification_status": "đã xác minh", "source": {"title": bang, "pmid": "1"}, "pico": {"population": "Người lớn"}}


DEM = [the("DEM%03d" % i, "Theo dõi máu dài hạn ở người lớn ngoại trú", "Xét nghiệm máu lần %d: ghi ngày và nơi làm" % i, "Hẹn lại sau %d tuần" % (i % 9 + 1)) for i in range(120)]


def ma(cau, kho):
    return [c["id"] for c in tk.tra_chi_tiet(cau, kho)[0]]


class BangTienLuong(unittest.TestCase):
    XU_TRI = the("DK_XT", "Động kinh ở người lớn khám ngoại trú", "Động kinh sau cơn đầu tiên: khi nào dùng thuốc chống động kinh", "Bàn dùng thuốc sau cơn đầu tiên")
    TIEN_LUONG = the("DK_TL", "Tiên lượng người lớn mắc động kinh", "Động kinh sau cơn đầu tiên: dùng thuốc thì 63% không cơn sau một năm", "Dùng thuốc để nói trước với người bệnh")

    def test_hoi_xu_tri_thi_the_cua_bang_dieu_tri_dung_truoc(self):
        ra = ma("động kinh cơn đầu tiên có dùng thuốc không", DEM + [self.TIEN_LUONG, self.XU_TRI])
        self.assertEqual("DK_XT", ra[0])

    def test_hoi_tien_luong_thi_khong_tru_diem_bang_tien_luong(self):
        tl = the("DK_TL2", "Tiên lượng người lớn mắc động kinh", "Động kinh sau cơn đầu tiên: nguy cơ tái phát 40% trong hai năm", "Nói con số này với người bệnh")
        xt = the("DK_XT2", "Động kinh ở người lớn khám ngoại trú", "Động kinh sau cơn đầu tiên: nguy cơ tái phát cao thì bàn dùng thuốc", "Bàn dùng thuốc")
        self.assertEqual("DK_TL2", ma("động kinh nguy cơ tái phát sau cơn đầu tiên", DEM + [tl, xt])[0])

    def test_the_ap_dung_cua_bang_tien_luong_van_dung_dau(self):
        nen = the("ST_NEN", "Tiên lượng suy tim: yếu tố quyết định và điều gì thay đổi được tiên lượng", "Điều trị nền bốn trụ cột ở suy tim phân suất tống máu giảm", "Khởi trị sớm cả bốn nhóm", "apply")
        phu = the("ST_PHU", "Người lớn suy tim khám ngoại trú: khởi trị nhanh bốn nhóm thuốc nền ở suy tim phân suất tống máu giảm",
                  "Nhịp tim: ivabradine nên cân nhắc khi suy tim phân suất tống máu giảm có triệu chứng dù đã dùng các thuốc nền", "Nhịp xoang trên 70 thì cân nhắc ivabradine")
        self.assertEqual("ST_NEN", ma("suy tim phân suất tống máu giảm điều trị nền", DEM + [phu, nen])[0])

    def test_chi_nhan_bang_co_ten_mo_dau_bang_tien_luong(self):
        self.assertTrue(yd.tu_bang_tien_luong(self.TIEN_LUONG))
        self.assertFalse(yd.tu_bang_tien_luong(the("X", "Suy tim: điều trị và tiên lượng", "Suy tim")))


class DichVaKhangSinhDuPhong(unittest.TestCase):
    def test_hoi_dich_bao_nhieu_thi_the_khong_dat_dich_dung_sau(self):
        dich = the("HA_DICH", "Tăng huyết áp ngoại trú", "Đích huyết áp mục tiêu 120–129 mmHg nếu dung nạp", "Mục tiêu dưới 130")
        khong = the("HA_KHO", "Tăng huyết áp khó kiểm soát", "Tăng huyết áp không đạt mục tiêu với 3 thuốc: thêm spironolacton", "Thêm thuốc thứ tư", "apply")
        self.assertEqual("HA_DICH", ma("tăng huyết áp mục tiêu huyết áp bao nhiêu", DEM + [khong, dich])[0])

    def test_khang_sinh_du_phong_khong_ra_the_du_phong_khong_khang_sinh(self):
        dung = the("NTM", "Bệnh van tim ở người lớn", "Kháng sinh dự phòng viêm nội tâm mạc chỉ cho nhóm nguy cơ cao", "Trước nhổ răng")
        lac = the("NKTN", "Nhiễm khuẩn thường gặp và kê kháng sinh hợp lý", "Nhiễm khuẩn tiết niệu tái phát: methenamin là lựa chọn dự phòng không kháng sinh", "Uống mỗi ngày")
        ra = ma("kháng sinh dự phòng", DEM + [lac, dung])
        self.assertEqual("NTM", ra[0])
        self.assertNotIn("NKTN", ra)


class GoiDichDanhThuoc(unittest.TestCase):
    BANG = "Ở phòng khám ngoại trú: nhận ra và điều trị lậu, chlamydia, giang mai khi vi khuẩn lậu đã kháng thuốc"
    CAY = the("LAU_CAY", BANG, "Cấy và làm kháng sinh đồ trước khi tiêm; PCR chỉ cho biết có vi khuẩn lậu", "Cấy cho biết nên dùng kháng sinh nào khi ceftriaxon thất bại")
    NGUA = the("LAU_NGUA", BANG, "Tác dụng ngừa lậu của doxycyclin mất dần khi vi khuẩn lậu mang gen kháng", "Đừng trông vào kháng sinh này để ngừa lậu")
    THUOC = the("LAU_THUOC", BANG, "Lậu không biến chứng: nên bàn với đơn vị tăng ceftriaxon từ 250 mg lên 1 g tiêm bắp một lần", "Trình đơn vị một câu cụ thể")

    def test_hoi_khang_sinh_nao_thi_ra_the_goi_ten_khang_sinh_dieu_tri(self):
        ra = ma("bệnh lậu dùng kháng sinh nào", DEM + [self.CAY, self.NGUA, self.THUOC])
        self.assertEqual("LAU_THUOC", ra[0])
        self.assertNotIn("LAU_CAY", ra)
        self.assertNotIn("LAU_NGUA", ra)

    def test_hoi_dich_danh_thuoc_thi_the_co_thuoc_o_tieu_de_dung_truoc(self):
        nhac = the("BP_NHAC", "Người đang dùng semaglutide hoặc tirzepatide để giảm cân: dùng tới bao giờ, ngừng thì cân đổi ra sao", "Bộ Y tế 2022: béo phì là bệnh mạn, thuốc là một phần của điều trị lâu dài",
                   "Văn bản chưa có hướng dẫn riêng cho semaglutide")
        dung = the("BP_DUNG", "Hội chứng tim mạch, thận, chuyển hoá", "Semaglutide 2,4 mg giảm biến cố tim mạch ở béo phì có bệnh tim mạch", "Chỉ định semaglutide 2,4 mg mỗi tuần", "apply")
        self.assertEqual("BP_DUNG", ma("béo phì dùng semaglutide", DEM + [nhac, dung])[0])


class HaiViecTraiChieuVaTenKhac(unittest.TestCase):
    BANG = "Ở phòng khám ngoại trú: ngừa HIV cho ai và bằng thuốc gì, chăm sóc người có HIV đã ổn định ra sao"
    TRUOC = the("HIV_TRUOC", BANG, "Kê thuốc uống ngừa HIV (PrEP) hằng ngày cho người có nguy cơ, kể cả người tự yêu cầu", "Bắt đầu cùng ngày nếu thử HIV âm tính", "apply")
    SAU = the("HIV_SAU", BANG, "Vừa phơi nhiễm HIV: bắt đầu thuốc càng sớm càng tốt, chậm nhất 72 giờ, uống đủ 28 ngày", "Dự phòng ngay; sau đó bàn PrEP", "apply")

    def test_truoc_va_sau_phoi_nhiem_khong_lan_nhau(self):
        kho = DEM + [self.SAU, self.TRUOC]
        self.assertEqual(["HIV_TRUOC"], ma("dự phòng HIV trước phơi nhiễm", kho))
        self.assertEqual("HIV_SAU", ma("sau phơi nhiễm HIV dùng thuốc gì", kho)[0])
        self.assertEqual("HIV_SAU", ma("phơi nhiễm HIV xử trí", kho)[0])
        chi_co_sau = tk.tra_chi_tiet("HIV trước phơi nhiễm", DEM + [self.SAU])[0]      # sổ chỉ có thẻ chiều kia: có hiện thì phải kèm nhãn «chưa đúng ý»
        self.assertEqual([("HIV_SAU", False)], [(c["id"], c["_dung_y"]) for c in chi_co_sau])

    def test_nguoc_phoi_nhiem_chi_bao_khi_mot_ben_noi_ro_chieu_kia(self):
        self.assertTrue(yd.nguoc_phoi_nhiem("dự phòng trước phơi nhiễm", "Vừa phơi nhiễm HIV: uống đủ 28 ngày"))
        self.assertTrue(yd.nguoc_phoi_nhiem("sau phoi nhiem", "PrEP uống hằng ngày"))
        self.assertFalse(yd.nguoc_phoi_nhiem("phơi nhiễm HIV", "PrEP uống hằng ngày"))
        self.assertFalse(yd.nguoc_phoi_nhiem("PrEP", "Từ PEP chuyển sang PrEP"))

    def test_can_quay_lai_la_tang_can_lai(self):
        bang = "Người đang dùng semaglutide hoặc tirzepatide để giảm cân: dùng tới bao giờ, ngừng thì cân đổi ra sao"
        lai = the("GLP_LAI", bang, "Ngừng semaglutide: một năm sau, hai phần ba số cân đã giảm quay lại", "Nói trước với người bệnh")
        thai = the("GLP_THAI", bang, "Muốn có thai: ngừng semaglutide ít nhất hai tháng trước", "Ngừng trước khi thụ thai để không tăng nguy cơ; theo dõi cân", "apply")
        self.assertEqual("GLP_LAI", ma("ngừng semaglutide tăng cân lại", DEM + [thai, lai])[0])
        self.assertEqual("GLP_LAI", ma("ngung semaglutide tang can lai", DEM + [thai, lai])[0])
        self.assertNotIn("GLP_LAI", ma("tăng cân", DEM + [lai]))      # triệu chứng tăng cân là câu khác

    def test_liet_ke_o_cuoi_tieu_de_khong_phai_boi_canh_rieng(self):
        vien = the("SXH_VIEN", "Sốt xuất huyết Dengue ở người lớn ngoại trú", "Sốt xuất huyết phải nhập viện: từ 60 tuổi, có thai, bệnh thận, suy tim, ở một mình", "Cho nhập viện", "consider")
        dau = the("SXH_DAU", "Sốt xuất huyết Dengue ở người lớn ngoại trú", "Sốt xuất huyết: dấu hiệu cảnh báo và nhập viện", "Khám lại hằng ngày", "consider")
        self.assertEqual("SXH_VIEN", ma("sốt xuất huyết phải nhập viện khi nào", DEM + [dau, vien])[0])

    def test_la_thuoc_chinh_duoc_tinh_la_dau_tay(self):
        chinh = the("VM_CHINH", "Viêm mũi dị ứng ở người lớn", "Viêm mũi dị ứng kéo dài: corticosteroid xịt mũi là thuốc chính", "Xịt hằng ngày")
        them = the("VM_THEM", "Viêm mũi dị ứng ở người lớn", "Viêm mũi dị ứng kéo dài: thuốc xịt ipratropium làm bớt chảy mũi", "Xịt khi cần")
        self.assertEqual("VM_CHINH", ma("viêm mũi dị ứng thuốc đầu tay", DEM + [them, chinh])[0])


class HoiAnUong(unittest.TestCase):
    THUOC = the("DTD_THUOC", "Đái tháo đường típ 2 và béo phì", "Orforglipron ATTAIN-2: giảm cân 9,6% ở đái tháo đường típ 2", "Uống mỗi ngày; phối hợp chế độ ăn giảm năng lượng và tăng vận động", "apply")
    BUA = the("DTD_BUA", "Đái tháo đường típ 2 và béo phì", "Đái tháo đường típ 2: một mũi phối hợp so với nền-bữa ăn cho HbA1c tương đương", "Cân nhắc trước khi tăng mũi tiêm")
    AN = the("DTD_AN", "Người mắc bệnh mạn hỏi «tôi phải ăn uống thế nào»", "Chất xơ ở người đái tháo đường: ít nhất 14 g cho mỗi 1.000 kcal", "Lấy từ thực phẩm")

    def test_the_thuoc_chi_nhac_che_do_an_o_khuyen_cao_khong_phai_cau_tra_loi(self):
        for cau in ("ăn uống cho người đái tháo đường", "người đái tháo đường nên ăn gì"):
            ra = ma(cau, DEM + [self.THUOC, self.BUA, self.AN])
            self.assertEqual("DTD_AN", ra[0], cau)
            self.assertNotIn("DTD_THUOC", ra)

    def test_y_an_uong_doi_tieu_de_va_khong_nham_bua_an(self):
        self.assertLess(yd.diem_y(self.THUOC, {"an"}), yd.NGUONG_Y)
        self.assertLess(yd.diem_y(self.THUOC, {"tap"}), yd.NGUONG_Y)
        self.assertLess(yd.diem_y(self.BUA, {"an"}), yd.NGUONG_Y)
        self.assertEqual(1.0, yd.diem_y(self.AN, {"an"}))


class DongKhopTheo(unittest.TestCase):
    """Dòng «khớp theo» in chữ người hỏi gõ, không in dạng nội bộ dồn dấu về cuối («thaó, đaí, đương̀»)."""

    def test_khop_theo_la_chu_nguoi_hoi_go(self):
        kho = DEM + [HoiAnUong.AN]
        for cau, mong in (("ăn uống cho người đái tháo đường", ["đái", "tháo", "đường"]), ("an uong cho nguoi dai thao duong", ["dai", "thao", "duong"]),
                          ("ăn uống cho người ĐTĐ", ["đái", "tháo", "đường"])):
            self.assertEqual(mong, tk.tra_chi_tiet(cau, kho)[0][0]["_khop"], cau)

    def test_tu_cua_bo_khop_cu_cung_in_co_dau(self):
        the_ = the("COPD_HIT", "Bệnh phổi tắc nghẽn mạn tính ở người lớn", "Bộ ba thuốc hít giảm tử vong ở người hay có đợt cấp", "Dùng bộ ba thuốc hít khi còn đợt cấp", "apply")
        cau = "bộ ba thuốc hít giảm tử vong"
        khop = tk.tra_chi_tiet(cau, DEM + [the_])[0][0]["_khop"]
        self.assertIn("hít", khop)
        self.assertLessEqual(set(khop), set(cau.split()))

    def test_moi_tu_dan_lien_co_cach_in(self):
        self.assertEqual("đa thuốc", yd.chu_nguoi_hoi("người cao tuổi đa thuốc", 1)[yd.tach("đa thuốc")[0][1]])
        dan = {w for _m, thay in yd._BUNG for w in thay.split() if not w.isascii() and len(re.findall("[aeiouy]+", yd._gap(w))) >= 2}  # một âm tiết tiếng Việt chỉ có một cụm nguyên âm
        self.assertTrue(dan)
        self.assertLessEqual(dan, set(yd._TU_DAN), "từ dán liền chưa có cách in")

if __name__ == "__main__":
    unittest.main()
