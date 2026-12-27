#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy canh đĩa + log OneDrive (02/10/2026): vòng lặp log OneDrive tái diễn lần thứ ba mà không có gì báo sớm.

Đo 02/10: log 20,7–24 GB, 24.796 tệp, ~54 tệp/phút, OneDrive 131% CPU. Kiểm HÀNH VI của hàm thuần `phan_loai` và các bảo đảm:
không đo được ⇒ KHÔNG_ĐO (không xanh); tốc độ chỉ tính khi có mẫu trước 2 phút–3 giờ; thông báo chống lặp; công cụ KHÔNG xoá gì.
27/12/2026: tác vụ nền không mở được FileProviderLogs, phiên Claude mở được ⇒ lấy tổng trừ tổng ra 🔴 giả +192 và +108 tệp/phút, còn tác
vụ nền thì 🟢 dù thiếu cả một thư mục. Phần cuối tệp dựng lại đúng ca đó trên thư mục thật.
Offline, không chạm OneDrive thật."""
from __future__ import annotations

import contextlib
import errno
import importlib.util as _ilu
import json
import os
import plistlib
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parent.parent
_spec = _ilu.spec_from_file_location("canh_dia", REPO / "tools" / "canh_dia_onedrive.py")
cd = _ilu.module_from_spec(_spec)
sys.modules["canh_dia"] = cd
_spec.loader.exec_module(cd)

GIB, MIB = cd.GIB, cd.MIB


LOG_CHINH = "~/Library/Logs/OneDrive"
LOG_FP = "~/Library/Group Containers/UBF8T346G9.OneDriveStandaloneSuite/FileProviderLogs"
KHONG_MO = {"mo_duoc": False, "tep": None, "byte": None, "do_do": False, "loi": "PermissionError EPERM"}


def _dem(tep, mb, do_do=False, loi=None):
    return {"mo_duoc": True, "tep": tep, "byte": int(mb * MIB), "do_do": do_do, "loi": loi}


def _mau(t=1000.0, dia_gib=100.0, log_mb=1.0, tep=10, co_log=True, do_do=False, thu_muc=None):
    """Mẫu đúng khuôn `do_mau` (chốt ở `test_mau_gia_dung_khuon_mau_that`). Không khai `thu_muc` ⇒ một thư mục giữ trọn số đo."""
    if thu_muc is None:
        thu_muc = {LOG_CHINH: _dem(tep, log_mb, do_do)} if co_log else {}
    mo = [v for v in thu_muc.values() if v["mo_duoc"]]
    return {"t": t, "dia_trong": int(dia_gib * GIB), "dia_tong": 228 * GIB, "co_log": bool(thu_muc),
            "log_tep": sum(v["tep"] for v in mo) if mo else None, "log_byte": sum(v["byte"] for v in mo) if mo else None,
            "do_do": any(v["do_do"] for v in thu_muc.values()), "thu_muc": thu_muc}


def _mau_cu(t, tep, mb, dia_gib=100.0):
    """Mẫu ghi trước 27/12/2026: chỉ có tổng, không nói đã đếm thư mục nào."""
    return {"t": t, "dia_trong": int(dia_gib * GIB), "dia_tong": 228 * GIB, "co_log": True, "log_tep": tep, "log_byte": int(mb * MIB),
            "do_do": False}


def test_mau_gia_dung_khuon_mau_that(tmp_path):
    that = cd.do_mau([tmp_path])
    assert set(that) == set(_mau())
    assert {frozenset(v) for v in that["thu_muc"].values()} == {frozenset(_dem(1, 1)), frozenset(KHONG_MO)}


# ---- ngưỡng tĩnh ----------------------------------------------------------------------------------------------------
def test_binh_thuong_la_xanh():
    assert cd.phan_loai(_mau(), None) == ("XANH", [])


@pytest.mark.parametrize("dia_gib,mong", [(9.9, "DO"), (10.0, "VANG"), (19.9, "VANG"), (20.0, "XANH"), (58.0, "XANH")])
def test_nguong_dia_trong(dia_gib, mong):
    assert cd.phan_loai(_mau(dia_gib=dia_gib), None)[0] == mong


@pytest.mark.parametrize("log_mb,mong", [(500, "XANH"), (1100, "VANG"), (8300, "DO"), (24000, "DO")])
def test_nguong_log_onedrive(log_mb, mong):
    assert cd.phan_loai(_mau(log_mb=log_mb, tep=24796), None)[0] == mong


def test_khong_do_duoc_dia_la_khong_do_khong_phai_xanh():
    m = _mau()
    m["dia_trong"] = None
    muc, ly = cd.phan_loai(m, None)
    assert muc == "KHONG_DO" and ly


def test_khong_thay_thu_muc_log_la_vang_khong_phai_xanh():
    muc, ly = cd.phan_loai(_mau(co_log=False), None)
    assert muc == "VANG" and any("KHÔNG biết" in x for x in ly)


def test_dem_do_dang_la_can_duoi_va_vang():
    muc, ly = cd.phan_loai(_mau(do_do=True), None)
    assert muc == "VANG" and any("CẬN DƯỚI" in x for x in ly)


# ---- tốc độ giữa hai mẫu ---------------------------------------------------------------------------------------------
def test_log_tang_nong_theo_tep_phut_la_do():
    truoc = _mau(t=1000.0, log_mb=10, tep=100)
    sau = _mau(t=1000.0 + 600, log_mb=12, tep=100 + 600 * 54 // 60)   # 54 tệp/phút (ca đo 02/10)
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "DO" and any("TĂNG NÓNG" in x for x in ly)


def test_log_tang_nong_theo_mb_phut_la_do():
    truoc = _mau(t=1000.0, log_mb=10, tep=100)
    sau = _mau(t=1000.0 + 300, log_mb=10 + 5 * 200, tep=105)           # 200 MB/phút
    assert cd.phan_loai(sau, truoc)[0] == "DO"


def test_log_tang_cham_khong_bao_dong():
    truoc = _mau(t=1000.0, log_mb=10, tep=100)
    assert cd.phan_loai(_mau(t=1000.0 + 600, log_mb=11, tep=110), truoc)[0] == "XANH"


def test_dia_giam_nhanh_co_the_can_trong_2h_la_do():
    truoc = _mau(t=1000.0, dia_gib=50.0)
    sau = _mau(t=1000.0 + 600, dia_gib=50.0 - 800 * 10 / 1024)          # 800 MB/phút, còn ~42 GiB ⇒ cạn sau ~0,9 giờ
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "DO" and any("cạn sau" in x for x in ly)


def test_dia_giam_vua_phai_chi_la_vang_vi_co_the_la_dong_bo():
    truoc = _mau(t=1000.0, dia_gib=58.0)
    sau = _mau(t=1000.0 + 600, dia_gib=58.0 - 200 * 10 / 1024)          # 200 MB/phút ⇒ ~4,7 giờ
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "VANG" and any("đồng bộ" in x for x in ly)


@pytest.mark.parametrize("dt", [30, 119, 3 * 3600 + 10, -100])
def test_toc_do_chi_tinh_khi_mau_truoc_trong_cua_so_2_phut_3_gio(dt):
    truoc = _mau(t=1000.0, log_mb=1, tep=1, dia_gib=80.0)
    sau = _mau(t=1000.0 + dt, log_mb=9000, tep=900000, dia_gib=79.0)   # nhảy rất lớn nhưng khoảng cách mẫu không hợp lệ
    muc, ly = cd.phan_loai(sau, truoc)
    assert not any("TĂNG NÓNG" in x or "cạn sau" in x for x in ly), "không suy tốc độ từ hai mẫu quá gần/quá xa"
    assert muc == "DO"  # vẫn đỏ vì log tuyệt đối > 8 GiB — ngưỡng tĩnh không phụ thuộc mẫu trước


def test_mau_truoc_hong_hoac_thieu_khoa_khong_gay_sap():
    for truoc in ({}, {"t": None}, {"t": 900.0}, {"t": 900.0, "log_byte": None, "dia_trong": None}):
        assert cd.phan_loai(_mau(t=1500.0), truoc)[0] == "XANH"


# ---- thông báo chống lặp -----------------------------------------------------------------------------------------------
def test_chi_thong_bao_khi_do_va_cach_nhau_60_phut():
    assert cd.can_thong_bao("DO", {}, 10_000.0) is True
    assert cd.can_thong_bao("DO", {"thong_bao_luc": 10_000.0 - 300}, 10_000.0) is False
    assert cd.can_thong_bao("DO", {"thong_bao_luc": 10_000.0 - 3700}, 10_000.0) is True
    for muc in ("VANG", "XANH", "KHONG_DO"):
        assert cd.can_thong_bao(muc, {}, 10_000.0) is False


# ---- đếm thư mục & state -----------------------------------------------------------------------------------------------
def test_dem_thu_muc_dung_so_tep_va_byte(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "x.log").write_bytes(b"1" * 100)
    (tmp_path / "y.log").write_bytes(b"2" * 50)
    d = cd.dem_thu_muc([tmp_path])
    assert (d["tep"], d["byte"], d["do_do"]) == (2, 150, False)


def test_dem_thu_muc_het_han_bao_do_do_khong_im_lang_cat(tmp_path):
    for i in range(50):
        (tmp_path / f"{i}.log").write_text("x")
    assert cd.dem_thu_muc([tmp_path], han_giay=-1)["do_do"] is True


def test_dem_thu_muc_khong_ton_tai_la_0_khong_sap(tmp_path):
    assert cd.dem_thu_muc([tmp_path / "khong-co"]) == {"tep": 0, "byte": 0, "do_do": False, "thu_muc": {}}
    assert cd.do_mau([tmp_path / "khong-co"])["co_log"] is False


def test_state_hong_thi_rong_khong_sap(tmp_path):
    p = tmp_path / "s.json"
    for noi_dung in ("", "{hỏng", "[]"):
        p.write_text(noi_dung, encoding="utf-8")
        assert cd.doc_state(p) == {}
    assert cd.doc_state(tmp_path / "khong-co.json") == {}


def test_ghi_state_nguyen_tu_va_doc_lai(tmp_path):
    p = tmp_path / "state" / "s.json"
    cd.ghi_state({"muc": "XANH", "mau": {"t": 1.0}}, p)
    assert cd.doc_state(p)["muc"] == "XANH" and list(p.parent.glob("*.tmp*")) == []


# ---- main đầu–cuối trên mẫu giả -----------------------------------------------------------------------------------------
def _chay_main(monkeypatch, tmp_path, mau, truoc_state=None, argv=()):
    monkeypatch.setattr(cd, "TEP_STATE", tmp_path / "s.json")
    monkeypatch.setattr(cd, "do_mau", lambda *a, **k: mau)
    monkeypatch.setattr(cd, "doc_state", lambda *a, **k: truoc_state or {})
    return cd.main(list(argv))


def test_main_xanh_im_lang_ma_0(monkeypatch, tmp_path, capsys):
    assert _chay_main(monkeypatch, tmp_path, _mau(t=time.time()), argv=["--im-khi-on"]) == 0
    assert capsys.readouterr().out == ""


def test_main_do_in_huong_dan_va_ma_2_khong_xoa_gi(monkeypatch, tmp_path, capsys):
    mau = _mau(t=time.time(), log_mb=24000, tep=24796)
    assert _chay_main(monkeypatch, tmp_path, mau, argv=["--im-khi-on"]) == 2
    out = capsys.readouterr().out
    assert "🔴" in out and "Sync Issues" in out and "KHÔNG bấm Reset" in out and "không xoá gì" in out


def test_main_khong_do_duoc_la_ma_3_va_in_trang(monkeypatch, tmp_path, capsys):
    m = _mau(t=time.time())
    m["dia_trong"] = None
    assert _chay_main(monkeypatch, tmp_path, m, argv=["--im-khi-on"]) == 3
    assert "⚪" in capsys.readouterr().out


def test_main_thong_bao_chi_goi_mot_lan_trong_60_phut(monkeypatch, tmp_path):
    goi = []
    monkeypatch.setattr(cd, "thong_bao_he_thong", lambda nd: goi.append(nd) or True)
    mau = _mau(t=time.time(), log_mb=24000, tep=24796)
    _chay_main(monkeypatch, tmp_path, mau, argv=["--thong-bao"])
    assert len(goi) == 1
    _chay_main(monkeypatch, tmp_path, mau, truoc_state={"thong_bao_luc": mau["t"] - 120}, argv=["--thong-bao"])
    assert len(goi) == 1, "lượt sau 2 phút không được thông báo lại"


# ---- launchd ----------------------------------------------------------------------------------------------------------
def test_plist_chay_moi_5_phut_chi_do_va_bao():
    d = plistlib.loads(cd.tao_plist("/usr/bin/python3", Path("/x/tools/canh_dia_onedrive.py")))
    assert d["Label"] == cd.NHAN_LAUNCHD and d["StartInterval"] == 300 and d["RunAtLoad"] is True
    assert d["ProgramArguments"] == ["/usr/bin/python3", str(Path("/x/tools/canh_dia_onedrive.py")), "--im-khi-on", "--thong-bao"]
    assert not any(k in d for k in ("KeepAlive", "WatchPaths"))


def test_cai_launchd_mac_dinh_la_chay_kho_khong_ghi_gi(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(cd.sys, "platform", "darwin")
    monkeypatch.setattr(cd.os, "getuid", lambda: 501, raising=False)   # Windows không có os.getuid (CLAUDE.md §0.9)
    monkeypatch.setattr(cd.Path, "home", classmethod(lambda c: tmp_path))
    chay = []
    monkeypatch.setattr(cd.subprocess, "run", lambda *a, **k: chay.append(a) or None)
    assert cd.cai_launchd(False, False) == 0 and cd.cai_launchd(False, True) == 0
    assert chay == [] and not (tmp_path / "Library").exists(), "chạy khô không được ghi/gọi launchctl"
    assert "CHẠY KHÔ" in capsys.readouterr().out


def test_cai_launchd_thieu_getuid_thi_tu_choi_khong_sap(monkeypatch, capsys):
    monkeypatch.setattr(cd.sys, "platform", "darwin")
    monkeypatch.delattr(cd.os, "getuid", raising=False)
    assert cd.cai_launchd(True, False) == 3 and "uid" in capsys.readouterr().out


def test_cai_launchd_khong_phai_mac_la_mo_ta_ro_khong_gia_vo(monkeypatch, capsys):
    monkeypatch.setattr(cd.sys, "platform", "win32")
    assert cd.cai_launchd(True, False) == 3 and "Task Scheduler" in capsys.readouterr().out


def test_cong_cu_khong_co_lenh_xoa_hay_dung_tien_trinh():
    """Chốt chặn tính CHỈ ĐO: mã nguồn không được gọi xoá tệp/giết tiến trình (trừ gỡ plist của chính nó)."""
    nguon = (REPO / "tools" / "canh_dia_onedrive.py").read_text(encoding="utf-8")
    import ast
    cay = ast.parse(nguon)
    goi = {f"{n.func.value.id}.{n.func.attr}" for n in ast.walk(cay)
           if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)}
    cam = {"shutil.rmtree", "os.remove", "os.kill", "os.killpg"}
    assert not (goi & cam), goi & cam
    assert ".unlink" in nguon and nguon.count(".unlink(") <= 1, "unlink chỉ dùng để gỡ plist của chính công cụ"


def test_main_ghi_state_vao_duong_da_va_khong_dung_state_that(monkeypatch, tmp_path):
    """03/10/2026: `ghi_state(d, duong_dan=TEP_STATE)` chốt đường dẫn lúc import ⇒ test vá TEP_STATE mà main() vẫn ghi vào
    state/ THẬT của repo (phát hiện vì cây worktree bẩn sau khi chạy bộ test)."""
    tep = tmp_path / "state-gia" / "canh.json"
    monkeypatch.setattr(cd, "TEP_STATE", tep)
    mau = _mau(t=1000.0)
    monkeypatch.setattr(cd, "do_mau", lambda *a, **k: mau)
    cd.main(["--im-khi-on"])
    assert tep.exists() and cd.doc_state()["mau"]["t"] == 1000.0


# ---- 27/12/2026: hai nơi đo có quyền đọc khác nhau -----------------------------------------------------------------------
@pytest.mark.parametrize("phut, do_gia", [(504 / 192, 192), (504 / 108, 108)])
def test_ca_do_27_12_mau_nen_thieu_mot_thu_muc_khong_ra_do_gia(phut, do_gia):
    """Đúng hai lần báo giả: mẫu nền 11 tệp (không mở được FileProviderLogs), phiên đếm thêm 504 tệp ở đó."""
    nen = _mau(t=1000.0, thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: KHONG_MO})
    phien = _mau(t=1000.0 + phut * 60, thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: _dem(504, 57)})
    assert round((phien["log_tep"] - nen["log_tep"]) / phut) == do_gia, "tổng trừ tổng ra đúng con số đã báo giả"
    assert cd.phan_loai(phien, nen) == ("XANH", [])


def test_khong_co_thu_muc_chung_thi_khong_ket_luan_toc_do():
    truoc = _mau(t=1000.0, thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: KHONG_MO})
    sau = _mau(t=1300.0, thu_muc={LOG_CHINH: KHONG_MO, LOG_FP: _dem(9000, 5)})
    assert cd.toc_do_log(sau, truoc) == {}
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "THIEU" and not any("TĂNG NÓNG" in x for x in ly)


def test_khong_mo_duoc_mot_thu_muc_thi_khong_xanh_khong_do_va_noi_ro_thu_muc():
    muc, ly = cd.phan_loai(_mau(thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: KHONG_MO}), None)
    assert muc == "THIEU" and len(ly) == 1
    assert LOG_FP in ly[0] and "KHÔNG mở được" in ly[0] and "EPERM" in ly[0] and LOG_CHINH not in ly[0]


def test_thieu_quyen_khong_che_bao_do_that_o_phan_mo_duoc():
    truoc = _mau(t=1000.0, thu_muc={LOG_CHINH: _dem(100, 10), LOG_FP: KHONG_MO})
    sau = _mau(t=1600.0, thu_muc={LOG_CHINH: _dem(640, 12), LOG_FP: KHONG_MO})       # +54 tệp/phút ở thư mục cả hai cùng mở được
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "DO" and "+54 tệp/phút" in ly[0] and LOG_CHINH in ly[0]
    assert any("KHÔNG mở được" in x for x in ly), "đang đỏ vẫn phải nói còn phần chưa đo"
    assert cd.phan_loai(_mau(dia_gib=15, thu_muc=sau["thu_muc"]), None)[0] == "VANG"


def test_thu_muc_vua_duoc_don_khong_che_thu_muc_dang_tang():
    truoc = _mau(t=1000.0, thu_muc={LOG_CHINH: _dem(900, 90), LOG_FP: _dem(500, 50)})
    sau = _mau(t=1600.0, thu_muc={LOG_CHINH: _dem(10, 1), LOG_FP: _dem(1040, 104)})
    muc, ly = cd.phan_loai(sau, truoc)
    assert muc == "DO" and "+54 tệp/phút" in ly[0] and LOG_FP in ly[0] and LOG_CHINH not in ly[0]


def test_lan_do_truoc_con_thieu_thi_khong_lam_moc():
    """Thiếu ở lần đo TRƯỚC (hết hạn, sót mục con) cũng ra hiệu số giả y như thiếu cả thư mục; thiếu ở lần SAU thì tốc độ chỉ thấp hơn thật."""
    sau = _mau(t=1600.0, thu_muc={LOG_FP: _dem(9000, 90)})
    for truoc in (_dem(100, 1, do_do=True), _dem(100, 1, loi="PermissionError EPERM")):
        assert cd.toc_do_log(sau, _mau(t=1000.0, thu_muc={LOG_FP: truoc})) == {}
    sau_do_dang = _mau(t=1600.0, thu_muc={LOG_FP: _dem(9000, 90, do_do=True)})
    assert cd.phan_loai(sau_do_dang, _mau(t=1000.0, thu_muc={LOG_FP: _dem(100, 1)}))[0] == "DO"


def test_mau_cu_chua_co_truong_moi_van_doc_duoc():
    """Không biết mẫu cũ đã đếm thư mục nào ⇒ không suy tốc độ log; tốc độ giảm của đĩa thì vẫn tính như trước."""
    phien = _mau(t=1300.0, thu_muc={LOG_CHINH: _dem(11, 0.2), LOG_FP: _dem(504, 57)})
    assert cd.phan_loai(phien, _mau_cu(1000.0, 11, 0.2)) == ("XANH", [])
    muc, ly = cd.phan_loai(phien, _mau_cu(1000.0, 11, 0.2, dia_gib=103.0))
    assert muc == "VANG" and "đĩa giảm" in ly[0]


def _tu_choi(monkeypatch):
    """Tập đường dẫn bị từ chối mở: `scandir` ném EPERM còn `stat` vẫn trả lời, đúng điều tác vụ nền gặp trên macOS."""
    cam: set[str] = set()
    that = os.scandir

    def gia(duong="."):
        if str(duong) in cam:
            raise PermissionError(errno.EPERM, "Operation not permitted", str(duong))
        return that(duong)
    monkeypatch.setattr(cd.os, "scandir", gia)
    return cam


def test_thu_muc_khong_mo_duoc_la_khong_do_duoc_khong_phai_0(monkeypatch, tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    for d in (a, b):
        d.mkdir()
        (d / "x.log").write_bytes(b"1" * 100)
    _tu_choi(monkeypatch).add(str(b))
    d = cd.dem_thu_muc([a, b])
    assert d["thu_muc"][cd.khoa_thu_muc(b)] == KHONG_MO
    assert d["thu_muc"][cd.khoa_thu_muc(a)] == {"mo_duoc": True, "tep": 1, "byte": 100, "do_do": False, "loi": None}
    assert (d["tep"], d["byte"]) == (1, 100)
    ca_hai = cd.do_mau([b])
    assert ca_hai["co_log"] is True and ca_hai["log_tep"] is None and ca_hai["log_byte"] is None, "không mở được cái nào ⇒ không có tổng"
    assert cd.mo_ta_log(ca_hai) == "log KHÔNG đo được" and cd.phan_loai({**ca_hai, "dia_trong": 100 * GIB}, None)[0] == "THIEU"


def test_thu_muc_con_khong_mo_duoc_la_can_duoi_va_noi_ra(monkeypatch, tmp_path):
    con = tmp_path / "con"
    con.mkdir()
    (tmp_path / "x.log").write_bytes(b"1" * 100)
    _tu_choi(monkeypatch).add(str(con))
    v = cd.do_mau([tmp_path])["thu_muc"][cd.khoa_thu_muc(tmp_path)]
    assert v == {"mo_duoc": True, "tep": 1, "byte": 100, "do_do": False, "loi": "PermissionError EPERM"}
    muc, ly = cd.phan_loai(_mau(thu_muc={LOG_CHINH: v}), None)
    assert muc == "THIEU" and "CẬN DƯỚI" in ly[0]


@pytest.mark.parametrize("loi_tep, mong", [(PermissionError(errno.EACCES, "x"), "PermissionError EACCES"),
                                           (FileNotFoundError(errno.ENOENT, "x"), None)])
def test_tep_khong_hoi_duoc_dung_luong_la_do_thieu_tep_vua_mat_thi_khong(monkeypatch, tmp_path, loi_tep, mong):
    def hong(**k):
        raise loi_tep
    tep = SimpleNamespace(path="x", is_dir=lambda **k: False, is_file=lambda **k: True, stat=hong)
    monkeypatch.setattr(cd.os, "scandir", lambda d=".": contextlib.nullcontext([tep]))
    assert cd.dem_mot_thu_muc(tmp_path, time.monotonic() + 60)["loi"] == mong


def test_thu_muc_con_vua_bi_don_mat_thi_khong_phai_do_thieu(monkeypatch, tmp_path):
    """OneDrive dọn nhật ký ngay lúc đang đếm: không còn gì để đếm, nên không được biến thành «không đọc được»."""
    con = tmp_path / "con"
    con.mkdir()
    that = os.scandir

    def gia(duong="."):
        if str(duong) == str(con):
            raise FileNotFoundError(errno.ENOENT, "No such file or directory", str(duong))
        return that(duong)
    monkeypatch.setattr(cd.os, "scandir", gia)
    v = cd.do_mau([tmp_path])["thu_muc"][cd.khoa_thu_muc(tmp_path)]
    assert v == {"mo_duoc": True, "tep": 0, "byte": 0, "do_do": False, "loi": None}


def test_het_han_truoc_khi_toi_luot_khong_tinh_la_0(tmp_path):
    d = cd.dem_thu_muc([tmp_path], han_giay=-1)
    assert d["tep"] is None and d["thu_muc"][cd.khoa_thu_muc(tmp_path)]["mo_duoc"] is False
    mau = _mau(thu_muc=d["thu_muc"])
    muc, ly = cd.phan_loai(mau, None)
    assert muc == "VANG" and any("CẬN DƯỚI" in x for x in ly) and not any("KHÔNG mở được" in x for x in ly)
    assert cd.mo_ta_log(mau) == "log KHÔNG đo được"


def test_bi_tu_choi_hoi_van_la_thu_muc_co_that(monkeypatch, tmp_path):
    tep = tmp_path / "tep"
    tep.write_text("x")
    assert [cd._co_that(p) for p in (tmp_path, tep, tmp_path / "khong-co", tep / "con")] == [True, False, False, False]
    that = os.stat

    def gia(duong, *a, **k):
        if str(duong) == str(tmp_path):
            raise PermissionError(errno.EPERM, "Operation not permitted")
        return that(duong, *a, **k)
    monkeypatch.setattr(cd.os, "stat", gia)
    assert cd._co_that(tmp_path) is True


class _MayGia:
    """Một máy: hai thư mục log, một state chung. `nen()` là tác vụ nền 5 phút (không mở được FileProviderLogs), `phien()` là hook đầu
    phiên, `chay_tay()` là bác sĩ gõ lệnh (cả hai mở được hết). Chạy qua `main()` và phép đếm thật; chỉ giả đồng hồ, dung lượng đĩa, nội
    dung hai thư mục (đếm hàng nghìn tệp mà không ghi tệp nào ra đĩa) và quyền mở."""

    def __init__(self, monkeypatch, tmp_path, capsys):
        self.log, self.fp = tmp_path / "Logs" / "OneDrive", tmp_path / "FileProviderLogs"
        self.so_tep, self.cam = {str(self.log): 11, str(self.fp): 504}, set()
        self.capsys, self.t, self.trong_gib = capsys, 0.0, 100
        self.state, self.thong_bao = tmp_path / "state" / "canh.json", []
        do_that, quet_that = cd.do_mau, os.scandir
        tep = SimpleNamespace(path="x", is_dir=lambda **k: False, is_file=lambda **k: True, stat=lambda **k: SimpleNamespace(st_size=20))

        def quet(duong="."):
            if str(duong) in self.cam:
                raise PermissionError(errno.EPERM, "Operation not permitted", str(duong))
            return contextlib.nullcontext([tep] * self.so_tep[str(duong)]) if str(duong) in self.so_tep else quet_that(duong)
        monkeypatch.setattr(cd.os, "scandir", quet)
        monkeypatch.setattr(cd, "TEP_STATE", self.state)
        monkeypatch.setattr(cd.shutil, "disk_usage", lambda p: SimpleNamespace(total=228 * GIB, free=self.trong_gib * GIB))
        monkeypatch.setattr(cd, "do_mau", lambda: do_that([self.log, self.fp], bay_gio=1_798_000_000.0 + self.t))
        monkeypatch.setattr(cd, "thong_bao_he_thong", lambda nd, td="đỏ": self.thong_bao.append((td, nd)) or True)

    def _chay(self, phut, argv):
        self.t = phut * 60
        ma = cd.main(argv)
        return ma, self.capsys.readouterr().out, json.loads(self.state.read_text(encoding="utf-8"))

    def nen(self, phut, mo_duoc=False):
        self.cam = set() if mo_duoc else {str(self.fp)}
        try:
            return self._chay(phut, ["--im-khi-on", "--thong-bao"])
        finally:
            self.cam = set()

    def phien(self, phut):
        return self._chay(phut, ["--im-khi-on"])

    def chay_tay(self, phut):
        return self._chay(phut, [])


@pytest.fixture
def may(monkeypatch, tmp_path, capsys):
    return _MayGia(monkeypatch, tmp_path, capsys)


def test_mo_phien_ngay_sau_mau_nen_hai_lan_deu_im(may):
    """Tiêu chí xong của phiên sửa: mở phiên hai lần lúc tác vụ nền vừa ghi mẫu mà không còn đỏ giả."""
    assert may.nen(0)[0] == 3
    for nen, phien in ((5, 5 + 504 / 192), (10, 10 + 504 / 108)):
        may.nen(nen)
        assert may.phien(phien)[:2] == (0, "")


def test_tac_vu_nen_ghi_dung_su_that_vao_state(may):
    ma, out, st = may.nen(0)
    fp = cd.khoa_thu_muc(may.fp)
    assert ma == 3 and st["muc"] == "THIEU" and fp in st["ly_do"][0] and out.startswith("⚪") and "chỉ phần mở được" in out
    assert st["mau"]["log_tep"] == 11 and st["mau"]["thu_muc"][fp]["tep"] is None
    assert st["thong_bao_luc"] == 0, "thiếu quyền đọc không phải báo động đỏ"
    assert st["nhip_ket_noi"]["trang_thai"] != "nhuong_dia_chua_xanh", "tác vụ nền đo thiếu ở mọi lượt: nhường là nhịp KN-07 dừng hẳn"


def test_vong_lap_that_o_thu_muc_nen_khong_mo_duoc_van_ra_do_o_phien_sau(may):
    """Mẫu nền chen giữa không được xoá mốc: nếu chỉ so với mẫu liền trước thì FileProviderLogs không bao giờ còn tốc độ."""
    may.phien(0)
    may.nen(5)
    may.so_tep[str(may.fp)] += 54 * 8
    may.nen(6)
    ma, out, _ = may.phien(8)
    assert ma == 2 and "+54 tệp/phút" in out and cd.khoa_thu_muc(may.fp) in out


def test_moc_qua_3_gio_thi_bo(may):
    may.phien(0)
    may.so_tep[str(may.fp)] += 9000
    assert may.phien(181)[:2] == (0, "")


def test_thieu_quyen_chi_thong_bao_mot_lan_ke_ca_khi_co_phien_chen_giua(may):
    for i in range(6):
        may.nen(5 * i)
        may.phien(5 * i + 3)
    assert len(may.thong_bao) == 1
    tieu_de, noi_dung = may.thong_bao[0]
    assert "canh chưa đủ" in tieu_de and "FileProviderLogs" in noi_dung and len(noi_dung) <= 180
    may.nen(40, mo_duoc=True)
    assert len(may.thong_bao) == 1
    may.nen(45)
    assert len(may.thong_bao) == 2, "mất quyền lần nữa thì phải báo lại"


def test_dang_do_thi_nhuong_thong_bao_do_het_do_moi_bao_thieu(may):
    may.trong_gib = 9
    may.nen(0)
    assert [td for td, _ in may.thong_bao] == ["đỏ"]
    may.trong_gib = 100
    may.nen(70)
    assert len(may.thong_bao) == 2 and "canh chưa đủ" in may.thong_bao[1][0]


def test_chay_tay_noi_tac_vu_nen_dang_mu_o_dau_con_hook_thi_im(may):
    may.nen(0)
    assert may.phien(3)[1] == ""
    ma, out, _ = may.chay_tay(6)
    assert ma == 0 and "🟢" in out and "Tác vụ nền" in out and cd.khoa_thu_muc(may.fp) in out


def test_state_cu_that_chay_tron_main_va_nang_len_khuon_moi(may):
    may.state.parent.mkdir(parents=True)
    may.state.write_text(json.dumps({"mau": _mau_cu(1_798_000_000.0 - 300, 11, 0.2), "muc": "XANH", "ly_do": [], "thong_bao_luc": 5.0}),
                         encoding="utf-8", newline="\n")
    ma, out, st = may.phien(0)
    assert (ma, out) == (0, "") and set(st["moc_log"]) == {cd.khoa_thu_muc(may.log), cd.khoa_thu_muc(may.fp)}
    assert st["thong_bao_luc"] == 5.0 and st["thieu_da_bao"] == []


@pytest.mark.parametrize("hong", [{"moc_log": "x", "thieu_da_bao": "x", "mau": []}, {"moc_log": {"a": 1, "b": {"t": "x"}}, "mau": {"thu_muc": []}}])
def test_state_hong_o_truong_moi_khong_lam_sap(may, hong):
    may.state.parent.mkdir(parents=True)
    may.state.write_text(json.dumps(hong), encoding="utf-8", newline="\n")
    assert may.phien(0)[:2] == (0, "")
