"""BH72 phân biệt «không đo được» với «cổng không bắt lỗi» (29/12/2026).

Canary chuỗi cổng chết lúc nạp vì máy không có numpy, chưa thử cổng nào, mà chốt báo «lỗi gài KHÔNG bị cổng nào bắt». Hai việc khác nhau:
một bên phải sửa canary, một bên phải sửa cổng. Canary ở đây là tệp giả trong thư mục tạm, không đụng repo y khoa."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_TEN = "chot_bh72_khong_do_duoc"
_sp = importlib.util.spec_from_file_location(_TEN, Path(__file__).resolve().parent / "chot_hoi_quy_bai_hoc.py")
CHOT = importlib.util.module_from_spec(_sp)
sys.modules[_TEN] = CHOT
_sp.loader.exec_module(CHOT)

UTF8 = "import sys; sys.stdout.reconfigure(encoding='utf-8')\n"


@pytest.mark.parametrize(("canary", "dat", "co", "khong"), [
    ("import thu_vien_khong_co_that", False, "KHÔNG ĐO ĐƯỢC", "KHÔNG bị cổng nào bắt"),
    ("print('[✅ BẮT ĐƯỢC] A'); print('[❌ LỌT] B'); sys.exit(1)", False, "KHÔNG bị cổng nào bắt: [❌ LỌT] B", "KHÔNG ĐO ĐƯỢC"),
    ("print('[❌ LỌT] B'); sys.exit(1)", False, "KHÔNG bị cổng nào bắt: [❌ LỌT] B", "KHÔNG ĐO ĐƯỢC"),
    ("print('[✅ BẮT ĐƯỢC] A')", True, "1/1 lỗi gài", "KHÔNG"),
])
def test_noi_dung_viec(tmp_path, monkeypatch, canary, dat, co, khong):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "thu_dau_cuoi_cong_nghien_cuu.py").write_text(UTF8 + canary, encoding="utf-8")
    monkeypatch.setattr(CHOT, "_goc_mea", lambda: tmp_path)
    kq, chu = CHOT.bh70_canary_cong_nghien_cuu_phai_chay_va_phai_bat_duoc()
    assert kq is dat and co in chu and khong not in chu, chu
    if "KHÔNG ĐO ĐƯỢC" in chu:
        assert "No module named 'thu_vien_khong_co_that'" in chu, "phải nêu đúng lý do canary chết"
