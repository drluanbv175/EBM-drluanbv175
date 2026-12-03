"""Chốt 03/12/2026: worktree SẠCH, không PR mở, nhưng có HOẠT ĐỘNG GIT trong 24 giờ qua ⇒ GIỮ, không vào nhóm «gỡ được».

Lỗi có thật: chạy khô `tools/don_worktree_tam.py` ngày 03/12/2026 xếp 65 worktree vào nhóm «gỡ được», trong đó
`ap-dung-da-dinh-danh-20261203` vừa được một phiên khác tạo 6 phút trước. Phiên đó chưa sửa gì nên worktree còn sạch, và
chưa tới bước mở PR nên chốt «PR đang mở» (02/12) không bắt được. Ngoài ra còn 38 worktree khác có hoạt động trong 24 giờ.
Chạy `--ap-dung` lúc đó sẽ gỡ mất chỗ làm việc của phiên đang chạy. Như vậy «sạch + không PR» chưa có nghĩa là «xong việc».

Luật: mốc hoạt động = max(thời điểm commit của HEAD, mtime `logs/HEAD`/`HEAD` trong thư mục git RIÊNG của worktree);
mốc < `GIU_MOI_HOAT_DONG_GIO` giờ ⇒ giữ; không đo được mốc ⇒ «chưa đo được» (không gỡ). KHÔNG dùng mtime `index`, vì
chính `git status` của lượt quét có thể ghi lại index. Fixture tổng hợp, không dữ liệu người bệnh. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

_TEP = Path(__file__).resolve().parent / "don_worktree_tam.py"
_spec = importlib.util.spec_from_file_location("_dwt_moi_hoat_dong_20261203", _TEP)
dwt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dwt)

BAY_GIO = 1_796_000_000.0          # mốc giả cố định cho bộ kiểm git giả
GIO = 3600.0


def _dung_goc(tmp: Path, ten_ds: list[str]) -> Path:
    g = tmp / "wt"
    g.mkdir()
    for ten in ten_ds:
        d = g / ten
        d.mkdir()
        (d / "noi_dung.txt").write_text("x" * 64, encoding="utf-8", newline="\n")
        (d / ".git").write_text("gitdir: /noi/khac/.git/worktrees/" + ten, encoding="utf-8", newline="\n")
    return g


def _gia_chay(moc_commit: dict[str, float | None], git_dir: dict[str, Path] | None = None, nhat_ky: list | None = None):
    """git giả: sạch, HEAD tách (không thể có PR); `moc_commit[ten]` None = `git log` lỗi; `git_dir[ten]` = thư mục git riêng."""
    git_dir = git_dir or {}

    def chay(args, cwd, giay=60):
        ten = Path(cwd).name
        a = list(args)
        if nhat_ky is not None:
            nhat_ky.append((ten, tuple(a[:2])))
        if a[:2] == ["status", "--porcelain"]:
            return 0, ""
        if a[:3] == ["rev-parse", "--abbrev-ref", "HEAD"]:
            return 0, "HEAD\n"
        if a[:3] == ["log", "-1", "--format=%ct"]:
            m = moc_commit.get(ten)
            return (128, "") if m is None else (0, f"{int(m)}\n")
        if a[:2] == ["rev-parse", "--git-dir"]:
            p = git_dir.get(ten)
            return (128, "") if p is None else (0, str(p) + "\n")
        if a[:2] == ["rev-parse", "--git-common-dir"]:
            return 1, ""
        if a[:2] == ["worktree", "remove"]:
            shutil.rmtree(a[-1], ignore_errors=True)
            return 0, ""
        return 0, ""
    return chay


def _git_dir(tmp: Path, ten: str, logs_head: float | None, index: float | None = None) -> Path:
    """Thư mục git riêng giả của worktree: `logs/HEAD` + `HEAD` mang mtime `logs_head`; `index` mang mtime `index`."""
    gd = tmp / "gitdir" / ten
    (gd / "logs").mkdir(parents=True)
    if logs_head is not None:
        for t in (gd / "logs" / "HEAD", gd / "HEAD"):
            t.write_text("x\n", encoding="utf-8", newline="\n")
            os.utime(t, (logs_head, logs_head))
    if index is not None:
        (gd / "index").write_text("i\n", encoding="utf-8", newline="\n")
        os.utime(gd / "index", (index, index))
    return gd


# ───────────────────────── phân loại khi quét ─────────────────────────

def test_hoat_dong_trong_24_gio_thi_giu_qua_24_gio_thi_go_duoc(tmp_path):
    g = _dung_goc(tmp_path, ["vua-tao", "cu-hai-ngay", "sat-nguong", "dung-nguong"])
    moc = {"vua-tao": BAY_GIO - 0.1 * GIO, "cu-hai-ngay": BAY_GIO - 48 * GIO,
           "sat-nguong": BAY_GIO - 23.9 * GIO, "dung-nguong": BAY_GIO - 24 * GIO}
    kq = dwt.quet_day_du(g, chay=_gia_chay(moc), do_dung_luong=False, bay_gio=BAY_GIO)
    assert sorted(kq["moi"]) == ["sat-nguong", "vua-tao"]
    assert sorted(kq["sach"]) == ["cu-hai-ngay", "dung-nguong"], "đủ 24 giờ không hoạt động ⇒ gỡ được"
    assert kq["chua_do"] == []


def test_khong_do_duoc_moc_hoat_dong_thi_chua_do_khong_bao_gio_go_duoc(tmp_path):
    g = _dung_goc(tmp_path, ["mu"])
    kq = dwt.quet_day_du(g, chay=_gia_chay({"mu": None}), do_dung_luong=False, bay_gio=BAY_GIO)
    assert kq["chua_do"] == ["mu"] and kq["sach"] == [] and kq["moi"] == []


def test_worktree_moi_tao_tren_commit_cu_van_giu_nho_logs_HEAD(tmp_path):
    """★ Đúng dạng sự cố: worktree tạo HÔM NAY từ một commit CŨ — mốc commit không nói được, nhật ký HEAD thì nói được."""
    g = _dung_goc(tmp_path, ["tao-tu-nhanh-cu"])
    gd = _git_dir(tmp_path, "tao-tu-nhanh-cu", logs_head=BAY_GIO - 0.1 * GIO)
    kq = dwt.quet_day_du(g, chay=_gia_chay({"tao-tu-nhanh-cu": BAY_GIO - 400 * GIO}, {"tao-tu-nhanh-cu": gd}),
                         do_dung_luong=False, bay_gio=BAY_GIO)
    assert kq["moi"] == ["tao-tu-nhanh-cu"] and kq["sach"] == []


def test_khong_doc_mtime_index_vi_git_status_co_the_ghi_lai_index(tmp_path):
    """★ `git status` của chính lượt quét có thể ghi lại `index` ⇒ đọc mtime index thì mọi worktree trông như vừa hoạt động."""
    g = _dung_goc(tmp_path, ["cu-that"])
    gd = _git_dir(tmp_path, "cu-that", logs_head=BAY_GIO - 72 * GIO, index=BAY_GIO - 60.0)
    kq = dwt.quet_day_du(g, chay=_gia_chay({"cu-that": BAY_GIO - 72 * GIO}, {"cu-that": gd}),
                         do_dung_luong=False, bay_gio=BAY_GIO)
    assert kq["sach"] == ["cu-that"] and kq["moi"] == []


def test_anh_chup_dem_nhom_moi_vao_ung_vien(tmp_path):
    """Giác quan hòm việc tính worktree tạo sau lượt quét = ứng viên − so_ung_vien; quên «moi» ⇒ đếm chúng thành mới tạo."""
    tep = tmp_path / "so_do.json"
    dwt.ghi_so_do({"tong": 6, "sach": ["a"], "ban": ["b"], "pr_mo": ["c"], "moi": ["d", "e"], "chua_do": ["f"],
                   "byte_tong": 0, "byte_sach": 0}, tep)
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["so_ung_vien"] == 6 and d["so_sach"] == 1


# ───────────────────────── kiểm lại ngay trước khi gỡ ─────────────────────────

def test_don_kiem_lai_hoat_dong_ngay_truoc_khi_go(tmp_path):
    """★ `don` không tin danh sách quét: tên được đưa vào nhưng vừa hoạt động ⇒ bỏ qua, thư mục còn nguyên, không lệnh gỡ."""
    g = _dung_goc(tmp_path, ["vua-tao", "cu"])
    nk: list = []
    kq = dwt.don(["vua-tao", "cu"], g, ap_dung=True,
                 chay=_gia_chay({"vua-tao": BAY_GIO - 60.0, "cu": BAY_GIO - 48 * GIO}, nhat_ky=nk), bay_gio=BAY_GIO)
    assert kq["da"] == ["cu"]
    ly_do = dict(kq["bo_qua"])["vua-tao"]
    assert "phiên khác có thể đang làm" in ly_do
    assert (g / "vua-tao").is_dir() and not (g / "cu").exists()
    assert ("vua-tao", ("worktree", "remove")) not in nk


def test_chay_kho_khong_bao_se_go_worktree_vua_hoat_dong(tmp_path):
    g = _dung_goc(tmp_path, ["vua-tao"])
    kq = dwt.don(["vua-tao"], g, ap_dung=False, chay=_gia_chay({"vua-tao": BAY_GIO - 60.0}), bay_gio=BAY_GIO)
    assert kq["da"] == []


def test_don_khong_do_duoc_moc_thi_khong_go(tmp_path):
    g = _dung_goc(tmp_path, ["mu"])
    kq = dwt.don(["mu"], g, ap_dung=True, chay=_gia_chay({"mu": None}), bay_gio=BAY_GIO)
    assert kq["da"] == [] and (g / "mu").is_dir()
    assert "chưa đo được" in dict(kq["bo_qua"])["mu"]


# ───────────────────────── git thật ─────────────────────────

def _repo_git(tmp: Path, ngay_commit: str | None = None) -> tuple[Path, callable]:
    repo = tmp / "repo"
    repo.mkdir()
    env = dict(os.environ)
    if ngay_commit:
        env["GIT_COMMITTER_DATE"] = env["GIT_AUTHOR_DATE"] = ngay_commit

    def g(*a, cwd=repo):
        subprocess.run(["git", *a], cwd=str(cwd), check=True, capture_output=True, env=env)
    g("init", "-q", "-b", "main")
    g("config", "user.email", "k@t.vn")
    g("config", "user.name", "kiem")
    (repo / "a.txt").write_text("1", encoding="utf-8", newline="\n")
    g("add", "-A")
    g("commit", "-qm", "đầu")
    return repo, g


@pytest.mark.skipif(shutil.which("git") is None, reason="máy không có git")
def test_git_that_worktree_vua_tao_duoc_giu_het_han_thi_go_duoc(tmp_path):
    """Đầu–cuối trên git THẬT: worktree vừa tạo ⇒ giữ, `--ap-dung` không gỡ; 48 giờ sau ⇒ gỡ được."""
    _repo, g = _repo_git(tmp_path)
    goc = tmp_path / "wt"
    goc.mkdir()
    g("worktree", "add", "-q", "-b", "vua-tao", str(goc / "vua-tao"))
    kq = dwt.quet_day_du(goc, do_dung_luong=False)
    assert kq["moi"] == ["vua-tao"] and kq["sach"] == [] and kq["chua_do"] == []
    assert dwt.don(["vua-tao"], goc, ap_dung=True)["da"] == [] and (goc / "vua-tao").is_dir()
    sau = time.time() + 48 * GIO
    assert dwt.quet_day_du(goc, do_dung_luong=False, bay_gio=sau)["sach"] == ["vua-tao"]
    assert dwt.don(["vua-tao"], goc, ap_dung=True, bay_gio=sau)["da"] == ["vua-tao"]
    assert not (goc / "vua-tao").exists()


@pytest.mark.skipif(shutil.which("git") is None, reason="máy không có git")
def test_git_that_worktree_moi_tren_commit_nam_2001_van_giu(tmp_path):
    """★ git THẬT: commit HEAD năm 2001, worktree tạo bây giờ ⇒ vẫn giữ (mốc lấy từ nhật ký HEAD của worktree)."""
    _repo, g = _repo_git(tmp_path, ngay_commit="2001-09-09T01:46:40+00:00")
    goc = tmp_path / "wt"
    goc.mkdir()
    g("worktree", "add", "-q", "-b", "tu-commit-cu", str(goc / "tu-commit-cu"))
    rc, out = dwt._chay_git(["log", "-1", "--format=%ct"], goc / "tu-commit-cu")
    assert rc == 0 and int(out.strip()) < time.time() - 365 * 24 * GIO, "fixture phải thật sự có commit cũ"
    kq = dwt.quet_day_du(goc, do_dung_luong=False)
    assert kq["moi"] == ["tu-commit-cu"] and kq["sach"] == []


@pytest.mark.skipif(shutil.which("git") is None, reason="máy không có git")
def test_bang_in_noi_ro_nhom_giu_vi_moi_hoat_dong(tmp_path, monkeypatch, capsys):
    _repo, g = _repo_git(tmp_path)
    goc = tmp_path / "wt"
    goc.mkdir()
    g("worktree", "add", "-q", "-b", "vua-tao", str(goc / "vua-tao"))
    monkeypatch.setattr(dwt, "SO_DO", tmp_path / "state" / "so-do.json")
    assert dwt.main(["--goc", str(goc)]) == 0
    ra = capsys.readouterr().out
    assert "giữ — hoạt động < 24 giờ:    1" in ra and "chạy khô: 0 worktree sẽ được gỡ" in ra


# ───────────────────────── giác quan hòm việc kể đủ nhóm giữ (03/12/2026, sau lượt dọn thật) ─────────────────────────

def _so_do_that(tmp: Path, **kv) -> Path:
    import datetime as dt
    d = {"do_luc": dt.datetime.now().isoformat(timespec="seconds"), "tong": 0, "byte_tong": 0, "byte_sach": 0}
    d.update(kv)
    p = tmp / "so-do.json"
    p.write_text(json.dumps(d), encoding="utf-8", newline="\n")
    return p


def test_anh_chup_ghi_so_pr_mo_va_so_moi(tmp_path):
    tep = tmp_path / "so_do.json"
    dwt.ghi_so_do({"tong": 6, "sach": [], "ban": ["b"], "pr_mo": ["c", "d"], "moi": ["e", "f", "g"], "chua_do": [],
                   "byte_tong": 0, "byte_sach": 0}, tep)
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["so_pr_mo"] == 2 and d["so_moi"] == 3


def test_dong_thong_tin_ke_ca_nhom_moi_hoat_dong_va_pr_mo(tmp_path):
    """★ Ca thật 03/12 sau lượt dọn: 0 sạch, 31 dở, 2 PR mở, 40 mới hoạt động, tổng ≈ 4,6 GB. Dòng ⓘ cũ chỉ kể «31 worktree
    còn việc dở, bản sao lưu và thư mục thường» — bỏ sót 42 worktree đang được giữ vì lý do khác."""
    goc = tmp_path / "wt"
    goc.mkdir()
    for i in range(73):
        (goc / f"w{i:03}").mkdir()
        (goc / f"w{i:03}" / ".git").write_text("gitdir: /noi/khac", encoding="utf-8", newline="\n")
    sd = _so_do_that(tmp_path, tong=166, so_sach=0, so_ung_vien=73, so_ban=31, so_pr_mo=2, so_moi=40,
                     byte_tong=int(4.6 * (1 << 30)), byte_sach=0)
    tt: list[str] = []
    viec, chet = dwt.giac_quan(goc, tep_so_do=sd, thong_tin=tt)
    assert viec == [] and chet == [] and len(tt) == 1
    assert "31 worktree còn việc dở" in tt[0] and "2 worktree có PR đang mở" in tt[0]
    assert "40 worktree hoạt động < 24 giờ" in tt[0] and "máy không gỡ" in tt[0]


def test_dong_viec_ke_ca_pr_mo_va_moi_hoat_dong_trong_nhom_giu(tmp_path):
    """Dòng 🛎 (phần gỡ được vượt ngưỡng) phải nói phần giữ gồm cả PR đang mở và hoạt động gần đây — đo trên CHÍNH dòng sinh ra."""
    goc = tmp_path / "wt"
    goc.mkdir()
    n = dwt.NGUONG_SO + 10
    for i in range(n):
        (goc / f"w{i:03}").mkdir()
        (goc / f"w{i:03}" / ".git").write_text("gitdir: /noi/khac", encoding="utf-8", newline="\n")
    sd = _so_do_that(tmp_path, tong=n, so_sach=dwt.NGUONG_SO, so_ung_vien=n, so_ban=4, so_pr_mo=2, so_moi=4,
                     byte_tong=int(1 * (1 << 30)), byte_sach=0)
    viec, _ = dwt.giac_quan(goc, tep_so_do=sd)
    assert len(viec) == 1 and viec[0][1] == "🛎"
    dong = viec[0][2]
    assert "PR đang mở" in dong and "hoạt động < 24 giờ" in dong and "luôn được giữ" in dong
