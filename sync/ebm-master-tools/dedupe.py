#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dedupe.py — TỰ ĐỘNG loại trùng cho hệ EBM (an toàn: chuyển vào BACKUPS, KHÔNG xóa cứng).

Loại:
  1. File dashboard TRÙNG: cùng "danh tính" = (chủ đề meta.question + bộ PMID). Hai file cùng danh tính
     (vd bản Evidence Workbench và bản Dark Analyst của cùng cập nhật) → GIỮ 1 bản CHUẨN (ưu tiên EW mặc
     định, không có hậu tố _DarkAnalyst; rồi NGÀY PHIÊN BẢN trong tên mới nhất — mtime chỉ phân xử khi
     cùng ngày), chuyển bản thừa vào BACKUPS/duplicates_<ngày>/ (không đè bản sao lưu đã có).
     Quét cả EBM-Dashboards/ và EBM_MASTER/WEB_DASHBOARDS/.
  2. library.json: gộp về 1 mục / chủ đề (ưu tiên bản EW).

IDEMPOTENT: chạy lại không loại thêm gì nếu đã sạch. DI ĐỘNG: chỉ dùng đường dẫn tương đối từ vị trí file.

  python3 tools/dedupe.py [--today YYYY-MM-DD]
"""
import json
import os
import re
import shutil
import sys

# Windows: stdout mặc định cp1252 giết print() tiếng Việt — ép UTF-8 (chốt BH55/R4)
import sys as _sys_r4
for _s_r4 in (_sys_r4.stdout, _sys_r4.stderr):
    try:
        _s_r4.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
HUB = os.path.dirname(HERE)            # .../EBM_MASTER
ROOT = os.path.dirname(HUB)            # .../Claude AI


def norm(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())


def identity(path):
    try:
        html = open(path, encoding="utf-8").read()
    except Exception:
        return None
    pmids = sorted(set(re.findall(r"pmid\s*:\s*['\"](\d+)['\"]", html)))
    if pmids:
        # Bộ PMID giống nhau = cùng một cập nhật (kể cả 2 "da" EW vs Dark Analyst) → khóa theo bộ nguồn
        return "PMIDS::" + ",".join(pmids)
    m = re.search(r"question\s*:\s*['\"]([^'\"]+)['\"]", html)
    return "TOPIC::" + norm(m.group(1) if m else os.path.basename(path))


def is_default_skin(fn):
    return "_DarkAnalyst" not in fn


_NGAY_TRONG_TEN = re.compile(r"_(\d{8})(?=[_.])")


def ngay_phien_ban(fn):
    """Ngày phiên bản YYYYMMDD ghi trong TÊN tệp (lấy cụm cuối cùng) dưới dạng số; không có ⇒ 0.

    Vá 30/11/2026: bản giữ lại từng chọn theo mtime. Ca thật: sync_all GOM một bản CŨ
    (Orlistat_20260612, chép từ hub cũ nên mtime = lúc chép) về EBM-Dashboards/ ⇒ mtime mới nhất
    ⇒ dedupe GIỮ bản cũ và dời bản nối tiếp 20261020 (mang quyết định bác sĩ đã duyệt) vào BACKUPS.
    mtime đổi mỗi lần chép/sửa/sinh lại nên không nói gì về phiên bản; ngày trong tên thì có."""
    m = _NGAY_TRONG_TEN.findall(os.path.basename(fn))
    return int(m[-1]) if m else 0


def _dich_khong_de(quar, ten):
    """Đường đích trong thư mục cách ly KHÔNG đè bản sao lưu đã có (cùng tên, cùng ngày)."""
    dst = os.path.join(quar, ten)
    goc, duoi = os.path.splitext(ten)
    n = 2
    while os.path.exists(dst):
        dst = os.path.join(quar, "%s.lan%d%s" % (goc, n, duoi))
        n += 1
    return dst


def dedupe_folder(folder, quar):
    moved = []
    if not os.path.isdir(folder):
        return moved
    groups = {}
    for fn in sorted(os.listdir(folder)):
        if not (fn.startswith("WebDashboard_EBM_") and fn.endswith(".html")):
            continue
        idv = identity(os.path.join(folder, fn))
        if not idv:
            continue
        groups.setdefault(idv, []).append(fn)
    for idv, fns in groups.items():
        if len(fns) < 2:
            continue
        # giữ: ưu tiên bản default (EW) → NGÀY PHIÊN BẢN trong tên mới nhất → mtime mới nhất
        # (chỉ phân xử khi cùng ngày) → tên ngắn
        keep = sorted(fns, key=lambda f: (not is_default_skin(f), -ngay_phien_ban(f),
                                          -os.path.getmtime(os.path.join(folder, f)), len(f)))[0]
        for f in fns:
            if f == keep:
                continue
            os.makedirs(quar, exist_ok=True)
            dst = _dich_khong_de(quar, os.path.basename(folder) + "__" + f)
            shutil.move(os.path.join(folder, f), dst)
            moved.append((os.path.basename(folder), f, keep))
    return moved


def dedupe_library():
    libp = os.path.join(ROOT, "EBM-Dashboards", "library.json")
    if not os.path.exists(libp):
        return 0
    # Vá 2026-07-11 (vòng 8): library.json có thể bị OneDrive ghi dở khi script chạy unattended
    # (qua sync_all.py/launchd) — json.load không bọc trước đây làm crash toàn bộ dedupe.py.
    try:
        lib = json.load(open(libp, encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print("  ⚠ library.json hỏng/ghi dở (%s) — bỏ qua bước gộp thư viện, không sửa gì." % exc)
        return 0
    # ưu tiên giữ bản EW (file không _DarkAnalyst)
    lib_sorted = sorted(lib, key=lambda e: ("_DarkAnalyst" in str(e.get("file", "")),))
    seen, new = set(), []
    for e in lib_sorted:
        key = norm(e.get("question", "")) or norm(e.get("file", ""))
        if key in seen:
            continue
        seen.add(key)
        new.append(e)
    removed = len(lib) - len(new)
    if removed:
        new.sort(key=lambda e: (e.get("updated", ""), e.get("file", "")), reverse=True)
        json.dump(new, open(libp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return removed


def main():
    today = "manual"
    if "--today" in sys.argv:
        i = sys.argv.index("--today")
        if i + 1 < len(sys.argv):
            today = sys.argv[i + 1]
    quar = os.path.join(HUB, "BACKUPS", "duplicates_" + today.replace("-", ""))
    moved = []
    for folder in [os.path.join(ROOT, "EBM-Dashboards"), os.path.join(HUB, "WEB_DASHBOARDS")]:
        moved += dedupe_folder(folder, quar)
    lib_removed = dedupe_library()

    if moved:
        print("Đã loại %d FILE dashboard TRÙNG → %s (giữ 1 bản chuẩn/chủ đề):" % (len(moved), quar))
        for folder, f, keep in moved:
            print("   - [%s] %s  →  giữ: %s" % (folder, f[:48], keep[:48]))
    else:
        print("Không có file dashboard trùng.")
    if lib_removed:
        print("Đã gộp library.json: bỏ %d mục trùng chủ đề." % lib_removed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
