# -*- coding: utf-8 -*-
"""Đề xuất watchlist từ phiếu tháng thư mục EndNote — vòng đời trọn (02/12/2026).

Sự cố: (1) phiếu tháng sinh lại khối `_de_xuat_thu_muc_endnote` với `queries: null` ⇒ truy vấn 4 tầng + số đo mà phiên
Claude đã soạn bị xoá mỗi tháng; (2) không có lệnh ghi xác định để thêm chủ đề MỚI vào watchlist sau khi bác sĩ duyệt
(gói NTD-03 thiếu «lệnh ghi»); (3) dòng 👤 trình bác sĩ dù chưa có số đo sản lượng. Bộ test khoá cả ba.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ap_dung_de_xuat_watchlist as A  # noqa: E402
import cap_nhat_thang_thu_muc_endnote as cn  # noqa: E402
import kiem_san_luong_giam_sat as SL  # noqa: E402
import nguyen_tac_duyet as N  # noqa: E402

HOM_NAY = dt.date(2026, 12, 2)
KHOI = '("functional dyspepsia"[ti] OR gastroparesis[ti])'


def _tang() -> list[dict]:
    return [
        {"tang": "guideline", "query": f"{KHOI} AND (guideline[pt])", "datetype": "pdat", "loc_thiet_ke": False},
        {"tang": "sr_ma", "query": f"{KHOI} AND (systematic review[pt])", "datetype": "pdat", "loc_thiet_ke": True},
        {"tang": "rct", "query": f"{KHOI} AND randomized controlled trial[pt]", "datetype": "pdat", "loc_thiet_ke": True},
        {"tang": "moi_vao_pubmed", "query": f"{KHOI} AND (trial[ti])", "datetype": "edat", "loc_thiet_ke": False},
    ]


def _muc(goc="NaoRuot", ten="Rối loạn não–ruột", tt="DA_SOAN", tong=68, **kw) -> dict:
    m = {"thu_muc": f"EBM · {goc}", "group_id": 7, "dashboard": f"WebDashboard_EBM_VanDeCuThe_{goc}_20261129.html",
         "chu_de_goc": goc, "topic_de_xuat": ten, "query": "functional dyspepsia gastroparesis guideline",
         "queries": _tang(), "san_luong_90_ngay": {"tong": tong, "do_luc": "2026-12-02T22:10"}, "trang_thai": tt}
    m.update(kw)
    return m


def _bo_tep(tmp_path: Path, muc: list[dict], muc_gs: dict | None = None, topics: list | None = None):
    wl = {"_updated": "2026-11-30", "topics": topics if topics is not None else [{"topic": "Cũ", "query": "x", "active": True}]}
    gs = {"_about": "ánh xạ", "muc": muc_gs if muc_gs is not None else {"Cu": "Cũ"}, "khong_can": {}}
    dx = {"topics": [], cn.KHOA_DE_XUAT: {"thang": "2026-12", "chu_de": muc}}
    ps = []
    for ten, d in (("watchlist.json", wl), ("giam-sat-chu-de.json", gs), ("watchlist.de-xuat.json", dx)):
        p = tmp_path / ten
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        ps.append(p)
    return ps


def _chay(ps, *co) -> int:
    wl, gs, dx = ps
    return A.main(["--thu-muc-endnote", "--watchlist", str(wl), "--giam-sat", str(gs), "--de-xuat", str(dx), *co])


# ───────────── hằng số hai bên khớp (không trôi) ─────────────

def test_hang_so_khop_giua_cac_cong_cu():
    assert A.KHOA_THU_MUC == cn.KHOA_DE_XUAT
    assert A.NGUONG_MU == SL.NGUONG_MU
    assert (A.TT_CHUA_SOAN, A.TT_DA_AP_DUNG) == (cn.TT_CHUA_SOAN, cn.TT_DA_AP_DUNG)


# ───────────── (1) phiếu tháng không xoá bản đã soạn ─────────────

def test_ghi_de_xuat_giu_ban_da_soan_cap_nhat_du_kien_phieu(tmp_path):
    tep = tmp_path / "watchlist.de-xuat.json"
    da_soan = _muc()
    tep.write_text(json.dumps({"khac": 1, cn.KHOA_DE_XUAT: {"chu_de": [da_soan]}}, ensure_ascii=False),
                   encoding="utf-8", newline="\n")
    moi = {"thang": "2027-01", "chu_de": [
        {"thu_muc": "EBM · tên mới", "group_id": 9, "dashboard": "WebDashboard_EBM_VanDeCuThe_NaoRuot_20270105.html",
         "chu_de_goc": "NaoRuot", "topic_de_xuat": "x", "query": None, "queries": None, "trang_thai": cn.TT_CHUA_SOAN},
        {"thu_muc": "EBM · khác", "chu_de_goc": "Khac", "queries": None, "trang_thai": cn.TT_CHUA_SOAN}]}
    cn.ghi_de_xuat(tep, moi)
    d = json.loads(tep.read_text(encoding="utf-8"))
    a, b = d[cn.KHOA_DE_XUAT]["chu_de"]
    assert a["queries"] == _tang() and a["san_luong_90_ngay"]["tong"] == 68 and a["trang_thai"] == "DA_SOAN"
    assert a["topic_de_xuat"] == "Rối loạn não–ruột"
    assert (a["thu_muc"], a["group_id"], a["dashboard"]) == ("EBM · tên mới", 9,
                                                             "WebDashboard_EBM_VanDeCuThe_NaoRuot_20270105.html")
    assert b["chu_de_goc"] == "Khac" and b["queries"] is None
    assert d["khac"] == 1


def test_ghi_de_xuat_muc_chua_soan_va_muc_roi_khoi_phieu_nhu_cu(tmp_path):
    tep = tmp_path / "watchlist.de-xuat.json"
    tep.write_text(json.dumps({cn.KHOA_DE_XUAT: {"chu_de": [
        _muc(goc="DaCo"), {"chu_de_goc": "X", "queries": None, "trang_thai": cn.TT_CHUA_SOAN}]}}, ensure_ascii=False),
        encoding="utf-8", newline="\n")
    moi = {"thang": "2027-01", "chu_de": [{"chu_de_goc": "X", "queries": None, "trang_thai": cn.TT_CHUA_SOAN,
                                           "thu_muc": "T"}]}
    cn.ghi_de_xuat(tep, moi)
    ds = json.loads(tep.read_text(encoding="utf-8"))[cn.KHOA_DE_XUAT]["chu_de"]
    assert [m["chu_de_goc"] for m in ds] == ["X"]   # «DaCo» không còn trong phiếu (đã có watchlist canh) ⇒ rơi


def test_ghi_de_xuat_khong_doi_khi_chi_khac_phan_da_soan(tmp_path):
    tep = tmp_path / "watchlist.de-xuat.json"
    tep.write_text(json.dumps({cn.KHOA_DE_XUAT: {"chu_de": [_muc()]}}, ensure_ascii=False), encoding="utf-8",
                   newline="\n")
    m = _muc()
    moi = {"chu_de": [{k: m[k] for k in ("thu_muc", "group_id", "dashboard", "chu_de_goc")} | {"queries": None,
                                                                                                "trang_thai": cn.TT_CHUA_SOAN}]}
    assert cn.ghi_de_xuat(tep, moi).startswith("=")
    assert not list(tmp_path.glob("*.bak-*"))


# ───────────── (3) dòng hòm việc theo trạng thái thật ─────────────

def _phieu(tmp_path: Path, muc: list[dict]) -> Path:
    dash = tmp_path / "EBM-Dashboards"
    (dash / "derivatives").mkdir(parents=True)
    cn.tep_phieu(dash, "2026-12")[1].write_text(json.dumps({"thu_muc": [{"nhom": "b"}] * len(muc)}), encoding="utf-8",
                                                 newline="\n")
    (dash / "watchlist.de-xuat.json").write_text(json.dumps({cn.KHOA_DE_XUAT: {"chu_de": muc}}, ensure_ascii=False),
                                                 encoding="utf-8", newline="\n")
    return dash


def test_dong_b_da_soan_va_do_thi_trinh_kem_so_do_va_lenh_xem_truoc(tmp_path):
    dash = _phieu(tmp_path, [_muc(), _muc(goc="GanMatTuy", ten="Gan–mật–tụy", tong=416)])
    u, ai, v, lenh = cn.giac_quan(dash, HOM_NAY)[0][-1]
    assert ai == "👤" and "NaoRuot 68; GanMatTuy 416 bản ghi" in v and "ĐÃ SOẠN" in v
    assert "--thu-muc-endnote" in lenh and "chạy khô" in lenh
    g = N.goi_duyet(v, lenh, N.phan_loai(v, lenh), hom_nay=HOM_NAY)
    assert N.phan_loai(v, lenh) == "TQ-04"
    assert g["bon_tru"]["san_sang_quyet"], g["bon_tru"]["con_thieu"]
    assert g["lenh_ghi"].startswith("python3 tools/ap_dung_de_xuat_watchlist.py --thu-muc-endnote --ap-dung")


def test_dong_b_da_soan_ma_chua_do_san_luong_van_la_viec_he(tmp_path):
    dash = _phieu(tmp_path, [_muc(), _muc(goc="B", san_luong_90_ngay=None)])
    r = cn.giac_quan(dash, HOM_NAY)[0][-1]
    assert r[1] == "🤖" and "1/2" in r[2] and "chưa đo sản lượng" in r[2]


def test_dong_b_moi_muc_da_ap_dung_thi_het_viec(tmp_path):
    dash = _phieu(tmp_path, [_muc(tt=cn.TT_DA_AP_DUNG), _muc(goc="B", tt=cn.TT_DA_AP_DUNG)])
    viec, chet = cn.giac_quan(dash, HOM_NAY)
    assert chet is None and not any("watchlist" in v for _u, _ai, v, _l in viec)


def test_dong_b_muc_da_ap_dung_khong_dem_vao_viec_con_lai(tmp_path):
    dash = _phieu(tmp_path, [_muc(tt=cn.TT_DA_AP_DUNG), _muc(goc="B", tt=cn.TT_CHUA_SOAN, queries=None)])
    r = cn.giac_quan(dash, HOM_NAY)[0][-1]
    assert r[1] == "🤖" and "1/1" in r[2]


# ───────────── (2) lệnh ghi: thêm chủ đề MỚI + ánh xạ ─────────────

def test_chay_kho_khong_ghi_gi(tmp_path, capsys):
    ps = _bo_tep(tmp_path, [_muc()])
    truoc = [p.read_bytes() for p in ps]
    assert _chay(ps) == 0
    assert [p.read_bytes() for p in ps] == truoc and not list(tmp_path.glob("*.bak-*"))
    out = capsys.readouterr().out
    assert "CHẠY KHÔ" in out and "+ Rối loạn não–ruột" in out and "sản lượng 90 ngày 68" in out


def test_ap_dung_them_chu_de_anh_xa_danh_dau_va_sao_luu(tmp_path):
    ps = _bo_tep(tmp_path, [_muc(), _muc(goc="Khac", ten="Khác", tt=cn.TT_CHUA_SOAN, queries=None)])
    truoc = {p.name: p.read_bytes() for p in ps}
    assert _chay(ps, "--ap-dung") == 0
    wl, gs, dx = (json.loads(p.read_text(encoding="utf-8")) for p in ps)
    assert wl["topics"][0] == {"topic": "Cũ", "query": "x", "active": True}
    assert wl["topics"][1] == {"topic": "Rối loạn não–ruột", "query": "functional dyspepsia gastroparesis guideline",
                               "active": True, "queries": _tang()}
    assert gs["muc"] == {"Cu": "Cũ", "NaoRuot": "Rối loạn não–ruột"} and gs["khong_can"] == {}
    a, b = dx[cn.KHOA_DE_XUAT]["chu_de"]
    assert a["trang_thai"] == cn.TT_DA_AP_DUNG and "ap_dung_luc" in a and b["trang_thai"] == cn.TT_CHUA_SOAN
    baks = sorted(tmp_path.glob("*.bak-*-thu-muc-endnote"))
    assert len(baks) == 3
    for b_ in baks:
        assert b_.read_bytes() == truoc[b_.name.split(".bak-")[0]]
    # chạy lại: không còn gì để thêm, không ghi thêm
    sau = [p.read_bytes() for p in ps]
    assert _chay(ps, "--ap-dung") == 0 and [p.read_bytes() for p in ps] == sau


@pytest.mark.parametrize("sua, thong_diep", [
    ({"topic_de_xuat": "Cũ"}, "ĐÃ có trong watchlist"),
    ({"san_luong_90_ngay": None}, "chưa có số đo sản lượng"),
    ({"san_luong_90_ngay": {"tong": 3}}, "truy vấn MÙ"),
    ({"san_luong_90_ngay": {"tong": True}}, "chưa có số đo sản lượng"),
    ({"query": ""}, "thiếu `query`"),
    ({"chu_de_goc": ""}, "thiếu `chu_de_goc`"),
    ({"queries": _tang()[:3]}, "khác bộ tầng"),
    ({"queries": [dict(q, datetype="pdat") if q["tang"] == "moi_vao_pubmed" else q for q in _tang()]},
     "phải datetype=edat"),
    ({"queries": [dict(q, query=q["query"] + "(") if q["tang"] == "rct" else q for q in _tang()]}, "ngoặc"),
])
def test_de_xuat_khong_hop_le_thi_khong_ghi_gi(tmp_path, capsys, sua, thong_diep):
    ps = _bo_tep(tmp_path, [_muc(**sua)])
    truoc = [p.read_bytes() for p in ps]
    assert _chay(ps, "--ap-dung") == 1
    assert thong_diep in capsys.readouterr().out
    assert [p.read_bytes() for p in ps] == truoc and not list(tmp_path.glob("*.bak-*"))


def test_chu_de_goc_da_anh_xa_toi_muc_khac_bi_tu_choi(tmp_path, capsys):
    ps = _bo_tep(tmp_path, [_muc()], muc_gs={"NaoRuot": "Hội chứng ruột kích thích (IBS)"})
    assert _chay(ps, "--ap-dung") == 1 and "không âm thầm đổi ánh xạ" in capsys.readouterr().out


def test_hai_muc_trung_ten_hoac_trung_goc_bi_tu_choi(tmp_path, capsys):
    ps = _bo_tep(tmp_path, [_muc(), _muc(goc="Khac")])
    assert _chay(ps) == 1 and "hai lần" in capsys.readouterr().out
    ps = _bo_tep(tmp_path, [_muc(), _muc(ten="Tên khác")])
    assert _chay(ps) == 1 and "chủ đề gốc xuất hiện hai lần" in capsys.readouterr().out


def test_loc_chu_de_chi_them_muc_khop(tmp_path):
    ps = _bo_tep(tmp_path, [_muc(), _muc(goc="GanMatTuy", ten="Gan–mật–tụy", tong=416)])
    assert _chay(ps, "--ap-dung", "--chu-de", "gan") == 0
    wl = json.loads(ps[0].read_text(encoding="utf-8"))
    assert [t["topic"] for t in wl["topics"]] == ["Cũ", "Gan–mật–tụy"]
    dx = json.loads(ps[2].read_text(encoding="utf-8"))
    assert [m["trang_thai"] for m in dx[cn.KHOA_DE_XUAT]["chu_de"]] == ["DA_SOAN", cn.TT_DA_AP_DUNG]


def test_ghi_hong_giua_chung_thi_phuc_hoi_tep_da_ghi(tmp_path, monkeypatch, capsys):
    ps = _bo_tep(tmp_path, [_muc()])
    truoc = [p.read_bytes() for p in ps]
    that = A._ghi_nguyen_tu
    dem = {"n": 0}

    def gia(p, d):
        dem["n"] += 1
        if dem["n"] == 2:
            raise OSError("đĩa đầy (giả lập)")
        that(p, d)

    monkeypatch.setattr(A, "_ghi_nguyen_tu", gia)
    assert _chay(ps, "--ap-dung") == 2
    assert "đã chép bản sao lưu đè lại 1 tệp" in capsys.readouterr().out
    assert [p.read_bytes() for p in ps] == truoc


def test_khong_co_khoa_hoac_muc_gs_hong(tmp_path, capsys):
    ps = _bo_tep(tmp_path, [_muc()])
    ps[1].write_text(json.dumps({"muc": []}), encoding="utf-8", newline="\n")
    assert _chay(ps) == 1 and "không có đối tượng `muc`" in capsys.readouterr().out
    ps = _bo_tep(tmp_path, [_muc()])
    ps[2].write_text(json.dumps({"topics": []}), encoding="utf-8", newline="\n")
    assert _chay(ps) == 1 and "không có khoá" in capsys.readouterr().out


def test_duong_topics_cu_khong_doi_hanh_vi(tmp_path):
    """Không có cờ --thu-muc-endnote ⇒ đường cũ (đổi tầng chủ đề có sẵn) — khoá _de_xuat_thu_muc_endnote bị bỏ qua."""
    ps = _bo_tep(tmp_path, [_muc()])
    truoc = [p.read_bytes() for p in ps]
    assert A.main(["--watchlist", str(ps[0]), "--de-xuat", str(ps[2]), "--ap-dung"]) == 0
    assert [p.read_bytes() for p in ps] == truoc
