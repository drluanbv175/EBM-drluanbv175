#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt: CHỨNG CỨ HÌNH ẢNH luôn có ảnh thật đi kèm, đúng nguồn, đủ khuôn dấu hiệu (BH209).

VÌ SAO CÓ (bác sĩ 25/12/2026, nguyên văn):
  «Chứng cứ hình ảnh nên phải luôn có hình ảnh kết hợp đi kèm một cách chi tiết,các hình ảnh phải đảm bảo tính chính xác và độ sắc nét tốt nhất»
  «Mỗi dấu hiệu hình ảnh cần làm rõ: * Dấu hiệu gì? … * Ảnh hưởng đến quyết định điều trị thế nào?»
  «Hình ảnh phải được đặt trong bối cảnh bệnh nhân cụ thể»

Khoá ở đây (mã thật, fixture offline, không PII):
  1. Cổng `verify_dashboard.kiem_hinh_anh`: ảnh không hồ sơ, sai băm, giấy phép kín, chưa xem, bài rút, quá nhỏ, thiếu chú thích ⇒ lỗi cứng;
     `imaging` thiếu ô hoặc không có ảnh ⇒ lỗi cứng; chưa kiểm rút bài và ảnh dưới 1.000 px ⇒ cảnh báo; bảng không khai ⇒ im.
  2. Python ↔ JavaScript cho cùng ô, cùng thứ tự; chữ độc và tên tệp có đường dẫn không lọt ra HTML.
  3. Dây nối: hai mẫu bảng, Word, bản đọc đều gọi ô hình ảnh (Word nhúng ảnh thật; bản đọc nhúng data URI).
Kiểm đột biến: trỏ VERIFY_UNDER_TEST / TBC_JS_UNDER_TEST tới bản đã gây đột biến.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa"
KHOI_JS = Path(os.environ.get("TBC_JS_UNDER_TEST") or (SKILL / "templates" / "_khoi-trinh-bay-chuan.js"))
CONG = Path(os.environ.get("VERIFY_UNDER_TEST") or (SKILL / "tools" / "verify_dashboard.py"))
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
sys.path.insert(0, str(SKILL / "tools"))


def _nap(ten, duong):
    spec = importlib.util.spec_from_file_location(ten, str(duong))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


V = _nap("verify_dashboard_ha_test", CONG)
T = _nap("trinh_bay_chuan_ha_test", SKILL / "tools" / "trinh_bay_chuan.py")

HO_SO = {"sha256": hashlib.sha256(PNG).hexdigest(), "giay_phep": "CC BY", "doi": "10.1/x", "pmid": "1", "rut_bai": "ok",
         "w": 1600, "h": 900, "xem": {"ai": "máy", "ngay": "2026-12-25", "ket_luan": "dung"}}
MUC = {"id": "ITEM-01", "title": "Ca mẫu",
       "images": [{"file": "a.png", "kind": "CT ngực", "caption": "Bóng mờ mẫu", "credit": "Tác giả mẫu 2026, CC BY"}],
       "imaging": {"sign": "s", "disease": "d", "reliability": "r", "differential": "f", "impact": "i", "standard": "t",
                   "context": {"symptoms": "a", "history": "b", "labs": "c", "risks": "e", "ddx": "g"}}}


def _cham(tmp_path, muc=None, ho_so=None, tep=PNG, so=True):
    (tmp_path / "hinh-anh").mkdir(exist_ok=True)
    if tep is not None:
        (tmp_path / "hinh-anh" / "a.png").write_bytes(tep)
    if so:
        (tmp_path / "so-hinh-anh.json").write_text(json.dumps({"anh": {"a.png": ho_so or HO_SO}}), encoding="utf-8")
    html = "<script>const DATA = " + json.dumps({"items": [muc or MUC]}, ensure_ascii=False) + ";\n/* ▲▲▲ HẾT KHỐI DATA ▲▲▲ */</script>"
    e, w, o = [], [], []
    V.kiem_hinh_anh(html, str(tmp_path / "WebDashboard_x.html"), e, w, o)
    return e, w, o


def test_ho_so_du_thi_dat(tmp_path):
    e, w, o = _cham(tmp_path)
    assert e == [] and w == [] and "1 ảnh của 1 mục" in o[0]


def test_bang_khong_khai_hinh_anh_thi_im(tmp_path):
    assert _cham(tmp_path, {"id": "ITEM-01", "title": "x"}, so=False) == ([], [], [])


@pytest.mark.parametrize("doi, dau_vet", [
    ({"sha256": "0" * 64}, "băm"), ({"giay_phep": "All rights reserved"}, "giấy phép"), ({"giay_phep": ""}, "giấy phép"),
    ({"xem": {}}, "chưa được mở xem"), ({"xem": {"ngay": "2026-12-25", "ket_luan": "sai"}}, "chưa được mở xem"),
    ({"rut_bai": "retracted"}, "đã bị rút"), ({"w": 500, "h": 400}, "dưới mức"), ({"doi": "", "pmid": ""}, "định danh"),
])
def test_ho_so_xau_bi_chan(tmp_path, doi, dau_vet):
    e, _, _ = _cham(tmp_path, ho_so={**HO_SO, **doi})
    assert len(e) == 1 and dau_vet in e[0]


def test_thieu_tep_thieu_so_thieu_ho_so_bi_chan(tmp_path):
    assert "không có tệp" in _cham(tmp_path, tep=None)[0][0]
    muc = copy.deepcopy(MUC)
    muc["images"][0]["file"] = "la.png"
    assert "chưa có hồ sơ" in _cham(tmp_path, muc)[0][0]
    (tmp_path / "so-hinh-anh.json").unlink()
    assert any("không đọc được sổ" in x for x in _cham(tmp_path, so=False)[0])


@pytest.mark.parametrize("ten", ["../a.png", "hinh/a.png", "a.svg", "a.png\" onerror=\"x", ""])
def test_ten_tep_la_bi_chan(tmp_path, ten):
    muc = copy.deepcopy(MUC)
    muc["images"][0]["file"] = ten
    assert "không hợp lệ" in _cham(tmp_path, muc)[0][0]
    assert T.hinh_anh_muc(muc)["anh"] == []


@pytest.mark.parametrize("o", ["kind", "caption", "credit"])
def test_thieu_chu_thich_nguon_bi_chan(tmp_path, o):
    muc = copy.deepcopy(MUC)
    muc["images"][0][o] = " "
    assert len(_cham(tmp_path, muc)[0]) == 1


@pytest.mark.parametrize("o", list(V.O_DAU_HIEU) + ["context." + k for k in V.O_BOI_CANH])
def test_khuon_dau_hieu_thieu_mot_o_bi_chan(tmp_path, o):
    muc = copy.deepcopy(MUC)
    d = muc["imaging"]
    if "." in o:
        d = d["context"]
    d.pop(o.split(".")[-1])
    e, _, _ = _cham(tmp_path, muc)
    assert len(e) == 1 and o in e[0]


def test_dau_hieu_khong_co_anh_bi_chan(tmp_path):
    muc = copy.deepcopy(MUC)
    muc.pop("images")
    assert any("không có ảnh thật" in x for x in _cham(tmp_path, muc)[0])


def test_canh_bao_khong_chan(tmp_path):
    e, w, _ = _cham(tmp_path, ho_so={**HO_SO, "rut_bai": "", "w": 800, "h": 700})
    assert e == [] and len(w) == 2 and "chưa kiểm rút bài" in w[0] and "1.000" not in w[1] and "1000 px" in w[1]


def _js(muc):
    node = shutil.which("node")
    if not node:
        if os.environ.get("CI"):
            pytest.fail("CI thiếu node: phần JavaScript chưa kiểm được")
        pytest.skip("máy này không có node: phần JavaScript CHƯA kiểm được")
    ma = KHOI_JS.read_text(encoding="utf-8") + "\nconst m=" + json.dumps(muc, ensure_ascii=False) + \
        ";console.log(JSON.stringify({o:TBC.hinhAnhMuc(m),h:TBC.htmlHinhAnh(m)}));"
    r = subprocess.run([node, "-e", ma], capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout)


def test_python_js_trung_ket_qua():
    muc = copy.deepcopy(MUC)
    muc["images"].append({"file": "../x.png", "kind": "k", "caption": "c", "credit": "r"})
    py = T.hinh_anh_muc(muc)
    js = _js(muc)["o"]
    assert [list(x) for x in py["dau_hieu"]] == js["dau_hieu"] and [list(x) for x in py["boi_canh"]] == js["boi_canh"]
    assert py["anh"] == js["anh"] and len(py["anh"]) == 1
    assert len(py["dau_hieu"]) == 6 and len(py["boi_canh"]) == 5


def test_chu_doc_khong_lot():
    muc = copy.deepcopy(MUC)
    doc = "\"><img src=x onerror=alert(1)>'"
    muc["images"][0].update(kind=doc, caption=doc, credit=doc)
    muc["imaging"]["sign"] = muc["imaging"]["context"]["labs"] = doc
    for h in (T.html_hinh_anh(muc), _js(muc)["h"]):
        assert "<img src=x" not in h and 'alt=""' not in h and h.count("<img ") == 1


def test_day_noi_mau_bang_va_ban_doc(tmp_path):
    for t in ("web-dashboard-evidence-workbench.html", "web-dashboard-dark-analyst.html"):
        dong = [d for d in (SKILL / "templates" / t).read_text(encoding="utf-8").splitlines() if not d.strip().startswith(("//", "*", "/*"))]
        assert any("haH=TBC.htmlHinhAnh(e)" in d for d in dong) and any("${haH?" in d for d in dong)
    B = _nap("ban_doc_ha_test", REPO / "tools" / "build_ban_doc_chung_cu.py")
    (tmp_path / "hinh-anh").mkdir()
    (tmp_path / "hinh-anh" / "a.png").write_bytes(PNG)
    h = B.khoi_hinh_anh([MUC], tmp_path / "WebDashboard_x.html")
    assert "data:image/png;base64," in h and "Đặc điểm hình ảnh" in h and "Triệu chứng" in h
    assert "Không mở được tệp ảnh" in B.khoi_hinh_anh([MUC], tmp_path / "khac" / "x.html")


def test_day_noi_word(tmp_path):
    pytest.importorskip("docx")
    W = _nap("word_ha_test", SKILL / "tools" / "build_dashboard_docx.py")
    from docx import Document
    (tmp_path / "a.png").write_bytes(PNG)
    W.GOC_ANH = str(tmp_path)
    d = Document()
    b = d.add_table(rows=0, cols=2)
    W.them_hinh_anh(b, MUC, 12.6)
    assert len(d.inline_shapes) == 1 and len(b.rows) == 1 + 6 + 5
    W.GOC_ANH = str(tmp_path / "khong-co")
    d2 = Document()
    b2 = d2.add_table(rows=0, cols=2)
    W.them_hinh_anh(b2, MUC, 12.6)
    assert "Không mở được tệp ảnh" in b2.rows[0].cells[1].text
