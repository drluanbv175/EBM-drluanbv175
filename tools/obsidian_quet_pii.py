#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BỘ QUÉT PII TẤT ĐỊNH TẠI BIÊN GHI VAULT OBSIDIAN — nhóm C, 12/12/2026.

Bác sĩ duyệt nâng cấp cổng EndNote · Obsidian, nguyên văn: «Làm cả A đến F» (12/12/2026 08:46).

VẤN ĐỀ: vault chỉ nhận nội dung dashboard ĐÃ qua cổng liêm chính (thượng nguồn) và chỉ chép các trường đã lọc — nhưng KHÔNG có phép
quét PII nào ngay trước khi ghi ghi chú vào vault (nay nằm trong OneDrive). Một dashboard lọt PII ở thượng nguồn sẽ đi thẳng vào vault.

LÀM GÌ: hàm THUẦN, tất định (chỉ regex, không mạng, không mô hình) quét MỖI ghi chú `.md` ngay trước khi ghi:
  • CCCD 12 số · CMND 9 số (số đứng riêng, không nằm trong định danh khác)
  • SĐT Việt Nam: 10 số `0[35789]x…` (cho phép dấu cách/chấm/gạch) hoặc `+84…`
  • email
  • «mã bệnh án» / «mã BN» / «số hồ sơ» / «số bệnh án» kèm giá trị
  • ngày sinh CÓ NHÃN («ngày sinh», «sinh ngày», «năm sinh», «DOB», «date of birth»)
LOẠI TRỪ ngữ cảnh định danh tài liệu trước khi khớp số: DOI, URL/đường dẫn tệp, PMID/PMCID, NCT, ISSN, ISBN, ISRCTN, EudraCT,
ChiCTR, liên kết wiki `[[…]]`, và khung YAML do hệ sinh (băm/khoá máy) — mục tiêu 0 báo nhầm với PMID/DOI.

KẾT QUẢ CHỈ NÊU LOẠI + số dòng, KHÔNG BAO GIỜ chép giá trị khớp (để chính báo cáo không thành chỗ lộ PII).

CỜ `EBM_VAULT_QUET_PII`
  • `bao` (MẶC ĐỊNH) — ghi chú dính PII vẫn xuất, nhưng LIỆT KÊ ở «01 Chỉ mục/Không xuất» + dòng báo của lượt sinh.
  • `chan` (CHỈ sau khi bác sĩ xem tỷ lệ báo nhầm) — ghi chú dính PII KHÔNG xuất (bản cũ trong vault bị gỡ như mọi tệp sinh
    mồ côi), liệt kê ở «Không xuất».
  • `tat` — không quét.
  Giá trị lạ ⇒ `bao` + báo cờ hỏng (KN-09).
  BỀN (13/12/2026): biến vắng ⇒ đọc khoá `quet_pii_che_do` trong lời khai vault `~/.ebm-obsidian-vault.json` — lượt nền launchd
  không thấy biến môi trường của shell. Chỉ bác sĩ ghi khoá:
  `python3 tools/obsidian_may_chu.py dat-che-do --nhom quet_pii --gia-tri chan --loi "<lời>" --ap-dung` (chạy khô mặc định).

HOÀN TÁC: `EBM_VAULT_QUET_PII=tat` (một lượt) hoặc đặt lại khoá lời khai. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

BIEN_CO = "EBM_VAULT_QUET_PII"
CHE_DO_HOP_LE = ("bao", "chan", "tat")
CHE_DO_MAC_DINH = "bao"
TEN_TEP_KHAI_VAULT = ".ebm-obsidian-vault.json"
KHOA_KHAI_CHE_DO = "quet_pii_che_do"
BIEN_DOC_KHAI = "EBM_VAULT_CHE_DO_TU_KHAI"     # =tat ⇒ không đọc lời khai (conftest ghim cho test) — cùng biến với nhóm A

NHAN_LOAI = {
    "cccd": "số CCCD (12 số)",
    "cmnd": "số CMND (9 số)",
    "sdt": "số điện thoại VN",
    "email": "địa chỉ email",
    "ma_benh_an": "mã bệnh án / mã BN / số hồ sơ",
    "ngay_sinh": "ngày sinh có nhãn",
}

# ── vùng LOẠI TRỪ: định danh tài liệu/khoá máy — thay bằng dấu cách cùng độ dài trước khi khớp số (giữ số dòng) ─────────
_LOAI_TRU = [
    re.compile(r"\[\[[^\]\n]*\]\]"),                                              # liên kết wiki [[PMID 123]] / [[…]]
    # DOI/URL được phép chứa cặp ngoặc tròn cân (DOI Lancet «S0140-6736(24)01234-5») — đo 12/12/2026: bản cũ dừng ở «(» ⇒ báo nhầm
    re.compile(r"\]\((?:[^()\n]|\([^()\n]*\))*\)"),                                # đích liên kết Markdown ](…)
    re.compile(r"(?:https?|file|ftp|obsidian)://(?:[^\s()<>\]|]|\([^\s()]*\))+", re.I),  # URL / file://
    re.compile(r"\b(?:doi:\s*)?10\.\d{4,9}/(?:[^\s|()\]>\"'`]|\([^\s()]*\))+", re.I),  # DOI
    re.compile(r"\bPMC\s?\d{4,9}\b", re.I),
    re.compile(r"\bPMID\b[^\S\n]*[:#]?[^\S\n]*\d{1,9}", re.I),
    re.compile(r"\bNCT\s?\d{8}\b", re.I),
    re.compile(r"\bISRCTN\s?\d{6,9}\b", re.I),
    re.compile(r"\bChiCTR[-\w]*\d+", re.I),
    re.compile(r"\b(?:EudraCT|CTIS)[^\S\n]*(?:No\.?|number|số)?[^\S\n]*[:#]?[^\S\n]*\d{4}-\d{6}-\d{2}", re.I),
    re.compile(r"\bISSN[^\S\n]*[:#]?[^\S\n]*\d{4}-?\d{3}[\dX]", re.I),
    re.compile(r"\bISBN(?:-1[03])?[^\S\n]*[:#]?[^\S\n]*(?:97[89][-\s]?)?[\d][\d\s-]{8,15}[\dX]", re.I),
    re.compile(r"\b(?:WOS|Scopus|EID|Embase|Accession(?: Number)?)[^\S\n]*[:#]?[^\S\n]*[\w.-]*\d[\w.-]*", re.I),
    re.compile(r"`[^`\n]*`"),                                                     # mã/tên tệp trong dấu `…`
    # mã tài trợ/dự án/giải thưởng (đo 12/12/2026 trên 3108 ghi chú vault thật: 2 báo nhầm «CMND» đều là mã tài trợ 9 số —
    # DFG và thoả thuận tài trợ EU) — bỏ số đứng sau từ khoá tài trợ trong vòng 40 ký tự cùng dòng
    re.compile(r"(?i)(?:tài\s+trợ|grant|funding|funded|agreement|award|DFG|NIHR?|ERC|Horizon|dự\s+án|project|quỹ|fund)"
               r"[^\n]{0,40}?\d[\d\s-]{7,}\d"),
]
# khoá YAML do hệ sinh mang băm/khoá máy (không phải nội dung người đọc) — bỏ cả dòng khi nằm trong khung YAML đầu tệp
_YAML_KHOA_MAY = re.compile(r"^(?:[\w-]*(?:sha|bam|hash|van_tay|khoa|ma|id|pmid|doi|nct)[\w-]*):", re.I)

# ── mẫu PII ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
_SO_RIENG = r"(?<![\w.,/:#-]){}(?![\w.,/-])"
MAU = {
    "cccd": re.compile(_SO_RIENG.format(r"\d{12}")),
    "cmnd": re.compile(_SO_RIENG.format(r"\d{9}")),
    "sdt": re.compile(r"(?<![\w+.,/-])(?:\+84[ .-]?[35789](?:[ .-]?\d){8}|0[35789]\d(?:[ .-]?\d){7})(?![\w.,/-]?\d)"),
    "email": re.compile(r"(?<![\w.%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"),
    "ma_benh_an": re.compile(r"(?i)\b(?:mã\s+bệnh\s+án|mã\s+BN|số\s+hồ\s+sơ|số\s+bệnh\s+án|mã\s+hồ\s+sơ)\s*[:：#.]?\s*[A-Z0-9][A-Z0-9./-]{2,}"),
    "ngay_sinh": re.compile(r"(?i)\b(?:ngày\s+sinh|sinh\s+ngày|năm\s+sinh|DOB|date\s+of\s+birth)\s*[:：]?\s*"
                            r"(?:\d{1,2}[/.-]\d{1,2}[/.-](?:19|20)?\d{2}|(?:19|20)\d{2})\b"),
}


def doc_che_do_chi_tiet(env: dict | None = None, home: Path | None = None) -> tuple[str, str, str]:
    """(chế độ, lỗi cờ, nguồn). Biến `EBM_VAULT_QUET_PII` → khoá `quet_pii_che_do` của lời khai vault → `bao`.
    Nguồn ∈ {"bien_moi_truong", "loi_khai_vault", "mac_dinh"}. Giá trị lạ ⇒ `bao` + lời báo cờ hỏng (KN-09).
    Lời khai chỉ ĐỌC; `EBM_VAULT_CHE_DO_TU_KHAI=tat` và không truyền `home` ⇒ bỏ đọc lời khai (rào kiểm thử)."""
    e = os.environ if env is None else env
    v = str(e.get(BIEN_CO) or "").strip().lower()
    if v:
        if v in CHE_DO_HOP_LE:
            return v, "", "bien_moi_truong"
        return CHE_DO_MAC_DINH, "cờ %s=%r không hợp lệ (chỉ nhận %s) — coi như «bao»" % (
            BIEN_CO, v, "/".join(CHE_DO_HOP_LE)), "bien_moi_truong"
    if home is None and str(os.environ.get(BIEN_DOC_KHAI) or "").strip().lower() == "tat":
        return CHE_DO_MAC_DINH, "", "mac_dinh"
    try:
        khai = json.loads(((Path(home) if home is not None else Path.home()) / TEN_TEP_KHAI_VAULT).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return CHE_DO_MAC_DINH, "", "mac_dinh"
    if not isinstance(khai, dict) or khai.get(KHOA_KHAI_CHE_DO) is None:
        return CHE_DO_MAC_DINH, "", "mac_dinh"
    gk = khai.get(KHOA_KHAI_CHE_DO)
    g = gk.strip().lower() if isinstance(gk, str) else ""
    if g in CHE_DO_HOP_LE:
        return g, "", "loi_khai_vault"
    return CHE_DO_MAC_DINH, "khoá %r trong %s = %r không hợp lệ (chỉ nhận %s) — coi như «bao»" % (
        KHOA_KHAI_CHE_DO, TEN_TEP_KHAI_VAULT, gk, "/".join(CHE_DO_HOP_LE)), "loi_khai_vault"


def doc_che_do(env: dict | None = None, home: Path | None = None) -> tuple[str, str]:
    """(chế độ, lỗi cờ). Biến môi trường → lời khai vault → `bao`; giá trị lạ ⇒ `bao` + lời báo cờ hỏng."""
    che_do, loi, _ = doc_che_do_chi_tiet(env, home)
    return che_do, loi


def _xoa_vung(van: str) -> str:
    """Thay mọi vùng loại trừ bằng dấu cách CÙNG độ dài (giữ nguyên vị trí và số dòng)."""
    for r in _LOAI_TRU:
        van = r.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), van)
    return van


def _bo_khung_yaml_may(van: str) -> str:
    """Trong khung YAML đầu tệp (`---` … `---`), xoá giá trị của khoá máy (băm, mã, định danh) — giữ số dòng."""
    if not van.startswith("---\n"):
        return van
    het = van.find("\n---", 4)
    if het < 0:
        return van
    dau = van[:het].split("\n")
    for i, d in enumerate(dau):
        if i and _YAML_KHOA_MAY.match(d):
            dau[i] = " " * len(d)
    return "\n".join(dau) + van[het:]


def quet(van: str) -> list[dict]:
    """Quét MỘT văn bản. Trả [{"loai", "dong"}] sắp theo (dòng, loại) — KHÔNG có giá trị khớp. Hàm thuần."""
    if not van:
        return []
    sach = _xoa_vung(_bo_khung_yaml_may(van))
    ra: list[dict] = []
    da: set = set()
    for loai, r in MAU.items():
        for m in r.finditer(sach):
            if loai == "cmnd" and len(re.sub(r"\D", "", m.group(0))) != 9:
                continue
            dong = sach.count("\n", 0, m.start()) + 1
            k = (dong, loai)
            if k not in da:
                da.add(k)
                ra.append({"loai": loai, "dong": dong})
    ra.sort(key=lambda x: (x["dong"], x["loai"]))
    return ra


def quet_ban(ban: dict[str, str], bo_qua: set | None = None) -> dict[str, list[dict]]:
    """Quét mọi ghi chú `.md` của một bản vault {đường dẫn: văn bản}. Trả {đường dẫn: phát hiện} CHỈ cho ghi chú dính PII."""
    bo_qua = bo_qua or set()
    ra: dict[str, list[dict]] = {}
    for rel in sorted(ban):
        if not rel.endswith(".md") or rel in bo_qua:
            continue
        f = quet(ban[rel])
        if f:
            ra[rel] = f
    return ra


def tom_loai(phat_hien: list[dict]) -> str:
    """«số điện thoại VN (dòng 12, 40) · email (dòng 7)» — chỉ loại + số dòng."""
    theo: dict[str, list[int]] = {}
    for x in phat_hien:
        theo.setdefault(x["loai"], []).append(x["dong"])
    return " · ".join("%s (dòng %s)" % (NHAN_LOAI.get(k, k), ", ".join(str(d) for d in sorted(v)[:5]) + ("…" if len(v) > 5 else ""))
                      for k, v in sorted(theo.items()))


def dong_chi_muc(ket_qua: dict[str, list[dict]] | None, che_do: str) -> list[str]:
    """Khối Markdown cho «Không xuất»: ghi chú dính PII (chỉ LOẠI + số dòng, không giá trị). None ⇒ ⚪ không quét được."""
    tieu = "## Ghi chú nghi chứa PII (bộ quét tại biên ghi vault)"
    if che_do == "chan":
        mo = "Chế độ CHẶN: các ghi chú dưới đây KHÔNG được xuất sang vault."
    else:
        mo = ("Chế độ BÁO (mặc định): các ghi chú dưới đây VẪN được xuất — danh sách để bác sĩ xem tỷ lệ báo nhầm trước khi chuyển sang "
              "chặn (`EBM_VAULT_QUET_PII=chan`).")
    L = ["", tieu, "", mo + " Chỉ nêu LOẠI và số dòng, không chép giá trị. Sửa tại nguồn (dashboard), không sửa ở vault.", ""]
    if ket_qua is None:
        return L + ["⚪ Lượt này không quét được PII — KHÔNG có nghĩa là không có."]
    if not ket_qua:
        return L + ["Không ghi chú nào khớp mẫu PII.", ""]
    L.append("| Ghi chú | Loại nghi PII |")
    L.append("|---|---|")
    for rel in sorted(ket_qua):
        L.append("| `%s` | %s |" % (rel.replace("|", "\\|"), tom_loai(ket_qua[rel])))
    return L
