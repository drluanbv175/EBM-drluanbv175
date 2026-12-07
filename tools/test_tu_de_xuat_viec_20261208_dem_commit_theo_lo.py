"""Bộ đếm «commit chưa đẩy» tính THEO LÔ phải cho ĐÚNG kết quả của `git cherry` từng nhánh — vá 08/12/2026 (YC-21).

Đo 08/12: `dem_commit_chua_co_tren_remote` chiếm 508/692 giây của `tu_de_xuat_viec.py` — một `git cherry` cho MỖI nhánh
(252 nhánh ở repo y khoa) và một `gh api` cho MỖI commit merge (92 lệnh = 66 giây). Bản vá tính mã bản vá một lượt, tập commit
theo nhánh từ đồ thị cha trong bộ nhớ, gọi gh song song và nhớ kết quả DƯƠNG. Các phép thử ở đây giữ hai điều: (1) cùng kết
quả với `git cherry` thật; (2) số lệnh git KHÔNG tăng theo số nhánh. Ngoại tuyến: remote là repo trần tạm.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
from pathlib import Path

_TEP = Path(__file__).resolve().parent / "tu_de_xuat_viec.py"
_sp = importlib.util.spec_from_file_location("tu_de_xuat_viec_dem_theo_lo", _TEP)
M = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(M)


def _g(cay: Path, *a: str, ngay: str | None = None) -> str:
    env = dict(os.environ)
    if ngay:
        env.update(GIT_AUTHOR_DATE=ngay, GIT_COMMITTER_DATE=ngay)
    return subprocess.run(["git", *a], cwd=cay, check=True, capture_output=True, text=True, env=env,
                          encoding="utf-8", errors="replace").stdout.strip()


def _commit(cay: Path, ten: str, noi_dung: str, thong_diep: str, ngay: str = "2026-12-01T08:00:00+07:00") -> str:
    (cay / ten).write_text(noi_dung, encoding="utf-8", newline="\n")
    _g(cay, "add", ten)
    _g(cay, "commit", "-q", "-m", thong_diep, ngay=ngay)
    return _g(cay, "rev-parse", "HEAD")


def _repo(tmp_path: Path) -> Path:
    tran = tmp_path / "remote.git"
    _g(tmp_path, "init", "--bare", "-q", "-b", "main", str(tran))
    cay = tmp_path / "cay"
    cay.mkdir()
    _g(cay, "init", "-q", "-b", "main")
    _g(cay, "config", "user.email", "t@t")
    _g(cay, "config", "user.name", "t")
    _commit(cay, "goc.txt", "goc\n", "goc")
    _g(cay, "remote", "add", "origin", str(tran))
    _g(cay, "push", "-q", "-u", "origin", "main")
    _g(cay, "remote", "set-head", "origin", "main")
    return cay


def _kich_ban_bon_nhanh(cay: Path) -> None:
    """b1: một commit đã được cherry-pick lên main (git cherry «-»); b2: commit mới («+»); b3: hai commit, một trùng main;
    b4: commit + merge main vào nhánh (cherry bỏ merge)."""
    _g(cay, "switch", "-q", "-c", "b1", "main")
    s1 = _commit(cay, "b1.txt", "b1\n", "feat: b1 da gop bang cherry-pick")
    _g(cay, "switch", "-q", "-c", "b2", "main")
    _commit(cay, "b2.txt", "b2\n", "feat: b2 chua gop")
    _g(cay, "switch", "-q", "-c", "b3", "main")
    s3a = _commit(cay, "b3a.txt", "b3a\n", "feat: b3a se trung main")
    _commit(cay, "b3b.txt", "b3b\n", "feat: b3b chua gop")
    _g(cay, "switch", "-q", "-c", "b4", "main")
    _commit(cay, "b4.txt", "b4\n", "feat: b4 truoc merge")
    _g(cay, "switch", "-q", "main")
    _g(cay, "cherry-pick", s1, ngay="2026-12-02T08:00:00+07:00")
    _g(cay, "cherry-pick", s3a, ngay="2026-12-02T09:00:00+07:00")
    _commit(cay, "main2.txt", "m2\n", "feat: main tien len", ngay="2026-12-02T10:00:00+07:00")
    _g(cay, "push", "-q", "origin", "main")
    _g(cay, "switch", "-q", "b4")
    _g(cay, "merge", "-q", "--no-ff", "--no-edit", "origin/main", ngay="2026-12-03T08:00:00+07:00")
    _g(cay, "switch", "-q", "main")


def _do_cu_bang_git_cherry(cay: Path, nen: str, dinh: dict[str, str], chua: set[str]) -> tuple[set[str], dict]:
    """Phép đo CHUẨN — đúng cách bản trước 08/12 làm: một `git cherry` mỗi nhánh."""
    trung: set[str] = set()
    cua: dict[str, set[str]] = {}
    for ten, ma in dinh.items():
        dong = [x.split() for x in _g(cay, "cherry", nen, ma).splitlines() if x.strip()]
        cua[ten] = {s for _, s in dong if s in chua}
        trung |= {s for d, s in dong if d == "-" and s in chua}
    return trung, cua


def _do_moi(cay: Path) -> tuple[str, dict, dict[str, str], set[str]]:
    dong = [x.split() for x in _g(cay, "rev-list", "--parents", "--branches", "--not", "--remotes").splitlines()]
    cha_cua = {x[0]: x[1:] for x in dong}
    dinh = {}
    for d in _g(cay, "for-each-ref", "--format=%(objectname) %(refname:short)", "refs/heads").splitlines():
        ma, _, ten = d.partition(" ")
        if ma in cha_cua:
            dinh[ten] = ma
    return "refs/remotes/origin/main", cha_cua, dinh, set(cha_cua)


def test_lo_khop_git_cherry_tung_nhanh(tmp_path):
    cay = _repo(tmp_path)
    _kich_ban_bon_nhanh(cay)
    nen, cha_cua, dinh, chua = _do_moi(cay)
    trung_chuan, cua_chuan = _do_cu_bang_git_cherry(cay, nen, dinh, chua)
    assert len(trung_chuan) == 2, "kịch bản phải có đúng 2 commit trùng bản vá (b1, b3a)"
    assert M._trung_ban_va_lo(cay, nen, cha_cua, sorted(set(dinh.values()))) == trung_chuan
    assert {t: M._commit_chua_day_cua_dinh(m, cha_cua) for t, m in dinh.items()} == cua_chuan


def test_chia_lo_merge_base_van_dung(tmp_path, monkeypatch):
    """Dòng lệnh Windows giới hạn ~32K ký tự ⇒ merge-base chia lô; chia lô chỉ được làm vùng so RỘNG hơn, không sai."""
    cay = _repo(tmp_path)
    _kich_ban_bon_nhanh(cay)
    nen, cha_cua, dinh, chua = _do_moi(cay)
    trung_chuan, _ = _do_cu_bang_git_cherry(cay, nen, dinh, chua)
    monkeypatch.setattr(M, "_LO_DINH_MERGE_BASE", 1)
    assert M._trung_ban_va_lo(cay, nen, cha_cua, sorted(set(dinh.values()))) == trung_chuan


def test_ham_tong_dung_va_khong_goi_git_cherry(tmp_path, monkeypatch):
    cay = _repo(tmp_path)
    _kich_ban_bon_nhanh(cay)
    lenh: list[list[str]] = []
    goc = M._chay

    def ghi(cmd, giay=120, cwd=None):
        lenh.append(cmd)
        return goc(cmd, giay, cwd)

    monkeypatch.setattr(M, "_chay", ghi)
    ct: dict = {}
    n, nhanh = M.dem_commit_chua_co_tren_remote(cay, ct)
    # b2 (1) + b3b (1) + b4: commit riêng (1) + commit merge (merge không sạch? sạch nhưng nhánh còn commit thật ⇒ giữ) = 4
    assert (n, nhanh) == (4, ["b2", "b3", "b4"])
    assert len(ct["trung_ban_va"]) == 2 and ct["nhanh_da_gop"] == ["b1"]
    assert not any("cherry" in c for c in lenh), "không được quay lại một `git cherry` mỗi nhánh"


def _so_lenh_git(tmp_path: Path, so_nhanh: int, monkeypatch) -> int:
    tmp_path.mkdir()
    cay = _repo(tmp_path)
    for i in range(so_nhanh):
        _g(cay, "switch", "-q", "-c", f"n{i:02d}", "main")
        _commit(cay, f"n{i}.txt", f"{i}\n", f"feat: nhanh so {i:02d} chua gop")
    _g(cay, "switch", "-q", "main")
    dem = [0]
    goc = M._chay

    def dem_lenh(cmd, giay=120, cwd=None):
        dem[0] += 1
        return goc(cmd, giay, cwd)

    monkeypatch.setattr(M, "_chay", dem_lenh)
    n, nhanh = M.dem_commit_chua_co_tren_remote(cay)
    assert n == so_nhanh and len(nhanh) == so_nhanh
    return dem[0]


def test_so_lenh_git_khong_tang_theo_so_nhanh(tmp_path, monkeypatch):
    """Lỗi thật 08/12: số lệnh tỷ lệ với số nhánh ⇒ hòm việc 692 giây. Nay 3 nhánh hay 12 nhánh cùng số lệnh."""
    it = _so_lenh_git(tmp_path / "a", 3, monkeypatch)
    nhieu = _so_lenh_git(tmp_path / "b", 12, monkeypatch)
    assert it == nhieu, f"3 nhánh: {it} lệnh, 12 nhánh: {nhieu} lệnh — số lệnh lại tăng theo nhánh"


def test_ong_va_ma_ban_va_tra_none_khi_git_loi(tmp_path):
    """Không đo được ⇒ None (bên gọi không lọc gì), không bao giờ là «rỗng» (BH08)."""
    assert M._chay_ong(["git", "-C", str(tmp_path), "log", "--stdin"], ["git", "patch-id", "--stable"], "HEAD\n") is None
    (tmp_path / "r").mkdir()
    cay = _repo(tmp_path / "r")
    assert M._ma_ban_va(cay, ["khong-co-rev-nay"], tung_commit=False) is None


# ── bộ nhớ đệm kết quả DƯƠNG của «commit thuộc PR đã gộp» ───────────────────────────────────────────────────────────
_SHA_A = "a" * 40
_SHA_B = "b" * 40


def _gia_gh(monkeypatch, tmp_path: Path, gop: dict[str, str]) -> list[str]:
    goi: list[str] = []

    def chay(cmd, giay=120, cwd=None):
        if cmd[:2] == ["gh", "api"]:
            sha = cmd[2].split("/")[-2]
            goi.append(sha)
            return gop.get(sha, "") + ("\n" if sha in gop else "")
        if "log" in cmd and "--format=%cI" in cmd:
            return "2026-12-01T08:00:00+07:00\n"
        return ""

    monkeypatch.setattr(M, "_chay", chay)
    monkeypatch.setattr(M, "_chu_repo_github", lambda duong: "chu/repo")
    monkeypatch.setattr(M, "TEP_CACHE_PR_DA_GOP", tmp_path / "state" / "pr-da-gop-cache.json")
    monkeypatch.setattr(M, "_CACHE_PR", None)
    monkeypatch.setattr(M, "_CACHE_PR_BAN", False)
    return goi


def test_ket_qua_duong_duoc_nho_am_khong_nho(tmp_path, monkeypatch):
    goi = _gia_gh(monkeypatch, tmp_path, {_SHA_A: "2026-12-02T01:00:00Z"})
    assert M._pr_da_gop_chua_commit(tmp_path, _SHA_A) is True
    assert M._pr_da_gop_chua_commit(tmp_path, _SHA_A) is True
    assert goi.count(_SHA_A) == 1, "kết quả dương phải được nhớ"
    assert M._pr_da_gop_chua_commit(tmp_path, _SHA_B) is False
    assert M._pr_da_gop_chua_commit(tmp_path, _SHA_B) is False
    assert goi.count(_SHA_B) == 2, "kết quả âm KHÔNG được nhớ (PR có thể gộp sau)"
    M._ghi_cache_pr()
    luu = json.loads(M.TEP_CACHE_PR_DA_GOP.read_text(encoding="utf-8"))
    assert set(luu["chu/repo"]) == {_SHA_A}


def test_pr_gop_truoc_commit_khong_tinh_khong_nho(tmp_path, monkeypatch):
    goi = _gia_gh(monkeypatch, tmp_path, {_SHA_A: "2026-11-30T01:00:00Z"})
    assert M._pr_da_gop_chua_commit(tmp_path, _SHA_A) is False
    assert M._pr_da_gop_chua_commit(tmp_path, _SHA_A) is False
    assert goi.count(_SHA_A) == 2


def test_tep_dem_hong_hoac_la_coi_nhu_rong(tmp_path, monkeypatch):
    """Tệp đệm lạ (giá trị không phải chuỗi) ⇒ hỏi lại mạng — không bao giờ suy «đã gộp» từ tệp lạ."""
    goi = _gia_gh(monkeypatch, tmp_path, {})
    M.TEP_CACHE_PR_DA_GOP.parent.mkdir(parents=True)
    M.TEP_CACHE_PR_DA_GOP.write_text(json.dumps({"chu/repo": {_SHA_A: 1}}), encoding="utf-8", newline="\n")
    assert M._pr_da_gop_chua_commit(tmp_path, _SHA_A) is False
    assert goi == [_SHA_A]


def test_ghi_json_co_giay_chay_khi_do_vang_khi_khong(tmp_path):
    """YC-21 đọc `giay_chay` của state/hom-viec.json; không đo thì KHÔNG ghi khoá (vắng ≠ 0)."""
    M.ghi_json([], [], tmp_path / "co.json", 3, giay_chay=12.345)
    assert json.loads((tmp_path / "co.json").read_text(encoding="utf-8"))["giay_chay"] == 12.3
    M.ghi_json([], [], tmp_path / "khong.json", 3)
    assert "giay_chay" not in json.loads((tmp_path / "khong.json").read_text(encoding="utf-8"))


def test_chia_lo_gom_moc_cua_moi_lo_nhanh_re_hai_thoi_diem(tmp_path, monkeypatch):
    """Nhánh cũ rẽ từ `goc`, commit của nó được cherry-pick lên main; nhánh mới rẽ SAU bản cherry-pick. Chia lô mà chỉ lấy
    mốc của lô cuối (nhánh mới) thì vùng so mất bản cherry-pick ⇒ báo nhầm commit nhánh cũ «chưa đẩy». Phải gom mốc mọi lô."""
    cay = _repo(tmp_path)
    _g(cay, "switch", "-q", "-c", "cu", "main")
    x = _commit(cay, "cu.txt", "cu\n", "feat: nhanh cu se duoc cherry-pick")
    _g(cay, "switch", "-q", "main")
    _g(cay, "cherry-pick", x, ngay="2026-12-02T08:00:00+07:00")
    _commit(cay, "m2.txt", "m2\n", "feat: main sau cherry-pick", ngay="2026-12-02T09:00:00+07:00")
    _g(cay, "push", "-q", "origin", "main")
    _g(cay, "switch", "-q", "-c", "moi", "main")
    _commit(cay, "moi.txt", "moi\n", "feat: nhanh moi re sau")
    _g(cay, "switch", "-q", "main")
    nen, cha_cua, dinh, chua = _do_moi(cay)
    trung_chuan, _ = _do_cu_bang_git_cherry(cay, nen, dinh, chua)
    assert trung_chuan == {x}
    monkeypatch.setattr(M, "_LO_DINH_MERGE_BASE", 1)
    thu_tu = [dinh["cu"], dinh["moi"]]   # lô cuối là nhánh MỚI — đúng ca dễ sai
    chuan = sorted(set(_g(cay, "merge-base", "--octopus", "--all", nen, *thu_tu).split()))
    assert M._moc_chung(cay, nen, thu_tu) == chuan
    assert M._trung_ban_va_lo(cay, nen, cha_cua, thu_tu) == trung_chuan
