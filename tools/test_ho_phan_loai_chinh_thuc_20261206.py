#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Họ thiết kế «tiêu chuẩn phân loại / định nghĩa chính thức của hội chuyên ngành» (06/12/2026).

Bác sĩ duyệt Q2 của gói `audit/GOI-QUYET-DINH-P2A-SO-CAI-NHAN-THIET-KE_20261206.md`, nhãn nguyên văn
«B: họ riêng cho phân loại (Recommended)». Gốc vấn đề: luật miễn trừ quy phạm của cổng `verify_dashboard.py` chỉ nhận
design mở đầu bằng Guideline/Nhãn thuốc, nên mục `normativeBasis='official-classification'` bị ép dán nhãn «Guideline — …»
cho cả văn bản TỰ NHẬN không phải hướng dẫn thực hành. Họ mới:
  • được nhận diện (không còn là «design không nhận diện»);
  • được miễn luật gradeLevel CHỈ khi khai `official-classification` trên nguồn 'na' có gradeSource;
  • KHÔNG mở cho Consensus, KHÔNG mở cho khuyến cáo điều trị (`guideline-strong-rec` … bị chặn kèm lý do);
  • mục «Guideline — …» cũ vẫn qua như trước (tương thích ngược).
Đơn vị `thiet_ke` của `tools/tham_dinh_trong_phien.py` đổi nhãn sang họ này phải có trích dẫn chứa cụm phân loại/định nghĩa
và mục phải khai `official-classification`.

Kiểm cả hai bản cổng trong git (nguồn chuẩn + dark-analyst) và tính đồng nhất byte. Ngoại tuyến, dữ liệu giả (không PII).
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import filecmp
import importlib.util
import sys
import unicodedata
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VD_NGUON = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
VD_DARK = REPO / "sync" / "skills" / "dark-analyst" / "tools" / "verify_dashboard.py"


def _nap(ten: str, duong: Path):
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


BAN = {"nguon": _nap("vd_hpl_nguon_20261206", VD_NGUON), "dark": _nap("vd_hpl_dark_20261206", VD_DARK)}
T = _nap("tdtp_hpl_20261206", REPO / "tools" / "tham_dinh_trong_phien.py")

NHAN_ACR = "Tiêu chuẩn phân loại — ACR/EULAR 2010 (hội chuyên ngành)"
NHAN_DN = "Định nghĩa chính thức (hội chuyên ngành) — định nghĩa toàn cầu về bệnh X"
GS = "Văn bản tiêu chuẩn phân loại chính thức của hội — không phân hạng GRADE"
_HOM_NAY = dt.date(2026, 12, 6)
_STANDARDS = ("standards:{frame:'PICO', sourceHierarchy:'guideline > SR', reporting:'PRISMA', "
              "appraisal:'GRADE', currency:'2026-12-01', safety:'có', vietnamFit:'có', "
              "searchSources:['PubMed','Cochrane'], gates:['verify']},")


def _loi(vd, design: str, basis: str | None, grade: str = "na", gs: str = GS, dec: str = "apply") -> list[str]:
    """Lỗi của cổng strict cho MỘT mục giả."""
    nb = "" if basis is None else "normativeBasis:'%s', " % basis
    it = ("{id:'ITEM-01', source:'Nguồn thử', org:'Hội X', dateVersion:'2010', design:%r, gradeLevel:'%s', "
          "gradeSource:%r, %sdecision:'%s', pmid:'20872595', references:['Tác giả. Tiêu đề. PMID 20872595.']}"
          % (design, grade, gs, nb, dec))
    db = "const DATA={meta:{updated:'2026-12-01'}, %s items:[%s]}" % (_STANDARDS, it)
    blk = vd.extract_data_block("<script>%s</script>" % db) or db
    items = vd.split_items(blk)
    assert len(items) == 1, "fixture phải tách đúng 1 item"
    return vd.strict_source_checks(blk, items, today=_HOM_NAY)[0]


class TestDongNhatByte(unittest.TestCase):
    def test_hai_ban_trong_git_giong_byte(self):
        self.assertTrue(filecmp.cmp(VD_NGUON, VD_DARK, shallow=False))


class TestNhanDienHo(unittest.TestCase):
    def test_nhan_dien_nhan_moi(self):
        for vd in BAN.values():
            for d in (NHAN_ACR, NHAN_DN, "Phân loại chính thức (ILAE)", "Classification criteria (ACR/EULAR)",
                      "Official definition — WHF", unicodedata.normalize("NFD", NHAN_ACR)):
                self.assertTrue(vd.la_phan_loai_chinh_thuc(d), d)
            for d in ("Guideline", "Guideline — tiêu chuẩn phân loại ACR/EULAR 2010", "Consensus",
                      "Đồng thuận chuyên gia — định nghĩa", "RCT", "", None):
                self.assertFalse(vd.la_phan_loai_chinh_thuc(d), d)

    def test_khong_con_la_design_khong_nhan_dien(self):
        for vd in BAN.values():
            self.assertFalse(vd.design_khong_nhan_dien(NHAN_ACR))
            self.assertFalse(vd.design_khong_nhan_dien(NHAN_DN))

    def test_tien_to_hai_bang_khop_nhau(self):
        for vd in BAN.values():
            for p in vd.OFFICIAL_CLASSIFICATION_PREFIXES:
                self.assertIn(p, vd.DESIGN_FAMILIES)
                self.assertFalse(p.startswith(vd.CONSENSUS_PREFIXES))


class TestMienTru(unittest.TestCase):
    def test_mien_khi_official_classification(self):
        for vd in BAN.values():
            self.assertEqual(vd.normative_exemption(NHAN_ACR, "na", "official-classification", GS), (True, None))
            self.assertEqual(vd.normative_exemption(NHAN_DN, "na", "official-classification", GS), (True, None))

    def test_loai_quy_pham_khac_bi_chan_kem_ly_do(self):
        for vd in BAN.values():
            for b in ("guideline-strong-rec", "guideline-explicit-criteria", "drug-label", "contraindication", None, "x"):
                duoc, ly_do = vd.normative_exemption(NHAN_ACR, "na", b, GS)
                self.assertFalse(duoc, b)
                self.assertIn("CHỈ được miễn", ly_do or "", b)

    def test_khong_co_nhanh_low_khuyen_cao_manh(self):
        for vd in BAN.values():
            self.assertFalse(vd.normative_exemption(NHAN_ACR, "low", "guideline-strong-rec",
                                                    '"We recommend" — strong recommendation')[0])
            self.assertFalse(vd.normative_exemption(NHAN_ACR, "low", "official-classification", GS)[0])
            self.assertFalse(vd.normative_exemption(NHAN_ACR, "vlow", "official-classification", GS)[0])

    def test_thieu_grade_source(self):
        for vd in BAN.values():
            duoc, ly_do = vd.normative_exemption(NHAN_ACR, "na", "official-classification", "")
            self.assertFalse(duoc)
            self.assertIn("gradeSource", ly_do or "")

    def test_consensus_van_khong_bao_gio_du(self):
        for vd in BAN.values():
            self.assertFalse(vd.normative_exemption("Consensus", "na", "official-classification", GS)[0])
            self.assertFalse(vd.normative_exemption("Đồng thuận chuyên gia — định nghĩa", "na",
                                                    "official-classification", GS)[0])

    def test_tuong_thich_nguoc_guideline(self):
        for vd in BAN.values():
            self.assertTrue(vd.normative_exemption("Guideline — tiêu chuẩn phân loại ACR/EULAR 2010", "na",
                                                   "official-classification", GS)[0])
            self.assertTrue(vd.normative_exemption("Guideline", "low", "guideline-strong-rec",
                                                   '"We recommend" — strong recommendation')[0])


class TestCongStrict(unittest.TestCase):
    def test_apply_qua_cong(self):
        for vd in BAN.values():
            self.assertEqual(_loi(vd, NHAN_ACR, "official-classification"), [])

    def test_apply_khuyen_cao_dieu_tri_bi_chan(self):
        for vd in BAN.values():
            loi = _loi(vd, NHAN_ACR, "guideline-strong-rec")
            self.assertTrue(any("CHỈ được miễn" in e for e in loi), loi)

    def test_khong_khai_quy_pham_bi_chan(self):
        for vd in BAN.values():
            self.assertTrue(any("ITEM-01" in e and "gradeLevel" in e for e in _loi(vd, NHAN_ACR, None)))


VB = T.VanBan(T.chuan_hoa("The 2010 ACR/EULAR classification criteria for rheumatoid arthritis. "
                          "This document is not a clinical practice guideline and does not grade evidence."))


def _dv(**them) -> dict:
    dv = {"cong_cu": "thiet_ke", "design_cu": "Guideline — tiêu chuẩn phân loại ACR/EULAR 2010", "design_moi": NHAN_ACR,
          "trich": "The 2010 ACR/EULAR classification criteria for rheumatoid arthritis",
          "ly_do": "văn bản tự gọi là tiêu chuẩn phân loại, không phải hướng dẫn thực hành"}
    dv.update(them)
    return dv


def _it(nb="official-classification") -> dict:
    return {"id": "ITEM-01", "design": "Guideline — tiêu chuẩn phân loại ACR/EULAR 2010", "normativeBasis": nb,
            "decision": "apply", "gradeLevel": "na"}


class TestDonViThietKe(unittest.TestCase):
    def _kiem(self, dv, it, la_pl="cong"):
        vd = BAN["nguon"]
        f = vd.la_phan_loai_chinh_thuc if la_pl == "cong" else la_pl
        return T.kiem_thiet_ke(dv, VB, it, vd.design_khong_nhan_dien, f)[1]

    def test_dat(self):
        self.assertEqual(self._kiem(_dv(), _it()), [])
        self.assertEqual(self._kiem(_dv(), _it({"loai": "official-classification"})), [])

    def test_trich_khong_co_cum_phan_loai(self):
        loi = self._kiem(_dv(trich="This document is not a clinical practice guideline"), _it())
        self.assertTrue(any("phân loại/định nghĩa" in x for x in loi), loi)

    def test_loai_quy_pham_sai(self):
        for nb in ("guideline-strong-rec", None, {"loai": "drug-label"}):
            loi = self._kiem(_dv(), _it(nb))
            self.assertTrue(any("normativeBasis" in x for x in loi), (nb, loi))

    def test_nhan_cu_ngoai_ho_khong_doi_hoi(self):
        # Nhãn mới không thuộc họ phân loại ⇒ hai chốt mới không áp (chỉ luật cũ).
        dv = _dv(design_moi="Guideline (ACR/EULAR)", trich="This document is not a clinical practice guideline")
        self.assertEqual(self._kiem(dv, _it(None)), [])

    def test_cong_cu_chua_co_ho(self):
        # Cổng bản cũ (không có la_phan_loai_chinh_thuc) ⇒ không áp chốt mới, không vỡ.
        loi = self._kiem(_dv(trich="This document is not a clinical practice guideline"), _it(None), la_pl=None)
        self.assertFalse(any("phân loại/định nghĩa" in x or "normativeBasis" in x for x in loi), loi)


# ───────────── đầu–cuối: kiem_don_vi + ap-dung trên kho giả (chỗ gọi lấy la_phan_loai_chinh_thuc từ CỔNG) ─────────────
TEN = "WebDashboard_EBM_Thu_PhanLoai_20261101.html"
PM = "20872595"
TV = """<html><body><h1>2010 Rheumatoid arthritis classification criteria: an ACR/EULAR collaborative initiative</h1>
<p>The 2010 ACR/EULAR classification criteria for rheumatoid arthritis were developed by a joint working group.</p>
<p>This document is not a clinical practice guideline and does not grade evidence.</p></body></html>"""
KHUON = """<!doctype html><html><head><title>x</title></head><body><script>
const DATA = {
  meta: {eyebrow:'Cập nhật chứng cứ · bản 01/11/2026', updated:'2026-11-01', question:'Câu hỏi thử'},
  standards: {searchSources:['PubMed']},
  items: [
    {id:'ITEM-01', title:'Tiêu chuẩn phân loại bệnh X', pmid:'%s', design:'Guideline — tiêu chuẩn phân loại ACR/EULAR 2010',
     decision:'apply', gradeLevel:'na', normativeBasis:'%s', gradeSource:'Tiêu chuẩn phân loại — không phân hạng GRADE',
     source:'Arthritis Rheum 2010', flag:null}
  ],
  summary: {conclusion:'Kết luận.', doNow:[], dontDo:[], redFlags:[]}
};
</script><p>Cần bác sĩ kiểm chứng</p></body></html>"""


class _Kho:
    def __init__(self, nb: str = "official-classification"):
        import tempfile
        self.td = tempfile.TemporaryDirectory()
        self.d = Path(self.td.name)
        (self.d / "toan_van_oa").mkdir()
        (self.d / "tools").mkdir()
        (self.d / "toan_van_oa" / ("PMID-%s_CHR.html" % PM)).write_text(TV, encoding="utf-8")
        # Cổng giả bọc cổng THẬT: hai hàm bảng họ là hợp đồng; kho toàn văn coi như đủ.
        (self.d / "tools" / "verify_dashboard.py").write_text(
            "import importlib.util, sys\n"
            "_s = importlib.util.spec_from_file_location('vd_that_hpl', %r)\n"
            "_m = importlib.util.module_from_spec(_s); sys.modules['vd_that_hpl'] = _m; _s.loader.exec_module(_m)\n"
            "design_khong_nhan_dien = _m.design_khong_nhan_dien\n"
            "la_phan_loai_chinh_thuc = _m.la_phan_loai_chinh_thuc\n"
            "def co_toan_van_trong_kho(pmid, kho, bac_si_da_doc=None):\n    return True\n" % str(VD_NGUON),
            encoding="utf-8")
        (self.d / TEN).write_text(KHUON % (PM, nb), encoding="utf-8")

    def kiem(self, dv: dict) -> dict:
        data = T._xo().doc_dashboard(self.d / TEN)[0]
        return T.kiem_don_vi(dv, self.d / "toan_van_oa", lambda _t: data)


def _dv_kho(**them) -> dict:
    dv = _dv(dash=TEN, item="ITEM-01", tep="PMID-%s_CHR.html" % PM, vi_tri="tên bài")
    dv.update(them)
    return dv


class TestDauCuoi(unittest.TestCase):
    def test_kiem_dat(self):
        k = _Kho()
        try:
            r = k.kiem(_dv_kho())
            self.assertEqual((r["dat"], r["loi"]), (True, []))
        finally:
            k.td.cleanup()

    def test_kiem_chan_trich_khong_co_cum(self):
        k = _Kho()
        try:
            r = k.kiem(_dv_kho(trich="This document is not a clinical practice guideline"))
            self.assertFalse(r["dat"])
            self.assertTrue(any("phân loại/định nghĩa" in x for x in r["loi"]), r)
        finally:
            k.td.cleanup()

    def test_kiem_chan_loai_quy_pham_sai(self):
        k = _Kho("guideline-strong-rec")
        try:
            r = k.kiem(_dv_kho())
            self.assertFalse(r["dat"])
            self.assertTrue(any("normativeBasis" in x for x in r["loi"]), r)
        finally:
            k.td.cleanup()


if __name__ == "__main__":
    unittest.main()
