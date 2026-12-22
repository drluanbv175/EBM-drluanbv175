#!/usr/bin/env python3
"""thu_muc_claude.py — MỘT nguồn trả lời «Claude Code trên máy này đang dùng thư mục cấu hình nào».

VÌ SAO CÓ (22/12/2026). Từ 16:42 ngày 20/12/2026 máy Mac chạy Claude Code với `CLAUDE_CONFIG_DIR=~/.claude-sach`, còn
hơn 30 chỗ trong tools/ vẫn ghi cứng `~/.claude`. Hệ quả đo được: mỗi phiên mở ra báo «0 plugin, 0 skill · 5 plugin BIẾN
MẤT» (đọc kho cũ đã tạm tắt), skill của repo nối vào nơi không ai đọc nên phiên chạy bản CŨ hơn của tài khoản, và phép
đếm sử dụng bỏ sót mọi phiên từ 20/12. Cùng họ lỗi BH74/BH86: đo đúng nhưng đo nhầm chỗ.

HỢP ĐỒNG
  thu_muc_cau_hinh(home) → thư mục ĐANG DÙNG:
      1. `CLAUDE_CONFIG_DIR` nếu là thư mục có thật NẰM TRONG `home` (bài kiểm đặt HOME giả thì không được đọc nhầm
         cấu hình thật của máy);
      2. không có biến (launchd, tác vụ nền): `~/.claude*` nào có cả `projects/` lẫn `sessions/` và `sessions/` mới nhất;
      3. còn lại: `~/.claude`.
  cac_thu_muc(home)      → [đang dùng, rồi `~/.claude` nếu khác và còn đó] — cho việc phải nhìn cả hai (nhật ký phiên).
  chua_cai_plugin_rieng  → cấu hình mới chưa cài plugin riêng nào (một dòng nhắc, không phải mỗi plugin một báo động).
  plugin_tai_khoan(goc)  → plugin app tự tải từ TÀI KHOẢN về `plugins/synced/` {tên: thư mục bản mới nhất}.

KHÔNG dùng cho dữ liệu của RIÊNG hệ này: khoá một lượt `~/.claude/ebm-khoa`, bộ nhớ dự án `~/.claude/projects/*/memory`,
mốc `~/.claude/ebm-sync-memory-base` ở nguyên chỗ cũ vì nhiều công cụ hẹn nhau ở đó, không phụ thuộc cấu hình của app.
Thuần thư viện chuẩn; chạy trên cả Mac lẫn Windows.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

BIEN = "CLAUDE_CONFIG_DIR"
MAC_DINH = ".claude"
_RE_DOI = re.compile(r"^(?P<ten>.+?)(?:~g(?P<doi>\d+))?$")


def _trong(con: Path, cha: Path) -> bool:
    try:
        con.resolve().relative_to(cha.resolve())
        return True
    except (OSError, ValueError):
        return False


def _moi_dung(p: Path) -> float:
    """Lúc `sessions/` đổi lần cuối; 0 nếu thư mục này chưa từng là cấu hình của Claude Code."""
    try:
        return (p / "sessions").stat().st_mtime if (p / "projects").is_dir() else 0.0
    except OSError:
        return 0.0


def thu_muc_cau_hinh(home: Path | None = None) -> Path:
    """Thư mục cấu hình Claude Code đang dùng trên máy này."""
    home = Path(home) if home is not None else Path.home()
    bien = os.environ.get(BIEN, "").strip()
    if bien:
        p = Path(bien).expanduser()
        if p.is_dir() and _trong(p, home):
            return p
    mac_dinh = home / MAC_DINH
    ung_vien = [p for p in (home.glob(MAC_DINH + "*") if home.is_dir() else ()) if _moi_dung(p)]
    return max(ung_vien, key=lambda p: (_moi_dung(p), p == mac_dinh), default=mac_dinh)


def cac_thu_muc(home: Path | None = None) -> list[Path]:
    """Thư mục đang dùng, kèm `~/.claude` cũ nếu khác và còn trên đĩa."""
    home = Path(home) if home is not None else Path.home()
    dang = thu_muc_cau_hinh(home)
    cu = home / MAC_DINH
    return [dang] + ([cu] if cu.is_dir() and cu.resolve() != dang.resolve() else [])


def chua_cai_plugin_rieng(home: Path | None = None) -> bool:
    """Máy đã đổi sang thư mục cấu hình MỚI mà ở đó chưa cài plugin riêng nào — khác với «plugin biến mất khỏi kho»."""
    home = Path(home) if home is not None else Path.home()
    dang = thu_muc_cau_hinh(home)
    return dang.resolve() != (home / MAC_DINH).resolve() and not (dang / "plugins/installed_plugins.json").is_file()


def plugin_tai_khoan(goc: Path) -> dict[str, Path]:
    """Plugin của tài khoản trong `<goc>/plugins/synced/<uuid>_<uuid>/`; `ten~g5` là đời 5 của `ten`, lấy đời cao nhất."""
    moi: dict[str, tuple[int, Path]] = {}
    for p in sorted((goc / "plugins" / "synced").glob("*/*")):
        if not p.is_dir() or p.name.startswith("."):
            continue
        m = _RE_DOI.match(p.name)
        ten, doi = m["ten"], int(m["doi"] or 0)
        if ten not in moi or doi > moi[ten][0]:
            moi[ten] = (doi, p)
    return {k: v[1] for k, v in sorted(moi.items())}
