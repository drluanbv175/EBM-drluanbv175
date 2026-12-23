#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KHUÔN TRÌNH BÀY DÙNG CHUNG CỦA VAULT OBSIDIAN: khi nào dùng bảng, khi nào dùng thẻ (23/12/2026).

Bác sĩ 23/12/2026, nguyên văn (kèm ảnh một bảng bảy cột, mỗi cột vài chữ): «Trình bày trong Obsidian không phù hợp chút nào;Hãy kiểm tra
toàn diện đảm bảo cách trình bày phù hợp nhất,khoa học nhất».

ĐO TRƯỚC KHI SỬA (Obsidian 1.15.1, khổ đọc 700 px)
  • Ước tính trên cả vault (15.227 bảng): 7.655 bảng cao quá ngưỡng dưới đây, trong đó 4.931 bảng hỏng nặng (hàng cao hơn 8 dòng, hoặc từ
    năm cột mà có ô quá 160 chữ cái). Phép ước tính khớp Obsidian thật ở 167/182 bảng đối chiếu. Trang «Chuyên khoa · Hô hấp»: 38/55 bảng, có hàng cao 35 dòng. Bảng 125 câu hỏi của
    trang «Khoảng trống» rộng 1.057 px, tràn khỏi khổ đọc. Mỗi khuyến cáo ở trang vấn đề là một bảng hai cột khoảng 20 hàng.
  • Gốc của lỗi: bộ sinh chọn bảng theo HÌNH DẠNG dữ liệu (có nhiều trường) mà không theo CÁCH ĐỌC (so theo cột hay đọc thành câu).

LUẬT (một chỗ, mọi bộ sinh `obsidian_*` dùng chung)
  1. Bảng chỉ dành cho dữ liệu NGẮN và so được theo cột: con số, mức, ngày, tên. Hàng không cao quá `DONG_TOI_DA` dòng ở khổ đọc.
  2. Chữ phải đọc thành câu (đã biết gì, vì sao chưa chắc, xử trí ra sao) ⇒ THẺ: tên thẻ đứng trước, mỗi ý một dòng có nhãn, đọc từ trên
     xuống. Thẻ là danh sách Markdown thường: hiện đúng ở mọi trình xem, gập được trong Obsidian, đọc được trên điện thoại.
  3. Một khuyến cáo trình bày theo lớp như GRADE/MAGICapp: khuyến cáo và mức → cách làm, lợi, hại, theo dõi → căn cứ → tài liệu.
  4. CỬA RA `doi_bang_qua_kho` chạy trên MỌI ghi chú ở cuối `xuat_obsidian.dung_ban_sao`: bảng nào còn quá khổ thì tự thành thẻ, giữ nguyên
     từng chữ và từng liên kết. Bộ sinh mới viết sau này không lách được luật.

RANH GIỚI: chỉ đổi bố cục; không thêm, bớt hay đổi chữ của dữ liệu, không chạm `decision`/`gradeLevel`. Hàm thuần, không đọc ghi tệp.
"""
from __future__ import annotations

import math
import re

PHIEN_BAN = 1

# ───────────────────────────── đo một bảng ở khổ đọc ─────────────────────────────
KHO_DOC = 88             # số chữ cái một dòng ở khổ đọc 700 px, cỡ chữ 16 px, phông không chân mặc định (phông có chân hẹp hơn, rộng rãi hơn)
LE_O = 2                 # lề trong mỗi ô, quy ra chữ cái
DONG_TOI_DA = 5          # hàng cao quá chừng này thì mắt không còn lia được theo hàng
DONG_CAM = 8             # một hàng cao quá chừng này là hỏng cả bảng
TY_LE_HANG_CAO = 0.10    # cho phép vài hàng cá biệt cao quá `DONG_TOI_DA` ở bảng dài

RE_KE = re.compile(r"^\|(?:\s*:?-+:?\s*\|)+\s*$")
RE_TACH_O = re.compile(r"(?<!\\)\|")
RE_BR = re.compile(r"\s*<br\s*/?>\s*", re.I)
_RE_WIKI = re.compile(r"!?\[\[([^\[\]|\\]*)(?:\\?\|([^\[\]]*))?\]\]")
_RE_LIEN = re.compile(r"\[((?:[^\[\]]|\\.)*)\]\((?:[^()\s]|\\.)*\)")
_RE_THE = re.compile(r"</?[A-Za-z][^<>]*>")
_RE_DAU = re.compile(r"\*\*|(?<!\\)[*`]|\\(?=[*|_\[\]])")
_RE_SO = re.compile(r"^\d{1,4}$")
_RE_MUC_SO = re.compile(r"^(\d{1,3})\.\s+(?=\S)")
COT_SO = frozenset({"#", "stt", "tt"})
COT_MA = frozenset({"mã", "id"})
COT_NOI_DUNG = frozenset({"nội dung", ""})          # bảng hai cột «Mục | Nội dung»: cột trái chính là nhãn


def chu_hien(s: str) -> str:
    """Chữ người đọc THẤY trong một ô (liên kết ⇒ chữ hiển thị, bỏ dấu Markdown và thẻ HTML)."""
    t = _RE_WIKI.sub(lambda m: m[2] if m[2] is not None else m[1], str(s))
    return re.sub(r"\s+", " ", _RE_DAU.sub("", _RE_THE.sub("", _RE_LIEN.sub(r"\1", t)))).strip()


def tach_hang(dong: str) -> list:
    """Các ô của một dòng bảng Markdown; dấu «\\|» trong ô không phải ranh giới."""
    t = dong.strip()
    t = t[1:] if t.startswith("|") else t
    t = t[:-1] if t.endswith("|") and not t.endswith("\\|") else t
    return [c.strip() for c in RE_TACH_O.split(t)]


def so_dong_hang(dau: list, hang: list) -> tuple:
    """(số dòng của từng hàng, bảng có tràn ngang không) theo cách trình duyệt chia cột tự động: mỗi cột ít nhất bằng từ dài nhất, phần rộng
    còn lại chia theo độ dài chữ. Đối chiếu với chiều cao đo trong Obsidian thật: xem test."""
    n = len(dau)
    o = [[[chu_hien(x) for x in RE_BR.split(h[k])] if k < len(h) else [""] for k in range(n)] for h in [dau, *hang]]
    nho = [max((len(w) for h in o for x in h[k] for w in re.split(r"[\s/–-]+", x)), default=1) for k in range(n)]
    lon = [max((len(x) for h in o for x in h[k]), default=1) for k in range(n)]
    cho = KHO_DOC - LE_O * n
    tran = sum(nho) > cho
    if sum(lon) <= cho:
        rong = [max(1, x) for x in lon]
    else:
        du = max(0, cho - sum(nho))
        co_gian = [b - a for a, b in zip(nho, lon)]
        rong = [max(1.0, a + du * g / max(1, sum(co_gian))) for a, g in zip(nho, co_gian)]
    return [max(sum(max(1, math.ceil(len(x) / rong[k] - 1e-9)) for x in h[k]) for k in range(n)) for h in o[1:]], tran


def qua_kho(dau: list, hang: list) -> bool:
    """Bảng này có đọc được theo hàng ở khổ đọc không. True ⇒ phải trình bày thành thẻ."""
    if not hang:
        return False
    cao, tran = so_dong_hang(dau, hang)
    return tran or max(cao) > DONG_CAM or sum(1 for x in cao if x > DONG_TOI_DA) > TY_LE_HANG_CAO * len(cao)


# ───────────────────────────── dựng thẻ ─────────────────────────────
def bo_thoat_o(s: str) -> str:
    """Chữ viết cho Ô BẢNG ⇒ chữ ngoài bảng: «\\|» chỉ cần trong bảng, để lại ngoài bảng thì liên kết `[[a\\|b]]` gãy."""
    return str(s if s is not None else "").replace("\\|", "|")


def cac_dong(chu) -> list:
    """Chữ của một ô (nhiều dòng nối bằng `<br>`, đầu dòng «•») ⇒ danh sách dòng. Nhận cả list."""
    ds = chu if isinstance(chu, (list, tuple)) else RE_BR.split(bo_thoat_o(chu))
    return [x for x in (re.sub(r"^•\s*", "", bo_thoat_o(y).strip()) for y in ds) if x]


def _dam(s: str) -> str:
    """In đậm một cụm; cụm đã có chữ đậm bên trong thì gộp lại, không lồng dấu."""
    return "**%s**" % s.replace("**", "").strip()


def dong_nhan(nhan: str, chu, lui: int = 0) -> list:
    """Một ý có nhãn: «- **Nhãn:** chữ»; chữ có nhiều dòng ⇒ mỗi dòng một ý con. Trống ⇒ []."""
    ds = cac_dong(chu)
    if not ds:
        return []
    dau = " " * lui + "- "
    if not nhan:
        return [dau + x for x in ds]
    ten = "**%s:**" % nhan.replace("**", "").strip().rstrip(":")
    if len(ds) == 1 and not _RE_MUC_SO.match(ds[0]):
        return ["%s%s %s" % (dau, ten, ds[0])]
    con = " " * (lui + 4)
    return ["%s%s" % (dau, ten)] + [con + (x if _RE_MUC_SO.match(x) else "- " + x) for x in ds]


TRAN_TEN_DAM = 220       # tên thẻ dài quá chừng này thì không in đậm cả khối


def the(ten: str, truong: list, so: int | None = None, neo: str = "") -> list:
    """MỘT thẻ: «N. **tên**» (hoặc «- **tên**») rồi các ý. `truong` = [(nhãn, chữ)]; chữ None/trống ⇒ bỏ. Nhiều cặp ngắn muốn nằm chung một
    dòng thì ghép trước bằng `cap_ngan`. Kết thúc bằng một dòng trống để các thẻ tách nhau."""
    dau = "%d. " % so if so is not None else "- "
    ten = " ".join(cac_dong(ten)) or "(không có tên)"
    L = [dau + (_dam(ten) if len(chu_hien(ten)) <= TRAN_TEN_DAM else ten) + ((" ^%s" % neo) if neo else "")]
    lui = max(4, len(dau))
    for nhan, chu in truong:
        L += dong_nhan(nhan, chu, lui)
    return L + [""]


def cap_ngan(cap: list) -> str:
    """Các cặp (nhãn, giá trị ngắn) trên MỘT dòng: «**Mức chắc chắn:** Cao · **Năm:** 2025»."""
    return " · ".join("**%s:** %s" % (n, " ".join(cac_dong(c))) for n, c in cap if cac_dong(c))


NGAN = 60                # ô không quá chừng này chữ cái ở mọi hàng ⇒ cột ngắn, gom chung một dòng của thẻ


def bang_thanh_the(dau: list, hang: list) -> list:
    """Đổi một bảng thành thẻ, giữ nguyên từng chữ của ô và tên cột."""
    n = len(dau)
    hang = [(h + [""] * n)[:n] for h in hang]
    ten_cot = [chu_hien(x) for x in dau]
    if n == 2 and ten_cot[1].lower() in COT_NOI_DUNG:
        ra = []
        for a, b in hang:
            ra += dong_nhan(bo_thoat_o(a), b) or ["- " + _dam(bo_thoat_o(a))]
        return ra + [""]
    co_so = ten_cot[0].lower() in COT_SO and all(_RE_SO.match(chu_hien(h[0])) for h in hang)
    dat_ten = 1 if co_so and n > 1 else 0
    ma = not co_so and n > 2 and ten_cot[0].lower() in COT_SO | COT_MA
    con = [k for k in range(n) if k not in ((0, 1) if dat_ten or ma else (0,))]
    ngan = [k for k in con if all(len(chu_hien(h[k])) <= NGAN and len(RE_BR.split(h[k])) == 1 for h in hang)]
    if len(ngan) < 2:
        ngan = []
    ra = []
    for h in hang:
        truong, da_gom = [], False
        for k in con:
            if k in ngan:
                if not da_gom:
                    truong.append(("", cap_ngan([(ten_cot[j], h[j]) for j in ngan])))
                    da_gom = True
            else:
                truong.append((ten_cot[k], h[k]))
        ten = h[dat_ten]
        if ma:                             # cột đầu là mã («B1», «ITEM-03»): mã một mình không nói gì, đọc cùng cột kế
            ten = "%s · %s" % (h[0], h[1]) if chu_hien(h[0]) else h[1]
        ra += the(ten, truong, so=int(chu_hien(h[0])) if co_so else None)
    return ra


_RE_Y = re.compile(r"^( *)- \*\*([^*]+):\*\*(?: (.*))?$")
_RE_CAP = re.compile(r"\*\*([^*]+):\*\* (.*?)(?= · \*\*[^*]+:\*\* |$)")


def doc_y(L) -> dict:
    """Đọc NGƯỢC thẻ thành {nhãn: chữ}, các ý con nối lại bằng `<br>`: phép kiểm hỏi «thẻ nói gì» mà không phụ thuộc vị trí dòng.
    Nhãn lặp thì giữ lần đầu."""
    ra, nhan, lui = {}, None, 0
    for d in "\n".join(L).split("\n") if not isinstance(L, str) else L.split("\n"):
        m = _RE_Y.match(d)
        if m and (nhan is None or len(m[1]) <= lui):
            nhan, lui = m[2], len(m[1])
            if " · **" in (m[3] or ""):         # nhiều cặp ngắn chung một dòng: mỗi cặp là một ý
                for k, v in _RE_CAP.findall(d[len(m[1]) + 2:]):
                    ra.setdefault(k, v)
                nhan = None
            elif nhan in ra:
                nhan = None
            else:
                ra[nhan] = m[3] or ""
        elif nhan is not None and re.match(r" {%d}(?:- |\d+\. )" % (lui + 4), d):
            ra[nhan] += ("<br>" if ra[nhan] else "") + re.sub(r"^- ", "", d.strip())
        else:
            nhan = None
            for k, v in _RE_CAP.findall(d) if d.startswith("**") else ():
                ra.setdefault(k, v)
    return ra


def bang_hoac_the(dau: list, hang: list) -> list:
    """Bảng Markdown nếu vừa khổ, thẻ nếu không. `dau`, `hang` đã thoát «|»."""
    if qua_kho(dau, hang):
        return bang_thanh_the(dau, hang)
    return ["| " + " | ".join(dau) + " |", "|" + "---|" * len(dau)] + ["| " + " | ".join(h) + " |" for h in hang] + [""]


# ───────────────────────────── cửa ra ─────────────────────────────
def cac_bang(text: str):
    """Sinh (dòng đầu, dòng sau cùng + 1, tiêu đề cột, các hàng) của từng bảng ở lề trái; bỏ qua phần đầu YAML và khối mã."""
    L = text.split("\n")
    i, ma = 0, ""
    if L and L[0].strip() == "---":
        i = next((j + 1 for j in range(1, len(L)) if L[j].strip() == "---"), 0)
    while i < len(L):
        d = L[i].lstrip()
        rao = d[:3] if d.startswith(("```", "~~~")) else ""
        if ma or rao:
            ma = "" if ma and rao == ma else (ma or rao)
            i += 1
            continue
        if L[i].startswith("|") and i + 1 < len(L) and RE_KE.match(L[i + 1].rstrip()):
            j = i + 2
            while j < len(L) and L[j].startswith("|"):
                j += 1
            yield i, j, tach_hang(L[i]), [tach_hang(x) for x in L[i + 2:j]]
            i = j
            continue
        i += 1


def doi_bang_qua_kho(text: str) -> str:
    """CỬA RA: bảng quá khổ ⇒ thẻ; bảng vừa khổ giữ nguyên từng byte. Luỹ đẳng (thẻ không còn là bảng)."""
    if "|--" not in text and "| --" not in text and "|:-" not in text:
        return text
    L, ra, cuoi = text.split("\n"), [], 0
    for a, b, dau, hang in cac_bang(text):
        if not qua_kho(dau, hang):
            continue
        ra += L[cuoi:a]
        if ra and ra[-1].strip():
            ra.append("")
        ra += bang_thanh_the(dau, hang)
        cuoi = b
        if cuoi < len(L) and not L[cuoi].strip():
            cuoi += 1                      # thẻ đã kết bằng một dòng trống
    return "\n".join(ra + L[cuoi:]) if cuoi else text


def so_bang_qua_kho(text: str) -> int:
    """Số bảng quá khổ còn lại trong một ghi chú — phép đo cho chốt kiểm."""
    return sum(1 for *_x, dau, hang in cac_bang(text) if qua_kho(dau, hang))
