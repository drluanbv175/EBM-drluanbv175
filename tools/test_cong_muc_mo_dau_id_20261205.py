#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BH187 (05/12/2026): cổng liêm chính CHẶN CỨNG mục trong items[] không mở đầu bằng khoá `id` (luật 2c).

`split_items` của cổng — và cầu nạp sổ cái hub, build_library, make_derivatives (cùng mốc) — chỉ cắt mục ở `{` ngay sau
là `id:`. Mục khai `pmid`/`doi`/`design` TRƯỚC `id` bị GỘP vào mục đứng trước: vẫn hiện trên trang nhưng mọi luật cấp mục,
sổ cái hub và sản phẩm phái sinh bỏ qua. Ca thật: RoiLoanTuongTacNaoRuot_VanDong_20261129 — 26 mục, cổng thấy 10, PASS
29/11; sổ cái chỉ có 10 thẻ của chủ đề. Phép đếm của luật 2c phải ĐỘC LẬP với bộ tách (cân ngoặc, bỏ qua chuỗi/chú thích).

Chạy CLI thật của cổng trên dashboard tạm; không mạng. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CONG = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
CONG_DARK = REPO / "sync" / "skills" / "dark-analyst" / "tools" / "verify_dashboard.py"
KHUON = ('<html><script>const DATA = { meta: { question: "Chủ đề thử" }, items: [ %s ], '
         'summary: { conclusion: "x", doNow: [], dontDo: [], redFlags: [] } };</script></html>')
A = '{id:"ITEM-01", title:"Bài A", pmid:"12345678"}'
B_DUNG = '{id:"ITEM-02", title:"Bài B", pmid:"23456789"}'
B_GOP = '{pmid:"23456789", doi:"10.1000/xyz", design:"RCT", id:"ITEM-02", title:"Bài B"}'
GOP = "không mở đầu bằng khoá id"
CAT = "đếm cân ngoặc"
CHUA_DO = "CHƯA ĐO ĐƯỢC trên bản này"


def _chay_html(html: str) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "dash.html"
        p.write_text(html, encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", str(CONG), str(p)], capture_output=True, text=True,
                           encoding="utf-8", timeout=120)
        return r.returncode, r.stdout + r.stderr


def _chay(cac_muc: str) -> tuple[int, str]:
    return _chay_html(KHUON % cac_muc)


def _ky_hieu(ra: str, dau: str) -> str:
    """Ký hiệu đầu DÒNG chứa `dau`: «✗» là lỗi cứng (chặn), «⚠» là cảnh báo. Fixture thiếu trường nên cổng đã có lỗi
    khác ⇒ mã thoát khác 0 KHÔNG chứng minh luật 2c chặn — phải đọc ký hiệu của chính dòng luật 2c."""
    for ln in ra.splitlines():
        if dau in ln:
            return ln.strip()[:1]
    return ""


def _dong(ra: str) -> str:
    """Đúng DÒNG lỗi của luật 2c (không tràn sang dòng lỗi kế tiếp)."""
    return ra.split(GOP, 1)[1].split("\n", 1)[0]


def _nap():
    spec = importlib.util.spec_from_file_location("_vd_bh187", CONG)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class CongChanMucKhongMoDauBangId(unittest.TestCase):
    def setUp(self):
        if not CONG.exists():
            self.skipTest("⚪ không có verify_dashboard.py ở cây này")

    def test_hai_ban_cong_trung_byte(self):
        self.assertEqual(CONG.read_bytes(), CONG_DARK.read_bytes(), "luật «4 bản đồng bộ byte»: hai bản git lệch")

    def test_muc_khai_pmid_truoc_id_bi_chan_va_neu_ten(self):
        ma, ra = _chay(A + ", " + B_GOP)
        self.assertIn(GOP, ra)
        self.assertIn("ITEM-02", _dong(ra))
        self.assertNotIn("ITEM-01", _dong(ra))
        self.assertEqual(_ky_hieu(ra, GOP), "✗", "luật 2c phải là LỖI CỨNG, không phải cảnh báo")
        self.assertNotEqual(ma, 0)

    def test_muc_dau_tien_khong_mo_dau_bang_id_cung_bi_chan(self):
        # Mục ĐẦU mảng: split_items bỏ hẳn (không có mục nào đứng trước để gộp vào) — vẫn phải bắt.
        ma, ra = _chay(B_GOP + ", " + A)
        self.assertIn(GOP, ra)
        self.assertIn("ITEM-02", _dong(ra))
        self.assertNotEqual(ma, 0)

    def test_muc_khong_co_id_bi_chan(self):
        ma, ra = _chay(A + ', {title:"Bài không id", pmid:"34567890"}')
        self.assertIn(GOP, ra)
        self.assertIn("mục thứ 2 không có id", ra)
        self.assertEqual(_ky_hieu(ra, GOP), "✗")
        self.assertNotEqual(ma, 0)

    def test_doi_tuong_con_mo_dau_id_long_trong_muc_bi_chan(self):
        ma, ra = _chay('{id:"ITEM-01", title:"Bài A", ketcuc:[{id:"O1", ten:"tử vong"}], pmid:"12345678"}')
        self.assertIn(CAT, ra)
        self.assertEqual(_ky_hieu(ra, CAT), "✗", "bộ tách cắt thừa phải là LỖI CỨNG")
        self.assertNotEqual(ma, 0)

    def test_muc_dung_khuon_khong_bao_oan(self):
        _, ra = _chay(A + ", " + B_DUNG)
        self.assertNotIn(GOP, ra)
        self.assertNotIn(CAT, ra)
        self.assertNotIn(CHUA_DO, ra)

    def test_ngoac_trong_chuoi_va_chu_thich_khong_lam_lech_dem(self):
        muc = ('{id:"ITEM-01", title:"Bài A } có ngoặc { lạ", note:\'trích "{" và `}`\', pmid:"12345678"}, '
               '// ghi chú có ngoặc { không đóng\n'
               '/* thêm } ngoặc */ ' + B_DUNG)
        _, ra = _chay(muc)
        self.assertNotIn(GOP, ra)
        self.assertNotIn(CAT, ra)

    def test_khoa_items_long_trong_meta_khong_lam_lac_phep_dem(self):
        html = ('<html><script>const DATA = { meta: { question: "Chủ đề thử", items: [{ten:"x"}] }, '
                'items: [ %s ], summary: { conclusion: "x", doNow: [], dontDo: [], redFlags: [] } };'
                '</script></html>') % (A + ", " + B_DUNG)
        _, ra = _chay_html(html)
        self.assertNotIn(GOP, ra)
        self.assertNotIn(CAT, ra)

    def test_muc_khoa_nhay_chi_bao_o_luat_2b_khong_bao_trung(self):
        _, ra = _chay(A + ', {"id": "ITEM-02", "title": "Bài B"}')
        self.assertIn("khoá có nháy", ra)
        self.assertNotIn(GOP, ra)
        self.assertNotIn(CAT, ra)

    def test_khoi_bi_cat_la_chua_do_duoc_khong_phai_dat(self):
        # Không có mốc «HẾT KHỐI DATA» ⇒ cổng chỉ lấy 60.000 ký tự đầu; mảng items chưa đóng ⇒ «chưa đo được».
        dai = '{id:"ITEM-01", title:"Bài A", note:"%s", pmid:"12345678"}' % ("x" * 70000)
        _, ra = _chay(dai + ", " + B_DUNG)
        self.assertIn(CHUA_DO, ra)
        self.assertEqual(_ky_hieu(ra, CHUA_DO), "⚠", "«chưa đo được» là cảnh báo — không đỏ giả, không xanh giả")
        self.assertNotIn(GOP, ra)


class PhepDemDocLapVoiBoTach(unittest.TestCase):
    def setUp(self):
        if not CONG.exists():
            self.skipTest("⚪ không có verify_dashboard.py ở cây này")
        self.vd = _nap()

    def test_dem_dung_so_muc_va_vi_tri_id(self):
        data = (KHUON % (A + ", " + B_GOP)).split("<script>", 1)[1]
        ds, dong = self.vd.muc_theo_ngoac(data)
        self.assertTrue(dong)
        self.assertEqual([(m[0], m[1]) for m in ds], [("ITEM-01", True), ("ITEM-02", False)])
        self.assertEqual(len(self.vd.split_items(data)), 1, "bộ tách cũ gộp ITEM-02 vào ITEM-01 — tiền đề của luật 2c")

    def test_khong_co_items_tra_none(self):
        ds, dong = self.vd.muc_theo_ngoac('const DATA = { meta: { kind: "cong-cu" }, summary: {} };')
        self.assertIsNone(ds)
        self.assertTrue(dong)

    def test_chuoi_co_nhay_thoat_khong_lam_lech(self):
        data = 'const DATA = { items: [ {id:"ITEM-01", title:"a \\" } b"}, {id:\'ITEM-02\', t:\'c \\\' { d\'} ] };'
        ds, dong = self.vd.muc_theo_ngoac(data)
        self.assertTrue(dong)
        self.assertEqual([m[0] for m in ds], ["ITEM-01", "ITEM-02"])


if __name__ == "__main__":
    unittest.main()
