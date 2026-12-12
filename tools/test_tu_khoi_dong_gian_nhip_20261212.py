"""Giãn nhịp phóng lại của lưới tự khởi động — CAPA-20261212-01 (12/12/2026).

Sự cố: lượt tuần lỗi tất định ở bước (1)(2); `qua_han()` coi «lượt cuối LỖI» là cần chạy lại NGAY và không có nhịp lùi,
nên mỗi phiên mở ra lại phóng thêm một lượt — 15 lần «TỰ PHÓNG tuan» từ 06:35 tới 10:11, kéo theo 5 email trùng.
Bản vá: hai lần tự phóng cùng một việc cách nhau ≥ `GIAN_NHIP_GIO` giờ, tối đa `TRAN_PHONG_NGAY` lần/ngày; bị giãn nhịp
thì LUÔN in một dòng và chọn việc kế tiếp (vẫn chỉ MỘT việc mỗi lượt).
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import sys
from pathlib import Path

import pytest

_TEP = Path(__file__).resolve().parent / "tu_khoi_dong.py"

# 15 mốc «TỰ PHÓNG tuan» đo được trong tu_khoi_dong.log sáng 12/12/2026.
_MOC_12_12 = ["06:35:00", "06:58:00", "07:07:00", "07:52:00", "08:33:00", "08:55:00", "09:00:00", "09:03:00",
              "09:06:00", "09:26:00", "09:31:00", "09:55:00", "09:58:00", "10:06:00", "10:11:09"]


@pytest.fixture()
def M(tmp_path, monkeypatch):
    sp = importlib.util.spec_from_file_location("tkd_gian_nhip_20261212", _TEP)
    mod = importlib.util.module_from_spec(sp)
    sys.modules["tkd_gian_nhip_20261212"] = mod
    sp.loader.exec_module(mod)
    monkeypatch.setattr(mod, "NHAT_KY", tmp_path / "tu_khoi_dong.log")
    monkeypatch.setattr(mod, "KHOA", tmp_path / ".tu-khoi-dong.json")
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    return mod


def _ghi_phong(M, ma: str, luc: dt.datetime) -> None:
    """Ghi đúng dòng tiêu đề mà `phong()` ghi (hợp đồng khuôn được kiểm riêng ở test cuối)."""
    with open(M.NHAT_KY, "a", encoding="utf-8", newline="\n") as f:
        f.write(f"\n===== {luc:%Y-%m-%d %H:%M:%S} : TỰ PHÓNG {ma} =====\n(đầu ra script)\n")


def _luc(ngay: str, gio: str) -> dt.datetime:
    return dt.datetime.fromisoformat(f"{ngay}T{gio}")


# ---------------------------------------------------------------------------
# ★ Tái lập sáng 12/12: 15 lần mở phiên ⇒ chỉ MỘT lần tự phóng
# ---------------------------------------------------------------------------

def test_tai_lap_sang_12_12_chi_phong_mot_lan(M):
    _ghi_phong(M, "tuan", _luc("2026-12-05", "19:00:00"))  # lượt tuần trước
    so_lan = 0
    for gio in _MOC_12_12:
        bay_gio = _luc("2026-12-12", gio)
        if M.ly_do_gian_nhip("tuan", bay_gio) is None:
            _ghi_phong(M, "tuan", bay_gio)
            so_lan += 1
    assert so_lan == 1, f"sáng 12/12 vẫn tự phóng {so_lan} lần — giãn nhịp không chặn dồn dập"


def test_cach_du_gian_nhip_thi_duoc_phong_lai(M):
    _ghi_phong(M, "tuan", _luc("2026-12-12", "06:35:00"))
    assert M.ly_do_gian_nhip("tuan", _luc("2026-12-12", "12:34:00")) is not None
    assert M.ly_do_gian_nhip("tuan", _luc("2026-12-12", "12:36:00")) is None


def test_tran_lan_trong_ngay_va_sang_ngay_moi(M):
    _ghi_phong(M, "tuan", _luc("2026-12-12", "00:10:00"))
    _ghi_phong(M, "tuan", _luc("2026-12-12", "06:20:00"))
    ly_do = M.ly_do_gian_nhip("tuan", _luc("2026-12-12", "13:00:00"))
    assert ly_do and "trần" in ly_do, ly_do
    assert M.ly_do_gian_nhip("tuan", _luc("2026-12-13", "00:30:00")) is None, "ngày mới phải được phóng lại"


def test_viec_khac_khong_bi_anh_huong(M):
    _ghi_phong(M, "thang", _luc("2026-12-12", "09:00:00"))
    _ghi_phong(M, "thang", _luc("2026-12-12", "09:05:00"))
    assert M.ly_do_gian_nhip("tuan", _luc("2026-12-12", "09:10:00")) is None


def test_khong_co_nhat_ky_thi_duoc_phong(M):
    assert not M.NHAT_KY.exists()
    assert M.ly_do_gian_nhip("tuan", _luc("2026-12-12", "09:00:00")) is None


def test_dong_sai_khuon_bi_bo_qua(M):
    M.NHAT_KY.write_text("===== 2026-13-45 99:99:99 : TỰ PHÓNG tuan =====\n"
                         "ghi chú: TỰ PHÓNG tuan lúc sáng\n"
                         "===== 2026-12-12 09:00:00 : TỰ PHÓNG tuan ===== thừa đuôi\n",
                         encoding="utf-8", newline="\n")
    assert M._lan_tu_phong("tuan") == []


def test_moc_tuong_lai_van_gian_nhip(M):
    _ghi_phong(M, "tuan", _luc("2026-12-12", "15:00:00"))
    assert M.ly_do_gian_nhip("tuan", _luc("2026-12-12", "09:00:00")) is not None


# ---------------------------------------------------------------------------
# main(): giãn nhịp thì in ra, không phóng; việc kế tiếp vẫn được xét
# ---------------------------------------------------------------------------

@pytest.fixture()
def chay_main(M, tmp_path, monkeypatch, capsys):
    da_phong: list[str] = []
    monkeypatch.setattr(M, "CONG_TAC_TAT", tmp_path / "khong-co")
    monkeypatch.setattr(M, "_canh_lich_nen", lambda: None)
    monkeypatch.setattr(M, "dang_chay", lambda: None)
    monkeypatch.setattr(M, "phong", lambda ma: da_phong.append(ma) or (True, "giả"))
    monkeypatch.setattr(sys, "argv", ["tu_khoi_dong.py", "--phong", "--im-khi-on"])

    def _chay(can: list[tuple[str, int]]) -> tuple[int, list[str], str]:
        monkeypatch.setattr(M, "qua_han", lambda: list(can))
        ma = M.main()
        return ma, da_phong, capsys.readouterr().out
    return _chay


def test_main_gian_nhip_in_ra_va_khong_phong(M, chay_main):
    _ghi_phong(M, "tuan", dt.datetime.now() - dt.timedelta(hours=1))
    ma, da_phong, out = chay_main([("tuan", 0)])
    assert da_phong == [], "vừa tự phóng 1 giờ trước mà vẫn phóng lại — dồn dập như 12/12"
    assert "giãn nhịp" in out, "giãn nhịp phải được nói ra kể cả --im-khi-on"
    assert ma == 1


def test_main_bo_viec_bi_gian_nhip_chon_viec_ke(M, chay_main):
    _ghi_phong(M, "tuan", dt.datetime.now() - dt.timedelta(hours=1))
    ma, da_phong, out = chay_main([("tuan", 0), ("thang", 40)])
    assert da_phong == ["thang"], da_phong
    assert "giãn nhịp" in out and ma == 0


def test_main_khong_gian_nhip_thi_phong(M, chay_main):
    ma, da_phong, _out = chay_main([("tuan", 0)])
    assert da_phong == ["tuan"] and ma == 0


# ---------------------------------------------------------------------------
# Hợp đồng khuôn: dòng phong() GHI phải khớp đúng bộ ĐỌC của giãn nhịp
# ---------------------------------------------------------------------------

def test_phong_ghi_dong_ma_bo_doc_nhan_ra(M, tmp_path, monkeypatch):
    sc = tmp_path / "weekly_safety.sh"
    sc.write_text("#!/bin/bash\n", encoding="utf-8", newline="\n")
    monkeypatch.setitem(M.OWNER["tuan"], "script", sc)
    monkeypatch.setattr(M, "REPO", tmp_path)
    monkeypatch.setattr(M, "PROJ", tmp_path)

    class _TienTrinhGia:
        pid = 424242

    monkeypatch.setattr(M.subprocess, "Popen", lambda *a, **k: _TienTrinhGia())
    ok, _tin = M.phong("tuan")
    assert ok
    lan = M._lan_tu_phong("tuan")
    assert len(lan) == 1, "phong() ghi dòng tiêu đề mà bộ đọc giãn nhịp không nhận ra — giãn nhịp mù"
    assert abs((dt.datetime.now() - lan[0]).total_seconds()) < 120
