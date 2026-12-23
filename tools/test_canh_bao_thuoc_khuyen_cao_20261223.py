#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nối cảnh báo thuốc với khuyến cáo đang dùng thuốc đó (`canh_bao_thuoc_khuyen_cao.py`, 23/12/2026). Ngoại tuyến, kho và dashboard giả, không cần
repo y khoa, không PII.

Mỗi ca dưới đây lấy từ một lỗi thấy trên dữ liệu thật ngày 23/12/2026: một thông báo FDA đăng ở hai kênh bị đếm hai lần; «glucagon-like peptide» bị nhận
là thuốc glucagon; dashboard nhắc nguy cơ của thuốc khác được tính là đã nhắc; kho không đọc được mà bảng vẫn hiện như không có cảnh báo."""
from __future__ import annotations

import ast
import contextlib
import datetime as dt
import io
import json
import os
import re
import sqlite3
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import canh_bao_thuoc_khuyen_cao as cb  # noqa: E402

HOM = dt.date(2026, 12, 23)


def _mau(*ten: str) -> re.Pattern:
    return re.compile(r"(?<!\w)(" + "|".join(ten) + ")", re.I)


def loc_gia() -> types.SimpleNamespace:
    """Bộ lọc giả cùng giao diện với `app/reports/an_toan_thuoc_ngoai_tru.py`."""
    dm = {"hoat_chat": _mau("metformin", "rosuvastatin", "domperidon", "statin", "glucagon", "paracetamol", "vaccine", "sertralin", "methylprednisolon", "prednisolon", "acetaminophen", "clopido"),
          "tiem_tai_nha": _mau("semaglutid"), "benh_vien": _mau("propofol"), "hau_to": re.compile(r"(?<!\w)(\w{2,}(?:prazol|floxacin))e?s?\b", re.I)}
    return types.SimpleNamespace(TRON_THUOC="tron_thuoc", NGOAI_TRU="ngoai_tru", danh_muc=lambda: dm, la_thu_hoi=lambda t: bool(re.search("recall|thu hồi lô", t, re.I)),
                                 phan_loai=lambda t, _tt="": ("tron_thuoc" if "undeclared" in t else "benh_vien" if "propofol" in t.lower() else "ngoai_tru", ""))


def canh_bao(tieu_de: str, nguon: str = "feed_mhra_dsu", tom: str = "", ngay: str = "2026-12-01") -> dict:
    return {"ma": cb.ma_canh_bao(tieu_de), "nguon": nguon, "co_quan": cb.CO_QUAN[nguon], "tieu_de": tieu_de, "ngay": ngay, "url": "https://example.org/a", "tom_tat": tom}


def muc(ma: str, title: str, action: str = "", decision: str = "apply", **k) -> dict:
    return {"id": ma, "title": title, "action": action, "decision": decision, "I": "", **k}


def tep(**ds) -> dict:
    return {t: {"muc": m, "chu_de": "Vấn đề " + t} for t, m in ds.items()}


def thuoc(tieu_de: str, tom: str = "") -> dict:
    return cb.thuoc_cua(canh_bao(tieu_de, tom=tom), loc_gia().danh_muc())


class ThuMuc(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.goc = Path(t.name) / "goc"
        self.yk = Path(t.name) / "yk"
        (self.goc / "EBM-Dashboards").mkdir(parents=True)
        (self.yk / "data").mkdir(parents=True)
        self.state = self.goc / "state"

    def kho(self, *hang) -> Path:
        p = self.yk / "data" / "medical_ebm.db"
        c = sqlite3.connect(p)
        c.execute("create table if not exists evidence_items (id integer primary key, source text, source_type text, title text, publication_date text, "
                  "created_at text, url text, safety_signal text, abstract text, is_mock integer)")
        for h in hang:
            g = {"source": "feed_mhra_dsu", "source_type": "drug_safety", "ngay": "2026-12-01", "tom": "", "is_mock": 0, **h}
            c.execute("insert into evidence_items (source, source_type, title, publication_date, created_at, url, safety_signal, is_mock) values (?,?,?,?,?,?,?,?)",
                      (g["source"], g["source_type"], g["title"], g["ngay"], "2026-12-02", "https://example.org/x", g["tom"], g["is_mock"]))
        c.commit()
        c.close()
        return p

    def do(self, kho_dashboard: dict, day_du: dict | None = None, **k) -> dict:
        return cb.do(self.goc, HOM, yk=self.yk, loc=loc_gia(), tep=kho_dashboard, doc_muc=lambda _g, t: (day_du or {}).get(t, kho_dashboard[t]["muc"]), **k)


class DocKhoCanhBao(ThuMuc):
    def test_mot_thong_bao_dang_hai_kenh_la_mot(self):
        a = "FDA adds boxed warning to metformin"
        p = self.kho({"title": a, "source": "feed_fda_dsc"}, {"title": "MedWatch Alert: " + a + " - Drug Safety Communication", "source": "feed_fda_medwatch"},
                     {"title": "Metformin: another notice"})
        self.assertEqual(2, len(cb.doc_canh_bao(p, dt.date(2026, 6, 1))))

    def test_loai_faers_mock_ngoai_cua_so_va_khong_phai_an_toan(self):
        p = self.kho({"title": "đếm FAERS metformin", "source": "openfda"}, {"title": "giả metformin", "is_mock": 1}, {"title": "cũ metformin", "ngay": "2026-01-01"},
                     {"title": "bài báo metformin", "source_type": "article"}, {"title": "thật metformin"})
        self.assertEqual(["thật metformin"], [x["tieu_de"] for x in cb.doc_canh_bao(p, dt.date(2026, 6, 1))])

    def test_kho_vang_hoac_hong_la_khong_do_duoc(self):
        with self.assertRaises(cb.KhongDoDuoc):
            cb.doc_canh_bao(self.yk / "data" / "khong-co.db", HOM)
        p = self.yk / "data" / "medical_ebm.db"
        p.write_text("không phải sqlite", encoding="utf-8")
        with self.assertRaises(cb.KhongDoDuoc):
            cb.doc_canh_bao(p, HOM)

    def test_khong_nap_duoc_bo_loc_thi_khong_tu_che_bo_loc(self):
        with mock.patch.dict(sys.modules, {"app": None, "app.reports": None}), self.assertRaises(cb.KhongDoDuoc):
            cb.bo_loc(self.yk)


class NhanThuoc(unittest.TestCase):
    def test_glucagon_like_peptide_khong_phai_glucagon(self):
        th = thuoc("Safety labeling changes for Glucagon-Like Peptide-1 Receptor Agonists (GLP-1 RAs)")
        self.assertEqual((["đồng vận GLP-1"], []), (sorted(th["nhom"]), sorted(th["chat"])))

    def test_dong_nghia_quoc_te_va_viet(self):
        th = thuoc("Acetaminophen: liver injury")
        self.assertTrue(th["chat"]["acetaminophen"].search("Dùng paracetamol tối đa 3 g/ngày"))

    def test_hoat_chat_thuoc_nhom_thi_ten_nhom_dem_rieng(self):
        th = thuoc("Lưu ý về liều dùng rosuvastatin")
        self.assertEqual((["rosuvastatin"], [], ["statin"]), (sorted(th["chat"]), sorted(th["nhom"]), sorted(th["nhom_cua_chat"])))

    def test_ten_nam_trong_ten_dai_hon_la_mot(self):
        self.assertEqual(["methylprednisolon"], sorted(thuoc("Methylprednisolone: psychiatric disorder")["chat"]))
        self.assertEqual(["clopidogrel"], sorted(thuoc("Clopidogrel: Referral", "Active substance: clopidogrel")["chat"]), "gốc từ trong danh mục và tên đủ là một thuốc")

    def test_ema_ghi_san_hoat_chat_ngoai_danh_muc(self):
        th = thuoc("EMA DHPC — Tavneos: Referral", "Active substance: avacopan · Reg. outcome")
        self.assertEqual(["avacopan"], sorted(th["chat"]))
        self.assertEqual(["givinostat"], sorted(thuoc("Duvyzat (givinostat): interim advice")["chat"]))

    def test_vac_xin_phai_trung_tac_nhan(self):
        th = thuoc("IXCHIQ Chikungunya vaccine: authorisation withdrawn")
        (mau,) = th["nhom"].values()
        self.assertEqual("dung", cb._chieu(mau, "Tiêm vắc xin chikungunya trước chuyến đi"))
        self.assertEqual("", cb._chieu(mau, "Sốt chikungunya: dùng paracetamol"))
        self.assertEqual("", cb._chieu(mau, "Tiêm vắc xin cúm hằng năm"))
        self.assertEqual({"chat": {}, "nhom": {}, "nhom_cua_chat": {}}, thuoc("Vaccine storage reminder"))

    def test_canh_bao_khong_neu_thuoc(self):
        th = thuoc("Filters should be used during parenteral nutrition")
        self.assertFalse(th["chat"] or th["nhom"])


class DungHayTranh(unittest.TestCase):
    M = re.compile("domperidon", re.I)

    def test_chieu(self):
        for chu, dung in (("Thử domperidon 10 mg trước ăn", "dung"), ("Không dùng domperidon", "tranh"), ("Ngừng metoclopramid và domperidon", "tranh"), ("Uống sắt", ""),
                          ("Tránh metoclopramid; dùng domperidon", "dung"), ("Không dùng domperidon kéo dài. Đợt ngắn: domperidon 1 tuần", "dung")):
            with self.subTest(chu=chu):
                self.assertEqual(dung, cb._chieu(self.M, chu))

    def test_khop_tach_dung_tranh_va_ten_nhom(self):
        kho = tep(A=[muc("ITEM-01", "Rosuvastatin 10 mg"), muc("ITEM-02", "Tránh rosuvastatin", decision="consider"), muc("ITEM-03", "Statin cường độ cao"),
                     muc("ITEM-04", "Rosuvastatin liều cao", decision="notyet")])
        k = cb.khop_khuyen_cao(thuoc("Lưu ý rosuvastatin"), kho)
        self.assertEqual((["ITEM-01"], ["ITEM-02"], 1), ([m["ma"] for m in k["dung"]], [m["ma"] for m in k["tranh"]], k["chi_ten_nhom"]))


class NguyCoVaHanhDong(unittest.TestCase):
    def test_nhac_phai_co_ca_thuoc_lan_nguy_co_trong_cung_muc(self):
        th = thuoc("Metformin: lactic acidosis")
        ds = [muc("ITEM-01", "Metformin cho đái tháo đường"), muc("ITEM-02", "Linezolid gây toan lactic"), muc("ITEM-03", "Metformin", safety="ngừng khi nghi toan lactic")]
        self.assertEqual(["ITEM-03"], cb.noi_nhac(["toan lactic"], ds, th))
        self.assertEqual(["ITEM-04"], cb.noi_nhac(["toan lactic"], [muc("ITEM-04", "Metformin", flag="⚠ Tiền sử toan lactic: không dùng")], th), "ô «Lưu ý» cũng là lời nhắc")

    def test_u_tuy_thuong_than_nhan_ca_ten_cu(self):
        nc = cb.nguy_co_cua(canh_bao("Domperidone: contraindication in phaeochromocytoma"))
        self.assertEqual(["u tuỷ thượng thận"], nc)
        for chu in ("Domperidon: không dùng khi có u tuỷ thượng thận", "Domperidon chống chỉ định ở u tế bào ưa crôm"):
            self.assertEqual(["X"], cb.noi_nhac(nc, [muc("X", chu)], thuoc("Domperidone: phaeochromocytoma")), chu)

    def test_rut_giay_phep_la_dieu_phai_nhac(self):
        x = canh_bao("IXCHIQ Chikungunya vaccine: UK marketing authorisation withdrawn following review")
        self.assertEqual((0, ["giấy phép bị thu hồi hoặc đình chỉ"]), (cb.hanh_dong_cua(x), cb.nguy_co_cua(x)))
        th = thuoc(x["tieu_de"])
        co, chua = muc("A", "Vắc xin chikungunya: Anh đã rút giấy phép"), muc("B", "Vắc xin chikungunya cho người từ 12 tuổi")
        self.assertEqual(["A"], cb.noi_nhac(cb.nguy_co_cua(x), [co, chua], th))

    def test_hanh_dong_xep_nang_truoc(self):
        ten = ["Drug X: suspension of marketing authorisation", "Drug X: new contraindication", "Boxed warning added to X", "X: be aware of a small risk"]
        self.assertEqual([0, 1, 2, len(cb.HANH_DONG)], [cb.hanh_dong_cua(canh_bao(t)) for t in ten])


class DoTronGoi(ThuMuc):
    def test_bang(self):
        self.kho({"title": "Metformin: lactic acidosis"}, {"title": "Voluntary recall of metformin lot 1"}, {"title": "Honey with undeclared drug"},
                 {"title": "Domperidone: phaeochromocytoma"}, {"title": "Parenteral nutrition filters"})
        kho = tep(A=[muc("ITEM-01", "Metformin khởi trị")], B=[muc("ITEM-09", "Metformin ở người suy thận", decision="consider")])
        d = self.do(kho, {"B": [muc("ITEM-09", "Metformin", monitoring="toan lactic")]})
        self.assertEqual({"tat_ca": 5, "thu_hoi": 2, "khong_phai_thuoc": 1, "khong_cham": 1}, d["dem"])
        (x,) = d["canh_bao"]
        self.assertEqual({"A": [], "B": ["ITEM-09"]}, x["nhac"])
        self.assertEqual(["A"], cb.chua_nhac(x))
        self.assertIn("1 vấn đề đã nhắc cùng thuốc này, 1 vấn đề chưa nhắc", cb.cau_nhac(x))
        self.assertEqual({"máy không nhận ra tên thuốc, phải đọc", "kho không có khuyến cáo dùng thuốc này"}, {k["ly_do"] for k in d["khong_cham"]})

    def test_khong_doc_duoc_dashboard_khong_bi_tinh_la_chua_nhac(self):
        self.kho({"title": "Metformin: lactic acidosis"})
        kho = tep(A=[muc("ITEM-01", "Metformin khởi trị")])
        d = cb.do(self.goc, HOM, yk=self.yk, loc=loc_gia(), tep=kho, doc_muc=lambda _g, _t: None)
        (x,) = d["canh_bao"]
        self.assertEqual([], cb.chua_nhac(x))
        self.assertIn("1 vấn đề không đọc được", cb.cau_nhac(x))

    def test_khong_nhan_ra_nguy_co_thi_noi_ra(self):
        self.kho({"title": "Reminder on metformin dosing"})
        (x,) = self.do(tep(A=[muc("ITEM-01", "Metformin khởi trị")]))["canh_bao"]
        self.assertIn("chưa nhận ra nguy cơ", cb.cau_nhac(x))
        self.assertEqual([], cb.chua_nhac(x))

    def test_khong_co_dashboard_la_khong_do_duoc(self):
        self.kho({"title": "Metformin: lactic acidosis"})
        with self.assertRaises(cb.KhongDoDuoc):
            cb.do(self.goc, HOM, yk=self.yk, loc=loc_gia())

    def test_may_khong_co_repo_y_khoa(self):
        with mock.patch.object(cb, "goc_y_khoa", return_value=None), self.assertRaises(cb.KhongDoDuoc):
            cb.do(self.goc, HOM)
        loi = io.StringIO()
        with mock.patch.object(cb, "goc_y_khoa", return_value=None), contextlib.redirect_stderr(loi):
            self.assertEqual(3, cb.main(["--goc", str(self.goc)]))
        self.assertIn("CHƯA ĐO ĐƯỢC", loi.getvalue())


class SoVaHienThi(ThuMuc):
    def setUp(self):
        super().setUp()
        self.kho({"title": "Metformin: lactic acidosis", "ngay": "2026-12-10"}, {"title": "Domperidone: new contraindication, phaeochromocytoma", "ngay": "2026-07-21"})
        self.d = self.do(tep(A=[muc("ITEM-01", "Metformin khởi trị")], B=[muc("ITEM-02", "Thử domperidon", decision="consider")]))
        self.ma = {x["thuoc"][0]: x["ma"] for x in self.d["canh_bao"]}

    def _viec(self):
        return cb.viec(self.state, HOM)

    def test_thu_tu_doc_hanh_dong_nang_truoc_du_cu_hon(self):
        self.assertEqual(["domperidon", "metformin"], [x["thuoc"][0] for x in cb.can_doc(self.d, {})])

    def test_chua_co_anh_thi_noi_chua_do(self):
        ra, _tt, chua = self._viec()
        self.assertEqual([], ra)
        self.assertIn("không phải «không có cảnh báo liên quan»", chua[0])
        self.assertIn("Chưa đo được", cb.khoi_html(self.state, HOM))

    def test_anh_hong_hoac_khac_khuon(self):
        self.state.mkdir()
        for chu in ("{", json.dumps({**self.d, "schema": "khac/1"}), json.dumps({"schema": cb.SCHEMA, "luc": "2026-12-23T10:00:00", "canh_bao": [{}]})):
            (self.state / cb.TEN_ANH).write_text(chu, encoding="utf-8")
            self.assertIsNone(cb.doc_anh(self.state)[0], chu)
            self.assertTrue(self._viec()[2])

    def test_viec_theo_trang_thai_doi_chieu(self):
        cb.ghi_anh(self.state, self.d)
        (v,), _, _ = self._viec()
        self.assertEqual("🛎", v[1])
        self.assertIn("2 cảnh báo thuốc", v[2])
        self.assertIn(self.ma["domperidon"], v[3])
        self.assertEqual("", cb.ghi_doi_chieu(self.state, self.d, self.ma["domperidon"], "can_bo_sung", "Đã đọc ITEM-02: chưa nêu chống chỉ định mới"))
        self.assertEqual("", cb.ghi_doi_chieu(self.state, self.d, self.ma["metformin"], "da_co", "Đã đọc ITEM-01: đã nêu theo dõi eGFR và toan lactic"))
        (v,), _, _ = self._viec()
        self.assertEqual("👤", v[1])
        self.assertIn("domperidon", v[2])
        h = cb.khoi_html(self.state, HOM)
        self.assertIn("đề nghị bổ sung (1)", h)
        self.assertIn("chưa nêu chống chỉ định mới", h)
        self.assertIn("Không còn cảnh báo nào chờ đối chiếu", h)

    def test_dong_sau_cung_thang(self):
        for k in ("can_bo_sung", "xong"):
            cb.ghi_doi_chieu(self.state, self.d, self.ma["domperidon"], k, "Đã đọc ITEM-02 và ghi lại kết luận")
        self.assertEqual("xong", cb.doc_so(self.state)[self.ma["domperidon"]]["ket_luan"])

    def test_tu_choi_ghi_chu_rong_va_ma_la(self):
        for ma, kl, gc in ((self.ma["metformin"], "da_co", "ok"), (self.ma["metformin"], "da_co", "<đã đọc mục nào và thấy gì>"), (self.ma["metformin"], "dung", "Đã đọc ITEM-01, có nêu"),
                           ("khongco1", "da_co", "Đã đọc ITEM-01, có nêu nguy cơ")):
            self.assertTrue(cb.ghi_doi_chieu(self.state, self.d, ma, kl, gc), (ma, kl, gc))
        self.assertFalse((self.state / cb.TEN_SO).exists())
        self.assertEqual("", cb.ghi_doi_chieu(self.state, self.d, self.ma["metformin"], "da_co", "Đã đọc ITEM-01: ngừng khi eGFR <30, chỉnh liều khi eGFR >30"))

    def test_dong_hong_trong_so_lo_ra(self):
        cb.ghi_anh(self.state, self.d)
        (self.state / cb.TEN_SO).write_text("{hỏng\n", encoding="utf-8")
        self.assertTrue(any("1 dòng hỏng" in c for c in self._viec()[2]))

    def test_so_do_cu_va_luot_do_lai_hong(self):
        cb.ghi_anh(self.state, {**self.d, "luc": "2026-12-01T08:00:00"})
        self.assertTrue(any("đã 22 ngày" in c for c in self._viec()[2]))
        h = cb.khoi_html(self.state, HOM, "không nạp được bộ lọc")
        self.assertIn("đã 22 ngày", h)
        self.assertIn("Hôm nay chưa đo lại được: không nạp được bộ lọc", h)

    def test_html_thoat_chu_va_chi_nhan_http(self):
        self.d["canh_bao"][0].update(tieu_de="<script>x</script>", url="javascript:alert(1)")
        cb.ghi_anh(self.state, self.d)
        h = cb.khoi_html(self.state, HOM)
        self.assertNotIn("<script>", h)
        self.assertNotIn("javascript:", h)


class ConMoi(ThuMuc):
    def _goc(self, p):
        return mock.patch.object(cb, "goc_y_khoa", return_value=p)

    def test_khong_co_kho_thi_khong_phai_viec_cua_may_nay(self):
        with self._goc(None), contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(cb.con_moi(self.goc))
            self.assertEqual(0, cb.main(["--kiem", "--goc", str(self.goc)]))
            self.assertEqual("", cb.lam_moi_neu_cu(self.goc))

    def test_canh_bao_moi_hoac_dashboard_doi_thi_cu(self):
        self.kho({"title": "Metformin: lactic acidosis"})
        with self._goc(self.yk):
            self.assertIs(False, cb.con_moi(self.goc))
            cb.ghi_anh(self.state, self.do(tep(A=[muc("ITEM-01", "Metformin")])))
            self.assertIs(True, cb.con_moi(self.goc))
            self.kho({"title": "Domperidone: phaeochromocytoma"})
            self.assertIs(False, cb.con_moi(self.goc))
            cb.ghi_anh(self.state, self.do(tep(A=[muc("ITEM-01", "Metformin")])))
            (self.goc / "EBM-Dashboards" / "WebDashboard_EBM_VanDeCuThe_X_20261223.html").write_text("x", encoding="utf-8")
            self.assertIs(False, cb.con_moi(self.goc))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(1, cb.main(["--kiem", "--goc", str(self.goc)]))

    def test_lam_moi_ghi_anh_hoac_tra_ly_do(self):
        self.kho({"title": "Metformin: lactic acidosis"})
        with self._goc(self.yk):
            with mock.patch.object(cb, "do", side_effect=cb.KhongDoDuoc("thiếu danh mục")):
                self.assertEqual("thiếu danh mục", cb.lam_moi_neu_cu(self.goc))
            with mock.patch.object(cb, "do", return_value={}), mock.patch.object(cb, "ghi_anh", side_effect=PermissionError("không ghi được")):
                self.assertEqual("không ghi được", cb.lam_moi_neu_cu(self.goc))
            self.assertFalse((self.state / cb.TEN_ANH).exists())
            moi = self.do(tep(A=[muc("ITEM-01", "Metformin")]))
            with mock.patch.object(cb, "do", return_value=moi):
                self.assertEqual("", cb.lam_moi_neu_cu(self.goc))
            self.assertIs(True, cb.con_moi(self.goc))
        self.assertEqual([cb.TEN_ANH], sorted(p.name for p in self.state.iterdir()))

    def _thieu_goi(self):
        """`do` hỏng vì THIẾU GÓI (python3 của máy), khác với hỏng vì danh mục."""
        exc = cb.KhongDoDuoc("không nạp được bộ lọc thuốc ngoại trú (ModuleNotFoundError)")
        exc.__cause__ = ModuleNotFoundError("sqlalchemy")
        return mock.patch.object(cb, "do", side_effect=exc)

    def test_thieu_goi_thi_chay_lai_bang_venv_dung_mot_lan(self):
        self.kho({"title": "Metformin: lactic acidosis"})
        venv = Path("/venv-gia/bin/python")
        xong, hong = types.SimpleNamespace(returncode=0), types.SimpleNamespace(returncode=3)
        with self._goc(self.yk), self._thieu_goi(), mock.patch.object(cb, "_venv", return_value=venv), \
                mock.patch.object(cb.subprocess, "run", return_value=xong) as chay:
            self.assertEqual("", cb.lam_moi_neu_cu(self.goc))
            self.assertEqual(0, cb.main(["--chi-tiet", "abc", "--goc", str(self.goc)]))
        lam_moi, tay = chay.call_args_list
        self.assertEqual([str(venv), "-B", str(Path(cb.__file__).resolve()), "--ghi", "--goc", str(self.goc)], lam_moi.args[0])
        self.assertEqual("1", lam_moi.kwargs["env"][cb.BIEN_DA_CHUYEN])
        self.assertEqual(["--chi-tiet", "abc", "--goc", str(self.goc)], tay.args[0][3:])
        with self._goc(self.yk), self._thieu_goi(), mock.patch.object(cb, "_venv", return_value=venv), \
                mock.patch.object(cb.subprocess, "run", return_value=hong):
            self.assertIn("ModuleNotFoundError", cb.lam_moi_neu_cu(self.goc))
            self.assertEqual(3, cb.main(["--goc", str(self.goc)]))

    def test_ly_do_khac_hoac_khong_co_venv_thi_bao_chua_do_duoc(self):
        self.kho({"title": "Metformin: lactic acidosis"})
        with self._goc(self.yk), mock.patch.object(cb.subprocess, "run") as chay, contextlib.redirect_stderr(io.StringIO()) as loi:
            with self._thieu_goi(), mock.patch.object(cb, "_venv", return_value=None):
                self.assertIn("ModuleNotFoundError", cb.lam_moi_neu_cu(self.goc))
                self.assertEqual(3, cb.main(["--goc", str(self.goc)]))
            with mock.patch.object(cb, "do", side_effect=cb.KhongDoDuoc("danh mục hỏng")), \
                    mock.patch.object(cb, "_venv", return_value=Path("/venv-gia/bin/python")):
                self.assertEqual(3, cb.main(["--goc", str(self.goc)]))
        chay.assert_not_called()
        self.assertEqual(2, loi.getvalue().count("CHƯA ĐO ĐƯỢC"))

    def test_venv_khong_chuyen_khi_da_chuyen_hoac_dang_o_trong_venv(self):
        import ban_sao_tran as bst
        venv = self.goc / "venv" / "bin" / "python"
        with mock.patch.object(bst, "venv_python", return_value=venv), mock.patch.dict(os.environ):
            os.environ.pop(cb.BIEN_DA_CHUYEN, None)
            self.assertEqual(venv, cb._venv())
            with mock.patch.object(cb.sys, "prefix", str(self.goc / "venv")):
                self.assertIsNone(cb._venv())
            os.environ[cb.BIEN_DA_CHUYEN] = "1"
            self.assertIsNone(cb._venv())
        with mock.patch.object(bst, "venv_python", return_value=None):
            self.assertIsNone(cb._venv())

    def test_phong_nen_dung_venv_khi_co(self):
        with mock.patch.dict(os.environ), mock.patch.object(cb.subprocess, "Popen") as po:
            os.environ.pop("PYTEST_CURRENT_TEST", None)
            os.environ.pop("EBM_KHONG_PHONG_NEN", None)
            for co, mong in ((Path("/venv-gia/bin/python"), str(Path("/venv-gia/bin/python"))), (None, sys.executable)):
                with mock.patch.object(cb, "_venv", return_value=co):
                    self.assertTrue(cb.phong_nen(self.goc))
                self.assertEqual(mong, po.call_args.args[0][0])

    def test_khong_phong_nen_duoi_pytest(self):
        with mock.patch.dict(os.environ, {"PYTEST_CURRENT_TEST": "x"}), mock.patch.object(cb.subprocess, "Popen") as po:
            self.assertFalse(cb.phong_nen(self.goc))
        po.assert_not_called()

    def test_tep_chi_xem_mot_dashboard(self):
        self.kho({"title": "Metformin: lactic acidosis"})
        d = self.do(tep(ThanMan=[muc("ITEM-01", "Metformin")], TimMach=[muc("ITEM-02", "Metformin")]))
        ra = io.StringIO()
        with mock.patch.object(cb, "do", return_value=d), contextlib.redirect_stdout(ra):
            self.assertEqual(0, cb.main(["--tep", "thanman", "--goc", str(self.goc)]))
        self.assertIn("ThanMan", ra.getvalue())
        self.assertNotIn("TimMach", ra.getvalue())
        self.assertFalse(self.state.exists())


class DayNoi(ThuMuc):
    """Công cụ không ai gọi thì không tồn tại: Hòm thư, hòm việc và tự sửa chữa phải thật sự gọi."""

    def test_hom_thu_goi_va_khong_sap_khi_hong(self):
        import dung_hom_thu as ht
        self.assertIn("Cảnh báo thuốc chạm khuyến cáo", ht.khoi_an_toan_thuoc(HOM, self.goc))
        with mock.patch.object(ht.importlib.util, "spec_from_file_location", side_effect=OSError):
            self.assertIn("chưa đo được (OSError)", ht.khoi_canh_bao_khuyen_cao(HOM, self.goc))

    def test_hom_viec_goi(self):
        import tu_de_xuat_viec as td
        truoc = len(td._CHUA_DO)
        self.assertEqual([], td.giac_quan_canh_bao_thuoc_khuyen_cao(self.state, HOM))
        self.assertEqual(truoc + 1, len(td._CHUA_DO))
        del td._CHUA_DO[truoc:]
        cay = ast.parse((TOOLS / "tu_de_xuat_viec.py").read_text(encoding="utf-8"))
        chinh = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
        self.assertIn("giac_quan_canh_bao_thuoc_khuyen_cao", {n.func.id for n in ast.walk(chinh) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)})

    def test_tu_sua_chua_kiem_roi_phong_nen_khong_chay_tren_cloud(self):
        import tu_sua_chua as ts
        (v,) = [v for v in ts.VIEC_MAY if any("canh_bao_thuoc_khuyen_cao.py" in str(x) for x in v[1])]
        self.assertEqual(("--kiem", "--phong-nen", False), (v[1][-1], v[2][-1], v[3]))


if __name__ == "__main__":
    unittest.main()
