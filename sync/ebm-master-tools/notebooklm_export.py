#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
notebooklm_export.py — Sinh BỘ NGUỒN cho NotebookLM từ các Web Dashboard EBM.

NotebookLM KHÔNG nhận file HTML. Tool này bóc khối hằng số `DATA` (meta·pico·summary·
etd·items[]) trong mỗi dashboard rồi xuất ra Markdown TRUNG THÀNH, ĐỦ TRÍCH DẪN
(PMID/DOI · GRADE · hiệu số · EtD · disclaimer) — định dạng text máy đọc–trích được,
lý tưởng cho một công cụ RAG như NotebookLM.

Đầu ra (CHỈ ở máy — KHÔNG đẩy lên đâu cả):
  EBM_MASTER/NOTEBOOKLM_SOURCES/<slug>.md      — 1 file/chủ đề (faithful)
  EBM_MASTER/NOTEBOOKLM_SOURCES/manifest.json  — theo dõi content_hash (biết file nào mới/đổi).

Bác sĩ KÉO-THẢ thẳng các file .md vào NotebookLM (Add source) — không qua Google Drive, không OAuth.

TÍCH LUỸ (idempotent): chạy lại chỉ ghi đè .md đã đổi; dashboard giả/mẫu bị loại tự động.

Cách dùng (trong EBM_MASTER/):
    python3 tools/notebooklm_export.py              # sinh tất cả + cập nhật manifest

LIÊM CHÍNH: trích đúng nguồn; giữ nguyên GRADE (na nếu không phân hạng); KHÔNG PII;
mỗi file kèm "Cần bác sĩ kiểm chứng".

TRÌNH BÀY (06/12/2026 — bác sĩ: «phải luôn thể hiện sự đồng bộ từ hệ thống, Endnote, Obsidian…»): nguồn git là
`sync/ebm-master-tools/notebooklm_export.py`, bản chạy `EBM_MASTER/tools/` chép sang bằng `tools/dong_bo_cong_cu_hub.py`.
Mọi chữ đi qua nguồn chuẩn toàn hệ `trinh_bay_chuan.py` (BH188): tên bốn mục tóm tắt (`MUC_TOM_TAT`), khối «Kết luận thực
hành» có cấu trúc (`md_ket_luan`), thẻ mục cùng tên/thứ tự trường với dashboard · Word · Obsidian (`the_muc`), ghi chú vận
hành TÁCH sang «Việc chờ bác sĩ» / «Đối chiếu và lịch sử thẩm định» (`md_ghi_chu_muc`), ngày dd/mm/yyyy, và cửa ra Markdown
chung `chuan_hoa_md` trước khi ghi. Thiếu nguồn chuẩn ⇒ dừng (không xuất bản lệch chuẩn).
"""
import os
import re
import sys
import json
import glob
import hashlib
import argparse
import shutil
from datetime import date

# Windows: stdout mặc định cp1252 giết print() tiếng Việt — ép UTF-8 (chốt BH55/R4)
import sys as _sys_r4
for _s_r4 in (_sys_r4.stdout, _sys_r4.stderr):
    try:
        _s_r4.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))      # .../EBM_MASTER/tools
HUB = os.path.dirname(HERE)                             # .../EBM_MASTER
SRC_DIR = os.path.join(HUB, "WEB_DASHBOARDS")           # bản canonical đã đồng bộ
OUT_DIR = os.path.join(HUB, "NOTEBOOKLM_SOURCES")
MANIFEST = os.path.join(OUT_DIR, "manifest.json")
# Tệp nguồn MỒ CÔI (dashboard nguồn đã thay bằng bản mới hoặc bị gỡ) DỜI sang đây theo ngày — KHÔNG xoá hẳn (bác sĩ 06/12/2026,
# nguyên văn: «2 tệp NotebookLM còn sót của dashboard cũ dọn đi»). Để lại trong thư mục nguồn thì bác sĩ kéo-thả cả thư mục vào
# NotebookLM sẽ nạp nhầm chứng cứ đã bị bản mới thay.
LUU_TRU_MO_COI = os.path.join(HUB, "BACKUPS", "notebooklm_mo_coi")
GIU_SOAN_TAY = ("README",)          # tệp soạn tay trong thư mục nguồn — không bao giờ là mồ côi


def _nap_tbc():
    """Nguồn chuẩn trình bày toàn hệ. Hai nơi chạy (nguồn git `sync/ebm-master-tools/`, bản chạy `EBM_MASTER/tools/`) cùng gốc
    OneDrive = parents[2]; dự phòng bản chép `EBM_MASTER/skill_assets/trinh_bay_chuan.py`. Không thấy ⇒ RuntimeError."""
    import importlib.util  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415
    goc = Path(__file__).resolve().parents[2]
    for p in (goc / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "trinh_bay_chuan.py",
              goc / "EBM_MASTER" / "skill_assets" / "trinh_bay_chuan.py"):
        if p.is_file():
            sp = importlib.util.spec_from_file_location("trinh_bay_chuan_notebooklm", p)
            mod = importlib.util.module_from_spec(sp)
            sys.modules["trinh_bay_chuan_notebooklm"] = mod
            sp.loader.exec_module(mod)
            return mod
    raise RuntimeError("không thấy trinh_bay_chuan.py — kênh NotebookLM không xuất khi thiếu nguồn chuẩn trình bày")


TBC = _nap_tbc()

GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp",
         "na": "Không phân hạng", "": ""}
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc chọn lọc",
       "notyet": "Chưa đủ thay đổi", "": ""}
STRENGTH = {"strong": "Mạnh", "weak": "Yếu/có điều kiện", "conditional": "Có điều kiện", "": ""}


# ───────────────────────── Trình bóc JS object literal (thuần Python) ─────────────────────────
class JSParser:
    """Parser đệ quy cho object literal JS (tập con dùng trong DATA): object, array,
    string nháy đơn/kép có escape, số, true/false/null. Tôn trọng ranh giới chuỗi nên
    an toàn với dấu phẩy/nháy bên trong text."""

    def __init__(self, s, i=0):
        self.s = s
        self.i = i
        self.n = len(s)

    def ws(self):
        while self.i < self.n and self.s[self.i] in " \t\r\n":
            self.i += 1

    def parse(self):
        """Một giá trị, có hỗ trợ nối chuỗi JS bằng '+' (vd 'a' + 'b')."""
        val = self.parse_primary()
        self.ws()
        while self.i < self.n and self.s[self.i] == "+":
            self.i += 1
            self.ws()
            right = self.parse_primary()
            val = ("" if val is None else str(val)) + ("" if right is None else str(right))
            self.ws()
        return val

    def parse_primary(self):
        self.ws()
        c = self.s[self.i]
        if c == "{":
            return self.obj()
        if c == "[":
            return self.arr()
        if c in "\"'":
            return self.string()
        return self.literal()

    def obj(self):
        out = {}
        self.i += 1  # {
        self.ws()
        if self.s[self.i] == "}":
            self.i += 1
            return out
        while True:
            self.ws()
            # key: chuỗi có nháy hoặc identifier
            if self.s[self.i] in "\"'":
                key = self.string()
            else:
                m = re.match(r"[A-Za-z_$][\w$]*", self.s[self.i:])
                key = m.group(0)
                self.i += len(key)
            self.ws()
            assert self.s[self.i] == ":", "thiếu ':' tại %d" % self.i
            self.i += 1
            out[key] = self.parse()
            self.ws()
            c = self.s[self.i]
            if c == ",":
                self.i += 1
                self.ws()
                if self.s[self.i] == "}":   # dấu phẩy cuối
                    self.i += 1
                    return out
                continue
            if c == "}":
                self.i += 1
                return out
            raise ValueError("ký tự lạ trong object: %r tại %d" % (c, self.i))

    def arr(self):
        out = []
        self.i += 1  # [
        self.ws()
        if self.s[self.i] == "]":
            self.i += 1
            return out
        while True:
            out.append(self.parse())
            self.ws()
            c = self.s[self.i]
            if c == ",":
                self.i += 1
                self.ws()
                if self.s[self.i] == "]":
                    self.i += 1
                    return out
                continue
            if c == "]":
                self.i += 1
                return out
            raise ValueError("ký tự lạ trong array: %r tại %d" % (c, self.i))

    def string(self):
        q = self.s[self.i]
        self.i += 1
        buf = []
        while self.i < self.n:
            c = self.s[self.i]
            if c == "\\":
                nxt = self.s[self.i + 1]
                buf.append({"n": "\n", "t": "\t", "r": "\r"}.get(nxt, nxt))
                self.i += 2
                continue
            if c == q:
                self.i += 1
                return "".join(buf)
            buf.append(c)
            self.i += 1
        raise ValueError("chuỗi không đóng")

    def literal(self):
        m = re.match(r"-?\d+\.\d+|-?\d+|true|false|null", self.s[self.i:])
        if not m:
            raise ValueError("literal lạ tại %d: %r" % (self.i, self.s[self.i:self.i + 20]))
        tok = m.group(0)
        self.i += len(tok)
        if tok == "true":
            return True
        if tok == "false":
            return False
        if tok == "null":
            return None
        return float(tok) if "." in tok else int(tok)


def extract_data(html):
    """Trả về dict DATA từ HTML dashboard."""
    k = html.find("const DATA")
    if k == -1:
        raise ValueError("không thấy 'const DATA'")
    brace = html.find("{", k)
    return JSParser(html, brace).parse()


# ───────────────────────── Render Markdown ─────────────────────────
def fmt_effect(e):
    if not isinstance(e, dict):
        return ""
    meas = e.get("measure", "")
    val = e.get("hr")
    ci = e.get("ci", "")
    if val is None and not ci:
        return ""
    parts = []
    if val is not None:
        parts.append("%s = %s" % (meas or "Hiệu số", _num(val)))
    if ci:
        parts.append("(95%% CI %s)" % ci)
    return " ".join(parts)


def _num(x):
    if isinstance(x, float) and x == int(x):
        return str(int(x))
    return str(x)


def bullets(xs):
    """Danh sách gạch đầu dòng, mỗi dòng qua nguồn chuẩn (CHỮ HOA nhấn mạnh ⇒ **chữ thường in đậm**, chuẩn chữ K11)."""
    if isinstance(xs, str):
        xs = [xs]
    xs = [x for x in (xs or []) if str(x).strip()]
    return "\n".join("- " + TBC.md_nhan_manh(TBC.hoa_dau(str(x).strip())) for x in xs) if xs else "- —"


def pico_line(p):
    if not isinstance(p, dict):
        return ""
    return " · ".join("%s: %s" % (k, TBC.md_nhan_manh(p[k])) for k in ("P", "I", "C", "O") if p.get(k))


def _dong_truong(ten, chinh, dau=""):
    """MỘT trường thẻ mục — cùng khuôn với bản sao Obsidian: 1 đoạn ⇒ «- **Tên:** nội dung»; nhiều đoạn ⇒ dòng con."""
    if not chinh:
        return []
    if len(chinh) == 1:
        return ["- %s**%s:** %s" % (dau, ten, TBC.md_nhan_manh(TBC.hoa_dau(chinh[0])))]
    return ["- %s**%s:**" % (dau, ten)] + ["    - " + TBC.md_nhan_manh(TBC.hoa_dau(c)) for c in chinh]


def render(data, src_name):
    meta = data.get("meta", {}) or {}
    summ = data.get("summary", {}) or {}
    etd = data.get("etd", {}) or {}
    items = data.get("items", []) or []
    q = str(meta.get("question") or "Cập nhật chứng cứ EBM")
    upd = str(meta.get("updated") or "")

    L = ["# %s" % TBC.van_ban_thuong(TBC.tach_tieu_de(q)[0])]
    sub = []
    eb = TBC.tach_eyebrow(meta["eyebrow"])[0] if meta.get("eyebrow") else ""
    if eb:
        sub.append(TBC.van_ban_thuong(eb))
    if upd:
        sub.append("Cập nhật: %s" % TBC.ngay_vn(upd))
    L.append("*%s*" % " · ".join(sub) if sub else "")
    L.append("")
    L.append("> Nguồn: EBM Copilot — Evidence Workbench (sinh tự động cho NotebookLM). "
             "Mọi số liệu trích đúng nguồn gốc; KHÔNG PII; **Cần bác sĩ kiểm chứng**.")
    L.append("")
    pl = pico_line(meta.get("pico"))
    if pl:
        L.append("**Câu hỏi PICO** — %s" % pl)
        L.append("")

    for khoa, tieu in TBC.MUC_TOM_TAT:          # tên mục thống nhất mọi kênh
        v = summ.get(khoa)
        if not v:
            continue
        L.extend(["## " + tieu, ""])
        if khoa == "conclusion" and isinstance(v, str):
            L.extend(TBC.md_ket_luan(v, q, str(meta.get("eyebrow") or ""), None, "###"))
        else:
            L.extend([bullets(v), ""])

    if items:
        L.append("## Bằng chứng chi tiết")
        L.append("")
        for idx, it in enumerate(items, 1):
            L.append("### %d. %s" % (idx, TBC.md_nhan_manh(it.get("title") or "(không tiêu đề)")))
            the = TBC.the_muc(it)              # thẻ mục chuẩn — cùng tên/thứ tự trường với dashboard, Word, Obsidian
            chinh = {k: c for k, _, c in the["truong"]}
            src = ", ".join(filter(None, [str(it.get("source", "") or ""), str(it.get("org", "") or ""),
                                          str(it.get("dateVersion", "") or "")]))
            if src:
                L.append("- **Nguồn:** %s" % TBC.van_ban_thuong(src))
            ids = " · ".join(filter(None, [
                "PMID %s" % it["pmid"] if it.get("pmid") else "",
                "DOI %s" % it["doi"] if it.get("doi") else "",
            ]))
            if ids:
                L.append("- **Định danh:** %s" % ids)
            if it.get("design"):
                L.append("- **Thiết kế:** %s" % TBC.van_ban_thuong(str(it["design"])))
            if it.get("population"):
                L.append("- **Quần thể:** %s" % TBC.md_nhan_manh(it["population"]))
            gd = " · ".join(filter(None, [
                "GRADE: %s" % GRADE.get(it.get("gradeLevel", ""), it.get("gradeLevel", "")) if it.get("gradeLevel") else "",
                "Quyết định: %s" % DEC.get(it.get("decision", ""), it.get("decision", "")) if it.get("decision") else "",
            ]))
            if gd:
                L.append("- %s" % gd)
            eff = fmt_effect(it.get("effect"))
            if eff:
                L.append("- **Hiệu số:** %s" % eff)
            for khoa, _ in TBC.THE_MUC:
                L.extend(_dong_truong(TBC.ten_truong(khoa, it), chinh.get(khoa), "⚠️ " if khoa in ("safety", "flag") else ""))
            for r in it.get("references") or []:
                L.append("- *Tài liệu:* %s" % r)
            if the["cho_bac_si"] or the["doi_chieu"]:
                L.append("")
                L.extend(TBC.md_ghi_chu_muc(the, None, "####"))
            L.append("")

    if etd:
        L.append("## Evidence-to-Decision (GRADE EtD)")
        emap = [("problem", "Vấn đề"), ("desirable", "Lợi ích mong muốn"),
                ("undesirable", "Tác hại/bất lợi"), ("certainty", "Độ chắc chắn chứng cứ"),
                ("values", "Giá trị & ưu tiên BN"), ("balance", "Cân bằng lợi ích–tác hại"),
                ("resources", "Nguồn lực/chi phí"), ("equity", "Công bằng"),
                ("acceptability", "Chấp nhận được"), ("feasibility", "Khả thi")]
        for key, lab in emap:
            if etd.get(key):
                L.append("- **%s:** %s" % (lab, TBC.md_nhan_manh(etd[key])))
        if etd.get("recommendation"):
            stg = STRENGTH.get(etd.get("strength", ""), etd.get("strength", ""))
            tail = " (Độ mạnh: %s)" % stg if stg else ""
            L.append("- **Khuyến cáo:** %s%s" % (TBC.md_nhan_manh(etd["recommendation"]), tail))
        L.append("")

    L.append("---")
    L.append("*Bản nguồn cho NotebookLM — sinh tự động từ dashboard `%s`. "
             "Chỉ ĐỀ XUẤT, bác sĩ duyệt mới áp dụng. \"Cần bác sĩ kiểm chứng\".*" % src_name)
    return TBC.chuan_hoa_md("\n".join(L).rstrip() + "\n")     # cửa ra Markdown chung của hệ


# Dấu hiệu dashboard GIẢ/MẪU (placeholder) — KHÔNG đưa vào kho NotebookLM lâm sàng.
MOCK_MARKERS = [
    "dân số: mock", "population:'mock", 'population:"mock', "mock'", "mock\"",
    "mẫu để kiểm", "kiểm cấu trúc", "bản dựng lại", "placeholder", "lorem",
    "dữ liệu mẫu", "câu hành động tiếng việt mẫu",
]


def looks_mock(md, data):
    blob = (md + " " + json.dumps(data, ensure_ascii=False)).lower()
    return any(mark in blob for mark in MOCK_MARKERS)


def slug_of(path):
    s = os.path.basename(path)
    s = re.sub(r"^WebDashboard_EBM_(VanDeCuThe_)?", "", s)
    s = re.sub(r"\.html$", "", s)
    return s or "capnhat"


def tep_mo_coi(slugs, out_dir=None):
    """Tệp .md trong thư mục nguồn NotebookLM mà KHÔNG còn dashboard nguồn (slug không thuộc `slugs`), trừ tệp soạn tay README."""
    out_dir = out_dir or OUT_DIR
    return sorted(p for p in glob.glob(os.path.join(out_dir, "*.md"))
                  if os.path.splitext(os.path.basename(p))[0] not in slugs
                  and not os.path.basename(p).startswith(GIU_SOAN_TAY))


def don_mo_coi(mo_coi, manifest, luu_tru=None, ngay=None):
    """DỜI từng tệp mồ côi sang `<luu_tru>/<yyyymmdd>/` (không ghi đè tệp đã có ở đó) và bỏ mục của nó khỏi manifest.
    Trả danh sách (nguồn, đích) đã dời."""
    dich_dir = os.path.join(luu_tru or LUU_TRU_MO_COI, ngay or date.today().strftime("%Y%m%d"))
    os.makedirs(dich_dir, exist_ok=True)
    da = []
    for p in mo_coi:
        dich = os.path.join(dich_dir, os.path.basename(p))
        if os.path.exists(dich):
            print("  ! GIỮ (đích đã có tệp cùng tên, không ghi đè): %s" % dich)
            continue
        shutil.move(p, dich)
        manifest.pop(os.path.splitext(os.path.basename(p))[0], None)
        da.append((p, dich))
    return da


def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_manifest(m):
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=SRC_DIR, help="thư mục chứa WebDashboard_*.html")
    ap.add_argument("--don-mo-coi", action="store_true",
                    help="DỜI tệp nguồn mồ côi (dashboard nguồn đã thay/gỡ) sang EBM_MASTER/BACKUPS/notebooklm_mo_coi/<ngày>/ — không xoá")
    a = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    manifest = load_manifest()

    files = sorted(glob.glob(os.path.join(a.src, "WebDashboard_*.html")))
    new = changed = same = err = skipped = 0
    for fp in files:
        slug = slug_of(fp)
        try:
            html = open(fp, encoding="utf-8").read()
            data = extract_data(html)
            md = render(data, os.path.basename(fp))
        except Exception as e:                                  # noqa: BLE001
            err += 1
            print("  ! LỖI %s: %s" % (slug, e))
            continue
        out_path = os.path.join(OUT_DIR, slug + ".md")
        if looks_mock(md, data):                               # bỏ dashboard giả/mẫu
            skipped += 1
            print("  ~ BỎ QUA (giả/mẫu, không đưa vào kho lâm sàng): %s" % slug)
            if os.path.exists(out_path):
                os.remove(out_path)
            manifest.pop(slug, None)
            continue
        h = hashlib.sha256(md.encode("utf-8")).hexdigest()[:16]
        rec = manifest.get(slug, {})
        prev = rec.get("content_hash")
        if prev == h and os.path.exists(out_path):
            same += 1
        else:
            open(out_path, "w", encoding="utf-8").write(md)
            new += (prev is None)
            changed += (prev is not None)
        manifest[slug] = {
            "title": data.get("meta", {}).get("question", slug),
            "updated": data.get("meta", {}).get("updated", ""),
            "md": os.path.relpath(out_path, HUB),
            "content_hash": h,
        }

    # Tệp MỒ CÔI chỉ xét khi đọc ĐÚNG thư mục dashboard đầy đủ (--src mặc định) và thư mục có dashboard — đọc một thư mục con
    # hay thư mục vắng sẽ coi nhầm mọi tệp là mồ côi.
    if files and os.path.abspath(a.src) == os.path.abspath(SRC_DIR):
        slugs = {slug_of(fp) for fp in files}
        for k in [k for k in manifest if k not in slugs and not os.path.exists(os.path.join(OUT_DIR, k + ".md"))]:
            manifest.pop(k)                                    # mục sổ không còn tệp lẫn nguồn — sổ sách, không đụng tệp
        mo_coi = tep_mo_coi(slugs)
        if mo_coi and a.don_mo_coi:
            for nguon, dich in don_mo_coi(mo_coi, manifest):
                print("  ↪ DỜI tệp mồ côi: %s → %s" % (os.path.basename(nguon), os.path.relpath(dich, HUB)))
        elif mo_coi:
            print("  ⚠ %d tệp MỒ CÔI (dashboard nguồn đã thay/gỡ — kéo cả thư mục vào NotebookLM sẽ nạp nhầm bản cũ): %s"
                  % (len(mo_coi), ", ".join(os.path.basename(x) for x in mo_coi)))
            print("    → dời sang lưu trữ (không xoá): python3 tools/notebooklm_export.py --don-mo-coi")
    elif a.don_mo_coi:
        print("  ⚪ KHÔNG dọn mồ côi: chỉ dọn khi đọc thư mục dashboard đầy đủ mặc định và thư mục có dashboard")

    save_manifest(manifest)
    print("NotebookLM sources: %d dashboard (mới %d · đổi %d · giữ %d · bỏ-giả %d · lỗi %d)"
          % (len(files), new, changed, same, skipped, err))
    print("Thư mục: %s" % OUT_DIR)
    print("→ Kéo-thả các file .md vào NotebookLM (Add source). Không qua Google Drive.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
