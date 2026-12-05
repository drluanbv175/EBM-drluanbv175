"""Hòm việc đo SỐNG ba lớp hệ thống của Research Governor (05/12/2026, kiểm toán — việc N1).

Sự cố: hòm việc chép «Kiểm chứng hệ thống: 16 mục chưa đo được» từ lượt governor TUẦN đã lưu (04/12 08:54) trong khi
`kiem_chung_he_thong.py kiem --json` sống chỉ còn 4 mục chờ đo lại (24 đạt): lượt nền `lam-moi-nen` (M5) đã làm tươi
bản ghi kiểm chứng nhưng ảnh chụp tuần không biết. Vá: `lop_he_governor_song` gọi `governor_nghien_cuu.py lop-he --json`
(repo y khoa) mỗi lần làm mới; mục cùng nguồn của lượt tuần chỉ còn là dự phòng KÈM NHÃN tuổi. Trang Obsidian «Việc đang
chờ» không lặp lại mục ba lớp của lượt tuần khi hòm việc đọc được.

Ở đây công cụ governor là một tệp Python GIẢ trong thư mục tạm (CI repo gốc không kèm repo y khoa): in JSON dựng sẵn,
thoát đúng mã, ghi lại lệnh con đã nhận. Không đọc dữ liệu đề tài thật. Cần bác sĩ kiểm chứng.
"""

from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
BAY_GIO = dt.datetime(2026, 12, 7, 9, 0, tzinfo=dt.timezone.utc)
LUC_TUAN = "2026-12-06T11:40:00+00:00"

GIA = '''import json, sys
from pathlib import Path
d = Path(__file__).resolve().parent
(d / "da_goi.json").write_text(json.dumps(sys.argv[1:]), encoding="utf-8")
cau = json.loads((d / "cau_hinh.json").read_text(encoding="utf-8"))
sys.stdout.write(cau["ra"])
raise SystemExit(cau["ma"])
'''


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, HERE / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


@pytest.fixture
def tdx():
    m = _nap("_tdx_lop_he_song", "tu_de_xuat_viec.py")
    m._GIAC_QUAN_CHET.clear()
    m._CHUA_DO.clear()
    return m


def _song(khong_do=(), viec_he=(), ma=None, luc="2026-12-07T08:38:20+00:00"):
    kd, vh = list(khong_do), list(viec_he)
    return {"schema": "ebm.governor_lop_he/1", "luc": luc, "khong_do": kd, "viec_he": vh, "tom_tat": {},
            "ma_thoat": ma if ma is not None else (2 if kd else (1 if vh else 0))}


def _mea(tmp_path: Path, *, tuan=None, song=None, ra=None, ma=None, toi_da=None) -> Path:
    """Thư mục repo y khoa giả. `song` = JSON của `lop-he` (None ⇒ không có công cụ governor); `ra`/`ma` ghi đè đầu ra."""
    goc = tmp_path / "mea"
    (goc / "state" / "governor").mkdir(parents=True)
    if tuan is not None:
        (goc / "state" / "governor" / "luot-gan-nhat.json").write_text(json.dumps(tuan, ensure_ascii=False),
                                                                        encoding="utf-8")
    if song is not None or ra is not None:
        (goc / "tools").mkdir()
        (goc / "tools" / "governor_nghien_cuu.py").write_text(GIA, encoding="utf-8")
        cau = {"ra": ra if ra is not None else json.dumps(song, ensure_ascii=False),
               "ma": ma if ma is not None else (song or {}).get("ma_thoat", 0)}
        (goc / "tools" / "cau_hinh.json").write_text(json.dumps(cau, ensure_ascii=False), encoding="utf-8")
    if toi_da is not None:
        (goc / "config").mkdir()
        (goc / "config" / "research_governor.json").write_text(
            json.dumps({"nhip": {"luot_tuan": {"toi_da_ngay": toi_da}}}), encoding="utf-8")
    return goc


def _tuan(**kw):
    kq = {"schema": "ebm.governor_luot/1", "luc": LUC_TUAN, "de_tai": [],
          "khong_do_chung": [{"nguon": "kiem_chung_he_thong", "mo_ta": "Kiểm chứng hệ thống: 16 mục chưa đo được"},
                             {"nguon": "list_studies", "mo_ta": "list_studies hỏng"}],
          "viec_he_chung": [{"nguon": "lop_quy_chuan", "mo_ta": "Lớp quy chuẩn: 1 mục cần sửa (Q5)", "lenh": "x q5"},
                            {"nguon": "gate_contract", "mo_ta": "thêm đề tài vào danh sách", "lenh": "x gc"}]}
    kq.update(kw)
    return kq


KD_SONG = {"nguon": "kiem_chung_he_thong", "mo_ta": "Kiểm chứng hệ thống: 4 mục chưa đo được (R-02, R-07, R-13, R-17)",
           "lenh": "python3 tools/kiem_chung_he_thong.py chay --ghi"}
VH_SONG = {"nguon": "giam_sat_agent", "mo_ta": "Giám sát agent: 1 mục cần sửa (GS-03)", "lenh": "x gs"}


# ───────────────────────────── đo sống thay ảnh chụp tuần ─────────────────────────────
def test_so_song_thay_muc_ba_lop_cua_luot_tuan(tmp_path, tdx):
    goc = _mea(tmp_path, tuan=_tuan(), song=_song([KD_SONG]))
    viec = tdx.giac_quan_governor_nghien_cuu(goc, bay_gio=BAY_GIO)
    assert "Research Governor (đo sống 08:38 UTC): Kiểm chứng hệ thống: 4 mục chưa đo được (R-02, R-07, R-13, R-17)" \
        in tdx._CHUA_DO
    assert not any("16 mục" in x for x in tdx._CHUA_DO), "số của ảnh chụp tuần không được trình khi đã đo sống"
    assert "Research Governor: list_studies hỏng" in tdx._CHUA_DO  # mục không thuộc ba lớp: giữ như cũ
    # Việc hệ ba lớp của lượt tuần (Q5) bị thay; việc hệ khác của lượt tuần giữ nguyên.
    assert [v[2] for v in viec] == ["Research Governor: thêm đề tài vào danh sách"]
    assert tdx._GIAC_QUAN_CHET == []
    assert json.loads((goc / "tools" / "da_goi.json").read_text(encoding="utf-8")) == ["lop-he", "--json"]


def test_viec_he_song_la_dong_robot_kem_lenh_cua_muc(tmp_path, tdx):
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, tuan=_tuan(), song=_song(viec_he=[VH_SONG])),
                                             bay_gio=BAY_GIO)
    assert viec[0] == (2, "🤖", "Research Governor (đo sống 08:38 UTC): Giám sát agent: 1 mục cần sửa (GS-03)", "x gs")
    assert not any("Q5" in v[2] for v in viec)


def test_song_sach_thi_khong_con_dong_ba_lop_nao(tmp_path, tdx):
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, tuan=_tuan(), song=_song()), bay_gio=BAY_GIO)
    assert not any("Kiểm chứng" in x or "quy chuẩn" in x for x in tdx._CHUA_DO + [v[2] for v in viec])
    assert tdx._GIAC_QUAN_CHET == []


# ───────────────────────────── không đo sống được ⇒ ảnh chụp tuần CÓ NHÃN ─────────────────────────────
@pytest.mark.parametrize("ra,ma,ly", [
    ("", 3, "đầu ra không đọc được"),  # repo y khoa chưa có lệnh lop-he: argparse ⇒ mã 3, không JSON
    ("Traceback …", 1, "đầu ra không đọc được"),
    (json.dumps({"schema": "ebm.governor_lop_he/9", "khong_do": [], "viec_he": [], "ma_thoat": 0}), 0,
     "đầu ra không đọc được"),
    (json.dumps(_song([KD_SONG], ma=0)), 0, "tự mâu thuẫn"),  # JSON nói sạch mà vẫn có mục chưa đo
    (json.dumps(_song([KD_SONG])), 0, "tự mâu thuẫn"),  # mã tiến trình lệch ma_thoat của JSON
])
def test_khong_tin_duoc_ket_qua_song_thi_giac_quan_chet_va_dan_nhan_anh_chup(tmp_path, tdx, ra, ma, ly):
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, tuan=_tuan(), ra=ra, ma=ma), bay_gio=BAY_GIO)
    assert len(tdx._GIAC_QUAN_CHET) == 1 and "ba lớp hệ thống đo sống" in tdx._GIAC_QUAN_CHET[0]
    assert ly in tdx._GIAC_QUAN_CHET[0]
    nhan = " (ảnh chụp lượt tuần 2026-12-06T11:40+00:00 — chưa đo sống được)"
    assert f"Research Governor: Kiểm chứng hệ thống: 16 mục chưa đo được{nhan}" in tdx._CHUA_DO
    assert "Research Governor: list_studies hỏng" in tdx._CHUA_DO  # mục khác: không dán nhãn
    assert (2, "🤖", f"Research Governor: Lớp quy chuẩn: 1 mục cần sửa (Q5){nhan}", "x q5") in viec
    assert not any("đo sống 08" in x for x in tdx._CHUA_DO)


def test_vang_cong_cu_governor_thi_lang_va_dan_nhan_anh_chup(tmp_path, tdx):
    tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, tuan=_tuan()), bay_gio=BAY_GIO)
    assert tdx._GIAC_QUAN_CHET == []  # bố cục thử nghiệm không có repo y khoa — không phải giác quan chết
    assert any(x.endswith("— chưa đo sống được)") and "16 mục" in x for x in tdx._CHUA_DO)


# ───────────────────────────── độc lập với lượt tuần ─────────────────────────────
def test_luot_tuan_vang_van_bao_so_song(tmp_path, tdx):
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, song=_song([KD_SONG], [VH_SONG])), bay_gio=BAY_GIO)
    assert [v[2] for v in viec] == ["Research Governor (đo sống 08:38 UTC): Giám sát agent: 1 mục cần sửa (GS-03)"]
    assert any("4 mục chưa đo được" in x for x in tdx._CHUA_DO)
    assert len(tdx._GIAC_QUAN_CHET) == 1 and "chưa có lượt governor" in tdx._GIAC_QUAN_CHET[0]


def test_luot_tuan_cu_van_bao_so_song(tmp_path, tdx):
    tuan = _tuan(luc="2026-11-20T00:00:00+00:00")
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, tuan=tuan, song=_song(viec_he=[VH_SONG]), toi_da=8),
                                             bay_gio=BAY_GIO)
    assert [v[2] for v in viec] == ["Research Governor (đo sống 08:38 UTC): Giám sát agent: 1 mục cần sửa (GS-03)"]
    assert any("chưa đo được tuần này" in x for x in tdx._CHUA_DO)


# ───────────────────────────── hợp đồng hai repo ─────────────────────────────
def test_tap_nguon_ba_lop_khop_trang_obsidian(tdx):
    vc = _nap("_vc_lop_he_song", "obsidian_viec_cho.py")
    assert vc.NGUON_LOP_HE_GOVERNOR == tdx.NGUON_LOP_HE_GOVERNOR


def test_hop_dong_voi_governor_repo_y_khoa_khi_co(tdx):
    tep = tdx._GOC_MEA / "tools" / "governor_nghien_cuu.py"
    if not tep.is_file():
        pytest.skip("không có repo y khoa cạnh repo gốc (CI repo gốc)")
    cay = ast.parse(tep.read_text(encoding="utf-8"))
    gan = {t.id: n.value for n in cay.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    if "SCHEMA_LOP_HE" not in gan:
        pytest.skip("repo y khoa trên máy này chưa có lệnh lop-he (PR y khoa chưa gộp/chưa kéo)")
    assert ast.literal_eval(gan["SCHEMA_LOP_HE"]) == tdx.SCHEMA_LOP_HE_GOVERNOR
    lop = ast.literal_eval(gan["_LOP_HE"])
    assert {t[0][:-3] for t in lop} == set(tdx.NGUON_LOP_HE_GOVERNOR)


# ───────────────────────────── trang Obsidian «Việc đang chờ» ─────────────────────────────
def _trang_obsidian(hv_doc_duoc: bool) -> tuple[str, dict]:
    vc = _nap("_vc_lop_he_song_trang", "obsidian_viec_cho.py")
    hv = vc.Nguon("state/hom-viec.json", {"sinh_luc": "2026-12-07T09:00:00", "viec": [], "chet": [],
                                          "chua_do": ["Research Governor (đo sống 08:38 UTC): Kiểm chứng hệ thống: 4 mục"]}
                  if hv_doc_duoc else None, None if hv_doc_duoc else "tệp vắng")
    gv = vc.Nguon("x.json", _tuan(), None)
    return "\n".join(vc.dung_trang(hv, gv, thu_muc_chi_muc="01 Chỉ mục")), vc.dem(hv, gv)


def test_obsidian_khong_lap_muc_ba_lop_cua_luot_tuan_khi_hom_viec_doc_duoc():
    t, d = _trang_obsidian(True)
    assert "16 mục chưa đo được" not in t and "Q5" not in t
    assert "list_studies hỏng" in t and "thêm đề tài vào danh sách" in t
    assert d["so_khong_do"] == 2  # 1 mục của hòm việc + list_studies — không đếm đôi lớp kiểm chứng


def test_obsidian_dung_luot_tuan_khi_hom_viec_khong_doc_duoc():
    t, d = _trang_obsidian(False)
    assert "16 mục chưa đo được" in t and "Q5" in t
    assert d["so_khong_do"] == 2  # hai mục khong_do_chung của lượt tuần
