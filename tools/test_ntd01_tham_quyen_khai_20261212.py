"""NTD-01 nhận mã thẩm quyền do giác quan NGUỒN khai (12/12/2026) — sửa lỗi gắn nhầm «ngoài danh mục thẩm quyền».

Đo 11/12/2026: hòm việc in «🤖 [NTD-01 ngoài danh mục thẩm quyền — hệ làm] Research Governor (đo sống …): Yêu cầu hoàn
thiện của bác sĩ: 6 mục chờ bác sĩ duyệt (YC-05, YC-10, YC-12, YC-15, YC-16, YC-19C) — YC-05: phụ thuộc YC-12: 👤 chờ bác
sĩ duyệt». Sổ `medical-ebm-automation/config/yeu_cau_hoan_thien.json` khai `duyet.tham_quyen = "TQ-11"` cho YC-12/15/16/
19C; YC-05/YC-10 chờ đúng các mục đó ⇒ cả sáu THUỘC danh mục đóng. Nguyên nhân gốc: `nguyen_tac_duyet.phan_loai` chỉ dò
TỪ KHOÁ trong chữ của dòng, dòng gộp của governor không có từ khoá nào. Sửa tại nguồn (cặp PR repo y khoa): governor
mang `tham_quyen` (mã TQ-xx, mục phụ thuộc kế thừa) ⇒ giác quan hòm việc chuyển sang phần tử thứ 5 ⇒ `chuan_hoa` nhận mã
khai hợp lệ trước khi dò chữ.

Chốt giữ:
  • `tham_quyen_khai`: đúng MỘT mã thuộc danh mục (chuỗi hoặc danh sách, bỏ trùng) ⇒ mã; mã lạ · ≥ 2 mã · sai khuôn ⇒ None;
    danh mục không đọc được ⇒ dùng bộ mã của `PHAN_LOAI`;
  • `chuan_hoa`: dòng governor KHÔNG khai ⇒ vẫn NTD-01 (hành vi cũ, phép thử đối chứng); khai TQ-11 ⇒ giữ 👤, loại TQ-11, đủ
    gói 8 thành phần; khai thắng từ khoá trong chữ; khai không hợp lệ ⇒ dò chữ; NTD-02 «hệ còn việc» vẫn thắng khai báo;
    khai báo và ghi đè gói cùng phần tử thứ 5 đều được dùng;
  • giác quan governor: mục `viec_nguoi` (sống) và `viec_nguoi_chung` (lượt tuần) mang `tham_quyen` danh sách không rỗng ⇒
    dòng 👤 có phần tử thứ 5 `{"tham_quyen": [..]}`; vắng · rỗng · sai khuôn ⇒ dòng 4 trường như cũ;
  • trọn đường: đầu ra giác quan qua `chuan_hoa` ⇒ 👤 TQ-11, báo cáo không có dòng «ngoài danh mục».
  • `du_thao` của nguồn ⇒ «căn cứ» của gói = các bản dự thảo + lệnh đo lại; tệp mở được ⇒ gói đủ bốn trụ, không sinh
    dòng 🤖 «hoàn thiện gói duyệt»; tệp vắng ⇒ vẫn báo chưa sẵn sàng (chữ «dự thảo» không làm xanh giả).
Fixture giả, ngoại tuyến (công cụ governor là tệp Python giả của bộ dựng 05/12). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import nguyen_tac_duyet as N  # noqa: E402


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, HERE / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


H = _nap("_h_lop_he_song_ntd01", "test_hom_viec_lop_he_song_20261205.py")  # repo y khoa giả + lượt tuần
BAY_GIO = H.BAY_GIO
HOM_NAY = dt.date(2026, 12, 12)

# Đúng chữ dòng đo 11/12/2026 (không có từ khoá nào của PHAN_LOAI).
VIEC_GOV = ("Research Governor (đo sống 23:36 UTC): Yêu cầu hoàn thiện của bác sĩ: 6 mục chờ bác sĩ duyệt (YC-05, YC-10, "
            "YC-12, YC-15, YC-16, YC-19C) — YC-05: phụ thuộc YC-12: 👤 chờ bác sĩ duyệt")
LENH_GOV = "python3 tools/governor_nghien_cuu.py hien-chuong"
VN_TQ = {"nguon": "yeu_cau_hoan_thien", "mo_ta": "Yêu cầu hoàn thiện của bác sĩ: 6 mục chờ bác sĩ duyệt (YC-05, YC-10, "
         "YC-12, YC-15, YC-16, YC-19C) — YC-05: phụ thuộc YC-12: 👤 chờ bác sĩ duyệt", "lenh": LENH_GOV,
         "tham_quyen": ["TQ-11"]}


@pytest.fixture
def tdx():
    m = _nap("_tdx_ntd01_tham_quyen", "tu_de_xuat_viec.py")
    m._GIAC_QUAN_CHET.clear()
    m._CHUA_DO.clear()
    return m


def _song_nguoi(viec_nguoi):
    s = H._song()
    s["viec_nguoi"] = viec_nguoi
    return s


# ───────────────────────────────────────────────────────────── tham_quyen_khai
@pytest.mark.parametrize("tq, mong", [
    ("TQ-11", "TQ-11"),
    (["TQ-11"], "TQ-11"),
    (["TQ-11", "TQ-11"], "TQ-11"),
    (["TQ-11", "TQ-04"], None),
    (["TQ-99"], None),
    ("TQ-11 (KNT-03 đang khoá)", None),
    ([], None),
    (None, None),
    ([11], None),
    ({"ma": "TQ-11"}, None),
])
def test_tham_quyen_khai_dung_mot_ma_trong_danh_muc(tq, mong):
    assert N.tham_quyen_khai(tq, N._ten_tq()) == mong


def test_tham_quyen_khai_theo_danh_muc_va_lui_ve_phan_loai():
    assert N.tham_quyen_khai(["TQ-11"], {"TQ-04": "x"}) is None, "mã ngoài danh mục đang dùng không được nhận"
    assert N.tham_quyen_khai(["TQ-11"], {}) == "TQ-11", "danh mục không đọc được ⇒ bộ mã của PHAN_LOAI"
    assert N.tham_quyen_khai(["TQ-11"]) == "TQ-11"


# ───────────────────────────────────────────────────────────── chuan_hoa
def test_doi_chung_dong_governor_khong_khai_van_la_ntd01():
    assert N.phan_loai(VIEC_GOV, LENH_GOV) is None
    ra, bc = N.chuan_hoa([(3, "👤", VIEC_GOV, LENH_GOV)], hom_nay=HOM_NAY)
    assert ra[0][1] == "🤖" and ra[0][2].startswith("[NTD-01") and len(bc["ngoai_danh_muc"]) == 1


def test_dong_governor_khai_tq11_giu_bac_si_du_goi():
    ra, bc = N.chuan_hoa([(3, "👤", VIEC_GOV, LENH_GOV, {"tham_quyen": ["TQ-11"]})], hom_nay=HOM_NAY)
    assert ra[0][:4] == (3, "👤", VIEC_GOV, LENH_GOV)
    assert ra[0][4]["loai"] == "TQ-11" and bc["ngoai_danh_muc"] == []
    goi = ra[0][4]["goi"]
    assert all(goi[t] for t in N.THANH_PHAN_GOI) and "tham_quyen" not in ra[0][4]


def test_khai_bao_thang_tu_khoa_trong_chu():
    viec = "Sửa watchlist chủ đề suy tim"  # chữ chỉ khớp TQ-04 («watchlist»)
    assert N.phan_loai(viec) == "TQ-04"
    ra, _ = N.chuan_hoa([(2, "👤", viec, "x", {"tham_quyen": ["TQ-11"]})], hom_nay=HOM_NAY)
    assert ra[0][4]["loai"] == "TQ-11"


@pytest.mark.parametrize("khai", [["TQ-99"], ["TQ-11", "TQ-04"], "khong-phai-ma", []])
def test_khai_khong_hop_le_thi_do_chu(khai):
    ra, bc = N.chuan_hoa([(3, "👤", VIEC_GOV, LENH_GOV, {"tham_quyen": khai})], hom_nay=HOM_NAY)
    assert ra[0][1] == "🤖" and ra[0][2].startswith("[NTD-01") and len(bc["ngoai_danh_muc"]) == 1
    ra, _ = N.chuan_hoa([(2, "👤", "Bộ vàng: 40 mục chưa có nhãn", "x", {"tham_quyen": khai})], hom_nay=HOM_NAY)
    assert ra[0][4]["loai"] == "TQ-13", "khai không hợp lệ ⇒ vẫn dò chữ như cũ"


def test_ntd02_he_con_viec_van_thang_khai_bao():
    ra, bc = N.chuan_hoa([(2, "👤", "Cổng G0 · gl ĐANG CHẶN: hệ còn việc: G0-AUTO-00 — sửa", "y",
                          {"tham_quyen": ["TQ-03"]})], hom_nay=HOM_NAY)
    assert ra[0][1] == "🤖" and ra[0][2].startswith("[NTD-02") and len(bc["he_con_viec"]) == 1


def test_khai_bao_cung_ghi_de_goi():
    ra, _ = N.chuan_hoa([(3, "👤", VIEC_GOV, LENH_GOV, {"tham_quyen": ["TQ-11"], "goi": {"lenh_ghi": "LỆNH RIÊNG"}})],
                        hom_nay=HOM_NAY)
    assert ra[0][4]["loai"] == "TQ-11" and ra[0][4]["goi"]["lenh_ghi"] == "LỆNH RIÊNG"


# ───────────────────────────────────────────────────────────── giác quan governor
def test_viec_nguoi_song_mang_tham_quyen_sang_phan_tu_thu_5(tmp_path, tdx):
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, song=_song_nguoi([VN_TQ])), bay_gio=BAY_GIO)
    nguoi = [v for v in viec if v[1] == "👤"]
    assert len(nguoi) == 1 and len(nguoi[0]) == 5 and nguoi[0][4] == {"tham_quyen": ["TQ-11"]}
    assert nguoi[0][2].startswith("Research Governor (đo sống 08:38 UTC): Yêu cầu hoàn thiện") and nguoi[0][3] == LENH_GOV


@pytest.mark.parametrize("tq", [None, [], "TQ-11"], ids=["vang", "rong", "chuoi"])
def test_khong_khai_hoac_sai_khuon_la_dong_4_truong(tmp_path, tdx, tq):
    x = {k: v for k, v in VN_TQ.items() if k != "tham_quyen"}
    if tq is not None:
        x["tham_quyen"] = tq
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, song=_song_nguoi([x])), bay_gio=BAY_GIO)
    assert [len(v) for v in viec if v[1] == "👤"] == [4]


def test_luot_tuan_viec_nguoi_chung_mang_tham_quyen(tmp_path, tdx):
    """Không đo sống được (không có công cụ) ⇒ mục 👤 của lượt tuần vẫn chuyển khai báo thẩm quyền."""
    tuan = H._tuan(viec_nguoi_chung=[dict(VN_TQ, lenh="x yc"), {"nguon": "trinh_ky_cong", "mo_ta": "gói ký", "lenh": "x"}])
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, tuan=tuan), bay_gio=BAY_GIO)
    nguoi = [v for v in viec if v[1] == "👤"]
    assert [v[4] if len(v) > 4 else None for v in nguoi] == [{"tham_quyen": ["TQ-11"]}, None]


def test_tron_duong_giac_quan_qua_chuan_hoa_giu_bac_si_tq11(tmp_path, tdx):
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, song=_song_nguoi([VN_TQ])), bay_gio=BAY_GIO)
    ra, bc = N.chuan_hoa(viec, hom_nay=HOM_NAY)
    nguoi = [r for r in ra if r[1] == "👤"]
    assert len(nguoi) == 1 and nguoi[0][4]["loai"] == "TQ-11"
    assert bc["ngoai_danh_muc"] == [] and not any("[NTD-01" in r[2] for r in ra)


# ───────────────────────────────────────────────────────────── dự thảo làm căn cứ gói NTD-00
DU_THAO = ["audit/GOI-QUYET-DINH-VONG-TU-THI-CONG-GOVERNOR_20261208.md",
           "audit/GOI-QUYET-DINH-KHUNG-NGUYEN-TAC-TOI-CAO_20261208.md"]


def test_du_thao_thanh_can_cu_goi_kem_lenh_do_lai(tmp_path, tdx):
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, song=_song_nguoi([dict(VN_TQ, du_thao=DU_THAO)])),
                                             bay_gio=BAY_GIO)
    them = [v for v in viec if v[1] == "👤"][0][4]
    assert them["tham_quyen"] == ["TQ-11"]
    assert them["goi"] == {"can_cu": "dự thảo + gói 8 thành phần đã soạn: " + ", ".join(DU_THAO)
                                     + f" · đo lại bằng: {LENH_GOV}"}


@pytest.mark.parametrize("du", [[], [""], [1], "audit/x.md"], ids=["rong", "chuoi-rong", "so", "chuoi"])
def test_du_thao_sai_khuon_khong_ghi_de_goi(tmp_path, tdx, du):
    viec = tdx.giac_quan_governor_nghien_cuu(H._mea(tmp_path, song=_song_nguoi([dict(VN_TQ, du_thao=du)])),
                                             bay_gio=BAY_GIO)
    assert [v for v in viec if v[1] == "👤"][0][4] == {"tham_quyen": ["TQ-11"]}


def _repo_co_du_thao(tmp_path: Path, tep: list[str]) -> Path:
    repo = tmp_path / "goc"
    for t in tep:
        (repo / t).parent.mkdir(parents=True, exist_ok=True)
        (repo / t).write_text("# gói quyết định\n", encoding="utf-8", newline="\n")
    return repo


def test_tron_duong_du_thao_mo_duoc_thi_goi_san_sang_khong_sinh_dong_hoan_thien(tmp_path, tdx):
    mea = H._mea(tmp_path, song=_song_nguoi([dict(VN_TQ, du_thao=DU_THAO)]))
    viec = tdx.giac_quan_governor_nghien_cuu(mea, bay_gio=BAY_GIO)
    ra, bc = N.chuan_hoa(viec, hom_nay=HOM_NAY, repo=_repo_co_du_thao(tmp_path, DU_THAO), goc_mea=mea)
    nguoi = [r for r in ra if r[1] == "👤"]
    assert len(nguoi) == 1 and nguoi[0][4]["loai"] == "TQ-11"
    bt = nguoi[0][4]["goi"]["bon_tru"]
    assert bt["san_sang_quyet"], bt["con_thieu"]
    assert bc["chua_san_sang"] == [] and not any(r[2].startswith(N.NHAN_HOAN_THIEN) for r in ra)


def test_tron_duong_du_thao_vang_thi_goi_chua_san_sang_van_bao(tmp_path, tdx):
    """Dự thảo khai mà tệp không có ⇒ căn cứ «chưa đạt» ⇒ hệ hoàn thiện (không xanh giả vì chữ «dự thảo»)."""
    mea = H._mea(tmp_path, song=_song_nguoi([dict(VN_TQ, du_thao=DU_THAO)]))
    viec = tdx.giac_quan_governor_nghien_cuu(mea, bay_gio=BAY_GIO)
    ra, bc = N.chuan_hoa(viec, hom_nay=HOM_NAY, repo=_repo_co_du_thao(tmp_path, DU_THAO[:1]), goc_mea=mea)
    assert len(bc["chua_san_sang"]) == 1 and any(r[2].startswith(N.NHAN_HOAN_THIEN) for r in ra)
    assert [r[4]["loai"] for r in ra if r[1] == "👤"] == ["TQ-11"], "thẩm quyền giữ nguyên khi gói chưa đủ"
