# -*- coding: utf-8 -*-
"""Công cụ gương agent phải XÉT CHIỀU mới cũ trước khi chép (26/12/2026). Ngoại tuyến, repo git tạm.

Sự cố: 9 agent vừa gộp ở repo y khoa, gốc chưa nhận gương; công cụ coi mọi tệp lệch là «gốc mới hơn» và dựng commit xoá nội dung
mới. Chốt: gốc mới hơn ⇒ chép; y khoa mới hơn / hai bên cùng đổi / hoàn nguyên ⇒ KHÔNG chép ở cả `--ap-dung` lẫn `--vao`, và hòm
việc không khuyên PR cặp. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(duong: Path, ten: str):
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


D = _nap(REPO / "tools" / "dong_bo_agent_y_khoa.py", "_dbay_chieu")
NHANH = D.NHANH_Y_KHOA
AG = ".claude/agents"


def _g(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def _repo(p: Path, cac_ban: list[dict[str, str]]) -> Path:
    """Mỗi phần tử của `cac_ban` là một commit nối tiếp."""
    p.mkdir(parents=True)
    _g(p, "init", "-q", "-b", "main")
    for k, v in (("user.email", "t@t.invalid"), ("user.name", "t"), ("core.hooksPath", "/dev/null"), ("core.autocrlf", "false")):
        _g(p, "config", k, v)
    for i, ban in enumerate(cac_ban):
        for ten, nd in ban.items():
            (p / ten).parent.mkdir(parents=True, exist_ok=True)
            (p / ten).write_text(nd, encoding="utf-8", newline="\n")
        _g(p, "add", "-A")
        _g(p, "commit", "-q", "--allow-empty", "-m", f"ban {i}")
    return p


# tên: (các bản ở gốc, các bản ở y khoa, loại mong đợi)
CA = {
    "goc-moi.md": (["0\n", "1\n"], ["0\n", "0\n"], "can_pr_cap"),
    "yk-moi.md": (["0\n", "0\n"], ["0\n", "1\n"], "can_guong_ve_goc"),
    "cung-doi.md": (["0\n", "G\n"], ["0\n", "Y\n"], "xem_tay"),
    "hoan-nguyen.md": (["1\n", "0\n"], ["0\n", "1\n"], "xem_tay"),
    "khop.md": (["1\n", "1\n"], ["1\n", "1\n"], "khop"),
}
PHU = {D.TEP_REGISTRY: "MINIMUM = 1\n", "scripts/regenerate_agent_manifest.py": "print('CHECK PASS')\n",
       D.TEP_MANIFEST: "path,sha\n"}


def _hai(tmp: Path) -> tuple[Path, Path]:
    goc = _repo(tmp / "goc", [{f"{AG}/{t}": c[0][i] for t, c in CA.items()} for i in (0, 1)])
    mea = _repo(tmp / "mea", [{**PHU, **{f"{AG}/{t}": c[1][i] for t, c in CA.items()}} for i in (0, 1)])
    _g(mea, "update-ref", f"refs/remotes/origin/{NHANH}", "HEAD")
    return goc, mea


def test_ma_blob_trung_git(tmp_path):
    p = _repo(tmp_path / "r", [{"a.md": "chữ có dấu\n"}])
    assert D.ma_blob((p / "a.md").read_bytes()) == _g(p, "rev-parse", "HEAD:a.md").strip()


def test_bao_cao_tach_du_chieu(tmp_path):
    goc, mea = _hai(tmp_path)
    ma, ds, dong = D.bao_cao(goc, mea, NHANH)
    assert ma == 1 and {x["ten"]: x["loai"] for x in ds} == {t: c[2] for t, c in CA.items()}
    assert any("gương VỀ GỐC: yk-moi.md" in x for x in dong)
    assert any("XEM TAY: cung-doi.md, hoan-nguyen.md" in x for x in dong)
    assert any("cần PR CẶP: goc-moi.md →" in x for x in dong)


def test_chi_con_y_khoa_moi_hon_van_la_con_viec(tmp_path):
    goc = _repo(tmp_path / "goc", [{f"{AG}/a.md": "0\n"}])
    mea = _repo(tmp_path / "mea", [{f"{AG}/a.md": "0\n"}, {f"{AG}/a.md": "1\n"}])
    _g(mea, "update-ref", f"refs/remotes/origin/{NHANH}", "HEAD")
    assert D.bao_cao(goc, mea, NHANH)[0] == 1, "lệch thì không được báo xanh"


def test_ap_dung_chi_giao_tep_goc_moi_hon(tmp_path, monkeypatch):
    goc, mea = _hai(tmp_path)
    da_goi = []
    monkeypatch.setattr(D, "REPO", goc)
    monkeypatch.setattr(D, "goc_y_khoa", lambda *_: mea)
    monkeypatch.setattr(D, "ap_dung", lambda repo, m, nhanh, ten, mo_pr: (da_goi.append(ten), (0, []))[1])
    assert D.main(["--ap-dung"]) == 0
    assert da_goi == [["goc-moi.md"]]


def test_vao_cay_khong_de_ban_y_khoa_moi_hon(tmp_path):
    goc, mea = _hai(tmp_path)
    ma, dong = D.dong_bo_vao_cay(goc, mea)
    assert ma == 1, dong
    assert (mea / AG / "goc-moi.md").read_text(encoding="utf-8") == "1\n"
    for t, nd in (("yk-moi.md", "1\n"), ("cung-doi.md", "Y\n"), ("hoan-nguyen.md", "1\n")):
        assert (mea / AG / t).read_text(encoding="utf-8") == nd, t
    assert any("KHÔNG chép" in x and "yk-moi.md" in x for x in dong)
    ma2, dong2 = D.dong_bo_vao_cay(goc, mea)
    assert ma2 == 1 and "không có agent nào chép được" in dong2[0]


def test_staged_nhac_khi_y_khoa_co_ban_goc_chua_nhan(tmp_path):
    goc, mea = _hai(tmp_path)
    (goc / AG / "yk-moi.md").write_text("G2\n", encoding="utf-8", newline="\n")
    _g(goc, "add", "-A")
    dong = D.canh_bao_staged(goc, mea, NHANH)
    assert len(dong) == 1 and "CHƯA TỪNG nhận (yk-moi.md)" in dong[0] and "--ap-dung" not in dong[0]


def test_ban_sinh_o_commit_gop_van_nam_trong_lich_su(tmp_path):
    """Bản hợp nhất chỉ xuất hiện ở commit gộp (gỡ xung đột) rồi lại bị đổi tiếp — vẫn phải nhận ra."""
    p = _repo(tmp_path / "r", [{f"{AG}/a.md": "0\n"}])
    _g(p, "checkout", "-q", "-b", "b")
    (p / AG / "a.md").write_text("B\n", encoding="utf-8", newline="\n")
    _g(p, "commit", "-qam", "b")
    _g(p, "checkout", "-q", "main")
    (p / AG / "a.md").write_text("M\n", encoding="utf-8", newline="\n")
    _g(p, "commit", "-qam", "m")
    subprocess.run(["git", "-C", str(p), "merge", "-q", "b"], capture_output=True)
    (p / AG / "a.md").write_text("GOP\n", encoding="utf-8", newline="\n")
    _g(p, "commit", "-qam", "gop")
    ls = D.blob_trong_lich_su(p, "HEAD", "a.md")
    assert {D.ma_blob(x) for x in (b"0\n", b"B\n", b"M\n", b"GOP\n")} <= ls


def test_hom_viec_khong_khuyen_pr_cap_khi_y_khoa_moi_hon(tmp_path):
    TD = _nap(REPO / "tools" / "tu_de_xuat_viec.py", "_td_chieu")
    g, m = tmp_path / "g", tmp_path / "m"
    for d in (g, m):
        d.mkdir()
        for t in ("goc.md", "yk.md", "mo.md"):
            (d / t).write_text(f"{d.name}\n", encoding="utf-8")
    chieu = {"goc.md": "goc_moi", "yk.md": "y_khoa_moi", "mo.md": "khong_ro"}
    ra = TD.giac_quan_agent_lech(g, m, doc_chieu=lambda t, *_: chieu[t])
    assert len(ra) == 3
    assert "1 lệch nội dung (goc.md)" in ra[0][1] and "--ap-dung" in ra[0][2]
    assert "VỀ GỐC" in ra[1][1] and "(yk.md)" in ra[1][1] and "--ap-dung" not in ra[1][2]
    assert "xem tay" in ra[2][1] and "(mo.md)" in ra[2][1] and "--ap-dung" not in ra[2][2]

    def hong(*_):
        raise OSError("git hỏng")
    assert "3 lệch nội dung" in TD.giac_quan_agent_lech(g, m, doc_chieu=hong)[0][1], "lỗi ⇒ không giấu lệch"


def test_hom_viec_noi_day_doc_chieu_that(tmp_path, monkeypatch):
    TD = _nap(REPO / "tools" / "tu_de_xuat_viec.py", "_td_chieu2")
    goc, mea = _hai(tmp_path)
    monkeypatch.setattr(TD, "REPO", goc)
    monkeypatch.setattr(TD, "_GOC_MEA", mea)
    assert TD._doc_agent_chieu("yk-moi.md", b"0\n", b"1\n") == "y_khoa_moi"
    assert TD._doc_agent_chieu("goc-moi.md", b"1\n", b"0\n") == "goc_moi"
    ma = (REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    assert ma.count("doc_pr_mo=_doc_agent_pr_mo, doc_chieu=_doc_agent_chieu)") == 2, "lượt chạy trước và lượt đọc cùng tham số"
