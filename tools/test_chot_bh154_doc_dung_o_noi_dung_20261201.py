"""BH154 tái phát GIẢ 01/12/2026 — PR #546 đổi mỗi việc của giác quan PR chờ gộp từ (ưu tiên, nội dung, lệnh) thành
(ưu tiên, người làm, nội dung, lệnh); phép thử đơn vị được sửa theo, nhưng chốt bài học vẫn đọc chỉ số [1] (nay là ô «🤖»)
nên báo «PR xếp chồng không được nêu» dù hành vi đúng. Chốt bài học không chạy trong CI ⇒ CI #546 xanh mà chốt mục.

Phép thử này đưa CHÍNH chốt BH154 vào `pytest tools/` của CI: đổi hình dạng kết quả lần sau mà quên chốt thì CI đỏ ngay.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_TEP = Path(__file__).resolve().parent / "chot_hoi_quy_bai_hoc.py"
_sp = importlib.util.spec_from_file_location("chot_bh154", _TEP)
C = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(C)


def test_chot_bh154_xanh_tren_ma_song():
    ok, ct = C.bh154_hom_viec_mot_cua_pr_va_quyet_dinh_the_tuan()
    assert ok, ct


def test_chot_bh154_doc_theo_chu_khong_theo_chi_so():
    """Dòng thi hành của chốt không được đọc ô cố định ra[0][1] — đó là ô «người làm» từ 01/12/2026."""
    van = _TEP.read_text(encoding="utf-8")
    dau = van.index("def bh154_hom_viec_mot_cua_pr_va_quyet_dinh_the_tuan")
    than = van[dau:van.index("\ndef ", dau + 1)]
    dong_thi_hanh = [d for d in than.splitlines() if "XẾP CHỒNG" in d and not d.lstrip().startswith("#")]
    assert dong_thi_hanh, "chốt BH154 không còn kiểm PR xếp chồng"
    assert not any("ra[0][1]" in d for d in dong_thi_hanh), dong_thi_hanh
