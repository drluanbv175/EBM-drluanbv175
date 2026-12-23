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
import unicodedata
from dataclasses import dataclass, field, replace
from pathlib import Path

# Tiền tố số = THỨ TỰ ĐỌC trong danh sách tệp Obsidian (xem `xuat_obsidian.py`, khối hằng số thư mục). `THU_MUC_CHI_MUC` ở đây
# phải trùng `xuat_obsidian.THU_MUC_CHI_MUC` (không import ngược được: mô-đun kia nạp mô-đun này) — có test đối chiếu hai bên.
THU_MUC = "02 Nghiên cứu"
TIEN_TO = THU_MUC + "/"
THU_MUC_CHI_MUC = "01 Chỉ mục"
TEN_CHI_MUC = "Đề tài nghiên cứu"
DUONG_CHI_MUC = "%s/%s.md" % (THU_MUC_CHI_MUC, TEN_CHI_MUC)
# Hồ sơ TÀI LIỆU THAM KHẢO của đề tài (N7, 05/12/2026): mỗi TLTK có PMID/DOI một ghi chú ổn định — gộp theo định danh giữa các đề
# tài. Nằm dưới `TIEN_TO` nên lượt không đo được lớp nghiên cứu vẫn được giữ (`xuat_obsidian._giu_lop_nghien_cuu`).
THU_MUC_TLTK = THU_MUC + "/Tài liệu tham khảo"
TIEN_TO_TEN_TLTK = "TLTK · "
CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"
CAC_CONG = ["G%d" % i for i in range(11)]
HAN_DO_GIAY = 180                 # tối đa cho MỘT lượt đo một đề tài (đo thật ~5 giây)
HAN_THU_LAI_GIAY = 3600           # đề tài lượt trước KHÔNG đo được: thử lại sau ≥ 1 giờ (và chỉ khi máy đủ điều kiện đo)
TRAN_BANG_TLTK = 200              # trần dòng bảng tài liệu tham khảo trong MỘT ghi chú
TRAN_CHU_DE_LIEN_QUAN = 20
HAN_BIEN_NHAN_NGAY = 30           # trạng thái rút bài có hạn 30 ngày (doctrine §6.4)
KIEU_GIA = {"synthetic_test", "synthetic", "gia_lap", "mock"}
# Thư mục đề tài do BỘ TEST / CANARY của repo y khoa tạo TẠM trong `exports/` thật rồi tự dọn (vd `PYTEST-BLOCK-*`,
# `TEST-VONG15-*`, `CANARY-WIRING-*`, `ZZCANARY-*`). Không mang `study_kind`, nên lọc theo tiền tố. Không lọc ⇒ lượt nền chạy
# đúng lúc test đang chạy sinh ghi chú `02 Nghiên cứu/<mã>.md`, lượt sau xoá, lần test kế tạo LẠI đúng tên đó ⇒ OneDrive đi
# `HandleRecycledFile` ⇒ tự ngắt (đo 21/12/2026: 25 ghi chú PYTEST-*/TEST-* bị xoá lúc 13:37).
TIEN_TO_DE_TAI_THU = ("PYTEST-", "TEST-", "CANARY-", "ZZCANARY-")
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


# Dấu «*» ĐƠN trong dữ liệu (tên alen «HLA-B*58:01», truy vấn «target*») phải thoát, không thì cặp dấu gần nhau thành chữ nghiêng và mất dấu.
RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def _esc(s) -> str:
    s = str(s if s is not None else "").replace("\r\n", "\n").replace("\r", "\n")
    return RE_SAO_DON.sub(r"\\*", s.replace("[[", "[\\[").replace("]]", "]\\]"))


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
    ds_khong_dinh_danh: list = field(default_factory=list)   # [{"so", "van_ban"}] của chính các TLTK đó (nhóm F, 12/12/2026)
    canh_bao_tham_khao: list = field(default_factory=list)   # nguồn danh mục ưu tiên có mà đọc hỏng (đã lùi nguồn)
    dau_van_tay: str = ""
    bien_nhan: dict = field(default_factory=dict)   # {pmid: {"status","source"}} từ A12_RETRACTION_RECEIPT.json
    bien_nhan_luc: str = ""                          # checked_at_utc của biên nhận
    su_kien_ky: list = field(default_factory=list)  # [{luc, gate, quyet_dinh, vai}] — bản ghi sổ cái, CHƯA kiểm chữ ký
    qms: dict = field(default_factory=dict)         # sổ khoá · kiểm toán khoá · CAPA (`doc_qms`) — {} khi đề tài chưa có qms/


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


def la_de_tai_thu(ma: str) -> bool:
    """Mã thư mục mang tiền tố đề tài TẠM của bộ test/canary (không phân biệt hoa thường)."""
    return str(ma).upper().startswith(TIEN_TO_DE_TAI_THU)


def _la_gia(meta) -> bool:
    if not isinstance(meta, dict):
        return False
    return str(meta.get("study_kind") or "").lower() in KIEU_GIA or meta.get("is_synthetic") is True


def liet_ke_de_tai(goc_y: Path) -> list[str]:
    """Đề tài THẬT trong `exports/`: có `study_meta.json` hoặc `G0_checkpoint.json`; bỏ thư mục ẩn/`_…`, đề tài giả
    (`study_kind`/`is_synthetic`) và thư mục tạm của bộ test/canary (`la_de_tai_thu`)."""
    ra: list[str] = []
    try:
        thu_muc = sorted(p for p in (goc_y / "exports").iterdir() if p.is_dir())
    except OSError:
        return ra
    for p in thu_muc:
        if p.name.startswith((".", "_")) or la_de_tai_thu(p.name):
            continue
        if not ((p / "study_meta.json").is_file() or (p / "G0_checkpoint.json").is_file()):
            continue
        if _la_gia(_doc_json(p / "study_meta.json")):
            continue
        ra.append(p.name)
    return ra


def _tep_qms(thu_muc: Path) -> list[tuple[str, Path]]:
    """Tệp QMS của đề tài đưa vào dấu vân tay: tầng trên cùng của `qms/` (SO_KHOA, KIEM_TOAN_KHOA, VET_KIEM_TOAN) + `qms/CAPA/*.json`.
    Bỏ `qms/luu_tru/` (bản lưu bất biến của phiên bản cũ — không đổi trạng thái hiện hành)."""
    ra: list[tuple[str, Path]] = []
    for con, tien_to in ((thu_muc / "qms", "qms/"), (thu_muc / "qms" / "CAPA", "qms/CAPA/")):
        try:
            ra += [(tien_to + p.name, p) for p in sorted(con.iterdir()) if p.is_file()]
        except OSError:
            continue
    return ra


def dau_van_tay(thu_muc: Path) -> str:
    """Băm THỨ ĐỀ TÀI ĐANG LÀ: nội dung mọi `*.json`/`*.md` ở tầng trên cùng (bỏ bản `.bak`, `.lock`, tệp ẩn) + (tên, cỡ)
    của tệp khác. Rẻ (không chạy công cụ đo), đổi khi sổ cái/niêm phong/checkpoint/đề cương đổi ⇒ cơ sở của «bản sao đã cũ».
    05/12/2026: phủ thêm `qms/` (sổ khoá, kiểm toán khoá, CAPA) — trước đó mở/đóng CAPA hay kiểm toán lại khoá KHÔNG làm trang đề
    tài cũ đi, nên vault giữ câu trả lời cũ về cổng (đo thật 05/12: ba trang cho ba câu trả lời về BTM G3)."""
    h = hashlib.sha256()
    try:
        tep = [(p.name, p) for p in sorted(p for p in thu_muc.iterdir() if p.is_file())]
    except OSError:
        return ""
    for ten, p in tep + _tep_qms(thu_muc):
        if p.name.startswith(".") or ".bak" in p.name or p.name.endswith((".lock", ".tmp")) or ".truoc-" in p.name:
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

    def them(pmid, doi, so=None) -> None:
        p = re.sub(r"\D", "", str(pmid or "")) if pmid else ""
        d = str(doi or "").strip()
        khoa = ("P", p) if p else (("D", d.lower()) if d else None)
        if khoa and khoa not in thay:
            thay.add(khoa)
            # `so` (05/12/2026): số thứ tự [n] trong mục TLTK của đề cương — bảng TLTK trên vault hiện [n] · tác giả · năm · tiêu đề
            ra.append({"pmid": p, "doi": d, **({"so": str(so).strip()} if str(so or "").strip() else {})})

    tep_dc = thu_muc / (TEP_DE_CUONG % thu_muc.name)
    if tep_dc.is_file():
        try:
            ds = _doc_tltk_de_cuong(tep_dc)
        except Exception as exc:  # noqa: BLE001 — đề cương hỏng/thiếu mục TLTK: nói ra rồi lùi nguồn
            ds = []
            canh_bao.append("đề cương nộp `%s` không đọc được mục TLTK (%s) — đã lùi nguồn" % (tep_dc.name, type(exc).__name__))
        if ds:
            khong = 0
            ds_khong: list[dict] = []
            for r in ds:
                if r.get("pmid") or r.get("doi"):
                    them(r.get("pmid"), r.get("doi"), r.get("so"))
                else:
                    khong += 1
                    ds_khong.append({"so": str(r.get("so") or "").strip(), "van_ban": str(r.get("van_ban") or "").strip()})
            return {"tham_khao": ra, "nguon": "%s (mục TÀI LIỆU THAM KHẢO)" % tep_dc.name, "khong_dinh_danh": khong,
                    "ds_khong_dinh_danh": ds_khong, "canh_bao": canh_bao}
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


HAN_NEN_RW_NGAY = 30              # khớp `tai_retraction_watch.HAN_NGAY` / `kiem_rut_bai_endnote.HAN_NGAY`


def nhan_rut_rw(r: dict, rw: dict | None, hom_nay: dt.date) -> tuple[str, bool]:
    """(nhãn, dương tính?) cho TLTK CHỈ có DOI theo nền Retraction Watch ngoại tuyến (ảnh chụp đối chiếu ba nơi, 05/12/2026).
    TLTK có PMID hoặc nền không tra được ⇒ ("", False). BẤT ĐỐI XỨNG: rút/quan ngại nêu NGAY bất kể tuổi nền; không thấy phán quyết
    chỉ là «chưa thấy trong danh mục ngày tải», nền quá hạn thì nói quá hạn — KHÔNG BAO GIỜ «chưa bị rút»."""
    if r.get("pmid") or not r.get("doi") or not isinstance(rw, dict) or not rw.get("do_duoc"):
        return "", False
    v = (rw.get("ket_qua") or {}).get(str(r["doi"]).strip())
    if not isinstance(v, dict):
        return "", False
    ngay = str(rw.get("ngay_nen") or "")
    if v.get("ket") == "rut":
        return ("nền Retraction Watch (tải %s) ghi ĐÃ RÚT%s — CẦN XEM, không dùng làm căn cứ"
                % (ngay or "?", (" ngày %s" % v["ngay_rut"]) if v.get("ngay_rut") else "")), True
    if v.get("ket") == "eoc":
        return "nền Retraction Watch (tải %s) ghi CÓ QUAN NGẠI (Expression of Concern) — CẦN XEM" % (ngay or "?"), True
    try:
        tuoi = (hom_nay - dt.date.fromisoformat(ngay)).days
    except ValueError:
        return "nền Retraction Watch không rõ ngày tải — chưa kiểm còn hạn", False
    if tuoi > HAN_NEN_RW_NGAY:
        return "nền Retraction Watch tải %s đã quá hạn %d ngày — chưa kiểm còn hạn" % (ngay, HAN_NEN_RW_NGAY), False
    return ("chưa thấy trong danh mục Retraction Watch tải %s (không có nghĩa là chưa bị rút; bài mới có thể chưa vào danh mục)"
            % ngay), False


def tra_hop_nhat(d: DeTai, tra, hom_nay: dt.date, rw: dict | None = None) -> list[tuple[dict, dict]]:
    """[(tài liệu, thông tin)] gộp hồ sơ vault + biên nhận A12 + nền Retraction Watch cho TLTK chỉ-DOI (05/12/2026, `rw`). Dương
    tính từ BẤT KỲ nguồn nào là nhận; nhãn «đã kiểm» của vault (còn hạn) thắng biên nhận/nền RW; vault «chưa kiểm» thì dùng biên
    nhận nếu có, rồi tới nền RW (biên nhận A12 chỉ phủ PMID)."""
    ra = []
    for r in d.tham_khao:
        t = dict(tra(r))
        nhan_bn, duong_bn = nhan_rut_bien_nhan(d, r, hom_nay)
        nhan_rw, duong_rw = nhan_rut_rw(r, rw, hom_nay)
        if t.get("rut_duong"):
            pass                                                  # vault đã dương tính: giữ nhãn của vault
        elif duong_bn:
            t["rut_nhan"], t["rut_duong"] = nhan_bn, True
        elif duong_rw:
            t["rut_nhan"], t["rut_duong"] = nhan_rw, True
        elif nhan_bn and t.get("rut_ma") != "da-kiem-con-han":
            t["rut_nhan"] = nhan_bn
        elif nhan_rw and t.get("rut_ma") != "da-kiem-con-han":
            t["rut_nhan"] = nhan_rw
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


TRAN_LY_DO_QMS = 160


def doc_qms(thu_muc: Path) -> dict:
    """Sổ khoá (`qms/SO_KHOA.json`, `so_khoa.py`) · kiểm toán khoá (`qms/KIEM_TOAN_KHOA.json`, `chuan_khoa.py kiem-toan`) · CAPA
    (`qms/CAPA/*.json`) của MỘT đề tài — CHỈ ĐỌC, không tự phân loại lại: hiện đúng `ket`/`loai` công cụ chính thức đã ghi kèm giờ
    ghi. Chưa có `qms/` ⇒ {}. Tệp hỏng ⇒ ghi vào `loi`, phần còn lại vẫn hiện (05/12/2026)."""
    q = thu_muc / "qms"
    if not q.is_dir():
        return {}
    ra: dict = {"so_khoa": {}, "tu_choi": 0, "kiem_toan": None, "capa": [], "loi": []}
    so = _doc_json(q / "SO_KHOA.json")
    if isinstance(so, dict) and isinstance(so.get("cong"), dict):
        for g, v in so["cong"].items():
            if isinstance(v, dict):
                ra["so_khoa"][str(g)] = {"phien_ban": v.get("phien_ban_hien_hanh"), "khoa_luc": str(v.get("khoa_luc") or ""),
                                         "mo_boi_capa": str(v.get("mo_boi_capa") or "")}
        ra["tu_choi"] = len(so.get("tu_choi") or []) if isinstance(so.get("tu_choi"), list) else 0
    elif (q / "SO_KHOA.json").exists():
        ra["loi"].append("SO_KHOA.json không đọc được")
    kt = _doc_json(q / "KIEM_TOAN_KHOA.json")
    if isinstance(kt, dict) and isinstance(kt.get("khau"), list):
        khau = {}
        for x in kt["khau"]:
            if isinstance(x, dict) and x.get("gate"):
                ly = [str(y) for y in (x.get("do") or []) + (x.get("chua_do") or [])]
                khau[str(x["gate"])] = {"ket": str(x.get("ket") or ""), "loai": str(x.get("loai") or ""),
                                        "capa_mo": str(x.get("capa_mo") or ""), "ly_do": ly[0][:TRAN_LY_DO_QMS] if ly else ""}
        ra["kiem_toan"] = {"luc": str(kt.get("luc") or ""), "ket_luan": str(kt.get("ket_luan") or ""), "khau": khau}
    elif (q / "KIEM_TOAN_KHOA.json").exists():
        ra["loi"].append("KIEM_TOAN_KHOA.json không đọc được")
    try:
        ds_capa = sorted((q / "CAPA").glob("*.json"))
    except OSError:
        ds_capa = []
    for f in ds_capa:
        c = _doc_json(f)
        if not isinstance(c, dict):
            ra["loi"].append("%s không đọc được" % f.name)
            continue
        pv = c.get("pham_vi") if isinstance(c.get("pham_vi"), dict) else {}
        ra["capa"].append({"ma": str(c.get("ma") or f.stem), "trang_thai": str(c.get("trang_thai") or ""),
                           "muc_do": str(c.get("muc_do") or ""), "han_xu_ly": str(c.get("han_xu_ly") or ""),
                           "cong": [str(g) for g in (pv.get("cong") or []) if isinstance(g, str)]})
    return ra


def _ket_buoc(c: dict | None):
    """Công cụ đo sống (`buoc_dang_mo`): True = đã khoá (kể cả ngoài thứ tự), False = chưa khoá, None = không đo/không rõ."""
    if not c or c.get("khong_do"):
        return None
    vt = str(c.get("vi_tri") or "")
    if vt in ("DA_KHOA", "KHOA_NGOAI_THU_TU"):
        return True if (vt != "DA_KHOA" or c.get("da_khoa") is True) else None
    return False if vt in VI_TRI else None


def lech_nguon_cong(d: DeTai) -> list[dict]:
    """Cổng mà các nguồn nói NGƯỢC nhau về «đã khoá và đạt»: công cụ đo sống · sổ khoá (khoá/đang mở bởi CAPA) · kiểm toán khoá
    (DAT / CHUA_DAT, KHONG_DAT). «Chưa đo được»/vắng không tính là lệch. Hệ ĐẶT CẠNH, không phán bên nào đúng. Thuần."""
    q = d.qms or {}
    theo = _cong_theo_ma(d)
    kt = ((q.get("kiem_toan") or {}).get("khau") or {})
    ra = []
    for g in CAC_CONG:
        sk = (q.get("so_khoa") or {}).get(g)
        b = _ket_buoc(theo.get(g)) if d.do_duoc else None
        s = None if not sk else (False if sk.get("mo_boi_capa") else (True if sk.get("khoa_luc") else None))
        k_ket = (kt.get(g) or {}).get("ket", "")
        k = True if k_ket == "DAT" else (False if k_ket in ("CHUA_DAT", "KHONG_DAT") else None)
        gia_tri = {x for x in (b, s, k) if x is not None}
        if len(gia_tri) == 2:
            ra.append({"gate": g, "buoc": b, "so_khoa": s, "kiem_toan": k})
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
    dt_.ds_khong_dinh_danh = list(dm.get("ds_khong_dinh_danh") or [])
    dt_.bien_nhan, dt_.bien_nhan_luc = doc_bien_nhan_rut(thu_muc)
    dt_.su_kien_ky = doc_su_kien_ky(thu_muc)
    dt_.qms = doc_qms(thu_muc)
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


LENH_KIEM_TOAN = "python3 medical-ebm-automation/tools/chuan_khoa.py kiem-toan --study %s"
NHAN_KIEM_TOAN = {"DAT": "✅ đạt", "CHUA_DO": "⚪ chưa đo được", "CHUA_DAT": "🟡 chưa đạt", "KHONG_DAT": "🔴 không đạt"}


def _nhan_buoc(v) -> str:
    return {True: "đã khoá", False: "chưa khoá"}.get(v, "không đo được")


def khoi_qms(d: DeTai, hom_nay: dt.date) -> list[str]:
    """Khối «Sổ khoá · CAPA · Kiểm toán khoá» (05/12/2026). Trước đây trang đề tài chỉ lấy trạng thái từ `buoc_dang_mo`; sổ khoá,
    CAPA và kết quả kiểm toán khoá nằm ngoài vault ⇒ cùng một cổng có thể đọc ra ba câu trả lời ở ba nơi mà không ai thấy. Nay hiện
    cả ba, ghi rõ giờ của ảnh chụp kiểm toán, và khi các nguồn nói NGƯỢC nhau thì đặt cảnh báo — không phán bên nào đúng."""
    q = d.qms or {}
    if not q:
        return []
    L = ["## Sổ khoá · CAPA · Kiểm toán khoá", ""]
    kt = q.get("kiem_toan") or {}
    luc = kt.get("luc", "")
    tuoi = ""
    try:
        ngay = dt.date.fromisoformat(luc[:10])
        tuoi = " — ảnh chụp **%d ngày** tuổi" % (hom_nay - ngay).days if (hom_nay - ngay).days >= 1 else ""
    except ValueError:
        pass
    L.append("Đọc NGUYÊN VĂN `qms/` của đề tài (chỉ đọc): sổ khoá `SO_KHOA.json` (`so_khoa.py`), kiểm toán khoá `KIEM_TOAN_KHOA.json` "
             "(`chuan_khoa.py kiem-toan`, ghi lúc **%s**%s), CAPA `qms/CAPA/`. Kiểm toán khoá là ảnh chụp lúc ghi — đo lại: `%s`." % (
                 _o(luc) or "chưa có", tuoi, LENH_KIEM_TOAN % d.ma))
    L.append("")
    theo = _cong_theo_ma(d)
    hang = []
    for g in CAC_CONG:
        sk = (q.get("so_khoa") or {}).get(g)
        k = (kt.get("khau") or {}).get(g)
        if not sk and not k:
            continue
        o_sk = "—" if not sk else ("mở lại bởi %s" % sk["mo_boi_capa"] if sk.get("mo_boi_capa") else
                                   ("khoá v%s (%s)" % (_o(sk.get("phien_ban")), _o(sk.get("khoa_luc", ""))[:10]) if sk.get("khoa_luc")
                                    else "chưa khoá"))
        o_kt = "—" if not k else "%s · %s%s" % (NHAN_KIEM_TOAN.get(k["ket"], _o(k["ket"])), _o(k.get("loai")),
                                               (" — " + _o(k["ly_do"])) if k.get("ly_do") else "")
        hang.append([g, _o(o_sk), o_kt.replace("|", "／"), _nhan_buoc(_ket_buoc(theo.get(g)) if d.do_duoc else None)])
    if hang:
        L.extend(_bang(["Cổng", "Sổ khoá", "Kiểm toán khoá (ảnh chụp)", "Công cụ đo sống (`%s`)" % TEN_CONG_CU], hang))
        L.append("")
    lech = lech_nguon_cong(d)
    if lech:
        L.append("> [!warning] Các nguồn nói khác nhau về %s — hệ ĐẶT CẠNH, không phán bên nào đúng" % ", ".join(x["gate"] for x in lech))
        for x in lech:
            L.append("> - %s: công cụ đo sống «%s» · sổ khoá «%s» · kiểm toán khoá «%s»." % (
                x["gate"], _nhan_buoc(x["buoc"]), {True: "khoá", False: "đang mở bởi CAPA"}.get(x["so_khoa"], "—"),
                {True: "đạt", False: "chưa đạt"}.get(x["kiem_toan"], "chưa đo được")))
        L.append("> Kiểm toán khoá cũ hơn lần đo sống thì đo lại trước khi dựa vào: `%s`." % (LENH_KIEM_TOAN % d.ma))
        L.append("")
    if q.get("capa"):
        L.extend(_bang(["CAPA", "Trạng thái", "Mức", "Hạn xử lý", "Cổng"],
                       [[_o(c["ma"]), _o(c["trang_thai"]), _o(c["muc_do"]), _o(c["han_xu_ly"]), _o(", ".join(c["cong"]))]
                        for c in q["capa"]]))
        L.append("")
    if q.get("tu_choi"):
        L.extend(["Sổ khoá ghi **%d** lần TỪ CHỐI khoá (xem `SO_KHOA.json → tu_choi`)." % q["tu_choi"], ""])
    for loi in q.get("loi") or []:
        L.extend(["> [!info] ⚪ %s — phần này không hiện (không có nghĩa là ổn)." % _o(loi), ""])
    return L


def _khoa_tltk(r: dict) -> str:
    return str(r.get("pmid") or "").strip() or str(r.get("doi") or "").strip()


def o_tai_lieu(r: dict, mo_ta: dict | None) -> str:
    """Ô «Tài liệu»: [n] Tác giả (năm). Tiêu đề — đọc từ bản ghi EndNote (ảnh chụp đối chiếu); chưa có ⇒ [n] hoặc «—»."""
    m = (mo_ta or {}).get(_khoa_tltk(r)) or {}
    so = ("[%s] " % m["so"]) if m.get("so") else (("[%s] " % r["so"]) if r.get("so") else "")
    tg, nam, td = m.get("tac_gia", ""), m.get("nam", ""), m.get("tieu_de", "")
    than = ("%s%s. " % (tg, (" (%s)" % nam) if nam else "") if tg else (("(%s) " % nam) if nam else "")) + td
    return _o((so + than).strip()) or "—"


def khoi_nhom_endnote(n: dict | None) -> list[str]:
    """Nhóm EndNote của đề tài ↔ danh mục TLTK hiện hành (05/12/2026, ảnh chụp đối chiếu ba nơi). Hệ CHỈ ĐỌC: không tự dời/xoá
    bản ghi; dời bản ghi thừa sang nhóm «… · TLTK đã thay» chỉ khi bác sĩ duyệt, phiên có người."""
    if not isinstance(n, dict):
        return []
    ten = _o(n.get("ten", ""))
    if not n.get("do_duoc"):
        return ["⚪ **Nhóm EndNote «%s»:** không đo được — %s (không có nghĩa là ổn)." % (ten, _o(n.get("ly_do") or "không rõ")), ""]
    if n.get("co_nhom") is False:
        return ["🟡 **Nhóm EndNote «%s»:** chưa có trong thư viện — %d tài liệu có bản ghi đang nằm ngoài nhóm." % (
            ten, len(n.get("thieu_khoi_nhom") or [])), ""]
    thua, ngoai = int(n.get("so_thua") or 0), list(n.get("thieu_khoi_nhom") or [])
    L = ["%s **Nhóm EndNote «%s»:** %d bản ghi%s%s." % (
        "🟡" if (thua or ngoai) else "🟢", ten, int(n.get("so_ban_ghi") or 0),
        (" · **%d bản ghi không còn là TLTK hiện hành**" % thua) if thua else " · khớp danh mục TLTK hiện hành",
        (" · %d TLTK nằm ngoài nhóm (%s)" % (len(ngoai), _o(", ".join(ngoai[:6])))) if ngoai else ""), ""]
    if thua:
        L.append("> [!note]- %d bản ghi trong nhóm không khớp TLTK nào của đề cương hiện hành (TLTK đã thay/bỏ)" % thua)
        L.append("> Hệ chỉ đọc — KHÔNG tự dời/xoá. Dời sang nhóm «… · TLTK đã thay» (không xoá) khi bác sĩ duyệt, phiên có người.")
        L.append(">")
        L.extend("> " + x for x in _bang(["Bản ghi", "Tài liệu", "Tệp"], [
            [str(b.get("rec")), _o("%s%s. %s" % (b.get("tac_gia") or "—", (" (%s)" % b["nam"]) if b.get("nam") else "",
                                                 b.get("tieu_de") or "")),
             "có" if b.get("so_tep") else "không"] for b in n.get("thua") or []]))
        if thua > len(n.get("thua") or []):
            L.append("> *… và %d bản ghi nữa.*" % (thua - len(n.get("thua") or [])))
        L.append("")
    return L


def render_de_tai(d: DeTai, hom_nay: dt.date, tra, endnote=None, bo_sung=None, ten_tltk=None, ten_kdd=None) -> str:
    """Ghi chú một đề tài. `tra(tham_khao_i)` → {"ten": tên hồ sơ hub|None, "rut_ma": str, "rut_nhan": str, "rut_duong": bool,
    "chu_de": [slug bản hiện hành…]} (bên gọi dựng từ hub của vault). Hàm thuần, tất định theo đầu vào.
    `endnote` (03/12/2026): (ô(tham_khao_i) → chuỗi, dòng tóm tắt) từ ảnh chụp đối chiếu ba nơi (`obsidian_dong_bo.endnote_de_tai`)
    ⇒ bảng TLTK thêm cột «EndNote» (số bản ghi + liên kết mở toàn văn/tóm tắt tiếng Việt); None ⇒ bảng như cũ.
    `bo_sung` (05/12/2026, `obsidian_dong_bo.bo_sung_de_tai`): {mo_ta, nhom, rw} ⇒ cột «Tài liệu» [n] · tác giả · năm · tiêu đề,
    dòng nhóm EndNote của đề tài, nhãn rút bài cho TLTK chỉ-DOI theo nền Retraction Watch; None ⇒ như cũ.
    `ten_tltk(tham_khao_i)` (05/12/2026, N7) → tên hồ sơ TLTK trên vault ⇒ cột «Nguồn» liên kết tới hồ sơ đó; None ⇒ như cũ.
    `ten_kdd(tltk_khong_dinh_danh_i)` (12/12/2026, nhóm F — chỉ khi cờ bật) → tên hồ sơ TLTK không định danh ⇒ bảng riêng thay
    câu đếm «Ngoài ra N tài liệu…»; None ⇒ như cũ."""
    bo_sung = bo_sung or {}

    def lk(r: dict, t: dict) -> str:
        ten = ten_tltk(r) if ten_tltk else None
        return ("[[%s]]" % ten) if ten else _ten_lien_ket(t, r)

    tra_cuu = tra_hop_nhat(d, tra, hom_nay, bo_sung.get("rw"))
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
                 + ["> - %s: %s" % (lk(r, t), t.get("rut_nhan", "")) for r, t in duong]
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
                ghi.append("vai: " + _vai_ky(c["vai_can"]))
            if c.get("cho_cong"):
                ghi.append("chờ cổng: " + ", ".join(c["cho_cong"]))
            hang.append([g, "cứng (người ký)" if c.get("cung") else "mềm", _o(c.get("muc")),
                         _o(c.get("status")) if c.get("status") != c.get("muc") else "—",
                         "%s %s%s" % (bt, _o(nhan), (" — " + _o("; ".join(ghi))) if ghi else "")])
        L.extend(_bang(["Cổng", "Loại", "Mức", "Trạng thái", "Vị trí"], hang))
        L.extend(["", "**Kết luận của công cụ đo:** %s" % _esc(d.ket_luan or "(không có)"), ""])
        if d.goi_ky:
            L.extend(["### Gói chữ ký (khoá theo thứ tự)", ""])
            L.extend(_bang(["Thứ tự", "Cổng", "Vai cần ký", "Cách khoá"],
                           [[_o(k.get("thu_tu")), _o(k.get("gate")), _vai_ky(k.get("vai")), _o(k.get("cach_khoa"))]
                            for k in d.goi_ky]))
            L.append("")
    L.extend(khoi_qms(d, hom_nay))
    L.append("## Tài liệu tham khảo của đề tài (%d)" % len(d.tham_khao))
    L.append("")
    for cb in d.canh_bao_tham_khao:
        L.extend(["> [!warning] %s" % _o(cb), ""])
    if d.khong_dinh_danh and ten_kdd and d.ds_khong_dinh_danh:
        L.extend(khoi_kdd_trang_de_tai(d, ten_kdd))
    elif d.khong_dinh_danh:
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
        if ten_tltk:
            so_hs = sum(1 for r in d.tham_khao if ten_tltk(r))
            L.append("")
            # chỉ kể phần hồ sơ THỰC CÓ: không có ảnh chụp đối chiếu ⇒ không có mô tả EndNote, không cột EndNote
            phan = (["tác giả · năm · tạp chí"] if bo_sung.get("mo_ta") else []) + ["đề tài trích", "rút bài"] + (
                ["bản ghi EndNote"] if endnote else [])
            L.append("**%d/%d** tài liệu có hồ sơ TLTK riêng trong `%s` (%s) — bấm vào cột «Nguồn»." % (
                so_hs, len(d.tham_khao), THU_MUC_TLTK, " · ".join(phan)))
        L.append("")
        if endnote:
            L.extend([endnote[1], ""])
        L.extend(khoi_nhom_endnote(bo_sung.get("nhom")))
        mo_ta = bo_sung.get("mo_ta")
        hang = []
        for r, t in tra_cuu[:TRAN_BANG_TLTK]:
            hang.append(([o_tai_lieu(r, mo_ta)] if mo_ta else []) +
                        [lk(r, t), ("[[%s]]" % t["ten"]) if t.get("ten") else "chưa có hồ sơ trong vault",
                         _o(t.get("rut_nhan", ""))] + ([endnote[0](r).replace("\n", " ").replace("|", "／")] if endnote else []))
        L.extend(_bang((["Tài liệu"] if mo_ta else []) + ["Nguồn", "Hồ sơ trong kho chứng cứ", "Rút bài"]
                       + (["EndNote"] if endnote else []), hang))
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


# ───────────────────────────── hồ sơ tài liệu tham khảo (N7) ─────────────────────────────
def _chuan_doi_tltk(doi) -> str:
    d = str(doi or "").strip()
    d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", d, flags=re.I)
    return d.lower()


def khoa_ho_so_tltk(r: dict, doi_sang_pmid: dict | None = None) -> tuple[str, str] | None:
    """Khoá GỘP của một TLTK giữa các đề tài: ("PMID", số) — kể cả khi đề tài này chỉ ghi DOI mà đề tài khác ghi cả PMID lẫn DOI
    (`doi_sang_pmid`); không có PMID ⇒ ("DOI", doi chữ thường); không định danh ⇒ None."""
    p = re.sub(r"\D", "", str(r.get("pmid") or ""))
    d = _chuan_doi_tltk(r.get("doi"))
    if not p and d and doi_sang_pmid:
        p = doi_sang_pmid.get(d, "")
    if p:
        return ("PMID", p)
    return ("DOI", d) if d else None


def ten_ho_so_tltk(khoa: tuple[str, str]) -> str:
    """«TLTK · PMID 123» / «TLTK · DOI 10.1_abc» — ký tự cấm trong tên tệp/liên kết Obsidian thay bằng «_»."""
    gt = re.sub(r'[\\/:*?"<>|#^\[\]\x00-\x1f]', "_", khoa[1]).strip().rstrip(". ")
    return "%s%s %s" % (TIEN_TO_TEN_TLTK, khoa[0], gt or "khong-ten")


def duong_ho_so_tltk(ten: str) -> str:
    return "%s/%s.md" % (THU_MUC_TLTK, ten)


def doi_sang_pmid_cua(ds: list[DeTai]) -> dict:
    """{doi chữ thường: PMID} từ các TLTK ghi CẢ HAI định danh (đề tài nào ghi trước thì thắng — thứ tự mã đề tài)."""
    ra: dict = {}
    for d in sorted(ds, key=lambda x: x.ma):
        for r in d.tham_khao:
            p = re.sub(r"\D", "", str(r.get("pmid") or ""))
            dd = _chuan_doi_tltk(r.get("doi"))
            if p and dd:
                ra.setdefault(dd, p)
    return ra


def gom_ho_so_tltk(ds: list[DeTai], hom_nay: dt.date, tra, endnote_theo_ma: dict | None = None,
                   bo_sung_theo_ma: dict | None = None) -> dict:
    """{khoá: hồ sơ} cho mọi TLTK có định danh của các đề tài. Hồ sơ = {ten, pmid, doi, mo_ta (EndNote: tác giả/năm/tiêu đề/tạp
    chí — đề tài nào có thì lấy), trich: [{ma, so, rut_nhan, rut_duong, endnote}], hub, chu_de}. Hàm thuần, tất định."""
    endnote_theo_ma = endnote_theo_ma or {}
    bo_sung_theo_ma = bo_sung_theo_ma or {}
    doi_sang_pmid = doi_sang_pmid_cua(ds)
    hs: dict = {}
    for d in sorted(ds, key=lambda x: x.ma):
        bs = bo_sung_theo_ma.get(d.ma) or {}
        en = endnote_theo_ma.get(d.ma)
        mo_ta = bs.get("mo_ta") or {}
        # TLTK đề tài này chỉ ghi DOI mà đề tài khác ghi cả PMID ⇒ TRA (hồ sơ kho · biên nhận · nền RW) bằng định danh đầy đủ, để
        # cùng một bài không mang hai nhãn rút bài khác nhau chỉ vì cách ghi; mô tả EndNote và số [n] vẫn theo bản ghi gốc.
        goc = list(d.tham_khao)
        du = [({**r, "pmid": doi_sang_pmid[_chuan_doi_tltk(r.get("doi"))]}
               if not re.sub(r"\D", "", str(r.get("pmid") or "")) and _chuan_doi_tltk(r.get("doi")) in doi_sang_pmid else r)
              for r in goc]
        for r0, (r, t) in zip(goc, tra_hop_nhat(replace(d, tham_khao=du), tra, hom_nay, bs.get("rw"))):
            k = khoa_ho_so_tltk(r, doi_sang_pmid)
            if k is None:
                continue
            h = hs.setdefault(k, {"khoa": k, "pmid": "", "doi": "", "mo_ta": {}, "trich": [], "hub": None, "chu_de": set()})
            p = re.sub(r"\D", "", str(r.get("pmid") or ""))
            h["pmid"] = h["pmid"] or p or (k[1] if k[0] == "PMID" else "")
            h["doi"] = h["doi"] or str(r.get("doi") or "").strip()
            m = mo_ta.get(_khoa_tltk(r0)) or mo_ta.get(_khoa_tltk(r)) or {}
            for f in ("tac_gia", "nam", "tieu_de", "tap_chi"):
                if m.get(f) and not h["mo_ta"].get(f):
                    h["mo_ta"][f] = m[f]
            so = m.get("so") or r0.get("so") or ""
            h["trich"].append({"ma": d.ma, "so": str(so), "rut_nhan": t.get("rut_nhan") or "", "rut_duong": bool(t.get("rut_duong")),
                               "endnote": en[0](r0).replace("\n", " ") if en else None})
            h["hub"] = h["hub"] or t.get("ten")
            h["chu_de"].update(t.get("chu_de") or [])
    # tên DUY NHẤT (hai DOI khác nhau chỉ ở ký tự cấm ⇒ thêm băm ngắn)
    dung: dict = {}
    for k in sorted(hs):
        ten = ten_ho_so_tltk(k)
        if ten.lower() in dung and dung[ten.lower()] != k:
            ten = "%s · %s" % (ten, _sha16("%s:%s" % k)[:6])
        dung[ten.lower()] = k
        hs[k]["ten"] = ten
        hs[k]["chu_de"] = sorted(hs[k]["chu_de"])
    return hs


def render_ho_so_tltk(h: dict) -> str:
    """Hồ sơ MỘT tài liệu tham khảo. KHÔNG chép tóm tắt/toàn văn NXB — chỉ mô tả thư mục (tác giả đầu · năm · tiêu đề · tạp chí từ
    bản ghi EndNote) + định danh. KHÔNG in ngày chạy (chạy lại không đổi tệp — KN-11). Rút bài bất đối xứng: dương tính từ BẤT KỲ đề
    tài nào là nhận; không có nhãn ⇒ «chưa kiểm rút bài», không bao giờ «chưa bị rút»."""
    duong = [x for x in h["trich"] if x["rut_duong"]]
    m = h["mo_ta"]
    fm = _khung_yaml({"ebm_sinh_tu_dong": True, "loai": "tltk-de-tai", "pmid": h["pmid"], "doi": h["doi"],
                      "nam": m.get("nam", ""), "tap_chi": m.get("tap_chi", ""),
                      "de_tai": sorted({x["ma"] for x in h["trich"]}), "co_ho_so_kho_chung_cu": bool(h["hub"]),
                      "da_rut_hoac_quan_ngai": bool(duong), "can_bac_si_kiem_chung": True,
                      "tags": ["ebm/tltk"] + (["ebm/da-rut"] if duong else [])})
    L = [fm, "", "# %s" % h["ten"], ""]
    tg, nam, td, tc = m.get("tac_gia", ""), m.get("nam", ""), m.get("tieu_de", ""), m.get("tap_chi", "")
    if tg or td:
        L.append("**Tài liệu:** %s%s%s%s" % (_o(tg) + " " if tg else "", ("(%s). " % _o(nam)) if nam else "",
                                             (_o(td).rstrip(".") + ". ") if td else "", ("*%s*." % _o(tc)) if tc else ""))
    else:
        L.append("**Tài liệu:** chưa đọc được mô tả từ EndNote (không có bản ghi, hoặc ảnh chụp đối chiếu chưa có) — tra theo định danh.")
    dd = []
    if h["pmid"]:
        dd.append("PMID [%s](https://pubmed.ncbi.nlm.nih.gov/%s/)" % (h["pmid"], h["pmid"]))
    if h["doi"]:
        dd.append("DOI [%s](https://doi.org/%s)" % (_esc(h["doi"]), h["doi"].replace(" ", "%20").replace("(", "%28").replace(")", "%29")))
    L.extend(["**Định danh:** " + " · ".join(dd), "",
              "> [!warning] %s" % CUNG_CO_KIEM_CHUNG,
              "> Hồ sơ **sinh tự động một chiều** từ danh mục TLTK của đề tài + bản ghi EndNote. Chỉ mô tả thư mục và định danh — "
              "không chép tóm tắt/toàn văn của nhà xuất bản. Không sửa ở đây (sẽ bị ghi đè).", ""])
    if duong:
        L.extend(["> [!danger] Tài liệu đã bị rút hoặc có quan ngại"] + ["> - %s" % _o(x["rut_nhan"]) for x in duong]
                 + ["> Không dùng làm căn cứ; rà đề cương/danh mục trích dẫn của các đề tài dưới đây.", ""])
    co_en = any(x["endnote"] is not None for x in h["trich"])
    L.extend(["## Đề tài trích tài liệu này", ""])
    L.extend(_bang(["Đề tài", "Số trong đề cương", "Rút bài (theo hồ sơ của đề tài)"] + (["EndNote"] if co_en else []),
                   [["[[%s]]" % ten_tep(x["ma"]), ("[%s]" % _o(x["so"])) if x["so"] else "—",
                     _o(x["rut_nhan"]) or "chưa kiểm rút bài"] + ([(x["endnote"] or "⚪").replace("|", "／")] if co_en else [])
                    for x in h["trich"]]))
    L.extend(["", "## Hồ sơ trong kho chứng cứ", ""])
    L.append(("[[%s]] — hồ sơ nguồn của kho chứng cứ (các mục chứng cứ dùng nguồn này, nhãn rút bài của kho)." % h["hub"]) if h["hub"]
             else "Chưa có hồ sơ trong kho chứng cứ của vault — không có nghĩa là có vấn đề (nhiều TLTK đề tài không phải nguồn của "
                  "dashboard chứng cứ).")
    L.append("")
    if h["chu_de"]:
        L.extend(["## Chủ đề chứng cứ liên quan", "", "Chủ đề (bản HIỆN HÀNH) dùng nguồn này — hệ chỉ đặt cạnh, không phán.", ""])
        L.extend("- [[%s]]" % s for s in h["chu_de"][:TRAN_CHU_DE_LIEN_QUAN])
        L.append("")
    L.extend(["---", "*%s. Không PII. Quay lại: %s · [[%s]]*" % (
        CUNG_CO_KIEM_CHUNG, " · ".join("[[%s]]" % ten_tep(ma) for ma in sorted({x["ma"] for x in h["trich"]})), TEN_CHI_MUC)])
    return "\n".join(L).rstrip() + "\n"


# ─────────────── TLTK KHÔNG định danh: khoá ổn định + hồ sơ (nhóm F, 12/12/2026 — bác sĩ: «Làm cả A đến F») ───────────────
# Sách, văn bản quy phạm trước đây chỉ được ĐẾM ở trang đề tài (nhật ký 05/12 «Giới hạn còn lại»). Cờ `EBM_TLTK_KHONG_DINH_DANH`
# TẮT mặc định; bật ⇒ mỗi TLTK không PMID/DOI có hồ sơ riêng nối hai chiều với trang đề tài. Biến môi trường thắng; vắng ⇒ đọc
# khoá `tltk_khong_dinh_danh: true` trong lời khai vault `~/.ebm-obsidian-vault.json` (lượt nền launchd KHÔNG thấy biến môi
# trường của shell — chỉ biến môi trường thì lượt nền sẽ gỡ hồ sơ mà lượt tay vừa sinh). Số TLTK, danh mục có định danh và hồ sơ
# PMID/DOI KHÔNG đổi khi bật/tắt.
BIEN_CO_TLTK_KDD = "EBM_TLTK_KHONG_DINH_DANH"
KHOA_KHAI_TLTK_KDD = "tltk_khong_dinh_danh"
_CO_BAT = {"1", "bat", "true", "yes", "on", "co"}
_CO_TAT = {"0", "tat", "false", "no", "off", "khong"}
LOAI_KHOA_KDD = ("ISBN", "VB", "URL", "TL")     # thứ tự ưu tiên khi một TLTK mang nhiều dấu hiệu
MO_TA_LOAI_KDD = {
    "ISBN": "ISBN-13 chuẩn hoá (ISBN-10 đổi sang ISBN-13; sai số kiểm tra ⇒ không dùng)",
    "VB": "số hiệu văn bản quy phạm + năm ban hành",
    "URL": "băm SHA-256 (12 ký tự) của địa chỉ trang đã chuẩn hoá",
    "TL": "băm SHA-256 (12 ký tự) của nguyên văn TLTK đã chuẩn hoá — đổi CHỮ của TLTK thì khoá đổi (không có ISBN/số hiệu/URL)",
}
_R_ISBN = re.compile(r"\bISBN(?:-1[03])?[^\S\n]*[:：]?[^\S\n]*((?:\d[\s-]?){9}[\dXx](?:[\s-]?\d){0,3})", re.I)
_R_VB = re.compile(r"\b(?:Quyết\s+định|Thông\s+tư(?:\s+liên\s+tịch)?|Nghị\s+định|Nghị\s+quyết|Công\s+văn|Chỉ\s+thị|Luật|Pháp\s+lệnh|"
                   r"Văn\s+bản\s+hợp\s+nhất)\s+(?:số\s+)?(\d+(?:/(?:19|20)\d{2})?/[A-ZĐ0-9]+(?:[-–][A-ZĐ0-9]+)*)", re.I)
_R_NAM_SAU_VB = re.compile(r"^[^.;]{0,80}?(?:ngày\s+\d{1,2}[/.-]\d{1,2}[/.-]|năm\s+)((?:19|20)\d{2})\b", re.I)
_R_URL = re.compile(r"https?://[^\s<>\[\]()]+", re.I)


def bat_tltk_khong_dinh_danh(env: dict | None = None, home: Path | None = None) -> tuple[bool, str]:
    """(bật?, lời báo cờ hỏng). Biến môi trường `EBM_TLTK_KHONG_DINH_DANH` thắng (bat/1 · tat/0); vắng ⇒ khoá
    `tltk_khong_dinh_danh` (đúng kiểu `true`) trong `~/.ebm-obsidian-vault.json`; vắng/hỏng ⇒ TẮT. Giá trị lạ ⇒ TẮT + lời báo."""
    e = os.environ if env is None else env
    v = str(e.get(BIEN_CO_TLTK_KDD) or "").strip().lower()
    if v in _CO_BAT:
        return True, ""
    if v in _CO_TAT:
        return False, ""
    if v:
        return False, "cờ %s=%r không hợp lệ (bat/tat) — coi như TẮT" % (BIEN_CO_TLTK_KDD, v)
    khai = _doc_json((Path(home) if home else Path.home()) / ".ebm-obsidian-vault.json")
    return (isinstance(khai, dict) and khai.get(KHOA_KHAI_TLTK_KDD) is True), ""


def _tong_isbn13(c: str) -> int:
    return sum((1 if i % 2 == 0 else 3) * int(x) for i, x in enumerate(c))


def _isbn13(tho: str) -> str:
    """Chuỗi ISBN thô → ISBN-13 13 chữ số; sai độ dài/số kiểm tra ⇒ ""."""
    c = re.sub(r"[^\dXx]", "", tho).upper()
    if len(c) == 10 and c[:9].isdigit() and (c[9].isdigit() or c[9] == "X"):
        if (sum((10 - i) * int(x) for i, x in enumerate(c[:9])) + (10 if c[9] == "X" else int(c[9]))) % 11:
            return ""
        c = "978" + c[:9]
        return c + str((10 - _tong_isbn13(c) % 10) % 10)
    if len(c) == 13 and c.isdigit() and c[:3] in ("978", "979"):
        return c if _tong_isbn13(c) % 10 == 0 else ""
    return ""


def _chuan_van(van: str) -> str:
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", van).casefold()))


def khoa_on_dinh_kdd(van_ban: str) -> tuple[str, str] | None:
    """Khoá ỔN ĐỊNH của một TLTK không PMID/DOI, tất định theo nguyên văn: ("ISBN", 13 số) > ("VB", "<số hiệu> (<năm>)") >
    ("URL", băm 12) > ("TL", băm 12 của nguyên văn chuẩn hoá). Văn bản rỗng ⇒ None. Số hiệu không mang năm (Quyết định
    «56/QĐ-BYT» lặp lại mỗi năm) ⇒ lấy năm ở «ngày dd/mm/yyyy»/«năm yyyy» ngay sau; không thấy năm ⇒ KHÔNG dùng khoá VB (tránh
    gộp nhầm hai văn bản cùng số khác năm)."""
    van = unicodedata.normalize("NFC", str(van_ban or "")).strip()
    if not van:
        return None
    for m in _R_ISBN.finditer(van):
        i = _isbn13(m.group(1))
        if i:
            return ("ISBN", i)
    for m in _R_VB.finditer(van):
        so = m.group(1).replace("–", "-").upper()
        if re.search(r"/(?:19|20)\d{2}/", so):
            return ("VB", so)
        n = _R_NAM_SAU_VB.match(van[m.end():])
        if n:
            return ("VB", "%s (%s)" % (so, n.group(1)))
    u = _R_URL.search(van)
    if u:
        url = u.group(0).rstrip(".,;:")
        sc, _, con = url.partition("://")
        host, gach, duong = con.partition("/")
        return ("URL", _sha16("url:%s://%s%s%s" % (sc.lower(), host.lower(), gach, duong))[:12])
    chuan = _chuan_van(van)
    return ("TL", _sha16("tl:" + chuan)[:12]) if chuan else None


def gom_ho_so_kdd(ds: list[DeTai]) -> dict:
    """{khoá: hồ sơ} cho mọi TLTK KHÔNG định danh của các đề tài: {khoa, van_ban (bản của đề tài đầu theo mã), trich: [{ma, so}]}.
    Hai đề tài trích cùng văn bản (cùng khoá) ⇒ MỘT hồ sơ. Hàm thuần, tất định (thứ tự mã đề tài, rồi thứ tự TLTK)."""
    hs: dict = {}
    for d in sorted(ds, key=lambda x: x.ma):
        for r in d.ds_khong_dinh_danh:
            k = khoa_on_dinh_kdd(r.get("van_ban"))
            if k is None:
                continue
            h = hs.setdefault(k, {"khoa": k, "van_ban": r.get("van_ban") or "", "trich": []})
            x = {"ma": d.ma, "so": str(r.get("so") or "")}
            if x not in h["trich"]:
                h["trich"].append(x)
    return hs


def render_ho_so_kdd(h: dict) -> str:
    """Hồ sơ MỘT TLTK không định danh. Chỉ nguyên văn mô tả thư mục của chính đề cương + khoá ổn định; KHÔNG in ngày chạy (chạy lại
    không đổi tệp — KN-11). Không có PMID/DOI ⇒ không kiểm rút bài/hiệu lực theo định danh được — nói ra (⚪), không bao giờ «chưa
    bị rút» hay «còn hiệu lực»."""
    loai, gt = h["khoa"]
    fm = _khung_yaml({"ebm_sinh_tu_dong": True, "loai": "tltk-de-tai-khong-dinh-danh", "khoa_loai": loai, "khoa_gia_tri": gt,
                      "de_tai": sorted({x["ma"] for x in h["trich"]}), "can_bac_si_kiem_chung": True,
                      "tags": ["ebm/tltk", "ebm/tltk-khong-dinh-danh"]})
    L = [fm, "", "# %s" % h["ten"], "", "**Tài liệu:** %s" % _esc(h["van_ban"]), "",
         "**Định danh ổn định:** `%s:%s` — %s. Tài liệu không có PMID/DOI." % (loai.lower(), gt, MO_TA_LOAI_KDD[loai])]
    u = _R_URL.search(h["van_ban"])
    if u:
        L.append("**Địa chỉ:** <%s>" % u.group(0).rstrip(".,;:"))
    L.extend(["", "> [!warning] %s" % CUNG_CO_KIEM_CHUNG,
              "> Hồ sơ **sinh tự động một chiều** từ mục TLTK của đề cương nộp. Không sửa ở đây (sẽ bị ghi đè).", "",
              "> [!info] ⚪ Không có PMID/DOI — CHƯA kiểm rút bài / hiệu lực theo định danh được (không có nghĩa là chưa bị rút hay "
              "còn hiệu lực). Văn bản quy phạm: đối chiếu văn bản thay thế ở nguồn chính thức.", "",
              "## Đề tài trích tài liệu này", ""])
    L.extend(_bang(["Đề tài", "Số trong đề cương"],
                   [["[[%s]]" % ten_tep(x["ma"]), ("[%s]" % _o(x["so"])) if x["so"] else "—"] for x in h["trich"]]))
    L.extend(["", "---", "*%s. Không PII. Quay lại: %s · [[%s]]*" % (
        CUNG_CO_KIEM_CHUNG, " · ".join("[[%s]]" % ten_tep(ma) for ma in sorted({x["ma"] for x in h["trich"]})), TEN_CHI_MUC)])
    return "\n".join(L).rstrip() + "\n"


def khoi_kdd_trang_de_tai(d: DeTai, ten_kdd) -> list[str]:
    """Bảng TLTK không định danh ở trang đề tài (cờ bật): [n] · tài liệu · liên kết hồ sơ. Không đổi số TLTK đã có."""
    if not d.ds_khong_dinh_danh:
        return []
    hang = []
    for r in d.ds_khong_dinh_danh:
        ten = ten_kdd(r)
        van = r.get("van_ban") or ""
        hang.append([("[%s]" % _o(r.get("so"))) if r.get("so") else "—", _o(van[:160] + ("…" if len(van) > 160 else "")),
                     ("[[%s]]" % ten) if ten else "⚪ không lập được khoá"])
    return (["### Tài liệu không có PMID/DOI (%d)" % len(d.ds_khong_dinh_danh), "",
             "Sách, văn bản quy phạm, trang web — mỗi tài liệu một hồ sơ với định danh ổn định (ISBN · số hiệu văn bản · băm URL · "
             "băm nguyên văn). Không kiểm rút bài theo định danh được.", ""]
            + _bang(["Số", "Tài liệu", "Hồ sơ"], hang) + [""])


TRAN_COT_DE_TAI = 3          # số đề tài đặt cạnh nhau trong một bảng cổng; nhiều hơn thì sang bảng kế


VAI_KY = {"IRB": "Hội đồng Đạo đức", "PI": "chủ nhiệm đề tài", "STATISTICIAN": "thống kê viên", "DATA_MANAGER": "người quản lý dữ liệu",
          "INDEPENDENT_PEER_REVIEWER": "phản biện độc lập"}


def _vai_ky(vai) -> str:
    """Mã vai của `gate_contract` ⇒ cách gọi tiếng Việt; vai lạ giữ nguyên mã, không đoán."""
    return _o(", ".join(VAI_KY.get(str(v).strip().upper(), str(v)) for v in (vai or [])))


def render_chi_muc(ds: list[DeTai], hom_nay: dt.date, tra) -> str:
    """Chỉ mục «Đề tài nghiên cứu»: bảng đề tài × G0–G10 + việc chờ chữ ký theo VAI."""
    fm = _khung_yaml({"ebm_sinh_tu_dong": True, "loai": "chi-muc-de-tai", "so_de_tai": len(ds), "tags": ["ebm/chi-muc"]})
    L = [fm, "", "# %s" % TEN_CHI_MUC,
         "Đề tài THẬT của hệ nghiên cứu G0–G10 và tình trạng từng cổng, đo trực tiếp ngày **%s**. Bản chụp một chiều; "
         "chữ ký thật chỉ ở sổ cái qua `approve_gate.py`." % hom_nay.isoformat(), ""]
    if not ds:
        L.extend(["Không thấy đề tài thật nào trong `exports/` của máy này.", ""])
    else:
        hang = []
        for d in ds:
            theo = _cong_theo_ma(d)
            o = ([" ".join(phan_loai(theo[g])[1:]) if g in theo else "❔ không rõ" for g in CAC_CONG] if d.do_duoc
                 else ["⚪ không đo được"] * len(CAC_CONG))
            gop = tra_hop_nhat(d, tra, hom_nay)
            co = sum(1 for _, t in gop if t.get("ten"))
            da_rut = sum(1 for _, t in gop if t.get("rut_duong"))
            hang.append(["[[%s]]" % ten_tep(d.ma), d.khau_dang_mo or ("⚪" if not d.do_duoc else "—")] + o +
                        ["%d/%d" % (co, len(d.tham_khao)), "🔴 %d" % da_rut if da_rut else "—"])
        # Mỗi đề tài MỘT CỘT, mỗi cổng một hàng (23/12/2026): mười lăm cột nằm ngang rộng 981 px trên khổ đọc 700 px, cổng cuối bị cuộn khuất
        cot = ["Khâu đang mở"] + CAC_CONG + ["Tài liệu có hồ sơ", "Nguồn đã rút"]
        for i in range(0, len(hang), TRAN_COT_DE_TAI):
            nhom = hang[i:i + TRAN_COT_DE_TAI]
            L.extend(_bang(["Cổng"] + [h[0] for h in nhom], [[ten] + [h[k + 1] for h in nhom] for k, ten in enumerate(cot)]) + [""])
        L.extend(["", "## Việc chờ chữ ký (theo vai)", ""])
        cho = []
        for d in ds:
            for k in d.goi_ky:
                cho.append([("[[%s]]" % ten_tep(d.ma)), _o(k.get("gate")), _vai_ky(k.get("vai"))])
        if cho:
            L.extend(_bang(["Đề tài", "Cổng", "Vai cần ký"], cho))
            L.append("")
            L.append("Máy KHÔNG ký thay: mỗi chữ ký là của đúng vai, qua `approve_gate.py`.")
        else:
            L.append("Không có gói chữ ký nào đang chờ (hoặc chưa đo được — xem cột ⚪).")
        L.append("")
    L.extend(["---", "*%s. Không PII. Quay lại: [[00 Bắt đầu]]*" % CUNG_CO_KIEM_CHUNG])
    return "\n".join(L).rstrip() + "\n"


def dung_lop(ds: list[DeTai], hom_nay: dt.date, tra, endnote_cua=None, bo_sung_cua=None, ho_so_tltk: bool = True,
             tltk_khong_dinh_danh: bool | None = None) -> dict[str, str]:
    """{đường dẫn tương đối: văn bản} của cả lớp (mỗi đề tài một ghi chú + chỉ mục + hồ sơ TLTK — N7). `endnote_cua(mã)` → tham
    số `endnote` của `render_de_tai` (None = không có cột EndNote cho đề tài đó). `ho_so_tltk=False` ⇒ không sinh hồ sơ TLTK.
    `tltk_khong_dinh_danh` (nhóm F): None ⇒ đọc cờ `bat_tltk_khong_dinh_danh()`; True ⇒ thêm hồ sơ cho TLTK không PMID/DOI."""
    if tltk_khong_dinh_danh is None:
        tltk_khong_dinh_danh = bat_tltk_khong_dinh_danh()[0]
    en = {d.ma: (endnote_cua(d.ma) if endnote_cua else None) for d in ds}
    bs = {d.ma: (bo_sung_cua(d.ma) if bo_sung_cua else None) for d in ds}
    hs = gom_ho_so_tltk(ds, hom_nay, tra, en, bs) if ho_so_tltk else {}
    doi_sang_pmid = doi_sang_pmid_cua(ds)

    def ten_tltk(r: dict):
        k = khoa_ho_so_tltk(r, doi_sang_pmid)
        return hs[k]["ten"] if k in hs else None

    kdd = gom_ho_so_kdd(ds) if (ho_so_tltk and tltk_khong_dinh_danh) else {}
    dung = {h["ten"].lower() for h in hs.values()}
    for k in sorted(kdd):
        ten = ten_ho_so_tltk(k)
        if ten.lower() in dung:          # va tên (khác tiền tố loại nên gần như không xảy ra) ⇒ thêm băm ngắn, không đè hồ sơ khác
            ten = "%s · %s" % (ten, _sha16("kdd:%s:%s" % k)[:6])
        dung.add(ten.lower())
        kdd[k]["ten"] = ten

    def ten_kdd(r: dict):
        k = khoa_on_dinh_kdd(r.get("van_ban"))
        return kdd[k]["ten"] if k in kdd else None

    ra = {duong_ghi_chu(d.ma): render_de_tai(d, hom_nay, tra, en[d.ma], bs[d.ma], ten_tltk=ten_tltk if hs else None,
                                             ten_kdd=ten_kdd if kdd else None) for d in ds}
    ra[DUONG_CHI_MUC] = render_chi_muc(ds, hom_nay, tra)
    for h in hs.values():
        ra[duong_ho_so_tltk(h["ten"])] = render_ho_so_tltk(h)
    for h in kdd.values():
        ra[duong_ho_so_tltk(h["ten"])] = render_ho_so_kdd(h)
    return ra


def phan_hub_nguoc(ma_de_tai: list[str]) -> list[str]:
    """Đoạn thêm vào hồ sơ nguồn: đề tài nghiên cứu nào trích nguồn này (liên kết ngược)."""
    if not ma_de_tai:
        return []
    return (["## Đề tài nghiên cứu trích nguồn này", ""]
            + ["- [[%s]]" % ten_tep(m) for m in sorted(set(ma_de_tai))]
            + ["", "*Nếu nguồn này bị rút hay có bản cập nhật chứng cứ đổi quyết định, rà các đề tài trên (đề cương, danh mục trích dẫn).*", ""])
