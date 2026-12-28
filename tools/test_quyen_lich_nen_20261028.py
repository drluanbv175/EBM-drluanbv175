"""Quyền cho lượt lịch nền (28/10/2026, BH173).

Sự cố: gói tuần W44 (kỳ 26/10/2026) không có — lượt lịch chạy ở chế độ quyền «default», `python3 tools/tu_de_xuat_viec.py`
đòi duyệt, không ai bấm ⇒ lượt bị cắt ngang sau 73 giây mà bộ lập lịch vẫn ghi «succeeded». 16/17 lệnh của gói tuần chưa được
phép. Bác sĩ chọn «khai đúng lệnh»: `sync/quyen-lich-nen.json` (đi qua git) → `tools/quyen_lich_nen.py --ap-dung` áp vào
`.claude/settings.local.json`; giác quan báo TRƯỚC khi lượt hỏng.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import quyen_lich_nen as Q  # noqa: E402

SKILL_MAU = """Bước 1: `python3 tools/a.py --json-report state/tuan.json`
Bước 2: `python3 tools/b.py --queue queue/tuan-<W>.md --unpaywall` rồi `python3 tools/a.py --json-report state/tuan.json`
Cho bác sĩ: `python3 tools/c.py --ap-dung`
Không phải lệnh: `EBM-Dashboards/x.json` · `--queue`
"""

KHAI_MAU = {
    "nen_tang": "darwin",
    "tac_vu": {
        "tv-mau": {
            "lenh": ["python3 tools/a.py --json-report state/tuan.json", "python3 tools/b.py --queue queue/tuan-* --unpaywall"],
            "khong_chay": ["python3 tools/c.py --ap-dung"],
            "ghi": ["queue/**"],
        }
    },
}


def _goc(tmp_path: Path, skill: str = SKILL_MAU, khai: dict | None = None, settings: dict | None = None) -> Path:
    (tmp_path / "sync" / "scheduled-tasks" / "tv-mau").mkdir(parents=True)
    (tmp_path / "sync" / "scheduled-tasks" / "tv-mau" / "SKILL.md").write_text(skill, encoding="utf-8")
    (tmp_path / "sync" / "quyen-lich-nen.json").write_text(json.dumps(khai or KHAI_MAU), encoding="utf-8")
    if settings is not None:
        (tmp_path / ".claude").mkdir()
        (tmp_path / ".claude" / "settings.local.json").write_text(json.dumps(settings), encoding="utf-8")
    return tmp_path


def test_tach_lenh_trong_backtick_bo_trung():
    assert Q.lenh_trong_skill(SKILL_MAU) == [
        "python3 tools/a.py --json-report state/tuan.json",
        "python3 tools/b.py --queue queue/tuan-<W>.md --unpaywall",
        "python3 tools/c.py --ap-dung",
    ]


def test_tham_so_khop_dau_sao_nhung_khong_noi_rong():
    assert Q.duoc_phu("python3 tools/b.py --queue queue/tuan-<W>.md --unpaywall", ["python3 tools/b.py --queue queue/tuan-* --unpaywall"])
    assert not Q.duoc_phu("python3 tools/b.py --queue queue/tuan-<W>.md", ["python3 tools/b.py --queue queue/tuan-* --unpaywall"])
    assert not Q.duoc_phu("python3 tools/b.py --ap-dung", ["python3 tools/b.py"])


def test_quy_tac_may_dung_cu_phap_claude_code(tmp_path):
    q = Q.quy_tac_may(KHAI_MAU, tmp_path)
    assert "Bash(python3 tools/b.py --queue queue/tuan-* --unpaywall)" in q
    assert f"Edit(//{str(tmp_path).lstrip('/')}/queue/**)" in q
    assert not any("c.py" in x for x in q), "lệnh `khong_chay` (chỉ in cho bác sĩ) không được vào allow"


def test_lenh_moi_trong_skill_chua_khai_thi_bao(tmp_path):
    goc = _goc(tmp_path, SKILL_MAU + "Bước 3: `python3 tools/moi.py`\n", settings={"permissions": {"allow": []}})
    kq = Q.kiem(goc, nen_tang="darwin")
    assert kq["thieu_khai"] == [("tv-mau", "python3 tools/moi.py")]


def test_may_chua_ap_thi_bao_va_ap_dung_chi_them_dung_muc_khai(tmp_path):
    goc = _goc(tmp_path, settings={"permissions": {"allow": ["Bash(git status)"], "deny": ["Bash(rm *)"]}, "khac": 1})
    st = goc / ".claude" / "settings.local.json"
    assert len(Q.kiem(goc, nen_tang="darwin")["thieu_may"]) == 3
    assert Q.ap_dung(goc) == 3
    d = json.loads(st.read_text(encoding="utf-8"))
    assert d["permissions"]["allow"][0] == "Bash(git status)" and d["permissions"]["deny"] == ["Bash(rm *)"] and d["khac"] == 1
    assert len(list(st.parent.glob("settings.local.json.bak-quyen-lich-*"))) == 1
    assert Q.kiem(goc, nen_tang="darwin") == {"khong_do": [], "thieu_khai": [], "thieu_may": [], "thieu_thu": [], "sai_che_do": [], "cho_bo_xet": []}
    assert Q.ap_dung(goc) == 0, "chạy lại không được thêm trùng"
    assert len(list(st.parent.glob("settings.local.json.bak-quyen-lich-*"))) == 1, "không có gì để thêm thì không sao lưu"


@pytest.mark.parametrize("settings, nen_tang", [(None, "darwin"), ({"permissions": {"allow": []}}, "win32")])
def test_khong_do_duoc_khong_bao_gio_la_du(tmp_path, settings, nen_tang):
    goc = _goc(tmp_path, settings=settings)
    kq = Q.kiem(goc, nen_tang=nen_tang)
    assert kq["khong_do"] and kq["thieu_may"] == []


@pytest.mark.parametrize("kq, ma", [
    ({"khong_do": [], "thieu_khai": [], "thieu_may": []}, 0),
    ({"khong_do": [], "thieu_khai": [("tv", "python3 tools/moi.py")], "thieu_may": []}, 1),
    ({"khong_do": [], "thieu_khai": [], "thieu_may": ["Bash(python3 tools/a.py)"]}, 1),
    ({"khong_do": ["không đọc được settings.local.json"], "thieu_khai": [], "thieu_may": []}, 2),
])
def test_ma_thoat(monkeypatch, kq, ma):
    monkeypatch.setattr(Q, "kiem", lambda: kq)
    assert Q.main([]) == ma


# ── trên repo thật ───────────────────────────────────────────────────────────────────────────────────────────────────────


def test_moi_lenh_cua_tac_vu_lich_da_khai_tren_repo():
    """Thêm lệnh vào SKILL.md của tác vụ lịch mà quên khai ⇒ đỏ ở đây (lượt lịch sẽ bị cắt ngang)."""
    kq = Q.kiem(REPO, nen_tang="__khong_doi_chieu_may__")
    assert kq["thieu_khai"] == [], kq["thieu_khai"]


def test_khai_khong_chua_lenh_ghi_quyet_dinh_thay_bac_si():
    khai = json.loads((REPO / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))
    cam = ("ap_dung_de_xuat_watchlist", "ghi_vuot_qua_da_xet", "approve_gate", "nap_endnote", "manage_ledger",
           "ingest_dashboard", "ghi_duyet_the_tuan")
    # 14/11/2026: bước 0 tiền kiểm của lượt tháng chạy `quyen_lich_nen` dạng CHỈ ĐỌC (đo quyền, không ghi settings). Luật cũ cấm
    # mọi lệnh chứa tên công cụ; nay chỉ cho đúng hai dạng chỉ-đọc (fullmatch, không cờ nào khác) — `--ap-dung` (ghi cấu hình
    # máy) vẫn bị cấm ở assert dưới lẫn ở mẫu này.
    qln_chi_doc = re.compile(r"python3 tools/quyen_lich_nen\.py(?: --tac-vu [A-Za-z0-9,_-]+)?")
    for ten, tv in khai["tac_vu"].items():
        for c in [*tv["lenh"], *tv.get("lenh_thu", [])]:
            assert not any(x in c for x in cam), f"{ten}: lệnh ghi quyết định/cấu hình không được khai cho lượt lịch: {c}"
            assert "quyen_lich_nen" not in c or qln_chi_doc.fullmatch(c), f"{ten}: quyen_lich_nen chỉ được dạng chỉ-đọc: {c}"
            assert "--ap-dung" not in c, f"{ten}: {c}"


def test_bang_tu_de_xuat_co_noi_giac_quan_quyen_lich():
    dong = [d for d in (REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines()
            if "_qln.kiem()" in d and not d.lstrip().startswith("#")]
    assert dong, "giác quan quyền lượt lịch không được gọi trong tu_de_xuat_viec.py (BH41: công cụ không ai gọi thì không tồn tại)"


def test_liet_ke_phai_sinh_cu_tra_ten_tep(tmp_path):
    import tu_de_xuat_viec as T
    (tmp_path / "derivatives").mkdir()
    (tmp_path / "WebDashboard_EBM_VanDeCuThe_X_20261028.html").write_text("<html></html>", encoding="utf-8")
    ds = T.liet_ke_dashboard_phai_sinh_loi_thoi(tmp_path)
    assert [f.name for f in ds] == ["WebDashboard_EBM_VanDeCuThe_X_20261028.html"]
    assert T.dem_dashboard_phai_sinh_loi_thoi(tmp_path) == 1


# ── 12/12/2026 — vòng tự thi công YC-12: vùng ghi worktree ngoài OneDrive + đầu lệnh venv/env ──────────────────────────
def test_vung_ghi_worktree_giu_dau_nga_va_them_read(tmp_path):
    khai = {"nen_tang": "darwin", "tac_vu": {"tv-mau": {"lenh": [], "ghi": ["state/**", "~/.ebm-worktrees/tu-thi-cong-*/**"]}}}
    q = Q.quy_tac_may(khai, tmp_path)
    assert "Edit(~/.ebm-worktrees/tu-thi-cong-*/**)" in q and "Read(~/.ebm-worktrees/tu-thi-cong-*/**)" in q
    assert f"Edit(//{str(tmp_path).lstrip('/')}/state/**)" in q
    assert not any("//" in x and ".ebm-worktrees" in x for x in q), "vùng ~/ không được ghép vào thư mục làm việc"


@pytest.mark.parametrize("g", ["~/.ebm-secrets/**", "~/.claude/**", "~/Library/CloudStorage/**", "/etc/**",
                               "~/.ebm-worktrees/../.ebm-secrets/**", "../ngoai/**"])
def test_vung_ghi_ngoai_pham_vi_khong_bao_gio_cap_va_bi_bao(tmp_path, g):
    khai = {"nen_tang": "darwin", "tac_vu": {"tv-mau": {"lenh": [], "ghi": [g]}}}
    assert Q.quy_tac_may(khai, tmp_path) == []
    goc = _goc(tmp_path, skill="không lệnh\n", khai=khai)
    assert ("tv-mau", f"ghi: {g}") in Q.kiem(goc, nen_tang="__khong_doi_chieu_may__")["thieu_khai"]


def test_do_lenh_dau_venv_bat_ky_va_env():
    vb = ("`~/.ebm-venv/bin/ruff check ~/.ebm-worktrees/tu-thi-cong-<ngày>/a.py` · "
          "`env EBM_WORKSPACE_ROOT=<thư mục> git -C x commit -m \"<t>\"` · `~/.ebm-venv/bin/python`")
    assert Q.lenh_trong_skill(vb) == ["~/.ebm-venv/bin/ruff check ~/.ebm-worktrees/tu-thi-cong-<ngày>/a.py",
                                      "env EBM_WORKSPACE_ROOT=<thư mục> git -C x commit -m \"<t>\""]


def test_khong_tac_vu_lich_nao_duoc_tu_thi_cong():
    """23/12/2026: vòng tự thi công chỉ chạy khi bác sĩ đã xác thực khuyến nghị ⇒ không lượt lịch nào được khai lệnh thi công,
    đẩy nhánh, mở hay gộp PR, hoặc ghi vào worktree ngoài thư mục làm việc."""
    so = json.loads((REPO / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))["tac_vu"]
    cam = ("tu-thi-cong", " push ", "gh pr create", "gh pr merge", "--no-verify", "approve_gate", "so_khoa")
    for ten, tv in so.items():
        assert not [c for c in [*tv["lenh"], *tv.get("lenh_thu", [])] if any(x in c for x in cam)], ten
        assert not [g for g in tv.get("ghi", []) if g.startswith("~")], ten


# ───────────── Lệnh của phần chạy thử (24/12/2026) ─────────────
def _khai_thu(**kw):
    k = json.loads(json.dumps(KHAI_MAU))
    k["tac_vu"]["tv-mau"]["lenh_thu"] = ["python3 tools/thu.py *"]
    k["tac_vu"]["tv-mau"].update(kw)
    return k


def _chay_main(goc, monkeypatch, capsys, *co):
    that = Q.kiem
    with monkeypatch.context() as m:
        m.setattr(Q, "kiem", lambda **k: that(goc, nen_tang="darwin", **k))
        ma = Q.main([*co])
    return ma, capsys.readouterr().out


def test_lenh_thu_chua_ap_thi_chi_bo_phan_thu_khong_dung_luot(tmp_path, monkeypatch, capsys):
    skill = SKILL_MAU + "Phần thử: `python3 tools/thu.py chay --so <n>`\n"
    goc = _goc(tmp_path, skill, _khai_thu(), {"permissions": {"allow": []}})
    kq = Q.kiem(goc, nen_tang="darwin")
    assert kq["thieu_khai"] == [] and kq["thieu_thu"] == ["Bash(python3 tools/thu.py *)"] and "Bash(python3 tools/thu.py *)" not in kq["thieu_may"]
    chinh = [q for q in Q.quy_tac_may(_khai_thu(), goc) if "thu.py" not in q]
    (goc / ".claude" / "settings.local.json").write_text(json.dumps({"permissions": {"allow": chinh}}), encoding="utf-8")
    for co in ((), ("--im-khi-on",)):
        ma, chu = _chay_main(goc, monkeypatch, capsys, *co)
        assert ma == 0 and "🟡 LỆNH LƯỢT THỬ CHƯA ĐƯỢC PHÉP" in chu and "🔴" not in chu
    assert Q.ap_dung(goc) == 1                                                   # bác sĩ chạy --ap-dung thì lệnh thử cũng được thêm
    ma, chu = _chay_main(goc, monkeypatch, capsys)
    assert ma == 0 and "🟡" not in chu and "🟢 Mọi lệnh của lượt lịch" in chu


def test_lenh_chinh_chua_ap_van_dung_luot_du_co_lenh_thu(tmp_path, monkeypatch, capsys):
    goc = _goc(tmp_path, SKILL_MAU, _khai_thu(), {"permissions": {"allow": ["Bash(python3 tools/thu.py *)"]}})
    ma, chu = _chay_main(goc, monkeypatch, capsys)
    assert ma == 1 and "🔴" in chu
    (goc / ".claude" / "settings.local.json").write_text('{"permissions": {"allow": []}}', encoding="utf-8")
    trung = _khai_thu(lenh=[*KHAI_MAU["tac_vu"]["tv-mau"]["lenh"], "python3 tools/thu.py *"])    # đã là lệnh chính thì không được lùi thành lệnh thử
    kq = Q.kiem(goc, trung, nen_tang="darwin")
    assert "Bash(python3 tools/thu.py *)" in kq["thieu_may"] and kq["thieu_thu"] == []


def test_lenh_thu_ghep_van_bi_bao(tmp_path):
    goc = _goc(tmp_path, SKILL_MAU, _khai_thu(lenh_thu=["python3 tools/thu.py a && python3 tools/thu.py b"]), {"permissions": {"allow": []}})
    assert any("thu.py a && " in c for _, c in Q.kiem(goc, nen_tang="darwin")["thieu_khai"])
