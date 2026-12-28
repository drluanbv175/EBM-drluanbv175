#!/usr/bin/env python3
"""Hồi quy 28/12/2026 — bản đồ luôn chạy và luôn đúng bản mới (bác sĩ: «ghim bản đồ vào Chrome và đảm bảo bản đồ luôn được cập nhật»).

Hai điều phải giữ cùng lúc: mã mới thì bản đồ tự theo kịp, và không bao giờ mở lại giữa lúc bác sĩ hay agent đang làm dở."""
from __future__ import annotations

import http.client
import importlib.util
import json
import os
import plistlib
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str):
    sp = importlib.util.spec_from_file_location(f"_t_tt_{ten}", TOOLS / f"{ten}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


T = _nap("ban_do_3d_thuong_truc")
B = _nap("ban_do_3d_nghien_cuu")


# ── Dấu của mã ──
def test_dau_theo_noi_dung_khong_theo_gio_sua(tmp_path):
    a = tmp_path / "a.py"
    a.write_text("x = 1", encoding="utf-8")
    dau = T.bam_tep([a])
    os.utime(a, (1, 1))
    assert T.bam_tep([a]) == dau, "OneDrive chạm giờ sửa tệp không phải là mã đổi"
    a.write_text("x = 2", encoding="utf-8")
    assert T.bam_tep([a]) != dau
    a.unlink()
    assert T.bam_tep([a]) not in ("", dau), "tệp đang được thay thì không được coi là còn nguyên"


def test_canh_dung_nhung_tep_may_dang_giu(tmp_path, monkeypatch):
    (tmp_path / "tools").mkdir()
    (tmp_path / "ngoai").mkdir()
    for d in ("tools", "ngoai"):
        (tmp_path / d / f"mo_dun_{d}.py").write_text("X = 1\n", encoding="utf-8")
        monkeypatch.syspath_prepend(str(tmp_path / d))
    __import__("mo_dun_tools")
    __import__("mo_dun_ngoai")
    try:
        assert T.tep_dang_nap([tmp_path / "tools"]) == [(tmp_path / "tools" / "mo_dun_tools.py").resolve()]
    finally:
        sys.modules.pop("mo_dun_tools")
        sys.modules.pop("mo_dun_ngoai")
    giu = {p.name for p in B.tep_may_giu(tmp_path)}
    assert {"ban_do_3d_bac_si.py", "ban_do_3d_giao_viec.py", "ban_do_3d_thuong_truc.py", "hop_hoi_may.py", "quyet_dinh_cho.py"} <= giu


# ── Tự lấy bản mới ──
class MayGia:
    def __init__(self) -> None:
        self.dang_doi_ban = self.mo_lai = False
        self.tat = threading.Event()

    def shutdown(self) -> None:
        self.tat.set()


def _canh(dau, ranh=lambda: True, thu=lambda: True, cho=0.6):
    """Chạy vòng canh thật với nhịp ngắn; trả (máy, có mở lại không)."""
    may, dung = MayGia(), threading.Event()
    t = threading.Thread(target=T.canh_ma, args=(may, dung, dau, ranh, thu, 0.02), daemon=True)
    t.start()
    may.tat.wait(cho)
    dung.set()
    t.join(5)
    assert may.mo_lai == may.tat.is_set()
    return may


def _lan_luot(*ds):
    it = iter(ds)
    cuoi = [ds[0]]

    def dau():
        cuoi[0] = next(it, cuoi[0])
        return cuoi[0]
    return dau


def test_ma_doi_va_da_dung_yen_thi_mo_lai():
    assert _canh(_lan_luot("cu", "cu", "moi", "moi")).mo_lai


def test_ma_khong_doi_hoac_con_dang_keo_thi_khong_mo_lai():
    assert not _canh(lambda: "cu", cho=0.3).mo_lai
    dem, thu = iter(range(10 ** 6)), []
    assert not _canh(lambda: str(next(dem)), thu=lambda: thu.append(1) or True, cho=0.3).mo_lai, "mỗi nhịp một khác là đang kéo dở"
    assert not thu, "bản kéo dở thì chưa thử"


def test_dang_co_viec_thi_doi_xong_moi_mo_lai():
    ranh, thu = threading.Event(), []
    assert not _canh(_lan_luot("cu", "moi"), ranh=ranh.is_set, thu=lambda: thu.append(1) or True, cho=0.3).mo_lai
    assert not thu, "đang bận thì chưa thử: thử là chạy thêm một tiến trình mỗi nhịp"
    ranh.set()
    assert _canh(_lan_luot("cu", "moi"), ranh=ranh.is_set).mo_lai


def test_viec_vua_vao_luc_dang_thu_ban_moi_thi_khong_bi_cat():
    """Thử bản mới mất vài giây. Bác sĩ bấm trong lúc đó thì việc ấy phải chạy trọn."""
    viec = []

    def thu():
        viec.append("vừa giao")
        return True
    may = _canh(_lan_luot("cu", "moi"), ranh=lambda: not viec, thu=thu, cho=0.3)
    assert viec and not may.mo_lai and not may.dang_doi_ban, "không mở lại, và phải nhận việc trở lại"


def test_ban_hong_thi_giu_ban_dang_chay_va_khong_thu_mai():
    lan = []
    may = _canh(_lan_luot("cu", "hong"), thu=lambda: lan.append(1) or False, cho=0.4)
    assert not may.mo_lai and len(lan) == 1
    lan.clear()
    assert _canh(_lan_luot("cu", "hong", "hong", "hong", "tot"), thu=lambda: lan.append(1) or len(lan) > 1).mo_lai, "có bản sửa thì thử lại"


# ── Máy chủ ──
@pytest.fixture()
def may(tmp_path, monkeypatch):
    yk = tmp_path / "medical-ebm-automation"
    (yk / "exports" / "de-tai-mau").mkdir(parents=True)
    (yk / "exports" / "de-tai-mau" / "study_meta.json").write_text('{"title": "Đề tài mẫu"}', encoding="utf-8")
    monkeypatch.setattr(B, "doc_cau_truc", lambda _yk: {"agent": [], "cong": []})
    m = B.tao_may_chu(tmp_path)
    threading.Thread(target=m.serve_forever, daemon=True).start()
    yield m
    m.shutdown()
    m.server_close()


def _goi(cong, kieu, duong, than=None, **dau):
    k = http.client.HTTPConnection("127.0.0.1", cong, timeout=20)
    k.request(kieu, duong, body=json.dumps(than) if than is not None else None, headers={"Host": f"127.0.0.1:{cong}", **dau})
    r = k.getresponse()
    return r.status, r.read().decode("utf-8")


def _doi(dung, giay=5):
    """Máy chủ trả lời xong rồi mới hạ số đếm, nên bên hỏi có thể thấy câu trả lời trước."""
    het = time.time() + giay
    while time.time() < het and not dung():
        time.sleep(0.02)
    return dung()


def _may_trong_trang(cong):
    return json.loads(re.search(r'"may":(\{[^}]*\})', _goi(cong, "GET", "/")[1]).group(1))


def test_trang_va_trang_thai_noi_cung_mot_ban_va_doi_khi_khuon_doi(may, monkeypatch, tmp_path):
    cong = may.server_address[1]
    m = _may_trong_trang(cong)
    hoi = lambda: json.loads(_goi(cong, "GET", "/trang-thai", **{"X-Ma-Phien": m["ma"]})[1])["ban"]  # noqa: E731
    assert m["ban"] == hoi(), "lệch ngay từ đầu thì trang tải lại mãi"
    moi = tmp_path / "khuon.html"
    moi.write_text(B.MAU.read_text(encoding="utf-8") + "<!-- mới -->", encoding="utf-8")
    monkeypatch.setattr(B, "MAU", moi)
    assert hoi() != m["ban"] and _may_trong_trang(cong)["ban"] == hoi()


def test_ranh_chi_khi_khong_co_viec_nao_do_dang(may, monkeypatch):
    assert may.ranh()
    for doi_tuong, ten, ban in ((may.giao, "dang_chay", ["a"]), (may.xac_thuc, "dang", {"id": "x", "study": "s", "xong": True})):
        with monkeypatch.context() as mp:
            mp.setattr(doi_tuong, ten, lambda ban=ban: ban)
            assert not may.ranh(), ten
    may.canh.dang_do = "de-tai-mau"
    assert not may.ranh()
    may.canh.dang_do = None
    assert may.ranh()


def test_yeu_cau_dang_nhan_cung_tinh_la_ban(may, monkeypatch):
    """Hộp của máy chờ bấm tới ba phút: yêu cầu còn treo thì không được mở lại."""
    vao, ra = threading.Event(), threading.Event()
    monkeypatch.setattr(B.BS, "ghi_tra_loi", lambda *_a: vao.set() or ra.wait(10) or [])
    cong = may.server_address[1]
    dau = {"X-Ma-Phien": _may_trong_trang(cong)["ma"]}
    t = threading.Thread(target=_goi, args=(cong, "POST", "/tra-loi", {"study": "", "tra_loi": []}), kwargs=dau)
    t.start()
    assert vao.wait(5) and not may.ranh()
    ra.set()
    t.join(5)
    assert _doi(may.ranh)


def test_dang_doi_ban_thi_khong_nhan_viec_moi(may):
    cong = may.server_address[1]
    dau = {"X-Ma-Phien": _may_trong_trang(cong)["ma"]}
    may.dang_doi_ban = True
    ma, th = _goi(cong, "POST", "/viec", {"viec": "con_gi", "study": "de-tai-mau"}, **dau)
    assert ma == 503 and "bấm lại" in json.loads(th)["loi"] and _doi(may.ranh)


def test_ma_phien_giu_qua_lan_mo_lai_va_khong_truyen_cho_tien_trinh_con(monkeypatch, tmp_path):
    goi = []
    monkeypatch.setattr(T.os, "execv", lambda *a: goi.append(a))
    monkeypatch.delenv(T.BIEN_MA_PHIEN, raising=False)
    T.mo_lai(tmp_path / "x.py", ["--mo", "--thuong-truc"], "ma-cu")
    assert goi == [(sys.executable, [sys.executable, "-B", str(tmp_path / "x.py"), "--mo", "--thuong-truc", "--khong-trinh-duyet"])]
    assert T.ma_phien_truoc() == "ma-cu" and T.BIEN_MA_PHIEN not in os.environ and T.ma_phien_truoc() == ""


# ── Khởi động cùng máy ──
def test_plist_dung_khi_dang_nhap_tu_mo_lai_va_hien_duoc_hop(tmp_path):
    (tmp_path / ".claude-sach").mkdir()
    d = plistlib.loads(T.tao_plist("vn.drluan.ebm-ban-do-3d", ["py", "tep.py", "--mo"], tmp_path))
    assert d["RunAtLoad"] is True and d["KeepAlive"] is True and d["LimitLoadToSessionType"] == "Aqua"
    assert d["ProgramArguments"] == ["py", "tep.py", "--mo"] and d["ProcessType"] == "Interactive"
    mt = d["EnvironmentVariables"]
    assert mt["PATH"].startswith(f"{tmp_path}/.local/bin:") and mt["CLAUDE_CONFIG_DIR"] == str(tmp_path / ".claude-sach") and "CLAUDECODE" not in mt
    assert "CLAUDE_CONFIG_DIR" not in plistlib.loads(T.tao_plist("x", ["py"], tmp_path / "khac"))["EnvironmentVariables"]


@pytest.fixture()
def launchd_gia(monkeypatch, tmp_path):
    lenh = []
    monkeypatch.setattr(T.sys, "platform", "darwin")
    monkeypatch.setattr(T.os, "getuid", lambda: 501, raising=False)
    monkeypatch.setattr(T.Path, "home", classmethod(lambda _c: tmp_path))
    monkeypatch.setattr(T, "THU_MUC_NHAT_KY", tmp_path / "log")
    monkeypatch.setattr(T.time, "sleep", lambda _s: None)
    monkeypatch.setattr(T.subprocess, "run", lambda ds, **_k: lenh.append(ds) or subprocess.CompletedProcess(ds, 0, "", ""))
    return lenh


def test_chay_thu_thi_khong_dung_gi_ap_dung_moi_cai_va_go(launchd_gia, tmp_path, capsys):
    tep = tmp_path / "Library" / "LaunchAgents" / "vn.x.plist"
    assert T.cai_launchd("vn.x", ["py", "a.py"], ap_dung=False) == 0 and not launchd_gia and not tep.exists()
    assert "--go-launchd --ap-dung" in capsys.readouterr().out, "phải nói luôn cách gỡ"
    assert T.cai_launchd("vn.x", ["py", "a.py"], ap_dung=True) == 0 and tep.is_file()
    assert [x[1] for x in launchd_gia] == ["bootout", "bootstrap"]
    launchd_gia.clear()
    assert T.cai_launchd("vn.x", [], ap_dung=False, go=True) == 0 and tep.exists() and not launchd_gia
    assert T.cai_launchd("vn.x", [], ap_dung=True, go=True) == 0 and not tep.exists() and [x[1] for x in launchd_gia] == ["bootout"]


# ── Công tắc trên bản đồ ──
def _launchctl_gia(monkeypatch, **ma):
    """launchctl giả: mỗi lệnh con trả một mã thoát, không khai thì 0."""
    lenh = []
    monkeypatch.setattr(T.subprocess, "run", lambda ds, **_k: lenh.append(ds[1:]) or subprocess.CompletedProcess(ds, ma.get(ds[1], 0), "", "từ chối"))
    return lenh


def test_bat_cong_tac_ghi_tep_roi_nap_va_khong_bao_gio_go_tac_vu_dang_chay(launchd_gia, monkeypatch, tmp_path):
    """Tác vụ đang chạy có thể chính là máy chủ đang trả lời cú bấm: gỡ nó ra là bác sĩ bấm xong mất luôn bản đồ."""
    tep = tmp_path / "Library" / "LaunchAgents" / "vn.x.plist"
    lenh = _launchctl_gia(monkeypatch, print=113)
    assert T.dang_tu_mo("vn.x") is False
    T.dat_tu_mo("vn.x", ["py", "a.py"], True)
    assert T.dang_tu_mo("vn.x") is True and plistlib.loads(tep.read_bytes())["ProgramArguments"] == ["py", "a.py"]
    assert lenh == [["print", "gui/501/vn.x"], ["bootstrap", "gui/501", str(tep)]]
    lenh = _launchctl_gia(monkeypatch)
    T.dat_tu_mo("vn.x", ["py", "b.py"], True)
    assert lenh == [["print", "gui/501/vn.x"]] and plistlib.loads(tep.read_bytes())["ProgramArguments"] == ["py", "b.py"], "đã nạp rồi thì chỉ ghi tệp mới"
    lenh.clear()
    T.dat_tu_mo("vn.x", [], False)
    assert T.dang_tu_mo("vn.x") is False and lenh == [], "tắt chỉ bỏ lần đăng nhập sau, bản đang mở vẫn dùng được"
    T.dat_tu_mo("vn.x", [], False)


@pytest.mark.parametrize("cu", [None, b"ban cu"])
def test_macos_khong_nhan_thi_cong_tac_ve_nhu_cu(launchd_gia, monkeypatch, tmp_path, cu):
    tep = tmp_path / "Library" / "LaunchAgents" / "vn.x.plist"
    if cu:
        tep.parent.mkdir(parents=True)
        tep.write_bytes(cu)
    _launchctl_gia(monkeypatch, print=113, bootstrap=5)
    with pytest.raises(ValueError, match="từ chối.*Chưa đổi gì"):
        T.dat_tu_mo("vn.x", ["py"], True)
    assert (tep.read_bytes() if tep.exists() else None) == cu


def test_may_khong_co_launchd_thi_khong_co_cong_tac(monkeypatch):
    monkeypatch.setattr(T.sys, "platform", "linux")
    assert T.dang_tu_mo("vn.x") is None
    with pytest.raises(ValueError, match="Ban Do 3D Nghien Cuu"):
        T.dat_tu_mo("vn.x", ["py"], True)


def test_doi_cong_tac_chi_khi_nguoi_bam_hop_cua_may(monkeypatch):
    monkeypatch.delenv("CLAUDECODE", raising=False)
    da, hoi = [], []

    def chuan_bi(bat):
        return lambda: da.append(bat)

    def hop(tra):
        return lambda *a: hoi.append(a) or tra
    for bat, nut in ((True, "Bật tự mở"), (False, "Tắt tự mở")):
        with pytest.raises(ValueError, match=f"Chưa đổi gì.*{nut}"):
            B.BS.doi_tu_mo(bat, chuan_bi, hop(False))
        assert not da and hoi[-1][1:3] == (nut, "Không đổi"), "mặc định của hộp là không đổi"
        assert B.BS.doi_tu_mo(bat, chuan_bi, hop(True)) is bat and da.pop() is bat
    hoi.clear()
    for sai in (None, 1, "true", {}):
        with pytest.raises(ValueError):
            B.BS.doi_tu_mo(sai, chuan_bi, hop(True))
    with B.BS._MOT_HOP, pytest.raises(ValueError, match="chờ bấm"):
        B.BS.doi_tu_mo(True, chuan_bi, hop(True))

    def chua_duoc(_b):
        raise ValueError("chưa phải bản mới")
    with pytest.raises(ValueError, match="chưa phải bản mới"):
        B.BS.doi_tu_mo(True, chua_duoc, hop(True))
    monkeypatch.setenv("CLAUDECODE", "1")
    with pytest.raises(ValueError, match="phiên Claude"):
        B.BS.doi_tu_mo(True, chuan_bi, hop(True))
    assert not hoi and not da, "chưa đủ điều kiện thì không hỏi, và không làm"
    monkeypatch.delenv("CLAUDECODE")
    assert B.BS.doi_tu_mo(True, chuan_bi, hop(True)) is True, "lỗi ở trên không được giữ mất lượt hỏi"


def test_may_chu_nhan_cong_tac_va_trang_biet_dang_bat_hay_tat(may, monkeypatch):
    tt, dat, lenh = {"x": False}, [], ["py", "ban-do.py"]
    monkeypatch.setattr(B.TT, "dang_tu_mo", lambda nhan: tt["x"] if nhan == B.NHAN_LAUNCHD else pytest.fail("sai nhãn"))
    monkeypatch.setattr(B.TT, "dat_tu_mo", lambda nhan, ds, bat: dat.append((nhan, ds, bat)) or tt.update(x=bat))
    monkeypatch.setattr(B, "lenh_tu_mo", lambda goc: lenh)
    monkeypatch.setattr(B.BS, "doi_tu_mo", lambda bat, chuan_bi: chuan_bi(bat)() or bat)
    cong = may.server_address[1]
    m = _may_trong_trang(cong)
    dau = {"X-Ma-Phien": m["ma"]}
    hoi = lambda: json.loads(_goi(cong, "GET", "/trang-thai", **dau)[1])["tu_mo"]  # noqa: E731
    assert m["tu_mo"] is False and hoi() is False
    assert _goi(cong, "POST", "/tu-mo", {"bat": True})[0] == 403 and not dat, "không có mã phiên thì không nhận"
    assert json.loads(_goi(cong, "POST", "/tu-mo", {"bat": True}, **dau)[1]) == {"tu_mo": True} and hoi() is True and _may_trong_trang(cong)["tu_mo"] is True
    assert json.loads(_goi(cong, "POST", "/tu-mo", {"bat": False}, **dau)[1]) == {"tu_mo": False}
    assert dat == [(B.NHAN_LAUNCHD, lenh, True), (B.NHAN_LAUNCHD, [], False)]


def test_cai_luon_tro_vao_cay_chinh_va_tu_choi_khi_cay_chinh_chua_co_ban_nay(monkeypatch, tmp_path, capsys):
    goi = []
    monkeypatch.setattr(B.TT, "cai_launchd", lambda *a: goi.append(a) or 0)
    monkeypatch.setattr(B.TT, "chay_thu", lambda *_a: False)
    assert B.main(["--cai-launchd", "--ap-dung", "--goc", str(tmp_path)]) == 2 and not goi and "chưa phải bản mới" in capsys.readouterr().err
    monkeypatch.setattr(B.TT, "chay_thu", lambda *_a: True)
    assert B.main(["--cai-launchd", "--goc", str(tmp_path)]) == 0
    nhan, lenh, ap_dung, go = goi[0]
    assert lenh[2] == str(tmp_path / "tools" / "ban_do_3d_nghien_cuu.py") and "--thuong-truc" in lenh and (ap_dung, go) == (False, False)
    assert nhan == "vn.drluan.ebm-ban-do-3d"


def test_dia_chi_dang_ban_thi_doi_chu_khong_thoat():
    lan = iter([True, True, False])
    ngu = []
    T.doi_cong_trong(8977, 15, lambda _c: next(lan), ngu.append)
    assert ngu == [15, 15]
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        s.listen()
        cong = s.getsockname()[1]
        assert T.cong_co_nguoi(cong)
    assert not T.cong_co_nguoi(cong)


# ── Trọn đường, máy chủ thật ──
@pytest.mark.skipif(os.name == "nt", reason="Windows không thay được chính tiến trình đang chạy: mở lại bằng nút")
def test_ma_doi_tren_dia_thi_may_chu_that_tu_len_ban_moi_cung_so_tien_trinh(tmp_path):
    goc = tmp_path / "goc"
    shutil.copytree(TOOLS / "ban_do_3d_thu_vien", goc / "tools" / "ban_do_3d_thu_vien")
    for t in (*TOOLS.glob("ban_do_3d_*.*"), TOOLS / "hop_hoi_may.py", TOOLS / "quyet_dinh_cho.py"):
        shutil.copy2(t, goc / "tools" / t.name)
    con = {p.stem for p in TOOLS.glob("*.py")}  # mô-đun cùng thư mục mà các tệp trên nạp
    for t in list((goc / "tools").glob("*.py")):
        for ten in set(re.findall(r"^\s*(?:import|from) (\w+)", t.read_text(encoding="utf-8"), re.M)) & con:
            if not (goc / "tools" / f"{ten}.py").exists():
                shutil.copy2(TOOLS / f"{ten}.py", goc / "tools" / f"{ten}.py")
    yk = goc / "medical-ebm-automation"
    (yk / "tools").mkdir(parents=True)
    (yk / "config").mkdir()
    (yk / "exports").mkdir()
    (yk / "tools" / "gate_contract.py").write_text("_GATE_REQUIRED_STAKEHOLDERS = {}\n", encoding="utf-8")
    (yk / "tools" / "hoi_dong_cong.py").write_text("CONG = []\nTHAM_QUYEN = []\nNHIEM_VU = {}\n", encoding="utf-8")
    (yk / "config" / "nguyen_tac_cong.json").write_text('{"ten_cong": {}, "cong": {}}', encoding="utf-8")
    (yk / "config" / "phan_cong_cong_cu.json").write_text('{"cong_cu": {}}', encoding="utf-8")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        cong = s.getsockname()[1]
    tep = goc / "tools" / "ban_do_3d_nghien_cuu.py"
    tep.write_text(tep.read_text(encoding="utf-8").replace("target=TT.canh_ma, args=(may,", "target=TT.canh_ma, kwargs={'nhip': 0.3}, args=(may,"), encoding="utf-8")
    with (tmp_path / "loi.txt").open("wb") as f:
        p = subprocess.Popen([sys.executable, "-B", str(tep), "--mo", "--khong-trinh-duyet", "--thuong-truc", "--cong-mang", str(cong), "--goc", str(goc)],
                             stdout=f, stderr=f, env={**os.environ, "PYTHONUTF8": "1"})
    try:
        def cho(dung, giay=60):
            het = time.time() + giay
            while time.time() < het:
                try:
                    v = _may_trong_trang(cong)
                    if dung(v):
                        return v
                except (OSError, http.client.HTTPException, AttributeError):
                    pass
                time.sleep(0.2)
            raise AssertionError((tmp_path / "loi.txt").read_text(encoding="utf-8", errors="replace")[-3000:])
        dau = cho(lambda _v: True)
        (goc / "tools" / "hop_hoi_may.py").open("a", encoding="utf-8").write("\n# bản mới\n")
        sau = cho(lambda v: v["ban"] != dau["ban"])
        assert sau["ma"] == dau["ma"], "trang đang mở phải dùng được tới lúc nó tự tải lại"
        assert p.poll() is None, "cùng một tiến trình, không phải tắt rồi mở cái khác"
        (goc / "tools" / "quyet_dinh_cho.py").open("a", encoding="utf-8").write("\nđây không phải mã Python(\n")
        time.sleep(3)
        assert p.poll() is None and _may_trong_trang(cong)["ban"] == sau["ban"], "bản hỏng thì giữ bản đang chạy"
    finally:
        p.terminate()
        p.wait(20)
