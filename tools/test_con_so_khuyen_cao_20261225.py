#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Con số của từng khuyến cáo (BH207, 25/12/2026): trung thực với nguồn, đúng nhãn, không để câu trống. Fixture tự dựng, không mạng, không PII."""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str):
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, TOOLS / (ten + ".py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


CS = _nap("con_so_khuyen_cao")
DCS = _nap("doi_chieu_con_so")
CAU = "Tính trên 1.000 người (3 năm), nhập viện: 100 ở nhóm thuốc so với 150 ở nhóm giả dược, tức bớt 50 người (khoảng tin cậy 95%: bớt 30 đến 70)."


def _it(ma="ITEM-01", dec="apply", design="Thử nghiệm ngẫu nhiên có đối chứng", ket="", **k):
    return {"id": ma, "title": "Khuyến cáo %s" % ma, "decision": dec, "design": design, "effectText": ket, "pmid": "11111111", **k}


def _hr(hr, lo, hi, **k):
    return {"measure": "HR", "hr": hr, "lo": lo, "hi": hi, **k}


def _so(ds, ban_ghi, doi=()):
    so, loi = CS.nhap({"phien_ban": 2, "muc": {}}, ds, ban_ghi, "2026-12-25")
    assert not loi, loi
    if doi == "het":
        so["doi_chieu"] = {CS.khoa_cau(k, c): {"ngay": "2026-12-25", "kieu": "may", "phep": 2, "nguon": "x"} for k, _, _, c, _ in CS.cau_hien_hanh(ds, so)}
    return so


# ───────────────────────────── nhãn và câu hiện ra ─────────────────────────────
def test_chi_goi_la_loi_ich_khi_da_doi_chieu_voi_bai_goc():
    ds = [("A_20261225", [_it(ket=CAU)])]
    bg = [{"bang": "A_20261225", "ma": "ITEM-01", "vai": "loi", "cau": CAU}]
    chua = CS.dong(ds[0][1][0], _so(ds, bg))
    assert chua["hang"][0][0] == CS.NHAN_CHUA_DOC and CS.CHUA_DOI_CHIEU in chua["hang"][0][1]
    xong = CS.dong(ds[0][1][0], _so(ds, bg, "het"))
    assert xong["hang"][0][0] == "Lợi ích đo được" and CS.CHUA_DOI_CHIEU not in xong["hang"][0][1] and xong["loi"] == "tuyet_doi"


def test_khong_con_cau_trong_moi_muc_ap_dung_deu_noi_ro():
    ds = [("A_20261225", [_it(ket="Khuyến cáo mạnh dùng thuốc A cho người bệnh có triệu chứng."), _it("ITEM-02", dec="consider", ket="x")])]
    r = CS.gan(ds, {"muc": {}})["A_20261225"]
    assert r[1] is None, "chỉ gắn cho mục «Áp dụng»"
    nhan, chu, nguon = r[0]["hang"][0]
    assert nhan == CS.NHAN_CO_SO and chu.startswith("Khuyến cáo mạnh dùng thuốc A") and "chưa ghi con số lợi ích của riêng khuyến cáo này" in chu
    assert "Hồ sơ chưa có con số" not in chu and nguon is None


@pytest.mark.parametrize("vai,nhan", [("hai", "Nguy cơ đo được"), ("cx", "Độ chính xác đo được"), ("nen", "Con số cần biết"), ("kq", "Kết quả so sánh")])
def test_nguy_co_va_do_chinh_xac_khong_bi_goi_la_loi_ich(vai, nhan):
    ket = "Độ nhạy 91% ở 500 người bệnh."
    ds = [("A_20261225", [_it(ket=ket)])]
    r = CS.dong(ds[0][1][0], _so(ds, [{"bang": "A_20261225", "ma": "ITEM-01", "vai": vai, "cau": ket}], "het"))
    assert r["hang"][0][0] == nhan and r["loi"] == "khong"


def test_so_o_nghien_cuu_nen_neu_ten_va_lien_ket_dung_muc():
    nen = _it("ITEM-02", dec="consider", ket=CAU)
    ds = [("A_20261225", [_it(ket="Khuyến cáo mạnh.", design="Guideline"), nen])]
    so = _so(ds, [{"bang": "A_20261225", "ma": "ITEM-01", "vai": "khong", "nen": [{"bang": "A_20261225", "ma": "ITEM-02", "vai": "loi", "cau": CAU}]}], "het")
    ds2 = CS.gan(ds, so)["A_20261225"][0]
    assert ds2["loai"] == "nen" and ds2["hang"][0][0] == CS.NHAN_NEN
    (nhan, chu), = CS.hang_md({"_con_so": ds2}, str)
    assert chu.endswith("Nguồn số: Khuyến cáo ITEM-02 [[A_20261225#^item-02|mở mục]].")
    assert CS.gan([("A_20261225", [ds[0][1][0], {**nen, "effectText": CAU + " Đã sửa."}])], so)["A_20261225"][0]["loai"] == "khong", \
        "nội dung nghiên cứu nền đổi thì không trích lại chữ cũ"


def test_nen_mat_mot_van_giu_cac_nen_con_lai_va_nguy_co_co_nhan_rieng():
    mat, hai = _it("ITEM-02", dec="consider", ket=CAU), _it("ITEM-03", dec="consider", ket="Chảy máu nặng 3,2% ở nhóm thuốc so với 1,1% ở nhóm giả dược.")
    ds = [("A_20261225", [_it(ket="Khuyến cáo mạnh.", design="Guideline"), mat, hai])]
    so = _so(ds, [{"bang": "A_20261225", "ma": "ITEM-01", "vai": "khong", "nen": [
        {"bang": "A_20261225", "ma": "ITEM-02", "vai": "loi", "cau": CAU}, {"bang": "A_20261225", "ma": "ITEM-03", "vai": "hai", "cau": hai["effectText"]}]}], "het")
    r = CS.gan([("A_20261225", [ds[0][1][0], {**mat, "effectText": "Đã viết lại."}, hai])], so)["A_20261225"][0]
    assert [n for n, _, _ in r["hang"]] == [CS.NHAN_NEN + " (nguy cơ)"] and "3,2%" in r["hang"][0][1] and r["loi"] == "khong"


def test_quan_sat_la_moi_lien_quan_khong_phai_loi_ich():
    ds = [("A_20261225", [_it(design="Nghiên cứu đoàn hệ hồi cứu", ket="Tử vong thấp hơn.", effect=_hr(0.69, 0.52, 0.92))])]
    so = _so(ds, [{"bang": "A_20261225", "ma": "ITEM-01", "vai": "loi", "ket_cuc": "tử vong mọi nguyên nhân"}], "het")
    r = CS.dong(ds[0][1][0], so)
    nhan, chu, _ = r["hang"][0]
    assert nhan == CS.NHAN_LIEN_QUAN and CS.CAU_LIEN_QUAN in chu and "tử vong mọi nguyên nhân" in chu and "0,69" in chu and r["loi"] == "khong"


# Hướng dẫn, phân tích gộp dẫn số từ đoàn hệ hay từ mô hình (27 câu có thật từng mang nhãn «Lợi ích đo được», 25/12/2026)
QS = "Các nghiên cứu quan sát thấy tử vong thấp hơn 22% ở nhóm dùng thuốc: HR 0,78 (0,65–0,93)."


def _mot(ket=QS, vai="loi", design="Guideline", cau=None, **k):
    o = {x: k.pop(x) for x in ("nguon_so",) if x in k}
    ds = [("A", [_it(ket=ket, design=design, **k)])]
    return ds, {"bang": "A", "ma": "ITEM-01", "vai": vai, "cau": ket if cau is None else cau, **o}


@pytest.mark.parametrize("khai,nhan,cau", [
    ("quan_sat", "Mối liên quan đo được", "nghiên cứu quan sát: chưa chứng minh được khác biệt là do điều trị"),
    ("mo_hinh", "Con số ước tính", "không phải kết quả đo trực tiếp ở người bệnh"),
])
@pytest.mark.parametrize("vai", ["loi", "kq"])
def test_so_quan_sat_va_mo_hinh_trong_huong_dan_khong_goi_la_loi_ich(khai, nhan, cau, vai):
    ds, b = _mot(vai=vai, nguon_so=khai)
    r = CS.dong(ds[0][1][0], _so(ds, [b], "het"))
    assert r["hang"][0][0] == nhan and cau in r["hang"][0][1] and r["hang"][0][1].count("ước tính bằng mô hình") <= 1 and r["loi"] == "khong"


def test_khai_thu_nghiem_thi_van_la_loi_ich_khong_kem_cau_canh_bao():
    ds, b = _mot("Trong thử nghiệm, tử vong giảm: HR 0,78 (0,65–0,93); nghiên cứu quan sát cùng chiều.", nguon_so="thu_nghiem")
    r = CS.dong(ds[0][1][0], _so(ds, [b], "het"))
    assert r["hang"][0][0] == "Lợi ích đo được" and "chưa chứng minh" not in r["hang"][0][1] and r["loi"] == "tuong_doi"


def test_nguy_co_khong_doi_nhan_theo_nguon_so():
    ds, b = _mot("Nghiên cứu quan sát: chảy máu nặng 3,2% ở nhóm thuốc.", vai="hai", nguon_so="quan_sat")
    r = CS.dong(ds[0][1][0], _so(ds, [b], "het"))
    assert r["hang"][0][0] == "Nguy cơ đo được"


def test_muc_doan_he_khong_khai_thanh_thu_nghiem_duoc():
    ds, b = _mot("Tử vong thấp hơn 22% ở nhóm dùng thuốc.", design="Nghiên cứu đoàn hệ")
    r = CS.dong(ds[0][1][0], _so(ds, [b], "het"))
    assert r["hang"][0][0] == CS.NHAN_LIEN_QUAN and r["hang"][0][1].count(CS.CAU_LIEN_QUAN) == 1
    for khai, mau in (("thu_nghiem", "không khai «thu_nghiem» được"), ("linh_tinh", "lạ «linh_tinh»")):
        so, loi = CS.nhap({"muc": {}}, ds, [{**b, "nguon_so": khai}], "2026-12-25")
        assert len(loi) == 1 and mau in loi[0] and so == {"muc": {}}
    so = _so(ds, [b], "het")
    next(iter(so["muc"].values()))["nguon_so"] = "thu_nghiem"
    assert CS.dong(ds[0][1][0], so)["hang"][0][0] == CS.NHAN_LIEN_QUAN, "sổ bị sửa tay cũng không nâng được đoàn hệ thành lợi ích"
    so = _so(ds, [{**b, "nguon_so": "mo_hinh"}], "het")
    assert CS.dong(ds[0][1][0], so)["hang"][0][0] == "Con số ước tính"


@pytest.mark.parametrize("sua,do", [
    ({}, True), ({"vai": "kq"}, True), ({"vai": "hai"}, False), ({"vai": "nen"}, False), ({"nguon_so": "quan_sat"}, False),
    ({"ket": "Tử vong thấp hơn 22%."}, False), ({"ket": "Theo mô hình, tránh được 6,7 ca."}, True), ({"ket": "Ước tính bằng mô hình: 6,7 ca."}, True),
    ({"ket": "Tử vong thấp hơn 22%.", "gradeSource": "Dữ liệu từ cohort lớn"}, True), ({"ket": "Tử vong thấp hơn 22%.", "rob": "Chủ yếu nghiên cứu hồi cứu"}, True),
    ({"ket": "Tử vong thấp hơn 22%.", "title": "Dữ liệu sổ bộ quốc gia"}, True), ({"ket": "Tử vong thấp hơn 22%.", "design": "Phân tích gộp 5 nghiên cứu bệnh-chứng"}, True),
    ({"design": "RCT", "ket": "Nghiên cứu đoàn hệ mở rộng: tử vong thấp hơn 22%."}, False),
    ({"ket": "Tử vong thấp hơn 22%. Nghiên cứu quan sát cùng chiều.", "cau": "Tử vong thấp hơn 22%."}, True),
])
def test_ho_so_co_dau_hieu_ma_chua_khai_nguon_so_thi_so_tu_choi(sua, do):
    ds, b = _mot(**sua)
    so, loi = CS.nhap({"muc": {}}, ds, [b], "2026-12-25")
    assert bool(loi) is do and (not do or "thêm ô «nguon_so»" in loi[0])


def test_ban_ghi_nen_cung_phai_khai_va_mang_dung_nhan():
    cha, nen = _it(ket="Khuyến cáo mạnh.", design="Guideline"), _it("ITEM-02", dec="consider", ket=QS, design="Phân tích gộp")
    ds, n = [("A", [cha, nen])], {"bang": "A", "ma": "ITEM-02", "vai": "loi", "cau": QS}
    b = {"bang": "A", "ma": "ITEM-01", "vai": "khong"}
    assert "thêm ô «nguon_so»" in CS.nhap({"muc": {}}, ds, [{**b, "nen": [n]}], "2026-12-25")[1][0]
    so = _so(ds, [{**b, "nen": [{**n, "nguon_so": "quan_sat"}]}], "het")
    r = CS.gan(ds, so)["A"][0]
    assert r["loi"] == "khong" and "chưa chứng minh được khác biệt là do điều trị" in r["hang"][0][1]
    assert CS.kiem_so(so, ds) == []
    next(iter(so["muc"].values()))["nen"][0].pop("nguon_so")
    assert any("thêm ô «nguon_so»" in x for x in CS.kiem_so(so, ds)), "gỡ ô nguồn số khỏi sổ thì chốt phải đỏ"


def test_bao_so_tho_chi_o_nghien_cuu_quan_sat():
    assert CS.bao_so_tho(_it(design="Cohort", ket=CAU)) == CS.CAU_SO_THO
    assert CS.bao_so_tho(_it(ket=CAU)) == "" and CS.bao_so_tho(_it(design="Phân tích gộp nghiên cứu đoàn hệ", ket=CAU)) == ""
    assert CS.bao_so_tho(_it(design="Cohort", ket="Tỷ lệ mắc 5 trên 1.000 người-năm.")) == "", "tỷ suất người-năm không phải câu tính từ số ca thô"


# ───────────────────────────── luật trung thực khi nhập ─────────────────────────────
@pytest.mark.parametrize("it,cau,mau", [
    (_it(design="Cohort", ket=CAU), CAU, "nghiên cứu quan sát"),
    (_it(ket=CAU), "Giảm 90% tử vong.", "nguyên văn"),
    (_it(ket=CAU.replace("bớt 50", "bớt 60")), CAU.replace("bớt 50", "bớt 60"), "không tự khớp"),
    (_it(ket="Tức bớt 50 người trên 1.000, NNT 7."), "", "không nêu câu"),
    (_it(ket="150 so với 100 trên 1.000, tức bớt 50 người, NNT 7."), "150 so với 100 trên 1.000, tức bớt 50 người, NNT 7.", "NNT"),
])
def test_nhap_tu_choi_cau_trai_luat(it, cau, mau):
    so, loi = CS.nhap({"muc": {}}, [("A", [it])], [{"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": cau}], "2026-12-25")
    assert len(loi) == 1 and mau in loi[0] and so == {"muc": {}}, "có lỗi thì sổ giữ nguyên"


def test_mot_ban_ghi_sai_thi_ca_lo_khong_vao_so():
    ds = [("A", [_it(ket=CAU), _it("ITEM-02", ket=CAU)])]
    dung = {"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": CAU}
    so, loi = CS.nhap({"muc": {}}, ds, [dung, {**dung, "ma": "ITEM-02", "cau": "Giảm 90% tử vong."}], "2026-12-25")
    assert len(loi) == 1 and so == {"muc": {}}


def test_kiem_so_bat_so_bi_sua_tay():
    ds = [("A", [_it(ket=CAU)])]
    so = _so(ds, [{"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": CAU}])
    assert CS.kiem_so(so, ds) == []
    next(iter(so["muc"].values()))["cau"] = CAU.replace("100 ở nhóm", "90 ở nhóm")
    assert any("nguyên văn" in x for x in CS.kiem_so(so, ds))


def test_noi_dung_doi_thi_muc_rung_khoi_so_va_lo_ra():
    ds = [("A", [_it(ket=CAU)])]
    so = _so(ds, [{"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": CAU}], "het")
    assert CS.do(ds, so)["cho_doc"] == 0 and CS.cau_do(CS.do(ds, so)).startswith("✓")
    moi = [("A", [_it(ket=CAU.replace("(3 năm)", "(5 năm)"))])]
    assert CS.do(moi, so)["cho_doc"] == 1 and CS.cau_do(CS.do(moi, so)).startswith("🟠")


def test_van_tay_doi_khi_doi_chieu_them():
    ds = [("A", [_it(ket=CAU)])]
    bg = [{"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": CAU}]
    assert CS.van_tay(_so(ds, bg)) != CS.van_tay(_so(ds, bg, "het")) and CS.van_tay(None) == ""


@pytest.mark.parametrize("vao,ra", [
    ("HR 1.58 (1.29–1.95)", "HR 1,58 (1,29–1,95)."), ("77.000 người bệnh", "77.000 người bệnh."), ("mục 5.1 của nhãn", "Mục 5.1 của nhãn."),
    ("giảm 0.250 điểm", "Giảm 0,250 điểm."), ("giảm 26% (đã đọc toàn văn)", None), ("HR 0,8 (ITEM-12)", "HR 0,8."),
])
def test_chu_hien_ra_dau_phay_va_khong_con_chu_noi_bo(vao, ra):
    t = CS.trinh_bay(vao)
    assert (t == ra) if ra else ("đã đọc toàn văn" not in t)


def test_so_hong_thi_khong_ghi_de(tmp_path, monkeypatch, capsys):
    (tmp_path / "EBM-Dashboards").mkdir()
    tep = tmp_path / "EBM-Dashboards" / CS.TEN_SO
    tep.write_text("{hỏng", encoding="utf-8")
    monkeypatch.setattr(CS, "_bang_hien_hanh", lambda g: [("A", [_it(ket=CAU)])])
    bg = tmp_path / "bg.json"
    bg.write_text(json.dumps([{"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": CAU}]), encoding="utf-8")
    assert CS.main(["--goc", str(tmp_path), "--ghi", str(bg)]) == 3 and tep.read_text(encoding="utf-8") == "{hỏng"
    tep.unlink()
    assert CS.main(["--goc", str(tmp_path), "--ghi", str(bg)]) == 0 and len(CS.doc_so(tmp_path)["muc"]) == 1


# ───────────────────────────── đối chiếu với bài gốc ─────────────────────────────
@pytest.mark.parametrize("cau,goc,con", [
    ("HR 0,72 (0,60–0,87)", "hazard ratio 0·72 (95% CI 0·60 to 0·87)", []),
    ("HR 0,72 (0,60–0,87)", "hazard ratio 0.74 (0.60-0.87)", ["0,72"]),
    ("ở 5.441 người", "5,441 patients", []), ("ở 5.441 người", "5 441 patients", []), ("ở 5.441 người", "15,441 patients", ["5.441"]),
    ("giảm 21%", "HR 0.79", []), ("giảm 21%", "HR 0.78", ["21"]), ("tăng 49%", "RR 1.49", []), ("độ nhạy 26,4%", "sensitivity 0.264", []),
    ("ở 21 người", "HR 0.79", ["21"]), ("số 25 người", "0.25 and 125 and 2.25", ["25"]), ("tỷ lệ 17%", "17.5% vs 3%", ["17"]),
    ("Theo dõi 12 tuần ngày 25/12/2026, năm 2024, mục 5.1, khoảng tin cậy 95%", "", []),
])
def test_tim_tung_con_so_trong_chu_goc(cau, goc, con):
    assert DCS.thieu(cau, DCS.chuan_goc(goc)) == con


def _kho(tmp_path, toan_van="", tom_tat=None):
    k = tmp_path / "EBM-Dashboards" / "toan_van_oa"
    k.mkdir(parents=True)
    if toan_van:
        (k / "PMID-11111111_PMC9.xml").write_text("<article><p>%s</p></article>" % toan_van, encoding="utf-8")
    goi = []
    kho = DCS.Kho(tmp_path, lay_tom_tat=lambda pm: goi.append(pm) or (tom_tat or ""))
    return kho, goi


# Hai con số sai thật mà phép 1 cho qua ngày 25/12/2026, chép theo đúng chữ của bài
EMPEROR = "The primary outcome occurred in 361 of 1863 patients (19.4%) in the empagliflozin group and in 462 of 1867 patients (24.7%) in the placebo group (hazard ratio, 0.75; 95% CI, 0.65 to 0.86). Change 0.25 (0.1)."
OPTIMAS = ("3.1. Stroke Scales. The primary outcome occurred in 59 (3·3%) of 1814 participants in the early group and 59 (3·3%) of 1807 in the delayed group"
           " (adjusted risk difference 0·000, 95% CI -0·011 to 0·012). Median time 3.1 days; 0.33 mg.")


@pytest.mark.parametrize("cau,goc,con", [
    ("19,4% so với 24,8%, HR 0,75 (khoảng tin cậy 95%: 0,65–0,86)", EMPEROR, ["24,8", "19,4 ~ 24,8"]),
    ("19,4% so với 24,7%, HR 0,75 (khoảng tin cậy 95%: 0,65–0,86)", EMPEROR, []),
    ("Kết cục 3,3% (sớm) so với 3,1% (muộn)", OPTIMAS, ["3,3 ~ 3,1"]),
    ("Kết cục 3,3% (sớm) so với 3,3% (muộn)", OPTIMAS, []),
    ("HR 0,72 (0,60–0,87)", "HR 0.72 (0.55-0.95) for death." + " filler" * 60 + " HR 0.91 (0.60-1.20)." + " filler" * 60 + " 0.87", ["0,72 ~ 0,60 ~ 0,87"]),
    ("tỷ số 0,87 (0,75–1,00)", "rate ratio 0·868 [95% CI 0·753–1·002], a sentence long enough to count", []),
    ("tỷ số 0,87 (0,75–1,00)", "rate ratio 0·9 [95% CI 0·8–1·0], a sentence long enough to count as one", ["0,87", "0,75", "0,87 ~ 0,75 ~ 1,00"]),
    ("OR 3,08 (2,89–3,29)", "age over 70 (OR=3.08, 95% CI=[2.89,3.29], P <0.00001), long enough text", []),
    ("100 ở nhóm thuốc so với 150 ở nhóm giả dược trên 1.000 người", "10.0% with drug and 15.0% with placebo, a sentence long enough", []),
    ("HR 0,72 (0,60–0,87)", "HR 0.72 at 10, 20, 30 and 40 weeks (0.60 to 0.87), a sentence long enough", ["0,72 ~ 0,60 ~ 0,87"]),        # xen nhiều số
    ("HR 0,72 (0,60–0,87)", "HR 0.72 (P=0.01) at 5 years (0.60 to 0.87), a sentence long enough", ["0,72 ~ 0,60 ~ 0,87"]),                # xen hai số là đã quá
    ("HR 0,72 (0,60–0,87)", "HR 0.72 (P=0.01; 95% CI 0.60 to 0.87), a sentence long enough", []),                                          # xen một trị số p
    ("Trên 1.000 người mỗi năm: 1,2 ca (0,6–1,7)", "incidence 0.12/100 PY; 95% CI, 0.06-0.17, a sentence long enough", []),                # «Trên» viết hoa
    ("90,32% (85,12–95,52)", "rates were 90.32% (189 of 213; 95% CI 85.12 to 95.52), a sentence long enough", []),                         # cỡ mẫu «a of b»
    ("HR 0,72 (0,60–0,87)", "HR 0.72." + " filler" * 40 + " Another estimate (0.60 to 0.87).", ["0,72 ~ 0,60 ~ 0,87"]),                  # ước lượng ở đoạn khác
    ("HR 0,72 (0,60–0,87)", "HR 0.72 with lower bound 0.60." + " filler" * 40 + " 0.87 elsewhere.", ["0,72 ~ 0,60 ~ 0,87"]),            # hai đầu cách xa nhau
    ("19,4% so với 24,7%", "19.4% of patients." + " filler" * 60 + " 24.7% of women.", ["19,4 ~ 24,7"]),                                  # hai vế ở hai đoạn
    ("Kết cục 3,3% (sớm) so với 3,3% (muộn)", "The outcome was 3.3% in the early group, not reported in the other group.", ["3,3 ~ 3,3"]),  # một lần gặp không là hai
    ("Điểm 3,3 (sớm) so với 3,1 (muộn)", "3.1. Stroke Scales. The mean score was 3.3 points in the early group.", ["3,3 ~ 3,1"]),       # số thứ tự đề mục
    ("RR 1,06 (0,94–1,12)", "risk ratio 1.06, 95% CI 0.94-1.12. Sub-group analysis found more, a sentence long enough", []),           # số cuối câu
    ("chênh −0,10 (−1,18 đến 0,97)", "mean difference, -0.10 ml per minute per 1.73 m 2 per year [95% CI, -1.18 to 0.97]; P=0.85, long enough", []),   # số của đơn vị
    ("chênh −0,10 (−1,18 đến 0,97)", "difference, -0.10 ml per minute per 1.73 m 2 (P=0.85) [95% CI, -1.18 to 0.97], a sentence long enough", []),
    ("VO₂ 3,46 (1,20–5,71)", "USMD = 3.46 ml.kg -1 .min -1 , 95% confidence interval: 1.20 to 5.71, P = .003, long enough", []),
    ("90,32% (85,12–95,52)", "rates were 90.32% (112/124, 95% confidence interval [CI]: 85.12%-95.52%) and 81.45%", []),                       # cỡ mẫu
    ("26,4% (thuốc) so với 31,2% (chứng)", "proportions were 0.264 and 0.312 respectively, a sentence long enough", []),                # bài viết phân số
])
def test_ca_cum_so_phai_dung_canh_nhau_trong_bai(tmp_path, cau, goc, con):
    kho, _ = _kho(tmp_path, tom_tat=goc)
    assert DCS.doi_chieu(cau, _it(), kho)[0] == con


@pytest.mark.parametrize("cau,cum", [
    ("Tử vong 5,4% với TAVI so với 10,0% với phẫu thuật (HR 0,53; khoảng tin cậy 95% 0,35–0,79)", ["5,4 ~ 10,0", "0,53 ~ 0,35 ~ 0,79"]),
    ("Người 65–75 tuổi, 20 mg so với 40 mg, theo dõi 2019 so với 2024", []),
    ("SMD −0,11 [−0,25; 0,03]", ["0,11 ~ 0,25 ~ 0,03"]),
    ("Từ mức 3,0 đưa cholesterol về 1,4–1,8 mmol/L", []),
    ("Người có INR 1,5 cần đạt đích 2,0–3,0", []),                                           # khoảng đích không đứng trong ngoặc
    ("Nhồi máu cơ tim tăng 6,05 lần trong 7 ngày đầu (khoảng tin cậy 95% 3,86–9,50)", ["6,05 ~ 3,86 ~ 9,50"]),
    ("muộn 1–5 năm 16,09 (9,00–22,00)", ["16,09 ~ 9,00 ~ 22,00"]),
    ("thời gian nằm viện ngắn hơn 3,5 ngày (2,1–4,9)", ["3,5 ~ 2,1 ~ 4,9"]),
    ("eGFR tăng 4,72 mL/phút/1,73 m² (0,67–8,82)", ["4,72 ~ 0,67 ~ 8,82"]),
    ("HR 0,95 (0,65–0,86) năm 2024", ["0,95 ~ 0,65 ~ 0,86"]),                               # ước lượng ngoài khoảng vẫn phải lộ ra
    ("Tính trên 1.000 người (theo dõi 2,2–3,8 năm; đợt 10/2015–9/2018)", []),
    ("gấp 2,5 lần sau 14 ngày (3,1–4,9)", ["2,5 ~ 3,1 ~ 4,9"]),                             # không số nào trong khoảng: số gần nhất không phải thời gian
    ("lọc cầu thận dưới 60 mL/phút/1,73 m² (0,67–8,82)", ["60 ~ 0,67 ~ 8,82"]),            # diện tích da không phải ước lượng
    ("giảm ho 0,33 (0,05–0,61); chất lượng sống 0,39 (−0,51 đến 1,29)", ["0,33 ~ 0,05 ~ 0,61", "0,39 ~ 0,51 ~ 1,29"]),         # khoảng vắt qua 0
    ("sức cơ 0,90, điểm đau −1,2 (−1,5 đến −0,8)", ["1,2 ~ 1,5 ~ 0,8"]),
    ("đau giảm 1,2 điểm với liều 0,5 (−1,5 đến −0,8)", ["1,2 ~ 1,5 ~ 0,8"]),                    # cả khoảng âm: 0,5 không phải ước lượng
    ("mức nền 0,60, chênh 0,39 (−0,51 đến 1,29)", ["0,39 ~ 0,51 ~ 1,29"]),
    ("HR 0,72 với liều 0,5 (0,60–0,87)", ["0,72 ~ 0,60 ~ 0,87"]),
    ("chênh 0,60 rồi 0,39 (−0,51 đến −0,20)", ["0,39 ~ 0,51 ~ 0,20"]),
    ("sau 9 tuần 0,60, chênh 0,15 (−0,51 đến −0,20)", ["0,15 ~ 0,51 ~ 0,20"]),                  # hai đầu cùng âm: 0,15 nằm ngoài, vẫn phải lộ ra
    ("thêm 1 người tránh uống lại (8–26), thêm 11 ngày kiêng (5,08–16,81)", ["11 ~ 5,08 ~ 16,81"]),        # số trong ngoặc trước không phải ước lượng
    ("100 người (6,6%) nhóm đích dưới 55 so với 147 người (9,7%) nhóm đích dưới 70", []),        # ngưỡng không phải một vế
    ("tử vong dưới 5% so với 10%", ["5 ~ 10"]),
    ("đích 120 (khoảng tin cậy 95%: 115,2–124,1 mmHg)", ["120 ~ 115,2 ~ 124,1"]),
    ("nguy cơ tăng ở 21 thuốc (OR 1,37 đến 2,13)", ["? ~ 1,37 ~ 2,13"]),                    # số đếm không phải ước lượng: chỉ so hai đầu khoảng
    ("RR 1,20 ở 21 thuốc (1,37 đến 2,13)", ["1,20 ~ 1,37 ~ 2,13"]),                         # có ước lượng thật thì vẫn so cả ba số
])
def test_boc_cum_so(cau, cum):
    assert [c[0] for c in DCS.cum_so(cau)] == cum


def test_ket_qua_cua_phep_doi_chieu_cu_het_hieu_luc():
    ds = [("A", [_it(ket=CAU)])]
    so = _so(ds, [{"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": CAU}], "het")
    r = next(iter(so["doi_chieu"].values()))
    assert CS.cho_doi_chieu(ds, so) == []
    for kieu, con in (("may", 1), ("toan_van", 1), ("doc_tay", 0), ("nhan_openfda", 0)):
        r.clear()
        r.update(kieu=kieu, nguon="x")
        assert len(CS.cho_doi_chieu(ds, so)) == con, kieu


# ───────────────────────────── ô làm rõ: số nào của nhóm nào ─────────────────────────────
@pytest.mark.parametrize("cau,thieu", [
    ("Tăng kali 18,7% so với 9,1%.", True), ("Tử vong 3,9% so với 6,7%; HR 0,57 (0,41–0,78).", True), ("Giảm từ 21 so với 32 ca", True),
    ("Tử vong 3,9% ở nhóm thuốc so với 6,7%.", False), ("5,4% với TAVI so với 10,0% với phẫu thuật", False), ("2,2% với liều giảm so với 1,8% với liều đủ", False),
    ("95,6% (không RAI) so với 95,9% (RAI)", False), ("mổ khỏi 99,4% so với 0% khi không mổ", False), ("HR 0,72 (0,60–0,87)", False),
    ("trong 4 ngày so với từ ngày 5: 2,1% so với 3,0%", False), ("Tử vong 3,9% (n=120) so với 6,7% (n=118)", True),
])
def test_nhan_ra_cau_khong_noi_so_nao_cua_nhom_nao(cau, thieu):
    assert CS.thieu_nhom(cau) is thieu


def test_cau_thieu_nhom_phai_co_o_lam_ro_moi_vao_so():
    ds = [("A", [_it(ket="Theo dõi 12 tháng: tăng kali 18,7% so với 9,1%.")])]
    bg = {"bang": "A", "ma": "ITEM-01", "vai": "hai", "cau": "tăng kali 18,7% so với 9,1%"}
    ro = "số trước là nhóm spironolacton, số sau là nhóm giả dược"
    for sua, mau in (({}, "thêm ô «ro»"), ({"ro": ro + ", sau 24 tháng"}, "không có trong hồ sơ: 24"), ({"ro": ro * 5}, "dài quá")):
        so, loi = CS.nhap({"muc": {}}, ds, [{**bg, **sua}], "2026-12-25")
        assert len(loi) == 1 and mau in loi[0] and so == {"muc": {}}
    so = _so(ds, [{**bg, "ro": ro + ", sau 12 tháng"}], "het")
    chu = CS.dong(ds[0][1][0], so)["hang"][0][1]
    assert chu.endswith("Số trước là nhóm spironolacton, số sau là nhóm giả dược, sau 12 tháng."), chu
    assert CS.kiem_so(so, ds) == []
    next(iter(so["muc"].values())).pop("ro")
    assert any("thêm ô «ro»" in x for x in CS.kiem_so(so, ds)), "gỡ ô làm rõ khỏi sổ thì chốt phải đỏ"


def test_doi_chieu_gom_so_qua_cac_lop_va_dung_khi_du(tmp_path):
    day = " Nền chữ đủ dài để được tính là một nguồn đã đọc thật."
    kho, goi = _kho(tmp_path, "HR 0.72 (0.60 to 0.87)." + day, "5,441 patients." + day)
    it = _it()
    assert DCS.doi_chieu("HR 0,72 (0,60–0,87)", it, kho) == ([], ["PMID-11111111_PMC9.xml"]) and goi == [], "đủ ở toàn văn thì không gọi mạng"
    con, doc = DCS.doi_chieu("HR 0,72 ở 5.441 người", it, kho)
    assert con == [] and len(doc) == 2, "số nằm rải ở hai lớp vẫn được nhận"
    assert DCS.doi_chieu("HR 0,99", it, kho)[0] == ["0,99"]


def test_khong_co_chu_goc_la_khong_do_duoc_khong_phai_khop(tmp_path):
    kho, _ = _kho(tmp_path)
    assert DCS.doi_chieu("HR 0,72", _it(), kho) == (None, [])


def test_doc_tay_phai_noi_doc_o_dau_va_dung_cau_dang_hien():
    ds = [("A", [_it(ket=CAU)])]
    so = _so(ds, [{"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": CAU}])
    dung = {"bang": "A", "ma": "ITEM-01", "cau": CAU, "nguon": "Bảng 2, trang 5 của bài"}
    for sua in ({"nguon": "ok"}, {"cau": "Câu khác."}, {"ma": "ITEM-09"}):
        so2, loi = DCS.nhap_doc_tay(so, ds, [{**dung, **sua}], "2026-12-25")
        assert len(loi) == 1 and so2 is so
    so2, loi = DCS.nhap_doc_tay(so, ds, [dung], "2026-12-25")
    assert loi == [] and CS.cho_doi_chieu(ds, so2) == [] and CS.cho_doi_chieu(ds, so)


def test_lenh_chi_ghi_cau_khop_du(tmp_path, monkeypatch, capsys):
    kho = tmp_path / "EBM-Dashboards" / "toan_van_oa"
    kho.mkdir(parents=True)
    (kho / "PMID-11111111_PMC9.xml").write_text("<p>100 vs 150 per 1000, 50 fewer (30 to 70), a sentence long enough to count as a source.</p>", encoding="utf-8")
    khac = CAU.replace("100 ở nhóm", "101 ở nhóm").replace("bớt 50", "bớt 49")
    ds = [("A", [_it(ket=CAU), _it("ITEM-02", ket=khac), _it("ITEM-03", ket="Giảm còn 72%.", pmid="22222222")])]
    monkeypatch.setattr(CS, "_bang_hien_hanh", lambda g: ds)
    CS.ghi_tep(tmp_path, _so(ds, [{"bang": "A", "ma": "ITEM-01", "vai": "loi", "cau": CAU}, {"bang": "A", "ma": "ITEM-02", "vai": "loi", "cau": khac},
                               {"bang": "A", "ma": "ITEM-03", "vai": "loi", "cau": "Giảm còn 72%."}]))
    chay = ["--goc", str(tmp_path), "--chay", "--khong-mang"]
    assert DCS.main(chay) == 1 and len(CS.cho_doi_chieu(ds, CS.doc_so(tmp_path))) == 3, "chạy khô không ghi"
    assert DCS.main(chay + ["--ghi"]) == 1
    con = CS.cho_doi_chieu(ds, CS.doc_so(tmp_path))
    chu = capsys.readouterr().out
    assert sorted(x[2] for x in con) == ["ITEM-02", "ITEM-03"] and "101" in chu and "không có chữ gốc" in chu, "không có bài gốc để đọc thì chưa đối chiếu"


# ───────────────────────────── soi mọi ô của một bảng (năm ca có thật, 25/12/2026) ─────────────────────────────
DAY = " Đoạn chữ đủ dài để được tính là một nguồn đã đọc thật sự."


def _soi(tmp_path, it, goc, **dau):
    kho, _ = _kho(tmp_path, goc + DAY)
    return DCS.soi_bang({"items": [it] if isinstance(it, dict) else it, **dau}, kho)


@pytest.mark.parametrize("hr,lo,hi,goc,o", [
    (0.8, 0.69, 0.94, "RR, 0.81 [95% CI, 0.69-0.94]; survival 0.80 at 3 years.", ["ô hiệu số"]),                      # JAMA 2026: 0,81 bị chép thành 0,80
    (0.81, 0.69, 0.94, "RR, 0.81 [95% CI, 0.69-0.94].", []),
    (-1.88, -2.13, -1.63, "HbA1c -1.88% vs -0.79%; difference -1.08% [95% CI, -1.33% to -0.83%].", ["ô hiệu số"]),     # ACHIEVE-5: gọi mức giảm trong nhóm là chênh lệch
    (-1.08, -1.33, -0.83, "HbA1c -1.88% vs -0.79%; difference -1.08% [95% CI, -1.33% to -0.83%].", []),
])
def test_o_hieu_so_phai_co_trong_bai_goc(tmp_path, hr, lo, hi, goc, o):
    r = _soi(tmp_path, _it(effect=_hr(hr, lo, hi)), goc)
    assert [x[1] for x in r["thieu"]] == o and r["khong_goc"] == []


@pytest.mark.parametrize("ket,goc,con", [
    ("19,4% so với 24,8%, HR 0,75 (0,65–0,86).", "19.4% vs 24.7%; HR 0.75 (0.65 to 0.86).", ["19,4 ~ 24,8"]),            # EMPEROR-Reduced
    ("Kết cục gộp 3,3% (sớm) so với 3,1% (muộn).", "3.1. Setting. 3.3% (59/1814) vs 3.3% (59/1807).", ["3,3 ~ 3,1"]),     # OPTIMAS
    ("O2-pulse 1,38 (0,85–1,90).", "1.38; 95% CI 0.85 to 1.91; ESR -0.64; 95% CI -3.23 to 1.90.", ["1,38 ~ 0,85 ~ 1,90"]),  # tập luyện ở viêm khớp dạng thấp
    ("19,4% so với 24,7%, HR 0,75 (0,65–0,86).", "19.4% vs 24.7%; HR 0.75 (0.65 to 0.86).", []),
])
def test_o_ket_qua_lech_mot_chu_so_la_lo_ra(tmp_path, ket, goc, con):
    r = _soi(tmp_path, _it(ket=ket), goc)
    assert [y for x in r["thieu"] for y in x[3]] == con and r["soi"] >= 1


def test_tieu_de_va_viec_can_lam_cung_duoc_soi(tmp_path):
    goc = "HR 0.72 (0.60 to 0.87)."
    r = _soi(tmp_path, _it(ket="HR 0,72 (0,60–0,87).", title="Thuốc A giảm tử vong (HR 0,62)", action="Dùng thuốc A: HR 0,72 (0,60–0,87)."), goc)
    assert [(x[1], x[3]) for x in r["thieu"]] == [("title", ["0,62"])]


def test_so_dan_tu_muc_khac_trong_bang_khong_bi_nghi(tmp_path):
    kho, _ = _kho(tmp_path, "HR 0.72 (0.60 to 0.87)." + DAY)
    hai = [_it(ket="HR 0,72 (0,60–0,87)."), _it("ITEM-02", ket="Khuyến cáo mạnh.", action="Ưu tiên thuốc A, HR 0,72 (0,60–0,87) ở ITEM-01.")]
    assert DCS.soi_bang({"items": hai}, kho)["thieu"] == []
    hai[1]["action"] = "Ưu tiên thuốc A, HR 0,72 (0,60–0,88) ở ITEM-01."
    assert [x[0] for x in DCS.soi_bang({"items": hai}, kho)["thieu"]] == ["ITEM-02"]


def test_so_dan_tu_muc_dung_bai_khac_van_duoc_nhan_va_mot_so_sai_chi_neu_mot_lan(tmp_path):
    bai = {"11111111": "HR 0.72 (0.60 to 0.87)." + DAY, "22222222": "HR 0.90 (0.80 to 0.99)." + DAY}
    (tmp_path / "EBM-Dashboards" / "toan_van_oa").mkdir(parents=True)
    kho = DCS.Kho(tmp_path, lay_tom_tat=bai.get)
    hai = [_it(ket="HR 0,72 (0,60–0,87)."), _it("ITEM-02", ket="HR 0,90 (0,80–0,98).", pmid="22222222", action="HR 0,90 (0,80–0,98); ở ITEM-01 là HR 0,72 (0,60–0,87).")]
    assert [(x[0], x[1], x[3]) for x in DCS.soi_bang({"items": hai}, kho)["thieu"]] == [("ITEM-02", "ô kết quả", ["0,90 ~ 0,80 ~ 0,98"])]


@pytest.mark.parametrize("viec,con", [
    ("Thuyên tắc phổi (HR 1,96) ở người nguy cơ cao.", ["1,96"]),                         # viêm khớp dạng thấp: bài gốc không có số này, một mục KHÁC trong bảng có
    ("Thuyên tắc phổi (HR 1,96, xem ITEM-02) ở người nguy cơ cao.", []),
    ("Thuyên tắc phổi (HR 1,96, xem mục 02) ở người nguy cơ cao.", []),
    ("Ung thư (HR 1,48) ở người nguy cơ cao.", []),
])
def test_ty_so_dung_le_khong_duoc_mien_vi_trung_so_o_muc_khac(tmp_path, viec, con):
    bai = {"11111111": "Cancer HR 1.48 (1.04 to 2.09)." + DAY, "22222222": "Flare RR 1.96 (1.57 to 2.45)." + DAY}
    (tmp_path / "EBM-Dashboards" / "toan_van_oa").mkdir(parents=True)
    hai = [_it(ket="Ung thư HR 1,48 (1,04–2,09).", action=viec), _it("ITEM-02", ket="Bùng phát RR 1,96 (1,57–2,45).", pmid="22222222")]
    assert [y for x in DCS.soi_bang({"items": hai}, DCS.Kho(tmp_path, lay_tom_tat=bai.get))["thieu"] for y in x[3]] == con


@pytest.mark.parametrize("goc,co", [
    ("Death 1.2%; hazard ratio, 1.96; P=0.03.", True), ("Relative risk was 1.96 in men.", True), ("Death, 1.96 (1.22 to 3.10).", True),
    ("Hazard ratios were 1.48, 1.20 and 1.96.", True), ("Cancer HR 1.48; dose 1.96 mg daily.", False), ("Cancer HR 1.48 (1.04-2.09); the z value 1.96.", False),
    ("Patients took 1.96 mg daily.", False), ("Power 80%, z = 1.96.", False), ("Values 1.96, 2.4 and 3.8 g.", False),
])
def test_ty_so_dung_le_phai_la_ty_so_o_bai_goc(tmp_path, goc, co):
    assert (_soi(tmp_path, _it(ket="Tử vong tăng (HR 1,96)."), goc)["thieu"] == []) is co


@pytest.mark.parametrize("ket,goc,con", [
    ("MD −3,13 (khoảng tin cậy Bayes 95% −4,13 đến −2,13).", "MD -3.13 (95% CrI -4.13 to -2.13).", 0),
    ("MD −3,13 (khoảng tin cậy Bayes 95% −4,14 đến −2,13).", "MD -3.13 (95% CrI -4.13 to -2.13).", 1),
])
def test_nhan_khoang_tin_cay_khong_phai_con_so_cua_ket_qua(tmp_path, ket, goc, con):
    assert len(_soi(tmp_path, _it(ket=ket), goc)["thieu"]) == con


def test_khong_ghep_so_cua_hai_muc_thanh_mot_cum():
    vt = DCS._noi([DCS._so_viet("Tử vong 0,72"), [], DCS._so_viet("(0,60–0,87)")])
    assert [x[1] for x in vt] == [0.72, 0.6, 0.87] and not DCS.co_cum(DCS.cum_so("HR 0,72 (0,60–0,87)")[0], vt)


def test_dau_bang_phai_khop_chinh_cac_muc(tmp_path):
    it, goc = _it(ket="Tăng kali 9,7% so với 4,2%."), "9.7% vs 4.2%; eGFR below 45: 17.5% vs 7.5%."
    r = _soi(tmp_path, it, goc, summary={"doNow": ["Tăng kali 9,7% so với 4,2%."]}, etd={"undesirable": "Tăng kali 9,7% so với 4,3%."})
    assert [(x[0], x[1], x[3]) for x in r["thieu"]] == [("đầu bảng", "etd", ["9,7 ~ 4,3"])]


def test_cau_may_tinh_tu_so_ca_duoc_noi_rieng_va_khong_co_bai_thi_noi_khong_do_duoc(tmp_path):
    kho, _ = _kho(tmp_path, "Deaths 125 of 326 vs 159 of 329." + DAY)
    cau = "Tính trên 1.000 người (36 tháng), tử vong: 383 ở nhóm thuốc so với 483 ở nhóm giả dược, tức bớt 100 người (khoảng tin cậy 95%: 24 đến 175)."
    r = DCS.soi_bang({"items": [_it(ket=cau), _it("ITEM-02", ket="HR 0,72 (0,60–0,87).", pmid="")]}, kho)
    assert r["thieu"] == [] and r["tinh"] == ["ITEM-01"] and r["khong_goc"] == ["ITEM-02"]


def test_lenh_moi_o_khong_do_duoc_thi_noi_khong_do_duoc(tmp_path, monkeypatch, capsys):
    class X:
        doc_dashboard = staticmethod(lambda p: (None, "khối DATA hỏng") if "hong" in str(p) else ({"items": [_it(ket="HR 0,72 (0,60–0,87).")]}, ""))
    monkeypatch.setattr(CS, "_nap", lambda ten: X)
    _kho(tmp_path, "HR 0.72 (0.60 to 0.88)." + DAY)
    lenh = ["--goc", str(tmp_path), "--khong-mang", "--moi-o"]
    assert DCS.main(lenh + ["hong.html"]) == 3 and "KHÔNG ĐO ĐƯỢC" in capsys.readouterr().out
    assert DCS.main(lenh + ["a.html"]) == 1 and "0,72 ~ 0,60 ~ 0,87" in capsys.readouterr().out
    (next((tmp_path / "EBM-Dashboards" / "toan_van_oa").glob("*.xml"))).unlink()
    assert DCS.main(lenh + ["a.html"]) == 3, "kho rỗng mà không hỏi PubMed thì không có gì để so"


def test_bo_nam_goi_phep_soi_moi_o():
    van = (TOOLS / "xuat_goi_cap_nhat.py").read_text(encoding="utf-8")
    assert re.search(r'^        rc, out = run\(\[py, str\(DCCS\), "--moi-o", str\(dash\)\]', van, re.M)


@pytest.mark.parametrize("goc,co", [
    ("odds ratios ranged from 1.37 to 2.13 across drugs", True),
    ("odds ratios 1.37, 1.55 and 2.13 across drugs", False),                                 # hai đầu khoảng phải liền nhau
    ("odds ratios ranged from 1.37 to 2.31 across drugs", False),
])
def test_khoang_khong_co_uoc_luong(goc, co):
    cum = DCS.cum_so("nguy cơ tăng ở 21 thuốc (OR 1,37 đến 2,13)")[0]
    assert DCS.co_cum(cum, DCS._vi_tri(DCS.chuan_goc(goc))) is co


# PubMed có khi chỉ giữ tên bài và tác giả trong khi nhà xuất bản vẫn công bố tóm tắt (đo 25/12/2026: PMID 42303374)
BAN_GHI = "1. Tap Chi. 2026;31(6):396-406. doi:\n10.9999/tc-2025-1.\n\nMot ten bai.\n\nA B(1), C D(2).\n\nAuthor information:\n(1)" + "Khoa Duoc. " * 60
CO_TOM_TAT = BAN_GHI + "\n\nBACKGROUND: " + "a long abstract sentence. " * 20


def test_pubmed_khong_co_tom_tat_thi_doc_cua_nha_xuat_ban(tmp_path):
    assert DCS.doi_khi_thieu_tom_tat(BAN_GHI) == "10.9999/tc-2025-1"
    assert DCS.doi_khi_thieu_tom_tat(CO_TOM_TAT) == "" == DCS.doi_khi_thieu_tom_tat(None) == DCS.doi_khi_thieu_tom_tat("chỉ có tên bài")
    nhieu = BAN_GHI + "\n\n" + ", ".join("Ten Tac Gia(%d)" % i for i in range(40))                  # danh sách tác giả dài không phải tóm tắt
    assert DCS.doi_khi_thieu_tom_tat(nhieu) == "10.9999/tc-2025-1"
    for ban, doi in ((BAN_GHI, ["10.9999/tc-2025-1"]), (CO_TOM_TAT, [])):
        hoi = []
        kho = DCS.Kho(tmp_path, lay_tom_tat=lambda pm, ban=ban: ban, lay_nxb=lambda d: hoi.append(d) or "Risk ratio 1.75 (95% CI 1.40 to 2.19) in the pooled analysis.")
        con, doc = DCS.doi_chieu("RR 1,75 (1,40–2,19)", {"pmid": "42303374"}, kho)
        assert (hoi, bool(con)) == (doi, not doi) and any("nhà xuất bản" in x for x in doc) is bool(doi)


def test_khong_gia_dang_trinh_duyet():
    van = (TOOLS / "doi_chieu_con_so.py").read_text(encoding="utf-8")
    assert "Mozilla" not in van and "User-Agent" not in van, "công cụ chỉ lấy tóm tắt qua kiem_so_lieu, không tự tải trang"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
