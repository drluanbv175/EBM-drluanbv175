# -*- coding: utf-8 -*-
"""Gỡ xung đột SỔ ĐĂNG KÝ AGENT khi merge nhánh chính vào PR y khoa (04/12/2026). Ngoại tuyến, repo git tạm.

Bối cảnh: hằng `MANIFEST_SELF_CHECK_SHA256` ghim cứng ⇒ hai PR cùng đổi agent luôn xung đột ở `runtime/agent_registry.py`
(+ manifest). Phiên 04/12/2026 gỡ tay 7 lần. Chốt: (1) merge thật có xung đột registry + manifest ⇒ gỡ xong, SHA = băm manifest
sinh từ agent ĐÃ GỘP của hai phía, giữ chú thích của nhánh chính, `--check` thật đạt, đã stage, KHÔNG commit; (2) không có
MERGE_HEAD ⇒ không đo được; (3) còn xung đột ngoài sổ ⇒ từ chối, không đụng tệp; (4) phía nhánh đổi registry ngoài hằng SHA ⇒
từ chối, không đụng tệp; (5) sinh manifest/--check hỏng ⇒ mã 3; (6) CLI trả đúng mã. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(duong: Path, ten: str):
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


D = _nap(REPO / "tools" / "dong_bo_agent_y_khoa.py", "_dbay_gxd")

# Bộ sinh manifest giả nhưng THẬT về logic: manifest = băm từng agent; self-check = băm manifest; --check so cả hai với registry.
REGEN = r'''import hashlib, re, sys
from pathlib import Path
def dung():
    dong = ["path,sha"]
    for p in sorted(Path(".claude/agents").glob("*.md")):
        dong.append(f"{p.name},{hashlib.sha256(p.read_bytes()).hexdigest()}")
    return "\n".join(dong) + "\n"
csv = dung()
sha = hashlib.sha256(csv.encode()).hexdigest()
mf = Path("runtime/manifests/agent_source_manifest.csv")
if "--write" in sys.argv:
    mf.parent.mkdir(parents=True, exist_ok=True)
    mf.write_text(csv, encoding="utf-8", newline="\n")
    print(f"Self-check SHA-256 của manifest MỚI: {sha}")
elif "--check" in sys.argv:
    reg = Path("runtime/agent_registry.py").read_text(encoding="utf-8")
    m = re.search(r'MANIFEST_SELF_CHECK_SHA256 = \(\n\s*"([0-9a-f]{64})"', reg)
    if not mf.is_file() or mf.read_text(encoding="utf-8") != csv or not m or m.group(1) != sha:
        print("CHECK FAIL"); sys.exit(1)
    print("CHECK PASS")
'''
REGISTRY = '''"""reg"""
MINIMUM_AGENT_COUNT = 2
# 01/12/2026: khởi tạo.
MANIFEST_SELF_CHECK_SHA256 = (
    "{sha}"
)
'''


def _g(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", check=check)


def _ghi(p: Path, ten: str, nd: str) -> None:
    (p / ten).parent.mkdir(parents=True, exist_ok=True)
    (p / ten).write_text(nd, encoding="utf-8", newline="\n")


def _sinh_lai(p: Path, ghi_chu: str) -> None:
    """Đổi agent xong thì làm đúng như PR thật: sinh manifest, thay SHA vào registry kèm chú thích, commit."""
    r = subprocess.run([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--write"], cwd=p,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    sha = re.search(r"MỚI: ([0-9a-f]{64})", r.stdout).group(1)
    reg = p / "runtime/agent_registry.py"
    reg.write_text(D.cap_nhat_sha(reg.read_text(encoding="utf-8"), sha, ghi_chu), encoding="utf-8", newline="\n")


def _cay(tmp_path: Path) -> Path:
    p = tmp_path / "yk"
    p.mkdir(parents=True)
    _g(p, "init", "-q", "-b", "main")
    # core.autocrlf=false: runner Windows mặc định đổi LF→CRLF khi checkout/merge ⇒ băm agent lệch kỳ vọng của fixture.
    for k, v in (("user.email", "t@t.invalid"), ("user.name", "t"), ("core.hooksPath", "/dev/null"),
                 ("core.autocrlf", "false")):
        _g(p, "config", k, v)
    _ghi(p, ".claude/agents/a.md", "A0\n")
    _ghi(p, ".claude/agents/b.md", "B0\n")
    _ghi(p, "scripts/regenerate_agent_manifest.py", REGEN)
    _ghi(p, "runtime/agent_registry.py", REGISTRY.format(sha="0" * 64))
    _sinh_lai(p, "01/12/2026: sinh lần đầu.")
    _g(p, "add", "-A")
    _g(p, "commit", "-q", "-m", "khoi tao")
    return p


def _hai_nhanh(tmp_path: Path, *, sua_nhanh=None) -> Path:
    """main đổi b.md, nhánh PR đổi a.md — mỗi bên sinh lại manifest + SHA ⇒ merge main vào PR xung đột ở sổ đăng ký."""
    p = _cay(tmp_path)
    _g(p, "checkout", "-q", "-b", "pr")
    _ghi(p, ".claude/agents/a.md", "A-PR\n")
    _sinh_lai(p, "03/12/2026: PR đổi agent a.")
    if sua_nhanh:
        sua_nhanh(p)
    _g(p, "commit", "-qam", "pr: doi a")
    _g(p, "checkout", "-q", "main")
    _ghi(p, ".claude/agents/b.md", "B-MAIN\n")
    _sinh_lai(p, "04/12/2026: nhánh chính đổi agent b.")
    _g(p, "commit", "-qam", "main: doi b")
    _g(p, "checkout", "-q", "pr")
    r = _g(p, "merge", "--no-commit", "--no-ff", "main", check=False)
    assert r.returncode != 0, "kịch bản phải tạo xung đột thật"
    return p


def _xung_dot(p: Path) -> list[str]:
    return [x for x in _g(p, "diff", "--name-only", "--diff-filter=U").stdout.split("\n") if x]


def _check(p: Path) -> int:
    return subprocess.run([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--check"], cwd=p,
                          capture_output=True, text=True, encoding="utf-8", errors="replace").returncode


def test_go_xung_dot_that_sha_theo_agent_da_gop_va_khong_commit(tmp_path):
    p = _hai_nhanh(tmp_path)
    assert "runtime/agent_registry.py" in _xung_dot(p)
    truoc = _g(p, "rev-parse", "HEAD").stdout.strip()
    ma, dong = D.go_xung_dot_registry(p, luc=dt.datetime(2026, 12, 4, 9, 0))
    assert ma == 0, dong
    assert _xung_dot(p) == [], "registry/manifest phải hết xung đột"
    reg = (p / "runtime/agent_registry.py").read_text(encoding="utf-8")
    assert "<<<<<<<" not in reg and ">>>>>>>" not in reg
    assert "04/12/2026: nhánh chính đổi agent b." in reg, "giữ chú thích của nhánh chính (lấy bản MERGE_HEAD)"
    assert "--go-xung-dot" in reg and "main: doi b" in reg, "chú thích mới ghi rõ gộp tới commit nào"
    csv = "path,sha\n" + "".join(f"{t},{hashlib.sha256(n.encode()).hexdigest()}\n"
                                 for t, n in (("a.md", "A-PR\n"), ("b.md", "B-MAIN\n")))
    assert (p / "runtime/manifests/agent_source_manifest.csv").read_text(encoding="utf-8") == csv, \
        "manifest sinh từ agent ĐÃ GỘP của cả hai phía"
    assert hashlib.sha256(csv.encode()).hexdigest() in reg
    assert _check(p) == 0
    da_stage = _g(p, "diff", "--cached", "--name-only").stdout
    assert "runtime/agent_registry.py" in da_stage and "runtime/manifests/agent_source_manifest.csv" in da_stage
    chua_stage = _g(p, "diff", "--name-only").stdout
    assert "runtime/agent_registry.py" not in chua_stage and "agent_source_manifest.csv" not in chua_stage, \
        "bản stage phải là bản ĐÃ sinh lại (không phải bản MERGE_HEAD do git checkout đặt vào index)"
    assert _g(p, "rev-parse", "HEAD").stdout.strip() == truoc, "KHÔNG commit"
    assert (p / ".git/MERGE_HEAD").is_file(), "phép merge vẫn dở để người chạy test rồi commit"
    ma2, dong2 = D.go_xung_dot_registry(p)
    assert ma2 == 0 and "không có tệp xung đột" in dong2[0]


def test_khong_co_merge_head_thi_khong_do_duoc(tmp_path):
    p = _cay(tmp_path)
    ma, dong = D.go_xung_dot_registry(p)
    assert ma == 2 and "MERGE_HEAD" in dong[0]
    ma2, dong2 = D.go_xung_dot_registry(tmp_path / "khong-phai-cay")
    assert ma2 == 2 and "không phải cây y khoa" in dong2[0]


def test_con_xung_dot_ngoai_so_thi_tu_choi_khong_dung_tep(tmp_path):
    def cung_sua_a(p: Path) -> None:
        _ghi(p, "ghi-chu.txt", "PR\n")
        _g(p, "add", "ghi-chu.txt")
    p = _cay(tmp_path)
    _g(p, "checkout", "-q", "-b", "pr")
    _ghi(p, ".claude/agents/a.md", "A-PR\n")
    _sinh_lai(p, "03/12/2026: PR đổi agent a.")
    cung_sua_a(p)
    _g(p, "commit", "-qam", "pr")
    _g(p, "checkout", "-q", "main")
    _ghi(p, ".claude/agents/a.md", "A-MAIN\n")
    _sinh_lai(p, "04/12/2026: nhánh chính đổi agent a.")
    _ghi(p, "ghi-chu.txt", "MAIN\n")
    _g(p, "add", "ghi-chu.txt")
    _g(p, "commit", "-qam", "main")
    _g(p, "checkout", "-q", "pr")
    assert _g(p, "merge", "--no-commit", "--no-ff", "main", check=False).returncode != 0
    reg_truoc = (p / "runtime/agent_registry.py").read_bytes()
    ma, dong = D.go_xung_dot_registry(p)
    assert ma == 1 and ".claude/agents/a.md" in dong[0] and "ghi-chu.txt" in dong[0]
    assert (p / "runtime/agent_registry.py").read_bytes() == reg_truoc, "từ chối thì không đụng tệp"
    assert "runtime/agent_registry.py" in _xung_dot(p)


def test_nhanh_doi_registry_ngoai_hang_sha_thi_tu_choi(tmp_path):
    def doi_so_agent(p: Path) -> None:
        reg = p / "runtime/agent_registry.py"
        reg.write_text(reg.read_text(encoding="utf-8").replace("MINIMUM_AGENT_COUNT = 2", "MINIMUM_AGENT_COUNT = 3"),
                       encoding="utf-8", newline="\n")
    p = _hai_nhanh(tmp_path, sua_nhanh=doi_so_agent)
    reg_truoc = (p / "runtime/agent_registry.py").read_bytes()
    ma, dong = D.go_xung_dot_registry(p)
    assert ma == 1 and "NGOÀI hằng SHA" in dong[0] and "MINIMUM_AGENT_COUNT = 3" in dong[0]
    assert (p / "runtime/agent_registry.py").read_bytes() == reg_truoc
    assert "runtime/agent_registry.py" in _xung_dot(p)


def test_sinh_manifest_hoac_check_hong_thi_ma_3(tmp_path):
    p = _hai_nhanh(tmp_path)
    (p / "scripts/regenerate_agent_manifest.py").write_text("import sys\nsys.exit(4)\n", encoding="utf-8")
    ma, dong = D.go_xung_dot_registry(p)
    assert ma == 3 and "manifest hỏng" in dong[0]

    p2 = _hai_nhanh(tmp_path / "hai")
    goc = (p2 / "scripts/regenerate_agent_manifest.py").read_text(encoding="utf-8")
    (p2 / "scripts/regenerate_agent_manifest.py").write_text(
        goc.replace('print("CHECK PASS")', 'sys.exit(1)'), encoding="utf-8", newline="\n")
    ma2, dong2 = D.go_xung_dot_registry(p2)
    assert ma2 == 3 and "--check KHÔNG đạt" in dong2[0]


def test_cli_tra_dung_ma(tmp_path, capsys):
    p = _hai_nhanh(tmp_path)
    assert D.main(["--go-xung-dot", str(p)]) == 0
    assert "đã gỡ xung đột sổ đăng ký" in capsys.readouterr().out
    assert D.main(["--go-xung-dot", str(tmp_path / "khong-co")]) == 2
