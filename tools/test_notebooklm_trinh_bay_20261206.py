"""Kênh NotebookLM đi qua nguồn chuẩn trình bày toàn hệ (06/12/2026).

Bác sĩ 06/12/2026: «Không riêng gì Obsidian mà là vấn đề của hệ thống và phải luôn thể hiện sự đồng bộ từ hệ thống,
Endnote,Obsidian.....». Trước ngày này `EBM_MASTER/tools/notebooklm_export.py` (ngoài git) tự trình bày: tên mục «Nên làm ngay»
lệch chuẩn «Nên làm hiện nay», ghi chú vận hành dính trong trường, ngày ISO, CHỮ HOA nhấn mạnh giữ nguyên. Nay nguồn ở
`sync/ebm-master-tools/` và mọi chữ đi qua `trinh_bay_chuan.py`.
"""
from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NGUON = REPO / "sync" / "ebm-master-tools" / "notebooklm_export.py"


def _nap():
    sp = importlib.util.spec_from_file_location("notebooklm_export_kiem", NGUON)
    mod = importlib.util.module_from_spec(sp)
    sys.modules["notebooklm_export_kiem"] = mod
    sp.loader.exec_module(mod)
    return mod


DATA = {
    "meta": {"question": "Tăng huyết áp ở người CAO TUỔI", "eyebrow": "Tim mạch · ngoại trú", "updated": "2026-12-06",
             "pico": {"P": "Người ≥ 80 tuổi", "I": "Hạ áp", "C": "Không", "O": "Đột quỵ"}},
    "summary": {"conclusion": "KHÔNG nới đích chỉ vì tuổi.", "doNow": ["Đo HA tại nhà", "đánh giá SUY YẾU"],
                "dontDo": ["Hạ áp quá mức"], "redFlags": ["HA ≥ 180/120 kèm triệu chứng"]},
    "items": [{"id": "ITEM-01", "title": "ESC 2024 — THA người rất già", "pmid": "39210715", "gradeLevel": "high",
               "decision": "apply", "action": "Điều trị như người trẻ hơn NẾU DUNG NẠP TỐT. Thẩm định máy trong phiên "
               "(06/12/2026) · chưa qua người kiểm", "effectText": "ACG 2026 (GRADE; đọc toàn văn 30/10/2026): ≥20 u tuyến",
               "flag": "Cần bác sĩ duyệt chiều · ưu tiên tuần này"}],
}


def test_render_theo_nguon_chuan():
    m = _nap()
    md = m.render(DATA, "WebDashboard_EBM_X.html")
    T = m.TBC
    for _, tieu in T.MUC_TOM_TAT:                         # tên bốn mục — một bộ chữ mọi kênh
        assert "## " + tieu in md
    assert "Nên làm ngay" not in md
    assert "Cập nhật: 06/12/2026" in md and "2026-12-06" not in md
    assert "# Tăng huyết áp ở người cao tuổi" in md      # CHỮ HOA nhấn mạnh ⇒ chữ thường (tiêu đề)
    # ghi chú vận hành TÁCH khỏi trường, sang mục đối chiếu / việc chờ bác sĩ
    dong_hd = next(x for x in md.splitlines() if x.startswith("- **Khuyến cáo / hành động:**"))
    assert "Thẩm định máy" not in dong_hd
    assert "#### " + T.TIEU_DE_DOI_CHIEU in md and "Thẩm định máy trong phiên (06/12/2026) · Chưa qua người kiểm" in md
    assert "#### ⚑ " + T.TIEU_DE_CHO_BAC_SI in md and "Cần bác sĩ duyệt chiều · Ưu tiên tuần này" in md
    # v1.2: không cắt trong ngoặc — hiệu số nằm nguyên trong trường của nó
    assert "ACG 2026 (GRADE; đọc toàn văn 30/10/2026): ≥20 u tuyến" in md
    assert "Cần bác sĩ kiểm chứng" in md and "PMID 39210715" in md
    assert T.chuan_hoa_md(md) == md                       # đã qua cửa ra Markdown chung (điểm bất động)


def test_render_goi_nguon_chuan():
    cay = ast.parse(NGUON.read_text(encoding="utf-8"))
    ham = next(n for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and n.name == "render")
    goi = {n.func.attr for n in ast.walk(ham) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
           and isinstance(n.func.value, ast.Name) and n.func.value.id == "TBC"}
    assert {"the_muc", "md_ket_luan", "md_ghi_chu_muc", "chuan_hoa_md", "ngay_vn", "md_nhan_manh"} <= goi


def test_nguon_notebooklm_trong_danh_sach_dong_bo_hub():
    sp = importlib.util.spec_from_file_location("dbh_kiem", REPO / "tools" / "dong_bo_cong_cu_hub.py")
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    assert "notebooklm_export.py" in mod.DANH_SACH
