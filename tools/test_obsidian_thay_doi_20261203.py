"""Trang «Thay đổi gần đây» — một dòng thời gian cho chủ đề mới, bản nối tiếp và chữ ký cổng (03/12/2026).

Chốt:
① mô-đun thuần `obsidian_thay_doi`: ngày từ tên tệp/ISO (giờ Việt Nam), sự kiện sai khuôn bị BỎ (không đoán), cửa sổ NEO VÀO
  sự kiện mới nhất (không theo ngày mở trang ⇒ chạy lại không đổi tệp), chữ ký cổng KHÔNG BAO GIỜ bị cắt, tất định;
② lớp nghiên cứu đọc mốc ký từ sổ cái CHỈ 4 trường — không chép chữ ký/băm/mã người ký, bỏ bản ghi tổng hợp;
③ nối vào `xuat_obsidian`: trang được dựng, trang đầu có liên kết, `da_cu` coi thiếu trang là «cũ», mô-đun không nạp được ⇒
  tắt trang mà lượt sinh vẫn chạy.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import random
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _tran(t: str) -> str:
    """Bỏ bí danh liên kết wiki (`[[x|tên]]`, `[[x\\|tên]]` → `[[x]]`): từ 16/12/2026 `xuat_obsidian.gan_ten_lien_ket` gắn tên đọc
    được cho liên kết chủ đề; khẳng định ở đây kiểm ĐÍCH liên kết, tên hiển thị có chốt riêng ở
    `test_obsidian_trinh_bay_khoa_hoc_20261216.py`."""
    return re.sub(r"\[\[([^\[\]|\\\n]+)\\?\|[^\[\]\n]*\]\]", r"[[\1]]", t)


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


TD = _nap("obsidian_thay_doi_dut", "obsidian_thay_doi.py")
X = _nap("xuat_obsidian_thay_doi_dut", "xuat_obsidian.py")
HOM_NAY = dt.date(2026, 12, 3)
DAU, CUOI = ["# Thay đổi gần đây", ""], ["---", "*Cần bác sĩ kiểm chứng.*"]


def cdm(slug, ngay8, thu_tu=1, tong=1, ban_truoc="", them=0, bo=0, doi=0, tieu_de="Câu hỏi"):
    return {"slug": slug, "ngay8": ngay8, "tieu_de": tieu_de, "thu_tu": thu_tu, "tong": tong, "ban_truoc": ban_truoc,
            "them": them, "bo": bo, "doi": doi}


def ky(luc, gate="G4", qd="APPROVED", vai="STATISTICIAN"):
    return {"luc": luc, "gate": gate, "quyet_dinh": qd, "vai": vai}


def trang(su_kien, co_de_tai=True):
    return TD.dung_trang(su_kien, DAU, CUOI, co_de_tai=co_de_tai)


# ───────────────────────────── ① mô-đun thuần ─────────────────────────────
def test_ngay_tu_ten_va_iso_theo_gio_viet_nam():
    assert TD.ngay_tu_ten("20261203") == dt.date(2026, 12, 3)
    assert TD.ngay_tu_ten("2026123") is None and TD.ngay_tu_ten("") is None and TD.ngay_tu_ten("20261340") is None
    # đo thật C1a: G4 ký 21:08 UTC ngày 18/11 = 04:08 sáng 19/11 giờ Việt Nam
    assert TD.ngay_tu_iso("2026-11-18T21:08:25.754434+00:00") == dt.date(2026, 11, 19)
    assert TD.ngay_tu_iso("2026-11-18T21:08:25Z") == dt.date(2026, 11, 19)
    assert TD.ngay_tu_iso("2026-11-18T10:00:00") == dt.date(2026, 11, 18)      # không múi giờ ⇒ giữ nguyên
    assert TD.ngay_tu_iso("hỏng") is None and TD.ngay_tu_iso(None) is None


def test_su_kien_chu_de_moi_va_ban_noi_tiep_bo_chu_de_khong_ngay():
    ev = TD.su_kien_chu_de([cdm("A_20261101", "20261101", tieu_de="Câu [[x]]\nhỏi"),
                            cdm("B_20261129", "20261129", 2, 3, "B_20261101", 5, 1, 2),
                            cdm("C", "")])
    dong = {e["dong"] for e in ev}
    assert "🆕 Chủ đề mới: [[A_20261101]] — Câu [x] hỏi" in dong, "tiêu đề không được phá liên kết wiki hay xuống dòng"
    assert "🔁 [[B_20261129]] — bản nối tiếp 2/3, so với [[B_20261101|bản 01/11/2026]]: thêm 5 · bỏ 1 · đổi quyết định hoặc mức 2" in dong
    assert len(ev) == 2, "chủ đề không có ngày trong tên tệp KHÔNG vào dòng thời gian (không đoán ngày)"


def test_ban_noi_tiep_khong_doi_gi_thi_noi_thanh_cau():
    """«thêm 0 · bỏ 0 · đổi 0» bắt người đọc tự suy ra; bản nối tiếp không đổi khuyến cáo thì nói thẳng."""
    dong = TD.su_kien_chu_de([cdm("B_20261129", "20261129", 2, 2, "B_20261101", 0, 0, 0)])[0]["dong"]
    assert dong.endswith(": không thêm, không bỏ khuyến cáo nào, không đổi quyết định hay mức") and "thêm 0" not in dong


def test_tieu_de_dai_bi_cat_co_dau_lung():
    ev = TD.su_kien_chu_de([cdm("A_20261101", "20261101", tieu_de="x" * 500)])
    assert ev[0]["dong"].endswith("…") and len(ev[0]["dong"]) < 200


def test_su_kien_ky_bo_ban_ghi_sai_khuon():
    ev = TD.su_kien_ky([{"ten": "DT", "su_kien_ky": [
        ky("2026-11-18T21:08:25+00:00"),
        ky("2026-11-18T21:08:25+00:00", gate="G11"), ky("2026-11-18T21:08:25+00:00", gate="X"),
        ky("hỏng"), ky("2026-11-18T21:08:25+00:00", qd="approved"), ky("2026-11-18T21:08:25+00:00", vai="pi; drop"),
        "không phải dict", ky("2026-10-28T12:19:44+00:00", gate="G10", qd="REJECTED", vai="")]},
        {"ten": "", "su_kien_ky": [ky("2026-11-18T21:08:25+00:00")]}])
    assert [e["dong"] for e in ev] == ["✍️ [[DT]] · G4 · APPROVED · STATISTICIAN (bản ghi sổ cái)",
                                      "✍️ [[DT]] · G10 · REJECTED (bản ghi sổ cái)"]


def test_trang_rong_va_lop_nghien_cuu_khong_do_duoc_noi_ro():
    t = trang([], co_de_tai=False)
    assert "⚪ Lớp nghiên cứu không đo được" in t and "không phải «không ai ký»" in t and "⚪ Chưa có sự kiện nào" in t
    assert t.rstrip().endswith("*Cần bác sĩ kiểm chứng.*")


def test_cua_so_neo_vao_su_kien_moi_nhat_khong_theo_ngay_mo_trang():
    ev = TD.su_kien_chu_de([cdm("Moi_20261129", "20261129"), cdm("Bien_20261031", "20261031"), cdm("Cu_20261030", "20261030")])
    t = trang(ev)
    assert "tính đến sự kiện mới nhất (**29/11/2026**)" in t
    assert "[[Bien_20261031]]" in t, "29 ngày trước sự kiện mới nhất vẫn trong cửa sổ 30 ngày"
    assert "[[Cu_20261030]]" not in t and "1 sự kiện cũ hơn" in t
    assert "hôm nay" not in t.lower(), "trang không phụ thuộc ngày mở"


def test_sap_xep_moi_nhat_truoc_chu_de_truoc_chu_ky_cung_ngay_va_tat_dinh():
    ev = TD.su_kien_chu_de([cdm("A_20261119", "20261119"), cdm("B_20261120", "20261120")]) + \
        TD.su_kien_ky([{"ten": "DT", "su_kien_ky": [ky("2026-11-19T03:00:00+00:00")]}])
    t = trang(ev)
    assert t.index("## 20/11/2026") < t.index("## 19/11/2026") < t.index("[[A_20261119]]") < t.index("✍️ [[DT]]")
    tron = list(ev)
    random.Random(7).shuffle(tron)
    assert trang(tron) == t, "cùng dữ liệu, khác thứ tự đầu vào ⇒ cùng văn bản"


def test_chu_ky_cong_khong_bao_gio_bi_cat_chi_cat_ban_cap_nhat_cu_nhat(monkeypatch):
    monkeypatch.setattr(TD, "TOI_DA_DONG", 2)
    ev = TD.su_kien_chu_de([cdm("C%d_202611%02d" % (i, i), "202611%02d" % i) for i in range(20, 25)]) + \
        TD.su_kien_ky([{"ten": "DT", "su_kien_ky": [ky("2026-11-10T03:00:00+00:00")]}])
    t = trang(ev)
    assert "[[C24_20261124]]" in t and "[[C23_20261123]]" in t and "[[C20_20261120]]" not in t
    assert "✍️ [[DT]] · G4" in t, "chữ ký cổng cũ nhất trong cửa sổ vẫn hiện dù đã cắt bản cập nhật"
    assert "… và 3 bản cập nhật chứng cứ cũ hơn nữa" in t and "chữ ký cổng không bao giờ bị cắt" in t


# ───────────────────────────── ② lớp nghiên cứu đọc sổ cái ─────────────────────────────
@pytest.mark.skipif(X.NC is None, reason="lớp nghiên cứu không nạp được")
def test_doc_su_kien_ky_chi_bon_truong_bo_tong_hop(tmp_path):
    so = [{"gate_id": "G4", "decision": "approved ", "reviewer_role": "statistician", "timestamp_utc": "2026-11-18T21:08:25+00:00",
           "approver_signature": "ed1:role:BI-MAT", "evidence_hash": "abc", "reviewer_identity_reference": "NGUOI-KY-1"},
          {"gate_id": "G0", "decision": "APPROVED", "reviewer_role": "PI", "timestamp_utc": "2026-11-01T00:00:00+00:00",
           "is_synthetic": True}, "rác"]
    (tmp_path / "approval_ledger.json").write_text(json.dumps(so), encoding="utf-8", newline="\n")
    ra = X.NC.doc_su_kien_ky(tmp_path)
    assert ra == [{"luc": "2026-11-18T21:08:25+00:00", "gate": "G4", "quyet_dinh": "APPROVED", "vai": "STATISTICIAN"}]
    assert "BI-MAT" not in json.dumps(ra) and "NGUOI-KY-1" not in json.dumps(ra) and "abc" not in json.dumps(ra)
    (tmp_path / "approval_ledger.json").write_text("{hỏng", encoding="utf-8", newline="\n")
    assert X.NC.doc_su_kien_ky(tmp_path) == []
    assert X.NC.doc_su_kien_ky(tmp_path / "khong-co") == []


@pytest.mark.skipif(X.NC is None, reason="lớp nghiên cứu không nạp được")
def test_doc_de_tai_dien_su_kien_ky_ca_khi_khong_do_duoc(tmp_path):
    thu_muc = tmp_path / "exports" / "DT"
    thu_muc.mkdir(parents=True)
    (thu_muc / "approval_ledger.json").write_text(json.dumps([{"gate_id": "G2", "decision": "REJECTED", "reviewer_role": "IRB",
                                                               "timestamp_utc": "2026-11-02T01:00:00+00:00"}]),
                                                  encoding="utf-8", newline="\n")
    d = X.NC.doc_de_tai(tmp_path, "DT", ham_do=lambda g, m: {"ok": False, "loi": "x"})
    assert d.do_duoc is False and [k["gate"] for k in d.su_kien_ky] == ["G2"]


# ───────────────────────────── ③ nối vào xuat_obsidian ─────────────────────────────
def _cd(ten_tep, items=None, q="Câu hỏi chủ đề"):
    data = {"meta": {"question": q}, "summary": {}, "items": items or []}
    return X.ChuDe(slug=X.slug_chu_de(ten_tep), tep=ten_tep, sha="s", data=data)


def test_dung_ban_sao_co_trang_va_lien_ket_o_trang_dau():
    kho = [_cd("WebDashboard_EBM_A_20261101.html"), _cd("WebDashboard_EBM_A_20261120.html")]
    de_tai = None
    if X.NC is not None:
        de_tai = [X.NC.DeTai(ma="DT-THU", do_duoc=True, su_kien_ky=[ky("2026-11-18T21:08:25+00:00")])]
    a = X.dung_ban_sao(kho, [], X.NguonRut(), HOM_NAY, de_tai=de_tai)
    t = _tran(a[X.DUONG_THAY_DOI])
    assert "🔁 [[A_20261120]] — bản nối tiếp 2/2" in t and "so với [[A_20261101]]" in t
    assert "🆕 Chủ đề mới: [[A_20261101]] — Câu hỏi chủ đề" in t, "tiêu đề lấy từ câu hỏi của dashboard"
    if X.NC is not None:
        assert "✍️ [[DT-THU]] · G4 · APPROVED · STATISTICIAN (bản ghi sổ cái)" in t and "## 19/11/2026" in t
    assert X.lien_trang_dau("Thay đổi gần đây", X.DUONG_THAY_DOI) in a[X.TEN_TRANG_DAU]
    assert X.dung_ban_sao(kho, [], X.NguonRut(), HOM_NAY + dt.timedelta(days=40), de_tai=de_tai)[X.DUONG_THAY_DOI] == a[X.DUONG_THAY_DOI], \
        "mở vault sau 40 ngày, dữ liệu y hệt ⇒ trang y hệt"


def test_khong_nap_duoc_mo_dun_thi_tat_trang_luot_sinh_van_chay(monkeypatch):
    monkeypatch.setattr(X, "TD", None)
    a = X.dung_ban_sao([_cd("WebDashboard_EBM_A_20261101.html")], [], X.NguonRut(), HOM_NAY)
    assert X.DUONG_THAY_DOI not in a and "Thay đổi gần đây]" not in a[X.TEN_TRANG_DAU]   # «X]» bắt cả [[X]] lẫn [X](…)
    assert "%s/A_20261101.md" % X.THU_MUC_CHU_DE in a


def test_da_cu_bao_cu_khi_chua_co_trang_thay_doi(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards").mkdir(parents=True)
    tep = {rel: X.sha16(van) for rel, van in X.khung_nhin_bases().items()}
    # … và trang «Bản đồ vấn đề và khoảng trống» + «Khoảng trống và đề xuất nghiên cứu» (05/12/2026): thiếu trang ⇒ «cũ», cùng lý do
    for rel, co in ((X.DUONG_BAN_DO_TRANG, X.BD), (X.DUONG_DONG_BO, X.DBN), (X.DUONG_VIEC_CHO, X.VC),
                    (X.DUONG_KHOANG_TRONG, X.KT), (X.DUONG_DE_XUAT, X.KT)):
        if co is not None:
            tep[rel] = "0" * 16
    mf = {"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tao_luc": "2026-12-03T10:00:00", "nguon": {}, "so_rut_sha": "", "tep": tep}
    if X.VC is not None:                               # trang «Việc đang chờ» có sẵn, khớp bản chụp: phép thử này chỉ xét trang thay đổi
        mf["viec_cho"] = {"van_tay": X.van_tay_viec_cho(goc)}
    if X.DCC is not None:                              # trang «Dòng chảy chứng cứ» có sẵn, khớp sổ cái/gói triển khai (05/12/2026)
        mf["tep"][X.DUONG_DONG_CHAY] = "0" * 16
        mf["dong_chay"] = {"van_tay": X.van_tay_dong_chay(goc)}
    if X.VD is not None:                               # lớp «Hồ sơ vấn đề lâm sàng» có sẵn, đúng khuôn hiện hành (05/12/2026)
        mf["van_de"] = {"phien_ban": X.VD.PHIEN_BAN}
        mf["ket_noi"] = {"phien_ban": X.KN.PHIEN_BAN}
        mf["the_kham"], mf["ten_goi"] = {"phien_ban": X.TK.PHIEN_BAN}, X.sha16(X.doc_chu_ten_goi())   # thẻ khám nhanh, tên gọi khác (23/12/2026)
        mf["ly_do_kham"] = X.dau_ly_do_kham(X.doc_ly_do_kham())   # tìm theo lý do khám (23/12/2026)
        mf["hinh_anh"] = X.sha16(X.doc_chu_hinh_anh()) if X.doc_chu_hinh_anh() else ""   # bảng nối hình ảnh (25/12/2026)
    if X.KN is not None:                               # trang «Bản đồ kết nối chứng cứ» có sẵn (20/12/2026): cùng lý do
        mf["tep"][X.DUONG_KET_NOI_TRANG] = "0" * 16
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8", newline="\n")
    cu, vi_sao = X.da_cu(vault, goc, dt.datetime(2026, 12, 3, 11, 0, 0))
    assert cu is True and "trang thay đổi gần đây chưa có" in vi_sao
    mf["tep"][X.DUONG_THAY_DOI] = "0" * 16
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8", newline="\n")
    assert X.da_cu(vault, goc, dt.datetime(2026, 12, 3, 11, 0, 0)) == (False, "")
