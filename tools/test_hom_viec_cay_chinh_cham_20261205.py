#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy M6 (kiểm toán hệ nghiên cứu 05/12/2026): hòm việc phải nói khi cây chính CHẬM so với origin quá lâu.

Lỗi gốc đo được: gốc chậm 6, y khoa chậm 15 commit (tệp bẩn chặn `tu_keo_repo` tua nhanh) ⇒ hook, hòm việc, Governor chạy
mã cũ; hòm việc 04/12 18:49 còn báo Q5 COPE dù #507 đã gộp 17:14, không dòng nào nói «mã đang cũ».
Kiểm HÀNH VI: lượt gộp tính theo chuỗi cha-đầu (ngày GỘP, không phải ngày commit con), chỉ báo khi lượt thiếu cũ hơn 6 giờ,
không đo được thì im (không đoán), dòng ⚠ in ĐẦU hòm. Có một test git thật (origin trần + clone), không mạng."""
from __future__ import annotations

import importlib.util as _ilu
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
_spec = _ilu.spec_from_file_location("hv_cay_cham", REPO / "tools" / "hom_viec_mot_cua.py")
HV = _ilu.module_from_spec(_spec)
sys.modules["hv_cay_cham"] = HV
_spec.loader.exec_module(HV)

GIO = 3600


# ---- dòng cảnh báo (thuần) -----------------------------------------------------------------------------------------
def test_khong_cham_thi_khong_dong():
    assert HV.dong_cay_cham([]) is None


def test_luot_gop_moi_hon_han_khong_bao():
    assert HV.dong_cay_cham([{"ten": "gốc", "ref": "origin/master", "so_luot": 2, "gio_cu_nhat": 5.9}]) is None


def test_luot_gop_cu_hon_han_bao_ca_hai_repo_kem_lenh():
    dong = HV.dong_cay_cham([
        {"ten": "gốc", "ref": "origin/master", "so_luot": 6, "gio_cu_nhat": 30.2},
        {"ten": "y khoa", "ref": "origin/feat/x", "so_luot": 15, "gio_cu_nhat": 7.0},
        {"ten": "khác", "ref": "origin/y", "so_luot": 1, "gio_cu_nhat": 1.0},
    ])
    assert dong.startswith("⚠ CÂY CHÍNH CHẬM")
    assert "gốc thiếu 6 lượt gộp của origin/master (cũ nhất 30 giờ)" in dong
    assert "y khoa thiếu 15 lượt gộp" in dong and "khác" not in dong
    assert "MÃ CŨ" in dong and "tools/tu_keo_repo.py --ap-dung" in dong


# ---- đo với git giả ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("url, ten", [
    ("https://github.com/drluanbv175/EBM-drluanbv175", "EBM-drluanbv175"),
    ("https://github.com/drluanbv175/EBM-drluanbv175.git/", "EBM-drluanbv175"),
    ("git@github.com:drluanbv175/medical-ebm-automation.git", "medical-ebm-automation"),
    ("http://local_proxy@127.0.0.1:41923/git/drluanbv175/medical-ebm-automation", "medical-ebm-automation"),
    ("/tmp/x/EBM-drluanbv175.git", "EBM-drluanbv175"),
    # CI Windows: đường dẫn tệp có «\» (dạng thư mục tạm của runner; không dùng C:\Users — chốt đa nền R1)
    (r"D:\a\_temp\pytest-0\EBM-drluanbv175.git", "EBM-drluanbv175"),
])
def test_ten_repo_tu_url_moi_dang(url, ten):
    assert HV.ten_repo_tu_url(url) == ten


def _git_gia(bang):
    def git(cay, *args):
        return bang.get((Path(cay).name, args[0]), (1, ""))
    return git


def test_do_dung_nhanh_chinh_theo_ten_repo_va_bo_cay_khong_do_duoc(tmp_path):
    goc = tmp_path / "Claude AI"
    (goc / "medical-ebm-automation").mkdir(parents=True)
    bay_gio = datetime.fromtimestamp(1_000_000)
    bang = {
        ("Claude AI", "remote"): (0, "git@github.com:drluanbv175/EBM-drluanbv175.git"),
        ("Claude AI", "log"): (0, f"{1_000_000 - 10 * GIO}\n{1_000_000 - 2 * GIO}"),
        ("medical-ebm-automation", "remote"): (0, "https://github.com/drluanbv175/medical-ebm-automation"),
        # git log chết giữa chừng (đối tượng hỏng, clone nông) vẫn có thể đã in MỘT PHẦN ra stdout ⇒ không dùng, bỏ cây.
        ("medical-ebm-automation", "log"): (128, f"{1_000_000 - 50 * GIO}"),
    }
    ds = HV.do_cay_cham(goc, bay_gio, git=_git_gia(bang))
    assert ds == [{"ten": "gốc", "ref": "origin/master", "so_luot": 2, "gio_cu_nhat": pytest.approx(10.0)}]


def test_repo_la_hoac_khong_remote_bo_qua(tmp_path):
    goc = tmp_path / "Claude AI"
    goc.mkdir()
    assert HV.do_cay_cham(goc, git=_git_gia({("Claude AI", "remote"): (0, "https://x/y/repo-la.git"),
                                              ("Claude AI", "log"): (0, "1")})) == []
    assert HV.do_cay_cham(goc, git=_git_gia({})) == []


# ---- git thật ------------------------------------------------------------------------------------------------------
def _env(giay_truoc: float = 0) -> dict:
    ngay = f"@{int(time.time() - giay_truoc)} +0000"
    return dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@vidu.invalid", GIT_COMMITTER_NAME="t",
                GIT_COMMITTER_EMAIL="t@vidu.invalid", GIT_AUTHOR_DATE=ngay, GIT_COMMITTER_DATE=ngay,
                GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def _g(cay: Path, *args: str, giay_truoc: float = 0) -> str:
    return subprocess.run(["git", "-C", str(cay), *args], check=True, capture_output=True, text=True,
                          env=_env(giay_truoc)).stdout.strip()


def _commit(cay: Path, ten: str, giay_truoc: float = 0) -> None:
    (cay / ten).write_text(ten + "\n", encoding="utf-8", newline="\n")
    _g(cay, "add", ten)
    _g(cay, "commit", "-q", "-m", ten, giay_truoc=giay_truoc)


@pytest.fixture()
def hai_cay(tmp_path):
    """`nguon` (nơi gộp) → origin trần tên EBM-drluanbv175.git → `goc` (cây chính, clone)."""
    nguon = tmp_path / "nguon"
    nguon.mkdir()
    _g(nguon, "init", "-q", "-b", "master")
    _commit(nguon, "c1", giay_truoc=100 * GIO)
    origin = tmp_path / "EBM-drluanbv175.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(nguon), str(origin)], check=True, env=_env())
    _g(nguon, "remote", "add", "origin", str(origin))
    goc = tmp_path / "Claude AI"
    subprocess.run(["git", "clone", "-q", str(origin), str(goc)], check=True, env=_env())
    return nguon, goc


def _day_va_fetch(nguon: Path, goc: Path) -> None:
    _g(nguon, "push", "-q", "origin", "master")
    _g(goc, "fetch", "-q", "origin")


def test_git_that_luot_gop_cu_bi_bao_luot_moi_khong(hai_cay):
    nguon, goc = hai_cay
    assert HV.do_cay_cham(goc) == [] and HV.dong_cay_cham(HV.do_cay_cham(goc)) is None
    _commit(nguon, "c2", giay_truoc=20 * GIO)   # gộp 20 giờ trước, cây chính vẫn chưa kéo
    _commit(nguon, "c3", giay_truoc=60)         # gộp vừa xong
    _day_va_fetch(nguon, goc)
    ds = HV.do_cay_cham(goc)
    assert len(ds) == 1 and ds[0]["ref"] == "origin/master" and ds[0]["so_luot"] == 2
    assert ds[0]["gio_cu_nhat"] == pytest.approx(20, abs=0.2)   # lượt CŨ NHẤT, không phải mới nhất
    assert "thiếu 2 lượt gộp" in HV.dong_cay_cham(ds)


def test_git_that_chi_luot_gop_moi_khong_bao(hai_cay):
    nguon, goc = hai_cay
    _commit(nguon, "c2", giay_truoc=60)
    _day_va_fetch(nguon, goc)
    assert HV.dong_cay_cham(HV.do_cay_cham(goc)) is None


def test_git_that_gop_moi_cua_nhanh_cu_tinh_theo_ngay_gop(hai_cay):
    """Nhánh tính năng viết 30 giờ trước, GỘP vừa xong ⇒ chưa phải «chậm»: phải theo chuỗi cha-đầu."""
    nguon, goc = hai_cay
    _g(nguon, "checkout", "-q", "-b", "tinh-nang")
    _commit(nguon, "f1", giay_truoc=30 * GIO)
    _g(nguon, "checkout", "-q", "master")
    _g(nguon, "merge", "-q", "--no-ff", "-m", "gop", "tinh-nang", giay_truoc=60)
    _day_va_fetch(nguon, goc)
    ds = HV.do_cay_cham(goc)
    assert ds and ds[0]["so_luot"] == 1 and ds[0]["gio_cu_nhat"] < 1
    assert HV.dong_cay_cham(ds) is None


def test_git_that_da_keo_thi_het_bao(hai_cay):
    nguon, goc = hai_cay
    _commit(nguon, "c2", giay_truoc=20 * GIO)
    _day_va_fetch(nguon, goc)
    assert HV.dong_cay_cham(HV.do_cay_cham(goc))
    _g(goc, "merge", "-q", "--ff-only", "origin/master")
    assert HV.do_cay_cham(goc) == []


# ---- nối vào hook --------------------------------------------------------------------------------------------------
def test_main_in_canh_bao_o_dau_hom(monkeypatch, capsys):
    monkeypatch.setattr(HV, "do_cay_cham", lambda: [{"ten": "gốc", "ref": "origin/master", "so_luot": 3,
                                                      "gio_cu_nhat": 12.0}])
    monkeypatch.setattr(HV, "doc", lambda: None)
    monkeypatch.setattr(HV, "dong_bo_nho", lambda: None)
    monkeypatch.setattr(HV, "phong_nen", lambda: False)
    assert HV.main(["--doc"]) == 0
    dong = capsys.readouterr().out.splitlines()
    assert dong[0].startswith("⚠ CÂY CHÍNH CHẬM") and dong[1].startswith("📥 HÒM VIỆC")


def test_main_do_hong_khong_lam_hong_hom(monkeypatch, capsys):
    def hong():
        raise OSError("git hỏng")
    monkeypatch.setattr(HV, "do_cay_cham", hong)
    monkeypatch.setattr(HV, "doc", lambda: None)
    monkeypatch.setattr(HV, "dong_bo_nho", lambda: None)
    monkeypatch.setattr(HV, "phong_nen", lambda: False)
    assert HV.main(["--doc"]) == 0
    assert capsys.readouterr().out.startswith("📥 HÒM VIỆC")
