#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rào cấm agent bị mất thì hòm việc phải nói (28/12/2026): `khoa_quyen_agent.canh()` đo, `giac_quan_rao_cam` báo, máy không tự bật lại."""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import hom_viec_mot_cua as HV  # noqa: E402
import khoa_quyen_agent as K  # noqa: E402
import nguyen_tac_duyet as N  # noqa: E402
import tu_de_xuat_viec as T  # noqa: E402

LENH_BAT = "python3 tools/khoa_quyen_agent.py --ap-dung"


@pytest.fixture()
def nha(tmp_path, monkeypatch):
    """Máy giả: hai hồ sơ Claude có phiên chạy, một thư mục `.claude-*` của phần mềm khác cũng có settings.json."""
    for b in ("CLAUDE_CONFIG_DIR", *K.BIEN_AGENT):
        monkeypatch.delenv(b, raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setattr(K.time, "sleep", lambda s: None)
    monkeypatch.setattr(T, "_GIAC_QUAN_CHET", [])
    monkeypatch.setattr(T, "_SO_GIAC_QUAN", {"chay": 0})
    for t in (".claude", ".claude-sach"):
        (tmp_path / t / "projects").mkdir(parents=True)
        _ghi(tmp_path, {"theme": "dark"}, t)
    (tmp_path / ".claude-phan-mem-khac").mkdir()
    return tmp_path


def _tep(nha, t=".claude"):
    return nha / t / "settings.json"


def _ghi(nha, st, t=".claude"):
    _tep(nha, t).write_text(st if isinstance(st, str) else json.dumps(st), encoding="utf-8", newline="\n")


def _doc(nha, t=".claude"):
    return json.loads(_tep(nha, t).read_text(encoding="utf-8"))


@pytest.fixture()
def da_bat(nha):
    assert K.main(["--ap-dung"]) == 0
    _ghi(nha, {"khong_phai": "claude"}, ".claude-phan-mem-khac")   # xuất hiện SAU khi bật: không phải nơi mất rào
    return nha


def _dong(monkeypatch=None):
    return T.giac_quan_rao_cam(K.canh)


# ───────────── không có gì để báo ─────────────
def test_chua_bat_lan_nao_thi_im(nha):
    assert K.canh() == {"muc": "chua_bat", "thieu": {}, "hong": []}
    assert _dong() == [] and T._GIAC_QUAN_CHET == [] and T._SO_GIAC_QUAN["chay"] == 1


def test_rao_con_du_thi_im_ke_ca_khi_phan_mem_khac_co_thu_muc_giong_ten(da_bat):
    assert K.canh()["muc"] == "du" and _dong() == [] and T._GIAC_QUAN_CHET == []


def test_bac_si_da_go_thi_thoi_nhac(da_bat):
    assert K.main(["--go"]) == 0
    assert not K.dich_hook().exists()
    assert K.canh()["muc"] == "chua_bat" and _dong() == []


# ───────────── mất rào: mỗi cách mất một dòng đúng chỗ ─────────────
def _mot_dong(phai_co: str, uu: int = 1):
    ds = _dong()
    assert len(ds) == 1 and T._GIAC_QUAN_CHET == []
    dong = ds[0]
    assert dong[:2] == (uu, "👤") and dong[4]["tham_quyen"] == ["TQ-09"] and phai_co in dong[2], dong[2]
    return dong


def test_ung_dung_ghi_de_cai_dat_thi_bao_va_khong_tu_bat_lai(da_bat):
    _ghi(da_bat, {"theme": "dark"}, ".claude-sach")
    truoc = {p: p.read_bytes() for p in da_bat.rglob("*") if p.is_file()}
    dong = _mot_dong("~/.claude-sach không còn luật cấm nào, không có chốt chặn lệnh")
    assert dong[3] == LENH_BAT and "~/.claude không" not in dong[2]
    assert {p: p.read_bytes() for p in da_bat.rglob("*") if p.is_file()} == truoc       # chỉ đo, không ghi gì


def test_thieu_mot_luat_cam_cung_bao(da_bat):
    st = _doc(da_bat)
    st["permissions"]["deny"].remove("Edit(//**/approval_ledger*.json)")
    _ghi(da_bat, st)
    _mot_dong("~/.claude thiếu 1/6 luật cấm")


def test_mat_rieng_chot_chan_lenh_cung_bao(da_bat):
    st = _doc(da_bat)
    del st["hooks"]
    _ghi(da_bat, st)
    dong = _mot_dong("~/.claude không có chốt chặn lệnh")
    assert "luật cấm nào" not in dong[2]


def test_chot_bi_doi_thanh_lenh_rong_cung_bao(da_bat):
    st = _doc(da_bat)
    st["hooks"]["PreToolUse"][0]["hooks"][0]["command"] = f"true # {K.TEN_HOOK}"
    _ghi(da_bat, st)
    _mot_dong("chốt chặn lệnh đã bị đổi")


def test_tat_chung_moi_chot_cung_bao(da_bat):
    _ghi(da_bat, {**_doc(da_bat), "disableAllHooks": True})
    _mot_dong("mọi chốt đang bị tắt chung")


def test_mat_kich_ban_thi_chot_chay_rong_nen_phai_bao(da_bat):
    K.dich_hook().unlink()
    _mot_dong("~/.ebm-khoa-quyen không còn kịch bản chặn lệnh")


@pytest.mark.parametrize("con_dau", ["projects", "bản sao lưu"])
def test_mat_ca_tep_cai_dat_thi_bao_va_lenh_bat_dung_lai_duoc(da_bat, con_dau):
    """Hồ sơ không còn settings.json không được rơi khỏi phép đo; nơi kia còn đủ không được làm cả máy thành «còn nguyên»."""
    d = da_bat / ".claude-sach"
    if con_dau == "projects":
        for p in d.glob(K.TEN_SAO_LUU + "*"):
            p.unlink()
    else:
        (d / "projects").rmdir()
    _tep(da_bat, ".claude-sach").unlink()
    _tep(da_bat, ".claude-phan-mem-khac").unlink()          # để `kiem` chỉ còn một lý do để đỏ
    _mot_dong("~/.claude-sach tệp cài đặt không còn")
    assert K.main(["kiem"]) == 1
    assert K.main(["--ap-dung"]) == 0
    assert K.canh()["muc"] == "du" and K.main(["kiem"]) == 0
    assert set(_doc(da_bat, ".claude-sach")) == {"permissions", "hooks"}


def test_mat_het_moi_tep_cai_dat_van_bat_lai_duoc(da_bat):
    for t in (".claude", ".claude-sach"):
        _tep(da_bat, t).unlink()
    (da_bat / ".claude-phan-mem-khac/settings.json").unlink()
    _mot_dong("~/.claude tệp cài đặt không còn")
    assert K.main(["--ap-dung"]) == 0 and K.canh()["muc"] == "du"


def test_tep_cai_dat_hong_thi_khong_moi_mot_lenh_se_bi_tu_choi(da_bat):
    _ghi(da_bat, "{hỏng")
    dong = _mot_dong("bảo Claude khôi phục tệp từ bản sao trước")
    assert dong[3] == "python3 tools/khoa_quyen_agent.py" and "~/.claude tệp cài đặt hỏng" in dong[2]
    assert K.main(["--ap-dung"]) == 2


def test_tep_dang_ghi_do_thi_doc_lai_chu_khong_bao_dong_gia(da_bat, monkeypatch):
    dung = _tep(da_bat).read_text(encoding="utf-8")
    _ghi(da_bat, dung[:40])
    monkeypatch.setattr(K.time, "sleep", lambda s: _ghi(da_bat, dung))
    assert K.canh()["muc"] == "du"


def test_kich_ban_cu_hon_kho_la_viec_nhe(da_bat):
    K.dich_hook().write_text("# bản cũ\n", encoding="utf-8", newline="\n")
    assert _mot_dong("kịch bản cũ", uu=2)[3] == LENH_BAT


# ───────────── không đo được ≠ còn nguyên ─────────────
@pytest.mark.parametrize("ket", [OSError("đĩa lỗi"), {"muc": "la"}, {"muc": "mat", "thieu": {}, "hong": []},
                                 {"muc": "du", "thieu": {"~/.claude": "x"}, "hong": []}, {"muc": "du"}])
def test_khong_do_duoc_la_giac_quan_chet(nha, ket):
    def canh():
        if isinstance(ket, Exception):
            raise ket
        return ket
    assert T.giac_quan_rao_cam(canh) == []
    assert len(T._GIAC_QUAN_CHET) == 1 and "rào cấm agent" in T._GIAC_QUAN_CHET[0]


def test_loi_doc_dia_di_qua_canh_toi_giac_quan_chet(da_bat, monkeypatch):
    def hong(self, *a, **k):
        raise PermissionError("không được đọc")
    monkeypatch.setattr(K, "_doc_cai_dat", lambda f: hong(f))
    assert _dong() == [] and "PermissionError" in T._GIAC_QUAN_CHET[0]


def test_phien_cloud_khong_co_rao_thi_khong_hoi(nha, monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")
    assert T.giac_quan_rao_cam(lambda: 1 / 0) == [] and T._SO_GIAC_QUAN["chay"] == 0 and T._GIAC_QUAN_CHET == []


# ───────────── nối dây và câu chữ bác sĩ đọc ─────────────
KET_MAU = [
    {"muc": "mat", "thieu": {"~/.claude": "không còn luật cấm nào, không có chốt chặn lệnh", "~/.claude-sach": "thiếu 2/6 luật cấm"}, "hong": []},
    {"muc": "mat", "thieu": {"~/.claude": "tệp cài đặt hỏng"}, "hong": ["~/.claude"]},
    {"muc": "cu", "thieu": {}, "hong": []},
]


@pytest.mark.parametrize("ket", KET_MAU, ids=["mat", "hong", "cu"])
def test_dong_giu_vai_bac_si_du_goi_va_viec_can_lam_khong_bi_cat(nha, ket):
    moi, bc = N.chuan_hoa(T.giac_quan_rao_cam(lambda: ket))
    assert len(moi) == 1 and moi[0][1] == "👤" and moi[0][4]["loai"] == "TQ-09" and not any(bc.values())
    goi = moi[0][4]["goi"]
    assert goi["bon_tru"]["san_sang_quyet"] and "--ap-dung" in goi["lenh_ghi"] and goi["cau_hoi"].endswith("?")
    in_ra = HV.dong_hom({"sinh_luc": "2026-12-28T05:00:00", "viec": [{"uu": moi[0][0], "ai": "👤", "viec": moi[0][2]}]})[1]
    assert ("khôi phục tệp" if ket["hong"] else LENH_BAT) in in_ra       # hòm việc cắt ở 150 ký tự


def test_main_co_goi_va_goi_truoc_buoc_nguyen_tac_duyet():
    cay = ast.parse((REPO / "tools/tu_de_xuat_viec.py").read_text(encoding="utf-8"))
    than = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    dong = {n.func.id: n.lineno for n in ast.walk(than) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert dong["giac_quan_rao_cam"] < dong["ap_nguyen_tac_duyet"]


def test_giac_quan_khong_bao_gio_goi_lenh_bat():
    """Máy chỉ đo: thân giác quan gọi đúng `canh`, không gọi `ap_dung` hay chạy tiến trình con."""
    cay = ast.parse((REPO / "tools/tu_de_xuat_viec.py").read_text(encoding="utf-8"))
    ham = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "giac_quan_rao_cam")
    goi = {ast.unparse(n.func) for n in ast.walk(ham) if isinstance(n, ast.Call)}
    assert "canh" in goi and not {g for g in goi if "ap_dung" in g or "subprocess" in g or g.endswith(".main")}


def test_cong_cu_noi_dung_hieu_luc(nha, capsys):
    K.main(["--ap-dung"])
    assert "Có hiệu lực ngay, kể cả ở phiên Claude Code đang mở" in capsys.readouterr().out
