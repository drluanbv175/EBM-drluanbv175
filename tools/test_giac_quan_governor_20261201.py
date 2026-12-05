"""Giác quan hòm việc «Research Governor lượt tuần» (01/12/2026).

Bác sĩ (nguyên văn): «Hãy hoàn thiện dieu-phoi-nghien-cuu như một "Research Governor Agent" làm trung tâm điều phối toàn bộ
10 cổng.Agent này sẽ thay tôi chịu trách nhiều điều phối cả hệ thống nghiên cứu.» Giác quan chỉ ĐỌC tệp lượt mà tác vụ lịch
`ebm-governor-nghien-cuu-tuan` lưu; ở đây dựng tệp giả trong thư mục tạm (repo gốc chạy CI không kèm repo y khoa). Không đọc
dữ liệu đề tài thật.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
BAY_GIO = dt.datetime(2026, 12, 7, 9, 0, tzinfo=dt.timezone.utc)


@pytest.fixture
def tdx():
    sp = importlib.util.spec_from_file_location("_tdx_governor", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_governor"] = m
    sp.loader.exec_module(m)
    m._GIAC_QUAN_CHET.clear()
    m._CHUA_DO.clear()
    return m


def _luot(**kw):
    st = {"study": "c1a", "vo_khoa": [], "viec_he": [], "cho_nguoi": [], "goi_ky": [], "khong_do": [],
          "cong_chan_bao": [{"mo_ta": "cổng G2 chặn"}]}
    st.update(kw.pop("st", {}))
    kq = {"schema": "ebm.governor_luot/1", "luc": "2026-12-06T11:40:00+00:00", "de_tai": [st],
          "khong_do_chung": [], "viec_he_chung": []}
    kq.update(kw)
    return kq


def _mea(tmp_path: Path, kq=None, raw: str | None = None, toi_da: int | None = None) -> Path:
    goc = tmp_path / "mea"
    (goc / "state" / "governor").mkdir(parents=True)
    if raw is not None or kq is not None:
        (goc / "state" / "governor" / "luot-gan-nhat.json").write_text(
            raw if raw is not None else json.dumps(kq, ensure_ascii=False), encoding="utf-8")
    if toi_da is not None:
        (goc / "config").mkdir()
        (goc / "config" / "research_governor.json").write_text(
            json.dumps({"nhip": {"luot_tuan": {"toi_da_ngay": toi_da}}}), encoding="utf-8")
    return goc


def test_luot_day_du_gop_moi_de_tai_thanh_it_dong(tmp_path, tdx):
    kq = _luot(st={
        "vo_khoa": [{"mo_ta": "G1 ĐÃ KHOÁ mà hội đồng HỎNG", "lenh": "x vo"}],
        "viec_he": [{"mo_ta": "G4 ba trục chưa đạt", "lenh": "x he"}, {"mo_ta": "việc hai"}],
        "cho_nguoi": [{"mo_ta": "G2 chờ IRB", "vai": "IRB"}, {"mo_ta": "G4 chờ ký", "vai": "STATISTICIAN"}],
        "goi_ky": [{"gate": "G2", "vai": ["PI", "IRB"], "ba_truc": {"ket": "DAT"}},
                   {"gate": "G4", "vai": "STATISTICIAN", "ba_truc": {"ket": "CHUA_DAT"}}],
        "khong_do": [{"mo_ta": "hội đồng chưa đo"}]},
        khong_do_chung=[{"mo_ta": "list_studies hỏng"}], viec_he_chung=[{"mo_ta": "chụp sổ khoá", "lenh": "x chung"}])
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, kq), bay_gio=BAY_GIO)
    # 05/12/2026: vỡ khoá là việc HỆ (P-13 — thay bằng phiên bản mới qua CAPA), không phải 👤 (NTD-01).
    assert [(v[0], v[1]) for v in viec] == [(2, "🤖"), (1, "🤖"), (2, "🤖"), (3, "👤"), (2, "👤")]
    assert viec[0][2] == "Research Governor: chụp sổ khoá" and viec[0][3] == "x chung"
    assert "c1a: 🔴 VỠ KHOÁ — G1 ĐÃ KHOÁ mà hội đồng HỎNG" in viec[1][2] and viec[1][3] == "x vo"
    assert "hệ còn 2 việc — đầu tiên: G4 ba trục chưa đạt" in viec[2][2] and viec[2][3] == "x he"
    assert "2 việc chờ người có thẩm quyền (IRB, STATISTICIAN) — đầu tiên: G2 chờ IRB" in viec[3][2]
    assert viec[3][3].endswith("governor_nghien_cuu.py luot --study c1a")
    assert "gói ký G2 — PI/IRB sẵn sàng trình" in viec[4][2] and "G4" not in viec[4][2]
    assert viec[4][3].endswith("trinh-ky --study c1a --cong G2")
    # Cổng chặn không nhắc lại (giác quan cổng chặn đã báo).
    assert not any("cổng G2 chặn" in v[2] for v in viec)
    assert tdx._CHUA_DO == ["Research Governor: list_studies hỏng",
                            "Research Governor · c1a: 1 mục chưa đo được — đầu tiên: hội đồng chưa đo"]
    assert tdx._GIAC_QUAN_CHET == []


def test_luot_sach_khong_viec_khong_chet_khong_chua_do(tmp_path, tdx):
    assert tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, _luot()), bay_gio=BAY_GIO) == []
    assert tdx._GIAC_QUAN_CHET == [] and tdx._CHUA_DO == []


@pytest.mark.parametrize("raw,ly_do", [
    (None, "chưa có lượt governor nào được lưu"),
    ("{hỏng", "tệp lượt governor hỏng"),
    (json.dumps({"schema": "khac/1", "de_tai": []}), "sai khuôn"),
    (json.dumps({"schema": "ebm.governor_luot/1", "de_tai": "x"}), "sai khuôn"),
    ("[]", "sai khuôn"),
])
def test_khong_doc_duoc_luot_la_giac_quan_chet_khong_phai_xanh(tmp_path, tdx, raw, ly_do):
    goc = _mea(tmp_path, raw=raw) if raw is not None else _mea(tmp_path)
    assert tdx.giac_quan_governor_nghien_cuu(goc, bay_gio=BAY_GIO) == []
    assert len(tdx._GIAC_QUAN_CHET) == 1 and ly_do in tdx._GIAC_QUAN_CHET[0]


def test_luot_cu_qua_han_hien_chuong_la_chua_do_khong_dung_so_cu(tmp_path, tdx):
    kq = _luot(luc="2026-12-04T09:00:00+00:00", st={"vo_khoa": [{"mo_ta": "vỡ cũ"}]})
    assert tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, kq, toi_da=2), bay_gio=BAY_GIO) == []
    assert len(tdx._CHUA_DO) == 1 and "cũ 3.0 ngày (hạn 2 ngày)" in tdx._CHUA_DO[0]
    assert tdx._GIAC_QUAN_CHET == []


def test_han_mac_dinh_khi_khong_doc_duoc_hien_chuong(tmp_path, tdx):
    kq = _luot(luc="2026-12-04T09:00:00+00:00", st={"vo_khoa": [{"mo_ta": "vỡ"}]})
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, kq), bay_gio=BAY_GIO)
    assert [v[0] for v in viec] == [1] and tdx._CHUA_DO == []
    kq["luc"] = "2026-11-28T09:00:00+00:00"  # 9 ngày > mặc định 8
    tdx._CHUA_DO.clear()
    assert tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path / "b", kq), bay_gio=BAY_GIO) == []
    assert "hạn 8 ngày" in tdx._CHUA_DO[0]


def test_moc_khong_doc_duoc_la_chua_do(tmp_path, tdx):
    kq = _luot(luc="không phải ngày", st={"vo_khoa": [{"mo_ta": "vỡ"}]})
    assert tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, kq), bay_gio=BAY_GIO) == []
    assert "không đọc được mốc" in tdx._CHUA_DO[0]


def test_luong_chinh_goi_giac_quan_governor():
    nguon = (HERE / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    dong = [d for d in nguon.splitlines() if "giac_quan_governor_nghien_cuu()" in d and not d.lstrip().startswith("#")]
    assert dong and dong[0].lstrip().startswith("de_xuat += giac_quan_governor_nghien_cuu()")


def test_schema_khop_governor_khi_co_repo_y_khoa(tdx):
    gov = tdx._GOC_MEA / "tools" / "governor_nghien_cuu.py"
    if not gov.is_file():
        pytest.skip("cây này không có repo y khoa — đối chiếu ở máy có cả hai repo")
    nguon = gov.read_text(encoding="utf-8")
    assert f'SCHEMA_LUOT = "{tdx.SCHEMA_LUOT_GOVERNOR}"' in nguon


def test_goi_ky_chi_trinh_khi_chuan_khoa_dat(tmp_path, tdx):
    """Bước 2 bác sĩ duyệt 03/12/2026: chỉ khoá khi MỌI chuẩn của khâu đã đo và đều đạt ⇒ gói ký mà chuẩn khoá chưa DAT
    (governor ⑧b) ký xong cũng bị từ chối khoá ⇒ không trình. Lượt cũ chưa có trường «chuan_khoa» ⇒ cách cũ."""
    dat = {"ket": "DAT"}
    kq = _luot(st={"goi_ky": [
        {"gate": "G1", "vai": "PI", "ba_truc": dat, "chuan_khoa": {"ket": "DAT"}},
        {"gate": "G2", "vai": "PI", "ba_truc": dat, "chuan_khoa": {"ket": "CHUA_DO"}},
        {"gate": "G3", "vai": "PI", "ba_truc": dat, "chuan_khoa": {"ket": "KHONG_DO"}},
        {"gate": "G4", "vai": "PI", "ba_truc": dat, "chuan_khoa": "DAT"},
        {"gate": "G5", "vai": "PI", "ba_truc": dat}]})
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, kq), bay_gio=BAY_GIO)
    goi = [v[2] for v in viec if "gói ký" in v[2]]
    assert len(goi) == 2, goi
    assert "gói ký G1" in goi[0] and "chuẩn khoá ĐẠT" in goi[0]
    assert "gói ký G5" in goi[1] and "chuẩn khoá" not in goi[1]


def test_bien_phap_khoa_chua_hieu_luc_khong_gan_nhan_mo_lai_khau(tmp_path, tdx):
    """Bước 4 bác sĩ duyệt 03/12/2026 (governor ⑮): mục đỏ nguồn so_khoa_hieu_luc là «biện pháp khoá chưa hiệu lực» —
    báo đỏ ưu tiên 1, đủ chữ để thấy TÁI DIỄN, KHÔNG gắn nhãn «mở lại bước đã khoá» (việc là sửa biện pháp)."""
    mo_ta = ("BIỆN PHÁP KHOÁ CHƯA HIỆU LỰC — c1a G1 (CAPA-20261210-01, 2026-12-10T08:00:00Z): mở khoá do LỖI HỆ THỐNG "
             "LH-01 «khoá khi chuẩn của khâu chưa đạt hoặc chưa đo» — x · TÁI DIỄN cùng loại (đã gặp: btm "
             "CAPA-20261203-01)")
    kq = _luot(st={"vo_khoa": [{"nguon": "so_khoa_hieu_luc", "mo_ta": mo_ta, "lenh": "x hieu-luc"},
                               {"nguon": "so_khoa", "mo_ta": "G1 KHOÁ BỊ PHÁ", "lenh": "x kiem"}]})
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, kq), bay_gio=BAY_GIO)
    do = [v for v in viec if v[0] == 1]
    assert len(do) == 2
    hl = [v for v in do if "BIỆN PHÁP KHOÁ" in v[2]]
    assert len(hl) == 1 and "TÁI DIỄN" in hl[0][2] and "VỠ KHOÁ" not in hl[0][2] and hl[0][3] == "x hieu-luc"
    assert "mở lại bước đã khoá" not in hl[0][2] and "chỉ tiêu bước 4" in hl[0][2]
    vo = [v for v in do if "KHOÁ BỊ PHÁ" in v[2]]
    assert len(vo) == 1 and "🔴 VỠ KHOÁ" in vo[0][2] and "hệ thay bằng phiên bản mới qua CAPA (P-13" in vo[0][2]
    assert "quyền bác sĩ" not in vo[0][2] and all(v[1] == "🤖" for v in do)
