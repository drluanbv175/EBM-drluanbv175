#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy 08/12/2026 — CHỮ GIỮ CHỖ của lệnh mẫu lọt vào sổ lời bác sĩ (`tools/doc_toan_van_co_nguoi.py`).

Sự cố: phiên Claude in lệnh mẫu `--bac-si-da-doc 40905426 --ghi-chu "<kết luận của bác sĩ>" --ghi` trong khối một dòng (app gắn nút
Run); bác sĩ bấm chạy ⇒ sổ `trinh_duyet/bac-si-da-doc.jsonl` ghi chữ giữ chỗ (21 ký tự, đạt ngưỡng độ dài 5–300) và thẻ thành
«BÁC SĨ ĐÃ ĐỌC TRỰC TIẾP» dù chưa có kết luận nào. Ngoại tuyến hoàn toàn: kho dựng trong tmp_path.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
HOM_NAY = date(2026, 12, 8)


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


D = _nap("_t_dtv_giu_cho", "doc_toan_van_co_nguoi.py")


@pytest.mark.parametrize("s", [
    "<kết luận của bác sĩ>",          # đúng chuỗi của sự cố
    "  < kết luận >  ",
    "<PMID>",                         # cả chuỗi là một ô giữ chỗ
    "Đã đọc: <điền kết luận>",
    "…",
    "...",
    "[CẦN BÁC SĨ ĐIỀN]",
])
def test_nhan_dien_chu_giu_cho(s):
    assert D.la_chu_giu_cho(s)


@pytest.mark.parametrize("s", [
    "Khuyến cáo kháng sinh 5 ngày cho viêm bàng quang không biến chứng; giữ «consider».",
    "eGFR <30 và >60 thì chỉnh liều theo nhãn",  # ngoặc nhọn quanh SỐ là toán tử, không phải giữ chỗ
    "Đọc xong… không đổi quyết định",            # dấu … trong câu thật
    # Hai lý do THẬT trong khong-truy-cap.jsonl (04/11, 07/11) — bản đầu của luật (08/12) bắt nhầm, đo trên sổ thật:
    "04/11 phiên Chrome 20261104-133905: Thromb Haemost (Thieme) /products/ejournals/html/<doi> chuyển về /abstract/, PDF fetch "
    "thất bại — tài khoản không có quyền toàn văn",
    "AHA Circulation: <article> chứa «Get Access», thân bài ngắn — bác sĩ không có quyền (07/11 lượt 2 làn Chrome EndNote)",
    "eGFR < 30 ml/phút và > 60 tuổi",
    "",
    None,
])
def test_khong_bat_nham_loi_that(s):
    assert not D.la_chu_giu_cho(s)


def test_ghi_bac_si_da_doc_tu_choi_chu_giu_cho(tmp_path):
    kho = tmp_path / "toan_van_oa"
    kho.mkdir()
    ma, bao = D.danh_dau_bac_si_da_doc("40905426", "<kết luận của bác sĩ>", ghi=True, kho=kho, hom_nay=HOM_NAY)
    assert ma == 3, bao
    assert any("GIỮ CHỖ" in x for x in bao)
    assert not (kho / "trinh_duyet" / "bac-si-da-doc.jsonl").exists()


def test_ghi_bac_si_da_doc_nhan_ket_luan_that(tmp_path):
    kho = tmp_path / "toan_van_oa"
    kho.mkdir()
    ma, _ = D.danh_dau_bac_si_da_doc("40905426", "Đã đọc AUA 2025: giữ notyet, chờ bản nối tiếp", ghi=True, kho=kho,
                                    hom_nay=HOM_NAY)
    assert ma == 0
    assert "40905426" in D._bac_si_da_doc(kho)


def test_doc_so_bo_qua_dong_giu_cho_da_ghi_truoc(tmp_path):
    """Dòng giữ chỗ ghi TRƯỚC bản vá (sự cố thật) không được tính; dòng thật trước đó không bị nó ghi đè."""
    kho = tmp_path / "toan_van_oa"
    (kho / "trinh_duyet").mkdir(parents=True)
    tep = kho / "trinh_duyet" / "bac-si-da-doc.jsonl"
    dong = [
        {"pmid": "11111111", "ngay": "2026-12-01", "ghi_chu": "Kết luận thật của bác sĩ", "nguon": "bac_si_doc_truc_tiep"},
        {"pmid": "11111111", "ngay": "2026-12-08", "ghi_chu": "<kết luận của bác sĩ>", "nguon": "bac_si_doc_truc_tiep"},
        {"pmid": "40905426", "ngay": "2026-12-08", "ghi_chu": "<kết luận của bác sĩ>", "nguon": "bac_si_doc_truc_tiep"},
    ]
    tep.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in dong), encoding="utf-8")
    so = D._bac_si_da_doc(kho)
    assert "40905426" not in so
    assert so["11111111"]["ghi_chu"] == "Kết luận thật của bác sĩ"


def test_doc_so_khong_truy_cap_bo_qua_ly_do_giu_cho(tmp_path):
    kho = tmp_path / "toan_van_oa"
    (kho / "trinh_duyet").mkdir(parents=True)
    tep = kho / "trinh_duyet" / "khong-truy-cap.jsonl"
    tep.write_text(json.dumps({"pmid": "22222222", "ngay": "2026-12-08", "ly_do": "…"}, ensure_ascii=False) + "\n"
                   + json.dumps({"pmid": "33333333", "ngay": "2026-12-08", "ly_do": "tạp chí đòi mua bài"}, ensure_ascii=False)
                   + "\n", encoding="utf-8")
    so = D._khong_truy_cap(kho, HOM_NAY)
    assert "22222222" not in so
    assert "33333333" in so


def test_cli_khong_truy_cap_tu_choi_ly_do_giu_cho(monkeypatch, tmp_path, capsys):
    kho = tmp_path / "toan_van_oa"
    kho.mkdir()
    monkeypatch.setattr(D, "KHO", kho)
    ma = D.main(["--khong-truy-cap", "40905426", "--ly-do", "…"])
    assert ma == 3
    assert "GIỮ CHỖ" in capsys.readouterr().out
    assert not (kho / "trinh_duyet" / "khong-truy-cap.jsonl").exists()


def test_ghi_uy_quyen_tu_choi_can_cu_giu_cho(tmp_path):
    cam = [k for k, v in D.DIEU_KHOAN_NXB.items() if v.get("ket_luan") == "cam"]
    assert cam, "bảng điều khoản phải có ít nhất một NXB «cấm» để kiểm"
    ma, bao = D.ghi_uy_quyen(cam[0], "<nguyên văn lời bác sĩ>", ghi=True, tep=tmp_path / "uy-quyen.json", hom_nay=HOM_NAY)
    assert ma == 3, bao
    assert any("GIỮ CHỖ" in x for x in bao)
    assert not (tmp_path / "uy-quyen.json").exists()
