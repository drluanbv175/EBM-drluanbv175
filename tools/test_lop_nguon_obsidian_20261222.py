"""Lớp «NGUỒN» của vault Obsidian (22/12/2026): trích dẫn chuẩn từ PubMed · bản mới hơn · đính chính · thẩm định · một bài một hồ sơ.

Bốn mô-đun: `trich_dan_nguon.py` (kho), `ban_ke_nhiem.py` (sổ ấn bản), `obsidian_nguon.py` (trình bày), phần nối trong
`xuat_obsidian.py`; cộng dây tự chạy (`xuat_goi_cap_nhat.py`, `tu_de_xuat_viec.py`) và ba công cụ đối chiếu ngoài vault. Dữ liệu giả,
KHÔNG mạng, không đụng dữ liệu thật.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_lop_nguon_obsidian_20261222.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import sys
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_lop_nguon_t", "xuat_obsidian.py")
NG, VD = X.NG, X.VD
T, B = NG.TDN, NG.BKN
HOM_NAY = dt.date(2026, 12, 22)
BAY_GIO = dt.datetime(2026, 12, 22, 12, 0, 0)


@pytest.fixture(autouse=True)
def _khong_mang_khong_khoa_that(tmp_path, monkeypatch):
    def cam(*a, **k):
        raise AssertionError("test không được gọi mạng")
    monkeypatch.setattr(T.urllib.request, "urlopen", cam)
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())


# ───────────────────────────── ① kho trích dẫn ─────────────────────────────
def _tg(n: int) -> str:
    return "".join("<Author><LastName>Ho%d</LastName><Initials>A</Initials></Author>" % i for i in range(1, n + 1))


XML = ("""<?xml version="1.0"?><PubmedArticleSet>
<PubmedArticle><MedlineCitation><PMID>10000001</PMID><Article>
 <Journal><JournalIssue><Volume>370</Volume><Issue>15</Issue><PubDate><Year>2014</Year></PubDate></JournalIssue><ISOAbbreviation>N. Engl. J. Med.</ISOAbbreviation></Journal>
 <ArticleTitle>Drug <i>X</i> for heart failure.</ArticleTitle><Pagination><MedlinePgn>1383-92</MedlinePgn></Pagination>
 <AuthorList>""" + _tg(8) + """</AuthorList>
 <PublicationTypeList><PublicationType>Journal Article</PublicationType><PublicationType>Randomized Controlled Trial</PublicationType><PublicationType>Clinical Trial, Phase III</PublicationType><PublicationType>Clinical Trial</PublicationType></PublicationTypeList>
</Article><MedlineJournalInfo><MedlineTA>N Engl J Med</MedlineTA></MedlineJournalInfo>
<CommentsCorrectionsList>
 <CommentsCorrections RefType="ErratumIn"><RefSource>N Engl J Med. 2015;1:2</RefSource><PMID>10000009</PMID></CommentsCorrections>
 <CommentsCorrections RefType="CommentIn"><RefSource>Bỏ qua</RefSource><PMID>1</PMID></CommentsCorrections>
 <CommentsCorrections RefType="UpdateIn"><RefSource>Cochrane 2025. doi: 10.1002/14651858.CD1.pub9.</RefSource><PMID>10000008</PMID></CommentsCorrections>
</CommentsCorrectionsList></MedlineCitation>
<PubmedData><PublicationStatus>ppublish</PublicationStatus><ArticleIdList><ArticleId IdType="doi">10.1056/NEJMoa1</ArticleId></ArticleIdList>
<ReferenceList><Reference><ArticleIdList><ArticleId IdType="doi">10.9/tai-lieu-tham-khao</ArticleId></ArticleIdList></Reference></ReferenceList></PubmedData></PubmedArticle>
<PubmedArticle><MedlineCitation><PMID>10000002</PMID><Article>
 <Journal><JournalIssue><PubDate><MedlineDate>2026 Nov-Dec</MedlineDate></PubDate></JournalIssue></Journal><ArticleTitle>Guideline Y</ArticleTitle>
 <AuthorList><Author><CollectiveName>Writing Committee Members</CollectiveName></Author><Author><LastName>Vrints</LastName><Initials>C</Initials></Author>
 <Author><CollectiveName>Society Z. Electronic address: abc@example.org</CollectiveName></Author></AuthorList></Article>
 <MedlineJournalInfo><MedlineTA>Eur Heart J</MedlineTA></MedlineJournalInfo></MedlineCitation>
<PubmedData><PublicationStatus>aheadofprint</PublicationStatus><ArticleIdList/><ReferenceList><Reference><ArticleIdList><ArticleId IdType="doi">10.9/cua-bai-khac</ArticleId></ArticleIdList></Reference></ReferenceList></PubmedData></PubmedArticle>
<PubmedBookArticle><BookDocument><PMID>10000003</PMID><Book><Publisher><PublisherName>World Health Organization</PublisherName><PublisherLocation>Geneva</PublisherLocation></Publisher>
 <BookTitle>WHO guideline W</BookTitle><PubDate><Year>2023</Year></PubDate></Book></BookDocument></PubmedBookArticle>
</PubmedArticleSet>""").encode("utf-8")


def test_doc_xml_pubmed_ra_trich_dan_nlm_du_truong():
    k = T.phan_tich_xml(XML)
    assert set(k) == {"10000001", "10000002", "10000003"}
    assert T.vancouver(k["10000001"], "10000001") == (
        "Ho1 A, Ho2 A, Ho3 A, Ho4 A, Ho5 A, Ho6 A, et al. Drug X for heart failure. N Engl J Med. 2014;370(15):1383-92. "
        "doi: 10.1056/NEJMoa1. PMID: 10000001."), "sáu tác giả rồi «et al.», tên tạp chí viết tắt của NLM"
    assert T.vancouver(k["10000003"], "10000003") == "WHO guideline W. Geneva: World Health Organization; 2023. PMID: 10000003."
    assert T.loai_vi(k["10000001"]) == ["Thử nghiệm ngẫu nhiên có đối chứng", "Pha III"], "kiểu rộng nhường kiểu hẹp; «Journal Article» bỏ"


def test_doi_chi_lay_cua_chinh_bai_khong_lay_cua_tai_lieu_tham_khao():
    k = T.phan_tich_xml(XML)
    assert k["10000001"]["doi"] == "10.1056/NEJMoa1" and k["10000002"]["doi"] == "", "DOI trong ReferenceList là của bài khác"


def test_ten_tac_gia_tap_the_khong_mang_dia_chi_thu_va_ten_ngan_bo_ban_soan():
    b = T.phan_tich_xml(XML)["10000002"]
    td = T.vancouver(b, "10000002")
    assert "@" not in td and "Electronic address" not in td and "Society Z" in td
    assert "[Epub ahead of print]." in td and "2026" in td, "ngày kiểu MedlineDate vẫn đọc được năm"
    assert T.ngan(b) == "Vrints C và cs., 2026", "«Writing Committee Members» không phân biệt được hướng dẫn nào"
    # kho CŨ có thể đã lưu tên chưa làm sạch ⇒ lọc cả lúc đọc
    assert "@" not in T.vancouver({"ten": "A", "tg": ["Hội Q. Electronic address: q@example.org"], "so_tg": 1, "nam": "2026"})


def test_thieu_truong_thi_bo_truong_khong_doan():
    assert T.vancouver({"ten": "Chỉ có tên?", "tg": [], "so_tg": 0}) == "Chỉ có tên?"
    assert T.vancouver(None) == "" and T.vancouver({"ten": ""}) == "" and T.ngan({"tg": ["A B"], "nam": ""}) == ""


def test_thong_bao_bien_tap_chi_nhan_quan_he_da_khai():
    tb = T.thong_bao(T.phan_tich_xml(XML)["10000001"])
    assert set(tb) == {"sua", "moi"} and tb["sua"][0]["pmid"] == "10000009"
    assert T.thong_bao({"bt": [["RetractionIn", "X", "5"], ["Lạ", "Y", "6"]]}) == {
        "rut": [{"cau": "PubMed ghi nhận thông báo RÚT bài này", "nguon": "X", "pmid": "5"}]}


def test_kho_hong_la_khong_do_duoc_khong_phai_kho_rong(tmp_path):
    assert T.doc_kho(tmp_path) is None
    (tmp_path / "state").mkdir()
    (tmp_path / "state" / T.TEN_TEP).write_text('{"schema": "khac/1", "bai": {}}', encoding="utf-8")
    assert T.doc_kho(tmp_path) is None
    T.ghi_kho({}, tmp_path)
    assert T.doc_kho(tmp_path) == {}, "kho đúng khuôn mà rỗng là đo được"


def test_bo_sung_chi_tai_bai_thieu_hoac_qua_han_loi_mang_khong_cham_kho(tmp_path):
    T.ghi_kho({"1": {"ten": "cũ", "luc": "2026-12-01"}, "2": {"ten": "quá hạn", "luc": "2026-09-01"}}, tmp_path)
    truoc = T.duong_kho(tmp_path).read_bytes()

    def hong(nhom):
        raise OSError("mất mạng")
    kq = T.bo_sung(["1", "2", "10000001"], tmp_path, HOM_NAY, tai_nhom=hong)
    assert kq["can"] == 2 and kq["them"] == 0 and kq["loi"] and T.duong_kho(tmp_path).read_bytes() == truoc
    hong_dia = tmp_path / "kho-hong"
    (hong_dia / "state").mkdir(parents=True)
    T.duong_kho(hong_dia).write_text("{hỏng", encoding="utf-8")
    T.bo_sung(["1"], hong_dia, HOM_NAY, tai_nhom=hong)
    assert T.doc_kho(hong_dia) is None, "kho hỏng + mất mạng: ghi kho RỖNG sẽ biến «không đo được» thành «0 trích dẫn»"
    hoi = []
    kq = T.bo_sung(["1", "2", "10000001", "rác"], tmp_path, HOM_NAY, tai_nhom=lambda n: hoi.append(n) or XML)
    assert hoi == [["10000001", "2"]] and kq["them"] == 1, "chỉ nhận đúng PMID đã hỏi, bài khác trong XML không lẻn vào kho"
    kho = T.doc_kho(tmp_path)
    assert set(kho) == {"1", "2", "10000001"} and kho["2"]["ten"] == "quá hạn" and kho["10000001"]["luc"] == "2026-12-22"


def test_mot_nhom_loi_khong_lam_mat_nhom_khac(monkeypatch):
    monkeypatch.setattr(T, "CO_NHOM", 1)

    def tai_nhom(n):
        if n == ["5"]:
            raise OSError("x")
        return XML
    ra, loi = T.tai(["10000001", "5"], HOM_NAY, tai_nhom)
    assert set(ra) == {"10000001"} and len(loi) == 1


# ───────────────────────────── ② bản kế nhiệm ─────────────────────────────
SO = {"schema": B.SCHEMA, "bo": [
    {"ten": "Bộ Q", "nam_dau": 2025, "thang_ra": 12, "truy_van": "q{nam}", "mau_ten": "(?P<phan>.+?): Q-{nam}", "an_ban": [
        {"nam": 2025, "phan": [{"ma": "9", "ten": "Thuốc", "pmid": "901", "doi": "10.1/Q25-9"}, {"ma": "3", "ten": "Bỏ", "pmid": "903"}]},
        {"nam": 2027, "phan": [{"ma": "9", "ten": "Thuốc", "pmid": "921", "doi": "10.1/q27-9", "trich_dan": "Q. 2027."}]},
        {"nam": 2026, "phan": [{"ma": "9", "ten": "Thuốc", "pmid": "911", "doi": "10.1/q26-9"}, {"ma": "3", "ten": "Bỏ", "pmid": "913"}]}]},
    {"ten": "GOLD thử", "nam_dau": 2026, "thang_ra": 11, "mau_nguon": r"(?i)\bGOLD\s+(?:Report\s+)?{nam}\b", "an_ban": [
        {"nam": 2026, "phan": [{"ma": "b", "ten": "COPD", "pmid": "", "doi": "", "url": "https://a.org/2026"}]},
        {"nam": 2027, "phan": [{"ma": "b", "ten": "COPD", "pmid": "", "doi": "", "url": "https://a.org/2027"}]}]}]}


def test_bang_ke_nhiem_noi_dung_phan_voi_phan_va_luon_toi_ban_moi_nhat():
    bang = B.lap_bang(SO)
    assert bang["pmid:901"]["moi"]["pmid"] == "921" and bang["pmid:911"]["moi"]["pmid"] == "921", "2025 → 2027, không dừng ở 2026"
    assert bang["pmid:903"]["moi"]["pmid"] == "913", "phần 3 không còn ở 2027 ⇒ bản mới nhất CÓ phần đó"
    assert "pmid:913" not in bang and "pmid:921" not in bang, "bản mới nhất không có kế nhiệm"
    assert B.tra(bang, None, "", "https://doi.org/10.1/q25-9")[0]["pmid"] == "921", "DOI không phân biệt hoa thường, có/không tiền tố"
    assert B.tra(bang, None, "921", "") == [], "không có cặp ⇒ rỗng, không nói «còn hiện hành»"


def test_bo_khong_co_tren_pubmed_nhan_ra_theo_chu_nguon_da_nhac_ban_moi_thi_thoi():
    bang = B.lap_bang(SO)
    assert B.tra(bang, None, "", "", "GOLD 2026 — COPD")[0]["url"] == "https://a.org/2027"
    assert B.tra(bang, None, "", "", "GOLD 2026, đã đối chiếu GOLD 2027") == [] and B.tra(bang, None, "", "", "Goldberg 2026") == []


def test_quan_he_updatein_cua_pubmed_cho_ban_cap_nhat_va_lay_doi():
    kho = T.phan_tich_xml(XML)
    (m,) = B.tra({}, kho, "10000001", "")
    assert m["pmid"] == "10000008" and m["doi"] == "10.1002/14651858.CD1.pub9" and m["goc"] == "pubmed"


def test_den_ky_nhac_dung_thang_ra_va_phan_biet_may_tu_hoi_duoc():
    assert B.den_ky(SO, dt.date(2027, 11, 14)) == []
    assert B.den_ky(SO, dt.date(2027, 11, 15)) == [("GOLD thử", 2028, False)]
    assert B.den_ky(SO, dt.date(2027, 12, 15)) == [("Bộ Q", 2028, True), ("GOLD thử", 2028, False)]
    assert B.den_ky(None, HOM_NAY) == [] and B.den_ky(B.doc_so(), HOM_NAY) == [], "sổ thật hôm nay đủ ấn bản 2027"


def test_so_that_du_khuon_va_moi_phan_noi_dung_ma():
    so = B.doc_so()
    assert so is not None and {b["ten"] for b in so["bo"]} >= {"ADA Standards of Care in Diabetes", "GOLD Report"}
    for b in so["bo"]:
        assert 1 <= b["thang_ra"] <= 12
        for a in b["an_ban"]:
            assert len({p["ma"] for p in a["phan"]}) == len(a["phan"]), "mã phần trùng trong một ấn bản"
            assert all(p.get("pmid") or p.get("doi") or p.get("url") for p in a["phan"])
    bang = B.lap_bang(so)
    assert all(v["cu"]["ma"] == v["moi"]["ma"] for v in bang.values())
    assert B.tra(bang, None, "41358894", "")[0]["nhan"].startswith("ADA Standards of Care in Diabetes 2027 — ")


def test_cap_nhat_so_hoi_an_ban_ke_tiep_khong_dung_so_goc():
    def hoi(duong, **k):
        if duong.startswith("esearch"):
            return {"esearchresult": {"idlist": ["931"] if k["term"] == "q2028" else []}}
        return {"result": {"uids": ["931"], "931": {"title": "9. Thuốc: Q-2028.", "articleids": [{"idtype": "doi", "value": "10.1/q28"}],
                                                       "source": "Q", "volume": "1", "issue": "1", "pages": "2"}}}
    goc = json.dumps(SO, sort_keys=True)
    moi, dong = B.cap_nhat_so(SO, dt.date(2027, 12, 20), hoi)
    assert dong == ["Bộ Q 2028: 1 phần (PubMed)"] and moi["bo"][0]["an_ban"][-1]["phan"][0]["ma"] == "9"
    assert json.dumps(SO, sort_keys=True) == goc


def test_phieu_chi_dat_canh_khong_ket_luan_thay_bac_si():
    r = {"tep": "W.html", "slug": "W", "cau_hoi": "Câu | hỏi", "muc": 1, "id": "ITEM-01", "tieu_de": "Metformin", "pmid": "901", "doi": "",
         "nguon": "Bộ Q 2025", "decision": "apply", "grade": "high", "moi": B.tra(B.lap_bang(SO), None, "901", "")}
    p = B.phieu_md([r], HOM_NAY)
    assert "1 mục ở 1 dashboard" in p and "☐ giữ ☐ đổi ☐ bỏ" in p and "Cần bác sĩ kiểm chứng" in p and "Câu \\| hỏi" in p
    assert "không đổi quyết định hay mức chứng cứ" in p and "[PMID 921]" in p


# ───────────────────────────── ③ trình bày ─────────────────────────────
BAI = {"ten": "Drug X", "tg": ["Pitt B", "A C"], "so_tg": 9, "tc": "N Engl J Med", "nam": "2014", "tap": "370", "so": "15", "tr": "1383-92", "doi": "10.1/x"}


@pytest.mark.parametrize("ref,sau", [
    ("Pitt B, et al. Drug X. N Engl J Med. 2014;370(15):1383-92. PMID:10000001", []),
    ("Pitt B. 2015;370:1383.", []),                                     # năm đăng trước in lệch 1: không báo
    ("Smith J, et al. Drug X. 2010;371(15):1400.", ["tác giả đầu", "năm", "tập", "trang"]),
    ("Smith J. Bài khác. PMID:99999999", []),                            # chuỗi nói về bài khác
    ("Bộ Y tế. Hướng dẫn.", []), ("", []),
])
def test_lech_trich_dan_chi_bao_truong_ca_hai_ben_deu_co(ref, sau):
    assert NG.lech_trich_dan(ref, BAI, "10000001") == sau


def test_lech_trich_dan_so_bai_dien_tu_co_hay_khong_co_chu_e():
    b = {**BAI, "tg": ["Singhal S"], "nam": "2026", "tap": "2026"}
    for ghi, pubmed in (("e5113702", "5113702"), ("5113702", "e5113702"), ("E5113702", "e5113702")):
        assert NG.lech_trich_dan(f"Singhal S, et al. X. Pulm Med. 2026;2026(1):{ghi}.", {**b, "tr": pubmed}) == []
    assert NG.lech_trich_dan("Singhal S, et al. X. Sci Rep. 2026;2026(1):e47600.", {**b, "tr": "21681"}) == ["trang"]
    assert NG.lech_trich_dan("Singhal S, et al. X. Diabetes Care. 2026;2026(1):S195.", {**b, "tr": "195"}) == ["trang"]


def test_lech_trich_dan_ten_co_dau_va_bai_chua_co_tap():
    assert NG.lech_trich_dan("Løwe B. 2014;370:1383.", {**BAI, "tg": ["Lowe B"]}) == []
    assert NG.lech_trich_dan("Pitt B. X. 2001;1:2.", {**BAI, "tap": ""}) == []


def test_tham_dinh_noi_ro_may_de_xuat_va_nguong_xau():
    it = {"critical_appraisal": {"cong_cu": "AMSTAR-2", "ket_luan": "rất thấp", "nguoi_danh_gia": "Máy, chưa qua người kiểm", "ngay": "17/12/2026"}}
    t = NG.tham_dinh(it)
    assert t["xau"] and "Máy đề xuất ngày 17/12/2026, chưa qua người kiểm" in NG.chu_tham_dinh(t)
    assert "không phải mức chắc chắn của bằng chứng" in NG.chu_tham_dinh(t)
    assert NG.tham_dinh({}) is None and NG.tham_dinh({"critical_appraisal": {"cong_cu": "RoB 2"}}) is None and NG.chu_tham_dinh(None) == ""
    assert NG.tham_dinh({"critical_appraisal": {"cong_cu": "RoB 2", "ket_luan": "Nguy cơ thấp"}})["xau"] is False


def test_khung_rut_bai_bat_doi_xung():
    co = NG.khung_hub({"rut": [{"cau": "RÚT", "nguon": "N", "pmid": "5"}]}, [], "khong-thay", ("da-rut",))
    assert co[0].startswith("> [!danger]"), "PubMed ghi rút mà sổ chưa ghi ⇒ nêu ngay"
    assert NG.khung_hub({"rut": [{"cau": "RÚT", "nguon": "N", "pmid": "5"}]}, [], "da-rut", ("da-rut",)) == [], "sổ đã nêu ⇒ không lặp"
    assert NG.khung_hub({}, [], "", ()) == [], "không có thông báo ⇒ không nói gì (không phải «còn nguyên vẹn»)"


def test_trang_doc_lai_khong_do_duoc_thi_khong_in_so_0():
    khong = "\n".join(NG.trang_doc_lai([], False, {}, {}))
    assert "Chưa đo được" in khong and NG.dem_doc_lai(khong) == {}, "không đo được ≠ 0"
    r = {"vd": "Bệnh A", "neo": "Khuyến cáo ITEM-01", "ma": "ITEM-01", "tieu_de": "T", "dec": "apply", "grade": "high", "ho_so": "PMID 901",
         "moi": B.tra(B.lap_bang(SO), None, "901", ""), "sua": [{"nguon": "Err", "pmid": "7"}], "lech": [], "ref": "", "trich_dan": "", "tham_dinh": None}
    co = "\n".join(NG.trang_doc_lai([r, {**r, "ma": "ITEM-02", "dec": "consider"}], True, X.DEC, X.GRADE))
    assert NG.dem_doc_lai(co) == {"co_ban_moi": 2, "ap_dung": 1}
    assert "[[Bệnh A#Khuyến cáo ITEM-01\\|ITEM-01]]" in co and "1 (dựa trên 1 nguồn)" in co


def test_van_tay_khong_doi_theo_ngay_tai():
    a, b = NG.LopNguon(kho={"1": {**BAI, "luc": "2026-12-01"}}), NG.LopNguon(kho={"1": {**BAI, "luc": "2027-03-01"}})
    assert NG.van_tay(a) == NG.van_tay(b) != "" and NG.van_tay(NG.LopNguon(kho={"1": {**BAI, "nam": "2015"}})) != NG.van_tay(a)
    assert NG.van_tay(NG.LopNguon()) == "" and NG.van_tay(None) == ""


# ───────────────────────────── ④ vault dựng thật từ dữ liệu giả ─────────────────────────────
def _muc(id_, pmid="", doi="", dec="apply", **k):
    return {"id": id_, "title": "Mục %s" % id_, "source": "Nguồn", "org": "Hội", "dateVersion": "2026", "design": "RCT", "gradeLevel": "mod",
            "gradeSource": "GRADE", "decision": dec, "action": "Làm", "references": ["Tài liệu"], **({"pmid": pmid} if pmid else {}),
            **({"doi": doi} if doi else {}), **k}


def _dash(q, items, ngay="2026-11-01"):
    d = {"meta": {"question": q, "eyebrow": "Tim mạch", "pico": {"P": "p"}, "updated": ngay},
         "summary": {"conclusion": "KL", "doNow": ["A"], "dontDo": [], "redFlags": []}, "items": items}
    return "<html><script>const DATA = " + json.dumps(d, ensure_ascii=False) + ";</script></html>"


def _dung(tmp_path, dash, kho):
    goc, vault = tmp_path / "goc", tmp_path / "vault"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("", encoding="utf-8")
    for t, v in dash.items():
        (goc / "EBM-Dashboards" / t).write_text(v, encoding="utf-8")
    if kho is not None:
        T.ghi_kho(kho, goc)
    X.khoi_tao(vault)
    assert _chay(vault, goc) == 0
    return goc, vault


def _chay(vault, goc, **k):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    a.ap_dung, a.im = True, True
    for x, y in k.items():
        setattr(a, x, y)
    return X.chay(a, BAY_GIO, lambda d, g: {"ma": 0, "loi": [], "ly_do": ""})


KHO = {"10000001": {**BAI, "doi": "10.1000/x", "loai": ["Randomized Controlled Trial"], "bt": [["ErratumIn", "NEJM 2015", "10000009"]], "luc": "2026-12-22"},
       "41358894": {**BAI, "ten": "Glycemic goals 2026", "doi": "10.2337/dc26-s006", "tg": ["ADA Committee"], "so_tg": 1, "nam": "2026", "loai": [],
                    "bt": [], "luc": "2026-12-22"}}
HAI = {"WebDashboard_EBM_A_20261101.html": _dash("Bệnh A", [_muc("ITEM-01", "10000001"), _muc("ITEM-02", "41358894")]),
       "WebDashboard_EBM_B_20261101.html": _dash("Bệnh B", [_muc("ITEM-01", doi="10.1000/X", dec="consider")])}


def _anh(vault):
    return {str(p.relative_to(vault)): p.read_bytes() for p in vault.rglob("*") if p.is_file()}


def test_ho_so_nguon_co_ten_bai_trich_dan_va_mot_bai_mot_ho_so(tmp_path):
    goc, vault = _dung(tmp_path, HAI, KHO)
    bc = vault / X.THU_MUC_BANG_CHUNG
    assert {p.name for p in bc.glob("*.md")} == {"PMID 10000001.md", "PMID 41358894.md"}, "mục chỉ ghi DOI của cùng bài không tạo hồ sơ thứ hai"
    t = (bc / "PMID 10000001.md").read_text(encoding="utf-8")
    assert "\n# Drug X\n" in t and "**Trích dẫn:** Pitt B, A C, et al. Drug X. N Engl J Med. 2014;370(15):1383-92." in t
    assert "Đã có đính chính công bố (1)" in t and "lech_decision: true" in t, "hai vấn đề quyết định khác nhau trên cùng bài nay thấy được"
    assert 'tac_gia_nam: "Pitt B và cs., 2014"' in t and "co_dinh_chinh: true" in t and "co_ban_moi: false" in t
    ada = (bc / "PMID 41358894.md").read_text(encoding="utf-8")
    assert "Đã có bản mới hơn của tài liệu này" in ada and "2027" in ada and "co_ban_moi: true" in ada
    vd = (vault / VD.THU_MUC / "Bệnh A.md").read_text(encoding="utf-8")
    assert "**Cần đọc trước:**" in vd and "Pitt B, A C, et al. Drug X." in vd
    doc = (vault / X.DUONG_DOC_LAI).read_text(encoding="utf-8")
    assert "| 2. Nguồn đã có bản mới hơn | 1 (1 đang «Áp dụng ngay») |" in doc
    mf = X.doc_manifest(vault)
    assert mf["trich_dan"] == {"van_tay": NG.van_tay(NG.nap(goc)), "thieu": 0, "co": 2, "co_ban_moi": 1, "ap_dung": 1}
    assert mf["gop_doi"] == {"10.1000/x": "10000001"} and X.ho_so_da_gop(mf) == {"DOI 10.1000_x": "PMID 10000001"}
    assert X.ho_so_da_gop({"gop_doi": {"10.1000/x": "5"}, "tep": {}}) == {}, "hồ sơ PMID không có thật ⇒ không che chỗ thiếu"


def test_chay_lai_khong_doi_tep_nao_va_moi_lien_ket_co_dich(tmp_path):
    goc, vault = _dung(tmp_path, HAI, KHO)
    truoc = _anh(vault)
    assert _chay(vault, goc) == 0 and _anh(vault) == truoc
    ten = {p.stem for p in vault.rglob("*.md")} | {p.name for p in vault.rglob("*") if p.is_file()}
    for p in vault.rglob("*.md"):
        van = re.sub(r"```.*?```|`[^`]*`", "", p.read_text(encoding="utf-8"), flags=re.S)
        for d in re.findall(r"(?<!\\)\[\[([^\]\|#\\]+)", van):
            assert d in ten or d.split("/")[-1] in ten, "%s: liên kết gãy [[%s]]" % (p.name, d)


def test_mat_kho_trich_dan_thi_dung_khong_ghi_de_xoa_ten_bai(tmp_path):
    """KN-09: lần trước vault CÓ trích dẫn, lượt này không đọc được kho ⇒ mã 3, vault giữ nguyên từng byte."""
    goc, vault = _dung(tmp_path, HAI, KHO)
    T.duong_kho(goc).write_text("{hỏng", encoding="utf-8")
    truoc = _anh(vault)
    assert _chay(vault, goc) == 3 and _anh(vault) == truoc


def test_chua_tung_co_kho_thi_van_dung_vault_va_noi_chua_do_duoc(tmp_path):
    goc, vault = _dung(tmp_path, HAI, None)
    assert "Chưa đo được" in (vault / X.DUONG_DOC_LAI).read_text(encoding="utf-8")
    assert "\n# PMID 10000001\n" in (vault / X.THU_MUC_BANG_CHUNG / "PMID 10000001.md").read_text(encoding="utf-8")
    assert "trich_dan" not in X.doc_manifest(vault)
    assert X.da_cu(vault, goc, BAY_GIO)[0] is False
    T.ghi_kho(KHO, goc)
    assert X.da_cu(vault, goc, BAY_GIO)[0] is True, "có kho trích dẫn mới ⇒ vault phải dựng lại"


def test_nguon_chi_con_o_ban_cu_thi_noi_ro_va_khong_keo_vao_viec_can_doc_lai(tmp_path):
    goc, vault = _dung(tmp_path, {"WebDashboard_EBM_A_20261001.html": _dash("Bệnh A", [_muc("ITEM-01", "41358894")], "2026-10-01"),
                                   "WebDashboard_EBM_A_20261101.html": _dash("Bệnh A", [_muc("ITEM-01", "10000001")])}, KHO)
    t = (vault / X.THU_MUC_BANG_CHUNG / "PMID 41358894.md").read_text(encoding="utf-8")
    assert "Không còn bản hiện hành nào dùng nguồn này" in t and "con_dung: false" in t
    assert "| 2. Nguồn đã có bản mới hơn | 0 (0 đang" in (vault / X.DUONG_DOC_LAI).read_text(encoding="utf-8")


def test_doi_ung_nhieu_pmid_thi_khong_gop():
    cd = X.ChuDe(slug="a", tep="a.html", sha="s", data={"items": [_muc("1", doi="10.1000/x")]})
    assert X.doi_ve_pmid([cd], {"1": {"doi": "10.1000/x"}, "2": {"doi": "10.1000/X"}}) == {}
    assert X.doi_ve_pmid([cd], {"1": {"doi": "10.1000/x"}}) == {"10.1000/x": "1"}
    assert X.dien_pmid_tu_doi([cd], {})[0] is cd and "pmid" not in cd.data["items"][0], "không có gì để gộp ⇒ đúng đối tượng cũ, dashboard không đổi"


# ───────────────────────────── ⑤ công cụ ngoài vault + dây tự chạy ─────────────────────────────
def test_doi_chieu_ngoai_vault_khong_bao_thieu_gia_sau_khi_gop(tmp_path):
    goc, vault = _dung(tmp_path, HAI, KHO)
    DC = _nap("dcbn_lop_nguon_t", "doi_chieu_ba_noi.py")
    assert {"DOI 10.1000_x", "PMID 10000001"} <= DC.doc_vault(X, vault)["nguon"]
    HT = _nap("htd_lop_nguon_t", "nhan_hop_thu_duet.py")
    nguon = {"PMID 10000001": "PMID 10000001", **X.ho_so_da_gop(X.doc_manifest(vault))}
    t = {"pmid": "", "doi": "10.1000/x"}
    (d,) = HT.doi_chieu({"g": {"trich_dan": [t]}}, {"tt": {"doi:10.1000/x": "da_co"}}, nguon)["g"]
    assert d["obsidian"] == "co" and "PMID%2010000001.md" in HT._lien_ho_so(d, t), "liên kết phải trỏ hồ sơ CÓ THẬT"
    assert HT.ten_ho_so({"pmid": "7", "doi": ""}, nguon) == ""


def test_bon_dong_giac_quan_hom_viec():
    TD = _nap("tdxv_lop_nguon_t", "tu_de_xuat_viec.py")
    assert TD.dong_nguon_can_doc_lai({}, NG, HOM_NAY) == [], "không có số đo ⇒ không dòng nào"
    ra = TD.dong_nguon_can_doc_lai({"co_ban_moi": 41, "ap_dung": 21, "thieu": 3}, NG, HOM_NAY)
    assert [(x[0], x[1], *x[4:]) for x in ra] == [(2, "👤", {"tham_quyen": ["TQ-04"]}), (3, "🛎")] and "41 khuyến cáo" in ra[0][2] and "21 đang" in ra[0][2]
    ky = TD.dong_nguon_can_doc_lai({}, NG, dt.date(2027, 12, 20))
    assert {(n, "2028" in m) for _, n, m, _ in ky} == {("🛎", True), ("👤", True)}
    nguon = (REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    than = nguon.split("def giac_quan_obsidian(", 1)[1].split("\ndef ", 1)[0]
    assert 'dong_nguon_can_doc_lai(mf.get("trich_dan")' in than, "viết xong mà không gọi thì không ai thấy (BH41)"


def test_lan_cap_nhat_tai_trich_dan_truoc_khi_phong_lan_dung_vault():
    """Hành vi (chạy đúng khối mã bước ⑩) kiểm ở `test_xuat_obsidian_20261201.py::test_buoc_10_co_mang_…`; ở đây chốt thứ tự trong tệp."""
    van = (REPO / "tools" / "xuat_goi_cap_nhat.py").read_text(encoding="utf-8")
    khoi = van.split('print("⑩ Bản sao Obsidian…")', 1)[1]
    assert khoi.index("_dang_kiem_thu()") < khoi.index('"--bo-sung", "--dashboard", str(dash)') < khoi.index('"--phong-nen"')


def test_dong_lenh_bo_sung_kem_dashboard_vua_dung_chua_co_trong_vault(tmp_path, monkeypatch, capsys):
    p = tmp_path / "WebDashboard_EBM_Moi_20261222.html"
    p.write_text(_dash("Q", [_muc("1", "10000001"), _muc("2", doi="10.5/y")]), encoding="utf-8")
    assert T.pmid_cua_dashboard([p, tmp_path / "khong-co.html"]) == ["10000001"]
    monkeypatch.setattr(T, "pmid_cua_vault", lambda: None)
    goi = []
    monkeypatch.setattr(T, "bo_sung", lambda pm, goc, tat_ca=False: goi.append(pm) or {"can": 1, "them": 1, "con_thieu": [], "loi": [], "hong": False})
    T.main(["--bo-sung", "--dashboard", str(p), "--goc", str(tmp_path)])
    assert goi == [["10000001"]] and "đã tải 1" in capsys.readouterr().out
    assert T.main(["--bo-sung", "--goc", str(tmp_path)]) == 3, "không vault, không dashboard ⇒ không đo được"


def test_gon_dong_trong_khong_dung_khoi_ma():
    v = "A\n\n\n\nB\n```mermaid\nx\n\n\ny\n```\n\n\n---\n"
    assert X.gon_dong_trong(v) == "A\n\nB\n```mermaid\nx\n\n\ny\n```\n\n---\n" and X.gon_dong_trong("a\n\nb") == "a\n\nb"


def test_dam_cua_ban_tom_tat_khong_de_khoang_trang_o_mep_dau_nhan():
    """«**chữ **» và «chữ**(ghi)**chữ» không phải in đậm theo CommonMark ⇒ dấu sao lộ ra màn hình (đo 22/12/2026: 128 chỗ ở 04 Bằng chứng)."""
    TT = X.TT
    assert TT._to("chữ ", None, dam=True) == "**chữ** " and TT._to(" a b ", "do", dam=True).count("> **a b** <") == 1
    assert TT._to("  ", None, dam=True) == "  "
    for v in ("**[Mở đầu] **nội dung", "chữ**(ghi chú)**chữ", "**a** và **b **c", "[NGUY HIỂM]tránh dùng[/] ** — vì **x"):
        md = TT.viet(v)
        tho = re.sub(r"\\\*", "", md)
        for m in re.finditer(r"\*\*(.+?)\*\*", tho):
            assert not m.group(1)[0].isspace() and not m.group(1)[-1].isspace(), md
    assert TT.viet("chữ**(ghi chú)**chữ") == "chữ<span>**(ghi chú)**</span>chữ" and TT.van_ban_tron(TT.viet("chữ**(ghi chú)**chữ")) == "chữ(ghi chú)chữ"
    assert TT.viet("Dùng **metformin** trước") == "Dùng **metformin** trước", "ca thường không thêm thẻ"


def test_ban_xung_dot_onedrive_thoi_diem_dung_sau_duoi_tep():
    """Tên THẬT trong vault (đo 22/12/2026): `<tên>.md (2026-12-12 09:23:24 +0000)` — thời điểm đứng SAU đuôi."""
    M = _nap("mc_lop_nguon_t", "obsidian_may_chu.py")
    for ten in ("Suy tim.md (2026-12-12 09:23:24 +0000)", "Suy tim (2026-12-12 09-23-24 +0000).md", "Suy tim.md (2026-12-12 09_23_24)"):
        assert ("Suy tim.md", "thoi_diem") in M._goc_cua(ten, []), ten
    assert ("Nhóm 11 — A.canvas", "thoi_diem") in M._goc_cua("Nhóm 11 — A.canvas (2026-12-12 09:23:24 +0000)", [])
    for ten in ("Tăng huyết áp (2026-12-12).md", "Bản 01/12 (2026).md", "Suy tim.md"):
        assert not any(k == "thoi_diem" for _, k in M._goc_cua(ten, [])), ten


# ───────────────────────────── ⑥ luật thêm sau lượt phản biện 22/12/2026 ─────────────────────────────
def _bai_xml(trang: str, them: str = "", tap: str = "<Volume>9</Volume>") -> bytes:
    return ("<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>10000005</PMID><Article><Journal><JournalIssue>%s<PubDate><Year>2024</Year></PubDate>"
            "</JournalIssue></Journal><ArticleTitle>T</ArticleTitle>%s%s</Article></MedlineCitation><PubmedData><ArticleIdList/></PubmedData>"
            "</PubmedArticle></PubmedArticleSet>" % (tap, trang, them)).encode()


@pytest.mark.parametrize("trang,them,tap,sau", [
    ("<Pagination><StartPage>11</StartPage><EndPage>19</EndPage><MedlinePgn>11-9</MedlinePgn></Pagination>", "", "<Volume>9</Volume>", "11-9"),
    ("<Pagination><StartPage>11</StartPage><EndPage>19</EndPage></Pagination>", "", "<Volume>9</Volume>", "11-19"),
    ("", '<ELocationID EIdType="doi">10.1000/y</ELocationID><ELocationID EIdType="pii">e2412345</ELocationID>', "<Volume>9</Volume>", "e2412345"),
    ("", '<ELocationID EIdType="pii">S0140-6736(24)00001-2</ELocationID>', "", ""),
])
def test_so_trang_lay_ca_startpage_va_so_bai_dien_tu(trang, them, tap, sau):
    assert T.phan_tich_xml(_bai_xml(trang, them, tap))["10000005"]["tr"] == sau


def test_kho_hong_thi_bo_sung_khong_ghi_de_chi_lam_moi_du_moi_dung_lai(tmp_path, monkeypatch):
    monkeypatch.setattr(T.time, "sleep", lambda s: None)
    assert T.kho_hong(tmp_path) is False, "chưa có kho khác với kho hỏng"
    T.ghi_kho(KHO, tmp_path)
    assert T.kho_hong(tmp_path) is False
    T.duong_kho(tmp_path).write_text("{hỏng", encoding="utf-8")
    assert T.kho_hong(tmp_path) is True
    kq = T.bo_sung(["10000001"], tmp_path, HOM_NAY, tai_nhom=lambda n: XML)
    assert kq["hong"] and kq["them"] == 0 and T.duong_kho(tmp_path).read_text(encoding="utf-8") == "{hỏng"

    def mot_nhom_loi(nhom):
        if "10000002" in nhom:
            raise OSError("mạng")
        return XML
    monkeypatch.setattr(T, "CO_NHOM", 1)
    kq = T.bo_sung(["10000001", "10000002"], tmp_path, HOM_NAY, tat_ca=True, tai_nhom=mot_nhom_loi)
    assert kq["hong"] and T.duong_kho(tmp_path).read_text(encoding="utf-8") == "{hỏng", "tải lại mà còn nhóm lỗi thì chưa đủ để thay kho"
    kq = T.bo_sung(["10000001", "10000002"], tmp_path, HOM_NAY, tat_ca=True, tai_nhom=lambda n: XML)
    assert not kq["hong"] and set(T.doc_kho(tmp_path)) == {"10000001", "10000002"}
    T.duong_kho(tmp_path).write_text("{hỏng", encoding="utf-8")
    monkeypatch.setattr(T, "pmid_cua_vault", lambda: ["10000001"])
    assert T.main(["--bo-sung", "--goc", str(tmp_path)]) == 3


def test_mang_dut_giua_chung_la_loi_nhom_khong_lam_sap(monkeypatch):
    def dut(nhom):
        raise T.http.client.IncompleteRead(b"x")
    kq, loi = T.tai(["10000001"], HOM_NAY, dut)
    assert kq == {} and len(loi) == 1


def test_phan_du_giu_chu_dashboard_ghi_ma_pubmed_khong_co():
    td = "Pitt B, A C, et al. Drug X. N Engl J Med. 2014;370(15):1383-92. doi: 10.1/x. PMID: 10000001."
    assert NG.phan_du("Pitt B, Zed Q, Bao T, Cao M, et al. Drug X. NEJM 2014;370:1383. PMID:10000001", BAI, td) == ""
    assert NG.phan_du("Pitt B. Drug X. N Engl J Med. 2014 (thử nghiệm TOPCAT, NCT00094302). doi:10.1/x", BAI, td) == "thử nghiệm TOPCAT, NCT00094302"
    assert NG.phan_du("Pitt B. Drug X. Bảng 4 mục tiêu huyết áp", None, "") == "", "không có bản ghi ⇒ chuỗi gốc đã được in nguyên"


def test_tai_lieu_khac_chi_dung_trich_dan_chuan_khi_khop_va_khong_mat_chu():
    ln = NG.LopNguon(kho={"10000001": {**BAI, "bt": []}, "10000002": {**BAI, "bt": []}})
    chuan = NG.chuan_tai_lieu("Pitt B et al. Drug X. NEJM 2014. PMID:10000001", ln)
    assert chuan.startswith("Pitt B, A C, et al. Drug X.") and "PMID: 10000001" in chuan
    for giu in ("Smith J. Drug X. 2014;370:1383. PMID:10000001", "Pitt B. Drug X. PMID:10000001; PMID:10000002", "Pitt B. Drug X. PMID:99999999",
                "Bản trước: Pitt B. Drug X. 2014. PMID:10000001", "Pitt B. Drug X. 2014", ""):
        assert NG.chuan_tai_lieu(giu, ln) == "", giu
    assert NG.chuan_tai_lieu("Pitt B. Drug X. PMID:10000001", None) == ""


def _nguon(bt, kho=True):
    return NG.LopNguon(kho={"10000001": {**BAI, "doi": "10.1000/x", "bt": bt}} if kho else None)


def test_tin_hieu_rut_cua_pubmed_chi_them_khong_bao_gio_ha_dieu_so_da_ghi():
    rut = _nguon([["RetractionIn", "NEJM 2016. ", "10000077"]])
    nr = X.gop_rut_pubmed(X.NguonRut(), rut)
    assert nr.tra("10000001", "")[0] == "da-rut" and "PMID 10000077" in nr.tra("10000001", "")[1]
    assert X.gop_rut_pubmed(X.NguonRut(), _nguon([["RetractedandRepublishedIn", "NEJM 2016", "10000077"]])).tra("10000001", "")[0] == "rut-va-thay"
    quan_ngai = _nguon([["ExpressionOfConcernIn", "NEJM 2016", ""]])
    assert X.gop_rut_pubmed(X.NguonRut(), quan_ngai).tra("10000001", "")[0] == "quan-ngai"
    k = ("doi", "10.1000/x")
    ky = X.NguonRut(duong_tinh={k: "retracted"}, giai={k: "rut-da-xem-xet"}, ghi={k: "đã ký"})
    assert X.gop_rut_pubmed(ky, rut).tra("10000001", "10.1000/x") == ("rut-da-xem-xet", "đã ký"), "bản đã được bác sĩ ký xem xét giữ nguyên"
    nang = X.gop_rut_pubmed(X.NguonRut(duong_tinh={("pmid", "10000001"): "expression_of_concern"}), rut)
    assert nang.tra("10000001", "")[0] == "da-rut", "sổ mới ghi quan ngại mà PubMed ghi rút ⇒ nâng"
    rut_so = X.NguonRut(duong_tinh={("pmid", "10000001"): "retracted"})
    assert X.gop_rut_pubmed(rut_so, quan_ngai).tra("10000001", "")[0] == "da-rut"
    goc = X.NguonRut()
    assert X.gop_rut_pubmed(goc, _nguon([], kho=False)) is goc and X.gop_rut_pubmed(goc, None) is goc
    X.gop_rut_pubmed(goc, rut)
    assert goc.duong_tinh == {}, "không sửa đối tượng vào"
    assert X.gop_rut_pubmed(goc, _nguon([])).tra("10000001", "")[0] == "chua-kiem-rut-bai", "PubMed không ghi gì KHÔNG phải là sạch"


def test_so_xac_minh_hong_khong_che_tin_hieu_duong_tinh():
    nr = X.gop_rut_pubmed(X.NguonRut(loi="không đọc được sổ"), _nguon([["RetractionIn", "NEJM 2016", "10000077"]]))
    assert nr.tra("10000001", "")[0] == "da-rut"
    assert nr.tra("10000002", "") == ("chua-kiem-rut-bai", "không đọc được sổ") == nr.tra("", "")


def test_pubmed_ghi_rut_thi_moi_trang_cung_neu(tmp_path):
    """Trước đây chỉ hồ sơ nguồn nêu, còn trang vấn đề (cửa vào chính) vẫn ghi «Chưa kiểm rút bài»."""
    kho = {**KHO, "10000001": {**KHO["10000001"], "bt": [["RetractionIn", "NEJM 2016;1:1", "10000077"]]}}
    _, vault = _dung(tmp_path, HAI, kho)
    vd = (vault / VD.THU_MUC / "Bệnh A.md").read_text(encoding="utf-8")
    assert "**Nguồn đã bị rút, không dùng khuyến cáo dựa trên nó:** [ITEM-01]" in vd and "**Chưa kiểm** rút bài" in vd, "ITEM-02 vẫn chưa kiểm"
    assert "NEJM 2016;1:1" in vd
    hub = (vault / X.THU_MUC_BANG_CHUNG / "PMID 10000001.md").read_text(encoding="utf-8")
    assert 'rut_bai: "da-rut"' in hub and "[!danger]" in hub
    assert "da-rut" in (vault / X.THU_MUC_CHU_DE / "A_20261101.md").read_text(encoding="utf-8")
    doc = (vault / X.DUONG_DOC_LAI).read_text(encoding="utf-8")
    assert "| 1. Nguồn bị rút, có quan ngại, là bản đăng lại hoặc là thông báo rút bài | 2 |" in doc and "NEJM 2016;1:1" in doc


def test_ban_dang_lai_va_thong_bao_rut_bai_khac_neu_canh_tinh_trang_rut(tmp_path):
    kho = {**KHO, "10000001": {**KHO["10000001"], "bt": [["RetractedandRepublishedFrom", "Rheum 2025;64:1", "10000078"]]},
           "41358894": {**KHO["41358894"], "bt": [["RetractionOf", "NEJM 2021;384:599", "10000079"]]}}
    _, vault = _dung(tmp_path, HAI, kho)
    vd = (vault / VD.THU_MUC / "Bệnh A.md").read_text(encoding="utf-8")
    assert "Rheum 2025;64:1" in vd and "NEJM 2021;384:599" in vd and "đã bị rút" not in vd, "bản sửa đăng lại KHÔNG phải bài đã rút"
    doc = (vault / X.DUONG_DOC_LAI).read_text(encoding="utf-8")
    assert "Rheum 2025;64:1" in doc and "NEJM 2021;384:599" in doc


def test_mat_so_an_ban_thi_dung_neu_vault_dang_neu_ban_moi(tmp_path, monkeypatch):
    """KN-09 cho sổ ấn bản: lượt không đọc được sổ không được xoá cảnh báo «đã có bản mới» rồi ghi «0»."""
    goc, vault = _dung(tmp_path, HAI, KHO)
    monkeypatch.setattr(NG.BKN, "doc_so", lambda tep=None: None)
    truoc = _anh(vault)
    assert _chay(vault, goc) == 3 and _anh(vault) == truoc
    assert _chay(vault, goc, chap_nhan_giam=True) == 0
    doc = (vault / X.DUONG_DOC_LAI).read_text(encoding="utf-8")
    assert "| 2. Nguồn đã có bản mới hơn | Chưa đo được |" in doc and "Chưa đo được đầy đủ" in doc and "Máy không thấy nguồn nào" not in doc


def test_kho_hut_manh_thi_khong_ghi_hut_it_van_ghi():
    ln = NG.LopNguon(kho={}, co_so=True)
    assert "hụt" in X.loi_mat_nguon({"co": 3000}, {"co": 2900}, ln) and X.loi_mat_nguon({"co": 3000}, {"co": 2950}, ln) == ""
    assert X.loi_mat_nguon({"co": 30}, {"co": 15}, ln) == "", "kho nhỏ: vài hồ sơ rụng là bình thường"
    assert X.loi_mat_nguon({}, {"co": 0}, None) == "" and X.loi_mat_nguon({"co_ban_moi": 0}, {}, NG.LopNguon(co_so=False)) == ""


def test_lop_nguon_vap_loi_khong_lam_sap_va_so_khai_thieu_khoa_chi_bo_dung_phan_do(monkeypatch, capsys):
    def no(goc):
        raise KeyError("ma")
    monkeypatch.setattr(X.NG, "nap", no)
    assert X.nap_lop_nguon(Path("/khong-co")) is None and "KeyError" in capsys.readouterr().err
    so = json.loads(json.dumps(SO))
    so["bo"][0]["an_ban"] += [{"nam": 2028, "phan": [{"ten": "thiếu mã", "pmid": "941"}]}, {"phan": []}, "chữ"]
    so["bo"][1]["mau_nguon"] = "GOLD ({nam}"
    assert not [k for k in B.lap_bang(so) if k.startswith("nguon:")], "biểu thức viết sai ⇒ bỏ mẫu, không ném lỗi giữa lượt dựng"
    so["bo"][1]["mau_nguon"] = SO["bo"][1]["mau_nguon"]
    assert B.lap_bang(so) == B.lap_bang(SO), "khai tay thiếu khoá ⇒ bỏ qua ấn bản đó, các cặp khác giữ nguyên"


# —— vault do bản mã khác dựng ——
def test_ma_cu_khong_ghi_de_vault_do_ma_moi_dung(tmp_path, capsys):
    """Đo 22/12/2026 trên bản sao vault: mã khuôn cũ ghi đè ⇒ xoá 45 trang nó không biết, 30 ngày sau mới được tạo lại."""
    goc, vault = _dung(tmp_path, HAI, KHO)
    p = vault / X.TEN_MANIFEST
    goc_mf = json.loads(p.read_text(encoding="utf-8"))
    for sua in ({"phien_ban_khuon": X.PHIEN_BAN_KHUON + 1}, {"van_de": {**goc_mf["van_de"], "phien_ban": VD.PHIEN_BAN + 1}},
                {"ket_noi": {"phien_ban": X.KN.PHIEN_BAN + 1}}):
        p.write_text(json.dumps({**goc_mf, **sua}, ensure_ascii=False), encoding="utf-8")
        truoc = _anh(vault)
        cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
        assert cu is False and "mới hơn" in vi_sao, "lượt nền không được phóng"
        assert _chay(vault, goc) == 3 and _anh(vault) == truoc and "mới hơn" in capsys.readouterr().err
    assert _chay(vault, goc, chap_nhan_giam=True) == 0, "cố ý quay về khuôn cũ vẫn làm được"
    assert X.khuon_moi_hon({"phien_ban_khuon": X.PHIEN_BAN_KHUON}) == "" == X.khuon_moi_hon({}) == X.khuon_moi_hon({"phien_ban_khuon": "hỏng"})


def test_ghi_xong_thi_nho_obsidian_tinh_lai_lien_ket(tmp_path, monkeypatch):
    """Đo 22/12/2026: sau một lượt ghi lớn, Obsidian đang mở báo 1.072 lượt liên kết gãy giả ở sơ đồ lập luận."""
    goi = []
    monkeypatch.setattr(X.SK, "lam_moi_lien_ket", lambda v: goi.append(v) or (None, "Obsidian không mở"))
    goc, vault = _dung(tmp_path, HAI, KHO)
    assert goi == [vault], "lượt ghi có thay đổi phải gọi đúng một lần"
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    assert mf["ket_noi"] == {"phien_ban": X.KN.PHIEN_BAN} and X.da_cu(vault, goc, BAY_GIO)[0] is False
    assert _chay(vault, goc) == 0 and goi == [vault], "không tệp nào đổi ⇒ không làm phiền ứng dụng"


def test_tep_he_dang_cho_thung_rac_khong_lam_vault_cu_mai(tmp_path):
    goc, vault = _dung(tmp_path, HAI, KHO)
    p = vault / X.TEN_MANIFEST
    mf = json.loads(p.read_text(encoding="utf-8"))
    rel = next(iter(X.khung_nhin_bases()))
    bam = mf["tep"].pop(rel)
    (vault / rel).unlink()
    p.write_text(json.dumps({**mf, "da_xoa": {rel: {"ngay": "2026-12-20", "bam": bam}}}, ensure_ascii=False), encoding="utf-8")
    assert X.da_cu(vault, goc, BAY_GIO)[0] is False, "bộ ghi chưa được tạo lại tệp này nên phóng lượt nền chỉ tốn công"
    assert X.da_cu(vault, goc, dt.datetime(2027, 1, 25))[1].startswith("khung nhìn Bases"), "hết hạn chờ ⇒ tính là thiếu"


# —— dây nối trước đây không test nào bắt ——
def test_de_tai_trich_bang_doi_van_noi_toi_ho_so_pmid():
    S = types.SimpleNamespace
    h = S(doi="10.1000/x", pmid="10000001", rut="chua-kiem-rut-bai", hang=[])
    hub = {("PMID", "10000001"): h}
    assert X.gop_trich_doi({("DOI", "10.1000/x"): ["DT1"], ("PMID", "10000001"): ["DT2"]}, hub)[("PMID", "10000001")] == ["DT1", "DT2"]
    import unittest.mock as um
    with um.patch.object(X, "hang_hien_hanh", lambda h: []):
        assert X.lap_tra(hub, {("PMID", "10000001"): "PMID 10000001"})({"doi": "https://doi.org/10.1000/X"})["ten"] == "PMID 10000001"


def test_ngay_nguon_doi_la_ban_gan_nhat_ma_tap_nguon_khac():
    def cd(ngay, *pm):
        t = "WebDashboard_EBM_A_%s.html" % ngay
        return X.ChuDe(slug="A_" + ngay, tep=t, sha="s", data={"items": [_muc("ITEM-0%d" % i, p) for i, p in enumerate(pm, 1)]})
    ds = [cd("20261001", "1"), cd("20261101", "1", "2"), cd("20261201", "2", "1")]
    assert X.ngay_nguon_doi(ds) == {"A_20261201": "2026-11-01"}, "bản 01/12 chỉ đổi thứ tự, không đổi nguồn"
    assert X.ngay_nguon_doi(ds[:1]) == {"A_20261001": "2026-10-01"}


def test_dau_sao_don_khoa_etd_la_va_dong_trong_o_cua_ra(tmp_path):
    d = _dash("Bệnh A", [_muc("ITEM-01", "10000001", title="Alen HLA-B*58:01 và HLA-A*31:01")]).replace(
        '"items":', '"etd": {"benefits": "Lợi A", "khoa_la": "Chữ của khoá lạ"}, "items":')
    _, vault = _dung(tmp_path, {"WebDashboard_EBM_A_20261101.html": d}, KHO)
    cd = (vault / X.THU_MUC_CHU_DE / "A_20261101.md").read_text(encoding="utf-8")
    assert "HLA-B\\*58:01" in cd and "HLA-B*58:01" not in re.sub(r"(?s)^---.*?\n---\n|```.*?```", "", cd)
    assert "Lợi A" in cd and "Chữ của khoá lạ" in cd, "khoá EtD không nằm trong danh sách vẫn phải được in"
    for p in vault.rglob("*.md"):
        assert "\n\n\n" not in re.sub(r"(?s)```.*?```", "x", p.read_text(encoding="utf-8")), p.name


def test_ban_xung_dot_kieu_thoi_diem_van_bao_khi_goc_da_mat(tmp_path):
    MC = X.MC
    (tmp_path / "Bệnh A (2026-12-20 06.15.02).md").write_text("x", encoding="utf-8")
    ds = MC.quet_xung_dot(tmp_path, [])
    assert [(x["kieu"], x["goc"]) for x in ds] == [("thoi_diem", "Bệnh A.md" + MC.GOC_DA_MAT)]


# —— sổ ấn bản: nguồn phụ, đã đối chiếu, thiếu chương ——
def test_tra_muc_nhan_nguon_phu_va_bo_qua_ban_moi_da_doi_chieu():
    bang = B.lap_bang(SO)
    it = {"source": "Bài tổng quan", "references": ["Tài liệu chính. PMID:10000001", "Bộ Q 2025. PMID: 901000"]}
    bang["pmid:901000"] = bang["pmid:901"]
    (m,) = B.tra_muc(bang, None, it, "10000001", "")
    assert m["goc"] == "phu" and m["pmid"] == "921" and m["nhan"].startswith("Nguồn phụ Bộ Q 2025") and B.con_mo([m]) == [m]
    assert B.tra_muc(bang, None, {**it, "references": it["references"] + ["Bộ Q 2027. PMID:921"]}, "10000001", "") == [], "đã dẫn bản mới"
    ghi = "đã kiểm phiên bản %s: đối chiếu với PMID 921 (doi 10.1/q27-9), nội dung không đổi"
    xong = B.tra_muc(bang, None, {"source": "Bộ Q", "gradeSource": "X · " + ghi % "07/11/2026"}, "901", "")
    assert xong[0]["da_doi_chieu"] == "07/11/2026" and B.con_mo(xong) == []
    ngo = B.tra_muc(bang, None, {"source": "Bộ Q", "gradeSource": (ghi % "07/11/2026") + "; chưa thẩm định"}, "901", "")
    assert "da_doi_chieu" not in ngo[0], "ghi chú còn để ngỏ thì vẫn là việc phải làm"


def test_an_ban_vua_lay_con_thieu_chuong_thi_nhac_hoi_lai():
    so = {**SO, "bo": [json.loads(json.dumps(SO["bo"][0]))]}
    bo = so["bo"][0]
    assert B.thieu_chuong(bo) == ["3"] and B.thieu_chuong(SO["bo"][1]) == []
    next(a for a in bo["an_ban"] if a["nam"] == 2027)["lay_luc"] = "2026-12-10"
    assert B.den_ky(so, HOM_NAY) == [("Bộ Q", 2027, True)], "hỏi lại chính ấn bản 2027"
    assert B.den_ky(so, dt.date(2027, 3, 1)) == [], "quá 60 ngày ⇒ coi là bộ đã bỏ chương"

    def hoi(duong, **k):
        if duong.startswith("esearch"):
            return {"esearchresult": {"idlist": ["921", "923"] if k["term"] == "q2027" else []}}
        return {"result": {"uids": ["921", "923"], "921": {"title": "9. Thuốc: Q-2027."}, "923": {"title": "3. Bỏ: Q-2027."}}}
    moi, dong = B.cap_nhat_so(so, HOM_NAY, hoi)
    ab = next(a for a in moi["bo"][0]["an_ban"] if a["nam"] == 2027)
    assert dong == ["Bộ Q 2027: thêm 1 phần (3)"] and [p["ma"] for p in ab["phan"]] == ["3", "9"]
    assert ab["phan"][1]["doi"] == "10.1/q27-9" and ab["lay_luc"] == "2026-12-22", "chương đã ghi giữ nguyên"


@pytest.mark.parametrize("khai,mong", [
    (None, ("Can thiệp được xét", "So sánh với", "Kết cục")),
    ({"P": "P", "I": "I", "C": "C", "O": "O"}, ("Can thiệp được xét", "So sánh với", "Kết cục")),
    ({"I": "Yếu tố/mô hình tiên lượng", "C": "So sánh", "O": "Kết cục · thời gian"}, ("Yếu tố/mô hình tiên lượng", "So sánh với", "Kết cục")),
    ({"I": "E — phơi nhiễm", "C": "C — so sánh", "O": "O — kết cục"}, ("Phơi nhiễm", "So sánh với", "Kết cục")),
    ({"I": "E (phơi nhiễm)"}, ("Phơi nhiễm", "So sánh với", "Kết cục")),
    ({"I": "Index — tiêu chí/xét nghiệm", "C": "Chuẩn tham chiếu", "O": "Độ chính xác"}, ("Tiêu chí/xét nghiệm", "Chuẩn tham chiếu", "Độ chính xác")),
    ({"I": "Index test", "C": "Context", "O": "—"}, ("Test chỉ số", "Bối cảnh", "Kết cục")),
    ({"I": "Khuyến cáo", "C": "—"}, ("Can thiệp được xét", "So sánh với", "Kết cục")),
    ({"I": "Bối cảnh", "C": "Bối cảnh"}, ("Bối cảnh", "So sánh với", "Kết cục")),
    ({"I": "A | B"}, ("A \\| B", "So sánh với", "Kết cục")),
])
def test_nhan_khung_theo_loai_cau_hoi(khai, mong):
    assert X.VD.nhan_khung(khai) == mong


def test_the_khuyen_cao_co_hang_can_thiep_kem_lieu():
    m = X.VD.Muc(idx=1, tieu_de="T", can_thiep="Ticagrelor 90 mg × 2", so_sanh="Clopidogrel 75 mg", ket_cuc="Tử vong",
                 nhan_khung=("Phơi nhiễm", "Chuẩn tham chiếu", "Độ chính xác"))
    L = X.VD._the(m)
    i = [k for k, l in enumerate(L) if l == "- **Phơi nhiễm:** Ticagrelor 90 mg × 2"]
    assert i and L[i[0] + 1:i[0] + 3] == ["- **Chuẩn tham chiếu:** Clopidogrel 75 mg", "- **Độ chính xác:** Tử vong"]
    assert not any("Can thiệp được xét" in l for l in X.VD._the(X.VD.Muc(idx=1, tieu_de="T"))), "không có dữ liệu ⇒ không có hàng rỗng"


@pytest.mark.parametrize("e,van,dau", [
    # kết quả chính chỉ ghi trong ô `ci`, văn nói về kết cục khác
    ({"measure": "Giảm biến cố", "ci": "16.5% (5.0–26.7%; p=0.006)"}, "Viêm phổi: 76 so với 47 trên 1.000 người.", "Giảm biến cố: 16.5%"),
    # văn có ước lượng và hai cận nhưng thiếu số đứng sau khoảng
    ({"measure": "RR", "hr": 0.84, "ci": "0,74–0,95 (tử vong riêng HR 0,93 (0,78–1,11))"}, "RR 0,84 (0,74–0,95).", "RR = 0,84"),
    ({"measure": "RR", "hr": 0.84, "ci": "0,74–0,95 (tử vong riêng HR 0,93 (0,78–1,11))"}, "RR 0,84 (0,74–0,95); 0,93 (0,78–1,11).", ""),
    ({"measure": "RR", "hr": 0.84, "ci": "0,74–0,95"}, "KTC 95% 0,74–0,95.", "RR = 0,84"),
    ({"measure": "HR", "value": 0.7, "lo": 0.5, "hi": 0.9}, "HR 0,7.", "HR = 0,7 (khoảng 0,5–0,9)"),
    ({"measure": "HR", "value": 0.7, "lo": 0.5, "hi": 0.9}, "HR 0,70 (0,50–0,90).", ""),
])
def test_hieu_qua_day_du_khong_bo_so_nao_cua_hieu_so(e, van, dau):
    ra = X.hieu_qua_day_du({"effectText": van, "effect": e})
    assert ra.endswith(van) and ra.count(van) == 1
    assert ra.startswith(dau) and (ra == van) == (not dau)


@pytest.mark.parametrize("e,mong", [
    ({"outcome_role": "chính", "outcome": "Mất tại nhà", "source_location": "Tóm tắt — Main results."},
     "Kết cục chính: Mất tại nhà. Vị trí trong nguồn: Tóm tắt — Main results"),
    ({"outcome_role": "phụ (giả thuyết 2)"}, "Kết cục phụ (giả thuyết 2)"),
    ({"outcome_role": "kết cục phụ (kết cục chính: SGRQ)", "source_location": "Bảng 2"}, "Kết cục phụ (kết cục chính: SGRQ). Vị trí trong nguồn: Bảng 2"),
    ({"outcome_role": "một trong ba kết cục đánh giá"}, "Một trong ba kết cục đánh giá"),
    ({"outcome": "Tử vong"}, "Kết cục: Tử vong"),
    ({"source_location": "phân tích hậu nghiệm"}, "Vị trí trong nguồn: phân tích hậu nghiệm"),
    ({"hr": 0.8}, ""), (None, ""), ("chữ", ""),
])
def test_goc_so_lieu_noi_ro_ket_cuc_chinh_hay_phu(e, mong):
    assert X.goc_so_lieu({"effect": e}) == mong


def test_trang_van_de_in_can_thiep_dung_nhan_va_ket_qua_trong_o_ci(tmp_path):
    m = {**_muc("ITEM-01", "10000001"), "pico": {"P": ["P", "match"], "I": ["Ticagrelor 90 mg × 2", "match"], "C": ["Chứng", "—"], "O": ["Tử vong", "match"]},
         "frameLabels": {"I": "E — phơi nhiễm", "C": "Chuẩn tham chiếu"}, "effectText": "Viêm phổi: 76 so với 47.",
         "effect": {"measure": "Giảm biến cố", "ci": "16.5% (5.0–26.7%; p=0.006)", "outcome_role": "phụ", "source_location": "Bảng 2 | S4"}}
    _, vault = _dung(tmp_path, {"WebDashboard_EBM_A_20261101.html": _dash("Bệnh A", [m])}, KHO)
    vd = (vault / VD.THU_MUC / "Bệnh A.md").read_text(encoding="utf-8")
    assert "- **Phơi nhiễm:** Ticagrelor 90 mg × 2\n- **Chuẩn tham chiếu:** Chứng\n- **Kết cục:** Tử vong\n" in vd
    assert vd.count("- **Hiệu quả trên kết cục:**") == 1
    hq = X.VD.TBO.doc_y(vd)["Hiệu quả trên kết cục"]
    assert "26" in hq and "Viêm phổi" in hq
    assert "\n- **Nguồn gốc số liệu:** Kết cục phụ. Vị trí trong nguồn: Bảng 2 | S4\n" in vd
    cd = next((vault / X.THU_MUC_CHU_DE).glob("*.md")).read_text(encoding="utf-8")
    assert "\n- **Phơi nhiễm:** Ticagrelor 90 mg × 2 · **Chuẩn tham chiếu:** Chứng · **Kết cục:** Tử vong\n" in cd
    assert "\n- **Nguồn gốc số liệu:** Kết cục phụ. Vị trí trong nguồn: Bảng 2" in cd
