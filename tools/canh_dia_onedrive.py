#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CANH ĐĨA + LOG ONEDRIVE — báo SỚM khi OneDrive SyncEngine kẹt vòng lặp log ăn đĩa (02/10/2026).

VÌ SAO CÓ. Vụ «OneDrive ghi log liên tục» đã xảy ra ba lần (21/08, 17/09, 01–02/10): đo 02/10 thư mục log 20,7–24 GB, 24.796 tệp,
~54 tệp/phút, OneDrive 131% CPU. Nó ăn đĩa lặng lẽ; đĩa đầy thì MỌI thứ nền (lịch, quét, ghi sổ) hỏng theo. Chưa có gì canh việc này.
Chữa tận gốc là việc của bác sĩ (OneDrive → Sync Issues, xử lý hộp thoại, KHÔNG Reset); công cụ này chỉ ĐO và BÁO, không xoá, không dừng gì.

    python3 tools/canh_dia_onedrive.py                       # đo MỘT mẫu, ghi state, in kết quả
    python3 tools/canh_dia_onedrive.py --im-khi-on           # (hook) im lặng khi 🟢; mã 0 xanh · 1 vàng · 2 đỏ · 3 KHÔNG đo được (đủ)
    python3 tools/canh_dia_onedrive.py --thong-bao           # (tác vụ nền) thông báo macOS khi 🔴 (≥60 phút/lần); thiếu quyền đọc: một lần
    python3 tools/canh_dia_onedrive.py --cai-launchd         # CHẠY KHÔ: in plist chạy mỗi 5 phút (macOS); thêm --ap-dung để cài; --go-launchd để gỡ

NHỊP NỀN KẾT NỐI (09/12/2026, KN-07): mỗi lượt (5 phút) — nếu `sync/nhip-nen-ket-noi.json` có "bat": true, phần đo được 🟢 và đã qua
`chu_ky_phut` (mặc định 30) — làm mới ảnh chụp đối chiếu ba nơi khi cần và kiểm vault Obsidian ở nền. TẮT mặc định (TQ-09).

Ngưỡng (đo thật 02/10): 🔴 đĩa trống < 10 GiB · log OneDrive > 8 GiB · log tăng ≥ 150 MB/phút hoặc ≥ 30 tệp/phút giữa hai mẫu cách ≥ 2 phút ·
đĩa giảm đủ nhanh để cạn trong < 2 giờ. 🟡 đĩa trống < 20 GiB · log > 1 GiB · đĩa giảm ≥ 150 MB/phút (có thể chỉ là đồng bộ sau khởi động).
KHÔNG đo được (không thấy thư mục log/không đọc được) ⇒ ⚪ nói rõ, KHÔNG báo xanh. Một mẫu đơn lẻ không chứng minh vòng lặp — tốc độ chỉ tính
khi có mẫu trước 2 phút – 3 giờ.

ĐO RIÊNG TỪNG THƯ MỤC (27/12/2026). Hai nơi chạy công cụ này có quyền đọc khác nhau: tác vụ nền không mở được `FileProviderLogs`,
phiên Claude thì mở được. Mẫu ghi rõ thư mục nào mở được; tốc độ chỉ tính trên thư mục mà cả hai lần đo cùng mở được;
không mở được ⇒ mức THIEU (⚪), không phải 0 tệp. Nhật ký: audit/nhat-ky/2026-12-27-canh-onedrive-do-gia-mau-thieu-thu-muc.md.
Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import errno
import json
import os
import plistlib
import shutil
import stat
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parent.parent
TEP_STATE = REPO / "state" / "canh-dia-onedrive.json"
NHAN_LAUNCHD = "vn.drluan.ebm-canh-dia"

GIB = 1024 ** 3
MIB = 1024 ** 2
DO_DIA_GIB, VANG_DIA_GIB = 10, 20
DO_LOG_GIB, VANG_LOG_GIB = 8, 1
DO_TOC_DO_MB_PHUT, DO_TOC_DO_TEP_PHUT = 150, 30
DO_CAN_GIO = 2.0          # đĩa cạn trong < 2 giờ theo tốc độ hiện tại ⇒ đỏ
CUA_SO_TOC_DO_GIAY = (120, 3 * 3600)
KHOANG_THONG_BAO_GIAY = 3600
HAN_QUET_GIAY = 6.0


def _co_that(p: Path) -> bool:
    """Có thư mục này không. Chỉ «không thấy» mới là không: `Path.is_dir()` trả False cả khi bị từ chối quyền, thư mục khi đó rơi khỏi
    mẫu mà không ai biết."""
    try:
        return stat.S_ISDIR(p.stat().st_mode)
    except (FileNotFoundError, NotADirectoryError):
        return False
    except OSError:
        return True


def thu_muc_log() -> list[Path]:
    """Thư mục log OneDrive theo nền tảng (chỉ trả những thư mục CÓ THẬT, kể cả thư mục không được phép mở)."""
    home = Path.home()
    ung_vien: list[Path] = []
    if sys.platform == "darwin":
        ung_vien = [home / "Library" / "Logs" / "OneDrive",
                    home / "Library" / "Group Containers" / "UBF8T346G9.OneDriveStandaloneSuite" / "FileProviderLogs"]
    elif os.name == "nt":
        goc = os.environ.get("LOCALAPPDATA")
        if goc:
            ung_vien = [Path(goc) / "Microsoft" / "OneDrive" / "logs"]
    return [p for p in ung_vien if _co_that(p)]


def khoa_thu_muc(p: Path) -> str:
    """Tên một thư mục log trong mẫu: «~/…» khi nằm trong thư mục người dùng (không ghi tên tài khoản máy vào state)."""
    try:
        return "~/" + p.relative_to(Path.home()).as_posix()
    except ValueError:
        return p.as_posix()


def _ten_loi(e: OSError) -> str:
    """«PermissionError EPERM» (macOS không cho mở) khác «PermissionError EACCES» (quyền tệp) — giữ mã để biết đường chữa."""
    ma = errno.errorcode.get(e.errno) if e.errno is not None else None
    return type(e).__name__ + (f" {ma}" if ma else "")


def dem_mot_thu_muc(goc: Path, han: float) -> dict | None:
    """Đếm MỘT thư mục log tới mốc `han` (time.monotonic). None = thư mục không còn ở đó.

    `mo_duoc` False ⇒ `tep`/`byte` là None, KHÔNG phải 0. `do_do` = hết hạn khi chưa đếm xong. `loi` = lỗi đầu tiên làm số đo thiếu
    (chính thư mục hoặc một mục con không mở được). Tệp hay thư mục con vừa bị OneDrive dọn thì không còn gì để đếm, không phải thiếu."""
    kq: dict = {"mo_duoc": False, "tep": None, "byte": None, "do_do": False, "loi": None}
    cho = [goc]
    while cho:
        if time.monotonic() > han:
            kq["do_do"] = True
            break
        try:
            with os.scandir(cho.pop()) as it:
                if not kq["mo_duoc"]:
                    kq.update(mo_duoc=True, tep=0, byte=0)
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            cho.append(Path(e.path))
                        elif e.is_file(follow_symlinks=False):
                            kq["tep"] += 1
                            kq["byte"] += e.stat(follow_symlinks=False).st_size
                    except FileNotFoundError:
                        continue
                    except OSError as loi:
                        kq["loi"] = kq["loi"] or _ten_loi(loi)
        except FileNotFoundError:
            if not kq["mo_duoc"]:
                return None
        except OSError as loi:
            kq["loi"] = kq["loi"] or _ten_loi(loi)
    return kq


def dem_thu_muc(duong: list[Path], han_giay: float = HAN_QUET_GIAY) -> dict:
    """Số đo riêng của TỪNG thư mục (`thu_muc`) và tổng của phần mở được; quá hạn thời gian thì trả số đo dở (do_do=True) — KHÔNG im
    lặng cắt; có thư mục mà không mở được cái nào ⇒ tổng là None, không phải 0."""
    han = time.monotonic() + han_giay
    rieng: dict[str, dict] = {}
    for goc in duong:
        v = dem_mot_thu_muc(goc, han)
        if v is not None:
            rieng[khoa_thu_muc(goc)] = v
    mo = [v for v in rieng.values() if v["mo_duoc"]]
    co_so = bool(mo) or not rieng
    return {"tep": sum(v["tep"] for v in mo) if co_so else None, "byte": sum(v["byte"] for v in mo) if co_so else None,
            "do_do": any(v["do_do"] for v in rieng.values()), "thu_muc": rieng}


def do_mau(thu_muc: list[Path] | None = None, bay_gio: float | None = None) -> dict:
    thu_muc = thu_muc_log() if thu_muc is None else thu_muc
    try:
        du = shutil.disk_usage(str(Path.home()))
        trong, tong = du.free, du.total
    except OSError:
        trong = tong = None
    d = dem_thu_muc(thu_muc)
    co_log = bool(d["thu_muc"])
    return {"t": time.time() if bay_gio is None else bay_gio, "dia_trong": trong, "dia_tong": tong, "co_log": co_log,
            "log_tep": d["tep"] if co_log else None, "log_byte": d["byte"] if co_log else None, "do_do": d["do_do"],
            "thu_muc": d["thu_muc"]}


# ---- SO HAI LẦN ĐO THEO TỪNG THƯ MỤC (27/12/2026) --------------------------------------------------------------------------------
# VÌ SAO. Tác vụ nền đếm 11 tệp (không mở được FileProviderLogs), phiên Claude đếm 515 (mở được cả hai); lấy tổng trừ tổng ra «+108
# tệp/phút» ⇒ 🔴 giả kèm việc cho bác sĩ, trong khi cả thư mục chỉ sinh vài tệp mỗi phút. Chiều ngược lại: nhật ký tăng thật ở
# FileProviderLogs thì tác vụ nền vẫn 🟢. Hai mẫu chỉ so được trên phần cả hai cùng đo.
def _thu_muc(mau: dict | None) -> dict[str, dict]:
    """Số đo theo thư mục của một mẫu. Mẫu ghi trước 27/12/2026 (hoặc mẫu hỏng) không có ⇒ rỗng: không biết đã đếm thư mục nào."""
    d = mau.get("thu_muc") if isinstance(mau, dict) else None
    return {k: v for k, v in d.items() if isinstance(v, dict)} if isinstance(d, dict) else {}


def _co_so_do(v: dict) -> bool:
    return bool(v.get("mo_duoc")) and all(isinstance(v.get(x), (int, float)) for x in ("tep", "byte"))


def _dem_tron(v: dict) -> bool:
    """Lần đo này đếm TRỌN thư mục: mở được, không hết hạn, không sót mục con."""
    return _co_so_do(v) and not v.get("do_do") and not v.get("loi")


def khong_mo_duoc(mau: dict) -> list[str]:
    """Thư mục log có thật mà lần đo này không mở được (hết hạn trước khi tới lượt thì đã có `do_do` nói)."""
    return [k for k, v in _thu_muc(mau).items() if not v.get("mo_duoc") and not v.get("do_do")]


def toc_do_log(mau: dict, truoc: dict | None) -> dict[str, tuple[float, float]]:
    """{thư mục: (MB/phút, tệp/phút)} — CHỈ những thư mục cả hai lần đo cùng mở được, cách nhau 2 phút – 3 giờ. HÀM THUẦN.

    Lần đo TRƯỚC phải trọn thư mục: trước thiếu thì hiệu số là phần thiếu, không phải phần tăng. Lần đo SAU thiếu thì tốc độ chỉ thấp
    hơn thật nên vẫn dùng được. Giờ đo lấy theo từng thư mục (`moc_log`), không có thì lấy giờ của mẫu."""
    kq: dict[str, tuple[float, float]] = {}
    cu = _thu_muc(truoc)
    for k, v in _thu_muc(mau).items():
        c = cu.get(k)
        if c is None or not _co_so_do(v) or not _dem_tron(c):
            continue
        t = c.get("t", (truoc or {}).get("t"))
        if not isinstance(t, (int, float)) or not CUA_SO_TOC_DO_GIAY[0] <= mau["t"] - t <= CUA_SO_TOC_DO_GIAY[1]:
            continue
        phut = (mau["t"] - t) / 60
        kq[k] = ((v["byte"] - c["byte"]) / MIB / phut, (v["tep"] - c["tep"]) / phut)
    return kq


def cap_nhat_moc(cu, mau: dict) -> dict[str, dict]:
    """Lần đo TRỌN gần nhất của từng thư mục, mỗi mục mang giờ riêng (`t`). Mốc quá 3 giờ thì `toc_do_log` tự không dùng.

    Tác vụ nền ghi đè `mau` mỗi 5 phút mà không mở được FileProviderLogs. Chỉ so với `mau` thì phiên Claude không bao giờ còn cặp số
    đo cho thư mục đó: hết đỏ giả nhưng mất luôn khả năng thấy vòng lặp thật."""
    return {**_thu_muc({"thu_muc": cu}), **{k: {**v, "t": mau["t"]} for k, v in _thu_muc(mau).items() if _dem_tron(v)}}


def mau_truoc(st: dict) -> dict:
    """Mẫu để tính tốc độ: đĩa lấy ở mẫu gần nhất, từng thư mục log lấy ở lần gần nhất đếm trọn thư mục đó (`moc_log`)."""
    mau = st.get("mau")
    return {**(mau if isinstance(mau, dict) else {}), "thu_muc": st.get("moc_log")}


def phan_loai(mau: dict, truoc: dict | None) -> tuple[str, list[str]]:
    """Trả (mức, lý do). mức ∈ XANH | THIEU | VANG | DO | KHONG_DO. HÀM THUẦN — không đọc đĩa.
    THIEU = phần đo được đều ổn nhưng có thư mục log không mở được hay không đọc hết: không phải xanh, cũng không phải có vấn đề."""
    do: list[str] = []
    vang: list[str] = []
    thieu: list[str] = []
    if mau.get("dia_trong") is None:
        return "KHONG_DO", ["không đọc được dung lượng đĩa"]
    gib = mau["dia_trong"] / GIB
    if gib < DO_DIA_GIB:
        do.append(f"đĩa trống chỉ {gib:.1f} GiB (< {DO_DIA_GIB})")
    elif gib < VANG_DIA_GIB:
        vang.append(f"đĩa trống {gib:.1f} GiB (< {VANG_DIA_GIB})")
    if mau.get("log_byte") is not None:
        lg = mau["log_byte"] / GIB
        if lg > DO_LOG_GIB:
            do.append(f"log OneDrive {lg:.1f} GiB / {mau['log_tep']} tệp (> {DO_LOG_GIB} GiB — vòng lặp log?)")
        elif lg > VANG_LOG_GIB:
            vang.append(f"log OneDrive {lg:.1f} GiB / {mau['log_tep']} tệp (> {VANG_LOG_GIB} GiB)")
    toc_do = toc_do_log(mau, truoc)
    # cộng phần TĂNG của từng thư mục: thư mục vừa được dọn bớt không che thư mục kia đang tăng
    mb_phut, tep_phut = (sum(max(0.0, x[i]) for x in toc_do.values()) for i in (0, 1))
    if mb_phut >= DO_TOC_DO_MB_PHUT or tep_phut >= DO_TOC_DO_TEP_PHUT:
        o_dau = ", ".join(k for k, x in toc_do.items() if max(x) > 0)
        do.append(f"log đang TĂNG NÓNG: +{mb_phut:.0f} MB/phút, +{tep_phut:.0f} tệp/phút ở {o_dau}")
    if truoc and truoc.get("t") is not None:
        dt = mau["t"] - truoc["t"]
        if CUA_SO_TOC_DO_GIAY[0] <= dt <= CUA_SO_TOC_DO_GIAY[1]:
            phut = dt / 60
            if truoc.get("dia_trong") is not None:
                giam_mb_phut = (truoc["dia_trong"] - mau["dia_trong"]) / MIB / phut
                if giam_mb_phut >= DO_TOC_DO_MB_PHUT:
                    gio_can = (mau["dia_trong"] / MIB) / giam_mb_phut / 60
                    if gio_can < DO_CAN_GIO:
                        do.append(f"đĩa giảm {giam_mb_phut:.0f} MB/phút — cạn sau ~{gio_can:.1f} giờ")
                    else:
                        vang.append(f"đĩa giảm {giam_mb_phut:.0f} MB/phút (cạn sau ~{gio_can:.0f} giờ; có thể chỉ là đồng bộ)")
    if mau.get("do_do"):
        vang.append("đếm tệp log chưa xong trong hạn — số đo log là CẬN DƯỚI")
    if not mau.get("co_log"):
        vang.append("không thấy thư mục log OneDrive — chỉ đo được đĩa, KHÔNG biết có vòng lặp log hay không")
    for k, v in _thu_muc(mau).items():
        if v.get("loi") and not v.get("mo_duoc"):
            thieu.append(f"KHÔNG mở được {k} ({v['loi']}) — không biết ở đó có vòng lặp log hay không")
        elif v.get("loi"):
            thieu.append(f"{k} có mục không đọc được ({v['loi']}) — số đo ở đó là CẬN DƯỚI")
    if do:
        return "DO", do + vang + thieu
    if vang:
        return "VANG", vang + thieu
    if thieu:
        return "THIEU", thieu
    return "XANH", []


def doc_state(duong_dan: Path | None = None) -> dict:
    # Đọc TEP_STATE lúc GỌI, không chốt làm giá trị mặc định lúc import (03/10/2026: test vá TEP_STATE mà main() vẫn ghi vào
    # state/ THẬT của repo — cùng họ lỗi đã gặp ở chot_hoi_quy_nen và xac_nhan_trinh_duyet).
    duong_dan = duong_dan or TEP_STATE
    try:
        d = json.loads(duong_dan.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def ghi_state(d: dict, duong_dan: Path | None = None) -> None:
    duong_dan = duong_dan or TEP_STATE
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    tam = duong_dan.with_name(duong_dan.name + f".tmp{os.getpid()}")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, duong_dan)


def can_thong_bao(muc: str, st: dict, bay_gio: float) -> bool:
    """Chỉ thông báo khi 🔴, và ≥ 60 phút kể từ lần thông báo trước (chống lặp mỗi 5 phút)."""
    return muc == "DO" and (bay_gio - float(st.get("thong_bao_luc") or 0)) >= KHOANG_THONG_BAO_GIAY


def thong_bao_he_thong(noi_dung: str, tieu_de: str = "ĐĨA / ONEDRIVE — cần xem") -> bool:
    if sys.platform != "darwin":
        return False
    loi = noi_dung.replace("\\", " ").replace('"', "'")[:180]
    try:
        subprocess.run(["osascript", "-e", f'display notification "{loi}" with title "{tieu_de}"'],
                       capture_output=True, timeout=10)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def bao_thieu_mot_lan(mau: dict, muc: str, da_bao: list[str]) -> list[str]:
    """Tác vụ nền không mở được một thư mục log ⇒ thông báo ĐÚNG MỘT LẦN cho mỗi thư mục. Trả danh sách đã báo (ghi vào state).

    Mở lại được thì quên, để lần sau mất quyền còn báo. Đang 🔴 thì nhường cho thông báo đỏ, lượt sau báo. Chỉ lượt `--thong-bao` gọi hàm
    này: phiên Claude mở được mọi thư mục, để nó sửa danh sách thì cứ mở một phiên là bác sĩ nhận lại thông báo cũ."""
    thieu = khong_mo_duoc(mau)
    da_bao = [k for k in da_bao if k in thieu]
    chua = [k for k in thieu if k not in da_bao]
    if chua and muc != "DO":
        ten = ", ".join(PurePosixPath(k).name for k in chua)
        if thong_bao_he_thong(f"Tác vụ nền không mở được thư mục nhật ký {ten} nên không canh được vòng lặp log ở đó. "
                              "Đây không phải lỗi OneDrive. Chỉ báo một lần.", "ĐĨA / ONEDRIVE — canh chưa đủ"):
            da_bao += chua
    return da_bao


def tao_plist(python: str, tep: Path) -> bytes:
    return plistlib.dumps({
        "Label": NHAN_LAUNCHD,
        "ProgramArguments": [python, str(tep), "--im-khi-on", "--thong-bao"],
        "StartInterval": 300,
        "RunAtLoad": True,
        "StandardOutPath": os.devnull,
        "StandardErrorPath": os.devnull,
        "ProcessType": "Background",
    })


def cai_launchd(ap_dung: bool, go: bool) -> int:
    if sys.platform != "darwin":
        print("⚪ --cai-launchd chỉ cho macOS. Windows: tạo tác vụ Task Scheduler chạy "
              f"`python {Path(__file__).name} --im-khi-on` mỗi 5 phút (chưa tự động hoá).")
        return 3
    duong = Path.home() / "Library" / "LaunchAgents" / f"{NHAN_LAUNCHD}.plist"
    lay_uid = getattr(os, "getuid", None)   # API chỉ-POSIX (CLAUDE.md §0.9): Windows không có — test vá sys.platform vẫn không sập
    if lay_uid is None:
        print("⚪ Không lấy được uid người dùng (nền tảng không phải POSIX) — không cài launchd.")
        return 3
    dich = f"gui/{lay_uid()}"
    if go:
        print(f"{'GỠ' if ap_dung else 'CHẠY KHÔ gỡ'}: launchctl bootout {dich}/{NHAN_LAUNCHD} + xoá {duong}")
        if ap_dung:
            subprocess.run(["launchctl", "bootout", f"{dich}/{NHAN_LAUNCHD}"], capture_output=True)
            duong.unlink(missing_ok=True)
        else:
            print("(chạy khô — thêm --ap-dung để gỡ thật)")
        return 0
    noi_dung = tao_plist(sys.executable, Path(__file__).resolve())
    print(f"{'CÀI' if ap_dung else 'CHẠY KHÔ cài'} agent nền {NHAN_LAUNCHD} (mỗi 300 giây; chỉ ĐO và báo, không xoá gì):")
    print(f"  tệp: {duong}\n  python: {sys.executable}\n  tool: {Path(__file__).resolve()}")
    if not ap_dung:
        print("(chạy khô — thêm --ap-dung để cài; gỡ: --go-launchd --ap-dung)")
        return 0
    duong.parent.mkdir(parents=True, exist_ok=True)
    duong.write_bytes(noi_dung)
    subprocess.run(["launchctl", "bootout", f"{dich}/{NHAN_LAUNCHD}"], capture_output=True)
    r = subprocess.run(["launchctl", "bootstrap", dich, str(duong)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(f"✗ launchctl bootstrap lỗi (mã {r.returncode}): {(r.stderr or '').strip()[:200]}")
        return 2
    print("✓ Đã cài và nạp. Kiểm: launchctl print " + f"{dich}/{NHAN_LAUNCHD}")
    return 0


# ---- NHỊP NỀN KẾT NỐI EndNote · Obsidian (09/12/2026) ----------------------------------------------------------------
# VÌ SAO Ở ĐÂY. KN-07 (§6.6) đòi đường làm mới phủ CẢ khoảng giữa các phiên, không gắn với «phiên mới mở». Các đường hiện có đều
# theo SỰ KIỆN (mở phiên · nhả khoá ghi EndNote · ghi sổ rút bài · hòm việc làm mới · bước ⑩ bộ năm) ⇒ phiên dài không có sự kiện
# thì ảnh chụp đối chiếu ba nơi quá hạn 6 giờ (đo thật: 11 giờ ngày 05/12, 7 giờ ngày 09/12) và sửa TAY trong EndNote/dashboard chỉ
# được bắt ở lần kích hoạt kế tiếp. Agent launchd này đã chạy mỗi 5 phút (không tốn token, không cần phiên Claude) ⇒ là nhịp tim
# rẻ nhất có sẵn. Mỗi nhịp CHỈ ĐỌC/làm mới bản sao: `doi_chieu_ba_noi.can_phong_lai` (so vân tay, ~0,01 giây) ⇒ `phong_nen()`
# (đo chỉ-đọc EndNote; nội dung mới ⇒ tự làm mới vault) + `xuat_obsidian.py --phong-nen` (tự so vân tay, tươi thì không ghi gì).
# KHÔNG ghi EndNote (KN-08: ghi EndNote chỉ phiên có người), không gọi API, không xoá.
# THẨM QUYỀN: thêm một nhịp nền là cài đặt lịch nền (TQ-09) ⇒ TẮT mặc định; chỉ bật khi `sync/nhip-nen-ket-noi.json` có
# `"bat": true` kèm lời duyệt nguyên văn của bác sĩ. Đĩa/OneDrive chưa 🟢 ⇒ nhường (không thêm tải khi OneDrive đang kẹt).
# Mức THIEU (27/12/2026) vẫn chạy: phần đo được đều ổn, chỉ thiếu quyền mở một thư mục log. Tác vụ nền thiếu quyền đó ở MỌI lượt, nên đòi
# đúng 🟢 thì nhịp này dừng hẳn từ ngày công cụ biết nói thật là mình đo thiếu.
# Không bao giờ ném, không đổi mã thoát của bộ canh đĩa; lỗi ghi vào state `nhip_ket_noi.loi` (KN-09). Tắt khẩn: EBM_KHONG_NHIP_KET_NOI=1.
TEP_NHIP = REPO / "sync" / "nhip-nen-ket-noi.json"
CHU_KY_MAC_DINH_PHUT = 30
CHU_KY_TOI_THIEU_PHUT, CHU_KY_TOI_DA_PHUT = 15, 360
MUC_CHAY_NHIP = ("XANH", "THIEU")


def doc_cau_hinh_nhip(tep: Path | None = None) -> dict:
    """Cấu hình nhịp nền. Vắng ⇒ tắt (chưa bật ≠ hỏng). Hỏng/sai khuôn ⇒ tắt + `loi` nói «hỏng» (KN-09: không báo «chưa cấu hình»).
    `chu_ky_phut` ngoài [15, 360] hay không phải số nguyên ⇒ về mặc định 30."""
    tep = tep or TEP_NHIP
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"bat": False, "chu_ky_phut": CHU_KY_MAC_DINH_PHUT, "loi": None}
    except (OSError, ValueError) as e:
        return {"bat": False, "chu_ky_phut": CHU_KY_MAC_DINH_PHUT, "loi": f"cấu hình nhịp nền HỎNG: {type(e).__name__}"}
    if not isinstance(d, dict) or not isinstance(d.get("bat"), bool):
        return {"bat": False, "chu_ky_phut": CHU_KY_MAC_DINH_PHUT, "loi": "cấu hình nhịp nền HỎNG: thiếu khoá «bat» kiểu đúng/sai"}
    ck = d.get("chu_ky_phut")
    if not isinstance(ck, int) or not (CHU_KY_TOI_THIEU_PHUT <= ck <= CHU_KY_TOI_DA_PHUT):
        ck = CHU_KY_MAC_DINH_PHUT
    return {"bat": d["bat"], "chu_ky_phut": ck, "loi": None}


def _dang_kiem_thu() -> bool:
    return bool(os.environ.get("PYTEST_CURRENT_TEST"))


def _nap_cong_cu(ten: str, tep: str):
    import importlib.util as _ilu
    sp = _ilu.spec_from_file_location(ten, REPO / "tools" / tep)
    m = _ilu.module_from_spec(sp)
    # đăng ký trước khi chạy: công cụ có @dataclass (vd xuat_obsidian) cần sys.modules[tên] — thiếu ⇒ AttributeError lúc nạp
    # (12/12/2026: phép xét máy chủ ghi vault của nhịp nền từng luôn «nhường» vì lỗi này — chốt test_nhip_nen_may_chu_20261212)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


def _chay_nhip_that(spawner=None) -> dict:
    """Một nhịp thật: đối chiếu ba nơi (chỉ khi cần) + kiểm vault Obsidian ở nền. Trả {doi_chieu, obsidian} = đã phóng hay không."""
    dc = _nap_cong_cu("_dcbn_nhip_nen", "doi_chieu_ba_noi.py")
    da_phong_dc = bool(dc.phong_nen()) if dc.can_phong_lai(REPO) else False
    lenh = [sys.executable, str(REPO / "tools" / "xuat_obsidian.py"), "--phong-nen", "--im", "--goc-du-lieu", str(REPO)]
    if spawner is not None:
        spawner(lenh)
    else:
        subprocess.Popen(lenh, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True, cwd=str(REPO))
    return {"doi_chieu": da_phong_dc, "obsidian": True, "du_phong_endnote": _nhip_du_phong_endnote()}


def _nhip_du_phong_endnote() -> bool | str:
    """Phóng lượt chép dự phòng thư viện EndNote khi tới kỳ (24/12/2026, `tools/endnote_vi_tri.py`). True = đã phóng · False = chưa
    tới kỳ hoặc máy chưa khai thư viện · chuỗi «lỗi …» = không đo được (hiện trong state, không làm hỏng hai việc trên)."""
    try:
        evt = _nap_cong_cu("_evt_nhip_nen", "endnote_vi_tri.py")
        if not Path(evt.CAU_HINH).is_file():
            return False
        return bool(evt.phong_nen()) if evt.do_du_phong()["trang_thai"] in ("toi_ky", "qua_han", "chua_co") else False
    except Exception as e:  # noqa: BLE001 — nhịp phụ: nói ra, không chặn nhịp chính
        return f"lỗi {type(e).__name__}: {str(e)[:120]}"


# MÁY CHỦ GHI VAULT (12/12/2026, nhóm B — bác sĩ: «Làm cả A đến F»): vault Obsidian nằm trong OneDrive ⇒ nhịp nền CHỈ có hiệu lực trên
# máy chủ ghi vault khai ở `.ebm-vault-may-chu.json` (cơ chế nhóm A, `tools/obsidian_may_chu.py`). Máy khác — kể cả khi vault dùng
# chung mà CHƯA khai máy chủ — NHƯỜNG (trạng thái `nhuong_khong_phai_may_chu`, nói rõ lý do). Vault cục bộ (không dùng chung) hoặc
# chưa bật Obsidian ⇒ không cần máy chủ. Cờ `EBM_VAULT_MAY_CHU=tat` ⇒ bỏ phép xét (như mọi đường ghi vault).
TRANG_THAI_MAY_CHU_DUOC_CHAY = ("may_chu", "khong_can", "tat")


def _xet_may_chu_that() -> tuple[bool, str]:
    """(được chạy nhịp, lý do) theo phán quyết máy chủ của `xuat_obsidian.xet_may_chu`. Không nạp được ⇒ NHƯỜNG (đóng theo mặc định)."""
    try:
        xo = _nap_cong_cu("_xuat_obsidian_nhip", "xuat_obsidian.py")
        vault = xo.vault_mac_dinh()
        if not Path(vault).is_dir():
            return True, "chưa bật Obsidian"
        kq = xo.xet_may_chu(vault)
    except Exception as e:  # noqa: BLE001 — không xét được ⇒ nhường, nói rõ
        return False, f"không xét được máy chủ ghi vault ({type(e).__name__})"
    if kq is None:
        return False, "không nạp được tools/obsidian_may_chu.py"
    if kq.trang_thai in TRANG_THAI_MAY_CHU_DUOC_CHAY:
        return True, kq.trang_thai
    return False, f"{kq.trang_thai}: {kq.thong_diep.lstrip('⚠✗ ')[:200]}"


def nhip_ket_noi(muc: str, st: dict, bay_gio: float, cau_hinh: dict | None = None, chay=None, may_chu=None) -> dict | None:
    """Quyết định + chạy MỘT nhịp nền kết nối. Trả bản ghi state mới (`nhip_ket_noi`) hoặc None = giữ nguyên bản cũ.

    Thứ tự rào: công tắc khẩn → cấu hình (tắt/hỏng) → đĩa/OneDrive chưa 🟢 ⇒ nhường → chưa tới chu kỳ ⇒ giữ → không phải MÁY CHỦ ghi
    vault ⇒ nhường (`may_chu` tiêm được; dưới pytest không tiêm ⇒ không xét thật) → dưới pytest không có `chay` tiêm vào ⇒ không chạy
    thật. Lỗi bất kỳ của nhịp ⇒ ghi `loi`, KHÔNG ném."""
    cu = st.get("nhip_ket_noi") if isinstance(st.get("nhip_ket_noi"), dict) else {}
    if os.environ.get("EBM_KHONG_NHIP_KET_NOI") == "1":
        return {**cu, "trang_thai": "tat_khan"}
    ch = cau_hinh if cau_hinh is not None else doc_cau_hinh_nhip()
    if ch.get("loi"):
        return {**cu, "trang_thai": "cau_hinh_hong", "loi": ch["loi"]}
    if not ch.get("bat"):
        return {**cu, "trang_thai": "chua_bat"}
    if muc not in MUC_CHAY_NHIP:
        return {**cu, "trang_thai": "nhuong_dia_chua_xanh"}
    luc_cu = cu.get("luc")
    if isinstance(luc_cu, (int, float)) and 0 <= bay_gio - luc_cu < ch["chu_ky_phut"] * 60:
        return None
    if may_chu is None and not _dang_kiem_thu():
        may_chu = _xet_may_chu_that
    if may_chu is not None:
        try:
            duoc, ly_do = may_chu()
        except Exception as e:  # noqa: BLE001
            duoc, ly_do = False, f"không xét được máy chủ ghi vault ({type(e).__name__})"
        if not duoc:
            return {**cu, "trang_thai": "nhuong_khong_phai_may_chu", "ly_do": ly_do}
    if chay is None:
        if _dang_kiem_thu():
            return {**cu, "trang_thai": "bo_qua_kiem_thu"}
        chay = _chay_nhip_that
    try:
        kq = chay()
        return {"luc": bay_gio, "trang_thai": "da_chay", "ket_qua": kq if isinstance(kq, dict) else {}, "loi": None}
    except Exception as e:  # noqa: BLE001 — nhịp phụ không bao giờ làm hỏng bộ canh đĩa
        return {"luc": bay_gio, "trang_thai": "loi", "ket_qua": {}, "loi": f"{type(e).__name__}: {str(e)[:200]}"}


# LỊCH SỬ NHỊP + ĐỘ ĐỀU 24 GIỜ (13/12/2026): state chỉ giữ nhịp CUỐI ⇒ không đo được nhịp có đều không (đo 13/12: chỉ thấy lượt
# 06:55). Giữ một hàng giới hạn các lượt THỰC CHẠY (`da_chay`/`loi`, mỗi lượt một mốc `luc`) trong `lich_su_nhip`; lượt nhường/giữ
# không ghi (máy khác nhường mỗi 5 phút sẽ làm hàng đầy rác). Độ đều đo trên cửa sổ 24 giờ, ngưỡng = hạn ảnh chụp đối chiếu ba nơi
# (6 giờ, `doi_chieu_ba_noi.HAN_ANH_CHUP_GIO`) — chuẩn KN-07 đang dùng. Laptop ngủ cũng sinh khoảng hở: con số được BÁO nguyên văn,
# không đoán nguyên nhân. Lịch sử chưa phủ đủ 24 giờ ⇒ ⚪ «chưa đo được» (≠ có vấn đề, ≠ ổn).
LICH_SU_NHIP_TOI_DA = 200                 # ≈ 4 ngày ở chu kỳ 30 phút
CUA_SO_DEU_GIO = 24
HAN_KHOANG_HO_GIO = 6
TRANG_THAI_CO_CHAY = ("da_chay", "loi")


def ghep_lich_su_nhip(cu, nhip: dict | None, toi_da: int = LICH_SU_NHIP_TOI_DA) -> list[dict]:
    """Hàm THUẦN: thêm lượt nhịp `nhip` vào hàng lịch sử nếu là lượt thực chạy có mốc `luc` MỚI; cắt còn `toi_da` lượt cuối.
    Lịch sử hỏng (không phải list, phần tử sai kiểu) ⇒ bỏ phần hỏng, giữ phần hợp lệ."""
    ds = [x for x in (cu if isinstance(cu, list) else []) if isinstance(x, dict) and isinstance(x.get("luc"), (int, float))]
    if isinstance(nhip, dict) and nhip.get("trang_thai") in TRANG_THAI_CO_CHAY and isinstance(nhip.get("luc"), (int, float)):
        if not ds or nhip["luc"] > ds[-1]["luc"]:
            ds.append({"luc": nhip["luc"], "trang_thai": nhip["trang_thai"]})
    return ds[-toi_da:]


def do_deu_nhip(lich_su, bay_gio: float, chu_ky_phut: int = CHU_KY_MAC_DINH_PHUT, cua_so_gio: int = CUA_SO_DEU_GIO,
                han_gio: int = HAN_KHOANG_HO_GIO) -> dict:
    """Hàm THUẦN: độ đều của nhịp trong `cua_so_gio` giờ trước `bay_gio`.
    Trả {muc: XANH|VANG|KHONG_DO, so_luot, ky_vong, so_loi, khoang_ho_lon_nhat_phut, khoang_ho_qua_han: [(từ, đến)], phu_du, ly_do}.
    Khoảng hở tính giữa hai lượt liên tiếp và từ lượt cuối tới `bay_gio`. Lịch sử chưa phủ đủ cửa sổ ⇒ KHONG_DO."""
    ds = sorted(x["luc"] for x in (lich_su if isinstance(lich_su, list) else [])
                if isinstance(x, dict) and isinstance(x.get("luc"), (int, float)))
    loi = sum(1 for x in (lich_su if isinstance(lich_su, list) else []) if isinstance(x, dict) and x.get("trang_thai") == "loi"
              and isinstance(x.get("luc"), (int, float)) and x["luc"] >= bay_gio - cua_so_gio * 3600)
    dau = bay_gio - cua_so_gio * 3600
    trong = [t for t in ds if dau <= t <= bay_gio]
    ky_vong = int(cua_so_gio * 60 // max(1, chu_ky_phut))
    kq = {"muc": "KHONG_DO", "so_luot": len(trong), "ky_vong": ky_vong, "so_loi": loi, "khoang_ho_lon_nhat_phut": None,
          "khoang_ho_qua_han": [], "phu_du": bool(ds) and ds[0] <= dau, "ly_do": ""}
    if not kq["phu_du"]:
        kq["ly_do"] = ("chưa có lượt nào trong lịch sử" if not ds else
                       "lịch sử mới phủ %.1f giờ (< %d giờ)" % ((bay_gio - ds[0]) / 3600, cua_so_gio))
        return kq
    truoc = [t for t in ds if t < dau]
    moc = ([truoc[-1]] if truoc else []) + trong + [bay_gio]
    khoang = [(moc[i], moc[i + 1]) for i in range(len(moc) - 1)]
    lon = max((b - a for a, b in khoang), default=0.0)
    kq["khoang_ho_lon_nhat_phut"] = round(lon / 60)
    kq["khoang_ho_qua_han"] = [(a, b) for a, b in khoang if b - a > han_gio * 3600]
    if kq["khoang_ho_qua_han"] or loi:
        kq["muc"] = "VANG"
        kq["ly_do"] = "; ".join(filter(None, [
            ("%d khoảng hở > %d giờ (lớn nhất %d phút)" % (len(kq["khoang_ho_qua_han"]), han_gio, kq["khoang_ho_lon_nhat_phut"]))
            if kq["khoang_ho_qua_han"] else "",
            ("%d lượt lỗi" % loi) if loi else ""]))
    else:
        kq["muc"] = "XANH"
    return kq


def in_do_deu_nhip(st: dict, bay_gio: float, cau_hinh: dict | None = None) -> int:
    """In phép đo độ đều 24 giờ cho bác sĩ. Mã 0 = 🟢 · 1 = 🟡 · 3 = ⚪ chưa đo được."""
    ch = cau_hinh if cau_hinh is not None else doc_cau_hinh_nhip()
    kq = do_deu_nhip(st.get("lich_su_nhip"), bay_gio, ch.get("chu_ky_phut") or CHU_KY_MAC_DINH_PHUT)
    bieu = {"XANH": "🟢", "VANG": "🟡", "KHONG_DO": "⚪"}[kq["muc"]]
    gio = lambda t: datetime.fromtimestamp(t, tz=timezone.utc).astimezone().strftime("%d/%m %H:%M")  # noqa: E731
    print(f"{bieu} NHỊP NỀN KẾT NỐI — {CUA_SO_DEU_GIO} giờ qua: {kq['so_luot']} lượt chạy (kỳ vọng ≈ {kq['ky_vong']} nếu máy thức "
          f"liên tục, chu kỳ {ch.get('chu_ky_phut')} phút) · {kq['so_loi']} lỗi"
          + (f" · khoảng hở lớn nhất {kq['khoang_ho_lon_nhat_phut']} phút" if kq["khoang_ho_lon_nhat_phut"] is not None else ""))
    if kq["muc"] == "KHONG_DO":
        print(f"   ⚪ chưa đo được: {kq['ly_do']} — KHÔNG có nghĩa là nhịp hỏng.")
    for a, b in kq["khoang_ho_qua_han"][:10]:
        print(f"   🟡 hở {gio(a)} → {gio(b)} ({(b - a) / 3600:.1f} giờ > hạn ảnh chụp {HAN_KHOANG_HO_GIO} giờ; máy ngủ/tắt cũng gây hở)")
    print("   Ngưỡng = hạn ảnh chụp đối chiếu ba nơi (6 giờ). Cần bác sĩ kiểm chứng.")
    return {"XANH": 0, "VANG": 1, "KHONG_DO": 3}[kq["muc"]]


def mo_ta_log(mau: dict) -> str:
    """Cụm số đo log để in — chỉ nói số của phần mở được, không in 0 thay cho phần không đo được."""
    if not mau.get("co_log"):
        return "không thấy log"
    if mau.get("log_byte") is None:
        return "log KHÔNG đo được"
    return f"log {mau['log_byte'] / MIB:.0f} MB/{mau['log_tep']} tệp" + (" (chỉ phần mở được)" if khong_mo_duoc(mau) else "")


def main(argv: list[str] | None = None) -> int:
    for luong in (sys.stdout, sys.stderr):
        try:
            if "utf" not in (getattr(luong, "encoding", "") or "").lower() and hasattr(luong, "reconfigure"):
                luong.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Canh đĩa + log OneDrive (chỉ đo và báo)")
    ap.add_argument("--im-khi-on", action="store_true", help="im lặng khi 🟢")
    ap.add_argument("--thong-bao", action="store_true", help="(tác vụ nền) thông báo hệ thống macOS khi 🔴 (chống lặp) và một lần khi không mở được thư mục log")
    ap.add_argument("--cai-launchd", action="store_true", help="in/cài agent launchd chạy mỗi 5 phút (macOS)")
    ap.add_argument("--go-launchd", action="store_true", help="in/gỡ agent launchd")
    ap.add_argument("--ap-dung", action="store_true", help="với --cai-launchd/--go-launchd: làm thật (mặc định chạy khô)")
    ap.add_argument("--do-nhip", action="store_true", help="CHỈ ĐỌC: đo độ đều nhịp nền kết nối 24 giờ qua từ lịch sử (không đo đĩa)")
    a = ap.parse_args(argv)
    if a.cai_launchd or a.go_launchd:
        return cai_launchd(a.ap_dung, a.go_launchd)
    if a.do_nhip:
        return in_do_deu_nhip(doc_state(), time.time())
    st = doc_state()
    mau = do_mau()
    muc, ly_do = phan_loai(mau, mau_truoc(st))
    da_bao = st.get("thieu_da_bao")
    moi = {"mau": mau, "muc": muc, "ly_do": ly_do, "moc_log": cap_nhat_moc(st.get("moc_log"), mau),
           "thong_bao_luc": st.get("thong_bao_luc", 0), "thieu_da_bao": da_bao if isinstance(da_bao, list) else []}
    if a.thong_bao and can_thong_bao(muc, st, mau["t"]) and thong_bao_he_thong("; ".join(ly_do)):
        moi["thong_bao_luc"] = mau["t"]
    if a.thong_bao:
        moi["thieu_da_bao"] = bao_thieu_mot_lan(mau, muc, moi["thieu_da_bao"])
    nhip = nhip_ket_noi(muc, st, mau["t"])
    if nhip is None:
        nhip = st.get("nhip_ket_noi")
    if isinstance(nhip, dict):
        moi["nhip_ket_noi"] = nhip
    moi["lich_su_nhip"] = ghep_lich_su_nhip(st.get("lich_su_nhip"), nhip)
    try:
        ghi_state(moi)
    except OSError as e:
        print(f"⚠ không ghi được state: {e}", file=sys.stderr)
    ma = {"XANH": 0, "VANG": 1, "DO": 2, "THIEU": 3, "KHONG_DO": 3}[muc]
    if muc == "XANH" and a.im_khi_on:
        return 0
    bieu = {"XANH": "🟢", "VANG": "🟡", "DO": "🔴", "THIEU": "⚪", "KHONG_DO": "⚪"}[muc]
    luc = datetime.fromtimestamp(mau["t"], tz=timezone.utc).astimezone().strftime("%H:%M")
    trong = "?" if mau["dia_trong"] is None else f"{mau['dia_trong'] / GIB:.0f}"
    print(f"{bieu} ĐĨA/ONEDRIVE {luc}: trống {trong} GiB · {mo_ta_log(mau)}" + (f" — {'; '.join(ly_do)}" if ly_do else ""))
    nen_thieu = [k for k in moi["thieu_da_bao"] if k not in khong_mo_duoc(mau)]
    if nen_thieu and not a.im_khi_on:
        print(f"   ⚪ Tác vụ nền 5 phút không mở được {', '.join(nen_thieu)}: giữa hai phiên không ai canh ở đó.")
    if muc == "DO":
        print("   → mở menu OneDrive → Sync Issues, xử lý hộp thoại «Remove files from OneDrive?» (KHÔNG bấm Reset). "
              "Công cụ này không xoá gì; xoá log chỉ sau khi vòng lặp dừng và có sự đồng ý của bác sĩ.")
    return ma


if __name__ == "__main__":
    sys.exit(main())
