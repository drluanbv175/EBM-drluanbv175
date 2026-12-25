#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phiếu rà định kỳ tự đo lại giữa hai kỳ tháng, và sổ độ phủ nêu thư mục còn sót (BH207, 25/12/2026).

Bác sĩ 25/12/2026: «- **Tình trạng cập nhật:** ⚪ Chưa được rà soát định kỳ hãy đưa vào tác vụ tháng để không tất cả các vấn đề luôn được cập nhật
định kỳ». Đo hôm đó: phiếu tháng 12 lập ngày 01/12 nên mọi thư mục EndNote tạo sau đó mang nhãn trên tới kỳ tháng sau. Fixture tự dựng ở thư
mục tạm: không mở EndNote, không mạng, không PII. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
GIO = dt.datetime(2026, 12, 25, 9, 0)


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


CN = _nap("_t_cn_1225", "cap_nhat_thang_thu_muc_endnote.py")
SD = _nap("_t_sd_1225", "so_do_phu_van_de.py")
X = _nap("_t_x_1225", "xuat_obsidian.py")


def _tm(gid, **k):
    return {"group_id": gid, "ten": "Thư mục %s" % gid, "nhom": "d", "khong_do": [], **k}


def _ghi_phieu(dash: Path, thang: str, thu_muc: list, **k) -> Path:
    p = dash / "derivatives" / (CN.TIEN_TO_TEP + thang + ".json")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"thang": thang, "sinh_luc": "2026-12-01T09:18", "thu_muc": thu_muc, **k}, ensure_ascii=False), encoding="utf-8")
    return p


CAY = {"nhom": [{"group_id": 1, "ten": "Gút", "rec": [1, 2]}, {"group_id": 2, "ten": "Zona", "rec": [3, 4]}, {"group_id": 3, "ten": "_Chờ xếp", "rec": [1]},
                {"group_id": 4, "ten": "Trống", "rec": []}, {"group_id": 5, "ten": "Chỉ còn rác", "rec": [4]}, {"group_id": 6, "ten": "Lạ", "rec": [99]}],
       "ban_ghi": {"1": ["11", "", "2026", False], "2": ["12", "", "2026", False], "3": ["13", "", "2026", False], "4": ["14", "", "2026", True]}}


# ───────────────────────── phiếu nào, thư mục nào còn sót ─────────────────────────
def test_phieu_moi_nhat_lui_qua_phieu_hong_va_phieu_khong_ma(tmp_path):
    assert CN.phieu_moi_nhat(tmp_path) is None
    cu = _ghi_phieu(tmp_path, "2026-11", [_tm(1)])
    _ghi_phieu(tmp_path, "2026-12", [_tm(None)])  # lập lúc không đọc được thư viện EndNote
    (tmp_path / "derivatives" / (CN.TIEN_TO_TEP + "2027-01.json")).write_text("{hỏng", encoding="utf-8")
    assert CN.phieu_moi_nhat(tmp_path)[0] == cu


def test_thu_muc_chua_vao_cung_luat_chon_voi_phieu():
    chua = CN.thu_muc_chua_vao(CAY, {"thu_muc": [_tm(1)]})
    assert chua == [{"group_id": 2, "ten": "Zona", "so_bai": 1}], "bỏ «_…», thư mục trống, thư mục chỉ còn bài trong thùng rác; bài trong rác không đếm"
    assert CN.thu_muc_chua_vao(CAY, {"thu_muc": [_tm(1), _tm(2)]}) == []
    for cay, phieu in ((None, {"thu_muc": []}), ({"nhom": []}, {"thu_muc": []}), (CAY, None)):
        assert CN.thu_muc_chua_vao(cay, phieu) is None, "không đo được khác với «không còn thư mục nào sót»"


def _ph(luc="2026-12-24T09:00"):
    return {"sinh_luc": luc, "thu_muc": [_tm(1)]}


@pytest.mark.parametrize("phieu, chua, quet, mau", [
    (_ph(), [{"ten": "Zona"}], None, "1 thư mục chưa có trong phiếu"),
    (_ph(), [], dt.datetime(2026, 12, 25, 8, 45), "lượt quét chứng cứ mới hơn phiếu"),
    (_ph("2026-12-18T08:59"), [], None, "đã đo 7 ngày trước"),
    (_ph("hỏng"), [], None, "không ghi lúc đo"),
])
def test_can_do_lai(phieu, chua, quet, mau):
    assert mau in CN.can_do_lai(phieu, chua, quet, GIO)


@pytest.mark.parametrize("phieu, chua, quet", [
    (_ph(), [], None), (_ph(), None, dt.datetime(2026, 12, 24, 8, 0)), (_ph("2026-12-19T08:59"), [], None), (None, [{"ten": "Zona"}], GIO)])
def test_khong_do_lai_khi_phieu_con_dung_hoac_chua_co_phieu(phieu, chua, quet):
    assert CN.can_do_lai(phieu, chua, quet, GIO) == ""


# ───────────────────────── đo lại: ghi đè đúng phiếu, giữ dấu vết của lượt tháng ─────────────────────────
@pytest.fixture()
def kho(monkeypatch, tmp_path):
    dash = tmp_path / "EBM-Dashboards"
    dash.mkdir()
    kq = {"pt": {"thu_muc": [_tm(1), _tm(2)], "khong_do": []}, "loi": None}
    monkeypatch.setattr(CN, "_goc_du_lieu", lambda ten: tmp_path / ten)
    monkeypatch.setattr(CN, "thu_thap_va_phan_tich", lambda hom_nay, bay_gio: (kq["pt"], kq["loi"], {}))
    monkeypatch.setattr(CN, "viec_muc", lambda pt: {})
    monkeypatch.setattr(CN, "dung_phieu", lambda pt, vm, **k: "phiếu %s · %s" % (k["thang"], k["che_do"]))
    monkeypatch.setattr(CN, "de_xuat_watchlist", lambda *a: {})
    monkeypatch.setattr(CN, "ghi_de_xuat", lambda *a: "")
    return dash, kq


def test_do_lai_ghi_de_phieu_cu_va_giu_ket_qua_luot_thang(kho):
    dash, _ = kho
    p = _ghi_phieu(dash, "2026-11", [_tm(1)], che_do="áp dụng", quet={"xong": ["Gút"]}, hoan_thien=[{"ma": 0}])
    for _ in range(2):  # đo lại hai lần cùng ngày: dấu «đo lại» không chồng
        assert CN.do_lai_phieu(dash, GIO) == (True, "2 thư mục")
    d = json.loads(p.read_text(encoding="utf-8"))
    assert [t["group_id"] for t in d["thu_muc"]] == [1, 2] and d["quet"] == {"xong": ["Gút"]} and d["hoan_thien"] == [{"ma": 0}]
    assert d["thang"] == "2026-11" and d["che_do"] == "áp dụng · đo lại 25/12/2026" and d["sinh_luc"] > "2026-12-01"
    assert [x.name for x in (dash / "derivatives").glob("*.json")] == [p.name], "không lập phiếu tháng 12 thay lượt tháng"
    assert p.with_suffix(".md").read_text(encoding="utf-8") == "phiếu 2026-11 · áp dụng · đo lại 25/12/2026"


@pytest.mark.parametrize("pt, loi, mau", [
    (None, "không thấy kho", "không thấy kho"), ({"thu_muc": [_tm(None)], "khong_do": []}, None, "không đọc được thư viện EndNote")])
def test_khong_do_duoc_thi_giu_phieu_cu(kho, pt, loi, mau):
    dash, kq = kho
    p = _ghi_phieu(dash, "2026-12", [_tm(1)])
    truoc, kq["pt"], kq["loi"] = p.read_bytes(), pt, loi
    xong, chu = CN.do_lai_phieu(dash, GIO)
    assert not xong and mau in chu and p.read_bytes() == truoc


def test_khong_lap_phieu_dau_va_khong_ghi_kho_khac(kho, tmp_path):
    dash, _ = kho
    assert CN.do_lai_phieu(dash, GIO)[0] is False and not (dash / "derivatives").exists()
    khac = tmp_path / "khac" / "EBM-Dashboards"
    p = _ghi_phieu(khac, "2026-12", [_tm(1)])
    truoc = p.read_bytes()
    assert CN.do_lai_phieu(khac, GIO)[0] is False and p.read_bytes() == truoc


# ───────────────────────── nối vào lượt tuần và lượt tháng ─────────────────────────
def _goc(tmp_path: Path, cay=CAY) -> Path:
    (tmp_path / "state").mkdir(exist_ok=True)
    (tmp_path / "EBM-Dashboards").mkdir(exist_ok=True)
    if cay is not None:
        (tmp_path / "state" / "endnote-cay-chuyen-khoa.json").write_text(json.dumps(cay), encoding="utf-8")
    return tmp_path


def test_ra_dinh_ky_neu_ten_thu_muc_con_sot(tmp_path):
    goc = _goc(tmp_path)
    assert SD.ra_dinh_ky(goc, CN)["do_duoc"] is False
    _ghi_phieu(goc / "EBM-Dashboards", "2026-12", [_tm(1, cho_quet=[{"watchlist": "Gút", "ngay_ban": "2026-12-24"}])])
    r = SD.ra_dinh_ky(goc, CN)
    assert r["do_duoc"] and [x["ten"] for x in r["chua_vao"]] == ["Zona"] and r["cho_quet"] == ["Gút"]
    assert "chưa vào phiếu 1 — Zona (1 bài)" in SD.dong_ra_dinh_ky(r)[0] and len(SD.dong_ra_dinh_ky(r)) == 2
    (goc / "state" / "endnote-cay-chuyen-khoa.json").unlink()
    r = SD.ra_dinh_ky(goc, CN)
    assert r["do_duoc"] is False and "⚪ không đo được (không đọc được ảnh chụp cây" in SD.dong_ra_dinh_ky(r)[0], "mất ảnh chụp cây ⇒ ⚪, không phải «chưa vào phiếu 0»"


@pytest.fixture()
def noi(monkeypatch, tmp_path):
    goc, goi, nap_that = _goc(tmp_path), [], SD._nap
    monkeypatch.setattr(CN, "doc_bao_cao_quet", lambda *a: {"bao_cao": []})
    monkeypatch.setattr(CN, "do_lai_phieu", lambda dash, luc: goi.append("đo lại") or (True, "2 thư mục"))
    monkeypatch.setattr(SD, "_nap", lambda ten, tep: CN if tep == "cap_nhat_thang_thu_muc_endnote.py" else nap_that(ten, tep))
    monkeypatch.setattr(SD, "lap_so", lambda *a: goi.append("lập sổ"))
    return goc, goi


def test_luot_co_ghi_do_lai_phieu_truoc_khi_lap_so(noi):
    goc, goi = noi
    _ghi_phieu(goc / "EBM-Dashboards", "2026-12", [_tm(1)])
    dong = []
    SD.chay(goc, GIO.astimezone(), None, ghi=True, ra=dong.append)
    assert goi == ["đo lại", "lập sổ"] and dong[0] == "Đã đo lại phiếu rà định kỳ (1 thư mục chưa có trong phiếu): 2 thư mục"
    goi.clear()
    SD.chay(goc, GIO.astimezone(), None, ghi=False, ra=dong.append)
    assert goi == ["lập sổ"], "lượt chỉ xem không ghi phiếu"


def test_do_lai_hong_thi_van_lap_so_va_noi_ra(noi, monkeypatch):
    goc, goi = noi
    _ghi_phieu(goc / "EBM-Dashboards", "2026-12", [_tm(1)])

    def no(*a):
        raise RuntimeError("vỡ")
    monkeypatch.setattr(CN, "do_lai_phieu", no)
    dong = []
    SD.chay(goc, GIO.astimezone(), None, ghi=True, ra=dong.append)
    assert goi == ["lập sổ"] and "⚪" in dong[0] and "RuntimeError: vỡ" in dong[0]


def test_vault_lui_ve_phieu_doc_duoc(tmp_path):
    _ghi_phieu(tmp_path / "EBM-Dashboards", "2026-11", [_tm(1)])
    _ghi_phieu(tmp_path / "EBM-Dashboards", "2026-12", [_tm(None)])
    assert X.doc_phieu_thang(tmp_path)["thang"] == "2026-11"


@pytest.mark.parametrize("co_phieu, so_bai, ten, loi, cho", [
    (True, 3, "Gút", "", "PHIEU_MOI"), (False, 3, "Gút", "", "PHIEU_VANG"), (True, 0, "Gút", "", "PHIEU_TRONG"), (True, 3, "_Chờ xếp", "", "PHIEU_VIEC"),
    (True, 0, "Gút", "không đọc được nhóm", "PHIEU_VANG"), (True, 3, "Gút", "không đọc được nhóm", "PHIEU_VANG")])
def test_nhan_thu_muc_chua_co_dong_trong_phieu(co_phieu, so_bai, ten, loi, cho):
    """Thư mục đọc lỗi có số bài bằng 0 là KHÔNG ĐO ĐƯỢC, không phải «chưa có bài»."""
    assert X.CK._trang_thai_phieu(None, co_phieu=co_phieu, so_bai=so_bai, ten=ten, loi=loi) == getattr(X.CK, cho)


def test_dong_con_so_do_bang_chinh_so_da_doc(tmp_path):
    """Lời gọi `do` sai thứ tự tham số từng bị nuốt thành ⚪ (25/12/2026): phép thử đo số thật, không chỉ xem có chạy hay không."""
    cs = SD._nap("con_so_khuyen_cao", "con_so_khuyen_cao.py")
    it = {"id": "ITEM-01", "title": "Nên dùng thuốc A", "decision": "apply", "design": "Guideline", "effectText": "Khuyến cáo mạnh.", "pmid": "1"}
    da_doc = {"WebDashboard_Gut_20261225.html": ("s", {"items": [it, {**it, "id": "ITEM-02", "decision": "consider"}]}, ""), "hong.html": ("", None, "x")}
    assert "không đọc được EBM-Dashboards/" in SD.con_so_khuyen_cao(tmp_path, X, da_doc)["ly_do"]
    _goc(tmp_path)
    cs.ghi_tep(tmp_path, {"phien_ban": 1, "muc": {}})
    d = SD.con_so_khuyen_cao(tmp_path, X, da_doc)
    assert d["apply"] == 1 and d["khong"] == 1 and d["cho_doc"] == 0
