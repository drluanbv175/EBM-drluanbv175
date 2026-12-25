"""Lớp «Hồ sơ vấn đề lâm sàng» của bản sao Obsidian (05/12/2026).

Bác sĩ (nguyên văn, 05/12/2026): «Mở Obsidian với với vấn đề nôi dung trong đó chưa thể hiện được vấn đề gì,rất là rối ,không thể
hiểu được và không thể hiện được vấn đề tư duy hệ thống ở đây».

Mỗi vấn đề lâm sàng có MỘT trang đọc theo sáu khâu (nghiên cứu → độ tin cậy → khuyến cáo → phòng khám → người bệnh → câu hỏi còn
mở). Chốt:
① tên trang đọc được từ câu hỏi lâm sàng, DUY NHẤT trong cả vault (so không phân biệt hoa thường), gần trùng thì thêm đoạn câu hỏi,
  không ngoặc hở, «/» không làm dính chữ, tất định;
② chuyên khoa theo cây nhóm EndNote: nhóm người gắn nặng hơn nguồn chung; chuyên khoa phụ theo ngưỡng; không nối được ⇒ «Bản tin»
  hoặc «Chưa xếp» — không đoán theo tên bệnh;
③ đo chuỗi HAI mức: DUT (thiếu dữ liệu/chứng cứ) và CHO (chờ thẩm quyền bác sĩ). Nhãn «[CẦN…]» và sổ cái 0 thẻ là CHO, không bao
  giờ là DUT; sổ cái không đo được (None) không sinh dòng nào (không đỏ giả, không xanh giả — §0.2);
④ sơ đồ: màu theo mức (rút bài thắng đứt, đứt thắng chờ); ⑥ luôn tím «mở»; lớp khoảng trống không nạp ⇒ «chưa đo được»;
⑤ thẻ chép nguyên văn chữ dashboard, không phá liên kết; nguồn rút ⇒ thẻ đỏ và luôn mở; nhãn căn cứ chuẩn mực khớp 5 mã của cổng;
⑥ trang hồ sơ + trang đầu: thứ tự mục, câu «chưa đo được», sắp theo vần tiếng Việt, «Bản tin»/«Chưa xếp» đứng cuối;
⑦ nối vào `xuat_obsidian`: hồ sơ chỉ cho bản hiện hành, tên không đụng ghi chú khác, tất định, `da_cu` báo cũ khi manifest thiếu
  hay lệch phiên bản lớp, tắt mô-đun ⇒ bố cục trang đầu cũ mà lượt sinh vẫn chạy;
⑧ vòng 3 (bác sĩ 05/12/2026: «Trình bày này không đúng chuẩn quốc tế và đảm bảo văn phong;Tạo Hyperlink để truy cập nhanh;»):
  không callout; thuật ngữ GRADE; thẻ đánh theo mã ITEM; kết luận tách câu (giữ NGUYÊN VĂN, không rơi chữ) + bản cập nhật theo ngày;
  liên kết Markdown chuẩn trúng đúng tệp; mục lục và mã khuyến cáo nhảy tới tiêu đề CÓ THẬT trên trang; PubMed/DOI ra nguồn gốc.
"""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import os
import posixpath
import re
import subprocess
import sys
import types
import unicodedata
from pathlib import Path
from urllib.parse import unquote

import pytest

REPO = Path(__file__).resolve().parents[1]
CONG = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


VD = _nap("obsidian_van_de_dut", "obsidian_van_de.py")
X = _nap("xuat_obsidian_van_de_dut", "xuat_obsidian.py")
CAN = "[CẦN XÁC NHẬN TẠI ĐƠN VỊ]"


def _m(idx=1, dec="apply", grade="mod", **kw):
    """Một điểm chứng cứ «liền mạch» (đủ nguồn, hành động, lợi ích, theo dõi); test chỉ đổi đúng trường cần kiểm."""
    g = dict(idx=idx, tieu_de="Mục %d" % idx, nguon="Nguồn thử", thiet_ke="RCT", co_dinh_danh=True, ho_so="PMID %d" % (100 + idx),
             rut="da-kiem-con-han", grade=grade, dec=dec, hanh_dong="Làm X", loi_ich="NNT 10", theo_doi="Đo lại sau 3 tháng",
             ma="ITEM-%02d" % idx, pmid=str(100 + idx))
    g.update(kw)
    return VD.Muc(**g)


def _v(slug="A_20261101", muc=None, **kw):
    g = dict(slug=slug, cau_hoi="Bệnh A ở người lớn ngoại trú: tiếp cận", nen_lam=("Làm A",), khong_nen=("Không B",), co_do=("Cờ C",),
             etd=(("recommendation", "r"),), muc=tuple(muc if muc is not None else [_m()]), chuyen_khoa="Tim mạch", the_so_cai=3,
             cap_nhat="2026-11-01")
    g.update(kw)
    return VD.VanDe(**g)


# ───────────────────────────── ① tên trang ─────────────────────────────
def test_tieu_de_lay_them_doan_khi_doan_dau_qua_ngan():
    assert VD.tieu_de_ngan("COPD — chẩn đoán & điều trị duy trì ngoại trú: cập nhật theo GOLD 2027") == \
        "COPD — chẩn đoán & điều trị duy trì ngoại trú"
    assert VD.tieu_de_ngan("Tăng huyết áp ở người lớn: đích điều trị") == "Tăng huyết áp ở người lớn"


def test_tieu_de_khong_tach_trong_ngoac_va_khong_de_ngoac_ho():
    assert VD.tieu_de_ngan("Đau ngực (hô hấp – tim mạch) ở người lớn: tiếp cận") == "Đau ngực (hô hấp – tim mạch) ở người lớn"
    t = VD.tieu_de_ngan("Hội chứng chuyển hoá ở người lớn (béo bụng, tăng huyết áp, rối loạn lipid máu)", toi_da=50)
    assert t == "Hội chứng chuyển hoá ở người lớn…" and t.count("(") == t.count(")")


def test_ten_tep_an_toan_khong_dinh_chu_va_khong_ky_tu_cam():
    assert VD.ten_tep_an_toan("Gút/tăng acid uric: 2/2026") == "Gút-tăng acid uric 2-2026"
    assert VD.ten_tep_an_toan('A [[b]] #c ^d | "e" ? *.') == "A b c d e"
    assert VD.ten_tep_an_toan("CON") == "_CON" and VD.ten_tep_an_toan("  ") == "Vấn đề không tên"
    assert len(VD.ten_tep_an_toan("x" * 300)) == 100


def test_dat_ten_tranh_ten_da_dung_khong_phan_biet_hoa_thuong():
    v = _v("V_1", cau_hoi="Viêm phổi cộng đồng: kháng sinh ngoại trú")
    for dung in ({"Viêm phổi cộng đồng"}, {"VIÊM PHỔI CỘNG ĐỒNG"}):
        assert VD.dat_ten([v], dung) == {"V_1": "Viêm phổi cộng đồng — kháng sinh ngoại trú"}
    assert VD.dat_ten([v]) == {"V_1": "Viêm phổi cộng đồng"}


def test_dat_ten_gan_trung_chi_khac_ngoac_thi_ca_cum_them_doan():
    a = _v("RA_1", cau_hoi="Viêm khớp dạng thấp: điều trị DMARD")
    b = _v("RA_2", cau_hoi="Viêm khớp dạng thấp (RA): nguy cơ tim mạch")
    c = _v("C_1", cau_hoi="Viêm phổi cộng đồng: kháng sinh")
    assert VD.dat_ten([a, b, c]) == {"RA_1": "Viêm khớp dạng thấp — điều trị DMARD",
                                     "RA_2": "Viêm khớp dạng thấp (RA) — nguy cơ tim mạch", "C_1": "Viêm phổi cộng đồng"}


def test_dat_ten_trung_han_danh_so_theo_slug_va_tat_dinh():
    ds = [_v("B_1", cau_hoi="Tăng huyết áp ở người lớn"), _v("A_1", cau_hoi="Tăng huyết áp ở người lớn"),
          _v("C_1", cau_hoi="Độ tươi")]
    ten = VD.dat_ten(ds, {"Độ tươi"})
    assert ten == {"A_1": "Tăng huyết áp ở người lớn", "B_1": "Tăng huyết áp ở người lớn (2)", "C_1": "Độ tươi (2)"}
    assert VD.dat_ten(list(reversed(ds)), {"Độ tươi"}) == ten
    assert VD.dat_ten([_v("S_1", cau_hoi="")]) == {"S_1": "S_1"}


# ───────────────────────────── ② chuyên khoa ─────────────────────────────
def test_diem_chuyen_khoa_gan_nang_hon_nguon_chung_va_bo_bo_khong_lam_sang():
    mh = {"chuyen_khoa": [
        {"ten": "Tim mạch", "nhom": [{"lien": {"A": ("qua nguồn chung", 5), "B": ("qua nguồn chung", 2)}}]},
        {"ten": "Thận tiết niệu", "nhom": [{"lien": {"A": ("qua nguồn chung", 2)}}, {"lien": {"B": ("gắn", 0)}}]},
        {"ten": "Nghiên cứu khoa học", "nhom": [{"lien": {"A": ("gắn", 9)}}]},
        {"ten": VD.CHUA_XEP, "chua_xep": True, "nhom": [{"lien": {"A": ("gắn", 9)}}]}]}
    d = VD.diem_chuyen_khoa(mh)
    assert d == {"A": {"Tim mạch": 5, "Thận tiết niệu": 2}, "B": {"Tim mạch": 2, "Thận tiết niệu": VD.DIEM_GAN}}
    assert VD.chon_chuyen_khoa(d["A"], "") == ("Tim mạch", ())
    assert VD.chon_chuyen_khoa(d["B"], "") == ("Thận tiết niệu", ())
    assert VD.diem_chuyen_khoa(None) == {} and VD.diem_chuyen_khoa({}) == {}


def test_chuyen_khoa_phu_theo_nguong_va_hoa_diem_xep_theo_ten():
    assert VD.chon_chuyen_khoa({"X": 8, "Y": 3}, "") == ("X", ("Y",))          # 3 ≥ ngưỡng và 3/8 ≥ 25%
    assert VD.chon_chuyen_khoa({"X": 20, "Y": 4}, "") == ("X", ())             # 4/20 < 25%
    assert VD.chon_chuyen_khoa({"X": 4, "Y": 2}, "") == ("X", ())              # 2 < ngưỡng tuyệt đối
    assert VD.chon_chuyen_khoa({"Tim mạch": 5, "Hô hấp": 5}, "") == ("Hô hấp", ("Tim mạch",))


def test_khong_noi_duoc_nhom_thi_ban_tin_hoac_chua_xep_khong_doan_theo_ten_benh():
    assert VD.chon_chuyen_khoa(None, "UpToDate_Tuan_W49 Bản tin tuần") == (VD.BAN_TIN, ())
    assert VD.chon_chuyen_khoa({}, "COPD_20261120 Hô hấp · tim mạch") == (VD.CHUA_XEP, ())


# ───────────────────────────── ③ đo chuỗi hai mức ─────────────────────────────
def test_chuoi_lien_mach_khong_co_cho_ho():
    assert VD.cho_dut(_v()) == {}


@pytest.mark.parametrize("muc, khau", [
    (dict(rut="da-rut"), "1"),
    (dict(rut="quan-ngai"), "1"),
    (dict(co_dinh_danh=False, ho_so=""), "1"),
    (dict(grade="low"), "2"),
    (dict(grade="vlow"), "2"),
    (dict(grade="na"), "2"),
    (dict(hanh_dong=""), "3"),
    (dict(loi_ich=""), "5"),
    (dict(theo_doi=""), "5"),
])
def test_moi_luat_dut_dung_khau(muc, khau):
    d = VD.cho_dut(_v(muc=[_m(**muc)]))
    assert list(d) == [khau] and all(x[0] == VD.DUT for x in d[khau]) and "ITEM-01" in d[khau][0][1]


@pytest.mark.parametrize("vd, khau", [(dict(etd=()), "3"), (dict(nen_lam=()), "4"), (dict(co_do=()), "4")])
def test_luat_dut_cap_van_de(vd, khau):
    d = VD.cho_dut(_v(**vd))
    assert list(d) == [khau] and VD.khau_theo_muc(d, VD.DUT) == [khau] and VD.khau_theo_muc(d, VD.CHO) == []


def test_huong_dan_khong_pmid_va_can_cu_chuan_muc_khong_tinh_la_dut():
    assert VD.cho_dut(_v(muc=[_m(thiet_ke="Guideline", co_dinh_danh=False, ho_so="")])) == {}
    assert VD.cho_dut(_v(muc=[_m(thiet_ke="Nhãn FDA", co_dinh_danh=False, ho_so="")])) == {}
    assert VD.cho_dut(_v(muc=[_m(grade="na", loi_ich="", chuan_muc="contraindication")])) == {}
    assert VD.cho_dut(_v(muc=[_m(dec="consider", grade="low", hanh_dong="", loi_ich="", theo_doi="")])) == {}, \
        "luật ②③⑤ chỉ áp cho mục «Áp dụng ngay»"


def test_nhan_don_vi_khong_con_la_viec_cho_va_so_cai_0_the_la_cho_bac_si():
    """Vòng 4 (bác sĩ 05/12/2026: «Bỏ dòng xác nhận tại đơn vị với tất cả vấn đề tương tự»): nhãn đơn vị KHÔNG sinh việc chờ."""
    assert VD.cho_dut(_v(muc=[_m(boi_canh="%s sẵn có phế dung kế" % CAN)])) == {}
    assert VD.cho_dut(_v(muc=[_m(dec="consider", boi_canh=CAN)])) == {}
    d = VD.cho_dut(_v(the_so_cai=0))
    assert d == {"4": [(VD.CHO, "Công cụ tra điểm khám chưa có bản này (chờ bác sĩ duyệt nạp sổ cái, Cổng B)", "chưa nạp sổ cái (Cổng B)",
                         "Tra ở trang này, không dựa vào câu trả lời của công cụ tra điểm khám.")]}
    assert "đơn vị" not in Path(VD.__file__).read_text(encoding="utf-8").split("def cho_dut", 1)[1].split("\ndef ", 1)[0].split('"""', 2)[2], \
        "thân cho_dut không còn luật nào nói «đơn vị»"


@pytest.mark.parametrize("vd", [
    dict(muc=[_m(rut="da-rut")]), dict(muc=[_m(co_dinh_danh=False, ho_so="")]), dict(muc=[_m(grade="low")]), dict(muc=[_m(grade="na")]),
    dict(muc=[_m(hanh_dong="")]), dict(muc=[_m(loi_ich="")]), dict(muc=[_m(theo_doi="")]), dict(etd=()), dict(nen_lam=()), dict(co_do=()),
    dict(the_so_cai=0)])
def test_moi_cho_thieu_deu_noi_khi_dung_nen_lam_gi(vd):
    """Bác sĩ 22/12/2026: bảng chỉ ghi khâu và mức «đọc cũng không hiểu và tư duy được cho thực hành» ⇒ chỗ thiếu nào cũng kèm việc cần làm."""
    ds = [x for ds in VD.cho_dut(_v(**vd)).values() for x in ds]
    assert len(ds) == 1 and len(ds[0]) == 4
    muc_do, day_du, ngan, nen_lam = ds[0]
    assert len(nen_lam.split()) >= 6 and nen_lam.endswith(".") and nen_lam not in (day_du, ngan)


def test_dem_dung_mau_so():
    v = _v(muc=[_m(1), _m(2, loi_ich="", chuan_muc="drug-label"), _m(3, dec="consider", grade="high", co_dinh_danh=False),
                _m(4, dec="notyet", grade="na", rut="chua-kiem-rut-bai", thiet_ke="Guideline")])
    assert VD.dem(v) == {"quyet": {"apply": 2, "consider": 1, "notyet": 1}, "chua_kiem_rut": 1}


# ───────────────────────────── ④ sơ đồ ─────────────────────────────
# ───────────────────────────── ⑤ thẻ khuyến cáo (bảng, mỗi khâu một hàng) ─────────────────────────────
_ONG = re.compile(r"(?<!\\)\|")


def _bang(L: list) -> list:
    """Các bảng Markdown trong `L`: [[hàng tiêu đề, hàng dữ liệu…]], mỗi hàng là danh sách ô (tách ở «|» không thoát)."""
    ra, cur = [], None
    for x in L:
        if x.startswith("|"):
            o = [c.strip() for c in _ONG.split(x)[1:-1]]
            if cur is None:
                cur = [o]
                ra.append(cur)
            elif not all(re.fullmatch(r":?-{3,}:?", c) for c in o):
                cur.append(o)
        else:
            cur = None
    return ra


def _bang_chuan(L: list) -> None:
    """Chuẩn trình bày (bác sĩ 05/12/2026: «rõ ràng … hàng ra hàng … áp dụng ghi như vậy sao hiểu; đứt ở gì, chờ gì, câu hỏi gì»):
    mọi hàng ĐỀU CỘT với tiêu đề; KHÔNG ô dữ liệu nào chỉ có số trơn / ký hiệu khâu / gạch (phải có chữ giải nghĩa) — trừ cột
    «Thứ hạng» và ô ngày dd/mm/yyyy. (Cột «Số» của vòng 2 nay là «Mã» — liên kết có chữ, không còn được miễn.)"""
    for b in _bang(L):
        dau = b[0]
        for h in b[1:]:
            assert len(h) == len(dau), "hàng lệch cột %r ↔ %r" % (h, dau)
            for ten_cot, o in zip(dau, h):
                if ten_cot == "Thứ hạng":
                    continue
                if re.fullmatch(r"\d{2}/\d{2}/\d{4}", o):          # ngày dd/mm/yyyy tự giải nghĩa
                    continue
                assert not re.fullmatch(r"[\d\s·①②③④⑤⑥—–\-/.,]*", o), "ô %r ở cột «%s» không có chữ giải nghĩa" % (o, ten_cot)


def _y(L) -> dict:
    """{nhãn: chữ} của một thẻ — khuôn 23/12/2026: thẻ đọc từ trên xuống, không còn bảng hai cột (`obsidian_trinh_bay`)."""
    return VD.TBO.doc_y(L)


def test_the_doc_theo_lop_cua_grade_right_chep_nguyen_van():
    """Bác sĩ 23/12/2026 (kèm ảnh bảng hai cột chữ dài): «Trình bày trong Obsidian không phù hợp chút nào … phù hợp nhất,khoa học nhất»;
    «Trình bày bị lỗi». Một khuyến cáo đọc theo lớp GRADE/MAGICapp và RIGHT 13a–c, 14: khuyến cáo và mức → đem dùng → căn cứ → tài liệu;
    không bảng, không ký hiệu khâu ①–⑤, không mất chữ nào của dashboard."""
    m = _m(hanh_dong="Dùng [[thuốc X]] liều A | B", boi_canh="Có thuốc tại tuyến huyện", an_toan="Theo dõi kali",
           quan_the="Người lớn ≥ 40", grade_by="GRADE tác giả", canh_bao="Thận trọng suy thận", thiet_ke="RCT — đa trung tâm",
           tai_lieu=("Tác giả A, et al. Bài 1. Tạp chí X. 2025;1:1-9. PMID:101.", "Tác giả B. Bài 2. 2024."))
    L = VD._the(m)
    assert L[0] == "#### Khuyến cáo ITEM-01" and L[1] == "" and L[2] == "**Mục 1**", "câu khuyến cáo đứng ngay dưới mã"
    assert _bang(L) == [], "chữ đọc thành câu không nằm trong bảng"
    assert L[4] == ("**Quyết định thực hành:** Áp dụng ngay · **Mức chắc chắn của bằng chứng:** Trung bình · "
                    "**Loại bằng chứng:** Thử nghiệm ngẫu nhiên"), "quyết định, mức, loại bằng chứng trên một dòng"
    lop = [x for x in L if x in ["**%s**" % n for n in VD.LOP_KHUYEN_CAO]]
    assert lop == ["**%s**" % n for n in VD.LOP_KHUYEN_CAO]
    assert list(_y(L)) == [
        "Quyết định thực hành", "Mức chắc chắn của bằng chứng", "Loại bằng chứng", "Lưu ý",
        "Đối tượng nghiên cứu", "Khuyến cáo / hành động", "Hiệu quả trên kết cục", "An toàn / chuyển tuyến", "Theo dõi", "Bối cảnh Việt Nam",
        "Thiết kế của nguồn", "Tổ chức phân hạng", "Mức đọc nguồn",
        "Tài liệu tham khảo", "Tình trạng rút bài của nguồn", "Tài liệu gốc"]
    hang = _y(L)
    assert hang["Khuyến cáo / hành động"] == "Dùng [\\[thuốc X]\\] liều A | B", "chữ nguyên văn; «[[» được thoát, «|» ngoài bảng để nguyên"
    assert hang["Mức chắc chắn của bằng chứng"] == "Trung bình"
    assert hang["Tổ chức phân hạng"] == "GRADE tác giả"
    assert hang["Quyết định thực hành"] == "Áp dụng ngay" and hang["Lưu ý"] == "Thận trọng suy thận"
    assert hang["Bối cảnh Việt Nam"] == "Có thuốc tại tuyến huyện"
    assert hang["Thiết kế của nguồn"] == "Thử nghiệm ngẫu nhiên có đối chứng (RCT) — đa trung tâm"
    assert hang["Tài liệu tham khảo"] == ("1. Tác giả A, et al. Bài 1. Tạp chí X. 2025;1:1-9. PMID:101.<br>2. Tác giả B. Bài 2. 2024.")
    assert hang["Tài liệu gốc"] == "[PubMed 101](https://pubmed.ncbi.nlm.nih.gov/101/) · [[PMID 101|Hồ sơ nguồn trong kho]]"
    t = "\n".join(L)
    for cu in ("①", "②", "③", "④", "⑤", "Thành phần", "Người chấm", "Căn cứ chuẩn mực", "Dashboard chưa ghi"):
        assert cu not in t, "còn chữ của khuôn cũ: %s" % cu
    _bang_chuan(L)
    g = _y(VD._the(_m(thiet_ke="Guideline", quan_the="Người lớn COPD", an_toan="")))
    assert g["Đối tượng áp dụng"] == "Người lớn COPD" and "An toàn / chuyển tuyến" not in g, "trường trống ⇒ không có hàng rỗng"
    assert g["Loại bằng chứng"] == "Hướng dẫn, đồng thuận" and g["Thiết kế của nguồn"] == "Hướng dẫn thực hành lâm sàng"
    assert g["Tài liệu tham khảo"] == "Nguồn thử", "dashboard không ghi trích dẫn ⇒ nguồn · tổ chức · năm"
    assert "Tài liệu gốc" not in _y(VD._the(_m(pmid="", ho_so=""))), "không có định danh ⇒ không có hàng rỗng"
    assert _y(VD._the(_m(tai_lieu=("Một tài liệu.",))))["Tài liệu tham khảo"] == "Một tài liệu.", \
        "một tài liệu ⇒ không đánh số"


def test_loai_bang_chung_dich_dung_dau_chuoi_con_lai_giu_nguyen():
    assert VD.loai_bang_chung("Guideline") == "Hướng dẫn thực hành lâm sàng"
    assert VD.loai_bang_chung("Meta — tổng quan Cochrane") == "Tổng quan hệ thống và phân tích gộp — tổng quan Cochrane"
    assert VD.loai_bang_chung("RCT (n=500)") == "Thử nghiệm ngẫu nhiên có đối chứng (RCT) (n=500)"
    assert VD.loai_bang_chung("Cohort, tiến cứu") == "Nghiên cứu đoàn hệ — tiến cứu"
    assert VD.loai_bang_chung("meta-analysis DTA") == "Phân tích gộp độ chính xác chẩn đoán"
    for giu in ("Nhãn thuốc — FDA", "Tổng quan hệ thống Cochrane", "Mendelian randomization", "", "RCT nhãn mở, endpoint mù"):
        assert VD.loai_bang_chung(giu) == VD._o_bang(giu), "đầu chuỗi lạ/tiếng Việt ⇒ nguyên văn: %r" % giu


def test_the_nguon_rut_canh_bao_do_va_cau_thieu_du_lieu_noi_thang():
    L = VD._the(_m(rut="da-rut", dec="consider"))
    assert L[4] == "> **Nguồn đã bị rút** — không dùng khuyến cáo này; xem hồ sơ nguồn."
    assert L.index(L[4]) < next(i for i, x in enumerate(L) if x.startswith("**Quyết định thực hành:**")), "gặp cảnh báo TRƯỚC quyết định và mức"
    assert VD._the(_m(rut="quan-ngai"))[4].startswith("> **Nguồn có quan ngại**")
    hang = _y(VD._the(_m(hanh_dong="", loi_ich="", nguon="", thiet_ke="", ho_so="", pmid="")))
    assert hang["Khuyến cáo / hành động"] == "Chưa ghi nội dung thực hành cụ thể."
    assert hang["Hiệu quả trên kết cục"] == "Chưa ghi nhận số liệu hiệu quả trên kết cục."
    assert "Tài liệu tham khảo" not in hang and "Thiết kế của nguồn" not in hang


def test_nhan_can_cu_chuan_muc_khop_dung_5_ma_cua_cong():
    goc = ast.parse(CONG.read_text(encoding="utf-8"))
    ma = None
    for n in goc.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "NORMATIVE_BASES" for t in n.targets):
            ma = set(ast.literal_eval(n.value))
    assert ma and set(VD.CHUAN_MUC) == ma, "thêm mã ở cổng thì phải thêm nhãn tiếng Việt ở đây (không hiện mã thô)"
    for k, nhan in VD.CHUAN_MUC.items():
        L = VD._the(_m(grade="na", loi_ich="", chuan_muc=k))
        hang = _y(L)
        assert hang["Cơ sở của khuyến cáo"] == nhan[:1].upper() + nhan[1:]
        assert hang["Hiệu quả trên kết cục"] == ("Nguồn không báo cáo hiệu quả định lượng trên kết cục; khuyến cáo dựa trên %s." % nhan)
        assert hang["Mức chắc chắn của bằng chứng"] == "Không phân hạng theo GRADE"
        assert k not in "\n".join(L)


def test_o_bang_va_ngay_vn():
    assert VD._o_bang("a | b [[c]]") == "a \\| b [\\[c]\\]"
    assert VD.ngay_vn("2026-11-14") == "14/11/2026" and VD.ngay_vn("11/2026") == "11/2026" and VD.ngay_vn("") == ""


# ───────────────────────────── ⑥ trang hồ sơ ─────────────────────────────
MUC_TRANG = ["## 1. Hôm nay ở phòng khám", "## 2. Kết luận cho thực hành", "## 3. Thông tin chung", "## 4. Chứng cứ mạnh đến đâu",
             "## 5. Các khuyến cáo", "## 6. Hồ sơ còn thiếu gì",
             "## 7. Chỗ chưa chắc và cách xử trí lúc này", "## 8. Cân nhắc lợi và hại theo khung EtD", "## Xem thêm"]
RE_NEO = re.compile(r"\]\((#[^)]+)\)")


def _neo_trung(L: list) -> None:
    """Mọi liên kết `(#…)` trên trang trỏ tới một tiêu đề CÓ THẬT của chính trang (chữ tiêu đề nguyên văn) — mục lục, mã khuyến cáo."""
    tieu = {re.sub(r"^#+ ", "", x) for x in L if re.match(r"#{1,6} ", x)}
    neo = [unquote(m.group(1)[1:]) for x in L for m in RE_NEO.finditer(x)]
    assert neo, "trang phải có liên kết nội trang"
    thieu = [n for n in neo if n not in tieu]
    assert not thieu, "neo không có tiêu đề tương ứng: %r" % thieu[:5]


def test_trang_dung_thu_tu_va_thong_tin_chung_doc_duoc():
    v = _v(ban_cu=("A_20260601",), de_tai=("Đề tài BTM",), etd=(("strength", "strong"), ("recommendation", "Dùng | X")),
           pico=(("P", "Người lớn"), ("I", "Thuốc A")), ck_phu=("Thận tiết niệu",), do_manh=("Có 1 khuyến cáo nên áp dụng.", ""),
           chua_chac=("Không còn chỗ chưa chắc.", ""))
    L = VD.trang(v, "Bệnh A", ten_ck={"Tim mạch": "Tim mạch — nhóm EndNote"}, ten_trang_dau="00 Bắt đầu")
    t = "\n".join(L)
    assert "**Áp dụng cho:** Người lớn · **Cập nhật:** 01/11/2026" in L[:8], "đối tượng và ngày cập nhật ở ngay đầu trang (22/12/2026)"
    assert t.index("### Nên làm hiện nay") < 1800, "việc làm ở phòng khám phải nằm trong màn hình đầu"
    assert L[0] == "# Bệnh A" and [x for x in L if x.startswith("## ")] == MUC_TRANG
    tt = _y(L[L.index("## 3. Thông tin chung"):L.index("## 4. Chứng cứ mạnh đến đâu")])
    assert tt == {"Chuyên khoa": "Tim mạch (cũng liên quan: Thận tiết niệu)", "Câu hỏi lâm sàng": "Bệnh A ở người lớn ngoại trú: tiếp cận",
                  "Đối tượng (P)": "Người lớn", "Can thiệp (I)": "Thuốc A",
                  "Số khuyến cáo": "1 — 1 áp dụng ngay",
                  "Cập nhật lần cuối": "01/11/2026", "Hồ sơ chứng cứ đầy đủ": "[[A_20261101|Mở hồ sơ chứng cứ đầy đủ của dashboard]]"}
    assert "- Các bản trước (1): [[A_20260601|bản 01/06/2026]]" in t and "**Đề tài nghiên cứu đang chạm vấn đề này:** [[Đề tài BTM]]" in t
    assert "- Nhóm EndNote của chuyên khoa Tim mạch: [[Tim mạch — nhóm EndNote]]" in t
    assert "\n- **Độ mạnh:** Mạnh\n- **Khuyến cáo:** Dùng | X\n" in t
    assert "### Nên làm hiện nay\n\n1. Làm A" in t and "### Cờ đỏ / chuyển tuyến\n\n1. Cờ C" in t
    assert "- Sổ cái EBM_MASTER: 3 thẻ của bản này" in t
    assert L[-1] == "*Cần bác sĩ kiểm chứng.* [[00 Bắt đầu|Về trang đầu]]"
    assert "Không thấy chỗ thiếu nào trong những điều hệ kiểm được. Điều đó không có nghĩa là chứng cứ hoàn hảo." in t
    assert "[!" not in t, "không callout — trình xem Markdown chuẩn hiện thô `[!tip]` (ảnh bác sĩ gửi 05/12/2026)"
    assert "⚪" not in t and "mermaid" not in t
    muc_luc = [x for x in L if x.startswith("**Mục lục:** ")]
    assert len(muc_luc) == 1 and muc_luc[0].count("](#") == 8
    assert "**Liên kết nhanh:** [[00 Bắt đầu|Trang đầu]] · [[A_20261101|Hồ sơ chứng cứ đầy đủ]]" in t
    _neo_trung(L)
    _bang_chuan(L)
    L7 = VD.trang(_v(etd=()), "Bệnh A")
    assert [x for x in L7 if x.startswith("**Mục lục:** ")][0].count("](#") == 8, "không có EtD ⇒ mục 8 vẫn có và nói rõ là không lập khung"
    _neo_trung(L7)


def test_bang_tom_tat_khuyen_cao_xep_theo_quyet_dinh_roi_chi_tiet():
    v = _v(muc=[_m(3, dec="consider", thiet_ke="Guideline"), _m(1), _m(2, dec="notyet", grade="high", rut="da-rut")])
    L = VD.trang(v, "Bệnh A")
    # 23/12/2026: mỗi quyết định một bảng bốn cột ngắn, quyết định nói một lần ở dòng dẫn thay vì lặp cả cột
    tom = [x for x in _bang(L) if x[0][0] == "Mã"]
    assert [x[0] for x in tom] == [["Mã", "Khuyến cáo", "Mức chắc chắn của bằng chứng", "Loại bằng chứng"]] * 3
    dan = [x for x in L if x.startswith("*Quyết định thực hành: ")]
    assert dan == ["*Quyết định thực hành: %s*" % n for n in ("Áp dụng ngay", "Cân nhắc chọn lọc", "Chưa đủ bằng chứng để thay đổi thực hành")]
    # † = mức do người soạn gán hoặc chưa ghi ai phân hạng (22/12/2026) — ba mục thử đều không có gradeBy
    assert [x[1:] for x in tom] == [[["[ITEM-01](#Khuyến%20cáo%20ITEM-01)", "Mục 1", "Trung bình†", "Thử nghiệm ngẫu nhiên"]],
                                    [["[ITEM-03](#Khuyến%20cáo%20ITEM-03)", "Mục 3", "Trung bình†", "Hướng dẫn, đồng thuận"]],
                                    [["[ITEM-02](#Khuyến%20cáo%20ITEM-02)", "Mục 2 — **nguồn đã rút**", "Cao†", "Thử nghiệm ngẫu nhiên"]]]
    assert any(x.startswith("† Mức do người soạn dashboard gán") and "‡" not in x for x in L), "dấu nào dùng thì giải nghĩa dấu đó"
    tieu = [x for x in L if x.startswith("### ") or x.startswith("#### ")]
    assert tieu == ["### Nên làm hiện nay", "### Không nên / giới hạn", "### Cờ đỏ / chuyển tuyến",
                    "### Áp dụng ngay (1)", "#### Khuyến cáo ITEM-01", "### Cân nhắc chọn lọc (1)", "#### Khuyến cáo ITEM-03",
                    "### Chưa đủ bằng chứng để thay đổi thực hành (1)", "#### Khuyến cáo ITEM-02"]
    _neo_trung(L)
    _bang_chuan(L)


def test_ho_so_con_thieu_noi_thieu_gi_va_khi_dung_nen_lam_gi():
    v = _v(muc=[_m(1, hanh_dong=""), _m(2, boi_canh=CAN, rut="chua-kiem-rut-bai")], the_so_cai=0)
    L = VD.trang(v, "Bệnh A")
    b = [x for x in _bang(L) if x[0] == ["Còn thiếu gì", "Khi dùng trang này nên làm gì"]][0]
    assert b[1:] == [["1 khuyến cáo «Áp dụng ngay» chưa ghi việc làm cụ thể: [ITEM-01](#Khuyến%20cáo%20ITEM-01)", "Đọc nguồn để biết cách làm và liều dùng."],
                     ["Công cụ tra điểm khám chưa có bản này (chờ bác sĩ duyệt nạp sổ cái, Cổng B)",
                      "Tra ở trang này, không dựa vào câu trả lời của công cụ tra điểm khám."]], "thiếu dữ liệu xếp trước việc chờ; nhãn đơn vị không thành hàng"
    t = "\n".join(L)
    assert "**Chưa kiểm rút bài:** 1 nguồn chưa có dấu vết kiểm rút bài còn hạn — «chưa kiểm» không có nghĩa là bài còn nguyên vẹn." in t
    assert "Không thấy chỗ thiếu nào" not in t
    _bang_chuan(L)


def test_so_cai_khong_do_duoc_khong_sinh_dong_nao():
    assert VD.cho_dut(_v(the_so_cai=None)) == {}
    L = VD.trang(_v(the_so_cai=None), "Bệnh A")
    assert "- Sổ cái EBM_MASTER: chưa đo được ở lượt này" in L
    assert not [x for x in _bang(L) if x[0][0] == "Còn thiếu gì"]


def test_muc_4_va_7_khong_nap_duoc_thi_noi_chua_do_khong_im_lang():
    cau4 = "**Chưa đo được:** phần đo độ mạnh chứng cứ không nạp được ở lượt này. Đọc mức chắc chắn của từng khuyến cáo ở mục 5."
    cau7 = "**Chưa đo được:** phần đọc chỗ chưa chắc không nạp được ở lượt này; không có nghĩa là mọi điều đã rõ."
    for v in (_v(), _v(co_kt=False, chua_chac=("chữ cũ",))):
        L = VD.trang(v, "Bệnh A")
        assert L[L.index("## " + VD.MUC[3]) + 2] == cau4 and L[L.index("## " + VD.MUC[6]) + 2] == cau7
        assert "chữ cũ" not in L
    L = VD.trang(_v(do_manh=("Mạnh.", ""), chua_chac=("Chưa chắc ở một chỗ.", ""), kts=((1, ("chua_du",), 1, "x"),)), "Bệnh A", ten_de_xuat="Đề xuất NC")
    assert not [x for x in L if "Chưa đo được" in x]
    assert "[[Đề xuất NC|Gợi ý nghiên cứu từ các chỗ chưa chắc]]" in "\n".join(L)


def test_khoi_dung_chung_bo_khung_va_tro_ve_the_tren_chinh_trang():
    """Khối «chưa chắc»/«mạnh đến đâu» viết cho ghi chú chủ đề (khung `> [!…]`, neo `^item-xx`). Ở trang vấn đề: khung hiện thô trong trình
    xem Markdown chuẩn (ảnh bác sĩ gửi 05/12/2026) và neo đó không tồn tại ⇒ đổi thành tiêu đề, danh sách thường, liên kết tới thẻ."""
    v = _v(muc=[_m(1)])
    vao = ["Mở đầu.", "", "> [!question]+ Thuốc A có hơn giả dược không?", "> - **Đã biết:** giảm 10%", ">", "> *[[#^item-01|ITEM-01]] và [[#^item-09\\|ITEM-09]]*", "",
           "> [!note] Tra nhanh chưa theo kịp", "> bỏ dòng này", "", "> [!quote]- Cách đọc", "> dòng cuối", "", "Hết."]
    assert VD._khong_khung(vao, v, bo=("note",)) == [
        "Mở đầu.", "", "#### Thuốc A có hơn giả dược không?", "", "- **Đã biết:** giảm 10%", "", "*[ITEM-01](#Khuyến%20cáo%20ITEM-01) và ITEM-09*", "",
        "**Cách đọc**", "", "dòng cuối", "", "Hết."]
    assert "**Tra nhanh chưa theo kịp**" in VD._khong_khung(vao, v), "không khai bỏ thì giữ"
    L = VD.trang(_v(muc=[_m(1)], chua_chac=tuple(vao), do_manh=tuple(vao)), "Bệnh A")
    assert "[!" not in "\n".join(L) and "bỏ dòng này" in "\n".join(L[L.index("## " + VD.MUC[6]):])
    assert "bỏ dòng này" not in "\n".join(L[L.index("## " + VD.MUC[3]):L.index("## " + VD.MUC[4])]), "mục 6 đã nói việc sổ cái"
    _neo_trung(L)


def test_truong_yaml_mang_hai_muc_va_phien_ban_lop():
    v = _v(muc=[_m(hanh_dong="", boi_canh=CAN)], kts=((1, ("chua_du",), 1, "x"),))
    y = VD.truong_yaml(v, 3)
    assert y["ebm_van_de"] == VD.PHIEN_BAN and y["loai"] == "ho-so-van-de" and y["ebm_khuon"] == 3
    assert y["khau_dut"] == ["3"] and y["khau_cho"] == [] and y["so_cau_hoi_mo"] == 1 and y["so_ap_dung"] == 1


# ───────────────────────────── ⑥ trang đầu ─────────────────────────────
def test_o_dua_vao_noi_chung_cu_chac_den_dau():
    """Ô của trang đầu nói việc nên làm dựa trên chứng cứ chắc đến đâu, không còn «đứt ở khâu ②» hay số đếm trơn (bác sĩ 22/12/2026)."""
    assert VD.o_dua_vao(_v(muc=[_m(1), _m(2, grade="high")])) == "Mọi việc nên làm đều có chứng cứ cao hoặc trung bình (2 khuyến cáo)."
    v = _v(muc=[_m(1), _m(2, grade="na"), _m(3, grade="na"), _m(4, grade="vlow"), _m(5, dec="consider", grade="low")],
           kts=((1, ("bat_dinh",), 3, "x"), (2, ("bat_dinh",), 3, "y")))
    assert VD.o_dua_vao(v) == ("1 khuyến cáo có chứng cứ cao hoặc trung bình; 2 theo hướng dẫn hoặc nhãn thuốc không xếp mức chứng cứ; "
                               "1 dựa chứng cứ thấp, cần theo dõi đáp ứng.<br>Còn 2 chỗ chưa chắc (mục 7 của trang).")
    assert VD.o_dua_vao(_v(muc=[_m(dec="consider")])) == "Chưa có khuyến cáo nào đủ chắc để làm thường quy."
    assert VD.o_dua_vao(_v(muc=[_m(grade="low")])) == "1 dựa chứng cứ thấp, cần theo dõi đáp ứng."
    assert VD.o_dua_vao(_v(muc=[_m(rut="da-rut")])).startswith("**Có 1 nguồn đã rút hoặc có quan ngại.**<br>"), "nguồn rút nói trước"
    assert "chỗ chưa chắc" not in VD.o_dua_vao(_v(co_kt=False, kts=((1, ("bat_dinh",), 3, "x"),))), "không đo được thì không nêu số"


def test_trang_dau_sap_theo_van_tieng_viet_ban_tin_chua_xep_cuoi():
    ds = [_v("T1", chuyen_khoa="Tiêu hoá"), _v("T2", chuyen_khoa="Tâm thần"), _v("B1", chuyen_khoa=VD.BAN_TIN),
          _v("C1", chuyen_khoa=VD.CHUA_XEP), _v("D1", chuyen_khoa="Đái tháo đường"), _v("R1", chuyen_khoa="Tâm thần")]
    ten = {"T1": "Viêm loét dạ dày", "T2": "Rung nhĩ ở người lo âu", "B1": "Bản tin W49", "C1": "Vấn đề lẻ", "D1": "Đích HbA1c",
           "R1": "Đau thắt ngực ở người trầm cảm"}
    L = VD.phan_van_de(ds, ten)
    assert [x for x in L if x.startswith("### ")] == ["### Đái tháo đường", "### Tâm thần", "### Tiêu hoá",
                                                         "### %s" % VD.BAN_TIN, "### %s" % VD.CHUA_XEP]
    t = "\n".join(L)
    assert "### Tâm thần\n\n2 vấn đề." in t
    assert ("**Chuyên khoa:** [Đái tháo đường](#Đái%20tháo%20đường) (1) · [Tâm thần](#Tâm%20thần) (2) · [Tiêu hoá](#Tiêu%20hoá) (1) · "
            "[Bản tin cập nhật và công cụ](#Bản%20tin%20cập%20nhật%20và%20công%20cụ) (1) · "
            "[Chưa xếp chuyên khoa](#Chưa%20xếp%20chuyên%20khoa) (1)") in t
    _neo_trung(L)
    assert t.index("[[Đau thắt ngực ở người trầm cảm]]") < t.index("[[Rung nhĩ ở người lo âu]]"), "«Đ» xếp như «D», trước «R»"


def test_trang_dau_co_cach_doc_va_moi_the_ghi_bang_loi():
    ds = [_v("A", muc=[_m(hanh_dong="", boi_canh=CAN)], kts=((1, ("chua_du",), 1, "x"),)),
          _v("B", co_kt=False, ck_phu=("Thận tiết niệu",), cap_nhat="", the_so_cai=0, nen_lam=())]
    L = VD.phan_van_de(ds, {"A": "Bệnh A", "B": "Bệnh B"})
    assert _bang(L) == [], "câu dài của «việc nên làm» không nằm trong bảng"
    k = L.index("### Tim mạch")
    assert list(_y(L[:k])) == ["Chuyên khoa"] + [c for c, _ in VD.COT_TRANG_DAU], "cách đọc nêu đúng ba điều của mỗi thẻ"
    a, b = (next(i for i, x in enumerate(L) if x.startswith("- **[[%s]]**" % n)) for n in ("Bệnh A", "Bệnh B"))
    chac = "Mọi việc nên làm đều có chứng cứ cao hoặc trung bình (1 khuyến cáo)."
    assert _y(L[a + 1:b]) == dict(zip([c for c, _ in VD.COT_TRANG_DAU], ["Làm A", chac + " Còn 1 chỗ chưa chắc (mục 7 của trang).", "01/11/2026"]))
    assert _y(L[b + 1:]) == dict(zip([c for c, _ in VD.COT_TRANG_DAU], ["Hồ sơ chưa ghi việc nên làm", chac, "Chưa ghi · *Cũng liên quan: Thận tiết niệu*"]))
    assert ("Công cụ tra điểm khám chưa có bản hiện hành của 1 vấn đề (chờ bác sĩ duyệt nạp sổ cái, Cổng B): với các vấn đề đó, đọc trang ở đây "
            "thay cho câu trả lời của công cụ.") in L
    assert not [x for x in VD.phan_van_de([_v("A"), _v("B", the_so_cai=None)], {"A": "a", "B": "b"}) if "chờ bác sĩ duyệt nạp" in x], "không đo được ≠ chưa nạp"
    _bang_chuan(L)


def test_trang_dau_tra_nhanh_moi_benh_mot_dong_tien_luong_gom_rieng():
    ds = [_v("BenhA", chuyen_khoa="Tim mạch"), _v("BenhB", chuyen_khoa="Tim mạch"), _v("TienLuong_BenhA_20261101", chuyen_khoa="Tim mạch"),
          _v("AnToanThuoc_X", chuyen_khoa=VD.CANH_BAO_THUOC), _v("W", chuyen_khoa=VD.BAN_TIN)]
    ten = {"BenhA": "Bệnh A", "BenhB": "Bệnh B", "TienLuong_BenhA_20261101": "Tiên lượng — Bệnh A", "AnToanThuoc_X": "Cảnh báo X", "W": "Tuần 49"}
    t = "\n".join(VD.phan_tra_nhanh(ds, ten))
    vt = [t.index(x) for x in ("(#Cảnh%20báo%20an%20toàn%20thuốc)", "(#Tim%20mạch)", "(#Bản%20tin%20cập%20nhật%20và%20công%20cụ)")]
    assert vt == sorted(vt), "cảnh báo thuốc trước, chuyên khoa theo vần, bản tin sau cùng"
    assert "### Tim mạch — tra nhanh\n\n- [[Bệnh A]]\n- [[Bệnh B]]\n- *Tiên lượng*\n    - [[Tiên lượng — Bệnh A]]\n- [Việc nên làm" in t
    assert "[Tim mạch](#Tim%20mạch%20—%20tra%20nhanh) (3)" in t, "có dòng nhảy tới từng chuyên khoa"
    assert max(d.count("[[") for d in t.split("\n") if d.startswith(("- ", "    - "))) == 1, "mỗi dòng một bệnh, không dồn thành đoạn"
    assert VD.MUC_TRANG_DAU.index(VD.TIEU_DE_TRA_NHANH) < VD.MUC_TRANG_DAU.index(VD.TIEU_DE_VAN_DE) < VD.MUC_TRANG_DAU.index(VD.TIEU_DE_CACH_DOC)


@pytest.mark.parametrize("g,ra", [
    ({"nhan": "Mức đọc nguồn", "loai": "muc_doc", "ngay": "22/12/2026", "truong": "Cơ sở phân hạng", "noi_dung": ["đọc toàn văn ngày 22/12/2026"]},
     "*Mức đọc nguồn:* Đọc toàn văn ngày 22/12/2026"),
    ({"nhan": "Đính chính", "loai": "dinh_chinh", "ngay": "20/12/2026", "truong": "Cách làm", "noi_dung": ["bản trước ghi 5 mg"]},
     "*Đính chính:* Bản trước ghi 5 mg (ghi ở «Cách làm», 20/12/2026)"),
    ({"nhan": "Đính chính", "loai": "dinh_chinh", "ngay": "", "truong": "Cách làm", "noi_dung": ["đính chính liều của bản trước"]},
     "Đính chính liều của bản trước (ghi ở «Cách làm»)"),
])
def test_dong_lich_su_doc_thanh_cau_khong_lap_ngay_khong_lap_nhan(g, ra):
    """23/12/2026: từng in «Mức đọc nguồn · 22/12/2026 · Cơ sở phân hạng — Đọc toàn văn ngày 22/12/2026»."""
    assert VD.dong_lich_su(g) == ra


def test_bi_danh_ngan_ma_bo_ngay_va_ten_goi_khac():
    v = _v("TangHuyetAp_NgoaiTru_20261217", ten_goi=("THA", "Hypertension", "x" * 61))
    assert VD.bi_danh(v) == ["TangHuyetAp_NgoaiTru", "THA", "Hypertension"], "tên dài làm «Mở nhanh» khớp mờ sai ⇒ bỏ"


def test_the_hien_ban_moi_hon_dinh_chinh_tham_dinh_va_lech_trich_dan():
    """Lớp nguồn (22/12/2026): thông tin quyết định độ tin cậy của một khuyến cáo phải thấy NGAY ở thẻ, không chỉ ở hồ sơ nguồn."""
    m = _m(pmid="10100001", ban_moi=("Bản 2026 (PMID 9)",), dinh_chinh=("Erratum 2025",), tham_dinh="Đạt (người soạn)", lech_trich_dan=("năm", "tạp chí"),
           trich_dan="A B. Bài gốc. N Engl J Med. 2025;1:1. PMID: 10100001", tai_lieu=("A B. Bài gốc sai năm. PMID:10100001.", "Bài khác. PMID:20200002.",
                                                                                      "Đã kiểm rút bài 01/12/2026"), can_cu="Tác giả GRADE",
           so_sanh="Giả dược", ket_cuc="Tử vong", muc_doc="partial")
    L = VD._the(m)
    assert L[4].startswith("> **Nguồn đã có bản mới hơn**")
    h = _y(L)
    assert h["Bản mới hơn của nguồn"] == "Bản 2026 (PMID 9)" and h["Đính chính đã công bố"] == "Erratum 2025"
    assert h["Thẩm định phương pháp"] == "Đạt (người soạn)" and h["Cơ sở phân hạng"] == "Tác giả GRADE"
    assert h["Trích dẫn cần sửa ở dashboard"] == "Khác bản ghi PubMed ở: năm, tạp chí."
    assert h["Mức đọc nguồn"] == "Thẩm định trên tóm tắt — **chưa đọc toàn văn**"
    assert h["So sánh với"] == "Giả dược" and h["Kết cục"] == "Tử vong"
    assert h["Tài liệu tham khảo"] == "1. A B. Bài gốc. N Engl J Med. 2025;1:1. PMID: 10100001<br>2. Bài khác. PMID:20200002.", \
        "bản ghi PubMed thay chuỗi dashboard của CHÍNH bài đó; tài liệu khác giữ nguyên"
    assert "Đã kiểm rút bài 01/12/2026" in h["Đối chiếu và lịch sử thẩm định"], "dòng nhật ký không phải tài liệu tham khảo"
    trong = _y(VD._the(_m()))
    for k in ("Bản mới hơn của nguồn", "Đính chính đã công bố", "Thẩm định phương pháp", "Trích dẫn cần sửa ở dashboard", "So sánh với", "Kết cục"):
        assert k not in trong, "không có dữ liệu ⇒ không có hàng rỗng: %s" % k
    _bang_chuan(L)


def test_khai_toan_van_nhung_can_cu_ghi_chi_doc_tom_tat_thi_noi_ra_cho_lech():
    """Câu «chỉ đọc tóm tắt» hay bị tách sang hàng lịch sử thẩm định ⇒ phải soi chữ GỐC (đo 22/12/2026: soi phần còn lại chỉ thấy 34/196)."""
    def hang(**k):
        return _y(VD._the(_m(**k)))["Mức đọc nguồn"]
    for c in ("Người soạn; chỉ đọc tóm tắt", "GRADE của nguồn: thấp. Chỉ đọc tóm tắt (Wiley — NXB «cấm»).", "Chưa đọc toàn văn"):
        assert hang(muc_doc="full", can_cu=c) == "Thẩm định trên toàn văn<br>" + VD.CAU_LECH_MUC_DOC, c
    assert hang(muc_doc="full", can_cu="Chỉ đọc tóm tắt 01/11; đã đọc toàn văn 20/11/2026") == "Thẩm định trên toàn văn"
    assert "hai chỗ khác nhau" not in hang(muc_doc="partial", can_cu="chỉ đọc tóm tắt")


def test_dau_hang_chi_khi_muc_khong_do_hoi_dong_cham_hoac_moi_doc_tom_tat():
    assert VD.dau_hang(_m(grade_by="AHA/ACC")) == "" and VD.dau_hang(_m(grade_by="Người soạn")) == "†"
    assert VD.dau_hang(_m(grade_by="AHA/ACC", muc_doc="partial")) == "‡" and VD.dau_hang(_m(grade_by="", muc_doc="partial")) == "†‡"
    assert VD.dau_hang(_m(grade="na", grade_by="", muc_doc="partial")) == "‡", "«‡» nói về việc đọc nguồn nên có cả khi không phân hạng"
    assert VD.dau_hang(_m(grade="na", grade_by="")) == "", "«†» chỉ có nghĩa khi có mức"
    for ai in ("Người tóm tắt — theo thiết kế", "Đánh giá vận hành của dashboard", "Không có tổ chức chấm", "AHA/ACC — người soạn quy đổi", "—"):
        assert VD.dau_hang(_m(grade_by=ai)) == "†", ai
    for ai in ("Cochrane tự chấm GRADE | người soạn trích từ tóm tắt", "NICE | làn đọc — người soạn trích từ tóm tắt", "NICE"):
        assert VD.dau_hang(_m(grade_by=ai)) == "", ai


@pytest.mark.parametrize("s,loai", [
    ("RCT nhãn mở, đa trung tâm", "thử nghiệm ngẫu nhiên"), ("Nhãn thuốc FDA", "nhãn thuốc/cơ quan quản lý"),
    ("EMA — kết luận PRAC", "nhãn thuốc/cơ quan quản lý"), ("Practical guideline", "hướng dẫn/đồng thuận"),
    ("Guideline — dựa trên phân tích gộp", "hướng dẫn/đồng thuận"), ("Meta — tổng quan Cochrane các RCT", "tổng quan/gộp"),
    ("Cohort — phân tích theo khuyến cáo ESC", "quan sát"), ("Phân tích gộp dữ liệu cá nhân từ thử nghiệm", "tổng quan/gộp"),
    ("Post hoc của RCT", "thử nghiệm ngẫu nhiên"), ("RCT — so với chăm sóc theo khuyến cáo ESC", "thử nghiệm ngẫu nhiên"),
    ("Cảnh báo của FDA dựa trên một thử nghiệm", "nhãn thuốc/cơ quan quản lý"), ("Bài bình luận", "khác"), ("", "khác"), ("Thema nghiên cứu", "khác"),
])
def test_loai_thiet_ke_xet_dau_chuoi_truoc_roi_moi_toi_chu_o_giua(s, loai):
    """Đo 22/12/2026: «nhãn mở» từng bị xếp thành nhãn thuốc, hướng dẫn nhắc phân tích gộp bị xếp thành tổng quan."""
    assert VD._loai_thiet_ke(s) == loai


def test_lech_muc_doc_phan_biet_lich_su_voi_lech_that():
    for c in ("Mới thẩm định trên tóm tắt", "Chỉ dựa vào abstract", "Đọc toàn văn PMC (kho); thẩm định từ tóm tắt", "Chưa đọc được toàn văn",
              "Cần đọc toàn văn; hiện chỉ đọc tóm tắt"):
        assert VD.lech_muc_doc("full", c) is True, c
    for c in ("Chỉ đọc tóm tắt 01/11; đã đọc toàn văn 20/11/2026", "Đối chiếu toàn văn: khớp. Trước đó chỉ đọc tóm tắt", "GRADE của nguồn: cao", "", None):
        assert VD.lech_muc_doc("full", c) is False, c
    assert VD.lech_muc_doc("partial", "chỉ đọc tóm tắt") is False


def test_dau_gach_la_o_trong_va_ghi_chu_dung_o_cua_no_khong_lap():
    assert [VD.co_chu(x) for x in ("—", " – ", "", None, "-", "A", "0")] == [False] * 5 + [True] * 2
    def hang(**k):
        return _y(VD._the(_m(**k)))
    t = hang(theo_doi="—", boi_canh="—", quan_the="—")
    assert not {"Theo dõi", "Bối cảnh Việt Nam", "Đối tượng nghiên cứu"} & set(t), "ô chỉ có «—» ⇒ bỏ hàng"
    g = "ĐẶT CẠNH 22/12/2026: thử nghiệm mới ngược chiều với mục này."
    t = hang(hanh_dong=g)
    o = t[VD.TBC.ten_truong("action")]
    assert o.startswith("*Đặt cạnh, chưa phán chiều:*") and "ngược chiều" in o and "Chưa ghi" not in o
    assert "ngược chiều" not in t.get(VD.TBC.TIEU_DE_DOI_CHIEU, ""), "không in hai lần"
    t = hang(hanh_dong="Làm X. " + g)
    assert t[VD.TBC.ten_truong("action")] == "Làm X." and "ngược chiều" in t[VD.TBC.TIEU_DE_DOI_CHIEU], "có nội dung thật ⇒ ghi chú ở hàng đối chiếu"


def test_ma_khuyen_cao_cua_dashboard_khac_khong_thanh_lien_ket_tren_trang_nay():
    ms = [_m(1), _m(2)]
    noi = VD.gan_lien_ma("ITEM-01 và B_20261101 ITEM-02. Còn ITEM-02", ms, "A_20261101")
    assert noi.startswith("[ITEM-01](") and "B_20261101 ITEM-02" in noi and noi.endswith(")") and noi.count("](#") == 2
    assert VD.gan_lien_ma("A_20261101 ITEM-02", ms, "A_20261101").count("](#") == 1, "chính dashboard của trang thì vẫn nối"


def test_tieu_de_trang_viet_du_khi_ten_tep_bi_rut_gon():
    cau = "Viêm khớp dạng thấp — tiếp cận chẩn đoán và điều trị, bệnh đồng mắc thường gặp và các đối tượng đặc biệt cần lưu ý khi khám ngoại trú"
    v = _v(cau_hoi=cau)
    ten = VD.ten_tep_an_toan(VD._ten_goc(v, so_doan=2))
    assert "…" in ten and VD.ten_day_du(v, ten) == cau
    assert VD.ten_day_du(v, "Tên khác…") == "Tên khác…" and VD.ten_day_du(v, "Bệnh A") == "Bệnh A", "không dựng lại đúng phần đã rút ⇒ giữ nguyên"
    assert "# " + cau in VD.trang(v, ten)


def test_tham_khao_dung_ban_chuan_cho_tai_lieu_khac_va_khong_lap():
    m = _m(trich_dan="Pitt B. Drug X. 2014.", ghi_them="thử nghiệm TOPCAT", tai_lieu=("Smith J. Y. PMID:222222", "Smith J. Y. PMID:222222", "Bộ Y tế 2025"),
           trich_dan_khac=(("Smith J. Y. PMID:222222", "Smith J, Lee K. Y đầy đủ. 2020."),))
    t = VD._tham_khao(m)
    assert t == "1. Pitt B. Drug X. 2014.<br>*Dashboard ghi thêm:* thử nghiệm TOPCAT<br>2. Smith J, Lee K. Y đầy đủ. 2020.<br>3. Bộ Y tế 2025"


def test_ban_moi_da_doi_chieu_hien_o_the_ma_khong_bao_dong():
    the = "\n".join(VD._the(_m(ban_moi_da_xet=("Bản 2027 — đã đối chiếu 07/11/2026",))))
    assert "Bản 2027 — đã đối chiếu" in the and "Nguồn đã có bản mới hơn" not in the
    assert "Đăng lại 2025" in VD.tinh_trang_rut(_m(thong_bao=("Đăng lại 2025",)))


def test_dau_trang_neu_nguon_rut_va_nguon_co_ban_moi_truoc_viec_lam():
    v = _v(muc=[_m(1, ban_moi=("Bản 2026",)), _m(2, rut="da-rut"), _m(3, rut="quan-ngai")])
    t = "\n".join(VD.trang(v, "Bệnh A"))
    dau = t[:t.index("## 1. Hôm nay ở phòng khám")]
    assert "**Cần đọc trước:**" in dau and "- **Nguồn đã bị rút, không dùng khuyến cáo dựa trên nó:** [ITEM-02]" in dau
    assert "**Nguồn có quan ngại, đọc lại trước khi dùng:** [ITEM-03]" in dau and "[ITEM-01]" in dau and "(1 đang áp dụng ngay)" in dau
    assert "Cần đọc trước" not in "\n".join(VD.trang(_v(), "Bệnh A"))


def test_ngay_danh_muc_nguon_doi_chi_hien_khi_cu_hon_ban_hien_hanh():
    t = "\n".join(VD.trang(_v(nguon_doi="2026-06-01"), "A"))
    assert "(danh mục nguồn đổi lần gần nhất 01/06/2026)" in t and "- **Danh mục nguồn đổi lần gần nhất:** 01/06/2026." in t
    assert "Danh mục nguồn đổi" not in "\n".join(VD.trang(_v(nguon_doi="2026-11-01"), "A"))


def test_dau_sao_don_trong_chu_lam_sang_khong_bi_hieu_la_in_nghieng():
    """«HLA-B*58:01 … HLA-B*15:02»: hai dấu * trên một dòng bị Markdown nuốt mất. Gọi hai lần không đổi; «**đậm**» giữ nguyên."""
    s = "HLA-B*58:01 và HLA-B*15:02, **đậm**"
    r = VD.thoat_sao(s)
    assert r == "HLA-B\\*58:01 và HLA-B\\*15:02, **đậm**" and VD.thoat_sao(r) == r
    assert "HLA-B\\*58:01" in "\n".join(VD._the(_m(hanh_dong="Xét nghiệm HLA-B*58:01, HLA-B*15:02")))


def test_lien_url_chi_nhan_http_va_nhan_thuoc_mo_dailymed():
    k = "0a1b2c3d-0a1b-0a1b-0a1b-0a1b2c3d4e5f"
    x = VD.lien_url("https://api.fda.gov/drug/label.json?search=set_id:%s" % k)
    assert x.startswith("[Nhãn thuốc trên DailyMed](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=%s)" % k) and "openFDA" in x
    assert VD.lien_url("https://www.ema.europa.eu/a (b)").startswith("[Tài liệu gốc (ema.europa.eu)](https://www.ema.europa.eu/a%20")
    assert VD.lien_url("javascript:alert(1)") == "" and VD.lien_url("") == ""
    h = _y(VD._the(_m(pmid="", doi="", ho_so="", url="https://kcb.vn/a")))
    assert h["Tài liệu gốc"] == "[Tài liệu gốc (kcb.vn)](https://kcb.vn/a)"


def test_ma_dashboard_ban_tin_va_canh_bao_thuoc_khong_xep_vao_chuyen_khoa():
    diem = {"Tim mạch": 9, "Nội tiết": 4}
    assert VD.chon_chuyen_khoa(diem, "x", "AnToanThuoc_X_20261201")[0] == VD.CANH_BAO_THUOC
    chinh, phu = VD.chon_chuyen_khoa(diem, "x", "CapNhatTuan_W49")
    assert chinh == VD.BAN_TIN and "Tim mạch" in phu, "chuyên khoa EndNote đã nối vẫn giữ làm phụ"
    assert VD.chon_chuyen_khoa(diem, "x", "SuyTim_20261201")[0] == "Tim mạch"


def test_phan_cach_doc_la_cau_hoi_khi_kham_ung_dung_muc_cua_trang():
    L = VD.phan_cach_doc()
    b = _bang(L)[0]
    assert b[0] == ["Câu hỏi khi khám", "Đọc ở mục"] and [h[1] for h in b[1:]] == list(VD.MUC) and len(VD.CAU_HOI_MUC) == len(VD.MUC)
    assert "mermaid" not in "\n".join(L) and not re.search("[①②③④⑤⑥]", "\n".join(L))
    _bang_chuan(L)


# ───────────────────────────── ⑦ nối vào xuat_obsidian ─────────────────────────────
def _chu_de(ten_tep, items, question=None):
    data = {"meta": {"question": question or "Câu hỏi %s" % ten_tep, "updated": "2026-11-01", "pico": {"P": "p", "I": ["i1", "i2"]}},
            "summary": {"conclusion": "Kết luận", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": items, "etd": {"recommendation": "r", "strength": "weak"}}
    return X.ChuDe(slug=X.slug_chu_de(ten_tep), tep=ten_tep, sha="s", data=data)


def _it(pmid, dec="apply", **kw):
    it = {"title": "Mục %s" % pmid, "pmid": pmid, "decision": dec, "design": "RCT", "effectText": "NNT 10", "gradeLevel": "mod",
          "source": "Nguồn", "dateVersion": "2025", "action": "Làm X", "monitoring": "Đo lại"}
    it.update(kw)
    return it


def _bo():
    # mục dashboard thật luôn có `id` (đo 05/12/2026: 0/7190 mục thiếu) ⇒ fixture mang id như dữ liệu thật
    cu = _chu_de("WebDashboard_EBM_VanDeCuThe_A_20260601.html", [_it("111", id="ITEM-01")], question="Rung nhĩ: kháng đông")
    moi = _chu_de("WebDashboard_EBM_VanDeCuThe_A_20261101.html", [_it("111", id="ITEM-01"),
                                                                   _it("222", id="ITEM-02", vn=CAN + " có DOAC",
                                                                       references=["Smith J, et al. Trial A. N Engl J Med. 2025. PMID:222."])],
                  question="Rung nhĩ: kháng đông")
    khac = _chu_de("WebDashboard_EBM_VanDeCuThe_B_20261101.html",
                   [_it("333", id="ITEM-01", vn="Áp dụng được — cần xác nhận HBIG sẵn có tại cơ sở sản khoa.",
                        monitoring="Đo lại [CẦN ĐỌC TOÀN VĂN]", action="Làm X [BHYT CẦN XÁC NHẬN TẠI ĐƠN VỊ]."),
                    _it("334", id="ITEM-02", effectText="", effect={"measure": "Se", "effectText": "Độ nhạy gộp 95,9 phần trăm"}),
                    _it("335", id="ITEM-03", effectText="", effect={"measure": "Tử vong", "ci": "8,83 so với 10,38; p=0,03"})],
                   question="Độ tươi")
    return cu, moi, khac


def test_dung_ban_sao_ho_so_chi_cho_ban_hien_hanh_va_trang_dau_co_bang():
    cu, moi, khac = _bo()
    a = X.dung_ban_sao([cu, moi, khac], [], X.NguonRut(), dt.date(2026, 12, 5))
    hs = sorted(k for k in a if k.startswith(VD.THU_MUC + "/"))
    assert hs == ["%s/Rung nhĩ — kháng đông.md" % VD.THU_MUC, "%s/Độ tươi (2).md" % VD.THU_MUC], "tên «Độ tươi» đã thuộc trang chỉ mục cố định"
    t = a["%s/Rung nhĩ — kháng đông.md" % VD.THU_MUC]
    assert t.startswith("---\nebm_sinh_tu_dong: true") and 'loai: "ho-so-van-de"' in t and "ebm_van_de: %d" % VD.PHIEN_BAN in t
    assert "\n- **Hồ sơ chứng cứ đầy đủ:** [Mở hồ sơ chứng cứ đầy đủ của dashboard](../03%%20Chủ%%20đề/%s.md)\n" % moi.slug in t
    assert "- Các bản trước (1): [bản 01/06/2026](../03%%20Chủ%%20đề/%s.md)" % cu.slug in t
    assert "\n- **Can thiệp (I):** i1 · i2\n" in t and "\n- **Độ mạnh:** Yếu/có điều kiện\n" in t and "khau_cho: []" in t
    assert not [k for k, v in a.items() if "XÁC NHẬN TẠI ĐƠN VỊ" in v or "xác nhận điều kiện tại đơn vị" in v], \
        "vault không còn cụm từ ở bất kỳ trang nào (kể cả chữ cố định của trang đầu)"
    assert "\n- **Bối cảnh Việt Nam:** Chưa xác minh có DOAC\n" in t, "bỏ cụm từ nhưng không biến điều chưa chắc thành khẳng định"
    t2 = a["%s/Độ tươi (2).md" % VD.THU_MUC]
    assert "\n- **Khuyến cáo / hành động:** Làm X [BHYT: chưa xác minh].\n" in t2, "ngoặc kèm chữ khác: bỏ cụm từ, giữ chữ đó và nghĩa chưa chắc"
    assert "\n- **Bối cảnh Việt Nam:** Áp dụng được — cần xác nhận HBIG sẵn có tại cơ sở sản khoa.\n" in t2, "văn xuôi giữ nguyên"
    assert "\n- **Theo dõi:** Đo lại [CẦN ĐỌC TOÀN VĂN]\n" in t2, "nhãn chứng cứ giữ nguyên"
    assert "\n- **Hiệu quả trên kết cục:** Độ nhạy gộp 95,9 phần trăm\n" in t2, "effect.effectText lồng được đọc"
    assert "\n- **Hiệu quả trên kết cục:** Tử vong: 8,83 so với 10,38; p=0,03\n" in t2, "văn mô tả không mang nhãn «95% CI»"
    assert "[PubMed 222](https://pubmed.ncbi.nlm.nih.gov/222/) · [Hồ sơ nguồn trong kho](../04%20Bằng%20chứng/PMID%20222.md)" in t
    assert "#### Khuyến cáo ITEM-02" in t, "thẻ đánh theo mã dashboard"
    assert "\n- **Tài liệu tham khảo:** Smith J, et al. Trial A. N Engl J Med. 2025. PMID:222.\n" in t, "trích dẫn Vancouver của dashboard"
    dau = a[X.TEN_TRANG_DAU]
    assert "## Vấn đề lâm sàng theo chuyên khoa" in dau
    assert "[Rung nhĩ — kháng đông](00%20Vấn%20đề%20lâm%20sàng/Rung%20nhĩ%20—%20kháng%20đông.md)" in dau
    assert "[Độ tươi (2)](00%20Vấn%20đề%20lâm%20sàng/Độ%20tươi%20%282%29.md)" in dau, "ngoặc trong tên tệp được mã hoá"
    assert dau.index("## Vấn đề lâm sàng theo chuyên khoa") < dau.index("## Phụ lục kỹ thuật cho quản lý kho")
    assert "### %s\n\n2 vấn đề." % VD.CHUA_XEP in dau, "không đưa cây EndNote ⇒ nói thẳng «Chưa xếp», không đoán theo tên bệnh"
    assert "[!" not in dau.split("## " + VD.TIEU_DE_PHU_LUC)[0], "phần đọc của trang đầu không callout"
    _neo_trung(dau.split("\n"))


def test_ten_ho_so_khong_dung_ten_ghi_chu_nao_khac_va_tat_dinh():
    ds = list(_bo())
    a = X.dung_ban_sao(ds, [], X.NguonRut(), dt.date(2026, 12, 5))
    assert a == X.dung_ban_sao(list(reversed(ds)), [], X.NguonRut(), dt.date(2026, 12, 5)), "đổi thứ tự dashboard không đổi tệp nào"
    hs = {Path(k).stem.casefold() for k in a if k.startswith(VD.THU_MUC + "/")}
    khac = {Path(k).stem.casefold() for k in a if k.endswith(".md") and not k.startswith(VD.THU_MUC + "/")}
    assert hs and not (hs & khac)
    assert all(not re.search(r'[\\:*?"<>|#^\[\]]', Path(k).stem) for k in a if k.startswith(VD.THU_MUC + "/"))


def test_tat_mo_dun_thi_bo_cuc_trang_dau_cu_va_luot_sinh_van_chay(monkeypatch):
    monkeypatch.setattr(X, "VD", None)
    a = X.dung_ban_sao(list(_bo()), [], X.NguonRut(), dt.date(2026, 12, 5))
    assert not any(k.startswith(VD.THU_MUC + "/") for k in a)
    dau = a[X.TEN_TRANG_DAU]
    assert "## Vấn đề lâm sàng theo chuyên khoa" not in dau and "## Số liệu" in dau
    assert "%s/%s.md" % (X.THU_MUC_CHU_DE, _bo()[1].slug) in a


def _vault_tuoi(tmp_path, goc):
    """Manifest «tươi» theo mẫu các lớp trước (test_obsidian_viec_cho_20261203), trừ khoá `van_de` do test tự đặt."""
    vault = tmp_path / "vault"
    vault.mkdir()
    tep = {rel: X.sha16(van) for rel, van in X.khung_nhin_bases().items()}
    for rel, co in ((X.DUONG_BAN_DO_TRANG, X.BD), (X.DUONG_DONG_BO, X.DBN), (X.DUONG_THAY_DOI, X.TD),
                    (X.DUONG_KHOANG_TRONG, X.KT), (X.DUONG_DE_XUAT, X.KT), (X.DUONG_VIEC_CHO, X.VC),
                    (X.DUONG_KET_NOI_TRANG, X.KN)):     # trang «Bản đồ kết nối chứng cứ» (20/12/2026)
        if co is not None:
            tep[rel] = "0" * 16
    mf = {"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tao_luc": "2026-12-05T10:00:00", "nguon": {}, "so_rut_sha": "", "tep": tep}
    if X.VC is not None:
        mf["viec_cho"] = {"van_tay": X.van_tay_viec_cho(goc)}
    if X.DCC is not None:
        mf["tep"][X.DUONG_DONG_CHAY] = "0" * 16
        mf["dong_chay"] = {"van_tay": X.van_tay_dong_chay(goc)}
    return vault, mf


def test_da_cu_khi_manifest_thieu_hoac_lech_phien_ban_lop(tmp_path):
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards").mkdir(parents=True)
    bg = dt.datetime(2026, 12, 5, 11, 0, 0)
    vault, mf = _vault_tuoi(tmp_path, goc)
    for van_de in (None, {"phien_ban": VD.PHIEN_BAN - 1}, {}):
        if van_de is None:
            mf.pop("van_de", None)
        else:
            mf["van_de"] = van_de
        (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8", newline="\n")
        cu, vi = X.da_cu(vault, goc, bg)
        assert cu is True and "lớp hồ sơ vấn đề lâm sàng chưa có hoặc đã đổi khuôn" in vi and X.VD.THU_MUC in vi
    mf["van_de"] = {"phien_ban": X.VD.PHIEN_BAN}
    mf["ket_noi"] = {"phien_ban": X.KN.PHIEN_BAN}
    mf["the_kham"], mf["ten_goi"] = {"phien_ban": X.TK.PHIEN_BAN}, X.sha16(X.doc_chu_ten_goi())   # thẻ khám nhanh, tên gọi khác (23/12/2026)
    mf["ly_do_kham"] = X.dau_ly_do_kham(X.doc_ly_do_kham())   # tìm theo lý do khám (23/12/2026)
    mf["hinh_anh"] = X.sha16(X.doc_chu_hinh_anh()) if X.doc_chu_hinh_anh() else ""   # bảng nối hình ảnh (25/12/2026)
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8", newline="\n")
    assert X.da_cu(vault, goc, bg) == (False, "")
    for hinh in (None, "vân tay cũ"):                  # bảng nối hình ảnh đổi, hoặc vault chưa từng có hình (25/12/2026) ⇒ bản sao cũ
        mf.pop("hinh_anh", None) if hinh is None else mf.update(hinh_anh=hinh)
        (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8", newline="\n")
        cu, vi = X.da_cu(vault, goc, bg)
        assert cu is True and "bảng nối hình ảnh" in vi


def test_thu_muc_ho_so_dung_dau_va_khong_trong_chi_muc_bo_qua():
    assert VD.THU_MUC.startswith("00 ") and VD.THU_MUC < X.THU_MUC_CHU_DE
    assert VD.PHIEN_BAN >= 1 and isinstance(VD.PHIEN_BAN, int)


# ───────────────────────────── ⑧ vòng 3: văn phong chuẩn + liên kết bấm được ─────────────────────────────
def test_ma_hoa_duong_giu_chu_viet_ma_hoa_ky_tu_pha_cu_phap():
    assert VD.ma_hoa_duong("00 Vấn đề lâm sàng/Độ tươi (2).md") == "00%20Vấn%20đề%20lâm%20sàng/Độ%20tươi%20%282%29.md"
    assert VD.ma_hoa_duong("a|b%c#d") == "a%7Cb%25c%23d"
    assert VD.neo("2. Kết luận cho thực hành") == "#2.%20Kết%20luận%20cho%20thực%20hành"
    assert VD.url_doi("10.1016/S0140-6736(24)00001-2") == "https://doi.org/10.1016/S0140-6736%2824%2900001-2"
    assert VD.url_pubmed("38852583") == "https://pubmed.ncbi.nlm.nih.gov/38852583/"


def test_doi_lien_ket_tuong_doi_tu_thu_muc_trang_bo_qua_khoi_ma_va_ten_trung():
    duong = VD.ban_do_duong(["03 Chủ đề/A_1.md", "00 Bắt đầu.md", "00 Vấn đề lâm sàng/Bệnh A.md", "x/Trùng.md", "y/Trùng.md",
                             "z/Hình.canvas"])
    assert "Trùng" not in duong and "Hình" not in duong and duong["A_1"] == "03 Chủ đề/A_1.md"
    t = "\n".join(["Xem [[A_1]] · [[00 Bắt đầu|Trang đầu]] · [[A_1#Kết luận thực hành]] · [[Trùng]] · [[Không có]]",
                   "| Ô | [[A_1\\|Mở hồ sơ]] |", "```", "[[A_1]]", "```", "Sau khối: [[A_1]]"])
    ra = VD.doi_lien_ket(t, "00 Vấn đề lâm sàng/Bệnh A.md", duong).split("\n")
    assert ra[0] == ("Xem [A_1](../03%20Chủ%20đề/A_1.md) · [Trang đầu](../00%20Bắt%20đầu.md) · "
                     "[A_1 › Kết luận thực hành](../03%20Chủ%20đề/A_1.md#Kết%20luận%20thực%20hành) · [[Trùng]] · [[Không có]]"), \
        "tên trùng nhiều tệp / không có trong vault ⇒ giữ [[…]], không đoán đường dẫn"
    assert ra[1] == "| Ô | [Mở hồ sơ](../03%20Chủ%20đề/A_1.md) |", "bí danh trong bảng (`\\|`) không vỡ cột"
    assert ra[3] == "[[A_1]]" and ra[5] == "Sau khối: [A_1](../03%20Chủ%20đề/A_1.md)", "không đụng khối mã, ra khỏi khối thì đổi tiếp"
    assert VD.doi_lien_ket("[[Bệnh A]]", "00 Bắt đầu.md", duong) == "[Bệnh A](00%20Vấn%20đề%20lâm%20sàng/Bệnh%20A.md)"


def test_ket_luan_tach_cau_giu_nguyen_van_va_ban_cap_nhat_moi_nhat_truoc():
    kl = ("Trục dự phòng là kiểm soát HA (<130/80; vd. ở người cao tuổi. Thận trọng) và statin. TS. Nguyễn A. B. đã viết. "
          "Điểm mới 2025: CREST-2 cho thấy lợi ích. Bản 05/11/2026: phân tích gộp củng cố ITEM-03. Không đổi mục nào. "
          "Sửa theo toàn văn 20/11/2026: ITEM-04 sửa con số. Cần bác sĩ kiểm chứng trước khi áp dụng.")
    chinh, ban = VD.ket_luan_cau_truc(kl)
    assert chinh == ("Trục dự phòng là kiểm soát HA (<130/80; vd. ở người cao tuổi. Thận trọng) và statin.",
                     "TS. Nguyễn A. B. đã viết.", "Điểm mới 2025: CREST-2 cho thấy lợi ích."), \
        "không cắt trong ngoặc, sau chữ viết tắt hay chữ cái đơn"
    assert ban == (("20/11/2026", "Sửa theo toàn văn 20/11/2026: ITEM-04 sửa con số."),
                   ("05/11/2026", "Bản 05/11/2026: phân tích gộp củng cố ITEM-03. Không đổi mục nào.")), \
        "bản cập nhật mới nhất trước; câu sau một bản thuộc bản đó"
    ghep = " ".join(chinh + tuple(x for _, x in reversed(ban)))
    assert ghep == kl.replace(" Cần bác sĩ kiểm chứng trước khi áp dụng.", ""), "không rơi chữ nào ngoài câu nhắc kiểm chứng"
    assert VD.ket_luan_cau_truc("") == ((), ())
    assert VD.ket_luan_cau_truc("(7) Cập nhật 2/9/2026 — đặt cạnh: X.")[1] == (("02/09/2026", "(7) Cập nhật 2/9/2026 — đặt cạnh: X."),)


def test_ma_khuyen_cao_thanh_lien_ket_chi_khi_the_co_tren_trang():
    muc = [_m(3), _m(4, ma="ITEM-4")]
    assert VD.gan_lien_ma("xem ITEM-03, ITEM-04, ITEM-99 và XITEM-03", muc) == \
        "xem [ITEM-03](#Khuyến%20cáo%20ITEM-03), [ITEM-04](#Khuyến%20cáo%20ITEM-4), ITEM-99 và XITEM-03"
    assert VD.gan_lien_ma("dùng [ITEM-03: tổng quan]", muc) == "dùng \\[[ITEM-03](#Khuyến%20cáo%20ITEM-03): tổng quan]", \
        "«[» đứng trước mã được thoát — không sinh «[[» (Obsidian đọc là mở liên kết vault)"
    assert VD.tieu_de_the(_m(5, ma="")) == "Khuyến cáo số 5" and VD.tieu_de_the(_m(6, ma="ITEM:6")) == "Khuyến cáo số 6", \
        "không có mã / mã có ký tự làm gãy neo ⇒ đánh theo số thứ tự, không bịa mã"


def test_lien_ket_ngoai_pubmed_doi_ma_hoa_ngoac_va_khoang_trang():
    assert VD.url_pubmed(" 12345678 ") == "https://pubmed.ncbi.nlm.nih.gov/12345678/"
    assert VD.url_doi("10.1016/S0140-6736(20)30001-1") == "https://doi.org/10.1016/S0140-6736%2820%2930001-1", \
        "DOI có ngoặc (Lancet, Elsevier) phải mã hoá — «)» chưa mã hoá cắt cụt liên kết Markdown"
    t = "\n".join(VD._the(_m(2, doi="10.1002/(SICI)1097 x")))
    assert "[DOI 10.1002/(SICI)1097 x](https://doi.org/10.1002/%28SICI%291097%20x)" in t


def test_trang_ket_luan_la_danh_sach_cau_va_khoi_cap_nhat_moi_cau_mot_dong():
    v = _v(muc=[_m(1), _m(2)], ket_luan="Câu một nhắc ITEM-02. Câu hai. Bản 05/11/2026: thêm ITEM-01. Không đổi mục nào. "
                                         "Sửa 20/11/2026: chỉnh con số. Cần bác sĩ kiểm chứng.")
    L = VD.trang(v, "Bệnh A")
    t = "\n".join(L)
    assert "## 2. Kết luận cho thực hành\n\n1. Câu một nhắc [ITEM-02](#Khuyến%20cáo%20ITEM-02).\n2. Câu hai.\n" in t
    assert ("### Lịch sử cập nhật\n\nMới nhất trước." in t
            and "**Cập nhật ngày 20/11/2026**\n\n- Sửa 20/11/2026: chỉnh con số.\n\n"
                "**Cập nhật ngày 05/11/2026**\n\n- Bản 05/11/2026: thêm [ITEM-01](#Khuyến%20cáo%20ITEM-01).\n- Không đổi mục nào.\n" in t), \
        "bản cập nhật mới nhất trước, mỗi câu một dòng — không nhét đoạn dài vào ô bảng"
    assert not [x for x in _bang(L) if "Nội dung cập nhật" in x[0]], "bản cập nhật không còn nằm trong bảng"
    assert t.count("Cần bác sĩ kiểm chứng") == 2, "lời nhắc ở đầu + cuối trang, không lặp trong kết luận"
    _neo_trung(L)
    _bang_chuan(L)
    assert "## 2. Kết luận cho thực hành\n\nDashboard chưa ghi kết luận." in "\n".join(VD.trang(_v(ket_luan=""), "Bệnh A"))


RE_MD = re.compile(r"\[(?:[^\[\]\\]|\\.)*\]\(([^)\s]+)\)")
RE_WIKI_KHONG_MD = re.compile(r"\[\[[^\]]+\.(?:base|canvas)(?:\\?\|[^\]]*)?\]\]")


def test_moi_lien_ket_cua_ho_so_va_trang_dau_trung_tep_va_tieu_de_co_that():
    a = X.dung_ban_sao(list(_bo()), [], X.NguonRut(), dt.date(2026, 12, 5))
    tieu_cua = {rel: {re.sub(r"^#+ ", "", x) for x in van.split("\n") if re.match(r"#{1,6} ", x)} for rel, van in a.items()}
    for rel in [k for k in a if k.startswith(VD.THU_MUC + "/")] + [X.TEN_TRANG_DAU]:
        than = a[rel].split("\n---\n", 1)[1]
        con = RE_WIKI_KHONG_MD.sub("", than).replace("[\\[", "")
        assert "[[" not in con, "%s còn liên kết [[…]] tới ghi chú .md chưa đổi: %s" % (rel, con[con.index("[["):][:80])
        so = 0
        for m in RE_MD.finditer(than):
            dich = m.group(1)
            so += 1
            if dich.startswith("https://"):
                assert dich.startswith(("https://pubmed.ncbi.nlm.nih.gov/", "https://doi.org/")), dich
                continue
            duong, _, sub = dich.partition("#")
            dich_vault = posixpath.normpath(posixpath.join(posixpath.dirname(rel), unquote(duong))) if duong else rel
            assert dich_vault in a, "%s: liên kết gãy %s" % (rel, dich)
            if sub:
                assert unquote(sub) in tieu_cua[dich_vault], "%s: neo gãy %s" % (rel, dich)
        assert so > 5, rel


# ───────────────────────────── ⑧ vòng 4 — bỏ cụm từ «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» ─────────────────────────────
# Bác sĩ 05/12/2026: «Bỏ dòng xác nhận tại đơn vị với tất cả vấn đề tương tự», rồi nói rõ «Chỉ là bỏ cụm từ [CẦN XÁC NHẬN TẠI ĐƠN VỊ]»
# ⇒ chỉ bỏ đúng nhãn, giữ MỌI chữ khác. Câu mẫu lấy từ dashboard thật (đo 05/12/2026), rút gọn phần không liên quan. 22/12/2026: chỗ
# bỏ nhãn làm câu cụt hoặc biến điều chưa chắc thành khẳng định thì thay bằng «chưa xác minh».
@pytest.mark.parametrize("goc,sau", [
    ("[CẦN XÁC NHẬN TẠI ĐƠN VỊ] sẵn có phế dung kế tại tuyến; nếu thiếu, chuyển tuyến đo trước khi khẳng định chẩn đoán.",
     "Chưa xác minh sẵn có phế dung kế tại tuyến; nếu thiếu, chuyển tuyến đo trước khi khẳng định chẩn đoán."),
    ("Thuốc có trong danh mục BHYT. Tờ hướng dẫn tại VN: [CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Thuốc có trong danh mục BHYT. Tờ hướng dẫn tại VN: chưa xác minh."),
    ("Oxy liều cao tại nhà cần thiết bị — [CẦN XÁC NHẬN TẠI ĐƠN VỊ] khả năng cung ứng tại địa phương.",
     "Oxy liều cao tại nhà cần thiết bị — khả năng cung ứng tại địa phương."),
    ("⏳ chưa có số nền — [CẦN XÁC NHẬN TẠI ĐƠN VỊ — đếm 2 tuần đầu làm nền]", "⏳ chưa có số nền — [đếm 2 tuần đầu làm nền]"),
    ("Theo dõi mỗi tháng [CẦN XÁC NHẬN TẠI ĐƠN VỊ — CANMAT không nêu tần suất].", "Theo dõi mỗi tháng [CANMAT không nêu tần suất]."),
    ("Chi phí [chi phí IGRA, BHYT CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Chi phí [chi phí IGRA, BHYT: chưa xác minh]."),
    ("Quy trình [CẦN XÁC NHẬN TẠI ĐƠN VỊ: quy định BHYT/quy trình khám].", "Quy trình [quy định BHYT/quy trình khám: chưa xác minh]."),
    ("Ghi [X CẦN XÁC NHẬN TẠI ĐƠN VỊ — Y].", "Ghi [X — Y: chưa xác minh]."),
    ("Liều [CẦN ĐỌC TOÀN VĂN; CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Liều [CẦN ĐỌC TOÀN VĂN]."),
    ("Câu một. [CẦN XÁC NHẬN TẠI ĐƠN VỊ] câu hai. Câu ba.", "Câu một. Câu hai. Câu ba."),
    ("Tăng thuốc (tần suất: bước vận hành — [CẦN XÁC NHẬN TẠI ĐƠN VỊ]); hỏi chóng mặt", "Tăng thuốc (tần suất: bước vận hành); hỏi chóng mặt"),
    ("Chi phí cao — BHYT [CẦN XÁC NHẬN TẠI ĐƠN VỊ]; chương trình tập", "Chi phí cao — BHYT chưa xác minh; chương trình tập"),
    ("Acid folic trong thai kỳ [BHYT CẦN XÁC NHẬN TẠI ĐƠN VỊ]. Câu sau.", "Acid folic trong thai kỳ [BHYT: chưa xác minh]. Câu sau."),
    ("Tần suất 3 tháng [CẦN XÁC NHẬN TẠI ĐƠN VỊ về thuốc sẵn có].", "Tần suất 3 tháng [thuốc sẵn có: chưa xác minh]."),
    ("Có lợi nơi nguồn lực hạn chế — [CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Có lợi nơi nguồn lực hạn chế."),
    ("[CẦN XÁC NHẬN TẠI ĐƠN VỊ]: có máy.", "Chưa xác minh: có máy."),
    ("X, [CẦN XÁC NHẬN TẠI ĐƠN VỊ], Y.", "X, Y."),
    ("A; [CẦN XÁC NHẬN TẠI ĐƠN VỊ]; B.", "A; B."),
    ("Có thuốc ([CẦN XÁC NHẬN TẠI ĐƠN VỊ]).", "Có thuốc."),
    ("Có thuốc [CẦN XÁC NHẬN tại đơn vị].", "Có thuốc."),
    ("Có thuốc [cần xác nhận tại đơn vị].", "Có thuốc."),
    ("Có thuốc, [CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Có thuốc."),
    ("Câu một.[CẦN XÁC NHẬN TẠI ĐƠN VỊ] câu hai.", "Câu một. Câu hai."),
    ("Dòng một.\n[CẦN XÁC NHẬN TẠI ĐƠN VỊ] có máy.\nDòng ba.", "Dòng một.\nChưa xác minh có máy.\nDòng ba."),
    (unicodedata.normalize("NFD", "[CẦN XÁC NHẬN TẠI ĐƠN VỊ] có máy."), "Chưa xác minh có máy."),
    ("[CẦN XÁC NHẬN TẠI ĐƠN VỊ]", ""),
    # 22/12/2026 — bỏ nhãn làm câu cụt hoặc đổi nghĩa ⇒ «chưa xác minh». Câu lấy từ dashboard hiện hành.
    ("Thuốc đã có mặt trên thị trường một số nước châu Á [CẦN XÁC NHẬN TẠI ĐƠN VỊ về Việt Nam].",
     "Thuốc đã có mặt trên thị trường một số nước châu Á [Việt Nam: chưa xác minh]."),
    ("còn tình trạng lưu hành thì [CẦN XÁC NHẬN TẠI ĐƠN VỊ] tại Cục Quản lý Dược.",
     "còn tình trạng lưu hành thì chưa xác minh tại Cục Quản lý Dược."),
    ("báo cáo ADR qua Trung tâm DI&ADR Quốc gia cần [CẦN XÁC NHẬN TẠI ĐƠN VỊ]. Câu sau.",
     "báo cáo ADR qua Trung tâm DI&ADR Quốc gia cần xác minh. Câu sau."),
    ("chuyển mẫu/chuyển tuyến khi cần [CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "chuyển mẫu/chuyển tuyến khi cần."),
    ("Bằng chứng gần nhất với người Việt; vẫn [CẦN XÁC NHẬN TẠI ĐƠN VỊ] trước khi đặt ngưỡng.",
     "Bằng chứng gần nhất với người Việt; vẫn cần xác minh trước khi đặt ngưỡng."),
    ("GLP-1 RA tiêm chi phí cao (ITEM-02): [CẦN XÁC NHẬN TẠI ĐƠN VỊ] về sẵn có và BHYT.",
     "GLP-1 RA tiêm chi phí cao (ITEM-02): chưa xác minh về sẵn có và BHYT."),
    ("Tuổi già đơn độc. [CẦN XÁC NHẬN TẠI ĐƠN VỊ] về việc bố trí góc đo huyết áp.", "Tuổi già đơn độc. Chưa xác minh về việc bố trí góc đo huyết áp."),
    ("Kỹ thuật đã tiến bộ (ITEM-27) [CẦN XÁC NHẬN TẠI ĐƠN VỊ] về kỹ thuật sẵn có.", "Kỹ thuật đã tiến bộ (ITEM-27); chưa xác minh về kỹ thuật sẵn có."),
    ("Có thể giảm chi phí — cân nhắc nguy cơ bùng phát [CẦN XÁC NHẬN TẠI ĐƠN VỊ] về chính sách BHYT.",
     "Có thể giảm chi phí — cân nhắc nguy cơ bùng phát; chưa xác minh về chính sách BHYT."),
    ("Đo huyết áp chuẩn hoá khả thi tại phòng khám [CẦN XÁC NHẬN TẠI ĐƠN VỊ] quy trình đo.",
     "Đo huyết áp chuẩn hoá khả thi tại phòng khám; chưa xác minh quy trình đo."),
    ("thuốc sinh học cần chuyên khoa + [CẦN XÁC NHẬN TẠI ĐƠN VỊ] chi phí/BHYT.", "thuốc sinh học cần chuyên khoa + chưa xác minh chi phí/BHYT."),
    ("đo tryptase [CẦN XÁC NHẬN TẠI ĐƠN VỊ] tùy phòng xét nghiệm sẵn có.", "đo tryptase tùy phòng xét nghiệm sẵn có."),
    ("Mỗi mục có trường vn; giá/BHYT/sẵn có [CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Mỗi mục có trường vn; giá/BHYT/sẵn có chưa xác minh."),
    ("Mọi phát biểu về sẵn có đều gắn nhãn [CẦN XÁC NHẬN TẠI ĐƠN VỊ] vì trang này không tra cứu được.",
     "Mọi phát biểu về sẵn có đều gắn nhãn «chưa xác minh» vì trang này không tra cứu được."),
    ("Bắt đầu bằng phiên bản ngắn [CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Bắt đầu bằng phiên bản ngắn."),
    ("đây là chỉ định NGOÀI NHÃN - [CẦN XÁC NHẬN TẠI ĐƠN VỊ] quy định kê ngoài nhãn.", "đây là chỉ định NGOÀI NHÃN - quy định kê ngoài nhãn."),
    ("chi trả cho finasteride: [CẦN XÁC NHẬN TẠI ĐƠN VỊ] (ITEM-01).", "chi trả cho finasteride: chưa xác minh (ITEM-01)."),
    ("Có thể triển khai ngay. [CẦN XÁC NHẬN TẠI ĐƠN VỊ] — phác đồ đa chuyên khoa.", "Có thể triển khai ngay. Chưa xác minh — phác đồ đa chuyên khoa."),
    ("Tiotropium sẵn có [CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Tiotropium sẵn có."),
    ("Thuốc này — tại Việt Nam [CẦN XÁC NHẬN TẠI ĐƠN VỊ].", "Thuốc này — tại Việt Nam."),
    ("Dữ liệu chưa có số liệu chi phí. [CẦN XÁC NHẬN TẠI ĐƠN VỊ]", "Dữ liệu chưa có số liệu chi phí."),
    ("quy đổi đơn vị rượu theo đồ uống ở Việt Nam [CẦN XÁC NHẬN TẠI ĐƠN VỊ] (bia, rượu trắng).",
     "quy đổi đơn vị rượu theo đồ uống ở Việt Nam (bia, rượu trắng)."),
])
def test_bo_cum_tu_can_xac_nhan_tai_don_vi_giu_moi_chu_khac(goc, sau):
    assert VD.bo_nhan_don_vi(goc) == sau
    assert VD.bo_nhan_don_vi(sau) == sau, "áp lần hai không đổi gì"


@pytest.mark.parametrize("giu", [
    "Liều 10 mg [CẦN ĐỌC TOÀN VĂN].", "[CẦN XÁC NHẬN] liều ở người suy thận.", "Thuốc A [CẦN KIỂM TRA DANH MỤC TẠI VIỆT NAM].",
    "[CẦN xác nhận công cụ sẵn có tại đơn vị]", "Cần xét nghiệm HBsAg — xác nhận tại đơn vị trước khi cân nhắc ngừng.",
    "Hạ tầng, chi phí — cần xác nhận tại đơn vị.", "[CẦN đọc toàn văn; CẦN xác nhận năng lực đo tại đơn vị]",
    "Diễn giải theo nguồn lực tại đơn vị.", "Không có nhãn nào ở đây", "[CẦN XÁC NHẬN TẠI CƠ SỞ] có máy.",
    "Phụ thuộc chi trả tại đơn vị — đã gắn nhãn CẦN XÁC NHẬN TẠI ĐƠN VỊ ở từng mục liên quan.", "Dòng một.\nDòng hai.",
    unicodedata.normalize("NFD", "Cần xét nghiệm tại đơn vị."), "  khoảng trắng đầu và cuối  "])
def test_chu_khong_phai_cum_tu_do_giu_nguyen_doi_tuong(giu):
    assert VD.bo_nhan_don_vi(giu) is giu, "«chỉ là bỏ cụm từ [CẦN XÁC NHẬN TẠI ĐƠN VỊ]» ⇒ mọi chữ khác giữ NGUYÊN đối tượng"


def test_bo_nhan_data_long_nhau_khong_sua_dau_vao_va_bo_phan_tu_chi_co_nhan():
    d = {"items": [{"vn": CAN, "action": "Làm X %s." % CAN, "safety": 3, "refs": [CAN, "", "Tài liệu A."]}],
         "summary": {"doNow": ["%s có máy." % CAN, "Làm A"]}, "can_xac_nhan": ["Hạ tầng — cần xác nhận tại đơn vị.", CAN + " giá"]}
    goc = repr(d)
    r = VD.bo_nhan_don_vi_data(d)
    assert repr(d) == goc, "không sửa dữ liệu đầu vào"
    assert r["items"][0] == {"vn": "", "action": "Làm X.", "safety": 3, "refs": ["", "Tài liệu A."]}, "phần tử vốn rỗng giữ nguyên"
    assert r["summary"]["doNow"] == ["Chưa xác minh có máy.", "Làm A"]
    assert r["can_xac_nhan"] == ["Hạ tầng — cần xác nhận tại đơn vị.", "Giá"], "chỉ bỏ cụm từ, không bỏ cả dòng"


def test_bo_nhan_vault_loc_chu_de_va_kho_tom_tat_moi_ban_mot_lan_giu_chu_goc_de_do(monkeypatch):
    cd = X.ChuDe(slug="A", tep="A.html", sha="s", data={"items": [{"vn": CAN + " có DOAC", "action": "Làm X"}]})
    ban = types.SimpleNamespace(tt={"can_xac_nhan": [CAN + " sẵn có xét nghiệm", "Liều [CẦN ĐỌC TOÀN VĂN]"],
                                    "kha_nang_ap_dung": {"trien_khai_viet_nam": "Có BHYT. [CẦN XÁC NHẬN]"}})
    kho = types.SimpleNamespace(do_duoc=True, theo_pmid={"1": ban}, theo_doi={"10.1/x": ban})
    goi = []
    goc_loc = X.VD.bo_nhan_don_vi_data           # mô-đun mà xuat_obsidian thật sự dùng (đệ quy đi qua tên toàn cục)
    monkeypatch.setattr(X.VD, "bo_nhan_don_vi_data", lambda o: (goi.append(1) if (o is cd.data or o is ban.tt) else None) or goc_loc(o))
    (moi,) = X.bo_nhan_don_vi_vault([cd], kho)
    monkeypatch.undo()
    assert len(goi) == 2, "một chủ đề + một bản tóm tắt (bản nằm ở cả hai bảng chỉ lọc một lần)"
    assert moi.data["items"][0] == {"vn": "Chưa xác minh có DOAC", "action": "Làm X"} and moi.data_goc is cd.data
    assert cd.data["items"][0]["vn"].startswith(CAN)
    assert ban.tt == {"can_xac_nhan": ["Chưa xác minh sẵn có xét nghiệm", "Liều [CẦN ĐỌC TOÀN VĂN]"],
                      "kha_nang_ap_dung": {"trien_khai_viet_nam": "Có BHYT. [CẦN XÁC NHẬN]"}}
    (lai,) = X.bo_nhan_don_vi_vault([moi], kho)
    assert lai.data == moi.data and lai.data_goc is cd.data, "gọi lại: dữ liệu không đổi, chữ gốc vẫn là bản đầu tiên"
    kt = X.vao_khoang_trong([moi], {"A": types.SimpleNamespace(hien_hanh=True)}, X.NguonRut(), {})
    assert kt[0].muc[0].vn_can_xac_nhan is True, "khoảng trống «chưa có dữ liệu trong nước» đo trên chữ GỐC"


@pytest.mark.parametrize("e,sau", [
    ({"measure": "HR", "hr": 0.75, "ci": "0.59–0.95"}, "HR = 0,75 (KTC 95% 0,59–0,95)"),
    ({"measure": "OR", "hr": 2.09, "ci": "1.51–2.90 (dùng ≥7 năm)"}, "OR = 2,09 (KTC 95% 1,51–2,90); dùng ≥7 năm"),
    ({"measure": "RR", "hr": 1.0, "ci": ""}, "RR = 1"),
    ({"hr": 0.8, "ci": "0,7 đến 0,9"}, "Hiệu số = 0,8 (KTC 95% 0,7–0,9)"),
    ({"measure": "HR", "hr": 1.18, "ci": "p=0,03"}, "HR = 1,18; p=0,03"),
    ({"measure": "Tử vong do mọi nguyên nhân — can thiệp so với chăm sóc thường quy",
      "ci": "8,83 so với 10,38 tử vong/1.000 người-năm;\n p=0,03."},
     "Tử vong do mọi nguyên nhân — can thiệp so với chăm sóc thường quy: 8,83 so với 10,38 tử vong/1.000 người-năm; p=0,03."),
    ({"measure": "MD", "ci": "-1.2 to -0.4"}, "MD: KTC 95% −1,2 đến −0,4"),
    ({"ci": "giảm đợt cấp"}, "giảm đợt cấp"),
    ({"measure": "HR", "hr": 0.85, "ci": "0.75→0.98"}, "HR = 0,85 (KTC 95% 0,75–0,98)"),
    ({"measure": "RR", "value": 0.7, "lo": 0.5, "hi": 0.9, "outcome": "Tử vong"}, "RR = 0,7 (khoảng 0,5–0,9); kết cục: Tử vong"),
    ({"measure": "HR", "hr": 0.7, "lo": 0.5, "hi": 0.9, "ci": "theo dõi 3 năm"}, "HR = 0,7 (khoảng 0,5–0,9); theo dõi 3 năm"),
    ({"measure": "Se"}, ""),
    ("không phải dict", ""),
])
def test_hieu_so_chi_gan_nhan_95_ci_khi_la_khoang_so_va_giu_ten_ket_cuc(e, sau):
    """Đo 05/12/2026: 162 mục không có ước lượng điểm ghi văn mô tả vào `ci` — trước đây hiện «(95% CI <văn>)» và mất tên kết cục.
    22/12/2026: số trong câu do HỆ dựng viết kiểu Việt («0,75», «KTC 95%», dấu trừ «−»); chữ dashboard tự ghi giữ nguyên văn."""
    assert X.hieu_so(e) == sau


def test_chu_hieu_qua_lay_effect_text_cap_muc_roi_den_dang_long():
    assert X.chu_hieu_qua({"effectText": "  A\n B ", "effect": {"effectText": "C"}}) == "C. A B", "hai văn khác nhau ⇒ in cả hai, bản lồng trước"
    assert X.chu_hieu_qua({"effectText": "HR 0,8; NNT 20", "effect": {"effectText": "HR 0,8"}}) == "HR 0,8; NNT 20"
    assert X.chu_hieu_qua({"effectText": "HR 0,8", "effect": {"effectText": "HR 0,8; p=0,03."}}) == "HR 0,8; p=0,03."
    assert X.chu_hieu_qua({"effectText": "", "effect": {"measure": "Se", "effectText": "Độ nhạy 95,9%"}}) == "Độ nhạy 95,9%"
    assert X.chu_hieu_qua({"effect": "x"}) == "" and X.chu_hieu_qua({}) == ""


def test_khoang_trong_boi_canh_noi_dung_khoang_trong_khong_trich_nhan():
    kt = _nap("obsidian_khoang_trong_van_de_dut4", "obsidian_khoang_trong.py")
    nguon = Path(kt.__file__).read_text(encoding="utf-8")
    assert "XÁC NHẬN TẠI ĐƠN VỊ" not in nguon.split("def khung_de_xuat", 1)[1].split("\ndef ", 1)[0]
    assert "chưa có dữ liệu trong nước" in nguon


def test_o_so_nen_bo_nhan_don_vi_giu_chu_con_lai():
    dc = _nap("obsidian_dong_chay_van_de_dut4", "obsidian_dong_chay.py")
    S = types.SimpleNamespace
    assert dc.o_so_nen(S(nen="⏳ x — [CẦN XÁC NHẬN TẠI ĐƠN VỊ — đếm 2 tuần đầu làm nền]", co_nen=False)) == \
        "⏳ chưa có số nền — x — [đếm 2 tuần đầu làm nền]"
    assert dc.o_so_nen(S(nen="[CẦN XÁC NHẬN TẠI ĐƠN VỊ — đếm 2 tuần]", co_nen=False)) == "⏳ chưa có số nền — [đếm 2 tuần]"
    assert dc.o_so_nen(S(nen="⏳ [CẦN XÁC NHẬN TẠI ĐƠN VỊ]", co_nen=False)) == "⏳ chưa có số nền"
    assert dc.o_so_nen(S(nen="", co_nen=False)) == "⏳ chưa có số nền — ô trống"
    assert dc.o_so_nen(S(nen="42% (06/2026)", co_nen=True)) == "✅ 42% (06/2026)"
    assert dc.o_so_nen(S(nen="kỳ vọng 80%", co_nen=False)) == "⏳ chưa có số nền — kỳ vọng 80%"


def test_o_so_nen_tu_nap_luat_khi_chay_rieng_khong_qua_xuat_obsidian():
    """dong_chay nạp obsidian_van_de theo đường dẫn khi chưa ai nạp (tiến trình riêng: không có sẵn trong sys.modules)."""
    ma = ("import sys, types; sys.path.insert(0, %r); import obsidian_dong_chay as dc; "
          "print(dc.o_so_nen(types.SimpleNamespace(nen='[CẦN XÁC NHẬN TẠI ĐƠN VỊ — đếm 2 tuần]', co_nen=False)))") % str(REPO / "tools")
    r = subprocess.run([sys.executable, "-B", "-c", ma], capture_output=True, text=True, encoding="utf-8", timeout=60,
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "⏳ chưa có số nền — [đếm 2 tuần]"

