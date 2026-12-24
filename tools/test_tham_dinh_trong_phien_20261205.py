#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Thí điểm T (05/12/2026): công cụ THẨM ĐỊNH TRONG PHIÊN — phần tất định phải bắt đúng lỗi, ghi đúng chỗ.

Bác sĩ dặn 05/12/2026: «Chỉ chạy API Claude khi các công cụ khác không thể thực hiện được tác vụ» ⇒ thẩm định do phiên làm,
Python kiểm: trích dẫn NGUYÊN VĂN ≤ 15 từ, mã miền hợp lệ, mức tổng thể RoB 2 đúng thuật toán (kể cả miền S của thử nghiệm bắt
chéo), xếp AMSTAR-2 theo Shea 2017, điểm miền AGREE II, ARR/NNT tính từ số có trong toàn văn, EtD đủ 12 khoá và con số có trong
DATA; bản nối tiếp chỉ đổi đúng trường định đổi (mục phải mở đầu bằng `id`), không đụng decision/gradeLevel.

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
_sp = importlib.util.spec_from_file_location("tdtp_test", REPO / "tools" / "tham_dinh_trong_phien.py")
T = importlib.util.module_from_spec(_sp)
sys.modules["tdtp_test"] = T
_sp.loader.exec_module(T)

TEN = "WebDashboard_EBM_Thu_ChuDe_20261101.html"
PMID = "11111111"
TOAN_VAN = """<html><body>
<p>In this double-blind trial, we randomly assigned 4187 patients to drug A and 4212 patients to drug B in total.</p>
<p>Patients were assigned with the use of a computerized randomization system involving concealed study-group assignments.</p>
<p>The primary outcome had occurred in 914 patients (21.8%) in the drug A group and 1117 patients (26.5%) in the drug B group.</p>
<p>Adjudication of these outcomes was carried out in a blinded fashion by a committee according to prespecified criteria.</p>
<p>Eleven patients were lost to follow-up, and their data were censored at the last contact with the trial team.</p>
<p>The trial was registered with ClinicalTrials.gov number, NCT01035255, before the first patient was enrolled anywhere.</p>
<p>Treatment order effects were absent; the terms for attack order were not significant in the logistic model used.</p>
</body></html>"""
KHUON = """<!doctype html><html><head><title>x</title></head><body><script>
// khối dữ liệu
const DATA = {
  meta: {eyebrow:'Cập nhật chứng cứ · bản 01/11/2026', updated:'2026-11-01', question:'Câu hỏi: thử {a, b}'},
  standards: {searchSources:['PubMed']},
  items: [
    {id:'ITEM-01', title:'Thuốc A, {liều} "chuẩn"', pmid:'%s', design:'RCT', decision:'apply', gradeLevel:'high',
     effect:{measure:'HR', hr:0.80, lo:0.73, hi:0.87, ci:'0.73–0.87', favors:true}, flag:null},
    {id:'ITEM-02', title:'Hướng dẫn B // không phải chú thích', pmid:'22222222', design:'Guideline', decision:'apply',
     gradeLevel:'na', effectText:'Có sẵn', flag:'[CẦN KIỂM CHỨNG] cũ'}
  ],
  summary: {conclusion:'Kết luận 21,8 và 26,5.', doNow:['Làm 4187'], dontDo:[], redFlags:[]}
};
/* HẾT KHỐI DATA */
</script><p>Cần bác sĩ kiểm chứng</p></body></html>""" % PMID


def _rob(muc: dict, tong: str, **them) -> dict:
    trich = {"D1": "computerized randomization system involving concealed study-group assignments",
             "D2": "In this double-blind trial, we randomly assigned 4187 patients",
             "D3": "were lost to follow-up, and their data were censored at the last contact",
             "D4": "Adjudication of these outcomes was carried out in a blinded fashion",
             "D5": "ClinicalTrials.gov number, NCT01035255",
             "DS": "the terms for attack order were not significant"}
    dv = {"dash": TEN, "item": "ITEM-01", "cong_cu": "rob2", "tep": "PMID-%s_CHR.html" % PMID,
          "mien": {k: {"muc": v, "ly_do": "lý do", "trich": trich[k], "vi_tri": "§1"} for k, v in muc.items()},
          "tong_the": {"muc": tong, "ly_do": "tổng"}}
    dv.update(them)
    return dv


LLLLL = {"D1": "l", "D2": "l", "D3": "l", "D4": "l", "D5": "l"}
K11 = {"ket_cuc": "kết cục chính", "thoi_gian": "27 tháng", "vi_tri": "§3",
       "can_thiep": {"bien_co": 914, "n": 4187, "ty_le_pct": 21.8}, "chung": {"bien_co": 1117, "n": 4212, "ty_le_pct": 26.5},
       "trich": "The primary outcome had occurred in 914 patients (21.8%)"}


class _Kho:
    """Thư mục EBM-Dashboards giả: dashboard + kho toàn văn + cổng giả (co_toan_van_trong_kho đọc tệp danh sách)."""

    def __init__(self, co_toan_van=(PMID,)):
        self.td = tempfile.TemporaryDirectory()
        self.d = Path(self.td.name)
        (self.d / "toan_van_oa").mkdir()
        (self.d / "tools").mkdir()
        (self.d / "toan_van_oa" / ("PMID-%s_CHR.html" % PMID)).write_text(TOAN_VAN, encoding="utf-8")
        (self.d / "da_doc.json").write_text(json.dumps(list(co_toan_van)), encoding="utf-8")
        (self.d / "tools" / "verify_dashboard.py").write_text(
            "import json\nfrom pathlib import Path\n"
            "def co_toan_van_trong_kho(pmid, kho, bac_si_da_doc=None):\n"
            "    return str(pmid) in json.loads((Path(kho).parent / 'da_doc.json').read_text())\n", encoding="utf-8")
        (self.d / TEN).write_text(KHUON, encoding="utf-8")

    def ket_qua(self, don_vi: list) -> Path:
        p = self.d / "kq.json"
        p.write_text(json.dumps({"nguoi_danh_gia": "Máy thử", "don_vi": don_vi}, ensure_ascii=False), encoding="utf-8")
        return p

    def chay(self, *argv) -> tuple[int, str]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ma = T.main(list(argv))
        return ma, buf.getvalue()

    def doc(self, ten: str) -> dict:
        return T._xo().doc_dashboard(self.d / ten)[0]

    def dong(self):
        self.td.cleanup()


class TrichNguyenVan(unittest.TestCase):
    def test_khop_ca_khi_pdf_tach_chu(self):
        vb = T.VanBan(T.chuan_hoa("Data collection T wo review authors independently ar ti- cles were read"))
        self.assertIsNone(T.kiem_trich("Two review authors independently", vb, True))
        self.assertIsNone(T.kiem_trich("articles were read", vb, True))

    def test_tu_choi_chu_khong_co(self):
        vb = T.VanBan(T.chuan_hoa("Two review authors independently assessed quality"))
        self.assertIn("không có nguyên văn", T.kiem_trich("Three review authors independently", vb, True))

    def test_qua_15_tu_bi_chan(self):
        cau = " ".join(["word"] * 16)
        vb = T.VanBan(T.chuan_hoa(cau))
        self.assertIn("16 từ", T.kiem_trich(cau, vb, True))
        self.assertIsNone(T.kiem_trich(" ".join(["word"] * 15), vb, True))

    def test_trich_rong_chi_khi_khong_bat_buoc(self):
        vb = T.VanBan("abc")
        self.assertEqual(T.kiem_trich("", vb, True), "thiếu trích dẫn")
        self.assertIsNone(T.kiem_trich("", vb, False))

    def test_dau_nhay_gach_chu_ghep(self):
        vb = T.VanBan(T.chuan_hoa("We used L\u2019Abb\u00e9 plots \u2014 a \ufb01xed-effect model"))
        self.assertIsNone(T.kiem_trich("L'Abbé plots - a fixed-effect model", vb, True))


class ConSo(unittest.TestCase):
    def test_so_nguyen_co_dau_ngan_cach(self):
        for vb in ("assigned 4187 patients", "assigned 4,187 patients", "assigned 4 187 patients"):
            self.assertTrue(T.so_co_trong(4187, T.chuan_hoa(vb)), vb)
        for vb in ("assigned 14187 patients", "value 4187.5 here", "value 41870"):
            self.assertFalse(T.so_co_trong(4187, T.chuan_hoa(vb)), vb)

    def test_so_thap_phan_cham_va_phay(self):
        self.assertTrue(T.so_co_trong(21.8, "occurred (21.8%)"))
        self.assertTrue(T.so_co_trong(21.8, "occurred (21,8%)"))
        self.assertFalse(T.so_co_trong(21.8, "occurred (121.8%)"))
        self.assertFalse(T.so_co_trong(True, "1"))

    def test_arr_nnt_tu_so_bien_co(self):
        vb = T.chuan_hoa(TOAN_VAN)
        t, loi = T.tinh_tuyet_doi(K11, vb)
        self.assertEqual(loi, [])
        self.assertEqual(t, {"ty_le_can_thiep_pct": 21.83, "ty_le_chung_pct": 26.52, "arr_diem_pct": 4.69, "nnt": 22})

    def test_so_khong_co_trong_toan_van(self):
        k = json.loads(json.dumps(K11))
        k["can_thiep"]["bien_co"] = 915
        _, loi = T.tinh_tuyet_doi(k, T.chuan_hoa(TOAN_VAN))
        self.assertTrue(any("915" in x for x in loi), loi)

    def test_ty_le_lech_so_bien_co(self):
        k = json.loads(json.dumps(K11))
        k["can_thiep"]["ty_le_pct"] = 26.5
        _, loi = T.tinh_tuyet_doi(k, T.chuan_hoa(TOAN_VAN))
        self.assertTrue(any("lệch" in x for x in loi), loi)

    def test_nnh_khi_can_thiep_hai_hon(self):
        k = {"can_thiep": {"ty_le_pct": 26.5}, "chung": {"ty_le_pct": 21.8}}
        t, loi = T.tinh_tuyet_doi(k, T.chuan_hoa(TOAN_VAN))
        self.assertEqual(loi, [])
        self.assertEqual(t["nnh"], 22)
        self.assertNotIn("nnt", t)

    def test_cau_tuyet_doi_nhan_dien_duoc(self):
        t, _ = T.tinh_tuyet_doi(K11, T.chuan_hoa(TOAN_VAN))
        cau = T.chu_tuyet_doi(K11, t)
        self.assertIn("21,8% so với 26,5%", cau)
        self.assertIn("chênh 4,7 điểm phần trăm; NNT 22, nghĩa là điều trị khoảng 22 người để tránh cho một người", cau)
        self.assertTrue(cau.endswith("(Máy tính từ số liệu trong bài, chưa qua người kiểm.)"))
        dc = T._nap("dc", REPO / "tools" / "obsidian_dong_chay.py")
        self.assertEqual(dc.loai_hieu_so({"measure": "HR", "hr": 0.8}, cau), "tuyet_doi")


class XepHang(unittest.TestCase):
    def test_tong_the_rob2(self):
        self.assertEqual(T.tong_the_rob2(dict.fromkeys(LLLLL, {"muc": "l"}))[0], {"l"})
        m = {k: {"muc": "l"} for k in LLLLL}
        m["D3"] = {"muc": "s"}
        self.assertEqual(T.tong_the_rob2(m)[0], {"s", "h"})
        m["D5"] = {"muc": "h"}
        self.assertEqual(T.tong_the_rob2(m)[0], {"h"})

    def test_rob2_bat_cheo_tinh_ca_mien_s(self):
        m = {k: {"muc": "l"} for k in T.TEN_MIEN_ROB_CHEO}
        m["DS"] = {"muc": "h"}
        self.assertEqual(T.tong_the_rob2(m, T.TEN_MIEN_ROB_CHEO)[0], {"h"})
        self.assertEqual(T.tong_the_rob2(m)[0], {"l"})  # song song: miền S không tính

    def test_kiem_rob2(self):
        vb = T.VanBan(T.chuan_hoa(TOAN_VAN))
        self.assertEqual(T.kiem_rob2(_rob(LLLLL, "l"), vb)[1], [])
        self.assertTrue(any("trái thuật toán" in x for x in T.kiem_rob2(_rob(LLLLL, "s"), vb)[1]))
        m = dict(LLLLL, D2="x")
        self.assertTrue(any("D2: mức" in x for x in T.kiem_rob2(_rob(m, "l"), vb)[1]))
        dv = _rob(LLLLL, "l")
        dv["mien"]["D4"]["trich"] = ""
        self.assertTrue(any("D4: thiếu trích dẫn" in x for x in T.kiem_rob2(dv, vb)[1]))
        dv = _rob(LLLLL, "s")
        dv["mien"]["D4"].update(muc="s", trich="")
        self.assertEqual(T.kiem_rob2(dv, vb)[1], [])  # «có quan ngại» không bắt buộc trích
        dv = _rob(LLLLL, "l")
        dv["mien"]["D1"]["ly_do"] = " "
        self.assertTrue(any("D1: thiếu lý do" in x for x in T.kiem_rob2(dv, vb)[1]))

    def test_kiem_rob2_thiet_ke(self):
        vb = T.VanBan(T.chuan_hoa(TOAN_VAN))
        self.assertTrue(any("DS:" in x for x in T.kiem_rob2(_rob(LLLLL, "l", thiet_ke="bat_cheo"), vb)[1]))
        cheo = dict(LLLLL, DS="l")
        self.assertEqual(T.kiem_rob2(_rob(cheo, "l", thiet_ke="bat_cheo"), vb)[1], [])
        self.assertTrue(any("miền lạ" in x for x in T.kiem_rob2(_rob(cheo, "l"), vb)[1]))
        # 06/12/2026: «cum» nay được hỗ trợ (RoB 2 CRT, thêm D1b) ⇒ thiếu D1b phải báo; thiết kế lạ thật vẫn bị từ chối.
        self.assertTrue(any(x.startswith("D1b:") for x in T.kiem_rob2(_rob(LLLLL, "l", thiet_ke="cum"), vb)[1]))
        self.assertTrue(any("không hỗ trợ" in x for x in T.kiem_rob2(_rob(LLLLL, "l", thiet_ke="bac_thang"), vb)[1]))

    def test_amstar2_shea(self):
        co = {str(i): "co" for i in range(1, 17)}
        self.assertEqual(T.xep_amstar2(co)[0], "cao")
        self.assertEqual(T.xep_amstar2(dict(co, **{"3": "khong"}))[0], "cao")
        self.assertEqual(T.xep_amstar2(dict(co, **{"3": "khong", "10": "khong"}))[0], "trung_binh")
        self.assertEqual(T.xep_amstar2(dict(co, **{"7": "khong"}))[0], "thap")
        self.assertEqual(T.xep_amstar2(dict(co, **{"2": "khong", "15": "khong"}))[0], "rat_thap")
        self.assertEqual(T.xep_amstar2(dict(co, **{"4": "mot_phan", "9": "mot_phan", "11": "kad"}))[0], "cao")
        self.assertEqual(T.xep_amstar2(dict(co, **{"13": "khong", "12": "khong", "16": "khong"}))[1:], (1, 2))

    def test_kiem_amstar2(self):
        vb = T.VanBan(T.chuan_hoa(TOAN_VAN))
        muc = {str(i): {"tra_loi": "khong", "trich": ""} for i in range(1, 17)}
        tinh, loi = T.kiem_amstar2({"muc": muc}, vb)
        self.assertEqual((tinh["xep_hang"], loi), ("rat_thap", []))
        muc["1"] = {"tra_loi": "co", "trich": ""}
        self.assertTrue(any("câu 1:" in x for x in T.kiem_amstar2({"muc": muc}, vb)[1]))
        muc["1"] = {"tra_loi": "mot_phan", "trich": ""}
        self.assertTrue(any("câu 1: thiếu trích dẫn" in x for x in T.kiem_amstar2({"muc": muc}, vb)[1]))
        muc["1"] = {"tra_loi": "co roi", "trich": ""}
        self.assertTrue(any("câu 1: trả lời" in x for x in T.kiem_amstar2({"muc": muc}, vb)[1]))

    def test_agree2_diem_mien(self):
        self.assertEqual(set(T.diem_mien_agree({str(i): 7 for i in range(1, 24)}).values()), {100})
        self.assertEqual(set(T.diem_mien_agree({str(i): 1 for i in range(1, 24)}).values()), {0})
        d = {str(i): 1 for i in range(1, 24)}
        d.update({"1": 7, "2": 4})  # miền 1: (7+4+1-3)/18 = 50%
        self.assertEqual(T.diem_mien_agree(d)["Phạm vi và mục đích"], 50)

    def test_kiem_agree2(self):
        vb = T.VanBan(T.chuan_hoa(TOAN_VAN))
        muc = {str(i): {"diem": 3, "trich": ""} for i in range(1, 24)}
        ok = {"muc": muc, "tong_the": {"diem": 4, "khuyen_dung": "co_sua_doi"}}
        self.assertEqual(T.kiem_agree2(ok, vb)[1], [])
        muc["7"] = {"diem": 5, "trich": ""}
        self.assertTrue(any("mục 7:" in x for x in T.kiem_agree2(ok, vb)[1]))
        muc["7"] = {"diem": 8, "trich": ""}
        self.assertTrue(any("mục 7: điểm" in x for x in T.kiem_agree2(ok, vb)[1]))
        muc["7"] = {"diem": True, "trich": ""}
        self.assertTrue(any("mục 7: điểm" in x for x in T.kiem_agree2(ok, vb)[1]))
        muc["7"] = {"diem": 3, "trich": ""}
        sai = {"muc": muc, "tong_the": {"diem": 0, "khuyen_dung": "co"}}
        self.assertTrue(any("tổng thể: điểm" in x for x in T.kiem_agree2(sai, vb)[1]))
        sai = {"muc": muc, "tong_the": {"diem": 4, "khuyen_dung": "nen"}}
        self.assertTrue(any("khuyến dùng" in x for x in T.kiem_agree2(sai, vb)[1]))


class EtD(unittest.TestCase):
    DATA = {"items": [{"id": "ITEM-01", "effectText": "NNT 2,3 và 400 mg"}], "summary": {"x": "giảm 41%"}}
    DU = {k: "Nội dung ITEM-01 với 2,3 và 41 và 5 mục" for k in T.KHOA_ETD[:-1]}

    def test_hop_le(self):
        self.assertEqual(T.kiem_etd(dict(self.DU, strength="strong"), self.DATA), [])

    def test_khoa_thieu_thua_do_manh(self):
        loi = T.kiem_etd({**{k: v for k, v in self.DU.items() if k != "equity"}, "strength": "weak", "rieng": "x"},
                         self.DATA)
        self.assertTrue(any("thiếu khoá: equity" in x for x in loi), loi)
        self.assertTrue(any("khoá lạ: rieng" in x for x in loi), loi)
        self.assertTrue(any("strength" in x for x in loi), loi)
        self.assertEqual(T.kiem_etd("x", self.DATA), ["etd không phải đối tượng"])

    def test_so_va_ma_muc_phai_co(self):
        loi = T.kiem_etd(dict(self.DU, values="NNT 3,1 tại ITEM-09; 13 ngày", strength="conditional"), self.DATA)
        self.assertTrue(any("«3,1»" in x for x in loi), loi)
        self.assertTrue(any("ITEM-09" in x for x in loi), loi)
        self.assertTrue(any("«13»" in x for x in loi), loi)
        self.assertEqual(T.kiem_etd(dict(self.DU, values="12 ngày, 400 mg", strength="strong"), self.DATA), [])


class GhiBanNoiTiep(unittest.TestCase):
    def setUp(self):
        self.k = _Kho()

    def tearDown(self):
        self.k.dong()

    def test_dat_khoa_thay_va_chen_sau_id(self):
        js = "x = {id:'A', b:'c, {d}', e:[1,{f:2}], g:null}"
        mo = js.index("{")
        moi = T.dat_khoa(js, mo, "g", {"h": "i"})
        self.assertIn('g:{"h": "i"}}', moi)
        moi = T.dat_khoa(js, mo, "z", "</script>")
        self.assertTrue(moi.startswith("x = {id:'A', z:\"<\\/script>\","), moi)
        self.assertEqual(list(T.cac_khoa(moi, mo)), ["id", "z", "b", "e", "g"])

    def test_ten_noi_tiep(self):
        self.assertEqual(T.ten_noi_tiep("A_B_20261107.html", "20261205"), "A_B_20261205.html")
        with self.assertRaises(ValueError):
            T.ten_noi_tiep("A_B.html", "20261205")

    def _ghi(self, don_vi, *them):
        return self.k.chay("ap-dung", "--dash", str(self.k.d), "--ket-qua", str(self.k.ket_qua(don_vi)),
                           "--ngay", "20261205", *them)

    def test_ghi_dung_truong_khong_dung_quyet_dinh(self):
        etd = dict({k: "Nội dung ITEM-02" for k in T.KHOA_ETD[:-1]}, strength="conditional")
        ma, out = self._ghi([_rob(LLLLL, "l", k11=K11), {"dash": TEN, "cong_cu": "etd", "etd": etd}], "--ghi")
        self.assertEqual(ma, 0, out)
        cu, moi = self.k.doc(TEN), self.k.doc(T.ten_noi_tiep(TEN, "20261205"))
        a, b = moi["items"]
        self.assertEqual(a["rob"], {"Ngẫu nhiên hóa": "l", "Sai lệch can thiệp": "l", "Dữ liệu thiếu": "l",
                                    "Đo kết cục": "l", "Báo cáo chọn lọc": "l", "Tổng thể": "l"})
        self.assertEqual(a["appraisalCompleteness"], "full")
        self.assertIn("NNT 22", a["effectText"])
        self.assertIn("chưa qua người kiểm", a["flag"])
        self.assertEqual(a["critical_appraisal"]["cong_cu"], "RoB 2")
        for k in ("decision", "gradeLevel", "effect", "title", "pmid", "design"):
            self.assertEqual(a[k], cu["items"][0][k], k)
        self.assertEqual(b, cu["items"][1])
        self.assertTrue(moi["etd"]["recommendation"].startswith("Nội dung ITEM-02 (Khối này do máy lập ngày 05/12/2026"))
        self.assertEqual(moi["meta"]["updated"], "2026-12-05")
        self.assertIn("bản nối tiếp 05/12/2026", moi["meta"]["eyebrow"])
        self.assertEqual(len(moi["standards"]["searchSources"]), 2)
        self.assertEqual(moi["summary"], cu["summary"])
        html = (self.k.d / T.ten_noi_tiep(TEN, "20261205")).read_text(encoding="utf-8")
        # mục vẫn mở đầu bằng id (bộ tách mục của cổng), trường mới chèn NGAY sau id
        self.assertRegex(html, r"\{id:'ITEM-01', (effectText|appraisalCompleteness|critical_appraisal|rob):")
        self.assertIn("HẾT KHỐI DATA", html)

    def test_chua_co_toan_van_thi_khong_khai_full(self):
        self.k.dong()
        self.k = _Kho(co_toan_van=())
        ma, out = self._ghi([_rob(LLLLL, "l")], "--ghi")
        self.assertEqual(ma, 0, out)
        a = self.k.doc(T.ten_noi_tiep(TEN, "20261205"))["items"][0]
        self.assertNotIn("appraisalCompleteness", a)
        self.assertIn("rob", a)

    def test_khong_ghi_de_etd_co_san(self):
        html = KHUON.replace("  items: [", "  etd: {problem:'cũ'},\n  items: [")
        with self.assertRaises(ValueError):
            T.dung_noi_tiep(html, {}, {"problem": "mới"}, "20261205", "ghi chú")

    def test_tep_khong_thuoc_pmid_cua_muc(self):
        dv = _rob(LLLLL, "l", item="ITEM-02")
        dv["tep"] = "PMID-%s_CHR.html" % PMID
        ma, out = self._ghi([dv], "--ghi")
        self.assertNotEqual(ma, 0)  # tệp không thuộc PMID của ITEM-02 ⇒ bỏ qua, không ghi
        self.assertIn("không thuộc PMID", out)
        self.assertFalse((self.k.d / T.ten_noi_tiep(TEN, "20261205")).exists())

    def test_flag_noi_khong_ghi_de(self):
        it = {"flag": "[CẦN KIỂM CHỨNG] cũ", "effectText": ""}
        doi = T.doi_cho_muc(it, _rob(LLLLL, "l"), {"tinh": {}}, "05/12/2026", False, "Máy")
        self.assertEqual(doi["flag"], "[CẦN KIỂM CHỨNG] cũ · Thẩm định máy trong phiên (05/12/2026) — chưa qua người kiểm")
        self.assertNotIn("effectText", doi)

    def test_don_vi_khong_dat_khong_ghi(self):
        ma, out = self._ghi([_rob(LLLLL, "s")], "--ghi")
        self.assertEqual(ma, 1)
        self.assertIn("bỏ qua", out)
        self.assertFalse((self.k.d / T.ten_noi_tiep(TEN, "20261205")).exists())

    def test_chay_kho_khong_ghi_va_tep_dich_da_co_thi_tu_choi(self):
        ma, _ = self._ghi([_rob(LLLLL, "l")])
        self.assertEqual(ma, 0)
        self.assertFalse((self.k.d / T.ten_noi_tiep(TEN, "20261205")).exists())
        (self.k.d / T.ten_noi_tiep(TEN, "20261205")).write_text("giữ", encoding="utf-8")
        ma, _ = self._ghi([_rob(LLLLL, "l")], "--ghi")
        self.assertEqual(ma, 3)
        self.assertEqual((self.k.d / T.ten_noi_tiep(TEN, "20261205")).read_text(encoding="utf-8"), "giữ")

    def test_so_khop_bat_truong_ngoai_du_kien(self):
        cu = self.k.doc(TEN)
        moi = json.loads(json.dumps(cu))
        moi["items"][0]["gradeLevel"] = "moderate"
        self.assertTrue(any("ngoài phần định đổi" in x for x in T.so_khop(cu, moi, {"ITEM-01": {}}, False)))
        moi = json.loads(json.dumps(cu))
        moi["items"][0]["rob"] = {"x": "l"}
        self.assertTrue(any("không đúng giá trị" in x for x in T.so_khop(cu, moi, {"ITEM-01": {"rob": {"x": "h"}}},
                                                                         False)))
        moi = json.loads(json.dumps(cu))
        moi["summary"]["conclusion"] = "khác"
        self.assertTrue(any("ngoài items" in x for x in T.so_khop(cu, moi, {}, False)))
        self.assertEqual(T.so_khop(cu, json.loads(json.dumps(cu)), {}, False), [])

    def test_kiem_ghi_tep_ket_qua(self):
        p = self.k.ket_qua([_rob(LLLLL, "l", k11=K11), _rob(LLLLL, "h")])
        ma, out = self.k.chay("kiem", "--dash", str(self.k.d), "--ket-qua", str(p))
        self.assertEqual(ma, 1, out)
        kq = json.loads(Path(str(p) + ".kiem.json").read_text(encoding="utf-8"))["ket_qua"]
        self.assertEqual([x["dat"] for x in kq], [True, False])
        self.assertEqual(kq[0]["tinh"]["tuyet_doi"]["nnt"], 22)


if __name__ == "__main__":
    unittest.main()
