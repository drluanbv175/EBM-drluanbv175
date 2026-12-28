#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ban_do_3d_thuong_truc.py — bản đồ 3D luôn chạy và luôn đúng bản mới (bác sĩ 28/12/2026: «ghim bản đồ vào Chrome và đảm bảo bản đồ luôn được cập
nhật»). Dùng chung cho các bản đồ, không chạy riêng.

Trước đó bản đồ chỉ sống khi có người bấm nút mở: khởi động lại máy là thẻ đã ghim báo lỗi, còn mã mới gộp thì phải tắt đi mở lại mới có. Nay:
  - KHỞI ĐỘNG CÙNG MÁY: một tác vụ launchd của người dùng mở máy chủ khi đăng nhập và mở lại nếu nó tắt. Đổi thứ máy tự chạy là việc của bác sĩ: bấm công
    tắc trên bản đồ rồi đồng ý ở hộp của máy (`dat_tu_mo`), hoặc tự chạy `cai_launchd` (chạy thử mặc định, `--ap-dung` mới làm).
  - TỰ LẤY BẢN MỚI: mã đang nạp khác bản trên đĩa thì máy chủ tự mở lại bằng bản mới, cùng địa chỉ (`canh_ma`). Không bao giờ làm giữa lúc đang ghi lời xác
    thực, agent đang chạy hay hộp của máy đang chờ bấm; bản mới không chạy được thì giữ bản đang chạy.
  - TRANG THEO KỊP: trang mang dấu của bản đã phát (`ban`), thấy dấu ở máy chủ đổi thì tự tải lại khi bác sĩ không gõ dở."""
from __future__ import annotations

import hashlib
import os
import plistlib
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

THU_MUC_NHAT_KY = Path.home() / ".ebm-logs"  # ngoài OneDrive
BIEN_MA_PHIEN = "EBM_BAN_DO_MA_PHIEN"
DUONG_LENH = ("{nha}/.local/bin", "/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin", "/usr/sbin", "/sbin")

# ── Dấu của mã ───────────────────────────────────────────────────────────────────────────────────────────────────────
_DA_BAM: Dict[str, Tuple[Tuple[int, int], str]] = {}


def bam_tep(tep: Iterable[Path]) -> str:
    """Dấu theo NỘI DUNG: OneDrive chạm giờ sửa tệp thì không coi là đổi. Chỉ đọc lại nội dung khi cỡ hoặc giờ sửa khác lần trước."""
    h = hashlib.sha256()
    for p in sorted({str(x) for x in tep}):
        try:
            st = os.stat(p)
            moc = (st.st_size, st.st_mtime_ns)
            if _DA_BAM.get(p, (None, ""))[0] != moc:
                _DA_BAM[p] = (moc, hashlib.sha256(Path(p).read_bytes()).hexdigest())
            h.update(f"{p}\0{_DA_BAM[p][1]}\n".encode("utf-8"))
        except OSError:
            h.update(f"{p}\0?\n".encode("utf-8"))  # tệp mất hoặc đang được thay: khác hẳn «còn nguyên»
    return h.hexdigest()[:16]


def tep_dang_nap(goc: Iterable[Path]) -> List[Path]:
    """Mọi tệp mã tiến trình này đang giữ trong bộ nhớ, nằm dưới các gốc đã cho. Đọc từ chính bộ nạp, nên thêm một mô-đun thì không phải khai thêm."""
    gocs = [g.resolve() for g in goc]
    ra = {Path(f).resolve() for m in list(sys.modules.values()) for f in [getattr(m, "__file__", None)] if f and str(f).endswith(".py")}
    return sorted(p for p in ra if any(p.is_relative_to(g) for g in gocs))


# ── Tự lấy bản mới ───────────────────────────────────────────────────────────────────────────────────────────────────
def chay_thu(tep: Path, *doi_so: str) -> bool:
    """Bản mới có chạy được không, thử ở tiến trình riêng. Đang kéo dở hay mã hỏng thì trả False, bản đang chạy được giữ nguyên."""
    try:
        return subprocess.run([sys.executable, "-B", str(tep), *doi_so], capture_output=True, stdin=subprocess.DEVNULL, timeout=180).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def canh_ma(may: Any, dung: threading.Event, dau: Callable[[], str], ranh: Callable[[], bool], thu: Callable[[], bool], nhip: float = 20) -> None:
    """Mã đổi, đứng yên một nhịp, chạy thử được và không việc nào đang dở ⇒ dừng máy chủ với cờ `mo_lai`; nơi gọi mở lại bằng `mo_lai()`.

    `may.dang_doi_ban` bật trước khi xét lần cuối: từ lúc đó máy chủ không nhận việc mới, nên không có việc nào vừa bắt đầu đã bị cắt."""
    dang_chay, truoc, hong = dau(), None, None
    while not dung.wait(nhip):
        moi = dau()
        if moi != dang_chay and moi == truoc and moi != hong and ranh():
            if not thu():
                hong = moi  # không thử đi thử lại một bản hỏng; có bản khác nữa thì mới thử
            else:
                may.dang_doi_ban = True
                if ranh() and dau() == moi:
                    may.mo_lai = True
                    may.shutdown()
                    return
                may.dang_doi_ban = False
        truoc = moi


def mo_lai(tep: Path, doi_so: List[str], ma_phien: str = "") -> None:
    """Thay chính tiến trình này bằng bản mới: cùng số tiến trình, cùng địa chỉ, cùng mã phiên, nên trang đang mở vẫn dùng được tới lúc nó tự tải lại."""
    ds = [*(x for x in doi_so if x != "--khong-trinh-duyet"), "--khong-trinh-duyet"]
    if ma_phien:
        os.environ[BIEN_MA_PHIEN] = ma_phien
    os.execv(sys.executable, [sys.executable, "-B", str(tep), *ds])


def ma_phien_truoc() -> str:
    """Mã phiên của bản vừa được thay. Lấy ra là bỏ khỏi môi trường: tiến trình con không mang theo."""
    return os.environ.pop(BIEN_MA_PHIEN, "")


# ── Khởi động cùng máy ───────────────────────────────────────────────────────────────────────────────────────────────
def cong_co_nguoi(cong: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", cong), timeout=2):
            return True
    except OSError:
        return False


def doi_cong_trong(cong: int, nhip: float = 15, ban: Callable[[int], bool] = cong_co_nguoi, ngu: Callable[[float], None] = time.sleep) -> None:
    """Đợi bản mở bằng nút tắt đi rồi mới lên thay. Thoát ngay thì launchd mở lại liên tục, còn chọn địa chỉ khác thì thẻ đã ghim không tìm thấy."""
    while ban(cong):
        ngu(nhip)


def tao_plist(nhan: str, lenh: List[str], nha: Optional[Path] = None) -> bytes:
    """Tác vụ của người dùng: chạy khi đăng nhập có màn hình (phải hiện được hộp xác thực), tắt thì mở lại, không bị hạ mức ưu tiên."""
    nha = nha or Path.home()
    cau_hinh = nha / ".claude-sach"  # cùng thư mục cấu hình Claude với nút mở bản đồ
    return plistlib.dumps({
        "Label": nhan, "ProgramArguments": lenh, "RunAtLoad": True, "KeepAlive": True, "ThrottleInterval": 30,
        "LimitLoadToSessionType": "Aqua", "ProcessType": "Interactive",
        "EnvironmentVariables": {"PATH": ":".join(d.format(nha=nha) for d in DUONG_LENH), "PYTHONUTF8": "1", "LANG": "en_US.UTF-8",
                                 **({"CLAUDE_CONFIG_DIR": str(cau_hinh)} if cau_hinh.is_dir() else {})},
        "StandardOutPath": os.devnull, "StandardErrorPath": str(THU_MUC_NHAT_KY / f"{nhan.rsplit('.', 1)[-1]}.launchd.err")})


def _tep_launchd(nhan: str) -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{nhan}.plist"


def _launchctl(*doi_so: str) -> "subprocess.CompletedProcess[str]":
    return subprocess.run(["launchctl", *doi_so], capture_output=True, text=True, encoding="utf-8", errors="replace", check=False, timeout=30)


def dang_tu_mo(nhan: str) -> Optional[bool]:
    """Lần đăng nhập sau bản đồ có tự mở không. None: máy này không có launchd nên không có công tắc nào để bật."""
    return _tep_launchd(nhan).is_file() if sys.platform == "darwin" else None


def dat_tu_mo(nhan: str, lenh: List[str], bat: bool) -> None:
    """Công tắc trên bản đồ. Không bao giờ gỡ tác vụ đang chạy: nó có thể chính là máy chủ đang trả lời cú bấm này.

    BẬT: ghi tệp; tác vụ chưa nạp thì nạp luôn, nó đợi bản đang mở tắt đi rồi lên thay. TẮT: chỉ xoá tệp, bản đang mở dùng tiếp tới khi đăng xuất."""
    lay_uid, tep = getattr(os, "getuid", None), _tep_launchd(nhan)
    if sys.platform != "darwin" or lay_uid is None:
        raise ValueError("Máy này không có phần tự mở cùng máy. Mở bản đồ bằng nút «Ban Do 3D Nghien Cuu».")
    try:
        if not bat:
            tep.unlink(missing_ok=True)
            return
        cu = tep.read_bytes() if tep.is_file() else None
        for d in (THU_MUC_NHAT_KY, tep.parent):
            d.mkdir(parents=True, exist_ok=True)
        tep.write_bytes(tao_plist(nhan, lenh))
        dich = f"gui/{lay_uid()}"
        if _launchctl("print", f"{dich}/{nhan}").returncode == 0:
            return
        r = _launchctl("bootstrap", dich, str(tep))
        if r.returncode:  # trả lại như cũ: để tệp nằm đó thì công tắc hiện «đang bật» trong khi máy không nhận
            if cu is None:
                tep.unlink(missing_ok=True)
            else:
                tep.write_bytes(cu)
            raise ValueError(f"macOS không nhận phần tự mở ({(r.stderr or '').strip()[:160] or f'mã {r.returncode}'}). Chưa đổi gì.")
    except (OSError, subprocess.SubprocessError) as e:
        raise ValueError(f"Máy chưa đổi được phần tự mở ({type(e).__name__}).") from e


def cai_launchd(nhan: str, lenh: List[str], ap_dung: bool, go: bool = False) -> int:
    """Cài hoặc gỡ. Không có `ap_dung` thì chỉ in ra sẽ làm gì. Cài lại đè bản cũ được."""
    lay_uid = getattr(os, "getuid", None)
    if sys.platform != "darwin" or lay_uid is None:
        print("⚪ Khởi động cùng máy chỉ cài được trên macOS.")
        return 3
    dich, tep = f"gui/{lay_uid()}", _tep_launchd(nhan)

    def go_ra() -> None:
        subprocess.run(["launchctl", "bootout", f"{dich}/{nhan}"], capture_output=True, check=False)
    if go:
        print(f"{'GỠ' if ap_dung else 'CHẠY THỬ, chưa gỡ'}: {nhan}, xoá {tep}")
        if ap_dung:
            go_ra()
            tep.unlink(missing_ok=True)
        return 0
    print(f"{'CÀI' if ap_dung else 'CHẠY THỬ, chưa cài'}: {nhan}\n  tệp: {tep}\n  lệnh: {' '.join(lenh)}\n  gỡ: --go-launchd --ap-dung")
    if not ap_dung:
        return 0
    THU_MUC_NHAT_KY.mkdir(parents=True, exist_ok=True)
    tep.parent.mkdir(parents=True, exist_ok=True)
    go_ra()
    tep.write_bytes(tao_plist(nhan, lenh))
    for lan in range(5):  # bản cũ tắt mất vài giây, trong lúc đó launchd chưa nhận bản mới
        r = subprocess.run(["launchctl", "bootstrap", dich, str(tep)], capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        if r.returncode == 0:
            print(f"✓ Đã cài và đang chạy. Kiểm: launchctl print {dich}/{nhan}")
            return 0
        time.sleep(2)
    print(f"✗ launchd không nhận (mã {r.returncode}): {(r.stderr or '').strip()[:200]}")
    return 2
