#!/usr/bin/env python3
"""Bộ kiểm TUÂN THỦ chuẩn trình bày TOÀN HỆ — quét mọi kênh, không vá từng chỗ.

Vì sao (bác sĩ 06/12/2026, nguyên văn): «…hãy kiểm tra toàn bộ vấn đề trình bày của cả hệ thống,đảm bảo đã được xây dựng đúng chuẩn
chứ không thể đi tìm và sửa từng vấn đề nhỏ nhặt được». Nguồn chuẩn duy nhất: `sync/skills/cap-nhat-chung-cu-y-khoa/tools/
trinh_bay_chuan.py` (bản JS: khối EBM-TRINH-BAY-CHUAN). Công cụ này KHÔNG sửa gì; nó trả lời «kênh nào đã đúng chuẩn, kênh nào chưa».

Kênh và phép đo:
  template    4 template trong git + 4 bản ngoài git: khối JS/CSS trùng nguồn (áp lại khối không đổi gì).
  dashboard   EBM-Dashboards/WebDashboard_*.html (bản hiện hành của mỗi chủ đề): khối JS/CSS trùng nguồn — lệch nghĩa là chưa áp vỏ.
  cong_cu     bản chạy ngoài git của trinh_bay_chuan.py (EBM-Dashboards/tools, EBM_MASTER/skill_assets) trùng byte nguồn.
  bo_nam      sản phẩm phái sinh của dashboard hiện hành (Word .docx, HTML tài liệu chi tiết, bản đọc, Markdown): chữ đã chuẩn —
              mỗi dòng chữ (Word, HTML) là ĐIỂM BẤT ĐỘNG của chuẩn (áp lần nữa không đổi gì: không còn CHỮ HOA nhấn mạnh) và
              không còn ngày ISO «2026-12-06», không còn số mũ viết dính («× 109/L», «kg/m2», «I2 = 45%») trong chữ hiển thị; tệp
              Markdown là điểm bất động của cửa ra `chuan_hoa_md`.
  obsidian    ghi chú do hệ sinh trong vault (frontmatter `ebm_sinh_tu_dong: true`): cùng phép đo như bo_nam.
  notebooklm  bản chạy `EBM_MASTER/tools/notebooklm_export.py` trùng nguồn git `sync/ebm-master-tools/` (06/12/2026) + mọi tệp
              `EBM_MASTER/NOTEBOOKLM_SOURCES/*.md` là điểm bất động của cửa ra `chuan_hoa_md`.
Kênh vắng trên máy (Cloud, chưa cài vault…) ⇒ ⚪ CHƯA ĐO — không bao giờ tính là đạt.

Dùng:  python3 tools/kiem_chuan_trinh_bay.py [--kenh template,dashboard,cong_cu,bo_nam,obsidian,notebooklm] [--json] [--vi-du N]
Mã thoát: 0 = mọi kênh đo được đều đạt · 1 = có vi phạm · 2 = lỗi vận hành. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import zipfile
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_TOOLS = ROOT / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools"
DASH = ROOT / "EBM-Dashboards"
DERIV = DASH / "derivatives"
CAC_KENH = ("template", "dashboard", "cong_cu", "bo_nam", "obsidian", "notebooklm")
NLM_NGUON = ROOT / "sync" / "ebm-master-tools" / "notebooklm_export.py"
NLM_CHAY = ROOT / "EBM_MASTER" / "tools" / "notebooklm_export.py"
NLM_RA = ROOT / "EBM_MASTER" / "NOTEBOOKLM_SOURCES"
NLM_DASH = ROOT / "EBM_MASTER" / "WEB_DASHBOARDS"     # thư mục dashboard bộ xuất NotebookLM đọc (--src mặc định)


def _nap(ten: str, duong: Path):
    spec = importlib.util.spec_from_file_location(ten, str(duong))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


TBC = _nap("trinh_bay_chuan_kiem", SKILL_TOOLS / "trinh_bay_chuan.py")
DB = _nap("dong_bo_khoi_trinh_bay_kiem", ROOT / "tools" / "dong_bo_khoi_trinh_bay.py")
# Mẫu ngày ISO của BỘ KIỂM cố ý RỘNG hơn mẫu đổi của nguồn chuẩn (chỉ loại số dính liền): kiểm độc lập, bắt được cả ngày mà
# bộ đổi bỏ sót (06/12/2026 bắt được «Kiểm 2026-11-06:» khi bộ đổi chưa nhận dấu hai chấm).
RE_ISO = re.compile(r"(?<![\w/.-])20\d\d-[01]\d-[0-3]\d(?!\d|-\d)")
# Số mũ viết dính (bác sĩ 27/12/2026: «số chú thích hoặc số mũ đôi phải đúng chuẩn định dạng»): mẫu riêng của bộ kiểm, không dùng bảng
# `KY_HIEU` của bộ đổi, để một lỗ hổng trong bảng không làm bộ kiểm im theo.
RE_THIEU_MU = re.compile(r"[0-9A-Za-z)]\^[-−(]?[0-9]|[×x]\s?10[-−–][1-9](?![0-9%])|[×x]\s?10(?:[5-9]|1[0-2])\s?/|(?<![A-Za-z0-9])(?:kg/|[0-9.,]+\s?)"
                         r"(?:mm|cm|m)[23](?![\w.])|/(?:mm3|m2|cm2)(?![\w.])|(?<![\w.-])I2\s?(?:=|[0-9]{1,3}\s?%)|(?<![\w.,-])(?:18F-FDG|99mTc|1[23]1I)(?!\w)|</?sup>")


def _ten(p: Path) -> str:
    """Đường dẫn để in: tương đối gốc repo khi được, dạng POSIX (đọc giống nhau trên Mac lẫn Windows)."""
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def _ket(ten: str) -> dict:
    return {"kenh": ten, "dat": 0, "vi_pham": 0, "chua_do": 0, "vi_du": []}


def _ghi(k: dict, ok: bool, vi_du: str, toi_da: int) -> None:
    k["dat" if ok else "vi_pham"] += 1
    if not ok and len(k["vi_du"]) < toi_da:
        k["vi_du"].append(vi_du)


def dashboard_hien_hanh() -> list:
    """Bản mới nhất của mỗi chủ đề (nhóm theo tên bỏ hậu tố _YYYYMMDD)."""
    nhom: dict = {}
    for p in sorted(DASH.glob("WebDashboard_*.html")):
        m = re.match(r"(WebDashboard_.+?)_(\d{8})\.html$", p.name)
        nhom.setdefault(m.group(1) if m else p.stem, []).append(p)
    return [sorted(v)[-1] for v in nhom.values()]


def _khoi_dung(html: str, js: str, css: str) -> bool:
    try:
        return DB.ap_khoi(html, js, css) == html
    except ValueError:
        return False


def kiem_template(toi_da: int) -> dict:
    k = _ket("template")
    js, css = DB.JS.read_text(encoding="utf-8"), DB.CSS.read_text(encoding="utf-8")
    for p in DB.TRONG_GIT + DB.NGOAI_GIT:
        if not p.is_file():
            k["chua_do"] += 1
            continue
        _ghi(k, _khoi_dung(p.read_text(encoding="utf-8"), js, css), _ten(p), toi_da)
    return k


def kiem_dashboard(toi_da: int) -> dict:
    k = _ket("dashboard")
    if not DASH.is_dir():
        k["chua_do"] += 1
        return k
    js, css = DB.JS.read_text(encoding="utf-8"), DB.CSS.read_text(encoding="utf-8")
    for p in dashboard_hien_hanh():
        for q in (p, NLM_DASH / p.name):             # trang trung tâm mở bản sao ở WEB_DASHBOARDS, không mở bản ở EBM-Dashboards
            if q.is_file():
                _ghi(k, _khoi_dung(q.read_text(encoding="utf-8"), js, css), "%s/%s" % (q.parent.name, q.name), toi_da)
    return k


def kiem_cong_cu(toi_da: int) -> dict:
    k = _ket("cong_cu")
    goc = (SKILL_TOOLS / "trinh_bay_chuan.py").read_bytes()
    for d in (DASH / "tools", ROOT / "EBM_MASTER" / "skill_assets"):
        p = d / "trinh_bay_chuan.py"
        if not d.is_dir():
            k["chua_do"] += 1
            continue
        _ghi(k, p.is_file() and p.read_bytes() == goc, _ten(p) + (" (lệch)" if p.is_file() else " (thiếu)"),
             toi_da)
    return k


# ───────────────────────────── chữ hiển thị ─────────────────────────────
def _dong_html(s: str) -> list:
    s = re.sub(r"(?is)<(script|style|code|pre)\b.*?</\1>", " ", s)
    # Xuống dòng TRONG mã HTML là khoảng trắng, không phải ngắt dòng hiển thị (pandoc gói dòng ở cột 72): «[CẦN\nXÁC NHẬN…]» là MỘT
    # nhãn — tách theo dòng mã từng cắt đôi nhãn ⇒ báo «CHỮ HOA còn sót» giả (06/12/2026). Chỉ thẻ khối mới ngắt dòng.
    s = re.sub(r"\s*\n\s*", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</(p|li|div|h\d|tr|td|th)>", "\n", s)
    return [unescape(x).strip() for x in re.sub(r"<[^>]+>", " ", s).splitlines()]


def _dong_docx(p: Path) -> list:
    with zipfile.ZipFile(p) as z:
        x = z.read("word/document.xml").decode("utf-8", "replace")
    ra = []
    for para in re.findall(r"(?s)<w:p[ >].*?</w:p>", x):
        ra.append(unescape("".join(re.findall(r"<w:t(?: [^>]*)?>(.*?)</w:t>", para))))
    return ra


def _loi_so_mu(x: str) -> str:
    """Số mũ còn viết dính trong một dòng chữ ('' = không). Địa chỉ trang, DOI, mã nội dòng, câu trích nói về chính lỗi này: không chấm."""
    for i, phan in enumerate(TBC._RX_GIU.split(x)):
        m = None if i % 2 else RE_THIEU_MU.search(phan)
        if m:
            return "số mũ viết dính: «%s»" % phan[max(0, m.start() - 40):m.end() + 20].strip()
    y = TBC.chuan_ky_hieu(x)
    k = next((i for i, (a, b) in enumerate(zip(x, y)) if a != b), 0)
    return "số mũ viết dính: «%s»" % x[max(0, k - 40):k + 20].strip() if y != x else ""


def _loi_md(s: str) -> str:
    """Markdown: tài liệu phải là ĐIỂM BẤT ĐỘNG của cửa ra chung `TBC.chuan_hoa_md` (áp lần nữa không đổi gì — không còn CHỮ HOA
    nhấn mạnh, ngày ISO trong chữ hiển thị, chữ liên kết viết hoa). '' = đạt; ngược lại là dòng đầu tiên còn lệch."""
    moi = TBC.chuan_hoa_md(s)
    if moi != s:
        for a, b in zip(s.split("\n"), moi.split("\n")):
            if a != b:
                return "chưa qua cửa ra chuẩn: «%s» ⇒ «%s»" % (a.strip()[:90], b.strip()[:90])
        return "chưa qua cửa ra chuẩn"
    # Phép đo ĐỘC LẬP với cửa ra: ngày ISO (mẫu rộng của bộ kiểm) trong chữ hiển thị — ngoài frontmatter, khối rào, vùng bảo vệ, trích dẫn.
    than = s
    if than.startswith("---\n"):
        j = than.find("\n---", 4)
        than = than[j + 4:] if j > 0 else than
    than = re.sub(r"(?ms)^[ >]*(```|~~~).*?^[ >]*\1", " ", than)
    for dong in than.split("\n"):
        x = dong
        for a, b in reversed(TBC._vung_trich_dan(x)):
            x = x[:a] + " " + x[b:]
        x = TBC._RE_BAO_VE_MD.sub(" ", x)
        m = RE_ISO.search(x)
        if m:
            return "ngày ISO trong chữ hiển thị: «%s»" % x[max(0, m.start() - 40):m.end() + 20].strip()
        loi = _loi_so_mu(x)
        if loi:
            return loi
    return ""


def _loi_dong(dong: list) -> str:
    """Vi phạm đầu tiên trong các dòng chữ ('' = đạt)."""
    for x in dong:
        x = re.sub(r"\s+", " ", x).strip()
        if not x or TBC._RE_TRICH_DAN.search(x):
            continue                                     # dòng trống · trích dẫn tài liệu tham khảo (nguyên văn thư mục)
        m = RE_ISO.search(x)
        if m:
            return "ngày ISO trong chữ hiển thị: «%s»" % x[max(0, m.start() - 40):m.end() + 20]
        loi = _loi_so_mu(x)
        if loi:
            return loi
        if TBC.van_ban_thuong(x) != x:
            return "CHỮ HOA nhấn mạnh còn sót: «%s»" % x[:110]
    return ""


def _tien_to_phai_sinh(dash: Path, tat_ca: set) -> str:
    phan = dash.stem.split("_")
    for i in range(1, len(phan)):
        tt = "_".join(phan[i:])
        if any(t.startswith(tt + "_") for t in tat_ca):
            return tt
    return ""


def tep_phai_sinh(dash: Path, tat_ca: set) -> list:
    """Mọi tệp phái sinh của MỘT dashboard: (a) bộ năm mang TÊN ĐẦY ĐỦ «<stem>_ban-doc.html», «<stem>_TaiLieuChiTiet.docx|html»,
    «<stem>_toan-van.md»; (b) Markdown của `make_derivatives` mang tiền tố ngắn «<chủ đề>_<ngày>_…». Trước 06/12/2026 bộ kiểm chỉ
    tìm (b) — tiền tố bắt đầu từ phần thứ hai của tên — nên CHÍNH bộ năm không được đo (xanh giả trên kênh quan trọng nhất)."""
    ten = sorted(t for t in tat_ca if t.startswith(dash.stem + "_"))
    tt = _tien_to_phai_sinh(dash, tat_ca)
    if tt:
        ten += sorted(t for t in tat_ca if t.startswith(tt + "_") and t not in ten)
    return ten


def kiem_bo_nam(toi_da: int) -> dict:
    k = _ket("bo_nam")
    if not DERIV.is_dir():
        k["chua_do"] += 1
        return k
    tat_ca = {p.name for p in DERIV.iterdir() if p.is_file()}
    for dash in dashboard_hien_hanh():
        cac_tep = tep_phai_sinh(dash, tat_ca)
        if not cac_tep:
            k["chua_do"] += 1
            continue
        for ten in cac_tep:
            p = DERIV / ten
            try:
                if ten.endswith(".docx"):
                    dong = _dong_docx(p)
                elif ten.endswith(".html"):
                    dong = _dong_html(p.read_text(encoding="utf-8", errors="replace"))
                elif ten.endswith(".md"):
                    dong = None
                    loi = _loi_md(p.read_text(encoding="utf-8", errors="replace"))
                else:
                    continue
            except (OSError, KeyError, zipfile.BadZipFile) as e:
                _ghi(k, False, "%s: không đọc được (%s)" % (ten, e), toi_da)
                continue
            if dong is not None:
                loi = _loi_dong(dong)
            _ghi(k, not loi, "%s — %s" % (ten, loi), toi_da)
    return k


def _vault() -> Path | None:
    cau_hinh = Path.home() / ".ebm-obsidian-vault.json"
    try:
        v = Path(json.loads(cau_hinh.read_text(encoding="utf-8"))["vault"])
    except (OSError, ValueError, KeyError, TypeError):
        v = Path.home() / "Obsidian-EBM"
    return v if v.is_dir() else None


def kiem_obsidian(toi_da: int) -> dict:
    k = _ket("obsidian")
    v = _vault()
    if v is None:
        k["chua_do"] += 1
        return k
    for p in sorted(v.rglob("*.md")):
        if any(x.startswith(".") for x in p.relative_to(v).parts):
            continue
        try:
            s = p.read_text(encoding="utf-8")
        except OSError:
            continue
        if not s.startswith("---\n") or "\nebm_sinh_tu_dong: true" not in s[:s.find("\n---", 4) + 1]:
            continue                                 # ghi chú của bác sĩ — không đụng, không chấm
        loi = _loi_md(s)
        _ghi(k, not loi, "%s — %s" % (p.relative_to(v).as_posix(), loi), toi_da)
    return k


def kiem_notebooklm(toi_da: int) -> dict:
    """Kênh NotebookLM: bản chạy trùng nguồn git (so nội dung chuẩn hoá CRLF→LF, bỏ khoảng trắng cuối) + mỗi tệp nguồn .md đã qua
    cửa ra Markdown chung. Thư mục bản chạy vắng (Cloud, bản sao trần) ⇒ ⚪ CHƯA ĐO."""
    k = _ket("notebooklm")
    if not NLM_CHAY.parent.is_dir():
        k["chua_do"] += 1
        return k
    def _chuan(b: bytes) -> bytes:
        return b.replace(b"\r\n", b"\n").rstrip()
    try:
        trung = NLM_CHAY.is_file() and _chuan(NLM_CHAY.read_bytes()) == _chuan(NLM_NGUON.read_bytes())
    except OSError:
        trung = False
    _ghi(k, trung, "%s lệch nguồn %s — chạy python3 tools/dong_bo_cong_cu_hub.py --ap-dung" % (_ten(NLM_CHAY), _ten(NLM_NGUON)),
         toi_da)
    for p in sorted(NLM_RA.glob("*.md")) if NLM_RA.is_dir() else []:
        try:
            s = p.read_text(encoding="utf-8")
        except OSError:
            continue
        loi = _loi_md(s)
        _ghi(k, not loi, "%s — %s" % (_ten(p), loi), toi_da)
    # Tệp MỒ CÔI (dashboard nguồn đã thay/gỡ): đúng luật slug + mồ côi CỦA BỘ XUẤT (nạp nguồn git — không chép luật sang đây).
    # Kéo cả thư mục vào NotebookLM sẽ nạp nhầm chứng cứ đã bị bản mới thay (bác sĩ 06/12/2026: «…còn sót của dashboard cũ dọn đi»).
    dash = sorted(NLM_DASH.glob("WebDashboard_*.html")) if NLM_DASH.is_dir() else []
    if NLM_RA.is_dir() and dash:
        try:
            nx = _nap("notebooklm_export_kiem", NLM_NGUON)
            for x in nx.tep_mo_coi({nx.slug_of(str(d)) for d in dash}, out_dir=str(NLM_RA)):
                _ghi(k, False, "%s — tệp MỒ CÔI (không còn dashboard nguồn) — chạy python3 EBM_MASTER/tools/notebooklm_export.py "
                     "--don-mo-coi (dời sang lưu trữ, không xoá)" % _ten(Path(x)), toi_da)
        except Exception as e:  # noqa: BLE001 — không nạp được bộ xuất ⇒ chưa đo mồ côi, KHÔNG coi là đạt
            k["chua_do"] += 1
            k["vi_du"].append("chưa đo tệp mồ côi: không nạp được %s (%s)" % (_ten(NLM_NGUON), type(e).__name__))
    return k


KIEM = {"template": kiem_template, "dashboard": kiem_dashboard, "cong_cu": kiem_cong_cu, "bo_nam": kiem_bo_nam,
        "obsidian": kiem_obsidian, "notebooklm": kiem_notebooklm}


CACH_SUA = {"template": "python3 tools/dong_bo_khoi_trinh_bay.py --ap-dung",
            "dashboard": "python3 tools/dong_bo_khoi_trinh_bay.py --dashboard --ap-dung"}


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--kenh", default=",".join(CAC_KENH), help="danh sách kênh, cách nhau bởi dấu phẩy")
    a.add_argument("--json", action="store_true", help="in JSON")
    a.add_argument("--vi-du", type=int, default=5, help="số ví dụ vi phạm in ra mỗi kênh")
    ns = a.parse_args(argv)
    kenh = [x.strip() for x in ns.kenh.split(",") if x.strip()]
    la = [x for x in kenh if x not in KIEM]
    if la:
        print("kênh không biết: %s (có: %s)" % (", ".join(la), ", ".join(CAC_KENH)), file=sys.stderr)
        return 2
    ket = [KIEM[x](ns.vi_du) for x in kenh]
    if ns.json:
        print(json.dumps({"phien_ban_chuan": TBC.PHIEN_BAN, "kenh": ket}, ensure_ascii=False, indent=1))
    else:
        print("Chuẩn trình bày v%s — bộ kiểm tuân thủ toàn hệ" % TBC.PHIEN_BAN)
        for k in ket:
            dau = "🔴" if k["vi_pham"] else ("⚪" if not k["dat"] else "✅")
            print("%s %-10s đạt %d · vi phạm %d · chưa đo %d" % (dau, k["kenh"], k["dat"], k["vi_pham"], k["chua_do"]))
            for x in k["vi_du"]:
                print("     · " + x)
            if k["vi_pham"] and k["kenh"] in CACH_SUA:
                print("     → sửa bằng: " + CACH_SUA[k["kenh"]])
        print("⚪ = chưa đo được (kênh vắng trên máy) — KHÔNG phải đạt.")
    return 1 if any(k["vi_pham"] for k in ket) else 0


if __name__ == "__main__":
    raise SystemExit(main())
