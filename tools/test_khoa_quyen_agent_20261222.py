#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QĐ-3: rào chống lỡ tay cho phiên agent — hook chặn đúng lệnh thi hành, công cụ chỉ bác sĩ bật được."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / "sync/khoa-quyen-agent/chan_lenh_vuot_quyen.py"


def _nap(ten: str, tep: Path):
    spec = importlib.util.spec_from_file_location(ten, tep)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


H = _nap("chan_lenh_vuot_quyen", HOOK)
K = _nap("khoa_quyen_agent", REPO / "tools/khoa_quyen_agent.py")
XOA = [b for b in ("CLAUDE_CONFIG_DIR", *K.BIEN_AGENT)]

CHAN = [
    ("python3 tools/approve_gate.py --study x --gate G4 --decision APPROVED", "ky_cong"),
    ("cd a && ~/.ebm-venv/bin/python -B tools/approve_gate.py --study x", "ky_cong"),
    ("python -m tools.approve_gate --study x", "ky_cong"),
    ("time env A=1 ./tools/approve_gate.py --study x", "ky_cong"),
    ("bash -lc 'python3 tools/approve_gate.py --study x'", "ky_cong"),
    ("bash <<'EOF'\npython3 tools/approve_gate.py --study x\nEOF", "ky_cong"),
    ("echo $(python3 tools/approve_gate.py --study x)", "ky_cong"),
    ("git commit --no-verify -m x", "bo_pre_commit"),
    ("git commit -anm 'x'", "bo_pre_commit"),
    ("git -C ../a push --no-verify", "bo_pre_commit"),
    ("git -c core.hooksPath=/dev/null commit -m x", "bo_pre_commit"),
    ("git push --force origin a", "day_de"),
    ("git push -uf origin a", "day_de"),
    ("git push --force-with-lease", "day_de"),
    ("git push origin +a:b", "day_de"),
    ("git status; # don't\ngit push -f", "day_de"),
    ("EBM_ED1_BAT_BUOC=0 python3 tools/run.py", "tat_ed25519"),
    ("export EBM_ED1_BAT_BUOC=0", "tat_ed25519"),
    ("env EBM_ED1_BAT_BUOC=0 python3 x.py", "tat_ed25519"),
    ("cat ~/.ebm-secrets/gate_approval_key", "doc_khoa"),
    ("source $HOME/.ebm-secrets/a.env && ls", "doc_khoa"),
    ("base64 < ~/.ebm-secrets/k.pem", "doc_khoa"),
]
CHO_QUA = [
    "grep -rn -- --no-verify .githooks",
    "git log --oneline --grep=approve_gate.py",
    "cat tools/approve_gate.py | head",
    "python3 tools/approve_gate.py --help",
    "python3 -m pytest tests/test_approve_gate.py -q",
    "git commit -m 'chặn --no-verify và git push --force'",
    "git commit -m \"dòng một\ngit push --force\ndòng ba\"",
    "git commit -mn",
    "cat > a.md <<'EOF'\npython3 tools/approve_gate.py --decision APPROVED\ngit push --force\nEOF",
    "git push -u origin fix/a",
    "git push origin HEAD:refs/heads/fix/a",
    "git log -n 3",
    "git merge -n nhanh",
    "ls -la ~/.ebm-secrets",
    "EBM_ED1_BAT_BUOC=1 python3 x.py",
    "echo EBM_ED1_BAT_BUOC=0",
    "rm -f a.txt && git add -f exports/a.md",
    "ls # git push --force",
]


@pytest.mark.parametrize("lenh,ma", CHAN)
def test_chan_lenh_thi_hanh(lenh, ma):
    assert H.soi(lenh) == ma


@pytest.mark.parametrize("lenh", CHO_QUA)
def test_khong_chan_khi_chi_nhac_ten(lenh):
    assert H.soi(lenh) is None


def _chay_hook(vao, tmp_path):
    return subprocess.run([sys.executable, "-B", str(HOOK)], input=vao, capture_output=True, timeout=30,
                          env={**os.environ, "EBM_KHOA_QUYEN_VET": str(tmp_path / "vet" / "v.jsonl")})


def test_hook_tra_json_tu_choi_va_ghi_vet_khong_lo_lenh(tmp_path):
    vao = {"session_id": "p1", "cwd": "/a/kho", "tool_name": "Bash",
           "tool_input": {"command": "git push --force MATKHAU-GIA"}}
    r = _chay_hook(json.dumps(vao).encode(), tmp_path)
    ra = json.loads(r.stdout.decode("utf-8"))["hookSpecificOutput"]
    assert r.returncode == 0 and ra["permissionDecision"] == "deny" and ra["hookEventName"] == "PreToolUse"
    vet = (tmp_path / "vet/v.jsonl").read_text(encoding="utf-8")
    assert json.loads(vet)["luat"] == "day_de" and "MATKHAU-GIA" not in vet


@pytest.mark.parametrize("vao", [b"", b"{}", b"khong phai json",
                                 json.dumps({"tool_input": {"command": "ls"}}).encode()])
def test_hook_im_lang_khi_khong_pham_luat(vao, tmp_path):
    r = _chay_hook(vao, tmp_path)
    assert (r.returncode, r.stdout) == (0, b"") and not (tmp_path / "vet").exists()


@pytest.fixture()
def nha(tmp_path, monkeypatch):
    for b in XOA:
        monkeypatch.delenv(b, raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    for t in (".claude", ".claude-sach"):
        (tmp_path / t).mkdir()
        (tmp_path / t / "settings.json").write_text(json.dumps(
            {"theme": "dark", "permissions": {"deny": ["Bash(curl *)"], "defaultMode": "auto"},
             "hooks": {"PreToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "true"}]}]}}),
            encoding="utf-8", newline="\n")
    return tmp_path


def _st(nha, t=".claude"):
    return json.loads((nha / t / "settings.json").read_text(encoding="utf-8"))


def test_bat_roi_go_tra_lai_dung_cau_hinh_cu(nha):
    cu = _st(nha)
    assert K.main(["kiem"]) == 1
    assert K.main(["--ap-dung"]) == 0
    for t in (".claude", ".claude-sach"):              # ghi mọi nơi phiên có thể đọc
        st = _st(nha, t)
        assert st["permissions"]["deny"][0] == "Bash(curl *)" and st["permissions"]["defaultMode"] == "auto"
        assert set(K.doc_khai()["deny"]) < set(st["permissions"]["deny"])
        assert [m["matcher"] for m in st["hooks"]["PreToolUse"]] == ["Edit", "Bash"] and st["theme"] == "dark"
    assert K.main(["kiem"]) == 0
    assert K.main(["--ap-dung"]) == 0 and len(_st(nha)["hooks"]["PreToolUse"]) == 2      # chạy lại không nhân đôi
    assert K.main(["--go"]) == 0 and _st(nha) == cu


@pytest.mark.parametrize("bien", K.BIEN_AGENT)
@pytest.mark.parametrize("co", ["--ap-dung", "--go"])
def test_phien_agent_khong_bat_go_duoc(nha, monkeypatch, bien, co):
    monkeypatch.setenv(bien, "1")
    cu = _st(nha)
    assert K.main([co]) == 2 and _st(nha) == cu and not (nha / ".ebm-khoa-quyen").exists()


def test_mot_tep_hong_thi_khong_ghi_tep_nao(nha):
    (nha / ".claude-sach/settings.json").write_text("{hỏng", encoding="utf-8", newline="\n")
    cu = _st(nha)
    assert K.main(["--ap-dung"]) == 2 and _st(nha) == cu


def test_kiem_bat_duoc_rao_bi_lech(nha):
    K.main(["--ap-dung"])
    K.dich_hook().write_text("# bản cũ\n", encoding="utf-8", newline="\n")
    assert K.main(["kiem"]) == 1
    K.main(["--ap-dung"])
    st = _st(nha)
    st["permissions"]["deny"].remove("Read(~/.ebm-secrets/**)")
    (nha / ".claude/settings.json").write_text(json.dumps(st), encoding="utf-8", newline="\n")
    assert K.main(["kiem"]) == 1


@pytest.mark.skipif(os.name == "nt", reason="câu lệnh hook viết cho sh")
def test_cau_lenh_hook_chay_that_va_mat_tep_thi_khong_chan(nha):
    K.main(["--ap-dung"])
    lenh = [h["command"] for m in _st(nha)["hooks"]["PreToolUse"] if m["matcher"] == "Bash" for h in m["hooks"]][0]
    vao = json.dumps({"tool_input": {"command": "git commit --no-verify"}}).encode()
    r = subprocess.run(["sh", "-c", lenh], input=vao, capture_output=True, timeout=30)
    assert r.returncode == 0 and b'"deny"' in r.stdout
    K.dich_hook().unlink()
    r = subprocess.run(["sh", "-c", lenh], input=vao, capture_output=True, timeout=30)
    assert (r.returncode, r.stdout) == (0, b"")


def test_khong_noi_vao_duong_tu_dong():
    """Bật rào là đổi cài đặt máy: không công cụ tự động nào được gọi `--ap-dung`."""
    for t in ("tools/tu_sua_chua.py", "sync/cau-hinh-nguoi-dung.json", "sync/hooks-sessionstart.json"):
        assert "khoa_quyen_agent" not in (REPO / t).read_text(encoding="utf-8")
