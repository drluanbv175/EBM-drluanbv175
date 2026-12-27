#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SỐ MŨ TRONG THƯ VIỆN ENDNOTE: hàm chuẩn chữ chung cho mọi đường ghi EndNote, kèm công cụ sửa bản ghi đã nạp (27/12/2026).

Lời bác sĩ 27/12/2026: «số chú thích hoặc số mũ đôi phải đúng chuẩn định dạng» · «Tất cả vấn đề chỉnh bày phải đúng chuẩn định dạng».

ĐO TRƯỚC KHI LÀM (27/12/2026, bản chép 8.719 bản ghi): 645 abstract gốc và 210 khối tiếng Việt viết dính số mũ («kg/m2», «109/L», «I2 = 45%»),
14 tên bài hiện thẻ thô («<scp>»), khoảng 400 chỗ theo kiểu cũ của PubMed ghi số mũ và chỉ số dưới trong ngoặc («1.73 m(2)», «I(2) = 0%»,
«FEV(1)», «HbA(1c)»), và abstract nạp qua Europe PMC trước bản vá bị tách rời («10 9 /L», «HbA 1c»).

HAI PHẦN
1. `chuan(s)`: mọi chữ ghi vào EndNote đi qua đây (`nap_endnote_chu_de.py` lúc nạp, `tom_tat_endnote_vi.py` lúc ghi khối tiếng Việt), nên lượt ghi
   sau không đưa «m2» trở lại. Bỏ ngoặc kiểu cũ theo DANH SÁCH TRẮNG `NGOAC_CU` rồi đổi theo bảng `KY_HIEU` của `so_mu.py`. Giữ nguyên «HBsAg(+)»,
   «16(10):775» (tập, số tạp chí), «t(26) = 1,2» (bậc tự do), «Lp(a)», «factor(s)».
2. Công cụ sửa thư viện (CHẠY KHÔ mặc định): đọc Title và Abstract từ bản chép của `sdb.eni`, tải bản PubMed của từng PMID. Hai bản trùng nhau từng chữ,
   từng số mà khác số mũ hay khoảng trắng ⇒ lấy bản PubMed (đúng số mũ của bài, không phải đoán); khác chữ ⇒ GIỮ chữ đang có, chỉ đổi dạng ký tự
   bằng `chuan`. Khối tiếng Việt chỉ đổi dạng ký tự. Không thêm, không bớt chữ hay số nào: chốt `cung_chu` chạy trước mỗi lệnh ghi.

An toàn: sao lưu `sdb.eni` trước (`tom_tat_endnote_vi.sao_luu_thu_vien`) · đọc lại trường qua EndNote ngay trước khi ghi, trường khác lúc đo thì bỏ qua ·
ô có chữ đậm, nghiêng riêng thì không ghi (AppleScript chỉ nhận chữ thường nên sẽ mất định dạng), chỉ báo · ghi lô 25 rồi đọc lại · không mở, không
đóng EndNote, không xoá bản ghi, không sửa thẳng `sdb.eni`.

Dùng:
  python3 tools/so_mu_endnote.py                       # chạy khô: đếm và in ví dụ
  python3 tools/so_mu_endnote.py --khong-mang          # không tải PubMed, chỉ đổi dạng ký tự theo mẫu
  python3 tools/so_mu_endnote.py --pmid 23713578 …     # chỉ các PMID này
  python3 tools/so_mu_endnote.py --ap-dung             # ghi thật
Mã thoát: 0 không còn ô cần sửa · 1 còn ô cần sửa (chạy khô) hoặc có lỗi ghi · 2 không đo được. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

TOOLS = Path(__file__).resolve().parent
MA_OK, MA_CON_VIEC, MA_KHONG_DO = 0, 1, 2
LO_GHI = 25


def _nap(ten: str, tep: str):
    m = sys.modules.get(ten)
    if m is None:
        sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
        m = importlib.util.module_from_spec(sp)
        sys.modules[ten] = m
        sp.loader.exec_module(m)
    return m


SM = _nap("_so_mu_cua_endnote", "so_mu.py")

# ── 1. chuẩn chữ ──────────────────────────────────────────────────────────────────────────────────────────────────
# Mỗi mẫu có hai nhóm: (1) giữ nguyên, (2) phần trong ngoặc. «True» ⇒ nhóm (2) thành ký tự mũ, «False» ⇒ chỉ số dưới viết liền («FEV1», «CO2»).
_D = r"(?:^|[^A-Za-zÀ-ỹ0-9])"                       # gốc chữ phải đứng đầu từ
_DV = r"(?:kg|mg|g|L|l|dL|dl|mL|ml|min|hr?|sec|s|days?|d|weeks?|wk|months?|years?|yr|pt|patients?|mol|mmol|cm|mm|m)"
NGOAC_CU = (
    # chỉ số dưới
    (r"((?:^|[^A-Za-zÀ-ỹ])(?:Ptc|Pet|Pa|P|ET|Tc)?CO|%s(?:Sp|Sa|Sv|Sc|Pa|P|Fi|V|D|N|S|HC)?O)\(([23])\)" % _D, False),
    (r"(O2O)\((3)\)", False),                                                       # «O(2)O(3)» của ozon trị liệu
    (r"(%s[HN])\((2)\)(?=O(?![a-z]))" % _D, False),
    (r"(%sFEV)\(([0-9](?:\.[0-9])?)\)" % _D, False),
    (r"(HbA|%sA)\((1c)\)" % _D, False),
    (r"((?:[Aa]lpha|[Bb]eta|[Gg]amma|[αβγ]))\(([0-9])\)", False),
    (r"(CHADS|CHA)\((2)\)", False),
    (r"(CHA2DS)\((2)\)", False),
    (r"(P2Y)\(([0-9]{1,2})\)", False),
    (r"(%s(?:MT|5-HT))\(([0-9][A-F]?)\)" % _D, False),
    (r"(%s[VDH])\(([1-4][ab]?)\)(?=[-\s](?:receptor|antagonist|blocker|agonist))" % _D, False),
    (r"(%s(?:[CTQVE]|VO2|AUC))\((max|min|peak)\)" % _D, False),
    (r"(%sT)\(([34])\)(?!\s*=)" % _D, False),
    (r"(%s(?:IC|EC|ED|LD|MIC))\(([0-9]{2,3})\)" % _D, False),
    (r"((?:[Vv]itamin [ABDK]|PG[A-I]|TX[AB]|LT[B-E]|[Pp]rostaglandin [A-HJ]|[Tt]hromboxane [AB]|[Ll]eukotriene [B-E]))\(([0-9]{1,2})\)", False),
    (r"([0-9])\((st|nd|rd|th)\)", False),
    # số mũ
    (r"((?:^|[^A-Za-zÀ-ỹ])[cdkmµμ]?m)\(([23])\)", True),
    (r"(%s(?<!lass )(?<!ype )(?<!tage )(?<!rade )(?<!andin )[IRr])\((2)\)" % _D, True),
    (r"(%s(?:[Cc]hi|[Tt]au|[Ee]ta|[χτη]))\((2)\)" % _D, True),
    (r"(%sT)\((2)\)(?=\s*=\s*0)" % _D, True),                                     # «T(2) = 0.07»: PubMed viết τ² bằng chữ T
    (r"(%sABCD)\((2)\)" % _D, True),
    (r"((?:^|[^0-9.,])10)\(([-−–][0-9]{1,2})\)", True),
    (r"([×xX*]\s?10)\(([0-9]{1,2})\)", True),
    (r"((?:^|[^0-9.,])10)\(([0-9]{1,2})\)(?=\s*CFU|\s+(?:or|and|to)\s+[≥≤<>]?\s?10\([0-9]{1,2}\)[^:;,]{0,24}CFU)", True),
    (r"((?:^|[^A-Za-zÀ-ỹ])%s|[a-z]\])\(([-−–][123])\)" % _DV, True),
    (r"(%s(?:Na|K|H|Li))\((\+)\)" % _D, True),
    (r"(%s(?:Ca|Mg|Zn|Fe|Cu))\(([23]\+)\)" % _D, True),
    (r"(%s(?:Cl|HCO3))\(([-−–])\)" % _D, True),
)
_RX_NGOAC = tuple((re.compile(rx), mu) for rx, mu in NGOAC_CU)
_CO_NGOAC = re.compile(r"[A-Za-zµμα-ωΑ-Ω0-9\]]\((?:[0-9+−–-]|max|min|peak|st|nd|rd|th)")
_GIU = re.compile(r"((?:https?://|www\.)\S+|\b10\.[0-9]{4,9}/\S+)")             # đường dẫn, DOI: giữ từng ký tự
_NANG = str.maketrans("0123456789+-−–", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻")


def bo_ngoac(s: str) -> str:
    """Kiểu cũ của PubMed ghi số mũ, chỉ số dưới trong ngoặc ⇒ dạng đúng: «m(2)» ⇒ «m²», «FEV(1)» ⇒ «FEV1». Chỉ các mẫu trong `NGOAC_CU`; đường dẫn
    và DOI giữ nguyên."""
    if not s or not _CO_NGOAC.search(s):
        return s
    phan = _GIU.split(s)
    for i in range(0, len(phan), 2):
        for rx, mu in _RX_NGOAC:
            phan[i] = rx.sub(lambda m, mu=mu: m[1] + (m[2].translate(_NANG) if mu else m[2]), phan[i])
    return "".join(phan)


def chuan(s: str) -> str:
    """Chữ sắp ghi vào EndNote ở đúng dạng số mũ. Chạy lại không đổi gì thêm; không thêm, không bớt chữ hay số."""
    return SM.chuan_ky_hieu(bo_ngoac(s)) if s else s


# ── 2. so với bản PubMed ──────────────────────────────────────────────────────────────────────────────────────────

def _chi_chu_so(s: str) -> str:
    """Chỉ chữ và số, số mũ về số thường, không phân biệt hoa thường: hai bản cùng khoá này là cùng nội dung."""
    return "".join(c for c in SM.ve_thuong(s or "").replace("ᵐ", "m").casefold() if c.isalnum())


def cung_chu(a: str, b: str) -> bool:
    return _chi_chu_so(a) == _chi_chu_so(b)


_MU, _DUOI = re.compile("[⁰¹²³⁴⁵⁶⁷⁸⁹ᵐ]"), re.compile("[₀₁₂₃₄₅₆₇₈₉]")
# Chữ đứng trước chỉ số dưới: có chữ hoa hoặc chữ Hy Lạp, ngắn («HbA», «FEV», «Spo», «β»); từ thường viết hoa đầu câu thì không («Phase 2»).
_GOC_DUOI = re.compile(r"(?:^|[^A-Za-zα-ωΑ-Ω])(?!(?:Phase|Grade|Class|Type|Stage|Step|Group|Table|Level|Arm|Part|Day|Week|Month|Year|Age|In|At|On|The|And|Of)\Z)"
                       r"(?=[A-Za-zα-ωΑ-Ω]*[A-Zα-ωΑ-Ω])[A-Za-zα-ωΑ-Ω]{1,6}\Z")


def _tach(s: str) -> tuple[list[str], list[str]]:
    """(khe, chữ): `khe[k]` là phần không phải chữ, số đứng trước chữ thứ k; phần tử cuối của `khe` là đuôi."""
    khe, chu, dau = [], [], 0
    for i, c in enumerate(s):
        if SM.ve_thuong(c).isalnum():
            khe.append(s[dau:i])
            chu.append(c)
            dau = i + 1
    return khe + [s[dau:]], chu


def _khe(co: str, pm: str) -> str:
    """Khe của bản đang có, bỏ khoảng trắng thừa do bản nạp cũ thay thẻ bằng dấu cách («FEV 1 ,» · «( n» · «P =0.01»). Dấu cách sau dấu hết câu thì giữ:
    PubMed đôi khi dính «information.Objectives»."""
    if SM.ve_thuong(co) != co or co == pm or "".join(co.split()) != "".join(SM.ve_thuong(pm).split()):
        return co
    if SM.ve_thuong(pm) != pm:                                    # dấu cộng trừ in nhỏ phía trên: «Ca²⁺», «Na⁺/K⁺»
        return pm
    loi = co.strip()
    if not loi:
        return co
    dau = "" if co[:1].isspace() and not pm[:1].isspace() else co[:len(co) - len(co.lstrip())]
    duoi = "" if co[-1:].isspace() and not pm[-1:].isspace() and loi[-1] not in ".:;,?!" else co[len(co.rstrip()):]
    return dau + loi + duoi


def nhap_so_mu(co: str, pubmed: str) -> str:
    """Bản đang có, thêm số mũ và chỗ dính đúng theo bản PubMed. Hai bản phải trùng nhau từng chữ, từng số (`cung_chu`), nên ghép được chữ thứ k với chữ
    thứ k; chỉ đổi: số nào PubMed in nhỏ phía trên, chỉ số dưới bị tách rời («HbA 1c»), khoảng trắng thừa cạnh dấu câu. Mọi thứ khác giữ của bản đang
    có, kể cả nhãn mục, dấu gạch và chỉ số dưới bằng chữ («p interaction»: PubMed dính thành «pinteraction», khó đọc hơn)."""
    (ka, a), (kb, b) = _tach(co), _tach(pubmed)
    if len(a) != len(b) or not a:
        return co
    ra, sau_mu = [], False
    for k, (x, y) in enumerate(zip(a, b)):
        mu, da_mu = _MU.match(y) is not None or bool(sau_mu and _DUOI.match(y)), _MU.match(x) is not None      # «χ²₂ = 13,7»: bậc tự do ngay sau số mũ
        if mu:                                                    # PubMed in nhỏ phía trên
            cung = sau_mu or "".join(ka[k].split()) == "".join(SM.ve_thuong(kb[k]).split())        # khe giữa hai số mũ là của PubMed: «³·⁷», «¹⁻⁵»
            ra += [kb[k] if cung else ka[k] if kb[k][-1:].isspace() else ka[k].rstrip(), y]
        elif not ka[k].strip() and ka[k] and not kb[k] and (sau_mu or (y.isdigit() and _GOC_DUOI.search("".join(ra)[-12:]))):
            ra.append(x)                                          # «¹³ C», «HbA 1c»: khoảng trắng do bỏ thẻ
        else:
            ra += [_khe(ka[k], kb[k]), x]
        sau_mu = mu or da_mu
    return "".join(ra) + _khe(ka[-1], kb[-1])


def chu_dung(dang_co: str, pubmed: str) -> tuple[str, str]:
    """(chữ nên có, cách sửa) cho MỘT đoạn tiếng Anh của bài. Cách sửa: «» không đổi · «mau» đổi dạng ký tự theo mẫu · «pubmed» thêm số mũ theo bản PubMed
    (bài khác chữ với PubMed thì chỉ theo mẫu)."""
    theo_mau = chuan(dang_co)
    pm = (pubmed or "").strip()                                   # `phan_tich_pubmed_xml` đã chuẩn chữ
    moi = nhap_so_mu(theo_mau, pm) if pm and cung_chu(theo_mau, pm) else theo_mau
    return moi, "pubmed" if moi != theo_mau else ("mau" if moi != dang_co else "")


# ── 3. đo và sửa thư viện ─────────────────────────────────────────────────────────────────────────────────────────
# Mã ô trong `text_styles` của EndNote (đo 27/12/2026 bằng độ dài ô và vị trí chữ đậm): ô nào có mã này là có định dạng riêng.
_O_KIEU = {"Title": "4", "Abstract": "18"}


def doc_ban_ghi(sk, thu_vien: Path, pmids: set[str] | None = None) -> list[dict]:
    """[{rec, pmid, Title, Abstract, kieu}] của mọi bản ghi còn sống, đọc trên BẢN CHÉP của `sdb.eni`. `kieu` = tên các ô có định dạng riêng."""
    ra = []
    with sk.ban_sao_csdl(thu_vien) as kn:
        for rec, ten, abst, acc, kieu in kn.execute(
                "select id, title, abstract, accession_number, text_styles from refs where trash_state = 0"):
            pmid = (acc or "").strip()
            pmid = pmid if re.fullmatch(r"\d{1,9}", pmid) else ""
            if pmids is None or pmid in pmids:
                ma_o = set(re.findall(r'<field id="(\d+)"', kieu or "")) if isinstance(kieu, str) else set()
                ra.append({"rec": rec, "pmid": pmid, "Title": ten or "", "Abstract": abst or "",
                           "kieu": [o for o, ma in _O_KIEU.items() if ma in ma_o]})
    return ra


def sua_mot_ban_ghi(b: dict, meta: dict | None, N, T) -> list[dict]:
    """Các ô cần sửa của MỘT bản ghi: [{o, cu, moi, cach}]. `cu` ở dạng xuống dòng «\\n»."""
    ra = []
    ten = T.chuan_dong(b["Title"])
    sach, ten_pm = N._bo_the_html(ten) if N.CO_THE.search(ten) else ten, (meta or {}).get("tieu_de") or ""
    moi, cach = chu_dung(sach, ten_pm)
    # Bỏ thẻ là bớt ký tự nên chốt `cung_chu` không áp được: tên đã bỏ thẻ phải trùng chữ với PubMed (bài không có PMID thì tin bộ lọc thẻ)
    if moi != ten and (cung_chu(ten, moi) or not ten_pm or cung_chu(moi, ten_pm)):
        ra.append({"o": "Title", "cu": ten, "moi": moi, "cach": "the" if sach != ten else cach})
    cu = T.chuan_dong(b["Abstract"])
    khoi, co_ngan, goc = cu.partition(T.PHAN_CACH) if cu.startswith(T.MO_DAU_DA_DUNG) else ("", "", cu)
    if cu.startswith(T.MO_DAU_DA_DUNG) and not co_ngan:            # khối tiếng Việt mất dấu phân cách: không biết abstract gốc ở đâu
        khoi, goc = cu, ""
    goc = goc.strip()
    goc_moi, cach = chu_dung(goc, "" if goc == T.KHONG_ABSTRACT else (meta or {}).get("tom_tat") or "")
    khoi_moi = chuan(khoi)
    moi = f"{khoi_moi}{T.PHAN_CACH}\n{goc_moi}" if co_ngan else (khoi_moi + goc_moi)
    if T.chuan_dong(moi) != cu and cung_chu(cu, moi):
        ra.append({"o": "Abstract", "cu": cu, "moi": moi, "cach": cach or "mau", "khoi": khoi_moi != khoi, "goc": goc_moi != goc})
    return ra


def do_thu_vien(ban_ghi: list[dict], meta: dict[str, dict], N, T) -> dict:
    bc: dict = {"ban_ghi": len(ban_ghi), "co_pmid": sum(bool(b["pmid"]) for b in ban_ghi), "doi_chieu": 0, "sua": [], "co_kieu": []}
    for b in ban_ghi:
        m = meta.get(b["pmid"])
        bc["doi_chieu"] += m is not None
        for x in sua_mot_ban_ghi(b, m, N, T):
            bc["co_kieu" if x["o"] in b["kieu"] else "sua"].append(dict(x, rec=b["rec"], pmid=b["pmid"]))
    return bc


def ghi(endnote, sua: list[dict], T, sao_luu=None) -> dict:
    """Ghi các ô trong `sua` qua EndNote: sao lưu, đọc lại ngay trước khi ghi, ghi lô rồi đọc lại."""
    kq: dict = {"da_sua": 0, "loi": [], "sao_luu": None}
    if not sua:
        return kq
    kq["sao_luu"] = str((sao_luu or (lambda: T.sao_luu_thu_vien(endnote.thu_vien)))())       # hỏng ⇒ ném, chưa ghi gì
    csdl = endnote.so_csdl()
    for o in ("Title", "Abstract"):
        ds = [dict(x, ma=f'<RecordID database="{csdl}" recNum="{x["rec"]}" />') for x in sua if x["o"] == o]
        lai = endnote.doc_truong([x["ma"] for x in ds], o) if ds else {}
        cap = []
        for x in ds:
            if x["ma"] not in lai or T.chuan_dong(lai[x["ma"]]) != x["cu"]:
                kq["loi"].append(f"bản ghi {x['rec']} ({o}): khác lúc đo hoặc không đọc được, bỏ qua; chạy lại để đo lại")
            else:
                cap.append((x["ma"], x["moi"]))
        for i in range(0, len(cap), LO_GHI):
            for ma, loi in endnote.ghi_truong(cap[i:i + LO_GHI], o).items():
                if loi:
                    kq["loi"].append(f"{ma} ({o}): {loi}")
                else:
                    kq["da_sua"] += 1
    return kq


def _vi_du(x: dict) -> str:
    a, b = x["cu"], x["moi"]
    k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), 0)
    return "«%s» ⇒ «%s»" % tuple(re.sub(r"\s+", " ", t[max(0, k - 24):k + 26]) for t in (a, b))


def in_bao_cao(bc: dict, kq: dict | None) -> None:
    dem = {k: sum(1 for x in bc["sua"] if dk(x)) for k, dk in {
        "tên bài": lambda x: x["o"] == "Title", "abstract gốc": lambda x: x.get("goc"), "khối tiếng Việt": lambda x: x.get("khoi")}.items()}
    print(f"✓ Số mũ trong EndNote: {bc['ban_ghi']} bản ghi · {bc['co_pmid']} có PMID · đối chiếu được PubMed {bc['doi_chieu']}")
    print(f"   Ô cần sửa: {len(bc['sua'])} (" + " · ".join(f"{k} {n}" for k, n in dem.items()) + ")"
          + f" · lấy số mũ từ PubMed {sum(x['cach'] == 'pubmed' for x in bc['sua'])}")
    for x in bc["sua"][:12]:
        print(f"     – bản ghi {x['rec']} {x['o']}: {_vi_du(x)}")
    if bc["co_kieu"]:
        print(f"   ⚪ {len(bc['co_kieu'])} ô có chữ đậm, nghiêng riêng: không ghi vì EndNote chỉ nhận chữ thường qua lệnh, sẽ mất định dạng. Bản ghi: "
              + ", ".join(str(x["rec"]) for x in bc["co_kieu"][:20]))
    if kq:
        print(f"   Đã sửa {kq['da_sua']}/{len(bc['sua'])} · sao lưu {kq['sao_luu']}")
        for loi in kq["loi"][:12]:
            print(f"   ✗ {loi}")
    elif bc["sua"]:
        print("Chạy khô, chưa ghi gì. Thêm --ap-dung để sửa (sao lưu trước).")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--ap-dung", action="store_true", help="ghi vào EndNote (mặc định chạy khô)")
    ap.add_argument("--pmid", nargs="*", default=[], help="chỉ xét các PMID này")
    ap.add_argument("--khong-mang", action="store_true", help="không tải PubMed, chỉ đổi dạng ký tự theo mẫu")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    sk, N, T = _nap("_sk_so_mu", "endnote_suc_khoe.py"), _nap("_nap_so_mu", "nap_endnote_chu_de.py"), _nap("_ttv_so_mu", "tom_tat_endnote_vi.py")
    thu_vien = sk.thu_vien_cau_hinh()
    if thu_vien is None:
        print("⚪ Không đo được: chưa khai thư viện EndNote (~/.ebm-endnote.json)")
        return MA_KHONG_DO
    try:
        ban_ghi = doc_ban_ghi(sk, thu_vien, set(a.pmid) or None)
        pmids = sorted({b["pmid"] for b in ban_ghi if b["pmid"]}, key=int)
        meta = {} if a.khong_mang else N.lay_pubmed(pmids)
    except (OSError, sqlite3.Error, RuntimeError, N.ET.ParseError) as e:
        print(f"⚪ Không đo được ({type(e).__name__}): {e}"[:300])
        return MA_KHONG_DO
    bc = do_thu_vien(ban_ghi, meta, N, T)
    kq = None
    if a.ap_dung and bc["sua"]:
        try:
            endnote = N.EndNoteMac(N.doc_cau_hinh()["ung_dung"], thu_vien)
            if not endnote.dang_mo_dung_thu_vien():
                raise N.KhongChayDuoc(f"EndNote chưa mở thư viện {thu_vien.name} (công cụ không tự mở EndNote)")
            kq = ghi(endnote, bc["sua"], T)
        except (N.KhongChayDuoc, RuntimeError, OSError) as e:
            print(f"✗ Dừng ghi ({type(e).__name__}): {e}"[:400])
            return MA_CON_VIEC
    in_bao_cao(bc, kq)
    if a.json:
        print(json.dumps({**bc, "ket_qua": kq}, ensure_ascii=False, indent=1))
    con = len(bc["sua"]) - (kq["da_sua"] if kq else 0)
    return MA_CON_VIEC if con else MA_OK


if __name__ == "__main__":
    sys.exit(main())
