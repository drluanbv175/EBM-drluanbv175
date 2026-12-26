# -*- coding: utf-8 -*-
"""Skill tự động trọn vòng (26/12/2026): dò chuẩn mới · tự gộp PR của công cụ · dựng bản lưu lên tài khoản. Ngoại tuyến."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


C = _nap("_tv_cnstc", "cap_nhat_skill_theo_chuan.py")
D = _nap("_tv_dcm", "do_chuan_moi.py")
G = _nap("_tv_dgsk", "dong_goi_skill_tai_khoan.py")
CHUP = {"chuan": [{"phien_ban": "CONSORT 2025 (BMJ)"}, {"phien_ban": "CONSORT-AI 2020"}, {"phien_ban": "Geneva 2016"}]}


# ── dò chuẩn mới ─────────────────────────────────────────────────────────────
def test_ho_chuan_that_du_cac_ho_chinh():
    ho = D.ho_chuan(json.loads((REPO / "sync/chuan-skill.json").read_text(encoding="utf-8")))
    assert {"CONSORT", "SPIRIT", "PRISMA", "STARD", "TRIPOD+AI", "CHEERS", "CONSORT-AI"} <= set(ho) and "Geneva" not in ho


@pytest.mark.parametrize("ho,tieu_de,mong", [
    ("CONSORT", "CONSORT 2030 statement: updated guideline", 2030),
    ("CONSORT", "CONSORT-AI 2030 extension", None),
    ("CONSORT", "CONSORT 2025 statement: a guideline", None),
    ("CONSORT", "miniCONSORT 2030 checklist", None),
    ("CONSORT", "AI-CONSORT 2030 checklist", None),
    ("CONSORT", "The CONSORT 2030 cohort of patients", None),
    ("CONSORT-AI", "CONSORT-AI 2030 guideline", 2030),
])
def test_loc_tieu_de(ho, tieu_de, mong):
    assert D.loc(ho, 2025, tieu_de) == mong


def test_do_neu_ung_vien_va_ho_hong():
    def goi(duong, ts):
        if "CONSORT-AI" in ts.get("term", ""):
            raise OSError("mạng")
        if duong.startswith("esearch"):
            return {"esearchresult": {"idlist": ["9", "8"]}}
        return {"result": {"9": {"title": "Commentary on CONSORT 2030 guideline"}, "8": {"title": "CONSORT 2030 statement"}}}
    ung, hong = D.do(CHUP, goi=goi, nghi=0)
    assert [u["pmid"] for u in ung] == ["9", "8"] and hong == ["CONSORT-AI"]
    assert [u["pmid"] for u in D.con_hieu_luc({"ung_vien": ung}, CHUP)] == ["8"], "một dòng mỗi họ, lấy bài gốc"
    assert D.con_hieu_luc({"ung_vien": ung}, {"chuan": [{"phien_ban": "CONSORT 2030"}]}) == [], "sổ đã ghi thì tự hết"


def test_loi_ncbi_khong_bi_doc_thanh_khong_co_gi():
    assert D.do(CHUP, goi=lambda *_: {"esearchresult": {"ERROR": "x", "idlist": []}}, nghi=0)[1] == ["CONSORT", "CONSORT-AI"]


def test_han_do():
    luc = dt.datetime(2026, 12, 26)
    d = {"luc": "2026-12-23T00:00:00", "hong": []}
    assert not D.qua_han(d, luc) and D.qua_han(d | {"hong": ["X"]}, luc) and D.qua_han(d | {"luc": "2026-12-19T00:00:00"}, luc)
    assert D.qua_han(None)


def test_hom_viec_chuan_moi(tmp_path):
    T = _nap("_tv_td", "tu_de_xuat_viec.py")
    chet = T._GIAC_QUAN_CHET
    tep, truoc = tmp_path / "kq.json", len(chet)
    assert T.giac_quan_chuan_moi(REPO, tep) == [] and len(chet) == truoc + 1, "chưa dò ⇒ ⚪, không im"
    u = {"ho": "CONSORT", "dang_giu": 2025, "moi": 2030, "pmid": "8", "tieu_de": "x"}
    ghi = {"luc": dt.datetime.now().isoformat(timespec="seconds"), "ung_vien": [u], "hong": []}
    tep.write_text(json.dumps(ghi), encoding="utf-8")
    (viec,) = T.giac_quan_chuan_moi(REPO, tep)
    assert viec[1] == "🤖" and "CONSORT 2030" in viec[2] and "PMID 8" in viec[2]
    tep.write_text(json.dumps(ghi | {"ung_vien": []}), encoding="utf-8")
    assert T.giac_quan_chuan_moi(REPO, tep) == [] and len(chet) == truoc + 1
    ma = (REPO / "tools/tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines()
    assert any(d.strip() == "de_xuat += giac_quan_chuan_moi()" for d in ma)


# ── tự gộp ───────────────────────────────────────────────────────────────────
TOT = {"number": 5, "headRefName": C.NHANH_PR + "abc", "headRefOid": "f" * 40, "isCrossRepository": False, "mergeable": "MERGEABLE",
       "mergeStateStatus": "CLEAN", "files": [{"path": "sync/chuan-skill.json"}], "statusCheckRollup": [{"conclusion": "SUCCESS"}]}
DUOC = {"sync/chuan-skill.json"}


def test_du_dieu_kien_thi_gop():
    assert C.ly_do_chua_gop(TOT, DUOC, False) is None


@pytest.mark.parametrize("doi,cu", [
    ({"headRefName": "fix/khac"}, False), ({"isCrossRepository": True}, False), ({"isCrossRepository": None}, False),
    ({"files": [{"path": "sync/chuan-skill.json"}, {"path": "tools/x.py"}]}, False), ({"files": []}, False),
    ({"mergeStateStatus": "BLOCKED"}, False), ({"mergeable": "CONFLICTING"}, False), ({"statusCheckRollup": []}, False),
    ({"statusCheckRollup": [{"conclusion": "SUCCESS"}, {"conclusion": "FAILURE"}]}, False), ({}, True),
])
def test_thieu_mot_dieu_kien_thi_giu(doi, cu):
    assert C.ly_do_chua_gop(TOT | doi, DUOC, cu)


def _chay(ds, goi):
    def chay(lenh, **_):
        goi.append(lenh)
        ra = json.dumps(ds) if lenh[2] == "list" else ""
        return subprocess.CompletedProcess(lenh, 0 if ds is not None else 1, ra, "")
    return chay


def test_gop_pr_chi_gop_dung_pr_dung_commit(monkeypatch):
    monkeypatch.setattr(C, "kiem", lambda *_: {"cu": []})
    goi = []
    ma, dong = C.gop_pr(REPO, None, chay=_chay([TOT, TOT | {"number": 6, "headRefName": "fix/khac"},
                                                TOT | {"number": 7, "mergeStateStatus": "BLOCKED"}], goi))
    assert [x for x in goi if x[2] == "merge"] == [["gh", "pr", "merge", "5", "--squash", "--match-head-commit", "f" * 40]]
    assert ma == 1 and "giữ PR 7" in dong and "PR 6" not in dong
    assert C.gop_pr(REPO, None, chay=_chay(None, []))[0] == 3 and C.gop_pr(REPO, None, chay=_chay([], []))[0] == 0


def test_co_pr_cho_het_sau_khi_dong(tmp_path):
    tep = tmp_path / "k.json"
    assert not C.pr_cho_gop(tep)
    tep.write_text(json.dumps({"dau_ra": "✓ đã mở PR: https://x"}), encoding="utf-8")
    assert C.pr_cho_gop(tep)
    C.danh_dau_da_dong(tep)
    assert not C.pr_cho_gop(tep)


def test_da_noi_vao_tu_sua_chua():
    T = _nap("_tv_tsc", "tu_sua_chua.py")
    lenh = [(m[1][1:], m[2][1:] if m[2] else None) for bien in vars(T).values() if isinstance(bien, (list, tuple))
            for m in bien if isinstance(m, tuple) and len(m) >= 3 and isinstance(m[1], list)]
    assert (["tools/cap_nhat_skill_theo_chuan.py", "--co-pr-cho"],
            ["tools/cap_nhat_skill_theo_chuan.py", "--gop", "--phong-nen"]) in lenh
    assert (["tools/do_chuan_moi.py", "--kiem-han"], ["tools/do_chuan_moi.py", "--phong-nen"]) in lenh


# ── lưu lên tài khoản ────────────────────────────────────────────────────────
def _sk(goc: Path, ten: str, vb: str) -> None:
    (goc / ten).mkdir(parents=True, exist_ok=True)
    (goc / ten / "SKILL.md").write_text(vb, encoding="utf-8", newline="\n")


THAN = "Hướng dẫn dùng chung cho mọi bản. " * 30


def _bo(tmp_path):
    tk, hub = tmp_path / "tk", tmp_path / "hub"
    _sk(tk, "vo", f'---\nname: vo\ndescription: "Mô tả một"\n---\n\n{THAN}\n')
    _sk(hub, "vo", f"---\nname: vo\ndescription: >\n  Mô tả\n  một\n---\n{THAN}\n")
    _sk(tk, "cu", f"---\nname: cu\ndescription: Mô tả\n---\n{THAN}\nBản cũ\n")
    _sk(hub, "cu", f"---\nname: cu\ndescription: {'Mô tả rất dài. ' * 50}\n---\n{THAN}\nBản mới\n")
    _sk(hub, "moi", f"---\nname: moi\ndescription: Mô tả\n---\n{THAN}\n")
    return tk, hub


def test_khac_vo_la_da_moi_khac_than_mo_ta_la_cu(tmp_path):
    tk, hub = _bo(tmp_path)
    tt = {m["ten"]: m["trang_thai"] for m in G.danh_gia(hub, tk)}
    assert tt == {"vo": "da_moi", "cu": "cap_nhat", "moi": "moi"}
    dau = "---\nname: a\ndescription: {}\nversion: {}\n---\n{}"
    goc = dau.format("x", "1", "t").encode()
    assert G.cung_noi_dung(goc, goc.replace(b"\n", b"\r\n"))
    for khac in (("y", "1", "t"), ("x", "2", "t"), ("x", "1", "u")):
        assert not G.cung_noi_dung(goc, dau.format(*khac).encode()), khac


def test_dung_thu_muc_luu_chi_skill_cu_dung_khuon(tmp_path):
    tk, hub = _bo(tmp_path)
    dich = tmp_path / "luu"
    _sk(dich, "cu", "rác lượt trước")
    ds = G.dung_thu_muc_luu(G.danh_gia(hub, tk), dich, dt.date(2026, 12, 26))
    assert [d.name for d in ds] == ["cu"], "không tự đưa skill chưa từng lên"
    pj = json.loads((dich / "cu/.claude-plugin/plugin.json").read_text(encoding="utf-8"))
    assert pj["name"] == "cu" and pj["version"] == "2026.12.26" and len(pj["description"]) <= 500
    assert (dich / "cu/skills/cu/SKILL.md").read_bytes() == (hub / "cu/SKILL.md").read_bytes()
    assert not (dich / "cu/SKILL.md").exists()


def test_da_luu_chi_ghi_dung_skill(tmp_path):
    ra = tmp_path / "ra"
    ra.mkdir()
    (ra / G.SO_LUOT).write_text(json.dumps({"zip": {"a.zip": "1", "b.zip": "2"}}), encoding="utf-8")
    assert G.main(["--ra", str(ra), "--da-luu", "a"]) == 0
    assert {k: set(v) for k, v in G.doc_so_da_tai(ra).items()} == {"a.zip": {"1"}}
    assert G.main(["--ra", str(ra), "--da-luu", "khong-co"]) == 3 and set(G.doc_so_da_tai(ra)) == {"a.zip"}
