"""Chốt I5 (13/12/2026) — `tools/endnote_anh_chup.py` + điểm phóng trong `khoa_ghi_endnote._tha_khoa`.

Ảnh chụp số đếm thư viện EndNote sau mỗi lần NHẢ khoá ghi thật; CHỈ ĐỌC EndNote; ghi `state/endnote-anh-chup.json`, KHÔNG BAO GIỜ vào
`EBM_MASTER` (KN-01 — đổi đích cần bác sĩ sửa nguyên tắc); cờ `EBM_ENDNOTE_ANH_CHUP` TẮT mặc định. Dữ liệu GIẢ (sdb.eni tạm).
Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_endnote_anh_chup_20261213.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sqlite3
import struct
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


A = _nap("endnote_anh_chup_t", "endnote_anh_chup.py")
SK = _nap("endnote_suc_khoe_anh_chup_t", "endnote_suc_khoe.py")
KG = _nap("khoa_ghi_endnote_anh_chup_t", "khoa_ghi_endnote.py")
LUC = dt.datetime(2026, 12, 13, 9, 0, tzinfo=dt.timezone(dt.timedelta(hours=7)))


def _members(rec):
    return b"\x00\x00\x00\x02" + struct.pack("<I", len(rec)) + b"".join(struct.pack("<I", r) for r in rec)


@pytest.fixture
def thu_vien(tmp_path):
    tv = tmp_path / "Lib.enl"
    tv.write_bytes(b"enl")
    sdb = tmp_path / "Lib.Data" / "sdb"
    sdb.mkdir(parents=True)
    kn = sqlite3.connect(sdb / "sdb.eni")
    kn.executescript("""
        CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, title TEXT, year TEXT, accession_number TEXT,
                           electronic_resource_number TEXT);
        CREATE TABLE groups (group_id INTEGER PRIMARY KEY, spec BLOB, members BLOB);
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
    """)
    kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?)", [(1, 0, "Tiêu đề bí mật", "", "", ""), (2, 0, "", "", "", ""),
                                                             (3, 1, "", "", "", "")])
    kn.executemany("INSERT INTO groups VALUES (?,?,?)", [(1, b"<group><name>Tim</name><rule>TYPE;1</rule></group>", _members([1])),
                                                          (2, b"<group><name>tim</name><rule>TYPE;1</rule></group>", _members([2])),
                                                          (3, b"<group><name>Hong</name><rule>TYPE;1</rule></group>", b"xx")])
    kn.execute("INSERT INTO file_res VALUES (1, '1/a.pdf', 1, 0)")
    kn.commit()
    kn.close()
    return tv


def test_co_tat_mac_dinh(tmp_path):
    assert A.bat({}, tmp_path) == (False, "")
    (tmp_path / ".ebm-endnote.json").write_text(json.dumps({"endnote_anh_chup": "true"}), encoding="utf-8")
    assert A.bat({}, tmp_path)[0] is False, "khoá khai phải đúng kiểu true"
    (tmp_path / ".ebm-endnote.json").write_text(json.dumps({"endnote_anh_chup": True}), encoding="utf-8")
    assert A.bat({}, tmp_path)[0] is True and A.bat({A.BIEN_CO: "tat"}, tmp_path)[0] is False, "biến môi trường thắng"
    assert A.bat({A.BIEN_CO: "co-le"}, tmp_path)[0] is False and A.bat({A.BIEN_CO: "co-le"}, tmp_path)[1], "cờ hỏng ⇒ báo, tắt"


def test_chup_chi_doc_khong_tieu_de_va_idempotent(thu_vien, tmp_path):
    truoc = sorted((p.as_posix(), p.read_bytes()) for p in thu_vien.parent.rglob("*") if p.is_file())
    anh, loi = A.chup(thu_vien, SK)
    assert loi == "" and anh["ban_ghi"] == {"trong_thu_vien": 2, "thung_rac": 1, "co_tep": 1}, anh
    assert anh["so_nhom"] == 3 and anh["so_ten_nhom_trung"] == 1 and anh["nhom_khong_do_duoc"] == [3] and anh["so_tep_dinh_kem"] == 1
    assert "Tiêu đề bí mật" not in json.dumps(anh, ensure_ascii=False) and "Tim" not in json.dumps(anh, ensure_ascii=False)
    assert sorted((p.as_posix(), p.read_bytes()) for p in thu_vien.parent.rglob("*") if p.is_file()) == truoc, "CHỈ ĐỌC EndNote"
    tep = tmp_path / "state" / "endnote-anh-chup.json"
    assert A.ghi(anh, tep, LUC) is True
    noi_dung = tep.read_bytes()
    assert A.ghi(A.chup(thu_vien, SK)[0], tep, LUC + dt.timedelta(hours=3)) is False and tep.read_bytes() == noi_dung, \
        "thư viện không đổi ⇒ không ghi lại (KN-11)"
    kn = sqlite3.connect(thu_vien.with_suffix(".Data") / "sdb" / "sdb.eni")
    kn.execute("UPDATE refs SET trash_state = 1 WHERE id = 2")
    kn.commit()
    kn.close()
    assert A.ghi(A.chup(thu_vien, SK)[0], tep, LUC) is True and json.loads(tep.read_text(encoding="utf-8"))["ban_ghi"]["thung_rac"] == 2
    kn = sqlite3.connect(thu_vien.with_suffix(".Data") / "sdb" / "sdb.eni")
    kn.execute("UPDATE groups SET members = ? WHERE group_id = 1", (_members([1, 2]),))
    kn.commit()
    kn.close()
    assert A.ghi(A.chup(thu_vien, SK)[0], tep, LUC) is True, "đổi thành viên nhóm (số đếm tổng không đổi) ⇒ vân tay đổi ⇒ ghi lại"


def test_khong_do_duoc_khong_ghi_de_anh_tot(tmp_path, thu_vien):
    tep = tmp_path / "anh.json"
    A.ghi(A.chup(thu_vien, SK)[0], tep, LUC)
    tot = tep.read_bytes()
    assert A.chup(tmp_path / "vang.enl", SK) == (None, "tệp thư viện .enl vắng (OneDrive chưa tải về?)")
    rc = A.main(["--ghi", "--thu-vien", str(tmp_path / "vang.enl"), "--dich", str(tep)])
    assert rc == 2 and tep.read_bytes() == tot, "không đo được ⇒ mã 2, ảnh tốt giữ nguyên"


def test_kn01_khong_bao_gio_ghi_vao_ebm_master(tmp_path, thu_vien):
    anh = A.chup(thu_vien, SK)[0]
    cam = tmp_path / "EBM_MASTER" / "endnote-anh-chup.json"
    with pytest.raises(ValueError):
        A.ghi(anh, cam, LUC)
    assert A.main(["--ghi", "--thu-vien", str(thu_vien), "--dich", str(cam)]) == 4
    assert A.main(["--phong-nen", "--thu-vien", str(thu_vien), "--dich", str(tmp_path / "ebm_master" / "x.json")]) == 4
    assert not cam.exists() and not (tmp_path / "ebm_master").exists()
    assert A.TEP_ANH == REPO / "state" / "endnote-anh-chup.json"


def test_phong_nen_co_tat_khong_lam_gi_co_bat_ghi(tmp_path, thu_vien, monkeypatch):
    tep = tmp_path / "anh.json"
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.delenv(A.BIEN_CO, raising=False)
    assert A.main(["--phong-nen", "--thu-vien", str(thu_vien), "--dich", str(tep)]) == 0 and not tep.exists(), "cờ tắt ⇒ 0 tệp"
    monkeypatch.setenv(A.BIEN_CO, "1")
    assert A.main(["--phong-nen", "--thu-vien", str(thu_vien), "--dich", str(tep)]) == 0 and tep.exists()
    assert A.main(["--phong-nen", "--thu-vien", str(tmp_path / "vang.enl"), "--dich", str(tep)]) == 0, "lượt nền luôn 0 (KN-09)"


def test_tha_khoa_phong_anh_chup_chi_khi_co_bat(monkeypatch):
    lenh: list = []
    assert KG._phong_anh_chup(spawner=lenh.append, bo_qua=lambda: False, co=lambda: False) is False and lenh == []
    assert KG._phong_anh_chup(spawner=lenh.append, bo_qua=lambda: True, co=lambda: True) is False and lenh == [], "pytest/ngoài Mac"
    assert KG._phong_anh_chup(spawner=lenh.append, bo_qua=lambda: False, co=lambda: True) is True
    assert lenh[0][1].endswith("endnote_anh_chup.py") and lenh[0][2:] == ["--phong-nen"]
    assert KG._phong_anh_chup(spawner=lambda x: 1 / 0, bo_qua=lambda: False, co=lambda: True) is False, "nuốt lỗi"
    monkeypatch.delenv("EBM_ENDNOTE_ANH_CHUP", raising=False)
    monkeypatch.setenv("HOME", "/khong-ton-tai-xyz")
    assert KG._co_anh_chup() is False, "TẮT mặc định"
    monkeypatch.setenv("EBM_ENDNOTE_ANH_CHUP", "1")
    assert KG._co_anh_chup() is True


def test_noi_day_tha_khoa_goi_ca_hai_lenh_phong():
    """Dòng THI HÀNH của `_tha_khoa`: nhả khoá thật ⇒ phóng đối chiếu ba nơi RỒI ảnh chụp EndNote."""
    nguon = (REPO / "tools" / "khoa_ghi_endnote.py").read_text(encoding="utf-8")
    than = nguon.split("def _tha_khoa(", 1)[1].split("\ndef ", 1)[0]
    dong = [d.strip() for d in than.splitlines() if d.strip() and not d.strip().startswith("#")]
    i = dong.index("if Path(tep) == _TEP_KHOA_THAT:")
    assert dong[i + 1:i + 3] == ["_phong_doi_chieu()", "_phong_anh_chup()"], dong
