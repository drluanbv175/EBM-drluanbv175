#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt: bộ năm `--online` chấm chủ đề ĐÚNG MỘT LẦN và KHÔNG nuốt kết quả (12/12/2026).

LỖI THẬT (đo 12/12/2026, bộ năm mạch vành 20261212):
  1. `_chay_cong` truyền `--check-topic` cho CẢ lượt cổng thường LẪN lượt `--strict-sources` ⇒ mỗi bộ năm
     gọi API trả phí hai lần cho cùng một nội dung, không thêm luật nào (kiểm chủ đề chỉ cảnh báo).
  2. Bộ năm chỉ in DÒNG CUỐI của cổng («PASS — 0 lỗi cứng, N cảnh báo») ⇒ cảnh báo «1 item KHÔNG CHẮC
     thuộc chủ đề» biến mất; sổ kiểm chủ đề chỉ giữ số đếm ⇒ bác sĩ không biết mục nào, muốn biết phải
     trả tiền gọi lại. Đúng kiểu báo xanh giả §0.2.

Theo lệ bộ chốt chị em (`test_xuat_goi_cap_nhat_check_topic_20261117.py`): GIẢ `run()` và đếm lời gọi
công cụ con — không grep mã nguồn."""
from __future__ import annotations

import importlib.util
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent

DONG_KHONG_CHAC = ("  ⚠ Kiểm chủ đề: 1 item KHÔNG CHẮC thuộc chủ đề 'Bệnh mạch vành' (LLM không đủ thông tin để"
                   " kết luận — cần bác sĩ rà, KHÔNG tự gỡ): ITEM-61")
DONG_LAC = "  ⚠ NGHI 2 item LẠC CHỦ ĐỀ 'Bệnh mạch vành' (LLM chấm, cần bác sĩ rà, KHÔNG tự gỡ): ITEM-03, ITEM-09"


def _nap():
    spec = importlib.util.spec_from_file_location("_xgc_mot_lan", HERE / "xuat_goi_cap_nhat.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_xgc_mot_lan"] = mod
    spec.loader.exec_module(mod)
    return mod


class KiemChuDeMotLanVaKhongNuot(unittest.TestCase):
    def setUp(self):
        self.m = _nap()
        if not self.m.VERIFY.exists():
            self.skipTest("⚪ không có verify_dashboard.py ở cây này — KHÔNG phải «đạt»")
        self.goi: list[list[str]] = []
        self.dau_ra_thuong = ("=" * 64 + "\n  ✓ Có PMID\n" + DONG_KHONG_CHAC + "\n" + DONG_LAC + "\n"
                              + "-" * 64 + "\nKẾT QUẢ: ✓ PASS — 0 lỗi cứng, 2 cảnh báo (rà tay nếu có).")

        def run_gia(cmd, cwd=None, timeout=None):
            cmd = [str(c) for c in cmd]
            self.goi.append(cmd)
            if "--strict-sources" in cmd:
                return 0, "KẾT QUẢ: ✓ PASS — 0 lỗi cứng."
            return 0, self.dau_ra_thuong

        self.m.run = run_gia

    def _chay(self, co_online: bool) -> tuple[dict, str]:
        kq: dict = {}
        buf = io.StringIO()
        with redirect_stdout(buf):
            # 14/12/2026: ca này kiểm nhánh ĐƯỢC PHÉP gọi API (chính sách/lời duyệt); nhánh cấm ở test 20261214.
            self.m._chay_cong(sys.executable, Path("khong-can-ton-tai.html"), co_online, kq, kiem_chu_de=co_online)
        return kq, buf.getvalue()

    def test_online_cham_chu_de_dung_mot_lan(self):
        """★ Đúng MỘT lời gọi cổng mang `--check-topic` (lượt thường); lượt nghiêm ngặt không mang."""
        self._chay(True)
        co_co = [c for c in self.goi if "--check-topic" in c]
        self.assertEqual(len(self.goi), 2, self.goi)
        self.assertEqual(len(co_co), 1, f"gọi API chủ đề {len(co_co)} lần: {self.goi}")
        self.assertNotIn("--strict-sources", co_co[0])
        nghiem = [c for c in self.goi if "--strict-sources" in c]
        self.assertEqual(len(nghiem), 1)
        self.assertIn("--online", nghiem[0], "lượt nghiêm ngặt vẫn phải phân giải sống")

    def test_canh_bao_khong_chac_va_lac_duoc_in_ra(self):
        """★ Dòng «KHÔNG CHẮC … ITEM-61» và «LẠC CHỦ ĐỀ … ITEM-03, ITEM-09» phải hiện ở đầu ra bộ năm."""
        kq, in_ra = self._chay(True)
        self.assertIn("ITEM-61", in_ra)
        self.assertIn("ITEM-03, ITEM-09", in_ra)
        self.assertEqual(len(kq.get("kiem_chu_de") or []), 2, kq)
        self.assertTrue(any("KHÔNG CHẮC" in d for d in kq["kiem_chu_de"]))

    def test_dong_ok_cung_duoc_giu(self):
        """Nhánh «đều khớp» cũng là kết quả của lượt trả phí — giữ để biết lượt đã chạy thật."""
        self.dau_ra_thuong = "  ✓ Kiểm chủ đề: 63/63 item đều khớp chủ đề dashboard.\nKẾT QUẢ: ✓ PASS — 0 lỗi cứng."
        kq, in_ra = self._chay(True)
        self.assertIn("63/63", in_ra)
        self.assertEqual(kq["kiem_chu_de"], ["✓ Kiểm chủ đề: 63/63 item đều khớp chủ đề dashboard."])

    def test_cong_khong_in_dong_nao_thi_noi_ro(self):
        """Không thấy dòng kiểm chủ đề nào ⇒ ghi rõ, không để trống như thể đã khớp."""
        self.dau_ra_thuong = "KẾT QUẢ: ✓ PASS — 0 lỗi cứng."
        kq, _ = self._chay(True)
        self.assertEqual(len(kq["kiem_chu_de"]), 1)
        self.assertIn("không in dòng kiểm chủ đề", kq["kiem_chu_de"][0])

    def test_ngoai_tuyen_khong_goi_va_khong_ghi_kiem_chu_de(self):
        kq, _ = self._chay(False)
        self.assertFalse(any("--check-topic" in c for c in self.goi))
        self.assertNotIn("kiem_chu_de", kq)


if __name__ == "__main__":
    unittest.main()
