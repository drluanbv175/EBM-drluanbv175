# -*- coding: utf-8 -*-
"""Hồi quy 05/12/2026 — nâng cấp kết nối EndNote · Obsidian (đề xuất N1–N6; bác sĩ: «Tiếp tục nâng cấp các vấn đề được phát hiện
và đề xuất»).

Sự cố đo thật 05/12/2026:
  N1 nhóm EndNote của đề tài chứa TLTK đã thay (C1a group 135: 70 bản ghi = 59 TLTK + 11 thừa; BTM thừa 1) — không giác quan nào thấy.
  N3 trang đề tài lấy trạng thái cổng chỉ từ `buoc_dang_mo`; dấu vân tay bỏ sót `qms/` ⇒ ba trang ba câu trả lời về BTM G3.
  N4 TLTK chỉ có DOI hiện «chưa kiểm ở đây» (biên nhận A12 chỉ phủ PMID) dù nền Retraction Watch có chỉ mục DOI.
  N5 bảng TLTK chỉ có DOI/PMID trần.
  N6 ảnh chụp đối chiếu 11 giờ tuổi trong phiên dài — chỉ `tu_sua_chua` lúc mở phiên kích hoạt đo lại.
  + mục `tu_sua_chua` tải lại nền Retraction Watch ở nền (PR y khoa kèm: `--kiem` báo «sắp quá hạn», `--phong-nen`).
Ngoại tuyến: sqlite giả, không mạng, không phóng tiến trình thật, không đọc thư viện/vault thật.
"""
from __future__ import annotations

import datetime as dt
import html
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


SK = _nap("_sk_kn1205", "endnote_suc_khoe.py")
DC = _nap("_dc_kn1205", "doi_chieu_ba_noi.py")
NC = _nap("_nc_kn1205", "obsidian_nghien_cuu.py")
DBN = _nap("_dbn_kn1205", "obsidian_dong_bo.py")
HV = _nap("_hv_kn1205", "hom_viec_mot_cua.py")
TD = _nap("_td_kn1205", "tu_de_xuat_viec.py")

HOM_NAY = dt.date(2026, 12, 5)
TEN_NHOM = "NC · de-tai-x"


# ───────────────────────────── thư viện EndNote giả ─────────────────────────────
def _spec(ten: str) -> bytes:
    return ('<?xml version="1.0" encoding="UTF-8"?><group version="1"><ids><id>X</id><name>' + html.escape(ten, quote=False)
            + "</name></ids><rules><rule>TYPE;3</rule></rules></group>").encode()


def _thanh_vien(*rec: int) -> bytes:
    return b"\x00\x00\x00\x02" + len(rec).to_bytes(4, "little") + b"".join(r.to_bytes(4, "little") for r in rec)


def _tao_thu_vien(goc: Path, nhom: list[tuple], co_tac_gia: bool = True) -> Path:
    tv = goc / "My EndNote Library.enl"
    tv.write_bytes(b"enl")
    d = goc / "My EndNote Library.Data" / "sdb"
    d.mkdir(parents=True)
    kn = sqlite3.connect(d / "sdb.eni")
    cot_tg = ", author TEXT" if co_tac_gia else ""
    kn.executescript("""
        CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, title TEXT, year TEXT, accession_number TEXT,
                           electronic_resource_number TEXT%s);
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
        CREATE TABLE groups (group_id INTEGER PRIMARY KEY, recs_stamp INTEGER NOT NULL DEFAULT 0, spec BLOB NOT NULL DEFAULT "",
                             members BLOB NOT NULL DEFAULT "");
    """ % cot_tg)
    hang = [(1, 0, "Bài một", "2024", "111", "", "Nguyen, An\rTran, Binh"),
            (2, 0, "Bài hai", "2023", "", "10.1/abc", "Bộ Y tế,"),
            (3, 0, "Bài đã thay", "2020", "333", "", "Le, Cuong")]
    if co_tac_gia:
        kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?,?)", hang)
    else:
        kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?)", [h[:6] for h in hang])
    kn.executemany("INSERT INTO file_res VALUES (?, 'x.pdf', 1, 0)", [(1,)])
    kn.executemany("INSERT INTO groups (group_id, spec, members) VALUES (?,?,?)", [(g, _spec(t), m) for g, t, m in nhom])
    kn.commit()
    kn.close()
    return tv


def test_tac_gia_dau_tach_dong_bo_dau_phay_va_them_va_cs():
    assert SK.tac_gia_dau("Nguyen, An\rTran, Binh") == "Nguyen, An và cs."
    assert SK.tac_gia_dau("Bộ Y tế,") == "Bộ Y tế"
    assert SK.tac_gia_dau("A\nB") == "A và cs."
    assert SK.tac_gia_dau(None) == "" and SK.tac_gia_dau("\r\r") == ""


def test_tra_dinh_danh_tra_tac_gia_va_chiu_thu_vien_thieu_cot(tmp_path):
    tv = _tao_thu_vien(tmp_path, [])
    ra = SK.tra_dinh_danh(tv, ["111", "10.1/ABC"], tac_gia=True)
    assert ra["111"][0]["tac_gia"] == "Nguyen, An và cs." and ra["10.1/ABC"][0]["tac_gia"] == "Bộ Y tế"
    assert "tac_gia" not in SK.tra_dinh_danh(tv, ["111"])["111"][0], "mặc định: đầu ra y hệt bản cũ (chốt tương đương 03/12)"
    (tmp_path / "b").mkdir()
    tv2 = _tao_thu_vien(tmp_path / "b", [], co_tac_gia=False)
    ra2 = SK.tra_dinh_danh(tv2, ["111"], tac_gia=True)
    assert ra2["111"][0]["tac_gia"] == "", "thư viện thiếu cột author: không vỡ, tác giả rỗng"


def test_nhom_theo_ten_ds_mot_ban_sao_tung_nhom_rieng(tmp_path):
    tv = _tao_thu_vien(tmp_path, [(10, TEN_NHOM, _thanh_vien(1, 2, 3)), (11, "Khác", _thanh_vien(1)),
                                  (12, "Trùng", _thanh_vien(1)), (13, "trùng ", _thanh_vien(2))])
    ra = SK.nhom_theo_ten_ds(tv, [TEN_NHOM, "Trùng", "Không có"])
    assert [n["group_id"] for n in ra[TEN_NHOM]] == [10]
    assert [b["rec"] for b in ra[TEN_NHOM][0]["ban_ghi"]] == [1, 2, 3]
    assert ra[TEN_NHOM][0]["ban_ghi"][0]["tac_gia"] == "Nguyen, An và cs." and ra[TEN_NHOM][0]["ban_ghi"][0]["nam"] == "2024"
    assert sorted(n["group_id"] for n in ra["Trùng"]) == [12, 13], "trùng tên (khác hoa/khoảng trắng) trả TỪNG nhóm, không gộp"
    assert ra["Không có"] == []


# ───────────────────────────── N1: cảm biến nhóm (thuần) ─────────────────────────────
def _bg(rec, thung_rac=False, tep=1, tieu_de="T", tac_gia="A và cs.", nam="2024"):
    return {"rec": rec, "thung_rac": thung_rac, "so_tep": tep, "tep": ["p/x.pdf"] if tep else [], "tieu_de": tieu_de,
            "tac_gia": tac_gia, "nam": nam, "acc": ""}


def _endnote(ban_ghi, nhom=None, loi=None):
    e = {"bat": True, "do_duoc": True, "ban_ghi": ban_ghi, "tag": {}, "so_ban_ghi": 9}
    if nhom is not None:
        e["nhom_de_tai"] = nhom
    if loi:
        e["nhom_de_tai_loi"] = loi
    return e


def _nhom(gid, rec, ban_ghi=None, loi=None):
    n = {"group_id": gid, "ten": TEN_NHOM, "loai": 3, "so_ban_ghi": len(rec) if rec is not None else None, "rec": rec}
    n["ban_ghi"] = ban_ghi if ban_ghi is not None else [{"rec": r, "tieu_de": "Bài %d" % r, "so_tep": 0, "thung_rac": False,
                                                         "nam": "2020", "tac_gia": "X"} for r in rec or []]
    if loi:
        n["loi"] = loi
    return n


def _de_tai(tltk=("111", "10.1/abc"), **kw):
    d = {"ma": "de-tai-x", "tltk": list(tltk), "bi_danh": {}, "nguon": "DE_CUONG", "do_duoc": True, "nhom_endnote": TEN_NHOM,
         "nhom_nguon": "bien_nhan", "rec_khong_dinh_danh": [], "so_theo_id": {"111": "1", "10.1/abc": "2"}}
    d.update(kw)
    return d


def test_ban_ghi_thua_la_ban_ghi_trong_nhom_khong_khop_tltk_hien_hanh():
    en = _endnote({"111": [_bg(1)], "10.1/abc": [_bg(2)]}, {TEN_NHOM: [_nhom(135, [1, 2, 3, 4])]})
    r = DC.phan_loai_de_tai(_de_tai(rec_khong_dinh_danh=[4]), en, tag_rut_bai="⛔")
    n = r["nhom"]
    assert n["do_duoc"] and n["co_nhom"] and n["so_ban_ghi"] == 4
    assert n["so_thua"] == 1 and [b["rec"] for b in n["thua"]] == [3], "rec 4 là TLTK không định danh (biên nhận) — không thừa"
    assert n["thieu_khoi_nhom"] == [] and n["group_id"] == [135]


def test_ban_ghi_thung_rac_cua_tltk_khong_bao_gio_la_thua_va_tltk_ngoai_nhom_duoc_bao():
    en = _endnote({"111": [_bg(1), _bg(5, thung_rac=True)], "10.1/abc": [_bg(2)]}, {TEN_NHOM: [_nhom(1, [1, 5])]})
    n = DC.phan_loai_de_tai(_de_tai(), en, tag_rut_bai="⛔")["nhom"]
    assert n["so_thua"] == 0, "bản ghi (kể cả thùng rác) khớp định danh TLTK không phải thừa"
    assert n["thieu_khoi_nhom"] == ["10.1/abc"]


def test_nhom_khong_do_duoc_khong_bao_gio_la_khong_thua():
    en = _endnote({"111": [_bg(1)]}, None, loi="không đọc được nhóm EndNote — OSError: x")
    n = DC.phan_loai_de_tai(_de_tai(tltk=("111",)), en, tag_rut_bai="⛔")["nhom"]
    assert n["do_duoc"] is False and n["so_thua"] is None and "không đọc được" in n["ly_do"]
    n2 = DC.phan_loai_de_tai(_de_tai(tltk=("111",)), {"bat": True, "do_duoc": False, "ly_do": "vắng"}, tag_rut_bai="⛔")["nhom"]
    assert n2["do_duoc"] is False and n2["so_thua"] is None and n2["ly_do"] == "vắng"
    n3 = DC.phan_loai_de_tai(_de_tai(tltk=("111",)), _endnote({"111": [_bg(1)]}, {TEN_NHOM: [_nhom(1, None, loi="hỏng")]}),
                             tag_rut_bai="⛔")["nhom"]
    assert n3["do_duoc"] is False and n3["ly_do"] == "hỏng"


def test_hai_nhom_cung_ten_khong_gop_thanh_vien():
    en = _endnote({"111": [_bg(1)]}, {TEN_NHOM: [_nhom(7, [1, 9]), _nhom(8, [1])]})
    n = DC.phan_loai_de_tai(_de_tai(tltk=("111",)), en, tag_rut_bai="⛔")["nhom"]
    assert n["do_duoc"] is False and n["group_id"] == [7, 8] and "cùng tên" in n["ly_do"] and n["thua"] == []


def test_chua_co_nhom_la_do_duoc_va_moi_tltk_nam_ngoai():
    en = _endnote({"111": [_bg(1)], "10.1/abc": [_bg(2)]}, {TEN_NHOM: []})
    n = DC.phan_loai_de_tai(_de_tai(), en, tag_rut_bai="⛔")["nhom"]
    assert n["do_duoc"] and n["co_nhom"] is False and n["thieu_khoi_nhom"] == ["10.1/abc", "111"]


def test_chi_tiet_tltk_mang_so_tac_gia_nam_tieu_de_tu_ban_ghi_endnote():
    en = _endnote({"111": [_bg(1, tieu_de="Bài một", tac_gia="Nguyen, An và cs.", nam="2024")], "10.1/abc": []}, {TEN_NHOM: []})
    ct = {c["id"]: c for c in DC.phan_loai_de_tai(_de_tai(), en, tag_rut_bai="⛔")["chi_tiet"]}
    assert (ct["111"]["so"], ct["111"]["tac_gia"], ct["111"]["nam"], ct["111"]["tieu_de"]) == ("1", "Nguyen, An và cs.", "2024", "Bài một")
    assert ct["10.1/abc"]["trang_thai"] == "thieu" and ct["10.1/abc"]["so"] == "2"


def test_bien_nhan_nhom_doc_ten_va_rec_khong_dinh_danh_roi_lui_nguon(tmp_path):
    e = tmp_path / "de-tai-x"
    e.mkdir()
    (e / "ENDNOTE_TLTK_de-tai-x.json").write_text(json.dumps({
        "nhom": "NC · Tên dài (de-tai-x)", "khong_dinh_danh": {"ids": {"2": '<RecordID database="1" recNum="7475" />', "3": "7476",
                                                                      "9": "rác"}}}), encoding="utf-8", newline="\n")
    r = DC.doc_bien_nhan_nhom(e, "de-tai-x", {"DE-TAI_de-tai-x": "Nhóm ghi nhớ"})
    assert r == {"nhom_endnote": "NC · Tên dài (de-tai-x)", "nhom_nguon": "bien_nhan", "rec_khong_dinh_danh": [7475, 7476]}
    (e / "ENDNOTE_TLTK_de-tai-x.json").unlink()
    assert DC.doc_bien_nhan_nhom(e, "de-tai-x", {"DE-TAI_de-tai-x": "Nhóm ghi nhớ"})["nhom_endnote"] == "Nhóm ghi nhớ"
    r3 = DC.doc_bien_nhan_nhom(e, "de-tai-x", {})
    assert r3 == {"nhom_endnote": "NC · de-tai-x", "nhom_nguon": "mac_dinh", "rec_khong_dinh_danh": []}
    assert DC.so_rec_ma('<RecordID database="1" recNum="12" />') == 12 and DC.so_rec_ma(" 5 ") == 5 and DC.so_rec_ma("x") is None


def test_doc_nhom_de_tai_loi_thanh_khong_do_duoc():
    class SkHong:
        def nhom_theo_ten_ds(self, tv, ten):
            raise OSError("khoá")
    assert "nhom_de_tai_loi" in DC.doc_nhom_de_tai(Path("/x.enl"), [TEN_NHOM], SkHong())
    assert DC.doc_nhom_de_tai(None, [TEN_NHOM], SkHong()) == {} and DC.doc_nhom_de_tai(Path("/x"), [], SkHong()) == {}


def test_chup_doc_nhom_tach_rieng_va_giu_dong_thi_hanh_doc_endnote():
    import inspect
    nguon = [d.strip() for d in inspect.getsource(DC.chup).splitlines()]
    assert "endnote.update(doc_nhom_de_tai(thu_vien, [d[\"nhom_endnote\"] for d in de_tai if d.get(\"nhom_endnote\")], sk))" in nguon
    assert "rw = doc_rw(goc, sorted({i for d in de_tai for i in d.get(\"tltk\") or [] if la_chi_doi(i)}))" in nguon


def test_dong_nhom_cli():
    assert DC.dong_nhom(None) == ""
    assert DC.dong_nhom({"ten": "N", "do_duoc": False, "ly_do": "vắng"}).startswith("⚪")
    d = DC.dong_nhom({"ten": "N", "do_duoc": True, "co_nhom": True, "so_ban_ghi": 70, "so_thua": 2,
                      "thua": [{"rec": 7481}, {"rec": 9645}], "thieu_khoi_nhom": []})
    assert d.startswith("🟡") and "7481, 9645" in d and "70 bản ghi" in d
    assert DC.dong_nhom({"ten": "N", "do_duoc": True, "co_nhom": True, "so_ban_ghi": 3, "so_thua": 0, "thieu_khoi_nhom": []}).startswith("🟢")


# ───────────────────────────── N4: rút bài TLTK chỉ-DOI ─────────────────────────────
def test_phan_loai_rw_bat_doi_xung_va_bo_qua_pmid():
    rw = {"do_duoc": True, "ngay_nen": "2026-11-07", "ket": {"10.1/rut": {"status": "retracted", "retraction_date": "2025-01-02T0"},
                                                            "10.1/eoc": {"status": "expression_of_concern"}}}
    r = DC.phan_loai_rw(["111", "10.1/rut", "10.1/eoc", "10.1/sach"], rw)
    assert r["do_duoc"] and r["ngay_nen"] == "2026-11-07" and set(r["ket_qua"]) == {"10.1/rut", "10.1/eoc", "10.1/sach"}
    assert r["ket_qua"]["10.1/rut"] == {"ket": "rut", "ngay_rut": "2025-01-02"}
    assert r["ket_qua"]["10.1/eoc"]["ket"] == "eoc" and r["ket_qua"]["10.1/sach"]["ket"] == "chua_thay"
    assert DC.phan_loai_rw(["10.1/x"], {"do_duoc": False, "ly_do": "vắng"}) == {"do_duoc": False, "ly_do": "vắng", "ngay_nen": "",
                                                                              "ket_qua": {}}
    assert DC.phan_loai_rw(["10.1/x"], None)["do_duoc"] is False


def test_doc_rw_luu_ngay_tai_khong_luu_tuoi_va_loi_thanh_khong_do_duoc():
    class ChiMuc:
        def tai_ve_luc(self):
            return dt.datetime(2026, 11, 7, 9, 0, tzinfo=dt.timezone.utc)

        def tra_doi(self, d):
            return {"status": "retracted", "retraction_date": "2025"} if d == "10.1/rut" else None
    r = DC.doc_rw(Path("."), ["10.1/rut", "10.1/khac"], nap_chi_muc=lambda: (ChiMuc(), None, 27.8))
    assert r == {"do_duoc": True, "ly_do": "", "ngay_nen": "2026-11-07", "ket": {"10.1/rut": {"status": "retracted",
                                                                                              "retraction_date": "2025"}}}
    assert "tuoi" not in json.dumps(r), "tuổi đổi mỗi lần đo ⇒ vân tay nội dung đổi ⇒ vault ghi lại vô ích"
    assert DC.doc_rw(Path("."), ["x"], nap_chi_muc=lambda: (None, "vắng nền", None)) == {"do_duoc": False, "ly_do": "vắng nền"}

    def hong():
        raise RuntimeError("x")
    assert DC.doc_rw(Path("."), ["x"], nap_chi_muc=hong)["do_duoc"] is False


def test_nhan_rut_rw_khong_bao_gio_noi_chua_bi_rut():
    rw = {"do_duoc": True, "ngay_nen": "2026-11-07", "ket_qua": {"10.1/a": {"ket": "chua_thay"}, "10.1/r": {"ket": "rut",
                                                                                                          "ngay_rut": "2025-01-02"},
                                                                 "10.1/e": {"ket": "eoc"}}}
    nhan, duong = NC.nhan_rut_rw({"pmid": "", "doi": "10.1/a"}, rw, HOM_NAY)
    assert not duong and "chưa thấy trong danh mục Retraction Watch tải 2026-11-07" in nhan and "không có nghĩa là chưa bị rút" in nhan
    nhan, duong = NC.nhan_rut_rw({"pmid": "", "doi": "10.1/r"}, rw, HOM_NAY)
    assert duong and "ĐÃ RÚT" in nhan and "2025-01-02" in nhan
    assert NC.nhan_rut_rw({"pmid": "", "doi": "10.1/e"}, rw, HOM_NAY)[1] is True
    # nền quá hạn: tín hiệu âm thành «chưa kiểm còn hạn», tín hiệu dương vẫn nêu
    nhan, duong = NC.nhan_rut_rw({"pmid": "", "doi": "10.1/a"}, rw, dt.date(2026, 12, 8))
    assert not duong and "quá hạn" in nhan and "chưa thấy" not in nhan
    assert NC.nhan_rut_rw({"pmid": "", "doi": "10.1/r"}, rw, dt.date(2027, 6, 1))[1] is True
    assert NC.nhan_rut_rw({"pmid": "5", "doi": "10.1/r"}, rw, HOM_NAY) == ("", False), "TLTK có PMID: biên nhận A12 lo"
    assert NC.nhan_rut_rw({"pmid": "", "doi": "10.1/a"}, {"do_duoc": False}, HOM_NAY) == ("", False)
    for v in ("10.1/a", "10.1/r", "10.1/e"):
        assert "chưa bị rút" not in NC.nhan_rut_rw({"pmid": "", "doi": v}, rw, HOM_NAY)[0].replace("không có nghĩa là chưa bị rút", "")


def test_tra_hop_nhat_uu_tien_nhan_da_kiem_cua_vault_va_nhan_duong_tinh_rw():
    d = NC.DeTai(ma="x", tham_khao=[{"pmid": "", "doi": "10.1/a"}, {"pmid": "", "doi": "10.1/r"}])
    rw = {"do_duoc": True, "ngay_nen": "2026-11-07", "ket_qua": {"10.1/a": {"ket": "chua_thay"}, "10.1/r": {"ket": "rut"}}}

    def tra_da_kiem(r):
        return {"ten": "H", "rut_ma": "da-kiem-con-han", "rut_nhan": "Đã kiểm", "rut_duong": False, "chu_de": []}
    ra = NC.tra_hop_nhat(d, tra_da_kiem, HOM_NAY, rw)
    assert ra[0][1]["rut_nhan"] == "Đã kiểm", "nhãn «đã kiểm còn hạn» của vault thắng nhãn trung tính của nền RW"
    assert ra[1][1]["rut_duong"] is True and "ĐÃ RÚT" in ra[1][1]["rut_nhan"], "dương tính từ BẤT KỲ nguồn nào là nhận"

    def tra_chua(r):
        return {"ten": None, "rut_ma": "", "rut_nhan": "chưa kiểm ở đây", "rut_duong": False, "chu_de": []}
    assert "chưa thấy trong danh mục" in NC.tra_hop_nhat(d, tra_chua, HOM_NAY, rw)[0][1]["rut_nhan"]
    assert NC.tra_hop_nhat(d, tra_chua, HOM_NAY)[0][1]["rut_nhan"] == "chưa kiểm ở đây", "không có rw ⇒ như cũ"


# ───────────────────────────── N3: sổ khoá · CAPA · kiểm toán khoá ─────────────────────────────
def _qms(e: Path, so_khoa: dict | None = None, kiem_toan: dict | None = None, capa: list | None = None):
    q = e / "qms"
    (q / "CAPA").mkdir(parents=True, exist_ok=True)
    (q / "luu_tru" / "G0" / "v1").mkdir(parents=True, exist_ok=True)
    if so_khoa is not None:
        (q / "SO_KHOA.json").write_text(json.dumps({"schema": "so_khoa/v2", "cong": so_khoa, "tu_choi": [{"x": 1}]}),
                                        encoding="utf-8", newline="\n")
    if kiem_toan is not None:
        (q / "KIEM_TOAN_KHOA.json").write_text(json.dumps(kiem_toan), encoding="utf-8", newline="\n")
    for c in capa or []:
        (q / "CAPA" / ("%s.json" % c["ma"])).write_text(json.dumps(c), encoding="utf-8", newline="\n")


SO_KHOA = {"G0": {"phien_ban_hien_hanh": 1, "khoa_luc": "2026-12-02T12:35:31Z", "mo_boi_capa": None},
           "G1": {"phien_ban_hien_hanh": 1, "khoa_luc": "2026-12-02T12:35:31Z", "mo_boi_capa": "CAPA-1"},
           "G3": {"phien_ban_hien_hanh": 1, "khoa_luc": "2026-12-02T12:35:31Z", "mo_boi_capa": None}}
KIEM_TOAN = {"luc": "2026-12-04T05:54:56Z", "ket_luan": "CHUA_DO",
             "khau": [{"gate": "G0", "ket": "CHUA_DO", "loai": "KHOA_CON_CHUA_DO", "chua_do": ["[ma_tran] x"]},
                      {"gate": "G1", "ket": "CHUA_DAT", "loai": "DANG_MO_CO_KIEM_SOAT", "capa_mo": "CAPA-1", "do": ["[ba_truc] y"]},
                      {"gate": "G3", "ket": "DAT", "loai": "KHOA_DAT"}]}
CAPA = [{"ma": "CAPA-1", "trang_thai": "DANG_KHAC_PHUC", "muc_do": "chinh", "han_xu_ly": "2027-01-02",
         "pham_vi": {"cong": ["G0", "G1"]}}]


def test_dau_van_tay_phu_qms_bo_luu_tru(tmp_path):
    e = tmp_path / "x"
    e.mkdir()
    (e / "study_meta.json").write_text("{}", encoding="utf-8", newline="\n")
    _qms(e, SO_KHOA, KIEM_TOAN, CAPA)
    a = NC.dau_van_tay(e)
    (e / "qms" / "luu_tru" / "G0" / "v1" / "G0.md").write_text("bản lưu", encoding="utf-8", newline="\n")
    assert NC.dau_van_tay(e) == a, "bản lưu bất biến (luu_tru) không đổi trạng thái hiện hành"
    kt = dict(KIEM_TOAN, luc="2026-12-05T00:00:00Z")
    (e / "qms" / "KIEM_TOAN_KHOA.json").write_text(json.dumps(kt), encoding="utf-8", newline="\n")
    b = NC.dau_van_tay(e)
    assert b != a, "kiểm toán khoá ghi lại phải làm trang đề tài cũ đi (sự cố 05/12)"
    (e / "qms" / "CAPA" / "CAPA-1.json").write_text(json.dumps(dict(CAPA[0], trang_thai="DONG")), encoding="utf-8", newline="\n")
    assert NC.dau_van_tay(e) != b, "đóng CAPA phải làm trang đề tài cũ đi"


def test_doc_qms_doc_nguyen_van_va_bao_tep_hong(tmp_path):
    e = tmp_path / "x"
    e.mkdir()
    assert NC.doc_qms(e) == {}
    _qms(e, SO_KHOA, KIEM_TOAN, CAPA)
    (e / "qms" / "CAPA" / "CAPA-hong.json").write_text("{", encoding="utf-8", newline="\n")
    q = NC.doc_qms(e)
    assert q["so_khoa"]["G1"]["mo_boi_capa"] == "CAPA-1" and q["tu_choi"] == 1
    assert q["kiem_toan"]["luc"] == "2026-12-04T05:54:56Z" and q["kiem_toan"]["khau"]["G3"]["ket"] == "DAT"
    assert q["kiem_toan"]["khau"]["G1"]["ly_do"] == "[ba_truc] y"
    assert [c["ma"] for c in q["capa"]] == ["CAPA-1"] and q["loi"] == ["CAPA-hong.json không đọc được"]


def _de_tai_qms(tmp_path, cong):
    e = tmp_path / "x"
    e.mkdir()
    _qms(e, SO_KHOA, KIEM_TOAN, CAPA)
    return NC.DeTai(ma="x", do_duoc=True, cong=cong, qms=NC.doc_qms(e))


def test_lech_nguon_cong_dat_canh_khi_nguon_noi_nguoc_nhau(tmp_path):
    cong = [{"gate": "G0", "vi_tri": "DA_KHOA", "da_khoa": True}, {"gate": "G1", "vi_tri": "KHAU_CAN_HOAN_THIEN"},
            {"gate": "G3", "vi_tri": "CHUA_LAM_TIEP"}]
    d = _de_tai_qms(tmp_path, cong)
    lech = NC.lech_nguon_cong(d)
    assert [x["gate"] for x in lech] == ["G3"], "G3: đo sống chưa khoá · sổ khoá khoá · kiểm toán đạt (ca BTM 05/12)"
    assert lech[0] == {"gate": "G3", "buoc": False, "so_khoa": True, "kiem_toan": True}
    # G0: kiểm toán CHUA_DO không tính là lệch; không đo được công cụ sống ⇒ chỉ so hai nguồn còn lại
    d.do_duoc = False
    assert NC.lech_nguon_cong(d) == []


def test_khoi_qms_hien_ba_nguon_canh_bao_va_capa(tmp_path):
    cong = [{"gate": "G3", "vi_tri": "CHUA_LAM_TIEP"}]
    L = "\n".join(NC.khoi_qms(_de_tai_qms(tmp_path, cong), HOM_NAY))
    assert "## Sổ khoá · CAPA · Kiểm toán khoá" in L and "2026-12-04T05:54:56Z" in L and "ảnh chụp **1 ngày** tuổi" in L
    assert "mở lại bởi CAPA-1" in L and "khoá v1 (2026-12-02)" in L and "✅ đạt · KHOA_DAT" in L
    assert "> [!warning] Các nguồn nói khác nhau về G3" in L and "không phán bên nào đúng" in L
    assert "| CAPA-1 | DANG_KHAC_PHUC | chinh | 2027-01-02 | G0, G1 |" in L and "TỪ CHỐI" in L
    assert "chuan_khoa.py kiem-toan --study x" in L
    assert NC.khoi_qms(NC.DeTai(ma="y"), HOM_NAY) == []


def test_ket_buoc_khong_suy_dien():
    assert NC._ket_buoc({"vi_tri": "DA_KHOA", "da_khoa": True}) is True
    assert NC._ket_buoc({"vi_tri": "DA_KHOA", "da_khoa": False}) is None
    assert NC._ket_buoc({"vi_tri": "KHOA_NGOAI_THU_TU"}) is True
    assert NC._ket_buoc({"vi_tri": "CHO_KY"}) is False
    assert NC._ket_buoc({"vi_tri": "LA"}) is None and NC._ket_buoc({"khong_do": True}) is None and NC._ket_buoc(None) is None


# ───────────────────────────── N5 + N1 trên vault ─────────────────────────────
def test_o_tai_lieu_va_khoi_nhom_endnote():
    mo = {"111": {"so": "1", "tac_gia": "Nguyen, An và cs.", "nam": "2024", "tieu_de": "Bài | một"}}
    assert NC.o_tai_lieu({"pmid": "111", "doi": ""}, mo) == "[1] Nguyen, An và cs. (2024). Bài ¦ một"
    assert NC.o_tai_lieu({"pmid": "", "doi": "10.1/x", "so": "7"}, mo) == "[7]"
    assert NC.o_tai_lieu({"pmid": "9", "doi": ""}, mo) == "—"
    n = {"ten": TEN_NHOM, "do_duoc": True, "co_nhom": True, "so_ban_ghi": 70, "so_thua": 1, "thieu_khoi_nhom": [],
         "thua": [{"rec": 7481, "so_tep": 0, "tac_gia": "Thach Phuong, Nhung và cs.", "nam": "2023", "tieu_de": "Improving"}]}
    L = "\n".join(NC.khoi_nhom_endnote(n))
    assert "🟡 **Nhóm EndNote «NC · de-tai-x»:** 70 bản ghi · **1 bản ghi không còn là TLTK hiện hành**" in L
    assert "| 7481 | Thach Phuong, Nhung và cs. (2023). Improving | không |" in L and "KHÔNG tự dời/xoá" in L
    assert NC.khoi_nhom_endnote({"ten": "N", "do_duoc": False, "ly_do": "vắng"})[0].startswith("⚪")
    assert NC.khoi_nhom_endnote(None) == []


def test_bo_sung_de_tai_tu_anh_chup_va_render_them_cot():
    anh = {"endnote": {"do_duoc": True}, "bang": {"de_tai": [{
        "ma": "x", "co_trong_endnote": 1, "so_tltk": 1, "chi_tiet": [{"id": "10.1/a", "trang_thai": "co", "so": "3",
                                                                     "tac_gia": "A và cs.", "nam": "2025", "tieu_de": "Tựa"}],
        "nhom": {"ten": TEN_NHOM, "do_duoc": True, "co_nhom": True, "so_ban_ghi": 1, "so_thua": 0, "thieu_khoi_nhom": [], "thua": []},
        "rw_chi_doi": {"do_duoc": True, "ngay_nen": "2026-11-07", "ket_qua": {"10.1/a": {"ket": "chua_thay"}}}}]}}
    bs = DBN.bo_sung_de_tai(anh, "x")
    assert bs["mo_ta"] == {"10.1/a": {"so": "3", "tac_gia": "A và cs.", "nam": "2025", "tieu_de": "Tựa"}}
    assert bs["nhom"]["co_nhom"] and bs["rw"]["ngay_nen"] == "2026-11-07"
    assert DBN.bo_sung_de_tai(anh, "khac") is None and DBN.bo_sung_de_tai(None, "x") is None
    d = NC.DeTai(ma="x", do_duoc=False, loi="x", tham_khao=[{"pmid": "", "doi": "10.1/a"}], nguon_tham_khao="DE_CUONG")

    def tra(r):
        return {"ten": None, "rut_ma": "", "rut_nhan": "chưa kiểm ở đây", "rut_duong": False, "chu_de": []}
    v = NC.render_de_tai(d, HOM_NAY, tra, None, bs)
    assert "| Tài liệu | Nguồn | Hồ sơ trong kho chứng cứ | Rút bài |" in v
    assert "| [3] A và cs. (2025). Tựa |" in v and "chưa thấy trong danh mục Retraction Watch tải 2026-11-07" in v
    assert "🟢 **Nhóm EndNote" in v
    v0 = NC.render_de_tai(d, HOM_NAY, tra)
    assert "| Nguồn | Hồ sơ trong kho chứng cứ | Rút bài |" in v0 and "Tài liệu |" not in v0, "không bổ sung ⇒ bảng như cũ"


# ───────────────────────────── N6: kích hoạt đo lại giữa phiên ─────────────────────────────
def test_hom_viec_phong_doi_chieu_khi_cu_va_khong_bao_gio_nem(monkeypatch):
    monkeypatch.delenv("EBM_KHONG_LAM_MOI_OBSIDIAN", raising=False)
    goi = []
    assert HV.phong_doi_chieu(can=lambda g: True, phong=lambda: goi.append(1) or True) is True and goi == [1]
    assert HV.phong_doi_chieu(can=lambda g: False, phong=lambda: goi.append(2) or True) is False and goi == [1]

    def hong(g):
        raise OSError("x")
    assert HV.phong_doi_chieu(can=hong, phong=lambda: True) is False
    monkeypatch.setenv("EBM_KHONG_LAM_MOI_OBSIDIAN", "1")
    assert HV.phong_doi_chieu(can=lambda g: True, phong=lambda: goi.append(3) or True) is False and goi == [1]


def test_hom_viec_duoi_pytest_khong_phong_that_va_lam_moi_goi_doi_chieu():
    import inspect
    assert HV.phong_doi_chieu() is False, "dưới pytest không phóng tiến trình thật"
    dong = [d.strip() for d in inspect.getsource(HV.lam_moi).splitlines()]
    i = dong.index("if tep == TEP:")
    assert dong[i + 2].startswith("phong_doi_chieu()"), "lượt làm mới hòm việc (cả giữa phiên) phải phóng đo lại đối chiếu"


# ───────────────────────────── tu_sua_chua: tải lại nền Retraction Watch ─────────────────────────────
def test_tu_sua_chua_co_muc_rw_khi_co_repo_y_khoa_va_vang_khi_khong(monkeypatch, tmp_path):
    TS = _nap("_ts_kn1205", "tu_sua_chua.py")
    muc = [v for v in TS.VIEC_MAY if v[0].startswith("Nền Retraction Watch sắp/đã quá hạn")]   # khác mục Cloud có sẵn
    if TS.RW_Y_KHOA:
        assert len(muc) == 1 and muc[0][1][-1] == "--kiem" and muc[0][2][-1] == "--phong-nen" and muc[0][3] is False
        assert muc[0][1][1].endswith("medical-ebm-automation/tools/tai_retraction_watch.py")
    else:
        assert muc == []
    monkeypatch.setattr(TS, "REPO", tmp_path)
    monkeypatch.setattr(TS, "_cong_cu_cay_chinh", lambda ten: "tools/%s" % ten)
    assert TS._cong_cu_y_khoa("khong_co_tep_nay.py") is None


# ───────────────────────────── hòm việc: dòng nhóm + rút bài chỉ-DOI ─────────────────────────────
def test_giac_quan_dong_nhom_va_rw_duong_tinh():
    d = {"ma": "de-tai-x", "lenh_nap": "python3 tools/nap_endnote_de_tai.py --study de-tai-x",
         "nhom": {"ten": TEN_NHOM, "do_duoc": True, "co_nhom": True, "so_thua": 2, "thua": [{"rec": 7481}, {"rec": 9645}],
                  "thieu_khoi_nhom": ["111"]}}
    ra = TD._dong_nhom_de_tai(d)
    assert ra[0][1] == "🛎" and "2 bản ghi KHÔNG còn là tài liệu tham khảo" in ra[0][2] and "7481, 9645" in ra[0][2]
    assert "KHÔNG xoá" in ra[0][2] and "hệ không tự dời" in ra[0][2]
    assert "NGOÀI nhóm" in ra[1][2] and ra[1][3] == d["lenh_nap"]
    assert TD._dong_nhom_de_tai({"ma": "x"}) == []
    assert TD._dong_nhom_de_tai({"ma": "x", "nhom": {"do_duoc": False, "ly_do": "vắng"}}) == []
    assert "cùng tên" in TD._dong_nhom_de_tai({"ma": "x", "nhom": {"do_duoc": False, "ly_do": "2 nhóm cùng tên «N»"}})[0][2]
    anh = {"do_luc": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "he_chung_cu": {"do_duoc": True},
           "endnote": {"bat": True, "do_duoc": True}, "obsidian": {"do_duoc": True},
           "bang": {"hang": [], "de_tai": [dict(d, rw_chi_doi={"do_duoc": True, "ngay_nen": "2026-11-07",
                                                               "ket_qua": {"10.1/r": {"ket": "rut"}, "10.1/a": {"ket": "chua_thay"}}})]}}
    dong = TD.giac_quan_doi_chieu_ba_noi(anh=anh)
    rw = [x for x in dong if "Retraction Watch" in x[2]]
    assert len(rw) == 1 and rw[0][0] == 0 and rw[0][1] == "👤" and "10.1/r" in rw[0][2] and "10.1/a" not in rw[0][2]
    assert any("KHÔNG còn là tài liệu tham khảo" in x[2] for x in dong)


def test_render_de_tai_chen_khoi_qms_truoc_muc_tltk(tmp_path):
    d = _de_tai_qms(tmp_path, [{"gate": "G3", "vi_tri": "CHUA_LAM_TIEP"}])
    d.tham_khao, d.nguon_tham_khao = [{"pmid": "111", "doi": ""}], "DE_CUONG"

    def tra(r):
        return {"ten": None, "rut_ma": "", "rut_nhan": "chưa kiểm ở đây", "rut_duong": False, "chu_de": []}
    v = NC.render_de_tai(d, HOM_NAY, tra)
    i, j = v.find("## Sổ khoá · CAPA · Kiểm toán khoá"), v.find("## Tài liệu tham khảo của đề tài")
    assert 0 < i < j, "trang đề tài phải hiện sổ khoá/CAPA/kiểm toán khoá (trước mục TLTK)"
    assert "Các nguồn nói khác nhau về G3" in v[i:j]


def test_doc_endnote_xin_tac_gia_cho_cot_tai_lieu(tmp_path):
    # N5: cột «Tài liệu» cần tác giả đầu ⇒ lượt đo thật phải xin `tac_gia=True` (mặc định của cảm biến là KHÔNG, để giữ
    # nguyên phép tra cũ cho mọi nơi gọi khác) — đột biến bỏ đối số này từng sống sót (05/12/2026)
    tv = tmp_path / "thu-vien.enl"
    tv.write_text("", encoding="utf-8", newline="\n")
    goi = []

    class SkGhi:
        @staticmethod
        def tra_dinh_danh(_tv, _ids, tac_gia=False):
            goi.append(tac_gia)
            return {}

        @staticmethod
        def _ket_noi(_tv):
            class K:
                def close(self):
                    pass
            return K()

        @staticmethod
        def dem_ban_ghi(_tv):
            return {"trong_thu_vien": 0}

    class GtGia:
        @staticmethod
        def doc_tag(_kn):
            return {}, {}

    kq = DC.doc_endnote(tv, ["111"], SkGhi, GtGia)
    assert kq["do_duoc"] is True and goi == [True]
