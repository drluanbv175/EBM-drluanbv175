# -*- coding: utf-8 -*-
"""Phép thử tools/cap_nhat_skill_theo_chuan.py — skill luôn khớp sổ quy chuẩn và hợp đồng cổng (26/12/2026)."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import shutil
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


C = _nap("_test_cnstc", "cap_nhat_skill_theo_chuan.py")
HOP_DONG = 'X = 1\n_GATE_REQUIRED_STAKEHOLDERS: dict = {"G2": ("IRB",), "G4": ("STATISTICIAN", "PI")}\n'


def _so(consort: str = "2025") -> str:
    return json.dumps({"chuan": [
        {"ma": "CONSORT-2025", "ten": "CONSORT — Reporting Trials", "phien_ban": f"CONSORT {consort}", "nguon": "https://a.invalid",
         "ap_dung_cong": ["G7"], "ngay_ra_soat": "2026-12-06"},
        {"ma": "LUAT-91-2025", "ten": "Luật số 91/2025/QH15", "phien_ban": "hiệu lực 01/01/2026", "nguon": "https://b.invalid",
         "ap_dung_cong": ["G2"], "ngay_ra_soat": "2026-12-03"}]}, ensure_ascii=False)


LUAT = {"tep_chuan": [{"tep": "sync/skills/k/references/chuan.md"}], "bang_cong": ["sync/skills/k/SKILL.md"],
        "ho_chuan": [{"ma": "CONSORT-2025", "mau": r"CONSORT\s+(20\d\d)", "rut": r"CONSORT (20\d\d)"}],
        "van_ban_het_hieu_luc": [{"mau": "04/2020/TT-BYT", "thay_bang": "Thông tư 43/2024/TT-BYT"}]}


def _git(cay: Path, *a: str) -> None:
    subprocess.run(["git", "-C", str(cay), "-c", "user.name=t", "-c", "user.email=t@t.invalid", *a], check=True, capture_output=True)


def _viet(p: Path, nd: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(nd, encoding="utf-8", newline="\n")


def _dat_so(mea: Path, so: str) -> None:
    _viet(mea / "config/lop_quy_chuan.json", so)
    _git(mea, "add", "-A")
    _git(mea, "commit", "-q", "-m", "so")
    _git(mea, "update-ref", f"refs/remotes/origin/{C.NHANH_Y_KHOA}", "HEAD")


@pytest.fixture
def cay(tmp_path):
    repo, mea = tmp_path / "goc", tmp_path / "yk"
    for i in range(11):
        _viet(repo / f".claude/agents/dieu-phoi-g{i}.md", f"ĐIỀU PHỐI CỔNG G{i} — Tên {i}: chịu trách nhiệm kết quả")
    _viet(repo / C.TEP_LUAT, json.dumps(LUAT, ensure_ascii=False))
    _viet(repo / C.TEP_CHUP, "{}")
    _viet(repo / "sync/skills/k/SKILL.md", f"đầu\n{C.DAU.format('CONG')}\n{C.CUOI.format('CONG')}\ncuối\n")
    mea.mkdir()
    _git(mea, "init", "-q")
    _viet(mea / "tools/gate_contract.py", HOP_DONG)
    _dat_so(mea, _so())
    C.ap_dung(repo, mea)
    return repo, mea


# ── trạng thái thật của repo ──
def test_repo_that_khoi_tu_sinh_dung_va_khong_trich_chuan_cu():
    kq = C.kiem(REPO)
    assert kq["lech"] == [], "khối tự sinh lệch bản chụp — chạy tools/cap_nhat_skill_theo_chuan.py --ap-dung"
    assert kq["cu"] == [], kq["cu"]


def test_moi_ho_chuan_rut_duoc_phien_ban_va_tu_bat_ban_khac():
    """Luật mù (mẫu không khớp chính tên chuẩn) thì báo sạch giả."""
    import re
    chup, luat = C.doc_json(REPO, C.TEP_CHUP), C.doc_json(REPO, C.TEP_LUAT)
    vd = {"ICH-E6R3": "E6(R2)", "ICH-E8R1": "E8(R0)", "ICH-E9R1": "E9(R0)", "HELSINKI-2024": "Helsinki 2013", "WHO-TRDS-1.3.1": "TRDS v1.2.1",
          "TRIPOD-AI-2024": "TRIPOD 2015"}
    for h in luat["ho_chuan"]:
        cu = vd.get(h["ma"], h["ma"].split("-")[0] + " 2001")
        m = re.search(h["mau"], cu)
        assert m and m.group(1) != C.hien_hanh(h, chup), h["ma"]


# ── phần 1 + 2 ──
def test_ap_dung_xong_thi_khop_va_chay_lai_khong_doi(cay):
    repo, mea = cay
    assert C.kiem(repo, mea)["lech"] == [] and C.ap_dung(repo, mea) == []
    skill = (repo / "sync/skills/k/SKILL.md").read_text(encoding="utf-8")
    assert "| G2 | Tên 2 | Hội đồng đạo đức |" in skill and "| G4 | Tên 4 | Thống kê viên hoặc Chủ nhiệm đề tài |" in skill
    assert skill.startswith("đầu\n") and skill.endswith("cuối\n")
    assert "## Văn bản Việt Nam" in (repo / "sync/skills/k/references/chuan.md").read_text(encoding="utf-8")


def test_so_quy_chuan_doi_thi_lech_va_luat_cau_chu_tu_doi_theo(cay):
    repo, mea = cay
    _viet(repo / "sync/skills/k/a.md", "Dùng CONSORT 2025.\n")
    assert C.kiem(repo, mea)["cu"] == []
    _dat_so(mea, _so("2031"))
    kq = C.kiem(repo, mea)
    assert C.TEP_CHUP in kq["lech"] and "sync/skills/k/references/chuan.md" in kq["lech"]
    assert [(c["tep"], c["trich"]) for c in kq["cu"]] == [("k/a.md", "CONSORT 2025")]


def test_chi_doc_ban_da_gop_khong_doc_cay_dang_sua(cay):
    repo, mea = cay
    _viet(mea / "config/lop_quy_chuan.json", _so("2031"))
    assert C.kiem(repo, mea)["lech"] == []
    _git(mea, "commit", "-q", "-a", "-m", "nhánh riêng, chưa gộp")
    assert C.kiem(repo, mea)["lech"] == []


def test_ngay_ra_soat_doi_khong_de_pr(cay):
    repo, mea = cay
    _dat_so(mea, _so().replace("2026-12-06", "2026-12-25"))
    assert C.kiem(repo, mea)["lech"] == []


def test_sua_tay_khoi_tu_sinh_thi_lech(cay):
    repo, _ = cay
    p = repo / "sync/skills/k/SKILL.md"
    p.write_text(p.read_text(encoding="utf-8").replace("Hội đồng đạo đức", "AI"), encoding="utf-8")
    assert C.kiem(repo)["lech"] == ["sync/skills/k/SKILL.md"]


def test_dau_khoi_trung_thi_tu_choi():
    a, b = C.DAU.format("CONG"), C.CUOI.format("CONG")
    for van_ban in (f"{a}\n{a}\n{b}", f"{a}\n{b}\n{b}", f"{b}\n{a}"):
        with pytest.raises(C.LoiChuan):
            C.thay_khoi(van_ban, "CONG", "x")


@pytest.mark.parametrize("hong", ["so_rong", "mat_hop_dong", "vai_la", "mat_dau", "ma_la"])
def test_nguon_hong_thi_do_khong_bao_sach_va_khong_ghi_nua_chung(cay, hong):
    repo, mea = cay
    if hong == "so_rong":
        _dat_so(mea, '{"chuan": []}')
    elif hong == "mat_hop_dong":
        _viet(mea / "tools/gate_contract.py", "X = 1\n")
        _dat_so(mea, _so())
    elif hong == "vai_la":
        _viet(mea / "tools/gate_contract.py", HOP_DONG.replace("IRB", "AI_AGENT"))
        _dat_so(mea, _so())
    elif hong == "mat_dau":
        _viet(repo / "sync/skills/k/SKILL.md", "không còn dấu\n")
        _dat_so(mea, _so("2031"))
    else:
        _viet(repo / C.TEP_LUAT, json.dumps(LUAT | {"tep_chuan": [{"tep": "sync/skills/k/x.md", "chon": ["KHONG-CO"]}]}))
        _dat_so(mea, _so("2031"))
    truoc = (repo / C.TEP_CHUP).read_bytes()
    with pytest.raises(C.LoiChuan):
        C.kiem(repo, mea)
    with pytest.raises(C.LoiChuan):
        C.ap_dung(repo, mea)
    assert (repo / C.TEP_CHUP).read_bytes() == truoc


# ── phần 3 ──
@pytest.mark.parametrize("dong,bat", [
    ("Dùng CONSORT 2010 checklist (with applicable extensions)", True),   # ca thật bị bản nháp bỏ lọt
    ("Theo Thông tư 04/2020/TT-BYT", True),
    ("CONSORT 2010 statement: extension to cluster trials", False),
    ("Thông tư 43/2024/TT-BYT thay thế Thông tư 04/2020/TT-BYT", False),
    ("CONSORT 2010 <!-- chuan-mien: bài công bố năm 2012 -->", False),
    ("CONSORT 2025", False), ("CONSORT-AI 2020", False)])
def test_cau_chu(cay, dong, bat):
    repo, _ = cay
    _viet(repo / "sync/skills/k/a.md", dong + "\n")
    assert bool(C.kiem(repo)["cu"]) is bat


def test_nhat_ky_thay_doi_cua_skill_duoc_noi_ban_cu(cay):
    repo, _ = cay
    _viet(repo / "sync/skills/k/CHANGELOG_V1.md", "CONSORT 2010\n")
    assert C.kiem(repo)["cu"] == []


# ── mở PR ──
def _goc_co_remote(tmp_path, repo):
    kho = tmp_path / "kho.git"
    subprocess.run(["git", "init", "-q", "--bare", str(kho)], check=True)
    _git(repo, "init", "-q", "-b", "master")
    _git(repo, "config", "user.name", "t")
    _git(repo, "config", "user.email", "t@t.invalid")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "x")
    _git(repo, "remote", "add", "origin", str(kho))
    _git(repo, "push", "-q", "origin", "master")
    return kho


def test_mo_pr_mot_lan_khong_dung_cay_chinh_khong_gop(cay, tmp_path):
    repo, mea = cay
    _viet(repo / "sync/skills/k/a.md", "Dùng CONSORT 2025.\n")
    _goc_co_remote(tmp_path, repo)
    _dat_so(mea, _so("2031"))
    gh = []

    def chay(lenh, **kw):
        if lenh[0] == "gh":
            gh.append(lenh)
            return subprocess.CompletedProcess(lenh, 0, "https://pr.invalid/1\n", "")
        return subprocess.run(lenh, **kw)

    ma, dong = C.mo_pr(repo, mea, goc_wt=tmp_path / "wt", chay=chay)
    assert ma == 0 and "https://pr.invalid/1" in dong, dong
    assert len(gh) == 1 and gh[0][1:3] == ["pr", "create"]
    assert "k/a.md:1" in gh[0][gh[0].index("--body") + 1]
    assert subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True).stdout == ""
    assert not any((tmp_path / "wt").iterdir())
    ma, dong = C.mo_pr(repo, mea, goc_wt=tmp_path / "wt", chay=chay)
    assert ma == 0 and "không mở PR trùng" in dong and len(gh) == 1


def test_day_hong_thi_ma_3_va_giu_worktree(cay, tmp_path):
    repo, mea = cay
    _goc_co_remote(tmp_path, repo)
    _dat_so(mea, _so("2031"))

    def chay(lenh, **kw):
        if lenh[:2] == ["git", "push"]:
            return subprocess.CompletedProcess(lenh, 1, "", "mất mạng")
        return subprocess.run(lenh, **kw)

    ma, dong = C.mo_pr(repo, mea, goc_wt=tmp_path / "wt", chay=chay)
    assert ma == 3 and "mất mạng" in dong and any((tmp_path / "wt").iterdir())


def test_cho_pr_chi_im_dung_ban_dung_han_va_khi_thanh_cong(tmp_path):
    tep, luc = tmp_path / "k.json", dt.datetime(2026, 12, 26, 8)
    assert not C.dang_cho_pr("a", tep, luc)
    tep.write_text(json.dumps({"luc": luc.isoformat(), "ma": 0, "ban": "a"}), encoding="utf-8")
    assert C.dang_cho_pr("a", tep, luc) and not C.dang_cho_pr("b", tep, luc)
    assert not C.dang_cho_pr("a", tep, luc + dt.timedelta(days=C.HAN_CHO_PR_NGAY))
    tep.write_text(json.dumps({"luc": luc.isoformat(), "ma": 3, "ban": "a"}), encoding="utf-8")
    assert not C.dang_cho_pr("a", tep, luc)


# ── nối dây ──
def test_da_noi_vao_tu_sua_chua_truoc_buoc_dong_zip():
    ds = [" ".join(map(str, v[1])) for v in _nap("_test_tsc_cnstc", "tu_sua_chua.py").VIEC_MAY]
    vt = [i for i, x in enumerate(ds) if "cap_nhat_skill_theo_chuan.py" in x]
    zip_ = [i for i, x in enumerate(ds) if "dong_goi_skill_tai_khoan.py" in x]
    assert len(vt) == 2 and max(vt) < zip_[0], "mở PR và gộp PR đều đứng trước bước đóng ZIP"


def test_hom_viec_neu_cau_chu_cu_va_khong_im_khi_hong(cay):
    repo, _ = cay
    T = _nap("_test_tdxv_cnstc", "tu_de_xuat_viec.py")
    assert T.giac_quan_skill_theo_chuan(repo) == []
    _viet(repo / "sync/skills/k/a.md", "CONSORT 2010\n")
    (viec,) = T.giac_quan_skill_theo_chuan(repo)
    assert viec[1] == "🤖" and "k/a.md:1" in viec[2]
    chet = []
    T._ghi_chet = lambda lenh, ly_do: chet.append(ly_do)
    shutil.rmtree(repo / "sync")
    assert T.giac_quan_skill_theo_chuan(repo) == [] and chet
