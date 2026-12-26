#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TỰ KÉO HAI REPO KHI MỞ PHIÊN — cây CHÍNH luôn ở bản mới nhất trên GitHub (chỉ tua nhanh).

VÌ SAO CÓ (29/11/2026). Bác sĩ hỏi «Có tự động tải repo, skill hay những vấn đề cần thiết chưa». Đo sống: skill,
cấu hình, chỉ mục bộ nhớ đã tự động mỗi phiên; repo thì KHÔNG — `kiem_cay_lam_viec.py` cố ý chỉ đo và báo,
`dong_bo_tat_ca.py` làn git chỉ nói «N commit chưa KÉO». Bác sĩ chốt: «Tiếp tục làm 2 vấn đề còn lại, PR xanh
thì gộp cho tôi». Hại của cây lạc hậu đã có thật: phiên mới đọc mã cũ rồi chẩn sai (BH93 — báo «chưa vá» thứ đã
vá); lịch nền và `tu_khoi_dong` chạy script TỪ cây chính nên chạy luôn mã cũ (memory 29/09/2026, lượt tuần sập
vì cây chưa có bản vá đã gộp). Công cụ này được `tu_sua_chua.py` gọi ĐẦU TIÊN mỗi phiên (Mac và Windows), để mọi
việc tự sửa sau nó chạy trên mã mới.

CHỈ KÉO KHI ĐỦ MỌI ĐIỀU KIỆN — thiếu một là KHÔNG chạm cây, chỉ in lý do:
  1. không phải phiên Cloud (container clone mới mỗi phiên, không có gì để kéo);
  2. cây CHÍNH — gốc dò qua `--git-common-dir`/`ebm.cayChinh` (`dong_bo_skill_claude_codex._resolve_repo_root`),
     repo y khoa ở vị trí lồng/anh em (`kiem_cay_lam_viec.cac_cay_can_soi`); KHÔNG BAO GIỜ đụng worktree phiên;
  3. đang đứng ở nhánh CHÍNH khai báo (`kiem_cay_lam_viec.NHANH_CHINH` — một nơi định nghĩa); không đổi nhánh hộ;
  4. không có thao tác git dở (merge · rebase · cherry-pick · revert · `index.lock`);
  5. chỉ LẠC HẬU, không có commit cục bộ chưa đẩy (lệch hai phía ⇒ không tự gộp);
  6. `sync_safety_check.py` không 🔴 (chỉ gọi khi thật sự có commit cần kéo — chốt mất ~10 giây);
  7. `git merge --ff-only` — git tự từ chối khi sửa đổi chưa commit (thường của phiên khác) trùng tệp sắp đổi.
     NGOẠI LỆ DUY NHẤT (09/12/2026): mọi tệp trùng đều GIỐNG TỪNG BYTE bản ở origin (một phiên chạy công cụ trên cây
     chính rồi cùng nội dung đã vào origin qua PR) ⇒ `git update-index` đúng các tệp đó rồi tua nhanh lại — chỉ ghi
     CHỈ MỤC, không ghi một byte nội dung nào; lần hai vẫn hỏng ⇒ trả chỉ mục về đúng bản chụp. Chỉ cần MỘT tệp khác
     (kể cả khác bit thực thi, là liên kết tắt, chỉ mục đang xung đột) ⇒ giữ hành vi cũ, nêu tên tệp khác.
  8. HỒ SƠ ĐỀ TÀI RỜI KHO THÌ TỆP TRÊN ĐĨA Ở LẠI (23/12/2026 — bác sĩ: «Đồng ý, tạo kho riêng»). Bản mới gỡ TRỌN một
     thư mục `exports/<đề tài>/` khỏi kho công khai ⇒ tua nhanh thường làm git XOÁ tệp trên đĩa, OneDrive lan việc xoá
     sang máy kia. Trước khi tua nhanh, bỏ đúng các tệp đó khỏi CHỈ MỤC (`git update-index --force-remove`, không đụng
     cây làm việc) ⇒ tệp ở lại nguyên từng byte, kể cả phần sửa chưa commit. Chỉ áp cho đề tài không còn tệp nào ở bản
     mới; đề tài còn trong kho mà bản mới xoá vài tệp thì git xoá như thường (tệp cũ không được nằm lại làm số liệu cũ).
     Ngoài `exports/` (26/12/2026 — gói trình bác sĩ ở `audit/` có chép chữ của hồ sơ): cũng ở lại khi `.gitignore` của
     bản mới NÊU ĐÍCH DANH tệp hay thư mục đó (`/audit/goi.md`, `/audit/goi`), vì bản mới chỉ thôi theo dõi chứ không
     xoá. Dòng có ký tự đại diện không tính; tệp bị xoá mà không được nêu tên thì git xoá như thường.
  9. TỆP VỪA KÉO BỊ CẮT CỤT THÌ LẤY LẠI (26/12/2026). Đo thật: sau lần kéo 18:11, `tools/run_g7_auto.py` của cây y khoa
     còn 983.040/1.092.981 byte (đúng 15 khối 64 KiB) mà công cụ vẫn in «khớp GitHub», vì HEAD đúng còn tệp trên đĩa thì
     không ai soi. Nay sau khi kéo, và cả khi cây đã khớp (lần kéo có thể do tiến trình khác làm), soi các tệp mà lần HEAD
     đổi gần nhất ghi ra. CHỈ lấy lại khi đủ ba điều: nội dung đang có là phần đầu nguyên vẹn của bản trong kho (không
     mất chữ nào của ai), chỉ mục vẫn là bản trong kho, và tệp không được ghi SAU lần kéo (ghi sau = có thể người khác vừa
     sửa ⇒ để nguyên).
KHÔNG commit · KHÔNG push · KHÔNG stash/reset/checkout (trừ mục 9: ghi lại đúng bản trong kho) · KHÔNG đổi nhánh. Không hỏi được GitHub, không phải repo,
chốt an toàn không chạy được ⇒ ⚪ «chưa kiểm được» (mã 0 khi chưa biết cây lạc hậu) — «không đo được» KHÔNG phải
«có vấn đề» (BH08), cũng KHÔNG phải «khớp».

Dùng:
    python3 tools/tu_keo_repo.py               # kiểm (có fetch, không đổi cây)
    python3 tools/tu_keo_repo.py --ap-dung     # kéo tua nhanh nơi đủ điều kiện
    … --im-khi-on                              # im khi khớp (cho tu_sua_chua/hook)

Mã thoát: 0 = mọi cây khớp GitHub (hoặc chưa kiểm được) · 1 = còn cây lạc hậu hoặc còn tệp vừa kéo bị cắt cụt (đã kéo,
đã lấy lại xong thì lượt kiểm sau trả 0).
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Callable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

TOOLS = Path(__file__).resolve().parent
FETCH_CON_MOI_GIAY = 90          # vừa fetch trong chừng ấy giây ⇒ không fetch lại (lượt kiểm → sửa → kiểm của tu_sua_chua)
HAN_MANG_GIAY = 30
TRE_HEAD_GIAY = 5                # git ghi tệp TRƯỚC rồi mới dời HEAD ⇒ tệp do lần kéo ghi không mới hơn HEAD quá vài giây
# Biến môi trường định vị repo: rò từ hook pre-commit/pytest sang tiến trình con là git chạy nhầm repo
# (memory 27/10/2026 — «biến GIT_* rò rỉ làm mọi phép kiểm chạy sai thư mục»).
_BIEN_GIT_DINH_VI = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                     "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_PREFIX", "GIT_NAMESPACE")
_THAO_TAC_DO = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply", "index.lock")


def _nap(ten: str):
    """Nạp một công cụ cùng thư mục theo đường dẫn tệp (không phụ thuộc sys.path nơi gọi).

    Đăng ký vào `sys.modules` TRƯỚC khi chạy (dataclass của module cần). Gọi ở MỨC ĐẦU TỆP, ngoài mọi `try`:
    tên/tệp sai phải VỠ TO — bản nháp đầu nạp trong `try/except Exception` nên lỗi import bị nuốt thành ⚪ «chưa
    kiểm được» im lặng (đúng bẫy memory 29/11 của chi_muc_bo_nho)."""
    ten_mod = f"_tkr_{ten}"
    spec = importlib.util.spec_from_file_location(ten_mod, TOOLS / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten_mod] = mod
    spec.loader.exec_module(mod)
    return mod


_KCL = _nap("kiem_cay_lam_viec")              # NHANH_CHINH · ten_repo · cac_cay_can_soi — một nơi định nghĩa
_DBS = _nap("dong_bo_skill_claude_codex")     # _resolve_repo_root — chịu được .git ngoài cây (B1)
_HV = _nap("hom_viec_mot_cua")                # phong_nen — làm mới hòm việc ở nền sau khi kéo (30/11/2026)


def _git(cay: Path, *args: str, timeout: int = HAN_MANG_GIAY, chi_ra: bool = False,
         tep_bo_qua: Path | None = None) -> tuple[int, str]:
    """Chạy git trong `cay`; trả (mã, stdout+stderr đã strip). Không bao giờ ném; không bao giờ hỏi mật khẩu.

    `chi_ra=True`: chỉ stdout, KHÔNG strip — cho đầu ra `-z` (cảnh báo ở stderr không được lẫn vào danh sách tên tệp).
    `tep_bo_qua`: danh sách tệp bỏ qua chỉ có hiệu lực cho đúng lệnh này (`core.excludesFile`)."""
    env = {k: v for k, v in os.environ.items() if k not in _BIEN_GIT_DINH_VI}
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        them = ["-c", f"core.excludesFile={tep_bo_qua.as_posix()}"] if tep_bo_qua else []
        r = subprocess.run(["git", *them, *args], cwd=cay, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout, env=env)
        if chi_ra:
            return r.returncode, r.stdout or ""
        return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()
    except (OSError, subprocess.SubprocessError):
        return 99, ""


def _duong_git(cay: Path, ten: str) -> Path | None:
    ma, ra = _git(cay, "rev-parse", "--path-format=absolute", "--git-path", ten)
    return Path(ra.splitlines()[-1]) if ma == 0 and ra else None


def cac_cay_chinh() -> list[Path]:
    """Cây CHÍNH của repo gốc + repo y khoa (không bao giờ là worktree phiên)."""
    return _KCL.cac_cay_can_soi(_DBS._resolve_repo_root(TOOLS))


def soi(cay: Path, nhanh_chinh: dict[str, str] | None = None) -> dict:
    """Đo MỘT cây (có fetch nhánh chính nếu lần fetch trước đã cũ). Không đổi cây làm việc.

    `trang_thai` ∈ khop · can_keo · sai_nhanh · dang_do · lech · chua_kiem."""
    nhanh_chinh = _KCL.NHANH_CHINH if nhanh_chinh is None else nhanh_chinh
    kq: dict = {"cay": cay, "ten": cay.name, "trang_thai": "chua_kiem", "ly_do": ""}
    if _git(cay, "rev-parse", "--is-inside-work-tree")[1] != "true":
        kq["ly_do"] = "không phải cây git"
        return kq
    ten = _KCL.ten_repo(cay)
    kq["ten"] = ten
    chinh = nhanh_chinh.get(ten)
    if not chinh:
        kq["ly_do"] = f"repo «{ten}» không có nhánh chính khai báo"
        return kq
    kq["chinh"] = chinh
    kq["nhanh"] = _git(cay, "rev-parse", "--abbrev-ref", "HEAD")[1]
    fetch_head = _duong_git(cay, "FETCH_HEAD")
    moi = fetch_head is not None and fetch_head.is_file() and time.time() - fetch_head.stat().st_mtime < FETCH_CON_MOI_GIAY
    if not moi:
        ma, ra = _git(cay, "fetch", "-q", "origin", chinh)
        if ma != 0:
            kq["ly_do"] = "không hỏi được GitHub (mạng?)" + (f" — {ra.splitlines()[-1]}" if ra else "")
            return kq
    ref = f"origin/{chinh}"
    if _git(cay, "rev-parse", "--verify", "--quiet", ref)[0] != 0:
        kq["ly_do"] = f"không có ref {ref}"
        return kq
    sau = _git(cay, "rev-list", "--count", f"HEAD..{ref}")
    truoc = _git(cay, "rev-list", "--count", f"{ref}..HEAD")
    if sau[0] != 0 or truoc[0] != 0:
        kq["ly_do"] = "không đếm được commit (cây nông?)"
        return kq
    kq["sau"], kq["truoc"], kq["ref"] = int(sau[1]), int(truoc[1]), ref
    if kq["sau"] == 0:
        kq["trang_thai"] = "khop"
    elif kq["nhanh"] != chinh:
        kq["trang_thai"] = "sai_nhanh"
        kq["ly_do"] = f"cây chính đang ở nhánh «{kq['nhanh']}», không phải {chinh} — không đổi nhánh hộ"
    elif any((p := _duong_git(cay, t)) is not None and p.exists() for t in _THAO_TAC_DO):
        kq["trang_thai"] = "dang_do"
        kq["ly_do"] = "đang có thao tác git dở (merge/rebase/cherry-pick hoặc index.lock)"
    elif kq["truoc"] > 0:
        kq["trang_thai"] = "lech"
        kq["ly_do"] = f"có {kq['truoc']} commit cục bộ chưa đẩy — lệch hai phía, không tự gộp"
    else:
        kq["trang_thai"] = "can_keo"
    return kq


def an_toan_onedrive(goc: Path) -> int:
    """Mã thoát của `sync_safety_check.py` của cây gốc (0 xanh · 1 vàng · 2 đỏ); không chạy được ⇒ 99."""
    try:
        return subprocess.run([sys.executable, str(goc / "tools" / "sync_safety_check.py")], cwd=goc,
                              capture_output=True, timeout=180).returncode
    except (OSError, subprocess.SubprocessError):
        return 99


VUNG_HO_SO = "exports/"          # hồ sơ đề tài: rời kho công khai (sang kho riêng) nhưng PHẢI còn trên đĩa


def thoi_theo_doi(cay: Path, ref: str) -> list[str] | None:
    """Tệp ngoài `exports/` mà bản `ref` không còn theo dõi và `.gitignore` của nó nêu đích danh. None ⇒ không đo được."""
    ma, ra = _git(cay, "diff", "--name-only", "--no-renames", "--diff-filter=D", "-z", "HEAD", ref, timeout=180,
                  chi_ra=True)
    mat = [p for p in _tach_z(ra) if not p.startswith(VUNG_HO_SO)]
    if ma != 0 or not mat:
        return None if ma != 0 else []
    ma, ra = _git(cay, "ls-tree", "-z", "--name-only", ref, "--", ".gitignore", chi_ra=True)
    if ma != 0 or not ra:
        return None if ma != 0 else []
    ma, ra = _git(cay, "show", f"{ref}:.gitignore", chi_ra=True)
    if ma != 0:
        return None
    # so tên NGUYÊN VĂN nên dòng có ký tự đại diện không khớp tệp nào. git chỉ bỏ khoảng trắng CUỐI dòng: dòng thụt đầu
    # dòng là một mẫu khác, git không coi tệp đó là được bỏ qua
    ten = {d[1:] for d in (x.rstrip() for x in ra.splitlines()) if d.startswith("/")}
    thu_muc = tuple(x.rstrip("/") + "/" for x in ten)
    return [p for p in mat if p in ten or p.startswith(thu_muc)]


def ho_so_roi_kho(cay: Path, ref: str) -> list[str] | None:
    """Tệp của những đề tài mà bản `ref` gỡ TRỌN thư mục `exports/<đề tài>/` (HEAD còn, `ref` không còn tệp nào), cộng
    tệp ngoài `exports/` mà bản `ref` chỉ thôi theo dõi (`thoi_theo_doi`).

    None ⇒ không đo được (không được suy ra «không có»). Tệp lẻ ngay dưới `exports/` không thuộc đề tài nào ⇒ bỏ qua."""
    theo_de_tai: list[dict[str, list[str]]] = []
    for moc in ("HEAD", ref):
        ma, ra = _git(cay, "ls-tree", "-r", "--name-only", "-z", moc, "--", VUNG_HO_SO, timeout=180, chi_ra=True)
        if ma != 0:
            return None
        nhom: dict[str, list[str]] = {}
        for p in _tach_z(ra):
            phan = p.split("/")
            if len(phan) >= 3:
                nhom.setdefault(phan[1], []).append(p)
        theo_de_tai.append(nhom)
    cu, moi = theo_de_tai
    them = thoi_theo_doi(cay, ref)
    if them is None:
        return None
    return sorted([*(p for de_tai, ds in cu.items() if de_tai not in moi for p in ds), *them])


def _tach_z(s: str) -> list[str]:
    return [p for p in s.split("\0") if p]


def _ke_ten(ds: list[str], toi_da: int = 3) -> str:
    return ", ".join(ds[:toi_da]) + (f" … (+{len(ds) - toi_da})" if len(ds) > toi_da else "")


def _giong_ban_dich(cay: Path, ref: str, p: str, theo_bit_thuc_thi: bool) -> bool:
    """Tệp `p` ở cây làm việc có GIỐNG TỪNG BYTE bản ở `ref` không (nội dung qua lọc .gitattributes như git so).

    Đích không có tệp ⇒ giống khi cây cũng không có. Chỉ nhận tệp thường (100644/100755); liên kết tắt luôn «khác»
    (`git hash-object` đi theo liên kết, băm tệp đích ⇒ sẽ khớp nhầm); khác bit thực thi (khi git theo dõi bit này)
    ⇒ «khác». Không đo được ⇒ «khác» (an toàn: giữ hành vi từ chối)."""
    duong = cay / p
    ma, ra = _git(cay, "ls-tree", "-z", ref, "--", p, chi_ra=True)
    if ma != 0:
        return False
    muc = _tach_z(ra)
    if not muc:
        return not os.path.lexists(duong)
    mode, kieu, blob = muc[0].partition("\t")[0].split()
    if kieu != "blob" or mode not in ("100644", "100755"):
        return False
    if duong.is_symlink() or not duong.is_file():
        return False
    if theo_bit_thuc_thi and bool(duong.stat().st_mode & 0o111) != (mode == "100755"):
        return False
    ma, bam = _git(cay, "hash-object", "--", p)
    return ma == 0 and bam == blob


def tep_trung(cay: Path, ref: str, bo_qua: list[str] | tuple[str, ...] = ()) -> tuple[list[str], list[str]] | None:
    """Các tệp lần tua nhanh sẽ đổi mà ở cây đang có sửa đổi (chỉ mục hoặc cây làm việc) hoặc là tệp chưa theo dõi;
    chia (giống từng byte bản ở `ref`, khác). None ⇒ không đo được.

    `--no-renames`: đổi tên bị git gộp thành MỘT tên mới ⇒ tên cũ đang sửa dở sẽ lọt khỏi danh sách.
    `bo_qua`: tệp hồ sơ rời kho đã bỏ khỏi chỉ mục (mục 8) — git không còn đụng tới chúng nên không phải tệp trùng."""
    hoi = (("diff", "--name-only", "--no-renames", "-z", "HEAD", ref),
           ("diff", "--name-only", "--no-renames", "-z", "HEAD"),
           ("diff", "--cached", "--name-only", "--no-renames", "-z", "HEAD"),
           ("ls-files", "--others", "--exclude-standard", "-z"))
    tap: list[set[str]] = []
    for lenh in hoi:
        ma, ra = _git(cay, *lenh, timeout=180, chi_ra=True)
        if ma != 0:
            return None
        tap.append(set(_tach_z(ra)))
    sap_doi, wt, chi_muc, chua_theo_doi = tap
    trung = sorted(((wt | chi_muc | chua_theo_doi) & sap_doi) - set(bo_qua))
    theo_bit = _git(cay, "config", "--bool", "core.filemode")[1] != "false" and os.name != "nt"
    giong, khac = [], []
    for p in trung:
        (giong if _giong_ban_dich(cay, ref, p, theo_bit) else khac).append(p)
    return giong, khac


def _chup_chi_muc(cay: Path, ds: list[str]) -> dict[str, str | None] | None:
    """Bản chụp mục chỉ mục của từng tệp (dòng `ls-files -s`; None = chưa có trong chỉ mục) để trả lại nếu cần.
    Có mục đang XUNG ĐỘT (stage ≠ 0) hoặc không đọc được ⇒ None: không đụng."""
    chup: dict[str, str | None] = {}
    for p in ds:
        ma, ra = _git(cay, "ls-files", "-s", "-z", "--", f":(literal){p}", chi_ra=True)
        if ma != 0:
            return None
        muc = _tach_z(ra)
        if any(m.partition("\t")[0].split()[2] != "0" for m in muc) or len(muc) > 1:
            return None
        chup[p] = muc[0].partition("\t")[0] if muc else None
    return chup


def _tra_chi_muc(cay: Path, chup: dict[str, str | None]) -> None:
    """Trả chỉ mục về đúng bản chụp — chỉ chỉ mục, không đụng cây làm việc."""
    for p, dong in chup.items():
        if dong is None:
            _git(cay, "update-index", "--force-remove", "--", p)
        else:
            mode, sha, _stage = dong.split()
            _git(cay, "update-index", "--add", "--cacheinfo", f"{mode},{sha},{p}")


def keo(kq: dict) -> tuple[bool, str]:
    """`git merge --ff-only` lên ref nhánh chính. Trả (thành công, mô tả).

    Git từ chối mà MỌI tệp trùng đều giống từng byte bản ở origin ⇒ cập nhật chỉ mục đúng các tệp đó rồi tua nhanh lại
    (xem docstring đầu tệp, mục 7)."""
    cay, ref = kq["cay"], kq["ref"]
    roi = ho_so_roi_kho(cay, ref)
    if roi is None:
        return False, "không đo được bản mới có gỡ hồ sơ khỏi kho hay không — không kéo (tệp trên đĩa có thể bị xoá)"
    if not roi:
        return _tua_nhanh(cay, ref, ())
    chup = _chup_chi_muc(cay, roi)
    if chup is None:
        return False, "hồ sơ rời kho nhưng chỉ mục đang xung đột/không đọc được — không đụng"
    co_truoc = [p for p in roi if os.path.lexists(cay / p)]
    # từng lô 100 tệp: Windows giới hạn một dòng lệnh ~32.000 ký tự, hai đề tài thật đã ~24.000
    bo_duoc = all(_git(cay, "update-index", "--force-remove", "--", *roi[i:i + 100], timeout=180)[0] == 0
                  for i in range(0, len(roi), 100))
    ok, mo_ta = _tua_nhanh(cay, ref, roi) if bo_duoc else (False, "không bỏ được hồ sơ rời kho khỏi chỉ mục")
    if not ok:
        _tra_chi_muc(cay, chup)
        return False, mo_ta
    mat = [p for p in co_truoc if not os.path.lexists(cay / p)]
    ten = sorted({p.split("/")[1] if p.startswith(VUNG_HO_SO) else p for p in roi})
    mo_ta += (f"; {len(co_truoc) - len(mat)}/{len(co_truoc)} tệp hồ sơ GIỮ NGUYÊN trên đĩa vì rời kho công khai: "
              f"{_ke_ten(ten)}")
    if mat:
        mo_ta += f"; 🔴 {len(mat)} tệp hồ sơ KHÔNG còn trên đĩa: {_ke_ten(mat)} — lấy lại từ kho riêng"
    return True, mo_ta


def _tua_nhanh(cay: Path, ref: str, bo_qua: list[str] | tuple[str, ...]) -> tuple[bool, str]:
    """Phần tua nhanh của `keo` (mục 7). `bo_qua`: tệp hồ sơ rời kho đã bỏ khỏi chỉ mục."""
    if not bo_qua:
        return _tua_nhanh_voi(cay, ref, (), None)
    # Lúc này `.gitignore` trên đĩa còn là bản cũ, chưa nêu tên tệp nào ở `bo_qua`: git thấy chúng là tệp chưa theo dõi
    # và từ chối cả lần kéo. Nêu tên chúng trong một tệp bỏ qua chỉ dùng cho đúng lệnh này.
    with tempfile.TemporaryDirectory(prefix="tu-keo-") as tam:
        tep = Path(tam) / "bo-qua"
        tep.write_text("".join("/" + re.sub(r"([*?\[\\ ])", r"\\\1", p) + "\n" for p in bo_qua), encoding="utf-8",
                       newline="\n")
        return _tua_nhanh_voi(cay, ref, bo_qua, tep)


def _tua_nhanh_voi(cay: Path, ref: str, bo_qua: list[str] | tuple[str, ...], tep_bo_qua: Path | None) -> tuple[bool, str]:
    cu = _git(cay, "rev-parse", "--short=8", "HEAD")[1]
    ma, ra = _git(cay, "merge", "--ff-only", "-q", ref, timeout=180, tep_bo_qua=tep_bo_qua)
    ghi_them = ""
    if ma != 0:
        dong = [d for d in ra.splitlines() if d.strip()]
        tu_choi = "git từ chối tua nhanh (sửa đổi chưa commit trùng tệp sắp đổi?)" + (
            f" — {dong[0].strip()}" if dong else "")
        tt = tep_trung(cay, ref, bo_qua)
        if tt is None or not (tt[0] or tt[1]):
            return False, tu_choi
        giong, khac = tt
        if khac:
            return False, (f"git từ chối tua nhanh: {len(khac)} tệp đang sửa KHÁC bản GitHub — {_ke_ten(khac)} "
                           "(để nguyên, không đụng)")
        chup = _chup_chi_muc(cay, giong)
        if chup is None:
            return False, tu_choi + " · chỉ mục đang xung đột/không đọc được — không đụng"
        ma, _ = _git(cay, "update-index", "--add", "--remove", "--", *giong)
        if ma == 0:
            ma, ra = _git(cay, "merge", "--ff-only", "-q", ref, timeout=180, tep_bo_qua=tep_bo_qua)
        if ma != 0:
            _tra_chi_muc(cay, chup)
            return False, (f"git từ chối tua nhanh kể cả sau khi nhận {len(giong)} tệp giống từng byte — đã trả chỉ "
                           "mục về như cũ")
        ghi_them = (f"; {len(giong)} tệp đang sửa đã GIỐNG TỪNG BYTE bản GitHub nên chỉ cập nhật chỉ mục, không ghi "
                    f"nội dung: {_ke_ten(giong)}")
    moi = _git(cay, "rev-parse", "--short=8", "HEAD")[1]
    return True, f"{cu}→{moi}{ghi_them}"


def _git_byte(cay: Path, *args: str, timeout: int = 180) -> bytes | None:
    """Như `_git` nhưng trả stdout NGUYÊN BYTE (để so nội dung tệp); lệnh hỏng ⇒ None."""
    env = {k: v for k, v in os.environ.items() if k not in _BIEN_GIT_DINH_VI}
    try:
        r = subprocess.run(["git", *args], cwd=cay, capture_output=True, timeout=timeout, env=env)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def tep_cat_cut(cay: Path) -> list[tuple[str, int, int]] | None:
    """Tệp do lần HEAD đổi gần nhất ghi ra mà trên đĩa chỉ còn PHẦN ĐẦU của bản trong kho (mục 9 docstring đầu tệp).

    Trả (tên, byte đang có, byte đủ). [] = không có (kể cả cây chưa từng kéo lần nào); None = không đo được.
    So với `cat-file --filters` chứ không so blob thô: Windows đổi xuống dòng khi lấy tệp ra."""
    ma, moc = _git(cay, "reflog", "show", "-1", "--date=unix", "--format=%gd", "HEAD")
    khop = re.search(r"@\{(\d+)", moc) if ma == 0 else None
    if khop is None:
        return None
    if _git(cay, "rev-parse", "--verify", "--quiet", "HEAD@{1}")[0] != 0:
        return []
    tap: list[set[str]] = []
    for lenh in (("diff", "--name-only", "--no-renames", "-z", "HEAD@{1}", "HEAD"),
                 ("diff", "--name-only", "--no-renames", "-z"),
                 ("diff", "--cached", "--name-only", "--no-renames", "-z", "HEAD")):
        ma, ra = _git(cay, *lenh, timeout=180, chi_ra=True)
        if ma != 0:
            return None
        tap.append(set(_tach_z(ra)))
    vua_ghi, dang_khac, da_xep = tap
    cut: list[tuple[str, int, int]] = []
    for p in sorted((vua_ghi & dang_khac) - da_xep):
        duong = cay / p
        if duong.is_symlink() or not duong.is_file():
            continue
        if duong.stat().st_mtime > int(khop.group(1)) + TRE_HEAD_GIAY:
            continue
        du = _git_byte(cay, "cat-file", "--filters", f"HEAD:{p}")
        if du is None:
            return None
        co = duong.read_bytes()
        if len(co) < len(du) and du.startswith(co):
            cut.append((p, len(co), len(du)))
    return cut


def lay_lai_tep_cut(cay: Path, cut: list[tuple[str, int, int]]) -> list[str]:
    """Ghi lại đúng bản trong kho cho từng tệp cắt cụt; trả tên các tệp VẪN chưa đủ sau khi ghi (đọc lại từ đĩa)."""
    con: list[str] = []
    for p, _co, _du in cut:
        _git(cay, "checkout-index", "-f", "-u", "--", p, timeout=180)
        try:
            tren_dia = (cay / p).read_bytes()
        except OSError:
            tren_dia = None
        if tren_dia is None or tren_dia != _git_byte(cay, "cat-file", "--filters", f"HEAD:{p}"):
            con.append(p)
    return con


def xu_ly_cat_cut(cay: Path, nhan: str, ap_dung: bool, noi: Callable[[str], object] = print) -> bool:
    """Soi (và lấy lại nếu `ap_dung`) tệp cắt cụt của lần kéo gần nhất. True ⇒ còn tệp chưa đủ.

    Có tệp cụt thì LUÔN in, kể cả ở chế độ im; `noi` chỉ dùng cho dòng ⚪ không đo được."""
    cut = tep_cat_cut(cay)
    if cut is None:
        noi(f"⚪ {nhan}: chưa soi được tệp cắt cụt của lần kéo gần nhất")
        return False
    if not cut:
        return False
    ke = _ke_ten([f"{p} ({co}/{du} byte)" for p, co, du in cut])
    if not ap_dung:
        print(f"🔴 {nhan}: {len(cut)} tệp vừa kéo bị CẮT CỤT — {ke}; chạy --ap-dung để lấy lại từ kho")
        return True
    con = lay_lai_tep_cut(cay, cut)
    if con:
        print(f"🔴 {nhan}: {len(con)} tệp vừa kéo bị CẮT CỤT, chưa lấy lại được — {_ke_ten(con)}")
        return True
    print(f"🩹 {nhan}: {len(cut)} tệp vừa kéo bị cắt cụt, đã lấy lại đủ từ kho — {ke}")
    return False


def phong_hom_viec_nen() -> bool:
    """Vừa kéo mã mới ⇒ bảng hòm việc (PR chờ gộp, cổng…) sinh trước lần kéo đã cũ: phóng `hom_viec_mot_cua --lam-moi` Ở NỀN
    (30/11/2026 — đo thật: hòm báo «7 PR chờ gộp» 11 giờ sau khi cả 7 đã gộp). Hook hòm việc chạy SONG SONG với hook này nên
    không tự thấy lần kéo của chính phiên đó. Lỗi LÚC CHẠY ⇒ False; việc kéo không bao giờ hỏng vì việc phụ này (module
    nạp ở đầu tệp, ngoài `try` — tên sai thì vỡ to)."""
    try:
        return bool(_HV.phong_nen())
    except (OSError, subprocess.SubprocessError, ValueError):
        return False


def chay(ap_dung: bool, im: bool, cac_cay: list[Path] | None = None,
         an_toan: Callable[[Path], int] | None = None, moi_truong: dict | None = None,
         nhanh_chinh: dict[str, str] | None = None, sau_khi_keo: Callable[[], object] | None = None) -> int:
    """Đo (và kéo nếu `ap_dung`) mọi cây chính. Trả mã thoát (xem docstring đầu tệp).

    `sau_khi_keo`: gọi MỘT lần nếu có ít nhất một cây vừa kéo thành công (`main` truyền `phong_hom_viec_nen`; phép thử
    không truyền ⇒ không phóng tiến trình thật)."""
    env = os.environ if moi_truong is None else moi_truong
    noi = (lambda *_: None) if im else print
    if str(env.get("CLAUDE_CODE_REMOTE", "")).lower() == "true":
        noi("⚪ phiên Cloud — container clone mới mỗi phiên, không tự kéo.")
        return 0
    try:
        cac_cay = cac_cay_chinh() if cac_cay is None else cac_cay
    except (OSError, subprocess.SubprocessError, ValueError) as e:   # chỉ lỗi LÚC CHẠY (git/hệ tệp) mới là ⚪
        noi(f"⚪ không dò được cây chính ({type(e).__name__}: {e}) — chưa kiểm được.")
        return 0
    an_toan = an_toan_onedrive if an_toan is None else an_toan
    ket_qua = [soi(c, nhanh_chinh) for c in cac_cay]
    con_lac_hau = False
    da_keo = False
    ma_an_toan: int | None = None
    for kq in ket_qua:
        nhan = f"{kq['ten']} ({kq.get('chinh', '?')})"
        tt = kq["trang_thai"]
        if tt == "khop":
            if xu_ly_cat_cut(kq["cay"], nhan, ap_dung, noi):
                con_lac_hau = True
            else:
                noi(f"🟢 {nhan}: khớp GitHub")
            continue
        if tt == "chua_kiem":
            noi(f"⚪ {nhan}: chưa kiểm được — {kq['ly_do']}")
            continue
        if tt != "can_keo":
            con_lac_hau = True
            print(f"🟡 {nhan}: lạc hậu {kq['sau']} commit — không tự kéo: {kq['ly_do']}")
            continue
        if not ap_dung:
            con_lac_hau = True
            print(f"⬇ {nhan}: lạc hậu {kq['sau']} commit — kéo được (chạy --ap-dung)")
            continue
        if ma_an_toan is None:
            ma_an_toan = an_toan(cac_cay[0])
        if ma_an_toan not in (0, 1):
            con_lac_hau = True
            ly_do = ("sync_safety_check báo 🔴 DỪNG (đợi OneDrive xanh)" if ma_an_toan == 2
                     else "chốt an toàn OneDrive không chạy được — chưa biết an toàn")
            print(f"🟡 {nhan}: lạc hậu {kq['sau']} commit — không tự kéo: {ly_do}")
            continue
        ok, mo_ta = keo(kq)
        if ok:
            da_keo = True
            print(f"⬇ {nhan}: đã kéo {kq['sau']} commit ({mo_ta})")
            if xu_ly_cat_cut(kq["cay"], nhan, ap_dung, noi):
                con_lac_hau = True
        else:
            con_lac_hau = True
            print(f"🟡 {nhan}: lạc hậu {kq['sau']} commit — {mo_ta}")
    if da_keo and sau_khi_keo is not None:
        try:
            sau_khi_keo()
        except Exception:  # noqa: BLE001
            pass
    return 1 if con_lac_hau else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Tự kéo (chỉ tua nhanh) cây chính của hai repo khi đủ điều kiện an toàn")
    ap.add_argument("--ap-dung", action="store_true", help="kéo thật nơi đủ điều kiện (mặc định chỉ kiểm)")
    ap.add_argument("--im-khi-on", action="store_true", help="im khi mọi cây khớp hoặc chưa kiểm được")
    a = ap.parse_args(argv)
    return chay(a.ap_dung, a.im_khi_on, sau_khi_keo=phong_hom_viec_nen)


if __name__ == "__main__":
    raise SystemExit(main())
