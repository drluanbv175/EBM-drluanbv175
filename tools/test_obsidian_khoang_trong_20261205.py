"""Chốt hồi quy cho lớp «Bản đồ vấn đề và khoảng trống» (05/12/2026): phân loại · gộp · điểm · khung đề xuất · trình bày ứng
viên bất đối xứng · nối vào `xuat_obsidian` · công cụ tìm ứng viên (mạng GIẢ, không gọi PubMed thật).

Mỗi luật phân loại có một ca lấy từ số đo thật 05/12 (docstring `obsidian_khoang_trong`): đối nghịch theo nguồn là khuyến cáo
khác nhau trong cùng guideline; CI cắt mốc ở mục «Áp dụng» là kết quả an toàn; «Chưa đủ» mức Cao/TB là kết luận phủ định đã chắc.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import re
import json
import random
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
X = _nap("xuat_obsidian_kt_dut", "xuat_obsidian.py")
T = _nap("tim_ck_kt_dut", "tim_chung_cu_khoang_trong.py")
BAY_GIO = dt.datetime(2026, 12, 5, 9, 0, 0)


def M(slug="A", idx=1, tieu_de="Mục", dec="consider", grade="low", pmid=None, **kw):
    return KT.MucVao(slug=slug, idx=idx, tieu_de=tieu_de, dec=dec, grade=grade, khoa=("PMID", pmid) if pmid else None,
                     pico=kw.pop("pico", (("P", "người lớn THA"), ("I", "thuốc X"), ("C", "giả dược"), ("O", "đột quỵ"))), **kw)


def CD(slug, muc, cau_hoi=None, nhom="Nhóm 01"):
    return KT.ChuDeVao(slug=slug, cau_hoi=cau_hoi or "Câu hỏi %s" % slug, nhom=nhom, muc=tuple(muc))


# ───────────────────────────── CI cắt mốc ─────────────────────────────
@pytest.mark.parametrize("eff,ky_vong", [
    ({"measure": "HR", "lo": 0.8, "hi": 1.2}, True),
    ({"measure": "HR", "lo": 0.5, "hi": 0.9}, False),
    ({"measure": "MD", "lo": -1, "hi": 2}, True),
    ({"measure": "MD", "lo": 1, "hi": 3}, False),
    ({"measure": "khác", "scale": "difference", "lo": "-0,5", "hi": "0,4"}, True),
    ({"measure": "HR", "lo": None, "hi": 1.2}, False),
    ({"measure": "HR", "lo": 1.3, "hi": 0.9}, False),
    (None, False),
])
def test_ci_qua_moc_ty_so_va_chenh_lech(eff, ky_vong):
    assert KT.ci_qua_moc(eff) is ky_vong


# ───────────────────────────── phân loại ─────────────────────────────
def test_phan_loai_cac_luat_co_dinh():
    assert KT.phan_loai(M(dec="notyet", grade="low")) == ("chua_du",)
    assert KT.phan_loai(M(dec="notyet", grade="na")) == ("chua_du",)
    assert KT.phan_loai(M(dec="apply", grade="vlow")) == ("ap_dung_yeu",)
    assert KT.phan_loai(M(dec="consider", grade="low")) == ("bat_dinh",)
    assert KT.phan_loai(M(dec="consider", grade="na", ci_qua_moc=True)) == ("bat_dinh",)
    assert KT.phan_loai(M(dec="consider", grade="na")) == () and KT.trang_thai(M(dec="consider", grade="na")) == "khac"
    assert KT.phan_loai(M(dec="apply", grade="high", rut=True)) == ("rut",)


def test_chua_du_muc_cao_la_da_kha_ro_khong_phai_khoang_trong():
    m = M(dec="notyet", grade="high", tieu_de="KHÔNG dùng statin để giảm đợt cấp COPD (STATCOPE)")
    assert KT.phan_loai(m) == () and KT.trang_thai(m) == "ro_khong"
    # … trừ khi chính tiêu đề tự ghi chứng cứ chưa đủ
    m2 = M(dec="notyet", grade="mod", tieu_de="Alpha-lipoic acid dài hạn — chưa đủ chứng cứ làm thuốc thay đổi diễn tiến")
    assert KT.phan_loai(m2) == ("chua_du",)


def test_chua_du_tu_ghi_da_bi_phu_dinh_la_da_kha_ro_khong_phai_khoang_trong():
    """Số đo thật 05/12: mục STATCOPE chép ở hai chủ đề COPD, mức Thấp (mức của tín hiệu quan sát cũ) — trước bị xếp nhầm ⛔."""
    td = "Tín hiệu lợi ích của statin từ nghiên cứu quan sát cũ — đã bị STATCOPE phủ định"
    m = M(dec="notyet", grade="low", tieu_de=td)
    assert KT.da_phu_dinh_ro(m) and KT.phan_loai(m) == () and KT.trang_thai(m) == "ro_khong"
    assert KT.phan_loai(M(dec="notyet", grade="na", tieu_de="Giả thuyết cũ đã bị RCT bác bỏ")) == ()
    assert KT.trang_thai(M(dec="notyet", grade="vlow", tieu_de="Hypothesis refuted by the trial")) == "ro_khong"
    assert KT.gom_khoang_trong([CD("A", [m])]) == []
    # tiêu đề CŨNG tự ghi chứng cứ chưa đủ ⇒ vẫn là khoảng trống ⛔
    m2 = M(dec="notyet", grade="low", tieu_de="Đã bị một RCT nhỏ phủ định nhưng chưa đủ chứng cứ để kết luận")
    assert not KT.da_phu_dinh_ro(m2) and KT.phan_loai(m2) == ("chua_du",)
    # chỉ đọc khi «Chưa đủ thay đổi»: mục «Cân nhắc» mức Thấp vẫn bất định, mục rút bài vẫn 🔴
    assert KT.phan_loai(M(dec="consider", grade="low", tieu_de=td)) == ("bat_dinh",)
    assert KT.trang_thai(M(dec="consider", grade="na", tieu_de=td)) == "khac", "«Cân nhắc» không phân hạng: không đọc tín hiệu này"
    assert KT.phan_loai(M(dec="notyet", grade="low", tieu_de=td, rut=True)) == ("rut",)
    # «bị phủ định» không có «đã», hoặc «phủ định» đứng một mình ⇒ không phải tín hiệu
    assert KT.phan_loai(M(dec="notyet", grade="low", tieu_de="Có thể bị phủ định nếu RCT ra kết quả âm")) == ("chua_du",)
    assert KT.phan_loai(M(dec="notyet", grade="low", tieu_de="Phủ định kép trong câu hỏi khảo sát")) == ("chua_du",)


def test_ci_cat_moc_o_muc_ap_dung_la_ket_qua_an_toan_khong_phai_bat_dinh():
    m = M(dec="apply", grade="high", ci_qua_moc=True, tieu_de="SUMMIT: ICS/LABA KHÔNG làm tăng biến cố tim mạch")
    assert KT.phan_loai(m) == () and KT.trang_thai(m) == "ro"


def test_tieu_de_tu_neu_thieu_lam_muc_can_nhac_thanh_bat_dinh():
    assert KT.tu_neu_thieu("USPSTF 2023: CHƯA ĐỦ bằng chứng để khuyến cáo ở người ≥65 tuổi")
    assert KT.tu_neu_thieu("chưa được thử nghiệm ngẫu nhiên chứng minh")
    assert not KT.tu_neu_thieu("Statin cường độ cao — nền tảng dự phòng")
    assert KT.phan_loai(M(dec="consider", grade="na", tieu_de="CHƯA ĐỦ bằng chứng")) == ("bat_dinh",)


def test_khong_con_loai_doi_nghich_theo_nguon():
    # cùng guideline: «Statin…» Áp dụng (Cao) ở chủ đề A, «KHÔNG dùng aspirin…» Chưa đủ (Cao) ở chủ đề B — hai khuyến cáo khác nhau
    a = CD("A", [M("A", 1, "Statin cường độ cao — nền tảng dự phòng đột quỵ", "apply", "high", "39429201")])
    b = CD("B", [M("B", 1, "KHÔNG dùng aspirin dự phòng tiên phát đại trà", "notyet", "high", "39429201")])
    assert KT.gom_khoang_trong([a, b]) == []
    assert "doi_nghich" not in KT.LOAI and "↔" not in "".join(KT.trang_tong_quan([a, b], []))


# ───────────────────────────── gộp theo vấn đề con ─────────────────────────────
def test_gop_muc_chep_sang_nhieu_chu_de_nhung_tach_khuyen_cao_khac_cung_nguon():
    t1 = "TĂNG HUYẾT ÁP Ở NGƯỜI RẤT GIÀ HOẶC SUY YẾU — ESC 2024: đích HA nới lỏng"
    a = CD("A", [M("A", 1, t1, "consider", "low", "39210715"), M("A", 2, "Triệt thần kinh giao cảm thận qua ống thông", "notyet",
                                                                   "low", "39210715")])
    b = CD("B", [M("B", 3, t1, "consider", "low", "39210715")])
    kts = KT.gom_khoang_trong([a, b])
    assert len(kts) == 2
    chep = [g for g in kts if len(g.muc) == 2][0]
    assert {m.slug for m in chep.muc} == {"A", "B"} and chep.khoa_nguon == "PMID:39210715"
    assert any("2 chủ đề cùng nêu +1" in x for x in chep.giai_thich)


def test_xep_hang_tat_dinh_khi_doi_thu_tu_dau_vao():
    cds = [CD("C%d" % i, [M("C%d" % i, j, "Vấn đề %d-%d khác nhau hẳn" % (i, j), random.choice(["notyet", "consider", "apply"]),
                            random.choice(["low", "vlow", "na"]), str(1000 + i * 10 + j)) for j in range(1, 4)]) for i in range(6)]
    a = [(g.khoa_gom, g.diem) for g in KT.gom_khoang_trong(cds)]
    xao = cds[:]
    random.Random(7).shuffle(xao)
    assert [(g.khoa_gom, g.diem) for g in KT.gom_khoang_trong(xao)] == a
    assert [g.hang for g in KT.gom_khoang_trong(cds)] == list(range(1, len(a) + 1))


# ───────────────────────────── điểm ─────────────────────────────
def _diem(m, **kw):
    return KT.diem_uu_tien(KT.phan_loai(m), [m], kw.get("de_tai", ()), kw.get("uv", False))


def test_bang_diem_cong_tru_cong_khai():
    goc = _diem(M(dec="notyet", grade="low"))[0]
    assert goc == KT.LOAI["chua_du"][2]
    assert _diem(M(dec="notyet", grade="vlow"))[0] == goc + KT.DIEM_VLOW
    assert _diem(M(dec="notyet", grade="low", tieu_de="chưa đủ chứng cứ"))[0] == goc + KT.DIEM_TU_NEU_THIEU
    assert _diem(M(dec="notyet", grade="na"))[0] == goc - KT.TRU_KHONG_PHAN_HANG
    assert _diem(M(dec="notyet", grade="low"), de_tai=("btm",))[0] == goc + KT.DIEM_DE_TAI
    assert _diem(M(dec="notyet", grade="low"), uv=True)[0] == goc + KT.DIEM_UNG_VIEN
    assert _diem(M(dec="apply", grade="low", chuan_muc=True))[0] == KT.LOAI["ap_dung_yeu"][2] - KT.TRU_CHUAN_MUC
    assert _diem(M(dec="notyet", grade="low", tieu_de="DỰ THẢO guideline 2026"))[0] == goc - KT.TRU_THEO_DOI
    d, ly = _diem(M(dec="notyet", grade="vlow"))
    assert any("Rất thấp" in x for x in ly) and d >= 0


def test_ung_vien_tra_theo_nguon_cong_diem():
    a = CD("A", [M("A", 1, "Một vấn đề", "notyet", "low", "111")])
    uv = {"do_luc": "2026-12-05", "ket": {"PMID:111": {"do_duoc": True, "ung_vien": [{"pmid": "9", "nam": 2026}]}}}
    g = KT.gom_khoang_trong([a], ung_vien=uv)[0]
    assert g.ung_vien and any("ứng viên mới hơn" in x for x in g.giai_thich) and "cap_nhat" in g.loai_kt


# ───────────────────────────── phát biểu & khung đề xuất ─────────────────────────────
def test_chu_sinh_ra_khong_co_cum_tu_cam_va_khong_con_nhan_noi_bo():
    """Bác sĩ 22/12/2026: «Cách ghi khoảng trống như vậy không thể tư duy được vấn đề gì» — trang không còn nhãn máy, thứ hạng, sơ đồ đếm."""
    cds = [CD("A", [M("A", 1, "Thuốc X cho bệnh Y — chưa đủ bằng chứng", "notyet", "na", "1"),
                    M("A", 2, "Thuốc Z", "consider", "low", "2", ci_qua_moc=True),
                    M("A", 3, "Áp dụng W", "apply", "vlow", "3", chuan_muc=True)])]
    kts = KT.gom_khoang_trong(cds)
    kham = "\n".join(KT.trang_tong_quan(cds, kts) + KT.muc_chu_de(cds[0]))
    assert KT.cum_tu_cam(kham + "\n".join(KT.trang_de_xuat(cds, kts, None))) == []
    for cu in ("mermaid", "Thứ hạng", "Loại khoảng trống", "Khung đề xuất nghiên cứu") + tuple(v[0] for v in KT.LOAI.values()):
        assert cu not in kham, "còn chữ của khuôn cũ: %s" % cu


def test_moi_cho_chua_chac_la_mot_cau_hoi_du_nam_buoc_lap_luan():
    m = M("A", 9, "Thuốc X giảm đột quỵ ở người THA", "consider", "low", "1", ma="ITEM-09", nam="2024",
          chi_tiet={"effectText": "HR 0,82 (0,60–1,12); 3 thử nghiệm, 1.200 người", "effect": {"measure": "HR", "hr": 0.82, "lo": 0.6, "hi": 1.12},
                    "action": "Cân nhắc khi đã dùng đủ thuốc nền.", "design": "RCT", "gradeSource": "Người soạn; chỉ đọc tóm tắt"})
    van = KT.muc_chu_de(CD("A", [m, M("A", 2, "Rõ", "apply", "high", "2")]))
    assert van[0] == "## " + KT.TEN_MUC and van[2].startswith("1 trong 2 khuyến cáo của chủ đề còn chỗ chưa chắc: 1 cân nhắc cho từng người bệnh.")
    khung = [x for x in van if x.startswith("> ")]
    assert khung[0].startswith("> [!question]+ ") and khung[0].endswith("?"), "tiêu đề là câu hỏi lâm sàng, không phải tên mục"
    thu_tu = ["**Đã biết:**", "**Vì sao chưa chắc:**", "**Lúc này nên:** Cân nhắc khi đã dùng đủ thuốc nền.", "**Quyết định sẽ đổi khi:**"]
    vt = [next(i for i, x in enumerate(khung) if t in x) for t in thu_tu]
    assert vt == sorted(vt)
    chan = khung[-1]
    assert "[[#^item-09|ITEM-09]]" in chan and "quyết định trong hồ sơ: cân nhắc" in chan.lower() and "(2024)" in chan and "mới đọc bản tóm tắt" in chan
    assert KT.muc_chu_de(CD("A", [M("A", 2, "Rõ", "apply", "high", "2")]))[2].startswith("Không khuyến cáo nào của chủ đề vướng chứng cứ thấp")


def test_muc_chu_de_dem_dung_tung_tinh_trang_va_giu_danh_gia_chung_cua_ho_so():
    c = CD("A", [M("A", 1, "X", "consider", "low", "1"), M("A", 2, "Y", "consider", "low", "2"), M("A", 3, "Z", "notyet", "low", "3")])
    van = "\n".join(KT.muc_chu_de(c))
    assert "3 trong 3 khuyến cáo" in van and "2 cân nhắc cho từng người bệnh" in van, "đếm theo tình trạng phải cộng dồn"
    assert "Đánh giá chung về độ chắc chắn" not in van, "hồ sơ không ghi thì không bịa"
    c = c._replace(chac_chan="Trung bình cho tử vong; thấp cho chất lượng sống.") if hasattr(c, "_replace") else __import__("dataclasses").replace(
        c, chac_chan="Trung bình cho tử vong; thấp cho chất lượng sống.")
    van = "\n".join(KT.muc_chu_de(c))
    assert "(nguyên văn hồ sơ)\n> Trung bình cho tử vong; thấp cho chất lượng sống." in van


def test_trang_tong_quan_nghia_khi_kham_va_nhom_bang_ten_benh():
    a = CD("A", [M("A", 1, "X", "notyet", "low", "1"), M("A", 2, "Y", "apply", "high", "2")], cau_hoi="Rung nhĩ — kháng đông", nhom="Nhóm 19 · 2 chủ đề")
    b = CD("B", [M("B", 1, "Z", "apply", "vlow", "3")], cau_hoi="Suy tim: thuốc nền", nhom="Nhóm 19 · 2 chủ đề")
    c = CD("C", [M("C", 1, "T", "notyet", "high", "4")], cau_hoi="Gút", nhom="Riêng lẻ")
    t = "\n".join(KT.trang_tong_quan([a, b, c], KT.gom_khoang_trong([a, b, c])))
    assert "### Rung nhĩ; Suy tim" in t and "### Chủ đề chưa dùng chung chứng cứ với chủ đề nào" in t and "Nhóm 19" not in t
    assert "| Nên làm, chứng cứ đủ chắc | Làm thường quy khi người bệnh giống nhóm đã được nghiên cứu. | 1 |" in t
    assert "| Chưa đủ để đổi cách làm | Giữ cách làm hiện nay. | 1 |" in t and "| Đủ chắc là không nên đổi | Không làm thường quy. | 1 |" in t
    assert "Chưa ngã ngũ" not in t, "tình trạng không có khuyến cáo nào thì không có hàng/cột rỗng"
    # 23/12/2026: bảng sáu cột câu dài (rộng 1.057 px, hàng cao 35 dòng) ⇒ mỗi câu hỏi một thẻ đủ bốn ý
    for d in re.findall(r"(?m)^\d+\. \*\*.+(?:\n    .+)*", t):
        assert list(KT.DG.TBO.doc_y([x for x in d.split("\n")[1:] if not x.startswith("    - **%s" % "Chủ đề")])) == list(KT.DG.HANG_BANG[1:]), d
    assert len(re.findall(r"(?m)^\d+\. \*\*[^\n]+\?\*\*$", t)) == 2 and "**Chủ đề:** [[" in t


def test_khung_de_xuat_theo_thiet_ke_va_loai():
    g = KT.gom_khoang_trong([CD("A", [M("A", 1, "X", "notyet", "low", "1", thiet_ke="RCT đa trung tâm")])])[0]
    k = "\n".join(KT.khung_de_xuat(g))
    assert "tổng quan hệ thống + phân tích gộp" in k and "ClinicalTrials.gov" in k and "**Trước khi chọn:** chủ nhiệm đề tài xét tính khả thi" in k
    g = KT.gom_khoang_trong([CD("A", [M("A", 1, "X", "consider", "low", "1", thiet_ke="Đoàn hệ hồi cứu")])])[0]
    k = "\n".join(KT.khung_de_xuat(g))
    assert "Đoàn hệ tiến cứu" in k and "«đột quỵ»" in k and "«người lớn THA»" in k and "«thuốc X»" in k and "Cắt ngang" in k
    g = KT.gom_khoang_trong([CD("A", [M("A", 1, "X", "notyet", "low", "1", thiet_ke="Nhãn thuốc FDA")])])[0]
    k = "\n".join(KT.khung_de_xuat(g))
    assert "Theo dõi bản chính thức" in k and "Đoàn hệ" not in k
    g = KT.gom_khoang_trong([CD("A", [M("A", 1, "X", "apply", "high", "1", rut=True)])])[0]
    assert KT.khung_de_xuat(g)[0].startswith("**Thay nguồn trước:**")
    g = KT.gom_khoang_trong([CD("A", [M("A", 1, "X", "notyet", "low", "1", vn_can_xac_nhan=True)])])[0]
    assert "boi_canh" in g.loai_kt and any("Bối cảnh Việt Nam" in x for x in KT.khung_de_xuat(g))


# ───────────────────────────── trình bày ứng viên: bất đối xứng ─────────────────────────────
def test_nhan_ung_vien_bat_doi_xung():
    assert "Chưa tìm" in KT.nhan_ung_vien(None)[0]
    t = KT.nhan_ung_vien({"do_duoc": False, "ly_do": "NCBI chặn", "do_luc": "2026-12-05"})[0]
    assert t.startswith("⚪") and "chưa biết" in t
    t = KT.nhan_ung_vien({"do_duoc": True, "ung_vien": [], "so_lac": 3})
    assert "KHÔNG có nghĩa là không có chứng cứ mới" in t[0] and "3 bài liên kết lạc chủ đề" in t[1]
    t = KT.nhan_ung_vien({"do_duoc": True, "ung_vien": [{"pmid": "9", "nam": 2026, "loai": "RCT", "tieu_de": "T", "khop": ["a"]}],
                          "ly_do": "không hỏi được PubMed phần RCT"})
    assert "rút bài: ⚠️ chưa kiểm rút bài" in t[0] and any(x.startswith("⚪ Một phần") for x in t)
    van = "\n".join(t)
    assert "chưa bị rút" not in van and "không bị rút" not in van


# ───────────────────────────── tệp ứng viên ─────────────────────────────
def test_kiem_ung_vien_va_van_tay():
    assert KT.kiem_ung_vien(None) is None and KT.kiem_ung_vien({"ket": []}) is None
    assert KT.kiem_ung_vien({"ket": {"PMID:1": {"ung_vien": []}}}) is None, "thiếu do_duoc ⇒ sai khuôn"
    assert KT.kiem_ung_vien({"ket": {"PMID:1": {"do_duoc": True, "ung_vien": "x"}}}) is None
    ok = {"do_luc": "2026-12-05", "ket": {"PMID:1": {"do_duoc": True, "ung_vien": []}}}
    assert KT.kiem_ung_vien(ok) is ok
    assert KT.van_tay_ung_vien(None) == "" and KT.van_tay_ung_vien(ok) == KT.van_tay_ung_vien(json.loads(json.dumps(ok)))


# ───────────────────────────── nối vào xuat_obsidian ─────────────────────────────
def _muc_dash(pmid, title, dec, grade, **kw):
    it = {"id": "X", "title": title, "source": "Nguồn", "org": "Tổ chức", "dateVersion": "2024", "design": kw.pop("design", "RCT"),
          "population": "Người lớn", "gradeSource": "GRADE", "gradeLevel": grade, "decision": dec, "action": "Hành động",
          "references": ["TL"], "pmid": pmid, "pico": {"P": "người lớn", "I": "thuốc X", "C": "giả dược", "O": "tử vong"}}
    it.update(kw)
    return it


def _dash(question, items):
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": question, "updated": "2026-10-20"},
            "summary": {"conclusion": "K", "doNow": ["A"], "dontDo": ["B"], "redFlags": ["C"]}, "items": items,
            "etd": {"certainty": "Thấp do không chính xác"}}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


@pytest.fixture
def goc_vault(tmp_path, monkeypatch):
    if X.KT is None:
        pytest.skip("lớp khoảng trống không nạp được")
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A_20261201.html").write_text(_dash("Điều trị A ở người lớn?", [
        _muc_dash("111", "Thuốc X giảm tử vong", "apply", "high"),
        _muc_dash("222", "Thuốc Y — chưa đủ chứng cứ", "notyet", "low", design="Đoàn hệ"),
        _muc_dash("333", "Thuốc Z", "consider", "vlow")]), encoding="utf-8")
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    return goc, vault


def _chay(goc, vault, ap_dung=True):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    a.ap_dung, a.im = ap_dung, True
    return X.chay(a, BAY_GIO, lambda duong, g: {"ma": 0, "loi": [], "ly_do": ""})


def test_xuat_obsidian_sinh_hai_trang_va_muc_trong_chu_de(goc_vault):
    goc, vault = goc_vault
    assert _chay(goc, vault) == 0
    tong = (vault / X.DUONG_KHOANG_TRONG).read_text(encoding="utf-8")
    de_xuat = (vault / X.DUONG_DE_XUAT).read_text(encoding="utf-8")
    assert "# %s" % KT.TEN_TRANG in tong and "```mermaid" not in tong and "[[Lệch giữa các chủ đề]]" in tong
    assert "- **Kết quả sẽ làm đổi quyết định:**" in de_xuat and "Chưa tìm bài mới hơn cho câu hỏi này" in de_xuat
    assert "loai: \"de-xuat-nghien-cuu\"" in de_xuat and "so_khoang_trong: 2" in de_xuat
    chu_de = next((vault / X.THU_MUC_CHU_DE).rglob("*A_20261201*.md")).read_text(encoding="utf-8")
    assert "## %s" % KT.TEN_MUC in chu_de and "Thấp do không chính xác" in chu_de
    assert "Thuốc Y — chưa đủ chứng cứ" in chu_de and KT.cum_tu_cam(tong + de_xuat + chu_de) == []
    bat_dau = (vault / X.TEN_TRANG_DAU).read_text(encoding="utf-8")
    assert X.lien_trang_dau(KT.TEN_TRANG, X.DUONG_KHOANG_TRONG) in bat_dau and X.lien_trang_dau(KT.TEN_TRANG_DE_XUAT, X.DUONG_DE_XUAT) in bat_dau


def test_hai_trang_o_chi_muc_khong_sinh_thu_muc_nghien_cuu(goc_vault):
    """Lớp này dựng từ dashboard (luôn có); «02 Nghiên cứu» chỉ sinh khi có repo y khoa và lượt không đo được sẽ GIỮ tệp có
    tiền tố đó ⇒ đặt trang đề xuất ở đó làm vỡ luật của lớp nghiên cứu (đo trên bộ test 05/12/2026)."""
    goc, vault = goc_vault
    assert X.DUONG_KHOANG_TRONG.startswith(X.THU_MUC_CHI_MUC + "/") and X.DUONG_DE_XUAT.startswith(X.THU_MUC_CHI_MUC + "/")
    if X.NC is not None:
        assert not X.DUONG_DE_XUAT.startswith(X.NC.TIEN_TO) and X.DUONG_DE_XUAT != X.NC.DUONG_CHI_MUC
    assert _chay(goc, vault) == 0
    assert (vault / X.DUONG_DE_XUAT).is_file()


def test_chay_lai_khong_doi_tep_va_ung_vien_moi_lam_vault_cu(goc_vault):
    goc, vault = goc_vault
    assert _chay(goc, vault) == 0
    truoc = {p: p.read_bytes() for p in (vault / X.DUONG_KHOANG_TRONG, vault / X.DUONG_DE_XUAT)}
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    assert _chay(goc, vault) == 0
    assert {p: p.read_bytes() for p in truoc} == truoc, "KN-11: chạy lại không đổi tệp (không in giờ chạy)"
    uv = {"phien_ban": 1, "do_luc": "2026-12-05", "ket": {"PMID:222": {"do_duoc": True, "do_luc": "2026-12-05", "ung_vien": [
        {"pmid": "999", "nam": 2026, "loai": "Phân tích gộp", "tieu_de": "Drug Y meta-analysis", "tap_chi": "J",
         "khop": ["drug"], "rut": "✓ không phát hiện rút bài (tra 2026-12-05)"}]}}}
    (goc / "state").mkdir()
    (goc / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps(uv), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu is True and "ứng viên" in vi_sao
    assert _chay(goc, vault) == 0 and X.da_cu(vault, goc, BAY_GIO) == (False, "")
    de_xuat = (vault / X.DUONG_DE_XUAT).read_text(encoding="utf-8")
    assert "Drug Y meta-analysis *J* 2026 (PMID 999)" in de_xuat and "✓ không phát hiện rút bài" in de_xuat


def test_thieu_trang_khoang_trong_la_vault_cu(goc_vault):
    goc, vault = goc_vault
    assert _chay(goc, vault) == 0
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    mf["tep"] = {k: v for k, v in mf["tep"].items() if k != X.DUONG_DE_XUAT}
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu is True and "khoảng trống" in vi_sao


# ───────────────────────────── công cụ tìm ứng viên (mạng GIẢ) ─────────────────────────────
def test_tu_khoa_bo_khung_cau_va_ten_to_chuc():
    assert T.tu_khoa_en_thu_tu("Screening for thyroid dysfunction: U.S. Preventive Services Task Force recommendation statement.") \
        == ["thyroid", "dysfunction"]
    assert T.tu_khoa_en_thu_tu("2024 Guideline for the Primary Prevention of Stroke: A Guideline From the American Heart "
                               "Association/American Stroke Association.") == ["stroke"]
    ptsd = T.tu_khoa_en("Early pharmacological interventions for prevention of post-traumatic stress disorder (PTSD)")
    assert T.khop_chu_de(ptsd, "Early pharmacological thromboprophylaxis for traumatic intracranial hemorrhage") is None
    tg = T.tu_khoa_en("Screening for thyroid dysfunction: USPSTF recommendation statement")
    assert T.khop_chu_de(tg, "Screening for Celiac Disease: US Preventive Services Task Force Recommendation Statement") is None
    assert T.khop_chu_de(tg, "Risk Factors for Thyroid Dysfunction in Pregnancy: a meta-analysis") == ("dysfunction", "thyroid")
    assert T.khop_chu_de(frozenset(), "bất kỳ") == ()


def test_cau_tim_tat_dinh_co_nam_va_cat_duoi():
    c = T.cau_tim("Gabapentin for fibromyalgia pain in adults.", 2017)
    assert c == T.cau_tim("Gabapentin for fibromyalgia pain in adults.", 2017)
    assert c.startswith("(gabapentin*[tiab] AND fibromyalgia*[tiab] AND pain[tiab]) AND (systematic review[pt]")
    assert c.endswith("AND 2018:3000[dp]") and T.cau_tim("", 2017) == ""


class Mang:
    """NCBI giả: trả theo tiền tố URL; ghi lại mọi URL đã gọi."""

    def __init__(self, bang):
        self.bang, self.goi = bang, []

    def __call__(self, url, cho=25):
        self.goi.append(url)
        for k, v in self.bang.items():
            if k in url:
                return v(url) if callable(v) else v
        return None


def _tom(ids):
    return {"result": {i: v for i, v in ids.items()}}


@pytest.fixture(autouse=True)
def khong_ngu(monkeypatch):
    monkeypatch.setattr(T, "NGHI_GIUA_LOI_GOI", 0)


def test_lien_ket_loc_nam_loai_va_lac_chu_de():
    tk = T.tu_khoa_en("Gabapentin for fibromyalgia pain in adults")
    mang = Mang({"elink.fcgi": {"linksets": [{"linksetdbs": [{"links": [1, 2, 3, 4, 5]}]}]},
                 "esummary.fcgi": _tom({"1": {"pubdate": "2020", "pubtype": ["Meta-Analysis"], "title": "Gabapentin in fibromyalgia"},
                                        "2": {"pubdate": "2015", "pubtype": ["Meta-Analysis"], "title": "Gabapentin fibromyalgia old"},
                                        "3": {"pubdate": "2021", "pubtype": ["Journal Article"], "title": "Gabapentin fibromyalgia"},
                                        "4": {"pubdate": "2022", "pubtype": ["Systematic Review"], "title": "Falls in care homes"},
                                        "5": {"error": "cannot get document summary"}})})
    kq = T.lien_ket_moi_hon("9", "tong_quan", 2017, tk, goi=mang)
    assert [u["pmid"] for u in kq["ung_vien"]] == ["1"] and kq["so_lac"] == 1
    assert kq["ung_vien"][0]["khop"] == ["fibromyalgia", "gabapentin"] and kq["ung_vien"][0]["loai"] == "Phân tích gộp"


def test_lien_ket_khong_hoi_duoc_la_none_khong_phai_rong():
    tk = frozenset({"x"})
    assert T.lien_ket_moi_hon("9", "rct", 2017, tk, goi=Mang({})) is None
    mang = Mang({"elink.fcgi": {"linksets": [{"linksetdbs": [{"links": [1, 2]}]}]},
                 "esummary.fcgi": _tom({"1": {"error": "e"}, "2": {"error": "e"}})})
    assert T.lien_ket_moi_hon("9", "rct", 2017, tk, goi=mang) is None, "mọi id lỗi ⇒ chưa kiểm được gì"
    mang = Mang({"elink.fcgi": {"linksets": []}})
    assert T.lien_ket_moi_hon("9", "rct", 2017, tk, goi=mang) == {"ung_vien": [], "so_lac": 0}


def test_tim_theo_tu_khoa_noi_ve_hai_tu_khi_bon_tu_khong_ra():
    tieu_de = "Anticholinergic deprescribing interventions for cognitive decline or dementia"
    def es(url):
        return {"esearchresult": {"idlist": [] if "decline" in url else ["7"]}}
    mang = Mang({"esearch.fcgi": es, "esummary.fcgi": _tom({"7": {"pubdate": "2025", "pubtype": ["Randomized Controlled Trial"],
                                                                 "title": "Deprescribing anticholinergic drugs in older patients with cognitive decline"}})})
    kq = T.lien_ket_moi_hon("9", "tu_khoa", 2023, T.tu_khoa_en(tieu_de), goi=mang, tieu_de_goc=tieu_de)
    assert [u["pmid"] for u in kq["ung_vien"]] == ["7"] and kq["ung_vien"][0]["loai"] == "RCT"
    assert "decline" not in kq["cau_tim"] and sum("esearch" in u for u in mang.goi) == 2


def test_tim_mot_nguon_bat_doi_xung_va_bo_trung():
    def lk(pmid, tuyen, nam, tk, tieu_de_goc=""):
        if tuyen == "rct":
            return None
        return {"ung_vien": [{"pmid": "5", "nam": 2025, "tieu_de": "t", "tap_chi": "j", "loai": "RCT", "khop": []}], "so_lac": 2}
    r = T.tim_mot_nguon("1", 2020, "Gabapentin fibromyalgia", ham_lk=lk)
    assert r["do_duoc"] is True and [u["pmid"] for u in r["ung_vien"]] == ["5"] and "RCT tương tự" in r["ly_do"]
    assert r["so_lac"] == 4
    r = T.tim_mot_nguon("1", 2020, "x", ham_lk=lambda *a, **k: None)
    assert r["do_duoc"] is False and r["ung_vien"] == []
    r = T.tim_mot_nguon("1", 2020, "x", ham_lk=lambda *a, **k: {"ung_vien": [], "so_lac": 0})
    assert r["do_duoc"] is True and r["ung_vien"] == [] and "ly_do" not in r


def test_tim_khong_hoi_duoc_nguon_va_dung_som():
    ket, n = T.tim(["1", "2"], ham_nguon=lambda p: None, in_ra=lambda s: None)
    assert n == 0 and all(not r["do_duoc"] for r in ket.values())
    goi = []
    ket, n = T.tim([str(i) for i in range(10)], ham_nguon=lambda p: {}, in_ra=lambda s: None,
                   ham_mot=lambda p, nam, td: goi.append(p) or {"do_duoc": False, "ly_do": "x", "ung_vien": []})
    assert len(goi) == T.DUNG_SAU_LOI_LIEN_TIEP and n == 0
    assert "dừng sớm" in ket["PMID:9"]["ly_do"]


def test_gop_ket_qua_khong_de_ban_da_hoi_duoc_bang_ban_khong_hoi_duoc():
    hom_nay = dt.date(2026, 12, 5)
    cu = {"do_luc": "2026-11-01", "ket": {"PMID:1": {"do_duoc": True, "do_luc": "2026-11-01", "ung_vien": [{"pmid": "9"}]},
                                          "PMID:2": {"do_duoc": True, "do_luc": "2026-11-01", "ung_vien": []}}}
    moi = {"PMID:1": {"do_duoc": False, "ly_do": "NCBI chặn", "ung_vien": []},
           "PMID:2": {"do_duoc": True, "ung_vien": [{"pmid": "8"}]}, "PMID:3": {"do_duoc": False, "ly_do": "x", "ung_vien": []}}
    g = T.gop_ket_qua(cu, moi, hom_nay)
    assert g["ket"]["PMID:1"]["ung_vien"] == [{"pmid": "9"}] and g["ket"]["PMID:1"]["do_luc"] == "2026-11-01"
    assert g["ket"]["PMID:2"]["ung_vien"] == [{"pmid": "8"}] and g["ket"]["PMID:2"]["do_luc"] == "2026-12-05"
    assert g["ket"]["PMID:3"]["do_duoc"] is False and g["do_luc"] == "2026-12-05"
    assert KT.kiem_ung_vien(g) is g


def test_chon_nguon_bo_nguon_moi_tim_tru_khi_lam_lai():
    cds = [CD("A", [M("A", i, "Vấn đề %d khác" % i, "notyet", "low", str(i)) for i in range(1, 5)]
              + [KT.MucVao(slug="A", idx=9, tieu_de="Chỉ DOI", dec="notyet", grade="low", khoa=("DOI", "10.1/x"))])]
    kts = KT.gom_khoang_trong(cds)
    hom_nay = dt.date(2026, 12, 5)
    cu = {"PMID:1": {"do_duoc": True, "do_luc": "2026-12-01"}, "PMID:2": {"do_duoc": False, "do_luc": "2026-12-01"},
          "PMID:3": {"do_duoc": True, "do_luc": "2026-10-01"}}
    chon, chi_doi = T.chon_nguon(kts, cu, hom_nay, 10)
    assert set(chon) == {"2", "3", "4"} and chi_doi == 1
    assert set(T.chon_nguon(kts, cu, hom_nay, 10, lam_lai=True)[0]) == {"1", "2", "3", "4"}
    assert len(T.chon_nguon(kts, cu, hom_nay, 2)[0]) == 2


def test_gan_rut_bai_loi_cong_cu_la_chua_kiem_khong_bao_gio_la_sach():
    ket = {"PMID:1": {"do_duoc": True, "ung_vien": [{"pmid": "9"}, {"pmid": "8"}]}}
    T.gan_rut_bai(ket, ham_rut=lambda p: (_ for _ in ()).throw(RuntimeError("hỏng")))
    assert [u["rut"] for u in ket["PMID:1"]["ung_vien"]] == ["⚠️ chưa kiểm rút bài"] * 2
    ket = {"PMID:1": {"do_duoc": True, "ung_vien": [{"pmid": "9"}, {"pmid": "8"}]}}
    T.gan_rut_bai(ket, ham_rut=lambda p: {"9": "🔴 retracted — notice PMID 1"})
    assert [u["rut"] for u in ket["PMID:1"]["ung_vien"]] == ["🔴 retracted — notice PMID 1", "⚠️ chưa kiểm rút bài"]


def test_kiem_khong_mang_ma_thoat(tmp_path, monkeypatch):
    goc = tmp_path / "goc"
    (goc / "state").mkdir(parents=True)
    assert T.main(["--kiem", "--goc", str(goc)]) == 1
    hom_nay = dt.date.today()
    (goc / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps(
        {"do_luc": hom_nay.isoformat(), "ket": {"PMID:1": {"do_duoc": True, "ung_vien": []}}}), encoding="utf-8")
    assert T.main(["--kiem", "--goc", str(goc)]) == 0
    (goc / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps(
        {"do_luc": hom_nay.isoformat(), "ket": {"PMID:1": {"do_duoc": True, "ung_vien": []},
                                              "PMID:2": {"do_duoc": False, "ung_vien": [], "ly_do": "không hỏi được"}}}),
        encoding="utf-8")
    assert T.main(["--kiem", "--goc", str(goc)]) == 1, "còn nguồn không hỏi được (lượt hôm nay) ⇒ cũ, không tươi 30 ngày"
    cu, mo_ta = T.tinh_trang(json.loads((goc / "state" / KT.TEN_TEP_UNG_VIEN).read_text(encoding="utf-8")), hom_nay)
    assert cu is True and "1 không hỏi được" in mo_ta and "tìm lại" in mo_ta
    (goc / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps(
        {"do_luc": (hom_nay - dt.timedelta(days=T.HAN_NGAY + 1)).isoformat(), "ket": {}}), encoding="utf-8")
    assert T.main(["--kiem", "--goc", str(goc)]) == 1


def test_phong_nen_chi_khi_cu_va_khoa_ngoai_onedrive(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "TEP_KHOA", tmp_path / "khoa" / "tim.khoa")
    lenh = []
    assert T.phong_nen(tmp_path, spawner=lenh.append) is True and lenh[0][-3:] == ["--trong-nen", "--goc", str(tmp_path)]
    assert T.phong_nen(tmp_path, spawner=lenh.append) is False, "khoá còn hiệu lực ⇒ không phóng chồng"
    goc_khoa = str(_nap("tim_ck_kt_goc", "tim_chung_cu_khoang_trong.py").TEP_KHOA)
    assert "OneDrive" not in goc_khoa and goc_khoa.startswith(str(Path.home() / ".cache"))


def test_moi_noi_goi_muc_bang_ma_cua_dashboard_khong_bang_so_thu_tu():
    """Đo 22/12/2026: 32 dashboard có số thứ tự khác mã ITEM ⇒ in số là chỉ người đọc sang nhầm khuyến cáo."""
    m = M(idx=2, ma="ITEM-40", pmid="1", dec="notyet", grade="low")
    assert m.nhan == "ITEM-40" and M(idx=2).nhan == "2"
    cd = CD("A", [m])
    van = "\n".join(KT.muc_chu_de(cd) + KT.trang_de_xuat([cd], KT.gom_khoang_trong([cd]), None))
    assert "[[#^item-40|ITEM-40]]" in van and "[[A]] (ITEM-40)" in van and "Mục 2" not in van


def test_lam_moi_vault_khong_phong_duoi_pytest(monkeypatch, tmp_path):
    goi = []
    monkeypatch.setattr(T.subprocess, "run", lambda *a, **k: goi.append(a))
    T.lam_moi_vault(tmp_path)
    assert goi == []


def test_tu_sua_chua_co_muc_tim_ung_vien_khoang_trong():
    TS = _nap("_ts_kt1205", "tu_sua_chua.py")
    muc = [v for v in TS.VIEC_MAY if "khoảng trống" in v[0]]
    assert len(muc) == 1 and muc[0][1][-1] == "--kiem" and muc[0][2][-1] == "--phong-nen" and muc[0][3] is False
    assert muc[0][1][1] == "tools/tim_chung_cu_khoang_trong.py"
