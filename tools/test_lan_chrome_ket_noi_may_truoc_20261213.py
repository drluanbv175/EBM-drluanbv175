# -*- coding: utf-8 -*-
"""Cổng «KẾT NỐI MÁY TRƯỚC» của làn Chrome (13/12/2026).

Bác sĩ nói nguyên văn: «Kết hợp làn Chrome và Pubmed,làn Chrome chỉ thực hiện khi các kết nối khác không thể có được trích dẫn
và toàn văn». Lỗi thật cùng ngày: một lượt làn Chrome chạy theo NXB (ACP/OUP/Thieme/Cambridge…) mà chưa chạy lượt gom PubMed/PMC
+ Unpaywall cho cả hàng chờ — `lan_chrome hang-cho` chỉ IN gợi ý «① gom OA trước», không ai kiểm. Nay:
  • `phien_uy_quyen_chrome.ket_noi_may` là MỘT nguồn luật: được vào làn chỉ khi PubMed/PMC (sổ `khong-oa.txt`) VÀ Unpaywall (sổ
    `upw-da-thu.txt`) đã hỏi trong 30 ngày mà không cho toàn văn; kho có XML PMC hoặc Unpaywall «ok» ⇒ không cần làn;
  • `lan_chrome toan-van` và `phien_uy_quyen_chrome --kiem` từ chối TRƯỚC khi in mã JS / trả «được»;
  • `lan_chrome hang-cho` tách bài chưa qua kết nối máy ra dòng ① (kèm lệnh đủ PMID), JSON giữ cả hai nhóm (không bài nào rơi);
  • `gom_toan_van_dashboard.tang_unpaywall` ghi sổ «Unpaywall đã hỏi» — chỉ kết luận chắc, lỗi mạng không ghi.
Ngoại tuyến hoàn toàn.
"""
from __future__ import annotations

import importlib.util
import io
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


P = _nap("_puq_ket_noi_may_20261213", "phien_uy_quyen_chrome.py")
L = _nap("_lan_chrome_ket_noi_may_20261213", "lan_chrome.py")
G = _nap("_gom_tv_ket_noi_may_20261213", "gom_toan_van_dashboard.py")

HOM_NAY = date(2026, 12, 13)


def _so(kho: Path, ten: str, dong: list[str]) -> None:
    (kho / ten).write_text("".join(d + "\n" for d in dong), encoding="utf-8")


def _dong_thi_hanh(tep: str) -> list[str]:
    """Dòng mã THI HÀNH (bỏ chú thích/docstring đơn giản) — chốt khớp dòng, không khớp cả tệp (§0.8)."""
    ra = []
    for d in (TOOLS / tep).read_text(encoding="utf-8").splitlines():
        t = d.strip()
        if t and not t.startswith("#"):
            ra.append(t.split("  # ")[0].split("   # ")[0].rstrip())
    return ra


# ───────────────────────── một nguồn luật: ket_noi_may ─────────────────────────

def test_chua_hoi_ket_noi_nao_thi_khong_duoc(tmp_path):
    duoc, ly = P.ket_noi_may("111", kho=tmp_path, hom_nay=HOM_NAY)
    assert duoc is False and "PubMed/PMC + Unpaywall" in ly and "gom_toan_van_dashboard.py --pmid 111 --unpaywall" in ly
    assert P.LOI_BAC_SI_KET_NOI_MAY in ly, "lý do phải dẫn nguyên văn lời bác sĩ"


def test_moi_hoi_pubmed_chua_hoi_unpaywall_thi_khong_duoc(tmp_path):
    _so(tmp_path, P.SO_PMC_DA_THU, ["111 2026-12-10"])
    duoc, ly = P.ket_noi_may("111", kho=tmp_path, hom_nay=HOM_NAY)
    assert duoc is False and "Unpaywall" in ly and "PubMed/PMC +" not in ly


def test_hoi_du_hai_ket_noi_trong_han_thi_duoc(tmp_path):
    _so(tmp_path, P.SO_PMC_DA_THU, ["111 2026-12-10"])
    _so(tmp_path, P.SO_UPW_DA_THU, ["111 2026-12-12 khong_vi_tri_oa"])
    duoc, ly = P.ket_noi_may("111", kho=tmp_path, hom_nay=HOM_NAY)
    assert duoc is True and "làn Chrome" in ly


def test_so_qua_han_30_ngay_thi_phai_hoi_lai(tmp_path):
    cu = (HOM_NAY - timedelta(days=31)).isoformat()
    _so(tmp_path, P.SO_PMC_DA_THU, [f"111 {cu}"])
    _so(tmp_path, P.SO_UPW_DA_THU, ["111 2026-12-12 khong_doi"])
    duoc, ly = P.ket_noi_may("111", kho=tmp_path, hom_nay=HOM_NAY)
    assert duoc is False and "PubMed/PMC" in ly
    bien = (HOM_NAY - timedelta(days=30)).isoformat()
    _so(tmp_path, P.SO_PMC_DA_THU, [f"111 {bien}"])
    assert P.ket_noi_may("111", kho=tmp_path, hom_nay=HOM_NAY)[0] is True, "đúng 30 ngày vẫn trong hạn"


def test_so_vua_ghi_lai_cung_mtime_van_doc_ban_moi(tmp_path):
    """CI Windows 13/12/2026: ghi lại sổ ngay sau khi đọc giữ NGUYÊN mtime (đồng hồ tệp thô) ⇒ đệm trả bản cũ ⇒ cổng sai."""
    import os
    tep = tmp_path / P.SO_PMC_DA_THU
    _so(tmp_path, P.SO_PMC_DA_THU, ["111 2026-11-01"])
    mt = tep.stat().st_mtime_ns
    assert P.doc_so_ngay(tep)["111"][0] == "2026-11-01"
    _so(tmp_path, P.SO_PMC_DA_THU, ["111 2026-12-01"])   # cùng cỡ tệp
    os.utime(tep, ns=(mt, mt))                           # giả lập đồng hồ thô: mtime không đổi
    assert P.doc_so_ngay(tep)["111"][0] == "2026-12-01"


def test_so_cu_duoc_dem_va_doi_noi_dung_thi_doc_lai(tmp_path):
    import os
    import time as _t
    tep = tmp_path / P.SO_UPW_DA_THU
    _so(tmp_path, P.SO_UPW_DA_THU, ["111 2026-12-01 khong_doi"])
    cu = _t.time_ns() - 3_600_000_000_000
    os.utime(tep, ns=(cu, cu))
    assert P.doc_so_ngay(tep)["111"][1] == "khong_doi"
    _so(tmp_path, P.SO_UPW_DA_THU, ["111 2026-12-01 khong_doi", "222 2026-12-02 ok"])
    assert P.doc_so_ngay(tep)["222"][1] == "ok", "mtime/cỡ đổi ⇒ đọc lại"


def test_da_co_xml_pmc_hoac_unpaywall_ok_thi_khong_can_lan_chrome(tmp_path):
    _so(tmp_path, P.SO_PMC_DA_THU, ["222 2026-12-10"])
    _so(tmp_path, P.SO_UPW_DA_THU, ["222 2026-12-12 ok", "111 2026-12-12 khong_doi"])
    (tmp_path / "PMID-111_PMC123456.xml").write_text("<article/>", encoding="utf-8")
    duoc, ly = P.ket_noi_may("111", kho=tmp_path, hom_nay=HOM_NAY)
    assert duoc is False and P.KHONG_CAN_CHROME in ly and "PMC123456" in ly
    duoc, ly = P.ket_noi_may("222", kho=tmp_path, hom_nay=HOM_NAY)
    assert duoc is False and P.KHONG_CAN_CHROME in ly and "Unpaywall" in ly


def test_kho_vang_thi_fail_closed(tmp_path):
    duoc, ly = P.ket_noi_may("111", kho=tmp_path / "khong-co", hom_nay=HOM_NAY)
    assert duoc is False and "fail-closed" in ly


# ───────────────────────── cổng ở hai lối vào làn Chrome ─────────────────────────

class _PhienGia:
    def __init__(self, ket_noi=(True, "giả: đã qua kết nối máy")):
        self._kn = ket_noi
        self.da_kiem = 0

    def ket_noi_may(self, pmid):
        return self._kn

    def kiem(self, pmid, url, doi=""):
        self.da_kiem += 1
        return 0, "được — phiên giả"

    def phien_mo(self):
        return {"ma": "20261213-1"}


CH = L.doc_cau_hinh()
URL = "https://www.sciencedirect.com/science/article/pii/S0140673624012345"


def test_toan_van_tu_choi_truoc_khi_kiem_khi_chua_qua_ket_noi_may(capsys):
    ph = _PhienGia((False, "chưa hỏi kết nối máy PubMed/PMC + Unpaywall"))
    assert L.lenh_toan_van("42", URL, "", None, 0, phien=ph, cau_hinh=CH) == L.MA_TU_CHOI
    ra = capsys.readouterr().out
    assert "chưa hỏi kết nối máy" in ra and "__ebmTai" not in ra
    assert ph.da_kiem == 0, "phải chặn TRƯỚC phép kiểm phiên (không đợi nhịp cho bài không được vào làn)"


def test_toan_van_qua_cong_thi_in_ma(capsys):
    ph = _PhienGia()
    assert L.lenh_toan_van("42", URL, "", None, 0, phien=ph, cau_hinh=CH) == L.MA_OK
    assert "__ebmTai" in capsys.readouterr().out and ph.da_kiem == 1


def test_phien_thieu_cong_thi_fail_closed(capsys):
    class _CuThieuCong(_PhienGia):
        ket_noi_may = None
    assert L.lenh_toan_van("42", URL, "", None, 0, phien=_CuThieuCong(), cau_hinh=CH) == L.MA_TU_CHOI
    assert "fail-closed" in capsys.readouterr().out


def test_cli_kiem_cua_phien_cung_chan(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(P, "KHO", tmp_path)
    monkeypatch.setattr(P, "kiem", lambda pmid, url, doi="": (0, "được — phiên giả"))
    assert P.main(["--kiem", "42", "--url", URL]) == 3
    assert "chưa hỏi kết nối máy" in capsys.readouterr().out
    hom_nay = date.today().isoformat()
    _so(tmp_path, P.SO_PMC_DA_THU, [f"42 {hom_nay}"])
    _so(tmp_path, P.SO_UPW_DA_THU, [f"42 {hom_nay} khong_qua_cong"])
    assert P.main(["--kiem", "42", "--url", URL]) == 0
    assert "✓ được — phiên giả" in capsys.readouterr().out


def test_dong_thi_hanh_cong_dat_truoc_kiem_va_trong_cli():
    dong = _dong_thi_hanh("lan_chrome.py")
    i_cong = dong.index("duoc, ly_kn = ket_noi_may(phien, pmid)")
    i_kiem = dong.index("ma, ly = _kiem_co_cho(phien, pmid, url, doi, cho, tap_chi)")   # 15/12: + tên tạp chí (bài không DOI)
    assert i_cong < i_kiem
    dp = _dong_thi_hanh("phien_uy_quyen_chrome.py")
    i = dp.index("ma, tb = kiem(a.kiem, a.url, a.doi)")
    assert dp[i + 1:i + 5] == ["if ma == 0:", "duoc, ly_kn = ket_noi_may(a.kiem)", "if not duoc:", "ma, tb = 3, ly_kn"]


# ───────────────────────── hàng chờ: tách nhóm ① ─────────────────────────

class _PhienSo:
    HAN_KET_NOI_MAY_NGAY = 30
    KHONG_CAN_CHROME = P.KHONG_CAN_CHROME

    def __init__(self, bang):
        self.bang = bang

    def ket_noi_may(self, pmid):
        return self.bang[pmid]


def test_tach_hang_cho_va_in_dong_mot_khong_de_sot(capsys):
    ph = _PhienSo({"1": (True, "đã qua"), "2": (False, "chưa hỏi kết nối máy PubMed/PMC"),
                   "3": (False, f"đã có toàn văn từ PubMed/PMC (PMID-3_PMC9.xml) — {P.KHONG_CAN_CHROME}"),
                   "4": (True, "đã qua"), "5": (False, "chưa hỏi kết nối máy Unpaywall")})
    ds = [{"pmid": "1"}, {"pmid": "2"}, {"pmid": "3"}]
    kt = [{"pmid": "4", "nguon_hang_cho": L.NGUON_KHOANG_TRONG}, {"pmid": "5", "nguon_hang_cho": L.NGUON_KHOANG_TRONG}]
    ds2, kt2, chua = L.tach_ket_noi_may(ds, kt, ph)
    assert [x["pmid"] for x in ds2] == ["1"] and [x["pmid"] for x in kt2] == ["4"]
    assert sorted(x["pmid"] for x in chua) == ["2", "3", "5"]
    assert all(x["san_sang_chrome"] is False and x["ket_noi_may"] for x in chua)
    assert all(x["san_sang_chrome"] is True for x in ds2 + kt2)
    L.in_chua_ket_noi_may(chua, ph)
    ra = capsys.readouterr().out
    assert "① Chưa vào làn Chrome — 3 bài: 2 chưa hỏi kết nối máy" in ra and "1 đã có toàn văn từ kết nối máy" in ra
    assert "gom_toan_van_dashboard.py --pmid 2 5 --unpaywall" in ra, "lệnh phải mang ĐỦ PMID chưa hỏi, không gồm bài đã có"


def test_hang_cho_ghi_json_ca_hai_nhom():
    dong = _dong_thi_hanh("lan_chrome.py")
    assert "ds, kt, chua = tach_ket_noi_may(ds, kt, phien)" in dong
    assert 'ra_json.write_text(json.dumps(ds + kt + chua, ensure_ascii=False, indent=1) + "\\n", encoding="utf-8")' in dong
    assert "in_chua_ket_noi_may(chua, phien)" in dong and "in_chua_ket_noi_may(chua_kt, phien)" in dong
    assert 'ra_json.write_text(json.dumps(kt + chua_kt, ensure_ascii=False, indent=1) + "\\n", encoding="utf-8")' in dong, \
        "--khoang-trong: JSON giữ cả ứng viên chưa qua kết nối máy"


# ───────────────────────── sổ «Unpaywall đã hỏi» ─────────────────────────

class _PhanHoi(io.BytesIO):
    def __init__(self, du_lieu: bytes, url: str):
        super().__init__(du_lieu)
        self._url = url

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _mang(monkeypatch, bang_doi: dict, unpaywall: dict, loi_upw: set):
    def urlopen(req, timeout=None, context=None):
        url = req if isinstance(req, str) else req.full_url
        if "esummary.fcgi" in url:
            pm = url.split("id=")[1].split("&")[0]
            ids = [{"idtype": "doi", "value": bang_doi[pm]}] if bang_doi.get(pm) else []
            return _PhanHoi(json.dumps({"result": {pm: {"articleids": ids}}}).encode(), url)
        if "api.unpaywall.org" in url:
            doi = url.split("/v2/")[1].split("?")[0]
            if doi in loi_upw:
                raise OSError("mạng giả rớt")
            return _PhanHoi(json.dumps(unpaywall[doi]).encode(), url)
        raise AssertionError(f"không được mở nội dung: {url}")
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    monkeypatch.setattr(G, "_email_lich_su", lambda: "test@example.org")
    monkeypatch.setattr(G, "_nap_dtv", lambda: None)
    monkeypatch.setattr(G.time, "sleep", lambda s: None)


def test_tang_unpaywall_ghi_ket_luan_chac_va_bo_qua_loi_mang(monkeypatch, tmp_path):
    monkeypatch.setattr(G, "KHO", tmp_path)
    _mang(monkeypatch, {"111": "", "222": "10.9999/khong-oa", "333": "10.9999/rot"},
          {"10.9999/khong-oa": {"is_oa": False, "title": "x", "best_oa_location": None, "oa_locations": []}},
          {"10.9999/rot"})
    moi, thieu = G.tang_unpaywall(["111", "222", "333"])
    assert moi == 0 and sorted(thieu) == ["111", "222", "333"]
    so = P.doc_so_ngay(tmp_path / G.SO_UPW_DA_THU)
    assert so["111"][1] == "khong_doi" and so["222"][1] == "khong_vi_tri_oa"
    assert "333" not in so, "lỗi mạng KHÔNG phải kết luận — lượt sau phải hỏi lại"
    assert G.SO_UPW_DA_THU == P.SO_UPW_DA_THU, "hai mô-đun phải đọc/ghi CÙNG một sổ"


def test_so_upw_bo_muc_qua_han_va_giu_muc_con_han(tmp_path):
    cu = (HOM_NAY - timedelta(days=40)).isoformat()
    _so(tmp_path, G.SO_UPW_DA_THU, [f"1 {cu} khong_doi", "2 2026-12-01 ok"])
    G.ghi_so_upw_da_thu(tmp_path, {"3": "sai_bai"}, hom_nay=HOM_NAY)
    dong = (tmp_path / G.SO_UPW_DA_THU).read_text(encoding="utf-8").splitlines()
    assert dong == ["2 2026-12-01 ok", "3 2026-12-13 sai_bai"]


def test_tron_vong_gom_roi_lan_chrome_moi_nhan(monkeypatch, tmp_path):
    """Trọn vòng: chưa gom ⇒ làn Chrome từ chối; gom (PMC đã ghi + Unpaywall không có bản mở) ⇒ làn Chrome nhận."""
    monkeypatch.setattr(G, "KHO", tmp_path)
    _so(tmp_path, P.SO_PMC_DA_THU, [f"444 {date.today().isoformat()}"])
    assert P.ket_noi_may("444", kho=tmp_path)[0] is False
    _mang(monkeypatch, {"444": "10.9999/dong"},
          {"10.9999/dong": {"is_oa": False, "title": "x", "best_oa_location": None, "oa_locations": []}}, set())
    G.tang_unpaywall(["444"])
    assert P.ket_noi_may("444", kho=tmp_path)[0] is True



# ───────────────────────── HTTP 4xx dứt khoát = kết luận chắc (13/12/2026 tối) ─────────────────────────
# Đo thật: 54/58 PMID hàng chờ chỉ vướng HTTPError 4xx (sciencedirect 403, hdl.handle.net…) ⇒ trước bản vá không bao giờ vào sổ
# «Unpaywall đã hỏi» ⇒ cổng làn Chrome giữ ngoài làn mãi, trái lời bác sĩ («…khi các kết nối khác không thể có được…»).

def _loi_http(ma: int):
    import urllib.error
    return urllib.error.HTTPError("https://vi-tri.example/a.pdf", ma, "x", {}, None)


def test_phan_loai_http_dut_khoat_va_tam():
    import urllib.error
    for ma in (401, 403, 404, 410, 451):
        assert G.tu_choi_http_dut_khoat(_loi_http(ma)) == ma
    for ma in (408, 425, 429, 500, 502, 503):
        assert G.tu_choi_http_dut_khoat(_loi_http(ma)) == 0, ma
    assert G.tu_choi_http_dut_khoat(urllib.error.URLError("rớt mạng")) == 0
    assert G.tu_choi_http_dut_khoat(TimeoutError()) == 0


def _upw_vi_tri(monkeypatch, tmp_path, hanh_vi: list):
    """Unpaywall trả N vị trí OA; `_tai_vi_tri_upw` ở vị trí i làm theo hanh_vi[i] (ngoại lệ ⇒ ném, chuỗi ⇒ không qua cổng)."""
    monkeypatch.setattr(G, "KHO", tmp_path)
    monkeypatch.setattr(G, "_email_lich_su", lambda: "test@example.org")
    monkeypatch.setattr(G.time, "sleep", lambda s: None)
    monkeypatch.setattr(G, "doi_cua_pmid", lambda pm, email, tt: "10.9999/x")
    urls = [f"https://vi-tri{i}.example/a.pdf" for i in range(len(hanh_vi))]
    monkeypatch.setattr(G, "vi_tri_oa_duoc_luu", lambda uj, doi, phan_giai_doi=None: (list(urls), ""))

    def urlopen(req, timeout=None, context=None):
        url = req if isinstance(req, str) else req.full_url
        assert "api.unpaywall.org" in url, url
        return _PhanHoi(json.dumps({"title": "x", "is_oa": True}).encode(), url)
    monkeypatch.setattr("urllib.request.urlopen", urlopen)

    def tai(pm, url, gom, rq, doi="", tieu_de=""):
        h = hanh_vi[urls.index(url)]
        if isinstance(h, BaseException):
            raise h
        return False, f"  ⚠ Unpaywall {pm}: {h}"
    monkeypatch.setattr(G, "_tai_vi_tri_upw", tai)


@pytest.mark.parametrize("hanh_vi, ket_luan", [
    ([_loi_http(403)], "http_4xx"),
    ([_loi_http(404), "không đủ dấu hiệu toàn văn"], "http_4xx"),
    (["không đủ dấu hiệu toàn văn"], "khong_qua_cong"),
    ([_loi_http(503)], None),
    ([_loi_http(429)], None),
    ([_loi_http(403), _loi_http(502)], None),
])
def test_tang_unpaywall_ghi_4xx_la_ket_luan_loi_tam_thi_khong(monkeypatch, tmp_path, capsys, hanh_vi, ket_luan):
    _upw_vi_tri(monkeypatch, tmp_path, hanh_vi)
    moi, thieu = G.tang_unpaywall(["555"])
    assert moi == 0 and thieu == ["555"]
    so = P.doc_so_ngay(tmp_path / G.SO_UPW_DA_THU)
    if ket_luan is None:
        assert "555" not in so, "lỗi tạm (5xx/429/mạng) KHÔNG phải kết luận — lượt sau phải hỏi lại"
    else:
        assert so["555"][1] == ket_luan
    if any(isinstance(h, Exception) and G.tu_choi_http_dut_khoat(h) for h in hanh_vi):
        assert "máy chủ từ chối máy" in capsys.readouterr().out


def test_tron_vong_4xx_thi_lan_chrome_nhan(monkeypatch, tmp_path):
    _upw_vi_tri(monkeypatch, tmp_path, [_loi_http(403)])
    _so(tmp_path, P.SO_PMC_DA_THU, [f"555 {date.today().isoformat()}"])
    assert P.ket_noi_may("555", kho=tmp_path)[0] is False
    G.tang_unpaywall(["555"])
    duoc, ly = P.ket_noi_may("555", kho=tmp_path)
    assert duoc is True and "http_4xx" in ly


# ───────────────────────── API Unpaywall 404 = «Unpaywall không có DOI» là kết luận chắc (13/12/2026 đêm) ─────────────────────────
# Đo thật: 8/13 PMID dòng ① (DOI 10.19540 CNKI · 10.3760 Chin Med J · 10.26355 ERMPS · 10.23785 Praxis · 10.15036 Arerugi) nhận
# HTTP 404 từ chính api.unpaywall.org ở hai lượt liền ⇒ trước bản vá rơi vào nhánh «lỗi tạm», không bao giờ vào sổ ⇒ kẹt ngoài làn.

def _upw_api_loi(monkeypatch, tmp_path, ma: int):
    import urllib.error
    monkeypatch.setattr(G, "KHO", tmp_path)
    monkeypatch.setattr(G, "_email_lich_su", lambda: "test@example.org")
    monkeypatch.setattr(G.time, "sleep", lambda s: None)
    monkeypatch.setattr(G, "doi_cua_pmid", lambda pm, email, tt: "10.19540/j.cnki.x")

    def urlopen(req, timeout=None, context=None):
        url = req if isinstance(req, str) else req.full_url
        assert "api.unpaywall.org" in url, url
        raise urllib.error.HTTPError(url, ma, "x", {}, None)
    monkeypatch.setattr("urllib.request.urlopen", urlopen)


@pytest.mark.parametrize("ma, ket_luan", [(404, "khong_co_trong_upw"), (422, None), (429, None), (500, None), (503, None)])
def test_api_unpaywall_404_la_ket_luan_ma_khac_la_loi_tam(monkeypatch, tmp_path, capsys, ma, ket_luan):
    _upw_api_loi(monkeypatch, tmp_path, ma)
    moi, thieu = G.tang_unpaywall(["777"])
    assert moi == 0 and thieu == ["777"]
    so = P.doc_so_ngay(tmp_path / G.SO_UPW_DA_THU)
    ra = capsys.readouterr().out
    if ket_luan is None:
        assert "777" not in so, "422/429/5xx ở API nói về YÊU CẦU của máy — lượt sau phải hỏi lại"
        assert "lần sau thử lại" in ra
    else:
        assert so["777"][1] == ket_luan
        assert "không có trong Unpaywall (HTTP 404)" in ra


def test_phan_loai_api_404():
    import urllib.error
    assert G.upw_khong_co_doi(urllib.error.HTTPError("u", 404, "x", {}, None)) is True
    for ma in (403, 410, 422, 429, 500):
        assert G.upw_khong_co_doi(urllib.error.HTTPError("u", ma, "x", {}, None)) is False, ma
    assert G.upw_khong_co_doi(urllib.error.URLError("rớt mạng")) is False


def test_tron_vong_api_404_thi_lan_chrome_nhan(monkeypatch, tmp_path):
    _upw_api_loi(monkeypatch, tmp_path, 404)
    _so(tmp_path, P.SO_PMC_DA_THU, [f"777 {date.today().isoformat()}"])
    assert P.ket_noi_may("777", kho=tmp_path)[0] is False
    G.tang_unpaywall(["777"])
    duoc, ly = P.ket_noi_may("777", kho=tmp_path)
    assert duoc is True and "khong_co_trong_upw" in ly

