#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KHO HÌNH ẢNH của chứng cứ: cửa duy nhất để một ảnh vào `EBM-Dashboards/hinh-anh/` và vào sổ `so-hinh-anh.json` (25/12/2026, BH210).

Vì sao có. Bác sĩ 25/12/2026: «Chứng cứ hình ảnh nên phải luôn có hình ảnh kết hợp đi kèm một cách chi tiết,các hình ảnh phải đảm bảo tính chính
xác và độ sắc nét tốt nhất». Một ảnh gắn sai bệnh nguy hiểm hơn thiếu ảnh, nên ảnh chỉ vào kho khi có đủ: bài nguồn (PMID, DOI hoặc PMCID), giấy phép
cho dùng lại, chú thích gốc, người đã mở xem và kết luận khớp chú thích, cạnh dài từ 600 px, và kết quả tra rút bài của bài nguồn.

Dùng:  python3 tools/kho_hinh_anh.py them --lo <tệp>.json [--ghi]     # mặc định chạy khô
       python3 tools/kho_hinh_anh.py kiem                             # tệp mất, sai băm, không hồ sơ, không bảng nào dùng
       python3 tools/kho_hinh_anh.py quet-chu [ảnh…]                  # ảnh lộ mã người bệnh, ngày, tên (macOS); không nêu ảnh ⇒ cả kho
       python3 tools/kho_hinh_anh.py mau                              # in khuôn một dòng của tệp lô
Tệp lô: danh sách đối tượng {tep, ten, pmid, doi, pmcid, giay_phep, nhan_hinh, chu_thich_goc, tac_gia, xem: {ai, ngay, ket_luan: "dung"}}. Trạng thái
rút bài do công cụ tự tra (`check_citation_retraction.py`), không nhận từ tệp lô; tra không được ⇒ «chua_kiem», cổng sẽ cảnh báo.
Lệnh `them` tự quét chữ trên ảnh của lô (26/12/2026, BH214): thấy dấu định danh ⇒ từ chối, trừ khi dòng lô khai `chu_da_xem`: người xem ghi rõ chữ đó
là gì. Máy không quét được (Windows, Linux) thì nói «chưa quét chữ», không nói là sạch.
Mã thoát: 0 xong · 1 có ảnh bị từ chối hoặc kho có chỗ hỏng · 2 không đo được. Không PII: ảnh lộ tên người bệnh thì không đưa vào lô.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
THU_MUC, TEN_SO = "hinh-anh", "so-hinh-anh.json"
GIAY_PHEP = ("CC BY", "CC BY-SA", "CC0", "CC BY-NC", "CC BY-NC-SA", "CC BY-NC-ND", "CC BY-ND")   # trùng GIAY_PHEP_ANH của cổng (có test so)
CANH_TOI_THIEU = 600
RE_DONG_MAU = re.compile(r"images\?:\[[^\n]*")   # dòng chú giải khuôn DATA mà mọi bảng mang theo (`images?:[{file:'ten-tep.jpg'…`), không phải ảnh thật
RE_TEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\.(?:jpg|jpeg|png)")
MAU = {"tep": "/đường/dẫn/ảnh.jpg", "ten": "thuyen-tac-phoi-ct.jpg", "pmid": "12345678", "doi": "10.x/y", "pmcid": "PMC1234567", "giay_phep": "CC BY",
       "nhan_hinh": "Figure 2", "chu_thich_goc": "nguyên văn chú thích của bài", "tac_gia": "Tran 2024",
       "xem": {"ai": "ai đã mở xem", "ngay": "2026-12-25", "ket_luan": "dung"}}


def co_anh(b: bytes) -> tuple[int, int] | None:
    """(rộng, cao) của JPEG hoặc PNG, đọc thẳng phần đầu tệp; None khi không phải hai loại này hoặc tệp hỏng."""
    if b[:8] == b"\x89PNG\r\n\x1a\n" and len(b) >= 24:
        return struct.unpack(">II", b[16:24])
    i = 2 if b[:2] == b"\xff\xd8" else len(b)
    while i + 9 < len(b):
        if b[i] != 0xFF:
            return None
        m = b[i + 1]
        if m == 0xFF or 0xD0 <= m <= 0xD8 or m == 0x01:
            i += 1 if m == 0xFF else 2
            continue
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None


def doc_so(dash: Path) -> dict | None:
    """Sổ hình ảnh; chưa có ⇒ {}; hỏng ⇒ None (không ghi đè lên sổ hỏng)."""
    p = dash / TEN_SO
    if not p.exists():
        return {}
    try:
        o = json.loads(p.read_text(encoding="utf-8"))["anh"]
        return o if isinstance(o, dict) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def xet(x: dict) -> tuple[dict | None, bytes, list[str]]:
    """Một dòng của lô ⇒ (hồ sơ, dữ liệu ảnh, lỗi). Hồ sơ chưa có `rut_bai`."""
    loi = []
    ten, xem = str(x.get("ten") or ""), x.get("xem") if isinstance(x.get("xem"), dict) else {}
    if not RE_TEN.fullmatch(ten):
        loi.append("tên tệp chỉ gồm chữ không dấu, số, gạch; đuôi jpg hoặc png")
    try:
        b = Path(str(x.get("tep") or "")).read_bytes()
    except OSError:
        return None, b"", loi + ["không đọc được tệp ảnh"]
    co = co_anh(b)
    if co is None:
        loi.append("không phải ảnh JPEG hay PNG đọc được")
    elif max(co) < CANH_TOI_THIEU:
        loi.append("cạnh dài %d px, dưới %d" % (max(co), CANH_TOI_THIEU))
    if str(x.get("giay_phep") or "") not in GIAY_PHEP:
        loi.append("giấy phép «%s» không cho dùng lại" % (x.get("giay_phep") or "trống"))
    if not any(str(x.get(k) or "").strip() for k in ("pmid", "doi", "pmcid")):
        loi.append("không có định danh bài nguồn")
    if not str(x.get("chu_thich_goc") or "").strip():
        loi.append("thiếu chú thích gốc để đối chiếu")
    if xem.get("ket_luan") != "dung" or not xem.get("ai") or not re.fullmatch(r"\d{4}-\d\d-\d\d", str(xem.get("ngay") or "")):
        loi.append("chưa có người mở xem và kết luận khớp chú thích gốc")
    if loi:
        return None, b, loi
    return ({"sha256": hashlib.sha256(b).hexdigest(), "w": co[0], "h": co[1], "xem": {k: xem[k] for k in ("ai", "ngay", "ket_luan")},
             **{k: str(x.get(k) or "").strip() for k in ("pmid", "doi", "pmcid", "giay_phep", "nhan_hinh", "chu_thich_goc", "tac_gia")}}, b, [])


def tra_rut_bai(pmids: list[str]) -> dict[str, str]:
    """{PMID: trạng thái} từ chuỗi kiểm rút bài của repo y khoa; không chạy được ⇒ {} (mọi bài là «chua_kiem»)."""
    cc = REPO / "medical-ebm-automation" / "tools" / "check_citation_retraction.py"
    if not pmids or not cc.is_file():
        return {}
    ra: dict[str, str] = {}
    for i in range(0, len(pmids), 40):
        try:
            p = subprocess.run([sys.executable, str(cc), "--json", "--pmids", *pmids[i:i + 40]], capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=300)
            d = json.loads(p.stdout[p.stdout.index("{"):])
        except (OSError, ValueError, subprocess.SubprocessError):
            continue
        for k, v in (d.get("results") if isinstance(d.get("results"), dict) else d).items():
            if isinstance(v, dict) and v.get("status"):
                ra[str(k)] = str(v["status"])
    return ra


# Dấu định danh in trên phim: dãy từ 6 chữ số (mã người bệnh, mã phim), ngày tháng năm, nhãn tên/ngày sinh/mã, tuổi kiểu DICOM «045Y».
RE_DINH_DANH = re.compile(
    r"(?<![\d.,])\d{6,}(?![\d.,]*\d)|\b(?:[0-3]?\d)[/.-](?:[01]?\d|[A-Za-z]{3})[/.-](?:19|20)\d\d\b|\b(?:19|20)\d\d[/.-][01]?\d[/.-][0-3]?\d\b"
    r"|(?i:\b(?:patient|name|dob|birth|mrn|pat\.? ?id|accession|họ tên|mã bn)\b\s*[:#])|\b0\d\dY\b")


def lay_chu(tep: list[Path], swift=None) -> dict[str, list[str]] | None:
    """{tên tệp: [chữ in trên ảnh]}; None khi máy không có Vision hoặc chạy hỏng. Ảnh đọc hỏng ⇒ không có tên trong kết quả."""
    swift = swift or (shutil.which("swift") if sys.platform == "darwin" else None)
    if not swift:
        return None
    ra: dict[str, list[str]] = {}
    for i in range(0, len(tep), 60):
        try:
            p = subprocess.run([swift, str(REPO / "tools" / "doc_chu_anh.swift"), *map(str, tep[i:i + 60])], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=900)
        except (OSError, subprocess.SubprocessError):
            return None
        if p.returncode != 0:
            return None
        for d in p.stdout.splitlines():
            ten, _, chu = d.partition("\t")
            ra.setdefault(ten, []).append(chu)
    return {t: [c for c in ds if c] for t, ds in ra.items() if not any(c.startswith("!KHONG_") for c in ds)}


def dau_dinh_danh(chu: list[str]) -> list[str]:
    return sorted({c for c in chu if RE_DINH_DANH.search(c)})


def quet_chu(dash: Path, ten: list[str], lay=lay_chu, noi=print) -> int:
    so = doc_so(dash)
    if so is None:
        noi("⚪ KHÔNG ĐO ĐƯỢC: %s hỏng" % TEN_SO)
        return 2
    tep = [Path(t) if "/" in t else dash / THU_MUC / t for t in ten] or [dash / THU_MUC / t for t in sorted(so)]
    chu = lay(tep) if tep else None
    if chu is None:
        noi("⚪ KHÔNG ĐO ĐƯỢC: máy này không đọc được chữ trên ảnh (cần macOS có swift)")
        return 2
    sot = [p.name for p in tep if p.name not in chu]
    xau = {t: d for t, ds in sorted(chu.items()) if (d := dau_dinh_danh(ds)) and not (so.get(t) or {}).get("chu_da_xem")}
    for t in xau:
        noi("✗ %s: có dấu giống mã, ngày hoặc tên; mở ảnh, cắt hoặc che, hoặc khai chu_da_xem" % t)
    noi("đã quét %d ảnh · nghi lộ định danh %d · không đọc được %d%s" % (len(chu), len(xau), len(sot), (" — " + ", ".join(sot[:8])) if sot else ""))
    return 1 if xau else 2 if sot else 0


def _ghi(d: Path, du_lieu: bytes) -> None:
    d.parent.mkdir(parents=True, exist_ok=True)
    tam = d.with_name("." + d.name + ".tmp")
    tam.write_bytes(du_lieu)
    os.replace(tam, d)


def them(dash: Path, lo: list[dict], ghi: bool, tra=tra_rut_bai, noi=print, lay=lay_chu) -> int:
    so = doc_so(dash)
    if so is None:
        noi("⚪ %s hỏng: không ghi gì. Khôi phục sổ rồi chạy lại." % TEN_SO)
        return 2
    dat, tu_choi = [], 0
    tep = [Path(str(x["tep"])) for x in lo if x.get("tep") and Path(str(x["tep"])).is_file()]
    chu = lay(tep) if tep else {}
    chua_quet = 0
    for x in lo:
        hs, b, loi = xet(x)
        cu = so.get(str(x.get("ten") or ""))
        if hs and isinstance(cu, dict) and cu.get("sha256") != hs["sha256"] and not x.get("thay"):
            hs, loi = None, ["tên này đã có ảnh khác trong kho; đổi tên, hoặc khai «thay»: true nếu là bản nét hơn của cùng hình"]
        if hs:
            ds = None if chu is None else chu.get(Path(str(x["tep"])).name)
            da_xem = str(x.get("chu_da_xem") or "").strip()
            if ds is None:
                chua_quet += 1
            elif dau_dinh_danh(ds) and len(da_xem) < 10:
                hs, loi = None, ["trên ảnh có chữ giống mã, ngày hoặc tên người bệnh: cắt hoặc che, hoặc khai `chu_da_xem` ghi rõ chữ đó là gì"]
            if hs and da_xem:
                hs["chu_da_xem"] = da_xem
        if hs is None:
            tu_choi += 1
            noi("✗ %s: %s" % (x.get("ten") or x.get("tep") or "?", "; ".join(loi)))
        else:
            dat.append((x["ten"], hs, b))
    tt = tra(sorted({hs["pmid"] for _t, hs, _b in dat if hs["pmid"]}))
    moi = 0
    for ten, hs, b in dat:
        hs["rut_bai"] = tt.get(hs["pmid"], "chua_kiem")
        if hs["rut_bai"].startswith(("retracted", "expression_of_concern")):
            tu_choi += 1
            noi("✗ %s: bài nguồn PMID %s đã bị rút hoặc đang bị quan ngại" % (ten, hs["pmid"]))
            continue
        moi += 1
        if ghi:
            _ghi(dash / THU_MUC / ten, b)
        so[ten] = hs
    if ghi and moi:
        _ghi(dash / TEN_SO, (json.dumps({"anh": dict(sorted(so.items()))}, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    noi("%s %d ảnh · từ chối %d · chưa quét được chữ %d · chưa kiểm được rút bài %d · kho có %d ảnh" % (
        "đã ghi" if ghi else "chạy khô, sẽ ghi", moi, tu_choi, chua_quet, sum(1 for _t, h, _b in dat if h["rut_bai"] == "chua_kiem"), len(so)))
    return 1 if tu_choi else 0


def kiem(dash: Path, noi=print) -> int:
    so = doc_so(dash)
    if so is None or not (dash / THU_MUC).is_dir():
        noi("⚪ KHÔNG ĐO ĐƯỢC: %s" % ("%s hỏng" % TEN_SO if so is None else "chưa có thư mục %s" % THU_MUC))
        return 2
    tep = {p.name for p in (dash / THU_MUC).iterdir() if p.is_file() and not p.name.startswith(".")}
    dung = {t for p in dash.glob("WebDashboard_*.html") for t in re.findall(r"""\bfile["']?\s*:\s*["']([^"'/\\]+\.(?:jpe?g|png|webp))["']""",
                                                                          RE_DONG_MAU.sub("", p.read_text(encoding="utf-8", errors="replace")))}
    nhom = (("mất tệp", sorted(set(so) - tep)), ("tệp không hồ sơ", sorted(tep - set(so))),
            ("sai băm", sorted(t for t in tep & set(so) if hashlib.sha256((dash / THU_MUC / t).read_bytes()).hexdigest() != so[t].get("sha256"))),
            ("bảng dùng mà kho không có", sorted(dung - set(so))))
    for ten, ds in nhom:
        noi("%s %s: %d%s" % ("✗" if ds else "✓", ten, len(ds), (" — " + ", ".join(ds[:8])) if ds else ""))
    noi("kho %d ảnh · đang dùng %d · chưa bảng nào dùng %d · chưa kiểm rút bài %d" % (
        len(so), len(dung & set(so)), len(set(so) - dung), sum(1 for h in so.values() if h.get("rut_bai") != "ok")))
    return 1 if any(ds for _n, ds in nhom) else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kho hình ảnh của chứng cứ (mặc định chạy khô)")
    con = ap.add_subparsers(dest="lenh", required=True)
    t = con.add_parser("them")
    t.add_argument("--lo", required=True, help="tệp JSON: danh sách ảnh")
    t.add_argument("--ghi", action="store_true")
    con.add_parser("kiem")
    q = con.add_parser("quet-chu")
    q.add_argument("anh", nargs="*")
    con.add_parser("mau")
    ap.add_argument("--dash", default=str(REPO / "EBM-Dashboards"))
    a = ap.parse_args(argv)
    if a.lenh == "mau":
        print(json.dumps([MAU], ensure_ascii=False, indent=1))
        return 0
    dash = Path(a.dash).expanduser()
    if not dash.is_dir():
        print("⚪ KHÔNG ĐO ĐƯỢC: không thấy %s" % dash)
        return 2
    if a.lenh == "kiem":
        return kiem(dash)
    if a.lenh == "quet-chu":
        return quet_chu(dash, a.anh)
    try:
        lo = json.loads(Path(a.lo).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print("⚪ không đọc được tệp lô: %s" % e)
        return 2
    if not isinstance(lo, list) or not all(isinstance(x, dict) for x in lo):
        print("⚪ tệp lô phải là danh sách đối tượng; xem khuôn: kho_hinh_anh.py mau")
        return 2
    return them(dash, lo, a.ghi)


if __name__ == "__main__":
    sys.exit(main())
