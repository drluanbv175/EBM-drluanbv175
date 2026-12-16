#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐẨY DỮ LIỆU ĐO SỐNG LÊN CLOUD — Mac tự commit + push đúng các tệp đo sống đã khai (14/11/2026).

VÌ SAO CÓ
=========
Bác sĩ chọn 14/11/2026 «Một chiều + tự động»: kho chứng cứ (dashboard, sổ cái, toàn văn, EndNote) ở lại OneDrive — hai
repo GitHub đều CÔNG KHAI và toàn văn có bản quyền — còn phiên Cloud chỉ đọc bản TÓM TẮT qua git. Hook SessionStart của
Mac đã tự sinh lại gương `cloud-mirror/trang-thai-chung-cu.json`, nhưng không gì commit/đẩy nó: đo 14/11, 7 tệp đo sống
(gương, sổ nguồn, cảnh báo 05–13/11) nằm chờ trên Mac từ 05/11 ⇒ phiên Cloud nhìn trạng thái cũ 9 ngày (họ BH41: bước
không ai chạy thì như không có). Công cụ này là mảnh còn thiếu; nối vào `tools/tu_sua_chua.py` để mỗi phiên Mac tự chạy.

CHỈ đụng DANH SÁCH TRẮNG `TEP_DO_SONG` — mọi thay đổi khác trong cây ĐỂ NGUYÊN (có thể là việc dở của phiên khác).
Rào trước khi ghi: không chạy trên Cloud · phải có EBM-Dashboards/ · nhánh master · master tua nhanh được theo origin ·
`sync_safety_check` không 🔴. Commit qua hook pre-commit như thường (KHÔNG --no-verify; hook chặn gương hạ cấp). Chỉ đẩy
khi MỌI commit cục bộ chưa lên origin đều chỉ chạm danh sách trắng. Đẩy lỗi mạng ⇒ giữ commit, lượt sau đẩy tiếp.
KHÔNG đẩy dashboard, sổ cái, toàn văn hay EndNote — những thứ đó không bao giờ rời OneDrive.

16/12/2026 — CHẠY Ở NỀN: từ 29/11 không lượt nào đẩy được (đo 16/12: 4 tệp đo sống nằm chờ 15 ngày, làm `sync_safety_check`
vàng thường trực). Gốc đo được: hook SessionStart gọi `tu_sua_chua.py --ap-dung` với hạn 60 giây, còn riêng bước sinh gương
`xuat_trang_thai_cloud.py` mất 73,8 giây ⇒ hook bị cắt trước khi tới commit, lượt sau lặp lại y hệt (chạy tay `--ap-dung`
16/12 thì commit + đẩy được ngay, 9e24bdab). Nay `tu_sua_chua` gọi `--phong-nen`: kiểm nhanh (không sinh gương), có việc thì
phóng `--ap-dung --trong-nen` ở tiến trình TÁCH RỜI, khoá chống chạy chồng ở `~/.claude/ebm-khoa/` (ngoài OneDrive — tệp
tạo-rồi-xoá trong OneDrive đẻ hộp «Remove»), kết quả lượt nền ghi đè `state/day-do-song-cloud.json` (git bỏ qua) để lần kiểm
sau BÁO lượt nền hỏng thay vì im lặng như 15 ngày qua.

Dùng:  python3 tools/day_do_song_cloud.py              # chạy thử: in tệp sẽ commit/đẩy, không ghi gì
       python3 tools/day_do_song_cloud.py --ap-dung    # sinh lại gương, commit + push (giữ khoá; lượt nền đang chạy ⇒ mã 1)
       python3 tools/day_do_song_cloud.py --im-khi-on  # chỉ nói khi có việc (tu_sua_chua)
       python3 tools/day_do_song_cloud.py --phong-nen  # có việc ⇒ phóng --ap-dung ở nền (hook SessionStart chỉ có 60 giây)
Mã thoát: 0 không còn gì phải đẩy (kể cả ⚪ không áp dụng: Cloud / vắng EBM-Dashboards) · 1 còn tệp/commit chờ (chạy
thử) hoặc đẩy/hỏi remote lỗi mạng · 2 từ chối (sai nhánh, 🔴 an toàn, không tua nhanh được, commit lạ chưa đẩy) ·
3 hook pre-commit chặn. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
PY = sys.executable
NHANH = "master"
# Danh sách trắng: tệp ĐO SỐNG do máy sinh, đã track (hoặc thư mục đã mở trong .gitignore) — commit f643d6c/e98da81.
TEP_DO_SONG = ("cloud-mirror/trang-thai-chung-cu.json", "data/sources.json",
               "quality/eval/negative/mau-thuan-quet-that.log")
THU_MUC_DO_SONG = (("alerts", ".md"),)   # tệp trực tiếp trong thư mục, đúng đuôi
# Khoá chống chạy chồng: của TỪNG MÁY, ngoài OneDrive (dong-bo-may-cloud.md §2 — tệp tạo-rồi-xoá trong cây OneDrive ⇒ hộp
# «Remove»). Lượt nền treo quá HAN_KHOA_GIAY ⇒ khoá coi như chết, lượt sau được lấy lại.
THU_MUC_KHOA = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
TEP_KHOA = THU_MUC_KHOA / "day-do-song-cloud.khoa"
HAN_KHOA_GIAY = 30 * 60
# Kết quả lượt nền: GHI ĐÈ một tệp trong state/ (git bỏ qua, không tạo-rồi-xoá) — để lần kiểm sau báo lượt nền hỏng.
TEP_KET_QUA = REPO / "state" / "day-do-song-cloud.json"


def thuoc_danh_sach_trang(rel: str) -> bool:
    rel = rel.replace("\\", "/")
    if rel in TEP_DO_SONG:
        return True
    for thu_muc, duoi in THU_MUC_DO_SONG:
        dau, _, ten = rel.partition("/")
        if dau == thu_muc and ten and "/" not in ten and ten.endswith(duoi):
            return True
    return False


def _git(repo: Path, *args: str, timeout: int = 60) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def tep_cho_commit(repo: Path) -> tuple[list[str], list[str]]:
    """(tệp danh sách trắng đã đổi/mới, tệp danh sách trắng bị XOÁ — không tự commit việc xoá)."""
    r = _git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    doi, xoa = [], []
    muc = r.stdout.split("\0")
    i = 0
    while i < len(muc):
        m = muc[i]
        i += 1
        if len(m) < 4:
            continue
        trang_thai, rel = m[:2], m[3:]
        if trang_thai[0] in "RC":   # đổi tên: mục kế là đường dẫn cũ
            i += 1
        if not thuoc_danh_sach_trang(rel):
            continue
        (xoa if "D" in trang_thai else doi).append(rel)
    return sorted(doi), sorted(xoa)


def commit_chua_day(repo: Path) -> tuple[list[str], list[str]]:
    """(commit chỉ chạm danh sách trắng, commit chạm tệp khác) có trên HEAD mà chưa có trên origin/master."""
    r = _git(repo, "rev-list", "--reverse", f"origin/{NHANH}..HEAD")
    sach, la = [], []
    for c in r.stdout.split():
        tep = _git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", c).stdout.split()
        (sach if tep and all(thuoc_danh_sach_trang(t) for t in tep) else la).append(c)
    return sach, la


def _sinh_guong(repo: Path, ep_ghi: bool) -> int:
    lenh = [PY, str(repo / "tools" / "xuat_trang_thai_cloud.py"), "--im-khi-on"] + (["--ep-ghi"] if ep_ghi else [])
    return subprocess.run(lenh, cwd=repo, timeout=900).returncode


def _an_toan(repo: Path) -> int:
    return subprocess.run([PY, str(repo / "tools" / "sync_safety_check.py")], cwd=repo, timeout=600,
                          capture_output=True).returncode


def chay(repo: Path, *, ap_dung: bool, im: bool = False, ep_ghi: bool = False, dash: Path | None = None,
         sinh_guong: Callable[[Path, bool], int] = _sinh_guong, an_toan: Callable[[Path], int] = _an_toan,
         moi_truong: dict | None = None) -> int:
    env = os.environ if moi_truong is None else moi_truong
    noi = (lambda *x: None) if im else print

    if str(env.get("CLAUDE_CODE_REMOTE", "")).lower() == "true":
        noi("⚪ phiên Cloud — đẩy dữ liệu đo sống chỉ chạy trên máy có EBM-Dashboards/ (Mac).")
        return 0
    dash = dash or (repo / "EBM-Dashboards")
    if not dash.is_dir():
        noi(f"⚪ không thấy {dash} — máy này không có kho chứng cứ, không có gì để đẩy.")
        return 0
    nhanh = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if nhanh != NHANH:
        print(f"⚠ cây gốc đang ở nhánh «{nhanh}», không phải {NHANH} — không tự commit dữ liệu đo sống.")
        return 2

    if ap_dung:
        try:
            lay = _git(repo, "fetch", "-q", "origin", NHANH, timeout=120)
        except subprocess.TimeoutExpired:
            lay = None
        if lay is None or lay.returncode != 0:
            print("🟡 không hỏi được GitHub (mạng?) — chưa commit, lượt sau thử lại.")
            return 1
        sau = _git(repo, "rev-list", "--count", f"HEAD..origin/{NHANH}").stdout.strip()
        if sau not in ("", "0"):
            tua = _git(repo, "merge", "--ff-only", "-q", f"origin/{NHANH}")
            if tua.returncode != 0:
                print(f"⚠ {NHANH} không tua nhanh được theo origin (có thay đổi trùng tệp hoặc lệch nhánh) — dừng, "
                      f"không commit. Xem: git status -sb")
                return 2
        sinh_guong(repo, ep_ghi)

    doi, xoa = tep_cho_commit(repo)
    sach, la = commit_chua_day(repo)
    if la:
        print(f"⚠ {NHANH} có {len(la)} commit cục bộ chưa đẩy chạm tệp NGOÀI danh sách đo sống — không tự đẩy "
              f"(việc của bác sĩ/phiên khác). Xem: git log origin/{NHANH}..HEAD")
        return 2
    for rel in xoa:
        print(f"⚠ {rel} bị xoá — không tự commit việc xoá; bác sĩ xem lại.")
    if not doi and not sach:
        noi("🟢 dữ liệu đo sống trên GitHub đã khớp máy này.")
        return 0
    if not ap_dung:
        print("DỮ LIỆU ĐO SỐNG CHƯA LÊN GITHUB (phiên Cloud đang nhìn bản cũ):")
        for rel in doi:
            print(f"   • {rel}")
        if sach:
            print(f"   • {len(sach)} commit đo sống cục bộ chưa đẩy")
        print("   → python3 tools/day_do_song_cloud.py --ap-dung")
        return 1

    if doi:
        if an_toan(repo) >= 2:
            print("🔴 sync_safety_check báo DỪNG — không commit (đợi OneDrive xanh).")
            return 2
        _git(repo, "add", "--", *doi)
        ngay = dt.date.today().strftime("%d/%m/%Y")
        than = "Tệp: " + ", ".join(doi) + "\n\nTự động trên Mac bằng tools/day_do_song_cloud.py (chỉ danh sách trắng đo sống)."
        # 16/12/2026: commit THEO ĐƯỜNG DẪN (`-- <tệp>`), không commit cả chỉ mục — lượt nền chạy song song phiên khác,
        # tệp người khác đã `git add` (vd tu_keo_repo nhận tệp giống từng byte trước khi tua nhanh) không được lọt vào.
        cm = _git(repo, "commit", "-q", "-m", f"chore(do-song): gương Cloud + sổ nguồn + cảnh báo ({ngay}, tự động trên Mac)",
                  "-m", than, "--", *doi, timeout=900)
        if cm.returncode != 0:
            _git(repo, "reset", "-q", "--", *doi)
            print("🔴 hook pre-commit chặn commit dữ liệu đo sống — đã bỏ stage, không đẩy gì:")
            print((cm.stdout + cm.stderr).strip()[-1500:])
            return 3
        print(f"✓ đã commit {len(doi)} tệp đo sống.")
    try:
        day = _git(repo, "push", "-q", "origin", f"HEAD:{NHANH}", timeout=180)
    except subprocess.TimeoutExpired:
        day = None
    if day is None or day.returncode != 0:
        print("🟡 đẩy lên GitHub lỗi (mạng?) — commit giữ cục bộ, lượt sau đẩy tiếp.")
        return 1
    print("✓ đã đẩy dữ liệu đo sống lên GitHub — phiên Cloud sẽ thấy trạng thái mới.")
    return 0


# ───────────────────────────── chạy ở nền (16/12/2026) ─────────────────────────────
def khoa_dang_chay(tep: Path | None = None, bay_gio: float | None = None) -> bool:
    tep = tep or TEP_KHOA
    try:
        return (bay_gio if bay_gio is not None else time.time()) - tep.stat().st_mtime < HAN_KHOA_GIAY
    except OSError:
        return False


def lay_khoa(tep: Path | None = None) -> bool:
    """Tạo khoá NGUYÊN TỬ (O_EXCL). Khoá cũ quá hạn ⇒ dọn rồi lấy lại. Đang có lượt khác ⇒ False."""
    tep = tep or TEP_KHOA
    try:
        tep.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        return False
    if tep.exists() and not khoa_dang_chay(tep):
        try:
            tep.unlink()
        except OSError:
            pass
    try:
        fd = os.open(str(tep), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(str(os.getpid()))
    return True


def nha_khoa(tep: Path | None = None) -> None:
    try:
        (tep or TEP_KHOA).unlink()
    except OSError:
        pass


def _tach(lenh: list[str]) -> None:
    """Chạy `lenh` ở tiến trình NỀN tách hẳn khỏi hook (không bị cắt khi hook hết 60 giây), nhường CPU."""
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(REPO)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000
    else:
        kw["start_new_session"] = True
        kw["preexec_fn"] = lambda: os.nice(10)
    subprocess.Popen(lenh, **kw)


def co_viec(repo: Path) -> bool:
    """Kiểm NHANH (không sinh gương, không mạng): còn tệp đo sống đổi/mới hoặc commit đo sống chưa đẩy."""
    doi, _xoa = tep_cho_commit(repo)
    sach, _la = commit_chua_day(repo)
    return bool(doi or sach)


def phong_nen(repo: Path = REPO, *, spawner: Callable[[list[str]], None] | None = None, tep_khoa: Path | None = None,
              moi_truong: dict | None = None) -> str:
    """Có việc ⇒ phóng `--ap-dung --trong-nen` ở nền. Trả «khong_viec» · «da_phong» · «dang_chay» · «loi_phong» · «cloud»."""
    env = os.environ if moi_truong is None else moi_truong
    if str(env.get("CLAUDE_CODE_REMOTE", "")).lower() == "true":
        return "cloud"
    if not co_viec(repo):
        return "khong_viec"
    tep_khoa = tep_khoa or TEP_KHOA
    if not lay_khoa(tep_khoa):
        return "dang_chay"
    lenh = [PY, str(Path(__file__).resolve()), "--ap-dung", "--im-khi-on", "--trong-nen"]
    try:
        (spawner or _tach)(lenh)
    except OSError:
        nha_khoa(tep_khoa)
        return "loi_phong"
    return "da_phong"


def ghi_ket_qua(ma: int, dau_ra: str, tep: Path | None = None) -> None:
    tep = tep or TEP_KET_QUA
    try:
        tep.parent.mkdir(parents=True, exist_ok=True)
        tam = tep.with_name(tep.name + ".tam")
        with open(tam, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"luc": dt.datetime.now().isoformat(timespec="seconds"), "ma": ma,
                                "dau_ra": dau_ra.strip()[-2000:]}, ensure_ascii=False, indent=1) + "\n")
        os.replace(tam, tep)
    except OSError:
        pass


def doc_ket_qua(tep: Path | None = None) -> dict | None:
    try:
        d = json.loads((tep or TEP_KET_QUA).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def chay_trong_nen(repo: Path = REPO, *, tep_khoa: Path | None = None, tep_ket_qua: Path | None = None, **kw) -> int:
    """Thân lượt nền: chạy `--ap-dung`, ghi kết quả (kể cả khi văng lỗi), LUÔN nhả khoá."""
    buf = io.StringIO()
    ma = 99
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            ma = chay(repo, ap_dung=True, im=True, **kw)
    except Exception as e:                                   # noqa: BLE001 — lượt nền không có ai đọc traceback
        buf.write(f"\nlượt nền văng lỗi: {type(e).__name__}: {e}")
    finally:
        ghi_ket_qua(ma, buf.getvalue(), tep_ket_qua)
        nha_khoa(tep_khoa)
    return ma


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đẩy dữ liệu đo sống (gương Cloud, sổ nguồn, cảnh báo) lên GitHub")
    ap.add_argument("--ap-dung", action="store_true", help="sinh lại gương, commit + push (mặc định chạy thử)")
    ap.add_argument("--im-khi-on", action="store_true", help="chỉ nói khi có việc")
    ap.add_argument("--ep-ghi", action="store_true", help="ép sinh lại gương (truyền cho xuat_trang_thai_cloud.py)")
    ap.add_argument("--phong-nen", action="store_true",
                    help="có việc ⇒ phóng --ap-dung ở tiến trình nền tách rời (cho hook SessionStart 60 giây)")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.trong_nen:
        return chay_trong_nen(REPO, ep_ghi=a.ep_ghi)
    if a.phong_nen:
        kq = phong_nen(REPO)
        if not a.im_khi_on or kq in ("dang_chay", "loi_phong"):
            print({"khong_viec": "🟢 dữ liệu đo sống trên GitHub đã khớp máy này.",
                   "da_phong": "▸ đã phóng lượt đẩy dữ liệu đo sống ở nền (kết quả: state/day-do-song-cloud.json).",
                   "dang_chay": "▸ lượt đẩy dữ liệu đo sống đang chạy ở nền — không phóng thêm.",
                   "loi_phong": "🟡 không tạo được tiến trình nền — chạy tay: python3 tools/day_do_song_cloud.py --ap-dung",
                   "cloud": "⚪ phiên Cloud — không đẩy dữ liệu đo sống."}[kq])
        return 1 if kq == "loi_phong" else 0
    if a.ap_dung:
        if not lay_khoa():
            print("▸ lượt đẩy dữ liệu đo sống đang chạy ở nền — đợi xong rồi chạy lại.")
            return 1
        try:
            return chay(REPO, ap_dung=True, im=a.im_khi_on, ep_ghi=a.ep_ghi)
        finally:
            nha_khoa()
    ma = chay(REPO, ap_dung=False, im=a.im_khi_on, ep_ghi=a.ep_ghi)
    if ma != 0:
        _bao_luot_nen_hong()
    return ma


def _bao_luot_nen_hong(tep: Path | None = None) -> None:
    """Còn việc mà lượt nền gần nhất KHÔNG đẩy được ⇒ in nguyên nhân (15 ngày im lặng 29/11–16/12 là vì không ai thấy)."""
    kq = doc_ket_qua(tep)
    if kq and kq.get("ma") not in (0, None):
        print(f"   ⚠ lượt nền gần nhất ({kq.get('luc')}) kết thúc mã {kq.get('ma')}: "
              + " | ".join(str(kq.get("dau_ra") or "").splitlines()[-4:]))


if __name__ == "__main__":
    raise SystemExit(main())
