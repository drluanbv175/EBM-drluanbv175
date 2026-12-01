# -*- coding: utf-8 -*-
"""Cảm biến lệch agent gốc ↔ y khoa nhận PR cặp ĐÃ MỞ (chờ gộp) — vá 29/11/2026.

Đo 29/11: PR y khoa #444 (bản cặp `dao-duc-dang-ky.md`) đã gộp, PR cặp gốc #518 đã mở và chỉ chờ bác sĩ gộp, mà bảng tự đề xuất
vẫn báo 🤖 «đồng bộ bằng PR CẶP» — làm theo là mở PR TRÙNG. Các ca dưới khoá: PR mở mang ĐÚNG nội dung bên kia ⇒ dòng 👤 «chờ
gộp»; PR mở mà nội dung khác ⇒ vẫn 🤖; không đọc được PR ⇒ hành vi cũ (không giấu lệch). Ngoại tuyến, không gọi gh/mạng.

Đổi 01/12/2026 (bác sĩ duyệt «Máy tự gộp PR hệ thống», NTD/TQ-12): PR cặp agent là PR HỆ THỐNG ⇒ dòng «chờ gộp» nay là 🤖
(máy gộp khi CI xanh, không xung đột), không còn 👤; phần «không mở PR cặp trùng» giữ nguyên."""
from __future__ import annotations

import ast
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("td_agent_lech_pr_cap", GOC / "tools" / "tu_de_xuat_viec.py")
TD = importlib.util.module_from_spec(_spec)
sys.modules["td_agent_lech_pr_cap"] = TD
_spec.loader.exec_module(TD)

CU = b"# agent\nban cu\n"
MOI = b"# agent\nban cu\n### muc moi\n"


def _dung(tmp: Path, goc: dict[str, bytes], mea: dict[str, bytes]) -> tuple[Path, Path]:
    g, m = tmp / "goc" / "agents", tmp / "mea" / "agents"
    g.mkdir(parents=True)
    m.mkdir(parents=True)
    for ten, nd in goc.items():
        (g / ten).write_bytes(nd)
    for ten, nd in mea.items():
        (m / ten).write_bytes(nd)
    return g, m


def _bieu(dong: tuple) -> str:
    return dong[3] if len(dong) > 3 else "🤖"


def test_pr_goc_mang_dung_ban_y_khoa_la_cho_gop(tmp_path):
    g, m = _dung(tmp_path, {"a.md": CU}, {"a.md": MOI})
    ra = TD.giac_quan_agent_lech(g, m, doc_origin=lambda _n: MOI, doc_pr_mo=lambda _n: [("gốc", 518, False, MOI)])
    assert len(ra) == 1, ra
    assert _bieu(ra[0]) == "🤖" and ra[0][0] == 3
    assert "máy gộp khi CI xanh" in ra[0][1] and "gh pr merge" in ra[0][2]
    assert "a.md ← gốc #518" in ra[0][1] and "không mở PR cặp trùng" in ra[0][1]
    assert "dong_bo_agent_y_khoa" not in ra[0][2]


def test_pr_y_khoa_mang_dung_ban_goc_la_cho_gop(tmp_path):
    g, m = _dung(tmp_path, {"a.md": MOI}, {"a.md": CU})
    ra = TD.giac_quan_agent_lech(g, m, doc_origin=lambda _n: CU, doc_pr_mo=lambda _n: [("y khoa", 301, True, MOI)])
    assert len(ra) == 1 and _bieu(ra[0]) == "🤖"
    assert "a.md ← y khoa #301 nháp" in ra[0][1]


def test_pr_mo_nhung_noi_dung_khac_van_la_lech_can_pr(tmp_path):
    g, m = _dung(tmp_path, {"a.md": CU}, {"a.md": MOI})
    ra = TD.giac_quan_agent_lech(g, m, doc_origin=lambda _n: MOI,
                                 doc_pr_mo=lambda _n: [("gốc", 518, False, b"ban khac\n"), ("y khoa", 9, False, MOI)])
    assert len(ra) == 1 and _bieu(ra[0]) == "🤖", "PR chạm tệp mà chưa đồng bộ (hoặc PR cùng phía) ⇒ vẫn là lệch cần PR cặp"
    assert "1 lệch nội dung (a.md)" in ra[0][1]


def test_khong_doc_duoc_pr_giu_hanh_vi_cu(tmp_path):
    g, m = _dung(tmp_path, {"a.md": CU}, {"a.md": MOI})
    assert "1 lệch nội dung" in TD.giac_quan_agent_lech(g, m, doc_origin=lambda _n: MOI, doc_pr_mo=lambda _n: None)[0][1]

    def hong(_n):
        raise OSError("gh hỏng")
    ra = TD.giac_quan_agent_lech(g, m, doc_origin=lambda _n: MOI, doc_pr_mo=hong)
    assert len(ra) == 1 and _bieu(ra[0]) == "🤖" and "1 lệch nội dung" in ra[0][1]
    assert _bieu(TD.giac_quan_agent_lech(g, m)[0]) == "🤖", "không truyền doc_pr_mo ⇒ hành vi cũ"


def test_keo_cay_xet_truoc_pr_va_hai_nhom_tach_dong(tmp_path):
    g, m = _dung(tmp_path, {"keo.md": MOI, "cho.md": CU, "pr.md": CU}, {"keo.md": CU, "cho.md": MOI, "pr.md": MOI})
    goi = []

    def pr_mo(n):
        goi.append(n)
        return [("gốc", 518, False, MOI)] if n == "cho.md" else []
    ra = TD.giac_quan_agent_lech(g, m, doc_origin={"keo.md": MOI}.get, doc_pr_mo=pr_mo)
    assert "keo.md" not in goi, "tệp chỉ cần kéo cây y khoa ⇒ không cần hỏi PR"
    # Ba dòng tách riêng; hai dòng ưu tiên 3 nay cùng 🤖 nên khoá theo NỘI DUNG, không theo (biểu tượng, ưu tiên).
    assert any(r[0] == 2 and _bieu(r) == "🤖" and "1 lệch nội dung (pr.md)" in r[1] for r in ra), ra
    assert any(r[0] == 3 and _bieu(r) == "🤖" and "chưa kéo (1: keo.md)" in r[1] for r in ra), ra
    assert any(r[0] == 3 and _bieu(r) == "🤖" and "cho.md ← gốc #518" in r[1] for r in ra), ra
    assert len(ra) == 3, ra


def test_pr_mo_cham_agent_doc_mot_lan_va_bat_loi(monkeypatch):
    monkeypatch.setattr(TD, "la_phien_cloud", lambda: False)
    TD._PR_MO_CACHE.clear()
    goi = []

    def chay(lenh):
        goi.append(lenh)
        return json.dumps([{"number": 518, "headRefName": "claude/x", "isDraft": False,
                            "files": [{"path": ".claude/agents/a.md"}, {"path": "tools/y.py"}]}])
    assert TD._pr_mo_cham_agent("o/r", chay=chay) == [(518, "claude/x", [".claude/agents/a.md", "tools/y.py"], False)]
    TD._pr_mo_cham_agent("o/r", chay=chay)
    assert len(goi) == 1 and "files" in goi[0][-1], "một repo chỉ gọi gh một lần mỗi lượt"
    TD._PR_MO_CACHE.clear()
    assert TD._pr_mo_cham_agent("o/r", chay=lambda _l: "không phải JSON") is None
    TD._PR_MO_CACHE.clear()
    monkeypatch.setattr(TD, "la_phien_cloud", lambda: True)
    assert TD._pr_mo_cham_agent("o/r", chay=chay) is None, "phiên Cloud ⇒ không biết, không phải «0 PR»"
    TD._PR_MO_CACHE.clear()


def test_doc_agent_pr_mo_chi_lay_pr_cham_dung_tep(monkeypatch, tmp_path):
    monkeypatch.setattr(TD, "REPO", tmp_path / "goc")
    monkeypatch.setattr(TD, "_GOC_MEA", tmp_path / "mea")
    (tmp_path / "goc").mkdir()
    (tmp_path / "mea").mkdir()
    monkeypatch.setattr(TD, "_owner_repo_tu_remote", lambda d: "o/goc" if d.name == "goc" else "o/mea")
    ban = {("o/goc", 518): [(518, "claude/cap", [".claude/agents/a.md"], False), (7, "claude/khac", ["tools/z.py"], False)],
           ("o/mea", 0): [(44, "claude/yk", [".claude/agents/a.md"], True)]}
    monkeypatch.setattr(TD, "_pr_mo_cham_agent",
                        lambda orr, chay=None: ban[("o/goc", 518)] if orr == "o/goc" else ban[("o/mea", 0)])
    hoi = []

    def run(lenh, **_k):
        hoi.append(lenh[-1])
        return subprocess.CompletedProcess(lenh, 0, stdout=b"ND-" + lenh[-1].encode(), stderr=b"")
    monkeypatch.setattr(TD.subprocess, "run", run)
    ra = TD._doc_agent_pr_mo("a.md", chay=lambda _l: "[]")
    assert [(n, s, d) for n, s, d, _ in ra] == [("gốc", 518, False), ("y khoa", 44, True)]
    assert hoi == ["repos/o/goc/contents/.claude/agents/a.md?ref=claude/cap",
                   "repos/o/mea/contents/.claude/agents/a.md?ref=claude/yk"], "PR không chạm tệp ⇒ không đọc nội dung"
    monkeypatch.setattr(TD, "_pr_mo_cham_agent", lambda orr, chay=None: None)
    assert TD._doc_agent_pr_mo("a.md") is None, "một repo không đọc được PR ⇒ None (không biết)"


def test_main_noi_doc_pr_mo_va_dung_bieu_tuong_thu_tu():
    """Dòng THI HÀNH trong main: gọi cảm biến với doc_pr_mo=_doc_agent_pr_mo và lấy biểu tượng ở phần tử thứ tư."""
    cay = ast.parse((GOC / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8"))
    goi = [n for n in ast.walk(cay) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "giac_quan_agent_lech"]
    assert len(goi) == 1
    kw = {k.arg: ast.unparse(k.value) for k in goi[0].keywords}
    assert kw.get("doc_pr_mo") == "_doc_agent_pr_mo" and kw.get("doc_origin") == "_doc_agent_origin_y_khoa"
    vong = [n for n in ast.walk(cay) if isinstance(n, ast.For) and n.iter is goi[0]]
    assert vong, "lời gọi phải là vòng lặp của main"
    than = ast.unparse(vong[0])
    assert "dong_lech[3] if len(dong_lech) > 3 else '🤖'" in than
