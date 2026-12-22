#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rào chống lỡ tay cho phiên Claude Code: xem, kiểm, và (chỉ bác sĩ) bật hoặc gỡ.

VÌ SAO CÓ (22/12/2026, QĐ-3). Đo 21/12: cấu hình Claude Code trên Mac không có luật `deny` nào và
không có hook PreToolUse. Mọi ranh giới «agent không ký cổng, không đọc khoá, không bỏ qua
pre-commit» chỉ nằm trong câu chữ. Công cụ này đưa ranh giới đó vào cấu hình.

    python3 tools/khoa_quyen_agent.py               # xem trạng thái, chỉ đọc
    python3 tools/khoa_quyen_agent.py kiem          # như trên, mã 1 khi chưa bật hoặc bị lệch
    python3 tools/khoa_quyen_agent.py --ap-dung     # BÁC SĨ tự chạy ở Terminal: bật rào (có sao lưu)
    python3 tools/khoa_quyen_agent.py --go          # BÁC SĨ tự chạy ở Terminal: gỡ rào

Đổi cài đặt máy là thẩm quyền bác sĩ (TQ-09): `--ap-dung` và `--go` từ chối chạy trong phiên agent.
Nguồn khai: `sync/khoa-quyen-agent/khai.json`; kịch bản hook được chép ra `~/.ebm-khoa-quyen/` để
đổi nhánh hay OneDrive chưa tải xong không làm rào tắt im lặng.

Mã thoát: 0 = đã bật và khớp · 1 = chưa bật hoặc lệch · 2 = không ghi được/bị từ chối.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import shutil
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
KHAI = REPO / "sync/khoa-quyen-agent/khai.json"
TEN_HOOK = "chan_lenh_vuot_quyen.py"
BIEN_AGENT = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_REMOTE")


def doc_khai() -> dict:
    return json.loads(KHAI.read_text(encoding="utf-8"))


def thu_muc_cau_hinh() -> list[Path]:
    """Mọi thư mục cấu hình Claude Code trên máy.

    App có thể chạy phiên với `CLAUDE_CONFIG_DIR` khác `~/.claude`, còn Terminal của bác sĩ thì
    không mang biến đó. Chỉ ghi một nơi là bật rào ở chỗ không phiên nào đọc.
    """
    nha = Path.home()
    ds = [Path(os.environ["CLAUDE_CONFIG_DIR"])] if os.environ.get("CLAUDE_CONFIG_DIR") else []
    ds += [nha / ".claude", *sorted(nha.glob(".claude-*"))]
    ra: list[Path] = []
    for d in ds:
        if (d / "settings.json").is_file() and d not in ra:
            ra.append(d)
    return ra


def dich_hook() -> Path:
    return Path(doc_khai()["hook"]["dich"]).expanduser()


def lenh_hook() -> str:
    """Câu lệnh hook. Thiếu tệp thì thoát 0: `python3 <tệp mất>` trả mã 2 và sẽ chặn MỌI lệnh Bash."""
    f = dich_hook().as_posix()
    return (f'F="{f}"; if [ -f "$F" ]; then PY="$(command -v python3 || command -v python)"; '
            f'if [ -n "$PY" ]; then "$PY" "$F"; fi; fi')


def _la_hook_cua_ta(muc: dict) -> bool:
    return any(TEN_HOOK in str(h.get("command", "")) for h in muc.get("hooks", []))


def lech(st: dict) -> list[str]:
    """Những gì cấu hình này còn thiếu so với bản khai."""
    khai = doc_khai()
    co = set((st.get("permissions") or {}).get("deny") or [])
    ra = [f"thiếu luật cấm {r}" for r in khai["deny"] if r not in co]
    muc = [m for m in (st.get("hooks") or {}).get(khai["hook"]["su_kien"]) or [] if _la_hook_cua_ta(m)]
    if not muc:
        ra.append("chưa có hook chặn lệnh Bash")
    elif not any(m.get("matcher") == khai["hook"]["matcher"] and any(
            h.get("command") == lenh_hook() for h in m["hooks"]) for m in muc):
        ra.append("hook chặn lệnh Bash khác bản khai")
    if st.get("disableAllHooks"):
        ra.append("disableAllHooks đang bật nên hook không chạy")
    return ra


def trang_thai() -> tuple[int, list[str]]:
    khai, dong, ma = doc_khai(), [], 0
    nguon, dich = REPO / khai["hook"]["kich_ban"], dich_hook()
    ds = thu_muc_cau_hinh()
    if not ds:
        return 1, ["⚪ không thấy thư mục cấu hình Claude Code nào trên máy này"]
    if not dich.is_file():
        ma = 1
        dong.append(f"⚪ chưa chép kịch bản hook ra {dich}")
    elif dich.read_bytes() != nguon.read_bytes():
        ma = 1
        dong.append(f"🟠 kịch bản hook ở {dich} khác bản trong repo")
    for d in ds:
        try:
            thieu = lech(json.loads((d / "settings.json").read_text(encoding="utf-8")))
        except ValueError as e:
            ma = 1
            dong.append(f"🔴 {d}/settings.json hỏng: {e}")
            continue
        if thieu:
            ma = 1
            dong.append(f"⚪ {d}: " + "; ".join(thieu))
        else:
            dong.append(f"🟢 {d}: đủ {len(khai['deny'])} luật cấm và hook")
    vet = dich.parent / "vet_chan.jsonl"
    if vet.is_file():
        dong.append(f"ⓘ {sum(1 for _ in vet.open(encoding='utf-8'))} lần đã chặn — vết: {vet}")
    return ma, dong


def _sua(st: dict, bat: bool) -> dict:
    """Chỉ đụng luật cấm và hook của bản khai; mọi khoá khác của bác sĩ giữ nguyên."""
    khai = doc_khai()
    st = json.loads(json.dumps(st))
    q = st.setdefault("permissions", {})
    q["deny"] = [r for r in q.get("deny") or [] if r not in khai["deny"]] + (khai["deny"] if bat else [])
    if not q["deny"]:
        del q["deny"]
    if not q:
        del st["permissions"]
    h = st.setdefault("hooks", {})
    sk = khai["hook"]["su_kien"]
    h[sk] = [m for m in h.get(sk) or [] if not _la_hook_cua_ta(m)]
    if bat:
        h[sk].append({"matcher": khai["hook"]["matcher"], "hooks": [
            {"type": "command", "command": lenh_hook(), "timeout": khai["hook"]["timeout"]}]})
    if not h[sk]:
        del h[sk]
    if not h:
        del st["hooks"]
    return st


def ap_dung(bat: bool) -> int:
    agent = [b for b in BIEN_AGENT if os.environ.get(b)]
    if agent:
        print(f"⛔ Từ chối: đang chạy trong phiên agent ({agent[0]}). Bác sĩ tự chạy lệnh này ở Terminal.")
        return 2
    ds = thu_muc_cau_hinh()
    if not ds:
        print("⛔ Không thấy settings.json nào của Claude Code trên máy này.")
        return 2
    moi = {}
    for d in ds:                                # đọc hết trước: một tệp hỏng thì không ghi tệp nào
        try:
            moi[d] = _sua(json.loads((d / "settings.json").read_text(encoding="utf-8")), bat)
        except ValueError as e:
            print(f"⛔ {d}/settings.json không đọc được ({e}). Chưa ghi gì.")
            return 2
    khai, dich = doc_khai(), dich_hook()
    try:
        if bat:
            dich.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / khai["hook"]["kich_ban"], dich)
        gio = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        for d, st in moi.items():
            f = d / "settings.json"
            shutil.copy2(f, d / f"settings.json.truoc-khoa-quyen-{gio}")
            tam = d / "settings.json.tam-khoa-quyen"
            tam.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            os.replace(tam, f)
            print(f"✓ {'đã bật' if bat else 'đã gỡ'} rào ở {f} (bản cũ: settings.json.truoc-khoa-quyen-{gio})")
    except OSError as e:
        print(f"⛔ Không ghi được: {e}")
        return 2
    print("Có hiệu lực từ phiên Claude Code mở sau lúc này.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Rào chống lỡ tay cho phiên Claude Code (QĐ-3)")
    ap.add_argument("viec", nargs="?", choices=["xem", "kiem"], default="xem")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--ap-dung", action="store_true", help="bật rào; chỉ bác sĩ chạy ở Terminal")
    g.add_argument("--go", action="store_true", help="gỡ rào; chỉ bác sĩ chạy ở Terminal")
    a = ap.parse_args(argv)
    if a.ap_dung or a.go:
        return ap_dung(a.ap_dung)
    ma, dong = trang_thai()
    print("\n".join(["KHOÁ QUYỀN AGENT (QĐ-3)", *("  " + d for d in dong)]))
    if ma and a.viec == "xem":
        print(f"  Bật: python3 \"{Path(__file__).resolve()}\" --ap-dung  (bác sĩ tự chạy ở Terminal)")
    return ma if a.viec == "kiem" else 0


if __name__ == "__main__":
    raise SystemExit(main())
