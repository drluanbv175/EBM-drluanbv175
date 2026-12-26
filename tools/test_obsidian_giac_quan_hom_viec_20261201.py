# -*- coding: utf-8 -*-
"""Giác quan hòm việc cho BẢN SAO OBSIDIAN (01/12/2026) — bác sĩ hỏi «đã đạt sự tự động tương tự EndNote chưa».

EndNote có giác quan trong hòm việc (`giac_quan_endnote`); bản sao Obsidian tự làm mới mỗi phiên nhưng KHÔNG ai canh lúc cơ chế ấy
im lặng hỏng. `tu_de_xuat_viec.giac_quan_obsidian` canh ba tín hiệu — vault bị rào từ chối · bản sao cũ ≥ 48 giờ mà lượt nền không
làm mới (hoặc chưa sinh lần nào) · sổ rút bài không đọc được — và KHÔNG BAO GIỜ ghi vào vault. Chưa bật Obsidian / máy không có kho
chứng cứ ⇒ không dòng và không phải giác quan chết; cảm biến tự lỗi ⇒ giác quan chết (⚪), không phải «ổn».

Ngoại tuyến, hermetic (mọi thư mục dưới tmp_path), chạy được Mac/Windows/Linux. Dashboard giả chỉ là tệp byte — `da_cu` chỉ băm byte.
"""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import os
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


TD = _nap("_tdxv_obsidian_gq", "tu_de_xuat_viec.py")
X = _nap("_xuat_obsidian_gq", "xuat_obsidian.py")

BAY_GIO = dt.datetime(2026, 12, 1, 12, 0, 0)
DASH_A = b"<html>dashboard A</html>"
CONG = b"# cong gia\n"
SO = b"{}"


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    """Khoá nền vào thư mục tạm; sổ giác quan chết sạch trước mỗi test."""
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(TD, "_GIAC_QUAN_CHET", [])
    # cấu hình Obsidian GIẢ (không đọc obsidian.json thật của máy): mặc định Obsidian đã biết `tmp_path/vault`
    dat_cau_hinh(monkeypatch, tmp_path, [tmp_path / "vault"])


def dat_cau_hinh(monkeypatch, tmp_path: Path, cac_vault: list[Path], ten: str = "obsidian.json") -> Path:
    cau_hinh = tmp_path / "cau-hinh-obsidian" / ten
    cau_hinh.parent.mkdir(parents=True, exist_ok=True)
    cau_hinh.write_text(json.dumps({"vaults": {f"id{i}": {"path": str(p), "ts": 1, "open": True} for i, p in enumerate(cac_vault)}}),
                        encoding="utf-8")
    monkeypatch.setenv("EBM_OBSIDIAN_CAU_HINH", str(cau_hinh))
    return cau_hinh


def _goc(tmp_path: Path, so: bytes | None = SO) -> Path:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(DASH_A)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_bytes(CONG)
    if so is not None:
        (goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json").write_bytes(so)
    return goc


def _vault_voi_manifest(tmp_path: Path, tao_luc: str, cong_luc: str | None = None, **ghi_de) -> Path:
    """Vault + manifest KHỚP đúng cây `_goc` (⇒ `da_cu` = False) trừ khi `ghi_de` đổi. `cong_luc` mặc định MỚI (1 giờ trước):
    kết quả cổng quá 7 ngày tự nó đã làm bản sao «cũ», không được lẫn vào phép thử tuổi `tao_luc`."""
    vault = tmp_path / "vault"
    vault.mkdir()
    mf = {"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tao_luc": tao_luc,
          "nguon": {"WebDashboard_A.html": {"sha": X.sha16(DASH_A), "verify_sha": X.sha16(CONG),
                                            "cong_luc": cong_luc or _gio_truoc(1)}},
          # vault vừa sinh có đủ khung nhìn Bases (02/12/2026): `da_cu` coi thiếu/đổi khung nhìn là «cũ»; cũng có trang «Bản đồ tổng quan»
          # (02/12/2026: thiếu trang ⇒ «cũ», để lượt nền đầu tiên sau khi gộp tự dựng bản đồ)
          # … và trang «Đồng bộ ba nơi» (02/12/2026: thiếu trang ⇒ «cũ», cùng lý do)
          "so_rut_sha": X.sha16(SO), "tep": dict({rel: X.sha16(van) for rel, van in X.khung_nhin_bases().items()},
                                                 **({X.DUONG_BAN_DO_TRANG: "0" * 16} if X.BD is not None else {}),
                                                 **({X.DUONG_DONG_BO: "0" * 16} if X.DBN is not None else {}),
                                                 # … và trang «Thay đổi gần đây» (03/12/2026: thiếu trang ⇒ «cũ», cùng lý do)
                                                 **({X.DUONG_THAY_DOI: "0" * 16} if X.TD is not None else {}),
                                                 # … và trang «Việc đang chờ» (03/12/2026: thiếu trang/vân tay lệch ⇒ «cũ»)
                                                 **({X.DUONG_VIEC_CHO: "0" * 16} if X.VC is not None else {}),
                                                 # … và trang «Bản đồ vấn đề và khoảng trống» + «Khoảng trống và đề xuất nghiên cứu» (05/12/2026): thiếu trang ⇒ «cũ», cùng lý do
                                                 **({X.DUONG_KHOANG_TRONG: "0" * 16, X.DUONG_DE_XUAT: "0" * 16}
                                                    if X.KT is not None else {}))}
    if X.VC is not None:
        mf["viec_cho"] = {"van_tay": X.van_tay_viec_cho(tmp_path / "goc")}
    if X.DCC is not None:                              # trang «Dòng chảy chứng cứ» có sẵn, khớp sổ cái/gói triển khai (05/12/2026)
        mf["tep"][X.DUONG_DONG_CHAY] = "0" * 16
        mf["dong_chay"] = {"van_tay": X.van_tay_dong_chay(tmp_path / "goc")}
    if X.VD is not None:                               # lớp «Hồ sơ vấn đề lâm sàng» có sẵn, đúng khuôn hiện hành (05/12/2026)
        mf["van_de"] = {"phien_ban": X.VD.PHIEN_BAN}
        mf["ket_noi"] = {"phien_ban": X.KN.PHIEN_BAN}
        mf["the_kham"], mf["ten_goi"] = {"phien_ban": X.TK.PHIEN_BAN}, X.sha16(X.doc_chu_ten_goi())   # thẻ khám nhanh, tên gọi khác (23/12/2026)
        mf["ly_do_kham"] = X.dau_ly_do_kham(X.doc_ly_do_kham())   # tìm theo lý do khám (23/12/2026)
        mf["hinh_anh"] = X.sha16(X.doc_chu_hinh_anh()) if X.doc_chu_hinh_anh() else ""   # bảng nối hình ảnh (25/12/2026)
    if X.KN is not None:                               # trang «Bản đồ kết nối chứng cứ» có sẵn (20/12/2026): cùng lý do
        mf["tep"][X.DUONG_KET_NOI_TRANG] = "0" * 16
    mf.update(ghi_de)
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    return vault


def _chay(vault, goc, **kw):
    return TD.giac_quan_obsidian(vault=vault, goc=goc, bay_gio=BAY_GIO, xuat=X, **kw)


def _gio_truoc(gio: float) -> str:
    return (BAY_GIO - dt.timedelta(hours=gio)).replace(microsecond=0).isoformat()


def test_chua_bat_obsidian_khong_dong_nao_va_khong_phai_giac_quan_chet(tmp_path):
    assert _chay(tmp_path / "khong-co-vault", _goc(tmp_path)) == []
    assert TD._GIAC_QUAN_CHET == []


def test_may_khong_co_kho_chung_cu_khong_dong_nao(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    goc = tmp_path / "goc-rong"
    goc.mkdir()
    assert _chay(vault, goc) == [] and TD._GIAC_QUAN_CHET == []


def test_vault_trong_cay_dong_bo_bi_rao_tu_choi_la_viec_cua_bac_si(tmp_path):
    vault = tmp_path / "OneDrive-Personal" / "Obsidian-EBM"
    vault.mkdir(parents=True)
    ra = _chay(vault, _goc(tmp_path))
    assert len(ra) == 1
    uu, nhan, mo_ta, lenh, khai = ra[0]
    assert (uu, nhan, khai) == (2, "👤", {"tham_quyen": ["TQ-09"]}) and "KHÔNG bao giờ được làm mới" in mo_ta and "onedrive" in mo_ta.lower()
    assert lenh == "python3 tools/xuat_obsidian.py --kiem"


def test_vault_da_khoi_tao_nhung_chua_sinh_lan_nao(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    ra = _chay(vault, _goc(tmp_path))
    assert [(r[0], r[1]) for r in ra] == [(2, "🛎")]
    assert "CHƯA sinh bản sao lần nào" in ra[0][2] and ra[0][3].endswith("--phong-nen")


def test_ban_sao_moi_khong_dong_nao(tmp_path):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(500))   # tuổi KHÔNG quan trọng khi bản sao còn khớp
    assert X.da_cu(vault, goc, BAY_GIO)[0] is False
    assert _chay(vault, goc) == []


def test_ban_sao_cu_nhung_trong_han_an_han_khong_dong_nao(tmp_path):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(TD.HAN_BAN_SAO_OBSIDIAN_CU_GIO - 1))
    (goc / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(DASH_A + b"<!-- doi -->")
    assert X.da_cu(vault, goc, BAY_GIO)[0] is True
    assert _chay(vault, goc) == []                            # hook phiên kế tiếp sẽ làm mới


def test_ban_sao_cu_qua_han_la_viec_may_lam_duoc_chua_ai_chay(tmp_path):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(TD.HAN_BAN_SAO_OBSIDIAN_CU_GIO + 25))
    (goc / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(DASH_A + b"<!-- doi -->")
    ra = _chay(vault, goc)
    assert len(ra) == 1
    uu, nhan, mo_ta, lenh = ra[0]
    assert (uu, nhan) == (2, "🛎") and lenh == "python3 tools/xuat_obsidian.py --phong-nen"
    assert "3 ngày 1 giờ" in mo_ta                           # 48 + 25 = 73 giờ ⇒ đổi sang ngày/giờ, không in số giờ thô
    assert "dashboard WebDashboard_A.html đã đổi" in mo_ta and "lượt làm mới nền" in mo_ta


@pytest.mark.parametrize("gio, mong", [(49, "2 ngày 1 giờ"), (72, "3 ngày 0 giờ"), (48, "2 ngày 0 giờ")])
def test_tuoi_in_theo_ngay_gio(tmp_path, gio, mong):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(gio))
    (goc / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(DASH_A + b"x")
    ra = _chay(vault, goc)
    assert len(ra) == 1 and mong in ra[0][2]


def test_dang_co_luot_nen_chay_thi_khong_goi_la_hong(tmp_path, monkeypatch):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(200))
    (goc / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(DASH_A + b"x")
    assert len(_chay(vault, goc)) == 1                         # đối chứng: không có khoá ⇒ báo
    monkeypatch.setattr(X, "khoa_dang_chay", lambda *a, **k: True)
    assert _chay(vault, goc) == []


def test_manifest_hong_tao_luc_cu_nhung_van_bao_khong_ro_tuoi(tmp_path):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, "không phải ngày")
    (goc / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(DASH_A + b"x")
    ra = _chay(vault, goc)
    assert len(ra) == 1 and "không rõ tuổi" in ra[0][2]


def test_khuon_ghi_chu_cu_cung_la_ban_sao_cu(tmp_path):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(100), phien_ban_khuon=X.PHIEN_BAN_KHUON - 1)
    ra = _chay(vault, goc)
    assert len(ra) == 1 and "khuôn ghi chú đã đổi" in ra[0][2]


@pytest.mark.parametrize("so", [None, b"{ khong phai json"])
def test_so_rut_bai_khong_doc_duoc_la_viec_uu_tien_1_ke_ca_khi_ban_sao_moi(tmp_path, so):
    goc = _goc(tmp_path, so=so)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(1), so_rut_sha="" if so is None else X.sha16(so))
    assert X.da_cu(vault, goc, BAY_GIO)[0] is False
    ra = _chay(vault, goc)
    assert len(ra) == 1
    # 26/12/2026: 🤖 — chạy lại công cụ dựng sổ là việc của máy (NTD-01), không phải thẩm quyền bác sĩ.
    assert ra[0][:2] == (1, "🤖") and "chưa kiểm rút bài" in ra[0][2] and "so_xac_minh_nguon.py" in ra[0][3]


def test_so_hong_va_ban_sao_cu_ra_hai_dong(tmp_path):
    goc = _goc(tmp_path, so=b"[[")
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(100))
    ra = _chay(vault, goc)
    assert sorted(r[0] for r in ra) == [1, 2]


def test_cam_bien_tu_loi_la_giac_quan_chet_khong_phai_on(tmp_path):
    class XuatHong:
        PHIEN_BAN_KHUON = 2

        @staticmethod
        def vault_hop_le(*a, **k):
            raise RuntimeError("hỏng")
    vault = tmp_path / "vault"
    vault.mkdir()
    ra = TD.giac_quan_obsidian(vault=vault, goc=_goc(tmp_path), bay_gio=BAY_GIO, xuat=XuatHong)
    assert ra == []
    assert len(TD._GIAC_QUAN_CHET) == 1 and "bản sao Obsidian" in TD._GIAC_QUAN_CHET[0] and "RuntimeError" in TD._GIAC_QUAN_CHET[0]


def test_giac_quan_chi_doc_khong_ghi_vao_vault(tmp_path):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(100))
    (vault / "ghi-chu.md").write_text("của tôi", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(DASH_A + b"x")

    def chup(thu_muc: Path):
        return {str(p.relative_to(thu_muc)): (p.stat().st_mtime_ns, p.read_bytes()) for p in thu_muc.rglob("*") if p.is_file()}
    truoc_v, truoc_g = chup(vault), chup(goc)
    assert len(_chay(vault, goc)) == 1
    assert chup(vault) == truoc_v and chup(goc) == truoc_g


def test_giac_quan_tang_bo_dem_chay(tmp_path):
    truoc = TD._SO_GIAC_QUAN["chay"]
    _chay(tmp_path / "khong-co", _goc(tmp_path))
    assert TD._SO_GIAC_QUAN["chay"] == truoc + 1


def test_main_that_su_goi_giac_quan_obsidian():
    """Một công cụ KHÔNG ai gọi thì với dây chuyền hằng ngày nó không tồn tại: tìm LỜI GỌI trong `main()` (nút AST, không khớp chữ)."""
    cay = ast.parse((REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8"))
    ham_main = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    goi = [n for n in ast.walk(ham_main) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "giac_quan_obsidian"]
    assert len(goi) == 1
    # kết quả được GỘP vào danh sách việc (de_xuat += …), không bị vứt
    gop = [n for n in ast.walk(ham_main) if isinstance(n, ast.AugAssign) and n.value is goi[0]]
    assert len(gop) == 1


def test_chay_that_tren_cay_nay_khong_ne_ngoai_le(tmp_path, monkeypatch):
    """Chạy bản THẬT (không `xuat=` giả) trên vault không tồn tại: phải trả [] chứ không ném, không ghi giác quan chết."""
    monkeypatch.setenv("EBM_OBSIDIAN_VAULT", str(tmp_path / "chua-bat"))
    assert TD.giac_quan_obsidian() == [] and TD._GIAC_QUAN_CHET == []
    assert not (tmp_path / "chua-bat").exists()
    assert os.environ["EBM_OBSIDIAN_VAULT"].endswith("chua-bat")


# ── tín hiệu (4) — Obsidian CHƯA BIẾT thư mục vault (02/12/2026) ────────────────────────────────────────────────────
# Ca thật: bác sĩ «vẫn chưa thấy nội dung gì» — 2804 ghi chú nằm ở ~/Obsidian-EBM nhưng obsidian.json chỉ có hai vault khác. Mọi phép
# đo trước đo phía SINH (tệp có/đúng/tươi), không ai đo phía NGƯỜI («mở Obsidian lên có thấy không»).
def _dong_chua_biet(ra):
    return [x for x in ra if "CHƯA biết thư mục" in x[2]]


def test_vault_da_dang_ky_khong_co_dong_chua_biet(tmp_path):
    ra = _chay(_vault_voi_manifest(tmp_path, _gio_truoc(1)), _goc(tmp_path))
    assert ra == [] and TD._GIAC_QUAN_CHET == []


def test_vault_chua_dang_ky_la_viec_cua_bac_si_va_noi_ro_vault_rong(tmp_path, monkeypatch):
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(1))
    dat_cau_hinh(monkeypatch, tmp_path, [tmp_path / "OneDrive" / "Obsidian Vault", tmp_path / "OneDrive" / "Obsidian"])
    ra = _chay(vault, _goc(tmp_path))
    dong = _dong_chua_biet(ra)
    assert len(dong) == 1 and ra == dong
    uu_tien, nhan, mo_ta, lenh, khai = dong[0]
    assert (uu_tien, nhan, khai) == (2, "👤", {"tham_quyen": ["TQ-10"]})
    assert str(vault) in mo_ta and "RỖNG" in mo_ta and "Open Vault" in mo_ta and str(vault) in lenh
    assert TD._GIAC_QUAN_CHET == [], "đo được và kết luận «chưa đăng ký» là việc, không phải giác quan chết"


def test_chi_doc_khong_ghi_vault_va_khong_ghi_cau_hinh_obsidian(tmp_path, monkeypatch):
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(1))
    cau_hinh = dat_cau_hinh(monkeypatch, tmp_path, [tmp_path / "vault-khac"])
    def chup(d):
        return {str(p.relative_to(d)): (p.stat().st_mtime_ns, p.read_bytes()) for p in sorted(d.rglob("*")) if p.is_file()}

    truoc_v, truoc_c = chup(vault), (cau_hinh.stat().st_mtime_ns, cau_hinh.read_bytes())
    assert len(_dong_chua_biet(_chay(vault, _goc(tmp_path)))) == 1
    assert chup(vault) == truoc_v and (cau_hinh.stat().st_mtime_ns, cau_hinh.read_bytes()) == truoc_c


@pytest.mark.parametrize("ten_hong, noi_dung", [
    ("khong-co.json", None),                      # Obsidian chưa từng chạy trên máy này
    ("hong.json", "{không phải json"),
    ("sai-cau-truc.json", json.dumps(["vaults"])),
    ("thieu-vaults.json", json.dumps({"x": 1})),
    ("vaults-sai-kieu.json", json.dumps({"vaults": [1, 2]})),
])
def test_khong_do_duoc_obsidian_json_la_giac_quan_chet_khong_phai_on(tmp_path, monkeypatch, ten_hong, noi_dung):
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(1))
    cau_hinh = tmp_path / "cau-hinh-hong" / ten_hong
    if noi_dung is not None:
        cau_hinh.parent.mkdir(parents=True)
        cau_hinh.write_text(noi_dung, encoding="utf-8")
    monkeypatch.setenv("EBM_OBSIDIAN_CAU_HINH", str(cau_hinh))
    ra = _chay(vault, _goc(tmp_path))
    assert ra == [], "không đo được thì KHÔNG khẳng định «chưa biết» (báo đỏ giả)"
    assert len(TD._GIAC_QUAN_CHET) == 1 and "đăng ký trong Obsidian" in TD._GIAC_QUAN_CHET[0], "…và KHÔNG im lặng như xanh"


def test_so_duong_dan_sau_chuan_hoa_symlink_dau_cham_dau_gach_cuoi(tmp_path, monkeypatch):
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(1))
    lien_ket = tmp_path / "lien-ket-den-vault"
    try:
        lien_ket.symlink_to(vault, target_is_directory=True)
    except (OSError, NotImplementedError):  # Windows không đặc quyền: bỏ phần symlink, vẫn thử `..` và dấu gạch cuối
        lien_ket = None
    ung_vien = [str(vault) + os.sep, str(tmp_path / "x" / ".." / "vault"), str(tmp_path / "." / "vault")]
    if lien_ket is not None:
        ung_vien.append(str(lien_ket))
    goc = _goc(tmp_path)   # dựng MỘT lần: `_goc` không cho tạo lại thư mục
    for p in ung_vien:
        dat_cau_hinh(monkeypatch, tmp_path, [Path(p)])
        assert _dong_chua_biet(_chay(vault, goc)) == [], p


def test_vault_chua_sinh_ban_sao_thi_khong_dong_chua_biet(tmp_path, monkeypatch):
    """Chưa có manifest ⇒ chưa có nội dung nào để thấy: chỉ dòng «chưa sinh bản sao», không thêm dòng đăng ký."""
    vault = tmp_path / "vault"
    vault.mkdir()
    dat_cau_hinh(monkeypatch, tmp_path, [tmp_path / "vault-khac"])
    ra = _chay(vault, _goc(tmp_path))
    assert len(ra) == 1 and "CHƯA sinh bản sao" in ra[0][2] and _dong_chua_biet(ra) == []


def test_cung_luc_chua_dang_ky_va_ban_sao_cu_hai_dong_rieng(tmp_path, monkeypatch):
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(60), so_rut_sha="lech")   # 60 giờ ≥ hạn 48 giờ và băm sổ lệch ⇒ cũ
    dat_cau_hinh(monkeypatch, tmp_path, [tmp_path / "vault-khac"])
    ra = _chay(vault, _goc(tmp_path))
    assert len(ra) == 2 and len(_dong_chua_biet(ra)) == 1 and sum("bản sao cũ" in x[2] for x in ra) == 1


@pytest.mark.parametrize("nen_tang, kiem", [
    ("darwin", lambda p, h, a: p == h / "Library" / "Application Support" / "obsidian" / "obsidian.json"),
    ("linux", lambda p, h, a: p == h / ".config" / "obsidian" / "obsidian.json"),
    ("win32", lambda p, h, a: p == Path(a) / "obsidian" / "obsidian.json"),
])
def test_duong_dan_cau_hinh_theo_he_dieu_hanh(tmp_path, monkeypatch, nen_tang, kiem):
    monkeypatch.delenv("EBM_OBSIDIAN_CAU_HINH", raising=False)
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path / "AppData"))
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path / "nha"))
    monkeypatch.setattr(TD.sys, "platform", nen_tang)
    assert kiem(TD.duong_dan_cau_hinh_obsidian(), tmp_path / "nha", tmp_path / "AppData")


def test_bien_moi_truong_thang_he_dieu_hanh_va_windows_thieu_appdata_la_none(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_OBSIDIAN_CAU_HINH", str(tmp_path / "x.json"))
    assert TD.duong_dan_cau_hinh_obsidian() == tmp_path / "x.json"
    monkeypatch.delenv("EBM_OBSIDIAN_CAU_HINH")
    monkeypatch.delenv("APPDATA", raising=False)
    monkeypatch.setattr(TD.sys, "platform", "win32")
    assert TD.duong_dan_cau_hinh_obsidian() is None
    assert TD.vault_da_dang_ky_trong_obsidian(tmp_path / "vault") is None


def test_giac_quan_that_goi_ham_do_dang_ky():
    """`giac_quan_obsidian` PHẢI thật sự gọi `vault_da_dang_ky_trong_obsidian` (nút AST — không khớp bình luận/chuỗi)."""
    cay = ast.parse((REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8"))
    ham = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "giac_quan_obsidian")
    goi = [n for n in ast.walk(ham) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
           and n.func.id == "vault_da_dang_ky_trong_obsidian"]
    assert len(goi) == 1


def test_giac_quan_lay_vault_tu_loi_khai_cua_bac_si_khi_khong_truyen_vault(tmp_path, monkeypatch):
    """02/12/2026: bác sĩ chuyển vault vào OneDrive — công cụ làm mới đọc vault từ `~/.ebm-obsidian-vault.json`; giác quan PHẢI canh
    đúng vault ấy (không canh nhầm `~/Obsidian-EBM` cũ rồi im lặng như «ổn»)."""
    nha = tmp_path / "nha"
    nha.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: nha))
    monkeypatch.delenv("EBM_OBSIDIAN_VAULT", raising=False)
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(100), phien_ban_khuon=X.PHIEN_BAN_KHUON - 1)   # khuôn lệch + 100 giờ ⇒ 🛎 cũ
    assert TD.giac_quan_obsidian(vault=None, goc=goc, bay_gio=BAY_GIO, xuat=X) == [], "chưa khai ⇒ canh ~/Obsidian-EBM (không có)"
    (nha / X.TEN_TEP_KHAI_VAULT).write_text(json.dumps({"vault": str(vault)}), encoding="utf-8")
    ra = TD.giac_quan_obsidian(vault=None, goc=goc, bay_gio=BAY_GIO, xuat=X)
    assert sum("bản sao cũ" in x[2] for x in ra) == 1, "đã khai ⇒ phải canh đúng vault đã khai"


# ───────── (6) TỆP LẠ trùng tên tệp hệ (21/12/2026): đứng yên mãi mà trước đây không giác quan nào thấy ─────────
def test_tep_la_da_ghi_nhan_la_viec_may_va_kiem_khong_chay_lai_vo_ich(tmp_path):
    goc = _goc(tmp_path)
    if X.KN is None or X.VD is None or X.KT is None:
        pytest.skip("lớp bản đồ kết nối không nạp được trên máy này")
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(1))
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    del mf["tep"][X.DUONG_KET_NOI_TRANG]
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    cu, ly_do = X.da_cu(vault, goc, BAY_GIO)
    assert cu and ly_do.startswith("bản đồ kết nối chứng cứ chưa có") and "tệp LẠ" not in ly_do   # chưa có trên đĩa
    (vault / X.DUONG_KET_NOI_TRANG).parent.mkdir(parents=True, exist_ok=True)
    (vault / X.DUONG_KET_NOI_TRANG).write_text("tệp trùng tên\n", encoding="utf-8")
    assert "tệp LẠ" in X.da_cu(vault, goc, BAY_GIO)[1]                                # có trên đĩa ⇒ nói ra đó là tệp lạ
    mf["la"] = [X.DUONG_KET_NOI_TRANG]
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    assert X.da_cu(vault, goc, BAY_GIO)[0] is False                                    # đã ghi nhận ⇒ không chạy nền vô ích
    ra = _chay(vault, goc)
    assert len(ra) == 1 and ra[0][1] == "🛎" and "1 tệp LẠ" in ra[0][2] and X.DUONG_KET_NOI_TRANG in ra[0][2]
    assert "--nhan-tu-manifest" in ra[0][3]


def test_khong_co_tep_la_thi_khong_dong_tep_la(tmp_path):
    goc = _goc(tmp_path)
    vault = _vault_voi_manifest(tmp_path, _gio_truoc(1), la=[])
    assert _chay(vault, goc) == []
