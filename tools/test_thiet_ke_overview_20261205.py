#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đơn vị `thiet_ke` và luật «overview ≠ SR» của công cụ thẩm định trong phiên (05/12/2026).

Chip việc 05/12/2026 «Sửa nhãn thiết kế ITEM-09 đau đầu (overview)»: PMID 24865446 là «overview of Cochrane reviews» nhưng
dashboard gắn `design:'Meta'`. Sửa qua BẢN NỐI TIẾP, chỉ trường `design` (+ nối `flag`), KHÔNG đổi decision/gradeLevel/gradeSource;
nhãn mới phải thuộc bảng họ THẬT của cổng (`verify_dashboard.DESIGN_FAMILIES`), có trích NGUYÊN VĂN ≤ 15 từ làm căn cứ; AMSTAR-2
(công cụ cho tổng quan hệ thống gồm nghiên cứu gốc — Shea 2017) bị từ chối trên overview/umbrella review.

Ngoại tuyến, dữ liệu giả (không PII). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_sp = importlib.util.spec_from_file_location("tdtp_tk_test", REPO / "tools" / "tham_dinh_trong_phien.py")
T = importlib.util.module_from_spec(_sp)
sys.modules["tdtp_tk_test"] = T
_sp.loader.exec_module(T)
CONG = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
_sv = importlib.util.spec_from_file_location("vd_tk_test", CONG)
VD = importlib.util.module_from_spec(_sv)
sys.modules["vd_tk_test"] = VD
_sv.loader.exec_module(VD)

TEN = "WebDashboard_EBM_Thu_TongQuan_20261101.html"
P_OV, P_SR = "33333333", "44444444"
NHAN_OV = "Tổng quan hệ thống các tổng quan (overview of reviews) — Cochrane"
TV_OV = """<html><body><h1>Drug X (all routes) for acute attacks in adults - an overview of Cochrane reviews</h1>
<p>Background. This overview summarises the evidence from four Cochrane reviews of drug X given by different routes.</p>
<p>We included only Cochrane systematic reviews; individual trials were not searched for separately in this overview.</p>
</body></html>"""
TV_SR = """<html><body><h1>Drug Y for prevention in adults: a systematic review and meta-analysis</h1>
<p>We searched MEDLINE, Embase and CENTRAL for randomised trials; two review authors independently selected studies.</p>
<p>Risk of bias was assessed with the Cochrane tool and results pooled with a random-effects model in this review.</p>
</body></html>"""
KHUON = """<!doctype html><html><head><title>x</title></head><body><script>
const DATA = {
  meta: {eyebrow:'Cập nhật chứng cứ · bản 01/11/2026', updated:'2026-11-01', question:'Câu hỏi thử'},
  standards: {searchSources:['PubMed']},
  items: [
    {id:'ITEM-01', title:'Thuốc X cắt cơn (Cochrane SR)', pmid:'%s', design:'Meta', decision:'apply', gradeLevel:'high',
     gradeSource:'Cochrane', source:'Cochrane Database Syst Rev 2014', flag:null},
    {id:'ITEM-02', title:'Thuốc Y dự phòng', pmid:'%s', design:'Meta', decision:'consider', gradeLevel:'moderate',
     flag:'[CẦN KIỂM CHỨNG] cũ'}
  ],
  summary: {conclusion:'Kết luận.', doNow:[], dontDo:[], redFlags:[]}
};
</script><p>Cần bác sĩ kiểm chứng</p></body></html>""" % (P_OV, P_SR)


def _tk(**them) -> dict:
    dv = {"dash": TEN, "item": "ITEM-01", "cong_cu": "thiet_ke", "tep": "PMID-%s_CHR.html" % P_OV, "design_cu": "Meta",
          "design_moi": NHAN_OV, "trich": "an overview of Cochrane reviews", "vi_tri": "tên bài",
          "ly_do": "Bài tự gọi là overview of Cochrane reviews — đơn vị gộp là tổng quan Cochrane, không phải thử nghiệm"}
    dv.update(them)
    return dv


def _amstar(item: str, pmid: str) -> dict:
    muc = {str(i): {"tra_loi": "khong", "trich": ""} for i in range(1, 17)}
    return {"dash": TEN, "item": item, "cong_cu": "amstar2", "tep": "PMID-%s_CHR.html" % pmid, "muc": muc}


class _Kho:
    def __init__(self):
        self.td = tempfile.TemporaryDirectory()
        self.d = Path(self.td.name)
        (self.d / "toan_van_oa").mkdir()
        (self.d / "tools").mkdir()
        (self.d / "toan_van_oa" / ("PMID-%s_CHR.html" % P_OV)).write_text(TV_OV, encoding="utf-8")
        (self.d / "toan_van_oa" / ("PMID-%s_CHR.html" % P_SR)).write_text(TV_SR, encoding="utf-8")
        # Cổng giả: design_khong_nhan_dien lấy từ cổng THẬT (bảng họ là hợp đồng); kho toàn văn coi như đủ.
        (self.d / "tools" / "verify_dashboard.py").write_text(
            "import importlib.util, sys\n"
            "_s = importlib.util.spec_from_file_location('vd_that_tk', %r)\n"
            "_m = importlib.util.module_from_spec(_s); sys.modules['vd_that_tk'] = _m; _s.loader.exec_module(_m)\n"
            "design_khong_nhan_dien = _m.design_khong_nhan_dien\n"
            "def co_toan_van_trong_kho(pmid, kho, bac_si_da_doc=None):\n    return True\n" % str(CONG), encoding="utf-8")
        (self.d / TEN).write_text(KHUON, encoding="utf-8")

    def chay(self, don_vi: list, *them) -> tuple[int, str]:
        p = self.d / "kq.json"
        p.write_text(json.dumps({"nguoi_danh_gia": "Máy thử", "don_vi": don_vi}, ensure_ascii=False), encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ma = T.main(["ap-dung", "--dash", str(self.d), "--ket-qua", str(p), "--ngay", "20261205", *them])
        return ma, buf.getvalue()

    def kiem(self, dv: dict) -> dict:
        data = T._xo().doc_dashboard(self.d / TEN)[0]
        return T.kiem_don_vi(dv, self.d / "toan_van_oa", lambda _t: data)

    def doc(self, ten: str) -> dict:
        return T._xo().doc_dashboard(self.d / ten)[0]


class TestNhanDienOverview(unittest.TestCase):
    def test_cum_overview_umbrella(self):
        for c in ("Sumatriptan for acute migraine attacks in adults - overview of Cochrane reviews",
                  "an Overview of Systematic Reviews", "an umbrella review of systematic reviews", "Umbrella Review",
                  "a review of systematic reviews", "Tổng quan hệ thống các tổng quan (overview of reviews)",
                  "overview of systematic reviews and meta-analyses"[:34] + " reviews"):
            self.assertTrue(T.la_overview(c), c)

    def test_khong_nham_sr_thuong(self):
        for c in ("Drug Y for prevention: a systematic review and meta-analysis", "Cochrane review", "Meta",
                  "A brief overview of the evidence", "narrative review", "Tổng quan hệ thống và phân tích gộp", None):
            self.assertFalse(T.la_overview(c), c)

    def test_nhan_moi_thuoc_bang_ho_that_cua_cong(self):
        self.assertFalse(VD.design_khong_nhan_dien(NHAN_OV))
        self.assertFalse(VD.design_khong_nhan_dien("Tổng quan hệ thống các tổng quan (umbrella review)"))
        self.assertTrue(VD.design_khong_nhan_dien("Tổng quan các tổng quan (overview of reviews)"))


class TestKiemThietKe(unittest.TestCase):
    def setUp(self):
        self.k = _Kho()

    def tearDown(self):
        self.k.td.cleanup()

    def test_hop_le(self):
        r = self.k.kiem(_tk())
        self.assertEqual((r["dat"], r["loi"]), (True, []))
        self.assertEqual(r["tinh"]["design_moi"], NHAN_OV)

    def test_design_cu_phai_khop_nhan_dang_co(self):
        r = self.k.kiem(_tk(design_cu="RCT"))
        self.assertTrue(any("không khớp nhãn đang có" in x for x in r["loi"]), r)

    def test_nhan_moi_ngoai_bang_ho_bi_chan(self):
        r = self.k.kiem(_tk(design_moi="Tổng quan các tổng quan (overview of reviews)"))
        self.assertTrue(any("ngoài bảng họ" in x for x in r["loi"]), r)

    def test_nhan_moi_trung_nhan_cu_hoac_rong(self):
        self.assertTrue(any("trùng nhãn" in x for x in self.k.kiem(_tk(design_moi="Meta"))["loi"]))
        self.assertTrue(any("thiếu design_moi" in x for x in self.k.kiem(_tk(design_moi="  "))["loi"]))

    def test_trich_phai_co_nguyen_van(self):
        self.assertTrue(any("trích:" in x for x in self.k.kiem(_tk(trich="an overview of systematic reviews"))["loi"]))
        self.assertTrue(any("trích:" in x for x in self.k.kiem(_tk(trich=""))["loi"]))

    def test_nhan_overview_can_trich_chua_cum_overview(self):
        r = self.k.kiem(_tk(trich="We included only Cochrane systematic reviews"))
        self.assertTrue(any("không chứa cụm overview" in x for x in r["loi"]), r)

    def test_thieu_ly_do(self):
        self.assertTrue(any("thiếu lý do" in x for x in self.k.kiem(_tk(ly_do=" "))["loi"]))

    def test_tep_phai_thuoc_pmid_cua_muc(self):
        r = self.k.kiem(_tk(tep="PMID-%s_CHR.html" % P_SR))
        self.assertFalse(r["dat"])


class TestAmstarTuChoiOverview(unittest.TestCase):
    def setUp(self):
        self.k = _Kho()

    def tearDown(self):
        self.k.td.cleanup()

    def test_overview_bi_tu_choi(self):
        r = self.k.kiem(_amstar("ITEM-01", P_OV))
        self.assertFalse(r["dat"])
        self.assertIn("TỔNG QUAN CÁC TỔNG QUAN", r["loi"][0])

    def test_overview_do_nhan_muc_cung_bi_tu_choi(self):
        """Tiêu đề toàn văn không nói, nhưng nhãn của mục (sau khi sửa) là overview ⇒ vẫn từ chối."""
        data = self.k.doc(TEN)
        data["items"][1]["design"] = "Tổng quan hệ thống các tổng quan (umbrella review)"
        r = T.kiem_don_vi(_amstar("ITEM-02", P_SR), self.k.d / "toan_van_oa", lambda _t: data)
        self.assertFalse(r["dat"])

    def test_sr_thuong_van_cham_duoc(self):
        r = self.k.kiem(_amstar("ITEM-02", P_SR))
        self.assertEqual((r["dat"], r["tinh"]["xep_hang"]), (True, "rat_thap"))


class TestGhiBanNoiTiep(unittest.TestCase):
    def setUp(self):
        self.k = _Kho()

    def tearDown(self):
        self.k.td.cleanup()

    def test_chi_doi_design_va_flag(self):
        ma, out = self.k.chay([_tk()], "--ghi")
        self.assertEqual(ma, 0, out)
        cu, moi = self.k.doc(TEN), self.k.doc(T.ten_noi_tiep(TEN, "20261205"))
        a = moi["items"][0]
        self.assertEqual(a["design"], NHAN_OV)
        self.assertEqual(a["flag"], T.NHAN_THIET_KE % ("05/12/2026", "Meta", NHAN_OV))
        for k in ("decision", "gradeLevel", "gradeSource", "title", "pmid", "source"):
            self.assertEqual(a[k], cu["items"][0][k], k)
        for k in ("rob", "critical_appraisal", "appraisalCompleteness", "effectText"):
            self.assertNotIn(k, a)
        self.assertEqual(moi["items"][1], cu["items"][1])
        html = (self.k.d / T.ten_noi_tiep(TEN, "20261205")).read_text(encoding="utf-8")
        # khoá đã có ⇒ thay TẠI CHỖ giá trị, mục vẫn mở đầu bằng id (bộ tách mục của cổng)
        self.assertRegex(html, r"\{id:'ITEM-01', title:'[^']*', pmid:'33333333', design:\"Tổng quan hệ thống các tổng quan")

    def test_flag_cu_duoc_giu(self):
        dv = _tk(item="ITEM-02", tep="PMID-%s_CHR.html" % P_SR, design_moi="Tổng quan hệ thống và phân tích gộp",
                 trich="a systematic review and meta-analysis", ly_do="Bài là SR + phân tích gộp")
        ma, out = self.k.chay([dv], "--ghi")
        self.assertEqual(ma, 0, out)
        b = self.k.doc(T.ten_noi_tiep(TEN, "20261205"))["items"][1]
        self.assertTrue(b["flag"].startswith("[CẦN KIỂM CHỨNG] cũ · Nhãn thiết kế sửa trong phiên"), b["flag"])

    def test_gop_voi_don_vi_tham_dinh_cung_muc(self):
        """Một đơn vị thiet_ke + một đơn vị thẩm định trên CÙNG mục: cả hai được ghi, flag nối mỗi nhãn đúng một lần."""
        muc = {str(i): {"tra_loi": "khong", "trich": ""} for i in range(1, 17)}
        sr = {"dash": TEN, "item": "ITEM-02", "cong_cu": "amstar2", "tep": "PMID-%s_CHR.html" % P_SR, "muc": muc}
        tk = _tk(item="ITEM-02", tep="PMID-%s_CHR.html" % P_SR, design_moi="Tổng quan hệ thống và phân tích gộp",
                 trich="a systematic review and meta-analysis", ly_do="Bài là SR + phân tích gộp")
        ma, out = self.k.chay([sr, tk], "--ghi")
        self.assertEqual(ma, 0, out)
        b = self.k.doc(T.ten_noi_tiep(TEN, "20261205"))["items"][1]
        self.assertEqual(b["design"], "Tổng quan hệ thống và phân tích gộp")
        self.assertEqual(b["critical_appraisal"]["cong_cu"], "AMSTAR-2")
        self.assertEqual(b["flag"].count("[CẦN KIỂM CHỨNG] cũ"), 1)
        self.assertEqual(b["flag"].count("Thẩm định máy trong phiên"), 1)
        self.assertEqual(b["flag"].count("Nhãn thiết kế sửa trong phiên"), 1)

    def test_hai_don_vi_thiet_ke_cung_muc_chi_nhan_dau(self):
        ma, out = self.k.chay([_tk(), _tk(design_moi="Tổng quan hệ thống (overview of Cochrane reviews)")], "--ghi")
        self.assertEqual(ma, 1, out)
        self.assertIn("hai đơn vị thiet_ke cùng mục", out)

    def test_don_vi_khong_dat_khong_ghi(self):
        ma, out = self.k.chay([_tk(design_cu="RCT")], "--ghi")
        self.assertEqual(ma, 1, out)
        self.assertFalse((self.k.d / T.ten_noi_tiep(TEN, "20261205")).exists())


if __name__ == "__main__":
    unittest.main()
