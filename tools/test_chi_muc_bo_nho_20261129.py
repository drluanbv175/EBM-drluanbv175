#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy 29/11/2026 — `chi_muc_bo_nho.py` (chỉ mục bộ nhớ hai tầng) + dòng 🧠 của hòm việc.

Bác sĩ: «…không bị quên giữa các phiên». Kiểm: phân loại tất định (lời dặn đứng KHÔNG BAO GIỜ bị dời), dời nguyên văn
không mất dòng, bản sao lưu không đè nhau khi ghi hai lần cùng giây, mục chưa đủ tuổi không dời, vắng bộ nhớ ⇒ ⚪ mã 2
(không phải ổn), và hòm việc vẫn chạy khi bộ nhớ hỏng. Không mạng; bộ nhớ giả trong tmp_path.
"""
from __future__ import annotations

import importlib.util
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def _nap(ten: str):
    spec = importlib.util.spec_from_file_location(ten, HERE / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CM = _nap("chi_muc_bo_nho")

CHI_MUC = """# Memory Index

## Dự án (mới nhất trước)
- [Việc mới đã gộp](project-moi-2026-11-28.md) — PR #9 ĐÃ GỘP
- [Việc dở](project-do-2026-11-01.md) — PR #8 chờ gộp
- [Quyết định đứng](project-dung-2026-09-01.md) — ĐÃ GỘP; đừng đề xuất lại
- [Việc cũ đã gộp](project-cu-2026-10-01.md) — PR #7 ĐÃ GỘP
- [Việc cũ không rõ](project-khong-ro-2026-09-15.md) — 193 thẻ
- [Không ngày](project-khong-ngay.md) — ĐÓNG

## Feedback & cách làm việc
- [Luật A](feedback-a.md) — ĐÃ GỘP nhưng là feedback, không xét
"""


def _bo_nho(tmp_path: Path) -> Path:
    d = tmp_path / "memory"
    d.mkdir()
    (d / "MEMORY.md").write_text(CHI_MUC, encoding="utf-8")
    (d / "chi-muc-luu-tru-du-an-2026.md").write_text("---\nname: x\n---\n", encoding="utf-8")
    return d


def test_phan_loai_tat_dinh():
    assert CM.phan_loai("PR #1 ĐÃ GỘP") == "dong"
    assert CM.phan_loai("PR #1 ĐÃ GỘP; ⚠️ #2 còn") == "do"
    assert CM.phan_loai("ĐÃ GỘP; đừng đề xuất lại") == "giu"
    assert CM.phan_loai("cấm prune") == "giu"
    assert CM.phan_loai("ECC KHÔNG cài; tăng token") == "giu"
    assert CM.phan_loai("BANIN treo") == "do"
    assert CM.phan_loai("193 thẻ") == "khong_ro"


def test_chi_doi_muc_dong_du_tuoi_va_khong_mat_dong(tmp_path):
    d = _bo_nho(tmp_path)
    kq = CM.do(d, hom_nay=date(2026, 11, 29))
    assert [m["tep"] for m in kq["can_doi"]] == ["project-cu-2026-10-01.md"], \
        "chỉ mục ĐÓNG đủ 14 ngày; mục mới, mục giữ, mục không ngày, feedback đều ở lại"
    assert [m["tep"] for m in kq["viec_do"]] == ["project-do-2026-11-01.md"]
    assert CM.doi_sang_luu_tru(d, kq["can_doi"], "thử", ap_dung=False) == 1
    assert "project-cu-2026-10-01.md" in (d / "MEMORY.md").read_text(encoding="utf-8"), "chạy khô không ghi"
    CM.doi_sang_luu_tru(d, kq["can_doi"], "thử", ap_dung=True)
    chi = (d / "MEMORY.md").read_text(encoding="utf-8")
    luu = (d / "chi-muc-luu-tru-du-an-2026.md").read_text(encoding="utf-8")
    assert "project-cu-2026-10-01.md" not in chi
    assert "- [Việc cũ đã gộp](project-cu-2026-10-01.md) — PR #7 ĐÃ GỘP" in luu, "dời NGUYÊN VĂN"
    assert "đừng đề xuất lại" in chi and "project-khong-ngay.md" in chi and "feedback-a.md" in chi
    assert len(chi.splitlines()) == len(CHI_MUC.splitlines()) - 1


def test_sao_luu_khong_de_nhau_cung_giay(tmp_path):
    d = _bo_nho(tmp_path)
    muc = CM.doc_muc((d / "MEMORY.md").read_text(encoding="utf-8"))
    CM.doi_sang_luu_tru(d, [m for m in muc if m["tep"] == "project-cu-2026-10-01.md"], "lần 1", True)
    muc = CM.doc_muc((d / "MEMORY.md").read_text(encoding="utf-8"))
    CM.doi_sang_luu_tru(d, [m for m in muc if m["tep"] == "project-khong-ro-2026-09-15.md"], "lần 2", True)
    bak = sorted(p.name for p in d.glob("MEMORY.md.bak-*"))
    assert len(bak) == 2, f"hai lần ghi phải có hai bản sao lưu, có {bak}"
    goc = [p for p in d.glob("MEMORY.md.bak-*") if "project-cu-2026-10-01.md" in p.read_text(encoding="utf-8")]
    assert goc, "bản sao lưu của lần 1 (còn dòng gốc) bị đè"


def test_vang_bo_nho_la_chua_do_duoc(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("EBM_MEMORY_DIR", str(tmp_path / "khong-co"))
    assert CM.main([]) == 2 and "⚪" in capsys.readouterr().out


def test_kiem_nen_ma_1_khi_co_muc_can_doi(tmp_path, monkeypatch):
    d = _bo_nho(tmp_path)
    monkeypatch.setenv("EBM_MEMORY_DIR", str(d))
    assert CM.main(["--kiem-nen", "--im-khi-on"]) == 1
    assert CM.main(["--nen", "--ap-dung"]) == 0
    assert CM.main(["--kiem-nen", "--im-khi-on"]) == 0


def test_hom_viec_co_dong_bo_nho_va_khong_chet_khi_hong(tmp_path, monkeypatch):
    d = _bo_nho(tmp_path)
    monkeypatch.setenv("EBM_MEMORY_DIR", str(d))
    hv = _nap("hom_viec_mot_cua")
    dong = hv.dong_bo_nho()
    assert dong and "1 việc dở theo bộ nhớ" in dong and "Việc dở" in dong
    (d / "MEMORY.md").write_bytes(b"\xff\xfe\x00 hong")
    assert hv.dong_bo_nho() is None or "⚪" in hv.dong_bo_nho()


def test_tu_sua_chua_co_muc_chi_muc_bo_nho():
    s = (HERE / "tu_sua_chua.py").read_text(encoding="utf-8")
    assert '"tools/chi_muc_bo_nho.py", "--kiem-nen", "--im-khi-on"' in s
    assert '"tools/chi_muc_bo_nho.py", "--nen", "--ap-dung"], False)' in s
