# -*- coding: utf-8 -*-
"""Hòm việc: nhãn thẩm quyền khớp danh mục ĐÓNG và khâu đang mở (05/12/2026 — kiểm toán hệ nghiên cứu, việc M2 + M3).

M2 — cảm biến Research Governor ghi mọi «VỠ KHOÁ» là 👤 «mở lại bước đã khoá là quyền bác sĩ». Danh mục thẩm quyền
ĐÓNG TQ-01..15 không có loại đó (NTD-01) và P-13 (bác sĩ 03/12/2026, nguyên văn «Một cổng đã khóa không bao giờ bị chỉnh
sửa trực tiếp; nó chỉ được thay thế bằng một phiên bản mới thông qua quy trình thay đổi có kiểm soát.») giao đường
thay phiên bản qua CAPA — việc hệ. Kết quả cũ: NTD-01 dán thêm «[ngoài danh mục — hệ làm]» lên chính dòng ghi «quyền bác
sĩ». Nay dòng sinh ra là 🤖 với đường P-13, phần người (PI xác nhận CAPA nghiêm trọng) nêu đúng chỗ.

M3 — dòng «C1a: G0 chờ PI chốt» viết cứng căn cứ «exports/<C1a>/…» (khuôn không mở được) và không nhìn khâu đang mở
(G0 của C1a đang MỞ CÓ KIỂM SOÁT bởi CAPA-20261203-01 từ 03/12). Kiểm HÀNH VI của hàm thuần `viec_g0_c1a` và dòng
thi hành nối nó. Ngoại tuyến, thư mục tạm, không đọc dữ liệu đề tài thật.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import nguyen_tac_duyet as NTD  # noqa: E402
import tu_de_xuat_viec as T  # noqa: E402


@pytest.fixture(autouse=True)
def _sach():
    T._CHUA_DO.clear()
    T._GIAC_QUAN_CHET.clear()
    yield
    T._CHUA_DO.clear()
    T._GIAC_QUAN_CHET.clear()


def _goc(tmp_path: Path, nut=(), huong_dan: bool = False) -> tuple[Path, Path]:
    goc, mea = tmp_path / "goc", tmp_path / "goc" / "medical-ebm-automation"
    (mea / "exports" / T.C1A).mkdir(parents=True)
    for t in nut:
        (goc / t).write_text("#!/bin/sh\n", encoding="utf-8")
    if huong_dan:
        (mea / "exports" / T.C1A / T.HUONG_DAN_G0_C1A).write_text("# hướng dẫn\n", encoding="utf-8")
    return goc, mea


# ─────────────────────────────────────────────────────────── M3: dòng G0 C1a theo khâu đang mở
def test_g0_mo_boi_capa_la_viec_he(tmp_path):
    goc, mea = _goc(tmp_path, nut=("Chot G0 C1a.command",), huong_dan=True)
    uu, nhan, mo_ta, lenh = T.viec_g0_c1a(("G0", "CAPA-20261203-01"), mea, goc)
    assert (uu, nhan) == (2, "🤖")
    assert "MỞ CÓ KIỂM SOÁT bởi CAPA-20261203-01" in mo_ta and "P-13" in mo_ta and "PI chốt lại G0" in mo_ta
    assert "một cú đúp" not in mo_ta and "Chot G0" not in lenh  # không mời bấm nút chốt bản đang sửa
    assert f"capa.py xem --study {T.C1A} --ma CAPA-20261203-01" in lenh and "buoc_dang_mo.py" in lenh


def test_g0_khau_hien_hanh_la_viec_pi_voi_duong_dan_that(tmp_path):
    goc, mea = _goc(tmp_path, nut=("Chot G0 C1a.command", "Chot G0 C1a.ps1"), huong_dan=True)
    uu, nhan, mo_ta, lenh = T.viec_g0_c1a(("G0", None), mea, goc)
    assert (uu, nhan) == (1, "👤") and mo_ta.endswith("— một cú đúp")
    assert "«Chot G0 C1a.command» (Mac) / «Chot G0 C1a.ps1» (Windows)" in lenh
    assert f"medical-ebm-automation/exports/{T.C1A}/{T.HUONG_DAN_G0_C1A} BƯỚC 0b" in lenh
    assert "<" not in lenh and "…" not in lenh  # NTD-00 «đủ thông tin»: không còn khuôn không mở được
    assert NTD.phan_loai(mo_ta, lenh) == "TQ-01"


def test_g0_khong_co_tep_thi_khong_neu_tep_ma(tmp_path):
    goc, mea = _goc(tmp_path)
    uu, nhan, mo_ta, lenh = T.viec_g0_c1a(("G0", None), mea, goc)
    assert (uu, nhan) == (1, "👤") and "một cú đúp" not in mo_ta
    assert "Chot G0" not in lenh and T.HUONG_DAN_G0_C1A not in lenh and "buoc_dang_mo.py" in lenh


def test_khong_do_duoc_khau_thi_giu_viec_bac_si(tmp_path):
    goc, mea = _goc(tmp_path, huong_dan=True)
    uu, nhan, _mo_ta, lenh = T.viec_g0_c1a(None, mea, goc)
    assert (uu, nhan) == (1, "👤") and T.HUONG_DAN_G0_C1A in lenh


@pytest.mark.parametrize("khau", [("G1", None), ("G2", "CAPA-X"), ("G10", None)])
def test_khau_sau_g0_la_hai_phep_do_lech_chua_do(tmp_path, khau):
    goc, mea = _goc(tmp_path, nut=("Chot G0 C1a.command",), huong_dan=True)
    assert T.viec_g0_c1a(khau, mea, goc) is None
    assert len(T._CHUA_DO) == 1 and "hai phép đo lệch" in T._CHUA_DO[0] and khau[0] in T._CHUA_DO[0]


def test_dong_thi_hanh_noi_khau_cho_g0_va_cong_cung():
    """Khớp DÒNG THI HÀNH (không khớp cả tệp): đo khâu một lần, dòng G0 đi qua viec_g0_c1a, không còn dòng viết cứng."""
    dong = [x.strip() for x in (TOOLS / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines()]
    assert ('_khau_c1a = khau_can_hoan_thien(_GOC_MEA, C1A) if ("CHƯA được bác sĩ chốt" in out or _so_cc) '
            'else None') in dong
    assert "_g0 = viec_g0_c1a(_khau_c1a, _GOC_MEA)" in dong
    assert "de_xuat.append(viec_cong_cung_c1a(_so_cc, _khau_c1a))" in dong
    assert not any("exports/<C1a>/" in x for x in dong if not x.startswith("#"))


# ─────────────────────────────────────────────────────────── M2: vỡ khoá là việc hệ theo P-13
def test_vo_khoa_la_viec_he_va_khong_bi_ntd01_dan_nhan_nguoc(tmp_path):
    import datetime as dt
    import json

    goc = tmp_path / "mea"
    (goc / "state" / "governor").mkdir(parents=True)
    st = {"study": "btm", "vo_khoa": [{"nguon": "so_khoa", "mo_ta": "G1 KHOÁ BỊ PHÁ", "lenh": "x kiem"}],
          "viec_he": [], "cho_nguoi": [], "goi_ky": [], "khong_do": [], "cong_chan_bao": []}
    (goc / "state" / "governor" / "luot-gan-nhat.json").write_text(json.dumps(
        {"schema": "ebm.governor_luot/1", "luc": "2026-12-05T01:00:00+00:00", "de_tai": [st], "khong_do_chung": [],
         "viec_he_chung": []}, ensure_ascii=False), encoding="utf-8")
    viec = T.giac_quan_governor_nghien_cuu(goc, bay_gio=dt.datetime(2026, 12, 5, 9, tzinfo=dt.timezone.utc))
    assert len(viec) == 1
    uu, nhan, mo_ta, lenh = viec[0]
    assert (uu, nhan, lenh) == (1, "🤖", "x kiem")
    assert "🔴 VỠ KHOÁ — G1 KHOÁ BỊ PHÁ" in mo_ta and "phiên bản mới qua CAPA (P-13" in mo_ta
    assert "quyền bác sĩ" not in mo_ta
    # NTD chỉ đụng dòng 👤 ⇒ dòng 🤖 đi qua nguyên vẹn, không bị dán «[NTD-01 ngoài danh mục…]».
    ra, bc = NTD.chuan_hoa(viec, ten_tq={}, goc_mea=goc, chay=lambda *a, **k: (0, "", ""))
    assert ra == [tuple(viec[0])] and bc["ngoai_danh_muc"] == []
