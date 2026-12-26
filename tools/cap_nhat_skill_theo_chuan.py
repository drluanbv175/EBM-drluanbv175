#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TỰ CẬP NHẬT SKILL THEO CHUẨN — skill luôn khớp sổ quy chuẩn và hợp đồng cổng của hệ (26/12/2026).

VÌ SAO CÓ
=========
Bác sĩ 26/12/2026: «Xây dựng tự động cập nhật skill theo các chuẩn trong vận hành và xây dựng hệ thống nghiên cứu y khoa và
chứng cứ y khoa». Đo cùng ngày: phần tự động có sẵn chỉ CHÉP skill từ nguồn tới nơi chạy, không gì canh NỘI DUNG skill so với
chuẩn. Hậu quả: `clinical-reports` còn dạy CONSORT 2010 và ICH E6(R2), hai skill khác còn CONSORT 2010/TRIPOD 2015, còn
`nghien-cuu-y-khoa-chuan-quoc-te` đánh số cổng khác trục G0–G10 suốt sáu tháng.

BA PHẦN
=======
  1. BẢN CHỤP `sync/chuan-skill.json`: rút từ `config/lop_quy_chuan.json` + `_GATE_REQUIRED_STAKEHOLDERS` của repo y khoa (đọc bản
     ĐÃ GỘP `origin/<nhánh>`, không đọc cây đang sửa dở) và tên cổng ở `.claude/agents/dieu-phoi-gN.md`. Có bản chụp thì Cloud/CI
     (không có repo y khoa) vẫn kiểm được phần 2 và 3.
  2. KHỐI TỰ SINH trong skill (khai ở `sync/luat-skill-theo-chuan.json`): tệp «chuẩn hiện hành» và bảng cổng. Máy ghi được vì
     mỗi khối chỉ có MỘT nội dung đúng.
  3. CÂU CHỮ trích phiên bản đã bị thay (vd «CONSORT 2010»): máy chỉ TÌM và nêu tệp:dòng, KHÔNG tự sửa — đổi số hiệu mà không
     đổi nội dung bảng kiểm bên dưới là sai lặng lẽ. Phiên bản hiện hành RÚT từ bản chụp, nên sổ quy chuẩn lên bản mới thì
     luật tự đổi theo. Dòng nói về bản cũ có chủ ý: có từ ngữ lịch sử/extension, hoặc ghi `chuan-mien: <lý do>`.

RANH GIỚI: không đụng `decision`, `gradeLevel`, liều, lời dặn; không sửa sổ quy chuẩn; không tải ZIP lên claude.ai.
TỰ GỘP (26/12/2026, bác sĩ: «phải hoàn thiện những vấn đề tự động vào hệ thống»; CLAUDE.md §0.5): chỉ PR do chính công cụ này mở, CI
xanh, không xung đột, chỉ chạm tệp máy sinh, và KHÔNG còn câu chữ trích bản cũ. Thiếu một điều ⇒ giữ PR, nêu lý do.

Dùng:  python3 tools/cap_nhat_skill_theo_chuan.py                      # kiểm, không ghi
       python3 tools/cap_nhat_skill_theo_chuan.py --ap-dung            # chụp lại + sinh lại khối trong cây này
       python3 tools/cap_nhat_skill_theo_chuan.py --mo-pr              # làm việc trên trong worktree riêng rồi mở PR
       python3 tools/cap_nhat_skill_theo_chuan.py --phong-nen          # có việc ⇒ phóng --mo-pr ở nền (tu_sua_chua)
       python3 tools/cap_nhat_skill_theo_chuan.py --gop [--phong-nen]  # gộp PR của công cụ khi đủ điều kiện
       thêm --im-khi-on: chỉ nói khi có việc · --chi-may: bỏ phần câu chữ · --json: máy đọc
Mã thoát: 0 khớp (kể cả ⚪ không có repo y khoa mà bản chụp còn khớp skill) · 1 có phần máy tự cập nhật được · 2 còn câu chữ
trích chuẩn cũ · 3 hỏng (bản chụp/luật không đọc được, mở PR lỗi). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
TEP_CHUP = "sync/chuan-skill.json"
TEP_LUAT = "sync/luat-skill-theo-chuan.json"
NHANH_Y_KHOA = "feat/r1-1-2-design-gap-remediation"
TEP_KET_QUA = REPO / "state" / "cap-nhat-skill-theo-chuan.json"
HAN_CHO_PR_NGAY = 7
DUOI_QUET = {".md", ".py", ".json", ".html", ".tex", ".txt"}
# Nhật ký thay đổi của skill nói về bản cũ là đúng việc của nó.
TEP_LICH_SU = re.compile(r"^(CHANGELOG|BAO_CAO_CHINH_SUA|MANIFEST|LESSONS)", re.I)
# Miễn theo DÒNG, chỉ khi câu nói rõ nó đang nhắc bản cũ. Từ «extension» đứng một mình KHÔNG được miễn: ca thật 26/12/2026,
# «CONSORT 2010 checklist (with applicable extensions)» là chỉ dẫn dùng bản cũ mà bản nháp đầu của luật bỏ lọt.
TU_LICH_SU = re.compile(r"(?i)statement:? extension|extension (?:of|to) the|thay thế|đã thay|thay cho|bản cũ|ấn bản trước|trước đây"
                        r"|tương thích ngược|legacy|superseded|replaces? the (?:previous|earlier)|chỉ để đọc|chuan-mien:")
DAU = "<!-- CHUAN-TU-SINH:{}:BAT-DAU -->"
CUOI = "<!-- CHUAN-TU-SINH:{}:HET -->"
VAI_VIET = {"IRB": "Hội đồng đạo đức", "STATISTICIAN": "Thống kê viên", "PI": "Chủ nhiệm đề tài",
            "DATA_MANAGER": "Quản trị dữ liệu", "INDEPENDENT_PEER_REVIEWER": "Người phản biện độc lập"}


class LoiChuan(RuntimeError):
    """Nguồn (sổ quy chuẩn, hợp đồng cổng, luật) không đọc được — không được coi là «đã khớp»."""


def _git(repo: Path, *args: str, timeout: int = 60) -> tuple[int, str]:
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, timeout=timeout)
        return r.returncode, r.stdout.decode("utf-8", "replace")
    except (OSError, subprocess.SubprocessError) as e:
        return 1, str(e)


def goc_y_khoa(repo: Path = REPO) -> Path | None:
    """Dùng chung cách dò repo y khoa với công cụ PR cặp agent (lồng · anh em · EBM_WORKSPACE_ROOT)."""
    sp = importlib.util.spec_from_file_location("_cnskc_dbay", REPO / "tools" / "dong_bo_agent_y_khoa.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m.goc_y_khoa(repo)


# ── Phần 1: bản chụp ──────────────────────────────────────────────────────────
def doc_vai_ky(ma_nguon: str) -> dict[str, list[str]]:
    """Rút `_GATE_REQUIRED_STAKEHOLDERS` bằng cây cú pháp — không chạy mã của repo kia."""
    for nut in ast.parse(ma_nguon).body:
        dich = nut.targets if isinstance(nut, ast.Assign) else [nut.target] if isinstance(nut, ast.AnnAssign) else []
        if any(isinstance(d, ast.Name) and d.id == "_GATE_REQUIRED_STAKEHOLDERS" for d in dich) and nut.value is not None:
            return {k: list(v) for k, v in ast.literal_eval(nut.value).items()}
    raise LoiChuan("gate_contract.py không còn `_GATE_REQUIRED_STAKEHOLDERS`")


def doc_ten_cong(repo: Path) -> dict[str, str]:
    ra = {}
    for i in range(11):
        tep = repo / ".claude" / "agents" / f"dieu-phoi-g{i}.md"
        m = re.search(rf"ĐIỀU PHỐI CỔNG G{i} — (.+?): chịu trách nhiệm", tep.read_text(encoding="utf-8")) if tep.is_file() else None
        if not m:
            raise LoiChuan(f"không đọc được tên cổng G{i} ở .claude/agents/dieu-phoi-g{i}.md")
        ra[f"G{i}"] = m.group(1).strip()
    return ra


def dung_ban_chup(so_quy_chuan: str, ma_hop_dong: str, ten_cong: dict[str, str]) -> dict:
    """Hàm thuần. KHÔNG chép ngày rà soát: ngày đổi mà chuẩn không đổi thì không được đẻ PR."""
    try:
        muc = json.loads(so_quy_chuan)["chuan"]
        chuan = [{"ma": c["ma"], "ten": c["ten"], "phien_ban": c["phien_ban"], "nguon": c["nguon"],
                  "cong": list(c["ap_dung_cong"])} for c in muc]
    except (ValueError, KeyError, TypeError) as e:
        raise LoiChuan(f"sổ quy chuẩn sai khuôn: {type(e).__name__} {e}") from e
    if not chuan:
        raise LoiChuan("sổ quy chuẩn rỗng")
    vai = doc_vai_ky(ma_hop_dong)
    la = sorted({v for ds in vai.values() for v in ds} - set(VAI_VIET))
    if la or set(vai) - set(ten_cong):
        raise LoiChuan(f"hợp đồng cổng có vai/cổng chưa biết: {la or sorted(set(vai) - set(ten_cong))}")
    return {"schema": "ebm.chuan_skill/1",
            "mo_ta": "TỰ SINH bởi tools/cap_nhat_skill_theo_chuan.py — không sửa tay. Nguồn: config/lop_quy_chuan.json và "
                     "tools/gate_contract.py của repo y khoa; tên cổng ở .claude/agents/dieu-phoi-gN.md.",
            "cong": [{"ma": k, "ten": t, "vai_ky": vai.get(k, [])} for k, t in ten_cong.items()], "chuan": chuan}


def chup_tu_y_khoa(repo: Path, mea: Path, nhanh: str = NHANH_Y_KHOA) -> dict:
    doc = []
    for tep in ("config/lop_quy_chuan.json", "tools/gate_contract.py"):
        rc, out = _git(mea, "show", f"origin/{nhanh}:{tep}")
        if rc != 0 or not out.strip():
            raise LoiChuan(f"không đọc được origin/{nhanh}:{tep} của repo y khoa")
        doc.append(out)
    return dung_ban_chup(doc[0], doc[1], doc_ten_cong(repo))


def van_ban_chup(chup: dict) -> str:
    return json.dumps(chup, ensure_ascii=False, indent=1) + "\n"


# ── Phần 2: khối tự sinh ──────────────────────────────────────────────────────
def _o(s: str) -> str:
    return re.sub(r"\s+", " ", s).replace("|", "/").strip()


def bang_cong(chup: dict) -> str:
    dong = ["| Cổng | Tên | Người có thẩm quyền ký |", "|---|---|---|"]
    for c in chup["cong"]:
        vai = " hoặc ".join(VAI_VIET[v] for v in c["vai_ky"]) or "Không ký"
        dong.append(f"| {c['ma']} | {_o(c['ten'])} | {vai} |")
    return "\n".join(dong)


def _la_van_ban_viet(c: dict) -> bool:
    return bool(re.match(r"(LUAT|ND|TT|QD)-", c["ma"]))


def tep_chuan(chup: dict, chon: list[str] | None) -> str:
    """Tệp «chuẩn hiện hành». `chon` = danh sách mã, None = mọi chuẩn. Mã khai mà sổ không có ⇒ hỏng, không bỏ qua."""
    theo_ma = {c["ma"]: c for c in chup["chuan"]}
    thieu = [m for m in chon or [] if m not in theo_ma]
    if thieu:
        raise LoiChuan(f"luật khai mã không có trong sổ quy chuẩn: {', '.join(thieu)}")
    ds = [theo_ma[m] for m in chon] if chon else chup["chuan"]
    dong = ["# Chuẩn và văn bản đang áp dụng", "",
            "Tệp TỰ SINH từ sổ quy chuẩn của hệ nghiên cứu bởi `tools/cap_nhat_skill_theo_chuan.py`. Không sửa tay.", "",
            "Khi nội dung khác trong skill trích một phiên bản khác bảng này, dùng phiên bản ở bảng này. Kiểm lại nguồn chính thức "
            "trước khi nộp hồ sơ; cần bác sĩ kiểm chứng.", ""]
    for ten, loc in (("Chuẩn quốc tế và công cụ", False), ("Văn bản Việt Nam", True)):
        nhom = [c for c in ds if _la_van_ban_viet(c) is loc]
        if nhom:
            dong += [f"## {ten}", "", "| Chuẩn | Phiên bản | Cổng | Nguồn |", "|---|---|---|---|"]
            dong += [f"| {_o(c['ten'])} | {_o(c['phien_ban'])} | {', '.join(c['cong'])} | {c['nguon']} |" for c in nhom] + [""]
    return "\n".join(dong).rstrip() + "\n"


def thay_khoi(van_ban: str, ten: str, than: str) -> str:
    a, b = DAU.format(ten), CUOI.format(ten)
    if van_ban.count(a) != 1 or van_ban.count(b) != 1 or van_ban.index(a) > van_ban.index(b):
        raise LoiChuan(f"thiếu hoặc trùng dấu khối {ten}")
    return van_ban[:van_ban.index(a) + len(a)] + "\n" + than + "\n" + van_ban[van_ban.index(b):]


def san_pham(repo: Path, chup: dict, luat: dict) -> dict[str, str]:
    """{đường dẫn: nội dung đúng} cho mọi tệp/khối tự sinh."""
    ra = {}
    for m in luat["tep_chuan"]:
        ra[m["tep"]] = tep_chuan(chup, m.get("chon"))
    for tep in luat["bang_cong"]:
        p = repo / tep
        if not p.is_file():
            raise LoiChuan(f"luật khai bảng cổng ở tệp không tồn tại: {tep}")
        ra[tep] = thay_khoi(p.read_text(encoding="utf-8"), "CONG", bang_cong(chup))
    return ra


# ── Phần 3: câu chữ trích phiên bản cũ ────────────────────────────────────────
def hien_hanh(luat_ho: dict, chup: dict) -> str:
    """Phiên bản hiện hành rút từ bản chụp. Không rút được ⇒ hỏng (luật mù thì không được báo sạch)."""
    c = next((x for x in chup["chuan"] if x["ma"] == luat_ho["ma"]), None)
    m = re.search(luat_ho["rut"], c["phien_ban"] + " " + c["ten"]) if c else None
    if not m:
        raise LoiChuan(f"không rút được phiên bản hiện hành của {luat_ho['ma']}")
    return m.group(1)


def tim_trich_cu(goc_skill: Path, chup: dict, luat: dict) -> list[dict]:
    ho = [(re.compile(h["mau"]), hien_hanh(h, chup), h["ma"]) for h in luat["ho_chuan"]]
    het = [(re.compile(h["mau"]), h["thay_bang"]) for h in luat["van_ban_het_hieu_luc"]]
    tu_sinh = {Path(m["tep"]).relative_to("sync/skills").as_posix() for m in luat["tep_chuan"]}  # máy sinh lại, không phải câu chữ
    ra = []
    for tep in sorted(p for p in goc_skill.rglob("*") if p.is_file() and p.suffix.lower() in DUOI_QUET):
        if tep.relative_to(goc_skill).as_posix() in tu_sinh or TEP_LICH_SU.match(tep.name) or "/." in tep.relative_to(goc_skill).as_posix():
            continue
        for so, dong in enumerate(tep.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if TU_LICH_SU.search(dong):
                continue
            ghi = [(m.group(0), f"{ma} bản {ht}") for mau, ht, ma in ho for m in mau.finditer(dong) if m.group(1) != ht]
            ghi += [(m.group(0), thay) for mau, thay in het for m in mau.finditer(dong)]
            ra += [{"tep": tep.relative_to(goc_skill).as_posix(), "dong": so, "trich": g, "hien_hanh": h} for g, h in ghi]
    return ra


# ── Kiểm và áp dụng ───────────────────────────────────────────────────────────
def doc_json(repo: Path, tep: str) -> dict:
    try:
        return json.loads((repo / tep).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise LoiChuan(f"không đọc được {tep}: {type(e).__name__}") from e


def kiem(repo: Path = REPO, mea: Path | None = None) -> dict:
    """{'lech': [tệp máy cập nhật được], 'cu': [câu chữ], 'nguon': 'da_doi_chieu'|'khong_co_repo_y_khoa', 'chup_moi': dict}"""
    luat, chup = doc_json(repo, TEP_LUAT), doc_json(repo, TEP_CHUP)
    lech = []
    if mea is not None:
        moi = chup_tu_y_khoa(repo, mea)
        if van_ban_chup(moi) != van_ban_chup(chup):
            lech.append(TEP_CHUP)
        chup = moi
    for tep, dung in san_pham(repo, chup, luat).items():
        p = repo / tep
        if not p.is_file() or p.read_text(encoding="utf-8") != dung:
            lech.append(tep)
    return {"lech": lech, "cu": tim_trich_cu(repo / "sync" / "skills", chup, luat), "chup_moi": chup,
            "nguon": "da_doi_chieu" if mea is not None else "khong_co_repo_y_khoa"}


def ap_dung(repo: Path, mea: Path | None) -> list[str]:
    luat = doc_json(repo, TEP_LUAT)
    chup = chup_tu_y_khoa(repo, mea) if mea is not None else doc_json(repo, TEP_CHUP)
    # Dựng HẾT nội dung rồi mới ghi: hỏng giữa chừng không để lại cây nửa mới nửa cũ.
    ghi = {TEP_CHUP: van_ban_chup(chup), **san_pham(repo, chup, luat)}
    doi = []
    for tep, nd in ghi.items():
        p = repo / tep
        if p.is_file() and p.read_text(encoding="utf-8") == nd:
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(nd)
        doi.append(tep)
    return doi


def ma_ban(chup: dict) -> str:
    return hashlib.sha256(van_ban_chup(chup).encode()).hexdigest()[:10]


def mo_pr(repo: Path, mea: Path, goc_wt: Path | None = None, chay=subprocess.run) -> tuple[int, str]:
    """Cập nhật trong worktree riêng từ origin/master rồi mở PR. Không đụng cây chính, không tự gộp."""
    _git(repo, "fetch", "-q", "origin", "master", timeout=120)
    wt = (goc_wt or Path.home() / ".ebm-worktrees") / f"skill-theo-chuan-{dt.datetime.now():%Y%m%d-%H%M%S}"
    wt.parent.mkdir(parents=True, exist_ok=True)

    def goi(*lenh: str) -> subprocess.CompletedProcess:
        return chay(list(lenh), cwd=wt, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900,
                    env={**os.environ, "EBM_WORKSPACE_ROOT": str(mea.parent)})

    rc, _ = _git(repo, "worktree", "add", "-q", "--detach", str(wt), "origin/master", timeout=180)
    if rc != 0:
        return 3, f"✗ không tạo được worktree {wt}"
    xong = False
    try:
        doi = ap_dung(wt, mea)
        if not doi:
            xong = True
            return 0, "✓ nhánh chính đã khớp chuẩn — không cần PR"
        kq = kiem(wt, mea)
        nhanh = f"tu-dong/skill-theo-chuan-{ma_ban(kq['chup_moi'])}"
        rc, co = _git(repo, "ls-remote", "--heads", "origin", nhanh)
        if rc != 0:
            return 3, "✗ không hỏi được GitHub"
        if co.strip():
            xong = True
            return 0, f"✓ nhánh {nhanh} đã có trên GitHub — không mở PR trùng"
        than = ["Tự cập nhật skill theo sổ quy chuẩn và hợp đồng cổng của repo y khoa.", "", "Tệp máy sinh lại:"]
        than += [f"- `{t}`" for t in doi]
        if kq["cu"]:
            than += ["", "Câu chữ còn trích phiên bản cũ, phải đọc và sửa trước khi gộp:"]
            than += [f"- `{c['tep']}:{c['dong']}`: {c['trich']} (hiện hành: {c['hien_hanh']})" for c in kq["cu"][:60]]
        than += ["", "🤖 Generated with [Claude Code](https://claude.com/claude-code)"]
        tieu_de = "chore(skill): cập nhật skill theo sổ quy chuẩn (tự động)"
        for lenh in (("git", "switch", "-q", "-c", nhanh), ("git", "add", "--", *doi), ("git", "commit", "-q", "-m", tieu_de),
                     ("git", "push", "-q", "-u", "origin", nhanh),
                     ("gh", "pr", "create", "--base", "master", "--head", nhanh, "--title", tieu_de, "--body", "\n".join(than))):
            r = goi(*lenh)
            if r.returncode != 0:
                return 3, f"✗ {' '.join(lenh[:3])} hỏng: {((r.stderr or '') + (r.stdout or '')).strip()[-600:]} — worktree giữ ở {wt}"
        xong = True
        return 0, f"✓ đã mở PR: {(r.stdout or '').strip()}"
    finally:
        if xong:
            _git(repo, "worktree", "remove", "--force", str(wt))


NHANH_PR = "tu-dong/skill-theo-chuan-"


def ly_do_chua_gop(pr: dict, duoc_cham: set[str], con_cau_cu: bool, nhanh: str = NHANH_PR) -> str | None:
    """None = đủ điều kiện gộp. Trường thiếu ⇒ coi như chưa đủ. `nhanh`: tiền tố nhánh của công cụ gọi (gương agent dùng chung luật)."""
    tep = {str(f.get("path")) for f in pr.get("files") or []}
    if not str(pr.get("headRefName") or "").startswith(nhanh) or pr.get("isCrossRepository") is not False:
        return "không phải PR do công cụ này mở"
    if not tep or tep - duoc_cham:
        return f"chạm tệp ngoài phần máy sinh: {', '.join(sorted(tep - duoc_cham)) or '(không đọc được danh sách tệp)'}"
    if con_cau_cu:
        return "skill còn câu chữ trích phiên bản cũ, phải đọc và sửa trước"
    if pr.get("mergeStateStatus") != "CLEAN" or pr.get("mergeable") != "MERGEABLE":
        return f"CI chưa xanh hoặc có xung đột ({pr.get('mergeStateStatus')})"
    ci = pr.get("statusCheckRollup") or []
    if not ci or any((c.get("conclusion") or c.get("state")) not in ("SUCCESS", "SKIPPED", "NEUTRAL") for c in ci):
        return "CI chưa có kết quả hoặc chưa xanh hết"
    return None


def gop_pr(repo: Path, mea: Path | None, chay=subprocess.run) -> tuple[int, str]:
    """0 = không còn PR nào của công cụ, hoặc đã gộp · 1 = còn PR phải giữ · 3 = không hỏi được GitHub / gộp hỏng."""
    def goi(*lenh: str) -> subprocess.CompletedProcess:
        return chay(list(lenh), cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)

    r = goi("gh", "pr", "list", "--state", "open", "--base", "master", "--limit", "100", "--json",
            "number,headRefName,headRefOid,isCrossRepository,files,mergeable,mergeStateStatus,statusCheckRollup")
    try:
        ds = [p for p in json.loads(r.stdout) if str(p.get("headRefName") or "").startswith(NHANH_PR)] if r.returncode == 0 else None
    except (ValueError, AttributeError, TypeError):
        ds = None
    if ds is None:
        return 3, "✗ không hỏi được GitHub về PR đang mở"
    if not ds:
        return 0, "✓ không có PR cập nhật skill nào đang mở"
    luat = doc_json(repo, TEP_LUAT)
    duoc = {TEP_CHUP, *(m["tep"] for m in luat["tep_chuan"]), *luat["bang_cong"]}
    con_cu = bool(kiem(repo, mea)["cu"])
    ma, dong = 0, []
    for pr in ds:
        ly_do = ly_do_chua_gop(pr, duoc, con_cu)
        if ly_do:
            ma = max(ma, 1)
            dong.append(f"▪ giữ PR {pr['number']}: {ly_do}")
            continue
        r = goi("gh", "pr", "merge", str(pr["number"]), "--squash", "--match-head-commit", str(pr["headRefOid"]))
        ma = max(ma, 0 if r.returncode == 0 else 3)
        dong.append(f"✓ đã gộp PR {pr['number']}" if r.returncode == 0 else f"✗ gộp PR {pr['number']} hỏng: {(r.stderr or '').strip()[-200:]}")
    return ma, "\n".join(dong)


def pr_cho_gop(tep: Path | None = None) -> bool:
    """Lượt nền gần nhất đã mở PR mà chưa thấy PR đó đóng ⇒ còn việc hỏi GitHub."""
    try:
        return "PR" in (d := json.loads((tep or TEP_KET_QUA).read_text(encoding="utf-8")))["dau_ra"] and not d.get("da_dong")
    except (OSError, ValueError, KeyError, TypeError):
        return False


def danh_dau_da_dong(tep: Path | None = None) -> None:
    tep = tep or TEP_KET_QUA
    if pr_cho_gop(tep):
        d = json.loads(tep.read_text(encoding="utf-8")) | {"da_dong": True}
        tep.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def ghi_ket_qua(ma: int, dong: str, ban: str) -> None:
    TEP_KET_QUA.parent.mkdir(parents=True, exist_ok=True)
    TEP_KET_QUA.write_text(json.dumps({"luc": dt.datetime.now().isoformat(timespec="seconds"), "ma": ma, "ban": ban,
                                       "dau_ra": dong}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def dang_cho_pr(ban: str, tep: Path | None = None, luc: dt.datetime | None = None) -> bool:
    """Lượt nền đã xử ĐÚNG bản chuẩn này trong hạn ⇒ PR do giác quan «PR chờ gộp» theo dõi, không phóng lại mỗi phiên."""
    try:
        d = json.loads((tep or TEP_KET_QUA).read_text(encoding="utf-8"))
        return d["ma"] == 0 and d["ban"] == ban and (luc or dt.datetime.now()) - dt.datetime.fromisoformat(d["luc"]) < dt.timedelta(days=HAN_CHO_PR_NGAY)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Tự cập nhật skill theo sổ quy chuẩn và hợp đồng cổng (mặc định chỉ kiểm)")
    ap.add_argument("--ap-dung", action="store_true", help="chụp lại sổ quy chuẩn và sinh lại khối trong cây này")
    ap.add_argument("--mo-pr", action="store_true", help="cập nhật trong worktree riêng rồi mở PR")
    ap.add_argument("--phong-nen", action="store_true", help="có việc thì phóng --mo-pr ở nền")
    ap.add_argument("--gop", action="store_true", help="gộp PR của công cụ khi đủ điều kiện; kèm --phong-nen thì làm ở nền")
    ap.add_argument("--co-pr-cho", action="store_true", help="mã 1 khi còn PR của công cụ chờ gộp (không gọi mạng)")
    ap.add_argument("--im-khi-on", action="store_true", help="chỉ nói khi có việc")
    ap.add_argument("--chi-may", action="store_true", help="chỉ tính phần máy tự cập nhật (câu chữ trích bản cũ do hòm việc nêu)")
    ap.add_argument("--json", action="store_true", help="xuất JSON")
    a = ap.parse_args(argv)
    if a.co_pr_cho:
        if pr_cho_gop():
            print("PR cập nhật skill theo chuẩn đang mở — máy gộp khi CI xanh")
            return 1
        return 0
    if a.gop and a.phong_nen:
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--gop"], cwd=REPO, stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return 0
    try:
        mea = goc_y_khoa()
        if a.gop:
            try:
                ma, dong = gop_pr(REPO, mea)
            except (OSError, subprocess.SubprocessError) as e:
                ma, dong = 3, f"✗ {type(e).__name__}: {e}"
            if ma == 0:
                danh_dau_da_dong()
            print(dong)
            return ma
        if a.ap_dung:
            doi = ap_dung(REPO, mea)
            print("✓ đã cập nhật: " + ", ".join(doi) if doi else "✓ mọi khối tự sinh đã khớp")
        if a.mo_pr:
            if mea is None:
                raise LoiChuan("không có repo y khoa để đọc chuẩn — không mở PR")
            ban = ma_ban(chup_tu_y_khoa(REPO, mea))
            try:
                ma, dong = mo_pr(REPO, mea)
            except (LoiChuan, OSError, subprocess.SubprocessError) as e:
                ma, dong = 3, f"✗ {type(e).__name__}: {e}"
            ghi_ket_qua(ma, dong, ban)
            print(dong)
            return ma
        kq = kiem(REPO, mea)
    except LoiChuan as e:
        print(f"🔴 SKILL THEO CHUẨN: không kiểm được — {e}")
        return 3
    cho = bool(kq["lech"]) and dang_cho_pr(ma_ban(kq["chup_moi"]))
    if a.phong_nen:
        if kq["lech"] and mea is not None and not cho:
            subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--mo-pr"], cwd=REPO, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            print("▸ đã phóng lượt mở PR ở nền")
        return 0
    if a.chi_may:
        kq["cu"] = []
    ma = 1 if kq["lech"] and not cho else 2 if kq["cu"] else 0
    if a.json:
        print(json.dumps({k: v for k, v in kq.items() if k != "chup_moi"} | {"cho_pr": cho}, ensure_ascii=False, indent=1))
        return ma
    if a.im_khi_on and ma == 0:
        return 0
    if kq["nguon"] != "da_doi_chieu":
        print("⚪ không có repo y khoa ở đây: chỉ kiểm skill với bản chụp, chưa đối chiếu sổ quy chuẩn")
    if kq["lech"]:
        print(f"{'🟡 PR cập nhật đã mở' if cho else '🟠 máy cập nhật được'}: {', '.join(kq['lech'])}")
    for c in kq["cu"]:
        print(f"🟠 {c['tep']}:{c['dong']}: trích «{c['trich']}», hiện hành {c['hien_hanh']}")
    if ma == 0 and not kq["lech"]:
        print("🟢 Skill khớp chuẩn: khối tự sinh đúng, không câu nào trích phiên bản đã bị thay")
    return ma


if __name__ == "__main__":
    raise SystemExit(main())
