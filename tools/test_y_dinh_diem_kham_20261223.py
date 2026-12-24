#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tầng chủ đề và ý định của tra điểm khám (`y_dinh_diem_kham.py`, 23/12/2026). Ngoại tuyến, thẻ giả, không PII.

Ca thật trên sổ 3.705 thẻ: «lao tiềm ẩn điều trị thế nào» ra thẻ SÀNG LỌC lao; «tăng huyết áp mới chẩn đoán chọn thuốc gì» ra nhãn một thuốc trầm cảm
của chủ đề đau đầu; thẻ đầu chỉ đúng 25/50 câu thường gặp. Mỗi lớp dưới đây khoá một nguyên nhân."""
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

_SO = [0]


def the(dash: str, topic: str, rec: str = "", decision: str = "apply", qt: str = "", muc: str = "mod") -> dict:
    _SO[0] += 1
    return {"id": "T%d" % _SO[0], "topic": topic, "pico_question": "", "recommendation": rec or topic, "decision": decision, "pico": {"population": qt},
            "provenance": "from_dashboard_master", "verification_status": "đã xác minh", "date_added": "2026-01-01", "source": {"title": dash, "pmid": str(9000 + _SO[0])}, "gradeLevel": muc}


# Thẻ đệm: cho các từ trong câu hỏi độ hiếm giống sổ thật (kho vài thẻ thì từ nào cũng «phổ biến»).
_BENH_DEM = ("Gút", "COPD", "Hen", "Loãng xương", "Trầm cảm", "Thiếu máu thiếu sắt", "Vảy nến", "Glôcôm", "Zona", "Sỏi thận", "Động kinh", "Parkinson")
DEM = [the("%s — chẩn đoán và điều trị" % b, "%s: %s số %d" % (b, v, n)) for b in _BENH_DEM for n, v in enumerate(("tiêu chuẩn chẩn đoán", "thuốc khởi trị", "theo dõi định kỳ", "tư vấn lối sống", "chuyển chuyên khoa"), 1)]

LAO = "Lao và lao tiềm ẩn — sàng lọc, điều trị"
THA = "Tăng huyết áp — chẩn đoán và điều trị"
DAUDAU = "Đau đầu — migraine và đau đầu căng thẳng"
MASLD = "Gan nhiễm mỡ (MASLD) — chẩn đoán và điều trị"
HKTM = "Huyết khối tĩnh mạch sâu — chẩn đoán và điều trị"
MANKINH = "Mãn kinh — triệu chứng vận mạch và nội tiết"
VKDT = "Viêm khớp dạng thấp — điều trị theo đích"
KHO = DEM + [
    the(LAO, "Sàng lọc lao tiềm ẩn bằng IGRA trước khi dùng thuốc sinh học"),
    the(LAO, "Lao tiềm ẩn: phác đồ 3HP hoặc 4R là lựa chọn ưu tiên", "Điều trị lao tiềm ẩn bằng isoniazid–rifapentin 3 tháng", "consider"),
    the(THA, "Tăng huyết áp không biến chứng: khởi trị bằng phối hợp liều cố định hai thuốc", "Ức chế men chuyển hoặc ức chế thụ thể cùng chẹn calci"),
    the(THA, "Đích huyết áp tâm thu 120–129 mmHg ở người dung nạp được"),
    the(THA, "Tăng huyết áp ở người từ 85 tuổi: khởi trị một thuốc, liều thấp", "Tăng liều chậm", "consider", muc="low"),
    the(DAUDAU, "Nhãn FDA venlafaxine: theo dõi vì làm tăng huyết áp", "Đo huyết áp trước và trong khi dùng venlafaxine cho người tăng huyết áp mới chẩn đoán"),
    the(MASLD, "Gan nhiễm mỡ: FIB-4 là bước đầu đánh giá xơ hoá gan", "Tính FIB-4 cho người có nguy cơ", qt="Người lớn béo phì, đái tháo đường típ 2 hoặc tiền đái tháo đường"),
    the(HKTM, "Huyết khối tĩnh mạch sâu nguy cơ thấp: điều trị tại nhà", "Dùng kháng đông đường uống trực tiếp"),
    the(HKTM, "Huyết khối tĩnh mạch sâu có yếu tố khởi phát: điều trị kháng đông trong 3 tháng", "Ngừng sau 3 tháng", "consider"),
    the(MANKINH, "Mãn kinh: nội tiết cho bốc hoả khi không có chống chỉ định", "Dùng estrogen cho người dưới 60 tuổi"),
    the(MANKINH, "Mãn kinh: chống chỉ định của nội tiết gồm ung thư vú và huyết khối", "Không dùng nội tiết", "consider"),
    the(VKDT, "Viêm khớp dạng thấp: methotrexat là thuốc nền tảng", "Khởi trị methotrexat sớm"),
    the(VKDT, "Viêm khớp dạng thấp thất bại với methotrexat: thêm thuốc sinh học", "Thêm bDMARD hoặc ức chế JAK", "consider"),
]


def dau(q: str, kho: list[dict] | None = None) -> dict:
    ket, _ = tdk.tra_chi_tiet(q, KHO if kho is None else kho)
    return ket[0] if ket else {}


def gap(q: str) -> list[str]:
    return [x[0] for x in yd.phan_y(q)["nd"]]


class CachVietKhacNhau(unittest.TestCase):
    # Mỗi mẫu ở `_BUNG` phải có ít nhất một câu mẫu ở đây; mỗi nhánh của mẫu nên có một câu.
    MAU = ("suy tim điều trị ban đầu", "suy tim dieu tri ban dau", "ĐTĐ", "đtđ típ 2", "THA", "NMCT", "nmct cũ", "VKDT", "HATT", "HATTr", "ĐM cảnh", "NCT", "KS", "BTM", "CKD", "PAD", "type 2", "tuýp 2", "týp 2", "tip 2", "typ 2", "vắc xin", "vắc-xin", "vaccine",
           "vacxin", "chống đông", "fibromyalgia", "nhồi máu phổi", "thuyên tắc phổi", "gan nhiễm mỡ", "MASLD", "NAFLD", "xử lí", "H. pylori", "pylori", "HP dạ dày", "khởi đầu", "HCC",
           "ung thư biểu mô tế bào gan", "ung thư tế bào gan", "đa thuốc", "đa bệnh lý", "đa bệnh", "mỡ máu", "cholesterol máu", "LDL-C", "LDLC", "ldl", "SGLT2i", "SGLT-2", "SGLT2",
           "chóng mặt tư thế kịch phát lành tính", "BPPV", "hẹp chủ", "hẹp van động mạch chủ", "hở chủ", "hẹp hai lá", "hở van ba lá", "phì đại tuyến tiền liệt", "u xơ tuyến tiền liệt",
           "phì đại lành tính tuyến tiền liệt", "đau thần kinh sau zona", "ba thành phần", "ba thuốc hít", "thở oxy", "liệu pháp oxy", "uống nhiều thuốc", "dùng nhiều loại thuốc", "nhiều thuốc cùng lúc",
           "cách hồi", "tăng nhẹ", "hơi tăng", "tiểu đường", "cao huyết áp", "tai biến não", "tai biến mạch máu não", "cluster headache", "đau đầu chuỗi", "đa xơ cứng", "viêm động mạch thái dương",
           "liệu pháp nhận thức hành vi", "trị liệu nhận thức–hành vi", "mổ", "nhổ răng", "thủ thuật nha khoa", "thủ thuật răng", "đặt stent", "stenting", "hẹp khít", "van khít", "ngừng thở",
           "corticoid dạng hít", "corticosteroid hít", "lipoprotein(a)", "Lipoprotein (a)", "Lp(a)", "huyết áp thấp",
           "Dengue", "tạm ngưng thuốc", "đau thắt lưng", "bóc nội mạc", "bệnh động mạch cảnh", "bệnh ĐM cảnh",
           "phân suất tống máu trên 40%", "phân suất tống máu ≤35%", "phân suất tống máu từ 35% trở xuống", "LVEF ≥50%", "LVEF <40%", "nhịp xoang còn từ 70 lần/phút", "nhịp xoang trên 70/phút",
           "tăng cân lại", "lên cân trở lại", "số cân đã giảm quay lại", "cân tăng lại", "tang can lai",
           "thuốc nam", "thuốc bắc", "thuốc đông y", "đông y", "thuốc y học cổ truyền", "y học cổ truyền", "thảo dược", "thảo mộc", "hen phế quản", "hen suyễn", "chụp cắt lớp vi tính", "chụp cắt lớp mạch vành", "chụp CT")

    def test_moi_mau_bung_co_dau_hieu(self):
        thieu = [m.pattern for m, _r in yd._BUNG if not any(m.search(s) for s in self.MAU)]
        self.assertEqual(thieu, [], "mẫu mới ở _BUNG chưa có câu mẫu — thêm câu, rồi thêm dấu hiệu ở _DAU_HIEU")
        for s in self.MAU:
            het = s
            for mau, thay in yd._BUNG:
                het = mau.sub(thay, het)
            self.assertEqual(yd._thay_viet(s), yd._RE_VIET_TAT.sub(lambda m: yd._VIET_TAT[m.group(0)], het), "«%s» bị bỏ qua vì thiếu dấu hiệu" % s)

    def test_hai_cach_goi_mot_benh_la_mot(self):
        for a, b in (("nhồi máu phổi", "PE"), ("tiểu đường típ 2", "ĐTĐ type 2"), ("cao huyết áp", "THA"), ("methotrexate", "methotrexat"), ("hoá trị", "hóa trị"), ("trào ngược dạ dày thực quản", "GERD")):
            self.assertEqual(yd.tach(a), yd.tach(b), (a, b))

    def test_viet_tat_hai_nghia_giu_nguyen_khi_o_nghia_kia(self):
        self.assertIn("thuyên tắc phổi", yd._thay_viet("PE nguy cơ thấp: điều trị ngoại trú"))
        self.assertNotIn("thuyên tắc phổi", yd._thay_viet("PTSD: PE hoặc CPT là liệu pháp hàng đầu"))
        self.assertNotIn("lo âu", yd._thay_viet("kháng thể GAD, IA-2, ZnT8"))
        self.assertIn("lo âu", yd._thay_viet("GAD: SSRI"))


    def test_lipoprotein_a_khong_tach_thanh_chu_a(self):
        self.assertEqual(yd.tach("Lp(a)"), yd.tach("lipoprotein(a)"))
        self.assertEqual(1, len(yd.tach("lipoprotein(a)")))

    def test_huyet_ap_thap_la_tinh_trang_khong_phai_dich(self):
        self.assertIn("huyếtápthấp", yd._thay_viet("huyết áp thấp xử trí"))
        for s in ("đích huyết áp thấp cho người 80 tuổi", "mục tiêu huyết áp thấp", "huyết áp thấp hơn 130/80", "tăng huyết áp nguy cơ thấp"):
            self.assertNotIn("huyếtápthấp", yd._thay_viet(s), s)


class PhanYDinh(unittest.TestCase):
    def test_chu_chi_y_dinh_khong_phai_ten_benh(self):
        for q in ("lao tiềm ẩn điều trị thế nào", "lao tiem an dieu tri the nao"):
            self.assertEqual(yd.phan_y(q)["y"], {"dieu_tri"}, q)
            self.assertEqual(gap(q), ["lao", "tiem", "an"], q)

    def test_moi_chan_doan_khong_phai_hoi_chan_doan(self):
        self.assertEqual(yd.phan_y("tăng huyết áp mới chẩn đoán chọn thuốc gì")["y"], {"thuoc"})
        self.assertIn("chan_doan", yd.phan_y("lao phổi chẩn đoán thế nào")["y"])

    def test_tuoi_la_mo_ta_nguoi_benh(self):
        pt = yd.phan_y("tăng huyết áp người trên 85 tuổi dùng thuốc gì")
        self.assertEqual(pt["tuoi"], {"85"})
        self.assertNotIn("85", [x[0] for x in pt["nd"]])
        self.assertNotIn("tren", [x[0] for x in pt["nd"]])

    def test_ha_la_dong_tu_hay_mot_phan_ten_benh(self):
        self.assertNotIn("ha", gap("hạ acid uric mục tiêu"))
        self.assertIn("ha", gap("hạ đường huyết xử trí"))

    def test_hut_thuoc_la_khong_bi_nuot(self):
        self.assertIn("thuoc", gap("cai thuốc lá"))
        self.assertNotIn("thuoc", gap("thuốc cho gút"))

    def test_so_mui_tiem_la_du_phong(self):
        self.assertIn("du_phong", yd.phan_y("viêm gan B tiêm mấy mũi")["y"])


class TenDashboardDangCauHoi(unittest.TestCase):
    TEN = "Ở phòng khám ngoại trú: nhận ra và điều trị lao tiềm ẩn thế nào; khi nào chuyển tuyến?"

    def test_noi_kham_khong_phai_ten_benh(self):
        self.assertFalse(yd.bo_ngu_canh_ten(self.TEN).lower().startswith("ở phòng khám"))
        self.assertIn("lao", yd._benh_dau_ten(self.TEN))
        self.assertNotIn("phòng khám", yd._benh_dau_ten(self.TEN))
        self.assertEqual(yd.bo_ngu_canh_ten(THA), THA)
        self.assertEqual(yd._benh_dau_ten("Trào ngược (GERD) và viêm thực quản — điều trị").strip(), "Trào ngược")

    def test_the_cua_dashboard_dang_cau_hoi_van_nhan_ra_benh(self):
        kho = [dict(c, source=dict(c["source"], title=self.TEN)) if c["source"]["title"] == LAO else c for c in KHO]
        d = dau("lao tiềm ẩn điều trị thế nào", kho)
        self.assertIn("3HP", d["topic"])
        self.assertTrue(d["_chu_de_rieng"])


class DashboardTamSoatNhieuUngThu(unittest.TestCase):
    """Dashboard tầm soát nhiều ung thư đặt tiêu đề thẻ bằng tên xét nghiệm nên hỏi theo tên bệnh không ra thẻ chính (thấy sau lượt nạp sổ 23/12/2026)."""
    TEN = "Tầm soát ung thư ở người lớn nguy cơ trung bình"
    CA = (("Nhũ ảnh mỗi 2 năm cho người 40–74 tuổi", "ung thư vú"), ("CT ngực liều thấp hằng năm cho người hút thuốc", "ung thư phổi"),
          ("HPV mỗi 5 năm từ 30 tuổi", "ung thư cổ tử cung"), ("FIT hằng năm hoặc nội soi đại tràng mỗi 10 năm", "ung thư đại trực tràng"))

    def test_tieu_de_de_so_co_ten_benh_ma_the_khong_doi(self):
        for td, benh in self.CA:
            c = the(self.TEN, td)
            self.assertTrue(yd.tieu_de_day_du(c).startswith("Tầm soát " + benh), td)
            self.assertEqual(td, c["topic"], "chỉ để so, không sửa thẻ")

    def test_khong_them_khi_da_co_ten_hoac_khong_phai_dashboard_tam_soat(self):
        for c in (the(self.TEN, "Ung thư vú: nhũ ảnh mỗi 2 năm"), the("Ung thư vú — điều trị sau mổ", "Nhũ ảnh theo dõi hằng năm"), the("Tầm soát loãng xương", "HPV không liên quan"),
                  the(self.TEN, "Ngừng tầm soát khi kỳ vọng sống dưới 10 năm")):
            self.assertEqual(c["topic"], yd.tieu_de_day_du(c))

    def test_hoi_theo_ten_benh_ra_dung_the(self):
        kho = KHO + [the(self.TEN, td, "Chỉ định theo tuổi và nguy cơ") for td, _b in self.CA]
        for td, benh in self.CA:
            self.assertEqual(td, dau("tầm soát " + benh, kho).get("topic"), benh)


class TheDauTraLoiDungCauHoi(unittest.TestCase):
    def test_hoi_dieu_tri_khong_ra_the_sang_loc(self):
        for q in ("lao tiềm ẩn điều trị thế nào", "lao tiem an dieu tri the nao"):
            self.assertIn("3HP", dau(q)["topic"], q)
        self.assertIn("IGRA", dau("lao tiềm ẩn sàng lọc cho ai")["topic"])

    def test_hoi_thuoc_khong_ra_nhan_thuoc_cua_chu_de_khac(self):
        d = dau("tăng huyết áp mới chẩn đoán chọn thuốc gì")
        self.assertEqual(d["source"]["title"], THA)
        self.assertIn("khởi trị", d["topic"])

    def test_hoi_dich_ra_the_dich(self):
        self.assertIn("120–129", dau("tăng huyết áp mục tiêu bao nhiêu")["topic"])

    def test_tuoi_trong_cau_hoi_dua_the_dung_tuoi_len(self):
        self.assertIn("85 tuổi", dau("tăng huyết áp trên 85 tuổi dùng thuốc gì")["topic"])
        self.assertNotIn("85 tuổi", dau("tăng huyết áp dùng thuốc gì")["topic"])

    def test_hoi_bao_lau_ra_the_co_thoi_han(self):
        self.assertIn("3 tháng", dau("huyết khối tĩnh mạch sâu điều trị bao lâu")["topic"])

    def test_khong_co_chong_chi_dinh_khong_phai_the_chong_chi_dinh(self):
        self.assertIn("ung thư vú", dau("mãn kinh chống chỉ định nội tiết")["topic"])
        self.assertIn("bốc hoả", dau("mãn kinh bốc hoả dùng thuốc gì")["topic"])

    def test_hoi_thuoc_thay_the_khong_ra_the_khen_chinh_thuoc_do(self):
        for q in ("viêm khớp dạng thấp không dùng được methotrexate", "viêm khớp dạng thấp không đáp ứng methotrexat"):
            self.assertIn("thất bại", dau(q)["topic"], q)

    def test_so_khong_co_the_thay_the_thi_khong_dua_the_ve_chinh_thuoc_do(self):
        kho = [c for c in KHO if "thất bại" not in c["topic"]]
        ket, _ = tdk.tra_chi_tiet("viêm khớp dạng thấp không dùng được methotrexate", kho)
        self.assertEqual([c["topic"] for c in ket if c["_dung_y"]], [], "thẻ khen methotrexat không phải câu trả lời cho người không dùng được methotrexat")
        self.assertTrue(dau("viêm khớp dạng thấp methotrexate dùng thế nào", kho)["_dung_y"])

    def test_viec_chinh_cua_the_nang_hon_quyet_dinh_da_duyet(self):
        kho = [c for c in KHO if c["source"]["title"] != THA] + [
            the(THA, "Tăng huyết áp: khởi trị bằng thuốc phối hợp cho đa số người bệnh; mục tiêu theo tuổi", muc="high"),
            the(THA, "Mục tiêu điều trị tăng huyết áp dưới 130/80 mmHg", decision="consider", muc="low")]
        self.assertIn("130/80", dau("tăng huyết áp mục tiêu", kho)["topic"])

    def test_tien_dai_thao_duong_khong_ra_the_gan_nhiem_mo(self):
        ket, _ = tdk.tra_chi_tiet("tiền đái tháo đường", KHO)
        self.assertEqual([c["topic"] for c in ket], [])

    def test_chuong_trinh_quyet_dinh_cua_the_khong_bi_doi(self):
        truoc = [(c["id"], c["decision"], c["gradeLevel"], c["recommendation"]) for c in KHO]
        ket, _ = tdk.tra_chi_tiet("lao tiềm ẩn điều trị thế nào", KHO)
        self.assertEqual(truoc, [(c["id"], c["decision"], c["gradeLevel"], c["recommendation"]) for c in KHO])
        goc = {c["id"]: c for c in KHO}
        for c in ket:
            self.assertEqual((c["decision"], c["gradeLevel"], c["recommendation"]), tuple(goc[c["id"]][k] for k in ("decision", "gradeLevel", "recommendation")))


class KhongCoTheDungYThiNoiRa(unittest.TestCase):
    SXH = "Sốt xuất huyết — nhận diện"
    KHO2 = [*KHO, the(SXH, "Sốt xuất huyết: xét nghiệm NS1 trong 5 ngày đầu", "Làm NS1 để chẩn đoán sốt xuất huyết")]

    def test_the_khac_y_mang_co_va_man_hinh_noi_truoc(self):
        q = "sốt xuất huyết khi nào nhập viện"
        ket, loai = tdk.tra_chi_tiet(q, self.KHO2)
        self.assertTrue(ket, "thẻ gần nhất vẫn phải hiện")
        self.assertFalse(ket[0]["_dung_y"])
        dong = tdk.dong_chua_dung_y(q, ket)
        self.assertIn("SỔ CHƯA CÓ THẺ TRẢ LỜI ĐÚNG", dong[0])
        ra = io.StringIO()
        with contextlib.redirect_stdout(ra):
            tdk.in_quick_view(q, ket, set(), 0.01, loai, ghi=False)
        chu = ra.getvalue()
        self.assertLess(chu.index("SỔ CHƯA CÓ THẺ"), chu.index("NS1"), "lời báo phải đứng trước thẻ")
        self.assertIn("▷ khác ý", chu)
        self.assertNotIn("▶", chu)

    def test_the_dung_y_thi_khong_bao(self):
        q = "lao tiềm ẩn điều trị thế nào"
        ket, _ = tdk.tra_chi_tiet(q, KHO)
        self.assertTrue(ket[0]["_dung_y"])
        self.assertEqual(tdk.dong_chua_dung_y(q, ket), [])

    def test_the_dau_dung_y_thi_the_khac_y_khong_hien_cung(self):
        ket, _ = tdk.tra_chi_tiet("lao tiềm ẩn điều trị thế nào", KHO)
        self.assertTrue(all(c["_dung_y"] for c in ket))
        self.assertNotIn("IGRA", " ".join(c["topic"] for c in ket))

    def test_noi_can_danh_sach_van_nhan_du_the(self):
        ket, _ = tdk.tra_chi_tiet("lao tiềm ẩn điều trị thế nào", KHO, tran=30)
        self.assertIn("IGRA", " ".join(c["topic"] for c in ket), "giu_het: khối 🆕 cần thấy cả thẻ xếp sau")


class ChiMucGiuNhieuDanhSach(unittest.TestCase):
    def test_hai_danh_sach_khong_day_nhau_ra(self):
        khac = KHO[:-3]
        a, b = yd._chi_muc(KHO, 1), yd._chi_muc(khac, 1)
        self.assertIs(yd._chi_muc(KHO, 1), a)
        self.assertIs(yd._chi_muc(khac, 1), b)

    def test_so_doi_thi_dung_lai(self):
        a = yd._chi_muc(KHO, 1)
        sua = [dict(KHO[0], topic="Đổi tiêu đề"), *KHO[1:]]
        self.assertIsNot(yd._chi_muc(sua, 1), a)


class TenMoDauBangNguoiBenh(unittest.TestCase):
    """Bản nối tiếp đổi tên dashboard thành câu hỏi mở đầu bằng người bệnh (đo 25/12/2026 khi nạp thử 120 chủ đề: 9 câu ra thẻ đầu sai mà không nói)."""

    def test_boc_toi_ten_benh(self):
        for ten, mong in (("Người lớn khám ngoại trú có nguy cơ loãng xương: đánh giá ai, chọn thuốc nào", "loãng xương"),
                          ("Người lớn khám ngoại trú vì hen: chẩn đoán thế nào cho chắc", "hen"),
                          ("Người lớn viêm phổi cộng đồng: điều trị ở đâu", "viêm phổi cộng đồng"),
                          ("Người suy tim ở phòng khám: chẩn đoán thế nào", "suy tim"),
                          ("Người lớn khám ngoại trú có bất thường tuyến giáp: khi nào điều trị", "tuyến giáp")):
            self.assertEqual(yd._benh_dau_ten(ten).strip(), mong)
            self.assertEqual(yd._phan_dau_ten(ten).strip(), mong)

    def test_ten_ma_nhom_nguoi_la_chu_de_thi_giu_nguyen(self):
        for ten in ("Người cao tuổi đa bệnh: ưu tiên việc gì trước", "Người từ 65 tuổi dùng nhiều thuốc: rà đơn bằng gì", "Người lớn chưa có bệnh tim mạch: đo gì"):
            self.assertEqual(yd.bo_nguoi_benh_ten(ten), ten)

    def test_ten_khong_mo_dau_bang_nguoi_benh_thi_giu_nguyen(self):
        """Bóc cả «Ở phòng khám ngoại trú: …» hay «COPD ngoại trú: …» từng làm sổ thật tụt từ 251 xuống 241 câu đúng."""
        for ten in ("Ở phòng khám ngoại trú: nhận ra và xác định lao thế nào", "COPD ngoại trú: chẩn đoán", "Người lớn đến khám vì đau lưng — không có dấu hai chấm"):
            self.assertEqual(yd.bo_nguoi_benh_ten(ten), ten)

    def test_the_cua_bang_ten_cau_hoi_dung_truoc(self):
        kho = [c for c in KHO if not c["source"]["title"].startswith("Hen")] + [
            the("Người lớn khám ngoại trú vì hen: chẩn đoán thế nào cho chắc, bắt đầu thuốc gì", "Đo hô hấp ký trước tiên để chẩn đoán hen, FeNO là phép bổ trợ"),
            the("Ở phòng khám ngoại trú: nhận ra và điều trị giãn phế quản thế nào", "Hen kèm giãn phế quản: xét nghiệm tìm nấm Aspergillus")]
        self.assertIn("hô hấp ký", dau("hen phế quản chẩn đoán bằng gì", kho)["topic"])


class CachGoiHenVaPhepChup(unittest.TestCase):
    def test_dua_ve_mot_dang(self):
        for a, b in (("hen phế quản", "hen"), ("chụp cắt lớp vi tính mạch vành", "chụp CT mạch vành"), ("hen suyễn", "hen")):
            self.assertEqual(yd.tach(a), yd.tach(b))

    def test_giu_nguyen_chu_khac(self):
        self.assertNotEqual(yd.tach("giãn phế quản"), yd.tach("hen"))


class HoiDungViecNao(unittest.TestCase):
    LX = "Người lớn khám ngoại trú có nguy cơ loãng xương: đánh giá ai, chọn thuốc nào"
    ST = "Suy tim — chẩn đoán và điều trị"

    def test_hoi_thuoc_nao_khong_ra_the_khi_nao(self):
        kho = KHO + [the(self.LX, "Bắt đầu thuốc loãng xương khi T-score từ −2,5 trở xuống, đã gãy cổ xương đùi", muc="high"),
                     the(self.LX, "Sau gãy cổ xương đùi: zoledronat truyền tĩnh mạch", "Truyền zoledronat 5 mg mỗi năm")]
        self.assertIn("zoledronat", dau("gãy cổ xương đùi rồi dùng thuốc loãng xương nào", kho)["topic"])

    def test_cau_nao_la_hoi_chon_thuoc(self):
        for q in ("dùng thuốc loãng xương nào", "chọn thuốc gì", "uống thuốc nào"):
            self.assertTrue(yd._RE_HOI_CHON.search(q), q)
        for q in ("động kinh kháng thuốc khi nào phẫu thuật", "ngừng thuốc lúc nào", "uống thuốc thế nào"):
            self.assertFalse(yd._RE_HOI_CHON.search(q), q)

    def test_hoi_may_thuoc(self):
        kho = KHO + [the(THA, "Tăng huyết áp 130–139/80–89 ở người nguy cơ cao: bắt đầu thuốc sau 3 tháng", muc="high"),
                     the(THA, "Tăng huyết áp độ 2: bắt đầu 2 thuốc khác nhóm", "Bắt đầu hai thuốc khác nhóm", "consider")]
        self.assertRegex(dau("tăng huyết áp bắt đầu mấy thuốc", kho)["topic"], "2 thuốc|hai thuốc")

    def test_hoi_dieu_tri_nen(self):
        kho = KHO + [the(self.ST, "Suy tim phân suất tống máu giảm, điều trị nền rồi mà nhịp còn nhanh: ivabradin", muc="high"),
                     the(self.ST, "Bốn nhóm thuốc là điều trị nền của suy tim phân suất tống máu giảm", "Khởi đủ bốn nhóm")]
        self.assertIn("Bốn nhóm", dau("suy tim phân suất tống máu giảm điều trị nền", kho)["topic"])

    def test_hoi_thuoc_can_tranh(self):
        kho = KHO + [the(self.ST, "Suy tim ở người cao tuổi: rà soát toàn bộ đơn thuốc an toàn", "Tránh thuốc lợi ích thấp", muc="high"),
                     the(self.ST, "Suy tim ở người cao tuổi: tránh NSAID, diltiazem", "Tránh NSAID", "consider")]
        self.assertIn("tránh NSAID", dau("suy tim người cao tuổi thuốc cần tránh", kho)["topic"])

    def test_the_chua_du_nhac_ten_khang_sinh_khong_la_cau_tra_loi(self):
        q, ten = "viêm phổi cộng đồng kháng sinh ngoại trú", "Người lớn viêm phổi cộng đồng: điều trị ở đâu"
        td, rec = "Viêm phổi cộng đồng: kháng sinh theo hướng dẫn Trung Quốc", "Đừng chép phần chọn kháng sinh (levofloxacin đứng hàng đầu)"
        self.assertTrue(dau(q, KHO + [the(ten, td, rec, "consider")])["_dung_y"])
        self.assertFalse(dau(q, KHO + [the(ten, td, rec, "notyet")])["_dung_y"])

    def test_hoi_thuoc_gi_khong_ra_the_ve_mo(self):
        q, ten = "tiểu không tự chủ dùng thuốc gì", "Tiểu không tự chủ — điều trị"
        ket = dau(q, KHO + [the(ten, "Tiểu không tự chủ gắng sức: điều trị phẫu thuật tách hai nhóm người bệnh", "Cân nhắc thuốc trước")])
        self.assertFalse(ket.get("_dung_y"))
        self.assertTrue(dau(q, KHO + [the(ten, "Tiểu không tự chủ: thử mirabegron trước khi phẫu thuật")])["_dung_y"])
        mo = the(ten, "Tiểu không tự chủ: dùng thuốc trước, phẫu thuật khi thuốc không đỡ")
        self.assertTrue(dau("tiểu không tự chủ dùng thuốc gì trước phẫu thuật", KHO + [mo])["_dung_y"])

    def test_khong_dung_duoc_thuoc_ra_thuoc_thay(self):
        kho = KHO + [the(VKDT, "Không dùng được methotrexat: leflunomid hoặc sulfasalazin", "Leflunomid hoặc sulfasalazin", "consider")]
        self.assertIn("leflunomid", dau("viêm khớp dạng thấp không dùng được methotrexate", kho)["topic"])

    def test_ngung_thuoc_nao_nhan_the_giam_thuoc(self):
        self.assertGreaterEqual(yd.diem_y(the("X", "Hơn một nửa người cao tuổi có thuốc nên xét giảm"), {"ngung"}), yd.NGUONG_Y)

    def test_go_tro_ma_the_chi_ke_trong_quan_the(self):
        """«hậu phẫu đau» từng ra thẻ rung nhĩ vì quần thể kê «yếu tố khởi phát (cường giáp, hậu phẫu)» và «đau»."""
        c = the("Rung nhĩ — điều trị", "Người từ 75 tuổi: apixaban liều chuẩn", qt="Rung nhĩ có yếu tố khởi phát hậu phẫu, đau")
        kho = KHO + [c]
        self.assertEqual(yd.xep("hậu phẫu đau", kho, [len(kho) - 1]), [])
        self.assertTrue(yd.xep("hậu phẫu đau điều trị", kho, [len(kho) - 1]), "có nêu việc thì vẫn hiện, kèm lời báo khác ý")


if __name__ == "__main__":
    unittest.main()
