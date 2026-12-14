#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""endnote_ket_ghi.py — nhớ và canh trạng thái «phiên EndNote KẸT GHI» (14/12/2026).

Sự cố lặp lại hai lần trong hai ngày:
  • 12/12 12:22 → 13/12 10:47: mọi lệnh ghi AppleScript chạy không lỗi mà không lưu; khởi động lại EndNote thì hết
    (`audit/nhat-ky/2026-12-13-gan-endnote-phien-ket-ghi.md`).
  • 14/12 13:33 → (lúc đo 19:20): bản ghi cuối được lưu lúc 13:33:21; bước ⑧ của bộ năm lúc 19:01 nhập hụt 2/2 bài và 24 lần ghi
    Abstract «đọc lại không khớp». Suốt ~6 giờ không giác quan nào báo: `nguyen_tac_ket_noi.py kiem --chay` 312 chốt xanh,
    `endnote_suc_khoe` không cảnh báo, hòm việc im (`audit/nhat-ky/2026-12-14-endnote-ket-ghi-lan-hai-khong-giac-quan.md`).

Nguyên nhân phía hệ: phát hiện CHỈ tồn tại trong lượt đang ghi (đọc lại sau ghi) rồi mất theo tiến trình — trái KN-06 («im
lặng hỏng phải có giác quan») và KN-04 («chỉ ghi khi đã đo được trạng thái đích»). Mô-đun này giữ kết quả phát hiện qua các
lượt:

  1. `ghi_ket_ghi(...)` — các điểm ghi của `nap_endnote_chu_de.EndNoteMac` gọi khi thấy DẤU HIỆU kẹt: gắn tệp đọc lại không có
     tệp vừa ghi (`EndNoteBoQuaGhi`), cả lô ≥ 2 lần ghi trường đều đọc lại không khớp, hay nhập mà không bài nào vào thư viện.
     Ghi tệp `~/.ebm-endnote-ket-ghi.json` kèm pid + giờ khởi động của tiến trình EndNote lúc phát hiện.
  2. `xac_nhan_ghi_duoc(...)` — một lần ghi đọc lại khớp ⇒ hết kẹt (chỉ ghi tệp khi đang ở trạng thái kẹt).
  3. `danh_gia(...)` — ba trạng thái tách bạch (KN-06): `khong` (chưa từng phát hiện / đã hết) · `ket_ghi` (CÙNG phiên EndNote
     lúc phát hiện vẫn đang chạy ⇒ việc của bác sĩ: ⌘Q rồi mở lại) · `da_khoi_dong_lai` (EndNote đã thoát hay khởi động lại sau
     lúc phát hiện ⇒ chạy lại lượt ghi để xác nhận) · `khong_do_duoc` (tệp hỏng / không đo được tiến trình — ⚪, KHÔNG phải ổn).

Người đọc: `endnote_suc_khoe.tinh_trang()` (khoá `ket_ghi` ⇒ máy chủ MCP `endnote_trang_thai` và giác quan hòm việc
`giac_quan_endnote` — 🔴 ưu tiên 0), cửa ghi `khoa_ghi_endnote.cho_phep_ghi` (đang kẹt ⇒ ném `EndNoteDangKetGhi`, không ghi
vô ích rồi dọn PDF). Cách chữa duy nhất ĐÃ ĐO: thoát hẳn EndNote (⌘Q) rồi mở lại thư viện — máy KHÔNG tự thoát ứng dụng của
bác sĩ (KN-08, trần tự động của EndNote ở §6.6). Phân loại nhầm vẫn tự hết khi EndNote khởi động lại; đặt lại tay:
`python3 tools/endnote_ket_ghi.py --dat-lai "<lý do>"`.

Dưới pytest mọi hàm GHI là no-op trừ khi đặt `EBM_ENDNOTE_KET_GHI_TEP` (test luôn trỏ vào tmp_path) — không bao giờ chạm tệp
thật của bác sĩ. Không bao giờ ném ra người gọi ở đường ghi (KN-09: kết nối phụ không làm hỏng dây chuyền) — lỗi in stderr.

Lệnh: `python3 tools/endnote_ket_ghi.py` (in trạng thái, mã 0 = không kẹt · 1 = đang kẹt hoặc chờ xác nhận · 2 = không đo được)
· `--json` · `--dat-lai "<lý do>"`.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (OSError, ValueError):
        pass

TEP_MAC_DINH = Path.home() / ".ebm-endnote-ket-ghi.json"
SCHEMA = "ebm.endnote_ket_ghi/1"
CACH_CHUA = ("thoát hẳn EndNote (⌘Q — không chỉ đóng cửa sổ) rồi mở lại thư viện, sau đó chạy lại lượt ghi; đã đo 13/12/2026: "
             "đóng cửa sổ không đỡ, khởi động lại EndNote thì ghi được ngay")
LENH_DO = "python3 tools/endnote_ket_ghi.py"
_TRANG_THAI = ("khong", "ket_ghi", "da_khoi_dong_lai", "khong_do_duoc")


def _duoi_pytest() -> bool:
    return bool(os.environ.get("PYTEST_CURRENT_TEST"))


def duong_dan_tep() -> Path | None:
    """Tệp trạng thái. `EBM_ENDNOTE_KET_GHI_TEP` thắng; dưới pytest không có biến đó ⇒ None (không đọc/ghi tệp thật)."""
    env = os.environ.get("EBM_ENDNOTE_KET_GHI_TEP")
    if env:
        return Path(env).expanduser()
    return None if _duoi_pytest() else TEP_MAC_DINH


def _iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch).astimezone().isoformat(timespec="seconds")


def _gio(epoch: float | None) -> str:
    return datetime.fromtimestamp(epoch).strftime("%H:%M %d/%m/%Y") if epoch else "?"


def phan_tich_ps(dau_ra: str) -> dict:
    """Tách dòng `ps -axo pid=,lstart=,comm=` (LC_ALL=C). Trả {"dang_chay": False} khi không có tiến trình EndNote; có ⇒
    {"dang_chay": True, "pid", "khoi_dong_epoch"} của tiến trình khởi động MUỘN nhất (phòng khi có hai bản đang chạy)."""
    thay: list[tuple[float, int]] = []
    for dong in dau_ra.splitlines():
        phan = dong.split(None, 6)
        if len(phan) < 7:
            continue
        pid, lstart, comm = phan[0], " ".join(phan[1:6]), phan[6]
        ten = comm.rsplit("/", 1)[-1]
        if not ten.startswith("EndNote") or "Helper" in ten or not pid.isdigit():
            continue
        try:
            khoi_dong = time.mktime(time.strptime(lstart, "%a %b %d %H:%M:%S %Y"))
        except ValueError:
            continue
        thay.append((khoi_dong, int(pid)))
    if not thay:
        return {"dang_chay": False}
    khoi_dong, pid = max(thay)
    return {"dang_chay": True, "pid": pid, "khoi_dong_epoch": khoi_dong}


def phien_endnote(chay=subprocess.run) -> dict | None:
    """Tiến trình EndNote đang chạy (chỉ macOS): {"dang_chay": bool, "pid", "khoi_dong_epoch"} · None = không đo được."""
    if sys.platform != "darwin" and chay is subprocess.run:
        return None
    try:
        kq = chay(["ps", "-axo", "pid=,lstart=,comm="], capture_output=True, text=True, timeout=10,
                  env={**os.environ, "LC_ALL": "C", "LANG": "C"})
    except (OSError, subprocess.SubprocessError):
        return None
    if getattr(kq, "returncode", 1) != 0:
        return None
    return phan_tich_ps(kq.stdout or "")


def doc(tep: Path | None = None) -> dict | None:
    """Nội dung tệp trạng thái · None khi chưa có tệp. Tệp hỏng/sai khuôn ⇒ ném ValueError (người gọi báo «không đo được»)."""
    tep = tep if tep is not None else duong_dan_tep()
    if tep is None or not tep.exists():
        return None
    d = json.loads(tep.read_text(encoding="utf-8"))
    if not isinstance(d, dict) or d.get("schema") != SCHEMA or not isinstance(d.get("ket_ghi"), bool):
        raise ValueError(f"tệp {tep.name} sai khuôn (cần schema {SCHEMA})")
    return d


def _ghi_tep(tep: Path, d: dict) -> None:
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_name(tep.name + ".tmp")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, tep)


def ghi_ket_ghi(nguon: str, chi_tiet: str, mau: list[str] | None = None, *, lenh: str | None = None,
                tep: Path | None = None, bay_gio: float | None = None, phien=None) -> bool:
    """Ghi nhận DẤU HIỆU kẹt ghi. Không bao giờ ném. Trả True khi đã ghi tệp. Cùng phiên EndNote đã ghi nhận ⇒ cộng `so_lan`,
    giữ giờ phát hiện ĐẦU TIÊN (độ dài thời gian kẹt là thứ bác sĩ cần thấy)."""
    try:
        tep = tep if tep is not None else duong_dan_tep()
        if tep is None:
            return False
        bay_gio = time.time() if bay_gio is None else bay_gio
        ph = phien_endnote() if phien is None else phien
        try:
            cu = doc(tep)
        except (OSError, ValueError):
            cu = None
        cung_phien = bool(cu and cu.get("ket_ghi") and ph and ph.get("dang_chay")
                          and cu.get("endnote_pid") == ph.get("pid")
                          and cu.get("endnote_khoi_dong_epoch") == ph.get("khoi_dong_epoch"))
        d = {
            "schema": SCHEMA, "ket_ghi": True,
            "phat_hien_epoch": cu["phat_hien_epoch"] if cung_phien else bay_gio,
            "phat_hien_luc": cu["phat_hien_luc"] if cung_phien else _iso(bay_gio),
            "lan_cuoi_epoch": bay_gio, "lan_cuoi_luc": _iso(bay_gio),
            "so_lan": (int(cu.get("so_lan") or 1) + 1) if cung_phien else 1,
            "nguon": nguon, "chi_tiet": str(chi_tiet)[:300], "mau": [str(x) for x in (mau or [])][:10],
            "lenh_chay_lai": lenh or (cu.get("lenh_chay_lai") if cung_phien else None),
            "endnote_pid": (ph or {}).get("pid"), "endnote_khoi_dong_epoch": (ph or {}).get("khoi_dong_epoch"),
            "do_duoc_phien": ph is not None,
        }
        _ghi_tep(tep, d)
        return True
    except Exception as e:  # noqa: BLE001 — KN-09: kết nối phụ không làm hỏng lượt ghi, nhưng lỗi phải lộ ra
        print(f"⚠ chưa ghi được trạng thái «EndNote kẹt ghi» ({type(e).__name__}: {str(e)[:120]})", file=sys.stderr)
        return False


def xac_nhan_ghi_duoc(nguon: str, *, tep: Path | None = None, bay_gio: float | None = None) -> bool:
    """Một lần ghi đọc lại KHỚP ⇒ hết kẹt. Chỉ ghi tệp khi đang ở trạng thái kẹt (không ghi mỗi lần ghi thành công).
    Không bao giờ ném. Trả True khi vừa chuyển kẹt → hết."""
    try:
        tep = tep if tep is not None else duong_dan_tep()
        if tep is None:
            return False
        try:
            cu = doc(tep)
        except ValueError:
            cu = {"schema": SCHEMA, "ket_ghi": True, "hong": True}  # tệp hỏng: ghi đè bằng trạng thái hết kẹt đúng khuôn
        if not cu or not cu.get("ket_ghi"):
            return False
        bay_gio = time.time() if bay_gio is None else bay_gio
        _ghi_tep(tep, {"schema": SCHEMA, "ket_ghi": False, "het_luc": _iso(bay_gio), "het_epoch": bay_gio,
                       "het_do": f"ghi được (đọc lại khớp) — {nguon}",
                       "truoc_do": {k: cu.get(k) for k in ("phat_hien_luc", "so_lan", "nguon", "chi_tiet")}})
        return True
    except Exception as e:  # noqa: BLE001
        print(f"⚠ chưa ghi được trạng thái «EndNote hết kẹt ghi» ({type(e).__name__})", file=sys.stderr)
        return False


def dat_lai(ly_do: str, *, tep: Path | None = None, bay_gio: float | None = None) -> bool:
    """Đặt lại tay (phân loại nhầm). Bắt buộc có lý do — ghi lại để truy vết."""
    if not (ly_do or "").strip():
        raise ValueError("cần lý do đặt lại")
    tep = tep if tep is not None else duong_dan_tep()
    if tep is None:
        return False
    bay_gio = time.time() if bay_gio is None else bay_gio
    try:
        cu = doc(tep) or {}
    except ValueError:
        cu = {}
    _ghi_tep(tep, {"schema": SCHEMA, "ket_ghi": False, "het_luc": _iso(bay_gio), "het_epoch": bay_gio,
                   "het_do": f"đặt lại tay: {ly_do.strip()[:200]}",
                   "truoc_do": {k: cu.get(k) for k in ("phat_hien_luc", "so_lan", "nguon", "chi_tiet")}})
    return True


def danh_gia(*, tep: Path | None = None, trang_thai: dict | None = None, phien=None, doc_duoc: bool = True,
             bay_gio: float | None = None) -> dict:
    """Đánh giá hiện tại. `trang_thai`/`phien` tiêm được để test. Trả {"trang_thai": một trong `_TRANG_THAI`, "mo_ta", ...}."""
    if trang_thai is None and doc_duoc:
        try:
            trang_thai = doc(tep)
        except (OSError, ValueError) as e:
            return {"trang_thai": "khong_do_duoc", "mo_ta": f"tệp trạng thái kẹt ghi hỏng: {str(e)[:120]}"}
    if not trang_thai or not trang_thai.get("ket_ghi"):
        return {"trang_thai": "khong", "mo_ta": "không ghi nhận phiên EndNote kẹt ghi"}
    ph = phien_endnote() if phien is None else phien
    tu = trang_thai.get("phat_hien_epoch")
    goc = {k: trang_thai.get(k) for k in ("phat_hien_luc", "lan_cuoi_luc", "so_lan", "nguon", "chi_tiet", "mau",
                                         "lenh_chay_lai", "endnote_pid")}
    lenh = trang_thai.get("lenh_chay_lai") or LENH_DO
    if ph is None:
        return {**goc, "trang_thai": "khong_do_duoc", "lenh": lenh,
                "mo_ta": (f"đã ghi nhận EndNote kẹt ghi từ {_gio(tu)} nhưng không đo được tiến trình EndNote hiện tại — chưa "
                          "biết đã khởi động lại chưa")}
    if not ph.get("dang_chay"):
        return {**goc, "trang_thai": "da_khoi_dong_lai", "lenh": lenh,
                "mo_ta": (f"EndNote kẹt ghi từ {_gio(tu)} và nay đã thoát — mở lại thư viện rồi chạy lại lượt ghi để "
                          "xác nhận ghi được")}
    cung = (trang_thai.get("endnote_pid") == ph.get("pid")
            and trang_thai.get("endnote_khoi_dong_epoch") == ph.get("khoi_dong_epoch"))
    if trang_thai.get("endnote_pid") is None:  # lúc phát hiện không đo được tiến trình: so theo giờ khởi động
        cung = (ph.get("khoi_dong_epoch") or 0) <= (tu or 0)
    if not cung:
        return {**goc, "trang_thai": "da_khoi_dong_lai", "lenh": lenh,
                "mo_ta": (f"EndNote kẹt ghi từ {_gio(tu)} đã khởi động lại lúc {_gio(ph.get('khoi_dong_epoch'))} — chạy lại "
                          "lượt ghi để xác nhận ghi được")}
    so_gio = ((time.time() if bay_gio is None else bay_gio) - (tu or 0)) / 3600
    return {**goc, "trang_thai": "ket_ghi", "lenh": lenh, "so_gio": round(so_gio, 1),
            "endnote_khoi_dong_luc": _gio(ph.get("khoi_dong_epoch")),
            "mo_ta": (f"EndNote đang KẸT GHI từ {_gio(tu)} (~{so_gio:.1f} giờ; phiên EndNote mở lúc "
                      f"{_gio(ph.get('khoi_dong_epoch'))}): lệnh ghi chạy không lỗi mà không lưu "
                      f"({trang_thai.get('so_lan') or 1} lần, gần nhất: {trang_thai.get('chi_tiet') or '?'}) — {CACH_CHUA}")}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Trạng thái «phiên EndNote kẹt ghi» (chỉ đọc; --dat-lai ghi)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--dat-lai", metavar="LY_DO", help="đặt lại tay khi phân loại nhầm (bắt buộc lý do)")
    a = ap.parse_args(argv)
    if a.dat_lai is not None:
        try:
            ok = dat_lai(a.dat_lai)
        except (OSError, ValueError) as e:
            print(f"✗ {e}")
            return 2
        print("✓ đã đặt lại trạng thái kẹt ghi" if ok else "⚪ không có tệp trạng thái để đặt lại")
        return 0
    kq = danh_gia()
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=1))
    else:
        dau = {"khong": "🟢", "ket_ghi": "🔴", "da_khoi_dong_lai": "🛎", "khong_do_duoc": "⚪"}[kq["trang_thai"]]
        print(f"{dau} {kq['mo_ta']}")
        if kq["trang_thai"] in ("ket_ghi", "da_khoi_dong_lai") and kq.get("lenh") and kq["lenh"] != LENH_DO:
            print(f"   Lệnh chạy lại: {kq['lenh']}")
    return {"khong": 0, "ket_ghi": 1, "da_khoi_dong_lai": 1, "khong_do_duoc": 2}[kq["trang_thai"]]


if __name__ == "__main__":
    sys.exit(main())
