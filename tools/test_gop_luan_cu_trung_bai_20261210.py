"""Hồi quy 10/12/2026 — MỘT bài dẫn bằng cả PMID lẫn DOI trong văn bản luận cứ phải là MỘT mục biên nhận toàn văn.

Đo thật 10/12 khi khoá G0 hai đề tài: C1a dẫn «PMID 43000582» và `nguon` doi:10.1186/s41687-026-01159-1 (cùng bài Poitras
2026, PMC13745604); BTM dẫn «PMID 32124488» và doi:10.1111/dme.14286 (cùng bài Nano 2020). `muc_luan_cu` của repo y khoa
tạo hai mục LUAN_CU_G0; mục PMID có toàn văn, mục DOI treo «còn làn chưa thử» ⇒ chuẩn khoá G0 CHUA_DO dù bài đã có toàn
văn. Bản vá (`nap_endnote_de_tai.gop_muc_trung_bai` + `phan_giai_luan_cu`) gộp theo ánh xạ DOI → PMID đã xác nhận HAI
CHIỀU; chưa tra được thì KHÔNG gộp (mục DOI đo riêng như trước — không bao giờ xanh giả).

Kiểm thử không gọi mạng: hàm tra PubMed được tiêm. Phép thử với mô-đun y khoa THẬT chỉ chạy khi có cây OneDrive.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _nap(rel: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, ROOT / rel)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


T = _nap("tools/nap_endnote_de_tai.py", "_nap_endnote_de_tai_gop_test")
S = "NC-GOP"
DOI = "10.1186/s41687-026-01159-1"
PM = "43000582"
DE_CUONG = ("# Đề cương\n\n# 7. TÀI LIỆU THAM KHẢO\n\n"
            "1. Bài TLTK có PMID. PMID: 11111111.\n"
            "2. Bài TLTK chỉ có DOI. doi:10.2000/abc2.\n")


def _lc(*khoa: str, g: str = "G0") -> dict:
    return {"tai_lieu": f"LUAN_CU_{g}", "ten": f"văn bản luận cứ {g}", "so": -1, "van": "", "khoa": list(khoa)}


def _r(i: int, tai_lieu: str, khoa: list[str], so_tltk: int = -1) -> dict:
    pm = next((k.split(":", 1)[1] for k in khoa if k.startswith("pmid:")), None)
    doi = next((k.split(":", 1)[1] for k in khoa if k.startswith("doi:")), None)
    return {"so": i, "so_tltk": so_tltk, "pmid": pm, "doi": doi, "tai_lieu": tai_lieu, "khoa": list(khoa)}


# ── hàm thuần `gop_muc_trung_bai` ─────────────────────────────────────────────────────────────────────────────────────
def test_doi_va_pmid_cung_bai_gop_thanh_mot_muc_theo_anh_xa_xac_nhan():
    # `muc_luan_cu` sắp khoá theo chữ ⇒ mục DOI đứng TRƯỚC mục PMID (đúng thứ tự đo thật)
    ds = [_r(0, "LUAN_CU_G0", [f"doi:{DOI}"]), _r(1, "LUAN_CU_G0", [f"pmid:{PM}"])]
    ra, gop = T.gop_muc_trung_bai(ds, {DOI: PM})
    assert len(ra) == 1 and len(gop) == 1
    assert set(ra[0]["khoa"]) == {f"doi:{DOI}", f"pmid:{PM}"}
    assert (ra[0]["pmid"], ra[0]["doi"]) == (PM, DOI)


def test_thu_tu_nguoc_pmid_truoc_cung_gop():
    ds = [_r(0, "LUAN_CU_G0", [f"pmid:{PM}"]), _r(1, "LUAN_CU_G0", [f"doi:{DOI}"])]
    ra, gop = T.gop_muc_trung_bai(ds, {DOI: PM})
    assert len(ra) == 1 and len(gop) == 1
    assert set(ra[0]["khoa"]) == {f"doi:{DOI}", f"pmid:{PM}"} and (ra[0]["pmid"], ra[0]["doi"]) == (PM, DOI)


def test_chua_phan_giai_duoc_thi_khong_gop():
    ds = [_r(0, "LUAN_CU_G0", [f"doi:{DOI}"]), _r(1, "LUAN_CU_G0", [f"pmid:{PM}"])]
    ra, gop = T.gop_muc_trung_bai(ds, {})
    assert len(ra) == 2 and gop == []
    assert ra[0]["pmid"] is None and ra[0]["khoa"] == [f"doi:{DOI}"]


def test_anh_xa_tro_pmid_khac_thi_khong_gop():
    ds = [_r(0, "LUAN_CU_G0", [f"doi:{DOI}"]), _r(1, "LUAN_CU_G0", [f"pmid:{PM}"])]
    ra, gop = T.gop_muc_trung_bai(ds, {DOI: "99999999"})
    assert len(ra) == 2 and gop == []
    # mục DOI vẫn nhận PMID đã xác nhận của chính nó (thêm đường tìm toàn văn), không dính mục kia
    assert ra[0]["pmid"] == "99999999" and "pmid:99999999" in ra[0]["khoa"]
    assert ra[1]["khoa"] == [f"pmid:{PM}"]


def test_tltk_khong_bao_gio_gop_vao_nhau():
    ds = [_r(0, "DE_CUONG_NOP_X.md", ["pmid:11111111"], 1), _r(1, "DE_CUONG_NOP_X.md", ["pmid:11111111"], 2)]
    ra, gop = T.gop_muc_trung_bai(ds, {})
    assert len(ra) == 2 and gop == []


def test_luan_cu_doi_gop_vao_tltk_co_pmid_tuong_ung():
    ds = [_r(0, "DE_CUONG_NOP_X.md", [f"pmid:{PM}"], 7), _r(1, "LUAN_CU_G0", [f"doi:{DOI}"])]
    ra, gop = T.gop_muc_trung_bai(ds, {DOI: PM})
    assert len(ra) == 1 and len(gop) == 1 and "TLTK 7" in gop[0]
    assert ra[0]["tai_lieu"] == "DE_CUONG_NOP_X.md" and ra[0]["so_tltk"] == 7
    assert ra[0]["khoa"] == [f"pmid:{PM}", f"doi:{DOI}"] and ra[0]["doi"] == DOI


def test_luan_cu_pmid_gop_vao_tltk_chi_co_doi_qua_anh_xa_tltk():
    ds = [_r(0, "DE_CUONG_NOP_X.md", [f"doi:{DOI}"], 3), _r(1, "LUAN_CU_G1", [f"pmid:{PM}"])]
    ra, gop = T.gop_muc_trung_bai(ds, {DOI: PM})
    assert len(ra) == 1 and len(gop) == 1
    assert ra[0]["khoa"] == [f"doi:{DOI}", f"pmid:{PM}"] and ra[0]["pmid"] == PM


def test_tltk_khong_gop_gi_giu_nguyen_ke_ca_khi_co_anh_xa():
    ds = [_r(0, "DE_CUONG_NOP_X.md", [f"doi:{DOI}"], 3)]
    ra, gop = T.gop_muc_trung_bai(ds, {DOI: PM})
    assert gop == [] and ra[0]["khoa"] == [f"doi:{DOI}"] and ra[0]["pmid"] is None


def test_khong_doi_danh_sach_dau_vao():
    ds = [_r(0, "LUAN_CU_G0", [f"doi:{DOI}"]), _r(1, "LUAN_CU_G0", [f"pmid:{PM}"])]
    truoc = json.dumps(ds, sort_keys=True)
    T.gop_muc_trung_bai(ds, {DOI: PM})
    assert json.dumps(ds, sort_keys=True) == truoc


# ── `phan_giai_luan_cu`: CÙNG luật hai chiều với TLTK ─────────────────────────────────────────────────────────────────
def _tvt_gia(luan_cu: list[dict] | None = None):
    def tltk_de_tai(out, study):
        p = Path(out) / f"DE_CUONG_NOP_HOI_DONG_{study}.md"
        ra = []
        for d in p.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^(\d+)\.\s+(.+)$", d)
            if m:
                k = {f"pmid:{x}" for x in re.findall(r"PMID:\s*(\d+)", d)} | {
                    f"doi:{x.rstrip('.').lower()}" for x in re.findall(r"doi:(10\.\S+)", d)}
                ra.append({"tai_lieu": p.name, "so": int(m.group(1)), "van": m.group(2), "khoa": sorted(k)})
        return ra, [p.name]

    def doc_bien_nhan(out, study):
        p = Path(out) / f"TOAN_VAN_TLTK_{study}.json"
        return (json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None), None

    def _tim_muc(khoa, bn):
        return next((x for x in bn.get("muc") or [] if set(khoa) & set(x.get("khoa") or [])), None)

    def ghi_bien_nhan(out, study, bn):
        p = Path(out) / f"TOAN_VAN_TLTK_{study}.json"
        p.write_text(json.dumps(bn, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        return p

    lc = [_lc(f"doi:{DOI}"), _lc(f"pmid:{PM}")] if luan_cu is None else luan_cu
    return SimpleNamespace(SCHEMA="de_tai/toan_van_tltk/v1", tltk_de_tai=tltk_de_tai, doc_bien_nhan=doc_bien_nhan,
                           _tim_muc=_tim_muc, ghi_bien_nhan=ghi_bien_nhan,
                           muc_luan_cu=lambda out, s, tltk=None: [dict(x) for x in lc],
                           danh_gia=lambda out, s: {"trang_thai": "GIA", "dem": {}})


def _de_tai(tmp_path: Path, pdf: str | None = f"PMID-{PM}.pdf") -> Path:
    d = tmp_path / "exports" / S
    d.mkdir(parents=True)
    (d / f"DE_CUONG_NOP_HOI_DONG_{S}.md").write_text(DE_CUONG, encoding="utf-8", newline="\n")
    tv = d / T.THU_MUC_TOAN_VAN
    tv.mkdir()
    if pdf:
        (tv / pdf).write_bytes(b"%PDF-1.4 toan van")
    return d


def test_phan_giai_luan_cu_chi_nhan_anh_xa_hai_chieu(tmp_path):
    d = _de_tai(tmp_path)
    goi = []
    kq = T.phan_giai_luan_cu(d, S, _tvt_gia(), tim=lambda doi: goi.append(doi) or [PM],
                             lay_pm=lambda pmids: {PM: {"doi": DOI.upper()}}, lay_ep=lambda _p: {})
    assert goi == [DOI]                      # chỉ mục luận cứ CHỈ có DOI được tra
    assert kq == {"doi_pmid": {DOI: PM}, "khong_do_duoc": []}


def test_phan_giai_luan_cu_doi_nguoc_lech_thi_khong_nhan(tmp_path):
    d = _de_tai(tmp_path)
    kq = T.phan_giai_luan_cu(d, S, _tvt_gia(), tim=lambda doi: [PM],
                             lay_pm=lambda pmids: {PM: {"doi": "10.9999/bai-khac"}}, lay_ep=lambda _p: {})
    assert kq["doi_pmid"] == {}


def test_phan_giai_luan_cu_nhieu_pmid_thi_khong_nhan(tmp_path):
    d = _de_tai(tmp_path)
    kq = T.phan_giai_luan_cu(d, S, _tvt_gia(), tim=lambda doi: [PM, "1"],
                             lay_pm=lambda pmids: {PM: {"doi": DOI}}, lay_ep=lambda _p: {})
    assert kq["doi_pmid"] == {}


def test_phan_giai_luan_cu_ncbi_loi_la_khong_do_duoc(tmp_path):
    d = _de_tai(tmp_path)

    def tim(_doi):
        raise OSError("No route to host")

    kq = T.phan_giai_luan_cu(d, S, _tvt_gia(), tim=tim, lay_pm=lambda p: {}, lay_ep=lambda p: {})
    assert kq["doi_pmid"] == {} and len(kq["khong_do_duoc"]) == 1 and "OSError" in kq["khong_do_duoc"][0]
    assert not kq["khong_do_duoc"][0].startswith("TLTK")


def test_phan_giai_luan_cu_mo_dun_cu_khong_muc_luan_cu(tmp_path):
    d = _de_tai(tmp_path)
    tvt = _tvt_gia()
    del tvt.muc_luan_cu
    assert T.phan_giai_luan_cu(d, S, tvt, tim=lambda _d: pytest.fail("không được tra")) == {
        "doi_pmid": {}, "khong_do_duoc": []}


# ── biên nhận: mục DOI thấy toàn văn lưu theo PMID sau khi gộp ─────────────────────────────────────────────────────────
def _lc_bn(bn: dict) -> list[dict]:
    return [m for m in bn["muc"] if str(m["tai_lieu"]).startswith("LUAN_CU_")]


def test_bien_nhan_gop_mot_muc_co_toan_van(tmp_path):
    d = _de_tai(tmp_path)
    bc = {"pmid_tu_doi_luan_cu": {"doi_pmid": {DOI: PM}, "khong_do_duoc": []}}
    bn = T.bien_nhan_toan_van(S, d, endnote=None, kho=None, bc=bc, tvt=_tvt_gia())
    lc = _lc_bn(bn)
    assert len(lc) == 1 and set(lc[0]["khoa"]) == {f"doi:{DOI}", f"pmid:{PM}"}
    assert (lc[0]["toan_van"], lc[0]["tep"]) == (True, f"PMID-{PM}.pdf")
    assert len(bc["gop_trung_bai"]) == 1
    assert len([m for m in bn["muc"] if m["tai_lieu"].startswith("DE_CUONG_NOP")]) == 2  # TLTK không đổi


def test_bien_nhan_khong_anh_xa_thi_hai_muc_doi_van_chua_co(tmp_path):
    d = _de_tai(tmp_path)
    bc: dict = {}
    bn = T.bien_nhan_toan_van(S, d, endnote=None, kho=None, bc=bc, tvt=_tvt_gia())
    lc = {m["khoa"][0]: m for m in _lc_bn(bn)}
    assert set(lc) == {f"doi:{DOI}", f"pmid:{PM}"} and bc["gop_trung_bai"] == []
    assert lc[f"pmid:{PM}"]["toan_van"] is True
    assert lc[f"doi:{DOI}"]["toan_van"] is not True     # không bao giờ xanh giả khi chưa xác nhận cùng bài


def test_bien_nhan_gop_hop_lan_da_thu_cua_hai_muc_cu(tmp_path):
    d = _de_tai(tmp_path, pdf=None)
    tvt = _tvt_gia()
    tvt.ghi_bien_nhan(d, S, {"schema": tvt.SCHEMA, "study": S, "muc": [
        {"so": -1, "tai_lieu": "LUAN_CU_G0", "khoa": [f"doi:{DOI}"], "toan_van": False,
         "lan_da_thu": [{"lan": "truy_cap_mo", "ngay": "2026-12-10", "ket_qua": "Unpaywall theo DOI"}]},
        {"so": -1, "tai_lieu": "LUAN_CU_G0", "khoa": [f"pmid:{PM}"], "toan_van": False,
         "lan_da_thu": [{"lan": "trinh_duyet", "ngay": "2026-12-09", "ket_qua": "không quyền"}]}]})
    bc = {"pmid_tu_doi_luan_cu": {"doi_pmid": {DOI: PM}}}
    bn = T.bien_nhan_toan_van(S, d, endnote=None, kho=None, bc=bc, tvt=tvt)
    lc = _lc_bn(bn)
    assert len(lc) == 1 and {x["lan"] for x in lc[0]["lan_da_thu"]} == {"truy_cap_mo", "trinh_duyet"}


def test_chay_bien_nhan_in_dong_gop_va_tra_loi_khong_giet_luot(tmp_path, monkeypatch, capsys):
    d = _de_tai(tmp_path)
    monkeypatch.setattr(T, "nap_tvt", lambda _t: _tvt_gia())

    class _En:
        def tim_khop(self, gia_tri, truong):
            return {v: [] for v in gia_tri}

        def doc_truong(self, ids, truong):
            return {}

    T._chay_bien_nhan(S, d, endnote=_En(), kho=None, bc={},
                      phan_giai=lambda *_a: {"doi_pmid": {DOI: PM}, "khong_do_duoc": []})
    ra = capsys.readouterr().out
    assert "🔗 gộp mục trùng bài" in ra and f"pmid:{PM}" in ra
    bn = json.loads((d / f"TOAN_VAN_TLTK_{S}.json").read_text(encoding="utf-8"))
    assert len(_lc_bn(bn)) == 1

    def hong(*_a):
        raise RuntimeError("NCBI chặn")

    (d / f"TOAN_VAN_TLTK_{S}.json").unlink()
    T._chay_bien_nhan(S, d, endnote=_En(), kho=None, bc={}, phan_giai=hong)
    ra = capsys.readouterr().out
    assert "chưa phân giải được PMID cho định danh luận cứ chỉ có DOI (1 lỗi" in ra and "RuntimeError" in ra
    bn = json.loads((d / f"TOAN_VAN_TLTK_{S}.json").read_text(encoding="utf-8"))
    assert len(_lc_bn(bn)) == 2


MOD_THAT = ROOT / "medical-ebm-automation" / "tools" / "toan_van_trich_dan.py"


@pytest.mark.skipif(not MOD_THAT.is_file(), reason="cần repo y khoa có tools/toan_van_trich_dan.py (cây OneDrive)")
def test_voi_mo_dun_that_ca_hai_khoa_tim_ra_cung_ket_luan_co(tmp_path):
    d = _de_tai(tmp_path)
    that = _nap("medical-ebm-automation/tools/toan_van_trich_dan.py", "_tvt_that_gop_test")
    tvt = _tvt_gia()
    bn = T.bien_nhan_toan_van(S, d, endnote=None, kho=None,
                              bc={"pmid_tu_doi_luan_cu": {"doi_pmid": {DOI: PM}}}, tvt=tvt)
    m_doi, m_pm = that._tim_muc([f"doi:{DOI}"], bn), that._tim_muc([f"pmid:{PM}"], bn)
    assert m_doi is m_pm and that.ket_luan_muc(m_doi) == "co"
