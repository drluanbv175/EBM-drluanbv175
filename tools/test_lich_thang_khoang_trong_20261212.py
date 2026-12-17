# -*- coding: utf-8 -*-
"""Chốt lượt lịch tháng cho vòng khoảng trống (12/12/2026, nhóm G3 + nối G4/G5).

Bác sĩ: «…với các khoảng trống cũng phải tự động hoàn thiện giúp tôi…» (08:50) · «Ghép G vào» (08:55) · «Gộp» rồi
«Sau đó hoàn thiện các vấn đè còn lại» (12/12/2026). Tác vụ tháng `cap-nhat-thang-ebm` chạy: 4c tìm ứng viên (PubMed miễn phí)
→ 4d hàng chờ bản nối tiếp (G5) → 4e đề xuất watchlist (G4) → 5 gói duyệt. Các chốt dưới khoá: đúng thứ tự, đã khai quyền,
lượt lịch không vượt thẩm quyền (không áp watchlist, không gọi API trả phí, không ghi EndNote), hai công cụ G4/G5 không mạng.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "sync" / "scheduled-tasks" / "cap-nhat-thang-ebm" / "SKILL.md"
QUYEN = ROOT / "sync" / "quyen-lich-nen.json"
LENH_KHOANG_TRONG = (
    "python3 tools/tim_chung_cu_khoang_trong.py --phong-ngay --top 1000",
    "python3 tools/hang_cho_ban_noi_tiep.py --ghi",
    "python3 tools/de_xuat_watchlist_khoang_trong.py --ghi",
)
MO_DAU_BUOC = ("4c. `%s`" % LENH_KHOANG_TRONG[0], "4d. `%s`" % LENH_KHOANG_TRONG[1], "4e. `%s`" % LENH_KHOANG_TRONG[2],
               "5. GÓI DUYỆT CHỨNG CỨ")
CAM_TRONG_LUOT_LICH = ("ap_dung_de_xuat_watchlist", "--goi-api", "--ghi-endnote", "nap_endnote_chu_de")
MODULE_MANG = {"socket", "urllib", "http", "requests", "httpx", "aiohttp", "subprocess", "anthropic"}


def _lenh_thang() -> list[str]:
    return json.loads(QUYEN.read_text(encoding="utf-8"))["tac_vu"]["cap-nhat-thang-ebm"]["lenh"]


def test_buoc_4c_4d_4e_dung_thu_tu_truoc_goi_duyet():
    dong = SKILL.read_text(encoding="utf-8").splitlines()
    vi_tri = []
    for mo_dau in MO_DAU_BUOC:
        khop = [i for i, x in enumerate(dong) if x.startswith(mo_dau)]
        assert len(khop) == 1, "SKILL phải có đúng một dòng mở đầu %r (thấy %d)" % (mo_dau, len(khop))
        vi_tri.append(khop[0])
    assert vi_tri == sorted(vi_tri), "thứ tự sai: 4c tìm → 4d hàng chờ → 4e đề xuất → 5 gói duyệt (%s)" % vi_tri


def test_lenh_vong_khoang_trong_da_khai_quyen_lich():
    lenh = _lenh_thang()
    for x in LENH_KHOANG_TRONG:
        assert lenh.count(x) == 1, "chưa khai (hoặc khai trùng) %r ở sync/quyen-lich-nen.json" % x


def test_luot_lich_thang_khong_ap_watchlist_khong_goi_api_khong_ghi_endnote():
    for x in _lenh_thang():
        for cam in CAM_TRONG_LUOT_LICH:
            assert cam not in x, "lượt lịch tháng khai lệnh vượt thẩm quyền: %r chứa %r" % (x, cam)


def test_cong_cu_g4_g5_khong_mang():
    for ten in ("hang_cho_ban_noi_tiep.py", "de_xuat_watchlist_khoang_trong.py"):
        cay = ast.parse((ROOT / "tools" / ten).read_text(encoding="utf-8"))
        goc = set()
        for nut in ast.walk(cay):
            if isinstance(nut, ast.Import):
                goc |= {a.name.split(".")[0] for a in nut.names}
            elif isinstance(nut, ast.ImportFrom) and nut.module:
                goc.add(nut.module.split(".")[0])
        assert not (goc & MODULE_MANG), "%s nhập module mạng/tiến trình con: %s" % (ten, sorted(goc & MODULE_MANG))
