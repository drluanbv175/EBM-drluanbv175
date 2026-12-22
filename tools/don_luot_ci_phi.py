#!/usr/bin/env python3
"""Dọn lượt GitHub Actions của hai repo — huỷ hẳn lượt PHÍ, chạy lại lượt hỏng CHỈ VÌ THIẾU MÁY (21–22/12/2026).

Sự cố 21/12/2026 (bác sĩ: «Tác vụ PR rất chậm», rồi «Giải quyết công cụ huỷ hẳn lượt CI phí»):
  - Tài khoản GitHub Free chỉ cho 20 job chạy CÙNG LÚC, dùng CHUNG cho repo y khoa và repo gốc. Đo 17:10: đúng 20 job
    đang chạy, 374 job xếp hàng; mỗi lần đẩy PR repo y khoa tạo ≈ 74 job (gia-lap 60 · đột biến 7 · offline-ci 7).
  - Bẫy khuếch đại: workflow dùng `concurrency` + `cancel-in-progress`, và job tổng hợp (`ci-ok`, `gia-lap-ok`,
    `dot-bien`) chạy với `if: always()`. Đẩy commit mới ⇒ lượt cũ bị huỷ NHƯNG job tổng hợp của nó vẫn phải CHỜ MÁY để
    chạy; trong lúc đó nhóm concurrency giữ lượt MỚI ở «pending» — hàng đợi bão hoà thì là hàng giờ. Lượt của PR đã
    gộp cũng còn job tổng hợp xếp hàng, chiếm suất của PR khác.
  - Vá tay 21/12: `force-cancel` 5 lượt ⇒ 3 lượt mới của PR#735 lập tức rời «pending» vào hàng.
  KHÔNG đổi `if: always()` thành `!cancelled()`: job bị bỏ qua (skipped) được GitHub tính là QUA check bắt buộc ⇒ một
  lượt bị huỷ trên đúng đầu PR có thể cho gộp mà chưa kiểm. Công cụ này gỡ bẫy từ NGOÀI (gh API), không đụng workflow.

LUẬT PHÂN LOẠI (`phan_loai`) — chỉ hai loại là PHÍ, mọi thứ khác GIỮ:
  PHÍ (a) lượt của nhánh mà mọi PR cùng tên nhánh đều đã MERGED/CLOSED;
  PHÍ (b) lượt có `head_sha` khác đầu hiện hành của PR đang MỞ (đầu PR đã bị thay bằng commit mới).
  GIỮ: lượt đã xong · lượt từ fork · sự kiện không phải pull_request/push (lịch, chạy tay workflow_dispatch, …) ·
       push lên nhánh nền · nhánh chưa có PR (chưa biết) · lượt trên đúng đầu PR đang mở.
CHẠY LẠI LƯỢT THIẾU MÁY (22/12/2026, bác sĩ: «PR đỏ», «PR vẫn đỏ lại»): GitHub không cấp được máy macOS trong 15 phút thì tự
huỷ job («The job was not acquired by Runner of type hosted even after multiple attempts»), `ci-ok` đỏ theo dù chưa dòng mã
nào chạy. Đo tối 22/12: 18/52 job macOS đã kết thúc bị như vậy; #879 đỏ ba lần liền trong khi cả ba lane Linux/Windows xanh.
Chỉ chạy lại khi ĐỦ mọi điều (`xet_thieu_may`): lượt đứng đúng đầu một PR đang mở · mọi job hỏng (trừ job tổng hợp
`JOB_TONG_HOP`) đều chưa từng có máy VÀ mang đúng câu chú thích trên của GitHub · chưa quá `TRAN_LAN_CHAY` lần. Một job hỏng
thật ⇒ KHÔNG chạy lại (không che lỗi bằng cách thử tới khi xanh). Quá trần ⇒ báo, mã 1. Cổng `ci-ok` giữ nguyên.
AN TOÀN:
  - Lấy danh sách LƯỢT TRƯỚC rồi mới lấy PR: đầu PR đọc được luôn mới bằng hoặc hơn mọi lượt đã thấy — không bao giờ
    coi lượt của commit MỚI là «đầu đã bị thay» vì đọc PR trước một lần đẩy.
  - Ngay trước khi huỷ, đọc lại TỪNG PR (`gh pr view`): PR mở lại mà đầu trùng lượt ⇒ bỏ qua, không huỷ.
  - Mặc định CHẠY KHÔ. `--ap-dung` mới huỷ, rồi xác nhận có giới hạn (≤ 30 giây) rằng lượt đã thật sự kết thúc.
  - Lỗi mạng / gh ⇒ mã 3 «chưa đo được», không bao giờ báo sạch (CLAUDE.md §0.2).

Nối dây: `tools/tu_sua_chua.py` gọi `--kiem-nhanh` (không mạng, đọc kết quả lượt nền) và `--phong-nen` (phóng
`--ap-dung` ở tiến trình nền tách rời — hook SessionStart chỉ có 60 giây). Khoá chống chạy chồng ở `~/.claude/ebm-khoa/`
(ngoài OneDrive); kết quả lượt nền ghi đè `state/don-luot-ci-phi.json` (git bỏ qua).

Cách dùng:
  python3 tools/don_luot_ci_phi.py                         # chạy khô: in lượt PHÍ + lượt thiếu máy + đếm lượt giữ theo lý do
  python3 tools/don_luot_ci_phi.py --ap-dung               # huỷ hẳn lượt PHÍ (xác nhận ≤ 30 giây), chạy lại lượt thiếu máy
  python3 tools/don_luot_ci_phi.py --kiem-nhanh --im-khi-on   # cho tu_sua_chua (không mạng)
  python3 tools/don_luot_ci_phi.py --phong-nen --im-khi-on    # cho tu_sua_chua (phóng lượt nền)
Mã thoát: 0 sạch/đã dọn xong · 1 còn việc (chạy khô), huỷ/chạy lại chưa xong hoặc lượt thiếu máy quá trần · 3 chưa đo được.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import io
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (OSError, ValueError):
        pass

REPO = Path(__file__).resolve().parent.parent
PY = sys.executable

# repo → nhánh nền (push lên đây luôn GIỮ: kiểm khoá hệ thống đọc `ci-ok` của HEAD nhánh nền).
REPOS: dict[str, frozenset[str]] = {
    "drluanbv175/medical-ebm-automation": frozenset({"feat/r1-1-2-design-gap-remediation", "master", "main"}),
    "drluanbv175/EBM-drluanbv175": frozenset({"master", "main"}),
}
TRANG_THAI_CHUA_XONG = ("queued", "in_progress", "pending", "waiting")
SU_KIEN_XET = frozenset({"pull_request", "pull_request_target", "push"})
GIU, PHI = "giu", "phi"
CHAY_LAI, QUA_TRAN = "chay_lai", "qua_tran"
# Job chỉ tổng hợp kết quả job khác (`needs` + `if: always()`): đỏ THEO job khác, không phải bằng chứng hỏng riêng.
JOB_TONG_HOP = frozenset({"ci-ok", "gia-lap-ok", "dot-bien"})
CAU_THIEU_MAY = "was not acquired by Runner"   # chú thích của GitHub khi hết giờ chờ máy — bằng chứng DUY NHẤT được nhận
KET_LUAN_KHONG_HONG = frozenset({"success", "skipped", "neutral"})
TRAN_LAN_CHAY = 6              # tổng số lần chạy của một lượt (GitHub: run_attempt); tới trần thì báo, không chạy nữa
TUOI_LUOT_HONG_GIO = 48

CHU_KY_GIAY = 20 * 60          # tu_sua_chua: lượt nền gần nhất cũ hơn mức này ⇒ phóng lượt mới
HAN_XAC_NHAN_GIAY = 30         # --ap-dung: chờ tối đa bấy nhiêu để thấy lượt đã huỷ thật sự kết thúc
NHIP_XAC_NHAN_GIAY = 5

THU_MUC_KHOA = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
TEP_KHOA = THU_MUC_KHOA / "don-luot-ci-phi.khoa"
HAN_KHOA_GIAY = 15 * 60
TEP_KET_QUA = REPO / "state" / "don-luot-ci-phi.json"

Goi = Callable[[list[str]], str]


class KhongDoDuoc(RuntimeError):
    """gh hỏng / mạng hỏng / JSON hỏng — kết luận phải là «chưa đo được», không phải «sạch»."""


# ───────────────────────────── gọi gh (có thử lại) ─────────────────────────────
def _gh(args: list[str], *, giay: int = 30, lan: int = 3) -> str:
    """Gọi `gh`, thử lại khi lỗi/hết giờ (nghỉ 2 s, 4 s). Hỏng hẳn ⇒ KhongDoDuoc."""
    loi = ""
    for i in range(lan):
        try:
            r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=giay)
        except (OSError, subprocess.SubprocessError) as e:
            loi = f"{type(e).__name__}: {e}"
        else:
            if r.returncode == 0:
                return r.stdout
            loi = (r.stderr or r.stdout or "").strip()[-300:]
        if i < lan - 1:
            time.sleep(2 * (i + 1))
    raise KhongDoDuoc(f"gh {' '.join(args[:4])}: {loi}")


def _json(van_ban: str) -> Any:
    try:
        return json.loads(van_ban)
    except ValueError as e:
        raise KhongDoDuoc(f"JSON hỏng từ gh: {e}") from e


def lay_luot(repo: str, goi: Goi = _gh) -> list[dict]:
    """Mọi lượt CHƯA XONG của repo (mỗi trạng thái một truy vấn, phân trang; gộp theo id)."""
    theo_id: dict[int, dict] = {}
    for st in TRANG_THAI_CHUA_XONG:
        ra = goi(["api", "--paginate", "--jq", ".workflow_runs[]",
                  f"repos/{repo}/actions/runs?status={st}&per_page=100"])
        for dong in ra.splitlines():
            if dong.strip():
                r = _json(dong)
                theo_id[r["id"]] = r
    return list(theo_id.values())


def lay_pr(repo: str, goi: Goi = _gh) -> dict[str, list[dict]]:
    """PR (mọi trạng thái, 300 gần nhất) của CHÍNH repo, gom theo tên nhánh đầu. PR từ fork bị bỏ."""
    chu = repo.split("/")[0].lower()
    ds = _json(goi(["pr", "list", "-R", repo, "--state", "all", "-L", "300", "--json",
                    "number,state,headRefName,headRefOid,headRepositoryOwner,updatedAt"]))
    theo_nhanh: dict[str, list[dict]] = {}
    for p in ds:
        if ((p.get("headRepositoryOwner") or {}).get("login") or "").lower() != chu:
            continue
        theo_nhanh.setdefault(p["headRefName"], []).append(p)
    return theo_nhanh


# ───────────────────────────── phân loại (hàm thuần) ─────────────────────────────
def phan_loai(run: dict, pr_theo_nhanh: dict[str, list[dict]], nhanh_nen: frozenset[str], repo: str
              ) -> tuple[str, str, str, dict | None]:
    """Trả (GIU|PHI, mã lý do, lý do đọc được, PR căn cứ). Luật đầy đủ ở docstring tệp."""
    if run.get("status") == "completed":
        return GIU, "da_xong", "lượt đã xong", None
    if ((run.get("head_repository") or {}).get("full_name") or "").lower() != repo.lower():
        return GIU, "fork", "lượt từ fork — không xét", None
    su_kien = run.get("event") or ""
    if su_kien not in SU_KIEN_XET:
        return GIU, "su_kien_khac", f"sự kiện «{su_kien}» (lịch · chạy tay · khác) — luôn giữ", None
    nhanh = run.get("head_branch") or ""
    if su_kien == "push" and nhanh in nhanh_nen:
        return GIU, "nhanh_nen", "push lên nhánh nền — luôn giữ", None
    ds = pr_theo_nhanh.get(nhanh) or []
    if not ds:
        return GIU, "chua_pr", "nhánh chưa có PR — chưa biết, giữ", None
    mo = [p for p in ds if p.get("state") == "OPEN"]
    sha = run.get("head_sha") or ""
    if mo:
        for p in mo:
            if p.get("headRefOid") == sha:
                return GIU, "dau_hien_hanh", f"PR#{p['number']} — đúng đầu hiện hành", p
        p = mo[0]
        return (PHI, "dau_bi_thay",
                f"PR#{p['number']} đầu đã bị thay ({sha[:8]} ≠ {str(p.get('headRefOid'))[:8]})", p)
    p = max(ds, key=lambda x: x.get("updatedAt") or "")
    return PHI, "pr_dong", f"PR#{p['number']} đã {str(p.get('state')).lower()}", p


def phan_loai_repo(repo: str, goi: Goi = _gh) -> list[tuple[dict, str, str, str, dict | None]]:
    """LƯỢT trước, PR sau (xem AN TOÀN ở docstring) — đảo thứ tự là có thể huỷ nhầm lượt của commit mới."""
    luot = lay_luot(repo, goi)
    pr = lay_pr(repo, goi)
    nen = REPOS.get(repo, frozenset({"master", "main"}))
    return [(r, *phan_loai(r, pr, nen, repo)) for r in sorted(luot, key=lambda x: x.get("created_at") or "")]


# ───────────────────────────── huỷ hẳn + xác nhận ─────────────────────────────
def con_phi_sau_khi_doc_lai(repo: str, run: dict, pr: dict, goi: Goi = _gh) -> bool:
    """Đọc lại PR ngay trước khi huỷ: PR đang mở mà đầu TRÙNG lượt ⇒ không còn phí (đừng huỷ)."""
    p = _json(goi(["pr", "view", str(pr["number"]), "-R", repo, "--json", "state,headRefOid"]))
    return not (p.get("state") == "OPEN" and p.get("headRefOid") == run.get("head_sha"))


def huy_hang(repo: str, phi: list[tuple[dict, dict]], goi: Goi = _gh,
             ngu: Callable[[float], None] = time.sleep, dong_ho: Callable[[], float] = time.monotonic
             ) -> tuple[list[int], list[int], list[int]]:
    """Huỷ hẳn từng lượt PHÍ (đã đọc lại PR). Trả (đã kết thúc, chưa xác nhận trong hạn, bỏ qua vì hết phí)."""
    yeu_cau: list[int] = []
    bo_qua: list[int] = []
    for run, pr in phi:
        if not con_phi_sau_khi_doc_lai(repo, run, pr, goi):
            bo_qua.append(run["id"])
            continue
        try:
            goi(["api", "-X", "POST", f"repos/{repo}/actions/runs/{run['id']}/force-cancel"])
        except KhongDoDuoc:
            pass  # lượt có thể vừa tự xong (409) — phần xác nhận bên dưới sẽ phân xử
        yeu_cau.append(run["id"])
    con = set(yeu_cau)
    het_han = dong_ho() + HAN_XAC_NHAN_GIAY
    while True:
        for i in sorted(con):
            try:
                if goi(["api", f"repos/{repo}/actions/runs/{i}", "--jq", ".status"]).strip() == "completed":
                    con.discard(i)
            except KhongDoDuoc:
                pass
        if not con or dong_ho() >= het_han:
            break
        ngu(NHIP_XAC_NHAN_GIAY)
    xong = [i for i in yeu_cau if i not in con]
    return xong, sorted(con), bo_qua


# ───────────────────────────── chạy lại lượt hỏng chỉ vì thiếu máy ─────────────────────────────
def lay_luot_hong(repo: str, goi: Goi = _gh, bay_gio: float | None = None) -> list[dict]:
    """Lượt đã KẾT THÚC đỏ/bị huỷ, tạo trong `TUOI_LUOT_HONG_GIO` giờ gần nhất (gộp theo id)."""
    t = dt.datetime.fromtimestamp(time.time() if bay_gio is None else bay_gio, dt.timezone.utc)
    moc = (t - dt.timedelta(hours=TUOI_LUOT_HONG_GIO)).strftime("%Y-%m-%dT%H:%M:%SZ")
    theo_id: dict[int, dict] = {}
    for kl in ("failure", "cancelled"):
        ra = goi(["api", "--paginate", "--jq", ".workflow_runs[]",
                  f"repos/{repo}/actions/runs?status={kl}&per_page=100&created=%3E%3D{moc}"])
        for dong in ra.splitlines():
            if dong.strip():
                r = _json(dong)
                theo_id[r["id"]] = r
    return list(theo_id.values())


def lay_job(repo: str, id_luot: int, goi: Goi = _gh) -> list[dict]:
    """Job của LẦN CHẠY mới nhất trong lượt."""
    ra = goi(["api", "--paginate", "--jq", ".jobs[]",
              f"repos/{repo}/actions/runs/{id_luot}/jobs?filter=latest&per_page=100"])
    return [_json(d) for d in ra.splitlines() if d.strip()]


def co_chu_thich_thieu_may(repo: str, id_job: int, goi: Goi = _gh) -> bool:
    ra = _json(goi(["api", f"repos/{repo}/check-runs/{id_job}/annotations"]))
    return any(CAU_THIEU_MAY in str(c.get("message") or "") for c in ra)


def xet_thieu_may(run: dict, jobs: list[dict], thieu_may: Callable[[int], bool]) -> tuple[str, str]:
    """(CHAY_LAI | QUA_TRAN | GIU, lý do). GIU là mặc định: chỉ một job không chứng minh được là thiếu máy cũng đủ giữ."""
    hong = [j for j in jobs if j.get("conclusion") not in KET_LUAN_KHONG_HONG and j.get("name") not in JOB_TONG_HOP]
    if not hong:
        return GIU, "không có job hỏng nào ngoài job tổng hợp"
    for j in hong:
        chua_chay = j.get("conclusion") == "cancelled" and not j.get("runner_name") and not j.get("steps")
        if not chua_chay or not thieu_may(j["id"]):
            return GIU, f"job «{j.get('name')}» hỏng không phải vì thiếu máy"
    ten = ", ".join(sorted(str(j.get("name")) for j in hong))
    lan = int(run.get("run_attempt") or 1)
    if lan >= TRAN_LAN_CHAY:
        return QUA_TRAN, f"{ten}: đã chạy {lan} lần vẫn không được cấp máy"
    return CHAY_LAI, f"{ten}: GitHub không cấp máy (lần chạy {lan}/{TRAN_LAN_CHAY})"


def tim_thieu_may(repo: str, goi: Goi = _gh, bay_gio: float | None = None) -> list[tuple[dict, dict, str, str]]:
    """[(lượt, PR đang mở, CHAY_LAI|QUA_TRAN, lý do)] — chỉ lượt đứng ĐÚNG đầu PR đang mở, mới nhất của mỗi workflow."""
    hong = lay_luot_hong(repo, goi, bay_gio)
    if not hong:
        return []
    dau = {(nhanh, p.get("headRefOid")): p for nhanh, ds in lay_pr(repo, goi).items() for p in ds if p.get("state") == "OPEN"}
    ra = []
    for r in sorted(hong, key=lambda x: x.get("created_at") or ""):
        p = dau.get((r.get("head_branch"), r.get("head_sha")))
        if (p is None or r.get("event") not in SU_KIEN_XET
                or ((r.get("head_repository") or {}).get("full_name") or "").lower() != repo.lower()):
            continue
        nhom, ly = xet_thieu_may(r, lay_job(repo, r["id"], goi), lambda i: co_chu_thich_thieu_may(repo, i, goi))
        if nhom != GIU:
            ra.append((r, p, nhom, f"PR#{p['number']} — {ly}"))
    return ra


def chay_lai(repo: str, run: dict, pr: dict, goi: Goi = _gh) -> str:
    """Chạy lại riêng job hỏng. Trả «da_chay_lai» · «bo_qua» (PR vừa đổi/đóng) · «loi»."""
    if con_phi_sau_khi_doc_lai(repo, run, pr, goi):
        return "bo_qua"
    try:
        goi(["api", "-X", "POST", f"repos/{repo}/actions/runs/{run['id']}/rerun-failed-jobs"])
        return "da_chay_lai"
    except KhongDoDuoc:
        # Có thể đã được chạy lại (người khác bấm trước, hoặc lần gọi đầu thành công mà mất phản hồi) ⇒ hỏi trạng thái.
        try:
            tt = goi(["api", f"repos/{repo}/actions/runs/{run['id']}", "--jq", ".status"]).strip()
        except KhongDoDuoc:
            return "loi"
        return "da_chay_lai" if tt and tt != "completed" else "loi"


# ───────────────────────────── một lượt dọn ─────────────────────────────
def chay(*, ap_dung: bool, im: bool, goi: Goi = _gh, repos: dict[str, frozenset[str]] | None = None,
         ngu: Callable[[float], None] = time.sleep, dong_ho: Callable[[], float] = time.monotonic) -> int:
    repos = REPOS if repos is None else repos
    ket: dict[str, list] = {}
    thieu: dict[str, list] = {}
    try:
        for repo in repos:
            ket[repo] = phan_loai_repo(repo, goi)
            thieu[repo] = tim_thieu_may(repo, goi)
    except KhongDoDuoc as e:
        print(f"⚪ CHƯA ĐO ĐƯỢC lượt CI (không phải «sạch»): {e}")
        return 3

    tong = sum(len(v) for v in ket.values())
    phi = {repo: [(r, pr, ly) for r, nhom, _ma, ly, pr in v if nhom == PHI] for repo, v in ket.items()}
    so_phi = sum(len(v) for v in phi.values())
    so_thieu = sum(len(v) for v in thieu.values())
    if im and not so_phi and not so_thieu:
        return 0
    print(f"DỌN LƯỢT CI PHÍ — {len(ket)} repo · {tong} lượt chưa xong · {so_phi} PHÍ · {tong - so_phi} giữ"
          + (f" · {so_thieu} lượt đỏ chỉ vì THIẾU MÁY" if so_thieu else ""))
    for repo, ds in phi.items():
        for r, _pr, ly in ds:
            print(f"  PHÍ  {repo.split('/')[1][:12]:12} {r['id']}  {str(r.get('event'))[:12]:12} "
                  f"{str(r.get('name'))[:22]:22} [{r.get('head_branch')}]  {ly}")
    if not im:
        dem: dict[str, int] = {}
        for v in ket.values():
            for _r, nhom, ma, _ly, _pr in v:
                if nhom == GIU:
                    dem[ma] = dem.get(ma, 0) + 1
        if dem:
            print("  giữ: " + " · ".join(f"{k} {n}" for k, n in sorted(dem.items())))
    for repo, ds in thieu.items():
        for r, _pr, nhom, ly in ds:
            print(f"  {'THIẾU MÁY' if nhom == CHAY_LAI else '🟡 QUÁ TRẦN'}  {repo.split('/')[1][:12]:12} {r['id']}  {ly}")
    if not so_phi and not so_thieu:
        print("🟢 Không có lượt CI phí.")
        return 0
    if not ap_dung:
        print("  (chạy khô — thêm --ap-dung để huỷ hẳn lượt phí, chạy lại lượt thiếu máy)")
        return 1

    ma_ra = 0
    try:
        for repo, ds in phi.items():
            if not ds:
                continue
            xong, chua, bo = huy_hang(repo, [(r, pr) for r, pr, _ in ds], goi, ngu, dong_ho)
            print(f"  {repo.split('/')[1]}: đã huỷ hẳn {len(xong)}"
                  + (f" · CHƯA xác nhận trong {HAN_XAC_NHAN_GIAY}s: {', '.join(map(str, chua))}" if chua else "")
                  + (f" · bỏ qua (PR vừa đổi, hết phí): {', '.join(map(str, bo))}" if bo else ""))
            if chua:
                ma_ra = 1
        # Huỷ lượt phí TRƯỚC rồi mới chạy lại: nhường suất máy cho lượt còn cần.
        for repo, ds in thieu.items():
            for r, pr, nhom, _ly in ds:
                if nhom == QUA_TRAN:
                    ma_ra = 1
                    continue
                kq = chay_lai(repo, r, pr, goi)
                print(f"  {repo.split('/')[1]}: lượt {r['id']} (PR#{pr['number']}) — "
                      + {"da_chay_lai": "đã cho chạy lại job thiếu máy", "bo_qua": "bỏ qua (PR vừa đổi)",
                         "loi": "🟡 chưa chạy lại được, lượt sau thử tiếp"}[kq])
                if kq == "loi":
                    ma_ra = 1
    except KhongDoDuoc as e:
        print(f"⚪ CHƯA ĐO ĐƯỢC khi huỷ/chạy lại (không phải «sạch»): {e}")
        return 3
    return ma_ra


# ───────────────────────────── chạy ở nền (cho tu_sua_chua) ─────────────────────────────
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
        with contextlib.suppress(OSError):
            tep.unlink()
    try:
        fd = os.open(str(tep), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(str(os.getpid()))
    return True


def nha_khoa(tep: Path | None = None) -> None:
    with contextlib.suppress(OSError):
        (tep or TEP_KHOA).unlink()


def ghi_ket_qua(ma: int, dau_ra: str, tep: Path | None = None, bay_gio: float | None = None) -> None:
    tep = tep or TEP_KET_QUA
    t = time.time() if bay_gio is None else bay_gio
    try:
        tep.parent.mkdir(parents=True, exist_ok=True)
        tam = tep.with_name(tep.name + ".tam")
        with open(tam, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"luc": dt.datetime.fromtimestamp(t).isoformat(timespec="seconds"), "luc_epoch": t,
                                "ma": ma, "dau_ra": dau_ra.strip()[-2000:]}, ensure_ascii=False, indent=1) + "\n")
        os.replace(tam, tep)
    except OSError:
        pass


def doc_ket_qua(tep: Path | None = None) -> dict | None:
    try:
        d = json.loads((tep or TEP_KET_QUA).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def kiem_nhanh(*, bay_gio: float | None = None, tep_ket_qua: Path | None = None, tep_khoa: Path | None = None,
               co_gh: bool | None = None) -> tuple[int, str]:
    """KHÔNG MẠNG. 0 = không cần phóng; 1 = cần phóng lượt nền (chưa từng chạy · cũ · lượt trước lỗi/chưa xong)."""
    if co_gh is None:
        co_gh = shutil.which("gh") is not None
    if not co_gh:
        return 0, "⚪ máy này không có gh — không áp dụng ở đây."
    t = time.time() if bay_gio is None else bay_gio
    kq = doc_ket_qua(tep_ket_qua)
    if kq is not None and kq.get("ma") != 0:
        # Lượt trước lỗi/chưa xong ⇒ luôn báo, kể cả khi lượt mới đang chạy (không để lỗi cũ ẩn sau «đang dọn»).
        cuoi = " | ".join(str(kq.get("dau_ra") or "").splitlines()[-3:])
        return 1, f"🟡 lượt dọn gần nhất ({kq.get('luc')}) kết thúc mã {kq.get('ma')}: {cuoi}"
    if khoa_dang_chay(tep_khoa, t):
        return 0, "▸ lượt dọn CI phí đang chạy ở nền."
    if kq is None:
        return 1, "▸ chưa có lượt dọn CI phí nào trên máy này."
    try:
        tuoi = t - float(kq.get("luc_epoch"))
    except (TypeError, ValueError):
        return 1, "▸ kết quả lượt dọn hỏng — chạy lại."
    if tuoi > CHU_KY_GIAY:
        return 1, f"▸ lượt dọn CI phí gần nhất đã {int(tuoi // 60)} phút — cần lượt mới."
    return 0, f"🟢 lượt dọn CI phí gần nhất {kq.get('luc')} sạch."


def _tach(lenh: list[str]) -> None:
    """Chạy `lenh` ở tiến trình NỀN tách hẳn khỏi hook (không bị cắt khi hook hết 60 giây), nhường CPU."""
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL,
                "cwd": str(REPO)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000
    else:
        kw["start_new_session"] = True
        kw["preexec_fn"] = lambda: os.nice(10)
    subprocess.Popen(lenh, **kw)


def phong_nen(*, spawner: Callable[[list[str]], None] | None = None, tep_khoa: Path | None = None,
              moi_truong: dict | None = None) -> str:
    """Phóng `--ap-dung --trong-nen`. Trả «da_phong» · «dang_chay» · «loi_phong» · «cloud»."""
    env = os.environ if moi_truong is None else moi_truong
    if str(env.get("CLAUDE_CODE_REMOTE", "")).lower() == "true":
        return "cloud"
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


def chay_trong_nen(*, tep_khoa: Path | None = None, tep_ket_qua: Path | None = None, **kw: Any) -> int:
    """Thân lượt nền: chạy `--ap-dung`, ghi kết quả (kể cả khi văng lỗi), LUÔN nhả khoá."""
    buf = io.StringIO()
    ma = 99
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            ma = chay(ap_dung=True, im=False, **kw)
    except Exception as e:  # noqa: BLE001 — lượt nền không có ai đọc traceback
        buf.write(f"\nlượt nền văng lỗi: {type(e).__name__}: {e}")
    finally:
        ghi_ket_qua(ma, buf.getvalue(), tep_ket_qua)
        nha_khoa(tep_khoa)
    return ma


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Huỷ hẳn lượt GitHub Actions PHÍ (PR đã đóng/gộp · đầu PR đã bị thay); chạy lại lượt chỉ thiếu máy")
    ap.add_argument("--ap-dung", action="store_true", help="thật sự huỷ hẳn/chạy lại (mặc định chạy khô)")
    ap.add_argument("--im-khi-on", action="store_true", help="chỉ nói khi có việc")
    ap.add_argument("--kiem-nhanh", action="store_true", help="không mạng: có cần phóng lượt dọn ở nền không")
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ap-dung ở tiến trình nền tách rời")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.trong_nen:
        return chay_trong_nen()
    if a.kiem_nhanh:
        ma, loi = kiem_nhanh()
        if not a.im_khi_on or ma:
            print(loi)
        return ma
    if a.phong_nen:
        kq = phong_nen()
        if not a.im_khi_on or kq in ("dang_chay", "loi_phong"):
            print({"da_phong": "▸ đã phóng lượt dọn CI phí ở nền (kết quả: state/don-luot-ci-phi.json).",
                   "dang_chay": "▸ lượt dọn CI phí đang chạy ở nền — không phóng thêm.",
                   "loi_phong": "🟡 không tạo được tiến trình nền — chạy tay: python3 tools/don_luot_ci_phi.py --ap-dung",
                   "cloud": "⚪ phiên Cloud — không dọn lượt CI."}[kq])
        return 1 if kq == "loi_phong" else 0
    if a.ap_dung:
        if not lay_khoa():
            print("▸ lượt dọn CI phí đang chạy ở nền — đợi xong rồi chạy lại.")
            return 1
        try:
            ma = chay(ap_dung=True, im=a.im_khi_on)
        finally:
            nha_khoa()
        return ma
    return chay(ap_dung=False, im=a.im_khi_on)


if __name__ == "__main__":
    raise SystemExit(main())
