#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KHOÁ CHỐT các bộ nguyên tắc của hệ — chỉ bác sĩ được đổi (01/12/2026).

VÌ SAO CÓ. Bác sĩ 01/12/2026, nguyên văn: «Nguyên tắc của hệ thống,của các cổng,của các Agent được hoàn thiện và khóa
chốt các nguyên tắc và chỉ tôi mới có quyền thay đổi và chỉnh sửa.» Đo sống cùng ngày: chỉ HAI bộ có khoá băm (nguyên
tắc duyệt `sync/nguyen-tac-duyet.json`; nguyên tắc riêng 11 cổng `config/nguyen_tac_cong.json` của repo y khoa). Lời
bác sĩ đặt ra nguyên tắc tổng, 10 nguyên tắc giải quyết vấn đề, phân vai, luật «quay lại sửa rồi khoá» chỉ nằm trong
văn xuôi CLAUDE.md / `_TU-CHINH-SUA-PROTOCOL.md` — một lần sửa tay có thể đổi chữ của bác sĩ mà không chốt nào đỏ. Luật
vận hành cốt lõi (CLAUDE.md §0), khối guardrail bắt buộc của mọi agent và rubric liêm chính R1–R7/Q1–Q7 chưa từng được
bác sĩ duyệt nguyên văn và cũng không có khoá.

NGUỒN SỰ THẬT: `sync/khoa-nguyen-tac.json` — danh mục bộ nguyên tắc + sổ duyệt nối chuỗi băm (khuôn băm dùng chung với
`tools/nguyen_tac_duyet.py`). Bốn loại bộ:
  • `loi_bac_si`  — chính lời bác sĩ, lưu NGUYÊN VĂN trong sổ; mỗi mục khai nơi áp dụng phải chứa đúng nguyên văn
                    (so sau khi gộp khoảng trắng — văn xuôi xuống dòng không làm đỏ giả).
  • `khoi`        — một đoạn tệp giữa hai mốc tiêu đề (vd CLAUDE.md §0).
  • `hang_python` — một hằng của công cụ (vd `BLOCK` của `tools/enforce_agent_guardrails.py` = khối agent nào cũng nhận).
  • `uy_quyen`    — bộ đã có khoá riêng; ở đây chỉ gọi đúng phép kiểm của nó (không băm hai lần, không hai nguồn sự thật).

TRẠNG THÁI mỗi bộ (một nghĩa, không trộn):
  🔒 KHOA            băm hiện tại = băm của bản ghi duyệt MỚI NHẤT phủ bộ đó.
  🔴 DOI_SAU_DUYET   đã có bản ghi duyệt nhưng nội dung đổi sau đó ⇒ lời duyệt cũ HẾT HIỆU LỰC — chặn commit (chốt
                     `khoa_nguyen_tac` trong `verify_claude_code_repo_alignment.py`, chạy ở pre-commit + CI) tới khi bác sĩ
                     duyệt lại bản mới hoặc nội dung được trả về đúng bản đã duyệt.
  🔴 LECH_NGUYEN_VAN nơi áp dụng không còn chứa nguyên văn lời bác sĩ.
  ⚪ CHUA_DUYET      chưa có bản ghi duyệt — DỰ THẢO; không đỏ (không khoá được thứ chưa duyệt) và KHÔNG BAO GIỜ tính là
                     đã khoá. Việc của hệ: trình gói duyệt TQ-11 (`goi-duyet`).
  ⚪ KHONG_DO_DUOC   thiếu tệp/mốc hoặc repo y khoa vắng (bộ ủy quyền) — nói ra, không đỏ giả, không xanh giả.

GHI DUYỆT CHỈ TỪ LỜI BÁC SĨ (NTD-09/10/11): `ghi-duyet --loi "<nguyên văn>" --bo KNT-0x [--bo …]` chạy khô mặc định;
`--ap-dung` mới ghi. Bản ghi mang nguyên văn, phạm vi, vai BAC_SI, băm từng bộ tại thời điểm duyệt, nối chuỗi `truoc`.
Đổi ý = thêm bản ghi mới; không sửa bản cũ (sửa ⇒ băm bản ghi lệch ⇒ đỏ). Công cụ KHÔNG tự ghi bản ghi nào; agent chỉ
chép lời bác sĩ nói trong chat, không suy diễn lời duyệt.

Dùng:
  python3 tools/khoa_nguyen_tac.py                 # = kiem: bảng trạng thái từng bộ
  python3 tools/khoa_nguyen_tac.py kiem --json
  python3 tools/khoa_nguyen_tac.py goi-duyet       # gói 8 thành phần cho các bộ ⚪ CHUA_DUYET / 🔴 DOI_SAU_DUYET
  python3 tools/khoa_nguyen_tac.py ghi-duyet --loi "<nguyên văn bác sĩ>" --bo KNT-04 [--ap-dung]

Mã thoát: 0 không có 🔴 · 1 có 🔴 · 2 không đọc được sổ. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import types
import unicodedata
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
TEP_SO = REPO / "sync" / "khoa-nguyen-tac.json"

KHOA, DOI, LECH, CHUA, KDD = "KHOA", "DOI_SAU_DUYET", "LECH_NGUYEN_VAN", "CHUA_DUYET", "KHONG_DO_DUOC"
DO = (DOI, LECH)
BIEU = {KHOA: "🔒", DOI: "🔴", LECH: "🔴", CHUA: "⚪", KDD: "⚪"}
LOAI_BO = ("loi_bac_si", "khoi", "hang_python", "uy_quyen")
# Dấu tiếng Việt = chữ riêng của tiếng Việt: bộ một dấu (ă â đ ê ô ơ ư + thanh) VÀ cả khối Latin mở rộng U+1EA0–U+1EF9
# (ấ ầ ậ ế ệ ố ộ ớ ự…). Bộ cũ thiếu 60 chữ hai dấu ⇒ «duyệt», «Gộp» bị từ chối oan (02/12/2026).
DAU_TIENG_VIET = re.compile(r"[ăâđêôơưàáảãạèéẻẽẹìíỉĩịòóỏõọùúủũụỳýỷỹỵ\u1ea0-\u1ef9]", re.I)


def co_dau_tieng_viet(loi: str) -> bool:
    """Lời có chữ riêng của tiếng Việt không? So trên bản NFC (lời gõ dạng tổ hợp «e + dấu» vẫn nhận); lời LƯU vào sổ giữ nguyên."""
    return bool(DAU_TIENG_VIET.search(unicodedata.normalize("NFC", loi or "")))


# ───────────────────────────── băm (khuôn chung với tools/nguyen_tac_duyet.py)
def _chuan(x: Any) -> str:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def bam_ban_ghi(bg: dict) -> str:
    than = {k: v for k, v in bg.items() if k != "bam_ban_ghi"}
    return _sha(str(bg.get("truoc") or "") + _chuan(than))


def _gop_trang(s: str) -> str:
    """Gộp mọi khoảng trắng (kể cả xuống dòng) thành một dấu cách — văn xuôi gói dòng không làm lệch nguyên văn."""
    return re.sub(r"\s+", " ", s.replace("\r\n", "\n")).strip()


def _bo_trang(s: str) -> str:
    """Bỏ HẾT khoảng trắng để so nguyên văn: văn xuôi gói dòng và dấu cách quanh dấu câu («nguyên tắc :Dựa» của lời gõ
    ↔ «nguyên tắc: Dựa» trong tệp) không làm đỏ giả; mọi CHỮ và DẤU CÂU vẫn phải giữ đúng thứ tự."""
    return re.sub(r"\s+", "", s)


def nap(tep: Path = TEP_SO) -> dict:
    return json.loads(Path(tep).read_text(encoding="utf-8"))


# ───────────────────────────── trích nội dung từng loại bộ
def _doc(goc: Path, tep: str) -> str | None:
    p = goc / tep
    if not p.is_file():
        return None
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def _trich_khoi(van: str, tu: str, den: str | None) -> str | None:
    """Đoạn từ dòng BẮT ĐẦU bằng `tu` tới (không gồm) dòng bắt đầu bằng `den`; mốc phải duy nhất."""
    dong = van.split("\n")
    vt_tu = [i for i, d in enumerate(dong) if d.startswith(tu)]
    if len(vt_tu) != 1:
        return None
    i = vt_tu[0]
    if not den:
        return "\n".join(dong[i:])
    vt_den = [j for j, d in enumerate(dong) if j > i and d.startswith(den)]
    if not vt_den:
        return None
    return "\n".join(dong[i:vt_den[0]])


def _thi_hanh_nguon(p: Path, ten: str) -> types.ModuleType:
    """Thi hành mô-đun biên dịch THẲNG từ văn bản nguồn — không qua bộ nạp importlib.

    Bộ nạp importlib dùng lại `__pycache__/*.pyc` khi tệp đổi trong cùng giây mà giữ nguyên kích thước (mtime
    của .pyc tính theo giây): CI #551 sửa hằng «A»→«B» vẫn đọc ra hằng cũ ⇒ báo KHOÁ giả. Phép đo khoá phải
    đo NGUỒN đang nằm trên đĩa, không đo bytecode. Lỗi khi thi hành được ném lên cho nơi gọi quyết định."""
    mod = types.ModuleType(ten)
    mod.__file__ = str(p)
    cu = sys.modules.get(ten)
    sys.modules[ten] = mod  # dataclass/typing tra mô-đun theo tên trong lúc thi hành
    try:
        exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), mod.__dict__)  # noqa: S102 — tệp trong repo
    finally:
        if cu is None:
            sys.modules.pop(ten, None)
        else:
            sys.modules[ten] = cu
    return mod


def _hang_python(goc: Path, tep: str, hang: str) -> str | None:
    p = goc / tep
    if not p.is_file():
        return None
    try:
        mod = _thi_hanh_nguon(p, "_knt_" + re.sub(r"\W", "_", tep))
    except Exception:  # noqa: BLE001 — nạp hỏng thì nói «không đo được», không đỏ giả
        return None
    gt = getattr(mod, hang, None)
    return gt if isinstance(gt, str) else None


def noi_dung_bo(bo: dict, goc: Path) -> tuple[str | None, list[str]]:
    """Trả (chuỗi chuẩn để băm, ghi chú). None ⇒ không đo được."""
    loai = bo.get("loai")
    if loai == "loi_bac_si":
        muc = [{"ma": m.get("ma"), "ten": m.get("ten"), "nguyen_van": m.get("nguyen_van"), "ngay": m.get("ngay")}
               for m in bo.get("muc") or []]
        return (_chuan(muc), []) if muc else (None, ["bộ lời bác sĩ không có mục nào"])
    if loai == "khoi":
        van = _doc(goc, str(bo.get("tep") or ""))
        if van is None:
            return None, [f"không thấy tệp {bo.get('tep')}"]
        k = _trich_khoi(van, str(bo.get("tu") or ""), bo.get("den"))
        if k is None:
            return None, [f"mốc «{bo.get('tu')}» → «{bo.get('den')}» không duy nhất/không thấy trong {bo.get('tep')}"]
        return k, []
    if loai == "hang_python":
        gt = _hang_python(goc, str(bo.get("tep") or ""), str(bo.get("hang") or ""))
        if gt is None:
            return None, [f"không nạp được hằng {bo.get('hang')} của {bo.get('tep')}"]
        return gt.replace("\r\n", "\n"), []
    return None, [f"loại bộ lạ: {loai!r}"]


def bam_bo(bo: dict, goc: Path) -> str | None:
    nd, _ = noi_dung_bo(bo, goc)
    return None if nd is None else _sha(nd)


# ───────────────────────────── bộ ủy quyền: gọi đúng phép kiểm của bộ đã có khoá riêng
def _nap_mo_dun(p: Path, ten: str):
    return _thi_hanh_nguon(p, ten)


def _cay_chinh(goc: Path) -> Path | None:
    """Cây làm việc CHÍNH của repo gốc (`git config ebm.cayChinh`) — worktree ở ~/.ebm-worktrees không lồng repo y khoa."""
    try:
        r = subprocess.run(["git", "-C", str(goc), "config", "ebm.cayChinh"], capture_output=True, text=True,
                           timeout=10, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    v = (r.stdout or "").strip()
    return Path(v) if r.returncode == 0 and v else None


def goc_y_khoa(goc: Path) -> Path | None:
    cay = _cay_chinh(goc)
    for c in (os.environ.get("EBM_MEDICAL_REPO"), goc / "medical-ebm-automation",
              goc.parent / "medical-ebm-automation", cay / "medical-ebm-automation" if cay else None):
        if c and (Path(c) / "tools" / "gate_contract.py").is_file():
            return Path(c)
    return None


def kiem_uy_quyen(bo: dict, goc: Path) -> tuple[str, list[str]]:
    kiem = bo.get("kiem")
    try:
        if kiem == "nguyen_tac_duyet":
            p = goc / "tools" / "nguyen_tac_duyet.py"
            tep = goc / "sync" / "nguyen-tac-duyet.json"
            if not (p.is_file() and tep.is_file()):
                return KDD, ["không thấy tools/nguyen_tac_duyet.py hoặc sync/nguyen-tac-duyet.json"]
            nd = _nap_mo_dun(p, "_knt_ntd")
            loi = nd.kiem_ban_duyet(nd.nap(tep))
            return (DOI, loi) if loi else (KHOA, ["khoá riêng: sổ duyệt nối chuỗi băm (nguyen_tac_duyet.kiem_ban_duyet)"])
        if kiem == "nguyen_tac_cong_y_khoa":
            yk = goc_y_khoa(goc)
            if yk is None:
                return KDD, ["repo y khoa không có trên máy/bản sao này — kiểm ở máy có đủ hai repo (⚪ không phải đạt)"]
            nc = _nap_mo_dun(yk / "tools" / "nguyen_tac_cong.py", "_knt_ntc")
            d = json.loads((yk / "config" / "nguyen_tac_cong.json").read_text(encoding="utf-8"))
            bam = nc.bam_noi_dung(d)
            if bam != nc.BAM_DA_DUYET:
                return DOI, [f"config/nguyen_tac_cong.json đổi sau duyệt (băm {bam[:16]} ≠ {nc.BAM_DA_DUYET[:16]})"]
            return KHOA, ["khoá riêng: BAM_DA_DUYET của tools/nguyen_tac_cong.py (repo y khoa)"]
    except Exception as e:  # noqa: BLE001
        return KDD, [f"không chạy được phép kiểm ủy quyền {kiem}: {type(e).__name__}: {e}"]
    return KDD, [f"phép kiểm ủy quyền lạ: {kiem!r}"]


# ───────────────────────────── sổ duyệt
def kiem_so(so: list[dict]) -> list[str]:
    loi: list[str] = []
    truoc = ""
    for i, bg in enumerate(so, 1):
        if str(bg.get("truoc") or "") != truoc:
            loi.append(f"sổ duyệt bản ghi {i}: «truoc» không nối với bản ghi trước (chuỗi băm gãy)")
        if bam_ban_ghi(bg) != bg.get("bam_ban_ghi"):
            loi.append(f"sổ duyệt bản ghi {i}: băm bản ghi lệch — bản ghi đã bị sửa sau khi ghi")
        if not str(bg.get("loi_nguyen_van") or "").strip():
            loi.append(f"sổ duyệt bản ghi {i}: thiếu lời nguyên văn của bác sĩ (NTD-09)")
        if str(bg.get("vai") or "") != "BAC_SI":
            loi.append(f"sổ duyệt bản ghi {i}: vai không phải BAC_SI")
        if not isinstance(bg.get("bam"), dict) or not bg["bam"]:
            loi.append(f"sổ duyệt bản ghi {i}: không mang băm của bộ nào (phạm vi rỗng — NTD-10)")
        truoc = str(bg.get("bam_ban_ghi") or "")
    return loi


def ban_ghi_moi_nhat(so: list[dict], ma: str) -> dict | None:
    for bg in reversed(so):
        if ma in (bg.get("bam") or {}):
            return bg
    return None


def kiem_ap_tai(bo: dict, goc: Path) -> list[str]:
    """Mỗi mục lời bác sĩ: nơi áp dụng phải chứa đúng nguyên văn (sau gộp khoảng trắng)."""
    loi: list[str] = []
    for m in bo.get("muc") or []:
        nv = _gop_trang(str(m.get("nguyen_van") or ""))
        for tep in m.get("ap_tai") or []:
            van = _doc(goc, tep)
            if van is None:
                loi.append(f"{m.get('ma')}: không thấy nơi áp dụng {tep}")
            elif _bo_trang(nv) not in _bo_trang(van):
                loi.append(f"{m.get('ma')}: {tep} không còn chứa NGUYÊN VĂN lời bác sĩ «{nv[:70]}…»")
    return loi


# ───────────────────────────── đánh giá toàn sổ
def danh_gia(d: dict, goc: Path = REPO) -> dict:
    so = d.get("so_duyet") or []
    loi_so = kiem_so(so)
    ma_co = [str(b.get("ma")) for b in d.get("bo") or []]
    for bg in so:
        la = sorted(set(bg.get("bam") or {}) - set(ma_co))
        if la:
            loi_so.append(f"bản ghi duyệt nhắc bộ không có trong danh mục: {la}")
    ds: list[dict] = []
    for bo in d.get("bo") or []:
        ma, loai = str(bo.get("ma")), bo.get("loai")
        dong: dict[str, Any] = {"ma": ma, "ten": bo.get("ten"), "ten_ngan": bo.get("ten_ngan") or bo.get("ten"),
                                "loai": loai, "nguoi_dat": bo.get("nguoi_dat")}
        if loai not in LOAI_BO:
            dong.update(trang_thai=KDD, ghi_chu=[f"loại bộ lạ {loai!r}"])
        elif loai == "uy_quyen":
            tt, gc = kiem_uy_quyen(bo, goc)
            dong.update(trang_thai=tt, ghi_chu=gc)
        else:
            nd, gc = noi_dung_bo(bo, goc)
            bam = None if nd is None else _sha(nd)
            bg = ban_ghi_moi_nhat(so, ma)
            dong["bam"] = bam
            if bam is None:
                dong.update(trang_thai=KDD, ghi_chu=gc)
            elif bg is None:
                dong.update(trang_thai=CHUA, ghi_chu=["chưa có bản ghi duyệt của bác sĩ — DỰ THẢO, chưa khoá"])
            elif bg["bam"][ma] != bam:
                dong.update(trang_thai=DOI, ghi_chu=[
                    f"nội dung ĐỔI sau lần duyệt {bg.get('ngay')} (băm {bam[:16]} ≠ {str(bg['bam'][ma])[:16]}) — lời "
                    "duyệt cũ hết hiệu lực; trả về đúng bản đã duyệt hoặc trình bác sĩ duyệt lại"])
            else:
                dong.update(trang_thai=KHOA, ghi_chu=[f"duyệt {bg.get('ngay')}: «{str(bg.get('loi_nguyen_van'))[:80]}…»"])
            if loai == "loi_bac_si":
                lech = kiem_ap_tai(bo, goc)
                if lech:  # sổ đã bị sửa (DOI) là nguyên nhân gốc ⇒ giữ DOI, lệch nơi áp dụng ghi kèm
                    dong.update(trang_thai=DOI if dong["trang_thai"] == DOI else LECH, ghi_chu=dong["ghi_chu"] + lech)
        ds.append(dong)
    dem = {k: sum(1 for x in ds if x["trang_thai"] == k) for k in (KHOA, DOI, LECH, CHUA, KDD)}
    co_do = bool(loi_so) or any(x["trang_thai"] in DO for x in ds)
    return {"bo": ds, "loi_so": loi_so, "dem": dem, "co_do": co_do}


# ───────────────────────────── gói duyệt TQ-11 (8 thành phần, NTD-03)
def goi_duyet(d: dict, kq: dict) -> list[dict]:
    goi = []
    for x in kq["bo"]:
        if x["trang_thai"] not in (CHUA, DOI):
            continue
        bo = next(b for b in d["bo"] if str(b.get("ma")) == x["ma"])
        noi = bo.get("tep") or "sổ khoa-nguyen-tac.json"
        goi.append({
            "ma": x["ma"], "loai_tham_quyen": "TQ-11",
            "cau_hoi": f"Duyệt và KHOÁ bộ «{x['ten']}» ({noi}) ở nguyên văn hiện hành?",
            "can_cu": (bo.get("mo_ta") or "") + f" Băm hiện hành {str(x.get('bam'))[:16]}.",
            "lua_chon": ["Duyệt nguyên văn và khoá", "Sửa trước rồi duyệt (nêu chỗ sửa)", "Hoãn — giữ dạng dự thảo",
                         "Không khoá bộ này"],
            "khuyen_nghi": "ĐỀ XUẤT: duyệt nguyên văn và khoá — sau khoá, mọi sửa chữ đều chặn commit tới khi bác sĩ duyệt lại.",
            "he_qua": "Khoá: hệ không tự sửa được bộ này; mỗi thay đổi phải trình lại. Hoãn: bộ vẫn sửa được không cần duyệt.",
            "dao_nguoc": "Đảo ngược được: một bản ghi duyệt mới (lời bác sĩ) thay bản cũ; không tốn phí API.",
            "han": "không có hạn cứng; nên trước khi khoá gói phát hành đề tài thật.",
            "lenh_ghi": f'python3 tools/khoa_nguyen_tac.py ghi-duyet --bo {x["ma"]} --loi "<nguyên văn bác sĩ>" --ap-dung',
        })
    return goi


def ghi_duyet(tep: Path, loi: str, ma_bo: list[str], ap_dung: bool, goc: Path = REPO,
              ngay: str | None = None) -> tuple[int, str]:
    loi = (loi or "").strip()
    if len(loi) < 10 or not co_dau_tieng_viet(loi):
        return 2, "TỪ CHỐI: cần lời NGUYÊN VĂN của bác sĩ (tiếng Việt, ≥ 10 ký tự) — không ghi lời suy diễn"
    d = nap(tep)
    loi_so = kiem_so(d.get("so_duyet") or [])
    if loi_so:
        return 1, "TỪ CHỐI: sổ duyệt đang hỏng — " + "; ".join(loi_so)
    theo_ma = {str(b.get("ma")): b for b in d.get("bo") or []}
    bam: dict[str, str] = {}
    for ma in ma_bo:
        b = theo_ma.get(ma)
        if b is None:
            return 2, f"TỪ CHỐI: không có bộ {ma} trong danh mục"
        if b.get("loai") == "uy_quyen":
            return 2, f"TỪ CHỐI: {ma} là bộ ủy quyền — duyệt bằng công cụ khoá riêng của nó"
        h = bam_bo(b, goc)
        if h is None:
            return 2, f"TỪ CHỐI: {ma} không đo được nội dung — không ghi duyệt cho thứ không băm được"
        bam[ma] = h
    so = d.setdefault("so_duyet", [])
    bg = {"truoc": str(so[-1]["bam_ban_ghi"]) if so else "", "ngay": ngay or dt.date.today().isoformat(),
          "vai": "BAC_SI", "loai": "duyet", "loi_nguyen_van": loi, "pham_vi": sorted(bam), "bam": bam}
    bg["bam_ban_ghi"] = bam_ban_ghi(bg)
    if not ap_dung:
        return 0, "CHẠY KHÔ — sẽ ghi:\n" + json.dumps(bg, ensure_ascii=False, indent=1)
    so.append(bg)
    Path(tep).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0, f"đã ghi bản ghi duyệt {len(so)} cho {sorted(bam)}"


# ───────────────────────────── CLI
def _in(kq: dict) -> None:
    print("KHOÁ CHỐT NGUYÊN TẮC — chỉ bác sĩ được đổi (sync/khoa-nguyen-tac.json)")
    for x in kq["bo"]:
        print(f"  {BIEU[x['trang_thai']]} {x['ma']} {x['trang_thai']:<16} {x['ten']}")
        for g in x.get("ghi_chu") or []:
            print(f"      · {g}")
    for e in kq["loi_so"]:
        print(f"  🔴 SỔ: {e}")
    dm = kq["dem"]
    print(f"Tổng: 🔒 {dm[KHOA]} khoá · 🔴 {dm[DOI] + dm[LECH] + len(kq['loi_so'])} đỏ · ⚪ {dm[CHUA]} chưa duyệt · "
          f"⚪ {dm[KDD]} không đo được — ⚪ KHÔNG phải đã khoá.")
    print("Cần bác sĩ kiểm chứng.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Khoá chốt các bộ nguyên tắc — chỉ bác sĩ được đổi.")
    ap.add_argument("lenh", nargs="?", default="kiem", choices=("kiem", "goi-duyet", "ghi-duyet"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--loi", default="")
    ap.add_argument("--bo", action="append", default=[])
    ap.add_argument("--ap-dung", action="store_true")
    ap.add_argument("--so", default=str(TEP_SO))
    a = ap.parse_args(argv)
    tep = Path(a.so)
    try:
        d = nap(tep)
    except (OSError, ValueError) as e:
        print(f"⚪ KHÔNG ĐỌC ĐƯỢC sổ khoá {tep}: {e}")
        return 2
    if a.lenh == "ghi-duyet":
        if not a.bo:
            print("TỪ CHỐI: cần --bo KNT-0x (phạm vi duyệt)")
            return 2
        ma, thong_diep = ghi_duyet(tep, a.loi, a.bo, a.ap_dung)
        print(thong_diep)
        return ma
    kq = danh_gia(d)
    if a.lenh == "goi-duyet":
        g = goi_duyet(d, kq)
        print(json.dumps(g, ensure_ascii=False, indent=1) if a.json else
              "\n".join(f"- {x['ma']}: {x['cau_hoi']}\n  lệnh: {x['lenh_ghi']}" for x in g) or "Không có bộ chờ duyệt.")
        return 0
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=1))
    else:
        _in(kq)
    return 1 if kq["co_do"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
