#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GƯƠNG AGENT HAI CHIỀU TỰ ĐỘNG giữa repo gốc và repo y khoa (26/12/2026 — bác sĩ: «Giải quyết cho trọn vẹn và tự động cho tôi»).

VÌ SAO: `dong_bo_agent_y_khoa.py` biết bên nào mới hơn nhưng chỉ chép một chiều (gốc → y khoa) và chỉ khi có người gõ lệnh; chiều y khoa → gốc
phải làm tay. Đo 26/12/2026: chín agent mới hơn ở y khoa nằm chờ, phiên mở từ gốc chạy bản cũ.

LÀM GÌ (chỉ đọc bản đã lên GitHub của hai nhánh chính; không đụng cây chính):
  1. So mã blob từng agent có ở CẢ hai repo; `chieu_lech` cho biết bên mới. Không rõ chiều ⇒ không chép, hòm việc nêu để xem tay.
  2. Bỏ qua tệp vừa đổi dưới CHO_GIO giờ (phiên vừa gộp thường tự mở PR cặp) và tệp đang nằm trong một PR mở ở repo nhận.
  3. Dựng PR trong worktree riêng, chép NGUYÊN BYTE. Về gốc: chạy `enforce_agent_guardrails.py` (phải không đổi gì thêm) và
     `kiem_suc_khoe_agent.py`. Sang y khoa: dùng lại `dong_bo_agent_y_khoa.ap_dung` (sinh lại manifest, `--check`). Dỡ worktree sau khi xong.
  4. Gộp PR của CHÍNH công cụ (tiền tố nhánh `tu-dong/guong-agent-`) khi CI xanh, không xung đột, chỉ chạm tệp gương, và từng agent trong PR
     vẫn trùng byte với bản đang có hiệu lực ở repo nguồn. Nội dung đã được duyệt ở repo nguồn; ở đây không có câu chữ mới.
Agent chỉ có ở một bên không tự chép: đổi số agent là quyết định riêng.

Dùng:  python3 tools/guong_agent_tu_dong.py --kiem        # mã 1 khi có việc (không gọi mạng; tu_sua_chua)
       python3 tools/guong_agent_tu_dong.py --phong-nen   # làm ở nền, kết quả state/guong-agent-tu-dong.json
       python3 tools/guong_agent_tu_dong.py --chay        # làm ngay trong cửa sổ này
Mã thoát: 0 xong hoặc không có việc · 1 còn việc (chờ CI, xem tay) · 2 không đo được · 3 hỏng. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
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

REPO = Path(__file__).resolve().parents[1]
TEP_KET_QUA = REPO / "state" / "guong-agent-tu-dong.json"
TIEN_TO = "tu-dong/guong-agent-"
CHO_GIO = 2            # tệp vừa đổi: nhường phiên vừa gộp tự mở PR cặp
NGHI_PHUT = 30         # cùng một trạng thái lệch: không phóng lại dày hơn
GOC, Y_KHOA = "goc", "y_khoa"


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, Path(__file__).resolve().parent / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


D = _nap("_gatd_dbay", "dong_bo_agent_y_khoa.py")
CN = _nap("_gatd_cnstc", "cap_nhat_skill_theo_chuan.py")
KH = _nap("_gatd_khoa", "don_luot_ci_phi.py")
TEP_KHOA = KH.THU_MUC_KHOA / "guong-agent-tu-dong.khoa"   # ngoài OneDrive


class Ben:
    """Một repo: đường dẫn, nhánh chính, tên trên GitHub."""

    def __init__(self, ma: str, duong: Path, nhanh: str):
        self.ma, self.duong, self.nhanh = ma, duong, nhanh

    @property
    def rev(self) -> str:
        return f"origin/{self.nhanh}"

    def blob(self, rev: str | None = None) -> dict[str, str] | None:
        """{tên agent: mã blob} ở `rev`; None khi git không đọc được."""
        rc, out = D._git(self.duong, "ls-tree", f"{rev or self.rev}:{D.THU_MUC_AGENT}")
        if rc != 0:
            return None
        ra = {}
        for d in out.decode("utf-8", "replace").splitlines():
            dau, _, ten = d.partition("\t")
            if ten.endswith(".md") and len(dau.split()) == 3:
                ra[ten] = dau.split()[2]
        return ra

    def luc_doi(self, ten: str) -> float:
        """Giờ (epoch) commit cuối chạm tệp ở nhánh chính; không đọc được ⇒ bây giờ (coi như vừa đổi, chưa đụng)."""
        rc, out = D._git(self.duong, "log", "-1", "--format=%ct", self.rev, "--", f"{D.THU_MUC_AGENT}/{ten}")
        try:
            return float(out.strip()) if rc == 0 else time.time()
        except ValueError:
            return time.time()


def hai_ben(repo: Path = REPO, mea: Path | None = None) -> tuple[Ben, Ben] | None:
    mea = mea or D.goc_y_khoa(repo)
    if mea is None or not (mea / ".git").exists():
        return None
    return Ben(GOC, repo, "master"), Ben(Y_KHOA, mea, D.NHANH_Y_KHOA)


def do_lech(goc: Ben, yk: Ben) -> dict[str, tuple[str, str]] | None:
    """{tên: (blob gốc, blob y khoa)} của agent có ở cả hai bên mà khác nhau."""
    a, b = goc.blob(), yk.blob()
    if not a or not b:
        return None
    return {t: (a[t], b[t]) for t in sorted(set(a) & set(b)) if a[t] != b[t]}


def van_tay(lech: dict[str, tuple[str, str]]) -> str:
    return hashlib.sha256(json.dumps(lech, sort_keys=True).encode()).hexdigest()[:12]


def xep_chieu(goc: Ben, yk: Ben, lech: dict[str, tuple[str, str]], bay_gio: float | None = None) -> dict[str, list[str]]:
    """{'ve_goc', 'sang_y_khoa', 'xem_tay', 'moi_doi'} — tệp vừa đổi ở bên mới dưới CHO_GIO giờ nằm ở 'moi_doi'."""
    bay_gio = time.time() if bay_gio is None else bay_gio
    ra: dict[str, list[str]] = {"ve_goc": [], "sang_y_khoa": [], "xem_tay": [], "moi_doi": []}
    for t in lech:
        g, y = (D.doc_git(b.duong, f"{b.rev}:{D.THU_MUC_AGENT}/{t}") for b in (goc, yk))
        chieu = D.chieu_lech(t, g, y, repo=goc.duong, rev_goc=goc.rev, mea=yk.duong, rev_y_khoa=yk.rev) if g and y else D.KHONG_RO
        if chieu == D.KHONG_RO:
            ra["xem_tay"].append(t)
            continue
        nguon, cho = (goc, "sang_y_khoa") if chieu == D.GOC_MOI else (yk, "ve_goc")
        ra["moi_doi" if bay_gio - nguon.luc_doi(t) < CHO_GIO * 3600 else cho].append(t)
    return ra


def doc_ket_qua(tep: Path | None = None) -> dict:
    try:
        d = json.loads((tep or TEP_KET_QUA).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def can_chay(lech: dict | None, kq: dict, luc: dt.datetime | None = None) -> bool:
    """Có lệch (hoặc còn PR của công cụ chờ gộp) và lượt gần nhất cho ĐÚNG trạng thái này đã quá NGHI_PHUT."""
    if lech is None or (not lech and not kq.get("cho_gop")):
        return False
    try:
        cu = (luc or dt.datetime.now()) - dt.datetime.fromisoformat(kq["luc"])
        return kq.get("van_tay") != van_tay(lech) or not dt.timedelta(0) <= cu < dt.timedelta(minutes=NGHI_PHUT)
    except (KeyError, TypeError, ValueError):
        return True


def _gh(ben: Ben, *lenh: str, chay=subprocess.run) -> subprocess.CompletedProcess:
    return chay(["gh", *lenh], cwd=ben.duong, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)


def pr_mo(ben: Ben, chay=subprocess.run) -> list[dict] | None:
    r = _gh(ben, "pr", "list", "--state", "open", "--base", ben.nhanh, "--limit", "100", "--json",
            "number,headRefName,headRefOid,isCrossRepository,isDraft,files,mergeable,mergeStateStatus,statusCheckRollup", chay=chay)
    try:
        ds = json.loads(r.stdout) if r.returncode == 0 else None
        return ds if isinstance(ds, list) else None
    except (ValueError, TypeError):
        return None


def agent_trong_pr(pr: dict) -> set[str]:
    dau = D.THU_MUC_AGENT + "/"
    return {str(f.get("path"))[len(dau):] for f in pr.get("files") or [] if str(f.get("path")).startswith(dau)}


def _don(ben: Ben, wt: Path, nhanh: str | None) -> None:
    D._git(ben.duong, "worktree", "remove", "--force", str(wt), timeout=180)
    if nhanh:
        D._git(ben.duong, "branch", "-D", nhanh)


def guong_ve_goc(goc: Ben, yk: Ben, ten: list[str], *, goc_wt: Path | None = None, chay=subprocess.run) -> tuple[int, str]:
    """PR ở repo gốc: chép nguyên byte bản y khoa. Guardrail hay phép kiểm sức khoẻ đòi khác đi ⇒ dừng, không mở PR."""
    nhan = f"{dt.datetime.now():%Y%m%d-%H%M%S}"
    wt, nhanh = (goc_wt or Path.home() / ".ebm-worktrees") / f"goc-guong-agent-{nhan}", f"{TIEN_TO}ve-goc-{nhan}"
    wt.parent.mkdir(parents=True, exist_ok=True)

    def goi(*lenh: str) -> subprocess.CompletedProcess:
        return chay(list(lenh), cwd=wt, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900,
                    env={**os.environ, "EBM_WORKSPACE_ROOT": str(yk.duong.parent), "PYTHONUTF8": "1"})

    if D._git(goc.duong, "worktree", "add", "-q", "-b", nhanh, str(wt), goc.rev, timeout=180)[0] != 0:
        return 3, f"✗ không tạo được worktree {wt}"
    try:
        ban = {t: D.doc_git(yk.duong, f"{yk.rev}:{D.THU_MUC_AGENT}/{t}") for t in ten}
        if any(v is None for v in ban.values()):
            return 3, "✗ không đọc được agent ở repo y khoa"
        for t, nd in ban.items():
            (wt / D.THU_MUC_AGENT / t).write_bytes(nd)
        for tep in ("tools/enforce_agent_guardrails.py", "tools/kiem_suc_khoe_agent.py"):
            r = goi(sys.executable, "-B", tep)
            if r.returncode != 0:
                return 3, f"✗ {tep} không đạt: {((r.stdout or '') + (r.stderr or '')).strip()[-400:]}"
        lech = [t for t, nd in ban.items() if (wt / D.THU_MUC_AGENT / t).read_bytes() != nd]
        doi = goi("git", "status", "--porcelain", "-uno").stdout.splitlines()
        ngoai = [d[3:] for d in doi if d[3:] not in {f"{D.THU_MUC_AGENT}/{t}" for t in ten}]
        if lech or ngoai:
            return 3, f"✗ guardrail của gốc đòi sửa thêm ({', '.join(lech + ngoai)[:200]}) — sửa ở repo y khoa trước rồi gương lại"
        tieu_de = f"chore(agent): gương {len(ten)} agent từ repo y khoa (tự động)"
        than = ("Repo y khoa đã gộp bản mới của các agent dưới đây, bản ở repo gốc là một bản cũ trong lịch sử của chúng. Chép nguyên byte, "
                "không thêm câu chữ. Guardrail và phép kiểm sức khoẻ agent đạt.\n\n" + "\n".join(f"- `{t}`" for t in ten))
        for lenh in (("git", "add", "--", *(f"{D.THU_MUC_AGENT}/{t}" for t in ten)), ("git", "commit", "-q", "-m", tieu_de, "-m", than),
                     ("git", "push", "-q", "-u", "origin", nhanh),
                     ("gh", "pr", "create", "--base", goc.nhanh, "--head", nhanh, "--title", tieu_de, "--body",
                      than + "\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)")):
            r = goi(*lenh)
            if r.returncode != 0:
                return 3, f"✗ {' '.join(lenh[:3])} hỏng: {((r.stderr or '') + (r.stdout or '')).strip()[-400:]}"
        return 0, f"✓ đã mở PR gương về gốc ({len(ten)} agent): {(r.stdout or '').strip()}"
    finally:
        _don(goc, wt, nhanh)


def guong_sang_y_khoa(goc: Ben, yk: Ben, ten: list[str], *, goc_wt: Path | None = None, chay=subprocess.run) -> tuple[int, str]:
    luc = dt.datetime.now()
    noi = goc_wt or Path.home() / ".ebm-worktrees"
    noi.mkdir(parents=True, exist_ok=True)
    nhan = f"{luc:%Y%m%d-%H%M}"
    wt, nhanh = noi / f"ykhoa-dong-bo-agent-{nhan}", f"{TIEN_TO}sang-y-khoa-{nhan}"
    if wt.exists():
        return 3, f"✗ {wt} đã có — để lượt sau"
    try:
        ma, dong = D.ap_dung(goc.duong, yk.duong, yk.nhanh, ten, mo_pr=True, luc=luc, chay=chay, goc_wt=noi, rev_goc=goc.rev,
                             ten_nhanh=nhanh)
        return ma, "\n".join(dong) + ("" if ma == 0 else "\n  (lượt tự động đã dỡ worktree này; dựng lại bằng tay: "
                                         "python3 tools/dong_bo_agent_y_khoa.py --ap-dung)")
    finally:
        _don(yk, wt, nhanh)


def ly_do_giu(pr: dict, nhan: Ben, nguon: Ben) -> str | None:
    """None = gộp được. Nội dung agent ở đầu PR phải trùng blob đang có hiệu lực ở repo nguồn."""
    ten = agent_trong_pr(pr)
    duoc = {f"{D.THU_MUC_AGENT}/{t}" for t in ten} | ({D.TEP_REGISTRY, D.TEP_MANIFEST} if nhan.ma == Y_KHOA else set())
    if pr.get("isDraft") is not False or not ten:
        return "PR nháp hoặc không có agent"
    ly_do = CN.ly_do_chua_gop(pr, duoc, False, nhanh=TIEN_TO)
    if ly_do:
        return ly_do
    if D._git(nhan.duong, "fetch", "-q", "origin", str(pr["headRefName"]), timeout=120)[0] != 0:
        return "không tải được đầu PR để đối chiếu"
    dau, dang = nhan.blob(str(pr["headRefOid"])), nguon.blob()
    khac = sorted(t for t in ten if not dau or not dang or dau.get(t) is None or dau.get(t) != dang.get(t))
    return f"nội dung không còn trùng repo nguồn: {', '.join(khac[:4])}" if khac else None


def chay_mot_luot(goc: Ben, yk: Ben, *, goc_wt: Path | None = None, chay=subprocess.run) -> dict:
    """Một lượt đủ: tải nhánh chính hai repo, gộp PR đủ điều kiện, mở PR cho phần còn lệch."""
    for b in (goc, yk):
        if D._git(b.duong, "fetch", "-q", "origin", b.nhanh, timeout=180)[0] != 0:
            return {"ma": 2, "dong": [f"⚪ không tải được nhánh chính của repo {b.ma}"], "van_tay": "", "cho_gop": True}
    dong, ma, cho_gop, ban = [], 0, False, {}
    for nhan, nguon in ((goc, yk), (yk, goc)):
        ds = pr_mo(nhan, chay)
        if ds is None:
            return {"ma": 2, "dong": [f"⚪ không hỏi được GitHub về PR của repo {nhan.ma}"], "van_tay": "", "cho_gop": True}
        con = []
        for pr in ds:
            if not str(pr.get("headRefName") or "").startswith(TIEN_TO):
                con.append(pr)
                continue
            ly_do = ly_do_giu(pr, nhan, nguon)
            if ly_do is None:
                r = _gh(nhan, "pr", "merge", str(pr["number"]), "--squash", "--match-head-commit", str(pr["headRefOid"]), chay=chay)
                if r.returncode == 0:
                    dong.append(f"✓ đã gộp PR gương {pr['number']} ở repo {nhan.ma}")
                    D._git(nhan.duong, "fetch", "-q", "origin", nhan.nhanh, timeout=180)
                    continue
                ly_do, ma = f"gộp hỏng: {(r.stderr or '').strip()[-200:]}", 3
            dong.append(f"▪ giữ PR gương {pr['number']} ở repo {nhan.ma}: {ly_do}")
            ma, cho_gop = max(ma, 1), True
            con.append(pr)
        ban[nhan.ma] = set().union(*(agent_trong_pr(p) for p in con)) if con else set()
    lech = do_lech(goc, yk)
    if lech is None:
        return {"ma": 2, "dong": dong + ["⚪ không đọc được danh sách agent"], "van_tay": "", "cho_gop": cho_gop}
    xep = xep_chieu(goc, yk, lech)
    for khoa, nhan, lam in (("ve_goc", goc, guong_ve_goc), ("sang_y_khoa", yk, guong_sang_y_khoa)):
        cho = [t for t in xep[khoa] if t in ban[nhan.ma]]
        lam_ngay = [t for t in xep[khoa] if t not in ban[nhan.ma]]
        if cho:
            dong.append(f"▪ {len(cho)} agent đã nằm trong PR đang mở ở repo {nhan.ma}: {', '.join(cho[:4])}{'…' if len(cho) > 4 else ''}")
            ma = max(ma, 1)
        if lam_ngay:
            m, d = lam(goc, yk, lam_ngay, goc_wt=goc_wt, chay=chay)
            dong.append(d)
            ma, cho_gop = max(ma, m or 1), cho_gop or m == 0
    if xep["moi_doi"]:
        dong.append(f"▪ {len(xep['moi_doi'])} agent vừa đổi dưới {CHO_GIO} giờ, để lượt sau")
        ma = max(ma, 1)
    if xep["xem_tay"]:
        dong.append(f"🟠 không rõ bên nào mới hơn, phải xem tay: {', '.join(xep['xem_tay'])}")
        ma = max(ma, 1)
    return {"ma": ma, "dong": dong or ["✓ agent hai repo khớp từng byte"], "van_tay": van_tay(lech), "cho_gop": cho_gop}


def ghi_ket_qua(kq: dict, tep: Path | None = None) -> None:
    tep = tep or TEP_KET_QUA
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(json.dumps({"luc": dt.datetime.now().isoformat(timespec="seconds"), **kq}, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gương agent hai chiều giữa repo gốc và repo y khoa")
    ap.add_argument("--kiem", action="store_true", help="mã 1 khi có việc; không gọi mạng")
    ap.add_argument("--phong-nen", action="store_true", help="làm ở tiến trình nền tách rời")
    ap.add_argument("--chay", action="store_true", help="làm ngay")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    ben = hai_ben()
    if ben is None:
        print("⚪ không thấy repo y khoa — không đo được")
        return 0 if a.kiem or a.phong_nen else 2
    if a.chay or a.phong_nen:
        if not a.trong_nen and not KH.lay_khoa(TEP_KHOA):
            print("▪ đang có lượt gương khác")
            return 0
        if a.phong_nen:
            try:
                KH._tach([sys.executable, str(Path(__file__).resolve()), "--chay", "--trong-nen"])
            except OSError as e:
                KH.nha_khoa(TEP_KHOA)
                print(f"✗ không phóng được lượt nền: {e}")
                return 3
            print("▸ đã phóng lượt gương agent ở nền")
            return 0
        try:
            kq = chay_mot_luot(*ben)
        except (OSError, subprocess.SubprocessError) as e:
            kq = {"ma": 3, "dong": [f"✗ {type(e).__name__}: {e}"], "van_tay": "", "cho_gop": True}
        finally:
            KH.nha_khoa(TEP_KHOA)
        kq["van_tay"] = kq["van_tay"] or van_tay(do_lech(*ben) or {})   # lượt hỏng cũng nghỉ NGHI_PHUT, không phóng lại mỗi phiên
        ghi_ket_qua(kq)
        print("\n".join(kq["dong"]))
        return kq["ma"]
    lech, kq = do_lech(*ben), doc_ket_qua()
    if a.kiem:
        if shutil.which("gh") and not KH.khoa_dang_chay(TEP_KHOA) and can_chay(lech, kq):
            print(f"{len(lech or {})} agent lệch giữa hai repo hoặc còn PR gương chờ gộp")
            return 1
        return 0
    if lech is None:
        print("⚪ không đọc được danh sách agent ở một trong hai repo")
        return 2
    xep = xep_chieu(*ben, lech)
    ten = {"ve_goc": "chép về gốc", "sang_y_khoa": "chép sang y khoa", "xem_tay": "xem tay", "moi_doi": f"vừa đổi dưới {CHO_GIO} giờ"}
    print("\n".join(f"{ten[k]}: {', '.join(v)}" for k, v in xep.items() if v) or "✓ agent hai repo khớp từng byte")
    if kq:
        print(f"Lượt gần nhất {kq.get('luc', '?')}: " + " · ".join(kq.get("dong") or []))
    return 1 if lech else 0


if __name__ == "__main__":
    raise SystemExit(main())
