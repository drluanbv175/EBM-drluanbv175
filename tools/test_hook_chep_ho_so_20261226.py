"""Hook repo gốc chặn commit chép nguyên văn hồ sơ đề tài thật (26/12/2026; bác sĩ 23/12: «Đồng ý, tạo kho riêng»).

Công cụ dò nằm ở repo y khoa và có phép thử riêng ở đó. Ở đây khoá phần của repo gốc: hook tìm đúng công cụ cạnh cây
chính, mã 1 chặn, không đo được thì nói ⚪ và cho qua; CI nói rõ là chưa đo được; danh mục gói đã rời kho công khai khớp
`.gitignore`. Kho tạm, công cụ giả. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".githooks" / "pre-commit"
DAU, CUOI = "CAY_GOC=$(git config --get ebm.cayChinh 2>/dev/null)", "# 19/10/2026 (BH166)"
can_sh = pytest.mark.skipif(shutil.which("sh") is None or os.name == "nt",
                            reason="cần sh POSIX (hook git chạy bằng sh) — không đo trên Windows")


def _khoi() -> str:
    s = HOOK.read_text(encoding="utf-8")
    assert s.count(DAU) == 1 and s.count(CUOI) == 1
    return s[s.index(DAU):s.index(CUOI)]


def _chay(tmp_path: Path, ma: int | None, noi: str) -> subprocess.CompletedProcess:
    """Chạy đúng khối của hook trong một repo tạm; công cụ giả ghi lại tham số rồi thoát mã `ma`."""
    repo = tmp_path / "chinh" / "goc"
    repo.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(["git", "init", "-q", str(repo)], check=True, env=env)
    yk = {"cay-chinh": tmp_path / "khac" / "medical-ebm-automation", "long": repo / "medical-ebm-automation",
          "anh-em": repo.parent / "medical-ebm-automation"}[noi]
    if noi == "cay-chinh":
        subprocess.run(["git", "-C", str(repo), "config", "ebm.cayChinh", str(yk.parent)], check=True, env=env)
    if ma is not None:
        (yk / "tools").mkdir(parents=True)
        (yk / "tools" / "kiem_chep_ho_so.py").write_text(
            f"import sys\nprint('đối số', *sys.argv[1:])\nsys.exit({ma})\n", encoding="utf-8", newline="\n")
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "python3").symlink_to(sys.executable)
    kich = f'REPO_ROOT="{repo}"\ncd "$REPO_ROOT" || exit 9\n{_khoi()}\nexit 0\n'
    return subprocess.run(["sh", "-c", kich], capture_output=True, text=True, encoding="utf-8",
                          env={**env, "PATH": f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}", "PYTHONUTF8": "1"})


@can_sh
@pytest.mark.parametrize("noi", ["cay-chinh", "long", "anh-em"])
def test_ma_1_chan_commit_va_quet_dung_repo_nay(tmp_path, noi):
    r = _chay(tmp_path, 1, noi)
    assert r.returncode == 1 and "CHAN COMMIT" in r.stderr
    assert f"--staged --repo {tmp_path / 'chinh' / 'goc'}" in r.stdout


@can_sh
@pytest.mark.parametrize("ma, cau", [(0, ""), (2, "⚪"), (3, "⚪"), (None, "khong thay tools/kiem_chep_ho_so.py")])
def test_sach_thi_im_khong_do_duoc_thi_noi_ro_va_khong_chan(tmp_path, ma, cau):
    r = _chay(tmp_path, ma, "long")
    assert r.returncode == 0 and "CHAN" not in r.stderr
    assert (cau in r.stderr) if cau else r.stderr == ""


def test_ci_noi_ro_chua_do_duoc():
    s = (REPO / ".github" / "workflows" / "kiem-tinh-da-nen.yml").read_text(encoding="utf-8")
    dong = [x.strip() for x in s.splitlines()]
    assert [x for x in dong if x.startswith('echo "::warning title=Chép hồ sơ đề tài thật::⚪ CHƯA ĐO ĐƯỢC ở CI')]


def test_danh_muc_goi_o_kho_rieng_khop_gitignore_va_khong_con_theo_doi():
    """Mỗi gói trong danh mục được `.gitignore` nêu đích danh (tu_keo_repo dựa vào đó để giữ tệp) và không còn ở git."""
    s = (REPO / "audit" / "GOI-O-KHO-RIENG.md").read_text(encoding="utf-8")
    goi = re.findall(r"^\| `(audit/[^`]+)` \|.*\| `[0-9a-f]{64}` \|$", s, re.M)
    assert len(goi) == 13 and len(set(goi)) == 13
    dong = {x[1:] for x in (REPO / ".gitignore").read_text(encoding="utf-8").splitlines() if x.startswith("/audit/")}
    thu_muc = tuple(x for x in dong if x.endswith("/"))
    assert [x for x in goi if x not in dong and not x.startswith(thu_muc)] == []
    if (REPO / ".git").exists():
        r = subprocess.run(["git", "-c", "core.quotePath=false", "ls-files", "--", *goi], cwd=REPO, capture_output=True,
                           text=True, encoding="utf-8", check=True,
                           env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        assert r.stdout == ""
