# -*- coding: utf-8 -*-
"""Gắn toàn văn từ kho vào EndNote khi cửa sổ Preferences đang mở (13/12/2026).

Sự cố 13/12/2026: làn Chrome lưu toàn văn vào kho `EBM-Dashboards/toan_van_oa/PMID-<n>_CHR.pdf` đầy đủ, nhưng bước gắn vào
EndNote hỏng 7/7 lần (recNum 9677 · 9662 · 9664 · 9728 · 9669 · 9661 · 5883) với cùng một lỗi
`RuntimeError: EndNote không nhận tệp đính kèm cho <RecordID …>: đọc lại ''`. Lần gắn thành công cuối là 08/12/2026; mã và
EndNote 22.4.1 không đổi từ trước đó; bản ghi có thật, không ở thùng rác, chưa có tệp; đọc trường vẫn được.
Điều khác: EndNote đang mở hai cửa sổ «Libraries Preferences» và «EndNote™ Preferences» — cùng điều kiện đã đo làm lệnh
`import` trả về KHÔNG lỗi mà không nhập gì (19/10/2026; lặp lại 12/12/2026 «NHẬP HỤT 24/24»). `set field` cũng bị bỏ qua im
lặng như thế nên đọc lại ra rỗng.

Gốc ở phía hệ: đường gắn KHÔNG đo trạng thái cửa sổ trước khi ghi (KN-04 «chỉ ghi khi đã đo được trạng thái đích») ⇒ mỗi lượt
vẫn chép PDF vào `.Data/PDF`, gửi lệnh ghi, đọc lại rỗng, xoá PDF rồi ném một `RuntimeError` không nói nguyên nhân (KN-09 «lỗi
phải lộ ra») — người chạy không biết phải đóng cửa sổ nào, lượt sau lặp y hệt.

Nay: `gan_kho` đo cửa sổ TRƯỚC khi chép/ghi — có cửa sổ Preferences ⇒ `CuaSoChanGhi` nêu đúng tên cửa sổ, không chép, không ghi;
`gan_tep`/`them_tep` đọc lại hỏng thì chẩn đoán cửa sổ; `main --gan-kho` in lời chỉ việc cụ thể.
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


N = _nap("_nec_cua_so_chan_ghi_t1213", "nap_endnote_chu_de.py")

THU_VIEN = "My EndNote Library.enl"
PREF = ["Libraries Preferences", "EndNote™ Preferences"]
MA = '<RecordID database="1" recNum="9677" />'


class _EnMac(N.EndNoteMac):
    """`EndNoteMac` THẬT (mã `gan_tep`/`them_tep`/`ten_cua_so`/`cua_so_chan_ghi` chạy nguyên) với `_chay` giả lập EndNote 2025:
    đang mở cửa sổ Preferences ⇒ `set field` bị bỏ qua im lặng, đọc lại ra trường cũ (rỗng) — đúng hiện tượng 13/12/2026.
    Các phép tra mà `gan_kho` dùng (tìm theo PMID, đếm tệp) giả lập bằng Python cho gọn."""

    def __init__(self, thu_vien: Path, cua_so: list[str] | None, truong_cu: str = ""):
        self.thu_vien, self.ten, self.ung_dung = thu_vien, thu_vien.name, "EndNote 2025"
        self.cua_so, self.truong = cua_so, truong_cu
        self.goi: list[tuple[str, tuple]] = []

    def _truoc_khi_ghi(self, ly_do):  # khoá ghi có chốt riêng (KN-04 · test_endnote_ket_noi) — ở đây chỉ đo lệnh gửi đi
        pass

    def _chay(self, than, *doi_so, **_k):
        self.goi.append((than, doi_so))
        if "name of every window" in than:
            if self.cua_so is None:
                raise RuntimeError("AppleScript lỗi: giả — không đọc được cửa sổ")
            return "\n".join(self.cua_so)
        if 'set field "File Attachments"' in than:
            if not any("Preferences" in c for c in (self.cua_so or [])):
                self.truong = doi_so[1]  # bình thường: EndNote nhận
            return self.truong if "return field" in than else ""
        raise AssertionError(f"lệnh AppleScript ngoài giả lập: {than[:80]!r}")

    def tim_khop(self, gia_tri, truong):
        return {v: [MA] if (truong == "Accession Number" and v == "42692059") else [] for v in gia_tri}

    def tep_dinh_kem(self, ids):
        return {r: len(self.truong) for r in ids}

    def doc_truong(self, ids, truong):
        return {r: self.truong for r in ids}

    def lenh_ghi(self) -> list[tuple]:
        return [ds for than, ds in self.goi if 'set field "File Attachments"' in than]


def _kho_tv(tmp_path: Path) -> tuple[Path, Path]:
    kho = tmp_path / "toan_van_oa"
    kho.mkdir()
    (kho / "PMID-42692059_CHR.pdf").write_bytes(b"%PDF-1.4 toan van")
    (kho / "PMID-42692059_CHR.html").write_text("<html>toan van</html>", encoding="utf-8", newline="\n")
    tv = tmp_path / "Claude AI" / THU_VIEN  # dấu cách như cây OneDrive thật — không phải nguyên nhân, nhưng giữ cho giống
    tv.parent.mkdir()
    tv.write_bytes(b"")
    return kho, tv


def _pdf_da_dat(tv: Path) -> list[Path]:
    goc = tv.with_suffix(".Data") / "PDF"
    return sorted(goc.glob("*/*")) if goc.is_dir() else []


# ── ① sự cố 13/12: cửa sổ Preferences mở ⇒ KHÔNG chép, KHÔNG ghi, lỗi nêu đúng nguyên nhân ─────────────────────────────

def test_gan_kho_cua_so_preferences_mo_thi_khong_chep_khong_ghi_va_noi_ro(tmp_path):
    kho, tv = _kho_tv(tmp_path)
    en = _EnMac(tv, [THU_VIEN, *PREF])
    with pytest.raises(N.CuaSoChanGhi) as loi:
        N.gan_kho(en, kho, ["42692059"], True)
    tb = str(loi.value)
    assert "Libraries Preferences" in tb and "EndNote™ Preferences" in tb, "nêu ĐÚNG cửa sổ cần đóng"
    assert THU_VIEN not in tb, "cửa sổ thư viện không phải thứ chặn ghi"
    assert en.lenh_ghi() == [], "biết trước EndNote sẽ bỏ qua ⇒ không gửi lệnh ghi"
    assert _pdf_da_dat(tv) == [], "không chép PDF vào .Data/PDF rồi lại xoá (lượt nào cũng lặp)"
    assert loi.value.cua_so == PREF and loi.value.cho_gan == 1


def test_gan_kho_chay_kho_bao_cua_so_chan_khong_nem(tmp_path):
    kho, tv = _kho_tv(tmp_path)
    en = _EnMac(tv, [THU_VIEN, *PREF])
    bc = N.gan_kho(en, kho, ["42692059"], False)
    assert bc["se_gan_pdf"] == 1 and bc["cua_so_chan_ghi"] == PREF
    assert en.lenh_ghi() == [] and _pdf_da_dat(tv) == []


def test_gan_kho_cua_so_dong_thi_gan_binh_thuong(tmp_path):
    kho, tv = _kho_tv(tmp_path)
    en = _EnMac(tv, [THU_VIEN])
    bc = N.gan_kho(en, kho, ["42692059"], True)
    assert bc["gan_them_pdf"] == 1 and "cua_so_chan_ghi" not in bc
    assert len(en.lenh_ghi()) == 1 and en.truong.startswith("internal-pdf://") and en.truong.endswith("/PMID-42692059.pdf")
    assert [p.name for p in _pdf_da_dat(tv)] == ["PMID-42692059.pdf"]


def test_gan_kho_khong_do_duoc_cua_so_van_ghi_va_doc_lai_gac(tmp_path):
    """Không đọc được danh sách cửa sổ ⇒ không kết luận «có cửa sổ chặn» (không báo đỏ giả); đọc lại sau ghi vẫn là chốt."""
    kho, tv = _kho_tv(tmp_path)
    en = _EnMac(tv, None)
    assert N.gan_kho(en, kho, ["42692059"], True)["gan_them_pdf"] == 1


# ── ② đọc lại hỏng ⇒ chẩn đoán, không còn «đọc lại ''» trơ trọi ──────────────────────────────────────────────────────────

def test_gan_tep_doc_lai_rong_khi_preferences_mo_thi_ra_cua_so_chan_ghi(tmp_path):
    en = _EnMac(tmp_path / THU_VIEN, [THU_VIEN, *PREF])
    with pytest.raises(N.CuaSoChanGhi, match="EndNote™ Preferences"):
        en.gan_tep(MA, "internal-pdf://1234567890/PMID-42692059.pdf")


def test_gan_tep_doc_lai_rong_khong_co_preferences_van_loi_va_ke_cua_so(tmp_path):
    en = _EnMac(tmp_path / THU_VIEN, [THU_VIEN, "Hộp thoại lạ"])
    en._chay_goc = en._chay
    en._chay = lambda than, *ds, **k: "" if 'set field "File Attachments"' in than else en._chay_goc(than, *ds, **k)
    with pytest.raises(RuntimeError) as loi:
        en.gan_tep(MA, "internal-pdf://1234567890/PMID-42692059.pdf")
    assert not isinstance(loi.value, N.CuaSoChanGhi), "không có cửa sổ Preferences ⇒ không đổ lỗi cho nó"
    assert "không nhận tệp đính kèm" in str(loi.value) and "Hộp thoại lạ" in str(loi.value), "kèm cửa sổ đang mở để chẩn đoán"


def test_them_tep_preferences_mo_van_ghi_tra_va_noi_ro(tmp_path):
    cu = "file:///abs/PMID-42692059_TomTatChungCu.pdf"
    en = _EnMac(tmp_path / THU_VIEN, [THU_VIEN, *PREF], truong_cu=cu)
    with pytest.raises(N.CuaSoChanGhi, match="Libraries Preferences"):
        en.them_tep(MA, "internal-pdf://1234567890/PMID-42692059.pdf")
    assert en.lenh_ghi()[-1] == (MA, cu), "vẫn ghi trả đúng trường cũ trước khi báo"


# ── ③ nhận diện cửa sổ chặn ─────────────────────────────────────────────────────────────────────────────────────────────

def test_cua_so_chan_ghi_chi_lay_cua_so_preferences(tmp_path):
    en = _EnMac(tmp_path / THU_VIEN, [THU_VIEN, "Preferences.enl", *PREF, "Find Full Text"])
    assert en.cua_so_chan_ghi() == PREF, "thư viện TÊN «Preferences.enl» không phải cửa sổ cài đặt"
    assert _EnMac(tmp_path / THU_VIEN, None).cua_so_chan_ghi() == [], "không đo được thì không kết luận"


# ── ④ CLI `--gan-kho` (đường làn Chrome · gom OA gọi) in lời chỉ việc, mã 2 ───────────────────────────────────────────────

def test_main_gan_kho_bao_cua_so_can_dong(monkeypatch, tmp_path, capsys):
    kho, tv = _kho_tv(tmp_path)

    class _Mo(_EnMac):
        def __init__(self, ung_dung, thu_vien):
            super().__init__(Path(thu_vien), [THU_VIEN, *PREF])

        def dang_mo_dung_thu_vien(self):
            return True

    monkeypatch.setattr(N, "doc_cau_hinh", lambda tep=None: {"thu_vien": str(tv), "ung_dung": "EndNote 2025"})
    monkeypatch.setattr(N, "EndNoteMac", _Mo)
    monkeypatch.setattr(N, "_la_mac", lambda: True)
    ma = N.main(["--gan-kho", "--pmid", "42692059", "--kho-toan-van", str(kho), "--ap-dung", "--chi-khi-dang-mo"])
    ra = capsys.readouterr().out
    assert ma == N.MA_KHONG_CHAY
    assert "Libraries Preferences" in ra and "EndNote™ Preferences" in ra and "đóng" in ra
    assert "--gan-kho --pmid 42692059" in ra, "in đúng lệnh chạy lại cho PMID đang chờ"
    assert "đọc lại ''" not in ra
