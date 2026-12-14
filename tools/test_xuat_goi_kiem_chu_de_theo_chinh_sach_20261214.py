#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt: bộ năm `--online` CHỈ gọi kiểm chủ đề (Claude API, tính phí) khi chính sách hoặc lời duyệt cho phép (14/12/2026).

LỖI THẬT (đo 14/12/2026, bộ năm Suy thượng thận 20261214): từ 17/11 `_chay_cong` LUÔN truyền `--check-topic` khi
`--online`, nên mỗi lần xuất gói là một lượt gọi API trả phí — kể cả khi chính sách `sync/api-khi-can.json` →
`tu_chay.chu_de = false` (bác sĩ 22/11/2026: «gọi Claude API khi tôi duyệt») và kể cả khi có `--khong-api`.
Chính sách chỉ được `api_khi_can.py` tôn trọng; bộ năm đi vòng qua nó.

Theo lệ bộ chốt chị em (`test_xuat_goi_kiem_chu_de_mot_lan_20261212.py`): GIẢ `run()` và đếm lời gọi công cụ con —
không grep mã nguồn. Chính sách đọc từ tệp tạm, không đụng `sync/api-khi-can.json` thật."""
from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _nap():
    spec = importlib.util.spec_from_file_location("_xgc_chinh_sach", HERE / "xuat_goi_cap_nhat.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_xgc_chinh_sach"] = mod
    spec.loader.exec_module(mod)
    return mod


class QuyetKiemChuDe(unittest.TestCase):
    """Bảng quyết định thuần: ngoại tuyến · --khong-api · lời duyệt · chính sách."""

    def setUp(self):
        self.m = _nap()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def _cs(self, noi_dung) -> Path:
        p = Path(self.tmp.name) / "api-khi-can.json"
        p.write_text(noi_dung if isinstance(noi_dung, str) else json.dumps(noi_dung), encoding="utf-8")
        return p

    def test_chinh_sach_tat_khong_duyet_thi_khong_goi(self):
        """★ Ca thật 14/12: chính sách chu_de=false, không lời duyệt ⇒ KHÔNG gọi API."""
        cs = self._cs({"tu_chay": {"chu_de": False}})
        ok, ly_do = self.m.quyet_kiem_chu_de(True, tep_chinh_sach=cs)
        self.assertFalse(ok)
        self.assertIn("chu_de", ly_do)

    def test_chinh_sach_bat_thi_goi(self):
        cs = self._cs({"tu_chay": {"chu_de": True}})
        self.assertTrue(self.m.quyet_kiem_chu_de(True, tep_chinh_sach=cs)[0])

    def test_loi_duyet_thi_goi_du_chinh_sach_tat(self):
        cs = self._cs({"tu_chay": {"chu_de": False}})
        self.assertTrue(self.m.quyet_kiem_chu_de(True, duyet_api="Duyệt chi API", tep_chinh_sach=cs)[0])

    def test_khong_api_thang_ca_chinh_sach_bat(self):
        """★ `--khong-api` phải tắt MỌI lượt gọi API tính phí, kể cả kiểm chủ đề."""
        cs = self._cs({"tu_chay": {"chu_de": True}})
        ok, ly_do = self.m.quyet_kiem_chu_de(True, khong_api=True, tep_chinh_sach=cs)
        self.assertFalse(ok)
        self.assertIn("--khong-api", ly_do)

    def test_ngoai_tuyen_khong_goi(self):
        cs = self._cs({"tu_chay": {"chu_de": True}})
        self.assertFalse(self.m.quyet_kiem_chu_de(False, duyet_api="có", tep_chinh_sach=cs)[0])

    def test_chinh_sach_vang_hong_sai_kieu_la_tat(self):
        """Fail-closed: tệp vắng, JSON hỏng, khoá sai kiểu ⇒ coi như TẮT."""
        self.assertFalse(self.m.quyet_kiem_chu_de(True, tep_chinh_sach=Path(self.tmp.name) / "vang.json")[0])
        self.assertFalse(self.m.quyet_kiem_chu_de(True, tep_chinh_sach=self._cs("{hỏng"))[0])
        self.assertFalse(self.m.quyet_kiem_chu_de(True, tep_chinh_sach=self._cs({"tu_chay": {"chu_de": "true"}}))[0])
        self.assertFalse(self.m.quyet_kiem_chu_de(True, tep_chinh_sach=self._cs({"tu_chay": []}))[0])


class ChayCongTheoQuyetDinh(unittest.TestCase):
    """`_chay_cong` truyền/không truyền `--check-topic` đúng theo quyết định, và nói rõ khi không chạy."""

    def setUp(self):
        self.m = _nap()
        if not self.m.VERIFY.exists():
            self.skipTest("⚪ không có verify_dashboard.py ở cây này — KHÔNG phải «đạt»")
        self.goi: list[list[str]] = []

        def run_gia(cmd, cwd=None, timeout=None):
            self.goi.append([str(c) for c in cmd])
            return 0, "KẾT QUẢ: ✓ PASS — 0 lỗi cứng."

        self.m.run = run_gia

    def _chay(self, **kw) -> tuple[dict, str]:
        kq: dict = {}
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.m._chay_cong(sys.executable, Path("khong-can-ton-tai.html"), True, kq, **kw)
        return kq, buf.getvalue()

    def test_khong_duoc_phep_thi_khong_truyen_va_ghi_ro_chua_chay(self):
        """★ Không được phép ⇒ 0 lời gọi mang `--check-topic`, vẫn phân giải sống, và ghi ⚪ CHƯA CHẠY (không phải «khớp»)."""
        kq, in_ra = self._chay(kiem_chu_de=False, ly_do_kiem_chu_de="chính sách tắt")
        self.assertFalse(any("--check-topic" in c for c in self.goi), self.goi)
        self.assertTrue(all("--online" in c for c in self.goi), "cổng vẫn phải phân giải PMID/DOI sống")
        self.assertEqual(len(kq["kiem_chu_de"]), 1)
        self.assertTrue(kq["kiem_chu_de"][0].startswith("⚪"), kq)
        self.assertIn("CHƯA CHẠY", kq["kiem_chu_de"][0])
        self.assertIn("chính sách tắt", kq["kiem_chu_de"][0])
        self.assertIn("CHƯA CHẠY", in_ra)

    def test_duoc_phep_thi_truyen_dung_mot_lan(self):
        self._chay(kiem_chu_de=True)
        self.assertEqual(sum("--check-topic" in c for c in self.goi), 1, self.goi)

    def test_nguoi_goi_khong_noi_thi_theo_chinh_sach(self):
        """★ Không truyền `kiem_chu_de` ⇒ tự quyết theo chính sách (mặc định an toàn), không mặc định gọi API."""
        self.m.TEP_CHINH_SACH_API = Path(tempfile.gettempdir()) / "khong-ton-tai-api-khi-can-20261214.json"
        kq, _ = self._chay()
        self.assertFalse(any("--check-topic" in c for c in self.goi), self.goi)
        self.assertIn("CHƯA CHẠY", kq["kiem_chu_de"][0])


if __name__ == "__main__":
    unittest.main()
