"""Chốt cho KHUNG NHÌN BASES của vault Obsidian (02/12/2026).

Bác sĩ: «Gộp; tiếp tục nâng cấp và hoàn thiện». Các trang chỉ mục (Độ tươi, Lệch giữa các chủ đề…) là bảng TĨNH — tính một lần lúc
sinh, không bấm cột sắp xếp được, tuổi chủ đề đứng yên ở ngày sinh. Bases (plugin LÕI của Obsidian) đọc thẳng các thuộc tính
(frontmatter) bộ sinh đã ghi và tính tuổi theo NGÀY HÔM NAY lúc mở. Ba tệp `.base` nằm ở `01 Chỉ mục/`.

Điều cần chốt (mỗi ý có ít nhất một test đỏ khi bị phá):
  • bộ phát YAML tối giản đúng cú pháp (từ khoá YAML phải có nháy; chuỗi có nháy kép dùng nháy đơn) — CI không có PyYAML;
  • cấu trúc mỗi `.base`: cột nào cũng được khai ở `properties`, `formula.X` nào cũng có ở `formulas`, khoá sắp xếp ∈ cột, tên khung nhìn
    không trùng, lọc ĐÚNG thư mục;
  • ĐỒNG BỘ VỚI BỘ SINH: mọi thuộc tính mà `.base` đọc đều có THẬT trong ghi chú do bộ sinh viết (đổi tên khoá ở một bên là hỏng bảng âm thầm);
  • `cap_nhat_ngay` (ISO) chuẩn hoá được ngày kiểu «08 tháng 6 năm 2026»; không đọc được ⇒ TRỐNG (không đoán «mới»/«cũ»);
  • tệp `.base` sinh tất định, thuộc manifest, chạy lại không đổi tệp nào; sửa tay ⇒ lưu `.bak` rồi ghi lại bản chuẩn;
  • vault chưa có / đã đổi `.base` ⇒ `da_cu` báo cũ (không cần nâng PHIEN_BAN_KHUON — tránh sinh lại ~2.800 tệp).
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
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


X = _nap("xuat_obsidian_bases_t", "xuat_obsidian.py")
B = _nap("obsidian_bases_t", "obsidian_bases.py")
BAY_GIO = dt.datetime(2026, 12, 2, 12, 0, 0)
FAKE_CONG = "import sys\nsys.exit(0)\n"


# ───────────────────────────── dựng vault thử ─────────────────────────────
def dash(cau_hoi: str, pmid: str, cap_nhat: str, decision: str = "apply") -> str:
    it = {"id": "X", "title": "Mục thử", "source": "Nguồn thử", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
          "population": "Người lớn", "gradeSource": "GRADE thử", "gradeLevel": "mod", "decision": decision,
          "action": "Hành động thử", "references": ["Tài liệu thử"], "pmid": pmid}
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": cau_hoi, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": cap_nhat},
            "summary": {"conclusion": "Kết luận thử", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": [it]}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


def tao_goc(tmp_path: Path, cac_dash: dict[str, str] | None = None) -> Path:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG, encoding="utf-8")
    cac_dash = cac_dash or {"WebDashboard_EBM_A.html": dash("Câu hỏi A?", "111", "2026-10-20"),
                            "WebDashboard_EBM_B.html": dash("Câu hỏi B?", "222", "08 tháng 6 năm 2026")}
    for ten, van in cac_dash.items():
        (goc / "EBM-Dashboards" / ten).write_text(van, encoding="utf-8")
    # kho trích dẫn PubMed (22/12/2026): bảng nguồn có cột tác giả/tên bài/tạp chí ⇒ hồ sơ nguồn thử phải có bản ghi như dữ liệu thật
    X.NG.TDN.ghi_kho({"111": {"goc": "pubmed", "tg": ["Smith J", "Tran A"], "so_tg": 9, "ten": "Trial of X", "tc": "N Engl J Med", "nam": "2025",
                              "tap": "1", "so": "2", "tr": "3-9", "doi": "10.1/x", "loai": ["Randomized Controlled Trial"], "chua_in": False,
                              "bt": [], "luc": "2026-12-01"}}, goc)
    return goc


def cong_ok(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


def chay(vault: Path, goc: Path, **kw) -> int:
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    a.ap_dung, a.im = True, True
    for k, v in kw.items():
        setattr(a, k, v)
    return X.chay(a, BAY_GIO, cong_ok)


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())


@pytest.fixture
def vault_goc(tmp_path):
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert chay(vault, goc) == 0
    return vault, goc


def khoa_frontmatter(van: str) -> dict[str, str]:
    """Khoá → giá trị thô của khối frontmatter đầu tệp (đủ cho khoá vô hướng)."""
    m = re.match(r"^---\n(.*?)\n---\n", van, re.S)
    assert m, "ghi chú không có frontmatter"
    ra = {}
    for dong in m.group(1).splitlines():
        k = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", dong)
        if k:
            ra[k.group(1)] = k.group(2)
    return ra


def chup_cau_truc(ham, *a):
    """Gọi hàm dựng khung nhìn nhưng lấy DICT thay vì văn bản YAML (bắt ở `_tep`)."""
    goc_tep = B._tep
    B._tep = lambda d: d
    try:
        return ham(*a)
    finally:
        B._tep = goc_tep


CAU_TRUC = {
    "chu_de": lambda: chup_cau_truc(B.bang_canh_chu_de, "03 Chủ đề"),
    "nguon": lambda: chup_cau_truc(B.bang_canh_nguon, "04 Bằng chứng"),
    "de_tai": lambda: chup_cau_truc(B.bang_canh_de_tai, "02 Nghiên cứu"),
    "van_de": lambda: chup_cau_truc(B.bang_tra_van_de, "00 Vấn đề lâm sàng"),
}


# ───────────────────────────── bộ phát YAML ─────────────────────────────
@pytest.mark.parametrize("tu", ["true", "False", "null", "yes", "No", "on", "OFF", "y", "N", "~"])
def test_tu_khoa_yaml_duoc_dat_trong_nhay(tu):
    """Nếu để trần, YAML đọc `yes`/`on`/`null`… thành bool/null — tên cột hay giá trị biến mất âm thầm."""
    assert B._vo_huong(tu) == '"%s"' % tu


def test_chuoi_co_nhay_kep_dung_nhay_don_va_dinh_danh_de_tran():
    assert B._vo_huong('rut_bai == "da-rut"') == "'rut_bai == \"da-rut\"'"
    assert B._vo_huong("note.cap_nhat_ngay") == "note.cap_nhat_ngay"
    assert B._vo_huong("table") == "table"
    assert B._vo_huong("Cũ nhất trước") == '"Cũ nhất trước"'


def test_vo_huong_kieu_so_va_bool():
    assert B._vo_huong(True) == "true" and B._vo_huong(False) == "false"
    assert B._vo_huong(12) == "12" and B._vo_huong(30.44) == "30.44"


def test_khoa_co_dau_cach_hoac_dau_duoc_nhay():
    assert B._khoa("file.name") == "file.name"
    assert B._khoa("Cổng mở") == '"Cổng mở"'
    assert B._khoa("1abc") == '"1abc"'


def test_phat_yaml_long_nhau_dung_nguyen_van():
    lop = {"filters": {"and": ['file.inFolder("X")', "a == 1"]},
           "views": [{"type": "table", "name": "Cũ nhất", "order": ["a", "b"]}],
           "formulas": {}, "properties": {"a": {"displayName": "Số mục"}}}
    assert B._tep(lop) == (
        "filters:\n"
        "  and:\n"
        "    - 'file.inFolder(\"X\")'\n"
        "    - \"a == 1\"\n"
        "views:\n"
        "  - type: table\n"
        "    name: \"Cũ nhất\"\n"
        "    order:\n"
        "      - a\n"
        "      - b\n"
        "formulas: {}\n"
        "properties:\n"
        "  a:\n"
        "    displayName: \"Số mục\"\n")


def test_yaml_doc_duoc_bang_pyyaml_neu_co():
    """Cứng tay thêm một lớp: có PyYAML (máy bác sĩ) thì đọc lại từng tệp và so cấu trúc; CI không có ⇒ bỏ qua, các test cấu trúc dưới vẫn chạy."""
    yaml = pytest.importorskip("yaml")
    for ten, ham in CAU_TRUC.items():
        goc_tep = B._tep
        van = {"chu_de": B.bang_canh_chu_de("03 Chủ đề"), "nguon": B.bang_canh_nguon("04 Bằng chứng"),
               "de_tai": B.bang_canh_de_tai("02 Nghiên cứu"), "van_de": B.bang_tra_van_de("00 Vấn đề lâm sàng")}[ten]
        assert B._tep is goc_tep
        assert yaml.safe_load(van) == ham(), ten


# ───────────────────────────── cấu trúc từng khung nhìn ─────────────────────────────
@pytest.mark.parametrize("khoa", ["chu_de", "nguon", "de_tai"])
def test_cau_truc_nhat_quan(khoa):
    c = CAU_TRUC[khoa]()
    assert set(c) <= {"filters", "formulas", "properties", "views"}
    ten = [v["name"] for v in c["views"]]
    assert len(ten) == len(set(ten)), "tên khung nhìn trùng — Obsidian gộp mất một cái"
    cong_thuc = set(c.get("formulas", {}))
    for v in c["views"]:
        assert v["type"] == "table"
        cot = v["order"]
        assert len(cot) == len(set(cot))
        for cot_i in cot:
            if cot_i.startswith("formula."):
                assert cot_i[len("formula."):] in cong_thuc, "%s dùng công thức chưa khai (%s)" % (v["name"], cot_i)
            assert cot_i in c["properties"], "%s: cột %s không có displayName/khai ở properties" % (v["name"], cot_i)
        for s in v.get("sort", []):
            assert s["property"] in cot, "%s: sắp xếp theo cột không hiển thị (%s)" % (v["name"], s["property"])
            assert s["direction"] in ("ASC", "DESC")
        if "groupBy" in v:
            assert v["groupBy"]["property"] in cot
    for p in c["properties"]:
        assert p.startswith(("file.", "note.", "formula.")), "thuộc tính %s thiếu tiền tố" % p
        if p.startswith("formula."):
            assert p[len("formula."):] in cong_thuc


@pytest.mark.parametrize("khoa,thu_muc", [("chu_de", "03 Chủ đề"), ("nguon", "04 Bằng chứng"), ("de_tai", "02 Nghiên cứu")])
def test_loc_dung_thu_muc_duoc_truyen(khoa, thu_muc):
    c = CAU_TRUC[khoa]()
    assert 'file.inFolder("%s")' % thu_muc in c["filters"]["and"]
    khac = chup_cau_truc({"chu_de": B.bang_canh_chu_de, "nguon": B.bang_canh_nguon, "de_tai": B.bang_canh_de_tai}[khoa], "XYZ")
    assert 'file.inFolder("XYZ")' in khac["filters"]["and"] and 'file.inFolder("%s")' % thu_muc not in khac["filters"]["and"]


def test_bang_chu_de_chi_lay_ban_hien_hanh_va_tinh_tuoi_theo_hom_nay():
    c = CAU_TRUC["chu_de"]()
    assert "ban_hien_hanh == true" in c["filters"]["and"], "bản CŨ của chủ đề lẫn vào bảng"
    f = c["formulas"]["tuoi_thang"]
    assert "today()" in f and "date(cap_nhat_ngay)" in f and f.startswith("if(cap_nhat_ngay,"), "thiếu ngày ⇒ phải để trống, không đoán"
    assert ".floor()" in f and str(B.NGAY_TRONG_THANG) in f
    ten = [v["name"] for v in c["views"]]
    assert "Quá %d tháng chưa cập nhật" % B.THANG_TRE in ten and "Có mục «Áp dụng ngay»" in ten
    quá = next(v for v in c["views"] if v["name"].startswith("Quá"))
    assert quá["filters"] == "formula.tuoi_thang >= %d" % B.THANG_TRE
    assert any("groupBy" in v and v["groupBy"]["property"] == "note.chuyen_khoa" for v in c["views"])


def test_bang_nguon_du_khung_nhin_va_loc_rut_bai_dung_hai_trang_thai():
    c = CAU_TRUC["nguon"]()
    ten = [v["name"] for v in c["views"]]
    assert ten == ["Có bản mới hơn", "Có đính chính", "Lệch quyết định", "Lệch mức chứng cứ", "Đã rút / quan ngại", "Nhiều chủ đề cùng trích",
                   "Áp dụng — có tóm tắt tiếng Việt", "Áp dụng — CHƯA có tóm tắt tiếng Việt"]
    rut = next(v for v in c["views"] if v["name"].startswith("Đã rút"))
    assert rut["filters"] == {"or": ['rut_bai == "da-rut"', 'rut_bai == "quan-ngai"']}
    moi = next(v for v in c["views"] if v["name"] == "Có bản mới hơn")
    assert moi["filters"] == {"and": ["co_ban_moi == true", "con_dung == true"]}, "nguồn chỉ còn ở bản cũ không phải việc cần đọc lại"
    for v in c["views"]:
        assert v["order"][:2] == ["file.name", "note.tac_gia_nam"], "mã PMID không nói được là bài nào: tác giả, năm đứng ngay sau"


def test_bang_nguon_loc_tom_tat_tieng_viet_khong_lan_khong_do_duoc_voi_chua_co():
    """«khong-do-duoc» (kho không đọc được) KHÔNG được rơi vào khung «CHƯA có» — không đo được ≠ thiếu (02/12/2026)."""
    c = CAU_TRUC["nguon"]()
    chua = next(v for v in c["views"] if v["name"] == "Áp dụng — CHƯA có tóm tắt tiếng Việt")
    co = next(v for v in c["views"] if v["name"] == "Áp dụng — có tóm tắt tiếng Việt")
    assert chua["filters"] == {"and": ["co_ap_dung == true", 'tom_tat_tieng_viet == "chua-co"']}
    assert co["filters"] == {"and": ["co_ap_dung == true", 'tom_tat_tieng_viet == "co"']}
    assert "note.tom_tat_tieng_viet" in c["properties"] and "note.tom_tat_tieng_viet" in chua["order"]


def test_bang_de_tai_chi_lay_ghi_chu_de_tai_va_tinh_do_cu_theo_hom_nay():
    c = CAU_TRUC["de_tai"]()
    assert 'loai == "de-tai-nghien-cuu"' in c["filters"]["and"]
    f = c["formulas"]["do_cu_ngay"]
    assert f.startswith("if(do_ngay,") and "today()" in f and "date(do_ngay)" in f


def test_chi_bao_an_toan_dung_truoc_trong_bang_chu_de():
    """Cửa sổ hẹp chỉ thấy vài cột đầu: tên · ngày · tuổi · ba chỉ báo an toàn phải đứng TRƯỚC chuyên khoa/số mục."""
    cot = CAU_TRUC["chu_de"]()["views"][0]["order"]
    thu_tu = {c: i for i, c in enumerate(cot)}
    for an_toan in ("note.so_muc_apply", "note.rut_bai_dau_hieu", "note.chua_kiem_rut_bai"):
        assert thu_tu[an_toan] < thu_tu["note.chuyen_khoa"] < thu_tu["note.so_muc"]


# ───────────────────────────── tất định + đường dẫn ─────────────────────────────
def test_dung_khung_nhin_tat_dinh_khong_gio_chay_va_chi_lf():
    a = B.dung_khung_nhin("01 Chỉ mục", "03 Chủ đề", "04 Bằng chứng", "02 Nghiên cứu")
    assert a == B.dung_khung_nhin("01 Chỉ mục", "03 Chủ đề", "04 Bằng chứng", "02 Nghiên cứu")
    for rel, van in a.items():
        assert van.endswith("\n") and "\r" not in van and "\t" not in van
        assert not re.search(r"\d{4}-\d{2}-\d{2}", van), "%s có ngày cố định trong nội dung — đổi mỗi ngày là sai tất định" % rel
        assert "ebm_sinh_tu_dong" not in van


def test_duong_dan_va_khung_nhin_de_tai_chi_co_khi_nap_lop_nghien_cuu():
    co = B.dung_khung_nhin("01 Chỉ mục", "03 Chủ đề", "04 Bằng chứng", "02 Nghiên cứu")
    assert sorted(co) == sorted("01 Chỉ mục/" + t for t in (B.TEN_BANG_CHU_DE, B.TEN_BANG_NGUON, B.TEN_BANG_DE_TAI))
    khong = B.dung_khung_nhin("01 Chỉ mục", "03 Chủ đề", "04 Bằng chứng", None)
    assert sorted(khong) == sorted("01 Chỉ mục/" + t for t in (B.TEN_BANG_CHU_DE, B.TEN_BANG_NGUON))
    assert all(t.endswith(".base") for t in (B.TEN_BANG_CHU_DE, B.TEN_BANG_NGUON, B.TEN_BANG_DE_TAI, B.TEN_BANG_VAN_DE))
    vd = B.dung_khung_nhin("01 Chỉ mục", "03 Chủ đề", "04 Bằng chứng", None, thu_muc_van_de="00 Vấn đề lâm sàng")
    assert "01 Chỉ mục/" + B.TEN_BANG_VAN_DE in vd and len(vd) == 3


# ───────────────────────────── ĐỒNG BỘ với bộ sinh ─────────────────────────────
def _thuoc_tinh_dung(c: dict) -> set[str]:
    """Mọi thuộc tính `note.X` trong cột + định danh trần trong lọc/công thức (không có tiền tố) mà `.base` đọc từ ghi chú."""
    ra = {p[len("note."):] for p in c["properties"] if p.startswith("note.")}
    van = json.dumps([c.get("filters"), c.get("formulas"), [v.get("filters") for v in c["views"]]], ensure_ascii=False)
    van = re.sub(r"file\.inFolder\(\\\"[^\\]*\\\"\)", "", van)
    van = re.sub(r"\\\"[^\\]*\\\"", "", van)                      # bỏ chuỗi nháy kép (giá trị so sánh)
    for tu in re.findall(r"(?<![A-Za-z_.])([a-z_]+)(?=\s*(?:==|>=|>|\)|,))", van):
        if tu not in ("if", "today", "date", "and", "or", "true", "false", "floor", "days", "inFolder", "null"):
            ra.add(tu)
    return ra


def test_moi_thuoc_tinh_cua_bang_chu_de_co_that_trong_ghi_chu_chu_de(vault_goc):
    vault, _ = vault_goc
    cd = sorted((vault / X.THU_MUC_CHU_DE).glob("*.md"))
    assert cd
    khoa_ghi_chu = khoa_frontmatter(cd[0].read_text(encoding="utf-8"))
    can = _thuoc_tinh_dung(CAU_TRUC["chu_de"]())
    assert {"cap_nhat_ngay", "ban_hien_hanh", "so_muc_apply", "rut_bai_dau_hieu", "chua_kiem_rut_bai", "chuyen_khoa", "so_muc"} <= can
    thieu = sorted(can - set(khoa_ghi_chu))
    assert not thieu, "bảng chủ đề đọc thuộc tính mà ghi chú KHÔNG có: %s" % thieu


def test_moi_thuoc_tinh_cua_bang_nguon_co_that_trong_ho_so_nguon(vault_goc):
    vault, _ = vault_goc
    bc = vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md"
    assert bc.is_file()
    khoa_ghi_chu = khoa_frontmatter(bc.read_text(encoding="utf-8"))
    can = _thuoc_tinh_dung(CAU_TRUC["nguon"]())
    assert {"so_chu_de_hien_hanh", "so_ban", "lech_decision", "lech_hang", "rut_bai"} <= can
    thieu = sorted(can - set(khoa_ghi_chu))
    assert not thieu, "bảng nguồn đọc thuộc tính mà hồ sơ nguồn KHÔNG có: %s" % thieu


def test_moi_thuoc_tinh_cua_bang_tra_van_de_co_that_trong_ho_so_van_de(vault_goc):
    vault, _ = vault_goc
    trang = sorted((vault / X.VD.THU_MUC).glob("*.md"))
    assert trang
    khoa_ghi_chu = khoa_frontmatter(trang[0].read_text(encoding="utf-8"))
    can = _thuoc_tinh_dung(CAU_TRUC["van_de"]())
    assert {"loai", "chuyen_khoa", "so_ap_dung", "so_nguon_co_ban_moi", "so_cau_hoi_mo", "cap_nhat"} <= can
    thieu = sorted(can - set(khoa_ghi_chu))
    assert not thieu, "bảng tra vấn đề đọc thuộc tính mà hồ sơ vấn đề KHÔNG có: %s" % thieu
    assert khoa_ghi_chu["loai"].strip('"') == "ho-so-van-de"


def test_moi_thuoc_tinh_cua_bang_de_tai_co_that_trong_ghi_chu_de_tai():
    NC = X.NC
    assert NC is not None
    d = NC.DeTai(ma="de-tai-thu-A", tham_khao=[{"pmid": "111", "doi": ""}])
    van = NC.render_de_tai(d, dt.date(2026, 12, 2), lambda r: {"ten": None, "rut_ma": "", "rut_nhan": "x", "rut_duong": False, "chu_de": []})
    khoa_ghi_chu = khoa_frontmatter(van)
    can = _thuoc_tinh_dung(CAU_TRUC["de_tai"]())
    assert {"khau_dang_mo", "do_duoc", "do_ngay", "so_tltk", "so_tltk_co_ho_so", "tltk_da_rut_hoac_quan_ngai", "loai"} <= can
    thieu = sorted(can - set(khoa_ghi_chu))
    assert not thieu, "bảng đề tài đọc thuộc tính mà ghi chú đề tài KHÔNG có: %s" % thieu
    assert khoa_ghi_chu["do_ngay"].strip('"') == "2026-12-02", "do_ngay phải là ngày đo (ISO) của lượt sinh"


# ───────────────────────────── ngày chuẩn hoá ─────────────────────────────
@pytest.mark.parametrize("vao,ra", [
    ("2026-10-20", "2026-10-20"), ("20/10/2026", "2026-10-20"), ("08 tháng 6 năm 2026", "2026-06-08"),
    ("8 tháng 6, năm 2026", "2026-06-08"), ("Ngày 08 tháng 06 năm 2026", "2026-06-08"),
    ("", ""), (None, ""), ("quý 3 năm 2026", ""), ("31 tháng 2 năm 2026", ""), ("không rõ", ""),
])
def test_ngay_iso_chuan_hoa_ngay_kieu_viet_va_khong_doan(vao, ra):
    assert X.ngay_iso(vao) == ra


def test_ghi_chu_chu_de_mang_cap_nhat_ngay_va_doc_ngay_kieu_viet_o_trang_do_tuoi(tmp_path):
    goc = tao_goc(tmp_path, {"WebDashboard_EBM_A.html": dash("Câu hỏi A?", "111", "08 tháng 6 năm 2026"),
                             "WebDashboard_EBM_B.html": dash("Câu hỏi B?", "222", "quý 3 năm 2026")})
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert chay(vault, goc) == 0
    gt = {}
    for p in (vault / X.THU_MUC_CHU_DE).glob("*.md"):
        fm = khoa_frontmatter(p.read_text(encoding="utf-8"))
        gt[fm["cap_nhat"].strip('"')] = fm["cap_nhat_ngay"].strip('"')
    assert gt["08 tháng 6 năm 2026"] == "2026-06-08"
    assert gt["quý 3 năm 2026"] == "", "ngày không đọc được phải TRỐNG — không đoán"
    do_tuoi = (vault / X.THU_MUC_CHI_MUC / "Độ tươi.md").read_text(encoding="utf-8")
    assert "| 08 tháng 6 năm 2026 | 5 |" in do_tuoi, "trang Độ tươi vẫn coi ngày kiểu Việt là «không rõ»"
    assert "| quý 3 năm 2026 | không rõ |" in do_tuoi, "ngày không đọc được phải ghi «không rõ», không đoán tuổi"


# ───────────────────────────── tích hợp vault ─────────────────────────────
def _bases(vault: Path) -> dict[str, str]:
    return {r: (vault / r).read_text(encoding="utf-8") for r in X.khung_nhin_bases()}


def test_lan_dau_sinh_du_tep_base_vao_manifest_va_giong_ban_chuan(vault_goc):
    vault, _ = vault_goc
    chuan = X.khung_nhin_bases()
    assert len(chuan) == 5                                   # 4 bảng của hệ + «Ôn tập và ca của tôi» (23/12/2026)
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    for rel, van in chuan.items():
        assert (vault / rel).is_file(), rel
        assert (vault / rel).read_text(encoding="utf-8") == van
        assert mf["tep"][rel] == X.sha16(van), "%s không thuộc manifest ⇒ lượt sau coi là tệp lạ/không canh được sửa tay" % rel


def test_chay_lai_khong_dung_tep_base_nao(vault_goc):
    vault, goc = vault_goc
    truoc = {r: (vault / r).stat().st_mtime_ns for r in X.khung_nhin_bases()}
    assert chay(vault, goc) == 0
    assert {r: (vault / r).stat().st_mtime_ns for r in X.khung_nhin_bases()} == truoc, "chạy lại ghi đè .base ⇒ Obsidian đánh chỉ mục/OneDrive rung"


def test_bac_si_keo_cot_trong_obsidian_thi_ban_sua_luu_bak_va_tep_tro_ve_ban_chuan(vault_goc):
    vault, goc = vault_goc
    rel = "%s/%s" % (X.THU_MUC_CHI_MUC, B.TEN_BANG_CHU_DE)
    chuan = (vault / rel).read_text(encoding="utf-8")
    X.ghi_nguyen_tu(vault / rel, chuan + "# bác sĩ kéo cột\n")
    assert chay(vault, goc) == 0
    assert (vault / rel).read_text(encoding="utf-8") == chuan
    sao = list((vault / X.THU_MUC_BAN_SUA_TAY).glob("*.bak"))
    assert sao and any("bác sĩ kéo cột" in p.read_text(encoding="utf-8") for p in sao), "mất bản sửa tay của bác sĩ"


def test_tep_base_cua_bac_si_trong_ghi_chu_cua_toi_khong_bao_gio_bi_dung(vault_goc):
    vault, goc = vault_goc
    rieng = vault / X.THU_MUC_CUA_TOI / "Bảng của tôi.base"
    rieng.parent.mkdir(exist_ok=True)
    X.ghi_nguyen_tu(rieng, "views:\n  - type: table\n    name: riêng\n")
    assert chay(vault, goc) == 0
    assert rieng.read_text(encoding="utf-8") == "views:\n  - type: table\n    name: riêng\n"


def test_da_cu_xanh_khi_vua_sinh_va_do_khi_thieu_hoac_doi_tep_base(vault_goc):
    vault, goc = vault_goc
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert not cu, vi_sao
    rel = "%s/%s" % (X.THU_MUC_CHI_MUC, B.TEN_BANG_NGUON)
    van = (vault / rel).read_text(encoding="utf-8")
    (vault / rel).unlink()
    # manifest còn ghi hash đúng ⇒ chỉ riêng tệp biến mất KHÔNG làm `da_cu` đỏ (da_cu so manifest). Từ 21/12/2026 `ghi_ban_sao` KHÔNG
    # tự tạo lại tệp vắng (bác sĩ/OneDrive đã dời/xoá) — cần `--tao-lai-tep-vang` (test_obsidian_tep_vang_20261221.py)
    X.ghi_nguyen_tu(vault / rel, van)
    mf_p = vault / X.TEN_MANIFEST
    mf = json.loads(mf_p.read_text(encoding="utf-8"))
    mf["tep"].pop(rel)
    mf_p.write_text(json.dumps(mf), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu and "Bases" in vi_sao and B.TEN_BANG_NGUON in vi_sao, "manifest thiếu .base mà bản sao không bị coi là cũ: %r" % vi_sao
    mf["tep"][rel] = "0" * 16
    mf_p.write_text(json.dumps(mf), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu and "Bases" in vi_sao, "mã khung nhìn đổi (băm lệch) mà bản sao không bị coi là cũ: %r" % vi_sao


def test_vault_cu_chua_co_base_duoc_bo_sung_o_luot_sinh_ke_tiep_khong_dung_tep_khac(vault_goc):
    vault, goc = vault_goc
    mf_p = vault / X.TEN_MANIFEST
    mf = json.loads(mf_p.read_text(encoding="utf-8"))
    khac_truoc = {r: (vault / r).read_bytes() for r in mf["tep"] if not r.endswith(".base")}
    for rel in X.khung_nhin_bases():
        (vault / rel).unlink()
        mf["tep"].pop(rel)
    mf_p.write_text(json.dumps(mf), encoding="utf-8")
    assert X.da_cu(vault, goc, BAY_GIO)[0]
    assert chay(vault, goc) == 0
    for rel, van in X.khung_nhin_bases().items():
        assert (vault / rel).read_text(encoding="utf-8") == van
    assert {r: (vault / r).read_bytes() for r in khac_truoc} == khac_truoc, "bổ sung .base làm đổi ghi chú khác"


def test_trang_dau_va_chi_muc_nhac_khung_nhin_va_khong_phat_sinh_khi_mo_dun_vang(tmp_path, monkeypatch):
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert chay(vault, goc) == 0
    chi_muc = (vault / X.THU_MUC_CHI_MUC / "Chỉ mục.md").read_text(encoding="utf-8") if (vault / X.THU_MUC_CHI_MUC / "Chỉ mục.md").exists() else ""
    toan_bo = chi_muc + "".join(p.read_text(encoding="utf-8") for p in (vault / X.THU_MUC_CHI_MUC).glob("*.md")) + \
        "".join(p.read_text(encoding="utf-8") for p in vault.glob("*.md"))
    assert "[[%s]]" % B.TEN_BANG_CHU_DE in toan_bo and "[[%s]]" % B.TEN_BANG_NGUON in toan_bo, "trang đầu không dẫn tới khung nhìn Bases"
    assert "Bases" in toan_bo
    monkeypatch.setattr(X, "BS", None)
    assert X.khung_nhin_bases() == {} and X._dong_khung_nhin(True) == []


def test_dong_khung_nhin_chi_nhac_bang_de_tai_khi_co_lop_nghien_cuu():
    co = "\n".join(X._dong_khung_nhin(True))
    khong = "\n".join(X._dong_khung_nhin(False))
    assert B.TEN_BANG_DE_TAI in co and B.TEN_BANG_DE_TAI not in khong
    assert B.TEN_BANG_CHU_DE in khong and X.THU_MUC_CUA_TOI in khong, "thiếu lời dặn nhân bản sang «Ghi chú của tôi»"


def test_khong_cong_cu_hay_chot_nao_con_noi_duong_dan_vault_bang_ten_thu_muc_cu():
    """02/12/2026 chốt BH186 ĐỎ trên master sau #570: đổi tên thư mục vault thành «03 Chủ đề» nhưng chốt còn viết `vault / "Chủ đề"`
    (nhóm kiểm nền bắt được sau vài giờ, CI thì không). Mọi nơi nối đường dẫn vault phải dùng HẰNG SỐ `THU_MUC_*` của bộ sinh."""
    mau = re.compile(r'/ *"(Chủ đề|Bằng chứng|Chỉ mục|Nghiên cứu)"|startswith\("(Chủ đề|Bằng chứng|Chỉ mục|Nghiên cứu)/')
    vi_pham = []
    for p in sorted((REPO / "tools").glob("*.py")):
        if p.name.startswith("test_"):
            continue
        for so_dong, dong in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if mau.search(dong):
                vi_pham.append("%s:%d: %s" % (p.name, so_dong, dong.strip()[:100]))
    assert not vi_pham, "đường dẫn vault viết cứng theo tên CŨ (dùng hằng số THU_MUC_*):\n" + "\n".join(vi_pham)


def test_khung_nhin_theo_ten_thu_muc_cua_ma_song_khong_theo_chu_cung():
    """Đổi tên thư mục (như #570) mà quên `.base` ⇒ bảng rỗng im lặng. Khung nhìn lọc theo HẰNG SỐ của bộ sinh."""
    c = chup_cau_truc(B.bang_canh_chu_de, X.THU_MUC_CHU_DE)
    assert c["filters"]["and"][0] == 'file.inFolder("%s")' % X.THU_MUC_CHU_DE
    van_ban = X.khung_nhin_bases()
    assert 'file.inFolder("%s")' % X.THU_MUC_CHU_DE in van_ban["%s/%s" % (X.THU_MUC_CHI_MUC, B.TEN_BANG_CHU_DE)]
    assert 'file.inFolder("%s")' % X.THU_MUC_BANG_CHUNG in van_ban["%s/%s" % (X.THU_MUC_CHI_MUC, B.TEN_BANG_NGUON)]
    assert 'file.inFolder("%s")' % X.NC.THU_MUC in van_ban["%s/%s" % (X.THU_MUC_CHI_MUC, B.TEN_BANG_DE_TAI)]
