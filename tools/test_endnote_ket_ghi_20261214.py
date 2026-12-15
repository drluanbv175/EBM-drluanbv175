# -*- coding: utf-8 -*-
"""Giác quan «phiên EndNote KẸT GHI» nhớ qua các lượt (14/12/2026).

Sự cố lần hai trong hai ngày: bản ghi cuối được lưu lúc 13:33:21 ngày 14/12; bước ⑧ của bộ năm lúc 19:01 nhập hụt 2/2 bài và 24
lần ghi Abstract «đọc lại không khớp». Suốt ~6 giờ không giác quan nào báo — `nguyen_tac_ket_noi.py kiem --chay` 312 chốt xanh,
`endnote_suc_khoe` không cảnh báo, hòm việc im. Phát hiện chỉ sống trong lượt ghi rồi mất (trái KN-06, KN-04); thông điệp
NHẬP HỤT còn dẫn bằng lời khuyên «đóng cửa sổ phụ» đã bị bác bỏ ngày 13/12 (trái KN-09).

Các chốt dưới đây khoá:
  ① mô-đun `tools/endnote_ket_ghi.py`: ghi nhận · phân loại bốn trạng thái theo PHIÊN EndNote · xác nhận hết kẹt · đặt lại tay
    có lý do · không chạm tệp thật dưới pytest;
  ② điểm ghi của `nap_endnote_chu_de.EndNoteMac` ghi nhận dấu hiệu (gắn tệp hỏng, cả lô ghi trường không khớp) và xác nhận khi
    ghi được — một bản lệch lẻ KHÔNG phải kẹt;
  ③ cửa ghi `khoa_ghi_endnote.cho_phep_ghi` chặn khi CÙNG phiên còn kẹt; `ghi_truong` trả lý do cho từng bản ghi, không gửi lệnh;
  ④ giác quan: `endnote_suc_khoe` khoá `ket_ghi` (hỏng ⇒ «không đo được», không bao giờ «không kẹt») và hòm việc 🔴 ưu tiên 0;
  ⑤ thông điệp: nhập hụt cả lô nói KẸT GHI + cách chữa đã đo TRƯỚC; cuối lượt in một dòng 🔴;
  ⑥ (bổ sung tối 14/12) CHỈ backend THẬT được ghi/xoá cờ: chốt BH165 chạy ngoài pytest với EndNote giả «nhập im lặng» đã ghi
    «KẸT GHI» vào tệp thật lúc 20:05/20:29 (`audit/nhat-ky/2026-12-14-endnote-ket-ghi-bao-nham-tu-chot-hoi-quy.md`, BH189).
    Các test ②/② bis dùng EndNote giả để kiểm LOGIC phát hiện nên khai rõ `coi_la_that` (thay cửa `la_backend_that`).

Ngoại tuyến; tiến trình EndNote giả lập bằng `phien=`; mọi tệp trong tmp_path; không chạm EndNote thật.
"""
from __future__ import annotations

import importlib.util
import json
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


EKG = _nap("_ekg_t1214", "endnote_ket_ghi.py")
N = _nap("_nec_ket_ghi_t1214", "nap_endnote_chu_de.py")
KG = _nap("_kge_ket_ghi_t1214", "khoa_ghi_endnote.py")
SK = _nap("_sk_ket_ghi_t1214", "endnote_suc_khoe.py")
TD = _nap("_tdxv_ket_ghi_t1214", "tu_de_xuat_viec.py")

PHIEN = {"dang_chay": True, "pid": 23633, "khoi_dong_epoch": 1797199124.0}  # đo thật 14/12: EndNote mở 04:58
PHAT_HIEN = 1797199124.0 + 14 * 3600  # 18:58


@pytest.fixture()
def tep(tmp_path, monkeypatch):
    p = tmp_path / "ket-ghi.json"
    monkeypatch.setenv("EBM_ENDNOTE_KET_GHI_TEP", str(p))
    return p


# ── ① mô-đun: ghi nhận · phân loại theo phiên · hết kẹt · đặt lại ─────────────────────────────────────────────────────────

def test_ghi_nhan_roi_cung_phien_la_ket_ghi(tep):
    assert EKG.ghi_ket_ghi("nhap", "nhập 2 trích dẫn, 0 bài vào", ["PMID 41874506"], lenh="python3 x --ap-dung",
                           bay_gio=PHAT_HIEN, phien=PHIEN)
    kq = EKG.danh_gia(phien=PHIEN, bay_gio=PHAT_HIEN + 3 * 3600)
    assert kq["trang_thai"] == "ket_ghi"
    assert kq["so_gio"] == 3.0
    assert "⌘Q" in kq["mo_ta"] and "nhập 2 trích dẫn" in kq["mo_ta"]
    assert kq["lenh"] == "python3 x --ap-dung"


def test_cung_phien_giu_gio_phat_hien_dau_tien_va_dem_so_lan(tep):
    EKG.ghi_ket_ghi("nhap", "lần 1", bay_gio=PHAT_HIEN, phien=PHIEN)
    EKG.ghi_ket_ghi("ghi_truong:Abstract", "lần 2", bay_gio=PHAT_HIEN + 600, phien=PHIEN)
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["phat_hien_epoch"] == PHAT_HIEN and d["so_lan"] == 2 and d["chi_tiet"] == "lần 2"


def test_phien_moi_bat_dau_lai_dem(tep):
    EKG.ghi_ket_ghi("nhap", "phiên cũ", bay_gio=PHAT_HIEN, phien=PHIEN)
    moi = {"dang_chay": True, "pid": 30001, "khoi_dong_epoch": PHAT_HIEN + 60}
    EKG.ghi_ket_ghi("nhap", "phiên mới", bay_gio=PHAT_HIEN + 120, phien=moi)
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["so_lan"] == 1 and d["phat_hien_epoch"] == PHAT_HIEN + 120 and d["endnote_pid"] == 30001


@pytest.mark.parametrize("phien_sau", [
    {"dang_chay": False},
    {"dang_chay": True, "pid": 30001, "khoi_dong_epoch": PHAT_HIEN + 60},
    {"dang_chay": True, "pid": 23633, "khoi_dong_epoch": PHAT_HIEN + 60},  # pid trùng nhưng khởi động lại
])
def test_endnote_da_thoat_hay_khoi_dong_lai_khong_con_ket(tep, phien_sau):
    EKG.ghi_ket_ghi("nhap", "x", bay_gio=PHAT_HIEN, phien=PHIEN)
    assert EKG.danh_gia(phien=phien_sau)["trang_thai"] == "da_khoi_dong_lai"


def test_tep_hong_khong_bao_gio_la_khong_ket(tep):
    tep.write_text("{hỏng", encoding="utf-8")
    assert EKG.danh_gia(phien=PHIEN)["trang_thai"] == "khong_do_duoc"
    tep.write_text(json.dumps({"schema": "khac", "ket_ghi": True}), encoding="utf-8")
    assert EKG.danh_gia(phien=PHIEN)["trang_thai"] == "khong_do_duoc"


def test_khong_do_duoc_tien_trinh(tep, monkeypatch):
    EKG.ghi_ket_ghi("nhap", "x", bay_gio=PHAT_HIEN, phien=PHIEN)
    monkeypatch.setattr(EKG, "phien_endnote", lambda *a, **k: None)
    assert EKG.danh_gia()["trang_thai"] == "khong_do_duoc"


def test_pid_khong_do_duoc_luc_phat_hien_so_theo_gio_khoi_dong(tep):
    EKG.ghi_ket_ghi("nhap", "x", bay_gio=PHAT_HIEN, phien={"dang_chay": True})  # không có pid
    assert EKG.danh_gia(phien=PHIEN)["trang_thai"] == "ket_ghi"  # EndNote mở TRƯỚC lúc phát hiện
    sau = {"dang_chay": True, "pid": 1, "khoi_dong_epoch": PHAT_HIEN + 5}
    assert EKG.danh_gia(phien=sau)["trang_thai"] == "da_khoi_dong_lai"


def test_ghi_duoc_thi_het_ket_va_chi_ghi_tep_khi_dang_ket(tep):
    assert EKG.xac_nhan_ghi_duoc("gan_tep") is False and not tep.exists()  # chưa kẹt ⇒ không ghi tệp
    EKG.ghi_ket_ghi("nhap", "x", bay_gio=PHAT_HIEN, phien=PHIEN)
    assert EKG.xac_nhan_ghi_duoc("gan_tep", bay_gio=PHAT_HIEN + 60) is True
    assert EKG.danh_gia(phien=PHIEN)["trang_thai"] == "khong"
    assert json.loads(tep.read_text(encoding="utf-8"))["truoc_do"]["chi_tiet"] == "x"


def test_dat_lai_bat_buoc_ly_do(tep):
    EKG.ghi_ket_ghi("nhap", "x", bay_gio=PHAT_HIEN, phien=PHIEN)
    with pytest.raises(ValueError):
        EKG.dat_lai("  ")
    assert EKG.dat_lai("phân loại nhầm — đã đo ghi được") is True
    assert EKG.danh_gia(phien=PHIEN)["trang_thai"] == "khong"


def test_duoi_pytest_khong_cham_tep_that(monkeypatch):
    monkeypatch.delenv("EBM_ENDNOTE_KET_GHI_TEP", raising=False)
    assert EKG.duong_dan_tep() is None
    assert EKG.ghi_ket_ghi("nhap", "x", phien=PHIEN) is False


def test_ma_thoat_cli(tep, capsys, monkeypatch):
    assert EKG.main([]) == 0
    EKG.ghi_ket_ghi("nhap", "x", bay_gio=PHAT_HIEN, phien=PHIEN)
    monkeypatch.setattr(EKG, "phien_endnote", lambda *a, **k: PHIEN)
    assert EKG.main([]) == 1
    assert "🔴" in capsys.readouterr().out
    tep.write_text("{hỏng", encoding="utf-8")
    assert EKG.main([]) == 2


def test_phan_tich_ps_bo_helper_chon_ban_moi_nhat():
    ps = ("  501 Sun Dec 14 04:58:44 2026     /Applications/EndNote 2025/EndNote 2025.app/Contents/MacOS/EndNote 2025\n"
          "  777 Sun Dec 14 10:00:00 2026     /Applications/EndNote 2025/EndNote Helper\n"
          "  900 Sun Dec 14 09:00:00 2026     /usr/bin/zsh\n")
    kq = EKG.phan_tich_ps(ps)
    assert kq["dang_chay"] and kq["pid"] == 501
    assert EKG.phan_tich_ps("  900 Sun Dec 14 09:00:00 2026     /usr/bin/zsh\n") == {"dang_chay": False}


# ── ② điểm ghi của EndNoteMac ───────────────────────────────────────────────────────────────────────────────────────

class _EnMac(N.EndNoteMac):
    """`EndNoteMac` THẬT (mã `ghi_truong` · `gan_tep` chạy nguyên) với `_chay` giả lập. `ket=True`: lệnh ghi chạy không lỗi
    mà không lưu (hiện tượng 13–14/12); `lech`: tập mã bản ghi lưu lệch nội dung (lỗi nội dung lẻ, không phải kẹt)."""

    def __init__(self, tmp_path: Path, *, ket: bool = False, lech: set[str] | None = None):
        self.thu_vien = tmp_path / "My EndNote Library.enl"
        self.ten, self.ung_dung = self.thu_vien.name, "EndNote 2025"
        self.ket, self.lech = ket, set(lech or ())
        self.truong: dict[str, str] = {}
        self.so_lenh_ghi = 0

    def _truoc_khi_ghi(self, ly_do):
        pass

    def ten_cua_so(self):
        return []

    def _chay(self, than, *doi_so, **_k):
        if "set field f of record r" in than:  # ghi_truong
            self.so_lenh_ghi += 1
            cap = list(zip(doi_so[1::2], doi_so[2::2]))
            out = []
            for ma, gt in cap:
                if not self.ket:
                    self.truong[ma] = gt + (" (lệch)" if ma in self.lech else "")
                out.append(self.truong.get(ma, ""))
            return "\x1e".join(out) + "\x1e"
        if 'set field "File Attachments"' in than:
            self.so_lenh_ghi += 1
            ma, url = doi_so[0], doi_so[1]
            if not self.ket:
                self.truong[ma] = url
            return self.truong.get(ma, "")
        raise AssertionError(f"lệnh ngoài giả lập: {than[:80]!r}")


@pytest.fixture()
def phien_co_dinh(monkeypatch):
    """Mọi lần đo tiến trình trong lượt trả CÙNG phiên EndNote (bộ đo thật bị thay — không gọi `ps`)."""
    monkeypatch.setattr(N._ket_ghi(), "phien_endnote", lambda *a, **k: PHIEN)
    return PHIEN


def _thu_vien_ranh(tv: Path) -> Path:
    """Thư viện RẢNH tối thiểu cho cổng chờ rảnh thật (15/12/2026): sdb.eni sqlite có bảng refs, không sdb.nal, mtime cũ.
    Backend thật (hay EndNote giả đóng vai thật) đi qua cổng — thư viện thiếu sdb.eni thì cổng bỏ lượt, không ghi."""
    import os
    import sqlite3
    import time
    db = tv.with_suffix(".Data") / "sdb" / "sdb.eni"
    db.parent.mkdir(parents=True, exist_ok=True)
    kn = sqlite3.connect(db)
    kn.execute("CREATE TABLE IF NOT EXISTS refs (id INTEGER PRIMARY KEY)")
    kn.commit()
    kn.close()
    cu = time.time() - 600
    os.utime(db, (cu, cu))
    return tv


@pytest.fixture()
def coi_la_that(monkeypatch, tmp_path):
    """Khai rõ: EndNote giả của test này ĐÓNG VAI backend thật để kiểm logic phát hiện (mặc định cửa `la_backend_that` chặn
    mọi EndNote giả — ⑥). Backend thật đi qua cổng chờ rảnh ⇒ thư viện của `_EnMac` phải là thư viện rảnh."""
    monkeypatch.setattr(N, "la_backend_that", lambda en: True)
    _thu_vien_ranh(tmp_path / "My EndNote Library.enl")


def test_ca_lo_ghi_truong_khong_khop_ghi_nhan_ket(tep, tmp_path, phien_co_dinh, coi_la_that):
    en = _EnMac(tmp_path, ket=True)
    kq = en.ghi_truong([("r1", "a"), ("r2", "b"), ("r3", "c")], "Abstract")
    assert set(kq.values()) == {N.LOI_DOC_LAI}
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["ket_ghi"] and d["nguon"] == "ghi_truong:Abstract" and d["mau"] == ["r1", "r2", "r3"]


def test_mot_ban_lech_le_khong_phai_ket(tep, tmp_path, phien_co_dinh, coi_la_that):
    en = _EnMac(tmp_path, lech={"r2"})
    kq = en.ghi_truong([("r1", "a"), ("r2", "b")], "Abstract")
    assert kq == {"r1": "", "r2": N.LOI_DOC_LAI}
    assert not tep.exists()
    en1 = _EnMac(tmp_path, ket=True)
    en1.ghi_truong([("r9", "z")], "Abstract")  # lô MỘT bản ⇒ không đủ dấu hiệu
    assert not tep.exists()


def test_ghi_truong_khop_xac_nhan_het_ket(tep, tmp_path, phien_co_dinh, coi_la_that):
    _EnMac(tmp_path, ket=True).ghi_truong([("r1", "a"), ("r2", "b")], "Abstract")
    assert json.loads(tep.read_text(encoding="utf-8"))["ket_ghi"] is True
    _EnMac(tmp_path).ghi_truong([("r1", "a"), ("r2", "b")], "Abstract")
    assert json.loads(tep.read_text(encoding="utf-8"))["ket_ghi"] is False


def test_gan_tep_hong_ghi_nhan_roi_nem(tep, tmp_path, phien_co_dinh, coi_la_that):
    with pytest.raises(N.EndNoteBoQuaGhi):
        _EnMac(tmp_path, ket=True).gan_tep('<RecordID recNum="1" />', "file:///a.pdf")
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["ket_ghi"] and d["nguon"] == "gan_tep"
    _EnMac(tmp_path).gan_tep('<RecordID recNum="1" />', "file:///a.pdf")
    assert json.loads(tep.read_text(encoding="utf-8"))["ket_ghi"] is False


# ── ③ cửa ghi ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_cua_ghi_chan_khi_cung_phien_con_ket(monkeypatch):
    goi = {}
    monkeypatch.setattr(KG, "_bo_qua", lambda: False)
    monkeypatch.setattr(KG, "kiem_giao_dich_treo", lambda *a, **k: None)
    monkeypatch.setattr(KG, "cho_phep_ghi_loi", lambda ud, ly, kiem_giao_dich=None: goi.setdefault("k", kiem_giao_dich)())
    monkeypatch.setattr(KG._ekg(), "danh_gia", lambda: {"trang_thai": "ket_ghi", "mo_ta": "kẹt từ 18:58",
                                                        "phat_hien_luc": "18:58"})
    with pytest.raises(KG.EndNoteDangKetGhi) as e:
        KG.cho_phep_ghi("EndNote 2025", "ghi trường")
    assert "18:58" in e.value.ngan
    assert isinstance(e.value, KG.GiaoDichEndNoteTreo)  # chỗ bắt «bỏ lượt ghi» cũ vẫn bắt được


@pytest.mark.parametrize("tt", ["khong", "da_khoi_dong_lai", "khong_do_duoc"])
def test_cua_ghi_cho_ghi_khi_khong_con_ket(tt, capsys):
    KG.kiem_ket_ghi(danh_gia=lambda: {"trang_thai": tt, "mo_ta": "m"})
    if tt == "khong_do_duoc":
        assert "⚠" in capsys.readouterr().err


class _EnMacCua(_EnMac):
    """Như `_EnMac` nhưng dùng `_truoc_khi_ghi` THẬT của `EndNoteMac` (đi qua cửa ghi)."""
    _truoc_khi_ghi = N.EndNoteMac._truoc_khi_ghi


def test_ghi_truong_bo_luot_khi_cua_chan_khong_gui_lenh(tmp_path, monkeypatch):
    class _Kg:
        @staticmethod
        def cho_phep_ghi(*a, **k):
            raise KG.EndNoteDangKetGhi("mô tả dài", "EndNote đang kẹt ghi từ 18:58")

    monkeypatch.setattr(N, "nap_khoa_ghi", lambda: _Kg)
    en = _EnMacCua(tmp_path)
    kq = en.ghi_truong([("r1", "a"), ("r2", "b")], "Abstract")
    assert set(kq) == {"r1", "r2"} and all(v.startswith("bỏ qua — EndNote đang kẹt ghi từ 18:58") for v in kq.values())
    assert "⌘Q" in kq["r1"] and en.so_lenh_ghi == 0
    with pytest.raises(N.EndNoteBoQuaGhi):
        en.gan_tep('<RecordID recNum="1" />', "file:///a.pdf")
    assert en.so_lenh_ghi == 0


# ── ④ giác quan ───────────────────────────────────────────────────────────────────────────────────────────────────────

def test_suc_khoe_mo_dun_hong_la_khong_do_duoc():
    def hong():
        raise OSError("giả")
    assert SK.danh_gia_ket_ghi(hong)["trang_thai"] == "khong_do_duoc"
    assert SK.danh_gia_ket_ghi(lambda: {"x": 1})["trang_thai"] == "khong_do_duoc"
    assert SK.danh_gia_ket_ghi(lambda: {"trang_thai": "ket_ghi", "mo_ta": "m"})["trang_thai"] == "ket_ghi"


def _tt(ket_ghi):
    return lambda: {"do_duoc": True, "canh_bao": [], "giao_dich_mo": {}, "ket_ghi": ket_ghi}


def test_hom_viec_ket_ghi_la_uu_tien_0():
    ra = TD.giac_quan_endnote(_tt({"trang_thai": "ket_ghi", "mo_ta": "EndNote đang KẸT GHI từ 18:58",
                                   "lenh": "python3 tools/nap_endnote_chu_de.py --file d.html --ap-dung"}))
    assert ra[0][0] == 0 and ra[0][1] == "👤" and "KẸT GHI" in ra[0][2] and "--ap-dung" in ra[0][3]


def test_hom_viec_da_khoi_dong_lai_la_chay_lai():
    ra = TD.giac_quan_endnote(_tt({"trang_thai": "da_khoi_dong_lai", "mo_ta": "đã khởi động lại", "lenh": "L"}))
    assert ra == [(1, "🛎", "Thư viện EndNote: đã khởi động lại", "L")]


def test_hom_viec_khong_do_duoc_la_giac_quan_chet(monkeypatch):
    chet = []
    monkeypatch.setattr(TD, "_ghi_chet", lambda lenh, ly_do: chet.append((lenh, ly_do)))
    assert TD.giac_quan_endnote(_tt({"trang_thai": "khong_do_duoc", "mo_ta": "không đo được tiến trình"})) == []
    assert chet and "kẹt ghi" in chet[0][0][1]
    assert TD.giac_quan_endnote(_tt({"trang_thai": "khong", "mo_ta": "ok"})) == []


# ── ⑤ thông điệp ──────────────────────────────────────────────────────────────────────────────────────────────────────

def _bc(nhap_thuc: int, cua_so: list[str]) -> dict:
    return {"dashboard": "d.html", "nhom": "EBM · x", "kiem_trung": True, "so_trich_dan": 2, "da_co": 0, "nhap_moi": 2, "nhap_thuc": nhap_thuc, "pdf_dinh_kem": 0, "chua_toan_van": 2,
            "ap_dung": True, "nhap_hut": ["PMID 41874506", "PMID 36149449"][: 2 - nhap_thuc],
            "cua_so_endnote": cua_so, "kho_toan_van": True, "khong_lay_duoc": [], "loai_tru": [], "trong_thung_rac": []}


def test_nhap_hut_ca_lo_noi_ket_ghi_truoc(capsys):
    try:
        N._in_bao_cao(_bc(0, ["My EndNote Library.enl"]))
    except (KeyError, TypeError):
        pass
    out = capsys.readouterr().out
    i_ket, i_dong = out.find("KẸT GHI"), out.find("đóng hộp thoại")
    assert "NHẬP HỤT" in out and i_ket != -1 and "⌘Q" in out
    assert i_dong == -1  # không có cửa sổ phụ đang hiện ⇒ không khuyên «đóng cửa sổ»


def test_nhap_hut_mot_phan_khong_ket_luan_ket_ghi(capsys):
    try:
        N._in_bao_cao(_bc(1, ["My EndNote Library.enl", "Import"]))
    except (KeyError, TypeError):
        pass
    out = capsys.readouterr().out
    assert "KẸT GHI" not in out and "Import" in out


def test_cuoi_luot_in_mot_dong_do_khi_con_ket(capsys):
    dong = N.bao_trang_thai_ket_ghi(lambda: {"trang_thai": "ket_ghi", "mo_ta": "EndNote đang KẸT GHI", "lenh": "L"})
    assert dong.startswith("🔴") and dong.endswith("L")
    assert N.bao_trang_thai_ket_ghi(lambda: {"trang_thai": "khong"}) == ""
    assert N.bao_trang_thai_ket_ghi(lambda: (_ for _ in ()).throw(OSError("x"))).startswith("⚪")


# ── ② bis: đường NHẬP — nhập mà 0 bài vào thư viện là dấu hiệu kẹt; có bài vào là ghi được ─────────────────────────────

TN = _nap("_tnec_ket_ghi_t1214", "test_nap_endnote_chu_de_20261011.py")  # tái dùng EndNote giả «nhập im lặng» đã đo


@pytest.fixture()
def _nhap_moi_truong(tmp_path, monkeypatch, phien_co_dinh):
    monkeypatch.setenv("EBM_ENDNOTE_CHO_VAO_NHOM", str(tmp_path / "cho-vao-nhom.json"))
    monkeypatch.setattr(N, "_ngu", lambda *_a: None)


@pytest.fixture()
def _nhap_tam(_nhap_moi_truong, coi_la_that):
    """EndNote giả «nhập im lặng» đóng vai backend thật để kiểm logic phát hiện ở đường nhập."""


def test_nhap_khong_bai_nao_vao_ghi_nhan_ket_kem_lenh_chay_lai(tep, tmp_path, _nhap_tam):
    kho, tv = TN._kho_mot_pdf(tmp_path)
    bc = TN._chay(N, tmp_path, TN._EndNoteNhapImLang(tv), kho=kho)
    assert bc["nhap_thuc"] == 0
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["ket_ghi"] and d["nguon"] == "nhap" and len(d["mau"]) == 4
    assert "--file" in d["lenh_chay_lai"] and "--ap-dung" in d["lenh_chay_lai"]


def test_nhap_co_bai_vao_xac_nhan_het_ket(tep, tmp_path, _nhap_tam):
    EKG.ghi_ket_ghi("nhap", "lượt trước", bay_gio=PHAT_HIEN, phien=PHIEN)
    kho, tv = TN._kho_mot_pdf(tmp_path)
    bc = TN._chay(N, tmp_path, TN._EndNoteNhapImLang(tv, tre=1), kho=kho)
    assert bc["nhap_thuc"] == 4
    assert json.loads(tep.read_text(encoding="utf-8"))["ket_ghi"] is False


# ── ⑥ CHỈ backend THẬT ghi/xoá cờ (tối 14/12: chốt BH165 ngoài pytest ghi «KẸT GHI» vào tệp thật) ─────────────────────────

@pytest.fixture()
def ngoai_pytest(monkeypatch):
    """Như lượt nền `chot_hoi_quy_nen.py --chay`: không có PYTEST_CURRENT_TEST (rào no-op của mô-đun không còn tác dụng)."""
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)


def test_endnote_gia_nhap_im_lang_khong_ghi_co(tep, tmp_path, _nhap_moi_truong, ngoai_pytest):
    kho, tv = TN._kho_mot_pdf(tmp_path)
    bc = TN._chay(N, tmp_path, TN._EndNoteNhapImLang(tv), kho=kho)
    assert bc["nhap_thuc"] == 0 and bc["nhap_hut"]  # vẫn báo NHẬP HỤT cho lượt đó
    assert not tep.exists()


def test_endnote_gia_nhap_duoc_khong_xoa_co_that(tep, tmp_path, _nhap_moi_truong, ngoai_pytest):
    EKG.ghi_ket_ghi("nhap", "kẹt thật", bay_gio=PHAT_HIEN, phien=PHIEN)
    kho, tv = TN._kho_mot_pdf(tmp_path)
    bc = TN._chay(N, tmp_path, TN._EndNoteNhapImLang(tv, tre=1), kho=kho)
    assert bc["nhap_thuc"] == 4
    assert json.loads(tep.read_text(encoding="utf-8"))["ket_ghi"] is True  # không xanh giả


def test_endnotemac_bi_thay_chay_khong_ghi_co(tep, tmp_path, phien_co_dinh, ngoai_pytest):
    assert _EnMac(tmp_path, ket=True).ghi_truong([("r1", "a"), ("r2", "b")], "Abstract") == {
        "r1": N.LOI_DOC_LAI, "r2": N.LOI_DOC_LAI}
    with pytest.raises(N.EndNoteBoQuaGhi):  # lỗi của lượt vẫn ném như cũ — chỉ cờ qua các lượt là không bị chạm
        _EnMac(tmp_path, ket=True).gan_tep('<RecordID recNum="1" />', "file:///a.pdf")
    en = object.__new__(N.EndNoteMac)
    en.ung_dung, en.thu_vien, en.ten = "EndNote 2025", tmp_path / "Lib.enl", "Lib.enl"
    en._truoc_khi_ghi = lambda ly_do: None
    en._chay = lambda than, *ds, **kw: "\x1e\x1e"
    en.ghi_truong([("r1", "a"), ("r2", "b")], "Abstract")
    assert not tep.exists()


def test_la_backend_that_phan_loai(monkeypatch):
    that = object.__new__(N.EndNoteMac)
    assert N.la_backend_that(that) is True
    with monkeypatch.context() as mp:  # vá `_chay` ở mức LỚP (mọi thể hiện) ⇒ giả
        mp.setattr(N.EndNoteMac, "_chay", lambda self, *a, **k: "")
        assert N.la_backend_that(that) is False
    with monkeypatch.context() as mp:  # thay tên `EndNoteMac` của mô-đun bằng lớp giả (test hàng chờ 25/10 làm vậy)
        mp.setattr(N, "EndNoteMac", type("EndNoteMac", (), {"_chay": lambda self, *a, **k: ""}))
        assert N.la_backend_that(N.EndNoteMac()) is False
        assert N.la_backend_that(that) is True
    gan = object.__new__(N.EndNoteMac)
    gan._chay = lambda *a, **k: ""
    assert N.la_backend_that(gan) is False
    assert N.la_backend_that(object.__new__(_EnMac)) is False
    assert N.la_backend_that(TN._EndNoteNhapImLang(Path("x.enl"))) is False
    assert N.la_backend_that(None) is False


def test_backend_that_van_bao_ket_va_het_ket(tep, tmp_path, phien_co_dinh, monkeypatch):
    """Đối chứng dương: `_chay` NGUYÊN (chỉ thay `subprocess.run` mà nó gọi) ⇒ vẫn được ghi nhận kẹt rồi hết kẹt."""
    import subprocess
    luu = {}

    def _run(args, input=None, **kw):  # noqa: A002
        assert args[0] == "osascript"
        ds = args[2:]  # osascript - <truong> r1 a r2 b
        if luu.get("ket", True):
            out = "\x1e" * ((len(ds) - 1) // 2)
        else:
            out = "".join(gt + "\x1e" for gt in ds[2::2])
        return subprocess.CompletedProcess(args, 0, stdout=out, stderr="")

    monkeypatch.setattr(N.subprocess, "run", _run)
    monkeypatch.setattr(N.EndNoteMac, "_truoc_khi_ghi", lambda self, ly_do: None)
    en = object.__new__(N.EndNoteMac)
    en.ung_dung, en.thu_vien, en.ten = "EndNote 2025", _thu_vien_ranh(tmp_path / "Lib.enl"), "Lib.enl"
    assert N.la_backend_that(en)
    en.ghi_truong([("r1", "a"), ("r2", "b")], "Abstract")
    assert json.loads(tep.read_text(encoding="utf-8"))["ket_ghi"] is True
    luu["ket"] = False
    assert en.ghi_truong([("r1", "a"), ("r2", "b")], "Abstract") == {"r1": "", "r2": ""}
    assert json.loads(tep.read_text(encoding="utf-8"))["ket_ghi"] is False


def test_chot_hoi_quy_bh189_xanh_va_cach_ly_tra_lai_bien(monkeypatch):
    monkeypatch.setenv("EBM_ENDNOTE_KET_GHI_TEP", "/khong-bao-gio-ghi/that.json")
    C = _nap("_chot_bh189_t1214", "chot_hoi_quy_bai_hoc.py")
    ok, ct = C.bh189_ket_ghi_endnote_chi_do_backend_that()
    assert ok, ct
    import os
    assert os.environ["EBM_ENDNOTE_KET_GHI_TEP"] == "/khong-bao-gio-ghi/that.json"
