#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nguyên tắc chuẩn mực cho KẾT NỐI NGOÀI — EndNote · Obsidian (02/12/2026).

VÌ SAO CÓ. Bác sĩ 02/12/2026, nguyên văn: «Hãy xây dựng nguyên tắc chuẩn mực cho các kết nối Endnote,Obsidian ,đảm bảo
sự tự động tốt nhất và tuân theo các nguyên tắc của hệ thống». Trước đó luật của hai kết nối nằm rải trong tầng 2 (§6.2
EndNote, §6.5 Obsidian) và sáu chốt bài học (BH165/167/169/170/177/186): đúng từng chỗ nhưng KHÔNG có chuẩn chung, nên
không thể trả lời «kết nối X đã đạt chuẩn tự động chưa» bằng phép đo — chỉ bằng ấn tượng. Phép đo ngày 02/12 cho thấy
đúng cái hở đó: bản sao Obsidian cũ ~8 giờ trong một phiên dài mà không đường tự động nào chạy.

NGUỒN SỰ THẬT, tách đôi có chủ ý:
  .claude/rules/chung-cu-chi-tiet.md §6.6   CHỮ của 12 nguyên tắc KN-01…KN-12 — phần bác sĩ duyệt và khoá (KNT-07).
  sync/nguyen-tac-ket-noi.json              ma trận «nguyên tắc × kết nối» → chốt nào gác từng ô; số đo, ô CHƯA ĐẠT, ô
                                            CHƯA ĐO. Thêm chốt cho chặt hơn không cần duyệt lại chữ.

Mỗi ô nguyên tắc × kết nối có đúng MỘT trong bốn trạng thái, KHÔNG trộn nghĩa:
  ✅ DAT          có chốt thật gác, không còn phần nào khai thiếu.
  🟠 CHUA_DAT     chuẩn chưa đạt và việc lấp thuộc thẩm quyền bác sĩ (`cho` = mã TQ-xx thật trong danh mục đóng). Điều
                  kiện thiếu phải TỰ KIỂM được (`con_thieu`): khi điều kiện được lấp mà ô vẫn khai thiếu ⇒ 🔴
                  «khẳng định cũ» — chuẩn không được sống bằng một câu nói đã hết đúng.
  ⚪ CHUA_DO      có chốt nhưng còn phần chưa đo được (vd chạy thật trên Windows) — nói ra, KHÔNG tính là đạt.
  ➖ KHONG_AP_DUNG ô không áp dụng kèm lý do.
🔴 ĐỎ (mã thoát 1): chốt không tồn tại / bị `skip`/`xfail` / sai khuôn · chốt bài học vắng trong bảng BH · nguyên tắc ở
§6.6 thiếu trong sổ (hay ngược lại) · ô trống · `chua_dat` thiếu trường hay `cho` không thuộc danh mục thẩm quyền ·
khẳng định CHƯA ĐẠT đã cũ.

KHOÁ TRẠNG THÁI ĐẠT CHUẨN (08/12/2026). Bác sĩ, nguyên văn: «Cổng kết nối Obsidian và Endnote của tôi đã đạt chuẩn cho
hệ thống cập nhất chứng cứ y khoa và nghiên cứu y khoa chưa;Nếu đạt hãy khoá lại,nếu chưa đạt hoàn thiện cho đạt và sau đó
khoa lại cho tôi». KNT-07 khoá CHỮ của 12 nguyên tắc, nhưng chưa khoá việc ĐẠT: một ô hạ xuống 🟠 (khai `chua_dat` kèm
mã TQ hợp lệ) hay một chốt bị gỡ khỏi sổ thì công cụ vẫn mã 0 — tiêu chuẩn tụt mà không chốt nào đỏ. Nay:
  sync/khoa-dat-chuan-ket-noi.json   bản khoá: mỗi ô đã khoá ↦ tập chốt gác lúc khoá + băm; lời bác sĩ nguyên văn. Chính
                                     tệp này là bộ KNT-08 của `tools/khoa_nguyen_tac.py` (sửa ⇒ 🔴 tới khi bác sĩ duyệt lại).
  Bánh cóc MỘT CHIỀU ĐI LÊN: ô đã khoá phải còn ✅ và giữ ĐỦ chốt đã khoá (thêm chốt cho chặt hơn vẫn được, không cần
  duyệt) — vi phạm ⇒ 🔴 «PHÁ KHOÁ ĐẠT CHUẨN», chặn pre-commit/CI qua `verify_claude_code_repo_alignment`.
  `khoa --loi "<nguyên văn bác sĩ>" [--ap-dung]` chỉ khoá khi 24/24 ô ✅, 0 🔴 và `--chay` xanh; bản cũ giữ nguyên trong
  `ban_cu` (P-13: thay bằng phiên bản mới, không sửa tại chỗ). Công cụ không tự sinh lời duyệt.

Dùng:
  python3 tools/nguyen_tac_ket_noi.py                 # = kiem: tóm tắt + liệt kê mọi ô chưa đạt/chưa đo
  python3 tools/nguyen_tac_ket_noi.py ma-tran         # bảng nguyên tắc × kết nối
  python3 tools/nguyen_tac_ket_noi.py tra KN-07       # chữ nguyên tắc + từng ô
  python3 tools/nguyen_tac_ket_noi.py kiem --chay     # thêm: chạy THẬT các chốt test bằng pytest (chậm hơn)
  python3 tools/nguyen_tac_ket_noi.py kiem --json
  python3 tools/nguyen_tac_ket_noi.py khoa --loi "<nguyên văn bác sĩ>" [--ap-dung]   # khoá trạng thái đạt (chạy khô mặc định)
Mã thoát: 0 không 🔴 · 1 có 🔴 (hay chốt test chạy đỏ/bị bỏ qua) · 2 không đọc được §6.6/sổ · 3 `--chay` không dựng được pytest.
`--chay` KHÔNG chạy chốt bài học BH (đã có `tools/chot_hoi_quy_bai_hoc.py` chạy trọn bộ) — chỉ kiểm chúng có trong bảng.

Ranh giới: công cụ CHỈ ĐỌC — trừ lệnh `khoa --ap-dung` ghi ĐÚNG MỘT tệp bản khoá (không sửa sổ chốt, không sửa §6.6, không đụng EndNote/vault, không gọi mạng/API). Nội dung
nguyên tắc chỉ đổi khi bác sĩ duyệt (KNT-07, TQ-11). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
TEP_SO = Path("sync") / "nguyen-tac-ket-noi.json"
TEP_VAN = Path(".claude") / "rules" / "chung-cu-chi-tiet.md"
TEP_BH = Path("tools") / "chot_hoi_quy_bai_hoc.py"
TEP_TQ = Path("sync") / "nguyen-tac-duyet.json"
TEP_KHOA = Path("sync") / "khoa-dat-chuan-ket-noi.json"
TRAN_DONG_LENH = 24_000  # ký tự nodeid mỗi lượt pytest; Windows chặn cả dòng lệnh ở 32.767, chừa chỗ cho đường dẫn python và cờ
SCHEMA_KHOA = "khoa_dat_chuan_ket_noi/v1"
MOC_TU = "### 6.6 "
MOC_DEN = "\n## 7. "
KET_NOI = ("endnote", "obsidian")

DAT, CHUA_DAT, CHUA_DO, KHONG_AP_DUNG, DO = "DAT", "CHUA_DAT", "CHUA_DO", "KHONG_AP_DUNG", "DO"
BIEU = {DAT: "✅", CHUA_DAT: "🟠", CHUA_DO: "⚪", KHONG_AP_DUNG: "➖", DO: "🔴"}

_CHOT_TEST = re.compile(r"^(tools/[A-Za-z0-9_]+\.py)::([A-Za-z_][A-Za-z0-9_]*)$")
_CHOT_BH = re.compile(r"^BH\d+$")
_DONG_NGUYEN_TAC = re.compile(r"^- \*\*(KN-\d{2}) — (.+?)\*\*")
_DONG_BH = re.compile(r'^\s*\("(BH\d+)",\s*"')
_DUOI_VAN_BAN = (".md", ".json", ".txt", ".py", ".sh", ".yml", ".yaml")
_NHAN_BO_QUA = ("skip", "xfail")


class KhongDocDuoc(Exception):
    """Không đọc được §6.6 hay sổ chốt — mã thoát 2, không phải «đạt»."""


# ───────────────────────────── nạp nguồn
def nap_so(goc: Path = REPO) -> dict[str, Any]:
    p = goc / TEP_SO
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise KhongDocDuoc(f"không đọc được {TEP_SO.as_posix()}: {e}") from e
    if not isinstance(d, dict) or not isinstance(d.get("ma_tran"), dict):
        raise KhongDocDuoc(f"{TEP_SO.as_posix()} thiếu khối `ma_tran`")
    return d


def doc_muc_6_6(goc: Path = REPO) -> str:
    """Trả phần chữ giữa `### 6.6 …` và `## 7. …` của tệp tầng 2; thiếu mốc ⇒ KhongDocDuoc."""
    p = goc / TEP_VAN
    try:
        van = p.read_text(encoding="utf-8")
    except OSError as e:
        raise KhongDocDuoc(f"không đọc được {TEP_VAN.as_posix()}: {e}") from e
    i = van.find(MOC_TU)
    if i < 0:
        raise KhongDocDuoc(f"{TEP_VAN.as_posix()} không có mục «{MOC_TU.strip()}»")
    j = van.find(MOC_DEN, i)
    return van[i:] if j < 0 else van[i:j]


def trich_nguyen_tac(van: str) -> tuple[dict[str, str], list[str]]:
    """{mã: tiêu đề}, danh sách mã bị lặp. Chỉ nhận dòng dạng `- **KN-nn — Tiêu đề.** …`."""
    ra: dict[str, str] = {}
    lap: list[str] = []
    for dong in van.splitlines():
        m = _DONG_NGUYEN_TAC.match(dong)
        if not m:
            continue
        ma = m.group(1)
        if ma in ra:
            lap.append(ma)
        ra[ma] = m.group(2).strip().rstrip(".").strip()
    return ra, lap


def dong_nguyen_tac(van: str, ma: str) -> str | None:
    for dong in van.splitlines():
        m = _DONG_NGUYEN_TAC.match(dong)
        if m and m.group(1) == ma:
            return dong
    return None


def ma_tham_quyen(goc: Path = REPO) -> set[str]:
    try:
        d = json.loads((goc / TEP_TQ).read_text(encoding="utf-8"))
        return {str(t["ma"]) for t in d["danh_muc_tham_quyen"]}
    except (OSError, ValueError, KeyError, TypeError):
        return set()


def bang_bh(goc: Path = REPO) -> set[str]:
    """Mã BH có TRONG bảng chốt (khớp DÒNG THI HÀNH `("BHnnn", "…`, không khớp bình luận)."""
    try:
        van = (goc / TEP_BH).read_text(encoding="utf-8")
    except OSError:
        return set()
    return {m.group(1) for dong in van.splitlines() if (m := _DONG_BH.match(dong))}


# ───────────────────────────── kiểm chốt
def _nhan_decorator(d: ast.expr) -> str:
    """Tên cuối của decorator: `pytest.mark.skip` / `pytest.mark.skipif(...)` → 'skip' / 'skipif'."""
    n = d.func if isinstance(d, ast.Call) else d
    return n.attr if isinstance(n, ast.Attribute) else (n.id if isinstance(n, ast.Name) else "")


def _hong_tep_test(cay: ast.Module) -> bool:
    """Tệp có `pytestmark = pytest.mark.skip/xfail` ở mức mô-đun ⇒ mọi hàm đều bị bỏ."""
    for nut in cay.body:
        if isinstance(nut, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in nut.targets):
            for con in ast.walk(nut.value):
                if isinstance(con, ast.Attribute) and con.attr in _NHAN_BO_QUA:
                    return True
    return False


def _ten_loi_goi(n: ast.expr) -> str:
    """Tên cuối của hàm được gọi: `pytest.importorskip(...)` → 'importorskip'."""
    return n.attr if isinstance(n, ast.Attribute) else (n.id if isinstance(n, ast.Name) else "")


def _goi_importorskip(nut: ast.AST) -> bool:
    return any(isinstance(c, ast.Call) and _ten_loi_goi(c.func) == "importorskip" for c in ast.walk(nut))


def _bo_qua_cap_mo_dun(cay: ast.Module) -> str | None:
    """Tên kiểu bỏ qua khi tệp bỏ qua CẢ TỆP lúc thiếu gói: `importorskip(...)` hay `skip(..., allow_module_level=True)` ở
    mức mô-đun (ngoài hàm/lớp). Ca thật 02/12/2026: `pytest.importorskip("yaml")` đầu tệp làm 30 chốt của cột Obsidian
    KHÔNG chạy trên cả 3 môi trường CI (CI bản sao trần không cài PyYAML) mà vẫn «xanh»."""
    for nut in cay.body:
        if isinstance(nut, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for c in ast.walk(nut):
            if isinstance(c, ast.Call):
                ten = _ten_loi_goi(c.func)
                if ten == "importorskip":
                    return "importorskip"
                if ten == "skip" and any(k.arg == "allow_module_level" for k in c.keywords):
                    return "skip(allow_module_level=True)"
    return None


def _importorskip_qua_tro_giup(cay: ast.Module, ham: ast.AST) -> str | None:
    """Tên hàm gọi `importorskip` khi chốt `ham` — trực tiếp hay qua hàm/fixture cấp mô-đun nó dùng (theo tên, bắc cầu) —
    phụ thuộc gói tuỳ chọn; None nếu không."""
    cap_mo_dun = {n.name: n for n in cay.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    da_xet: set[int] = set()
    hang: list[ast.AST] = [ham]
    while hang:
        n = hang.pop()
        if id(n) in da_xet:
            continue
        da_xet.add(id(n))
        if _goi_importorskip(n):
            return getattr(n, "name", "?")
        ten = {x.id for x in ast.walk(n) if isinstance(x, ast.Name)}
        ten |= {a.arg for a in ast.walk(n) if isinstance(a, ast.arg)}  # tham số = fixture
        hang.extend(cap_mo_dun[t] for t in sorted(ten) if t in cap_mo_dun)
    return None


class _KhoCay:
    """Nạp mỗi tệp test một lần; không nạp được/không biên dịch được là điều phải NÓI RA."""

    def __init__(self, goc: Path) -> None:
        self.goc = goc
        self._cay: dict[str, ast.Module | str] = {}

    def lay(self, tep: str) -> ast.Module | str:
        if tep not in self._cay:
            try:
                self._cay[tep] = ast.parse((self.goc / tep).read_text(encoding="utf-8"))
            except FileNotFoundError:
                self._cay[tep] = "thiếu tệp"
            except (OSError, SyntaxError, ValueError) as e:
                self._cay[tep] = f"không đọc/biên dịch được ({type(e).__name__})"
        return self._cay[tep]


def kiem_chot(chot: Any, goc: Path, kho: _KhoCay, bh: set[str]) -> str | None:
    """None = chốt có thật; chuỗi = lý do đỏ."""
    if not isinstance(chot, str):
        return f"chốt không phải chuỗi: {chot!r}"
    if _CHOT_BH.match(chot):
        return None if chot in bh else f"{chot} không có trong bảng của {TEP_BH.as_posix()}"
    m = _CHOT_TEST.match(chot)
    if not m:
        return f"sai khuôn (cần `tools/<tệp>.py::<hàm>` hay `BHnnn`): {chot}"
    tep, ham = m.groups()
    cay = kho.lay(tep)
    if isinstance(cay, str):
        return f"{tep}: {cay}"
    if _hong_tep_test(cay):
        return f"{tep}: cả tệp bị `pytestmark` skip/xfail — chốt giả"
    kieu = _bo_qua_cap_mo_dun(cay)
    if kieu:
        return (f"{tep}: `{kieu}` ở mức mô-đun — thiếu gói thì CẢ TỆP bị bỏ qua (CI bản sao trần không cài gói tuỳ chọn), "
                "chốt không chạy mà vẫn «xanh»; dời vào đúng bài cần gói hay bỏ phụ thuộc")
    for nut in ast.walk(cay):
        if isinstance(nut, (ast.FunctionDef, ast.AsyncFunctionDef)) and nut.name == ham:
            nhan = {_nhan_decorator(d) for d in nut.decorator_list}
            hong = sorted(nhan & set(_NHAN_BO_QUA))
            if hong:
                return f"{chot} bị `{hong[0]}` — chốt giả"
            qua = _importorskip_qua_tro_giup(cay, nut)
            if qua:
                return (f"{chot} phụ thuộc `importorskip` (gọi ở `{qua}`) — thiếu gói thì bị bỏ qua, chốt không chạy mà vẫn «xanh»")
            return None
    return f"{tep} không có hàm `{ham}`"


def _doc_van_ban(duong: Path) -> list[str] | None:
    """Nội dung các tệp văn bản dưới `duong` (tệp hay thư mục); None khi không thấy gì để đo."""
    if duong.is_file():
        try:
            return [duong.read_text(encoding="utf-8", errors="replace")]
        except OSError:
            return None
    if duong.is_dir():
        ra = []
        for p in sorted(duong.rglob("*")):
            if p.is_file() and p.suffix.lower() in _DUOI_VAN_BAN:
                try:
                    ra.append(p.read_text(encoding="utf-8", errors="replace"))
                except OSError:
                    continue
        return ra
    return None


def kiem_chua_dat(cd: Any, goc: Path, tq: set[str]) -> list[str]:
    """Lỗi của khối `chua_dat`; rỗng = khẳng định hợp lệ VÀ còn đúng (điều kiện thiếu CÒN thiếu thật)."""
    loi: list[str] = []
    if not isinstance(cd, dict):
        return ["`chua_dat` phải là khối {ly_do, cho, viec, con_thieu}"]
    for k in ("ly_do", "cho", "viec"):
        if not (isinstance(cd.get(k), str) and cd[k].strip()):
            loi.append(f"`chua_dat.{k}` trống")
    if isinstance(cd.get("cho"), str) and cd["cho"].strip() and cd["cho"] not in tq:
        loi.append(f"`chua_dat.cho` = {cd['cho']!r} không thuộc danh mục thẩm quyền đóng (nguyen-tac-duyet.json)"
                   if tq else "không đọc được danh mục thẩm quyền để đối chiếu `chua_dat.cho`")
    ct = cd.get("con_thieu")
    if not (isinstance(ct, dict) and isinstance(ct.get("khong_co_chuoi"), str) and ct["khong_co_chuoi"].strip()
            and isinstance(ct.get("trong"), list) and ct["trong"]):
        loi.append("`chua_dat.con_thieu` phải là {khong_co_chuoi: <chuỗi>, trong: [<đường dẫn>…]} — khẳng định thiếu "
                   "mà không tự kiểm được là khẳng định có thể cũ")
        return loi
    thay: list[str] = []
    for rel in ct["trong"]:
        van_ban = _doc_van_ban(goc / str(rel))
        if van_ban is None:
            loi.append(f"`chua_dat.con_thieu.trong` không đo được: {rel} (không có tệp/thư mục — đường dẫn đổi?)")
            continue
        if any(ct["khong_co_chuoi"] in v for v in van_ban):
            thay.append(str(rel))
    if thay:
        loi.append(f"khẳng định CHƯA ĐẠT đã CŨ: «{ct['khong_co_chuoi']}» nay có trong {', '.join(thay)} — điều kiện thiếu "
                   "đã được lấp; cập nhật ô (chuyển sang ✅ kèm chốt thật)")
    return loi


def danh_gia_o(o: Any, goc: Path, kho: _KhoCay, bh: set[str], tq: set[str]) -> dict[str, Any]:
    """Trạng thái MỘT ô nguyên tắc × kết nối."""
    ra: dict[str, Any] = {"trang_thai": DO, "loi": [], "ghi_chu": []}
    if not isinstance(o, dict):
        ra["loi"].append("ô vắng hay không phải khối")
        return ra
    kad = o.get("khong_ap_dung")
    if kad is not None:
        if isinstance(kad, str) and kad.strip():
            ra["trang_thai"] = KHONG_AP_DUNG
            ra["ghi_chu"].append(kad.strip())
        else:
            ra["loi"].append("`khong_ap_dung` phải kèm lý do bằng chữ")
        return ra
    chot = o.get("chot") or []
    if not isinstance(chot, list):
        ra["loi"].append("`chot` phải là danh sách")
        chot = []
    has_chua_dat = "chua_dat" in o
    if not chot and not has_chua_dat:
        ra["loi"].append("ô TRỐNG — không chốt, không khai CHƯA ĐẠT, không khai không áp dụng")
    for c in chot:
        ly_do = kiem_chot(c, goc, kho, bh)
        if ly_do:
            ra["loi"].append(ly_do)
    ra["chot"] = [c for c in chot if isinstance(c, str)]
    if has_chua_dat:
        ra["loi"].extend(kiem_chua_dat(o["chua_dat"], goc, tq))
        if isinstance(o["chua_dat"], dict):
            ra["chua_dat"] = {k: o["chua_dat"].get(k) for k in ("ly_do", "cho", "viec")}
    chua_do = o.get("chua_do")
    if chua_do is not None and not (isinstance(chua_do, str) and chua_do.strip()):
        ra["loi"].append("`chua_do` phải là chuỗi lý do")
    if o.get("ghi_chu"):
        ra["ghi_chu"].append(str(o["ghi_chu"]))
    if ra["loi"]:
        ra["trang_thai"] = DO
    elif has_chua_dat:
        ra["trang_thai"] = CHUA_DAT
    elif isinstance(chua_do, str) and chua_do.strip():
        ra["trang_thai"] = CHUA_DO
        ra["chua_do"] = chua_do.strip()
    else:
        ra["trang_thai"] = DAT
    return ra


# ───────────────────────────── khoá trạng thái đạt chuẩn (bánh cóc một chiều đi lên)
def _bam_o(o: Any) -> str:
    return hashlib.sha256(json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def nap_khoa(tep: Path) -> dict[str, Any] | None:
    """Bản khoá; None khi CHƯA khoá (không có tệp). Tệp có mà hỏng ⇒ KhongDocDuoc (không bao giờ coi là «chưa khoá»)."""
    if not tep.exists():
        return None
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise KhongDocDuoc(f"bản khoá {tep.name} hỏng: {e}") from e
    if not isinstance(d, dict) or d.get("schema") != SCHEMA_KHOA or not isinstance(d.get("ban_hien_hanh"), dict):
        raise KhongDocDuoc(f"bản khoá {tep.name} sai khuôn (cần schema {SCHEMA_KHOA} + khối ban_hien_hanh)")
    return d


def tep_khoa_bat_buoc(goc: Path) -> bool:
    """Bản khoá đã ĐĂNG KÝ làm bộ khoá trong sổ `sync/khoa-nguyen-tac.json` (KNT-08) ⇒ tệp phải còn. Xoá tệp là gỡ khoá
    âm thầm (đo 08/12: xoá xong cả hai công cụ vẫn mã 0, coi như «chưa khoá») ⇒ phải 🔴. Sổ không đọc được ⇒ False — sổ
    KNT có chốt riêng (`tools/khoa_nguyen_tac.py`), không suy đoán thay nó ở đây."""
    try:
        so = json.loads((goc / "sync" / "khoa-nguyen-tac.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return any(isinstance(b, dict) and b.get("tep") == TEP_KHOA.as_posix() for b in (so.get("bo") or []))


def kiem_khoa(khoa: dict[str, Any] | None, o_ra: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, list[str]]:
    """So trạng thái hiện tại với bản khoá. (thông tin khoá, lỗi 🔴). Chưa khoá ⇒ (None, [])."""
    if khoa is None:
        return None, []
    bh = khoa["ban_hien_hanh"]
    o = bh.get("o")
    loi: list[str] = []
    if not isinstance(o, dict) or not o:
        return None, ["bản khoá không có ô nào (`ban_hien_hanh.o` trống/sai khuôn)"]
    if bh.get("bam_o") != _bam_o(o):
        loi.append("PHÁ KHOÁ ĐẠT CHUẨN: băm `ban_hien_hanh.o` lệch — bản khoá bị sửa tay (đổi khoá chỉ bằng `khoa` + lời bác sĩ)")
    theo = {(x["ma"], x["ket_noi"]): x for x in o_ra}
    so_o = 0
    for ma, hang in sorted(o.items()):
        for kn, chot_khoa in sorted((hang or {}).items()):
            so_o += 1
            x = theo.get((ma, kn))
            if x is None:
                loi.append(f"PHÁ KHOÁ ĐẠT CHUẨN: ô {ma}/{kn} đã khoá nay không còn trong sổ chốt/§6.6")
                continue
            if x["trang_thai"] != DAT:
                loi.append(f"PHÁ KHOÁ ĐẠT CHUẨN: ô {ma}/{kn} đã khoá ✅ nay là {BIEU.get(x['trang_thai'], '?')} {x['trang_thai']}")
            thieu = sorted(set(chot_khoa or []) - set(x.get("chot") or []))
            if thieu:
                loi.append(f"PHÁ KHOÁ ĐẠT CHUẨN: ô {ma}/{kn} mất {len(thieu)} chốt đã khoá: " + ", ".join(thieu[:3])
                           + (" …" if len(thieu) > 3 else ""))
    tt = {"phien_ban": bh.get("phien_ban"), "ngay": bh.get("ngay"), "so_o": so_o,
          "ngoai_khoa": sum(1 for (ma, kn) in theo if kn not in (o.get(ma) or {}))}
    return tt, loi


def tao_ban_khoa(kq: dict[str, Any], loi_bac_si: str, ngay: str, cu: dict[str, Any] | None,
                 dieu_kien: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
    """Dựng bản khoá MỚI từ trạng thái hiện tại. (bản, lý do từ chối). Chỉ khoá khi mọi ô ✅ và 0 🔴."""
    import khoa_nguyen_tac as _knt  # cùng thư mục tools/ — dùng chung phép nhận lời tiếng Việt
    loi_bac_si = (loi_bac_si or "").strip()
    if len(loi_bac_si) < 10 or not _knt.co_dau_tieng_viet(loi_bac_si) or re.search(r"<[^>]*>|^[\s.…]*$|\[CẦN", loi_bac_si):
        return None, "TỪ CHỐI: cần lời NGUYÊN VĂN của bác sĩ (tiếng Việt, ≥ 10 ký tự, không phải chữ giữ chỗ) — không ghi lời suy diễn"
    if kq["loi"]:
        return None, f"TỪ CHỐI: còn {len(kq['loi'])} lỗi 🔴 — chỉ khoá khi chuẩn ĐẠT"
    chua = [f"{x['ma']}/{x['ket_noi']} {BIEU[x['trang_thai']]}" for x in kq["o"] if x["trang_thai"] != DAT]
    if chua or not kq["o"]:
        return None, "TỪ CHỐI: chưa đạt trọn — ô chưa ✅: " + (", ".join(chua[:6]) or "không có ô nào")
    o: dict[str, dict[str, list[str]]] = {}
    for x in kq["o"]:
        o.setdefault(x["ma"], {})[x["ket_noi"]] = sorted(x.get("chot") or [])
    ban_cu = list((cu or {}).get("ban_cu") or [])
    if cu and isinstance(cu.get("ban_hien_hanh"), dict):
        ban_cu.append(cu["ban_hien_hanh"])
    bh = {"phien_ban": len(ban_cu) + 1, "ngay": ngay, "vai": "BAC_SI", "loi_bac_si": loi_bac_si,
          "dieu_kien": dieu_kien, "o": o, "bam_o": _bam_o(o)}
    return {"schema": SCHEMA_KHOA,
            "mo_ta": ("Bản KHOÁ trạng thái đạt chuẩn của kết nối ngoài EndNote · Obsidian: mỗi ô nguyên tắc × kết nối đã khoá "
                      "phải còn ✅ và giữ đủ chốt gác dưới đây (thêm chốt được, bớt hay hạ ô ⇒ 🔴). Tệp do "
                      "`python3 tools/nguyen_tac_ket_noi.py khoa` ghi; KHÔNG sửa tay — là bộ KNT-08 của "
                      "tools/khoa_nguyen_tac.py (sửa ⇒ đỏ tới khi bác sĩ duyệt lại). Cần bác sĩ kiểm chứng."),
            "ban_hien_hanh": bh, "ban_cu": ban_cu}, ""


def danh_gia(goc: Path = REPO, tep_khoa: Path | None = None) -> dict[str, Any]:
    """Kiểm tĩnh toàn bộ (không chạy test). Trả {tieu_de, o, loi, dem, khoa}."""
    so = nap_so(goc)
    van = doc_muc_6_6(goc)
    tieu_de, lap = trich_nguyen_tac(van)
    ma_tran = so["ma_tran"]
    loi: list[str] = [f"§6.6: nguyên tắc {m} xuất hiện hơn một lần" for m in lap]
    if not tieu_de:
        loi.append("§6.6 không có nguyên tắc nào dạng `- **KN-nn — Tiêu đề.** …`")
    for m in sorted(set(tieu_de) - set(ma_tran)):
        loi.append(f"{m} có ở §6.6 nhưng THIẾU trong sổ chốt — nguyên tắc không chốt nào gác")
    for m in sorted(set(ma_tran) - set(tieu_de)):
        loi.append(f"{m} có trong sổ chốt nhưng KHÔNG có ở §6.6 — chốt mồ côi, không nguyên tắc nào được duyệt")
    kho, bh, tq = _KhoCay(goc), bang_bh(goc), ma_tham_quyen(goc)
    khai = so.get("ket_noi") if isinstance(so.get("ket_noi"), dict) else {}
    for kn in KET_NOI:
        if kn not in khai:
            loi.append(f"sổ chốt thiếu khai báo kết nối `{kn}` (khối `ket_noi`)")
    o_ra: list[dict[str, Any]] = []
    for ma in sorted(set(tieu_de) | set(ma_tran)):
        hang = ma_tran.get(ma)
        if not isinstance(hang, dict):
            continue
        la = sorted(set(hang) - set(KET_NOI))
        if la:
            loi.append(f"{ma}: kết nối lạ trong sổ ({', '.join(la)}) — chỉ nhận {', '.join(KET_NOI)}")
        for kn in KET_NOI:
            kq = danh_gia_o(hang.get(kn), goc, kho, bh, tq)
            kq.update({"ma": ma, "ket_noi": kn, "ten": tieu_de.get(ma, "")})
            for x in kq["loi"]:
                loi.append(f"{ma}/{kn}: {x}")
            o_ra.append(kq)
    dem = {t: sum(1 for x in o_ra if x["trang_thai"] == t) for t in (DAT, CHUA_DAT, CHUA_DO, KHONG_AP_DUNG, DO)}
    dem["nguyen_tac"] = len(tieu_de)
    tep = tep_khoa or goc / TEP_KHOA
    ban_khoa = nap_khoa(tep)
    if ban_khoa is None and tep == goc / TEP_KHOA and tep_khoa_bat_buoc(goc):
        loi.append(f"PHÁ KHOÁ ĐẠT CHUẨN: bản khoá {TEP_KHOA.as_posix()} đã đăng ký (bộ KNT-08) nhưng tệp không còn — "
                   "khôi phục bằng `git checkout -- " + TEP_KHOA.as_posix() + "`; gỡ khoá chỉ khi bác sĩ duyệt")
    khoa, loi_khoa = kiem_khoa(ban_khoa, o_ra)
    loi.extend(loi_khoa)
    return {"tieu_de": tieu_de, "o": o_ra, "loi": loi, "dem": dem, "khoa": khoa}


# ───────────────────────────── chạy thật các chốt test
def python_co_pytest() -> str | None:
    """Ưu tiên venv `~/.ebm-venv`; không có thì thông dịch viên hiện tại. None khi không dựng được pytest."""
    ung_vien = [Path.home() / ".ebm-venv" / ("Scripts" if os.name == "nt" else "bin") / ("python.exe" if os.name == "nt" else "python"),
                Path(sys.executable)]
    for py in ung_vien:
        if not py.is_file():
            continue
        try:
            r = subprocess.run([str(py), "-c", "import pytest"], capture_output=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            continue
        if r.returncode == 0:
            return str(py)
    return None


def chia_lo_nodeid(nodeids: list[str], tran: int = TRAN_DONG_LENH) -> list[list[str]]:
    """Chia danh sách nodeid thành nhiều lô, mỗi lô ghép lại không quá `tran` ký tự, giữ nguyên thứ tự và đủ số.

    Vì sao: Windows giới hạn một dòng lệnh ở 32.767 ký tự. 24/12/2026 sổ chốt dài thêm 14 phép thử thì tràn: CI Windows
    báo «[WinError 206] The filename or extension is too long», trong khi Mac và Linux vẫn xanh."""
    lo: list[list[str]] = []
    dai = 0
    for n in nodeids:
        them = len(subprocess.list2cmdline([n])) + 1
        if not lo or dai + them > tran:
            lo.append([])
            dai = 0
        lo[-1].append(n)
        dai += them
    return lo


def chay_chot_test(kq: dict[str, Any], goc: Path = REPO, timeout: int = 1800, py: str | None = None) -> tuple[int, str]:
    """Chạy MỌI chốt dạng pytest của các ô không đỏ. (mã, ghi chú) — 0 xanh · 1 có test đỏ HOẶC chốt bị BỎ QUA (không đo
    được ≠ đạt) · 3 không dựng được pytest. `py` ép thông dịch viên (bài trông chừng môi trường dùng chính thông dịch viên
    đang chạy bộ test)."""
    ids = sorted({c for x in kq["o"] for c in x.get("chot", []) if _CHOT_TEST.match(c)})
    if not ids:
        return 0, "không có chốt pytest để chạy"
    py = py or python_co_pytest()
    if py is None:
        return 3, "không dựng được pytest (thiếu ~/.ebm-venv lẫn pytest ở thông dịch viên hiện tại) — KHÔNG đo được, không phải «đạt»"
    nodeids = [f"{m.group(1)}::{m.group(2)}" for m in (_CHOT_TEST.match(c) for c in ids) if m]
    lo = chia_lo_nodeid(nodeids)
    han = time.monotonic() + timeout  # hạn chung cho mọi lô, không nhân theo số lô
    cuoi_lo: list[str] = []
    hong: list[str] = []
    bo: list[str] = []
    with tempfile.TemporaryDirectory(prefix="nkn_pyc_") as tam:
        env = {**os.environ, "PYTHONPYCACHEPREFIX": tam, "PYTHONDONTWRITEBYTECODE": "1"}
        for phan in lo:
            try:
                r = subprocess.run([py, "-B", "-m", "pytest", "-q", "-rs", "-p", "no:cacheprovider", *phan], cwd=str(goc), env=env,
                                   capture_output=True, text=True, encoding="utf-8", errors="replace",
                                   timeout=max(1.0, han - time.monotonic()))
            except subprocess.TimeoutExpired:
                return 1, f"pytest quá {timeout} giây — coi như ĐỎ"
            dong = (r.stdout or "").strip().splitlines()
            cuoi = dong[-1] if dong else f"mã {r.returncode}"
            cuoi_lo.append(cuoi)
            if r.returncode != 0:
                hong.append("\n".join(dong[-12:]))
            elif re.search(r"\b\d+ skipped\b", cuoi):
                bo.extend(d for d in dong if d.startswith("SKIPPED"))
    dau = f"{len(nodeids)} chốt pytest: " + " · ".join(cuoi_lo)
    if hong:
        return 1, dau + "\n" + "\n".join(hong)
    if bo:
        return 1, dau + "\nCHỐT BỊ BỎ QUA lúc chạy thật — không đo được, KHÔNG phải đạt:\n" + "\n".join(bo[:12])
    return 0, dau


# ───────────────────────────── in ra
def _ten_ngan(s: str, n: int = 46) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def in_ma_tran(kq: dict[str, Any]) -> None:
    print("Ma trận nguyên tắc × kết nối   ✅ đạt · 🟠 chưa đạt (chờ thẩm quyền) · ⚪ chưa đo hết · ➖ không áp dụng · 🔴 đỏ")
    print(f"{'':6}{'Nguyên tắc':48}{'EndNote':9}{'Obsidian'}")
    theo = {(x["ma"], x["ket_noi"]): x for x in kq["o"]}
    for ma in sorted(kq["tieu_de"]):
        e, ob = theo.get((ma, "endnote")), theo.get((ma, "obsidian"))
        print(f"{ma:6}{_ten_ngan(kq['tieu_de'][ma]):48}{BIEU.get(e['trang_thai'], '?') if e else '?':9}"
              f"{BIEU.get(ob['trang_thai'], '?') if ob else '?'}")


def in_tom_tat(kq: dict[str, Any]) -> None:
    d = kq["dem"]
    print(f"NGUYÊN TẮC KẾT NỐI NGOÀI (§6.6): {d['nguyen_tac']} nguyên tắc × {len(KET_NOI)} kết nối = {len(kq['o'])} ô")
    print(f"  ✅ {d[DAT]} đạt · 🟠 {d[CHUA_DAT]} chưa đạt · ⚪ {d[CHUA_DO]} chưa đo hết · ➖ {d[KHONG_AP_DUNG]} không áp dụng · 🔴 {d[DO]} đỏ")
    for x in kq["o"]:
        if x["trang_thai"] == CHUA_DAT:
            cd = x.get("chua_dat") or {}
            print(f"  🟠 {x['ma']}/{x['ket_noi']} {x['ten']}: {cd.get('ly_do')}\n     → việc chờ {cd.get('cho')}: {cd.get('viec')}")
        elif x["trang_thai"] == CHUA_DO:
            print(f"  ⚪ {x['ma']}/{x['ket_noi']} {x['ten']}: {x.get('chua_do')}")
    kh = kq.get("khoa")
    if kh:
        print(f"  🔒 KHOÁ ĐẠT CHUẨN phiên bản {kh['phien_ban']} ({kh['ngay']}): {kh['so_o']} ô — ô đã khoá phải còn ✅ và giữ đủ "
              f"chốt; thêm chốt được, bớt/hạ ⇒ 🔴" + (f" · {kh['ngoai_khoa']} ô mới ngoài khoá" if kh["ngoai_khoa"] else ""))
    else:
        print("  ⚪ CHƯA KHOÁ trạng thái đạt (sync/khoa-dat-chuan-ket-noi.json vắng) — ô tụt hạng sẽ không đỏ")
    if kq["loi"]:
        print("🔴 ĐỎ:")
        for x in kq["loi"]:
            print(f"  • {x}")
    print("⚪/🟠 KHÔNG phải đã đạt chuẩn. Nguyên tắc chỉ đổi khi bác sĩ duyệt (KNT-07, TQ-11). Cần bác sĩ kiểm chứng.")


def ma_thoat(kq: dict[str, Any]) -> int:
    return 1 if kq["loi"] else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Nguyên tắc chuẩn mực cho kết nối ngoài (EndNote · Obsidian) — chỉ đọc.")
    ap.add_argument("lenh", nargs="?", default="kiem", choices=("kiem", "ma-tran", "tra", "khoa"))
    ap.add_argument("ma", nargs="?", help="mã nguyên tắc cho lệnh `tra`, vd KN-07")
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    ap.add_argument("--chay", action="store_true", help="chạy THẬT các chốt pytest (chậm)")
    ap.add_argument("--goc", default=None, help="thư mục gốc repo (mặc định: nơi công cụ nằm)")
    ap.add_argument("--loi", default="", help="lệnh `khoa`: lời bác sĩ NGUYÊN VĂN")
    ap.add_argument("--ap-dung", action="store_true", help="lệnh `khoa`: THẬT SỰ ghi bản khoá (mặc định chạy khô)")
    ap.add_argument("--tep-khoa", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--ngay", default=None, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    goc = Path(a.goc).resolve() if a.goc else REPO
    tep_khoa = Path(a.tep_khoa) if a.tep_khoa else goc / TEP_KHOA
    try:
        kq = danh_gia(goc, tep_khoa)
    except KhongDocDuoc as e:
        print(f"⚪ KHÔNG ĐỌC ĐƯỢC — {e}")
        return 2
    if a.lenh == "khoa":
        return _lenh_khoa(kq, goc, tep_khoa, a.loi, a.ap_dung, a.ngay)
    if a.lenh == "tra":
        if not a.ma:
            print("cần mã nguyên tắc, vd: tra KN-07")
            return 2
        dong = dong_nguyen_tac(doc_muc_6_6(goc), a.ma)
        if dong is None:
            print(f"không có nguyên tắc {a.ma} ở §6.6")
            return 2
        print(dong)
        for x in kq["o"]:
            if x["ma"] == a.ma:
                print(f"  {BIEU[x['trang_thai']]} {x['ket_noi']}: " + (" · ".join(x.get("chot", [])) or "(không chốt)"))
                for g in x["ghi_chu"]:
                    print(f"      ghi chú: {g}")
        return 0
    ma = ma_thoat(kq)
    ghi_chay = None
    if a.chay:
        m2, ghi_chay = chay_chot_test(kq, goc)
        ma = 3 if m2 == 3 and ma == 0 else (1 if m2 == 1 else ma)
    if a.json:
        print(json.dumps({**kq, "chay": ghi_chay}, ensure_ascii=False, indent=2))
        return ma
    if a.lenh == "ma-tran":
        in_ma_tran(kq)
    else:
        in_tom_tat(kq)
    if ghi_chay is not None:
        print(("🔴 " if ma == 1 else "⚪ " if ma == 3 else "🟢 ") + "--chay: " + ghi_chay)
    return ma


def _lenh_khoa(kq: dict[str, Any], goc: Path, tep_khoa: Path, loi_bac_si: str, ap_dung: bool, ngay: str | None) -> int:
    """Khoá trạng thái đạt: kiểm tĩnh sạch → chạy THẬT mọi chốt → dựng bản khoá → ghi khi --ap-dung."""
    import datetime as _dt
    ban, ly_do = tao_ban_khoa(kq, loi_bac_si, ngay or _dt.date.today().isoformat(), nap_khoa(tep_khoa), {})
    if ban is None:
        print(ly_do)
        return 1 if "🔴" in ly_do or "chưa đạt" in ly_do else 2
    m, ghi = chay_chot_test(kq, goc)
    if m != 0:
        print(f"TỪ CHỐI: --chay chưa xanh — {ghi}")
        return 1 if m == 1 else 3
    ban["ban_hien_hanh"]["dieu_kien"] = {"o_dat": f"{kq['dem'][DAT]}/{len(kq['o'])}", "do": 0, "chay": ghi.splitlines()[0]}
    bh = ban["ban_hien_hanh"]
    tom = (f"phiên bản {bh['phien_ban']} · {len(kq['o'])} ô · "
           f"{sum(len(v) for h in bh['o'].values() for v in h.values())} chốt · {bh['dieu_kien']['chay']}")
    if not ap_dung:
        print("CHẠY KHÔ — sẽ khoá: " + tom + f"\n  lời bác sĩ: «{bh['loi_bac_si']}»\n  thêm --ap-dung để ghi {tep_khoa.name}")
        return 0
    tep_khoa.parent.mkdir(parents=True, exist_ok=True)
    tep_khoa.write_text(json.dumps(ban, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"🔒 đã khoá trạng thái đạt chuẩn — {tom} → {tep_khoa.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
