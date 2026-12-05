"""Giác quan «Research Governor lượt tuần»: sổ khoá/CAPA của đề tài đổi SAU lượt ⇒ ⚪, không báo số cũ (03/12/2026).

Sự cố: lượt governor lưu lúc 05:30Z ngày 02/12 ghi «VỠ KHOÁ G1/G3 — CAPA-20261202-01 đang khắc phục»; CAPA được ĐÓNG lúc
09:16Z cùng ngày. Giác quan chỉ xét TUỔI lượt (hạn 8 ngày) nên hòm việc vẫn in «🔴 VỠ KHOÁ» ưu tiên 1 cho bác sĩ suốt nhiều
giờ — báo đỏ giả (CLAUDE.md §0.2: «không đo được» ≠ «có vấn đề»). Giờ: tệp trạng thái QMS của đề tài sửa sau mốc lượt ⇒ kết
quả lượt của RIÊNG đề tài đó thành ⚪ «chưa đo lại» kèm lệnh chạy lượt; đề tài khác giữ nguyên. Dựng tệp giả trong thư mục
tạm, không đọc dữ liệu đề tài thật. Cần bác sĩ kiểm chứng.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LUC = dt.datetime(2026, 12, 2, 5, 30, tzinfo=dt.timezone.utc)
BAY_GIO = dt.datetime(2026, 12, 2, 21, 20, tzinfo=dt.timezone.utc)


@pytest.fixture
def tdx():
    sp = importlib.util.spec_from_file_location("_tdx_governor_qms", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_governor_qms"] = m
    sp.loader.exec_module(m)
    m._GIAC_QUAN_CHET.clear()
    m._CHUA_DO.clear()
    return m


def _st(ma: str, **kw):
    st = {"study": ma, "vo_khoa": [], "viec_he": [], "cho_nguoi": [], "goi_ky": [], "khong_do": [],
          "cong_chan_bao": []}
    st.update(kw)
    return st


def _mea(tmp_path: Path, *de_tai) -> Path:
    goc = tmp_path / "mea"
    (goc / "state" / "governor").mkdir(parents=True)
    kq = {"schema": "ebm.governor_luot/1", "luc": LUC.isoformat(), "de_tai": list(de_tai),
          "khong_do_chung": [], "viec_he_chung": []}
    (goc / "state" / "governor" / "luot-gan-nhat.json").write_text(json.dumps(kq, ensure_ascii=False),
                                                                   encoding="utf-8")
    return goc


def _tep(goc: Path, ma: str, ten: str, luc: dt.datetime) -> Path:
    p = goc / "exports" / ma / "qms" / ten
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{}", encoding="utf-8")
    os.utime(p, (luc.timestamp(), luc.timestamp()))
    return p


VO = {"mo_ta": "ĐÃ KHOÁ mà nay bị chặn — cổng G1 đang chặn: CAPA CAPA-1 (DANG_KHAC_PHUC)", "lenh": "x vo"}


def test_capa_dong_sau_luot_thi_vo_khoa_cu_thanh_chua_do(tmp_path, tdx):
    """Đúng ca 02/12: lượt 05:30Z báo vỡ khoá vì CAPA mở; CAPA sửa 09:16Z ⇒ không in 🔴, ghi ⚪ có lệnh chạy lượt."""
    goc = _mea(tmp_path, _st("c1a", vo_khoa=[VO, VO], viec_he=[{"mo_ta": "việc cũ"}]))
    _tep(goc, "c1a", "SO_KHOA.json", LUC - dt.timedelta(minutes=7))
    _tep(goc, "c1a", "CAPA/CAPA-1.json", LUC + dt.timedelta(hours=3, minutes=46))
    viec = tdx.giac_quan_governor_nghien_cuu(goc, bay_gio=BAY_GIO)
    assert viec == []
    assert len(tdx._CHUA_DO) == 1
    assert "c1a" in tdx._CHUA_DO[0] and "qms/CAPA/CAPA-1.json" in tdx._CHUA_DO[0]
    assert "chưa đo lại" in tdx._CHUA_DO[0] and "governor_nghien_cuu.py luot --ghi" in tdx._CHUA_DO[0]
    assert tdx._GIAC_QUAN_CHET == []


def test_so_khoa_chup_lai_sau_luot_cung_la_chua_do(tmp_path, tdx):
    goc = _mea(tmp_path, _st("btm", vo_khoa=[{"mo_ta": "G1 đổi ngoài CAPA"}]))
    _tep(goc, "btm", "SO_KHOA.json", LUC + dt.timedelta(minutes=1))
    assert tdx.giac_quan_governor_nghien_cuu(goc, bay_gio=BAY_GIO) == []
    assert "qms/SO_KHOA.json" in tdx._CHUA_DO[0]


def test_qms_cu_hon_luot_thi_van_bao_vo_khoa(tmp_path, tdx):
    """Không có sự kiện sau lượt ⇒ lượt vẫn là hiện hành, vỡ khoá vẫn 🔴 ưu tiên 1 (không giấu vỡ khoá thật)."""
    goc = _mea(tmp_path, _st("c1a", vo_khoa=[VO]))
    _tep(goc, "c1a", "SO_KHOA.json", LUC - dt.timedelta(hours=1))
    _tep(goc, "c1a", "CAPA/CAPA-1.json", LUC - dt.timedelta(minutes=1))
    viec = tdx.giac_quan_governor_nghien_cuu(goc, bay_gio=BAY_GIO)
    assert [(v[0], v[1]) for v in viec] == [(1, "🤖")] and "🔴 VỠ KHOÁ" in viec[0][2]  # 05/12: việc hệ (P-13)
    assert tdx._CHUA_DO == []


def test_khong_co_thu_muc_qms_thi_giu_ket_qua_luot(tmp_path, tdx):
    goc = _mea(tmp_path, _st("c1a", vo_khoa=[VO]))
    assert [v[0] for v in tdx.giac_quan_governor_nghien_cuu(goc, bay_gio=BAY_GIO)] == [1]


def test_vet_kiem_toan_khong_phai_trang_thai(tmp_path, tdx):
    """Nhật ký vết kiểm toán ghi sau lượt KHÔNG làm lượt cũ (chỉ tệp trạng thái sổ khoá/CAPA mới tính)."""
    goc = _mea(tmp_path, _st("c1a", vo_khoa=[VO]))
    _tep(goc, "c1a", "VET_KIEM_TOAN.jsonl", LUC + dt.timedelta(hours=2))
    assert [v[0] for v in tdx.giac_quan_governor_nghien_cuu(goc, bay_gio=BAY_GIO)] == [1]
    assert tdx._CHUA_DO == []


def test_chi_de_tai_co_su_kien_thanh_chua_do_de_tai_khac_giu_nguyen(tmp_path, tdx):
    goc = _mea(tmp_path, _st("c1a", vo_khoa=[VO]),
               _st("btm", viec_he=[{"mo_ta": "hợp đồng SAP lệch", "lenh": "x he"}]))
    _tep(goc, "c1a", "CAPA/CAPA-1.json", LUC + dt.timedelta(hours=1))
    _tep(goc, "btm", "SO_KHOA.json", LUC - dt.timedelta(hours=1))
    viec = tdx.giac_quan_governor_nghien_cuu(goc, bay_gio=BAY_GIO)
    assert [(v[0], v[1]) for v in viec] == [(2, "🤖")] and "btm: hệ còn 1 việc" in viec[0][2]
    assert len(tdx._CHUA_DO) == 1 and "· c1a:" in tdx._CHUA_DO[0]


@pytest.mark.parametrize("ma", ["../x", "a/b", ".an", ""])
def test_ma_de_tai_la_khong_ra_ngoai_exports(tmp_path, tdx, ma):
    # Đặt sẵn tệp «mới hơn lượt» đúng nơi mã lạ trỏ tới ⇒ thiếu rào thì hàm SẼ trả kết quả (test không xanh nhờ vắng tệp).
    _tep(tmp_path, ma, "SO_KHOA.json", LUC + dt.timedelta(hours=1))
    assert tdx._qms_doi_sau(tmp_path, ma, LUC) is None
