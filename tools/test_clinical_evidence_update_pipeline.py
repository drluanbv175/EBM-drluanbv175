from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_clinical_evidence_update_pipeline as V  # noqa: E402


def test_synthetic_dashboard_fixture_has_disclaimer_doi_and_no_pii():
    with tempfile.TemporaryDirectory() as tmp:
        dash = V.write_synthetic_dashboard(Path(tmp), updated="2026-07-15")
        html = dash.read_text(encoding="utf-8")
        ok, detail = V._check_no_pii(html)

        assert V.DISCLAIMER in html
        assert V.FIXTURE_DOI in html
        assert "standards" in html
        assert "--strict-sources" in html
        assert "CONSORT, STROBE, PRISMA, STARD, TRIPOD" in html
        assert "AGREE II, AMSTAR 2, RoB 2, ROBINS-I, QUADAS-3, PROBAST" in html
        assert ok is True, detail


def test_clinical_evidence_update_pipeline_passes_offline():
    report = V.run_verification(online_dashboard_gate=False)
    domains = {row["name"]: row["status"] for row in report["rows"]}

    assert report["overall_status"] == "PASS"
    assert domains["Dashboard integrity gate"] == "PASS"
    assert domains["Evidence Workbench template contract"] == "PASS"
    assert domains["Library accumulation"] == "PASS"
    assert domains["Derivative artifacts"] == "PASS"
    assert "Cần bác sĩ kiểm chứng" in report["disclaimer"]


# ── 06/12/2026: bản phái sinh qua cửa ra K11 (BH188) — nhãn «Bản nháp» thường hoá, ngày cập nhật dạng dd/mm/yyyy ──
def _phai_sinh(base: Path, nhan: str, ngay: str) -> None:
    V.write_synthetic_dashboard(base, updated="2026-07-15")
    d = base / "derivatives"
    d.mkdir()
    for hau_to in ("to-dan-nguoi-benh", "slide-outline", "kich-ban-tiktok"):
        (d / f"X_{hau_to}.md").write_text(
            f"> **{nhan}** — rà lại ngôn ngữ phổ thông.\n\nCập nhật: {ngay}\n\n{V.DISCLAIMER}.\n", encoding="utf-8")


def test_phai_sinh_nhan_ban_nhap_thuong_hoa_va_ngay_cap_nhat_fixture_dat():
    with tempfile.TemporaryDirectory() as tmp:
        _phai_sinh(Path(tmp), "Bản nháp tự động", "15/07/2026")
        r = V._check_derivatives(Path(tmp))
        assert r.status == "PASS", r.evidence


def test_phai_sinh_thieu_nhan_nhap_van_truot():
    with tempfile.TemporaryDirectory() as tmp:
        _phai_sinh(Path(tmp), "Tự động", "15/07/2026")
        r = V._check_derivatives(Path(tmp))
        assert r.status == "FAIL" and "draft/disclaimer=False" in r.evidence


def test_phai_sinh_ngay_khac_ngay_cap_nhat_van_la_nghi_pii():
    with tempfile.TemporaryDirectory() as tmp:
        _phai_sinh(Path(tmp), "Bản nháp tự động", "03/04/1961")
        r = V._check_derivatives(Path(tmp))
        assert r.status == "FAIL" and "03/04/1961" in r.evidence


def test_no_pii_chi_mien_dung_ngay_khai_bao():
    assert V._check_no_pii("Cập nhật 15/07/2026", {"15/07/2026"})[0] is True
    ok, chi_tiet = V._check_no_pii("Cập nhật 15/07/2026; sinh 03/04/1961", {"15/07/2026"})
    assert ok is False and "03/04/1961" in chi_tiet and "15/07/2026" not in chi_tiet
    assert V._check_no_pii("Cập nhật 15/07/2026")[0] is False
