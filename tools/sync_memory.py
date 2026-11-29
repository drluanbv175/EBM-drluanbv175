#!/usr/bin/env python3
"""sync_memory.py — Đồng bộ BỘ NHỚ Claude qua OneDrive (Mac↔Windows).

VẤN ĐỀ: bộ nhớ tự-động của Claude nằm ở `~/.claude/projects/<đường-dẫn-mã-hóa>/memory/`
— NGOÀI cây OneDrive → KHÔNG tự sync. Đổi máy = "mất trí nhớ" dự án.

MỖI DỰ ÁN MỘT BỘ NHỚ — MỖI BỘ NHỚ MỘT MIRROR (vá 01/10/2026): Claude Code đặt bộ nhớ theo thư mục
MỞ PHIÊN và quy phiên trong worktree về repo chính của nó. Phiên mở ở repo gốc ghi vào
`<mã của …/Claude AI>/memory`; phiên mở ở repo con `medical-ebm-automation/` (kể cả mọi worktree
`medical-ebm-automation/.claude/worktrees/*`) ghi vào `<mã của …/Claude AI/medical-ebm-automation>/memory`.
Bản cũ chỉ đồng bộ bộ nhớ gốc ⇒ sang máy kia, các phiên trong repo y khoa mất trắng bộ nhớ của chúng.
Nay mỗi dự án trong `MEMORY_PROJECTS` có MIRROR RIÊNG:
  • gốc (Claude AI)          ↔ `memory-sync/`   (như cũ — máy kia vẫn kéo từ đây)
  • medical-ebm-automation   ↔ `memory-sync/medical-ebm-automation/`
KHÔNG gộp vào một mirror phẳng: hai bộ nhớ đều có `MEMORY.md` (chỉ mục) — đè nhau là hỏng chỉ mục.
Mirror của repo y khoa nằm trong repo GỐC (`memory-sync/` đã gitignore), KHÔNG trong repo y khoa (repo
công khai). Mirror gốc chỉ đọc tệp ở TẦNG ĐẦU nên không bao giờ thấy thư mục con của repo y khoa — bản
cũ còn chạy ở máy chưa cập nhật cũng vậy.

CÁCH LÀM: mirror hai chiều giữa thư mục memory cục bộ và mirror của từng dự án (trong OneDrive).
An toàn: **file mới hơn thắng theo mtime (+1 giây chống nhiễu), KHÔNG BAO GIỜ XÓA** → không mất dữ liệu
(xấu nhất là thừa file, không thiếu). Chạy trên MỖI máy (sau khi OneDrive xanh):
  • Máy A: đẩy memory mới → mirror OneDrive.
  • Máy B: kéo mirror → memory cục bộ của máy B (đúng đường-dẫn-mã-hóa của B) + đẩy thay đổi của B.

TÌM THƯ MỤC BỘ NHỚ CỤC BỘ (từng dự án, Mac lẫn Windows):
  1) Tên mã hoá ĐÚNG quy tắc Claude Code (`claude_project_slug`). Có thư mục dự án mang tên đó — kể cả
     chưa có `memory/` — thì dùng: đó chính là nơi Claude Code của máy này ghi.
  2) Chưa có: dò thư mục có `memory/` mà tên KẾT THÚC bằng đuôi mã hoá của dự án (gốc `-Claude-AI`,
     repo y khoa `-Claude-AI-medical-ebm-automation`) và KHÔNG mang chữ «worktrees» (worktree tạm:
     `.claude/worktrees`, `~/.ebm-worktrees`, `.harness-worktrees`). Đúng một ứng viên thì dùng; nhiều
     ứng viên thì KHÔNG đoán — bỏ qua dự án đó và báo.
  3) Không ứng viên: tên tính được (máy mới — thư mục được tạo khi kéo về).
  Bản cũ dò «chỉ một ứng viên» rồi «tên chứa claude»: nay thư mục của repo y khoa cũng chứa «Claude-AI»
  nên lối đó có thể đồng bộ bộ nhớ GỐC vào thư mục của repo y khoa — đã bỏ.

CHỐT CHỐNG TRỘN: trước khi ghi, so đường dẫn THẬT (đi theo symlink/junction). Thư mục cục bộ của hai dự
án trùng/lồng nhau, hoặc thư mục cục bộ của dự án này trùng/chứa mirror của dự án kia ⇒ TỪ CHỐI cả hai.

CHỈ MỤC `MEMORY.md` GỘP THEO MỤC, BA PHÍA (29/11/2026 — bác sĩ: «Tiếp tục làm 2 vấn đề còn lại», tức cho
đồng bộ bộ nhớ TỰ CHẠY mỗi phiên). «Mới hơn thắng» cho cả tệp chỉ mục từng làm mất dòng của máy kia (đo 01/10:
hai phía rẽ nhánh, mirror có 5 mục local không có — memory `feedback-sync-memory-gop-chi-muc-truoc`); tự chạy mỗi
phiên thì rủi ro đó thành thường trực. Nay `MEMORY.md` đi đường riêng:
  • một phía chưa đổi so với LẦN ĐỒNG BỘ TRƯỚC CỦA MÁY NÀY (bản gốc lưu ở `~/.claude/ebm-sync-memory-base/`,
    NGOÀI OneDrive, riêng từng máy) ⇒ lấy nguyên tệp của phía kia;
  • cả hai đã đổi ⇒ gộp từng dòng theo khoá = tệp đích trong ngoặc (`gop_chi_muc`): mục chỉ một phía thêm ⇒
    giữ; mục một phía xoá/dời mà phía kia không sửa ⇒ xoá theo (để `chi_muc_bo_nho --nen` không bị hồi sinh);
    một phía sửa ⇒ lấy bản sửa; cả hai sửa ⇒ bản chỉ mục mới hơn thắng.
  • CHƯA có bản gốc (lần đầu trên một máy) ⇒ giữ NGUYÊN bản mới hơn, không xoá dòng nào; từ bản cũ chỉ thêm DÒNG
    CHỈ MỤC mà tệp đích chưa được bất kỳ tệp nào khác của phía mới trỏ tới (chỉ mục lưu trữ tầng 2, mục «Dòng chỉ
    mục cũ» cuối tệp chủ đề) và KHÔNG thêm dòng chữ cũ. Đo 29/11 trên dữ liệu thật: chỉ mục Windows dừng ở 02/10
    (`sync/memory/MEMORY.md`, 96 dòng) — hợp ngây thơ với mirror 149 dòng sẽ hồi sinh 40 mục đã dời + 5 dòng chữ
    cũ (194/200 dòng); cả 40 mục đều đã nằm ở chỉ mục lưu trữ ⇒ luật này thêm 0, không mục nào thành mồ côi.
Bản gốc phải riêng từng máy: dùng chung một bản gốc trên OneDrive thì mục máy kia vừa thêm bị đọc thành «máy
này đã xoá».

Dùng:
  python3 tools/sync_memory.py            # đồng bộ 2 chiều
  python3 tools/sync_memory.py --dry-run  # in từng cặp (cục bộ ↔ mirror) và việc sẽ làm, KHÔNG ghi
  … --im-khi-on                           # cho hook/tu_sua_chua: im khi không có gì; cùng --dry-run ⇒ mã 1 khi CÓ việc

Mã thoát: 0 xong (kể cả dự án bỏ qua vì thiếu nguyên liệu) · 1 cần bác sĩ xem (ứng viên mơ hồ, lỗi chép
tệp; hoặc `--dry-run --im-khi-on` thấy có việc) · 2 TỪ CHỐI vì hai dự án chung/lồng thư mục (đồng bộ sẽ trộn bộ nhớ).
Giới hạn: chỉ đồng bộ tệp .md/.json ở TẦNG ĐẦU (như bản cũ); không đọc `CLAUDE_CONFIG_DIR` hay cài đặt
`autoMemoryDirectory` của Claude Code (máy bác sĩ không đặt).
"""

from __future__ import annotations

import argparse
import contextlib
import io
import os
import re
import shutil
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

# Console Windows mặc định dùng cp1252 → in "═"/tiếng Việt có dấu là crash ngay khi bấm
# đúp "Đồng bộ Bộ nhớ.command" (đã gặp thật, cùng lỗi với sync_safety_check.py). Ép UTF-8
# để chạy được trên mọi máy không cần đặt sẵn PYTHONUTF8=1.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parents[1]          # thư mục "Claude AI" (repo gốc)
MIRROR = PROJECT_ROOT / "memory-sync"                        # bản mirror trong OneDrive (gitignored)
PROJECTS = Path.home() / ".claude" / "projects"
CHI_MUC = "MEMORY.md"
TEN_THU_MUC_GOC = "ebm-sync-memory-base"                     # cạnh `projects/`, riêng từng máy, ngoài OneDrive
_DONG_MUC = re.compile(r"^- \[[^\]]*\]\(([^)\s]+\.md)\)")    # dòng chỉ mục; khoá = tệp đích

# Quy tắc đặt tên thư mục dự án của Claude Code — đọc trực tiếp trong mã Claude Code 2.1.284 (01/10/2026):
#   k(e)  = e.replace(/[^a-zA-Z0-9]/g, "-")      thay TỪNG mã UTF-16 (ký tự ngoài BMP ⇒ hai dấu '-')
#   PR(e) = k(e) nếu dài ≤ 200; ngược lại k(e).slice(0, 200) + "-" + Math.abs(UJ(e)).toString(36)
#   UJ(e) = h*31 + mã UTF-16, tràn số nguyên 32 bit có dấu (kiểu String.hashCode của Java)
# Đường dẫn dự án được chuẩn hoá NFC trước. Bản cũ chỉ thay [ /\\:] nên lệch với mọi đường dẫn có
# '.', '(', ')' hay chữ có dấu (vd OneDrive từng gắn ở «OneDrive-Personal(2)» ⇒ «…-Personal-2--…»).
_SLUG_MAX = 200
_BASE36 = "0123456789abcdefghijklmnopqrstuvwxyz"
# Mọi kiểu worktree tạm đều mang chữ này trong tên mã hoá: «.claude/worktrees» ⇒ «-claude-worktrees-»,
# «~/.ebm-worktrees» ⇒ «-ebm-worktrees-», «.harness-worktrees» ⇒ «-harness-worktrees-».
_WORKTREE_MARK = "worktrees"


def _utf16_units(text: str) -> list[int]:
    """Các mã UTF-16 của chuỗi — đúng đơn vị JavaScript làm việc (`charCodeAt`, regex không cờ u)."""
    raw = text.encode("utf-16-le", "surrogatepass")
    return [int.from_bytes(raw[i:i + 2], "little") for i in range(0, len(raw), 2)]


def _sanitize(units: list[int]) -> str:
    """Thay mọi mã UTF-16 ngoài [a-zA-Z0-9] bằng '-' (hàm `k` của Claude Code)."""
    return "".join(chr(u) if (0x30 <= u <= 0x39 or 0x41 <= u <= 0x5A or 0x61 <= u <= 0x7A) else "-"
                   for u in units)


def _java_string_hash(units: list[int]) -> int:
    """Hàm băm `UJ` của Claude Code: h = h*31 + mã UTF-16, giữ trong số nguyên 32 bit có dấu."""
    h = 0
    for unit in units:
        h = (h * 31 + unit) & 0xFFFF_FFFF
    return h - 0x1_0000_0000 if h & 0x8000_0000 else h


def _base36(n: int) -> str:
    """`Number.prototype.toString(36)` cho số nguyên không âm."""
    digits = ""
    while True:
        n, r = divmod(n, 36)
        digits = _BASE36[r] + digits
        if n == 0:
            return digits


def claude_project_slug(path: str | os.PathLike[str]) -> str:
    """Tên thư mục Claude Code đặt trong `~/.claude/projects/` cho một thư mục dự án (quy tắc ở đầu tệp)."""
    units = _utf16_units(unicodedata.normalize("NFC", os.fspath(path)))
    slug = _sanitize(units)
    if len(slug) <= _SLUG_MAX:
        return slug
    return f"{slug[:_SLUG_MAX]}-{_base36(abs(_java_string_hash(units)))}"


@dataclass(frozen=True)
class MemoryProject:
    """Một dự án có bộ nhớ Claude Code riêng, đồng bộ với một mirror RIÊNG trong OneDrive."""

    name: str          # tên in cho bác sĩ
    directory: Path    # thư mục mở phiên Claude Code trên MÁY NÀY
    mirror: Path       # mirror phẳng của riêng dự án này


MEMORY_PROJECTS: tuple[MemoryProject, ...] = (
    MemoryProject("gốc (Claude AI)", PROJECT_ROOT, MIRROR),
    MemoryProject("medical-ebm-automation", PROJECT_ROOT / "medical-ebm-automation",
                  MIRROR / "medical-ebm-automation"),
)


@dataclass(frozen=True)
class LocalMemory:
    """Kết quả dò thư mục bộ nhớ cục bộ của một dự án. `path is None` = mơ hồ, không dám chọn."""

    path: Path | None
    how: str
    candidates: tuple[Path, ...] = ()


def _slug_tail(project: MemoryProject, root: Path) -> str:
    """Đuôi tên mã hoá dùng khi dò dự phòng: tên thư mục gốc + đường dẫn tương đối của dự án.

    Gốc → «-Claude-AI»; repo y khoa → «-Claude-AI-medical-ebm-automation». Đuôi gồm cả tên thư mục gốc
    để không bắt nhầm một bản sao/worktree khác chỉ trùng tên repo con (vd worktree của repo gốc mở
    phiên ở thư mục con medical-ebm-automation: «…--claude-worktrees-<tên>-medical-ebm-automation»).
    """
    rel = Path(root.name) / project.directory.relative_to(root)
    return "-" + _sanitize(_utf16_units(unicodedata.normalize("NFC", rel.as_posix())))


def find_local_memory(project: MemoryProject, projects_dir: Path | None = None,
                      root: Path | None = None) -> LocalMemory:
    """Tìm thư mục memory cục bộ của MÁY NÀY cho một dự án (thứ tự dò ở đầu tệp)."""
    projects_dir = PROJECTS if projects_dir is None else projects_dir
    root = PROJECT_ROOT if root is None else root
    computed = projects_dir / claude_project_slug(project.directory)
    if computed.is_dir():
        how = "đúng tên Claude Code tính được"
        if not (computed / "memory").is_dir():
            how += " — chưa có memory/, sẽ tạo khi kéo về"
        return LocalMemory(computed / "memory", how)
    tail = _slug_tail(project, root).lower()
    candidates = []
    if projects_dir.is_dir():
        for d in sorted(projects_dir.iterdir()):
            name = d.name.lower()          # Mac/Windows không phân biệt hoa thường tên thư mục
            if name.endswith(tail) and _WORKTREE_MARK not in name and (d / "memory").is_dir():
                candidates.append(d / "memory")
    if len(candidates) == 1:
        return LocalMemory(candidates[0], f"dò theo đuôi tên «{tail}» (chưa có thư mục mang tên tính được)")
    if candidates:
        return LocalMemory(None, f"{len(candidates)} thư mục cùng khớp đuôi tên «{tail}» — không đoán",
                           tuple(candidates))
    return LocalMemory(computed / "memory", "máy mới — tạo đúng tên Claude Code tính được khi kéo về")


def _real(path: Path) -> str:
    """Đường dẫn THẬT để so sánh (đi theo symlink/junction; Windows không phân biệt hoa thường)."""
    return os.path.normcase(os.path.realpath(path))


def _same_or_inside(outer: str, inner: str) -> bool:
    """`inner` trùng `outer` hoặc nằm trong `outer` (đường dẫn đã qua `_real`)."""
    return inner == outer or inner.startswith(outer.rstrip(os.sep) + os.sep)


def find_crossings(pairs: list[tuple[str, Path, Path]]) -> tuple[set[str], list[str]]:
    """Dự án nào chồng thư mục lên dự án khác ⇒ đồng bộ sẽ trộn hai bộ nhớ.

    `pairs` = [(tên, thư mục cục bộ, mirror)]. Trả (tên các dự án phải từ chối, lời giải thích).
    Mirror gốc CHỨA mirror repo y khoa là thiết kế (mirror chỉ đọc tầng đầu) nên chỉ cấm mirror TRÙNG nhau.
    Thư mục cục bộ trùng mirror của CHÍNH dự án đó (liên kết) không phải trộn — `sync_all` bỏ qua cặp ấy.
    """
    blocked: set[str] = set()
    messages: list[str] = []
    real = [(name, _real(local), _real(mirror)) for name, local, mirror in pairs]
    for i, (name_a, local_a, mirror_a) in enumerate(real):
        for j, (name_b, local_b, mirror_b) in enumerate(real):
            if i == j:
                continue
            reasons = []
            if _same_or_inside(local_a, local_b):
                reasons.append("thư mục cục bộ trùng hoặc chứa thư mục cục bộ của")
            if _same_or_inside(local_a, mirror_b):
                reasons.append("thư mục cục bộ trùng hoặc chứa mirror của")
            if i < j and mirror_a == mirror_b:
                reasons.append("mirror trùng mirror của")
            for reason in reasons:
                blocked.update((name_a, name_b))
                messages.append(f"«{name_a}»: {reason} «{name_b}»")
    return blocked, messages


def _files(d: Path) -> dict:
    """Map {tên_file: Path} cho các file .md/.json ở TẦNG ĐẦU của d (memory là phẳng)."""
    if not d.exists():
        return {}
    return {f.name: f for f in d.iterdir()
            if f.is_file() and f.suffix in (".md", ".json") and not f.name.startswith(".")}


def _copy(src: Path, dst: Path, dry: bool) -> None:
    if dry:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)                                    # copy2 giữ mtime → so sánh đúng


# ── Chỉ mục MEMORY.md: gộp theo mục, ba phía ──────────────────────────────────────────────────────────────────
def _cac_muc(van_ban: str) -> list[tuple[str | None, str]]:
    """Tách chỉ mục thành [(khoá, dòng)] (thuần). Dòng chỉ mục ⇒ khoá «f:<tệp đích>»; dòng chữ khác ⇒ «t:<chữ>»;
    dòng trống ⇒ khoá None. Khoá lặp (hai dòng cùng trỏ một tệp) được đánh số «#2», «#3»… để không nuốt nhau."""
    ra: list[tuple[str | None, str]] = []
    dem: dict[str, int] = {}
    for dong in van_ban.splitlines():
        if not dong.strip():
            ra.append((None, dong))
            continue
        m = _DONG_MUC.match(dong)
        khoa = f"f:{m.group(1)}" if m else f"t:{dong.strip()}"
        dem[khoa] = dem.get(khoa, 0) + 1
        ra.append((khoa if dem[khoa] == 1 else f"{khoa}#{dem[khoa]}", dong))
    return ra


def gop_chi_muc(moi: str, cu: str, goc: str | None, da_tro: frozenset[str] = frozenset()) -> str:
    """Gộp hai bản chỉ mục theo từng mục (thuần — luật ở docstring đầu tệp).

    `moi` = bản chỉ mục mới hơn (làm khung, giữ thứ tự và dòng trống của nó); `cu` = bản phía kia; `goc` = bản
    lúc máy này đồng bộ lần trước (None = chưa có ⇒ không bao giờ xoá; từ `cu` chỉ thêm dòng chỉ mục có tệp đích
    KHÔNG nằm trong `da_tro` — tập tệp đã được tệp khác của phía mới trỏ tới). Mục chỉ có ở `cu` được chèn ngay
    sau mục đứng trước nó trong `cu`."""
    a, b = _cac_muc(moi), _cac_muc(cu)
    o = {k: d for k, d in _cac_muc(goc)} if goc is not None else {}
    b_map = {k: d for k, d in b if k}

    def khong_sua(khoa: str, dong: str) -> bool:      # dòng này y nguyên bản gốc ⇒ phía mang nó KHÔNG đổi mục này
        return khoa in o and o[khoa] == dong

    ra: list[tuple[str | None, str]] = []
    for khoa, dong in a:
        if khoa is None:
            ra.append((None, dong))
        elif khoa in b_map:
            dong_b = b_map[khoa]
            ra.append((khoa, dong_b if dong_b != dong and khong_sua(khoa, dong) else dong))
        elif not khong_sua(khoa, dong):             # phía kia không có: giữ nếu phía này thêm/sửa
            ra.append((khoa, dong))                  # (y nguyên gốc ⇒ phía kia đã xoá/dời ⇒ bỏ theo)
    co_mat = {k for k, _ in ra if k}
    truoc: str | None = None
    for khoa, dong in b:
        if khoa is None:
            continue
        if khoa not in co_mat:
            if khong_sua(khoa, dong):                # phía mới đã xoá/dời, phía này không sửa ⇒ không hồi sinh
                continue
            if goc is None and (khoa.startswith("t:") or khoa[2:].split("#")[0] in da_tro):
                continue                             # lần đầu: không thêm chữ cũ / mục đã dời sang tệp khác
            vi_tri = 0
            if truoc is not None:
                vi_tri = max(i for i, (k, _) in enumerate(ra) if k == truoc) + 1
            ra.insert(vi_tri, (khoa, dong))
            co_mat.add(khoa)
        truoc = khoa
    van_ban = "\n".join(d for _, d in ra)
    return van_ban + ("\n" if moi.endswith("\n") or not moi else "")


def _doc(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def tep_da_duoc_tro(thu_muc: Path) -> frozenset[str]:
    """Tệp đích được một DÒNG CHỈ MỤC trong tệp .md khác `MEMORY.md` của thư mục trỏ tới (chỉ mục lưu trữ, mục
    «Dòng chỉ mục cũ» cuối tệp chủ đề). Chỉ dùng khi chưa có bản gốc — tệp không đọc được thì bỏ qua."""
    ra: set[str] = set()
    for p in _files(thu_muc).values():
        if p.name == CHI_MUC or p.suffix != ".md":
            continue
        try:
            dong_cac = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for dong in dong_cac:
            m = _DONG_MUC.match(dong.strip())
            if m:
                ra.add(m.group(1))
    return frozenset(ra)


def _ghi(p: Path, van_ban: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(van_ban, encoding="utf-8", newline="\n")


def _dong_bo_chi_muc(lp: Path | None, mp: Path | None, local: Path, mirror: Path, base: Path | None,
                     dry: bool) -> tuple[str, str] | None:
    """Đồng bộ RIÊNG `MEMORY.md` của một cặp. Trả (hành động, lý do) hoặc None khi không có gì đổi.

    Hành động ∈ «đẩy» · «kéo» · «gộp». Ghi bản gốc mới (riêng máy) sau mỗi lần ra kết quả, kể cả khi không đổi gì,
    để lần sau phân biệt được «phía nào đã đổi». Đọc lại tệp cục bộ ngay trước khi ghi: phiên khác vừa sửa ⇒ bỏ
    lượt này (lượt sau gộp tiếp), không đè."""
    lt = _doc(lp) if lp else None
    mt = _doc(mp) if mp else None
    gt = _doc(base) if base is not None and base.is_file() else None
    if lt is None and mt is None:
        return None
    if lt is None or mt is None:                       # một phía chưa có ⇒ chép nguyên như mọi tệp khác
        hanh_dong, ket_qua = ("đẩy", lt) if lt is not None else ("kéo", mt)
        ly_do = "chỉ có ở cục bộ" if lt is not None else "chỉ có ở mirror"
    elif lt == mt:
        hanh_dong, ket_qua, ly_do = None, lt, ""
    elif gt is not None and lt == gt:
        hanh_dong, ket_qua, ly_do = "kéo", mt, "chỉ mirror đổi từ lần đồng bộ trước"
    elif gt is not None and mt == gt:
        hanh_dong, ket_qua, ly_do = "đẩy", lt, "chỉ cục bộ đổi từ lần đồng bộ trước"
    else:
        moi_la_cuc_bo = lp.stat().st_mtime >= mp.stat().st_mtime
        moi, cu = (lt, mt) if moi_la_cuc_bo else (mt, lt)
        da_tro = tep_da_duoc_tro(local if moi_la_cuc_bo else mirror) if gt is None else frozenset()
        ket_qua = gop_chi_muc(moi, cu, gt, da_tro)
        if ket_qua == lt:
            hanh_dong = "đẩy"                          # bản gộp = nguyên bản cục bộ ⇒ chỉ cần đẩy
        elif ket_qua == mt:
            hanh_dong = "kéo"
        else:
            hanh_dong = "gộp"
        ly_do = ("cả hai phía đã đổi — gộp theo mục" if gt is not None
                 else "chưa có bản gốc — giữ bản mới hơn, chỉ thêm mục chưa có nơi nào trỏ tới")
    if dry:
        return (hanh_dong, ly_do) if hanh_dong else None
    if lp is not None and _doc(lp) != lt:              # phiên khác vừa sửa chỉ mục ⇒ để lượt sau
        raise OSError("chỉ mục cục bộ vừa bị phiên khác sửa — để lượt sau gộp tiếp, không đè")
    if hanh_dong == "kéo":
        _copy(mp, local / CHI_MUC, dry=False)
    elif hanh_dong == "đẩy":
        _copy(lp, mirror / CHI_MUC, dry=False)
    elif hanh_dong == "gộp":
        _ghi(local / CHI_MUC, ket_qua)
        shutil.copy2(local / CHI_MUC, mirror / CHI_MUC)        # hai phía cùng nội dung, cùng mtime
    if base is not None:
        _ghi(base, ket_qua)
    return (hanh_dong, ly_do) if hanh_dong else None


def sync_pair(local: Path, mirror: Path, dry: bool, base: Path | None = None) -> tuple[int, int, int, int]:
    """Đồng bộ hai chiều MỘT cặp (cục bộ ↔ mirror), in từng việc. Trả (đẩy, kéo, không đổi, lỗi).

    `base` = tệp bản gốc chỉ mục RIÊNG máy này (None ⇒ chỉ mục khác nhau thì hợp theo mục, không xoá dòng nào).
    Chỉ mục được gộp hai phía tính là một lần đẩy + một lần kéo."""
    lf, mf = _files(local), _files(mirror)
    pushed = pulled = same = errors = 0
    will = "sẽ " if dry else ""
    if CHI_MUC in lf or CHI_MUC in mf:
        try:
            kq = _dong_bo_chi_muc(lf.get(CHI_MUC), mf.get(CHI_MUC), local, mirror, base, dry)
        except (OSError, UnicodeDecodeError) as exc:
            errors += 1
            print(f"    ✗ {CHI_MUC}: không đồng bộ được ({type(exc).__name__}: {exc})")
        else:
            if kq is None:
                same += 1
            else:
                hanh_dong, ly_do = kq
                if hanh_dong in ("đẩy", "gộp"):
                    pushed += 1
                if hanh_dong in ("kéo", "gộp"):
                    pulled += 1
                nhan = {"đẩy": "→ {}đẩy lên mirror ", "kéo": "← {}kéo về cục bộ  ",
                        "gộp": "⇄ {}gộp chỉ mục    "}[hanh_dong].format(will)
                print(f"    {nhan}: {CHI_MUC}  ({ly_do})")
    for name in sorted((set(lf) | set(mf)) - {CHI_MUC}):
        lp, mp = lf.get(name), mf.get(name)
        try:
            if lp and not mp:                                # chỉ có ở local → đẩy lên mirror
                src, dst, why = lp, mirror / name, "chỉ có ở cục bộ"
            elif mp and not lp:                              # chỉ có ở mirror → kéo về local
                src, dst, why = mp, local / name, "chỉ có ở mirror"
            else:                                            # cả hai → file mới hơn thắng
                lm, mm = lp.stat().st_mtime, mp.stat().st_mtime
                if lm > mm + 1:                              # +1s: chống nhiễu mtime
                    src, dst, why = lp, mirror / name, "cục bộ mới hơn"
                elif mm > lm + 1:
                    src, dst, why = mp, local / name, "mirror mới hơn"
                else:
                    same += 1
                    continue
            _copy(src, dst, dry)
        except OSError as exc:
            errors += 1
            print(f"    ✗ {name}: không đồng bộ được ({type(exc).__name__}: {exc})")
            continue
        if src is lp:
            pushed += 1
            print(f"    → {will}đẩy lên mirror : {name}  ({why})")
        else:
            pulled += 1
            print(f"    ← {will}kéo về cục bộ  : {name}  ({why})")
    return pushed, pulled, same, errors


def tep_goc_chi_muc(local: Path, projects_dir: Path) -> Path:
    """Bản gốc chỉ mục của MỘT dự án trên MÁY NÀY: `<projects_dir>/../ebm-sync-memory-base/<tên thư mục dự án>.md`.

    Ngoài OneDrive và riêng máy — xem docstring đầu tệp vì sao không được dùng chung."""
    return projects_dir.parent / TEN_THU_MUC_GOC / f"{local.parent.name}.md"


def sync_all(projects: tuple[MemoryProject, ...] | None = None, projects_dir: Path | None = None,
             root: Path | None = None, dry: bool = False, thong_ke: dict | None = None) -> int:
    """Đồng bộ mọi dự án — mỗi dự án đúng MỘT cặp (cục bộ ↔ mirror riêng). Trả mã thoát (xem đầu tệp).

    `thong_ke` (nếu truyền) được cộng dồn số tệp «day» (đẩy) · «keo» (kéo) · «loi» — cho chế độ `--im-khi-on`."""
    projects = MEMORY_PROJECTS if projects is None else projects
    projects_dir = PROJECTS if projects_dir is None else projects_dir
    thong_ke = {} if thong_ke is None else thong_ke
    for k in ("day", "keo", "loi"):
        thong_ke.setdefault(k, 0)
    code = 0
    found: dict[str, LocalMemory] = {}
    for project in projects:
        if project.directory.is_dir():
            found[project.name] = find_local_memory(project, projects_dir, root)
    blocked, messages = find_crossings([(p.name, found[p.name].path, p.mirror) for p in projects
                                        if p.name in found and found[p.name].path is not None])
    if dry:
        print("  [DRY-RUN] chỉ xem — KHÔNG ghi gì.")
    for project in projects:
        print(f"\n── {project.name} " + "─" * max(0, 56 - len(project.name)))
        print(f"  Dự án  : {project.directory}")
        if project.name not in found:
            print("  ⚪ Bỏ qua: máy này không có thư mục dự án — không có gì để đồng bộ.")
            continue
        local = found[project.name]
        if local.path is None:
            code = max(code, 1)
            print(f"  🟡 Cục bộ: {local.how}:")
            for c in local.candidates:
                print(f"       • {c}")
            print(f"     Mở một phiên Claude Code tại «{project.directory}» trên máy này (Claude Code tạo đúng "
                  "thư mục mang tên tính được) rồi chạy lại.")
            continue
        print(f"  Cục bộ : {local.path}")
        print(f"           ({local.how})")
        print(f"  Mirror : {project.mirror}")
        if project.name in blocked:
            code = max(code, 2)
            print("  ⛔ TỪ CHỐI — đồng bộ sẽ trộn bộ nhớ của hai dự án:")
            for m in messages:
                if f"«{project.name}»" in m:
                    print(f"       • {m}")
            continue
        if _real(local.path) == _real(project.mirror):
            print("  ⚪ Cục bộ và mirror là MỘT thư mục (liên kết) — không cần đồng bộ.")
            continue
        if not local.path.exists() and not project.mirror.exists():
            print("  ⚪ Cả hai phía chưa có bộ nhớ — không có gì để đồng bộ.")
            continue
        pushed, pulled, same, errors = sync_pair(local.path, project.mirror, dry,
                                                 base=tep_goc_chi_muc(local.path, projects_dir))
        thong_ke["day"] += pushed
        thong_ke["keo"] += pulled
        thong_ke["loi"] += errors
        tag = "[DRY-RUN] " if dry else ""
        print(f"  {tag}→ đẩy lên mirror: {pushed} · ← kéo về cục bộ: {pulled} · không đổi: {same}"
              + (f" · ✗ lỗi: {errors}" if errors else ""))
        if errors:
            code = max(code, 1)
    print()
    if code == 0:
        print("  ✅ Xong. (KHÔNG xóa file nào — file mới hơn thắng)"
              + ("  Chưa ghi gì — chạy lại không có --dry-run để đồng bộ." if dry else ""))
        print("  ℹ Đợi OneDrive xanh rồi chạy lệnh này trên máy kia để kéo về.")
    elif code == 1:
        print("  🟡 Có dự án cần bác sĩ xem (dòng 🟡/✗ ở trên). KHÔNG xóa file nào.")
    else:
        print("  ⛔ Có dự án bị TỪ CHỐI vì chồng thư mục — sửa liên kết/thư mục rồi chạy lại. KHÔNG xóa file nào.")
    return code


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đồng bộ bộ nhớ Claude qua OneDrive — mỗi dự án một mirror riêng")
    ap.add_argument("--dry-run", action="store_true",
                    help="In từng cặp (cục bộ ↔ mirror) và việc sẽ làm, không ghi")
    ap.add_argument("--im-khi-on", action="store_true",
                    help="im khi không có gì; cùng --dry-run thì trả mã 1 khi CÓ việc (lệnh kiểm của tu_sua_chua)")
    args = ap.parse_args(argv)
    if str(os.environ.get("CLAUDE_CODE_REMOTE", "")).lower() == "true":
        if not args.im_khi_on:
            print("⚪ Phiên Cloud — container không có bộ nhớ của máy, không có gì để đồng bộ.")
        return 0
    if not args.im_khi_on:
        print("═" * 60)
        print("  ĐỒNG BỘ BỘ NHỚ CLAUDE ↔ OneDrive (an toàn, không xóa)")
        print("═" * 60)
        return sync_all(dry=args.dry_run)
    tk: dict = {}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = sync_all(dry=args.dry_run, thong_ke=tk)
    if code != 0:
        print(buf.getvalue(), end="")
        return code
    if args.dry_run:
        return 1 if (tk["day"] or tk["keo"]) else 0
    if tk["keo"]:
        print(f"🧠 Bộ nhớ: đã kéo {tk['keo']} tệp từ OneDrive (máy kia) · đẩy {tk['day']} tệp — "
              "chi tiết: python3 tools/sync_memory.py --dry-run")
    return 0


if __name__ == "__main__":
    sys.exit(main())
