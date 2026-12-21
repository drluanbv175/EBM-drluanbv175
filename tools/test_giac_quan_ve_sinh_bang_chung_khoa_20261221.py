"""Giác quan hòm việc «vệ sinh bằng chứng khoá» (21/12/2026 — đánh giá khoá cổng F7/F2).

Hai công cụ chỉ đọc của repo y khoa (`thu_muc_test_exports.py --json`, `neo_bam.py kiem --tat-ca --json`) được thay
bằng script giả trong thư mục tạm (CI repo gốc không kèm repo y khoa). Không đọc dữ liệu đề tài thật.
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
    sp = importlib.util.spec_from_file_location("_tdx_vesinh", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_vesinh"] = m
    sp.loader.exec_module(m)
    m._GIAC_QUAN_CHET.clear()
    return m


def _mea(tmp_path: Path, test=None, neo=None) -> Path:
    """test/neo: (chuỗi in ra, mã thoát) hoặc None (công cụ vắng)."""
    goc = tmp_path / "mea"
    (goc / "tools").mkdir(parents=True)
    for ten, gia in (("thu_muc_test_exports.py", test), ("neo_bam.py", neo)):
        if gia is not None:
            ra, ma = gia
            (goc / "tools" / ten).write_text(f"import sys\nprint({ra!r})\nsys.exit({ma})\n", encoding="utf-8",
                                             newline="\n")
    return goc


_SACH = (json.dumps({"so": 0, "exports": "x", "thu_muc": []}), 0)
_NEO_XANH = (json.dumps([{"study": "c1a", "muc": "xanh", "do": [], "vang": [], "chua_do": []}]), 0)


def test_sach_va_neo_xanh_thi_khong_viec_khong_chet(tmp_path, tdx):
    assert tdx.giac_quan_ve_sinh_bang_chung_khoa(_mea(tmp_path, _SACH, _NEO_XANH)) == []
    assert tdx._GIAC_QUAN_CHET == []


def test_thu_muc_test_sot_la_viec_may_dung_lenh_doi(tmp_path, tdx):
    sot = (json.dumps({"so": 56, "exports": "x", "thu_muc": [{"ten": "PYTEST-A"}]}), 1)
    viec = tdx.giac_quan_ve_sinh_bang_chung_khoa(_mea(tmp_path, sot, _NEO_XANH))
    assert [(v[0], v[1]) for v in viec] == [(3, "🤖")]
    assert "56 thư mục test sót" in viec[0][2] and viec[0][3].endswith("thu_muc_test_exports.py --ap-dung")
    assert tdx._GIAC_QUAN_CHET == []


def test_neo_mau_thuan_la_uu_tien_mot_khong_neo_lai(tmp_path, tdx):
    neo = (json.dumps([{"study": "c1a", "muc": "do", "do": ["sổ cái: lịch sử đã bị SỬA", "vết: XOÁ"], "vang": [],
                        "chua_do": []},
                       {"study": "btm", "muc": "vang", "do": [], "vang": ["sổ cái có 1 bản ghi mới chưa neo"],
                        "chua_do": []},
                       {"study": "moi", "muc": "chua_do", "do": [], "vang": [], "chua_do": ["moi: chưa có neo"]}]), 1)
    viec = tdx.giac_quan_ve_sinh_bang_chung_khoa(_mea(tmp_path, _SACH, neo))
    assert [(v[0], v[1]) for v in viec] == [(1, "🤖"), (4, "🤖"), (4, "🤖")]
    assert "Neo băm c1a MÂU THUẪN: sổ cái: lịch sử đã bị SỬA (+1)" in viec[0][2] and "KHÔNG neo lại" in viec[0][2]
    assert viec[0][3].endswith("neo_bam.py kiem --study c1a")
    assert viec[1][3].endswith("neo_bam.py chup --study btm --ghi") and "1 bản ghi mới" in viec[1][2]
    assert viec[2][3].endswith("neo_bam.py chup --study moi --ghi")
    assert tdx._GIAC_QUAN_CHET == []


@pytest.mark.parametrize("test,neo", [
    (None, _NEO_XANH),                                                     # công cụ vắng
    (_SACH, None),
    (("không phải json", 0), _NEO_XANH),                                   # JSON hỏng
    (_SACH, (json.dumps([{"study": "c1a", "do": [], "vang": []}]), 1)),   # mã 1 mà không có 🔴
    ((json.dumps({"so": 3}), 0), _NEO_XANH),                               # còn sót mà mã 0
    (_SACH, ("[]", 2)),                                                    # mã lạ
])
def test_khong_do_duoc_la_giac_quan_chet_khong_phai_sach(tmp_path, tdx, test, neo):
    tdx.giac_quan_ve_sinh_bang_chung_khoa(_mea(tmp_path, test, neo))
    assert len(tdx._GIAC_QUAN_CHET) == 1


def test_main_goi_giac_quan():
    nguon = (HERE / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    dong = [d.strip() for d in nguon.splitlines() if not d.strip().startswith("#")]
    assert "de_xuat += giac_quan_ve_sinh_bang_chung_khoa()  # đúng khuôn (ưu tiên, nhãn 🤖, mô tả, lệnh)" in dong
    assert "_chay_truoc(giac_quan_ve_sinh_bang_chung_khoa)" in dong


def test_clone_long_co_git_rieng_la_viec_may_doi_ra_ngoai(tmp_path, tdx):
    goc = _mea(tmp_path, _SACH, _NEO_XANH)
    (goc / goc.name / ".git").mkdir(parents=True)           # clone lồng: <repo>/<repo>/.git
    viec = tdx.giac_quan_ve_sinh_bang_chung_khoa(goc)
    assert [(v[0], v[1]) for v in viec] == [(3, "🤖")]
    assert "LỒNG" in viec[0][2] and "mv '" in viec[0][3] and str(goc / goc.name) in viec[0][3]
    assert tdx._GIAC_QUAN_CHET == []


def test_thu_muc_long_khong_co_git_thi_khong_bao(tmp_path, tdx):
    goc = _mea(tmp_path, _SACH, _NEO_XANH)
    (goc / goc.name).mkdir()                                 # thư mục trùng tên nhưng không phải repo
    assert tdx.giac_quan_ve_sinh_bang_chung_khoa(goc) == []
