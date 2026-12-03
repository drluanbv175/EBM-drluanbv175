#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LỚP «NGHIÊN CỨU» CỦA BẢN SAO OBSIDIAN — nối hệ nghiên cứu G0–G10 với kho chứng cứ (02/12/2026).

Bác sĩ (02/12/2026): «Kết nối Obsidian với hệ thống nghiên cứu y khoa và cập nhật chứng cứ y khoa đã đạt trạng thái
hoàn thiện tốt nhất». ĐO trước khi làm: bản sao Obsidian chỉ có NỬA «cập nhật chứng cứ» (117 chủ đề · 2550 hồ sơ nguồn);
nửa «hệ nghiên cứu» KHÔNG có gì — hai đề tài thật (C1a, BTM) không hiện trong vault, và không ai thấy được đề tài nào đang
trích một bài đã bị rút hay đang dựa trên chủ đề chứng cứ vừa có bản cập nhật. Mô-đun này thêm lớp nối đó.

GIÁ TRỊ (đều CHỈ ĐỌC, hệ → vault):
  • `02 Nghiên cứu/<mã đề tài>.md` — trạng thái G0–G10 ĐO TRỰC TIẾP bằng công cụ chính thức `buoc_dang_mo.py --json`
    (chấm sống, chỉ đọc), sơ đồ cổng, gói chữ ký (chỉ ghi VAI cần ký), danh mục tài liệu tham khảo của đề tài.
  • Liên kết HAI CHIỀU với kho chứng cứ: ghi chú đề tài → hồ sơ nguồn `04 Bằng chứng/PMID n` và → các chủ đề chứng cứ có chung
    nguồn (xếp theo số nguồn chung); hồ sơ nguồn có thêm mục «Đề tài nghiên cứu trích nguồn này» (liên kết ngược).
  • Cờ đỏ cắt ngang hai hệ: nguồn mà đề tài trích đã bị rút / có quan ngại (theo chuỗi rút bài bất đối xứng của vault) ⇒
    khung đỏ ĐẦU ghi chú đề tài.
  • `01 Chỉ mục/Đề tài nghiên cứu.md` — bảng đề tài × cổng G0–G10, việc chờ chữ ký theo VAI.

RANH GIỚI (cộng thêm vào 8 ranh giới của `xuat_obsidian.py`; vi phạm là lỗi):
  A. CHỈ ĐỌC: không ghi vào `exports/`, sổ cái `approval_ledger*.json`, `study_meta.json`, sổ xác minh. Công cụ đo chạy
     `buoc_dang_mo.py` (tự khai «chỉ đọc — không ghi tệp, không ký, không đổi cờ»); tiến trình con đặt
     PYTHONDONTWRITEBYTECODE để không rải `__pycache__` vào cây OneDrive.
  B. KHÔNG KÝ, KHÔNG MỞ CỔNG, KHÔNG PHÁN: ghi chú đề tài là bản chụp tình trạng — chữ ký thật chỉ ở sổ cái qua
     `approve_gate.py`. Trạng thái in NGUYÊN theo công cụ đo (không tự suy «đã ký» từ `PASS`); «✅ Đã khoá» CHỈ khi công cụ
     báo `vi_tri=DA_KHOA` VÀ `da_khoa=true`. Không đo được ⇒ «⚪ không đo được», không phải «ổn» cũng không phải «lỗi».
  C. KHÔNG PII, KHÔNG DỮ LIỆU THÔ: chỉ tiêu đề đề tài, mã cổng, trạng thái, VAI người ký (không tên người), PMID/DOI của
     tài liệu tham khảo. Không đọc `data/`, phiếu khảo sát, `administrative`, `ho_so_don_vi`, khoá hay chữ ký.
  D. BẤT ĐỐI XỨNG rút bài: nguồn đề tài trích mà vault KHÔNG có hồ sơ ⇒ «chưa kiểm ở đây» (đề tài có biên nhận riêng
     `A12_RETRACTION_RECEIPT.json`); tuyệt đối không viết «chưa bị rút».
  E. ĐỀ TÀI GIẢ/TỔNG HỢP (`study_kind` synthetic…) không được soi — gương chỉ phản ánh đề tài thật.
  F. Không có repo y khoa trên máy (CI, phiên cloud, OneDrive chưa đồng bộ) ⇒ lớp này «không đo được» và lượt sinh GIỮ
     NGUYÊN các tệp lớp nghiên cứu của lần trước (không xoá, không bịa).

Chạy cả macOS lẫn Windows: `Path`, UTF-8, `sys.executable`/venv theo hệ điều hành, tiến trình con có hạn giờ.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Tiền tố số = THỨ TỰ ĐỌC trong danh sách tệp Obsidian (xem `xuat_obsidian.py`, khối hằng số thư mục). `THU_MUC_CHI_MUC` ở đây
# phải trùng `xuat_obsidian.THU_MUC_CHI_MUC` (không import ngược được: mô-đun kia nạp mô-đun này) — có test đối chiếu hai bên.
THU_MUC = "02 Nghiên cứu"
TIEN_TO = THU_MUC + "/"
THU_MUC_CHI_MUC = "01 Chỉ mục"
TEN_CHI_MUC = "Đề tài nghiên cứu"
DUONG_CHI_MUC = "%s/%s.md" % (THU_MUC_CHI_MUC, TEN_CHI_MUC)
CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"
CAC_CONG = ["G%d" % i for i in range(11)]
HAN_DO_GIAY = 180                 # tối đa cho MỘT lượt đo một đề tài (đo thật ~5 giây)
HAN_THU_LAI_GIAY = 3600           # đề tài lượt trước KHÔNG đo được: thử lại sau ≥ 1 giờ (và chỉ khi máy đủ điều kiện đo)
TRAN_BANG_TLTK = 200              # trần dòng bảng tài liệu tham khảo trong MỘT ghi chú
TRAN_CHU_DE_LIEN_QUAN = 20
HAN_BIEN_NHAN_NGAY = 30           # trạng thái rút bài có hạn 30 ngày (doctrine §6.4)
KIEU_GIA = {"synthetic_test", "synthetic", "gia_lap", "mock"}
TEN_CONG_CU = "buoc_dang_mo.py"
VENV_PY = Path.home() / ".ebm-venv" / ("Scripts" if os.name == "nt" else "bin") / ("python.exe" if os.name == "nt" else "python")

# vi_tri (công cụ đo trả) → (lớp Mermaid, biểu tượng, nhãn). Giá trị lạ KHÔNG bị đoán: hiện nguyên chuỗi, biểu tượng ❔.
VI_TRI = {
    "DA_KHOA": ("khoa", "✅", "Đã khoá"),
    "KHOA_NGOAI_THU_TU": ("khoangoai", "🟡", "Đã khoá ngoài thứ tự — kiểm lại khi khâu trước đổi"),
    "CHO_KY": ("ky", "✍️", "Chờ chữ ký người"),
    "KHAU_CAN_HOAN_THIEN": ("hoanthien", "🛠", "Khâu cần hoàn thiện"),
    "CHUA_LAM_TIEP": ("chan", "⏸", "Chưa làm tiếp (chờ khâu trước)"),
    "CHUA_TOI_LUOT": ("chua", "▫️", "Chưa tới lượt"),
}
MM_LOP = ("classDef khoa fill:#c8e6c9,stroke:#2e7d32,color:#000;"
          "classDef khoangoai fill:#fff9c4,stroke:#f9a825,color:#000;"
          "classDef ky fill:#ffe0b2,stroke:#ef6c00,color:#000;"
          "classDef hoanthien fill:#bbdefb,stroke:#1565c0,color:#000;"
          "classDef chan fill:#cfd8dc,stroke:#546e7a,color:#000;"
          "classDef chua fill:#f5f5f5,stroke:#9e9e9e,color:#000;"
          "classDef khac fill:#ffffff,stroke:#9e9e9e,stroke-dasharray:4 3,color:#000")


# ───────────────────────────── tiện ích nhỏ (khớp xuat_obsidian; có test đối chiếu) ─────────────────────────────
def _yaml_gia_tri(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return json.dumps(v, ensure_ascii=False)


def _khung_yaml(truong: dict) -> str:
    dong = ["---"] + ["%s: %s" % (k, _yaml_gia_tri(v)) for k, v in truong.items()] + ["---"]
    return "\n".join(dong)


def _esc(s) -> str:
    s = str(s if s is not None else "").replace("\r\n", "\n").replace("\r", "\n")
    return s.replace("[[", "[\\[").replace("]]", "]\\]")


def _o(s) -> str:
    return _esc(s).replace("\n", " ").replace("|", "¦").strip()


def _sha16(x) -> str:
    if isinstance(x, str):
        x = x.encode("utf-8")
    return hashlib.sha256(x).hexdigest()[:16]


def ten_tep(ma: str) -> str:
    """Tên tệp an toàn (mã đề tài là tên thư mục nên hầu như không đổi)."""
    s = re.sub(r'[\\/:*?"<>|#^\[\]\x00-\x1f]', "", str(ma or "")).strip().rstrip(". ")
    return s or "khong-ten"


def duong_ghi_chu(ma: str) -> str:
    return "%s%s.md" % (TIEN_TO, ten_tep(ma))


# ───────────────────────────── đọc dữ liệu đề tài (chỉ đọc) ─────────────────────────────
@dataclass
class DeTai:
    ma: str
    tieu_de: str = ""
    do_duoc: bool = False
    loi: str = ""                                   # lý do KHÔNG đo được (chuỗi cố định, không chép stderr)
    khau_dang_mo: str = ""
    ket_luan: str = ""
    cong: list = field(default_factory=list)        # 11 phần tử của `buoc_dang_mo` (đã lọc trường)
    goi_ky: list = field(default_factory=list)      # [{thu_tu, gate, loai, vai, cach_khoa}]
    tham_khao: list = field(default_factory=list)   # [{"pmid": str, "doi": str}] — giá trị THÔ, bên gọi chuẩn hoá
    nguon_tham_khao: str = ""
    khong_dinh_danh: int = 0                        # TLTK không có PMID/DOI (sách, văn bản quy phạm) — không vào `tham_khao`
    canh_bao_tham_khao: list = field(default_factory=list)   # nguồn danh mục ưu tiên có mà đọc hỏng (đã lùi nguồn)
    dau_van_tay: str = ""
    bien_nhan: dict = field(default_factory=dict)   # {pmid: {"status","source"}} từ A12_RETRACTION_RECEIPT.json
    bien_nhan_luc: str = ""                          # checked_at_utc của biên nhận
    su_kien_ky: list = field(default_factory=list)  # [{luc, gate, quyet_dinh, vai}] — bản ghi sổ cái, CHƯA kiểm chữ ký


def _doc_json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def tim_goc_y_khoa(goc: Path) -> Path | None:
    """Gốc repo y khoa: `goc/medical-ebm-automation` (OneDrive cây chung) rồi anh em `goc.parent/…`. Cần có công cụ đo + exports/."""
    for base in (goc, goc.parent):
        c = base / "medical-ebm-automation"
        if (c / "tools" / TEN_CONG_CU).is_file() and (c / "exports").is_dir():
            return c
    return None


def san_sang_do(goc_y: Path) -> bool:
    """Máy đủ điều kiện đo: có công cụ và có venv dự án (dùng để quyết định THỬ LẠI; lần đầu vẫn thử bằng python hiện hành)."""
    return (goc_y / "tools" / TEN_CONG_CU).is_file() and VENV_PY.is_file()


def _la_gia(meta) -> bool:
    if not isinstance(meta, dict):
        return False
    return str(meta.get("study_kind") or "").lower() in KIEU_GIA or meta.get("is_synthetic") is True


def liet_ke_de_tai(goc_y: Path) -> list[str]:
    """Đề tài THẬT trong `exports/`: có `study_meta.json` hoặc `G0_checkpoint.json`; bỏ thư mục ẩn/`_…` và đề tài giả."""
    ra: list[str] = []
    try:
        thu_muc = sorted(p for p in (goc_y / "exports").iterdir() if p.is_dir())
    except OSError:
        return ra
    for p in thu_muc:
        if p.name.startswith((".", "_")):
            continue
        if not ((p / "study_meta.json").is_file() or (p / "G0_checkpoint.json").is_file()):
            continue
        if _la_gia(_doc_json(p / "study_meta.json")):
            continue
        ra.append(p.name)
    return ra


def dau_van_tay(thu_muc: Path) -> str:
    """Băm THỨ ĐỀ TÀI ĐANG LÀ: nội dung mọi `*.json`/`*.md` ở tầng trên cùng (bỏ bản `.bak`, `.lock`, tệp ẩn) + (tên, cỡ)
    của tệp khác. Rẻ (không chạy công cụ đo), đổi khi sổ cái/niêm phong/checkpoint/đề cương đổi ⇒ cơ sở của «bản sao đã cũ»."""
    h = hashlib.sha256()
    try:
        tep = sorted(p for p in thu_muc.iterdir() if p.is_file())
    except OSError:
        return ""
    for p in tep:
        ten = p.name
        if ten.startswith(".") or ".bak" in ten or ten.endswith((".lock", ".tmp")) or ".truoc-" in ten:
            continue
        h.update(ten.encode("utf-8") + b"\0")
        try:
            if p.suffix.lower() in (".json", ".md") and p.stat().st_size <= 5_000_000:
                h.update(p.read_bytes())
            else:
                h.update(str(p.stat().st_size).encode())
        except OSError:
            h.update(b"?")
        h.update(b"\1")
    return h.hexdigest()[:16]


TEP_DE_CUONG = "DE_CUONG_NOP_HOI_DONG_%s.md"
_BO_DOC_DE_CUONG: list = []                 # [hàm doc_tltk] — nạp lười MỘT lần


def _doc_tltk_de_cuong(tep: Path) -> list[dict]:
    """Mục «TÀI LIỆU THAM KHẢO» của đề cương nộp → [{so, van_ban, pmid, doi}] bằng CHÍNH bộ đọc của công cụ nạp TLTK đề tài vào
    EndNote (`nap_endnote_de_tai.doc_tltk`) — một danh sách cho cả EndNote, vault lẫn bộ đối chiếu, không hai sự thật. Ném lỗi khi
    không đọc được (bên gọi ghi lý do rồi lùi nguồn)."""
    if not _BO_DOC_DE_CUONG:
        sp = importlib.util.spec_from_file_location("_nedt_obsidian_nc", Path(__file__).resolve().with_name("nap_endnote_de_tai.py"))
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        _BO_DOC_DE_CUONG.append(m.doc_tltk)
    return _BO_DOC_DE_CUONG[0](tep)


def doc_danh_muc_tltk(thu_muc: Path, meta=None) -> dict:
    """Danh mục tài liệu tham khảo của MỘT đề tài → {"tham_khao": [{"pmid", "doi"}] (có định danh, không trùng, giữ thứ tự),
    "nguon": tên nguồn đã dùng ("" = KHÔNG đọc được gì — bên gọi báo «không đo được», không bao giờ «0 TLTK»), "khong_dinh_danh":
    số TLTK không có PMID/DOI (sách, văn bản quy phạm — không đối chiếu theo định danh được), "canh_bao": [lý do lùi nguồn]}.

    Thứ tự nguồn: ① mục TLTK của đề cương nộp `DE_CUONG_NOP_HOI_DONG_<mã>.md` — danh mục THẬT đã nộp, cũng là danh mục
    `nap_endnote_de_tai.py` nạp vào EndNote → ② `DANH_MUC_TRICH_DAN_<mã>.json` (`trich_dan`) → ③ `study_meta.pmids`
    (`meta=None` ⇒ tự đọc `study_meta.json`). Đề cương có mà đọc hỏng ⇒ ghi cảnh báo rồi mới lùi (không im lặng).
    Đo 03/12/2026: C1a không có DANH_MUC, đề cương 60 TLTK, `study_meta.pmids` chỉ 9 ⇒ vault báo 9, bộ đối chiếu báo 0."""
    ra: list[dict] = []
    thay: set = set()
    canh_bao: list[str] = []

    def them(pmid, doi) -> None:
        p = re.sub(r"\D", "", str(pmid or "")) if pmid else ""
        d = str(doi or "").strip()
        khoa = ("P", p) if p else (("D", d.lower()) if d else None)
        if khoa and khoa not in thay:
            thay.add(khoa)
            ra.append({"pmid": p, "doi": d})

    tep_dc = thu_muc / (TEP_DE_CUONG % thu_muc.name)
    if tep_dc.is_file():
        try:
            ds = _doc_tltk_de_cuong(tep_dc)
        except Exception as exc:  # noqa: BLE001 — đề cương hỏng/thiếu mục TLTK: nói ra rồi lùi nguồn
            ds = []
            canh_bao.append("đề cương nộp `%s` không đọc được mục TLTK (%s) — đã lùi nguồn" % (tep_dc.name, type(exc).__name__))
        if ds:
            khong = 0
            for r in ds:
                if r.get("pmid") or r.get("doi"):
                    them(r.get("pmid"), r.get("doi"))
                else:
                    khong += 1
            return {"tham_khao": ra, "nguon": "%s (mục TÀI LIỆU THAM KHẢO)" % tep_dc.name, "khong_dinh_danh": khong,
                    "canh_bao": canh_bao}
        if not canh_bao:
            canh_bao.append("đề cương nộp `%s` có mục TLTK rỗng — đã lùi nguồn" % tep_dc.name)
    dm = _doc_json(thu_muc / ("DANH_MUC_TRICH_DAN_%s.json" % thu_muc.name))
    if isinstance(dm, dict) and isinstance(dm.get("trich_dan"), list):
        for r in dm["trich_dan"]:
            if isinstance(r, dict):
                them(r.get("pmid"), r.get("doi"))
        if ra:
            return {"tham_khao": ra, "nguon": "DANH_MUC_TRICH_DAN_%s.json" % thu_muc.name, "khong_dinh_danh": 0, "canh_bao": canh_bao}
    if meta is None:
        meta = _doc_json(thu_muc / "study_meta.json")
    if isinstance(meta, dict) and isinstance(meta.get("pmids"), list):
        for v in meta["pmids"]:
            them(v, None)
        if ra:
            return {"tham_khao": ra, "nguon": "study_meta.json (pmids)", "khong_dinh_danh": 0, "canh_bao": canh_bao}
    return {"tham_khao": ra, "nguon": "", "khong_dinh_danh": 0, "canh_bao": canh_bao}


def doc_tham_khao(thu_muc: Path, meta) -> tuple[list[dict], str]:
    """(tài liệu có định danh, nguồn) — dạng gọn của `doc_danh_muc_tltk`."""
    d = doc_danh_muc_tltk(thu_muc, meta)
    return d["tham_khao"], d["nguon"]


def doc_bien_nhan_rut(thu_muc: Path) -> tuple[dict, str]:
    """Kết quả rút bài từng PMID trong `A12_RETRACTION_RECEIPT.json` của đề tài. KHÔNG đọc/kiểm chữ ký (khoá nằm ngoài phạm vi
    gương; cổng G10/A12 xác minh) — nên nhãn «đã kiểm» luôn kèm lời nói rõ điều đó."""
    d = _doc_json(thu_muc / "A12_RETRACTION_RECEIPT.json")
    if not isinstance(d, dict) or not isinstance(d.get("results"), dict):
        return {}, ""
    kq: dict = {}
    for k, v in d["results"].items():
        p = re.sub(r"\D", "", str(k))
        if p and isinstance(v, dict):
            kq[p] = {"status": str(v.get("status") or ""), "source": str(v.get("source") or "")}
    return kq, str(d.get("checked_at_utc") or "")


def nhan_rut_bien_nhan(d: DeTai, r: dict, hom_nay: dt.date) -> tuple[str, bool]:
    """(nhãn, dương tính?) theo biên nhận A12 của đề tài; ("", False) khi biên nhận không nhắc tới nguồn này.
    BẤT ĐỐI XỨNG: tín hiệu dương (rút/quan ngại) nêu NGAY bất kể tuổi biên nhận; «đã kiểm» chỉ khi `ok` do một nguồn thật sự lấy
    được bản ghi VÀ biên nhận còn hạn (HAN_BIEN_NHAN_NGAY = 30 ngày); còn lại «chưa kiểm còn hạn»/«không kết luận được» — không bao giờ «chưa bị rút»."""
    p = r.get("pmid") or ""
    b = d.bien_nhan.get(p) if p else None
    if b is None:
        return "", False
    st = b["status"].strip()
    sl = st.lower()
    if any(x in sl for x in ("retract", "withdraw", "concern")):
        return "biên nhận A12 ghi «%s» — CẦN XEM, không dùng làm căn cứ" % st, True
    try:
        ngay = dt.date.fromisoformat(d.bien_nhan_luc[:10])
    except ValueError:
        ngay = None
    if sl == "ok" and b["source"]:
        if ngay is not None and 0 <= (hom_nay - ngay).days <= HAN_BIEN_NHAN_NGAY:
            return ("đã kiểm theo biên nhận A12 ngày %s (nguồn: %s); chữ ký biên nhận do cổng G10 xác minh, không xác minh ở đây"
                    % (ngay.isoformat(), b["source"])), False
        return "biên nhận A12 (%s) đã quá hạn %d ngày — chưa kiểm còn hạn" % (ngay.isoformat() if ngay else "không rõ ngày", HAN_BIEN_NHAN_NGAY), False
    return "biên nhận A12 ghi trạng thái «%s» — không kết luận được" % (st or "trống"), False


def tra_hop_nhat(d: DeTai, tra, hom_nay: dt.date) -> list[tuple[dict, dict]]:
    """[(tài liệu, thông tin)] gộp hồ sơ vault + biên nhận A12. Dương tính từ BẤT KỲ nguồn nào là nhận; nhãn «đã kiểm» của
    vault (còn hạn) thắng biên nhận; vault «chưa kiểm» thì dùng biên nhận nếu có."""
    ra = []
    for r in d.tham_khao:
        t = dict(tra(r))
        nhan_bn, duong_bn = nhan_rut_bien_nhan(d, r, hom_nay)
        if t.get("rut_duong"):
            pass                                                  # vault đã dương tính: giữ nhãn của vault
        elif duong_bn:
            t["rut_nhan"], t["rut_duong"] = nhan_bn, True
        elif nhan_bn and t.get("rut_ma") != "da-kiem-con-han":
            t["rut_nhan"] = nhan_bn
        ra.append((r, t))
    return ra


# ───────────────────────────── đo trạng thái cổng (công cụ chính thức, chỉ đọc) ─────────────────────────────
_TRUONG_CONG = ("gate", "cung", "muc", "status", "vi_tri", "da_khoa", "khong_do")


def _loc_cong(c: dict) -> dict:
    ra = {k: c.get(k) for k in _TRUONG_CONG}
    ht = c.get("hoan_thien")
    if isinstance(ht, dict):
        ra["vai_can"] = [str(v) for v in (ht.get("vai") or []) if isinstance(v, str)]
        ra["cho_cong"] = [str(v) for v in (ht.get("cho_cong_chua_khoa") or ht.get("cho_cong") or []) if isinstance(v, str)]
    return ra


def _doc_json_dau_ra(van: str):
    i = van.find("{")
    if i < 0:
        return None
    try:
        return json.JSONDecoder().raw_decode(van[i:])[0]
    except ValueError:
        return None


def do_trang_thai(goc_y: Path, ma: str, chay=None) -> dict:
    """Chạy `buoc_dang_mo.py --study <mã> --json`. Trả {"ok": True, "du_lieu": {...}} hay {"ok": False, "loi": "<chuỗi cố định>"}.
    `chay` (tiêm khi test) nhận (lệnh, cwd, env, timeout) → (mã thoát, stdout)."""
    py = str(VENV_PY) if VENV_PY.is_file() else sys.executable
    lenh = [py, str(goc_y / "tools" / TEN_CONG_CU), "--study", ma, "--json", "--goc", str(goc_y)]
    env = dict(os.environ)
    env.update({"PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"})
    try:
        if chay is not None:
            ma_thoat, van = chay(lenh, str(goc_y), env, HAN_DO_GIAY)
        else:
            r = subprocess.run(lenh, cwd=str(goc_y), env=env, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=HAN_DO_GIAY)
            ma_thoat, van = r.returncode, r.stdout
    except subprocess.TimeoutExpired:
        return {"ok": False, "loi": "hết thời gian chờ công cụ đo (%d giây)" % HAN_DO_GIAY}
    except (OSError, subprocess.SubprocessError, ValueError):
        return {"ok": False, "loi": "không chạy được công cụ đo"}
    d = _doc_json_dau_ra(van or "")
    # Mã thoát 1 của công cụ nghĩa «còn khâu mở» (bình thường) — chỉ tin ĐẦU RA có đúng lược đồ.
    if not isinstance(d, dict) or d.get("schema") != "buoc_dang_mo/v1" or not isinstance(d.get("cong"), list):
        return {"ok": False, "loi": "công cụ đo không trả kết quả đúng lược đồ (mã thoát %s)" % ma_thoat}
    return {"ok": True, "du_lieu": d}


def doc_su_kien_ky(thu_muc: Path) -> list[dict]:
    """Mốc ký của sổ cái `approval_ledger.json` cho trang «Thay đổi gần đây» — CHỈ ĐỌC, chỉ 4 trường (thời điểm, cổng, quyết
    định, vai). KHÔNG chép chữ ký, băm, mã định danh người ký; bỏ bản ghi tổng hợp (`is_synthetic`); không đọc được ⇒ [].
    Đây KHÔNG phải phép xác minh chữ ký — trạng thái cổng đã xác minh vẫn lấy từ `buoc_dang_mo`."""
    so = _doc_json(thu_muc / "approval_ledger.json")
    if not isinstance(so, list):
        return []
    ra = []
    for r in so:
        if not isinstance(r, dict) or r.get("is_synthetic"):
            continue
        ra.append({"luc": str(r.get("timestamp_utc") or ""), "gate": str(r.get("gate_id") or ""),
                   "quyet_dinh": str(r.get("decision") or "").strip().upper(),
                   "vai": str(r.get("reviewer_role") or "").strip().upper()})
    return ra


def doc_de_tai(goc_y: Path, ma: str, ham_do=do_trang_thai) -> DeTai:
    thu_muc = goc_y / "exports" / ma
    meta = _doc_json(thu_muc / "study_meta.json")
    tieu = ""
    if isinstance(meta, dict):
        tieu = str(meta.get("title") or meta.get("topic") or "").strip()
    dt_ = DeTai(ma=ma, tieu_de=tieu[:240] or ma, dau_van_tay=dau_van_tay(thu_muc))
    dm = doc_danh_muc_tltk(thu_muc, meta if isinstance(meta, dict) else {})
    dt_.tham_khao, dt_.nguon_tham_khao = dm["tham_khao"], dm["nguon"]
    dt_.khong_dinh_danh, dt_.canh_bao_tham_khao = dm["khong_dinh_danh"], dm["canh_bao"]
    dt_.bien_nhan, dt_.bien_nhan_luc = doc_bien_nhan_rut(thu_muc)
    dt_.su_kien_ky = doc_su_kien_ky(thu_muc)
    kq = ham_do(goc_y, ma)
    if not kq.get("ok"):
        dt_.loi = str(kq.get("loi") or "không đo được")[:200]
        return dt_
    d = kq["du_lieu"]
    dt_.do_duoc = True
    dt_.khau_dang_mo = str(d.get("khau_dang_mo") or "")
    dt_.ket_luan = str(d.get("ket_luan") or "")
    dt_.cong = [_loc_cong(c) for c in d["cong"] if isinstance(c, dict)]
    for k in d.get("danh_sach_khoa") or []:
        if isinstance(k, dict):
            dt_.goi_ky.append({"thu_tu": k.get("thu_tu"), "gate": str(k.get("gate") or ""), "loai": str(k.get("loai") or ""),
                               "vai": [str(v) for v in (k.get("vai") or []) if isinstance(v, str)],
                               "cach_khoa": str(k.get("cach_khoa") or "")})
    return dt_


def thu_thap(goc: Path, ham_do=do_trang_thai) -> list[DeTai] | None:
    """Mọi đề tài thật. None = LỚP KHÔNG ĐO ĐƯỢC (máy không có repo y khoa) ⇒ bên gọi giữ nguyên lần trước."""
    goc_y = tim_goc_y_khoa(goc)
    if goc_y is None:
        return None
    return [doc_de_tai(goc_y, ma, ham_do) for ma in liet_ke_de_tai(goc_y)]


# ───────────────────────────── độ cũ (rẻ — không chạy công cụ đo) ─────────────────────────────
def muc_manifest(ds: list[DeTai], khoa_cua, bay_gio: dt.datetime | None = None) -> dict:
    """Phần `de_tai` của manifest. Không có dấu thời gian khi đo ĐƯỢC (chạy lại không đổi manifest); chỉ ghi `thu_luc` (lần
    thử gần nhất) khi KHÔNG đo được, để biết lúc nào thử lại. `khoa_cua(tham_khao_i)` → khoá hub hoặc None (bên gọi chuẩn hoá)."""
    ra: dict = {}
    for d in ds:
        khoa = sorted({tuple(k) for k in (khoa_cua(r) for r in d.tham_khao) if k})
        r = {"fp": d.dau_van_tay, "do_duoc": d.do_duoc, "khoa": [list(k) for k in khoa]}
        if not d.do_duoc:
            r["thu_luc"] = (bay_gio or dt.datetime.now()).replace(microsecond=0).isoformat()
        ra[d.ma] = r
    return ra


def da_cu(goc: Path, de_tai_manifest: dict | None, bay_gio: dt.datetime) -> tuple[bool, str]:
    """So dấu vân tay thư mục đề tài với manifest. (cũ?, lý do). Không có repo y khoa ⇒ (False, "") — không đo được ≠ cũ."""
    goc_y = tim_goc_y_khoa(goc)
    if goc_y is None:
        return False, ""
    cu = de_tai_manifest if isinstance(de_tai_manifest, dict) else {}
    hien = liet_ke_de_tai(goc_y)
    if set(hien) != set(cu):
        return True, "danh sách đề tài nghiên cứu đổi (%d → %d)" % (len(cu), len(hien))
    may_do_duoc = san_sang_do(goc_y)
    for ma in hien:
        r = cu.get(ma) or {}
        if r.get("fp") != dau_van_tay(goc_y / "exports" / ma):
            return True, "đề tài %s đã đổi (sổ cái/checkpoint/đề cương)" % ma
        if not r.get("do_duoc") and may_do_duoc:
            try:
                luc = dt.datetime.fromisoformat(str(r.get("thu_luc")))
            except ValueError:
                return True, "đề tài %s chưa đo được lượt trước — thử lại" % ma
            if (bay_gio - luc).total_seconds() >= HAN_THU_LAI_GIAY:
                return True, "đề tài %s chưa đo được lượt trước — thử lại" % ma
    return False, ""


# ───────────────────────────── dựng ghi chú ─────────────────────────────
def phan_loai(c: dict) -> tuple[str, str, str]:
    """(lớp Mermaid, biểu tượng, nhãn). Không suy diễn: giá trị lạ hiện nguyên chuỗi; «đã khoá» đòi cả `vi_tri` lẫn `da_khoa`."""
    if c.get("khong_do"):
        return "khac", "⚪", "Không đo được"
    vt = str(c.get("vi_tri") or "")
    if vt == "DA_KHOA" and c.get("da_khoa") is not True:
        return "khac", "❔", "DA_KHOA nhưng da_khoa≠true — không xác nhận"
    return VI_TRI.get(vt, ("khac", "❔", vt or "không rõ"))


def _cong_theo_ma(d: DeTai) -> dict:
    return {str(c.get("gate")): c for c in d.cong}


def ve_so_do(d: DeTai) -> str:
    """Mermaid flowchart G0→G10: cổng CỨNG (cần người ký) hình lục giác, cổng mềm hình chữ nhật; màu theo vị trí đo được."""
    theo = _cong_theo_ma(d)
    dong = ["flowchart LR"]
    lop: dict[str, list[str]] = {}
    for g in CAC_CONG:
        c = theo.get(g)
        if c is None:
            kl, bt = "khac", "❔"
        else:
            kl, bt, _ = phan_loai(c)
        nhan = "%s %s" % (g, bt)
        dong.append('    %s%s' % (g, '{{"%s"}}' % nhan if (c or {}).get("cung") else '["%s"]' % nhan))
        lop.setdefault(kl, []).append(g)
    dong.append("    " + " --> ".join(CAC_CONG))
    for kl in sorted(lop):
        dong.append("    class %s %s" % (",".join(lop[kl]), kl))
    for m in MM_LOP.split(";"):
        dong.append("    " + m)
    return "```mermaid\n" + "\n".join(dong) + "\n```"


def _bang(tieu_de: list[str], hang: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(tieu_de) + " |", "|" + "|".join("---" for _ in tieu_de) + "|"] + \
           ["| " + " | ".join(h) + " |" for h in hang]


def render_de_tai(d: DeTai, hom_nay: dt.date, tra, endnote=None) -> str:
    """Ghi chú một đề tài. `tra(tham_khao_i)` → {"ten": tên hồ sơ hub|None, "rut_ma": str, "rut_nhan": str, "rut_duong": bool,
    "chu_de": [slug bản hiện hành…]} (bên gọi dựng từ hub của vault). Hàm thuần, tất định theo đầu vào.
    `endnote` (03/12/2026): (ô(tham_khao_i) → chuỗi, dòng tóm tắt) từ ảnh chụp đối chiếu ba nơi (`obsidian_dong_bo.endnote_de_tai`)
    ⇒ bảng TLTK thêm cột «EndNote» (số bản ghi + liên kết mở toàn văn/tóm tắt tiếng Việt); None ⇒ bảng như cũ."""
    tra_cuu = tra_hop_nhat(d, tra, hom_nay)
    duong = [(r, t) for r, t in tra_cuu if t.get("rut_duong")]
    co = [(r, t) for r, t in tra_cuu if t.get("ten")]
    # `do_ngay` = ngày đo (ISO): ghi chú chỉ là ẢNH CHỤP lúc đó; khung nhìn Bases «Bảng canh đề tài» tính độ cũ theo hôm nay.
    fm = _khung_yaml({"ebm_sinh_tu_dong": True, "loai": "de-tai-nghien-cuu", "ma_de_tai": d.ma, "do_duoc": d.do_duoc,
                      "do_ngay": hom_nay.isoformat(), "khau_dang_mo": d.khau_dang_mo, "so_tltk": len(d.tham_khao), "so_tltk_co_ho_so": len(co),
                      "tltk_da_rut_hoac_quan_ngai": len(duong), "can_bac_si_kiem_chung": True,
                      "tags": ["ebm/de-tai"] + (["ebm/da-rut"] if duong else [])})
    L = [fm, "", "# Đề tài: %s" % _esc(d.tieu_de), "**Mã:** `%s`" % d.ma, "",
         "> [!warning] %s" % CUNG_CO_KIEM_CHUNG,
         "> Bản chụp tình trạng, **sinh tự động một chiều** từ hệ nghiên cứu G0–G10. Ghi chú này KHÔNG ký, KHÔNG mở cổng, "
         "KHÔNG thay quyết định của PI/IRB/thống kê viên; chữ ký thật chỉ nằm ở sổ cái `approval_ledger.json` qua "
         "`approve_gate.py`. Không sửa ở đây (sẽ bị ghi đè). Đo ngày **%s**." % hom_nay.isoformat(), ""]
    if duong:
        L.extend(["> [!danger] Đề tài đang trích %d nguồn đã bị rút hoặc có quan ngại" % len(duong)]
                 + ["> - %s: %s" % (_ten_lien_ket(t, r), t.get("rut_nhan", "")) for r, t in duong]
                 + ["> Không dùng làm căn cứ; mở hồ sơ nguồn để xem chi tiết và rà đề cương/danh mục trích dẫn của đề tài.", ""])
    if not d.do_duoc:
        L.extend(["> [!info] ⚪ Không đo được trạng thái cổng lượt này", "> %s. Không có nghĩa là ổn, cũng không có nghĩa là lỗi — "
                  "đo tay: `python3 medical-ebm-automation/tools/%s --study %s`." % (_esc(d.loi), TEN_CONG_CU, d.ma), ""])
    else:
        L.extend(["## Trạng thái cổng G0–G10", "",
                  "Đo TRỰC TIẾP bằng `%s` (chấm sống, chỉ đọc). Hình lục giác = cổng cứng cần người ký; màu = vị trí hiện tại." % TEN_CONG_CU,
                  "", ve_so_do(d), ""])
        theo = _cong_theo_ma(d)
        hang = []
        for g in CAC_CONG:
            c = theo.get(g)
            if c is None:
                hang.append([g, "—", "—", "—", "❔ công cụ không trả cổng này"])
                continue
            _, bt, nhan = phan_loai(c)
            ghi = []
            if c.get("vai_can"):
                ghi.append("vai: " + ", ".join(c["vai_can"]))
            if c.get("cho_cong"):
                ghi.append("chờ cổng: " + ", ".join(c["cho_cong"]))
            hang.append([g, "cứng (người ký)" if c.get("cung") else "mềm", _o(c.get("muc")), _o(c.get("status")),
                         "%s %s%s" % (bt, _o(nhan), (" — " + _o("; ".join(ghi))) if ghi else "")])
        L.extend(_bang(["Cổng", "Loại", "Mức", "Trạng thái", "Vị trí"], hang))
        L.extend(["", "**Kết luận của công cụ đo:** %s" % _esc(d.ket_luan or "(không có)"), ""])
        if d.goi_ky:
            L.extend(["### Gói chữ ký (khoá theo thứ tự)", ""])
            L.extend(_bang(["Thứ tự", "Cổng", "Vai cần ký", "Cách khoá"],
                           [[_o(k.get("thu_tu")), _o(k.get("gate")), _o(", ".join(k.get("vai") or [])), _o(k.get("cach_khoa"))]
                            for k in d.goi_ky]))
            L.append("")
    L.append("## Tài liệu tham khảo của đề tài (%d)" % len(d.tham_khao))
    L.append("")
    for cb in d.canh_bao_tham_khao:
        L.extend(["> [!warning] %s" % _o(cb), ""])
    if d.khong_dinh_danh:
        L.extend(["Ngoài ra **%d** tài liệu tham khảo không có PMID/DOI (sách, văn bản quy phạm) — không đối chiếu được theo định danh, "
                  "không liệt kê ở bảng dưới (xem `%s`)." % (d.khong_dinh_danh, d.nguon_tham_khao), ""])
    if not d.tham_khao:
        L.extend(["Không đọc được danh mục tài liệu tham khảo có định danh của đề tài (không có mục TLTK trong `%s`, "
                  "`DANH_MUC_TRICH_DAN_%s.json` hay `study_meta.pmids`)." % (TEP_DE_CUONG % d.ma, d.ma), ""])
    else:
        phu = sum(1 for r in d.tham_khao if r.get("pmid") and r["pmid"] in d.bien_nhan)
        L.append("Nguồn danh sách: `%s`. **%d/%d** nguồn có hồ sơ trong kho chứng cứ của vault; %d nguồn CHƯA có hồ sơ ở đây "
                 "(không có nghĩa là có vấn đề). Biên nhận rút bài của đề tài `A12_RETRACTION_RECEIPT.json` (%s) phủ **%d/%d** nguồn." % (
                     d.nguon_tham_khao, len(co), len(d.tham_khao), len(d.tham_khao) - len(co),
                     ("ngày " + d.bien_nhan_luc[:10]) if d.bien_nhan_luc else "không có", phu, len(d.tham_khao)))
        L.append("")
        if endnote:
            L.extend([endnote[1], ""])
        hang = []
        for r, t in tra_cuu[:TRAN_BANG_TLTK]:
            hang.append([_ten_lien_ket(t, r), ("[[%s]]" % t["ten"]) if t.get("ten") else "chưa có hồ sơ trong vault",
                         _o(t.get("rut_nhan", ""))] + ([endnote[0](r).replace("\n", " ").replace("|", "／")] if endnote else []))
        L.extend(_bang(["Nguồn", "Hồ sơ trong kho chứng cứ", "Rút bài"] + (["EndNote"] if endnote else []), hang))
        if len(tra_cuu) > TRAN_BANG_TLTK:
            L.append("*… và %d nguồn nữa (danh mục đầy đủ ở `%s`).*" % (len(tra_cuu) - TRAN_BANG_TLTK, d.nguon_tham_khao))
        L.append("")
        dem: dict[str, int] = {}
        for _, t in tra_cuu:
            for s in t.get("chu_de") or []:
                dem[s] = dem.get(s, 0) + 1
        L.extend(["## Chủ đề chứng cứ liên quan", ""])
        if not dem:
            L.extend(["Chưa có chủ đề chứng cứ nào (bản hiện hành) chung nguồn với đề tài này.", ""])
        else:
            L.append("Chủ đề (bản HIỆN HÀNH) có chung nguồn với đề tài, xếp theo số nguồn chung — khi chủ đề có bản cập nhật mới, "
                     "mở «Thay đổi so với bản trước» của nó để xem có chạm nguồn của đề tài không. Hệ chỉ đặt cạnh, không phán.")
            L.append("")
            xep = sorted(dem.items(), key=lambda kv: (-kv[1], kv[0]))[:TRAN_CHU_DE_LIEN_QUAN]
            L.extend(_bang(["Chủ đề", "Số nguồn chung"], [["[[%s]]" % s, str(n)] for s, n in xep]))
            if len(dem) > TRAN_CHU_DE_LIEN_QUAN:
                L.append("*… và %d chủ đề nữa.*" % (len(dem) - TRAN_CHU_DE_LIEN_QUAN))
            L.append("")
    L.extend(["---", "*%s. Không PII. Quay lại: [[%s]] · [[00 Bắt đầu]]*" % (CUNG_CO_KIEM_CHUNG, TEN_CHI_MUC)])
    return "\n".join(L).rstrip() + "\n"


def _ten_lien_ket(t: dict, r: dict) -> str:
    if t.get("ten"):
        return "[[%s]]" % t["ten"]
    if r.get("pmid"):
        return "PMID %s" % r["pmid"]
    return "DOI %s" % _o(r.get("doi"))


def render_chi_muc(ds: list[DeTai], hom_nay: dt.date, tra) -> str:
    """Chỉ mục «Đề tài nghiên cứu»: bảng đề tài × G0–G10 + việc chờ chữ ký theo VAI."""
    fm = _khung_yaml({"ebm_sinh_tu_dong": True, "loai": "chi-muc-de-tai", "so_de_tai": len(ds), "tags": ["ebm/chi-muc"]})
    L = [fm, "", "# %s" % TEN_CHI_MUC,
         "Đề tài THẬT của hệ nghiên cứu G0–G10 và tình trạng từng cổng, đo trực tiếp ngày **%s**. Bản chụp một chiều; "
         "chữ ký thật chỉ ở sổ cái qua `approve_gate.py`." % hom_nay.isoformat(), ""]
    if not ds:
        L.extend(["Không thấy đề tài thật nào trong `exports/` của máy này.", ""])
    else:
        L.append("Chú giải: ✅ đã khoá · 🟡 đã khoá ngoài thứ tự · ✍️ chờ chữ ký người · 🛠 khâu cần hoàn thiện · ⏸ chưa làm tiếp · "
                 "▫️ chưa tới lượt · ⚪ không đo được · ❔ không rõ.")
        L.append("")
        hang = []
        for d in ds:
            theo = _cong_theo_ma(d)
            o = [phan_loai(theo[g])[1] if g in theo else "❔" for g in CAC_CONG] if d.do_duoc else ["⚪"] * len(CAC_CONG)
            gop = tra_hop_nhat(d, tra, hom_nay)
            co = sum(1 for _, t in gop if t.get("ten"))
            da_rut = sum(1 for _, t in gop if t.get("rut_duong"))
            hang.append(["[[%s]]" % ten_tep(d.ma), d.khau_dang_mo or ("⚪" if not d.do_duoc else "—")] + o +
                        ["%d/%d" % (co, len(d.tham_khao)), "🔴 %d" % da_rut if da_rut else "—"])
        L.extend(_bang(["Đề tài", "Khâu đang mở"] + CAC_CONG + ["TLTK có hồ sơ", "Đã rút"], hang))
        L.extend(["", "## Việc chờ chữ ký (theo vai)", ""])
        cho = []
        for d in ds:
            for k in d.goi_ky:
                cho.append([("[[%s]]" % ten_tep(d.ma)), _o(k.get("gate")), _o(", ".join(k.get("vai") or []))])
        if cho:
            L.extend(_bang(["Đề tài", "Cổng", "Vai cần ký"], cho))
            L.append("")
            L.append("Máy KHÔNG ký thay: mỗi chữ ký là của đúng vai, qua `approve_gate.py`.")
        else:
            L.append("Không có gói chữ ký nào đang chờ (hoặc chưa đo được — xem cột ⚪).")
        L.append("")
    L.extend(["---", "*%s. Không PII. Quay lại: [[00 Bắt đầu]]*" % CUNG_CO_KIEM_CHUNG])
    return "\n".join(L).rstrip() + "\n"


def dung_lop(ds: list[DeTai], hom_nay: dt.date, tra, endnote_cua=None) -> dict[str, str]:
    """{đường dẫn tương đối: văn bản} của cả lớp (mỗi đề tài một ghi chú + chỉ mục). `endnote_cua(mã)` → tham số `endnote` của
    `render_de_tai` (None = không có cột EndNote cho đề tài đó)."""
    ra = {duong_ghi_chu(d.ma): render_de_tai(d, hom_nay, tra, endnote_cua(d.ma) if endnote_cua else None) for d in ds}
    ra[DUONG_CHI_MUC] = render_chi_muc(ds, hom_nay, tra)
    return ra


def phan_hub_nguoc(ma_de_tai: list[str]) -> list[str]:
    """Đoạn thêm vào hồ sơ nguồn: đề tài nghiên cứu nào trích nguồn này (liên kết ngược)."""
    if not ma_de_tai:
        return []
    return (["## Đề tài nghiên cứu trích nguồn này", ""]
            + ["- [[%s]]" % ten_tep(m) for m in sorted(set(ma_de_tai))]
            + ["", "*Nếu nguồn này bị rút hay có bản cập nhật chứng cứ đổi quyết định, rà các đề tài trên (đề cương, danh mục trích dẫn).*", ""])
