#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THUỐC NÀY BẢO HIỂM Y TẾ CÓ TRẢ KHÔNG, BỘ Y TẾ CÓ HƯỚNG DẪN BỆNH NÀY CHƯA: hiện ngay dưới câu trả lời tại điểm khám.

VÌ SAO CÓ (23/12/2026)
======================
Khuyến cáo trong sổ đến từ hội chuyên khoa quốc tế. Hai câu bác sĩ phải tự tra thêm ở từng lượt khám là «thuốc này quỹ có trả ở
tuyến mình không» và «Bộ Y tế đã có hướng dẫn cho bệnh này chưa, bản nào». Hai câu đó có văn bản gốc, nên đưa về dữ liệu máy đọc:
  `sync/danh-muc-bhyt-thuoc.json`  Phụ lục I Thông tư 20/2022/TT-BYT (1.037 số thứ tự) + tên thuốc đã dò và không thấy trong Phụ lục
  `sync/van-ban-byt.json`          hướng dẫn chẩn đoán và điều trị của Bộ Y tế, kèm từ khoá bệnh

NGUYÊN TẮC
  · Chỉ dẫn tới văn bản: không chép khuyến cáo của Bộ Y tế, không đổi thẻ, không đổi `decision`/`gradeLevel`.
  · Tên thuốc lạ (không nằm trong danh mục và cũng chưa từng dò) ⇒ IM, không nói «không được trả».
  · Dữ liệu là ảnh chụp của văn bản: luôn in ngày kiểm hiệu lực; quá hạn thì nói rõ là chưa kiểm lại.
  · Đọc dữ liệu lỗi ⇒ dòng ⚪ «không đo được»; câu trả lời từ thẻ đã duyệt vẫn hiện nguyên.

TỰ DÒ VĂN BẢN MỚI: `tu_sua_chua.py` gọi `--kiem` mỗi phiên, quá 7 ngày thì phóng `--ghi` ở nền: hỏi cổng văn bản Chính phủ (thông tư
của Bộ Y tế về thuốc và bảo hiểm y tế) và trang phác đồ của Cục Quản lý Khám, chữa bệnh. Văn bản chưa có trong sổ thành việc 🛎.

Dùng:
    python3 tools/tra_bhyt_byt.py "dapagliflozin suy tim"     # in đủ mọi dạng dùng, mọi điều kiện thanh toán
    python3 tools/tra_bhyt_byt.py --ghi | --kiem | --phong-nen
Mã thoát: 0 = xong · 1 = `--kiem` thấy cần dò lại · 2 = KHÔNG ĐO ĐƯỢC.
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import html
import http.cookiejar
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 — stdout bị thay (pytest) thì bỏ qua
        pass

GOC = Path(__file__).resolve().parents[1]
TEP_BHYT = GOC / "sync" / "danh-muc-bhyt-thuoc.json"
TEP_BYT = GOC / "sync" / "van-ban-byt.json"
TEN_ANH = "bhyt-byt.json"
HAN_DO_NGAY = 7          # dò văn bản mới mỗi tuần
HAN_KIEM_NGAY = 30       # quá ngần này ngày không dò được thì nói thẳng là chưa kiểm lại
NAM_CU = 5               # hướng dẫn Bộ Y tế từ ngần này năm trở lên phải nhắc đối chiếu bản hiện hành
TOI_DA_THUOC = 8
TOI_DA_VAN_BAN = 3

# Từ đứng riêng không phải tên thuốc: chất nền, muối, chất nội sinh, tên vi khuẩn trong tên chế phẩm. Chúng chỉ được nhận khi đi cùng cả cụm
# («kali clorid», «acid folic», «vitamin D3»), vì câu lâm sàng nói «kali máu», «albumin niệu», «lipid máu» rất nhiều.
TU_CHUNG = set("""natri kali calci calcium magnesi magnesium sat kem dong mangan crom selen phospho iod acid axit vitamin glucose dextrose fructose
albumin lipid phospholipid protein protease lipase amylase interferon peptid lactat bicarbonat clorid carbonat citrat phosphat sulfat acetat
nitrat gluconat fumarat maleat tartrat succinat mesylat besylat hydroclorid hydrobromid hydroxyd oxyd dioxyd trihydrat dihydrat monohydrat
hydrat prostaglandin surfactant human growth factor factors inhibitor bypassing activity estrogen progesteron hormon insulin immune globulin
immunoglobulin haemophilus influenzae diplococcus pneumoniae klebsiella ozaenae staphylococcus aureus streptococcus pyogenes viridans neisseria
catarrhalis alpha beta omega glycol propylen polyethylen amin plasma valerat benzathin bromid muoi""".split())
MUOI = set("""natri kali calci calcium magnesi sulfat hydroclorid hydrobromid clorid acetat phosphat maleat tartrat succinat mesylat besylat fumarat
citrat nitrat gluconat trihydrat dihydrat monohydrat hydrat dinatri disodium proxetil axetil medoxomil bromid lactat valerat dipropionat
propionat furoat natriclorid""".split())
# Tên thuốc viết bằng chữ có dấu tiếng Việt: chỉ những cụm này, so đúng dấu. Còn lại «khoảng», «diễn giải», «huyết tương», «còn 70» đều là chữ thường.
DAU_CUM_VIET = ("sắt", "kẽm", "than hoạt", "xanh methylen")

# Nhóm thuốc hít: chỉ lấy dạng hít hoặc khí dung, vì cùng hoạt chất còn có dạng xịt mũi, bôi da với tuyến và điều kiện khác.
NHOM_HIT = {"lama", "laba", "ics|corticosteroid hít|corticoid hít"}
RE_HIT = re.compile(r"hít|khí dung|đường hô hấp", re.I)
DUOI_NHOM = r"(?:is?|es?|s| ?ra)?"           # «SGLT2i», «GLP-1 RA», «statins», «kháng aldosterone»
RE_CHUP_MACH = re.compile(r" (?:chụp|chup|cộng hưởng|cong huong|cta|mri|động mạch|dong mach) ")      # «MRA» cũng là chụp cộng hưởng từ mạch máu
NHOM_THUOC: list[tuple[str, str]] = [
    (r"sglt ?2|gliflozin", "dapagliflozin empagliflozin canagliflozin ertugliflozin"),
    (r"glp ?1|đồng vận glp", "liraglutid semaglutid dulaglutid tirzepatid"),
    (r"dpp ?4|gliptin", "sitagliptin linagliptin saxagliptin vildagliptin"),
    (r"sulfonylurea|sulfonylure", "gliclazid glimepirid glibenclamid glipizid"),
    (r"doac|noac|kháng đông đường uống trực tiếp|kháng đông uống trực tiếp", "apixaban rivaroxaban dabigatran edoxaban"),
    (r"arni", "sacubitril"),
    (r"mra|kháng thụ thể mineralocorticoid|kháng aldosteron", "spironolacton eplerenon finerenon"),
    (r"pcsk ?9", "alirocumab evolocumab inclisiran"),
    (r"statin", "atorvastatin rosuvastatin simvastatin pitavastatin"),
    (r"ppi|ức chế bơm proton", "omeprazol esomeprazol pantoprazol rabeprazol lansoprazol"),
    (r"p ?cab", "vonoprazan"),
    (r"jak|ức chế jak", "tofacitinib baricitinib upadacitinib"),
    (r"kháng tnf|ức chế tnf|anti tnf", "adalimumab etanercept infliximab golimumab certolizumab"),
    (r"ức chế il ?17|kháng il ?17", "secukinumab ixekizumab"),
    (r"kháng cgrp|cgrp|gepant", "erenumab fremanezumab galcanezumab rimegepant atogepant"),
    (r"triptan", "sumatriptan rizatriptan zolmitriptan eletriptan"),
    (r"ssri", "sertralin fluoxetin paroxetin escitalopram citalopram fluvoxamin"),
    (r"snri", "venlafaxin duloxetin"),
    (r"gabapentinoid", "gabapentin pregabalin"),
    (r"bisphosphonat", "alendronat risedronat zoledronic ibandronat"),
    (r"lama", "tiotropium umeclidinium glycopyrronium"),
    (r"laba", "formoterol salmeterol indacaterol olodaterol vilanterol"),
    (r"ics|corticosteroid hít|corticoid hít", "budesonid fluticason beclometason mometason"),
    (r"5 ?ari|ức chế 5 alpha reductase", "dutasterid finasterid"),
    (r"chẹn alpha", "tamsulosin alfuzosin doxazosin silodosin terazosin"),
    (r"pde ?5|ức chế pde ?5", "sildenafil tadalafil vardenafil avanafil"),
    (r"ức chế xanthin oxidase|hạ urat|hạ acid uric", "allopurinol febuxostat probenecid"),
    (r"kháng cholinesterase|ức chế cholinesterase", "donepezil rivastigmin galantamin"),
    (r"sắt (?:truyền )?tĩnh mạch|sắt tiêm|truyền sắt|tiêm sắt", "Sắt sucrose"),
    (r"sắt (?:đường )?uống|uống (?:viên )?sắt|viên sắt|bù sắt|bổ sung sắt|sắt nguyên tố", "Sắt sulfat|Sắt fumarat|Sắt (III) hydroxyd polymaltose"),
]


def bo_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower().replace("đ", "d"))
    return "".join(c for c in s if not unicodedata.combining(c))


def khoa_ten(w: str) -> str:
    """Khoá so tên thuốc: bỏ khác biệt chính tả Việt/Anh/Latinh (ph–f, th–t, y–i, ch/k–c, chữ đôi, «e» cuối)."""
    w = re.sub(r"[^a-z0-9]", "", bo_dau(w))
    for a, b in (("ph", "f"), ("th", "t"), ("y", "i"), ("ae", "e"), ("oe", "e"), ("ch", "c"), ("k", "c"), ("qu", "cu")):
        w = w.replace(a, b)
    return re.sub(r"e$", "", re.sub(r"(.)\1+", r"\1", w))


TU_CHUNG_K = {khoa_ten(x) for x in TU_CHUNG}


def khoa_cum(tu: list[str]) -> str:
    """Khoá của một cụm. Vitamin giữ nguyên chữ cái (vitamin K không phải vitamin C); cụm có dấu tiếng Việt giữ dấu."""
    if bo_dau(tu[0]) == "vitamin":
        return "vitamin:" + "".join(bo_dau(x) for x in tu[1:])
    if any(bo_dau(x) != x for x in tu):
        return "viet:" + " ".join(_am_tiet(x) for x in tu)
    return khoa_ten("".join(tu))


def tach_tu(s: str) -> list[str]:
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", s or "").lower())


def _am_tiet(w: str) -> str:
    """Âm tiết có dấu thanh dời về cuối: «hoá» và «hóa», «thuỷ» và «thủy» thành một."""
    thanh, con = "", ""
    for c in unicodedata.normalize("NFD", w):
        if c in "\u0300\u0301\u0303\u0309\u0323":
            thanh += c
        else:
            con += c
    return unicodedata.normalize("NFC", con) + thanh


@functools.lru_cache(maxsize=4)
def nap_bhyt(tep: Path = TEP_BHYT) -> dict:
    """Danh mục + chỉ mục tên. Lỗi đọc để lọt ra ngoài: nơi gọi phải nói «không đo được»."""
    d = json.loads(Path(tep).read_text(encoding="utf-8"))
    chi_muc: dict[str, list[dict]] = {}
    for t in d["thuoc"]:
        phan = [p for p in re.split(r"\s*\+\s*", re.sub(r"\((?!\s*III\s*\))[^)]*\)", " ", t["ten"])) if p.strip()]
        ngoac = [n for n in re.findall(r"\(([^)]*)\)", t["ten"]) if len(phan) == 1]
        for p in phan + [x for n in ngoac for x in re.split(r"[,;]| hay ", n)]:
            for k in _khoa_thanh_phan(p):
                ds = chi_muc.setdefault(k, [])
                if t not in ds:
                    ds.append(t)
    khong = {khoa_ten(x): x for x in d["khong_co"]}
    khac = {khoa_ten(a): khoa_ten(b) for a, b in d["ten_khac"].items()}
    return {"d": d, "chi_muc": chi_muc, "khong": khong, "khac": khac}


def _khoa_thanh_phan(p: str) -> set[str]:
    """Các khoá nhận ra một hoạt chất: cả cụm, cụm bỏ muối ở cuối, và chữ đầu nếu chữ đó là tên riêng của thuốc."""
    tu = tach_tu(p)
    if not tu:
        return set()
    if any(bo_dau(x) != x for x in tu):
        return {khoa_cum(tu)} if " ".join(tu).startswith(DAU_CUM_VIET) else set()
    if bo_dau(tu[0]) == "vitamin":
        return {khoa_cum(tu)} if len(tu) > 1 else set()
    ra = {khoa_ten("".join(tu))} if len(tu) > 1 or khoa_ten(tu[0]) not in TU_CHUNG_K else set()
    loi = list(tu)
    while len(loi) > 1 and bo_dau(loi[-1]) in MUOI:
        loi.pop()
    if not (len(loi) == 1 and khoa_ten(loi[0]) in TU_CHUNG_K):
        ra.add(khoa_ten("".join(loi)))
    if khoa_ten(tu[0]) not in TU_CHUNG_K and len(bo_dau(tu[0])) >= 5:
        ra.add(khoa_ten(tu[0]))
    if bo_dau(tu[0]) in ("insulin",):
        ra.add(khoa_ten(tu[0]))
    if len(tu) >= 2 and bo_dau(tu[-1]) == "acid":            # «Acetylsalicylic acid» ↔ «acid acetylsalicylic»
        ra.add(khoa_ten("acid" + "".join(tu[:-1])))
    elif len(tu) >= 2 and bo_dau(tu[0]) == "acid":
        ra.add(khoa_ten("".join(tu[1:]) + "acid"))
        if len(bo_dau(tu[1])) >= 7:
            ra.add(khoa_ten(tu[1]))
    return {k for k in ra if len(k) >= 4}


def thuoc_trong_cau(van_ban: str, b: dict, mo_nhom: bool = True) -> list[dict]:
    """Thuốc nêu trong câu, theo thứ tự xuất hiện: {"ten", "hang": [...]} hoặc {"ten", "hang": []} khi đã dò và không có trong Phụ lục I.
    `mo_nhom`: «SGLT2i», «statin» mở ra từng thuốc của nhóm. Chỉ dùng cho câu hỏi; chữ của thẻ nhắc một nhóm (vd «giảm liều sulfonylurea»)
    không có nghĩa là bác sĩ đang tính kê cả nhóm đó."""
    tu = tach_tu(van_ban)
    ra, da = [], set()

    def them(ten: str, k: str, vi_tri: int) -> bool:
        k = b["khac"].get(k, k)
        hang = b["chi_muc"].get(k)
        if hang is None and k not in b["khong"]:
            return False
        dau = tuple(sorted(id(h) for h in hang)) if hang else k
        if dau not in da:
            da.add(dau)
            ra.append({"ten": ten, "hang": hang or [], "vi_tri": vi_tri})
        return True

    i = 0
    while i < len(tu):
        for n in (4, 3, 2, 1):
            cum = tu[i:i + n]
            if len(cum) < n:
                continue
            k = khoa_cum(cum)
            if n == 1:
                if k not in b["khac"] and k != "insulin" and (len(cum[0]) < 5 or k in TU_CHUNG_K):
                    continue
            elif k in b["khac"] and len(k) < 6 or (bo_dau(cum[0]) != "vitamin" and min(len(cum[0]), len(cum[-1])) < 2 and cum[0] not in ("n", "l")):
                continue                                      # «as a» không phải ASA; «a amiodarone» là chữ lẻ dính vào tên thuốc
            if them(" ".join(cum), k, i):
                i += n - 1
                break
        i += 1
    chuoi = " " + " ".join(tu) + " "
    for mau, ds in NHOM_THUOC if mo_nhom else []:
        m = re.search(r" (?:%s)%s " % (mau, DUOI_NHOM), chuoi)
        if m and not (m.group(0).startswith(" mra") and RE_CHUP_MACH.search(chuoi)):
            for x in (ds.split("|") if ds.startswith("Sắt") else ds.split()):
                n = len(ra)
                them(x, khoa_cum(tach_tu(x)), len(tu) + m.start())
                if mau in NHOM_HIT and len(ra) > n and ra[-1]["hang"]:
                    hit = [h for h in ra[-1]["hang"] if RE_HIT.search(h["duong"])]
                    ra[-1].update({"hang": hit} if hit else {"hang": [], "ten": x + " dạng hít"})
    return ra


def hang_cua_thuoc(t: dict) -> list[dict]:
    """Dòng danh mục của một thuốc: có dạng đơn chất thì dùng dạng đơn chất, không thì các dạng phối hợp."""
    don = [h for h in t["hang"] if "+" not in h["ten"]]
    return sorted(don or t["hang"], key=lambda h: ("Uống" not in h["duong"], h["duong"].startswith("Tiêm"), h["stt"]))


def gon_dieu_kien(s: str, n: int = 170) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    s = re.sub(r"^Quỹ bảo hiểm y tế thanh toán (?=\d+%)", "quỹ trả ", s)
    s = re.sub(r"Quỹ bảo hiểm y tế thanh toán", "quỹ trả khi" if not re.search(r"thanh toán (theo|tại|điều trị|trong)", s) else "quỹ trả", s)
    s = s.rstrip(" .")
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(" ,;:") + " …"


def dong_thuoc(ds: list[dict], b: dict, du: bool = False) -> list[str]:
    """Các dòng thuốc, gom những thuốc có cùng đường dùng, tuyến và điều kiện."""
    muc_chu = b["d"]["_muc"]
    gom: dict[tuple, list[str]] = {}
    khong = []
    for t in ds:
        if not t["hang"]:
            khong.append(t["ten"])
            continue
        hang = hang_cua_thuoc(t)
        phoi = all("+" in h["ten"] for h in hang)
        for h in (hang if du else hang[:2]):
            ten = h["ten"] if (phoi or du) else t["ten"]
            k = (h["duong"].lower(), h["muc"], h.get("ghi_chu", ""), h["stt"] if h.get("ghi_chu") and len(h["ghi_chu"]) > 170 else 0)
            if ten not in gom.setdefault(k, []):
                gom[k].append(ten)
    ra = []
    for (duong, muc, gc, stt), ten in gom.items():
        dk = gon_dieu_kien(gc, 2000 if du else 170)
        ra.append(f"{', '.join(ten)} ({duong}): {muc_chu[str(muc)]}" + (f". Điều kiện: {dk}" if dk else "") + (f" (xem đủ ở số {stt} Phụ lục I)" if stt and not du else ""))
    if khong:
        ra.append(f"{', '.join(khong)}: không có trong danh mục")
    return ra


@functools.lru_cache(maxsize=4)
def nap_byt(tep: Path = TEP_BYT) -> dict:
    return json.loads(Path(tep).read_text(encoding="utf-8"))


def van_ban_khop(cau: str, d: dict) -> list[dict]:
    """Hướng dẫn Bộ Y tế khớp bệnh trong câu. Từ khoá nằm lọt trong từ khoá dài hơn đã khớp thì bỏ («đái tháo đường» trong «tiền đái tháo đường»)."""
    tu = tach_tu(re.sub(r"\bt[yý]p\b|\btype\b", "típ", unicodedata.normalize("NFC", cau or ""), flags=re.I))
    co_dau = any(bo_dau(w) != w for w in tu)
    chuan = _am_tiet if co_dau else bo_dau
    cau_ch = [chuan(w) for w in tu]
    for c in d.get("_cum_bo_qua", []):                        # «thiếu máu cục bộ» không phải bệnh thiếu máu
        cc = [chuan(w) for w in tach_tu(c)]
        for i in range(len(cau_ch) - len(cc) + 1):
            if cau_ch[i:i + len(cc)] == cc:
                cau_ch[i:i + len(cc)] = [""] * len(cc)
    khop: list[tuple[int, int, dict]] = []
    for m in d["muc"]:
        if m.get("thay_boi"):
            continue
        tot = None
        for k in m["tu_khoa"]:
            tk = tach_tu(k)
            if not co_dau and len(tk) == 1 and (bo_dau(tk[0]) != tk[0] or (len(tk[0]) <= 3 and re.search(r"[aeiouy]", tk[0]))):
                continue                                      # câu gõ không dấu: «soi» có thể là sởi, «hen» có thể là hẹn
            kk = [chuan(w) for w in tk]
            for i in range(len(cau_ch) - len(kk) + 1):
                if cau_ch[i:i + len(kk)] == kk and (tot is None or len(kk) > tot[1] - tot[0]):
                    tot = (i, i + len(kk))
        if tot:
            khop.append((tot[0], tot[1], m))
    giu = [x for x in khop if not any(y[0] <= x[0] and x[1] <= y[1] and (y[1] - y[0]) > (x[1] - x[0]) for y in khop)]
    moi_nhat: dict[str, tuple[int, int, dict]] = {}
    for x in giu:
        c = x[2]["chu_de"]
        if c not in moi_nhat or x[2]["ngay"] > moi_nhat[c][2]["ngay"]:
            moi_nhat[c] = x
    return [x[2] for x in sorted(moi_nhat.values(), key=lambda x: (bool(x[2].get("chung")), x[0], -int(x[2]["ngay"].replace("-", ""))))]


def _ngay_vn(s: str) -> str:
    return "/".join(reversed(s[:10].split("-")))


def dong_van_ban(ds: list[dict], hom_nay: dt.date) -> list[str]:
    ra = []
    for m in ds:
        s = f"{m['so']} ({_ngay_vn(m['ngay'])}), {m['ten']}"
        if m.get("sua_doi_boi"):
            s += f"; đã sửa đổi bởi {m['sua_doi_boi']}"
        if m.get("chung"):
            s += "; sách chung nhiều bệnh, tìm chương tương ứng"
        tuoi = (hom_nay - dt.date.fromisoformat(m["ngay"])).days // 365
        if tuoi >= NAM_CU:
            s += f"; ban hành đã {tuoi} năm, đối chiếu hướng dẫn hiện hành"
        ra.append(s)
    return ra


def doc_anh(state: Path) -> dict | None:
    try:
        d = json.loads((state / TEN_ANH).read_text(encoding="utf-8"))
        dt.date.fromisoformat(d["ngay"])
        return d if isinstance(d.get("moi"), list) and isinstance(d.get("hong"), list) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def ngay_kiem(b: dict, state: Path) -> tuple[str, list[dict]]:
    """(ngày kiểm hiệu lực gần nhất, thông tư mới chưa đối chiếu). Ngày của ảnh chụp chỉ tính khi lượt dò cổng Chính phủ chạy được."""
    ngay = b["d"]["_hieu_luc"]["kiem_ngay"]
    a = doc_anh(state)
    if not a:
        return ngay, []
    if "thong_tu" not in a["hong"]:
        ngay = max(ngay, a["ngay"])
    biet = set(b["d"]["_hieu_luc"]["da_biet"])
    return ngay, [x for x in a["moi"] if x.get("loai") == "thong_tu" and x["so"] not in biet]


def tra(cau: str, the: list[str] | None = None, chu_de: list[str] | None = None, state: Path | None = None, hom_nay: dt.date | None = None,
        tep_bhyt: Path = TEP_BHYT, tep_byt: Path = TEP_BYT) -> dict:
    """Kết quả cho một câu hỏi. `the` = chữ khuyến cáo của các thẻ đang hiện, `chu_de` = tên chủ đề của thẻ (chỉ dùng khi câu hỏi không nêu bệnh)."""
    hom_nay, state = hom_nay or dt.date.today(), state or GOC / "state"
    ra: dict = {"thuoc": [], "van_ban": [], "loi": []}
    try:
        b = nap_bhyt(tep_bhyt)
        ds = thuoc_trong_cau(cau, b)
        da = {t["ten"] for t in ds} | {tuple(id(h) for h in t["hang"]) for t in ds if t["hang"]}
        for t in thuoc_trong_cau(" . ".join(the or []), b, mo_nhom=False):
            if t["ten"] not in da and tuple(id(h) for h in t["hang"]) not in da:
                ds.append(t)
        ra["thuoc"], ra["b"] = ds, b
        ra["ngay_kiem"], ra["thong_tu_moi"] = ngay_kiem(b, state)
        ra["qua_han"] = (hom_nay - dt.date.fromisoformat(ra["ngay_kiem"])).days > HAN_KIEM_NGAY
    except (OSError, ValueError, KeyError, TypeError) as e:
        ra["loi"].append(f"danh mục thuốc bảo hiểm y tế ({type(e).__name__})")
    try:
        d = nap_byt(tep_byt)
        ra["van_ban"] = van_ban_khop(cau, d) or next((v for v in (van_ban_khop(c, d) for c in chu_de or []) if v), [])
    except (OSError, ValueError, KeyError, TypeError) as e:
        ra["loi"].append(f"danh sách hướng dẫn Bộ Y tế ({type(e).__name__})")
    ra["hom_nay"] = hom_nay
    return ra


def dong(kq: dict, du: bool = False) -> list[str]:
    """Các dòng in dưới câu trả lời; rỗng khi không có thuốc hay bệnh nào nhận ra được."""
    ra = [f"    ⚪ KHÔNG ĐỌC ĐƯỢC {x}: 'chưa biết', không phải 'không có'." for x in kq["loi"]]
    if kq["thuoc"]:
        hl = kq["b"]["d"]["_hieu_luc"]
        ds = kq["thuoc"] if du else kq["thuoc"][:TOI_DA_THUOC]
        ra.append(f"    💊 Bảo hiểm y tế trả thuốc ({hl['van_ban']}, Phụ lục I; kiểm hiệu lực {_ngay_vn(kq['ngay_kiem'])}):")
        ra += ["       • " + x for x in dong_thuoc(ds, kq["b"], du)]
        if len(ds) < len(kq["thuoc"]):
            ra.append(f"       (còn {len(kq['thuoc']) - len(ds)} thuốc nữa: python3 tools/tra_bhyt_byt.py \"<tên thuốc>\")")
        if any(h["muc"] < 3 for t in ds for h in hang_cua_thuoc(t)):
            ra.append("       " + hl["vuot_hang"])
        if kq["thong_tu_moi"]:
            x = kq["thong_tu_moi"][0]
            ra.append(f"       🟠 Có thông tư mới chưa đối chiếu: {x['so']} ({_ngay_vn(x['ngay'])}). Danh mục trên có thể đã thay đổi, xem văn bản trước khi kê.")
        elif kq["qua_han"]:
            ra.append(f"       ⚪ Hiệu lực đã quá {HAN_KIEM_NGAY} ngày chưa kiểm lại; Bộ Y tế đang soạn danh mục thay thế.")
    if kq["van_ban"]:
        vb = kq["van_ban"] if du else kq["van_ban"][:TOI_DA_VAN_BAN]
        ra.append("    🏛 Hướng dẫn của Bộ Y tế về bệnh này:")
        ra += ["       • " + x for x in dong_van_ban(vb, kq["hom_nay"])]
    if kq["thuoc"] or kq["van_ban"]:
        ra.append("       (máy trích từ văn bản, chưa qua người kiểm; quyết định theo văn bản gốc và danh mục của cơ sở)")
    return ra


# ───────────────────────────── dò văn bản mới ─────────────────────────────
CONG = "https://vanban.chinhphu.vn/he-thong-van-ban?classid=1&orggroupid=4"
KCB = ("https://kcb.vn/phac-do", "https://kcb.vn/van-ban")
MA_BO_Y_TE = "19"


def _mo(op, req, han: int = 45) -> str:
    with op.open(req, timeout=han) as r:
        return r.read().decode("utf-8", "ignore")


def doc_bang_van_ban(trang: str) -> list[dict]:
    """Hàng kết quả của cổng văn bản Chính phủ: số hiệu, ngày ban hành, trích yếu."""
    ra = []
    for so, ngay, ten in re.findall(r'<span class="code">\s*([^<]+?)\s*</span>.*?<span class="issued-date">\s*(\d+/\d+/\d+)\s*</span>.*?<span class="substract">\s*(.*?)\s*</span>', trang, re.S):
        n, t, nam = (int(x) for x in ngay.split("/"))
        ra.append({"so": so.strip(), "ngay": f"{nam:04d}-{t:02d}-{n:02d}", "ten": re.sub(r"\s+", " ", html.unescape(ten)).strip()})
    return ra


def hoi_thong_tu(tu_khoa: str, nghi: float = 1.5) -> list[dict]:
    """Tìm văn bản của Bộ Y tế trên cổng Chính phủ bằng đúng ô tìm kiếm công khai của trang."""
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    op.addheaders = [("User-Agent", "ebm-copilot/1.0")]
    trang = _mo(op, CONG)
    an = {}
    for the in re.findall(r'<input[^>]*type="hidden"[^>]*>', trang):
        ten, gt = re.search(r'name="([^"]+)"', the), re.search(r'value="([^"]*)"', the)
        if ten:
            an[ten.group(1)] = html.unescape(gt.group(1)) if gt else ""
    o = {x: re.search(r'name="([^"]*%s)"' % x, trang) for x in ("drdDocCategory", "drdDocOrg", "drdDocYear", "txtSearchKeyword", "drdRecordPerPage", "btnSearch")}
    if not all(o.values()):
        raise ValueError("trang tìm kiếm đã đổi cấu trúc")
    nut = re.search(r'<input[^>]*name="[^"]*btnSearch"[^>]*value="([^"]*)"', trang)
    gt = {"drdDocCategory": "0", "drdDocOrg": MA_BO_Y_TE, "drdDocYear": "0", "txtSearchKeyword": tu_khoa, "drdRecordPerPage": "50",
          "btnSearch": html.unescape(nut.group(1)) if nut else ""}
    an.update({o[k].group(1): v for k, v in gt.items()})
    time.sleep(nghi)
    return doc_bang_van_ban(_mo(op, urllib.request.Request(CONG, data=urllib.parse.urlencode(an).encode())))


def ma_qd(m: dict) -> str:
    """Số quyết định của Bộ Y tế đánh lại từ đầu mỗi năm (3312/QĐ-BYT có cả bản 2015 và 2024) ⇒ định danh phải kèm năm."""
    return f"{m['so']} {m['ngay'][:4]}"


def qd_da_biet(d: dict) -> set[str]:
    return {ma_qd(m) for m in d["muc"]} | set(d["_da_xet"])


def doc_quyet_dinh(trang: str) -> list[dict]:
    """Quyết định QĐ-BYT ban hành hướng dẫn chẩn đoán, điều trị trên trang Cục Quản lý Khám, chữa bệnh."""
    chu = html.unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"(?s)<(script|style).*?</\1>", "", trang)))
    ra, da = [], set()
    for dong_ in chu.split("\n"):
        m = re.search(r"Quyết định(?: số)?\s*(\d+)\s*/\s*Q[ĐÐ]-BYT.*?ngày\s*(\d+)\s*(?:/|tháng)\s*(\d+)\s*(?:/|năm)\s*(\d{4})(.*)", dong_)
        if m and re.search(r"[Hh]ướng dẫn.{0,40}(chẩn đoán|điều trị|xử trí|dự phòng)", m.group(5)) and "tạm thời" not in m.group(5):
            x = {"so": f"{m.group(1)}/QĐ-BYT", "ngay": f"{int(m.group(4)):04d}-{int(m.group(3)):02d}-{int(m.group(2)):02d}", "ten": m.group(5).strip(' .“”"')[:200]}
            if ma_qd(x) not in da:
                da.add(ma_qd(x))
                ra.append(x)
    return ra


def _tai(url: str) -> str:
    return _mo(urllib.request.build_opener(), urllib.request.Request(url, headers={"User-Agent": "ebm-copilot/1.0"}))


def do_moi(hoi=hoi_thong_tu, tai=_tai, tep_bhyt: Path = TEP_BHYT, tep_byt: Path = TEP_BYT) -> tuple[list[dict], list[str]]:
    """(văn bản chưa có trong sổ, làn không dò được). Mỗi làn có chim báo: không thấy lại văn bản đã biết ⇒ coi là hỏng, không coi là «không có mới»."""
    hl, moi, hong = nap_bhyt(tep_bhyt)["d"]["_hieu_luc"], [], []
    biet = set(hl["da_biet"])
    thay: dict[str, dict] = {}
    try:
        for tk in ("thuốc hóa dược", "bảo hiểm y tế"):
            hang = [x for x in hoi(tk) if x["so"].endswith("/TT-BYT")]
            if not any(x["so"] == "37/2024/TT-BYT" for x in hang):
                raise ValueError(f"tìm «{tk}» không thấy lại 37/2024/TT-BYT")
            thay.update({x["so"]: x for x in hang})
        moi += [{**x, "loai": "thong_tu"} for x in thay.values() if x["so"] not in biet and x["ngay"] > hl["ngay_ban_hanh"]]
    except Exception:  # noqa: BLE001 — mạng, đổi trang: ghi làn hỏng, không suy ra «không có mới»
        hong.append("thong_tu")
    so_biet = qd_da_biet(nap_byt(tep_byt))
    try:
        qd: dict[str, dict] = {}
        for u in KCB:
            qd.update({ma_qd(x): x for x in doc_quyet_dinh(tai(u))})
        if not any(s in so_biet for s in qd):
            raise ValueError("trang phác đồ không còn quyết định nào đã biết")
        moi += [{**x, "loai": "huong_dan"} for s, x in qd.items() if s not in so_biet]
    except Exception:  # noqa: BLE001
        hong.append("huong_dan")
    return sorted(moi, key=lambda x: x["ngay"], reverse=True), hong


def ghi_anh(state: Path, hom_nay: dt.date, **kw) -> dict:
    moi, hong = do_moi(**kw)
    cu = doc_anh(state)
    if cu:                                                     # làn hỏng giữ văn bản mới của lượt trước, không xoá dấu vết
        moi += [x for x in cu["moi"] if x.get("loai") in hong and ma_qd(x) not in {ma_qd(y) for y in moi}]
    if len(hong) == 2 and cu:
        d = {**cu, "moi": moi, "hong": hong, "thu_gan_nhat": hom_nay.isoformat()}
    else:
        d = {"ngay": hom_nay.isoformat(), "thu_gan_nhat": hom_nay.isoformat(), "moi": moi, "hong": hong}
    state.mkdir(parents=True, exist_ok=True)
    tam = state / (TEN_ANH + f".{os.getpid()}.tam")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tam, state / TEN_ANH)
    return d


def can_lam_moi(state: Path, hom_nay: dt.date) -> str:
    """Lý do phải dò lại; rỗng khi chưa cần. Máy không có thư mục state (CI, bản sao) ⇒ không dò."""
    if not state.is_dir():
        return ""
    a = doc_anh(state)
    if a is None:
        return "chưa dò lần nào"
    lan_cuoi = dt.date.fromisoformat(str(a.get("thu_gan_nhat") or a["ngay"]))
    cho = 1 if a["hong"] else HAN_DO_NGAY
    return f"lần dò gần nhất {_ngay_vn(lan_cuoi.isoformat())}" + (" còn làn hỏng" if a["hong"] else "") if (hom_nay - lan_cuoi).days >= cho else ""


def phong_nen(spawner=None) -> bool:
    """Phóng `--ghi` tách nền; khoá 30 phút. Test và máy tắt bằng biến môi trường thì không phóng."""
    if spawner is None and (os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("EBM_KHONG_PHONG_NEN")):
        return False
    khoa = Path.home() / ".claude" / "ebm-khoa" / "bhyt-byt.khoa"
    try:
        if khoa.exists() and time.time() - khoa.stat().st_mtime < 1800:
            return False
        khoa.parent.mkdir(parents=True, exist_ok=True)
        khoa.write_text(str(os.getpid()), encoding="utf-8")
        kw = {"creationflags": 0x00000008 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
        (spawner or subprocess.Popen)([sys.executable, "-B", str(Path(__file__).resolve()), "--ghi"], cwd=str(GOC), stdin=subprocess.DEVNULL,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)
        return True
    except OSError:
        return False


def viec(state: Path, hom_nay: dt.date) -> tuple[list[tuple[int, str, str, str]], list[str], list[str]]:
    """(việc, dòng ⓘ, dòng ⚪) cho hòm việc. Chỉ đọc ảnh chụp."""
    lenh = "python3 tools/tra_bhyt_byt.py --ghi"
    try:
        b, d = nap_bhyt(), nap_byt()
    except (OSError, ValueError, KeyError) as e:
        return [], [], [f"danh mục bảo hiểm y tế và hướng dẫn Bộ Y tế — không đọc được dữ liệu ({type(e).__name__})"]
    a = doc_anh(state)
    if a is None:
        return [], [], [f"văn bản mới của Bộ Y tế — chưa dò lần nào ({lenh})"]
    ngay, tt = ngay_kiem(b, state)
    biet = qd_da_biet(d)
    hd = [x for x in a["moi"] if x.get("loai") == "huong_dan" and ma_qd(x) not in biet]
    ra, chua = [], []
    if tt:
        ra.append((1, "🛎", f"{len(tt)} thông tư mới của Bộ Y tế về thuốc hoặc bảo hiểm y tế ({'; '.join(x['so'] for x in tt[:3])}): đọc văn bản; là danh mục mới "
                   "thì dựng lại sync/danh-muc-bhyt-thuoc.json, không phải thì thêm số vào «da_biet»", lenh))
    if hd:
        ra.append((2, "🛎", f"{len(hd)} hướng dẫn chẩn đoán, điều trị mới của Bộ Y tế chưa vào sổ ({'; '.join(x['so'] for x in hd[:3])}): đọc, ghi vào "
                   "sync/van-ban-byt.json", lenh))
    if (hom_nay - dt.date.fromisoformat(ngay)).days > HAN_KIEM_NGAY:
        chua.append(f"hiệu lực danh mục thuốc bảo hiểm y tế — kiểm lần cuối {_ngay_vn(ngay)}")
    ten = {"thong_tu": "cổng văn bản Chính phủ", "huong_dan": "trang phác đồ kcb.vn"}
    if a["hong"]:
        chua.append("văn bản mới của Bộ Y tế — không dò được " + ", ".join(ten.get(x, x) for x in a["hong"]))
    return ra, [f"Danh mục thuốc bảo hiểm y tế kiểm hiệu lực {_ngay_vn(ngay)}; {len(d['muc'])} hướng dẫn Bộ Y tế trong sổ, {len(tt) + len(hd)} văn bản mới chưa đọc"], chua


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Thuốc được bảo hiểm y tế trả và hướng dẫn của Bộ Y tế theo tên thuốc, tên bệnh")
    ap.add_argument("cau", nargs="*", help="tên thuốc, tên bệnh hoặc câu hỏi")
    ap.add_argument("--state", help="thư mục ảnh chụp (mặc định state/)")
    ap.add_argument("--ghi", action="store_true", help="dò văn bản mới và ghi ảnh chụp")
    ap.add_argument("--kiem", action="store_true", help="có cần dò lại không (mã 1 = cần)")
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ghi ở nền")
    a = ap.parse_args(argv)
    state = Path(a.state) if a.state else GOC / "state"
    if a.phong_nen:
        print("Đã phóng nền." if phong_nen() else "Không phóng nền (đang có lượt khác hoặc bị tắt).")
        return 0
    if a.kiem:
        ly_do = can_lam_moi(state, dt.date.today())
        print(f"Cần dò lại: {ly_do}." if ly_do else "Chưa cần dò lại, hoặc máy này không có thư mục state.")
        return 1 if ly_do else 0
    if a.ghi:
        try:
            d = ghi_anh(state, dt.date.today())
        except (OSError, ValueError, KeyError) as exc:
            print(f"⚪ Không đo được: {exc}")
            return 2
        for x in d["moi"]:
            print(f"🛎 {x['so']} ({_ngay_vn(x['ngay'])}) {x['ten'][:160]}")
        print(f"Văn bản mới chưa vào sổ: {len(d['moi'])}." + (f" ⚪ Làn không dò được: {', '.join(d['hong'])}." if d["hong"] else ""))
        return 2 if len(d["hong"]) == 2 else 0
    cau = " ".join(a.cau).strip()
    if not cau:
        ap.print_help()
        return 2
    kq = tra(cau, state=state)
    ds = dong(kq, du=True)
    print("\n".join(ds) if ds else "Không nhận ra tên thuốc hay tên bệnh nào có trong dữ liệu. Đây không phải lời khẳng định «không được trả» hay «chưa có hướng dẫn».")
    return 2 if kq["loi"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
