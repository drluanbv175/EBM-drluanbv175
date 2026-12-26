"""Các làn phụ của bộ quét phải hỏi nguồn tiếng Anh bằng câu TIẾNG ANH (26/12/2026).

Trước đó Scopus, CORE, bản tiền in và ClinicalTrials nhận TÊN chủ đề tiếng Việt. Lượt W52: 2/145 chủ đề có thử nghiệm,
36/145 bị ClinicalTrials trả HTTP 400. Báo cáo ghi như «không có gì mới» trong khi chưa hề tìm được.
"""
from __future__ import annotations

import json
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools"))
import surveillance_scan as S  # noqa: E402

CAC_LAN = ("search_scopus_lane", "search_core_lane", "search_preprint_lane", "search_trials_lane")
LAN_PREPRINT_GOC = S.search_preprint_lane
LAN_THU_NGHIEM_GOC = S.search_trials_lane


@pytest.fixture()
def goi(monkeypatch):
    """Ghi lại (tên làn, câu tìm, số ngày, trần) mỗi lần `run_scan` gọi một làn phụ."""
    so: list[tuple] = []
    for ten in CAC_LAN:
        monkeypatch.setattr(S, ten, lambda cau, ngay, tran, *, _t=ten, **k: so.append((_t, cau, ngay, tran)) or [])
    monkeypatch.setattr(S, "gan_do_tin_cay", lambda c: list(c))
    monkeypatch.setattr(S, "_pmid_da_co_trong_kho", lambda: set())
    return so


def _quet(row: dict, tran: int = 6) -> dict:
    return S.run_scan([row], days=90, max_results=tran, search_fn=lambda *a, **k: [], summarize_fn=lambda ids: [],
                      tran_leo_thang_du_phong=0)["topics"][0]


def test_bon_lan_nhan_cau_tieng_anh_khong_nhan_ten_tieng_viet(goi):
    kq = _quet({"topic": "Đái tháo đường type 2 — điều trị", "query": "type 2 diabetes[tiab]",
                "truy_van_du_phong": "type 2 diabetes glucose-lowering treatment"})
    assert {g[0] for g in goi} == set(CAC_LAN)
    for ten, cau, ngay, _ in goi:
        assert cau.isascii() and "type 2 diabetes" in cau, (ten, cau)
        assert ngay == 90
    assert kq["truy_van_lan_phu"] == "type 2 diabetes glucose-lowering treatment"
    assert kq["lan_phu_loi"] == []


def test_khong_co_cau_tieng_anh_thi_khong_goi_lan_nao_va_noi_ro_chua_tim(goi):
    kq = _quet({"topic": "Cochrane — tổng quan hệ thống mới", "query": '"Cochrane Database Syst Rev"[ta]'})
    assert goi == []
    assert "làn phụ CHƯA TÌM" in kq["error"]
    assert kq["truy_van_lan_phu"] == ""
    assert kq["lan_phu_loi"] == []   # không phải làn hỏng: chủ đề theo dõi một TỔ CHỨC, không theo bệnh


def test_cau_tim_phu_khai_trong_tep_watchlist_toi_duoc_cac_lan(goi, tmp_path):
    """Đi qua `load_watchlist` thật: hàm này dựng lại từng mục, khoá không chép là mất (147 chủ đề đã khai mà không dùng)."""
    tep = tmp_path / "watchlist.json"
    tep.write_text(json.dumps({"topics": [{
        "topic": "Đo chức năng hô hấp", "query": "spirometry interpretation", "truy_van_du_phong": "lung function",
        "truy_van_lan_phu": 'spirometry OR "exhaled nitric oxide"'}]}), encoding="utf-8")
    [muc] = S.load_watchlist(tep)
    assert muc["truy_van_du_phong"] == "lung function"
    kq = _quet(muc)
    assert kq["truy_van_lan_phu"] == 'spirometry OR "exhaled nitric oxide"'
    assert goi and all("spirometry" in cau and "nitric oxide" in cau for _, cau, _, _ in goi)


@pytest.mark.parametrize(("row", "mong"), [
    ({"truy_van_lan_phu": "a", "truy_van_du_phong": "b", "query": "c", "topic": "d"}, "a"),
    ({"truy_van_du_phong": "b", "query": "c", "topic": "d"}, "b"),
    ({"truy_van_du_phong": "  ", "query": "c", "topic": "d"}, "c"),
    ({"query": "sepsis[ti] AND adult", "topic": "BPH / LUTS"}, "BPH / LUTS"),
    ({"query": "sepsis[Title/Abstract]", "topic": "Nhiễm khuẩn huyết"}, ""),
    ({"truy_van_du_phong": "hen phế quản", "query": "asthma"}, "asthma"),
    ({}, ""),
])
def test_thu_tu_chon_cau(row, mong):
    assert S.truy_van_lan_phu(row) == mong


@pytest.mark.parametrize(("cau", "mong"), [
    ("osteoarthritis management guidelines", "osteoarthritis"),
    ("treatment of depression in patients with heart failure", "depression heart failure"),
    ("primary aldosteronism treatment", "primary aldosteronism"),             # không bỏ chữ «primary» lẻ
    ("primary care eye red eye", "eye red eye"),
    ("heart failure guideline-directed medical therapy", "heart failure guideline-directed medical"),
    ("treatment guidelines", "treatment guidelines"),                         # bỏ hết ⇒ giữ câu gốc
    ('migraine OR "tension-type headache" treatment guideline', 'migraine OR "tension-type headache"'),
    ('"clinical practice guidelines" OR asthma', '"clinical practice guidelines" OR asthma'),
    ("(gastroparesis OR achalasia) management", "(gastroparesis OR achalasia)"),
    ("gout OR treatment", "gout OR treatment"),                               # bỏ xong cụt toán tử ⇒ giữ câu gốc
    ("(treatment OR gout) flare", "(treatment OR gout) flare"),
    ("a b c d e f g h i j", "a b c d e f g h"),
])
def test_got_tu_chung(cau, mong):
    assert S.got_tu_chung(cau) == mong


def _tham_so(url: str) -> dict[str, str]:
    return {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(url).query).items()}


def test_clinicaltrials_nhan_cau_da_bo_tu_chung():
    url: list[str] = []
    LAN_THU_NGHIEM_GOC("osteoarthritis management guidelines", 90, 3,
                       fetch_json=lambda u: url.append(u) or {"studies": []})
    assert _tham_so(url[0])["query.cond"] == "osteoarthritis"


def test_ban_tien_in_tim_trong_tieu_de_tom_tat_va_loc_thiet_ke():
    url: list[str] = []
    LAN_PREPRINT_GOC("osteoarthritis management guidelines", 90, 3,
                     fetch_json=lambda u: url.append(u) or {"resultList": {"result": []}})
    cau = _tham_so(url[0])["query"]
    assert cau.startswith("TITLE_ABS:(osteoarthritis) AND (TITLE:randomized OR ")
    assert 'TITLE:"systematic review"' in cau and "TITLE:guideline " in cau and "SRC:PPR" in cau


def test_ban_tien_in_nhieu_phien_ban_chi_trinh_mot():
    bai = [{"title": "A trial of X.", "doi": "10.1/v2", "firstPublicationDate": "2026-12-20"},
           {"title": "A Trial of  X", "doi": "10.1/v1", "firstPublicationDate": "2026-12-01"},
           {"title": "", "doi": "10.1/k1"}, {"title": "", "doi": "10.1/k2"}]
    ra = LAN_PREPRINT_GOC("x", 90, 6, fetch_json=lambda u: {"resultList": {"result": bai}}, fetch_crossref=lambda u: {})
    assert [c.url.rsplit("/", 1)[1] for c in ra] == ["v2", "k1", "k2"]   # bài thiếu tiêu đề không gộp vào nhau


@pytest.mark.parametrize(("tran", "moi_lan"), [(1, 3), (6, 3), (20, 10)])
def test_tran_moi_lan_di_theo_tran_chu_de(goi, tran, moi_lan):
    _quet({"topic": "BPH / LUTS", "query": "benign prostatic hyperplasia"}, tran)
    assert {g[3] for g in goi} == {moi_lan}


def test_mot_lan_hong_khong_keo_lan_khac(goi, monkeypatch):
    def hong(*a, **k):
        raise RuntimeError("x")
    monkeypatch.setattr(S, "search_trials_lane", hong)
    kq = _quet({"topic": "BPH / LUTS", "query": "benign prostatic hyperplasia"})
    assert kq["lan_phu_loi"] == ["clinicaltrials"] and kq["status"] == "PASS"
    assert {g[0] for g in goi} == set(CAC_LAN) - {"search_trials_lane"}


def _thu_nghiem(nct: str, ngay: str, *, kq: str = "", pha: str = "", loai: str = "INTERVENTIONAL") -> dict:
    tt = {"overallStatus": "COMPLETED", "lastUpdatePostDateStruct": {"date": ngay}}
    if kq:
        tt["resultsFirstPostDateStruct"] = {"date": kq}
    return {"hasResults": bool(kq), "protocolSection": {
        "identificationModule": {"nctId": nct, "briefTitle": "x"}, "statusModule": tt,
        "designModule": {"studyType": loai, "phases": [pha] if pha else []}}}


def test_thu_nghiem_co_ket_qua_vua_dang_dung_truoc_ban_sua_hanh_chinh():
    """Mốc cập nhật mới nhất thường là sửa hành chính: không được lấn chỗ kết quả vừa đăng hay pha 3/4."""
    nay = "2999-01-0"   # luôn nằm trong cửa sổ
    ds = [_thu_nghiem("QUAN_SAT", nay + "9", loai="OBSERVATIONAL"), _thu_nghiem("CAN_THIEP_2", nay + "8"),
          _thu_nghiem("KQ_CU", nay + "7", kq="2001-01-01"), _thu_nghiem("PHA3", nay + "6", pha="PHASE3"),
          _thu_nghiem("KQ_MOI", nay + "5", kq=nay + "5"), _thu_nghiem("CU", "2001-01-01", kq=nay + "5", pha="PHASE3")]
    ra = LAN_THU_NGHIEM_GOC("x", 90, 6, fetch_json=lambda u: {"studies": ds})
    assert [c.url.rsplit("/", 1)[1] for c in ra] == ["KQ_MOI", "PHA3", "CAN_THIEP_2", "KQ_CU", "QUAN_SAT"]
    assert "ĐÃ ĐĂNG KẾT QUẢ 2999-01-05" in ra[0].title and "pha 3/4" in ra[1].title
    assert "ĐÃ ĐĂNG KẾT QUẢ]" in ra[3].title                  # kết quả đăng từ trước: không gắn ngày như tin mới
    assert len(LAN_THU_NGHIEM_GOC("x", 90, 2, fetch_json=lambda u: {"studies": ds})) == 2


def test_ban_tien_in_da_rut_lai_khong_trinh():
    bai = [{"title": "WITHDRAWN: A trial of X", "doi": "10.1/r"}, {"title": "A trial of withdrawn drugs", "doi": "10.1/g"}]
    ra = LAN_PREPRINT_GOC("x", 90, 6, fetch_json=lambda u: {"resultList": {"result": bai}}, fetch_crossref=lambda u: {})
    assert [c.url.rsplit("/", 1)[1] for c in ra] == ["g"]


@pytest.mark.parametrize(("ngay_truoc", "mong"), [(None, 90), (7, 14), (40, 43), (200, 90)])
def test_luot_tuan_lan_phu_nhin_tu_lan_quet_truoc(goi, ngay_truoc, mong):
    """Con trỏ 7 ngày trước ⇒ 14 ngày (chồng một tuần), nghỉ 40 ngày ⇒ 43, không bao giờ quá `--days`."""
    con_tro = {} if ngay_truoc is None else {
        "BPH / LUTS": (datetime.now(timezone.utc).date() - timedelta(days=ngay_truoc)).isoformat()}
    S.run_scan([{"topic": "BPH / LUTS", "query": "benign prostatic hyperplasia"}], days=90, max_results=6, cursor=con_tro,
               search_fn=lambda *a, **k: [], summarize_fn=lambda ids: [], tran_leo_thang_du_phong=0)
    assert {g[2] for g in goi} == {mong}


def test_cua_so_lan_phu_khong_vuot_days():
    hom_qua = (datetime.now(timezone.utc).date() - timedelta(days=1)).strftime("%Y/%m/%d")
    assert S.cua_so_lan_phu(7, hom_qua) == 7        # bác sĩ xin 7 ngày thì không tự nới thành 14
    assert S.cua_so_lan_phu(90, "2001/01/01") == 90
