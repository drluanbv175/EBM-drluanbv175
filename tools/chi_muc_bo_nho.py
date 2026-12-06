#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CHỈ MỤC BỘ NHỚ HAI TẦNG — giữ MEMORY.md gọn mà không mất gì, và nêu việc dở giữa các phiên.

VÌ SAO CÓ (29/11/2026). Bác sĩ: «Làm tất cả vấn đề đảm bảo sử dụng token hiệu quả, đảm bảo hệ thống hoạt động tốt
nhất và không bị quên giữa các phiên». MEMORY.md được nạp vào ngữ cảnh MỌI lượt của MỌI phiên, và Claude Code chỉ đọc
khoảng 200 dòng đầu — dòng thứ 201 trở đi coi như không tồn tại. Đo 29/11: 14.248 ký tự, 308 tệp bộ nhớ. Lần nén tay
20/11 (187 dòng, sát trần) cho thấy chỉ mục sẽ lại phình nếu không có công cụ.

HAI TẦNG:
  • Tầng 1 — MEMORY.md: mục dự án CÒN DỞ, lời dặn đứng («đừng / cấm / giữ / KHÔNG cài»), feedback, tham chiếu.
  • Tầng 2 — `chi-muc-luu-tru-du-an-2026.md`: dòng chỉ mục NGUYÊN VĂN của mục dự án ĐÃ ĐÓNG. Tệp chủ đề không bị đụng;
    phiên sau đụng chủ đề nào thì grep tầng 2 rồi đọc tệp chủ đề đó.

LUẬT PHÂN LOẠI (chỉ xét phần mô tả sau dấu «—» của dòng trong mục «## Dự án», không xét tiêu đề):
  • GIỮ (lời dặn đứng): có «đừng», «cấm», «giữ», «KHÔNG cài». Không bao giờ tự dời.
  • DỞ: có «chờ», «treo», «nợ», «hạn», «còn», «chưa», «ký lại», «tách phiên». Hiện ở hòm việc, không dời.
  • ĐÓNG: có «ĐÃ GỘP», «ĐÓNG», «XONG», «đã áp», «ĐÃ LOẠI» và KHÔNG có dấu DỞ/GIỮ. Đủ tuổi (ngày trong tên tệp
    cách hôm nay ≥ `--tuoi` ngày) thì `--nen` dời sang tầng 2. Không chỉ định `--tuoi` ⇒ TỰ CO: 14 ngày khi chỉ mục
    trong ngân sách, 7 ngày khi đã chạm ngưỡng cảnh báo (vá 30/11/2026 — đo thật: 13.494/13.000 ký tự 🟡 mà «0 mục đóng
    ≥ 14 ngày», tức máy tự sửa đứng nhìn chỉ mục phình vì mỗi phiên thêm dòng nhanh hơn mục đủ 14 ngày).
  • còn lại: KHÔNG RÕ — không tự dời; `--doi <tệp.md>` dời có chủ ý từng dòng (agent đã đọc tệp chủ đề).

TỆP MỒ CÔI (vá 29/11/2026 — đo thật: 111/309 tệp không có dòng ở chỉ mục nào ⇒ phiên sau KHÔNG BAO GIỜ thấy chúng):
  • dự án / tham chiếu mồ côi: `--nen` GOM vào tầng 2 một dòng dựng từ frontmatter (name + description) — chỉ nối
    thêm, không đụng tệp chủ đề; `--kiem-nen` mã 1 khi còn ⇒ `tu_sua_chua.py` tự gom mỗi phiên.
  • LUẬT LÀM VIỆC mồ côi (feedback/user): KHÔNG tự gom — luật cũ có thể đã bị thay; báo 🟠 ở đo + hòm việc để agent
    ĐỌC rồi đưa dòng lên MEMORY.md (còn hiệu lực) hoặc ghi rõ đã thay.

LỆNH (chạy khô mặc định; ghi luôn sao lưu `MEMORY.md.bak-<giờ>` trước; viết LF):
    python3 tools/chi_muc_bo_nho.py                 # đo: dòng/ký tự so trần, mục đóng đủ tuổi, việc dở, tệp mồ côi
    python3 tools/chi_muc_bo_nho.py --nen [--ap-dung]
    python3 tools/chi_muc_bo_nho.py --doi project-x-2026-10-01.md [...] [--ap-dung]
    python3 tools/chi_muc_bo_nho.py --viec-do [--json]
    --thu-muc <memory/>   (mặc định: biến EBM_MEMORY_DIR, rồi thư mục bộ nhớ của CÂY CHÍNH repo gốc)

PR ĐÃ KHÉP MÀ DÒNG VẪN GHI «CHỜ» (vá 06/12/2026 — đo thật: 16/19 tham chiếu PR «chờ CI/chờ gộp» trong việc dở thực ra ĐÃ
GỘP; phiên ghi «chờ CI rồi gộp», PR gộp sau đó — ở phiên khác hoặc bởi GitHub tự gộp — nên không ai sửa dòng ⇒ phiên sau
đọc việc treo giả, đo lại từ đầu). Đọc ẢNH CHỤP PR đang mở `state/pr-mo-anh-chup.json` do giác quan PR của
`tu_de_xuat_viec.py` ghi ở nền (lời gọi `gh` thật) — công cụ này VẪN không gọi mạng. Mỗi tham chiếu `#NNN` trong ngữ cảnh
«chờ / lúc ghi / bật tự gộp / chưa gộp» (bỏ những cái kèm «ĐÃ GỘP») có tiền tố «gốc» / «yk|y khoa» thì xét đúng repo đó,
không tiền tố thì xét cả hai; KHÔNG còn mở ở repo nào ⇒ «đã khép» (gộp hoặc đóng). Dòng mà MỌI tham chiếu chờ đều đã khép
được gắn cờ ⟳ ở `--viec-do` và đếm ở dòng 🧠 của hòm việc — KHÔNG tự sửa nội dung dòng (việc khác trên dòng có thể vẫn
dở; người/agent đọc tệp chủ đề rồi cập nhật). Ảnh chụp vắng, cũ hơn 24 giờ, hoặc thiếu (danh sách chạm trần 50 PR) ⇒ ⚪
không kết luận — không bao giờ coi PR là đã khép khi chưa đo.

Mã thoát: 0 = trong ngân sách · 1 = vượt ngưỡng cảnh báo / có mục cần dời · 2 = không tìm thấy bộ nhớ (⚪, không phải ổn).
Không gọi mạng; chạy Mac lẫn Windows.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parent.parent
TEN_CHI_MUC = "MEMORY.md"
TEN_LUU_TRU = "chi-muc-luu-tru-du-an-2026.md"
TRAN_DONG = 200            # Claude Code chỉ đọc chừng ấy dòng đầu của MEMORY.md
CANH_DONG = 170
TRAN_KY_TU = 16000
CANH_KY_TU = 13000
TUOI_MAC_DINH = 14
TUOI_KHI_DAY = 7           # chạm ngưỡng cảnh báo ⇒ mục ĐÃ ĐÓNG được dời sớm hơn (luật DỞ/GIỮ không đổi)

_DONG_MUC = re.compile(r"^- \[(?P<tieu>[^\]]+)\]\((?P<tep>[^)]+\.md)\)(?:\s*[—-]\s*(?P<mo>.*))?$")
_NGAY_TEP = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_GIU = re.compile(r"đừng|cấm|\bgiữ\b|KHÔNG cài", re.IGNORECASE)
_DO = re.compile(r"chờ|treo|\bnợ\b|\bhạn\b|\bcòn\b|chưa|ký lại|tách phiên", re.IGNORECASE)
_DONG = re.compile(r"ĐÃ GỘP|đã gộp|\bĐÓNG\b|\bXONG\b|đã áp|ĐÃ ÁP|ĐÃ LOẠI")
_LOAI_LUAT = ("feedback", "user")
ANH_CHUP_PR = REPO / "state" / "pr-mo-anh-chup.json"
TUOI_ANH_CHUP_GIO = 24
_PR = re.compile(r"(?:(?P<repo>gốc|yk|y khoa)\s*(?:PR\s*)?)?#(?P<so>\d{2,5})\b")
_NGU_CANH_CHO = re.compile(r"chờ|lúc ghi|bật tự gộp|chưa gộp", re.IGNORECASE)
_KEM_DA_GOP = re.compile(r"^[^.;—]{0,30}?(?:ĐÃ GỘP|đã gộp)")
_FM_TRUONG = re.compile(r"^\s*(name|description|type):\s*(.*?)\s*$")


def dau_tep(p: Path) -> dict:
    """name/description/type từ frontmatter (thuần, chịu được hai khuôn cũ–mới); thiếu ⇒ suy từ tên tệp."""
    kq: dict[str, str] = {}
    try:
        vb = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        vb = ""
    if vb.startswith("---"):
        for dong in vb.split("\n")[1:40]:
            if dong.strip() == "---":
                break
            m = _FM_TRUONG.match(dong)
            if m and m[1] not in kq:
                kq[m[1]] = m[2].strip().strip('"').strip("'")
    loai = kq.get("type") or re.split(r"[-_]", p.stem, maxsplit=1)[0]
    return {"name": kq.get("name") or p.stem, "description": kq.get("description", ""), "type": loai.lower()}


def dong_tu_tep(p: Path, tran: int = 160) -> str:
    """Một dòng chỉ mục `- [name](tệp) — mô tả` dựng từ frontmatter; mô tả một dòng, cắt ở ranh giới từ."""
    d = dau_tep(p)
    mo = re.sub(r"\s+", " ", d["description"]).strip()
    if len(mo) > tran:
        mo = mo[:tran].rsplit(" ", 1)[0] + " …"
    ten = d["name"].replace("[", "(").replace("]", ")")
    return f"- [{ten}]({p.name})" + (f" — {mo}" if mo else "")


def tim_thu_muc(chi_dinh: str | None = None) -> Path | None:
    """Thư mục memory/ của repo gốc trên máy này. Không chắc ⇒ None (⚪), không đoán."""
    for ung in (chi_dinh, os.environ.get("EBM_MEMORY_DIR")):
        if ung:
            p = Path(ung).expanduser()
            return p if (p / TEN_CHI_MUC).is_file() else None
    # Import NGOÀI try (vá 29/11/2026): bản đầu import một tên KHÔNG tồn tại (`goc_repo_chinh`) trong
    # `try/except Exception` ⇒ lỗi bị nuốt, máy thật luôn ⚪ «không tìm thấy bộ nhớ» — chốt chống quên câm
    # đúng nơi cần nó. Tên sai phải VỠ TO; chỉ lỗi lúc chạy (git/hệ tệp) mới quy về ⚪.
    sys.path.insert(0, str(REPO / "tools"))
    from dong_bo_skill_claude_codex import _resolve_repo_root  # noqa: E402  (chịu được .git ngoài cây — B1)
    from sync_memory import MemoryProject, find_local_memory  # noqa: E402  (cùng bộ dò của sync_memory)
    try:
        goc = _resolve_repo_root(REPO / "tools")
        p = find_local_memory(MemoryProject("gốc", goc, goc / "memory-sync"), root=goc).path
    except (OSError, ValueError):
        return None
    return p if p is not None and (p / TEN_CHI_MUC).is_file() else None


def _ngay_tep(tep: str) -> date | None:
    m = _NGAY_TEP.search(tep)
    if not m:
        return None
    try:
        return date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        return None


def phan_loai(mo_ta: str) -> str:
    """'giu' | 'do' | 'dong' | 'khong_ro' — chỉ từ phần mô tả (thuần)."""
    mo_ta = mo_ta or ""
    if _GIU.search(mo_ta):
        return "giu"
    if _DO.search(mo_ta):
        return "do"
    if _DONG.search(mo_ta):
        return "dong"
    return "khong_ro"


def doc_muc(van_ban: str) -> list[dict]:
    """Các dòng chỉ mục kèm mục («## …») chứa nó và chỉ số dòng (thuần)."""
    ra, muc = [], ""
    for i, dong in enumerate(van_ban.splitlines()):
        if dong.startswith("## "):
            muc = dong[3:].strip()
            continue
        m = _DONG_MUC.match(dong.strip())
        if m:
            ra.append({"i": i, "dong": dong, "muc": muc, "tieu": m["tieu"], "tep": m["tep"],
                       "mo_ta": (m["mo"] or "").strip(), "ngay": _ngay_tep(m["tep"])})
    return ra


def _la_du_an(muc: str) -> bool:
    return muc.lower().startswith("dự án")


def tuoi_tu_dong(so_dong: int, so_ky_tu: int) -> int:
    """Thuần. Tuổi tối thiểu để dời mục đã đóng khi người gọi không chỉ định: chạm ngưỡng cảnh báo ⇒ TUOI_KHI_DAY."""
    return TUOI_KHI_DAY if so_dong >= CANH_DONG or so_ky_tu >= CANH_KY_TU else TUOI_MAC_DINH


def do(thu_muc: Path, hom_nay: date | None = None, tuoi: int | None = None, anh_chup: Path | None | bool = None) -> dict:
    hom_nay = hom_nay or date.today()
    vb = (thu_muc / TEN_CHI_MUC).read_text(encoding="utf-8")
    if tuoi is None:
        tuoi = tuoi_tu_dong(len(vb.splitlines()), len(vb))
    muc = doc_muc(vb)
    du_an = [m for m in muc if _la_du_an(m["muc"])]
    for m in du_an:
        m["loai"] = phan_loai(m["mo_ta"])
    can_doi = [m for m in du_an if m["loai"] == "dong" and m["ngay"] and (hom_nay - m["ngay"]).days >= tuoi]
    mo_pr = doc_anh_chup_pr(anh_chup) if anh_chup is not False else None
    for m in du_an:
        m["pr_khep"] = pr_da_khep(m["mo_ta"], mo_pr) if m["loai"] == "do" else None
    luu = thu_muc / TEN_LUU_TRU
    vb_luu = luu.read_text(encoding="utf-8") if luu.is_file() else ""
    # Chỉ khớp đúng cú pháp liên kết `](tệp.md)`, KHÔNG vượt dòng (vá 29/11/2026: mô tả cắt ngắn còn «(» chưa đóng
    # từng nuốt liên kết của dòng sau ⇒ 8 tệp đã gom vẫn bị đếm là mồ côi).
    da_chi = set(re.findall(r"\]\(([^)\s]+\.md)\)", vb + "\n" + vb_luu))
    mo_coi = sorted(p.name for p in thu_muc.glob("*.md")
                    if p.name not in da_chi and p.name not in (TEN_CHI_MUC, TEN_LUU_TRU))
    mo_coi_luat = [t for t in mo_coi if dau_tep(thu_muc / t)["type"] in _LOAI_LUAT]
    return {"so_dong": len(vb.splitlines()), "so_ky_tu": len(vb), "so_tep": len(list(thu_muc.glob("*.md"))), "tuoi": tuoi,
            "can_doi": can_doi, "viec_do": [m for m in du_an if m["loai"] == "do"],
            "khong_ro_cu": [m for m in du_an if m["loai"] == "khong_ro" and m["ngay"]
                            and (hom_nay - m["ngay"]).days >= 30],
            "mo_coi": mo_coi, "mo_coi_luat": mo_coi_luat, "anh_chup_pr": mo_pr is not None,
            "mo_coi_gom": [t for t in mo_coi if t not in mo_coi_luat]}


def tham_chieu_pr_cho(mo_ta: str) -> list[tuple[str | None, int]]:
    """Thuần. Các PR (repo, số) mà dòng còn ghi CHỜ: `#NNN` có «chờ/lúc ghi/bật tự gộp/chưa gộp» trong cửa sổ 40 ký tự trước / 80 ký tự sau và
    KHÔNG kèm «ĐÃ GỘP» ngay sau (vd «#623 ĐÃ GỘP», «#496 + #597 ĐÃ GỘP»). repo: 'goc' | 'yk' | None (không tiền tố)."""
    ra: list[tuple[str | None, int]] = []
    for m in _PR.finditer(mo_ta or ""):
        if _KEM_DA_GOP.match(mo_ta[m.end():]):
            continue
        if not _NGU_CANH_CHO.search(mo_ta[max(0, m.start() - 40):m.end() + 80]):
            continue
        repo = {"gốc": "goc", "yk": "yk", "y khoa": "yk"}.get(m["repo"] or "")
        if (repo, int(m["so"])) not in ra:
            ra.append((repo, int(m["so"])))
    return ra


def doc_anh_chup_pr(duong: Path | None = None, bay_gio: datetime | None = None) -> dict[str, set[int]] | None:
    """{'goc': {số PR đang mở}, 'yk': {...}} từ ảnh chụp nền; None (⚪) khi vắng/hỏng/cũ hơn TUOI_ANH_CHUP_GIO/thiếu repo/
    danh sách chạm trần (không chắc đủ) — người gọi KHÔNG được kết luận PR nào đã khép."""
    duong = duong or ANH_CHUP_PR
    try:
        d = json.loads(duong.read_text(encoding="utf-8"))
        luc = datetime.fromisoformat(str(d["luc"]))
        bay_gio = bay_gio or datetime.now(luc.tzinfo)
        if not 0 <= (bay_gio - luc).total_seconds() <= TUOI_ANH_CHUP_GIO * 3600:
            return None
        ra = {}
        for k in ("goc", "yk"):
            r = d["repo"][k]
            if not r.get("du"):
                return None
            ra[k] = {int(x) for x in r["mo"]}
        return ra
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def pr_da_khep(mo_ta: str, mo: dict[str, set[int]] | None) -> list[str] | None:
    """Thuần. None = không phán (không có ảnh chụp, hoặc dòng không có PR chờ, hoặc còn ít nhất một PR chờ đang mở).
    Danh sách «#NNN (repo)» khi MỌI PR dòng còn ghi chờ đều không mở ở repo tương ứng."""
    if mo is None:
        return None
    ds = tham_chieu_pr_cho(mo_ta)
    if not ds:
        return None
    khep = []
    for repo, so in ds:
        cac = [repo] if repo else ["goc", "yk"]
        if any(so in mo[r] for r in cac):
            return None
        khep.append(f"#{so}" + (f" ({'gốc' if repo == 'goc' else 'y khoa'})" if repo else ""))
    return khep


def muc_ngan_sach(kq: dict) -> str:
    if kq["so_dong"] >= TRAN_DONG or kq["so_ky_tu"] >= TRAN_KY_TU:
        return "🔴"
    if kq["so_dong"] >= CANH_DONG or kq["so_ky_tu"] >= CANH_KY_TU:
        return "🟡"
    return "🟢"


def _dau_sao_luu(thu_muc: Path) -> str:
    """Dấu giờ cho bản sao lưu, KHÔNG trùng bản đã có — hai lần ghi trong cùng một giây từng làm bản sau đè bản trước
    (đo thật 29/11: `--nen` rồi `--doi` liền nhau ⇒ mất bản MEMORY.md gốc 151 dòng)."""
    goc = f"{datetime.now():%Y%m%d-%H%M%S}"
    gio, n = goc, 1
    while (thu_muc / f"{TEN_CHI_MUC}.bak-{gio}").exists() or (thu_muc / f"{TEN_LUU_TRU}.bak-{gio}").exists():
        n += 1
        gio = f"{goc}-{n}"
    return gio


def doi_sang_luu_tru(thu_muc: Path, dong_doi: list[dict], ly_do: str, ap_dung: bool) -> int:
    """Dời NGUYÊN VĂN các dòng sang tầng 2 rồi xoá khỏi MEMORY.md. Trả số dòng đã/ sẽ dời."""
    if not dong_doi:
        return 0
    if not ap_dung:
        return len(dong_doi)
    chi = thu_muc / TEN_CHI_MUC
    luu = thu_muc / TEN_LUU_TRU
    gio = _dau_sao_luu(thu_muc)
    shutil.copy2(chi, chi.with_name(f"{TEN_CHI_MUC}.bak-{gio}"))
    if luu.is_file():
        shutil.copy2(luu, luu.with_name(f"{TEN_LUU_TRU}.bak-{gio}"))
        vb_luu = luu.read_text(encoding="utf-8")
    else:
        vb_luu = ("---\nname: chi-muc-luu-tru-du-an-2026\ndescription: \"Chỉ mục LƯU TRỮ — dòng chỉ mục nguyên văn của mục "
                  "dự án đã đóng\"\nmetadata:\n  type: reference\n---\n")
    them = "\n".join(m["dong"].strip() for m in dong_doi)
    vb_luu = vb_luu.rstrip("\n") + f"\n\n## Dời {datetime.now():%d/%m/%Y} — {ly_do}\n{them}\n"
    luu.write_text(vb_luu, encoding="utf-8", newline="\n")
    bo = {m["i"] for m in dong_doi}
    dong = chi.read_text(encoding="utf-8").splitlines()
    chi.write_text("\n".join(d for i, d in enumerate(dong) if i not in bo) + "\n", encoding="utf-8", newline="\n")
    return len(dong_doi)


def gom_mo_coi(thu_muc: Path, tep: list[str], ap_dung: bool) -> int:
    """NỐI THÊM vào tầng 2 một dòng (từ frontmatter) cho mỗi tệp dự án/tham chiếu mồ côi. Không xoá, không sửa tệp
    chủ đề; sao lưu tầng 2 trước. Trả số dòng đã/ sẽ gom."""
    if not tep or not ap_dung:
        return len(tep)
    luu = thu_muc / TEN_LUU_TRU
    if luu.is_file():
        shutil.copy2(luu, luu.with_name(f"{TEN_LUU_TRU}.bak-{_dau_sao_luu(thu_muc)}"))
        vb_luu = luu.read_text(encoding="utf-8")
    else:
        vb_luu = ("---\nname: chi-muc-luu-tru-du-an-2026\ndescription: \"Chỉ mục LƯU TRỮ — dòng chỉ mục nguyên văn của mục "
                  "dự án đã đóng\"\nmetadata:\n  type: reference\n---\n")
    them = "\n".join(dong_tu_tep(thu_muc / t) for t in tep)
    vb_luu = (vb_luu.rstrip("\n") + f"\n\n## Gom mồ côi {datetime.now():%d/%m/%Y} — tệp không có dòng ở chỉ mục nào "
              f"(dòng dựng từ frontmatter; tools/chi_muc_bo_nho.py --nen)\n{them}\n")
    luu.write_text(vb_luu, encoding="utf-8", newline="\n")
    return len(tep)


def dong_hom_viec(thu_muc: Path | None = None, toi_da: int = 3) -> str | None:
    """MỘT dòng cho hòm việc lúc mở phiên. Không có bộ nhớ ⇒ None (hòm vẫn chạy bình thường)."""
    thu_muc = thu_muc or tim_thu_muc()
    if thu_muc is None:
        return None
    try:
        kq = do(thu_muc)
    except (OSError, ValueError):
        return "  ⚪ 🧠 bộ nhớ: không đọc được MEMORY.md — python3 tools/chi_muc_bo_nho.py"
    vd = " · ".join(m["tieu"] for m in kq["viec_do"][:toi_da])
    if len(kq["viec_do"]) > toi_da:
        vd += " … (đủ: python3 tools/chi_muc_bo_nho.py --viec-do)"
    ns = muc_ngan_sach(kq)
    ns_txt = f"MEMORY.md {kq['so_dong']}/{TRAN_DONG} dòng"
    if ns != "🟢" or kq["can_doi"] or kq["mo_coi_gom"]:
        ns_txt += (f" {ns} — {len(kq['can_doi'])} mục đã đóng nên dời, {len(kq['mo_coi_gom'])} tệp mồ côi nên gom: "
                   "python3 tools/chi_muc_bo_nho.py --nen --ap-dung")
    if kq["mo_coi_luat"]:
        ns_txt += (f" · 🟠 {len(kq['mo_coi_luat'])} luật làm việc mồ côi (phiên sau không thấy) — đọc rồi đưa lên "
                   "MEMORY.md: python3 tools/chi_muc_bo_nho.py")
    # 30/11/2026 — lời dặn hook tự bắt mà phiên trước chưa kịp chuẩn hoá: phiên mới thấy ngay lúc mở (mắt xích 3).
    # Nạp lười vì bat_loi_dan_bac_si nạp module này ở đầu tệp; vẫn NGOÀI try — tên sai phải vỡ to ở test.
    if str(REPO / "tools") not in sys.path:
        sys.path.insert(0, str(REPO / "tools"))
    import bat_loi_dan_bac_si as _bld  # noqa: E402

    ld = _bld.dong_tom_tat(thu_muc)
    khep = [m for m in kq["viec_do"] if m.get("pr_khep")]
    if khep:
        ns_txt += (f" · ⟳ {len(khep)} dòng việc dở ghi PR «chờ» mà PR ĐÃ KHÉP ({', '.join(m['tieu'][:28] for m in khep[:2])}"
                   f"{' …' if len(khep) > 2 else ''}) — đọc tệp chủ đề, cập nhật dòng: python3 tools/chi_muc_bo_nho.py --viec-do")
    return f"  🧠 {len(kq['viec_do'])} việc dở theo bộ nhớ{': ' + vd if vd else ''} · {ns_txt}" + (f" · {ld}" if ld else "")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chỉ mục bộ nhớ hai tầng (MEMORY.md ↔ chỉ mục lưu trữ) + việc dở")
    ap.add_argument("--thu-muc", help="thư mục memory/ (mặc định: EBM_MEMORY_DIR hoặc bộ nhớ cây chính)")
    ap.add_argument("--nen", action="store_true", help="dời mục dự án ĐÃ ĐÓNG đủ tuổi sang tầng 2")
    ap.add_argument("--doi", nargs="+", metavar="TEP", help="dời có chủ ý các dòng trỏ tới các tệp này")
    ap.add_argument("--tuoi", type=int, default=None,
                    help=f"số ngày tối thiểu để dời mục đã đóng (mặc định tự co: {TUOI_MAC_DINH}, chạm ngưỡng cảnh báo ⇒ {TUOI_KHI_DAY})")
    ap.add_argument("--viec-do", action="store_true", help="liệt kê việc dở theo bộ nhớ")
    ap.add_argument("--kiem-nen", action="store_true",
                    help="chỉ kiểm có mục đã đóng cần dời không (mã 1 nếu có) — dùng cho tu_sua_chua.py")
    ap.add_argument("--im-khi-on", action="store_true", help="cùng --kiem-nen: im khi không có gì cần dời")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ap-dung", action="store_true", help="ghi thật (mặc định chạy khô)")
    a = ap.parse_args(argv)

    thu_muc = tim_thu_muc(a.thu_muc)
    if thu_muc is None:
        print("⚪ Không tìm thấy thư mục bộ nhớ có MEMORY.md (máy cloud / chưa từng mở phiên) — chưa đo được, không phải ổn.")
        return 2
    kq = do(thu_muc, tuoi=a.tuoi)

    if a.kiem_nen:
        if kq["can_doi"] or kq["mo_coi_gom"]:
            print(f"🟡 {len(kq['can_doi'])} mục dự án đã đóng ≥ {kq['tuoi']} ngày còn ở MEMORY.md · "
                  f"{len(kq['mo_coi_gom'])} tệp dự án/tham chiếu mồ côi — python3 tools/chi_muc_bo_nho.py --nen --ap-dung")
            return 1
        if not a.im_khi_on:
            print("🟢 không có mục đã đóng nào cần dời")
        return 0

    if a.viec_do:
        if a.json:
            print(json.dumps([{k: m[k] for k in ("tieu", "tep", "mo_ta", "pr_khep")} for m in kq["viec_do"]],
                             ensure_ascii=False, indent=2))
        else:
            print(f"🧠 {len(kq['viec_do'])} việc dở theo bộ nhớ (mới nhất trước):")
            for m in kq["viec_do"]:
                print(f"  • {m['tieu']} — {m['mo_ta']}  [{m['tep']}]")
                if m.get("pr_khep"):
                    print(f"      ⟳ PR dòng còn ghi chờ ĐÃ KHÉP: {', '.join(m['pr_khep'])} — cập nhật dòng sau khi đọc tệp chủ đề")
            khep = sum(1 for m in kq["viec_do"] if m.get("pr_khep"))
            print(f"  ⟳ {khep} dòng trỏ PR đã khép" if kq["anh_chup_pr"] else
                  "  ⚪ chưa đối chiếu PR (ảnh chụp state/pr-mo-anh-chup.json vắng/cũ > 24 giờ/thiếu) — không phải «PR còn chờ»")
        return 0

    if a.nen or a.doi:
        if a.doi:
            muon = set(a.doi)
            dong_doi = [m for m in doc_muc((thu_muc / TEN_CHI_MUC).read_text(encoding="utf-8")) if m["tep"] in muon]
            thieu = muon - {m["tep"] for m in dong_doi}
            if thieu:
                print(f"⚠ Không có dòng chỉ mục cho: {', '.join(sorted(thieu))}")
            ly_do = "dời có chủ ý (đã đọc tệp chủ đề)"
        else:
            dong_doi, ly_do = kq["can_doi"], f"mục dự án ĐÃ ĐÓNG ≥ {kq['tuoi']} ngày (tools/chi_muc_bo_nho.py --nen)"
        n = doi_sang_luu_tru(thu_muc, dong_doi, ly_do, a.ap_dung)
        dong_tu = "Đã dời" if a.ap_dung else "Sẽ dời (chạy khô)"
        print(f"{dong_tu} {n} dòng sang {TEN_LUU_TRU}:")
        for m in dong_doi:
            print(f"  → {m['dong'].strip()}")
        if a.nen and kq["mo_coi_gom"]:
            g = gom_mo_coi(thu_muc, kq["mo_coi_gom"], a.ap_dung)
            print(f"{'Đã gom' if a.ap_dung else 'Sẽ gom (chạy khô)'} {g} tệp mồ côi vào {TEN_LUU_TRU} (dòng từ frontmatter).")
            n += g
        if kq["mo_coi_luat"]:
            print(f"🟠 {len(kq['mo_coi_luat'])} luật làm việc mồ côi KHÔNG tự gom — đọc rồi đưa lên MEMORY.md: "
                  + ", ".join(kq["mo_coi_luat"]))
        if not a.ap_dung and n:
            print("  Thêm --ap-dung để ghi (sao lưu MEMORY.md trước).")
        if a.ap_dung:
            kq = do(thu_muc, tuoi=a.tuoi)
            print(f"MEMORY.md giờ {kq['so_dong']} dòng · {kq['so_ky_tu']:,} ký tự {muc_ngan_sach(kq)}")
        return 0

    ns = muc_ngan_sach(kq)
    if a.json:
        print(json.dumps({"ngan_sach": ns, "so_dong": kq["so_dong"], "so_ky_tu": kq["so_ky_tu"], "so_tep": kq["so_tep"],
                          "can_doi": [m["tep"] for m in kq["can_doi"]], "viec_do": len(kq["viec_do"]),
                          "khong_ro_cu": [m["tep"] for m in kq["khong_ro_cu"]], "mo_coi": kq["mo_coi"],
                          "mo_coi_luat": kq["mo_coi_luat"], "mo_coi_gom": kq["mo_coi_gom"]},
                         ensure_ascii=False, indent=2))
    else:
        print(f"{ns} MEMORY.md: {kq['so_dong']}/{TRAN_DONG} dòng · {kq['so_ky_tu']:,}/{TRAN_KY_TU:,} ký tự · "
              f"{kq['so_tep']} tệp bộ nhớ")
        print(f"  • {len(kq['can_doi'])} mục dự án đã đóng ≥ {kq['tuoi']} ngày nên dời (--nen --ap-dung)")
        print(f"  • {len(kq['viec_do'])} việc dở (--viec-do)")
        print(f"  • {len(kq['khong_ro_cu'])} mục ≥ 30 ngày không rõ trạng thái — đọc tệp chủ đề rồi --doi nếu đã đóng")
        print(f"  • {len(kq['mo_coi_gom'])} tệp dự án/tham chiếu mồ côi — gom vào tầng 2 bằng --nen --ap-dung")
        if kq["mo_coi_luat"]:
            print(f"  • 🟠 {len(kq['mo_coi_luat'])} luật làm việc mồ côi — đọc rồi đưa lên MEMORY.md: "
                  + ", ".join(kq["mo_coi_luat"]))
    return 1 if ns != "🟢" or kq["can_doi"] or kq["mo_coi"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
