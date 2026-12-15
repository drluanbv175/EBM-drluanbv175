#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bài KHÔNG DOI: `--nhan` phải dùng cùng tên tạp chí như `--kiem` (15/12/2026).

Đo trong phiên 20261215-141729: bài BMJ Clin Evid PMID 22030083 (không DOI) qua `phien_uy_quyen_chrome.py --kiem … --tap-chi
"BMJ Clin Evid"` («được»), Claude bấm nút tải, nhưng `lan_chrome.py nhan` → `--nhan` gọi `kiem(pmid, url, doi)` KHÔNG kèm tên tạp
chí ⇒ «NXB của bài (chưa kiểm điều khoản) KHÔNG thuộc phạm vi phiên» — tệp hợp lệ nằm lại ~/Downloads. Cùng lỗi chặn 26763675 và
3 bài Pain Physician. Nguyên nhân gốc: `nhan()` không có tham số `tap_chi`; `lan_chrome.py toan-van/nhan` không có cờ `--tap-chi`.

Khoá:
  • `nhan(..., tap_chi=…)` chuyển tên tạp chí cho `kiem` — bài không DOI trong phạm vi được LƯU; thiếu tên tạp chí ⇒ vẫn từ chối
    như trước (fail-closed, không đoán NXB);
  • CLI `--nhan … --tap-chi` chuyển tên tạp chí; không cờ ⇒ lời gọi như cũ;
  • `lan_chrome.py toan-van/nhan --tap-chi` chuyển xuống `phien.kiem` và argv `--nhan`; không cờ ⇒ chữ ký cũ (không kw lạ);
  • hướng dẫn bước kế của `toan-van` in lại đúng `--tap-chi` để lệnh nhận dán theo không rơi mất.
Ngoại tuyến (bộ điều khoản giả, tệp trong tmp_path).

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_lan_chrome_tap_chi_nhan_20261215.py
"""
from __future__ import annotations

import importlib.util
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


P = _nap("_puq_tcn_20261215", "phien_uy_quyen_chrome.py")
L = _nap("_lan_tcn_20261215", "lan_chrome.py")
T0 = datetime(2026, 12, 15, 15, 0, 0, tzinfo=timezone(timedelta(hours=7)))
LOI = "giải quyết hết hàng chờ Chrome — đọc và lưu toàn văn trong phiên hôm nay"
NXB = "BMJ Publishing Group"
URL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC3275153/"   # bài BMJ Clin Evid lưu ở PMC — miền nền tảng của làn
THAN = ("<h2>Introduction</h2><p>" + "background " * 700 + "</p><h2>Methods</h2><p>" + "randomised " * 700
        + "</p><h2>Results</h2><p>" + "outcome " * 700 + "</p><h2>Discussion</h2><p>" + "interpretation " * 700 + "</p>")


def _dtv():
    """Bộ điều khoản giả: BMJ «cam» có uỷ quyền, miền bmj.com; bài không DOI trên PMC nhận diện CHỈ qua tên tạp chí «BMJ Clin Evid»."""
    bang = {NXB: {"ket_luan": "cam", "doi": ("10.1136/",), "mien": ("bmj.com",)}}

    def nxb_cua(doi="", url="", tieu_de=""):
        if (doi or "").lower().startswith("10.1136/"):
            return NXB, bang[NXB]
        return None, None

    return types.SimpleNamespace(
        DIEU_KHOAN_NXB=bang, nxb_cua=nxb_cua,
        nxb_theo_tap_chi=lambda tc: (NXB, bang[NXB]) if tc == "BMJ Clin Evid" else (None, None),
        uy_quyen_bac_si=lambda ten, hom_nay=None: {"nxb": ten} if ten == NXB else None)


def _phien(tmp_path):
    so = tmp_path / "state" / "phien.json"
    ma, tb = P.mo(LOI, bay_gio=T0, tep=so, dtv=_dtv())
    assert ma == 0, tb
    kho = tmp_path / "kho"
    kho.mkdir()
    return so, kho, P.doc_phien(so)["ma"]


def _tep(tmp_path, ma, pmid):
    t = tmp_path / f"PMID-{pmid}_phien.html"
    t.write_text(f"<!-- ebm-phien:{ma} pmid:{pmid} url:{URL} -->\n<article>{THAN}</article>", encoding="utf-8")
    return t


def test_kiem_khop_ten_tap_chi_lam_nen() -> None:
    """Nền của phép thử: bộ giả nhận diện NXB qua tên tạp chí — `kiem` có tên tạp chí thì được, thiếu thì bị từ chối."""
    assert P.nxb_cua_lan(_dtv(), "", URL, tap_chi="BMJ Clin Evid")[0] == NXB
    assert P.nxb_cua_lan(_dtv(), "", URL)[0] is None


def test_nhan_bai_khong_doi_dung_ten_tap_chi_thi_luu(tmp_path) -> None:
    so, kho, ma = _phien(tmp_path)
    t = _tep(tmp_path, ma, "22030083")
    kq, tb = P.nhan("22030083", t, URL, "", bay_gio=T0, so=so, kho=kho, dtv=_dtv(), tap_chi="BMJ Clin Evid")
    assert kq == 0, tb
    assert (kho / "PMID-22030083_CHR.html").is_file() and not t.exists()


def test_nhan_thieu_ten_tap_chi_van_tu_choi(tmp_path) -> None:
    so, kho, ma = _phien(tmp_path)
    t = _tep(tmp_path, ma, "22030083")
    kq, tb = P.nhan("22030083", t, URL, "", bay_gio=T0, so=so, kho=kho, dtv=_dtv())
    assert kq == 3 and "KHÔNG thuộc phạm vi phiên" in tb, tb
    assert t.exists() and not any(kho.iterdir()), "từ chối thì tệp tải về giữ nguyên, kho không đổi"


def test_cli_nhan_chuyen_ten_tap_chi(monkeypatch, tmp_path) -> None:
    goi: list[dict] = []
    monkeypatch.setattr(P, "nhan", lambda *a, **k: (goi.append(k), (3, "thử"))[1])
    t = tmp_path / "a.html"
    t.write_text("x", encoding="utf-8")
    assert P.main(["--nhan", "22030083", "--tep", str(t), "--url", URL, "--tap-chi", "BMJ Clin Evid"]) == 3
    assert P.main(["--nhan", "22030083", "--tep", str(t), "--url", URL]) == 3
    assert goi == [{"tap_chi": "BMJ Clin Evid"}, {}]


class _PhienGia:
    """Phiên giả cho `lan_chrome`: ghi lại kw của `kiem` và argv của `main`."""

    def __init__(self):
        self.kiem_kw: list[dict] = []
        self.argv: list[list[str]] = []

    def ket_noi_may(self, pmid):
        return True, ""

    def kiem(self, pmid, url, doi, **kw):
        self.kiem_kw.append(kw)
        return 0, "được — phiên M, BMJ Publishing Group, www.bmj.com"

    def phien_mo(self):
        return {"ma": "M"}

    def main(self, argv):
        self.argv.append(list(argv))
        return 0


def test_lan_chrome_toan_van_chuyen_ten_tap_chi_va_in_lai_o_buoc_nhan(capsys) -> None:
    ph = _PhienGia()
    ch = {"nxb": {"bmj": {"mien": ["pmc.ncbi.nlm.nih.gov"], "chon": "article", "kiem_lan_cuoi": "2026-12-15"}}}
    assert L.lenh_toan_van("22030083", URL, "", None, 0, phien=ph, cau_hinh=ch,
                           tap_chi="BMJ Clin Evid") == L.MA_OK
    assert ph.kiem_kw == [{"tap_chi": "BMJ Clin Evid"}]
    ra = capsys.readouterr().out
    dong_nhan = [d for d in ra.splitlines() if "lan_chrome.py nhan" in d]
    assert dong_nhan and '--tap-chi "BMJ Clin Evid"' in dong_nhan[-1], ra[-600:]


def test_lan_chrome_toan_van_khong_ten_tap_chi_giu_chu_ky_cu(capsys) -> None:
    ph = _PhienGia()
    ch = {"nxb": {"bmj": {"mien": ["pmc.ncbi.nlm.nih.gov"], "chon": "article", "kiem_lan_cuoi": "2026-12-15"}}}
    assert L.lenh_toan_van("36828632", URL, "10.1136/oemed-2022-108607", None, 0, phien=ph, cau_hinh=ch) == L.MA_OK
    assert ph.kiem_kw == [{}]
    assert "--tap-chi" not in capsys.readouterr().out


def test_lan_chrome_nhan_chuyen_ten_tap_chi(tmp_path) -> None:
    (tmp_path / "PMID-22030083_phien.html").write_text("x", encoding="utf-8")
    ph = _PhienGia()
    assert L.lenh_nhan("22030083", URL, "", tmp_path, phien=ph, tap_chi="BMJ Clin Evid") == L.MA_OK
    assert ph.argv[-1][-2:] == ["--tap-chi", "BMJ Clin Evid"]
    ph2 = _PhienGia()
    assert L.lenh_nhan("22030083", URL, "", tmp_path, phien=ph2) == L.MA_OK
    assert "--tap-chi" not in ph2.argv[-1]


def test_cli_lan_chrome_co_co_tap_chi(monkeypatch) -> None:
    goi: list[tuple] = []
    monkeypatch.setattr(L, "lenh_nhan", lambda *a, **k: (goi.append(("nhan", k)), 0)[1])
    monkeypatch.setattr(L, "lenh_toan_van", lambda *a, **k: (goi.append(("tv", k)), 0)[1])
    L.main(["nhan", "--pmid", "1", "--url", URL, "--tap-chi", "Pain Physician"])
    L.main(["toan-van", "--pmid", "1", "--url", URL, "--tap-chi", "Pain Physician"])
    L.main(["nhan", "--pmid", "1", "--url", URL])
    assert goi == [("nhan", {"tap_chi": "Pain Physician"}), ("tv", {"tap_chi": "Pain Physician"}), ("nhan", {"tap_chi": ""})]
