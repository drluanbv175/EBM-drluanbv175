"""Chốt cho «Mở nhanh» ở MỌI hồ sơ nguồn + cảm biến EndNote đọc một lượt + hòm việc nhắc TLTK đề tài chưa có toàn văn (03/12/2026).

Bác sĩ 03/12/2026: «Làm 1,2 và 3» (1 = mở rộng «Mở nhanh» cho mọi hồ sơ nguồn có toàn văn; 2 = giác quan hòm việc cho tài liệu
tham khảo của đề tài chưa có toàn văn; 3 = gắn cặp bản ghi×tag còn chờ). Đo trước khi làm:
  • vault 2550 hồ sơ nguồn, dòng «Mở nhanh» chỉ ở 311 hồ sơ nhóm «Áp dụng»; 2239 hồ sơ còn lại có 2233 bản ghi EndNote, 2007 có
    toàn văn trên đĩa — phải tự tìm trong EndNote;
  • cảm biến `tra_dinh_danh` chạy MỘT câu SQL cho mỗi định danh trên bảng không có chỉ mục: 5777 định danh mất 57,5 giây (14028
    định danh: 127 giây). Bản đọc một lượt cho kết quả GIỐNG HỆT trên thư viện thật (14028 định danh) trong 0,06 giây;
  • đề tài C1a có 14/57 tài liệu tham khảo trong EndNote chưa có toàn văn, hòm việc không dòng nào nói ra.
Các phép thử dưới đây giữ: luật khớp của cảm biến y hệt câu SQL cũ (chuẩn hoá do SQLite làm, không do Python); lối mở chỉ cho bản
ghi còn sống, khớp PMID rồi DOI phụ, không lặp nguồn Áp dụng; ảnh chụp cũ chưa có khoá ⇒ không in, không đoán; hòm việc chỉ đếm tệp
toàn văn (PDF tóm tắt không tính). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import re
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


SK = _nap("_sk_mn", "endnote_suc_khoe.py")
DC = _nap("_dc_mn", "doi_chieu_ba_noi.py")
DBN = _nap("_dbn_mn", "obsidian_dong_bo.py")
X = _nap("_x_mn", "xuat_obsidian.py")
GT = _nap("_gt_mn", "gan_tag_endnote.py")
TD = _nap("_td_mn", "tu_de_xuat_viec.py")
SAO, RUT = GT.TAG_AP_DUNG, GT.TAG_RUT_BAI
HOM_NAY = dt.date(2026, 12, 3)
BAY_GIO = dt.datetime(2026, 12, 3, 12, 0, 0, tzinfo=dt.timezone(dt.timedelta(hours=7)))
DASH = "WebDashboard_Tim_20261101.html"
GOC = "/Thu vien/My EndNote Library.Data/PDF"          # gốc tuyệt đối GIẢ (hàm thuần không đọc đĩa)


# ───────────────────────────── ① cảm biến đọc một lượt = câu SQL cũ từng định danh ─────────────────────────────
def _tra_cu(thu_vien: Path, dinh_danh: list[str]) -> dict:
    """BẢN CŨ (trước 03/12/2026) của `tra_dinh_danh`, chép nguyên văn làm phép so: mỗi định danh một câu SQL."""
    kn = SK._ket_noi(thu_vien)
    ra: dict = {}
    try:
        for dd in dinh_danh:
            dd = (dd or "").strip()
            if not dd:
                continue
            if re.fullmatch(r"\d{1,9}", dd):
                dong = kn.execute("SELECT id, title, year, trash_state, accession_number FROM refs WHERE trim(accession_number) = ? "
                                  "OR replace(lower(trim(accession_number)), ' ', '') = ?", (dd, "pmid:" + dd))
            else:
                dong = kn.execute("SELECT id, title, year, trash_state, accession_number FROM refs "
                                  "WHERE lower(trim(electronic_resource_number)) IN (?, ?)",
                                  (SK._chuan_doi(dd), "https://doi.org/" + SK._chuan_doi(dd)))
            ra[dd] = []
            for i, t, y, tr, acc in dong.fetchall():
                tep = [str(p) for (p,) in kn.execute("SELECT file_path FROM file_res WHERE refs_id = ? ORDER BY file_pos, rowid",
                                                     (i,)).fetchall()]
                ra[dd].append({"rec": i, "tieu_de": (t or "")[:200], "nam": y or "", "thung_rac": bool(tr), "so_tep": len(tep),
                               "tep": tep, "acc": str(acc or "").strip()[:80]})
    finally:
        kn.close()
    return ra


# Hàng cố ý KHÓ: khoảng trắng hai đầu (SQLite `trim` chỉ bỏ dấu cách, KHÔNG bỏ tab), «PMID: n» / «pmid:n» / «PMID n», NULL,
# DOI hoa + tiền tố https, DOI có chữ hoa NGOÀI ASCII (SQLite `lower` chỉ hạ ASCII), hai bản ghi cùng DOI hai dạng, thùng rác,
# tệp chèn ngược thứ tự `file_pos`, mã WoS.
HANG_KHO = [
    (1, 0, "A", "2024", "111", "10.1000/A"),
    (2, 0, "B", "2023", "  111  ", ""),
    (3, 1, "C", "2022", "PMID: 111", None),
    (4, 0, "D", "2021", "pmid:222", "HTTPS://DOI.ORG/10.1000/a"),
    (5, 0, "E", "2020", "\t333", " 10.1000/b "),
    (6, 0, "F", "2019", "PMID 444", "10.1000/É"),
    (7, 0, "G", "2018", None, "https://doi.org/10.1000/b"),
    (8, 0, "H", "2017", "WOS:000555", "10.1000/c"),
    (9, 0, "I", "2016", "PmId : 666", "10.1000/d"),
]
TEP_KHO = [(1, "1/b.pdf", 1, 2), (1, "1/a.pdf", 1, 0), (1, "/abs/TomTatChungCu/PMID-111_TomTatChungCu.pdf", 2, 1), (4, "4/x.pdf", 1, 0)]
DINH_DANH_KHO = ["111", " 111 ", "222", "333", "444", "666", "10.1000/a", "https://doi.org/10.1000/A", "10.1000/b", "10.1000/é",
                 "10.1000/É", "10.1000/c", "WOS:000555", "", "   ", "999", "10.9/khong-co", "111"]


@pytest.fixture
def thu_vien_kho(tmp_path):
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
    kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?)", HANG_KHO)
    kn.executemany("INSERT INTO file_res VALUES (?,?,?,?)", TEP_KHO)
    kn.commit()
    kn.close()
    return tv


def test_cam_bien_mot_luot_giong_het_cau_sql_cu_tren_hang_kho(thu_vien_kho):
    assert SK.tra_dinh_danh(thu_vien_kho, DINH_DANH_KHO) == _tra_cu(thu_vien_kho, DINH_DANH_KHO)


def test_cam_bien_mot_luot_giong_het_cau_sql_cu_tren_moi_acc_va_doi_cua_thu_vien(thu_vien_kho):
    # mọi giá trị Accession Number / DOI thật của thư viện (thô, chưa chuẩn hoá) làm định danh — bắt mọi lệch chuẩn hoá
    ds = [str(v) for h in HANG_KHO for v in (h[4], h[5]) if v is not None]
    assert SK.tra_dinh_danh(thu_vien_kho, ds) == _tra_cu(thu_vien_kho, ds)


def test_cam_bien_mot_luot_luat_khop_cu_the(thu_vien_kho):
    kq = SK.tra_dinh_danh(thu_vien_kho, DINH_DANH_KHO)
    assert [b["rec"] for b in kq["111"]] == [1, 2, 3], "số trần + khoảng trắng + «PMID: n»; thứ tự theo id"
    assert kq["111"][0]["tep"] == ["1/a.pdf", "/abs/TomTatChungCu/PMID-111_TomTatChungCu.pdf", "1/b.pdf"], "theo file_pos"
    assert kq["111"][2]["thung_rac"] is True
    assert [b["rec"] for b in kq["222"]] == [4]
    assert kq["333"] == [], "SQLite trim không bỏ tab — giữ đúng luật cũ, không «sửa» bằng strip() của Python"
    assert kq["444"] == [], "«PMID 444» bỏ dấu cách thành «pmid444» — không có dấu hai chấm, không khớp (như bản cũ)"
    assert [b["rec"] for b in kq["666"]] == [9], "«PmId : 666» hạ chữ + bỏ dấu cách thành «pmid:666» — khớp (như bản cũ)"
    assert [b["rec"] for b in kq["10.1000/a"]] == [1, 4] and kq["https://doi.org/10.1000/A"] == kq["10.1000/a"]
    assert [b["rec"] for b in kq["10.1000/b"]] == [5, 7]
    assert kq["10.1000/é"] == [] and kq["10.1000/É"] == [], "SQLite lower chỉ hạ ASCII — «É» không khớp «é» (như bản cũ)"
    assert kq["999"] == [] and "" not in kq and "WOS:000555" in kq and kq["WOS:000555"] == []


def test_cam_bien_mot_luot_dong_ket_noi_va_mo_che_do_chi_doc(thu_vien_kho, monkeypatch):
    mo: list = []
    goc = SK._ket_noi

    def ket_noi(tv):
        kn = goc(tv)
        mo.append(kn)
        return kn
    monkeypatch.setattr(SK, "_ket_noi", ket_noi)
    SK.tra_dinh_danh(thu_vien_kho, ["111"])
    assert len(mo) == 1
    with pytest.raises(sqlite3.ProgrammingError):
        mo[0].execute("SELECT 1")          # đã đóng
    kn = goc(thu_vien_kho)
    try:
        with pytest.raises(sqlite3.OperationalError):
            kn.execute("INSERT INTO refs (id) VALUES (99)")   # mode=ro
    finally:
        kn.close()


# ───────────────────────────── ② lối mở cho hồ sơ NGOÀI Áp dụng ─────────────────────────────
def _en(ban_ghi_theo_id, do_duoc=True):
    return {"bat": True, "do_duoc": do_duoc, "ly_do": "", "ban_ghi": ban_ghi_theo_id, "tag": {}, "so_ban_ghi": 10, "thu_muc_pdf": GOC}


def test_mo_nhanh_ngoai_ap_dung_khop_pmid_roi_doi_phu_khong_lap_ban_ghi():
    en = _en({"1": [{"rec": 5, "tep": ["5/a.pdf"]}], "10.1/x": [{"rec": 5, "tep": ["5/a.pdf"]}, {"rec": 6, "tom_tat_pdf": ["/t/T.pdf"]}]})
    kq = DC.mo_nhanh_ngoai_ap_dung({"pmid:1": "10.1/x"}, {}, en)
    assert kq == {"pmid:1": {"rec": [5, 6], "tep": ["5/a.pdf"], "tom_tat_pdf": ["/t/T.pdf"]}}, "khoá rỗng bị bỏ, bản ghi 5 một lần"


def test_mo_nhanh_ngoai_ap_dung_ban_ghi_thay_qua_ca_pmid_lan_doi_chi_dem_tep_mat_mot_lan():
    b = {"rec": 5, "tep": ["5/a.pdf"], "tep_mat": 1}
    kq = DC.mo_nhanh_ngoai_ap_dung({"pmid:1": "10.1/x"}, {}, _en({"1": [b], "10.1/x": [dict(b)]}))
    assert kq == {"pmid:1": {"rec": [5], "tep": ["5/a.pdf"], "tep_mat": 1}}


def test_chup_that_do_moi_ho_so_nguon_dong_thi_hanh():
    # khớp DÒNG THI HÀNH của `chup` (không khớp bình luận): lượt đo thật phải đưa MỌI hồ sơ nguồn vào phép tra và vào bảng
    dong = [d.strip() for d in __import__("inspect").getsource(DC.chup).splitlines()]
    assert "nguon = nguon_moi_ho_so(ds) if ds else {}" in dong
    # 05/12/2026: dòng thi hành thêm `rw=rw` (rút bài TLTK chỉ DOI) — vẫn ghim NGUYÊN dòng, `nguon_khac=nguon` giữ nguyên
    assert ("bang = doi_chieu(ap_dung, de_tai, endnote, vt, tag_ap_dung=gt.TAG_AP_DUNG, tag_rut_bai=gt.TAG_RUT_BAI, "
            "nguon_khac=nguon, rw=rw)") in dong


def test_mo_nhanh_ngoai_ap_dung_bo_nguon_ap_dung_thung_rac_va_chua_co():
    en = _en({"1": [{"rec": 5, "tep": ["5/a.pdf"]}], "2": [{"rec": 7, "thung_rac": True, "tep": ["7/a.pdf"]}],
              "10.1/y": [{"rec": 8, "tep_mat": 2}]})
    kq = DC.mo_nhanh_ngoai_ap_dung({"pmid:1": "", "pmid:2": "", "pmid:3": "", "doi:10.1/y": ""}, {"pmid:1": {}}, en)
    assert kq == {"doi:10.1/y": {"rec": [8], "tep_mat": 2}}, "Áp dụng đã có lối mở riêng; thùng rác/không có bản ghi ⇒ không khoá"


def test_mo_nhanh_ngoai_ap_dung_endnote_khong_do_duoc_thi_rong():
    assert DC.mo_nhanh_ngoai_ap_dung({"pmid:1": ""}, {}, _en({"1": [{"rec": 5}]}, do_duoc=False)) == {}


def test_nguon_moi_ho_so_chi_khoa_pmid_doi_va_doi_phu_cua_khoa_pmid():
    ds = {"pmid:1": {"doi": " 10.1/x "}, "pmid:2": {"doi": ""}, "doi:10.1/z": {"doi": "10.1/z"}, "nct:NCT1": {},
          "pmid:": {}, "pmid:3": ["lạ"]}
    assert DC.nguon_moi_ho_so(ds) == {"pmid:1": "10.1/x", "pmid:2": "", "doi:10.1/z": "", "pmid:3": ""}


def test_ids_can_tra_gom_moi_ho_so_va_doi_phu():
    ids = DC.ids_can_tra({"pmid:1": {"doi_phu": ""}}, [], {"pmid:2": "10.1/x", "doi:10.1/z": "", "pmid:1": ""})
    assert ids == ["1", "10.1/x", "10.1/z", "2"]
    assert DC.ids_can_tra({"pmid:1": {}}, []) == ["1"], "không có nguon_khac ⇒ như cũ"


def test_doi_chieu_chi_them_mo_nhanh_khi_co_nguon_khac():
    vt = {"bat": True, "do_duoc": True, "nguon": set()}
    en = _en({"9": [{"rec": 9, "tep": ["9/a.pdf"]}]})
    cu = DC.doi_chieu({}, [], en, vt, tag_ap_dung=SAO, tag_rut_bai=RUT)
    assert "mo_nhanh" not in cu, "bên gọi cũ (không truyền) ⇒ bảng y như trước"
    moi = DC.doi_chieu({}, [], en, vt, tag_ap_dung=SAO, tag_rut_bai=RUT, nguon_khac={"pmid:9": ""})
    assert moi["mo_nhanh"] == {"pmid:9": {"rec": [9], "tep": ["9/a.pdf"]}}


def test_chup_doc_nguon_nam_phan_tu_dua_mo_nhanh_vao_anh_va_vet(tmp_path):
    vt = {"bat": True, "do_duoc": True, "nguon": set()}
    en = _en({"9": [{"rec": 9, "tep": ["9/a.pdf"]}]})
    a5 = DC.chup(goc=tmp_path, thu_vien=None, bay_gio=BAY_GIO, doc_nguon=lambda: ({}, [], en, vt, {"pmid:9": ""}))
    a4 = DC.chup(goc=tmp_path, thu_vien=None, bay_gio=BAY_GIO, doc_nguon=lambda: ({}, [], en, vt))
    assert a5["bang"]["mo_nhanh"] == {"pmid:9": {"rec": [9], "tep": ["9/a.pdf"]}} and "mo_nhanh" not in a4["bang"]
    assert a5["vet"] != a4["vet"], "lối mở là nội dung — đổi ⇒ ảnh chụp được ghi lại"


def _anh(mo_nhanh=None):
    bang = {"tong": 0, "dem": {}, "hang": [], "de_tai": []}
    if mo_nhanh is not None:
        bang["mo_nhanh"] = mo_nhanh
    return {"phien_ban": DC.PHIEN_BAN, "do_luc": BAY_GIO.isoformat(), "dau_van": "dv", "he_chung_cu": {"do_duoc": True, "ly_do": ""},
            "endnote": {"bat": True, "do_duoc": True, "ly_do": "", "so_ban_ghi": 10, "thu_muc_pdf": GOC},
            "obsidian": {"bat": True, "do_duoc": True, "ly_do": ""}, "bang": bang, "vet": DC.sha16(bang)}


def test_van_tay_noi_dung_doi_khi_lo_mo_doi_khong_doi_theo_gio_do():
    a, b = _anh({"pmid:2": {"rec": [3]}}), _anh({"pmid:2": {"rec": [3], "tep": ["3/a.pdf"]}})
    assert DC.van_tay_noi_dung(a) != DC.van_tay_noi_dung(b), "gắn PDF cho hồ sơ ngoài Áp dụng ⇒ vault phải làm mới"
    c = dict(a, do_luc="2026-12-04T01:00:00+07:00")
    assert DC.van_tay_noi_dung(c) == DC.van_tay_noi_dung(a)


# ───────────────────────────── ③ vault: dòng «Mở nhanh» cho mọi hồ sơ có bản ghi ─────────────────────────────
def _tra_hub(bang):
    return lambda khoa: bang.get(khoa)


def test_mo_nhanh_theo_hub_uu_tien_khoa_pmid_va_them_endnote_co():
    a = _anh({"doi:10.1/x": {"rec": [1]}, "pmid:7": {"rec": [2], "tep": ["2/a.pdf"]}, "pmid:8": {"rec": [3]}, "pmid:9": "hỏng"})
    kq = DBN.mo_nhanh_theo_hub(a, _tra_hub({"doi:10.1/x": "H", "pmid:7": "H", "pmid:8": None, "pmid:9": "K"}))
    assert kq == {"H": {"rec": [2], "tep": ["2/a.pdf"], "endnote": "co"}}, "PMID thắng DOI; không có hồ sơ / mục hỏng ⇒ bỏ"


@pytest.mark.parametrize("a", [None, {}, _anh(), {"bang": "lạ"}, {"bang": {"mo_nhanh": ["lạ"]}}])
def test_mo_nhanh_theo_hub_anh_cu_hoac_hong_thi_rong(a):
    assert DBN.mo_nhanh_theo_hub(a, lambda k: "H") == {}


def _chu_de(slug, tep, items):
    return X.ChuDe(slug=slug, tep=tep, sha="s" + slug, data={"meta": {"question": "Câu hỏi " + slug, "updated": "2026-11-01"},
                                                            "summary": {}, "items": items})


def _kho():
    return [_chu_de("Tim_20261101", DASH, [{"title": "Mục 1", "pmid": "1", "decision": "apply", "gradeLevel": "mod", "source": "S"},
                                           {"title": "Mục 2", "pmid": "2", "decision": "consider", "gradeLevel": "mod", "source": "S"},
                                           {"title": "Mục 3", "doi": "10.1000/z", "decision": "consider", "gradeLevel": "low", "source": "S"}])]


HUB_1 = "%s/PMID 1.md" % X.THU_MUC_BANG_CHUNG
HUB_2 = "%s/PMID 2.md" % X.THU_MUC_BANG_CHUNG


def _anh_vault(mo_nhanh=None, hang_ap_dung=True):
    a = _anh(mo_nhanh)
    if hang_ap_dung:
        a["bang"]["hang"] = [{"id": "PMID 1", "khoa": "pmid:1", "chu_de": [DASH], "tieu_de": "Mục 1", "dat_sao": True,
                              "endnote": "co", "so_ban_ghi": 1, "toan_van": True, "sao": "co", "rut_bai": False, "obsidian": "co",
                              "trang_thai": "dong_bo", "rec": [11], "tep": ["11/ap.pdf"], "tom_tat_pdf": [], "tep_mat": 0}]
    return a


def test_dung_ban_sao_ho_so_ngoai_ap_dung_co_dong_mo_nhanh():
    a = _anh_vault({"pmid:2": {"rec": [22], "tep": ["22/b.pdf"], "tom_tat_pdf": ["/t/PMID-2_TomTatChungCu.pdf"]},
                    "pmid:1": {"rec": [99], "tep": ["99/khong-dung.pdf"]}})
    ra = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=a)
    van2 = ra[HUB_2]
    assert "**Mở nhanh:** [📄 Toàn văn](file:///Thu%20vien/My%20EndNote%20Library.Data/PDF/22/b.pdf)" in van2
    assert "[🇻🇳 Tóm tắt tiếng Việt (PDF)](file:///t/PMID-2_TomTatChungCu.pdf)" in van2 and "#22" in van2
    assert "dong_bo_endnote" not in van2 and "**EndNote:**" not in van2, "ngoài Áp dụng: không thuộc tính/dòng trạng thái đồng bộ"
    van1 = ra[HUB_1]
    assert "11/ap.pdf" in van1 and "khong-dung" not in van1, "nguồn Áp dụng dùng hàng đối chiếu của nó, không dùng mo_nhanh"
    assert ra == X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=a), "tất định — chạy lại 0 tệp đổi"


def test_dung_ban_sao_ho_so_doi_va_ban_ghi_chua_co_toan_van():
    a = _anh_vault({"doi:10.1000/z": {"rec": [33]}})
    ra = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=a)
    ten = [k for k in ra if k.startswith(X.THU_MUC_BANG_CHUNG + "/DOI 10.1000_z")]
    assert len(ten) == 1
    assert "**Mở nhanh:** chưa gắn toàn văn trong EndNote · bản ghi EndNote #33" in ra[ten[0]]
    assert "Mở nhanh" not in ra[HUB_2], "không có bản ghi EndNote ⇒ không in (không phải «thiếu»)"


def test_dung_ban_sao_ap_dung_chua_co_hang_thi_dung_lo_mo_cua_anh_chup():
    a = _anh_vault({"pmid:1": {"rec": [12], "tep": ["12/a.pdf"]}}, hang_ap_dung=False)
    van1 = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=a)[HUB_1]
    assert "12/a.pdf" in van1 and "dong_bo_endnote" in van1


def test_dung_ban_sao_anh_cu_chua_co_mo_nhanh_thi_ho_so_ngoai_ap_dung_nhu_cu():
    ra = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=_anh_vault(None))
    assert "Mở nhanh" not in ra[HUB_2] and "Mở nhanh" in ra[HUB_1]


def test_render_hub_lop_dong_bo_tat_thi_khong_in_mo_nhanh():
    hub = X.gom_hub(_kho(), X.NguonRut(), X.chuoi_phien_ban(_kho()))
    k = [k for k in hub if hub[k].pmid == "2"][0]
    mo = {"rec": [22], "tep": ["22/b.pdf"], "endnote": "co"}
    assert "Mở nhanh" in X.render_hub(hub[k], co_dong_bo=True, goc_pdf=GOC, mo_nhanh=mo)
    assert "Mở nhanh" not in X.render_hub(hub[k], co_dong_bo=False, goc_pdf=GOC, mo_nhanh=mo)
    assert X.render_hub(hub[k]) == X.render_hub(hub[k], mo_nhanh=None), "không truyền ⇒ y như cũ"


# ───────────────────────────── ④ hòm việc: TLTK đề tài có trong EndNote mà chưa có toàn văn ─────────────────────────────
@pytest.fixture
def gq(monkeypatch):
    monkeypatch.setattr(TD, "_GIAC_QUAN_CHET", [])

    def chay(anh):
        return [x for x in TD.giac_quan_doi_chieu_ba_noi(anh=anh, bay_gio=BAY_GIO + dt.timedelta(minutes=5)) if "toàn văn" in x[2]]
    return chay


def _anh_de_tai(chi_tiet, co=3):
    a = _anh()
    a["bang"]["de_tai"] = [{"ma": "DT-1", "so_tltk": 4, "co_trong_endnote": co, "chi_tiet": chi_tiet, "thieu": [], "rut_bai": []}]
    return a


def _ct(i, tt="co", tep=(), tom=()):
    return {"id": i, "trang_thai": tt, "rec": [1] if tt == "co" else [], "tep": list(tep), "tom_tat_pdf": list(tom), "tep_mat": 0}


def test_hom_viec_nhac_tltk_de_tai_chua_co_toan_van_chi_dem_tep_toan_van(gq):
    a = _anh_de_tai([_ct("11", tep=["1/a.pdf"]), _ct("12", tom=["/t/PMID-12_TomTatChungCu.pdf"]), _ct("10.1/x"),
                     _ct("13", tt="thieu"), _ct("14", tt="thung_rac")])
    ra = gq(a)
    assert len(ra) == 1 and ra[0][0] == 3 and ra[0][1] == "🛎"
    assert "Đề tài DT-1: 2/3 tài liệu tham khảo có trong EndNote nhưng CHƯA có toàn văn" in ra[0][2]
    assert "12" in ra[0][2] and "10.1/x" in ra[0][2] and "11" not in ra[0][2].split("(")[1]
    assert ra[0][3] == "python3 tools/gom_toan_van_dashboard.py --pmid 12 --unpaywall", "lệnh chỉ mang PMID"
    assert TD._GIAC_QUAN_CHET == []


def test_hom_viec_tltk_chi_doi_thi_lenh_xem_doi_chieu(gq):
    ra = gq(_anh_de_tai([_ct("10.1/x"), _ct("10.1/y")], co=2))
    assert len(ra) == 1 and ra[0][3] == "python3 tools/doi_chieu_ba_noi.py"


def test_hom_viec_du_toan_van_anh_cu_hoac_endnote_khong_do_thi_im(gq):
    assert gq(_anh_de_tai([_ct("11", tep=["1/a.pdf"])], co=1)) == []
    cu = _anh_de_tai([_ct("12")])
    cu["bang"]["de_tai"][0].pop("chi_tiet")
    assert gq(cu) == [], "ảnh chụp cũ chưa có chi_tiet ⇒ im, không đoán"
    assert TD._GIAC_QUAN_CHET == [], "im vì không có dữ kiện — KHÔNG phải vì giác quan chết (mất luôn các dòng khác)"
    hong = _anh_de_tai([_ct("12")])
    hong["bang"]["de_tai"][0]["chi_tiet"] = 5
    assert gq(hong) == [] and TD._GIAC_QUAN_CHET == [], "chi_tiet hỏng kiểu ⇒ bỏ qua đề tài đó, giác quan không chết"
    tat = _anh_de_tai([_ct("12")])
    tat["endnote"] = {"bat": False, "do_duoc": False, "ly_do": "chưa khai"}
    assert gq(tat) == []
