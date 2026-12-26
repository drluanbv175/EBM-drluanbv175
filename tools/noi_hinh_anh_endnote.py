#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐƯA BÀI CHẨN ĐOÁN HÌNH ẢNH VÀO NHÓM BỆNH TƯƠNG ỨNG TRONG ENDNOTE (26/12/2026, BH213).

Bác sĩ 26/12/2026: «Vấn đề chẩn đoán hình ảnh … chưa thấy cập nhật động bộ vào hệ thống,Obsidian và Endnote,chưa có sự kết nối liền mạch với các vấn đề
,các chuyên khoa». Trên Obsidian, trang COPD dẫn tới bốn hình; trong EndNote, mở nhóm COPD thì không thấy bài nào của bốn hình đó. Đo hôm ấy: 388 lượt
bài (127 bài) nối với 120 nhóm bệnh mà chưa nằm trong nhóm.

Cặp «bệnh ↔ mục hình ảnh» lấy ở `sync/hinh-anh-theo-van-de.json` khoá `noi`, bài lấy theo PMID hoặc DOI của mục ở bản hiện hành của bảng hình ảnh, nhóm lấy ở
bảng `nhom_theo_chu_de` của `~/.ebm-endnote.json`. Chỉ THÊM bài vào nhóm đã có: không tạo nhóm, không gỡ, không xoá, không sửa bản ghi.

Dùng (mặc định chỉ đo):
  python3 tools/noi_hinh_anh_endnote.py              # đo trên thư viện: còn bao nhiêu bài, ở nhóm nào
  python3 tools/noi_hinh_anh_endnote.py --ap-dung    # phiên có người: thêm bằng menu Groups › Add References To, rồi đo lại
Trước --ap-dung phải giữ khoá phiên giao diện: python3 tools/gan_tag_endnote.py --giu-khoa 30. Mã thoát: 0 đủ · 1 còn thiếu · 2 không đo được.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
TIEN_TO_KHOA = ("EBM_VanDeCuThe_", "EBM_", "")


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


def cap_thieu(noi: dict, muc: dict, nhom_cua: dict, cay: dict) -> dict:
    """Bài hình ảnh chưa nằm trong nhóm bệnh. `noi` = {bệnh: ((bảng, mã mục), …)}; `muc` = {(bảng, mã): (PMID, DOI)}; `nhom_cua` = {khoá chủ đề: tên
    nhóm}; `cay` = `cay_chuyen_khoa_endnote`. Trả {cap: {tên nhóm: [recNum]}, nhom_vang: [bệnh], bai_vang: ["bảng#mã"]}. Hai nhóm cùng tên ⇒ coi như
    vắng: menu EndNote chỉ trúng nhóm đứng trước."""
    dem: dict = {}
    for n in cay["nhom"]:
        dem.setdefault(n["ten"], []).append(n)
    theo_pmid: dict = {}
    theo_doi: dict = {}
    for r, bg in cay["ban_ghi"].items():
        if bg[3]:
            continue                                                                 # trong thùng rác
        if bg[0]:
            theo_pmid.setdefault(bg[0], []).append(int(r))
        if bg[1]:
            theo_doi.setdefault(bg[1].lower(), []).append(int(r))
    ra: dict = {"cap": {}, "nhom_vang": [], "bai_vang": set()}
    for benh, ds in sorted(noi.items()):
        ten = next((nhom_cua[t + benh] for t in TIEN_TO_KHOA if t + benh in nhom_cua), None)
        n = dem.get(ten) or []
        if len(n) != 1:
            ra["nhom_vang"].append(benh)
            continue
        co = set(n[0]["rec"])
        for k in ds:
            p, d = muc.get(tuple(k)) or ("", "")
            rec = theo_pmid.get(p) if p else None
            rec = rec or (theo_doi.get(d.lower()) if d else None)
            if not rec:
                ra["bai_vang"].add("%s#%s" % tuple(k))
            elif not co & set(rec):
                ra["cap"].setdefault(ten, set()).add(min(rec))
    return {"cap": {t: sorted(v) for t, v in sorted(ra["cap"].items())}, "nhom_vang": ra["nhom_vang"], "bai_vang": sorted(ra["bai_vang"])}


def muc_cua(da_doc: dict, slug_cua, HA) -> dict:
    """{(bảng, mã mục): (PMID, DOI)} từ các bảng hình ảnh bản hiện hành. `da_doc` = {tên tệp: DATA}."""
    ra = {}
    for ten, d in da_doc.items():
        s = HA.goc_slug(slug_cua(ten))
        if HA.la_bang(s):
            for i in (d or {}).get("items") or []:
                if isinstance(i, dict) and i.get("id"):
                    ra[(s, str(i["id"]))] = (str(i.get("pmid") or "").strip(), str(i.get("doi") or "").strip())
    return ra


def do(goc: Path) -> dict:
    """Đo trên thư viện thật (bản sao `sdb.eni`). Không đọc được ⇒ {do_duoc: False, ly_do}."""
    HA, NE = _nap("_ha_nha", "obsidian_hinh_anh.py"), _nap("_ne_nha", "nap_endnote_chu_de.py")
    CK, X = _nap("_ck_nha", "cay_chuyen_khoa_endnote.py"), _nap("_xo_nha", "xuat_obsidian.py")
    cay = CK.chup(CK.thu_vien_khai(), dt.date.today())
    if not cay.get("do_duoc"):
        return {"do_duoc": False, "ly_do": cay.get("ly_do")}
    try:
        noi = HA.doc_noi((REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8"))
        moi: dict = {}
        for f in sorted((goc / "EBM-Dashboards").glob("WebDashboard_*" + HA.MA_BANG + "*.html"), key=lambda p: p.name):
            moi[HA.goc_slug(X.slug_chu_de(f.name))] = f                              # đuôi ngày lớn nhất đứng sau cùng
        doc = NE._nap_doc_data()
        muc = muc_cua({f.name: doc(f) for f in moi.values()}, X.slug_chu_de, HA)
    except (OSError, ValueError, KeyError) as e:
        return {"do_duoc": False, "ly_do": "%s: %s" % (type(e).__name__, str(e)[:160])}
    return {"do_duoc": True, **cap_thieu(noi, muc, NE.nhom_da_ghi(), cay)}


def vi_tri_menu(menu: list[str], ten: str) -> int | None:
    """Số thứ tự (từ 1) của nhóm trong menu Add References To. EndNote thụt đầu dòng tên nhóm và cắt tên dài bằng «…» (đo 26/12/2026) ⇒ so theo phần
    chữ còn lại. Không có, hoặc hai dòng cùng khớp ⇒ None: thà bỏ một nhóm còn hơn đưa bài vào nhầm nhóm."""
    def chuan(s: str) -> str:
        return " ".join(unicodedata.normalize("NFC", s).split())
    t, ra = chuan(ten), []
    for i, m in enumerate(menu, 1):
        c = chuan(m)
        if m[:1].isspace() and (c == t or (c.endswith("…") and len(c) > 40 and t.startswith(c[:-1].rstrip()))):
            ra.append(i)
    return ra[0] if len(ra) == 1 else None


# EndNote phải đứng trước và tiêu điểm phải nằm ở danh sách bài, nếu không cú bấm được nhận mà không thêm bài nào và không báo lỗi (đo 26/12/2026 12:29).
# Chỉ `click` đúng dòng nhóm: gọi AXPress lên mục cha «Add References To» để lại một phiên menu treo, EndNote ngừng nhận mọi lệnh, phải đóng ép mới hết.
_BAM = """on tim(e, sau)
tell application "System Events"
repeat with f in (get UI elements of e)
set r to role of f
if r is "AXTable" then return contents of f
if sau < 5 and r is in {"AXGroup", "AXScrollArea", "AXSplitGroup"} then
set k to my tim(contents of f, sau + 1)
if k is not missing value then return k
end if
end repeat
return missing value
end tell
end tim
on run argv
tell application "System Events" to tell process (item 1 of argv)
set frontmost to true
delay 0.3
set b to my tim(group 1 of splitter group 1 of group 1 of (first window whose name contains (item 2 of argv)), 0)
if b is missing value then error "không thấy danh sách bài"
set focused of b to true
delay 0.2
set n to count of (get value of attribute "AXSelectedRows" of b)
if n is not ((item 5 of argv) as integer) then error "đang chọn " & n & " bài, cần " & (item 5 of argv)
set mi to menu item ((item 3 of argv) as integer) of menu 1 of menu item "Add References To" of menu 1 of menu bar item "Groups" of menu bar 1
if name of mi is not (item 4 of argv) then error "danh sách nhóm vừa đổi"
if not (enabled of mi) then error "menu chưa bật"
click mi
end tell
end run"""


_TEN_MENU = ('on run argv\ntell application "System Events" to tell process (item 1 of argv)\n'
             'set t to name of menu items of menu 1 of menu item "Add References To" of menu 1 of menu bar item "Groups" of menu bar 1\nend tell\n'
             "set AppleScript's text item delimiters to linefeed\nreturn t as text\nend run")
MENU_VANG = "menu không có đúng một dòng ứng với nhóm này"


def _osa(than: str, *doi_so: str, chay=subprocess.run) -> tuple[str, str]:
    """(kết quả, lỗi) của một kịch bản System Events."""
    k = chay(["osascript", "-", *doi_so], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, input=than)
    return k.stdout.rstrip("\n"), "" if k.returncode == 0 else ((k.stderr or "").strip()[:200] or "osascript trả mã %d" % k.returncode)


def them_vao_nhom(en, ten: str, rec: list[int], chay=subprocess.run, nghi=time.sleep) -> str:
    """Hiện và tô sáng đúng các bài rồi bấm Groups › Add References To › <nhóm>. Trả "" hoặc lý do lỗi. Ngay trước khi bấm, kịch bản đối chiếu lại tên
    dòng menu và số bài đang chọn; lệch thì không bấm."""
    chu, loi = _osa(_TEN_MENU, en.ung_dung, chay=chay)
    if loi:
        return "không đọc được menu: " + loi
    menu = chu.split("\n")
    i = vi_tri_menu(menu, ten)
    if i is None:
        return MENU_VANG
    csdl = en.so_csdl()
    ma = ['<RecordID database="%s" recNum="%d" />' % (csdl, r) for r in rec]
    en._chay("set ids to items 2 thru -1 of argv\nshow records in ids in window (item 1 of argv)\nhighlight records in ids in window (item 1 of argv)", en.ten, *ma)
    nghi(0.6)
    return _osa(_BAM, en.ung_dung, en.ten, str(i), menu[i - 1], str(len(rec)), chay=chay)[1]


def _in(k: dict, chi_tiet: int = 8) -> int:
    if not k["do_duoc"]:
        print("⚪ KHÔNG ĐO ĐƯỢC bài hình ảnh trong nhóm bệnh của EndNote: %s" % k["ly_do"])
        return 2
    n = sum(map(len, k["cap"].values()))
    print(("🛎 %d lượt bài hình ảnh chưa nằm trong %d nhóm bệnh" % (n, len(k["cap"]))) if n else "✓ Bài hình ảnh đã nằm trong mọi nhóm bệnh đang dùng nó")
    for t, r in list(k["cap"].items())[:chi_tiet]:
        print("  - %s: %d bài" % (t[:90], len(r)))
    if len(k["cap"]) > chi_tiet:
        print("  … còn %d nhóm" % (len(k["cap"]) - chi_tiet))
    if k["nhom_vang"]:
        print("  ⚪ %d vấn đề chưa có nhóm riêng: %s" % (len(k["nhom_vang"]), ", ".join(k["nhom_vang"][:5])))
    if k["bai_vang"]:
        print("  ⚪ %d mục hình ảnh chưa có bài trong EndNote: %s" % (len(k["bai_vang"]), ", ".join(k["bai_vang"][:5])))
    return 1 if n else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đưa bài chẩn đoán hình ảnh vào nhóm bệnh tương ứng trong EndNote (mặc định chỉ đo)")
    ap.add_argument("--goc", help="gốc dữ liệu (mặc định: gốc repo này)")
    ap.add_argument("--ap-dung", action="store_true", help="thêm bài vào nhóm qua menu EndNote (EndNote đứng trước suốt lượt), rồi đo lại")
    ap.add_argument("--json", metavar="TỆP", help="ghi danh sách cặp ra tệp")
    a = ap.parse_args(argv)
    goc = Path(a.goc).expanduser() if a.goc else REPO
    k = do(goc)
    if a.json and k["do_duoc"]:
        Path(a.json).write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8")
    ma = _in(k)
    if not a.ap_dung or ma != 1:
        return ma
    if sys.platform != "darwin":
        print("⚪ thêm bài vào nhóm qua menu chỉ làm được trên macOS")
        return 2
    NE = _nap("_ne_nha", "nap_endnote_chu_de.py")
    kg = NE.nap_khoa_ghi()
    if kg is None or not kg.khoa_giao_dien_khac():
        print("✗ chưa giữ khoá phiên giao diện: chạy nền python3 tools/gan_tag_endnote.py --giu-khoa 30, rồi gọi lại")
        return 2
    ch = NE.doc_cau_hinh()
    en = NE.EndNoteMac(ch["ung_dung"], Path(ch["thu_vien"]))
    for t, r in k["cap"].items():
        loi = them_vao_nhom(en, t, r)
        print(("✗ %s: %s" % (t[:70], loi)) if loi else "✓ %s: %d bài" % (t[:70], len(r)), flush=True)
        if loi and loi != MENU_VANG:
            print("⇒ dừng ở đây: lỗi thao tác thì các nhóm sau cũng hỏng")
            break
    time.sleep(3)
    print("Đo lại trên thư viện:")
    return _in(do(goc))


if __name__ == "__main__":
    sys.exit(main())
