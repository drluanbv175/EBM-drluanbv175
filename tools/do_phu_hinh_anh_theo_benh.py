#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐỘ PHỦ hình ảnh THEO BỆNH: bệnh nào đã có mục kèm ảnh thật, bệnh nào chưa, ảnh nào chưa đủ nét (26/12/2026, BH214).

Vì sao có. Bác sĩ 26/12/2026: «Tất cả các hình ảnh phải sắc nét,rõ ràng và vấn đề chẩn đoán hình ảnh phải phủ đầy đủ các bệnh». Sổ độ phủ cũ đếm theo
vấn đề của hệ nên báo đủ, trong khi chưa ai đếm theo bệnh. Danh mục ở `sync/danh-muc-benh-hinh-anh.json`.

Một bệnh «có hình» khi mục nó trỏ tới còn trong bảng HIỆN HÀNH, mục đó có ảnh, và mọi ảnh còn trong kho. Trỏ tới mục không có ảnh ⇒ «có mục, chưa có ảnh».
Dùng:  python3 tools/do_phu_hinh_anh_theo_benh.py [--json] [--dash THƯ_MỤC]
Mã thoát: 0 đủ · 1 còn thiếu hoặc con trỏ gãy · 2 KHÔNG ĐO ĐƯỢC. Đủ theo danh mục này không có nghĩa là đủ mọi bệnh. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import kho_hinh_anh as KHO  # noqa: E402

DANH_MUC = REPO / "sync" / "danh-muc-benh-hinh-anh.json"
CANH_NET = 800                                         # dưới mức này vẫn đọc được nhưng phóng to thì vỡ; kho đã chặn dưới 600
RE_MUC = re.compile(r"([A-Za-z0-9_]+)#(ITEM-\d+)")
RE_TEP = re.compile(r"^WebDashboard_EBM_(?:VanDeCuThe_)?(.+)_(\d{8})\.html$")


def doc_danh_muc(chu: str) -> dict[str, list[dict]]:
    """{nhóm: [bệnh]}. Bệnh phải khai ĐÚNG một trong hai: `muc`, hoặc `thieu` (1–3) kèm `ly_do`. Sai dạng hoặc trùng tên ⇒ ném lỗi."""
    ra = json.loads(chu)["benh"]
    da: set[str] = set()
    if not ra:
        raise ValueError("danh mục rỗng")
    for nhom, ds in ra.items():
        for b in ds:
            ten = str(b.get("ten") or "").strip()
            co, thieu = b.get("muc"), b.get("thieu")
            hop = (bool(co) and all(RE_MUC.fullmatch(str(x)) for x in co)) if thieu is None else (
                not co and thieu in (1, 2, 3) and len(str(b.get("ly_do") or "")) >= 10)
            if not ten or ten.casefold() in da or not hop:
                raise ValueError("%s: «%s» khai hỏng hoặc trùng tên" % (nhom, ten))
            da.add(ten.casefold())
    return ra


def muc_hien_hanh(dash: Path, can: set[str], trich=None) -> dict[str, dict[str, list[str]]]:
    """{bảng bỏ ngày: {mã mục: [tệp ảnh]}} của bản mới nhất; bảng không thấy hoặc không đọc được thì vắng trong kết quả."""
    if trich is None:
        from build_ban_doc_chung_cu import extract_data as trich
    moi: dict[str, tuple[str, Path]] = {}
    for p in dash.glob("WebDashboard_*.html"):
        m = RE_TEP.match(p.name)
        if m and m.group(1) in can and m.group(2) > moi.get(m.group(1), ("",))[0]:
            moi[m.group(1)] = (m.group(2), p)
    ra = {}
    for bang, (_n, p) in moi.items():
        try:
            d = trich(p.read_text(encoding="utf-8"))
            ra[bang] = {str(i["id"]): [str(a["file"]) for a in (i.get("images") or [])] for i in d["items"]}
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
    return ra


def do(danh_muc: dict, muc: dict, so: dict) -> dict:
    kq: dict = {"tong": 0, "co_hinh": 0, "chua_anh": [], "gay": [], "thieu": [], "mo": [], "nhom": {}}
    dung: set[str] = set()
    for nhom, ds in danh_muc.items():
        co_nhom = 0
        for b in ds:
            kq["tong"] += 1
            if b.get("thieu"):
                kq["thieu"].append({"ten": b["ten"], "nhom": nhom, "uu_tien": b["thieu"], "ly_do": b["ly_do"]})
                continue
            anh, gay = [], []
            for x in b["muc"]:
                bang, ma = RE_MUC.fullmatch(x).groups()
                tep = muc.get(bang, {}).get(ma)
                if tep is None or any(t not in so for t in tep):
                    gay.append(x)
                else:
                    anh += tep
            if gay:
                kq["gay"].append({"ten": b["ten"], "muc": gay})
            elif not anh:
                kq["chua_anh"].append({"ten": b["ten"], "nhom": nhom})
            else:
                kq["co_hinh"] += 1
                co_nhom += 1
                dung |= set(anh)
        kq["nhom"][nhom] = [co_nhom, len(ds)]
    kq["mo"] = sorted(t for t in dung if max(so[t].get("w") or 0, so[t].get("h") or 0) < CANH_NET)
    kq["thieu"].sort(key=lambda x: x["uu_tien"])
    return kq


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Độ phủ hình ảnh theo bệnh (chỉ đọc)")
    ap.add_argument("--dash", default=str(REPO / "EBM-Dashboards"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    dash = Path(a.dash).expanduser()
    try:
        dm = doc_danh_muc(DANH_MUC.read_text(encoding="utf-8"))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print("⚪ KHÔNG ĐO ĐƯỢC: danh mục bệnh hỏng (%s)" % e)
        return 2
    so = KHO.doc_so(dash) if dash.is_dir() else None
    can = {RE_MUC.fullmatch(x).group(1) for ds in dm.values() for b in ds for x in b.get("muc", ())}
    muc = muc_hien_hanh(dash, can) if so else {}
    if not so or not muc:
        print("⚪ KHÔNG ĐO ĐƯỢC: %s không có kho ảnh hoặc bảng hình ảnh đọc được" % dash)
        return 2
    kq = do(dm, muc, so)
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=1))
    else:
        print("%s %d/%d bệnh có hình ảnh thật · có mục, chưa có ảnh %d · chưa có mục %d · con trỏ gãy %d · ảnh cạnh dài dưới %d px %d" % (
            "✓" if kq["co_hinh"] == kq["tong"] else "🟠", kq["co_hinh"], kq["tong"], len(kq["chua_anh"]), len(kq["thieu"]), len(kq["gay"]), CANH_NET, len(kq["mo"])))
        for n, (c, t) in kq["nhom"].items():
            print("  %-34s %d/%d" % (n, c, t))
        for x in kq["gay"]:
            print("  ✗ gãy: %s → %s" % (x["ten"], ", ".join(x["muc"])))
        for x in kq["chua_anh"]:
            print("  ◦ có mục, chưa có ảnh: %s" % x["ten"])
        for x in kq["thieu"]:
            print("  ◦ thiếu, mức %d: %s — %s" % (x["uu_tien"], x["ten"], x["ly_do"]))
        if kq["mo"]:
            print("  ◦ ảnh nên tìm bản lớn hơn: %s" % ", ".join(kq["mo"]))
    return 0 if kq["co_hinh"] == kq["tong"] else 1


if __name__ == "__main__":
    sys.exit(main())
