#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐỒNG BỘ HOOK SessionStart — đưa cơ chế TỰ ĐỘNG đi được sang máy kia.

VÌ SAO CÓ (21/08/2026). Toàn bộ tính «tự động» của hệ nằm ở hook `SessionStart`:
7 chốt chạy mỗi phiên (chot_hoi_quy_bai_hoc · dong_bo_skill · kiem_do_tuoi_chung_cu
· kiem_nguon_that · kiem_plugin_day_du · tu_khoi_dong · tu_sua_chua). Nhưng hook
được khai trong `.claude/settings.json`, mà `.gitignore` loại trừ `/.claude/*`
(chỉ giữ `agents/`). Hệ quả: **bản khai hook không tồn tại ở đâu trong git** — máy
Windows muốn có cùng cơ chế thì phải gõ lại bằng tay, và không có bản nguồn nào để
đối chiếu xem hai máy còn khớp không. Đây là chỗ hở lớn nhất của chữ «tự động»:
mọi thứ khác (skill · agent · plugin · bộ nhớ · lệnh tiếng Việt) đều đã có đường đi.

CÔNG CỤ NÀY KHÔNG TỰ VIẾT HOOK. Nó XUẤT từ máy đang chạy đúng ra thành bản nguồn
trong git, rồi CÀI bản nguồn đó sang máy kia. Lý do là nguyên tắc nền của kho: bản
khai hook thật chỉ máy đó mới biết; một bản do công cụ soạn theo trí nhớ tài liệu
sẽ sai cờ, sai đường dẫn, và hỏng im lặng — đúng họ lỗi mà `.githooks/pre-commit`
sinh ra để chặn.

Theo đúng khuôn `sync/copy-claude-md.sh` đã dùng cho `~/.claude/CLAUDE.md`: CHÉP
chứ không liên kết. Hook là cấu hình nền — nếu nó là symlink trỏ vào cây đồng bộ
mà file chưa tải về thì Claude Code mất hook một cách IM LẶNG.

    python3 tools/dong_bo_hook_sessionstart.py --xuat      # máy đang đúng → git
    python3 tools/dong_bo_hook_sessionstart.py             # đối chiếu, chỉ đọc
    python3 tools/dong_bo_hook_sessionstart.py --ap-dung   # git → máy này (có sao lưu)

Mã thoát: 0 khớp · 1 lệch/chưa có nguồn · 2 không ghi được.

ĐỔI CHỖ 01/09/2026 — phạm vi `du-an` nay là `.claude/settings.local.json`, KHÔNG còn là
`.claude/settings.json`. Lý do: `.claude/settings.json` từ 01/09 ĐI QUA GIT và chỉ khai
MỘT hook chuẩn bị phiên cloud (`.claude/hooks/session-start.sh`, tự thoát khi không phải
remote). Tám chốt của MÁY THẬT trỏ vào venv/kho plugin/OneDrive riêng từng máy nên
KHÔNG được đi qua git — chúng ở `settings.local.json` (gitignore giữ nguyên). Đo 01/09:
hook ở hai file CỘNG DỒN (cả hai chạy), nên tách như vậy không mất chốt nào.
⚠ Máy đã có `.claude/settings.json` CHƯA TRACK (bản cũ giữ 8 chốt) sẽ bị `git pull` từ
chối («untracked working tree file would be overwritten»). Cách xử lý MỘT LẦN, trước pull:
    mv .claude/settings.json .claude/settings.local.json && git pull
Công cụ này phát hiện tình huống đó và in đúng lệnh trên, không tự dời file hộ (dời cấu
hình của máy là việc bác sĩ phải thấy tận mắt).

VÁ CÚ PHÁP 16/09/2026 (BH106) — `A && B || C` KHÔNG PHẢI if/else khi B tự trả mã khác 0
có chủ ý. 8/10 lệnh trong `sync/hooks-sessionstart.json` dùng mẫu
`command -v python3 >/dev/null 2>&1 && python3 X --im-khi-on || python X --im-khi-on`.
Các công cụ `--im-khi-on` CỐ Ý trả mã 1/2 để báo «có việc/có lệch» (`dong_bo_skill.py` trả 1
khi có skill cần đẩy; `tu_sua_chua.py` trả 2 khi còn việc cần bác sĩ) — nên `||` đọc nhầm mã
đó thành «python3 lỗi» và CHẠY LẠI công cụ bằng `python`. Trên máy có cả hai lệnh: chạy 2 lần
mỗi phiên (kể cả `tu_sua_chua.py --ap-dung`, vốn có ghi). Trên Mac không có lệnh `python`:
chỉ in `command not found` ra stderr — dấu vết đã thấy ở transcript phiên resume 16/09/2026.
Đã sửa TRỰC TIẾP trong `sync/hooks-sessionstart.json` (ngoại lệ có chủ ý với nguyên tắc «KHÔNG
soạn tay» ở trên — đây là lỗi cú pháp shell CHUNG cho cả 8 lệnh, không phải nội dung nghiệp vụ
riêng máy nào): chọn `PY=$(command -v python3 || command -v python)` MỘT LẦN rồi gọi `"$PY"`
đúng một lần trong nhánh if/else lồng — đúng khuôn lệnh #1 (dong_bo_skill_claude_codex) vốn đã
viết đúng từ đầu. Hàm `xuat()`/`ap_dung()` ở dưới KHÔNG đổi — bug nằm trong NỘI DUNG bản nguồn,
không phải trong cơ chế export/apply. ⚠ Máy nào còn giữ bản CŨ trong `.claude/settings.local.json`
phải `--ap-dung` để nhận bản vá TRƯỚC khi lỡ chạy `--xuat` lần nữa; `--xuat` từ máy chưa vá sẽ
ghi bản lỗi đè lên bản đã vá trong git. Kiểm hồi quy: BH106 trong `tools/chot_hoi_quy_bai_hoc.py`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
from thu_muc_claude import thu_muc_cau_hinh  # noqa: E402

NGUON = REPO / "sync/hooks-sessionstart.json"
PHAM_VI = {
    "du-an": REPO / ".claude/settings.local.json",   # 8 chốt máy thật — KHÔNG qua git
    "nguoi-dung": thu_muc_cau_hinh() / "settings.json",
}
# File ĐI QUA GIT từ 01/09/2026: chỉ giữ hook phiên cloud. Không bao giờ là đích ghi.
SETTINGS_TRACKED = REPO / ".claude/settings.json"
HOOK_CLOUD = ".claude/hooks/session-start.sh"


def _la_ban_cu_chua_track() -> bool:
    """True khi `.claude/settings.json` là BẢN CŨ của máy (giữ chốt thật, chưa track).

    Nhận diện theo NỘI DUNG, không theo trạng thái git: bản tracked chỉ có đúng hook
    cloud; bản cũ có ≥1 lệnh KHÔNG trỏ vào hook cloud. Nhờ vậy phát hiện được cả
    trước lẫn sau khi bác sĩ pull (sau pull mà còn thấy thì là pull chưa hoàn tất).
    """
    hook = lay_hook(doc_json(SETTINGS_TRACKED))
    lenh = [h.get("command", "") for m in hook for h in (m.get("hooks") or [])]
    return bool(lenh) and any(HOOK_CLOUD not in c for c in lenh)


def _nhac_doi_ban_cu() -> None:
    print("⚠ `.claude/settings.json` đang giữ chốt của MÁY NÀY (bản cũ, chưa track).")
    print("  Từ 01/09/2026 file đó đi qua git và chỉ khai hook cloud; chốt máy thật")
    print("  phải nằm ở `.claude/settings.local.json`. Dời MỘT LẦN rồi pull:")
    print("      mv .claude/settings.json .claude/settings.local.json && git pull")


def doc_json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def lay_hook(cai_dat: dict) -> list:
    """Rút đúng khối SessionStart, không đụng phần còn lại của settings."""
    return (cai_dat.get("hooks") or {}).get("SessionStart") or []


def xuat(dich_pham_vi: str) -> int:
    """Chụp khối SessionStart của máy này thành bản nguồn trong git."""
    p = PHAM_VI[dich_pham_vi]
    hook = lay_hook(doc_json(p))
    if not hook:
        print(f"✗ Máy này không có hook SessionStart ở {p} — không có gì để xuất.",
              file=sys.stderr)
        if dich_pham_vi == "du-an" and _la_ban_cu_chua_track():
            _nhac_doi_ban_cu()
        else:
            print("  Chạy `--xuat` trên MÁY ĐANG CHẠY ĐÚNG (thường là Mac).", file=sys.stderr)
        return 1
    NGUON.parent.mkdir(parents=True, exist_ok=True)
    NGUON.write_text(json.dumps({
        "_ghi_chu": (
            "BẢN NGUỒN của hook SessionStart — chép từ máy đang chạy đúng bằng "
            "`python3 tools/dong_bo_hook_sessionstart.py --xuat`, KHÔNG soạn tay. "
            "Máy kia cài bằng `--ap-dung`. Phạm vi du-an ghi vào "
            ".claude/settings.local.json (không qua git — chốt trỏ vào venv/kho "
            "plugin riêng từng máy); .claude/settings.json từ 01/09/2026 đi qua git "
            "và chỉ giữ hook phiên cloud."),
        "_pham_vi": dich_pham_vi,
        "_xuat_luc": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "SessionStart": hook,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    lenh = sum(len(m.get("hooks") or []) for m in hook)
    print(f"✓ Đã xuất {lenh} lệnh hook SessionStart ({dich_pham_vi}) → {NGUON}")
    print("  Commit file này để máy kia dùng được.")
    return 0


def ap_dung(dich_pham_vi: str, that: bool) -> int:
    """Cài bản nguồn vào settings của máy này; chỉ chạm khoá hooks.SessionStart."""
    nguon = doc_json(NGUON)
    muon = nguon.get("SessionStart")
    if not muon:
        print(f"✗ Chưa có bản nguồn {NGUON} — chạy `--xuat` trên máy đang chạy đúng.",
              file=sys.stderr)
        return 1

    p = PHAM_VI[dich_pham_vi]
    hien = doc_json(p)
    dang_co = lay_hook(hien)
    if dang_co == muon:
        print(f"✓ Hook SessionStart đã khớp bản nguồn ({dich_pham_vi}).")
        return 0
    if dich_pham_vi == "du-an" and not dang_co and _la_ban_cu_chua_track():
        _nhac_doi_ban_cu()
        return 1

    if not that:
        print(f"⚠ Hook SessionStart LỆCH bản nguồn ({dich_pham_vi}):")
        print(f"    máy này: {sum(len(m.get('hooks') or []) for m in dang_co)} lệnh")
        print(f"    nguồn  : {sum(len(m.get('hooks') or []) for m in muon)} lệnh")
        print("  Thêm --ap-dung để cài bản nguồn (sẽ sao lưu settings hiện tại).")
        return 1

    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists():
            luu = p.with_name(f"{p.name}.bak-{dt.datetime.now():%Y%m%d-%H%M%S}")
            shutil.copy2(p, luu)
            print(f"  (đã sao lưu {luu.name})")
        # Chỉ ghi đè đúng một khoá. Settings còn giữ permissions, env,
        # skillListingBudgetFraction… — đè cả file là xoá cấu hình riêng của máy.
        hien.setdefault("hooks", {})["SessionStart"] = muon
        p.write_text(json.dumps(hien, ensure_ascii=False, indent=2) + "\n",
                     encoding="utf-8", newline="\n")
    except OSError as exc:
        print(f"✗ Không ghi được {p}: {exc}", file=sys.stderr)
        return 2
    print(f"✓ Đã cài hook SessionStart vào {p}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Đồng bộ hook SessionStart giữa hai máy")
    ap.add_argument("--xuat", action="store_true", help="máy này → bản nguồn trong git")
    ap.add_argument("--ap-dung", action="store_true", help="bản nguồn → máy này (có sao lưu)")
    ap.add_argument("--pham-vi", choices=sorted(PHAM_VI), default="du-an",
                    help="settings dự án (mặc định) hay của người dùng")
    a = ap.parse_args()
    if a.xuat:
        return xuat(a.pham_vi)
    return ap_dung(a.pham_vi, a.ap_dung)


if __name__ == "__main__":
    raise SystemExit(main())
