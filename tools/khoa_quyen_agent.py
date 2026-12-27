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

RÀO BỊ MẤT THÌ PHẢI CÓ NGƯỜI BÁO (28/12/2026). Rào nằm trong `settings.json`, tệp mà ứng dụng Claude từng ghi đè hai lần
(17/08 và 21/08/2026). `canh()` đo rào đã bật có còn nguyên không để hòm việc (`tu_de_xuat_viec.py`) báo bác sĩ; chỉ đo, không bật lại.
`--go` xoá luôn kịch bản đã chép ra, nên máy phân biệt được «bác sĩ đã gỡ» với «bị mất».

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
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
KHAI = REPO / "sync/khoa-quyen-agent/khai.json"
TEN_HOOK = "chan_lenh_vuot_quyen.py"
TEN_SAO_LUU = "settings.json.truoc-khoa-quyen-"
LUAT_THIEU = "thiếu luật cấm "
HOOK_MAT, HOOK_DOI, HOOK_TAT = ("chưa có hook chặn lệnh Bash", "hook chặn lệnh Bash khác bản khai",
                                "disableAllHooks đang bật nên hook không chạy")
CHU_THUONG = {HOOK_MAT: "không có chốt chặn lệnh", HOOK_DOI: "chốt chặn lệnh đã bị đổi", HOOK_TAT: "mọi chốt đang bị tắt chung"}
BIEN_AGENT = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_REMOTE")


def doc_khai() -> dict:
    return json.loads(KHAI.read_text(encoding="utf-8"))


def thu_muc_cau_hinh() -> list[Path]:
    """Mọi thư mục cấu hình Claude Code trên máy.

    App có thể chạy phiên với `CLAUDE_CONFIG_DIR` khác `~/.claude`, còn Terminal của bác sĩ thì
    không mang biến đó. Chỉ ghi một nơi là bật rào ở chỗ không phiên nào đọc.
    """
    return [d for d in _ung_vien() if (d / "settings.json").is_file()]


def _ung_vien() -> list[Path]:
    nha = Path.home()
    ds = [Path(os.environ["CLAUDE_CONFIG_DIR"])] if os.environ.get("CLAUDE_CONFIG_DIR") else []
    return list(dict.fromkeys([*ds, nha / ".claude", *sorted(nha.glob(".claude-*"))]))


def noi_phai_co_rao() -> list[Path]:
    """Hồ sơ Claude Code có phiên chạy (thư mục `projects`) hoặc đã từng bật rào (còn bản sao lưu), kể cả khi `settings.json` đã mất.

    `~/.claude-*` còn là thư mục của phần mềm khác; đòi rào ở đó là báo động giả."""
    return [d for d in _ung_vien() if (d / "projects").is_dir() or any(d.glob(TEN_SAO_LUU + "*"))]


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
    ra = [LUAT_THIEU + r for r in khai["deny"] if r not in co]
    muc = [m for m in (st.get("hooks") or {}).get(khai["hook"]["su_kien"]) or [] if _la_hook_cua_ta(m)]
    if not muc:
        ra.append(HOOK_MAT)
    elif not any(m.get("matcher") == khai["hook"]["matcher"] and any(
            h.get("command") == lenh_hook() for h in m["hooks"]) for m in muc):
        ra.append(HOOK_DOI)
    if st.get("disableAllHooks"):
        ra.append(HOOK_TAT)
    return ra


def _doc_cai_dat(f: Path) -> dict:
    st = json.loads(f.read_text(encoding="utf-8"))
    if not isinstance(st, dict):
        raise ValueError("không phải đối tượng JSON")
    return st


def _doc_hai_lan(f: Path) -> dict:
    """Ứng dụng có thể đang ghi đè tệp đúng lúc đo: gặp JSON dở thì đợi một nhịp rồi đọc lại, hỏng cả hai lần mới là hỏng."""
    try:
        return _doc_cai_dat(f)
    except ValueError:
        time.sleep(0.3)
        return _doc_cai_dat(f)


def _ke_thieu(ds: list[str], tong: int) -> str:
    """Điều thiếu của một nơi, viết cho bác sĩ đọc."""
    luat = sum(x.startswith(LUAT_THIEU) for x in ds)
    ra = ["không còn luật cấm nào" if luat == tong else f"thiếu {luat}/{tong} luật cấm"] if luat else []
    return ", ".join(ra + [CHU_THUONG[x] for x in ds if x in CHU_THUONG])


def canh() -> dict:
    """Rào đã bật ở máy này còn nguyên không — hòm việc đọc. CHỈ ĐO, không ghi gì.

    `muc`: «chua_bat» (chưa bật lần nào ở máy này, hoặc bác sĩ đã gỡ) · «du» · «mat» (mất hẳn hay thiếu một phần) · «cu» (đủ, nhưng
    kịch bản chặn lệnh cũ hơn bản trong repo). `thieu`: {nơi: điều thiếu}. `hong`: nơi có tệp cài đặt không đọc được thành JSON, lệnh
    bật sẽ từ chối tới khi tệp được khôi phục. Lỗi đĩa hay quyền đọc ⇒ ném OSError: bên gọi phải ghi «không đo được»."""
    khai, dich = doc_khai(), dich_hook()
    thieu, hong, con_dau = {}, [], dich.is_file()
    for d in noi_phai_co_rao():
        ten = "~/" + d.name if d.parent == Path.home() else str(d)
        if not (d / "settings.json").is_file():
            thieu[ten] = "tệp cài đặt không còn"
            continue
        try:
            ds = lech(_doc_hai_lan(d / "settings.json"))
        except ValueError:
            thieu[ten] = "tệp cài đặt hỏng"
            hong.append(ten)
            continue
        con_dau = con_dau or HOOK_MAT not in ds or sum(x.startswith(LUAT_THIEU) for x in ds) < len(khai["deny"])
        if ds:
            thieu[ten] = _ke_thieu(ds, len(khai["deny"]))
    if not con_dau:
        return {"muc": "chua_bat", "thieu": {}, "hong": []}
    if not dich.is_file():
        thieu["~/" + dich.parent.name] = "không còn kịch bản chặn lệnh"
    if thieu:
        return {"muc": "mat", "thieu": thieu, "hong": hong}
    cu = dich.read_bytes() != (REPO / khai["hook"]["kich_ban"]).read_bytes()
    return {"muc": "cu" if cu else "du", "thieu": {}, "hong": []}


def trang_thai() -> tuple[int, list[str]]:
    khai, dong, ma = doc_khai(), [], 0
    nguon, dich = REPO / khai["hook"]["kich_ban"], dich_hook()
    ds = thu_muc_cau_hinh()
    vang = [d for d in noi_phai_co_rao() if d not in ds]
    if not ds and not vang:
        return 1, ["⚪ không thấy thư mục cấu hình Claude Code nào trên máy này"]
    for d in vang:
        ma = 1
        dong.append(f"⚪ {d}: không có settings.json nên không có rào")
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
    moi = {d: _sua({}, True) for d in noi_phai_co_rao() if d not in ds} if bat else {}   # tệp cài đặt đã mất: dựng lại
    if not ds and not moi:
        print("⛔ Không thấy settings.json nào của Claude Code trên máy này.")
        return 2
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
            cu = f"bản cũ: {TEN_SAO_LUU}{gio}" if f.is_file() else "trước đó không có tệp này"
            if f.is_file():
                shutil.copy2(f, d / f"{TEN_SAO_LUU}{gio}")
            tam = d / "settings.json.tam-khoa-quyen"
            tam.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            os.replace(tam, f)
            print(f"✓ {'đã bật' if bat else 'đã gỡ'} rào ở {f} ({cu})")
        if not bat:
            dich.unlink(missing_ok=True)        # còn kịch bản mà không còn luật thì `canh()` hiểu là rào bị mất
    except OSError as e:
        print(f"⛔ Không ghi được: {e}")
        return 2
    print("Có hiệu lực ngay, kể cả ở phiên Claude Code đang mở." if bat else
          "Chốt chặn lệnh hết tác dụng ngay; phiên đang mở có thể còn giữ luật cấm tới khi mở lại.")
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
