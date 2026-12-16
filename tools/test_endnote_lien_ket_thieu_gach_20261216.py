"""Chốt 16/12/2026 — liên kết tuyệt đối EndNote lưu THIẾU «/» đầu trong `sdb.eni`.

Sự cố đo thật: 5 PDF tóm tắt tiếng Việt gắn ngày 16/12 (rec 7430 · 9780 · 9781 · 9782 · 9808) nằm trong `file_res` với
`file_type` 2 (liên kết) nhưng đường dẫn «Users/…» thay vì «/Users/…» (431 liên kết khác có «/»). AppleScript `File Attachments`
trả cả hai kiểu là «file://localhost/Users/…» — EndNote mở được. Cảm biến đọc nguyên văn ⇒ `doi_chieu_ba_noi` ghép vào
`.Data/PDF/` ⇒ «tệp đính kèm KHÔNG còn trên đĩa» oan + vault Obsidian mất liên kết «🇻🇳 Tóm tắt tiếng Việt (PDF)».
"""
from __future__ import annotations

import importlib.util
import sqlite3
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


sk = _nap("_sk_lien_ket_16", "endnote_suc_khoe.py")
tl = _nap("_tl_lien_ket_16", "endnote_trung_lap.py")
dbn = _nap("_dbn_lien_ket_16", "doi_chieu_ba_noi.py")


def test_lien_ket_thieu_gach_dau_duoc_them_gach():
    assert sk.duong_dan_file_res("Users/a/EndNote/TomTatChungCu/PMID-1_TomTatChungCu.pdf", 2) == \
        "/Users/a/EndNote/TomTatChungCu/PMID-1_TomTatChungCu.pdf"


def test_lien_ket_da_co_gach_giu_nguyen():
    assert sk.duong_dan_file_res("/Users/a/x.pdf", 2) == "/Users/a/x.pdf"


def test_tep_chep_vao_thu_vien_giu_tuong_doi():
    assert sk.duong_dan_file_res("3291317360/PMID-41358882.pdf", 1) == "3291317360/PMID-41358882.pdf"


def test_o_dia_windows_va_unc_khong_them_gach():
    assert sk.duong_dan_file_res("C:\\EndNote\\x.pdf", 2) == "C:\\EndNote\\x.pdf"
    assert sk.duong_dan_file_res("\\\\may\\chia\\x.pdf", 2) == "\\\\may\\chia\\x.pdf"


def test_rong_hoac_khong_co_loai_giu_nguyen():
    assert sk.duong_dan_file_res("", 2) == ""
    assert sk.duong_dan_file_res("Users/a/x.pdf", None) == "Users/a/x.pdf"


def _thu_vien(tmp_path: Path, tep_tuyet_doi: Path, co_file_type: bool = True) -> Path:
    enl = tmp_path / "TV.enl"
    enl.write_text("")
    sdb = tmp_path / "TV.Data" / "sdb"
    sdb.mkdir(parents=True)
    (tmp_path / "TV.Data" / "PDF" / "111").mkdir(parents=True)
    (tmp_path / "TV.Data" / "PDF" / "111" / "PMID-9.pdf").write_bytes(b"%PDF-1.4 toan van")
    kn = sqlite3.connect(sdb / "sdb.eni")
    kn.executescript(
        "CREATE TABLE refs (id INTEGER PRIMARY KEY, title TEXT, year TEXT, trash_state INTEGER, accession_number TEXT, "
        "electronic_resource_number TEXT, author TEXT, secondary_title TEXT);"
        + ("CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);" if co_file_type else
           "CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_pos INTEGER);"))
    kn.execute("INSERT INTO refs VALUES (5, 'Bai', '2026', 0, '9', '', '', '')")
    lien_ket = str(tep_tuyet_doi).lstrip("/")          # đúng kiểu EndNote lưu 16/12: THIẾU «/» đầu
    if co_file_type:
        kn.execute("INSERT INTO file_res VALUES (5, '111/PMID-9.pdf', 1, 0)")
        kn.execute("INSERT INTO file_res VALUES (5, ?, 2, 1)", (lien_ket,))
    else:
        kn.execute("INSERT INTO file_res VALUES (5, '111/PMID-9.pdf', 0)")
        kn.execute("INSERT INTO file_res VALUES (5, ?, 1)", (lien_ket,))
    kn.commit()
    kn.close()
    return enl


def test_tra_dinh_danh_va_kiem_tep_tren_dia_nhan_lien_ket(tmp_path):
    tom_tat = tmp_path / "TomTatChungCu" / "PMID-9_TomTatChungCu.pdf"
    tom_tat.parent.mkdir()
    tom_tat.write_bytes(b"%PDF tom tat")
    enl = _thu_vien(tmp_path, tom_tat)
    bg = sk.tra_dinh_danh(enl, ["9"])
    assert bg["9"][0]["tep"] == ["111/PMID-9.pdf", str(tom_tat)]
    dbn.kiem_tep_tren_dia(bg, enl.with_suffix(".Data") / "PDF")
    b = bg["9"][0]
    assert b["tep_mat"] == 0, "liên kết tóm tắt còn trên đĩa mà bị báo mất"
    assert b["tom_tat_pdf"] == [str(tom_tat)]
    assert b["tep"] == ["111/PMID-9.pdf"]


def test_thu_vien_khong_co_cot_file_type_van_doc_duoc(tmp_path):
    tom_tat = tmp_path / "TomTatChungCu" / "PMID-9_TomTatChungCu.pdf"
    tom_tat.parent.mkdir()
    tom_tat.write_bytes(b"%PDF tom tat")
    enl = _thu_vien(tmp_path, tom_tat, co_file_type=False)
    bg = sk.tra_dinh_danh(enl, ["9"])
    assert bg["9"][0]["tep"] == ["111/PMID-9.pdf", str(tom_tat).lstrip("/")]   # không đo được loại ⇒ nguyên văn như cũ


def test_trung_lap_doc_tep_dung_luat_chuan(tmp_path):
    tom_tat = tmp_path / "TomTatChungCu" / "PMID-9_TomTatChungCu.pdf"
    tom_tat.parent.mkdir()
    tom_tat.write_bytes(b"%PDF tom tat")
    enl = _thu_vien(tmp_path, tom_tat)
    kn = sqlite3.connect(enl.with_suffix(".Data") / "sdb" / "sdb.eni")
    try:
        assert tl.doc_tep_dinh_kem(kn, sk.duong_dan_file_res, sk.sql_tep_dinh_kem)[5] == ["111/PMID-9.pdf", str(tom_tat)]
        assert tl.doc_tep_dinh_kem(kn)[5][1] == str(tom_tat).lstrip("/")
    finally:
        kn.close()


def test_trung_lap_do_noi_ham_chuan_cua_cam_bien():
    nguon = (TOOLS / "endnote_trung_lap.py").read_text(encoding="utf-8")
    dong = [d for d in nguon.splitlines() if "tep = doc_tep_dinh_kem(kn" in d]
    assert dong and "duong_dan_file_res" in dong[0] and "sql_tep_dinh_kem" in dong[0]
