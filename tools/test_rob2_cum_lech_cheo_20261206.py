#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RoB 2 cho thử nghiệm CỤM · LỆCH CHÉO giữa các lần thẩm định · KHÔNG ghi đè (06/12/2026).

Làn P2a (4 agent, 59 đơn vị, 06/12/2026) để lộ ba khoảng trống của `tools/tham_dinh_trong_phien.py`:
  1. Công cụ chỉ nhận RoB 2 song song/bắt chéo ⇒ thử nghiệm ngẫu nhiên CỤM (INTERACT3) bị bỏ, hoặc miền 1b bị ép vào D1.
     Nay `thiet_ke: "cum"` thêm miền `D1b` (RoB 2 CRT 2021).
  2. Cùng bài EMPEROR-Preserved được hai lần thẩm định máy chấm khác nhau (D1 «thấp» ở dashboard này, «có quan ngại» ở
     dashboard kia) mà không công cụ nào nói ra. Nay `kiem` in ⚠ LỆCH CHÉO và `ap-dung` ĐẶT CẠNH kết luận kia — không đoán
     bên đúng, không chặn; chỉ so với bản HIỆN HÀNH (bản đã bị nối tiếp thay thì bỏ qua).
  3. `ap-dung` không có chốt chống ghi đè thẩm định đã có — nay mục đã có `critical_appraisal` (hoặc `rob` với đơn vị RoB 2)
     bị bỏ, kèm lý do.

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
_sp = importlib.util.spec_from_file_location("tdtp_cum_test", REPO / "tools" / "tham_dinh_trong_phien.py")
T = importlib.util.module_from_spec(_sp)
sys.modules["tdtp_cum_test"] = T
_sp.loader.exec_module(T)
CONG = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"

P_RCT, P_CUM = "55555555", "66666666"
TEN_A = "WebDashboard_EBM_Thu_ChuDeA_20261101.html"
TEN_B_CU = "WebDashboard_EBM_Thu_ChuDeB_20261101.html"
TEN_B = "WebDashboard_EBM_Thu_ChuDeB_20261120.html"
TV_RCT = """<html><body><h1>Drug Z versus placebo in chronic disease: a randomised trial</h1>
<p>Randomisation used a central web-based system with concealed allocation to each group.</p>
<p>Participants and investigators were masked with an identical placebo throughout the trial.</p>
<p>Outcome data were available for all but two participants at the final visit.</p>
<p>An independent committee blinded to allocation adjudicated every outcome event.</p>
<p>The protocol and statistical analysis plan were registered before enrolment began.</p>
</body></html>"""
TV_CUM = """<html><body><h1>Care bundle in district clinics: a cluster randomised trial</h1>
<p>Randomisation used a central web-based system with concealed allocation of clinics.</p>
<p>Clinics were randomised before participants were identified and recruited by blinded staff.</p>
<p>Participants and investigators were masked with an identical placebo throughout the trial.</p>
<p>Outcome data were available for all but two participants at the final visit.</p>
<p>An independent committee blinded to allocation adjudicated every outcome event.</p>
<p>The protocol and statistical analysis plan were registered before enrolment began.</p>
</body></html>"""
CUOI = """  ],
  summary: {conclusion:'Kết luận.', doNow:[], dontDo:[], redFlags:[]}
};
</script><p>Cần bác sĩ kiểm chứng</p></body></html>"""
DAU = """<!doctype html><html><head><title>x</title></head><body><script>
const DATA = {
  meta: {eyebrow:'Cập nhật chứng cứ', updated:'2026-11-01', question:'Câu hỏi thử'},
  standards: {searchSources:['PubMed']},
  items: [
"""
ITEMS_A = """    {id:'ITEM-01', title:'Thuốc Z', pmid:'%(r)s', design:'RCT', decision:'apply', gradeLevel:'moderate', flag:null},
    {id:'ITEM-02', title:'Gói chăm sóc', pmid:'%(c)s', design:'RCT', decision:'apply', gradeLevel:'moderate', flag:null},
    {id:'ITEM-03', title:'Thuốc Z (đã thẩm định)', pmid:'%(r)s', design:'RCT', decision:'apply', gradeLevel:'moderate',
     critical_appraisal:{cong_cu:'RoB 2', ket_luan:'Tổng thể: nguy cơ thấp', nguoi_danh_gia:'Người chấm cũ'}, flag:null},
    {id:'ITEM-04', title:'Thuốc Z (có rob)', pmid:'%(r)s', design:'RCT', decision:'apply', gradeLevel:'moderate',
     rob:{'Tổng thể':'s'}, flag:null}
""" % {"r": P_RCT, "c": P_CUM}


def _item_b(muc: str) -> str:
    chu = T.TEN_MUC_ROB[muc]
    return ("    {id:'ITEM-05', title:'Thuốc Z ở chủ đề B', pmid:'%s', design:'RCT', decision:'apply', gradeLevel:'moderate',\n"
            "     rob:{'Ngẫu nhiên hóa':'%s', 'Tổng thể':'%s'},\n"
            "     critical_appraisal:{cong_cu:'RoB 2', ket_luan:'Tổng thể: %s', tep_da_doc:'PMID-%s_CHR.html',\n"
            "       nguoi_danh_gia:'Máy thử B', ngay:'20/11/2026'}, flag:null}\n") % (P_RCT, muc, muc, chu, P_RCT)


TRICH_L = {"D1": "Randomisation used a central web-based system with concealed allocation",
           "D1b": "Clinics were randomised before participants were identified and recruited",
           "D2": "masked with an identical placebo throughout the trial",
           "D3": "Outcome data were available for all but two participants",
           "D4": "An independent committee blinded to allocation adjudicated every outcome event",
           "D5": "The protocol and statistical analysis plan were registered before enrolment"}


def _rob(item: str, pmid: str, thiet_ke: str | None = None, tong: str = "l", **doi_muc) -> dict:
    khoa = list(T.THIET_KE_ROB[thiet_ke])
    mien = {k: {"muc": "l", "ly_do": "Có căn cứ trong văn bản", "trich": TRICH_L[k], "vi_tri": "§1"} for k in khoa}
    for k, m in doi_muc.items():
        mien[k] = {"muc": m, "ly_do": "Thiếu thông tin", "trich": "", "vi_tri": ""}
    dv = {"dash": TEN_A, "item": item, "cong_cu": "rob2", "tep": "PMID-%s_CHR.html" % pmid, "ket_cuc": "Kết cục chính",
          "mien": mien, "tong_the": {"muc": tong, "ly_do": "Theo thuật toán"}}
    if thiet_ke:
        dv["thiet_ke"] = thiet_ke
    return dv


class _Kho:
    def __init__(self, muc_b: str = "l", muc_b_cu: str = "s"):
        self.td = tempfile.TemporaryDirectory()
        self.d = Path(self.td.name)
        (self.d / "toan_van_oa").mkdir()
        (self.d / "tools").mkdir()
        (self.d / "toan_van_oa" / ("PMID-%s_CHR.html" % P_RCT)).write_text(TV_RCT, encoding="utf-8")
        (self.d / "toan_van_oa" / ("PMID-%s_CHR.html" % P_CUM)).write_text(TV_CUM, encoding="utf-8")
        (self.d / "tools" / "verify_dashboard.py").write_text(
            "import importlib.util, sys\n"
            "_s = importlib.util.spec_from_file_location('vd_that_cum', %r)\n"
            "_m = importlib.util.module_from_spec(_s); sys.modules['vd_that_cum'] = _m; _s.loader.exec_module(_m)\n"
            "design_khong_nhan_dien = _m.design_khong_nhan_dien\n"
            "def co_toan_van_trong_kho(pmid, kho, bac_si_da_doc=None):\n    return True\n" % str(CONG), encoding="utf-8")
        (self.d / TEN_A).write_text(DAU + ITEMS_A + CUOI, encoding="utf-8")
        (self.d / TEN_B).write_text(DAU + _item_b(muc_b) + CUOI, encoding="utf-8")
        (self.d / TEN_B_CU).write_text(DAU + _item_b(muc_b_cu) + CUOI, encoding="utf-8")

    def _ghi_kq(self, don_vi: list) -> Path:
        p = self.d / "kq.json"
        p.write_text(json.dumps({"nguoi_danh_gia": "Máy thử", "don_vi": don_vi}, ensure_ascii=False), encoding="utf-8")
        return p

    def lenh(self, ten_lenh: str, don_vi: list, *them) -> tuple[int, str]:
        p = self._ghi_kq(don_vi)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            if ten_lenh == "kiem":
                ma = T.main(["kiem", "--dash", str(self.d), "--ket-qua", str(p)])
            else:
                ma = T.main(["ap-dung", "--dash", str(self.d), "--ket-qua", str(p), "--ngay", "20261206", *them])
        return ma, buf.getvalue()

    def kiem_json(self) -> list:
        return json.loads((self.d / "kq.json.kiem.json").read_text(encoding="utf-8"))["ket_qua"]

    def kiem_mot(self, dv: dict) -> dict:
        data = T._xo().doc_dashboard(self.d / TEN_A)[0]
        return T.kiem_don_vi(dv, self.d / "toan_van_oa", lambda _t: data)

    def doc(self, ten: str) -> dict:
        return T._xo().doc_dashboard(self.d / ten)[0]


class TestRob2Cum(unittest.TestCase):
    def test_bo_mien_cum_co_D1b_ngay_sau_D1(self):
        self.assertEqual(list(T.mien_cua({"thiet_ke": "cum"})), ["D1", "D1b", "D2", "D3", "D4", "D5"])
        self.assertEqual(list(T.mien_cua({})), ["D1", "D2", "D3", "D4", "D5"])
        self.assertIn("DS", T.mien_cua({"thiet_ke": "bat_cheo"}))

    def test_cum_du_mien_dat(self):
        k = _Kho()
        r = k.kiem_mot(_rob("ITEM-02", P_CUM, "cum"))
        self.assertTrue(r["dat"], r["loi"])

    def test_cum_thieu_D1b_bi_tu_choi(self):
        k = _Kho()
        dv = _rob("ITEM-02", P_CUM, "cum")
        del dv["mien"]["D1b"]
        r = k.kiem_mot(dv)
        self.assertFalse(r["dat"])
        self.assertTrue(any(x.startswith("D1b:") for x in r["loi"]), r["loi"])

    def test_song_song_khong_nhan_D1b(self):
        k = _Kho()
        dv = _rob("ITEM-01", P_RCT)
        dv["mien"]["D1b"] = {"muc": "l", "ly_do": "x", "trich": TRICH_L["D1"], "vi_tri": "§1"}
        r = k.kiem_mot(dv)
        self.assertFalse(r["dat"])
        self.assertTrue(any("miền lạ" in x and "D1b" in x for x in r["loi"]), r["loi"])

    def test_thiet_ke_la_bi_tu_choi(self):
        k = _Kho()
        dv = _rob("ITEM-01", P_RCT)
        dv["thiet_ke"] = "bac_thang"
        r = k.kiem_mot(dv)
        self.assertFalse(r["dat"])
        self.assertTrue(any("không hỗ trợ" in x and "cum" in x for x in r["loi"]), r["loi"])

    def test_D1b_cao_ep_tong_the_cao(self):
        k = _Kho()
        r = k.kiem_mot(_rob("ITEM-02", P_CUM, "cum", tong="s", D1b="h"))
        self.assertFalse(r["dat"])
        self.assertTrue(any("trái thuật toán" in x for x in r["loi"]), r["loi"])
        self.assertTrue(k.kiem_mot(_rob("ITEM-02", P_CUM, "cum", tong="h", D1b="h"))["dat"])

    def test_ap_dung_ghi_mien_1b_va_nhan_thiet_ke(self):
        k = _Kho()
        ma, ra = k.lenh("ap-dung", [_rob("ITEM-02", P_CUM, "cum")], "--ghi")
        self.assertEqual(ma, 0, ra)
        it = next(x for x in k.doc(TEN_A.replace("20261101", "20261206"))["items"] if x["id"] == "ITEM-02")
        self.assertIn(T.TEN_MIEN_ROB_CUM["D1b"], it["rob"])
        self.assertEqual(it["rob"]["Tổng thể"], "l")
        self.assertIn("RoB 2 CRT", it["critical_appraisal"]["thiet_ke"])
        self.assertIn(T.TEN_MIEN_ROB_CUM["D1b"], it["critical_appraisal"]["mien"])


class TestLechCheo(unittest.TestCase):
    def test_ban_hien_hanh_lay_ngay_lon_nhat(self):
        k = _Kho()
        ten = [f.name for f in T.ban_hien_hanh(k.d)]
        self.assertIn(TEN_B, ten)
        self.assertNotIn(TEN_B_CU, ten)
        self.assertIn(TEN_A, ten)

    def test_kiem_bao_lech_voi_ban_hien_hanh_khong_chan(self):
        k = _Kho(muc_b="l", muc_b_cu="s")
        ma, ra = k.lenh("kiem", [_rob("ITEM-01", P_RCT, tong="s", D1="s")])
        self.assertEqual(ma, 0, ra)                       # đặt cạnh, KHÔNG chặn
        self.assertIn("LỆCH CHÉO", ra)
        lc = k.kiem_json()[0]["lech_cheo"]
        self.assertEqual([x["dashboard"] for x in lc], [TEN_B])  # bản cũ đã bị thay thì không so
        self.assertEqual(lc[0]["item"], "ITEM-05")

    def test_cung_ket_luan_voi_ban_hien_hanh_thi_im(self):
        k = _Kho(muc_b="l", muc_b_cu="s")                # bản CŨ lệch nhưng đã bị thay ⇒ im
        ma, ra = k.lenh("kiem", [_rob("ITEM-01", P_RCT)])
        self.assertEqual(ma, 0, ra)
        self.assertNotIn("LỆCH CHÉO", ra)
        self.assertEqual(k.kiem_json()[0]["lech_cheo"], [])

    def test_ap_dung_dat_canh_ket_luan_kia(self):
        k = _Kho(muc_b="l")
        ma, ra = k.lenh("ap-dung", [_rob("ITEM-01", P_RCT, tong="s", D1="s")], "--ghi")
        self.assertEqual(ma, 0, ra)
        it = next(x for x in k.doc(TEN_A.replace("20261101", "20261206"))["items"] if x["id"] == "ITEM-01")
        dc = it["critical_appraisal"]["dat_canh"]
        self.assertEqual(dc[0]["dashboard"], TEN_B)
        self.assertIn("nguy cơ thấp", dc[0]["ket_luan"])
        self.assertEqual(it["rob"]["Tổng thể"], "s")       # không đổi theo bên kia

    def test_lech_giua_hai_don_vi_cung_tep(self):
        a, b = _rob("ITEM-01", P_RCT), _rob("ITEM-09", P_RCT, tong="s", D1="s")
        ra = T.lech_trong_tep([(a, "l"), (b, "s")])
        self.assertEqual(sorted(ra), [0, 1])
        self.assertEqual(ra[0][0]["item"], "ITEM-09")
        self.assertEqual(T.lech_trong_tep([(a, "l"), (b, "l")]), {})

    def test_doc_ket_luan_amstar_agree_va_khong_so_duoc(self):
        it_am = {"critical_appraisal": {"cong_cu": "AMSTAR-2", "ket_luan": "Độ tin cậy tổng thể: Rất thấp (lỗi then chốt 3)"}}
        it_ag = {"critical_appraisal": {"cong_cu": "AGREE II", "ket_luan": "Đánh giá tổng thể 5/7 · khuyến dùng: Có"}}
        self.assertEqual(T.muc_cua_muc("amstar2", it_am), "rat_thap")
        self.assertEqual(T.muc_cua_muc("agree2", it_ag), "5/7")
        self.assertIsNone(T.muc_cua_muc("rob2", it_am))            # khác công cụ ⇒ không so
        self.assertIsNone(T.muc_cua_muc("agree2", {"critical_appraisal": {"cong_cu": "AGREE II", "ket_luan": "tốt"}}))
        self.assertIsNone(T.muc_cua_muc("rob2", {"critical_appraisal": "chuỗi cũ"}))


class TestKhongGhiDe(unittest.TestCase):
    def test_muc_da_co_critical_appraisal_bi_bo(self):
        k = _Kho()
        ma, ra = k.lenh("ap-dung", [_rob("ITEM-03", P_RCT)], "--ghi")
        self.assertEqual(ma, 1, ra)
        self.assertIn("KHÔNG ghi đè", ra)
        self.assertFalse((k.d / TEN_A.replace("20261101", "20261206")).exists())

    def test_rob2_tren_muc_da_co_rob_bi_bo(self):
        k = _Kho()
        ma, ra = k.lenh("ap-dung", [_rob("ITEM-04", P_RCT)])
        self.assertEqual(ma, 1, ra)
        self.assertIn("ITEM-04: đã có thẩm định", ra)

    def test_muc_moi_van_ghi_khi_muc_khac_bi_bo(self):
        k = _Kho()
        ma, ra = k.lenh("ap-dung", [_rob("ITEM-03", P_RCT), _rob("ITEM-01", P_RCT)], "--ghi")
        self.assertEqual(ma, 1, ra)
        it = {x["id"]: x for x in k.doc(TEN_A.replace("20261101", "20261206"))["items"]}
        self.assertEqual(it["ITEM-03"]["critical_appraisal"]["nguoi_danh_gia"], "Người chấm cũ")
        self.assertEqual(it["ITEM-01"]["rob"]["Tổng thể"], "l")


if __name__ == "__main__":
    unittest.main()
