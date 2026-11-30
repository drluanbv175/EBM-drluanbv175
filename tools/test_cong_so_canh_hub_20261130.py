# -*- coding: utf-8 -*-
"""Phán quyết của cổng không được phụ thuộc chỗ đặt dashboard (30/11/2026) — `verify_dashboard._tep_canh`.

Đo 30/11/2026 sau `EBM_MASTER/tools/sync_all.py`: `audit_ebm_system.py` FAIL 4 lỗi — bản sao
`EBM_MASTER/WEB_DASHBOARDS/WebDashboard_EBM_VanDeCuThe_TienLuongSuyTim_{20260914,20261024,20261105,20261113}.html`
trùng TỪNG BYTE với bản ở `EBM-Dashboards/` (bản gốc ĐẠT, 0 lỗi cứng) nhưng ở hub thì «NGUỒN CẦN BÁC SĨ XEM» vì cổng tìm
`rut-bai-da-xem-xet.json` (bác sĩ ký 24/09) CẠNH dashboard, mà sync_all chỉ chép dashboard, không chép sổ. Cùng một kiểu
tra cứu dùng cho sổ bằng chứng trình duyệt, sổ nợ provenance và kho `toan_van_oa/`.
Sửa: bản sao hub thiếu sổ cạnh nó thì đọc sổ của `EBM-Dashboards/` cùng gốc (MỘT tệp ký, không nhân bản chữ ký).
Fixture tự dựng trong thư mục tạm, ngoại tuyến.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ast
import importlib.util
import json
from datetime import date
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
NGUON = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
_sp = importlib.util.spec_from_file_location("vd_so_canh_hub_3011", NGUON)
VD = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(VD)

IDS = ("41422828",)
KHOA = "pmid:41110921"


def _ky(thu_muc: Path) -> Path:
    """Sổ xem xét rút bài hợp lệ (đủ trường) đặt trong ``thu_muc``."""
    thu_muc.mkdir(parents=True, exist_ok=True)
    tep = thu_muc / VD.SO_RUT_BAI_DA_XEM_XET
    tep.write_text(json.dumps({"muc": [{
        "khoa": KHOA, "thong_bao_ids": list(IDS), "da_xem_boi": "Bác sĩ Thử Nghiệm", "ngay": "2026-09-24",
        "ly_do": "Đã đọc thông báo rút của bản đính chính trùng lặp và các đính chính còn hiệu lực.",
    }]}, ensure_ascii=False), encoding="utf-8", newline="\n")
    return tep


def _ban_sao_hub(goc: Path) -> Path:
    d = goc / "EBM_MASTER" / "WEB_DASHBOARDS"
    d.mkdir(parents=True, exist_ok=True)
    p = d / "WebDashboard_EBM_VanDeCuThe_Thu_20261130.html"
    p.write_text("<html></html>\n", encoding="utf-8", newline="\n")
    return p


BAN_GHI = {"sua_loi_bi_rut": True, "thong_bao_ids": list(IDS), "khoa": KHOA}


def test_ban_sao_hub_doc_so_ky_cua_ebm_dashboards(tmp_path):
    so = _ky(tmp_path / "EBM-Dashboards")
    hub = _ban_sao_hub(tmp_path)
    assert VD._tep_canh(hub, VD.SO_RUT_BAI_DA_XEM_XET) == so.resolve()
    e = VD._da_xem_xet_thong_bao_dinh_chinh(hub, BAN_GHI)
    assert e is not None and e["khoa"] == KHOA


def test_ban_sao_hub_khong_co_so_o_dau_ca_thi_van_chan(tmp_path):
    hub = _ban_sao_hub(tmp_path)
    (tmp_path / "EBM-Dashboards").mkdir()
    assert VD._da_xem_xet_thong_bao_dinh_chinh(hub, BAN_GHI) is None


def test_so_canh_ban_sao_duoc_uu_tien(tmp_path):
    _ky(tmp_path / "EBM-Dashboards")
    hub = _ban_sao_hub(tmp_path)
    rieng = hub.parent / VD.SO_RUT_BAI_DA_XEM_XET
    rieng.write_text(json.dumps({"muc": []}), encoding="utf-8", newline="\n")
    assert VD._tep_canh(hub, VD.SO_RUT_BAI_DA_XEM_XET) == rieng.resolve()
    assert VD._da_xem_xet_thong_bao_dinh_chinh(hub, BAN_GHI) is None


@pytest.mark.parametrize("cha,ong", [("WEB_DASHBOARDS", "khac"), ("khac", "EBM_MASTER"), ("ban_sao", "x")])
def test_thu_muc_khong_phai_hub_giu_hanh_vi_cu(tmp_path, cha, ong):
    """Fixture, bản sao trần: vắng sổ cạnh dashboard là vắng — không lần sang EBM-Dashboards nào khác."""
    _ky(tmp_path / "EBM-Dashboards")
    d = tmp_path / ong / cha
    d.mkdir(parents=True)
    p = d / "x.html"
    p.write_text("<html></html>\n", encoding="utf-8", newline="\n")
    assert VD._tep_canh(p, VD.SO_RUT_BAI_DA_XEM_XET) == (d / VD.SO_RUT_BAI_DA_XEM_XET).resolve()
    assert VD._da_xem_xet_thong_bao_dinh_chinh(p, BAN_GHI) is None


def test_bang_chung_trinh_duyet_va_kho_toan_van_cung_mot_nguon(tmp_path):
    dash = tmp_path / "EBM-Dashboards"
    (dash / "toan_van_oa").mkdir(parents=True)
    url = "https://www.fda.gov/drugs/drug-safety-and-availability/thu"
    (dash / VD.SO_URL_TRINH_DUYET).write_text(json.dumps({"muc": [{
        "url": url, "tieu_de": "FDA Drug Safety Communication thử", "cach": "trinh_duyet_claude",
        "ngay": date.today().isoformat()}]}, ensure_ascii=False), encoding="utf-8", newline="\n")
    hub = _ban_sao_hub(tmp_path)
    ok, _mo_ta = VD.xac_minh_url_bang_trinh_duyet(url, hub)
    assert ok is True
    assert VD._tep_canh(hub, "toan_van_oa") == (dash / "toan_van_oa").resolve()


def _con_doc_canh_dashboard_kieu_cu(cay: ast.AST) -> list[int]:
    """Dòng THI HÀNH còn dựng ``<...>.resolve().parent / <sổ>`` (bỏ qua chú thích/docstring vì đọc trên AST)."""
    ten_so = {"SO_RUT_BAI_DA_XEM_XET", "SO_URL_TRINH_DUYET", "TEN_SO_NO_PROVENANCE"}
    ra = []
    for nut in ast.walk(cay):
        if not (isinstance(nut, ast.BinOp) and isinstance(nut.op, ast.Div)):
            continue
        trai, phai = nut.left, nut.right
        la_parent = (isinstance(trai, ast.Attribute) and trai.attr == "parent"
                     and isinstance(trai.value, ast.Call) and isinstance(trai.value.func, ast.Attribute)
                     and trai.value.func.attr == "resolve")
        la_so = ((isinstance(phai, ast.Name) and phai.id in ten_so)
                 or (isinstance(phai, ast.Constant) and phai.value == "toan_van_oa"))
        if la_parent and la_so:
            ra.append(nut.lineno)
    return ra


def test_moi_diem_doc_so_deu_qua_tep_canh():
    cay = ast.parse(NGUON.read_text(encoding="utf-8"))
    assert _con_doc_canh_dashboard_kieu_cu(cay) == []


def test_ban_dark_analyst_trung_byte_nguon():
    da = REPO / "sync" / "skills" / "dark-analyst" / "tools" / "verify_dashboard.py"
    assert da.read_bytes() == NGUON.read_bytes()
