"""Công cụ phải đọc đúng thư mục cấu hình Claude Code ĐANG DÙNG (22/12/2026) — tools/thu_muc_claude.py."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import thu_muc_claude as tmc  # noqa: E402


def _nap(ten):
    spec = importlib.util.spec_from_file_location(f"_t_{ten}", TOOLS / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


def _cau_hinh(home, ten, luc):
    d = home / ten
    (d / "projects").mkdir(parents=True)
    (d / "sessions").mkdir()
    os.utime(d / "sessions", (luc, luc))
    return d


@pytest.fixture
def may(tmp_path, monkeypatch):
    """Máy đã đổi cấu hình: `.claude` cũ còn đó, `.claude-sach` đang dùng, `.claude-science` là của ứng dụng khác."""
    monkeypatch.delenv(tmc.BIEN, raising=False)
    _cau_hinh(tmp_path, ".claude", 1000)
    _cau_hinh(tmp_path, ".claude-sach", 2000)
    (tmp_path / ".claude-science" / "projects").mkdir(parents=True)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    return tmp_path


def _plugin(goc, ten, *skill):
    d = goc / "plugins" / "synced" / "u_u" / ten
    for s in skill:
        (d / "skills" / s).mkdir(parents=True)
        (d / "skills" / s / "SKILL.md").write_text(f"---\nname: {s}\n---\n", encoding="utf-8")
    return d


def test_bien_moi_truong_thang(may, monkeypatch):
    monkeypatch.setenv(tmc.BIEN, str(may / ".claude"))
    assert tmc.thu_muc_cau_hinh() == may / ".claude"


def test_khong_co_bien_thi_lay_noi_dung_gan_nhat(may):
    """Tác vụ nền (launchd) không có biến môi trường của shell."""
    assert tmc.thu_muc_cau_hinh() == may / ".claude-sach"
    assert tmc.cac_thu_muc() == [may / ".claude-sach", may / ".claude"]


@pytest.mark.parametrize("gia_tri", ["/khong/co/that", ""])
def test_bien_hong_thi_khong_theo(may, monkeypatch, gia_tri):
    monkeypatch.setenv(tmc.BIEN, gia_tri)
    assert tmc.thu_muc_cau_hinh() == may / ".claude-sach"


def test_home_gia_khong_doc_cau_hinh_that(may, monkeypatch, tmp_path_factory):
    """Bài kiểm đặt HOME tạm mà biến còn trỏ cấu hình thật ⇒ phải theo HOME tạm."""
    khac = tmp_path_factory.mktemp("home-khac")
    monkeypatch.setenv(tmc.BIEN, str(may / ".claude-sach"))
    assert tmc.thu_muc_cau_hinh(khac) == khac / ".claude"
    assert tmc.cac_thu_muc(khac) == [khac / ".claude"]


def test_may_chi_co_mot_thu_muc(tmp_path, monkeypatch):
    monkeypatch.delenv(tmc.BIEN, raising=False)
    _cau_hinh(tmp_path, ".claude", 1000)
    assert tmc.cac_thu_muc(tmp_path) == [tmp_path / ".claude"]
    assert tmc.chua_cai_plugin_rieng(tmp_path) is False    # cấu hình mặc định mất sổ plugin là SỰ CỐ, không phải «kho mới»


def test_plugin_tai_khoan_lay_doi_moi_nhat(may):
    goc = may / ".claude-sach"
    _plugin(goc, "ebm", "cu")
    _plugin(goc, "ebm~g2", "cu")
    d10 = _plugin(goc, "ebm~g10", "moi")
    (goc / "plugins/synced/u_u/ebm~g10.meta.json").write_text("{}", encoding="utf-8")
    assert tmc.plugin_tai_khoan(goc) == {"ebm": d10}


MOC = {"plugin": {"a@m": {"so_skill": 3, "phien_ban": "1"}, "b@m": {"so_skill": 1, "phien_ban": "1"}}}


def test_kho_moi_chi_mot_dong_nhac_con_mat_that_van_do(may):
    m = _nap("kiem_plugin_day_du")
    assert m.REG == may / ".claude-sach/plugins/installed_plugins.json" and tmc.chua_cai_plugin_rieng()
    muc, do, vang = m.so_moc({}, MOC, True)
    assert (muc, do, len(vang)) == ("🟡", [], 1) and "a, b" in vang[0]
    muc, do, _ = m.so_moc({}, MOC, False)
    assert muc == "🔴" and len(do) == 2
    m.REG.parent.mkdir(parents=True)
    m.REG.write_text('{"plugins": {}}', encoding="utf-8")   # đã từng cài ở cấu hình này rồi mất ⇒ sự cố thật
    assert tmc.chua_cai_plugin_rieng() is False


def test_so_khai_kho_moi_gop_mot_dong(may):
    m = _nap("dong_bo_plugin_claude_codex")
    khai = {"plugin": {k: {"can_o_may": ["Mac"], "da_xac_nhan": True, "ly_do": "x"} for k in ("a@m", "b@m")}}
    do, vang, _ = m.doi_chieu({}, khai, "Mac", True)
    assert do == [] and len(vang) == 1 and "a, b" in vang[0]
    do, vang, _ = m.doi_chieu({}, khai, "Mac", False)
    assert len(do) == 2


def test_bao_cao_dem_ca_plugin_tai_khoan(may, monkeypatch, capsys):
    _plugin(may / ".claude-sach", "ebm", "s1", "s2")
    m = _nap("kiem_plugin_day_du")
    monkeypatch.setattr(m, "MOC", may / "khong-co.json")
    monkeypatch.setattr("sys.argv", ["x"])
    m.main()
    assert "1 plugin tài khoản, 2 skill" in capsys.readouterr().out
    assert m.do_ky_tu_can({})[1] == 2                 # ngân sách danh sách skill cũng phải tính chúng


def test_worker_nhan_plugin_tai_khoan(may):
    _plugin(may / ".claude-sach", "bio-research", "scvi-tools")
    sys.path.insert(0, str(TOOLS))
    from orchestrator import worker_inventory as wi
    goc = wi.WorkerInventory().provider_roots["bio-research"]
    assert [p.name for p in goc] == ["life-sciences", "bio-research"]


def test_noi_skill_vao_ca_hai_thu_muc(may, monkeypatch):
    m = _nap("dong_bo_skill_claude_codex")
    monkeypatch.setattr("sys.argv", ["x"])
    assert m.parse_args().dich == (may / ".claude-sach/skills", may / ".claude/skills")
    monkeypatch.setattr("sys.argv", ["x", "--claude-skills", str(may / "z")])
    assert m.parse_args().dich == (may / "z",)


def test_dem_su_dung_gop_ca_hai_noi(may):
    for ten, phien in ((".claude", "p1"), (".claude-sach", "p2")):
        (may / ten / "projects" / f"{phien}.jsonl").write_text(json.dumps({
            "type": "assistant", "timestamp": "2099-01-02", "sessionId": phien,
            "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}) + "\n", encoding="utf-8")
        os.utime(may / ten / "projects" / f"{phien}.jsonl", (4070908800 + 86400 * 3,) * 2)
    m = _nap("do_su_dung_cong_cu")
    assert set(m.dem_thang("2099-01")) == {"p1", "p2"}


# Dữ liệu RIÊNG của hệ (không phải cấu hình app) cố ý ở `~/.claude` — xem docstring thu_muc_claude.py.
_DUOC_GHI_CUNG = {"sync_memory.py", "canh_dung_luong_may.py"}
_DUNG_HOME_GIA = {"chot_hoi_quy_bai_hoc.py"}     # chốt hồi quy tự dựng HOME tạm qua biến `home`; `Path.home()` vẫn bị soi
_GHI_CUNG = re.compile(r"""(?:home\(\)|\bHOME\b|\bhome\b)\s*/\s*["']\.claude(?:["']\s*/\s*["'](?!ebm-|scheduled-tasks|skills-backup)|/)(?:plugins|skills|settings|commands|projects)""")


def test_khong_con_cho_nao_ghi_cung_thu_muc_cau_hinh():
    """Chỉ quét DÒNG MÃ (bỏ chú thích), bỏ các tệp kiểm: chúng dựng HOME giả."""
    sot = [f"{p.relative_to(TOOLS)}:{i}" for p in sorted(TOOLS.rglob("*.py"))
           if not p.name.startswith("test_") and p.name not in _DUOC_GHI_CUNG
           for i, dong in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
           if not dong.lstrip().startswith("#") and (m := _GHI_CUNG.search(dong))
           and not (p.name in _DUNG_HOME_GIA and m[0].startswith("home /"))]
    assert sot == [], "dùng thu_muc_claude.thu_muc_cau_hinh() thay vì ghi cứng ~/.claude"


def test_mau_do_ghi_cung_bat_dung_dong():
    for co in ('Path.home() / ".claude" / "skills"', 'HOME / ".claude/plugins/x"', 'home / ".claude" / "projects"'):
        assert _GHI_CUNG.search(co), co
    for khong in ('Path.home() / ".claude" / "ebm-khoa"', 'Path.home() / ".claude" / "scheduled-tasks"', 'REPO / ".claude/settings.json"'):
        assert not _GHI_CUNG.search(khong), khong
