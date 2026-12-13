# -*- coding: utf-8 -*-
"""Gắn toàn văn từ kho vào EndNote khi phiên EndNote KẸT GHI (13/12/2026).

Sự cố 13/12/2026: làn Chrome và gom OA lưu đủ toàn văn vào kho `EBM-Dashboards/toan_van_oa/`, nhưng bước gắn vào EndNote hỏng
7/7 lần (recNum 9677 · 9662 · 9664 · 9728 · 9669 · 9661 · 5883), lần nào cũng là
`RuntimeError: EndNote không nhận tệp đính kèm cho <RecordID …>: đọc lại ''`.

Đo trên thư viện thật, chỉ đọc, trừ các lần gắn bác sĩ cho phép:
- Không bản ghi nào được cập nhật sau 12/12 12:21:59. Đọc trường vẫn đúng.
- 10:46:59: phiên EndNote cũ có hai cửa sổ Preferences đã ẨN (`visible=false`). 10:47:14: gắn vẫn hỏng.
- 10:47:25: EndNote khởi động lại. Phiên mới cũng có sẵn hai cửa sổ ẩn ấy.
- 10:48:26: gắn thành công, rồi 6/6 PMID còn lại cũng thành công.

Kết luận: thứ chặn ghi là trạng thái kẹt của phiên EndNote cũ. Tên cửa sổ «Preferences» không phải dấu hiệu, vì nó có ở mọi
phiên. Bản sửa đầu tiên chặn ghi theo tên cửa sổ, nên sẽ chặn nhầm mọi lần gắn; các chốt ② ③ dưới đây giữ để lỗi đó không quay
lại.

Phía hệ: đọc lại sau khi ghi vẫn bắt được lỗi, nhưng thông báo chỉ là «đọc lại ''» trơ trọi (trái KN-09 «lỗi phải lộ ra»).
Lượt nào cũng lặp lại; không ai biết phải khởi động lại EndNote; không có lệnh chạy lại cho các PMID đang chờ.

Nay khi đọc lại không thấy tệp vừa ghi, hàm ném `EndNoteBoQuaGhi`. Lỗi này nói cách chữa đã đo, chỉ kể cửa sổ ĐANG HIỆN, dừng cả
lô và mang các PMID còn chờ. `main --gan-kho` in lệnh chạy lại.

Ngoại tuyến; EndNote giả lập đúng hành vi đã đo; mọi tệp trong tmp_path; không chạm EndNote thật.
"""
from __future__ import annotations

import importlib.util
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


N = _nap("_nec_ket_ghi_t1213", "nap_endnote_chu_de.py")

THU_VIEN = "My EndNote Library.enl"
# Đo 13/12/2026: MỌI phiên EndNote 2025 (kể cả phiên vừa khởi động) có hai cửa sổ này, ẨN.
AN = [("Libraries Preferences", False), ("EndNote™ Preferences", False)]
PMID_REC = {"42692059": "9677", "43020520": "9662", "37229695": "9664"}


def _ma(rec: str) -> str:
    return f'<RecordID database="1" recNum="{rec}" />'


class _EnMac(N.EndNoteMac):
    """`EndNoteMac` THẬT (mã `gan_tep` · `them_tep` · `ten_cua_so` chạy nguyên) với `_chay` giả lập EndNote 2025.
    `ket_sau=k`: sau k lần ghi được lưu, phiên «kẹt» — `set field` chạy không lỗi mà không lưu (hiện tượng 13/12/2026).
    `nuot_cu`: EndNote lưu tệp mới nhưng làm mất tệp cũ (lỗi khác, không phải kẹt ghi). Các phép tra mà `gan_kho` dùng (tìm
    theo PMID, đếm tệp) giả lập bằng Python cho gọn."""

    def __init__(self, thu_vien: Path, cua_so: list[tuple[str, bool]] | None, *, ket_sau: int | None = None,
                 nuot_cu: bool = False, truong: dict[str, str] | None = None):
        self.thu_vien, self.ten, self.ung_dung = thu_vien, thu_vien.name, "EndNote 2025"
        self.cua_so, self.ket_sau, self.nuot_cu = cua_so, ket_sau, nuot_cu
        self.truong: dict[str, str] = dict(truong or {})
        self.goi: list[tuple[str, tuple]] = []
        self.da_luu = 0

    def _truoc_khi_ghi(self, ly_do):  # khoá ghi có chốt riêng (KN-04 · test_endnote_ket_noi) — ở đây chỉ đo lệnh gửi đi
        pass

    def _chay(self, than, *doi_so, **_k):
        self.goi.append((than, doi_so))
        if "name of every window" in than:
            if self.cua_so is None:
                raise RuntimeError("AppleScript lỗi: giả — không đọc được cửa sổ")
            chi_hien = "whose visible is true" in than
            return "\n".join(t for t, hien in self.cua_so if hien or not chi_hien)
        if 'set field "File Attachments"' in than:
            ma, gia_tri = doi_so[0], doi_so[1]
            if self.ket_sau is None or self.da_luu < self.ket_sau:
                self.truong[ma] = gia_tri.split("\r")[-1] if self.nuot_cu else gia_tri
                self.da_luu += 1
            return self.truong.get(ma, "") if "return field" in than else ""
        raise AssertionError(f"lệnh AppleScript ngoài giả lập: {than[:80]!r}")

    def tim_khop(self, gia_tri, truong):
        return {v: [_ma(PMID_REC[v])] if (truong == "Accession Number" and v in PMID_REC) else [] for v in gia_tri}

    def tep_dinh_kem(self, ids):
        return {r: len(self.truong.get(r, "")) for r in ids}

    def doc_truong(self, ids, truong):
        return {r: self.truong.get(r, "") for r in ids}

    def lenh_ghi(self) -> list[tuple]:
        return [ds for than, ds in self.goi if 'set field "File Attachments"' in than]


def _kho_tv(tmp_path: Path, *pmid: str) -> tuple[Path, Path]:
    kho = tmp_path / "toan_van_oa"
    kho.mkdir()
    for p in pmid:
        (kho / f"PMID-{p}_CHR.pdf").write_bytes(b"%PDF-1.4 toan van " + p.encode())
        (kho / f"PMID-{p}_CHR.html").write_text("<html>toan van</html>", encoding="utf-8", newline="\n")
    tv = tmp_path / "Claude AI" / THU_VIEN  # dấu cách như cây OneDrive thật — đã loại khỏi nguyên nhân, giữ cho giống
    tv.parent.mkdir()
    tv.write_bytes(b"")
    return kho, tv


def _pdf_da_dat(tv: Path) -> list[str]:
    goc = tv.with_suffix(".Data") / "PDF"
    return sorted(p.name for p in goc.glob("*/*")) if goc.is_dir() else []


# ── ① sự cố 13/12: phiên kẹt ghi ⇒ nói cách chữa đã đo + lệnh chạy lại, dọn PDF ────────────────────────────────────────

def test_su_co_13_12_phien_ket_ghi_main_noi_cach_chua_va_lenh_chay_lai(monkeypatch, tmp_path, capsys):
    kho, tv = _kho_tv(tmp_path, "42692059", "43020520")

    class _Mo(_EnMac):
        def __init__(self, ung_dung, thu_vien):
            super().__init__(Path(thu_vien), [(THU_VIEN, True), *AN], ket_sau=0)

        def dang_mo_dung_thu_vien(self):
            return True

    monkeypatch.setattr(N, "doc_cau_hinh", lambda tep=None: {"thu_vien": str(tv), "ung_dung": "EndNote 2025"})
    monkeypatch.setattr(N, "EndNoteMac", _Mo)
    monkeypatch.setattr(N, "_la_mac", lambda: True)
    ma = N.main(["--gan-kho", "--pmid", "42692059", "43020520", "--kho-toan-van", str(kho), "--ap-dung", "--chi-khi-dang-mo"])
    ra = capsys.readouterr().out
    assert ma == N.MA_KHONG_CHAY
    assert "thoát hẳn EndNote" in ra and "nhận lệnh ghi mà không lưu" in ra, "nói ĐÚNG cách chữa đã đo, không lỗi trơ trọi"
    assert "--gan-kho --pmid 42692059 43020520 --ap-dung" in ra, "lệnh chạy lại phủ mọi PMID còn chờ của lô"
    assert "Preferences" not in ra, "cửa sổ Preferences ẨN có ở mọi phiên — không được đổ lỗi cho nó"
    assert _pdf_da_dat(tv) == [], "gắn hỏng ⇒ không để PDF mồ côi trong .Data/PDF"


def test_lo_dung_o_ban_dau_tien_hong_va_mang_pmid_con_cho(tmp_path):
    kho, tv = _kho_tv(tmp_path, *PMID_REC)
    en = _EnMac(tv, [(THU_VIEN, True), *AN], ket_sau=1)
    with pytest.raises(N.EndNoteBoQuaGhi) as loi:
        N.gan_kho(en, kho, None, True)
    assert loi.value.pmid == ["42692059", "43020520"], "PMID đang hỏng + PMID chưa thử, theo thứ tự lô"
    assert len(en.lenh_ghi()) == 2, "kẹt rồi thì dừng — không gửi tiếp lệnh ghi chắc chắn bị bỏ qua"
    assert _pdf_da_dat(tv) == ["PMID-37229695.pdf"], "bài đã gắn trước khi kẹt giữ nguyên PDF"


# ── ② ③ chốt chống bản sửa sai đầu tiên: cửa sổ Preferences ẨN có sẵn ở mọi phiên, không phải dấu hiệu chặn ───────────────

def test_phien_moi_co_san_hai_cua_so_preferences_an_van_gan_binh_thuong(tmp_path):
    kho, tv = _kho_tv(tmp_path, "42692059")
    en = _EnMac(tv, [(THU_VIEN, True), *AN])
    bc = N.gan_kho(en, kho, ["42692059"], True)
    assert bc["gan_them_pdf"] == 1 and len(en.lenh_ghi()) == 1
    assert en.truong[_ma("9677")].startswith("internal-pdf://") and _pdf_da_dat(tv) == ["PMID-42692059.pdf"]


def test_ten_cua_so_chi_lay_cua_so_dang_hien(tmp_path):
    en = _EnMac(tmp_path / THU_VIEN, [(THU_VIEN, True), *AN, ("Find Full Text", True)])
    assert en.ten_cua_so() == [THU_VIEN, "Find Full Text"]
    assert "whose visible is true" in en.goi[-1][0]
    assert _EnMac(tmp_path / THU_VIEN, None).ten_cua_so() == [], "không đo được thì không kết luận"


# ── ④ đọc lại hỏng ở từng hàm ghi tệp ──────────────────────────────────────────────────────────────────────────────────

def test_gan_tep_doc_lai_rong_ra_endnote_bo_qua_ghi_ke_hop_thoai_dang_hien(tmp_path):
    en = _EnMac(tmp_path / THU_VIEN, [(THU_VIEN, True), *AN, ("Find Full Text", True)], ket_sau=0)
    with pytest.raises(N.EndNoteBoQuaGhi) as loi:
        en.gan_tep(_ma("9677"), "internal-pdf://1234567890/PMID-42692059.pdf")
    tb = str(loi.value)
    assert "không nhận tệp đính kèm" in tb and "đọc lại ''" in tb, "giữ nguyên dữ kiện đọc lại"
    assert "Find Full Text" in tb and "thoát hẳn EndNote" in tb
    assert "Preferences" not in tb and THU_VIEN not in tb, "chỉ kể hộp thoại ĐANG HIỆN, không kể cửa sổ thư viện"


def test_them_tep_khong_vao_thi_ghi_tra_roi_bao_bo_qua_ghi(tmp_path):
    cu = "file:///abs/PMID-42692059_TomTatChungCu.pdf"
    en = _EnMac(tmp_path / THU_VIEN, [(THU_VIEN, True), *AN], ket_sau=0, truong={_ma("9677"): cu})
    with pytest.raises(N.EndNoteBoQuaGhi, match="thoát hẳn EndNote"):
        en.them_tep(_ma("9677"), "internal-pdf://1234567890/PMID-42692059.pdf")
    assert en.lenh_ghi()[-1] == (_ma("9677"), cu), "vẫn ghi trả đúng trường cũ trước khi báo"


def test_them_tep_mat_tep_cu_la_loi_khac_khong_phai_ket_ghi(tmp_path):
    cu = "file:///abs/PMID-42692059_TomTatChungCu.pdf"
    en = _EnMac(tmp_path / THU_VIEN, [(THU_VIEN, True)], nuot_cu=True, truong={_ma("9677"): cu})
    with pytest.raises(RuntimeError, match="ghi trả") as loi:
        en.them_tep(_ma("9677"), "internal-pdf://1234567890/PMID-42692059.pdf")
    assert not isinstance(loi.value, N.EndNoteBoQuaGhi), "EndNote CÓ lưu (tệp mới vào) — không phải phiên kẹt ghi"
