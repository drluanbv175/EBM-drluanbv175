#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cổng verify_dashboard.py: item khai NHIỀU phiên bản ở phần đầu dateVersion ≠ «nhầm phiên bản» (16/12/2026).

VÌ SAO CÓ. Đo 16/12/2026 trên bản nối tiếp ĐTĐ típ 2 (`_20261216`): ITEM-13 (thử nghiệm 4-T) gom hai bài của CÙNG thử nghiệm
— PMID 17890232 (2007) và 19850703 (2009) — với `dateVersion:'2007-10; 2009-10'`. Luật «đúng họ guideline, sai phiên bản/năm»
chỉ đọc năm ĐẦU TIÊN (`_year_of`) nên `--online --strict-sources` báo LỖI CỨNG cho bài 2009 dù chính item đã khai 2009.

Sửa: so năm PubMed thật với TẬP năm phiên bản khai (`_nam_phien_ban_khai`) — năm đầu tiên của cả chuỗi (hành vi cũ, luôn
giữ) + mọi năm ở PHẦN ĐẦU chuỗi (trước «(» và trước ghi chú « — »), bỏ ngày dd/mm/yyyy · mm/yyyy. KHÔNG nhận năm ở phần sau:
đo cùng ngày trên 145 dashboard hiện hành, phần sau chứa «thay bản BSR 2017/2018», «bản trước 2019», «đã kiểm phiên bản
07/11/2026», «tìm y văn tới 11/2024» — nhận các năm đó sẽ để lọt đúng lỗi trích nhầm bản cũ mà luật này bắt.

Chạy main() thật của cổng trên dashboard tạm; PubMed giả lập, mọi lối mạng bị chặn. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
CONG = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
CONG_DARK = REPO / "sync" / "skills" / "dark-analyst" / "tools" / "verify_dashboard.py"
KHUON = ('<html><script>const DATA = { meta: { question: "Chủ đề thử" }, items: [ %s ], '
         'summary: { conclusion: "x", doNow: [], dontDo: [], redFlags: [] } };</script></html>')
NHAM = "NGHI TRÍCH DẪN NHẦM PHIÊN BẢN"
TIEU_DE = "Addition of biphasic, prandial, or basal insulin to oral therapy in type 2 diabetes"


def _nap():
    spec = importlib.util.spec_from_file_location("_vd_nam_phien_ban", CONG)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_vd_nam_phien_ban"] = m
    spec.loader.exec_module(m)
    return m


vd = _nap() if CONG.exists() else None


def _muc(date_version: str, pmid: str = "19850703") -> str:
    return ('{id:"ITEM-13", title:"%s", pmid:"%s", dateVersion:%r, gradeLevel:"high", decision:"consider", '
            'references:["%s. N Engl J Med. PMID %s."]}' % (TIEU_DE, pmid, date_version, TIEU_DE, pmid))


def _chan_mang(*_a, **_k):
    raise AssertionError("test không được gọi mạng thật")


def _chay(date_version: str, nam_pubmed: str) -> str:
    """Chạy `verify_dashboard.py <tệp> --online` trong tiến trình; trả toàn bộ đầu ra."""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "dash.html"
        p.write_text(KHUON % _muc(date_version), encoding="utf-8")
        ra = io.StringIO()
        with mock.patch.object(vd, "verify_pmid_online", return_value=(True, TIEU_DE, nam_pubmed)), \
                mock.patch.object(vd, "source_urlopen", _chan_mang), \
                mock.patch.object(sys, "argv", ["verify_dashboard.py", str(p), "--online"]), \
                contextlib.redirect_stdout(ra), contextlib.redirect_stderr(ra):
            try:
                vd.main()
            except SystemExit:
                pass
        return ra.getvalue()


class TapNamPhienBanKhai(unittest.TestCase):
    def setUp(self):
        if vd is None:
            self.skipTest("⚪ không có verify_dashboard.py ở cây này")

    def test_hai_ban_cong_trung_byte(self):
        self.assertEqual(CONG.read_bytes(), CONG_DARK.read_bytes(), "luật «4 bản đồng bộ byte»: hai bản git lệch")

    def test_danh_sach_o_phan_dau_duoc_nhan_het(self):
        self.assertEqual(vd._nam_phien_ban_khai("2007-10; 2009-10"), [2007, 2009])
        self.assertEqual(vd._nam_phien_ban_khai("ESC 2024-08 · ACC/AHA 2023-11"), [2024, 2023])
        self.assertEqual(vd._nam_phien_ban_khai("2011–2012"), [2011, 2012])

    def test_nam_sau_ngoac_va_sau_gach_dai_khong_tinh(self):
        self.assertEqual(vd._nam_phien_ban_khai(
            "2026-06 (thay bản BSR 2017/2018) — đã kiểm phiên bản 07/11/2026 là bản mới nhất"), [2026])
        self.assertEqual(vd._nam_phien_ban_khai(
            "2020-12 — đã kiểm phiên bản 07/11/2026: chưa có bản thay thế"), [2020])
        self.assertEqual(vd._nam_phien_ban_khai(
            "Bản cập nhật 2023 (bản trước 2019) — đã kiểm phiên bản 06/11/2026"), [2023])
        self.assertEqual(vd._nam_phien_ban_khai("2025-10 (tìm y văn tới 11/2024; nâng từ S1 lên S3)"), [2025])

    def test_ngay_kiem_o_phan_dau_khong_tinh(self):
        self.assertEqual(vd._nam_phien_ban_khai("2019 tìm tới 01/2016"), [2019])

    def test_nam_dau_tien_cua_ca_chuoi_luon_giu(self):
        # Phần đầu không có năm ⇒ vẫn so với năm đầu tiên như hành vi cũ (không nới thành «không kiểm»).
        self.assertEqual(vd._nam_phien_ban_khai("Cập nhật (2023)"), [2023])
        self.assertEqual(vd._nam_phien_ban_khai(""), [])
        self.assertEqual(vd._nam_phien_ban_khai(None), [])


class CongSoNamPubMedVoiTapNamKhai(unittest.TestCase):
    def setUp(self):
        if vd is None:
            self.skipTest("⚪ không có verify_dashboard.py ở cây này")

    def test_bai_2009_trong_item_khai_2007_va_2009_khong_bao_nham(self):
        ra = _chay("2007-10; 2009-10", "2009 Oct 22")
        self.assertIn("PMID 19850703 ✓", ra, "PMID giả lập phải được cổng nhận là phân giải được")
        self.assertNotIn(NHAM, ra)

    def test_item_chi_khai_2007_ma_bai_2009_van_bao_nham(self):
        ra = _chay("2007-10", "2009 Oct 22")
        self.assertIn(NHAM, ra)
        self.assertIn("ITEM-13", ra.split(NHAM, 1)[0].rsplit("\n", 1)[-1])

    def test_trich_ban_bi_thay_neu_trong_ngoac_van_bao_nham(self):
        ra = _chay("2026-06 (thay bản BSR 2017/2018) — đã kiểm phiên bản 07/11/2026", "2017")
        self.assertIn(NHAM, ra)

    def test_nam_kiem_phien_ban_khong_che_bai_moi_khac_phien_ban(self):
        ra = _chay("2020-12 — đã kiểm phiên bản 07/11/2026: chưa có bản thay thế", "2026 Mar")
        self.assertIn(NHAM, ra)


if __name__ == "__main__":
    unittest.main()
