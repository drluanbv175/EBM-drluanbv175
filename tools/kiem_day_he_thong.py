#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TÍNH NĂNG MỚI PHẢI ĐƯỢC DẠY (26/12/2026 — bác sĩ: «Giải quyết cho trọn vẹn và tự động cho tôi»).

VÌ SAO: skill và agent chỉ dùng được thứ mà tài liệu của chúng nhắc tới. Thêm công cụ, cờ lệnh hay trường dữ liệu mà quên dạy thì với dây chuyền
hằng ngày nó không tồn tại (BH39, BH41). Hai chốt cũ kiểm theo danh sách viết tay nên thứ MỚI không bao giờ tự vào diện kiểm: đo 26/12/2026 có 17
trong 278 công cụ của repo gốc không tài liệu nào nhắc và không gì gọi.

KIỂM GÌ (tự liệt kê từ mã đang có, không danh sách viết tay):
  1. Công cụ `tools/*.py`: phải được nhắc ở nơi dạy (agent, luật tầng 2, CLAUDE.md, skill, lệnh, tác vụ lịch), hoặc do hook, CI, nút bấm gọi, hoặc
     được một công cụ như thế gọi tiếp.
  2. Script trong từng skill: được chính skill đó (hoặc nơi dạy chung) nhắc, hoặc được script như thế gọi.
  3. Cờ lệnh và trường dữ liệu của dây chuyền chứng cứ (`SKILL_CHINH`): cờ đổi cách cổng phán, trường thiếu thì cổng chặn ⇒ phải có trong nơi dạy.
  4. Tiêu chí cổng G0–G10 của repo y khoa: phải có trong agent, luật hoặc skill. Không thấy repo y khoa ⇒ ⚪ không đo được, không phải đạt.
Công cụ của repo y khoa đã có sổ riêng bắt buộc đủ mục (`config/phan_cong_cong_cu.json`), không kiểm lại ở đây.

THIẾU THÌ SỬA THẾ NÀO: viết một câu ở đúng nơi dạy: dùng khi nào, lệnh nào. Công cụ không còn dùng thì cũng nói rõ «không dùng, thay bằng …».
Không có danh sách miễn trừ.

Dùng:  python3 tools/kiem_day_he_thong.py [--im-khi-on]
Mã thoát: 0 đủ · 1 còn thứ chưa được dạy · 2 không đo được (không phải kho git). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
SKILL_CHINH = "sync/skills/cap-nhat-chung-cu-y-khoa"
CONG_CHUNG_CU = f"{SKILL_CHINH}/tools/verify_dashboard.py"
# Khoá trong câu trả lời của PubMed, Europe PMC, Crossref và của công cụ khác mà cổng đọc — không phải trường của bảng chứng cứ. Khoá mới gặp chưa
# có ở đây ⇒ chốt đỏ, người thêm phải nói rõ nó là loại nào.
KHOA_TRA_LOI = frozenset("pubYear firstPublicationDate issues resultList pubType elocationid esearchresult idlist pmcid pubdate pubTypeList message "
                         "uncertain idtype".split())
MAU_NOI_DAY = re.compile(r"(?:\.claude/(?:agents|rules)/|sync/(?:skills|scheduled-tasks|commands-vi)/).*\.md$|CLAUDE\.md$")
MAU_NOI_GOI = re.compile(r"\.githooks/|\.github/workflows/|\.claude/hooks/|\.claude/settings|sync/hooks-sessionstart\.json$|.*\.(?:command|cmd|ps1|sh)$")
MAU_TIEU_CHI = re.compile(r"[\"'](G\d{1,2}-(?:AUTO|HUMAN)-\d{2})[\"']")
_TU = re.compile(r"[A-Za-z0-9_]+")


def liet_ke(repo: Path) -> list[str] | None:
    try:
        r = subprocess.run(["git", "-C", str(repo), "ls-files", "-z"], capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return [x for x in r.stdout.decode("utf-8", "surrogateescape").split("\0") if x] if r.returncode == 0 else None


def doc(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def tu(vb: str) -> set[str]:
    return set(_TU.findall(vb))


def _la_ma(t: str) -> bool:
    return t.endswith(".py") and not Path(t).name.startswith("test_") and Path(t).name not in ("__init__.py", "conftest.py")


def chua_toi_duoc(ma: dict[str, set[str]], goc: set[str]) -> list[str]:
    """Tệp mã không được `goc` nhắc tên và không được tệp đã-tới-được nào nhắc tên (lan truyền tới khi hết đổi)."""
    dat = {t for t in ma if Path(t).stem in goc}
    moi = set(dat)
    while moi:
        nhac = set().union(*(ma[t] for t in moi))
        moi = {t for t in ma if t not in dat and Path(t).stem in nhac}
        dat |= moi
    return sorted(set(ma) - dat)


def co_lenh(vb: str) -> set[str]:
    return set(re.findall(r"add_argument\(\s*[\"'](--[a-z0-9-]+)", vb))


def truong_du_lieu(vb: str) -> set[str]:
    """Mọi khoá chuỗi mà cổng đọc bằng `.get("x")` hoặc `["x"]`."""
    ra = set()
    for n in ast.walk(ast.parse(vb)):
        k = None
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args:
            k = n.args[0]
        elif isinstance(n, ast.Subscript):
            k = n.slice
        if isinstance(k, ast.Constant) and isinstance(k.value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9]{2,}", k.value):
            ra.add(k.value)
    return ra - KHOA_TRA_LOI


def goc_y_khoa(repo: Path) -> Path | None:
    sp = importlib.util.spec_from_file_location("_kdht_dbay", Path(__file__).resolve().parent / "dong_bo_agent_y_khoa.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    p = m.goc_y_khoa(repo)
    return p if p is not None and (p / "tools" / "hoi_dong_cong.py").is_file() else None


def kiem(repo: Path = REPO, mea: Path | None = None) -> dict | None:
    """{nhóm: [thứ chưa được dạy]}; khoá `khong_do` nêu phần không đo được. None khi không phải kho git."""
    ds = liet_ke(repo)
    if ds is None:
        return None
    day = {t: doc(repo / t) for t in ds if MAU_NOI_DAY.match(t)}
    chu_day = "\n".join(day.values())
    chung = tu("\n".join(v for t, v in day.items() if not t.startswith("sync/skills/")))
    ma_skill = {t: tu(doc(repo / t)) for t in ds if t.startswith("sync/skills/") and _la_ma(t)}
    goi = set().union(*(tu(doc(repo / t)) for t in ds if MAU_NOI_GOI.match(t)), set())
    cong_cu = {t: tu(doc(repo / t)) for t in ds if re.fullmatch(r"tools/[^/]+\.py", t) and _la_ma(t)}
    ra: dict = {"cong_cu": chua_toi_duoc(cong_cu, tu(chu_day) | goi | set().union(*ma_skill.values(), set())), "script_skill": [], "khong_do": []}
    for s in sorted({t.split("/")[2] for t in ma_skill}):
        dau = f"sync/skills/{s}/"
        ra["script_skill"] += chua_toi_duoc({t: v for t, v in ma_skill.items() if t.startswith(dau)},
                                            chung | tu("\n".join(v for t, v in day.items() if t.startswith(dau))))
    ra["co_lenh"] = sorted(f"{Path(t).name} {c}" for t in ma_skill if t.startswith(SKILL_CHINH + "/")
                           for c in co_lenh(doc(repo / t)) if not re.search(re.escape(c) + r"(?![a-z0-9-])", chu_day))
    cong = doc(repo / CONG_CHUNG_CU)
    ra["truong"] = sorted(truong_du_lieu(cong) - tu(chu_day)) if cong else []
    if not cong:
        ra["khong_do"].append("cổng chứng cứ (không thấy verify_dashboard.py)")
    if mea is None:
        ra["tieu_chi"] = []
        ra["khong_do"].append("tiêu chí cổng G0–G10 (không thấy repo y khoa)")
    else:
        # Mã kết thúc bằng 99 là mã giả của phép diễn tập, không phải tiêu chí thật.
        tc = set().union(*(set(MAU_TIEU_CHI.findall(doc(p))) for p in (mea / "tools").glob("*.py") if _la_ma(p.name)), set())
        ra["tieu_chi"] = sorted(t for t in tc if t not in chu_day and not t.endswith("-99"))
    return ra


NHAN = {"cong_cu": "công cụ không tài liệu nào dạy, không gì gọi", "script_skill": "script của skill mà skill đó không nhắc",
        "co_lenh": "cờ lệnh của dây chuyền chứng cứ chưa được dạy", "truong": "trường dữ liệu cổng đòi mà chưa được dạy",
        "tieu_chi": "tiêu chí cổng G chưa agent hay skill nào nhắc"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Công cụ, cờ lệnh, trường dữ liệu, tiêu chí cổng: có mà chưa ai được dạy")
    ap.add_argument("--im-khi-on", action="store_true", help="chỉ nói khi có việc")
    a = ap.parse_args(argv)
    kq = kiem(REPO, goc_y_khoa(REPO))
    if kq is None:
        print("⚪ không đọc được kho git — không đo được")
        return 2
    thieu = {k: v for k, v in kq.items() if k in NHAN and v}
    for k, v in thieu.items():
        print(f"🔴 {len(v)} {NHAN[k]}: {', '.join(v[:12])}{'…' if len(v) > 12 else ''}")
    if thieu:
        print("   Sửa: viết ở đúng nơi dạy (agent, .claude/rules/, SKILL.md) dùng khi nào và lệnh nào; hết dùng thì ghi rõ thay bằng gì.")
        return 1
    if not a.im_khi_on:
        print("🟢 Mọi công cụ, script, cờ lệnh và trường dữ liệu đều đã được dạy" + (f"; ⚪ chưa đo: {'; '.join(kq['khong_do'])}" if kq["khong_do"] else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
