"""MCP `endnote_trang_thai` không báo nhóm «_Cho thung rac…» đã TRỐNG là việc chờ bác sĩ (07/12/2026).

Đo thật 07/12/2026: nhóm «_Cho thung rac 20261114 ban trung viem gan B khong PMID» còn 0 bản ghi ở thư viện; hòm việc
(`endnote_suc_khoe.tinh_trang`) lọc đúng nên không báo, nhưng MCP ghi đè khoá `nhom_cho_thung_rac` bằng tên nhóm lấy từ
giao diện ⇒ agent đọc MCP thấy «một nhóm chờ thùng rác» không có thật. Luật: MCP giữ nguyên số đo từ cơ sở dữ liệu; chỉ khi
cơ sở dữ liệu không đọc được (None) mới kèm tên nhóm ở khoá RIÊNG `nhom_thung_rac_chua_dem` (chưa đếm ≠ việc chờ).
"""
from __future__ import annotations

import importlib.util
import sqlite3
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


mcp = _nap("_mcp_t1207", "mcp/endnote_ebm_mcp.py")
SK = mcp.mod("sk")
TIEN_TO = SK.TIEN_TO_NHOM_THUNG_RAC


class _En:
    """EndNote giả: giao diện còn liệt kê CẢ nhóm đã trống (đúng như EndNote thật — nhóm trống vẫn hiện ở thanh bên)."""

    def __init__(self, ten_nhom):
        self._ten = list(ten_nhom)

    def ten_cac_nhom(self):
        return list(self._ten)


def _thanh_vien(*rec: int) -> bytes:
    return b"\x00\x00\x00\x02" + len(rec).to_bytes(4, "little") + b"".join(r.to_bytes(4, "little") for r in rec)


@pytest.fixture
def thu_vien(tmp_path):
    """Thư viện giả cùng lược đồ đo 19/10/2026: một nhóm thùng rác CÒN 2 bản ghi, một nhóm mọi bản ghi đã vào thùng rác."""
    tv = tmp_path / "My EndNote Library.enl"
    tv.write_bytes(b"enl")
    sdb = tmp_path / "My EndNote Library.Data" / "sdb"
    sdb.mkdir(parents=True)
    kn = sqlite3.connect(sdb / "sdb.eni")
    kn.executescript("""
        CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, title TEXT, year TEXT, accession_number TEXT,
                           electronic_resource_number TEXT);
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
        CREATE TABLE groups (group_id INTEGER, recs_stamp INTEGER, spec BLOB, members BLOB);
    """)
    kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?)", [
        (10, 0, "Bài A", "2024", "111", "10.1/a"), (11, 1, "Bài B", "2023", "222", "10.1/b"),
        (12, 0, "Bài C", "2022", "", "10.1/c")])
    spec = '<?xml version="1.0"?><group version="1"><ids><name>{}</name></ids></group>'
    kn.executemany("INSERT INTO groups VALUES (?,?,?,?)", [
        (1, 0, spec.format(TIEN_TO + " con ban ghi").encode(), _thanh_vien(10, 12)),
        (2, 0, spec.format(TIEN_TO + " da trong").encode(), _thanh_vien(11))])
    kn.commit()
    kn.close()
    return tv


@pytest.fixture
def ca_mcp(monkeypatch, thu_vien, tmp_path):
    """Nối MCP vào thư viện giả: cấu hình trỏ thư viện giả, hàng chờ vào nhóm ở thư mục tạm (không đọc tệp thật của máy)."""
    monkeypatch.setattr(SK, "thu_vien_cau_hinh", lambda: thu_vien)
    monkeypatch.setattr(SK, "tep_cho_vao_nhom", lambda: tmp_path / "cho-vao-nhom.json")
    monkeypatch.setattr(mcp, "_khoa_ghi", lambda: None)

    def _dat_giao_dien(ten_nhom):
        monkeypatch.setattr(mcp, "_endnote", lambda: (_En(ten_nhom), thu_vien))
    return _dat_giao_dien


def test_nhom_da_trong_khong_hien_la_viec_cho_dau_cuoi(ca_mcp):
    ca_mcp([TIEN_TO + " con ban ghi", TIEN_TO + " da trong", "EBM · Tim mạch"])
    kq = mcp.cc_trang_thai({})
    assert kq["endnote_dang_mo"] is True
    ten = [n["ten"] for n in kq["nhom_cho_thung_rac"]]
    assert ten == [TIEN_TO + " con ban ghi"], "nhóm mọi bản ghi đã vào thùng rác không phải việc chờ bác sĩ"
    assert kq["nhom_cho_thung_rac"][0]["con_o_thu_vien"] == 2, "giữ nguyên SỐ ĐẾM từ cơ sở dữ liệu, không thay bằng tên trần"
    assert "nhom_thung_rac_chua_dem" not in kq, "đo được từ cơ sở dữ liệu thì không kèm danh sách «chưa đếm»"


def test_mcp_khop_hom_viec_cung_mot_so_do(ca_mcp, thu_vien):
    ca_mcp([TIEN_TO + " con ban ghi", TIEN_TO + " da trong"])
    assert mcp.cc_trang_thai({})["nhom_cho_thung_rac"] == SK.tinh_trang(thu_vien)["nhom_cho_thung_rac"]


def test_moi_nhom_deu_trong_la_danh_sach_rong_khong_phai_chua_dem(ca_mcp, monkeypatch):
    monkeypatch.setattr(SK, "nhom_cho_thung_rac",
                        lambda _tv: [{"ten": TIEN_TO + " da trong", "so_nhom_cung_ten": 1, "tong": 1, "con_o_thu_vien": 0}])
    ca_mcp([TIEN_TO + " da trong"])
    kq = mcp.cc_trang_thai({})
    assert kq["nhom_cho_thung_rac"] == [], "đo được và không còn bản ghi nào ⇒ danh sách RỖNG (không có việc chờ)"
    assert "nhom_thung_rac_chua_dem" not in kq, "danh sách rỗng là số đo hợp lệ, không phải «không đo được»"


def test_csdl_khong_doc_duoc_thi_ten_nhom_vao_khoa_rieng_chua_dem(ca_mcp, monkeypatch):
    def _hong(_tv):
        raise sqlite3.DatabaseError("database disk image is malformed")
    monkeypatch.setattr(SK, "nhom_cho_thung_rac", _hong)
    ca_mcp([TIEN_TO + " da trong", "EBM · Tim mạch", TIEN_TO + " da trong"])
    kq = mcp.cc_trang_thai({})
    assert kq["nhom_cho_thung_rac"] is None, "không đo được phải giữ None (khác danh sách rỗng), không bịa thành việc chờ"
    assert kq["nhom_thung_rac_chua_dem"] == [TIEN_TO + " da trong"], "tên nhóm từ giao diện, khử trùng, chỉ tiền tố thùng rác"


def test_endnote_chua_mo_khong_kem_ten_nhom(monkeypatch, thu_vien, tmp_path):
    monkeypatch.setattr(SK, "thu_vien_cau_hinh", lambda: thu_vien)
    monkeypatch.setattr(SK, "tep_cho_vao_nhom", lambda: tmp_path / "cho-vao-nhom.json")
    monkeypatch.setattr(mcp, "_khoa_ghi", lambda: None)

    def _chua_mo():
        raise RuntimeError("EndNote chưa mở thư viện")
    monkeypatch.setattr(mcp, "_endnote", _chua_mo)
    kq = mcp.cc_trang_thai({})
    assert kq["endnote_dang_mo"] is False
    assert [n["ten"] for n in kq["nhom_cho_thung_rac"]] == [TIEN_TO + " con ban ghi"]
