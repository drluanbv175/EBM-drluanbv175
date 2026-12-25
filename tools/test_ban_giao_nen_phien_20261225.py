# -*- coding: utf-8 -*-
"""Nén phiên không bắt bác sĩ chờ vô ích và không làm mất lời bác sĩ (BH209, 25/12/2026).

Hai nguồn chờ đo được: bản tóm tắt chép lại quá nhiều chữ, và hook nặng chạy lại ở mỗi lần nén. Chạy: pytest tools/<tệp này>."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
NHAC = "<system-reminder>\nAuto-fix đang bật, đừng coi là lời bác sĩ\n</system-reminder>\n\n"
NGUOI = {"kind": "human"}


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


BG = _nap("_t_ban_giao_nen", "ban_giao_nen_phien.py")
XC = _nap("_t_guong_cloud_nen", "xuat_trang_thai_cloud.py")


def _user(luc, noi, **them):
    return {"type": "user", "timestamp": luc, "message": {"role": "user", "content": noi}, **them}


def _cho(luc, noi, goc=NGUOI):
    return {"type": "attachment", "timestamp": luc,
            "attachment": {"type": "queued_command", "prompt": noi, "commandMode": "prompt", "origin": goc}}


def _moc(luc, giay):
    return {"type": "system", "subtype": "compact_boundary", "timestamp": luc, "compactMetadata": {"durationMs": giay * 1000}}


def _hook(ten, giay, loai="hook_success", nguon="compact"):
    return {"type": "attachment", "timestamp": "2026-12-25T03:00:00Z",
            "attachment": {"type": loai, "hookName": f"SessionStart:{nguon}", "command": ten, "durationMs": giay * 1000}}


@pytest.fixture
def nhat_ky(tmp_path, monkeypatch):
    """Nhật ký phiên giả có đủ kiểu dòng thật: bốn tin bác sĩ, hai bản tóm tắt, và những dòng KHÔNG phải lời bác sĩ."""
    monkeypatch.setenv("EBM_BAN_GIAO_DIR", str(tmp_path / "ban-giao"))
    dong = [
        _user("2026-12-25T01:00:00Z", "Kiểm tra toàn diện giúp tôi", origin=NGUOI),
        _user("2026-12-25T01:01:00Z", [{"type": "text", "text": NHAC + "PR đang đỏ"}], origin=NGUOI),
        _user("2026-12-25T01:02:00Z", [{"type": "tool_result", "tool_use_id": "t", "content": "kết quả công cụ"}],
              toolUseResult={"origin": {"kind": "human"}}),   # công cụ đọc nhật ký khác: có chữ human mà không phải tin gõ
        _user("2026-12-25T01:02:30Z", "tin của phiên khác", origin={"kind": "peer", "gui_toi": "human"}),
        _user("2026-12-25T01:03:00Z", "[Image: original 10x10]", isMeta=True, origin=NGUOI),
        _user("2026-12-25T01:04:00Z", "Tool loaded.", origin=NGUOI),
        _user("2026-12-25T01:05:00Z", NHAC, origin=NGUOI),
        _user("2026-12-25T02:00:00Z", "BẢN TÓM TẮT MỘT", isCompactSummary=True),
        _cho("2026-12-25T02:10:00Z", "Nén phiên\nsao quá lâu"),
        _cho("2026-12-25T02:11:00Z", "<task-notification> xong", {"kind": "task-notification", "gui_toi": "human"}),
        _cho("2026-12-25T02:12:00Z", [{"type": "text", "text": NHAC + "Hãy xử lí tối ưu"}, {"type": "image"}]),
        _user("2026-12-25T03:00:00Z", "BẢN TÓM TẮT HAI", isCompactSummary=True),
    ]
    tep = tmp_path / "phien.jsonl"
    tep.write_text("\n".join(json.dumps(d, ensure_ascii=False) for d in dong) + '\n{"human" dòng hỏng\n', encoding="utf-8",
                   newline="\n")
    return tep


def test_chi_nhan_loi_bac_si_va_giu_nguyen_van(nhat_ky):
    tin, tom = BG.doc_nhat_ky(nhat_ky)
    assert [v for _, v in tin] == ["Kiểm tra toàn diện giúp tôi", "PR đang đỏ", "Nén phiên\nsao quá lâu", "Hãy xử lí tối ưu\n[image]"]
    assert [v for _, v in tom] == ["BẢN TÓM TẮT MỘT", "BẢN TÓM TẮT HAI"]


def test_truoc_nen_chep_ra_tep_roi_moi_noi_la_da_chep(nhat_ky, tmp_path):
    van = BG.truoc_nen({"transcript_path": str(nhat_ky), "session_id": "ab-12"})
    noi = tmp_path / "ban-giao" / "ab-12"
    tep = noi / "TIN-BAC-SI.md"
    chu = tep.read_text(encoding="utf-8")
    assert "Nén phiên\nsao quá lâu" in chu and "Auto-fix" not in chu and "tóm tắt một" not in chu.lower()
    assert len(re.findall(r"(?m)^## \d+\. ", chu)) == 4
    assert "TỐI ĐA 15.000 ký tự" in van and "nguyên văn 4 tin" in van and str(tep) in van
    tom = sorted(noi.glob("TOM-TAT-*.md"))
    assert [t.read_text(encoding="utf-8").strip() for t in tom] == ["BẢN TÓM TẮT MỘT", "BẢN TÓM TẮT HAI"]
    assert str(tom[-1]) in van and str(tom[0]) not in van


@pytest.mark.parametrize("du_lieu", [{}, {"transcript_path": "/khong/co/tep.jsonl"}, {"transcript_path": None}])
def test_khong_chep_duoc_thi_khong_noi_la_da_chep(du_lieu, tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_BAN_GIAO_DIR", str(tmp_path / "ban-giao"))
    van = BG.truoc_nen(du_lieu)
    assert "TỐI ĐA" in van and "yêu cầu còn hiệu lực" in van
    assert "chép nguyên văn" not in van and "TIN-BAC-SI" not in van and "lần nén trước còn nguyên" not in van


def test_khong_ghi_duoc_thu_muc_thi_khong_noi_la_da_chep(nhat_ky, tmp_path, monkeypatch):
    (tmp_path / "la-tep").write_text("x", encoding="utf-8")
    monkeypatch.setenv("EBM_BAN_GIAO_DIR", str(tmp_path / "la-tep"))
    van = BG.truoc_nen({"transcript_path": str(nhat_ky), "session_id": "ab-12"})
    assert "TỐI ĐA" in van and "chép nguyên văn" not in van


def test_tin_qua_dai_thi_cat_va_noi_ro(nhat_ky, tmp_path):
    with open(nhat_ky, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(_user("2026-12-25T04:00:00Z", "a" * (BG.TRAN_MOT_TIN + 7), origin=NGUOI)) + "\n")
    BG.truoc_nen({"transcript_path": str(nhat_ky), "session_id": "ab-12"})
    chu = (tmp_path / "ban-giao" / "ab-12" / "TIN-BAC-SI.md").read_text(encoding="utf-8")
    assert f"[đã cắt: tin dài {BG.TRAN_MOT_TIN + 7} ký tự]" in chu and "a" * (BG.TRAN_MOT_TIN + 1) not in chu


def test_chi_giu_muoi_ban_tom_tat_va_khong_dung_tep_khac(nhat_ky, tmp_path):
    with open(nhat_ky, "a", encoding="utf-8", newline="\n") as f:
        for i in range(12):
            f.write(json.dumps(_user(f"2026-12-26T01:{i:02d}:00Z", f"bản {i}", isCompactSummary=True), ensure_ascii=False) + "\n")
    noi = tmp_path / "ban-giao" / "ab-12"
    noi.mkdir(parents=True)
    (noi / "ghi-chu-rieng.md").write_text("giữ", encoding="utf-8")
    (noi / "TOM-TAT-20200101-000000.md").write_text("rất cũ", encoding="utf-8")
    BG.truoc_nen({"transcript_path": str(nhat_ky), "session_id": "ab-12"})
    con = sorted(noi.glob("TOM-TAT-*.md"))
    assert [t.read_text(encoding="utf-8").strip() for t in con] == [f"bản {i}" for i in range(2, 12)]
    assert (noi / "ghi-chu-rieng.md").read_text(encoding="utf-8") == "giữ"


def test_ma_phien_la_khong_thoat_khoi_thu_muc(nhat_ky, tmp_path):
    BG.truoc_nen({"transcript_path": str(nhat_ky), "session_id": "../../ngoai"})
    assert (tmp_path / "ban-giao" / "ngoai" / "TIN-BAC-SI.md").exists() and not (tmp_path.parent / "ngoai").exists()


def test_do_nen_cong_thoi_gian_viet_va_hook_lau_nhat(tmp_path):
    goc = tmp_path / "projects" / "x"
    goc.mkdir(parents=True)
    dong = [_moc("2026-12-25T03:00:00Z", 200), _hook("Gương Cloud", 60, "hook_cancelled"), _hook("Hòm việc", 1),
            _user("2026-12-25T03:00:00Z", "x" * 40_000, isCompactSummary=True), _hook("soi SessionStart:compact lúc mở phiên", 90, nguon="startup"),
            _moc("2026-12-25T04:00:00Z", 100), _hook("Hòm việc", 3), _user("2026-12-25T04:00:00Z", "y" * 20_000, isCompactSummary=True),
            _moc("2020-01-01T00:00:00Z", 9999)]
    (goc / "p.jsonl").write_text("\n".join(json.dumps(d) for d in dong) + "\n", encoding="utf-8", newline="\n")
    (goc / "subagents").mkdir()
    (goc / "subagents" / "con.jsonl").write_text(json.dumps(_moc("2026-12-25T03:00:00Z", 5)) + "\n", encoding="utf-8", newline="\n")
    kq = BG.do_nen([tmp_path / "projects"], 10, bay_gio=1798200000.0)
    assert (kq["so_lan"], kq["so_phien"]) == (2, 1)
    assert kq["cho"] == pytest.approx((260 + 103) / 2) and kq["viet"] == 150 and kq["hook"] == pytest.approx(31.5)
    assert kq["dai"] == 30_000 and kq["tong_gio"] == pytest.approx(363 / 3600)
    assert kq["theo_hook"] == [("Gương Cloud", 60.0, 1, 1), ("Hòm việc", 2.0, 2, 0)]


def test_do_nen_doc_nhat_ky_o_thu_muc_cau_hinh_dang_dung(tmp_path, monkeypatch):
    """Tên thư mục cấu hình đổi được (máy này đã đổi một lần) ⇒ không ghi cứng; nhật ký cũ ở `~/.claude` vẫn đếm."""
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    for ten in (".claude-doi-moi/projects", ".claude-doi-moi/sessions", ".claude/projects"):
        (tmp_path / ten).mkdir(parents=True)
    assert BG.thu_muc_nhat_ky(tmp_path) == [tmp_path / ".claude-doi-moi" / "projects", tmp_path / ".claude" / "projects"]
    shutil.rmtree(tmp_path / ".claude" / "projects")
    assert BG.thu_muc_nhat_ky(tmp_path) == [tmp_path / ".claude-doi-moi" / "projects"]


def test_do_nen_khong_co_lan_nao_thi_noi_chua_do_duoc(tmp_path, capsys):
    BG.in_do(BG.do_nen([tmp_path], 10), 10)
    assert "chưa đo được" in capsys.readouterr().out


# ───────────────────────── hook trong git ─────────────────────────
def _tim_bash() -> str | None:
    for c in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files\Git\usr\bin\bash.exe"):
        if os.name == "nt" and Path(c).exists():
            return c
    return None if os.name == "nt" else shutil.which("bash")


@pytest.mark.skipif(_tim_bash() is None, reason="không có bash")
def test_lenh_hook_precompact_chay_that_va_luon_ma_0(nhat_ky, tmp_path):
    d = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))
    lenh = [h for g in d["hooks"]["PreCompact"] for h in g["hooks"]]
    assert len(lenh) == 1 and lenh[0]["timeout"] <= 30
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(REPO), EBM_BAN_GIAO_DIR=str(tmp_path / "bg2"))
    for vao, mong in ((json.dumps({"transcript_path": str(nhat_ky), "session_id": "p1"}), "nguyên văn 4 tin"), ("không phải JSON", "TỐI ĐA")):
        r = subprocess.run([_tim_bash(), "-c", lenh[0]["command"]], input=vao.encode("utf-8"), capture_output=True, env=env, timeout=60)
        assert r.returncode == 0 and mong in r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    assert (tmp_path / "bg2" / "p1" / "TIN-BAC-SI.md").exists()


def _chay_luc(nhom: dict, nguon: str) -> bool:
    """Nhóm hook có chạy ở nguồn này không: không matcher ⇒ mọi nguồn; có ⇒ khớp trọn một tên trong danh sách."""
    m = nhom.get("matcher")
    return not m or m == "*" or re.fullmatch(m, nguon) is not None


def test_luc_nen_chi_chay_cong_cu_doc_nhanh_con_mo_phien_thi_du():
    d = json.loads((REPO / "sync" / "hooks-sessionstart.json").read_text(encoding="utf-8"))
    def cong_cu(nguon):
        return {re.search(r"tools/(\w+)\.py", h["command"]).group(1) for g in d["SessionStart"] if _chay_luc(g, nguon) for h in g["hooks"]}
    assert cong_cu("compact") == {"canh_dia_onedrive", "canh_mang_vpn", "canh_dung_luong_may"}
    for nguon in ("startup", "resume", "clear", "fork"):
        assert len(cong_cu(nguon)) == 15 and {"tu_sua_chua", "hom_viec_mot_cua", "xuat_trang_thai_cloud"} <= cong_cu(nguon)


# ───────────────────────── gương Cloud sinh ở nền ─────────────────────────
def test_guong_cloud_phong_nen_roi_tra_ngay(tmp_path, monkeypatch):
    monkeypatch.setattr(XC, "DASH", tmp_path)
    lenh, khoa = [], tmp_path / "khoa" / "g.khoa"
    t0 = time.monotonic()
    assert XC.phong_nen(lenh.append, khoa) == "da_phong" and khoa.exists()
    assert time.monotonic() - t0 < 5
    assert lenh[0][1:] == [str(TOOLS / "xuat_trang_thai_cloud.py"), "--im-khi-on", "--trong-nen"]
    assert XC.phong_nen(lenh.append, khoa) == "dang_chay" and len(lenh) == 1


def test_guong_cloud_phong_hong_thi_nha_khoa_thieu_du_lieu_thi_khong_phong(tmp_path, monkeypatch):
    khoa = tmp_path / "g.khoa"

    def hong(_lenh):
        raise OSError("không tạo được tiến trình")
    monkeypatch.setattr(XC, "DASH", tmp_path)
    assert XC.phong_nen(hong, khoa) == "loi_phong" and not khoa.exists()
    monkeypatch.setattr(XC, "DASH", tmp_path / "khong-co")
    assert XC.phong_nen(hong, khoa) == "khong_du_lieu" and not khoa.exists()


def test_luot_nen_sinh_guong_that_va_luon_nha_khoa(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(XC, "DASH", tmp_path)
    monkeypatch.setattr(XC, "TEP_KHOA_NEN", tmp_path / "g.khoa")
    da_goi = []
    monkeypatch.setattr(XC, "_xuat", lambda a: da_goi.append(a.im_khi_on) or 0)
    monkeypatch.setattr(XC, "phong_nen", lambda: "da_phong")
    monkeypatch.setattr(sys, "argv", ["xuat_trang_thai_cloud.py", "--nen"])
    assert XC.main() == 0 and da_goi == []
    (tmp_path / "g.khoa").write_text("1", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["xuat_trang_thai_cloud.py", "--im-khi-on", "--trong-nen"])
    assert XC.main() == 0 and da_goi == [True] and not (tmp_path / "g.khoa").exists()


def test_may_khong_co_du_lieu_van_bao_trang_nhu_truoc(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(XC, "DASH", tmp_path / "khong-co")
    monkeypatch.setattr(XC, "TEP_KHOA_NEN", tmp_path / "g.khoa")
    monkeypatch.setattr(sys, "argv", ["xuat_trang_thai_cloud.py", "--nen"])
    assert XC.main() == 2 and "KHÔNG GHI" in capsys.readouterr().out and not (tmp_path / "g.khoa").exists()
