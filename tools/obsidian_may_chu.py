#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MÁY CHỦ GHI VAULT + NHẬN DIỆN BẢN XUNG ĐỘT ONEDRIVE — nhóm A, 12/12/2026.

Bác sĩ duyệt nâng cấp cổng EndNote · Obsidian, nguyên văn: «Làm cả A đến F» (12/12/2026 08:46). Nhóm A là ưu tiên 1, làm TRƯỚC
nhịp nền (nhóm B) vì nhịp nền chỉ được bật khi biết CHẮC máy nào được ghi vault.

VẤN ĐỀ (đo 12/12/2026)
  • Vault Obsidian nằm TRONG OneDrive (bác sĩ khai ở `~/.ebm-obsidian-vault.json`, 02/12/2026) ⇒ mọi máy đồng bộ OneDrive đều thấy
    cùng một thư mục. Khoá chống chạy song song của `xuat_obsidian.py` (`~/.claude/ebm-khoa/obsidian-ban-sao.khoa`) là khoá CỤC BỘ
    từng máy: hai máy cùng ghi ⇒ OneDrive sinh bản xung đột hoặc bật hộp «Remove».
  • Chưa có mã nào nhận diện tệp xung đột OneDrive trong vault. Đo thật 12/12: 3166 tệp, 1 bản xung đột
    (`.obsidian/workspace-<Tên máy>.json`).

LÀM GÌ
  1. Tệp đánh dấu máy chủ `.ebm-vault-may-chu.json` ở GỐC vault (tệp ẩn — Obsidian không đánh chỉ mục, không thuộc manifest nên
     `xuat_obsidian.py` không bao giờ ghi đè/xoá): tên máy · mã máy (BĂM của mã phần cứng, không chép mã gốc) · ngày · lời bác sĩ
     nguyên văn. Chỉ tạo bằng `python3 tools/obsidian_may_chu.py khai --loi "<lời bác sĩ>" --ap-dung` (chạy khô mặc định).
  2. Máy KHÁC máy chủ ⇒ mọi lượt ghi vault hạ xuống CHẠY KHÔ và báo (không ghi một byte). Không có tệp đánh dấu ⇒ giữ hành vi cũ,
     kèm cảnh báo (chỉ khi vault nằm ở cây dùng chung — vault cục bộ `~/Obsidian-EBM` mỗi máy tự sinh, không cần máy chủ).
  3. Quét bản xung đột (`<tên>-<Tên máy>.<đuôi>`, `<tên> 2.md`, `<tên> (1).md`…): CHỈ LIỆT KÊ (trang «01 Chỉ mục/Không xuất» +
     hòm việc). KHÔNG xoá, KHÔNG đổi tên, KHÔNG đọc nội dung — gộp hay bỏ bản nào là việc của bác sĩ.

CỜ `EBM_VAULT_MAY_CHU`
  • `bao` (MẶC ĐỊNH) — máy lạ: hạ xuống chạy khô, mã thoát bình thường; chưa khai máy chủ: vẫn ghi như cũ + cảnh báo.
  • `chan` (CHỈ khi bác sĩ duyệt) — máy lạ: chạy khô và mã thoát 3 (lỗi lộ ra); chưa khai máy chủ ở vault dùng chung: KHÔNG ghi.
  • `tat` — bỏ hẳn phép xét máy chủ (hành vi trước 12/12). Quét bản xung đột vẫn chạy (chỉ đọc).
  Giá trị lạ ⇒ coi như `bao` và BÁO «cờ hỏng» (KN-09: cấu hình hỏng báo hỏng, không im lặng).
  Tệp đánh dấu hỏng/sai khuôn ⇒ KHÔNG ghi (đóng theo mặc định) và báo «hỏng».

HOÀN TÁC
  `EBM_VAULT_MAY_CHU=tat` hoặc xoá tệp `.ebm-vault-may-chu.json` ở gốc vault. Không đổi dữ liệu vault nào.

RANH GIỚI: chỉ ĐỌC vault (trừ lệnh `khai --ap-dung` ghi đúng MỘT tệp đánh dấu); không gọi mạng; chạy macOS lẫn Windows (`Path`,
UTF-8, mã máy đọc theo nền tảng, rào lỗi). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TEN_TEP = ".ebm-vault-may-chu.json"
SCHEMA = "ebm.vault_may_chu/1"
BIEN_CO = "EBM_VAULT_MAY_CHU"
CHE_DO_HOP_LE = ("bao", "chan", "tat")
CHE_DO_MAC_DINH = "bao"
BIEN_TEN_MAY_KHAC = "EBM_VAULT_TEN_MAY_KHAC"       # tên máy khác (phân tách bằng dấu phẩy) để nhận bản xung đột <tên>-<Tên máy>
# Thư mục KHÔNG quét bản xung đột: bản sửa tay do hệ tự lưu (đuôi .bak, tên có dấu thời gian) và thùng rác của Obsidian.
BO_QUA_THU_MUC = {"_ban-sua-tay", ".trash", ".git"}
SO_TOI_DA_LIET_KE = 200

# `<gốc> 2.md`, `<gốc> 12.json` — bản sao OneDrive/Finder đánh số sau dấu cách
R_SO = re.compile(r"^(?P<goc>.+) (?P<so>\d{1,3})(?P<duoi>\.[^.\s]+)$")
# `<gốc> (1).md`, `<gốc>(2).md`
R_NGOAC = re.compile(r"^(?P<goc>.+?) ?\((?P<so>\d{1,3})\)(?P<duoi>\.[^.\s]+)$")
# Phần SAU gạch nối của `<gốc>-<TÊN MÁY LẠ>[-N].json` — OneDrive gắn tên máy KHÁC mà máy này chưa biết (13/12/2026: bộ nhận diện
# bỏ sót `.obsidian/workspace-C010000PK16BSL.json` vì C010000PK16BSL không có trong `ten_may_biet`). Khuôn tên máy Windows/NetBIOS:
# chữ HOA + số (+ gạch nối), 5–15 ký tự, có ít nhất MỘT chữ số và MỘT chữ cái — tên thường («COPD-GOLD», «a-b», «ESC-2024») không
# khớp. Vẫn đòi tệp gốc cùng thư mục tồn tại như mọi khuôn khác (`quet_xung_dot`).
R_DUOI_MAY_LA = re.compile(r"^(?=[A-Z0-9-]*\d)(?=[A-Z0-9-]*[A-Z])[A-Z0-9][A-Z0-9-]{4,14}(?:-\d{1,3})?(?P<duoi>\.[^.\s]+)$")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def sha16(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


# ── nhận diện máy ───────────────────────────────────────────────────────────────────────────────────────────────────────
def _chay(lenh: list[str]) -> str:
    try:
        r = subprocess.run(lenh, capture_output=True, text=True, timeout=10, encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def ten_may() -> str:
    """Tên máy người đọc được: `EBM_TEN_MAY` (kiểm thử) → macOS `scutil --get ComputerName` (đúng tên OneDrive gắn vào bản xung
    đột) → Windows `COMPUTERNAME` → `platform.node()`."""
    env = os.environ.get("EBM_TEN_MAY")
    if env:
        return nfc(env.strip())
    if sys.platform == "darwin":
        t = _chay(["scutil", "--get", "ComputerName"])
        if t:
            return nfc(t)
    if os.name == "nt" and os.environ.get("COMPUTERNAME"):
        return nfc(os.environ["COMPUTERNAME"])
    return nfc(platform.node() or "")


def _ma_phan_cung() -> str:
    """Mã phần cứng gốc (không bao giờ ghi ra ngoài — chỉ băm): macOS IOPlatformUUID · Windows MachineGuid · Linux machine-id."""
    if sys.platform == "darwin":
        m = re.search(r'"IOPlatformUUID"\s*=\s*"([^"]+)"', _chay(["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"]))
        if m:
            return m.group(1)
    if os.name == "nt":
        try:
            import winreg  # noqa: PLC0415 — chỉ có trên Windows
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as k:
                return str(winreg.QueryValueEx(k, "MachineGuid")[0])
        except (ImportError, OSError):
            return ""
    for p in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
        try:
            t = Path(p).read_text(encoding="utf-8").strip()
        except OSError:
            continue
        if t:
            return t
    return ""


def ma_may() -> str:
    """Mã máy ỔN ĐỊNH đã băm (16 hex): `EBM_MA_MAY` (kiểm thử) → băm mã phần cứng → "" (không đo được ⇒ chỉ so theo tên máy)."""
    env = os.environ.get("EBM_MA_MAY")
    if env:
        return env.strip()
    goc = _ma_phan_cung()
    return sha16("ebm-may:" + goc) if goc else ""


# ── cờ + tệp đánh dấu ───────────────────────────────────────────────────────────────────────────────────────────────────
def doc_che_do(env: dict | None = None) -> tuple[str, str]:
    """(chế độ, lỗi cờ). Vắng ⇒ `bao`; giá trị lạ ⇒ `bao` + lời báo cờ hỏng (không im lặng)."""
    e = os.environ if env is None else env
    v = str(e.get(BIEN_CO) or "").strip().lower()
    if not v:
        return CHE_DO_MAC_DINH, ""
    if v in CHE_DO_HOP_LE:
        return v, ""
    return CHE_DO_MAC_DINH, "cờ %s=%r không hợp lệ (chỉ nhận %s) — coi như «bao»" % (BIEN_CO, v, "/".join(CHE_DO_HOP_LE))


def doc_dau(vault: Path) -> tuple[dict | None, str]:
    """(tệp đánh dấu, lỗi). Không có tệp ⇒ (None, ""). Có mà hỏng/sai khuôn ⇒ (None, lý do) — người gọi phải coi là HỎNG."""
    p = Path(vault) / TEN_TEP
    if not p.exists():
        return None, ""
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, "không đọc được %s (%s)" % (TEN_TEP, type(e).__name__)
    if not isinstance(d, dict) or d.get("schema") != SCHEMA:
        return None, "%s sai khuôn (cần schema %s)" % (TEN_TEP, SCHEMA)
    if not str(d.get("ten_may") or "").strip() and not str(d.get("ma_may") or "").strip():
        return None, "%s thiếu cả tên máy lẫn mã máy" % TEN_TEP
    if not str(d.get("loi_bac_si") or "").strip():
        return None, "%s thiếu lời bác sĩ" % TEN_TEP
    return d, ""


def cung_may(dau: dict, ten: str, ma: str) -> bool:
    """Máy này có phải máy chủ? Có mã máy ở CẢ hai phía ⇒ so mã (đổi tên máy vẫn đúng); thiếu ⇒ so tên (NFC, không phân biệt hoa)."""
    ma_dau = str(dau.get("ma_may") or "").strip()
    if ma_dau and ma:
        return ma_dau == ma
    ten_dau = nfc(str(dau.get("ten_may") or "")).strip().casefold()
    return bool(ten_dau) and ten_dau == nfc(ten).strip().casefold()


@dataclass
class KetQua:
    """Phán quyết cho MỘT lượt: được ghi vault không, vì sao, và nói gì với bác sĩ."""
    che_do: str
    trang_thai: str                 # tat · khong_can · chua_khai · may_chu · may_la · hong
    duoc_ghi: bool
    chan: bool                      # True ⇒ lượt phải trả mã 3 (chế độ chặn, hoặc tệp đánh dấu hỏng)
    thong_diep: str = ""
    may_chu: dict | None = None
    loi_co: str = ""
    may_nay: dict = field(default_factory=dict)


def xet(vault: Path, dung_chung: bool, env: dict | None = None, ten: str | None = None, ma: str | None = None) -> KetQua:
    """Phán quyết máy chủ cho vault. `dung_chung` = vault nằm ở cây đồng bộ dùng chung giữa các máy (OneDrive…).
    Hàm THUẦN theo đầu vào (tên/mã máy truyền vào được để kiểm thử hai máy)."""
    che_do, loi_co = doc_che_do(env)
    ten = ten_may() if ten is None else nfc(ten)
    ma = ma_may() if ma is None else ma
    may_nay = {"ten_may": ten, "ma_may": ma}
    if che_do == "tat":
        return KetQua(che_do, "tat", True, False, "", None, loi_co, may_nay)
    dau, loi = doc_dau(vault)
    if loi:
        return KetQua(che_do, "hong", False, True,
                      "✗ Máy chủ ghi vault: %s — KHÔNG ghi vault (đóng theo mặc định). Sửa/xoá tệp đánh dấu ở gốc vault rồi chạy lại." % loi,
                      None, loi_co, may_nay)
    if dau is None:
        if not dung_chung:
            return KetQua(che_do, "khong_can", True, False, "", None, loi_co, may_nay)
        if che_do == "chan":
            return KetQua(che_do, "chua_khai", False, True,
                          "✗ Vault ở cây dùng chung mà CHƯA khai máy chủ ghi (chế độ chặn) — không ghi. Khai: "
                          "python3 tools/obsidian_may_chu.py khai --loi \"<lời bác sĩ>\" --ap-dung", None, loi_co, may_nay)
        return KetQua(che_do, "chua_khai", True, False,
                      "⚠ Vault ở cây dùng chung (OneDrive) nhưng CHƯA khai máy chủ ghi — vẫn ghi như cũ; máy khác cùng ghi sẽ sinh bản "
                      "xung đột. Khai: python3 tools/obsidian_may_chu.py khai --loi \"<lời bác sĩ>\" --ap-dung", None, loi_co, may_nay)
    if cung_may(dau, ten, ma):
        return KetQua(che_do, "may_chu", True, False, "", dau, loi_co, may_nay)
    chu = "%s (khai %s)" % (dau.get("ten_may") or dau.get("ma_may"), dau.get("ngay") or "?")
    if che_do == "chan":
        return KetQua(che_do, "may_la", False, True,
                      "✗ Máy này (%s) KHÔNG phải máy chủ ghi vault — máy chủ: %s. Chỉ chạy khô (chế độ chặn ⇒ mã 3)." % (ten or "?", chu),
                      dau, loi_co, may_nay)
    return KetQua(che_do, "may_la", False, False,
                  "⚠ Máy này (%s) KHÔNG phải máy chủ ghi vault — máy chủ: %s. Chỉ chạy khô và báo, không ghi." % (ten or "?", chu),
                  dau, loi_co, may_nay)


def lap_dau(ten: str, ma: str, loi: str, ngay: dt.date) -> dict:
    return {"schema": SCHEMA, "ten_may": nfc(ten), "ma_may": ma, "ngay": ngay.isoformat(), "loi_bac_si": nfc(loi).strip(),
            "ghi_chu": ("Máy chủ ghi vault Obsidian (tools/obsidian_may_chu.py). Máy khác chỉ chạy khô. Hoàn tác: xoá tệp này "
                        "hoặc đặt EBM_VAULT_MAY_CHU=tat.")}


def khai(vault: Path, loi: str, ap_dung: bool, ngay: dt.date | None = None, ten: str | None = None,
         ma: str | None = None) -> tuple[int, str]:
    """Khai máy NÀY là máy chủ ghi vault. Chạy khô mặc định. Đã có máy chủ KHÁC ⇒ từ chối (đổi máy chủ: bác sĩ xoá tệp cũ trước).
    Lời bác sĩ bắt buộc (nguyên văn). Trả (mã thoát, thông điệp)."""
    loi = nfc(loi or "").strip()
    if len(loi) < 5:
        return 2, "✗ Cần lời bác sĩ NGUYÊN VĂN (--loi \"…\") — máy không tự khai máy chủ."
    if not Path(vault).is_dir():
        return 2, "✗ Không có thư mục vault %s" % vault
    ten = ten_may() if ten is None else nfc(ten)
    ma = ma_may() if ma is None else ma
    if not ten and not ma:
        return 3, "⚪ Không đo được tên lẫn mã máy này — không khai."
    dau, hong = doc_dau(vault)
    if hong:
        return 3, "✗ Tệp đánh dấu hiện có HỎNG (%s) — bác sĩ xem/xoá tay rồi khai lại; máy không ghi đè." % hong
    if dau is not None and not cung_may(dau, ten, ma):
        return 3, "✗ Vault đã có máy chủ KHÁC: %s (khai %s). Đổi máy chủ: bác sĩ xoá %s ở gốc vault rồi khai lại." % (
            dau.get("ten_may") or dau.get("ma_may"), dau.get("ngay") or "?", TEN_TEP)
    moi = lap_dau(ten, ma, loi, ngay or dt.date.today())
    if dau is not None and {k: dau.get(k) for k in ("ten_may", "ma_may", "loi_bac_si")} == {k: moi[k] for k in ("ten_may", "ma_may", "loi_bac_si")}:
        return 0, "✓ Máy này (%s) đã là máy chủ ghi vault — không đổi gì." % ten
    if not ap_dung:
        return 0, "CHẠY KHÔ: SẼ ghi %s/%s — máy chủ: %s · lời: «%s». Thêm --ap-dung để ghi." % (vault, TEN_TEP, ten, loi[:120])
    p = Path(vault) / TEN_TEP
    tam = p.with_name(p.name + ".tmp")
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(moi, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    os.replace(tam, p)
    return 0, "✓ Đã khai máy chủ ghi vault: %s (%s)." % (ten, p)


# ── bản xung đột OneDrive ───────────────────────────────────────────────────────────────────────────────────────────────
def ten_may_biet(dau: dict | None = None, env: dict | None = None, ten: str | None = None) -> list[str]:
    """Tên máy dùng để nhận đuôi `-<Tên máy>`: máy này · máy chủ trong tệp đánh dấu · `EBM_VAULT_TEN_MAY_KHAC`."""
    e = os.environ if env is None else env
    ds = [ten_may() if ten is None else ten]
    if dau:
        ds.append(str(dau.get("ten_may") or ""))
    ds.extend(str(e.get(BIEN_TEN_MAY_KHAC) or "").split(","))
    ra: list[str] = []
    for t in ds:
        t = nfc(t).strip()
        if t and t not in ra:
            ra.append(t)
    return ra


def _goc_cua(ten: str, may: list[str]) -> list[tuple[str, str]]:
    """Các (tên gốc, kiểu) mà `ten` có thể là bản xung đột của nó."""
    ra: list[tuple[str, str]] = []
    m = R_SO.match(ten)
    if m:
        ra.append((m.group("goc") + m.group("duoi"), "so"))
    m = R_NGOAC.match(ten)
    if m:
        ra.append((m.group("goc") + m.group("duoi"), "ngoac"))
    for t in may:
        m = re.match(r"^(?P<goc>.+)-%s(?:-\d{1,3})?(?P<duoi>\.[^.\s]+)?$" % re.escape(t), ten, flags=re.IGNORECASE)
        if m:
            ra.append((m.group("goc") + (m.group("duoi") or ""), "may"))
    # máy LẠ: thử mọi điểm cắt gạch nối từ trái sang (tên gốc có thể chứa gạch nối) — `quet_xung_dot` chỉ nhận khi tệp gốc tồn tại
    for i, ch in enumerate(ten):
        if ch != "-" or i == 0:
            continue
        m = R_DUOI_MAY_LA.match(ten[i + 1:])
        if m:
            ra.append((ten[:i] + m.group("duoi"), "may_la"))
    return ra


def quet_xung_dot(vault: Path, may: list[str], bo_qua: set | None = None) -> list[dict]:
    """Liệt kê bản xung đột OneDrive trong vault: tên khớp một khuôn xung đột VÀ tệp gốc cùng thư mục tồn tại. Tệp thuộc manifest
    (`bo_qua`, đường dẫn tương đối) không bao giờ là bản xung đột. Chỉ ĐỌC tên tệp — không mở, không xoá, không đổi tên.
    Trả [{"rel", "goc", "kieu"}] sắp theo `rel` (tất định)."""
    vault = Path(vault)
    bo_qua = {nfc(x) for x in (bo_qua or set())}
    ra: list[dict] = []
    if not vault.is_dir():
        return ra
    for thu_muc, cac_dir, cac_tep in os.walk(vault):
        cac_dir[:] = sorted(d for d in cac_dir if d not in BO_QUA_THU_MUC)
        co = {nfc(t) for t in cac_tep}
        rel_dir = Path(thu_muc).relative_to(vault)
        for t in sorted(cac_tep):
            tn = nfc(t)
            if tn.endswith(".tmp") or tn == TEN_TEP:
                continue
            rel = nfc((rel_dir / t).as_posix()) if str(rel_dir) != "." else tn
            if rel in bo_qua:
                continue
            for goc, kieu in _goc_cua(tn, may):
                if goc != tn and goc in co:
                    rel_goc = nfc((rel_dir / goc).as_posix()) if str(rel_dir) != "." else goc
                    ra.append({"rel": rel, "goc": rel_goc, "kieu": kieu})
                    break
    ra.sort(key=lambda x: x["rel"])
    return ra


NHAN_KIEU = {"may": "đuôi tên máy", "may_la": "đuôi tên máy lạ", "so": "đánh số", "ngoac": "số trong ngoặc"}


def dong_chi_muc(xung_dot: list[dict] | None) -> list[str]:
    """Khối Markdown cho trang «Không xuất»: bản xung đột OneDrive (KHÔNG xoá, KHÔNG đổi tên). None ⇒ không quét được ⇒ ⚪."""
    L = ["", "## Bản xung đột OneDrive trong vault", "",
         "Tệp có tên kiểu bản xung đột (`<tên>-<Tên máy>`, `<tên> 2`, `<tên> (1)`) nằm cạnh tệp gốc. Hệ CHỈ LIỆT KÊ — không xoá, "
         "không đổi tên, không đọc nội dung; gộp hay bỏ bản nào là việc của bác sĩ (mở hai tệp cạnh nhau trong Obsidian để so).", ""]
    if xung_dot is None:
        return L + ["⚪ Lượt này không quét được bản xung đột — KHÔNG có nghĩa là không có."]
    if not xung_dot:
        return L + ["Không thấy bản xung đột nào."]
    L.append("| Bản xung đột | Tệp gốc | Kiểu |")
    L.append("|---|---|---|")
    for x in xung_dot[:SO_TOI_DA_LIET_KE]:
        L.append("| `%s` | `%s` | %s |" % (x["rel"].replace("|", "\\|"), x["goc"].replace("|", "\\|"), NHAN_KIEU.get(x["kieu"], x["kieu"])))
    if len(xung_dot) > SO_TOI_DA_LIET_KE:
        L.append("")
        L.append("… và %d tệp nữa (chạy `python3 tools/obsidian_may_chu.py kiem` để xem đủ)." % (len(xung_dot) - SO_TOI_DA_LIET_KE))
    return L


# ── dòng lệnh ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def _nap_xuat():
    import importlib.util  # noqa: PLC0415
    sp = importlib.util.spec_from_file_location("_xuat_obsidian_mc", str(Path(__file__).with_name("xuat_obsidian.py")))
    m = importlib.util.module_from_spec(sp)
    sys.modules["_xuat_obsidian_mc"] = m
    sp.loader.exec_module(m)
    return m


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Máy chủ ghi vault Obsidian + bản xung đột OneDrive (xem docstring).")
    ap.add_argument("lenh", choices=("kiem", "khai"), help="kiem = trạng thái + bản xung đột (chỉ đọc) · khai = khai máy này là máy chủ")
    ap.add_argument("--vault", default=None, help="thư mục vault (mặc định như xuat_obsidian.py)")
    ap.add_argument("--loi", default="", help="lời bác sĩ NGUYÊN VĂN (bắt buộc với khai)")
    ap.add_argument("--ap-dung", action="store_true", help="khai: THẬT SỰ ghi tệp đánh dấu (mặc định chạy khô)")
    a = ap.parse_args(argv)
    X = _nap_xuat()
    vault = Path(a.vault).expanduser() if a.vault else X.vault_mac_dinh()
    if a.lenh == "khai":
        rc, tb = khai(vault, a.loi, a.ap_dung)
        print(tb)
        print("Cần bác sĩ kiểm chứng.")
        return rc
    if not vault.is_dir():
        print("⚪ Không có vault %s — không có gì để kiểm." % vault)
        return 0
    kq = xet(vault, X.vault_dung_chung(vault))
    dau = kq.may_chu
    print("Vault: %s" % vault)
    print("Máy này: %s · chế độ %s=%s%s" % (kq.may_nay.get("ten_may") or "?", BIEN_CO, kq.che_do,
                                          (" · ⚠ " + kq.loi_co) if kq.loi_co else ""))
    nhan = {"tat": "TẮT phép xét máy chủ", "khong_can": "vault cục bộ — không cần máy chủ", "chua_khai": "CHƯA khai máy chủ",
            "may_chu": "máy này LÀ máy chủ ghi", "may_la": "máy này KHÔNG phải máy chủ ⇒ chỉ chạy khô", "hong": "tệp đánh dấu HỎNG"}
    print("Trạng thái: %s%s" % (nhan.get(kq.trang_thai, kq.trang_thai),
                                (" · máy chủ %s (khai %s)" % (dau.get("ten_may"), dau.get("ngay"))) if dau else ""))
    if kq.thong_diep:
        print(kq.thong_diep)
    mf = X.doc_manifest(vault)
    xd = quet_xung_dot(vault, ten_may_biet(dau), set((mf.get("tep") or {}).keys()))
    print("Bản xung đột OneDrive: %d (chỉ liệt kê — không xoá, không đổi tên)" % len(xd))
    for x in xd:
        print("  • %s  ← gốc %s  [%s]" % (x["rel"], x["goc"], NHAN_KIEU.get(x["kieu"], x["kieu"])))
    print("Cần bác sĩ kiểm chứng.")
    return 3 if kq.chan else 0


if __name__ == "__main__":
    raise SystemExit(main())
