"""Chốt hồi quy cho phần diễn giải khoảng trống chứng cứ thành lập luận lâm sàng (22/12/2026).

Nguyên văn bác sĩ: «Cách ghi khoảng trống như vậy không thể tư duy được vấn đề gì»; «Cách trình bày vấn đề trên đọc cũng không hiểu và
tư duy được cho thực hành lâm sàng dựa trên chứng cứ». Mỗi phép thử dưới đây giữ một điều kiện để người khám đọc là ra quyết định được,
và một ranh giới liêm chính: không đổi quyết định, không gọi «lợi/hại» thay nguồn, không coi «chưa chứng minh khác biệt» là «không khác».
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

GOC = Path(__file__).resolve().parent


def _nap(ten: str):
    sp = importlib.util.spec_from_file_location("dg_test_%s" % ten, GOC / ("%s.py" % ten))
    m = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = m
    sp.loader.exec_module(m)
    return m


DG = _nap("dien_giai_khoang_trong")


def _muc(tieu_de="Thuốc K cho người bệnh Y", dec="consider", grade="mod", thiet_ke="RCT", rut=False, hieu_so="", **pico):
    p = {"P": "người lớn mắc bệnh Y", "I": "Thuốc K", "C": "Giả dược", "O": "Tử vong do mọi nguyên nhân"}
    p.update(pico)
    return SimpleNamespace(tieu_de=tieu_de, dec=dec, grade=grade, thiet_ke=thiet_ke, rut=rut, hieu_so=hieu_so, pico=tuple(p.items()))


def _hr(hr, lo, hi, measure="HR", scale="ratio"):
    return {"hr": hr, "lo": lo, "hi": hi, "measure": measure, "scale": scale}


# ───────────────────────────── câu hỏi ─────────────────────────────
@pytest.mark.parametrize("pico,khung,cau", [
    ({"I": "Thuốc K", "C": "Giả dược", "O": "Tử vong"}, "", "Thuốc K so với giả dược thì tử vong khác nhau thế nào?"),
    ({"I": "Thuốc K", "C": "Giả dược", "O": "Giảm nhập viện"}, "", "Thuốc K so với giả dược có giúp giảm nhập viện không?"),
    ({"I": "NSAID", "C": "không áp dụng", "O": "Nguy cơ suy thận cấp"}, "PECO", "NSAID có làm thay đổi nguy cơ suy thận cấp không?"),
    ({"I": "NT-proBNP", "C": "", "O": "Tử vong 1 năm"}, "PROGRESS", "NT-proBNP báo trước điều gì về tử vong 1 năm?"),
    ({"I": "D-dimer", "C": "CT động mạch phổi", "O": "Loại trừ thuyên tắc phổi"}, "PIRT",
     "D-dimer (đối chiếu với CT động mạch phổi) chính xác và hữu ích đến đâu, xét về loại trừ thuyên tắc phổi?"),
    ({"I": "Thuốc K", "C": "", "O": "", "P": "Người cao tuổi"}, "", "Với người cao tuổi: có nên áp dụng thuốc K không?"),
])
def test_cau_hoi_theo_loai_cau_hoi_lam_sang(pico, khung, cau):
    assert DG.cau_hoi(pico, "Tiêu đề", khung) == cau


def test_cau_hoi_giu_chu_viet_tat_va_thieu_can_thiep_thi_dung_tieu_de():
    assert DG.cau_hoi({"I": "SGLT2i", "C": "DPP-4i", "O": "BNP"}, "x") == "SGLT2i so với DPP-4i thì BNP khác nhau thế nào?"
    assert DG.cau_hoi({"P": "người lớn"}, "Theo dõi sau thay van.") == "Theo dõi sau thay van: áp dụng được đến đâu?"
    assert ";" not in DG.cau_hoi({"I": "A; B", "C": "", "O": "đau; ngã"}, "x"), "một câu hỏi không mang hai vế rời"


# ───────────────────────────── đọc khoảng tin cậy ─────────────────────────────
@pytest.mark.parametrize("hr,lo,hi,loi", [
    (0.90, 0.60, 1.40, "chưa loại trừ được khác biệt đáng kể theo cả hai chiều"),
    (0.80, 0.60, 1.10, "có thể giảm đáng kể, nhưng cũng có thể không khác gì"),
    (1.10, 0.90, 1.40, "có thể không khác gì, nhưng chưa loại trừ được mức tăng đáng kể"),
    (0.98, 0.92, 1.05, "khoảng hẹp quanh mốc không khác biệt, nên nếu có khác biệt thì cũng nhỏ"),
])
def test_doc_khoang_ty_so_bon_tinh_huong(hr, lo, hi, loi):
    t = DG.doc_khoang(_hr(hr, lo, hi))
    assert t.endswith(loi) and "khoảng tin cậy 95%" in t
    assert "lợi" not in t and "hại" not in t, "máy không biết kết cục là tốt hay xấu nên chỉ nói cao hơn/thấp hơn"


def test_doc_khoang_noi_ra_phan_tram_va_gap_may_lan():
    assert "từ thấp hơn 28% đến cao hơn 8%" in DG.doc_khoang(_hr(0.88, 0.72, 1.08))
    assert "đến gấp 2,6 lần" in DG.doc_khoang(_hr(1.4, 0.8, 2.6))


@pytest.mark.parametrize("effect", [
    _hr(0.80, 0.70, 0.92),                                             # đã khác biệt rõ
    _hr(0.72, 0.65, 0.80, "AUC", ""),                                  # độ phân biệt: mốc 1 không có nghĩa
    _hr(0.90, 0.80, 1.10, "Độ nhạy", ""),
    {"hr": 0.9, "lo": None, "hi": 1.1, "measure": "HR"}, None, "HR 0,9",
])
def test_doc_khoang_im_khi_khong_co_gi_de_doc(effect):
    assert DG.doc_khoang(effect) == ""


def test_doc_khoang_muc_chenh_va_khong_kem():
    assert DG.doc_khoang(_hr(-0.4, -1.2, 0.3, "MD", "difference")).endswith("gồm cả 0: chưa chứng minh được có khác biệt")
    t = DG.doc_khoang(_hr(1.02, 0.90, 1.15), khong_kem=True)
    assert "đủ để nói không kém theo ngưỡng của thử nghiệm, chưa đủ để nói tốt hơn" in t


def test_doc_khoang_tu_chu_khi_dashboard_khong_khai_truong_effect():
    assert "OR 0,82 (khoảng tin cậy 95% 0,45 đến 1,49)" in DG.doc_khoang(None, "Kết quả OR 0,82 (0,45–1,49) ở nhóm chính")
    assert DG.doc_khoang(None, "HR 0,80 (0,70–0,92)") == ""


# ───────────────────────────── nhóm theo quyết định ─────────────────────────────
def test_nhom_theo_quyet_dinh_da_ghi_khong_tu_doi():
    assert DG.nhom(_muc(dec="apply", grade="low"), {}) == "dang_lam"
    assert DG.nhom(_muc(dec="consider"), {}) == "can_nhac"
    assert DG.nhom(_muc(dec="notyet"), {}) == "chua_doi"
    assert DG.nhom(_muc(dec="apply", rut=True), {}) == "rut", "nguồn đã rút thắng mọi quyết định"
    assert DG.nhom(_muc(dec="notyet"), {}, la_theo_doi=True) == "cho_quan_ly"


def test_chua_chung_minh_khac_biet_khong_dong_nghia_khong_co_loi():
    td = "Thuốc K không giảm tử vong"
    assert DG.nhom(_muc(td, dec="notyet"), {"effect": _hr(0.98, 0.92, 1.05)}) == "khong_loi", "khoảng hẹp: đã trả lời"
    assert DG.nhom(_muc(td, dec="notyet"), {"effect": _hr(0.85, 0.55, 1.30)}) == "chua_doi", "khoảng rộng: câu hỏi vẫn mở"
    assert DG.nhom(_muc("Không nên dùng thuốc K", dec="notyet"), {"effect": _hr(0.85, 0.55, 1.30)}) == "khong_loi", "nguồn nói thẳng đừng dùng"
    assert DG.nhom(_muc("Thuốc K không kém thuốc L", dec="notyet"), {"effect": _hr(1.0, 0.9, 1.1)}) == "chua_doi"


# ───────────────────────────── vì sao chưa chắc, điều gì sẽ làm đổi ─────────────────────────────
def test_ly_do_doc_khoang_truoc_roi_han_che_nguon_da_neu_bo_chu_noi_bo():
    it = {"effect": _hr(0.88, 0.72, 1.08), "flag": "Cỡ mẫu nhỏ ở nhóm trên 75 tuổi. Mục mới 22/12 bản nối tiếp; đã kiểm phiên bản 01/12/2026.",
          "gradeSource": "GRADE: thấp do không đồng nhất giữa các nghiên cứu"}
    v = DG.ly_do(_muc(grade="low"), it)
    assert v[0].startswith("HR 0,88 (khoảng tin cậy 95%") and v[1] == "Cỡ mẫu nhỏ ở nhóm trên 75 tuổi."
    assert "không đồng nhất giữa các nghiên cứu" in v[2] and len(v) <= DG.TRAN_LY_DO
    assert not re.search(r"bản nối tiếp|đã kiểm phiên bản", " ".join(v))


def test_tach_ve_khong_be_cau_thanh_tung_chu():
    """Lỗi thật 22/12/2026: dấu tách « | » khai lẫn với ký tự ngăn nên câu bị chặt theo dấu cách; 164 trên 1.093 mục mất hạn chế nguồn đã nêu."""
    assert DG._tach("mẫu nhỏ; nhãn mở (một; hai) · theo dõi ngắn | khác", "; ", " · ", " | ") == ["mẫu nhỏ", "nhãn mở (một; hai)", "theo dõi ngắn", "khác"]


@pytest.mark.parametrize("ve,co", [
    ("Thử nghiệm đa trung tâm lớn, theo dõi dài — nguy cơ sai lệch thấp", False), ("Chỉ 3 nghiên cứu nguy cơ sai lệch thấp", True),
    ("3/18 nghiên cứu nguy cơ sai lệch thấp, 11 cao", True), ("Khuyến cáo mạnh, đồng thuận 100%", False), ("Đồng thuận chuyên gia, chưa có thử nghiệm", True),
    ("Tham gia sớm của chuyên gia dinh dưỡng để tránh chế độ ăn quá hạn chế", False), ("Vế cân nhắc hạn chế phơi nắng", False),
    ("Người tóm tắt dashboard Thuốc 20261021 xếp thấp do nhiễu", False), ("Hạn chế: mẫu nhỏ, nhãn mở", True)])
def test_diem_manh_khong_phai_ly_do_chua_chac(ve, co):
    assert DG.noi_han_che(ve) is co


def test_ly_do_noi_do_chac_chan_thap_mot_lan():
    d = DG.ly_do(_muc(grade="low"), {})
    assert sum("Độ chắc chắn thấp: kết quả thật có thể khác nhiều" in x for x in d) == 1
    assert not any("Độ chắc chắn" in x for x in DG.ly_do(_muc(grade="mod"), {})), "mức trung bình không bị nói là yếu"
    d = DG.ly_do(_muc(grade="vlow"), {"gradeSource": "Độ chắc chắn rất thấp do ít biến cố"})
    assert sum("thấp" in x for x in d) == 1, "hồ sơ đã nêu mức thấp thì không nhắc lại"


def test_ly_do_khong_bao_gio_trong_va_noi_theo_thiet_ke():
    for tk, chu in (("RCT", "một thử nghiệm"), ("Cohort hồi cứu", "Số liệu quan sát"), ("Đồng thuận chuyên gia", "ý kiến thống nhất của chuyên gia"),
                    ("Meta-analysis các nghiên cứu quan sát", "Số liệu quan sát")):
        v = DG.ly_do(_muc(thiet_ke=tk), {})
        assert len(v) == 1 and chu in v[0], tk


@pytest.mark.parametrize("tk,it,nh,chu", [
    ("Cohort", {}, "can_nhac", "thử nghiệm ngẫu nhiên so sánh trực tiếp thuốc K với giả dược"),
    ("RCT", {"effect": _hr(0.88, 0.72, 1.08)}, "can_nhac", "thu hẹp khoảng tin cậy"),
    ("RCT", {}, "khong_loi", "cho kết quả ngược lại"),
    ("Cohort", {"frame": "PROGRESS"}, "can_nhac", "xử trí dựa vào yếu tố này giúp người bệnh tốt hơn"),
    ("Cohort", {"frame": "PIRT"}, "can_nhac", "kết quả xét nghiệm làm đổi xử trí"),
    ("RCT", {}, "rut", "bản thay thế của chính nguồn"),
])
def test_dieu_lam_doi_noi_dung_loai_chung_cu_con_thieu(tk, it, nh, chu):
    assert chu in DG.dieu_lam_doi(_muc(thiet_ke=tk), it, nh)


# ───────────────────────────── trọn một khoảng trống ─────────────────────────────
IT = {"effectText": "HR 0,88 (KTC 95% 0,72–1,08) sau 3 năm; 412 người. ĐẶT CẠNH (LOOP, 2021) — HR 0,80 (0,61–1,05) trên 6.004 người.",
      "effect": _hr(0.88, 0.72, 1.08), "action": "Trao đổi với người bệnh nguy cơ cao. Theo dõi kali sau 2 tuần.", "gradeSource": "", "flag": ""}


def test_dien_giai_du_chuoi_lap_luan_va_giu_nguyen_chu_xu_tri():
    d = DG.dien_giai(_muc("Thuốc K chưa rõ lợi ích"), IT)
    assert d.nhom == "can_nhac" and d.cau_hoi.endswith("?") and d.ket_luan == "Thuốc K chưa rõ lợi ích."
    assert "HR 0,88 (KTC 95% 0,72–1,08)" in d.da_biet and "LOOP" not in d.da_biet, "nghiên cứu đặt cạnh không trộn vào kết quả của nguồn"
    assert d.khac and d.khac[0][0] == "Chứng cứ khác để so" and "HR 0,80 (0,61–1,05)" in d.khac[0][1]
    assert d.xu_tri == IT["action"], "chữ y khoa giữ nguyên văn"
    assert d.doi_khi and d.vi_sao


@pytest.mark.parametrize("cu,moi,nhan", [
    ("ĐẶT CẠNH (LOOP, 2021) — ", "Đọc cùng (LOOP, 2021): ", "Chứng cứ khác để so"),
    ("CỦNG CỐ — ", "Nguồn cùng chiều: ", "Chứng cứ cùng chiều"),
    ("BỔ SUNG (AHA 2025) — ", "Bổ sung (AHA 2025): ", "Chứng cứ bổ sung")])
def test_tach_nghien_cuu_khac_doc_duoc_ca_loi_ghi_cu_lan_moi(cu, moi, nhan):
    """23/12/2026: bảng đổi «ĐẶT CẠNH — …» thành «Đọc cùng (…): …»; hai lối ghi phải tách ra CÙNG một kết quả."""
    than = "HR 0,88 (KTC 95% 0,72–1,08); 412 người. {}HR 0,80 (0,61–1,05) trên 6.004 người."
    a, b = DG.tach_dat_canh(than.format(cu)), DG.tach_dat_canh(than.format(moi))
    assert a == b and len(b[1]) == 1 and b[1][0][0] == nhan and "6.004" not in b[0] and "6.004" in b[1][0][1]


@pytest.mark.parametrize("t", ["Bệnh nhân được bổ sung: vitamin D 800 IU mỗi ngày, HR 0,88.", "Nhánh Bổ sung: vitamin D 800 IU mỗi ngày, HR 0,88."])
def test_chu_bo_sung_giua_cau_khong_bi_tach(t):
    assert DG.tach_dat_canh(t) == (t, [])


def test_dien_giai_ho_so_khong_ghi_hanh_dong_thi_noi_theo_quyet_dinh():
    assert DG.dien_giai(_muc(dec="notyet"), {}).xu_tri == "Giữ cách làm hiện nay; chưa dùng kết quả này để đổi xử trí."
    assert DG.dien_giai(_muc(), {}).xu_tri == "Cân nhắc cho từng người bệnh, chưa dùng thường quy."


def test_tach_hanh_dong_so_lieu_nam_nham_trong_action():
    so, lam = DG.tach_hanh_dong("Tuổi trên 75: HR 1,9 (KTC 95% 1,4–2,6). Hẹn khám lại sau 3 tháng.", "PROGRESS")
    assert so.startswith("Tuổi trên 75") and lam == "Hẹn khám lại sau 3 tháng."


# ───────────────────────────── trình bày ─────────────────────────────
def test_khoi_doc_theo_thu_tu_lap_luan():
    d = DG.dien_giai(_muc("Thuốc K chưa rõ lợi ích"), IT)
    t = "\n".join(DG.khoi(d, "Nguồn: [[PMID 1]]", frozenset()))
    vi_tri = [t.index(x) for x in ("> [!question]+ Với người lớn mắc bệnh Y: thuốc K so với giả dược", "**Đã biết:**", "**Chứng cứ khác để so:**",
                                   "**Vì sao chưa chắc:**", "**Lúc này nên:**", "**Quyết định sẽ đổi khi:**", "Nguồn: [[PMID 1]]")]
    assert vi_tri == sorted(vi_tri)
    assert all(x.startswith(">") or not x for x in t.split("\n"))


def _ds(n, dec="notyet", **kw):
    return [(DG.dien_giai(_muc("Câu %d chưa rõ" % i, dec=dec, I="Thuốc K%d" % i, **kw), {}), "nguồn %d" % i, "ITEM-%02d" % i) for i in range(1, n + 1)]


def test_trinh_bay_xep_nhom_theo_quyet_dinh_va_gop_cau_trung():
    L = DG.trinh_bay(_ds(3, thiet_ke="Guideline") + [(DG.dien_giai(_muc(dec="apply", grade="low"), {}), "n", "ITEM-09")], frozenset({"ITEM-01", "ITEM-02", "ITEM-03"}))
    t = "\n".join(L)
    assert t.index("**Nên làm, dù chứng cứ còn yếu (1).**") < t.index("**Chưa nên đổi cách làm hiện nay (3).**")
    assert "]- " not in t, "danh sách ngắn thì mở sẵn hết"


def test_trinh_bay_cau_se_doi_khi_trung_nhau_thi_noi_mot_lan():
    ds = [(DG.dien_giai(_muc("Câu %d chưa rõ" % i, dec="notyet"), {}), "nguồn", "ITEM-%02d" % i) for i in range(1, 4)]
    t = "\n".join(DG.trinh_bay(ds, frozenset({"ITEM-01"})))
    assert t.count("Quyết định sẽ đổi khi") == 1
    assert "**Quyết định sẽ đổi khi** ([[#^item-01|ITEM-01]], ITEM-02, ITEM-03): " in t, "chỉ mã có trong trang mới bấm được"


def test_trinh_bay_danh_sach_dai_thu_gon_nhom_khong_doi_xu_tri_hom_nay():
    n = DG.GAP_KHI
    ds = _ds(n) + [(DG.dien_giai(_muc(), {}), "n", "ITEM-90")]
    t = "\n".join(DG.trinh_bay(ds, frozenset()))
    assert t.count("> [!info]- ") == n and t.count("> [!question]+ ") == 1, "nhóm phải quyết hôm nay luôn mở"
    assert "]- " not in "\n".join(DG.trinh_bay(_ds(n), frozenset()))


def test_trinh_bay_kem_cach_doc_khoang_tin_cay_khi_co_khoang():
    co = DG.trinh_bay([(DG.dien_giai(_muc(), IT), "n", "ITEM-01")], frozenset())
    assert DG.CACH_DOC in co and DG.PMID_NGUONG in DG.CACH_DOC
    assert DG.CACH_DOC not in DG.trinh_bay(_ds(1), frozenset())


def test_o_bang_du_bon_o_khong_cat_giua_cau():
    d = DG.dien_giai(_muc("Thuốc K | nhóm A chưa rõ"), dict(IT, action="Câu một đủ dài để kiểm. " + "Câu hai rất dài " * 20 + "."))
    o = DG.o_bang(d)
    assert len(o) == len(DG.HANG_BANG) == 4 and all(o)
    assert o[3] == "Câu một đủ dài để kiểm.", "bỏ nguyên câu, không cắt giữa câu"
    assert not re.search(r"(?<!\\)\|", "".join(o)), "dấu | trong ô phải thoát"
    kl = DG.o_bang(DG.dien_giai(_muc("Thuốc K không giảm tử vong", dec="notyet"), {"effect": _hr(0.98, 0.92, 1.05)}))
    assert kl[2].startswith("Đã nghiên cứu, không thấy lợi ích hoặc có hại. ")


# ───────────────────────────── độ mạnh của khuyến cáo nên áp dụng ─────────────────────────────
def test_do_manh_khong_suy_muc_khi_nguon_khong_ghi():
    assert DG.do_manh({"design": "RCT", "gradeLevel": "high"}) == "Thử nghiệm ngẫu nhiên; độ chắc chắn cao"
    assert DG.do_manh({"design": "Guideline", "gradeLevel": "na", "normativeBasis": "guideline-strong-rec"}) == "Hướng dẫn thực hành; khuyến cáo mạnh"
    assert DG.do_manh({"design": "Guideline", "gradeLevel": "na"}) == "Hướng dẫn thực hành; nguồn không ghi độ chắc chắn"


def test_loi_ich_uu_tien_con_so_tuyet_doi():
    assert DG.loi_ich({"effectText": "HR 0,80 (0,70–0,92); NNT 20 trong 3 năm"}) == ("NNT 20 trong 3 năm.", "tuyet_doi")
    chu, loai = DG.loi_ich({"effect": _hr(0.80, 0.70, 0.92)})
    assert loai == "tuong_doi" and chu == "HR 0,8 (khoảng tin cậy 95%: 0,7 đến 0,92): thấp hơn 20%."
    chu, _ = DG.loi_ich({"effect": {**_hr(0.98, 0.90, 1.07), "outcome": "tử vong"}})
    assert chu.startswith("HR 0,98 (khoảng tin cậy 95%: 0,9 đến 1,07), tử vong:") and "chưa chứng minh được khác biệt" in chu and "thấp hơn" not in chu, \
        "khoảng tin cậy chứa 1 thì không được viết thành mức giảm"
    assert DG.loi_ich({}) == (DG.CHUA_CO_SO, "khong")


def test_can_nho_cau_an_toan_dung_truoc_roi_he_qua_cho_yeu():
    it = {"safety": "Theo dõi kali máu sau 2 tuần. Câu khác.", "gradeLevel": "low", "appraisalCompleteness": "partial"}
    t = DG.can_nho(it, "tuong_doi")
    assert t.startswith("Theo dõi kali máu sau 2 tuần. Chứng cứ thấp: theo dõi đáp ứng, sẵn sàng đổi.")
    assert len(DG.tach_cau(t)) <= 4 and "nguy cơ nền" in t
    assert DG.can_nho({"gradeLevel": "high"}, "tuyet_doi") == ""


def test_da_doc_toan_van_thi_khong_con_noi_moi_doc_tom_tat():
    it = {"gradeSource": "Chỉ đọc tóm tắt PubMed", "appraisalCompleteness": "partial"}
    assert DG.moi_doc_tom_tat(it) and "Mới đọc bản tóm tắt" in DG.can_nho(it, "khong") and DG.dien_giai(_muc(), it).chi_tom_tat
    it["critical_appraisal"] = {"tep_da_doc": "PMID-1_CHR.html", "ket_luan": "Độ tin cậy tổng thể: Cao"}
    assert not DG.moi_doc_tom_tat(it) and "tóm tắt" not in DG.can_nho(it, "khong") and not DG.dien_giai(_muc(), it).chi_tom_tat
    it["critical_appraisal"] = {"ket_luan": "chưa có tệp"}
    assert DG.moi_doc_tom_tat(it), "thẩm định không ghi tệp đã đọc thì không coi là đã đọc toàn văn"
    assert DG.moi_doc_tom_tat({"appraisalCompleteness": "partial"}) and not DG.moi_doc_tom_tat({"appraisalCompleteness": "full"})
    for truong in ("gradeSource", "flag"):
        assert DG.moi_doc_tom_tat({truong: "Chưa đọc được toàn văn", "appraisalCompleteness": "full"}), "chữ trong %s phải được đọc" % truong


def test_neo_va_lien_ket_dung_cu_phap_obsidian():
    assert DG.neo_muc("ITEM-09") == "item-09" and DG.lien_muc("ITEM-09") == "[[#^item-09|ITEM-09]]"
    assert DG.lien_muc("ITEM-09", "A_20261101", bang=True) == "[[A_20261101#^item-09\\|ITEM-09]]"
    assert DG.md("Xem ITEM-09 và ITEM-10 | *p", frozenset({"ITEM-09"})) == "Xem [[#^item-09|ITEM-09]] và ITEM-10 \\| \\*p"


def test_chu_trinh_bay_khong_con_nhan_cua_may():
    """Chữ do máy thêm không được mang nhãn nội bộ đã làm bác sĩ không đọc được."""
    chu = " ".join([x for v in DG.NHOM.values() for x in v] + list(DG.CAU_QUYET_DINH.values()) + list(DG.CAU_THIET_KE.values())
                   + list(DG.HANG_BANG) + [DG.CACH_DOC, DG.CHUA_CO_SO])
    assert not re.search(r"hạng \d|điểm|CẦN BỔ SUNG|decision|gradeLevel|EtD|khâu|sổ cái|dashboard", chu, re.I)
