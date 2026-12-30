#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BẢO TRÌ HỆ NGHIÊN CỨU — phép đo và rào của tác vụ tuần `bao-tri-va-loi-he-nghien-cuu-tuan` (28/12/2026).

VÌ SAO CÓ. Hệ nghiên cứu đã khoá ở mức hệ thống; bác sĩ hỏi việc bảo trì và vá lỗi đã vào tác vụ định kỳ chưa. Đo cùng ngày: phần kiểm có
lịch đêm, tuần, tháng; phần vá không có lịch nào, và năm chỗ không ai canh. Bác sĩ duyệt 28/12/2026, nguyên văn: «thêm tác vụ tuần» (gói
`audit/GOI-QUYET-DINH-BAO-TRI-VA-LOI-DINH-KY_20261228.md`, mã BAO-TRI-VA-LOI-TUAN).

ĐO GÌ (`do`)
  1. Lịch chạy ở GitHub: còn bật không, lượt gần nhất có đúng kỳ không, kho im bao nhiêu ngày. GitHub tự tắt lịch của kho công khai sau 60 ngày
     không có hoạt động (docs.github.com, «Events that trigger workflows» → schedule); lượt cuối vẫn xanh nên đọc kết quả thì không thấy.
  2. Cảnh báo bảo mật của thư viện; PR nâng thư viện và PR của chính tác vụ này còn mở.
  3. Bản khoá hệ thống: chín điều kiện và mọi thay đổi sau khoá có mục kiểm soát chưa.
  4. Chuẩn quốc tế trong sổ quy chuẩn: ba chuẩn rà lâu nhất, để không dồn vào một tháng.
  5. Hồ sơ đề tài thật đã lưu vào kho riêng chưa.
  Cùng với: CI nhánh chính hai kho (dùng lại cảm biến của hòm việc), việc lượt trước để lại, việc sửa mà lượt kiểm tháng nêu.

Mỗi việc thuộc đúng một nhóm: `loi` (tác vụ tự vá, tối đa ba lỗi mỗi lượt) · `thuong_le` (rà chuẩn, lưu hồ sơ) · `bac_si` (ngoài phạm vi đã
duyệt, chỉ ghi) · `tin`. Không đo được thì vào `khong_do`, không bao giờ thành «sạch».

LỆNH
  python3 tools/bao_tri_he_nghien_cuu.py do [--json] [--khong-keo]
      Kéo hai cây chính cho tươi (gọi `tu_keo_repo.py`, chỉ tua nhanh, như mỗi lần mở phiên), đo, in bảng, lưu `state/bao-tri-he-nghien-cuu.json`.
      Mã 0 không có lỗi · 1 có lỗi hoặc có việc chờ bác sĩ · 2 có phần không đo được.
  python3 tools/bao_tri_he_nghien_cuu.py xet-gop --kho goc|yk --so <PR>
      PR này tác vụ có được tự gộp không. Mã 0 được, in lệnh gộp ghim đúng commit · 1 không, nêu lý do · 2 chưa biết. Không gộp thay.
  python3 tools/bao_tri_he_nghien_cuu.py doc-chuan --ma <MÃ> [--url <trang khác>]
      Mở trang theo dõi phiên bản của một chuẩn (`trang_theo_doi` trong sổ, không có thì nguồn đang ghi), in các dòng nói phiên bản, ngày, sửa đổi:
      trang web, PDF, JSON hoặc DOI (Crossref, PubMed). Chỉ đọc, không lưu tệp.
      Mã 0 đọc được · 2 không đọc được (trang chặn máy, cần trình duyệt). Còn hiệu lực hay không do người đọc kết luận rồi ghi bằng `ghi-chuan`.
  python3 tools/bao_tri_he_nghien_cuu.py ghi-chuan --ma <MÃ> --ket con-hieu-luc|co-ban-moi|khong-doc-duoc --can-cu "<đã đọc gì>" --nguon <URL>
      Ghi kết quả rà một chuẩn vào lô chờ `state/ra-chuan-cho-gop.json`.
  python3 tools/bao_tri_he_nghien_cuu.py ap-chuan --cay <worktree của kho y khoa>
      Chép ngày và căn cứ rà của lô vào `config/lop_quy_chuan.json` ở một worktree (không nhận cây chính). Không đổi phiên bản, điều khoản nào.

Chỉ dùng thư viện chuẩn. Không ký, không khoá, không sửa hồ sơ đề tài, không gộp, không xoá. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import html
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
TOI_DA_LOI = 3                              # số lỗi vá trong một lượt (gói đã duyệt)
SO_CHUAN_MOI_LUOT = 3
LO_CHUAN = 12                               # đủ bốn tuần thì mở một PR: mỗi PR ở kho y khoa chạy hơn một giờ máy
RA_LAI_SAU_NGAY = 28                        # chuẩn không đọc được nguồn thì quay lại hàng sau bốn tuần
TRE_TOI_DA = dt.timedelta(hours=36)         # GitHub chạy lịch trễ; đo 19/10–28/12/2026: trễ nhất 16 giờ (01/12)
NGAY_TAT_LICH, NGAY_CANH_SOM = 60, 45
TIEN_TO_NHANH = "bao-tri/"
TEP_KET_QUA = Path("state") / "bao-tri-he-nghien-cuu.json"
THU_MUC_BAO_CAO = Path("state") / "bao-tri-he-nghien-cuu"
THU_MUC_BAO_CAO_THANG = Path("state") / "kiem-tra-hoan-thien-he-thong"
TEP_LO_CHUAN = Path("state") / "ra-chuan-cho-gop.json"
SO_CHUAN = Path("config") / "lop_quy_chuan.json"
KET_CHUAN = ("con-hieu-luc", "co-ban-moi", "khong-doc-duoc")
TRUONG_RA_SOAT = frozenset({"ngay_ra_soat", "can_cu_ra_soat"})


class KhongDo(Exception):
    """Phép đo không trả lời được (mạng, quyền, khuôn lạ) — không phải «sạch», cũng không phải «hỏng»."""


class Kho(NamedTuple):
    ma: str          # goc · yk
    ten: str
    cay: Path
    kho: str         # chủ/kho trên GitHub
    nhanh: str


def _nap(ten: str):
    """Nạp một công cụ nằm cạnh tệp này (chạy được cả khi `tools/` không ở sys.path)."""
    sp = importlib.util.spec_from_file_location(f"_btnc_{ten}", Path(__file__).resolve().parent / f"{ten}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def _venv() -> str:
    p = Path.home() / ".ebm-venv" / (Path("Scripts") / "python.exe" if os.name == "nt" else Path("bin") / "python")
    return str(p) if p.is_file() else sys.executable


def chay_lenh(lenh: list[str], giay: int = 90, cwd: Path | None = None) -> tuple[int, str, str]:
    """(mã, stdout, stderr). Không chạy được hay quá giờ ⇒ KhongDo."""
    try:
        r = subprocess.run(lenh, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=giay, cwd=cwd or REPO)
    except subprocess.TimeoutExpired as e:
        raise KhongDo(f"{Path(lenh[0]).name}: quá {giay} giây") from e
    except OSError as e:
        raise KhongDo(f"{Path(lenh[0]).name}: không chạy được ({type(e).__name__})") from e
    return r.returncode, r.stdout or "", r.stderr or ""


def doc_gh(duong: str, chay=chay_lenh):
    """JSON của một địa chỉ `gh api`. Lỗi mạng, thiếu quyền, trả lời không phải JSON ⇒ KhongDo kèm dòng lỗi đầu."""
    ma, ra, loi = chay(["gh", "api", duong])
    if ma:
        raise KhongDo(f"gh api {duong.split('?')[0]}: {(loi.strip().splitlines() or ['không rõ'])[0][:110]}")
    try:
        return json.loads(ra)
    except ValueError as e:
        raise KhongDo(f"gh api {duong.split('?')[0]}: trả lời không phải JSON") from e


def _luc(s) -> dt.datetime:
    """Giờ ISO của GitHub ⇒ UTC không kèm múi (cùng kiểu với `kiem_lich_nen.cac_ky`)."""
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(dt.timezone.utc).replace(tzinfo=None)
    except ValueError as e:
        raise KhongDo(f"giờ GitHub sai khuôn «{s}»") from e


def _viec(ma: str, nhom: str, uu: int, mo_ta: str, lenh: str = "") -> dict:
    return {"ma": ma, "nhom": nhom, "uu": uu, "mo_ta": mo_ta, "lenh": lenh}


# ── 1. Lịch chạy ở GitHub ─────────────────────────────────────────────────────────────────────────────────────────────────────────

_CRON_RE = re.compile(r"""^\s*-\s*cron\s*:\s*(["'])([^"']+)\1""")


def lich_khai(cay: Path) -> dict[str, list[str]]:
    """{tên tệp workflow: [cron]} của mọi workflow có lịch ở một cây."""
    ra: dict[str, list[str]] = {}
    for p in sorted([*(cay / ".github" / "workflows").glob("*.yml"), *(cay / ".github" / "workflows").glob("*.yaml")]):
        cron = [m.group(2).strip() for d in p.read_text(encoding="utf-8").splitlines() if (m := _CRON_RE.match(d))]
        if cron:
            ra[p.name] = cron
    return ra


def ky_phai_co(cron: list[str], bay_gio: dt.datetime, cac_ky=None) -> dt.datetime | None:
    """Kỳ gần nhất (UTC) đã qua đủ lâu để lượt chạy PHẢI có mặt; lịch chưa tới kỳ nào trong 62 ngày ⇒ None."""
    cac_ky = cac_ky or _nap("kiem_lich_nen").cac_ky
    moc = bay_gio - TRE_TOI_DA
    try:
        return max((k for c in cron for k in cac_ky(c, moc.date() - dt.timedelta(days=62), moc.date()) if k <= moc), default=None)
    except ValueError as e:
        raise KhongDo(f"không đọc được lịch {cron}: {e}") from e


def do_lich_github(k: Kho, bay_gio: dt.datetime, chay=chay_lenh) -> list[dict]:
    """Việc của lịch chạy ở GitHub cho MỘT kho; rỗng = mọi lịch còn bật và lượt gần nhất đúng kỳ."""
    khai = lich_khai(k.cay)
    if not khai:
        return []
    wf = {str(w.get("path", "")).rsplit("/", 1)[-1]: w for w in doc_gh(f"repos/{k.kho}/actions/workflows?per_page=100", chay)["workflows"]}
    cuoi: dict[str, dt.datetime] = {}
    for r in doc_gh(f"repos/{k.kho}/actions/runs?event=schedule&per_page=100", chay)["workflow_runs"]:
        ten = str(r.get("path", "")).split("@")[0].rsplit("/", 1)[-1]
        cuoi[ten] = max(cuoi.get(ten, dt.datetime.min), _luc(r["created_at"]))
    ra: list[dict] = []
    for ten, cron in khai.items():
        w = wf.get(ten)
        if w is None:
            raise KhongDo(f"{k.ten}: GitHub không liệt kê {ten} dù cây chính có tệp này")
        bat = f"gh workflow enable {ten} --repo {k.kho}"
        if w["state"] == "disabled_inactivity":
            ra.append(_viec(f"LICH-TAT-{k.ma}-{ten}", "loi", 0, f"GitHub đã tắt lịch {ten} ({k.ten}) vì kho không có hoạt động: bật lại", bat))
            continue
        if w["state"] != "active":
            ra.append(_viec(f"LICH-TAT-TAY-{k.ma}-{ten}", "bac_si", 0,
                            f"lịch {ten} ({k.ten}) đang tắt, trạng thái «{w['state']}»: có người tắt bằng tay nên tác vụ không tự bật", bat))
            continue
        ky = ky_phai_co(cron, bay_gio)
        if ky and cuoi.get(ten, dt.datetime.min) < ky and _luc(w["created_at"]) < ky:
            thay = f"lượt gần nhất {cuoi[ten]:%d/%m/%Y}" if ten in cuoi else "chưa thấy lượt nào"
            ra.append(_viec(f"LICH-LO-{k.ma}-{ten}", "loi", 1, f"lịch {ten} ({k.ten}) lỡ kỳ {ky:%d/%m/%Y %H:%M} UTC, {thay}: tìm vì sao GitHub không chạy", bat))
    im = (bay_gio - _luc(doc_gh(f"repos/{k.kho}", chay)["pushed_at"])).days
    if im >= NGAY_CANH_SOM:
        ra.append(_viec(f"KHO-IM-{k.ma}", "loi", 1, f"kho {k.ten} {im} ngày không có hoạt động; tới {NGAY_TAT_LICH} ngày GitHub tắt lịch: gộp lô rà chuẩn ngay lượt này"))
    return ra


# ── 2. Thư viện và PR còn mở ──────────────────────────────────────────────────────────────────────────────────────────────────────

def do_thu_vien(k: Kho, chay=chay_lenh) -> list[dict]:
    """Cảnh báo bảo mật đang mở: có bản vá ⇒ nâng trong PR; chưa có ⇒ chỉ là tin."""
    ra = []
    for c in doc_gh(f"repos/{k.kho}/dependabot/alerts?state=open&per_page=100", chay):
        muc, goi = str(c["security_advisory"]["severity"]), str(c["dependency"]["package"]["name"])
        va = ((c.get("security_vulnerability") or {}).get("first_patched_version") or {}).get("identifier")
        o = f"{goi} ở {c['dependency'].get('manifest_path')} ({k.ten}), cảnh báo {c['number']} mức {muc}"
        ra.append(_viec(f"THU-VIEN-{k.ma}-{c['number']}", "loi", 0 if muc in ("critical", "high") else 1, f"{o}: nâng lên {va}",
                        f"gh api repos/{k.kho}/dependabot/alerts/{c['number']}") if va
                  else _viec(f"THU-VIEN-{k.ma}-{c['number']}", "tin", 3, f"{o}: nhà phát hành chưa có bản vá"))
    return ra


def cua_tac_vu(pr: dict) -> bool:
    """PR do tác vụ này mở (nhánh `bao-tri/…`) hoặc PR nâng thư viện của Dependabot — loại duy nhất tác vụ được đụng tới."""
    return str(pr.get("headRefName") or "").startswith((TIEN_TO_NHANH, "dependabot/"))


def do_pr(k: Kho, trang_thai_ci, chay=chay_lenh) -> list[dict]:
    ma, ra_gh, loi = chay(["gh", "pr", "list", "--repo", k.kho, "--state", "open", "--limit", "100", "--json",
                           "number,title,headRefName,isDraft,statusCheckRollup"])
    try:
        ds = json.loads(ra_gh) if not ma else None
    except ValueError:
        ds = None
    if ds is None:
        raise KhongDo(f"không đọc được danh sách PR của {k.kho}: {(loi.strip().splitlines() or ['không rõ'])[0][:110]}")
    ra = []
    for p in (x for x in ds if cua_tac_vu(x)):
        ci, so = trang_thai_ci(p.get("statusCheckRollup") or []), p["number"]
        o, xem = f"PR {k.kho}#{so} «{str(p.get('title'))[:90]}»", f"gh pr checks {so} --repo {k.kho}"
        if p.get("isDraft"):
            ra.append(_viec(f"PR-{k.ma}-{so}", "tin", 3, f"{o}: bản nháp, chờ bác sĩ"))
        elif ci == "xanh":
            ra.append(_viec(f"PR-{k.ma}-{so}", "thuong_le", 0, f"{o}: mọi ô kiểm đã xanh, xét gộp",
                            f"python3 tools/bao_tri_he_nghien_cuu.py xet-gop --kho {k.ma} --so {so}"))
        elif ci == "do":
            ra.append(_viec(f"PR-{k.ma}-{so}", "loi", 0, f"{o}: có ô kiểm đỏ, đọc nhật ký rồi sửa", xem))
        else:
            ra.append(_viec(f"PR-{k.ma}-{so}", "tin", 3, f"{o}: " + ("giả lập, đột biến chưa chạy trên bản này" if ci == "thieu" else "GitHub chưa kiểm xong"), xem))
    return ra


# ── 3. Bản khoá hệ thống ──────────────────────────────────────────────────────────────────────────────────────────────────────────

def viec_khoa(d: dict) -> list[dict]:
    """Việc từ `khoa_he_thong.py kiem --json`. Trục phản chiếu (`nam_truc`) chỉ nêu khi không điều kiện nào khác đỏ."""
    lenh = "~/.ebm-venv/bin/python medical-ebm-automation/tools/khoa_he_thong.py kiem"
    dk = d["dieu_kien"]
    if len(dk) != 9:
        raise KhongDo(f"bản khoá trả {len(dk)} điều kiện, chờ 9")
    if dk["git"]["tt"] != "xanh":
        raise KhongDo(f"cây chính của kho y khoa chưa khớp GitHub nên phép đo khoá nói về bản cũ: {'; '.join(dk['git']['chi_tiet'])[:160]}")
    xau = {t: v for t, v in dk.items() if v["tt"] in ("do", "chua_do")}
    if len(xau) > 1:
        xau.pop("nam_truc", None)
    ra = []
    for t, v in xau.items():
        o = f"điều kiện khoá «{t}» {'đỏ' if v['tt'] == 'do' else 'chưa đo được'}: {'; '.join(str(x) for x in v['chi_tiet'] or v.get('tom_tat') or ['không nêu'])[:220]}"
        # GitHub chưa kiểm xong bản vừa gộp không phải lỗi để vá; CI đỏ thật đã có phép đo riêng.
        ra.append(_viec(f"KHOA-{t}", "tin", 3, o) if (t, v["tt"]) == ("ci", "chua_do") else _viec(f"KHOA-{t}", "loi", 0 if v["tt"] == "do" else 1, o, lenh))
    td = d["thay_doi"]
    if td["tt"] != "xanh":
        ra.append(_viec("KHOA-thay_doi", "loi", 0, f"có tệp trong vùng khoá đổi mà chưa có mục kiểm soát thay đổi: {'; '.join(td['chi_tiet'])[:220]}",
                        lenh.replace(" kiem", " kiem-thay-doi")))
    return ra


def do_khoa(yk: Kho, chay=chay_lenh) -> list[dict]:
    ma, ra, loi = chay([_venv(), "-B", str(yk.cay / "tools" / "khoa_he_thong.py"), "kiem", "--json"], 400, yk.cay)
    try:
        return viec_khoa(json.loads(ra))
    except (ValueError, KeyError, TypeError) as e:
        raise KhongDo(f"khoa_he_thong.py mã {ma}, không đọc được kết quả ({type(e).__name__}): {(loi.strip().splitlines() or [''])[-1][:110]}") from e


# ── 4. Rà chuẩn quốc tế ───────────────────────────────────────────────────────────────────────────────────────────────────────────

def _doc_json(p: Path, mac_dinh):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return mac_dinh
    except (OSError, ValueError) as e:
        raise KhongDo(f"không đọc được {p.name} ({type(e).__name__})") from e


def lo_chuan(so: dict, lo: dict) -> dict[str, dict]:
    """{mã: kết quả rà} còn chờ chép vào sổ; mục mà sổ đã có ngày rà bằng hoặc mới hơn thì coi như đã vào."""
    ngay = {c["ma"]: str(c.get("ngay_ra_soat") or "") for c in so["chuan"]}
    return {ma: x for ma, x in lo.items() if ma in ngay and ngay[ma] < x["ngay"]}


def chuan_ke(so: dict, lo: dict, hom_nay: dt.date, n: int = SO_CHUAN_MOI_LUOT) -> list[dict]:
    """`n` chuẩn rà lâu nhất chưa có kết quả trong lô; nguồn không đọc được thì quay lại sau `RA_LAI_SAU_NGAY` ngày."""
    cho = lo_chuan(so, lo)
    nghi = {ma for ma, x in cho.items() if x["ket"] != "khong-doc-duoc" or (hom_nay - dt.date.fromisoformat(x["ngay"])).days < RA_LAI_SAU_NGAY}
    return sorted((c for c in so["chuan"] if c["ma"] not in nghi), key=lambda c: str(c.get("ngay_ra_soat") or ""))[:n]


def do_chuan(yk: Kho, goc: Path, hom_nay: dt.date) -> list[dict]:
    so = _doc_json(yk.cay / SO_CHUAN, None)
    if not so or not so.get("chuan"):
        raise KhongDo("không thấy sổ quy chuẩn của kho y khoa")
    lo = _doc_json(goc / TEP_LO_CHUAN, {})
    cho, han = lo_chuan(so, lo), int(so.get("han_ra_soat_ngay") or 365)
    ra = [_viec(f"CHUAN-{c['ma']}", "thuong_le", 2, f"rà «{c['ten']}», đang ghi {c['phien_ban']}, rà lần cuối {c.get('ngay_ra_soat') or 'chưa'}: {noi_xem_chuan(c)}",
                f"python3 tools/bao_tri_he_nghien_cuu.py doc-chuan --ma {c['ma']}") for c in chuan_ke(so, lo, hom_nay)]
    qua = [c["ma"] for c in so["chuan"] if not c.get("ngay_ra_soat") or (hom_nay - dt.date.fromisoformat(c["ngay_ra_soat"])).days > han]
    if qua:
        ra.append(_viec("CHUAN-QUA-HAN", "loi", 1, f"{len(qua)} chuẩn quá hạn rà {han} ngày, hệ không dùng để phân xử: {', '.join(qua[:6])}"))
    con = [ma for ma, x in cho.items() if x["ket"] == "con-hieu-luc"]
    if len(con) >= LO_CHUAN:
        ra.append(_viec("CHUAN-DU-LO", "thuong_le", 1, f"lô rà chuẩn đã có {len(con)} kết quả: mở PR chép vào sổ quy chuẩn",
                        "python3 tools/bao_tri_he_nghien_cuu.py ap-chuan --cay <worktree>"))
    ra += [_viec(f"CHUAN-MOI-{ma}", "bac_si", 1, f"chuẩn {ma} có bản mới: {x['can_cu'][:160]} ({x['nguon']})") for ma, x in cho.items() if x["ket"] == "co-ban-moi"]
    return ra


# Xưng đúng là máy, không giả trình duyệt; không gửi email hay tên người.
_TU_XUNG = {"User-Agent": "ebm-standards-check/1.0 (automated, reads one public page per standard)"}
_TOI_DA_BYTE = 60_000_000
_NOI_PHIEN_BAN = re.compile(r"(?i)\b(version|revis|amend|consolidat|adopt|updated?\b|supersed|replace|withdrawn|effective|step\s?[45]|edition|final)|"
                            r"sửa đổi|bổ sung|thay thế|hiệu lực|ban hành|hợp nhất|\b(19|20)\d\d\b")
_TRANG_CHAN = re.compile(r"(?i)captcha|verify (that )?you are (a )?human|just a moment|access denied|request rejected|enable javascript|đang tải (dữ liệu|nội dung)")
_PUBMED_SUA = {"UpdateIn", "ErratumIn", "RetractionIn", "PartialRetractionIn", "ExpressionOfConcernIn", "RepublishedIn",
               "CorrectedandRepublishedIn", "RetractedandRepublishedIn"}
# Tiến trình con chạy -I nên không tự thấy tools/: thư mục đưa qua tham số, thêm vào CUỐI sys.path để không tệp nào ở đó che mô-đun chuẩn.
_DOC_PDF = """import io, sys, pypdf
sys.path.append(sys.argv[1])
from so_mu import chu_trang
r = pypdf.PdfReader(io.BytesIO(sys.stdin.buffer.read()))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
print(f"PDF {len(r.pages)} trang")
for t in r.pages[:4]: print(chu_trang(t))"""


def tai(url: str) -> tuple[bytes, str, str]:
    """(nội dung, kiểu, ngày sửa máy chủ khai). Trang trả lỗi, chặn máy hay không mở được ⇒ KhongDo. Giữ trong bộ nhớ, không lưu tệp."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=_TU_XUNG), timeout=45) as r:  # noqa: S310
            return r.read(_TOI_DA_BYTE), r.headers.get_content_type(), r.headers.get("Last-Modified") or ""
    except urllib.error.HTTPError as e:
        raise KhongDo(f"trang trả mã {e.code}") from e
    except (OSError, ValueError) as e:
        raise KhongDo(f"không mở được trang ({getattr(e, 'reason', None) or type(e).__name__})") from e


def chu_cua_trang(than: bytes, kieu: str) -> list[str]:
    """Các dòng chữ của một trang HTML hay của bốn trang đầu một PDF, số mũ và số chú thích đúng dạng (`so_mu`). Trang gần như không có chữ
    (dựng bằng JavaScript, ảnh quét) ⇒ KhongDo."""
    if than[:5] == b"%PDF-" or kieu == "application/pdf":
        r = subprocess.run([_venv(), "-I", "-c", _DOC_PDF, str(Path(__file__).resolve().parent)], input=than, capture_output=True, timeout=120)
        if r.returncode:
            raise KhongDo("không đọc được PDF: " + (r.stderr.decode("utf-8", "replace").strip().splitlines() or ["không rõ"])[-1][:120])
        van = r.stdout.decode("utf-8", "replace")
    elif kieu.endswith("json"):
        van = json.dumps(json.loads(than), ensure_ascii=False, indent=0)
    else:
        van = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1\s*>|<!--.*?-->", " ", than.decode("utf-8", "replace"))
        van = html.unescape(re.sub(r"(?i)</?(a|b|i|em|strong|span|sup|sub|small)\b[^>]*>", "", _nap("so_mu").doi_sup_html(van)))
        van = re.sub(r"<[^>]+>", "\n", van)
    dong = list(dict.fromkeys(x for x in (" ".join(d.split()) for d in van.splitlines()) if x))
    if sum(map(len, dong)) < 300 or (len(dong) < 40 and any(_TRANG_CHAN.search(d) for d in dong)):
        raise KhongDo("trang gần như không có chữ hoặc đòi chứng minh là người: mở bằng trình duyệt của ứng dụng")
    return dong


def doc_doi(doi: str, tai_ve=tai) -> list[str]:
    """Bài gốc của chuẩn: Crossref (nhà xuất bản khai) và PubMed. Dòng «sửa, thay, rút» chỉ in khi bản ghi thật có."""
    cr = json.loads(tai_ve("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))[0])["message"]
    ngay = "-".join(str(x) for x in (cr.get("published") or cr.get("issued") or {}).get("date-parts", [[]])[0])
    ten = html.unescape(re.sub(r"<[^>]+>", "", f"{(cr.get('title') or ['không có tiêu đề'])[0]} · {(cr.get('container-title') or [''])[0]}"))
    ra = [f"Crossref: {' '.join(ten.split())} · {ngay}"]
    sua = [f"{x.get('type')} → {x.get('DOI')}" for x in cr.get("updated-by") or []]
    ra.append("Crossref ghi bản này đã được: " + "; ".join(sua) if sua else "Crossref: không ghi bản sửa, thay hay rút nào")
    api = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    ids = json.loads(tai_ve(f"{api}esearch.fcgi?db=pubmed&retmode=json&term={urllib.parse.quote(doi + '[doi]')}")[0])["esearchresult"]["idlist"]
    if len(ids) != 1:
        return ra + [f"PubMed: {len(ids)} bản ghi mang DOI này, không kết luận được từ PubMed"]
    bai = ET.fromstring(tai_ve(f"{api}efetch.fcgi?db=pubmed&retmode=xml&id={ids[0]}")[0])
    sua = [f"{c.get('RefType')}: {c.findtext('RefSource')} (PMID {c.findtext('PMID') or 'không ghi'})" for c in bai.iter("CommentsCorrections")
           if c.get("RefType") in _PUBMED_SUA]
    return ra + [f"PubMed PMID {ids[0]}: " + ("; ".join(sua) if sua else "không ghi bản sửa, thay hay rút nào")]


def ban_moi_tren_pubmed(c: dict, dcm, goi) -> str:
    """Bài xuất bản sau bản đang giữ mà tiêu đề ghi tên chuẩn kèm số bản hay năm mới hơn, hoặc ghi «updated», «revised»: ứng viên để đọc."""
    ten = re.search(r"[A-Z][A-Za-z]*[A-Z][A-Za-z]*(?:[-+][A-Za-z]+)*", re.sub(r"\([^)]*\)", " ", c["ten"]))
    nam = [int(n) for n in re.findall(r"\b(?:19|20)\d\d\b", c["phien_ban"] + " " + c["ma"])]
    if not (ten and nam):
        return "tên chuẩn không có chữ viết tắt kèm năm để tìm bản mới trên PubMed: xem trang của nhóm soạn"
    try:
        ids = goi("esearch.fcgi", {"term": f'"{ten[0]}"[ti] AND {max(nam) + 1}:3000[dp]', "retmax": 200, "sort": "pub_date"})["esearchresult"]["idlist"]
        kq = goi("esummary.fcgi", {"id": ",".join(ids)})["result"] if ids else {}
    except (OSError, ValueError, KeyError) as e:
        raise KhongDo(f"PubMed không trả lời khi tìm bản mới ({type(e).__name__})") from e
    so_ban = re.compile(re.escape(ten[0]) + r"[ -]*(?:statement )?\(?(?:v(?:ersion)?[ .]?\d|\d\.\d|(20\d\d))", re.I)

    def la_ban_moi(t: str) -> bool:
        so = so_ban.search(t)
        return bool(so and int(so[1] or 9999) > max(nam)) or bool(dcm.NGU_CANH.search(t) and re.search(r"(?i)\bupdated?\b|\brevis(ed|ion)\b", t))
    tua = {i: str((kq.get(i) or {}).get("title") or "") for i in ids}
    moi = [f"PMID {i} «{t[:150]}»" for i, t in tua.items() if la_ban_moi(t)]
    return f"tìm «{ten[0]}» trong tiêu đề từ {max(nam) + 1}: " + ("; ".join(moi[:5]) if moi else (
        f"{len(ids)} bài, không bài nào tự nhận là bản mới. Nhóm soạn có thể chỉ đăng bản mới trên trang của họ: tìm trang đó rồi đọc bằng --url"))


def noi_xem_chuan(c: dict) -> str:
    """Trang cho biết bản hiện hành. Nguồn trích của nhiều chuẩn là tệp của đúng một phiên bản: đọc lại bao nhiêu lần cũng không thấy bản mới."""
    return c.get("trang_theo_doi") or c["nguon"]


def doc_chuan(c: dict, url: str | None = None, tai_ve=tai) -> list[str]:
    """Các dòng để người đọc so với «đang ghi». Không kết luận còn hiệu lực hay không."""
    nguon = url or noi_xem_chuan(c)
    doi = re.search(r"(?:doi\.org/|^)(10\.\d{4,9}/\S+)", nguon)
    if doi:
        dcm = _nap("do_chuan_moi")
        return doc_doi(doi[1], tai_ve) + [ban_moi_tren_pubmed(c, dcm, dcm._goi)]
    than, kieu, sua = tai_ve(nguon)
    dong = chu_cua_trang(than, kieu)
    ra = [f"máy chủ khai sửa lần cuối: {sua}"] if sua else []
    if than[:5] == b"%PDF-":
        ra.append("⚠ đây là tệp của MỘT phiên bản, không cho biết đã có bản mới hơn: đọc thêm trang của nơi ban hành bằng --url")
    cau = [c for d in dong[12:] for c in (re.split(r"(?<=[.;])\s+", d) if len(d) > 220 else [d])]   # đoạn dài: chỉ lấy câu nói phiên bản
    khong_mu = _nap("so_mu").khong_mu                     # «2019³»: phải bỏ số chú thích thì mẫu năm mới nhận ra
    return ra + [d[:220] for d in dong[:12]] + ["…"] + [c[:320] for c in cau if _NOI_PHIEN_BAN.search(khong_mu(c))][:60]


def ghi_chuan(goc: Path, so: dict, ma: str, ket: str, can_cu: str, nguon: str, hom_nay: dt.date) -> str:
    """Thêm một kết quả rà vào lô. Từ chối (ValueError) khi không chứng minh được đã đọc nguồn."""
    if ma not in {c["ma"] for c in so["chuan"]}:
        raise ValueError(f"sổ quy chuẩn không có mã «{ma}»")
    if len(can_cu.split()) < 5:
        raise ValueError("căn cứ phải nói đã đọc trang nào và thấy phiên bản, ngày nào")
    if not re.match(r"https://[^/\s]+/", nguon):
        raise ValueError("nguồn phải là địa chỉ https đầy đủ của trang đã đọc")
    p = goc / TEP_LO_CHUAN
    lo = _doc_json(p, {})
    lo[ma] = {"ngay": hom_nay.isoformat(), "ket": ket, "can_cu": can_cu.strip(), "nguon": nguon}
    _ghi_json(p, lo)
    return f"✓ {ma}: {ket}; lô chờ còn {len(lo_chuan(so, lo))} mục"


def ap_chuan(cay: Path, lo: dict) -> list[str]:
    """Chép ngày và căn cứ rà vào sổ ở một worktree; trả các mã đã chép. Cây chính bị từ chối: sửa sổ phải qua PR."""
    if not (cay / ".git").is_file():
        raise ValueError(f"{cay} không phải worktree riêng (cây chính không được sửa)")
    p = cay / SO_CHUAN
    cu = p.read_text(encoding="utf-8")
    so = json.loads(cu)
    if json.dumps(so, ensure_ascii=False, indent=1) + "\n" != cu:
        raise ValueError("sổ quy chuẩn không còn đúng khuôn lưu, chép vào sẽ đổi cả tệp")
    con = {ma: x for ma, x in lo_chuan(so, lo).items() if x["ket"] == "con-hieu-luc"}
    for c in so["chuan"]:
        if c["ma"] in con:
            c["ngay_ra_soat"], c["can_cu_ra_soat"] = con[c["ma"]]["ngay"], con[c["ma"]]["can_cu"]
    if con:
        p.write_text(json.dumps(so, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sorted(con)


# ── 5. Hồ sơ đề tài ở kho riêng ───────────────────────────────────────────────────────────────────────────────────────────────────

def viec_ho_so(ma: int, van: str) -> list[dict]:
    """Việc từ `ho_so_rieng.py kiem`. Có lệch mà không nhận ra lời nào ⇒ KhongDo (lời in đã đổi), không đọc thành «đã lưu»."""
    if ma == 0:
        return []
    if ma != 1:
        raise KhongDo("kho riêng: " + "; ".join(d.strip() for d in van.splitlines() if "⚪" in d)[:200])
    lenh = "~/.ebm-venv/bin/python medical-ebm-automation/tools/ho_so_rieng.py"
    ra = []
    if m := re.search(r"🔴 kho CÔNG KHAI đang theo dõi (\d+) tệp", van):
        ra.append(_viec("HO-SO-LO", "bac_si", 0, f"kho công khai đang theo dõi {m[1]} tệp hồ sơ đề tài thật", f"{lenh} kiem --tat-ca"))
    if m := re.search(r"🔴 (\d+)/\d+ (?:tệp có trong kho riêng|gói của kho gốc) (?:mà )?MẤT", van):
        ra.append(_viec("HO-SO-MAT", "bac_si", 0, f"{m[1]} tệp hồ sơ mất trên đĩa; kho riêng còn bản, tác vụ không tự ghi vào hồ sơ", f"{lenh} kiem --tat-ca"))
    doi = re.search(r"🟡 (\d+)/\d+ tệp trên đĩa đã đổi", van)
    nhap = re.search(r"bản nháp gần nhất: \S+ lúc ([\d/]+ [\d:]+), (?:đĩa đã đổi thêm (\d+) tệp|(trùng đĩa))", van)
    if doi and not (nhap and nhap[3]):
        so = nhap[2] if nhap else doi[1]
        ra.append(_viec("HO-SO-CHUA-LUU", "thuong_le", 1, f"{so} tệp hồ sơ đổi sau lần lưu gần nhất{f' ({nhap[1]})' if nhap else ''}: lưu vào kho riêng", f"{lenh} chup"))
    if "gói của kho gốc đã đổi" in van:
        ra.append(_viec("GOI-CHUA-LUU", "thuong_le", 1, "có gói của kho gốc đổi mà chưa lưu vào kho riêng", f"{lenh} chup-goi"))
    if "chưa đẩy" in van or "CHƯA đẩy" in van:
        ra.append(_viec("HO-SO-CHUA-DAY", "thuong_le", 1, "kho riêng còn bản lưu chưa đẩy lên GitHub", f"{lenh} chup"))
    if not ra and not (doi and nhap and nhap[3]):
        raise KhongDo("ho_so_rieng.py báo có lệch bằng lời mà công cụ này không nhận ra")
    return ra


def do_ho_so(yk: Kho, chay=chay_lenh) -> list[dict]:
    ma, ra, loi = chay([_venv(), "-B", str(yk.cay / "tools" / "ho_so_rieng.py"), "kiem"], 180, yk.cay)
    return viec_ho_so(ma, ra + loi)


# ── CI nhánh chính · việc còn lại từ lượt trước ───────────────────────────────────────────────────────────────────────────────────

def do_ci(cac_kho: list[Kho], tdxv) -> list[dict]:
    """CI nhánh chính, dùng đúng cảm biến của hòm việc (một phép đo, một nguồn)."""
    ra = []
    for uu, _nhan, mo_ta, lenh in tdxv.giac_quan_ci([(k.ten, k.cay) for k in cac_kho]):
        if uu:
            raise KhongDo(mo_ta)
        ra.append(_viec(f"CI-{len(ra) + 1}", "loi", 0, mo_ta, lenh))
    return ra


_NGAY_RE = re.compile(r"\d{4}-\d{2}(?:-\d{2})?")


def do_ban_giao(goc: Path) -> list[dict]:
    """Dòng «- [ ]» của báo cáo tuần gần nhất; và báo cáo kiểm tháng mới nhất còn mục 🛎 mà chưa báo cáo tuần nào ghi «kiểm tháng <YYYY-MM>»."""
    def cac(thu_muc: Path) -> list[tuple[str, str]]:
        return sorted((p.stem, p.read_text(encoding="utf-8")) for p in (goc / thu_muc).glob("*.md") if _NGAY_RE.fullmatch(p.stem))
    tuan, thang = cac(THU_MUC_BAO_CAO), cac(THU_MUC_BAO_CAO_THANG)
    ra = [_viec(f"BAN-GIAO-{i}", "loi", 1, d.strip()[5:].strip()) for i, d in enumerate(
        (d for d in (tuan[-1][1].splitlines() if tuan else []) if d.strip().startswith("- [ ]")), 1)]
    if thang and "🛎" in thang[-1][1] and not any(f"kiểm tháng {thang[-1][0]}" in v for _, v in tuan):
        ra.append(_viec("KIEM-THANG", "thuong_le", 0, f"báo cáo kiểm tháng {thang[-1][0]} có mục 🛎 chưa lượt tuần nào nhận: đọc trước khi chọn lỗi để vá",
                        f"Read {(THU_MUC_BAO_CAO_THANG / thang[-1][0]).as_posix()}.md"))
    return ra


# ── PR nào tác vụ được tự gộp ─────────────────────────────────────────────────────────────────────────────────────────────────────

def _nhap_va_chu(p: Path) -> tuple[set[str], set[str]]:
    """(tên mô-đun được import, mọi hằng chuỗi) của một tệp Python."""
    cay, ten, chu = ast.parse(p.read_text(encoding="utf-8")), set(), set()
    for n in ast.walk(cay):
        if isinstance(n, ast.Import):
            ten |= {a.name.split(".")[-1] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            ten |= {n.module.split(".")[-1]} | ({a.name for a in n.names} if n.module == "tools" else set())
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            chu.add(n.value)
    return ten, chu


def tep_cach_cham(yk: Path) -> set[str]:
    """Tệp có thể đổi kết quả chấm của cổng: mười một bộ chấm, hợp đồng cổng, lệnh ký; mô-đun các tệp đó gọi thẳng; cấu hình chúng nêu tên.

    Đọc trên nền chứ không trên PR: PR muốn nối thêm tệp mới vào cổng thì phải sửa chính tệp chấm, nên vẫn bị giữ."""
    co = {p.stem: p for p in (yk / "tools").glob("*.py")}
    goc = {t for t in co if re.fullmatch(r"g\d+_quality_gate|gate_contract|approve_gate", t)}
    if len(goc) < 13:
        raise KhongDo(f"chỉ thấy {len(goc)}/13 tệp chấm cổng ở kho y khoa")
    thong_tin = {t: _nhap_va_chu(co[t]) for t in goc}
    cham = goc | {x for t in goc for x in thong_tin[t][0] if x in co}
    chu = {c for t in cham for c in (thong_tin[t] if t in thong_tin else _nhap_va_chu(co[t]))[1]}
    chu = {c.rsplit("/", 1)[-1] for c in chu if c.endswith(".json")}
    return {f"tools/{t}.py" for t in cham} | ({p.relative_to(yk).as_posix() for p in (yk / "config").rglob("*.json") if p.name in chu} - {SO_CHUAN.as_posix()})


#: Vùng tác vụ không được tự gộp dù CI xanh, ngoài danh mục cần bác sĩ duyệt mà hòm việc đã giữ (`pr_can_bac_si_duyet`): hồ sơ, dữ liệu, sản phẩm
#: chứng cứ; hook, CI, luật thường trực; thước đo của bản khoá; lời dặn, quyền và rào của chính tác vụ (tự nới rào rồi tự gộp thì rào vô nghĩa).
_VUNG_KHONG_TU_GOP = re.compile(
    r"^(?:exports/|data/|qms/CAPA/|EBM-Dashboards/|EBM_MASTER/|\.claude/(?:hooks/|settings|rules/)|\.github/|\.githooks/|(?:.*/)?(?:CLAUDE|AGENTS)\.md$"
    r"|config/(?:khoa_he_thong/v|research_governor|yeu_cau_hoan_thien|gate_ed25519)|tools/(?:khoa_he_thong|kiem_chung_he_thong)\.py$"
    r"|sync/(?:scheduled-tasks/|skills/|quyen-lich-nen\.json|lich-nen-ky-vong\.json)|tools/(?:bao_tri_he_nghien_cuu|quyen_lich_nen)\.py$)")


def _la_phep_thu(duong: str) -> bool:
    ten = Path(duong).name
    return duong.startswith(("tests/", "config/dot_bien")) or ten.startswith("test_") or ten == "chot_hoi_quy_bai_hoc.py"


def chi_doi_ngay_ra(cu: dict, moi: dict) -> bool:
    """Sổ quy chuẩn chỉ đổi ngày và căn cứ rà (và `cap_nhat`), mọi thứ khác y nguyên."""
    def bo(d):
        return {**{k: v for k, v in d.items() if k != "cap_nhat"}, "chuan": [{k: v for k, v in c.items() if k not in TRUONG_RA_SOAT} for c in d["chuan"]]}
    return bo(cu) == bo(moi)


def xet_gop(k: Kho, pr: dict, trang_thai_ci, can_duyet, cach_cham: set[str], doc_so) -> tuple[int, list[str]]:
    """(mã, lý do) — 0 tác vụ được tự gộp · 1 không được · 2 chưa biết. `doc_so(ref)` đọc sổ quy chuẩn ở một nhánh hoặc commit."""
    tep = [str(f.get("path")) for f in pr.get("files") or []]
    khong, chua = [], []
    if not cua_tac_vu(pr):
        khong.append(f"nhánh «{pr.get('headRefName')}» không phải của tác vụ này")
    if pr.get("state") != "OPEN" or pr.get("isDraft"):
        khong.append("PR đã đóng hoặc còn là bản nháp")
    if pr.get("baseRefName") != k.nhanh:
        khong.append(f"PR đi vào «{pr.get('baseRefName')}», không phải nhánh chính")
    if pr.get("mergeable") == "CONFLICTING":
        khong.append("xung đột với nhánh chính")
    elif pr.get("mergeable") != "MERGEABLE":
        chua.append("GitHub chưa tính xong PR có trộn được không")
    if not tep or len(tep) != pr.get("changedFiles"):
        chua.append(f"GitHub trả {len(tep)}/{pr.get('changedFiles')} tệp đổi, không xét đủ")
    o_kiem = pr.get("statusCheckRollup") or []
    ci = trang_thai_ci(o_kiem)
    if ci == "do":
        khong.append("có ô kiểm đỏ")
    elif ci == "thieu":
        chua.append("giả lập hoặc sổ đột biến chưa đạt lần nào trên bản này, ô «bỏ qua» là của lúc PR còn nháp")
    elif ci != "xanh" or not any((c.get("name") or c.get("context")) == "ci-ok" for c in o_kiem):
        chua.append("GitHub chưa kiểm xong (chưa đủ ô kiểm, hoặc chưa có ô ci-ok)")
    if can_duyet(pr.get("files") or []):
        khong.append("chạm sổ cái, xác nhận cổng, khoá hoặc nguyên tắc đã duyệt")
    if x := [t for t in tep if _VUNG_KHONG_TU_GOP.search(t)]:
        khong.append(f"chạm vùng ngoài phạm vi đã duyệt: {', '.join(x[:4])}")
    if x := [t for t in tep if t in cach_cham]:
        khong.append(f"chạm cách chấm của cổng: {', '.join(x[:4])}{f' và {len(x) - 4} tệp nữa' if len(x) > 4 else ''}")
    if k.ma == "yk" and SO_CHUAN.as_posix() in tep and not chi_doi_ngay_ra(doc_so(k.nhanh), doc_so(str(pr.get("headRefOid")))):
        khong.append("đổi nội dung sổ quy chuẩn, không chỉ ngày và căn cứ rà")
    if x := [str(f["path"]) for f in pr.get("files") or [] if _la_phep_thu(str(f["path"])) and int(f.get("deletions") or 0) > int(f.get("additions") or 0)]:
        khong.append(f"bớt phép thử: {', '.join(x[:4])}")
    return (1, khong) if khong else (2, chua) if chua else (0, [])


# ── Ghép lại ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _ghi_json(p: Path, d) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tam = p.with_suffix(p.suffix + ".tam")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, p)


def hai_kho(goc: Path) -> list[Kho]:
    """Kho gốc và kho y khoa ở cây chính; thiếu kho nào ⇒ KhongDo (đo một nửa rồi báo sạch là báo sai)."""
    nhanh, tdxv, tran = _nap("kiem_cay_lam_viec").NHANH_CHINH, _nap("tu_de_xuat_viec"), _nap("ban_sao_tran")
    ra = []
    for ma, ten, cay in (("goc", "gốc", goc), ("yk", "y khoa", tran.duong_goc("medical-ebm-automation", goc) or goc / "medical-ebm-automation")):
        kho = tdxv._owner_repo_tu_remote(cay) if cay.is_dir() else ""
        if not kho or kho.split("/")[-1] not in nhanh:
            raise KhongDo(f"không thấy kho {ten} ở {cay}")
        ra.append(Kho(ma, ten, cay, kho, nhanh[kho.split("/")[-1]]))
    return ra


def ghep(phep_do: list[tuple[str, object]]) -> dict:
    """Chạy các phép đo song song. {ten: [việc]} gộp lại; phép nào hỏng thì vào `khong_do` kèm lý do."""
    viec, khong_do, sach = [], [], []
    with ThreadPoolExecutor(max_workers=6) as ex:
        hen = [(ten, ex.submit(ham)) for ten, ham in phep_do]
    for ten, h in hen:
        try:
            v = h.result()
        except KhongDo as e:
            khong_do.append(f"{ten}: {e}")
            continue
        except Exception as e:  # noqa: BLE001 — phép đo văng lỗi phải hiện ra, không được mất dòng
            khong_do.append(f"{ten}: lỗi {type(e).__name__}: {str(e)[:140]}")
            continue
        viec += v
        if not [x for x in v if x["nhom"] != "tin"]:
            sach.append(ten)
    return {"viec": sorted(viec, key=lambda x: x["uu"]), "khong_do": khong_do, "sach": sach}


def ma_thoat(kq: dict) -> int:
    return 2 if kq["khong_do"] else 1 if any(v["nhom"] in ("loi", "bac_si") for v in kq["viec"]) else 0


def in_bang(kq: dict) -> None:
    nhom = {n: [v for v in kq["viec"] if v["nhom"] == n] for n in ("loi", "thuong_le", "bac_si", "tin")}
    print(f"BẢO TRÌ HỆ NGHIÊN CỨU, đo lúc {kq['luc']}")
    if kq["sach"]:
        print("🟢 không có việc: " + " · ".join(kq["sach"]))
    for ten, ds, dau in (("LỖI TỰ VÁ LƯỢT NÀY", nhom["loi"][:TOI_DA_LOI], "🔧"), ("LỖI ĐỂ LƯỢT SAU (ghi bàn giao)", nhom["loi"][TOI_DA_LOI:], "⏭"),
                         ("VIỆC THƯỜNG LỆ", nhom["thuong_le"], "🔁"), ("CHỜ BÁC SĨ, tác vụ không tự làm", nhom["bac_si"], "👤"), ("ĐỂ BIẾT", nhom["tin"], "ⓘ")):
        if ds:
            print(f"\n{ten}")
            for v in ds:
                print(f"  {dau} [{v['ma']}] {v['mo_ta']}" + (f"\n       → {v['lenh']}" if v["lenh"] else ""))
    if kq["khong_do"]:
        print("\nKHÔNG ĐO ĐƯỢC (không phải «sạch»)")
        for x in kq["khong_do"]:
            print(f"  ⚪ {x}")
    print("\nCần bác sĩ kiểm chứng.")


def lenh_do(a) -> int:
    if not a.khong_keo:
        ma, ra, loi = chay_lenh([sys.executable, "-B", str(a.goc / "tools" / "tu_keo_repo.py"), "--ap-dung"], 300)
        print((ra + loi).strip() or f"tu_keo_repo.py mã {ma}")
    cac = hai_kho(a.goc)
    goc, yk = cac
    tdxv, bay_gio, hom_nay = _nap("tu_de_xuat_viec"), dt.datetime.now(dt.timezone.utc).replace(tzinfo=None), dt.date.today()
    kq = ghep([("CI nhánh chính", lambda: do_ci([yk, goc], tdxv)),
               *((f"lịch GitHub kho {k.ten}", lambda k=k: do_lich_github(k, bay_gio)) for k in cac),
               *((f"thư viện kho {k.ten}", lambda k=k: do_thu_vien(k)) for k in cac),
               *((f"PR kho {k.ten}", lambda k=k: do_pr(k, tdxv._trang_thai_ci_pr)) for k in cac),
               ("bản khoá hệ thống", lambda: do_khoa(yk)), ("rà chuẩn", lambda: do_chuan(yk, a.goc, hom_nay)),
               ("hồ sơ ở kho riêng", lambda: do_ho_so(yk)), ("việc lượt trước để lại", lambda: do_ban_giao(a.goc))])
    kq["luc"] = dt.datetime.now().isoformat(timespec="seconds")
    _ghi_json(a.goc / TEP_KET_QUA, kq)
    print(json.dumps(kq, ensure_ascii=False, indent=1)) if a.json else in_bang(kq)
    return ma_thoat(kq)


def lenh_xet_gop(a) -> int:
    k = next(x for x in hai_kho(a.goc) if x.ma == a.kho)
    tdxv = _nap("tu_de_xuat_viec")
    ma, ra, loi = chay_lenh(["gh", "pr", "view", str(a.so), "--repo", k.kho, "--json", "number,state,isDraft,baseRefName,headRefName,headRefOid,mergeable,"
                             "changedFiles,files,statusCheckRollup"])
    if ma:
        raise KhongDo(f"không đọc được PR {k.kho}#{a.so}: {loi.strip()[:140]}")
    pr = json.loads(ra)

    def doc_so(ref: str) -> dict:
        m, r, e = chay_lenh(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{k.kho}/contents/{SO_CHUAN.as_posix()}?ref={ref}"])
        if m:
            raise KhongDo(f"không đọc được sổ quy chuẩn ở {ref}: {e.strip()[:110]}")
        return json.loads(r)
    kq, ly_do = xet_gop(k, pr, tdxv._trang_thai_ci_pr, tdxv.pr_can_bac_si_duyet, tep_cach_cham(k.cay) if k.ma == "yk" else set(), doc_so)
    if kq:
        print({1: "🔴 KHÔNG tự gộp", 2: "⚪ CHƯA biết, chưa gộp"}[kq] + f" PR {k.kho}#{a.so}: " + "; ".join(ly_do))
    else:
        print(f"🟢 được gộp, ghim đúng commit đã xét:\n  gh pr merge {a.so} --repo {k.kho} {'--merge' if k.ma == 'yk' else '--squash'} --match-head-commit {pr['headRefOid']}")
    return kq


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Bảo trì hệ nghiên cứu: đo, xét PR nào được tự gộp, ghi kết quả rà chuẩn")
    ap.add_argument("--goc", type=Path, default=REPO, help="cây chính của kho gốc (mặc định: cây chứa công cụ này)")
    con = ap.add_subparsers(dest="lenh", required=True)
    p = con.add_parser("do", help="đo mọi mục, in bảng việc")
    p.add_argument("--json", action="store_true")
    p.add_argument("--khong-keo", action="store_true", help="không kéo hai cây chính trước khi đo")
    p = con.add_parser("xet-gop", help="PR này tác vụ có được tự gộp không")
    p.add_argument("--kho", choices=("goc", "yk"), required=True)
    p.add_argument("--so", type=int, required=True)
    p = con.add_parser("doc-chuan", help="đọc nguồn của một chuẩn, in các dòng nói phiên bản và ngày")
    p.add_argument("--ma", required=True)
    p.add_argument("--url", help="đọc trang khác trang đang ghi trong sổ (nguồn đã dời chỗ)")
    p = con.add_parser("ghi-chuan", help="ghi kết quả rà một chuẩn vào lô chờ")
    p.add_argument("--ma", required=True)
    p.add_argument("--ket", choices=KET_CHUAN, required=True)
    p.add_argument("--can-cu", required=True)
    p.add_argument("--nguon", required=True)
    p = con.add_parser("ap-chuan", help="chép lô rà chuẩn vào sổ ở một worktree của kho y khoa")
    p.add_argument("--cay", type=Path, required=True)
    a = ap.parse_args(argv)
    try:
        if a.lenh == "do":
            return lenh_do(a)
        if a.lenh == "xet-gop":
            return lenh_xet_gop(a)
        if a.lenh == "doc-chuan":
            c = next((x for x in _doc_json(hai_kho(a.goc)[1].cay / SO_CHUAN, {"chuan": []})["chuan"] if x["ma"] == a.ma), None)
            if c is None:
                raise ValueError(f"sổ quy chuẩn không có mã «{a.ma}»")
            print(f"{c['ten']}\nđang ghi: {c['phien_ban']} · rà lần cuối {c.get('ngay_ra_soat') or 'chưa'}\nđọc: {a.url or noi_xem_chuan(c)}\n")
            print("\n".join("  " + d for d in doc_chuan(c, a.url)))
            return 0
        if a.lenh == "ghi-chuan":
            print(ghi_chuan(a.goc, _doc_json(hai_kho(a.goc)[1].cay / SO_CHUAN, {"chuan": []}), a.ma, a.ket, a.can_cu, a.nguon, dt.date.today()))
            return 0
        ma = ap_chuan(a.cay.expanduser().resolve(), _doc_json(a.goc / TEP_LO_CHUAN, {}))
        print(f"✓ đã chép {len(ma)} kết quả rà vào {SO_CHUAN.as_posix()}: {', '.join(ma)}" if ma else "⚪ lô không có kết quả nào để chép")
        return 0 if ma else 1
    except ValueError as e:
        print(f"🔴 {e}")
        return 1
    except KhongDo as e:
        print(f"⚪ không đo được: {e}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
