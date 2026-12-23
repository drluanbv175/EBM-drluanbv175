#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NHÁNH CHƯA VÀO NHÁNH CHÍNH — nhánh nào có commit riêng mà CHƯA TỪNG mở PR? (23/12/2026)

VÌ SAO CÓ
=========
Tác vụ kỹ thuật tháng (mảng ⑥) nhìn 20 nhánh mới nhất của `git for-each-ref --no-merged=master` rồi kết luận «không thấy nhánh
mồ côi» (lượt 03/12/2026). Hai chỗ đo nhầm: (a) 20 nhánh mới nhất đều sinh trong MỘT ngày, trong khi repo gốc có 487 ref như
vậy; (b) PR gộp kiểu squash làm nhánh đã gộp vẫn hiện «chưa gộp», nên danh sách toàn nhiễu. Repo y khoa thì không được nhìn.
Đo lại 23/12 bằng cách đối chiếu tên nhánh với danh sách PR: 16 nhánh ở repo gốc và 39 ở repo y khoa có commit riêng mà không PR.

LÀM GÌ (CHỈ ĐỌC — không fetch, không gộp, không xoá, không đổi nhánh)
====================================================================
Với repo gốc và repo y khoa: lấy mọi ref chưa nằm trong `origin/<nhánh chính>` (`kiem_cay_lam_viec.NHANH_CHINH`), gom các ref cùng
commit, bỏ nhánh đã có PR ở bất kỳ trạng thái nào (tên nhánh; `pr/<số>`, `pr-<số>`; tiền tố `rescue/`), rồi `git cherry` để bỏ
nhánh mà mọi thay đổi đã có trong nhánh chính. Phần còn lại chia ba:
  · đang làm (commit cuối < 48 giờ)      — chỉ đếm, phiên khác có thể đang mở;
  · CẦN XEM (48 giờ … `--ngay` ngày)     — liệt kê;
  · cũ hơn `--ngay` ngày                  — chỉ đếm, kèm lệnh xem (không im lặng, không tính là «sạch»).
Giới hạn đã biết: nhánh có PR đã gộp rồi được đẩy THÊM commit thì không thấy ở đây.

Mã thoát: 0 = không nhánh nào cần xem · 1 = có nhánh cần xem · 2 = KHÔNG đo được (gh lỗi, thiếu ref nhánh chính, danh sách PR bị cắt)
— ⚪, không bao giờ là «sạch».
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kiem_cay_lam_viec as KC  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

GIO_DANG_LAM = 48
NGAY_MAC_DINH = 45          # dài hơn một kỳ tháng để hai lượt liền nhau không hở
TRAN_PR = 5000
CHU_GITHUB = "drluanbv175"
_SO_PR = re.compile(r"^pr[/-](\d+)$")


class KhongDoDuoc(Exception):
    """Thiếu nguyên liệu để kết luận (⚪) — khác «có việc» và khác «sạch»."""


def ten_nhanh(ref: str) -> str:
    """Tên nhánh như trên GitHub: bỏ tiền tố ref và tiền tố `rescue/` (bản cứu hộ của chính nhánh đó)."""
    for dau in ("refs/heads/", "refs/remotes/origin/", "refs/remotes/"):
        if ref.startswith(dau):
            ref = ref[len(dau):]
            break
    return ref.removeprefix("rescue/")


def doc_pr(ten_repo: str) -> list[dict]:
    """Mọi PR của repo (mọi trạng thái) qua `gh`. Lỗi hoặc bị cắt ở trần ⇒ KhongDoDuoc."""
    try:
        r = subprocess.run(["gh", "pr", "list", "--repo", f"{CHU_GITHUB}/{ten_repo}", "--state", "all", "--limit", str(TRAN_PR),
                            "--json", "number,headRefName"], capture_output=True, text=True, timeout=90,
                           encoding="utf-8", errors="replace")
        ds = json.loads(r.stdout) if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, ValueError) as loi:
        raise KhongDoDuoc(f"gh pr list lỗi ({type(loi).__name__})") from loi
    if ds is None:
        raise KhongDoDuoc(f"gh pr list lỗi: {(r.stderr or '').strip()[:120]}")
    if len(ds) >= TRAN_PR:
        raise KhongDoDuoc(f"danh sách PR chạm trần {TRAN_PR} — bị cắt")
    return ds


def soi(cay: Path, ds_pr: list[dict], ngay: int = NGAY_MAC_DINH, bay_gio: float | None = None) -> dict:
    """Phân loại nhánh chưa vào nhánh chính của MỘT repo. Chỉ đọc."""
    chinh = KC.NHANH_CHINH.get(KC.ten_repo(cay))
    if not chinh:
        raise KhongDoDuoc("repo không có nhánh chính khai báo")
    goc = f"refs/remotes/origin/{chinh}"
    ma, ra = KC._git(cay, "for-each-ref", f"--no-merged={goc}",
                     "--format=%(refname)%09%(objectname)%09%(committerdate:unix)%09%(subject)", "refs/heads", "refs/remotes")
    if ma != 0:
        raise KhongDoDuoc(f"git không đọc được ref so với origin/{chinh} (chưa fetch?)")
    theo_commit: dict[str, dict] = {}
    for dong in ra.splitlines():
        ref, sha, luc, chu_de = dong.split("\t", 3)
        muc = theo_commit.setdefault(sha, {"sha": sha, "luc": int(luc), "chu_de": chu_de, "ten": set()})
        muc["ten"].add(ten_nhanh(ref))
    co_pr = {p["headRefName"] for p in ds_pr}
    so_pr = {int(p["number"]) for p in ds_pr}

    def da_co_pr(ten: str) -> bool:
        so = _SO_PR.match(ten)
        return ten in co_pr or bool(so and int(so.group(1)) in so_pr)

    con = [m for m in theo_commit.values() if not any(da_co_pr(t) for t in m["ten"])]

    def dem_rieng(m: dict) -> int | None:
        ma_c, ra_c = KC._git(cay, "cherry", goc, m["sha"])
        return sum(d.startswith("+") for d in ra_c.splitlines()) if ma_c == 0 else None

    with ThreadPoolExecutor(4) as bo:
        for m, so in zip(con, bo.map(dem_rieng, con)):
            m["rieng"] = so                      # None = git không đếm được ⇒ vẫn nêu, không coi là «đã vào»
    con = sorted((m for m in con if m["rieng"] != 0), key=lambda m: -m["luc"])
    bay_gio = time.time() if bay_gio is None else bay_gio
    kq: dict = {"tong_ref_commit": len(theo_commit), "dang_lam": [], "can_xem": [], "cu": []}
    for m in con:
        gio = (bay_gio - m["luc"]) / 3600
        kq["dang_lam" if gio < GIO_DANG_LAM else "can_xem" if gio <= ngay * 24 else "cu"].append(m)
    return kq


def main(argv: list[str] | None = None, cac_cay: list[Path] | None = None, doc=doc_pr) -> int:
    ap = argparse.ArgumentParser(description="Nhánh có commit riêng mà chưa từng mở PR (chỉ đọc)")
    ap.add_argument("--ngay", type=int, default=NGAY_MAC_DINH, help=f"cửa sổ liệt kê (mặc định {NGAY_MAC_DINH} ngày)")
    a = ap.parse_args(argv)
    co_viec = khong_do = False
    for cay in (KC.cac_cay_can_soi() if cac_cay is None else cac_cay):
        ten = KC.ten_repo(cay)
        try:
            kq = soi(cay, doc(ten), a.ngay)
        except KhongDoDuoc as loi:
            khong_do = True
            print(f"⚪ {ten}: KHÔNG đo được — {loi}")
            continue
        co_viec = co_viec or bool(kq["can_xem"])
        print(f"{'🟠' if kq['can_xem'] else '🟢'} {ten}: {len(kq['can_xem'])} nhánh cần xem (có commit riêng, chưa từng mở PR, "
              f"trong {a.ngay} ngày) · {len(kq['dang_lam'])} đang làm (<{GIO_DANG_LAM} giờ) · {len(kq['cu'])} cũ hơn {a.ngay} ngày"
              + (" (xem: thêm --ngay 400)" if kq["cu"] else ""))
        for m in kq["can_xem"]:
            so = "?" if m["rieng"] is None else m["rieng"]
            print(f"   {time.strftime('%d/%m/%Y', time.localtime(m['luc']))} · {so} commit riêng · {m['sha'][:8]} · "
                  f"{', '.join(sorted(m['ten']))} — {m['chu_de'][:90]}")
    print("Chỉ đo và báo — không gộp, không xoá nhánh. Cần bác sĩ kiểm chứng.")
    return 2 if khong_do else 1 if co_viec else 0


if __name__ == "__main__":
    raise SystemExit(main())
