# -*- coding: utf-8 -*-
"""RAG toàn văn phủ TRỌN kho (29/11/2026). Ngoại tuyến, không cần model thật.

Vì sao: đo 29/11 trên kho chung — 1825 bài XML PMC được lập chỉ mục nhưng 1786 PMID chỉ có PDF/HTML (Unpaywall, kênh TDM,
phiên uỷ quyền Chrome) bị bỏ hẳn, và bảng tự-đề-xuất chỉ so giờ sửa XML nên không bao giờ báo chỉ mục cũ khi PDF/HTML vào kho.

Chốt: (1) mỗi PMID ĐÚNG MỘT tài liệu theo `NGUON_UU_TIEN` (XML → HTML qua cổng → PDF); (2) HTML trượt cổng nội dung và PDF
hỏng KHÔNG vào chỉ mục nhưng được ghi lý do; tệp không ra chữ rơi sang tệp kế của cùng PMID; (3) `_BANIN.pdf` và tệp lạ không
phải ứng viên; (4) HTML lấy THÂN BÀI (bỏ tài liệu tham khảo); (5) `chi_muc_lech` bắt tệp mới/rời kho và chỉ mục định dạng cũ;
(6) `tim` in liên kết PubMed + nhãn bản quyền cho bài không phải PMC, chặn chỉ mục lệch số đoạn/véc-tơ; (7) bảng tự-đề-xuất
và chốt BH56 đo bằng chính `rag_toan_van`. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(duong: Path, ten: str):
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


R = _nap(REPO / "tools" / "rag_toan_van.py", "_rtv_t")

CAU_THAN_BAI = "waiting time was inversely associated with patient satisfaction in outpatient clinics"
CAU_TLTK = "zzthamkhaozz reference list marker that must never be indexed"
CAU_PDF = "carvedilol reduced decompensation in compensated cirrhosis with portal hypertension"


def _html_toan_van(cau: str) -> str:
    """HTML đủ cấu trúc toàn văn (≥ 3 nhóm IMRaD bằng thẻ, ≥ 2500 từ thân bài) + khối References phải bị bỏ."""
    doan = (cau + " ") * 25
    return ("<html><body><h2>Introduction</h2><p>" + doan * 4 + "</p><h2>Methods</h2><p>" + doan * 4
            + "</p><h2>Results</h2><p>" + doan * 4 + "</p><h2>Discussion</h2><p>" + doan * 4
            + "</p><h2>References</h2><p>" + (CAU_TLTK + " ") * 30 + "</p></body></html>")


HTML_TOM_TAT = ("<html><body><h2>Abstract</h2><p>" + "short abstract only " * 60
                + "</p><h2>Purchase PDF</h2><p>Buy this article</p></body></html>")


def _xml(cau: str) -> str:
    return ("<article><front><article-meta><title-group><article-title>T</article-title></title-group></article-meta>"
            "</front><body><sec><p>" + (cau + " ") * 40 + "</p></sec></body></article>")


def _pdf(cau: str, so_lan: int = 12) -> bytes:
    """PDF tối giản THẬT (một trang, phông Helvetica) — pypdf trích được chữ; offset xref tính đúng."""
    dong = "".join(f"BT /F1 9 Tf 20 {780 - 14 * i} Td ({cau}) Tj ET\n" for i in range(so_lan))
    stream = dong.encode("latin-1")
    obj = [b"<< /Type /Catalog /Pages 2 0 R >>",
           b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
           b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
           b"/Resources << /Font << /F1 5 0 R >> >> >>",
           b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"endstream",
           b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    ra = bytearray(b"%PDF-1.4\n")
    vi_tri = []
    for i, o in enumerate(obj, 1):
        vi_tri.append(len(ra))
        ra += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(ra)
    ra += f"xref\n0 {len(obj) + 1}\n0000000000 65535 f \n".encode()
    ra += b"".join(f"{v:010d} 00000 n \n".encode() for v in vi_tri)
    ra += f"trailer\n<< /Size {len(obj) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(ra)


@pytest.fixture
def kho(tmp_path: Path) -> Path:
    k = tmp_path / "toan_van_oa"
    k.mkdir()
    (k / "PMID-1_PMC11.xml").write_text(_xml(CAU_THAN_BAI), encoding="utf-8")
    (k / "PMID-1_CHR.pdf").write_bytes(_pdf(CAU_PDF))                    # có XML ⇒ PDF không được chọn
    (k / "PMID-2_CHR.html").write_text(_html_toan_van(CAU_THAN_BAI), encoding="utf-8")
    (k / "PMID-2_CHR.pdf").write_bytes(_pdf(CAU_PDF))                    # HTML qua cổng thắng PDF
    (k / "PMID-3_CHR.html").write_text(HTML_TOM_TAT, encoding="utf-8")   # trượt cổng ⇒ rơi sang PDF
    (k / "PMID-3_CHR.pdf").write_bytes(_pdf(CAU_PDF))
    (k / "PMID-4_UPW.html").write_text(HTML_TOM_TAT, encoding="utf-8")   # trượt cổng, không còn tệp nào
    (k / "PMID-5_BANIN.pdf").write_bytes(_pdf(CAU_PDF))                  # bản in dựng lại — không phải nguồn
    (k / "PMID-6_WTDM.pdf").write_bytes(b"%PDF-1.4\nkhong phai pdf that")  # PDF hỏng
    (k / "PMID-7_PMC77.xml").write_text("<article><body><p>hỏng", encoding="utf-8")  # XML hỏng ⇒ rơi sang PDF
    (k / "PMID-7_UPW.pdf").write_bytes(_pdf(CAU_PDF))
    (k / "DO-PHU-OA.md").write_text("# sổ phủ", encoding="utf-8")
    return k


def _theo_pmid(tai_lieu: list[dict]) -> dict[str, dict]:
    return {d["pmid"]: d for d in tai_lieu}


def test_ung_vien_chi_ten_toan_van_hop_le(kho: Path) -> None:
    ung = R.tep_ung_vien(kho)
    assert "PMID-5_BANIN.pdf" not in ung and "DO-PHU-OA.md" not in ung
    assert {"PMID-1_PMC11.xml", "PMID-2_CHR.html", "PMID-6_WTDM.pdf", "PMID-7_UPW.pdf"} <= set(ung)
    assert ung["PMID-1_CHR.pdf"] == (kho / "PMID-1_CHR.pdf").stat().st_size   # dấu vân là CỠ


def test_moi_pmid_mot_tai_lieu_dung_uu_tien(kho: Path) -> None:
    pytest.importorskip("pypdf")
    tai_lieu, da_xet, bo_qua = R.tai_lieu_kho(kho)
    tp = _theo_pmid(tai_lieu)
    assert len(tai_lieu) == len(tp), "một PMID chỉ được MỘT tài liệu"
    assert set(tp) == {"1", "2", "3", "7"}
    assert (tp["1"]["nguon"], tp["1"]["tep"], tp["1"]["pmc"]) == ("PMC", "PMID-1_PMC11.xml", "11")
    assert (tp["2"]["nguon"], tp["2"]["tep"]) == ("CHR", "PMID-2_CHR.html")
    assert (tp["3"]["nguon"], tp["3"]["tep"], tp["3"]["pmc"]) == ("CHR", "PMID-3_CHR.pdf", None)
    assert (tp["7"]["nguon"], tp["7"]["tep"]) == ("UPW", "PMID-7_UPW.pdf"), "XML hỏng phải rơi sang tệp kế"
    assert "PMID-5_BANIN.pdf" not in da_xet


def test_tep_bi_bo_deu_co_ly_do(kho: Path) -> None:
    pytest.importorskip("pypdf")
    _tai_lieu, _da_xet, bo_qua = R.tai_lieu_kho(kho)
    assert "cổng nội dung" in bo_qua["PMID-3_CHR.html"]
    assert "cổng nội dung" in bo_qua["PMID-4_UPW.html"]
    assert "không đọc được" in bo_qua["PMID-6_WTDM.pdf"]
    assert "không trích được chữ" in bo_qua["PMID-7_PMC77.xml"]
    assert "PMID-1_CHR.pdf" not in bo_qua, "tệp không được chọn vì đã có nguồn ưu tiên hơn không phải «bỏ qua»"


def test_html_lay_than_bai_bo_tai_lieu_tham_khao_pdf_trich_chu_that(kho: Path) -> None:
    pytest.importorskip("pypdf")
    tp = _theo_pmid(R.tai_lieu_kho(kho)[0])
    assert "waiting time was inversely associated" in tp["2"]["van_ban"]
    assert "zzthamkhaozz" not in tp["2"]["van_ban"]
    assert "carvedilol reduced decompensation" in tp["3"]["van_ban"]


def _ghi_meta(kho: Path, da_xet: dict | None) -> None:
    rag = kho / ".rag"
    rag.mkdir(exist_ok=True)
    (rag / "vec.npy").write_bytes(b"x")
    meta = {"model": R.MODEL_ID, "n_file": 1}
    if da_xet is not None:
        meta["da_xet"] = da_xet
    (rag / "meta.json").write_text(json.dumps(meta), encoding="utf-8")


def test_chi_muc_lech(kho: Path) -> None:
    assert R.chi_muc_lech(kho)[0] == -1
    _ghi_meta(kho, R.tep_ung_vien(kho))
    assert R.chi_muc_lech(kho) == (0, "khớp kho")
    (kho / "PMID-8_CHR.pdf").write_bytes(_pdf(CAU_PDF))
    (kho / "PMID-4_UPW.html").unlink()
    n, mo_ta = R.chi_muc_lech(kho)
    assert n == 2 and "1 tệp mới/đổi" in mo_ta and "1 tệp đã rời kho" in mo_ta
    (kho / "PMID-8_CHR.pdf").write_bytes(_pdf(CAU_PDF, so_lan=20))   # cùng tên, đổi nội dung ⇒ đổi cỡ
    _ghi_meta(kho, {**R.tep_ung_vien(kho), "PMID-8_CHR.pdf": 1})
    assert R.chi_muc_lech(kho)[0] == 1


def test_chi_muc_dinh_dang_cu_la_lech(kho: Path) -> None:
    _ghi_meta(kho, None)
    n, mo_ta = R.chi_muc_lech(kho)
    assert n > 0 and "định dạng cũ" in mo_ta


class _ModelGia:
    """Mã hoá giả tất định: túi từ băm vào 64 chiều — đủ để câu hỏi trùng từ xếp trên."""

    def encode(self, texts):
        import numpy as np
        ra = np.zeros((len(texts), 64), dtype="float32")
        for i, t in enumerate(texts):
            for w in t.lower().split():
                ra[i, sum(map(ord, w)) % 64] += 1.0
        return ra


def test_dung_index_va_tim_in_nhan_nguon(kho: Path, monkeypatch, capsys) -> None:
    np = pytest.importorskip("numpy")
    pytest.importorskip("pypdf")
    monkeypatch.setattr(R, "_nap_model", lambda: _ModelGia())
    assert R.dung_index(kho) == 0
    meta = json.loads((kho / ".rag" / "meta.json").read_text(encoding="utf-8"))
    assert meta["theo_nguon"] == {"CHR": 2, "PMC": 1, "UPW": 1}
    assert set(meta["bo_qua"]) == {"PMID-3_CHR.html", "PMID-4_UPW.html", "PMID-6_WTDM.pdf", "PMID-7_PMC77.xml"}
    assert R.chi_muc_lech(kho) == (0, "khớp kho")
    vec = np.load(kho / ".rag" / "vec.npy")
    assert vec.dtype == np.float16
    rows = [json.loads(x) for x in (kho / ".rag" / "chunks.jsonl").read_text(encoding="utf-8").splitlines() if x]
    assert len(rows) == vec.shape[0] and all(len(r["t"]) <= R.TRICH_LUU for r in rows)
    assert {(r["pmid"], r["nguon"]) for r in rows} == {("1", "PMC"), ("2", "CHR"), ("3", "CHR"), ("7", "UPW")}
    capsys.readouterr()
    assert R.tim(kho, CAU_PDF, 4) == 0
    out = capsys.readouterr().out
    assert "https://pubmed.ncbi.nlm.nih.gov/3/" in out and "PMCNone" not in out
    assert "https://pmc.ncbi.nlm.nih.gov/articles/PMC11/" in out
    assert "LỆCH kho" not in out
    dong = {ln.split(" · ")[1]: ln for ln in out.splitlines() if " · PMID " in ln}
    assert "phiên uỷ quyền Chrome" in dong["PMID 3"] and "CÓ BẢN QUYỀN" in dong["PMID 3"]
    assert "CÓ BẢN QUYỀN" not in dong["PMID 1"] and "PMC (OA)" in dong["PMID 1"]


def test_tim_chan_chi_muc_lech_so_doan(kho: Path, monkeypatch, capsys) -> None:
    pytest.importorskip("numpy")
    pytest.importorskip("pypdf")
    monkeypatch.setattr(R, "_nap_model", lambda: _ModelGia())
    assert R.dung_index(kho) == 0
    p = kho / ".rag" / "chunks.jsonl"
    p.write_text("\n".join(p.read_text(encoding="utf-8").splitlines()[:-1]) + "\n", encoding="utf-8")
    capsys.readouterr()
    assert R.tim(kho, CAU_PDF, 3) == 1
    assert "dựng dở" in capsys.readouterr().out


def test_tim_canh_bao_khi_kho_doi_sau_khi_dung(kho: Path, monkeypatch, capsys) -> None:
    pytest.importorskip("numpy")
    pytest.importorskip("pypdf")
    monkeypatch.setattr(R, "_nap_model", lambda: _ModelGia())
    assert R.dung_index(kho) == 0
    (kho / "PMID-9_UPW.pdf").write_bytes(_pdf(CAU_PDF))
    capsys.readouterr()
    assert R.tim(kho, CAU_PDF, 2) == 0
    assert "LỆCH kho" in capsys.readouterr().out


def _co_goi(tep: Path, ten_ham: str) -> bool:
    """Có lời GỌI thật `<x>.ten_ham(...)` trong mã (AST) — chuỗi trong chú thích/docstring không tính."""
    for nut in ast.walk(ast.parse(tep.read_text(encoding="utf-8"))):
        if isinstance(nut, ast.Call) and isinstance(nut.func, ast.Attribute) and nut.func.attr == ten_ham:
            return True
    return False


def test_bang_tu_de_xuat_va_bh56_do_bang_rag_toan_van() -> None:
    assert _co_goi(REPO / "tools" / "tu_de_xuat_viec.py", "chi_muc_lech")
    assert _co_goi(REPO / "tools" / "chot_hoi_quy_bai_hoc.py", "tep_ung_vien")
