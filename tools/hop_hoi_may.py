#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hop_hoi_may.py — hỏi NGƯỜI đang ở máy bằng hộp của hệ điều hành (bác sĩ 28/12/2026: «Tất cả phải được thực hiện chi tiết trên bản đồ 3D
và thực hiện các tác vụ trên đó»). Dùng bởi `ban_do_3d_bac_si.py` và `ky_mot_lan.py`, không chạy riêng.

Vì sao phải là hộp của máy: trang bản đồ do trình duyệt gửi lên, mà agent trên máy này về nguyên tắc cũng gọi được máy chủ của trang. Hộp hiện
trên màn hình thì chỉ người ngồi ở máy (hoặc điều khiển máy từ xa) mới bấm, mới gõ được. Ba cách hỏi:
  - `bam`: một nút đồng ý, một nút thôi; Enter hay bỏ đi là không đồng ý.
  - `go`: gõ chữ vào ô; `che` thì chữ gõ hiện thành chấm, dùng cho mật khẩu khoá.
  - `chay_hoi_qua_hop`: công cụ vốn hỏi ở cửa sổ lệnh thì mỗi câu nó hỏi thành một hộp. Chữ gõ đi thẳng vào công cụ, không ghi lại ở đâu.
Đóng hộp, hết giờ, máy không hiện được hộp ⇒ coi như KHÔNG đồng ý."""
from __future__ import annotations

import codecs
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Callable, List, Optional

TIEU_DE = "Bản đồ hệ nghiên cứu"
CHO_GO = 900  # giây chờ người gõ; hết giờ là không ghi
TRAN_CHU = 1500  # chữ của một hộp: dài hơn thì hộp cao quá màn hình, người bấm không đọc hết
YEN = 0.5  # giây công cụ im sau một câu hỏi dở dòng thì coi là đang đợi trả lời
HOI_MAI = 6  # người đã đóng hộp mà công cụ còn hỏi thêm chừng này câu thì ngắt: nó đang quay vòng, không ai trả lời
_MA_MAU = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
_HOI = re.compile(r"[:?>»]\s*$")


class KhongCoHop(RuntimeError):
    """Máy này không hiện được hộp hỏi: không hỏi được, không phải người đã từ chối."""


def _mac(dong: List[str], tham_so: List[str], cho: int) -> "subprocess.CompletedProcess[str]":
    """Lời hỏi đi bằng tham số, không ghép vào mã AppleScript: chữ trong hồ sơ không thành lệnh được."""
    return subprocess.run(["osascript", *(x for d in dong for x in ("-e", d)), *tham_so], capture_output=True, text=True, encoding="utf-8", timeout=cho + 20)


def bam(chu: str, dong_y: str, khong: str, cho: int) -> bool:
    """Hộp hai nút. True chỉ khi có người bấm nút đồng ý; bấm thôi, hết giờ, máy không có hộp ⇒ False."""
    try:
        if sys.platform == "darwin":
            r = _mac(["on run a", "tell current application to activate",
                      "display dialog (item 1 of a) with title (item 2 of a) buttons {item 3 of a, item 4 of a} default button 1 cancel button 1 "
                      "with icon caution giving up after (item 5 of a as integer)", "end run"], [chu, TIEU_DE, khong, dong_y, str(cho)], cho)
            ra = unicodedata.normalize("NFC", r.stdout)
            return r.returncode == 0 and f"button returned:{dong_y}" in ra and "gave up:false" in ra
        if os.name == "nt":
            ps = ("Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.MessageBox]::Show($env:EBM_HOI, 'Ban do he nghien cuu', "
                  "'YesNo', 'Warning', 'Button2', 'DefaultDesktopOnly')")
            r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=cho, env={**os.environ, "EBM_HOI": f"{chu}\n\nYes: {dong_y}. No: {khong}."})
            return r.returncode == 0 and r.stdout.strip() == "Yes"
    except (OSError, subprocess.SubprocessError):
        pass
    return False


def go(chu: str, dong_y: str = "Tiếp tục", khong: str = "Thôi", cho: int = CHO_GO, che: bool = False) -> Optional[str]:
    """Hộp có ô gõ chữ. Trả đúng chữ người vừa gõ; bấm «Thôi» hay hết giờ ⇒ None. Máy không hiện được hộp ⇒ `KhongCoHop`."""
    if sys.platform != "darwin":
        raise KhongCoHop("máy này không hiện được hộp gõ chữ")
    ma = ["on run a", "tell current application to activate",
          "set r to display dialog (item 1 of a) with title (item 2 of a) default answer \"\" buttons {item 3 of a, item 4 of a} default button 2 "
          f"cancel button 1 with icon caution giving up after (item 5 of a as integer){' with hidden answer' if che else ''}",
          'if gave up of r then return "HET-GIO"', 'return "CHU:" & (text returned of r)', "end run"]
    try:
        r = _mac(ma, [chu[-TRAN_CHU:], TIEU_DE, khong, dong_y, str(cho)], cho)
    except (OSError, subprocess.SubprocessError) as e:
        raise KhongCoHop(type(e).__name__) from e
    ra = unicodedata.normalize("NFC", r.stdout).removesuffix("\n")
    if r.returncode == 0 and ra.startswith("CHU:"):
        return ra[4:]
    if ra == "HET-GIO" or "-128" in r.stderr:  # -128: người bấm nút thôi
        return None
    raise KhongCoHop(" ".join(r.stderr.split())[-200:] or f"mã {r.returncode}")


def chay_hoi_qua_hop(lenh: List[str], cwd: Path, hoi: Callable[[str, bool], Optional[str]], in_ra: Callable[[str], None]) -> int:
    """Chạy một công cụ vốn hỏi người ở cửa sổ lệnh; mỗi câu nó dừng lại hỏi thì gọi `hoi(câu, che chữ)`. Mọi chốt của công cụ giữ nguyên.

    `hoi` trả None (đóng hộp, hết giờ) ⇒ công cụ nhận hết đường nhập ở câu đó và mọi câu sau, tức là không được trả lời. Mã trả là mã của công cụ."""
    import pty
    import select
    import termios
    chinh, phu = pty.openpty()
    try:
        p = subprocess.Popen(lenh, cwd=cwd, stdin=phu, stdout=phu, stderr=phu, start_new_session=True, close_fds=True,
                             env={**os.environ, "PYTHONUTF8": "1", "TERM": "dumb", "COLUMNS": "200"})
    finally:
        os.close(phu)
    giai, cau, thoi, vong = codecs.getincrementaldecoder("utf-8")("replace"), "", False, 0  # chữ có dấu bị cắt giữa hai lần đọc vẫn ghép đúng
    try:
        while True:
            if select.select([chinh], [], [], YEN)[0]:
                try:
                    moi = os.read(chinh, 65536)
                except OSError:  # Linux báo lỗi, macOS trả rỗng khi công cụ đã đóng cửa sổ
                    moi = b""
                if not moi:
                    break
                chu = _MA_MAU.sub("", giai.decode(moi)).replace("\r\n", "\n").replace("\r", "\n")
                in_ra(chu)
                cau += chu
                continue
            if p.poll() is not None:
                break
            if not cau.strip() or cau.endswith("\n") or not _HOI.search(cau):
                continue  # đang tính, chưa hỏi gì
            che = not termios.tcgetattr(chinh)[3] & termios.ECHO
            tl = None if thoi else hoi(cau.strip()[-TRAN_CHU:], che)
            thoi = thoi or tl is None
            vong += thoi
            if vong > HOI_MAI:
                p.terminate()
            os.write(chinh, b"\x04" if thoi else tl.replace("\n", " ").encode("utf-8") + b"\n")
            cau = ""
        return p.wait(timeout=30)
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
        os.close(chinh)
