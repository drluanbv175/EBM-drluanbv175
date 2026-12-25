#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Con số của từng khuyến cáo (BH207, 25/12/2026): trung thực với nguồn, đúng nhãn, không để câu trống. Fixture tự dựng, không mạng, không PII."""
from __future__ import annotations

import importlib.util
import json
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
        so["doi_chieu"] = {CS.khoa_cau(k, c): {"ngay": "2026-12-25", "kieu": "may", "nguon": "x"} for k, _, _, c, _ in CS.cau_hien_hanh(ds, so)}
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
    mat, hai = _it("ITEM-02", dec="consider", ket=CAU), _it("ITEM-03", dec="consider", ket="Chảy máu nặng 3,2% so với 1,1%.")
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


def test_khong_gia_dang_trinh_duyet():
    van = (TOOLS / "doi_chieu_con_so.py").read_text(encoding="utf-8")
    assert "Mozilla" not in van and "User-Agent" not in van, "công cụ chỉ lấy tóm tắt qua kiem_so_lieu, không tự tải trang"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
