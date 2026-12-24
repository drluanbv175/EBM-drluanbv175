# -*- coding: utf-8 -*-
"""BH206 (24/12/2026): thư viện EndNote đang dùng phải ở NGOÀI thư mục đồng bộ; đám mây chỉ giữ bản dự phòng một chiều."""
import importlib.util
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import canh_dia_onedrive as CD  # noqa: E402
import endnote_suc_khoe as SK  # noqa: E402
import endnote_vi_tri as V  # noqa: E402
import nap_endnote_chu_de as N  # noqa: E402


def _csdl(tep: Path, so: int) -> None:
    kn = sqlite3.connect(tep)
    kn.execute("CREATE TABLE IF NOT EXISTS refs(id INTEGER PRIMARY KEY, trash_state INTEGER DEFAULT 0)")
    kn.execute("CREATE TABLE IF NOT EXISTS file_res(refs_id INTEGER)")
    kn.execute("DELETE FROM refs")
    kn.executemany("INSERT INTO refs(trash_state) VALUES (?)", [(0,)] * so)
    kn.commit()
    kn.close()


def _lui_gio(goc: Path, giay: float = 600) -> None:
    t = time.time() - giay
    for p in goc.rglob("*"):
        if p.is_file():
            os.utime(p, (t, t))


@pytest.fixture
def may(tmp_path, monkeypatch):
    """Máy giả: thư viện nằm trong «OneDrive», cấu hình có nhóm và danh sách loại trừ của bác sĩ."""
    od = tmp_path / "Library" / "CloudStorage" / "OneDrive-Thu" / "EndNote"
    sdb = od / "Thu Vien.Data" / "sdb"
    sdb.mkdir(parents=True)
    (od / "Thu Vien.enl").write_bytes(b"enl")
    _csdl(sdb / "sdb.eni", 20)
    _csdl(sdb / "pdb.eni", 1)
    (sdb / "sdb.951").write_bytes(b"rac giao dich cu")
    pdf = od / "Thu Vien.Data" / "PDF" / "123"
    pdf.mkdir(parents=True)
    (pdf / "bài một.pdf").write_bytes(b"%PDF 1")
    (od / "TomTatChungCu").mkdir()
    _lui_gio(od)
    ch = tmp_path / "cau-hinh.json"
    ch.write_text(json.dumps({"thu_vien": str(od / "Thu Vien.enl"), "ung_dung": "EndNote 2025", "nhom_theo_chu_de": {"a": "Nhóm A"},
                              "bo_qua": [{"pmid": "123", "ly_do": "bác sĩ loại", "ngay": "2026-10-18"}]}, ensure_ascii=False), encoding="utf-8", newline="\n")
    for m in (SK, N, V):
        monkeypatch.setattr(m, "CAU_HINH", ch)
    return tmp_path, od, ch


def _chuyen(may, **kw):
    tam, _od, ch = may
    return V.chuyen(tam / "EndNote-EBM", cau_hinh=ch, sk=SK, dang_chay=kw.get("dang_chay", lambda: False), in_ra=lambda *_: None)


def test_chuyen_giu_du_du_lieu_va_moi_khoa_cau_hinh(may):
    tam, od, ch = may
    kq = _chuyen(may)
    moi = Path(kq["thu_vien"])
    assert moi == tam / "EndNote-EBM" / "Thu Vien.enl" and kq["so_ban_ghi"] == 20
    assert (moi.with_suffix(".Data") / "PDF" / "123" / "bài một.pdf").read_bytes() == b"%PDF 1"
    assert not (moi.with_suffix(".Data") / "sdb" / "sdb.951").exists()          # rác giao dịch không theo sang
    c = json.loads(ch.read_text(encoding="utf-8"))
    assert c["nhom_theo_chu_de"] == {"a": "Nhóm A"} and c["bo_qua"] == [{"pmid": "123", "ly_do": "bác sĩ loại", "ngay": "2026-10-18"}]
    assert c["thu_vien"] == str(moi) and c["kho_tom_tat"] == str(od / "TomTatChungCu")
    # bản cũ không bị xoá: thành bản dự phòng, còn nguyên cả tệp rác cũ
    dp = od / "DU-PHONG"
    assert not (od / "Thu Vien.enl").exists() and (dp / "Thu Vien.Data" / "sdb" / "sdb.951").is_file()
    assert (dp / V.GHI_CHU).is_file() and json.loads((dp / V.BIEN_NHAN).read_text(encoding="utf-8"))["so_ban_ghi"] == 20
    assert Path(kq["cau_hinh_cu"]).is_file() and SK.vi_tri_dong_bo(moi) is None


def test_ban_tom_tat_o_lai_onedrive_sau_khi_chuyen(may):
    import tom_tat_chung_cu_word as W
    _tam, od, _ch = may
    cu = od / "Thu Vien.enl"
    assert W.thu_muc_ra(cu) == od / "TomTatChungCu"
    moi = Path(_chuyen(may)["thu_vien"])
    W._MOD.pop("nec", None)
    W.mod("nec").CAU_HINH = V.CAU_HINH
    try:
        assert W.thu_muc_ra(moi) == od / "TomTatChungCu"
        assert W.thu_muc_ra(_tam / "khac" / "x.enl") == _tam / "khac" / "TomTatChungCu"
    finally:
        W._MOD.pop("nec", None)


@pytest.mark.parametrize("hong, chu", [("mo", "EndNote đang mở"), ("nal", "giao dịch ghi dở"), ("dich", "đích đã có sẵn"),
                                       ("dong_bo", "có thể bị đồng bộ")])
def test_chuyen_tu_choi_khi_chua_an_toan_va_khong_doi_gi(may, hong, chu):
    tam, od, ch = may
    truoc = ch.read_text(encoding="utf-8")
    den, mo = tam / "EndNote-EBM", False
    if hong == "mo":
        mo = True
    elif hong == "nal":
        SK.tep_nhat_ky(od / "Thu Vien.enl").write_bytes(b"x")
    elif hong == "dich":
        den.mkdir()
        (den / "Thu Vien.enl").write_bytes(b"cua nguoi khac")
    else:
        den = tam / "Library" / "CloudStorage" / "OneDrive-Thu" / "Khac"
    with pytest.raises(V.TuChoi, match=chu):
        V.chuyen(den, cau_hinh=ch, sk=SK, dang_chay=lambda: mo, in_ra=lambda *_: None)
    assert ch.read_text(encoding="utf-8") == truoc and (od / "Thu Vien.enl").is_file() and not (od / "DU-PHONG").exists()


def test_thu_vien_doi_giua_luc_chep_thi_khong_doi_cau_hinh(may, monkeypatch):
    _tam, od, ch = may
    truoc, that = ch.read_text(encoding="utf-8"), V._chep

    def chep(a, b):
        that(a, b)
        if a.name == "sdb.eni":
            a.write_bytes(a.read_bytes() + b"doi")
    monkeypatch.setattr(V, "_chep", chep)
    with pytest.raises(V.TuChoi, match="đổi trong lúc chép"):
        _chuyen(may)
    assert ch.read_text(encoding="utf-8") == truoc and (od / "Thu Vien.enl").is_file()


def _them_bai(tv: Path, so: int) -> None:
    _csdl(SK.sdb(tv), so)
    _lui_gio(tv.parent)


def test_du_phong_chi_chep_phan_doi_khong_xoa_va_theo_chu_ky(may):
    _tam, od, ch = may
    tv = Path(_chuyen(may)["thu_vien"])
    assert V.do_du_phong(cau_hinh=ch, sk=SK)["trang_thai"] == "khop"
    pdf = tv.with_suffix(".Data") / "PDF"
    (pdf / "456").mkdir()
    (pdf / "456" / "bai hai.pdf").write_bytes(b"%PDF 2")
    (pdf / "123" / "bài một.pdf").unlink()
    _them_bai(tv, 21)
    assert V.du_phong(cau_hinh=ch, sk=SK, ap_dung=True, neu_can=True)["lam"] is False       # chưa đủ 12 giờ
    sau = time.time() + 13 * 3600
    kho = V.du_phong(cau_hinh=ch, sk=SK, bay_gio=sau)
    assert kho["lam"] is False and kho["se_chep"] >= 2 and not (od / "DU-PHONG" / "Thu Vien.Data" / "PDF" / "456").exists()
    kq = V.du_phong(cau_hinh=ch, sk=SK, ap_dung=True, neu_can=True, bay_gio=sau)
    dp = od / "DU-PHONG" / "Thu Vien.Data"
    assert kq["lam"] and kq["so_ban_ghi"] == 21 and V.so_ban_ghi(od / "DU-PHONG" / "Thu Vien.enl", SK) == 21
    assert (dp / "PDF" / "456" / "bai hai.pdf").is_file() and (dp / "PDF" / "123" / "bài một.pdf").is_file()   # không xoá ở bản dự phòng
    assert V.do_du_phong(cau_hinh=ch, sk=SK)["trang_thai"] == "khop" and not list(tv.parent.glob(".du-phong-tam-*"))


def test_du_phong_dung_khi_endnote_ban_hoac_so_bai_tut(may):
    _tam, od, ch = may
    tv = Path(_chuyen(may)["thu_vien"])
    _them_bai(tv, 25)
    nal = SK.tep_nhat_ky(tv)
    nal.write_bytes(b"x")
    kq = V.du_phong(cau_hinh=ch, sk=SK, ap_dung=True)
    assert kq["lam"] is False and "chưa rảnh" in kq["ly_do"]
    nal.unlink()
    _them_bai(tv, 5)
    with pytest.raises(V.TuChoi, match="tụt từ 20 còn 5"):
        V.du_phong(cau_hinh=ch, sk=SK, ap_dung=True)
    assert V.so_ban_ghi(od / "DU-PHONG" / "Thu Vien.enl", SK) == 20


def test_do_du_phong_qua_han_va_hong_bien_nhan(may):
    _tam, od, ch = may
    assert V.do_du_phong(cau_hinh=ch, sk=SK)["trang_thai"] == "khong_ap_dung"          # còn trong OneDrive: chưa có gì để dự phòng
    tv = Path(_chuyen(may)["thu_vien"])
    _them_bai(tv, 22)
    gio = time.time()
    assert [V.do_du_phong(cau_hinh=ch, sk=SK, bay_gio=gio + g * 3600)["trang_thai"] for g in (1, 13, 49)] == [
        "cho_chu_ky", "toi_ky", "qua_han"]
    (od / "DU-PHONG" / V.BIEN_NHAN).write_text("{", encoding="utf-8")
    assert V.do_du_phong(cau_hinh=ch, sk=SK)["trang_thai"] == "chua_co"


def test_suc_khoe_bao_moi_thu_muc_dong_bo_khong_rieng_icloud(may, monkeypatch):
    _tam, od, _ch = may
    monkeypatch.setattr(SK, "danh_gia_ket_ghi", lambda *a: {"trang_thai": "khong_ket"})
    kq = SK.tinh_trang(od / "Thu Vien.enl")
    assert any("nằm trong OneDrive" in c and "endnote_vi_tri.py chuyen" in c for c in kq["canh_bao"])
    kq = SK.tinh_trang(Path(_chuyen(may)["thu_vien"]))
    assert kq["dong_bo"] is None and not any("nằm trong" in c or "dự phòng" in c for c in kq["canh_bao"])


def test_khai_thu_vien_trong_thu_muc_dong_bo_bi_tu_choi_va_giu_khoa_moi(may):
    _tam, od, ch = may
    with pytest.raises(ValueError, match="nằm trong OneDrive"):
        N.ghi_cau_hinh(str(od / "Thu Vien.enl"), "EndNote 2025", tep=ch)
    assert N.ghi_cau_hinh(str(od / "Thu Vien.enl"), "EndNote 2025", tep=ch, chap_nhan_dong_bo=True)["bo_qua"]
    kq = _chuyen(may)
    c = N.ghi_cau_hinh(kq["thu_vien"], "EndNote 2025", tep=ch)
    assert c["du_phong"] == kq["du_phong"] and c["kho_tom_tat"] and c["nhom_theo_chu_de"]


def test_nhip_nen_phong_du_phong_khi_toi_ky_va_noi_ra_khi_hong(monkeypatch, tmp_path):
    sp = importlib.util.spec_from_file_location("_evt_gia", Path(V.__file__))
    gia = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(gia)
    phong = []
    gia.CAU_HINH = tmp_path / "khong-co.json"
    gia.phong_nen = lambda: phong.append(1) or True
    monkeypatch.setattr(CD, "_nap_cong_cu", lambda ten, tep: gia)
    assert CD._nhip_du_phong_endnote() is False and not phong                          # máy chưa khai thư viện
    gia.CAU_HINH.write_text("{}", encoding="utf-8")
    for tt, mong in (("khop", False), ("cho_chu_ky", False), ("toi_ky", True), ("qua_han", True), ("chua_co", True)):
        gia.do_du_phong = lambda tt=tt: {"trang_thai": tt}
        assert CD._nhip_du_phong_endnote() is mong
    gia.do_du_phong = lambda: (_ for _ in ()).throw(OSError("x"))
    assert "OSError" in CD._nhip_du_phong_endnote()


def test_duoi_pytest_khong_phong_that(tmp_path):
    assert V.phong_nen(tmp_path / "khoa") is False and not (tmp_path / "khoa").exists()
