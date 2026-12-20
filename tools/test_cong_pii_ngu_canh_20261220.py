"""Chốt PII theo ngữ cảnh của cổng verify_dashboard (20/12/2026 — `audit/nhat-ky/2026-12-20-pii-ngay-bien-tap-va-doi-gia.md`).

Bản cũ gắn «Nghi PII» cho 596/596 dashboard vì ngày biên tập dd/mm/yyyy và cho 17 dashboard vì số nằm trong DOI. Chốt giữ HAI
chiều: (1) PII thật (ngày sinh có ngữ cảnh, SĐT đứng riêng, email, CCCD) VẪN bị bắt; (2) ngày biên tập và số trong DOI/URL không."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(rel: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / rel)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


vd = _nap("sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py", "_vd_pii1220")


@pytest.mark.parametrize("html, can_thay", [
    ("<p>Ngày sinh: 12/03/1957</p>", "12/03/1957"),
    ("BN nam, sinh ngày 1/2/1960, tái khám", "1/2/1960"),
    ("DOB 03/04/1955; HbA1c 7,2%", "03/04/1955"),
    ("Họ và tên: X — 15/08/1949", "15/08/1949"),
    ("Liên hệ 0912345678 khi cần", "0912345678"),
    ("gửi về ho.ten@benhvien.vn", "ho.ten@benhvien.vn"),
    ("số CCCD của người bệnh", "CCCD"),
])
def test_pii_that_van_bi_bat(html, can_thay):
    assert can_thay in vd.nghi_pii(html)


@pytest.mark.parametrize("html", [
    "<!-- template sửa 06/12/2026: thêm khối EtD -->",
    'flag:"Thẩm định do Claude API lập (17/12/2026) — máy đề xuất"',
    'currency:"2026-12-20 — tra 20/12/2026, nguồn cập nhật 18/02/2026"',
    'doi:"10.1681/ASN.0000001231", url:"https://doi.org/10.1681/ASN.0000001231"',
    "doi:10.1212/01.wnl.0000285084.93",
    "https://example.org/0123456789/bai",
])
def test_ngay_bien_tap_va_so_trong_doi_khong_bi_gan_pii(html):
    assert vd.nghi_pii(html) == []


def test_ngu_canh_chi_tinh_ngay_ngay_sau():
    """Ngữ cảnh «ngày sinh» ở xa (> 60 ký tự) không kéo một ngày biên tập vào diện nghi."""
    html = "Ngày sinh không được ghi trong dashboard này." + " " * 80 + "Cập nhật 20/12/2026"
    assert vd.nghi_pii(html) == []
