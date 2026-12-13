"""Kiểm I4 (13/12/2026) — bộ nhận diện bản xung đột OneDrive bắt được đuôi TÊN MÁY LẠ.

Số đo từ cloud 12/12: vault thật có `.obsidian/workspace-C010000PK16BSL.json` cạnh `workspace.json` mà
`obsidian_may_chu.quet_xung_dot` bỏ sót — `_goc_cua` chỉ khớp đuôi `-<tên máy đã biết>` (máy này · máy chủ ·
`EBM_VAULT_TEN_MAY_KHAC`), còn C010000PK16BSL là tên máy Windows chưa ai khai. Khuôn mới `R_DUOI_MAY_LA` nhận đuôi tên máy
kiểu Windows/NetBIOS (chữ HOA + số, 5–15 ký tự, có cả chữ lẫn số) và VẪN đòi tệp gốc cùng thư mục tồn tại. Quét chỉ ĐỌC tên tệp.

Dữ liệu giả hoàn toàn, không mạng, mọi thư mục dưới tmp_path.
Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_xung_dot_may_la_20261213.py
"""
from __future__ import annotations

import importlib.util
import sys
import unicodedata
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


MC = _nap("_obsidian_may_chu_mayla_t", "obsidian_may_chu.py")


def _tep(vault: Path, rel: str, noi_dung: str = "{}") -> None:
    p = vault / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(noi_dung, encoding="utf-8")


def _chup(vault: Path) -> dict[str, bytes]:
    return {p.relative_to(vault).as_posix(): p.read_bytes() for p in sorted(vault.rglob("*")) if p.is_file()}


def test_bat_workspace_ten_may_windows_chua_khai(tmp_path):
    """Ca thật 12/12: máy này không biết tên C010000PK16BSL (danh sách máy biết trống) mà vẫn phải bắt."""
    vault = tmp_path / "v"
    _tep(vault, ".obsidian/workspace.json")
    _tep(vault, ".obsidian/workspace-C010000PK16BSL.json")
    truoc = _chup(vault)
    xd = MC.quet_xung_dot(vault, [])
    assert [(x["rel"], x["goc"], x["kieu"]) for x in xd] == [
        (".obsidian/workspace-C010000PK16BSL.json", ".obsidian/workspace.json", "may_la")]
    assert _chup(vault) == truoc, "quét chỉ ĐỌC tên tệp — không xoá, không đổi tên"
    assert MC.NHAN_KIEU["may_la"] == "đuôi tên máy lạ"


@pytest.mark.parametrize("rel,goc", [
    (".obsidian/workspace-DESKTOP-ABC1234.json", ".obsidian/workspace.json"),        # tên máy có gạch nối
    (".obsidian/workspace-C010000PK16BSL-2.json", ".obsidian/workspace.json"),       # OneDrive đánh số thêm
    ("Ghi chú/ke-hoach-LAPTOP7X.md", "Ghi chú/ke-hoach.md"),                         # tên gốc có gạch nối
])
def test_bat_cac_bien_the_ten_may_la(tmp_path, rel, goc):
    vault = tmp_path / "v"
    _tep(vault, goc)
    _tep(vault, rel)
    xd = MC.quet_xung_dot(vault, [])
    assert [(x["rel"], x["goc"], x["kieu"]) for x in xd] == [(rel, goc, "may_la")]


@pytest.mark.parametrize("ten", [
    "COPD-AECOPD.md",        # chữ hoa nhưng không có chữ số
    "ESC-20261213.md",       # đuôi ngày tháng — toàn số, không có chữ cái
    "my-file-abc1.md",       # chữ thường
    "COPD-V2sua.md",         # đuôi lẫn chữ thường («V2sua») — tên ghi chú, không phải tên máy
    "Hen-GINA2026.md",       # «GINA2026» hợp khuôn nhưng tệp gốc «Hen.md» không có
])
def test_ten_thuong_hoac_thieu_goc_khong_phai_xung_dot(tmp_path, ten):
    vault = tmp_path / "v"
    _tep(vault, "COPD.md")
    _tep(vault, "ESC.md")
    _tep(vault, "my.md")
    _tep(vault, "my-file.md")
    _tep(vault, ten)
    assert MC.quet_xung_dot(vault, []) == []


def test_thieu_tep_goc_thi_khong_bat(tmp_path):
    vault = tmp_path / "v"
    _tep(vault, ".obsidian/workspace-C010000PK16BSL.json")
    assert MC.quet_xung_dot(vault, []) == []


def test_tep_manifest_va_thu_muc_bo_qua_khong_bao_gio_la_xung_dot(tmp_path):
    vault = tmp_path / "v"
    _tep(vault, ".obsidian/workspace.json")
    _tep(vault, ".obsidian/workspace-C010000PK16BSL.json")
    _tep(vault, "_ban-sua-tay/a.md")
    _tep(vault, "_ban-sua-tay/a-PC12345.md")
    assert MC.quet_xung_dot(vault, [], {".obsidian/workspace-C010000PK16BSL.json"}) == []


def test_ten_may_da_biet_van_xep_kieu_may_khong_phai_may_la(tmp_path):
    """Khuôn cũ đi TRƯỚC: tên máy đã khai thì nhãn vẫn «đuôi tên máy», kể cả khi nó cũng hợp khuôn máy lạ."""
    vault = tmp_path / "v"
    _tep(vault, ".obsidian/workspace.json")
    _tep(vault, ".obsidian/workspace-C010000PK16BSL.json")
    xd = MC.quet_xung_dot(vault, ["C010000PK16BSL"])
    assert [x["kieu"] for x in xd] == ["may"]


def test_ten_nfd_cua_onedrive_van_nhan(tmp_path):
    vault = tmp_path / "v"
    _tep(vault, unicodedata.normalize("NFD", "Ghi chú/Ý tưởng.md"))
    _tep(vault, unicodedata.normalize("NFD", "Ghi chú/Ý tưởng-WIN10PC01.md"))
    xd = MC.quet_xung_dot(vault, [])
    assert len(xd) == 1 and xd[0]["kieu"] == "may_la" and xd[0]["goc"] == "Ghi chú/Ý tưởng.md"
