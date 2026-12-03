"""Giác quan hòm việc «kiểm máy Claude API» (18/11/2026): báo cáo cũ · hỏng · chưa duyệt ⇒ việc cho bác sĩ.

Giác quan nạp `medical-ebm-automation/tools/duyet_kiem_may_api.py`; ở đây thay bằng một mô-đun giả trong thư mục tạm để
kiểm đúng phần ánh xạ (repo gốc chạy CI không kèm repo y khoa). Không gọi API, không đọc dữ liệu thật.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


@pytest.fixture
def tdx():
    sp = importlib.util.spec_from_file_location("_tdx_kmapi", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_kmapi"] = m
    sp.loader.exec_module(m)
    return m


def _mea(tmp_path: Path, than: str) -> Path:
    goc = tmp_path / "mea"
    (goc / "tools").mkdir(parents=True)
    (goc / "tools" / "duyet_kiem_may_api.py").write_text(than, encoding="utf-8", newline="\n")
    return goc


def _bc(**kw):
    b = {"loai": "A12", "ten": "kiểm nội dung trích dẫn A12", "cu": False, "ly_do": "mã băm khớp",
         "can_duyet": 9, "chua_duyet": 0}
    b.update(kw)
    return b


def _tool(tt) -> str:
    return f"def tinh_trang_tat_ca(goc):\n    return {tt!r}\n"


def test_bao_cao_cu_la_viec_uu_tien_2_lenh_chay_kho(tmp_path, tdx, monkeypatch):
    # 22/11/2026 — bác sĩ: «gọi Claude API khi tôi duyệt» ⇒ chạy lại báo cáo cũ (tốn API) là việc CHỜ DUYỆT 👤; lệnh in
    # ra là api_khi_can --chay kèm --duyet, không --goi-api trực tiếp.
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can", lambda: None)
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [_bc(cu=True, ly_do="đề cương đổi", chua_duyet=9)]}]
    viec = tdx.giac_quan_kiem_may_api(_mea(tmp_path, _tool(tt)))
    assert len(viec) == 1
    uu, nhan, mo_ta, lenh = viec[0]
    assert (uu, nhan) == (2, "👤") and "CŨ" in mo_ta and "btm" in mo_ta and "CHỜ BÁC SĨ DUYỆT" in mo_ta
    assert "api_khi_can.py --chay --chi de_cuong --duyet" in lenh and "--goi-api" not in lenh


def test_bao_cao_cu_va_chinh_sach_tu_chay_thi_may_tu_chay(tmp_path, tdx, monkeypatch):
    """18/11: bác sĩ cho TỰ CHẠY «Kiểm đề cương khi đổi» ⇒ 🛎 trỏ cơ chế API khi cần (chạy THẬT, không chạy khô)."""
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can",
                        lambda: {"tu_chay": {"chu_de": True, "de_cuong": True, "cafes": True}})
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [_bc(cu=True, ly_do="đề cương đổi", chua_duyet=9)]}]
    (uu, nhan, mo_ta, lenh), = tdx.giac_quan_kiem_may_api(_mea(tmp_path, _tool(tt)))
    assert (uu, nhan) == (3, "🛎") and "TỰ CHẠY LẠI" in mo_ta and "btm" in mo_ta
    assert lenh == "python3 tools/api_khi_can.py --chay --chi de_cuong"


def test_khong_khang_dinh_duoc_cu_thi_khong_tu_chay(tmp_path, tdx, monkeypatch):
    """«Không khẳng định được» (cu=None) KHÔNG được coi là cũ để tự chi tiền."""
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can",
                        lambda: {"tu_chay": {"chu_de": True, "de_cuong": True, "cafes": True}})
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [_bc(cu=None, ly_do="chưa có mã băm", chua_duyet=0)]}]
    assert all(v[1] != "🛎" for v in tdx.giac_quan_kiem_may_api(_mea(tmp_path, _tool(tt))))


def test_chua_duyet_la_uu_tien_3_kem_lenh_phieu(tmp_path, tdx):
    tt = [{"study": "btm", "do_duoc": True,
           "bao_cao": [_bc(loai="PHAN_BIEN", ten="phản biện máy đề cương", can_duyet=24, chua_duyet=24)]}]
    (uu, nhan, mo_ta, lenh), = tdx.giac_quan_kiem_may_api(_mea(tmp_path, _tool(tt)))
    assert (uu, nhan) == (3, "🛎") and "24/24" in mo_ta and "duyet_kiem_may_api.py phieu --study btm" in lenh
    assert "chưa được hệ phân xử" in mo_ta and "bác sĩ không phải duyệt" in mo_ta and "phan-xu" in lenh


def test_khong_viec_kiem_may_nao_la_cua_bac_si(tmp_path, tdx, monkeypatch):
    """21/11/2026 — bác sĩ: «không phải tìm và bắt tôi phải đi tìm lại chứng cứ và duyệt lại» ⇒ phân xử phát hiện và báo
    cáo hỏng KHÔNG là việc 👤. 22/11/2026 — «gọi Claude API khi tôi duyệt» ⇒ chỉ đúng MỘT loại 👤: duyệt chi tiền API."""
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can", lambda: None)
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [
        _bc(cu=True, ly_do="đề cương đổi", chua_duyet=9),
        _bc(loai="PHAN_BIEN", ten="phản biện máy đề cương", can_duyet=3, chua_duyet=3),
        {"loai": "G0", "hong": True, "tep_bao_cao": "G0_X.json"}]}]
    viec = tdx.giac_quan_kiem_may_api(_mea(tmp_path, _tool(tt)))
    nguoi = [v for v in viec if v[1] == "👤"]
    assert len(viec) == 3 and len(nguoi) == 1 and "DUYỆT gọi" in nguoi[0][2] and "--duyet" in nguoi[0][3]


def test_bao_cao_hong_bao_ra(tmp_path, tdx):
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [{"loai": "A12", "hong": True, "tep_bao_cao": "A12_X.json"}]}]
    (uu, _, mo_ta, _), = tdx.giac_quan_kiem_may_api(_mea(tmp_path, _tool(tt)))
    assert uu == 2 and "hỏng" in mo_ta


def test_con_hieu_luc_va_da_duyet_het_thi_im(tmp_path, tdx):
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [_bc()]}]
    assert tdx.giac_quan_kiem_may_api(_mea(tmp_path, _tool(tt))) == []


def test_chua_khang_dinh_duoc_thi_khong_bao_cu(tmp_path, tdx):
    """`cu=None` (báo cáo cũ chưa có mã băm, tệp không sửa sau đó) ⇒ không báo đỏ giả là CŨ; còn mục chưa duyệt vẫn nhắc."""
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [_bc(cu=None, chua_duyet=2)]}]
    (uu, _, mo_ta, _), = tdx.giac_quan_kiem_may_api(_mea(tmp_path, _tool(tt)))
    assert uu == 3 and "CŨ" not in mo_ta


def test_cong_cu_vang_hay_loi_la_giac_quan_chet(tmp_path, tdx):
    tdx._GIAC_QUAN_CHET.clear()
    assert tdx.giac_quan_kiem_may_api(tmp_path / "khong-co") == []
    assert tdx.giac_quan_kiem_may_api(_mea(tmp_path, "def tinh_trang_tat_ca(goc):\n    raise OSError('x')\n")) == []
    assert len(tdx._GIAC_QUAN_CHET) == 2 and all("kiểm máy Claude API" in x for x in tdx._GIAC_QUAN_CHET)


def test_giac_quan_duoc_noi_vao_hom_viec():
    """Giác quan không ai gọi thì với hòm việc nó không tồn tại (luật §6.4)."""
    than = (HERE / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    assert any(d.strip().startswith("de_xuat += giac_quan_kiem_may_api()") for d in than.splitlines())


# ─────────────────────────────────────────────────────────── 03/12/2026 — đề tài còn CAPA mở ⇒ ⏳, không trình chi API
def _capa(goc: Path, study: str, ma: str, trang_thai: str | None, *, hong: bool = False) -> None:
    import json  # noqa: PLC0415

    d = goc / "exports" / study / "qms" / "CAPA"
    d.mkdir(parents=True, exist_ok=True)
    than = "{không phải json" if hong else json.dumps({"ma": ma, "trang_thai": trang_thai}, ensure_ascii=False)
    (d / f"{ma}.json").write_text(than, encoding="utf-8", newline="\n")


_HAI_CU = [_bc(cu=True, ly_do="đề cương đổi", chua_duyet=9),
           _bc(loai="PHAN_BIEN", ten="phản biện máy đề cương", cu=True, ly_do="đề cương đổi", chua_duyet=3)]


def test_capa_mo_thi_bao_cao_cu_gop_mot_dong_cho_toi_luot(tmp_path, tdx, monkeypatch):
    """Sự cố 03/12: hòm việc trình 6 dòng 👤 «duyệt chi API chạy lại» trên đề cương đang sửa theo CAPA — chi xong thì báo
    cáo cũ ngay. CAPA mở ⇒ MỘT dòng ⏳ (🤖) cho cả đề tài, nêu mã CAPA; không còn dòng 👤 nào."""
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can", lambda: None)
    goc = _mea(tmp_path, _tool([{"study": "btm", "do_duoc": True, "bao_cao": list(_HAI_CU)}]))
    _capa(goc, "btm", "CAPA-20261202-01", "DONG")
    _capa(goc, "btm", "CAPA-20261203-01", "DANG_KHAC_PHUC")
    viec = tdx.giac_quan_kiem_may_api(goc)
    assert len(viec) == 1
    uu, nhan, mo_ta, lenh = viec[0]
    assert (uu, nhan) == (3, "🤖") and "⏳" in mo_ta and "2 báo cáo đã CŨ" in mo_ta
    assert "CAPA-20261203-01" in mo_ta and "CAPA-20261202-01" not in mo_ta
    assert "kiểm nội dung trích dẫn A12" in mo_ta and "phản biện máy đề cương" in mo_ta
    assert "--duyet" not in lenh and "capa.py ds --study btm --mo" in lenh


@pytest.mark.parametrize("trang_thai", ["DONG", "HUY"])
def test_capa_da_dong_hay_huy_thi_trinh_bac_si_nhu_cu(tmp_path, tdx, monkeypatch, trang_thai):
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can", lambda: None)
    goc = _mea(tmp_path, _tool([{"study": "btm", "do_duoc": True, "bao_cao": list(_HAI_CU)}]))
    _capa(goc, "btm", "CAPA-20261203-01", trang_thai)
    viec = tdx.giac_quan_kiem_may_api(goc)
    assert [v[1] for v in viec] == ["👤", "👤"] and all("--duyet" in v[3] for v in viec)


def test_khong_doc_duoc_phieu_capa_thi_giu_viec_bac_si(tmp_path, tdx, monkeypatch):
    """Phiếu hỏng ⇒ «không đo được»: không được coi là «có CAPA mở» để giấu việc của bác sĩ."""
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can", lambda: None)
    goc = _mea(tmp_path, _tool([{"study": "btm", "do_duoc": True, "bao_cao": list(_HAI_CU)}]))
    _capa(goc, "btm", "CAPA-20261203-01", "DANG_KHAC_PHUC")
    _capa(goc, "btm", "CAPA-20261204-01", None, hong=True)
    assert [v[1] for v in tdx.giac_quan_kiem_may_api(goc)] == ["👤", "👤"]


def test_capa_mo_chi_anh_huong_dung_de_tai_do(tmp_path, tdx, monkeypatch):
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can", lambda: None)
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [_bc(cu=True, ly_do="đề cương đổi")]},
          {"study": "c1a", "do_duoc": True, "bao_cao": [_bc(cu=True, ly_do="đề cương đổi")]}]
    goc = _mea(tmp_path, _tool(tt))
    _capa(goc, "btm", "CAPA-20261203-01", "MO")
    viec = tdx.giac_quan_kiem_may_api(goc)
    assert {(v[1], "btm" in v[2]) for v in viec} == {("🤖", True), ("👤", False)}


def test_capa_mo_khong_giau_bao_cao_hong_va_muc_chua_phan_xu(tmp_path, tdx, monkeypatch):
    """Chỉ báo cáo CŨ chờ tới lượt; báo cáo hỏng (lỗi của hệ) và mục chưa phân xử của báo cáo còn hiệu lực vẫn hiện."""
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can", lambda: None)
    tt = [{"study": "btm", "do_duoc": True, "bao_cao": [
        _bc(cu=True, ly_do="đề cương đổi"),
        _bc(loai="G0", ten="kiểm tổng quan tài liệu G0-T3/T4", cu=None, chua_duyet=2, can_duyet=5),
        {"loai": "PHAN_BIEN", "hong": True, "tep_bao_cao": "PB_X.json"}]}]
    goc = _mea(tmp_path, _tool(tt))
    _capa(goc, "btm", "CAPA-20261203-01", "CHO_DANH_GIA_HIEU_LUC")
    viec = tdx.giac_quan_kiem_may_api(goc)
    assert sorted(v[1] for v in viec) == ["🛎", "🛎", "🤖"]
    assert any("hỏng" in v[2] for v in viec) and any("2/5" in v[2] for v in viec)
    assert all(v[1] != "👤" for v in viec)


def test_chinh_sach_tu_chay_khong_doi_khi_capa_mo(tmp_path, tdx, monkeypatch):
    """Nhánh TỰ CHẠY (bác sĩ đã duyệt chính sách) giữ nguyên — giác quan này không tự đổi chính sách chi tiền."""
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can",
                        lambda: {"tu_chay": {"chu_de": True, "de_cuong": True, "cafes": True}})
    goc = _mea(tmp_path, _tool([{"study": "btm", "do_duoc": True, "bao_cao": [_bc(cu=True, ly_do="đề cương đổi")]}]))
    _capa(goc, "btm", "CAPA-20261203-01", "MO")
    (uu, nhan, _m, lenh), = tdx.giac_quan_kiem_may_api(goc)
    assert (uu, nhan) == (3, "🛎") and lenh == "python3 tools/api_khi_can.py --chay --chi de_cuong"


@pytest.mark.parametrize("ma", ["", "../x", "a/b", ".an"])
def test_capa_dang_mo_ten_de_tai_la_thi_khong_do_duoc(tmp_path, tdx, ma):
    assert tdx._capa_dang_mo(tmp_path, ma) is None


def test_capa_dang_mo_khong_co_thu_muc_la_rong(tmp_path, tdx):
    assert tdx._capa_dang_mo(tmp_path, "btm") == []


@pytest.mark.parametrize("than", ['{"ma": "CAPA-X"}', '{"ma": "CAPA-X", "trang_thai": ""}', '["MO"]'])
def test_phieu_capa_thieu_trang_thai_la_khong_do_duoc(tmp_path, tdx, than):
    d = tmp_path / "exports" / "btm" / "qms" / "CAPA"
    d.mkdir(parents=True)
    (d / "CAPA-X.json").write_text(than, encoding="utf-8", newline="\n")
    assert tdx._capa_dang_mo(tmp_path, "btm") is None
