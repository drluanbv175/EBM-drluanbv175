#!/usr/bin/env python3
"""Kiểm hợp đồng repo Claude Code: tài liệu gốc, ngân sách CLAUDE.md, nhật ký sự cố, sức khoẻ đội agent.

Mục tiêu là bắt sớm kiểu lệch doctrine đã từng xảy ra giữa `CLAUDE.md`, `AGENTS.md` và
`.claude/agents`. Tool này chỉ đọc file và git index; không tự sửa.
Bản sao agent Codex (`.Codex/agents`) đã GỠ 19/11/2026 — bác sĩ không còn dùng Codex.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Any

import khoa_nguyen_tac as knt
import kiem_suc_khoe_agent as ska
import muc_luc_nhat_ky as nk
import nguyen_tac_ket_noi as nkn


ROOT = Path(__file__).resolve().parents[1]

# Khi script nay chay tu hook pre-commit cua mot repo con long ben trong
# (vd medical-ebm-automation/.githooks/pre-commit goi ra day), git da set
# san GIT_DIR/GIT_WORK_TREE/GIT_INDEX_FILE tro vao repo con trong bien moi
# truong cua tien trinh hook. Cac bien nay ghi de viec git tu do repo theo
# cwd, nen `git ls-files` ben duoi van doc index cua repo con du subprocess
# duoc goi voi cwd=ROOT cua repo ngoai -> bao thieu file oan (tools/upgrade_
# verify.py, clinical_runtime/... khong ton tai trong repo con). Phai xoa
# cac bien nay truoc khi goi git.
_GIT_DISCOVERY_ENV_VARS = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
)

ROOT_DOCS = {
    "AGENTS.md": ROOT / "AGENTS.md",
    "CLAUDE.md": ROOT / "CLAUDE.md",
}
import importlib.util as _ilu_mea  # noqa: E402
_sp_mea = _ilu_mea.spec_from_file_location("_bst_vccra_early", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst_mea = _ilu_mea.module_from_spec(_sp_mea)
_sp_mea.loader.exec_module(_bst_mea)
_GOC_MEA = _bst_mea.duong_goc("medical-ebm-automation", ROOT) or (ROOT / "medical-ebm-automation")
MEDICAL_DOCS = {
    "medical-ebm-automation/AGENTS.md": _GOC_MEA / "AGENTS.md",
    "medical-ebm-automation/CLAUDE.md": _GOC_MEA / "CLAUDE.md",
}

ROOT_CONTRACT_MARKERS = [
    ".claude/agents",
    "tools/enforce_agent_guardrails.py",
    "tools/kiem_suc_khoe_agent.py",
    "tools/upgrade_verify.py",
    "clinical_runtime/",
    "tools/verify_clinical_runtime_schema_hardening.py",
    "G8 bình duyệt độc lập",
    "Cần bác sĩ kiểm chứng",
]

MEDICAL_CONTRACT_MARKERS = {
    "medical-ebm-automation/AGENTS.md": [
        "Claude Code",
        "commit",
        "Do not commit secrets",
        "Plans.md",
    ],
    "medical-ebm-automation/CLAUDE.md": [
        "Claude Code",
        "commit",
        "python ../tools/audit_ebm_system.py",
        "pytest",
        "ruff check",
    ],
}

TRACKED_CONTRACT_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    "tools/upgrade_verify.py",
    "tools/kiem_suc_khoe_agent.py",
    "tools/verify_clinical_runtime_schema_hardening.py",
    "clinical_runtime/README.md",
    "clinical_runtime/OUTPUT_SCHEMA.json",
    "clinical_runtime/SAFETY_RULES_SCHEMA.json",
    "clinical_runtime/CLINICAL_DECISION_CONTRACT.json",
]


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _missing_markers(path: Path, markers: list[str]) -> list[str]:
    if not path.exists():
        return markers
    text = _read(path)
    return [marker for marker in markers if marker not in text]


# Ngân sách ký tự cho CLAUDE.md gốc (thêm 24/09/2026, đề xuất #12 của audit/12).
# CLAUDE.md được nạp vào MỌI phiên; trước khi rút gọn nó phình tới 278.003 ký tự vì
# mỗi sự cố được nối thêm vào như nhật ký (15/08: 147K · 09/09: 189K · 21/09: 268K).
# Lịch sử nay nằm nguyên văn ở audit/NHAT-KY-SU-CO.md (tới 01/10/2026) và audit/nhat-ky/
# (từ 01/10/2026). Vượt ngân sách ⇒ FAIL, để sự cố mới được ghi vào nhật ký thay vì làm
# CLAUDE.md phình trở lại.
# 29/11/2026 — tách HAI TẦNG (bác sĩ: «Làm tất cả vấn đề đảm bảo sử dụng token hiệu quả…»): luật chi tiết §2–§3,
# §6.2–§7, §8 dời NGUYÊN VĂN sang `.claude/rules/*.md` (nạp theo `paths:`), CLAUDE.md còn 30.227 ký tự. Ngân sách hạ
# 60.000 → 34.000 để tầng 1 không phình lại; luật chi tiết mới vào đúng tệp tầng 2.
NGAN_SACH_CLAUDE_MD = 34_000
THU_MUC_TANG_HAI = ROOT / ".claude" / "rules"
_CON_TRO_TANG_HAI = re.compile(r"`([a-z0-9-]+\.md)`")


def tep_tang_hai(thu_muc: Path | None = None) -> dict[str, Path]:
    """Các tệp tầng 2 (`.claude/rules/*.md`), khoá là tên tệp."""
    thu_muc = thu_muc or THU_MUC_TANG_HAI
    return {p.name: p for p in sorted(thu_muc.glob("*.md"))} if thu_muc.is_dir() else {}


def check_tang_hai(claude_md: Path | None = None, thu_muc: Path | None = None) -> dict[str, Any]:
    """Hợp đồng hai tầng của CLAUDE.md (29/11/2026). Ba luật:
      1. Mỗi tệp tầng 2 phải được CLAUDE.md nhắc tên (không có tệp luật mồ côi mà không phiên nào biết để đọc).
      2. Mỗi tên `<x>.md` CLAUDE.md nhắc kèm chữ «tầng 2» trên cùng dòng phải có tệp thật (con trỏ không gãy).
      3. Mỗi tệp tầng 2 phải mở đầu bằng frontmatter có `paths:` — thiếu thì Claude Code nạp nó MỌI lượt, mất
         đúng mục đích tiết kiệm token của việc tách tầng.
    """
    claude_md = claude_md or ROOT_DOCS["CLAUDE.md"]
    tep = tep_tang_hai(thu_muc)
    loi: list[str] = []
    if not claude_md.exists():
        return {"name": "claude_md_tang_hai", "status": "FAIL", "errors": [f"không thấy {claude_md}"]}
    van_ban = _read(claude_md)
    for ten, duong in tep.items():
        if ten not in van_ban:
            loi.append(f".claude/rules/{ten} không được CLAUDE.md nhắc tới — tệp luật mồ côi, không phiên nào biết để đọc")
        dau = _read(duong).split("\n---\n", 1)[0]
        if not (dau.startswith("---\n") and "\npaths:" in dau):
            loi.append(f".claude/rules/{ten} thiếu frontmatter `paths:` — Claude Code sẽ nạp nó MỌI lượt")
    for so, dong in enumerate(van_ban.splitlines(), 1):
        if "tầng 2" not in dong:
            continue
        for ten in _CON_TRO_TANG_HAI.findall(dong):
            if ten not in tep:
                loi.append(f"CLAUDE.md:{so}: con trỏ tầng 2 `{ten}` không có tệp .claude/rules/{ten}")
    ket_qua: dict[str, Any] = {"name": "claude_md_tang_hai", "status": "FAIL" if loi else "PASS",
                               "so_tep": len(tep)}
    if loi:
        ket_qua["errors"] = list(dict.fromkeys(loi))
    return ket_qua


def check_claude_md_budget(path: Path | None = None,
                           ngan_sach: int = NGAN_SACH_CLAUDE_MD) -> dict[str, Any]:
    """Chặn CLAUDE.md gốc vượt ngân sách ký tự (đếm ký tự, không đếm byte)."""
    duong = path or ROOT_DOCS["CLAUDE.md"]
    if not duong.exists():
        return {"name": "claude_md_budget", "status": "FAIL",
                "errors": [f"không thấy {duong}"]}
    so_ky_tu = len(_read(duong))
    ket_qua: dict[str, Any] = {
        "name": "claude_md_budget",
        "status": "PASS" if so_ky_tu <= ngan_sach else "FAIL",
        "so_ky_tu": so_ky_tu,
        "ngan_sach": ngan_sach,
    }
    if so_ky_tu > ngan_sach:
        ket_qua["errors"] = [
            f"CLAUDE.md có {so_ky_tu} ký tự > ngân sách {ngan_sach}: ghi sự cố/lịch sử thành "
            "tệp riêng audit/nhat-ky/YYYY-MM-DD-<slug>.md, CLAUDE.md chỉ giữ LUẬT thường trực"]
    return ket_qua


# Nhật ký sự cố (01/10/2026, bác sĩ chọn phương án «mỗi sự cố một tệp»). Từ 24/09 mọi PR
# nối mục vào CUỐI audit/NHAT-KY-SU-CO.md nên hai PR song song gần như chắc xung đột ở đó
# (3/3 lần gộp có xung đột từ 24/09). Tệp cũ ĐÓNG BĂNG bằng băm (đã chuẩn hoá CRLF→LF để
# Windows không đỏ giả); mục mới vào audit/nhat-ky/, luật tên tệp nằm ở muc_luc_nhat_ky.py.
# Đổi hằng băm chỉ trong PR có lý do ghi rõ — không đổi để «cho qua» một lần nối thêm.
NHAT_KY_CU = ROOT / "audit" / "NHAT-KY-SU-CO.md"
NHAT_KY_CU_SHA256 = "93ef577b6e5a1cc06b4a3de2cb992d62c9f626e110dfdc04e6577e81e012ac34"


def check_nhat_ky_su_co(tep_cu: Path | None = None, thu_muc: Path | None = None,
                        sha_ky_vong: str = NHAT_KY_CU_SHA256) -> dict[str, Any]:
    """Chặn ghi thêm vào nhật ký cũ đã đóng băng và tệp sai quy ước ở audit/nhat-ky/."""
    duong_cu = tep_cu or NHAT_KY_CU
    loi: list[str] = []
    if not duong_cu.exists():
        loi.append(f"không thấy {duong_cu} — tệp lưu trữ nguyên văn phải còn nguyên")
    else:
        sha = hashlib.sha256(duong_cu.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        if sha != sha_ky_vong:
            loi.append(
                "audit/NHAT-KY-SU-CO.md đã ĐÓNG BĂNG (01/10/2026) nhưng nội dung đổi: ghi sự cố "
                "mới thành tệp riêng audit/nhat-ky/YYYY-MM-DD-<slug>.md (audit/nhat-ky/README.md). "
                "Nhánh mở trước khi đóng băng: dời khối đã nối sang tệp mới NGUYÊN VĂN rồi "
                "`git checkout origin/master -- audit/NHAT-KY-SU-CO.md`.")
    loi.extend(f"audit/nhat-ky/{dong}" for dong in nk.loi_thu_muc_nhat_ky(
        thu_muc or nk.THU_MUC_NHAT_KY))
    ket_qua: dict[str, Any] = {"name": "nhat_ky_su_co", "status": "FAIL" if loi else "PASS"}
    if loi:
        ket_qua["errors"] = loi
    return ket_qua


# Doctrine không được nhắc tác vụ lịch đã bỏ (14/11/2026, hướng hoàn thiện (1) sau tầng 1–2).
# Hai lần lỗi thời có thật: 13/11 bác sĩ gộp lịch nội dung thành MỘT tác vụ tháng và bỏ tác vụ quý
# thang điểm, nhưng CLAUDE.md §1(c) vẫn ghi «tác vụ lịch `goi-duyet-tuan-ebm`» và §10 vẫn ghi
# «tác vụ `kiem-thang-diem-quy`» — phiên sau đọc doctrine sẽ tin một lịch không còn bắn. Chỉ lượt
# kiểm tháng 14/11 bắt được bằng mắt (audit/nhat-ky/2026-11-14-claude-md-loi-thoi-kiem-thang.md).
# Mỗi tên đã bỏ kèm tệp nhật ký ghi lời bác sĩ; test đòi tên có mặt trong đúng tệp đó.
# Bỏ thêm tác vụ ⇒ thêm một dòng ở đây trong CÙNG PR xoá thư mục sync/scheduled-tasks/<tên>/.
TAC_VU_LICH_DA_BO: dict[str, str] = {
    "thu-thap-tuan-an-toan-thuoc": "audit/nhat-ky/2026-11-13-gop-lich-nen-mot-tac-vu-thang.md",
    # `goi-duyet-tuan-ebm` KHÔNG còn ở đây từ 22/12/2026: bác sĩ đưa lại nhịp tuần, nó là tác vụ thật có mục trong sổ kỳ vọng
    # (audit/nhat-ky/2026-12-22-nhip-tuan-an-toan-thuoc-va-goi-duyet.md). `thu-thap-tuan-an-toan-thuoc` vẫn bỏ: việc của nó là
    # phần B trong lượt tuần, không phải tác vụ riêng.
    "giam-sat-9-tram-web-hoi-tuan": "audit/nhat-ky/2026-11-13-gop-lich-nen-mot-tac-vu-thang.md",
    "cap-nhat-thang-thu-muc-endnote": "audit/nhat-ky/2026-11-13-gop-lich-nen-mot-tac-vu-thang.md",
    "giam-sat-acc-aha-quy": "audit/nhat-ky/2026-11-13-gop-lich-nen-mot-tac-vu-thang.md",
    "kiem-thang-diem-quy": "audit/nhat-ky/2026-11-13-bo-tac-vu-kiem-thang-diem-quy.md",
    # 01/12/2026: routine chạy tay rà hồ sơ đề tài QY175 — thay bằng lượt tuần Research Governor.
    "ebm-nckh-qy175": "audit/nhat-ky/2026-12-01-research-governor-luot-tuan.md",
    # 23/12/2026: bác sĩ «“Thư mời hội thảo” không cần nữa».
    "ebm-thu-moi-hoi-thao-tuan": "audit/nhat-ky/2026-12-23-bo-tac-vu-thu-moi-hoi-thao.md",
    # 23/12/2026: Research Governor chạy khi có vấn đề, không theo lịch.
    "ebm-governor-nghien-cuu-tuan": "audit/nhat-ky/2026-12-23-governor-chay-khi-co-van-de.md",
    "ebm-governor-tu-thi-cong": "audit/nhat-ky/2026-12-23-governor-chay-khi-co-van-de.md",
}
THU_MUC_TAC_VU_LICH = ROOT / "sync" / "scheduled-tasks"
SO_LICH_KY_VONG = ROOT / "sync" / "lich-nen-ky-vong.json"

_TEN_KEBAB = r"[a-z0-9]+(?:-[a-z0-9]+)+"
_LA_KEBAB = re.compile(rf"{_TEN_KEBAB}\Z")
# «tác vụ [lịch|nền|tháng|quý|tuần|…] `tên`[, `tên` …]» — văn bản nói tên đó LÀ một tác vụ lịch.
# Chỉ nhận tên trong dấu huyền đứng NGAY sau cụm «tác vụ …» (cho phép «:» hoặc «(» xen giữa),
# nên «Tác vụ lịch (app Claude trên Mac): đo sống bằng `list_scheduled_tasks`» không bị bắt.
# 14/11/2026 (thẩm định #348): từ bổ nghĩa xen giữa là TỪ VỰNG LỊCH khai sẵn (thứ trong tuần, giờ, «ngày 4»,
# «đầu/cuối», «kỹ thuật/nội dung»…), tối đa 6 cụm — trước đó chỉ nhận lịch|nền|tháng|quý|tuần|ngày nên «tác vụ lịch
# tuần thứ Hai `goi-duyet-tuan-ebm`» lọt (âm tính giả). Cố ý KHÔNG nhận từ bất kỳ: «tác vụ tháng gọi agent `x`»,
# «tác vụ tháng đọc quy trình `goi-duyet-tuan-ebm`» không nói `x` là tác vụ — chốt chặn commit, dương tính giả đắt hơn.
# 14/11/2026 (thẩm định #356, mở rộng CÓ KIỂM SOÁT): còn lọt «tác vụ lịch tuần thứ 2 lúc 07:00 `x`», «… vào thứ Hai `x`»,
# «tác vụ lịch hằng tuần (thứ Hai) `x`», «tác vụ (lịch) `x`», «tác vụ mới — `x`». Nay nhận thêm: giới từ thời gian «lúc|vào»;
# giờ dạng «7h», «7 giờ», «7g30»; «mùng/mồng N»; MỘT cặp ngoặc «(…)» chỉ chứa từ vựng lịch (1–4 từ, ngăn bằng khoảng trắng/dấu
# phẩy) tính là một cụm; gạch ngang «—»/«–»/«-» như «:» trước tên. Vẫn KHÔNG nhận từ ngoài từ vựng, kể cả trong ngoặc:
# «tác vụ tháng (quy trình `x`)», «Tác vụ lịch (app Claude trên Mac): … `x`», «tác vụ tháng — gọi agent `x`» không bị bắt.
# 14/11/2026 (thẩm định #363, hai đường báo oan MỚI do lượt mở rộng trên): (a) gạch chỉ là dấu ngăn khi nằm CÙNG DÒNG với
# «tác vụ …» — trước đó `\s*` trước gạch ăn cả xuống dòng nên gạch đầu dòng markdown «- `x`» ở dòng SAU «… là tác vụ» bị đọc
# thành «tác vụ — `x`»; (b) «lúc|vào» chỉ là từ vựng lịch khi còn một cụm nữa theo sau — «gộp/chép tác vụ vào `x`» nghĩa là
# «vào trong `x`», không nói `x` là tác vụ lịch. «:»/«(» vẫn được qua dòng như bản trước PR (không đổi hành vi cũ).
_TU_LICH = (
    r"(?:lịch|nền|tháng|quý|tuần|định\s+kỳ|(?:hằng|hàng|mỗi)\s+\w+|ngày(?:\s+\d{1,2}(?:/\d{1,2})?)?|m[ùồ]ng\s+\d{1,2}"
    r"|thứ\s+(?:hai|ba|tư|năm|sáu|bảy|[2-7])|chủ\s+nhật|cn|t[2-7]"
    r"|\d{1,2}(?::\d{2}|\s*(?:h|g|giờ)(?:\s*\d{2})?)"
    r"|(?:lúc|vào)(?!\s*(?:[:(—–-]\s*)?`)"
    r"|sáng|chiều|tối|đêm|đầu|cuối|giữa|kỹ\s+thuật|nội\s+dung|riêng|chính|cũ|mới)(?![^\W_])")
_BO_NGU_LICH = rf"(?:{_TU_LICH}|\(\s*{_TU_LICH}(?:\s*,?\s+{_TU_LICH}|\s*,\s*{_TU_LICH}){{0,3}}\s*\))"
_NGU_CANH_TAC_VU = re.compile(
    rf"tác vụ(?:\s+{_BO_NGU_LICH}){{0,8}}(?:\s*[:(]|[^\S\n]*(?:[—–]|-{{1,2}}))?\s*"
    r"((?:`[^`\n]+`(?:\s*(?:,|·|/|và|hoặc)\s*)?)+)",
    re.IGNORECASE)
_TEN_TRONG_HUYEN = re.compile(r"`([^`\n]+)`")
# Đường dẫn tới thư mục một tác vụ: phải là thư mục có thật trong nguồn git.
_DUONG_DAN_TAC_VU = re.compile(rf"scheduled-tasks/({_TEN_KEBAB})(?![a-z0-9-])")


def _dong(van_ban: str, vi_tri: int) -> int:
    return van_ban.count("\n", 0, vi_tri) + 1


def check_tac_vu_lich_trong_doctrine(
        tai_lieu: dict[str, Path] | None = None,
        thu_muc_tac_vu: Path | None = None,
        so_ky_vong: Path | None = None,
        da_bo: dict[str, str] | None = None) -> dict[str, Any]:
    """Chặn doctrine (CLAUDE.md, AGENTS.md gốc) nhắc tác vụ lịch đã bỏ hoặc không tồn tại.

    Ba luật, đối chiếu với tập tên CÒN SỐNG = thư mục `sync/scheduled-tasks/*` có SKILL.md ∪ `id` trong
    `sync/lich-nen-ky-vong.json`:
      1. Tên đứng sau cụm «tác vụ …» phải còn sống VÀ không nằm trong `TAC_VU_LICH_DA_BO`
         (bắt tên mà thư mục còn vì là quy trình, lịch thì đã bỏ — `goi-duyet-tuan-ebm` từng vậy 13/11–22/12/2026).
      2. Đường dẫn `scheduled-tasks/<tên>` phải trỏ thư mục có thật.
      3. Tên đã bỏ mà không còn ở dạng nào (không thư mục, không sổ kỳ vọng) ⇒ cấm nhắc ở bất cứ
         đâu, kể cả ngoài dấu huyền.
    Không đọc được sổ kỳ vọng hoặc thư mục nguồn ⇒ FAIL (không đo được không phải «ổn»).
    """
    # 29/11/2026: tầng 2 (`.claude/rules/*.md`) là doctrine ngang CLAUDE.md — luật dời sang đó không được lọt chốt.
    tai_lieu = ({**ROOT_DOCS, **{f".claude/rules/{t}": p for t, p in tep_tang_hai().items()}}
                if tai_lieu is None else tai_lieu)
    thu_muc = thu_muc_tac_vu or THU_MUC_TAC_VU_LICH
    so = so_ky_vong or SO_LICH_KY_VONG
    da_bo = TAC_VU_LICH_DA_BO if da_bo is None else da_bo
    loi: list[str] = []

    if not thu_muc.is_dir():
        loi.append(f"không thấy thư mục nguồn tác vụ lịch {thu_muc} — không đối chiếu được")
        thu_muc_song: set[str] = set()
    else:
        # Chỉ thư mục CÓ SKILL.md mới là nguồn sống: thư mục rỗng/sót lại sau khi `git rm` (OneDrive
        # hay để lại) không được làm một tác vụ đã xoá trông như còn.
        thu_muc_song = {p.name for p in thu_muc.iterdir() if (p / "SKILL.md").is_file()}
    try:
        id_ky_vong = {str(t["id"]) for t in json.loads(so.read_text(encoding="utf-8"))["tac_vu"]}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        loi.append(f"không đọc được sổ kỳ vọng {so} ({type(exc).__name__}) — không đối chiếu được")
        id_ky_vong = set()
    song = thu_muc_song | id_ky_vong

    for ten in sorted(set(da_bo) & id_ky_vong):
        loi.append(f"`{ten}` vừa nằm trong TAC_VU_LICH_DA_BO vừa có trong sổ kỳ vọng — tác vụ được "
                   "khôi phục thì gỡ khỏi danh sách đã bỏ, đã bỏ thì gỡ khỏi sổ")

    for nhan, duong in tai_lieu.items():
        if not duong.exists():
            loi.append(f"không thấy {duong}")
            continue
        # Chuẩn hoá NFC: «tác vụ» gõ ở dạng tổ hợp (NFD) không được lọt khỏi luật 1.
        van_ban = unicodedata.normalize("NFC", _read(duong))
        for m in _NGU_CANH_TAC_VU.finditer(van_ban):
            for ten in _TEN_TRONG_HUYEN.findall(m.group(1)):
                if not _LA_KEBAB.match(ten):
                    continue
                if ten in da_bo:
                    loi.append(f"{nhan}:{_dong(van_ban, m.start())}: gọi `{ten}` là tác vụ lịch nhưng "
                               f"tác vụ đó ĐÃ BỎ (nguồn: {da_bo[ten]})")
                elif ten not in song:
                    loi.append(f"{nhan}:{_dong(van_ban, m.start())}: gọi `{ten}` là tác vụ lịch nhưng "
                               "không có trong sync/scheduled-tasks/ lẫn sync/lich-nen-ky-vong.json")
        for m in _DUONG_DAN_TAC_VU.finditer(van_ban):
            if m.group(1) not in thu_muc_song:
                loi.append(f"{nhan}:{_dong(van_ban, m.start())}: đường dẫn scheduled-tasks/{m.group(1)} "
                           "không có thư mục trong sync/scheduled-tasks/")
        for ten, nguon in sorted(da_bo.items()):
            if ten in song:
                continue
            for m in re.finditer(rf"(?<![a-z0-9-]){re.escape(ten)}(?![a-z0-9-])", van_ban):
                loi.append(f"{nhan}:{_dong(van_ban, m.start())}: nhắc tác vụ lịch đã bỏ `{ten}` "
                           f"(nguồn: {nguon}) — doctrine chỉ giữ luật thường trực, lịch sử ở nhật ký")

    ket_qua: dict[str, Any] = {
        "name": "doctrine_tac_vu_lich",
        "status": "FAIL" if loi else "PASS",
    }
    if loi:
        # Cùng một tên nhắc hai lần trên một dòng cho ra hai thông điệp y hệt — giữ thứ tự, bỏ trùng.
        ket_qua["errors"] = list(dict.fromkeys(loi))
    return ket_qua


def _git_ls_files() -> set[str]:
    env = {k: v for k, v in os.environ.items() if k not in _GIT_DISCOVERY_ENV_VARS}
    proc = subprocess.run(
        ["git", "ls-files"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        env=env,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "git ls-files failed")
    return {line.strip() for line in proc.stdout.splitlines() if line.strip()}


def check_root_docs() -> dict[str, Any]:
    missing: dict[str, list[str]] = {}
    for label, path in ROOT_DOCS.items():
        absent = _missing_markers(path, ROOT_CONTRACT_MARKERS)
        if absent:
            missing[label] = absent
    return {
        "name": "root_docs",
        "status": "PASS" if not missing else "FAIL",
        "missing_markers": missing,
    }


def ban_sao_tran() -> bool:
    """True CHỈ khi bản sao git trần — định nghĩa DUY NHẤT ở tools/ban_sao_tran.py.

    SỬA 28/08 vòng 4 (bình duyệt đối kháng bắt được): bản đầu chỉ kiểm MỘT gốc
    (medical-ebm-automation/) — trên máy thật còn EBM-Dashboards/EBM_MASTER mà
    thiếu riêng repo y khoa (sự cố OneDrive đã gặp), hook lặng lẽ PASS = fail-open.
    Nay đòi cả BA gốc vắng mặt, cùng ngữ nghĩa với bộ chốt bài học/conftest."""
    import importlib.util
    duong = Path(__file__).resolve().parent / "ban_sao_tran.py"
    spec = importlib.util.spec_from_file_location("_bst_alignment", duong)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ban_sao_git_tran(ROOT)


def _thieu_medical_ebm_automation() -> bool:
    """Kiểm TRỰC TIẾP sự có mặt của medical-ebm-automation/ — KHÔNG qua ban_sao_tran()
    chung. Vá 09/09/2026: ban_sao_tran() (ủy quyền cho tools/ban_sao_tran.py) từ vòng 5
    trở đi CLOUD-AWARE — trên cloud chỉ đòi EBM-Dashboards/EBM_MASTER vắng, không còn
    đòi medical-ebm-automation vắng. Nhưng check_medical_docs() đọc tài liệu NẰM TRONG
    medical-ebm-automation/ (xem MEDICAL_DOCS) — câu hỏi thật của nó luôn là "repo y
    khoa có mặt để đọc không", không phải "đây có phải bản sao trần nói chung không".
    Ủy quyền cho ban_sao_tran() (như bản cũ) khiến test_medical_repo_docs_keep_
    claude_code_completion_contract regressed từ PASS sang NGOAI-PHAM-VI trên cloud dù
    medical-ebm-automation/ CÓ MẶT và đọc được thật — đúng loại lỗi mà chính bản vá
    ban_sao_tran.py hôm nay sinh ra ở một nơi khác (tools/conftest.py).

    VÁ 17/09/2026 (cascade duong_goc): bản 09/09 ở trên tự SỬA một lỗi cloud-aware
    bằng cách quay lại `.exists()` LỒNG THUẦN TUÝ — đúng lớp lỗi «sibling checkout»
    mà chính duong_goc() (tools/ban_sao_tran.py) sinh ra để giải quyết. Trên cloud
    với bố cục ANH EM (repo.parent/medical-ebm-automation), hàm này sẽ báo «thiếu»
    dù repo có mặt và đọc được — lặp lại chính triệu chứng đã ghi trong docstring.
    Dùng duong_goc() (dò cả lồng lẫn anh em) thay vì tự ghép đường dẫn."""
    return _bst_mea.duong_goc("medical-ebm-automation", ROOT) is None


def check_medical_docs(tran: bool | None = None) -> dict[str, Any]:
    tran = _thieu_medical_ebm_automation() if tran is None else tran
    if tran:
        return {
            "name": "medical_repo_docs",
            "status": "NGOAI-PHAM-VI",
            "missing_markers": {},
            "ghi_chu": ("bản sao git trần — medical-ebm-automation/ không có trên máy "
                        "này; phần đối chiếu chéo repo chạy trên máy có đủ hai repo"),
        }
    missing: dict[str, list[str]] = {}
    for label, path in MEDICAL_DOCS.items():
        absent = _missing_markers(path, MEDICAL_CONTRACT_MARKERS[label])
        if absent:
            missing[label] = absent
    return {
        "name": "medical_repo_docs",
        "status": "PASS" if not missing else "FAIL",
        "missing_markers": missing,
    }


def check_tracked_contract_files() -> dict[str, Any]:
    tracked = _git_ls_files()
    missing = [path for path in TRACKED_CONTRACT_FILES if path not in tracked]
    return {
        "name": "tracked_contract_files",
        "status": "PASS" if not missing else "FAIL",
        "missing_files": missing,
    }


def check_khoa_nguyen_tac(tep: Path | None = None, goc: Path | None = None) -> dict[str, Any]:
    """Khoá chốt nguyên tắc (bác sĩ 01/12/2026: «… chỉ tôi mới có quyền thay đổi và chỉnh sửa.»): bộ ĐÃ duyệt mà nội
    dung đổi, nguyên văn lời bác sĩ bị sửa ở nơi áp dụng, hay sổ duyệt gãy chuỗi ⇒ FAIL (chặn commit). Bộ chưa duyệt
    (⚪) và bộ không đo được trên bản sao này không phải FAIL — ghi ra `ghi_chu`, không bao giờ tính là đã khoá."""
    try:
        d = knt.nap(tep or knt.TEP_SO)
    except (OSError, ValueError) as e:
        return {"name": "khoa_nguyen_tac", "status": "FAIL", "errors": [f"không đọc được sync/khoa-nguyen-tac.json: {e}"]}
    kq = knt.danh_gia(d, goc or ROOT)
    loi = list(kq["loi_so"]) + [f"{x['ma']} {x['trang_thai']}: " + "; ".join(x.get("ghi_chu") or [])
                                for x in kq["bo"] if x["trang_thai"] in knt.DO]
    ket_qua: dict[str, Any] = {"name": "khoa_nguyen_tac", "status": "FAIL" if loi else "PASS",
                               "dem": kq["dem"]}
    chua = [f"{x['ma']} {x['trang_thai']}" for x in kq["bo"] if x["trang_thai"] in (knt.CHUA, knt.KDD)]
    if chua:
        ket_qua["ghi_chu"] = chua + ["⚪ KHÔNG phải đã khoá — trình gói: python3 tools/khoa_nguyen_tac.py goi-duyet"]
    if loi:
        ket_qua["errors"] = loi + ["Sửa nguyên tắc đã duyệt cần LỜI DUYỆT MỚI của bác sĩ "
                                   "(tools/khoa_nguyen_tac.py ghi-duyet) — hoặc trả nội dung về đúng bản đã duyệt."]
    return ket_qua


def check_nguyen_tac_ket_noi(goc: Path | None = None) -> dict[str, Any]:
    """Nguyên tắc chuẩn mực kết nối ngoài EndNote · Obsidian (bác sĩ 02/12/2026): chốt khai không tồn tại/bị skip, §6.6 lệch
    sổ chốt, ô trống, ô CHƯA ĐẠT thiếu trường/sai thẩm quyền/đã CŨ ⇒ FAIL (chặn commit). Ô 🟠 chưa đạt và ⚪ chưa đo KHÔNG
    phải FAIL (việc lấp thuộc thẩm quyền bác sĩ) nhưng được NÓI RA ở `ghi_chu`, không bao giờ tính là đạt."""
    try:
        kq = nkn.danh_gia(goc or ROOT)
    except nkn.KhongDocDuoc as e:
        return {"name": "nguyen_tac_ket_noi", "status": "FAIL", "errors": [str(e)]}
    ket_qua: dict[str, Any] = {"name": "nguyen_tac_ket_noi", "status": "FAIL" if kq["loi"] else "PASS", "dem": kq["dem"]}
    cham = [f"{x['ma']}/{x['ket_noi']} " + ("CHƯA ĐẠT" if x["trang_thai"] == nkn.CHUA_DAT else "CHƯA ĐO")
            for x in kq["o"] if x["trang_thai"] in (nkn.CHUA_DAT, nkn.CHUA_DO)]
    if cham:
        ket_qua["ghi_chu"] = cham + ["⚪/🟠 KHÔNG phải đã đạt chuẩn — xem: python3 tools/nguyen_tac_ket_noi.py"]
    if kq["loi"]:
        ket_qua["errors"] = kq["loi"]
    return ket_qua


def check_agent_health() -> dict[str, Any]:
    """Sức khoẻ NGUỒN `.claude/agents` (frontmatter · guardrail · disclaimer · agent cốt lõi) — `kiem_suc_khoe_agent`."""
    bc = ska.danh_gia()
    return {
        "name": "agent_health",
        "status": bc.trang_thai,
        "source_agents": bc.so_agent,
        "errors": bc.loi,
    }


def check_agent_files_git_tracked() -> dict[str, Any]:
    """Bắt lỗ hổng mà `check_agent_health()`/`check_tracked_contract_files()`
    không canh: một file `.claude/agents/*.md` có mặt trên đĩa (nên
    `ska.duong_agent()` đếm được, `ska.danh_gia()` PASS vì chỉ đọc đĩa —
    hoàn toàn không đụng tới git) nhưng đã bị `git rm
    --cached` khỏi git index. Một checkout mới/clone mới sẽ KHÔNG có file đó —
    mất trắng một agent — mà không cổng nào từng bắt được, vì
    `check_tracked_contract_files()` chỉ canh một danh sách nhỏ file hạ tầng
    CỐ ĐỊNH (AGENTS.md, CLAUDE.md, clinical_runtime/*...), không canh từng
    file agent riêng lẻ (số lượng thay đổi mỗi khi thêm/bớt agent)."""
    tracked = _git_ls_files()
    disk_paths = ska.duong_agent() + ska.duong_ha_tang()
    untracked = sorted(
        p.relative_to(ROOT).as_posix()
        for p in disk_paths
        if p.relative_to(ROOT).as_posix() not in tracked
    )
    return {
        "name": "agent_files_git_tracked",
        "status": "PASS" if not untracked else "FAIL",
        "untracked_files": untracked,
    }


def check_upgrade_verify_wires_alignment() -> dict[str, Any]:
    path = ROOT / "tools" / "upgrade_verify.py"
    required = [
        "tools/verify_claude_code_repo_alignment.py",
        "Repo/Claude Code alignment",
        "tools/kiem_suc_khoe_agent.py",
        "tools/verify_clinical_runtime_schema_hardening.py",
        # VÁ 17/09/2026 (cascade duong_goc): mốc cũ neo vào chuỗi ghép cứng
        # '"-m", "ruff", "check", "medical-ebm-automation"' — chuỗi đó mất khi bước 27 đổi
        # sang dùng _MEA_GOC_UV (duong_goc(), dò được cả bố cục sibling trên cloud). Đổi
        # mốc sang neo vào việc lệnh ruff CÒN GỌI ĐÚNG resolver, không phải chuỗi cứng cũ.
        '"-m", "ruff", "check", str(_MEA_GOC_UV)',
        "Lint repo sống",
    ]
    missing = _missing_markers(path, required)
    return {
        "name": "upgrade_verify_wiring",
        "status": "PASS" if not missing else "FAIL",
        "missing_markers": missing,
    }


def run_verification() -> dict[str, Any]:
    checks = [
        check_root_docs(),
        check_claude_md_budget(),
        check_tang_hai(),
        check_nhat_ky_su_co(),
        check_khoa_nguyen_tac(),
        check_nguyen_tac_ket_noi(),
        check_tac_vu_lich_trong_doctrine(),
        check_medical_docs(),
        check_tracked_contract_files(),
        check_agent_health(),
        check_agent_files_git_tracked(),
        check_upgrade_verify_wires_alignment(),
    ]
    # «NGOAI-PHAM-VI» (chỉ phát khi bản sao trần) không phải FAIL: phần kiểm được
    # vẫn kiểm đủ, phần thiếu nguyên liệu được NÓI RA thay vì đỏ giả (BH82/BH08).
    overall = ("PASS" if all(check["status"] in ("PASS", "NGOAI-PHAM-VI")
                             for check in checks) else "FAIL")
    return {
        "overall_status": overall,
        "checks": checks,
        "scope": "repo doctrine + Claude Code agent health contract; no clinical validation",
        "disclaimer": "Cần bác sĩ kiểm chứng.",
    }


def _configure_utf8_stdio() -> None:
    """In tiếng Việt ổn định trên console Windows (mặc định cp1252) — cùng khuôn
    `audit_ebm_system.configure_utf8_stdio()`. Thiếu bước này, dòng disclaimer
    tiếng Việt ở cuối `main()` ném `UnicodeEncodeError` DÙ MỌI check đã PASS —
    tool thoát mã khác 0 vì lỗi in ấn, không phải vì repo thật sự lệch (phát hiện
    16/09/2026 khi chạy trực tiếp trên Windows: 5/5 check PASS nhưng process
    crash ngay dòng in cuối cùng)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main() -> int:
    _configure_utf8_stdio()
    report = run_verification()
    print("Claude Code repo alignment:", report["overall_status"])
    for check in report["checks"]:
        print(f"- {check['status']}: {check['name']}")
        if "so_ky_tu" in check:
            print(f"  - {check['so_ky_tu']}/{check['ngan_sach']} ký tự")
        if check.get("missing_markers"):
            print(f"  - missing_markers: {check['missing_markers']}")
        if check.get("missing_files"):
            print(f"  - missing_files: {check['missing_files']}")
        if check.get("errors"):
            print(f"  - errors: {check['errors']}")
    print(report["disclaimer"])
    return 0 if report["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
