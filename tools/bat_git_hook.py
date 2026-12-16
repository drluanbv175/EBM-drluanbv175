#!/usr/bin/env python3
"""Bật git hook pre-commit fail-closed (`core.hooksPath=.githooks`) cho repo gốc và repo y khoa — 26/09/2026.

CLAUDE.md §2 dặn «kích hoạt 1 lần/máy» bằng tay. Container Cloud dựng MỚI mỗi phiên nên bước tay đó
không bao giờ còn: đo 26/09, `verify_mcp_live_sync.py` báo cả hai repo `core.hooksPath=None` ⇒ mọi
commit trên Cloud đi qua mà KHÔNG chạy cổng pre-commit (mirror drift, guardrail, nhiễm artifact,
liêm chính exports/), trừ khi phiên đó tự nhớ `git -c core.hooksPath=.githooks commit`.

Chỉ đặt cấu hình git CỤC BỘ của repo (`git config core.hooksPath .githooks`) và bật bit thực thi cho
tệp hook đã có; KHÔNG sửa nội dung hook, KHÔNG đổi hook của repo đang trỏ nơi khác.
Nối vào `tu_sua_chua.py` (chạy mỗi phiên, kể cả `--pham-vi-cloud`).

16/12/2026 (sự cố `audit/nhat-ky/2026-12-16-kiem-nhanh-truoc-day-hook-y-khoa-tat.md`): repo y khoa trên Mac
nằm ở `core.hooksPath=/dev/null` — MỌI hook git tắt, kể cả pre-push mới. Bản cũ chỉ in «🟡 chưa bật»
lẫn giữa các mục máy ⇒ tắt âm thầm nhiều tuần. Nay:
  • `/dev/null` (hoặc `os.devnull`) ⇒ dòng 🔴 «TẮT MỌI HOOK» kèm lệnh bật và lệnh lùi; máy vẫn KHÔNG tự ghi
    đè (đó là lựa chọn đã đặt có chủ ý — người/phiên chủ quyết lúc bật lại).
  • Kiểm bit thực thi của MỌI hook mà git track với mode 100755 (pre-commit, pre-push…) cộng pre-commit;
    git bỏ qua âm thầm hook mất bit +x (OneDrive từng làm rơi). `--ap-dung` trả bit cho đúng các tệp đó —
    tệp track 100644 (vd post-commit y khoa) không bao giờ bị đổi mode.

Mã thoát: 0 = đã bật đủ (hoặc repo vắng) · 1 = còn repo chưa bật/mất bit (--im-khi-on) · 2 = bật thất bại
hoặc repo đang trỏ nơi khác (không tự ghi đè).
"""
from __future__ import annotations

import importlib.util
import os
import stat
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
_sp = importlib.util.spec_from_file_location("_bst_bgh", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_bst)
MONG_DOI = ".githooks"
# Giá trị hooksPath nghĩa là TẮT MỌI HOOK (không phải «thư mục hook riêng»).
TAT_HET = frozenset({"/dev/null", os.devnull})


def cac_repo() -> list[Path]:
    """Repo gốc + repo y khoa (lồng hoặc anh em) — chỉ những repo có .git và .githooks/pre-commit."""
    ung_vien = [GOC, _bst.duong_goc("medical-ebm-automation", GOC)]
    return [r for r in ung_vien if r and (r / ".git").exists() and (r / MONG_DOI / "pre-commit").is_file()]


def hooks_path(repo: Path) -> str | None:
    r = subprocess.run(["git", "-C", str(repo), "config", "--get", "core.hooksPath"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout or "").strip() or None


def hook_mat_bit_x(repo: Path) -> list[Path]:
    """Tệp hook PHẢI có bit thực thi mà đang mất: pre-commit + mọi tệp git track mode 100755 trong .githooks.

    Windows không có bit thực thi POSIX ⇒ luôn rỗng. Không đọc được chỉ mục git ⇒ chỉ xét pre-commit.
    """
    if os.name == "nt":
        return []
    r = subprocess.run(["git", "-C", str(repo), "ls-files", "-s", "--", MONG_DOI],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ten = {"pre-commit"}
    for dong in (r.stdout or "").splitlines():
        dau, _, duong = dong.partition("\t")
        if dau.startswith("100755 ") and duong.startswith(MONG_DOI + "/"):
            ten.add(duong[len(MONG_DOI) + 1:])
    tep = [repo / MONG_DOI / t for t in sorted(ten)]
    return [t for t in tep if t.is_file() and not os.access(t, os.X_OK)]


def trang_thai(repo: Path) -> tuple[str, str]:
    """(mã, lời) — mã ∈ ok · tat (hooksPath trỏ /dev/null) · khac (thư mục khác) · chua (chưa đặt) · mat_x."""
    hien = hooks_path(repo)
    if hien in TAT_HET:
        return "tat", (f"🔴 {repo.name}: core.hooksPath={hien!r} — MỌI hook git (pre-commit + pre-push) đang TẮT, "
                       f"commit/đẩy không qua chốt nào. Máy KHÔNG tự ghi đè lựa chọn này; bật lại: "
                       f"git -C \"{repo}\" config core.hooksPath {MONG_DOI} · lùi: "
                       f"git -C \"{repo}\" config core.hooksPath /dev/null")
    if hien not in (None, MONG_DOI):
        return "khac", (f"🟡 {repo.name}: core.hooksPath={hien!r} (thư mục hook khác, cần '{MONG_DOI}') — "
                        f"máy không tự ghi đè; đổi bằng: git -C \"{repo}\" config core.hooksPath {MONG_DOI}")
    if hien is None:
        return "chua", f"🟡 {repo.name}: core.hooksPath=None (cần '{MONG_DOI}') — chạy với --ap-dung để bật"
    mat = hook_mat_bit_x(repo)
    if mat:
        return "mat_x", (f"🟡 {repo.name}: hook mất bit thực thi ⇒ git bỏ qua âm thầm: "
                         + ", ".join(t.name for t in mat) + " — chạy với --ap-dung để trả bit")
    return "ok", f"🟢 {repo.name}: core.hooksPath={MONG_DOI}, hook đủ bit thực thi"


def bat(repo: Path) -> bool:
    """Đặt hooksPath; KHÔNG ghi đè nếu repo đang trỏ tới thư mục hook KHÁC hay /dev/null (quyết định của người dùng)."""
    hien = hooks_path(repo)
    if hien not in (None, MONG_DOI):
        return False
    if hien is None:
        subprocess.run(["git", "-C", str(repo), "config", "core.hooksPath", MONG_DOI], check=False)
    # Chỉ trả bit cho pre-commit + tệp git track 100755 đã mất bit (OneDrive/Windows hay làm rơi): bật bit
    # cho tệp track 100644 (vd post-commit) sẽ tạo thay đổi mode trong git — đo thật 26/09 ở repo y khoa.
    for t in hook_mat_bit_x(repo):
        t.chmod(t.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return trang_thai(repo)[0] == "ok"


def main(argv: list[str]) -> int:
    ap_dung, im = "--ap-dung" in argv, "--im-khi-on" in argv
    thieu = [(r, *trang_thai(r)) for r in cac_repo()]
    thieu = [(r, ma, loi) for r, ma, loi in thieu if ma != "ok"]
    if not thieu:
        if not im:
            print("🟢 core.hooksPath=.githooks đã bật ở mọi repo có hook, hook đủ bit thực thi.")
        return 0
    if not ap_dung:
        for _r, _ma, loi in thieu:
            print(loi)
        return 1
    hong = []
    for r, ma, loi in thieu:
        if ma in ("tat", "khac") or not bat(r):
            hong.append(r)
            print(f"✗ {loi}" if ma in ("tat", "khac") else f"✗ {trang_thai(r)[1]}")
        else:
            print(f"✓ {r.name}: core.hooksPath={hooks_path(r)!r}, hook đủ bit thực thi")
    return 2 if hong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
