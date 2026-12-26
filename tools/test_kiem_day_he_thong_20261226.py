# -*- coding: utf-8 -*-
"""Chốt «tính năng mới phải được dạy» (26/12/2026). Kho git tạm, ngoại tuyến. Mỗi ca thêm MỘT thứ chưa dạy ⇒ đỏ đúng nhóm; dạy xong ⇒ xanh.
Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("_kdht_test", REPO / "tools" / "kiem_day_he_thong.py")
K = importlib.util.module_from_spec(sp)
sys.modules["_kdht_test"] = K
sp.loader.exec_module(K)
S = K.SKILL_CHINH
NEN = {
    "CLAUDE.md": "chạy tools/alpha.py\n",
    ".claude/rules/a.md": "cờ `--online`, trường `gradeLevel`\n",
    ".githooks/pre-commit": "python3 tools/moc.py\n",
    "tools/alpha.py": "import beta\n", "tools/beta.py": "pass\n", "tools/moc.py": "pass\n", "tools/test_x.py": "pass\n",
    f"{S}/SKILL.md": "dùng verify_dashboard.py\n",
    K.CONG_CHUNG_CU: "import argparse\nap = argparse.ArgumentParser()\nap.add_argument('--online')\nd = {}\nd.get('gradeLevel')\nd['pubdate']\n",
}


def _kho(goc: Path, tep: dict[str, str]) -> Path:
    for t, nd in tep.items():
        (goc / t).parent.mkdir(parents=True, exist_ok=True)
        (goc / t).write_text(nd, encoding="utf-8")
    subprocess.run(["git", "-C", str(goc), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(goc), "add", "-A", "-f"], check=True)
    return goc


def _thieu(kq: dict) -> dict:
    return {k: v for k, v in kq.items() if k in K.NHAN and v}


def test_du_day_thi_xanh_va_vang_y_khoa_la_khong_do(tmp_path):
    kq = K.kiem(_kho(tmp_path, NEN), None)
    assert _thieu(kq) == {} and any("G0–G10" in x for x in kq["khong_do"])


@pytest.mark.parametrize(("tep", "them", "nhom", "thu", "day"), [
    ("tools/gamma.py", "pass\n", "cong_cu", "tools/gamma.py", {".claude/rules/b.md": "gamma.py dùng khi cần\n"}),
    (f"{S}/scripts/le.py", "pass\n", "script_skill", f"{S}/scripts/le.py", {f"{S}/them.md": "chạy le.py\n"}),
    (K.CONG_CHUNG_CU, NEN[K.CONG_CHUNG_CU] + "ap.add_argument('--online-moi')\n", "co_lenh", "verify_dashboard.py --online-moi",
     {".claude/rules/b.md": "--online-moi để đo mới\n"}),
    (K.CONG_CHUNG_CU, NEN[K.CONG_CHUNG_CU] + "ap.add_argument('--on')\n", "co_lenh", "verify_dashboard.py --on",   # «--online» không dạy «--on»
     {".claude/rules/b.md": "dùng --on khi cần\n"}),
    (K.CONG_CHUNG_CU, NEN[K.CONG_CHUNG_CU] + "d.get('truongMoi')\n", "truong", "truongMoi", {".claude/agents/b.md": "khai `truongMoi`\n"}),
])
def test_thu_moi_chua_day_thi_do_dung_nhom(tmp_path, tep, them, nhom, thu, day):
    assert _thieu(K.kiem(_kho(tmp_path / "a", {**NEN, tep: them}))) == {nhom: [thu]}
    assert _thieu(K.kiem(_kho(tmp_path / "b", {**NEN, tep: them, **day}))) == {}


def test_tieu_chi_cong_chua_agent_nao_nhac(tmp_path):
    mea = _kho(tmp_path / "yk", {"tools/g2_quality_gate.py": "x = ['G2-AUTO-07', 'G2-AUTO-99']\n"})
    goc = _kho(tmp_path / "g", NEN)
    assert K.kiem(goc, mea)["tieu_chi"] == ["G2-AUTO-07"]


def test_khong_phai_kho_git_la_khong_do_duoc(tmp_path):
    assert K.kiem(tmp_path / "khong-co") is None


def test_repo_that_da_day_du():
    kq = K.kiem(REPO, None)
    assert kq is None or _thieu(kq) == {}
