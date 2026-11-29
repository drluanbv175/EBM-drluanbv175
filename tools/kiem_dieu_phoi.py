#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐIỀU PHỐI AGENT — tham chiếu có phân giải được, agent có ai gọi, skill có nguồn không?

VÌ SAO CÓ (15/08/2026)
======================
Rà tầng điều phối lần đầu (14–15/08) cho ba bài học:

  1. **Phép dò ngây thơ tạo BÁO ĐỘNG GIẢ.** Bản đo đầu tiên dò tên `kebab-case` trong
     doctrine rồi so với danh sách AGENT — ra 6 "tham chiếu hỏng". Kiểm lại: 4 là SKILL
     trong `sync/skills/`, 1 là skill có nguồn ở thư mục khác
     (`skill-nghien-cuu-y-khoa-v5.2/`), 1 là skill chỉ có ở runtime. Tên agent và tên
     skill sống chung một mặt chữ (backtick) nhưng thuộc HAI SỔ ĐĂNG KÝ khác nhau —
     phân giải phải tra CẢ HAI, cộng runtime.
  2. **Phát hiện thật:** skill `nghien-cuu-ebm-tong-hop` (44K, 8 file) chạy ở runtime mà
     KHÔNG có nguồn ở đâu trong cây OneDrive — app dọn runtime (đã xảy ra nhiều lần) là
     mất trắng, và `dong_bo_skill.py` không hề biết nó tồn tại. Đã cứu về `sync/skills/`.
  3. Đồ thị điều phối hiện LÀNH: `dieu-phoi-lam-sang` gọi 23 agent, `dieu-phoi-nghien-cuu`
     gọi 31, không agent nào mồ côi. Chốt này giữ cho nó tiếp tục lành — thêm agent mới
     mà quên nối nhạc trưởng, hoặc đổi tên skill mà doctrine còn trỏ tên cũ, là chốt đỏ.

BA PHÉP KIỂM
============
  ① Tham chiếu backtick dạng tên-agent/skill phải PHÂN GIẢI được (agent ∪ skill nguồn ∪
    skill runtime). Chỉ báo tên KHÔNG phân giải được mà RẤT GIỐNG một tên thật (nghi đổi
    tên/gõ nhầm) — cố ý hẹp để không báo động giả trên từ vựng thường.
  ② Mỗi agent (trừ file hạ tầng `_*` và README) phải được ÍT NHẤT một file khác nhắc tới
    — agent không ai gọi là agent không tồn tại với dây chuyền (cùng lý BH41).
  ③ Mỗi skill ở RUNTIME phải có NGUỒN trong cây dự án — bắt đúng lớp lỗi vừa cứu.

Mã thoát: 0 = cả ba sạch · 1 = có việc cần xử lý.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
AG = REPO / ".claude" / "agents"

# ── HAI DANH SÁCH KHAI BÁO TƯỜNG MINH (đo 15/08/2026) — tránh báo động giả ──────
# Bản đầu của chốt này báo 22 skill "mất trắng khi app dọn runtime" — kiểm lại thì
# 20 là skill DỰNG SẴN của Anthropic (docx, pdf, pptx…), không phải của bác sĩ và
# không cần nguồn cục bộ; chỉ 2 là skill thật cần cứu. Khai báo thay vì suy đoán
# (BH28): skill lạ mới xuất hiện ở runtime mà không nguồn → vẫn ĐỎ, đúng như cần.
SKILL_DUNG_SAN = {
    "algorithmic-art", "brand-guidelines", "canvas-design", "consolidate-memory",
    "doc-coauthoring", "docs", "docx", "explain-usage", "google-workspace", "import-memory",
    "internal-comms", "learn", "mcp-builder", "morning", "pdf", "pptx", "schedule", "setup-claude",
    "setup-cowork", "skill-creator", "slack-gif-creator", "theme-factory",
    "web-artifacts-builder", "xlsx",
}
# "docs" thêm 17/09/2026 (BH44 tái phát lần 2) — kiểm trực tiếp file SKILL.md tại runtime:
# frontmatter tự khai "Everything about docs is served by the docs connector — follow its
# instructions" — đây là skill hạ tầng CỦA ANTHROPIC (tích hợp docs connector, cùng họ với
# "consolidate-memory"/"morning"/"schedule" đã có sẵn trong danh sách này), không phải nội
# dung bác sĩ tự viết. "Cứu" bằng `cp -R` vào sync/skills/ sẽ trộn mã nguồn của Anthropic
# vào cây skill riêng của bác sĩ — sai hướng xử lý, đúng bài học đã ghi cho "setup-claude".
# "setup-claude" thêm 09/09/2026 (BH44 tái phát) — kiểm trực tiếp runtime: cả
# "setup-claude" LẪN "setup-cowork" cùng tồn tại song song, description GIỐNG
# HỆT nhau nguyên văn ("Guided setup — install role-matched plugins, connect
# your tools, try a skill.") ⇒ đây là skill dựng sẵn KẾ NHIỆM/anh em của
# setup-cowork trong một đợt đổi tên sản phẩm, KHÔNG phải nội dung bác sĩ tự
# viết cần cứu về sync/skills/. Không xoá "setup-cowork" — vẫn còn tồn tại
# thật ở runtime, xoá khỏi allowlist sẽ tạo báo động giả ngược lại.
# "docs" thêm 20/09/2026 (BH44 tái phát) — kiểm trực tiếp runtime: thư mục do app Claude
# thả vào ngày 17/09/2026, SKILL.md chỉ có ~1 KB tiếng Anh và tự khai "Everything about docs is
# served by the docs connector" (skill mỏng trỏ sang connector Claude Docs), KHÔNG phải nội dung
# bác sĩ tự viết cần cứu về sync/skills/. Cùng loại với setup-claude/setup-cowork ở trên.
# "google-workspace" thêm 27/09/2026 (BH44 tái phát lần 4) — kiểm trực tiếp runtime: thư mục do
# app Claude thả vào lúc 09:08 ngày 27/09, SKILL.md tiếng Anh tự khai "Read this before the first
# Google Drive, Docs, Sheets or Slides connector call" — skill hướng dẫn connector Google của
# Anthropic, cùng họ với "docs". Công cụ gợi ý `cp -R` vào sync/skills/ là SAI hướng: không cứu.
# Tên chỉ còn trong GHI CHÚ LỊCH SỬ về routine đã RETIRE / taskId đã đính chính —
# doctrine tự ghi rõ chúng "không tồn tại" (xem _BAN-DO-KET-NOI.md dòng 104,
# _LO-TRINH-HA-TANG.md dòng 22). Không phải điều phối hỏng; xoá chúng khỏi ghi chú
# sẽ mất dấu vết vì sao đã retire.
TEN_LICH_SU = {"antifacts-weekly-update", "giam-sat-chung-cu-noi-chung",
               "tu-kiem-dong-bo-agent"}
# Skill bác sĩ ĐÃ GỠ có chủ ý khỏi sync/skills/ mà bản ở runtime Cowork vẫn còn — bản đó đến từ bộ skill TÀI KHOẢN
# claude.ai (app chép lại nếu xoá trên máy), chỉ bác sĩ gỡ được (claude.ai → Settings → Skills). Báo việc 👤, KHÔNG báo
# «mất nguồn»: «cứu» bằng cp -R là làm NGƯỢC quyết định gỡ. 24/10/2026: BH44 đỏ sau #236 vì đúng ca này. Hết ở runtime
# ⇒ xoá dòng.
SKILL_DA_GO_CHO_TAI_KHOAN = {
    "dieu-phoi-aipoch": "24/10/2026 — bác sĩ quyết gỡ plugin aipoch (#236)",
}


_TEP_PY = re.compile(r"([\w./-]+\.py)\b")


def trang_thai_lenh_con(token: str, dong: str, goc: Path = REPO) -> str:
    """«co» · «khong» · «khong_kiem_duoc» — token có phải lệnh con của một công cụ `.py` nhắc CÙNG DÒNG không.

    «co»: một công cụ cùng dòng đọc được và khai token thành chuỗi NGUYÊN VĂN (lệnh con argparse).
    «khong»: dòng không nhắc công cụ nào, hoặc có công cụ đọc được mà không khai token.
    «khong_kiem_duoc»: dòng có nhắc công cụ nhưng KHÔNG công cụ nào đọc được (bản sao trần — CI giám sát tuần chỉ
    checkout repo gốc, `medical-ebm-automation/tools/…` vắng). 29/11/2026: trạng thái này từng bị gộp vào «khong»
    ⇒ `chan-doan-lm` vẫn 🔴 trên CI dù cây đầy đủ 🟢 — giám sát tuần sẽ đỏ mỗi thứ Hai, che lỗi thật. Theo BH82:
    «không kiểm được» là ⚪ có khai báo, không phải ✗ giả."""
    co_cong_cu = doc_duoc = False
    for duong in _TEP_PY.findall(dong):
        co_cong_cu = True
        for ung in (goc / duong, goc / "medical-ebm-automation" / duong):
            try:
                if ung.is_file():
                    nd = ung.read_text(encoding="utf-8", errors="replace")
                    doc_duoc = True
                    if f'"{token}"' in nd or f"'{token}'" in nd:
                        return "co"
            except OSError:
                continue
    return "khong_kiem_duoc" if co_cong_cu and not doc_duoc else "khong"


def la_lenh_con_cua_cong_cu(token: str, dong: str, goc: Path = REPO) -> bool:
    """Token nằm cùng dòng với một công cụ `.py` mà công cụ ấy khai token thành chuỗi NGUYÊN VĂN (lệnh con argparse)
    ⇒ là lệnh con, KHÔNG phải tham chiếu agent/skill.

    29/11/2026: `chan-doan-lm` (lệnh con của `bieu_do_hoi_quy.py`, nhắc trong phan-tich-thong-ke.md) bị nghi «gõ nhầm»
    chỉ vì trùng 10 ký tự đầu với agent `chan-doan-xac-suat` ⇒ BH44 đỏ GIẢ. Kiểm bằng chính mã nguồn công cụ, không
    bằng danh sách tay; công cụ không đọc được (bản sao trần) ⇒ False — `main()` xếp ca đó vào ⚪ «không kiểm được»
    qua `trang_thai_lenh_con`, không xếp vào 🔴."""
    return trang_thai_lenh_con(token, dong, goc) == "co"


def phan_loai_runtime(rt: set[str], nguon: set[str]) -> tuple[list[str], list[str]]:
    """(skill runtime KHÔNG có nguồn — 🔴, skill đã gỡ có chủ ý còn ở runtime chờ bác sĩ gỡ khỏi tài khoản — 👤)."""
    da_go = set(SKILL_DA_GO_CHO_TAI_KHOAN) - nguon
    return sorted(rt - nguon - SKILL_DUNG_SAN - da_go), sorted(rt & da_go)


def _skill_nguon() -> set[str]:
    """Tên mọi skill CÓ NGUỒN trong cây dự án (thư mục chứa SKILL.md, quét nông)."""
    ra: set[str] = set()
    for goc in (REPO / "sync" / "skills", REPO / "Scheduled"):
        if goc.is_dir():
            ra |= {p.parent.name for p in goc.glob("*/SKILL.md")}
    # skill có nguồn ở thư mục riêng ngoài sync/skills (quét một tầng thư mục gốc)
    for p in REPO.glob("skill-*/*/SKILL.md"):
        ra.add(p.parent.name)
    return ra


def _skill_runtime() -> tuple[Path | None, set[str]]:
    goc = Path.home() / "Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin"
    for p in sorted(goc.glob("*/*/skills")) if goc.is_dir() else []:
        # Bỏ qua thư mục `.bak-*` — đó là SAO LƯU do dong_bo_skill.py tạo trước khi ghi
        # đè (cơ chế phục hồi có chủ ý), không phải skill cần nguồn. Bản đầu của chốt
        # này đếm chúng là "skill mất nguồn" ngay lượt chạy sau một lần --ap-dung —
        # tức chốt tự báo động về dấu vết của chính quy trình đồng bộ. Chúng nằm ngoài
        # phạm vi ①②③; dọn định kỳ là việc riêng, không phải lỗi điều phối.
        return p, {x.parent.name for x in p.glob("*/SKILL.md")
                   if ".bak-" not in x.parent.name}
    return None, set()


def main() -> int:
    ap = argparse.ArgumentParser(description="Kiểm điều phối agent + phân giải tham chiếu")
    ap.add_argument("--im-khi-on", action="store_true", help="im lặng khi sạch (hook)")
    a = ap.parse_args()

    agent = {p.stem for p in AG.glob("*.md") if not p.name.startswith("_") and p.stem != "README"}
    nguon = _skill_nguon()
    rt_path, rt = _skill_runtime()
    phan_giai = agent | nguon | rt

    # ① tham chiếu nghi hỏng — không phân giải được mà giống một tên thật
    nghi_hong: dict[str, list[str]] = {}
    khong_kiem_duoc: dict[str, list[str]] = {}   # ⚪ mọi lần nhắc cạnh công cụ VẮNG trên bản sao này (BH82)
    duoc_goi: set[str] = set()
    for p in sorted(AG.glob("*.md")):
        s = p.read_text(encoding="utf-8", errors="replace")
        for m in set(re.findall(r"`([a-z][a-z0-9-]{3,44})`", s)):
            if m in phan_giai:
                if m in agent and m != p.stem:
                    duoc_goi.add(m)
                continue
            if "-" not in m or m.startswith(("--", "tools", "run-")) or "." in m:
                continue
            if m in TEN_LICH_SU:
                continue
            # chỉ nghi khi giống RẤT DÀI một tên thật — dấu hiệu đổi tên/gõ nhầm
            if any(t[:10] == m[:10] for t in phan_giai if len(t) >= 10 and len(m) >= 10):
                # mọi lần nhắc đều là lệnh con của công cụ cùng dòng ⇒ không phải tham chiếu (một lần đứng riêng vẫn nghi)
                dong_chua = [d for d in s.splitlines() if f"`{m}`" in d]
                tt = {trang_thai_lenh_con(m, d, REPO) for d in dong_chua}
                if dong_chua and tt == {"co"}:
                    continue
                if dong_chua and "khong" not in tt:
                    # có lần nhắc cạnh công cụ VẮNG (bản sao trần), không lần nào bị bác ⇒ ⚪, không phải 🔴 giả
                    khong_kiem_duoc.setdefault(m, []).append(p.name)
                    continue
                nghi_hong.setdefault(m, []).append(p.name)

    # ② agent không ai gọi
    mo_coi = sorted(agent - duoc_goi)

    # ③ skill runtime không nguồn
    khong_nguon, cho_tai_khoan = phan_loai_runtime(rt, nguon)

    sach = not nghi_hong and not mo_coi and not khong_nguon
    if a.im_khi_on and sach:
        return 0

    print("=" * 70)
    print("  ĐIỀU PHỐI AGENT — tham chiếu · phủ điều phối · nguồn skill")
    print("=" * 70)
    print(f"  {len(agent)} agent · {len(nguon)} skill nguồn · {len(rt)} skill runtime"
          + ("" if rt_path else " (KHÔNG thấy runtime — chưa kiểm được ③)"))

    if nghi_hong:
        print(f"\n🔴 ① {len(nghi_hong)} tham chiếu KHÔNG phân giải được (nghi đổi tên/gõ nhầm):")
        for t, fs in sorted(nghi_hong.items()):
            print(f"   `{t}` ← {', '.join(fs[:4])}")
    else:
        print("  ✓ ① mọi tham chiếu agent/skill đều phân giải được")
    if khong_kiem_duoc:
        print(f"  ⚪ ① {len(khong_kiem_duoc)} tham chiếu KHÔNG KIỂM ĐƯỢC trên bản sao này — công cụ nhắc cùng dòng vắng "
              "(bản sao trần); cây đầy đủ mới phân xử được:")
        for t, fs in sorted(khong_kiem_duoc.items()):
            print(f"   `{t}` ← {', '.join(fs[:4])}")

    if mo_coi:
        print(f"\n🔴 ② {len(mo_coi)} agent KHÔNG file nào gọi tới — với dây chuyền là không tồn tại:")
        for t in mo_coi:
            print(f"   · {t}")
    else:
        print(f"  ✓ ② {len(agent)} agent đều có đường điều phối tới")

    if khong_nguon:
        print(f"\n🔴 ③ {len(khong_nguon)} skill runtime KHÔNG CÓ NGUỒN — app dọn runtime là mất trắng,")
        print("     và dong_bo_skill.py không biết chúng tồn tại:")
        for t in khong_nguon:
            print(f"   · {t}   → cứu: cp -R \"<runtime>/{t}\" sync/skills/")
        # 4 lần báo giả (09/09 · 17/09 · 20/09 · 27/09) đều là skill DỰNG SẴN app vừa thả vào.
        print("     ⚠ Trước khi cứu: đọc SKILL.md của nó. Skill dựng sẵn của Anthropic (app vừa thả vào,")
        print("       mô tả tiếng Anh, thường trỏ sang connector) thì KHÔNG chép — khai vào SKILL_DUNG_SAN.")
    elif rt_path:
        print(f"  ✓ ③ {len(rt)} skill runtime đều có nguồn")
    if cho_tai_khoan:
        print(f"  👤 {len(cho_tai_khoan)} skill đã gỡ có chủ ý còn ở runtime (đến từ skill TÀI KHOẢN claude.ai) — bác sĩ"
              " xoá trong claude.ai → Settings → Skills:")
        for t in cho_tai_khoan:
            print(f"   · {t} ({SKILL_DA_GO_CHO_TAI_KHOAN[t]})")

    print("-" * 70)
    print("🟢 Điều phối sạch." if sach else "🔴 Có việc cần xử lý — xem trên.")
    print("   Chốt kiểm CẤU TRÚC điều phối, không kiểm nội dung doctrine. Cần bác sĩ kiểm chứng.")
    return 0 if sach else 1


if __name__ == "__main__":
    raise SystemExit(main())
