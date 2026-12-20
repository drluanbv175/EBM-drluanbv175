"""Chốt hồi quy: tăng tốc quét kho toàn văn (20/12/2026, YC-21 «hòm việc không quá giờ») KHÔNG được đổi kết luận.

Đo 20/12: `bao_phu_cuc_bo` 33–36 s/lượt (riêng), ~156 s trong `tu_de_xuat_viec.py` — đường găng làm YC-21 đỏ (122,9 s > 120)
và chặn «khoá hệ thống». Hai nguyên nhân gốc: `tep_toan_van` `glob` lại cả thư mục kho cho TỪNG PMID; `la_html_toan_van` phân
tích lại mọi trang HTML mỗi lượt. Bản vá: chỉ mục thư mục khoá theo mtime + bộ đệm kết luận cổng HTML khoá theo (đường dẫn, cỡ,
mtime_ns) + vân tay mã cổng. Đo trên kho thật: kết quả `quet_muc` TRÙNG TỪNG BYTE bản cũ; 33,0 s → 13,3 s (lạnh) → 0,6 s (ấm).

Các chốt dưới đây kiểm HÀNH VI: tương đương với `sorted(glob(...))` cũ, chỉ mục tự dựng lại khi thư mục đổi, bộ đệm chấm lại khi
tệp đổi / mã cổng đổi / tệp đệm hỏng, test thay cổng thì không dùng đệm, và dưới pytest không ghi vào thư mục nhà.
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent


def _nap(ten: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / "doc_toan_van_co_nguoi.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def _tep_toan_van_cu(dtv, kho: Path, pm: str) -> dict[str, list[Path]]:
    """Bản TRƯỚC vá (glob mỗi lần) — chuẩn để so tương đương."""
    ra: dict[str, list[Path]] = {}
    for q in sorted(Path(kho).glob(f"PMID-{pm}_*")):
        m = dtv.TEN_TEP_TOAN_VAN.fullmatch(q.name)
        if m and m.group(1) == str(pm) and q.is_file():
            nguon = m.group(2).split(".", 1)[0]
            ra.setdefault("PMC" if nguon.startswith("PMC") else nguon, []).append(q)
    return ra


_HTML_TOAN_VAN = ("<html><body><h2>Introduction</h2><p>" + "alpha beta gamma delta " * 400 + "</p><h2>Methods</h2><p>"
                  + "epsilon zeta eta theta " * 400 + "</p><h2>Results</h2><p>" + "iota kappa lambda mu " * 400
                  + "</p><h2>Discussion</h2><p>" + "nu xi omicron pi " * 400 + "</p></body></html>")
_HTML_GIOI_THIEU = "<html><body><h1>Repository record</h1><p>Abstract only. Download not available.</p></body></html>"


def _bump_mtime(duong: Path) -> None:
    st = os.stat(duong)
    os.utime(duong, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))


def test_tep_toan_van_trung_ban_glob_cu(tmp_path):
    dtv = _nap("_dtv_cmk_1")
    kho = tmp_path / "kho"
    kho.mkdir()
    for ten in ["PMID-1_UPW.pdf", "PMID-1_PMC9.xml", "PMID-1_CHR.html", "PMID-1_junk.txt", "PMID-1_WTDM.pdf",
                "PMID-12_UPW.pdf", "PMID-1x_UPW.pdf", "PMID-12_PMC77.xml", "khac.txt", ".PMID-1_UPW.pdf"]:
        (kho / ten).write_text("x", encoding="utf-8")
    (kho / "PMID-1_CHR.pdf").mkdir()          # thư mục trùng mẫu tên — không phải tệp
    (kho / "trinh_duyet").mkdir()
    for pm in ["1", "12", "1x", "999", "PMC9"]:
        assert dtv.tep_toan_van(kho, pm) == _tep_toan_van_cu(dtv, kho, pm), pm
    assert dtv.tep_toan_van(tmp_path / "khong-co", "1") == {}


def test_chi_muc_dung_lai_khi_thu_muc_doi(tmp_path):
    dtv = _nap("_dtv_cmk_2")
    kho = tmp_path / "kho"
    kho.mkdir()
    (kho / "PMID-5_UPW.pdf").write_text("x", encoding="utf-8")
    assert set(dtv.tep_toan_van(kho, "5")) == {"UPW"}
    (kho / "PMID-5_PMC1.xml").write_text("x", encoding="utf-8")
    _bump_mtime(kho)                          # bảo đảm mtime thư mục đổi kể cả trên hệ tệp độ phân giải thô
    assert set(dtv.tep_toan_van(kho, "5")) == {"UPW", "PMC"}
    (kho / "PMID-5_UPW.pdf").unlink()
    _bump_mtime(kho)
    assert set(dtv.tep_toan_van(kho, "5")) == {"PMC"}


def _dem_goi(monkeypatch, dtv):
    """Bọc hàm cổng THẬT của mô-đun đã tự nạp để đếm số lần chấm (mô-đun giữ nguyên ⇒ bộ đệm vẫn dùng)."""
    dtv.la_html_toan_van(Path("/khong/ton/tai.html"))   # nạp cổng + vân tay
    assert dtv._GOM_TV and dtv._GOM_TV is dtv._GOM_TV_TU_NAP
    that = dtv._GOM_TV.la_toan_van_html
    dem = {"n": 0}

    def boc(*a, **k):
        dem["n"] += 1
        return that(*a, **k)

    monkeypatch.setattr(dtv._GOM_TV, "la_toan_van_html", boc)
    return dem


def test_bo_dem_cham_lai_khi_tep_doi(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_CACHE_DIR", str(tmp_path / "dem"))
    dtv = _nap("_dtv_cmk_3")
    dem = _dem_goi(monkeypatch, dtv)
    q = tmp_path / "PMID-7_UPW.html"
    q.write_text(_HTML_TOAN_VAN, encoding="utf-8")
    assert dtv.la_html_toan_van(q) is True
    assert dtv.la_html_toan_van(q) is True
    assert dem["n"] == 1                      # lần hai lấy từ đệm
    q.write_text(_HTML_GIOI_THIEU, encoding="utf-8")
    _bump_mtime(q)
    assert dtv.la_html_toan_van(q) is False   # nội dung đổi ⇒ chấm lại, KHÔNG trả kết luận cũ
    assert dem["n"] == 2


def test_bo_dem_ghi_ra_tep_va_vo_hieu_khi_ma_cong_doi(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_CACHE_DIR", str(tmp_path / "dem"))
    q = tmp_path / "PMID-8_CHR.html"
    q.write_text(_HTML_TOAN_VAN, encoding="utf-8")
    dtv = _nap("_dtv_cmk_4")
    assert dtv.la_html_toan_van(q) is True
    dtv._ghi_dem_html()
    tep = tmp_path / "dem" / dtv._TEN_TEP_DEM_HTML
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["van_tay"] == dtv._VAN_TAY_GOM and list(d["muc"].values()) == [True]

    dtv2 = _nap("_dtv_cmk_4b")                # tiến trình mới: nạp đệm từ tệp ⇒ không chấm lại
    dem = _dem_goi(monkeypatch, dtv2)
    assert dtv2.la_html_toan_van(q) is True and dem["n"] == 0

    d["muc"] = {k: False for k in d["muc"]}   # giả: đệm ghi kết luận khác, nhưng VÂN TAY mã cổng đã đổi
    d["van_tay"] = "ma-cong-cu"
    tep.write_text(json.dumps(d), encoding="utf-8")
    dtv3 = _nap("_dtv_cmk_4c")
    dem3 = _dem_goi(monkeypatch, dtv3)
    assert dtv3.la_html_toan_van(q) is True and dem3["n"] == 1


def test_tep_dem_hong_thi_cham_nhu_cu(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_CACHE_DIR", str(tmp_path / "dem"))
    (tmp_path / "dem").mkdir()
    q = tmp_path / "PMID-9_UPW.html"
    q.write_text(_HTML_GIOI_THIEU, encoding="utf-8")
    dtv = _nap("_dtv_cmk_5")
    (tmp_path / "dem" / dtv._TEN_TEP_DEM_HTML).write_text("{hỏng", encoding="utf-8")
    assert dtv.la_html_toan_van(q) is False


def test_test_thay_cong_thi_khong_dung_dem(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_CACHE_DIR", str(tmp_path / "dem"))
    q = tmp_path / "PMID-10_UPW.html"
    q.write_text(_HTML_TOAN_VAN, encoding="utf-8")
    dtv = _nap("_dtv_cmk_6")
    assert dtv.la_html_toan_van(q) is True

    class _CongGia:
        @staticmethod
        def la_toan_van_html(vb):
            return False, "cổng giả"

    monkeypatch.setattr(dtv, "_GOM_TV", _CongGia())
    assert dtv.la_html_toan_van(q) is False   # cổng bị thay ⇒ chấm thẳng, không trả kết luận đã đệm


def test_duoi_pytest_khong_ghi_thu_muc_nha(monkeypatch):
    monkeypatch.delenv("EBM_CACHE_DIR", raising=False)
    dtv = _nap("_dtv_cmk_7")
    assert os.environ.get("PYTEST_CURRENT_TEST")
    assert dtv._tep_dem_html() is None


def test_luc_thoat_pytest_khong_ghi_thu_muc_nha(tmp_path, monkeypatch):
    """Ca thật 20/12: atexit chạy SAU khi pytest gỡ PYTEST_CURRENT_TEST ⇒ bản đầu tính lại đường dẫn và ghi vào ~/.ebm-cache."""
    monkeypatch.delenv("EBM_CACHE_DIR", raising=False)
    q = tmp_path / "PMID-11_UPW.html"
    q.write_text(_HTML_GIOI_THIEU, encoding="utf-8")
    dtv = _nap("_dtv_cmk_9")
    assert dtv.la_html_toan_van(q) is False and dtv._DEM_HTML_DOI   # đã có mục mới chờ ghi lúc thoát
    nha = tmp_path / "nha"
    monkeypatch.setenv("HOME", str(nha))
    monkeypatch.setenv("USERPROFILE", str(nha))
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)       # như lúc atexit chạy
    dtv._ghi_dem_html()
    assert not nha.exists()


@pytest.mark.parametrize("bien", ["EBM_CACHE_DIR"])
def test_duong_dem_ngoai_onedrive_mac_dinh(monkeypatch, bien):
    monkeypatch.delenv(bien, raising=False)
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    dtv = _nap("_dtv_cmk_8")
    assert dtv._tep_dem_html() == Path.home() / ".ebm-cache" / dtv._TEN_TEP_DEM_HTML
