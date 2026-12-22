#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NHẬN HÒM THƯ CLAUDE DUET — gói trích dẫn từ kênh Claude Duet vào hệ EndNote · Obsidian (I2+I3, 13/12/2026).

Yêu cầu (việc «Kiểm Obsidian và EndNote» 12/12/2026, bác sĩ đã duyệt gửi), nguyên văn: «I2+I3: tools/nhan_hop_thu_duet.py, schema
ebm.hop_thu_duet/1, thư mục sinh 05 Claude Duet/, hòm thư Claude AI/EBM-HopThu-Duet/vao/, cờ EBM_HOP_THU_DUET. Gói thiếu chủ đề
hoặc mã khoảng trống/vấn đề ⇒ từ chối. Một lượt = một giao dịch: lô → EndNote (khoá, chạy khô) → đối chiếu ba nơi → sinh lại vault
một lần. Test schema, PII, PMID giả, trùng, idempotent.»

GÓI — `<gốc dữ liệu>/EBM-HopThu-Duet/vao/*.json`, mỗi tệp MỘT gói (≤ 256 KB), schema ĐÓNG (trường lạ ⇒ từ chối):
  {"schema": "ebm.hop_thu_duet/1", "ma_goi": "DUET-YYYYMMDD-<4–16 chữ/số>", "chu_de": "<slug chủ đề | chuỗi chủ đề>",
   "ma_khoang_trong": ["KT-<10 hex>" | "KTN-<10 hex>", …], "ma_van_de": ["<slug chủ đề hiện hành>", …],
   "trich_dan": [{"pmid": "<số>", "doi": "10.x/y", "ghi_chu": "…"}, …], "ghi_chu": "…", "nguon": "Claude Duet", "tao_luc": "…"}
  Bắt buộc: schema · ma_goi · chu_de · ≥ 1 mã (khoảng trống hoặc vấn đề) · 1–50 trích dẫn, mỗi trích dẫn có PMID và/hoặc DOI.
  Mã khoảng trống là mã của SỔ KHOẢNG TRỐNG HỢP NHẤT (`tools/so_khoang_trong.py`, `state/so-khoang-trong.json`); mã vấn đề là slug
  chủ đề của «00 Vấn đề lâm sàng». Mọi mã phải CÓ THẬT và thuộc CÙNG chủ đề với gói.

MỘT LƯỢT = MỘT GIAO DỊCH (thứ tự cố định — bước sau dùng kết quả bước trước):
  ① đọc + kiểm từng gói: schema · khuôn mã · chủ đề và mã khoảng trống/vấn đề có thật và cùng chủ đề · PII bằng bộ quét tất định
    `obsidian_quet_pii.quet` (lý do chỉ nêu LOẠI, không chép giá trị; không nạp được bộ quét ⇒ CHỜ, không nhận);
  ② trùng: cùng mã gói + cùng nội dung ⇒ đã nhận (idempotent, không nhận lại); cùng mã gói đã nhận mà khác nội dung ⇒ từ chối;
    khác mã mà cùng nội dung ⇒ từ chối; trích dẫn trùng trong một gói gộp làm một;
  ③ xác minh định danh của gói MỚI: PMID qua PubMed esummary, trích dẫn chỉ có DOI qua Crossref — không có thật ⇒ TỪ CHỐI (PMID giả);
    PMID–DOI lệch ⇒ từ chối; không tra được (mạng/chặn) ⇒ CHỜ — «không xác minh được» ≠ «giả» ≠ «thật»;
  ④ EndNote — KHOÁ, CHẠY KHÔ: tiến trình khác đang giữ khoá ghi EndNote hoặc EndNote treo giao dịch ghi ⇒ HUỶ CẢ LƯỢT (mã 2, không
    ghi gì); không thì đọc `sdb.eni` CHỈ-ĐỌC (`doi_chieu_ba_noi.doc_endnote`) và lập kế hoạch cho mọi trích dẫn của gói đã nhận: đã có ·
    trong thùng rác · sẽ nhập · không đo được. Công cụ này KHÔNG BAO GIỜ ghi EndNote — nạp thật vẫn qua `nap_endnote_chu_de.py`;
  ⑤ đối chiếu ba nơi từng trích dẫn: hệ (gói) · EndNote (bước ④) · Obsidian (hồ sơ «04 Bằng chứng» theo manifest vault);
  ⑥ sinh lại vault MỘT lần: gọi `xuat_obsidian.py` đúng một lần với sổ mới (biến `EBM_HOP_THU_DUET_SO` trỏ tệp tạm). Chạy khô ⇒
    `xuat_obsidian.py` chạy khô, không ghi gì. `--ap-dung` ⇒ `xuat_obsidian.py --ap-dung`, và CHỈ KHI nó trả 0 thì sổ tạm mới thay sổ
    thật `state/hop-thu-duet.json` (vault lỗi ⇒ sổ cũ giữ nguyên, mã 3 — sổ không bao giờ đi trước vault).
Hòm thư chỉ ĐỌC: không xoá, không dời, không sửa tệp nào của hòm thư — «đã nhận hay chưa» nằm ở sổ.

TRANG VAULT «05 Claude Duet/» (hàm thuần `dung_trang`; `xuat_obsidian` gọi khi cờ bật): chỉ mục «Hòm thư Claude Duet» + một trang mỗi
gói đã nhận. Mọi trích dẫn mang nhãn «ứng viên — chưa qua cổng» và «chưa kiểm rút bài» (công cụ không tra rút bài ⇒ KHÔNG BAO GIỜ ghi
«chưa bị rút»). Gói bị từ chối/chờ chỉ hiện mã + lý do, không chép nội dung. Không đổi `decision`/`gradeLevel`, không phán chứng cứ.

CỜ `EBM_HOP_THU_DUET` — TẮT mặc định; biến môi trường thắng; vắng ⇒ khoá `hop_thu_duet` (đúng kiểu true) trong
`~/.ebm-obsidian-vault.json` (lượt nền launchd không thấy biến môi trường). Cờ tắt ⇒ công cụ không làm gì (mã 0), vault/manifest y hệt.
PII trong log: KHÔNG in tên tệp của hòm thư (có thể chứa tên người) — chỉ «tệp #<8 ký tự băm tên>»; mã gói chỉ in khi đúng khuôn.

Lệnh:
  python3 tools/nhan_hop_thu_duet.py                  # chạy khô: kiểm · kế hoạch EndNote · đối chiếu · vault chạy khô — không ghi gì
  python3 tools/nhan_hop_thu_duet.py --ap-dung        # ghi sổ + sinh lại vault một lần (KHÔNG ghi EndNote)
  python3 tools/nhan_hop_thu_duet.py --khong-mang     # không gọi PubMed/Crossref (gói mới có định danh ⇒ CHỜ)
  python3 tools/nhan_hop_thu_duet.py --khong-vault    # bỏ bước ⑥ (chỉ khi chạy khô)
  python3 tools/nhan_hop_thu_duet.py --json           # in kết quả lượt dạng JSON
Mã thoát: 0 xong (mọi gói hợp lệ, hoặc không có gói, hoặc cờ tắt) · 1 xong nhưng có gói bị từ chối/chờ · 2 không chạy được (cờ hỏng,
EndNote đang khoá/treo, hòm thư không đọc được, lượt khác đang chạy) · 3 bước vault lỗi ⇒ sổ không đổi · 4 tham số sai.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(__file__).resolve().parents[1]
BIEN_CO = "EBM_HOP_THU_DUET"
KHOA_KHAI = "hop_thu_duet"
BIEN_SO = "EBM_HOP_THU_DUET_SO"          # sổ tạm cho lượt sinh vault của giao dịch (xuat_obsidian đọc biến này trước state/)
BIEN_HOP_THU = "EBM_HOP_THU_DUET_DIR"    # chỉ để trỏ sang hòm thư thử nghiệm
SCHEMA = "ebm.hop_thu_duet/1"
SCHEMA_SO = "ebm.so_hop_thu_duet/1"
TEN_HOP_THU = "EBM-HopThu-Duet"
THU_MUC_VAO = "vao"
TEN_SO = "hop-thu-duet.json"
THU_MUC_VAULT = "05 Claude Duet"
TEN_CHI_MUC = "Hòm thư Claude Duet"
THU_MUC_CHU_DE = "03 Chủ đề"             # trùng hằng của xuat_obsidian (liên kết tương đối từ «05 Claude Duet/»)
THU_MUC_BANG_CHUNG = "04 Bằng chứng"
TRUONG_ANH = "ebm_anh_hop_thu"
TRAN_BYTE = 256 * 1024
TRAN_TRICH_DAN = 50
TRAN_GHI_CHU = 2000
TRAN_CHU = 200
TRAN_NGAN = 60
R_MA_GOI = re.compile(r"^DUET-\d{8}-[A-Za-z0-9]{4,16}$")
R_PMID = re.compile(r"^[1-9]\d{0,8}$")
R_DOI = re.compile(r"^10\.\d{4,9}/\S{1,200}$")
R_MA_KT = re.compile(r"^KTN?-[0-9a-f]{10}$")
TRUONG_GOI = ("schema", "ma_goi", "chu_de", "ma_khoang_trong", "ma_van_de", "trich_dan", "ghi_chu", "nguon", "tao_luc")
TRUONG_TRICH = ("pmid", "doi", "ghi_chu")
TT_HOP_LE, TT_NHAN, TT_TU_CHOI, TT_CHO = "hop_le", "da_nhan", "tu_choi", "cho"
_CO_BAT = {"1", "bat", "true", "yes", "on", "co"}
_CO_TAT = {"0", "tat", "false", "no", "off", "khong"}
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
CROSSREF = "https://api.crossref.org/works/"
UA = "ebm-hop-thu-duet/1 (EBM Copilot internal tool)"
LO_ESUMMARY = 150
SO_LAN_THU = 3
THU_MUC_KHOA = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
HAN_KHOA_GIAY = 1800
NHAN_EN = {"da_co": "đã có", "trong_thung_rac": "trong thùng rác (nạp sẽ bỏ qua)", "se_nhap": "chưa có — sẽ nhập",
           "khong_do_duoc": "không đo được"}
NHAN_TT = {"dong_bo": "đồng bộ", "thieu_endnote": "thiếu EndNote", "trong_thung_rac": "EndNote: thùng rác",
           "thieu_obsidian": "thiếu hồ sơ Obsidian", "khong_do_duoc": "không đo được"}
_MA_HOA = {" ": "%20", "(": "%28", ")": "%29", "|": "%7C", "<": "%3C", ">": "%3E", "#": "%23", "%": "%25", "[": "%5B", "]": "%5D"}


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, Path(__file__).with_name(tep))
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


try:
    QP = _nap("_qp_hop_thu_duet", "obsidian_quet_pii.py")
except Exception:  # noqa: BLE001 — không nạp được bộ quét ⇒ mọi gói CHỜ (fail-closed), không nhận gói chưa quét PII
    QP = None


# ───────────────────────────── cờ · đường dẫn ─────────────────────────────
def bat(env: dict | None = None, home: Path | None = None) -> tuple[bool, str]:
    """(bật?, lời báo cờ hỏng). Biến môi trường thắng; vắng ⇒ khoá `hop_thu_duet` (đúng kiểu true) trong lời khai vault."""
    e = os.environ if env is None else env
    v = str(e.get(BIEN_CO) or "").strip().lower()
    if v in _CO_BAT:
        return True, ""
    if v in _CO_TAT:
        return False, ""
    if v:
        return False, "cờ %s=%r không hợp lệ (bat/tat) — coi như TẮT" % (BIEN_CO, v)
    try:
        khai = json.loads(((Path(home) if home else Path.home()) / ".ebm-obsidian-vault.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, ""
    return (isinstance(khai, dict) and khai.get(KHOA_KHAI) is True), ""


def duong_hop_thu(goc: Path, env: dict | None = None) -> Path:
    e = os.environ if env is None else env
    v = str(e.get(BIEN_HOP_THU) or "").strip()
    return Path(v).expanduser() if v else Path(goc) / TEN_HOP_THU / THU_MUC_VAO


def duong_so(goc: Path, env: dict | None = None) -> Path:
    """Sổ hòm thư: biến `EBM_HOP_THU_DUET_SO` (tệp tạm của giao dịch) thắng; vắng ⇒ `<gốc>/state/hop-thu-duet.json`."""
    e = os.environ if env is None else env
    v = str(e.get(BIEN_SO) or "").strip()
    return Path(v) if v else Path(goc) / "state" / TEN_SO


# ───────────────────────────── tiện ích thuần ─────────────────────────────
def _nfc(s) -> str:
    return unicodedata.normalize("NFC", str(s if s is not None else ""))


def sha16(x) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16]


def bam_ten(ten: str) -> str:
    """8 ký tự băm của tên tệp — tên tệp hòm thư có thể chứa tên người nên không bao giờ in/ghi nguyên văn."""
    return hashlib.sha256(_nfc(ten).encode("utf-8")).hexdigest()[:8]


def bam_goi(goi: dict) -> str:
    """Vân tay NỘI DUNG của gói đã chuẩn hoá — bỏ mã gói và giờ tạo (gửi lại cùng nội dung với mã/giờ khác vẫn là trùng)."""
    return sha16({k: v for k, v in goi.items() if k not in ("ma_goi", "tao_luc")})


def nhan_dinh_danh(khoa: str) -> str:
    """`pmid:123` → «PMID 123»; `doi:10.x/y` → «DOI 10.x_y» (đúng tên hồ sơ nguồn «04 Bằng chứng» của vault — `xuat_obsidian.ten_hub`)."""
    loai, _, gia_tri = str(khoa).partition(":")
    return "%s %s" % (loai.upper(), gia_tri.replace("/", "_"))


def ids_trich(t: dict) -> list[str]:
    return (["pmid:%s" % t["pmid"]] if t.get("pmid") else []) + (["doi:%s" % t["doi"]] if t.get("doi") else [])


# ───────────────────────────── ① đọc · kiểm từng gói ─────────────────────────────
def doc_hop_thu(thu_muc: Path) -> tuple[list[dict], str]:
    """([{"tep": băm tên, "du_lieu": dict|None, "loi": str}] theo thứ tự tên tệp, lỗi thư mục). Hòm thư vắng = 0 gói (không lỗi).
    Chỉ ĐỌC: không xoá/dời/sửa tệp nào. Bỏ tệp ẩn, tệp tạm `~…` và tệp không phải `.json`."""
    thu_muc = Path(thu_muc)
    if not thu_muc.exists():
        return [], ""
    if not thu_muc.is_dir():
        return [], "hòm thư không phải thư mục"
    try:
        tep = sorted(thu_muc.iterdir(), key=lambda p: _nfc(p.name))
    except OSError as e:
        return [], "không đọc được hòm thư (%s)" % type(e).__name__
    ra: list[dict] = []
    for p in tep:
        ten = _nfc(p.name)
        if ten.startswith((".", "~")) or not ten.lower().endswith(".json"):
            continue
        muc = {"tep": bam_ten(ten), "du_lieu": None, "loi": ""}
        if p.is_symlink() or not p.is_file():
            muc["loi"] = "không phải tệp thường (liên kết/thư mục)"
        else:
            try:
                if p.stat().st_size > TRAN_BYTE:
                    muc["loi"] = "tệp quá lớn (> %d KB)" % (TRAN_BYTE // 1024)
                else:
                    muc["du_lieu"] = json.loads(p.read_bytes().decode("utf-8"))
            except (OSError, UnicodeDecodeError, ValueError) as e:
                muc["loi"] = "không đọc được JSON (%s)" % type(e).__name__
        ra.append(muc)
    return ra, ""


def ngu_canh(so_kt: dict | None, chu_de_vault: set | None, van_de_vault: dict | None = None) -> dict:
    """Danh mục để xét chủ đề + mã: {"chu_de": {tên: slug hiện hành} | None, "kt": {mã KT/KTN: tập slug} | None,
    "van_de": {tên hồ sơ vấn đề: slug chủ đề} | None}.
    Nguồn: tên ghi chú «03 Chủ đề/*» theo manifest vault + sổ khoảng trống hợp nhất (chuỗi chủ đề → slug hiện hành); mã vấn đề = tên
    hồ sơ «00 Vấn đề lâm sàng/<tên>» (`doc_van_de_vault`). Vắng ⇒ None (không đo được — gói CHỜ, không bị từ chối oan)."""
    chu_de = None
    if chu_de_vault is not None or so_kt is not None:
        chu_de = {_nfc(s): _nfc(s) for s in (chu_de_vault or set())}
        for r in ((so_kt or {}).get("muc") or {}).values():
            s, c = r.get("slug"), r.get("chu_de")
            if s:
                chu_de.setdefault(_nfc(s), _nfc(s))
                if c:
                    chu_de.setdefault(_nfc(c), _nfc(s))
    kt = None
    if so_kt is not None:
        kt = {ma: ({_nfc(r["slug"])} if r.get("slug") else set()) for ma, r in (so_kt.get("muc") or {}).items()}
        for ma, n in (so_kt.get("nhom") or {}).items():
            kt[ma] = {_nfc(s) for s in n.get("chu_de") or []}
    van_de = None if van_de_vault is None else {_nfc(t): _nfc(s) for t, s in van_de_vault.items()}
    return {"chu_de": chu_de, "kt": kt, "van_de": van_de}


def _yaml_chu_de(van: str) -> str | None:
    """Giá trị `chu_de` trong khung YAML đầu trang (khuôn của bộ sinh vault: `khoá: <JSON>`). Không có/không đọc được ⇒ None."""
    dong = van.split("\n")
    if not dong or dong[0].strip() != "---":
        return None
    for d in dong[1:]:
        if d.strip() == "---":
            return None
        if d.startswith("chu_de:"):
            try:
                v = json.loads(d[len("chu_de:"):].strip())
            except ValueError:
                return None
            return v if isinstance(v, str) and v.strip() else None
    return None


def doc_van_de_vault(vault: Path, tep_vault: list[str] | None, thu_muc: str | None, doc=None) -> dict | None:
    """{tên hồ sơ vấn đề: slug chủ đề} từ các trang «<thu_muc>/*.md» có trong manifest — CHỈ ĐỌC. Manifest vắng, lớp vấn đề không
    nạp được, hoặc BẤT KỲ trang nào không đọc được/thiếu `chu_de` ⇒ None (không đo được, không suy «không có»)."""
    if tep_vault is None or not thu_muc:
        return None
    doc = doc or (lambda p: Path(p).read_text(encoding="utf-8"))
    ra: dict[str, str] = {}
    for rel in sorted(r for r in tep_vault if r.startswith(thu_muc + "/") and r.endswith(".md")):
        try:
            s = _yaml_chu_de(doc(Path(vault) / rel))
        except (OSError, UnicodeDecodeError):
            return None
        if s is None:
            return None
        ra[Path(rel).stem] = s
    return ra


def _kq(tt: str, ly_do: list[str], ma: str | None = None, goi: dict | None = None, tep: str = "") -> dict:
    return {"trang_thai": tt, "ly_do": list(ly_do), "ma_goi": ma, "goi": goi, "tep": tep,
            "bam": bam_goi(goi) if goi is not None else None}


def _ds_chuoi(v) -> list[str] | None:
    """Chuỗi hoặc danh sách chuỗi → danh sách (bỏ rỗng, bỏ trùng, giữ thứ tự); kiểu khác ⇒ None."""
    if v is None:
        return []
    if isinstance(v, str):
        v = [v]
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        return None
    ra: list[str] = []
    for x in v:
        x = _nfc(x).strip()
        if x and x not in ra:
            ra.append(x)
    return ra


def _chuoi_tuy_chon(du_lieu: dict, khoa: str, tran: int, ly: list[str]) -> str:
    v = du_lieu.get(khoa)
    if v is None:
        return ""
    if not isinstance(v, str):
        ly.append("%s phải là chuỗi" % khoa)
        return ""
    v = _nfc(v).strip()
    if len(v) > tran:
        ly.append("%s quá dài (> %d ký tự)" % (khoa, tran))
    return v


def _dinh_danh(v) -> str | None:
    if v is None or isinstance(v, bool):
        return None if v is None else "?"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return _nfc(v).strip() or None
    return "?"


def _doc_trich_dan(td, ly: list[str]) -> list[dict]:
    if not isinstance(td, list) or not td:
        ly.append("thiếu trích dẫn (cần 1–%d)" % TRAN_TRICH_DAN)
        return []
    if len(td) > TRAN_TRICH_DAN:
        ly.append("quá %d trích dẫn" % TRAN_TRICH_DAN)
        return []
    ra: list[dict] = []
    da: set = set()
    for i, t in enumerate(td, 1):
        if not isinstance(t, dict):
            ly.append("trích dẫn #%d không phải đối tượng" % i)
            continue
        if any(k not in TRUONG_TRICH for k in t):
            ly.append("trích dẫn #%d có trường lạ (schema đóng)" % i)
            continue
        p, d = _dinh_danh(t.get("pmid")), _dinh_danh(t.get("doi"))
        if p is None and d is None:
            ly.append("trích dẫn #%d thiếu cả PMID lẫn DOI" % i)
            continue
        if p is not None and not R_PMID.match(p):
            ly.append("trích dẫn #%d: PMID sai khuôn" % i)
            continue
        if d is not None:
            d = d.lower()
            for tien_to in ("https://doi.org/", "http://doi.org/", "doi:"):
                if d.startswith(tien_to):
                    d = d[len(tien_to):]
            if not R_DOI.match(d):
                ly.append("trích dẫn #%d: DOI sai khuôn" % i)
                continue
        gc = t.get("ghi_chu")
        if gc is not None and not isinstance(gc, str):
            ly.append("trích dẫn #%d: ghi_chu phải là chuỗi" % i)
            continue
        gc = _nfc(gc or "").strip()
        if len(gc) > TRAN_GHI_CHU:
            ly.append("trích dẫn #%d: ghi_chu quá dài" % i)
            continue
        khoa = set(ids_trich({"pmid": p, "doi": d}))
        if khoa & da:
            continue          # trùng trong gói ⇒ gộp làm một (giữ lần xuất hiện đầu)
        da |= khoa
        ra.append({"pmid": p, "doi": d, "ghi_chu": gc})
    return ra


def kiem_goi(du_lieu, nc: dict, tep: str = "") -> dict:
    """Kiểm MỘT gói — hàm thuần theo đầu vào. Trả {"trang_thai" ∈ hop_le|tu_choi|cho, "ly_do", "ma_goi", "goi" (chuẩn hoá), "bam"}.
    Lý do KHÔNG BAO GIỜ chép giá trị tự do của gói (chỉ loại lỗi, số thứ tự, định danh đã qua khuôn)."""
    if not isinstance(du_lieu, dict):
        return _kq(TT_TU_CHOI, ["gói không phải đối tượng JSON"], tep=tep)
    ma = du_lieu.get("ma_goi")
    ma = ma if isinstance(ma, str) and R_MA_GOI.match(ma) else None
    ly: list[str] = []
    if du_lieu.get("schema") != SCHEMA:
        ly.append("schema phải là %s" % SCHEMA)
    la = [k for k in du_lieu if k not in TRUONG_GOI]
    if la:
        ly.append("%d trường lạ (schema đóng)" % len(la))
    if ma is None:
        ly.append("mã gói thiếu hoặc sai khuôn DUET-YYYYMMDD-<4–16 chữ/số>")
    chu_de = du_lieu.get("chu_de")
    chu_de = _nfc(chu_de).strip() if isinstance(chu_de, str) else ""
    if not chu_de:
        ly.append("thiếu chủ đề")
    elif len(chu_de) > TRAN_CHU:
        ly.append("chủ đề quá dài")
    kts, vds = _ds_chuoi(du_lieu.get("ma_khoang_trong")), _ds_chuoi(du_lieu.get("ma_van_de"))
    if kts is None:
        ly.append("ma_khoang_trong phải là chuỗi hoặc danh sách chuỗi")
    if vds is None:
        ly.append("ma_van_de phải là chuỗi hoặc danh sách chuỗi")
    if kts is not None and vds is not None and not kts and not vds:
        ly.append("thiếu mã khoảng trống/vấn đề (cần ít nhất một)")
    sai = [x for x in (kts or []) if not R_MA_KT.match(x)]
    if sai:
        ly.append("%d mã khoảng trống sai khuôn KT-/KTN-<10 hex>" % len(sai))
    if any(len(x) > TRAN_CHU for x in (vds or [])):
        ly.append("mã vấn đề quá dài")
    trich = _doc_trich_dan(du_lieu.get("trich_dan"), ly)
    ghi_chu = _chuoi_tuy_chon(du_lieu, "ghi_chu", TRAN_GHI_CHU, ly)
    nguon = _chuoi_tuy_chon(du_lieu, "nguon", TRAN_NGAN, ly)
    tao_luc = _chuoi_tuy_chon(du_lieu, "tao_luc", TRAN_NGAN, ly)
    if ly:
        return _kq(TT_TU_CHOI, ly, ma, tep=tep)
    # PII: mọi chữ tự do của gói (định danh tài liệu được bộ quét loại trừ trước khi khớp số)
    if QP is None:
        return _kq(TT_CHO, ["không nạp được bộ quét PII (tools/obsidian_quet_pii.py) — chưa nhận gói chưa quét"], ma, tep=tep)
    van = "\n".join([chu_de, ghi_chu, nguon, tao_luc] + list(vds) + [t["ghi_chu"] for t in trich])
    loai = sorted({h["loai"] for h in QP.quet(van)})
    if loai:
        return _kq(TT_TU_CHOI, ["nghi chứa PII (loại: %s) — gói không được nhận; sửa ở nguồn rồi gửi lại" % ", ".join(loai)], ma,
                   tep=tep)
    if nc.get("chu_de") is None:
        return _kq(TT_CHO, ["chưa đo được danh mục chủ đề (vault chưa có manifest, chưa có sổ khoảng trống) — lượt sau xét lại"], ma,
                   tep=tep)
    slug = nc["chu_de"].get(chu_de)
    if slug is None:
        return _kq(TT_TU_CHOI, ["chủ đề không có trong vault/sổ khoảng trống"], ma, tep=tep)
    cho: list[str] = []
    if vds and nc.get("van_de") is None:
        cho.append("chưa đo được danh mục hồ sơ vấn đề (trang «00 Vấn đề lâm sàng» theo manifest vault) — chưa xét được mã vấn đề")
    for v in vds if nc.get("van_de") is not None else []:
        s = nc["van_de"].get(v)
        if s is None:
            ly.append("mã vấn đề không có trong vault (tên hồ sơ «00 Vấn đề lâm sàng»)")
        elif s != slug:
            ly.append("mã vấn đề thuộc chủ đề khác")
    if kts:
        if nc.get("kt") is None:
            cho.append("chưa có sổ khoảng trống hợp nhất (state/so-khoang-trong.json) — chưa xét được mã khoảng trống")
        else:
            for x in kts:
                slugs = nc["kt"].get(x)
                if slugs is None:
                    ly.append("mã khoảng trống %s không có trong sổ" % x)
                elif slug not in slugs:
                    ly.append("mã khoảng trống %s thuộc chủ đề khác" % x)
    if ly:
        return _kq(TT_TU_CHOI, ly, ma, tep=tep)
    if cho:
        return _kq(TT_CHO, cho, ma, tep=tep)
    goi = {"schema": SCHEMA, "ma_goi": ma, "chu_de": slug, "ma_khoang_trong": sorted(kts), "ma_van_de": sorted(vds),
           "trich_dan": trich, "ghi_chu": ghi_chu, "nguon": nguon, "tao_luc": tao_luc}
    return _kq(TT_HOP_LE, [], ma, goi, tep=tep)


# ───────────────────────────── ② trùng · idempotent ─────────────────────────────
def xet_trung(ket: list[dict], so_cu: dict | None) -> None:
    """Đánh dấu trùng theo sổ cũ và trong cùng lượt (sửa tại chỗ). Gói hợp lệ đã nhận cùng nội dung ⇒ `da_nhan` + `cu=True` (không
    xác minh lại, không nhận lại). Bản sao cùng mã cùng nội dung trong cùng lượt ⇒ `bo_qua=True`. Xung đột ⇒ từ chối gắn theo TỆP."""
    cu = (so_cu or {}).get("goi") or {}
    bam_da_nhan = {r.get("bam"): ma for ma, r in cu.items() if r.get("trang_thai") == TT_NHAN and r.get("bam")}
    thay_ma: dict[str, str | None] = {}
    thay_bam: dict[str, str] = {}
    for k in ket:
        ma = k.get("ma_goi")
        if ma is None:
            continue
        if ma in thay_ma:
            if k["bam"] is not None and k["bam"] == thay_ma[ma]:
                k["bo_qua"] = True
            else:
                k.update(trang_thai=TT_TU_CHOI, theo_tep=True,
                         ly_do=["trùng mã gói %s với tệp khác trong hòm thư mà nội dung khác" % ma])
            continue
        thay_ma[ma] = k["bam"]
        if k["trang_thai"] != TT_HOP_LE:
            continue
        r = cu.get(ma)
        if r and r.get("trang_thai") == TT_NHAN:
            if r.get("bam") == k["bam"]:
                k.update(trang_thai=TT_NHAN, cu=True)
            else:
                k.update(trang_thai=TT_TU_CHOI, theo_tep=True,
                         ly_do=["mã gói %s đã nhận với nội dung khác — gửi lại bằng mã gói mới" % ma])
            continue
        trung = bam_da_nhan.get(k["bam"]) or thay_bam.get(k["bam"])
        if trung and trung != ma:
            k.update(trang_thai=TT_TU_CHOI, ly_do=["trùng nội dung với gói %s" % trung])
            continue
        thay_bam[k["bam"]] = ma


# ───────────────────────────── ③ xác minh định danh ─────────────────────────────
def _lay_json(url: str, mo=None, ngu=time.sleep, cho: int = 20):
    """GET JSON có thử lại (429/5xx/mạng). 404 ⇒ {"_404": True}. Không lấy được ⇒ None. NCBI chặn IP (misuse) ⇒ None ngay."""
    mo = mo or urllib.request.urlopen
    for lan in range(SO_LAN_THU):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with mo(req, timeout=cho) as r:
                if "misuse" in str(getattr(r, "geturl", lambda: "")() or ""):
                    return None
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {"_404": True}
            if e.code in (429, 500, 502, 503, 504) and lan < SO_LAN_THU - 1:
                ngu(1.5 * (lan + 1))
                continue
            return None
        except (urllib.error.URLError, OSError, ValueError):
            if lan < SO_LAN_THU - 1:
                ngu(1.5 * (lan + 1))
                continue
            return None
    return None


def tra_pubmed(pmids: list[str], mo=None, ngu=time.sleep) -> dict:
    """{pmid: {"co": bool, "doi": str|None} | None}. None = không tra được (≠ không có). PubMed báo «cannot get document summary» ⇒
    co=False (PMID không có thật)."""
    ra: dict = {p: None for p in pmids}
    for i in range(0, len(pmids), LO_ESUMMARY):
        lo = pmids[i:i + LO_ESUMMARY]
        q = {"db": "pubmed", "id": ",".join(lo), "retmode": "json", "tool": "ebm-hop-thu-duet"}
        if os.environ.get("NCBI_EMAIL"):
            q["email"] = os.environ["NCBI_EMAIL"]
        dl = _lay_json(EUTILS + "?" + urllib.parse.urlencode(q), mo, ngu)
        kq = (dl or {}).get("result") if isinstance(dl, dict) else None
        if not isinstance(kq, dict):
            continue
        for p in lo:
            r = kq.get(p)
            if not isinstance(r, dict):
                continue
            if r.get("error"):
                ra[p] = {"co": False, "doi": None}
                continue
            doi = next((a.get("value") for a in r.get("articleids") or [] if isinstance(a, dict) and a.get("idtype") == "doi"), None)
            ra[p] = {"co": True, "doi": str(doi).strip().lower() if doi else None}
    return ra


def tra_crossref(dois: list[str], mo=None, ngu=time.sleep) -> dict:
    """{doi: {"co": bool} | None} — 404 ⇒ không có thật; không tra được ⇒ None."""
    ra: dict = {}
    for d in dois:
        dl = _lay_json(CROSSREF + urllib.parse.quote(d, safe="/"), mo, ngu)
        if not isinstance(dl, dict):
            ra[d] = None
        elif dl.get("_404"):
            ra[d] = {"co": False}
        else:
            ra[d] = {"co": bool((dl.get("message") or {}).get("DOI"))} if isinstance(dl.get("message"), dict) else None
    return ra


def khong_mang(ids: list[str]) -> dict:
    return {i: None for i in ids}


def xac_minh(ket: list[dict], tra_pm, tra_cr) -> None:
    """Xác minh định danh của gói HỢP LỆ MỚI (sửa tại chỗ): giả ⇒ từ chối; lệch PMID–DOI ⇒ từ chối; không tra được ⇒ chờ; đủ ⇒ nhận."""
    moi = [k for k in ket if k["trang_thai"] == TT_HOP_LE and not k.get("bo_qua")]
    pm = sorted({t["pmid"] for k in moi for t in k["goi"]["trich_dan"] if t["pmid"]}, key=int)
    dc = sorted({t["doi"] for k in moi for t in k["goi"]["trich_dan"] if t["doi"] and not t["pmid"]})
    kpm = tra_pm(pm) if pm else {}
    kcr = tra_cr(dc) if dc else {}
    for k in moi:
        gia, lech, chua = [], [], 0
        for t in k["goi"]["trich_dan"]:
            if t["pmid"]:
                r = kpm.get(t["pmid"])
                if r is None:
                    chua += 1
                elif not r.get("co"):
                    gia.append("PMID %s" % t["pmid"])
                elif t["doi"] and r.get("doi") and r["doi"] != t["doi"]:
                    lech.append("PMID %s" % t["pmid"])
            else:
                r = kcr.get(t["doi"])
                if r is None:
                    chua += 1
                elif not r.get("co"):
                    gia.append("DOI %s" % t["doi"])
        if gia or lech:
            ly = (["định danh không có thật (PubMed/Crossref không có bản ghi): %s" % ", ".join(gia)] if gia else []) + (
                ["PMID và DOI không khớp bản ghi PubMed: %s" % ", ".join(lech)] if lech else [])
            k.update(trang_thai=TT_TU_CHOI, ly_do=ly)
        elif chua:
            k.update(trang_thai=TT_CHO, ly_do=["chưa xác minh được %d định danh (PubMed/Crossref không trả lời) — lượt sau xét lại"
                                               % chua])
        else:
            k["trang_thai"] = TT_NHAN


# ───────────────────────────── ④ EndNote: khoá + kế hoạch chạy khô ─────────────────────────────
def kiem_khoa_endnote(KG, thu_vien) -> str:
    """'' = được đi tiếp; khác rỗng = lý do HUỶ cả lượt (EndNote đang bị tiến trình khác ghi, hoặc treo giao dịch ghi)."""
    if KG is None:
        return ""
    try:
        khac = KG.khoa_giao_dien_khac()
    except Exception as e:  # noqa: BLE001
        return "không đọc được khoá ghi EndNote (%s)" % type(e).__name__
    if khac:
        return "một tiến trình khác đang giữ khoá ghi EndNote (pid %s)" % khac.get("pid")
    try:
        KG.kiem_giao_dich_treo(Path(thu_vien) if thu_vien else None)
    except Exception as e:  # noqa: BLE001 — GiaoDichEndNoteTreo hoặc cảm biến hỏng: không đọc thư viện đang dở giao dịch
        return "EndNote đang treo một giao dịch ghi (%s)" % type(e).__name__
    return ""


def doc_endnote_theo_khoa(ids: list[str], doc_tho) -> dict:
    """Cầu giữa khoá `pmid:x`/`doi:y` của công cụ này và cảm biến EndNote nhận định danh TRẦN (`doi_chieu_ba_noi.doc_endnote` →
    `endnote_suc_khoe.tra_dinh_danh`: PMID trần · DOI trần; trả `ban_ghi` theo đúng chuỗi trần đã đưa). Kết quả trả lại theo khoá
    có tiền tố. Đưa thẳng khoá có tiền tố xuống cảm biến thì không bao giờ khớp ⇒ «sẽ nhập» GIẢ (đo 13/12/2026 trên thư viện thật:
    PMID 10023943 có trong EndNote bị báo «thiếu EndNote»). Không đọc được ⇒ trả nguyên kết quả «không đo được» của cảm biến."""
    tran = {i: str(i).partition(":")[2].strip() for i in ids}
    en = doc_tho(sorted(set(tran.values())))
    if not isinstance(en, dict) or not en.get("do_duoc"):
        return en
    bg = en.get("ban_ghi") or {}
    return {**en, "ban_ghi": {i: list(bg.get(t) or []) for i, t in tran.items()}}


def ke_hoach_endnote(ids: list[str], doc_en) -> dict:
    """Kế hoạch CHẠY KHÔ: {do_duoc, ly_do, tt: {id: da_co|trong_thung_rac|se_nhap|khong_do_duoc}}. `doc_en(ids)` trả dict như
    `doi_chieu_ba_noi.doc_endnote`. Không đọc được ⇒ mọi định danh «khong_do_duoc» (KHÔNG BAO GIỜ suy ra «thiếu»)."""
    if not ids:
        return {"do_duoc": True, "ly_do": "", "tt": {}}
    try:
        en = doc_en(ids) or {}
    except Exception as e:  # noqa: BLE001
        en = {"do_duoc": False, "ly_do": "%s: %s" % (type(e).__name__, str(e)[:120])}
    if not en.get("do_duoc"):
        return {"do_duoc": False, "ly_do": en.get("ly_do") or "không đọc được EndNote", "tt": {i: "khong_do_duoc" for i in ids}}
    bg = en.get("ban_ghi") or {}
    tt = {}
    for i in ids:
        ds = bg.get(i) or []
        tt[i] = "da_co" if any(not b.get("thung_rac") for b in ds) else ("trong_thung_rac" if ds else "se_nhap")
    return {"do_duoc": True, "ly_do": "", "tt": tt}


# ───────────────────────────── ⑤ đối chiếu ba nơi ─────────────────────────────
_HANG_EN = ("da_co", "trong_thung_rac", "se_nhap", "khong_do_duoc")


def ten_ho_so(t: dict, vault_nguon) -> str:
    """Tên hồ sơ nguồn đang có của trích dẫn `t`; chưa có ⇒ "". `vault_nguon`: tập tên, hoặc {tên: tên hồ sơ thật} khi vault đã gộp hồ sơ
    «DOI …» vào hồ sơ «PMID …» của cùng bài (22/12/2026)."""
    for i in ids_trich(t):
        ten = nhan_dinh_danh(i)
        if ten in vault_nguon:
            return vault_nguon[ten] if isinstance(vault_nguon, dict) else ten
    return ""


def doi_chieu(goi_nhan: dict[str, dict], kh: dict, vault_nguon) -> dict[str, list[dict]]:
    """{mã gói: [{"pmid","doi","endnote","obsidian","trang_thai"}]} — hệ (gói) · EndNote (kế hoạch ④) · Obsidian (hồ sơ nguồn).
    Một định danh khớp ở bất kỳ dạng nào (PMID hoặc DOI) là có. Không đo được ở một nơi ⇒ «khong_do_duoc», không bao giờ «thiếu»."""
    ra: dict[str, list[dict]] = {}
    for ma, g in sorted(goi_nhan.items()):
        dong = []
        for t in g["trich_dan"]:
            ids = ids_trich(t)
            ens = [kh["tt"].get(i, "khong_do_duoc") for i in ids]
            en = min(ens, key=_HANG_EN.index) if ens else "khong_do_duoc"
            if vault_nguon is None:
                ob = "khong_do_duoc"
            else:
                ob = "co" if ten_ho_so(t, vault_nguon) else "chua_co"
            if "khong_do_duoc" in (en, ob):
                tt = "khong_do_duoc"
            elif en == "trong_thung_rac":
                tt = "trong_thung_rac"
            elif en == "se_nhap":
                tt = "thieu_endnote"
            elif ob == "chua_co":
                tt = "thieu_obsidian"
            else:
                tt = "dong_bo"
            hs = ten_ho_so(t, vault_nguon) if ob == "co" else ""
            dong.append({"pmid": t["pmid"], "doi": t["doi"], "endnote": en, "obsidian": ob, "trang_thai": tt,
                         **({"ho_so": hs} if hs and hs != nhan_dinh_danh(ids[0]) else {})})
        ra[ma] = dong
    return ra


# ───────────────────────────── sổ ─────────────────────────────
def dung_so(ket: list[dict], so_cu: dict | None, kh: dict, dc: dict, hom_nay: dt.date) -> dict:
    """Sổ mới — hàm thuần. Gói đã nhận của sổ cũ LUÔN mang sang (sổ là bản ghi, hòm thư chỉ là kênh vào); gói của lượt này ghi theo
    mã (hoặc theo băm tên tệp khi không gắn được mã). Không có trường giờ chạy ⇒ chạy lại cùng đầu vào cho cùng sổ (idempotent)."""
    cu = (so_cu or {}).get("goi") or {}
    goi: dict[str, dict] = {ma: dict(r) for ma, r in sorted(cu.items()) if r.get("trang_thai") == TT_NHAN}
    tep: dict[str, dict] = {}
    for k in ket:
        if k.get("bo_qua"):
            continue
        ma = k.get("ma_goi")
        if k["trang_thai"] == TT_NHAN:
            r = cu.get(ma) or {}
            goi[ma] = {"trang_thai": TT_NHAN, "bam": k["bam"], "nhan_ngay": r.get("nhan_ngay") or hom_nay.isoformat(),
                       "goi": k["goi"] if not k.get("cu") else r.get("goi", k["goi"])}
        elif ma is not None and not k.get("theo_tep"):
            r = cu.get(ma) or {}
            goi[ma] = {"trang_thai": k["trang_thai"], "ly_do": k["ly_do"],
                       "lan_dau": r.get("lan_dau") or hom_nay.isoformat()}
        else:
            tep[k["tep"]] = {"trang_thai": k["trang_thai"], "ly_do": k["ly_do"]}
    for ma, r in goi.items():
        if r["trang_thai"] == TT_NHAN:
            r["doi_chieu"] = dc.get(ma, [])
    noi_dung = {"goi": dict(sorted(goi.items())), "tep": dict(sorted(tep.items())),
                "endnote": {"do_duoc": bool(kh.get("do_duoc")), "ly_do": kh.get("ly_do") or ""}}
    return {"schema": SCHEMA_SO, **noi_dung, "van_tay": sha16(noi_dung)}


def doc_so(p: Path) -> tuple[dict | None, str]:
    """(sổ, lỗi). Vắng ⇒ (None, ""); hỏng/sai schema ⇒ (None, lời báo) — KHÔNG coi sổ hỏng là sổ rỗng."""
    try:
        so = json.loads(Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, ""
    except (OSError, ValueError) as e:
        return None, "sổ hòm thư không đọc được (%s)" % type(e).__name__
    if not isinstance(so, dict) or so.get("schema") != SCHEMA_SO or not isinstance(so.get("goi"), dict):
        return None, "sổ hòm thư sai khuôn (schema khác %s)" % SCHEMA_SO
    return so, ""


def van_tay_so(so: dict | None, loi: str = "") -> str:
    """Vân tay đầu vào của họ trang «05 Claude Duet/» — `xuat_obsidian.da_cu` so với manifest (KN-07)."""
    if so is None:
        return sha16({"rong": True, "loi": loi})
    return str(so.get("van_tay") or sha16(so))


def ghi_nguyen_tu(p: Path, du_lieu: dict) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tam = p.with_name(".%s.tam-%d" % (p.name, os.getpid()))
    tam.write_text(json.dumps(du_lieu, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, p)


# ───────────────────────────── trang vault «05 Claude Duet/» (hàm thuần) ─────────────────────────────
def _ma_hoa(p: str) -> str:
    return "".join(_MA_HOA.get(c, c) for c in _nfc(p))


def _o(s) -> str:
    """Ô bảng Markdown: một dòng, thoát «|», không để thẻ HTML hoạt động."""
    return re.sub(r"\s+", " ", _nfc(s)).replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;").strip()


def _yaml(v) -> str:
    return json.dumps(v, ensure_ascii=False)


def _lien_chu_de(slug: str, chu_de_vault: set | None) -> str:
    if chu_de_vault is not None and slug in chu_de_vault:
        return "[%s](%s)" % (_o(slug), _ma_hoa("../%s/%s.md" % (THU_MUC_CHU_DE, slug)))
    return "%s (chưa có ghi chú chủ đề)" % _o(slug)


def _lien_dinh_danh(t: dict) -> str:
    ra = []
    if t.get("pmid"):
        ra.append("[PMID %s](https://pubmed.ncbi.nlm.nih.gov/%s/)" % (t["pmid"], urllib.parse.quote(t["pmid"], safe="")))
    if t.get("doi"):
        ra.append("[DOI %s](https://doi.org/%s)" % (_o(t["doi"]), urllib.parse.quote(t["doi"], safe="/")))
    return " · ".join(ra)


def _lien_ho_so(d: dict, t: dict) -> str:
    if d.get("obsidian") == "co":
        for i in ids_trich(t):
            return "[có hồ sơ](%s)" % _ma_hoa("../%s/%s.md" % (THU_MUC_BANG_CHUNG, d.get("ho_so") or nhan_dinh_danh(i)))
    return {"chua_co": "chưa có hồ sơ", "khong_do_duoc": "không đo được"}.get(d.get("obsidian"), "?")


def _dem(dong: list[dict], khoa: str) -> dict:
    ra: dict = {}
    for d in dong:
        ra[d[khoa]] = ra.get(d[khoa], 0) + 1
    return ra


def _khung(truong: dict) -> list[str]:
    """Khung YAML `khoá: <JSON>` (cùng lối `xuat_obsidian.khung_yaml`)."""
    return ["---"] + ["%s: %s" % (k, _yaml(v)) for k, v in truong.items()] + ["---"]


def dung_trang(so: dict | None, chu_de_vault: set | None = None, loi: str = "", dau: dict | None = None) -> dict[str, str]:
    """{đường dẫn trong vault: Markdown} cho «05 Claude Duet/». Hàm thuần, tất định (KN-11). Sổ vắng ⇒ chỉ trang chỉ mục nói rõ.
    `dau` = trường YAML chung của bộ sinh vault đặt đầu khung (vd `ebm_sinh_tu_dong`, `ebm_khuon`)."""
    anh = van_tay_so(so, loi)
    goi = (so or {}).get("goi") or {}
    nhan = {m: r for m, r in goi.items() if r.get("trang_thai") == TT_NHAN}
    tu_choi = {m: r for m, r in goi.items() if r.get("trang_thai") == TT_TU_CHOI}
    cho = {m: r for m, r in goi.items() if r.get("trang_thai") == TT_CHO}
    tep = (so or {}).get("tep") or {}
    ra: dict[str, str] = {}
    L = _khung({**(dau or {}), "loai": "hop-thu-duet", TRUONG_ANH: anh, "so_goi_nhan": len(nhan),
                "so_goi_tu_choi": len(tu_choi) + sum(1 for r in tep.values() if r.get("trang_thai") == TT_TU_CHOI),
                "so_goi_cho": len(cho) + sum(1 for r in tep.values() if r.get("trang_thai") == TT_CHO)})
    L += ["", "# %s" % TEN_CHI_MUC, "",
         "Gói trích dẫn gửi từ kênh Claude Duet vào hòm thư `%s/%s/`, nhận bằng `python3 tools/nhan_hop_thu_duet.py` (chạy khô mặc "
         "định). Mọi trích dẫn ở đây là **ứng viên — chưa qua cổng**: chưa kiểm rút bài, chưa thẩm định, không phải khuyến cáo; "
         "công cụ không ghi EndNote (cột EndNote là kế hoạch chạy khô)." % (TEN_HOP_THU, THU_MUC_VAO), ""]
    if loi:
        L += ["⚪ %s — trang này KHÔNG phản ánh hòm thư; không có nghĩa là không có gói." % _o(loi), ""]
    elif so is None:
        L += ["Chưa có lượt nhận nào được ghi sổ (`state/%s`)." % TEN_SO, ""]
    en = (so or {}).get("endnote") or {}
    if so is not None and not en.get("do_duoc"):
        L += ["⚪ EndNote không đo được lượt nhận gần nhất: %s." % _o(en.get("ly_do") or "?"), ""]
    L += ["## Gói đã nhận (%d)" % len(nhan), ""]
    if nhan:
        L += ["| Mã gói | Chủ đề | Mã khoảng trống / vấn đề | Trích dẫn | EndNote (chạy khô) | Obsidian | Nhận ngày |",
              "|---|---|---|---|---|---|---|"]
        for ma, r in sorted(nhan.items()):
            g, dc = r.get("goi") or {}, r.get("doi_chieu") or []
            ma_lien = " · ".join(_o(x) for x in (g.get("ma_khoang_trong") or []) + (g.get("ma_van_de") or [])) or "—"
            den, dob = _dem(dc, "endnote"), _dem(dc, "obsidian")
            L.append("| [%s](%s) | %s | %s | %d | %s | %s | %s |" % (
                ma, _ma_hoa("%s.md" % ma), _lien_chu_de(g.get("chu_de") or "", chu_de_vault), ma_lien,
                len(g.get("trich_dan") or []), " · ".join("%d %s" % (n, NHAN_EN.get(k, k)) for k, n in sorted(den.items())) or "—",
                " · ".join("%d %s" % (n, {"co": "có hồ sơ", "chua_co": "chưa có", "khong_do_duoc": "không đo được"}.get(k, k))
                           for k, n in sorted(dob.items())) or "—", r.get("nhan_ngay") or "?"))
    else:
        L.append("Chưa có gói nào.")
    L += ["", "## Gói bị từ chối hoặc đang chờ (%d)" % (len(tu_choi) + len(cho) + len(tep)), ""]
    if tu_choi or cho or tep:
        L += ["| Mã gói / tệp | Trạng thái | Lý do |", "|---|---|---|"]
        for ma, r in sorted({**tu_choi, **cho}.items()):
            L.append("| %s | %s | %s |" % (ma, "từ chối" if r["trang_thai"] == TT_TU_CHOI else "chờ",
                                          _o("; ".join(r.get("ly_do") or []))))
        for t, r in sorted(tep.items()):
            L.append("| tệp #%s | %s | %s |" % (t, "từ chối" if r.get("trang_thai") == TT_TU_CHOI else "chờ",
                                               _o("; ".join(r.get("ly_do") or []))))
    else:
        L.append("Không có.")
    L += ["", "Cần bác sĩ kiểm chứng.", ""]
    ra["%s/%s.md" % (THU_MUC_VAULT, TEN_CHI_MUC)] = "\n".join(L)
    for ma, r in sorted(nhan.items()):
        ra["%s/%s.md" % (THU_MUC_VAULT, ma)] = _trang_goi(ma, r, anh, chu_de_vault, dau)
    return ra


def _trang_goi(ma: str, r: dict, anh: str, chu_de_vault: set | None, dau: dict | None = None) -> str:
    g = r.get("goi") or {}
    dc = r.get("doi_chieu") or []
    theo = {(d.get("pmid"), d.get("doi")): d for d in dc}
    L = _khung({**(dau or {}), "loai": "goi-duet", "ma_goi": ma, "chu_de": g.get("chu_de") or "", TRUONG_ANH: anh,
                "so_trich_dan": len(g.get("trich_dan") or [])})
    L += ["", "# Gói %s" % ma, "",
         "[← %s](%s) · Chủ đề: %s" % (TEN_CHI_MUC, _ma_hoa("%s.md" % TEN_CHI_MUC), _lien_chu_de(g.get("chu_de") or "", chu_de_vault)),
         "", "- **Trạng thái:** đã nhận ngày %s — ứng viên, chưa qua cổng; chưa kiểm rút bài." % (r.get("nhan_ngay") or "?"),
         "- **Mã khoảng trống:** %s" % (", ".join(_o(x) for x in g.get("ma_khoang_trong") or []) or "—"),
         "- **Mã vấn đề:** %s" % (", ".join(_o(x) for x in g.get("ma_van_de") or []) or "—")]
    if g.get("nguon"):
        L.append("- **Kênh gửi:** %s" % _o(g["nguon"]))
    if g.get("ghi_chu"):
        L += ["", "## Ghi chú của gói (chưa thẩm định)", ""]
        L += ["> %s" % _o(x) if x.strip() else ">" for x in g["ghi_chu"].split("\n")]
    L += ["", "## Trích dẫn (%d)" % len(g.get("trich_dan") or []), "",
          "| # | Định danh | EndNote (chạy khô) | Obsidian | Đối chiếu | Ghi chú của gói |", "|---|---|---|---|---|---|"]
    for i, t in enumerate(g.get("trich_dan") or [], 1):
        d = theo.get((t.get("pmid"), t.get("doi"))) or {}
        L.append("| %d | %s | %s | %s | %s | %s |" % (
            i, _lien_dinh_danh(t), NHAN_EN.get(d.get("endnote"), "chưa đo"), _lien_ho_so(d, t),
            NHAN_TT.get(d.get("trang_thai"), "chưa đo"), _o(t.get("ghi_chu") or "") or "—"))
    L += ["", "Rút bài: CHƯA KIỂM — công cụ nhận gói không tra rút bài; trước khi dùng, chạy kiểm rút bài cho từng định danh.",
          "", "Cần bác sĩ kiểm chứng.", ""]
    return "\n".join(L)


# ───────────────────────────── giao dịch ─────────────────────────────
def lay_khoa_luot(tep: Path | None = None, bay_gio: float | None = None) -> bool:
    """Khoá MỘT lượt nhận (ngoài OneDrive). Khoá cũ quá HAN_KHOA_GIAY coi như lượt chết."""
    tep = Path(tep) if tep else THU_MUC_KHOA / "hop-thu-duet.khoa"
    bay_gio = time.time() if bay_gio is None else bay_gio
    tep.parent.mkdir(parents=True, exist_ok=True)
    try:
        if tep.exists() and bay_gio - tep.stat().st_mtime > HAN_KHOA_GIAY:
            tep.unlink()
        fd = os.open(str(tep), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    except OSError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(str(os.getpid()))
    return True


def nha_khoa_luot(tep: Path | None = None) -> None:
    try:
        (Path(tep) if tep else THU_MUC_KHOA / "hop-thu-duet.khoa").unlink()
    except OSError:
        pass


def chay_vault_that(goc: Path, duong_so_tam: Path, ap_dung: bool) -> int:
    """Gọi `xuat_obsidian.py` đúng MỘT lần với sổ tạm (biến `EBM_HOP_THU_DUET_SO`). Trả mã thoát của nó."""
    env = dict(os.environ)
    env[BIEN_CO] = "1"
    env[BIEN_SO] = str(duong_so_tam)
    lenh = [sys.executable, "-B", str(Path(__file__).with_name("xuat_obsidian.py")), "--goc-du-lieu", str(goc)] + (
        ["--ap-dung"] if ap_dung else [])
    try:
        return subprocess.run(lenh, env=env, timeout=3600, encoding="utf-8", errors="replace").returncode
    except (OSError, subprocess.SubprocessError) as e:
        print("✗ Không chạy được xuat_obsidian.py: %s" % type(e).__name__, file=sys.stderr)
        return 3


def mot_luot(goc: Path, *, ap_dung: bool, hom_nay: dt.date, nc: dict, vault_nguon: set | None, tra_pm, tra_cr,
             kiem_khoa, doc_en, chay_vault, env: dict | None = None) -> dict:
    """MỘT GIAO DỊCH (①→⑥). Mọi giác quan tiêm vào được (test). Trả {"ma", "ket", "so", "loi"}; chỉ ghi sổ khi `ap_dung` và bước
    vault trả 0."""
    hop_thu = duong_hop_thu(goc, env)
    vao, loi = doc_hop_thu(hop_thu)
    if loi:
        return {"ma": 2, "ket": [], "so": None, "loi": loi}
    p_so = Path(goc) / "state" / TEN_SO
    so_cu, loi_so = doc_so(p_so)
    if loi_so:
        return {"ma": 2, "ket": [], "so": None, "loi": "%s — không ghi đè sổ hỏng (sửa tay hoặc dời đi rồi chạy lại)" % loi_so}
    ket = [kiem_goi(v["du_lieu"], nc, v["tep"]) if not v["loi"] else _kq(TT_TU_CHOI, [v["loi"]], tep=v["tep"]) for v in vao]
    for k in ket:
        if k["ma_goi"] is None:
            k["theo_tep"] = True
    xet_trung(ket, so_cu)
    xac_minh(ket, tra_pm, tra_cr)
    ly_khoa = kiem_khoa()
    if ly_khoa:
        return {"ma": 2, "ket": ket, "so": None, "loi": ly_khoa}
    goi_nhan = {ma: r["goi"] for ma, r in ((so_cu or {}).get("goi") or {}).items() if r.get("trang_thai") == TT_NHAN}
    for k in ket:
        if k["trang_thai"] == TT_NHAN and not k.get("bo_qua"):
            goi_nhan[k["ma_goi"]] = k["goi"] if not k.get("cu") else goi_nhan.get(k["ma_goi"], k["goi"])
    ids = sorted({i for g in goi_nhan.values() for t in g["trich_dan"] for i in ids_trich(t)})
    kh = ke_hoach_endnote(ids, doc_en)
    dc = doi_chieu(goi_nhan, kh, vault_nguon)
    so = dung_so(ket, so_cu, kh, dc, hom_nay)
    co_van_de = any(k["trang_thai"] in (TT_TU_CHOI, TT_CHO) and not k.get("bo_qua") for k in ket)
    if chay_vault is None:
        return {"ma": 1 if co_van_de else 0, "ket": ket, "so": so, "loi": ""}
    if ap_dung:
        p_so.parent.mkdir(parents=True, exist_ok=True)
        tam = p_so.with_name(".%s.giao-dich-%d" % (p_so.name, os.getpid()))
        ghi_nguyen_tu(tam, so)
        try:
            rc = chay_vault(tam, True)
            if rc != 0:
                return {"ma": 3, "ket": ket, "so": so, "loi": "bước vault trả mã %s — sổ KHÔNG đổi" % rc}
            os.replace(tam, p_so)
        finally:
            if tam.exists():
                tam.unlink()
    else:
        thu_muc_tam = Path(tempfile.mkdtemp(prefix="ebm-hop-thu-duet-"))
        try:
            tam = thu_muc_tam / TEN_SO
            ghi_nguyen_tu(tam, so)
            rc = chay_vault(tam, False)
            if rc != 0:
                return {"ma": 3, "ket": ket, "so": so, "loi": "bước vault (chạy khô) trả mã %s" % rc}
        finally:
            shutil.rmtree(thu_muc_tam, ignore_errors=True)
    return {"ma": 1 if co_van_de else 0, "ket": ket, "so": so, "loi": ""}


def in_ket_qua(kq: dict, ap_dung: bool, ra=print) -> None:
    ket = [k for k in kq["ket"] if not k.get("bo_qua")]
    dem: dict = {}
    for k in ket:
        tt = "da_nhan_truoc" if k.get("cu") else k["trang_thai"]
        dem[tt] = dem.get(tt, 0) + 1
    nhan = {"da_nhan": "nhận mới", "da_nhan_truoc": "đã nhận trước (bỏ qua)", "tu_choi": "từ chối", "cho": "chờ"}
    ra("%s · %s" % ("GHI THẬT" if ap_dung else "CHẠY KHÔ", "%d gói trong hòm thư: %s" % (
        len(ket), " · ".join("%d %s" % (n, nhan.get(t, t)) for t, n in sorted(dem.items()))) if ket
        else "hòm thư trống (chưa có thư mục hoặc 0 tệp .json)"))
    for k in ket:
        if k["trang_thai"] in (TT_TU_CHOI, TT_CHO):
            ra("  %s %s: %s" % ("✗" if k["trang_thai"] == TT_TU_CHOI else "⏳", k["ma_goi"] or "tệp #%s" % k["tep"],
                                 "; ".join(k["ly_do"])))
    so = kq.get("so")
    if so:
        dc = [d for r in so["goi"].values() if r.get("trang_thai") == TT_NHAN for d in r.get("doi_chieu") or []]
        ra("Đối chiếu ba nơi (%d trích dẫn của gói đã nhận): %s" % (len(dc), " · ".join(
            "%d %s" % (n, NHAN_TT.get(t, t)) for t, n in sorted(_dem(dc, "trang_thai").items())) or "—"))
        if not so["endnote"]["do_duoc"]:
            ra("⚪ EndNote không đo được: %s" % so["endnote"]["ly_do"])
        ra("Sổ: vân tay %s%s" % (so["van_tay"], "" if ap_dung else " (chạy khô — không ghi)"))
    if kq.get("loi"):
        ra("🔴 %s" % kq["loi"])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Nhận hòm thư Claude Duet (xem docstring).")
    ap.add_argument("--ap-dung", action="store_true", help="ghi sổ + sinh lại vault một lần (mặc định chạy khô)")
    ap.add_argument("--goc-du-lieu", default=None, help="thư mục gốc dữ liệu (mặc định như xuat_obsidian.py)")
    ap.add_argument("--vault", default=None, help="thư mục vault (mặc định như xuat_obsidian.py)")
    ap.add_argument("--khong-mang", action="store_true", help="không gọi PubMed/Crossref")
    ap.add_argument("--khong-vault", action="store_true", help="bỏ bước sinh vault (chỉ khi chạy khô)")
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    try:
        a = ap.parse_args(argv)
    except SystemExit:
        return 4
    if a.ap_dung and a.khong_vault:
        print("✗ --khong-vault chỉ dùng khi chạy khô (giao dịch ghi thật luôn sinh lại vault một lần).", file=sys.stderr)
        return 4
    b, loi_co = bat()
    if loi_co:
        print("🔴 %s" % loi_co, file=sys.stderr)
        return 2
    if not b:
        print("Cờ %s TẮT — không làm gì (bật: biến môi trường %s=1 hoặc khoá \"%s\": true trong ~/.ebm-obsidian-vault.json)."
              % (BIEN_CO, BIEN_CO, KHOA_KHAI))
        return 0
    X = _nap("_x_hop_thu_duet", "xuat_obsidian.py")
    goc = X.goc_du_lieu(a.goc_du_lieu)
    vault = Path(a.vault).expanduser() if a.vault else X.vault_mac_dinh()
    try:
        mf = X.doc_manifest(vault)
    except Exception:  # noqa: BLE001
        mf = None
    tep_vault = list((mf or {}).get("tep") or {})
    chu_de_vault = {Path(r).stem for r in tep_vault if r.startswith(X.THU_MUC_CHU_DE + "/")} if mf else None
    vault_nguon = {Path(r).stem: Path(r).stem for r in tep_vault if r.startswith(X.THU_MUC_BANG_CHUNG + "/")} if mf else None
    if vault_nguon is not None:
        vault_nguon.update(X.ho_so_da_gop(mf))
    so_kt = None
    try:
        so_kt = json.loads((Path(goc) / "state" / "so-khoang-trong.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        so_kt = None
    VD = getattr(X, "VD", None)
    van_de_vault = doc_van_de_vault(vault, tep_vault if mf else None, getattr(VD, "THU_MUC", None))
    nc = ngu_canh(so_kt, chu_de_vault, van_de_vault)
    DBN = _nap("_dbn_hop_thu_duet", "doi_chieu_ba_noi.py")
    sk = _nap("_sk_hop_thu_duet", "endnote_suc_khoe.py")
    gt = _nap("_gt_hop_thu_duet", "gan_tag_endnote.py")
    try:
        thu_vien = sk.thu_vien_cau_hinh()
    except Exception:  # noqa: BLE001
        thu_vien = None
    try:
        KG = _nap("_kg_hop_thu_duet", "khoa_ghi_endnote.py") if thu_vien else None
    except Exception:  # noqa: BLE001
        KG = None
    if not lay_khoa_luot():
        print("🔴 Một lượt nhận hòm thư khác đang chạy — thử lại sau.", file=sys.stderr)
        return 2
    try:
        kq = mot_luot(goc, ap_dung=a.ap_dung, hom_nay=dt.date.today(), nc=nc, vault_nguon=vault_nguon,
                      tra_pm=khong_mang if a.khong_mang else tra_pubmed, tra_cr=khong_mang if a.khong_mang else tra_crossref,
                      kiem_khoa=lambda: kiem_khoa_endnote(KG, thu_vien),
                      doc_en=lambda ids: doc_endnote_theo_khoa(ids, lambda tran: DBN.doc_endnote(thu_vien, tran, sk, gt)),
                      chay_vault=None if a.khong_vault else (lambda p, ad: chay_vault_that(goc, p, ad)))
    finally:
        nha_khoa_luot()
    if a.json:
        print(json.dumps({"ma": kq["ma"], "loi": kq["loi"], "so": kq["so"],
                          "ket": [{k: v for k, v in x.items() if k in ("trang_thai", "ly_do", "ma_goi", "tep", "cu", "bo_qua")}
                                  for x in kq["ket"]]}, ensure_ascii=False, indent=1))
    else:
        in_ket_qua(kq, a.ap_dung)
        print("Cần bác sĩ kiểm chứng.")
    return kq["ma"]


if __name__ == "__main__":
    sys.exit(main())
