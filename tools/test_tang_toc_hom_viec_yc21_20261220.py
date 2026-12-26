"""YC-21 (20/12/2026): hòm việc `tu_de_xuat_viec.py` ≤ 120 giây — hai chỗ tăng tốc TẠI NGUỒN, kết quả phải Y NGUYÊN.

Đo trên máy thật 20/12: lượt hòm việc 122,9–183,9 giây. Ba giác quan Python thuần chạy song song tranh GIL: (1) toàn văn —
`bao_phu_cuc_bo` glob lại CẢ kho (8 872 tệp) cho từng PMID (3 349 lần, 20 giây); (2)+(3) tóm tắt Word và gắn tag EndNote mỗi
giác quan đọc khối DATA của 587 dashboard bằng bộ tách từng ký tự (~40 giây mỗi lượt). Vá: chỉ mục kho dựng MỘT lần
(`doc_toan_van_co_nguoi.chi_muc_kho`) và bộ đệm DATA theo băm nội dung + băm bộ tách (`kiem_cheo_ngu_nghia.doc_data`). Đo sau
vá: 33–36 giây (bộ đệm ấm), 70,8 giây (lạnh); bảng việc giống hệt bản cũ.

Ngoại tuyến, thư mục tạm; bộ đệm thật (`~/.ebm-cache/doc-data`) không bao giờ bị chạm (dưới pytest mặc định TẮT).
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

import pytest

_THU_MUC = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, _THU_MUC / tep)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


DTV = _nap("_dtv_yc21_20261220", "doc_toan_van_co_nguoi.py")
KC = _nap("_kc_yc21_20261220", "kiem_cheo_ngu_nghia.py")


# ── (1) Chỉ mục kho toàn văn ───────────────────────────────────────────────────────────────────────────────────────────

def _kho(tmp_path: Path) -> Path:
    kho = tmp_path / "toan_van_oa"
    kho.mkdir()
    for ten in ("PMID-12_PMC1.xml", "PMID-12_PMC10.xml", "PMID-12_UPW.pdf", "PMID-12_WTDM.pdf", "PMID-12_CHR.pdf",
                "PMID-123_PMC9.xml", "PMID-123_UPW.html",     # PMID dài hơn cùng tiền tố — không được lẫn sang «12»
                "PMID-012_PMC3.xml",                            # số 0 đứng đầu là PMID khác
                "PMID-12_MCP.md", "PMID-12_UPW.pdf.tmp",        # tên không khớp nguyên mẫu TT-01 ⇒ không tính
                "pmid-12_PMC2.xml",                             # chữ thường ⇒ không khớp (mẫu phân biệt hoa thường)
                "PMID-77_x_PMC7.xml", "README.md"):
        (kho / ten).write_text("x", encoding="utf-8")
    (kho / "PMID-12_PMC5.xml").mkdir()                          # THƯ MỤC trùng tên hợp lệ ⇒ không phải tệp
    (kho / "trinh_duyet").mkdir()
    return kho


_CAC_PM = ["12", "123", "012", "1", "77", "999999999", "12_3", "*", "abc", ""]


def test_chi_muc_cho_dung_ket_qua_cua_glob_tung_pmid(tmp_path):
    kho = _kho(tmp_path)
    cm = DTV.chi_muc_kho(kho)
    for pm in _CAC_PM:
        assert DTV.tep_toan_van(kho, pm, cm) == DTV.tep_toan_van(kho, pm), pm
    assert {k: [q.name for q in v] for k, v in DTV.tep_toan_van(kho, "12", cm).items()} == {
        "PMC": ["PMID-12_PMC1.xml", "PMID-12_PMC10.xml"], "CHR": ["PMID-12_CHR.pdf"], "UPW": ["PMID-12_UPW.pdf"],
        "WTDM": ["PMID-12_WTDM.pdf"]}


def test_chi_muc_chi_chua_ten_khop_nguyen_mau_tt01(tmp_path):
    """Hợp đồng của chỉ mục: CHỈ tên khớp nguyên `TEN_TEP_TOAN_VAN`, xếp đúng ô PMID (kể cả thư mục trùng tên — `is_file` xét
    sau, ở `tep_toan_van`)."""
    cm = DTV.chi_muc_kho(_kho(tmp_path))
    assert {k: sorted(q.name for q in v) for k, v in cm.items()} == {
        "12": ["PMID-12_CHR.pdf", "PMID-12_PMC1.xml", "PMID-12_PMC10.xml", "PMID-12_PMC5.xml", "PMID-12_UPW.pdf",
               "PMID-12_WTDM.pdf"],
        "123": ["PMID-123_PMC9.xml", "PMID-123_UPW.html"],
        "012": ["PMID-012_PMC3.xml"]}


def test_thu_tu_khong_phu_thuoc_thu_tu_liet_ke_cua_he_tep(tmp_path):
    """`scandir` không hứa thứ tự (APFS tình cờ theo chữ cái, NTFS/ext4 thì không) ⇒ kết quả phải tự sắp như `sorted(glob)`."""
    kho = _kho(tmp_path)
    nguoc = {k: list(reversed(v)) for k, v in DTV.chi_muc_kho(kho).items()}
    assert DTV.tep_toan_van(kho, "12", nguoc) == DTV.tep_toan_van(kho, "12")


def test_chi_muc_kho_vang_tra_rong_nhu_glob(tmp_path):
    vang = tmp_path / "khong_co"
    assert DTV.chi_muc_kho(vang) == {}
    assert DTV.tep_toan_van(vang, "12", DTV.chi_muc_kho(vang)) == DTV.tep_toan_van(vang, "12") == {}


def test_bao_phu_cuc_bo_lap_chi_muc_mot_lan_va_ket_qua_y_nguyen(tmp_path, monkeypatch):
    kho = _kho(tmp_path)
    monkeypatch.setattr(DTV, "la_html_toan_van", lambda q: False)   # cổng nội dung HTML không phải đối tượng của test này
    cu = {pm: DTV.tep_toan_van(kho, pm) for pm in _CAC_PM}
    goi_chi_muc, nhan = [], []
    that_goc, cm_goc = DTV.tep_toan_van, DTV.chi_muc_kho   # 26/12/2026: `bao_phu_cuc_bo` gọi thẳng hàm liệt kê

    def dem_chi_muc(k):
        goi_chi_muc.append(k)
        return cm_goc(k)

    def ghi_nhan(k, pm, chi_muc=None):
        nhan.append(chi_muc)
        return that_goc(k, pm, chi_muc)

    monkeypatch.setattr(DTV, "chi_muc_kho", dem_chi_muc)
    monkeypatch.setattr(DTV, "tep_toan_van", ghi_nhan)
    ra = DTV.bao_phu_cuc_bo(_CAC_PM, kho)
    assert len(goi_chi_muc) == 1, "chỉ mục phải dựng MỘT lần cho cả lượt"
    assert len(nhan) == len(_CAC_PM) and all(x is not None for x in nhan), "mỗi PMID phải dùng chỉ mục, không glob lại"
    assert ra["12"] == "oa_xml" and ra["123"] == "oa_xml" and ra["012"] == "oa_xml" and ra["1"] == "chua_co"
    # cùng kết quả với đường glob cũ, PMID nào cũng vậy
    for pm in _CAC_PM:
        assert DTV.tep_toan_van(kho, pm) == cu[pm]


# ── (2) Bộ đệm khối DATA ───────────────────────────────────────────────────────────────────────────────────────────────

_DASH = """<html><script>
const DATA = {
  meta:{question:'SGLT2i ở HFrEF', updated:'2026-12-20', so:1.0, lon:12345678901234567890},
  summary:{conclusion:'Thêm SGLT2i nếu không có chống chỉ định.', doNow:['Khởi trị khi đã tối ưu nền tảng'], dontDo:[], redFlags:[]},
  items:[{id:'ITEM-01', title:'A', pmid:'1', decision:'apply', action:"Dùng " + "ngoài thai kỳ.", z:1, a:2}]
};
</script></html>"""


@pytest.fixture()
def dem(tmp_path, monkeypatch):
    thu_muc = tmp_path / "dem"
    monkeypatch.setenv("EBM_CACHE_DOC_DATA", str(thu_muc))
    monkeypatch.setattr(KC, "_DA_DON_DEM", False)
    return thu_muc


def _dem_goi(monkeypatch):
    """Bọc bộ tách THẬT để đếm số lần tách (bộ đệm trúng ⇒ không tách)."""
    that = KC._nap_extract_data()
    assert that is not None
    so = [0]

    def ex(vb):
        so[0] += 1
        return that(vb)

    monkeypatch.setattr(KC, "_nap_extract_data", lambda: ex)
    return so, that


def test_duoi_pytest_mac_dinh_tat_va_chuoi_rong_la_tat(monkeypatch, tmp_path):
    monkeypatch.delenv("EBM_CACHE_DOC_DATA", raising=False)
    assert KC._thu_muc_dem_data() is None
    monkeypatch.setenv("EBM_CACHE_DOC_DATA", "")
    assert KC._thu_muc_dem_data() is None
    monkeypatch.setenv("EBM_CACHE_DOC_DATA", str(tmp_path))
    assert KC._thu_muc_dem_data() == tmp_path


def test_lanh_roi_am_cho_dung_du_lieu_va_khong_tach_lai(tmp_path, dem, monkeypatch):
    p = tmp_path / "WebDashboard_T_20261220.html"
    p.write_text(_DASH, encoding="utf-8", newline="\n")
    so, that = _dem_goi(monkeypatch)
    goc = that(p.read_text(encoding="utf-8"))
    a = KC.doc_data(p)
    assert so[0] == 1 and a == goc and len(list(dem.glob("*.json"))) == 1
    b = KC.doc_data(p)
    assert so[0] == 1, "bộ đệm trúng ⇒ không tách lại"
    assert b == goc and json.dumps(b, ensure_ascii=False) == json.dumps(goc, ensure_ascii=False)   # cả thứ tự khoá
    assert b is not a, "mỗi lần gọi trả một đối tượng mới (người gọi sửa không lan)"
    assert not list(dem.glob("*.tmp")), "không để lại tệp tạm"


def test_noi_dung_doi_mot_byte_thi_tach_lai(tmp_path, dem, monkeypatch):
    p = tmp_path / "WebDashboard_T_20261220.html"
    p.write_text(_DASH, encoding="utf-8", newline="\n")
    so, that = _dem_goi(monkeypatch)
    KC.doc_data(p)
    p.write_text(_DASH.replace("HFrEF", "HFpEF"), encoding="utf-8", newline="\n")
    os.utime(p, ns=(1, 1))   # cả mtime cũ hơn cũng không đánh lừa được: khoá là băm nội dung
    c = KC.doc_data(p)
    assert so[0] == 2 and c["meta"]["question"] == "SGLT2i ở HFpEF"
    assert len(list(dem.glob("*.json"))) == 1, "mỗi dashboard giữ MỘT tệp đệm (ghi đè)"


def test_bo_tach_doi_thi_tach_lai(tmp_path, dem, monkeypatch):
    p = tmp_path / "WebDashboard_T_20261220.html"
    p.write_text(_DASH, encoding="utf-8", newline="\n")
    so, _ = _dem_goi(monkeypatch)
    KC.doc_data(p)
    monkeypatch.setattr(KC, "_bam_bo_tach", lambda ex: "0" * 64)
    KC.doc_data(p)
    assert so[0] == 2


def test_tep_dem_hong_hoac_khong_khop_khoa_thi_tach_lai(tmp_path, dem, monkeypatch):
    p = tmp_path / "WebDashboard_T_20261220.html"
    p.write_text(_DASH, encoding="utf-8", newline="\n")
    so, that = _dem_goi(monkeypatch)
    goc = KC.doc_data(p)
    tep = next(dem.glob("*.json"))
    tep.write_text("{hỏng", encoding="utf-8")
    assert KC.doc_data(p) == goc and so[0] == 2
    d = json.loads(tep.read_text(encoding="utf-8"))
    d["data"] = {"gia": "mạo"}
    d["bam"] = "f" * 64                    # khoá nội dung không khớp ⇒ không bao giờ dùng
    tep.write_text(json.dumps(d), encoding="utf-8")
    assert KC.doc_data(p) == goc and so[0] == 3
    d = json.loads(tep.read_text(encoding="utf-8"))
    d["v"] = 999                           # phiên bản khuôn lạ ⇒ không dùng
    d["data"] = {"gia": "mạo"}
    tep.write_text(json.dumps(d), encoding="utf-8")
    assert KC.doc_data(p) == goc and so[0] == 4


def test_loi_tach_khong_nho_va_tra_none(tmp_path, dem):
    p = tmp_path / "WebDashboard_Hong_20261220.html"
    p.write_text("<html>không có khối dữ liệu</html>", encoding="utf-8")
    assert KC.doc_data(p) is None
    assert not list(dem.glob("*.json"))
    assert KC.doc_data(tmp_path / "vang.html") is None


def test_bo_dem_tat_thi_y_nhu_cu(tmp_path, monkeypatch):
    p = tmp_path / "WebDashboard_T_20261220.html"
    p.write_text(_DASH, encoding="utf-8", newline="\n")
    monkeypatch.setenv("EBM_CACHE_DOC_DATA", "")
    so, that = _dem_goi(monkeypatch)
    assert KC.doc_data(p) == that(p.read_text(encoding="utf-8"))
    KC.doc_data(p)
    assert so[0] == 2


def test_vuot_tran_thi_don_tep_cu_nhat(tmp_path, dem, monkeypatch):
    monkeypatch.setattr(KC, "_TRAN_TEP_DEM_DATA", 4)
    dem.mkdir(parents=True)
    for i in range(6):
        q = dem / f"cu{i}.json"
        q.write_text("{}", encoding="utf-8")
        os.utime(q, ns=(i + 1, i + 1))
    p = tmp_path / "WebDashboard_T_20261220.html"
    p.write_text(_DASH, encoding="utf-8", newline="\n")
    assert KC.doc_data(p) is not None
    con = sorted(q.name for q in dem.glob("*.json"))
    assert len(con) == 3 and "cu5.json" in con and "cu0.json" not in con
