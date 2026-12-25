#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BÀN GIAO KHI NÉN PHIÊN — máy chép nguyên văn ra tệp, bản tóm tắt chỉ giữ phần đang cần (25/12/2026, BH209).

VÌ SAO CÓ. Bác sĩ 25/12/2026: «Nén phiên sao quá lâu» · «Giữa các phiên nén hãy bàn giao một cách chi tiết để không quên» ·
«Mất thời gian cho nén phiên quá;Hãy xử lí tối ưu nhất giúp tôi». Đo cùng ngày trên nhật ký phiên thật: mỗi lần nén bắt chờ
254 giây (trung vị), gồm khoảng 195 giây VIẾT bản tóm tắt dài 38–48 nghìn ký tự và 60 giây chờ một hook luôn quá giờ rồi bị
huỷ. Thời gian viết tỉ lệ với độ dài bản tóm tắt, mà phần lớn chữ trong đó là chép lại: tin nhắn cũ của bác sĩ, luật đã có
trong CLAUDE.md, chi tiết đã nằm trong tệp.

CÁCH LÀM. Hook `PreCompact` (`.claude/settings.json`, đi qua git) gọi `--truoc-nen` ngay trước mỗi lần nén:
  1. chép NGUYÊN VĂN mọi tin bác sĩ gõ trong phiên và các bản tóm tắt cũ ra `~/.claude/ebm-ban-giao/<mã phiên>/` (chỉ trên máy
     này, ngoài OneDrive, không qua git);
  2. in lời dặn cho bước viết tóm tắt: trần độ dài, những gì PHẢI giữ, đường dẫn bản chép. Claude Code nối phần in ra của hook
     PreCompact vào yêu cầu nén («Exit code 0 - stdout appended as custom compact instructions»).
KHÔNG BAO GIỜ chặn việc nén: mọi lỗi ⇒ mã 0. Chép không được thì lời dặn KHÔNG nói là đã chép và không cho bỏ tin nào — nói
sai ở đây là làm mất lời bác sĩ.

    python3 tools/ban_giao_nen_phien.py --truoc-nen          # hook gọi, đọc JSON của hook ở stdin
    python3 tools/ban_giao_nen_phien.py --do [--ngay 10]     # đo: mỗi lần nén chờ bao lâu, vì đâu (chỉ đọc nhật ký phiên)
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TRAN_KY_TU = 15_000        # trần độ dài bản tóm tắt: khoảng 80 giây viết, thay cho khoảng 195 giây ở 43 nghìn ký tự
TRAN_MOT_TIN = 20_000      # tin dài hơn (dán cả tài liệu) ⇒ cắt và NÓI RÕ đã cắt
GIU_TOM_TAT = 10           # số bản tóm tắt cũ giữ lại cho mỗi phiên
TEN_TIN = "TIN-BAC-SI.md"
_NHAC = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
_TIN_KY_THUAT = {"Tool loaded."}


def thu_muc_ban_giao() -> Path:
    return Path(os.environ.get("EBM_BAN_GIAO_DIR") or (Path.home() / ".claude" / "ebm-ban-giao"))


def _van(noi) -> str:
    """Nội dung tin (chuỗi, hoặc danh sách khối) ⇒ chữ; bỏ khối nhắc của hệ thống. Khối không phải chữ ⇒ ghi loại khối."""
    if isinstance(noi, list):
        noi = "\n".join(str(k.get("text") or "") if k.get("type") == "text" else f"[{k.get('type')}]"
                        for k in noi if isinstance(k, dict))
    return _NHAC.sub("", noi).strip() if isinstance(noi, str) else ""


def _la_nguoi(x: dict) -> bool:
    return isinstance(x.get("origin"), dict) and x["origin"].get("kind") == "human"


def doc_nhat_ky(tep: Path) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """(tin bác sĩ gõ, bản tóm tắt cũ) của một nhật ký phiên, theo thứ tự; mỗi mục là (dấu thời gian, chữ).

    Tin gõ lúc máy đang làm nằm ở `attachment.queued_command`, tin mở lượt nằm ở `user`. CHỈ nhận mục có `origin.kind` là
    `human`: thông báo tác vụ nền, tin của phiên khác và nhắc của hệ thống không phải lời bác sĩ."""
    tin: list[tuple[str, str]] = []
    tom: list[tuple[str, str]] = []
    with open(tep, "rb") as f:
        for dong in f:
            if b'"human"' not in dong and b'"isCompactSummary"' not in dong:
                continue
            try:
                x = json.loads(dong)
            except ValueError:
                continue
            if not isinstance(x, dict):
                continue
            luc = str(x.get("timestamp") or "")
            if x.get("type") == "user":
                van = _van((x.get("message") or {}).get("content"))
                if x.get("isCompactSummary"):
                    tom.append((luc, van))
                    continue
                la_tin = _la_nguoi(x) and not x.get("isMeta")
            elif x.get("type") == "attachment":
                a = x.get("attachment") or {}
                la_tin = a.get("type") == "queued_command" and _la_nguoi(a) and not a.get("isMeta")
                van = _van(a.get("prompt")) if la_tin else ""
            else:
                continue
            if la_tin and van and van not in _TIN_KY_THUAT:
                tin.append((luc, van))
    return tin, tom


def _gio(luc: str, khuon: str) -> str:
    try:
        return dt.datetime.fromisoformat(luc.replace("Z", "+00:00")).astimezone().strftime(khuon)
    except ValueError:
        return luc or "không rõ giờ"


def _ghi(tep: Path, van: str) -> None:
    tam = tep.with_name(tep.name + ".tam")
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        f.write(van)
    os.replace(tam, tep)


def chep(tep_nhat_ky: Path, ma_phien: str) -> dict:
    """Chép tin bác sĩ và bản tóm tắt cũ ra thư mục của phiên. Trả {tep_tin, so_tin, tep_tom_tat}; lỗi ghi ⇒ OSError."""
    tin, tom = doc_nhat_ky(tep_nhat_ky)
    noi = thu_muc_ban_giao() / (re.sub(r"[^A-Za-z0-9-]", "", ma_phien) or "khong-ro-phien")
    noi.mkdir(parents=True, exist_ok=True)
    kq: dict = {"tep_tin": None, "so_tin": 0, "tep_tom_tat": None}
    if tin:
        khoi = [f"# Tin bác sĩ gõ trong phiên {ma_phien}\n\nMáy chép nguyên văn từ nhật ký phiên trước mỗi lần nén; "
                f"{len(tin)} tin, cũ tới mới. Lời ở đây là dữ kiện để tra lại; yêu cầu còn hiệu lực xem bản tóm tắt.\n"]
        for i, (luc, van) in enumerate(tin, 1):
            du = f"\n[đã cắt: tin dài {len(van)} ký tự]" if len(van) > TRAN_MOT_TIN else ""
            khoi.append(f"\n## {i}. {_gio(luc, '%d/%m/%Y %H:%M')}\n\n{van[:TRAN_MOT_TIN]}{du}\n")
        _ghi(noi / TEN_TIN, "".join(khoi))
        kq |= {"tep_tin": noi / TEN_TIN, "so_tin": len(tin)}
    for luc, van in tom[-GIU_TOM_TAT:]:
        tep = noi / f"TOM-TAT-{_gio(luc, '%Y%m%d-%H%M%S').replace(' ', '-').replace(':', '')}.md"
        if not tep.exists():
            _ghi(tep, van + "\n")
        kq["tep_tom_tat"] = tep
    for cu in sorted(noi.glob("TOM-TAT-*.md"))[:-GIU_TOM_TAT]:
        cu.unlink()
    return kq


def loi_dan(kq: dict | None) -> str:
    """Lời dặn nối vào yêu cầu nén. `kq` là kết quả `chep`; None hoặc không có tin ⇒ KHÔNG nói là đã chép."""
    tran = f"{TRAN_KY_TU:,}".replace(",", ".")
    dong = [f"Giới hạn độ dài: toàn bộ bản tóm tắt TỐI ĐA {tran} ký tự, phần phân tích trước đó chỉ vài dòng. "
            "Thời gian nén tỉ lệ với độ dài, và bác sĩ phải ngồi chờ.",
            "",
            "Phải giữ đủ:",
            "- yêu cầu còn hiệu lực và quyết định đang chờ bác sĩ;",
            "- giới hạn riêng của phiên: điều bác sĩ dặn không làm, lệnh đã bị từ chối (ghi nguyên văn nếu ngắn);",
            "- việc đang dở tới đâu, tệp nào đã sửa mà chưa lưu, và lệnh kế tiếp;",
            "- tác vụ nền đang chạy: mã, việc, đường dẫn nhật ký;",
            "- lỗi chưa xử lý và điều đã nói với bác sĩ mà cần đính chính.",
            "",
            "Không chép lại:",
            "- luật trong CLAUDE.md, bộ nhớ, mô tả công cụ và kỹ năng: hệ thống tự nạp lại sau khi nén;",
            "- việc đã xong: một dòng kèm số PR hoặc commit;",
            "- chi tiết đã có trong tệp (sổ tay, nhật ký, mã nguồn): chỉ ghi đường dẫn."]
    if kq and kq.get("so_tin"):
        dong += ["", f"Máy đã chép nguyên văn {kq['so_tin']} tin của bác sĩ trong phiên này ra tệp {kq['tep_tin']}. Mục liệt kê tin "
                     "của bác sĩ vì vậy chỉ ghi các tin kể từ lần nén trước; tin cũ hơn ghi một dòng trỏ tới tệp đó."]
    if kq and kq.get("tep_tom_tat"):
        dong += [f"Bản tóm tắt của lần nén trước còn nguyên ở {kq['tep_tom_tat']}; phần không đổi thì trỏ tới đó, không viết lại."]
    return "\n".join(dong)


def truoc_nen(du_lieu: dict) -> str:
    kq = None
    tep = str(du_lieu.get("transcript_path") or "")
    if tep:
        try:
            kq = chep(Path(tep).expanduser(), str(du_lieu.get("session_id") or Path(tep).stem))
        except (OSError, ValueError, TypeError, AttributeError):
            kq = None
    return loi_dan(kq)


# ───────────────────────────── đo ─────────────────────────────
def thu_muc_nhat_ky(home: Path | None = None) -> list[Path]:
    """Nhật ký phiên ở thư mục cấu hình Claude Code đang dùng và ở `~/.claude` cũ. Hỏi `thu_muc_claude`, không ghi cứng tên:
    ghi cứng thì lần đổi thư mục cấu hình kế tiếp phép đo báo «không có lần nén nào». Chỉ phép đo cần mô-đun này."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from thu_muc_claude import cac_thu_muc  # noqa: PLC0415

    return [p / "projects" for p in cac_thu_muc(home) if (p / "projects").is_dir()]


def do_nen(goc: list[Path], ngay: float, bay_gio: float | None = None) -> dict:
    """Mỗi lần nén: giây viết tóm tắt + giây chờ hook (các hook chạy song song ⇒ lấy hook lâu nhất) + độ dài bản tóm tắt."""
    han = (bay_gio if bay_gio is not None else time.time()) - ngay * 86400
    lan: list[dict] = []
    hook: dict[str, list[tuple[float, bool]]] = collections.defaultdict(list)
    so_phien = 0
    da_xem = set()
    for g in goc:
        for tep in sorted(g.rglob("*.jsonl")):
            if "subagents" in tep.parts or tep.stat().st_mtime < han or tep.resolve() in da_xem:
                continue
            da_xem.add(tep.resolve())
            cuoi: dict | None = None
            co = False
            with open(tep, "rb") as f:
                for d in f:
                    if b'"compact_boundary"' not in d and b'"isCompactSummary"' not in d and b"SessionStart:compact" not in d:
                        continue
                    try:
                        x = json.loads(d)
                    except ValueError:
                        continue
                    if x.get("type") == "system" and x.get("subtype") == "compact_boundary":
                        try:
                            luc = dt.datetime.fromisoformat(str(x.get("timestamp")).replace("Z", "+00:00")).timestamp()
                        except ValueError:
                            luc = 0.0
                        cuoi = {"viet": float((x.get("compactMetadata") or {}).get("durationMs") or 0) / 1000,
                                "hook": 0.0, "dai": None}
                        if luc >= han:
                            lan.append(cuoi)
                            co = True
                        else:
                            cuoi = None
                    elif cuoi is None:
                        continue
                    elif x.get("isCompactSummary"):
                        cuoi["dai"] = len(_van((x.get("message") or {}).get("content")))
                    elif (x.get("attachment") or {}).get("hookName") == "SessionStart:compact":
                        a = x["attachment"]
                        giay = float(a.get("durationMs") or 0) / 1000
                        cuoi["hook"] = max(cuoi["hook"], giay)
                        if giay:
                            hook[str(a.get("command"))[:80]].append((giay, a.get("type") == "hook_cancelled"))
            so_phien += co
    dai = [x["dai"] for x in lan if x["dai"]]
    return {"so_lan": len(lan), "so_phien": so_phien,
            "cho": statistics.median([x["viet"] + x["hook"] for x in lan]) if lan else None,
            "viet": statistics.median([x["viet"] for x in lan]) if lan else None,
            "hook": statistics.median([x["hook"] for x in lan]) if lan else None,
            "dai": statistics.median(dai) if dai else None,
            "tong_gio": sum(x["viet"] + x["hook"] for x in lan) / 3600,
            "theo_hook": sorted(((ten, statistics.median([g for g, _ in v]), len(v), sum(h for _, h in v))
                                 for ten, v in hook.items()), key=lambda r: -r[1])}


def in_do(kq: dict, ngay: float) -> None:
    if not kq["so_lan"]:
        print(f"⚪ Không thấy lần nén nào trong {ngay:g} ngày — chưa đo được.")
        return
    print(f"NÉN PHIÊN {ngay:g} ngày gần nhất: {kq['so_lan']} lần ở {kq['so_phien']} phiên, chờ tổng cộng {kq['tong_gio']:.1f} giờ")
    print(f"  mỗi lần (trung vị): chờ {kq['cho']:.0f} giây = viết tóm tắt {kq['viet']:.0f} + hook {kq['hook']:.0f}; "
          f"bản tóm tắt {kq['dai'] or 0:.0f} ký tự")
    for ten, giay, n, huy in kq["theo_hook"][:5]:
        print(f"  hook «{ten}»: {giay:.1f} giây × {n} lần" + (f", {huy} lần bị huỷ vì quá giờ" if huy else ""))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Bàn giao khi nén phiên")
    nhom = ap.add_mutually_exclusive_group(required=True)
    nhom.add_argument("--truoc-nen", action="store_true", help="hook PreCompact: chép nguyên văn + in lời dặn cho bản tóm tắt")
    nhom.add_argument("--do", action="store_true", help="đo thời gian chờ của mỗi lần nén (chỉ đọc)")
    ap.add_argument("--ngay", type=float, default=10, help="số ngày gần nhất khi đo (mặc định 10)")
    a = ap.parse_args(argv)
    if a.do:
        in_do(do_nen(thu_muc_nhat_ky(), a.ngay), a.ngay)
        return 0
    try:
        du_lieu = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
    except (OSError, ValueError):
        du_lieu = {}
    print(truoc_nen(du_lieu if isinstance(du_lieu, dict) else {}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
