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


def test_tu_do_thu_muc_bo_nho_that_khong_nuot_loi_import(tmp_path, monkeypatch):
    """Vá 29/11/2026: không chỉ định thư mục ⇒ phải dò THẬT qua bộ dò cây chính + sync_memory.

    Bản đầu import tên không tồn tại trong `try/except Exception` ⇒ trên máy thật luôn ⚪ mà mọi test
    (đều đặt EBM_MEMORY_DIR) vẫn xanh. Ở đây đi đúng đường tự dò: dựng thư mục projects giả mang đúng
    tên Claude Code tính cho cây chính, rồi đòi `tim_thu_muc()` trả về đúng nó.
    """
    monkeypatch.delenv("EBM_MEMORY_DIR", raising=False)
    sys.path.insert(0, str(HERE))
    import dong_bo_skill_claude_codex as DB
    import sync_memory as SM
    goc = DB._resolve_repo_root(HERE)
    du_an = tmp_path / "projects"
    mem = du_an / SM.claude_project_slug(goc) / "memory"
    mem.mkdir(parents=True)
    (mem / "MEMORY.md").write_text("# Memory Index\n", encoding="utf-8")
    monkeypatch.setattr(SM, "PROJECTS", du_an)
    assert CM.tim_thu_muc() == mem
    (mem / "MEMORY.md").unlink()
    assert CM.tim_thu_muc() is None, "thiếu MEMORY.md ⇒ ⚪, không đoán"


def _mo_coi(d: Path) -> None:
    (d / "project-mo-coi-2026-08-01.md").write_text(
        "---\nname: project-mo-coi\ndescription: \"Việc cũ không ai trỏ tới — PR #5 đã gộp\"\nmetadata:\n  type: project\n---\nx\n",
        encoding="utf-8")
    (d / "reference-mo-coi.md").write_text("---\nname: ref-x\ndescription: Bảng DNS\ntype: reference\n---\n", encoding="utf-8")
    (d / "feedback-luat-mo-coi.md").write_text(
        "---\nname: luat-x\ndescription: Hỏi tự sát trước khi kê thuốc ngủ\nmetadata:\n  type: feedback\n---\n", encoding="utf-8")


def test_mo_coi_du_an_duoc_gom_tang_hai_luat_thi_bao_khong_gom(tmp_path, monkeypatch, capsys):
    """Vá 29/11/2026: 111/309 tệp thật mồ côi ⇒ phiên sau không bao giờ thấy. Dự án/tham chiếu ⇒ gom tầng 2
    (dòng từ frontmatter, chỉ nối thêm); luật làm việc ⇒ 🟠, KHÔNG tự gom (luật có thể đã bị thay)."""
    d = _bo_nho(tmp_path)
    monkeypatch.setenv("EBM_MEMORY_DIR", str(d))
    CM.main(["--nen", "--ap-dung"])          # dọn mục đã đóng của fixture trước — để mã 1 dưới đây CHỈ do mồ côi
    assert CM.main(["--kiem-nen", "--im-khi-on"]) == 0, "nền phải sạch, nếu không phép thử mồ côi bị che"
    _mo_coi(d)
    kq = CM.do(d)
    assert kq["mo_coi_gom"] == ["project-mo-coi-2026-08-01.md", "reference-mo-coi.md"]
    assert kq["mo_coi_luat"] == ["feedback-luat-mo-coi.md"]
    assert CM.main(["--kiem-nen", "--im-khi-on"]) == 1, "còn mồ côi gom được ⇒ tu_sua_chua phải ra tay"
    assert CM.main(["--nen"]) == 0 and "project-mo-coi" not in (d / "chi-muc-luu-tru-du-an-2026.md").read_text(
        encoding="utf-8"), "chạy khô không ghi"
    assert CM.main(["--nen", "--ap-dung"]) == 0
    luu = (d / "chi-muc-luu-tru-du-an-2026.md").read_text(encoding="utf-8")
    assert "- [project-mo-coi](project-mo-coi-2026-08-01.md) — Việc cũ không ai trỏ tới — PR #5 đã gộp" in luu
    assert "- [ref-x](reference-mo-coi.md) — Bảng DNS" in luu
    assert "feedback-luat-mo-coi.md" not in luu, "luật làm việc không được tự gom"
    assert list(d.glob("chi-muc-luu-tru-du-an-2026.md.bak-*")), "phải sao lưu tầng 2 trước khi ghi"
    kq2 = CM.do(d)
    assert kq2["mo_coi_gom"] == [] and kq2["mo_coi_luat"] == ["feedback-luat-mo-coi.md"]
    assert CM.main(["--kiem-nen", "--im-khi-on"]) == 0, "luật mồ côi không làm vòng tự sửa lặp vô hạn"
    capsys.readouterr()
    assert CM.main([]) == 1 and "🟠 1 luật làm việc mồ côi" in capsys.readouterr().out
    hv = _nap("hom_viec_mot_cua").dong_bo_nho()
    assert "🟠 1 luật làm việc mồ côi" in hv


def test_dong_tu_tep_mot_dong_cat_ranh_gioi_tu(tmp_path):
    p = tmp_path / "project-dai.md"
    p.write_text("---\nname: dai\ndescription: " + "chữ dài " * 60 + "\n---\n", encoding="utf-8")
    dong = CM.dong_tu_tep(p)
    assert "\n" not in dong and dong.endswith(" …") and len(dong) < 200
    q = tmp_path / "feedback_khong_fm.md"
    q.write_text("nội dung không frontmatter\n", encoding="utf-8")
    assert CM.dau_tep(q)["type"] == "feedback", "thiếu frontmatter ⇒ suy loại từ tiền tố tên tệp"


def test_ngoac_chua_dong_khong_nuot_lien_ket_dong_sau(tmp_path):
    """Vá 29/11/2026: mô tả bị cắt còn «(» chưa đóng từng nuốt liên kết của dòng sau (regex vượt dòng)."""
    d = _bo_nho(tmp_path)
    for t in ("project-a-2026-01-01.md", "project-b-2026-01-02.md"):
        (d / t).write_text("---\nname: x\n---\n", encoding="utf-8")
    (d / "chi-muc-luu-tru-du-an-2026.md").write_text(
        "---\nname: x\n---\n- [a](project-a-2026-01-01.md) — mô tả cắt (chưa đóng …\n"
        "- [b](project-b-2026-01-02.md) — dòng sau\n", encoding="utf-8")
    assert CM.do(d)["mo_coi"] == [], "cả hai tệp đều đã có dòng chỉ mục"


# ── 30/11/2026: chạm ngưỡng cảnh báo ⇒ tuổi dời mục ĐÃ ĐÓNG tự co 14 → 7 ngày ──────────────────────────────────────────
def test_tuoi_tu_dong_co_khi_cham_nguong():
    assert CM.tuoi_tu_dong(100, 5000) == CM.TUOI_MAC_DINH == 14
    assert CM.tuoi_tu_dong(100, CM.CANH_KY_TU) == CM.TUOI_KHI_DAY == 7
    assert CM.tuoi_tu_dong(CM.CANH_DONG, 100) == 7
    assert CM.TUOI_KHI_DAY < CM.TUOI_MAC_DINH


def test_chi_muc_day_thi_doi_muc_dong_7_ngay_nhung_khong_dong_muc_do_giu(tmp_path):
    d = _bo_nho(tmp_path)
    hom_nay = date(2026, 12, 6)                         # mục «Việc mới đã gộp» (28/11) nay 8 ngày tuổi
    kq = CM.do(d, hom_nay=hom_nay)
    assert kq["tuoi"] == 14 and "project-moi-2026-11-28.md" not in [m["tep"] for m in kq["can_doi"]], \
        "trong ngân sách ⇒ giữ đủ 14 ngày"
    (d / "MEMORY.md").write_text(CHI_MUC + "\n" + "x" * CM.CANH_KY_TU + "\n", encoding="utf-8")
    kq = CM.do(d, hom_nay=hom_nay)
    tep = [m["tep"] for m in kq["can_doi"]]
    assert kq["tuoi"] == 7 and "project-moi-2026-11-28.md" in tep, "chạm ngưỡng ⇒ mục ĐÃ ĐÓNG ≥ 7 ngày được dời"
    assert "project-dung-2026-09-01.md" not in tep and "project-do-2026-11-01.md" not in tep, \
        "luật GIỮ/DỞ không đổi khi tự co"
    assert [m["tep"] for m in CM.do(d, hom_nay=hom_nay, tuoi=14)["can_doi"]] == ["project-cu-2026-10-01.md"], \
        "--tuoi chỉ định thắng tự co"


def test_main_khong_tuoi_dung_tu_co_va_bao_dung_so_ngay(tmp_path, monkeypatch, capsys):
    d = _bo_nho(tmp_path)
    (d / "MEMORY.md").write_text(CHI_MUC + "\n" + "x" * CM.CANH_KY_TU + "\n", encoding="utf-8")
    monkeypatch.setenv("EBM_MEMORY_DIR", str(d))
    CM.main(["--kiem-nen"])
    assert "≥ 7 ngày" in capsys.readouterr().out
