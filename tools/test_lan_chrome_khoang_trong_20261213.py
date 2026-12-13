"""Chốt LÀN CHROME cho ỨNG VIÊN KHOẢNG TRỐNG (13/12/2026).

Bác sĩ nói trong chat, nguyên văn: «Đã xây dựng làn Chrome giúp hoàn thiện các chứng cứ,khoảng trống;Hãy luôn ghi nhớ không để tôi
phải nhắc lại và bỏ sót». Đo cùng ngày: `lan_chrome.py hang-cho` chỉ đọc phiếu toàn văn của dashboard; cả bốn công cụ vòng khoảng
trống (`tim_chung_cu_khoang_trong` · `hang_cho_ban_noi_tiep` · `vong_khoang_trong` · `chon_ung_vien_khoang_trong`) không nhắc làn
Chrome ⇒ 951 ứng viên đủ điều kiện chưa có toàn văn không bao giờ tới làn, hòm việc không có dòng nào.

Bất biến được chốt: lượt tìm giữ DOI ứng viên (không đoán DOI) · phiếu gắn `toan_van` cho từng ứng viên/phiếu/cả hàng chờ, kho
không đo được ⇒ ⚪ (không phải 0) · báo cáo phiếu in lối ① gom OA ② làn Chrome · `lan_chrome.py hang-cho` LUÔN in dòng ứng viên
khoảng trống, `--khoang-trong` in trình tự đủ, URL DOI/PubMed, ưu tiên sau dashboard, không trùng · hòm việc (giác quan vòng) có dòng
🛎 khi còn bài thiếu, và KHÔNG im khi hàng chờ chưa lập/bản cũ/kho ⚪.
Không mạng (NCBI là hàm giả), dữ liệu giả dưới tmp_path.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_lan_chrome_khoang_trong_20261213.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


TK = _nap("_tim_kt_lan_chrome", "tim_chung_cu_khoang_trong.py")
HCB = _nap("_hang_cho_noi_tiep_lan_chrome", "hang_cho_ban_noi_tiep.py")
LC = _nap("_lan_chrome_kt", "lan_chrome.py")
V = _nap("_vong_kt_lan_chrome", "vong_khoang_trong.py")
UV_OK = "✓ không phát hiện rút bài (tra 2026-12-13)"


def _dong_thi_hanh(tep: str) -> list[str]:
    """Dòng mã THI HÀNH (bỏ dòng chú thích/chuỗi tài liệu đầu dòng) — chốt khớp dòng, không khớp cả tệp."""
    ra = []
    for d in (REPO / "tools" / tep).read_text(encoding="utf-8").splitlines():
        t = d.strip()
        if t and not t.startswith(("#", '"', "'")):
            ra.append(t)
    return ra


# ───────────────────────────── ① lượt tìm giữ DOI ─────────────────────────────
def test_doi_esummary_articleids_roi_elocationid_khong_doan():
    assert TK.doi_esummary({"articleids": [{"idtype": "pubmed", "value": "1"}, {"idtype": "doi", "value": "10.1/abc"}]}) == "10.1/abc"
    assert TK.doi_esummary({"elocationid": "pii: S1. doi: 10.2/xyz."}) == "10.2/xyz"
    assert TK.doi_esummary({"articleids": [{"idtype": "doi", "value": "khong-phai-doi"}]}) == ""
    assert TK.doi_esummary({}) == "" and TK.doi_esummary(None) == ""


def test_lien_ket_moi_hon_giu_doi_cua_ung_vien(monkeypatch):
    monkeypatch.setattr(TK.time, "sleep", lambda *_: None)

    def goi(url):
        if "elink.fcgi" in url:
            return {"linksets": [{"linksetdbs": [{"links": ["111", "222"]}]}]}
        return {"result": {
            "111": {"pubdate": "2024 Mar", "pubtype": ["Systematic Review"], "title": "Cluster headache prophylaxis review",
                    "source": "Headache", "articleids": [{"idtype": "doi", "value": "10.9/ch.111"}]},
            "222": {"pubdate": "2025", "pubtype": ["Meta-Analysis"], "title": "Cluster headache meta-analysis", "source": "Cephalalgia"}}}

    kq = TK.lien_ket_moi_hon("999", "tong_quan", 2000, frozenset({"cluster", "headache"}), goi=goi)
    theo = {u["pmid"]: u for u in kq["ung_vien"]}
    assert theo["111"]["doi"] == "10.9/ch.111", "lượt tìm phải giữ DOI để làn Chrome có URL bài"
    assert "doi" not in theo["222"], "không có DOI thì KHÔNG ghi khoá rỗng/đoán"


# ───────────────────────────── ② phiếu gắn toàn văn ─────────────────────────────
def _rec(*uv, nam_goc=2015):
    return {"do_duoc": True, "nam_goc": nam_goc, "ung_vien": list(uv)}


def _uv(pmid, nam=2024, loai="Tổng quan hệ thống", doi=None):
    u = {"pmid": pmid, "nam": nam, "loai": loai, "rut": UV_OK, "tieu_de": "T%s" % pmid, "tap_chi": "J"}
    if doi:
        u["doi"] = doi
    return u


def test_ung_vien_du_dieu_kien_mang_doi():
    ds, _ = HCB.ung_vien_du_dieu_kien(_rec(_uv("1", doi="10.1/a"), _uv("2")))
    assert ds[0]["doi"] == "10.1/a" and "doi" not in ds[1]


def _hc(*nhom):
    """Hàng chờ giả: mỗi phần tử (chủ đề, [pmid…])."""
    return {"phieu": [{"chu_de": cd, "khoang_trong": [{"ung_vien": [_uv(p, doi=("10.5/%s" % p) if p.endswith("1") else None)
                                                                     for p in pms]}]} for cd, pms in nhom]}


def test_danh_dau_toan_van_phan_loai_dem_va_khong_doi_dau_vao():
    hc = _hc(("A_20261201", ["11", "12", "13"]), ("B_20261201", ["13", "14"]))
    ra = HCB.danh_dau_toan_van(hc, ({"11"}, {"12"}))
    tt = {u["pmid"]: u["toan_van"] for p in ra["phieu"] for g in p["khoang_trong"] for u in g["ung_vien"]}
    assert tt == {"11": "co_trong_kho", "12": "khong_quyen", "13": "chua", "14": "chua"}
    assert ra["phieu"][0]["toan_van"] == {"co_trong_kho": 1, "khong_quyen": 1, "chua": 1}
    assert ra["toan_van"]["do_duoc"] is True and ra["toan_van"]["chua"] == 2 and ra["toan_van"]["chua_pmid"] == ["13", "14"]
    assert "lan_chrome.py hang-cho --khoang-trong" in ra["toan_van"]["lan"] and "--unpaywall" in ra["toan_van"]["lan"]
    assert "toan_van" not in hc and "toan_van" not in hc["phieu"][0]["khoang_trong"][0]["ung_vien"][0], "hàm THUẦN"


def test_kho_khong_do_duoc_la_trang_khong_phai_0():
    ra = HCB.danh_dau_toan_van(_hc(("A", ["11"])), None)
    assert ra["toan_van"]["do_duoc"] is False and "chua" not in ra["toan_van"] and "⚪" in ra["toan_van"]["nhan"]
    assert HCB.danh_dau_toan_van(None, ({"1"}, set())) is None


def test_kho_toan_van_doc_ten_tep_va_so_khong_quyen(tmp_path):
    assert HCB.kho_toan_van(tmp_path) is None, "kho vắng ⇒ ⚪"
    kho = tmp_path / "EBM-Dashboards" / "toan_van_oa"
    (kho / "trinh_duyet").mkdir(parents=True)
    (kho / "PMID-11_OA.html").write_text("x", encoding="utf-8")
    (kho / "PMID-15_CHR.pdf").write_text("x", encoding="utf-8")
    hom_nay = dt.date(2026, 12, 13)
    dong = [{"pmid": "12", "ngay": "2026-12-01", "ly_do": "trang abstract Ovid"},
            {"pmid": "13", "ngay": "2025-01-01", "ly_do": "quá hạn 90 ngày"},
            {"doi": "10.1/khong-pmid", "ngay": "2026-12-01", "ly_do": "chỉ DOI"}]
    (kho / "trinh_duyet" / "khong-truy-cap.jsonl").write_text("\n".join(json.dumps(d) for d in dong) + "\n", encoding="utf-8")
    co, khong = HCB.kho_toan_van(tmp_path, hom_nay)
    assert co == {"11", "15"} and khong == {"12"}


def test_bao_cao_phieu_noi_lan_chrome(capsys):
    hc = HCB.danh_dau_toan_van(HCB.lap_hang_cho([], {"do_luc": "2026-12-13", "ket": {}, "phien_ban": 1}), (set(), set()))
    hc["toan_van"].update({"chua": 3, "co_trong_kho": 1, "khong_quyen": 0,
                           "lan": "① làn gom OA: x ② còn thiếu ⇒ LÀN CHROME: " + HCB.LENH_LAN_CHROME})
    HCB.in_bao_cao(hc, "CHẠY KHÔ", 0)
    out = capsys.readouterr().out
    assert "3 CHƯA có" in out and HCB.LENH_LAN_CHROME in out
    hc["toan_van"] = {"do_duoc": False, "nhan": "⚪ không đo được kho toàn văn — không phải «0 bài thiếu»"}
    HCB.in_bao_cao(hc, "CHẠY KHÔ", 0)
    assert "⚪ không đo được kho toàn văn" in capsys.readouterr().out


def test_main_that_su_gan_toan_van_tu_kho():
    # 13/12/2026: main còn đọc sổ ứng viên đã xem (test_ung_vien_da_trich_da_xem_20261213.py) — vẫn đo toàn văn thật.
    assert "hc = danh_dau_toan_van(lap_hang_cho(kts, uv, tep, uoc_tinh_tham_khao(), _tim().doc_so_da_xem(goc)), " \
           "kho_toan_van(goc))" in _dong_thi_hanh("hang_cho_ban_noi_tiep.py"), "KN-05: main phải đo toàn văn thật"


# ───────────────────────────── ③ hàng chờ làn Chrome ─────────────────────────────
def test_dung_hang_cho_khoang_trong_url_uu_tien_va_loai_tru():
    hc = HCB.danh_dau_toan_van(_hc(("A_20261201", ["21", "22", "23", "24"]), ("B_20261201", ["22"])), ({"23"}, set()))
    ds = LC.dung_hang_cho_khoang_trong(hc, da_co={"24"})
    theo = {x["pmid"]: x for x in ds}
    assert set(theo) == {"21", "22"}, "bỏ bài đã có trong kho (23) và bài đã nằm trong hàng chờ dashboard (24); mỗi PMID một lần"
    assert theo["21"]["url"] == "https://doi.org/10.5/21" and theo["21"]["mien"] == "doi.org"
    assert theo["22"]["url"] == "https://pubmed.ncbi.nlm.nih.gov/22/", "không có DOI ⇒ trang PubMed, KHÔNG đoán DOI"
    assert all(x["uu_tien"] == LC.UU_TIEN_KHOANG_TRONG > max(LC.UU_TIEN.values()) for x in ds), "sau mọi mục dashboard"
    assert all(x["nguon_hang_cho"] == "khoang_trong" for x in ds)
    assert LC.dung_hang_cho_khoang_trong(HCB.danh_dau_toan_van(_hc(("A", ["21"])), None)) == [], "kho ⚪ ⇒ không dựng"
    assert LC.dung_hang_cho_khoang_trong({"phieu": _hc(("A", ["21"]))["phieu"]}) == [], "chưa gắn toàn văn ⇒ không dựng"


def test_in_khoang_trong_mot_dong_chi_tiet_va_trang(capsys):
    kt = [{"pmid": "21", "chu_de": "A_20261201", "mien": "doi.org"}, {"pmid": "22", "chu_de": "B_20261201", "mien": "doi.org"}]
    LC.in_khoang_trong(kt, "", False)
    out = capsys.readouterr().out
    assert "2 bài · 2 chủ đề" in out and "hang-cho --khoang-trong" in out
    LC.in_khoang_trong(kt, "", True)
    out = capsys.readouterr().out
    assert "--pmid 21 22 --unpaywall" in out and "phien_uy_quyen_chrome.py --mo" in out and "lan_chrome.py toan-van" in out
    assert "② còn thiếu ⇒ LÀN CHROME" in out, "trình tự phải gọi đúng tên làn — bác sĩ đọc dòng này để biết việc của làn Chrome"
    LC.in_khoang_trong([], "⚪ không đo được kho toàn văn", False)
    assert "⚪" in capsys.readouterr().out


def test_hang_cho_luon_in_khoi_khoang_trong_va_co_co_dong_lenh():
    dong = _dong_thi_hanh("lan_chrome.py")
    assert "in_khoang_trong(kt, loi_kt, False)" in dong, "bảng dashboard phải LUÔN kèm dòng ứng viên khoảng trống"
    assert "kt, loi_kt = _hang_cho_khoang_trong({x[\"pmid\"] for x in ds})" in dong
    assert "return lenh_hang_cho(a.mien, a.json, a.khoang_trong)" in dong


# ───────────────────────────── ④ hòm việc ─────────────────────────────
def _so_rong(goc: Path):
    V.ghi_nguyen_tu(goc / "state" / V.TEN_TEP, V.dung_so([], {}, None, None, None, None, dt.date(2026, 12, 13)))


def test_hom_viec_nhac_lan_chrome_va_khong_im_khi_chua_do(tmp_path):
    env = {V.BIEN_CO: "bat"}
    (tmp_path / "state").mkdir()
    _so_rong(tmp_path)
    st = tmp_path / "state"
    assert V.giac_quan(tmp_path, env, tmp_path) == ([], ""), "chưa có ứng viên lẫn hàng chờ ⇒ chưa có việc"
    (st / V.TEN_TEP_UNG_VIEN).write_text("{}", encoding="utf-8")
    ra, _ = V.giac_quan(tmp_path, env, tmp_path)
    assert len(ra) == 1 and ra[0][1] == "🛎" and ra[0][3] == V.LENH_LAP_NOI_TIEP, "có ứng viên mà chưa lập hàng chờ ⇒ KHÔNG im"
    (st / V.TEN_TEP_NOI_TIEP).write_text(json.dumps({"phieu": []}), encoding="utf-8")
    ra, _ = V.giac_quan(tmp_path, env, tmp_path)
    assert len(ra) == 1 and "CHƯA đo toàn văn" in ra[0][2], "hàng chờ bản cũ (chưa có ô toan_van) ⇒ nhắc lập lại"
    (st / V.TEN_TEP_NOI_TIEP).write_text(json.dumps({"toan_van": {"do_duoc": False, "nhan": "⚪ kho"}}), encoding="utf-8")
    ra, _ = V.giac_quan(tmp_path, env, tmp_path)
    assert len(ra) == 1 and "⚪" in ra[0][2] and "0 bài thiếu" in ra[0][2]
    (st / V.TEN_TEP_NOI_TIEP).write_text(json.dumps({"toan_van": {"do_duoc": True, "chua": 0}}), encoding="utf-8")
    assert V.giac_quan(tmp_path, env, tmp_path) == ([], ""), "đủ toàn văn ⇒ không việc"
    (st / V.TEN_TEP_NOI_TIEP).write_text(json.dumps({"toan_van": {"do_duoc": True, "chua": 943}}), encoding="utf-8")
    ra, _ = V.giac_quan(tmp_path, env, tmp_path)
    assert len(ra) == 1 and "943 ứng viên" in ra[0][2] and "LÀN CHROME" in ra[0][2] and ra[0][3] == V.LENH_LAN_CHROME_KT
    assert V.giac_quan(tmp_path, {}, tmp_path) == ([], ""), "cờ vòng tắt ⇒ im lặng"


def test_ten_tep_va_lenh_khop_giua_cac_cong_cu():
    assert V.TEN_TEP_NOI_TIEP == HCB.TEN_TEP
    assert V.LENH_LAN_CHROME_KT == HCB.LENH_LAN_CHROME
    assert "ra.extend(_viec_toan_van(Path(goc)))" in _dong_thi_hanh("vong_khoang_trong.py"), "giác quan thật sự gọi"
