"""Quy trình thẩm định độc lập bảy bước còn nằm đủ ở ba nơi (bác sĩ 24/12/2026).

Nguyên văn lời bác sĩ đã được `khoa_nguyen_tac.py` khoá (KNT-01.10). Tệp này gác phần khoá đó không thấy: con trỏ ở CLAUDE.md dễ bị cắt khi
tệp sát ngân sách ký tự, bảng bảy bước dễ mất dòng khi sửa, và agent chấm đầu ra dễ mất câu soi khuyến nghị.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import khoa_nguyen_tac as K  # noqa: E402

GOC = K.REPO
QUY_TRINH = ".claude/agents/_TU-CHINH-SUA-PROTOCOL.md"
BAY_BUOC = ("Xác định vấn đề", "Kiểm chứng dữ liệu", "Đánh giá chất lượng bằng chứng", "Phản biện giả thuyết", "Phân tích phương án thay thế",
            "Nhận diện rủi ro", "Kiểm tra tính nhất quán")


def _doc(tep: str) -> str:
    return (GOC / tep).read_text(encoding="utf-8")


def _muc() -> str:
    m = re.search(r"^### 0\.1 THẨM ĐỊNH ĐỘC LẬP.*?(?=^---$|^## )", _doc(QUY_TRINH), re.S | re.M)
    assert m, "mất mục 0.1 trong giao thức"
    return m.group(0)


def test_loi_bac_si_duoc_khoa_va_co_noi_ap_dung():
    muc = next(m for b in K.nap(K.TEP_SO)["bo"] if b["ma"] == "KNT-01" for m in b["muc"] if m["ma"] == "KNT-01.10")
    assert muc["ap_tai"] == [QUY_TRINH] and "Chỉ đề xuất giải pháp sau khi đã so sánh các phương án" in muc["nguyen_van"]


def test_bang_du_bay_buoc_dung_thu_tu_moi_dong_du_ba_o():
    dong = re.findall(r"^\| (\d)\. ([^|]+) \| ([^|]+) \| ([^|]+) \|$", _muc(), re.M)
    assert [(int(so), ten.strip()) for so, ten, _, _ in dong] == list(enumerate(BAY_BUOC, 1))
    assert all(hoi.strip() and lam.strip() for _, _, hoi, lam in dong)


def test_claude_md_nhac_quy_trinh_o_luat_nap_moi_luot():
    dong = [x for x in _doc("CLAUDE.md").splitlines() if x.startswith("- **NGUYÊN TẮC TỔNG NGHIÊN CỨU**")]
    assert len(dong) == 1 and "thẩm định độc lập bảy bước" in dong[0] and "§0.1" in dong[0]


def test_agent_cham_dau_ra_soi_goi_co_khuyen_nghi():
    dong = [x for x in _doc(".claude/agents/tham-dinh-dau-ra.md").splitlines() if x.startswith("**Gói có kết luận hoặc khuyến nghị")]
    assert len(dong) == 1 and "§0.1" in dong[0] and "TRẢ-VỀ-SỬA" in dong[0]


def test_cong_cu_cua_repo_goc_neu_trong_bang_la_co_that():
    ten = set(re.findall(r"`(tools/[a-z_]+\.py)`", _muc()))
    assert ten and all((GOC / t).is_file() for t in ten), ten
    for agent in re.findall(r"`([a-z]+(?:-[a-z]+)+)`", _muc()):
        assert (GOC / ".claude" / "agents" / f"{agent}.md").is_file(), agent
