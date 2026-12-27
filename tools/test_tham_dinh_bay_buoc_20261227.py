#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — Điều phối tổng hệ chứng cứ: mọi kết luận qua cổng bảy bước, mỗi phòng một agent, chỉ tự quyết trong phạm vi
bác sĩ đã giao. Hồ sơ và hòm việc dựng tại chỗ, không đọc kho thật."""
from __future__ import annotations

import copy
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import dieu_phoi_chung_cu as DP  # noqa: E402
import dieu_phoi_tong_chung_cu as TN  # noqa: E402
import hom_viec_mot_cua as HV  # noqa: E402
import tham_dinh_bay_buoc as TD  # noqa: E402

BG = datetime(2026, 12, 27, 18, 0, tzinfo=timezone(timedelta(hours=7)))
UQ = TN.uy_quyen()
HC = DP.doc_json(DP.HIEN_CHUONG)


def _o(diem):
    return {"diem": diem, "can_cu": "đo bằng lệnh"}


@pytest.fixture()
def ho_so():
    return {
        "cau_hoi": "Làm chủ đề nào trước?", "loai": "xu_ly", "nguoi_soan": "dieu-phoi-chung-cu",
        "van_de": {"mo_ta": "Nhiều bảng cũ", "muc_tieu": "Bảng mới nhất", "dieu_kien": "Một triệu token mỗi tuần"},
        "du_lieu": [{"noi_dung": "74 chủ đề cũ", "nguon": "tools/hang_cho_ban_noi_tiep.py", "luc": BG.isoformat()}],
        "bang_chung": [{"nguon": "PMID 1", "chat_luong": "tổng quan hệ thống", "rut_bai": "ok"}],
        "phan_bien": {"nguoi": "tham-dinh-dau-ra", "gia_thuyet": "Bảng cũ nhất cần làm trước", "phan_doi": "Cũ chưa chắc sai", "can_cu": "đối chiếu ngày", "tra_loi": "Xếp theo an toàn thuốc"},
        "phuong_an": [{"ma": "A", "ten": "Giữ nguyên", "giu_nguyen": True}, {"ma": "B", "ten": "Theo mức an toàn"}],
        "tieu_chi": [{"ma": "an_toan", "ten": "An toàn"}, {"ma": "bang_chung", "ten": "Bằng chứng"}, {"ma": "kha_thi", "ten": "Khả thi"}],
        "so_sanh": {"A": {"an_toan": _o(1), "bang_chung": _o(0), "kha_thi": _o(2)}, "B": {"an_toan": _o(2), "bang_chung": _o(2), "kha_thi": _o(1)}},
        "rui_ro": [{"rui_ro": "Vượt trần token", "phong": "làm lần lượt", "dung_khi": "còn dưới 10% trần"}],
        "nhat_quan": {"da_doi_chieu": ["hòm việc"], "mau_thuan": []},
        "ket_luan": {"chon": "B", "noi_dung": "Làm chủ đề có cảnh báo thuốc trước.", "do_chac": "cao", "tu_quyet": True, "dao_nguoc": "đổi lại thứ tự"},
    }


def _dat(h, duong, gt):
    *dau, cuoi = duong
    d = h
    for k in dau:
        d = d[k]
    if gt is KeyError:
        del d[cuoi]
    else:
        d[cuoi] = gt


def test_ho_so_du_bay_buoc_thi_dat(ho_so):
    assert TD.kiem(ho_so, UQ, BG) == []


@pytest.mark.parametrize("buoc", list(TD.BUOC))
def test_thieu_mot_buoc_la_tu_choi(ho_so, buoc):
    del ho_so[buoc]
    assert f"thiếu bước: {TD.BUOC[buoc]}" in TD.kiem(ho_so, UQ, BG)


@pytest.mark.parametrize("duong,gt,neu", [
    (("du_lieu", 0, "nguon"), "", "dữ liệu 1: thiếu nguon"),
    (("du_lieu", 0, "luc"), (BG - timedelta(days=8)).isoformat(), "đo ngoài 7 ngày"),
    (("du_lieu", 0, "luc"), (BG + timedelta(days=1)).isoformat(), "đo ngoài 7 ngày"),
    (("du_lieu", 0, "luc"), KeyError, "thiếu giờ đo"),
    (("bang_chung", 0, "chat_luong"), "", "thiếu chat_luong"),
    (("bang_chung", 0, "rut_bai"), "da_rut", "đã bị rút"),
    (("bang_chung", 0, "rut_bai"), KeyError, "chưa nói đã kiểm rút bài"),
    (("bang_chung", 0, "rut_bai"), "chua_kiem", "không được nói chắc cao"),
    (("phan_bien", "nguoi"), " Dieu-Phoi-Chung-Cu", "không độc lập"),
    (("phan_bien", "can_cu"), "", "phản biện: thiếu can_cu"),
    (("phuong_an", 0, "giu_nguyen"), False, "thiếu phương án giữ nguyên"),
    (("phuong_an", 1, "ma"), "A", "ít nhất hai phương án"),
    (("tieu_chi", 0, "ma"), "nhanh", "an_toan"),
    (("so_sanh", "A", "kha_thi"), KeyError, "ô A × kha_thi"),
    (("so_sanh", "A", "kha_thi", "diem"), 3, "ô A × kha_thi"),
    (("so_sanh", "B", "an_toan", "diem"), 0, "không an toàn"),
    (("so_sanh", "B", "an_toan", "diem"), None, "không an toàn"),
    (("so_sanh", "A", "bang_chung", "diem"), None, "không được nói chắc cao"),
    (("rui_ro", 0, "dung_khi"), "", "rủi ro 1: thiếu dung_khi"),
    (("nhat_quan", "da_doi_chieu"), [], "chưa nêu đã đối chiếu"),
    (("nhat_quan", "mau_thuan"), KeyError, "chưa nói có mâu thuẫn"),
    (("nhat_quan", "mau_thuan"), [{"mo_ta": "hai bảng trái nhau"}], "chưa giải quyết"),
    (("ket_luan", "chon"), "C", "không nằm trong các phương án"),
    (("ket_luan", "do_chac"), "tuyệt đối", "độ chắc"),
    (("ket_luan", "dao_nguoc"), "", "thiếu dao_nguoc"),
    (("ket_luan", "tu_quyet"), KeyError, "chưa nói tự quyết"),
    (("loai",), "TQ-04", "không tự quyết"),
    (("loai",), "TQ-99", "không tự quyết"),
])
def test_ho_so_sai_mot_cho_bi_neu_dich_danh(ho_so, duong, gt, neu):
    _dat(ho_so, duong, gt)
    assert any(neu in x for x in TD.kiem(ho_so, UQ, BG))


def test_chon_phuong_an_thua_moi_mat_bi_tu_choi(ho_so):
    ho_so["so_sanh"]["A"] = {"an_toan": _o(2), "bang_chung": _o(2), "kha_thi": _o(2)}
    assert any("phương án A không kém" in x for x in TD.kiem(ho_so, UQ, BG))


def test_loai_bac_si_giu_van_ghi_duoc_khi_cho_xac_thuc(ho_so):
    ho_so["loai"], ho_so["ket_luan"]["tu_quyet"] = "TQ-04", False
    assert TD.kiem(ho_so, UQ, BG) == []


def test_khuon_mau_chua_dien_khong_qua_cong():
    assert TD.kiem(copy.deepcopy(TD.MAU), UQ, BG)


@pytest.mark.parametrize("la", [None, [], "x", 3])
def test_ho_so_sai_kieu_bi_tu_choi(la):
    assert TD.kiem(la, UQ, BG)


def test_lenh_kiem_chi_ghi_khi_dat_va_co_ghi(ho_so, tmp_path, capsys):
    ho_so["du_lieu"][0]["luc"] = datetime.now().astimezone().isoformat()
    p = tmp_path / "h.json"

    def chay(h, *them):
        p.write_text(json.dumps(h, ensure_ascii=False), encoding="utf-8")
        return TD.main(["kiem", str(p), "--goc", str(tmp_path), *them])
    assert chay({**ho_so, "phan_bien": {}}, "--ghi") == 1 and TD.doc_so(tmp_path) == []
    assert chay(ho_so) == 0 and TD.doc_so(tmp_path) == []
    assert chay(ho_so, "--ghi") == 0 and chay(ho_so, "--ghi") == 0
    so = TD.doc_so(tmp_path)
    assert len(so) == 1 and so[0]["nguoi_quyet"] == "Điều phối tổng hệ chứng cứ"
    assert TD.main(["kiem", str(tmp_path / "khong-co.json")]) == 2


# ── Phạm vi tự quyết ──
@pytest.mark.parametrize("ai,loai,chu,san_sang,mong", [
    ("may", None, "đo lại", True, "xu_ly"), ("bac_si", "TQ-04", "thẻ tuần", True, "xac_thuc"), ("bac_si", "TQ-04", "thẻ tuần", False, "xu_ly"),
    ("bac_si", "TQ-08", "74 chủ đề cần làm mới, 0 USD API", True, "xu_ly"), ("bac_si", "TQ-08", "chủ đề X, khoảng 3 USD", True, "xac_thuc"),
    ("bac_si", "TQ-08", "chủ đề X, khoảng 10 USD", True, "xac_thuc"), ("bac_si", "TQ-08", "chủ đề X: api_khi_can.py --chay", True, "xac_thuc"),
    ("bac_si", "TQ-08", "mua thêm dung lượng", True, "xac_thuc"), ("bac_si", "TQ-15", "bản lưu cũ", True, "xu_ly"),
    ("bac_si", "TQ-09", "đăng nhập", True, "tay"), ("bac_si", None, "việc lạ", True, "xac_thuc"), ("bac_si", "TQ-99", "việc lạ", True, "xac_thuc")])
def test_phan_xu(ai, loai, chu, san_sang, mong):
    assert TN.phan_xu(ai, loai, chu, san_sang, UQ) == mong


def test_hien_chuong_that_khong_lech():
    assert DP.kiem_hien_chuong(HC) == []


@pytest.mark.parametrize("ma", sorted(DP.BAC_SI_GIU))
def test_khong_tu_chuyen_loai_bac_si_giu_sang_tu_quyet(ma):
    h = copy.deepcopy(HC)
    h["uy_quyen"]["tu_quyet"][ma] = {"pham_vi": "x", "khop": "", "tru": ""}
    assert any("loại bác sĩ giữ" in x for x in DP.kiem_hien_chuong(h))


def test_hien_chuong_bat_phong_hai_chu_va_loai_bo_sot():
    h = copy.deepcopy(HC)
    h["phong"][1]["agent"] = h["phong"][0]["agent"]
    assert any(x.startswith("phong: lặp") for x in DP.kiem_hien_chuong(h))
    h = copy.deepcopy(HC)
    h["phong"][0]["agent"] = [h["phong"][0]["agent"], "ke-don-an-toan"]
    assert any("đúng một agent riêng" in x for x in DP.kiem_hien_chuong(h))
    h = copy.deepcopy(HC)
    h["uy_quyen"]["bac_si_xac_thuc"].remove("TQ-01")
    assert any("lệch danh mục thẩm quyền" in x for x in DP.kiem_hien_chuong(h))


def test_agent_phong_phai_biet_dieu_phoi_tong():
    def that(t):
        return (TOOLS.parent / ".claude/agents" / f"{t}.md").read_text(encoding="utf-8")
    a = HC["phong"][0]["agent"]
    assert any(f"agent {a} chưa biết" in x for x in DP.kiem_hien_chuong(HC, agent_md=lambda t: "trống" if t == a else that(t)))


# ── Hòm việc: một dòng của Điều phối tổng ──
def _hom(*ds):
    return [{"ai": ai, "uu": uu, "viec": v, "lenh": lenh, "loai": loai, "goi": {"bon_tru": {"san_sang_quyet": True}}} for ai, uu, v, lenh, loai in ds]


def test_hom_viec_gop_viec_chung_cu_cua_bac_si():
    viec = _hom(("👤", 1, "7 thẻ tuần", "python3 tools/ghi_duyet_the_tuan.py", "TQ-04"), ("👤", 2, "bấm vượt chặn", "xac_nhan_trinh_duyet", "TQ-09"),
                ("👤", 1, "ký cổng G2", "approve_gate", "TQ-01"), ("🤖", 3, "đo lại", "endnote_suc_khoe", None))
    goc = copy.deepcopy(viec)
    ra = TN.mot_dong_hom(viec)
    assert viec == goc and len(ra) == 3
    gop = [v for v in ra if "Điều phối tổng" in v["viec"]]
    assert len(gop) == 1 and gop[0]["ai"] == "👤" and gop[0]["uu"] == 1 and "7 thẻ tuần" in gop[0]["viec"] and "1 thao tác tay" in gop[0]["viec"]
    assert {v["viec"] for v in ra} >= {"ký cổng G2", "đo lại"}


def test_hom_viec_khong_doi_khi_khong_co_viec_chung_cu():
    viec = _hom(("👤", 1, "ký cổng G2", "approve_gate", "TQ-01"))
    assert TN.mot_dong_hom(viec) is viec


def test_gop_hong_thi_hom_viec_in_nhu_cu(monkeypatch, tmp_path):
    monkeypatch.setattr(HV, "REPO", tmp_path)
    viec = _hom(("👤", 1, "7 thẻ tuần", "ghi_duyet_the_tuan", "TQ-04"))
    assert HV.gom_chung_cu(viec) is viec


def test_hom_viec_in_ra_qua_ham_gop(monkeypatch, capsys):
    nhan = {}
    monkeypatch.setattr(HV, "dong_hom", lambda d, **k: nhan.update(k) or [])
    HV.main(["--doc"])
    assert nhan.get("gom") is HV.gom_chung_cu


def test_so_ngay_mo_giu_ngay_cu_va_khong_doan():
    a, b = {"viec": "3 thẻ chờ", "lenh": "x"}, {"viec": "việc mới", "lenh": "y"}
    cu = {TN.khoa_viec(a): "2026-12-20", "đã hết": "2026-01-01"}
    a2 = {"viec": "5 thẻ chờ", "lenh": "x"}  # con số đổi vẫn là cùng một việc
    moi = TN.cap_nhat_ngay_mo(cu, [a2, b], BG)
    assert moi == {TN.khoa_viec(a): "2026-12-20", TN.khoa_viec(b): "2026-12-27"}
    TN.gan_so_ngay([a2, b], {TN.khoa_viec(a): "2026-12-20"}, BG)
    assert a2["so_ngay"] == 7 and b["so_ngay"] is None


def test_khong_doc_duoc_hom_viec_thi_noi_khong_biet():
    assert "chưa biết" in TN.viet({"hom_luc": None})[0]
