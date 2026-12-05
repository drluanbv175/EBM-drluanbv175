# -*- coding: utf-8 -*-
"""Đối chiếu BA NƠI — hệ chứng cứ/nghiên cứu ↔ EndNote ↔ Obsidian (02/12/2026).

Bác sĩ: «Kết nối sao thể hiện đồng bộ các trích dẫn áp dụng trong thực hành lâm sàng trong Endnote … Xây dựng cơ chế đồng bộ tự động
giữa hệ thống nghiên cứu y khoa và cập nhật chứng cứ với Endnote và Obsidian».

Đo trước khi làm: đường GHI đã đủ (nạp EndNote, làm mới Obsidian, gắn thẻ ★) — thiếu CHỖ SO: không giác quan nào hỏi «nguồn chính của mục
ÁP DỤNG có THẬT trong EndNote không». Bộ test này khoá bốn lớp: (1) lõi thuần phân loại ba nơi; (2) bộ đọc dữ liệu thật (bằng đồ giả);
(3) ảnh chụp + khoá nền + CLI; (4) giác quan hòm việc `giac_quan_doi_chieu_ba_noi` + dây nối `main()`/`tu_sua_chua`.

Các bất biến CHỈ-ĐỌC · «không đo được ≠ ổn ≠ lỗi» · rút bài bất đối xứng được test thẳng — mỗi cái có test ĐỎ khi bị phá (xem đột biến).
Ngoại tuyến, hermetic (mọi tệp dưới tmp_path, không đọc EndNote/Obsidian/dashboard thật), chạy được Mac/Windows/Linux.
"""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


DC = _nap("_dcbn_test", "doi_chieu_ba_noi.py")
TD = _nap("_tdxv_dcbn_test", "tu_de_xuat_viec.py")
GT = _nap("_gt_dcbn_test", "gan_tag_endnote.py")
SAO, RUT = GT.TAG_AP_DUNG, GT.TAG_RUT_BAI
CHUP_THAT = DC.chup          # giữ bản thật: nhiều test vá `DC.chup` bằng đồ giả gọi lại `anh_mau` (tránh đệ quy)
BAY_GIO = dt.datetime(2026, 12, 2, 12, 0, 0, tzinfo=dt.timezone.utc)


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    """Khoá nền + ảnh chụp vào thư mục tạm; sổ giác quan chết sạch trước mỗi test."""
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(DC, "TEP_KHOA", tmp_path / "khoa" / "doi-chieu-ba-noi.khoa")
    monkeypatch.setattr(DC, "TEP_ANH_CHUP", tmp_path / "state" / "doi-chieu-ba-noi.json")
    monkeypatch.setattr(TD, "_GIAC_QUAN_CHET", [])


# ───────────────────────────── đồ giả dữ liệu ─────────────────────────────
def muc(khoa="pmid:111", chu_de=("A",), dat_sao=True, ten_vault=None):
    loai, _, gt = khoa.partition(":")
    return {"khoa": khoa, "chu_de": list(chu_de), "tieu_de": "Tiêu đề " + khoa, "dat_sao": dat_sao,
            "ten_vault": ten_vault or "%s %s" % (loai.upper(), gt)}


def ban_ghi(rec=1, thung_rac=False, so_tep=1):
    return {"rec": rec, "thung_rac": thung_rac, "so_tep": so_tep}


def endnote(ban_ghi_theo_id=None, tag=None, do_duoc=True, bat=True, so_ban_ghi=10, ly_do=""):
    if not do_duoc:
        return {"bat": bat, "do_duoc": False, "ly_do": ly_do or "không đọc được"}
    return {"bat": True, "do_duoc": True, "ly_do": "", "ban_ghi": ban_ghi_theo_id or {}, "tag": tag or {}, "so_ban_ghi": so_ban_ghi}


def vault(nguon=("PMID 111",), bat=True, do_duoc=True):
    if not bat:
        return {"bat": False, "do_duoc": False, "ly_do": "chưa có bản sao Obsidian", "nguon": None}
    if not do_duoc:
        return {"bat": True, "do_duoc": False, "ly_do": "hỏng", "nguon": None}
    return {"bat": True, "do_duoc": True, "ly_do": "", "nguon": set(nguon)}


def hang(m, en, vt):
    return DC.phan_loai_nguon(m, en, vt, tag_ap_dung=SAO, tag_rut_bai=RUT)


def tt(m, en, vt):
    return hang(m, en, vt)["trang_thai"]


# ───────────────────────────── (1) LÕI THUẦN — phân loại một nguồn ─────────────────────────────
def test_dinh_danh_pmid_va_doi():
    assert DC.nhan_dinh_danh("pmid:123") == "PMID 123"
    assert DC.nhan_dinh_danh("doi:10.1/x") == "DOI 10.1/x"
    assert DC.dinh_danh_tra("pmid:123") == "123"
    assert DC.dinh_danh_tra("doi:10.1/x") == "10.1/x"      # DOI có dấu «/» và «:» bên trong vẫn nguyên


def test_dong_bo_du_ba_noi():
    en = endnote({"111": [ban_ghi(1)]}, {"1": [SAO]})
    h = hang(muc(), en, vault())
    assert h["trang_thai"] == "dong_bo"
    assert (h["endnote"], h["sao"], h["toan_van"], h["obsidian"], h["rut_bai"]) == ("co", "co", True, "co", False)


def test_thieu_endnote_khi_khong_co_ban_ghi_nao():
    assert tt(muc(), endnote({}), vault()) == "thieu_endnote"


def test_chi_con_trong_thung_rac_la_trang_thai_rieng_khong_phai_thieu():
    en = endnote({"111": [ban_ghi(1, thung_rac=True)]}, {"1": [SAO]})
    h = hang(muc(), en, vault())
    assert h["trang_thai"] == "chi_trong_thung_rac" and h["so_ban_ghi"] == 0
    assert h["toan_van"] is None and h["sao"] == "chua_xet"     # bản ghi trong thùng rác KHÔNG tính tệp/thẻ


def test_ban_sao_song_cua_cung_pmid_cuu_nguon_khoi_thung_rac():
    en = endnote({"111": [ban_ghi(1, thung_rac=True), ban_ghi(2, thung_rac=False)]}, {"2": [SAO]})
    assert tt(muc(), en, vault()) == "dong_bo"


def test_thieu_toan_van_khi_moi_ban_ghi_song_deu_khong_co_tep():
    en = endnote({"111": [ban_ghi(1, so_tep=0)]}, {"1": [SAO]})
    assert tt(muc(), en, vault()) == "thieu_toan_van"


def test_mot_trong_hai_ban_ghi_co_tep_la_du_toan_van():
    en = endnote({"111": [ban_ghi(1, so_tep=0), ban_ghi(2, so_tep=2)]}, {"1": [SAO]})
    assert hang(muc(), en, vault())["toan_van"] is True


def test_tep_trong_ban_ghi_o_thung_rac_khong_cuu_toan_van():
    en = endnote({"111": [ban_ghi(1, so_tep=0), ban_ghi(2, thung_rac=True, so_tep=3)]}, {"1": [SAO]})
    assert tt(muc(), en, vault()) == "thieu_toan_van"


def test_dat_luat_sao_ma_chua_gan_the_la_thieu_sao():
    en = endnote({"111": [ban_ghi(1)]}, {})
    assert tt(muc(dat_sao=True), en, vault()) == "thieu_sao"


def test_khong_dat_luat_sao_KHONG_phai_loi_dong_bo():
    """«Không đạt ★» là KẾT QUẢ của luật bác sĩ đã duyệt (≥ 2 nguồn tin cậy…) — không được báo như lỗi đồng bộ, không tự nới luật."""
    en = endnote({"111": [ban_ghi(1)]}, {})
    h = hang(muc(dat_sao=False), en, vault())
    assert h["trang_thai"] == "dong_bo" and h["sao"] == "khong_dat"


def test_the_sao_co_roi_thi_khong_hoi_luat():
    en = endnote({"111": [ban_ghi(1)]}, {"1": [SAO]})
    assert hang(muc(dat_sao=False), en, vault())["sao"] == "co"


def test_rut_bai_tren_ban_ghi_song_la_duong_tinh_va_thang_moi_trang_thai_khac():
    """Rút bài BẤT ĐỐI XỨNG: dấu «đã rút» ở bản ghi còn sống thắng cả thiếu toàn văn/thiếu sao/thiếu Obsidian."""
    en = endnote({"111": [ban_ghi(1, so_tep=0)]}, {"1": [RUT]})
    h = hang(muc(dat_sao=True), en, vault(nguon=()))
    assert h["trang_thai"] == "rut_bai_con_apply" and h["rut_bai"] is True


def test_rut_bai_thang_thieu_toan_van_va_thieu_sao_va_thieu_obsidian():
    en = endnote({"111": [ban_ghi(1, so_tep=0)]}, {"1": [RUT]})
    for vt in (vault(), vault(nguon=()), vault(bat=False)):
        assert tt(muc(dat_sao=True), en, vt) == "rut_bai_con_apply"


def test_the_rut_bai_o_ban_ghi_thung_rac_khong_bao_dong():
    en = endnote({"111": [ban_ghi(1, thung_rac=True)]}, {"1": [RUT]})
    h = hang(muc(), en, vault())
    assert h["trang_thai"] == "chi_trong_thung_rac" and h["rut_bai"] is False


def test_thieu_obsidian_khi_vault_do_duoc_ma_vang_ho_so():
    en = endnote({"111": [ban_ghi(1)]}, {"1": [SAO]})
    h = hang(muc(), en, vault(nguon=("PMID 999",)))
    assert h["trang_thai"] == "thieu_obsidian" and h["obsidian"] == "thieu"


def test_vault_chua_bat_la_chua_bat_khong_phai_thieu():
    en = endnote({"111": [ban_ghi(1)]}, {"1": [SAO]})
    h = hang(muc(), en, vault(bat=False))
    assert h["obsidian"] == "chua_bat" and h["trang_thai"] == "dong_bo"


def test_vault_khong_do_duoc_khong_dem_la_thieu():
    en = endnote({"111": [ban_ghi(1)]}, {"1": [SAO]})
    h = hang(muc(), en, vault(do_duoc=False))
    assert h["obsidian"] == "khong_do" and h["trang_thai"] == "dong_bo"


def test_vault_nguon_none_du_do_duoc_true_cung_la_khong_do():
    en = endnote({"111": [ban_ghi(1)]}, {"1": [SAO]})
    h = hang(muc(), en, {"bat": True, "do_duoc": True, "nguon": None})
    assert h["obsidian"] == "khong_do"


def test_endnote_khong_doc_duoc_thi_moi_nguon_la_khong_do_duoc_khong_phai_thieu():
    """«Không đo được» ≠ «thiếu» (không báo đỏ giả) và ≠ «đồng bộ» (không báo xanh giả)."""
    for en in (endnote(do_duoc=False), endnote(do_duoc=False, bat=False)):
        h = hang(muc(), en, vault())
        assert h["trang_thai"] == "khong_do_duoc" and h["endnote"] == "khong_do"
        assert h["toan_van"] is None and h["sao"] == "chua_xet" and h["rut_bai"] is False


def test_thu_tu_nghiem_trong_cua_cac_trang_thai():
    assert DC.TRANG_THAI == ("khong_do_duoc", "rut_bai_con_apply", "thieu_endnote", "chi_trong_thung_rac", "thieu_toan_van",
                             "thieu_sao", "thieu_obsidian", "dong_bo")


def test_ban_ghi_thieu_khoa_so_tep_khong_ne_ngoai_le():
    en = endnote({"111": [{"rec": 1}]}, {})
    assert tt(muc(dat_sao=False), en, vault()) == "thieu_toan_van"


def test_tieu_de_bi_cat_va_chu_de_toi_da_ba():
    m = muc(chu_de=("A", "B", "C", "D"))
    m["tieu_de"] = "x" * 500
    h = hang(m, endnote({"111": [ban_ghi(1)]}, {"1": [SAO]}), vault())
    assert len(h["tieu_de"]) == 140 and h["chu_de"] == ["A", "B", "C"]


def test_nguon_co_ca_pmid_lan_doi_khop_qua_doi_khi_ban_ghi_thieu_pmid_khong_bao_thieu_endnote():
    """Đo 03/12/2026: 4 nguồn Áp dụng (vd PMID 29368949 + DOI 10.1177/0333102417738202 — ICHD-3, bản ghi 5809 chỉ mang DOI) nằm
    trong EndNote mà bị báo «thiếu EndNote» vì chỉ tra PMID — báo đỏ giả. Khớp BẤT KỲ định danh ⇒ có, và nói ra là khớp phụ."""
    m = dict(muc(), doi_phu="10.1234/x")
    en = endnote({"10.1234/x": [ban_ghi(7)]}, {"7": [SAO]})
    h = hang(m, en, vault())
    assert (h["trang_thai"], h["endnote"], h["so_ban_ghi"], h["khop_dinh_danh_phu"]) == ("dong_bo", "co", 1, True)
    assert tt(muc(), en, vault()) == "thieu_endnote", "không có DOI phụ thì vẫn thiếu — không đoán"


def test_nguon_khop_pmid_truc_tiep_khong_phai_khop_phu_va_cung_ban_ghi_khong_dem_hai_lan():
    m = dict(muc(), doi_phu="10.1234/x")
    en = endnote({"111": [ban_ghi(5)], "10.1234/x": [ban_ghi(5)]}, {"5": [SAO]})
    h = hang(m, en, vault())
    assert (h["so_ban_ghi"], h["khop_dinh_danh_phu"], h["trang_thai"]) == (1, False, "dong_bo")


def test_nguon_ban_ghi_pmid_trong_thung_rac_ma_ban_ghi_doi_con_song_la_co_va_doc_the_cua_ban_song():
    m = dict(muc(), doi_phu="10.1234/x")
    en = endnote({"111": [ban_ghi(5, thung_rac=True)], "10.1234/x": [ban_ghi(9)]}, {"9": [SAO, RUT]})
    h = hang(m, en, vault())
    assert (h["endnote"], h["khop_dinh_danh_phu"], h["trang_thai"]) == ("co", True, "rut_bai_con_apply")


def test_nguon_hai_ban_ghi_khac_nhau_qua_pmid_va_doi_dem_la_hai_ban_ghi_that():
    m = dict(muc(), doi_phu="10.1234/x")
    en = endnote({"111": [ban_ghi(5)], "10.1234/x": [ban_ghi(6)]}, {"5": [SAO]})
    h = hang(m, en, vault())
    assert (h["so_ban_ghi"], h["khop_dinh_danh_phu"]) == (2, False)    # bản trùng thật — không giấu


def test_nguon_chi_trong_thung_rac_qua_ca_hai_dinh_danh_van_la_thung_rac_khong_phai_thieu():
    m = dict(muc(), doi_phu="10.1234/x")
    en = endnote({"10.1234/x": [ban_ghi(6, thung_rac=True)]}, {})
    h = hang(m, en, vault())
    assert (h["trang_thai"], h["khop_dinh_danh_phu"]) == ("chi_trong_thung_rac", False)


# ───────────────────────────── (1b) đề tài + bảng gộp ─────────────────────────────
def test_de_tai_dem_co_thung_rac_thieu_va_rut_bai():
    en = endnote({"1": [ban_ghi(1)], "2": [ban_ghi(2, thung_rac=True)], "4": [ban_ghi(4)]}, {"4": [RUT]})
    r = DC.phan_loai_de_tai({"ma": "DT", "tltk": ["1", "2", "3", "4"]}, en, tag_rut_bai=RUT)
    assert (r["so_tltk"], r["co_trong_endnote"], r["chi_thung_rac"], r["thieu"], r["rut_bai"]) == (4, 2, 1, ["3"], ["4"])


def test_de_tai_tltk_co_ca_pmid_lan_doi_khop_qua_doi_khi_ban_ghi_thieu_pmid_khong_bao_thieu():
    """Đo 03/12/2026: TLTK 36 của C1a (PMID 39944421 + DOI 10.7759/cureus.77345) nằm trong EndNote (bản ghi 6499 chỉ mang DOI)
    mà bị báo «thiếu» vì chỉ tra PMID — báo đỏ giả, lệch công cụ nạp. Khớp BẤT KỲ định danh nào ⇒ có, và NÓI RA là khớp phụ."""
    en = endnote({"10.7/b": [ban_ghi(2)], "3": [ban_ghi(3)], "10.7/c": [ban_ghi(3)]}, {})
    dt_ = {"ma": "DT", "tltk": ["1", "2", "3"], "bi_danh": {"2": ["10.7/b"], "3": ["10.7/c"], "1": ["10.7/a"]}}
    r = DC.phan_loai_de_tai(dt_, en, tag_rut_bai=RUT)
    assert (r["co_trong_endnote"], r["chi_thung_rac"], r["thieu"]) == (2, 0, ["1"])
    assert r["khop_dinh_danh_phu"] == ["2"], "TLTK 3 khớp PMID trực tiếp — không phải khớp phụ"


def test_de_tai_ban_ghi_chinh_trong_thung_rac_ma_dinh_danh_phu_con_song_la_co():
    en = endnote({"2": [ban_ghi(2, thung_rac=True)], "10.7/b": [ban_ghi(9)]}, {"9": [RUT]})
    r = DC.phan_loai_de_tai({"ma": "DT", "tltk": ["2"], "bi_danh": {"2": ["10.7/b"]}}, en, tag_rut_bai=RUT)
    assert (r["co_trong_endnote"], r["chi_thung_rac"], r["thieu"], r["rut_bai"]) == (1, 0, [], ["2"])
    assert r["khop_dinh_danh_phu"] == ["2"]


def test_de_tai_cung_ban_ghi_qua_hai_dinh_danh_khong_dem_hai_lan():
    en = endnote({"2": [ban_ghi(5)], "10.7/b": [ban_ghi(5)]}, {})
    r = DC.phan_loai_de_tai({"ma": "DT", "tltk": ["2"], "bi_danh": {"2": ["10.7/b"]}}, en, tag_rut_bai=RUT)
    assert (r["so_tltk"], r["co_trong_endnote"], r["khop_dinh_danh_phu"]) == (1, 1, [])


def test_de_tai_endnote_khong_do_duoc_thi_so_la_none_khong_phai_khong():
    r = DC.phan_loai_de_tai({"ma": "DT", "tltk": ["1", "2"]}, endnote(do_duoc=False), tag_rut_bai=RUT)
    assert r["co_trong_endnote"] is None and r["chi_thung_rac"] is None and r["thieu"] == [] and r["rut_bai"] == []


def test_de_tai_khong_co_tltk_la_khong_khong_phai_loi():
    r = DC.phan_loai_de_tai({"ma": "DT", "tltk": []}, endnote({}), tag_rut_bai=RUT)
    assert (r["so_tltk"], r["co_trong_endnote"], r["thieu"]) == (0, 0, [])


def _bang(ap_dung, en, vt=None, de_tai=()):
    return DC.doi_chieu(ap_dung, list(de_tai), en, vt or vault(), tag_ap_dung=SAO, tag_rut_bai=RUT)


def test_bang_dem_cong_lai_bang_tong_va_dua_dong_bo_xuong_cuoi():
    ap = {"pmid:1": muc("pmid:1"), "pmid:2": muc("pmid:2"), "pmid:3": muc("pmid:3")}
    en = endnote({"1": [ban_ghi(1)], "3": [ban_ghi(3)]}, {"1": [SAO], "3": [SAO]})
    b = _bang(ap, en, vault(nguon=("PMID 1", "PMID 3")))
    assert b["tong"] == 3 and sum(b["dem"].values()) == 3
    assert b["dem"]["thieu_endnote"] == 1 and b["dem"]["dong_bo"] == 2
    assert [h["trang_thai"] for h in b["hang"]] == ["thieu_endnote", "dong_bo", "dong_bo"]
    assert b["phu"]["co_trong_endnote"] == 2 and b["phu"]["co_sao"] == 2


def test_bang_gom_nguon_thieu_theo_dashboard_dau_tien():
    ap = {"pmid:1": muc("pmid:1", chu_de=("DashA", "DashB")), "pmid:2": muc("pmid:2", chu_de=("DashA",)),
          "pmid:3": muc("pmid:3", chu_de=("DashB",))}
    b = _bang(ap, endnote({}))
    assert b["thieu_endnote_theo_dashboard"] == {"DashA": ["PMID 1", "PMID 2"], "DashB": ["PMID 3"]}


def test_bang_tat_dinh_cung_dau_vao_cung_dau_ra_bat_ke_thu_tu_khoa():
    ap1 = {"pmid:1": muc("pmid:1"), "pmid:2": muc("pmid:2")}
    ap2 = dict(reversed(list(ap1.items())))
    en = endnote({"1": [ban_ghi(1)]}, {})
    assert DC.sha16(_bang(ap1, en)) == DC.sha16(_bang(ap2, en))


def test_bang_liet_ke_nguon_khop_qua_dinh_danh_phu():
    ap = {"pmid:111": dict(muc("pmid:111"), doi_phu="10.1234/x"), "pmid:222": dict(muc("pmid:222"), doi_phu="10.1234/y")}
    en = endnote({"10.1234/x": [ban_ghi(1)], "222": [ban_ghi(2)]})
    b = _bang(ap, en)
    assert b["khop_dinh_danh_phu"] == ["PMID 111"] and b["dem"]["thieu_endnote"] == 0
    assert b["thieu_endnote_theo_dashboard"] == {}


def test_bang_khong_nguon_ap_dung_la_khong_khong_gia_vo_dong_bo():
    b = _bang({}, endnote({}))
    assert b["tong"] == 0 and b["hang"] == [] and all(n == 0 for n in b["dem"].values())


def test_bang_sap_xep_de_tai_theo_ma():
    b = _bang({}, endnote({}), de_tai=[{"ma": "B", "tltk": []}, {"ma": "A", "tltk": []}])
    assert [d["ma"] for d in b["de_tai"]] == ["A", "B"]


# ───────────────────────────── (2) BỘ ĐỌC DỮ LIỆU THẬT (đồ giả) ─────────────────────────────
class TtwGia:
    """Giả `tom_tat_chung_cu_word`: `_ngu_canh_cua(ds, pmid, doi)` → danh sách ngữ cảnh của khoá đó."""

    def __init__(self, theo_khoa):
        self.theo_khoa = theo_khoa

    def _ngu_canh_cua(self, ds, pmid, doi):
        return self.theo_khoa.get("pmid:" + pmid if pmid else "doi:" + doi, [])


class GtGia:
    def __init__(self, tra=True):
        self.tra, self.da_goi = tra, []

    def dat_ap_dung_tin_cay(self, ngu_canh):
        self.da_goi.append(list(ngu_canh))
        return self.tra


def nc(dash="DashA", vai="muc", decision="apply", ban_cu=False, tieu="Mục X"):
    return {"dashboard": dash, "vai": vai, "decision": decision, "ban_cu": ban_cu, "tieu_de_muc": tieu}


def doc_nguon(theo_khoa, gt=None):
    gt = gt or GtGia()
    ds = {k: object() for k in theo_khoa}
    return DC.nguon_ap_dung_hien_hanh(ds, TtwGia(theo_khoa), gt, lambda loai, g: "%s %s" % (loai, g)), gt


def test_nguon_ap_dung_chi_lay_ban_hien_hanh_vai_muc_decision_apply():
    ra, _ = doc_nguon({
        "pmid:1": [nc()],                                   # nhận
        "pmid:2": [nc(ban_cu=True)],                        # chỉ còn ở bản CŨ ⇒ không tính (tang_uu_tien từng đếm nhầm loại này)
        "pmid:3": [nc(decision="consider")],                # không phải apply
        "pmid:4": [nc(vai="tltk")],                         # không phải mục (chỉ là tài liệu tham khảo)
        "pmid:5": [],                                       # không có ngữ cảnh
    })
    assert sorted(ra) == ["pmid:1"]


def test_nguon_ap_dung_decision_khong_phan_biet_hoa_thuong_va_khoang_trang():
    ra, _ = doc_nguon({"pmid:1": [nc(decision=" Apply ")], "pmid:2": [nc(decision="APPLY")], "pmid:3": [nc(decision=None)]})
    assert sorted(ra) == ["pmid:1", "pmid:2"]


def test_nguon_ap_dung_gop_dashboard_hien_hanh_va_bo_dashboard_cua_ban_cu():
    ra, _ = doc_nguon({"pmid:1": [nc("DashB"), nc("DashA"), nc("DashOld", ban_cu=True)]})
    assert ra["pmid:1"]["chu_de"] == ["DashA", "DashB"]


def test_nguon_ap_dung_luat_sao_nhan_ca_ngu_canh_day_du_khong_chi_ban_hien_hanh():
    """Luật ★ đã duyệt xét cả chuỗi bản của chủ đề — không được cắt bớt ngữ cảnh trước khi đưa cho luật."""
    ngu_canh = [nc("DashA"), nc("DashOld", ban_cu=True)]
    gt = GtGia(tra=False)
    ra, _ = doc_nguon({"pmid:1": ngu_canh}, gt)
    assert gt.da_goi == [ngu_canh] and ra["pmid:1"]["dat_sao"] is False


def test_nguon_ap_dung_giu_doi_cua_khoa_pmid_lam_dinh_danh_phu():
    theo_khoa = {"pmid:1": [nc()], "pmid:2": [nc()], "doi:10.1/x": [nc()]}
    ds = {"pmid:1": {"pmid": "1", "doi": " 10.1234/a "}, "pmid:2": {"pmid": "2"}, "doi:10.1/x": {"doi": "10.9/khac"}}
    ra = DC.nguon_ap_dung_hien_hanh(ds, TtwGia(theo_khoa), GtGia(), lambda loai, g: "%s %s" % (loai, g))
    assert (ra["pmid:1"]["doi_phu"], ra["pmid:2"]["doi_phu"], ra["doi:10.1/x"]["doi_phu"]) == ("10.1234/a", "", "")


def test_nguon_ap_dung_bo_khoa_la_va_khoa_rong_chuyen_doi_doi_sang_hoa():
    ra, _ = doc_nguon({"pmid:": [nc()], "isbn:1": [nc()], "doi:10.1/x": [nc()]})
    assert sorted(ra) == ["doi:10.1/x"]
    assert ra["doi:10.1/x"]["ten_vault"] == "DOI 10.1/x"


class SkGia:
    def __init__(self, ban_ghi=None, loi=None):
        self.ban_ghi_tra, self.loi = ban_ghi or {}, loi
        self.da_dong = False

    def tra_dinh_danh(self, thu_vien, ids, tac_gia=False):  # khớp chữ ký thật (tac_gia opt-in, 05/12/2026)
        if self.loi:
            raise self.loi
        return self.ban_ghi_tra

    def _ket_noi(self, thu_vien):
        sk = self

        class KN:
            def close(self_):
                sk.da_dong = True
        return KN()

    def dem_ban_ghi(self, thu_vien):
        return {"trong_thu_vien": 42}


class GtDocTag:
    def doc_tag(self, kn):
        return {}, {7: {"★ Áp dụng – tin cậy cao"}}


def test_doc_endnote_chua_khai_thu_vien_la_chua_bat():
    r = DC.doc_endnote(None, ["1"], SkGia(), GtDocTag())
    assert r["bat"] is False and r["do_duoc"] is False


def test_doc_endnote_tep_enl_vang_la_khong_do_duoc_khong_phai_thu_vien_rong(tmp_path):
    r = DC.doc_endnote(tmp_path / "khong-co.enl", ["1"], SkGia(), GtDocTag())
    assert r["bat"] is True and r["do_duoc"] is False and "vắng" in r["ly_do"]


def test_doc_endnote_loi_doc_la_khong_do_duoc_va_lo_ten_loi(tmp_path):
    enl = tmp_path / "t.enl"
    enl.write_bytes(b"x")
    r = DC.doc_endnote(enl, ["1"], SkGia(loi=RuntimeError("khoá")), GtDocTag())
    assert r["do_duoc"] is False and "RuntimeError" in r["ly_do"]


def test_doc_endnote_thanh_cong_dong_ket_noi_va_chuan_hoa_the(tmp_path):
    enl = tmp_path / "t.enl"
    enl.write_bytes(b"x")
    sk = SkGia({"1": [ban_ghi(7)]})
    r = DC.doc_endnote(enl, ["1"], sk, GtDocTag())
    assert r["do_duoc"] is True and r["so_ban_ghi"] == 42 and r["tag"] == {"7": ["★ Áp dụng – tin cậy cao"]}
    assert sk.da_dong is True


def test_doc_endnote_dong_ket_noi_ca_khi_doc_the_loi(tmp_path):
    enl = tmp_path / "t.enl"
    enl.write_bytes(b"x")
    sk = SkGia({"1": []})

    class GtLoi:
        def doc_tag(self, kn):
            raise ValueError("hỏng")
    r = DC.doc_endnote(enl, ["1"], sk, GtLoi())
    assert r["do_duoc"] is False and sk.da_dong is True


class XGia:
    THU_MUC_BANG_CHUNG = "04 Bằng chứng"

    def __init__(self, manifest=None, loi=None):
        self.manifest, self.loi = manifest, loi

    def vault_mac_dinh(self):
        return Path("/khong/co/vault")

    def doc_manifest(self, v):
        if self.loi:
            raise self.loi
        return self.manifest


def test_doc_vault_chua_sinh_ban_sao_la_chua_bat():
    r = DC.doc_vault(XGia(manifest=None), Path("v"))
    assert r["bat"] is False and r["nguon"] is None


def test_doc_vault_doc_ten_ho_so_tu_manifest_chi_trong_thu_muc_bang_chung():
    mf = {"tep": {"04 Bằng chứng/PMID 111.md": "h", "04 Bằng chứng/DOI 10.1_x.md": "h", "03 Chủ đề/PMID 222.md": "h",
                  "01 Chỉ mục/PMID 333.md": "h"}}
    r = DC.doc_vault(XGia(mf), Path("v"))
    assert r["do_duoc"] is True and r["nguon"] == {"PMID 111", "DOI 10.1_x"}


def test_doc_vault_loi_la_khong_do_duoc_khong_phai_chua_bat():
    r = DC.doc_vault(XGia(loi=OSError("khoá")), Path("v"))
    assert r["bat"] is True and r["do_duoc"] is False and r["nguon"] is None and "OSError" in r["ly_do"]


def test_doc_vault_khong_truyen_thu_muc_dung_vault_mac_dinh():
    class X2(XGia):
        def doc_manifest(self, v):
            assert v == Path("/khong/co/vault")
            return {"tep": {"04 Bằng chứng/PMID 9.md": "h"}}
    assert DC.doc_vault(X2()) ["nguon"] == {"PMID 9"}


class NcGia:
    def __init__(self, goc_y, ma, tham_khao):
        self.goc_y, self.ma, self.tham_khao = goc_y, ma, tham_khao

    def tim_goc_y_khoa(self, goc):
        return self.goc_y

    def liet_ke_de_tai(self, goc_y):
        return self.ma

    def doc_danh_muc_tltk(self, thu_muc):
        return {"tham_khao": self.tham_khao[thu_muc.name], "nguon": "DANH_MUC_TRICH_DAN_%s.json" % thu_muc.name,
                "khong_dinh_danh": 0, "canh_bao": []}


def test_doc_de_tai_khong_co_repo_y_khoa_la_danh_sach_rong(tmp_path):
    assert DC.doc_de_tai(tmp_path, NcGia(None, [], {})) == []


def test_doc_de_tai_lay_pmid_roi_den_doi_khu_trung_bo_rong(tmp_path):
    tk = {"DT": [{"pmid": "1"}, {"pmid": "1"}, {"doi": "10.1/x"}, {"pmid": "", "doi": ""}, {}, {"pmid": " 2 "}]}
    r = DC.doc_de_tai(tmp_path, NcGia(tmp_path, ["DT"], tk))
    assert [d["ma"] for d in r] == ["DT"] and r[0]["tltk"] == ["1", "10.1/x", "2"] and r[0]["do_duoc"] is True
    assert r[0]["bi_danh"] == {}


def test_ids_can_tra_gom_nguon_ap_dung_tltk_va_dinh_danh_phu_khong_trung():
    de_tai = [{"ma": "A", "tltk": ["1", "10.1/x"], "bi_danh": {"1": ["10.7/b"]}}, {"ma": "B", "tltk": ["1"]}]
    assert DC.ids_can_tra({"pmid:5": {}, "doi:10.9/z": {}}, de_tai) == ["1", "10.1/x", "10.7/b", "10.9/z", "5"]
    # DOI phụ của nguồn Áp dụng khoá PMID cũng phải được tra (không có ⇒ bản ghi chỉ mang DOI bị báo «thiếu» oan)
    assert DC.ids_can_tra({"pmid:5": {"doi_phu": " 10.5/p "}, "pmid:6": {"doi_phu": ""}}, []) == ["10.5/p", "5", "6"]
    # khớp DÒNG THI HÀNH của `chup` (không khớp bình luận): lượt đo thật phải tra đúng danh sách này (+ mọi hồ sơ nguồn, 03/12/2026)
    assert any(d.strip() == "endnote = doc_endnote(thu_vien, ids_can_tra(ap_dung, de_tai, nguon), sk, gt)"
               for d in inspect.getsource(DC.chup).splitlines())


def test_doc_de_tai_tltk_co_ca_pmid_lan_doi_giu_doi_lam_dinh_danh_phu(tmp_path):
    tk = {"DT": [{"pmid": "39944421", "doi": "10.7759/cureus.77345"}, {"pmid": "39944421", "doi": "10.7759/cureus.77345"},
                 {"pmid": "", "doi": "10.1111/x"}, {"pmid": "7", "doi": ""}]}
    r = DC.doc_de_tai(tmp_path, NcGia(tmp_path, ["DT"], tk))
    assert r[0]["tltk"] == ["39944421", "10.1111/x", "7"]
    assert r[0]["bi_danh"] == {"39944421": ["10.7759/cureus.77345"]}


def test_dau_van_doi_khi_dashboard_doi_ten_hoac_co_va_khi_sdb_doi(tmp_path):
    (tmp_path / "EBM-Dashboards").mkdir()
    (tmp_path / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(b"aa")
    enl = tmp_path / "t.enl"
    sdb = tmp_path / "t.Data" / "sdb"
    sdb.mkdir(parents=True)
    (sdb / "sdb.eni").write_bytes(b"1")
    v0 = DC.dau_van(tmp_path, enl)
    assert DC.dau_van(tmp_path, enl) == v0                                   # ổn định khi không đổi
    (tmp_path / "EBM-Dashboards" / "WebDashboard_A.html").write_bytes(b"aaa")
    v1 = DC.dau_van(tmp_path, enl)
    (tmp_path / "EBM-Dashboards" / "WebDashboard_B.html").write_bytes(b"b")
    v2 = DC.dau_van(tmp_path, enl)
    (sdb / "sdb.eni").write_bytes(b"12")
    v3 = DC.dau_van(tmp_path, enl)
    assert len({v0, v1, v2, v3}) == 4


def test_dau_van_khong_co_thu_vien_va_khong_co_thu_muc_dashboard_khong_ne_ngoai_le(tmp_path):
    assert DC.dau_van(tmp_path, None) == DC.dau_van(tmp_path, tmp_path / "khong.enl")


def test_dau_van_bo_qua_tep_html_khong_phai_dashboard(tmp_path):
    (tmp_path / "EBM-Dashboards").mkdir()
    v0 = DC.dau_van(tmp_path, None)
    (tmp_path / "EBM-Dashboards" / "ghi-chu.html").write_bytes(b"x")
    assert DC.dau_van(tmp_path, None) == v0


# ───────────────────────────── chup() ─────────────────────────────
def anh_mau(tmp_path, *, ap_dung=None, de_tai=(), en=None, vt=None, bay_gio=BAY_GIO):
    ap = ap_dung if ap_dung is not None else {"pmid:111": muc("pmid:111")}
    en = en if en is not None else endnote({"111": [ban_ghi(1)]}, {"1": [SAO]})
    vt = vt if vt is not None else vault()
    return CHUP_THAT(goc=tmp_path, thu_vien=None, vault=None, bay_gio=bay_gio, doc_nguon=lambda: (ap, list(de_tai), en, vt))


def test_chup_gom_du_khoa_va_he_do_duoc(tmp_path):
    a = anh_mau(tmp_path)
    assert a["phien_ban"] == DC.PHIEN_BAN and a["he_chung_cu"] == {"do_duoc": True, "ly_do": ""}
    assert a["do_luc"] == "2026-12-02T12:00:00+00:00"
    assert a["endnote"]["do_duoc"] is True and a["obsidian"]["do_duoc"] is True
    assert a["vet"] == DC.sha16(a["bang"]) and a["bang"]["tong"] == 1


def test_chup_tat_dinh_vet_khong_phu_thuoc_gio_do(tmp_path):
    a = anh_mau(tmp_path, bay_gio=BAY_GIO)
    b = anh_mau(tmp_path, bay_gio=BAY_GIO + dt.timedelta(hours=9))
    assert a["vet"] == b["vet"] and a["do_luc"] != b["do_luc"]


def _nap_gia(monkeypatch, ds, tv=None):
    """Thay `_nap` để `chup()` đường THẬT chạy không đụng dashboard/EndNote/vault của máy."""
    def nap(ten, tep):
        if tep == "tom_tat_chung_cu_word.py":
            return SimpleNamespace(ngu_canh_dashboard=lambda: ds, _ngu_canh_cua=lambda *a, **k: [])
        if tep == "xuat_obsidian.py":
            return XGia(manifest=None)
        if tep == "obsidian_nghien_cuu.py":
            return NcGia(None, [], {})
        return _nap(ten, tep)
    monkeypatch.setattr(DC, "_nap", nap)


def test_chup_khong_thay_dashboard_la_KHONG_DO_DUOC_khong_phai_dong_bo_het(tmp_path, monkeypatch):
    """Xanh giả chết người: 0 dashboard ⇒ «0 nguồn Áp dụng, 0/0 đồng bộ». Phải báo KHÔNG ĐO ĐƯỢC."""
    _nap_gia(monkeypatch, ds={})
    a = DC.chup(goc=tmp_path, thu_vien=None, vault=None, bay_gio=BAY_GIO)
    assert a["he_chung_cu"]["do_duoc"] is False and "dashboard" in a["he_chung_cu"]["ly_do"]
    lines = []
    DC.in_bang(a, ra=lines.append)
    assert any(d.startswith("Hệ chứng cứ: KHÔNG ĐO ĐƯỢC") for d in lines)    # đúng dòng của hệ chứng cứ, không nhờ dòng EndNote che
    assert not any(d.startswith("Hệ chứng cứ: 0 nguồn") for d in lines)


def test_chup_endnote_chua_khai_la_chua_bat_khong_do_duoc(tmp_path, monkeypatch):
    _nap_gia(monkeypatch, ds={"pmid:1": object()})
    a = DC.chup(goc=tmp_path, thu_vien=None, vault=None, bay_gio=BAY_GIO)
    assert a["endnote"]["bat"] is False and a["endnote"]["do_duoc"] is False
    assert a["he_chung_cu"]["do_duoc"] is True


# ───────────────────────────── (3) ẢNH CHỤP: đọc · độ tươi · ghi ─────────────────────────────
def test_doc_anh_chup_thieu_hong_sai_phien_ban_hoac_khong_phai_dict_deu_la_none(tmp_path):
    tep = tmp_path / "a.json"
    assert DC.doc_anh_chup(tep) is None
    for nd in ("không phải json", "[1,2]", '{"phien_ban": 999, "bang": {}}', '{"phien_ban": 1}', '{"phien_ban": 1, "bang": []}'):
        tep.write_text(nd, encoding="utf-8")
        assert DC.doc_anh_chup(tep) is None, nd


def test_doc_anh_chup_hop_le(tmp_path):
    tep = tmp_path / "a.json"
    tep.write_text(json.dumps({"phien_ban": DC.PHIEN_BAN, "bang": {}}), encoding="utf-8")
    assert DC.doc_anh_chup(tep) == {"phien_ban": DC.PHIEN_BAN, "bang": {}}


@pytest.mark.parametrize("do_luc,gio", [("2026-12-02T06:00:00+00:00", 6.0), ("2026-12-02T11:30:00+00:00", 0.5),
                                        ("2026-12-02T12:00:00+00:00", 0.0)])
def test_tuoi_gio(do_luc, gio):
    assert DC.tuoi_gio({"do_luc": do_luc}, BAY_GIO) == pytest.approx(gio)


def test_tuoi_gio_tuong_lai_la_khong_khong_am():
    assert DC.tuoi_gio({"do_luc": "2026-12-03T12:00:00+00:00"}, BAY_GIO) == 0.0


@pytest.mark.parametrize("do_luc", [None, "", "hôm qua", 12345])
def test_tuoi_gio_khong_doc_duoc_thoi_diem_la_none_khong_coi_la_moi(do_luc):
    assert DC.tuoi_gio({"do_luc": do_luc}, BAY_GIO) is None


def test_tuoi_gio_khong_ne_ngoai_le_khi_mot_dau_co_mui_gio_mot_dau_khong():
    """Trừ «naive − aware» từng ném TypeError — giác quan sẽ chết đúng lúc ảnh chụp cũ."""
    naive_luc = "2026-12-02T06:00:00"
    aware_nay = dt.datetime.now().astimezone()
    t = DC.tuoi_gio({"do_luc": naive_luc}, aware_nay)
    assert t is not None and t >= 0
    t2 = DC.tuoi_gio({"do_luc": "2026-12-02T06:00:00+00:00"}, dt.datetime(2026, 12, 2, 12, 0, 0))
    assert t2 is not None and t2 >= 0


def test_can_lam_moi_khong_co_anh():
    cu, ly = DC.can_lam_moi(None, "v", BAY_GIO)
    assert cu is True and "chưa có" in ly


def test_can_lam_moi_anh_moi_cung_dau_van_la_khong():
    a = {"do_luc": "2026-12-02T10:00:00+00:00", "dau_van": "v"}
    assert DC.can_lam_moi(a, "v", BAY_GIO) == (False, "")


def test_can_lam_moi_du_han_dung_bien():
    truoc_han = {"do_luc": (BAY_GIO - dt.timedelta(hours=DC.HAN_ANH_CHUP_GIO - 1)).isoformat(), "dau_van": "v"}
    dung_han = {"do_luc": (BAY_GIO - dt.timedelta(hours=DC.HAN_ANH_CHUP_GIO)).isoformat(), "dau_van": "v"}
    assert DC.can_lam_moi(truoc_han, "v", BAY_GIO)[0] is False
    assert DC.can_lam_moi(dung_han, "v", BAY_GIO)[0] is True


def test_can_lam_moi_dau_van_doi_du_anh_con_moi():
    a = {"do_luc": "2026-12-02T11:59:00+00:00", "dau_van": "cu"}
    cu, ly = DC.can_lam_moi(a, "moi", BAY_GIO)
    assert cu is True and "đã đổi" in ly


def test_can_lam_moi_khong_doc_duoc_thoi_diem():
    cu, ly = DC.can_lam_moi({"do_luc": "xấu", "dau_van": "v"}, "v", BAY_GIO)
    assert cu is True and "thời điểm" in ly


def test_ghi_anh_lan_dau_ghi_va_noi_dung_dung(tmp_path):
    a = anh_mau(tmp_path)
    assert DC.ghi_anh_chup(a, bay_gio=BAY_GIO) is True
    assert json.loads(DC.TEP_ANH_CHUP.read_text(encoding="utf-8")) == json.loads(json.dumps(a))
    assert b"\r\n" not in DC.TEP_ANH_CHUP.read_bytes()                       # LF cả trên Windows
    assert not list(DC.TEP_ANH_CHUP.parent.glob(".*.tmp"))                    # không để rác ghi-nguyên-tử


def test_ghi_anh_khong_doi_thi_khong_ghi_lai_va_khong_doi_mtime(tmp_path):
    a = anh_mau(tmp_path)
    DC.ghi_anh_chup(a, bay_gio=BAY_GIO)
    os.utime(DC.TEP_ANH_CHUP, (1_000_000_000, 1_000_000_000))
    b = anh_mau(tmp_path, bay_gio=BAY_GIO + dt.timedelta(hours=1))
    assert DC.ghi_anh_chup(b, bay_gio=BAY_GIO + dt.timedelta(hours=1)) is False
    assert DC.TEP_ANH_CHUP.stat().st_mtime == 1_000_000_000


def test_ghi_anh_noi_dung_doi_thi_ghi(tmp_path):
    DC.ghi_anh_chup(anh_mau(tmp_path), bay_gio=BAY_GIO)
    b = anh_mau(tmp_path, ap_dung={"pmid:111": muc("pmid:111"), "pmid:222": muc("pmid:222")})
    assert DC.ghi_anh_chup(b, bay_gio=BAY_GIO) is True
    assert DC.doc_anh_chup()["bang"]["tong"] == 2


def test_ghi_anh_cung_noi_dung_nhung_du_han_thi_lam_moi_tuoi(tmp_path):
    DC.ghi_anh_chup(anh_mau(tmp_path), bay_gio=BAY_GIO)
    sau = BAY_GIO + dt.timedelta(hours=DC.HAN_ANH_CHUP_GIO + 1)
    b = anh_mau(tmp_path, bay_gio=sau)
    assert DC.ghi_anh_chup(b, bay_gio=sau) is True
    assert DC.doc_anh_chup()["do_luc"] == b["do_luc"]


def test_ghi_anh_chi_endnote_doi_cung_phai_ghi(tmp_path):
    """Cùng bảng nhưng EndNote từ «đo được» thành «không đọc được» — ảnh chụp mới phải phản ánh, không giữ xanh cũ."""
    DC.ghi_anh_chup(anh_mau(tmp_path), bay_gio=BAY_GIO)
    b = anh_mau(tmp_path, en=endnote(do_duoc=False, ly_do="khoá"))
    assert DC.ghi_anh_chup(b, bay_gio=BAY_GIO) is True
    assert DC.doc_anh_chup()["endnote"]["do_duoc"] is False


def test_ghi_anh_chi_so_ban_ghi_endnote_doi_van_ghi(tmp_path):
    """Bảng đối chiếu GIỮ NGUYÊN nhưng số bản ghi EndNote đổi — ảnh chụp phải theo kịp (trang Obsidian/hòm việc đọc từ đây)."""
    a = anh_mau(tmp_path, en=endnote({"111": [ban_ghi(1)]}, {"1": [SAO]}, so_ban_ghi=10))
    DC.ghi_anh_chup(a, bay_gio=BAY_GIO)
    b = anh_mau(tmp_path, en=endnote({"111": [ban_ghi(1)]}, {"1": [SAO]}, so_ban_ghi=11))
    assert a["vet"] == b["vet"] and DC.ghi_anh_chup(b, bay_gio=BAY_GIO) is True
    assert DC.doc_anh_chup()["endnote"]["so_ban_ghi"] == 11


def test_ghi_anh_chi_ly_do_obsidian_doi_van_ghi(tmp_path):
    kem = {"bat": True, "do_duoc": False, "ly_do": "lỗi A", "nguon": None}
    a = anh_mau(tmp_path, vt=kem)
    DC.ghi_anh_chup(a, bay_gio=BAY_GIO)
    b = anh_mau(tmp_path, vt=dict(kem, ly_do="lỗi B"))
    assert a["vet"] == b["vet"] and DC.ghi_anh_chup(b, bay_gio=BAY_GIO) is True
    assert DC.doc_anh_chup()["obsidian"]["ly_do"] == "lỗi B"


def test_ghi_anh_chi_ly_do_he_chung_cu_doi_van_ghi(tmp_path):
    a = anh_mau(tmp_path)
    a["he_chung_cu"] = {"do_duoc": False, "ly_do": "lý do A"}
    DC.ghi_anh_chup(a, bay_gio=BAY_GIO)
    b = anh_mau(tmp_path)
    b["he_chung_cu"] = {"do_duoc": False, "ly_do": "lý do B"}
    assert a["vet"] == b["vet"] and DC.ghi_anh_chup(b, bay_gio=BAY_GIO) is True
    assert DC.doc_anh_chup()["he_chung_cu"]["ly_do"] == "lý do B"


def test_ghi_anh_khong_ha_anh_do_duoc_xuong_anh_khong_thay_dashboard(tmp_path):
    """Lượt lỡ không thấy dashboard (OneDrive chưa tải) không được ghi đè ảnh tốt bằng bảng «trống»."""
    tot = anh_mau(tmp_path)
    DC.ghi_anh_chup(tot, bay_gio=BAY_GIO)
    truoc = DC.TEP_ANH_CHUP.read_bytes()
    xau = anh_mau(tmp_path, ap_dung={})
    xau["he_chung_cu"] = {"do_duoc": False, "ly_do": "không thấy dashboard"}
    assert DC.ghi_anh_chup(xau, bay_gio=BAY_GIO) is False
    assert DC.TEP_ANH_CHUP.read_bytes() == truoc


def test_ghi_anh_lan_dau_ghi_duoc_ca_khi_khong_do_duoc(tmp_path):
    """Chưa có ảnh nào ⇒ ghi cả bản «không đo được» (để giác quan nói thật, không im lặng)."""
    xau = anh_mau(tmp_path, ap_dung={})
    xau["he_chung_cu"] = {"do_duoc": False, "ly_do": "không thấy dashboard"}
    assert DC.ghi_anh_chup(xau, bay_gio=BAY_GIO) is True
    assert DC.doc_anh_chup()["he_chung_cu"]["do_duoc"] is False


def test_ghi_anh_tao_thu_muc_cha_chua_co(tmp_path):
    tep = tmp_path / "sau" / "hon" / "a.json"
    assert DC.ghi_anh_chup(anh_mau(tmp_path), tep=tep, bay_gio=BAY_GIO) is True and tep.is_file()


# ───────────────────────────── khoá nền ─────────────────────────────
def test_khoa_lay_mot_lan_roi_nha(tmp_path):
    tep = tmp_path / "k"
    assert DC.lay_khoa(tep) is True and DC.khoa_dang_chay(tep) is True
    assert DC.lay_khoa(tep) is False
    DC.nha_khoa(tep)
    assert DC.khoa_dang_chay(tep) is False and DC.lay_khoa(tep) is True


def test_khoa_cu_qua_han_coi_la_luot_chet_va_lay_lai_duoc(tmp_path):
    tep = tmp_path / "k"
    DC.lay_khoa(tep)
    cu = os.stat(tep).st_mtime - DC.HAN_KHOA_GIAY - 5
    os.utime(tep, (cu, cu))
    assert DC.khoa_dang_chay(tep) is False and DC.lay_khoa(tep) is True


def test_khoa_nha_khi_khong_co_khoa_khong_ne_ngoai_le(tmp_path):
    DC.nha_khoa(tmp_path / "khong-co")


def test_phong_nen_goi_dung_lenh_va_chi_mot_luot_cung_luc(tmp_path):
    da_goi = []
    assert DC.phong_nen(spawner=da_goi.append) is True
    assert len(da_goi) == 1 and da_goi[0][0] == sys.executable
    assert Path(da_goi[0][1]).name == "doi_chieu_ba_noi.py"
    assert da_goi[0][2:] == ["--ghi", "--im", "--trong-nen"]
    assert DC.phong_nen(spawner=da_goi.append) is False and len(da_goi) == 1       # khoá đang giữ
    DC.nha_khoa()
    assert DC.phong_nen(spawner=da_goi.append) is True and len(da_goi) == 2


def test_phong_nen_that_loi_he_dieu_hanh_nha_khoa_va_tra_false(monkeypatch):
    def hong(*a, **k):
        raise OSError("không phóng được")
    monkeypatch.setattr(DC.subprocess, "Popen", hong)
    assert DC.phong_nen() is False
    assert DC.khoa_dang_chay() is False          # khoá đã trả — lượt sau còn phóng được


def test_phong_nen_that_phong_tien_trinh_tach_roi_va_im_lang(monkeypatch):
    nhan = {}

    def gia(lenh, **kw):
        nhan.update(lenh=lenh, kw=kw)
        return SimpleNamespace()
    monkeypatch.setattr(DC.subprocess, "Popen", gia)
    assert DC.phong_nen() is True
    kw = nhan["kw"]
    assert kw["stdout"] == subprocess.DEVNULL and kw["stderr"] == subprocess.DEVNULL and kw["stdin"] == subprocess.DEVNULL
    assert kw["cwd"] == str(DC.REPO)
    assert kw.get("start_new_session") is True or "creationflags" in kw        # POSIX tách phiên · Windows cờ tách


# ───────────────────────────── CLI ─────────────────────────────
def _nap_cli(monkeypatch, tmp_path, thu_vien=None):
    """`main()` đường thật nhưng KHÔNG đọc cấu hình EndNote/dashboard của máy."""
    monkeypatch.setattr(DC, "REPO", tmp_path)

    def nap(ten, tep):
        if tep == "endnote_suc_khoe.py":
            return SimpleNamespace(thu_vien_cau_hinh=lambda: thu_vien)
        return _nap(ten, tep)            # `_nap` của tệp test: nạp công cụ THẬT theo REPO thật (DC.REPO đã đổi sang tmp_path)
    monkeypatch.setattr(DC, "_nap", nap)


def test_cli_kiem_chua_bat_endnote_va_chua_tung_do_la_ma_0_im_lang(tmp_path, monkeypatch, capsys):
    _nap_cli(monkeypatch, tmp_path)
    assert DC.main(["--kiem"]) == 0 and capsys.readouterr().out == ""


def test_cli_kiem_da_bat_endnote_ma_chua_co_anh_la_ma_1(tmp_path, monkeypatch, capsys):
    enl = tmp_path / "t.enl"
    _nap_cli(monkeypatch, tmp_path, thu_vien=enl)
    assert DC.main(["--kiem"]) == 1 and "cần làm mới" in capsys.readouterr().out


def test_cli_kiem_anh_moi_va_cung_dau_van_la_ma_0(tmp_path, monkeypatch):
    enl = tmp_path / "t.enl"
    _nap_cli(monkeypatch, tmp_path, thu_vien=enl)
    a = anh_mau(tmp_path)
    a["dau_van"] = DC.dau_van(tmp_path, enl)
    a["do_luc"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    DC.ghi_anh_chup(a)
    assert DC.main(["--kiem"]) == 0


def test_cli_kiem_anh_cu_la_ma_1_va_noi_ly_do(tmp_path, monkeypatch, capsys):
    enl = tmp_path / "t.enl"
    _nap_cli(monkeypatch, tmp_path, thu_vien=enl)
    a = anh_mau(tmp_path)
    a["dau_van"] = DC.dau_van(tmp_path, enl)
    a["do_luc"] = (dt.datetime.now().astimezone() - dt.timedelta(hours=DC.HAN_ANH_CHUP_GIO + 2)).isoformat(timespec="seconds")
    DC.ghi_anh_chup(a)
    assert DC.main(["--kiem"]) == 1 and "giờ tuổi" in capsys.readouterr().out


def test_cli_kiem_du_lieu_nguon_doi_la_ma_1(tmp_path, monkeypatch, capsys):
    enl = tmp_path / "t.enl"
    _nap_cli(monkeypatch, tmp_path, thu_vien=enl)
    a = anh_mau(tmp_path)
    a["dau_van"] = "dau-van-cu"
    a["do_luc"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    DC.ghi_anh_chup(a)
    assert DC.main(["--kiem"]) == 1 and "đã đổi" in capsys.readouterr().out


def test_cli_mac_dinh_chi_in_bang_khong_ghi_gi(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(DC, "chup", lambda **k: anh_mau(tmp_path))
    assert DC.main([]) == 0
    assert "ĐỐI CHIẾU BA NƠI" in capsys.readouterr().out and not DC.TEP_ANH_CHUP.exists()


def test_cli_ghi_thi_ghi_anh_chup_va_im_thi_khong_in(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(DC, "chup", lambda **k: anh_mau(tmp_path))
    assert DC.main(["--ghi", "--im"]) == 0
    assert DC.TEP_ANH_CHUP.is_file() and capsys.readouterr().out == ""


def test_cli_ghi_lan_hai_khong_doi_in_giu_anh_cu(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(DC, "chup", lambda **k: anh_mau(tmp_path, bay_gio=dt.datetime.now().astimezone()))
    DC.main(["--ghi", "--im"])
    capsys.readouterr()
    assert DC.main(["--ghi"]) == 0
    assert "không đổi" in capsys.readouterr().out


def test_cli_json_in_anh_chup_hop_le(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(DC, "chup", lambda **k: anh_mau(tmp_path))
    assert DC.main(["--json"]) == 0
    assert json.loads(capsys.readouterr().out)["bang"]["tong"] == 1


def test_cli_phong_nen_goi_phong_nen_va_khong_do(monkeypatch, capsys):
    monkeypatch.setattr(DC, "phong_nen", lambda: True)
    monkeypatch.setattr(DC, "chup", lambda **k: pytest.fail("--phong-nen không được tự đo"))
    assert DC.main(["--phong-nen"]) == 0 and "đã phóng" in capsys.readouterr().out
    monkeypatch.setattr(DC, "phong_nen", lambda: False)
    assert DC.main(["--phong-nen"]) == 0 and "không phóng" in capsys.readouterr().out


def test_cli_trong_nen_tra_khoa_ca_khi_do_loi(monkeypatch):
    assert DC.lay_khoa() is True

    def hong(**k):
        raise RuntimeError("đo hỏng")
    monkeypatch.setattr(DC, "chup", hong)
    with pytest.raises(RuntimeError):
        DC.main(["--ghi", "--im", "--trong-nen"])
    assert DC.khoa_dang_chay() is False


def test_cli_khong_trong_nen_khong_dong_vao_khoa_cua_luot_khac(tmp_path, monkeypatch):
    DC.lay_khoa()
    monkeypatch.setattr(DC, "chup", lambda **k: anh_mau(tmp_path))
    DC.main(["--ghi", "--im"])
    assert DC.khoa_dang_chay() is True


def test_in_bang_endnote_khong_do_duoc_noi_ro_khong_dem_la_thieu(tmp_path, capsys):
    a = anh_mau(tmp_path, en=endnote(do_duoc=False, ly_do="tệp .enl vắng"))
    DC.in_bang(a)
    van = capsys.readouterr().out
    assert "EndNote: KHÔNG ĐO ĐƯỢC" in van and "không đếm là «thiếu»" in van and van.rstrip().endswith("Cần bác sĩ kiểm chứng.")
    assert "chưa có trong EndNote" not in van


def test_in_bang_liet_ke_nguon_loi_va_de_tai(tmp_path, capsys):
    a = anh_mau(tmp_path, ap_dung={"pmid:1": muc("pmid:1"), "pmid:2": muc("pmid:2")},
                en=endnote({"1": [ban_ghi(1)]}, {"1": [SAO]}), vt=vault(nguon=("PMID 1",)),
                de_tai=[{"ma": "DT1", "tltk": ["1", "9"]}])
    DC.in_bang(a)
    van = capsys.readouterr().out
    assert "PMID 2" in van and "chưa có trong EndNote" in van and "Đề tài DT1: 2 TLTK có PMID/DOI · có trong EndNote 1" in van
    assert "thiếu 1" in van and "thiếu: 9 ⇒ python3 tools/doi_chieu_ba_noi.py" in van    # không rõ nguồn danh mục ⇒ chỉ lệnh xem
    assert "PMID 1 [" not in van                     # nguồn đồng bộ không bị liệt kê như lỗi
    assert "qua DOI" not in van


def test_in_bang_noi_ro_tltk_khop_qua_doi_vi_ban_ghi_thieu_pmid(tmp_path, capsys):
    a = anh_mau(tmp_path, en=endnote({"10.7/b": [ban_ghi(2)]}, {}),
                de_tai=[{"ma": "DT1", "tltk": ["2", "9"], "bi_danh": {"2": ["10.7/b"]}}])
    DC.in_bang(a)
    van = capsys.readouterr().out
    assert "có trong EndNote 1" in van and "thiếu: 9 ⇒" in van and "thiếu: 2" not in van
    # bản ghi giả không có khoá `acc` ⇒ coi như ô trống (cảm biến cũ) — vẫn là việc, như trước 03/12/2026
    assert "có trong EndNote qua DOI, Accession Number TRỐNG: 2 ⇒ điền: python3 tools/dien_pmid_endnote.py" in van



def test_in_bang_noi_ro_nguon_ap_dung_khop_qua_doi_vi_ban_ghi_thieu_pmid(tmp_path, capsys):
    a = anh_mau(tmp_path, ap_dung={"pmid:1": dict(muc("pmid:1"), doi_phu="10.1234/a"), "pmid:2": muc("pmid:2")},
                en=endnote({"10.1234/a": [ban_ghi(1)]}, {"1": [SAO]}), vt=vault(nguon=("PMID 1", "PMID 2")))
    DC.in_bang(a)
    van = capsys.readouterr().out
    assert "nguồn có trong EndNote qua DOI, Accession Number TRỐNG: PMID 1 ⇒ điền: python3 tools/dien_pmid_endnote.py" in van
    assert "PMID 2 [" in van and "PMID 1 [" not in van     # PMID 2 thiếu thật vẫn bị liệt kê; PMID 1 không bị báo thiếu oan

# ───────────────────────────── (4) GIÁC QUAN HÒM VIỆC ─────────────────────────────
def snap(tmp_path, **kw):
    return anh_mau(tmp_path, **kw)


def gq(anh, **kw):
    kw.setdefault("bay_gio", BAY_GIO + dt.timedelta(minutes=5))
    return TD.giac_quan_doi_chieu_ba_noi(anh=anh, **kw)


def dong(ra, mau):
    return [x for x in ra if mau in x[2]]


def test_chua_co_anh_chua_khai_endnote_im_lang_va_khong_phai_giac_quan_chet(tmp_path):
    assert TD.giac_quan_doi_chieu_ba_noi(da_khai_endnote=False, tep=tmp_path / "khong-co.json") == []
    assert TD._GIAC_QUAN_CHET == []


def test_chua_co_anh_da_khai_endnote_la_viec_may_lam_duoc_chua_ai_chay(tmp_path):
    ra = TD.giac_quan_doi_chieu_ba_noi(da_khai_endnote=True, tep=tmp_path / "khong-co.json")
    assert len(ra) == 1 and ra[0][0] == 2 and ra[0][1] == "🛎" and "CHƯA có ảnh chụp" in ra[0][2]
    assert ra[0][3] == "python3 tools/doi_chieu_ba_noi.py --phong-nen"


def test_anh_moi_va_dong_bo_het_khong_dong_nao(tmp_path):
    assert gq(snap(tmp_path)) == [] and TD._GIAC_QUAN_CHET == []


def test_he_chung_cu_khong_do_duoc_la_giac_quan_chet_khong_phai_on(tmp_path):
    a = snap(tmp_path, ap_dung={})
    a["he_chung_cu"] = {"do_duoc": False, "ly_do": "không thấy dashboard nào"}
    assert gq(a) == []
    assert len(TD._GIAC_QUAN_CHET) == 1 and "đối chiếu ba nơi" in TD._GIAC_QUAN_CHET[0] and "dashboard" in TD._GIAC_QUAN_CHET[0]


def test_endnote_bat_ma_khong_doc_duoc_la_giac_quan_chet_va_khong_dong_thieu(tmp_path):
    a = snap(tmp_path, ap_dung={"pmid:1": muc("pmid:1")}, en=endnote(do_duoc=False, bat=True, ly_do="OSError: khoá"))
    assert gq(a) == []
    assert len(TD._GIAC_QUAN_CHET) == 1 and "EndNote" in TD._GIAC_QUAN_CHET[0] and "OSError" in TD._GIAC_QUAN_CHET[0]


def test_endnote_chua_bat_nhung_co_anh_im_lang_khong_chet(tmp_path):
    a = snap(tmp_path, ap_dung={"pmid:1": muc("pmid:1")}, en=endnote(do_duoc=False, bat=False, ly_do="chưa khai"))
    assert gq(a) == [] and TD._GIAC_QUAN_CHET == []


def test_anh_cu_dung_bien_48_gio_la_viec_may_lam_duoc(tmp_path):
    a = snap(tmp_path)
    gan = TD.HAN_DOI_CHIEU_BA_NOI_CU_GIO
    assert gq(a, bay_gio=BAY_GIO + dt.timedelta(hours=gan - 1)) == []
    ra = gq(a, bay_gio=BAY_GIO + dt.timedelta(hours=gan))
    assert len(ra) == 1 and ra[0][1] == "🛎" and "ảnh chụp cũ" in ra[0][2] and ra[0][3].endswith("--phong-nen")


def test_anh_khong_doc_duoc_tuoi_la_viec_may_lam_duoc_khong_coi_la_moi(tmp_path):
    a = snap(tmp_path)
    a["do_luc"] = "xấu"
    ra = gq(a)
    assert len(ra) == 1 and "không rõ tuổi" in ra[0][2]


def test_rut_bai_con_o_muc_ap_dung_la_viec_bac_si_uu_tien_0(tmp_path):
    a = snap(tmp_path, en=endnote({"111": [ban_ghi(1)]}, {"1": [RUT]}))
    ra = gq(a)
    assert len(ra) == 1 and ra[0][0] == 0 and ra[0][1] == "👤" and "Đã rút bài" in ra[0][2] and "PMID 111" in ra[0][2]
    assert ra[0][3] == "python3 tools/kiem_rut_bai_endnote.py" and "KHÔNG tự đổi decision" in ra[0][2]


def test_thieu_endnote_xep_viec_nap_theo_tung_dashboard_chay_kho_truoc(tmp_path):
    ap = {"pmid:1": muc("pmid:1", chu_de=("WebDashboard_A.html",)), "pmid:2": muc("pmid:2", chu_de=("WebDashboard_A.html",)),
          "pmid:3": muc("pmid:3", chu_de=("WebDashboard_B.html",))}
    ra = gq(snap(tmp_path, ap_dung=ap, en=endnote({}), vt=vault(nguon=("PMID 1", "PMID 2", "PMID 3"))))
    nap = dong(ra, "chưa có bản ghi")
    assert len(nap) == 2 and all(x[1] == "🛎" and x[0] == 2 for x in nap)
    cmd = sorted(x[3] for x in nap)
    assert cmd == ["python3 tools/nap_endnote_chu_de.py --file EBM-Dashboards/WebDashboard_A.html",
                   "python3 tools/nap_endnote_chu_de.py --file EBM-Dashboards/WebDashboard_B.html"]
    assert all("--ap-dung" not in c for c in cmd)                       # chạy khô: KHÔNG tự áp dụng ghi EndNote
    assert any("PMID 1, PMID 2" in x[2] for x in nap) and all("phiên có người" in x[2] for x in nap)


def test_thieu_endnote_nhieu_hon_3_dashboard_gop_phan_con_lai(tmp_path):
    ap = {"pmid:%d" % i: muc("pmid:%d" % i, chu_de=("WebDashboard_%d.html" % i,)) for i in range(1, 6)}
    ra = gq(snap(tmp_path, ap_dung=ap, en=endnote({}), vt=vault(nguon=tuple("PMID %d" % i for i in range(1, 6)))))
    assert len(dong(ra, "chưa có bản ghi")) == 4                          # 3 dòng riêng + 1 dòng gộp
    gop = [x for x in ra if "chủ đề khác" in x[2]]
    assert len(gop) == 1 and "còn 2 nguồn" in gop[0][2] and "tổng 5" in gop[0][2] and gop[0][3] == "python3 tools/doi_chieu_ba_noi.py"


def test_chi_trong_thung_rac_la_viec_bac_si_va_khong_dua_lenh_khoi_phuc_hay_xoa(tmp_path):
    ra = gq(snap(tmp_path, en=endnote({"111": [ban_ghi(1, thung_rac=True)]}, {})))
    d = dong(ra, "THÙNG RÁC")
    assert len(d) == 1 and d[0][1] == "👤"
    assert d[0][3] == "python3 tools/doi_chieu_ba_noi.py" and "restore" not in d[0][3] and "xoa" not in d[0][3].lower()


def test_thieu_toan_van_xep_gom_oa_voi_pmid(tmp_path):
    ra = gq(snap(tmp_path, en=endnote({"111": [ban_ghi(1, so_tep=0)]}, {"1": [SAO]})))
    d = dong(ra, "CHƯA có toàn văn")
    assert len(d) == 1 and d[0][1] == "🛎" and d[0][3] == "python3 tools/gom_toan_van_dashboard.py --pmid 111 --unpaywall"


def test_thieu_toan_van_chi_co_doi_khong_dua_lenh_pmid_hong(tmp_path):
    ap = {"doi:10.1/x": muc("doi:10.1/x")}
    ra = gq(snap(tmp_path, ap_dung=ap, en=endnote({"10.1/x": [ban_ghi(1, so_tep=0)]}, {"1": [SAO]}), vt=vault(nguon=("DOI 10.1/x",))))
    d = dong(ra, "CHƯA có toàn văn")
    assert len(d) == 1 and "--pmid" not in d[0][3] and d[0][3] == "python3 tools/doi_chieu_ba_noi.py"


def test_thieu_obsidian_chi_khi_vault_do_duoc(tmp_path):
    ra = gq(snap(tmp_path, vt=vault(nguon=("PMID 999",))))
    d = dong(ra, "chưa có hồ sơ trong vault")
    assert len(d) == 1 and d[0][1] == "🛎" and d[0][3] == "python3 tools/xuat_obsidian.py --phong-nen"
    assert gq(snap(tmp_path, vt=vault(bat=False))) == []                    # chưa bật Obsidian ⇒ im lặng
    assert gq(snap(tmp_path, vt=vault(do_duoc=False))) == []                # không đo được ⇒ không đếm là thiếu


def test_thieu_the_sao_khong_lap_voi_giac_quan_gan_tag(tmp_path):
    assert gq(snap(tmp_path, en=endnote({"111": [ban_ghi(1)]}, {}))) == []


def test_khong_dat_luat_sao_khong_ra_dong_nao(tmp_path):
    assert gq(snap(tmp_path, ap_dung={"pmid:111": muc("pmid:111", dat_sao=False)}, en=endnote({"111": [ban_ghi(1)]}, {}))) == []


def test_de_tai_thieu_tltk_xep_nap_theo_de_tai_va_rut_bai_la_uu_tien_0(tmp_path):
    en = endnote({"111": [ban_ghi(1)], "7": [ban_ghi(7)]}, {"1": [SAO], "7": [RUT]})
    nguon = "DE_CUONG_NOP_HOI_DONG_DT-1.md (mục TÀI LIỆU THAM KHẢO)"
    ra = gq(snap(tmp_path, en=en, de_tai=[{"ma": "DT-1", "tltk": ["7", "8", "9"], "nguon": nguon, "do_duoc": True,
                                           "lenh_nap": DC.lenh_nap_de_tai("DT-1", nguon)}]))
    thieu = dong(ra, "chưa có trong EndNote")
    assert len(thieu) == 1 and thieu[0][1] == "🛎" and thieu[0][3] == "python3 tools/nap_endnote_de_tai.py --study DT-1"
    assert "2/3" in thieu[0][2]
    rut = [x for x in ra if x[0] == 0]
    assert len(rut) == 1 and "DT-1" in rut[0][2] and rut[0][3] == "python3 tools/kiem_rut_bai_endnote.py"


def test_de_tai_khong_dem_khi_endnote_khong_do_duoc(tmp_path):
    a = snap(tmp_path, en=endnote(do_duoc=False, bat=True), de_tai=[{"ma": "DT", "tltk": ["1"]}])
    assert gq(a) == []


def test_anh_chup_mau_thuan_endnote_khong_do_duoc_ma_de_tai_co_danh_sach_thieu_khong_sinh_dong(tmp_path):
    """Phòng thủ tầng hai: dù bảng đề tài (do tay/phiên bản cũ) còn danh sách «thiếu», EndNote KHÔNG đo được thì KHÔNG được đếm là thiếu."""
    a = snap(tmp_path, en=endnote({}), de_tai=[{"ma": "DT-1", "tltk": ["7", "8"]}])
    assert any("DT-1" in x[2] for x in gq(a))              # nền: EndNote đo được ⇒ có dòng
    a["endnote"] = {"bat": False, "do_duoc": False, "ly_do": "chưa khai", "so_ban_ghi": None}
    assert gq(a) == [] and TD._GIAC_QUAN_CHET == []


def test_nhieu_loi_cung_luc_ra_nhieu_dong_dung_thu_tu_uu_tien(tmp_path):
    ap = {"pmid:1": muc("pmid:1"), "pmid:2": muc("pmid:2"), "pmid:3": muc("pmid:3")}
    en = endnote({"1": [ban_ghi(1)], "3": [ban_ghi(3, so_tep=0)]}, {"1": [RUT], "3": [SAO]})
    ra = gq(snap(tmp_path, ap_dung=ap, en=en, vt=vault(nguon=("PMID 1", "PMID 2", "PMID 3"))))
    assert sorted(x[0] for x in ra) == [0, 2, 3]                          # rút · thiếu EndNote · thiếu toàn văn
    assert min(ra)[0] == 0 and min(ra)[1] == "👤"


def test_moi_dong_co_dung_khuon_bon_phan_tu_va_lenh_la_python3(tmp_path):
    ap = {"pmid:1": muc("pmid:1"), "pmid:2": muc("pmid:2")}
    ra = gq(snap(tmp_path, ap_dung=ap, en=endnote({"1": [ban_ghi(1, so_tep=0)]}, {"1": [RUT]}), vt=vault(nguon=("PMID 1",))))
    assert ra
    for muc_ in ra:
        assert len(muc_) == 4 and isinstance(muc_[0], int) and muc_[1] in ("👤", "🛎") and muc_[2] and muc_[3].startswith("python3 tools/")


def test_ds_ngan_cat_danh_sach_dai():
    assert TD._ds_ngan(["a", "b", "c"]) == "a, b, c"
    assert TD._ds_ngan(list("abcdefgh"), 3) == "a, b, c … (+5)"


def test_giac_quan_chi_doc_khong_ghi_gi(tmp_path):
    a = snap(tmp_path, en=endnote({}))
    DC.ghi_anh_chup(a, bay_gio=BAY_GIO)

    def chup(thu_muc: Path):
        return {str(p.relative_to(thu_muc)): (p.stat().st_mtime_ns, p.read_bytes()) for p in thu_muc.rglob("*") if p.is_file()}
    truoc = chup(tmp_path)
    assert gq(a)
    assert TD.giac_quan_doi_chieu_ba_noi(tep=DC.TEP_ANH_CHUP, bay_gio=BAY_GIO + dt.timedelta(minutes=1))
    assert chup(tmp_path) == truoc


def test_giac_quan_doc_anh_tu_tep_khi_khong_truyen_anh(tmp_path):
    DC.ghi_anh_chup(snap(tmp_path, en=endnote({})), bay_gio=BAY_GIO)
    ra = TD.giac_quan_doi_chieu_ba_noi(tep=DC.TEP_ANH_CHUP, bay_gio=BAY_GIO + dt.timedelta(minutes=1))
    assert any("chưa có bản ghi" in x[2] for x in ra)


def test_cam_bien_tu_loi_la_giac_quan_chet_khong_phai_on():
    ra = TD.giac_quan_doi_chieu_ba_noi(anh={"he_chung_cu": {"do_duoc": True}, "endnote": {"do_duoc": True}, "bang": "không-phải-dict",
                                            "do_luc": BAY_GIO.isoformat()}, bay_gio=BAY_GIO)
    assert ra == [] and len(TD._GIAC_QUAN_CHET) == 1 and "đối chiếu ba nơi" in TD._GIAC_QUAN_CHET[0]
    assert "lỗi" in TD._GIAC_QUAN_CHET[0]


def test_giac_quan_tang_bo_dem_chay(tmp_path):
    truoc = TD._SO_GIAC_QUAN["chay"]
    gq(snap(tmp_path))
    assert TD._SO_GIAC_QUAN["chay"] == truoc + 1


def test_trang_thai_giac_quan_dung_khop_hang_so_cua_cong_cu():
    """Đổi tên một trạng thái ở công cụ mà quên giác quan ⇒ giác quan âm thầm hết nhận — chốt khớp tên."""
    nguon = (REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    cay = ast.parse(nguon)
    ham = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "giac_quan_doi_chieu_ba_noi")
    dung = {n.value for n in ast.walk(ham) if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in DC.TRANG_THAI}
    assert dung == {"rut_bai_con_apply", "chi_trong_thung_rac", "thieu_toan_van", "thieu_obsidian"}
    assert "thieu_sao" not in dung                                      # do `giac_quan_gan_tag_endnote` lo


def test_main_that_su_goi_giac_quan_doi_chieu_ba_noi():
    """Một công cụ KHÔNG ai gọi thì với dây chuyền hằng ngày nó không tồn tại: tìm LỜI GỌI trong `main()` (nút AST)."""
    cay = ast.parse((REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8"))
    ham_main = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    goi = [n for n in ast.walk(ham_main) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
           and n.func.id == "giac_quan_doi_chieu_ba_noi"]
    assert len(goi) == 1
    gop = [n for n in ast.walk(ham_main) if isinstance(n, ast.AugAssign) and n.value is goi[0]]
    assert len(gop) == 1


def test_chay_that_tren_cay_nay_khong_ne_ngoai_le(tmp_path):
    assert TD.giac_quan_doi_chieu_ba_noi(da_khai_endnote=False, tep=tmp_path / "khong-co.json") == [] and TD._GIAC_QUAN_CHET == []


# ───────────────────────────── dây nối tu_sua_chua ─────────────────────────────
def test_tu_sua_chua_co_muc_lam_moi_anh_chup_va_chay_duoc_ca_hai_lenh():
    tsc = _nap("_tsc_dcbn_test", "tu_sua_chua.py")
    muc_ = [v for v in tsc.VIEC_MAY if "doi_chieu_ba_noi.py" in " ".join(v[1])]
    assert len(muc_) == 1
    mo_ta, do, sua, cloud = muc_[0]
    assert do[-1] == "--kiem" and sua[-1] == "--phong-nen"
    assert cloud is False                     # phiên Cloud không có EndNote/Obsidian của máy
    assert (REPO / "tools" / "doi_chieu_ba_noi.py").is_file()
    assert "ba nơi" in mo_ta


def test_cong_cu_khong_import_thu_vien_ngoai_va_khong_ghi_ngoai_state():
    """Hợp đồng CHỈ-ĐỌC: nguồn không gọi `.write_text`/`os.remove`/`shutil` lên EndNote/vault/dashboard; chỉ ghi ảnh chụp + khoá."""
    nguon = (REPO / "tools" / "doi_chieu_ba_noi.py").read_text(encoding="utf-8")
    cay = ast.parse(nguon)
    goi_ten = {n.func.attr for n in ast.walk(cay) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    assert not ({"rmtree", "remove", "rename", "copy", "copy2", "copyfile", "move", "write_text", "write_bytes"} & goi_ten)
    nhap = {a.name.split(".")[0] for n in ast.walk(cay) if isinstance(n, ast.Import) for a in n.names}
    nhap |= {n.module.split(".")[0] for n in ast.walk(cay) if isinstance(n, ast.ImportFrom) and n.module}
    assert nhap <= {"__future__", "argparse", "datetime", "hashlib", "importlib", "json", "os", "subprocess", "sys", "time", "pathlib"}
    assert "osascript" not in nguon                                       # không AppleScript (KN: EndNote chỉ đọc qua sdb.eni)
    goi_subprocess = {n.func.attr for n in ast.walk(cay) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                      and n.value.id == "subprocess" for n in [n] if True} if False else \
        {n.attr for n in ast.walk(cay) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "subprocess"}
    assert goi_subprocess <= {"Popen", "DEVNULL"}


def test_state_nam_ngoai_git_de_khong_lam_ban_cay_lam_viec():
    """Ảnh chụp chạy ở nền, ghi mỗi vài giờ: nếu nằm trong cây git sẽ làm `git status` bẩn liên tục."""
    gi = (REPO / ".gitignore").read_text(encoding="utf-8")
    assert "/*" in gi.splitlines() and "!/state" not in gi.splitlines()
    assert DC.TEP_ANH_CHUP.name == "doi-chieu-ba-noi.json"
    assert _nap("_dcbn_goc", "doi_chieu_ba_noi.py").TEP_ANH_CHUP.parent.name == "state"


# ───────────── danh mục TLTK đề tài: không đọc được ≠ «0 · thiếu 0» (03/12/2026 — C1a 60 TLTK bị báo 0) ─────────────
def test_lenh_nap_de_tai_dung_cong_cu_theo_nguon_danh_muc():
    assert DC.lenh_nap_de_tai("A", "DE_CUONG_NOP_HOI_DONG_A.md (mục TÀI LIỆU THAM KHẢO)") == "python3 tools/nap_endnote_de_tai.py --study A"
    assert DC.lenh_nap_de_tai("A", "DANH_MUC_TRICH_DAN_A.json") == "python3 tools/nap_endnote_chu_de.py --de-tai A"
    assert DC.lenh_nap_de_tai("A", "study_meta.json (pmids)") == DC.LENH_XEM_DOI_CHIEU == DC.lenh_nap_de_tai("A", "")


class NcKhongDoc(NcGia):
    def doc_danh_muc_tltk(self, thu_muc):
        return {"tham_khao": [], "nguon": "", "khong_dinh_danh": 0,
                "canh_bao": ["đề cương nộp `X` không đọc được mục TLTK (ValueError) — đã lùi nguồn"]}


def test_khong_doc_duoc_danh_muc_la_khong_do_duoc_khong_bao_gio_0_thieu_0(tmp_path, capsys):
    dt_ = DC.doc_de_tai(tmp_path, NcKhongDoc(tmp_path, ["C1"], {}))
    assert dt_[0]["do_duoc"] is False and "ValueError" in dt_[0]["ly_do"] and "không đọc được danh mục" in dt_[0]["ly_do"]
    en = endnote({"1": [ban_ghi(1)]}, {})
    h = DC.phan_loai_de_tai(dt_[0], en, tag_rut_bai=RUT)
    assert h["danh_muc_do_duoc"] is False and h["co_trong_endnote"] is None and h["chi_thung_rac"] is None and h["thieu"] == []
    a = anh_mau(tmp_path, en=en, de_tai=dt_)
    DC.in_bang(a)
    van = capsys.readouterr().out
    assert "Đề tài C1: danh mục TLTK KHÔNG ĐO ĐƯỢC — " in van and "ValueError" in van and "thiếu 0" not in van
    ra = gq(a)
    d = dong(ra, "không đọc được danh mục")
    assert len(d) == 1 and d[0][1] == "🛎" and "C1" in d[0][2] and d[0][3] == DC.LENH_XEM_DOI_CHIEU
    # EndNote CHƯA BẬT vẫn báo (danh mục hỏng là chuyện của hệ nghiên cứu); bật mà không đọc được ⇒ cả giác quan ⚪ (thiết kế cũ)
    assert len(dong(gq(anh_mau(tmp_path, en=endnote(do_duoc=False, bat=False), de_tai=dt_)), "không đọc được danh mục")) == 1


def test_danh_muc_doc_duoc_mang_nguon_khong_dinh_danh_lenh_nap_va_canh_bao_lui_nguon(tmp_path, capsys):
    class NcDocDuoc(NcGia):
        def doc_danh_muc_tltk(self, thu_muc):
            return {"tham_khao": [{"pmid": "1", "doi": ""}, {"pmid": "", "doi": "10.1/x"}], "khong_dinh_danh": 3,
                    "nguon": "DE_CUONG_NOP_HOI_DONG_C1.md (mục TÀI LIỆU THAM KHẢO)", "canh_bao": ["cảnh báo thử"]}
    dt_ = DC.doc_de_tai(tmp_path, NcDocDuoc(tmp_path, ["C1"], {}))
    assert dt_[0]["do_duoc"] is True and dt_[0]["khong_dinh_danh"] == 3 and dt_[0]["ly_do"] == "cảnh báo thử"
    assert dt_[0]["lenh_nap"] == "python3 tools/nap_endnote_de_tai.py --study C1" and dt_[0]["tltk"] == ["1", "10.1/x"]
    a = anh_mau(tmp_path, en=endnote({"1": [ban_ghi(1)]}, {}), de_tai=dt_)
    h = a["bang"]["de_tai"][0]
    assert h["co_trong_endnote"] == 1 and h["thieu"] == ["10.1/x"] and h["khong_dinh_danh"] == 3
    DC.in_bang(a)
    van = capsys.readouterr().out
    assert "Đề tài C1: 2 TLTK có PMID/DOI (+3 không định danh) [DE_CUONG_NOP_HOI_DONG_C1.md" in van
    assert "thiếu: 10.1/x ⇒ python3 tools/nap_endnote_de_tai.py --study C1 (chạy khô trước)" in van and "  ⚠ cảnh báo thử" in van
    t = dong(gq(a), "chưa có trong EndNote")
    assert len(t) == 1 and t[0][3] == "python3 tools/nap_endnote_de_tai.py --study C1" and "1/2" in t[0][2]


def test_doc_de_tai_that_doc_de_cuong_nop_qua_obsidian_nghien_cuu_that(tmp_path):
    nc_that = _nap("_nc_dcbn_test", "obsidian_nghien_cuu.py")
    e = tmp_path / "medical-ebm-automation" / "exports" / "C1"
    e.mkdir(parents=True)
    (tmp_path / "medical-ebm-automation" / "tools").mkdir()
    (tmp_path / "medical-ebm-automation" / "tools" / nc_that.TEN_CONG_CU).write_text("", encoding="utf-8")
    (e / "study_meta.json").write_text(json.dumps({"title": "Đề tài", "pmids": ["9"]}), encoding="utf-8")
    (e / "DE_CUONG_NOP_HOI_DONG_C1.md").write_text(
        "# Đề cương\n\n## TÀI LIỆU THAM KHẢO\n\n1. A. Bài. TC. 2020;1:1. PMID: 12345678.\n2. B. Bài. TC. 2021;2:2. doi:10.1234/AB.\n"
        "3. Bộ Y tế. Quyết định 1. Hà Nội: Bộ Y tế; 2020.\n", encoding="utf-8")
    r = DC.doc_de_tai(tmp_path, nc_that)
    assert [(d["ma"], d["tltk"], d["khong_dinh_danh"], d["do_duoc"]) for d in r] == [("C1", ["12345678", "10.1234/ab"], 1, True)]
    assert r[0]["lenh_nap"] == "python3 tools/nap_endnote_de_tai.py --study C1"
    (e / "DE_CUONG_NOP_HOI_DONG_C1.md").unlink()                  # lùi về study_meta.pmids (bản cũ bỏ qua meta ⇒ 0)
    r = DC.doc_de_tai(tmp_path, nc_that)
    assert r[0]["tltk"] == ["9"] and r[0]["do_duoc"] is True and r[0]["lenh_nap"] == DC.LENH_XEM_DOI_CHIEU
