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

NGUYÊN NHÂN ĐÃ ĐO (15/12/2026, `audit/nhat-ky/2026-12-15-endnote-hop-thoai-database-read-only.md`): EndNote mở một hộp
thoại MODAL báo lỗi cơ sở dữ liệu trong lúc OneDrive đang đồng bộ thư viện — 05:25 «Service Error: Database Is Read-Only»,
~05:45 «Database error. Please verify that no other user has this library open simultaneously with write access…» (cửa sổ 1:
subrole AXDialog, AXModal=true, tên rỗng, nút OK). Trong lúc hộp thoại mở, `import` chạy KHÔNG lỗi mà KHÔNG lưu (0/25, 0/1);
`os.access W_OK` vẫn True; 14/12 04:50 cũng gặp đúng lỗi này. `do_hop_thoai()` đọc hộp thoại ấy CHỈ ĐỌC qua System Events
(cây Trợ năng): kiểm `application "<tên>" is running` trước (không bao giờ khởi động EndNote), không bấm nút, không đóng hộp
thoại (KN-08 — bác sĩ bấm). `danh_gia()` phủ kết quả lên trạng thái nhớ:
  • hộp thoại lỗi đang mở ⇒ `ket_ghi` ngay (bằng chứng TRỰC TIẾP, không cần lượt ghi phát hiện), khoá `nguyen_nhan`
    = `thu_vien_chi_doc` («read-only») hoặc `loi_csdl_ghi` («database error … write access»); cách chữa: OK → chờ OneDrive
    xanh → ⌘Q → mở lại. KHÔNG ghi nhớ sang lúc hộp thoại đã đóng: ~05:36 bấm OK xong lệnh nhập lưu bình thường cùng phiên (4248→4276)
    — giữ «kẹt» tới khi khởi động lại sẽ chặn ghi oan; kẹt không kèm hộp thoại vẫn do lượt ghi phát hiện (`nguyen_nhan`
    = `chua_ro`);
  • không đo được hộp thoại (thiếu quyền Trợ năng, System Events lỗi, `ps` lỗi) khi EndNote đang chạy ⇒ `khong_do_duoc` (⚪),
    KHÔNG BAO GIỜ «không kẹt»; dưới pytest / ngoài macOS / `EBM_ENDNOTE_HOP_THOAI=0` (lượt chốt hồi quy cách ly, BH189)
    phép đo mặc định KHÔNG chạy (`do_duoc: None`) và không đổi trạng thái — test luôn tiêm bộ chạy giả.
  • hộp thoại modal KHÁC (không phải lỗi cơ sở dữ liệu) chỉ được liệt kê (`hop_thoai.khac`), không kết luận nguyên nhân: chưa
    đo được nó có chặn ghi không (lời khuyên «đóng cửa sổ phụ» đã bị bác bỏ 13/12).

Dưới pytest mọi hàm GHI là no-op trừ khi đặt `EBM_ENDNOTE_KET_GHI_TEP` (test luôn trỏ vào tmp_path) — không bao giờ chạm tệp
thật của bác sĩ. Không bao giờ ném ra người gọi ở đường ghi (KN-09: kết nối phụ không làm hỏng dây chuyền) — lỗi in stderr.

Lệnh: `python3 tools/endnote_ket_ghi.py` (in trạng thái kèm nguyên nhân; mã 0 = không kẹt · 1 = đang kẹt hoặc chờ xác nhận
· 2 = không đo được) · `--json` · `--dat-lai "<lý do>"`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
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

# ── Hộp thoại modal của EndNote (15/12/2026) ────────────────────────────────────────────────────────────────────────────
TEN_UNG_DUNG_MAC_DINH = "EndNote 2025"  # tên tiến trình đo được 15/12; `phan_tich_ps` lấy tên THẬT từ `ps` khi có
BIEN_TAT_HOP_THOAI = "EBM_ENDNOTE_HOP_THOAI"  # "0" ⇒ không đo hộp thoại thật (lượt chốt hồi quy cách ly — BH189)
# Nguyên nhân kẹt ghi đọc được từ hộp thoại → nhãn cho bác sĩ. `chua_ro`: phát hiện từ đọc lại sau ghi, không có hộp thoại.
NGUYEN_NHAN = {
    "thu_vien_chi_doc": "thư viện CHỈ-ĐỌC",
    "loi_csdl_ghi": "lỗi cơ sở dữ liệu khi ghi",
    "chua_ro": "chưa rõ nguyên nhân",
}
NGUYEN_NHAN_HOP_THOAI = ("thu_vien_chi_doc", "loi_csdl_ghi")
_MAU_CHI_DOC = re.compile(r"read[\s-]*only", re.IGNORECASE)  # «Service Error: Database Is Read-Only» (05:25 15/12)
_MAU_LOI_CSDL = re.compile(r"database\s+error|write\s+access", re.IGNORECASE)  # «Database error. … write access» (~05:45)
CACH_CHUA_HOP_THOAI = ("bác sĩ bấm OK trên hộp thoại (máy không bấm thay); chờ OneDrive đồng bộ xong (`python3 "
                       "tools/sync_safety_check.py` hết ⚠/🔴); rồi thoát hẳn EndNote (⌘Q) và mở lại thư viện; sau đó chạy lại "
                       "lượt ghi — đo 15/12/2026: lúc hộp thoại mở, lệnh nhập chạy không lỗi mà không lưu (0/25); bấm OK xong "
                       "lệnh nhập lưu bình thường (4248→4276) nhưng 05:38:56 hộp thoại lỗi khác lại hiện trong CÙNG phiên khi "
                       "OneDrive còn đồng bộ")
CACH_CHUA_LOI_CSDL_THEM = ("; mở lại mà vẫn báo lỗi ⇒ `python3 tools/endnote_suc_khoe.py` (đo cấu trúc sdb.eni) trước khi tính "
                           "tới Tools › Recover Library")
_RS, _FS, _LS = "\x1e", "\x1f", "\x1d"  # tách bản ghi · trường · phần tử danh sách trong đầu ra AppleScript
# CHỈ ĐỌC: không `click`, không `keystroke`, không `perform action`, không `activate`, không `tell application <EndNote>`.
# `application ten is running` đọc thuộc tính `running` — không khởi động ứng dụng; mọi thứ khác đi qua System Events.
KICH_BAN_HOP_THOAI = """on run argv
	set ten to item 1 of argv
	if not (application ten is running) then return "KHONG_CHAY"
	set RS to character id 30
	set FS to character id 31
	set LS to character id 29
	set kq to "CO_CHAY"
	with timeout of 8 seconds
		tell application "System Events"
			if not (exists process ten) then return "KHONG_CHAY"
			tell process ten
				repeat with w in (every window)
					set sr to ""
					try
						set sr to (value of attribute "AXSubrole" of w) as text
					end try
					set md to "?"
					try
						set md to (value of attribute "AXModal" of w) as text
					end try
					set nm to ""
					try
						set nm to (name of w) as text
					end try
					set tx to ""
					set bt to ""
					if sr is not "AXStandardWindow" or md is "true" then
						set AppleScript's text item delimiters to LS
						try
							set tx to (value of every static text of w) as text
						end try
						try
							set bt to (name of every button of w) as text
						end try
						set AppleScript's text item delimiters to ""
					end if
					set kq to kq & RS & "window" & FS & sr & FS & md & FS & nm & FS & tx & FS & bt
					try
						repeat with s in (every sheet of w)
							set AppleScript's text item delimiters to LS
							set tx to ""
							set bt to ""
							try
								set tx to (value of every static text of s) as text
							end try
							try
								set bt to (name of every button of s) as text
							end try
							set AppleScript's text item delimiters to ""
							set kq to kq & RS & "sheet" & FS & "AXSheet" & FS & "true" & FS & nm & FS & tx & FS & bt
						end repeat
					end try
				end repeat
			end tell
		end tell
	end timeout
	return kq
end run
"""
_BO_NHO_HOP_THOAI: dict = {}  # đệm 5 giây cho phép đo THẬT (cửa ghi gọi trước MỖI lệnh ghi) — khoá (pid, giờ khởi động)
_DEM_GIAY = 5.0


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
    {"dang_chay": True, "pid", "khoi_dong_epoch", "ten"} của tiến trình khởi động MUỘN nhất (phòng khi có hai bản đang chạy);
    `ten` = tên tệp chạy (= tên tiến trình trong System Events, vd «EndNote 2025»)."""
    thay: list[tuple[float, int, str]] = []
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
        thay.append((khoi_dong, int(pid), ten))
    if not thay:
        return {"dang_chay": False}
    khoi_dong, pid, ten = max(thay)
    return {"dang_chay": True, "pid": pid, "khoi_dong_epoch": khoi_dong, "ten": ten}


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


def _danh_gia_co(*, tep: Path | None = None, trang_thai: dict | None = None, phien=None, doc_duoc: bool = True,
                 bay_gio: float | None = None) -> dict:
    """Đánh giá theo TỆP TRẠNG THÁI nhớ qua các lượt (bản 14/12; `danh_gia` phủ phép đo hộp thoại lên trên)."""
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


def _gon(chu: str, n: int = 160) -> str:
    chu = " ".join(str(chu).split())
    return chu if len(chu) <= n else chu[: n - 1] + "…"


def phan_tich_hop_thoai(dau_ra: str) -> dict:
    """Tách đầu ra của `KICH_BAN_HOP_THOAI`. «KHONG_CHAY» ⇒ {"dang_chay": False, "cua_so": []}; «CO_CHAY…» ⇒ danh sách cửa
    sổ/sheet {loai, subrole, modal (True/False/None), ten, chu [static text], nut [tên nút]}. Khuôn lạ ⇒ ValueError."""
    dau_ra = (dau_ra or "").strip(" \t\r\n")  # KHÔNG `strip()` trần: Python coi \x1c–\x1f là khoảng trắng ⇒ cắt trường rỗng cuối
    if dau_ra == "KHONG_CHAY":
        return {"dang_chay": False, "cua_so": []}
    if not dau_ra.startswith("CO_CHAY"):
        raise ValueError(f"đầu ra AppleScript lạ: {dau_ra[:80]!r}")
    cua_so = []
    for ban_ghi in dau_ra.split(_RS)[1:]:
        tr = ban_ghi.split(_FS)
        if len(tr) != 6:
            raise ValueError(f"bản ghi cửa sổ sai khuôn ({len(tr)} trường)")
        loai, subrole, modal, ten, chu, nut = tr
        cua_so.append({"loai": loai, "subrole": subrole, "modal": {"true": True, "false": False}.get(modal),
                       "ten": ten, "chu": [c for c in chu.split(_LS) if c.strip()],
                       "nut": [b for b in nut.split(_LS) if b.strip()]})
    return {"dang_chay": True, "cua_so": cua_so}


def la_hop_thoai(cs: dict) -> bool:
    """Cửa sổ có phải hộp thoại/sheet chặn (modal) không — theo thuộc tính Trợ năng, không theo tên."""
    return bool(cs.get("modal") is True or cs.get("loai") == "sheet"
                or cs.get("subrole") in ("AXDialog", "AXSystemDialog"))


def phan_loai_hop_thoai(cua_so: list[dict]) -> dict:
    """Từ danh sách cửa sổ ⇒ {"mo": có hộp thoại LỖI CƠ SỞ DỮ LIỆU đang mở, "nguyen_nhan", "noi_dung", "nut", "khac"}.
    Chỉ hai họ đã đo (15/12) được kết luận nguyên nhân; hộp thoại modal khác chỉ vào `khac` (chưa đo ảnh hưởng tới ghi)."""
    kq: dict = {"mo": False, "nguyen_nhan": None, "noi_dung": "", "nut": [], "khac": []}
    for cs in cua_so:
        if not la_hop_thoai(cs):
            continue
        chu = [c for c in cs.get("chu") or [] if c.strip() and c.strip() != "EndNote"]  # bỏ dòng tiêu đề «EndNote»
        noi_dung = _gon(" · ".join(chu) or cs.get("ten") or "(hộp thoại không có chữ)", 300)
        nn = ("thu_vien_chi_doc" if _MAU_CHI_DOC.search(noi_dung)
              else "loi_csdl_ghi" if _MAU_LOI_CSDL.search(noi_dung) else None)
        if nn and not kq["mo"]:
            kq.update(mo=True, nguyen_nhan=nn, noi_dung=noi_dung, nut=list(cs.get("nut") or []))
        elif not nn:
            kq["khac"].append(noi_dung)
    return kq


def _bo_qua_do_that() -> str | None:
    """Lý do KHÔNG gửi Apple Event thật (phép đo mặc định), hoặc None khi được đo."""
    if os.environ.get(BIEN_TAT_HOP_THOAI, "").strip().lower() in ("0", "tat", "khong", "false", "no"):
        return f"cách ly: không đo hộp thoại EndNote thật ({BIEN_TAT_HOP_THOAI}=0)"
    if _duoi_pytest():
        return "dưới pytest: không gửi Apple Event tới EndNote thật (test tiêm bộ chạy giả)"
    if sys.platform != "darwin":
        return "chỉ đo trên macOS (hộp thoại EndNote đọc qua System Events)"
    return None


def do_hop_thoai(phien=None, *, chay=None, bay_gio: float | None = None) -> dict:
    """Đo CHỈ ĐỌC hộp thoại modal của EndNote qua System Events. Không bao giờ ném.

    `chay` None = bộ chạy THẬT (`subprocess.run` tra lúc gọi — test vá `subprocess.run` không biến nó thành «bộ chạy tiêm»).
    Trả {"do_duoc": True|False|None, ...}: None = KHÔNG đo (dưới pytest / ngoài macOS / cách ly — xem `_bo_qua_do_that`;
    chỉ áp cho bộ chạy mặc định, bộ chạy tiêm luôn đo) · False = đo hỏng (thiếu quyền Trợ năng, System Events lỗi/quá giờ,
    `ps` lỗi, khuôn lạ) · True kèm "dang_chay", "mo", "nguyen_nhan", "noi_dung", "nut", "khac". "that": True khi đo bằng
    `osascript` thật (chỉ phép đo thật mới được ghi nhớ vào tệp trạng thái — BH189). "phien": tiến trình EndNote đã đo."""
    that = chay is None
    if that:
        ly_do = _bo_qua_do_that()
        if ly_do:
            return {"do_duoc": None, "ly_do": ly_do, "that": False}
        chay = subprocess.run
    ph = phien if phien is not None else phien_endnote(chay)
    if ph is None:
        return {"do_duoc": False, "ly_do": "không đo được tiến trình EndNote (ps)", "that": that}
    if not ph.get("dang_chay"):
        return {"do_duoc": True, "dang_chay": False, "mo": False, "nguyen_nhan": None, "khac": [], "that": that,
                "phien": ph}
    bay_gio = time.time() if bay_gio is None else bay_gio
    khoa = (ph.get("pid"), ph.get("khoi_dong_epoch"))
    if that and _BO_NHO_HOP_THOAI.get("khoa") == khoa and bay_gio - _BO_NHO_HOP_THOAI.get("luc", 0) < _DEM_GIAY:
        return dict(_BO_NHO_HOP_THOAI["kq"])
    ten = ph.get("ten") or TEN_UNG_DUNG_MAC_DINH
    try:
        kq_chay = chay(["osascript", "-", ten], input=KICH_BAN_HOP_THOAI, capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError) as e:
        return {"do_duoc": False, "ly_do": f"System Events không trả lời ({type(e).__name__})", "that": that, "phien": ph}
    if getattr(kq_chay, "returncode", 1) != 0:
        loi = _gon(getattr(kq_chay, "stderr", "") or "", 160)
        goi_y = " — thiếu quyền Trợ năng (Accessibility)?" if re.search(r"-1719|-25211|assistive|accessib", loi, re.I) else ""
        return {"do_duoc": False, "ly_do": f"System Events lỗi khi đọc cửa sổ «{ten}»: {loi or '?'}{goi_y}", "that": that,
                "phien": ph}
    try:
        ds = phan_tich_hop_thoai(getattr(kq_chay, "stdout", "") or "")
    except ValueError as e:
        return {"do_duoc": False, "ly_do": str(e), "that": that, "phien": ph}
    if not ds["dang_chay"]:  # thoát giữa lúc `ps` và lúc đo
        kq = {"do_duoc": True, "dang_chay": False, "mo": False, "nguyen_nhan": None, "khac": [], "that": that, "phien": ph}
    else:
        kq = {"do_duoc": True, "dang_chay": True, **phan_loai_hop_thoai(ds["cua_so"]), "that": that, "phien": ph,
              "luc": _iso(bay_gio), "ten_ung_dung": ten}
    if that:
        _BO_NHO_HOP_THOAI.update(khoa=khoa, luc=bay_gio, kq=dict(kq))
    return kq


def _mo_ta_hop_thoai(nn: str, noi_dung: str | None) -> str:
    cach = CACH_CHUA_HOP_THOAI + (CACH_CHUA_LOI_CSDL_THEM if nn == "loi_csdl_ghi" else "")
    hau_qua = ("lệnh ghi chạy không lỗi mà không lưu (đã đo)" if nn == "thu_vien_chi_doc" else
               "EndNote báo ghi cơ sở dữ liệu thất bại; chưa đo riêng lệnh ghi khi hộp thoại này mở ⇒ chặn ghi như hộp thoại "
               "Read-Only (KN-04: chỉ ghi khi đo được trạng thái đích)")
    return (f"EndNote đang mở hộp thoại «{_gon(noi_dung or '?', 140)}» — {NGUYEN_NHAN.get(nn, nn)} ⇒ KẸT GHI: {hau_qua}. "
            f"Cách chữa: {cach}")


def danh_gia(*, tep: Path | None = None, trang_thai: dict | None = None, phien=None, doc_duoc: bool = True,
             bay_gio: float | None = None, hop_thoai: dict | None = None) -> dict:
    """Đánh giá hiện tại = tệp trạng thái nhớ qua các lượt (`_danh_gia_co`) PHỦ phép đo hộp thoại (15/12/2026).
    `trang_thai`/`phien`/`hop_thoai` tiêm được để test. Trả {"trang_thai": một trong `_TRANG_THAI`, "mo_ta", "nguyen_nhan"
    (khi kẹt: khoá của `NGUYEN_NHAN`), "hop_thoai" (kết quả `do_hop_thoai`), ...}.

    Hộp thoại lỗi CHỈ là bằng chứng khi ĐANG mở — không ghi nhớ sang lúc đã đóng: đo 15/12, bác sĩ bấm OK hộp thoại
    «Database Is Read-Only» (~05:36) xong lệnh nhập lưu bình thường trong CÙNG phiên (4248→4276); giữ «kẹt» tới khi khởi động lại sẽ chặn ghi oan.
    Kẹt mà không còn hộp thoại vẫn do lượt ghi phát hiện (đọc lại sau ghi) như bản 14/12."""
    ht = do_hop_thoai(phien) if hop_thoai is None else hop_thoai
    ph = phien if phien is not None else ht.get("phien")
    goc = _danh_gia_co(tep=tep, trang_thai=trang_thai, phien=ph, doc_duoc=doc_duoc, bay_gio=bay_gio)
    goc["hop_thoai"] = {k: v for k, v in ht.items() if k != "phien"}
    if ht.get("do_duoc") and ht.get("mo") and ht.get("nguyen_nhan") in NGUYEN_NHAN_HOP_THOAI:
        nn = ht["nguyen_nhan"]
        cung = goc["trang_thai"] == "ket_ghi"  # trường của tệp chỉ giữ khi CÙNG phiên (phiên cũ đã khởi động lại ⇒ bỏ)
        return {**({k: v for k, v in goc.items() if k != "mo_ta"} if cung else {"hop_thoai": goc["hop_thoai"]}),
                "trang_thai": "ket_ghi", "nguyen_nhan": nn, "lenh": goc.get("lenh") if cung else LENH_DO,
                "phat_hien_luc": goc.get("phat_hien_luc") if cung else ht.get("luc"),
                "mo_ta": _mo_ta_hop_thoai(nn, ht.get("noi_dung"))}
    if goc["trang_thai"] == "ket_ghi":
        goc["nguyen_nhan"] = "chua_ro"
        if ht.get("do_duoc") is False:
            goc["mo_ta"] += f" (không đo được hộp thoại: {ht.get('ly_do')})"
        return goc
    if goc["trang_thai"] == "khong" and ht.get("do_duoc") is False:
        return {**goc, "trang_thai": "khong_do_duoc",
                "mo_ta": (f"không ghi nhận kẹt ghi từ lượt ghi, nhưng KHÔNG đo được hộp thoại của EndNote — {ht.get('ly_do')} "
                          "— chưa biết thư viện có đang chỉ-đọc không (không phải «không kẹt»)")}
    return goc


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
        ht = kq.get("hop_thoai") or {}
        for khac in ht.get("khac") or []:
            print(f"   ℹ EndNote đang mở hộp thoại khác: «{_gon(khac, 120)}» (chưa đo ảnh hưởng tới lệnh ghi; không bấm thay)")
        if ht.get("do_duoc") is False and kq["trang_thai"] != "khong_do_duoc":
            print(f"   ⚪ hộp thoại EndNote: không đo được — {ht.get('ly_do')}")
    return {"khong": 0, "ket_ghi": 1, "da_khoi_dong_lai": 1, "khong_do_duoc": 2}[kq["trang_thai"]]


if __name__ == "__main__":
    sys.exit(main())
