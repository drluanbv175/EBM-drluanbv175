#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bốn câu ra thẻ LẠC ĐỀ mà màn hình không báo (24/12/2026). Ngoại tuyến, thẻ giả theo tiêu đề thật, không PII.

Ca thật trên sổ 5.287 thẻ: «rối loạn cương dương» ra nhãn prazosin của chủ đề «Rối loạn stress sau sang chấn»; «rối loạn ăn uống» ra thẻ liệt dạ dày; «thuốc nam
và warfarin» ra thẻ gối heparin; «ra máu âm đạo» ra thẻ viêm âm đạo dù sổ có thẻ «Ra máu âm đạo sau 12 tháng mất kinh». Bác sĩ duyệt sửa: «Đồng ý, làm B»."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import tra_diem_kham as tdk  # noqa: E402
import y_dinh_diem_kham as yd  # noqa: E402
from test_tra_diem_kham_ten_khac_20261224 import DEM, NHIEU_MAU, the  # noqa: E402

PTSD = "Rối loạn stress sau sang chấn (PTSD) và rối loạn stress cấp ở người lớn khám ngoại trú"
LTD = "Ở phòng khám ngoại trú: nhận ra và điều trị lậu, chlamydia, giang mai, herpes, viêm âm đạo thế nào"
MK = "Ở phòng khám ngoại trú: nhận ra tiền mãn kinh và mãn kinh thế nào, ai nên dùng nội tiết"
HK = "Ở phòng khám ngoại trú: điều trị huyết khối tĩnh mạch sâu, thuyên tắc phổi thế nào cho an toàn"
KHO = DEM + [
    the("PRAZOSIN", PTSD, "Nhãn FDA prazosin: ngất sau liều đầu, cương đau dương vật kéo dài"),
    the("PTSD_NN", PTSD, "Rối loạn stress sau sang chấn: trị liệu tập trung sang chấn là lựa chọn đầu"),
    the("LIET_DD", "Rối loạn vận động dạ dày ở người lớn", "Liệt dạ dày vô căn: đánh giá dinh dưỡng, ưu tiên đường ăn uống"),
    the("VIEM_AD", LTD, "Viêm âm đạo do vi khuẩn hay tái phát: điều trị cả bạn tình nam giảm tái phát gần một nửa", "", "consider"),
    the("NAM_AD", LTD, "Nấm âm đạo tái phát: xác nhận bằng soi hoặc cấy"),
    the("RA_MAU", MK, "Ra máu âm đạo sau 12 tháng mất kinh: khám loại ung thư nội mạc trước, chưa cho nội tiết",
        "Khám mỏ vịt để xem chỗ chảy, rồi chuyển phụ sản trong vòng 2 tuần. Ra máu nhiều thì chuyển ngay"),
    the("GOI_HEPARIN", HK, "Khi phải dùng warfarin: gối heparin, giữ INR 2–3"),
    the("DOAC", HK, "Thuốc đầu tay là kháng đông uống trực tiếp, không phải warfarin"),
    the("THUOC_NAM", "Men gan tăng ở người lớn khám ngoại trú", "Thuốc nam và thảo dược: hỏi thẳng tên cây, vì có loại gây suy gan",
        "Hỏi tên cây, nơi mua, uống mấy tuần. Người bệnh gan mạn nên bỏ hẳn viên giảm cân thảo mộc", "consider"),
]

# Sổ thật có rất nhiều thẻ mang chữ «máu» và «bất thường»: chỉ ở cỡ ấy bộ khớp đầu mới đưa thẻ «ra máu» vào danh sách như trên sổ thật.
KHO_LON = KHO + NHIEU_MAU + [the("X%d" % n, "Tăng huyết áp ngoại trú", "Chỉ số bất thường số %d cần đo lại" % n) for n in range(40)]


def hoi(q: str, kho: list[dict] = KHO) -> tuple[list[str], list[str]]:
    ket = tdk.tra_chi_tiet(q, kho)[0]
    return [x["id"] for x in ket], tdk.dong_chua_dung_y(q, ket)


class LacDe(unittest.TestCase):
    def test_chu_chi_loai_benh_khong_phai_ten_benh(self) -> None:
        for q in ("rối loạn cương dương", "rối loạn ăn uống", "hội chứng Raynaud"):
            with self.subTest(q=q):
                ds, bao = hoi(q)
                self.assertTrue(not ds or bao, "ra %s mà không cảnh báo" % ds)

    def test_ten_benh_co_chu_loai_van_ra_dung_the(self) -> None:
        self.assertEqual("PTSD_NN", hoi("rối loạn stress sau sang chấn")[0][0])
        self.assertEqual([], hoi("rối loạn stress sau sang chấn")[1])

    def test_the_co_du_moi_tu_dung_truoc_the_thieu_mot_tu(self) -> None:
        for q in ("ra máu âm đạo bất thường", "ra máu âm đạo"):
            with self.subTest(q=q):
                self.assertEqual("RA_MAU", hoi(q, KHO_LON)[0][0])
        self.assertEqual({"VIEM_AD", "NAM_AD"}, set(hoi("viêm âm đạo tái phát", KHO_LON)[0]))

    def test_thuoc_nam_la_mot_khai_niem(self) -> None:
        for q in ("thuốc nam và warfarin", "đông y và warfarin", "thảo dược và warfarin"):
            with self.subTest(q=q):
                ds, bao = hoi(q)
                self.assertTrue(not ds or bao, "ra %s mà không cảnh báo" % ds)
        for q in ("thuốc nam", "thảo dược"):
            with self.subTest(q=q):
                self.assertEqual("THUOC_NAM", (hoi(q)[0] or [""])[0])
        for q in ("thuốc bắc", "thuốc đông y", "đông y", "thảo mộc", "y học cổ truyền"):
            with self.subTest(q=q):
                self.assertEqual(yd.tach("thuốc nam"), yd.tach(q))

    def test_thuoc_nam_gioi_khong_phai_thuoc_nam(self) -> None:
        self.assertNotIn("thảodược", yd._thay_viet("thuốc nam giới"))
        self.assertIn("thảodược", yd._thay_viet("thuốc nam"))

    def test_ten_bang_chi_trung_chu_chi_loai_thi_khong_phai_cung_benh(self) -> None:
        cm = yd.ChiMucChuDe(KHO, 1)
        for q, khop in (("rối loạn cương dương", False), ("rối loạn stress", True)):
            with self.subTest(q=q):
                self.assertEqual(khop, bool(yd._khop_ten(yd.phan_y(q), cm.ten[PTSD], cm, 1, set())[0]))

    def test_go_tro_chu_chi_loai_thi_khong_the_nao_dung_y(self) -> None:
        for q in ("rối loạn", "hội chứng"):
            with self.subTest(q=q):
                self.assertFalse([1 for _i, x in yd.xep(q, KHO, list(range(len(KHO))), giu_het=True) if x["_dung_y"]])

    def test_man_hinh_khong_in_tu_dan(self) -> None:
        self.assertNotIn("thảodược", yd.chu_nguoi_hoi("thuốc nam", 0).values())
        the_dau = tdk.tra_chi_tiet("thuốc nam", KHO)[0][0]
        self.assertFalse([x for x in the_dau["_khop"] if "thảodược" in x])


if __name__ == "__main__":
    unittest.main()
