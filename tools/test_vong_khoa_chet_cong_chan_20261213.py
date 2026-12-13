"""Vòng khoá chết ở cổng chặn (13/12/2026) — gói TQ-03 không được khuyến nghị «chờ» khi chờ không bao giờ tự gỡ.

Đo thật 13/12: G0 của C1a bị chặn bởi hai CAPA đã xong mọi khắc phục ở G0, phần còn lại ở G1/G3/G4/G10 — các khâu chỉ
được sinh lại sau khi G0 khoá. Ở đây dựng repo y khoa giả trong thư mục tạm (script `thong-bao` giả + phiếu CAPA giả),
không đọc dữ liệu đề tài thật.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
STUDY = "de-tai-gia"


@pytest.fixture
def tdx():
    sp = importlib.util.spec_from_file_location("_tdx_vkc", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_vkc"] = m
    sp.loader.exec_module(m)
    m._GIAC_QUAN_CHET.clear()
    return m


def _capa(goc: Path, ma: str, khac_phuc: list) -> None:
    d = goc / "exports" / STUDY / "qms" / "CAPA"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{ma}.json").write_text(json.dumps({"ma": ma, "khac_phuc": khac_phuc}, ensure_ascii=False),
                                  encoding="utf-8", newline="\n")


def _mea(tmp_path: Path, ly_do: list, gate: str = "G0", da_khoa: bool = False) -> Path:
    goc = tmp_path / "mea"
    (goc / "tools").mkdir(parents=True, exist_ok=True)
    ds = [{"study": STUDY, "gate": gate, "vi_tri": "KHAU_CAN_HOAN_THIEN", "trang_thai": "CHUA_DUOC_TRINH",
           "ly_do_chan": ly_do, "da_khoa": da_khoa}]
    (goc / "tools" / "nguyen_tac_cong.py").write_text(
        f"import sys\nprint({json.dumps(ds, ensure_ascii=False)!r})\nsys.exit(3)\n", encoding="utf-8", newline="\n")
    return goc


LY_A = "CAPA CAPA-20261203-01 (chinh, DANG_KHAC_PHUC) còn mở ở G0"
LY_B = "CAPA CAPA-20261209-01 (chinh, DANG_KHAC_PHUC) còn mở ở G0"
KP_A = [{"khau": "G0", "xong": True}, {"khau": "G1", "xong": True}, {"khau": "G4", "xong": False},
        {"khau": "G10", "xong": False}]
KP_B = [{"khau": "G0", "xong": True}, {"khau": "G1", "xong": False}, {"khau": "G3", "xong": False}]


def test_ca_c1a_13_12_la_vong_khoa_chet_va_goi_khuyen_cho_qua(tmp_path, tdx):
    goc = _mea(tmp_path, [LY_A, LY_B])
    _capa(goc, "CAPA-20261203-01", KP_A)
    _capa(goc, "CAPA-20261209-01", KP_B)
    viec = tdx.giac_quan_cong_chan(goc)
    assert len(viec) == 1 and viec[0][:2] == (2, "👤")
    assert "VÒNG KHOÁ CHẾT" in viec[0][2] and "QUYỀN CỦA BÁC SĨ" in viec[0][2]
    assert "CAPA-20261203-01 còn G4, G10" in viec[0][2] and "CAPA-20261209-01 còn G1, G3" in viec[0][2]
    khai = viec[0][4]
    assert khai["tham_quyen"] == ["TQ-03"]
    assert khai["goi"]["khuyen_nghi"].startswith("ĐỀ XUẤT: CHO QUA đúng bộ lý do")
    assert "đứng vô hạn" in khai["goi"]["he_qua"]
    assert viec[0][3].endswith(f"trinh-ky --study {STUDY} --cong G0")
    assert tdx._GIAC_QUAN_CHET == []


def test_goi_ntd_mang_khuyen_nghi_cua_nguon(tmp_path, tdx):
    """Khuyến nghị đi tới gói 8 thành phần qua `ghi_de` của nguyen_tac_duyet.chuan_hoa (không bị khuôn TQ-03 ghi đè)."""
    sp = importlib.util.spec_from_file_location("_ntd_vkc", HERE / "nguyen_tac_duyet.py")
    ntd = importlib.util.module_from_spec(sp)
    sys.modules["_ntd_vkc"] = ntd
    sp.loader.exec_module(ntd)
    goc = _mea(tmp_path, [LY_A])
    _capa(goc, "CAPA-20261203-01", KP_A)
    ra, _ = ntd.chuan_hoa(tdx.giac_quan_cong_chan(goc), goc_mea=goc, chay=lambda *a, **k: None)
    dong = [d for d in ra if d[1] == "👤"]
    assert len(dong) == 1 and dong[0][4]["loai"] == "TQ-03"
    assert dong[0][4]["goi"]["khuyen_nghi"].startswith("ĐỀ XUẤT: CHO QUA")


@pytest.mark.parametrize("ly_do,kp,ghi_chu", [
    ([LY_A, "nguyên tắc NTC-G0-2 đỏ"], KP_A, "còn lý do không phải CAPA"),
    ([LY_A], [{"khau": "G0", "xong": False}, {"khau": "G4", "xong": False}], "còn khắc phục dở ở chính khâu"),
    ([LY_A], [{"khau": "G0", "xong": True}, {"khau": "G4", "xong": True}], "không còn gì ở khâu sau — chờ là đúng"),
    ([LY_A], [{"khau": "G0", "xong": True}, {"khau": "GX", "xong": False}], "khâu lạ"),
    ([LY_A], [], "phiếu không có khắc phục"),
    ([LY_A], [{"khau": "G0", "xong": "true"}, {"khau": "G4", "xong": False}], "xong phải đúng True"),
])
def test_khong_phai_vong_khoa_chet_thi_giu_goi_cho_mac_dinh(tmp_path, tdx, ly_do, kp, ghi_chu):
    goc = _mea(tmp_path, ly_do)
    _capa(goc, "CAPA-20261203-01", kp)
    viec = tdx.giac_quan_cong_chan(goc)
    assert len(viec) == 1, ghi_chu
    assert "VÒNG KHOÁ CHẾT" not in viec[0][2] and len(viec[0]) == 4, ghi_chu
    assert "bác sĩ quyết cho qua hoặc chờ" in viec[0][2], ghi_chu


def test_phieu_vang_hoac_hong_la_khong_phan_dinh(tmp_path, tdx):
    goc = _mea(tmp_path, [LY_A])
    assert tdx.vong_khoa_chet(goc, STUDY, "G0", [LY_A]) is None            # phiếu vắng
    _capa(goc, "CAPA-20261203-01", KP_A)
    (goc / "exports" / STUDY / "qms" / "CAPA" / "CAPA-20261203-01.json").write_text("{hỏng", encoding="utf-8")
    assert tdx.vong_khoa_chet(goc, STUDY, "G0", [LY_A]) is None            # phiếu hỏng


def test_ma_de_tai_la_khong_duoc_dung_lam_duong_dan(tmp_path, tdx):
    goc = _mea(tmp_path, [LY_A])
    _capa(goc, "CAPA-20261203-01", KP_A)
    ngoai = goc / "ngoai" / "qms" / "CAPA"          # phiếu hợp lệ đặt ở nơi «exports/../ngoai» trỏ tới
    ngoai.mkdir(parents=True)
    (ngoai / "CAPA-20261203-01.json").write_text(json.dumps({"khac_phuc": KP_A}), encoding="utf-8")
    assert tdx.vong_khoa_chet(goc, "../ngoai", "G0", [LY_A]) is None
    assert tdx.vong_khoa_chet(goc, STUDY, "G11", [LY_A]) is None
    assert tdx.vong_khoa_chet(goc, STUDY, "G0", [LY_A]) == ["CAPA-20261203-01 còn G4, G10"]


def test_cong_da_khoa_bi_chan_khong_gan_vong_khoa_chet(tmp_path, tdx):
    goc = _mea(tmp_path, [LY_A], da_khoa=True)
    _capa(goc, "CAPA-20261203-01", KP_A)
    viec = tdx.giac_quan_cong_chan(goc)
    assert "ĐÃ KHOÁ nhưng nay bị chặn" in viec[0][2] and "VÒNG KHOÁ CHẾT" not in viec[0][2]
