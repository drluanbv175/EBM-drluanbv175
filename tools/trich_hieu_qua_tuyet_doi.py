#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRÍCH HIỆU QUẢ TUYỆT ĐỐI cho khuyến cáo «Áp dụng ngay» chỉ có số tương đối (HR/RR/OR) hoặc không có số — Claude API
(Batch) chỉ CHÉP NGUYÊN VĂN số liệu từng nhánh; Python kiểm và TÍNH nguy cơ trên 1000 người + NNT/NNH; kết quả là ỨNG VIÊN.

VÌ SAO (17/12/2026)
===================
Bác sĩ: «Tất cả vấn đề hiện có đồng bộ hệ thống,Obsidian và Endnote hãy cho tôi đánh giá * Đã đầy đủ cho thực hành lâm sàng
…». Đo 17/12: trong các khuyến cáo «Áp dụng ngay» dựa chứng cứ gốc (không dựa căn cứ chuẩn mực), nhiều mục chỉ có HR/RR/OR
hoặc không có con số — bác sĩ không nói được với người bệnh «trên 1000 người như ông/bà thì bớt bao nhiêu ca». Bác sĩ duyệt
nguyên văn «Duyệt Opus, trần 8 USD».

DÂY CHUYỀN
==========
  1. Chọn mục (`can_trich`): bản HIỆN HÀNH của mỗi chủ đề · `decision == "apply"` · không dựa căn cứ chuẩn mực, thiết kế không
     phải guideline/đồng thuận/nhãn · có PMID/DOI · chữ hiệu quả CHƯA có số tuyệt đối hay số từng nhánh.
  2. Gom theo nguồn (một yêu cầu API cho một nguồn, phục vụ mọi mục trích nguồn đó).
  3. NGUỒN GỬI — chỉ tệp kho `toan_van_oa/PMID-<n>_*` mà cổng quyền `kiem_ngu_nghia_api.quyen_gui_toan_van` cho phép
     (fail-closed: PMC giấy phép CC / bản thảo tác giả; bản Chrome chỉ khi NXB «cấm» còn uỷ quyền của bác sĩ). Không có tệp
     được phép ⇒ KHÔNG gửi, ghi lý do. Chữ gửi = đoạn văn + MỖI DÒNG BẢNG (`boc_doan_toan_van(co_bang=True)`).
  4. Claude Opus 5.5 (Batch) trả JSON: mỗi kết cục nhị phân có số biến cố/số người hoặc tỷ lệ % của TỪNG nhánh + đoạn trích
     NGUYÊN VĂN chứa các số đó. Model KHÔNG tính NNT, không đổi `decision`/`gradeLevel`.
  5. Python (`kiem_ket_cuc`): đoạn trích phải có thật trong chữ đã gửi (`api_claude_nc.co_nguyen_van`); MỌI con số model
     khai phải nằm trong đoạn trích; biến cố ≤ số người; % khớp biến cố/số người (lệch ≤ 0,6 điểm). Đạt mới tính:
     số biến cố/số người hai nhánh ⇒ `clinical_calc.nnt_from_counts` (Altman 1998, KTC Wald); chỉ có % ⇒ hiệu hai tỷ lệ,
     không KTC. NNT/NNH = ⌈1/|chênh|⌉ — làm tròn LÊN (Laupacis 1988, PMID 3374545; bài học 05/12/2026
     `audit/nhat-ky/2026-12-05-nnt-tu-tinh-lam-tron-gan-nhat.md`); KTC của chênh vắt qua 0 ⇒ KHÔNG có NNT đơn nhất.
  6. Ghi ỨNG VIÊN: `EBM-Dashboards/derivatives/HIEU-QUA-TUYET-DOI_<ngày>.md` (+ `.json`). KHÔNG ghi vào dashboard, KHÔNG
     ghi sổ cái — bác sĩ duyệt từng câu trước khi đưa vào chữ hiệu quả (lượt cập nhật dashboard đi qua cổng như mọi lần).

RÀO
===
- CHẠY KHÔ mặc định. `--goi-api` PHẢI kèm `--tran-usd` > 0 và `--duyet "<nguyên văn lời bác sĩ>"` (ghi vào sổ lô).
  Trần là TRẦN, không phải lệnh chi.
- Trần ép HAI lớp (cùng cách `tom_tat_chung_cu_api.py`): (a) trước mỗi batch: đã chi của lô + ước TỐI ĐA batch kế
  (`api_claude_nc.uoc_toi_da`: token vào ước + toàn bộ max_tokens) > trần ⇒ không nộp; (b) `EBM_API_CLAUDE_TRAN_USD_THANG`
  = đã chi tháng lúc bắt đầu + trần ⇒ cầu nối tự chặn.
- Yêu cầu lỗi/cụt/JSON hỏng ⇒ gửi lại MỘT lần (vẫn qua phép chặn trần); lần hai vẫn hỏng ⇒ nguồn «lỗi API».
- Câu trả lời nguyên văn lưu `~/.ebm-cache/hieu-qua-tuyet-doi/<lô>/` (ngoài OneDrive) ⇒ `--kiem-lai <sổ lô>` kiểm lại và
  dựng lại báo cáo với 0 USD.
- Dưới pytest cầu nối không dựng khách thật (rào của `api_claude_nc`).

LỆNH
====
  python3 tools/trich_hieu_qua_tuyet_doi.py                                   # chạy khô: mục, nguồn, quyền gửi, ước chi phí
  python3 tools/trich_hieu_qua_tuyet_doi.py --goi-api --tran-usd 8 --duyet "<nguyên văn bác sĩ>"
  python3 tools/trich_hieu_qua_tuyet_doi.py --kiem-lai ~/.ebm-cache/hieu-qua-tuyet-doi/lo_<…>.json   # 0 USD
  --goc-du-lieu <thư mục chứa EBM-Dashboards> (mặc định: `git config ebm.cayChinh`, rồi repo này) · --pmid <n> (lặp được)
Mã thoát: 0 xong/chạy khô · 1 có nguồn lỗi API · 2 không đo được (thiếu dữ liệu/cầu nối/bộ tính) · 3 dừng vì trần/thiếu
lời duyệt/hết tín dụng. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 — luồng không đổi được mã hoá thì giữ nguyên
        pass

REPO = Path(__file__).resolve().parents[1]
NGUON = "trich_hieu_qua_tuyet_doi"
MODEL = "claude-opus-5-5"
EFFORT = "high"
MAX_TOKENS = 32000
LOI_DUYET_TOI_THIEU = 10
TRAN_KY_TU_GUI = 220_000          # ~63k token tiếng Anh; dài hơn ⇒ cắt và GHI RÕ là đã cắt
KY_TU_TOI_THIEU = 2_000           # tệp bóc ra ít chữ hơn ⇒ coi như không có toàn văn dùng được
KY_TU_MOI_TOKEN_EN = 3.5          # chỉ để BÁO QUY MÔ khi chạy khô; phép chặn trần dùng `uoc_toi_da` của cầu nối (bảo thủ)
TOKEN_RA_UOC = 9_000              # suy nghĩ + JSON mỗi nguồn (ước, để báo quy mô)
LECH_PHAN_TRAM_TOI_DA = 0.6       # % model khai so với biến cố/số người (làm tròn 1 chữ số lẻ ⇒ ≤ 0,05; nới cho làm tròn nguyên)
CACHE = Path(os.environ.get("EBM_CACHE_HIEU_QUA") or (Path.home() / ".ebm-cache" / "hieu-qua-tuyet-doi"))

# ── chọn mục ────────────────────────────────────────────────────────────────────────────────────────────────────────
# Thiết kế là văn bản chuẩn mực (không phải nghiên cứu gốc có hai nhánh) ⇒ không trích hiệu quả tuyệt đối ở đây.
_CHUAN_MUC = re.compile(r"guideline|hướng dẫn|consensus|đồng thuận|label|nhãn|statement|khuyến cáo của|position", re.I)
# Chữ hiệu quả ĐÃ có số tuyệt đối hoặc số TỪNG NHÁNH (bác sĩ đọc được «x so với y») ⇒ không cần API.
_DA_TUYET_DOI = re.compile(
    r"\bNNT[BH]?\b|\bNNH\b|\bARR\b|\bARD\b|\bRD\b|risk difference|hiệu số nguy cơ|tuyệt đối|điểm phần trăm|percentage point"
    r"|/\s?1[.,]?000\b|trên 1[.,]?000|per 1[.,]?000|‰"
    r"|\d+(?:[.,]\d+)?\s?%[^.;%]{0,60}?(?:\bvs\.?|\bversus\b|so với)[^.;%\d]{0,30}\d+(?:[.,]\d+)?\s?%"
    r"|\d+\s?/\s?\d{2,}[^.;]{0,60}?(?:\bvs\.?|\bversus\b|so với)[^.;\d]{0,30}\d+\s?/\s?\d{2,}"
    r"|\d+(?:[.,]\d+)?\s*(?:so với|vs\.?|versus)\s*\d+(?:[.,]\d+)?\s*(?:đợt|ca|lần|biến cố|events?)?\s*/\s*(?:năm|100|1[.,]?000)",
    re.I)
_TUONG_DOI = re.compile(r"\b(?:HR|RR|OR|IRR|RRR|aHR|aOR|sHR)\b|hazard|odds|risk ratio|tỷ số|tỉ số", re.I)


def can_trich(it: Dict[str, Any], dinh_danh: Tuple[str, str], quyet_dinh: Sequence[str] = ("apply",)) -> Optional[str]:
    """Nhóm của một mục cần trích: "A" chỉ có số tương đối · "B" không có số · None = không thuộc phạm vi. Mặc định chỉ mục
    «Áp dụng» (lượt 17/12/2026); `quyet_dinh=("consider",)` cho gói gộp «Cân nhắc» (`hoan_thien_api.py`)."""
    if it.get("decision") not in quyet_dinh or it.get("normativeBasis"):
        return None
    if _CHUAN_MUC.search(str(it.get("design") or "")):
        return None
    if not (dinh_danh[0] or dinh_danh[1]):
        return None
    chu = " ".join(str(x) for x in (it.get("effectText") or "", it.get("effect") or "") if x)
    if _DA_TUYET_DOI.search(chu):
        return None
    return "A" if _TUONG_DOI.search(chu) else "B"


# ── nạp mô-đun anh em ─────────────────────────────────────────────────────────────────────────────────────────────
def _nap(ten: str, duong: Path):
    if ten in sys.modules:
        return sys.modules[ten]
    sp = importlib.util.spec_from_file_location(ten, duong)
    if sp is None or sp.loader is None:
        raise ImportError(str(duong))
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    if str(Path(duong).parent) not in sys.path:
        sys.path.insert(0, str(Path(duong).parent))
    sp.loader.exec_module(m)
    return m


def xo():
    """Bộ đọc dashboard của bản sao Obsidian — một nguồn cho «bản hiện hành», định danh mục, dashboard mẫu."""
    return _nap("_hqtd_xo", REPO / "tools" / "xuat_obsidian.py")


def kna():
    """Cổng quyền gửi toàn văn + bóc đoạn (kể cả dòng bảng)."""
    return _nap("_hqtd_kna", REPO / "tools" / "kiem_ngu_nghia_api.py")


def tbc():
    """Cửa ra trình bày chung (`chuan_hoa_md`) — báo cáo Markdown là điểm bất động của chuẩn toàn hệ."""
    return _nap("_hqtd_tbc", REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "trinh_bay_chuan.py")


def goc_du_lieu(chi_dinh: Optional[str] = None) -> Path:
    """Thư mục chứa `EBM-Dashboards` (dữ liệu ngoài git): chỉ định > `git config ebm.cayChinh` > repo này."""
    if chi_dinh:
        return Path(chi_dinh).expanduser().resolve()
    try:
        r = subprocess.run(["git", "-C", str(REPO), "config", "ebm.cayChinh"], capture_output=True, text=True, timeout=10)
        p = Path(r.stdout.strip())
        if r.stdout.strip() and (p / "EBM-Dashboards").is_dir():
            return p
    except (OSError, subprocess.SubprocessError):
        pass
    return REPO


def nap_cau_noi(goc: Path):
    """Cầu nối API dùng chung của repo y khoa; vắng ⇒ None."""
    d = Path(os.environ["EBM_CAU_NOI_API"]) if os.environ.get("EBM_CAU_NOI_API") else \
        goc / "medical-ebm-automation" / "tools" / "api_claude_nc.py"
    return _nap("_hqtd_cau_noi", d) if d.is_file() else None


def nap_bo_tinh(goc: Path):
    """Bộ tính lâm sàng `clinical_calc` (NNT/ARR Altman 1998) — ENGINE duy nhất của con số này; vắng ⇒ None (không tính)."""
    d = goc / "medical-ebm-automation" / "tools" / "clinical_calc.py"
    return _nap("_hqtd_calc", d) if d.is_file() else None


# ── gom mục theo nguồn ──────────────────────────────────────────────────────────────────────────────────────────────
def ban_hien_hanh(dash: Path) -> List[Path]:
    """Mỗi lát cắt chủ đề giữ đúng bản có ngày lớn nhất trong tên — cùng quy ước với bản sao Obsidian."""
    X = xo()
    moi: Dict[str, Tuple[Tuple[str, str], Path]] = {}
    for f in dash.glob("WebDashboard_*.html"):
        k = (str(X.ngay_trong_ten(f.name)), f.name)
        lc = X.lat_cat(f.name)
        if lc not in moi or k > moi[lc][0]:
            moi[lc] = (k, f)
    return sorted(p for _, p in moi.values())


def gom_nguon(dash: Path, quyet_dinh: Sequence[str] = ("apply",)) -> Dict[str, Dict[str, Any]]:
    """{khoá nguồn: {"pmid", "doi", "muc": [mục cần trích]}} — khoá "pmid:<n>" hoặc "doi:<x>"."""
    X = xo()
    ra: Dict[str, Dict[str, Any]] = {}
    for f in ban_hien_hanh(dash):
        d, _loi = X.doc_dashboard(f)
        if not d or (d.get("meta") or {}).get("kind") == "cong-cu" or X.la_mau_gia(d):
            continue
        for it in d.get("items") or []:
            pmid, doi = X.dinh_danh_muc(it)
            nhom = can_trich(it, (pmid, doi), quyet_dinh)
            if not nhom:
                continue
            k = ("pmid:" + pmid) if pmid else ("doi:" + doi.lower())
            n = ra.setdefault(k, {"pmid": pmid or "", "doi": doi or "", "muc": []})
            n["doi"] = n["doi"] or doi or ""
            n["muc"].append({"tep": f.name, "id": str(it.get("id") or ""), "nhom": nhom,
                             "tieu_de": str(it.get("title") or ""), "hieu_qua": str(it.get("effectText") or ""),
                             "thiet_ke": str(it.get("design") or ""), "quan_the": str(it.get("population") or ""),
                             "pico": it.get("pico") if isinstance(it.get("pico"), dict) else {},
                             "nguon": str(it.get("source") or "")})
    return ra


def chon_tep_gui(pmid: str, doi: str, kho: Path, quyen: Callable[[Path, str], Tuple[bool, str]]) -> Dict[str, Any]:
    """Tệp kho được PHÉP gửi (ưu tiên PMC XML) và có đủ chữ; không có ⇒ `tep` None kèm lý do từng tệp."""
    if not pmid:
        return {"tep": None, "ly_do": "nguồn không có PMID — kho toàn văn xếp theo PMID"}
    ung = sorted(kho.glob(f"PMID-{pmid}_*"), key=lambda f: (f.suffix.lower() != ".xml", f.name))
    if not ung:
        return {"tep": None, "ly_do": "kho không có toàn văn"}
    tu_choi = []
    for f in ung:
        ok, ly = quyen(f, doi)
        if not ok:
            tu_choi.append(f"{f.name}: {ly}")
            continue
        if len(van_ban_tep(f)) < KY_TU_TOI_THIEU:
            tu_choi.append(f"{f.name}: bóc được dưới {KY_TU_TOI_THIEU} ký tự")
            continue
        return {"tep": f, "ly_do": ly}
    return {"tep": None, "ly_do": "không tệp nào được phép gửi — " + "; ".join(tu_choi)}


def van_ban_tep(f: Path) -> str:
    return "\n".join(kna().boc_doan_toan_van(f, co_bang=True))


def _cat_tran(t: str) -> Tuple[str, bool]:
    return (t[:TRAN_KY_TU_GUI], True) if len(t) > TRAN_KY_TU_GUI else (t, False)


def van_ban_gui(f: Path) -> Tuple[str, bool]:
    return _cat_tran(van_ban_tep(f))


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def van_ban_khop_bam(f: Optional[Path], bam: str) -> Optional[Tuple[str, bool]]:
    """(chữ, bị cắt?) của tệp ĐÚNG như lúc gửi API: thử cách rút hiện nay, rồi cách rút trước 27/12/2026 (chưa giữ số mũ, số chú thích). Kết quả
    đã trả phí vẫn được kiểm trên đúng chữ mô hình đã đọc. Không cách nào trùng băm ⇒ None: tệp trong kho đã đổi."""
    if not f or not Path(f).is_file():
        return None
    for lay in (lambda: van_ban_tep(Path(f)), lambda: "\n".join(kna().boc_doan_toan_van(Path(f), co_bang=True, cu=True))):
        t, cat = _cat_tran(lay())
        if sha(t) == str(bam or ""):
            return t, cat
    return None


def dung_chu_da_gui(n: Dict[str, Any], bam: str) -> Optional[Dict[str, Any]]:
    """Nguồn `n` với đúng chữ đã gửi lúc gọi API (băm `bam`); chữ trong kho không còn như lúc gửi ⇒ None."""
    if n["sha"] == bam:
        return n
    vb = van_ban_khop_bam(n.get("duong"), bam)
    return dict(n, van_ban=vb[0], cat=vb[1], sha=bam) if vb else None


# ── lời nhắn ────────────────────────────────────────────────────────────────────────────────────────────────────────
HE_THONG = """Bạn là người trích xuất số liệu thử nghiệm lâm sàng cho một bác sĩ ngoại trú. Bạn nhận TOÀN VĂN một bài báo \
(đoạn văn và từng dòng bảng; dòng bảng có dạng «[TABLE n — chú thích] ô | ô | ô») cùng các khuyến cáo trích bài này.

Việc của bạn: với MỖI khuyến cáo, tìm kết cục NHỊ PHÂN chính đúng với khuyến cáo (tử vong, biến cố, nhập viện, đáp ứng, \
lui bệnh…) và CHÉP số liệu của TỪNG NHÁNH: số người có biến cố và số người của nhánh, hoặc tỷ lệ % của nhánh (kể cả tỷ lệ \
tích luỹ Kaplan–Meier tại một thời điểm). Ưu tiên kết cục chính và phân tích theo ý định điều trị.

LUẬT CỨNG
- KHÔNG tính toán gì (không NNT, không hiệu số, không quy đổi). Chỉ CHÉP số có trong bài.
- Mỗi con số bạn khai PHẢI nằm trong `trich_nguyen_van` — tối đa 3 đoạn, mỗi đoạn CHÉP ĐÚNG TỪNG KÝ TỰ từ văn bản được \
cung cấp (một câu hoặc một dòng bảng). Không diễn đạt lại, không gộp hai chỗ thành một đoạn.
- Không chắc nhánh nào là can thiệp, kết cục không nhị phân (trung bình, điểm số), chỉ có HR/RR/OR mà không có số từng \
nhánh, hoặc không tìm thấy ⇒ đưa khuyến cáo đó vào `khong_tim_thay` với lý do. Không đoán.
- `huong`: "xau" nếu biến cố là điều KHÔNG mong muốn (tử vong, đột quỵ, nhập viện, đợt cấp…); "tot" nếu là điều mong muốn \
(lui bệnh, đáp ứng, hồi phục chức năng…).
- Số người dùng số nguyên; tỷ lệ % dùng số thập phân như trong bài (dấu chấm thập phân). Không có thì để null.

TRẢ LỜI CHỈ MỘT KHỐI JSON, đúng khuôn:
{"ket_cuc": [{"muc_id": ["ITEM-.."], "ten_ket_cuc": "...", "thoi_diem": "...", "huong": "xau|tot",
  "nhom_can_thiep": {"ten": "...", "so_bien_co": 0, "so_nguoi": 0, "ty_le_phan_tram": null},
  "nhom_chung": {"ten": "...", "so_bien_co": 0, "so_nguoi": 0, "ty_le_phan_tram": null},
  "hieu_qua_tuong_doi": {"loai": "HR|RR|OR", "gia_tri": 0.0, "ktc_duoi": 0.0, "ktc_tren": 0.0} ,
  "trich_nguyen_van": ["..."], "vi_tri": "Table 2 / Results"}],
 "khong_tim_thay": [{"muc_id": "ITEM-..", "ly_do": "..."}]}
`hieu_qua_tuong_doi` để null nếu bài không báo hoặc không nằm trong đoạn trích."""


def noi_dung(nguon: Dict[str, Any], van_ban: str, cat: bool) -> str:
    muc = [{"muc_id": m["id"], "khuyen_cao": m["tieu_de"], "hieu_qua_hien_ghi": m["hieu_qua"], "thiet_ke": m["thiet_ke"],
            "quan_the": m["quan_the"], "PICO": {k: (v[0] if isinstance(v, list) and v else v) for k, v in m["pico"].items()}}
           for m in _muc_duy_nhat(nguon["muc"])]
    dau = "PMID " + nguon["pmid"] + (" · DOI " + nguon["doi"] if nguon.get("doi") else "")
    the_toan_van = '<toan_van da_cat="co">' if cat else "<toan_van>"
    return ('<khuyen_cao nguon="' + dau + '">\n' + json.dumps(muc, ensure_ascii=False, indent=1)
            + "\n</khuyen_cao>\n\n" + the_toan_van + "\n" + van_ban + "\n</toan_van>")


def _muc_duy_nhat(ds: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Một mục id có thể lặp ở nhiều dashboard (cùng nguồn) — gửi model một lần mỗi (id, tiêu đề)."""
    thay, ra = set(), []
    for m in ds:
        k = (m["id"], m["tieu_de"])
        if k not in thay:
            thay.add(k)
            ra.append(m)
    return ra


def custom_id(khoa: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", khoa)[:64]


# ── kiểm và tính (tất định) ─────────────────────────────────────────────────────────────────────────────────────────
_SO = re.compile(r"\d{1,3}(?:[,\u2009\u202f\u00a0 ]\d{3})+(?:\.\d+)?")
_SO_DON = re.compile(r"\d+(?:\.\d+)?")
_DON_VI = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
           "seventeen eighteen nineteen").split()
_CHUC = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_SO_CHU = re.compile(r"\b(" + "|".join(_CHUC) + r")(?:[-\s](" + "|".join(_DON_VI[1:10]) + r"))?\b|\b("
                     + "|".join(_DON_VI) + r")\b", re.I)


def _so_mu():
    return _nap("so_mu", Path(__file__).resolve().parent / "so_mu.py")


def so_trong(van: str) -> set:
    """Mọi con số trong một đoạn (chấm giữa «6·2» của Lancet = dấu thập phân; «1,577» / «1 577» = phân cách nghìn;
    số 0–99 viết bằng chữ tiếng Anh — «Thirty-five of the 73» = 35).
    Lấy CẢ hai cách đọc của cụm có phân cách (1577 và 1, 577) — mọi giá trị đều là dãy chữ số có thật trong đoạn."""
    v = _so_mu().doc_so_bai(van).replace("·", ".").replace("\u2212", "-")      # «0.85²⁰» là 0.85, «10⁹» không phải số 10
    ra = set()
    for m in list(_SO.finditer(v)) + list(_SO_DON.finditer(v)):
        try:
            ra.add(round(float(re.sub(r"[,\u2009\u202f\u00a0 ]", "", m.group(0))), 6))
        except ValueError:
            continue
    for m in _SO_CHU.finditer(v):
        if m.group(1):
            ra.add(float(_CHUC[m.group(1).lower()] + (_DON_VI.index(m.group(2).lower()) if m.group(2) else 0)))
        else:
            ra.add(float(_DON_VI.index(m.group(3).lower())))
    return ra


def _so(x: Any) -> Optional[float]:
    if x is None or isinstance(x, bool):
        return None
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _nhanh(nh: Any, ten_nhanh: str, so_trich: set, loi: List[str]) -> Optional[Dict[str, Any]]:
    """Một nhánh đã kiểm: {"ten", "e", "n", "p"} (p = tỷ lệ 0–1), hoặc None (ghi lỗi)."""
    if not isinstance(nh, dict):
        loi.append(f"{ten_nhanh}: thiếu")
        return None
    e, n, p = _so(nh.get("so_bien_co")), _so(nh.get("so_nguoi")), _so(nh.get("ty_le_phan_tram"))
    for ten, x in (("số biến cố", e), ("số người", n), ("tỷ lệ %", p)):
        if x is not None and round(x, 6) not in so_trich:
            loi.append(f"{ten_nhanh}: {ten} {x:g} KHÔNG có trong đoạn trích")
    if e is not None and n is not None:
        if e != int(e) or n != int(n) or n <= 0 or not 0 <= e <= n:
            loi.append(f"{ten_nhanh}: số biến cố/số người không hợp lệ ({e:g}/{n:g})")
            return None
        if p is not None and abs(100 * e / n - p) > LECH_PHAN_TRAM_TOI_DA:
            loi.append(f"{ten_nhanh}: {p:g}% không khớp {int(e)}/{int(n)} = {100 * e / n:.1f}%")
        return {"ten": str(nh.get("ten") or ""), "e": int(e), "n": int(n), "p": e / n}
    if p is not None and 0 <= p <= 100:
        return {"ten": str(nh.get("ten") or ""), "e": None, "n": None, "p": p / 100}
    loi.append(f"{ten_nhanh}: cần số biến cố + số người, hoặc tỷ lệ %")
    return None


def kiem_ket_cuc(kc: Any, van_ban: str, muc_hop_le: set, calc, co_nguyen_van: Callable[[str, str], bool]) -> Dict[str, Any]:
    """Kiểm MỘT kết cục model trả và tính con số tuyệt đối. Trả {"dat": bool, "loi": [...], ...}. Bất đối xứng: thiếu
    hay sai bất kỳ điều kiện nào ⇒ «không đạt» kèm lý do — không bao giờ tự sửa số của model."""
    loi: List[str] = []
    if not isinstance(kc, dict):
        return {"dat": False, "loi": ["kết cục không phải đối tượng JSON"]}
    ids = kc.get("muc_id")
    ids = [ids] if isinstance(ids, str) else [str(x) for x in ids or [] if isinstance(x, (str, int))]
    ids = [i for i in ids if i in muc_hop_le]
    ra: Dict[str, Any] = {"muc_id": ids, "ten_ket_cuc": str(kc.get("ten_ket_cuc") or "").strip(),
                          "thoi_diem": str(kc.get("thoi_diem") or "").strip(), "vi_tri": str(kc.get("vi_tri") or "").strip()}
    if not ids:
        loi.append("không gắn với khuyến cáo nào của nguồn này")
    trich = kc.get("trich_nguyen_van")
    trich = [trich] if isinstance(trich, str) else [str(t) for t in trich or [] if isinstance(t, str)]
    trich = [t for t in trich if t.strip()][:3]
    ra["trich_nguyen_van"] = trich
    if not trich:
        loi.append("không có đoạn trích nguyên văn")
    sai = [t for t in trich if not co_nguyen_van(t, van_ban)]
    if sai:
        loi.append(f"{len(sai)} đoạn trích KHÔNG có nguyên văn trong toàn văn đã gửi")
    so_trich = set().union(*(so_trong(t) for t in trich)) if trich else set()
    huong = kc.get("huong")
    if huong not in ("xau", "tot"):
        loi.append("chiều kết cục (xau/tot) không hợp lệ")
    ci = _nhanh(kc.get("nhom_can_thiep"), "nhánh can thiệp", so_trich, loi)
    cc = _nhanh(kc.get("nhom_chung"), "nhánh chứng", so_trich, loi)
    tuong = kc.get("hieu_qua_tuong_doi")
    if isinstance(tuong, dict) and _so(tuong.get("gia_tri")) is not None:
        vals = [_so(tuong.get(k)) for k in ("gia_tri", "ktc_duoi", "ktc_tren")]
        if all(v is None or round(v, 6) in so_trich for v in vals) and str(tuong.get("loai") or "") in ("HR", "RR", "OR"):
            ra["hieu_qua_tuong_doi"] = {"loai": tuong["loai"], "gia_tri": vals[0], "ktc": vals[1:]}
        # Số tương đối không nằm trong đoạn trích ⇒ chỉ bỏ phần đó (không phải điều kiện của con số tuyệt đối).
    if not ra["ten_ket_cuc"]:
        loi.append("thiếu tên kết cục")
    if loi or ci is None or cc is None:
        return dict(ra, dat=False, loi=loi or ["thiếu nhánh"])
    if calc is None:
        return dict(ra, dat=False, loi=["không nạp được bộ tính clinical_calc — không tính (fail-closed)"])
    ra["nhom_can_thiep"], ra["nhom_chung"], ra["huong"] = ci, cc, huong
    if None not in (ci["e"], ci["n"], cc["e"], cc["n"]):
        try:
            k = calc.nnt_from_counts(cc["e"], cc["n"], ci["e"], ci["n"])
        except Exception as exc:  # noqa: BLE001 — bộ tính từ chối ⇒ không đạt, không tự tính thay
            return dict(ra, dat=False, loi=[f"bộ tính từ chối: {exc}"])
        chenh, kt = float(k["arr"]), [float(x) for x in k.get("arr_ci") or []] or None
        ra["phuong_phap"] = "số biến cố/số người hai nhánh — clinical_calc.nnt_from_counts (Altman 1998, KTC Wald)"
    else:
        chenh, kt = cc["p"] - ci["p"], None
        ra["phuong_phap"] = "hiệu hai tỷ lệ % do bài báo công bố — không có KTC"
    # Quy về «lợi ích»: biến cố xấu ⇒ chứng − can thiệp; biến cố tốt ⇒ can thiệp − chứng.
    loi_ich = chenh if huong == "xau" else -chenh
    kt_li = (sorted([kt[0], kt[1]]) if huong == "xau" else sorted([-kt[1], -kt[0]])) if kt else None
    ra.update({"nguy_co_can_thiep_1000": ci["p"] * 1000, "nguy_co_chung_1000": cc["p"] * 1000,
               "loi_ich_1000": loi_ich * 1000, "ktc_loi_ich_1000": [x * 1000 for x in kt_li] if kt_li else None})
    ra["nnt"] = None
    ly = ly_do_khong_nnt(loi_ich, kt_li, ra.get("hieu_qua_tuong_doi"), ci["p"] - cc["p"])
    if ly:
        ra["ghi_nnt"] = ly
    else:
        ra["nnt"] = math.ceil(1 / abs(loi_ich) - 1e-9)
        ra["loai_nnt"] = "NNT" if loi_ich > 0 else "NNH"
        ra["nnt_chinh_xac"] = 1 / abs(loi_ich)
        ra["nnt_uoc_diem"] = kt_li is None
    return dict(ra, dat=True, loi=[])


def ly_do_khong_nnt(loi_ich: float, kt_li: Optional[List[float]], tuong: Optional[Dict[str, Any]],
                    ct_tru_chung: float) -> str:
    """Lý do KHÔNG nêu NNT/NNH đơn nhất ("" = được nêu). Bảo thủ có chủ ý (Altman 1998, PMID 9804726):
    - KTC 95% của chênh lệch tuyệt đối (từ số biến cố/số người) vắt qua 0;
    - KTC 95% của hiệu quả tương đối bài báo báo (HR/RR/OR — đã hiệu chỉnh, tính cụm, tính thời gian) vắt qua 1, kể cả khi
      KTC Wald trên số thô không vắt 0 (KTC thô hẹp giả ở thử nghiệm cụm, bỏ qua hiệu chỉnh);
    - chiều hiệu quả tương đối ngược chiều chênh lệch tuyệt đối (bài có thể báo theo chiều khác — không đoán);
    - chỉ có tỷ lệ % từng nhánh mà không có KTC nào (không biết khác biệt có vượt nhiễu ngẫu nhiên hay không)."""
    if loi_ich == 0:
        return "hai nhánh bằng nhau — không có NNT"
    if kt_li and kt_li[0] <= 0 <= kt_li[1]:
        return "KTC 95% của chênh lệch vắt qua 0 — không có NNT/NNH đơn nhất"
    ktc = [x for x in ((tuong or {}).get("ktc") or []) if x is not None]
    if len(ktc) == 2:
        if min(ktc) <= 1 <= max(ktc):
            return f"KTC 95% của {tuong['loai']} bài báo báo vắt qua 1 — không có NNT/NNH đơn nhất"
        if (tuong["gia_tri"] > 1) != (ct_tru_chung > 0):
            return f"chiều {tuong['loai']} ngược chiều chênh lệch tuyệt đối — không nêu NNT/NNH"
    elif kt_li is None:
        return "chỉ có tỷ lệ % từng nhánh, không có KTC — không nêu NNT/NNH đơn nhất"
    return ""


def _vn(x: float) -> str:
    """Số kiểu Việt: phẩy thập phân, chấm ngăn nghìn; dưới 10 giữ một chữ số lẻ (3,4 ca/1.000 khác 3 ca)."""
    le = 1 if abs(x) < 10 else 0
    return f"{x:,.{le}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def _vn3(x: float) -> str:
    """Tỷ số (HR/RR/OR) giữ đúng số chữ số bài báo in, đổi dấu chấm thập phân sang phẩy."""
    return f"{x:g}".replace(".", ",")


def _thuong(s: str) -> str:
    """Hạ chữ đầu câu khi tên kết cục đứng giữa câu; giữ nguyên chữ viết tắt (MACE, LDL-C) và từ có số."""
    dau = s.split(" ")[0]
    return s if sum(c.isupper() for c in dau) > 1 or any(c.isdigit() for c in dau) else s[:1].lower() + s[1:]


def _doi_chieu(loi_ich: float, huong: str) -> str:
    """«bớt 33» / «thêm 3» — chiều THẬT của số người gặp (kết cục xấu) hay đạt (kết cục tốt). `loi_ich` luôn tính theo lợi ích, nên kết cục
    xấu có lợi ích âm là «thêm người gặp»; in thẳng số âm của lợi ích làm người đọc hiểu ngược (23/12/2026: 21 câu ở 17 bảng ghi ngược)."""
    if round(loi_ich, 1) == 0:
        return "0"
    return ("bớt " if (loi_ich > 0) == (huong == "xau") else "thêm ") + _vn(abs(loi_ich))


def _khoang_chu(ktc: Sequence[float], huong: str) -> str:
    """Khoảng tin cậy của số người trên 1.000, đọc được chiều: «bớt 6 đến 60» khi cùng phía, «từ thêm 3 đến bớt 20» khi vắt qua 0."""
    a, b = sorted(ktc)
    if round(a, 1) < 0 < round(b, 1) or 0 in (round(a, 1), round(b, 1)):
        return f"từ {_doi_chieu(a, huong)} đến {_doi_chieu(b, huong)}"
    nho, lon = sorted((a, b), key=abs)
    return f"{_doi_chieu(nho, huong)} đến {_vn(abs(lon))}"


def cau_de_xuat(k: Dict[str, Any], pmid: str) -> str:
    """Câu tiếng Việt đề xuất cho chữ hiệu quả — chỉ dựng từ số đã kiểm (tất định), viết cho người đang khám đọc một lần là hiểu."""
    ci, cc, xau = k["nhom_can_thiep"], k["nhom_chung"], k["huong"] == "xau"
    s = ("Tính trên 1.000 người" + (f" ({k['thoi_diem']})" if k.get("thoi_diem") else "") + f", {_thuong(k['ten_ket_cuc'])}: "
         + f"{_vn(k['nguy_co_can_thiep_1000'])} ở nhóm {ci['ten'] or 'can thiệp'} so với {_vn(k['nguy_co_chung_1000'])} ở nhóm {cc['ten'] or 'chứng'}")
    li = k["loi_ich_1000"]
    s += ", không chênh lệch" if round(li, 1) == 0 else f", tức {_doi_chieu(li, k['huong'])} người" + ("" if xau else " đạt kết cục")
    if k.get("ktc_loi_ich_1000"):
        s += f" (khoảng tin cậy 95%: {_khoang_chu(k['ktc_loi_ich_1000'], k['huong'])})"
    if k.get("nnt"):
        nghia = {("NNT", True): "điều trị khoảng %d người để tránh cho một người", ("NNT", False): "điều trị khoảng %d người thì thêm một người đạt",
                 ("NNH", True): "cứ khoảng %d người dùng thì thêm một người gặp", ("NNH", False): "cứ khoảng %d người dùng thì bớt một người đạt"}
        s += f"; {k['loai_nnt']} {k['nnt']}, nghĩa là " + nghia[(k["loai_nnt"], xau)] % k["nnt"]
        if k.get("nnt_uoc_diem"):
            s += f" (ước điểm từ tỷ lệ %; khoảng tin cậy 95% của {k['hieu_qua_tuong_doi']['loai']} không chứa mức không khác nhau)"
    elif k.get("ghi_nnt"):
        s += "; " + k["ghi_nnt"]
    tuong = k.get("hieu_qua_tuong_doi")
    if tuong and len([x for x in tuong.get("ktc") or [] if x is not None]) == 2:
        s += f". {tuong['loai']} {_vn3(tuong['gia_tri'])} (khoảng tin cậy 95% {_vn3(tuong['ktc'][0])}–{_vn3(tuong['ktc'][1])})"
    return s + f". Nguồn: PMID {pmid}" + (f", {k['vi_tri']}" if k.get("vi_tri") else "") + "."


# ── chạy ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def chuan_bi(goc: Path, chi_pmid: Sequence[str] = (),
             quyet_dinh: Sequence[str] = ("apply",)) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """(nguồn gửi được, nguồn không gửi được) — nguồn gửi được mang chữ gửi, băm, tệp."""
    dash = goc / "EBM-Dashboards"
    quyen = kna().ham_quyen_theo_thu_muc(dash)
    gui, khong = [], []
    for k, n in sorted(gom_nguon(dash, quyet_dinh).items()):
        if chi_pmid and n["pmid"] not in chi_pmid:
            continue
        t = chon_tep_gui(n["pmid"], n["doi"], dash / "toan_van_oa", quyen)
        n = dict(n, khoa=k, cid=custom_id(k))
        if t["tep"] is None:
            khong.append(dict(n, ly_do=t["ly_do"]))
            continue
        vb, cat = van_ban_gui(t["tep"])
        gui.append(dict(n, tep=t["tep"].name, duong=t["tep"], quyen=t["ly_do"], van_ban=vb, cat=cat, sha=sha(vb)))
    return gui, khong


def tham_so(API, n: Dict[str, Any]) -> Dict[str, Any]:
    return API.tham_so(noi_dung(n, n["van_ban"], n["cat"]), he_thong=HE_THONG, model=MODEL, max_tokens=MAX_TOKENS,
                       effort=EFFORT)


def doc_tra_loi(n: Dict[str, Any], van: str, calc, API) -> Dict[str, Any]:
    """Kết quả một nguồn từ câu trả lời thô: kết cục đạt / không đạt + mục không tìm thấy."""
    try:
        js = API.doc_json(van)
    except Exception as exc:  # noqa: BLE001 — JSON hỏng ⇒ nguồn lỗi (đã gửi lại một lần ở vòng API)
        return {"loi_doc": str(exc)[:200], "ket_cuc": [], "khong_tim_thay": []}
    if not isinstance(js, dict):
        return {"loi_doc": "JSON không phải đối tượng", "ket_cuc": [], "khong_tim_thay": []}
    hop_le = {m["id"] for m in n["muc"]}
    kc = [kiem_ket_cuc(x, n["van_ban"], hop_le, calc, API.co_nguyen_van) for x in js.get("ket_cuc") or []]
    for k in kc:
        if k.get("dat"):
            k["de_xuat"] = cau_de_xuat(k, n["pmid"])
    ktt = [x for x in js.get("khong_tim_thay") or [] if isinstance(x, dict)]
    return {"ket_cuc": kc, "khong_tim_thay": [{"muc_id": str(x.get("muc_id") or ""), "ly_do": str(x.get("ly_do") or "")}
                                                 for x in ktt]}


def vuot_tran(da_chi: float, uoc_toi_da: Optional[float], tran: float) -> bool:
    """True ⇒ KHÔNG nộp. Ước tối đa không tính được ⇒ coi là vượt (fail-closed)."""
    return uoc_toi_da is None or da_chi + uoc_toi_da > tran + 1e-9


def chon_lo_con(uoc: Sequence[Optional[float]], da_chi: float, tran: float) -> List[int]:
    """Chỉ số các yêu cầu nộp ở batch kế: lấy lần lượt chừng nào «đã chi + tổng ước TỐI ĐA đã chọn» còn ≤ trần.
    Yêu cầu không ước được (None) không bao giờ được chọn (fail-closed)."""
    chon: List[int] = []
    tong = 0.0
    for i, u in enumerate(uoc):
        if u is not None and not vuot_tran(da_chi + tong, u, tran):
            chon.append(i)
            tong += u
    return chon


def chay_api(API, gui: List[Dict[str, Any]], *, tran: float, duyet: str, thu_muc_lo: Path,
             goi_lo: Optional[Callable] = None, client: Any = None, tham_so_fn: Optional[Callable] = None,
             model: Optional[str] = None, effort: Optional[str] = None, nguon: str = NGUON) -> Tuple[int, Dict[str, Any]]:
    """Gửi các batch nối tiếp (mỗi batch chỉ nộp khi đã chi + ước TỐI ĐA của nó ≤ trần), gửi lại MỘT lần yêu cầu hỏng,
    lưu câu trả lời thô. Trả (mã, sổ lô). Công cụ khác dùng chung vòng này bằng `tham_so_fn(API, n)` (+ nhãn mô hình,
    effort, nguồn trong sổ chi) — mỗi phần tử `n` cần các khoá cid · khoa · pmid · tep · sha · cat · muc · van_ban."""
    tham_so_fn = tham_so_fn or tham_so
    model, effort = model or MODEL, effort or EFFORT
    if tran is None or tran <= 0:
        print("⛔ --goi-api cần --tran-usd > 0 (trần của bác sĩ)")
        return 3, {}
    if len((duyet or "").strip()) < LOI_DUYET_TOI_THIEU:
        print("⛔ --goi-api cần --duyet \"<nguyên văn lời duyệt của bác sĩ trong chat>\"")
        return 3, {}
    goi_lo = goi_lo or API.goi_lo
    da_chi_dau = float(API.doc_so_chi_phi().get("usd") or 0.0)
    os.environ["EBM_API_CLAUDE_TRAN_USD_THANG"] = f"{da_chi_dau + tran:.4f}"   # lớp (b)
    ten_lo = "lo_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    (thu_muc_lo / ten_lo).mkdir(parents=True, exist_ok=True)
    lo: Dict[str, Any] = {"ten": ten_lo, "bat_dau": dt.datetime.now().isoformat(timespec="seconds"), "duyet": duyet,
                          "tran_usd": tran, "model": model, "effort": effort, "da_chi_thang_luc_bat_dau": round(da_chi_dau, 6),
                          "nguon": {n["cid"]: {"khoa": n["khoa"], "pmid": n["pmid"], "tep": n["tep"], "sha": n["sha"],
                                               "cat": n["cat"]} for n in gui},
                          "batch": [], "ket_qua": {}}
    tep_lo = thu_muc_lo / f"{ten_lo}.json"

    def ghi() -> None:
        tep_lo.write_text(json.dumps(lo, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

    def da_chi() -> float:
        return float(API.doc_so_chi_phi().get("usd") or 0.0) - da_chi_dau
    ghi()
    # Nhiều mục trước, chữ ngắn trước: trần chặn giữa chừng thì phần đã chạy phủ được nhiều khuyến cáo nhất.
    thu_tu = sorted(gui, key=lambda n: (-len(n["muc"]), len(n["van_ban"])))
    ts = {n["cid"]: tham_so_fn(API, n) for n in thu_tu}
    uoc = {cid: API.uoc_toi_da(p, batch=True) for cid, p in ts.items()}
    con = [n["cid"] for n in thu_tu]
    lan = {cid: 0 for cid in con}
    ma, vong = 0, 0
    while con:
        vong += 1
        chi = da_chi()
        chon = [con[i] for i in chon_lo_con([uoc[c] for c in con], chi, tran)]
        if not chon:
            print(f"⛔ DỪNG vì trần: đã chi {chi:.2f} USD; không yêu cầu nào còn lại vừa trần {tran:.2f} USD theo ước TỐI ĐA "
                  f"— {len(con)} nguồn chưa gửi.")
            for c in con:
                lo["ket_qua"].setdefault(c, {"trang_thai": "chua_gui", "ly_do": "dừng vì trần chi của bác sĩ"})
            ma = 3
            break
        tong = sum(uoc[c] or 0 for c in chon)
        print(f"→ batch {vong} · {model} · {len(chon)} nguồn · ước TỐI ĐA {tong:.2f} USD · đã chi {chi:.2f}/{tran:.2f} USD",
              flush=True)
        truoc = da_chi()
        try:
            kq = goi_lo([(c, ts[c]) for c in chon], client=client, nguon=nguon)
        except API.HetNganSach as exc:
            print(f"⛔ cầu nối chặn (trần/tín dụng): {exc}")
            ma = 3
            break
        except API.LoiApi as exc:
            print(f"⛔ không nộp được batch: {type(exc).__name__}: {str(exc)[:200]}")
            ma = 2
            break
        lo["batch"].append({"vong": vong, "so_yeu_cau": len(chon), "usd": round(da_chi() - truoc, 6)})
        for cid in chon:
            lan[cid] += 1
            r = kq.get(cid)
            if r is None or isinstance(r, Exception):
                lo["ket_qua"][cid] = {"trang_thai": "loi", "lan": lan[cid],
                                      "ly_do": str(r)[:200] if r is not None else "không có kết quả"}
            else:
                (thu_muc_lo / ten_lo / f"{cid}.txt").write_text(r.van_ban or "", encoding="utf-8", newline="\n")
                lo["ket_qua"][cid] = {"trang_thai": "co_tra_loi", "lan": lan[cid], "token_vao": r.token_vao,
                                      "token_ra": r.token_ra, "stop_reason": r.stop_reason}
                try:
                    API.doc_json(r.van_ban)
                except Exception:  # noqa: BLE001 — JSON hỏng ⇒ gửi lại một lần
                    lo["ket_qua"][cid]["trang_thai"] = "json_hong"
            if lo["ket_qua"][cid]["trang_thai"] == "co_tra_loi" or lan[cid] >= 2:
                con.remove(cid)
        ghi()
    if ma == 0 and any(v.get("trang_thai") != "co_tra_loi" for v in lo["ket_qua"].values()):
        ma = 1
    lo["ket_thuc"] = dt.datetime.now().isoformat(timespec="seconds")
    lo["da_chi_lo_usd"] = round(da_chi(), 6)
    ghi()
    print(f"Sổ lô: {tep_lo.as_posix()} · đã chi {lo['da_chi_lo_usd']:.2f} USD / trần {tran:.2f} USD")
    return ma, dict(lo, _tep=str(tep_lo))


def tong_hop(gui: List[Dict[str, Any]], khong: List[Dict[str, Any]], lo: Dict[str, Any], thu_muc_lo: Path, calc,
             API) -> Dict[str, Any]:
    """Đọc câu trả lời thô đã lưu, kiểm từng kết cục — dùng chung cho lượt API và `--kiem-lai` (0 USD)."""
    ra = {"lo": lo.get("ten"), "duyet": lo.get("duyet"), "model": lo.get("model"), "da_chi_usd": lo.get("da_chi_lo_usd"),
          "nguon": [], "khong_gui": [{"khoa": n["khoa"], "muc": [f"{m['tep']}#{m['id']}" for m in n["muc"]],
                                      "ly_do": n["ly_do"]} for n in khong]}
    for n in gui:
        tep = thu_muc_lo / str(lo.get("ten")) / f"{n['cid']}.txt"
        muc = [{"tep": m["tep"], "id": m["id"], "tieu_de": m["tieu_de"], "nhom": m["nhom"], "thiet_ke": m.get("thiet_ke", "")}
               for m in n["muc"]]
        dong = {"khoa": n["khoa"], "pmid": n["pmid"], "tep_gui": n["tep"], "quyen": n["quyen"], "cat": n["cat"], "muc": muc}
        meta = (lo.get("nguon") or {}).get(n["cid"]) or {}
        n = dung_chu_da_gui(n, meta["sha"]) if meta.get("sha") else n
        if n is None:
            ra["nguon"].append(dict(dong, trang_thai="toan_van_da_doi",
                                    ly_do="chữ gửi lúc gọi API khác chữ hiện tại — không đối chiếu được, cần gọi lại"))
            continue
        if not tep.is_file():
            ly = ((lo.get("ket_qua") or {}).get(n["cid"]) or {}).get("ly_do") or "không có câu trả lời"
            ra["nguon"].append(dict(dong, trang_thai="loi_api", ly_do=ly))
            continue
        kq = doc_tra_loi(n, tep.read_text(encoding="utf-8"), calc, API)
        ra["nguon"].append(dict(dong, trang_thai="loi_doc" if kq.get("loi_doc") else "da_kiem", **kq))
    return ra


def _o(s: Any) -> str:
    return re.sub(r"\s+", " ", str(s or "")).replace("|", "\\|").strip()


def _usd(x: Any) -> str:
    return f"{float(x or 0):.2f}".replace(".", ",")


def _ly_do_chua_co(n: Dict[str, Any], mid: str) -> str:
    """Vì sao một mục của nguồn đã gửi chưa có con số tuyệt đối dùng được."""
    if n.get("ly_do") or n.get("loi_doc"):
        return n.get("ly_do") or ("không đọc được câu trả lời: " + str(n.get("loi_doc")))
    ly = [x["ly_do"] for x in n.get("khong_tim_thay") or [] if x.get("muc_id") == mid]
    if ly:
        return " ".join(ly)
    if any(mid in (k.get("muc_id") or []) for k in n.get("ket_cuc") or []):
        return "kết cục trả về không đạt kiểm (xem bảng trên)"
    return "mô hình không trả kết cục cho mục này"


def dung_bao_cao(th: Dict[str, Any], ngay: str) -> str:
    kc = [(n, k) for n in th["nguon"] for k in n.get("ket_cuc") or []]
    dat = [(n, k) for n, k in kc if k.get("dat")]
    muc_co = {(m["tep"], m["id"]) for n, k in dat for m in n["muc"] if m["id"] in k["muc_id"]}
    kc_khac = {(m["id"], m["tieu_de"]) for n, k in dat for m in n["muc"] if m["id"] in k["muc_id"]}
    tong_muc = sum(len(n["muc"]) for n in th["nguon"]) + sum(len(n["muc"]) for n in th["khong_gui"])
    L = [f"# Hiệu quả tuyệt đối — ứng viên chờ bác sĩ duyệt ({ngay})", "",
         "> **Ứng viên — chưa ghi vào dashboard nào.** Claude Opus 5.5 chỉ CHÉP số liệu từng nhánh kèm đoạn trích nguyên văn; "
         "máy kiểm đoạn trích có thật trong toàn văn đã gửi, mọi con số nằm trong đoạn trích, rồi tính bằng bộ tính "
         "`clinical_calc` (NNT làm tròn lên). NNT/NNH chỉ nêu khi cả KTC 95% của chênh lệch tuyệt đối không vắt qua 0 "
         "lẫn KTC 95% của HR/RR/OR bài báo báo không vắt qua 1. Số từ nghiên cứu quan sát hay so sánh không ngẫu nhiên "
         "là tỷ lệ thô, không phải hiệu quả nhân quả — xem cột Thiết kế. Không đổi quyết định, không đổi mức chứng cứ. "
         "Cần bác sĩ kiểm chứng.", "",
         f"- Lời duyệt: «{th.get('duyet') or ''}» · mô hình {th.get('model') or ''} · đã chi {_usd(th.get('da_chi_usd'))} USD",
         f"- Mục dashboard trong phạm vi: {tong_muc} (nguồn gửi được {len(th['nguon'])}, nguồn không được phép gửi "
         f"{len(th['khong_gui'])})",
         f"- Kết cục đạt kiểm: {len(dat)} / {len(kc)} · có NNT/NNH: {sum(1 for _, k in dat if k.get('nnt'))} · "
         f"mục dashboard có ít nhất một con số đạt kiểm: {len(muc_co)} ({len(kc_khac)} khuyến cáo khác nhau)", ""]
    L += ["## Đề xuất đạt kiểm", "",
          "| Dashboard · mục | Thiết kế (dashboard) | Đề xuất (tiếng Việt) | Đoạn trích nguyên văn | Cách tính |",
          "|---|---|---|---|---|"]
    for n, k in dat:
        for m in n["muc"]:
            if m["id"] in k["muc_id"]:
                L.append(f"| {_o(m['tep'])} · {_o(m['id'])} | {_o(m.get('thiet_ke'))} | {_o(k['de_xuat'])} | "
                         f"{_o(' … '.join(k['trich_nguyen_van']))} | {_o(k['phuong_phap'])} |")
    L += ["", "## Kết cục không đạt kiểm (không dùng)", "", "| Nguồn | Kết cục | Lý do |", "|---|---|---|"]
    for n, k in kc:
        if not k.get("dat"):
            L.append(f"| PMID {_o(n['pmid'])} | {_o(k.get('ten_ket_cuc'))} | {_o('; '.join(k.get('loi') or []))} |")
    L += ["", "## Mục đã gửi nhưng chưa có con số tuyệt đối dùng được", "", "| Nguồn | Dashboard · mục | Lý do |",
          "|---|---|---|"]
    for n in th["nguon"]:
        for m in n["muc"]:
            thieu = [x["ly_do"] for x in n.get("khong_tim_thay") or [] if x.get("muc_id") == m["id"]]
            if (m["tep"], m["id"]) not in muc_co:
                L.append(f"| PMID {_o(n['pmid'])} | {_o(m['tep'])} · {_o(m['id'])} | {_o(_ly_do_chua_co(n, m['id']))} |")
            elif thieu:   # đã có một phần con số; phần còn thiếu vẫn phải hiện
                L.append(f"| PMID {_o(n['pmid'])} | {_o(m['tep'])} · {_o(m['id'])} | "
                         f"{_o('Đã có một phần (bảng trên); phần còn thiếu: ' + ' '.join(thieu))} |")
    L += ["", "## Nguồn không được phép gửi cho API (cổng quyền toàn văn)", "", "| Nguồn | Mục dashboard | Lý do |",
          "|---|---|---|"]
    for n in th["khong_gui"]:
        L.append(f"| {_o(n['khoa'])} | {_o(', '.join(n['muc']))} | {_o(n['ly_do'])} |")
    L += ["", "Cần bác sĩ kiểm chứng."]
    return tbc().chuan_hoa_md("\n".join(L) + "\n")


def ghi_bao_cao(th: Dict[str, Any], dash: Path) -> Tuple[Path, Path]:
    ngay = dt.date.today()
    d = dash / "derivatives"
    d.mkdir(parents=True, exist_ok=True)
    md, js = d / f"HIEU-QUA-TUYET-DOI_{ngay:%Y%m%d}.md", d / f"HIEU-QUA-TUYET-DOI_{ngay:%Y%m%d}.json"
    md.write_text(dung_bao_cao(th, f"{ngay:%d/%m/%Y}"), encoding="utf-8", newline="\n")
    js.write_text(json.dumps(th, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return md, js


def in_chay_kho(API, gui: List[Dict[str, Any]], khong: List[Dict[str, Any]]) -> None:
    so_muc = sum(len(n["muc"]) for n in gui + khong)
    print(f"TRÍCH HIỆU QUẢ TUYỆT ĐỐI — {so_muc} khuyến cáo trong phạm vi · {len(gui) + len(khong)} nguồn · "
          f"gửi được {len(gui)} · không được phép gửi {len(khong)}")
    for n in gui:
        print(f"  ✓ PMID {n['pmid']} · {n['tep']} · {len(n['van_ban']):,} ký tự{' (ĐÃ CẮT)' if n['cat'] else ''} · "
              f"{len(n['muc'])} mục · {n['quyen']}")
    for n in khong:
        print(f"  ✗ {n['khoa']} · {len(n['muc'])} mục · {n['ly_do'][:160]}")
    if API is not None and gui:
        vao = sum(len(n["van_ban"]) for n in gui) / KY_TU_MOI_TOKEN_EN + 3_000 * len(gui)
        uoc = API.uoc_chi_phi(int(vao), TOKEN_RA_UOC * len(gui), MODEL, batch=True)
        toi_da = sum(API.uoc_toi_da(tham_so(API, n), batch=True) or 0 for n in gui)
        print(f"Ước chi phí (Batch, {MODEL}): ~{uoc:.2f} USD · trần chặn tính theo TỐI ĐA {toi_da:.2f} USD (toàn bộ max_tokens)")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Trích hiệu quả tuyệt đối qua Claude API (Batch) — chạy khô mặc định")
    ap.add_argument("--goi-api", action="store_true", help="GỌI API THẬT (tính phí)")
    ap.add_argument("--tran-usd", type=float, default=None, help="trần chi của bác sĩ cho lô này")
    ap.add_argument("--duyet", default="", help="nguyên văn lời duyệt của bác sĩ trong chat")
    ap.add_argument("--kiem-lai", default=None, help="sổ lô đã chạy: kiểm lại + dựng lại báo cáo (0 USD)")
    ap.add_argument("--goc-du-lieu", default=None, help="thư mục chứa EBM-Dashboards")
    ap.add_argument("--pmid", action="append", default=[], help="chỉ các PMID này (lặp được)")
    a = ap.parse_args(argv)
    goc = goc_du_lieu(a.goc_du_lieu)
    dash = goc / "EBM-Dashboards"
    if not dash.is_dir():
        print(f"⛔ Không thấy {dash.as_posix()} — chỉ định --goc-du-lieu.")
        return 2
    gui, khong = chuan_bi(goc, a.pmid)
    API = nap_cau_noi(goc)
    if not (a.goi_api or a.kiem_lai):
        in_chay_kho(API, gui, khong)
        print("CHẠY KHÔ — không gọi API. Gọi thật: --goi-api --tran-usd <N> --duyet \"<nguyên văn bác sĩ>\". Cần bác sĩ kiểm chứng.")
        return 0
    if API is None:
        print("⛔ Không thấy cầu nối medical-ebm-automation/tools/api_claude_nc.py — không đo được.")
        return 2
    calc = nap_bo_tinh(goc)
    if calc is None:
        print("⛔ Không thấy bộ tính medical-ebm-automation/tools/clinical_calc.py — không tính (fail-closed).")
        return 2
    CACHE.mkdir(parents=True, exist_ok=True)
    if a.kiem_lai:
        lo = json.loads(Path(a.kiem_lai).expanduser().read_text(encoding="utf-8"))
        ten = set(lo.get("nguon") or {})
        gui = [n for n in gui if n["cid"] in ten]
        ma = 0
    else:
        in_chay_kho(API, gui, khong)
        ma, lo = chay_api(API, gui, tran=a.tran_usd, duyet=a.duyet, thu_muc_lo=CACHE)
        if not lo:
            return ma
    th = tong_hop(gui, khong, lo, CACHE, calc, API)
    md, _js = ghi_bao_cao(th, dash)
    kc = [k for n in th["nguon"] for k in n.get("ket_cuc") or []]
    print(f"Kết cục đạt kiểm {sum(1 for k in kc if k.get('dat'))}/{len(kc)} · báo cáo {md.as_posix()}")
    print("Cần bác sĩ kiểm chứng.")
    return ma


if __name__ == "__main__":
    raise SystemExit(main())
