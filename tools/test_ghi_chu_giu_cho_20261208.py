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


# ───────────── Vòng 2 (08/12/2026): MỌI lối đọc/ghi sổ, không chỉ doc_toan_van_co_nguoi ─────────────
# Bản vá đầu (#677) chỉ chặn ở doc_toan_van_co_nguoi. Rà sau gộp: CỔNG `verify_dashboard._bac_si_da_doc_kho` (4 bản đồng bộ
# byte) + `bang_chung_nguon_chinh_thuc`, `doc_sau_toan_van._bac_si_da_doc` đọc sổ bằng lối riêng và lối ghi thứ hai
# `doc_nguon_chinh_thuc.py bac-si-da-doc` không kiểm chữ giữ chỗ ⇒ cổng vẫn tính 40905426 là «đã đọc toàn văn».
V = _nap("_t_vd_giu_cho", "../sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py")


def _so_bsd(kho, dong):
    (kho / "trinh_duyet").mkdir(parents=True, exist_ok=True)
    (kho / "trinh_duyet" / "bac-si-da-doc.jsonl").write_text(
        "".join(json.dumps(d, ensure_ascii=False) + "\n" for d in dong), encoding="utf-8")


def test_hai_bo_khuon_giu_cho_bang_nhau():
    """Cổng (vendor, không import tools/) giữ bản sao khuôn — chốt để hai bản không trôi lệch."""
    assert [(p.pattern, p.flags) for p in V._GIU_CHO_LOI_BS] == [(p.pattern, p.flags) for p in D._GIU_CHO]


def test_cong_bo_qua_dong_giu_cho_nhung_giu_dong_that(tmp_path):
    kho = tmp_path / "toan_van_oa"
    _so_bsd(kho, [
        {"pmid": "40905426", "ngay": "2026-12-08", "ghi_chu": "<kết luận của bác sĩ>", "nguon": "bac_si_doc_truc_tiep"},
        {"pmid": "11111111", "ngay": "2026-12-01", "ghi_chu": "Kết luận thật của bác sĩ", "nguon": "bac_si_doc_truc_tiep"},
        {"pmid": "222222", "ngay": "2026-10-05"},           # khuôn cũ không có ghi_chu (chốt BH) — vẫn tính
        {"nguon": "doi:10.1000/xyz", "ghi_chu": "<kết luận của bác sĩ>", "luc": "2026-12-08T15:00:00"},
        {"nguon": "url:https://www.fda.gov/a", "ghi_chu": "Đã đọc nhãn FDA: giữ chống chỉ định", "luc": "2026-12-08T15:00:00"},
    ])
    assert V._bac_si_da_doc_kho(kho) == {"11111111", "222222"}
    assert not V.co_toan_van_trong_kho("40905426", kho)
    assert V.co_toan_van_trong_kho("11111111", kho)
    nguon = V.bang_chung_nguon_chinh_thuc(kho)
    assert "doi:10.1000/xyz" not in nguon
    assert "url:https://www.fda.gov/a" in nguon


def test_doc_sau_doc_so_qua_cong(tmp_path):
    S = _nap("_t_doc_sau_giu_cho", "doc_sau_toan_van.py")
    kho = tmp_path / "toan_van_oa"
    _so_bsd(kho, [{"pmid": "40905426", "ghi_chu": "<kết luận của bác sĩ>"}, {"pmid": "33333333", "ghi_chu": "Đọc xong, giữ consider"}])
    assert S._bac_si_da_doc(kho) == {"33333333"}


def test_doc_nguon_chinh_thuc_tu_choi_ghi_chu_giu_cho(tmp_path):
    N = _nap("_t_dnct_giu_cho", "doc_nguon_chinh_thuc.py")
    kho = tmp_path / "toan_van_oa"
    kho.mkdir()
    ma, bao = N.bac_si_da_doc(kho, "10.1000/xyz", "<kết luận của bác sĩ>", ghi=True)
    assert ma == 1 and "GIỮ CHỖ" in bao
    assert not (kho / "trinh_duyet" / "bac-si-da-doc.jsonl").exists()
    ma, _ = N.bac_si_da_doc(kho, "10.1000/xyz", "Đã đọc nhãn: giữ chống chỉ định", ghi=True)
    assert ma == 0
