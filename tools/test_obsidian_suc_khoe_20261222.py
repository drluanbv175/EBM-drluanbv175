# -*- coding: utf-8 -*-
"""Chốt `tools/obsidian_suc_khoe.py` (22/12/2026): đối chiếu vault ↔ CSDL OneDrive, làm mới liên kết trong Obsidian đang mở.

Mọi test dùng CSDL giả và hàm chạy lệnh giả: không chạm OneDrive hay ứng dụng Obsidian thật."""
import importlib.util
import json
import sqlite3
import sys
import unicodedata
from pathlib import Path, PureWindowsPath

import pytest

REPO = Path(__file__).resolve().parents[1]
_sp = importlib.util.spec_from_file_location("obsidian_suc_khoe_dut", REPO / "tools" / "obsidian_suc_khoe.py")
S = importlib.util.module_from_spec(_sp)
sys.modules[_sp.name] = S
_sp.loader.exec_module(S)


def _csdl(duong: Path, tep, thu_muc=(("v", "goc", "Vault"), ("s", "v", "Sơ đồ"))) -> Path:
    c = sqlite3.connect(str(duong))
    c.execute("CREATE TABLE od_ClientFolder_Records (resourceID TEXT, parentResourceID TEXT, folderName TEXT)")
    c.execute("CREATE TABLE od_ClientFile_Records (parentResourceID TEXT, fileName TEXT, fileStatus INTEGER)")
    c.executemany("INSERT INTO od_ClientFolder_Records VALUES (?,?,?)", thu_muc)
    c.executemany("INSERT INTO od_ClientFile_Records VALUES (?,?,?)", tep)
    c.commit()
    c.close()
    return duong


def _vault(tmp: Path, *tep) -> Path:
    v = tmp / "Vault"
    for t in tep:
        (v / t).parent.mkdir(parents=True, exist_ok=True)
        (v / t).write_text("x", encoding="utf-8", newline="\n")
    return v


def test_khop_het_thi_on_ke_ca_nfd_va_dau_hai_cham_ma_hoa(tmp_path):
    v = _vault(tmp_path, "a.md", "Sơ đồ/Tăng huyết áp.canvas", ".DS_Store")
    db = _csdl(tmp_path / "od.db", [("v", "a.md", 2), ("s", unicodedata.normalize("NFD", "Tăng huyết áp.canvas"), 2)])
    kq, loi = S.do_onedrive(v, db)
    assert loi == "" and S.on(kq) and kq["dia"] == kq["csdl"] == 2
    db2 = _csdl(tmp_path / "od2.db", [("v", "a.md (2026-12-12 09&#x3a;23&#x3a;24 +0000)", 2)])
    assert list(S.doc_csdl(db2, "Vault")) == ["a.md (2026-12-12 09:23:24 +0000)"]


def test_moi_kieu_lech_deu_lo_ra(tmp_path):
    v = _vault(tmp_path, "a.md", "moi.md", "Sơ đồ/x.canvas", "Sơ đồ/y.canvas")
    db = _csdl(tmp_path / "od.db", [("v", "a.md", 2), ("s", "x.canvas", 2), ("s", "x.canvas", 2), ("s", "y.canvas", 7), ("s", "mat.canvas", 2),
                                    ("khac", "ngoai.md", 7)])
    kq, _ = S.do_onedrive(v, db)
    assert not S.on(kq)
    assert kq["chua_ghi_nhan"] == ["moi.md"] and kq["chi_csdl"] == ["Sơ đồ/mat.canvas"]
    assert kq["trung_ten"] == ["Sơ đồ/x.canvas"] and kq["chua_dong_bo"] == ["Sơ đồ/y.canvas"], "tệp ngoài vault không được tính"
    for khoa in ("chua_ghi_nhan", "chi_csdl", "trung_ten", "chua_dong_bo"):
        sach = {k: ([] if isinstance(x, list) else x) for k, x in kq.items()}
        assert S.on(sach) and not S.on({**sach, khoa: ["t"]}), khoa


@pytest.mark.parametrize("thu_muc", [(("k", "goc", "Khác"),), (("v", "goc", "Vault"), ("w", "goc", "Vault"))])
def test_khong_nhan_dung_mot_vault_thi_khong_do_duoc(tmp_path, thu_muc):
    kq, loi = S.do_onedrive(_vault(tmp_path, "a.md"), _csdl(tmp_path / "od.db", [], thu_muc))
    assert kq is None and "thư mục tên «Vault»" in loi


def test_csdl_hong_hoac_vang_thi_noi_khong_do_duoc(tmp_path, monkeypatch):
    v = _vault(tmp_path, "a.md")
    (tmp_path / "hong.db").write_text("không phải sqlite", encoding="utf-8")
    kq, loi = S.do_onedrive(v, tmp_path / "hong.db")
    assert kq is None and "không đọc được" in loi
    monkeypatch.setattr(S, "duong_csdl", lambda home=None: None)
    assert S.do_onedrive(v)[0] is None


def test_do_khong_sua_csdl_goc(tmp_path):
    db = _csdl(tmp_path / "od.db", [("v", "a.md", 2)])
    truoc = db.read_bytes()
    S.do_onedrive(_vault(tmp_path, "a.md"), db)
    assert db.read_bytes() == truoc and sorted(p.name for p in tmp_path.iterdir()) == ["Vault", "od.db"]


# ───────────────────────────── ứng dụng Obsidian ─────────────────────────────
class May:
    def __init__(self, dang_mo=True, ra="", ma=0):
        self.dang_mo, self.ra, self.ma, self.lenh = dang_mo, ra, ma, []

    def __call__(self, lenh):
        self.lenh.append(lenh)
        return (0 if self.dang_mo else 1, "") if lenh[0] == "pgrep" else (self.ma, self.ra)


@pytest.fixture
def mac(monkeypatch):
    monkeypatch.setattr(S.sys, "platform", "darwin")
    monkeypatch.setattr(S.shutil, "which", lambda ten: "/usr/local/bin/" + ten)
    monkeypatch.setattr(S, "vault_dang_mo", lambda v, so=None: v != Path("/tam/Vault"))


def test_ung_dung_tat_thi_khong_goi_lenh_obsidian(mac):
    m = May(dang_mo=False)
    kq, loi = S.lam_moi_lien_ket(Path("/x/Vault"), m)
    assert kq is None and loi == "Obsidian không mở"
    assert [x[0] for x in m.lenh] == ["pgrep"], "gọi `obsidian` khi ứng dụng tắt sẽ tự mở ứng dụng"


def test_lam_moi_doc_dung_ket_qua_va_dung_vault(mac):
    m = May(ra="=> " + json.dumps({"vault": "/x/Vault", "truoc": 26, "sau": 0}) + "\n")
    assert S.lam_moi_lien_ket(Path("/x/Vault"), m) == ({"vault": "/x/Vault", "truoc": 26, "sau": 0}, "")
    assert m.lenh[-1][:3] == ["obsidian", "vault=Vault", "eval"]
    assert S.lam_moi_lien_ket(Path("/khac/Vault"), m) == (None, "Obsidian đang mở vault khác")


def test_vault_khong_mo_thi_khong_goi_lenh_nao_tren_cua_so_dang_mo(mac):
    """Lệnh `obsidian` chạy trên cửa sổ đang mở: vault tạm cùng tên mà vẫn gọi thì trigger rơi vào vault thật."""
    m = May(ra='{"vault": "/x/Vault", "truoc": 1, "sau": 0}')
    assert S.lam_moi_lien_ket(Path("/tam/Vault"), m) == (None, "Obsidian không mở vault này")
    assert [x[0] for x in m.lenh] == ["pgrep"]


def test_so_duong_dan_khong_phu_thuoc_dau_gach_cua_he_dieu_hanh(monkeypatch):
    """CI Windows 22/12/2026: `str(Path("/x/Vault"))` là `\\x\\Vault` nên so chuỗi không bao giờ khớp."""
    monkeypatch.setattr(S, "Path", PureWindowsPath)
    assert S.cung_duong("C:/Vault A/Ổ", PureWindowsPath("C:\\Vault A\\Ổ")) and not S.cung_duong("C:/Vault A", "C:/Vault B")


def test_so_vault_cua_obsidian_doc_dung_duong_va_co_mo(tmp_path):
    so = tmp_path / "obsidian.json"
    assert S.vault_dang_mo(Path("/x/Ổ"), so) is False, "không có sổ ⇒ coi như không mở"
    so.write_text(json.dumps({"vaults": {"a": {"path": unicodedata.normalize("NFD", "/x/Ổ"), "open": True}, "b": {"path": "/y/B"}}}),
                  encoding="utf-8")
    assert S.vault_dang_mo(Path("/x/Ổ"), so) is True
    assert S.vault_dang_mo(Path("/y/B"), so) is False, "có trong sổ nhưng không mở"
    assert S.vault_dang_mo(Path("/z/Ổ"), so) is False, "trùng tên khác đường dẫn"
    so.write_text("{hỏng", encoding="utf-8")
    assert S.vault_dang_mo(Path("/x/Ổ"), so) is False


@pytest.mark.parametrize("ra,ma", [("", 0), ("Error: x", 0), ("=> {hỏng}", 0), ('=> {"vault": "/x/Vault"}', 1)])
def test_tra_loi_hong_thi_khong_do_duoc(mac, ra, ma):
    assert S.do_lien_ket(Path("/x/Vault"), May(ra=ra, ma=ma)) == (None, "Obsidian không trả lời đúng khuôn")


@pytest.mark.parametrize("od,lk,ma", [(True, (0, 0), 0), (False, (0, 0), 1), (True, (1, 0), 1), (True, (0, 5), 1), (None, None, 2), (None, (0, 0), 0)])
def test_ma_thoat_kiem(monkeypatch, capsys, od, lk, ma):
    rong = {"dia": 1, "csdl": 1, "chua_ghi_nhan": [], "chi_csdl": [], "trung_ten": [], "nham_ten": [], "chua_dong_bo": [] if od else ["01 Chỉ mục/a"]}
    monkeypatch.setattr(S, "do_onedrive", lambda v: (None, "lý do") if od is None else (rong, ""))
    monkeypatch.setattr(S, "do_lien_ket", lambda v: (None, "lý do") if lk is None else (
        {"gay": lk[0], "treo": lk[1], "nguon": 1, "mau": []}, ""))
    assert S.kiem(Path("/x/Vault")) == ma
    ra = capsys.readouterr().out
    assert ("⚪" in ra) == (od is None or lk is None) and "Cần bác sĩ kiểm chứng" in ra
