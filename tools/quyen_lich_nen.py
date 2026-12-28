#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QUYỀN CHO LƯỢT LỊCH NỀN — khai đúng lệnh, áp vào máy, báo TRƯỚC khi lượt lịch hỏng (28/10/2026, BH173).

VÌ SAO CÓ
=========
Lượt lịch (app Claude, tác vụ `scheduled-tasks`) chạy ở chế độ quyền «default» và KHÔNG có ai bấm «cho phép». Lệnh nào chưa
nằm sẵn trong `permissions.allow` thì lượt bị cắt ngang («Tool permission request failed: AbortError…») mà bộ lập lịch VẪN ghi
«succeeded». Đo 28/10/2026: gói tuần W44 (kỳ 26/10) không có — lượt chết sau 73 giây ở `python3 tools/tu_de_xuat_viec.py`;
16/17 lệnh của gói tuần chưa được phép, không có quyền ghi tệp nào (19–23/10 đã chết 4 lượt liền cùng kiểu). Cảm biến
`kiem_lich_nen.py` chỉ thấy SAU khi kỳ đã lỡ.

LÀM GÌ
======
Nguồn khai DUY NHẤT: `sync/quyen-lich-nen.json` (đi qua git, bác sĩ duyệt «khai đúng lệnh» 28/10/2026) — mỗi tác vụ: `lenh`
(Y NHƯ trong SKILL.md, «*» thay tham số), `khong_chay` (lệnh SKILL.md chỉ IN cho bác sĩ tự chạy — không vào allow), `ghi`
(thư mục lượt lịch được ghi tệp bằng Write/Edit).
  · `--kiem` (mặc định): (1) mọi lệnh trong backtick của `sync/scheduled-tasks/<tác vụ>/SKILL.md` phải được một mục `lenh`
    phủ (thiếu ⇒ SKILL.md có lệnh mới mà chưa khai ⇒ lượt sẽ hỏng); (2) mọi quy tắc khai phải có trong
    `.claude/settings.local.json` của máy (thiếu ⇒ máy chưa áp).
  · `--ap-dung`: sao lưu `settings.local.json` rồi CHỈ THÊM các quy tắc khai còn thiếu (không xoá, không sửa mục khác).
  · `--tac-vu A,B` (14/11/2026, tiền kiểm của lượt lịch): chỉ KIỂM lệnh/quy tắc của các tác vụ nêu tên — lượt tháng chỉ bị cắt
    ngang khi lệnh của CHÍNH nó chưa được phép; đo cả tập rồi dừng lượt vì quy tắc của tác vụ khác là đo nhầm tập hợp (dừng oan
    bộ thu thập an toàn thuốc). Tên chưa khai ⇒ mã 2 (không đo được), không bao giờ «đủ». `--ap-dung` vẫn áp TOÀN BỘ tệp khai.
Mã thoát: 0 = đủ · 1 = thiếu (in danh sách) · 2 = KHÔNG đo được (máy không phải nền tảng đã khai, thiếu/hỏng tệp) — ⚪, không
bao giờ là «đủ».

LỆNH GHÉP · git/gh (14/11/2026, tác vụ kỹ thuật tháng)
=====================================================
Phép dò cũ chỉ nhận lệnh bắt đầu bằng `python3`/`~/.ebm-venv/bin/python`/`bash` ⇒ SKILL kỹ thuật tháng có `gh run list …`,
`git worktree list`, `cd medical-ebm-automation && … pytest …`, `git branch … | head -20` mà phép kiểm vẫn «🟢 đủ»: lượt lịch
gõ tới đó là bị cắt ngang, cảm biến chỉ thấy «BẮT ĐẦU thiếu KẾT THÚC» SAU sự việc. Nay:
  · lệnh trong backtick bắt đầu bằng `git`/`gh`/`cd` cũng là lệnh phải khai;
  · lệnh có toán tử shell (`&&`, `||`, `|`, `;`, `&`, chuyển hướng `>`/`<`, `(`…`)`) hoặc mở đầu bằng `cd` là LỆNH GHÉP: Claude
    Code xét quyền TỪNG lệnh con, một quy tắc khai không phủ được ⇒ luôn vào `thieu_khai`, kể cả khi trùng chữ một mục `lenh`
    (mục `lenh` có toán tử cũng bị báo — quy tắc vô hiệu). Ngoại lệ duy nhất: lệnh ghép khai ở `khong_chay` (lượt không gõ,
    chỉ IN cho người chạy tay). «<…>» là chỗ điền tham số, không phải chuyển hướng; toán tử nằm trong nháy không tính (nháy
    theo đúng luật shell, kể cả nháy dính giữa từ như `--format="%H|%s"`), riêng `$(` trong nháy kép vẫn là lệnh con;
  · backtick có «…» là MẪU MÔ TẢ (không gõ nguyên văn được — vd lời dặn «không thêm `cd … &&`») ⇒ không xét lệnh ghép/git/gh.
    «…» xét SAU khi thay chỗ điền: `git -C x log <…>` là lệnh thật có chỗ điền, vẫn phải khai (đính chính thẩm định 14/11);
  · ngoài các khoá đã khai, xét cả SKILL của mọi tác vụ đang chạy theo `sync/lich-nen-ky-vong.json` (tác vụ lịch mới mà quên
    khai khoá thì mọi lệnh của nó đều là «chưa khai», không lặng im). Thư mục SKILL cũ không còn lịch (`ebm-*`) không xét.

TÁC VỤ CHẠY Ở CHẾ ĐỘ «auto» (28/12/2026, tác vụ tuần bảo trì hệ nghiên cứu). Ứng dụng nay lưu chế độ quyền theo từng tác vụ; ở «auto», lệnh
chưa nằm sẵn trong allow được bộ xét tự động duyệt hay từ chối TỪNG LẦN, lượt không bị cắt ngang. Tác vụ khai `"che_do": "auto"` thì:
  · phép kiểm đọc chế độ THẬT trong sổ ứng dụng: khác «auto» ⇒ `sai_che_do` (🔴, dừng lượt); không thấy tác vụ đang bật ⇒ `khong_do`;
  · quy tắc máy chưa áp mà chỉ tác vụ đó cần ⇒ `cho_bo_xet`, không dừng lượt;
  · lệnh SỬA của nó khai ở `lenh_auto`: vẫn phải khai y như trong SKILL.md, vẫn không được là lệnh ghi quyết định, nhưng KHÔNG BAO GIỜ được
    `--ap-dung` chép vào allow. Allow có hiệu lực với mọi phiên ở thư mục này: chép «gh pr merge *» vào đó là bỏ bộ xét của tất cả.

Ranh giới: chỉ khai lệnh ĐO/BÁO/DỰNG GÓI; không khai lệnh ghi quyết định thay bác sĩ (xem `_ranh_gioi` trong tệp khai).
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

GOC = Path(__file__).resolve().parents[1]
KHAI = GOC / "sync" / "quyen-lich-nen.json"
NGUON_TAC_VU = GOC / "sync" / "scheduled-tasks"
SETTINGS = GOC / ".claude" / "settings.local.json"

# Lệnh trong backtick bắt đầu bằng trình chạy — đúng thứ lượt lịch sẽ gõ vào Bash. 14/11/2026: thêm `git`/`gh`/`cd`.
# 12/12/2026: thêm mọi công cụ venv (`~/.ebm-venv/bin/ruff`…) và `env` — lệnh của vòng tự thi công YC-12; trước đó lệnh
# với đầu lệnh này lọt khỏi phép dò (SKILL gõ mà không ai kiểm đã khai ⇒ lượt lịch bị cắt ngang mà dò vẫn xanh).
_LENH_RE = re.compile(r"`((?:python3|~/\.ebm-venv/bin/[\w.-]+|bash|git|gh|cd|env) [^`\n]+)`")
_DAU_MOI = ("git ", "gh ", "cd ")          # đầu lệnh mới thêm 14/11/2026 — riêng nhóm này áp ngoại lệ «…» (mẫu mô tả)
MAU_MO_TA = "…"                           # backtick có dấu ba chấm = mẫu mô tả, không phải lệnh gõ nguyên văn
_CHO_DIEN = re.compile(r"<[^<>\n]*>")     # «<mã>», «<0|1|2>», «<phần liên quan>» — chỗ điền tham số của SKILL
_KY_TU_TOAN_TU = frozenset("();<>|&")


def _toan_tu_ngoai_nhay(s: str) -> str | None:
    """Toán tử shell ĐẦU TIÊN nằm ngoài nháy (cả cụm ký tự toán tử liền nhau, vd `&&`, `>&`), hoặc None.

    Quét theo luật nháy của shell POSIX: nháy đơn không có ký tự thoát; trong nháy kép `\\` thoát ký tự kế; ngoài nháy `\\`
    thoát ký tự kế (`\\|` là chữ, không phải ống). Nháy mở ở BẤT KỲ đâu trong từ (`--format="%H|%s"`) — trước 14/11/2026
    dùng `shlex(posix=False)` vốn chỉ nhận nháy đứng đầu từ nên báo oan `|` trong nháy dính giữa từ. Không dùng
    `shlex(posix=True)`: nó bỏ nháy nên `"|"` đứng riêng thành token `|` (báo oan theo chiều ngược). `$(` trong nháy kép vẫn
    là lệnh con (shell thay thế lệnh cả trong nháy kép) ⇒ trả `$(`. Nháy không đóng ⇒ ValueError."""
    i, n, nhay = 0, len(s), ""
    while i < n:
        ch = s[i]
        if nhay == "'":
            if ch == "'":
                nhay = ""
        elif nhay == '"':
            if ch == "\\":
                i += 1
            elif ch == '"':
                nhay = ""
            elif ch == "$" and s[i + 1:i + 2] == "(":
                return "$("
        elif ch == "\\":
            i += 1
        elif ch in "'\"":
            nhay = ch
        elif ch in _KY_TU_TOAN_TU:
            j = i
            while j < n and s[j] in _KY_TU_TOAN_TU:
                j += 1
            return s[i:j]
        i += 1
    if nhay:
        raise ValueError("nháy không đóng")
    return None


def ly_do_ghep(lenh: str) -> str | None:
    """Toán tử shell làm `lenh` thành LỆNH GHÉP (quy tắc khai không phủ được), hoặc None nếu là một lệnh đơn.

    Claude Code xét quyền từng lệnh con của `a && b`, `a | b`, `a; b` ⇒ một mục `Bash(...)` không bao giờ cho cả chuỗi chạy.
    `cd x` đứng đầu cũng tính: lượt chạy tiếp ở thư mục khác, các lệnh tương đối sau đó sai chỗ, và `cd` không được khai.
    Toán tử trong nháy không tính; «<…>» thay bằng một từ trước khi quét (đó là chỗ điền, không phải chuyển hướng)."""
    s = _CHO_DIEN.sub("X", lenh)
    if s.split(maxsplit=1)[:1] == ["cd"]:
        return "cd (đổi thư mục)"
    try:
        return _toan_tu_ngoai_nhay(s)
    except ValueError:
        return "nháy không đóng (không tách được lệnh)"


def lenh_trong_skill(van_ban: str) -> list[str]:
    """Các lệnh (trong backtick) của một SKILL.md, giữ thứ tự, bỏ trùng.

    Bỏ qua mẫu mô tả («…») CHỈ với đầu lệnh mới (`git`/`gh`/`cd`) — lệnh `python3`/venv/`bash` giữ đúng phép dò cũ. «…»
    xét SAU khi thay chỗ điền «<…>» (cú pháp chỗ điền chính thức của SKILL): `git -C x log <…>` là lệnh thật, không phải mẫu
    mô tả — xét trên chuỗi thô thì nó lọt hẳn khỏi phép dò (xanh giả, đo khi thẩm định 14/11/2026)."""
    ra: list[str] = []
    for m in _LENH_RE.finditer(van_ban):
        c = " ".join(m.group(1).split())
        if c.startswith(_DAU_MOI) and MAU_MO_TA in _CHO_DIEN.sub("X", c):
            continue
        if c not in ra:
            ra.append(c)
    return ra


def tac_vu_dang_chay(goc: Path) -> list[str]:
    """Tác vụ lịch PHẢI hoạt động theo `sync/lich-nen-ky-vong.json` (cùng nguồn với cảm biến kỳ lỡ). Vắng/hỏng ⇒ []."""
    try:
        d = json.loads((goc / "sync" / "lich-nen-ky-vong.json").read_text(encoding="utf-8"))
        return [str(t["id"]) for t in d.get("tac_vu", []) if isinstance(t, dict) and t.get("id")]
    except (OSError, ValueError, AttributeError):
        return []


def duoc_phu(lenh: str, quy_tac: list[str]) -> bool:
    """Lệnh SKILL.md (tham số viết «<…>») có được một quy tắc khai phủ không — «*» của quy tắc khớp mọi chuỗi, kể cả «<W>»."""
    return any(fnmatch.fnmatchcase(lenh, q) for q in quy_tac)


def quy_tac_may(khai: dict, goc: Path = GOC) -> list[str]:
    """Danh sách quy tắc permissions.allow (đúng cú pháp Claude Code) cho máy có gốc `goc`."""
    ra: list[str] = []
    tuyet_doi = "//" + str(goc).lstrip("/")
    for tv in khai.get("tac_vu", {}).values():
        for c in [*tv.get("lenh", []), *tv.get("lenh_thu", [])]:
            r = f"Bash({c})"
            if r not in ra:
                ra.append(r)
        for g in tv.get("ghi", []):
            for r in quy_tac_ghi(g, tuyet_doi):
                if r not in ra:
                    ra.append(r)
    return ra


# 12/12/2026 (YC-12 — vòng tự thi công): vùng ghi NGOÀI thư mục làm việc chỉ được là worktree tạm dưới ~/.ebm-worktrees
# (không bao giờ trong OneDrive — luật §0.7; không bao giờ ~/.ebm-secrets, ~/.claude…). Giữ nguyên «~/…» (cú pháp thư mục
# nhà của Claude Code) và thêm Read vì lượt lịch đọc tệp ngoài thư mục làm việc cũng bị hỏi quyền.
GHI_NGOAI_CHO_PHEP = "~/.ebm-worktrees/"


def quy_tac_ghi(g: str, tuyet_doi: str) -> list[str]:
    """Quy tắc permissions.allow cho MỘT mục `ghi`: tương đối thư mục làm việc ⇒ Edit tuyệt đối; «~/.ebm-worktrees/…» ⇒
    Edit + Read giữ «~/»; mục «~/…» khác hay đường dẫn tuyệt đối ⇒ [] (không bao giờ cấp — `kiem` báo ở thieu_khai)."""
    if g.startswith(GHI_NGOAI_CHO_PHEP) and ".." not in g.split("/"):
        return [f"Edit({g})", f"Read({g})"]
    if g.startswith(("~", "/")) or ".." in g.split("/"):
        return []
    return [f"Edit({tuyet_doi}/{g})"]


def che_do_ung_dung(ma: str) -> str | None:
    """Chế độ quyền mà sổ ứng dụng ghi cho tác vụ `ma` ĐANG BẬT; không có tác vụ hoặc không đọc được sổ ⇒ None. Nhiều tài khoản ghi khác
    nhau ⇒ trả chế độ không phải «auto» (chiều thận trọng)."""
    sp = importlib.util.spec_from_file_location("_qln_kiem_lich_nen", Path(__file__).resolve().parent / "kiem_lich_nen.py")
    kln = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(kln)
    thay: set[str] = set()
    for tep in kln.tep_cau_hinh_lich_app():
        try:
            ds = json.loads(tep.read_text(encoding="utf-8"))["scheduledTasks"]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        thay |= {str(tv.get("permissionMode") or "default") for tv in ds if isinstance(tv, dict) and tv.get("id") == ma and tv.get("enabled") is True}
    return None if not thay else min(thay - {"auto"}, default="auto")


def kiem(goc: Path = GOC, khai: dict | None = None, settings: Path | None = None, nen_tang: str | None = None,
         tac_vu: list[str] | None = None, che_do=che_do_ung_dung) -> dict:
    """{'khong_do': [lý do], 'thieu_khai': [(tác vụ, lệnh)], 'thieu_may': [quy tắc], 'thieu_thu': [quy tắc], 'sai_che_do': [(tác vụ, chế độ)],
    'cho_bo_xet': [quy tắc]}. Thuần đọc.

    `lenh_thu` của một tác vụ là lệnh của phần CHẠY THỬ có hạn (24/12/2026): vẫn phải khai và áp như mọi lệnh, nhưng máy chưa áp thì chỉ phần
    thử bị bỏ (`thieu_thu`), không dừng việc chính của lượt.

    `tac_vu` (danh sách tên) giới hạn phép kiểm vào đúng các tác vụ đó — dùng cho bước tiền kiểm của một lượt lịch.
    Tên không có trong tệp khai ⇒ `khong_do` (gõ sai tên ở SKILL.md phải ồn, không được thành «đủ» vì tập rỗng)."""
    ra: dict = {"khong_do": [], "thieu_khai": [], "thieu_may": [], "thieu_thu": [], "sai_che_do": [], "cho_bo_xet": []}
    if khai is None:
        try:
            khai = json.loads((goc / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            ra["khong_do"].append(f"không đọc được sync/quyen-lich-nen.json ({type(e).__name__})")
            return ra
    if tac_vu is not None:
        tat_ca = khai.get("tac_vu", {})
        la = [t for t in tac_vu if t not in tat_ca]
        if la or not tac_vu:
            ra["khong_do"].append("tác vụ chưa khai ở sync/quyen-lich-nen.json: " + (", ".join(la) or "(danh sách rỗng)"))
            return ra
        khai = {**khai, "tac_vu": {t: tat_ca[t] for t in tac_vu}}
        xet = dict(khai["tac_vu"])
    else:
        # 14/11/2026: tác vụ lịch đang chạy mà chưa có khoá khai ⇒ xét SKILL của nó với tập phủ RỖNG (mọi lệnh là «chưa khai»).
        xet = dict(khai.get("tac_vu", {}))
        for t in tac_vu_dang_chay(goc):
            xet.setdefault(t, {})
    for ten, tv in xet.items():
        # Mục `lenh` có toán tử shell là quy tắc vô hiệu (Claude Code xét từng lệnh con) — báo, đừng để nó «phủ» SKILL.
        for c in [*tv.get("lenh", []), *tv.get("lenh_thu", []), *tv.get("lenh_auto", [])]:
            if ly_do_ghep(c) and (ten, c) not in ra["thieu_khai"]:
                ra["thieu_khai"].append((ten, c))
        skill = goc / "sync" / "scheduled-tasks" / ten / "SKILL.md"
        try:
            vb = skill.read_text(encoding="utf-8")
        except OSError:
            ra["khong_do"].append(f"{ten}: không đọc được {skill.relative_to(goc)}")
            continue
        for g in tv.get("ghi", []):
            if not quy_tac_ghi(g, "//") and (ten, f"ghi: {g}") not in ra["thieu_khai"]:
                ra["thieu_khai"].append((ten, f"ghi: {g}"))  # vùng ghi ngoài phạm vi cho phép — không bao giờ cấp
        khong_chay = list(tv.get("khong_chay", []))
        phu = [*tv.get("lenh", []), *tv.get("lenh_thu", []), *khong_chay]
        if tv.get("che_do") == "auto":
            phu += tv.get("lenh_auto", [])
        for c in lenh_trong_skill(vb):
            # Lệnh ghép chỉ hợp lệ khi lượt KHÔNG gõ nó (khai ở khong_chay — in cho người chạy tay).
            thieu = (not duoc_phu(c, khong_chay)) if ly_do_ghep(c) else (not duoc_phu(c, phu))
            if thieu and (ten, c) not in ra["thieu_khai"]:
                ra["thieu_khai"].append((ten, c))
    nt = nen_tang or sys.platform
    if nt != khai.get("nen_tang", "darwin"):
        ra["khong_do"].append(f"quy tắc khai cho nền tảng {khai.get('nen_tang')} — máy này là {nt}, chưa đối chiếu settings")
        return ra
    st = settings or (goc / ".claude" / "settings.local.json")
    try:
        allow = json.loads(st.read_text(encoding="utf-8")).get("permissions", {}).get("allow", [])
    except (OSError, ValueError) as e:
        ra["khong_do"].append(f"không đọc được {st.name} ({type(e).__name__})")
        return ra
    co = set(allow)
    chinh = {f"Bash({c})" for tv in khai.get("tac_vu", {}).values() for c in tv.get("lenh", [])}
    thu = {f"Bash({c})" for tv in khai.get("tac_vu", {}).values() for c in tv.get("lenh_thu", [])} - chinh
    thieu = [q for q in quy_tac_may(khai, goc) if q not in co]
    auto = {t: tv for t, tv in khai.get("tac_vu", {}).items() if tv.get("che_do") == "auto"}
    khac = set(quy_tac_may({"tac_vu": {t: tv for t, tv in khai.get("tac_vu", {}).items() if t not in auto}}, goc))
    for t in auto:
        cd = che_do(t)
        if cd is None:
            ra["khong_do"].append(f"{t}: khai chạy ở chế độ «auto» mà sổ ứng dụng trên máy này không có tác vụ đang bật tên đó")
        elif cd != "auto":
            ra["sai_che_do"].append((t, cd))
    ra["cho_bo_xet"] = [q for q in thieu if auto and q not in khac]
    thieu = [q for q in thieu if q not in ra["cho_bo_xet"]]
    ra["thieu_may"], ra["thieu_thu"] = [q for q in thieu if q not in thu], [q for q in thieu if q in thu]
    return ra


def ap_dung(goc: Path = GOC, settings: Path | None = None) -> int:
    """Sao lưu rồi THÊM quy tắc khai còn thiếu vào settings.local.json. Trả số quy tắc đã thêm."""
    khai = json.loads((goc / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))
    st = settings or (goc / ".claude" / "settings.local.json")
    d = json.loads(st.read_text(encoding="utf-8"))
    allow = d.setdefault("permissions", {}).setdefault("allow", [])
    them = [q for q in quy_tac_may(khai, goc) if q not in set(allow)]
    if not them:
        return 0
    shutil.copy2(st, st.with_name(f"{st.name}.bak-quyen-lich-{dt.datetime.now():%Y%m%d-%H%M%S}"))
    allow.extend(them)
    st.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(them)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Quyền cho lượt lịch nền: khai đúng lệnh, áp vào máy, báo trước khi hỏng")
    ap.add_argument("--ap-dung", action="store_true", help="thêm quy tắc khai còn thiếu vào .claude/settings.local.json")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--im-khi-on", action="store_true", help="không in gì khi đủ")
    ap.add_argument("--tac-vu", metavar="TÊN[,TÊN…]",
                    help="chỉ kiểm lệnh/quy tắc của các tác vụ này (tiền kiểm của một lượt lịch); --ap-dung vẫn áp toàn bộ")
    a = ap.parse_args(argv)
    if a.ap_dung:
        n = ap_dung()
        print(f"✓ Đã thêm {n} quy tắc vào .claude/settings.local.json (sao lưu *.bak-quyen-lich-*)." if n
              else "✓ settings.local.json đã đủ quy tắc khai — không ghi gì.")
    ds_tv = None if a.tac_vu is None else [t.strip() for t in a.tac_vu.split(",") if t.strip()]
    kq = kiem() if ds_tv is None else kiem(tac_vu=ds_tv)
    pham_vi = "" if ds_tv is None else f" [chỉ xét tác vụ: {', '.join(ds_tv) or '(rỗng)'}]"
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=2))
    if kq.get("thieu_thu") and not a.json:
        print(f"🟡 LỆNH LƯỢT THỬ CHƯA ĐƯỢC PHÉP — bỏ phần chạy thử, việc chính của lượt vẫn chạy{pham_vi}:")
        for q in kq["thieu_thu"]:
            print(f"   ⚪ máy chưa áp: {q} → bác sĩ chạy: python3 tools/quyen_lich_nen.py --ap-dung")
    if kq["thieu_khai"] or kq["thieu_may"] or kq.get("sai_che_do"):
        if not a.json:
            print(f"🔴 LƯỢT LỊCH SẼ BỊ CẮT NGANG — có lệnh chưa được phép (lượt vẫn ghi «succeeded»){pham_vi}:")
            for ten, c in kq["thieu_khai"]:
                op = ly_do_ghep(c)
                if op:
                    print(f"   ✗ {ten}: LỆNH GHÉP «{op}» — Claude Code xét quyền từng lệnh con, quy tắc khai không phủ được: {c}"
                          " → viết lại thành MỘT lệnh đơn (git -C <thư mục> …, đường dẫn tính từ gốc, cờ báo cáo của công cụ)")
                else:
                    print(f"   ✗ {ten}: SKILL.md có lệnh chưa khai ở sync/quyen-lich-nen.json — {c}")
            for q in kq["thieu_may"]:
                print(f"   ✗ máy chưa áp: {q}")
            for ten, cd in kq.get("sai_che_do") or []:
                print(f"   ✗ {ten}: ứng dụng đang để chế độ quyền «{cd}», tác vụ này cần «auto» → bác sĩ mở trang của tác vụ, bấm Edit, chọn lại chế độ quyền")
            if kq["thieu_khai"] or kq["thieu_may"]:
                print("   → khai lệnh mới ở sync/quyen-lich-nen.json (bác sĩ duyệt) rồi: python3 tools/quyen_lich_nen.py --ap-dung")
        return 1
    if kq["khong_do"]:
        if not a.json:
            print(f"⚪ Quyền lượt lịch: KHÔNG đo được trọn — không phải «đủ»{pham_vi}:")
            for x in kq["khong_do"]:
                print(f"   ⚪ {x}")
        return 2
    if not (a.json or a.im_khi_on):
        if kq.get("cho_bo_xet"):
            print(f"ⓘ {len(kq['cho_bo_xet'])} lệnh của tác vụ chạy ở chế độ «auto» chưa nằm sẵn trong allow: bộ xét của ứng dụng quyết từng lần, lượt không bị cắt.")
        print(f"🟢 Mọi lệnh {'của việc chính ' if kq.get('thieu_thu') else ''}của lượt lịch đã khai đều đã được phép trên máy này.{pham_vi}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
