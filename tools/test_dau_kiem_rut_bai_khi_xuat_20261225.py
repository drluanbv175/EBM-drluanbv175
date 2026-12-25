"""Bộ năm phải để lại dấu kiểm rút bài trong sổ cho mọi nguồn của bảng — 25/12/2026.

Đo 25/12/2026: 364 nguồn (27 nguồn đang «Áp dụng») không có dấu kiểm trong sổ dù bảng đã qua cổng `--online`, vì cổng tra
PubMed trực tiếp rồi thôi. Kiểm lại bằng `--kiem-rut-lai` ghi được vế «kiểm rút bài» nhưng 350 nguồn vẫn bị xếp «chưa kiểm»
vì thiếu vế «đã xác minh tồn tại». Test ngoại tuyến: sổ tạm, mọi hàm gọi mạng là giả.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
BAY_GIO = dt.datetime.now().isoformat(timespec="seconds")
CU = (dt.datetime.now() - dt.timedelta(days=45)).isoformat(timespec="seconds")

BANG = """<!doctype html><html><body><script>
const DATA = {
  meta:{updated:'2026-12-25', question:'Thử'},
  summary:{conclusion:'x', doNow:[], dontDo:[], redFlags:[]},
  items:[
    {id:'ITEM-01', title:'a', pmid:'10000001', url:'https://example.org/a', references:['Nguồn phụ. PMID 10000002.']},
    {id:'ITEM-02', title:'b', doi:'10.1000/ABC'}
  ]
};
/* ▲▲▲  HẾT KHỐI DATA  ▲▲▲ */
</script></body></html>
"""


def _nap(ten: str, tep: Path):
    sp = importlib.util.spec_from_file_location(ten, tep)
    mod = importlib.util.module_from_spec(sp)
    sys.modules[ten] = mod
    sp.loader.exec_module(mod)
    return mod


@pytest.fixture()
def M(tmp_path, monkeypatch):
    mod = _nap("so_xac_minh_dau_rut_20261225", HERE / "so_xac_minh_nguon.py")
    vd = _nap("verify_dashboard_dau_rut_20261225", VERIFY)
    monkeypatch.setattr(mod, "SO", tmp_path / ".so-xac-minh-nguon.json")
    monkeypatch.setattr(mod, "_nap_verify_dashboard", lambda: vd)
    mod.goi_ton_tai, mod.goi_rut = [], []

    def ton_tai(khoa, _vd, _dcm=None):
        mod.goi_ton_tai.append(khoa)
        loai, _, gt = khoa.partition(":")
        return {"loai": loai, "gia_tri": gt, "xac_minh_luc": BAY_GIO, "tieu_de": "t", "nguon_xac_minh": "gia"}

    def rut(ds):
        mod.goi_rut.extend(ds)
        return {i: {"status": "ok"} for i in ds}

    monkeypatch.setattr(mod, "xac_minh_mot", ton_tai)
    monkeypatch.setattr(mod, "kiem_rut_bai", rut)
    monkeypatch.setattr(mod, "kiem_rut_doi", rut)
    return mod


@pytest.fixture()
def bang(tmp_path):
    f = tmp_path / "WebDashboard_Thu_20261225.html"
    f.write_text(BANG, encoding="utf-8")
    return f


def _so(M, muc: dict) -> None:
    M.SO.write_text(json.dumps({"phien_ban": 1, "muc": muc}), encoding="utf-8")


IDS = ["10000001", "10000002", "10.1000/abc"]


def test_bang_moi_co_du_dau_ca_tai_lieu_tham_khao(M, bang, capsys):
    assert M.kiem_rut_bang([bang]) == 0
    assert M.pham_vi_kiem_rut_bai(IDS)["chua"] == [], "xuất xong mà nguồn vẫn «chưa kiểm rút bài»"
    assert not any(k.startswith("url:") for k in M.goi_ton_tai), "chỉ kiểm PMID/DOI — kiểm URL làm lượt xuất chậm hàng phút"
    assert "3 nguồn PMID/DOI · 0 đã có dấu còn hạn · 3 vừa ghi · 0 chưa kiểm được · 0 bị rút" in capsys.readouterr().out
    assert M.doc_so()["muc"]["pmid:10000002"]["cac_dashboard"] == [bang.name]


def test_dau_rut_co_ma_thieu_ton_tai_thi_bo_sung_ve_con_thieu(M, bang):
    """Đúng ca 25/12: `--kiem-rut-lai` đã ghi `kiem_rut_luc` nhưng bản ghi trần ⇒ vẫn «chưa kiểm»."""
    _so(M, {"pmid:10000001": {"loai": "pmid", "gia_tri": "10000001", "cac_dashboard": ["Cu.html"],
                              "kiem_rut_luc": BAY_GIO, "ghi_chu_rut": "ok"}})
    assert M.pham_vi_kiem_rut_bai(["10000001"])["chua"] == ["10000001"]
    M.kiem_rut_bang([bang])
    bg = M.doc_so()["muc"]["pmid:10000001"]
    assert M.con_hieu_luc(bg) == (True, "") and bg["cac_dashboard"] == ["Cu.html", bang.name]


def test_nguon_con_han_thi_khong_goi_mang_lai(M, bang):
    du = {"xac_minh_luc": BAY_GIO, "kiem_rut_luc": BAY_GIO, "ghi_chu_rut": "ok", "cac_dashboard": []}
    _so(M, {"pmid:10000001": {"loai": "pmid", "gia_tri": "10000001", **du},
            "pmid:10000002": {"loai": "pmid", "gia_tri": "10000002", **du, "kiem_rut_luc": CU},
            "doi:10.1000/abc": {"loai": "doi", "gia_tri": "10.1000/abc", **du}})
    assert M.kiem_rut_bang([bang]) == 0
    assert M.goi_ton_tai == [] and M.goi_rut == ["10000002"], "chỉ được kiểm lại đúng nguồn quá hạn"


def test_khong_tra_duoc_thi_giu_chua_kiem(M, bang, monkeypatch, capsys):
    monkeypatch.setattr(M, "kiem_rut_bai", lambda ds: {})
    assert M.kiem_rut_bang([bang]) == 1
    assert M.pham_vi_kiem_rut_bai(IDS)["chua"] == ["10000001", "10000002"]
    assert "KHÔNG phải sạch" in capsys.readouterr().out


def test_bai_bi_rut_vao_so_ca_khi_khong_xac_minh_duoc_ton_tai(M, bang, monkeypatch, capsys):
    monkeypatch.setattr(M, "xac_minh_mot", lambda *a: None)
    monkeypatch.setattr(M, "kiem_rut_bai", lambda ds: {"10000002": {"status": "retracted"}})
    assert M.kiem_rut_bang([bang]) == 2
    assert [d["gia_tri"] for d in M.dinh_danh_da_rut(IDS)] == ["10000002"]
    assert "1 bị rút" in capsys.readouterr().out


def test_quan_ngai_khong_bi_goi_la_bi_rut(M, bang, monkeypatch, capsys):
    monkeypatch.setattr(M, "kiem_rut_bai", lambda ds: {i: {"status": "expression_of_concern" if i == "10000001" else "ok"} for i in ds})
    assert M.kiem_rut_bang([bang]) == 0
    assert "0 bị rút · 1 có thông báo quan ngại" in capsys.readouterr().out


def test_khong_doc_duoc_bang_thi_noi_khong_do_duoc(M, tmp_path):
    assert M.kiem_rut_bang([tmp_path / "khong-co.html"]) == 3
    assert not M.SO.exists()


def test_cua_vao_dong_lenh(M, bang, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["so_xac_minh_nguon.py", "--kiem-rut-bang", str(bang)])
    assert M.main() == 0 and M.pham_vi_kiem_rut_bai(IDS)["chua"] == []


# ── Bộ năm gọi bước này TRƯỚC cổng ─────────────────────────────────────────────

@pytest.fixture()
def X(monkeypatch, bang):
    mod = _nap("xuat_goi_dau_rut_20261225", HERE / "xuat_goi_cap_nhat.py")
    mod.thu_tu = []
    monkeypatch.setattr(mod, "_dang_kiem_thu", lambda: False)

    def run(cmd, cwd=None, timeout=None):
        mod.thu_tu.append([str(c) for c in cmd])
        return mod.tra

    def cong(*a, **k):
        mod.thu_tu.append("CONG")
        return 3, False, 0

    mod.tra = (0, "✓ pmid:1: ok\nDấu kiểm rút bài: 3 nguồn PMID/DOI · 0 đã có dấu còn hạn · 3 vừa ghi · 0 chưa kiểm được\n")
    monkeypatch.setattr(mod, "run", run)
    monkeypatch.setattr(mod, "_chay_cong", cong)
    return mod


def _xuat(X, monkeypatch, *doi_so) -> int:
    monkeypatch.setattr(sys, "argv", ["xuat_goi_cap_nhat.py", *map(str, doi_so)])
    return X.main()


def test_xuat_online_ghi_dau_truoc_cong(X, bang, monkeypatch, capsys):
    assert _xuat(X, monkeypatch, bang, "--online") == 3
    assert X.thu_tu[0][-2:] == ["--kiem-rut-bang", str(bang.resolve())] and X.thu_tu[1] == "CONG"
    assert "3 vừa ghi" in capsys.readouterr().out


def test_xuat_ngoai_tuyen_khong_goi_mang(X, bang, monkeypatch):
    _xuat(X, monkeypatch, bang)
    assert X.thu_tu == ["CONG"]


def test_buoc_nay_hong_thi_noi_ra_va_cong_van_chay(X, bang, monkeypatch, capsys):
    X.tra = (-9, "QUÁ 600 giây — dừng công cụ con")
    _xuat(X, monkeypatch, bang, "--online")
    assert X.thu_tu[-1] == "CONG" and "KHÔNG ĐO ĐƯỢC (mã -9)" in capsys.readouterr().out
