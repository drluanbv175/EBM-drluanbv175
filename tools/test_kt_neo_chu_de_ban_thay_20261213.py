"""Chốt hồi quy cho bộ tìm ứng viên khoảng trống (`tools/tim_chung_cu_khoang_trong.py`) — sự cố đo 13/12/2026 trong làn Chrome.

(1) LẠC CHỦ ĐỀ: nguồn «Antibiotic prophylaxis for preventing bacterial endocarditis following dental procedures» (chủ đề
    BenhVanTim) nhận 38483067 «Antibiotic prophylaxis for leptospirosis» và 40231786 «Prophylactic antibiotics for uterine
    evacuation procedures…» chỉ vì hai từ chung là từ CAN THIỆP. Luật mới: từ chung phải gồm một TỪ NEO (đối tượng của nguồn)
    hoặc một từ thuộc đoạn đối tượng của chính ứng viên.
(2) BẢN BỊ THAY: 20464758 = CD007891.pub2 (2010) có PubMed «Update in» 23728670 (pub3, 2013) mà vẫn vào danh sách. Luật mới: đọc
    `references[].reftype` của esummary, thay bằng bản hiện hành; không lấy được ⇒ bỏ bản cũ + báo thiếu.

Mạng GIẢ hoàn toàn (không gọi NCBI thật). Bản ghi esummary giả chép ĐÚNG KHUÔN đã đo 13/12/2026 trên esummary thật của
20464758/23728670 (khoá `references` · `refsource` · `reftype` · `pmid` số nguyên · `note`).
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


T = _nap("tim_kt_neo_ban_thay_1213", "tim_chung_cu_khoang_trong.py")


@pytest.fixture(autouse=True)
def khong_ngu(monkeypatch):
    monkeypatch.setattr(T, "NGHI_GIUA_LOI_GOI", 0)


def _khop(nguon: str, ung_vien: str):
    return T.khop_chu_de(T.tu_khoa_en(nguon), ung_vien, T.tu_neo_chu_de(nguon))


# ───────────────────────────── (1) luật khớp chủ đề ─────────────────────────────
VNTMNK = "Antibiotic prophylaxis for preventing bacterial endocarditis following dental procedures."


@pytest.mark.parametrize("lac", [
    "Antibiotic prophylaxis for leptospirosis.",                                                    # 38483067 — sự cố
    "Prophylactic antibiotics for uterine evacuation procedures to manage miscarriage.",            # 40231786 — sự cố
    "Antibiotic prophylaxis for corneal abrasion.",                                                 # 41017778
    "Effects of antibiotic prophylaxis during labour on maternal and neonatal outcomes in women planning vaginal birth.",
])
def test_chi_chung_tu_can_thiep_la_lac_chu_de(lac):
    assert _khop(VNTMNK, lac) is None


def test_ung_vien_dung_chu_de_van_giu_va_khop_ghi_tu_neo():
    k = _khop(VNTMNK, "Antibiotic prophylaxis before dental procedures to prevent infective endocarditis: a systematic review.")
    assert k is not None and "endocarditis" in k and "dental" in k
    assert _khop(VNTMNK, "Interventions for replacing missing teeth: antibiotic prophylaxis for dental implant placement "
                         "without bone augmentation procedures.") is not None


@pytest.mark.parametrize("nguon, lac", [
    ("Naltrexone 6 mg once daily versus placebo in women with fibromyalgia: a randomised, double-blind trial.",
     "Intranasal oxytocin for apathy in people with frontotemporal dementia (FOXY): a multicentre, randomised, double-blind, "
     "placebo-controlled trial."),
    ("Botulinum toxin for myofascial pain syndromes in adults.", "Botulinum toxin type A for facial wrinkles."),
    ("Cognitive behavioural therapies for fibromyalgia.", "Cognitive behavioural therapy for tinnitus."),
    ("Diagnostic accuracy of surveillance tests for hepatocellular carcinoma in cirrhosis.",
     "Deep learning models for osteonecrosis of the femoral head on MRI: a diagnostic accuracy systematic review."),
])
def test_khung_thiet_ke_va_ten_can_thiep_hai_tu_khong_du_lam_cung_van_de(nguon, lac):
    assert _khop(nguon, lac) is None


@pytest.mark.parametrize("nguon, dung", [
    # bệnh nằm ở ĐẦU tiêu đề nguồn, đoạn sau «in» là quần thể — ứng viên nêu đối tượng của NÓ bằng đúng từ của nguồn
    ("Vitamin C to Prevent Complex Regional Pain Syndrome in Patients With Distal Radius Fractures: A Randomized Trial.",
     "Effect of Perioperative Vitamin C on the Incidence of Complex Regional Pain Syndrome: A Meta-Analysis."),
    ("Clinical profile and short-term outcomes of acute severe ulcerative colitis in a tertiary centre.",
     "Medical Therapy for Acute Severe Ulcerative Colitis: A Systematic Review With Meta-analysis."),
    ("Trazodone changed the polysomnographic sleep architecture in insomnia disorder.",
     "Effects of Trazodone on Sleep: A Systematic Review and Meta-analysis."),
])
def test_doi_xung_doan_doi_tuong_cua_ung_vien(nguon, dung):
    assert _khop(nguon, dung) is not None


def test_gioi_tu_in_mo_doan_doi_tuong():
    nguon = "Lenient versus strict rate control in patients with atrial fibrillation."
    assert _khop(nguon, "Lenient versus strict blood pressure targets for older adults with hypertension.") is None
    assert _khop(nguon, "Strict rate control in permanent atrial fibrillation: a randomised trial.") is not None


def test_dau_cham_ket_thuc_doan_doi_tuong():
    nguon = "Exercise for knee osteoarthritis. Strength training trial."
    assert T.tu_neo_chu_de(nguon) == frozenset({"knee", "osteoarthritis"})
    assert _khop(nguon, "Strength training for patellar tendinopathy.") is None


def test_nhan_truoc_dau_hai_cham_la_neo_khi_gioi_tu_dung_sau():
    nguon = "Gout: febuxostat for patients with cardiovascular disease."
    assert {"gout", "cardiovascular"} <= T.tu_neo_chu_de(nguon)
    assert _khop(nguon, "Febuxostat and gout flares: a systematic review.") is not None


def test_doan_toan_tu_chung_thi_lui_ve_ca_tieu_de():
    assert T.tu_neo_chu_de("Cancer cachexia in adult patients: ESMO Clinical Practice Guidelines.") == \
        frozenset({"cancer", "cachexia"})
    assert _khop("Cancer cachexia in adult patients: ESMO Clinical Practice Guidelines.",
                 "SEOM clinical guidelines for cancer anorexia-cachexia syndrome (2023).") is not None
    neo = T.tu_neo_chu_de("2013 ETA Guideline: Management of Subclinical Hypothyroidism.")
    assert "eta" not in neo and {"subclinical", "hypothyroidism"} <= neo
    assert T.tu_neo_chu_de("") == frozenset()
    # tiêu đề vắng ⇒ không đòi neo, luật cũ giữ nguyên
    assert T.khop_chu_de(T.tu_khoa_en("Gabapentin fibromyalgia"), "Gabapentin in fibromyalgia") == ("fibromyalgia", "gabapentin")


def test_viet_tat_benh_va_chinh_ta_chi_dung_khi_so_khop():
    nguon = "Salmeterol and fluticasone propionate and survival in chronic obstructive pulmonary disease."
    assert _khop(nguon, "Budesonide/formoterol vs. salmeterol/fluticasone in COPD: a systematic review.") is not None
    assert {"obstructive", "sleep", "apnea"} <= T.tu_khoa_en("Positional therapy for OSA")
    assert "apnea" in T.tu_khoa_en("Positional therapy for obstructive sleep apnoea")
    c = T.cau_tim("Inhaled corticosteroids in COPD.", 2020)
    assert "copd[tiab]" in c and "obstructive" not in c, "câu tìm PubMed không đổi — mở rộng chỉ để so khớp"


# ───────────────────────────── mạng GIẢ ─────────────────────────────
class Mang:
    """NCBI giả: elink trả danh sách cố định, esummary trả đúng các id được hỏi (tách từ URL); ghi mọi URL."""

    def __init__(self, lien_ket, ban_ghi, hong_esummary_lan=None):
        self.lien_ket, self.ban_ghi, self.goi, self.hong = lien_ket, ban_ghi, [], set(hong_esummary_lan or ())

    def __call__(self, url, cho=25):
        self.goi.append(url)
        if "elink.fcgi" in url:
            return {"linksets": [{"linksetdbs": [{"links": [int(x) for x in self.lien_ket]}]}]}
        if "esummary.fcgi" in url:
            lan = sum("esummary.fcgi" in u for u in self.goi)
            if lan in self.hong:
                return None
            ids = re.search(r"[?&]id=([\d,]+)", url).group(1).split(",")
            return {"result": {"uids": ids, **{i: self.ban_ghi[i] for i in ids if i in self.ban_ghi}}}
        return None


NGUON_COPD = "Salmeterol and fluticasone propionate and survival in chronic obstructive pulmonary disease."
TIEU_DE_CD007891 = ("Combination inhaled steroid and long-acting beta2-agonist versus tiotropium for chronic obstructive "
                    "pulmonary disease.")


def _cochrane(pmid, ngay, pub, cap_nhat=None, ban_cu=None):
    refs = []
    if cap_nhat:
        refs.append({"refsource": "Cochrane Database Syst Rev. CD007891. doi: 10.1002/14651858.CD007891.pub%d." % (pub + 1),
                     "reftype": "Update in", "pmid": int(cap_nhat), "note": ""})
    if ban_cu:
        refs.append({"refsource": "Cochrane Database Syst Rev. CD007891. doi: 10.1002/14651858.CD007891.pub%d." % (pub - 1),
                     "reftype": "Update of", "pmid": int(ban_cu), "note": ""})
    return {"uid": pmid, "pubdate": ngay, "title": TIEU_DE_CD007891, "source": "Cochrane Database Syst Rev",
            "pubtype": ["Journal Article", "Systematic Review"], "references": refs,
            "articleids": [{"idtype": "doi", "idtypen": 3, "value": "10.1002/14651858.CD007891.pub%d" % pub}]}


PUB2 = _cochrane("20464758", "2010 May 12", 2, cap_nhat="23728670")
PUB3 = _cochrane("23728670", "2013 May 31", 3, ban_cu="20464758")


def _tong_quan(mang):
    return T.lien_ket_moi_hon("17314337", "tong_quan", 2007, T.tu_khoa_en(NGUON_COPD), goi=mang, tieu_de_goc=NGUON_COPD)


# ───────────────────────────── (2) bản bị thay ─────────────────────────────
def test_ban_cap_nhat_doc_dung_khuon_references_that():
    assert T.ban_cap_nhat(PUB2) == ["23728670"]
    assert T.ban_cap_nhat(PUB3) == [], "«Update of» là trỏ NGƯỢC về bản cũ, không phải bản cập nhật"
    assert T.ban_cap_nhat({"references": [{"reftype": "UpdateIn", "pmid": "5"}, {"reftype": "Erratum in", "pmid": 6}]}) == ["5"]
    assert T.ban_cap_nhat({}) == [] and T.ban_cap_nhat(None) == []
    assert T.khoa_cochrane("10.1002/14651858.CD007891.pub2") == ("CD007891", 2)
    assert T.khoa_cochrane("10.1002/14651858.CD007891") == ("CD007891", 1)
    assert T.khoa_cochrane("10.1016/j.x.2020.01.001") is None


def test_ban_bi_thay_doi_sang_ban_hien_hanh():
    mang = Mang(["20464758"], {"20464758": PUB2, "23728670": PUB3})
    kq = _tong_quan(mang)
    assert [u["pmid"] for u in kq["ung_vien"]] == ["23728670"]
    u = kq["ung_vien"][0]
    assert u["thay_ban_cu"] == "20464758" and u["nam"] == 2013 and u["doi"].endswith("CD007891.pub3") and "rut" not in u
    assert {"obstructive", "pulmonary"} <= set(u["khop"])
    assert kq["ban_bi_thay"] == [{"pmid": "20464758", "ban_moi": "23728670", "ly_do": "có bản cập nhật trên PubMed (Update in)"}]
    assert "thieu_ban_moi" not in kq
    assert sum("esummary.fcgi" in x for x in mang.goi) == 2 and "id=23728670" in mang.goi[-1]


def test_chuoi_cap_nhat_nhieu_buoc_toi_ban_moi_nhat():
    pub3 = _cochrane("23728670", "2013 May 31", 3, cap_nhat="30000001", ban_cu="20464758")
    pub4 = _cochrane("30000001", "2019 Jan 2", 4, ban_cu="23728670")
    kq = _tong_quan(Mang(["20464758"], {"20464758": PUB2, "23728670": pub3, "30000001": pub4}))
    assert [u["pmid"] for u in kq["ung_vien"]] == ["30000001"] and kq["ung_vien"][0]["thay_ban_cu"] == "20464758"


def test_ban_hien_hanh_da_la_ung_vien_thi_chi_bo_ban_cu_khong_goi_them():
    mang = Mang(["20464758", "23728670"], {"20464758": PUB2, "23728670": PUB3})
    kq = _tong_quan(mang)
    assert [u["pmid"] for u in kq["ung_vien"]] == ["23728670"] and "thay_ban_cu" not in kq["ung_vien"][0]
    assert [b["pmid"] for b in kq["ban_bi_thay"]] == ["20464758"]
    assert sum("esummary.fcgi" in x for x in mang.goi) == 1


def test_khong_lay_duoc_ban_moi_thi_bo_ban_cu_va_bao_thieu():
    kq = _tong_quan(Mang(["20464758"], {"20464758": PUB2, "23728670": PUB3}, hong_esummary_lan={2}))
    assert kq["ung_vien"] == [] and kq["thieu_ban_moi"] is True
    assert kq["ban_bi_thay"][0]["pmid"] == "20464758" and kq["ban_bi_thay"][0]["ban_moi"] == "23728670"
    # qua tim_mot_nguon: phần lỗi nói ra; không còn ứng viên nào ⇒ «không đo được», KHÔNG BAO GIỜ «không có bài mới»
    rec = T.tim_mot_nguon("17314337", 2007, NGUON_COPD, ham_lk=lambda p, t, n, tk, tieu_de_goc="": kq if t == "tong_quan"
                          else {"ung_vien": [], "so_lac": 0})
    assert rec["do_duoc"] is False and "bản cập nhật" in rec["ly_do"]
    assert rec["ban_bi_thay"][0]["pmid"] == "20464758" and rec["ung_vien"] == []


def test_hai_ban_cochrane_cung_ma_giu_pub_cao_nhat_xuyen_tuyen():
    cu = {"pmid": "20464758", "nam": 2010, "tieu_de": "t", "tap_chi": "c", "loai": "Tổng quan hệ thống", "khop": ["x"],
          "doi": "10.1002/14651858.CD007891.pub2"}
    moi = dict(cu, pmid="23728670", nam=2013, doi="10.1002/14651858.CD007891.pub3")
    khac = dict(cu, pmid="1", doi="10.1056/NEJMoa1")

    def lk(pmid, tuyen, nam, tk, tieu_de_goc=""):
        return {"ung_vien": {"tong_quan": [cu, khac], "tu_khoa": [moi], "rct": []}[tuyen], "so_lac": 0}
    rec = T.tim_mot_nguon("17314337", 2007, NGUON_COPD, ham_lk=lk)
    assert [u["pmid"] for u in rec["ung_vien"]] == ["1", "23728670"]
    assert rec["ban_bi_thay"][0]["pmid"] == "20464758" and rec["ban_bi_thay"][0]["ban_moi"] == "23728670"
    assert rec["do_duoc"] is True and "ly_do" not in rec


def test_lien_ket_loc_lac_chu_de_qua_neo_va_dem_so_lac():
    ban_ghi = {
        "38483067": {"pubdate": "2024", "pubtype": ["Systematic Review"], "title": "Antibiotic prophylaxis for leptospirosis.",
                     "references": []},
        "35972680": {"pubdate": "2023", "pubtype": ["Systematic Review"], "references": [],
                     "title": "Antibiotic prophylaxis before dental procedures to prevent infective endocarditis: a systematic review."},
    }
    mang = Mang(["38483067", "35972680"], ban_ghi)
    kq = T.lien_ket_moi_hon("35536541", "tong_quan", 2022, T.tu_khoa_en(VNTMNK), goi=mang, tieu_de_goc=VNTMNK)
    assert [u["pmid"] for u in kq["ung_vien"]] == ["35972680"] and kq["so_lac"] == 1
    assert "ban_bi_thay" not in kq and sum("esummary.fcgi" in x for x in mang.goi) == 1
