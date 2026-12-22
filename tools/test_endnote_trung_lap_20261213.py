"""Chốt I6 (13/12/2026) — `tools/endnote_trung_lap.py`: nhóm trùng theo mã bản ghi + PDF đính kèm trùng nội dung, CHỈ ĐỌC, KHÔNG GỠ.

Dữ liệu GIẢ: `sdb.eni` tạm (bảng refs/groups/file_res tối giản) + thư mục PDF tạm. Không đụng thư viện thật.
Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_endnote_trung_lap_20261213.py
"""
from __future__ import annotations

import importlib.util
import os
import sqlite3
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


T = _nap("endnote_trung_lap_t", "endnote_trung_lap.py")
SK = _nap("endnote_suc_khoe_trung_lap_t", "endnote_suc_khoe.py")
DBN = _nap("doi_chieu_ba_noi_trung_lap_t", "doi_chieu_ba_noi.py")


def _members(rec: list[int]) -> bytes:
    return b"\x00\x00\x00\x02" + struct.pack("<I", len(rec)) + b"".join(struct.pack("<I", r) for r in rec)


def _spec(ten: str) -> bytes:
    return ("<group><name>%s</name><rule>TYPE;1</rule></group>" % ten).encode("utf-8")


def test_nhom_trung_thanh_vien_thuan():
    nhom = [{"group_id": 5, "ten": "A", "rec": [3, 1, 2]}, {"group_id": 2, "ten": "B", "rec": [1, 2, 3, 3]},
            {"group_id": 7, "ten": "C", "rec": [1, 2]}, {"group_id": 8, "ten": "R1", "rec": []}, {"group_id": 9, "ten": "R2", "rec": []},
            {"group_id": 4, "ten": "Hỏng", "rec": None}]
    cum, khong = T.nhom_trung_thanh_vien(nhom)
    assert cum == [{"so_ban_ghi": 3, "nhom": [{"group_id": 2, "ten": "B"}, {"group_id": 5, "ten": "A"}]}], cum
    assert khong == [4], "thành viên không giải được ⇒ không đo được, không coi là giống/khác"


def test_pdf_trung_chi_bam_cung_kich_thuoc_khong_doc_ban_giu_cho(tmp_path):
    pdf = tmp_path / "PDF"
    (pdf / "1").mkdir(parents=True)
    (pdf / "2").mkdir()
    (pdf / "1" / "a.pdf").write_bytes(b"NOIDUNG-X")
    (pdf / "2" / "b.pdf").write_bytes(b"NOIDUNG-X")          # cùng nội dung, bản ghi khác
    (pdf / "2" / "c.pdf").write_bytes(b"NOIDUNG-Y")          # cùng kích thước, khác nội dung
    (pdf / "2" / "d.pdf").write_bytes(b"khac-kich-thuoc-han")
    (pdf / "2" / "giu.pdf").write_bytes(b"NOIDUNG-X")
    da_bam: list[str] = []

    def bam(p):
        da_bam.append(Path(p).name)
        return T.bam_tep(p)

    that = os.stat

    def stat(p):
        st = that(p)
        if Path(p).name == "giu.pdf":
            class St:
                st_size, st_flags = st.st_size, T.SF_DATALESS
            return St()
        return st

    tep = {11: ["1/a.pdf"], 12: ["2/b.pdf", "2/c.pdf", "2/d.pdf", "2/giu.pdf", "../ngoai.pdf", "2/mat.pdf"]}
    kq = T.pdf_trung(tep, lambda rel: DBN.duong_tep(rel, pdf), stat=stat, bam=bam)
    assert [c["rec"] for c in kq["cum"]] == [[11, 12]] and kq["cum"][0]["so_tep"] == 2, kq
    assert sorted(da_bam) == ["a.pdf", "b.pdf", "c.pdf"], "chỉ băm tệp cùng kích thước; không đọc bản giữ chỗ"
    assert kq["tong_tep"] == 7 and sum(kq["khong_do_duoc"].values()) == 3, kq["khong_do_duoc"]
    assert any("giữ chỗ" in k for k in kq["khong_do_duoc"]), "bản giữ chỗ OneDrive ⇒ không đo được, không kéo về"
    assert kq["khong_do_duoc"].get("đường dẫn không an toàn/rỗng (không ghép)") == 1, "«../» không bao giờ được ghép/đọc"
    assert kq["khong_do_duoc"].get("tệp không có trên đĩa") == 1
    assert kq["tep_vang"] == [{"rec": 12, "con_tep_khac": True}], "nêu đúng bản ghi có liên kết gãy"


def test_lien_ket_dinh_kem_gay_neu_ma_ban_ghi_va_con_tep_khac_hay_khong(tmp_path):
    """22/12/2026: 3 liên kết gãy chỉ được ĐẾM, bác sĩ không biết mở bản ghi nào. Bản giữ chỗ OneDrive là CÒN tệp, không phải gãy."""
    pdf = tmp_path / "PDF"
    (pdf / "1").mkdir(parents=True)
    (pdf / "1" / "giu.pdf").write_bytes(b"X")
    that = os.stat

    def stat(p):
        st = that(p)

        class St:
            st_size, st_flags, st_dev, st_ino = st.st_size, T.SF_DATALESS, st.st_dev, st.st_ino
        return St()

    kq = T.pdf_trung({21: ["1/giu.pdf", "1/mat-a.pdf"], 22: ["1/mat-b.pdf"], 23: ["1/giu.pdf"]}, lambda rel: DBN.duong_tep(rel, pdf), stat=stat)
    assert kq["tep_vang"] == [{"rec": 21, "con_tep_khac": True}, {"rec": 22, "con_tep_khac": False}]
    dong: list[str] = []
    T.in_bao_cao({"so_nhom": 0, "nhom_trung_thanh_vien": [], "nhom_khong_do_duoc": [], "nhom_trung_ten": [], "pdf": kq}, ra=dong.append)
    van = "\n".join(dong)
    assert "③ Liên kết đính kèm gãy" in van and "bản ghi #21 · bản ghi vẫn còn tệp đính kèm khác" in van
    assert "bản ghi #22 · bản ghi KHÔNG còn tệp đính kèm nào trên đĩa" in van and "#23" not in van
    assert "mat-a.pdf" not in van, "không in tên tệp — chỉ mã"
    kq["tep_vang"] = []
    dong.clear()
    T.in_bao_cao({"so_nhom": 0, "nhom_trung_thanh_vien": [], "nhom_khong_do_duoc": [], "nhom_trung_ten": [], "pdf": kq}, ra=dong.append)
    assert not any("gãy" in d for d in dong), "không có liên kết gãy thì không in khối ③"


def test_mot_tep_tro_nhieu_lan_khong_phai_trung(tmp_path):
    """Đo thật 13/12: 14 cụm là các tệp KHÁC inode cùng nội dung. Cùng MỘT tệp được trỏ hai lần (đường dẫn lặp, liên kết cứng)
    không được báo là hai bản trùng — chỉ ghi «không tính»."""
    pdf = tmp_path / "PDF" / "1"
    pdf.mkdir(parents=True)
    (pdf / "a.pdf").write_bytes(b"NOIDUNG-X")
    os.link(pdf / "a.pdf", pdf / "lien-ket.pdf")
    kq = T.pdf_trung({11: ["1/a.pdf", "1/a.pdf"], 12: ["1/lien-ket.pdf"]}, lambda rel: DBN.duong_tep(rel, tmp_path / "PDF"))
    assert kq["cum"] == [] and kq["da_bam"] == 0, kq
    assert kq["khong_do_duoc"] == {"cùng một tệp được trỏ nhiều lần (không tính là trùng)": 2}, kq["khong_do_duoc"]
    (pdf / "b.pdf").write_bytes(b"NOIDUNG-X")
    kq = T.pdf_trung({11: ["1/a.pdf"], 12: ["1/b.pdf"]}, lambda rel: DBN.duong_tep(rel, tmp_path / "PDF"))
    assert [c["rec"] for c in kq["cum"]] == [[11, 12]], "hai tệp thật cùng nội dung vẫn là trùng"


def test_tep_mo_coi_dem_dung_tep_khong_ban_ghi_nao_tro_toi(tmp_path):
    """22/12/2026: 464 tệp (562 MB) nằm trong thư viện thật mà không bản ghi nào trỏ tới, không giác quan nào thấy."""
    import unicodedata
    pdf = tmp_path / "PDF"
    (pdf / "1").mkdir(parents=True)
    (pdf / "2").mkdir()
    (pdf / "1" / "dang-gan.pdf").write_bytes(b"12345")
    (pdf / "1" / unicodedata.normalize("NFD", "Đánh giá.pdf")).write_bytes(b"123")
    (pdf / "2" / "cu.pdf").write_bytes(b"1234567")
    (pdf / "2" / ".DS_Store").write_bytes(b"xx")
    duong = lambda rel: DBN.duong_tep(rel, pdf)  # noqa: E731
    tep = {1: ["1/dang-gan.pdf"], 2: ["1/" + unicodedata.normalize("NFC", "Đánh giá.pdf")]}
    assert T.tep_mo_coi(tep, pdf, duong) == {"so": 1, "byte": 7}, "tên tiếng Việt NFD/NFC là một; tệp ẩn không tính"
    assert T.tep_mo_coi({}, pdf, duong)["so"] == 3
    assert T.tep_mo_coi(tep, tmp_path / "vang", duong) is None, "không đọc được thư mục ⇒ không đo được, không phải 0"


def test_do_tren_sdb_gia_chi_doc_va_khong_do_duoc(tmp_path):
    tv = tmp_path / "Lib.enl"
    tv.write_bytes(b"enl")
    sdb = tmp_path / "Lib.Data" / "sdb"
    sdb.mkdir(parents=True)
    pdf = tmp_path / "Lib.Data" / "PDF" / "9"
    pdf.mkdir(parents=True)
    (pdf / "x.pdf").write_bytes(b"P")
    (pdf / "y.pdf").write_bytes(b"P")
    kn = sqlite3.connect(sdb / "sdb.eni")
    kn.executescript("""
        CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, title TEXT, year TEXT, accession_number TEXT,
                           electronic_resource_number TEXT);
        CREATE TABLE groups (group_id INTEGER PRIMARY KEY, spec BLOB, members BLOB);
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
    """)
    kn.executemany("INSERT INTO groups VALUES (?,?,?)", [(1, _spec("Tim mạch"), _members([5, 6])),
                                                          (2, _spec("Tim mạch (bản 2)"), _members([6, 5])),
                                                          (3, _spec("Thận"), _members([7]))])
    kn.executemany("INSERT INTO file_res VALUES (?,?,?,?)", [(5, "9/x.pdf", 1, 0), (6, "9/y.pdf", 1, 0)])
    kn.commit()
    kn.close()
    truoc = sorted((p.as_posix(), p.read_bytes()) for p in tmp_path.rglob("*") if p.is_file())
    kq, loi = T.do(tv, SK, DBN)
    assert loi == "" and kq["ma"] == 1, (loi, kq)
    assert [[n["group_id"] for n in c["nhom"]] for c in kq["nhom_trung_thanh_vien"]] == [[1, 2]]
    assert [c["rec"] for c in kq["pdf"]["cum"]] == [[5, 6]]
    assert sorted((p.as_posix(), p.read_bytes()) for p in tmp_path.rglob("*") if p.is_file()) == truoc, "CHỈ ĐỌC, không gỡ"
    assert T.do(tmp_path / "khong-co.enl", SK, DBN)[0] is None, "thư viện vắng ⇒ không đo được, không phải «không trùng»"
    dong: list[str] = []
    T.in_bao_cao(kq, ra=dong.append)
    assert kq["pdf"]["mo_coi"] == {"so": 0, "byte": 0} and any(d.startswith("④ Tệp mồ côi") and "0 tệp" in d for d in dong)
    assert "Tim mạch" not in "\n".join(dong) and "x.pdf" not in "\n".join(dong), "không in tên nhóm/tên tệp — chỉ mã"
    assert dong[-1].endswith("Cần bác sĩ kiểm chứng.")
    kn = sqlite3.connect(sdb / "sdb.eni")      # fixture (không phải công cụ) đổi để tách hai trục
    kn.execute("UPDATE groups SET members = ? WHERE group_id = 2", (_members([6]),))
    kn.commit()
    kn.close()
    kq2, _ = T.do(tv, SK, DBN)
    assert kq2["nhom_trung_thanh_vien"] == [] and kq2["pdf"]["cum"] and kq2["ma"] == 1, "chỉ PDF trùng vẫn phải báo (mã 1)"
    (pdf / "y.pdf").write_bytes(b"Q")
    assert T.do(tv, SK, DBN)[0]["ma"] == 0


def test_ban_ghi_trung_thuan_bo_ma_rong():
    con = [(9, "111"), (3, "111"), (4, ""), (5, ""), (6, "222"), (7, "EBM-TT:X"), (8, "EBM-TT:X"), (10, "111")]
    assert T.ban_ghi_trung(con) == [[3, 9, 10], [7, 8]], "cùng mã ⇒ một cụm; mã rỗng không phải tín hiệu trùng"
    assert T.ban_ghi_trung([]) == []


def test_ban_ghi_trung_tren_sdb_gia_khong_tinh_thung_rac(tmp_path):
    """22/12/2026: 21 cặp bản sao do Sync (không PDF, nằm lẻ trong nhóm) mà ①② không thấy. Bản đã vào thùng rác không còn là việc,
    kể cả PDF trùng của nó; nhưng tệp của nó không được thành «mồ côi» (bác sĩ còn khôi phục được bản ghi)."""
    tv = tmp_path / "Lib.enl"
    tv.write_bytes(b"enl")
    sdb = tmp_path / "Lib.Data" / "sdb"
    sdb.mkdir(parents=True)
    pdf = tmp_path / "Lib.Data" / "PDF" / "9"
    pdf.mkdir(parents=True)
    (pdf / "x.pdf").write_bytes(b"P")
    (pdf / "y.pdf").write_bytes(b"P")
    kn = sqlite3.connect(sdb / "sdb.eni")
    kn.executescript("""
        CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, title TEXT, year TEXT, accession_number TEXT,
                           electronic_resource_number TEXT);
        CREATE TABLE groups (group_id INTEGER PRIMARY KEY, spec BLOB, members BLOB);
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
    """)
    kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?)", [(5, 0, "A", "2026", "111", ""), (6, 0, "A", "2026", "111 ", ""),
                                                              (7, 0, "B", "2026", "", ""), (8, 0, "C", "2026", "", "")])
    kn.executemany("INSERT INTO file_res VALUES (?,?,?,?)", [(5, "9/x.pdf", 1, 0), (6, "9/y.pdf", 1, 0)])
    kn.commit()
    kq, loi = T.do(tv, SK, DBN)
    assert loi == "" and kq["ban_ghi_trung"] == [[5, 6]] and kq["pdf"]["cum"] and kq["ma"] == 1, (loi, kq)
    dong: list[str] = []
    T.in_bao_cao(kq, ra=dong.append)
    assert any(d.startswith("⑤ Bản ghi trùng mã định danh") and "1 cụm" in d for d in dong) and "  • bản ghi #5 = #6" in dong
    kn.execute("UPDATE file_res SET file_path = '9/khac.pdf' WHERE refs_id = 6")      # chỉ còn trục ⑤
    kn.commit()
    (pdf / "y.pdf").rename(pdf / "khac.pdf")
    (pdf / "khac.pdf").write_bytes(b"QQ")
    chi_trung, _ = T.do(tv, SK, DBN)
    assert chi_trung["pdf"]["cum"] == [] and chi_trung["ma"] == 1, "chỉ bản ghi trùng vẫn phải báo (mã 1)"
    (pdf / "khac.pdf").write_bytes(b"P")
    kn.execute("UPDATE refs SET trash_state = 1 WHERE id = 6")
    kn.commit()
    kn.close()
    sau, _ = T.do(tv, SK, DBN)
    assert sau["ban_ghi_trung"] == [] and sau["pdf"]["cum"] == [] and sau["ma"] == 0, "bản ở thùng rác không còn là việc"
    assert sau["pdf"]["mo_coi"] == {"so": 0, "byte": 0}, "tệp của bản ở thùng rác không phải tệp mồ côi"


def test_khong_co_lenh_ghi_hay_applescript_trong_dong_thi_hanh():
    thi_hanh = [d for d in (REPO / "tools" / "endnote_trung_lap.py").read_text(encoding="utf-8").splitlines()
                if d.strip() and not d.strip().startswith("#")]
    cam = ("osascript", "delete record", ".unlink(", "os.remove", "shutil.", "write_text(", "write_bytes(", "INSERT ", "UPDATE ",
           "DELETE ")
    assert not [d for d in thi_hanh if any(c in d for c in cam)], "công cụ chỉ đọc: không lệnh ghi/xoá/AppleScript nào"
