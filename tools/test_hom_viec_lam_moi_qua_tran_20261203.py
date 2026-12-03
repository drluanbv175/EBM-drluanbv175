# -*- coding: utf-8 -*-
"""Làm mới hòm việc quá trần thời gian KHÔNG được im lặng (03/12/2026).

Sự cố: `tu_de_xuat_viec.py --gon --json` đo 305 giây trên máy thật; `hom_viec_mot_cua.lam_moi` cắt ở 300 giây rồi trả mã 2
IM LẶNG ⇒ bảng `state/hom-viec.json` đứng ở bản cũ (hai lần trong ngày). `dung_hom_thu.py` cùng trần 300 giây và `except: pass`
⇒ mục «Việc chờ bác sĩ» biến mất như thể không còn việc. Kiểm HÀNH VI bằng subprocess giả — không chạy bảng thật, ngoại tuyến.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import hom_viec_mot_cua as HV  # noqa: E402

_sp = importlib.util.spec_from_file_location("_dht_qua_tran", TOOLS / "dung_hom_thu.py")
DHT = importlib.util.module_from_spec(_sp)
sys.modules["_dht_qua_tran"] = DHT
_sp.loader.exec_module(DHT)

DO_THAT_GIAY = 323   # số đo LỚN NHẤT 03/12/2026 của một lượt sinh bảng đầy đủ trên cây chính (305 rồi 323 giây)


# ─────────────────────────────────────────────────────────── trần thời gian
def test_tran_du_cho_so_do_that_va_nho_hon_han_khoa():
    """Trần phải vượt số đo thật có biên, và NHỎ HƠN hạn khoá — còn chạy mà khoá hết hạn thì lượt khác chạy chồng."""
    assert HV.GIAY_TOI_DA_SINH_BANG >= DO_THAT_GIAY * 1.5
    assert HV.GIAY_TOI_DA_SINH_BANG < HV.KHOA_HET_HAN_PHUT * 60


def test_hom_thu_dung_cung_tran_voi_hom_viec():
    assert DHT.GIAY_TOI_DA_SINH_BANG == HV.GIAY_TOI_DA_SINH_BANG


@pytest.fixture
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setattr(HV, "KHOA", tmp_path / "khoa" / "hom-viec.khoa")
    monkeypatch.setattr(HV, "dau_head", lambda goc=None: {"goc": "a" * 40})
    return tmp_path / "hom-viec.json"


def test_lam_moi_truyen_dung_tran_cho_subprocess(moi_truong, monkeypatch):
    goi = []

    def _run(cmd, **kw):
        goi.append(kw)
        Path(cmd[-1]).write_text(json.dumps({"sinh_luc": "2026-12-03T21:00:00", "viec": [], "giac_quan": {},
                                             "chet": [], "chua_do": []}), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(HV.subprocess, "run", _run)
    assert HV.lam_moi(moi_truong) == 0
    assert goi and goi[0]["timeout"] == HV.GIAY_TOI_DA_SINH_BANG


def test_qua_tran_thi_bao_ro_va_nha_khoa(moi_truong, monkeypatch, capsys):
    def _run(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, kw.get("timeout"))
    monkeypatch.setattr(HV.subprocess, "run", _run)
    assert HV.lam_moi(moi_truong) == 2
    err = capsys.readouterr().err
    assert "❌ làm mới hòm việc thất bại" in err and f"quá {HV.GIAY_TOI_DA_SINH_BANG} giây" in err
    assert not moi_truong.exists() and not HV.KHOA.exists()


def test_ma_loi_thi_bao_ma_va_dong_cuoi_stderr(moi_truong, monkeypatch, capsys):
    monkeypatch.setattr(HV.subprocess, "run",
                        lambda cmd, **kw: subprocess.CompletedProcess(cmd, 1, "", "Traceback…\nKeyError: 'viec'\n"))
    assert HV.lam_moi(moi_truong) == 2
    err = capsys.readouterr().err
    assert "mã 1" in err and "KeyError: 'viec'" in err


def test_ma_0_ma_bang_khong_doc_duoc_cung_bao(moi_truong, monkeypatch, capsys):
    monkeypatch.setattr(HV.subprocess, "run", lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, "", ""))
    assert HV.lam_moi(moi_truong) == 2
    assert "mã 0 nhưng bảng không đọc được" in capsys.readouterr().err


def test_loi_he_dieu_hanh_cung_bao(moi_truong, monkeypatch, capsys):
    def _run(cmd, **kw):
        raise OSError("không chạy được python")
    monkeypatch.setattr(HV.subprocess, "run", _run)
    assert HV.lam_moi(moi_truong) == 2
    assert "OSError" in capsys.readouterr().err


# ─────────────────────────────────────────────────────────── hòm thư: mục V. không biến mất im lặng
def test_hom_thu_qua_tran_thi_muc_v_ghi_chua_do_duoc():
    def _run(cmd, **kw):
        assert kw["timeout"] == DHT.GIAY_TOI_DA_SINH_BANG
        raise subprocess.TimeoutExpired(cmd, kw["timeout"])
    k = DHT.khoi_viec_cho_bac_si(chay=_run)
    assert "Việc chờ bác sĩ" in k and "CHƯA ĐO ĐƯỢC" in k and f"quá {DHT.GIAY_TOI_DA_SINH_BANG} giây" in k


def test_hom_thu_loi_khac_cung_ghi_chua_do_duoc():
    def _run(cmd, **kw):
        raise OSError("x")
    assert "CHƯA ĐO ĐƯỢC (OSError)" in DHT.khoi_viec_cho_bac_si(chay=_run)


def test_hom_thu_loc_dung_dong_bac_si_va_lenh():
    ra = "\n".join(["🤖 việc máy", "👤 C1a: việc bác sĩ", "   → lệnh của việc bác sĩ", "🛎 máy chưa chạy", "khác",
                    "   → lệnh mồ côi"])
    k = DHT.khoi_viec_cho_bac_si(chay=lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, ra, ""))
    assert "C1a: việc bác sĩ" in k and "lệnh của việc bác sĩ" in k and "máy chưa chạy" in k
    assert "việc máy" not in k and "lệnh mồ côi" not in k


def test_hom_thu_khong_co_dong_nao_thi_rong():
    assert DHT.khoi_viec_cho_bac_si(chay=lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, "🤖 chỉ việc máy", "")) == ""


def test_main_hom_thu_goi_ham_moi():
    """Khớp DÒNG THI HÀNH: main() lấy mục V. từ hàm đã kiểm, không còn khối try/except: pass cũ."""
    dong = [x.strip() for x in (TOOLS / "dung_hom_thu.py").read_text(encoding="utf-8").splitlines()]
    assert "k_vc = khoi_viec_cho_bac_si()" in dong
    assert not any(x.startswith("r = subprocess.run(") and "tu_de_xuat_viec.py" in x and "timeout=300" in x for x in dong)
