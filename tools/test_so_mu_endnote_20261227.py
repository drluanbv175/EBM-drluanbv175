# -*- coding: utf-8 -*-
"""Số mũ trong EndNote (27/12/2026, bác sĩ: «số chú thích hoặc số mũ đôi phải đúng chuẩn định dạng») — `tools/so_mu_endnote.py`.

Ngoại tuyến hoàn toàn: chữ của bài TỰ SOẠN theo đúng khuôn PubMed và Europe PMC, EndNote là đối tượng giả, sao lưu là hàm giả, thư viện là tệp sqlite tạm.
"""
from __future__ import annotations

import contextlib
import importlib.util
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(tep: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


E = _nap("so_mu_endnote.py", "_so_mu_endnote_thu")
N = _nap("nap_endnote_chu_de.py", "_nap_so_mu_thu")
T = _nap("tom_tat_endnote_vi.py", "_ttv_so_mu_thu")


# ── 1. chuẩn chữ ───────────────────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize(("vao", "ra"), [
    ("eGFR < 15 mL/min/1.73 m(2) (P = 0.2)", "eGFR < 15 mL/min/1.73 m² (P = 0.2)"),
    ("84.2 mug/m(3); 2.3 cm(2)", "84.2 mug/m³; 2.3 cm²"),
    ("I(2) = 0%, Tau(2) = 0.07, Chi(2) test, r(2) 9.3%", "I² = 0%, Tau² = 0.07, Chi² test, r² 9.3%"),
    ("(T(2) = 0.07; I(2) = 70%)", "(T² = 0.07; I² = 70%)"),
    ("free T(4), and total T(3)", "free T4, and total T3"),
    ("p = 1.03 x 10(-4)), p < 5 x 10(-8)", "p = 1.03 x 10⁻⁴), p < 5 x 10⁻⁸"),
    ("< 1.2 x 10(9)/L; dose 2 x 10(6), P < 10(-4)", "< 1.2 x 10⁹/L; dose 2 x 10⁶, P < 10⁻⁴"),
    ("(10(2) or 10(3) or 10(5) CFU/ml)", "(10² or 10³ or 10⁵ CFU/ml)"),
    ("mg.kg(-1) once, 0.23 units x kg(-1) x day(-1), [mg per milliliter](-1) per year", "mg.kg⁻¹ once, 0.23 units x kg⁻¹ x day⁻¹, [mg per milliliter]⁻¹ per year"),
    ("Na(+), Ca(2+), HCO(3)(-)", "Na⁺, Ca²⁺, HCO3⁻"),
    ("FEV(1), HbA(1c), PtcCO(2)/PaCO(2), SpO(2), cm H(2)O, O(2)O(3)", "FEV1, HbA1c, PtcCO2/PaCO2, SpO2, cm H2O, O2O3"),
    ("CHA(2)DS(2)-VASc, CHADS(2), the ABCD(2) score, P2Y(12), 5-HT(1F)", "CHA2DS2-VASc, CHADS2, the ABCD² score, P2Y12, 5-HT1F"),
    ("beta(2)-agonist, alpha(2)-delta, V(2)-receptor, MT(1) và MT(2), Q(max), IC(025)", "beta2-agonist, alpha2-delta, V2-receptor, MT1 và MT2, Qmax, IC025"),
    ("prostaglandin E(2) and vitamin B(12) in the 10(th) week", "prostaglandin E2 and vitamin B12 in the 10th week"),
    ("30 kg/m2, 50 × 109/L, I2 = 45%", "30 kg/m², 50 × 10⁹/L, I² = 45%"),
])
def test_dang_dung(vao, ra):
    assert E.chuan(vao) == ra
    assert E.chuan(ra) == ra, "chạy lại không đổi gì thêm"
    assert E.cung_chu(vao, ra), "không thêm, không bớt chữ hay số"


@pytest.mark.parametrize("chu", [
    "HBsAg(+), anti-HBc(+), S(+)-ketamine, HINTS(+), DWI(+)/FLAIR", "Neurology. 2024;16(10):775-90", "Cochrane 2016;7(7):CD011694", "Vol. 10(7): 545–557",
    "t(26) = - 1.18, chi(5)(2) = 66.7, Q(5) = 6.73, T(3) = 2.1", "Lp(a), factor(s), 501(c)(3)", "WHO(2), class I(2), 4(m)/thời gian(s)", "điểm (-1); eo ≥1 (-4)",
    "DOI: 10.1016/S0140-6736(22)01429-5", "https://x.org/m(2)/I(2)", "prostaglandin I(2)", "T(2)-weighted MRI", ""])
def test_giu_nguyen(chu):
    assert E.chuan(chu) == chu


# ── 2. số mũ lấy theo bản PubMed ─────────────────────────────────────────────────────────────────────────────────────

def _pubmed(than: str) -> str:
    """Chữ abstract như công cụ nạp đọc từ XML của PubMed."""
    return N._chu(ET.fromstring(f"<AbstractText>{than}</AbstractText>"))


@pytest.mark.parametrize(("co", "xml", "ra"), [
    # khoảng trắng do bản nạp cũ thay thẻ bằng dấu cách
    ("Background HbA 1c , FEV 1 . Count 10 9 /L in H. pylori .", "BACKGROUND: HbA<sub>1c</sub>, FEV<sub>1</sub>. Count 10<sup>9</sup>/L in <i>H. pylori</i>.",
     "Background HbA1c, FEV1. Count 10⁹/L in H. pylori."),
    ("urea breath test- 13 C, ( 57 Fe)-labelled, β 2 -agonist", "urea breath test-<sup>13</sup>C, (<sup>57</sup>Fe)-labelled, β<sub>2</sub>-agonist",
     "urea breath test-¹³C, (⁵⁷Fe)-labelled, β2-agonist"),
    ("( n = 3; P =0.010), H + /K + pump", "(<i>n</i> = 3; <i>P</i>=0.010), H<sup>+</sup>/K<sup>+</sup> pump", "(n = 3; P=0.010), H⁺/K⁺ pump"),
    # số chú thích, số mũ mà bảng mẫu không đoán được
    ("risk of dementia1-5. Side effects6-9. Load 104 copies", "risk of dementia<sup>1-5</sup>. Side effects<sup>6-9</sup>. Load 10<sup>4</sup> copies",
     "risk of dementia¹⁻⁵. Side effects⁶⁻⁹. Load 10⁴ copies"),
    ("(χ22=13.7; the -α3.7 deletion", "(χ<sup>2</sup>₂=13.7; the -α<sup>3.7</sup> deletion", "(χ²₂=13.7; the -α³·⁷ deletion"),
    # chỉ số dưới bằng chữ, nhãn mục, dấu cách sau dấu chấm: giữ của bản đang có
    ("p interaction =0.02. Objectives: we", "p<sub>interaction</sub>=0.02.Objectives: we", "p interaction=0.02. Objectives: we"),
    ("aML af , I ² 5%", "aML<sub>af</sub>, I<sup>2</sup> 5%", "aML af, I² 5%"),
    ("Results ( 57 Fe)", "RESULTS: (<sup>57</sup>Fe)", "Results (⁵⁷Fe)"),
])
def test_ghep_so_mu_theo_pubmed(co, xml, ra):
    assert E.chu_dung(co, _pubmed(xml)) == (ra, "pubmed")
    assert E.chu_dung(ra, _pubmed(xml))[0] == ra, "chạy lại không đổi gì thêm"
    assert E.cung_chu(co, ra)


def test_pubmed_dinh_chu_thuong_thi_khong_dinh_theo():
    """PubMed đôi khi mất dấu cách giữa từ và số; chỉ chỉ số dưới («HbA 1c») mới được nối."""
    co = "In Phase 2 trials, Table 2, JAK2 V617F at week 4"
    assert E.chu_dung(co, _pubmed("In Phase2 trials, Table2, JAK2<sup>V617F</sup> at week4")) == (co, "")


def test_pubmed_it_so_mu_hon_thi_giu_so_mu_dang_co():
    assert E.chu_dung("index ≥30 kg/m2, 99mTc", "index ≥30 kg/m2, <x>99mTc")[0] == "index ≥30 kg/m², ⁹⁹ᵐTc"
    assert E.chu_dung("count 10⁴ copies", "count 104 copies") == ("count 10⁴ copies", "")


def test_khac_chu_voi_pubmed_thi_giu_chu_dang_co():
    """Bác sĩ sửa tay, hoặc abstract là bản dịch: không bao giờ thay bằng bản PubMed, chỉ đổi dạng ký tự."""
    co = "eGFR ≥60 mL/phút/1,73 m2; ghi chú riêng của bác sĩ; load 104"
    assert E.chu_dung(co, _pubmed("eGFR ≥60 mL/min/1.73 m<sup>2</sup>; load 10<sup>4</sup>")) == (co.replace("m2", "m²"), "mau")
    assert E.chu_dung("Load 104 copies", "") == ("Load 104 copies", ""), "không có bản PubMed: không đoán"
    assert E.chu_dung("Dose 104 copies", _pubmed("Load 10<sup>4</sup> copies")) == ("Dose 104 copies", ""), "cùng độ dài mà khác chữ vẫn là khác"


# ── 3. thư viện ─────────────────────────────────────────────────────────────────────────────────────────────────────

KHOI = f"{T.MO_DAU} Cân nhắc\n▸ BMI ≥30 kg/m2, I(2) = 45%\nPMID 1 · Toàn văn: chưa có\n{T.CHAN}"
META = {"1": {"tieu_de": "Iron isotopes in women", "tom_tat": _pubmed("RESULTS: (<sup>57</sup>Fe) at 10<sup>9</sup>/L, HbA<sub>1c</sub> 7%.")},
        "2": {"tieu_de": "JAK2 in polycythaemia", "tom_tat": "RESULTS: Nothing."},
        "3": {"tieu_de": "Khác hẳn", "tom_tat": "RESULTS: Other words."}}


def _tv(tmp_path: Path) -> list[dict]:
    """Thư viện sqlite tạm mang đúng các cột mà công cụ đọc."""
    kn = sqlite3.connect(tmp_path / "sdb.eni")
    kn.execute("create table refs (id integer primary key, title, abstract, accession_number, text_styles, trash_state)")
    kn.executemany("insert into refs values (?, ?, ?, ?, ?, ?)", [
        (11, "Iron isotopes in women", T.ghep_abstract("Results ( 57 Fe) at 10 9 /L, HbA 1c 7%.", KHOI).replace("\n", "\r"), "1", "", 0),
        (12, "<i>JAK2</i> in polycythaemia", "RESULTS: Nothing.", "2", "", 0),
        (13, "<i>Tên</i> khác PubMed", "Ghi chú của bác sĩ: BMI 30 kg/m2.", "3", "", 0),
        (14, "Không có PMID, I2 = 45%", None, "WOS:000123", "", 0),
        (15, "Ô có chữ đậm", "Đậm: 30 kg/m2", "", '<record><field id="18"><run face="bold" start="0" /></field></record>', 0),
        (16, "Trong thùng rác 30 kg/m2", "30 kg/m2", "", "", 1),
        (17, "Khối hỏng", f"{T.MO_DAU} mất dấu phân cách, 30 kg/m2", "", "", 0)])
    kn.commit()
    kn.close()

    class _SK:
        @staticmethod
        @contextlib.contextmanager
        def ban_sao_csdl(_tv):
            k = sqlite3.connect(tmp_path / "sdb.eni")
            try:
                yield k
            finally:
                k.close()
    return E.doc_ban_ghi(_SK, tmp_path)


def test_do_thu_vien(tmp_path):
    ds = _tv(tmp_path)
    assert [b["rec"] for b in ds] == [11, 12, 13, 14, 15, 17], "bỏ bản ghi trong thùng rác"
    bc = E.do_thu_vien(ds, META, N, T)
    sua = {(x["rec"], x["o"]): x for x in bc["sua"]}
    assert set(sua) == {(11, "Abstract"), (12, "Title"), (13, "Abstract"), (14, "Title"), (17, "Abstract")}
    moi = sua[11, "Abstract"]["moi"]
    assert T.tach_goc(moi) == "Results (⁵⁷Fe) at 10⁹/L, HbA1c 7%." and sua[11, "Abstract"]["cach"] == "pubmed"
    assert "BMI ≥30 kg/m², I² = 45%" in moi and moi.count(T.PHAN_CACH) == 1 and moi.startswith(T.MO_DAU)
    assert sua[12, "Title"]["moi"] == "JAK2 in polycythaemia" and sua[12, "Title"]["cach"] == "the"
    assert sua[13, "Abstract"]["moi"] == "Ghi chú của bác sĩ: BMI 30 kg/m²." and sua[13, "Abstract"]["cach"] == "mau"
    assert (13, "Title") not in sua, "tên bỏ thẻ xong mà khác chữ với PubMed thì không tự sửa"
    assert sua[17, "Abstract"]["moi"].endswith("30 kg/m²"), "khối mất dấu phân cách: chỉ đổi dạng ký tự"
    assert [x["rec"] for x in bc["co_kieu"]] == [15], "ô có chữ đậm riêng: chỉ báo, không ghi"
    assert bc["co_pmid"] == 3 and bc["doi_chieu"] == 3


class _EndNoteGia:
    thu_vien = Path("/khong-ton-tai/tv.enl")

    def __init__(self, ds: list[dict]):
        self.o = {(b["rec"], o): b[o] for b in ds for o in ("Title", "Abstract")}
        self.nhat_ky: list[str] = []

    @staticmethod
    def _rec(ma: str) -> int:
        m = re.fullmatch(r'<RecordID database="7" recNum="(\d+)" />', ma)
        assert m, ma
        return int(m[1])

    def so_csdl(self):
        return "7"

    def doc_truong(self, ids, truong):
        self.nhat_ky.append(f"đọc {truong}")
        return {m: self.o[self._rec(m), truong] for m in ids}

    def ghi_truong(self, cap, truong):
        self.nhat_ky.append(f"ghi {truong} {len(cap)}")
        for m, gt in cap:
            self.o[self._rec(m), truong] = gt.replace("\n", "\r")
        return {m: "" for m, _ in cap}


def test_ghi_sao_luu_truoc_roi_chay_lai_khong_con_gi(tmp_path):
    ds = _tv(tmp_path)
    en = _EndNoteGia(ds)
    kq = E.ghi(en, E.do_thu_vien(ds, META, N, T)["sua"], T, sao_luu=lambda: (en.nhat_ky.append("sao lưu"), "/sao-luu/x")[1])
    assert kq["da_sua"] == 5 and not kq["loi"] and kq["sao_luu"] == "/sao-luu/x"
    assert en.nhat_ky == ["sao lưu", "đọc Title", "ghi Title 2", "đọc Abstract", "ghi Abstract 3"]
    sau = [dict(b, Title=en.o[b["rec"], "Title"], Abstract=en.o[b["rec"], "Abstract"]) for b in ds]
    assert E.do_thu_vien(sau, META, N, T)["sua"] == [], "chạy lại không còn ô nào"


def test_ghi_bo_qua_o_da_doi_tu_luc_do(tmp_path):
    ds = _tv(tmp_path)
    en = _EndNoteGia(ds)
    en.o[13, "Abstract"] += " Bác sĩ vừa gõ thêm."
    kq = E.ghi(en, E.do_thu_vien(ds, META, N, T)["sua"], T, sao_luu=lambda: "x")
    assert kq["da_sua"] == 4 and len(kq["loi"]) == 1 and "bản ghi 13" in kq["loi"][0]
    assert en.o[13, "Abstract"].endswith("30 kg/m2. Bác sĩ vừa gõ thêm."), "không ghi đè chữ bác sĩ vừa gõ"


def test_sao_luu_hong_thi_khong_ghi_gi(tmp_path):
    ds = _tv(tmp_path)
    en = _EndNoteGia(ds)

    def hong():
        raise OSError("không thấy sdb.eni")
    with pytest.raises(OSError):
        E.ghi(en, E.do_thu_vien(ds, META, N, T)["sua"], T, sao_luu=hong)
    assert en.nhat_ky == []


def test_chay_lenh_ngoai_may_mac_khong_ghi(tmp_path, monkeypatch, capsys):
    """Lệnh chạy khô: mã 1 khi còn ô cần sửa; mất mạng ⇒ mã 2 «không đo được», không bao giờ «sạch»; dưới pytest không điều khiển EndNote thật."""
    ds = _tv(tmp_path)
    monkeypatch.setattr(E, "doc_ban_ghi", lambda _sk, _tv, pmids=None: [b for b in ds if pmids is None or b["pmid"] in pmids])
    sk, nap = E._nap("_sk_so_mu", "endnote_suc_khoe.py"), E._nap("_nap_so_mu", "nap_endnote_chu_de.py")
    monkeypatch.setattr(sk, "thu_vien_cau_hinh", lambda: Path("/khong-ton-tai/tv.enl"))
    monkeypatch.setattr(nap, "lay_pubmed", lambda pmids: {p: META[p] for p in pmids})
    assert E.main(["--json"]) == E.MA_CON_VIEC
    ra = capsys.readouterr().out
    assert "Chạy khô, chưa ghi gì" in ra and len(json.loads(ra[ra.index("\n{") + 1:])["sua"]) == 5
    assert E.main(["--pmid", "2", "--khong-mang"]) == E.MA_CON_VIEC and "1 bản ghi" in capsys.readouterr().out
    monkeypatch.setattr(nap, "doc_cau_hinh", lambda: {"ung_dung": "EndNote 2025", "thu_vien": "/khong-ton-tai/tv.enl"})
    assert E.main(["--ap-dung"]) == E.MA_CON_VIEC and "Dừng ghi" in capsys.readouterr().out

    def mat_mang(_pmids):
        raise RuntimeError("không tải được sau 3 lần")
    monkeypatch.setattr(nap, "lay_pubmed", mat_mang)
    assert E.main([]) == E.MA_KHONG_DO and "Không đo được" in capsys.readouterr().out
    assert E.main(["--khong-mang"]) == E.MA_CON_VIEC, "không cần mạng thì vẫn đo được phần theo mẫu"


# ── 4. đường ghi: lượt sau không đưa chữ viết dính trở lại ───────────────────────────────────────────────────────────────

def test_nap_bai_cu_cua_pubmed_ra_dung_dang():
    xml = ("<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>5</PMID><Article><Journal><JournalIssue/></Journal>"
           "<ArticleTitle>FEV(1) and I(2)=5%</ArticleTitle><Abstract><AbstractText>GFR 60 ml/min/1.73 m(2), HbA(1c).</AbstractText></Abstract>"
           "</Article></MedlineCitation></PubmedArticle></PubmedArticleSet>")
    m = N.phan_tich_pubmed_xml(xml.encode())["5"]
    assert (m["tieu_de"], m["tom_tat"]) == ("FEV1 and I²=5%", "GFR 60 ml/min/1.73 m², HbA1c.")
    assert N._bo_the_html("<scp>TMD</scp> at 1.73 m(2)") == "TMD at 1.73 m²"


def test_khoi_tieng_viet_ra_dung_dang_du_kho_tom_tat_viet_dinh():
    tt = {"P": "BMI ≥30 kg/m2, PaCO(2) cao", "ket_qua": "I(2) = 45%; tiểu cầu 50 × 109/L"}
    khoi = T.khoi_thu_vien("PMID 1", tt, None)
    assert "BMI ≥30 kg/m², PaCO2 cao" in khoi and "I² = 45%; tiểu cầu 50 × 10⁹/L" in khoi
    nc = {"dashboard": "D.html", "ngay": "", "chu_de": "Béo phì BMI ≥30 kg/m2", "muc": "ITEM-01", "tieu_de": "Đích 30 kg/m2", "vai": "tham_khao",
          "tham_khao": "x", "nguon_chinh": "PMID 2"}
    assert "m2" not in T.khoi_tieng_viet({"pmid": "1", "doi": None, "ngu_canh": [nc]}, None, tt)


def test_ban_ghi_tong_hop_chu_de_ra_dung_dang():
    """DATA của dashboard giữ chữ gõ tay; bản ghi tổng hợp trong EndNote thì in đúng dạng."""
    th = _nap("trich_dan_tong_hop_chu_de.py", "_th_so_mu_thu")
    data = {"meta": {"question": "Béo phì BMI ≥30 kg/m2"}, "summary": {"doNow": ["Tiểu cầu <50 × 109/L: ngừng thuốc"]}, "items": []}
    nd = th.dung_noi_dung(data, Path("WebDashboard_X_20261227.html"), xac_minh=True, so_trich_dan=0)
    assert nd["tieu_de"].endswith("BMI ≥30 kg/m²") and "<50 × 10⁹/L" in nd["tom_tat"] and "kg/m2" not in nd["tom_tat"]


def test_chot_so_khong_tu_choi_nham_sau_khi_abstract_dung_dang():
    """Bốn bản tóm tắt thật từng bị từ chối nhầm khi abstract đổi «54 Fe», «10 12 /L» thành «⁵⁴Fe», «10¹²/L»."""
    goc = "Iron (⁵⁴Fe, ⁵⁷Fe) at 3.6 ×10¹²/L; dose 5 mg kg⁻¹; HR 0.85²⁰"
    assert T.so_khong_khop({"ket_qua": "Sắt 54Fe, 57Fe; 3.6 ×10 12/L; liều 5 mg kg(-1); HR 0.85"}, goc) == []
    assert T.so_khong_khop({"ket_qua": "HR 0.8520, sắt 58Fe"}, goc) == ["0.8520", "58"], "số không có trong bài vẫn bị bắt"
