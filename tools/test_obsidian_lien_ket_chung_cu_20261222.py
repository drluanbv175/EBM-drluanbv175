#!/usr/bin/env python3
"""Chốt liên kết chứng cứ của trang vấn đề Obsidian (22/12/2026, bác sĩ: «các chứng cứ có sự liên kết»).

Đo trên vault trước khi sửa: 0/176 trang nói ra khi cùng một nguồn được quyết định khác ở trang khác; 639 chỗ dẫn đúng mã khuyến cáo của
trang khác mà không bấm được; 108 câu sẽ trỏ NHẦM khuyến cáo nếu gắn liên kết theo số ITEM một cách máy móc; 54 trang tiên lượng im lặng
bỏ mục EtD; tên trường máy (gradeLevel, decision…) lọt vào chữ cho người đọc."""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_lkcc", "xuat_obsidian.py")
VD = X.VD


def _m(idx=1, dec="apply", **kw):
    g = dict(idx=idx, tieu_de="Mục %d" % idx, nguon="Nguồn thử", thiet_ke="RCT", co_dinh_danh=True, ho_so="PMID %d" % (30000000 + idx),
             rut="da-kiem-con-han", grade="mod", dec=dec, hanh_dong="Làm X", loi_ich="NNT 10", theo_doi="Đo lại", ma="ITEM-%02d" % idx,
             pmid=str(30000000 + idx))
    g.update(kw)
    return VD.Muc(**g)


def _v(slug="A_20261101", muc=None, **kw):
    g = dict(slug=slug, cau_hoi="Bệnh A ở người lớn", nen_lam=("Làm A",), etd=(("recommendation", "r"),),
             muc=tuple(muc if muc is not None else [_m()]), chuyen_khoa="Tim mạch", the_so_cai=3, cap_nhat="2026-11-01")
    g.update(kw)
    return VD.VanDe(**g)


BD = VD.BanDoLien(the={"X_Y_20261217": ("Trang X", {8: "Khuyến cáo ITEM-08", 9: "Khuyến cáo ITEM-09"})},
                  chu_de=frozenset({"X_Y_20261217", "Cu_Hon_20261020"}), ho_so={"12345678": "PMID 12345678"})
MUC30 = [_m(i) for i in range(1, 31)]


def _lien(t: str, **kw) -> str:
    return VD.gan_lien_ma(t, MUC30, "Toi_20261101", BD, bang=True, **kw)


def _trong_trang(t: str) -> list:
    return re.findall(r"\[(ITEM-\d+)\]\(#", _lien(t))


# ───────────────────────── ① mã khuyến cáo: thà để chữ còn hơn trỏ nhầm ─────────────────────────
@pytest.mark.parametrize("chu, trong_trang", [
    ("theo ITEM-02, ITEM-03 và (ITEM-30; dashboard Rượu)", ["ITEM-02", "ITEM-03", "ITEM-30"]),
    ("đặt cạnh FIND-CKD, ITEM-07).", ["ITEM-07"]),
    ("ITEM-06 ở bản này", ["ITEM-06"]),
    ("Toi_20261101 ITEM-04", ["ITEM-04"]),
    ("thống nhất dashboard Suy yếu 20261106 ITEM-07, BPH 20261106 ITEM-08", []),
    ("như dashboard Loãng xương ITEM-12", []),
    ("Trùng ý với MachMauNao_TiepCanTongQuat ITEM-10 (apply)", []),
    ("Suy yếu 20261106 (ITEM-14), Người cao tuổi đa bệnh 20261102 (ITEM-20)", []),
    ("Cu_Hon_20261020 ITEM-02 giữ nguyên", []),
    ("xem ITEM-05 của dashboard Trầm cảm", []),
    # ba kiểu viết từng trỏ nhầm ở bản dựng thử trên dữ liệu thật
    ("Kế thừa nguyên văn từ dashboard Thuốc và giấc ngủ (29/10/2026), ITEM-03 — tham chiếu Beers đổi sang ITEM-17", ["ITEM-17"]),
    ("xem lát cắt «Đau thần kinh» (bản 20261030), ITEM-11", []),
    ("theo dashboard Rượu–thuốc lá (VA/DoD 2021 ITEM-05)", []),
    ("Rượu và thuốc lá 20261106 (CTFPHC 2025 ITEM-28/29, ATS 2020 ITEM-12; nhãn ITEM-11), khác ITEM-13", ["ITEM-13"]),
    ("Rượu 20261106 (CTFPHC (bản 2) ITEM-28, ATS ITEM-12)", []),
    ("để nhất quán với ViemDaDay ITEM-18; đang «cân nhắc» tại ViemDaDayThanKinh (ITEM-05)", []),
    ("nhất quán bản Đau xơ cơ ITEM-07", []),
    ("Nhất quán với ITEM-28; dashboard COPD có mục oxy", ["ITEM-28"]),
    ("cùng chiều NeuPSIG 2025 (ITEM-09)", ["ITEM-09"]),
    ("Bệnh thần kinh 04/11 (ITEM-24)", []),
    ("đích 130/80 (ITEM-05)", ["ITEM-05"]),
    ("Bản 05/11/2026: thêm ITEM-01", ["ITEM-01"]),
    ("xem ITEM-05 bản cũ", []),
])
def test_ma_cua_noi_khac_khong_tro_vao_trang_nay(chu, trong_trang):
    assert _trong_trang(chu) == trong_trang


def test_ma_kem_ma_dashboard_hien_hanh_tro_dung_the_o_trang_kia():
    a = _lien("ITEM-08 của dashboard X_Y_20261217, ITEM-09 của dashboard X_Y_20261217")
    assert a.count("[[Trang X#Khuyến cáo ITEM-08\\|ITEM-08]]") == 1 and a.count("[[Trang X#Khuyến cáo ITEM-09\\|ITEM-09]]") == 1
    assert "[[Trang X#Khuyến cáo ITEM-08\\|ITEM-08]], [[Trang X#Khuyến cáo ITEM-09\\|ITEM-09]]" in _lien("X_Y_20261217 (ITEM-08, ITEM-09)")
    assert "](#" not in a, "mã của trang khác không bao giờ trỏ vào trang này"


def test_ma_mo_ho_giua_hai_trang_thi_de_chu():
    # mã đứng sau «ITEM-08 của dashboard X» có thể của X hoặc của trang này ⇒ không đoán
    a = _lien("ITEM-08 của dashboard X_Y_20261217, ITEM-09")
    assert a.endswith(", ITEM-09") and "Khuyến cáo ITEM-08\\|" in a
    b = _lien("ITEM-12, ITEM-08 của X_Y_20261217")
    assert b.startswith("ITEM-12, [[Trang X#Khuyến cáo ITEM-08\\|ITEM-08]]")
    assert _lien("X_Y_20261217 ITEM-25").endswith(" ITEM-25"), "trang kia không có thẻ mã 25 ⇒ giữ chữ"


def test_day_ma_dung_truoc_ten_dashboard_chi_ma_sat_ten_la_chac():
    """«ITEM-08, ITEM-09 của dashboard X»: ITEM-08 có thể là của trang này lẫn trang kia ⇒ giữ chữ; ITEM-09 sát tên ⇒ trỏ sang trang kia."""
    r = _lien("Xem ITEM-08, ITEM-09 của dashboard X_Y_20261217.")
    assert "Xem ITEM-08, [[Trang X#Khuyến cáo ITEM-09\\|ITEM-09]] của dashboard" in r, r


def test_khong_tu_tro_minh_va_khong_dung_lien_ket_san_co():
    assert _lien("ITEM-05 so với ITEM-06", bo_ma="ITEM-05").startswith("ITEM-05 so với [ITEM-06](")
    for t in ("[ITEM-05](u)", "`ITEM-05`", "[[Trang X#Khuyến cáo ITEM-05\\|ITEM-05]]", "[PMID 12345678](u)", "https://a.b/PMID12345678"):
        assert _lien(t) == t
    assert VD.gan_lien_ma("ITEM-05 PMID 12345678 X_Y_20261217", MUC30) == "[ITEM-05](#Khuyến%20cáo%20ITEM-05) PMID 12345678 X_Y_20261217", \
        "không có bản đồ vault ⇒ chỉ nối trong trang"


def test_pmid_va_ma_dashboard_trong_chu_bam_duoc():
    assert _lien("PMID 12345678 và PMID: 87654321") == \
        "[[PMID 12345678\\|PMID 12345678]] và [PMID: 87654321](https://pubmed.ncbi.nlm.nih.gov/87654321/)"
    assert _lien("PMID 12345678", bo_pmid="12345678") == "PMID 12345678", "PMID của chính khuyến cáo đã có hàng «Tài liệu gốc»"
    assert _lien("xem X_Y_20261217 và Cu_Hon_20261020, La_20261020") == "xem [[Trang X]] và [[Cu_Hon_20261020]], La_20261020"
    assert _lien("[PMID 12345678: a]") == "\\[[[PMID 12345678\\|PMID 12345678]]: a]", "không tạo «[[[»"
    assert _lien("ITEM-02 PMID 12345678", chi_pmid=True) == "ITEM-02 [[PMID 12345678\\|PMID 12345678]]"


# ───────────────────────── ② cùng nguồn ở vấn đề khác ─────────────────────────
TEN = {"A": "Bệnh A", "B": "Bệnh B", "C": "Bệnh C"}


def _cap(dec_b="consider", tk="RCT", ten_a="Thuốc X ở người bệnh A", ten_b="Thuốc X ở người bệnh A lớn tuổi"):
    a = _v("A", [_m(1, tieu_de=ten_a, thiet_ke=tk, ho_so="PMID 9", pmid="9")])
    b = _v("B", [_m(7, dec=dec_b, tieu_de=ten_b, thiet_ke=tk, ho_so="PMID 9", pmid="9")])
    return VD.gan_lien_quan([a, b], TEN)


def test_cung_nghien_cuu_khac_quyet_dinh_thi_noi_ra_o_the_va_dau_trang():
    a, b = _cap()
    t = "\n".join(VD.trang(a, "Bệnh A"))
    assert "| Cùng nguồn ở vấn đề khác | • [[Bệnh B#Khuyến cáo ITEM-07\\|Bệnh B › ITEM-07]] — Cân nhắc chọn lọc (**khác quyết định ở đây**)" in t
    assert "chưa phán bên nào đúng" in t
    dau = t[:t.index("**Mục lục:**")]
    assert "**Cùng một nguồn nhưng trang vấn đề khác quyết định khác:** [ITEM-01](#Khuyến%20cáo%20ITEM-01)" in dau
    assert "| Quyết định cho thực hành | **Áp dụng ngay** |" in t or "**Áp dụng ngay**" in t, "không đổi quyết định của trang"
    assert "Bệnh A › ITEM-01" in "\n".join(VD.trang(b, "Bệnh B")), "hai chiều"


def test_cung_quyet_dinh_thi_chi_noi_khong_bao():
    a, _ = _cap(dec_b="apply")
    t = "\n".join(VD.trang(a, "Bệnh A"))
    assert "Bệnh B › ITEM-07]] — Áp dụng ngay" in t and "khác quyết định" not in t and "Cần đọc trước" not in t


def test_huong_dan_chi_bao_khac_khi_cung_mot_dieu():
    # một hướng dẫn chứa nhiều khuyến cáo: điều khác nhau thì quyết định khác nhau là bình thường
    a, _ = _cap(tk="Guideline", ten_a="Đích huyết áp tâm thu 120–129", ten_b="Bỏ thuốc lá và chuyển chương trình cai thuốc")
    t = "\n".join(VD.trang(a, "Bệnh A"))
    assert "Khuyến cáo khác của cùng tài liệu này được dùng ở: [[Bệnh B]]." in t and "khác quyết định" not in t
    a, _ = _cap(tk="Guideline", ten_a="Đích huyết áp tâm thu 120–129 nếu dung nạp", ten_b="Đích huyết áp tâm thu 120–129 nếu dung nạp tốt")
    assert "khác quyết định ở đây" in "\n".join(VD.trang(a, "Bệnh A"))


def test_canh_bao_co_quan_quan_ly_dua_tren_mot_nghien_cuu_van_bao_khac_quyet_dinh():
    """Cùng một nghiên cứu, trang này ghi theo nhãn thuốc và áp dụng ngay, trang kia ghi theo nghiên cứu và mới cân nhắc: phải nói ra."""
    a = _v("A_20261101", [_m(1, thiet_ke="Nhãn thuốc — chống chỉ định mới", tieu_de="Thuốc X: chống chỉ định mới", pmid="1", ho_so="PMID 1")])
    b = _v("B_20261101", [_m(1, "consider", thiet_ke="Case-control quốc gia", tieu_de="Nguy cơ u khi dùng X kéo dài", pmid="1", ho_so="PMID 1")])
    ra = VD.cung_nguon([a, b], {"A_20261101": "Trang A", "B_20261101": "Trang B"})
    assert ra[("A_20261101", 1)][0].khac and ra[("B_20261101", 1)][0].khac


def test_o_cung_nguon_co_tran_va_khong_lap_trong_cung_trang():
    ds = [_v(s, [_m(i, ho_so="PMID 9", pmid="9", tieu_de="T%d" % i) for i in range(1, 4)]) for s in "ABC"]
    m = VD.gan_lien_quan(ds, TEN)[0].muc[0]
    assert {x.trang for x in m.cung_nguon} == {"Bệnh B", "Bệnh C"} and len(m.cung_nguon) == 6, "không kể khuyến cáo cùng trang"
    o = VD._o_cung_nguon(m)
    assert o.count("›") == VD.TRAN_CUNG_NGUON and "Còn 2 khuyến cáo nữa: xem đủ ở [[PMID 9\\|hồ sơ nguồn]]." in o
    assert VD.cung_nguon(list(reversed(ds)), TEN) == VD.cung_nguon(ds, TEN), "tất định"
    assert VD._o_cung_nguon(_m()) == ""


# ───────────────────────── ③ trang không im lặng khi thiếu ─────────────────────────
def test_trang_tien_luong_noi_ro_khong_lap_khung_etd_va_chi_trang_xu_tri():
    tl = _v("TienLuongA_20261101", [_m(1), _m(2)], etd=())
    a = _v("A", [_m(1), _m(2)])
    ten = {"TienLuongA_20261101": "Tiên lượng A", "A": "Bệnh A"}
    ds = VD.gan_lien_quan([tl, a], ten)
    t = "\n".join(VD.trang(ds[0], "Tiên lượng A"))
    assert "[8. Cân nhắc lợi và hại theo khung EtD](#" in t and "Dashboard không lập khung này." in t and "câu hỏi tiên lượng" in t
    assert "[[Bệnh A#8. Cân nhắc lợi và hại theo khung EtD|Bệnh A]]" in t
    assert "Dashboard không lập khung này" not in "\n".join(VD.trang(ds[1], "Bệnh A")) and ds[1].trang_dieu_tri == ()


# ───────────────────────── ④ tên trường máy ─────────────────────────
@pytest.mark.parametrize("vao, ra", [
    ("Không đổi decision/gradeLevel; các bản cũ", "Không đổi quyết định/mức chắc chắn; các bản cũ"),
    ("gradeLevel «na». Giữ", "Mức chắc chắn «Không phân hạng». Giữ"),
    ("hạ gradeLevel mod→na", "hạ mức chắc chắn «Trung bình»→«Không phân hạng»"),
    ("(consider, 'mod')", "(«Cân nhắc chọn lọc», «Trung bình»)"),
    ("na · apply · guideline-strong-rec", "«Không phân hạng» · «Áp dụng ngay» · «khuyến cáo mạnh của hướng dẫn thực hành»"),
    ("ITEM-15, apply)", "ITEM-15, «Áp dụng ngay»)"),
    ("mục giữ apply vì nguồn", "mục giữ «Áp dụng ngay» vì nguồn"),
    ("hạ apply→consider 16/08", "hạ «Áp dụng ngay»→«Cân nhắc chọn lọc» 16/08"),
])
def test_ten_truong_may_thanh_nhan_cua_trang(vao, ra):
    assert VD.doi_ten_truong(vao) == ra and VD.doi_ten_truong(ra) == ra


@pytest.mark.parametrize("chu", [
    "Clinical decision rules to rule out subarachnoid haemorrhage", "shared decision-making process", "electronic decision support tool",
    "EULAR points to consider for the management", "python3 x.py --gom-consider (27 PMID)", "and to consider safe sun exposure", "to apply this guideline", "high certainty, low risk",
    "`decision/gradeLevel` là tên trường", "[chữ](../a/gradeLevel.md)", "https://a.b/gradeLevel",
])
def test_chu_tieng_anh_that_va_vung_ma_giu_nguyen(chu):
    assert VD.doi_ten_truong(chu) == chu


def test_khung_yaml_va_khoi_ma_khong_bi_doi():
    t = "---\ngradeLevel: na\n---\ngradeLevel «na»\n```\ngradeLevel\n```\n"
    assert VD.doi_ten_truong(t) == "---\ngradeLevel: na\n---\nMức chắc chắn «Không phân hạng»\n```\ngradeLevel\n```\n"


# ───────────────────────── ⑥ nối vào lượt sinh thật ─────────────────────────
def _dashboard(ten: str, items: list, cau_hoi: str, ket_luan: str = "Kết luận", etd: bool = True):
    data = {"meta": {"question": cau_hoi, "updated": "2026-11-01", "pico": {"P": "p"}},
            "summary": {"conclusion": ket_luan, "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]}, "items": items}
    if etd:
        data["etd"] = {"recommendation": "r", "strength": "weak"}
    return X.ChuDe(slug=X.slug_chu_de(ten), tep=ten, sha="s", data=data)


def _it(so: int, pmid: str, dec: str = "apply", **kw):
    it = {"id": "ITEM-%02d" % so, "title": "Thuốc X ở người bệnh A", "pmid": pmid, "decision": dec, "design": "RCT", "effectText": "NNT 10",
          "gradeLevel": "mod", "source": "Nguồn", "dateVersion": "2025", "action": "Làm X", "monitoring": "Đo lại"}
    it.update(kw)
    return it


def test_luot_sinh_noi_lien_ket_sang_trang_khac_va_doi_ten_truong_may():
    a = _dashboard("WebDashboard_EBM_VanDeA_Mot_20261101.html",
                   [_it(1, "11111111"), _it(2, "22222222", vn="Xem VanDeB_Hai_20261101 ITEM-02; đọc cùng PMID 33333333. gradeLevel giữ «na».")],
                   "Vấn đề A", "Mục ITEM-02 không đổi gradeLevel.")
    b = _dashboard("WebDashboard_EBM_VanDeB_Hai_20261101.html", [_it(1, "11111111", "consider"), _it(2, "33333333")], "Vấn đề B")
    ra = X.dung_ban_sao([a, b], [], X.NguonRut(), __import__("datetime").date(2026, 12, 22))
    ten = {k.rsplit("/", 1)[1][:-3]: v for k, v in ra.items() if k.startswith(VD.THU_MUC + "/")}
    ta, tb = ten["Vấn đề A"], ten["Vấn đề B"]
    assert "[ITEM-02](Vấn%20đề%20B.md#Khuyến%20cáo%20ITEM-02)" in ta, "mã khuyến cáo của trang kia phải trỏ đúng thẻ ở trang kia"
    assert "[PMID 33333333](../04%20Bằng%20chứng/PMID%2033333333.md)" in ta, "PMID trong chữ phải trỏ tới hồ sơ nguồn trong kho"
    assert "khác quyết định ở đây" in ta and "khác quyết định ở đây" in tb, "cùng nguồn, quyết định khác: hai trang đều phải nói ra"
    assert "**Cần đọc trước:**" in ta and "Cùng một nguồn nhưng trang vấn đề khác quyết định khác" in ta
    assert not [k for k, v in ra.items() if k.endswith(".md") and "gradeLevel" in re.sub(r"`[^`\n]*`|```.*?```", "", v, flags=re.S)], \
        "tên trường máy còn lọt vào chữ của một ghi chú"
    assert "không đổi mức chắc chắn." in ta and "mức chắc chắn giữ «Không phân hạng»" in ta.replace("Mức", "mức")
    cv = [v for k, v in ra.items() if k.endswith(".canvas")]
    assert cv and not [v for v in cv if "gradeLevel" in v], "thẻ của sơ đồ lập luận cũng qua cùng cửa đổi tên"


def test_moi_lien_ket_cua_luot_sinh_deu_co_dich():
    """Không liên kết nào của trang vấn đề trỏ tới tệp hoặc tiêu đề không tồn tại."""
    import posixpath
    from urllib.parse import unquote
    a = _dashboard("WebDashboard_EBM_VanDeA_Mot_20261101.html", [_it(1, "11111111"), _it(2, "22222222", vn="Xem VanDeB_Hai_20261101 ITEM-02, ITEM-77.")],
                   "Vấn đề A (bản 1)")
    b = _dashboard("WebDashboard_EBM_VanDeB_Hai_20261101.html", [_it(1, "11111111", "consider"), _it(2, "33333333")], "Vấn đề B", etd=False)
    ra = X.dung_ban_sao([a, b], [], X.NguonRut(), __import__("datetime").date(2026, 12, 22))
    neo = {k: {re.sub(r"^#+ ", "", d) for d in v.split("\n") if d.startswith("#")} for k, v in ra.items() if k.endswith(".md")}
    dem = 0
    for k, v in ra.items():
        if not k.startswith(VD.THU_MUC + "/"):
            continue
        for d in re.findall(r"\]\(([^)\s]+)\)", v):
            if re.match(r"\w+:", d):
                continue
            tep, _, n = d.partition("#")
            tep = posixpath.normpath(posixpath.join(VD.THU_MUC, unquote(tep))) if tep else k
            assert tep in ra, (k, d)
            assert not n or tep not in neo or unquote(n) in neo[tep], (k, d)
            dem += 1
    assert dem > 20
