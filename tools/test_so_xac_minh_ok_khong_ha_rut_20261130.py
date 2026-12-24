#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Luật bất đối xứng ở CHỖ GHI của sổ xác minh nguồn — «ok»/«unresolved»/EoC không hạ phán quyết RÚT (30/11/2026).

Vì sao có (đo trên sổ thật 30/11/2026): lượt `--quet-ledger` ngày 29/11 ghi `ghi_chu_rut='ok'` vào bản ghi
`pmid:41110921` đang `da_rut=True` ⇒ bản ghi TRỘN. `_ban_ghi_cong` trả `tinh_trang='ok'`, verify_dashboard rơi vào nhánh
«CÓ QUAN NGẠI (EoC)» — nhãn sai — và bỏ qua miễn trừ «bản đính chính bị rút» mà bác sĩ đã ký cho đúng bản ghi đó ⇒ 4
dashboard TienLuongSuyTim FAIL. Cùng mẫu ghi có ở `lenh_quet`, `kiem_rut_bai_theo_doi` và nhánh EoC của
`kiem_rut_lai_dich_danh`; chỉ phần DOI của `quet_ledger_hub` và nhánh «ok» của `--kiem-rut-lai` có chốt.

PMID/DOI trong tệp là định danh TỔNG HỢP (DOI dưới tiền tố thử nghiệm 10.5555 của Crossref) — không trỏ bài thật nào.
Ngoại tuyến 100%: sổ nằm trong tmp_path; Crossref/chuỗi rút bài là đối tượng giả trong sys.modules hoặc hàm giả.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import shutil
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SX_NGUON = ROOT / "tools" / "so_xac_minh_nguon.py"
VD_NGUON = ROOT / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
BST_NGUON = ROOT / "tools" / "ban_sao_tran.py"

PMID = "39990001"
DOI = "10.5555/rut-bai-tong-hop-2026"
TEN = "WebDashboard_EBM_VanDeCuThe_X_20261130.html"
MOC_CU = (dt.datetime.now() - dt.timedelta(days=45)).isoformat(timespec="seconds")


def _nap(ten: str, duong: Path):
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


S = _nap("sx_ok_khong_ha_rut_20261130", SX_NGUON)


def _iso(ngay_truoc: int = 0) -> str:
    return (dt.datetime.now() - dt.timedelta(days=ngay_truoc)).isoformat(timespec="seconds")


def _rut(loai: str, gia_tri: str, **kw) -> dict:
    d = {"loai": loai, "gia_tri": gia_tri, "xac_minh_luc": _iso(3), "kiem_rut_luc": MOC_CU,
         "ghi_chu_rut": "retracted", "da_rut": True, "rut_va_thay": False, "nguon_xac_minh": "pubmed",
         "cac_dashboard": [TEN]}
    d.update(kw)
    return d


@pytest.fixture
def so_tam(tmp_path, monkeypatch):
    p = tmp_path / ".so-xac-minh-nguon.json"
    monkeypatch.setattr(S, "SO", p)

    def ghi_muc(muc: dict) -> None:
        p.write_text(json.dumps({"phien_ban": 1, "muc": muc}, ensure_ascii=False), encoding="utf-8")

    def doc_muc() -> dict:
        return json.loads(p.read_text(encoding="utf-8"))["muc"]

    return ghi_muc, doc_muc


def _gia_app_sources(monkeypatch, crossref_check=None, chain_check=None, hoi=None):
    hoi = hoi if hoi is not None else []
    pkg = types.ModuleType("app")
    pkg.__path__ = []
    src = types.ModuleType("app.sources")
    src.__path__ = []
    cr = types.ModuleType("app.sources.crossref_retraction")
    rc = types.ModuleType("app.sources.retraction_chain")

    class _CR:
        def __init__(self, mailto=""):
            pass

        def check(self, dois):
            hoi.extend(dois)
            return (crossref_check or (lambda ds: {}))(list(dois))

    class _RC:
        def check(self, pmids):
            hoi.extend(pmids)
            return (chain_check or (lambda ps: {}))(list(pmids))

    cr.CrossrefRetraction = _CR
    rc.RetractionChain = _RC
    for ten, mod in (("app", pkg), ("app.sources", src), ("app.sources.crossref_retraction", cr),
                     ("app.sources.retraction_chain", rc)):
        monkeypatch.setitem(sys.modules, ten, mod)
    return hoi


def _giu_nguyen_phan_quyet(bg: dict) -> None:
    assert bg["da_rut"] is True
    assert bg["ghi_chu_rut"] == "retracted", bg
    assert bg["kiem_rut_luc"] == MOC_CU, "mốc kiểm của phán quyết rút không được bị lượt không dương tính làm mới"


# ── 1. Phía đọc: cổng không bao giờ nhận «ok» cho bài ĐÃ RÚT ──────────────────────────────────────────────────────────

@pytest.mark.parametrize("gc,ky_vong", [
    ("ok", "retracted"), ("unresolved", "retracted"), (None, "retracted"), ("", "retracted"),
    ("retracted", "retracted"), ("expression_of_concern", "expression_of_concern"),
])
def test_ban_ghi_cong_da_rut_luon_mang_phan_quyet_duong_tinh(gc, ky_vong):
    bg = _rut("pmid", PMID, ghi_chu_rut=gc)
    assert S._ban_ghi_cong("pmid:" + PMID, bg)["tinh_trang"] == ky_vong


def _chay_cong(tmp: Path, muc: dict, mien_tru: list | None):
    (tmp / "tools").mkdir()
    shutil.copy(SX_NGUON, tmp / "tools" / "so_xac_minh_nguon.py")
    shutil.copy(BST_NGUON, tmp / "tools" / "ban_sao_tran.py")
    dash = tmp / "EBM-Dashboards"
    (dash / "tools").mkdir(parents=True)
    shutil.copy(VD_NGUON, dash / "tools" / "verify_dashboard.py")
    (dash / ".so-xac-minh-nguon.json").write_text(json.dumps({"phien_ban": 1, "muc": muc}, ensure_ascii=False),
                                                  encoding="utf-8")
    if mien_tru is not None:
        (dash / "rut-bai-da-xem-xet.json").write_text(json.dumps({"muc": mien_tru}, ensure_ascii=False),
                                                      encoding="utf-8")
    page = dash / TEN
    page.write_text("<script>const DATA={items:[{id:'ITEM-01', pmid:'%s'}]}</script>" % PMID, encoding="utf-8")
    vd = _nap("vd_okrut_" + tmp.name, dash / "tools" / "verify_dashboard.py")
    errors, warns, oks = [], [], []
    vd.kiem_nguon_da_rut(str(page), errors, warns, oks)
    return errors, warns, oks


_MIEN = [{"khoa": "pmid:" + PMID, "thong_bao_ids": ["39990002"], "da_xem_boi": "Bác sĩ Thử Nghiệm",
          "ngay": "2026-09-24", "ly_do": "thông báo rút gắn vào bài là bản đính chính trùng lặp bị rút, bài chính còn hiệu lực"}]


def test_cong_ban_ghi_tron_doc_dung_mien_tru_dinh_chinh_da_ky(tmp_path):
    """Ca thật 30/11: bản ghi trộn + miễn trừ đã ký ⇒ chỉ còn CẢNH BÁO miễn trừ, không phải lỗi «CÓ QUAN NGẠI (EoC)»."""
    bg = _rut("pmid", PMID, ghi_chu_rut="ok", sua_loi_bi_rut=True, thong_bao_ids=["39990002"], kiem_rut_luc=_iso(1))
    errors, warns, _oks = _chay_cong(tmp_path, {"pmid:" + PMID: bg}, _MIEN)
    assert not any("EoC" in e for e in errors), errors
    assert not any(PMID in e for e in errors), errors
    assert any("BẢN ĐÍNH CHÍNH bị rút" in w and PMID in w for w in warns), warns


def test_cong_ban_ghi_tron_khong_mien_tru_van_chan_dung_nhan(tmp_path):
    bg = _rut("pmid", PMID, ghi_chu_rut="ok", kiem_rut_luc=_iso(1))
    errors, _w, _o = _chay_cong(tmp_path, {"pmid:" + PMID: bg}, None)
    assert any("ĐÃ BỊ RÚT" in e and PMID in e for e in errors), errors
    assert not any("EoC" in e for e in errors), errors


# ── 2. Phía ghi: bốn nhánh ghi kết quả kiểm rút bài ─────────────────────────────────────────────────────────────────

def test_quet_ledger_hub_khong_hoi_lai_va_khong_de_ban_ghi_da_rut(tmp_path, monkeypatch):
    goc = tmp_path / "goc"
    (goc / "tools").mkdir(parents=True)
    shutil.copy(SX_NGUON, goc / "tools" / "so_xac_minh_nguon.py")
    shutil.copy(BST_NGUON, goc / "tools" / "ban_sao_tran.py")
    (goc / "EBM_MASTER").mkdir()
    (goc / "EBM_MASTER" / "EBM_MASTER.json").write_text(json.dumps({"evidence_cards": [
        {"source": {"pmid": PMID}}, {"source": {"pmid": "39990009"}}, {"source": {"doi": DOI}}]}), encoding="utf-8")
    (goc / "EBM-Dashboards").mkdir()
    so = goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json"
    so.write_text(json.dumps({"phien_ban": 1, "muc": {"pmid:" + PMID: _rut("pmid", PMID),
                                                      "doi:" + DOI: _rut("doi", DOI)}}), encoding="utf-8")
    hoi = _gia_app_sources(monkeypatch, chain_check=lambda ps: {p: {"status": "ok", "source": "pubmed"} for p in ps},
                           crossref_check=lambda ds: {d: {"status": "ok"} for d in ds})
    sx = _nap("sx_hub_okrut_" + tmp_path.name, goc / "tools" / "so_xac_minh_nguon.py")
    sx.quet_ledger_hub(2)
    muc = json.loads(so.read_text(encoding="utf-8"))["muc"]
    assert hoi == ["39990009"], "bản ghi ĐÃ RÚT không được đưa đi hỏi lại trong lượt hub"
    _giu_nguyen_phan_quyet(muc["pmid:" + PMID])
    _giu_nguyen_phan_quyet(muc["doi:" + DOI])
    assert muc["pmid:39990009"]["ghi_chu_rut"] == "ok", "định danh mới vẫn phải nhận phán quyết như cũ"


@pytest.mark.parametrize("loai", ["pmid", "doi"])
@pytest.mark.parametrize("tt,da_rut", [("retracted", True), ("expression_of_concern", False)])
def test_quet_ledger_hub_quan_ngai_khong_thanh_da_rut(tmp_path, monkeypatch, loai, tt, da_rut):
    """24/12/2026: bài chỉ mang cảnh báo quan ngại từng bị lượt hub ghi `da_rut` (dính vĩnh viễn, không hỏi lại nữa)."""
    goc = tmp_path / "goc"
    (goc / "tools").mkdir(parents=True)
    shutil.copy(SX_NGUON, goc / "tools" / "so_xac_minh_nguon.py")
    shutil.copy(BST_NGUON, goc / "tools" / "ban_sao_tran.py")
    (goc / "EBM_MASTER").mkdir()
    gt = PMID if loai == "pmid" else DOI
    (goc / "EBM_MASTER" / "EBM_MASTER.json").write_text(json.dumps({"evidence_cards": [{"source": {loai: gt}}]}),
                                                        encoding="utf-8")
    (goc / "EBM-Dashboards").mkdir()
    so = goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json"
    so.write_text(json.dumps({"phien_ban": 1, "muc": {}}), encoding="utf-8")

    def _tra(ds):
        return {d: {"status": tt, "source": "pubmed"} for d in ds}
    _gia_app_sources(monkeypatch, chain_check=_tra, crossref_check=_tra)
    sx = _nap("sx_hub_eoc_" + tmp_path.name, goc / "tools" / "so_xac_minh_nguon.py")
    sx.quet_ledger_hub(1)
    khoa, bg = next(iter(json.loads(so.read_text(encoding="utf-8"))["muc"].items()))
    assert bool(bg.get("da_rut")) is da_rut and bool(bg.get("quan_ngai")) is (not da_rut)
    assert sx._ban_ghi_cong(khoa, bg)["tinh_trang"] == tt


@pytest.mark.parametrize("loai", ["pmid", "doi"])
@pytest.mark.parametrize("tt", ["ok", "expression_of_concern"])
def test_quet_ledger_hub_cho_ghi_van_chan_khi_ban_ghi_vua_thanh_da_rut(tmp_path, monkeypatch, tt, loai):
    """Lưới ở CHỖ GHI: bản ghi trở thành `da_rut` sau lúc chọn (vd tiến trình khác) — «ok»/EoC vẫn không được ghi đè."""
    goc = tmp_path / "goc"
    (goc / "tools").mkdir(parents=True)
    shutil.copy(SX_NGUON, goc / "tools" / "so_xac_minh_nguon.py")
    shutil.copy(BST_NGUON, goc / "tools" / "ban_sao_tran.py")
    (goc / "EBM_MASTER").mkdir()
    gt = PMID if loai == "pmid" else DOI
    (goc / "EBM_MASTER" / "EBM_MASTER.json").write_text(json.dumps({"evidence_cards": [
        {"source": {loai: gt}}]}), encoding="utf-8")
    (goc / "EBM-Dashboards").mkdir()
    so = goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json"
    so.write_text(json.dumps({"phien_ban": 1, "muc": {}}), encoding="utf-8")
    sx = _nap("sx_hub_cho_ghi_" + tmp_path.name + tt + loai, goc / "tools" / "so_xac_minh_nguon.py")

    def _tra(ids):
        # Giữa lúc chọn và lúc ghi, bản ghi ĐÃ RÚT xuất hiện trong sổ của tiến trình này.
        sx._muc_dang_mo[f"{loai}:{gt}"] = _rut(loai, gt)
        return {i: {"status": tt, "source": "pubmed"} for i in ids}

    if loai == "pmid":
        _gia_app_sources(monkeypatch, chain_check=_tra)
    else:
        _gia_app_sources(monkeypatch, crossref_check=_tra)
    doc_goc = sx.doc_so

    def _doc_so():
        so_mo = doc_goc()
        sx._muc_dang_mo = so_mo["muc"]
        return so_mo

    monkeypatch.setattr(sx, "doc_so", _doc_so)
    sx.quet_ledger_hub(1)
    bg = json.loads(so.read_text(encoding="utf-8"))["muc"][f"{loai}:{gt}"]
    _giu_nguyen_phan_quyet(bg)
    assert bg["kiem_khong_xac_nhan"]["ket_qua"] == tt


def _trang_pmid(tmp: Path) -> Path:
    p = tmp / TEN
    p.write_text("<script>const DATA = {meta:{}, items:[{id:'ITEM-01', pmid:'%s', references:[]}]};\n"
                 "// HẾT KHỐI DATA\n</script>" % PMID, encoding="utf-8")
    return p


@pytest.mark.parametrize("tt", ["ok", "unresolved", "expression_of_concern"])
def test_lenh_quet_khong_ha_ban_ghi_da_rut_dang_hoi_lai(tmp_path, monkeypatch, so_tam, tt):
    """`lenh_quet` hỏi lại bản ghi da_rut THIẾU `rut_va_thay` (di trú) — kết quả không dương tính không được đè."""
    ghi_muc, doc_muc = so_tam
    _gia_app_sources(monkeypatch)
    vd = _nap("vd_quet_okrut_" + tmp_path.name + tt, VD_NGUON)

    def _cam(*_a, **_k):
        raise AssertionError("test ngoại tuyến không được gọi mạng")

    for ten in ("verify_doi_online", "verify_pmid_online", "verify_url_online"):
        monkeypatch.setattr(vd, ten, _cam)
    monkeypatch.setattr(S, "_nap_verify_dashboard", lambda: vd)
    bg = _rut("pmid", PMID)
    del bg["rut_va_thay"]
    ghi_muc({"pmid:" + PMID: bg})
    hoi = []
    monkeypatch.setattr(S, "kiem_rut_bai", lambda ps: hoi.extend(ps) or {p: {"status": tt} for p in ps})
    S.lenh_quet([_trang_pmid(tmp_path)], 1)
    assert hoi == [PMID], "phải đúng nhánh hỏi lại bản ghi di trú"
    moi = doc_muc()["pmid:" + PMID]
    _giu_nguyen_phan_quyet(moi)
    assert moi["kiem_khong_xac_nhan"]["ket_qua"] == tt
    assert moi.get("quan_ngai") is (True if tt == "expression_of_concern" else None)


@pytest.mark.parametrize("tt", ["ok", "unresolved", "expression_of_concern"])
def test_kiem_rut_bai_theo_doi_khong_ha_ban_ghi_da_rut(monkeypatch, tt):
    hoi = _gia_app_sources(monkeypatch, crossref_check=lambda ds: {d: {"status": tt} for d in ds})
    monkeypatch.setattr(Path, "exists",
                        lambda self, _g=Path.exists: True if str(self).endswith("crossref_retraction.py") else _g(self))
    monkeypatch.setattr(S, "ghi_so", lambda so: None)
    bg = _rut("doi", DOI)
    del bg["rut_va_thay"]
    muc = {"doi:" + DOI: bg}
    S.kiem_rut_bai_theo_doi(muc, {"doi:" + DOI: {TEN}}, {"muc": muc})
    assert hoi == [DOI]
    _giu_nguyen_phan_quyet(muc["doi:" + DOI])
    assert muc["doi:" + DOI]["kiem_khong_xac_nhan"] == {"luc": muc["doi:" + DOI]["kiem_khong_xac_nhan"]["luc"],
                                                       "ket_qua": tt, "nguon": "crossref"}


def test_kiem_rut_bai_theo_doi_ket_qua_rut_van_cap_nhat(monkeypatch):
    """Hồi quy chiều ngược: kết quả DƯƠNG TÍNH vẫn được ghi (bổ sung `rut_va_thay` cho bản ghi di trú)."""
    _gia_app_sources(monkeypatch, crossref_check=lambda ds: {d: {"status": "retracted", "retract_and_replace": True}
                                                              for d in ds})
    monkeypatch.setattr(Path, "exists",
                        lambda self, _g=Path.exists: True if str(self).endswith("crossref_retraction.py") else _g(self))
    monkeypatch.setattr(S, "ghi_so", lambda so: None)
    bg = _rut("doi", DOI)
    del bg["rut_va_thay"]
    muc = {"doi:" + DOI: bg}
    S.kiem_rut_bai_theo_doi(muc, {"doi:" + DOI: {TEN}}, {"muc": muc})
    assert muc["doi:" + DOI]["rut_va_thay"] is True
    assert muc["doi:" + DOI]["kiem_rut_luc"] != MOC_CU


def test_kiem_rut_lai_eoc_khong_ha_phan_quyet_rut(monkeypatch, so_tam):
    ghi_muc, doc_muc = so_tam
    ghi_muc({"pmid:" + PMID: _rut("pmid", PMID)})
    monkeypatch.setattr(S, "kiem_rut_bai", lambda ps: {p: {"status": "expression_of_concern"} for p in ps})
    S.kiem_rut_lai_dich_danh(["pmid:" + PMID])
    bg = doc_muc()["pmid:" + PMID]
    _giu_nguyen_phan_quyet(bg)
    assert bg["quan_ngai"] is True, "EoC mới vẫn phải được GHI NHẬN bằng cờ dính"
    assert S._ban_ghi_cong("pmid:" + PMID, bg)["tinh_trang"] == "retracted"


def test_kiem_rut_lai_eoc_ban_ghi_chua_rut_van_ghi_nhu_cu(monkeypatch, so_tam):
    ghi_muc, doc_muc = so_tam
    ok = _rut("pmid", PMID, ghi_chu_rut="ok", da_rut=False)
    del ok["da_rut"], ok["rut_va_thay"]
    ghi_muc({"pmid:" + PMID: ok})
    monkeypatch.setattr(S, "kiem_rut_bai", lambda ps: {p: {"status": "expression_of_concern"} for p in ps})
    S.kiem_rut_lai_dich_danh(["pmid:" + PMID])
    bg = doc_muc()["pmid:" + PMID]
    assert bg["ghi_chu_rut"] == "expression_of_concern" and bg["quan_ngai"] is True
    assert "kiem_khong_xac_nhan" not in bg


# ── 3. Lệnh sửa dữ liệu bản ghi trộn ───────────────────────────────────────────────────────────────────────────────

def test_sua_phan_quyet_tron_chay_kho_khong_ghi(so_tam, capsys):
    ghi_muc, doc_muc = so_tam
    tron = _rut("pmid", PMID, ghi_chu_rut="ok", kiem_rut_luc="2026-11-29T21:31:08")
    ghi_muc({"pmid:" + PMID: tron, "pmid:39990009": _rut("pmid", "39990009")})
    assert S.ban_ghi_phan_quyet_tron(doc_muc()) == ["pmid:" + PMID]
    assert S.sua_phan_quyet_tron(ap_dung=False) == 1
    assert doc_muc()["pmid:" + PMID]["ghi_chu_rut"] == "ok", "chạy khô không được ghi"
    assert "Chạy khô" in capsys.readouterr().out


def test_sua_phan_quyet_tron_ap_dung_giu_dau_vet_va_moc(so_tam):
    ghi_muc, doc_muc = so_tam
    tron = _rut("pmid", PMID, ghi_chu_rut="ok", kiem_rut_luc="2026-11-29T21:31:08", sua_loi_bi_rut=True,
                thong_bao_ids=["39990002"])
    ghi_muc({"pmid:" + PMID: tron})
    assert S.sua_phan_quyet_tron(ap_dung=True) == 0
    bg = doc_muc()["pmid:" + PMID]
    assert bg["ghi_chu_rut"] == "retracted"
    assert bg["kiem_rut_luc"] == "2026-11-29T21:31:08", "không đoán lại mốc kiểm"
    assert bg["kiem_khong_xac_nhan"] == {"luc": "2026-11-29T21:31:08", "ket_qua": "ok", "nguon": "pubmed"}
    assert bg["thong_bao_ids"] == ["39990002"] and bg["sua_loi_bi_rut"] is True, "dấu vân miễn trừ phải giữ nguyên"
    assert S.sua_phan_quyet_tron(ap_dung=False) == 0, "sau khi sửa không còn bản ghi trộn"


def test_cli_sua_phan_quyet_tron_noi_day(so_tam, monkeypatch):
    ghi_muc, doc_muc = so_tam
    ghi_muc({"pmid:" + PMID: _rut("pmid", PMID, ghi_chu_rut="ok")})
    monkeypatch.setattr(sys, "argv", ["so_xac_minh_nguon.py", "--sua-phan-quyet-tron"])
    assert S.main() == 1
    monkeypatch.setattr(sys, "argv", ["so_xac_minh_nguon.py", "--sua-phan-quyet-tron", "--ap-dung"])
    assert S.main() == 0
    assert doc_muc()["pmid:" + PMID]["ghi_chu_rut"] == "retracted"
