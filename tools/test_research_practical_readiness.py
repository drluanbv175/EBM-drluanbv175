from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_research_practical_readiness as V  # noqa: E402


def test_practical_readiness_verifier_runs_end_to_end():
    summary = V.run_verification()

    assert summary["status"] == "PASS"
    assert summary["uses_synthetic_data"] is True
    assert summary["deidentification"]["raw_intake_status"] == "BLOCKED_PII_OR_UNSAFE"
    assert summary["deidentification"]["then_import_status"] == "READY_FOR_CLEANING_NOT_LOCKED"
    assert summary["pseudonymization_to_g6"]["locked_status"] == "LOCKED_FOR_ANALYSIS"
    assert summary["pseudonymization_to_g6"]["g6_status"] == "LOCKED_REAL_SIGNAL"
    assert summary["pseudonymization_to_g6"]["g6_can_release"] is True


BIEN = ("EBM_GATE_KEY_PATH", "PYTEST_CURRENT_TEST", "EBM_ED1_BAT_BUOC")


@pytest.mark.parametrize("truoc", [None, "gia-tri-cu"])
@pytest.mark.parametrize("loi", [False, True])
def test_moi_truong_ky_gia_lap_tra_nguyen_bien(tmp_path, monkeypatch, truoc, loi):
    """Chế độ ký thử nghiệm không được rò ra ngoài bộ kiểm, kể cả khi bộ kiểm hỏng giữa chừng (26/12/2026)."""
    for ten in BIEN:
        monkeypatch.delenv(ten, raising=False) if truoc is None else monkeypatch.setenv(ten, truoc)
    try:
        with V._moi_truong_ky_gia_lap(tmp_path / "khoa"):
            assert os.environ["EBM_ED1_BAT_BUOC"] == "0"
            if loi:
                raise RuntimeError("hỏng giữa chừng")
    except RuntimeError:
        assert loi
    assert [os.environ.get(ten) for ten in BIEN] == [truoc] * 3


def test_cong_that_van_doi_ed1_sau_khi_chay_bo_kiem(monkeypatch):
    """Sau bộ kiểm, luật ed1 vẫn bật; ngoài kiểm thử thì đặt biến tắt cũng bị bỏ qua (QĐ-6)."""
    import gate_contract as GC  # noqa: PLC0415 — có trong sys.path sau khi nạp verifier

    monkeypatch.delenv("EBM_ED1_BAT_BUOC", raising=False)
    V.run_verification()
    assert GC.ed1_bat_buoc() is True
    monkeypatch.setenv("EBM_ED1_BAT_BUOC", "0")
    monkeypatch.setattr(GC, "_test_context_active", lambda: False)
    assert GC.ed1_bat_buoc() is True
