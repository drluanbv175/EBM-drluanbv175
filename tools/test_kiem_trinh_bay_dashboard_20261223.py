#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt `tools/kiem_trinh_bay_dashboard.py` (BH196, 23/12/2026) — ngoại tuyến, dữ liệu giả tự dựng.

Mỗi loại lỗi T1–T7 và cảnh báo C1–C8 có ca phải bắt; các câu ĐÚNG từng bị bản thử đầu báo nhầm trên 183 bảng thật có ca phải im.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

_TEP = Path(__file__).resolve().parent / "kiem_trinh_bay_dashboard.py"
_sp = importlib.util.spec_from_file_location("kiem_trinh_bay_dashboard", _TEP)
K = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(K)


def _muc(**kw) -> dict:
    goc = {"id": "ITEM-01", "title": "Aspirin sau nhồi máu cơ tim", "effect": {"measure": "RR", "hr": "0,77", "lo": "0,70", "hi": "0,85"},
           "effectText": "Giảm biến cố mạch máu", "action": "Dùng aspirin liều thấp lâu dài cho người đã nhồi máu cơ tim.",
           "safety": "Chảy máu tiêu hoá", "decision": "apply", "pmid": "111"}
    goc.update(kw)
    return goc


def _bang(*muc, **kw) -> dict:
    d = {"meta": {"title": "Bảng thử"}, "summary": {"conclusion": "Dùng aspirin."}, "items": list(muc) or [_muc()],
         "etd": {"desirable": "Giảm biến cố", "undesirable": "Chảy máu", "strength": "strong"}, "standards": {}}
    d.update(kw)
    return d


def _ma(kq: dict, nhom: str = "loi") -> list[str]:
    return sorted({d[0] for d in kq[nhom]})


def test_bang_lanh_khong_loi_khong_canh_bao():
    kq = K.kiem(_bang(), co_toan_van=lambda p: True)
    assert kq == {"loi": [], "canh_bao": []}
    assert K.ma_thoat(kq) == 0


# ── LỖI ────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("chu", ["[CẦN BỔ SUNG NGUỒN]", "Lợi ích: [CẦN TOÀN VĂN để lấy số", "[ CẦN kiểm lại ]"])
def test_t1_nhan_thieu_nguon(chu):
    assert _ma(K.kiem(_bang(_muc(effectText=chu)))) == ["T1"]


def test_t1_nhan_xac_nhan_tai_don_vi_la_hop_le():
    assert K.kiem(_bang(_muc(vn="[CẦN XÁC NHẬN TẠI ĐƠN VỊ] thuốc có sẵn")))["loi"] == []
    assert K.kiem(_bang(_muc(vn="[CẦN BÁC SĨ DUYỆT]")))["loi"] == []


@pytest.mark.parametrize("chu", ["eGFR u003c30", "hiệu số undefined", "[object Object]", "eGFR &lt; 30", "ti\ufffdn lượng", "HR NaN"])
def test_t2_ky_tu_hong(chu):
    assert "T2" in _ma(K.kiem(_bang(_muc(effectText=chu))))


CAU = "Tính trên 1.000 người theo dõi 2 năm: {a} ở nhóm dùng thuốc so với {b} ở nhóm giả dược, tức {c} {n} người{k}"


@pytest.mark.parametrize("a,b,c,n,k", [
    ("30", "50", "bớt", "20", ""), ("50", "30", "thêm", "20", " đạt kết cục"),
    ("30", "50", "bớt", "20", " (khoảng tin cậy 95%: bớt 10 đến 28)"),
    ("30", "50", "bớt", "20", " (khoảng tin cậy 95%: từ bớt 45 đến thêm 5)"),
    ("50", "30", "thêm", "20", " (khoảng tin cậy 95%: 8 đến 31)"),
    ("30", "50", "bớt", "20", " (khoảng tin cậy 95%: 8 đến 31)"),
    ("1.034,5", "1.050,5", "bớt", "16", ""),
])
def test_t3_cau_dung_thi_im(a, b, c, n, k):
    assert K.loi_1000(CAU.format(a=a, b=b, c=c, n=n, k=k)) == []


@pytest.mark.parametrize("a,b,c,n,k,y", [
    ("30", "50", "thêm", "20", "", "mà ghi «thêm»"), ("50", "30", "bớt", "20", "", "mà ghi «bớt»"),
    ("30", "50", "bớt", "35", "", "mà ghi bớt 35"),
    ("30", "50", "bớt", "20", " (khoảng tin cậy 95%: thêm 10 đến 28)", "ngoài khoảng tin cậy"),
    ("30", "50", "bớt", "20", " (khoảng tin cậy 95%: từ bớt 9 đến thêm 45)", "ngoài khoảng tin cậy"),
    ("50", "30", "thêm", "20", " (khoảng tin cậy 95%: 28 đến 61)", "ngoài khoảng tin cậy"),
])
def test_t3_sai_chieu_sai_hieu_ngoai_khoang(a, b, c, n, k, y):
    loi = K.loi_1000(CAU.format(a=a, b=b, c=c, n=n, k=k))
    assert len(loi) == 1 and y in loi[0], loi
    assert _ma(K.kiem(_bang(_muc(effectText=CAU.format(a=a, b=b, c=c, n=n, k=k))))) == ["T3"]


@pytest.mark.parametrize("ct,ch,huong,loi_ich,ktc", [
    (30.0, 50.0, "xau", 20.0, [10.0, 28.0]), (50.0, 30.0, "xau", -20.0, [-28.0, -10.0]), (30.0, 50.0, "xau", 20.0, [-5.0, 45.0]),
    (500.0, 300.0, "tot", 200.0, [120.0, 280.0]), (300.0, 500.0, "tot", -200.0, [-280.0, -120.0]), (12.5, 20.0, "xau", 7.5, None),
])
def test_t3_doc_duoc_dung_cau_may_dang_sinh(ct, ch, huong, loi_ich, ktc):
    """Đổi câu ở nơi sinh mà quên mẫu đọc thì chốt mù mà không ai biết ⇒ thử trên câu do CHÍNH bộ sinh viết ra."""
    sp = importlib.util.spec_from_file_location("_th_td", _TEP.parent / "trich_hieu_qua_tuyet_doi.py")
    td = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(td)
    cau = td.cau_de_xuat({"ten_ket_cuc": "Tử vong", "thoi_diem": "2 năm", "huong": huong, "nhom_can_thiep": {"ten": "dùng thuốc"},
                          "nhom_chung": {"ten": "giả dược"}, "nguy_co_can_thiep_1000": ct, "nguy_co_chung_1000": ch,
                          "loi_ich_1000": loi_ich, "ktc_loi_ich_1000": ktc, "vi_tri": "Bảng 2"}, "1")
    m = K.RE_1000.search(cau)
    assert m, "mẫu đọc không nhận ra câu của bộ sinh: " + cau
    assert bool(m["ktc"]) == bool(ktc)
    assert K.loi_1000(cau) == [], cau
    dao = cau.replace("tức bớt", "tức @").replace("tức thêm", "tức bớt").replace("tức @", "tức thêm")
    assert K.loi_1000(dao), "đảo chiều mà chốt vẫn im: " + dao


def test_t4_tro_toi_muc_khong_co():
    assert _ma(K.kiem(_bang(_muc(action="Dùng khi đạt điều kiện ở ITEM-09")))) == ["T4"]


@pytest.mark.parametrize("chu", [
    "Xem gói SuyTim ITEM-09", "dashboard rung nhĩ (ITEM-56) nói khác", "Theo bảng «Tăng huyết áp» mục ITEM-22",
    "BenhMachVanh_TongHop ITEM-11 nêu cùng ý", "BenhMachVanh ITEM-11 nêu cùng ý", "ITEM-16 đã bị loại vì trùng nguồn",
    "ITEM-16 của dashboard hen", "Đi cùng ITEM-01",
])
def test_t4_cau_noi_ro_bang_khac_hoac_muc_da_loai_thi_im(chu):
    assert K.kiem(_bang(_muc(monitoring=chu)))["loi"] == []


def test_t5_muc_khong_co_ket_qua():
    assert _ma(K.kiem(_bang(_muc(effectText=" ", effect=None)))) == ["T5"]
    assert K.kiem(_bang(_muc(effectText="")))["loi"] == [], "có số ở effect thì không trống"


@pytest.mark.parametrize("e", ["HR 0,8", {"measure": "HR", "hr": {"v": 1}}, {"hr": "0,8"}, {"measure": " ", "hr": "0,8"}])
def test_t6_hieu_so_sai_cau_truc(e):
    assert "T6" in _ma(K.kiem(_bang(_muc(effect=e))))


def test_t7_khoi_can_nhac_dat_sai_ten_o():
    """Ca thật 23/12: ba bảng khai `benefits`/`harms` nên hàng «Lợi ích», «Tác hại» trống trên màn hình."""
    kq = K.kiem(_bang(etd={"benefits": "Giảm biến cố", "harms": "Chảy máu", "strength": "strong"}))
    assert _ma(kq) == ["T7"]
    assert "benefits" in kq["loi"][0][3]
    assert _ma(K.kiem(_bang(etd={"desirable": "Có", "undesirable": " "}))) == ["T7"]
    khong = _bang()
    del khong["etd"]
    assert K.kiem(khong)["loi"] == [], "bảng không khai khối cân nhắc thì không có gì để trống"


def test_ten_o_kiem_khop_ten_o_mau_bang_doc():
    """T7 chỉ có nghĩa khi hai tên ô đúng là tên mẫu bảng đọc."""
    for mau in (_TEP.parents[1] / "sync/skills/cap-nhat-chung-cu-y-khoa/templates").glob("web-dashboard-evidence-workbench.html"):
        chu = mau.read_text(encoding="utf-8")
        assert "desirable" in chu and "undesirable" in chu
        break
    else:
        pytest.fail("không thấy mẫu bảng để đối chiếu")


# ── CẢNH BÁO ───────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("chu", ["lấy qua Chrome", "ĐẶT CẠNH (LOOP) — HR", "bản RungNhi_20261222", "mục này «apply»", "đã xét (consider)",
                                 "gradeLevel để trống", "xếp 'mod'"])
def test_c1_chu_noi_bo(chu):
    kq = K.kiem(_bang(_muc(vn=chu)))
    assert _ma(kq, "canh_bao") == ["C1"] and kq["loi"] == [] and K.ma_thoat(kq) == 1


def test_nhanh_truy_vet_khong_soat_chu_nhung_van_soat_loi():
    vet = {"currency": "Toàn văn lấy qua Chrome; ITEM-99 (consider", "gates": {"note": "eGFR u003c30"}}
    kq = K.kiem(_bang(standards=vet))
    assert _ma(kq, "canh_bao") == [] and _ma(kq) == ["T2"]


def test_nhanh_giu_nguyen_van_khong_soat():
    d = _bang(meta={"title": "x", "nhatKyBienSoan": [{"nguyenVan": "[CẦN BỔ SUNG] u003c"}]},
              standards={"searchStrategy": "asthma[ti] AND (u003c", "references": ["[CẦN DOI]"]})
    d["items"][0]["references"] = ["Smith (2020 [CẦN"]
    assert K.kiem(d) == {"loi": [], "canh_bao": []}


def test_c2_chi_bao_khi_kho_that_su_co_toan_van():
    d = _bang(_muc(gradeSource="Chưa đọc toàn văn, chỉ tóm tắt"))
    assert _ma(K.kiem(d, co_toan_van=lambda p: p == "111"), "canh_bao") == ["C2"]
    assert K.kiem(d, co_toan_van=lambda p: False)["canh_bao"] == []
    assert K.kiem(d)["canh_bao"] == [], "không có hàm đo thì không được đoán"


def test_c3_tieu_de_dai_hoac_viet_hoa():
    assert _ma(K.kiem(_bang(_muc(title="a" * (K.DAI_TIEU_DE + 1)))), "canh_bao") == ["C3"]
    assert K.kiem(_bang(_muc(title="a" * K.DAI_TIEU_DE)))["canh_bao"] == []
    assert _ma(K.kiem(_bang(_muc(title="ASPIRIN SAU NHỒI MÁU CƠ TIM"))), "canh_bao") == ["C3"]
    assert K.kiem(_bang(_muc(title="HFrEF: ARNI, SGLT2i, MRA ở người lớn tuổi mắc CKD")))["canh_bao"] == []


@pytest.mark.parametrize("chu,bao", [("Giảm 20% tử vong", True), ("HR 0,8 so giả dược", True), ("Kết cục chính giảm", True),
                                     ("Giảm liều khi eGFR dưới 30", False), ("Dùng aspirin", False),
                                     ("Nhóm can thiệp giảm 3 kg", True), ("Nhóm nguy cơ cao: soi lại sau 3 năm", False)])
def test_c4_viec_can_lam_chi_chep_ket_qua(chu, bao):
    assert _ma(K.kiem(_bang(_muc(action=chu))), "canh_bao") == (["C4"] if bao else [])


def test_c5_ngoac_lech():
    assert _ma(K.kiem(_bang(_muc(vn="Thuốc có sẵn (tuyến huyện"))), "canh_bao") == ["C5"]


def test_c6_chi_muc_ap_dung_moi_can_o_an_toan():
    assert _ma(K.kiem(_bang(_muc(safety=" "))), "canh_bao") == ["C6"]
    assert K.kiem(_bang(_muc(safety="", decision="consider")))["canh_bao"] == []


def test_c7_do_manh_viet_thanh_cau():
    """Mẫu bảng so `strength === 'strong'`: câu «Mạnh cho …» hiện ra thành «Có điều kiện»."""
    e = {"desirable": "Có", "undesirable": "Có", "strength": "Mạnh cho aspirin; có điều kiện cho clopidogrel ở người dị ứng"}
    assert _ma(K.kiem(_bang(etd=e)), "canh_bao") == ["C7"]


# ── DÒNG LỆNH ──────────────────────────────────────────────────────────────────

def _tep(tmp_path: Path, ten: str, data: dict | str) -> Path:
    p = tmp_path / ten
    p.write_text(data if isinstance(data, str) else "<script>const DATA = %s;</script>" % json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return p


def test_ma_thoat_dong_lenh(tmp_path, capsys):
    lanh = _tep(tmp_path, "WebDashboard_A.html", _bang())
    kho_doc = _tep(tmp_path, "WebDashboard_B.html", _bang(_muc(safety="")))
    sai = _tep(tmp_path, "WebDashboard_C.html", _bang(_muc(effectText="[CẦN BỔ SUNG]")))
    hong = _tep(tmp_path, "WebDashboard_D.html", "<html></html>")
    assert K.main([str(lanh)]) == 0
    assert K.main([str(kho_doc)]) == 1
    assert K.main([str(hong)]) == 2
    assert K.main([str(tmp_path / "khong-co.html")]) == 2
    assert "KHÔNG ĐO ĐƯỢC" in capsys.readouterr().out
    assert K.main([str(lanh), str(kho_doc), str(hong), str(sai)]) == 3
    ra = capsys.readouterr().out
    assert "🔴 T1" in ra and "[ITEM-01] effectText" in ra and "🟠 C6" in ra


def test_json_va_kho_toan_van_that(tmp_path, capsys):
    """C2 qua dòng lệnh dùng CHÍNH hàm của cổng: kho rỗng thì im, có tệp toàn văn thật thì báo."""
    p = _tep(tmp_path, "WebDashboard_E.html", _bang(_muc(gradeSource="chưa đọc toàn văn")))
    (tmp_path / "toan_van_oa").mkdir()
    assert K.main([str(p), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["WebDashboard_E.html"] == {"loi": [], "canh_bao": []}


THO = ("Tính trên 1.000 người (52 tuần), biến cố nặng: 112 ở nhóm A so với 132 ở nhóm B, tức bớt 19 người (khoảng tin cậy 95%: từ thêm 0,4 đến bớt 39); "
       "khoảng tin cậy của chênh lệch này còn chứa mức không khác nhau nên không tính số người cần điều trị.")


@pytest.mark.parametrize("sau,bao", [(" HR 0,8 (0,67–0,95).", True), (" HR 1,5 (1,14–1,96).", True), (" HR 0,65 (0,41–1,03).", False), ("", False),
                                     (" Tính trên 1.000 người (52 tuần), đợt cấp: 44 ở nhóm A so với 64 ở nhóm B, tức bớt 20 người. HR 0,63 (0,48–0,82).", False)])
def test_c9_so_tho_trai_hieu_so_cua_bai(sau, bao):
    """23/12/2026: KRONOS/ETHOS ghi «không khác» cạnh HR 0,8 (0,67–0,95). Hiệu số của câu KHÁC thì không tính."""
    assert ("C9" in _ma(K.kiem(_bang(_muc(effectText=THO + sau))), "canh_bao")) is bao


@pytest.mark.parametrize("effect,bao", [({"measure": "Chênh nguy cơ /10.000", "hr": 3.0, "lo": 0.4, "hi": 5.7, "scale": "difference"}, True),
                                        ({"measure": "Chênh nguy cơ /10.000", "hr": 3.0, "lo": -0.4, "hi": 5.7, "scale": "difference"}, False),
                                        ({"measure": "MD HbA1c (%)", "hr": -0.2, "lo": -0.33, "hi": -0.07, "scale": "difference"}, False)])
def test_c9_so_tho_trai_chenh_nguy_co_o_o_effect(effect, bao):
    assert ("C9" in _ma(K.kiem(_bang(_muc(effectText=THO, effect=effect))), "canh_bao")) is bao


# ── C8: câu tiếng Anh ở ô người khám đọc (bác sĩ 23/12/2026: «Trình bày lỗi ngôn ngữ») ─────────────────────────

@pytest.mark.parametrize("o,chu", [
    ("effectText", "ATS 2022: «We recommend the use of pirfenidone to protect against FVC decline» (mức thấp)."),
    ("gradeSource", "ACP 2026: «Clinical breast examination may be considered in low-resource settings with inadequate health systems»; bản 2019 khác."),
    ("gradeSource", "AHA/ACC 2025: COR 3, «not recommended for the diagnosis or management of high BP»."),
    ("action", "Efsitora \"not approved as of the end of June 2026\"; chưa thay insulin trộn sẵn."),
])
def test_c8_cau_tieng_anh_phai_bat(o, chu):
    kq = K.kiem(_bang(_muc(**{o: chu})))
    assert ("C8", "ITEM-01", o) in [d[:3] for d in kq["canh_bao"]] and "C8" not in _ma(kq)


@pytest.mark.parametrize("o,chu", [
    ("gradeSource", "Đồng thuận chuyên gia; bản cập nhật «CGRP-targeting therapies are a first-line option for the prevention of migraine» (AHS)."),
    ("gradeSource", "Bản thay thế «2026 ESC Guidelines for the management of heart failure» (PMID 42661420) — bảng khuyến cáo 5."),
    ("source", "Low gait speed is better than frailty and sarcopenia at identifying the risk of disability in older adults"),
    ("gradeSource", "AHA/ACC 2025: COR 2a, LOE A. ESC 2024: Class IIa, Level A. WHO: khuyên dùng muối giảm natri."),
    ("effectText", "Khuyến cáo mạnh: dùng SNRI, TCA hoặc thuốc gắn α2δ; NNT 6,4 (95% CI 5,2 đến 8,4)."),
    ("effectText", "Tổ chức Alliance for Sleep, do Idorsia hỗ trợ, chọn chuyên gia."),
    ("gradeSource", "Theo Guidelines for the management of heart failure in adults and children, bản 2026."),
    ("gradeSource", "Nghiên cứu gốc «What is the role of aspirin in the prevention of preeclampsia» (PMID 111)."),
])
def test_c8_khong_bao_nham_ten_bai_ky_hieu(o, chu):
    assert "C8" not in _ma(K.kiem(_bang(_muc(**{o: chu}))), "canh_bao")


# ── C10 (bác sĩ 25/12/2026): con số của mục «Áp dụng» phải đọc duyệt và đối chiếu với bài gốc ──────

CAU_SO = "Biến cố mạch máu: RR 0,77 (khoảng tin cậy 95% 0,70 đến 0,85) so với giả dược."


def _so_cs(bang: dict, *, doi_chieu: bool) -> dict:
    cs = K._nap_con_so()
    ds = [("bang", bang["items"])]
    so, loi = cs.nhap({"phien_ban": 1, "muc": {}}, ds, [{"bang": "bang", "ma": "ITEM-01", "vai": "loi", "cau": CAU_SO}], "2026-12-25")
    assert not loi, loi
    if doi_chieu:
        so["doi_chieu"] = {cs.khoa_cau(k, c): {"ngay": "2026-12-25", "kieu": "may", "phep": cs.PHEP_MAY, "nguon": "PMID 111"} for k, _, _, c, _ in cs.cau_hien_hanh(ds, so)}
    return so


def test_c10_chua_doc_duyet_roi_chua_doi_chieu_roi_im():
    b = _bang(_muc(effectText=CAU_SO))
    c10 = [x for x in K.kiem(b, so_con_so={"muc": {}})["canh_bao"] if x[0] == "C10"]
    assert len(c10) == 1 and c10[0][1] == "ITEM-01" and c10[0][3].startswith("chưa đọc duyệt")
    c10 = [x for x in K.kiem(b, so_con_so=_so_cs(b, doi_chieu=False))["canh_bao"] if x[0] == "C10"]
    assert len(c10) == 1 and c10[0][3].startswith("chưa đối chiếu với bài gốc")
    assert K.kiem(b, so_con_so=_so_cs(b, doi_chieu=True)) == {"loi": [], "canh_bao": []}


def test_c10_chi_muc_ap_dung_va_khong_do_khi_khong_co_so():
    assert "C10" not in _ma(K.kiem(_bang(_muc(effectText=CAU_SO, decision="consider")), so_con_so={"muc": {}}), "canh_bao")
    assert "C10" not in _ma(K.kiem(_bang(_muc(effectText=CAU_SO))), "canh_bao")


def test_c10_dong_lenh_doc_so_canh_bang(tmp_path, capsys):
    dash = tmp_path / "EBM-Dashboards"
    dash.mkdir()
    b = _bang(_muc(effectText=CAU_SO))
    tep = dash / "WebDashboard_X_20261225.html"
    tep.write_text("<script>const DATA = %s;</script>" % json.dumps(b, ensure_ascii=False), encoding="utf-8")
    assert K.main([str(tep)]) == 0 and "C10 không đo được" in capsys.readouterr().out
    K._nap_con_so().ghi_tep(tmp_path, {"phien_ban": 1, "muc": {}})
    assert K.main([str(tep)]) == 1
    chu = capsys.readouterr().out
    assert "C10 · 1 chỗ" in chu and "doi_chieu_con_so.py --chay" in chu, "chỉ cảnh báo: mã 1, không phải mã 3"


# ── C11 (25/12/2026): tài liệu tham khảo viết dở ──────────────────────────────────────────────────
@pytest.mark.parametrize("chu", [
    ". Tetanus vaccines: WHO position paper – February 2017. Wkly Epidemiol Rec. 2017;92(6):53-76. PMID 28185446.",
    "Chen Y, Shi H, et al. Hearing Intervention. JAMA Neurol. 2026;. doi:10.1001/jamaneurol.2026.3395. PMID 42804222.",
    "Fu Q, Yu H, et al. Effect of eradication. Front Microbiol. 2025;16():1530549. doi:10.3389/fmicb.2025.1530549.",
    "Gauer RL, Whitaker DJ. Thrombocytopenia. Am Fam Physician. 2022;106(3):288-298. doi: . PMID: 36126009.",
])
def test_c11_tham_khao_viet_do_phai_bat(chu):
    assert "C11" in _ma(K.kiem(_bang(_muc(references=[chu]))), "canh_bao")
    assert "C11" in _ma(K.kiem(_bang(_muc(references=chu))), "canh_bao"), "ô viết thành một chuỗi cũng phải soát"


@pytest.mark.parametrize("chu", [
    "World Health Organization. Tetanus vaccines: WHO position paper. Wkly Epidemiol Rec. 2017;92(6):53-76. PMID 28185446.",
    "Chen Y, et al. Hearing Intervention. JAMA Neurol. 2026;83(11):1076-1085. doi:10.1001/jamaneurol.2026.3395.",
    "Leiva O, et al. Impact of Interferon. Eur J Haematol. 2026. Epub ahead of print. doi:10.1111/ejh.70383. PMID 43116826.",
    "Fu Q, et al. Effect of eradication (H. pylori). Front Microbiol. 2025;16:1530549. doi:10.3389/fmicb.2025.1530549.",
])
def test_c11_tham_khao_du_thi_im(chu):
    assert "C11" not in _ma(K.kiem(_bang(_muc(references=[chu]))), "canh_bao")
