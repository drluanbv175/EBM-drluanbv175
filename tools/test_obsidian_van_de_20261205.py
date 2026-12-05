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
⑥ trang hồ sơ + trang đầu: thứ tự mục, câu ⚪, sắp theo vần tiếng Việt, «Bản tin»/«Chưa xếp» đứng cuối;
⑦ nối vào `xuat_obsidian`: hồ sơ chỉ cho bản hiện hành, tên không đụng ghi chú khác, tất định, `da_cu` báo cũ khi manifest thiếu
  hay lệch phiên bản lớp, tắt mô-đun ⇒ bố cục trang đầu cũ mà lượt sinh vẫn chạy.
"""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path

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
             rut="da-kiem-con-han", grade=grade, dec=dec, hanh_dong="Làm X", loi_ich="NNT 10", theo_doi="Đo lại sau 3 tháng")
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
    assert list(d) == [khau] and all(muc_do == VD.DUT for muc_do, _ in d[khau]) and "mục 1" in d[khau][0][1]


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


def test_nhan_can_va_so_cai_0_the_la_cho_bac_si_khong_bao_gio_la_dut():
    d = VD.cho_dut(_v(muc=[_m(boi_canh="%s sẵn có phế dung kế" % CAN)]))
    assert VD.khau_theo_muc(d, VD.DUT) == [] and VD.khau_theo_muc(d, VD.CHO) == ["4"]
    assert "nhãn «[CẦN…]»" in d["4"][0][1]
    d = VD.cho_dut(_v(the_so_cai=0))
    assert d == {"4": [(VD.CHO, "chưa có thẻ nào của bản này trong sổ cái EBM_MASTER (Cổng B — bác sĩ duyệt nạp)")]}
    assert VD.cho_dut(_v(muc=[_m(dec="consider", boi_canh=CAN)])) == {}, "nhãn «[CẦN…]» chỉ tính ở mục áp dụng"


def test_so_cai_khong_do_duoc_khong_sinh_dong_nao():
    assert VD.cho_dut(_v(the_so_cai=None)) == {}
    t = "\n".join(VD.trang(_v(the_so_cai=None), "Bệnh A"))
    assert "Sổ cái EBM_MASTER: ⚪ chưa đo được ở lượt này" in t and "Chờ bác sĩ" not in t


def test_dem_dung_mau_so():
    v = _v(muc=[_m(1), _m(2, loi_ich="", chuan_muc="drug-label"), _m(3, dec="consider", grade="high", co_dinh_danh=False),
                _m(4, dec="notyet", grade="na", rut="chua-kiem-rut-bai", thiet_ke="Guideline")])
    d = VD.dem(v)
    assert d["quyet"] == {"apply": 2, "consider": 1, "notyet": 1} and d["ap"] == 2
    assert d["co_so"] == 1 and d["chuan_muc"] == 1 and d["co_dinh_danh"] == 3 and d["chua_kiem_rut"] == 1
    assert d["hang"] == {"high": 1, "mod": 2, "low": 0, "vlow": 0, "na": 1}
    assert d["tk"] == {"thử nghiệm ngẫu nhiên": 3, "hướng dẫn/đồng thuận": 1}


# ───────────────────────────── ④ sơ đồ ─────────────────────────────
def _lop(L: list) -> dict:
    ra = {}
    for x in L:
        m = re.fullmatch(r"  class (\S+) (\w+)", x)
        if m:
            for k in m.group(1).split(","):
                ra[k] = m.group(2)
    return ra


def test_so_do_mau_theo_muc_rut_thang_dut_thang_cho():
    assert _lop(VD.so_do(_v())) == {"k1": "lanh", "k2": "lanh", "k3": "lanh", "k4": "lanh", "k5": "lanh", "k6": "mo"}
    v = _v(muc=[_m(rut="da-rut", co_dinh_danh=False, boi_canh=CAN)], nen_lam=(), etd=(), the_so_cai=0)
    lop = _lop(VD.so_do(v))
    assert lop["k1"] == "rut" and lop["k3"] == "dut" and lop["k4"] == "dut" and lop["k6"] == "mo"
    lop = _lop(VD.so_do(_v(muc=[_m(boi_canh=CAN)])))
    assert lop["k4"] == "cho" and lop["k1"] == lop["k2"] == lop["k3"] == lop["k5"] == "lanh"


def test_so_do_o_6_dem_cau_hoi_hoac_chua_do_duoc_va_nhan_nut_an_toan():
    v = _v(kts=((1, ("chua_du",), 1, "Mục 1"), (4, ("bat_dinh",), 1, "Mục 1")))
    L = VD.so_do(v)
    assert '  k6["⑥ Còn mở<br/>2 câu hỏi cho nghiên cứu"]' in L
    assert '  k6["⑥ Còn mở<br/>chưa đo được"]' in VD.so_do(_v(co_kt=False))
    nut = [x for x in VD.so_do(_v(muc=[_m(thiet_ke='RCT "mở" | [nhãn] {x}; #y')])) if re.match(r"  k\d\[", x)]
    assert len(nut) == 6 and all(x.count('"') == 2 and x.endswith('"]') for x in nut)
    assert L[0] == "```mermaid" and L[-1] == "```" and "  k6 -. câu hỏi mới .-> k1" in L


# ───────────────────────────── ⑤ thẻ khuyến cáo ─────────────────────────────
def test_the_chep_nguyen_van_va_khong_pha_lien_ket():
    m = _m(hanh_dong="Dùng [[thuốc X]] liều A | B", boi_canh="%s có thuốc" % CAN, an_toan="Theo dõi kali", quan_the="Người lớn ≥ 40")
    t = "\n".join(VD._the(m, True))
    assert "[[thuốc X]]" not in t and "Dùng [\\[thuốc X]\\] liều A | B" in t
    assert "> *Bối cảnh Việt Nam:* %s có thuốc" % CAN in t and "> *Cái giá / an toàn:* Theo dõi kali" in t
    assert "> *Ai được nghiên cứu:* Người lớn ≥ 40" in t and " · [[PMID 101]]" in t
    g = "\n".join(VD._the(_m(thiet_ke="Guideline", quan_the="Người lớn COPD"), False))
    assert "> *Áp dụng cho:* Người lớn COPD" in g and g.startswith("> [!success]- 1 · Mục 1")


def test_the_nguon_rut_do_va_mo_va_cau_thieu_du_lieu_noi_thang():
    t = VD._the(_m(rut="da-rut", dec="consider"), False)
    assert t[0].startswith("> [!danger]") and "> **⛔ Nguồn ĐÃ BỊ RÚT** — không dùng; xem hồ sơ nguồn." in t
    tr = "\n".join(VD.trang(_v(muc=[_m(rut="da-rut", dec="consider")]), "Bệnh A"))
    assert "> [!danger]+ 1 · Mục 1" in tr, "nguồn rút luôn mở sẵn dù không phải mục áp dụng"
    t = "\n".join(VD._the(_m(hanh_dong="", loi_ich="", nguon="", thiet_ke=""), True))
    assert "dashboard chưa ghi việc làm cụ thể" in t and "dashboard chưa ghi con số kết cục" in t and "dashboard chưa ghi nguồn" in t


def test_nhan_can_cu_chuan_muc_khop_dung_5_ma_cua_cong():
    goc = ast.parse(CONG.read_text(encoding="utf-8"))
    ma = None
    for n in goc.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "NORMATIVE_BASES" for t in n.targets):
            ma = set(ast.literal_eval(n.value))
    assert ma and set(VD.CHUAN_MUC) == ma, "thêm mã ở cổng thì phải thêm nhãn tiếng Việt ở đây (không hiện mã thô)"
    for k, nhan in VD.CHUAN_MUC.items():
        t = "\n".join(VD._the(_m(grade="na", loi_ich="", chuan_muc=k), True))
        assert ("căn cứ chuẩn mực: %s" % nhan) in t and ("khuyến cáo dựa %s" % nhan) in t and k not in t


def test_the_mo_san_khi_it_muc_ap_dung_gap_khi_nhieu():
    it = "\n".join(VD.trang(_v(muc=[_m(i) for i in range(1, 4)] + [_m(9, dec="consider")]), "Bệnh A"))
    assert "> [!success]+ 1 · Mục 1" in it and "> [!info]- 9 · Mục 9" in it
    nhieu = "\n".join(VD.trang(_v(muc=[_m(i) for i in range(1, VD.TRAN_KHUYEN_CAO_MO + 2)]), "Bệnh A"))
    assert "> [!success]- 1 · Mục 1" in nhieu and "[!success]+" not in nhieu


# ───────────────────────────── ⑥ trang hồ sơ ─────────────────────────────
MUC_TRANG = ["## Dòng chảy chứng cứ của vấn đề này", "## Hôm nay ở phòng khám", "## Từng khuyến cáo — chuỗi từ nghiên cứu đến người bệnh",
             "## Chuỗi bị đứt ở đâu", "## Câu hỏi còn mở → hướng nghiên cứu", "## Cân nhắc lợi – hại (khung EtD)", "## Xem thêm"]


def test_trang_dung_thu_tu_sau_khau_va_lien_ket():
    v = _v(ban_cu=("A_20260601",), de_tai=("Đề tài BTM",), etd=(("strength", "strong"), ("recommendation", "Dùng | X")))
    L = VD.trang(v, "Bệnh A", ten_ck={"Tim mạch": "Tim mạch — nhóm EndNote"}, ten_trang_dau="00 Bắt đầu")
    t = "\n".join(L)
    assert L[0] == "# Bệnh A" and [x for x in L if x.startswith("## ")] == MUC_TRANG
    assert "chi tiết đầy đủ: [[A_20261101]]" in L[2] and "Tim mạch" in L[2] and "cập nhật 2026-11-01" in L[2]
    assert "- Các bản trước (1): [[A_20260601]]" in t and "**Đề tài nghiên cứu đang chạm vấn đề này:** [[Đề tài BTM]]" in t
    assert "- Nhóm EndNote của chuyên khoa Tim mạch: [[Tim mạch — nhóm EndNote]]" in t
    assert "| Độ mạnh | Mạnh |" in t and "| Khuyến cáo | Dùng ¦ X |" in t
    assert "- Sổ cái EBM_MASTER: 3 thẻ của bản này" in t and L[-1] == "*Cần bác sĩ kiểm chứng. Quay lại: [[00 Bắt đầu]]*"
    assert "- Không phát hiện chỗ đứt nào theo các luật đo được (không có nghĩa là chứng cứ hoàn hảo)." in t


def test_trang_tach_dut_va_cho_va_cau_chua_kiem_rut():
    v = _v(muc=[_m(1, hanh_dong=""), _m(2, boi_canh=CAN, rut="chua-kiem-rut-bai")], the_so_cai=0)
    t = "\n".join(VD.trang(v, "Bệnh A"))
    dut = t.index("**Đứt — thiếu dữ liệu hoặc chứng cứ (sửa tại dashboard nguồn):**")
    cho = t.index("**Chờ bác sĩ — việc thuộc thẩm quyền bác sĩ:**")
    assert dut < cho and "- **③ Khuyến cáo** — 1 mục «Áp dụng ngay» chưa ghi việc làm cụ thể ở phòng khám (mục 1)" in t[dut:cho]
    assert "- **④ Phòng khám** — 1 mục áp dụng chờ bác sĩ xác nhận" in t[cho:] and "Không phát hiện chỗ đứt" not in t
    assert "- ⚪ 1 nguồn chưa có dấu vết kiểm rút bài còn hạn — «chưa kiểm» không có nghĩa là bài còn nguyên vẹn." in t
    assert "## Cân nhắc lợi – hại" in t


def test_cau_hoi_con_mo_chua_do_duoc_khong_phai_khong_con_cau_hoi():
    t = "\n".join(VD.trang(_v(co_kt=False), "Bệnh A"))
    assert "⚪ Lớp khoảng trống không nạp được ở lượt này — chưa đo được, không phải «không còn câu hỏi»." in t
    assert "không xếp mục nào" not in t
    t = "\n".join(VD.trang(_v(), "Bệnh A"))
    assert "- Lớp khoảng trống không xếp mục nào của vấn đề này là câu hỏi còn mở." in t
    kts = tuple((i, ("chua_du",), i, "Mục %d" % i) for i in range(1, VD.TRAN_CAU_HOI_MO + 4))
    t = "\n".join(VD.trang(_v(kts=kts), "Bệnh A", ten_kt="Bản đồ KT", ten_de_xuat="Đề xuất NC"))
    assert "- **#1** Chưa đủ để đổi thực hành — mục 1: Mục 1" in t and "- … và 3 câu hỏi khác ở [[Bản đồ KT]]." in t
    assert "[[Đề xuất NC]]" in t and ("- **#%d**" % (VD.TRAN_CAU_HOI_MO + 1)) not in t


def test_truong_yaml_mang_hai_muc_va_phien_ban_lop():
    v = _v(muc=[_m(hanh_dong="", boi_canh=CAN)], kts=((1, ("chua_du",), 1, "x"),))
    y = VD.truong_yaml(v, 3)
    assert y["ebm_van_de"] == VD.PHIEN_BAN and y["loai"] == "ho-so-van-de" and y["ebm_khuon"] == 3
    assert y["khau_dut"] == ["3"] and y["khau_cho"] == ["4"] and y["so_cau_hoi_mo"] == 1 and y["so_ap_dung"] == 1


# ───────────────────────────── ⑥ trang đầu ─────────────────────────────
def test_trang_dau_sap_theo_van_tieng_viet_ban_tin_chua_xep_cuoi():
    ds = [_v("T1", chuyen_khoa="Tiêu hoá"), _v("T2", chuyen_khoa="Tâm thần"), _v("B1", chuyen_khoa=VD.BAN_TIN),
          _v("C1", chuyen_khoa=VD.CHUA_XEP), _v("D1", chuyen_khoa="Đái tháo đường"), _v("R1", chuyen_khoa="Tâm thần")]
    ten = {"T1": "Viêm loét dạ dày", "T2": "Rung nhĩ ở người lo âu", "B1": "Bản tin W49", "C1": "Vấn đề lẻ", "D1": "Đích HbA1c",
           "R1": "Đau thắt ngực ở người trầm cảm"}
    L = VD.phan_van_de(ds, ten)
    assert [x for x in L if x.startswith("### ")] == ["### Đái tháo đường (1)", "### Tâm thần (2)", "### Tiêu hoá (1)",
                                                         "### %s (1)" % VD.BAN_TIN, "### %s (1)" % VD.CHUA_XEP]
    t = "\n".join(L)
    assert t.index("[[Đau thắt ngực ở người trầm cảm]]") < t.index("[[Rung nhĩ ở người lo âu]]"), "«Đ» xếp như «D», trước «R»"


def test_trang_dau_dong_bang_deu_cot_va_cot_dut_cho():
    ds = [_v("A", muc=[_m(hanh_dong="", boi_canh=CAN)], kts=((1, ("chua_du",), 1, "x"),)),
          _v("B", co_kt=False, ck_phu=("Thận tiết niệu",), cap_nhat="")]
    L = VD.phan_van_de(ds, {"A": "Bệnh A", "B": "Bệnh B"})
    bang = [x for x in L if x.startswith("|")]
    assert len({x.count("|") for x in bang}) == 1
    assert "| [[Bệnh A]] | 1 · 0 · 0 | ③ | ④ | 1 | 2026-11-01 |" in L
    assert "| [[Bệnh B]] *(cũng: Thận tiết niệu)* | 1 · 0 · 0 | — | — | ⚪ | — |" in L


def test_phan_cach_doc_co_sau_khau_va_vong_quay_lai():
    t = "\n".join(VD.phan_cach_doc())
    for _, so, ten, _ in VD.KHAU:
        assert ("- **%s %s** — " % (so, ten)) in t
    assert "k6 -. câu hỏi mới .-> k1" in t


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
    cu = _chu_de("WebDashboard_EBM_VanDeCuThe_A_20260601.html", [_it("111")], question="Rung nhĩ: kháng đông")
    moi = _chu_de("WebDashboard_EBM_VanDeCuThe_A_20261101.html", [_it("111"), _it("222", vn=CAN + " có DOAC")],
                  question="Rung nhĩ: kháng đông")
    khac = _chu_de("WebDashboard_EBM_VanDeCuThe_B_20261101.html", [_it("333")], question="Độ tươi")
    return cu, moi, khac


def test_dung_ban_sao_ho_so_chi_cho_ban_hien_hanh_va_trang_dau_co_bang():
    cu, moi, khac = _bo()
    a = X.dung_ban_sao([cu, moi, khac], [], X.NguonRut(), dt.date(2026, 12, 5))
    hs = sorted(k for k in a if k.startswith(VD.THU_MUC + "/"))
    assert hs == ["%s/Rung nhĩ — kháng đông.md" % VD.THU_MUC, "%s/Độ tươi (2).md" % VD.THU_MUC], "tên «Độ tươi» đã thuộc trang chỉ mục cố định"
    t = a["%s/Rung nhĩ — kháng đông.md" % VD.THU_MUC]
    assert t.startswith("---\nebm_sinh_tu_dong: true") and 'loai: "ho-so-van-de"' in t and "ebm_van_de: %d" % VD.PHIEN_BAN in t
    assert "chi tiết đầy đủ: [[%s]]" % moi.slug in t and "- Các bản trước (1): [[%s]]" % cu.slug in t
    assert "> - **I:** i1 · i2" in t and "| Độ mạnh | Yếu/có điều kiện |" in t and 'khau_cho: ["4"]' in t
    dau = a[X.TEN_TRANG_DAU]
    assert "## Vấn đề lâm sàng theo chuyên khoa" in dau and "[[Rung nhĩ — kháng đông]]" in dau and "[[Độ tươi (2)]]" in dau
    assert dau.index("## Vấn đề lâm sàng theo chuyên khoa") < dau.index("## Phụ lục kỹ thuật (quản lý kho)")
    assert "### %s (2)" % VD.CHUA_XEP in dau, "không đưa cây EndNote ⇒ nói thẳng «Chưa xếp», không đoán theo tên bệnh"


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
                    (X.DUONG_KHOANG_TRONG, X.KT), (X.DUONG_DE_XUAT, X.KT), (X.DUONG_VIEC_CHO, X.VC)):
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
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8", newline="\n")
    assert X.da_cu(vault, goc, bg) == (False, "")


def test_thu_muc_ho_so_dung_dau_va_khong_trong_chi_muc_bo_qua():
    assert VD.THU_MUC.startswith("00 ") and VD.THU_MUC < X.THU_MUC_CHU_DE
    assert VD.PHIEN_BAN >= 1 and isinstance(VD.PHIEN_BAN, int)
