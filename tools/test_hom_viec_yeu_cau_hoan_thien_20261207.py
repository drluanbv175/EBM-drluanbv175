"""Hòm việc + trang Obsidian đọc lớp thứ tư của Research Governor — sổ yêu cầu hoàn thiện của bác sĩ (07/12/2026, R-29).

Bác sĩ (nguyên văn 07/12/2026): «Đó là tất cả vấn đề được báo là giao hoàn thiện và báo là hoàn thiện không biết đã đúng
và trung thực chưa»; «Thực hiện tất cả các vấn đề hoàn thiện cho tôi đảm bảo sự trung thực và đừng để quên sau đó xây đi
xây lại hệ thống mất thời gian».

Repo y khoa thêm lớp `yeu_cau_hoan_thien` vào `governor_nghien_cuu.py lop-he --json` và khoá mới `viec_nguoi` (mục
CHO_BAC_SI: dự thảo + gói 8 thành phần đã soạn, chờ lời duyệt nguyên văn) — mã thoát không đổi. Test khoá:
  • `viec_nguoi` sống ⇒ dòng 👤 ưu tiên 3 kèm lệnh của mục; vắng khoá (repo y khoa cũ) ⇒ coi là rỗng, không chết;
    có mà sai khuôn ⇒ giác quan CHẾT, không tin cả kết quả (fail-closed);
  • lượt tuần: `viec_nguoi_chung` của lớp hệ thống bị thay bằng số sống; không đo sống được ⇒ giữ, DÁN nhãn ảnh chụp;
    mục 👤 không thuộc lớp hệ thống luôn giữ;
  • tập nguồn lớp hệ thống có `yeu_cau_hoan_thien` ở CẢ hòm việc lẫn trang Obsidian;
  • trang Obsidian «Việc đang chờ» mục 3 hiện việc 👤 toàn hệ của lượt tuần khi hòm việc không đọc được, và không lặp
    lại khi hòm việc đọc được (hòm việc đã mang bản sống); đếm vào «việc người có vai».
Công cụ governor là tệp Python GIẢ trong thư mục tạm (dùng chung bộ dựng của test 05/12). Cần bác sĩ kiểm chứng.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, HERE / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


H = _nap("_h_lop_he_song_0512", "test_hom_viec_lop_he_song_20261205.py")  # bộ dựng repo y khoa giả + lượt tuần
BAY_GIO = H.BAY_GIO

VN_SONG = {"nguon": "yeu_cau_hoan_thien",
           "mo_ta": "Yêu cầu hoàn thiện của bác sĩ: 1 mục chờ bác sĩ duyệt (YC-15)",
           "lenh": "python3 tools/yeu_cau_hoan_thien.py kiem"}
VN_TUAN = {"nguon": "yeu_cau_hoan_thien", "mo_ta": "Yêu cầu hoàn thiện của bác sĩ: 2 mục chờ bác sĩ duyệt (YC-12, YC-15)",
           "lenh": "x yc"}
VN_KHAC = {"nguon": "trinh_ky_cong", "mo_ta": "gói ký toàn hệ chờ PI", "lenh": "x pi"}


@pytest.fixture
def tdx():
    m = _nap("_tdx_yeu_cau_hoan_thien", "tu_de_xuat_viec.py")
    m._GIAC_QUAN_CHET.clear()
    m._CHUA_DO.clear()
    return m


def _song_nguoi(viec_nguoi):
    s = H._song()
    s["viec_nguoi"] = viec_nguoi
    return s


# ───────────────────────────── đo sống ─────────────────────────────
def test_viec_nguoi_song_la_dong_bac_si_uu_tien_3_kem_lenh(tmp_path, tdx):
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, song=_song_nguoi([VN_SONG])), bay_gio=BAY_GIO)
    assert (3, "👤", "Research Governor (đo sống 08:38 UTC): Yêu cầu hoàn thiện của bác sĩ: 1 mục chờ bác sĩ duyệt "
                    "(YC-15)", "python3 tools/yeu_cau_hoan_thien.py kiem") in viec
    assert not any("ba lớp hệ thống đo sống" in x for x in tdx._GIAC_QUAN_CHET)


def test_vang_khoa_viec_nguoi_o_repo_y_khoa_cu_thi_coi_la_rong(tmp_path, tdx):
    song = H._song()
    assert "viec_nguoi" not in song
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, song=song), bay_gio=BAY_GIO)
    assert not [v for v in viec if v[1] == "👤"]
    assert not any("ba lớp hệ thống đo sống" in x for x in tdx._GIAC_QUAN_CHET)


@pytest.mark.parametrize("sai", [{"nguon": "x"}, ["chuoi"], "khong-phai-danh-sach"])
def test_viec_nguoi_sai_khuon_thi_giac_quan_chet(tmp_path, tdx, sai):
    tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, tuan=H._tuan(), song=_song_nguoi(sai)), bay_gio=BAY_GIO)
    assert len(tdx._GIAC_QUAN_CHET) == 1 and "đầu ra không đọc được" in tdx._GIAC_QUAN_CHET[0]
    # Không tin số sống ⇒ ảnh chụp tuần có nhãn (như ba lớp cũ).
    assert any(x.endswith("— chưa đo sống được)") and "16 mục" in x for x in tdx._CHUA_DO)


# ───────────────────────────── lượt tuần ─────────────────────────────
def test_viec_nguoi_chung_cua_lop_he_bi_thay_bang_so_song_muc_khac_giu(tmp_path, tdx):
    tuan = H._tuan(viec_nguoi_chung=[VN_TUAN, VN_KHAC])
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, tuan=tuan, song=_song_nguoi([VN_SONG])),
                                             bay_gio=BAY_GIO)
    nguoi = [v for v in viec if v[1] == "👤"]
    assert [v[2] for v in nguoi] == [
        "Research Governor (đo sống 08:38 UTC): Yêu cầu hoàn thiện của bác sĩ: 1 mục chờ bác sĩ duyệt (YC-15)",
        "Research Governor: gói ký toàn hệ chờ PI"]
    assert not any("YC-12" in v[2] for v in viec), "số của ảnh chụp tuần không được trình khi đã đo sống"
    assert all(v[0] == 3 for v in nguoi)


def test_khong_do_song_duoc_thi_viec_nguoi_chung_dan_nhan_anh_chup(tmp_path, tdx):
    tuan = H._tuan(viec_nguoi_chung=[VN_TUAN, VN_KHAC])
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, tuan=tuan, ra="", ma=3), bay_gio=BAY_GIO)
    nhan = " (ảnh chụp lượt tuần 2026-12-06T11:40+00:00 — chưa đo sống được)"
    assert (3, "👤", f"Research Governor: Yêu cầu hoàn thiện của bác sĩ: 2 mục chờ bác sĩ duyệt (YC-12, YC-15){nhan}",
            "x yc") in viec
    assert (3, "👤", "Research Governor: gói ký toàn hệ chờ PI", "x pi") in viec  # mục khác: không dán nhãn


# ───────────────────────────── hợp đồng hai bản sao tập nguồn ─────────────────────────────
def test_tap_nguon_co_lop_thu_tu_o_ca_hai_noi(tdx):
    vc = _nap("_vc_yeu_cau_hoan_thien", "obsidian_viec_cho.py")
    assert "yeu_cau_hoan_thien" in tdx.NGUON_LOP_HE_GOVERNOR
    assert vc.NGUON_LOP_HE_GOVERNOR == tdx.NGUON_LOP_HE_GOVERNOR


# ───────────────────────────── trang Obsidian «Việc đang chờ» ─────────────────────────────
def _trang(hv_doc_duoc: bool) -> tuple[str, dict]:
    vc = _nap("_vc_yeu_cau_hoan_thien_trang", "obsidian_viec_cho.py")
    hv = vc.Nguon("state/hom-viec.json", {"sinh_luc": "2026-12-07T09:00:00", "viec": [], "chet": [], "chua_do": []}
                  if hv_doc_duoc else None, None if hv_doc_duoc else "tệp vắng")
    gv = vc.Nguon("x.json", H._tuan(viec_nguoi_chung=[VN_TUAN, VN_KHAC]), None)
    return "\n".join(vc.dung_trang(hv, gv, thu_muc_chi_muc="01 Chỉ mục")), vc.dem(hv, gv)


def test_obsidian_hien_viec_nguoi_toan_he_khi_hom_viec_khong_doc_duoc():
    t, d = _trang(False)
    assert "### Toàn hệ — lớp hệ thống" in t and "YC-12, YC-15" in t and "gói ký toàn hệ chờ PI" in t
    assert d["so_viec_nguoi_co_vai"] == 2


def test_obsidian_khong_lap_viec_nguoi_lop_he_khi_hom_viec_doc_duoc():
    t, d = _trang(True)
    assert "YC-12" not in t  # hòm việc đã mang bản sống của lớp hệ thống
    assert "gói ký toàn hệ chờ PI" in t  # mục không thuộc lớp hệ thống: giữ
    assert d["so_viec_nguoi_co_vai"] == 1
