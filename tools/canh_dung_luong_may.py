#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CANH DUNG LƯỢNG MÁY + DỌN AN TOÀN — để bác sĩ không phải xử lý tay chuyện «đĩa bị chiếm» nữa (29/11/2026).

VÌ SAO CÓ. Đo thật 29/11: ổ chỉ còn 58 GiB trống dù dữ liệu y khoa chỉ vài GB. Năm nguồn phình LẶNG LẼ, mỗi nguồn từng làm bác sĩ mất cả buổi:
  1. Nhật ký Spotlight của macOS (`~/Library/Metadata/.../PipelineStorage`) — 5,8 GB, phình vì OneDrive/worktree đổi tệp liên tục.
  2. Lịch sử phiên Claude (`~/.claude/projects`) — 10,6 GB; riêng nhật ký tác tử phụ `subagents/` đã 3 GB.
  3. Thư mục giả lập/thử trong `~/.ebm-worktrees` (`gl-*`, `gia-lap-*`…) — mỗi cái 80–200 MB, gom lại > 2 GB.
  4. Thùng rác đầy (dọn xong chỉ chuyển vào Thùng rác mà không ai làm trống).
  5. Mầm gây hộp «Remove files from OneDrive?»: `.git` thật nằm trong OneDrive, worktree phiên Claude nằm trong OneDrive,
     hoặc OneDrive đột nhiên giữ thêm hàng trăm lệnh xoá (dấu hiệu có ai đang xoá hàng loạt thư mục trong OneDrive).

CHÍNH SÁCH DỌN (`--tu-don`) — CHỈ những thứ TÁI SINH ĐƯỢC hoặc không phải dữ liệu y khoa, mọi lần dọn ghi nhật ký:
  · tệp `*.journal` ĐÃ ĐÓNG của Spotlight (> 10 phút, không tiến trình nào đang mở theo `lsof`; không chắc ⇒ KHÔNG xoá);
  · thư mục `subagents/` của phiên Claude KHÔNG hoạt động ≥ 14 ngày (nhật ký tác tử phụ; kết quả của chúng đã nằm trong nhật ký chính);
Thư mục giả lập (`gl-`, `gia-lap`, `tq-gia-lap`, `ci-gia-lap`, tên chứa `-tmp-`) CHỈ ĐẾM VÀ BÁO, KHÔNG tự xoá — bác sĩ 22/12/2026: «Tắt tự xoá giả lập».
Worktree git THẬT thuộc công cụ riêng `tools/don_worktree_tam.py` (gỡ bằng `git worktree remove`) — công cụ này không đụng.
KHÔNG BAO GIỜ đụng: `memory/` (bộ nhớ lâu dài của Claude nằm TRONG `~/.claude/projects`), nhật ký chính `*.jsonl` của phiên, thư mục `_…`
(sao lưu EndNote, bản chạy thử cổng), worktree git (có `.git`), mọi thứ trong OneDrive, Thùng rác (làm trống = xoá vĩnh viễn, của bác sĩ).

    python3 tools/canh_dung_luong_may.py --bao-cao             # đo, in bảng đầy đủ, ghi state (KHÔNG xoá)
    python3 tools/canh_dung_luong_may.py --chay --tu-don       # đo + dọn phần an toàn ở trên (chạy nền)
    python3 tools/canh_dung_luong_may.py --doc                 # (hook SessionStart) đọc kết quả gần nhất < 1 giây, im khi 🟢;
                                                               #  cũ > 6 giờ ⇒ tự phóng lượt `--chay --tu-don` NỀN
Mã thoát: 0 xanh · 1 vàng · 2 đỏ · 3 KHÔNG đo được. «Không đo được» ≠ «ổn»: mục không đo được hiện ⚪, không bao giờ tính xanh.
Chạy được trên Mac lẫn Windows (mục chỉ-macOS tự bỏ qua có khai báo). Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thu_muc_claude import cac_thu_muc  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parent.parent
TEP_STATE = REPO / "state" / "canh-dung-luong-may.json"
TEP_NHAT_KY = REPO / "state" / "canh-dung-luong-may-nhat-ky.jsonl"
# Khoá chống chạy chồng là của TỪNG MÁY ⇒ đặt NGOÀI cây OneDrive (cùng chỗ `tu_khoi_dong.py`); để trong `state/`
# thì OneDrive tải lên rồi thấy tệp bị xoá ⇒ hộp «Remove files from OneDrive?» (29/11/2026).
THU_MUC_KHOA = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
TEP_KHOA = THU_MUC_KHOA / "canh-dung-luong-may.khoa"

GIB = 1024 ** 3
MIB = 1024 ** 2
# Thứ tự XẾP HẠNG khi gộp nhiều mục: xanh < ⚪ < vàng < đỏ. ⚪ (không đo được) KHÔNG bao giờ được tính xanh,
# nhưng cũng không được che một mục 🔴/🟡 thật (bản đầu xếp ⚪ cao nhất ⇒ một mục ⚪ nuốt mất cảnh báo đỏ; test bắt được).
THU_TU = {"xanh": 0, "khong_do": 1, "vang": 2, "do": 3}
BIEU_TUONG = {"xanh": "🟢", "vang": "🟡", "do": "🔴", "khong_do": "⚪"}

NGUONG_DIA_TRONG_GIB = (40, 20)          # (vàng, đỏ): trống DƯỚI ngưỡng
NGUONG_SPOTLIGHT_GIB = (2, 6)            # (vàng, đỏ): lớn HƠN ngưỡng
NGUONG_PHIEN_GIB = (8, 12)
NGUONG_WORKTREE_GIB = (4, 8)
NGUONG_THUNG_RAC_GIB = (3, 10)
NGUONG_GIU_XOA_TANG = (200, 1000)        # số lệnh xoá OneDrive giữ TĂNG THÊM giữa hai mẫu
SO_WORKTREE_TRONG_ONEDRIVE_VANG = 5

TUOI_JOURNAL_PHUT = 10
TUOI_PHIEN_NGAY = 14
TUOI_GIA_LAP_NGAY = 14
HAN_CU_GIAY = 6 * 3600                   # kết quả đo cũ hơn ⇒ hook phóng lượt nền
HAN_KHOA_GIAY = 30 * 60
NGAN_CACH_MAU_GIU_XOA = (300, 6 * 3600)  # chỉ so tốc độ khi hai mẫu cách 5 phút – 6 giờ
MAU_GIA_LAP = re.compile(r"^(gl-|gia-lap|tq-gia-lap|ci-gia-lap)|-tmp-")


# ───────────────────────── tiện ích đo ─────────────────────────
def _byte_tep(st: os.stat_result) -> int:
    """Byte cấp phát thật của một tệp (Windows không có st_blocks ⇒ dùng st_size)."""
    return int(st.st_blocks) * 512 if hasattr(st, "st_blocks") else int(st.st_size)


def dung_luong_thuc(duong: Path, han_chot: float | None = None) -> tuple[int, bool]:
    """Dung lượng ĐĨA THẬT của một cây; trả (byte, đo_đầy_đủ).

    Hai bẫy đã đo thật 29/11: (1) liên kết cứng — Spotlight có 223 tệp nhưng chỉ 69 inode, đếm từng tên làm số phình gấp 4
    (4,5 GiB thay vì 1,1 GiB) ⇒ mỗi inode chỉ tính MỘT lần; (2) `os.walk` nuốt lỗi quyền âm thầm — thư mục không đọc được
    trông như rỗng (xanh giả) ⇒ mọi lỗi duyệt đều hạ đo_đầy_đủ=False. Quá hạn cũng ⇒ False."""
    if not os.path.lexists(duong):
        return 0, True
    if duong.is_file() or duong.is_symlink():
        try:
            return _byte_tep(duong.lstat()), True
        except OSError:
            return 0, False
    tong = 0
    day_du = [True]
    da_dem: set[tuple[int, int]] = set()

    def _loi(_e: OSError) -> None:
        day_du[0] = False

    for goc, _thu_muc, tep in os.walk(duong, followlinks=False, onerror=_loi):
        if han_chot is not None and time.monotonic() > han_chot:
            return tong, False
        for ten in tep:
            try:
                st = os.lstat(os.path.join(goc, ten))
            except OSError:
                day_du[0] = False
                continue
            if st.st_nlink > 1 and st.st_ino:
                khoa = (st.st_dev, st.st_ino)
                if khoa in da_dem:
                    continue
                da_dem.add(khoa)
            tong += _byte_tep(st)
    return tong, day_du[0]


def muc_theo_nguong(gia_tri: float, vang: float, do: float, *, nho_hon_la_xau: bool = False) -> str:
    """🟢/🟡/🔴 theo ngưỡng. nho_hon_la_xau=True cho đại lượng «càng nhỏ càng xấu» (đĩa trống)."""
    if nho_hon_la_xau:
        return "do" if gia_tri < do else ("vang" if gia_tri < vang else "xanh")
    return "do" if gia_tri > do else ("vang" if gia_tri > vang else "xanh")


def moi_nhat_trong_cay(duong: Path) -> float:
    """mtime mới nhất của MỌI tệp trong cây (0 nếu rỗng) — dùng để biết thư mục còn được dùng không."""
    moi = 0.0
    for goc, _thu_muc, tep in os.walk(duong, followlinks=False):
        for ten in tep:
            try:
                moi = max(moi, os.lstat(os.path.join(goc, ten)).st_mtime)
            except OSError:
                continue
    return moi


def tep_dang_mo(duong: Path) -> set[str] | None:
    """Tập đường dẫn tệp đang bị tiến trình nào đó mở trong `duong` (qua lsof). None = KHÔNG biết (⇒ người gọi KHÔNG được xoá)."""
    if sys.platform not in ("darwin", "linux") or shutil.which("lsof") is None:
        return None
    try:
        r = subprocess.run(["lsof", "-F", "n", "+D", str(duong)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode not in (0, 1):
        return None
    return {d[1:] for d in r.stdout.splitlines() if d.startswith("n")}


def ghi_nhat_ky(ban_ghi: dict, tep: Path | None = None) -> None:
    tep = tep or TEP_NHAT_KY
    try:
        tep.parent.mkdir(parents=True, exist_ok=True)
        with tep.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(ban_ghi, ensure_ascii=False) + "\n")
    except OSError:
        pass


# ───────────────────────── các mục dọn (hàm thuần, nhận `home` để kiểm thử) ─────────────────────────
def ung_vien_spotlight(home: Path, bay_gio: float | None = None, dang_mo: set[str] | None = None) -> tuple[list[Path], str | None]:
    """Tệp journal Spotlight ĐÃ ĐÓNG có thể xoá. Trả (danh sách, lý do không dọn được | None)."""
    goc = home / "Library" / "Metadata" / "CoreSpotlight" / "DocumentProcessing" / "PipelineStorage"
    if not goc.is_dir():
        return [], "không có thư mục Spotlight (không phải macOS hoặc chưa tạo)"
    mo = dang_mo if dang_mo is not None else tep_dang_mo(goc)
    if mo is None:
        return [], "không biết tệp nào đang mở (thiếu lsof) ⇒ không xoá"
    bay_gio = bay_gio if bay_gio is not None else time.time()
    kq: list[Path] = []
    for p in goc.rglob("*.journal"):
        try:
            if not p.is_file() or p.is_symlink():
                continue
            if bay_gio - p.lstat().st_mtime < TUOI_JOURNAL_PHUT * 60 or str(p) in mo:
                continue
        except OSError:
            continue
        kq.append(p)
    return kq, None


def ung_vien_subagents(home: Path, bay_gio: float | None = None) -> list[Path]:
    """Thư mục `subagents/` của phiên Claude KHÔNG hoạt động ≥ 14 ngày. Không bao giờ trả `memory/` hay `*.jsonl` chính."""
    goc = home / ".claude" / "projects"
    if not goc.is_dir():
        return []
    bay_gio = bay_gio if bay_gio is not None else time.time()
    han = TUOI_PHIEN_NGAY * 86400
    kq: list[Path] = []
    for du_an in goc.iterdir():
        if not du_an.is_dir():
            continue
        for phien in du_an.iterdir():
            sa = phien / "subagents"
            if phien.name == "memory" or not sa.is_dir() or sa.is_symlink():
                continue
            nhat_ky_chinh = du_an / (phien.name + ".jsonl")
            try:
                if nhat_ky_chinh.exists() and bay_gio - nhat_ky_chinh.stat().st_mtime < han:
                    continue
                if bay_gio - max(moi_nhat_trong_cay(sa), sa.stat().st_mtime) < han:
                    continue
            except OSError:
                continue
            kq.append(sa)
    return kq


def ung_vien_gia_lap(home: Path, bay_gio: float | None = None) -> list[Path]:
    """Thư mục giả lập trong `~/.ebm-worktrees`: tiền tố giả lập, KHÔNG `.git`, mọi tệp ≥ 14 ngày. Thư mục `_…` KHÔNG BAO GIỜ."""
    goc = home / ".ebm-worktrees"
    if not goc.is_dir():
        return []
    bay_gio = bay_gio if bay_gio is not None else time.time()
    han = TUOI_GIA_LAP_NGAY * 86400
    kq: list[Path] = []
    for p in goc.iterdir():
        if p.name.startswith("_") or p.is_symlink() or not p.is_dir() or not MAU_GIA_LAP.search(p.name):
            continue
        if os.path.lexists(p / ".git"):
            continue
        try:
            if bay_gio - max(moi_nhat_trong_cay(p), p.stat().st_mtime) < han:
                continue
        except OSError:
            continue
        kq.append(p)
    return kq


def xoa_danh_sach(duong_dan: list[Path], loai: str, tep_nhat_ky: Path | None = None) -> dict:
    """Xoá từng mục, ghi nhật ký; trả {da_xoa, byte, loi}. Lỗi một mục không dừng cả lô.

    Dung lượng «giải phóng» tính TRƯỚC khi xoá: sau khi xoá tên đầu, số liên kết của tên kia tụt về 1 và mất dấu
    «cùng inode» — tính sau thì liên kết cứng bị đếm đôi (lần chạy thật đầu tiên báo 3,32 GiB trong khi thực giảm ~0,7)."""
    kich_truoc: dict[Path, int] = {}
    da_dem: set[tuple[int, int]] = set()
    for p in duong_dan:
        kich, _ = dung_luong_thuc(p)
        try:
            if p.is_file() and not p.is_symlink():
                st = p.lstat()
                if st.st_nlink > 1 and st.st_ino:
                    khoa = (st.st_dev, st.st_ino)
                    if khoa in da_dem:
                        kich = 0
                    da_dem.add(khoa)
        except OSError:
            pass
        kich_truoc[p] = kich
    da_xoa = 0
    byte = 0
    loi = 0
    for p in duong_dan:
        try:
            if p.is_dir() and not p.is_symlink():
                shutil.rmtree(p)
            else:
                p.unlink()
            da_xoa += 1
            byte += kich_truoc[p]
            ghi_nhat_ky({"luc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "loai": loai, "duong_dan": str(p),
                         "byte": kich_truoc[p]}, tep_nhat_ky)
        except OSError:
            loi += 1
    return {"da_xoa": da_xoa, "byte": byte, "loi": loi}


# ───────────────────────── mầm gây hộp «Remove» (chỉ báo) ─────────────────────────
def goc_onedrive(home: Path) -> Path | None:
    for ung_vien in (home / "Library" / "CloudStorage" / "OneDrive-Personal", home / "OneDrive"):
        if ung_vien.is_dir():
            return ung_vien
    return None


def kiem_rui_ro_onedrive(home: Path, kho: list[Path]) -> dict:
    """🔴 khi `.git` THẬT (thư mục) nằm trong OneDrive; 🟡 khi có ≥ 5 worktree liên kết nằm trong OneDrive."""
    od = goc_onedrive(home)
    if od is None:
        return {"muc": "khong_do", "ghi_chu": "không thấy thư mục OneDrive trên máy này"}
    xau: list[str] = []
    for r in kho:
        g = r / ".git"
        try:
            if g.is_dir() and not g.is_symlink() and od in (g.resolve(), *g.resolve().parents):
                xau.append(f"{r.name}: .git là THƯ MỤC trong OneDrive (git xoá tệp liên tục ⇒ hộp «Remove»); chuyển `.git` ra `~/.ebm-git`")
        except OSError:
            continue
    if xau:
        return {"muc": "do", "ghi_chu": "; ".join(xau)}
    so_wt = 0
    for r in kho:
        wt_dir = r / ".claude" / "worktrees"
        if wt_dir.is_dir():
            so_wt += sum(1 for d in wt_dir.iterdir() if d.is_dir() and not d.name.startswith("."))
    if so_wt >= SO_WORKTREE_TRONG_ONEDRIVE_VANG:
        return {"muc": "vang", "so_worktree": so_wt,
                "ghi_chu": f"{so_wt} thư mục worktree phiên Claude nằm trong OneDrive; lưu trữ phiên cũ trong ứng dụng Claude "
                           "(ứng dụng xoá thư mục ⇒ OneDrive hỏi «Remove»). Phiên MỚI đã đặt ở ~/claude-worktrees."}
    return {"muc": "xanh", "so_worktree": so_wt, "ghi_chu": ".git ngoài OneDrive; ít worktree trong OneDrive"}


def dem_giu_xoa_onedrive(home: Path) -> int | None:
    """Số lệnh xoá OneDrive đang giữ (SafeDelete.db). Đọc BẢN SAO kèm -wal. None = không đọc được."""
    if sys.platform != "darwin":
        return None
    d = home / "Library" / "Application Support" / "OneDrive" / "settings" / "Personal"
    db = d / "SafeDelete.db"
    if not db.is_file():
        return None
    try:
        with tempfile.TemporaryDirectory() as tmp:
            for hau_to in ("", "-wal"):
                nguon = d / ("SafeDelete.db" + hau_to)
                if nguon.is_file():
                    shutil.copyfile(nguon, Path(tmp) / ("sd.db" + hau_to))
            con = sqlite3.connect(f"file:{Path(tmp) / 'sd.db'}?mode=ro", uri=True)
            try:
                return int(con.execute("select count(*) from unvalidated_deletes_displayed_in_ux").fetchone()[0])
            finally:
                con.close()
    except (OSError, sqlite3.Error):
        return None


def danh_gia_toc_do_giu_xoa(truoc: dict | None, nay: int | None, bay_gio: float) -> dict:
    """So mẫu trước/nay: chỉ kết luận khi hai mẫu cách 5 phút – 6 giờ. Tăng nhanh = ai đó đang xoá hàng loạt trong OneDrive."""
    if nay is None:
        return {"muc": "khong_do", "ghi_chu": "không đọc được SafeDelete.db (không phải macOS hoặc OneDrive chưa có)"}
    goc = {"so_giu": nay}
    if not truoc or "so_giu" not in truoc or "luc_epoch" not in truoc:
        return {**goc, "muc": "xanh", "ghi_chu": f"OneDrive giữ {nay} lệnh xoá (mẫu đầu, chưa có tốc độ)"}
    dt = bay_gio - truoc["luc_epoch"]
    if not (NGAN_CACH_MAU_GIU_XOA[0] <= dt <= NGAN_CACH_MAU_GIU_XOA[1]):
        return {**goc, "muc": "xanh", "ghi_chu": f"OneDrive giữ {nay} lệnh xoá (mẫu trước ngoài cửa sổ so tốc độ)", "giu_mau_truoc": True}
    tang = nay - truoc["so_giu"]
    muc = muc_theo_nguong(tang, *NGUONG_GIU_XOA_TANG)
    ghi_chu = f"OneDrive giữ {nay} lệnh xoá ({tang:+d} so với {dt / 60:.0f} phút trước)"
    if muc != "xanh":
        ghi_chu += " — có ai đang xoá hàng loạt thư mục TRONG OneDrive? Dừng; xoá bằng OneDrive web để khỏi hiện hộp «Remove»."
    return {**goc, "muc": muc, "ghi_chu": ghi_chu}


# ───────────────────────── đo toàn bộ ─────────────────────────
def do_tat_ca(home: Path, *, tu_don: bool, truoc: dict | None = None, kho: list[Path] | None = None,
              han_giay: float = 40.0, bay_gio: float | None = None) -> dict:
    """Đo mọi mục; nếu tu_don thì dọn phần an toàn TRƯỚC khi đo lại. Trả bản ghi để ghi state."""
    bay_gio = bay_gio if bay_gio is not None else time.time()
    han_chot = time.monotonic() + han_giay
    kho = kho if kho is not None else [REPO, REPO / "medical-ebm-automation"]
    ket_qua: list[dict] = []
    da_don: list[dict] = []
    truoc_ma = {m["ma"]: m for m in (truoc or {}).get("ket_qua", [])}

    # 1) đĩa trống
    try:
        trong = shutil.disk_usage(home).free / GIB
        ket_qua.append({"ma": "dia_trong", "ten": "Đĩa trống", "gib": round(trong, 1),
                        "muc": muc_theo_nguong(trong, *NGUONG_DIA_TRONG_GIB, nho_hon_la_xau=True),
                        "ghi_chu": f"trống {trong:.1f} GiB (vàng < {NGUONG_DIA_TRONG_GIB[0]}, đỏ < {NGUONG_DIA_TRONG_GIB[1]})"})
    except OSError:
        ket_qua.append({"ma": "dia_trong", "ten": "Đĩa trống", "muc": "khong_do", "ghi_chu": "không đọc được dung lượng đĩa"})

    # 2) Spotlight (macOS)
    sp = home / "Library" / "Metadata" / "CoreSpotlight" / "DocumentProcessing" / "PipelineStorage"
    if sys.platform == "darwin" and sp.is_dir():
        if tu_don:
            ds, ly_do = ung_vien_spotlight(home)
            if ly_do:
                da_don.append({"loai": "spotlight", "bo_qua": ly_do})
            elif ds:
                da_don.append({"loai": "spotlight", **xoa_danh_sach(ds, "spotlight")})
        byte, day_du = dung_luong_thuc(sp, han_chot)
        m = muc_theo_nguong(byte / GIB, *NGUONG_SPOTLIGHT_GIB)
        ket_qua.append({"ma": "spotlight", "ten": "Nhật ký Spotlight (macOS)", "gib": round(byte / GIB, 2),
                        "muc": m if day_du else "khong_do",
                        "ghi_chu": f"{byte / GIB:.2f} GiB{'' if day_du else ' (đo dở)'}; tái sinh được; tự dọn tệp đã đóng khi --tu-don"
                                   + ("; phình lại nhanh = OneDrive/worktree đổi tệp quá nhiều" if m != "xanh" else "")})
    else:
        ket_qua.append({"ma": "spotlight", "ten": "Nhật ký Spotlight (macOS)", "muc": "khong_do", "ghi_chu": "chỉ áp dụng cho macOS có Spotlight"})

    # 3) lịch sử phiên Claude
    cac_pj = [d / "projects" for d in cac_thu_muc(home) if (d / "projects").is_dir()]   # đang dùng + ~/.claude cũ
    if cac_pj:
        if tu_don:
            ds = ung_vien_subagents(home, bay_gio)
            if ds:
                da_don.append({"loai": "subagents", **xoa_danh_sach(ds, "subagents")})
        do_duoc = [dung_luong_thuc(pj, han_chot) for pj in cac_pj]
        byte, day_du = sum(b for b, _ in do_duoc), all(du for _, du in do_duoc)
        m = muc_theo_nguong(byte / GIB, *NGUONG_PHIEN_GIB)
        ket_qua.append({"ma": "phien_claude", "ten": f"Lịch sử phiên Claude ({' + '.join(f'~/{p.parent.name}' for p in cac_pj)})", "gib": round(byte / GIB, 2),
                        "muc": m if day_du else "khong_do",
                        "ghi_chu": f"{byte / GIB:.2f} GiB{'' if day_du else ' (đo dở)'}; memory/ và nhật ký chính được GIỮ; "
                                   + ("lưu trữ/xoá phiên cũ trong ứng dụng Claude để giảm thêm" if m != "xanh" else "ổn")})
    else:
        ket_qua.append({"ma": "phien_claude", "ten": "Lịch sử phiên Claude", "muc": "khong_do", "ghi_chu": "không thấy ~/.claude/projects"})

    # 4) thư mục giả lập
    wt = home / ".ebm-worktrees"
    if wt.is_dir():
        # Bác sĩ 22/12/2026: «Tắt tự xoá giả lập» — kết quả giả lập là dữ liệu của bác sĩ ⇒ chỉ đếm, kể cả khi tu_don.
        so_gia_lap_cu = len(ung_vien_gia_lap(home, bay_gio))
        byte, day_du = dung_luong_thuc(wt, han_chot)
        m = muc_theo_nguong(byte / GIB, *NGUONG_WORKTREE_GIB)
        ket_qua.append({"ma": "worktree_tam", "ten": "Thư mục tạm/giả lập (~/.ebm-worktrees)", "gib": round(byte / GIB, 2),
                        "muc": m if day_du else "khong_do",
                        "ghi_chu": f"{byte / GIB:.2f} GiB{'' if day_du else ' (đo dở)'}; {so_gia_lap_cu} thư mục giả lập ≥ {TUOI_GIA_LAP_NGAY} ngày, máy KHÔNG tự xoá — bác sĩ chọn; "
                                   "thư mục `_…` (sao lưu) và worktree git KHÔNG bao giờ bị xoá tự động (worktree git sạch: `tools/don_worktree_tam.py`)"})
    else:
        ket_qua.append({"ma": "worktree_tam", "ten": "Thư mục tạm/giả lập", "muc": "khong_do", "ghi_chu": "không thấy ~/.ebm-worktrees"})

    # 5) Thùng rác (chỉ báo)
    tr = home / ".Trash"
    if tr.is_dir():
        try:
            byte, day_du = dung_luong_thuc(tr, han_chot)
            m = muc_theo_nguong(byte / GIB, *NGUONG_THUNG_RAC_GIB)
            ket_qua.append({"ma": "thung_rac", "ten": "Thùng rác", "gib": round(byte / GIB, 2), "muc": m if day_du else "khong_do",
                            "ghi_chu": f"{byte / GIB:.2f} GiB; làm trống = xoá vĩnh viễn nên máy KHÔNG tự làm — bác sĩ bấm «Làm trống Thùng rác» khi vàng"})
        except PermissionError:
            ket_qua.append({"ma": "thung_rac", "ten": "Thùng rác", "muc": "khong_do", "ghi_chu": "không có quyền đọc Thùng rác"})
    else:
        ket_qua.append({"ma": "thung_rac", "ten": "Thùng rác", "muc": "khong_do", "ghi_chu": "không thấy thư mục Thùng rác"})

    # 6) mầm gây hộp «Remove»
    ket_qua.append({"ma": "rui_ro_onedrive", "ten": "Mầm hộp «Remove» (git/worktree trong OneDrive)", **kiem_rui_ro_onedrive(home, kho)})
    giu = danh_gia_toc_do_giu_xoa(truoc_ma.get("giu_xoa_onedrive"), dem_giu_xoa_onedrive(home), bay_gio)
    ket_qua.append({"ma": "giu_xoa_onedrive", "ten": "Lệnh xoá OneDrive đang giữ", "luc_epoch": bay_gio, **giu})
    if giu.get("giu_mau_truoc") and truoc_ma.get("giu_xoa_onedrive"):
        ket_qua[-1]["so_giu_mau_truoc"] = truoc_ma["giu_xoa_onedrive"].get("so_giu")

    cao_nhat = max((m["muc"] for m in ket_qua), key=lambda x: THU_TU[x])
    return {"luc": datetime.fromtimestamp(bay_gio, timezone.utc).isoformat(timespec="seconds"), "luc_epoch": bay_gio,
            "muc_cao_nhat": cao_nhat, "tu_don": bool(tu_don), "da_don": da_don, "ket_qua": ket_qua}


def doc_state(tep: Path | None = None) -> dict | None:
    try:
        return json.loads((tep or TEP_STATE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def ghi_state(ban_ghi: dict, tep: Path | None = None) -> None:
    tep = tep or TEP_STATE
    tep.parent.mkdir(parents=True, exist_ok=True)
    tmp = tep.with_suffix(tep.suffix + ".tmp")
    tmp.write_text(json.dumps(ban_ghi, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    os.replace(tmp, tep)


def dang_chay(tep_khoa: Path | None = None, bay_gio: float | None = None) -> bool:
    tep_khoa = tep_khoa or TEP_KHOA
    try:
        return (bay_gio if bay_gio is not None else time.time()) - tep_khoa.stat().st_mtime < HAN_KHOA_GIAY
    except OSError:
        return False


def phong_luot_nen(spawner=None, tep_khoa: Path | None = None) -> bool:
    """Phóng `--chay --tu-don` ở NỀN (tách khỏi hook). Có khoá chống chạy chồng. Trả True nếu đã phóng."""
    tep_khoa = tep_khoa or TEP_KHOA
    if dang_chay(tep_khoa):
        return False
    try:
        tep_khoa.parent.mkdir(parents=True, exist_ok=True)
        tep_khoa.write_text(str(os.getpid()), encoding="utf-8")
    except OSError:
        return False
    lenh = [sys.executable, str(Path(__file__).resolve()), "--chay", "--tu-don", "--im"]
    if spawner is not None:
        spawner(lenh)
        return True
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(REPO)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000  # DETACHED_PROCESS | CREATE_NO_WINDOW
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen(lenh, **kw)
    except OSError:
        return False
    return True


def dong_in(m: dict) -> str:
    return f"{BIEU_TUONG[m['muc']]} {m.get('ten', m['ma'])}: {m.get('ghi_chu', '')}"


def ma_thoat(ban_ghi: dict) -> int:
    """0 xanh · 1 vàng · 2 đỏ · 3 có mục KHÔNG đo được mà không có mục vàng/đỏ nào (đỏ/vàng luôn thắng ⚪)."""
    muc = ban_ghi.get("muc_cao_nhat", "khong_do")
    return {"xanh": 0, "vang": 1, "do": 2, "khong_do": 3}[muc]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Canh dung lượng máy + dọn phần an toàn (xem docstring).")
    ap.add_argument("--bao-cao", action="store_true", help="đo, in bảng đầy đủ, ghi state, KHÔNG xoá")
    ap.add_argument("--chay", action="store_true", help="đo + ghi state (kèm --tu-don để dọn)")
    ap.add_argument("--tu-don", action="store_true", help="dọn phần an toàn (tái sinh được); ghi nhật ký")
    ap.add_argument("--doc", action="store_true", help="(hook) đọc kết quả gần nhất; cũ > 6 giờ ⇒ phóng lượt nền")
    ap.add_argument("--im", action="store_true", help="không in gì (lượt nền)")
    a = ap.parse_args(argv)
    home = Path.home()

    if a.doc:
        st = doc_state()
        cu = st is None or time.time() - st.get("luc_epoch", 0) > HAN_CU_GIAY
        if cu:
            phong_luot_nen()
        if st is None:
            print("⚪ canh_dung_luong_may: CHƯA có kết quả đo — đã phóng lượt đo nền; phiên sau sẽ có số")
            return 3
        xau = [m for m in st.get("ket_qua", []) if m["muc"] != "xanh"]
        for m in xau:
            print(dong_in(m))
        if cu:
            print("⚪ canh_dung_luong_may: kết quả trên đã CŨ (> 6 giờ), lượt đo nền đang chạy")
        return ma_thoat(st)

    if not (a.bao_cao or a.chay):
        ap.print_help()
        return 0
    truoc = doc_state()
    ban_ghi = do_tat_ca(home, tu_don=a.tu_don and not a.bao_cao, truoc=truoc)
    ghi_state(ban_ghi)
    try:
        TEP_KHOA.unlink()
    except OSError:
        pass
    if not a.im:
        for m in ban_ghi["ket_qua"]:
            print(dong_in(m))
        for d in ban_ghi["da_don"]:
            if "bo_qua" in d:
                print(f"⏭ {d['loai']}: bỏ qua — {d['bo_qua']}")
            else:
                print(f"🧹 {d['loai']}: xoá {d['da_xoa']} mục, giải phóng {d['byte'] / GIB:.2f} GiB (lỗi {d['loi']})")
    return ma_thoat(ban_ghi)


if __name__ == "__main__":
    sys.exit(main())
