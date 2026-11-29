#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""`kiem_dieu_phoi.phan_loai_runtime` — skill ĐÃ GỠ có chủ ý còn ở runtime Cowork (đến từ skill tài khoản claude.ai)
là việc 👤 của bác sĩ, không phải 🔴 «mất nguồn» (24/10/2026: BH44 đỏ sau khi gỡ aipoch). Ngoại tuyến."""
from __future__ import annotations

import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import kiem_dieu_phoi as KD  # noqa: E402


def test_skill_da_go_co_chu_y_la_viec_tai_khoan_khong_phai_mat_nguon():
    khong_nguon, cho_tk = KD.phan_loai_runtime({"dieu-phoi-aipoch", "skill-la"}, nguon=set())
    assert khong_nguon == ["skill-la"], "skill lạ không nguồn vẫn phải ĐỎ"
    assert cho_tk == ["dieu-phoi-aipoch"]


def test_skill_tro_lai_nguon_thi_khong_con_la_da_go():
    khong_nguon, cho_tk = KD.phan_loai_runtime({"dieu-phoi-aipoch"}, nguon={"dieu-phoi-aipoch"})
    assert khong_nguon == [] and cho_tk == []


def test_moi_dong_da_go_co_ly_do_va_khong_trung_skill_dung_san():
    assert all(str(v).strip() for v in KD.SKILL_DA_GO_CHO_TAI_KHOAN.values())
    assert not set(KD.SKILL_DA_GO_CHO_TAI_KHOAN) & KD.SKILL_DUNG_SAN


def test_lenh_con_cua_cong_cu_cung_dong_khong_phai_tham_chieu(tmp_path):
    """29/11/2026: `chan-doan-lm` là lệnh con của bieu_do_hoi_quy.py ⇒ không được nghi «gõ nhầm agent» (BH44 đỏ giả)."""
    cc = tmp_path / "medical-ebm-automation" / "tools"
    cc.mkdir(parents=True)
    (cc / "bieu_do_hoi_quy.py").write_text('ap.add_argument("lenh", choices=("spline", "chan-doan-lm"))\n',
                                           encoding="utf-8")
    dong = "- Hồi quy: `medical-ebm-automation/tools/bieu_do_hoi_quy.py forest` · `chan-doan-lm` (bốn đồ thị)"
    assert KD.la_lenh_con_cua_cong_cu("chan-doan-lm", dong, goc=tmp_path)
    assert not KD.la_lenh_con_cua_cong_cu("chan-doan-lm", "gọi `chan-doan-lm` để chẩn đoán", goc=tmp_path), \
        "đứng riêng, không có công cụ cùng dòng ⇒ vẫn nghi"
    assert not KD.la_lenh_con_cua_cong_cu("chan-doan-xx", dong, goc=tmp_path), "công cụ không khai token ⇒ vẫn nghi"
    assert not KD.la_lenh_con_cua_cong_cu("chan-doan-lm", dong, goc=tmp_path / "khong-co"), \
        "không đọc được công cụ (bản sao trần) ⇒ fail-closed, vẫn nghi"


# ── 29/11/2026: bản sao trần (CI giám sát tuần chỉ checkout repo gốc) ⇒ ⚪ «không kiểm được», không 🔴 giả ──

_DONG_LM = "- Hồi quy: `medical-ebm-automation/tools/bieu_do_hoi_quy.py forest` · `chan-doan-lm` (bốn đồ thị)"


def test_ba_trang_thai_lenh_con(tmp_path):
    cc = tmp_path / "medical-ebm-automation" / "tools"
    cc.mkdir(parents=True)
    (cc / "bieu_do_hoi_quy.py").write_text('ap.add_argument("lenh", choices=("spline", "chan-doan-lm"))\n',
                                           encoding="utf-8", newline="\n")
    assert KD.trang_thai_lenh_con("chan-doan-lm", _DONG_LM, goc=tmp_path) == "co"
    assert KD.trang_thai_lenh_con("chan-doan-xx", _DONG_LM, goc=tmp_path) == "khong", "công cụ đọc được, không khai"
    assert KD.trang_thai_lenh_con("chan-doan-lm", "gọi `chan-doan-lm`", goc=tmp_path) == "khong", "dòng không công cụ"
    assert KD.trang_thai_lenh_con("chan-doan-lm", _DONG_LM, goc=tmp_path / "tran") == "khong_kiem_duoc"
    # có một công cụ đọc được (không khai) cạnh một công cụ vắng ⇒ đã đọc được ⇒ «khong», không phải ⚪
    hai = _DONG_LM + " · `medical-ebm-automation/tools/vang.py`"
    assert KD.trang_thai_lenh_con("chan-doan-xx", hai, goc=tmp_path) == "khong"


def _cay_agent(tmp_path: Path, dong_ptk: str) -> Path:
    ag = tmp_path / ".claude" / "agents"
    ag.mkdir(parents=True)
    (ag / "chan-doan-xac-suat.md").write_text("Nối sang `phan-tich-thong-ke`.\n", encoding="utf-8", newline="\n")
    (ag / "phan-tich-thong-ke.md").write_text(f"Gọi `chan-doan-xac-suat`.\n{dong_ptk}\n", encoding="utf-8",
                                              newline="\n")
    return ag


def _chay_main(monkeypatch, capsys, goc: Path, ag: Path) -> tuple[int, str]:
    monkeypatch.setattr(KD, "AG", ag)
    monkeypatch.setattr(KD, "REPO", goc)
    monkeypatch.setattr(KD, "_skill_nguon", lambda: set())
    monkeypatch.setattr(KD, "_skill_runtime", lambda: (None, set()))
    monkeypatch.setattr(sys, "argv", ["kiem_dieu_phoi.py"])
    ma = KD.main()
    return ma, capsys.readouterr().out


def test_main_ban_sao_tran_la_trang_khong_do(tmp_path, monkeypatch, capsys):
    ag = _cay_agent(tmp_path, _DONG_LM)                  # không có medical-ebm-automation/ ⇒ bản sao trần
    ma, out = _chay_main(monkeypatch, capsys, tmp_path, ag)
    assert ma == 0, out
    assert "⚪ ① 1 tham chiếu KHÔNG KIỂM ĐƯỢC" in out and "`chan-doan-lm` ← phan-tich-thong-ke.md" in out
    assert "🔴 ①" not in out and "🟢 Điều phối sạch." in out


def test_main_cay_day_du_van_phan_xu_nghiem(tmp_path, monkeypatch, capsys):
    cc = tmp_path / "medical-ebm-automation" / "tools"
    cc.mkdir(parents=True)
    (cc / "bieu_do_hoi_quy.py").write_text('choices=("spline",)\n', encoding="utf-8", newline="\n")
    ag = _cay_agent(tmp_path, _DONG_LM)                  # công cụ ĐỌC ĐƯỢC mà không khai `chan-doan-lm` ⇒ vẫn 🔴
    ma, out = _chay_main(monkeypatch, capsys, tmp_path, ag)
    assert ma == 1 and "🔴 ① 1 tham chiếu KHÔNG phân giải được" in out and "⚪ ①" not in out, out


def test_main_mot_lan_dung_rieng_van_do_tren_ban_sao_tran(tmp_path, monkeypatch, capsys):
    # một lần nhắc cạnh công cụ vắng + một lần đứng riêng (không công cụ) ⇒ lần đứng riêng là «khong» ⇒ vẫn 🔴
    ag = _cay_agent(tmp_path, _DONG_LM + "\nRồi gọi `chan-doan-lm` để chẩn đoán.")
    ma, out = _chay_main(monkeypatch, capsys, tmp_path, ag)
    assert ma == 1 and "🔴 ①" in out, out
