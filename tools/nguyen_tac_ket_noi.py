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

Dùng:
  python3 tools/nguyen_tac_ket_noi.py                 # = kiem: tóm tắt + liệt kê mọi ô chưa đạt/chưa đo
  python3 tools/nguyen_tac_ket_noi.py ma-tran         # bảng nguyên tắc × kết nối
  python3 tools/nguyen_tac_ket_noi.py tra KN-07       # chữ nguyên tắc + từng ô
  python3 tools/nguyen_tac_ket_noi.py kiem --chay     # thêm: chạy THẬT các chốt test bằng pytest (chậm hơn)
  python3 tools/nguyen_tac_ket_noi.py kiem --json
Mã thoát: 0 không 🔴 · 1 có 🔴 (hay chốt test chạy đỏ/bị bỏ qua) · 2 không đọc được §6.6/sổ · 3 `--chay` không dựng được pytest.
`--chay` KHÔNG chạy chốt bài học BH (đã có `tools/chot_hoi_quy_bai_hoc.py` chạy trọn bộ) — chỉ kiểm chúng có trong bảng.

Ranh giới: công cụ CHỈ ĐỌC (không sửa sổ, không sửa §6.6, không đụng EndNote/vault, không gọi mạng/API). Nội dung
nguyên tắc chỉ đổi khi bác sĩ duyệt (KNT-07, TQ-11). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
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


def danh_gia(goc: Path = REPO) -> dict[str, Any]:
    """Kiểm tĩnh toàn bộ (không chạy test). Trả {tieu_de, o, loi, dem}."""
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
    return {"tieu_de": tieu_de, "o": o_ra, "loi": loi, "dem": dem}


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
    with tempfile.TemporaryDirectory(prefix="nkn_pyc_") as tam:
        env = {**os.environ, "PYTHONPYCACHEPREFIX": tam, "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            r = subprocess.run([py, "-B", "-m", "pytest", "-q", "-rs", "-p", "no:cacheprovider", *nodeids], cwd=str(goc), env=env,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        except subprocess.TimeoutExpired:
            return 1, f"pytest quá {timeout} giây — coi như ĐỎ"
    dong = (r.stdout or "").strip().splitlines()
    duoi = "\n".join(dong[-12:])
    cuoi = duoi.splitlines()[-1] if duoi else f"mã {r.returncode}"
    if r.returncode == 0 and re.search(r"\b\d+ skipped\b", cuoi):
        bo = [d for d in dong if d.startswith("SKIPPED")]
        return 1, (f"{len(nodeids)} chốt pytest: {cuoi}\nCHỐT BỊ BỎ QUA lúc chạy thật — không đo được, KHÔNG phải đạt:\n"
                   + "\n".join(bo[:12]))
    return (0 if r.returncode == 0 else 1), f"{len(nodeids)} chốt pytest: " + cuoi + ("" if r.returncode == 0 else "\n" + duoi)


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
    if kq["loi"]:
        print("🔴 ĐỎ:")
        for x in kq["loi"]:
            print(f"  • {x}")
    print("⚪/🟠 KHÔNG phải đã đạt chuẩn. Nguyên tắc chỉ đổi khi bác sĩ duyệt (KNT-07, TQ-11). Cần bác sĩ kiểm chứng.")


def ma_thoat(kq: dict[str, Any]) -> int:
    return 1 if kq["loi"] else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Nguyên tắc chuẩn mực cho kết nối ngoài (EndNote · Obsidian) — chỉ đọc.")
    ap.add_argument("lenh", nargs="?", default="kiem", choices=("kiem", "ma-tran", "tra"))
    ap.add_argument("ma", nargs="?", help="mã nguyên tắc cho lệnh `tra`, vd KN-07")
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    ap.add_argument("--chay", action="store_true", help="chạy THẬT các chốt pytest (chậm)")
    ap.add_argument("--goc", default=None, help="thư mục gốc repo (mặc định: nơi công cụ nằm)")
    a = ap.parse_args(argv)
    goc = Path(a.goc).resolve() if a.goc else REPO
    try:
        kq = danh_gia(goc)
    except KhongDocDuoc as e:
        print(f"⚪ KHÔNG ĐỌC ĐƯỢC — {e}")
        return 2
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


if __name__ == "__main__":
    sys.exit(main())
