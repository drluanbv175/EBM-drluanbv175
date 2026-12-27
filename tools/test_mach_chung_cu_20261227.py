#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — mạch suy luận của một khuyến cáo: tám câu hỏi nối nhau, thiếu số đo thì nói chưa biết, bước hở thành việc
phải giao, vòng khép khi không còn bước hở. Kho dựng tại chỗ, không mạng."""
from __future__ import annotations

import copy
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import ban_do_3d_chung_cu as B  # noqa: E402
import mach_chung_cu as M  # noqa: E402

TEP = "WebDashboard_gut.html"
NAY = dt.date.today().isoformat()
MUC = {"id": "ITEM-01", "title": "Allopurinol khởi liều thấp", "design": "RCT — mù đôi", "population": "Người lớn bị gút", "source": "Bài A 2025", "pmid": "111", "doi": "10.1/ABC",
       "pico": {"P": ["Người lớn bị gút", "match"], "I": ["Allopurinol 100 mg", "match"], "C": ["Giả dược", "match"], "O": ["Cơn gút", "match"]}, "gradeLevel": "high", "gradeSource": "GRADE cao",
       "effectText": "Giảm 30% cơn gút", "decision": "apply", "action": "Bắt đầu 100 mg", "monitoring": "Đo acid uric", "vn": "Có sẵn"}
VD = {"khoa": "gut", "hoi": "Điều trị gút", "ngay": "20261220", "tep": TEP, "truc": {"quet": {"tt": "du", "ngay": NAY}, **{k: {"tt": "du"} for k in ("endnote", "obsidian", "toan_van", "ban_viet")}}}


def _ghi(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(d if isinstance(d, str) else json.dumps(d, ensure_ascii=False), encoding="utf-8")


@pytest.fixture()
def kho(tmp_path, monkeypatch):
    """Kho mà mọi bước đều có câu trả lời; mỗi phép thử làm hỏng một chỗ."""
    M._NHO.clear()
    k = {"items": [copy.deepcopy(MUC)], "summary": {"conclusion": "Chung", "redFlags": ["Sốt cao"]}, "meta": {"question": "Điều trị gút thế nào?"}}
    monkeypatch.setattr(M, "doc_bang", lambda p: k if p.name == TEP else None)
    _ghi(tmp_path / "state/so-do-phu-van-de.json", {"van_de": [VD]})
    _ghi(tmp_path / "state/hang-cho-ban-noi-tiep.json", {"phieu": []})
    _ghi(tmp_path / "state/canh-bao-thuoc-khuyen-cao.json", {"so_ngay": 180, "canh_bao": []})
    _ghi(tmp_path / "state/nhat-quan-lien-bang.json", {"lech": []})
    _ghi(tmp_path / "EBM-Dashboards/.so-xac-minh-nguon.json", {"muc": {"pmid:111": {"loai": "pmid", "xac_minh_luc": NAY, "kiem_rut_luc": NAY}}})
    return tmp_path, k


def _b(kho, vd=VD):
    M._NHO.clear()
    m = M.dung_mach(kho[0], vd)
    return {b["phong"]: b for b in m["buoc"]}, m


def _sua(kho, tep, d):
    _ghi(kho[0] / tep, d)


def test_tam_buoc_dung_thu_tu_phong_cua_ban_do(kho):
    b, m = _b(kho)
    assert [x["phong"] for x in m["buoc"]] == [k["id"] for k in B.KHAU]
    assert {x["tt"] for x in m["buoc"]} == {"on"} and not any(x["lam"] for x in m["buoc"])
    assert all(x["hoi"].endswith("?") and x["dap"] and x["vi_vay"] for x in m["buoc"])
    assert m["ket"] == "Nên áp dụng" and m["cau_hoi"] == "Điều trị gút thế nào?"


def test_chu_y_khoa_giu_nguyen(kho):
    b, m = _b(kho)
    chu = json.dumps(m, ensure_ascii=False)
    for k in ("title", "effectText", "action", "monitoring", "gradeSource", "source"):
        assert MUC[k] in chu


@pytest.mark.parametrize("tep,phong", [("state/hang-cho-ban-noi-tiep.json", "quet"), ("state/canh-bao-thuoc-khuyen-cao.json", "thuoc"), ("EBM-Dashboards/.so-xac-minh-nguon.json", "rut_bai")])
def test_thieu_so_do_la_chua_biet_va_thanh_viec(kho, tep, phong):
    (kho[0] / tep).unlink()
    b, _ = _b(kho)
    assert b[phong]["tt"] == "chua_biet" and b[phong]["lam"]


def test_bai_moi_chua_doc_lam_ket_luan_thanh_tam(kho):
    _sua(kho, "state/hang-cho-ban-noi-tiep.json", {"phieu": [{"dashboard": TEP, "khoang_trong": [{"muc": [1], "ung_vien": [{"pmid": "9", "tieu_de": "Bài mới", "nam": 2026}]}, {"muc": [2], "ung_vien": [{"pmid": "8"}]}]}]})
    b, _ = _b(kho)
    assert b["quet"]["tt"] == "luu_y" and b["quet"]["dap"].startswith("1 bài") and "PMID 9" in b["quet"]["lam"] and "tạm" in b["dung_bang"]["vi_vay"]


@pytest.mark.parametrize("kl,so,ho", [(None, 1, True), ("can_bo_sung", 1, True), ("da_co", 1, False), ("xong", 1, False), ("khong_lien_quan", 0, False)])
def test_canh_bao_thuoc_theo_ket_luan_da_ghi(kho, kl, so, ho):
    _sua(kho, "state/canh-bao-thuoc-khuyen-cao.json", {"so_ngay": 180, "canh_bao": [{"ma": "c1", "co_quan": "FDA", "ngay": NAY, "tieu_de": "Hại gan", "dung": [{"tep": TEP, "ma": "ITEM-01", "decision": "apply"}]}]})
    if kl:
        _sua(kho, "state/canh-bao-thuoc-da-doi-chieu.jsonl", "dòng hỏng\n" + json.dumps({"ma": "c1", "ket_luan": kl}))
    b, _ = _b(kho)
    assert (b["thuoc"]["tt"] == "luu_y") == bool(so) and bool(b["thuoc"]["lam"]) == ho


def test_nguon_da_rut_chan_ket_luan(kho):
    _sua(kho, "EBM-Dashboards/.so-xac-minh-nguon.json", {"muc": {"pmid:111": {"loai": "pmid", "xac_minh_luc": NAY, "kiem_rut_luc": NAY}, "doi:10.1/abc": {"loai": "doi", "da_rut": True}}})
    b, m = _b(kho)
    assert b["rut_bai"]["tt"] == b["dung_bang"]["tt"] == "chan" and "Nên áp dụng" not in m["ket"] and b["rut_bai"]["lam"]


def test_kiem_rut_bai_qua_han_khong_phai_la_sach(kho):
    cu = (dt.date.today() - dt.timedelta(days=90)).isoformat()
    _sua(kho, "EBM-Dashboards/.so-xac-minh-nguon.json", {"muc": {"pmid:111": {"loai": "pmid", "xac_minh_luc": NAY, "kiem_rut_luc": cu}}})
    assert _b(kho)[0]["rut_bai"]["tt"] == "chua_biet"


def test_hai_bang_ghi_khac_nhau_thanh_viec(kho):
    _sua(kho, "state/nhat-quan-lien-bang.json", {"lech": [{"muc": [{"bang": TEP, "id": "ITEM-01"}, {"bang": "khac.html", "id": "ITEM-07", "title": "Ghi khác", "decision": "consider", "gradeLevel": "low"}]}]})
    b, _ = _b(kho)
    assert b["tham_dinh"]["tt"] == "luu_y" and b["tham_dinh"]["lam"] and "Ghi khác" in json.dumps(b["tham_dinh"], ensure_ascii=False)


@pytest.mark.parametrize("khoa,gt,phong", [("effectText", "", "tham_dinh"), ("monitoring", "", "tra_kham")])
def test_bang_thieu_o_thanh_viec(kho, khoa, gt, phong):
    kho[1]["items"][0][khoa] = gt
    b, _ = _b(kho)
    assert b[phong]["tt"] != "on" and b[phong]["lam"]


def test_khong_mot_muc_nao_bi_goi_la_yeu(kho):
    kho[1]["items"][0].update(gradeLevel="na", normativeBasis="drug-label")
    b, _ = _b(kho)
    assert "không có nghĩa là yếu" in b["tham_dinh"]["vi_vay"] and "nhãn thuốc" in b["dung_bang"]["vi_vay"]


def test_pico_lech_thi_noi_la_suy_rong(kho):
    kho[1]["items"][0]["pico"]["P"][1] = "partial"
    b, _ = _b(kho)
    assert b["toan_van"]["tt"] == "luu_y" and "suy rộng: người bệnh" in b["toan_van"]["vi_vay"]


def test_ba_noi_thieu_thanh_viec(kho):
    vd = copy.deepcopy(VD)
    vd["truc"]["endnote"]["tt"] = "thieu"
    assert "EndNote" in _b(kho, vd)[0]["dong_bo"]["lam"]


def test_khong_doc_duoc_bang_hay_ma_la_thi_khong_doan(kho):
    assert M.dung_mach(kho[0], {**VD, "tep": "khong-co.html"}) is None
    assert M.dung_mach(kho[0], VD, "ITEM-99") is None


def test_mo_san_uu_tien_khuyen_cao_bi_canh_bao_cham(kho):
    assert "mới nhất" in M.dang_nghi(kho[0], [VD])["vi_sao"]
    _sua(kho, "state/canh-bao-thuoc-khuyen-cao.json", {"canh_bao": [{"ma": "c1", "ngay": "2026-12-22", "dung": [{"tep": TEP, "ma": "ITEM-01", "decision": "apply"}]}]})
    M._NHO.clear()
    assert "22/12/2026" in M.dang_nghi(kho[0], [VD])["vi_sao"]
    assert M.dang_nghi(kho[0], []) is None


@pytest.mark.parametrize("tep,d,phong,co", [
    ("state/hang-cho-ban-noi-tiep.json", {"phieu": [{"dashboard": TEP, "khoang_trong": [{"muc": [1], "ung_vien": [{"pmid": "9"}]}]}]}, "quet", ["--da-xem", "--chu-de gut ", "--item ITEM-01", "hang_cho_ban_noi_tiep.py --ghi", "bác sĩ xác thực"]),
    ("state/canh-bao-thuoc-khuyen-cao.json", {"canh_bao": [{"ma": "c1", "dung": [{"tep": TEP, "ma": "ITEM-01"}]}]}, "thuoc", ["--ghi-doi-chieu", "mã c1", "bác sĩ xác thực"]),
    ("EBM-Dashboards/.so-xac-minh-nguon.json", {"muc": {}}, "rut_bai", ["--kiem-rut-bang " + TEP]),
])
def test_buoc_ho_noi_ro_khep_o_so_nao(kho, tep, d, phong, co):
    _sua(kho, tep, d)
    b, m = _b(kho)
    assert all(x in b[phong]["khep"] for x in co), b[phong]["khep"]
    assert all(bool(x["lam"]) == bool(x["khep"]) for x in m["buoc"]) and b[phong]["khep"] in M.viet(m)


def test_lenh_khep_dung_co_that_cua_cong_cu():
    """Lệnh in ra cho agent phải là cờ có thật; cờ đổi tên thì vòng không bao giờ khép được."""
    for tep, co in (("tim_chung_cu_khoang_trong", ("--da-xem", "--ket-luan", "--ly-do", "--chu-de", "--item", "--ghi")), ("hang_cho_ban_noi_tiep", ("--ghi",)), ("so_do_phu_van_de", ("--ghi",)),
                    ("canh_bao_thuoc_khuyen_cao", ("--ghi-doi-chieu", "--ket-luan", "--ghi-chu", "--ghi")), ("so_xac_minh_nguon", ("--kiem-rut-bang",))):
        ma = (TOOLS / f"{tep}.py").read_text(encoding="utf-8")
        assert all(f'add_argument("{c}"' in ma for c in co), tep


def test_sua_chu_cua_bang_luon_dung_o_bac_si(kho):
    kho[1]["items"][0].update(effectText="", monitoring="")
    b, _ = _b(kho)
    assert "bác sĩ xác thực" in b["tham_dinh"]["khep"] and "bác sĩ xác thực" in b["tra_kham"]["khep"]


def test_bai_moi_cua_bang_khac_khong_tinh_sang_day(kho):
    _sua(kho, "state/hang-cho-ban-noi-tiep.json", {"phieu": [{"dashboard": "khac.html", "khoang_trong": [{"muc": [1], "ung_vien": [{"pmid": "9"}]}]}]})
    assert _b(kho)[0]["quet"]["tt"] == "on"


def test_mo_san_chon_khuyen_cao_co_nguon_dung_vung(kho):
    """Cảnh báo mới nhất chạm khuyến cáo chưa kiểm rút bài: mở khuyến cáo kế tiếp đã kiểm, không mở cái còn hở nguồn."""
    kho[1]["items"].append({**copy.deepcopy(MUC), "id": "ITEM-02", "pmid": "222", "doi": ""})
    _sua(kho, "state/canh-bao-thuoc-khuyen-cao.json", {"canh_bao": [{"ma": m, "ngay": n, "dung": [{"tep": TEP, "ma": i, "decision": "apply"}]} for m, n, i in (("c2", "2026-12-23", "ITEM-02"), ("c1", "2026-12-22", "ITEM-01"))]})
    M._NHO.clear()
    assert M.dang_nghi(kho[0], [VD])["muc"] == "ITEM-01"


RUT = {"loai": "pmid", "gia_tri": "111", "da_rut": True, "thong_bao_ids": ["999"]}


@pytest.mark.parametrize("bg,khai,ky,tt", [
    ({"rut_va_thay": True}, True, False, "luu_y"), ({"rut_va_thay": True}, False, False, "chan"), ({}, True, False, "chan"),
    ({"sua_loi_bi_rut": True}, False, True, "luu_y"), ({"sua_loi_bi_rut": True}, False, False, "chan"), ({}, False, True, "chan"),
])
def test_rut_bai_da_giai_khong_bao_do_gia_con_lai_van_chan(kho, bg, khai, ky, tt):
    """Đo thật 27/12/2026: hai khuyến cáo bị tô «Bài đã bị rút» dù bác sĩ đã ký hoặc bảng đã trích bản thay."""
    if khai:
        kho[1]["items"][0]["replacementNoticePmid"] = "999"
    _sua(kho, "EBM-Dashboards/.so-xac-minh-nguon.json", {"muc": {"pmid:111": {**RUT, **bg}}})
    _sua(kho, "EBM-Dashboards/rut-bai-da-xem-xet.json", {"muc": [{"khoa": "pmid:111", "thong_bao_ids": ["999"], "da_xem_boi": "Bác sĩ A", "ngay": "2026-09-24", "ly_do": "Đã đọc thông báo rút của bản đính chính"}] if ky else []})
    b, m = _b(kho)
    assert b["rut_bai"]["tt"] == tt and (b["dung_bang"]["tt"] == "chan") == (tt == "chan")


def test_chu_ky_cho_thong_bao_khac_khong_tinh(kho):
    _sua(kho, "EBM-Dashboards/.so-xac-minh-nguon.json", {"muc": {"pmid:111": {**RUT, "sua_loi_bi_rut": True, "thong_bao_ids": ["999", "1000"]}}})
    _sua(kho, "EBM-Dashboards/rut-bai-da-xem-xet.json", {"muc": [{"khoa": "pmid:111", "thong_bao_ids": ["999"], "da_xem_boi": "Bác sĩ A", "ngay": "2026-09-24", "ly_do": "Đã đọc thông báo rút của bản đính chính"}]})
    assert _b(kho)[0]["rut_bai"]["tt"] == "chan"
