#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy phát hiện #11 (26/09/2026): `xuat_goi_cap_nhat.py` chạy KHÔNG có `--online`
thì bỏ TOÀN BỘ cổng liêm chính mà vẫn trả mã 0, in «Bộ năm đã sẵn sàng (5/5)».

Các luật KHÔNG cần mạng — khoá summary lạ (BH61), `decision='apply'` trên gradeLevel
na/low (strict_source_checks), nguồn rút đã có trong sổ — bị bỏ qua hoàn toàn, lệch với
tuyến ops/orchestrator B2 (luôn chạy --strict-sources kể cả ngoại tuyến, BH96).

Bản vá: một hàm `_chay_cong(co_online)` dùng cho CẢ hai chế độ. Ngoại tuyến: vẫn chặn
xuất (mã 3) với lỗi cứng thật; bản Word không bao giờ nhận `--verified`; tiêu đề tổng kết
mang hậu tố «CHƯA xác minh nguồn sống». KHÔNG dùng mã 2 cho «ngoại tuyến» (orchestrator
đọc B4 rc=2 là thiếu công cụ).

Nguyên tắc viết test:
  · Các ca SỐNG gọi CHÍNH verify_dashboard.py thật (bản vendor có track git) qua `run()` gốc
    — để bắt cả trường hợp verify_dashboard đổi câu chữ thông điệp «decision='apply'» làm
    nhánh chặn im lặng hết tác dụng (rủi ro phản biện đã nêu).
  · Các ca ĐƠN VỊ giả `run()` để tách bạch từng nhánh, đếm lời gọi công cụ con — không grep
    mã nguồn.
  · Không mạng, không ghi vào cây repo (build_ban_doc thật không bao giờ được chạy).
"""
from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY_NGUON = HERE.parent / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"


def _nap_module(ten: str, duong_dan: Path):
    spec = importlib.util.spec_from_file_location(ten, duong_dan)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


XGCN = _nap_module("xuat_goi_cap_nhat_ngoai_tuyen_20260926", HERE / "xuat_goi_cap_nhat.py")
RUN_GOC = XGCN.run

_DAU = """<!doctype html><html><body>
<!-- Cần bác sĩ kiểm chứng -->
<script>
const DATA = {
  meta:{kind:'cong-cu', updated:'2026-09-26', question:'Test ngoại tuyến'},
"""
_CUOI = """
};
/* ▲▲▲  HẾT KHỐI DATA  ▲▲▲ */
</script>
</body></html>
"""

# Lỗi BH61: khoá `notDo` thay vì `dontDo` — lượt verify THƯỜNG (không strict) chặn.
DASH_KHOA_LA = _DAU + (
    "  summary:{conclusion:'Kết luận thử.', doNow:['Việc nên làm'], notDo:['Không ngừng thuốc'],"
    " redFlags:[]},\n  items:[]") + _CUOI

# Lượt THƯỜNG đạt; lượt --strict-sources báo «decision='apply' nhưng gradeLevel='na'».
DASH_APPLY_NA = _DAU + (
    "  summary:{conclusion:'Kết luận thử.', doNow:['Việc nên làm'], dontDo:['Không làm'],"
    " redFlags:[]},\n  items:[\n    {id:'IT-01', title:'Khuyến cáo thử', design:'Cohort',"
    " gradeLevel:'na', gradeBy:'Tác giả', decision:'apply', pmid:'12345678'}\n  ]") + _CUOI

# Như trên nhưng decision='consider' ⇒ strict chỉ còn lỗi «THIẾU DATA.standards» (chỉ cảnh báo).
# bh10-mien: fixture chuỗi giả ghi vào thư mục tạm để thử cổng, không phải dashboard thật
DASH_CHI_THIEU_STANDARDS = DASH_APPLY_NA.replace("decision:'apply'", "decision:'consider'")


# Gói dựng 26/09/2026 (sau mốc PRISMA-S 15/08) khai provenanceUnknown mà KHÔNG ghi lượt tìm của chính bản, không có sổ nợ
# cạnh tệp ⇒ verify --strict-sources báo «✗ PROVENANCE GÓI MỚI» ⇒ bộ năm phải CHẶN XUẤT (vá 20/12/2026).
# bh10-mien: fixture chuỗi giả ghi vào thư mục tạm để thử cổng, không phải dashboard thật
DASH_PROVENANCE_CHI_CO = DASH_CHI_THIEU_STANDARDS.replace(
    "  items:[",
    "  standards:{provenanceUnknown:true, provenanceUnknownLyDo:'gói thử: chiến lược tìm không ghi lại'},\n  items:[")
# Đối chứng: cùng gói nhưng ĐÃ ghi lượt tìm của chính bản ⇒ luật provenance đạt, không chặn.
# bh10-mien: fixture chuỗi giả ghi vào thư mục tạm để thử cổng, không phải dashboard thật
DASH_PROVENANCE_CO_GHI = DASH_CHI_THIEU_STANDARDS.replace(
    "  items:[",
    "  standards:{provenanceUnknown:true, provenanceUnknownLyDo:'1 mục kế thừa IT-01; lượt tìm 26/09/2026 ghi ở dưới',"
    " currency:'2026-09-26 — lượt tìm thử', searchSources:['PubMed E-utilities — thu[ti] (2026-09-26)']},\n  items:[")


class _Nen(unittest.TestCase):
    """Trỏ VERIFY/DOCX/BAN_DOC vào tệp CÓ THẬT của checkout git (EBM-Dashboards/ chỉ có qua
    OneDrive), và cung cấp bộ chạy main() với run() giả/lai."""

    def setUp(self):
        self.assertTrue(VERIFY_NGUON.exists(), "thiếu bản vendor verify_dashboard.py để test")
        self._cu = {k: getattr(XGCN, k) for k in
                    ("VERIFY", "DOCX", "BAN_DOC", "DASH_TOOLS", "run",
                     "xuat_ban_word_html", "ghi_sidecar_hash_data")}
        XGCN.VERIFY = VERIFY_NGUON
        XGCN.DOCX = VERIFY_NGUON          # chỉ để qua kiểm .exists(); DOCX thật không bao giờ chạy
        XGCN.BAN_DOC = HERE / "build_ban_doc_chung_cu.py"
        XGCN.DASH_TOOLS = VERIFY_NGUON.parent
        XGCN.xuat_ban_word_html = lambda docx, dash: (Path(str(docx)).with_suffix(".html"), "")
        XGCN.ghi_sidecar_hash_data = lambda dash, word: None

    def tearDown(self):
        for k, v in self._cu.items():
            setattr(XGCN, k, v)

    def chay(self, noi_dung: str, co_online: bool, gia, verify_that: bool, them_argv=()):
        """Chạy XGCN.main(). `gia(cmd)` trả (rc, out) cho công cụ con; nếu `verify_that`
        thì mọi lời gọi verify_dashboard.py đi qua run() GỐC (chạy thật, ngoại tuyến)."""
        goi = []

        def run_lai(cmd, cwd=None, timeout=None):
            cmd_s = [str(c) for c in cmd]
            goi.append(cmd_s)
            if verify_that and cmd_s[1].endswith("verify_dashboard.py"):
                return RUN_GOC(cmd, cwd=cwd)
            return gia(cmd_s)

        with tempfile.TemporaryDirectory() as td:
            dash = Path(td) / "WebDashboard_ThuNgoaiTuyen_20260926.html"
            dash.write_text(noi_dung, encoding="utf-8")
            XGCN.run = run_lai
            argv_cu = sys.argv
            buf, loi = io.StringIO(), io.StringIO()
            try:
                sys.argv = ["xuat_goi_cap_nhat.py", str(dash), "--json"] + (
                    ["--online"] if co_online else []) + list(them_argv)
                with redirect_stdout(buf), redirect_stderr(loi):
                    rc = XGCN.main()
            finally:
                sys.argv = argv_cu
                XGCN.run = self._cu["run"]
        out = buf.getvalue()
        return rc, out, goi, loi.getvalue()

    @staticmethod
    def json_cuoi(out: str) -> dict:
        i = out.rfind("\n{")
        return json.loads(out[i + 1:] if i >= 0 else out[out.index("{"):])

    @staticmethod
    def goi_verify(goi):
        return [c for c in goi if c[1].endswith("verify_dashboard.py")]


def _khong_duoc_goi(cmd):
    raise AssertionError("Không được gọi công cụ con nào sau khi cổng chặn: %r" % cmd)


class TestSongNgoaiTuyenChanXuat(_Nen):
    """★★ Ca SỐNG — verify_dashboard.py thật, KHÔNG --online."""

    def test_khoa_la_bh61_chan_xuat_ma_3(self):
        rc, out, goi, _ = self.chay(DASH_KHOA_LA, False, _khong_duoc_goi, verify_that=True)
        self.assertEqual(rc, 3, out)
        self.assertNotIn("② Bản đọc", out)
        self.assertIn("CHẶN XUẤT", out)
        self.assertIn("khoá LẠ", out)
        v = self.goi_verify(goi)
        self.assertEqual(len(v), 1, goi)
        self.assertNotIn("--online", v[0], "chế độ ngoại tuyến không được gửi --online")
        self.assertEqual(self.json_cuoi(out)["cong_liem_chinh"], "CHẶN BỞI CỔNG LIÊM CHÍNH")

    def test_apply_tren_na_chan_xuat_ma_3_qua_strict_ngoai_tuyen(self):
        rc, out, goi, _ = self.chay(DASH_APPLY_NA, False, _khong_duoc_goi, verify_that=True)
        self.assertEqual(rc, 3, out)
        self.assertNotIn("② Bản đọc", out)
        # Hợp đồng câu chữ: verify_dashboard THẬT phải còn in «decision='apply'».
        self.assertIn("decision='apply'", out)
        v = self.goi_verify(goi)
        self.assertEqual(len(v), 2, goi)
        self.assertNotIn("--strict-sources", v[0])
        self.assertIn("--strict-sources", v[1])
        self.assertFalse(any("--online" in c for c in v), v)
        kq = self.json_cuoi(out)
        self.assertEqual(kq["cong_liem_chinh"], "CHẶN BỞI CỔNG NGUỒN")
        self.assertEqual(kq["cong_nguon_nghiem"], "CHẶN")
        self.assertFalse(kq["verified_flag"])

    def test_chi_thieu_standards_van_chay_buoc_hai(self):
        """Đối chứng: gói cũ chỉ thiếu DATA.standards thì KHÔNG bị chặn oan."""
        def gia(cmd):
            if cmd[1].endswith("kiem_trinh_bay_dashboard.py"):   # ①-ter (BH196)
                return 0, "Tổng: 0 lỗi · 0 cảnh báo."
            if cmd[1].endswith("kiem_viet_tat_da_nghia.py"):   # ①-quater (BH198)
                return 0, "Tổng: 1 bảng đã soát · 0 chỗ mở chữ viết tắt sai"
            if cmd[1].endswith("build_ban_doc_chung_cu.py"):
                return 1, "dừng có chủ ý — chỉ cần biết bước ② ĐÃ được gọi"
            raise AssertionError("Lệnh không mong đợi: %r" % cmd)

        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False, gia, verify_that=True)
        self.assertEqual(rc, 2, out)  # dừng tại chính bước ② (giả hỏng) — KHÔNG phải 3
        self.assertIn("② Bản đọc", out)
        self.assertIn("thiếu `DATA.standards`", out)
        self.assertEqual(len(self.goi_verify(goi)), 2, goi)


class TestSongChanProvenanceGoiMoi(_Nen):
    """★★ Ca SỐNG (20/12/2026) — verify_dashboard.py thật: «✗ PROVENANCE GÓI MỚI» ở lượt nghiêm ngặt phải CHẶN XUẤT."""

    def test_chi_co_co_chan_xuat_ma_3(self):
        rc, out, goi, _ = self.chay(DASH_PROVENANCE_CHI_CO, False, _khong_duoc_goi, verify_that=True)
        self.assertEqual(rc, 3, out)
        self.assertNotIn("② Bản đọc", out)
        # Hợp đồng câu chữ: verify_dashboard THẬT phải còn in dòng «✗ PROVENANCE GÓI MỚI».
        self.assertIn("✗ PROVENANCE GÓI MỚI", out)
        kq = self.json_cuoi(out)
        self.assertEqual(kq["cong_liem_chinh"], "CHẶN BỞI CỔNG PROVENANCE")
        self.assertEqual(kq["cong_nguon_nghiem"], "CHẶN")
        self.assertFalse(kq["verified_flag"])

    def test_doi_chung_da_ghi_luot_tim_khong_bi_chan(self):
        def gia(cmd):
            if cmd[1].endswith("kiem_trinh_bay_dashboard.py"):   # ①-ter (BH196)
                return 0, "Tổng: 0 lỗi · 0 cảnh báo."
            if cmd[1].endswith("kiem_viet_tat_da_nghia.py"):   # ①-quater (BH198)
                return 0, "Tổng: 1 bảng đã soát · 0 chỗ mở chữ viết tắt sai"
            if cmd[1].endswith("build_ban_doc_chung_cu.py"):
                return 1, "dừng có chủ ý — chỉ cần biết bước ② ĐÃ được gọi"
            raise AssertionError("Lệnh không mong đợi: %r" % cmd)

        rc, out, goi, _ = self.chay(DASH_PROVENANCE_CO_GHI, False, gia, verify_that=True)
        self.assertEqual(rc, 2, out)  # dừng tại chính bước ② (giả hỏng) — KHÔNG phải 3
        self.assertIn("② Bản đọc", out)
        self.assertNotIn("CHẶN BỞI CỔNG PROVENANCE", out)


def _gia_day_chuyen(rc_verify=0, rc_strict=0, strict_out="KẾT QUẢ: ✓ PASS", rc_moi_nhat=0, rc_api=0,
                    trinh_bay=(0, "Tổng: 0 lỗi · 0 cảnh báo. Cần bác sĩ kiểm chứng."),
                    viet_tat=(0, "Tổng: 1 bảng đã soát · 0 chỗ mở chữ viết tắt sai · 0 bảng không đọc được")):
    """run() giả cho CẢ dây chuyền ②③④⑤⑥ chạy thông, không ghi đĩa."""
    def gia(cmd):
        ten = Path(cmd[1]).name
        if ten == "verify_dashboard.py":
            if "--strict-sources" in cmd:
                return rc_strict, strict_out
            return rc_verify, "KẾT QUẢ: ✓ PASS — 0 lỗi cứng"
        if ten == "build_ban_doc_chung_cu.py":
            return 0, "✓ Đã ghi /gia/ban-doc.html"
        if ten == "kiem_cheo_ngu_nghia.py" or ten == "kiem_quan_the_chieu.py":
            return 0, "Tổng: 0"
        if ten == "kiem_ngu_nghia_api.py":      # ④-quinquies (20/11/2026) — chỉ cảnh báo, CHƯA HIỆU CHUẨN
            return rc_api, "Tổng: 3 mục apply có PMID · ẩn giữ mù bộ vàng 0 · có kết quả 3 · NGHI 1 — CHƯA HIỆU CHUẨN"
        if ten == "kiem_moi_nhat_toan_van.py":   # ④-quater (06/11/2026) — chỉ cảnh báo
            return rc_moi_nhat, "Tổng: M1 2 · M1-cũ 0 · M2 1/3 ứng viên · ⚪ 0. Cần bác sĩ kiểm chứng."
        if ten == "kiem_trinh_bay_dashboard.py":   # ①-ter (23/12/2026, BH196) — mã 3 chặn xuất
            return trinh_bay
        if ten == "kiem_viet_tat_da_nghia.py":   # ①-quater (23/12/2026, BH198) — mã 3 chặn xuất
            return viet_tat
        if ten == "docx_sang_pdf_giu_mau.py":
            return 0, "✓ /gia/a.pdf"
        if ten == "xuat_trang_thai_cloud.py":
            return 0, "✓ mirror"
        if ten == "kiem_nhat_quan_lien_bang.py":   # ④-sexies (23/12/2026, BH204) — chỉ cảnh báo
            return 1, "🟠 PMID 111: 2 bảng ghi khác quyết định\n     A ITEM-01\nTổng: 192 bảng, 6033 mục · 1 nghiên cứu ghi khác nhau"
        if ten == "doi_chieu_con_so.py":   # ④-septies (25/12/2026, BH207) — chỉ cảnh báo
            return 1, "🟠 [ITEM-01] ô kết quả · chưa thấy trong bài gốc: 19,4 ~ 24,8\n    19,4% so với 24,8%\nTổng: 9 cụm số · 1 câu có số chưa thấy ở nguồn · 0 mục không có chữ gốc"
        # DOCX được nhận diện riêng ở TestDonViNgoaiTuyen._gia_co_docx (đường dẫn giả riêng).
        raise AssertionError("Lệnh không mong đợi: %r" % cmd)
    return gia


class TestDonViNgoaiTuyen(_Nen):
    """Đơn vị: run() giả — tách bạch từng nhánh của _chay_cong ở chế độ ngoại tuyến."""

    def setUp(self):
        super().setUp()
        # DOCX riêng biệt để phân biệt với VERIFY trong run() giả.
        self._docx_gia = HERE / "xuat_goi_cap_nhat.py"
        XGCN.DOCX = self._docx_gia

    def _gia_co_docx(self, gia_goc):
        def gia(cmd):
            if cmd[1] == str(self._docx_gia):
                return 0, "✓ Đã ghi /gia/a.docx — xong"
            return gia_goc(cmd)
        return gia

    def test_strict_gia_co_dong_apply_chan_ma_3(self):
        gia = _gia_day_chuyen(rc_strict=1, strict_out=(
            "  ✗ [IT-01] decision='apply' nhưng gradeLevel='low' — phải hạ xuống consider/notyet\n"
            "KẾT QUẢ: ✗ FAIL — 1 lỗi cứng"))
        rc, out, goi, _ = self.chay(DASH_APPLY_NA, False, self._gia_co_docx(gia), verify_that=False)
        self.assertEqual(rc, 3, out)
        self.assertNotIn("② Bản đọc", out)
        self.assertFalse(any(Path(c[1]).name == "build_ban_doc_chung_cu.py" for c in goi), goi)

    def test_strict_gia_dong_provenance_chan_ma_3(self):
        gia = _gia_day_chuyen(rc_strict=1, strict_out=(
            "  ✗ PROVENANCE GÓI MỚI: gói dựng 2026-12-17 (từ 2026-08-15 luật PRISMA-S đòi gói mới khai đủ) khai "
            "provenanceUnknown mà KHÔNG ghi lượt tìm của chính bản (tệp KHÔNG có trong sổ nợ) — chặn\n"
            "KẾT QUẢ: ✗ FAIL — 1 lỗi cứng"))
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False, self._gia_co_docx(gia), verify_that=False)
        self.assertEqual(rc, 3, out)
        self.assertNotIn("② Bản đọc", out)
        self.assertEqual(self.json_cuoi(out)["cong_liem_chinh"], "CHẶN BỞI CỔNG PROVENANCE")

    def test_strict_gia_canh_bao_no_provenance_khong_chan(self):
        """Tệp trong sổ nợ CÒN HẠN chỉ ra «⚠ NỢ PROVENANCE» (không phải ✗) ⇒ bộ năm KHÔNG chặn vì provenance."""
        gia = _gia_day_chuyen(rc_strict=0, strict_out=(
            "  ⚠ NỢ PROVENANCE GÓI MỚI: gói dựng 2026-10-25 khai provenanceUnknown — hạn 2026-12-21\n"
            "KẾT QUẢ: ✓ PASS — 0 lỗi cứng"))
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False, self._gia_co_docx(gia), verify_that=False)
        self.assertNotIn("CHẶN BỞI CỔNG PROVENANCE", out)
        self.assertIn("② Bản đọc", out)

    def test_ngoai_tuyen_pass_khong_verified_va_tieu_de_khong_noi_san_sang(self):
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False,
                                    self._gia_co_docx(_gia_day_chuyen()), verify_that=False)
        self.assertEqual(rc, 0, out)
        docx = [c for c in goi if c[1] == str(self._docx_gia)]
        self.assertEqual(len(docx), 1, goi)
        self.assertNotIn("--verified", docx[0], "ngoại tuyến KHÔNG bao giờ được gắn --verified")
        self.assertIn("5/5 — CHƯA xác minh nguồn sống", out)
        self.assertNotIn("đã sẵn sàng", out)
        kq = self.json_cuoi(out)
        self.assertEqual(kq["cong_liem_chinh"], XGCN.NHAN_CONG_NGOAI_TUYEN)
        self.assertFalse(kq["verified_flag"])
        # Hai lượt verify đều đã chạy (thường + strict), không lượt nào mang --online.
        v = self.goi_verify(goi)
        self.assertEqual(len(v), 2, goi)
        self.assertFalse(any("--online" in c for c in v), v)

    def test_buoc_moi_nhat_toan_van_duoc_goi_va_khong_doi_ma_thoat(self):
        """④-quater (bác sĩ giao 06/11/2026): bộ năm GỌI chốt tin cậy · mới nhất · toàn văn, truyền đúng kho cạnh dashboard,
        và cảnh báo (mã 1) KHÔNG đổi mã thoát của bộ năm."""
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False,
                                    self._gia_co_docx(_gia_day_chuyen(rc_moi_nhat=1)), verify_that=False)
        self.assertEqual(rc, 0, out)
        kmn = [c for c in goi if Path(c[1]).name == "kiem_moi_nhat_toan_van.py"]
        self.assertEqual(len(kmn), 1, goi)
        self.assertIn("--kho", kmn[0])
        self.assertEqual(Path(kmn[0][kmn[0].index("--kho") + 1]).name, "toan_van_oa")
        self.assertIn("④-quater", out)
        self.assertIn("Tổng: M1 2", out)
        self.assertEqual(self.json_cuoi(out)["moi_nhat_toan_van_ma"], 1)

    LOI_TB = ("Chốt trình bày — a.html\n  🔴 T3 · 1 chỗ — tính lại từ hai tỷ lệ của bài\n      [ITEM-01] effectText: 30 so với 50 mà ghi «thêm»\n"
              "  🟠 C5 · 1 chỗ — đóng ngoặc\n      [ITEM-02] vn: (thiếu\nTổng: 1 lỗi · 1 cảnh báo. Cần bác sĩ kiểm chứng.")

    def test_chot_trinh_bay_ma_3_chan_truoc_khi_sinh_tep(self):
        """①-ter (bác sĩ 23/12/2026, BH196): câu sai/trống ⇒ mã 3, không gọi bước sinh tệp nào, in đúng chỗ phải sửa."""
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False,
                                    self._gia_co_docx(_gia_day_chuyen(trinh_bay=(3, self.LOI_TB))), verify_that=False)
        self.assertEqual(rc, 3, out)
        self.assertIn("30 so với 50 mà ghi «thêm»", out)
        self.assertNotIn("(thiếu", out, "cảnh báo không được trộn vào danh sách phải sửa")
        ten = [Path(c[1]).name for c in goi]
        self.assertIn("kiem_trinh_bay_dashboard.py", ten)
        self.assertNotIn("build_ban_doc_chung_cu.py", ten, "đã chặn mà vẫn sinh bản đọc")
        kq = self.json_cuoi(out)
        self.assertEqual((kq["trinh_bay_ma"], kq["cong_liem_chinh"]), (3, "CHẶN BỞI CHỐT TRÌNH BÀY"))

    def test_chot_trinh_bay_canh_bao_khong_doi_ma_thoat(self):
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False,
                                    self._gia_co_docx(_gia_day_chuyen(trinh_bay=(1, "Tổng: 0 lỗi · 4 cảnh báo."))), verify_that=False)
        self.assertEqual(rc, 0, out)
        self.assertIn("4 cảnh báo", out)
        self.assertIn("--het", out)
        lenh = next(c for c in goi if Path(c[1]).name == "kiem_trinh_bay_dashboard.py")
        self.assertEqual(Path(lenh[lenh.index("--kho") + 1]).name, "toan_van_oa")

    def test_chot_trinh_bay_hong_thi_noi_khong_do_duoc(self):
        """Công cụ con sập (mã 1 kèm traceback, hoặc mã 3 không có dòng «Tổng:») KHÔNG được đọc thành «đạt» hay thành «chặn»."""
        for ma, chu in ((1, "Traceback …\nValueError: x"), (3, "Traceback …\nSystemExit: 3"), (2, "⚪ Không đọc được khối DATA")):
            with self.subTest(ma=ma):
                rc, out, _, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False,
                                          self._gia_co_docx(_gia_day_chuyen(trinh_bay=(ma, chu))), verify_that=False)
                self.assertEqual(rc, 0, out)
                self.assertIn("⚪ KHÔNG ĐO ĐƯỢC phần trình bày", out)

    def test_so_voi_bang_khac_canh_bao_khong_doi_ma_thoat(self):
        """④-sexies (BH204): in dòng lệch, truyền đúng bảng, `--online` chỉ khi bộ năm chạy online; công cụ sập thì nói ⚪."""
        for online in (False, True):
            with self.subTest(online=online):
                rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, online, self._gia_co_docx(_gia_day_chuyen()), verify_that=False)
                self.assertEqual(rc, 0, out)
                self.assertIn("🟠 PMID 111: 2 bảng ghi khác quyết định", out)
                lenh = next(c for c in goi if Path(c[1]).name == "kiem_nhat_quan_lien_bang.py")
                self.assertEqual(lenh[2], "--bang")
                self.assertEqual("--online" in lenh, online)
                self.assertEqual(self.json_cuoi(out)["nhat_quan_lien_bang_ma"], 1)
        nen = _gia_day_chuyen()
        rc, out, _, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False, self._gia_co_docx(
            lambda cmd: (1, "Traceback …") if Path(cmd[1]).name == "kiem_nhat_quan_lien_bang.py" else nen(cmd)), verify_that=False)
        self.assertEqual(rc, 0, out)
        self.assertIn("⚪ KHÔNG ĐO ĐƯỢC (mã 1)", out)

    def test_soi_moi_con_so_canh_bao_khong_doi_ma_thoat(self):
        """④-septies (BH207): in cụm số chưa thấy trong bài gốc, `--khong-mang` khi bộ năm chạy ngoại tuyến; công cụ sập thì nói ⚪."""
        for online in (False, True):
            with self.subTest(online=online):
                rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, online, self._gia_co_docx(_gia_day_chuyen()), verify_that=False)
                self.assertEqual(rc, 0, out)
                self.assertIn("chưa thấy trong bài gốc: 19,4 ~ 24,8", out)
                lenh = next(c for c in goi if Path(c[1]).name == "doi_chieu_con_so.py")
                self.assertEqual(lenh[2], "--moi-o")
                self.assertEqual("--khong-mang" in lenh, not online)
                self.assertEqual(self.json_cuoi(out)["doi_chieu_con_so_ma"], 1)
        nen = _gia_day_chuyen()
        rc, out, _, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False, self._gia_co_docx(
            lambda cmd: (1, "Traceback …") if Path(cmd[1]).name == "doi_chieu_con_so.py" else nen(cmd)), verify_that=False)
        self.assertEqual(rc, 0, out)
        self.assertIn("không phải «mọi con số đều khớp»", out)

    def test_chot_viet_tat_ma_3_chan_truoc_khi_sinh_tep(self):
        """①-quater (BH198): mở chữ viết tắt sai nghĩa ⇒ mã 3, in đúng câu phải sửa, không gọi bước sinh tệp nào."""
        loi = ("🔴 a.html: 1 chỗ\n   V1 ITEM-01 · vn: …biến cố XẢY viêm khớp dạng thấp NHIỀU HƠN…\n"
               "Tổng: 1 bảng đã soát · 1 chỗ mở chữ viết tắt sai · 0 bảng không đọc được")
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False,
                                    self._gia_co_docx(_gia_day_chuyen(viet_tat=(3, loi))), verify_that=False)
        self.assertEqual(rc, 3, out)
        self.assertIn("XẢY viêm khớp dạng thấp", out)
        ten = [Path(c[1]).name for c in goi]
        self.assertLess(ten.index("kiem_trinh_bay_dashboard.py"), ten.index("kiem_viet_tat_da_nghia.py"))
        self.assertNotIn("build_ban_doc_chung_cu.py", ten, "đã chặn mà vẫn sinh bản đọc")
        kq = self.json_cuoi(out)
        self.assertEqual((kq["viet_tat_ma"], kq["cong_liem_chinh"]), (3, "CHẶN BỞI CHỐT CHỮ VIẾT TẮT"))

    def test_chot_viet_tat_hong_thi_noi_khong_do_duoc(self):
        for ma, chu in ((1, "Traceback …\nValueError: x"), (3, "Traceback …\nSystemExit: 3"),
                        (2, "⚪ a.html: KHÔNG ĐO ĐƯỢC (khối DATA)\nTổng: 0 bảng đã soát · 0 chỗ · 1 bảng không đọc được")):
            with self.subTest(ma=ma):
                rc, out, _, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False,
                                          self._gia_co_docx(_gia_day_chuyen(viet_tat=(ma, chu))), verify_that=False)
                self.assertEqual(rc, 0, out)
                self.assertIn("⚪ KHÔNG ĐO ĐƯỢC phần chữ viết tắt", out)

    def test_buoc_ngu_nghia_api_canh_bao_khong_doi_ma_thoat(self):
        """④-quinquies (bác sĩ 20/11/2026, «Làm 2,3,6» — mục 3): chỉ chạy khi --online, gọi đúng lệnh, mã 1 (có mục bị
        nghi) KHÔNG đổi mã thoát bộ năm; --khong-api bỏ bước; không --online thì không gọi."""
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, True,
                                    self._gia_co_docx(_gia_day_chuyen(rc_api=1)), verify_that=False)
        self.assertEqual(rc, 0, out)
        api = [c for c in goi if Path(c[1]).name == "kiem_ngu_nghia_api.py"]
        self.assertEqual(len(api), 1, goi)
        self.assertEqual(api[0][2:], ["--dashboard", api[0][3], "--online", "--goi-api"])
        self.assertIn("④-quinquies", out)
        self.assertIn("CHƯA HIỆU CHUẨN", out)
        self.assertEqual(self.json_cuoi(out)["ngu_nghia_api_ma"], 1)
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, True, self._gia_co_docx(_gia_day_chuyen(rc_api=1)),
                                    verify_that=False, them_argv=["--khong-api"])
        self.assertEqual(rc, 0, out)
        self.assertFalse([c for c in goi if Path(c[1]).name == "kiem_ngu_nghia_api.py"], goi)
        self.assertIn("--khong-api", out)
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, False, self._gia_co_docx(_gia_day_chuyen(rc_api=1)),
                                    verify_that=False)
        self.assertFalse([c for c in goi if Path(c[1]).name == "kiem_ngu_nghia_api.py"], goi)

    def test_buoc_ngu_nghia_api_chuyen_loi_duyet(self):
        """29/11/2026: chính sách tự chạy TẮT từ 22/11 ⇒ --duyet-api "<nguyên văn>" phải tới công cụ con thành --duyet;
        không có cờ thì lệnh không mang --duyet (công cụ con tự báo TẮT)."""
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, True, self._gia_co_docx(_gia_day_chuyen()),
                                    verify_that=False, them_argv=["--duyet-api", "Chạy kiểm API"])
        self.assertEqual(rc, 0, out)
        api = [c for c in goi if Path(c[1]).name == "kiem_ngu_nghia_api.py"]
        self.assertEqual(len(api), 1, goi)
        self.assertEqual(api[0][2:], ["--dashboard", api[0][3], "--online", "--goi-api", "--duyet", "Chạy kiểm API"])
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, True, self._gia_co_docx(_gia_day_chuyen()),
                                    verify_that=False)
        api = [c for c in goi if Path(c[1]).name == "kiem_ngu_nghia_api.py"]
        self.assertEqual(len(api), 1, goi)
        self.assertNotIn("--duyet", api[0])

    def test_buoc_ngu_nghia_api_sap_khong_doc_thanh_nghi(self):
        """Rà độc lập 20/11/2026: công cụ con sập (mã 1, không có dòng «Tổng:») không được in «API nghi lệch»."""
        goc = _gia_day_chuyen()

        def gia(cmd):
            if Path(cmd[1]).name == "kiem_ngu_nghia_api.py":
                return 1, "Traceback (most recent call last):\n  ...\nKeyError: 'x'"
            return goc(cmd)
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, True, self._gia_co_docx(gia), verify_that=False)
        self.assertEqual(rc, 0, out)
        self.assertIn("không chạy xong", out)
        self.assertNotIn("API nghi một số mục", out)

    def test_doi_chung_online_pass_van_verified_va_san_sang(self):
        """Đối chứng: đường --online PASS không bị bản vá đụng tới."""
        rc, out, goi, _ = self.chay(DASH_CHI_THIEU_STANDARDS, True,
                                    self._gia_co_docx(_gia_day_chuyen()), verify_that=False)
        self.assertEqual(rc, 0, out)
        docx = [c for c in goi if c[1] == str(self._docx_gia)]
        self.assertIn("--verified", docx[0])
        self.assertIn("── Bộ năm đã sẵn sàng (5/5) ──", out)
        v = self.goi_verify(goi)
        self.assertTrue(all("--online" in c for c in v), v)
        self.assertEqual(self.json_cuoi(out)["cong_liem_chinh"], "PASS")

    def test_thieu_verify_ngoai_tuyen_ma_1(self):
        XGCN.VERIFY = HERE / "khong_ton_tai_verify_dashboard.py"
        rc, out, goi, loi = self.chay(DASH_CHI_THIEU_STANDARDS, False,
                                      self._gia_co_docx(_gia_day_chuyen()), verify_that=False)
        self.assertEqual(rc, 1, out)
        self.assertIn("Thiếu verify_dashboard.py", loi)
        self.assertEqual(self.json_cuoi(out)["cong_liem_chinh"], "THIẾU TOOL")
        self.assertNotIn("đã sẵn sàng", out)


class TestTieuDeBoNam(unittest.TestCase):
    """`tom_tat_bo_nam` chỉ nói «đã sẵn sàng» khi đủ 5/5 VÀ cổng PASS sống."""

    DU = {"dashboard": "a", "ban_doc": "b", "word": "c", "word_html": "d", "pdf": "e"}

    def test_pass_moi_noi_san_sang(self):
        self.assertEqual(XGCN.tom_tat_bo_nam(dict(self.DU, cong_liem_chinh="PASS")),
                         "── Bộ năm đã sẵn sàng (5/5) ──")

    def test_ngoai_tuyen_khong_noi_san_sang(self):
        t = XGCN.tom_tat_bo_nam(dict(self.DU, cong_liem_chinh=XGCN.NHAN_CONG_NGOAI_TUYEN))
        self.assertIn("5/5", t)
        self.assertIn("CHƯA xác minh nguồn sống", t)
        self.assertNotIn("sẵn sàng", t)

    def test_vang_khoa_cong_coi_la_chua_xac_minh(self):
        t = XGCN.tom_tat_bo_nam(dict(self.DU))
        self.assertIn("5/5", t)
        self.assertNotIn("sẵn sàng", t)

    def test_thieu_san_pham_van_noi_thieu(self):
        t = XGCN.tom_tat_bo_nam({"dashboard": "a", "ban_doc": "b", "word": "c",
                                 "cong_liem_chinh": "PASS"})
        self.assertIn("3/5", t)
        self.assertIn("THIẾU", t)
        self.assertNotIn("sẵn sàng", t)


if __name__ == "__main__":
    unittest.main()
