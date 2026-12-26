# -*- coding: utf-8 -*-
"""Gương agent hai chiều tự động (26/12/2026). Ngoại tuyến: repo git tạm, `gh` giả.

Khoá: y khoa mới hơn ⇒ PR về gốc chép đúng byte; gốc mới hơn ⇒ PR sang y khoa; không rõ chiều, tệp vừa đổi, tệp đã nằm trong PR mở ⇒ KHÔNG chép;
chỉ gộp PR của chính công cụ khi CI xanh và nội dung còn trùng repo nguồn; lượt cùng trạng thái không phóng lại dày. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location("_gatd_test", TOOLS / "guong_agent_tu_dong.py")
G = importlib.util.module_from_spec(sp)
sys.modules["_gatd_test"] = G
sp.loader.exec_module(G)
AG, NHANH = G.D.THU_MUC_AGENT, G.D.NHANH_Y_KHOA
THAT = subprocess.run


def _g(p: Path, *a: str) -> str:
    return THAT(["git", "-C", str(p), *a], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def _ghi(p: Path, tep: dict[str, str], loi: str) -> None:
    for t, nd in tep.items():
        (p / t).parent.mkdir(parents=True, exist_ok=True)
        (p / t).write_text(nd, encoding="utf-8", newline="\n")
    _g(p, "add", "-A")
    _g(p, "commit", "-q", "-m", loi)


def _repo(goc: Path, ten: str, nhanh: str, ban: list[dict[str, str]]) -> Path:
    """Repo làm việc + origin (bare) thật trên đĩa; commit lùi 1 ngày để không bị coi là «vừa đổi»."""
    p = goc / ten
    p.mkdir(parents=True)
    _g(p, "init", "-q", "-b", nhanh)
    for k, v in (("user.email", "t@t.invalid"), ("user.name", "t"), ("core.hooksPath", "/dev/null"), ("core.autocrlf", "false")):
        _g(p, "config", k, v)
    for i, b in enumerate(ban):
        _ghi(p, b, f"ban {i}")
    bare = goc / f"{ten}.git"
    THAT(["git", "clone", "-q", "--bare", str(p), str(bare)], check=True, capture_output=True)
    _g(p, "remote", "add", "origin", str(bare))
    _g(p, "fetch", "-q", "origin")
    return p


CA = {"yk-moi.md": (["0\n", "0\n"], ["0\n", "1\n"]), "goc-moi.md": (["0\n", "1\n"], ["0\n", "0\n"]),
      "cung-doi.md": (["0\n", "G\n"], ["0\n", "Y\n"]), "khop.md": (["0\n", "0\n"], ["0\n", "0\n"])}
CONG_CU = {"tools/enforce_agent_guardrails.py": "print('ok')\n", "tools/kiem_suc_khoe_agent.py": "print('ok')\n"}
PHU = {G.D.TEP_REGISTRY: "M = 1\n", G.D.TEP_MANIFEST: "a\n", "scripts/regenerate_agent_manifest.py": "print('CHECK PASS')\n"}


@pytest.fixture
def hai(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2026-01-01T00:00:00Z")
    monkeypatch.setenv("GIT_AUTHOR_DATE", "2026-01-01T00:00:00Z")
    goc = _repo(tmp_path, "goc", "master", [{**CONG_CU, **{f"{AG}/{t}": c[0][i] for t, c in CA.items()}, "x": str(i)} for i in (0, 1)])
    yk = _repo(tmp_path, "medical-ebm-automation", NHANH, [{**PHU, **{f"{AG}/{t}": c[1][i] for t, c in CA.items()}, "x": str(i)}
                                                          for i in (0, 1)])
    return G.Ben(G.GOC, goc, "master"), G.Ben(G.Y_KHOA, yk, NHANH)


class Gh:
    """`gh` giả: danh sách PR theo repo, ghi lại lệnh tạo/gộp; mọi lệnh khác chạy thật."""

    def __init__(self, pr: dict[str, list[dict]] | None = None):
        self.pr, self.tao, self.gop = pr or {}, [], []

    def __call__(self, lenh, **kw):
        if lenh[0] != "gh":
            return THAT(lenh, **kw)
        if lenh[1:3] == ["pr", "list"]:
            ra = json.dumps(self.pr.get(lenh[lenh.index("--base") + 1], []))
        elif lenh[1:3] == ["pr", "create"]:
            self.tao.append((lenh[lenh.index("--base") + 1], lenh[lenh.index("--head") + 1]))
            ra = "https://github.invalid/pull/1"
        else:
            self.gop.append(lenh[3])
            ra = ""
        return subprocess.CompletedProcess(lenh, 0, ra, "")


def _blob(p: Path, rev: str, ten: str) -> str:
    return _g(p, "show", f"{rev}:{AG}/{ten}")


def test_mo_pr_hai_chieu_dung_byte_va_khong_dung_tep_khong_ro(hai, tmp_path):
    goc, yk = hai
    gh = Gh()
    kq = G.chay_mot_luot(goc, yk, goc_wt=tmp_path / "wt", chay=gh)
    assert kq["ma"] == 1 and kq["cho_gop"] and {b for b, _ in gh.tao} == {"master", NHANH}, kq
    nhanh = dict(gh.tao)
    _g(goc.duong, "fetch", "-q", "origin")
    _g(yk.duong, "fetch", "-q", "origin")
    assert _blob(goc.duong, f"origin/{nhanh['master']}", "yk-moi.md") == "1\n"
    assert _blob(goc.duong, f"origin/{nhanh['master']}", "goc-moi.md") == "1\n"      # không bị bản cũ đè
    assert _blob(yk.duong, f"origin/{nhanh[NHANH]}", "goc-moi.md") == "1\n"
    assert _blob(yk.duong, f"origin/{nhanh[NHANH]}", "yk-moi.md") == "1\n"
    assert _blob(goc.duong, f"origin/{nhanh['master']}", "cung-doi.md") == "G\n"
    assert any("xem tay: cung-doi.md" in d for d in kq["dong"])
    assert not list((tmp_path / "wt").iterdir())                                      # worktree đã dỡ
    assert all(n.startswith(G.TIEN_TO) for n in nhanh.values())


def test_tep_vua_doi_va_tep_trong_pr_mo_thi_khong_chep(hai, tmp_path, monkeypatch):
    goc, yk = hai
    pr = {"number": 9, "headRefName": "phien/khac", "headRefOid": "0", "files": [{"path": f"{AG}/yk-moi.md"}]}
    gh = Gh({"master": [pr]})
    kq = G.chay_mot_luot(goc, yk, goc_wt=tmp_path / "wt", chay=gh)
    assert {b for b, _ in gh.tao} == {NHANH} and any("PR đang mở" in d for d in kq["dong"])
    monkeypatch.setattr(G.Ben, "luc_doi", lambda self, ten: time.time())
    gh2 = Gh()
    kq = G.chay_mot_luot(goc, yk, goc_wt=tmp_path / "wt", chay=gh2)
    assert gh2.tao == [] and any("vừa đổi" in d for d in kq["dong"])


def test_guardrail_doi_noi_dung_thi_dung(hai, tmp_path):
    goc, yk = hai
    _ghi(goc.duong, {"tools/enforce_agent_guardrails.py": f"open('{AG}/khop.md','a').write('them')\n"}, "guardrail doi sua")
    _g(goc.duong, "push", "-q", "origin", "master")
    gh = Gh()
    ma, dong = G.guong_ve_goc(goc, yk, ["yk-moi.md"], goc_wt=tmp_path / "wt", chay=gh)
    assert ma == 3 and "khop.md" in dong and gh.tao == [] and not list((tmp_path / "wt").iterdir())


def _pr_guong(goc, noi_dung: str, **doi) -> dict:
    """PR của công cụ đang mở ở repo gốc, đầu PR mang `noi_dung` cho yk-moi.md."""
    ten = f"{G.TIEN_TO}ve-goc-{noi_dung.strip()}"
    _g(goc.duong, "switch", "-q", "-C", ten, "origin/master")
    _ghi(goc.duong, {f"{AG}/yk-moi.md": noi_dung}, "guong")
    _g(goc.duong, "push", "-q", "origin", ten)
    oid = _g(goc.duong, "rev-parse", "HEAD").strip()
    _g(goc.duong, "switch", "-q", "master")
    return {"number": 7, "headRefName": ten, "headRefOid": oid, "isCrossRepository": False, "isDraft": False, "mergeable": "MERGEABLE",
            "mergeStateStatus": "CLEAN", "files": [{"path": f"{AG}/yk-moi.md"}], "statusCheckRollup": [{"conclusion": "SUCCESS"}], **doi}


def test_chi_gop_khi_ci_xanh_va_noi_dung_con_trung_nguon(hai):
    goc, yk = hai
    dung = _pr_guong(goc, "1\n")
    assert G.ly_do_giu(dung, goc, yk) is None
    for doi in ({"mergeStateStatus": "BLOCKED"}, {"statusCheckRollup": [{"conclusion": "FAILURE"}]}, {"statusCheckRollup": []},
                {"isDraft": True}, {"isCrossRepository": True}, {"headRefName": "nguoi/khac"},
                {"files": [*dung["files"], {"path": "tools/x.py"}]}):
        assert G.ly_do_giu({**dung, **doi}, goc, yk), doi
    assert "không còn trùng" in G.ly_do_giu(_pr_guong(goc, "2\n"), goc, yk)


def test_gop_pr_cua_cong_cu_trong_luot(hai, tmp_path):
    goc, yk = hai
    gh = Gh({"master": [_pr_guong(goc, "1\n")]})
    kq = G.chay_mot_luot(goc, yk, goc_wt=tmp_path / "wt", chay=gh)
    assert gh.gop == ["7"] and any("đã gộp PR gương 7" in d for d in kq["dong"])


def test_khong_phong_lai_day_cung_mot_trang_thai():
    luc = dt.datetime(2026, 12, 26, 12, 0)
    lech = {"a.md": ("1", "2")}
    kq = {"luc": "2026-12-26T11:50:00", "van_tay": G.van_tay(lech), "cho_gop": False}
    assert not G.can_chay(lech, kq, luc)
    assert G.can_chay(lech, {**kq, "luc": "2026-12-26T11:20:00"}, luc)
    assert G.can_chay({"a.md": ("1", "3")}, kq, luc) and G.can_chay(lech, {}, luc)
    assert not G.can_chay({}, {}, luc) and not G.can_chay(None, {}, luc)
    assert G.can_chay({}, {**kq, "cho_gop": True, "luc": "2026-12-26T11:00:00"}, luc)     # còn PR chờ CI ⇒ quay lại gộp


def test_da_noi_vao_tu_sua_chua():
    vb = (TOOLS / "tu_sua_chua.py").read_text(encoding="utf-8")
    dong = [d.strip() for d in vb.splitlines() if not d.strip().startswith("#")]
    assert '[PY, "tools/guong_agent_tu_dong.py", "--kiem"],' in dong
    assert '[PY, "tools/guong_agent_tu_dong.py", "--phong-nen"], False),' in dong
