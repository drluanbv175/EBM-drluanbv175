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
  5. CỬA RA CHỮ `cua_ra_chu` chạy ngay sau đó (25/12/2026): thẻ màu, dấu «<», dấu câu thừa hiện đúng ở cả chế độ soạn lẫn chế độ đọc.

RANH GIỚI: chỉ đổi bố cục; không thêm, bớt hay đổi chữ của dữ liệu, không chạm `decision`/`gradeLevel`. Hàm thuần, không đọc ghi tệp.
"""
from __future__ import annotations

import math
import re

PHIEN_BAN = 2          # 2: cửa ra chữ `cua_ra_chu` (25/12/2026)

# ───────────────────────────── đo một bảng ở khổ đọc ─────────────────────────────
KHO_DOC = 94             # số chữ cái một dòng ở khổ đọc 700 px, cỡ chữ 16 px, Times New Roman (phông của vault, `xuat_obsidian.CSS_PHONG`)
LE_O = 3                 # lề và đường kẻ của mỗi ô, quy ra chữ cái — hai số hiệu chuẩn trên 159 bảng đo thật 23/12/2026: 0 bảng xấu lọt lưới
DONG_TOI_DA = 5          # hàng cao quá chừng này thì mắt không còn lia được theo hàng
DONG_CAM = 8             # một hàng cao quá chừng này là hỏng cả bảng
COT_HEP_NHAT = 6         # Obsidian không cho cột hẹp hơn chừng này chữ (đo 64 px kể cả lề)
TY_LE_HANG_CAO = 0.10    # cho phép vài hàng cá biệt cao quá `DONG_TOI_DA` ở bảng dài

RE_KE = re.compile(r"^\|(?:\s*:?-+:?\s*\|)+\s*$")
RE_TACH_O = re.compile(r"(?<!\\)\|")
RE_BR = re.compile(r"\s*<br\s*/?>\s*", re.I)
_RE_WIKI = re.compile(r"!?\[\[([^\[\]|\\]*)(?:\\?\|([^\[\]]*))?\]\]")
_RE_LIEN = re.compile(r"\[((?:[^\[\]]|\\.)*)\]\((?:[^()\s]|\\.)*\)")
_RE_THE = re.compile(r"</?[A-Za-z][^<>]*>")
_RE_DAU = re.compile(r"\*\*|(?<!\\)[*`]|\\(?=[*|_\[\]#])")          # «\#» ở tiêu đề cột là «#»: không bỏ thì cột số thứ tự thành tên thẻ
_RE_DAM_CA_O = re.compile(r"^((?:<[^<>]+>)?)\*\*([^*]+)\*\*((?:</[^<>]+>)?)$")
_RE_SO = re.compile(r"^\d{1,4}$")
_RE_MUC_SO = re.compile(r"^(\d{1,3})\.\s+(?=\S)")
_RE_TU_LIEN = re.compile(r"[^\s–-]+[–-]?")          # một khối không ngắt được: trình duyệt ngắt sau «-», không ngắt ở «/» hay «_»
_RE_LENH = re.compile(r"`([^`]+)`")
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


def _lenh_rong(s: str) -> str:
    """Chữ trong `…` dùng phông đều nét, rộng hơn chữ thường chừng 6% và có lề riêng ⇒ độn thêm cho phép đo, không dùng để hiển thị."""
    return _RE_LENH.sub(lambda m: re.sub(r"[^\s–-]+", lambda w: w[0] + "m" * (1 + len(w[0]) // 16), m[1]), str(s))


def so_dong_hang(dau: list, hang: list) -> tuple:
    """(số dòng của từng hàng, bảng có tràn ngang không) theo cách trình duyệt chia cột tự động: mỗi cột ít nhất bằng từ dài nhất, phần rộng
    còn lại chia theo độ dài chữ. Đối chiếu với chiều cao đo trong Obsidian thật: xem test."""
    n = len(dau)
    o = [[[chu_hien(_lenh_rong(x)) for x in RE_BR.split(h[k])] if k < len(h) else [""] for k in range(n)] for h in [dau, *hang]]
    nho = [max((len(w) for h in o for x in h[k] for w in _RE_TU_LIEN.findall(x)), default=1) for k in range(n)]
    if n > 1:
        nho = [max(COT_HEP_NHAT, x) for x in nho]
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


def noi_trich(ds) -> list:
    """Câu trích «…» bị chuẩn chung cắt ở dấu chấm bên trong ⇒ nối lại thành một ý: nửa câu trích đứng riêng một dòng thì người đọc không biết
    đó là lời của nguồn. Dấu «…» không khép ở các ý sau ⇒ giữ nguyên cách tách, không gom cả trường thành một khối."""
    ds = [str(x) for x in (ds or [])]
    ra, i = [], 0
    while i < len(ds):
        j, mo = i, ds[i].count("«") - ds[i].count("»")
        while mo > 0 and j + 1 < len(ds):
            j += 1
            mo += ds[j].count("«") - ds[j].count("»")
        if j == i or mo > 0:
            j = i
        chu = ds[i].rstrip()
        for x in ds[i + 1:j + 1]:
            chu += (" " if chu[-1:] in ".!?:;…" else " · ") + x.strip()
        ra.append(chu)
        i = j + 1
    return ra


def _dam(s: str) -> str:
    """In đậm một cụm; cụm đã có chữ đậm bên trong thì gộp lại, không lồng dấu."""
    return "**%s**" % s.replace("**", "").strip()


def bo_dam_ca_o(s: str) -> str:
    """Ô in đậm TỪ ĐẦU TỚI CUỐI ⇒ chữ thường, giữ màu và chữ; ô chỉ đậm vài cụm thì giữ nguyên chỗ nhấn."""
    return _RE_DAM_CA_O.sub(r"\1\2\3", s.strip())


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
    L = [dau + (_dam(ten) if len(chu_hien(ten)) <= TRAN_TEN_DAM else bo_dam_ca_o(ten)) + ((" ^%s" % neo) if neo else "")]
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
    for k in range(n):                     # cả cột in đậm thì đậm không còn là nhấn; trong thẻ nhãn đã đậm, chữ đậm nữa là một khối đặc
        o = [h[k] for h in hang if chu_hien(h[k])]
        if o and all(_RE_DAM_CA_O.match(x) for x in o):
            hang = [[bo_dam_ca_o(x) if j == k else x for j, x in enumerate(h)] for h in hang]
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
        h = ["" if chu_hien(x) in ("—", "–", "-") else x for x in h]          # gạch ngang trong bảng nghĩa là ô trống: trong thẻ thì bỏ dòng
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


# ───────────────────────────── mã trạng thái của máy ⇒ chữ người đọc ─────────────────────────────
# Trang đề tài và trang việc đang chờ từng in thẳng mã của công cụ («DRAFT_NEEDS_HUMAN_COMPLETION», «CHO_DONG_CAPA»). Mỗi mã một cách gọi,
# theo đúng nghĩa công cụ khai (`gate_contract`, `chuan_khoa`, `governor_nghien_cuu`, `capa`); mã LẠ thì giữ nguyên, không đoán.
MA_VIET = {
    "DRAFT_READY_NEEDS_HUMAN_REVIEW": "bản nháp đủ, chờ người duyệt", "DRAFT_NEEDS_HUMAN_COMPLETION": "bản nháp, chờ người bổ sung",
    "DRAFT_NEEDS_HUMAN_PARAMETERS": "bản nháp, chờ người cho tham số", "DRAFT_NEEDS_HUMAN_CONTENT": "bản nháp, chờ người viết nội dung",
    "DRAFT_READY_NEEDS_REAL_DATA": "bản nháp đủ, chờ dữ liệu thật", "READY_FOR_IRB_SUBMISSION": "sẵn sàng nộp Hội đồng Đạo đức",
    "READY_FOR_SIGNATURE": "sẵn sàng ký", "READY_FOR_G10_PI_RELEASE_APPROVAL": "sẵn sàng để chủ nhiệm duyệt phát hành",
    "LOCKED_FOR_ANALYSIS": "đã khoá để phân tích", "CHUA_CHAY": "chưa chạy", "CHUA_TOI_LUOT": "chưa tới lượt",
    "KHOA_DAT": "khoá đạt chuẩn", "KHOA_KHONG_DAT": "khoá hiện có không đạt chuẩn", "KHOA_CON_CHUA_DO": "khoá còn phần chưa đo",
    "DANG_MO_CO_KIEM_SOAT": "đang mở có kiểm soát", "KHOA_SONG_CHUA_VAO_SO": "đang khoá nhưng chưa vào sổ khoá",
    "TU_CHOI_KHOA": "sổ khoá từ chối khoá", "CHO_KHAU_TRUOC_CAPA": "chờ khâu trước khoá lại", "PHAI_MO_LAI_THEO_CAPA": "phải mở lại theo CAPA",
    "CHO_DONG_CAPA": "đã khoá lại, chờ đóng CAPA", "DANG_KHAC_PHUC": "đang khắc phục", "DA_PHAN_TICH": "đã phân tích",
    "CHO_DANH_GIA_HIEU_LUC": "chờ đánh giá hiệu lực", "VO_KHOA": "vỡ khoá", "CO_VIEC_HE": "hệ còn việc", "CHO_NGUOI": "chờ người có thẩm quyền",
    "DUOC_TRINH": "được trình", "CHUA_DAT": "chưa đạt", "KHONG_DAT": "không đạt", "CHUA_DO": "chưa đo", "KHONG_DO_DUOC": "không đo được",
    "DATA_MANAGER": "người quản lý dữ liệu", "INDEPENDENT_PEER_REVIEWER": "phản biện độc lập", "STATISTICIAN": "thống kê viên",
}
MA_VIET_O = {"PASS": "đạt", "DRAFT": "bản nháp", "READY": "sẵn sàng", "BLOCKED": "bị chặn", "DAT": "đạt", "DONG": "đã đóng", "MO": "đang mở",
             "HUY": "đã huỷ", "chinh": "chính", "nho": "nhỏ", "nghiem_trong": "nghiêm trọng"}       # chỉ đổi khi mã đứng MỘT MÌNH trong ô
_RE_MA = re.compile(r"(?<![\w/.\-])(?:%s)(?![\w/\-])" % "|".join(sorted(map(re.escape, MA_VIET), key=len, reverse=True)))
_RE_MA_CONG = re.compile(r"(?<![\w/.\-])PASS_G\d+_(CONFIRMED|APPROVED)(?![\w/\-])")
_MUC_CAPA = {"chinh": "mức chính", "nho": "mức nhỏ", "nghiem_trong": "mức nghiêm trọng"}
_RE_CAPA = re.compile(r"(CAPA-\d{8}-\d+ \(|(?<=đang khắc phục )|(?<=chờ đánh giá hiệu lực ))(%s)(?=,| hạn )(?: hạn (\d{4})-(\d\d)-(\d\d))?" % "|".join(_MUC_CAPA))
_KQ_SO = {"khop": "Khớp", "lech_cung": "Lệch, phải sửa", "lech_mem": "Lệch nhẹ", "can_xem": "Cần xem", "chua_du": "Chưa đủ để so"}
_RE_KQ_SO = re.compile(r"^(\s*- )(%s)(?=: )" % "|".join(_KQ_SO))          # kết quả so xuyên cổng (`nhat_quan_xuyen_cong`)
_RE_MA_GIU = re.compile(r"(`[^`\n]*`|\]\([^)\n]*\)|\[\[[^\]\n]*\]\]|https?://\S+)")


def _mot_ma(s: str) -> str:
    s = _RE_MA_CONG.sub(lambda m: {"CONFIRMED": "đạt, đã xác nhận", "APPROVED": "đạt, đã duyệt"}[m[1]], s)
    s = _RE_MA.sub(lambda m: MA_VIET[m[0]], s).replace("[ba_truc]", "(ba trục)")
    return _RE_CAPA.sub(lambda m: m[1] + _MUC_CAPA[m[2]] + (", hạn %s/%s/%s" % (m[5], m[4], m[3]) if m[3] else ""), s)


def doc_ma(text: str) -> str:
    """Mã trạng thái trong chữ của một trang ⇒ cách gọi tiếng Việt. Không chạm YAML, khối mã, liên kết, lệnh trong `…` (trừ `MÃ` đứng một
    mình). Gọi TRƯỚC khi đổi bảng thành thẻ. Luỹ đẳng."""
    L, i, rao = text.split("\n"), 0, ""
    if L and L[0].strip() == "---":
        i = next((j + 1 for j in range(1, len(L)) if L[j].strip() == "---"), 0)
    for k in range(i, len(L)):
        d = L[k].lstrip(" >")
        if rao or d.startswith(("```", "~~~")):
            rao = "" if rao and d.startswith(rao) else (rao or d[:3])
            continue
        phan = _RE_MA_GIU.split(_RE_KQ_SO.sub(lambda m: m[1] + _KQ_SO[m[2]], L[k]))
        for j, x in enumerate(phan):
            if j % 2 == 0:
                phan[j] = _mot_ma(x)
            elif x.startswith("`") and _mot_ma(x[1:-1]) != x[1:-1] and re.fullmatch(r"\w+", x[1:-1]):
                phan[j] = _mot_ma(x[1:-1])
        dong = "".join(phan)
        if dong.startswith("|"):
            dong = re.sub(r"(?<=\| )(%s)(?= \|)" % "|".join(MA_VIET_O), lambda m: MA_VIET_O[m[1]], dong)
        L[k] = dong
    return "\n".join(L)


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


# ───────────────────────────── cửa ra chữ: hiện đúng ở CẢ hai chế độ của Obsidian ─────────────────────────────
# Bác sĩ 25/12/2026, nguyên văn (kèm ảnh dòng chữ có «^vd-1» ở cuối): «Lỗi định dạng,hãy kiểm tra những lỗi tương tự và sửa giúp tôi».
# Bác sĩ đọc vault ở chế độ SOẠN (Live Preview). Chế độ đó vẽ khác chế độ ĐỌC ở dòng chữ thường, tức ngoài khung màu và ngoài bảng (đo trên
# Obsidian 1.15.1, 25/12/2026):
#   • trong `<span …>…</span>` nó coi chữ là HTML thuần: `**đậm**` hiện cả dấu sao, `\\[` hiện cả dấu gạch; `<b>`, `<i>`, `&lt;` thì hiện đúng;
#     dấu «<» trần đứng trước con số trong thẻ làm hỏng màu của MỌI dòng phía sau;
#   • ngoài thẻ nó không dịch `&lt;` (hiện nguyên năm ký tự) nhưng hiểu `\\<`; «<» trước con số hay khoảng trắng thì để trần vẫn đúng.
# Đo trên vault trước khi sửa: 23.816 thẻ màu và 3.123 `&lt;` nằm ở dòng chữ thường của «04 Bằng chứng».
_RE_SPAN = re.compile(r"(<span(?: style=\"[^\"]*\")?>)(.*?)</span>")
_THE_CHO_PHEP = r"/?(?:span|b|i|u|em|strong|br|sub|sup|mark|small)(?=[\s/>])|!--|https?://|mailto:"
_RE_NHO_HON_THE = re.compile(r"(?<!\\)<(?=[^\W\d_]|[/!?])(?!%s)" % _THE_CHO_PHEP, re.I)      # «<bản này>» không phải thẻ HTML
_RE_GIU_CHU = re.compile(r"(`+[^`\n]*`+|\]\([^)\n]*\)|\[\[[^\]\n]*\]\]|https?://[^\s<>)]+|<span[^>]*>.*?</span>|<!--.*?-->|<https?://[^>]*>)")
_RE_THUC_THE = re.compile(r"&(?:[a-zA-Z]{2,8}|#\d{1,5}|#x[0-9a-fA-F]{1,4});")
_MA_HTML = {"&": "&amp;", "<": "&lt;", ">": "&gt;"}


def _ma_html(c: str) -> str:
    """Một ký tự đã thoát (`\\X`) ⇒ mã HTML: hiện đúng X ở cả hai chế độ và không còn là dấu Markdown."""
    return _MA_HTML.get(c) or ("&#%d;" % ord(c) if c in "\\`*_[]#$|%=~" else c)


def md_sang_html(chu: str):
    """Chữ Markdown trong một thẻ màu ⇒ HTML nội dòng (đậm, nghiêng, ký tự thoát). Có liên kết, lệnh, hay dấu nhấn không khép ⇒ None."""
    if re.search(r"(?<!\\)`|\[\[|\]\(|==", chu):
        return None
    ra, mo, i = [], [], 0
    while i < len(chu):
        c = chu[i]
        if c == "\\" and i + 1 < len(chu):
            ra.append(_ma_html(chu[i + 1]))
            i += 2
        elif c == "*":
            n = len(re.match(r"\*+", chu[i:]).group())
            if n > 3:
                return None
            can = {1: ["i"], 2: ["b"], 3: ["b", "i"]}[n]
            if mo and set(can) <= set(mo):
                for t in list(reversed(mo))[:n if n < 3 else 2]:
                    if t not in can:
                        return None
                    ra.append("</%s>" % t)
                    mo.pop()
                    can = [x for x in can if x != t]
                    if not can:
                        break
            elif set(can) & set(mo):
                return None
            else:
                ra += ["<%s>" % t for t in can]
                mo += can
            i += n
        elif c == "&" and _RE_THUC_THE.match(chu, i):
            m = _RE_THUC_THE.match(chu, i)
            ra.append(m[0])
            i = m.end()
        elif c == "<" and re.match(r"</?(?:b|i|br|sub|sup)\s*/?>", chu[i:]):
            m = re.match(r"</?(?:b|i|br|sub|sup)\s*/?>", chu[i:])
            ra.append(m[0])
            i += m.end()
        else:
            ra.append(c if c == ">" else _MA_HTML.get(c, c))
            i += 1
    return None if mo else "".join(ra)


def _the_mau(m) -> str:
    """Thẻ màu ⇒ bên trong là HTML; chữ có liên kết không viết thành HTML được ⇒ bỏ thẻ màu, giữ chữ và liên kết."""
    trong = md_sang_html(m[2])
    return m[1] + trong + "</span>" if trong is not None else m[2]


def _chu_ngoai_the(s: str) -> str:
    """Chữ thường ngoài thẻ, lệnh, liên kết: dấu «<» và dấu câu."""
    s = s.replace("&lt;", "<")
    s = _RE_NHO_HON_THE.sub(r"\\<", s)
    s = s.replace('\\\\"', '"')                                  # «\\"» trong chuỗi tìm kiếm: nguồn thoát hai lần
    s = re.sub(r"\((\*{2,3})\)", lambda m: "(" + "\\*" * len(m[1]) + ")", s)      # «(**)» là ký hiệu, không phải dấu in đậm
    s = re.sub(r"(?<![./…«(])\.\.(?=\s|$|\*|_)(?!\.)", ".", s)     # «GRADE..» ⇒ «GRADE.»; «ITEM-32..39», ««..»», «…» giữ
    s = re.sub(r"(?<=[^\s|>*#«([\-–—+]) +(?=[;,](?:\s|$))", "", s)     # «ước lượng ;» ⇒ «ước lượng;»
    return re.sub(r"(?<=[\wÀ-ỹ)%]) +(?=\.(?:\s|$))", "", s)


def cua_ra_chu(text: str) -> str:
    """CỬA RA CHỮ (25/12/2026): mọi dòng của ghi chú hiện đúng ở cả chế độ soạn lẫn chế độ đọc. Không chạm YAML, khối mã, sơ đồ, lệnh trong
    `…`, liên kết, địa chỉ web; không thêm, bớt hay đổi chữ người đọc thấy, trừ dấu câu thừa. Luỹ đẳng."""
    L, i, rao = text.split("\n"), 0, ""
    if L and L[0].strip() == "---":
        i = next((j + 1 for j in range(1, len(L)) if L[j].strip() == "---"), 0)
    for k in range(i, len(L)):
        d = L[k].lstrip(" >")
        if rao or d.startswith(("```", "~~~")):
            rao = "" if rao and d.startswith(rao) else (rao or d[:3])
            continue
        dong = L[k]
        if "<span" in dong:
            dong = _RE_SPAN.sub(_the_mau, dong)
        phan = _RE_GIU_CHU.split(dong)
        phan[::2] = [_chu_ngoai_the(x) if x else x for x in phan[::2]]
        phan[1::2] = [x.replace("&lt;", "<") if x.startswith("`") else x for x in phan[1::2]]      # ô lệnh in nguyên chữ ở mọi chế độ
        dong = "".join(phan)
        thut = re.match(r"[ \t>]*", dong).end()                # khoảng trắng lặp giữa dòng: chế độ đọc gộp lại, chế độ soạn để hở
        L[k] = dong[:thut] + (re.sub(r"(?<=\S) {2,}(?=\S)", " ", dong[thut:]) if "  " in dong[thut:] and "`" not in dong else dong[thut:])
    return "\n".join(L)


def loi_hien_chu(text: str) -> list:
    """Chỗ còn lộ ký hiệu ở chế độ soạn, để chốt kiểm và phép đo dùng: [(loại, đoạn chữ)]. Rỗng ⇒ sạch."""
    ra, i, rao = [], 0, ""
    L = text.split("\n")
    if L and L[0].strip() == "---":
        i = next((j + 1 for j in range(1, len(L)) if L[j].strip() == "---"), 0)
    for dong in L[i:]:
        d = dong.lstrip(" >")
        if rao or d.startswith(("```", "~~~")):
            rao = "" if rao and d.startswith(rao) else (rao or d[:3])
            continue
        for m in _RE_SPAN.finditer(dong):
            if re.search(r"\*|\\|\[\[|<(?!/?(?:b|i|br|sub|sup)\b)", m[2]):
                ra.append(("dấu Markdown trong thẻ màu", m[0][:120]))
        ra += [("mã HTML lộ ra", x[:120]) for x in _RE_GIU_CHU.split(dong)[1::2] if x.startswith("`") and "&lt;" in x]
        for x in _RE_GIU_CHU.split(dong)[::2]:
            for ten, mau in (("mã HTML lộ ra", r"&lt;"), ("dấu «<» bị hiểu là thẻ", _RE_NHO_HON_THE.pattern),
                             ("hai dấu chấm liền", r"(?<![./…«(])\.\.(?=\s|$|\*|_)(?!\.)"), ("ngoặc rỗng", r"(?<![\w\]])\(\s*\)")):
                m = re.search(mau, x, re.I)
                if m:
                    ra.append((ten, x[max(0, m.start() - 40):m.end() + 30]))
    return ra
