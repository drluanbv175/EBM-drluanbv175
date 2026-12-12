"""Kiểm nhóm F (12/12/2026, bác sĩ: «Làm cả A đến F») — định danh ổn định + hồ sơ vault cho TLTK KHÔNG có PMID/DOI.

Trước đây sách/văn bản quy phạm chỉ được ĐẾM ở trang đề tài (nhật ký 05/12 «Giới hạn còn lại»). Nay: khoá ổn định `isbn:` /
`vb:<số hiệu (năm)>` / `url:<băm>` / `tl:<băm nguyên văn>`; hồ sơ nối hai chiều với trang đề tài; cờ `EBM_TLTK_KHONG_DINH_DANH`
TẮT mặc định; số TLTK và hồ sơ PMID/DOI không đổi; chạy 2 lượt cùng kết quả; tắt cờ thì manifest gỡ tệp đã sinh.
Dữ liệu giả hoàn toàn, không mạng, mọi thư mục dưới tmp_path (HOME giả).

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_tltk_khong_dinh_danh_20261212.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


T = _nap("_test_obsidian_nc_cho_f", "test_obsidian_nghien_cuu_20261202.py")   # tái dùng repo y khoa giả + công cụ đo giả
X, NC, MA = T.X, T.NC, T.MA

QD56 = "Bộ Y tế. Quyết định số 56/QĐ-BYT ngày 08/01/2024 ban hành Hướng dẫn đo lường sự hài lòng. Hà Nội: Bộ Y tế; 2024."
QD56_2019 = "Bộ Y tế. Quyết định số 56/QĐ-BYT ngày 10/01/2019 về một việc khác. Hà Nội: Bộ Y tế; 2019."
TT01 = "Bộ Y tế. Thông tư 01/2020/TT-BYT. Hà Nội: Bộ Y tế; 2020."
SACH = "Lwanga SK, Lemeshow S. Sample size determination in health studies: a practical manual. Geneva: World Health Organization; 1991."
SACH_ISBN10 = "Tác giả C. Sách thử. Geneva: WHO; 1991. ISBN 92 4 154405 8."
SACH_ISBN13 = "Tác giả C. Sách thử (bản in lại). ISBN-13: 978-92-4-154405-4."
TRANG = "Tổ chức D. Trang hướng dẫn. Truy cập tại: https://Vi-Du.test/huong-dan/a."

DE_CUONG = """# Đề cương thử

## 18. TÀI LIỆU THAM KHẢO

1. Tác giả A. Bài một. Tạp chí. 2020;1(1):1-2. PMID: 11111111.
2. %s
3. Tác giả B. Bài hai. Tạp chí Việt. 2021;2(2):3-4. doi:10.51298/VMJ.v1i1.99.
4. %s
5. %s

## Phụ lục
""" % (QD56, TT01, SACH)


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    monkeypatch.setattr(NC, "VENV_PY", tmp_path / "khong-co-venv" / "python")
    monkeypatch.setattr(X.NC, "VENV_PY", tmp_path / "khong-co-venv" / "python")
    nha = tmp_path / "nha"
    nha.mkdir()
    monkeypatch.setenv("HOME", str(nha))           # lời khai vault của máy thật không được lọt vào phép thử
    monkeypatch.setenv("USERPROFILE", str(nha))
    monkeypatch.delenv(NC.BIEN_CO_TLTK_KDD, raising=False)
    monkeypatch.setenv("EBM_VAULT_MAY_CHU", "tat")


def _de_tai(tmp_path: Path, ma: str = MA, than: str = DE_CUONG) -> Path:
    y = T.tao_y_khoa(tmp_path, ma=ma, pmids=("1",))
    (y / "exports" / ma / (NC.TEP_DE_CUONG % ma)).write_text(than, encoding="utf-8")
    return y


def tra_trong(r):
    return {"ten": None, "rut_ma": "", "rut_nhan": "", "rut_duong": False, "chu_de": []}


# ───────────────────────────── khoá ổn định ─────────────────────────────
def test_khoa_on_dinh_theo_loai_va_uu_tien():
    assert NC.khoa_on_dinh_kdd(QD56) == ("VB", "56/QĐ-BYT (2024)")
    assert NC.khoa_on_dinh_kdd(QD56_2019) == ("VB", "56/QĐ-BYT (2019)"), "cùng số hiệu khác năm ⇒ KHÁC khoá"
    assert NC.khoa_on_dinh_kdd(TT01) == ("VB", "01/2020/TT-BYT"), "số hiệu đã mang năm ⇒ không thêm năm"
    assert NC.khoa_on_dinh_kdd(SACH_ISBN10) == NC.khoa_on_dinh_kdd(SACH_ISBN13) == ("ISBN", "9789241544054"), \
        "ISBN-10 và ISBN-13 của cùng sách ⇒ cùng khoá"
    assert NC.khoa_on_dinh_kdd(SACH_ISBN13.replace("405-4", "405-1"))[0] == "TL", "ISBN sai số kiểm tra ⇒ không dùng"
    assert NC.khoa_on_dinh_kdd(SACH_ISBN10.replace("405 8", "405 7"))[0] == "TL", "ISBN-10 sai số kiểm tra ⇒ không dùng"
    assert NC.khoa_on_dinh_kdd("Quyết định 56/QĐ-BYT. Hà Nội.")[0] == "TL", "số hiệu không năm ⇒ KHÔNG khoá VB (tránh gộp nhầm)"
    k = NC.khoa_on_dinh_kdd(TRANG)
    assert k[0] == "URL" and k == NC.khoa_on_dinh_kdd(TRANG.replace("Vi-Du.test", "vi-du.test"))
    assert NC.khoa_on_dinh_kdd(SACH)[0] == "TL" and NC.khoa_on_dinh_kdd("") is None and NC.khoa_on_dinh_kdd(None) is None


def test_khoa_tl_on_dinh_khi_doi_dau_cach_hoa_thuong_nhung_doi_khi_doi_chu():
    k = NC.khoa_on_dinh_kdd(SACH)
    assert NC.khoa_on_dinh_kdd("  " + SACH.upper().replace(" ", "  ").replace(":", " :")) == k
    assert NC.khoa_on_dinh_kdd(SACH.replace("1991", "1992")) != k


# ───────────────────────────── cờ ─────────────────────────────
def test_co_tat_mac_dinh_bien_moi_truong_thang_loi_khai(tmp_path):
    nha = tmp_path / "nha2"
    nha.mkdir()
    assert NC.bat_tltk_khong_dinh_danh({}, nha) == (False, "")
    assert NC.bat_tltk_khong_dinh_danh({NC.BIEN_CO_TLTK_KDD: "bat"}, nha) == (True, "")
    bat, loi = NC.bat_tltk_khong_dinh_danh({NC.BIEN_CO_TLTK_KDD: "có"}, nha)
    assert bat is False and "không hợp lệ" in loi
    khai = nha / ".ebm-obsidian-vault.json"
    khai.write_text(json.dumps({"vault": "/x", NC.KHOA_KHAI_TLTK_KDD: "true"}), encoding="utf-8")
    assert NC.bat_tltk_khong_dinh_danh({}, nha)[0] is False, "chuỗi \"true\" không phải true — đúng kiểu mới bật"
    khai.write_text(json.dumps({"vault": "/x", NC.KHOA_KHAI_TLTK_KDD: True}), encoding="utf-8")
    assert NC.bat_tltk_khong_dinh_danh({}, nha)[0] is True, "lượt nền launchd không thấy biến môi trường ⇒ đọc lời khai vault"
    assert NC.bat_tltk_khong_dinh_danh({NC.BIEN_CO_TLTK_KDD: "tat"}, nha) == (False, ""), "biến môi trường thắng lời khai"


# ───────────────────────────── lớp nghiên cứu (hàm thuần) ─────────────────────────────
def test_doc_danh_muc_giu_danh_sach_khong_dinh_danh_so_dem_khong_doi(tmp_path):
    e = _de_tai(tmp_path) / "exports" / MA
    d = NC.doc_danh_muc_tltk(e)
    assert d["khong_dinh_danh"] == 3 and len(d["tham_khao"]) == 2
    assert [r["so"] for r in d["ds_khong_dinh_danh"]] == ["2", "4", "5"] and d["ds_khong_dinh_danh"][0]["van_ban"] == QD56


def test_tat_co_thi_lop_y_het_ban_cu(tmp_path):
    d = NC.doc_de_tai(_de_tai(tmp_path), MA)
    tat = NC.dung_lop([d], T.HOM_NAY, tra_trong, tltk_khong_dinh_danh=False)
    mac_dinh = NC.dung_lop([d], T.HOM_NAY, tra_trong)
    assert tat == mac_dinh, "cờ vắng = tắt"
    khong_ho_so = NC.dung_lop([d], T.HOM_NAY, tra_trong, ho_so_tltk=False, tltk_khong_dinh_danh=True)
    assert not [k for k in khong_ho_so if k.startswith(NC.THU_MUC_TLTK + "/")], "ho_so_tltk=False ⇒ không hồ sơ nào"
    assert not [k for k in tat if "TLTK · VB" in k or "TLTK · TL" in k]
    trang = tat[NC.duong_ghi_chu(MA)]
    assert "Ngoài ra **3** tài liệu tham khảo không có PMID/DOI" in trang and "### Tài liệu không có PMID/DOI" not in trang


def test_bat_co_sinh_ho_so_noi_hai_chieu_khong_doi_ho_so_pmid_doi_va_so_tltk(tmp_path):
    d = NC.doc_de_tai(_de_tai(tmp_path), MA)
    tat = NC.dung_lop([d], T.HOM_NAY, tra_trong, tltk_khong_dinh_danh=False)
    bat = NC.dung_lop([d], T.HOM_NAY, tra_trong, tltk_khong_dinh_danh=True)
    moi = sorted(set(bat) - set(tat))
    ten = [Path(k).stem for k in moi]
    assert len(moi) == 3 and all(k.startswith(NC.THU_MUC_TLTK + "/") for k in moi)
    assert "TLTK · VB 56_QĐ-BYT (2024)" in ten and "TLTK · VB 01_2020_TT-BYT" in ten and any(t.startswith("TLTK · TL ") for t in ten)
    for k in tat:
        if k != NC.duong_ghi_chu(MA):
            assert bat[k] == tat[k], "hồ sơ PMID/DOI và chỉ mục KHÔNG đổi khi bật cờ: %s" % k
    trang = bat[NC.duong_ghi_chu(MA)]
    assert "## Tài liệu tham khảo của đề tài (2)" in trang and "\nso_tltk: 2\n" in trang, "không đổi số TLTK đã có"
    for t in ten:
        assert "[[%s]]" % t in trang, "trang đề tài → hồ sơ"
    for k in moi:
        hs = bat[k]
        assert "[[%s]]" % NC.ten_tep(MA) in hs, "hồ sơ → trang đề tài"
        assert "CHƯA kiểm rút bài" in hs and "Cần bác sĩ kiểm chứng" in hs
    hs56 = bat["%s/TLTK · VB 56_QĐ-BYT (2024).md" % NC.THU_MUC_TLTK]
    assert "| [[%s]] | [2] |" % NC.ten_tep(MA) in hs56 and "`vb:56/QĐ-BYT (2024)`" in hs56


def test_hai_de_tai_trich_cung_van_ban_mot_ho_so_va_chay_lai_y_het(tmp_path):
    y = _de_tai(tmp_path)
    ma2 = "de-tai-thu-B"
    T.tao_y_khoa(tmp_path, ma=ma2, pmids=("2",))
    (y / "exports" / ma2 / (NC.TEP_DE_CUONG % ma2)).write_text(
        "# Đề cương B\n\n## TÀI LIỆU THAM KHẢO\n\n1. %s\n2. %s\n\n## Hết\n" % (QD56, QD56_2019), encoding="utf-8")
    ds = [NC.doc_de_tai(y, MA), NC.doc_de_tai(y, ma2)]
    a = NC.dung_lop(ds, T.HOM_NAY, tra_trong, tltk_khong_dinh_danh=True)
    b = NC.dung_lop(list(reversed(ds)), T.HOM_NAY, tra_trong, tltk_khong_dinh_danh=True)
    hs_a = {k: v for k, v in a.items() if k.startswith(NC.THU_MUC_TLTK + "/")}
    assert hs_a == {k: v for k, v in b.items() if k.startswith(NC.THU_MUC_TLTK + "/")}, \
        "hồ sơ TLTK tất định, không phụ thuộc thứ tự đề tài (chỉ mục đề tài theo thứ tự bên gọi đã sắp — hành vi cũ)"
    assert NC.dung_lop(ds, T.HOM_NAY, tra_trong, tltk_khong_dinh_danh=True) == a, "chạy lại y hệt"
    hs56 = a["%s/TLTK · VB 56_QĐ-BYT (2024).md" % NC.THU_MUC_TLTK]
    assert "[[%s]]" % NC.ten_tep(MA) in hs56 and "[[%s]]" % NC.ten_tep(ma2) in hs56
    assert "%s/TLTK · VB 56_QĐ-BYT (2019).md" % NC.THU_MUC_TLTK in a, "cùng số khác năm ⇒ hồ sơ riêng"


# ───────────────────────────── tích hợp: ghi vault + manifest ─────────────────────────────
def _chay(tmp_path, vault, goc):
    return X.chay(T.args(vault, goc, ap_dung=True, im=True), T.BAY_GIO, T.cong_ok)


def test_ghi_vault_bat_roi_tat_manifest_go_tep_sinh_va_chay_lai_khong_doi(tmp_path, monkeypatch):
    goc = T.tao_goc(tmp_path)
    _de_tai(tmp_path, than=DE_CUONG)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    thu_muc = vault / NC.THU_MUC_TLTK
    assert _chay(tmp_path, vault, goc) == 0
    truoc = {p.name for p in thu_muc.glob("*.md")}
    assert not [n for n in truoc if n.startswith(("TLTK · VB", "TLTK · TL"))], "cờ tắt mặc định ⇒ không sinh"
    monkeypatch.setenv(NC.BIEN_CO_TLTK_KDD, "bat")
    assert _chay(tmp_path, vault, goc) == 0
    sau = {p.name for p in thu_muc.glob("*.md")}
    them = sau - truoc
    assert len(them) == 3 and truoc <= sau
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    assert all(any(k.endswith(n) for k in mf["tep"]) for n in them), "tệp sinh có trong manifest"
    anh = T.chup(vault)
    assert _chay(tmp_path, vault, goc) == 0 and T.chup(vault) == anh, "chạy 2 lượt cùng kết quả (KN-11)"
    monkeypatch.setenv(NC.BIEN_CO_TLTK_KDD, "tat")
    assert _chay(tmp_path, vault, goc) == 0
    assert {p.name for p in thu_muc.glob("*.md")} == truoc, "tắt cờ ⇒ manifest gỡ đúng các tệp đã sinh, không đụng tệp khác"
