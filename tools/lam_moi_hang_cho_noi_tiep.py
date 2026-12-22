#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LÀM MỚI HÀNG CHỜ BẢN NỐI TIẾP (22/12/2026) — đo tệp hàng chờ còn khớp sổ vòng khoảng trống không, cũ thì lập lại ở nền.

VÌ SAO CÓ. `state/hang-cho-ban-noi-tiep.json` chỉ được tác vụ tháng ghi, còn sổ vòng tính lại mỗi lượt dựng vault. Loạt bản nối tiếp
17–18/12/2026 làm danh sách đổi thành 25 phiếu mà tệp ngày 16/12 vẫn ghi 1 phiếu, của một bản đã bị thay; không ai báo.
Tách khỏi `hang_cho_ban_noi_tiep.py` vì công cụ đó cam kết không mạng, không tiến trình con (có chốt kiểm).

  python3 tools/lam_moi_hang_cho_noi_tiep.py --kiem        # < 1 giây, chỉ đọc hai tệp state/; mã 1 = lạc hậu
  python3 tools/lam_moi_hang_cho_noi_tiep.py --phong-nen   # cũ ⇒ phóng `hang_cho_ban_noi_tiep.py --ghi` ở nền (~26 giây)

KHÔNG chạy agent, KHÔNG mạng, KHÔNG token; trần và quyết định của bác sĩ do công cụ lập hàng chờ giữ. Tắt chung bằng cờ
`EBM_HANG_CHO_NOI_TIEP=tat`. Mã thoát: 0 còn khớp / chưa có sổ để so / đã phóng · 1 (`--kiem`) lạc hậu.
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
TEP_KHOA = Path.home() / ".claude" / "ebm-khoa" / "hang-cho-noi-tiep.khoa"   # ngoài OneDrive
HAN_KHOA_GIAY = 600   # một lượt --ghi đo 22/12/2026: 26 giây


def _nap(ten: str):
    spec = importlib.util.spec_from_file_location("_lmhc_" + ten, TOOLS / (ten + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def lac_hau(goc: Path) -> str:
    """Lý do hàng chờ đã cũ so với sổ vòng, "" khi còn khớp/không so được. Luật ở `vong_khoang_trong.hang_cho_lac_hau`; có tệp ứng viên
    và sổ vòng mà CHƯA có hàng chờ cũng là việc lập."""
    V = _nap("vong_khoang_trong")
    st = Path(goc) / "state"
    so = V.doc_so(st / V.TEN_TEP)
    if so is None:
        return ""
    if not (st / V.TEN_TEP_NOI_TIEP).exists():
        return "chưa lập hàng chờ" if (st / V.TEN_TEP_UNG_VIEN).exists() else ""
    return V.hang_cho_lac_hau(so, V.doc_json(st / V.TEN_TEP_NOI_TIEP))


def phong_nen(goc: Path, spawner=None) -> bool:
    """Phóng một lượt `--ghi` ở nền (tách phiên, không chờ); lượt trước còn trong hạn khoá ⇒ không phóng chồng."""
    try:
        if time.time() - TEP_KHOA.stat().st_mtime < HAN_KHOA_GIAY:
            return False
    except OSError:
        pass
    try:
        TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
        TEP_KHOA.write_text(str(os.getpid()), encoding="utf-8")
    except OSError:
        return False
    lenh = [sys.executable, str(TOOLS / "hang_cho_ban_noi_tiep.py"), "--ghi", "--goc", str(goc)]
    if spawner is not None:
        spawner(lenh)
        return True
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(TOOLS.parent)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen(lenh, **kw)
    except OSError:
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đo hàng chờ bản nối tiếp còn khớp sổ vòng không; cũ thì lập lại ở nền")
    ap.add_argument("--goc", default=None, help="thư mục chứa state/ (mặc định như hang_cho_ban_noi_tiep)")
    ap.add_argument("--kiem", action="store_true", help="chỉ đo (mặc định); mã 1 = lạc hậu")
    ap.add_argument("--phong-nen", action="store_true", help="cũ ⇒ phóng lượt lập lại ở nền")
    a = ap.parse_args(argv)
    H = _nap("hang_cho_ban_noi_tiep")
    if H.co_tat():
        print("⚪ Hàng chờ bản nối tiếp ĐÃ TẮT bằng %s." % H.CO)
        return 0
    goc = Path(a.goc).expanduser().resolve() if a.goc else H._tim()._x().goc_du_lieu(None)
    ly = lac_hau(goc)
    if not ly:
        print("✓ Hàng chờ bản nối tiếp không lạc hậu so với sổ vòng khoảng trống (hoặc chưa có sổ để so).")
        return 0
    print("🟠 Hàng chờ bản nối tiếp đã CŨ: %s" % ly)
    if a.phong_nen:
        print("→ đã phóng lượt lập lại ở nền" if phong_nen(goc) else "→ lượt nền khác đang chạy, không phóng chồng")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
