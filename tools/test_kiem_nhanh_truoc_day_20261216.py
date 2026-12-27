# -*- coding: utf-8 -*-
"""Kiểm nhanh lỗi cơ học trước khi đẩy — hồ sơ REPO GỐC + hook `.githooks/pre-push` (16/12/2026).

Bác sĩ 16/12/2026: «Giải quyết từng vấn đề theo từng phiên riêng một cách hoàn chỉnh cho tôi để không bị quên làm quá
trình hoàn thiện bị nhầm lẫn». `tools/kiem_nhanh_truoc_day.py` GIỐNG TỪNG BYTE bản ở repo y khoa (test đầy đủ của lõi:
`medical-ebm-automation/tests/test_kiem_nhanh_truoc_day_20261216.py`). Ở đây chứng minh phần riêng của repo gốc: chốt
đa nền chỉ đỏ khi mã ≥ 2 như CI (mã 1 = 🟡 tồn kho), định tuyến agent/sức khoẻ agent đỏ đúng chỗ, công cụ con in dấu lỗi
mà mã 0 vẫn là ĐỎ, đẩy chỉ dữ liệu (audit/, cloud-mirror/…) thì bỏ qua, hook pre-push chặn đúng mã 1. Ngoại tuyến,
chạy được trên bản sao trần (CI ubuntu/windows).
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
_sp = importlib.util.spec_from_file_location("kiem_nhanh_truoc_day_goc", REPO / "tools" / "kiem_nhanh_truoc_day.py")
KN = importlib.util.module_from_spec(_sp)
sys.modules["kiem_nhanh_truoc_day_goc"] = KN
_sp.loader.exec_module(KN)

can_git = pytest.mark.skipif(shutil.which("git") is None, reason="không có git — test dựng repo giả cần git")
can_sh = pytest.mark.skipif(shutil.which("sh") is None or os.name == "nt",
                            reason="cần sh POSIX (hook git chạy bằng sh) — không đo trên Windows")
DANH_TINH = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def _git(repo: Path, *a: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, encoding="utf-8",
                       env=KN.moi_truong_sach(DANH_TINH))
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def _ghi(p: Path, s: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8", newline="\n")


def _stub(ma: int, in_ra: str = "KẾT: xong") -> str:
    return f"import sys\nprint({in_ra!r})\nsys.exit({ma})\n"


@pytest.fixture()
def repo_goc(tmp_path, monkeypatch):
    repo = tmp_path / "goc"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "core.autocrlf", "false")
    _ghi(repo / ".claude" / "agents" / "a.md", "---\nname: a\n---\n")
    _ghi(repo / "tools" / "kiem_tuong_thich_da_nen.py", _stub(0))
    _ghi(repo / "tools" / "verify_agent_routing.py", _stub(0))
    _ghi(repo / "tools" / "kiem_suc_khoe_agent.py", _stub(0))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "nền")
    _git(repo, "update-ref", "refs/remotes/origin/master", _git(repo, "rev-parse", "HEAD"))
    monkeypatch.setenv("EBM_KIEM_NHANH_TAM", str(tmp_path / "tam"))
    return repo


def _commit(repo: Path) -> str:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "đổi")
    return _git(repo, "rev-parse", "HEAD")


def _tt(kq: dict) -> dict:
    return {b["ma"]: b["trang_thai"] for b in kq["buoc"]}


def test_repo_goc_nhan_ho_so_goc_va_du_buoc():
    assert KN.nhan_ho_so(REPO) == "goc"
    assert [m for m, _ in KN.HO_SO["goc"]] == ["bien_dich", "da_nen", "dinh_tuyen_agent", "suc_khoe_agent",
                                               "quet_cay", "thu_doi", "chep_ho_so", "ban_sao"]


@can_git
@pytest.mark.parametrize("ma, mong", [(None, KN.CHUA_DO), (0, KN.XANH), (1, KN.DO), (2, KN.CHUA_DO)])
def test_chi_doi_audit_van_do_cau_cua_ho_so_bang_cong_cu_repo_y_khoa(repo_goc, tmp_path, ma, mong):
    """26/12/2026: `audit/` là «chỉ dữ liệu» nên mọi bước bỏ qua, mà đó lại là nơi câu của hồ sơ đề tài thật hay lọt vào
    repo công khai nhất. Bước chep_ho_so vẫn chạy, bằng công cụ của repo y khoa cạnh cây chính (`ebm.cayChinh`)."""
    if ma is not None:
        yk = tmp_path / "chinh" / "medical-ebm-automation"
        _ghi(yk / "runtime" / "agent_registry.py", "X = 1\n")
        _ghi(yk / "tools" / "kiem_chep_ho_so.py",
             "import sys\nfrom pathlib import Path\n\na = sys.argv[1:]\n"
             "assert a[:2] == ['--tat-ca', '--repo'] and (Path(a[2]) / 'audit/goi.md').is_file()\n"
             f"print('kết quả\\n      audit/goi.md:1 · 20 từ trùng')\nsys.exit({ma})\n")
        _git(repo_goc, "config", "ebm.cayChinh", str(tmp_path / "chinh"))
    _ghi(repo_goc / "audit" / "goi.md", "gói\n")
    kq = KN.kiem_mot(repo_goc, _commit(repo_goc), None, None, None, False)
    cac = _tt(kq)
    assert cac.pop("chep_ho_so") == mong and set(cac.values()) == {KN.BO_QUA}
    if mong == KN.DO:
        b = next(x for x in kq["buoc"] if x["ma"] == "chep_ho_so")
        assert "audit/goi.md:1" in " ".join(b["chi_tiet"]) and "kho hồ sơ riêng" in b["goi_y"]


def test_buoc_thu_doi_chay_tep_thu_o_thu_muc_tools(tmp_path):
    """Repo gốc đặt phép thử ở `tools/`, không ở `tests/`: tệp thử vừa đổi phải được chạy ngay trước khi đẩy.

    26/12/2026: bước này vào hồ sơ repo gốc mà danh sách bước mong đợi ở phép thử trên chưa đổi; hook xanh vì nó chỉ
    chạy tệp thử vừa đổi, còn tệp thử của chính công cụ vừa đổi thì không."""
    def _bc(*doi):
        return KN.BoiCanh(goc=tmp_path, ho_so="goc", sha="x", nen="y", doi=list(doi))
    _ghi(tmp_path / "tools" / "cong_cu.py", "X = 1\n")
    _ghi(tmp_path / "tools" / "test_moi.py", "def test_a():\n    assert False\n")
    kq = KN.b_thu_doi(_bc(("A", "tools/test_moi.py"), ("M", "tools/cong_cu.py")))
    assert kq.trang_thai == KN.DO and "tools/test_moi.py" in " ".join(kq.chi_tiet)
    _ghi(tmp_path / "tools" / "test_moi.py", "def test_a():\n    assert True\n")
    kq = KN.b_thu_doi(_bc(("A", "tools/test_moi.py"), ("M", "tools/cong_cu.py")))
    assert kq.trang_thai == KN.XANH and "1 tệp phép thử" in kq.chi_tiet[0]
    assert KN.b_thu_doi(_bc(("M", "tools/cong_cu.py"))).trang_thai == KN.BO_QUA


def test_doi_tep_chi_dan_thi_phep_thu_doc_tep_do_phai_chay(tmp_path):
    """27/12/2026: PR 1013 đỏ cả ba máy vì một phép thử gác chữ trong tệp quy trình; không tệp .py nào đổi theo nên bước
    này bỏ qua và lượt kiểm trước khi đẩy vẫn xanh."""
    def _bc(*doi):
        return KN.BoiCanh(goc=tmp_path, ho_so="goc", sha="x", nen="y", doi=list(doi))
    _ghi(tmp_path / "tools" / "test_gac_chu.py", 'TEP = ".claude/agents/_QUY-TRINH.md"\n\n\ndef test_a():\n    assert False\n')
    _ghi(tmp_path / "tools" / "test_nhac_ten.py", '"""Xem _QUY-TRINH.md và agents/README.md."""\nTEN = "dieu-phoi-g3"\n')
    _ghi(tmp_path / "tools" / "test_bang_agent.py", 'TEP = "agents/README.md"\n\n\ndef test_a():\n    assert True\n')
    doc = KN.tep_thu_doc_chi_dan
    assert doc(_bc(("M", ".claude/agents/_QUY-TRINH.md"))) == ["tools/test_gac_chu.py"]
    assert doc(_bc(("D", ".claude/agents/_QUY-TRINH.md"))) == ["tools/test_gac_chu.py"]
    assert doc(_bc(("M", ".claude/agents/README.md"))) == ["tools/test_bang_agent.py"]
    assert doc(_bc(("M", ".claude/agents/dieu-phoi-g3.md"))) == doc(_bc(("M", "docs/_QUY-TRINH.md"))) == []
    kq = KN.b_thu_doi(_bc(("M", ".claude/agents/_QUY-TRINH.md")))
    assert kq.trang_thai == KN.DO and "tools/test_gac_chu.py" in " ".join(kq.chi_tiet)
    kq = KN.b_thu_doi(_bc(("M", ".claude/agents/README.md")))
    assert kq.trang_thai == KN.XANH and kq.chi_tiet == ["1 tệp phép thử đọc tệp chỉ dẫn vừa đổi đều xanh"]


def test_moi_phep_thu_quet_ca_cay_deu_co_that():
    """Đổi tên một phép thử quét cây mà không sửa danh sách ⇒ bước quet_cay lặng lẽ bỏ nó (⚪) — chặn ở đây.

    25/12/2026: PR 952 đỏ ở cả ba lane vì một phép thử quét cả cây mã, còn lượt «phép thử liên quan» ở máy thì xanh."""
    assert len(KN.NUT_QUET_CAY_GOC) >= 10
    assert [n for n in KN.NUT_QUET_CAY_GOC if not KN.nut_co_that(REPO, n)] == []


def test_buoc_quet_cay_do_khi_tep_moi_vi_pham(tmp_path, monkeypatch):
    _ghi(tmp_path / "tools" / "test_quet.py", "from pathlib import Path\n\n\ndef test_cam():\n"
         "    assert [p.name for p in Path(__file__).parent.glob('moi*.py') if 'CAM' in p.read_text()] == []\n")
    monkeypatch.setattr(KN, "NUT_QUET_CAY_GOC", ("tools/test_quet.py::test_cam",))
    bc = KN.BoiCanh(goc=tmp_path, ho_so="goc", sha="x", nen="y", doi=[("A", "tools/moi.py")])
    _ghi(tmp_path / "tools" / "moi.py", "X = 'CAM'\n")
    kq = dict(KN.HO_SO["goc"])["quet_cay"](bc)
    assert kq.trang_thai == KN.DO and "test_cam" in " ".join(kq.chi_tiet)
    _ghi(tmp_path / "tools" / "moi.py", "X = 'duoc'\n")
    assert dict(KN.HO_SO["goc"])["quet_cay"](bc).trang_thai == KN.XANH


def test_doc_pre_push_bo_ref_xoa():
    z = "0" * 40
    assert KN.doc_pre_push([f"refs/heads/a {z} refs/heads/a {'1' * 40}"]) == []
    assert KN.doc_pre_push([f"refs/heads/a {'2' * 40} refs/heads/a {z}"]) == ["2" * 40]


@can_git
@pytest.mark.parametrize("ma, mong", [(0, "xanh"), (1, "xanh"), (2, "do"), (3, "do")])
def test_da_nen_chi_do_khi_ma_tu_2_nhu_ci(repo_goc, ma, mong):
    _ghi(repo_goc / "tools" / "kiem_tuong_thich_da_nen.py", _stub(ma, "  🔴 tools/x.py R6 vi phạm" if ma >= 2 else "KẾT"))
    sha = _commit(repo_goc)
    kq = KN.kiem_mot(repo_goc, sha, None, None, ["da_nen"], False)
    assert _tt(kq) == {"da_nen": mong}


@can_git
def test_dinh_tuyen_va_suc_khoe_agent_do_dung_cho(repo_goc):
    _ghi(repo_goc / "tools" / "verify_agent_routing.py", _stub(1, "Tham chiếu treo: ['ci-ok']"))
    _ghi(repo_goc / "tools" / "kiem_suc_khoe_agent.py", _stub(0, "✗ agent a thiếu disclaimer"))
    sha = _commit(repo_goc)
    kq = KN.kiem_mot(repo_goc, sha, None, None, ["dinh_tuyen_agent", "suc_khoe_agent"], False)
    assert _tt(kq) == {"dinh_tuyen_agent": "do", "suc_khoe_agent": "do"} and kq["ma_thoat"] == 1
    assert "mã thoát 0" in kq["buoc"][1]["chi_tiet"][0]       # in lỗi mà mã 0 ⇒ fail-closed


@can_git
def test_ban_sao_lech_repo_y_khoa_thi_nhac_vang_khong_chan(repo_goc, tmp_path):
    """Hai bản công cụ phải giống từng byte: lệch bản origin của repo y khoa (anh em) ⇒ 🟡, mã 0; giống ⇒ 🟢."""
    yk = tmp_path / "medical-ebm-automation"
    yk.mkdir()
    _git(yk, "init", "-q")
    _ghi(yk / "runtime" / "agent_registry.py", "X = 1\n")
    _ghi(yk / "tools" / "kiem_nhanh_truoc_day.py", "BAN = 'y khoa'\n")
    _git(yk, "add", "-A")
    _git(yk, "commit", "-q", "-m", "yk")
    _git(yk, "update-ref", f"refs/remotes/origin/{KN.NHANH_CHINH['y_khoa']}", _git(yk, "rev-parse", "HEAD"))
    _ghi(repo_goc / "tools" / "kiem_nhanh_truoc_day.py", "BAN = 'goc cu'\n")
    kq = KN.kiem_mot(repo_goc, _commit(repo_goc), None, None, ["ban_sao"], False)
    assert _tt(kq) == {"ban_sao": "canh_bao"} and kq["ma_thoat"] == 0
    _ghi(repo_goc / "tools" / "kiem_nhanh_truoc_day.py", "BAN = 'y khoa'\n")
    kq2 = KN.kiem_mot(repo_goc, _commit(repo_goc), None, None, ["ban_sao"], False)
    assert _tt(kq2) == {"ban_sao": "xanh"}


@can_git
def test_chi_du_lieu_bo_qua_va_cu_phap_do(repo_goc):
    _ghi(repo_goc / "cloud-mirror" / "trang-thai.json", "{}\n")
    _ghi(repo_goc / "audit" / "nhat-ky" / "a.md", "# a\n")
    sha = _commit(repo_goc)
    kq = KN.kiem_mot(repo_goc, sha, None, None, None, False)
    cac = _tt(kq)  # chỉ bước dò câu của hồ sơ còn chạy; repo giả không có repo y khoa cạnh nó nên chưa đo được
    assert cac.pop("chep_ho_so") == "chua_do" and set(cac.values()) == {"bo_qua"} and kq["ma_thoat"] == 2
    _ghi(repo_goc / "tools" / "hong.py", "def f(:\n")
    sha2 = _commit(repo_goc)
    kq2 = KN.kiem_mot(repo_goc, sha2, None, None, ["bien_dich", "ban_sao"], False)
    assert _tt(kq2) == {"bien_dich": "do", "ban_sao": "bo_qua"} and kq2["ma_thoat"] == 1


@can_git
@can_sh
@pytest.mark.parametrize("ma, mong", [(0, 0), (1, 1), (2, 0)])
def test_hook_pre_push_chan_dung_ma_1(tmp_path, ma, mong):
    repo = tmp_path / "r"
    repo.mkdir()
    _git(repo, "init", "-q")
    _ghi(repo / "tools" / "kiem_nhanh_truoc_day.py", f"import sys\nsys.stdin.read()\nsys.exit({ma})\n")
    hook = repo / ".githooks" / "pre-push"
    _ghi(hook, (REPO / ".githooks" / "pre-push").read_text(encoding="utf-8"))
    env = KN.moi_truong_sach({"HOME": str(tmp_path / "home")})
    env["PATH"] = os.pathsep.join([str(Path(sys.executable).parent), env.get("PATH", "")])
    r = subprocess.run(["sh", str(hook), "origin", "x"], cwd=repo, input="", capture_output=True, text=True,
                       encoding="utf-8", env=env)
    assert r.returncode == mong, r.stderr


@can_git
def test_hook_pre_push_thuc_thi_trong_git():
    r = subprocess.run(["git", "-C", str(REPO), "ls-files", "-s", ".githooks/pre-push"], capture_output=True,
                       text=True, encoding="utf-8", env=KN.moi_truong_sach())
    if not r.stdout:
        pytest.skip("không đọc được chỉ mục git của repo")
    assert r.stdout.startswith("100755 "), r.stdout
