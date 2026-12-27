# -*- coding: utf-8 -*-
"""Các công cụ của hệ chứng cứ dùng đúng bộ đọc giữ số mũ, số chú thích (27/12/2026).

`tools/test_so_mu_20261227.py` thử riêng bộ đọc. Tệp này thử nơi gọi: số chú thích không lọt vào phép so số, kết quả gọi API đã trả phí vẫn
dùng được sau khi đổi cách rút chữ, và trang do hệ sinh ra hiện số mũ đúng dạng.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))


def _nap(ten: str, duong=None):
    duong = duong or TOOLS / (ten + ".py")
    khoa = "_smcc_" + ten
    if khoa not in sys.modules:
        sp = importlib.util.spec_from_file_location(khoa, str(duong))
        m = importlib.util.module_from_spec(sp)
        sys.modules[khoa] = m
        sp.loader.exec_module(m)
    return sys.modules[khoa]


# ───────────────────────────── nạp EndNote, so tên bài, so cụm điều kiện ─────────────────────────────
def test_nap_endnote_giu_so_mu_o_ca_ba_nguon():
    N = _nap("nap_endnote_chu_de")
    xml = ("<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID><Article><ArticleTitle>Use of <sup>18</sup>F-FDG in <i>sepsis</i>.</ArticleTitle>"
           "<Abstract><AbstractText>Below 50 × 10<sup>9</sup>/L, eGFR &lt;60 mL/min/1.73 m2.</AbstractText></Abstract></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>")
    pm = N.phan_tich_pubmed_xml(xml.encode("utf-8"))["1"]
    assert pm["tieu_de"] == "Use of ¹⁸F-FDG in sepsis." and pm["tom_tat"] == "Below 50 × 10⁹/L, eGFR <60 mL/min/1.73 m²."
    ep = N.phan_tich_europepmc({"resultList": {"result": [{"pmid": "2", "title": "Use of &lt;sup&gt;18&lt;/sup&gt;F-FDG",
                                                          "abstractText": "<h4>Results</h4>50 × 10<sup>9</sup>/L; BMI 30 kg/m2"}]}})["2"]
    assert ep["tieu_de"] == "Use of ¹⁸F-FDG" and ep["tom_tat"] == "Results 50 × 10⁹/L; BMI 30 kg/m²"
    cr = N.phan_tich_crossref({"message": {"title": ["Imaging with <sup>68</sup>Ga in <i>vivo</i>, a review"], "DOI": "10.1/x"}})
    assert cr["tieu_de"] == "Imaging with ⁶⁸Ga in vivo, a review"


def test_ten_bai_khi_ra_kho_toan_van():
    assert _nap("ra_dinh_danh_kho_toan_van")._sach("Nursing Home Residents<sup>1</sup>, BMI &gt;30 kg/m2.") == "Nursing Home Residents¹, BMI >30 kg/m²"


def test_cum_dieu_kien_van_khop_khi_san_pham_in_dung_so_mu():
    K = _nap("kiem_cheo_ngu_nghia")
    cum = K.trich_cum_dieu_kien("Giảm liều khi mức lọc cầu thận dưới 45 mL/phút/1,73 m2; ngừng nếu tiểu cầu dưới 50 × 10^9/L")
    ban_in = K.chuan_hoa("<p>Giảm liều khi mức lọc cầu thận dưới 45 mL/phút/1,73 m²; ngừng nếu tiểu cầu dưới 50 × 10<sup>9</sup>/L</p>")
    assert len(cum) == 2 and all(c in ban_in for c in cum), cum


# ───────────────────────────── so số: số chú thích không phải số liệu ─────────────────────────────
def test_cong_dieu_phoi_so_so():
    C = _nap("cong_dieu_phoi_chung_cu")
    nguon = C.so_cua_nguon("hazard ratio 0.85²⁰ in 187²¹ patients, platelets 50 × 10⁹/L, eGFR <60 mL/min/1.73 m²")
    assert C.so_thieu("Tỷ số nguy cơ 0,85 ở 187 người bệnh; tiểu cầu 50 × 10⁹/L; mức lọc cầu thận dưới 60 mL/phút/1,73 m²", nguon) == []
    assert C.so_thieu("Tỷ số nguy cơ 0,8520 ở 18721 người bệnh", nguon) == ["0,8520", "18721"]
    assert C.so_thieu("Tỷ số nguy cơ 0,85²⁰ ở 187²¹ người bệnh", nguon) == [], "câu trình có số chú thích thì vẫn so đúng số"


def test_tom_tat_word_so_so():
    T = _nap("tom_tat_chung_cu_word")
    assert T.cac_so("HR 0.85²⁰, 50 × 10⁹/L") == T.cac_so("HR 0.85, 50 × 109/L")
    assert "0.8520" not in T.cac_so("HR 0.85²⁰")


def test_tom_tat_endnote_so_so():
    V = _nap("tom_tat_endnote_vi")
    khoa = V.NHAN_TOM_TAT[0][0]
    goc = "Hazard ratio 0.85²⁰ in 187²¹ patients with platelets below 50 × 10⁹/L"
    assert V.so_khong_khop({khoa: "Tỷ số nguy cơ 0.85 ở 187 người bệnh, tiểu cầu dưới 50 × 10⁹/L"}, goc) == []      # tóm tắt chép số đúng như bài
    assert V.so_khong_khop({khoa: "Tỷ số nguy cơ 0.8520 ở 18720 người bệnh"}, goc) == ["0.8520", "18720"]


def test_tham_dinh_trong_phien_tim_so_khi_bai_co_so_chu_thich():
    P = _nap("tham_dinh_trong_phien")
    vb = P.van_ban_de_kiem("Death occurred in 187²⁰ patients, hazard ratio 0.85²¹ overall.")
    assert P.so_co_trong(187, vb) and P.so_co_trong(0.85, vb)


def test_doi_chieu_con_so_khong_lay_109_lam_so_lieu():
    """Tóm tắt PubMed bản chữ thuần viết «× 109/L»: 109 không phải số liệu của bài, cũng không phải số phải có trong bài."""
    D = _nap("doi_chieu_con_so")
    assert D.chuan_goc("50 × 109/L; 0·72") == "50 × 10⁹/L; 0.72"
    assert [x[0] for x in D.so_cua("Tiểu cầu dưới 50 × 109/L, tỷ số 0,85²⁰")] == ["50", "0,85"]


def test_ket_luan_abstract_tach_cau_sau_so_chu_thich():
    D = _nap("dat_canh_chung_cu_moi")
    xml = ("<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID Version=\"1\">1</PMID><Abstract><AbstractText>First.<sup>3</sup> "
           "Platelets fell below 50 × 10<sup>9</sup>/L. Use the drug.</AbstractText></Abstract></MedlineCitation></PubmedArticle></PubmedArticleSet>")
    ra = D._ket_luan_tu_abstract(xml, "1")
    assert "50 × 10⁹/L. Use the drug." in ra and "First" not in ra


# ───────────────────────────── nguồn đọc từ trang mạng, kho toàn văn, PubMed ─────────────────────────────
TRANG = "<html><head><title>T</title></head><body><h1>Results</h1><p>Platelets below 50 × 10<sup>9</sup>/L.<sup>12</sup> Stop the drug.</p></body></html>"


def test_trang_nguon_chinh_thuc():
    assert "50 × 10⁹/L.¹² Stop" in _nap("doc_nguon_chinh_thuc").boc_chu(TRANG)[1]


def test_kho_tim_kiem_toan_van(tmp_path):
    R = _nap("rag_toan_van")
    (tmp_path / "a.xml").write_text(XML, encoding="utf-8")
    (tmp_path / "a.html").write_text(TRANG, encoding="utf-8")
    assert "50 × 10⁹/L in 187²⁰ of" in R.van_ban_tep(tmp_path / "a.xml")
    assert re.search(r"50 × 10⁹/L\.\s?¹² Stop", R.van_ban_tep(tmp_path / "a.html"))


def test_doan_trang_mang_gui_mo_hinh():
    K = _nap("kiem_ngu_nghia_api")
    trang = "<p>%s</p>" % ("Platelets fell below 50 × 10<sup>9</sup>/L in patients given the drug during the whole follow-up period. " * 3)
    assert "50 × 10⁹/L" in " ".join(K._doan_html(trang)) and "50 × 10 9 /L" in " ".join(K._doan_html(trang, cu=True))


def test_doc_sau_tach_cau_sau_so_chu_thich(tmp_path):
    D = _nap("doc_sau_toan_van")
    hai_cau = "The hazard ratio for death was 0.85 (95% CI 0.75 to 0.96) with the drug.¹² Platelets fell below 50 × 10⁹/L in 187 of 900 patients (P = 0.03)."
    assert len(D._cau_hieu_so([hai_cau])) == 2, "số chú thích đứng giữa hai câu không được dính hai câu làm một"
    f = tmp_path / "PMC1.xml"
    f.write_text(XML.replace("Platelets", "Registered as NCT01234567<sup>20</sup>. Platelets"), encoding="utf-8")
    bai = D._mot_bai(f)
    chu = json.dumps(bai, ensure_ascii=False, default=str)
    assert "50 × 10⁹/L in 187²⁰ of" in chu and "109/L" not in chu and bai["dang_ky"] == ["NCT01234567"]


def test_ba_noi_doc_tung_doan_xet_kieu_trich_dan_cua_ca_bai(tmp_path):
    bai = ("<article><body><sec><title>Results</title><p>Bleeding fell in 187 of 900.<xref ref-type='bibr'>1</xref></p><p>The scale was valid in RA "
           "<xref ref-type='bibr'>22</xref>. " + "Rates did not differ. " * 400 + "</p></sec></body></article>")
    f = tmp_path / "PMID-1_PMC1.xml"
    f.write_text(bai, encoding="utf-8")
    for chu in (_nap("doc_sau_toan_van")._mot_bai(f)["ket_qua"][1], _nap("kiem_ngu_nghia_api")._doan_xml(bai)[-1], _nap("dieu_phoi_chung_cu").chu_toan_van_mo(tmp_path, "1")):
        assert "valid in RA²². Rates" in chu


def test_tom_tat_pubmed_chu_thuan(monkeypatch):
    T = _nap("tra_dinh_danh")
    monkeypatch.setattr(T, "_tai", lambda u, *a, **k: "1. J. 2020.\n\nPlatelets < 50 × 109/L; I2 = 45%.\n\nPMID: 123".encode("utf-8"))
    assert "50 × 10⁹/L; I² = 45%" in T.tom_tat(["123"])["123"]


def test_hieu_so_tuyet_doi_doc_so():
    so = _nap("trich_hieu_qua_tuyet_doi").so_trong("hazard ratio 0.85²⁰ in 187²¹ patients with platelets below 50 × 10⁹/L")
    assert {0.85, 187.0, 50.0} <= so and not so & {0.852, 18721.0, 20.0, 21.0, 10.0}, "10⁹ là một đơn vị, không phải số liệu 10"


def test_so_lieu_cua_tom_tat():
    assert _nap("kiem_so_lieu")._chuan_hoa("50 × 109/L, 0·72") == "50 × 10⁹/L, 0.72"


# ───────────────────────────── phiếu xét nghiệm ─────────────────────────────
@pytest.mark.parametrize("dong, dv", [("Bạch cầu: 12.5 109/L (4.0 - 10.0)", "10⁹/L"), ("Tiểu cầu: 90 10^9/L (150 - 400)", "10⁹/L"),
                                      ("Tiểu cầu: 90 10⁹/L (150 - 400)", "10⁹/L"), ("Hồng cầu: 3.1 ×10¹²/L (4.0 - 5.5)", "×10¹²/L"),
                                      ("eGFR: 45 mL/min/1.73m2 (60 - 120)", "mL/min/1.73m²"), ("Kali: 5.8 mmol/L (3.5 - 5.0)", "mmol/L")])
def test_don_vi_tren_phieu_xet_nghiem(dong, dv):
    kq = _nap("lab_extract").parse_lab_text(dong)
    assert len(kq) == 1 and kq[0]["don_vi"] == dv and kq[0]["co"] in ("H", "L"), kq


# ───────────────────────────── kết quả API đã trả phí vẫn dùng được ─────────────────────────────
XML = ("<article><body><sec><title>Results</title><p>Platelets fell below 50 × 10<sup>9</sup>/L in 187<xref ref-type=\"bibr\">20</xref> of 900 "
       "patients given the drug during follow-up.</p></sec></body></article>")


def test_khoa_bo_dem_giu_nguyen_khi_doi_cach_rut_chu():
    K = _nap("kiem_ngu_nghia_api")
    cu, moi = K._doan_xml(XML, cu=True)[0], K._doan_xml(XML)[0]
    assert "50 × 109/L in 18720 of" in cu and "50 × 10⁹/L in 187²⁰ of" in moi
    d = K.Doan(moi)
    d.cu = cu
    muc = {"title": "T", "population": "P", "action": "A"}
    assert K.khoa_muc(muc, "tóm tắt", "m", doan=d) == K.khoa_muc(muc, "tóm tắt", "m", doan=cu) != K.khoa_muc(muc, "tóm tắt", "m", doan=moi)


def test_kiem_lai_tren_dung_chu_da_gui(tmp_path):
    H = _nap("trich_hieu_qua_tuyet_doi")
    f = tmp_path / "PMC1.xml"
    f.write_text(XML, encoding="utf-8")
    cu = "\n".join(H.kna().boc_doan_toan_van(f, co_bang=True, cu=True))
    nguon = {"khoa": "k", "duong": f, "van_ban": "chữ hiện nay", "sha": "khác", "cat": False}
    assert H.dung_chu_da_gui(nguon, H.sha(cu))["van_ban"] == cu
    assert H.dung_chu_da_gui(nguon, "0" * 64) is None and H.dung_chu_da_gui(nguon, "khác") is nguon


def test_luot_goi_api_cu_kiem_tren_dung_chu_da_gui(tmp_path, monkeypatch):
    """Lượt gọi trước 27/12/2026 gửi chữ rút theo cách cũ: kết quả đã trả phí không bị bỏ vì hệ đổi cách rút chữ."""
    A = _nap("hoan_thien_api")
    f = tmp_path / "PMC1.xml"
    f.write_text(XML, encoding="utf-8")
    cu, _cat = A.T()._cat_tran("\n".join(A.T().kna().boc_doan_toan_van(f, co_bang=True, cu=True)))
    nguon = {"khoa": "pmid:1", "cid": "pmid_1", "loai": "nguon", "duong": f, "van_ban": A.T().van_ban_gui(f)[0], "sha": "băm mới", "cat": False}
    (tmp_path / "lo").mkdir()
    (tmp_path / "lo" / "pmid_1.txt").write_text("{}", encoding="utf-8")
    (tmp_path / "lo.json").write_text(json.dumps({"ten": "lo", "model": "m", "nguon": {"pmid_1": {"khoa": "pmid:1", "sha": A.T().sha(cu)}}}),
                                      encoding="utf-8")
    dung = []
    monkeypatch.setattr(A, "chuan_bi", lambda goc: ([nguon], []))
    monkeypatch.setattr(A, "don_vi_nguon", lambda n, *a: (dung.append(n["van_ban"]), ([], []))[1])
    kq = A.dung_don_vi(tmp_path, [tmp_path / "lo.json"], None, None, type("API", (), {"doc_json": staticmethod(json.loads)}))
    assert dung == [cu] and not kq["bao_cao"]["dem"].get("sha_lech")


# ───────────────────────────── trang do hệ sinh ra ─────────────────────────────
def _dung_dang(trang: str) -> bool:
    return "50 × 10⁹/L" in trang and "I² = 45%" in trang and "U+2070-209F" in trang


def test_bai_doc_tu_dashboard(tmp_path, monkeypatch, capsys):
    X = _nap("xuat_tong_thuat")
    monkeypatch.setattr(X, "RA_DIR", tmp_path / "ra")
    md = tmp_path / "bai.md"
    md.write_text("# Bài thử\n\nTiểu cầu dưới 50 × 109/L [1]; I2 = 45% [1]. Cần bác sĩ kiểm chứng.\n\n## Nguồn\n\n1. A. Bài. 2024. PMID 12345678\n",
                  encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["xuat_tong_thuat.py", str(md)])
    assert X.main() == 0 and _dung_dang((tmp_path / "ra" / "bai.html").read_text(encoding="utf-8")), capsys.readouterr().out


def test_trang_hom_thu(tmp_path, monkeypatch):
    H = _nap("dung_hom_thu")
    (tmp_path / "queue").mkdir()
    (tmp_path / "queue" / "tuan-2026-W52.md").write_text("# Gói tuần\n\nTiểu cầu dưới 50 × 109/L; I2 = 45%.\n", encoding="utf-8")
    monkeypatch.setattr(H, "REPO", tmp_path)
    monkeypatch.setattr(H, "RA", tmp_path / "hom-thu.html")
    monkeypatch.setattr(H, "khoi_an_toan_thuoc", lambda *a: "")
    monkeypatch.setattr(H, "khoi_viec_cho_bac_si", lambda *a: "")
    monkeypatch.setattr(sys, "argv", ["dung_hom_thu.py"])
    H.main()
    assert _dung_dang((tmp_path / "hom-thu.html").read_text(encoding="utf-8"))


def test_trang_antifacts(tmp_path, monkeypatch):
    A = _nap("build_antifacts")
    dem = {"updates": 1, "scales": 0, "research": 0, "projects": 0}
    monkeypatch.setattr(A, "build_data", lambda: {"totals": dem, "counts": {}, "projects": [],
                                                  "updates": [{"title": "Tiểu cầu dưới 50 × 109/L; I2 = 45%", "specialty": "Huyết học"}]})
    monkeypatch.setattr(A, "OUT_HTML", tmp_path / "a.html")
    A.main()
    assert '"title": "Tiểu cầu dưới 50 × 10⁹/L; I² = 45%"' in (tmp_path / "a.html").read_text(encoding="utf-8")


def test_ban_in_giu_mau_cua_word(tmp_path, monkeypatch):
    docx = pytest.importorskip("docx")
    P = _nap("docx_sang_pdf_giu_mau")
    docx.Document().save(str(tmp_path / "x.docx"))
    (tmp_path / "x.html").write_text("<html><head><style>body{font-family:'Times New Roman'}</style></head><body><p>Tiểu cầu dưới 50 × 109/L; "
                                     "I2 = 45%</p></body></html>", encoding="utf-8")

    def in_gia(lenh, **_k):
        """Trình duyệt giả: chép trang sẽ in ra tệp đích để đọc lại."""
        dich = next(x.split("=", 1)[1] for x in lenh if x.startswith("--print-to-pdf="))
        Path(dich).write_bytes(Path(lenh[-1][len("file://"):]).read_bytes())
        return type("KQ", (), {"stderr": "", "returncode": 0})()
    monkeypatch.setattr(P, "tim_trinh_duyet", lambda: "trinh-duyet")
    monkeypatch.setattr(P.subprocess, "run", in_gia)
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path / "x.docx"), "--html-co-san", str(tmp_path / "x.html"), "--ra", str(tmp_path / "x.pdf")])
    assert P.main() == 0 and _dung_dang((tmp_path / "x.pdf").read_text(encoding="utf-8"))


def test_bang_ky_hieu_cua_dashboard_lech_ban_python_thi_bao(monkeypatch, capsys):
    B = _nap("dong_bo_khoi_trinh_bay")
    assert B.khoi_ky_hieu() in B.JS.read_text(encoding="utf-8")
    monkeypatch.setattr(B, "khoi_ky_hieu", lambda: "  /* ▼ KY_HIEU ▼ */\n  /* ▲ KY_HIEU ▲ */\n")
    assert B.main([]) == 1 and "bảng ký hiệu lệch bản Python" in capsys.readouterr().out


def test_ap_khoi_vao_dashboard_da_xuat_giu_nguyen_data(tmp_path, monkeypatch, capsys):
    """Dashboard nhúng sẵn vỏ: khối đổi mà không áp lại thì trang đã xuất vẫn hiện «109/L»."""
    B = _nap("dong_bo_khoi_trinh_bay")
    dash, hub, luu = tmp_path / "EBM-Dashboards", tmp_path / "WEB_DASHBOARDS", tmp_path / "luu"
    dash.mkdir()
    hub.mkdir()
    monkeypatch.setattr(B, "DASH", [dash, hub])
    monkeypatch.setattr(B, "KHO_LUU", luu)
    monkeypatch.setattr(B, "NGOAI_GIT", [])
    khuon = B.TRONG_GIT[0].read_text(encoding="utf-8")
    cu = B.RE_JS.sub("/* ▼ EBM-TRINH-BAY-CHUAN v1 ▼ */ const TBC={}; /* ▲ EBM-TRINH-BAY-CHUAN ▲ */\n", khuon, count=1)
    cu = re.sub(r"escHtml\(TBC\.chuanKyHieu\(((?:e\.\w+(?:\|\|'[^']*')?|r))\)\)", r"escHtml(\1)", cu)
    du_lieu = 'const DATA = {meta:{question:"BMI 30 kg/m2 · escHtml(e.source)"}, items:[]};\n/* HẾT KHỐI DATA'
    cu, moi = (B.RE_DATA.sub(lambda _m: du_lieu, x, count=1) for x in (cu, khuon))
    assert cu != moi and cu.count("escHtml(e.source") > 3 and "escHtml(r)" in cu, "bản cũ dựng thử phải khác khuôn thật"
    ten = "WebDashboard_A_20261226.html"
    for d in (dash, hub):
        (d / ten).write_text(cu, encoding="utf-8", newline="\n")
    (dash / "ghi-chu.html").write_text("không phải dashboard", encoding="utf-8", newline="\n")

    assert B.main([]) == 0, "không kèm --dashboard thì không xét dashboard"
    assert B.main(["--dashboard"]) == 1 and "≠ 2 dashboard lệch khối" in capsys.readouterr().out
    assert all((d / ten).read_text(encoding="utf-8") == cu for d in (dash, hub)) and not luu.exists(), "chạy thử không được ghi"

    assert B.main(["--dashboard", "--ap-dung"]) == 0
    assert all((d / ten).read_text(encoding="utf-8") == moi for d in (dash, hub)), "sau khi áp phải trùng khuôn hiện hành, DATA giữ nguyên"
    ban_luu = sorted(p for p in luu.rglob("*") if p.is_file())
    assert [p.parent.name for p in ban_luu] == ["EBM-Dashboards", "WEB_DASHBOARDS"] and all(p.read_text(encoding="utf-8") == cu for p in ban_luu)
    assert sorted(p.name for p in dash.iterdir()) == [ten, "ghi-chu.html"], "sót tệp tạm"
    assert B.main(["--dashboard"]) == 0, "áp xong chạy lại phải không còn lệch"


KHOI_CU = "/* ▼ EBM-TRINH-BAY-CHUAN v1 ▼ */ x /* ▲ EBM-TRINH-BAY-CHUAN ▲ */"


@pytest.mark.parametrize("hong, vi", [(KHOI_CU + " function renderStatic(){}", "không tách được khối DATA"),
                                      ('const DATA = {a:"%s"}; /* HẾT KHỐI DATA */ function renderStatic(){}' % KHOI_CU, "khối DATA bị đổi"),
                                      ("const DATA = {}; /* HẾT KHỐI DATA */ function renderStatic(){}", "cần thay cả vỏ bằng reskin_dashboards.py")],
                         ids=["khong-co-data", "khoi-nam-trong-data", "vo-chua-tung-co-khoi"])
def test_dashboard_khong_ap_duoc_thi_de_nguyen_va_noi_ro(tmp_path, monkeypatch, capsys, hong, vi):
    B = _nap("dong_bo_khoi_trinh_bay")
    monkeypatch.setattr(B, "DASH", [tmp_path])
    monkeypatch.setattr(B, "KHO_LUU", tmp_path / "luu")
    monkeypatch.setattr(B, "NGOAI_GIT", [])
    tep = tmp_path / "WebDashboard_B_20261226.html"
    tep.write_text("<style></style>" + hong, encoding="utf-8", newline="\n")
    truoc = tep.read_bytes()
    assert B.main(["--dashboard", "--ap-dung"]) == 1
    dong = [x for x in capsys.readouterr().out.splitlines() if x.startswith("✗ ")]
    assert len(dong) == 1 and "/WebDashboard_B_20261226.html: " in dong[0] and vi in dong[0]
    assert tep.read_bytes() == truoc and not (tmp_path / "luu").exists()


def test_bo_kiem_chi_lenh_sua_khi_dashboard_lech(monkeypatch, capsys):
    K = _nap("kiem_chuan_trinh_bay")
    for vi_pham in (1, 0):
        monkeypatch.setitem(K.KIEM, "dashboard", lambda _n, v=vi_pham: {"kenh": "dashboard", "dat": 1, "vi_pham": v, "chua_do": 0, "vi_du": []})
        assert K.main(["--kenh", "dashboard"]) == vi_pham
        assert ("dong_bo_khoi_trinh_bay.py --dashboard --ap-dung" in capsys.readouterr().out) is bool(vi_pham)


def test_may_khong_co_dashboard_thi_noi_chua_do_duoc(tmp_path, monkeypatch, capsys):
    B = _nap("dong_bo_khoi_trinh_bay")
    monkeypatch.setattr(B, "DASH", [tmp_path / "khong-co"])
    monkeypatch.setattr(B, "NGOAI_GIT", [])
    assert B.main(["--dashboard"]) == 0 and "không có khong-co trên máy này: chưa đo được" in capsys.readouterr().out


def test_bo_kiem_xet_ca_ban_sao_o_trung_tam(tmp_path, monkeypatch):
    K = _nap("kiem_chuan_trinh_bay")
    khuon, ten = K.DB.TRONG_GIT[0].read_text(encoding="utf-8"), "WebDashboard_A_20261226.html"
    dash, hub = tmp_path / "EBM-Dashboards", tmp_path / "WEB_DASHBOARDS"
    for d in (dash, hub):
        d.mkdir()
        (d / ten).write_text(khuon, encoding="utf-8", newline="\n")
    monkeypatch.setattr(K, "DASH", dash)
    monkeypatch.setattr(K, "NLM_DASH", hub)
    k = K.kiem_dashboard(5)
    assert (k["dat"], k["vi_pham"]) == (2, 0)
    (hub / ten).write_text(khuon.replace("TBC.chuanKyHieu(e.source)", "e.source"), encoding="utf-8", newline="\n")
    k = K.kiem_dashboard(5)
    assert (k["dat"], k["vi_pham"], k["vi_du"]) == (1, 1, ["WEB_DASHBOARDS/" + ten]), "bản sao ở trung tâm lệch mà bộ kiểm không thấy"
    (hub / ten).write_text(K.DB.RE_JS.sub("", khuon), encoding="utf-8", newline="\n")
    assert K.kiem_dashboard(5)["vi_pham"] == 1, "vỏ không có khối thì không được tính là đạt"
    (hub / ten).unlink()
    k = K.kiem_dashboard(5)
    assert (k["dat"], k["vi_pham"]) == (1, 0), "dashboard chưa nạp vào trung tâm thì chưa có bản sao, không phải lỗi"


def test_kieu_chu_kho_obsidian_co_phong_so_mu():
    X = _nap("xuat_obsidian")
    css = [v for v in vars(X).values() if isinstance(v, str) and "--font-text-theme" in v]
    assert css and all(X.TBC.CSS_SO_MU in v for v in css)


def test_ban_in_toan_van_giu_so_mu():
    P = _nap("in_pdf_toan_van_kho")
    html = P.jats_sang_html(XML.replace("in 187", "<italic>in</italic> 187").encode("utf-8"))
    assert "10<sup>9</sup>/L" in html and re.search(r"187<sup>\s*(?:<[^>]+>)*20", html), "số tham khảo dính sau số từng in thành «18720»"
    than = P.jats_sang_html(("<article><body><p>assays.<xref ref-type='bibr'>20 21</xref> fell.<xref ref-type='bibr'>160</xref><xref ref-type='bibr'>164</xref> "
                             "rose.<xref ref-type='bibr'><sup>30</sup></xref><xref ref-type='bibr'><sup>31</sup></xref> [<xref ref-type='bibr'>1</xref>"
                             "<xref ref-type='bibr'>2</xref>,<xref ref-type='bibr'>3</xref>]</p></body></article>").encode())
    assert ("assays.<sup>20 21</sup> fell.<sup>160</sup><sup>,164</sup> rose.<sup>30</sup><sup>,31</sup> [1 2,3]") in than
    # tệp XML tự ngắt dòng quanh thẻ: trình duyệt hiện mỗi chỗ ngắt thành một khoảng trắng
    ngat = P.jats_sang_html(("<article><body><p>systems.\n<xref ref-type='bibr'>\n<sup>1</sup>\n</xref> The (<italic>I</italic>\n<sup>2</sup> = 9%) 45.<sup>\n<xref ref-type='bibr'>20</xref>\n</sup>\n, "
                             "<sup><xref ref-type='bibr'>2</xref><xref ref-type='bibr'>6</xref></sup> fell.\n<sup>3</sup>\n–\n<sup>5</sup> and\n<sup>18</sup>F [\n<xref ref-type='bibr'>7</xref>\n]. "
                             "Low<xref ref-type='table-fn'>c</xref> 5. <sup>2</sup> Adjusted <sup>12</sup> <sup>13</sup></p></body></article>").encode())
    assert ("systems.<sup>1</sup> The (<i>I</i><sup>2</sup> = 9%) 45.<sup>20,2,6</sup> fell.\n<sup>3–5</sup> and\n<sup>18</sup>F [7]. "
            "Low<sup>c</sup> 5. <sup>2</sup> Adjusted <sup>12</sup> <sup>13</sup>") in ngat
    ngoac = P.jats_sang_html(("<article><body><p>rose <sup>(</sup>\n<xref ref-type='bibr'>\n<sup>2</sup>\n</xref>\n<sup>)</sup> We <bold>ATI</bold>\n<bold>\n<sup>1</sup>\n</bold>\n = 5 acid.<xref ref-type='bibr'><sup>46</sup></xref>A trial"
                              "<sup>27</sup><sup>b</sup></p></body></article>").encode())
    assert "rose<sup>(2)</sup> We <b>ATI</b><b><sup>1</sup></b>\n\n = 5 acid.<sup>46</sup> A trial<sup>27</sup><sup>,b</sup>" in ngoac
    day = P.jats_sang_html(("<article><body><p>needed\n<sup><xref ref-type='bibr'>1</xref>–\n<xref ref-type='bibr'>3</xref></sup>. more.<sup>1\u00a0-\u00a04</sup> class<sup>\n<xref ref-type='bibr'>4</xref>"
                            "\n–<xref ref-type='bibr'>6</xref>,<xref ref-type='bibr'>13</xref>\n<xref ref-type='bibr'/>–<xref ref-type='bibr'>16</xref></sup> (Kwok; 2015)<sup><xref ref-type='bibr'>58</xref>, "
                            "<sup>\n<xref ref-type='bibr'>150</xref>\n</sup></sup> 1.73 m²<sup><xref ref-type='bibr'>21</xref></sup> [10<xref ref-type='bibr'>\n<sup>9</sup>\n</xref>/L] al.<xref ref-type='bibr'>\n"
                            "<sup>1</sup>\n</xref>—we Mg<sup>2</sup>\n<sup>+</sup> al.<xref ref-type='bibr'><sup>25</sup></xref><sup>b</sup>Only life,<sup>[</sup>\n<xref ref-type='bibr'>\n<sup>1</sup>\n</xref>\n"
                            "<sup>]</sup> CFI was<disp-formula>CFI=1</disp-formula>. TLI was<disp-formula>TLI=2</disp-formula>For Society. <xref ref-type='bibr'>22</xref> Pads CSD.<xref ref-type='ref'>121</xref>Also</p></body></article>").encode())
    assert ("needed<sup>1–3</sup>. more.<sup>1-4</sup> class<sup>4–6,13–16</sup> (Kwok; 2015)<sup>58, 150</sup> 1.73 m²<sup>,21</sup> [10<sup>9</sup>/L] al.<sup>1</sup>—we Mg<sup>2+</sup> "
            "al.<sup>25</sup> <sup>b</sup>Only life,<sup>[1]</sup> CFI was\n<span>CFI=1</span>. TLI was\n<span>TLI=2</span>\nFor Society.<sup>22</sup> Pads CSD.<sup>121</sup> Also") in day
    le = P.jats_sang_html(("<article><body><p>abdominal pain.18 On the other hand, rose<sup>2 </sup>The end.<xref ref-type='bibr'><sup>12</sup></xref> <xref ref-type='bibr'>"
                           "<sup>13</sup></xref> We</p></body></article>").encode())
    assert "abdominal pain.<sup>18</sup> On the other hand, rose<sup>2</sup> The end.<sup>12</sup> <sup>13</sup> We" in le
    # nhóm tạp chí BMJ: «17 20–22 32» còn hai thẻ sát nhau «1720», «22 32»
    bmj = P.jats_sang_html(("<article><body><p>adults.<xref ref-type='bibr' rid='R17'>1720</xref><xref ref-type='bibr' rid='R32'>22 32</xref> We</p></body><back><ref-list>"
                            + "".join(f"<ref id='R{n}'><label>{n}</label></ref>" for n in range(1, 41)) + "</ref-list></back></article>").encode())
    assert "adults.<sup>17 20–22 32</sup> We" in bmj
    # chỉ số dưới bị nhà xuất bản đặt thành số mũ; «CO» rồi số tham khảo 2 thì vẫn là số tham khảo
    co = P.jats_sang_html(("<article><body><p>breath CO<sup>2</sup> and CHA<sup>2</sup>DS<sup>2</sup>-VASc may reduce CO<xref ref-type='bibr'><sup>2</sup></xref> or CO<sup><xref ref-type='bibr'>2</xref></sup></p></body></article>").encode())
    assert "breath CO<sub>2</sub> and CHA<sub>2</sub>DS<sub>2</sub>-VASc may reduce CO<sup>2</sup> or CO<sup>2</sup>" in co
    trang = P.bao_trang(html, "1", Path("PMC1.xml"))
    assert ("U+2070-209F" in trang) is ("Times New Roman" in trang)


def test_ban_in_bo_do_dung_cua_trang_nhung_giu_chu_cua_bai():
    ip = _nap("in_pdf_toan_van_kho")
    nut = ('<p><button class="button-link"><span>Paul</span> <span>Heidenreich</span> MD<sup>a</sup></button><button class="button-link">Shelley Zieroth MD</button>'
           '<button class="button-link">Show more</button><button class="x">Add to Mendeley</button></p>')
    ra = ip.lam_sach_html(nut)
    assert re.sub(r"<[^>]+>", "", ra) == "Paul Heidenreich MDa Shelley Zieroth MD" and "<button" not in ra
    assert "sup, sub { line-height: 0; }" in ip.CSS, "dòng có số mũ không được cao hơn dòng khác"
    bai = ('<nav><ul><li>Journals</li></ul></nav><select><option>This issue</option></select><div class="a toolbar-outer-wrap b"><div>Split View</div>PDF</div>'
           '<section class="c-article-recommendations">Similar content</section><h2><button>About</button></h2><p>Mortality fell.<button class="lww-article__citation">1</button> Next.</p>'
           '<div class="content">Text of the article</div>')
    assert ip.lam_sach_html(bai) == '<h2>About</h2><p>Mortality fell.<sup>1</sup> Next.</p><div class="content">Text of the article</div>'
    dai = "<nav>" + "word " * 301 + "</nav>"
    assert ip.lam_sach_html(dai) == dai                                         # khối dài có thể là chữ của bài
    assert ip.lam_sach_html("<nav>Menu<p>Text</p>") == "<nav>Menu<p>Text</p>"    # thẻ không đóng thì không bỏ phần còn lại của trang


def test_ban_in_tu_html_nang_so_in_nho_bang_css():
    P = _nap("in_pdf_toan_van_kho")
    than = P.lam_sach_html("<html><head><style>.xref-bibr{vertical-align:super}</style></head><body><p>guidelines.<a class='xref-bibr' href='#ref-2'>2</a> The "
                           "(<em>I</em>\n<sup>2</sup> = 5%) pain<span><a class='reference-citations__ctrl' href='#'>15</a><div class='dropBlock__holder'><div class='citation'>"
                           "<div>15.</div>Andersson HI</div></div></span> and</p><h2>References</h2><p>15. Andersson HI</p></body></html>")
    assert re.sub(r"</?(?:a|span|p|em|h2)\b[^>]*>", "", than) == "guidelines.<sup>2</sup> The (I<sup>2</sup> = 5%) pain<sup>15</sup> andReferences15. Andersson HI"


def test_ban_in_danh_so_tham_khao_theo_dung_so_cua_bai():
    P = _nap("in_pdf_toan_van_kho")
    html = P.jats_sang_html(("<article><back><ref-list><ref><label>[7]</label><element-citation><collab>WHO &lt;A&gt;</collab><source>Guide</source><year>2012</year></element-citation></ref>"
                             "<ref><label>S1</label><mixed-citation>Han X. Title.</mixed-citation></ref><ref><mixed-citation>Guan W. Title.</mixed-citation></ref></ref-list></back></article>").encode())
    assert re.findall(r"<li.*?</li>", html) == ['<li value="7">WHO &lt;A&gt;. Guide. 2012.</li>', "<li class='khong-so'>S1 Han X. Title.</li>", "<li class='khong-so'>Guan W. Title.</li>"]


def test_ban_in_nhan_chu_thich_dung_lien_truoc_chu():
    P = _nap("in_pdf_toan_van_kho")
    fn = "<fn><label>%s</label><p>%s</p></fn>"
    html = P.jats_sang_html(("<article><body><table-wrap><table><tr><td>1</td></tr></table><table-wrap-foot>" + fn % ("a", "Not given.") + fn % ("<sup>b</sup>", "x</p><p>y")
                             + fn % ("*", "P") + "<fn><p>NA</p></fn></table-wrap-foot></table-wrap></body></article>").encode())
    assert re.findall(r"<div class='chu-thich'>((?:(?!<div).)*?)</div>", html) == ["", "<sup>a</sup> Not given.", "<sup>b</sup> x<p>y</p>", "* P", "<p>NA</p>"]
    assert ".chu-thich p { margin: 2px 0; }" in P.CSS


def test_ban_in_so_hang_nghin_khong_gay_dong():
    P = _nap("in_pdf_toan_van_kho")
    than = "<p>100\u2009220 người, 1\u2008000\xa0000 lượt, 33&thinsp;936, 7&#8201;500, 8&#x2009;100, 9&nbsp;200; Bảng 2\xa015 dòng, 10\u2009000mg, 10\u20095000, a\u2009220</p>"
    ra = P.bao_trang(than, "1", Path("PMC1.xml"))
    n = "\u202f"
    assert f"100{n}220 người, 1{n}000{n}000 lượt, 33{n}936, 7{n}500, 8{n}100, 9{n}200; Bảng 2\xa015 dòng, 10{n}000mg, 10\u20095000, a\u2009220" in ra


def test_ban_in_bo_chu_cua_giao_dien_web():
    P = _nap("in_pdf_toan_van_kho")
    an = "<span class='u-x sr-only'>%s</span>"
    than = P.lam_sach_html(
        "<ol><li><a href='x.gif'><span>Download: <span>Download high-res image (123KB)</span></span></a></li><li><a href='y'>Download: Download full-size image</a></li></ol>"
        "<ol><li></li><li>&nbsp;<b> </b></li><li>Mục thật</li></ol>"
        "<table><tr><td><span class='screen-reader-only'>Empty Cell</span></td><td>" + an % "Characteristic Controls (n = 20)" + "</td></tr></table>"
        "<p>We searched <a href='https://pubmed.ncbi.nlm.nih.gov/'>PubMed</a> and <a href='#s2'>Abstract</a>, <a href='https://x.org/a'>Article</a>.</p>"
        "<ul><li>Guan W. Lancet 2020. [<a href='https://doi.org/10.1/a'>DOI</a>] [<a href='https://pubmed.ncbi.nlm.nih.gov/12345678/'>PubMed</a>]</li>"
        "<li>Li X. BMJ 2021. <a href='http://scholar.google.com/scholar_lookup?a'>Google Scholar" + an % ", opens in a new tab" + "</a> | <a href='https://www.scopus.com/inward/x'>Scopus (12)</a>, <a "
        "href='https://doi.org/10.1/b'>Crossref</a></li></ul><p>Xem <a href='https://doi.org/10.1/c'>[12]</a>, [13] và <a href='z'>View PDF of the protocol</a></p>"
        "<div class='x recommended-articles'>" + "Bài khác. " * 400 + "</div><div role='navigation'>Outline <a href='#a'>Methods</a></div><nav>" + "chữ của bài " * 101 + "</nav>")
    chu = " ".join(re.sub(r"<[^>]+>", " ", than).split())
    assert chu.startswith("Mục thật Characteristic Controls (n = 20) We searched PubMed and Abstract , Article . Guan W. Lancet 2020. Li X. BMJ 2021. Xem [12] , [13] và View PDF of the protocol chữ của bài")
    assert "Bài khác" not in chu and "Outline" not in chu and than.count("<li>") == 3


def test_ban_in_de_muc_abstract_va_tep_phu_luc():
    P = _nap("in_pdf_toan_van_kho")
    khung = "<article><front><article-meta><abstract>%s</abstract></article-meta></front><body><p>x</p></body><back>%s</back></article>"
    sec = "<sec><title>%s</title><sec><title>Methods</title><p>y</p></sec></sec>"
    for ten, muc in (("ABSTRACT", ["ABSTRACT", "Methods"]), ("Summary:", ["Summary:", "Methods"]), ("Background", ["Abstract", "Background", "Methods"])):
        assert re.findall(r"<h\d>(.*?)</h\d>", P.jats_sang_html((khung % (sec % ten, "")).encode())) == muc, ten
    pl = "<supplementary-material><p>File 1</p></supplementary-material><supplementary-material><p>File 2</p></supplementary-material><supplementary-material><media/></supplementary-material>"
    lk = ("<p><ext-link>a.org</ext-link><ext-link>NCT123</ext-link>, <ext-link>c.org</ext-link> và <ext-link>http://d/</ext-link><email>e@f</email><email>g@h</email>. "
          "<ext-link href='u'>aged 5</ext-link><ext-link href='u'>16</ext-link> <uri>on</uri><uri>x.org</uri><uri>(y)</uri><uri>w</uri><uri>.z</uri> <uri>k.org</uri><uri>Phụ lục</uri>=<uri>v</uri>:<uri>t</uri>x<uri>u</uri></p>")
    ra = P.jats_sang_html((khung % ("<p>z</p>", "<sec><title>S</title>" + pl + lk + "</sec>")).encode())
    assert "<div><p>File 1</p></div><div><p>File 2</p></div><p>a.org; NCT123, c.org và http://d/; e@f; g@h. aged 516 on x.org(y)w.z k.org Phụ lục=v:txu</p>" in ra
    assert "a { color: inherit; text-decoration: none; }" in P.CSS and "max-width: calc(100% - 1px)" in P.CSS and "Helvetica" not in P.CSS


def test_ban_in_html_giu_kieu_chu_cua_trang_goc(tmp_path):
    """Oxford, BMJ, NEJM, Lancet đặt mỗi mảnh của một tài liệu tham khảo trong một khối; bản in từng rơi mỗi mảnh một dòng, một bài Oxford dài 76 trang (27/12/2026)."""
    P = _nap("in_pdf_toan_van_kho")
    than = P.lam_sach_html(
        "<div class='ref-content'><span class='label'>7</span><div class='mixed-citation citation'><p></p><div class='surname'>OXFORD</div> &nbsp; <div class='given-names'>L</div>. "
        "<div class='source'>Respir Med</div> &nbsp;<div class='year'>2015</div>;<div class='volume'>109</div></div></div>"
        "<ol><li><a href='#x'>↵</a><div><ol class='cit-auth-list'><li>BMJTEN A, </li><li>Kim D</li></ol><cite>. CNS Drugs 2022</cite></div><div class='cit-extra'><a href='#'>OpenUrl</a></div></li></ol>"
        "<div class='biblioentry'><div class='label'>8.</div><div class='citations'><div class='citation'><div class='citation-content'>NEJMTEN J 2019</div><div class='external-links'>Go to Citation</div></div></div></div>"
        "<div class='biblioentry'><div class='citations'><div class='citation'><div class='citation-content'><div class='label'>9.</div><div>LANCETTEN K</div><div>Chest 2020</div></div></div></div></div>"
        "<div><sup>†</sup><p class='display-inline'>GHICHU</p></div><div>TRUOC</div><div class='h3'><div class='heading-text'>DEMUC</div></div><table><tr><th>Plus<break></break>NIV</th></tr></table>"
        "<div id='onetrust-consent-sdk'>Performance Cookies</div><div class='gen-ai x'>Reading Assistant</div><p>CUOI</p>")
    chu = re.sub(r"<[^>]+>", "", than)
    assert not re.search("↵|OpenUrl|Go to Citation|Performance|Reading Assistant", chu) and "Plus<br>NIV" in than
    td = P.tim_trinh_duyet()
    if not td:
        pytest.skip("máy không có Chrome hay Edge — CHƯA ĐO ĐƯỢC")
    try:
        P.in_pdf(P.bao_trang(than, "1", Path("PMC1.html")), tmp_path / "x.pdf", td)
    except RuntimeError as loi:
        if "sandbox" not in str(loi):
            raise
        pytest.skip("máy chặn hộp cát của Chrome (Ubuntu của GitHub) — CHƯA ĐO ĐƯỢC; Mac và Windows đo được")
    from pypdf import PdfReader
    dong = [re.sub(r"\s+", "", x) for x in PdfReader(str(tmp_path / "x.pdf")).pages[0].extract_text().splitlines()]
    for can in ("7OXFORDL.RespirMed2015;109", "BMJTENA,KimD.CNSDrugs2022", "8.NEJMTENJ2019", "9.LANCETTENKChest2020", "†GHICHU"):
        assert any(can in x for x in dong), (can, dong)
    assert "DEMUC" in dong and "cite { font-style: normal; }" in P.CSS and "div.heading-text, span.heading-text, div.h3, div.h4, div.h5 { display: block; font-weight: bold;" in P.CSS


def test_bang_rong_khong_lam_co_chu_ca_bai(tmp_path):
    """Một bảng hay một địa chỉ web rộng hơn trang từng làm Chrome co chữ của cả bài: 378 trong 4.230 bản in có chữ dưới 8,4 pt, có bản còn 5,7 pt (27/12/2026)."""
    P = _nap("in_pdf_toan_van_kho")
    td = P.tim_trinh_duyet()
    if not td:
        pytest.skip("máy không có Chrome")
    from pypdf import PdfReader

    def bang(n: int) -> str:
        return "<div class='bang'>BANG%d<table><tr>%s</tr></table></div>" % (n, "".join(f"<td>Characteristic{i}</td>" for i in range(n)))

    than = ("<p>THANBAI</p>" + bang(3) + "<p>GIUA https://example.org/" + "a" * 260 + "</p><pre>" + "word " * 60 + "</pre><div style='width:1500px'>KHOI</div>"
            + "<table><tr><td>ODAI" + "x" * 200 + "</td><td>b</td></tr></table>" + bang(9) + "<div style='margin-left:300px'>" + bang(6) + "</div><p>SAU</p>" + bang(20) + "<p>CUOI</p>")
    try:
        P.in_pdf(P.bao_trang(than, "1", Path("PMC1.xml")), tmp_path / "x.pdf", td)
    except RuntimeError as loi:
        if "sandbox" not in str(loi):
            raise
        pytest.skip("máy chặn hộp cát của Chrome (Ubuntu của GitHub) — CHƯA ĐO ĐƯỢC; Mac và Windows đo được")
    co, huong = {}, {}
    for t in PdfReader(str(tmp_path / "x.pdf")).pages:
        def v(x, cm, tm, _f, s, ngang=float(t.mediabox.width) > float(t.mediabox.height)):
            for k in re.findall(r"THANBAI|GIUA|KHOI|SAU|CUOI|ODAI|BANG\d+|Characteristic0", x):
                co.setdefault(k, []).append(round(abs(s * tm[3] * cm[3]), 1))
                huong[k] = ngang
        t.extract_text(visitor_text=v)
    assert [co[k] for k in ("THANBAI", "GIUA", "KHOI", "SAU", "CUOI")] == [[10.5]] * 5, "chữ thân bài giữ nguyên cỡ"
    b3, b9, b6, b20 = co["Characteristic0"]
    assert b3 == co["ODAI"][0] == 8.5 and 6.3 <= b9 < 8.5 and b6 < 8.5 and 0.55 * b9 < b20 < b9, "chỉ bảng quá rộng mới thu nhỏ"
    assert [huong[k] for k in ("BANG3", "BANG9", "BANG20", "CUOI")] == [False, False, True, False], "bảng phải thu quá một phần tư thì sang trang ngang"


def test_ba_trang_trung_tam_chi_doi_chu_hien_thi(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "sync" / "ebm-master-tools"))
    A = _nap("sync_all_so_mu", ROOT / "sync" / "ebm-master-tools" / "sync_all.py")
    dich = tmp_path / "Claude AI" / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools"
    dich.mkdir(parents=True)
    (dich / "trinh_bay_chuan.py").write_bytes((ROOT / "sync/skills/cap-nhat-chung-cu-y-khoa/tools/trinh_bay_chuan.py").read_bytes())
    monkeypatch.setattr(A, "ONEDRIVE", str(tmp_path))
    trang = tmp_path / "x.html"
    trang.write_text("<html><head><style>body{font-family:'Times New Roman'}</style></head><body><p>BMI 30 kg/m2</p><a href=\"a/m2\">x</a>"
                     "<script>const chi2=2, D={\"t\":\"I2 = 45%\"};</script></body></html>", encoding="utf-8")
    assert A.chuan_trang_trung_tam(str(trang)) is True
    s = trang.read_text(encoding="utf-8")
    assert "30 kg/m²" in s and '"t":"I² = 45%"' in s and "const chi2=2" in s and 'href="a/m2"' in s
    assert A.chuan_trang_trung_tam(str(trang)) is False, "chạy lại phải không đổi gì thêm"
    # Tên bài mang sẵn thẻ của PubMed: trang thoát ký tự nên thẻ hiện thô; thẻ thật của trang và chuỗi trong mã phải còn
    trang.write_text("<html><head><style>body{}</style></head><body><i>nghiêng</i> ≥35&lt;sup&gt;0&lt;/sup&gt; weeks, &lt;i&gt;C. difficile&lt;/i&gt;, p &lt; 0,05"
                     "<script>const D={\"t\":\"≥35<sup>0<\\/sup> weeks, β<sub>2<\\/sub>, <i>C. difficile<\\/i>, cụt <sup>\"}, M=\"<b>PICO</b>\";</script></body></html>",
                     encoding="utf-8")
    assert A.chuan_trang_trung_tam(str(trang)) is True
    s = trang.read_text(encoding="utf-8")
    assert "<i>nghiêng</i> ≥35⁰ weeks, C. difficile, p &lt; 0,05" in s
    assert '"t":"≥35⁰ weeks, β2, C. difficile, cụt "' in s and '"<b>PICO</b>"' in s
    assert A.chuan_trang_trung_tam(str(trang)) is False


def test_ten_bai_trong_ho_so_obsidian():
    N = _nap("trich_dan_nguon")
    nut = ET.fromstring("<ArticleTitle>Value of <sup>18</sup>F-FDG in <i>Aspergillus</i></ArticleTitle>")
    assert N._chu(nut) == "Value of ¹⁸F-FDG in Aspergillus"
    assert _nap("obsidian_nguon").truong_hub({"ten": "Value of 18F-FDG PET.", "nam": "2020"}, False, False)["ten_goc"] == "Value of ¹⁸F-FDG PET"


# ───────────────────────────── năm script tra PubMed của skill ─────────────────────────────
SCRIPT = ["citation-management-kdense/scripts/extract_metadata.py", "citation-management-kdense/scripts/search_pubmed.py",
          "literature-review-kdense/scripts/pubmed_lookup.py", "nghien-cuu-ebm-tong-hop/scripts/pubmed_search.py",
          "research-lookup-kdense/scripts/pubmed_lookup.py"]


@pytest.mark.parametrize("tep", SCRIPT)
def test_script_pubmed_khong_cat_cut_ten_bai(tep):
    """`findtext` chỉ trả chữ đứng trước thẻ con đầu tiên: tên bài có chữ nghiêng hay số mũ từng bị cắt cụt."""
    ma = (ROOT / "sync" / "skills" / tep).read_text(encoding="utf-8")
    cay = ast.parse(ma)
    nut = [n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "_chu_xml"
           or isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "_MU"]
    khung = {"re": re}
    exec(compile(ast.Module(body=nut, type_ignores=[]), tep, "exec"), khung)      # noqa: S102 — chỉ hàm thuần của chính repo
    ten = ET.fromstring("<ArticleTitle>Low <i>platelets</i> below 50 × 10<sup>9</sup>/L</ArticleTitle>")
    assert khung["_chu_xml"](ten) == "Low platelets below 50 × 10⁹/L" and khung["_chu_xml"](None) == ""
    assert not re.search(r"findtext\([\"']\.//ArticleTitle", ma) and re.search(r"_chu_xml\(\w+\.find\([\"']\.//ArticleTitle", ma)


# ───────────────────────────── bộ kiểm trình bày ─────────────────────────────
def test_bo_kiem_co_mau_rieng_khong_dua_vao_bang_cua_cua_ra(monkeypatch):
    """Bảng ký hiệu của cửa ra có lỗ hổng thì bộ kiểm vẫn phải thấy."""
    K = _nap("kiem_chuan_trinh_bay")
    monkeypatch.setattr(K.TBC, "chuan_ky_hieu", lambda s: s)
    for x in ("tiểu cầu 50 × 109/L", "BMI 30 kg/m2", "I2 = 45%", "chụp 18F-FDG", "10^7 IU/mL"):
        assert K._loi_so_mu(x), x
    for x in ("tiểu cầu 50 × 10⁹/L", "BMI 30 kg/m²", "I² = 45%", "vitamin B2", "xem `kg/m2`", "https://x.org/kg/m2"):
        assert not K._loi_so_mu(x), x
