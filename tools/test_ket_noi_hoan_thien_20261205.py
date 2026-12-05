# -*- coding: utf-8 -*-
"""Hồi quy 05/12/2026 — hoàn thiện kết nối EndNote · Obsidian (bác sĩ: «Giải quyết các vấn đề còn lại giúp cho vấn đề kết nối
Endnote và Obsidian được hoàn thiện»; duyệt «Làm N7»).

N7: mỗi TLTK có PMID/DOI của đề tài một hồ sơ ổn định `02 Nghiên cứu/Tài liệu tham khảo/TLTK · …` — tác giả · năm · tạp chí (bản
ghi EndNote, cột `secondary_title`) · đề tài trích + số [n] · rút bài bất đối xứng · ô EndNote · hồ sơ kho chứng cứ; gộp theo định
danh giữa hai đề tài; không chép tóm tắt/toàn văn NXB; không in ngày chạy (KN-11).
Ngoại tuyến: sqlite giả, không mạng, không đọc thư viện/vault thật.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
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


SK = _nap("_sk_ht1205", "endnote_suc_khoe.py")
DC = _nap("_dc_ht1205", "doi_chieu_ba_noi.py")
NC = _nap("_nc_ht1205", "obsidian_nghien_cuu.py")
DBN = _nap("_dbn_ht1205", "obsidian_dong_bo.py")

HOM_NAY = dt.date(2026, 12, 5)


# ───────────────────────────── tạp chí từ bản ghi EndNote ─────────────────────────────
def _thu_vien(goc: Path, co_tap_chi: bool = True) -> Path:
    tv = goc / "My EndNote Library.enl"
    tv.write_bytes(b"enl")
    d = goc / "My EndNote Library.Data" / "sdb"
    d.mkdir(parents=True)
    kn = sqlite3.connect(d / "sdb.eni")
    kn.executescript("""
        CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, title TEXT, year TEXT, accession_number TEXT,
                           electronic_resource_number TEXT, author TEXT%s);
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
    """ % (", secondary_title TEXT" if co_tap_chi else ""))
    hang = [(1, 0, "Bài một", "2024", "111", "", "Nguyen, An\rTran, Binh", "  BMC health services research "),
            (2, 0, "Bài hai", "2023", "", "10.1/abc", "Bộ Y tế,", None)]
    kn.executemany("INSERT INTO refs VALUES (%s)" % ",".join("?" * (8 if co_tap_chi else 7)),
                   hang if co_tap_chi else [h[:7] for h in hang])
    kn.commit()
    kn.close()
    return tv


def test_tra_dinh_danh_doc_tap_chi_khi_xin_mo_ta_va_chiu_thu_vien_thieu_cot(tmp_path):
    tv = _thu_vien(tmp_path)
    ra = SK.tra_dinh_danh(tv, ["111", "10.1/abc"], tac_gia=True)
    assert ra["111"][0]["tap_chi"] == "BMC health services research" and ra["10.1/abc"][0]["tap_chi"] == ""
    mac_dinh = SK.tra_dinh_danh(tv, ["111"])["111"][0]
    assert "tap_chi" not in mac_dinh and "tac_gia" not in mac_dinh, "mặc định: đầu ra y hệt bản cũ (chốt tương đương 03/12)"
    (tmp_path / "b").mkdir()
    ra2 = SK.tra_dinh_danh(_thu_vien(tmp_path / "b", co_tap_chi=False), ["111"], tac_gia=True)
    assert ra2["111"][0]["tap_chi"] == "", "thư viện thiếu cột secondary_title: không vỡ, tạp chí rỗng"


def test_mo_ta_ban_ghi_va_bo_sung_chi_ghi_tap_chi_khi_co():
    assert DC.mo_ta_ban_ghi({"tac_gia": "A", "nam": "2024", "tieu_de": "T", "tap_chi": "J"})["tap_chi"] == "J"
    assert "tap_chi" not in DC.mo_ta_ban_ghi({"tac_gia": "A", "nam": "2024", "tieu_de": "T", "tap_chi": ""})
    anh = {"endnote": {"do_duoc": True}, "bang": {"de_tai": [{"ma": "DT", "chi_tiet": [
        {"id": "111", "so": "1", "tac_gia": "A", "nam": "2024", "tieu_de": "T", "tap_chi": "J"},
        {"id": "10.1/x", "so": "2", "tac_gia": "B", "nam": "2020", "tieu_de": "U"}]}]}}
    mo = DBN.bo_sung_de_tai(anh, "DT")["mo_ta"]
    assert mo["111"]["tap_chi"] == "J" and "tap_chi" not in mo["10.1/x"], "ảnh chụp cũ không có tạp chí ⇒ khoá vắng"


# ───────────────────────────── N7: hồ sơ TLTK ─────────────────────────────
def _tra(hub: dict | None = None):
    """Tra GIẢ theo luật của `xuat_obsidian.lap_tra`: PMID trước, rồi DOI — hồ sơ kho mang khoá PMID nên TLTK chỉ-DOI tra trượt."""
    hub = hub or {}

    def tra(r):
        k = r.get("pmid") or r.get("doi")
        if k in hub:
            return dict(hub[k])
        return {"ten": None, "rut_ma": "", "rut_duong": False, "chu_de": [],
                "rut_nhan": "chưa kiểm ở đây (nguồn chưa có hồ sơ trong kho chứng cứ của vault)"}
    return tra


HUB = {"111": {"ten": "PMID 111", "rut_ma": "da-kiem-con-han", "rut_nhan": "đã kiểm", "rut_duong": False,
               "chu_de": ["HaiLong_20261101"]},
       "222": {"ten": "PMID 222", "rut_ma": "da-rut", "rut_nhan": "ĐÃ RÚT (sổ rút bài)", "rut_duong": True, "chu_de": []}}


def _hai_de_tai():
    a = NC.DeTai(ma="dt-a", tieu_de="A", tham_khao=[{"pmid": "111", "doi": "10.9/AAA", "so": "1"}, {"pmid": "222", "doi": "", "so": "2"},
                                                    {"pmid": "", "doi": "10.5/x:y", "so": "3"}])
    b = NC.DeTai(ma="dt-b", tieu_de="B", tham_khao=[{"pmid": "", "doi": "https://doi.org/10.9/aaa", "so": "7"},
                                                    {"pmid": "333", "doi": "", "so": "8"}])
    return [a, b]


def _bo_sung():
    return {"dt-a": {"mo_ta": {"111": {"so": "1", "tac_gia": "Nguyen, An và cs.", "nam": "2024", "tieu_de": "Bài | một",
                                       "tap_chi": "BMC Health Serv Res"}}},
            "dt-b": {"mo_ta": {"333": {"so": "8", "tac_gia": "Le, C", "nam": "2019", "tieu_de": "Bài ba"}}}}


def test_gop_theo_dinh_danh_giua_hai_de_tai_ke_ca_khi_mot_ben_chi_ghi_doi():
    ds = _hai_de_tai()
    hs = NC.gom_ho_so_tltk(ds, HOM_NAY, _tra(HUB), None, _bo_sung())
    assert sorted(hs) == [("DOI", "10.5/x:y"), ("PMID", "111"), ("PMID", "222"), ("PMID", "333")]
    h = hs[("PMID", "111")]
    assert [(x["ma"], x["so"]) for x in h["trich"]] == [("dt-a", "1"), ("dt-b", "7")], "đề tài B ghi DOI (URL, hoa/thường khác)"
    assert h["ten"] == "TLTK · PMID 111" and h["hub"] == "PMID 111" and h["chu_de"] == ["HaiLong_20261101"]
    assert h["mo_ta"]["tap_chi"] == "BMC Health Serv Res"
    assert hs[("DOI", "10.5/x:y")]["ten"] == "TLTK · DOI 10.5_x_y", "ký tự cấm trong tên tệp/liên kết ⇒ «_»"
    assert NC.khoa_ho_so_tltk({"pmid": "", "doi": ""}) is None


def test_ten_trung_sau_khi_thay_ky_tu_cam_khong_ghi_de_nhau():
    ds = [NC.DeTai(ma="dt", tieu_de="", tham_khao=[{"pmid": "", "doi": "10.1/a:b"}, {"pmid": "", "doi": "10.1/a/b"}])]
    hs = NC.gom_ho_so_tltk(ds, HOM_NAY, _tra())
    ten = sorted(h["ten"] for h in hs.values())
    assert len(set(t.lower() for t in ten)) == 2 and ten[0] == "TLTK · DOI 10.1_a_b"


def test_ho_so_tltk_rut_bai_bat_doi_xung_khong_in_ngay_khong_chep_tom_tat():
    ds = _hai_de_tai()
    hs = NC.gom_ho_so_tltk(ds, HOM_NAY, _tra(HUB), None, _bo_sung())
    van = NC.render_ho_so_tltk(hs[("PMID", "111")])
    assert "**Tài liệu:** Nguyen, An và cs. (2024). Bài ¦ một. *BMC Health Serv Res*." in van
    assert "PMID [111](https://pubmed.ncbi.nlm.nih.gov/111/)" in van and "DOI [10.9/AAA](https://doi.org/10.9/AAA)" in van
    assert "| [[dt-a]] | [1] | đã kiểm |" in van
    assert "| [[dt-b]] | [7] | đã kiểm |" in van, "đề tài B chỉ ghi DOI vẫn tra theo PMID đã biết ⇒ cùng nhãn, không «chưa kiểm» oan"
    assert "[[PMID 111]]" in van and "- [[HaiLong_20261101]]" in van and NC.CUNG_CO_KIEM_CHUNG in van
    assert "2026-12-05" not in van, "KN-11: không in ngày chạy"
    assert 'loai: "tltk-de-tai"' in van and 'tap_chi: "BMC Health Serv Res"' in van and 'de_tai: ["dt-a", "dt-b"]' in van
    # rút bài: dương tính ⇒ cảnh báo + thẻ; không nhãn ⇒ «chưa kiểm rút bài», KHÔNG BAO GIỜ «chưa bị rút»
    v2 = NC.render_ho_so_tltk(hs[("PMID", "222")])
    assert "[!danger]" in v2 and "ebm/da-rut" in v2 and "ĐÃ RÚT (sổ rút bài)" in v2
    h3 = dict(hs[("PMID", "333")], trich=[dict(hs[("PMID", "333")]["trich"][0], rut_nhan="")])
    v3 = NC.render_ho_so_tltk(h3)
    assert "chưa kiểm rút bài" in v3 and "chưa bị rút" not in v3 and "[!danger]" not in v3
    assert "Chưa có hồ sơ trong kho chứng cứ của vault" in v3
    # không có mô tả EndNote ⇒ nói thẳng, không bịa
    assert "chưa đọc được mô tả từ EndNote" in NC.render_ho_so_tltk(hs[("DOI", "10.5/x:y")])


def test_duong_dan_nam_duoi_lop_nghien_cuu_de_duoc_giu_khi_khong_do_duoc():
    p = NC.duong_ho_so_tltk("TLTK · PMID 1")
    assert p == "02 Nghiên cứu/Tài liệu tham khảo/TLTK · PMID 1.md" and p.startswith(NC.TIEN_TO)


def test_dung_lop_sinh_ho_so_va_trang_de_tai_lien_ket_toi_ho_so():
    ds = _hai_de_tai()
    bs = _bo_sung()
    ra = NC.dung_lop(ds, HOM_NAY, _tra(HUB), endnote_cua=lambda ma: ((lambda r: "#9 · có"), "**EndNote:** x") if ma == "dt-a" else None,
                     bo_sung_cua=bs.get)
    tltk = sorted(k for k in ra if k.startswith(NC.THU_MUC_TLTK + "/"))
    assert tltk == sorted(NC.duong_ho_so_tltk(t) for t in ("TLTK · DOI 10.5_x_y", "TLTK · PMID 111", "TLTK · PMID 222",
                                                            "TLTK · PMID 333"))
    a = ra[NC.duong_ghi_chu("dt-a")]
    assert "| [1] Nguyen, An và cs. (2024). Bài ¦ một | [[TLTK · PMID 111]] | [[PMID 111]] | đã kiểm | #9 · có |" in a
    assert "**3/3** tài liệu có hồ sơ TLTK riêng" in a and "bản ghi EndNote" in a
    b = ra[NC.duong_ghi_chu("dt-b")]
    assert "[[TLTK · PMID 111]]" in b, "đề tài B ghi DOI vẫn trỏ về cùng hồ sơ PMID"
    assert "bản ghi EndNote" not in b.split("hồ sơ TLTK riêng")[1].split("\n")[0], "đề tài không có cột EndNote ⇒ không kể"
    h111 = ra[NC.duong_ho_so_tltk("TLTK · PMID 111")]
    assert "| [[dt-a]] | [1] | đã kiểm | #9 · có |" in h111 and "| [[dt-b]] | [7] | đã kiểm | ⚪ |" in h111
    # cảnh báo rút bài trên trang đề tài trỏ tới hồ sơ TLTK
    assert "> - [[TLTK · PMID 222]]: ĐÃ RÚT (sổ rút bài)" in a
    # chạy lại hôm khác (không đổi dữ liệu) ⇒ hồ sơ TLTK y hệt (KN-11)
    ra2 = NC.dung_lop(ds, HOM_NAY + dt.timedelta(days=1), _tra(HUB),
                      endnote_cua=lambda ma: ((lambda r: "#9 · có"), "**EndNote:** x") if ma == "dt-a" else None, bo_sung_cua=bs.get)
    assert all(ra[k] == ra2[k] for k in tltk)


def test_tat_ho_so_tltk_thi_lop_nhu_cu():
    ds = _hai_de_tai()
    ra = NC.dung_lop(ds, HOM_NAY, _tra(HUB), ho_so_tltk=False)
    assert not [k for k in ra if k.startswith(NC.THU_MUC_TLTK + "/")]
    assert "hồ sơ TLTK riêng" not in ra[NC.duong_ghi_chu("dt-a")] and "[[TLTK ·" not in ra[NC.duong_ghi_chu("dt-a")]


def test_thu_tu_de_tai_khong_doi_noi_dung_ho_so():
    ds = _hai_de_tai()
    bs = _bo_sung()
    x = NC.dung_lop(ds, HOM_NAY, _tra(HUB), bo_sung_cua=bs.get)
    y = NC.dung_lop(list(reversed(ds)), HOM_NAY, _tra(HUB), bo_sung_cua=bs.get)
    assert {k: v for k, v in x.items() if k.startswith(NC.THU_MUC_TLTK)} == {k: v for k, v in y.items() if k.startswith(NC.THU_MUC_TLTK)}
