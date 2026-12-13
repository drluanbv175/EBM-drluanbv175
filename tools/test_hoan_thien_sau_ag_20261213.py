"""Kiểm phần hoàn thiện sau nhóm A–G (13/12/2026, bác sĩ: «Hoàn thiện các vấn đề còn lại để đạt chuẩn»).

Ba lỗ hổng đo được trên máy thật sau khi gộp A–G:
  1. Nhóm A bỏ sót bản xung đột mang tên máy WINDOWS (`.obsidian/workspace-C010000PK16BSL.json`) vì chỉ nhận tên máy đã biết.
  2. Chế độ A (`EBM_VAULT_MAY_CHU`) và C (`EBM_VAULT_QUET_PII`) chỉ đọc biến môi trường ⇒ lượt nền launchd không bao giờ thấy
     «chặn» dù bác sĩ đã duyệt. Nay: biến môi trường → khoá lời khai vault `~/.ebm-obsidian-vault.json` → `bao`.
  3. Nhịp nền (B) chỉ giữ lượt CUỐI ⇒ không đo được nhịp có đều không. Nay: hàng lịch sử giới hạn + đo độ đều 24 giờ.
Dữ liệu giả, HOME giả, không mạng, mọi thư mục dưới tmp_path.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_hoan_thien_sau_ag_20261213.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


MC = _nap("_obsidian_may_chu_ht", "obsidian_may_chu.py")
QP = _nap("_obsidian_quet_pii_ht", "obsidian_quet_pii.py")
CD = _nap("_canh_dia_onedrive_ht", "canh_dia_onedrive.py")
LOI = "Hoàn thiện các vấn đề còn lại để đạt chuẩn"


# ── 1. bản xung đột tên máy Windows ───────────────────────────────────────────────────────────────────────────────────────
def _vault_xung_dot(vault: Path) -> None:
    ob = vault / ".obsidian"
    ob.mkdir(parents=True)
    (ob / "workspace.json").write_text("{}", encoding="utf-8")
    (ob / "workspace-C010000PK16BSL.json").write_text("{}", encoding="utf-8")        # đúng ca đo thật 13/12
    (ob / "app.json").write_text("{}", encoding="utf-8")
    (ob / "app-DESKTOP-AB12CDE.json").write_text("{}", encoding="utf-8")              # tên máy có gạch nối
    (ob / "app-DESKTOP-AB12CDE-2.json").write_text("{}", encoding="utf-8")            # xung đột lần 2
    tm = vault / "04 Bằng chứng"
    tm.mkdir()
    (tm / "PMID.md").write_text("gốc", encoding="utf-8")
    (tm / "PMID-12345678.md").write_text("chỉ có số ⇒ không phải tên máy", encoding="utf-8")
    (tm / "Ghi chú.md").write_text("gốc", encoding="utf-8")
    (tm / "Ghi chú-abc12de.md").write_text("chữ thường ⇒ không phải tên máy Windows", encoding="utf-8")
    (tm / "Ghi chú-ABCDEFG.md").write_text("không có số ⇒ không nhận", encoding="utf-8")
    (tm / "Bản-LAPTOP9.md").write_text("không có tệp gốc «Bản.md» ⇒ không nhận", encoding="utf-8")


def test_nhan_ban_xung_dot_ten_may_windows_chua_khai(tmp_path):
    vault = tmp_path / "v"
    _vault_xung_dot(vault)
    xd = MC.quet_xung_dot(vault, ["Dr Luân BV175"])          # máy Mac KHÔNG biết tên máy Windows
    assert [(x["rel"], x["goc"], x["kieu"]) for x in xd] == [
        (".obsidian/app-DESKTOP-AB12CDE-2.json", ".obsidian/app.json", "may_doan"),
        (".obsidian/app-DESKTOP-AB12CDE.json", ".obsidian/app.json", "may_doan"),
        (".obsidian/workspace-C010000PK16BSL.json", ".obsidian/workspace.json", "may_doan"),
    ]


def test_ten_may_windows_da_khai_van_la_kieu_may(tmp_path):
    vault = tmp_path / "v"
    _vault_xung_dot(vault)
    xd = {x["rel"]: x["kieu"] for x in MC.quet_xung_dot(vault, ["C010000PK16BSL"])}
    assert xd[".obsidian/workspace-C010000PK16BSL.json"] == "may"


def test_khuon_ten_may_windows():
    assert MC.R_TEN_MAY_WINDOWS.match("C010000PK16BSL")
    assert MC.R_TEN_MAY_WINDOWS.match("DESKTOP-AB12CDE")
    for sai in ("12345678", "ABCDEFG", "abc12de", "A1", "DESKTOP-AB12CDE-XYZ9", "-AB123"):
        assert not MC.R_TEN_MAY_WINDOWS.match(sai), sai


def test_trang_khong_xuat_noi_ro_kieu_moi():
    L = "\n".join(MC.dong_chi_muc([{"rel": "a-C010000PK16BSL.json", "goc": "a.json", "kieu": "may_doan"}]))
    assert "đuôi tên máy Windows" in L and "`a-C010000PK16BSL.json`" in L


# ── 2. chế độ BỀN A·C qua lời khai vault ─────────────────────────────────────────────────────────────────────────────────
def _nha(tmp_path: Path, **khoa) -> Path:
    nha = tmp_path / "nha"
    nha.mkdir(parents=True, exist_ok=True)
    (nha / ".ebm-obsidian-vault.json").write_text(json.dumps({"vault": str(tmp_path / "v"), "duyet": "x", **khoa},
                                                             ensure_ascii=False), encoding="utf-8")
    return nha


def test_rao_kiem_thu_dang_ghim():
    assert os.environ.get("EBM_VAULT_CHE_DO_TU_KHAI") == "tat", "conftest phải ghim rào đọc lời khai cho MỌI test"


@pytest.mark.parametrize("mod,khoa", [(MC, "may_chu_che_do"), (QP, "quet_pii_che_do")])
def test_loi_khai_vault_dat_che_do_khi_bien_vang(tmp_path, mod, khoa):
    nha = _nha(tmp_path, **{khoa: "chan"})
    assert mod.doc_che_do({}, home=nha) == ("chan", "")
    # biến môi trường THẮNG lời khai
    assert mod.doc_che_do({mod.BIEN_CO: "tat"}, home=nha) == ("tat", "")
    # vắng khoá ⇒ mặc định
    assert mod.doc_che_do({}, home=_nha(tmp_path / "khac")) == ("bao", "")
    # rào kiểm thử: không truyền home ⇒ không đọc lời khai (conftest ghim)
    assert mod.doc_che_do({}) == ("bao", "")


@pytest.mark.parametrize("mod,khoa", [(MC, "may_chu_che_do"), (QP, "quet_pii_che_do")])
def test_loi_khai_hong_bao_hong_khong_im_lang(tmp_path, mod, khoa):
    che_do, loi = mod.doc_che_do({}, home=_nha(tmp_path, **{khoa: "block"}))
    assert che_do == "bao" and "không hợp lệ" in loi
    che_do, loi = mod.doc_che_do({}, home=_nha(tmp_path / "k2", **{khoa: True}))
    assert che_do == "bao" and "không hợp lệ" in loi


@pytest.mark.parametrize("mod,khoa", [(MC, "may_chu_che_do"), (QP, "quet_pii_che_do")])
def test_duong_that_khong_doi_so_doc_loi_khai_cho_luot_nen(tmp_path, monkeypatch, mod, khoa):
    """Lượt nền gọi `doc_che_do()` KHÔNG đối số (xuat_obsidian / xet máy chủ) ⇒ phải đọc lời khai ở HOME thật của tiến trình."""
    nha = _nha(tmp_path, **{khoa: "chan"})
    monkeypatch.delenv("EBM_VAULT_CHE_DO_TU_KHAI")
    monkeypatch.delenv(mod.BIEN_CO, raising=False)
    monkeypatch.setenv("HOME", str(nha))
    monkeypatch.setenv("USERPROFILE", str(nha))      # Windows: Path.home() đọc USERPROFILE, không đọc HOME
    assert mod.doc_che_do() == ("chan", "")


def test_xet_may_chu_dung_che_do_tu_loi_khai(tmp_path, monkeypatch):
    nha = _nha(tmp_path, may_chu_che_do="chan")
    monkeypatch.delenv("EBM_VAULT_CHE_DO_TU_KHAI")
    monkeypatch.delenv(MC.BIEN_CO, raising=False)
    monkeypatch.setenv("HOME", str(nha))
    monkeypatch.setenv("USERPROFILE", str(nha))
    vault = tmp_path / "v"
    vault.mkdir()
    kq = MC.xet(vault, True, ten="Máy A", ma="a" * 16)       # vault dùng chung, CHƯA khai máy chủ
    assert kq.che_do == "chan" and kq.trang_thai == "chua_khai" and not kq.duoc_ghi and kq.chan


def test_dat_che_do_chay_kho_mac_dinh_va_ghi_that_co_sao_luu(tmp_path):
    nha = _nha(tmp_path, tltk_khong_dinh_danh=True)
    tep = nha / ".ebm-obsidian-vault.json"
    truoc = tep.read_bytes()
    rc, tb = MC.dat_che_do_khai("quet_pii_che_do", "chan", MC.CHE_DO_HOP_LE, LOI, False, home=nha)
    assert rc == 0 and "CHẠY KHÔ" in tb and tep.read_bytes() == truoc
    luc = dt.datetime(2026, 12, 13, 8, 0, tzinfo=dt.timezone(dt.timedelta(hours=7)))
    rc, tb = MC.dat_che_do_khai("quet_pii_che_do", "CHAN", MC.CHE_DO_HOP_LE, LOI, True, home=nha, bay_gio=luc)
    assert rc == 0
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["quet_pii_che_do"] == "chan" and d["quet_pii_che_do_duyet"]["loi"] == LOI
    assert d["quet_pii_che_do_duyet"]["ngay"] == "2026-12-13"
    assert d["tltk_khong_dinh_danh"] is True and d["vault"] == str(tmp_path / "v"), "khoá cũ của bác sĩ giữ nguyên"
    bak = list(nha.glob(".ebm-obsidian-vault.json.bak-*-che-do"))
    assert len(bak) == 1 and bak[0].read_bytes() == truoc
    assert QP.doc_che_do({}, home=nha) == ("chan", "")


def test_dat_che_do_tu_choi_khi_thieu_dieu_kien(tmp_path):
    nha = _nha(tmp_path)
    tep = nha / ".ebm-obsidian-vault.json"
    truoc = tep.read_bytes()
    assert MC.dat_che_do_khai("may_chu_che_do", "chan", MC.CHE_DO_HOP_LE, "  ", True, home=nha)[0] == 2
    assert MC.dat_che_do_khai("may_chu_che_do", "block", MC.CHE_DO_HOP_LE, LOI, True, home=nha)[0] == 2
    assert tep.read_bytes() == truoc
    trong = tmp_path / "trong"
    trong.mkdir()
    rc, tb = MC.dat_che_do_khai("may_chu_che_do", "chan", MC.CHE_DO_HOP_LE, LOI, True, home=trong)
    assert rc == 2 and "không tự tạo" in tb and not (trong / ".ebm-obsidian-vault.json").exists()


# ── 3. lịch sử nhịp nền + độ đều 24 giờ ──────────────────────────────────────────────────────────────────────────────────
T0 = 1_797_000_000.0


def test_ghep_lich_su_chi_nhan_luot_thuc_chay_moc_moi():
    ls = CD.ghep_lich_su_nhip(None, {"luc": T0, "trang_thai": "da_chay", "ket_qua": {}})
    assert ls == [{"luc": T0, "trang_thai": "da_chay"}]
    assert CD.ghep_lich_su_nhip(ls, {"luc": T0, "trang_thai": "da_chay"}) == ls, "cùng mốc ⇒ không ghi trùng"
    assert CD.ghep_lich_su_nhip(ls, {"luc": T0 + 60, "trang_thai": "nhuong_khong_phai_may_chu"}) == ls
    assert CD.ghep_lich_su_nhip(ls, None) == ls
    ls2 = CD.ghep_lich_su_nhip(ls, {"luc": T0 + 1800, "trang_thai": "loi", "loi": "x"})
    assert ls2[-1] == {"luc": T0 + 1800, "trang_thai": "loi"}
    assert CD.ghep_lich_su_nhip(["rác", {"luc": "x"}, {"luc": T0}], None) == [{"luc": T0}]
    dai = [{"luc": T0 + i, "trang_thai": "da_chay"} for i in range(5)]
    assert CD.ghep_lich_su_nhip(dai, {"luc": T0 + 9, "trang_thai": "da_chay"}, toi_da=3) == dai[3:] + [{"luc": T0 + 9, "trang_thai": "da_chay"}]


def _deu(tu: float, den: float, buoc_phut: int = 30) -> list[dict]:
    ra, t = [], tu
    while t <= den:
        ra.append({"luc": t, "trang_thai": "da_chay"})
        t += buoc_phut * 60
    return ra


def test_do_deu_chua_du_lich_su_la_chua_do_duoc():
    assert CD.do_deu_nhip([], T0)["muc"] == "KHONG_DO"
    kq = CD.do_deu_nhip(_deu(T0 - 5 * 3600, T0), T0)
    assert kq["muc"] == "KHONG_DO" and "5.0 giờ" in kq["ly_do"]


def test_do_deu_nhip_deu_la_xanh():
    kq = CD.do_deu_nhip(_deu(T0 - 25 * 3600, T0 - 600), T0, 30)
    assert kq["muc"] == "XANH" and kq["so_luot"] == 48 and kq["ky_vong"] == 48 and kq["khoang_ho_lon_nhat_phut"] == 30


def test_do_deu_khoang_ho_qua_han_va_loi_la_vang():
    ls = _deu(T0 - 26 * 3600, T0 - 14 * 3600) + _deu(T0 - 7 * 3600, T0 - 60)       # hở 7 giờ ban đêm
    kq = CD.do_deu_nhip(ls, T0, 30)
    assert kq["muc"] == "VANG" and len(kq["khoang_ho_qua_han"]) == 1
    a, b = kq["khoang_ho_qua_han"][0]
    assert round((b - a) / 3600) == 7
    loi = _deu(T0 - 25 * 3600, T0 - 600)
    loi[-1] = {"luc": loi[-1]["luc"], "trang_thai": "loi"}
    assert CD.do_deu_nhip(loi, T0)["muc"] == "VANG" and CD.do_deu_nhip(loi, T0)["so_loi"] == 1


def test_do_deu_tinh_ca_khoang_tu_luot_cuoi_toi_hien_tai():
    kq = CD.do_deu_nhip(_deu(T0 - 30 * 3600, T0 - 8 * 3600), T0)                  # nhịp CHẾT 8 giờ nay
    assert kq["muc"] == "VANG" and kq["khoang_ho_qua_han"][-1][1] == T0


def test_main_ghi_lich_su_nhip_vao_state(monkeypatch):
    ghi = {}
    cu = {"nhip_ket_noi": {"luc": T0 - 1800, "trang_thai": "da_chay"},
          "lich_su_nhip": [{"luc": T0 - 1800, "trang_thai": "da_chay"}]}
    monkeypatch.setattr(CD, "doc_state", lambda *a, **k: cu)
    monkeypatch.setattr(CD, "do_mau", lambda *a, **k: {"t": T0, "dia_trong": 100 * CD.GIB, "co_log": False, "log_byte": 0,
                                                         "log_tep": 0})
    monkeypatch.setattr(CD, "phan_loai", lambda mau, truoc: ("XANH", []))
    monkeypatch.setattr(CD, "nhip_ket_noi", lambda muc, st, t: {"luc": t, "trang_thai": "da_chay", "ket_qua": {}, "loi": None})
    monkeypatch.setattr(CD, "ghi_state", lambda d, *a, **k: ghi.update(d))
    assert CD.main(["--im-khi-on"]) == 0
    assert [x["luc"] for x in ghi["lich_su_nhip"]] == [T0 - 1800, T0]


def test_do_nhip_chi_doc_ma_thoat_theo_muc(monkeypatch, capsys):
    monkeypatch.setattr(CD, "doc_state", lambda *a, **k: {"lich_su_nhip": []})
    monkeypatch.setattr(CD, "ghi_state", lambda *a, **k: pytest.fail("--do-nhip không được ghi state"))
    assert CD.main(["--do-nhip"]) == 3
    assert "chưa đo được" in capsys.readouterr().out
