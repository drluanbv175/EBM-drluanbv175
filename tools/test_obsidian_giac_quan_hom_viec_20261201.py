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
          "so_rut_sha": X.sha16(SO), "tep": {}}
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
    uu, nhan, mo_ta, lenh = ra[0]
    assert (uu, nhan) == (2, "👤") and "KHÔNG bao giờ được làm mới" in mo_ta and "onedrive" in mo_ta.lower()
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
    assert ra[0][:2] == (1, "👤") and "chưa kiểm rút bài" in ra[0][2] and "so_xac_minh_nguon.py" in ra[0][3]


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
