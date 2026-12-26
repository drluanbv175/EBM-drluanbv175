#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PR CẶP cho agent: đưa `.claude/agents/*.md` đã sửa ở repo GỐC sang bản sao trong repo Y KHOA (21/11/2026).

VÌ SAO CÓ
=========
`.claude/agents/*.md` của repo gốc là nguồn DUY NHẤT; repo y khoa giữ bản sao y hệt (dùng bởi `runtime/agent_registry.py`,
khoá băm trong `runtime/manifests/agent_source_manifest.csv` + hằng `MANIFEST_SELF_CHECK_SHA256`). Ngày 20/11/2026 hai PR gốc
(#454 sửa `cap-nhat-guideline.md`, #456 sửa `_CONNECTOR-CHUNG-CU.md`) gộp mà KHÔNG có PR cặp: bản sao y khoa dạy agent «cổng chỉ
cảnh báo» trong khi cổng đã CHẶN; BH107 đỏ ở lượt nền 6 giờ sau. Làm PR cặp bằng tay gồm 5 bước dễ sót (chép tệp → sinh lại
manifest → dán SHA vào hằng → `--check` → commit có biến EBM_WORKSPACE_ROOT). Ý tưởng «kiểm lệch theo TRẠNG THÁI, im lặng khi
không đổi» mượn từ plugin research-superpowers (bác sĩ 21/11/2026: «Nếu Plugins không có giúp nâng cấp hệ thống thì không cài»
— plugin KHÔNG cài; chỉ dựng lại ý tưởng có ích trong hệ).

LÀM GÌ
======
  • Báo cáo (mặc định, chỉ đọc): so từng agent có ở CẢ hai repo — bản gốc (HEAD của checkout đang chạy) với bản trên
    `origin/<nhánh y khoa>` (đã fetch) và bản ở CÂY y khoa trên máy:
      - `can_pr_cap`  : gốc MỚI HƠN origin y khoa ⇒ cần PR cặp (`--ap-dung`);
      - `can_keo_cay` : origin đã trùng gốc nhưng cây y khoa trên máy chưa kéo ⇒ chỉ cần kéo cây (không mở PR trùng);
      - `can_guong_ve_goc`: y khoa MỚI HƠN (bản gốc đang giữ là một bản CŨ trong lịch sử y khoa) ⇒ gương NGƯỢC về gốc;
      - `xem_tay`     : hai bên cùng đổi, hoặc lịch sử không cho biết bên nào mới hơn ⇒ người xem, máy KHÔNG chép;
      - `chi_goc`     : agent chỉ có ở gốc ⇒ thêm agent mới vào y khoa là quyết định riêng (đổi số agent), máy không tự chép.
  • `--staged` (chốt pre-commit của repo gốc): agent đang STAGE khác bản origin y khoa ⇒ IN NHẮC kèm lệnh; LUÔN mã 0 — không chặn
    (PR cặp đi sau PR gốc vài phút–vài giờ là bình thường). Không gọi mạng: so với origin đã fetch lần gần nhất.
  • `--ap-dung`: tạo worktree `~/.ebm-worktrees/ykhoa-dong-bo-agent-<giờ>` từ `origin/<nhánh>`, chép NGUYÊN VĂN các tệp
    `can_pr_cap` (bản HEAD gốc), chạy `scripts/regenerate_agent_manifest.py --write`, thay SHA vào `MANIFEST_SELF_CHECK_SHA256` kèm một
    dòng chú thích ngày, chạy `--check`, commit (đặt EBM_WORKSPACE_ROOT để pre-commit y khoa tìm được chốt workspace). `--mo-pr` đẩy
    nhánh và mở PR bằng `gh`; không có cờ đó thì in lệnh đẩy/mở PR. KHÔNG tự gộp PR. Không chép agent chỉ có ở gốc.
Nguồn chép là bản ĐÃ COMMIT (HEAD) của checkout gốc — thay đổi chưa commit không bao giờ sang y khoa (có cảnh báo).

  • `--vao <worktree y khoa>` (23/11/2026): chép agent khác nhau vào một worktree y khoa ĐANG CÓ (vd nhánh tích hợp), sinh lại
    manifest, thay SHA, `--check`; KHÔNG commit. `--sinh-trach-nhiem` chạy trước `tools/sinh_tai_lieu_trach_nhiem.py --ghi` của
    cây đích vào nguồn agent gốc (khi bảng PHAN_CONG đổi) — gốc có tệp đổi thì dừng, nhắc commit ở gốc rồi chạy lại.
  • `--go-xung-dot <worktree y khoa>` (04/12/2026): gỡ xung đột SỔ ĐĂNG KÝ AGENT khi đang `git merge` nhánh chính vào một PR
    y khoa. Hằng `MANIFEST_SELF_CHECK_SHA256` ghim cứng ⇒ hai PR cùng đổi agent LUÔN xung đột ở `runtime/agent_registry.py`
    (+ đôi khi manifest) — phiên 04/12 gặp 6 lần (#495 ×3, #500 ×2, #505 ×2), mỗi lần gỡ tay 7 bước. Công cụ chỉ làm khi AN TOÀN:
    đang có MERGE_HEAD (không hỗ trợ rebase/cherry-pick) · chỉ registry/manifest còn xung đột · phía nhánh chỉ đổi registry ở hằng
    SHA và dòng chú thích. Khi đó: lấy registry + manifest của phía được gộp (MERGE_HEAD), sinh lại manifest từ agent ĐÃ GỘP của
    cây, thay SHA kèm chú thích ngày, `--check`, `git add` hai tệp. KHÔNG commit, KHÔNG đẩy — người chạy test rồi commit. Mã
    thoát: 0 đã gỡ (hoặc không có xung đột sổ) · 1 không an toàn để tự gỡ (in lý do, không đụng tệp) · 2 không đo được · 3 hỏng.
    (06/12/2026) Cùng phép đó gỡ luôn xung đột SỔ ĐỘT BIẾN `config/dot_bien_dinh_ky.json`: mọi PR thêm chốt đều nối mục vào cuối
    mảng `dot_bien` ⇒ hai PR song song LUÔN xung đột ở đuôi tệp (PR #540 gộp nền 4 lần, #537 3 lần, #542 1 lần trong một ngày;
    mỗi phiên tự viết script gộp riêng trong scratchpad). Gộp BA CHIỀU theo khoá `ma` (điểm chung · HEAD · MERGE_HEAD): mục chỉ
    một bên thêm/sửa/xoá ⇒ lấy thay đổi đó; hai bên sửa KHÁC nhau cùng mục, hoặc một bên xoá còn bên kia sửa ⇒ xung đột thật ⇒
    mã 1, không đụng tệp. Khoá khác ngoài `dot_bien` cũng gộp ba chiều như thế. Thứ tự: mục theo MERGE_HEAD (nhánh chính) trước,
    mục chỉ nhánh có nối sau. Trước khi ghi còn kiểm: không trùng `ma` ở bất kỳ phía nào và kết quả, mỗi `cu` còn ĐÚNG MỘT lần
    trong `tep` của cây đã gộp (luật của `kiem_dot_bien_dinh_ky.py`) — sai ⇒ mã 1, nêu mục, không ghi. Định dạng JSON giữ theo
    bản MERGE_HEAD (thụt lề, ensure_ascii=False, LF cuối tệp).
  • (09/12/2026) Repo y khoa BỎ hằng ghim `MANIFEST_SELF_CHECK_SHA256` và nhật ký nối thêm trong registry — registry tự kiểm
    manifest TRÙNG TỪNG BYTE bản chuẩn tắc (mỗi dòng agent cách một dòng trống ⇒ hai PR sửa hai agent khác nhau gộp sạch). Mọi
    chế độ ở trên vẫn chạy: registry còn hằng ghim (nhánh cũ) ⇒ thay SHA + chú thích như trước; đã bỏ hằng ⇒ chỉ sinh lại
    manifest, KHÔNG đụng registry. `--go-xung-dot` khi CHỈ manifest xung đột ⇒ sinh lại manifest, giữ nguyên registry nhánh.
  • (26/12/2026) XÉT CHIỀU trước khi chép (`chieu_lech`): PR y khoa có khi sửa agent trước, gốc nhận gương sau. Trước đây mọi
    tệp lệch đều bị coi là «gốc mới hơn» ⇒ `--ap-dung` dựng commit XOÁ nội dung 9 agent vừa gộp ở y khoa (chỉ chốt trước khi
    đẩy chặn được). `--ap-dung` và `--vao` nay chỉ chép tệp mà gốc chắc chắn mới hơn.
  • (26/12/2026) HAI CHIỀU TỰ ĐỘNG nằm ở `tools/guong_agent_tu_dong.py` (tu_sua_chua gọi mỗi phiên, làm ở nền): mở PR gương ở bên cũ hơn,
    gộp khi CI xanh và nội dung còn trùng byte repo nguồn. Công cụ này vẫn dùng khi cần làm tay một chiều gốc → y khoa.
Dùng:  python3 tools/dong_bo_agent_y_khoa.py                     # báo cáo
       python3 tools/dong_bo_agent_y_khoa.py --ap-dung [--mo-pr]  # dựng PR cặp
       python3 tools/dong_bo_agent_y_khoa.py --vao ~/.ebm-worktrees/<cây> [--sinh-trach-nhiem]
       python3 tools/dong_bo_agent_y_khoa.py --staged             # chốt pre-commit (chỉ nhắc)
       python3 tools/dong_bo_agent_y_khoa.py --go-xung-dot ~/.ebm-worktrees/<cây PR đang merge>
Mã thoát (báo cáo/--ap-dung): 0 khớp hết / đã dựng xong · 1 còn việc (PR cặp hoặc kéo cây) · 2 không đo được (vắng repo y khoa,
không đọc được origin) · 3 dựng PR cặp hỏng (manifest/--check/commit).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import Callable

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
NHANH_Y_KHOA = "feat/r1-1-2-design-gap-remediation"
THU_MUC_AGENT = ".claude/agents"
TEP_REGISTRY = "runtime/agent_registry.py"
TEP_MANIFEST = "runtime/manifests/agent_source_manifest.csv"
TEP_SO_DOT_BIEN = "config/dot_bien_dinh_ky.json"
# Dòng registry phía nhánh được phép khác điểm chung khi tự gỡ: chú thích, dòng trống, dòng hex SHA của hằng.
MAU_DONG_CHO_PHEP = re.compile(r'\s*(?:#.*)?|\s*"[0-9a-f]{64}"\s*')
MAU_SHA_MOI = re.compile(r"Self-check SHA-256 của manifest MỚI:\s*([0-9a-f]{64})")
MAU_HANG_SHA = re.compile(r'(MANIFEST_SELF_CHECK_SHA256 = \(\n\s*")([0-9a-f]{64})("\n\))')


def goc_y_khoa(repo: Path = REPO) -> Path | None:
    """Repo y khoa: lồng (`repo/medical-ebm-automation`), anh em, hoặc dưới EBM_WORKSPACE_ROOT (worktree ngoài OneDrive)."""
    try:
        sp = importlib.util.spec_from_file_location("_dbay_bst", repo / "tools" / "ban_sao_tran.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        p = m.duong_goc("medical-ebm-automation", repo)
    except Exception:  # noqa: BLE001
        p = None
    if p is None and os.environ.get("EBM_WORKSPACE_ROOT"):
        q = Path(os.environ["EBM_WORKSPACE_ROOT"]) / "medical-ebm-automation"
        p = q if q.exists() else None
    return p


def _git(repo: Path, *args: str, timeout: int = 60) -> tuple[int, bytes]:
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, timeout=timeout)
        return r.returncode, r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 1, b""


def doc_git(repo: Path, rev_duong: str) -> bytes | None:
    """`git show <rev>:<đường>` — None khi không có (tệp vắng ở rev đó, hoặc lỗi git)."""
    rc, out = _git(repo, "show", rev_duong)
    return out if rc == 0 else None


GOC_MOI, Y_KHOA_MOI, KHONG_RO = "goc_moi", "y_khoa_moi", "khong_ro"


def ma_blob(nd: bytes) -> str:
    """Mã blob git (SHA-1) của nội dung — không cần gọi git."""
    return hashlib.sha1(b"blob %d\0" % len(nd) + nd, usedforsecurity=False).hexdigest()


def blob_trong_lich_su(repo: Path, rev: str, ten: str) -> set[str]:
    """Mọi bản (mã blob) tệp agent từng có trong lịch sử của `rev`, kể cả bản sinh ra ở commit gộp. Lỗi git ⇒ rỗng."""
    rc, out = _git(repo, "log", "--full-history", "-m", "--raw", "--no-abbrev", "--no-renames", "--format=", rev, "--",
                   f"{THU_MUC_AGENT}/{ten}")
    if rc != 0:
        return set()
    ma: set[str] = set()
    for d in out.decode("utf-8", "replace").split("\n"):
        o = d.split()
        if d.startswith(":") and len(o) >= 4:
            ma |= {o[2], o[3]}
    return ma - {"0" * 40}


def chieu_lech(ten: str, goc: bytes, y_khoa: bytes, *, repo: Path, rev_goc: str, mea: Path, rev_y_khoa: str) -> str:
    """Bên nào MỚI HƠN khi hai bản khác nhau: bản của bên cũ phải nằm trong lịch sử của bên mới. Cả hai chiều cùng đúng (một
    bên hoàn nguyên) hoặc không chiều nào đúng (hai bên cùng đổi, lịch sử cụt) ⇒ KHONG_RO — không đoán."""
    y_cu = ma_blob(y_khoa) in blob_trong_lich_su(repo, rev_goc, ten)
    g_cu = ma_blob(goc) in blob_trong_lich_su(mea, rev_y_khoa, ten)
    if y_cu == g_cu:
        return KHONG_RO
    return GOC_MOI if y_cu else Y_KHOA_MOI


def phan_loai(ten_ds: list[str], doc_goc: Callable[[str], bytes | None], doc_origin: Callable[[str], bytes | None],
              doc_cay: Callable[[str], bytes | None], chieu: Callable[[str, bytes, bytes], str]) -> list[dict]:
    """Phân loại từng agent theo ba bản (gốc · origin y khoa · cây y khoa trên máy) và chiều mới cũ. Hàm thuần — dễ kiểm."""
    ra = []
    for ten in sorted(set(ten_ds)):
        g = doc_goc(ten)
        if g is None:
            continue
        o = doc_origin(ten)
        if o is None:
            loai = "chi_goc"
        elif g != o:
            loai = {GOC_MOI: "can_pr_cap", Y_KHOA_MOI: "can_guong_ve_goc"}.get(chieu(ten, g, o), "xem_tay")
        else:
            c = doc_cay(ten)
            loai = "can_keo_cay" if (c is not None and c != o) else "khop"
        ra.append({"ten": ten, "loai": loai})
    return ra


GIOI_HAN_DONG = 120   # ruff line-length của repo y khoa


def cap_nhat_sha(van_ban: str, sha_moi: str, ghi_chu: str) -> str:
    """Thay SHA trong `MANIFEST_SELF_CHECK_SHA256 = (\\n    "<hex>"\\n)` và chèn chú thích ngay trước hằng — NGẮT ở
    ≤ 120 ký tự mỗi dòng (21/11/2026: PR cặp 7 agent sinh dòng 233 ký tự ⇒ ruff E501 của repo y khoa chặn commit).
    Mẫu không khớp đúng một lần ⇒ ValueError (không đoán chỗ sửa)."""
    if not re.fullmatch(r"[0-9a-f]{64}", sha_moi):
        raise ValueError("SHA mới không phải 64 ký tự hex")
    if len(MAU_HANG_SHA.findall(van_ban)) != 1:
        raise ValueError("không thấy đúng MỘT hằng MANIFEST_SELF_CHECK_SHA256 dạng chuẩn")
    moi = MAU_HANG_SHA.sub(lambda m: m.group(1) + sha_moi + m.group(3), van_ban)
    chu_thich = "\n".join(textwrap.wrap(ghi_chu, width=GIOI_HAN_DONG, initial_indent="# ", subsequent_indent="# ",
                                        break_on_hyphens=False, break_long_words=False)) or "#"
    return moi.replace("MANIFEST_SELF_CHECK_SHA256 = (", f"{chu_thich}\nMANIFEST_SELF_CHECK_SHA256 = (", 1)


MAU_CON_HANG_GHIM = re.compile(r"^MANIFEST_SELF_CHECK_SHA256\s*=", re.M)


def con_hang_ghim(van_ban: str) -> bool:
    """Registry còn hằng ghim mã băm cả manifest (cây y khoa TRƯỚC 09/12/2026)? Khớp DÒNG THI HÀNH (đầu dòng), không
    khớp chú thích nhắc tên hằng."""
    return bool(MAU_CON_HANG_GHIM.search(van_ban))


def cap_nhat_sau_sinh_lai(reg: Path, dau_ra: str, ghi_chu: str) -> str | None:
    """Sau `regenerate_agent_manifest.py --write`. Registry còn hằng ghim ⇒ thay SHA + chú thích như cũ (nhánh cũ chưa
    nhận thay đổi 09/12/2026). Registry đã bỏ hằng (manifest tự kiểm theo bản chuẩn tắc) ⇒ KHÔNG đụng registry: không
    còn SHA để thay, không nối nhật ký (nhật ký nối thêm chính là điểm nóng xung đột). None = ổn; chuỗi = lỗi."""
    van_ban = reg.read_text(encoding="utf-8")
    if not con_hang_ghim(van_ban):
        return None
    m = MAU_SHA_MOI.search(dau_ra or "")
    if not m:
        return "registry còn hằng ghim MANIFEST_SELF_CHECK_SHA256 nhưng sinh lại manifest không in SHA mới"
    try:
        reg.write_text(cap_nhat_sha(van_ban, m.group(1), ghi_chu), encoding="utf-8", newline="\n")
    except ValueError as e:
        return str(e)
    return None


def ten_agent_hai_ben(repo: Path, mea: Path, nhanh: str) -> list[str]:
    """Tên `*.md` ở thư mục agent của gốc (HEAD) hợp với của origin y khoa — đủ để thấy cả agent chỉ-gốc."""
    def ds(r: Path, rev: str) -> set[str]:
        rc, out = _git(r, "ls-tree", "--name-only", f"{rev}:{THU_MUC_AGENT}")
        return {x for x in out.decode("utf-8", "replace").split("\n") if x.endswith(".md")} if rc == 0 else set()
    return sorted(ds(repo, "HEAD") | ds(mea, f"origin/{nhanh}"))


def bao_cao(repo: Path, mea: Path | None, nhanh: str) -> tuple[int, list[dict], list[str]]:
    if mea is None or not (mea / ".git").exists():
        return 2, [], ["⚪ không thấy repo y khoa (lồng/anh em/EBM_WORKSPACE_ROOT) — không đo được"]
    if _git(mea, "rev-parse", "--verify", f"origin/{nhanh}")[0] != 0:
        return 2, [], [f"⚪ repo y khoa chưa có origin/{nhanh} — chạy `git -C {mea} fetch origin` rồi đo lại"]
    ds = phan_loai(ten_agent_hai_ben(repo, mea, nhanh),
                   lambda t: doc_git(repo, f"HEAD:{THU_MUC_AGENT}/{t}"),
                   lambda t: doc_git(mea, f"origin/{nhanh}:{THU_MUC_AGENT}/{t}"),
                   lambda t: (mea / THU_MUC_AGENT / t).read_bytes() if (mea / THU_MUC_AGENT / t).is_file() else None,
                   lambda t, g, o: chieu_lech(t, g, o, repo=repo, rev_goc="HEAD", mea=mea, rev_y_khoa=f"origin/{nhanh}"))
    pr = [x["ten"] for x in ds if x["loai"] == "can_pr_cap"]
    keo = [x["ten"] for x in ds if x["loai"] == "can_keo_cay"]
    chi = [x["ten"] for x in ds if x["loai"] == "chi_goc"]
    ve_goc = [x["ten"] for x in ds if x["loai"] == "can_guong_ve_goc"]
    tay = [x["ten"] for x in ds if x["loai"] == "xem_tay"]
    dong = [f"Agent gốc (HEAD) ↔ y khoa (origin/{nhanh}): {len(ds)} tệp · cần PR cặp {len(pr)} · cần kéo cây {len(keo)} · "
            f"cần gương về gốc {len(ve_goc)} · cần xem tay {len(tay)} · chỉ có ở gốc {len(chi)}"]
    if pr:
        dong.append(f"  🟠 cần PR CẶP: {', '.join(pr)} → python3 tools/dong_bo_agent_y_khoa.py --ap-dung --mo-pr")
    if ve_goc:
        dong.append(f"  🟠 y khoa MỚI HƠN, cần gương VỀ GỐC: {', '.join(ve_goc)} — kéo gốc và xem PR gốc đang mở trước, rồi chép bản "
                    "y khoa về gốc bằng một PR gốc; máy KHÔNG chép gốc đè lên")
    if tay:
        dong.append(f"  🟠 không rõ bên nào mới hơn, XEM TAY: {', '.join(tay)} — hai bên cùng đổi hoặc lịch sử không đủ; "
                    "máy KHÔNG chép")
    if keo:
        dong.append(f"  🟡 origin y khoa đã trùng gốc, CÂY y khoa trên máy chưa kéo: {', '.join(keo)} → "
                    f"git -C \"{mea}\" pull --ff-only (khi không có thay đổi chưa commit chồng lấn của phiên khác)")
    if chi:
        dong.append(f"  ⓘ chỉ có ở gốc: {', '.join(chi)} — thêm agent vào y khoa là quyết định riêng (đổi số agent), máy không tự chép")
    chua_commit = _git(repo, "status", "--porcelain", "--", THU_MUC_AGENT)[1].decode("utf-8", "replace").strip()
    if chua_commit:
        dong.append("  ⚠ agent ở gốc có thay đổi CHƯA COMMIT — không sang y khoa; commit ở gốc trước rồi chạy lại")
    return (1 if (pr or keo or ve_goc or tay) else 0), ds, dong


def canh_bao_staged(repo: Path, mea: Path | None, nhanh: str) -> list[str]:
    """Agent STAGE ở gốc mà khác bản origin y khoa ⇒ dòng nhắc. Không có gì / không đo được ⇒ danh sách rỗng (im lặng)."""
    rc, out = _git(repo, "diff", "--cached", "--name-only", "--diff-filter=AM", "--", f"{THU_MUC_AGENT}/*.md")
    ten = [Path(x).name for x in out.decode("utf-8", "replace").split("\n") if x.strip()] if rc == 0 else []
    if not ten or mea is None or _git(mea, "rev-parse", "--verify", f"origin/{nhanh}")[0] != 0:
        return []
    ds = phan_loai(ten, lambda t: doc_git(repo, f":{THU_MUC_AGENT}/{t}"),
                   lambda t: doc_git(mea, f"origin/{nhanh}:{THU_MUC_AGENT}/{t}"), lambda t: None,
                   lambda t, g, o: chieu_lech(t, g, o, repo=repo, rev_goc="HEAD", mea=mea, rev_y_khoa=f"origin/{nhanh}"))
    pr = [x["ten"] for x in ds if x["loai"] == "can_pr_cap"]
    khac = [x["ten"] for x in ds if x["loai"] in ("can_guong_ve_goc", "xem_tay")]
    nhac = [f"⚠ {len(khac)} agent đang commit ở gốc mà bản y khoa có nội dung gốc CHƯA TỪNG nhận ({', '.join(khac)}) — đưa phần "
            "đó về gốc trước, kẻo mất."] if khac else []
    if not pr:
        return nhac
    return nhac + [f"⚠ NHẮC PR CẶP: {len(pr)} agent đang commit ở gốc khác bản sao trong repo y khoa ({', '.join(pr)}).",
            "  Gộp PR gốc xong (hoặc ngay sau commit này) chạy: python3 tools/dong_bo_agent_y_khoa.py --ap-dung --mo-pr",
            "  (quên bước này ⇒ agent y khoa dạy luật cũ; BH107/hòm việc chỉ bắt được sau vài giờ — sự cố 20/11/2026)"]


TRAN_TIEU_DE = 200  # GitHub từ chối tiêu đề PR > 256 ký tự; chừa lề


def tieu_de_pr_cap(ten: list[str]) -> str:
    """Tiêu đề commit/PR cặp. Nhiều tệp ⇒ đếm + vài tên đầu; danh sách đủ nằm ở thân.

    Đo 30/11/2026: luật mới cho CẢ đội đổi 65 tệp ⇒ tiêu đề ghép đủ tên dài hơn 256 ký tự ⇒ `gh pr create` bị GitHub từ
    chối, PR cặp không mở được dù nhánh đã đẩy.
    """
    day_du = f"chore(agents): đồng bộ bản sao {', '.join(ten)} với nguồn gốc"
    if len(day_du) <= TRAN_TIEU_DE:
        return day_du
    dau: list[str] = []
    for t in ten:
        if len(f"chore(agents): đồng bộ bản sao {len(ten)} tệp ({', '.join([*dau, t])}, …) với nguồn gốc") > TRAN_TIEU_DE:
            break
        dau.append(t)
    giua = f" ({', '.join(dau)}, …)" if dau else ""
    return f"chore(agents): đồng bộ bản sao {len(ten)} tệp{giua} với nguồn gốc"


def ap_dung(repo: Path, mea: Path, nhanh: str, ten: list[str], *, mo_pr: bool, luc: dt.datetime | None = None,
            chay: Callable[..., subprocess.CompletedProcess] = subprocess.run,
            goc_wt: Path | None = None, rev_goc: str = "HEAD", ten_nhanh: str | None = None) -> tuple[int, list[str]]:
    """Dựng PR cặp cho `ten` trong worktree mới của repo y khoa. Trả (mã, dòng báo cáo). `rev_goc`/`ten_nhanh`: lượt tự động
    (tools/guong_agent_tu_dong.py) chép từ `origin/master` và đặt tên nhánh riêng để chỉ tự gộp PR của chính nó.
    `goc_wt` mặc định `~/.ebm-worktrees` (ngoài OneDrive, không ở /private/tmp — CLAUDE.md §0.7)."""
    luc = luc or dt.datetime.now()
    nhan = luc.strftime("%Y%m%d-%H%M")
    wt = (goc_wt or Path.home() / ".ebm-worktrees") / f"ykhoa-dong-bo-agent-{nhan}"
    nhanh_moi = ten_nhanh or f"claude/dong-bo-agent-{nhan}"
    if wt.exists():
        return 3, [f"✗ {wt} đã tồn tại — không ghi chồng"]
    r = chay(["git", "-C", str(mea), "worktree", "add", "-q", "-b", nhanh_moi, str(wt), f"origin/{nhanh}"],
             capture_output=True, text=True)
    if r.returncode != 0:
        return 3, [f"✗ tạo worktree hỏng: {(r.stderr or '').strip()[:300]}"]
    for t in ten:
        du_lieu = doc_git(repo, f"{rev_goc}:{THU_MUC_AGENT}/{t}")
        if du_lieu is None:
            return 3, [f"✗ không đọc được {rev_goc}:{THU_MUC_AGENT}/{t} ở gốc"]
        (wt / THU_MUC_AGENT / t).write_bytes(du_lieu)
    r = chay([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--write"], cwd=wt, capture_output=True, text=True)
    if r.returncode != 0:
        return 3, [f"✗ sinh lại manifest hỏng (mã {r.returncode}) — worktree giữ ở {wt} để xem"]
    loi = cap_nhat_sau_sinh_lai(wt / TEP_REGISTRY, r.stdout,
                                f"{luc:%d/%m/%Y}: đồng bộ bản sao {', '.join(ten)} với nguồn gốc (tools/dong_bo_agent_y_khoa.py).")
    if loi:
        return 3, [f"✗ {loi} — worktree giữ ở {wt}"]
    r = chay([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--check"], cwd=wt, capture_output=True, text=True)
    if r.returncode != 0:
        return 3, [f"✗ regenerate_agent_manifest.py --check KHÔNG đạt — worktree giữ ở {wt}"]
    env = dict(os.environ)
    env.setdefault("EBM_WORKSPACE_ROOT", str(mea.parent if (mea.parent / ".githooks" / "pre-commit").exists() else repo))
    them = [f"{THU_MUC_AGENT}/{t}" for t in ten] + [TEP_REGISTRY, "runtime/manifests/agent_source_manifest.csv"]
    chay(["git", "-C", str(wt), "add", "--", *them], capture_output=True, text=True)
    tieu_de = tieu_de_pr_cap(ten)
    than = (f"Repo gốc đổi {len(ten)} tệp agent mà bản sao trong repo y khoa chưa nhận. Chép nguyên văn bản HEAD của gốc, "
            "sinh lại manifest (scripts/regenerate_agent_manifest.py --write), --check đạt. "
            f"Dựng bằng tools/dong_bo_agent_y_khoa.py.\n\nTệp: {', '.join(ten)}."
            "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
    r = chay(["git", "-C", str(wt), "commit", "-q", "-m", tieu_de, "-m", than], capture_output=True, text=True, env=env)
    if r.returncode != 0:
        return 3, [f"✗ commit hỏng (pre-commit?): {((r.stderr or '') + (r.stdout or '')).strip()[-400:]} — worktree {wt}"]
    dong = [f"✓ đã commit PR cặp ở {wt} (nhánh {nhanh_moi}): {', '.join(ten)}"]
    lenh_day = ["git", "-C", str(wt), "push", "-q", "-u", "origin", nhanh_moi]
    lenh_pr = ["gh", "pr", "create", "--repo", "drluanbv175/medical-ebm-automation", "--base", nhanh, "--head", nhanh_moi,
               "--title", tieu_de, "--body", than.split("\n\nCo-Authored-By")[0]
               + "\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)"]
    if not mo_pr:
        dong.append("  Đẩy + mở PR: thêm --mo-pr, hoặc tự chạy `git push` và `gh pr create` cho nhánh trên")
        return 0, dong
    r = chay(lenh_day, capture_output=True, text=True)
    if r.returncode != 0:
        return 3, dong + [f"✗ đẩy nhánh hỏng: {(r.stderr or '').strip()[-300:]}"]
    r = chay(lenh_pr, capture_output=True, text=True, cwd=wt)
    if r.returncode != 0:
        return 3, dong + [f"✗ mở PR hỏng: {(r.stderr or '').strip()[-300:]}"]
    return 0, dong + [f"✓ PR cặp: {(r.stdout or '').strip().splitlines()[-1] if (r.stdout or '').strip() else '(gh không in URL)'}"
                      " — bác sĩ gộp"]


def sinh_trach_nhiem(repo: Path, cay: Path, chay: Callable[..., subprocess.CompletedProcess] = subprocess.run
                     ) -> tuple[int, list[str]]:
    """Sinh lại khối trách nhiệm agent (bảng PHAN_CONG của `cay` đổi) VÀO nguồn agent ở gốc, bằng chính
    `tools/sinh_tai_lieu_trach_nhiem.py` của cây y khoa (23/11/2026). Gốc có tệp đổi ⇒ mã 1 + nhắc COMMIT ở gốc rồi mới
    chép sang: bản chép luôn lấy HEAD gốc, không lấy thay đổi chưa commit."""
    cong_cu = cay / "tools" / "sinh_tai_lieu_trach_nhiem.py"
    if not cong_cu.is_file():
        return 2, [f"⚪ cây y khoa {cay} không có tools/sinh_tai_lieu_trach_nhiem.py — không sinh được"]
    r = chay([sys.executable, "-B", str(cong_cu), "--ghi", "--agents-dir", str(repo / THU_MUC_AGENT)],
             cwd=cay, capture_output=True, text=True)
    if r.returncode != 0:
        return 3, [f"✗ sinh khối trách nhiệm hỏng (mã {r.returncode}): {((r.stderr or '') + (r.stdout or '')).strip()[-300:]}"]
    doi = _git(repo, "status", "--porcelain", "--", THU_MUC_AGENT)[1].decode("utf-8", "replace").strip()
    if doi:
        return 1, [f"🟠 đã sinh lại khối trách nhiệm ở gốc: {len(doi.splitlines())} tệp — commit ở gốc rồi chạy lại `--vao`"]
    return 0, ["✓ khối trách nhiệm agent ở gốc đã khớp bảng phân công của cây y khoa"]


def dong_bo_vao_cay(repo: Path, cay: Path, *, luc: dt.datetime | None = None,
                    chay: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> tuple[int, list[str]]:
    """Chép agent gốc (bản HEAD) VÀO một worktree y khoa ĐANG CÓ (23/11/2026 — nhánh tích hợp): mọi tệp agent có ở cả hai
    bên mà khác nhau, rồi sinh lại manifest, thay SHA vào MANIFEST_SELF_CHECK_SHA256, chạy `--check`. KHÔNG commit (người chạy
    commit cùng thay đổi của mình). Không thêm agent chỉ có ở gốc (đổi số agent là quyết định riêng). Trả (mã, dòng):
    0 khớp sẵn / đã chép đạt · 1 còn tệp không chép vì gốc không chắc mới hơn · 2 không đo được · 3 manifest/SHA/--check hỏng."""
    luc = luc or dt.datetime.now()
    thu_muc = cay / THU_MUC_AGENT
    if not thu_muc.is_dir() or not (cay / TEP_REGISTRY).is_file():
        return 2, [f"⚪ {cay} không phải cây y khoa (thiếu {THU_MUC_AGENT} hoặc {TEP_REGISTRY})"]
    rc, out = _git(repo, "ls-tree", "--name-only", f"HEAD:{THU_MUC_AGENT}")
    if rc != 0:
        return 2, ["⚪ không đọc được danh sách agent ở HEAD gốc"]
    ten_goc = [x for x in out.decode("utf-8", "replace").split("\n") if x.endswith(".md")]
    khac, chi_goc, bo_qua = [], [], []
    for t in ten_goc:
        dich = thu_muc / t
        if not dich.is_file():
            chi_goc.append(t)
            continue
        ban = doc_git(repo, f"HEAD:{THU_MUC_AGENT}/{t}")
        cu = dich.read_bytes()
        if ban is None or ban == cu:
            continue
        if chieu_lech(t, ban, cu, repo=repo, rev_goc="HEAD", mea=cay, rev_y_khoa="HEAD") == GOC_MOI:
            khac.append((t, ban))
        else:
            bo_qua.append(t)
    dong = []
    if _git(repo, "status", "--porcelain", "--", THU_MUC_AGENT)[1].strip():
        dong.append("  ⚠ agent ở gốc có thay đổi CHƯA COMMIT — không chép; commit ở gốc rồi chạy lại")
    if chi_goc:
        dong.append(f"  ⓘ chỉ có ở gốc (không chép): {', '.join(chi_goc)}")
    if bo_qua:
        dong.append(f"  🟠 KHÔNG chép vì gốc không chắc mới hơn (chép là mất nội dung y khoa): {', '.join(bo_qua)} — xem tay")
    if not khac and bo_qua:
        return 1, ["✗ không có agent nào chép được an toàn"] + dong
    if not khac:
        return 0, ["✓ agent của cây y khoa đã trùng HEAD gốc — không cần chép"] + dong
    for t, ban in khac:
        (thu_muc / t).write_bytes(ban)
    ten = [t for t, _ in khac]
    r = chay([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--write"], cwd=cay, capture_output=True, text=True)
    if r.returncode != 0:
        return 3, [f"✗ sinh lại manifest hỏng (mã {r.returncode}) ở {cay}"] + dong
    loi = cap_nhat_sau_sinh_lai(cay / TEP_REGISTRY, r.stdout,
                                f"{luc:%d/%m/%Y}: chép {len(ten)} agent từ nguồn gốc (tools/dong_bo_agent_y_khoa.py --vao).")
    if loi:
        return 3, [f"✗ {loi}"] + dong
    r = chay([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--check"], cwd=cay, capture_output=True, text=True)
    if r.returncode != 0:
        return 3, [f"✗ regenerate_agent_manifest.py --check KHÔNG đạt ở {cay}"] + dong
    return (1 if bo_qua else 0), [f"✓ đã chép {len(ten)} agent vào {cay}: {', '.join(ten)}; manifest sinh lại, --check đạt (chưa commit)"] + dong


def _dong_doi(repo: Path, tu: str, toi: str, duong: str) -> list[str] | None:
    """Các dòng +/- (GIỮ dấu, bỏ tiêu đề hunk) của `git diff -U0 tu toi -- duong`; None khi git lỗi."""
    rc, out = _git(repo, "diff", "-U0", "--no-color", tu, toi, "--", duong)
    if rc != 0:
        return None
    ra = []
    for d in out.decode("utf-8", "replace").split("\n"):
        if d.startswith(("+++", "---", "@@", "diff ", "index ", "new file", "deleted file")):
            continue
        if d[:1] in "+-" and d:
            ra.append(d)
    return ra


def gop_so_dot_bien_3_chieu(chung: dict, ours: dict, theirs: dict) -> tuple[dict | None, list[str]]:
    """Gộp BA CHIỀU sổ đột biến theo khoá `ma` (06/12/2026). `chung` = điểm chung, `ours` = HEAD (nhánh PR), `theirs` =
    MERGE_HEAD (nhánh chính). Trả (sổ đã gộp, []) hoặc (None, [mô tả xung đột thật]). Mục chỉ một bên đổi ⇒ lấy bên đổi; hai
    bên đổi giống nhau ⇒ một bản; hai bên đổi khác nhau, hoặc một bên xoá còn bên kia sửa ⇒ xung đột thật. Thứ tự: theo
    `theirs`, rồi mục chỉ `ours` có (theo thứ tự `ours`). Khoá cấp trên khác `dot_bien` gộp ba chiều cùng luật."""
    def _ban(x: object, ten: str) -> dict:
        if not isinstance(x, dict) or not isinstance(x.get("dot_bien"), list):
            raise ValueError(f"sổ phía {ten} không có mảng `dot_bien`")
        return x
    chung, ours, theirs = _ban(chung, "điểm chung"), _ban(ours, "HEAD"), _ban(theirs, "MERGE_HEAD")
    xung: list[str] = []
    bang: dict[str, dict[str, dict]] = {}
    for ten, so in (("điểm chung", chung), ("HEAD", ours), ("MERGE_HEAD", theirs)):
        ma_ds = [m.get("ma") if isinstance(m, dict) else None for m in so["dot_bien"]]
        if any(not isinstance(x, str) or not x for x in ma_ds):
            return None, [f"sổ phía {ten} có mục thiếu khoá `ma`"]
        trung = sorted({x for x in ma_ds if ma_ds.count(x) > 1})
        if trung:
            return None, [f"sổ phía {ten} trùng mã: {', '.join(trung[:5])}"]
        bang[ten] = {m["ma"]: m for m in so["dot_bien"]}
    b, o, t = bang["điểm chung"], bang["HEAD"], bang["MERGE_HEAD"]

    def _mot(khoa: str, vb: object, vo: object, vt: object) -> tuple[bool, object]:
        """(giữ?, giá trị) cho một mục; None = vắng. Ghi xung đột vào `xung`."""
        if vo == vt:
            return vo is not None, vo
        if vo == vb:
            return vt is not None, vt
        if vt == vb:
            return vo is not None, vo
        loai = ("một bên xoá, bên kia sửa" if vo is None or vt is None
                else "hai bên sửa khác nhau" if vb is not None else "hai bên thêm khác nhau")
        xung.append(f"{khoa} ({loai})")
        return False, None

    ra: list[dict] = []
    thu_tu = [m["ma"] for m in theirs["dot_bien"]] + [m["ma"] for m in ours["dot_bien"] if m["ma"] not in t] + \
        [ma for ma in b if ma not in t and ma not in o]
    for ma in thu_tu:
        giu, gt = _mot(ma, b.get(ma), o.get(ma), t.get(ma))
        if giu:
            ra.append(gt)  # type: ignore[arg-type]
    kq: dict = {}
    for k in list(theirs) + [k for k in ours if k not in theirs] + [k for k in chung if k not in theirs and k not in ours]:
        if k == "dot_bien":
            kq[k] = ra
            continue
        giu, gt = _mot(f"khoá «{k}»", chung.get(k), ours.get(k), theirs.get(k))
        if giu:
            kq[k] = gt
    return (None, xung) if xung else (kq, [])


def _dinh_dang_json(tho: str) -> int | None:
    """Thụt lề làm bản `tho` khớp byte khi dựng lại bằng json.dumps(ensure_ascii=False); None = không nhận ra (dùng 1)."""
    try:
        d = json.loads(tho)
    except ValueError:
        return None
    for thut in (1, 2, 4):
        if json.dumps(d, ensure_ascii=False, indent=thut) + ("\n" if tho.endswith("\n") else "") == tho:
            return thut
    return None


def chuan_bi_so_dot_bien(cay: Path, goc_chung: str, merge_head: str, bo_qua: set[str]) -> tuple[int, list[str], str | None]:
    """Dựng NỘI DUNG sổ đột biến đã gộp ba chiều cho phép merge đang dở — KHÔNG ghi tệp. Trả (mã, dòng, văn bản): 0 + văn bản
    sẵn sàng ghi · 1 xung đột thật / trùng mã / `cu` lệch cây (không ghi) · 2 không đọc được ba bản. `bo_qua` = tệp còn dấu
    xung đột (không kiểm `cu` trên đó)."""
    ban: dict[str, dict] = {}
    tho_t = ""
    for ten, rev in (("điểm chung", goc_chung), ("HEAD", "HEAD"), ("MERGE_HEAD", merge_head)):
        raw = doc_git(cay, f"{rev}:{TEP_SO_DOT_BIEN}")
        if raw is None:
            return 2, [f"⚪ không đọc được {TEP_SO_DOT_BIEN} ở phía {ten}"], None
        try:
            ban[ten] = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as e:
            return 2, [f"⚪ {TEP_SO_DOT_BIEN} phía {ten} không phải JSON hợp lệ ({e})"], None
        if ten == "MERGE_HEAD":
            tho_t = raw.decode("utf-8")
    try:
        kq, xung = gop_so_dot_bien_3_chieu(ban["điểm chung"], ban["HEAD"], ban["MERGE_HEAD"])
    except ValueError as e:
        return 2, [f"⚪ {e}"], None
    if kq is None:
        return 1, [f"🟠 {TEP_SO_DOT_BIEN}: xung đột thật ở {len(xung)} mục ({'; '.join(xung[:5])}) — gỡ tay (giữ ý cả hai "
                   "phía) rồi chạy lại"], None
    lech: list[str] = []
    for m in kq["dot_bien"]:
        tep, cu = m.get("tep"), m.get("cu")
        if not isinstance(tep, str) or not isinstance(cu, str) or not cu:
            lech.append(f"{m['ma']} (thiếu `tep`/`cu`)")
            continue
        if tep in bo_qua:
            continue
        duong = cay / tep
        if not duong.is_file():
            lech.append(f"{m['ma']} (không có tệp {tep})")
            continue
        so_lan = duong.read_text(encoding="utf-8", errors="replace").count(cu)
        if so_lan != 1:
            lech.append(f"{m['ma']} (`cu` có {so_lan} lần trong {tep})")
    if lech:
        return 1, [f"🟠 {TEP_SO_DOT_BIEN}: gộp được nhưng {len(lech)} mục LỆCH cây đã gộp ({'; '.join(lech[:5])}) — sửa sổ "
                   "cùng chốt (kiem_dot_bien_dinh_ky.py sẽ đỏ) rồi chạy lại; chưa ghi gì"], None
    thut = _dinh_dang_json(tho_t) or 1
    van_ban = json.dumps(kq, ensure_ascii=False, indent=thut) + ("\n" if tho_t.endswith("\n") or not tho_t else "")
    n = (len(ban["điểm chung"]["dot_bien"]), len(ban["HEAD"]["dot_bien"]), len(ban["MERGE_HEAD"]["dot_bien"]))
    return 0, [f"✓ sổ đột biến gộp ba chiều theo `ma`: điểm chung {n[0]} · HEAD {n[1]} · MERGE_HEAD {n[2]} ⇒ "
               f"{len(kq['dot_bien'])} mục, 0 trùng, 0 lệch cây"], van_ban


def go_xung_dot_registry(cay: Path, *, luc: dt.datetime | None = None,
                         chay: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> tuple[int, list[str]]:
    """Gỡ xung đột sổ đăng ký agent trong một phép `git merge` ĐANG DỞ ở cây y khoa (04/12/2026). Trả (mã, dòng):
    0 đã gỡ / không có xung đột sổ · 1 không an toàn để tự gỡ (không đụng tệp) · 2 không đo được · 3 manifest/SHA/--check hỏng.
    Chỉ tự gỡ khi: có MERGE_HEAD · mọi tệp còn xung đột thuộc {registry, manifest, sổ đột biến} · phía nhánh (HEAD) chỉ đổi
    registry ở hằng SHA/dòng chú thích so với điểm chung · sổ đột biến gộp ba chiều được (chuan_bi_so_dot_bien mã 0). Mọi
    điều kiện kiểm XONG mới ghi. Registry: lấy registry + manifest của MERGE_HEAD, sinh lại manifest từ agent ĐÃ GỘP của cây,
    thay SHA kèm chú thích, `--check`, `git add`. Sổ đột biến: ghi bản gộp, `git add`. KHÔNG commit."""
    luc = luc or dt.datetime.now()
    if not (cay / THU_MUC_AGENT).is_dir() or not (cay / TEP_REGISTRY).is_file():
        return 2, [f"⚪ {cay} không phải cây y khoa (thiếu {THU_MUC_AGENT} hoặc {TEP_REGISTRY})"]
    rc, out = _git(cay, "rev-parse", "-q", "--verify", "MERGE_HEAD")
    if rc != 0:
        return 2, ["⚪ không có phép `git merge` đang dở (thiếu MERGE_HEAD) — công cụ chỉ gỡ xung đột của merge, "
                   "không hỗ trợ rebase/cherry-pick (luật: gộp nhánh chính bằng merge, không rebase)"]
    merge_head = out.decode().strip()
    rc, out = _git(cay, "diff", "--name-only", "--diff-filter=U")
    if rc != 0:
        return 2, ["⚪ không đọc được danh sách tệp xung đột"]
    xung_dot = sorted(x for x in out.decode("utf-8", "replace").split("\n") if x)
    so = {TEP_REGISTRY, TEP_MANIFEST, TEP_SO_DOT_BIEN}
    ngoai = [x for x in xung_dot if x not in so]
    if ngoai:
        return 1, [f"🟠 còn {len(ngoai)} tệp xung đột ngoài sổ đăng ký: {', '.join(ngoai[:8])} — gỡ tay (giữ ý cả hai phía) "
                   "rồi chạy lại; công cụ chỉ gỡ registry/manifest/sổ đột biến"]
    if not xung_dot:
        return 0, ["✓ không có tệp xung đột nào — không cần gỡ sổ đăng ký"]
    rc, out = _git(cay, "merge-base", "HEAD", merge_head)
    if rc != 0:
        return 2, ["⚪ không tìm được điểm chung HEAD ↔ MERGE_HEAD"]
    goc_chung = out.decode().strip()
    dong_ra: list[str] = []
    so_moi: str | None = None
    if TEP_SO_DOT_BIEN in xung_dot:
        ma_so, dong_so, so_moi = chuan_bi_so_dot_bien(cay, goc_chung, merge_head, set(xung_dot))
        if ma_so != 0:
            return ma_so, dong_so
        dong_ra += dong_so
    if not ({TEP_REGISTRY, TEP_MANIFEST} & set(xung_dot)):
        return _ghi_so_dot_bien(cay, so_moi, dong_ra)
    if TEP_REGISTRY not in xung_dot:
        return _go_chi_manifest(cay, merge_head, so_moi, dong_ra, chay)
    doi = _dong_doi(cay, goc_chung, "HEAD", TEP_REGISTRY)
    if doi is None:
        return 2, ["⚪ không đọc được thay đổi registry phía nhánh"]
    la = [d for d in doi if not MAU_DONG_CHO_PHEP.fullmatch(d[1:])]
    if la:
        vd = next((d for d in la if d[0] == "+"), la[0])
        return 1, [f"🟠 phía nhánh đổi {TEP_REGISTRY} NGOÀI hằng SHA/chú thích ({len(la)} dòng, vd «{vd[:80]}») — "
                   "lấy bản của nhánh chính sẽ làm mất thay đổi đó; gỡ tay"]
    rc, _ = _git(cay, "checkout", merge_head, "--", TEP_REGISTRY, TEP_MANIFEST)
    if rc != 0:
        return 3, [f"✗ không lấy được {TEP_REGISTRY}/{TEP_MANIFEST} từ MERGE_HEAD"]
    r = chay([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--write"], cwd=cay, capture_output=True, text=True,
             encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return 3, [f"✗ sinh lại manifest hỏng (mã {r.returncode}) ở {cay} — registry/manifest đang là bản MERGE_HEAD"]
    tom = _git(cay, "log", "-1", "--format=%h %s", merge_head)[1].decode("utf-8", "replace").strip()
    m = MAU_SHA_MOI.search(r.stdout or "")
    loi = cap_nhat_sau_sinh_lai(cay / TEP_REGISTRY, r.stdout,
                                f"{luc:%d/%m/%Y}: gộp nhánh chính (tới {textwrap.shorten(tom, 72, placeholder='…')}) — gỡ xung đột sổ "
                                "đăng ký agent, sinh lại manifest (tools/dong_bo_agent_y_khoa.py --go-xung-dot).")
    if loi:
        return 3, [f"✗ {loi}"]
    r = chay([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", "--check"], cwd=cay, capture_output=True, text=True,
             encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return 3, [f"✗ regenerate_agent_manifest.py --check KHÔNG đạt ở {cay}"]
    if _git(cay, "add", "--", TEP_REGISTRY, TEP_MANIFEST)[0] != 0:
        return 3, ["✗ git add registry/manifest hỏng"]
    return _ghi_so_dot_bien(cay, so_moi, [
        f"✓ đã gỡ xung đột sổ đăng ký ở {cay}: registry + manifest theo MERGE_HEAD {merge_head[:8]}"
        f"{f', SHA mới {m.group(1)[:12]}…' if m and con_hang_ghim((cay / TEP_REGISTRY).read_text(encoding='utf-8')) else ''}"
        ", --check đạt, đã `git add` (CHƯA commit) — chạy test rồi commit với "
        "EBM_WORKSPACE_ROOT=<gốc OneDrive>"] + dong_ra)


def _go_chi_manifest(cay: Path, merge_head: str, so_moi: str | None, dong_ra: list[str],
                     chay: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> tuple[int, list[str]]:
    """Chỉ MANIFEST xung đột, registry gộp sạch (09/12/2026 — registry không còn hằng ghim nên hiếm khi xung đột): KHÔNG
    đụng registry của nhánh; lấy tạm manifest MERGE_HEAD để gỡ dấu xung đột rồi SINH LẠI từ agent đã gộp — manifest là
    sản phẩm phái sinh của `.claude/agents/`, không có «ý» của bên nào cần giữ. `--check` phải đạt rồi mới `git add`."""
    if con_hang_ghim((cay / TEP_REGISTRY).read_text(encoding="utf-8")):
        return 1, [f"🟠 chỉ manifest xung đột nhưng registry còn hằng ghim — sinh lại manifest sẽ lệch hằng mà registry "
                   f"không xung đột để thay; gỡ tay ở {cay} (chưa đụng tệp nào)"]
    if _git(cay, "checkout", merge_head, "--", TEP_MANIFEST)[0] != 0:
        return 3, [f"✗ không lấy được {TEP_MANIFEST} từ MERGE_HEAD"]
    for che_do in ("--write", "--check"):
        r = chay([sys.executable, "-B", "scripts/regenerate_agent_manifest.py", che_do], cwd=cay, capture_output=True,
                 text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            return 3, [f"✗ regenerate_agent_manifest.py {che_do} KHÔNG đạt ở {cay} (manifest đang là bản MERGE_HEAD)"]
    if _git(cay, "add", "--", TEP_MANIFEST)[0] != 0:
        return 3, [f"✗ git add {TEP_MANIFEST} hỏng"]
    return _ghi_so_dot_bien(cay, so_moi, [
        f"✓ chỉ manifest xung đột ở {cay}: sinh lại từ agent đã gộp (registry giữ nguyên), --check đạt, đã `git add` "
        "(CHƯA commit) — chạy test rồi commit với EBM_WORKSPACE_ROOT=<gốc OneDrive>"] + dong_ra)


def _ghi_so_dot_bien(cay: Path, van_ban: str | None, dong: list[str]) -> tuple[int, list[str]]:
    """Bước GHI cuối của --go-xung-dot cho sổ đột biến (văn bản đã dựng và kiểm ở chuan_bi_so_dot_bien); None = không có
    xung đột sổ ⇒ trả nguyên `dong`."""
    if van_ban is None:
        return 0, dong
    try:
        (cay / TEP_SO_DOT_BIEN).write_text(van_ban, encoding="utf-8", newline="\n")
    except OSError as e:
        return 3, [f"✗ không ghi được {TEP_SO_DOT_BIEN}: {e}"] + dong
    if _git(cay, "add", "--", TEP_SO_DOT_BIEN)[0] != 0:
        return 3, [f"✗ git add {TEP_SO_DOT_BIEN} hỏng"] + dong
    return 0, dong + [f"✓ đã ghi + `git add` {TEP_SO_DOT_BIEN} (CHƯA commit)"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="PR cặp cho agent gốc → bản sao repo y khoa (báo cáo mặc định)")
    ap.add_argument("--nhanh", default=NHANH_Y_KHOA, help="nhánh mặc định của repo y khoa")
    ap.add_argument("--staged", action="store_true", help="chốt pre-commit: chỉ nhắc, luôn mã 0")
    ap.add_argument("--ap-dung", action="store_true", help="dựng PR cặp trong worktree mới")
    ap.add_argument("--mo-pr", action="store_true", help="cùng --ap-dung: đẩy nhánh và mở PR bằng gh")
    ap.add_argument("--vao", type=Path, default=None,
                    help="chép agent (HEAD gốc) vào worktree y khoa ĐANG CÓ + manifest + SHA + --check; không commit")
    ap.add_argument("--go-xung-dot", type=Path, default=None,
                    help="gỡ xung đột sổ đăng ký agent của phép git merge đang dở ở worktree y khoa; không commit")
    ap.add_argument("--sinh-trach-nhiem", action="store_true",
                    help="cùng --vao: sinh lại khối trách nhiệm agent ở gốc theo PHAN_CONG của cây đích trước khi chép")
    a = ap.parse_args(argv)
    if a.go_xung_dot is not None:
        ma, dong = go_xung_dot_registry(a.go_xung_dot.expanduser().resolve())
        print("\n".join(dong))
        return ma
    if a.vao is not None:
        cay = a.vao.expanduser().resolve()
        if a.sinh_trach_nhiem:
            ma, dong = sinh_trach_nhiem(REPO, cay)
            print("\n".join(dong))
            if ma != 0:
                return ma
        ma, dong = dong_bo_vao_cay(REPO, cay)
        print("\n".join(dong))
        return ma
    mea = goc_y_khoa(REPO)
    if a.staged:
        dong = canh_bao_staged(REPO, mea, a.nhanh)
        if dong:
            print("\n".join(dong), file=sys.stderr)
        return 0
    ma, ds, dong = bao_cao(REPO, mea, a.nhanh)
    print("\n".join(dong))
    if not a.ap_dung or ma == 2:
        return ma
    pr = [x["ten"] for x in ds if x["loai"] == "can_pr_cap"]
    if not pr:
        print("Không có tệp cần PR cặp.")
        return ma
    if shutil.which("git") is None:
        print("⚪ không có git")
        return 2
    ma2, dong2 = ap_dung(REPO, mea, a.nhanh, pr, mo_pr=a.mo_pr)
    print("\n".join(dong2))
    return ma2


if __name__ == "__main__":
    raise SystemExit(main())
