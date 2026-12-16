"""Cảm biến lịch nền: tác vụ ĐÃ KHAI mà CHƯA TẠO trên máy chạy lịch · lời của lượt không trọn ĐÃ BÙ (16/12/2026).

Hai lỗi đo được 16/12/2026 trên máy thật:
  (1) `ebm-governor-tu-thi-cong` (YC-12, bác sĩ duyệt 12/12, kỳ đầu 13/12) chưa từng được tạo trong app. Cảm biến in
      «⚪ máy này không có bản chạy … Cloud/bản sao trần/máy không chạy lịch» trên chính máy đang chạy 7 tác vụ lịch ⇒ vòng
      tự thi công của Governor «không chạy» mà không ai được báo. Nay: tác vụ ANH EM đã khai trong cùng sổ có bản chạy/mục
      sổ app ⇒ kỳ từ mốc là 🔴 «thieu_tac_vu» (việc 👤 TQ-09 ở hòm việc, không phải 🛎 «Run now»).
  (2) Kỳ 13/12 của Governor tuần KHÔNG TRỌN (mã 2) rồi được BÙ bằng lượt TRỌN 16/12 06:43 (mã 1) — thông điệp 🟠 chỉ nói «có
      lượt TRỄ», người đọc tưởng còn phải bù. Mức GIỮ 🟠 có chủ ý (test 14/11 `…van_cam_va_noi_ca_hai`: lượt bù có thể là chạy
      tay); nay lời nói rõ lượt bù đã trọn, KHÔNG cần «Run now» lại, mức tự hết khi kỳ kế trọn đúng hẹn.
Kiểm HÀNH VI của `kiem_lich_nen.kiem()` + `tu_de_xuat_viec.phan_loai_lich_nen()` trên log/bản chạy/sổ app giả. Ngoại tuyến.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]


def _nap(ten: str, bi_danh: str):
    sp = importlib.util.spec_from_file_location(bi_danh, GOC / "tools" / ten)
    mod = importlib.util.module_from_spec(sp)
    sys.modules[bi_danh] = mod
    sp.loader.exec_module(mod)
    return mod


K = _nap("kiem_lich_nen.py", "kln_ctdb")
TDX = _nap("tu_de_xuat_viec.py", "tdx_ctdb")

# Hai tác vụ tuần như sổ thật: lượt tuần 18:30 CN (anh em) và vòng tự thi công 20:30 CN (mốc dấu vết 13/12).
SO = {"cua_so_ngay": 21, "tac_vu": [
    {"id": "luot-tuan", "cron": "30 18 * * 0", "tu_ngay": "2026-12-06", "grace_gio": 30,
     "dau_vet": {"loai": "log-ket-thuc", "path": "state/luot.log", "tu_ngay": "2026-12-06"}},
    {"id": "tu-thi-cong", "cron": "30 20 * * 0", "tu_ngay": "2026-12-13", "grace_gio": 30,
     "dau_vet": {"loai": "log-ket-thuc", "path": "state/ttc.log", "tu_ngay": "2026-12-13"}},
]}
BAY_GIO = dt.datetime(2026, 12, 16, 9, 0)
LOG_TUAN_TRON = ("===== 2026-12-06 18:40:43 : BẮT ĐẦU luot-tuan\n===== 2026-12-06 18:44:57 : KẾT THÚC luot-tuan (mã 1)\n"
                 "===== 2026-12-13 18:40:57 : BẮT ĐẦU luot-tuan\n===== 2026-12-13 18:44:00 : KẾT THÚC luot-tuan (mã 1)\n")


def _ghi(p: Path, nd: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(nd, encoding="utf-8", newline="\n")


def _ban_chay(tmp_path: Path, *ma: str) -> Path:
    bc = tmp_path / "scheduled-tasks"
    bc.mkdir(exist_ok=True)
    for m in ma:
        (bc / m).mkdir()
    return bc


def _theo_id(kq: dict, ma: str) -> list[tuple[str, str, int]]:
    return [(p["ky"], p["muc"], p["uu"]) for p in kq["phat_hien"] if p["id"] == ma]


# ── (1) tác vụ đã khai mà chưa tạo trên máy chạy lịch ─────────────────────────────────────────────────────────────────


def test_anh_em_co_ban_chay_tac_vu_vang_la_thieu_tac_vu_do(tmp_path):
    _ghi(tmp_path / "state" / "luot.log", LOG_TUAN_TRON)
    kq = K.kiem(BAY_GIO, SO, tmp_path, _ban_chay(tmp_path, "luot-tuan"), {})
    assert _theo_id(kq, "tu-thi-cong") == [("2026-12-13 20:30", "thieu_tac_vu", 0)]
    td = [p for p in kq["phat_hien"] if p["id"] == "tu-thi-cong"][0]["thong_diep"]
    assert "CHƯA được tạo trong app" in td and "luot-tuan" in td and "TQ-09" in td
    assert "sync/scheduled-tasks/tu-thi-cong/SKILL.md" in td
    assert not any("tu-thi-cong" in x for x in kq["khong_do_duoc"]), "không được còn ⚪ «máy không chạy lịch»"
    assert _theo_id(kq, "luot-tuan") == [] and kq["ok"] == 1


def test_anh_em_trong_so_app_cung_tinh_may_chay_lich(tmp_path):
    """Bản chạy của anh em vắng (vd đã dọn) nhưng sổ app còn mục của nó ⇒ vẫn là máy chạy lịch."""
    _ghi(tmp_path / "state" / "luot.log", LOG_TUAN_TRON)
    kq = K.kiem(BAY_GIO, SO, tmp_path, _ban_chay(tmp_path), {"luot-tuan": {str(tmp_path)}})
    assert _theo_id(kq, "tu-thi-cong") == [("2026-12-13 20:30", "thieu_tac_vu", 0)]


@pytest.mark.parametrize("ngoai_so", [(), ("tac-vu-khac",)])
def test_khong_co_anh_em_da_khai_van_khong_do(tmp_path, ngoai_so):
    """Cloud/bản sao trần (không bản chạy nào) hay máy chỉ chạy tác vụ NGOÀI sổ ⇒ vẫn ⚪ như thiết kế 14/11."""
    kq = K.kiem(BAY_GIO, SO, tmp_path, _ban_chay(tmp_path, *ngoai_so), {"tac-vu-khac": {"/x"}})
    assert kq["phat_hien"] == []
    assert any(x.startswith("tu-thi-cong: máy này không có bản chạy") for x in kq["khong_do_duoc"])


def test_thieu_tac_vu_ky_cu_hon_la_vang(tmp_path):
    _ghi(tmp_path / "state" / "luot.log", LOG_TUAN_TRON)
    kq = K.kiem(dt.datetime(2026, 12, 23, 9, 0), SO, tmp_path, _ban_chay(tmp_path, "luot-tuan"), {})
    assert _theo_id(kq, "tu-thi-cong") == [("2026-12-13 20:30", "thieu_tac_vu", 2),
                                          ("2026-12-20 20:30", "thieu_tac_vu", 0)]


def test_ban_chay_co_ma_chua_log_van_la_ky_lo_cu(tmp_path):
    """Có bản chạy của chính tác vụ ⇒ nhánh 14/11 («lệnh ghi dấu vết đầu tiên bị cắt»), không phải «chưa tạo»."""
    kq = K.kiem(BAY_GIO, SO, tmp_path, _ban_chay(tmp_path, "luot-tuan", "tu-thi-cong"), {})
    assert _theo_id(kq, "tu-thi-cong") == [("2026-12-13 20:30", "lo", 0)]
    assert "chưa từng được tạo dù máy có bản chạy" in [p for p in kq["phat_hien"] if p["id"] == "tu-thi-cong"][0][
        "thong_diep"]


def test_hom_viec_xep_thieu_tac_vu_vao_bac_si_tq09():
    pd = [{"id": "tu-thi-cong", "ky": "2026-12-13 20:30", "muc": "thieu_tac_vu", "uu": 0, "thong_diep": "«tu-thi-cong» x"},
          {"id": "a", "ky": "2026-12-13 18:30", "muc": "lo", "uu": 0, "thong_diep": "«a» y"}]
    viec, tt = TDX.phan_loai_lich_nen(pd)
    assert [(v[1], v[2]) for v in viec] == [("👤", "«tu-thi-cong» x (TQ-09)"), ("🛎", "«a» y")]
    assert "sync/scheduled-tasks/tu-thi-cong/SKILL.md" in viec[0][3] and "Run now" in viec[1][3]
    assert tt == []


# ── (2) lượt không trọn đã bù: GIỮ 🟠, lời nói rõ ─────────────────────────────────────────────────────────────────────

LOG_13_12 = ("===== 2026-12-06 18:40:43 : BẮT ĐẦU luot-tuan\n===== 2026-12-06 18:44:57 : KẾT THÚC luot-tuan (mã 1)\n"
             "===== 2026-12-13 18:40:57 : BẮT ĐẦU luot-tuan\n===== 2026-12-13 18:41:18 : KẾT THÚC luot-tuan (mã 2)\n")


def _chi_luot_tuan():
    return {"cua_so_ngay": 21, "tac_vu": [SO["tac_vu"][0]]}


@pytest.mark.parametrize("ma_bu", ["1", "0"])
def test_khong_tron_da_bu_van_cam_nhung_noi_ro_khong_can_chay_lai(tmp_path, ma_bu):
    """Đúng ca thật: 13/12 18:41 mã 2, bù 16/12 06:43 bằng lượt trọn ⇒ vẫn 🟠, lời nói đã bù và tự hết khi nào."""
    _ghi(tmp_path / "state" / "luot.log", LOG_13_12 + "===== 2026-12-16 06:40:07 : BẮT ĐẦU luot-tuan\n"
         f"===== 2026-12-16 06:43:40 : KẾT THÚC luot-tuan (mã {ma_bu})\n")
    kq = K.kiem(dt.datetime(2026, 12, 16, 17, 0), _chi_luot_tuan(), tmp_path, _ban_chay(tmp_path, "luot-tuan"), {})
    assert _theo_id(kq, "luot-tuan") == [("2026-12-13 18:30", "khong_tron", 1)]
    td = kq["phat_hien"][0]["thong_diep"]
    assert "có lượt TRỄ 16/12 06:43" in td
    assert f"lượt bù 16/12 06:43 đã TRỌN (mã {ma_bu})" in td and "KHÔNG cần «Run now» lại" in td
    assert "ĐÚNG HẸN" in td


def test_luot_sau_han_khong_tron_khong_noi_da_bu(tmp_path):
    _ghi(tmp_path / "state" / "luot.log", LOG_13_12 + "===== 2026-12-16 06:43:40 : KẾT THÚC luot-tuan (mã 2)\n")
    kq = K.kiem(dt.datetime(2026, 12, 16, 17, 0), _chi_luot_tuan(), tmp_path, _ban_chay(tmp_path, "luot-tuan"), {})
    assert _theo_id(kq, "luot-tuan") == [("2026-12-13 18:30", "khong_tron", 1)]
    td = kq["phat_hien"][0]["thong_diep"]
    assert "có lượt TRỄ 16/12 06:43" in td and "đã TRỌN" not in td and "KHÔNG cần" not in td


def test_luot_tron_sau_ky_ke_khong_tinh_la_bu(tmp_path):
    """Lượt trọn rơi vào cửa sổ kỳ KẾ là lượt của kỳ kế (xoá 🟠 theo đúng thiết kế), không phải bù của kỳ 13/12."""
    _ghi(tmp_path / "state" / "luot.log", LOG_13_12 + "===== 2026-12-20 18:44:00 : KẾT THÚC luot-tuan (mã 1)\n")
    kq = K.kiem(dt.datetime(2026, 12, 22, 9, 0), _chi_luot_tuan(), tmp_path, _ban_chay(tmp_path, "luot-tuan"), {})
    assert _theo_id(kq, "luot-tuan") == [("2026-12-13 18:30", "khong_tron", 2)]
    assert "đã TRỌN" not in kq["phat_hien"][0]["thong_diep"]
