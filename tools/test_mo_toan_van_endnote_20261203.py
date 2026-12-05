"""Chốt cho LỐI MỞ từ vault Obsidian sang EndNote + phân loại «khớp qua DOI» (03/12/2026).

Bác sĩ 03/12/2026: «Việc kết nối Endnote và Obsidian tiếp tục nâng cấp tốt nhất giúp tôi». Đo trước khi làm:
  • hồ sơ nguồn «Áp dụng» chỉ ghi «EndNote: có · toàn văn có» — biết có mà KHÔNG mở được; ghi chú đề tài không nói TLTK nào có
    toàn văn trong EndNote (C1a đo thật: 43/57);
  • EndNote lưu HAI kiểu tệp đính kèm: tệp CHÉP vào thư viện (đường dẫn tương đối trong `.Data/PDF/`) và tệp LIÊN KẾT (đường dẫn
    tuyệt đối — bản tóm tắt tiếng Việt `…_TomTatChungCu.pdf`); trước đây mọi dòng `file_res` đều tính là «có toàn văn» (một bản
    ghi chỉ có PDF tóm tắt, hay tệp đã mất trên đĩa, là xanh giả);
  • bộ đối chiếu nhắc «xét điền PMID» mãi cho 3 bản ghi mang mã Web of Science dù công cụ điền không bao giờ ghi vào đó.
Các phép thử dưới đây giữ: cảm biến trả đường dẫn tệp + Accession Number; chỉ tệp toàn văn CÒN trên đĩa mới là «có toàn văn»;
chỉ ô Accession Number trống mới là việc; vault dựng liên kết `file://` đúng (mã hoá phần trăm, không trỏ ra ngoài thư mục PDF),
không có ảnh chụp/ảnh cũ ⇒ không in liên kết gãy, không bao giờ «chưa có» khi chưa đo. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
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


SK = _nap("_sk_mo_tv", "endnote_suc_khoe.py")
DC = _nap("_dc_mo_tv", "doi_chieu_ba_noi.py")
DBN = _nap("_dbn_mo_tv", "obsidian_dong_bo.py")
X = _nap("_x_mo_tv", "xuat_obsidian.py")
NC = X.NC
GT = _nap("_gt_mo_tv", "gan_tag_endnote.py")
TD = _nap("_td_mo_tv", "tu_de_xuat_viec.py")
SAO, RUT = GT.TAG_AP_DUNG, GT.TAG_RUT_BAI
HOM_NAY = dt.date(2026, 12, 3)
BAY_GIO = dt.datetime(2026, 12, 3, 12, 0, 0, tzinfo=dt.timezone(dt.timedelta(hours=7)))
DASH = "WebDashboard_Tim_20261101.html"
GOC = "/Thu vien/My EndNote Library.Data/PDF"          # gốc tuyệt đối GIẢ (hàm thuần không đọc đĩa)


# ───────────────────────────── ① cảm biến EndNote: đường dẫn tệp + Accession Number ─────────────────────────────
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
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
    """)
    kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?)", [
        (1, 0, "A", "2024", "111", ""), (2, 0, "B", "2023", "  WOS:000123  ", "10.1000/b"), (3, 0, "C", "2022", "", "10.1000/c")])
    kn.executemany("INSERT INTO file_res VALUES (?,?,?,?)", [
        (1, "/abs/TomTatChungCu/PMID-111_TomTatChungCu.pdf", 2, 1), (1, "123/PMID-111.pdf", 1, 0)])
    kn.commit()
    kn.close()
    return tv


def test_cam_bien_tra_tep_theo_file_pos_va_accession_number(thu_vien):
    kq = SK.tra_dinh_danh(thu_vien, ["111", "10.1000/b", "10.1000/c"])
    a = kq["111"][0]
    assert a["tep"] == ["123/PMID-111.pdf", "/abs/TomTatChungCu/PMID-111_TomTatChungCu.pdf"], "theo file_pos"
    assert a["so_tep"] == 2 and a["acc"] == "111"
    assert kq["10.1000/b"][0]["acc"] == "WOS:000123", "Accession Number bỏ khoảng trắng hai đầu"
    assert kq["10.1000/c"][0]["acc"] == "" and kq["10.1000/c"][0]["tep"] == [] and kq["10.1000/c"][0]["so_tep"] == 0


# ───────────────────────────── ② tệp trên đĩa: toàn văn · tóm tắt · mất ─────────────────────────────
def test_kiem_tep_tren_dia_tach_toan_van_tom_tat_va_dem_tep_mat(tmp_path):
    pdf = tmp_path / "Lib.Data" / "PDF"
    (pdf / "123").mkdir(parents=True)
    (pdf / "123" / "PMID-1.pdf").write_bytes(b"%PDF")
    tom = tmp_path / "TomTatChungCu" / "PMID-1_TomTatChungCu.pdf"
    tom.parent.mkdir()
    tom.write_bytes(b"%PDF")
    bg = {"1": [{"rec": 7, "tep": ["123/PMID-1.pdf", str(tom), "999/mat.pdf", "../ngoai.pdf"], "so_tep": 4}]}
    DC.kiem_tep_tren_dia(bg, pdf)
    b = bg["1"][0]
    assert b["tep"] == ["123/PMID-1.pdf"] and b["tom_tat_pdf"] == [str(tom)]
    assert b["tep_mat"] == 2, "tệp vắng + đường dẫn trèo ra ngoài thư mục PDF đều là «mất», không dựng liên kết"
    assert b["so_tep"] == 1, "so_tep chỉ đếm TOÀN VĂN còn trên đĩa"


def test_ban_ghi_cam_bien_cu_khong_co_tep_thi_khong_dung_vao(tmp_path):
    bg = {"1": [{"rec": 7, "so_tep": 3}]}
    DC.kiem_tep_tren_dia(bg, tmp_path)
    assert bg["1"][0] == {"rec": 7, "so_tep": 3}


@pytest.mark.parametrize("p,ok", [("1/a.pdf", True), ("a.pdf", True), ("../a.pdf", False), ("1/../a.pdf", False), ("1//a.pdf", False),
                                  ("/abs/a.pdf", False), ("C:/a.pdf", False), ("", False)])
def test_tep_an_toan_chi_nhan_duong_dan_tuong_doi_trong_thu_muc_pdf(p, ok):
    assert DC.tep_an_toan(p) is ok


def test_la_tom_tat_theo_duoi_ten_khong_theo_thu_muc():
    assert DC.la_tom_tat("/x/TomTatChungCu/PMID-1_TomTatChungCu.pdf") and DC.la_tom_tat("C:\\y\\DOI-10.1_TomTatChungCu.pdf")
    assert not DC.la_tom_tat("/x/TomTatChungCu/PMID-1.pdf") and not DC.la_tom_tat("1/PMID-1_TomTatChungCu_ban2.pdf")


def _en(ban_ghi_theo_id, tag=None):
    return {"bat": True, "do_duoc": True, "ly_do": "", "ban_ghi": ban_ghi_theo_id, "tag": tag or {}, "so_ban_ghi": 10,
            "thu_muc_pdf": GOC}


def _muc(khoa="pmid:1", doi_phu=""):
    loai, _, gt = khoa.partition(":")
    return {"khoa": khoa, "chu_de": [DASH], "tieu_de": "T", "dat_sao": True, "ten_vault": "%s %s" % (loai.upper(), gt),
            "doi_phu": doi_phu}


VT = {"bat": True, "do_duoc": True, "nguon": {"PMID 1"}}


def _hang(muc, en):
    return DC.phan_loai_nguon(muc, en, VT, tag_ap_dung=SAO, tag_rut_bai=RUT)


def test_ban_ghi_chi_co_pdf_tom_tat_KHONG_tinh_la_co_toan_van():
    h = _hang(_muc(), _en({"1": [{"rec": 7, "so_tep": 0, "tep": [], "tom_tat_pdf": ["/x/PMID-1_TomTatChungCu.pdf"]}]}, {"7": [SAO]}))
    assert h["toan_van"] is False and h["trang_thai"] == "thieu_toan_van"
    assert h["tom_tat_pdf"] == ["/x/PMID-1_TomTatChungCu.pdf"] and h["tep"] == []


def test_hang_mang_so_ban_ghi_va_tep_cua_ban_ghi_song_khong_lay_thung_rac():
    h = _hang(_muc(), _en({"1": [{"rec": 9, "so_tep": 1, "tep": ["9/b.pdf"], "tep_mat": 1},
                                 {"rec": 3, "so_tep": 1, "tep": ["3/a.pdf"], "tom_tat_pdf": ["/t/a_TomTatChungCu.pdf"]},
                                 {"rec": 5, "thung_rac": True, "so_tep": 1, "tep": ["5/rac.pdf"]}]}, {"3": [SAO]}))
    assert h["rec"] == [3, 9], "sắp theo số bản ghi, bỏ bản trong thùng rác"
    assert h["tep"] == ["3/a.pdf", "9/b.pdf"] and h["tom_tat_pdf"] == ["/t/a_TomTatChungCu.pdf"] and h["tep_mat"] == 1


def test_mo_endnote_bo_trung_va_co_tran():
    song = [{"rec": r, "tep": ["%d/a.pdf" % r, "chung.pdf"]} for r in range(1, 9)]
    mo = DC.mo_endnote(song)
    assert len(mo["rec"]) == DC.TOI_DA_REC and mo["rec"][0] == 1
    assert len(mo["tep"]) == DC.TOI_DA_TEP and mo["tep"].count("chung.pdf") == 1


@pytest.mark.parametrize("acc,can", [("", True), ("   ", True), ("WOS:000425149500001", False), (None, True)])
def test_can_dien_pmid_chi_khi_accession_number_trong(acc, can):
    b = {"rec": 7, "so_tep": 1}
    if acc is not None:
        b["acc"] = acc            # None = cảm biến cũ không có khoá `acc` ⇒ vẫn coi là việc (không im)
    h = _hang(_muc("pmid:1", doi_phu="10.1000/x"), _en({"10.1000/x": [b]}, {"7": [SAO]}))
    assert h["khop_dinh_danh_phu"] is True
    assert h["can_dien_pmid"] is can


def test_khop_qua_pmid_thi_khong_bao_gio_can_dien():
    h = _hang(_muc("pmid:1", doi_phu="10.1000/x"), _en({"1": [{"rec": 7, "so_tep": 1, "acc": "1"}],
                                                       "10.1000/x": [{"rec": 7, "so_tep": 1, "acc": "1"}]}, {"7": [SAO]}))
    assert h["khop_dinh_danh_phu"] is False and h["can_dien_pmid"] is False


def test_de_tai_chi_tiet_dem_toan_van_va_can_dien_pmid():
    en = _en({"11": [{"rec": 1, "so_tep": 1, "tep": ["1/a.pdf"], "acc": "11"}],
              "12": [{"rec": 2, "so_tep": 0, "tep": [], "acc": "12"}],
              "10.1000/w": [{"rec": 3, "so_tep": 1, "tep": ["3/w.pdf"], "acc": "WOS:1"}],
              "10.1000/e": [{"rec": 4, "so_tep": 0, "tep": [], "acc": ""}],
              "14": [{"rec": 5, "thung_rac": True, "so_tep": 0}]})
    d = DC.phan_loai_de_tai({"ma": "DT", "tltk": ["11", "12", "13", "w", "e", "14"], "bi_danh": {"w": ["10.1000/w"], "e": ["10.1000/e"]},
                             "nguon": "x"}, en, tag_rut_bai=RUT)
    tt = {c["id"]: c["trang_thai"] for c in d["chi_tiet"]}
    assert tt == {"11": "co", "12": "co", "13": "thieu", "w": "co", "e": "co", "14": "thung_rac"}
    assert [c["id"] for c in d["chi_tiet"]] == ["11", "12", "13", "w", "e", "14"], "giữ thứ tự danh mục"
    assert d["co_trong_endnote"] == 4 and d["co_toan_van"] == 2 and d["chi_thung_rac"] == 1 and d["thieu"] == ["13"]
    assert d["khop_dinh_danh_phu"] == ["w", "e"] and d["can_dien_pmid"] == ["e"], "mã WoS giữ nguyên ⇒ không phải việc"
    c11 = next(c for c in d["chi_tiet"] if c["id"] == "11")
    assert c11["rec"] == [1] and c11["tep"] == ["1/a.pdf"]


def test_de_tai_endnote_khong_do_duoc_thi_khong_co_so_toan_van_khong_chi_tiet():
    d = DC.phan_loai_de_tai({"ma": "DT", "tltk": ["11"], "nguon": "x"}, {"do_duoc": False}, tag_rut_bai=RUT)
    assert d["co_toan_van"] is None and d["chi_tiet"] == [] and d["co_trong_endnote"] is None


# ───────────────────────────── ③ dòng lệnh: chỉ ô trống là việc; tệp mất nói ra ─────────────────────────────
def _anh(hang=None, de_tai=None, en=None):
    bang = DC.doi_chieu(hang or {}, de_tai or [], en or _en({}), VT, tag_ap_dung=SAO, tag_rut_bai=RUT)
    return {"phien_ban": DC.PHIEN_BAN, "do_luc": BAY_GIO.isoformat(), "dau_van": "dv", "he_chung_cu": {"do_duoc": True, "ly_do": ""},
            "endnote": {"bat": True, "do_duoc": True, "ly_do": "", "so_ban_ghi": 10, "thu_muc_pdf": GOC},
            "obsidian": {"bat": True, "do_duoc": True, "ly_do": ""}, "bang": bang, "vet": DC.sha16(bang)}


def test_in_bang_ma_wos_noi_mot_lan_khong_chi_lenh_o_trong_thi_chi_lenh():
    a = _anh({"pmid:1": _muc("pmid:1", "10.1000/w"), "pmid:2": _muc("pmid:2", "10.1000/e")},
             en=_en({"10.1000/w": [{"rec": 7, "so_tep": 1, "acc": "WOS:9"}], "10.1000/e": [{"rec": 8, "so_tep": 1, "acc": ""}]},
                    {"7": [SAO], "8": [SAO]}))
    dong: list[str] = []
    DC.in_bang(a, ra=dong.append)
    wos = [d for d in dong if "PMID 1" in d and "qua DOI" in d]
    trong = [d for d in dong if "PMID 2" in d and "qua DOI" in d]
    assert len(wos) == 1 and "không cần làm gì" in wos[0] and DC.LENH_DIEN_PMID not in wos[0]
    assert len(trong) == 1 and "TRỐNG" in trong[0] and DC.LENH_DIEN_PMID in trong[0]


def test_in_bang_anh_chup_cu_khong_co_can_dien_thi_moi_khop_phu_van_la_viec():
    dong: list[str] = []
    DC._in_khop_phu({"khop_dinh_danh_phu": ["PMID 1", "PMID 2"]}, "x", dong.append)
    assert len(dong) == 1 and DC.LENH_DIEN_PMID in dong[0] and "PMID 1, PMID 2" in dong[0]


def test_in_bang_bao_tep_dinh_kem_mat_tren_dia():
    a = _anh({"pmid:1": _muc()}, en=_en({"1": [{"rec": 7, "so_tep": 1, "tep": ["7/a.pdf"], "tep_mat": 1}]}, {"7": [SAO]}))
    dong: list[str] = []
    DC.in_bang(a, ra=dong.append)
    assert any("KHÔNG còn trên đĩa" in d and "PMID 1" in d for d in dong)


def test_van_tay_noi_dung_doi_khi_gan_them_toan_van_hay_tom_tat():
    def vt(**b):
        return DC.van_tay_noi_dung(_anh({"pmid:1": _muc()}, en=_en({"1": [dict({"rec": 7, "so_tep": 1, "tep": ["7/a.pdf"]}, **b)]},
                                                                 {"7": [SAO]})))
    goc = vt()
    assert vt(tep=["7/a.pdf", "7/b.pdf"]) != goc, "gắn thêm toàn văn ⇒ vault phải làm mới"
    assert vt(tom_tat_pdf=["/t/a_TomTatChungCu.pdf"]) != goc, "gắn bản tóm tắt ⇒ vault phải làm mới"
    assert vt() == goc


def test_doc_endnote_kiem_tep_tren_dia_va_ghi_thu_muc_pdf(tmp_path):
    tv = tmp_path / "Lib.enl"
    tv.write_bytes(b"enl")
    pdf = tmp_path / "Lib.Data" / "PDF"
    (pdf / "1").mkdir(parents=True)
    (pdf / "1" / "a.pdf").write_bytes(b"%PDF")

    class SkGia:
        @staticmethod
        def tra_dinh_danh(_tv, _ids, tac_gia=False):  # khớp chữ ký thật (tac_gia opt-in, 05/12/2026)
            return {"11": [{"rec": 1, "so_tep": 2, "tep": ["1/a.pdf", "1/mat.pdf"], "acc": "11"}]}

        @staticmethod
        def _ket_noi(_tv):
            class K:
                def close(self):
                    pass
            return K()

        @staticmethod
        def dem_ban_ghi(_tv):
            return {"trong_thu_vien": 5}

    class GtGia:
        @staticmethod
        def doc_tag(_kn):
            return "", {}

    en = DC.doc_endnote(tv, ["11"], SkGia, GtGia)
    assert en["do_duoc"] and en["thu_muc_pdf"] == str(pdf)
    b = en["ban_ghi"]["11"][0]
    assert b["tep"] == ["1/a.pdf"] and b["tep_mat"] == 1 and b["so_tep"] == 1


def test_chup_dua_thu_muc_pdf_vao_anh_chup_va_khong_bia_khi_vang(tmp_path):
    def chup(en):
        return DC.chup(goc=tmp_path, thu_vien=None, vault=None, bay_gio=BAY_GIO, doc_nguon=lambda: ({}, [], en, VT))
    assert chup(_en({}))["endnote"]["thu_muc_pdf"] == GOC
    en = _en({})
    del en["thu_muc_pdf"]
    assert "thu_muc_pdf" not in chup(en)["endnote"]


# ───────────────────────────── ④ vault: liên kết `file://` ─────────────────────────────
def test_url_tep_tuong_doi_ghep_goc_va_ma_hoa_phan_tram():
    u = DBN.url_tep(GOC, "123/Nguyễn (2024) bài.pdf")
    assert u == "file:///Thu%20vien/My%20EndNote%20Library.Data/PDF/123/Nguy%E1%BB%85n%20%282024%29%20b%C3%A0i.pdf"
    assert " " not in u and "(" not in u and ")" not in u, "liên kết Markdown không gãy vì khoảng trắng/ngoặc"


def test_url_tep_tuyet_doi_giu_nguyen_ke_ca_kieu_windows():
    assert DBN.url_tep(GOC, "/abs/TomTatChungCu/PMID-1_TomTatChungCu.pdf") == "file:///abs/TomTatChungCu/PMID-1_TomTatChungCu.pdf"
    assert DBN.url_tep(None, "C:\\EndNote\\a b.pdf") == "file:///C:/EndNote/a%20b.pdf"


@pytest.mark.parametrize("goc,p", [(GOC, "../ngoai.pdf"), (GOC, "1/../../x.pdf"), (GOC, "1//a.pdf"), (GOC, "C:a.pdf"), (GOC, ""),
                                   (None, "1/a.pdf"), ("tuong/doi", "1/a.pdf"), (GOC, "/abs/../x.pdf")])
def test_url_tep_tu_choi_duong_dan_la_hoac_thieu_goc(goc, p):
    assert DBN.url_tep(goc, p) is None


def _h(**k):
    h = {"endnote": "co", "rec": [6915], "tep": ["9972781639/PMID-10023943.pdf"],
         "tom_tat_pdf": ["/abs/TomTatChungCu/PMID-10023943_TomTatChungCu.pdf"], "tep_mat": 0}
    h.update(k)
    return h


def test_dong_mo_co_toan_van_tom_tat_va_so_ban_ghi():
    d = DBN.dong_mo(_h(), GOC)
    assert d.startswith("**Mở nhanh:** [📄 Toàn văn](file:///Thu%20vien/")
    assert "[🇻🇳 Tóm tắt tiếng Việt (PDF)](file:///abs/TomTatChungCu/PMID-10023943_TomTatChungCu.pdf)" in d
    assert "bản ghi EndNote #6915" in d and "chưa gắn" not in d and "⚠" not in d


def test_dong_mo_nhieu_toan_van_danh_so_va_tep_mat_noi_ra():
    d = DBN.dong_mo(_h(tep=["1/a.pdf", "1/b.pdf"], tom_tat_pdf=[], tep_mat=2), GOC)
    assert "[📄 Toàn văn 1](" in d and "[📄 Toàn văn 2](" in d and "Tóm tắt" not in d
    assert "⚠ 2 tệp đính kèm không còn trên đĩa" in d


def test_dong_mo_chua_gan_toan_van_khac_khong_dung_duoc_lien_ket():
    assert "chưa gắn toàn văn trong EndNote" in DBN.dong_mo(_h(tep=[], tom_tat_pdf=[]), GOC)
    d = DBN.dong_mo(_h(tom_tat_pdf=[]), None)          # có tệp tương đối mà thiếu gốc thư mục PDF
    assert "không dựng được liên kết" in d and "chưa gắn" not in d and "file://" not in d


@pytest.mark.parametrize("hang", [None, {}, {"endnote": "thieu", "rec": [1]}, {"endnote": "co"}, {"endnote": "co", "rec": []},
                                  {"endnote": "khong_do", "rec": [1]}])
def test_dong_mo_khong_in_khi_khong_co_hang_khong_co_trong_endnote_hoac_anh_cu(hang):
    assert DBN.dong_mo(hang, GOC) is None


def test_o_endnote_tltk_moi_trang_thai():
    assert DBN.o_endnote_tltk(None, GOC) == "⚪"
    assert DBN.o_endnote_tltk({"trang_thai": "la"}, GOC) == "⚪"
    assert DBN.o_endnote_tltk({"trang_thai": "thieu"}, GOC) == "**chưa có**"
    assert DBN.o_endnote_tltk({"trang_thai": "thung_rac"}, GOC) == "chỉ trong thùng rác"
    o = DBN.o_endnote_tltk({"trang_thai": "co", "rec": [7482], "tep": ["4553/a.pdf"], "tom_tat_pdf": []}, GOC)
    assert o.startswith("#7482 · [📄 toàn văn](file:///Thu%20vien/") and "chưa có" not in o
    assert DBN.o_endnote_tltk({"trang_thai": "co", "rec": [1], "tep": []}, GOC) == "#1 · **chưa có toàn văn**"
    assert "không dựng được liên kết" in DBN.o_endnote_tltk({"trang_thai": "co", "rec": [1], "tep": ["1/a.pdf"]}, None)


def _anh_de_tai(do_duoc=True, chi_tiet=True):
    en = _en({"11": [{"rec": 1, "so_tep": 1, "tep": ["1/a.pdf"], "acc": "11"}], "10.1000/d": [{"rec": 2, "so_tep": 0, "tep": []}]})
    a = _anh(de_tai=[{"ma": "DT", "tltk": ["11", "10.1000/d", "13"], "nguon": "x"}], en=en)
    a["endnote"]["do_duoc"] = do_duoc
    if not chi_tiet:
        for d in a["bang"]["de_tai"]:
            d.pop("chi_tiet")
    return a


def test_endnote_de_tai_tra_o_theo_pmid_roi_doi_va_dong_tom_tat_khong_gio_do():
    o, dong = DBN.endnote_de_tai(_anh_de_tai(), "DT")
    assert o({"pmid": "11", "doi": "10.9/khac"}).startswith("#1 · [📄 toàn văn](")
    assert o({"pmid": "", "doi": "10.1000/d"}) == "#2 · **chưa có toàn văn**"
    assert o({"pmid": "13", "doi": ""}) == "**chưa có**"
    assert o({"pmid": "99", "doi": ""}) == "⚪", "TLTK không có trong ảnh chụp ⇒ chưa đo, không phải «chưa có»"
    assert "2/3 tài liệu có bản ghi · có toàn văn 1 · chưa có toàn văn 1 · chưa có bản ghi 1" in dong
    assert "2026" not in dong, "không in giờ đo (đổi mỗi lần đo ⇒ ghi chú ghi lại vô ích)"


@pytest.mark.parametrize("a,ma", [(None, "DT"), ("khong_do", "DT"), ("cu", "DT"), ("ok", "KHAC")])
def test_endnote_de_tai_none_khi_khong_do_duoc_anh_cu_hoac_khong_co_de_tai(a, ma):
    anh = {None: None, "khong_do": _anh_de_tai(do_duoc=False), "cu": _anh_de_tai(chi_tiet=False), "ok": _anh_de_tai()}[a]
    assert DBN.endnote_de_tai(anh, ma) is None


# ───────────────────────────── ⑤ đầu–cuối qua lượt dựng vault ─────────────────────────────
def _chu_de(slug, tep, items):
    return X.ChuDe(slug=slug, tep=tep, sha="s" + slug, data={"meta": {"question": "Câu hỏi " + slug, "updated": "2026-11-01"},
                                                            "summary": {}, "items": items})


def _kho():
    return [_chu_de("Tim_20261101", DASH, [{"title": "Mục 1", "pmid": "1", "decision": "apply", "gradeLevel": "mod", "source": "S"},
                                           {"title": "Mục 2", "pmid": "2", "decision": "consider", "gradeLevel": "mod", "source": "S"}])]


def _anh_that():
    en = _en({"1": [{"rec": 6915, "so_tep": 1, "tep": ["99/PMID-1.pdf"], "tom_tat_pdf": ["/abs/PMID-1_TomTatChungCu.pdf"], "acc": "1"}],
              "11": [{"rec": 7482, "so_tep": 1, "tep": ["45/a.pdf"], "acc": "11"}]}, {"6915": [SAO]})
    return _anh({"pmid:1": _muc("pmid:1")}, de_tai=[{"ma": "DT-1", "tltk": ["11", "12"], "nguon": "x"}], en=en)


HUB_1 = "%s/PMID 1.md" % X.THU_MUC_BANG_CHUNG
HUB_2 = "%s/PMID 2.md" % X.THU_MUC_BANG_CHUNG


def test_dung_ban_sao_ho_so_nguon_ap_dung_co_dong_mo_nhanh():
    ra = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=_anh_that())
    van = ra[HUB_1]
    assert "**EndNote:**" in van and "**Mở nhanh:** [📄 Toàn văn](file:///Thu%20vien/My%20EndNote%20Library.Data/PDF/99/PMID-1.pdf)" in van
    assert "[🇻🇳 Tóm tắt tiếng Việt (PDF)](file:///abs/PMID-1_TomTatChungCu.pdf)" in van and "#6915" in van
    assert "Mở nhanh" not in ra[HUB_2], "nguồn không «Áp dụng» không có hàng đối chiếu ⇒ không in"
    assert ra == X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=_anh_that()), "tất định — chạy lại 0 tệp đổi"


def test_dung_ban_sao_khong_anh_chup_thi_khong_co_lien_ket():
    ra = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY)
    assert "Mở nhanh" not in ra[HUB_1] and "file://" not in "".join(ra.values())


def _de_tai():
    return NC.DeTai(ma="DT-1", tieu_de="Đề tài thử", tham_khao=[{"pmid": "11", "doi": ""}, {"pmid": "12", "doi": ""}])


def test_dung_ban_sao_ghi_chu_de_tai_co_cot_endnote_va_lien_ket_toan_van():
    ra = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, de_tai=[_de_tai()], anh_doi_chieu=_anh_that())
    van = ra[NC.duong_ghi_chu("DT-1")]
    assert "| Nguồn | Hồ sơ trong kho chứng cứ | Rút bài | EndNote |" in van
    assert "#7482 · [📄 toàn văn](file:///Thu%20vien/My%20EndNote%20Library.Data/PDF/45/a.pdf)" in van
    assert "**chưa có**" in van and "**EndNote:** 1/2 tài liệu có bản ghi · có toàn văn 1" in van


def test_dung_ban_sao_ghi_chu_de_tai_khong_anh_chup_thi_bang_nhu_cu():
    ra = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, de_tai=[_de_tai()])
    van = ra[NC.duong_ghi_chu("DT-1")]
    assert "| Nguồn | Hồ sơ trong kho chứng cứ | Rút bài |\n" in van and "EndNote" not in van


def test_render_de_tai_khong_tham_so_endnote_giu_nguyen_ban_cu():
    d = _de_tai()

    def tra(_r):
        return {"ten": None, "rut_ma": "", "rut_nhan": "chưa kiểm ở đây", "rut_duong": False, "chu_de": []}
    assert NC.render_de_tai(d, HOM_NAY, tra) == NC.render_de_tai(d, HOM_NAY, tra, None)
    assert NC.dung_lop([d], HOM_NAY, tra) == NC.dung_lop([d], HOM_NAY, tra, endnote_cua=lambda _m: None)


# ───────────────────────────── ⑥ hòm việc: nhắc điền PMID CHỈ khi ô trống ─────────────────────────────
@pytest.fixture
def gq_sach(monkeypatch):
    monkeypatch.setattr(TD, "_GIAC_QUAN_CHET", [])

    def gq(anh):
        return [x for x in TD.giac_quan_doi_chieu_ba_noi(anh=anh, bay_gio=BAY_GIO + dt.timedelta(minutes=5)) if "Accession" in x[2]]
    return gq


def _anh_khop_phu():
    en = _en({"10.1000/w": [{"rec": 7, "so_tep": 1, "tep": ["7/w.pdf"], "acc": "WOS:9"}],
              "10.1000/e": [{"rec": 8, "so_tep": 1, "tep": ["8/e.pdf"], "acc": ""}],
              "10.1000/f": [{"rec": 9, "so_tep": 1, "tep": ["9/f.pdf"], "acc": ""}]}, {"7": [SAO], "8": [SAO]})
    return _anh({"pmid:1": _muc("pmid:1", "10.1000/w"), "pmid:2": _muc("pmid:2", "10.1000/e")},
                de_tai=[{"ma": "DT-1", "tltk": ["f"], "bi_danh": {"f": ["10.1000/f"]}, "nguon": "x"}], en=en)


def test_hom_viec_nhac_dien_pmid_dung_o_trong_ca_nguon_ap_dung_lan_de_tai(gq_sach):
    ra = gq_sach(_anh_khop_phu())
    assert len(ra) == 1 and ra[0][0] == 3 and ra[0][1] == "🛎" and ra[0][3] == "python3 tools/dien_pmid_endnote.py"
    assert "2 bản ghi" in ra[0][2] and "PMID 2" in ra[0][2] and "DT-1: f" in ra[0][2]
    assert "PMID 1" not in ra[0][2], "mã Web of Science giữ nguyên ⇒ không bao giờ là việc"
    assert TD._GIAC_QUAN_CHET == []


def test_hom_viec_chi_ma_wos_hoac_anh_cu_khong_nhac(gq_sach):
    a = _anh_khop_phu()
    a["bang"]["can_dien_pmid"] = []
    a["bang"]["de_tai"][0]["can_dien_pmid"] = []
    assert gq_sach(a) == []
    cu = _anh_khop_phu()
    cu["bang"].pop("can_dien_pmid")
    cu["bang"]["de_tai"][0].pop("can_dien_pmid")
    assert gq_sach(cu) == [], "ảnh chụp cũ chưa có khoá ⇒ im (không nhắc dựa trên dữ liệu không phân biệt được mã WoS)"


def test_hom_viec_endnote_khong_do_duoc_khong_nhac_dien_pmid(gq_sach):
    a = _anh_khop_phu()
    a["endnote"] = {"bat": False, "do_duoc": False, "ly_do": "chưa khai"}
    assert gq_sach(a) == []
