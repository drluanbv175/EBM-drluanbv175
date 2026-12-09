# -*- coding: utf-8 -*-
"""Công cụ đồng bộ agent khi repo y khoa BỎ hằng ghim `MANIFEST_SELF_CHECK_SHA256` (09/12/2026). Ngoại tuyến, repo git tạm.

Bối cảnh: hằng ghim mã băm cả manifest nằm ở MỘT dòng registry ⇒ mọi PR sửa agent đều xung đột ở đúng dòng đó (đo 09/12:
8/11 PR mở). Repo y khoa nay tự kiểm manifest theo bản CHUẨN TẮC (mỗi dòng agent cách một dòng trống), registry không còn
SHA, không nhận nhật ký nối thêm. Chốt ở đây: (1) bố cục mới — hai PR sửa hai agent LIỀN KỀ gộp không xung đột; (2) chỉ
manifest xung đột ⇒ sinh lại manifest, registry nhánh giữ nguyên, stage, không commit; (3) chuyển tiếp — PR cũ (còn hằng)
gộp nhánh chính mới (đã bỏ hằng) ⇒ registry theo nhánh chính, không chèn SHA/chú thích; (4) `cap_nhat_sau_sinh_lai` không đụng
registry mới, báo lỗi khi registry cũ mà thiếu SHA; (5) chỉ manifest xung đột mà registry còn hằng ⇒ mã 1, không đụng tệp.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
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


D = _nap(REPO / "tools" / "dong_bo_agent_y_khoa.py", "_dbay_khong_ghim_20261209")

# Bộ sinh manifest CHUẨN TẮC giả nhưng THẬT về logic như repo y khoa 09/12/2026: tiêu đề, mỗi agent một dòng trống + một
# dòng; --check so TỪNG BYTE; KHÔNG in SHA.
REGEN_MOI = r'''import hashlib, sys
from pathlib import Path
def dung():
    dong = ["path,sha"]
    for p in sorted(Path(".claude/agents").glob("*.md")):
        dong += ["", f"{p.name},{hashlib.sha256(p.read_bytes()).hexdigest()}"]
    return "\n".join(dong) + "\n"
mf = Path("runtime/manifests/agent_source_manifest.csv")
if "--write" in sys.argv:
    mf.parent.mkdir(parents=True, exist_ok=True)
    mf.write_bytes(dung().encode())
    print("ĐÃ GHI")
elif "--check" in sys.argv:
    if not mf.is_file() or mf.read_bytes() != dung().encode():
        print("CHECK FAIL"); sys.exit(1)
    print("CHECK PASS")
'''
REGISTRY_MOI = '''"""reg — tự kiểm manifest theo bản chuẩn tắc; không còn hằng ghim MANIFEST_SELF_CHECK_SHA256."""
MINIMUM_AGENT_COUNT = 2
'''
# Bố cục CŨ (trước 09/12/2026) — y như bộ test 04/12.
REGEN_CU = r'''import hashlib, re, sys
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
REGISTRY_CU = '''"""reg"""
MINIMUM_AGENT_COUNT = 2
# 01/12/2026: khởi tạo.
MANIFEST_SELF_CHECK_SHA256 = (
    "{sha}"
)
'''
MF = "runtime/manifests/agent_source_manifest.csv"
REG = "runtime/agent_registry.py"


def _g(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                          check=check)


def _ghi(p: Path, ten: str, nd: str) -> None:
    (p / ten).parent.mkdir(parents=True, exist_ok=True)
    (p / ten).write_text(nd, encoding="utf-8", newline="\n")


def _sinh(p: Path, ghi_chu: str = "") -> None:
    """Như PR thật: sinh manifest; registry cũ thì thay SHA kèm chú thích (cap_nhat_sau_sinh_lai tự biết)."""
    r = subprocess.run([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--write"], cwd=p, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", check=True)
    assert D.cap_nhat_sau_sinh_lai(p / REG, r.stdout, ghi_chu or "sinh lại") is None


def _check(p: Path) -> int:
    return subprocess.run([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--check"], cwd=p,
                          capture_output=True, text=True, encoding="utf-8", errors="replace").returncode


def _cay(tmp_path: Path, *, moi: bool = True) -> Path:
    p = tmp_path / "yk"
    p.mkdir(parents=True)
    _g(p, "init", "-q", "-b", "main")
    for k, v in (("user.email", "t@t.invalid"), ("user.name", "t"), ("core.hooksPath", "/dev/null"),
                 ("core.autocrlf", "false")):
        _g(p, "config", k, v)
    for ten in "abcd":
        _ghi(p, f".claude/agents/{ten}.md", f"{ten.upper()}0\n")
    _ghi(p, "scripts/regenerate_agent_manifest.py", REGEN_MOI if moi else REGEN_CU)
    _ghi(p, REG, REGISTRY_MOI if moi else REGISTRY_CU.format(sha="0" * 64))
    _sinh(p, "01/12/2026: sinh lần đầu.")
    _g(p, "add", "-A")
    _g(p, "commit", "-q", "-m", "khoi tao")
    return p


def _xung_dot(p: Path) -> list[str]:
    return [x for x in _g(p, "diff", "--name-only", "--diff-filter=U").stdout.split("\n") if x]


def _chuan_tac(agent: dict[str, str]) -> str:
    dong = ["path,sha"]
    for ten in sorted(agent):
        dong += ["", f"{ten},{hashlib.sha256(agent[ten].encode()).hexdigest()}"]
    return "\n".join(dong) + "\n"


def test_bo_cuc_moi_hai_pr_sua_hai_agent_lien_ke_gop_sach(tmp_path):
    p = _cay(tmp_path)
    _g(p, "checkout", "-q", "-b", "pr")
    _ghi(p, ".claude/agents/b.md", "B-PR\n")
    _sinh(p)
    _g(p, "commit", "-qam", "pr: doi b")
    _g(p, "checkout", "-q", "main")
    _ghi(p, ".claude/agents/c.md", "C-MAIN\n")
    _sinh(p)
    _g(p, "commit", "-qam", "main: doi c")
    _g(p, "checkout", "-q", "pr")
    r = _g(p, "merge", "--no-commit", "--no-ff", "main", check=False)
    assert r.returncode == 0 and _xung_dot(p) == [], "registry không còn hằng ⇒ hai agent liền kề gộp sạch"
    assert _check(p) == 0, "bản gộp tự động của git chính là manifest chuẩn tắc của cây đã gộp"
    ma, dong = D.go_xung_dot_registry(p)
    assert ma == 0 and "không có tệp xung đột" in dong[0]


def _hai_pr_cung_them_agent(tmp_path: Path, *, moi: bool) -> Path:
    """Hai bên cùng THÊM một agent mới vào CÙNG khoảng (giữa a và b) ⇒ manifest xung đột thật (ca hiếm còn lại)."""
    p = _cay(tmp_path, moi=moi)
    _g(p, "checkout", "-q", "-b", "pr")
    _ghi(p, ".claude/agents/ab.md", "AB-PR\n")
    _sinh(p, "03/12/2026: PR thêm agent ab.")
    _g(p, "add", "-A")
    _g(p, "commit", "-qm", "pr: them ab")
    _g(p, "checkout", "-q", "main")
    _ghi(p, ".claude/agents/aa.md", "AA-MAIN\n")
    _sinh(p, "04/12/2026: nhánh chính thêm agent aa.")
    _g(p, "add", "-A")
    _g(p, "commit", "-qm", "main: them aa")
    _g(p, "checkout", "-q", "pr")
    assert _g(p, "merge", "--no-commit", "--no-ff", "main", check=False).returncode != 0
    return p


def test_chi_manifest_xung_dot_thi_sinh_lai_giu_registry_nhanh(tmp_path):
    p = _hai_pr_cung_them_agent(tmp_path, moi=True)
    assert _xung_dot(p) == [MF], "bố cục mới: chỉ manifest xung đột, registry gộp sạch"
    reg_truoc = (p / REG).read_bytes()
    truoc = _g(p, "rev-parse", "HEAD").stdout.strip()
    ma, dong = D.go_xung_dot_registry(p, luc=dt.datetime(2026, 12, 9, 9, 0))
    assert ma == 0, dong
    assert "registry giữ nguyên" in dong[0]
    assert _xung_dot(p) == []
    assert (p / REG).read_bytes() == reg_truoc, "không đụng registry của nhánh (không SHA, không nhật ký)"
    mong = _chuan_tac({"a.md": "A0\n", "aa.md": "AA-MAIN\n", "ab.md": "AB-PR\n", "b.md": "B0\n", "c.md": "C0\n",
                       "d.md": "D0\n"})
    assert (p / MF).read_text(encoding="utf-8") == mong, "manifest sinh từ agent ĐÃ GỘP của cả hai phía"
    assert _check(p) == 0
    assert MF in _g(p, "diff", "--cached", "--name-only").stdout and MF not in _g(p, "diff", "--name-only").stdout
    assert _g(p, "rev-parse", "HEAD").stdout.strip() == truoc, "KHÔNG commit"
    assert (p / ".git/MERGE_HEAD").is_file()


def test_chi_manifest_xung_dot_ma_registry_con_hang_thi_tu_choi_khong_dung_tep(tmp_path):
    p = _hai_pr_cung_them_agent(tmp_path, moi=False)
    # Bố cục cũ: registry cũng xung đột (SHA khác) — giả lập ca «registry đã gộp xong, chỉ còn manifest» bằng cách lấy
    # registry phía nhánh rồi stage (vẫn còn hằng ghim).
    _g(p, "checkout", "--ours", "--", REG)
    _g(p, "add", "--", REG)
    assert _xung_dot(p) == [MF]
    mf_truoc = (p / MF).read_bytes()
    ma, dong = D.go_xung_dot_registry(p)
    assert ma == 1 and "còn hằng ghim" in dong[0], dong
    assert (p / MF).read_bytes() == mf_truoc and _xung_dot(p) == [MF], "mã 1 = không đụng tệp"


def test_chuyen_tiep_pr_cu_gop_nhanh_chinh_da_bo_hang(tmp_path):
    """PR mở TRƯỚC 09/12 (registry còn hằng) gộp nhánh chính đã nhận thay đổi (bỏ hằng + bộ sinh chuẩn tắc)."""
    p = _cay(tmp_path, moi=False)
    _g(p, "checkout", "-q", "-b", "pr")
    _ghi(p, ".claude/agents/a.md", "A-PR\n")
    _sinh(p, "03/12/2026: PR đổi agent a.")
    _g(p, "commit", "-qam", "pr: doi a")
    _g(p, "checkout", "-q", "main")
    _ghi(p, "scripts/regenerate_agent_manifest.py", REGEN_MOI)
    _ghi(p, REG, REGISTRY_MOI)
    _ghi(p, ".claude/agents/b.md", "B-MAIN\n")
    _sinh(p)
    _g(p, "commit", "-qam", "main: bo hang ghim + doi b")
    _g(p, "checkout", "-q", "pr")
    assert _g(p, "merge", "--no-commit", "--no-ff", "main", check=False).returncode != 0
    assert REG in _xung_dot(p)
    ma, dong = D.go_xung_dot_registry(p, luc=dt.datetime(2026, 12, 9, 9, 0))
    assert ma == 0, dong
    reg = (p / REG).read_text(encoding="utf-8")
    assert reg == REGISTRY_MOI, "registry theo nhánh chính, KHÔNG chèn lại hằng/chú thích"
    assert "SHA mới" not in dong[0]
    assert (p / MF).read_text(encoding="utf-8") == _chuan_tac({"a.md": "A-PR\n", "b.md": "B-MAIN\n", "c.md": "C0\n",
                                                                "d.md": "D0\n"})
    assert _check(p) == 0 and _xung_dot(p) == []


def test_cap_nhat_sau_sinh_lai_hai_bo_cuc(tmp_path):
    moi = tmp_path / "moi.py"
    moi.write_text(REGISTRY_MOI, encoding="utf-8", newline="\n")
    assert D.cap_nhat_sau_sinh_lai(moi, "", "x") is None and moi.read_text(encoding="utf-8") == REGISTRY_MOI
    assert not D.con_hang_ghim(REGISTRY_MOI), "chú thích nhắc tên hằng không tính là còn hằng"
    cu = tmp_path / "cu.py"
    cu.write_text(REGISTRY_CU.format(sha="0" * 64), encoding="utf-8", newline="\n")
    loi = D.cap_nhat_sau_sinh_lai(cu, "ĐÃ GHI", "x")
    assert loi and "không in SHA mới" in loi
    assert cu.read_text(encoding="utf-8") == REGISTRY_CU.format(sha="0" * 64), "lỗi thì không ghi"
    sha = "ab" * 32
    assert D.cap_nhat_sau_sinh_lai(cu, f"Self-check SHA-256 của manifest MỚI: {sha}", "09/12/2026: thử.") is None
    van_ban = cu.read_text(encoding="utf-8")
    assert sha in van_ban and "# 09/12/2026: thử." in van_ban
