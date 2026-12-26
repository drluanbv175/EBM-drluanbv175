"""YC-21 (26/12/2026): ba việc thừa làm hòm việc `tu_de_xuat_viec.py` chậm dần theo cỡ kho — bỏ việc thừa, kết quả Y NGUYÊN.

Đo trên máy thật, hai lượt liền nhau ở cùng mức tải (920 dashboard, 6 954 PMID trong kho): 61,3 giây còn 46,8; CPU của tiến trình
chính 51,9 giây còn 28,8. (1) `kiem_cheo_ngu_nghia.doc_data` nạp lại ba mô-đun cho TỪNG dashboard; (2) `bao_phu_cuc_bo` tách trọn cả
những trang HTML đứng cạnh một PDF/XML đã quyết định xong kết quả; (3) hàng chờ tóm tắt Word đọc lại tệp cấu hình cho từng bản ghi.

Ngoại tuyến, thư mục tạm; không chạm kho thật.
"""
from __future__ import annotations

import importlib.util
import itertools
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

_THU_MUC = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, _THU_MUC / tep)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


KC = _nap("_kc_nml_20261226", "kiem_cheo_ngu_nghia.py")
DTV = _nap("_dtv_nml_20261226", "doc_toan_van_co_nguoi.py")
TT = _nap("_tt_nml_20261226", "tom_tat_chung_cu_word.py")


# ── (1) Bộ tách khối DATA: nạp mô-đun một lần ──────────────────────────────────────────────────────────────────────────

def _bang(tmp_path: Path, i: int) -> Path:
    p = tmp_path / f"WebDashboard_T{i}_20261226.html"
    p.write_text(f"<script>const DATA = {{meta:{{so:{i}}}, items:[{{id:'ITEM-01', title:'Bảng {i}'}}]}};</script>",
                 encoding="utf-8", newline="\n")
    return p


def test_doc_nhieu_bang_chi_nap_moi_mo_dun_mot_lan(tmp_path, monkeypatch):
    monkeypatch.setattr(KC, "_DA_NAP", {})
    goc, nap = importlib.util.spec_from_file_location, []

    def ghi_nhan(ten, duong=None, *a, **k):
        nap.append(Path(duong).name)
        return goc(ten, duong, *a, **k)

    monkeypatch.setattr(importlib.util, "spec_from_file_location", ghi_nhan)
    cac_bang = [_bang(tmp_path, i) for i in range(6)]
    ra = [KC.doc_data(p) for p in cac_bang]
    assert [d["meta"]["so"] for d in ra] == list(range(6)) and ra[5]["items"][0]["title"] == "Bảng 5"
    assert sorted(nap) == ["ban_sao_tran.py", "build_ban_doc_chung_cu.py", "trinh_bay_chuan.py"], \
        "sáu bảng mà mỗi mô-đun chỉ được nạp một lần"


def test_tep_doi_giua_chung_thi_nap_lai(tmp_path, monkeypatch):
    """Khoá có cả mtime lẫn cỡ: sửa cùng cỡ mà khác mtime, hay khác cỡ mà cùng mtime, đều phải nạp lại."""
    monkeypatch.setattr(KC, "_DA_NAP", {})
    tep = tmp_path / "mo_dun_thu.py"

    def viet(chu: str, mtime: int):
        tep.write_text(chu, encoding="utf-8")
        os.utime(tep, ns=(mtime, mtime))

    monkeypatch.setattr("sys.dont_write_bytecode", True)   # không để bytecode cũ che mất bản sửa cùng mtime
    viet("GIA_TRI = 1\n", 10**18)
    a = KC._nap_mot_lan("_thu", tep)
    assert a.GIA_TRI == 1 and KC._nap_mot_lan("_thu", tep) is a
    viet("GIA_TRI = 2\n", 10**18 + 10**9)                    # cùng cỡ, khác mtime
    assert KC._nap_mot_lan("_thu", tep).GIA_TRI == 2
    viet("GIA_TRI = 333\n", 10**18 + 10**9)                  # cùng mtime, khác cỡ
    assert KC._nap_mot_lan("_thu", tep).GIA_TRI == 333


def test_hai_tep_khac_duong_dan_khong_lan(tmp_path, monkeypatch):
    monkeypatch.setattr(KC, "_DA_NAP", {})
    for ten, so in (("a", 1), ("b", 2)):
        (tmp_path / ten).mkdir()
        (tmp_path / ten / "m.py").write_text(f"GIA_TRI = {so}\n", encoding="utf-8")
        os.utime(tmp_path / ten / "m.py", ns=(10**18, 10**18))
    assert [KC._nap_mot_lan("_thu", tmp_path / x / "m.py").GIA_TRI for x in ("a", "b")] == [1, 2]


def test_tep_vang_hoac_hong_khong_duoc_nho(tmp_path, monkeypatch):
    monkeypatch.setattr(KC, "_DA_NAP", {})
    with pytest.raises(FileNotFoundError):
        KC._nap_mot_lan("_thu", tmp_path / "vang.py")
    hong = tmp_path / "hong.py"
    hong.write_text("raise ValueError('hỏng')\n", encoding="utf-8")
    for _ in range(2):   # lần hai vẫn phải thử nạp lại, không trả mô-đun nạp dở
        with pytest.raises(ValueError):
            KC._nap_mot_lan("_thu", hong)
    assert KC._DA_NAP == {}


def test_khong_co_bo_tach_thi_tra_none(tmp_path, monkeypatch):
    monkeypatch.setattr(KC, "_nap_mot_lan", lambda ten, tep: SimpleNamespace(duong_cong_cu_pipeline=lambda *a: None))
    assert KC._nap_extract_data() is None and KC.doc_data(_bang(tmp_path, 1)) is None


# ── (2) Trạng thái toàn văn: chỉ xét trang HTML khi nó còn đổi được kết luận ────────────────────────────────────────────

def _cach_cu(kho: Path, pm: str) -> str:
    """Công thức trước 26/12/2026, giữ lại làm chuẩn so: xét MỌI tệp của PMID rồi mới chọn nguồn."""
    that = {q.name.split("_", 1)[1].split(".", 1)[0] for q in DTV.tep_toan_van_that(kho, pm)}
    if any(x.startswith("PMC") for x in that):
        return "oa_xml"
    return next((tt for x, tt in (("UPW", "oa_khac"), ("WTDM", "tdm_nxb"), ("CHR", "phien_chrome")) if x in that), "chua_co")


@pytest.fixture()
def cong(monkeypatch):
    """Cổng nội dung giả: trang chứa chữ «đủ» là toàn văn. Ghi lại từng trang bị xét."""
    da_xet = []

    def xet(q):
        da_xet.append(q.name)
        return q.read_text(encoding="utf-8") == "đủ"

    monkeypatch.setattr(DTV, "la_html_toan_van", xet)
    return da_xet


def test_moi_to_hop_tep_cho_dung_ket_qua_cu(tmp_path, cong):
    """Đủ 144 tổ hợp: XML, PDF và trang HTML (không có · không phải toàn văn · toàn văn) của bốn nguồn."""
    kho, so = tmp_path, 0
    for xml, upw, upw_html, wtdm, chrome, chrome_html in itertools.product((0, 1), (0, 1), (None, "thiếu", "đủ"), (0, 1), (0, 1),
                                                                             (None, "thiếu", "đủ")):
        so += 1
        for co, duoi in ((xml, "PMC1.xml"), (upw, "UPW.pdf"), (wtdm, "WTDM.pdf"), (chrome, "CHR.pdf")):
            if co:
                (kho / f"PMID-{so}_{duoi}").write_text("x", encoding="utf-8")
        for chu, duoi in ((upw_html, "UPW.html"), (chrome_html, "CHR.html")):
            if chu is not None:
                (kho / f"PMID-{so}_{duoi}").write_text(chu, encoding="utf-8")
    assert so == 144
    pms = [str(i) for i in range(1, so + 1)]
    ra = DTV.bao_phu_cuc_bo(pms, kho)
    assert ra == {pm: _cach_cu(kho, pm) for pm in pms}
    assert set(ra.values()) == {"oa_xml", "oa_khac", "tdm_nxb", "phien_chrome", "chua_co"}, "tổ hợp phải chạm đủ năm kết quả"


def test_trang_html_khong_doi_duoc_ket_luan_thi_khong_tach(tmp_path, cong):
    for ten, chu in (("PMID-1_PMC9.xml", "x"), ("PMID-1_CHR.html", "đủ"),      # có XML
                     ("PMID-2_CHR.pdf", "x"), ("PMID-2_CHR.html", "đủ"),       # PDF đứng cạnh trang HTML cùng nguồn
                     ("PMID-3_UPW.html", "đủ"), ("PMID-3_CHR.html", "đủ"),     # nguồn đứng trước đã đủ
                     ("PMID-4_UPW.html", "thiếu"), ("PMID-4_CHR.html", "đủ")):  # nguồn đứng trước KHÔNG đủ ⇒ phải xét tiếp
        (tmp_path / ten).write_text(chu, encoding="utf-8")
    assert DTV.bao_phu_cuc_bo(["1", "2", "3", "4"], tmp_path) == {
        "1": "oa_xml", "2": "phien_chrome", "3": "oa_khac", "4": "phien_chrome"}
    assert cong == ["PMID-3_UPW.html", "PMID-4_UPW.html", "PMID-4_CHR.html"]


# ── (3) Hàng chờ tóm tắt Word: đọc cấu hình một lần ───────────────────────────────────────────────────────────────────

def test_hang_cho_word_tinh_thu_muc_mot_lan(tmp_path, monkeypatch):
    kho, dem = tmp_path / "tom_tat", []
    kho.mkdir()
    (kho / "PMID-2_TomTatChungCu.docx").write_bytes(b"x")   # đã có Word ⇒ không chờ
    monkeypatch.setattr(TT, "thu_muc_ra", lambda tv: dem.append(tv) or kho)
    monkeypatch.setattr(TT, "ban_ghi_co_pdf", lambda tv: [{"rec": i, "khoa": f"PMID-{i}", "pmid": str(i), "doi": None}
                                                          for i in range(1, 5)])
    monkeypatch.setattr(TT, "doc_moc", lambda tv: set())
    monkeypatch.setattr(TT, "doc_ngoai_le_moc", lambda tv: None)
    monkeypatch.setattr(TT, "doc_chi_sao", lambda tv: False)
    monkeypatch.setattr(TT, "_nhom_nc_ebm", lambda tv: (set(), set()))
    monkeypatch.setattr(TT, "trich_dan_danh_muc_de_tai", lambda: (set(), set()))
    monkeypatch.setattr(TT, "ngu_canh_dashboard", lambda: {})
    assert [x["rec"] for x in TT.hang_cho(tmp_path / "Thu.enl")] == [1, 3, 4]
    assert len(dem) == 1, "bốn bản ghi mà thư mục chỉ được tính một lần"
    assert {x["rec"]: x["da_lam"] for x in TT.liet_ke(tmp_path / "Thu.enl")} == {1: False, 2: True, 3: False, 4: False}
    assert len(dem) == 2


def test_tep_word_mac_dinh_nhu_cu(tmp_path, monkeypatch):
    monkeypatch.setattr(TT, "thu_muc_ra", lambda tv: tmp_path / "kho")
    tv = tmp_path / "Thu.enl"
    assert TT.tep_word(tv, "PMID-1") == tmp_path / "kho" / "PMID-1_TomTatChungCu.docx"
    assert TT.tep_word(tv, "PMID-1") == TT.tep_word(tv, "PMID-1", tmp_path / "kho")
