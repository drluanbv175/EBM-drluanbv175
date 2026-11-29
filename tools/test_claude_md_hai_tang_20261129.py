#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy 29/11/2026 — CLAUDE.md HAI TẦNG (bác sĩ: «Làm tất cả vấn đề đảm bảo sử dụng token hiệu quả…»).

Tầng 1 CLAUDE.md (nạp mọi lượt) ≤ 34.000 ký tự; tầng 2 `.claude/rules/*.md` nạp theo `paths:`. Kiểm:
  (1) tài liệu đang track qua chốt `check_tang_hai` và ngân sách;
  (2) tệp tầng 2 mồ côi / con trỏ gãy / thiếu `paths:` ⇒ FAIL đúng chỗ;
  (3) chốt doctrine tác vụ lịch đọc cả tầng 2 (luật dời sang đó không lọt chốt);
  (4) bất biến an toàn vẫn ở tầng 1 (không bị dời đi): gradeLevel, rút bài, EndNote, CAPTCHA, cổng G, khoá riêng.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_spec = importlib.util.spec_from_file_location("vccra_hai_tang", HERE / "verify_claude_code_repo_alignment.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)
CLAUDE = (HERE.parent / "CLAUDE.md").read_text(encoding="utf-8")


def test_tai_lieu_dang_track_qua_chot():
    kq = V.check_tang_hai()
    assert kq["status"] == "PASS", kq.get("errors")
    assert kq["so_tep"] >= 3
    assert V.check_claude_md_budget()["status"] == "PASS"


def _du(tmp_path: Path, claude: str, rules: dict[str, str]) -> tuple[Path, Path]:
    c = tmp_path / "CLAUDE.md"
    c.write_text(claude, encoding="utf-8")
    d = tmp_path / "rules"
    d.mkdir()
    for ten, nd in rules.items():
        (d / ten).write_text(nd, encoding="utf-8")
    return c, d


FM = '---\npaths:\n  - "x/**"\n---\n# luật\n'


def test_dung_thi_pass(tmp_path):
    c, d = _du(tmp_path, "## 6 → tầng 2 `a.md`\n", {"a.md": FM})
    assert V.check_tang_hai(c, d)["status"] == "PASS"


def test_tep_mo_coi_thi_fail(tmp_path):
    c, d = _du(tmp_path, "## 6 → tầng 2 `a.md`\n", {"a.md": FM, "b.md": FM})
    kq = V.check_tang_hai(c, d)
    assert kq["status"] == "FAIL" and any("b.md" in e and "mồ côi" in e for e in kq["errors"])


def test_con_tro_gay_thi_fail(tmp_path):
    c, d = _du(tmp_path, "## 6 → tầng 2 `a.md` · `khong-co.md`\n", {"a.md": FM})
    kq = V.check_tang_hai(c, d)
    assert kq["status"] == "FAIL" and any("khong-co.md" in e and "CLAUDE.md:1" in e for e in kq["errors"])


def test_thieu_paths_thi_fail(tmp_path):
    c, d = _du(tmp_path, "## 6 → tầng 2 `a.md`\n", {"a.md": "# luật không frontmatter\n"})
    kq = V.check_tang_hai(c, d)
    assert kq["status"] == "FAIL" and any("paths:" in e for e in kq["errors"])


def test_doctrine_tac_vu_lich_doc_ca_tang_hai(monkeypatch, tmp_path):
    d = tmp_path / "rules"
    d.mkdir()
    (d / "a.md").write_text(FM + "Chạy tác vụ lịch `khong-ton-tai-zz` mỗi tuần.\n", encoding="utf-8")
    monkeypatch.setattr(V, "THU_MUC_TANG_HAI", d)
    kq = V.check_tac_vu_lich_trong_doctrine()
    assert kq["status"] == "FAIL" and any(".claude/rules/a.md" in e and "khong-ton-tai-zz" in e
                                          for e in kq["errors"])


def test_bat_bien_an_toan_van_o_tang_mot():
    for cum in ("KHÔNG BAO GIỜ nâng `gradeLevel`", "TUYỆT ĐỐI không ghi «chưa bị rút»", "`delete record`",
                "`close document`", "không giải CAPTCHA", "Cổng G THẬT duy nhất", "approval_ledger.seal.json",
                "CHỈ BÁC SĨ TỰ BẤM", "NGUYÊN TẮC TỔNG NGHIÊN CỨU", "Không sổ nợ", "Không quên giữa các phiên",
                "Cần bác sĩ kiểm chứng", "dong-bo-may-cloud.md", "chung-cu-chi-tiet.md", "nghien-cuu-chi-tiet.md"):
        assert cum in CLAUDE, f"tầng 1 mất bất biến «{cum}»"
