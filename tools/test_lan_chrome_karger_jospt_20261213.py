# -*- coding: utf-8 -*-
"""Cấu hình làn Chrome cho karger.com và www.jospt.org đo thật 13/12/2026 — `tools/lan_chrome/cau_hinh.json`.

Đo thật trên Chrome macOS của bác sĩ (phiên uỷ quyền 20261213-095203, lời bác sĩ «Giải quyết hết hàng chờ Chrome»): hai miền
chưa có cấu hình ⇒ `toan-van` trả mã 3 «chưa có cấu hình ĐÃ KIỂM». Chạy thử bằng `--cau-hinh` thì cổng nội dung của `nhan` nhận:
- karger.com: PMID 38972312 và 35130544 (Kidney Blood Press Res, Open Access) — `.article-body` 34–35 nghìn ký tự, PDF từ meta
  citation_pdf_url; bài khoá (PMID 41790582) chuyển `article-abstract?redirectedFrom=fulltext` ⇒ dấu URL chung đã bắt.
- www.jospt.org: PMID 35881705 (CPG) — `.hlFld-Fulltext`, PDF theo khuôn /doi/pdf/{doi}.
Phạm vi được lưu (Karger, JOSPT thuộc bảng «cấm» — chỉ khi còn uỷ quyền đọc của bác sĩ) do `phien_uy_quyen_chrome --kiem`
quyết; test này chỉ chốt phần CẤU HÌNH TRANG và chốt rằng hai NXB vẫn nằm trong bảng «cấm» (cấu hình không nới điều khoản).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import doc_toan_van_co_nguoi as DTV  # noqa: E402
import lan_chrome as L  # noqa: E402

CAU_HINH = json.loads((REPO / "tools" / "lan_chrome" / "cau_hinh.json").read_text(encoding="utf-8"))


def test_khuon_hop_le_va_hai_mien_moi():
    assert L.kiem_cau_hinh(CAU_HINH) == []
    assert L.tim_nxb("karger.com", CAU_HINH)[0] == "karger"
    assert L.tim_nxb("KARGER.COM", CAU_HINH)[0] == "karger"  # khớp không phân biệt hoa thường
    assert L.tim_nxb("www.jospt.org", CAU_HINH)[0] == "jospt"


def test_mien_gia_mao_khong_nhan_cau_hinh():
    for host in ("notkarger.com", "karger.com.evil.com", "evilkarger.com", "www.jospt.org.evil.com", "jospt.org.evil.com"):
        assert L.tim_nxb(host, CAU_HINH) == (None, None), host


def test_dien_cau_hinh_karger():
    url = "https://karger.com/kbr/article/47/5/291/824470/The-Effect-of-Allopurinol-on-Renal-Outcomes-in"
    o = L.dien_cau_hinh(CAU_HINH["nxb"]["karger"], url, "10.1159/000522248", CAU_HINH["dau_khong_quyen_url"])
    assert o["chon"] == ".article-body" and o["min"] == 12000 and o["pdf"] == "meta"
    assert "redirectedFrom=fulltext" in o["dauKhongQuyenUrl"]  # bài khoá của Karger bị dấu URL chung bắt


def test_dien_cau_hinh_jospt_thay_doi_vao_khuon_pdf():
    url = "https://www.jospt.org/doi/10.2519/jospt.2022.11062"
    o = L.dien_cau_hinh(CAU_HINH["nxb"]["jospt"], url, "10.2519/jospt.2022.11062", CAU_HINH["dau_khong_quyen_url"])
    assert o["chon"] == ".hlFld-Fulltext" and o["min"] == 12000
    assert o["pdf"] == "/doi/pdf/10.2519/jospt.2022.11062"


def test_moc_kiem_ghi_pmid_do_that():
    assert all(p in CAU_HINH["nxb"]["karger"]["kiem_lan_cuoi"] for p in ("38972312", "35130544"))
    assert "35881705" in CAU_HINH["nxb"]["jospt"]["kiem_lan_cuoi"]


def test_cau_hinh_trang_khong_noi_dieu_khoan_nxb():
    assert DTV.DIEU_KHOAN_NXB["Karger"]["ket_luan"] == "cam"
    assert DTV.DIEU_KHOAN_NXB["JOSPT, Inc. (J Orthop Sports Phys Ther)"]["ket_luan"] == "cam"
