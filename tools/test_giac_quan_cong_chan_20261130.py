"""Giác quan hòm việc «cổng nghiên cứu đang chặn» (30/11/2026).

Bác sĩ: «Khi cổng chặn hãy thông báo,việc mở cổng,cho qua cổng là quyền quyết định của tôi». Giác quan chạy
`medical-ebm-automation/tools/nguyen_tac_cong.py thong-bao --json`; ở đây thay bằng một script giả trong thư mục tạm
(repo gốc chạy CI không kèm repo y khoa). Không đọc dữ liệu đề tài thật.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


@pytest.fixture
def tdx():
    sp = importlib.util.spec_from_file_location("_tdx_congchan", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_congchan"] = m
    sp.loader.exec_module(m)
    m._GIAC_QUAN_CHET.clear()
    return m


def _mea(tmp_path: Path, ra: str, ma: int) -> Path:
    goc = tmp_path / "mea"
    (goc / "tools").mkdir(parents=True)
    (goc / "tools" / "nguyen_tac_cong.py").write_text(
        f"import sys\nprint({ra!r})\nsys.exit({ma})\n", encoding="utf-8", newline="\n")
    return goc


def _cong(**kw):
    x = {"study": "c1a", "gate": "G2", "vi_tri": "CHO_KY", "trang_thai": "CHUA_DUOC_TRINH",
         "ly_do_chan": ["nguyên tắc NTC-G2-6 chưa đo được", "sổ khoá: x"], "da_khoa": False}
    x.update(kw)
    return x


def test_moi_cong_chan_la_mot_viec_bac_si_kem_quyen_cho_qua(tmp_path, tdx):
    ds = [_cong(), _cong(gate="G1", vi_tri="DA_KHOA", da_khoa=True, ly_do_chan=["hội đồng còn HỎNG"])]
    viec = tdx.giac_quan_cong_chan(_mea(tmp_path, json.dumps(ds, ensure_ascii=False), 3))
    assert [(v[0], v[1]) for v in viec] == [(2, "👤"), (2, "👤")]
    assert "G2 · c1a ĐANG CHẶN" in viec[0][2] and "NTC-G2-6" in viec[0][2] and "(+1 lý do)" in viec[0][2]
    assert all("QUYỀN CỦA BÁC SĨ" in v[2] for v in viec)
    assert "ĐÃ KHOÁ nhưng nay bị chặn" in viec[1][2] and "ĐÃ KHOÁ" not in viec[0][2]
    assert viec[0][3].endswith("trinh-ky --study c1a --cong G2")
    assert tdx._GIAC_QUAN_CHET == []


def test_khong_cong_nao_chan_thi_khong_viec_va_khong_chet(tmp_path, tdx):
    assert tdx.giac_quan_cong_chan(_mea(tmp_path, "[]", 0)) == []
    assert tdx._GIAC_QUAN_CHET == []


@pytest.mark.parametrize("ra,ma", [
    ("[]", 3),                       # mã 3 mà danh sách rỗng — mâu thuẫn
    (json.dumps([_cong()]), 0),      # mã 0 mà có cổng — mâu thuẫn
    ("không phải json", 3),
    ("[]", 2),                       # mã lỗi
])
def test_dau_ra_bat_thuong_la_giac_quan_chet_khong_phai_xanh(tmp_path, tdx, ra, ma):
    assert tdx.giac_quan_cong_chan(_mea(tmp_path, ra, ma)) == []
    assert len(tdx._GIAC_QUAN_CHET) == 1


def test_vang_cong_cu_la_giac_quan_chet(tmp_path, tdx):
    assert tdx.giac_quan_cong_chan(tmp_path / "khong-co") == []
    # lý do chết phải nói rõ thiếu công cụ (không phải lỗi chạy chung chung) — để biết cần kéo/gộp repo y khoa
    assert len(tdx._GIAC_QUAN_CHET) == 1 and "chưa có nguyen_tac_cong.py" in tdx._GIAC_QUAN_CHET[0]
