"""Chốt 02/12/2026: worktree SẠCH mà nhánh đang có PR MỞ ⇒ GIỮ, không bao giờ vào nhóm «gỡ được».

Lỗi có thật: chạy khô `tools/don_worktree_tam.py` ngày 02/12/2026 xếp 44 worktree vào nhóm «gỡ được», trong đó có worktree
của 7 PR đang mở — kể cả worktree PR y khoa #471, nơi bác sĩ (vai PI) được dặn chạy lệnh ghi xác nhận cổng. Chạy `--ap-dung`
lúc đó sẽ gỡ mất nơi làm việc của một PR chưa gộp. «Sạch» chỉ nghĩa là «đã commit», không nghĩa là «xong việc».

Luật: có nhánh + có remote `origin` ⇒ hỏi danh sách PR đang mở; nhánh nằm trong đó ⇒ giữ; không hỏi được ⇒ «chưa đo được»
(không gỡ). Không có nhánh (HEAD tách) hoặc không có remote ⇒ không thể có PR ⇒ xét như cũ. Fixture tổng hợp, không dữ liệu
người bệnh. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import time
from pathlib import Path

import pytest

_TEP = Path(__file__).resolve().parent / "don_worktree_tam.py"
_spec = importlib.util.spec_from_file_location("_dwt_pr_mo_20261202", _TEP)
dwt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dwt)

REMOTE = "https://github.com/vi-du/repo-gia.git"


def _dung_goc(tmp: Path, ten_ds: list[str]) -> Path:
    g = tmp / "wt"
    g.mkdir()
    for ten in ten_ds:
        d = g / ten
        d.mkdir()
        (d / "noi_dung.txt").write_text("x" * 64, encoding="utf-8", newline="\n")
        (d / ".git").write_text("gitdir: /noi/khac/.git/worktrees/" + ten, encoding="utf-8", newline="\n")
    return g


def _gia_chay(nhanh: dict[str, str], remote: dict[str, str | None] | None = None, status: dict[str, str] | None = None,
              nhat_ky: list | None = None):
    """git giả: `nhanh[ten]` = tên nhánh (\"HEAD\" = tách); `remote[ten]` None = không có origin; `status` mặc định sạch."""
    remote = remote or {}
    status = status or {}

    def chay(args, cwd, giay=60):
        ten = Path(cwd).name
        a = list(args)
        if nhat_ky is not None:
            nhat_ky.append((ten, tuple(a[:2])))
        if a[:2] == ["status", "--porcelain"]:
            return 0, status.get(ten, "")
        if a[:3] == ["rev-parse", "--abbrev-ref", "HEAD"]:
            return 0, nhanh.get(ten, "HEAD") + "\n"
        if a[:3] == ["remote", "get-url", "origin"]:
            r = remote.get(ten, REMOTE)
            return (2, "") if r is None else (0, r + "\n")
        if a[:2] == ["rev-parse", "--git-common-dir"]:
            return 1, ""
        if a[:3] == ["log", "-1", "--format=%ct"]:
            # 03/12/2026: worktree giả là worktree CŨ — commit HEAD năm 2001 (chốt «mới hoạt động» không áp)
            return 0, "1000000000\n"
        if a[:2] == ["worktree", "remove"]:
            shutil.rmtree(a[-1], ignore_errors=True)
            return 0, ""
        return 0, ""
    return chay


def _pr(ds: set[str] | None, dem: list | None = None):
    def fn(d, remote):
        if dem is not None:
            dem.append(remote)
        return None if ds is None else set(ds)
    return fn


def test_quet_giu_worktree_co_pr_mo_va_gop_hoi_github_mot_lan(tmp_path):
    g = _dung_goc(tmp_path, ["pr-dang-mo", "da-gop", "tach-head"])
    dem: list = []
    kq = dwt.quet_day_du(g, chay=_gia_chay({"pr-dang-mo": "data/btm", "da-gop": "feat/cu", "tach-head": "HEAD"}),
                         do_dung_luong=False, pr_mo_fn=_pr({"data/btm"}, dem))
    assert kq["pr_mo"] == ["pr-dang-mo"]
    assert sorted(kq["sach"]) == ["da-gop", "tach-head"]
    assert "pr-dang-mo" not in kq["sach"] and kq["chua_do"] == []
    assert dem == [REMOTE], "một lượt quét chỉ hỏi GitHub MỘT lần cho mỗi repo (cache theo remote)"


def test_khong_hoi_duoc_github_thi_chua_do_khong_bao_gio_go_duoc(tmp_path):
    g = _dung_goc(tmp_path, ["co-nhanh"])
    kq = dwt.quet_day_du(g, chay=_gia_chay({"co-nhanh": "feat/x"}), do_dung_luong=False, pr_mo_fn=_pr(None))
    assert kq["chua_do"] == ["co-nhanh"] and kq["sach"] == [] and kq["pr_mo"] == []


def test_khong_co_remote_origin_thi_khong_the_co_pr_xet_nhu_cu(tmp_path):
    g = _dung_goc(tmp_path, ["noi-bo"])
    dem: list = []
    kq = dwt.quet_day_du(g, chay=_gia_chay({"noi-bo": "feat/x"}, remote={"noi-bo": None}), do_dung_luong=False,
                         pr_mo_fn=_pr(None, dem))
    assert kq["sach"] == ["noi-bo"] and dem == [], "không có remote ⇒ không hỏi GitHub, không xếp chưa đo được"


def test_ban_van_la_ban_khong_hoi_pr(tmp_path):
    g = _dung_goc(tmp_path, ["dang-sua"])
    dem: list = []
    kq = dwt.quet_day_du(g, chay=_gia_chay({"dang-sua": "data/btm"}, status={"dang-sua": " M a.py"}),
                         do_dung_luong=False, pr_mo_fn=_pr({"data/btm"}, dem))
    assert kq["ban"] == ["dang-sua"] and kq["pr_mo"] == [] and dem == []


def test_don_kiem_lai_pr_ngay_truoc_khi_go(tmp_path):
    """★ `don` không tin danh sách quét: tên được đưa vào nhưng PR đang mở ⇒ bỏ qua, thư mục còn nguyên."""
    g = _dung_goc(tmp_path, ["pr-dang-mo", "da-gop"])
    nk: list = []
    kq = dwt.don(["pr-dang-mo", "da-gop"], g, ap_dung=True,
                 chay=_gia_chay({"pr-dang-mo": "data/btm", "da-gop": "feat/cu"}, nhat_ky=nk),
                 pr_mo_fn=_pr({"data/btm"}))
    assert kq["da"] == ["da-gop"]
    assert ("pr-dang-mo", "nhánh đang có PR mở") in kq["bo_qua"]
    assert (g / "pr-dang-mo").is_dir() and not (g / "da-gop").exists()
    assert ("pr-dang-mo", ("worktree", "remove")) not in nk


def test_don_khong_hoi_duoc_pr_thi_khong_go(tmp_path):
    g = _dung_goc(tmp_path, ["co-nhanh"])
    kq = dwt.don(["co-nhanh"], g, ap_dung=True, chay=_gia_chay({"co-nhanh": "feat/x"}), pr_mo_fn=_pr(None))
    assert kq["da"] == [] and (g / "co-nhanh").is_dir()
    assert kq["bo_qua"][0][1].startswith("không hỏi được PR")


def test_chay_kho_cung_loai_worktree_pr_mo(tmp_path):
    g = _dung_goc(tmp_path, ["pr-dang-mo"])
    kq = dwt.don(["pr-dang-mo"], g, ap_dung=False, chay=_gia_chay({"pr-dang-mo": "data/btm"}),
                 pr_mo_fn=_pr({"data/btm"}))
    assert kq["da"] == [], "chạy khô không được báo «sẽ gỡ» worktree có PR mở"


def test_anh_chup_dem_pr_mo_vao_ung_vien(tmp_path):
    """Giác quan hòm việc tính worktree mới = ứng viên − so_ung_vien; quên pr_mo ⇒ đếm chúng thành «tạo sau lượt quét»."""
    tep = tmp_path / "so_do.json"
    dwt.ghi_so_do({"tong": 5, "sach": ["a"], "ban": ["b"], "pr_mo": ["c", "d"], "chua_do": ["e"],
                   "byte_tong": 0, "byte_sach": 0}, tep)
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["so_ung_vien"] == 5 and d["so_sach"] == 1


def test_pr_mo_gh_vang_gh_thi_none(monkeypatch, tmp_path):
    monkeypatch.setattr(dwt.shutil, "which", lambda _t: None)
    assert dwt._pr_mo_gh(tmp_path, REMOTE) is None


@pytest.mark.skipif(shutil.which("git") is None, reason="máy không có git")
def test_git_that_khong_remote_van_go_duoc_va_co_remote_hoi_pr(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    def g(*a, cwd=repo):
        subprocess.run(["git", *a], cwd=str(cwd), check=True, capture_output=True)
    g("init", "-q", "-b", "main")
    g("config", "user.email", "k@t.vn")
    g("config", "user.name", "kiem")
    (repo / "a.txt").write_text("1", encoding="utf-8", newline="\n")
    g("add", "-A")
    g("commit", "-qm", "đầu")
    goc = tmp_path / "wt"
    goc.mkdir()
    g("worktree", "add", "-q", "-b", "nhanh-pr", str(goc / "nhanh-pr"))
    g("worktree", "add", "-q", "-b", "nhanh-xong", str(goc / "nhanh-xong"))
    dem: list = []
    sau = time.time() + 48 * 3600       # 03/12/2026: worktree vừa tạo được giữ 24 giờ — giả lập «48 giờ sau»
    kq = dwt.quet_day_du(goc, do_dung_luong=False, pr_mo_fn=_pr({"nhanh-pr"}, dem), bay_gio=sau)
    assert sorted(kq["sach"]) == ["nhanh-pr", "nhanh-xong"] and dem == [], "chưa có origin ⇒ không thể có PR"
    g("remote", "add", "origin", REMOTE)
    kq = dwt.quet_day_du(goc, do_dung_luong=False, pr_mo_fn=_pr({"nhanh-pr"}, dem), bay_gio=sau)
    assert kq["pr_mo"] == ["nhanh-pr"] and kq["sach"] == ["nhanh-xong"] and dem == [REMOTE]
    d = dwt.don(["nhanh-pr", "nhanh-xong"], goc, ap_dung=True, pr_mo_fn=_pr({"nhanh-pr"}), bay_gio=sau)
    assert d["da"] == ["nhanh-xong"] and (goc / "nhanh-pr").is_dir()
