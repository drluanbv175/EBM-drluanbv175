"""Chốt cho `tools/dien_pmid_endnote.py` + bản vá cảm biến «PMID: n» của `endnote_suc_khoe.tra_dinh_danh` (03/12/2026).

Đo 03/12/2026 trên thư viện thật: 5 nguồn chỉ khớp qua DOI ⇒ 1 Accession Number trống (rec 6499), 1 «PMID: 35687369»
(cảm biến cũ đòi số trần), 3 mã Web of Science «WOS:…» (KHÔNG BAO GIỜ ghi đè). Các phép thử dưới đây giữ đúng ba luật đó
và thứ tự an toàn của lượt ghi (sao lưu trước · đọc lại trước khi ghi · chỉ ghi ô trống). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import sqlite3
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, GOC / "tools" / tep)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


M = _nap("_dien_pmid_test", "dien_pmid_endnote.py")
sk = _nap("_sk_dien_pmid_test", "endnote_suc_khoe.py")


def R(n: int) -> str:
    return f'<RecordID database="1" recNum="{n}" />'


class NcbiChanGia(RuntimeError):
    pass


class EndNoteGia:
    """EndNote giả: DOI → bản ghi; Accession Number theo bản ghi; ghi_truong ghi rồi trả {mã: ""}."""

    def __init__(self, doi: dict[str, list[str]], acc: dict[str, str]):
        self.doi = doi
        self.acc = dict(acc)
        self.ghi: list[tuple[list, str]] = []
        self.doc: list[tuple[list, str]] = []
        self.thu_vien = Path("Thu vien.enl")

    def tim_khop(self, gia_tri, truong):
        if truong == "DOI":
            return {v: list(self.doi.get(v, [])) for v in gia_tri}
        assert truong == "Accession Number"
        return {v: [r for r, a in self.acc.items() if a.strip().lower() == v.lower()] for v in gia_tri}

    def doc_truong(self, ids, truong):
        self.doc.append((list(ids), truong))
        return {r: self.acc[r] for r in ids if r in self.acc}

    def ghi_truong(self, cap, truong):
        self.ghi.append((list(cap), truong))
        for r, v in cap:
            self.acc[r] = v
        return {r: "" for r, _ in cap}


def _pm(bang: dict[str, str]):
    """lay_pm giả: {pmid: doi} → metadata; PMID vắng trong `bang` = PubMed không trả bản ghi."""
    goi = []

    def lay(pmids):
        goi.append(list(pmids))
        return {p: {"pmid": p, "doi": bang[p]} for p in pmids if p in bang}
    lay.goi = goi
    return lay


# ── cảm biến «PMID: n» ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def thu_vien(tmp_path):
    tv = tmp_path / "Lib.enl"
    tv.write_bytes(b"enl")
    sdb = tmp_path / "Lib.Data" / "sdb"
    sdb.mkdir(parents=True)
    kn = sqlite3.connect(sdb / "sdb.eni")
    kn.executescript("""
        CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, title TEXT, year TEXT, accession_number TEXT,
                           electronic_resource_number TEXT);
        CREATE TABLE file_res (refs_id INTEGER, file_path TEXT, file_type INTEGER, file_pos INTEGER);
    """)
    kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?,?)", [
        (1, 0, "A", "2024", "111", ""), (2, 0, "B", "2023", "PMID: 222", ""), (3, 0, "C", "2022", " pmid:333 ", ""),
        (4, 0, "D", "2021", "PMID:  4444", ""), (5, 0, "E", "2020", "WOS:000555", ""), (6, 0, "F", "2019", "PMID: 6661", "")])
    kn.commit()
    kn.close()
    return tv


def test_cam_bien_doc_duoc_dang_pmid_tien_to_moi_kieu_khoang_trang_va_hoa_thuong(thu_vien):
    kq = sk.tra_dinh_danh(thu_vien, ["111", "222", "333", "4444"])
    assert [kq[p][0]["rec"] for p in ("111", "222", "333", "4444")] == [1, 2, 3, 4]


def test_cam_bien_khong_nhan_ma_khac_hay_pmid_dai_hon_la_pmid(thu_vien):
    kq = sk.tra_dinh_danh(thu_vien, ["666", "555", "000555"])
    assert kq["666"] == [] and kq["555"] == [] and kq["000555"] == []   # «PMID: 6661» không phải 666; «WOS:000555» không phải PMID


# ── ứng viên + phân loại ──────────────────────────────────────────────────────────────────────────────────────────────
def test_ung_vien_lay_ca_nguon_ap_dung_lan_tltk_de_tai_bo_khoa_doi_va_khu_trung():
    anh = {"bang": {"khop_dinh_danh_phu": ["PMID 38033089", "DOI 10.1000/x", "PMID 29368949"],
                    "de_tai": [{"ma": "C1a", "khop_dinh_danh_phu": ["39944421", "29368949"]}, {"ma": "BTM"}]}}
    assert M.ung_vien_tu_anh_chup(anh) == ["29368949", "38033089", "39944421"]


def test_anh_chup_vang_hay_hong_la_khong_do_duoc_khong_phai_rong():
    assert M.ung_vien_tu_anh_chup(None) is None
    assert M.ung_vien_tu_anh_chup({"bang": "hong"}) is None
    assert M.ung_vien_tu_anh_chup({"bang": {}}) == []


@pytest.mark.parametrize("acc,loai", [
    (None, "khong_do"), ("", "trong"), ("   ", "trong"), ("39944421", "da_dung"), ("PMID: 39944421", "da_dung"),
    ("pmid:39944421", "da_dung"), ("12345", "pmid_khac"), ("PMID: 3994442", "pmid_khac"), ("WOS:001149820500001", "ma_khac"),
    ("PMC123456", "ma_khac")])
def test_phan_loai_truong(acc, loai):
    assert M.phan_loai_truong(acc, "39944421") == loai


# ── đo (chạy khô) ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _canh_that():
    """Đúng khuôn 5 nguồn đo 03/12/2026 + 4 ca biên (thùng rác, trùng, PMID khác, không thấy, PubMed không ghi DOI)."""
    doi = {"10.7759/cureus.77345": [R(6499)], "10.1093/pm/pnac046": [R(6336)], "10.1161/cir.0000000000001193": [R(5217)],
           "https://doi.org/10.1000/rac": [R(7001)], "10.1000/trung": [R(7002)], "10.1000/khac": [R(7003)]}
    acc = {R(6499): "", R(6336): "PMID: 35687369", R(5217): "WOS:001149820500001", R(7001): "", R(7002): "",
           R(7003): "123", R(7004): "70004"}
    pm = {"39944421": "10.7759/cureus.77345", "35687369": "10.1093/pm/pnac046", "38033089": "10.1161/cir.0000000000001193",
          "70001": "10.1000/rac", "70004": "10.1000/trung", "70003": "10.1000/khac", "70005": "10.1000/khong-ai-mang", "70006": ""}
    return EndNoteGia(doi, acc), _pm(pm)


def test_chay_kho_phan_loai_dung_tung_ca_va_khong_ghi_gi():
    en, lay = _canh_that()
    pmids = ["39944421", "35687369", "38033089", "70001", "70004", "70003", "70005", "70006", "70007"]
    sao = []
    bc = M.do_va_dien(en, pmids, ap_dung=False, lay_pm=lay, thung_rac=lambda rec: {7001} & set(rec),
                      sao_luu=lambda: sao.append(1))
    loai = {x["pmid"]: x["loai"] for x in bc["chi_tiet"]}
    assert loai == {"39944421": "trong", "35687369": "da_dung", "38033089": "ma_khac", "70001": "thung_rac",
                    "70004": "trung", "70003": "pmid_khac", "70005": "khong_thay", "70006": "khong_do", "70007": "khong_do"}
    assert bc["se_dien"] == 1 and en.ghi == [] and sao == [] and bc["da_dien"] == 0
    trung = next(x for x in bc["chi_tiet"] if x["pmid"] == "70004")
    assert "rec 7004" in trung["ly_do"]
    assert M.ma_thoat(bc, False) == M.MA_CON_VIEC


def test_doi_tien_to_https_cung_tim_ra_ban_ghi():
    en = EndNoteGia({"https://doi.org/10.1000/a": [R(1)]}, {R(1): ""})
    bc = M.do_va_dien(en, ["11"], ap_dung=False, lay_pm=_pm({"11": "10.1000/a"}))
    assert [x["loai"] for x in bc["chi_tiet"]] == ["trong"]


def test_ma_wos_khong_bao_gio_bi_ghi_de_ke_ca_khi_ap_dung():
    en = EndNoteGia({"10.1000/w": [R(5)]}, {R(5): "WOS:000425149500001"})
    bc = M.do_va_dien(en, ["29368949"], ap_dung=True, lay_pm=_pm({"29368949": "10.1000/w"}), sao_luu=lambda: "x")
    assert en.ghi == [] and en.acc[R(5)] == "WOS:000425149500001" and bc["dem"]["ma_khac"] == 1
    assert bc["sao_luu"] is None                       # không có gì để điền ⇒ không cả sao lưu
    assert M.ma_thoat(bc, True) == M.MA_OK


# ── điền (--ap-dung) ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_ap_dung_sao_luu_truoc_roi_chi_ghi_o_trong_dung_pmid_va_doc_lai():
    en, lay = _canh_that()
    thu_tu = []
    orig_doc = en.doc_truong

    def doc(ids, truong):
        thu_tu.append("doc")
        return orig_doc(ids, truong)
    en.doc_truong = doc
    bc = M.do_va_dien(en, ["39944421", "38033089", "35687369"], ap_dung=True, lay_pm=lay,
                      sao_luu=lambda: thu_tu.append("sao_luu") or "/sao/luu")
    assert en.ghi == [([(R(6499), "39944421")], "Accession Number")]
    assert thu_tu == ["doc", "sao_luu", "doc"]        # đo · sao lưu · đọc lại ngay trước khi ghi
    assert bc["da_dien"] == 1 and bc["loi"] == [] and bc["sao_luu"] == "/sao/luu"
    assert en.acc[R(5217)] == "WOS:001149820500001" and en.acc[R(6336)] == "PMID: 35687369"
    assert M.ma_thoat(bc, True) == M.MA_OK


def test_truong_doi_giua_luc_do_va_luc_ghi_thi_bo_qua_ban_do():
    en = EndNoteGia({"10.1000/a": [R(1)]}, {R(1): ""})
    lan = []
    orig = en.doc_truong

    def doc(ids, truong):
        lan.append(1)
        if len(lan) == 2:
            en.acc[R(1)] = "WOS:moi"                 # bác sĩ vừa sửa tay giữa hai lần đọc
        return orig(ids, truong)
    en.doc_truong = doc
    bc = M.do_va_dien(en, ["11"], ap_dung=True, lay_pm=_pm({"11": "10.1000/a"}), sao_luu=lambda: "x")
    assert en.ghi == [] and bc["da_dien"] == 0 and "đổi từ lúc đo" in bc["loi"][0]
    assert M.ma_thoat(bc, True) == M.MA_CON_VIEC


def test_sao_luu_hong_thi_khong_ghi_gi():
    en = EndNoteGia({"10.1000/a": [R(1)]}, {R(1): ""})

    def hong():
        raise OSError("đĩa đầy")
    with pytest.raises(OSError):
        M.do_va_dien(en, ["11"], ap_dung=True, lay_pm=_pm({"11": "10.1000/a"}), sao_luu=hong)
    assert en.ghi == []


def test_ghi_doc_lai_khong_khop_thi_bao_loi_khong_dem_la_da_dien():
    en = EndNoteGia({"10.1000/a": [R(1)]}, {R(1): ""})
    en.ghi_truong = lambda cap, truong: {r: "đọc lại không khớp nội dung vừa ghi" for r, _ in cap}
    bc = M.do_va_dien(en, ["11"], ap_dung=True, lay_pm=_pm({"11": "10.1000/a"}), sao_luu=lambda: "x")
    assert bc["da_dien"] == 0 and "không khớp" in bc["loi"][0] and M.ma_thoat(bc, True) == M.MA_CON_VIEC


# ── nguồn cặp PMID↔DOI ────────────────────────────────────────────────────────────────────────────────────────────────
def test_ncbi_chan_khong_co_co_thi_nem_ra_khong_do_gi_tren_endnote():
    en = EndNoteGia({"10.1000/a": [R(1)]}, {R(1): ""})

    def chan(_p):
        raise NcbiChanGia("chặn")
    with pytest.raises(NcbiChanGia):
        M.do_va_dien(en, ["11"], ap_dung=False, lay_pm=chan, ncbi_chan=NcbiChanGia)
    assert en.doc == [] and en.ghi == []


def test_ncbi_chan_co_co_thi_lui_europe_pmc_va_ghi_ro_nguon():
    en = EndNoteGia({"10.1000/a": [R(1)]}, {R(1): ""})

    def chan(_p):
        raise NcbiChanGia("chặn")
    bc = M.do_va_dien(en, ["11"], ap_dung=False, lay_pm=chan, lay_ep=_pm({"11": "10.1000/a"}), ncbi_chan=NcbiChanGia)
    assert "Europe PMC" in bc["nguon_cap"] and bc["se_dien"] == 1


def test_khong_do_duoc_thi_ma_thoat_2_khong_phai_0():
    en = EndNoteGia({}, {})
    bc = M.do_va_dien(en, ["11"], ap_dung=False, lay_pm=_pm({}))
    assert bc["dem"]["khong_do"] == 1 and M.ma_thoat(bc, False) == M.MA_KHONG_DO


def test_bao_cao_noi_ro_giu_nguyen_ma_wos_va_chay_kho():
    en, lay = _canh_that()
    bc = M.do_va_dien(en, ["39944421", "38033089"], ap_dung=False, lay_pm=lay)
    dong: list[str] = []
    M.in_bao_cao(bc, False, ra=dong.append)
    van = "\n".join(dong)
    assert "GIỮ NGUYÊN" in van and "WOS:001149820500001" in van and "sẽ điền" in van and "Chạy khô — chưa ghi gì." in van
    assert "PMID 39944421 [rec 6499]" in van


# ── main ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_main_pmid_sai_khuon_ma_3():
    assert M.main(["--pmid", "12a"]) == M.MA_THAM_SO


def test_main_anh_chup_vang_ma_2(monkeypatch, capsys):
    class DCGia:
        TEP_ANH_CHUP = Path("state/doi-chieu-ba-noi.json")
        LENH_XEM_DOI_CHIEU = "python3 tools/doi_chieu_ba_noi.py"

        @staticmethod
        def doc_anh_chup():
            return None
    goc = M._nap
    monkeypatch.setattr(M, "_nap", lambda ten, tep: DCGia if tep == "doi_chieu_ba_noi.py" else goc(ten, tep))
    assert M.main([]) == M.MA_KHONG_DO
    assert "Không đo được" in capsys.readouterr().out


def test_main_khong_phai_mac_thi_ma_2_khong_goi_pubmed(monkeypatch, capsys):
    goc = M._nap

    def nap(ten, tep):
        mod = goc(ten, tep)
        if tep == "nap_endnote_chu_de.py":
            monkeypatch.setattr(mod, "_la_mac", lambda: False)
            monkeypatch.setattr(mod, "lay_pubmed", lambda _p: pytest.fail("không được gọi PubMed khi không đo được EndNote"))
        return mod
    monkeypatch.setattr(M, "_nap", nap)
    assert M.main(["--pmid", "11"]) == M.MA_KHONG_DO
    assert "macOS" in capsys.readouterr().out


def test_bo_doi_chieu_ba_noi_chi_toi_dung_cong_cu_nay():
    """KN-05: công cụ không ai gọi thì không tồn tại — dòng «khớp qua DOI» của bộ đối chiếu phải chỉ đúng tệp có thật."""
    DC = _nap("_dc_dien_pmid_test", "doi_chieu_ba_noi.py")
    assert DC.LENH_DIEN_PMID.split()[:2] == ["python3", "tools/dien_pmid_endnote.py"]
    assert (GOC / DC.LENH_DIEN_PMID.split()[1]).is_file()
