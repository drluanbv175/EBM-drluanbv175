"""Sổ xác minh nguồn → làm mới bản sao Obsidian THEO SỰ KIỆN (KN-07, 02/12/2026).

Ca thật: sổ rút bài đổi 01/12 21:03, vault Obsidian chỉ được làm mới 02/12 05:06 (hook đầu phiên không bắn trong phiên dài,
tiến trình ghi sổ không biết có bản sao cần tươi). `ghi_so` là MỘT cửa ghi sổ ⇒ phát tín hiệu ở đó. Mỗi test dưới đây là một
ĐỘT BIẾN có thật của ranh giới: sổ thật · ngoài test · có dashboard · tắt được · một lần · chạy NỀN lúc thoát · lỗi không
làm đổi gì (kết nối phụ, KN-09). Ngoại tuyến: sổ tạm trong tmp_path, không phóng tiến trình thật (Popen/atexit bị thay).
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

_THU_MUC = Path(__file__).resolve().parent
_TEP = _THU_MUC / "so_xac_minh_nguon.py"
_BG = {"loai": "pmid", "gia_tri": "1", "cac_dashboard": ["A.html"], "xac_minh_luc": "2026-12-02T09:00:00",
       "kiem_rut_luc": "2026-12-02T09:00:00", "ghi_chu_rut": "ok", "tieu_de": "t", "nguon_xac_minh": "pubmed"}


def _nap(ten: str):
    sp = importlib.util.spec_from_file_location(ten, _TEP)
    mod = importlib.util.module_from_spec(sp)
    sys.modules[ten] = mod
    sp.loader.exec_module(mod)
    return mod


class _Ghi:
    """Thay `atexit.register` và `subprocess.Popen` của mô-đun để ghi lại, KHÔNG đăng ký/phóng thật."""

    def __init__(self) -> None:
        self.dang_ky: list = []
        self.popen: list = []


@pytest.fixture()
def M(tmp_path, monkeypatch):
    """Mô-đun với sổ tạm coi như «sổ thật» (SO == _SO_THAT), có dashboard, KHÔNG ở chế độ test, môi trường sạch."""
    mod = _nap("so_xac_minh_lam_moi_obsidian_20261202")
    (tmp_path / "WebDashboard_A.html").write_text("<html></html>", encoding="utf-8")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "verify_dashboard.py").write_text("# cổng giả cho test\n", encoding="utf-8")
    so = tmp_path / ".so-xac-minh-nguon.json"
    monkeypatch.setattr(mod, "SO", so)
    monkeypatch.setattr(mod, "_SO_THAT", so)
    monkeypatch.setattr(mod, "DASH", tmp_path)
    monkeypatch.setattr(mod, "REPO", tmp_path)
    monkeypatch.setattr(mod, "_dang_chay_kiem_thu", lambda: False)
    monkeypatch.setattr(mod, "_DA_DANH_DAU_SO_THAT_DOI", False)
    monkeypatch.delenv("EBM_KHONG_LAM_MOI_OBSIDIAN", raising=False)
    ghi = _Ghi()
    monkeypatch.setattr(mod.atexit, "register", lambda f, *a, **k: ghi.dang_ky.append(f))

    def popen_gia(lenh, **kw):
        ghi.popen.append((lenh, kw))
        return object()
    monkeypatch.setattr(subprocess, "Popen", popen_gia)
    mod.ghi_lai = ghi
    return mod


def _ghi_mot_lan(M) -> None:
    M.ghi_so({"phien_ban": 1, "muc": {"pmid:1": dict(_BG)}})


# ── đường chính ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_ghi_so_that_dang_ky_lam_moi_obsidian_khi_thoat(M):
    _ghi_mot_lan(M)
    assert M.ghi_lai.dang_ky == [M._lam_moi_obsidian_khi_thoat]
    assert M.ghi_lai.popen == [], "ghi_so KHÔNG được phóng ngay — chỉ đánh dấu, phóng lúc thoát"


def test_dang_ky_dung_mot_lan_du_ghi_nhieu_lan(M):
    for _ in range(4):
        _ghi_mot_lan(M)
    assert len(M.ghi_lai.dang_ky) == 1


def test_khi_thoat_phong_dung_lenh_o_nen_tach_tien_trinh(M):
    M._lam_moi_obsidian_khi_thoat()
    assert len(M.ghi_lai.popen) == 1
    lenh, kw = M.ghi_lai.popen[0]
    assert lenh[0] == sys.executable and lenh[1].endswith("xuat_obsidian.py")
    assert lenh[2:] == ["--phong-nen", "--im", "--goc-du-lieu", str(M.REPO)], lenh
    assert kw["stdout"] is subprocess.DEVNULL and kw["stderr"] is subprocess.DEVNULL and kw["stdin"] is subprocess.DEVNULL
    assert kw.get("start_new_session") is True or kw.get("creationflags"), "phải tách hẳn khỏi tiến trình ghi"


def test_lenh_phong_khop_cong_cu_xuat_obsidian_that():
    """Cờ mà `ghi_so` truyền phải là cờ `xuat_obsidian.py` thật sự nhận (chạy thật, vault chưa bật ⇒ mã 0, không in)."""
    import os
    import tempfile
    # vault và gốc dữ liệu là HAI thư mục tạm riêng (vault lồng trong cây dữ liệu bị công cụ từ chối — rào đúng)
    with tempfile.TemporaryDirectory(prefix="slm_obs_g_") as goc, tempfile.TemporaryDirectory(prefix="slm_obs_v_") as vlt:
        env = {**os.environ, "PYTHONPYCACHEPREFIX": goc, "PYTHONDONTWRITEBYTECODE": "1"}
        r = subprocess.run([sys.executable, "-B", str(_THU_MUC / "xuat_obsidian.py"), "--phong-nen", "--im", "--goc-du-lieu", goc,
                            "--vault", str(Path(vlt) / "chua-bat")], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=env, timeout=120)
    assert r.returncode == 0 and r.stdout.strip() == "", (r.returncode, r.stdout, r.stderr)


# ── rào chắn: mỗi cái là một đột biến ───────────────────────────────────────────────────────────────────────────────
def test_ngoai_so_that_khong_phong(M, monkeypatch, tmp_path):
    """Test/hồi quy đổi `SO` sang thư mục tạm: ghi sổ tạm KHÔNG được làm mới vault bằng dữ liệu thật."""
    monkeypatch.setattr(M, "_SO_THAT", tmp_path / "so-that-o-cho-khac.json")
    _ghi_mot_lan(M)
    assert M.ghi_lai.dang_ky == []


def test_dang_chay_kiem_thu_khong_phong(M, monkeypatch):
    monkeypatch.setattr(M, "_dang_chay_kiem_thu", lambda: True)
    _ghi_mot_lan(M)
    assert M.ghi_lai.dang_ky == []


def test_mac_dinh_duoi_pytest_khong_phong_du_sai_het_dieu_kien_khac(M, monkeypatch):
    """Không vá `_dang_chay_kiem_thu`: bài này CHÍNH LÀ pytest ⇒ phải nhận ra và không phóng."""
    monkeypatch.undo()   # bỏ mọi vá của fixture để dùng hành vi thật của mô-đun
    mod = _nap("so_xac_minh_lam_moi_obsidian_20261202_mac_dinh")
    assert mod._dang_chay_kiem_thu() is True
    assert mod._co_the_lam_moi_obsidian() is False


def test_tat_bang_bien_moi_truong(M, monkeypatch):
    monkeypatch.setenv("EBM_KHONG_LAM_MOI_OBSIDIAN", "1")
    _ghi_mot_lan(M)
    assert M.ghi_lai.dang_ky == []


def test_bien_moi_truong_khac_1_khong_tat(M, monkeypatch):
    monkeypatch.setenv("EBM_KHONG_LAM_MOI_OBSIDIAN", "0")
    _ghi_mot_lan(M)
    assert len(M.ghi_lai.dang_ky) == 1


def test_khong_co_dashboard_that_khong_phong(M, tmp_path):
    (tmp_path / "WebDashboard_A.html").unlink()
    _ghi_mot_lan(M)
    assert M.ghi_lai.dang_ky == [], "worktree/bản sao trần không có dashboard thật ⇒ không có gì để sao"


def test_thieu_cong_verify_dashboard_khong_phong(M, tmp_path):
    """Gốc dữ liệu không đủ cổng (thư mục thử/bản sao trần) ⇒ công cụ xuất cũng không làm được gì ⇒ không phóng."""
    (tmp_path / "tools" / "verify_dashboard.py").unlink()
    _ghi_mot_lan(M)
    assert M.ghi_lai.dang_ky == []


def test_ghi_hong_khong_danh_dau(M):
    """Sổ trên đĩa HỎNG ⇒ `SoHongLoi`, không ghi gì ⇒ KHÔNG được coi là «sổ đã đổi»."""
    M.SO.write_text("{không phải json", encoding="utf-8")
    with pytest.raises(M.SoHongLoi):
        _ghi_mot_lan(M)
    assert M.ghi_lai.dang_ky == [] and M._DA_DANH_DAU_SO_THAT_DOI is False


# ── kết nối PHỤ: lỗi không bao giờ đổi gì của sổ rút bài (KN-09) ────────────────────────────────────────────────────
def test_phong_loi_khong_nem_ra_khi_thoat(M, monkeypatch):
    def hong(*a, **k):
        raise OSError("không phóng được")
    monkeypatch.setattr(subprocess, "Popen", hong)
    M._lam_moi_obsidian_khi_thoat()   # không ném


def test_thieu_cong_cu_xuat_obsidian_khong_phong_va_khong_ne(M, monkeypatch, tmp_path):
    monkeypatch.setattr(M, "__file__", str(tmp_path / "so_xac_minh_nguon.py"))
    M._lam_moi_obsidian_khi_thoat()
    assert M.ghi_lai.popen == []


def test_dang_ky_loi_khong_lam_hong_ghi_so_va_noi_dung_so_khong_doi(M, monkeypatch):
    def hong(*a, **k):
        raise RuntimeError("atexit hỏng")
    monkeypatch.setattr(M.atexit, "register", hong)
    _ghi_mot_lan(M)   # không ném
    tren_dia = json.loads(M.SO.read_text(encoding="utf-8"))
    assert tren_dia["muc"]["pmid:1"]["gia_tri"] == "1" and tren_dia["phien_ban"] == 1


def test_noi_dung_so_giong_het_khi_co_va_khong_co_tin_hieu(M, monkeypatch, tmp_path):
    """Tín hiệu làm mới không được làm đổi MỘT byte của sổ."""
    _ghi_mot_lan(M)
    co = M.SO.read_bytes()
    monkeypatch.setenv("EBM_KHONG_LAM_MOI_OBSIDIAN", "1")
    M.SO.unlink()
    _ghi_mot_lan(M)
    assert M.SO.read_bytes() == co


# ── nối dây: tệp nguồn thật ─────────────────────────────────────────────────────────────────────────────────────────
def test_ghi_so_thuc_su_goi_ham_danh_dau_sau_khi_ghi_thanh_cong():
    """`ghi_so` PHẢI gọi `_ghi_nhan_so_that_da_doi()` — đo trên cây cú pháp (không khớp bình luận/chuỗi)."""
    import ast
    cay = ast.parse(_TEP.read_text(encoding="utf-8"))
    ham = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "ghi_so")
    goi = [n for n in ast.walk(ham) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
           and n.func.id == "_ghi_nhan_so_that_da_doi"]
    assert len(goi) == 1
    thay = [n for n in ast.walk(ham) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_thay_nguyen_tu"]
    assert thay and goi[0].lineno > thay[0].lineno, "phải gọi SAU khi thay tệp nguyên tử thành công"
