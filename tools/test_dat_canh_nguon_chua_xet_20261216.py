"""Đặt cạnh: mục mở lại phải trình nguồn CHƯA xét — 16/12/2026.

Lỗi đo thật 16/12: bản DAT-CANH 16/12 trình lại ba mục bác sĩ đã xét 12/12 (38852583→41201884, 29422793→31320109,
28631728→40628573) với ĐÚNG nguồn đã xét. Mục mở lại là đúng luật (PubMed trả thêm 40089151, 40518897 · 33317930,
30848854 · 39718517 chưa xét), nhưng `max(moi)` chọn trên cả danh sách nên nguồn đã xét (điểm cao hơn) thắng và nguồn
mới bị giấu. Ngoại tuyến: dùng lại fixture `gia` của bộ test 18/10 (mạng, verify_dashboard, rút bài đều là hàm giả).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import dat_canh_chung_cu_moi as DC  # noqa: E402
from test_vuot_qua_da_xet_20261018 import gia  # noqa: E402,F401  (fixture dùng chung)

# Nguồn đã xét là guideline năm mới hơn ⇒ điểm CAO hơn nguồn chưa xét: đúng thế bẫy của lỗi thật.
DA_XET_GL = {"pmid": "900", "nam": 2026, "title": "Nguồn ĐÃ xét", "journal": "J", "pubtype": ["Practice Guideline"]}
CHUA_XET = {"pmid": "905", "nam": 2025, "title": "Nguồn CHƯA xét", "journal": "J", "pubtype": ["Meta-Analysis"]}
SO = {"111": {"pmid_moi_da_xet": ["900"], "ket_luan": "da_so_giu", "ngay": "2026-12-12"}}


def test_nguon_chua_xet_bo_nguon_da_xet():
    assert DC.nguon_chua_xet("111", [DA_XET_GL, CHUA_XET], SO) == [CHUA_XET]


def test_nguon_chua_xet_khong_co_so_tra_ca_danh_sach():
    assert DC.nguon_chua_xet("222", [DA_XET_GL, CHUA_XET], SO) == [DA_XET_GL, CHUA_XET]


def test_nguon_chua_xet_moi_nguon_deu_da_xet_tra_ca_danh_sach():
    """Mục `can_cap_nhat` (chưa đóng) vẫn có nguồn để trình làm lời nhắc — không bao giờ trả rỗng."""
    so = {"111": {"pmid_moi_da_xet": ["900"], "ket_luan": "can_cap_nhat"}}
    assert DC.nguon_chua_xet("111", [DA_XET_GL], so) == [DA_XET_GL]


def test_dau_cuoi_muc_mo_lai_trinh_nguon_chua_xet(gia):  # noqa: F811  (tham số là fixture nhập ở trên)
    dash, moi = gia
    moi["111"] = [DA_XET_GL, CHUA_XET]
    (dash / "vuot-qua-da-xet.json").write_text(json.dumps({"muc": SO}), encoding="utf-8")
    assert DC.main() == 0
    bc = next((dash / "derivatives").glob("DAT-CANH-CHUNG-CU-MOI_*.md")).read_text(encoding="utf-8")
    khoi = bc.split("## ")[1:]
    muc_111 = next(k for k in khoi if "PMID 111" in k)
    assert "PMID 905" in muc_111 and "Nguồn CHƯA xét" in muc_111, "phải trình nguồn chưa xét"
    assert "Nguồn ĐÃ xét" not in muc_111, "không được trình lại nguồn bác sĩ đã xét"
    assert "MỞ LẠI vì có nguồn chưa xét" in muc_111 and "2026-12-12: PMID 900" in muc_111
    muc_222 = next(k for k in khoi if "PMID 222" in k)
    assert "MỞ LẠI" not in muc_222, "mục chưa có trong sổ không mang dòng mở lại"
