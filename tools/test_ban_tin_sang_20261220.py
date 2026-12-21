#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hồi quy 20/12/2026: đồng bộ «Bản tin y học sáng» thành ứng viên CHƯA thẩm định (bác sĩ yêu cầu).

Kiểm: khuôn sai ⇒ mã 2, không ghi gì; chạy thử không ghi; `--ghi` ghi bản gốc + ứng viên + hàng chờ, chạy lại cùng dữ liệu không
nhân đôi; hai tin chung một url vẫn hai mã; nguồn ĐÃ RÚT không vào hàng chờ cập nhật và bật mã 1; chỉ DOI/PMID ĐÃ xác minh mới vào
`ung-vien-ngoai-quet.jsonl` (đúng khoá của làn tài khoản), tin chưa có định danh vào hàng chờ tìm nguồn gốc; miền cấm không bao giờ
tải; không có chữ «chưa bị rút» ở bất kỳ đầu ra nào; định danh từ thẻ meta chỉ nhận khi đúng một; gợi ý liên kết mở viết tắt và
không khớp giả theo tuổi; engine vắng khi --online ⇒ mã 3 không ghi. Ngoại tuyến — hàm tải trang và bộ kiểm rút bài GIẢ."""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("ban_tin_sang_t", REPO / "tools" / "ban_tin_sang.py")
B = importlib.util.module_from_spec(_spec)
sys.modules["ban_tin_sang_t"] = B
_spec.loader.exec_module(B)

EMA = "https://www.ema.europa.eu/en/news/meeting-highlights-chmp-7-10-december-2026"
BAN_TIN = {
    "at": "2026-12-19T22:15:00Z",
    "headline": "Thuốc béo phì mới, HD Dengue 2026",
    "items": [
        {"title": "FDA duyệt thuốc X trị béo phì", "why": "Giảm cân", "url": "https://www.fda.gov/drugs/news/x?utm_source=a"},
        {"title": "Orforglipron uống cho ĐTĐ típ 2", "why": "Không kém glargine", "url": "https://www.ajmc.com/view/orfo"},
        {"title": "CHMP ủng hộ vắc xin cúm mRNA", "why": "Cho người từ 50 tuổi trở lên", "url": EMA},
        {"title": "CHMP ủng hộ enlicitide (PCSK9 uống)", "why": "Tăng cholesterol", "url": EMA},
        {"title": "Bài tổng quan mới về giấc ngủ", "why": "Đọc thêm", "url": "https://doi.org/10.1000/abc.123"},
    ],
}
BAY_GIO = datetime(2026, 12, 19, 23, 0, tzinfo=timezone.utc)


def _goc(tmp_path: Path) -> Path:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "surveillance").mkdir(parents=True)
    (goc / "state").mkdir()
    (goc / "EBM-Dashboards" / "watchlist.json").write_text(json.dumps({"topics": [
        {"topic": "Đái tháo đường type 2 — điều trị", "active": True, "queries": [{"query": "type 2 diabetes"}]},
        {"topic": "Rối loạn lipid máu / statin", "active": True, "queries": [{"query": "PCSK9 OR statin"}]},
        {"topic": "Chủ đề đã tắt orforglipron", "active": False},
    ]}, ensure_ascii=False), encoding="utf-8")
    (goc / "state" / "vong-khoang-trong.json").write_text(json.dumps({"do_ngay": "2026-12-18", "muc": {
        "A.html|ITEM-01|PMID:1": {"con_trong": True, "tieu_de": "Orforglipron ACHIEVE: an toàn ở ĐTĐ típ 2",
                                  "pico": [["P", "người lớn ĐTĐ típ 2"]], "slug_hien_hanh": "A_1"},
        "B.html|ITEM-02|PMID:2": {"con_trong": True, "tieu_de": "Tầm soát ung thư ở người từ 50 tuổi trở lên", "pico": [],
                                  "slug_hien_hanh": "B_1"},
        "C.html|ITEM-03|PMID:3": {"con_trong": False, "tieu_de": "Orforglipron đã đóng", "pico": []},
    }}, ensure_ascii=False), encoding="utf-8")
    return goc


def _tep(tmp_path: Path, d: object) -> Path:
    p = tmp_path / "vao.json"
    p.write_text(json.dumps(d, ensure_ascii=False) if not isinstance(d, str) else d, encoding="utf-8")
    return p


def _dong(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def _moi_tep(goc: Path) -> set[str]:
    return {str(p.relative_to(goc)) for p in goc.rglob("*") if p.is_file()}


# ── khuôn ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_khuon_hop_le_va_cac_loi():
    assert B.kiem_khuon(BAN_TIN) == []
    assert B.kiem_khuon([]) == ["gốc JSON không phải object"]
    assert any("`at`" in x for x in B.kiem_khuon({**BAN_TIN, "at": "hôm qua"}))
    assert any("> 6" in x for x in B.kiem_khuon({**BAN_TIN, "items": BAN_TIN["items"] * 2}))
    xau = {**BAN_TIN, "items": [{"title": "t", "why": "w", "url": "javascript:alert(1)"}]}
    assert any("url" in x for x in B.kiem_khuon(xau))
    assert any("`why`" in x for x in B.kiem_khuon({**BAN_TIN, "items": [{"title": "t", "url": "https://a.vn/x"}]}))


@pytest.mark.parametrize("vao", [{"at": "2026-12-19T22:15:00Z", "headline": "", "items": []}, "{không phải json", ""])
def test_sai_khuon_ma_2_khong_ghi_gi(tmp_path, vao):
    goc = _goc(tmp_path)
    truoc = _moi_tep(goc)
    assert B.main(["--tep", str(_tep(tmp_path, vao)), "--goc-du-lieu", str(goc), "--ghi"]) == 2
    assert _moi_tep(goc) == truoc


# ── chạy thử / ghi / chạy lại ────────────────────────────────────────────────────────────────────────────────────────────
def test_chay_thu_khong_ghi(tmp_path):
    goc = _goc(tmp_path)
    truoc = _moi_tep(goc)
    assert B.main(["--tep", str(_tep(tmp_path, BAN_TIN)), "--goc-du-lieu", str(goc)]) in (0, 1)
    assert _moi_tep(goc) == truoc


def test_ghi_roi_chay_lai_khong_nhan_doi(tmp_path, capsys):
    goc = _goc(tmp_path)
    vao = _tep(tmp_path, BAN_TIN)
    B.main(["--tep", str(vao), "--goc-du-lieu", str(goc), "--ghi"])
    dd = B.duong_dan(goc)
    goc_tep = list(dd["goc"].glob("2026-12-20_*.json"))   # 22:15Z ngày 19 = 05:15 giờ VN ngày 20
    assert len(goc_tep) == 1 and goc_tep[0].read_bytes() == vao.read_bytes()
    uv = _dong(dd["ung_vien"])
    assert len(uv) == 5 and all(d["trang_thai"] == "CANDIDATE" and d["chua_tham_dinh"] is True for d in uv)
    assert len({d["ma_tin"] for d in uv}) == 5                         # hai tin chung url EMA vẫn hai mã
    dth = _dong(dd["doi_thuc_hanh"])
    assert {d["title"] for d in dth} == {"FDA duyệt thuốc X trị béo phì", "CHMP ủng hộ vắc xin cúm mRNA",
                                         "CHMP ủng hộ enlicitide (PCSK9 uống)"}
    assert all(d["trang_thai"] == "CAN_TIM_NGUON_GOC" for d in dth)
    assert not dd["ngoai_quet"].exists()                                 # ngoại tuyến: không gì xác minh được ⇒ không vào hàng này
    assert len(list(dd["bao_cao"].glob("*.json"))) == 1
    capsys.readouterr()
    B.main(["--tep", str(vao), "--goc-du-lieu", str(goc), "--ghi"])
    assert "ĐÃ ĐỒNG BỘ TRƯỚC ĐÓ" in capsys.readouterr().out
    assert len(_dong(dd["ung_vien"])) == 5 and len(_dong(dd["doi_thuc_hanh"])) == 3
    assert len(list(dd["goc"].glob("*.json"))) == 1


def test_ma_tin_on_dinh_bo_utm():
    a = B.ma_tin("https://WWW.fda.gov/x?utm_source=z&id=1#doan", "FDA duyệt X")
    assert a == B.ma_tin("https://www.fda.gov/x?id=1", "FDA  duyệt X")
    assert a != B.ma_tin("https://www.fda.gov/x?id=1", "FDA duyệt Y")


# ── kiểm nguồn + rút bài (giả) ───────────────────────────────────────────────────────────────────────────────────────────
class _Tai:
    def __init__(self, trang: dict[str, str] | None = None):
        self.goi: list[str] = []
        self.trang = trang or {}

    def __call__(self, url):
        self.goi.append(url)
        return {"ma_http": 200, "html": self.trang.get(url, "<html></html>"), "loi": ""}


def _xu_ly(goc, du_lieu, kiem, tai=None, bay_gio=BAY_GIO):
    tho = json.dumps(du_lieu, ensure_ascii=False).encode("utf-8")
    return B.xu_ly(du_lieu, tho, B.duong_dan(goc), online=True, tai=tai or _Tai(), kiem=kiem, bay_gio=bay_gio)


def test_nguon_da_rut_khong_vao_hang_va_bat_ma_1(tmp_path):
    goc = _goc(tmp_path)
    d = {**BAN_TIN, "items": [{"title": "FDA cảnh báo thuốc Z", "why": "", "url": "https://doi.org/10.1000/rut.1"}]}
    bc = _xu_ly(goc, d, lambda dd: {"trang_thai": B.RB_DA_RUT, "ly_do": "updated-by retraction"})
    assert bc["tin"][0]["co_doi_thuc_hanh"] and bc["ghi_ngoai_quet"] == [] and bc["ghi_doi_thuc_hanh"] == []
    assert any("ĐÃ RÚT" in c for c in bc["can_chu_y"])


def test_chi_dinh_danh_da_xac_minh_vao_hang_ngoai_quet_dung_khoa(tmp_path):
    goc = _goc(tmp_path)
    d = {**BAN_TIN, "items": [{"title": "Hướng dẫn mới về statin", "why": "", "url": "https://doi.org/10.1000/abc.9"},
                              {"title": "Khuyến cáo mới PCSK9", "why": "", "url": "https://pubmed.ncbi.nlm.nih.gov/40000001/"}]}

    def kiem(dd):
        if dd.get("doi"):
            return {"trang_thai": B.RB_KHONG_PHAT_HIEN, "xac_minh_duoc": True, "doi": "10.1000/abc.9", "pmid": "",
                    "tieu_de_dang_ky": "Statin guideline 2026", "tap_chi": "J", "study_type": "guideline", "ly_do": "khớp", "co": []}
        return {"trang_thai": B.RB_CHUA_KET_LUAN, "ly_do": "PubMed lỗi"}            # không xác minh được ⇒ hàng tìm nguồn gốc
    bc = _xu_ly(goc, d, kiem)
    assert len(bc["ghi_ngoai_quet"]) == 1 and len(bc["ghi_doi_thuc_hanh"]) == 1
    # DOI đọc được từ url nhưng KHÔNG xác minh được ⇒ hàng tìm nguồn gốc, không bao giờ hàng ngoài quét
    d2 = {**BAN_TIN, "items": [{"title": "Khuyến cáo mới", "why": "", "url": "https://doi.org/10.1000/khong.khop"}]}
    bc2 = _xu_ly(goc, d2, lambda dd: {"trang_thai": B.RB_CHUA_KET_LUAN, "ly_do": "tiêu đề không khớp"})
    assert bc2["ghi_ngoai_quet"] == [] and len(bc2["ghi_doi_thuc_hanh"]) == 1
    dong = bc["ghi_ngoai_quet"][0]
    khoa_lan_tai_khoan = {"pmid", "doi", "title", "journal", "pubtype", "chu_de", "nguon_phat_hien", "lien_quan", "trang_thai",
                          "ghi_luc", "xac_minh", "rut_bai"}
    assert khoa_lan_tai_khoan <= set(dong) and dong["trang_thai"] == "CANDIDATE" and dong["doi"] == "10.1000/abc.9"
    assert dong["chu_de"] == "Rối loạn lipid máu / statin"
    # đã có DOI này trong hàng ngoài quét ⇒ không nối lại
    B.duong_dan(goc)["ngoai_quet"].write_text(json.dumps({"doi": "10.1000/ABC.9", "trang_thai": "CANDIDATE"}) + "\n",
                                               encoding="utf-8")
    assert _xu_ly(goc, d, kiem)["ghi_ngoai_quet"] == []


def test_mien_cam_khong_bao_gio_tai(tmp_path):
    goc = _goc(tmp_path)
    tai = _Tai()
    d = {**BAN_TIN, "items": [{"title": "Cảnh báo mới", "why": "", "url": "https://www.dynamed.com/alerts/1"},
                              {"title": "Tin y khoa", "why": "", "url": "https://www.uptodate.com/x"},
                              {"title": "Tin báo", "why": "", "url": "https://vnexpress.net/tin"}]}
    bc = _xu_ly(goc, d, lambda dd: {"trang_thai": B.RB_CHUA_KET_LUAN}, tai=tai)
    assert tai.goi == ["https://vnexpress.net/tin"]
    assert [m["nguon"]["mien_cam"] for m in bc["tin"]] == [True, True, False]


def test_khong_bao_gio_ghi_chua_bi_rut(tmp_path):
    goc = _goc(tmp_path)
    vb = json.dumps(_xu_ly(goc, BAN_TIN, lambda dd: {"trang_thai": B.RB_KHONG_PHAT_HIEN, "xac_minh_duoc": True,
                                                       "doi": dd.get("doi", ""), "ly_do": "khớp", "co": []}),
                    ensure_ascii=False)
    for cam in ("chưa bị rút", "chua bi rut", "not retracted", "chưa rút"):
        assert cam not in vb.lower()
    assert all("chưa bị rút" not in v for v in B.NHAN_RB.values())
    assert set(B.NHAN_RB) == {B.RB_DA_RUT, B.RB_THONG_BAO, B.RB_KHONG_PHAT_HIEN, B.RB_CHUA_KET_LUAN, B.RB_KHONG_DINH_DANH,
                              B.RB_NGOAI_TUYEN}


def test_dinh_danh_tu_url_va_the_meta():
    assert B.dinh_danh_tu_url("https://doi.org/10.1056/NEJMoa2032183") == {"doi": "10.1056/nejmoa2032183"}
    assert B.dinh_danh_tu_url("https://pubmed.ncbi.nlm.nih.gov/33567185/") == {"pmid": "33567185"}
    assert B.dinh_danh_tu_url("https://www.fda.gov/news/x") == {}
    mot = '<meta name="citation_doi" content="10.1000/xyz.1"><meta name="citation_pmid" content="41000001">'
    assert B.dinh_danh_tu_trang(mot) == {"doi": "10.1000/xyz.1", "pmid": "41000001"}
    hai = '<meta name="citation_doi" content="10.1000/a"><meta name="dc.identifier" content="doi:10.1000/b">'
    assert B.dinh_danh_tu_trang(hai) == {}                                  # hai DOI khác nhau ⇒ không đoán


def test_dinh_danh_tu_trang_khi_online(tmp_path):
    goc = _goc(tmp_path)
    url = "https://www.nejm.org/doi/full/abc"
    tai = _Tai({url: '<meta name="citation_doi" content="10.1056/xyz">'})
    thay: list[dict] = []
    bc = _xu_ly(goc, {**BAN_TIN, "items": [{"title": "t", "why": "", "url": url}]},
                lambda dd: thay.append(dd) or {"trang_thai": B.RB_CHUA_KET_LUAN}, tai=tai)
    assert bc["tin"][0]["nguon"]["dinh_danh_tu"] == "meta_trang" and thay[0]["doi"] == "10.1056/xyz"


# ── cờ sàng + liên kết ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_co_sang_doi_thuc_hanh():
    assert B.co_doi_thuc_hanh({"title": "Tin bất kỳ", "why": ""}, "co_quan_quan_ly") == ["nguồn cơ quan quản lý"]
    assert B.co_doi_thuc_hanh({"title": "Bộ Y tế ban hành hướng dẫn mới", "why": ""}, "bao_chi")
    assert B.co_doi_thuc_hanh({"title": "Thu hồi lô thuốc", "why": ""}, "bao_chi")
    assert B.co_doi_thuc_hanh({"title": "Nghiên cứu về giấc ngủ", "why": "Đọc thêm"}, "khac") == []


def test_lien_ket_mo_viet_tat_va_khong_khop_gia(tmp_path):
    goc = _goc(tmp_path)
    dich = B.nap_dich_lien_ket(B.duong_dan(goc))
    assert dich["anh_chup"]["vong_khoang_trong"]["con_mo"] == 2 and dich["anh_chup"]["watchlist_sha8"]
    lk = B.goi_y_lien_ket({"title": "Orforglipron uống cho ĐTĐ típ 2", "why": ""}, dich)
    assert [c["topic"] for c in lk["chu_de_watchlist"]] == ["Đái tháo đường type 2 — điều trị"]   # chủ đề tắt bị bỏ
    assert [k["khoa"] for k in lk["khoang_trong"]] == ["A.html|ITEM-01|PMID:1"]                   # mục đã đóng bị bỏ
    gia = B.goi_y_lien_ket({"title": "Vắc xin cúm", "why": "Cho người từ 50 tuổi trở lên"}, dich)
    assert gia["khoang_trong"] == [] and gia["chu_de_watchlist"] == []
    pcsk9 = B.goi_y_lien_ket({"title": "CHMP ủng hộ enlicitide (PCSK9 uống)", "why": ""}, dich)
    assert [c["topic"] for c in pcsk9["chu_de_watchlist"]] == ["Rối loạn lipid máu / statin"]


def test_ban_tin_cu_bat_canh_bao(tmp_path):
    goc = _goc(tmp_path)
    bc = _xu_ly(goc, BAN_TIN, lambda dd: {"trang_thai": B.RB_CHUA_KET_LUAN}, bay_gio=BAY_GIO + timedelta(days=2))
    assert bc["ban_tin_khong_moi"] and any("routine cloud" in c for c in bc["can_chu_y"])


# ── engine vắng · vault · gốc dữ liệu ────────────────────────────────────────────────────────────────────────────────────
def test_online_engine_vang_ma_3_khong_ghi(tmp_path, monkeypatch):
    goc = _goc(tmp_path)
    truoc = _moi_tep(goc)

    def _vang(_goc=None):
        raise FileNotFoundError("không thấy engine")
    monkeypatch.setattr(B, "tao_bo_kiem_engine", _vang)
    assert B.main(["--tep", str(_tep(tmp_path, BAN_TIN)), "--goc-du-lieu", str(goc), "--online", "--ghi"]) == 3
    assert _moi_tep(goc) == truoc


def test_lam_moi_vault_goi_phong_nen(tmp_path):
    thay: list[list[str]] = []
    kq = B.lam_moi_vault(tmp_path, chay=lambda lenh: thay.append(lenh) or 0)
    assert thay and thay[0][0] == sys.executable and "--phong-nen" in thay[0] and str(tmp_path) in thay[0]
    assert "phong-nen" in kq


def test_goc_du_lieu_chi_dinh(tmp_path):
    assert B.goc_du_lieu(str(tmp_path)) == tmp_path


# ── khuôn `practice` của routine hiện hành (21/12/2026: routine cũ dùng `why` đã tạm dừng) ──────────────────────────────────
BAN_TIN_PRACTICE = {**BAN_TIN, "items": [{"title": t["title"], "practice": t["why"], "url": t["url"]} for t in BAN_TIN["items"]]}


def test_khuon_practice_hop_le_va_loi_kieu():
    assert B.kiem_khuon(BAN_TIN_PRACTICE) == []
    assert B.kiem_khuon({**BAN_TIN, "items": [{"title": "t", "practice": "p", "why": "w", "url": "https://a.vn/x"}]}) == []
    loi = B.kiem_khuon({**BAN_TIN, "items": [{"title": "t", "practice": 3, "url": "https://a.vn/x"}]})
    assert any("`practice` không phải chuỗi" in x for x in loi) and any("thiếu" in x for x in loi)


def test_ghi_chu_practice_thang_why():
    assert B.ghi_chu({"practice": " Tiêm 1 lần/tuần ", "why": "cũ"}) == "Tiêm 1 lần/tuần"
    assert B.ghi_chu({"practice": "  ", "why": "cũ"}) == "cũ"
    assert B.ghi_chu({"why": "cũ"}) == "cũ"
    assert B.ghi_chu({}) == ""


def test_khuon_practice_ghi_ung_vien_hang_cho_va_co(tmp_path):
    goc = _goc(tmp_path)
    assert B.main(["--tep", str(_tep(tmp_path, BAN_TIN_PRACTICE)), "--goc-du-lieu", str(goc), "--ghi"]) in (0, 1)
    dd = B.duong_dan(goc)
    uv = _dong(dd["ung_vien"])
    assert len(uv) == 5 and {d["why"] for d in uv} == {t["why"] for t in BAN_TIN["items"]}   # schema giữ khoá `why`
    assert all(B.ROUTINE in d["nguon_phat_hien"] for d in uv)
    assert len(_dong(dd["doi_thuc_hanh"])) == 3
    assert B.co_doi_thuc_hanh({"title": "Tin bất kỳ", "practice": "Bộ Y tế ban hành hướng dẫn mới"}, "bao_chi")
