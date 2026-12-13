#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đợt điều khoản NXB 13/12/2026 lượt 2 — các NXB mà agent nền không đọc được trang điều khoản (chặn bot); đọc trên Chrome của
bác sĩ sau khi bác sĩ tự qua ô Cloudflare.

Khoá:
  • 5 NXB «cấm» (JOSPT `10.2519/`, J Clin Psychiatry `10.4088/`, Hội Y học Trung Hoa `10.3760/`, JNS `10.3171/`, ĐH Bắc Kinh
    `10.19723/`) đủ trường, trích ≤ 15 từ, nhận đúng khoá theo DOI và (khi đã khai) theo miền;
  • ĐH Bắc Kinh chưa khai miền ⇒ chỉ khớp DOI; có uỷ quyền thì bản Europe PMC (miền nền tảng của cấu hình làn) được lưu;
  • 2 NXB giấy phép mở (Pain Physician, JCPSP) khớp theo miền, phiên lưu nhận bài KHÔNG DOI;
  • JNS cấm HUẤN LUYỆN AI ⇒ «cấm» chứ không vào miền cấm AI riêng; De Gruyter ngoài bảng «cấm» và bảng giấy phép mở (lượt 3 đưa vào bảng TDM);
  • doctrine §2septies nêu tên + tiền tố.
Ngoại tuyến.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
DOCTRINE = TOOLS.parent / ".claude" / "agents" / "_CONNECTOR-CHUNG-CU.md"


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


DTV = _nap("_dtv_luot2_20261213", "doc_toan_van_co_nguoi.py")
P = _nap("_puq_luot2_20261213", "phien_uy_quyen_chrome.py")
GOM = _nap("_gom_luot2_20261213", "gom_toan_van_dashboard.py")

JOSPT = "JOSPT, Inc. (J Orthop Sports Phys Ther)"
JCP = "Physicians Postgraduate Press (J Clin Psychiatry)"
CMA = "Chinese Medical Association Publishing House (Yiigle)"
JNS = "JNS Publishing Group (AANS — J Neurosurg)"
PKU = "Journal of Peking University Health Sciences (Beijing Da Xue Xue Bao Yi Xue Ban)"
PAIN = "ASIPP (Pain Physician)"
JCPSP = "College of Physicians and Surgeons Pakistan (JCPSP)"
CAM_MOI = (JOSPT, JCP, CMA, JNS, PKU)


@pytest.mark.parametrize("khoa", CAM_MOI)
def test_muc_cam_moi_du_truong_va_trich_ngan(khoa) -> None:
    d = DTV.DIEU_KHOAN_NXB[khoa]
    assert d["ket_luan"] == "cam" and d["nguon"].startswith("https://") and d["doc_luc"] == "2026-12-13"
    assert d.get("duong_hop_le") and d.get("loai_nguon") and d["doi"]
    assert 0 < len(d["trich"].split()) <= 15, "trích nguyên văn tối đa 15 từ"


@pytest.mark.parametrize("doi, url, khoa", [
    ("10.2519/jospt.2026.13875", "", JOSPT), ("", "https://www.jospt.org/doi/10.2519/jospt.2026.14384", JOSPT),
    ("10.4088/JCP.26r16567", "", JCP),
    ("", "https://www.psychiatrist.com/jcp/lithium-prevention-postpartum-recurrence-mood-disorders-meta-analysis/", JCP),
    ("10.3760/cma.j.cn112147-20260930-00594", "", CMA), ("", "https://www.yiigle.com/LinkIn.do?linkin_type=DOI", CMA),
    ("10.3171/JNS/2008/108/2/0292", "", JNS), ("", "https://thejns.org/view/journals/j-neurosurg/108/2/article-p292.xml", JNS),
    ("10.19723/j.issn.1671-167X.2022.02.013", "", PKU)])
def test_cam_moi_nhan_dung_khoa(doi, url, khoa) -> None:
    assert DTV.nxb_cua(doi=doi, url=url)[0] == khoa


def test_pku_chua_khai_mien_khong_khop_url_le() -> None:
    assert DTV.DIEU_KHOAN_NXB[PKU]["mien"] == ()
    assert DTV.nxb_cua(url="https://europepmc.org/articles/PMC9069046") == (None, None)


@pytest.mark.parametrize("url, khoa", [
    ("https://www.painphysicianjournal.com/current/pdf/NzgzNA==/161", PAIN),
    ("https://jcpsp.pk/article-detail/ppsychological-care-in-heart-failure-rehabilitation-a-metaanalysisorp", JCPSP)])
def test_giay_phep_mo_moi_khop_theo_mien(url, khoa) -> None:
    assert DTV.giay_phep_mo_cap_nxb(url)[0] == khoa
    m = DTV.GIAY_PHEP_MO_CAP_NXB[khoa]
    assert m["doc_luc"] == "2026-12-13" and 0 < len(m["trich"].split()) <= 15
    assert all(GOM.la_giay_phep_mo(x) for x in m["giay_phep"]) and khoa not in DTV.DIEU_KHOAN_NXB


def test_jns_cam_huan_luyen_khong_vao_mien_cam_ai_rieng_va_de_gruyter_ngoai_bang() -> None:
    assert not any("thejns" in m for m in P.MIEN_CAM_AI_RIENG)
    # 13/12/2026 lượt 3: De Gruyter vào bảng TDM (lời bác sĩ «Giải quyết hết hàng chờ Chrome») — vẫn ngoài bảng «cấm» và bảng mở.
    for bang in (DTV.DIEU_KHOAN_NXB, DTV.GIAY_PHEP_MO_CAP_NXB):
        assert not any("Gruyter" in ten for ten in bang)


T0 = datetime(2026, 12, 13, 14, 0, 0, tzinfo=timezone(timedelta(hours=7)))
CAN_CU = ("«uỷ quyền riêng cho Wiley như đã làm với J Rheumatol và cho tất cả các vấn đề tương tự khác không hỏi lại tôi nữa» "
          "(bác sĩ, 04/10/2026)")


def test_phien_lan_chrome(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(DTV, "DASH", tmp_path)
    so = tmp_path / "state" / "phien.json"
    assert P.mo("uỷ quyền phiên: đọc và lưu toàn văn các bài trong hàng chờ hôm nay", bay_gio=T0, tep=so, dtv=DTV)[0] == 0
    # giấy phép mở, bài không DOI
    url_jcpsp = "https://jcpsp.pk/article-detail/ppsychological-care-in-heart-failure-rehabilitation-a-metaanalysisorp"
    ma, tb = P.kiem("43016083", url_jcpsp, "", bay_gio=T0, tep=so, dtv=DTV)
    assert ma == 0 and JCPSP in tb and "giấy phép mở" in tb
    # «cấm» chưa uỷ quyền ⇒ dừng; có uỷ quyền ⇒ bản Europe PMC (miền cấu hình làn) được lưu theo DOI
    url_pku, doi_pku = "https://europepmc.org/articles/PMC9069046", "10.19723/j.issn.1671-167X.2022.02.013"
    cau_hinh = {"nxb": {"europepmc": {"mien": ["europepmc.org"]}}}
    assert P.pham_vi_trang(url_pku, doi_pku, dtv=DTV, cau_hinh=cau_hinh)[0] == P.PV_NGOAI_PHAM_VI
    (tmp_path / DTV.TEN_TEP_UY_QUYEN).write_text(json.dumps({"muc": [{"nxb": PKU, "ngay": "2026-12-13", "can_cu": CAN_CU}]},
                                                            ensure_ascii=False), encoding="utf-8")
    assert P.pham_vi_trang(url_pku, doi_pku, dtv=DTV, cau_hinh=cau_hinh, hom_nay=T0.date())[0] == P.PV_DUOC


def test_doctrine_khop_bang() -> None:
    van_ban = DOCTRINE.read_text(encoding="utf-8")
    assert DTV.lech_doctrine(van_ban) == []
    for t, ten in (("`10.2519/`", JOSPT), ("`10.3171/`", JNS), ("`10.19723/`", PKU)):
        assert any(ten in x for x in DTV.lech_doctrine(van_ban.replace(t, t.strip("`"))))
    i = van_ban.find("## 2septies. ")
    muc = van_ban[i:van_ban.find("\n## ", i + 5)]
    assert PAIN in muc and JCPSP in muc
