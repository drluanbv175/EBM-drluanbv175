#!/usr/bin/env python3
"""Hồi quy 28/12/2026 — `tools/hop_hoi_may.py`: hỏi người bằng hộp của hệ điều hành, để bác sĩ xác thực trọn vẹn trên bản đồ 3D.

Hai điều phải giữ: đóng hộp, hết giờ hay máy không có hộp thì KHÔNG BAO GIỜ thành lời đồng ý; mật khẩu gõ trong hộp không hiện lại ở đâu.
Không mở hộp nào khi chạy kiểm: phần gọi `osascript` là giả, phần chạy công cụ trong cửa sổ lệnh giả là thật."""
from __future__ import annotations

import os
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hop_hoi_may as H  # noqa: E402

can_pty = pytest.mark.skipif(os.name == "nt", reason="Windows không có cửa sổ lệnh giả; ở đó xác thực mở cửa sổ của nút")


def _gia(monkeypatch, kq, may="darwin"):
    goi = []

    def chay(lenh, **k):
        goi.append(lenh)
        if isinstance(kq, Exception):
            raise kq
        return subprocess.CompletedProcess([], *kq)
    monkeypatch.setattr(H.sys, "platform", may)
    monkeypatch.setattr(H.subprocess, "run", chay)
    return goi


# ── Hộp gõ chữ ──
@pytest.mark.parametrize("kq,mong", [
    ((0, "CHU:DONG-Y\n", ""), "DONG-Y"), ((0, "CHU:\n", ""), ""), ((0, unicodedata.normalize("NFD", "CHU:Đồng ý\n"), ""), "Đồng ý"),
    ((0, "CHU:  mật khẩu có cách \n", ""), "  mật khẩu có cách "), ((0, "HET-GIO\n", ""), None),
    ((1, "", "execution error: User canceled. (-128)"), None),
])
def test_chu_go_ve_dung_nguyen_van_con_dong_hop_het_gio_thi_khong_co_loi_nao(monkeypatch, kq, mong):
    _gia(monkeypatch, kq)
    assert H.go("Gõ gì đó") == mong


@pytest.mark.parametrize("kq,may", [((1, "", "execution error: No user interaction allowed. (-1713)"), "darwin"), ((1, "CHU:DONG-Y", ""), "darwin"),
                                    ((0, "", ""), "darwin"), (OSError("không có"), "darwin"), (subprocess.TimeoutExpired("x", 1), "darwin"), ((0, "CHU:DONG-Y\n", ""), "linux")])
def test_may_khong_hien_duoc_hop_thi_noi_khong_hien_duoc(monkeypatch, kq, may):
    """Không hỏi được khác với người đã từ chối: báo nhầm thì bác sĩ tưởng mình bấm sai."""
    _gia(monkeypatch, kq, may)
    with pytest.raises(H.KhongCoHop):
        H.go("x")


def test_loi_hoi_di_bang_tham_so_va_mat_khau_che_chu(monkeypatch):
    goi = _gia(monkeypatch, (0, "CHU:x\n", ""))
    H.go('Đề tài "A" \\ & do shell script', "Xác thực", cho=9)
    H.go("Mật khẩu:", che=True)
    thuong, che = goi
    assert thuong[-5:] == ['Đề tài "A" \\ & do shell script', H.TIEU_DE, "Thôi", "Xác thực", "9"], "chữ trong hồ sơ không ghép vào mã"
    assert "hidden answer" not in " ".join(thuong) and "with hidden answer" in " ".join(che[:-5])
    assert all("cancel button 1" in " ".join(x) and "giving up after" in " ".join(x) for x in goi)


# ── Công cụ hỏi ở cửa sổ lệnh thì mỗi câu thành một hộp ──
HOI = r'''
import getpass, sys, time
print("Việc 1: kiểm hồ sơ")
sys.stdout.write("Đang tính"); sys.stdout.flush(); time.sleep(.7); print(" xong. Tổng: 3 mục")
so = input("Số quyết định của Hội đồng: ")
mk = getpass.getpass("Mật khẩu khoá ký: ")
print("nhận", so, len(mk))
sys.exit(0 if (so, mk) == ("12/HĐĐĐ", "bí mật số 9") else 7)
'''


def _chay(tmp_path, ma, tra):
    (tmp_path / "cong_cu.py").write_text(ma, encoding="utf-8")
    hoi, ra = [], []

    def hoi_(cau, che):
        hoi.append((cau, che))
        return tra.pop(0) if tra else None
    kq = H.chay_hoi_qua_hop([sys.executable, "-B", str(tmp_path / "cong_cu.py")], tmp_path, hoi_, ra.append)
    return kq, hoi, "".join(ra)


@can_pty
def test_moi_cau_thanh_mot_hop_va_mat_khau_khong_hien_lai(tmp_path):
    kq, hoi, ra = _chay(tmp_path, HOI, ["12/HĐĐĐ", "bí mật số 9"])
    assert kq == 0, ra
    assert [che for _, che in hoi] == [False, True], "câu hỏi mật khẩu phải che chữ"
    assert hoi[0][0].endswith("Số quyết định của Hội đồng:") and hoi[1][0].endswith("Mật khẩu khoá ký:")
    assert "Việc 1: kiểm hồ sơ" in ra and "nhận 12/HĐĐĐ 11" in ra and "bí mật" not in ra


@can_pty
def test_dong_mot_hop_thi_khong_hoi_tiep_va_cong_cu_khong_duoc_tra_loi(tmp_path):
    kq, hoi, ra = _chay(tmp_path, HOI, [None, "không bao giờ được dùng"])
    assert kq not in (0, 7) and len(hoi) == 1 and "nhận" not in ra


@can_pty
def test_cong_cu_hoi_mai_khong_dung_thi_bi_ngat(tmp_path):
    # công cụ tự thôi sau 24 câu, để chốt mà mất thì bài kiểm đỏ chứ không treo
    kq, hoi, _ = _chay(tmp_path, "for _ in range(24):\n    try:\n        input('Nhập lại: ')\n    except EOFError:\n        pass\n", [None])
    assert kq != 0 and len(hoi) == 1


@can_pty
def test_cong_cu_khong_hoi_gi_thi_khong_hien_hop_va_giu_ma_thoat(tmp_path):
    kq, hoi, ra = _chay(tmp_path, "import sys, time\nprint('Đang ghi: xong')\ntime.sleep(.8)\nprint('Từ chối: thiếu mục')\nsys.exit(3)", [])
    assert (kq, hoi) == (3, []) and "Từ chối: thiếu mục" in ra
