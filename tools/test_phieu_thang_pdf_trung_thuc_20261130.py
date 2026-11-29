#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt dòng «phiếu tháng thiếu PDF EndNote» KHÔNG giao cho máy việc máy không làm được (30/11/2026).

Lỗi thật 29/11/2026: phiếu 2026-11 ghi 🛎 «165 mục apply/consider chưa có PDF trong EndNote — máy gắn kho được». Chạy đúng lệnh
`--hoan-thien --ghi-endnote --ghi` thì bước gắn kho báo «0 PMID có PDF · gắn thêm 0»: 162 mục không có tệp toàn văn nào trong
kho (bài không truy cập mở), 3 mục đã ĐỌC (bác sĩ/làn trình duyệt) nhưng không lưu bản. Cờ «toan_van» là «đã đọc», không phải
«kho có tệp». Mỗi test kiểm HÀNH VI trên mã sống, ngoại tuyến. Dấu ★ = chốt chống báo đỏ giả / báo xanh giả."""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
HOM_NAY = dt.date(2026, 11, 30)


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


cn = _nap("_cntm_pdf_trung_thuc", "cap_nhat_thang_thu_muc_endnote.py")


def _phieu(tmp: Path, thieu_pdf: list, thieu_khoi: list | None = None, apply_thieu_tv: list | None = None) -> Path:
    dash = tmp / "EBM-Dashboards"
    (dash / "derivatives").mkdir(parents=True)
    d = {"thu_muc": [], "viec_muc": {"thieu_pdf": thieu_pdf, "thieu_khoi": thieu_khoi or [],
                                     "apply_thieu_tv": apply_thieu_tv or []}}
    cn.tep_phieu(dash, "2026-11")[1].write_text(json.dumps(d), encoding="utf-8")
    return dash


def test_ca_that_29_11_kho_chua_co_tep_la_viec_bac_si_khong_phai_viec_may(tmp_path):
    """★ 162 mục kho chưa có tệp + 3 mục có tệp ⇒ 🛎 chỉ đếm 3; 👤 nói rõ 162 cần làn trình duyệt có uỷ quyền."""
    tp = [{"pmid": str(i), "tep_kho": False} for i in range(162)] + [{"pmid": f"9{i}", "tep_kho": True} for i in range(3)]
    viec, chet = cn.giac_quan(_phieu(tmp_path, tp), HOM_NAY)
    assert chet is None and len(viec) == 2
    may = [v for v in viec if v[1] == "🛎"]
    bs = [v for v in viec if v[1] == "👤"]
    assert len(may) == 1 and "3 mục apply/consider chưa có PDF" in may[0][2] and "3 kho có tệp toàn văn" in may[0][2]
    assert "--ghi-endnote" in may[0][3]
    assert len(bs) == 1 and "162 mục" in bs[0][2] and "kho CHƯA có tệp" in bs[0][2] and "uỷ quyền" in bs[0][2]
    assert "mục apply chưa đọc toàn văn: 0" in bs[0][2] and "CAP-NHAT-THANG-THU-MUC_2026-11.md" in bs[0][3]


def test_moi_muc_deu_khong_co_tep_thi_khong_con_viec_may(tmp_path):
    """★ Sau khi máy chạy xong mà mọi mục còn lại đều không có tệp kho ⇒ KHÔNG còn 🛎 (trước đây còn mãi)."""
    viec, _ = cn.giac_quan(_phieu(tmp_path, [{"pmid": "1", "tep_kho": False}, {"pmid": "2", "tep_kho": False}],
                                  apply_thieu_tv=[{"pmid": "7"}]), HOM_NAY)
    assert [v[1] for v in viec] == ["👤"] and "2 mục" in viec[0][2]
    assert "mục apply chưa đọc toàn văn: 1" in viec[0][2]      # số cổng toàn văn phải là số THẬT của phiếu


def test_thieu_khoi_tieng_viet_van_la_viec_may(tmp_path):
    viec, _ = cn.giac_quan(_phieu(tmp_path, [{"pmid": "1", "tep_kho": False}], thieu_khoi=[{"pmid": "5"}]), HOM_NAY)
    assert sorted(v[1] for v in viec) == ["👤", "🛎"]
    may = next(v for v in viec if v[1] == "🛎")
    assert "0 mục apply/consider chưa có PDF" in may[2] and "1 thiếu khối" in may[2]


def test_phieu_kieu_cu_khong_co_co_van_la_viec_may(tmp_path):
    """Phiếu kiểu cũ (không có `tep_kho`) ⇒ chưa phân loại ⇒ giữ 🛎 (máy chạy để phân loại), không đổ sang bác sĩ."""
    viec, _ = cn.giac_quan(_phieu(tmp_path, [{"pmid": "1"}, {"pmid": "2"}]), HOM_NAY)
    assert [v[1] for v in viec] == ["🛎"] and "2 chưa phân loại tệp kho" in viec[0][2]


def _pt(pmids: list[str | None]) -> dict:
    return {"thu_muc": [{"ten": "T", "lat_cat": [{"tep": "a.html", "muc": [
        # khuôn `_do_muc`: mục không PMID/DOI ⇒ ban_ghi/pdf_endnote None (không khớp được bản ghi)
        {"id": f"ITEM-{i}", "pmid": pm, "decision": "apply", "ban_ghi": True if pm else None,
         "pdf_endnote": False if pm else None}
        for i, pm in enumerate(pmids)]}]}]}


def test_gan_co_tep_kho_theo_tep_that_trong_kho(tmp_path):
    """★ Cờ đo TỆP trong kho (tên hợp lệ), không đo «đã đọc»: có PMC XML ⇒ True; không tệp / tên sai mẫu ⇒ False."""
    kho = tmp_path / "toan_van_oa"
    kho.mkdir()
    (kho / "PMID-111_PMC123.xml").write_text("<article/>", encoding="utf-8")
    (kho / "PMID-222_LA.pdf").write_text("x", encoding="utf-8")       # tên sai mẫu TT-01 ⇒ không tính
    pt = _pt(["111", "222", "333", None])
    cn.gan_co_tep_kho(pt, kho)
    muc = pt["thu_muc"][0]["lat_cat"][0]["muc"]
    assert [m.get("tep_kho") for m in muc] == [True, False, False, None]
    vm = cn.viec_muc(pt)
    assert [(x["pmid"], x["tep_kho"]) for x in vm["thieu_pdf"]] == [("111", True), ("222", False), ("333", False)]


def test_kho_vang_hoac_doc_loi_la_khong_biet(tmp_path):
    """★ Không đo được ≠ «không có tệp»: kho vắng hoặc đọc lỗi ⇒ không gắn cờ (giác quan giữ 🛎 chưa phân loại)."""
    pt = _pt(["111"])
    cn.gan_co_tep_kho(pt, tmp_path / "khong-co")
    assert "tep_kho" not in pt["thu_muc"][0]["lat_cat"][0]["muc"][0]

    class _Hong:
        @staticmethod
        def tep_toan_van_that(kho, pm):
            raise OSError("đĩa lỗi")
    kho = tmp_path / "kho"
    kho.mkdir()
    pt2 = _pt(["111"])
    cn.gan_co_tep_kho(pt2, kho, dtv=_Hong)
    assert "tep_kho" not in pt2["thu_muc"][0]["lat_cat"][0]["muc"][0]


def test_phieu_md_tach_so_kho_co_va_chua_co_tep():
    vm = {k: [] for k in ("apply_thieu_tv", "thieu_pdf", "chua_ban_ghi", "thieu_khoi", "word9_cho", "pmid_gom")}
    vm["thieu_pdf"] = [{"pmid": "1", "tep_kho": True}, {"pmid": "2", "tep_kho": False}, {"pmid": "3", "tep_kho": False}]
    md = cn.dung_phieu({"thu_muc": [], "khong_do": [], "hom_nay": "2026-11-30"}, vm, thang="2026-11", sinh_luc="t",
                       che_do="thử", quet=None, hoan_thien=None, de_xuat_kq=None)
    assert "Mục chưa có PDF trong EndNote: 3 — kho có tệp toàn văn 1 · kho CHƯA có tệp 2" in md


def test_thu_thap_goi_gan_co_tep_kho():
    """Cờ phải được gắn trên đường đo THẬT: chốt dòng thi hành trong `thu_thap_va_phan_tich`, không khớp bình luận."""
    cay = ast.parse((TOOLS / "cap_nhat_thang_thu_muc_endnote.py").read_text(encoding="utf-8"))
    ham = next(n for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and n.name == "thu_thap_va_phan_tich")
    goi = [ast.unparse(n) for n in ast.walk(ham) if isinstance(n, ast.Call)]
    assert any(c.startswith("gan_co_tep_kho(pt,") for c in goi)
