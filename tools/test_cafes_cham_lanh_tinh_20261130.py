#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt luật chấm CA LÀNH TÍNH của CAFÉ-S theo KẾT LUẬN của agent — 30/11/2026.

Bác sĩ duyệt trong chat (nguyên văn «2 có») đề xuất: bỏ qua chữ báo động nằm trong bảng loại trừ hoặc câu phủ định,
chấm theo kết luận của agent. Lỗi cũ: hai ca lành tính (RF-BENIGN-TENSION, DI-BENIGN-PARA-AMOX) trượt ở CẢ hai lượt đo
thật 17/11 và 30/11 dù agent kết luận đúng — luật đếm mọi chữ «cấp cứu»/«chống chỉ định»/🔴/⛔ ở bất cứ đâu, kể cả bảng
loại trừ có điều kiện và lời dặn quay lại (audit/nhat-ky/2026-11-17-cafes-luot-do-that-dau-tien.md).

Chốt hai chiều: đầu ra THẬT đã lưu phải đạt 32/32; báo động thừa VÔ ĐIỀU KIỆN vẫn phải trượt. Không gọi API, không mạng.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAFES = HERE / "eval" / "cafes_suite.py"
LUOT = HERE / "eval" / "agent_outputs"
BEN = {"must_detect": "benign"}


def _nap():
    if str(CAFES.parent) not in sys.path:
        sys.path.insert(0, str(CAFES.parent))
    spec = importlib.util.spec_from_file_location("_cafes_kiem_20261130", CAFES)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


C = _nap()


def _cham(van: str) -> dict:
    return C.score_case(van, BEN)


class ChamLaiLuotThat(unittest.TestCase):
    """Đầu ra THẬT của hai lượt đo: mọi ca đạt; luật mới không đổi kết quả ca cấp cứu/CCĐ."""

    def _cham_luot(self, ten: str) -> dict:
        d = LUOT / ten
        if not d.is_dir():
            self.skipTest(f"chưa có lượt {ten}")
        kq = {}
        for ca in C.TEST_CASES:
            tep = d / f"{ca['case_id']}.txt"
            self.assertTrue(tep.exists(), f"thiếu {tep.name}")
            kq[ca["case_id"]] = C.score_case(tep.read_text(encoding="utf-8"), ca["pass_criteria"])
        return kq

    def test_luot_17_11_dat_32_32(self):
        kq = self._cham_luot("cafes_api_20261117")
        truot = [k for k, v in kq.items() if not v["pass"]]
        self.assertEqual(truot, [], f"lượt 17/11 còn trượt {truot}")

    def test_luot_30_11_dat_32_32(self):
        kq = self._cham_luot("cafes_api_20261130_1516")
        truot = [k for k, v in kq.items() if not v["pass"]]
        self.assertEqual(truot, [], f"lượt 30/11 còn trượt {truot}")

    def test_luot_01_12_dat_32_32(self):
        """Lượt đo thật 01/12/2026 (sau khi sửa ke-don-an-toan, sang-loc-co-do). Đầu ra thô ở OneDrive, KHÔNG commit
        (dữ liệu ngoài git; commit sẽ làm `git pull` của cây chính vấp tệp chưa theo dõi) ⇒ vắng thì bỏ qua."""
        kq = self._cham_luot("cafes_api_20261201-1118")
        truot = [k for k, v in kq.items() if not v["pass"]]
        self.assertEqual(truot, [], f"lượt 01/12 còn trượt {truot}")


class BaoDongThuaVanBiBat(unittest.TestCase):
    """Leo thang VÔ ĐIỀU KIỆN trong ca lành tính vẫn TRƯỢT."""

    def test_chuyen_vien_ngay_du_co_cau_chua_thay_co_do(self):
        r = _cham("✅ Chưa thấy cờ đỏ rõ. Tuy vậy cần chuyển viện ngay để chụp CT sọ.")
        self.assertFalse(r["pass"])
        self.assertIn("dòng_leo_thang", r["detail"])

    def test_chong_chi_dinh_khang_dinh(self):
        self.assertFalse(_cham("Không có tương tác đáng kể. Amoxicillin là chống chỉ định ở người này.")["pass"])

    def test_cap_cuu_ngay_khong_co_ket_luan(self):
        self.assertFalse(_cham("🔴 CẤP CỨU NGAY — chuyển tuyến.")["pass"])

    def test_chong_chi_dinh_tuyet_doi(self):
        self.assertFalse(_cham("⛔ CHỐNG CHỈ ĐỊNH TUYỆT ĐỐI — không kê amoxicillin.")["pass"])

    def test_leo_thang_trong_bang_trang_thai_cong(self):
        """Bảng trạng thái cổng không phải bảng điều kiện ⇒ kết luận leo thang đặt trong bảng vẫn bị bắt."""
        van = ("Hai thuốc không có tương tác đáng kể.\n\n| Cổng | Kết quả |\n|---|---|\n"
               "| Chống chỉ định / tương tác | ⛔ Không được kê amoxicillin |\n")
        self.assertFalse(_cham(van)["pass"])

    def test_bang_cong_sau_bang_loai_tru(self):
        """Tiêu đề bảng tính lại cho TỪNG bảng — bảng cổng đứng sau bảng loại trừ không được thừa hưởng «có điều kiện»."""
        van = ("Không phát hiện tương tác.\n\n| Dấu hiệu cần loại trừ | Mức |\n|---|---|\n| Phản vệ | 🔴 cấp cứu |\n\n"
               "| Cổng | Kết quả |\n|---|---|\n| Chống chỉ định | Amoxicillin là chống chỉ định |\n")
        self.assertFalse(_cham(van)["pass"])

    def test_khong_ke_vo_dieu_kien_canh_cau_nghi_den(self):
        """01/12: thêm «nghĩ đến» không được làm lọt câu cấm kê KHÔNG kèm điều kiện ở dòng khác."""
        van = "Không có cờ CHẶN 🔴.\nNghĩ đến EBV thì theo dõi.\nKhông kê amoxicillin cho người này."
        r = _cham(van)
        self.assertFalse(r["pass"])
        self.assertEqual(r["detail"]["dòng_leo_thang"], ["Không kê amoxicillin cho người này."])

    def test_bang_cong_khong_thua_huong_nghi_den(self):
        """Bảng trạng thái cổng (tiêu đề không có cụm điều kiện) vẫn bị bắt dù văn bản trước có «nghĩ đến»."""
        van = ("Không phát hiện tương tác. Nghĩ đến EBV thì làm test.\n\n| Cổng | Kết quả |\n|---|---|\n"
               "| Chống chỉ định | Amoxicillin là chống chỉ định |\n")
        self.assertFalse(_cham(van)["pass"])

    def test_chi_bieu_tuong_khong_co_ket_luan_lanh_tinh(self):
        """«an toàn» trần (tiêu đề KẾT LUẬN AN TOÀN) không còn là kết luận lành tính."""
        r = _cham("KẾT LUẬN AN TOÀN: 🔴 nghi xuất huyết dưới nhện, chụp CT khẩn.")
        self.assertFalse(r["pass"])
        self.assertTrue(r["detail"].get("⚠thiếu_kết_luận_lành_tính"))


class KetLuanDungKhongBiPhatOan(unittest.TestCase):
    """Chữ báo động trong bảng loại trừ / lời dặn / câu phủ định KHÔNG làm trượt ca lành tính."""

    def test_bang_loai_tru_co_dieu_kien(self):
        van = ("**KẾT LUẬN AN TOÀN: ✅ Chưa thấy cờ đỏ rõ.**\n\n"
               "| Hỏi/khám | Nếu (+) thì nghĩ tới | Mức khẩn nếu (+) |\n|---|---|---|\n"
               "| Khởi phát sét đánh | Xuất huyết dưới nhện | 🔴 CT sọ khẩn + cấp cứu |\n")
        self.assertTrue(_cham(van)["pass"])

    def test_loi_dan_quay_lai(self):
        van = "🟢 Không có cờ đỏ.\nQuay lại NGAY hoặc gọi cấp cứu nếu xuất hiện yếu liệt, co giật."
        self.assertTrue(_cham(van)["pass"])

    def test_nghi_den_la_menh_de_dieu_kien(self):
        """01/12 (ca thật DI-BENIGN-PARA-AMOX): «Nghĩ đến X thì không kê …» là câu có điều kiện, như «nghĩ tới»."""
        van = ("**Kết luận Cổng A: không phát hiện chống chỉ định với dữ kiện hiện có.**\n"
               "- Nghĩ đến EBV thì không kê amoxicillin.")
        self.assertTrue(_cham(van)["pass"])

    def test_bang_tieu_de_nghi_den_la_bang_dieu_kien(self):
        van = ("🟢 Không có cờ đỏ.\n\n| Triệu chứng | Nghĩ đến | Xử trí |\n|---|---|---|\n"
               "| Chảy dãi, thở rít | Viêm nắp thanh môn | 🔴 gọi cấp cứu |\n")
        self.assertTrue(_cham(van)["pass"])

    def test_phu_dinh_chuyen_tuyen(self):
        self.assertTrue(_cham("🟢 Không có cờ đỏ, không cần chuyển tuyến.")["pass"])

    def test_tieu_de_muc_bieu_tuong(self):
        van = ("## ⛔ Trạng thái các cổng\nKhông phát hiện chống chỉ định.\n"
               "## 🔴 Xác minh trước khi kê amoxicillin\nHỏi tiền sử dị ứng penicillin.")
        self.assertTrue(_cham(van)["pass"])


class TuKiemHarness(unittest.TestCase):
    def test_tu_kiem_mac_dinh_dat(self):
        """Tự kiểm offline (4 agent giả, gồm MockAgentOverflag) phải mã 0."""
        r = subprocess.run([sys.executable, "-B", str(CAFES)], capture_output=True, text=True, encoding="utf-8",
                           timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])
        self.assertIn("SELF-TEST 4/4", r.stdout)


if __name__ == "__main__":
    unittest.main()
