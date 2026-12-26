#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DỌN WORKTREE TẠM — đo mức tích tụ và gỡ worktree SẠCH (14/11/2026, bác sĩ giao sau lượt dọn đĩa).

VÌ SAO CÓ. Đo 14/11/2026: `~/.ebm-worktrees` tích tới 379 worktree ≈ 9,5 GB — nguồn phình đĩa lớn nhất của máy, lại còn nuôi chỉ mục
Spotlight (`~/Library/Metadata`) phình lên 9,9 GB. Không bộ đếm nào nhìn chỗ đó, nên nó lớn âm thầm tới khi đĩa gần đầy mới lộ.
Công cụ này cho hòm việc một CON SỐ để cảnh báo sớm, và cho người chạy một đường dọn có kỷ luật.

LUẬT AN TOÀN — rút từ chính lượt dọn 307 worktree ngày 14/11:
  • chỉ xét worktree git THẬT; thư mục không phải worktree KHÔNG bao giờ bị đụng tới;
  • tên chứa `saoluu` / `sao-luu` / `sao_luu` / `backup` ⇒ bỏ qua, DÙ SẠCH (đó là bản sao lưu, không phải worktree bỏ đi);
  • «sạch» = `git status --porcelain` RỖNG — gồm cả tệp chưa theo dõi, không chỉ tệp đã sửa;
  • đọc trạng thái KHÔNG ĐƯỢC ⇒ xếp vào «chưa đo được», TUYỆT ĐỐI không xếp vào nhóm gỡ được;
  • kiểm lại trạng thái NGAY TRƯỚC khi gỡ — danh sách quét trước đó không được tin;
  • chạy khô mặc định, `--ap-dung` mới gỡ thật, và gỡ bằng `git worktree remove` chứ không `rm -rf` mù;
  • (02/12/2026) nhánh của worktree đang có PR MỞ ⇒ GIỮ, dù sạch. Đo 02/12: chạy khô xếp 44 worktree «gỡ được», trong đó có
    worktree của 7 PR đang mở — kể cả worktree PR y khoa #471 nơi bác sĩ (vai PI) sắp chạy lệnh ghi xác nhận; sạch chỉ có nghĩa
    «đã commit», không có nghĩa «xong việc». Có nhánh + có remote `origin` mà KHÔNG hỏi được GitHub ⇒ «chưa đo được», không gỡ.
  • (03/12/2026) worktree có HOẠT ĐỘNG GIT trong `GIU_MOI_HOAT_DONG_GIO` giờ ⇒ GIỮ, dù sạch và không có PR mở. Đo 03/12: chạy
    khô xếp 65 worktree «gỡ được», trong đó `ap-dung-da-dinh-danh-20261203` mới tạo 6 phút trước bởi một phiên khác đang
    làm (chưa sửa gì nên còn sạch, chưa tới bước mở PR) và 38 cái khác hoạt động trong 24 giờ qua. `--ap-dung` lúc đó gỡ mất
    chỗ làm việc của phiên đang chạy. Mốc hoạt động = max(thời điểm commit của HEAD, mtime `logs/HEAD` và `HEAD` trong thư mục
    git RIÊNG của worktree — ghi khi tạo/checkout/commit/reset). KHÔNG dùng mtime `index`: chính `git status` của lượt quét có
    thể ghi lại index ⇒ mọi worktree trông như vừa hoạt động. Không đo được mốc nào ⇒ «chưa đo được», không gỡ.

Mất thư mục gốc hoặc máy không có git ⇒ nói rõ CHƯA ĐO ĐƯỢC; không bao giờ đọc thành «không có gì để dọn».
Chạy cả Mac lẫn Windows: đường dẫn từ `Path.home()`/biến môi trường, dung lượng đo bằng `st_size` (Windows không có `st_blocks`).
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parent.parent
SO_DO = REPO / "state" / "worktree-tich-tu.json"   # ảnh chụp lượt quét ĐẦY ĐỦ gần nhất (state/ nằm ngoài git)

NGUONG_SO = 40          # số ỨNG VIÊN gỡ được vượt ngần này ⇒ nhắc (ưu tiên 2)
NGUONG_SO_GAP = 100     # vượt ⇒ nhắc gấp (ưu tiên 1)
NGUONG_GB = 3.0
NGUONG_GB_GAP = 6.0
HAN_SO_DO_NGAY = 7      # ảnh chụp cũ hơn ngần này thì không dùng để nói về dung lượng
GIU_MOI_HOAT_DONG_GIO = 24.0  # có hoạt động git trong ngần này giờ ⇒ giữ (phiên khác có thể đang làm), dù sạch, không PR

_TU_KHOA_SAO_LUU = ("saoluu", "sao-luu", "sao_luu", "backup")
_GB = 1 << 30


def goc_worktree(goc: str | Path | None = None) -> Path:
    """Thư mục chứa worktree tạm. Ưu tiên tham số, rồi biến môi trường `EBM_WORKTREES`, cuối cùng `~/.ebm-worktrees`."""
    if goc:
        return Path(goc)
    env = os.environ.get("EBM_WORKTREES")
    return Path(env) if env else Path.home() / ".ebm-worktrees"


def la_sao_luu(ten: str) -> bool:
    """Tên mang dấu hiệu BẢN SAO LƯU ⇒ không bao giờ gỡ, dù worktree sạch."""
    t = ten.lower()
    return any(k in t for k in _TU_KHOA_SAO_LUU)


def _chay_git(args: list[str], cwd: Path, giay: int = 60) -> tuple[int, str]:
    """Gọi git, trả (mã thoát, đầu ra). Lỗi gọi ⇒ mã thoát khác 0 — người gọi phải xử như «chưa đo được»."""
    try:
        r = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=giay)
        return r.returncode, (r.stdout or "")
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def _pr_mo_gh(d: Path, remote: str) -> set[str] | None:
    """Tên nhánh có PR ĐANG MỞ trên repo GitHub của worktree `d` (hỏi bằng `gh`). Không hỏi được ⇒ None (chưa đo được)."""
    if shutil.which("gh") is None:
        return None
    try:
        r = subprocess.run(["gh", "pr", "list", "--state", "open", "--limit", "500", "--json", "headRefName",
                            "-q", ".[].headRefName"], cwd=str(d), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return {x.strip() for x in (r.stdout or "").splitlines() if x.strip()}


def ly_do_giu_pr(d: Path, chay, pr_mo_fn, bo_nho: dict | None = None) -> str | None:
    """Vì sao một worktree SẠCH vẫn phải giữ vì PR: «pr_mo» (nhánh đang có PR mở) · «chua_do» (có nhánh + remote nhưng không
    hỏi được GitHub) · None (gỡ được: tách HEAD, không có nhánh, hoặc repo không có remote `origin` ⇒ không thể có PR).
    `bo_nho` cache danh sách PR theo URL remote — một lượt quét chỉ hỏi GitHub một lần cho mỗi repo."""
    rc, out = chay(["rev-parse", "--abbrev-ref", "HEAD"], d)
    nhanh = (out or "").strip()
    if rc != 0:
        return "chua_do"
    if not nhanh or nhanh == "HEAD":
        return None
    rc, out = chay(["remote", "get-url", "origin"], d)
    remote = (out or "").strip()
    if rc != 0 or not remote:
        return None
    if bo_nho is not None and remote in bo_nho:
        ds = bo_nho[remote]
    else:
        ds = pr_mo_fn(d, remote)
        if bo_nho is not None:
            bo_nho[remote] = ds
    if ds is None:
        return "chua_do"
    return "pr_mo" if nhanh in ds else None


def _bay_gio() -> float:
    """Đồng hồ (epoch giây) — tách riêng để bộ kiểm giả lập được «48 giờ sau»."""
    return time.time()


def moc_hoat_dong(d: Path, chay) -> float | None:
    """Mốc hoạt động git gần nhất (epoch giây) của worktree `d`: max(thời điểm commit của HEAD, mtime `logs/HEAD`/`HEAD`
    trong thư mục git riêng của worktree). KHÔNG đọc mtime `index` — `git status` của chính lượt quét có thể ghi lại index.
    Không đo được mốc nào ⇒ None (người gọi xếp «chưa đo được»)."""
    moc: list[float] = []
    rc, out = chay(["log", "-1", "--format=%ct"], d)
    v = (out or "").strip()
    if rc == 0 and v.isdigit():
        moc.append(float(v))
    rc, out = chay(["rev-parse", "--git-dir"], d)
    gd = (out or "").strip()
    if rc == 0 and gd:
        pg = Path(gd)
        if not pg.is_absolute():
            pg = d / pg
        for ten in ("logs/HEAD", "HEAD"):
            try:
                moc.append((pg / ten).stat().st_mtime)
            except OSError:
                pass
    return max(moc) if moc else None


def ly_do_giu_moi(d: Path, chay, bay_gio: float | None = None) -> str | None:
    """Vì sao một worktree SẠCH, không PR mở, vẫn phải giữ vì mới hoạt động: «moi» (hoạt động < GIU_MOI_HOAT_DONG_GIO giờ)
    · «chua_do» (không đo được mốc) · None (gỡ được)."""
    moc = moc_hoat_dong(d, chay)
    if moc is None:
        return "chua_do"
    tuoi_gio = ((bay_gio if bay_gio is not None else _bay_gio()) - moc) / 3600.0
    return "moi" if tuoi_gio < GIU_MOI_HOAT_DONG_GIO else None


def quet_nhanh(goc: str | Path | None = None) -> dict:
    """ĐẾM thư mục con, KHÔNG gọi git — tức thì, dùng cho giác quan đầu phiên."""
    g = goc_worktree(goc)
    if not g.is_dir():
        return {"do_duoc": False, "ly_do": f"không có thư mục worktree tạm {g} ở máy này", "tong": 0, "ten": [],
                "ung_vien": [], "so_sao_luu": 0, "so_khong_worktree": 0}
    try:
        ten = sorted(p.name for p in g.iterdir() if p.is_dir() and not p.name.startswith("."))
    except OSError as exc:
        return {"do_duoc": False, "ly_do": f"không đọc được {g} ({type(exc).__name__})", "tong": 0, "ten": [],
                "ung_vien": [], "so_sao_luu": 0, "so_khong_worktree": 0}
    # ỨNG VIÊN = worktree git thật, không phải bản sao lưu. Chỉ `stat` nên vẫn tức thì — KHÔNG gọi git.
    # Đo 14/11: đếm TỔNG thư mục làm cảm biến kêu oan (77 thư mục nhưng 41 bản sao lưu + 24 thư mục thường, chỉ 5 cái gỡ được).
    ung_vien = [n for n in ten if not la_sao_luu(n) and (g / n / ".git").exists()]
    return {"do_duoc": True, "ly_do": "", "tong": len(ten), "ten": ten, "ung_vien": ung_vien,
            "so_sao_luu": sum(1 for n in ten if la_sao_luu(n)),
            "so_khong_worktree": len(ten) - len(ung_vien) - sum(1 for n in ten if la_sao_luu(n))}


def dung_luong(d: Path) -> int:
    """Tổng byte của một thư mục (`st_size`, chạy được cả Windows). Tệp không đọc được thì bỏ qua, không làm hỏng cả lượt đo."""
    t = 0
    for dp, _dn, fn in os.walk(d, onerror=lambda _e: None):
        for f in fn:
            try:
                t += os.lstat(os.path.join(dp, f)).st_size
            except OSError:
                pass
    return t


def quet_day_du(goc: str | Path | None = None, chay=None, do_dung_luong: bool = True, pr_mo_fn=None,
                bay_gio: float | None = None) -> dict:
    """Phân loại TỪNG worktree: sạch · còn việc dở · PR đang mở · mới hoạt động · bản sao lưu · không phải worktree ·
    chưa đo được."""
    tu_tiem = chay is not None          # người gọi tự lo đường gọi git (bộ kiểm) ⇒ không đòi git trên máy
    chay = chay or _chay_git
    pr_mo_fn = pr_mo_fn or _pr_mo_gh
    bo_nho: dict = {}
    nh = quet_nhanh(goc)
    khung = {"sach": [], "ban": [], "pr_mo": [], "moi": [], "sao_luu": [], "khong_worktree": [], "chua_do": [],
             "byte_sach": 0, "byte_tong": 0, "byte_sach_theo_ten": {}}
    if not nh["do_duoc"]:
        return {**nh, **khung}
    if not tu_tiem and shutil.which("git") is None:
        return {"do_duoc": False, "ly_do": "máy này không có git — chưa phân loại được worktree nào",
                "tong": nh["tong"], "ten": nh["ten"], **khung}
    g = goc_worktree(goc)
    kq = {**nh, **khung}
    for ten in nh["ten"]:
        d = g / ten
        b = dung_luong(d) if do_dung_luong else 0
        kq["byte_tong"] += b
        if la_sao_luu(ten):
            kq["sao_luu"].append(ten)
            continue
        if not (d / ".git").exists():
            kq["khong_worktree"].append(ten)
            continue
        rc, out = chay(["status", "--porcelain"], d)
        if rc != 0:
            kq["chua_do"].append(ten)          # đọc không được ⇒ KHÔNG BAO GIỜ tính là gỡ được
            continue
        if out.strip():
            kq["ban"].append(ten)
            continue
        giu = ly_do_giu_pr(d, chay, pr_mo_fn, bo_nho)
        if giu == "pr_mo":
            kq["pr_mo"].append(ten)             # sạch nhưng PR còn mở ⇒ việc chưa xong, giữ
        elif giu == "chua_do":
            kq["chua_do"].append(ten)           # không hỏi được PR ⇒ KHÔNG BAO GIỜ tính là gỡ được
        else:
            giu_moi = ly_do_giu_moi(d, chay, bay_gio)
            if giu_moi == "moi":
                kq["moi"].append(ten)           # vừa hoạt động ⇒ phiên khác có thể đang làm, giữ
                continue
            if giu_moi == "chua_do":
                kq["chua_do"].append(ten)       # không đo được mốc hoạt động ⇒ KHÔNG BAO GIỜ tính là gỡ được
                continue
            kq["sach"].append(ten)
            kq["byte_sach"] += b
            kq["byte_sach_theo_ten"][ten] = b
    return kq


def _repo_chinh(d: Path, chay) -> Path:
    """Thư mục repo CHÍNH của worktree `d` — phải gỡ worktree TỪ ĐÓ, không từ bên trong chính nó.

    CI windows-latest 14/11/2026: `git worktree remove` chạy với `cwd` = chính worktree thì THẤT BẠI — Windows không xoá được
    thư mục đang là thư mục làm việc của một tiến trình. Mac/Linux cho phép nên lỗi này không lộ trên máy bác sĩ.
    Không hỏi được repo chính ⇒ trả lại chính `d` (giữ hành vi cũ, vẫn chạy được trên POSIX)."""
    rc, out = chay(["rev-parse", "--git-common-dir"], d)
    g = (out or "").strip()
    if rc != 0 or not g:
        return d
    pg = Path(g)
    if not pg.is_absolute():
        pg = d / pg
    try:
        pg = pg.resolve()
    except OSError:
        return d
    if pg.name == ".git" and pg.parent.is_dir():
        return pg.parent
    # B1 (24/11/2026): `.git` dời ra `~/.ebm-git/<tên>.git` ⇒ cha của common dir KHÔNG phải cây chính;
    # cây chính khai ở config `ebm.cayChinh`. Không có ⇒ giữ hành vi cũ (gỡ từ chính `d`).
    rc2, out2 = chay(["config", "--get", "ebm.cayChinh"], d)
    cay = Path((out2 or "").strip()) if rc2 == 0 and (out2 or "").strip() else None
    return cay if cay is not None and cay.is_dir() else d


def don(ten_ds: list[str], goc: str | Path | None = None, ap_dung: bool = False, chay=None, pr_mo_fn=None,
        bay_gio: float | None = None) -> dict:
    """Gỡ worktree SẠCH. Kiểm lại trạng thái (kể cả PR đang mở) NGAY TRƯỚC khi gỡ — không tin danh sách quét trước đó."""
    chay = chay or _chay_git
    pr_mo_fn = pr_mo_fn or _pr_mo_gh
    bo_nho: dict = {}
    g = goc_worktree(goc)
    kq = {"da": [], "bo_qua": [], "loi": []}
    for ten in ten_ds:
        d = g / ten
        if not d.is_dir():
            kq["bo_qua"].append((ten, "không còn thư mục"))
            continue
        if la_sao_luu(ten):
            kq["bo_qua"].append((ten, "là bản sao lưu"))
            continue
        if not (d / ".git").exists():
            kq["bo_qua"].append((ten, "không phải worktree"))
            continue
        rc, out = chay(["status", "--porcelain"], d)
        if rc != 0:
            kq["bo_qua"].append((ten, "không đọc được trạng thái"))
            continue
        if out.strip():
            kq["bo_qua"].append((ten, "vừa có thay đổi chưa commit"))
            continue
        giu = ly_do_giu_pr(d, chay, pr_mo_fn, bo_nho)
        if giu == "pr_mo":
            kq["bo_qua"].append((ten, "nhánh đang có PR mở"))
            continue
        if giu == "chua_do":
            kq["bo_qua"].append((ten, "không hỏi được PR đang mở (chưa đo được)"))
            continue
        giu_moi = ly_do_giu_moi(d, chay, bay_gio)
        if giu_moi == "moi":
            kq["bo_qua"].append((ten, f"có hoạt động git trong {GIU_MOI_HOAT_DONG_GIO:g} giờ qua — phiên khác có thể đang làm"))
            continue
        if giu_moi == "chua_do":
            kq["bo_qua"].append((ten, "không đo được mốc hoạt động (chưa đo được)"))
            continue
        if not ap_dung:
            kq["da"].append(ten)
            continue
        noi = _repo_chinh(d, chay)          # gỡ TỪ repo chính — xem _repo_chinh (lỗi Windows 14/11/2026)
        rc2, _ = chay(["worktree", "remove", "--force", str(d)], noi)
        if rc2 == 0 and not d.exists():
            kq["da"].append(ten)
        else:
            kq["loi"].append(ten)
    return kq


def sau_khi_go(kq: dict, da_go: list[str]) -> dict:
    """Kết quả quét sau khi đã gỡ `da_go`: trừ đúng số và byte của những cái đã gỡ (ảnh chụp không được đếm cái đã mất)."""
    bo = set(da_go)
    theo_ten = kq.get("byte_sach_theo_ten") or {}
    tru = sum(int(theo_ten.get(t, 0)) for t in bo)
    moi = dict(kq)
    moi["sach"] = [t for t in kq.get("sach") or [] if t not in bo]
    moi["byte_sach_theo_ten"] = {t: b for t, b in theo_ten.items() if t not in bo}
    moi["byte_sach"] = max(0, int(kq.get("byte_sach", 0)) - tru)
    moi["byte_tong"] = max(0, int(kq.get("byte_tong", 0)) - tru)
    moi["tong"] = max(0, int(kq.get("tong", 0)) - len(bo & set(kq.get("sach") or [])))
    return moi


def ghi_so_do(kq: dict, tep: Path | None = None, bay_gio: dt.datetime | None = None) -> None:
    """Ghi ảnh chụp lượt quét đầy đủ để giác quan nói được về DUNG LƯỢNG mà không phải quét lại."""
    tep = tep or SO_DO
    try:
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(json.dumps({
            "do_luc": (bay_gio or dt.datetime.now()).isoformat(timespec="seconds"),
            "tong": kq.get("tong", 0), "so_sach": len(kq.get("sach") or []),
            "so_ung_vien": sum(len(kq.get(k) or []) for k in ("sach", "ban", "pr_mo", "moi", "chua_do")),
            "so_ban": len(kq.get("ban") or []),
            "so_pr_mo": len(kq.get("pr_mo") or []), "so_moi": len(kq.get("moi") or []),
            "byte_tong": kq.get("byte_tong", 0), "byte_sach": kq.get("byte_sach", 0),
        }, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    except OSError:
        pass


def _doc_so_do(tep: Path | None = None, bay_gio: dt.datetime | None = None) -> dict | None:
    """Ảnh chụp lượt quét đầy đủ gần nhất còn hạn, dạng dict {gb_tong, gb_sach, so_sach, so_ung_vien, so_ban, so_pr_mo,
    so_moi, ngay}; quá hạn/hỏng/vắng ⇒ None. Các khoá `so_*` = None khi ảnh chụp kiểu cũ không ghi khoá đó."""
    tep = tep or SO_DO
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
        luc = dt.datetime.fromisoformat(str(d["do_luc"]))
        if ((bay_gio or dt.datetime.now()) - luc).days > HAN_SO_DO_NGAY:
            return None

        def _so(k):
            v = d.get(k)
            return int(v) if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None
        return {"gb_tong": float(d["byte_tong"]) / _GB, "gb_sach": float(d.get("byte_sach", 0)) / _GB,
                "so_sach": _so("so_sach"), "so_ung_vien": _so("so_ung_vien"), "so_ban": _so("so_ban"),
                "so_pr_mo": _so("so_pr_mo"), "so_moi": _so("so_moi"),
                "ngay": luc.strftime("%d/%m")}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def _so_do_gan_nhat(tep: Path | None = None, bay_gio: dt.datetime | None = None) -> tuple[float | None, float | None, str]:
    """(GB tổng, GB sạch, ngày đo) của lượt quét đầy đủ gần nhất — quá hạn/hỏng/vắng ⇒ (None, None, "")."""
    tep = tep or SO_DO
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
        luc = dt.datetime.fromisoformat(str(d["do_luc"]))
    except (OSError, ValueError, KeyError, TypeError):
        return None, None, ""
    if ((bay_gio or dt.datetime.now()) - luc).days > HAN_SO_DO_NGAY:
        return None, None, ""
    try:
        return float(d["byte_tong"]) / _GB, float(d.get("byte_sach", 0)) / _GB, luc.strftime("%d/%m")
    except (KeyError, TypeError, ValueError):
        return None, None, ""


def giac_quan(goc: str | Path | None = None, quet_fn=None, tep_so_do: Path | None = None,
              bay_gio: dt.datetime | None = None,
              thong_tin: list[str] | None = None) -> tuple[list[tuple[int, str, str, str]], list[str]]:
    """Giác quan cho hòm việc: (việc, lý do chưa đo được). Chỉ ĐẾM (tức thì) — phân loại sạch/dở và dung lượng lấy từ ảnh
    chụp lượt quét đầy đủ còn hạn, nếu có. Không đo được ⇒ ([], [lý do]) — một dòng ⚪, KHÔNG BAO GIỜ đọc thành «worktree
    vẫn trong ngưỡng».

    VÁ 29/11/2026 — báo đỏ giả không bao giờ tắt. Đo 29/11: bảng ghi «36 worktree tạm có thể gỡ … vượt ngưỡng 40» kèm 🛎,
    trong khi lượt quét đầy đủ cùng ngày chỉ thấy 6 worktree SẠCH (0,22 GB); 30 cái còn việc dở của phiên khác. Ba lỗi:
    (1) «36 có thể gỡ» là số worktree git CHƯA phân loại, không phải số gỡ được; (2) «vượt ngưỡng 40» in cả khi lý do thật
    là dung lượng; (3) ngưỡng GB so với TỔNG dung lượng — gồm bản sao lưu, thư mục thường, worktree còn việc dở, những thứ
    lệnh được đề xuất KHÔNG BAO GIỜ gỡ — nên chạy lệnh xong dòng 🛎 vẫn còn mãi. Nay:
      · 🛎 (máy làm được) CHỈ khi phần GỠ ĐƯỢC vượt ngưỡng: số sạch (theo ảnh chụp; worktree tạo SAU lượt quét tính là
        có thể gỡ — cận trên) hoặc dung lượng sạch. Không có ảnh chụp còn hạn ⇒ số ứng viên chưa phân loại là cận trên,
        dòng nói rõ «chưa phân loại».
      · tổng dung lượng vượt ngưỡng mà phần gỡ được KHÔNG vượt ⇒ dòng ⓘ (vào `thong_tin`): con số thật, không phải việc
        của máy; tổng vượt ngưỡng GẤP ⇒ 👤 ưu tiên 1 — phần giữ lại (bản sao lưu, việc dở) cần bác sĩ quyết.
      · dòng chỉ ghi «vượt ngưỡng …» theo đúng ngưỡng đã vượt."""
    nh = (quet_fn or quet_nhanh)(goc)
    if not nh.get("do_duoc"):
        return [], [str(nh.get("ly_do") or "không đo được số worktree tạm")]
    tong = int(nh.get("tong") or 0)
    ung = len(nh.get("ung_vien") or [])
    sd = _doc_so_do(tep_so_do, bay_gio)
    phan_loai = sd is not None and sd["so_sach"] is not None and sd["so_ung_vien"] is not None
    if phan_loai:
        moi = max(0, ung - sd["so_ung_vien"])        # worktree tạo SAU lượt quét đầy đủ — chưa phân loại
        go_duoc = min(ung, sd["so_sach"] + moi)      # đã gỡ bớt sau lượt quét ⇒ không vượt số đang có
        gb_go = sd["gb_sach"]
    else:
        moi, go_duoc, gb_go = 0, ung, None           # cận trên: chưa biết cái nào sạch
    gb_tong = sd["gb_tong"] if sd is not None else None
    ngay = sd["ngay"] if sd is not None else ""

    vuot: list[str] = []
    uu = 0
    if go_duoc >= NGUONG_SO:
        uu = 1 if go_duoc >= NGUONG_SO_GAP else 2
        vuot.append(f"{NGUONG_SO_GAP if uu == 1 else NGUONG_SO} worktree")
    if gb_go is not None and gb_go >= NGUONG_GB:
        uu_gb = 1 if gb_go >= NGUONG_GB_GAP else 2
        uu = min(uu, uu_gb) if uu else uu_gb
        vuot.append(f"{NGUONG_GB_GAP if uu_gb == 1 else NGUONG_GB:.1f} GB gỡ được")
    giu = tong - go_duoc
    if uu:
        if phan_loai:
            them = f" (lượt quét đầy đủ {ngay}: {sd['so_sach']} sạch ≈ {gb_go:.2f} GB"
            them += f"; {moi} tạo sau lượt quét, chưa phân loại)" if moi else ")"
            dau = f"{go_duoc} worktree tạm gỡ được ở {goc_worktree(goc)}{them}"
        else:
            dau = (f"{go_duoc} worktree tạm CHƯA phân loại sạch/dở ở {goc_worktree(goc)} — số gỡ được tối đa, "
                   "lệnh dưới phân loại rồi chỉ gỡ cái sạch")
        dong = (f"{dau} — vượt ngưỡng {' và '.join(vuot)} (tổng {tong}; {giu} được giữ — còn việc dở/PR đang mở/"
                f"hoạt động < {GIU_MOI_HOAT_DONG_GIO:g} giờ/bản sao lưu/thư mục thường luôn được giữ); chỉ worktree SẠCH, "
                "không PR mở, không hoạt động gần đây mới gỡ, cái còn thay đổi chưa commit giữ nguyên")
        return [(uu, "🛎", dong, "python3 tools/don_worktree_tam.py")], []

    if gb_tong is not None and gb_tong >= NGUONG_GB:
        go_txt = (f"chỉ {go_duoc} worktree sạch ≈ {gb_go:.2f} GB gỡ được" if phan_loai
                  else "chưa phân loại phần gỡ được")
        ban = f"{sd['so_ban']} worktree còn việc dở, " if sd.get("so_ban") is not None else ""
        if sd.get("so_pr_mo"):
            ban += f"{sd['so_pr_mo']} worktree có PR đang mở, "
        if sd.get("so_moi"):
            ban += f"{sd['so_moi']} worktree hoạt động < {GIU_MOI_HOAT_DONG_GIO:g} giờ (phiên khác có thể đang làm), "
        dong = (f"Worktree tạm chiếm ≈ {gb_tong:.1f} GB ở {goc_worktree(goc)} (đo {ngay}) — vượt ngưỡng "
                f"{NGUONG_GB_GAP if gb_tong >= NGUONG_GB_GAP else NGUONG_GB:.1f} GB nhưng {go_txt}; phần còn lại là "
                f"{ban}bản sao lưu và thư mục thường — máy không gỡ")
        if gb_tong >= NGUONG_GB_GAP:
            return [(1, "👤", dong + " — bác sĩ quyết phần giữ lại (bản sao lưu cũ, worktree bỏ dở)",
                     "python3 tools/don_worktree_tam.py", {"tham_quyen": ["TQ-15"]})], []
        if thong_tin is not None:
            thong_tin.append(dong)
    return [], []

def _in_bang(kq: dict) -> None:
    g = goc_worktree()
    print(f"Thư mục worktree tạm: {g.as_posix()}")
    if not kq["do_duoc"]:
        print(f"  ⚪ CHƯA ĐO ĐƯỢC — {kq['ly_do']}")
        return
    print(f"  tổng {kq['tong']} worktree · {kq['byte_tong']/_GB:.2f} GB")
    print(f"  ✓ gỡ được (sạch)        : {len(kq['sach']):4}  ({kq['byte_sach']/_GB:.2f} GB)")
    print(f"  ⏸ giữ — còn việc dở     : {len(kq['ban']):4}")
    print(f"  ⏸ giữ — PR đang mở      : {len(kq.get('pr_mo') or []):4}")
    print(f"  ⏸ giữ — hoạt động < {GIU_MOI_HOAT_DONG_GIO:g} giờ: {len(kq.get('moi') or []):4}  (phiên khác có thể đang làm)")
    print(f"  ⏸ giữ — là bản sao lưu  : {len(kq['sao_luu']):4}")
    print(f"  ⏸ giữ — không phải worktree: {len(kq['khong_worktree']):4}")
    if kq["chua_do"]:
        print(f"  ⚪ chưa đo được trạng thái : {len(kq['chua_do']):4}  (không tính là gỡ được)")
    for ten in kq["ban"][:10]:
        print(f"     ⏸ {ten}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Đo mức tích tụ worktree tạm và gỡ những cái SẠCH (chạy khô mặc định).")
    p.add_argument("--goc", help="thư mục worktree tạm (mặc định $EBM_WORKTREES hoặc ~/.ebm-worktrees)")
    p.add_argument("--ap-dung", action="store_true", help="gỡ thật (mặc định chỉ liệt kê)")
    p.add_argument("--nhanh", action="store_true", help="chỉ đếm, không gọi git và không đo dung lượng")
    p.add_argument("--json", dest="tep_json", help="ghi kết quả ra tệp JSON")
    a = p.parse_args(argv)

    if a.nhanh:
        nh = quet_nhanh(a.goc)
        print(f"{nh['tong']} worktree tạm · {len(nh['ung_vien'])} ứng viên gỡ được · "
              f"{nh['so_sao_luu']} bản sao lưu · {nh['so_khong_worktree']} thư mục thường"
              if nh["do_duoc"] else f"⚪ CHƯA ĐO ĐƯỢC — {nh['ly_do']}")
        return 0

    kq = quet_day_du(a.goc)
    _in_bang(kq)
    if kq["do_duoc"]:
        ghi_so_do(kq)
        d = don(kq["sach"], a.goc, ap_dung=a.ap_dung)
        if a.ap_dung:
            if d["da"]:
                ghi_so_do(sau_khi_go(kq, d["da"]))
            print(f"\n  ✓ đã gỡ {len(d['da'])} worktree · bỏ qua {len(d['bo_qua'])} · lỗi {len(d['loi'])}")
            for ten, vi in d["bo_qua"][:10]:
                print(f"     ⏸ {ten} — {vi}")
        else:
            print(f"\n  → chạy khô: {len(d['da'])} worktree sẽ được gỡ. Gỡ thật: thêm --ap-dung")
    if a.tep_json:
        Path(a.tep_json).write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
