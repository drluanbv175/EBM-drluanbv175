#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BẢN SAO ĐỌC MỘT CHIỀU của kho chứng cứ sang Obsidian — 01/12/2026.

Bác sĩ giao: «Hoàn thiện vấn đề kết nối Obsidian … giúp hệ thống nghiên cứu y khoa và cập nhật chứng cứ y khoa ngày
càng hoàn thiện hơn». Công cụ này dựng một VAULT SINH TỰ ĐỘNG từ các dashboard chứng cứ ĐÃ QUA CỔNG, để bác sĩ đọc bằng
liên kết ngược (backlink) và đồ thị — thứ mà 249 trang HTML rời nhau không cho thấy.

GIÁ TRỊ THẬT (đo 01/12/2026 bằng chính công cụ này trên kho sống: 249 dashboard, 247 được xuất — 2 bị loại vì là bản giả/mẫu hoặc công cụ, liệt kê ở «Không xuất»)
  • 2550 hồ sơ nguồn (PMID/DOI); 1384 nguồn được trích ở ≥ 2 chủ đề. Trong đó 149 nguồn mang `decision` hoặc `gradeLevel`
    (không kể `na`) KHÁC nhau giữa các mục: 118 khác `decision`, 97 khác mức chứng cứ (có nguồn khác cả hai). Không trang HTML
    nào cho thấy điều đó; ghi chú «Bằng chứng/PMID n» đặt các bản cạnh nhau (luật CLAUDE.md §6: hai bản ngược nhau ⇒ chỉ ĐẶT
    CẠNH, không đoán bên nào đúng, không đổi `decision`). Số đo thay đổi theo kho — chạy lại công cụ để có số mới.
  • Chỉ mục «Cần kiểm rút bài» / «Độ tươi» / «Không xuất» nói THẲNG phần chưa đo được, không im lặng như xanh.

RANH GIỚI — đọc kỹ trước khi sửa (đây là chỗ công cụ này dễ gây hại nhất)
  1. MỘT CHIỀU: hệ → vault. Công cụ KHÔNG đọc ngược gì từ vault, KHÔNG ghi vào dashboard, sổ cái, `EBM_MASTER`, sổ xác
     minh nguồn. Ghi chú bác sĩ tự viết trong vault không phải chứng cứ đã qua cổng và không bao giờ đi ngược vào hệ.
  2. KHÔNG tự phán: không đổi `decision`, không nâng/hạ `gradeLevel`; `na` ≠ «chứng cứ yếu».
  3. RÚT BÀI bất đối xứng (CLAUDE.md §6): dương tính từ sổ/nền Retraction Watch ⇒ nêu NGAY; «đã kiểm» chỉ khi sổ có dấu vết
     kiểm CÒN HẠN; mọi trường hợp còn lại là «CHƯA KIỂM rút bài» — tuyệt đối không viết «chưa bị rút». Sổ hỏng/không đọc
     được ⇒ TOÀN BỘ thành «chưa kiểm» kèm cảnh báo ở trang đầu, không bao giờ trượt về xanh.
  4. CHỈ dashboard qua cổng liêm chính `verify_dashboard.py` (ngoại tuyến) mới được xuất; FAIL/không đo được/giả-mẫu/công cụ
     ⇒ KHÔNG xuất và được LIỆT KÊ ở «Chỉ mục/Không xuất» (không vứt âm thầm). Kết quả cổng cache theo băm dashboard + băm cổng,
     hết hạn sau 7 ngày.
  5. VAULT PHẢI NẰM NGOÀI mọi cây đồng bộ đám mây: OneDrive, iCloud (Desktop & Documents), Dropbox, Google Drive. Lý do đo
     được 01/12/2026: `~/Documents` của máy này BẬT iCloud Drive; hàng nghìn tệp nhỏ sinh lại sẽ làm đám mây đồng bộ rồi (iCloud
     còn «tối ưu dung lượng» đẩy tệp thành chỉ-trên-mây); OneDrive từng bật hộp «Remove» vì tệp tạo-rồi-xoá. Vault sinh được
     TÁI SINH trên mỗi máy ⇒ không cần đồng bộ. Mặc định `~/Obsidian-EBM` (Windows: `%USERPROFILE%\\Obsidian-EBM`).
  6. KHÔNG mất dữ liệu của bác sĩ: chỉ ghi đè/xoá tệp CÓ TRONG manifest và còn nguyên băm; tệp bị sửa tay được sao lưu sang
     `_ban-sua-tay/` (đuôi `.bak`, Obsidian không đánh chỉ mục) rồi mới ghi đè; tệp lạ trùng tên KHÔNG bị đụng; thư mục
     `Ghi chú của tôi/` không bao giờ bị ghi/xoá; van an toàn: số chủ đề xuất giảm quá nửa ⇒ không xoá (nghi mất đồng bộ).
  7. KHÔNG PII, KHÔNG toàn văn nhà xuất bản (Wiley/Elsevier cấm TDM): chỉ nội dung dashboard đã qua cổng + liên kết nguồn.
  8. KHÔNG tự đăng ký vault vào cài đặt ứng dụng Obsidian — bác sĩ mở một lần: Obsidian → «Mở thư mục làm vault».

CÁCH DÙNG
    python3 tools/xuat_obsidian.py --khoi-tao        # tạo vault + cấu hình đồ thị (chỉ nếu chưa có)
    python3 tools/xuat_obsidian.py                   # chạy THỬ: tính và báo cáo, KHÔNG ghi vault
    python3 tools/xuat_obsidian.py --ap-dung         # sinh/cập nhật bản sao
    python3 tools/xuat_obsidian.py --kiem            # (hook/tu_sua_chua) 0 = mới hoặc chưa bật · 1 = đã cũ
    python3 tools/xuat_obsidian.py --phong-nen       # phóng lượt --ap-dung ở NỀN (có khoá, ngoài OneDrive)

Mã thoát: 0 xong/ổn/chưa bật · 1 đã cũ (--kiem) · 2 dùng sai (vault không hợp lệ…) · 3 không đo được (thiếu dữ liệu/cổng/đang có
lượt khác). Chạy cả macOS lẫn Windows: `Path`, `sys.executable`, UTF-8, tệp ghi newline="\\n".
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]

PHIEN_BAN_KHUON = 1                       # đổi khuôn ghi chú ⇒ tăng số này để ép sinh lại toàn bộ
TEN_MANIFEST = ".ebm-manifest.json"
THU_MUC_CHU_DE = "Chủ đề"
THU_MUC_BANG_CHUNG = "Bằng chứng"
THU_MUC_CHI_MUC = "Chỉ mục"
THU_MUC_CUA_TOI = "Ghi chú của tôi"
THU_MUC_BAN_SUA_TAY = "_ban-sua-tay"
TEN_TRANG_DAU = "00 Bắt đầu.md"
HAN_CONG_NGAY = 7                         # kết quả cổng cache tối đa 7 ngày
HAN_KHOA_GIAY = 20 * 60
NGUONG_GIAM = 0.5                         # số chủ đề xuất giảm dưới 50% bản trước ⇒ không xoá bản cũ
SO_LUONG_CONG_SONG_SONG = 4
THU_MUC_KHOA = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
TEP_KHOA = THU_MUC_KHOA / "obsidian-ban-sao.khoa"

CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"

GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp", "na": "Không phân hạng", "": ""}
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc chọn lọc", "notyet": "Chưa đủ thay đổi", "": ""}
STRENGTH = {"strong": "Mạnh", "weak": "Yếu/có điều kiện", "conditional": "Có điều kiện", "": ""}

# Dấu hiệu dashboard GIẢ/MẪU — cùng danh sách với EBM_MASTER/tools/notebooklm_export.py (nguồn cũ, ngoài git).
DAU_HIEU_GIA = [
    "dân số: mock", "population:'mock", 'population:"mock', "mock'", 'mock"',
    "mẫu để kiểm", "kiểm cấu trúc", "bản dựng lại", "placeholder", "lorem",
    "dữ liệu mẫu", "câu hành động tiếng việt mẫu",
]

MA_RUT = ("da-rut", "quan-ngai", "da-kiem-con-han", "chua-kiem-rut-bai")
NHAN_RUT = {
    "da-rut": "ĐÃ BỊ RÚT",
    "quan-ngai": "CÓ QUAN NGẠI (Expression of Concern)",
    "da-kiem-con-han": "Đã kiểm rút bài (còn hạn trong sổ)",
    "chua-kiem-rut-bai": "CHƯA KIỂM rút bài",
}
LOI_CHUA_KIEM = ("sổ không có dấu vết kiểm còn hạn cho định danh này; không có nghĩa là bài còn nguyên vẹn — "
                 "kiểm bằng `tools/so_xac_minh_nguon.py` trước khi dựa vào")


# ───────────────────────────── tiện ích chung ─────────────────────────────
def sha16(x) -> str:
    """Băm SHA-256 rút gọn 16 ký tự (chuỗi hoặc bytes)."""
    if isinstance(x, str):
        x = x.encode("utf-8")
    return hashlib.sha256(x).hexdigest()[:16]


def bay_gio_iso() -> str:
    return dt.datetime.now().replace(microsecond=0).isoformat()


def nap_module(duong: Path, ten: str):
    """Nạp một tệp .py theo đường dẫn (không đụng sys.path). Lỗi ⇒ ném ngoại lệ cho caller quyết."""
    spec = importlib.util.spec_from_file_location(ten, str(duong))
    if spec is None or spec.loader is None:
        raise ImportError("không nạp được " + str(duong))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


_DAU_HIEU_DONG_BO = ("onedrive", "cloudstorage", "mobile documents", "dropbox", "google drive", "googledrive", "icloud")


def vault_hop_le(vault: Path, goc: Path | None = None, home: Path | None = None) -> tuple[bool, str]:
    """Vault phải NGOÀI cây đồng bộ đám mây và NGOÀI repo/cây dữ liệu. Trả (hợp lệ, lý do nếu không)."""
    r = Path(vault).expanduser().resolve()
    thanh = [p.lower() for p in r.parts]
    for dau in _DAU_HIEU_DONG_BO:
        if any(dau in p for p in thanh):
            return False, "đường dẫn chứa «%s» — cây đồng bộ đám mây (hàng nghìn tệp nhỏ sinh lại sẽ làm đám mây đồng bộ rồi)" % dau
    nha = Path(home).resolve() if home else Path.home().resolve()
    for ten in ("Documents", "Desktop"):
        d = nha / ten
        if r == d or d in r.parents:
            return False, "nằm trong ~/%s — máy có thể bật iCloud Drive/OneDrive cho thư mục này" % ten
    for g in (REPO, goc):
        if g is not None:
            g = Path(g).resolve()
            if r == g or g in r.parents or r in g.parents:
                return False, "trùng hoặc lồng với cây dữ liệu/repo %s" % g
    return True, ""


def cay_chinh_tu_git() -> Path | None:
    """Gốc cây CHÍNH khi chạy từ worktree: git config ebm.cayChinh (cùng quy ước các công cụ khác)."""
    try:
        r = subprocess.run(["git", "-C", str(REPO), "config", "--get", "ebm.cayChinh"], capture_output=True, text=True,
                           timeout=10, encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    cay = Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None
    return cay if cay is not None and cay.is_dir() else None


def goc_du_lieu(chi_dinh: str | None = None) -> Path:
    """Thư mục chứa `EBM-Dashboards/` (ngoài git): tham số → repo này → cây chính (worktree)."""
    if chi_dinh:
        return Path(chi_dinh).expanduser().resolve()
    if (REPO / "EBM-Dashboards").is_dir():
        return REPO
    return cay_chinh_tu_git() or REPO


def lam_sach_ten_tep(s: str, toi_da: int = 90) -> str:
    """Tên tệp an toàn cho macOS + Windows + liên kết Obsidian (bỏ `\\/:*?"<>|#^[]`, ký tự điều khiển, đuôi chấm/khoảng trắng)."""
    s = unicodedata.normalize("NFC", str(s or ""))
    s = re.sub(r'[\\/:*?"<>|#^\[\]\x00-\x1f]', "", s)
    s = re.sub(r"\s+", " ", s).strip().rstrip(". ")
    if len(s) > toi_da:
        s = s[:toi_da].rstrip(". ")
    if re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", s or ""):
        s = "_" + s
    return s or "khong-ten"


def yaml_gia_tri(v) -> str:
    """Giá trị YAML tối thiểu: chuỗi/danh sách ⇒ JSON (hợp lệ YAML), bool/int giữ nguyên."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return json.dumps(v, ensure_ascii=False)


def khung_yaml(truong: dict) -> str:
    dong = ["---"]
    for k, v in truong.items():
        dong.append("%s: %s" % (k, yaml_gia_tri(v)))
    dong.append("---")
    return "\n".join(dong)


def esc_md(s) -> str:
    """Chống chữ trong dữ liệu làm vỡ liên kết `[[ ]]` hoặc bảng; giữ nguyên nội dung đọc được."""
    s = str(s if s is not None else "").replace("\r\n", "\n").replace("\r", "\n")
    return s.replace("[[", "[\\[").replace("]]", "]\\]")


def o_bang(s) -> str:
    """Ô bảng Markdown: không xuống dòng, không dấu gạch đứng."""
    return esc_md(s).replace("\n", " ").replace("|", "¦").strip()


def thang_tag(s: str) -> str:
    """Tag Obsidian hợp lệ (không khoảng trắng, không `#`, không `/` lồng)."""
    s = re.sub(r"[\\/:*?\"<>|#^\[\]\s]+", "-", unicodedata.normalize("NFC", str(s or "")).strip())
    return s.strip("-").lower() or "khac"


def chuan_pmid(v) -> str:
    s = re.sub(r"(?i)^pmid[:\s]*", "", str(v or "").strip())
    return s if re.fullmatch(r"\d{1,9}", s) else ""


def chuan_doi(v) -> str:
    s = str(v or "").strip()
    s = re.sub(r"(?i)^(https?://(dx\.)?doi\.org/|doi:\s*)", "", s).strip().lower()
    return s if re.fullmatch(r"10\.\d{4,9}/\S+", s) else ""


def doc_ngay(s) -> dt.date | None:
    s = str(s or "").strip()
    for dang in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(s[:10], dang).date()
        except ValueError:
            continue
    return None


def so_thang_giua(a: dt.date, b: dt.date) -> int:
    return max(0, (b.year - a.year) * 12 + (b.month - a.month) - (1 if b.day < a.day else 0))


# ───────────────────────────── nguồn rút bài (đọc, không ghi) ─────────────────────────────
@dataclass
class NguonRut:
    """Kết quả tra rút bài cho một tập định danh. Bất đối xứng: dương tính ⇒ nêu; còn lại KHÔNG bao giờ là «sạch»."""
    duong_tinh: dict = field(default_factory=dict)   # {(loai, gia_tri): 'retracted'|'expression_of_concern'}
    da_kiem: set = field(default_factory=set)        # {(loai, gia_tri)} có dấu vết kiểm còn hạn
    ghi: dict = field(default_factory=dict)          # {(loai, gia_tri): ghi chú về bản ghi dương tính}
    loi: str = ""                                    # ≠ "" ⇒ không đọc được nguồn: mọi thứ là «chưa kiểm»

    def tra(self, pmid: str, doi: str) -> tuple[str, str]:
        """(mã, ghi chú) cho một mục — mã thuộc MA_RUT."""
        khoa = [("pmid", pmid)] if pmid else []
        if doi:
            khoa.append(("doi", doi))
        if self.loi:
            return "chua-kiem-rut-bai", self.loi
        if not khoa:
            return "chua-kiem-rut-bai", "mục không có PMID/DOI (chỉ có URL) nên không kiểm được rút bài"
        tt = [self.duong_tinh[k] for k in khoa if k in self.duong_tinh]
        ghi = " ".join(self.ghi[k] for k in khoa if k in self.ghi)
        if "retracted" in tt:
            return "da-rut", ghi
        if tt:
            return "quan-ngai", ghi
        if any(k in self.da_kiem for k in khoa):
            return "da-kiem-con-han", ""
        return "chua-kiem-rut-bai", LOI_CHUA_KIEM


def nap_nguon_rut(cac_dinh_danh: list[str], goc: Path, dung_rw: bool = True) -> NguonRut:
    """Đọc sổ xác minh nguồn + nền Retraction Watch ngoại tuyến bằng CHÍNH hàm của cổng (một nguồn sự thật)."""
    duong_so = goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json"
    try:
        so = nap_module(REPO / "tools" / "so_xac_minh_nguon.py", "ebm_obs_so")
        so.SO = duong_so
        ids = sorted({x for x in cac_dinh_danh if x})
        ra = NguonRut()
        for bg in so.dinh_danh_da_rut(ids):
            k = (str(bg.get("loai", "")).lower(), str(bg.get("gia_tri", "")).strip().lower())
            ra.duong_tinh[k] = "retracted" if bg.get("tinh_trang") == "retracted" else "expression_of_concern"
            phan = []
            if bg.get("rut_va_thay"):
                phan.append("bản gốc bị rút và ĐÃ ĐƯỢC THAY — trích đúng bản đã thay.")
            if bg.get("sua_loi_bi_rut"):
                phan.append("Thông báo rút là của một BẢN ĐÍNH CHÍNH trùng lặp — xem sổ «rut-bai-da-xem-xet» do bác sĩ ký.")
            if bg.get("kiem_luc"):
                phan.append("Kiểm ngày %s." % bg["kiem_luc"])
            if bg.get("nguon"):
                phan.append("Nguồn xác minh: %s." % bg["nguon"])
            ra.ghi[k] = " ".join(phan)
        pv = so.pham_vi_kiem_rut_bai(ids)
        for dd in pv.get("co", []):
            loai = "pmid" if re.fullmatch(r"\d{1,9}", dd) else "doi"
            ra.da_kiem.add((loai, dd.strip().lower()))
        rw = None
        if dung_rw:
            try:
                rw = so.rut_bai_retraction_watch_ngoai_tuyen([x for x in ids if re.fullmatch(r"\d{1,9}", x)])
            except Exception:   # noqa: BLE001 — thiếu nền = không thêm dương tính, KHÔNG phải «sạch»
                rw = None
        for bg in rw or []:
            ra.duong_tinh[(str(bg.get("loai", "pmid")).lower(), str(bg.get("gia_tri", "")).strip().lower())] = (
                "retracted" if bg.get("tinh_trang") == "retracted" else "expression_of_concern")
        return ra
    except Exception as e:   # noqa: BLE001 — sổ hỏng/vắng module ⇒ mọi mục «chưa kiểm», nói rõ ở trang đầu
        return NguonRut(loi="không đọc được sổ rút bài (%s: %s) — coi như CHƯA KIỂM toàn bộ" % (type(e).__name__, str(e)[:120]))


# ───────────────────────────── đọc dashboard + cổng ─────────────────────────────
@dataclass
class ChuDe:
    slug: str
    tep: str
    sha: str
    data: dict
    cong_ma: int = 0


def slug_chu_de(ten_tep: str) -> str:
    s = re.sub(r"\.html?$", "", ten_tep)
    s = re.sub(r"^WebDashboard_", "", s)
    s = re.sub(r"^EBM_(VanDeCuThe_)?", "", s)
    return lam_sach_ten_tep(s) or "capnhat"


def doc_dashboard(duong: Path) -> tuple[dict | None, str]:
    """Bóc khối `const DATA` bằng chính hàm của bản đọc (một nguồn). Hỏng ⇒ (None, lý do)."""
    try:
        bd = nap_module(REPO / "tools" / "build_ban_doc_chung_cu.py", "ebm_obs_bd")
        d = bd.extract_data(duong.read_text(encoding="utf-8"))
    except SystemExit as e:
        return None, "không đọc được khối DATA: %s" % str(e)[:120]
    except (OSError, UnicodeDecodeError, ValueError, ImportError) as e:
        return None, "không đọc được dashboard: %s" % str(e)[:120]
    return (d, "") if isinstance(d, dict) else (None, "khối DATA không phải đối tượng")


def la_mau_gia(data: dict) -> bool:
    blob = json.dumps(data, ensure_ascii=False).lower()
    return any(m in blob for m in DAU_HIEU_GIA)


def chay_cong(duong_dash: Path, goc: Path, han_giay: int = 180) -> dict:
    """Chạy cổng liêm chính NGOẠI TUYẾN trên một dashboard. {'ma': int|None, 'loi': [...], 'ly_do': str}."""
    vd = goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py"
    if not vd.exists():
        return {"ma": None, "loi": [], "ly_do": "thiếu EBM-Dashboards/tools/verify_dashboard.py"}
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([sys.executable, "-B", str(vd), str(duong_dash)], cwd=str(goc), capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=han_giay, env=env)
    except subprocess.TimeoutExpired:
        return {"ma": None, "loi": [], "ly_do": "cổng quá giờ (%ds)" % han_giay}
    except OSError as e:
        return {"ma": None, "loi": [], "ly_do": "không chạy được cổng: %s" % str(e)[:100]}
    loi = [ln.strip() for ln in (r.stdout or "").splitlines() if "✗" in ln][:3]
    return {"ma": r.returncode, "loi": loi, "ly_do": ""}


def cong_con_han(rec: dict | None, sha: str, sha_cong: str, bay_gio: dt.datetime) -> bool:
    """Kết quả cổng đã cache còn dùng được? (cùng băm dashboard, cùng băm cổng, chưa quá HAN_CONG_NGAY, có mã thật)."""
    if not rec or rec.get("sha") != sha or rec.get("verify_sha") != sha_cong or rec.get("cong_ma") is None:
        return False
    try:
        luc = dt.datetime.fromisoformat(str(rec.get("cong_luc")))
    except ValueError:
        return False
    return (bay_gio - luc).days < HAN_CONG_NGAY


def thu_thap(goc: Path, nguon_cu: dict, bay_gio: dt.datetime, ham_cong=chay_cong) -> tuple[list[ChuDe], list[dict], dict]:
    """Đọc mọi dashboard; trả (các chủ đề ĐƯỢC xuất, danh sách KHÔNG xuất kèm lý do, bản ghi nguồn mới cho manifest)."""
    thu_muc = goc / "EBM-Dashboards"
    cac_tep = sorted(thu_muc.glob("WebDashboard_*.html"))
    vd = thu_muc / "tools" / "verify_dashboard.py"
    sha_cong = sha16(vd.read_bytes()) if vd.exists() else ""
    buoc: list[dict] = []
    for tep in cac_tep:
        try:
            tho = tep.read_bytes()
        except OSError as e:
            buoc.append({"tep": tep, "ten": tep.name, "loi": "không đọc được tệp: %s" % str(e)[:80]})
            continue
        buoc.append({"tep": tep, "ten": tep.name, "sha": sha16(tho)})
    can_cong = []
    for b in buoc:
        if "loi" in b:
            continue
        data, loi = doc_dashboard(b["tep"])
        b["data"], b["loi"] = data, loi
        if data is None:
            continue
        if data.get("meta", {}).get("kind") == "cong-cu" or not data.get("items"):
            b["loi"] = "công cụ hỗ trợ/không có thẻ chứng cứ — không thuộc kho chứng cứ"
        elif la_mau_gia(data):
            b["loi"] = "dashboard giả/mẫu (placeholder) — không đưa vào kho lâm sàng"
        elif cong_con_han(nguon_cu.get(b["ten"]), b["sha"], sha_cong, bay_gio):
            b["cong"] = {"ma": nguon_cu[b["ten"]]["cong_ma"], "loi": nguon_cu[b["ten"]].get("cong_loi", []),
                         "luc": nguon_cu[b["ten"]]["cong_luc"]}
        else:
            can_cong.append(b)
    if can_cong:
        with ThreadPoolExecutor(SO_LUONG_CONG_SONG_SONG) as ex:
            for b, kq in zip(can_cong, ex.map(lambda x: ham_cong(x["tep"], goc), can_cong)):
                b["cong"] = {"ma": kq["ma"], "loi": kq.get("loi", []), "luc": bay_gio.replace(microsecond=0).isoformat(),
                             "ly_do": kq.get("ly_do", "")}
    duoc: list[ChuDe] = []
    khong: list[dict] = []
    nguon_moi: dict = {}
    da_dung: set[str] = set()
    for b in buoc:
        rec = {"sha": b.get("sha", "")}
        cong = b.get("cong")
        if cong is not None:
            rec.update({"cong_ma": cong["ma"], "cong_luc": cong["luc"], "cong_loi": cong.get("loi", []), "verify_sha": sha_cong})
        if b.get("loi"):
            khong.append({"tep": b["ten"], "ly_do": b["loi"]})
            rec["trang_thai"] = "khong-xuat"
        elif cong is None or cong["ma"] is None:
            ly = (cong or {}).get("ly_do") or "cổng chưa đo được"
            khong.append({"tep": b["ten"], "ly_do": "cổng liêm chính CHƯA ĐO ĐƯỢC (%s) — không xuất" % ly})
            rec["trang_thai"] = "khong-xuat"
        elif cong["ma"] != 0:
            khong.append({"tep": b["ten"], "ly_do": "cổng liêm chính FAIL (mã %s): %s" % (cong["ma"], " | ".join(cong.get("loi", [])) or "xem verify_dashboard.py")})
            rec["trang_thai"] = "khong-xuat"
        else:
            slug = slug_chu_de(b["ten"])
            if slug in da_dung:
                slug = lam_sach_ten_tep("%s-%s" % (slug, b["sha"][:6]))
            da_dung.add(slug)
            duoc.append(ChuDe(slug=slug, tep=b["ten"], sha=b["sha"], data=b["data"], cong_ma=0))
            rec["trang_thai"] = "xuat"
            rec["slug"] = slug
        nguon_moi[b["ten"]] = rec
    return duoc, khong, nguon_moi


# ───────────────────────────── dựng ghi chú ─────────────────────────────
def dinh_danh_muc(it: dict) -> tuple[str, str]:
    return chuan_pmid(it.get("pmid")), chuan_doi(it.get("doi"))


def khoa_hub(pmid: str, doi: str) -> tuple[str, str] | None:
    if pmid:
        return ("PMID", pmid)
    if doi:
        return ("DOI", doi)
    return None


def ten_hub(loai: str, gia_tri: str) -> str:
    return lam_sach_ten_tep("%s %s" % (loai, gia_tri.replace("/", "_")), toi_da=110)


def lap_ten_hub(cac_khoa) -> dict:
    """{khoá hub: tên tệp duy nhất}. Hai định danh chỉ khác ký tự bị lọc (`# ^ [ ] |`…) KHÔNG làm sập lượt: thêm hậu tố băm."""
    ra: dict = {}
    da: set = set()
    for k in sorted(cac_khoa):
        ten = ten_hub(*k)
        if ten in da:
            ten = lam_sach_ten_tep("%s-%s" % (ten, sha16("%s|%s" % k)[:6]), toi_da=120)
        da.add(ten)
        ra[k] = ten
    return ra


def tat_ca_dinh_danh(cac_chu_de: list[ChuDe]) -> list[str]:
    ds: set[str] = set()
    for cd in cac_chu_de:
        for it in cd.data.get("items") or []:
            p, d = dinh_danh_muc(it)
            if p:
                ds.add(p)
            if d:
                ds.add(d)
    return sorted(ds)


def _num(x) -> str:
    return str(int(x)) if isinstance(x, float) and x == int(x) else str(x)


def hieu_so(e) -> str:
    if not isinstance(e, dict):
        return ""
    val, ci = e.get("hr"), e.get("ci", "")
    if val is None and not ci:
        return ""
    p = []
    if val is not None:
        p.append("%s = %s" % (e.get("measure") or "Hiệu số", _num(val)))
    if ci:
        p.append("(95%% CI %s)" % ci)
    return " ".join(p)


def dong_ds(xs) -> str:
    return "\n".join("- " + esc_md(x) for x in xs) if xs else "- —"


def chuyen_khoa(meta: dict) -> str:
    return str(meta.get("eyebrow", "")).split("·")[0].strip() or "Chưa phân loại"


def render_chu_de(cd: ChuDe, nguon_rut: NguonRut, ten_map: dict | None = None) -> tuple[str, dict]:
    """Ghi chú một chủ đề (trung thành với dashboard) + thống kê rút bài của nó."""
    meta, summ, etd = cd.data.get("meta", {}) or {}, cd.data.get("summary", {}) or {}, cd.data.get("etd", {}) or {}
    items = cd.data.get("items") or []
    q = str(meta.get("question") or cd.slug)
    dem = {m: 0 for m in MA_RUT}
    duong_tinh: list[tuple[int, str, str, str]] = []
    than: list[str] = []
    for idx, it in enumerate(items, 1):
        pmid, doi = dinh_danh_muc(it)
        ma, ghi = nguon_rut.tra(pmid, doi)
        dem[ma] += 1
        hub = khoa_hub(pmid, doi)
        if ma in ("da-rut", "quan-ngai"):
            duong_tinh.append((idx, str(it.get("title", "")), ma, ghi))
        than.append("### %d. %s" % (idx, esc_md(it.get("title", "(không tiêu đề)"))))
        nguon = ", ".join(x for x in (str(it.get("source", "")), str(it.get("org", "")), str(it.get("dateVersion", "") or "")) if x)
        if nguon:
            than.append("- **Nguồn:** %s" % esc_md(nguon))
        ids = []
        if pmid:
            ids.append("PMID %s" % pmid)
        if doi:
            ids.append("DOI %s" % doi)
        if hub:
            than.append("- **Định danh:** %s — hồ sơ: [[%s]]" % (" · ".join(ids), (ten_map or {}).get(hub) or ten_hub(*hub)))
        elif it.get("url"):
            than.append("- **Nguồn (URL):** %s" % esc_md(it["url"]))
        dp = " · ".join(x for x in (("Thiết kế: %s" % it["design"]) if it.get("design") else "",
                                    ("Dân số: %s" % it["population"]) if it.get("population") else "") if x)
        if dp:
            than.append("- " + esc_md(dp))
        eff = hieu_so(it.get("effect"))
        if eff:
            than.append("- **Hiệu số:** %s" % esc_md(eff))
        if it.get("effectText"):
            than.append("- **Hiệu số (mô tả):** %s" % esc_md(it["effectText"]))
        g_ = GRADE.get(it.get("gradeLevel", ""), it.get("gradeLevel", ""))
        d_ = DEC.get(it.get("decision", ""), it.get("decision", ""))
        gd = " · ".join(x for x in (("GRADE: %s" % g_) if g_ else "", ("Quyết định: %s" % d_) if d_ else "") if x)
        if gd:
            than.append("- " + esc_md(gd))
        if it.get("gradeSource"):
            than.append("- **Cơ sở phân hạng:** %s" % esc_md(it["gradeSource"]))
        if it.get("normativeBasis"):
            than.append("- **Cơ sở quy phạm:** %s" % esc_md(it["normativeBasis"]))
        if it.get("action"):
            than.append("- **Hành động:** %s" % esc_md(it["action"]))
        if it.get("safety"):
            than.append("- ⚠️ **An toàn:** %s" % esc_md(it["safety"]))
        if it.get("monitoring"):
            than.append("- **Theo dõi:** %s" % esc_md(it["monitoring"]))
        if it.get("vn"):
            than.append("- **Bối cảnh VN:** %s" % esc_md(it["vn"]))
        if it.get("flag"):
            than.append("- ⚠️ **Lưu ý:** %s" % esc_md(it["flag"]))
        rob = it.get("rob")
        if isinstance(rob, dict) and rob:
            than.append("- **RoB 2:** %s" % esc_md("; ".join("%s=%s" % (k, v) for k, v in rob.items())))
        elif isinstance(rob, str) and rob:
            than.append("- **RoB:** %s" % esc_md(rob))
        than.append("- **Rút bài:** %s%s" % (NHAN_RUT[ma], (" — " + ghi) if ghi else ""))
        for r in it.get("references") or []:
            than.append("- *Tài liệu:* %s" % esc_md(r))
        than.append("")
    cs = chuyen_khoa(meta)
    fm = khung_yaml({
        "ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "chu-de", "title": q, "aliases": [q],
        "chuyen_khoa": cs, "cap_nhat": str(meta.get("updated", "")), "nguon_dashboard": cd.tep, "dashboard_sha": cd.sha,
        "cong_lien_chinh": "PASS-ngoai-tuyen", "so_muc": len(items),
        "so_muc_apply": sum(1 for it in items if it.get("decision") == "apply"),
        "rut_bai_dau_hieu": dem["da-rut"] + dem["quan-ngai"], "chua_kiem_rut_bai": dem["chua-kiem-rut-bai"],
        "can_bac_si_kiem_chung": True,
        "tags": ["ebm/chu-de", "ebm/khoa/" + thang_tag(cs)] + (["ebm/da-rut"] if duong_tinh else []),
    })
    L = [fm, "", "> [!warning] %s" % CUNG_CO_KIEM_CHUNG,
         "> Bản sao ĐỌC, sinh tự động từ dashboard `%s` đã qua cổng liêm chính (ngoại tuyến). Không thay dashboard gốc; "
         "chỉ ĐỀ XUẤT — bác sĩ duyệt mới áp dụng. Sửa nội dung phải sửa ở dashboard rồi sinh lại." % cd.tep, ""]
    if duong_tinh:
        L.append("> [!danger] CÓ NGUỒN ĐÃ RÚT / CÓ QUAN NGẠI — đọc trước khi dùng chủ đề này")
        for idx, tieu_de, ma, ghi in duong_tinh:
            L.append("> - Mục %d (%s): %s%s" % (idx, NHAN_RUT[ma], esc_md(tieu_de)[:160], (" — " + esc_md(ghi)) if ghi else ""))
        L.append("")
    L.append("# %s" % esc_md(q))
    if meta.get("eyebrow"):
        L.append("*%s*" % esc_md(meta["eyebrow"]))
    pico = meta.get("pico")
    if isinstance(pico, dict):
        pl = " · ".join("%s: %s" % (k, pico[k]) for k in ("P", "I", "C", "O") if pico.get(k))
        if pl:
            L.append("")
            L.append("**Câu hỏi PICO** — %s" % esc_md(pl))
    L.append("")
    for khoa, tieu in (("conclusion", "Kết luận thực hành"), ("doNow", "Nên làm ngay"), ("dontDo", "Không nên"),
                       ("redFlags", "Cờ đỏ / chuyển tuyến")):
        v = summ.get(khoa)
        if v:
            L.append("## " + tieu)
            L.append(esc_md(v) if isinstance(v, str) else dong_ds(v))
            L.append("")
    L.append("## Bằng chứng chi tiết")
    L.append("")
    L.extend(than)
    if etd:
        L.append("## Evidence-to-Decision (GRADE EtD)")
        for k, lab in (("problem", "Vấn đề"), ("desirable", "Lợi ích mong muốn"), ("undesirable", "Tác hại/bất lợi"),
                       ("certainty", "Độ chắc chắn chứng cứ"), ("values", "Giá trị & ưu tiên BN"),
                       ("balance", "Cân bằng lợi ích–tác hại"), ("resources", "Nguồn lực/chi phí"), ("equity", "Công bằng"),
                       ("acceptability", "Chấp nhận được"), ("feasibility", "Khả thi")):
            if etd.get(k):
                L.append("- **%s:** %s" % (lab, esc_md(etd[k])))
        if etd.get("recommendation"):
            stg = STRENGTH.get(etd.get("strength", ""), etd.get("strength", ""))
            L.append("- **Khuyến cáo:** %s%s" % (esc_md(etd["recommendation"]), (" (Độ mạnh: %s)" % stg) if stg else ""))
        L.append("")
    L.extend(["---", "*Bản sao đọc một chiều của kho chứng cứ EBM. %s. Không PII. Quay lại: [[%s]]*" % (CUNG_CO_KIEM_CHUNG, TEN_TRANG_DAU[:-3])])
    return "\n".join(L).rstrip() + "\n", dem


@dataclass
class HoSoHub:
    loai: str
    gia_tri: str
    pmid: str = ""
    doi: str = ""
    dong: list = field(default_factory=list)       # mỗi dòng: {slug, title, source, year, grade, dec, grade_source}
    rut: str = ""
    ghi_rut: str = ""


def gom_hub(cac_chu_de: list[ChuDe], nguon_rut: NguonRut) -> dict[tuple[str, str], HoSoHub]:
    """Gom mọi mục theo định danh (PMID, hoặc DOI khi không có PMID). Mã rút bài lấy loại NẶNG nhất trong các bản."""
    hub: dict[tuple[str, str], HoSoHub] = {}
    thu_tu = {m: i for i, m in enumerate(MA_RUT)}
    for cd in cac_chu_de:
        for it in cd.data.get("items") or []:
            pmid, doi = dinh_danh_muc(it)
            k = khoa_hub(pmid, doi)
            if k is None:
                continue
            h = hub.setdefault(k, HoSoHub(loai=k[0], gia_tri=k[1]))
            h.pmid, h.doi = h.pmid or pmid, h.doi or doi
            h.dong.append({"slug": cd.slug, "title": str(it.get("title", "")), "source": str(it.get("source", "")),
                           "year": str(it.get("dateVersion", "") or ""), "grade": str(it.get("gradeLevel", "")),
                           "dec": str(it.get("decision", "")), "grade_source": str(it.get("gradeSource", ""))})
            ma, ghi = nguon_rut.tra(pmid, doi)
            if not h.rut or thu_tu[ma] < thu_tu[h.rut]:
                h.rut, h.ghi_rut = ma, ghi
    for h in hub.values():
        h.dong.sort(key=lambda r: (r["slug"], r["title"]))
    return hub


def danh_gia_lech(h: HoSoHub) -> dict:
    """Lệch giữa các bản: chỉ ĐẶT CẠNH. `na` không phải «yếu»: `na` lẫn hạng thật là «khác cơ sở phân hạng», không phải lệch."""
    if len(h.dong) < 2:
        return {"lech_decision": False, "lech_hang": False, "khac_co_so": False}
    decs = {r["dec"] for r in h.dong}
    thuc = {r["grade"] for r in h.dong} - {"na", ""}
    return {"lech_decision": len(decs) > 1, "lech_hang": len(thuc) > 1,
            "khac_co_so": ("na" in {r["grade"] for r in h.dong}) and bool(thuc)}


def render_hub(h: HoSoHub, ten_map: dict | None = None) -> str:
    lech = danh_gia_lech(h)
    ten = (ten_map or {}).get((h.loai, h.gia_tri)) or ten_hub(h.loai, h.gia_tri)
    co_lech = lech["lech_decision"] or lech["lech_hang"]
    tags = ["ebm/bang-chung"] + (["ebm/lech"] if co_lech else []) + (["ebm/da-rut"] if h.rut in ("da-rut", "quan-ngai") else [])
    fm = khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "bang-chung",
                     "pmid": h.pmid, "doi": h.doi, "so_ban": len(h.dong), "so_chu_de": len({r["slug"] for r in h.dong}),
                     "lech_decision": lech["lech_decision"], "lech_hang": lech["lech_hang"],
                     "khac_co_so_phan_hang": lech["khac_co_so"], "rut_bai": h.rut, "can_bac_si_kiem_chung": True, "tags": tags})
    L = [fm, "", "# %s" % ten, "**%s**" % esc_md(h.dong[0]["title"] or "(không tiêu đề)")]
    lk = []
    if h.pmid:
        lk.append("[PubMed](https://pubmed.ncbi.nlm.nih.gov/%s/)" % h.pmid)
    if h.doi:
        lk.append("[DOI](https://doi.org/%s)" % h.doi)
    if lk:
        L.append(" · ".join(lk))
    L.append("")
    if h.rut in ("da-rut", "quan-ngai"):
        L.extend(["> [!danger] %s" % NHAN_RUT[h.rut],
                  "> Sổ xác minh nguồn/nền Retraction Watch ghi nhận định danh này. Không dùng làm căn cứ; xem chi tiết bằng "
                  "`python3 tools/so_xac_minh_nguon.py --bao-cao`." + ((" " + esc_md(h.ghi_rut)) if h.ghi_rut else ""), ""])
    else:
        L.append("**Rút bài:** %s%s" % (NHAN_RUT[h.rut], (" — " + h.ghi_rut) if h.ghi_rut else ""))
        L.append("")
    if co_lech:
        pham_vi = "giữa các chủ đề" if len({r["slug"] for r in h.dong}) >= 2 else "giữa các mục trong cùng một chủ đề"
        khac = " và ".join(x for x, on in (("**quyết định**", lech["lech_decision"]), ("**mức chứng cứ**", lech["lech_hang"])) if on)
        L.extend(["> [!warning] Khác nhau giữa các bản",
                  "> Cùng một nguồn nhưng %s khác nhau %s. Có thể do bối cảnh/PICO khác — hệ chỉ ĐẶT CẠNH, không đoán bên nào "
                  "đúng, không đổi `decision`/`gradeLevel`. Bác sĩ so từng mục." % (khac, pham_vi), ""])
    elif lech["khac_co_so"]:
        L.extend(["> [!info] Khác cơ sở phân hạng",
                  "> Một số chủ đề ghi «Không phân hạng» (nguồn quy phạm không dùng GRADE), số khác ghi hạng GRADE. "
                  "`na` không có nghĩa là chứng cứ yếu.", ""])
    L.append("## Được trích trong %d chủ đề" % len({r["slug"] for r in h.dong}))
    L.append("")
    L.append("| Chủ đề | Mức chứng cứ | Quyết định | Cơ sở phân hạng | Tên mục trong chủ đề |")
    L.append("|---|---|---|---|---|")
    for r in h.dong:
        L.append("| [[%s]] | %s | %s | %s | %s |" % (r["slug"], o_bang(GRADE.get(r["grade"], r["grade"])), o_bang(DEC.get(r["dec"], r["dec"])),
                                                     o_bang(r["grade_source"])[:140], o_bang(r["title"])[:140]))
    L.extend(["", "*Ghi chú riêng của bạn: tạo trong `%s/` và đặt liên kết `[[%s]]` — ghi chú sẽ hiện ở «Liên kết ngược». Hệ không bao giờ ghi vào thư mục đó. %s.*" % (THU_MUC_CUA_TOI, ten, CUNG_CO_KIEM_CHUNG)])
    return "\n".join(L).rstrip() + "\n"


def bang_md(tieu_de: list[str], hang: list[list[str]]) -> list[str]:
    ra = ["| " + " | ".join(tieu_de) + " |", "|" + "|".join("---" for _ in tieu_de) + "|"]
    ra.extend("| " + " | ".join(h) + " |" for h in hang)
    return ra


def _chan_chi_muc(ten: str, loai: str, mo_ta: str) -> list[str]:
    return [khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": loai, "tags": ["ebm/chi-muc"]}), "",
            "# %s" % ten, mo_ta, ""]


def _cuoi() -> list[str]:
    return ["", "---", "*%s. Quay lại: [[%s]]*" % (CUNG_CO_KIEM_CHUNG, TEN_TRANG_DAU[:-3])]


def dung_chi_muc(cac_chu_de: list[ChuDe], khong: list[dict], hub: dict, dem_rut: dict, nguon_rut: NguonRut,
                 hom_nay: dt.date, ten_map: dict | None = None) -> dict[str, str]:
    """Các trang chỉ mục + trang đầu. Mọi thứ tất định theo dữ liệu (không in giờ chạy) để chạy lại không đổi tệp."""
    ra: dict[str, str] = {}
    ten_map = ten_map or {}

    def tn(h) -> str:
        return ten_map.get((h.loai, h.gia_tri)) or ten_hub(h.loai, h.gia_tri)

    lech = [(h, danh_gia_lech(h)) for h in hub.values()]
    lech = [(h, d) for h, d in lech if d["lech_decision"] or d["lech_hang"]]
    lech.sort(key=lambda hd: (len({r["slug"] for r in hd[0].dong}) < 2, not ({"apply", "notyet"} <= {r["dec"] for r in hd[0].dong}),
                              hd[0].loai, hd[0].gia_tri))
    L = _chan_chi_muc("Lệch giữa các chủ đề", "chi-muc-lech",
                      "Các nguồn mà **quyết định** hoặc **mức chứng cứ** (không kể «Không phân hạng») khác nhau giữa các chủ đề. "
                      "Hệ chỉ ĐẶT CẠNH, không đoán bên nào đúng, không đổi `decision`/`gradeLevel` — đây là danh sách để bác sĩ so. "
                      "Lệch GIỮA các chủ đề đứng trước (lệch trong cùng một chủ đề — hai mục cùng nguồn — ở dưới); trong mỗi nhóm, "
                      "cặp «Áp dụng ngay» ↔ «Chưa đủ thay đổi» đứng trước.")
    L.extend(bang_md(["Nguồn", "Số bản", "Số chủ đề", "Quyết định gặp", "Mức chứng cứ gặp"], [
        ["[[%s]]" % tn(h), str(len(h.dong)), str(len({r["slug"] for r in h.dong})),
         o_bang(", ".join(sorted({DEC.get(r["dec"], r["dec"]) for r in h.dong}))),
         o_bang(", ".join(sorted({GRADE.get(r["grade"], r["grade"]) for r in h.dong})))] for h, _ in lech]) if lech else ["Không có nguồn nào lệch."])
    L.extend(_cuoi())
    ra["%s/Lệch giữa các chủ đề.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    L = _chan_chi_muc("Cần kiểm rút bài", "chi-muc-rut-bai",
                      "**Dương tính trước**: mục đã bị rút/có quan ngại. Phần còn lại: số mục CHƯA KIỂM rút bài theo chủ đề — "
                      "«chưa kiểm» không có nghĩa là bài còn nguyên vẹn.")
    if nguon_rut.loi:
        L.extend(["> [!danger] Không đọc được nguồn rút bài", "> " + nguon_rut.loi, ""])
    duong = [h for h in hub.values() if h.rut in ("da-rut", "quan-ngai")]
    L.append("## Đã rút / có quan ngại (%d)" % len(duong))
    if duong:
        for h in sorted(duong, key=lambda x: (x.loai, x.gia_tri)):
            L.append("- [[%s]] — %s — trong: %s" % (tn(h), NHAN_RUT[h.rut], ", ".join("[[%s]]" % s for s in sorted({r["slug"] for r in h.dong}))))
    else:
        L.append("- Không có định danh nào được sổ/nền ghi nhận là đã rút (KHÔNG có nghĩa các mục còn lại đã kiểm).")
    L.extend(["", "## Số mục chưa kiểm rút bài theo chủ đề", ""])
    L.extend(bang_md(["Chủ đề", "Chưa kiểm", "Tổng mục"], [
        ["[[%s]]" % cd.slug, str(dem_rut[cd.slug]["chua-kiem-rut-bai"]), str(len(cd.data.get("items") or []))]
        for cd in sorted(cac_chu_de, key=lambda c: (-dem_rut[c.slug]["chua-kiem-rut-bai"], c.slug))]))
    L.extend(_cuoi())
    ra["%s/Cần kiểm rút bài.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    dong_tuoi = []
    for cd in cac_chu_de:
        d = doc_ngay((cd.data.get("meta") or {}).get("updated"))
        dong_tuoi.append((d, cd))
    dong_tuoi.sort(key=lambda x: (x[0] is None, x[0] or dt.date.max, x[1].slug))
    L = _chan_chi_muc("Độ tươi", "chi-muc-do-tuoi",
                      "Chủ đề theo ngày cập nhật, CŨ NHẤT trước. 🟡 = quá 12 tháng (nên chạy lại cập nhật chứng cứ cho chủ đề). "
                      "Tuổi tính theo `meta.updated` của dashboard, không phải ngày xuất bản của từng nguồn.")
    L.extend(bang_md(["Chủ đề", "Cập nhật", "Tuổi (tháng)", ""], [
        ["[[%s]]" % cd.slug, str((cd.data.get("meta") or {}).get("updated", "")) or "không rõ",
         str(so_thang_giua(d, hom_nay)) if d else "không rõ",
         "🟡" if (d and so_thang_giua(d, hom_nay) >= 12) else ("⚪" if d is None else "")] for d, cd in dong_tuoi]))
    L.extend(_cuoi())
    ra["%s/Độ tươi.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    L = _chan_chi_muc("Không xuất", "chi-muc-khong-xuat",
                      "Dashboard KHÔNG được đưa vào vault và lý do — để không có chủ đề nào biến mất âm thầm. "
                      "Sửa tại nguồn (dashboard) rồi sinh lại; không sửa ở vault.")
    L.extend(bang_md(["Dashboard", "Lý do"], [["`%s`" % k["tep"], o_bang(k["ly_do"])[:300]] for k in sorted(khong, key=lambda x: x["tep"])])
             if khong else ["Không có — mọi dashboard đều đã xuất."])
    L.extend(_cuoi())
    ra["%s/Không xuất.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    nhom: dict[str, list[ChuDe]] = {}
    for cd in cac_chu_de:
        nhom.setdefault(chuyen_khoa(cd.data.get("meta") or {}), []).append(cd)
    n_muc = sum(len(cd.data.get("items") or []) for cd in cac_chu_de)
    n_chung = sum(1 for h in hub.values() if len({r["slug"] for r in h.dong}) >= 2)
    moi_nhat = max((d for d, _ in dong_tuoi if d), default=None)
    L = [khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "trang-dau", "tags": ["ebm/trang-dau"]}), "",
         "# Kho chứng cứ EBM — bản sao đọc", "",
         "> [!warning] %s" % CUNG_CO_KIEM_CHUNG,
         "> Vault này do hệ **sinh tự động, một chiều** từ các dashboard đã qua cổng liêm chính. Không sửa ở đây: nội dung nằm ở dashboard "
         "gốc, sinh lại bằng `python3 tools/xuat_obsidian.py --ap-dung`. Chỉ ĐỀ XUẤT; bác sĩ duyệt mới áp dụng cho bệnh nhân. "
         "Ghi chú riêng của bạn đặt trong `%s/`." % THU_MUC_CUA_TOI, ""]
    if nguon_rut.loi:
        L.extend(["> [!danger] Không đọc được nguồn rút bài", "> " + nguon_rut.loi, ""])
    L.append("## Số liệu")
    L.extend(bang_md(["Mục", "Giá trị"], [["Chủ đề đã xuất", str(len(cac_chu_de))], ["Dashboard không xuất", str(len(khong))],
                                         ["Mục chứng cứ", str(n_muc)], ["Hồ sơ nguồn (PMID/DOI)", str(len(hub))],
                                         ["Nguồn được trích ở ≥ 2 chủ đề", str(n_chung)], ["Nguồn khác nhau giữa các bản", str(len(lech))],
                                         ["Nguồn đã rút/có quan ngại", str(len(duong))],
                                         ["Dữ liệu mới nhất đến ngày", moi_nhat.isoformat() if moi_nhat else "không rõ"]]))
    L.extend(["", "## Bắt đầu từ đâu", "",
              "- [[Lệch giữa các chủ đề]] — cùng một nguồn, quyết định/mức chứng cứ khác nhau: bác sĩ so.",
              "- [[Cần kiểm rút bài]] — đã rút trước, số mục chưa kiểm theo chủ đề.",
              "- [[Độ tươi]] — chủ đề cũ nhất cần cập nhật.",
              "- [[Không xuất]] — dashboard bị loại và lý do.",
              "- Đồ thị (Graph view): màu đỏ = nguồn khác nhau giữa các bản; xám đậm = nguồn đã rút.", "",
              "## Chủ đề theo chuyên khoa", ""])
    for ck in sorted(nhom):
        L.append("### %s (%d)" % (esc_md(ck), len(nhom[ck])))
        for cd in sorted(nhom[ck], key=lambda c: c.slug):
            L.append("- [[%s]] — %s" % (cd.slug, esc_md(str((cd.data.get("meta") or {}).get("question", ""))[:110])))
        L.append("")
    L.extend(["---", "*%s. Không PII.*" % CUNG_CO_KIEM_CHUNG])
    ra[TEN_TRANG_DAU] = "\n".join(L).rstrip() + "\n"
    return ra


def dung_ban_sao(cac_chu_de: list[ChuDe], khong: list[dict], nguon_rut: NguonRut, hom_nay: dt.date) -> dict[str, str]:
    """TOÀN BỘ nội dung vault: {đường dẫn tương đối: văn bản}. Hàm thuần — cùng đầu vào cho cùng đầu ra."""
    ra: dict[str, str] = {}
    hub = gom_hub(cac_chu_de, nguon_rut)
    ten_map = lap_ten_hub(hub.keys())
    dem_rut: dict[str, dict] = {}
    for cd in cac_chu_de:
        van, dem = render_chu_de(cd, nguon_rut, ten_map)
        ra["%s/%s.md" % (THU_MUC_CHU_DE, cd.slug)] = van
        dem_rut[cd.slug] = dem
    for k, h in sorted(hub.items()):
        ra["%s/%s.md" % (THU_MUC_BANG_CHUNG, ten_map[k])] = render_hub(h, ten_map)
    ra.update(dung_chi_muc(cac_chu_de, khong, hub, dem_rut, nguon_rut, hom_nay, ten_map))
    return ra


# ───────────────────────────── ghi vault an toàn ─────────────────────────────
def doc_manifest(vault: Path) -> dict:
    try:
        m = json.loads((vault / TEN_MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return m if isinstance(m, dict) else {}


def ghi_nguyen_tu(duong: Path, noi_dung: str) -> None:
    duong.parent.mkdir(parents=True, exist_ok=True)
    tam = duong.with_name("." + duong.name + ".tmp")
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        f.write(noi_dung)
    os.replace(tam, duong)


def _trong_vault(vault: Path, rel: str) -> Path:
    """Đường dẫn tuyệt đối của `rel`, ném lỗi nếu thoát khỏi vault (chống `..` / tuyệt đối trong tên)."""
    d = (vault / rel).resolve()
    goc = vault.resolve()
    if goc not in d.parents:
        raise ValueError("đường dẫn thoát khỏi vault: " + rel)
    return d


def sao_luu_sua_tay(vault: Path, rel: str, dau_thoi_gian: str) -> None:
    nguon = _trong_vault(vault, rel)
    dich = vault / THU_MUC_BAN_SUA_TAY / ("%s.%s.bak" % (rel.replace("/", "__"), dau_thoi_gian))
    dich.parent.mkdir(parents=True, exist_ok=True)
    dich.write_bytes(nguon.read_bytes())


def ghi_ban_sao(vault: Path, ban_moi: dict[str, str], manifest_cu: dict, ap_dung: bool, cho_phep_giam: bool,
                dau_thoi_gian: str) -> dict:
    """Ghi/cập nhật/xoá theo manifest. Trả thống kê. KHÔNG bao giờ đụng tệp không thuộc manifest."""
    tep_cu: dict = dict(manifest_cu.get("tep") or {})
    kq = {"moi": 0, "doi": 0, "giu": 0, "sua_tay_da_luu": 0, "tep_la_bo_qua": [], "xoa": 0, "xoa_bi_chan": 0, "loi": []}
    tep_moi: dict = {}
    for rel, van in sorted(ban_moi.items()):
        d = _trong_vault(vault, rel)
        h = sha16(van)
        if d.exists():
            try:
                tren_dia = sha16(d.read_bytes())
            except OSError as e:
                kq["loi"].append("%s: %s" % (rel, e))
                continue
            if tren_dia == h:
                kq["giu"] += 1
                tep_moi[rel] = h
                continue
            if rel not in tep_cu:
                kq["tep_la_bo_qua"].append(rel)          # tệp lạ trùng tên: KHÔNG đụng
                continue
            if tren_dia != tep_cu[rel]:
                kq["sua_tay_da_luu"] += 1                # bác sĩ đã sửa tay: lưu bản sửa trước khi ghi đè
                if ap_dung:
                    sao_luu_sua_tay(vault, rel, dau_thoi_gian)
            kq["doi"] += 1
        else:
            kq["moi"] += 1
        tep_moi[rel] = h
        if ap_dung:
            try:
                ghi_nguyen_tu(d, van)
            except OSError as e:
                kq["loi"].append("%s: %s" % (rel, e))
                tep_moi.pop(rel, None)
    mo_coi = [rel for rel in tep_cu if rel not in ban_moi]
    chu_de_cu = [r for r in tep_cu if r.startswith(THU_MUC_CHU_DE + "/")]
    chu_de_moi = [r for r in ban_moi if r.startswith(THU_MUC_CHU_DE + "/")]
    giam_manh = bool(chu_de_cu) and len(chu_de_moi) < NGUONG_GIAM * len(chu_de_cu)
    for rel in sorted(mo_coi):
        if giam_manh and not cho_phep_giam:
            kq["xoa_bi_chan"] += 1
            tep_moi[rel] = tep_cu[rel]                   # giữ nguyên trong manifest, chưa xoá
            continue
        d = _trong_vault(vault, rel)
        if not d.exists():
            continue
        try:
            sua = sha16(d.read_bytes()) != tep_cu[rel]
            if ap_dung:
                if sua:
                    sao_luu_sua_tay(vault, rel, dau_thoi_gian)
                    kq["sua_tay_da_luu"] += 1
                d.unlink()
            kq["xoa"] += 1
        except OSError as e:
            kq["loi"].append("%s: %s" % (rel, e))
            tep_moi[rel] = tep_cu[rel]
    kq["tep_moi"] = tep_moi
    kq["giam_manh_bi_chan"] = giam_manh and not cho_phep_giam
    return kq


CAU_HINH_DO_THI = {
    "collapse-filter": True, "search": "", "showTags": False, "showAttachments": False, "hideUnresolved": False,
    "showOrphans": True, "collapse-color-groups": False,
    "colorGroups": [
        {"query": "tag:#ebm/da-rut", "color": {"a": 1, "rgb": 4210752}},
        {"query": "tag:#ebm/lech", "color": {"a": 1, "rgb": 14042437}},
        {"query": "tag:#ebm/chu-de", "color": {"a": 1, "rgb": 4886745}},
        {"query": "tag:#ebm/bang-chung", "color": {"a": 1, "rgb": 4170858}},
    ],
    "collapse-display": True, "showArrow": False, "textFadeMultiplier": 0, "nodeSizeMultiplier": 1,
    "lineSizeMultiplier": 1, "collapse-forces": True, "centerStrength": 0.52, "repelStrength": 10, "linkStrength": 1,
    "linkDistance": 250, "scale": 1, "close": False,
}

DOC_TOI = ("# Ghi chú của tôi\n\nThư mục này của BẠN. Hệ sinh bản sao chứng cứ KHÔNG BAO GIỜ ghi, sửa hay xoá gì ở đây.\n\n"
           "- Viết ghi chú riêng và đặt liên kết tới hồ sơ nguồn, ví dụ `[[PMID 40500141]]` — ghi chú của bạn sẽ hiện ở «Liên kết ngược» "
           "của hồ sơ đó.\n- Nội dung bạn viết ở đây KHÔNG phải chứng cứ đã qua cổng và không đi ngược vào hệ.\n"
           "- Sửa tay các ghi chú sinh tự động sẽ bị ghi đè ở lần sinh sau (bản sửa của bạn được lưu `.bak` trong `_ban-sua-tay/`).\n")


def khoi_tao(vault: Path) -> list[str]:
    """Tạo vault nếu chưa có: thư mục + `Ghi chú của tôi/Đọc tôi.md` + cấu hình đồ thị. KHÔNG ghi đè tệp đã có."""
    da_tao: list[str] = []
    vault.mkdir(parents=True, exist_ok=True)
    dich = vault / THU_MUC_CUA_TOI / "Đọc tôi.md"
    if not dich.exists():
        ghi_nguyen_tu(dich, DOC_TOI)
        da_tao.append("%s/Đọc tôi.md" % THU_MUC_CUA_TOI)
    dt_ = vault / ".obsidian" / "graph.json"
    if not dt_.exists():
        ghi_nguyen_tu(dt_, json.dumps(CAU_HINH_DO_THI, ensure_ascii=False, indent=2) + "\n")
        da_tao.append(".obsidian/graph.json")
    return da_tao


# ───────────────────────────── khoá nền + kiểm cũ ─────────────────────────────
def khoa_dang_chay(tep: Path | None = None, bay_gio: float | None = None) -> bool:
    tep = tep or TEP_KHOA
    try:
        return (bay_gio if bay_gio is not None else time.time()) - tep.stat().st_mtime < HAN_KHOA_GIAY
    except OSError:
        return False


def lay_khoa(tep: Path | None = None) -> bool:
    """Khoá nguyên tử, NGOÀI cây OneDrive (cùng chỗ các khoá nền khác). False nếu lượt khác đang giữ còn hiệu lực."""
    tep = tep or TEP_KHOA
    tep.parent.mkdir(parents=True, exist_ok=True)
    if tep.exists() and not khoa_dang_chay(tep):
        try:
            tep.unlink()
        except OSError:
            pass
    try:
        fd = os.open(str(tep), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(str(os.getpid()))
    return True


def nha_khoa(tep: Path | None = None) -> None:
    try:
        (tep or TEP_KHOA).unlink()
    except OSError:
        pass


def phong_nen(vault: Path, goc: Path, spawner=None, tep_khoa: Path | None = None) -> bool:
    """Phóng `--ap-dung` ở NỀN (tách khỏi hook, hook chỉ có 60 giây). Trả True nếu đã phóng."""
    tep_khoa = tep_khoa or TEP_KHOA
    if khoa_dang_chay(tep_khoa):
        return False
    try:
        tep_khoa.parent.mkdir(parents=True, exist_ok=True)
        tep_khoa.write_text(str(os.getpid()), encoding="utf-8")
    except OSError:
        return False
    lenh = [sys.executable, str(Path(__file__).resolve()), "--ap-dung", "--im", "--trong-nen", "--vault", str(vault), "--goc-du-lieu", str(goc)]
    if spawner is not None:
        spawner(lenh)
        return True
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(REPO)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000   # DETACHED | NO_WINDOW | BELOW_NORMAL_PRIORITY
    else:
        kw["start_new_session"] = True
        kw["preexec_fn"] = lambda: os.nice(10)                         # lượt nền nhường CPU cho việc của bác sĩ
    try:
        subprocess.Popen(lenh, **kw)
    except OSError:
        nha_khoa(tep_khoa)
        return False
    return True


def da_cu(vault: Path, goc: Path, bay_gio: dt.datetime) -> tuple[bool, str]:
    """So băm dashboard + cổng + sổ rút bài + khuôn với manifest. Trả (cũ?, lý do). Nhanh (không chạy cổng)."""
    mf = doc_manifest(vault)
    if not mf:
        return True, "chưa có manifest (chưa sinh lần nào)"
    if mf.get("phien_ban_khuon") != PHIEN_BAN_KHUON:
        return True, "khuôn ghi chú đã đổi"
    thu_muc = goc / "EBM-Dashboards"
    cac = {p.name: p for p in thu_muc.glob("WebDashboard_*.html")}
    nguon = mf.get("nguon") or {}
    if set(cac) != set(nguon):
        return True, "danh sách dashboard đổi (thêm/bớt)"
    vd = thu_muc / "tools" / "verify_dashboard.py"
    sha_cong = sha16(vd.read_bytes()) if vd.exists() else ""
    for ten, p in cac.items():
        try:
            if sha16(p.read_bytes()) != nguon[ten].get("sha"):
                return True, "dashboard %s đã đổi" % ten
        except OSError:
            return True, "không đọc được %s" % ten
        if nguon[ten].get("verify_sha") not in (None, sha_cong) and sha_cong:
            return True, "cổng liêm chính đã đổi"
    so = thu_muc / ".so-xac-minh-nguon.json"
    try:
        sha_so = sha16(so.read_bytes())
    except OSError:
        sha_so = ""
    if sha_so != mf.get("so_rut_sha", ""):
        return True, "sổ xác minh nguồn (rút bài) đã đổi"
    for ten, rec in nguon.items():
        try:
            luc = dt.datetime.fromisoformat(str(rec.get("cong_luc")))
        except ValueError:
            continue
        if (bay_gio - luc).days >= HAN_CONG_NGAY:
            return True, "kết quả cổng đã quá %d ngày" % HAN_CONG_NGAY
    return False, ""


# ───────────────────────────── điều phối ─────────────────────────────
def chay(a, bay_gio: dt.datetime | None = None, ham_cong=chay_cong) -> int:
    """Điều phối. Lượt nền (`--trong-nen`) do cha tạo khoá — nhả ở MỌI đường thoát, kể cả thoát sớm."""
    if getattr(a, "trong_nen", False):
        try:
            return _chay_chinh(a, bay_gio, ham_cong)
        finally:
            nha_khoa()
    return _chay_chinh(a, bay_gio, ham_cong)


def _chay_chinh(a, bay_gio: dt.datetime | None = None, ham_cong=chay_cong) -> int:
    bay_gio = bay_gio or dt.datetime.now()
    hom_nay = dt.date.fromisoformat(a.hom_nay) if a.hom_nay else bay_gio.date()
    vault = Path(a.vault).expanduser() if a.vault else Path(os.environ.get("EBM_OBSIDIAN_VAULT") or (Path.home() / "Obsidian-EBM"))
    goc = goc_du_lieu(a.goc_du_lieu)

    def noi(s: str) -> None:
        if not a.im:
            print(s)

    ok, ly_do = vault_hop_le(vault, goc)
    if not ok:
        if a.kiem:
            noi("⚪ Obsidian: vault %s không hợp lệ (%s) — bỏ qua" % (vault, ly_do))
            return 0
        print("✗ Vault không hợp lệ: %s\n  Chọn thư mục NGOÀI cây đồng bộ (mặc định ~/Obsidian-EBM): --vault <đường dẫn>" % ly_do, file=sys.stderr)
        return 2

    if a.khoi_tao:
        da_tao = khoi_tao(vault)
        noi("✓ Vault: %s" % vault)
        for t in da_tao:
            noi("  + %s" % t)
        noi("→ Mở Obsidian → «Mở thư mục làm vault» (Open folder as vault) → chọn %s (một lần). Rồi chạy: python3 tools/xuat_obsidian.py --ap-dung" % vault)
        return 0

    if a.kiem or a.phong_nen:
        if not vault.is_dir():
            noi("⚪ Obsidian: chưa bật (không có %s; tạo bằng --khoi-tao) — bỏ qua" % vault)
            return 0
        if not (goc / "EBM-Dashboards").is_dir():
            noi("⚪ Obsidian: máy này không có EBM-Dashboards — không có gì để sao")
            return 0
        cu, vi_sao = da_cu(vault, goc, bay_gio)
        if a.kiem:
            if cu and khoa_dang_chay():
                noi("⏳ Obsidian: bản sao đang được làm mới ở nền")
                return 0
            if cu:
                noi("🟡 Obsidian: bản sao đã cũ — %s (làm mới bằng --phong-nen hoặc --ap-dung)" % vi_sao)
                return 1
            return 0
        if cu and phong_nen(vault, goc):
            noi("⏳ Obsidian: đã phóng lượt làm mới ở nền (%s)" % vi_sao)
        elif cu:
            noi("⏳ Obsidian: có lượt khác đang chạy — bỏ qua")
        return 0

    if not vault.is_dir():
        print("✗ Chưa có vault %s — chạy `python3 tools/xuat_obsidian.py --khoi-tao` trước." % vault, file=sys.stderr)
        return 2
    thu_muc = goc / "EBM-Dashboards"
    if not thu_muc.is_dir() or not list(thu_muc.glob("WebDashboard_*.html")):
        print("⚪ Không thấy dashboard nào ở %s — không đo được, KHÔNG xoá gì ở vault." % thu_muc, file=sys.stderr)
        return 3
    if not (thu_muc / "tools" / "verify_dashboard.py").exists():
        print("⚪ Thiếu EBM-Dashboards/tools/verify_dashboard.py (OneDrive chưa đồng bộ xong?) — không đo được cổng, "
              "KHÔNG xuất và KHÔNG xoá gì ở vault.", file=sys.stderr)
        return 3

    giu_khoa = False
    if a.ap_dung:
        if a.trong_nen:
            giu_khoa = False                   # cha đã tạo khoá; `chay` nhả ở finally
        elif lay_khoa():
            giu_khoa = True
        else:
            print("⏳ Đang có một lượt khác — bỏ qua", file=sys.stderr)
            return 3
    try:
        mf = doc_manifest(vault)
        duoc, khong, nguon_moi = thu_thap(goc, mf.get("nguon") or {}, bay_gio, ham_cong)
        nguon_rut = nap_nguon_rut(tat_ca_dinh_danh(duoc), goc)
        ban_moi = dung_ban_sao(duoc, khong, nguon_rut, hom_nay)
        kq = ghi_ban_sao(vault, ban_moi, mf, a.ap_dung, a.chap_nhan_giam, bay_gio.strftime("%Y%m%d-%H%M%S"))
        if a.ap_dung:
            so_p = thu_muc / ".so-xac-minh-nguon.json"
            try:
                sha_so = sha16(so_p.read_bytes())
            except OSError:
                sha_so = ""
            manifest = {"phien_ban_khuon": PHIEN_BAN_KHUON, "tao_luc": bay_gio.replace(microsecond=0).isoformat(),
                        "nguon": nguon_moi, "so_rut_sha": sha_so, "tep": kq["tep_moi"]}
            # Chỉ ghi khi NỘI DUNG thật sự đổi (không kể `tao_luc`): chạy lại không đổi gì thì không chạm tệp nào
            # (đỡ làm Obsidian đánh chỉ mục lại và đỡ ghi đĩa vô ích).
            if {k: v for k, v in manifest.items() if k != "tao_luc"} != {k: v for k, v in mf.items() if k != "tao_luc"}:
                ghi_nguyen_tu(vault / TEN_MANIFEST, json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    finally:
        if giu_khoa:
            nha_khoa()
    tieu = "ĐÃ GHI" if a.ap_dung else "CHẠY THỬ (không ghi)"
    noi("Obsidian %s: %d chủ đề xuất · %d không xuất · %d hồ sơ nguồn · mới %d · đổi %d · giữ %d · xoá %d" % (
        tieu, len(duoc), len(khong), sum(1 for k in ban_moi if k.startswith(THU_MUC_BANG_CHUNG + "/")),
        kq["moi"], kq["doi"], kq["giu"], kq["xoa"]))
    if nguon_rut.loi:
        noi("  ⚠ %s" % nguon_rut.loi)
    if kq["sua_tay_da_luu"]:
        noi("  ✓ %d tệp đã bị sửa tay — bản sửa được lưu `.bak` trong %s/ rồi mới ghi đè" % (kq["sua_tay_da_luu"], THU_MUC_BAN_SUA_TAY))
    if kq["tep_la_bo_qua"]:
        noi("  ⚠ %d tệp LẠ trùng tên KHÔNG bị đụng: %s" % (len(kq["tep_la_bo_qua"]), ", ".join(kq["tep_la_bo_qua"][:3])))
    if kq["giam_manh_bi_chan"]:
        noi("  ⚠ Số chủ đề xuất giảm quá %d%% so với lần trước — KHÔNG xoá bản cũ (nghi dữ liệu chưa đồng bộ đủ); "
            "chắc chắn thì thêm --chap-nhan-giam" % int(100 * (1 - NGUONG_GIAM)))
    for k in khong[:5]:
        noi("  ✗ không xuất %s: %s" % (k["tep"], k["ly_do"][:140]))
    if len(khong) > 5:
        noi("  … và %d dashboard nữa (xem «Chỉ mục/Không xuất»)" % (len(khong) - 5))
    for e in kq["loi"][:3]:
        noi("  ✗ lỗi ghi: %s" % e)
    return 3 if kq["loi"] else 0


def lap_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Bản sao đọc một chiều của kho chứng cứ sang Obsidian (xem docstring).")
    ap.add_argument("--vault", default=None, help="thư mục vault (mặc định $EBM_OBSIDIAN_VAULT hoặc ~/Obsidian-EBM)")
    ap.add_argument("--goc-du-lieu", default=None, help="thư mục chứa EBM-Dashboards/ (mặc định: repo này hoặc cây chính)")
    ap.add_argument("--khoi-tao", action="store_true", help="tạo vault + cấu hình đồ thị (không ghi đè tệp đã có)")
    ap.add_argument("--ap-dung", action="store_true", help="THẬT SỰ ghi vault (mặc định chỉ chạy thử)")
    ap.add_argument("--kiem", action="store_true", help="0 = mới hoặc chưa bật · 1 = đã cũ")
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ap-dung ở nền nếu bản sao đã cũ")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--im", action="store_true", help="không in gì")
    ap.add_argument("--chap-nhan-giam", action="store_true", help="cho phép xoá bản cũ dù số chủ đề giảm mạnh")
    ap.add_argument("--hom-nay", default=None, help=argparse.SUPPRESS)
    return ap


def main(argv: list[str] | None = None) -> int:
    return chay(lap_parser().parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
