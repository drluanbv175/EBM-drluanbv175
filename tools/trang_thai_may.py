#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MỖI MÁY TỰ BÁO TRẠNG THÁI ĐỒNG BỘ — để đứng ở Mac vẫn đọc được máy Windows (26/12/2026 — bác sĩ: «Giải quyết cho trọn vẹn và tự động
cho tôi»).

VÌ SAO: hỏi «các skill đã đồng bộ chưa» trên Mac thì máy Windows chỉ trả lời được bằng «không đo được từ đây». Các phép kiểm đã có đủ, chỉ
thiếu chỗ để máy kia nhìn thấy kết quả.

LÀM GÌ: mỗi phiên, sau khi `tu_sua_chua` chạy xong, máy đang dùng chạy lại các phép kiểm CHỈ ĐỌC (không gọi mạng) rồi ghi `state/may/<Mac|Windows>.json`
(state/ nằm ngoài git, OneDrive chép sang máy kia). Máy kia đọc tệp đó. Ghi: phiên bản hai repo, còn sau GitHub bao nhiêu commit (theo lần tải
gần nhất), và từng phép kiểm đạt hay chưa.

ĐỌC THẾ NÀO: kết quả là ẢNH CHỤP lúc máy đó mở phiên lần cuối, luôn in kèm giờ. Máy tắt lâu thì tụt sau GitHub là bình thường: mở phiên là nó tự
kéo về. Đáng xử lý là «còn lệch» — đã tự sửa mà vẫn không đạt. Máy chưa ghi lần nào ⇒ ⚪ chưa đo được, không bao giờ là «khớp».

Dùng:  python3 tools/trang_thai_may.py                # bảng mọi máy
       python3 tools/trang_thai_may.py --ghi          # đo và ghi máy này
       python3 tools/trang_thai_may.py --kiem         # mã 1 khi máy này chưa ghi trong HAN_GIO giờ hoặc repo đã đổi (tu_sua_chua)
       python3 tools/trang_thai_may.py --phong-nen    # chờ các việc tự sửa xong rồi --ghi, ở nền
Mã thoát (bảng): 0 mọi máy khớp · 1 có máy còn lệch · 2 có máy chưa đo được. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

HERE = Path(__file__).resolve().parent
MAY_CUA_BAC_SI = ("Mac", "Windows")
HAN_GIO = 6
TRE_GIO = 2             # cây chính tự kéo mỗi 15 phút; PR gộp quá bấy nhiêu giờ mà chưa về mới là lệch
CHO_GIAY = 120          # --phong-nen: đợi hook mở phiên tự sửa xong rồi mới đo
PHEP_KIEM = {           # nhãn: lệnh chỉ đọc, im khi đạt, mã 0 = đạt
    "Skill đang chạy": ["tools/dong_bo_skill.py", "--im-khi-on"],
    "Công cụ dây chuyền chứng cứ": ["tools/dong_bo_scanner_giam_sat.py", "--im-khi-on"],
    "Công cụ sổ cái": ["tools/dong_bo_cong_cu_hub.py", "--im-khi-on"],
    "Tác vụ lịch": ["tools/dong_bo_tac_vu_lich.py", "--im-khi-on"],
    "Git hook": ["tools/bat_git_hook.py", "--im-khi-on"],
    "Plugin": ["tools/kiem_plugin_day_du.py", "--im-khi-on"],
    "Cấu hình Claude Code": ["tools/kiem_cau_hinh_nguoi_dung.py", "--im-khi-on"],
}


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, HERE / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


KH = _nap("_ttm_khoa", "don_luot_ci_phi.py")
TEP_KHOA = KH.THU_MUC_KHOA / "trang-thai-may.khoa"   # ngoài OneDrive
REPO = _nap("_ttm_dbs", "dong_bo_skill.py").goc_repo_chinh(HERE.parent)   # phiên mở trong worktree vẫn đo và ghi ở cây chính
THU_MUC = REPO / "state" / "may"


def ten_may() -> str:
    return _nap("_ttm_may", "nhan_dien_may.py").ten_may()


def _git(repo: Path, *a: str) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def hai_repo(goc: Path = REPO) -> dict[str, tuple[Path, str]]:
    ra = {"goc": (goc, "master")}
    db = _nap("_ttm_dbay", "dong_bo_agent_y_khoa.py")
    mea = db.goc_y_khoa(goc)
    if mea is not None and (mea / ".git").exists():
        ra["y_khoa"] = (mea, db.NHANH_Y_KHOA)
    return ra


def do_repo(p: Path, nhanh: str) -> dict:
    """`sau_github`: số lần gộp chưa về cây chính (đếm theo nhánh chính, không đếm commit bên trong từng PR); `cho_tu`: lần gộp cũ nhất chưa về."""
    con = _git(p, "log", "--first-parent", "--reverse", "--format=%cI", f"HEAD..origin/{nhanh}")
    ds = con.splitlines() if con else []
    return {"head": _git(p, "rev-parse", "HEAD"), "luc_commit": _git(p, "log", "-1", "--format=%cI"),
            "sau_github": None if con is None else len(ds), "cho_tu": ds[0] if ds else None}


def _kiem_mot(lenh: list[str]) -> dict:
    try:
        r = subprocess.run([sys.executable, "-B", *lenh], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=120, env={**os.environ, "PYTHONUTF8": "1"})
    except (OSError, subprocess.SubprocessError) as e:
        return {"ma": None, "loi": type(e).__name__}
    dong = next((d.strip() for d in (r.stdout + "\n" + r.stderr).splitlines() if d.strip()), "")
    return {"ma": r.returncode, "loi": "" if r.returncode == 0 else dong[:200]}


def do_may(may: str) -> dict:
    return {"may": may, "luc": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            "repo": {k: do_repo(p, n) for k, (p, n) in hai_repo().items()},
            "kiem": {nhan: _kiem_mot(lenh) for nhan, lenh in PHEP_KIEM.items()}}


def ghi(d: dict, noi: Path | None = None) -> Path:
    noi = noi or THU_MUC
    noi.mkdir(parents=True, exist_ok=True)
    tep, tam = noi / f"{d['may']}.json", noi / f"{d['may']}.json.tam"
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    os.replace(tam, tep)
    return tep


def doc(may: str, noi: Path | None = None) -> dict | None:
    try:
        d = json.loads(((noi or THU_MUC) / f"{may}.json").read_text(encoding="utf-8"))
        dt.datetime.fromisoformat(d["luc"])
        return d if isinstance(d.get("kiem"), dict) and isinstance(d.get("repo"), dict) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def _gio_cho(d: dict, r: dict) -> float:
    """Lần gộp cũ nhất chưa về đã chờ bao nhiêu giờ tính tới lúc đo; không đọc được ⇒ coi như quá lâu."""
    try:
        return (dt.datetime.fromisoformat(d["luc"]) - dt.datetime.fromisoformat(r["cho_tu"])).total_seconds() / 3600
    except (KeyError, TypeError, ValueError):
        return float(TRE_GIO)


def con_lech(d: dict) -> list[str]:
    """Những gì máy đó đã tự sửa mà vẫn chưa đạt, hoặc không đo được."""
    ra = [f"{nhan}: {k.get('loi') or ('không chạy được' if k.get('ma') is None else 'mã ' + str(k.get('ma')))}"
          for nhan, k in d["kiem"].items() if k.get("ma") != 0]
    for ten, r in d["repo"].items():
        if r.get("sau_github") is None:
            ra.append(f"repo {ten}: không đo được so với GitHub")
        elif r["sau_github"] and _gio_cho(d, r) >= TRE_GIO:
            ra.append(f"repo {ten}: {r['sau_github']} lần gộp trên GitHub chưa về máy, cũ nhất đã {_gio_cho(d, r):.0f} giờ")
    return ra + ([] if "y_khoa" in d["repo"] else ["repo y khoa: không thấy trên máy"])


def can_ghi(d: dict | None, head: dict[str, str | None], luc: dt.datetime | None = None) -> bool:
    if d is None:
        return True
    tuoi = (luc or dt.datetime.now().astimezone()) - dt.datetime.fromisoformat(d["luc"])
    return not dt.timedelta(0) <= tuoi < dt.timedelta(hours=HAN_GIO) or any(
        (d["repo"].get(k) or {}).get("head") != h for k, h in head.items())


def bang(noi: Path | None = None) -> tuple[int, list[str]]:
    ma, dong = 0, []
    for may in MAY_CUA_BAC_SI:
        d = doc(may, noi)
        if d is None:
            ma = max(ma, 2)
            dong.append(f"⚪ {may}: chưa đo được — máy này chưa mở phiên Claude Code nào kể từ khi có phép đo, hoặc OneDrive chưa chép sang")
            continue
        luc, lech = dt.datetime.fromisoformat(d["luc"]), con_lech(d)
        dau = f"{may} (đo lúc {luc:%d/%m/%Y %H:%M})"
        if lech:
            ma = max(ma, 1)
            dong.append(f"🟠 {dau}: còn {len(lech)} chỗ lệch")
            dong += [f"     {x}" for x in lech]
        else:
            dong.append(f"🟢 {dau}: hai repo theo kịp GitHub, {len(d['kiem'])} phép kiểm đạt")
    return ma, dong


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mỗi máy tự báo trạng thái đồng bộ; máy kia đọc được")
    ap.add_argument("--ghi", action="store_true", help="đo và ghi trạng thái máy này")
    ap.add_argument("--kiem", action="store_true", help="mã 1 khi tới lượt ghi (không gọi mạng)")
    ap.add_argument("--phong-nen", action="store_true", help="ghi ở nền sau khi các việc tự sửa xong")
    ap.add_argument("--cho", type=int, default=0, metavar="GIÂY", help="đợi bấy nhiêu giây rồi mới đo")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.phong_nen:
        if KH.lay_khoa(TEP_KHOA):
            try:
                KH._tach([sys.executable, str(Path(__file__).resolve()), "--ghi", "--trong-nen", "--cho", str(CHO_GIAY)])
            except OSError as e:
                KH.nha_khoa(TEP_KHOA)
                print(f"✗ không phóng được lượt nền: {e}")
                return 3
        print("▸ máy này sẽ tự ghi trạng thái ở nền")
        return 0
    if a.ghi or a.kiem:
        may = ten_may()
        if may not in MAY_CUA_BAC_SI:
            return 0        # Cloud: container dựng mới mỗi phiên, không có gì để báo
        if a.kiem:
            if not KH.khoa_dang_chay(TEP_KHOA) and can_ghi(doc(may), {k: _git(p, "rev-parse", "HEAD") for k, (p, _n) in hai_repo().items()}):
                print(f"{may} chưa ghi trạng thái đồng bộ của lần mở này")
                return 1
            return 0
        try:
            time.sleep(max(0, min(a.cho, 600)))
            print(f"✓ đã ghi {ghi(do_may(may))}")
        finally:
            if a.trong_nen:
                KH.nha_khoa(TEP_KHOA)
        return 0
    ma, dong = bang()
    print("\n".join(dong))
    return ma


if __name__ == "__main__":
    raise SystemExit(main())
