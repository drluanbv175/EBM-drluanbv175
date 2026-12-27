#!/usr/bin/env python3
"""Đồng bộ khối «chuẩn trình bày» (JavaScript + CSS) vào MỌI template dashboard — nguồn DUY NHẤT:
`sync/skills/cap-nhat-chung-cu-y-khoa/templates/_khoi-trinh-bay-chuan.{js,css}` (bản JS của `tools/.../trinh_bay_chuan.py`).

Vì sao (bác sĩ 06/12/2026): «Không riêng gì Obsidian mà là vấn đề của hệ thống và phải luôn thể hiện sự đồng bộ từ hệ thống,
Endnote,Obsidian.....» — mỗi kênh tự trình bày là gốc của lệch. Template nằm ở 4 nơi trong git (EW/DA × 2 skill) và 3–4 nơi ngoài
git (`dashboard_mockups/templates/`, `EBM_MASTER/skill_assets/`); công cụ này chèn/thay khối giữa hai mốc
`/* ▼ EBM-TRINH-BAY-CHUAN… ▼ */` … `/* ▲ EBM-TRINH-BAY-CHUAN… ▲ */`. Chưa có mốc ⇒ chèn JS ngay trước `function renderStatic(){`,
CSS ngay trước `</style>` đầu tiên.

Bảng ký hiệu có số mũ (`KY_HIEU`: «109/L» ⇒ «10⁹/L»…) chỉ viết ở bản Python; công cụ này sinh bản JavaScript giữa hai mốc `▼ KY_HIEU ▼` …
`▲ KY_HIEU ▲` của khối nguồn trước khi chép vào template (27/12/2026).

Dùng:  python3 tools/dong_bo_khoi_trinh_bay.py            # chạy thử: báo tệp lệch, mã 1 nếu có tệp lệch
       python3 tools/dong_bo_khoi_trinh_bay.py --ap-dung  # ghi (nguyên tử)
Bản ngoài git chỉ xử lý khi tồn tại (máy thật); không có thì bỏ qua có khai báo.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NGUON = ROOT / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "templates"
JS, CSS = NGUON / "_khoi-trinh-bay-chuan.js", NGUON / "_khoi-trinh-bay-chuan.css"
TRONG_GIT = [ROOT / "sync" / "skills" / s / "templates" / t for s in ("cap-nhat-chung-cu-y-khoa", "dark-analyst")
             for t in ("web-dashboard-evidence-workbench.html", "web-dashboard-dark-analyst.html")]
NGOAI_GIT = [ROOT / "dashboard_mockups" / "templates" / "evidence-workbench-template.html",
             ROOT / "dashboard_mockups" / "templates" / "dark-analyst-template.html",
             ROOT / "EBM_MASTER" / "skill_assets" / "web-dashboard-evidence-workbench.html",
             ROOT / "EBM_MASTER" / "skill_assets" / "web-dashboard-dark-analyst.html"]
RE_JS = re.compile(r"/\* ▼ EBM-TRINH-BAY-CHUAN v.*?/\* ▲ EBM-TRINH-BAY-CHUAN ▲ \*/\n?", re.S)
RE_CSS = re.compile(r"/\* ▼ EBM-TRINH-BAY-CHUAN-CSS v.*?/\* ▲ EBM-TRINH-BAY-CHUAN-CSS ▲ \*/\n?", re.S)
RE_KY_HIEU = re.compile(r"  /\* ▼ KY_HIEU ▼ \*/\n.*?  /\* ▲ KY_HIEU ▲ \*/\n", re.S)
NEO_JS, NEO_CSS = "function renderStatic(){", "</style>"


def khoi_ky_hieu() -> str:
    """Bảng ký hiệu của `trinh_bay_chuan.py` viết thành JavaScript (cờ `gu`; cú pháp biểu thức dùng chung hai ngôn ngữ)."""
    p = NGUON.parent / "tools" / "trinh_bay_chuan.py"
    sp = importlib.util.spec_from_file_location("_tbc_dong_bo_ky_hieu", str(p))
    t = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = t
    sp.loader.exec_module(t)

    def js(x):
        return json.dumps(x, ensure_ascii=False).replace("</", "<\\/")      # «</» trong chuỗi làm HTML đóng thẻ script sớm
    return ("  /* ▼ KY_HIEU ▼ */\n  // Sinh từ trinh_bay_chuan.KY_HIEU bằng tools/dong_bo_khoi_trinh_bay.py; không sửa tay.\n  const KY_HIEU=[\n    "
            + ",\n    ".join(js(x) for x in t.KY_HIEU) + "\n  ].map(x=>new RegExp(x,'gu')), KH_GIU=new RegExp(" + js(t.KY_HIEU_GIU)
            + ",'u'),\n    KH_CO=new RegExp(" + js(t.KY_HIEU_CO) + ",'u');\n  /* ▲ KY_HIEU ▲ */\n")


def ap_khoi(html: str, js: str, css: str) -> str:
    """Trả HTML đã mang ĐÚNG khối JS + CSS hiện hành (thay khối cũ hoặc chèn ở điểm neo). Thiếu điểm neo ⇒ ValueError."""
    for re_k, khoi, neo in ((RE_JS, js, NEO_JS), (RE_CSS, css, NEO_CSS)):
        khoi = khoi if khoi.endswith("\n") else khoi + "\n"
        so = len(re_k.findall(html))
        if so > 1:
            raise ValueError("có %d khối trùng mốc" % so)
        if so == 1:
            html = re_k.sub(lambda _m: khoi, html, count=1)
        else:
            i = html.find(neo)
            if i < 0:
                raise ValueError("không thấy điểm neo %r" % neo)
            html = html[:i] + khoi + html[i:]
    return html


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--ap-dung", action="store_true", help="ghi thay đổi (mặc định chỉ chạy thử)")
    ns = a.parse_args(argv)
    js, css = JS.read_text(encoding="utf-8"), CSS.read_text(encoding="utf-8")
    lech = 0
    js_moi = RE_KY_HIEU.sub(lambda _m: khoi_ky_hieu(), js)
    if js_moi != js:
        lech += 1
        js = js_moi
        print(("✓ đã sinh lại bảng ký hiệu trong " if ns.ap_dung else "≠ bảng ký hiệu lệch bản Python: ") + JS.relative_to(ROOT).as_posix())
        if ns.ap_dung:
            JS.write_text(js, encoding="utf-8", newline="\n")
    for p in TRONG_GIT + [x for x in NGOAI_GIT if x.exists()]:
        cu = p.read_text(encoding="utf-8")
        try:
            moi = ap_khoi(cu, js, css)
        except ValueError as e:
            print("✗ %s: %s" % (p.relative_to(ROOT).as_posix(), e))
            lech += 1
            continue
        if moi != cu:
            lech += 1
            print(("✓ đã đồng bộ " if ns.ap_dung else "≠ lệch ") + p.relative_to(ROOT).as_posix())
            if ns.ap_dung:
                tam = p.with_name("." + p.name + ".tmp")
                tam.write_text(moi, encoding="utf-8", newline="\n")
                os.replace(tam, p)
    bo = [x for x in NGOAI_GIT if not x.exists()]
    if bo:
        print("⚪ bỏ qua %d bản ngoài git không có trên máy này (KHÔNG có nghĩa là đạt)" % len(bo))
    if not lech:
        print("✓ mọi template mang đúng khối chuẩn trình bày")
    return 0 if (ns.ap_dung or not lech) else 1


if __name__ == "__main__":
    sys.exit(main())
