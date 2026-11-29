"""sync_memory.py — chỉ mục MEMORY.md gộp theo mục, ba phía (29/11/2026). Ngoại tuyến, không chạm ~/.claude thật.

Bác sĩ: «Tiếp tục làm 2 vấn đề còn lại» ⇒ đồng bộ bộ nhớ TỰ CHẠY mỗi phiên qua tu_sua_chua. «Mới hơn đè cả tệp» cho
chỉ mục từng làm mất dòng của máy kia (01/10/2026: mirror có 5 mục local không có, local có 4 mục mirror không có).
Các ca dưới khoá: hợp mục thêm hai phía · không hồi sinh mục đã dời (`chi_muc_bo_nho --nen`) · bản sửa thắng bản
nguyên · chưa có bản gốc thì không xoá gì · bản gốc riêng máy · chạy thử không ghi gì · phiên khác vừa sửa thì không đè.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_TOOLS = Path(__file__).resolve().parent


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


SM = _load(_TOOLS / "sync_memory.py", "sync_memory_gop_20261129")


def _m(tep: str, mo: str) -> str:
    return f"- [{tep}]({tep}.md) — {mo}"


def _vb(*dong: str) -> str:
    return "\n".join(dong) + "\n"


DAU = "# Memory Index"
GOC = _vb(DAU, "", "## Dự án", _m("a", "việc A chờ"), _m("b", "việc B"), "", "## Feedback", _m("f", "luật F"))


@pytest.fixture
def tmp_path(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("g")                     # ngắn — Windows MAX_PATH (xem test_sync_memory_repo_con)


# ── gop_chi_muc (thuần) ──────────────────────────────────────────────────────────────────────────────────────
def test_hai_phia_cung_them_thi_hop_va_dung_vi_tri():
    moi = _vb(DAU, "", "## Dự án", _m("moi1", "máy này thêm"), _m("a", "việc A chờ"), _m("b", "việc B"), "",
              "## Feedback", _m("f", "luật F"))
    cu = _vb(DAU, "", "## Dự án", _m("a", "việc A chờ"), _m("b", "việc B"), "", "## Feedback", _m("f", "luật F"),
             _m("f2", "máy kia thêm luật"))
    ra = SM.gop_chi_muc(moi, cu, GOC).splitlines()
    assert _m("moi1", "máy này thêm") in ra and _m("f2", "máy kia thêm luật") in ra
    assert ra.index(_m("f2", "máy kia thêm luật")) == ra.index(_m("f", "luật F")) + 1     # đúng mục «Feedback»


@pytest.mark.parametrize("phia_doi", ["moi", "cu"])
def test_muc_da_doi_o_mot_phia_khong_hoi_sinh(phia_doi):
    """`chi_muc_bo_nho --nen` dời mục đã đóng sang tầng 2: phía kia còn dòng NGUYÊN như bản gốc ⇒ phải bỏ theo."""
    da_nen = _vb(DAU, "", "## Dự án", _m("b", "việc B"), "", "## Feedback", _m("f", "luật F"))
    them = _vb(DAU, "", "## Dự án", _m("a", "việc A chờ"), _m("b", "việc B"), _m("c", "mới"), "", "## Feedback",
               _m("f", "luật F"))
    moi, cu = (da_nen, them) if phia_doi == "moi" else (them, da_nen)
    ra = SM.gop_chi_muc(moi, cu, GOC)
    assert "(a.md)" not in ra
    assert _m("c", "mới") in ra


@pytest.mark.parametrize("phia_sua", ["moi", "cu"])
def test_ban_sua_thang_ban_nguyen(phia_sua):
    sua = GOC.replace(_m("a", "việc A chờ"), _m("a", "việc A ĐÃ GỘP"))
    moi, cu = (sua, GOC) if phia_sua == "moi" else (GOC, sua)
    ra = SM.gop_chi_muc(moi, cu, GOC)
    assert _m("a", "việc A ĐÃ GỘP") in ra and _m("a", "việc A chờ") not in ra


def test_ca_hai_cung_sua_thi_ban_moi_hon_thang():
    moi = GOC.replace(_m("a", "việc A chờ"), _m("a", "bản máy mới"))
    cu = GOC.replace(_m("a", "việc A chờ"), _m("a", "bản máy cũ"))
    ra = SM.gop_chi_muc(moi, cu, GOC)
    assert _m("a", "bản máy mới") in ra and "bản máy cũ" not in ra


def test_chua_co_ban_goc_thi_chi_hop_khong_xoa_gi():
    moi = _vb(DAU, _m("a", "A"), _m("x", "chỉ máy này"))
    cu = _vb(DAU, _m("a", "A"), _m("y", "chỉ máy kia"))
    ra = SM.gop_chi_muc(moi, cu, None)
    for t in ("(a.md)", "(x.md)", "(y.md)"):
        assert t in ra


def test_chua_co_ban_goc_khong_hoi_sinh_muc_da_doi_va_chu_cu():
    """Ca thật 29/11: chỉ mục Windows dừng ở 02/10 — 40 mục đã dời sang chỉ mục lưu trữ + 5 dòng chữ cũ."""
    moi = _vb(DAU, "## Dự án", _m("a", "A"), _m("luu", "chỉ mục lưu trữ"))
    cu = _vb(DAU, "## Dự án cũ", _m("a", "A"), _m("da-doi", "đã đóng từ lâu"), _m("moi-that", "máy kia vừa thêm"),
             "`memory/` ~96 tệp")
    ra = SM.gop_chi_muc(moi, cu, None, frozenset({"da-doi.md"}))
    assert "(da-doi.md)" not in ra
    assert "## Dự án cũ" not in ra and "~96 tệp" not in ra
    assert _m("moi-that", "máy kia vừa thêm") in ra            # chưa có nơi nào trỏ tới ⇒ không được để mồ côi


def test_xoa_mot_phia_sua_phia_kia_thi_giu_ban_sua():
    xoa = GOC.replace(_m("a", "việc A chờ") + "\n", "")
    sua = GOC.replace(_m("a", "việc A chờ"), _m("a", "việc A có tiến triển"))
    assert _m("a", "việc A có tiến triển") in SM.gop_chi_muc(xoa, sua, GOC)
    assert _m("a", "việc A có tiến triển") in SM.gop_chi_muc(sua, xoa, GOC)


def test_khoa_lap_khong_nuot_nhau():
    moi = _vb(DAU, _m("a", "dòng 1"), _m("a", "dòng 2"))
    ra = SM.gop_chi_muc(moi, moi, None)
    assert ra.count("(a.md)") == 2


def test_dong_chu_moi_o_phia_cu_duoc_chen():
    cu = GOC.replace("## Feedback", "## Tham chiếu\n" + _m("r", "ref") + "\n\n## Feedback")
    ra = SM.gop_chi_muc(GOC, cu, GOC)
    assert "## Tham chiếu" in ra and "(r.md)" in ra


def test_ca_that_01_10_hai_phia_re_nhanh_khong_mat_muc():
    """Đo 01/10/2026: mirror có 5 mục local không có, local có 4 mục mirror không có, chưa ai có bản gốc."""
    chung = [_m(f"c{i}", "chung") for i in range(3)]
    local = _vb(DAU, *chung, *[_m(f"l{i}", "chỉ local") for i in range(4)])
    mirror = _vb(DAU, *chung, *[_m(f"m{i}", "chỉ mirror") for i in range(5)])
    ra = SM.gop_chi_muc(local, mirror, None)
    assert sum(1 for d in ra.splitlines() if d.startswith("- [")) == 12


# ── sync_pair với bản gốc riêng máy ──────────────────────────────────────────────────────────────────────────
def _ghi(p: Path, vb: str, mtime: float | None = None) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(vb, encoding="utf-8", newline="\n")
    if mtime is not None:
        os.utime(p, (mtime, mtime))


def _doc(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _ba_phia(tmp_path: Path, local_vb: str, mirror_vb: str, goc_vb: str | None, t_local=200.0, t_mirror=100.0):
    local, mirror, base = tmp_path / "local", tmp_path / "mirror", tmp_path / "base" / "du-an.md"
    t = 1_700_000_000
    _ghi(local / "MEMORY.md", local_vb, t + t_local)
    _ghi(mirror / "MEMORY.md", mirror_vb, t + t_mirror)
    if goc_vb is not None:
        _ghi(base, goc_vb)
    return local, mirror, base


def test_chi_mirror_doi_thi_keo_nguyen_tep_du_cuc_bo_moi_hon(tmp_path):
    """Cục bộ y nguyên bản gốc nhưng mtime MỚI HƠN (OneDrive/chạm tệp): bản cũ «mới hơn thắng» sẽ ĐẨY đè mirror."""
    mirror_vb = GOC.replace(_m("b", "việc B"), _m("b", "việc B xong"))
    local, mirror, base = _ba_phia(tmp_path, GOC, mirror_vb, GOC, t_local=500, t_mirror=100)
    assert SM.sync_pair(local, mirror, dry=False, base=base) == (0, 1, 0, 0)
    assert _doc(local / "MEMORY.md") == mirror_vb == _doc(mirror / "MEMORY.md") == _doc(base)


def test_ca_hai_doi_thi_gop_ghi_hai_phia_va_lan_sau_khong_doi_gi(tmp_path):
    local_vb = GOC.replace(_m("f", "luật F"), _m("f", "luật F") + "\n" + _m("g", "luật mới máy này"))
    mirror_vb = GOC.replace(_m("b", "việc B"), _m("b", "việc B") + "\n" + _m("d", "việc máy kia"))
    local, mirror, base = _ba_phia(tmp_path, local_vb, mirror_vb, GOC)
    assert SM.sync_pair(local, mirror, dry=False, base=base) == (1, 1, 0, 0)
    gop = _doc(local / "MEMORY.md")
    assert gop == _doc(mirror / "MEMORY.md") == _doc(base)
    assert "(g.md)" in gop and "(d.md)" in gop
    assert SM.sync_pair(local, mirror, dry=False, base=base) == (0, 0, 1, 0)


def test_chay_thu_khong_ghi_gi_ke_ca_ban_goc(tmp_path, capsys):
    local, mirror, base = _ba_phia(tmp_path, GOC + _m("x", "x") + "\n", GOC + _m("y", "y") + "\n", GOC)
    truoc = {p: p.read_bytes() for p in (local / "MEMORY.md", mirror / "MEMORY.md", base)}
    assert SM.sync_pair(local, mirror, dry=True, base=base) == (1, 1, 0, 0)
    assert {p: p.read_bytes() for p in truoc} == truoc
    assert "⇄ sẽ gộp chỉ mục" in capsys.readouterr().out


def test_phien_khac_vua_sua_chi_muc_thi_khong_de(tmp_path, monkeypatch, capsys):
    local_vb, mirror_vb = GOC + _m("x", "x") + "\n", GOC + _m("y", "y") + "\n"
    local, mirror, base = _ba_phia(tmp_path, local_vb, mirror_vb, GOC)
    that = SM._doc
    dem = {"n": 0}

    def doc_gia(p: Path) -> str:
        if p == local / "MEMORY.md":
            dem["n"] += 1
            if dem["n"] == 2:                               # lần đọc lại ngay trước khi ghi
                return local_vb + _m("z", "phiên khác vừa thêm") + "\n"
        return that(p)

    monkeypatch.setattr(SM, "_doc", doc_gia)
    assert SM.sync_pair(local, mirror, dry=False, base=base) == (0, 0, 0, 1)
    assert _doc(local / "MEMORY.md") == local_vb and _doc(mirror / "MEMORY.md") == mirror_vb
    assert _doc(base) == GOC
    assert "phiên khác sửa" in capsys.readouterr().out


def test_khong_co_ban_goc_van_dong_bo_va_tao_ban_goc(tmp_path):
    local, mirror, base = _ba_phia(tmp_path, _vb(DAU, _m("x", "x")), _vb(DAU, _m("y", "y")), None)
    assert SM.sync_pair(local, mirror, dry=False, base=base) == (1, 1, 0, 0)
    assert "(x.md)" in _doc(local / "MEMORY.md") and "(y.md)" in _doc(local / "MEMORY.md")
    assert _doc(base) == _doc(local / "MEMORY.md")


def test_lan_dau_khong_ban_goc_doc_chi_muc_luu_tru_cua_phia_moi(tmp_path):
    """Tích hợp: phía mới (mirror) đã dời mục «cu» sang chỉ mục lưu trữ; phía cũ (cục bộ, chỉ mục 2 tháng tuổi) còn
    dòng đó ⇒ không hồi sinh; bản gộp = nguyên mirror ⇒ chỉ KÉO, không ghi đè mirror."""
    mirror_vb = _vb(DAU, _m("a", "A"), _m("chi-muc-luu-tru", "lưu trữ"))
    local, mirror, base = _ba_phia(tmp_path, _vb(DAU, _m("a", "A"), _m("cu", "đã đóng")), mirror_vb, None,
                                   t_local=100, t_mirror=500)
    _ghi(mirror / "chi-muc-luu-tru.md", _vb("# Lưu trữ", _m("cu", "đã đóng")))
    assert SM.sync_pair(local, mirror, dry=False, base=base) == (0, 2, 0, 0)     # kéo chỉ mục + tệp lưu trữ
    assert _doc(local / "MEMORY.md") == mirror_vb == _doc(mirror / "MEMORY.md")
    assert _doc(base) == mirror_vb


def test_ban_goc_rieng_tung_may_nam_ngoai_projects():
    projects = Path("/h/.claude/projects")
    local = projects / "-Users-x-Claude-AI" / "memory"
    assert SM.tep_goc_chi_muc(local, projects) == Path("/h/.claude/ebm-sync-memory-base/-Users-x-Claude-AI.md")


# ── Dòng lệnh: --im-khi-on (lệnh kiểm/sửa của tu_sua_chua) ───────────────────────────────────────────────────
def _cli(script: Path, home: Path, *args: str, cloud: bool = False) -> subprocess.CompletedProcess:
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONDONTWRITEBYTECODE="1")
    env.pop("CLAUDE_CODE_REMOTE", None)
    if cloud:
        env["CLAUDE_CODE_REMOTE"] = "true"
    return subprocess.run([sys.executable, "-B", str(script), *args], env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120, check=False)


def _du_an(tmp_path: Path):
    root = tmp_path / "Claude AI"
    (root / "tools").mkdir(parents=True)
    script = root / "tools" / "sync_memory.py"
    shutil.copy2(_TOOLS / "sync_memory.py", script)
    home = tmp_path / "home"
    mem = home / ".claude" / "projects" / SM.claude_project_slug(root.resolve()) / "memory"
    return root, script, home, mem


def test_cli_im_khi_on_kiem_bao_viec_roi_dong_bo_im_lang(tmp_path):
    root, script, home, mem = _du_an(tmp_path)
    _ghi(mem / "MEMORY.md", GOC)
    r = _cli(script, home, "--dry-run", "--im-khi-on")
    assert r.returncode == 1 and r.stdout == ""                  # có việc (đẩy lên mirror), không ghi gì
    assert not (root / "memory-sync").exists()
    r = _cli(script, home, "--im-khi-on")
    assert r.returncode == 0 and r.stdout == ""                  # chỉ đẩy ⇒ im
    assert _doc(root / "memory-sync" / "MEMORY.md") == GOC
    assert (home / ".claude" / "ebm-sync-memory-base" / f"{mem.parent.name}.md").is_file()
    r = _cli(script, home, "--dry-run", "--im-khi-on")
    assert r.returncode == 0                                     # hết việc ⇒ tu_sua_chua ghi «đã tự sửa»


def test_cli_im_khi_on_bao_khi_keo_ve_tu_may_kia(tmp_path):
    root, script, home, mem = _du_an(tmp_path)
    _ghi(mem / "MEMORY.md", GOC)
    assert _cli(script, home, "--im-khi-on").returncode == 0
    _ghi(root / "memory-sync" / "bai-hoc-may-kia.md", "x")
    r = _cli(script, home, "--im-khi-on")
    assert r.returncode == 0 and "🧠 Bộ nhớ: đã kéo 1 tệp" in r.stdout
    assert (mem / "bai-hoc-may-kia.md").is_file()


def test_cli_phien_cloud_khong_lam_gi(tmp_path):
    root, script, home, mem = _du_an(tmp_path)
    _ghi(mem / "MEMORY.md", GOC)
    r = _cli(script, home, "--im-khi-on", cloud=True)
    assert r.returncode == 0 and r.stdout == ""
    assert not (root / "memory-sync").exists()
