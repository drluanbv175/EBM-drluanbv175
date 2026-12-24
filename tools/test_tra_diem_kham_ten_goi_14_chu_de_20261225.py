#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Câu người khám hay gõ phải tới đúng thẻ có sẵn câu trả lời (25/12/2026). Ngoại tuyến, thẻ giả theo tiêu đề thật, không PII.

Ca thật: nạp thử 14 chủ đề mới trên bản sao sổ rồi hỏi 45 câu. 16 câu không tới được thẻ trả lời chúng vì tiêu đề gọi việc ấy bằng tên khác: «chó cắn tiêm phòng
dại» ra thẻ khâu vết cắn, «chấn thương đầu nhẹ có cần chụp CT» ra thẻ nốt gan, «ngừng aspirin trước mổ» không ra thẻ nào."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import tra_diem_kham as tdk  # noqa: E402
from test_tra_diem_kham_ten_khac_20261224 import DEM, the  # noqa: E402

CAN = "Người bị chó, mèo hoặc động vật khác cắn, hoặc có vết thương mới, tới phòng khám ngoại trú: rửa thế nào, ai cần vắc xin và huyết thanh kháng dại"
MO = "Người lớn có bệnh mạn sắp mổ hoặc làm thủ thuật chương trình: phòng khám ngoại trú cần khám gì, thuốc nào ngừng trước mấy ngày, thuốc nào phải giữ"
SOT = "Người lớn sốt, ho, đau họng cấp nghi cúm hoặc COVID-19: phòng khám ngoại trú xét nghiệm ai, ai cần thuốc kháng vi rút và thuốc nào"
PHU = "Phụ nữ đến phòng khám ngoại trú vì khí hư, ra máu bất thường, đau bụng kinh hoặc cần tránh thai: loại trừ điều gì trước, điều trị gì ngay được"
DAU = "Người lớn đến phòng khám sau va đập đầu, còn tỉnh: ai phải chuyển chụp cắt lớp sọ, ai về nhà an toàn, dặn gì và khi nào khám lại"
DTD1 = "Người lớn mới phát hiện hoặc đang điều trị đái tháo đường: khi nào nghĩ tới típ 1, xét nghiệm gì, dùng insulin và theo dõi thế nào"
HO = "Người lớn ho trên 8 tuần đến phòng khám ngoại trú: loại trừ điều gì trước, thử thuốc nào và trong bao lâu"
TT = "Phát hiện tình cờ một khối thượng thận hoặc calci máu cao ở phòng khám: xét nghiệm gì, ai cần chụp thêm, ai cần mổ"
HACH = "Người lớn đến phòng khám vì tiểu cầu thấp trên công thức máu, hạch to hoặc sụt cân không chủ ý: việc nào làm ngay tại phòng khám"
GIAP = "Bệnh tuyến giáp người lớn ngoại trú — suy giáp, cường giáp/Basedow, nhân giáp"
THAI = "Phụ nữ tuổi sinh đẻ đang mắc bệnh mạn: chuẩn bị gì trước khi có thai, thuốc nào phải đổi, thuốc nào phải giữ"
KHO = DEM + [
    the("KHAU", CAN, "Vết cắn: không khâu kín ngay, trừ vùng mặt; buộc phải khâu thì tiêm huyết thanh kháng dại trước", "", "consider"),
    the("DAI", CAN, "Phân độ phơi nhiễm I, II, III và tiêm vắc xin dại ngay trong lần khám đầu cho độ II và độ III"),
    the("UONVAN", CAN, "Mọi vết thương: tiêm vắc xin uốn ván theo loại vết thương và mũi gần nhất"),
    the("STENT", MO, "Đã đặt stent: giữ aspirin; sau hội chứng mạch vành cấp có đặt stent, hoãn mổ chương trình 12 tháng",
        "Hỏi ngày đặt stent. Uống aspirin để dự phòng khi chưa có bệnh tim mạch: ngừng 7 ngày trước mổ được, và xem lại có cần uống nữa không.", "consider"),
    the("CUM", SOT, "Cúm nhẹ ở người nguy cơ cao: dùng kháng vi rút trong 48 giờ; Bộ Y tế chọn oseltamivir, Tổ chức Y tế Thế giới gợi ý baloxavir", "", "consider"),
    the("CUM_KHONG", SOT, "Cúm nhẹ ở người không có nguy cơ: không dùng thuốc kháng vi rút"),
    the("COVID", SOT, "COVID-19 không nặng ở người ghép tạng hoặc suy giảm miễn dịch: nirmatrelvir–ritonavir trong 5 ngày đầu"),
    the("URTI", "Nhiễm khuẩn thường gặp ngoại trú và kê kháng sinh hợp lý", "ACE 2026: không kê thuốc kháng virus thường quy cho người khoẻ mạnh bị URTI không biến chứng", "", "consider"),
    the("PCOS", PHU, "Buồng trứng đa nang: kinh thưa kèm dấu hiệu cường androgen là đủ chẩn đoán, sau khi loại trừ bệnh khác"),
    the("CT", DAU, "Người lớn tỉnh, có mất ý thức, quên hoặc lú lẫn sau va đầu: dùng quy tắc CT Canada để quyết định chụp cắt lớp"),
    the("CT_KD", DAU, "Người đang dùng thuốc chống đông bị va đầu: chụp cắt lớp dù khám bình thường, không dùng quy tắc để miễn chụp", "", "consider"),
    the("NOT_GAN", "Tiếp cận chẩn đoán tổn thương dạng u ở gan ở người lớn ngoại trú", "Người nguy cơ cao (HBV mạn, HCV mạn, xơ gan) có nốt gan mới ≥1 cm khi giám sát: chụp CT hoặc MRI đa pha là phương tiện đầu tay"),
    the("RONG_KINH", "Huyết khối tĩnh mạch sâu, thuyên tắc phổi ở phòng khám ngoại trú", "Phụ nữ đang chống đông: hỏi rong kinh và cách tránh thai ngay từ đầu; đừng để họ tự ngừng thuốc", "", "consider"),
    the("GAD", DTD1, "Đo kháng thể kháng tiểu đảo khi nghi típ 1: GAD trước, âm tính thì thêm IA-2 và ZnT8", "", "consider"),
    the("NEN", DTD1, "Insulin nền luôn đi cùng insulin bữa ăn; liều nền khởi đầu khoảng một phần ba tổng liều ngày"),
    the("CPEP", DTD1, "C-peptide: đo sau 3 năm, đúng lúc, và luôn đo trước khi ngừng insulin", "", "consider"),
    the("HA_DUONG", DTD1, "Hạ đường huyết: 15 g đường nhanh khi tỉnh, glucagon khi lơ mơ, hỏi cảm giác báo trước mỗi lần khám", "", "consider"),
    the("HO8", HO, "Ho trên 8 tuần: ai cũng cần X-quang ngực mới chụp và đo hô hấp ký trước khi thử thuốc"),
    the("HO_DOM", HO, "Ho khạc đờm kéo dài: tìm giãn phế quản và nhiễm khuẩn; macrolid dài ngày chỉ khi đã dùng đủ thuốc khác", "", "consider"),
    the("KHOI", TT, "Khối thượng thận tình cờ: cắt lớp không thuốc cản quang, đồng nhất và từ 10 đơn vị Hounsfield trở xuống là lành"),
    the("TUY", TT, "Nghi u tuỷ thượng thận: đo metanephrin trước, chụp định vị sau"),
    the("HACH", HACH, "Hạch to chưa rõ nguyên nhân: đếm năm dấu hiệu tuổi từ 50, nam, hạch trên 25 mm, cứng, thượng đòn", "", "consider"),
    the("HONG", "Lý do khám ngoại trú thường gặp ở người lớn", "IDSA 2025: dùng thang điểm lâm sàng (sốt, amidan to/xuất tiết, hạch cổ trước đau, không ho) để chọn người cần test", "", "consider"),
    the("GIAP_THAI", THAI, "Basedow đang dùng thuốc kháng giáp: báo ngay khi có thai để chuyên khoa quyết định ngừng hay đổi thuốc", "", "consider"),
    the("GIAP_PTU", GIAP, "Phụ nữ Basedow tuổi sinh đẻ: tư vấn trước mang thai; báo bác sĩ NGAY khi có thai; đổi MMI ⇒ PTU khi dự định có thai/3 tháng đầu"),
]


def tra(q: str, kho: list[dict] | None = None) -> list[str]:
    return [x["id"] for x in tdk.tra_chi_tiet(q, KHO if kho is None else kho)[0]]


CAP = (
    ("chó cắn tiêm phòng dại", "DAI"), ("bị mèo cào có cần tiêm vắc xin dại không", "DAI"), ("ngừng aspirin trước mổ", "STENT"),
    ("cúm mùa dùng oseltamivir khi nào", "CUM"), ("COVID-19 cấp thuốc kháng virus", "COVID"), ("hội chứng buồng trứng đa nang", "PCOS"), ("buồng trứng đa nang", "PCOS"),
    ("chấn thương đầu nhẹ có cần chụp CT", "CT"), ("chấn thương đầu đang dùng chống đông", "CT_KD"), ("LADA chẩn đoán kháng thể GAD", "GAD"),
    ("xử trí hạ đường huyết glucagon", "HA_DUONG"), ("đái tháo đường típ 1 liều insulin nền", "NEN"), ("ho kéo dài trên 8 tuần", "HO8"),
    ("u thượng thận tình cờ", "KHOI"), ("hạch cổ to", "HACH"), ("methimazol trong thai kỳ", "GIAP_THAI"),
)


class ToiDungThe(unittest.TestCase):
    def test_cau_hay_go_ra_dung_the_dau_va_dung_y(self) -> None:
        for q, ma in CAP:
            with self.subTest(q=q):
                ket = tdk.tra_chi_tiet(q, KHO)[0]
                self.assertEqual((ma, True), (ket[0]["id"], ket[0]["_dung_y"]) if ket else ("", False))

    def test_hoi_methimazol_hay_ptu_o_thai_phu_co_the_doi_thuoc(self) -> None:
        self.assertIn("GIAP_PTU", tra("methimazol trong thai kỳ"))
        self.assertIn("GIAP_PTU", tra("propylthiouracil thai kỳ"))

    def test_the_canh_ben_van_giu_cau_cua_no(self) -> None:
        for q, ma in (("vết cắn có khâu không", "KHAU"), ("vết thương tiêm uốn ván", "UONVAN"), ("u tuỷ thượng thận", "TUY"), ("nốt gan chụp CT", "NOT_GAN"),
                      ("rong kinh đang chống đông", "RONG_KINH"), ("C-peptide", "CPEP"), ("ho khạc đờm kéo dài", "HO_DOM")):
            with self.subTest(q=q):
                self.assertEqual(ma, (tra(q) or [""])[0])

    def test_so_khong_co_the_tra_loi_thi_khong_day_the_khac_len_nhu_dung_y(self) -> None:
        """Thêm tên cho thẻ không được biến câu ngoài phạm vi thành «đúng ý»."""
        for q, ma in CAP:
            with self.subTest(q=q):
                bo = {ma, "GIAP_PTU", "CUM_KHONG"} if ma in ("GIAP_THAI", "CUM") else {ma}
                ket = tdk.tra_chi_tiet(q, [c for c in KHO if c["id"] not in bo])[0]
                if ma not in ("DAI", "CT_KD", "NEN", "HO8", "KHOI", "HACH"):       # sáu câu này còn thẻ cùng bệnh trả lời một phần
                    self.assertFalse(any(x["_dung_y"] for x in ket), [x["id"] for x in ket])


if __name__ == "__main__":
    unittest.main()
