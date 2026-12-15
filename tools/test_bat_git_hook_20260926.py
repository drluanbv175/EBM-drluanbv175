"""tools/bat_git_hook.py — bật core.hooksPath=.githooks, không ghi đè lựa chọn khác của người dùng. 26/09/2026."""
from __future__ import annotations

import importlib.util
import os
import subprocess
from pathlib import Path

_TEP = Path(__file__).resolve().parent / "bat_git_hook.py"
_sp = importlib.util.spec_from_file_location("bat_git_hook_t", _TEP)
M = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(M)


def _repo(p: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(p)], check=True)
    (p / ".githooks").mkdir()
    (p / ".githooks" / "pre-commit").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8", newline="\n")
    return p


def test_bat_khi_chua_co(tmp_path):
    r = _repo(tmp_path / "a")
    assert M.hooks_path(r) is None
    assert M.bat(r) is True and M.hooks_path(r) == ".githooks"


def test_khong_ghi_de_thu_muc_hook_khac(tmp_path):
    r = _repo(tmp_path / "b")
    subprocess.run(["git", "-C", str(r), "config", "core.hooksPath", "hooks-rieng"], check=True)
    assert M.bat(r) is False and M.hooks_path(r) == "hooks-rieng"


def test_main_im_khi_on_va_ap_dung(monkeypatch, tmp_path):
    r = _repo(tmp_path / "c")
    monkeypatch.setattr(M, "cac_repo", lambda: [r])
    assert M.main(["--im-khi-on"]) == 1
    assert M.main(["--ap-dung"]) == 0 and M.main(["--im-khi-on"]) == 0


def test_tu_sua_chua_chay_muc_nay_ca_tren_cloud():
    nguon = (_TEP.parent / "tu_sua_chua.py").read_text(encoding="utf-8")
    assert '[PY, "tools/bat_git_hook.py", "--ap-dung"], True),' in nguon


def test_khong_doi_mode_tep_hook_khac(tmp_path):
    """Chỉ pre-commit được bật bit thực thi — post-commit track trong git giữ nguyên mode."""
    r = _repo(tmp_path / "d")
    post = r / ".githooks" / "post-commit"
    post.write_text("#!/bin/sh\n", encoding="utf-8", newline="\n")
    post.chmod(0o644)
    (r / ".githooks" / "pre-commit").chmod(0o644)
    truoc = post.stat().st_mode
    assert M.bat(r) is True
    assert post.stat().st_mode == truoc                 # mọi nền tảng: không đụng tệp hook khác
    if os.name != "nt":                                 # Windows không có bit thực thi POSIX
        assert post.stat().st_mode & 0o777 == 0o644
        assert (r / ".githooks" / "pre-commit").stat().st_mode & 0o100


# ---------------------------------------------------------------------------
# 16/12/2026 — /dev/null (TẮT mọi hook) phải báo 🔴 rõ ràng; bit thực thi của mọi hook track 100755.
# ---------------------------------------------------------------------------
def _git(r: Path, *a: str) -> None:
    subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True)


def _repo_co_pre_push(p: Path) -> Path:
    """Repo giả: pre-commit + pre-push track 100755, post-commit track 100644 (giống repo y khoa)."""
    r = _repo(p)
    (r / ".githooks" / "pre-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8", newline="\n")
    (r / ".githooks" / "post-commit").write_text("#!/bin/sh\n", encoding="utf-8", newline="\n")
    _git(r, "add", ".githooks")
    _git(r, "update-index", "--chmod=+x", ".githooks/pre-commit", ".githooks/pre-push")
    _git(r, "update-index", "--chmod=-x", ".githooks/post-commit")
    return r


def test_dev_null_bao_do_tat_moi_hook_va_khong_tu_ghi_de(monkeypatch, tmp_path, capsys):
    r = _repo(tmp_path / "e")
    _git(r, "config", "core.hooksPath", "/dev/null")
    ma, loi = M.trang_thai(r)
    assert ma == "tat" and loi.startswith("🔴") and "TẮT" in loi
    assert "config core.hooksPath .githooks" in loi and "config core.hooksPath /dev/null" in loi
    assert M.bat(r) is False and M.hooks_path(r) == "/dev/null"     # bat() cũng không ghi đè
    monkeypatch.setattr(M, "cac_repo", lambda: [r])
    assert M.main(["--im-khi-on"]) == 1
    assert "🔴" in capsys.readouterr().out
    assert M.main(["--ap-dung"]) == 2                    # không tự ghi đè lựa chọn TẮT
    assert M.hooks_path(r) == "/dev/null"
    assert "TẮT" in capsys.readouterr().out


def test_thu_muc_hook_khac_khong_phai_do(tmp_path):
    r = _repo(tmp_path / "f")
    _git(r, "config", "core.hooksPath", "hooks-rieng")
    ma, loi = M.trang_thai(r)
    assert ma == "khac" and loi.startswith("🟡")


def test_pre_push_mat_bit_x_bi_bao_va_duoc_tra_bit(monkeypatch, tmp_path, capsys):
    if os.name == "nt":                                 # Windows không có bit thực thi POSIX
        return
    r = _repo_co_pre_push(tmp_path / "g")
    _git(r, "config", "core.hooksPath", ".githooks")
    for t in ("pre-commit", "pre-push", "post-commit"):
        (r / ".githooks" / t).chmod(0o755 if t == "pre-commit" else 0o644)
    ma, loi = M.trang_thai(r)
    assert ma == "mat_x" and "pre-push" in loi and "post-commit" not in loi
    monkeypatch.setattr(M, "cac_repo", lambda: [r])
    assert M.main(["--im-khi-on"]) == 1
    capsys.readouterr()
    assert M.main(["--ap-dung"]) == 0
    assert (r / ".githooks" / "pre-push").stat().st_mode & 0o100
    assert (r / ".githooks" / "post-commit").stat().st_mode & 0o777 == 0o644   # tệp track 100644 giữ mode
    assert M.trang_thai(r)[0] == "ok" and M.main(["--im-khi-on"]) == 0


def test_tu_sua_chua_nhan_noi_ro_tat_va_bit_thuc_thi():
    nguon = (_TEP.parent / "tu_sua_chua.py").read_text(encoding="utf-8")
    assert "đang TẮT (core.hooksPath ≠ .githooks, kể cả /dev/null) hoặc hook mất bit thực thi" in nguon


def test_bat_do_lai_sau_khi_sua_khong_tu_nhan_thanh_cong(monkeypatch, tmp_path):
    """bat() phải ĐO LẠI sau khi sửa: còn mất bit (vd chmod không ăn trên ổ OneDrive) ⇒ False ⇒ main mã 2."""
    r = _repo(tmp_path / "h")
    monkeypatch.setattr(M, "trang_thai", lambda _r: ("mat_x", "🟡 h: hook mất bit thực thi"))
    monkeypatch.setattr(M, "cac_repo", lambda: [r])
    assert M.bat(r) is False
    assert M.main(["--ap-dung"]) == 2
