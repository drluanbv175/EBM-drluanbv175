#!/usr/bin/env python3
"""Chuẩn trình bày DÙNG CHUNG cho MỌI sản phẩm của hệ (dashboard, bộ năm Word/PDF/HTML/Markdown, Obsidian, NotebookLM…).

Vì sao có tệp này (bác sĩ 06/12/2026, nguyên văn):
  «Tôi đã trao đổi và xử lí vấn đề trình bày nhưng việc thực hiện và bộ nhớ thực hiện không đúng,với một vấn đề cập nhật như thế
  nào không chấp nhận được.» — ảnh khung «Kết luận thực hành» suy tim: một đoạn 6.902 ký tự dồn kết luận, lịch sử 7 bản cập nhật và
  chữ hoa nhấn mạnh.
  «Tất cả các vấn đề,văn bản phải được trình bày đồng bộ với các tiểu chuẩn quốc tế,cấu trúc văn bản chuẩn mực ,của một chuẩn cập
  nhật chứng cứ y khoa,của một nghiên cứu y khoa.»
  «Không riêng gì Obsidian mà là vấn đề của hệ thống và phải luôn thể hiện sự đồng bộ từ hệ thống,Endnote,Obsidian.....»

Nguyên nhân gốc: luật trình bày ngày 05/12/2026 («kết luận tách câu đánh số; bản cập nhật theo ngày, mới nhất trước, mỗi câu một
dòng») chỉ được cài ở bộ sinh Obsidian; dashboard (template EW/DA) và bộ năm vẫn in `summary.conclusion` thành một đoạn. Mỗi kênh tự
trình bày ⇒ lệch nhau. Tệp này là NGUỒN DUY NHẤT của cấu trúc trình bày; template dashboard chứa bản JavaScript cùng thuật toán
(khối `EBM-TRINH-BAY-CHUAN`), test đối chiếu Python ↔ JavaScript trên cùng bộ mẫu chặn trôi lệch.

Cấu trúc chuẩn (theo cách trình bày của bản cập nhật chứng cứ quốc tế — thông điệp chính đánh số; «What's new / Version history»
tách riêng, mới nhất trước; tiêu đề chỉ nêu chủ đề; không dùng CHỮ HOA để nhấn mạnh — AMA Manual of Style):
  1. Tiêu đề = chủ đề + phạm vi. Ghi chú phiên bản «(cập nhật … 2026: …)» trong tiêu đề ⇒ chuyển xuống Lịch sử cập nhật.
  2. Kết luận thực hành = đoạn mở (nếu có) + các ý ĐÁNH SỐ (mỗi câu một ý; văn bản đã tự đánh «MỘT — HAI — …» thì mỗi khối là một ý).
  3. «Giới hạn và lưu ý» (câu mở bằng ⚠) tách khỏi các ý.
  4. «Lịch sử cập nhật»: mỗi bản một mục có ngày dd/mm/yyyy, MỚI NHẤT trước, mỗi câu một dòng.
  5. Chữ hoa nhấn mạnh tiếng Việt ⇒ chữ thường in đậm (giữ ý nhấn, bỏ «hét»); viết tắt (ESC, LVEF, ĐTĐ…) và nhãn [CẦN …] giữ nguyên.
  6. Số mũ, số chú thích là ký tự mũ thật: «10⁹/L», «kg/m²», «I² = 45%», «¹⁸F-FDG», không viết dính «109/L», «m2», «I2» (bác sĩ 27/12/2026:
     «số chú thích hoặc số mũ đôi phải đúng chuẩn định dạng»). Bảng `KY_HIEU` chỉ gồm mẫu chắc chắn; phông của số mũ ở `CSS_SO_MU`.

BẤT BIẾN: chỉ đổi BỐ CỤC — không rút gọn, không viết lại, không đổi chữ y khoa. `cau_truc_ket_luan` tự kiểm BẢO TOÀN (mọi câu gốc
có mặt đúng một lần); không bảo toàn ⇒ trả cấu trúc dự phòng (mỗi câu một ý theo thứ tự gốc, không dời lịch sử) và `bao_toan=False`.
Câu đúng nguyên văn «Cần bác sĩ kiểm chứng.» được tách ra cờ `kiem_chung` (sản phẩm nào cũng có lời nhắc riêng).

Tệp đồng bộ byte giữa `sync/skills/cap-nhat-chung-cu-y-khoa/tools/` (nguồn chuẩn) và `sync/skills/dark-analyst/tools/`; bản chạy ở
`EBM-Dashboards/tools/` và `EBM_MASTER/skill_assets/` chép từ nguồn chuẩn. Không phụ thuộc thư viện ngoài; chạy Mac lẫn Windows.
"""
from __future__ import annotations

import datetime as _dt
import html
import re
import unicodedata
from itertools import groupby

PHIEN_BAN = "1.4"
TIEU_DE_KET_LUAN = "Kết luận thực hành"
TIEU_DE_LUU_Y = "Giới hạn và lưu ý"
TIEU_DE_LICH_SU = "Lịch sử cập nhật"
# Tên mục của bốn trường `DATA.summary` — MỘT bộ chữ cho mọi kênh (dashboard EW/DA, Word/PDF, bản đọc, Obsidian, Markdown).
MUC_TOM_TAT = (("conclusion", TIEU_DE_KET_LUAN), ("doNow", "Nên làm hiện nay"), ("dontDo", "Không nên / giới hạn"),
               ("redFlags", "Cờ đỏ / chuyển tuyến"))

# ───────────────────────────── nhận diện câu ─────────────────────────────
_VIET_TAT = re.compile(r"(?:(?<!\w)(?:vd|v\.v|tr|cs|al|ts|bs|ths|pgs|gs|dr|mr|ms|no|fig|vol|tb|st|sl|n)|(?<![\w–-])[A-ZĐ])\.$",
                       re.IGNORECASE)
_MO_CAU = "«(\"“⚠"
# Câu MỞ một bản cập nhật: «Bản 04/11/2026 …», «Sửa 05/11/2026 (…)», «(7) Cập nhật 14/11/2026 — …», «BỔ SUNG ngày 14 tháng 9 năm
# 2026 — …», «Bản nối tiếp 13/11/2026 (…)». Ngày phải nằm trong 80 ký tự đầu và trước mọi dấu «. : ;».
_DONG_TU_CAP_NHAT = (r"(?:bản nối tiếp|bản hợp nhất|lượt nối tiếp|bản|cập nhật|sửa|rà lại|rà soát|bổ sung|đối chiếu|đính chính)")
RE_CAP_NHAT = re.compile(r"^(?:\(\d+\)\s*)?" + _DONG_TU_CAP_NHAT + r"(?!\w)[^.:;]{0,80}?(?<!\d)"
                         r"(?:(\d{1,2})/(\d{1,2})/(\d{4})|ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})|(20\d\d)(0[1-9]|1[0-2])([0-3]\d))(?!\d)",
                         re.IGNORECASE)
RE_KIEM_CHUNG = re.compile(r"^cần bác sĩ kiểm chứng(?: trước khi áp dụng)?[.!…]?$", re.IGNORECASE)
# Mốc thứ tự do chính văn bản đánh: «MỘT — », «HAI: », «(1) », «1. ».
_THU_TU_CHU = ("MỘT", "HAI", "BA", "BỐN", "NĂM", "SÁU", "BẢY", "TÁM", "CHÍN", "MƯỜI")
RE_MOC_THU_TU = re.compile(r"^(?:(" + "|".join(_THU_TU_CHU) + r")\s*[—–:-]\s*|\((\d{1,2})\)\s+|(\d{1,2})[.)]\s+(?=[^\d\s]))")
# Ghi chú phiên bản ở CUỐI tiêu đề: «… (cập nhật ngày 14 tháng 9 năm 2026: bổ sung …)».
RE_GHI_CHU_TIEU_DE = re.compile(r"\s*\(((?:cập nhật|bản nối tiếp|bản|bổ sung|sửa|rà soát|rà lại)(?!\w)[^()]*?\d{4}[^()]*)\)\s*$",
                                re.IGNORECASE)
# Đoạn lịch sử trong dòng eyebrow: «… — bản nối tiếp 13/11/2026 (…) · bản nối tiếp 06/12/2026 (…)».
RE_DOAN_EYEBROW = re.compile(r"(?:\s+—\s+|\s+·\s+|^)(?=(?:bản nối tiếp|bản hợp nhất|lượt nối tiếp|cập nhật|bổ sung|sửa)(?!\w)"
                             r"[^·]{0,40}?\d{1,2}/\d{1,2}/\d{4})", re.IGNORECASE)


def _la_dinh_danh(t: str, i: int) -> bool:
    """Dấu chấm ở vị trí `i` nằm trong DOI/URL/mã định danh (…/14651858.CD012967.pub2 · www.NEJM.org · doi:… · ….NCT0…) ⇒ KHÔNG
    phải câu dính (lỗi 06/12/2026: DOI bị chèn khoảng trắng thành «14651858. CD012967»)."""
    a = t.rfind(" ", 0, i) + 1
    b = t.find(" ", i)
    tok = t[a:(len(t) if b < 0 else b)]
    if "/" in tok or "@" in tok or re.match(r"(?i)(?:https?:|www\.|doi:)", tok):
        return True
    j = i
    while j > 0 and t[j - 1].isalpha():
        j -= 1
    if j < i and t[j].isupper():                 # «Tri.Fr», «U.S.», «ESC.EAS»: chữ trước dấu chấm mở bằng chữ hoa ⇒ tên/viết tắt
        return True
    m = re.match(r"[^\W_]+", t[i + 1:])
    return bool(m and any(c.isdigit() for c in m.group(0)))


def chuan_hoa(s) -> str:
    """NFC, gộp khoảng trắng; tách câu DÍNH («kiểm chứng.BỔ SUNG» ⇒ «kiểm chứng. BỔ SUNG») khi trước dấu chấm là chữ thường/số/ngoặc
    đóng và sau là chữ hoa đứng đầu một từ ≥ 2 chữ cái — trừ dấu chấm trong DOI/URL/mã định danh. Không đổi chữ nào khác."""
    t = unicodedata.normalize("NFC", str(s if s is not None else ""))
    t = re.sub(r"\s+", " ", t).strip()
    ra, n = [], len(t)
    for i, c in enumerate(t):
        ra.append(c)
        if (c == "." and 0 < i and i + 2 < n and (t[i - 1].islower() or t[i - 1].isdigit() or t[i - 1] in ")»”%")
                and t[i + 1].isupper() and t[i + 2].isalpha() and not _la_dinh_danh(t, i)):
            ra.append(" ")
    return "".join(ra)


def tach_cau(s) -> list:
    """Tách thành câu theo thứ tự gốc (không bỏ chữ nào): cắt sau «. ! ?» + khoảng trắng khi chữ kế tiếp viết hoa, là số, mở ngoặc
    /ngoặc kép hoặc «⚠»; KHÔNG cắt trong ngoặc, sau chữ viết tắt («vd.», «et al.») hay chữ cái đơn («A.»)."""
    t = chuan_hoa(s)
    ra, bd, sau, n = [], 0, 0, len(t)
    for i, c in enumerate(t):
        if c in "([{":
            sau += 1
        elif c in ")]}":
            sau = max(0, sau - 1)
        elif c in ".!?" and sau == 0 and i + 2 < n and t[i + 1] == " ":
            k = t[i + 2]
            if (k.isupper() or k.isdigit() or k in _MO_CAU) and not _VIET_TAT.search(t[bd:i + 1]):
                ra.append(t[bd:i + 1].strip())
                bd = i + 2
    if t[bd:].strip():
        ra.append(t[bd:].strip())
    return ra


def _ngay_cap_nhat(cau: str):
    m = RE_CAP_NHAT.match(cau)
    if not m:
        return None
    return _ngay_tu_nhom(m.groups())


def _ngay_tu_nhom(g):
    """(năm, tháng, ngày) từ 9 nhóm: dd/mm/yyyy · «ngày D tháng M năm Y» · yyyymmdd (tên tệp «20261107»)."""
    if g[0]:
        d, mo, y = g[0], g[1], g[2]
    elif g[3]:
        d, mo, y = g[3], g[4], g[5]
    else:
        y, mo, d = g[6], g[7], g[8]
    d, mo, y = int(d), int(mo), int(y)
    if not (1 <= d <= 31 and 1 <= mo <= 12):
        return None
    return y, mo, d


def _moc(cau: str):
    """(số thứ tự, độ dài mốc) nếu câu mở bằng mốc thứ tự do văn bản tự đánh; ngược lại None."""
    m = RE_MOC_THU_TU.match(cau)
    if not m:
        return None
    so = _THU_TU_CHU.index(m.group(1)) + 1 if m.group(1) else int(m.group(2) or m.group(3))
    return so, m.end()


def _du_phong(cau: list, kiem_chung: bool) -> dict:
    return {"mo_dau": [], "y": [[c] for c in cau], "luu_y": [], "lich_su": [], "kiem_chung": kiem_chung, "bao_toan": False}


def cau_truc_ket_luan(s) -> dict:
    """Cấu trúc chuẩn của một kết luận: {mo_dau: [câu], y: [[câu…]…], luu_y: [câu], lich_su: [{ngay: dd/mm/yyyy, cau: [câu]}…]
    (mới nhất trước; cùng ngày giữ thứ tự gốc), kiem_chung: bool, bao_toan: bool}. Xem docstring module."""
    goc = tach_cau(s)
    kiem_chung = any(RE_KIEM_CHUNG.match(c) for c in goc)
    cau = [c for c in goc if not RE_KIEM_CHUNG.match(c)]
    chinh, ban = [], []
    for c in cau:
        ngay = _ngay_cap_nhat(c)
        if ngay:
            ban.append([ngay, [c]])
        elif ban:
            ban[-1][1].append(c)
        else:
            chinh.append(c)
    luu_y, than = [], []
    for c in chinh:
        if luu_y or c.startswith("⚠"):
            luu_y.append(c)
        else:
            than.append(c)
    moc = [_moc(c) for c in than]
    if any(moc):
        dau = next(i for i, m in enumerate(moc) if m)
        mo_dau, y = than[:dau], []
        for c, m in zip(than[dau:], moc[dau:]):
            if m:
                bo = m[1] if m[0] == len(y) + 1 else 0    # mốc khớp số thứ tự của danh sách ⇒ số đánh thay cho mốc
                y.append([c[bo:]])
            else:
                y[-1].append(c)
    else:
        mo_dau, y = [], [[c] for c in than]
    xep = sorted(range(len(ban)), key=lambda i: (tuple(-x for x in ban[i][0]), i))
    lich_su = [{"ngay": "%02d/%02d/%04d" % (ban[i][0][2], ban[i][0][1], ban[i][0][0]), "cau": ban[i][1]} for i in xep]
    kq = {"mo_dau": mo_dau, "y": y, "luu_y": luu_y, "lich_su": lich_su, "kiem_chung": kiem_chung, "bao_toan": True}
    if not bao_toan(goc, kq):
        return _du_phong(cau, kiem_chung)
    return kq


def bao_toan(goc_cau: list, kq: dict) -> bool:
    """Mọi câu gốc có mặt ĐÚNG một lần trong cấu trúc (mốc thứ tự bị bỏ vì đã thành số đánh được tính bằng cách so phần còn lại)."""
    ra = list(kq["mo_dau"]) + [c for khoi in kq["y"] for c in khoi] + list(kq["luu_y"])
    ra += [c for b in kq["lich_su"] for c in b["cau"]]
    goc = [c for c in goc_cau if not RE_KIEM_CHUNG.match(c)]
    if len(ra) != len(goc):
        return False
    con = sorted(goc)
    for c in ra:
        hit = next((g for g in con if g == c or (g.endswith(c) and _moc(g) and g[_moc(g)[1]:] == c)), None)
        if hit is None:
            return False
        con.remove(hit)
    return not con


# ───────────────────────────── tiêu đề · eyebrow ─────────────────────────────
def tach_tieu_de(q) -> tuple:
    """(tiêu đề chủ đề, ghi chú phiên bản hoặc ""). Chỉ tách ngoặc CUỐI tiêu đề mở bằng «cập nhật/bản/bổ sung/sửa…» có năm."""
    t = chuan_hoa(q)
    m = RE_GHI_CHU_TIEU_DE.search(t)
    if not m or not t[:m.start()].strip():
        return t, ""
    return t[:m.start()].rstrip(), m.group(1).strip()


def tach_eyebrow(e) -> tuple:
    """(phần mô tả, [đoạn lịch sử…]): cắt dòng eyebrow tại «— bản nối tiếp dd/mm/yyyy …» / «· cập nhật dd/mm/yyyy …»."""
    t = chuan_hoa(e)
    vt = [m.start() for m in RE_DOAN_EYEBROW.finditer(t)]
    if not vt:
        return t, []
    dau = t[:vt[0]].strip()
    doan = []
    for i, a in enumerate(vt):
        b = vt[i + 1] if i + 1 < len(vt) else len(t)
        x = re.sub(r"^\s*[—·]\s*", "", t[a:b]).strip()
        if x:
            doan.append(x)
    return dau, doan


# ───────────────────────────── số mũ, số chú thích ─────────────────────────────
# ▼ KÝ HIỆU CÓ SỐ MŨ ▼ — khối này trùng từng ký tự ở `tools/so_mu.py` và `trinh_bay_chuan.py`; bảng `KY_HIEU` trùng bản JavaScript của dashboard.
# Chữ thuần không còn dấu vết số mũ («50 × 109/L» của PubMed, «kg/m2» gõ tay). Chỉ nhận mẫu mà cách đọc khác là vô nghĩa: «109/L» luôn là
# 10⁹ mỗi lít; «103/µL» có thể đúng là 103 tế bào nên chỉ nhận khi đứng sau dấu nhân. Mỗi mẫu có hai nhóm: (1) giữ nguyên, (2) nâng thành số
# mũ; ký tự nằm ngoài hai nhóm («^», ngoặc) bị bỏ. Viết bằng cú pháp chung của Python và JavaScript.
_CHU = "A-Za-zÀ-ỹ"
_HET = r"(?![0-9%s_]|[.,·][0-9])" % _CHU
_DV1 = r"(?:mg|g|[µμ]g|ng|pg|mL|ml|[µμ]L|L|mmol|[µμ]mol|nmol|mEq|U|IU|UI|kcal|kJ|m|cm|kg|W)"
_DV2 = r"(?:kg|mg|g|[µμ]g|mcg|ng|IU|UI|U|mL|ml|L|l|lít|min|phút|giờ|h|day|ngày|W|kcal|kJ|Gy|mCi|MBq|mmol|mol|cells|tế bào|người|patients?)"
_NOI = r"(?:\s?[·⋅.]\s?|\s)"
_NHANH = (r"(?<!I1 and )(?<!I1 và )(?<!I1\) and )(?<!I1, )(?<!I1/)"         # «I1 and I2 groups»: tên nhánh thử nghiệm, không phải thống kê I²
          r"(?<![Mm]ục )(?<!ACCORD )")                                     # «mục I2 của ACCORD»: mã mục của bảng kiểm báo cáo
KY_HIEU = (
    # luỹ thừa của 10 có dấu mũ: «10^9», «10^(-3)», «10*9/L» (UCUM), «10(9)/L» (PubMed cũ)
    r"((?:^|[^0-9])10)\s?\^\s?[({]?([-−–+]?[0-9]{1,2})[)}^]?(?![0-9])",
    r"((?:^|[^0-9.,])10)\*([0-9]{1,2})(?=\s?/\s?[A-Za-zµμ])",
    r"((?:^|[^0-9.,])10)\(([0-9]{1,2})\)(?=\s?/\s?[A-Za-zµμ]|\s?(?:cells|CFU|copies|tế bào|bản sao))",
    # sau dấu nhân: «× 10−3», «× 109/L», «x 106 tế bào»; «·» không tính là dấu nhân vì «1·10–1·26» của Lancet là khoảng 1,10 đến 1,26
    r"([×xX*]\s?10)([-−–][1-9]|−[1-9][0-9])(?![0-9%]|[.,·][0-9])",
    r"((?:^|[^%s])[Pp](?:[- ](?:trend|value|interaction))?\s?(?:[=<≤]|&lt;)\s?[0-9][0-9.,·]*\s?[×xX*]\s?10)([-–][1-9][0-9])(?![0-9%%]|[.,·][0-9])" % _CHU,
    r"([×xX*]\s?10)([2-9]|1[0-3])(?=\s?/\s?(?:[Ll]|[µμu][Ll]|m[Ll]|d[Ll]|mm|cm|kg|g|lít)(?![A-Za-zÀ-ỹ])"
    r"|\s?(?:cells?|CFU|cfu|copies|organisms?|platelets|tế bào|bản sao|tiểu cầu|bạch cầu|vi khuẩn|per|vg)(?![A-Za-zÀ-ỹ])"
    r"|\s?(?:IU|UI|U)\s?/\s?m?[Ll]|\s?(?:to|and|đến|và|-|–)\s?[<≤]?\s?[0-9][0-9.,]*\s?[×xX]\s?10)",
    r"((?:^|[^0-9.,])10)(9|12)(?=\s?/\s?(?:[Ll]|lít)(?![A-Za-zÀ-ỹ]))",
    # diện tích, thể tích: «cm2», «mm3», «kg/m2», «1,73 m2», «(m2)»
    r"((?:^|[^%s_])[cdkmµμ]m)\^?([23])%s" % (_CHU, _HET),
    # «B/m2» trong công thức gộp ước lượng là số bộ dữ liệu gán bổ sung ⇒ «/m2» chỉ đổi khi trước dấu gạch là đơn vị đo
    r"((?:(?:^|[^%s])(?:%s|[cm]?m[²³]?|Kg|grains|particles|spores|hạt)\s?/\s?|per |mỗi |(?:^|[^%s0-9.,])[0-9][0-9.,]*\s?)m)\^?([23])%s" % (_CHU, _DV2, _CHU, _HET),
    r"(\(\s?m)\^?([23])(?=\s?\))",
    # đơn vị có số mũ âm: «mL·kg−1·min−1»; «day» chỉ nhận dấu trừ thật vì «day-1» còn là ngày thứ nhất
    r"((?:^|[^%s])%s%s(?:kg|min|hr?|L|l|mL|ml|dL|s|m|phút|giờ))([-−–][123])%s" % (_CHU, _DV1, _NOI, _HET),
    # mức lọc cầu thận viết bằng số mũ âm: «mL·min−1·1,73 m−2», «mL/min/1.73 m-2»
    r"((?:^|[^%s])%s%smin)([-−–]1)(?=\s?[·⋅.]?\s?\[?1[.,·]73\s?m)" % (_CHU, _DV1, _NOI),
    r"((?:^|[^0-9.,])1[.,·]73\s?m\]?)([-−–]2)%s" % _HET,
    r"((?:^|[^%s])%s%s(?:day|d|ngày|week|tuần))(−[123])%s" % (_CHU, _DV1, _NOI, _HET),
    r"(⁻[¹²³]%s(?:kg|min|hr?|L|l|mL|ml|dL|s|m|day|d|phút|giờ|ngày|week|wk|month|year|yr|tuần|tháng|năm))([-−–][123])%s" % (_NOI, _HET),
    # thống kê: I², χ², τ², η², ω², σ², R²; «{tau2}», «"tau2"» trong khuôn câu là tên biến
    r"((?:^|[^%s0-9])%sI)(2)(?=\s*(?:[=:<>≤≥≈~¼…]|&[lg]t;)|\s?\(?\s?[0-9]{1,3}(?:[.,][0-9]+)?\s?%%|\s?\((?:%%|95)"
    r"|\s[0-9]{1,3}(?:[.,][0-9]+)?(?:[-–—,;)]|\s(?:phần trăm|với|và|ở)(?![%s]))"
    r"|[-\s]+(?:statistics?|values?|results?|tests?|was|were|is|of|and|index|thống kê|là|cao|thấp|từ|trên|dưới|lớn|nhỏ|không|đều|gần|khoảng|chỉ|đến|tới|theo"
    r"|cho|của|và|hoặc|rất|thường|vượt|bằng|nằm)(?![%s]))" % (_CHU, _NHANH, _CHU, _CHU),
    r"((?:[Hh]eterogeneity|[Ii]nconsistency|dị biệt|đồng nhất|nhất quán|thống kê|[Bb]áo cáo|[Bb]áo|[Đđ]ánh giá|[Đđ]o|[Gg]hi nhận|[Dd]ùng|[Nn]êu|[Nn]gưỡng"
    r"|bằng|dù|cả ở|cao|95%%|(?:assessed|measured|quantified|evaluated|calculated|estimated|expressed) (?:with|using|by|as|via)(?: the)?)[\s,(:—–]{1,4}I)(2)(?![0-9%s_])" % _CHU,
    r"((?:τ[2²]|[Tt]au[2²]|χ[2²]|[Cc]hi[2²]|Cochran Q|(?:^|[^%s])Q)\)?[\s,;/]{1,3}(?:và |and |hoặc |or )?I)(2)(?![0-9%s_])" % (_CHU, _CHU),
    r"((?:^|[^%s0-9])I)(2)(?=[\s,;/]{1,3}(?:và |and |hoặc |or )?(?:τ|[Tt]au|χ|[Cc]hi|Cochran|Q(?![%s])|khoảng dự báo|prediction interval))" % (_CHU, _CHU),
    # ô bảng chỉ có «I2»: ở đầu hàng thì ô kế bên phải là số, vì «| I2 | Introduction |» là mã mục của bảng kiểm ACCORD; chữ «I2» đứng
    # một mình không đủ căn cứ nên giữ nguyên
    r"((?<!\n)(?<!^)\|[^\S\n]*I)(2)(?=\s*(?:\||$))",
    r"((?:^|\n)[^\S\n]*\|[^\S\n]*I)(2)(?=[^\S\n]*\|[^\S\n]*(?:[0-9<>≤≥=≈~]|&[lg]t;))",
    r"((?:^|[^%s0-9])[IRr])\^(2)(?![0-9%s_*])" % (_CHU, _CHU),
    r"([χτσω]|ηp?|(?:^|[^%s_{\x22'])(?:[Cc]hi|[Tt]au|[Ee]ta))\^?(2)(?![0-9%s_]|[\s-]receptor)" % (_CHU, _CHU),
    r"((?:^|[^%s0-9])[Rr])(2)(?=\s*(?:[=<>≤≥≈]|&[lg]t;)\s*[-−]?(?:0?[.,][0-9]|[01](?![0-9.,])|[0-9.,]+\s?%%))" % _CHU,
    r"((?:[Aa]djusted|[Pp]seudo|Nagelkerke(?:['’]s)?|McFadden|[Hh]ệ số xác định|hiệu chỉnh)[\s-]R)(2)(?![0-9%s])" % _CHU,
    r"((?:regression|hồi quy)\s?\(R)(2)(?![0-9%s])" % _CHU,
    # ion, đồng vị phóng xạ, độ C
    r"((?:^|[^%s0-9])(?:Ca|Mg|Fe|Zn|Cu|Mn|Ba|Sr|Al|Cr|Pb|Hg|Cd|Ni))([23]\+)(?![0-9%s+])" % (_CHU, _CHU),
    r"((?:^|[\s(\[,;>]|(?:[Ll]ow|[Hh]igh)-)(?<!itamin )(?:Na|K|H|Li))(\+)(?![0-9%s+])" % _CHU,
    r"(⁺\s?/\s?(?:Na|K|H|Li))(\+)(?![0-9%s+])" % _CHU,
    r"((?:^|[^%s0-9.,]))(99m(?=Tc(?![a-zà-ỹ0-9]))|18(?=F-(?:[A-Z]|[Ff]l[ou]|tetraf|choline|piflu|fallyp|sodium))|6[78](?=Ga(?![a-zà-ỹ0-9]))"
    r"|177(?=Lu(?![a-zà-ỹ0-9]))|12[345](?=I(?![A-Za-zÀ-ỹ0-9]))|131(?=I(?![A-Za-zÀ-ỹ0-9]))|11(?=C-(?:PiB|PIB|acet|chol|meth))|13(?=N-(?:am|NH3))"
    r"|15(?=O-(?:H2O|water|nước))|64(?=Cu(?![a-zà-ỹ0-9]))|82(?=Rb(?![a-zà-ỹ0-9]))|89(?=Zr(?![a-zà-ỹ0-9]))|90(?=Y-)|111(?=In(?![a-zà-ỹ0-9]))"
    r"|201(?=Tl(?![a-zà-ỹ0-9]))|22[35](?=(?:Ra|Ac)(?![a-zà-ỹ0-9])))" % _CHU,
    r"([\[(])(18(?=F\\?(?:[\])]|\]-)[A-Za-z])|1[14](?=C\\?(?:[\])]|\]-)[A-Za-z])|6[48](?=(?:Ga|Cu)\\?(?:[\])]|\]-)[A-Z]))",                      # «[18F]FDG», «[11C]Pittsburgh», «[14C]metformin»
    # test hơi thở urê: «13C-UBT», «13C/14C», «13C or 14C urea»; «14C» của mục khuyến cáo (14A–14C) không đổi
    r"((?:^|[^%s0-9.,]))(1[34])(?=C(?:[-‐–]?\s?(?:UBT|ure|label|or |and |hoặc |và |NMR|HSQC)|\s?/\s?1[34]C)(?!\s?1[0-9][ABD]))" % _CHU,
    r"((?:hơi thở|test thở|[Uu]rê|[Uu]rea|breath tests?)\s\(?|[1¹][3³]C\s?/\s?)(1[34])(?=C(?![a-zà-ỹ0-9]))",
    r"([0-9]\s?)(o)(?=C(?![%s0-9]))" % _CHU,
)
# Giữ nguyên từng ký tự: địa chỉ trang, DOI, ảnh nhúng (chữ base64 có cả «8t/m3/NQ»), mã nội dòng, đích liên kết, thẻ HTML, và câu trích đang
# nói về chính lỗi này («bản văn bản in «0.5×109 per litre», mất định dạng số mũ»).
KY_HIEU_GIU = (r"((?:https?://|www\.)\S+|\b10\.[0-9]{4,9}/\S+|data:[a-z]+/[^\s\x22')<>]+|`[^`]*`|\[\[[^\]|]*|\]\([^)]*\)|</?[A-Za-z][^<>]*>"
               r"|«[^»]*»(?=[^.;»]{0,40}số mũ))")
KY_HIEU_CO = (r"10\s?[\^*(]|[×xX*]\s?10[-−–0-9]|10(?:9|12)\s?/|m\^?[23]|[gnhLlsmtờydkr\]][-−–][123]|[IRr]\^?2|(?:[χτσω]|ηp?|hi|au|ta)\^?2|[23]\+|(?:Na|K|H|Li)\+"
              r"|[0-9]m?(?:Tc|F|Ga|Lu|I|C|N-|O-|Cu|Rb|Zr|Y-|In|Tl|Ra|Ac)|oC")      # lọc nhanh: dòng không có dấu hiệu nào thì khỏi dò bảng
_NANG = str.maketrans("0123456789+-−–mo", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻ᵐ°")
_RX_KY_HIEU, _RX_GIU, _RX_CO = tuple(re.compile(x) for x in KY_HIEU), re.compile(KY_HIEU_GIU), re.compile(KY_HIEU_CO)


def chuan_ky_hieu(s: str) -> str:
    """Trả lại số mũ cho chữ thuần ở các mẫu chắc chắn trong `KY_HIEU`: «50 × 109/L» ⇒ «50 × 10⁹/L», «kg/m2» ⇒ «kg/m²», «I2 = 45%» ⇒ «I² = 45%»,
    «Ca2+» ⇒ «Ca²⁺». Chỉ đổi dạng ký tự; chạy lại không đổi gì thêm."""
    if not s or not _RX_CO.search(s):
        return s
    phan = _RX_GIU.split(s)
    for i in range(0, len(phan), 2):              # phần lẻ là chỗ phải giữ nguyên
        dong = phan[i].split("\n")
        co = [_RX_CO.search(d) is not None for d in dong]
        # Tệp dài chỉ dò các dòng có dấu hiệu cùng dòng kề trên, kề dưới (đơn vị bị ngắt dòng «kg/» rồi «m2» vẫn nhận ra)
        gan, ra = [any(co[max(0, j - 1):j + 2]) for j in range(len(dong))], []
        for do, nhom in groupby(range(len(dong)), gan.__getitem__):
            khoi = "\n".join(dong[j] for j in nhom)
            for rx in _RX_KY_HIEU if do else ():
                khoi = rx.sub(lambda m: m[1] + m[2].translate(_NANG), khoi)
            ra.append(khoi)
        phan[i] = "\n".join(ra)
    return "".join(phan)


# Times New Roman của macOS chỉ có ¹ ² ³; ⁰ ⁴–⁹ ⁻ ⁺ bị vẽ bằng phông khác nên «¹⁸F», «10⁻³» lệch cỡ. Khai lại đúng tên phông này: chữ thường vẫn là
# Times New Roman, riêng số mũ và chỉ số dưới lấy trọn từ STIX Two Text (có sẵn trên macOS, cùng dáng Times). Máy Windows không có STIX thì dùng
# chính Times New Roman, vốn đủ các ký tự này. Mọi trang HTML, bản in PDF và kho Obsidian dùng chung khối này.
_KIEU_TIMES = (("100 500", "normal", "", "PSMT"), ("600 900", "normal", " Bold", "PS-BoldMT"),
               ("100 500", "italic", " Italic", "PS-ItalicMT"), ("600 900", "italic", " Bold Italic", "PS-BoldItalicMT"))
_STIX = 'local("STIX Two Text"),local("STIXTwoText"),'
CSS_SO_MU = "".join(
    '@font-face{font-family:"Times New Roman";font-weight:%s;font-style:%s;src:%slocal("Times New Roman%s"),local("TimesNewRoman%s")%s}\n'
    % (dam, kieu, ('local("STIX Two Text Italic"),local("STIXTwoText-Italic"),' if kieu == "italic" else "") + _STIX if mu else "",
       ten, ma, ";unicode-range:U+00B2-00B3,U+00B9,U+1D43-1D61,U+2070-209F" if mu else "")
    for mu in (False, True) for dam, kieu, ten, ma in _KIEU_TIMES)


def gan_phong_so_mu(html: str) -> str:
    """Trang HTML dùng Times New Roman ⇒ thêm `CSS_SO_MU` vào cuối <head> (không có <head> thì sau thẻ <style> đầu tiên). Luỹ đẳng;
    trang không dùng Times New Roman giữ nguyên."""
    if "Times New Roman" not in html or "U+2070-209F" in html:
        return html
    khoi = "<style>\n" + CSS_SO_MU + "</style>\n"
    for moc in ("</head>", "</style>"):
        i = html.find(moc)
        if i >= 0:
            i += len(moc) if moc == "</style>" else 0
            return html[:i] + khoi + html[i:]
    return html
# ▲ KÝ HIỆU CÓ SỐ MŨ ▲


# ───────────────────────────── chữ hoa nhấn mạnh ─────────────────────────────
# Một từ được HẠ chữ thường chỉ khi đúng cấu trúc MỘT âm tiết tiếng Việt (phụ âm đầu? + 1–3 nguyên âm + phụ âm cuối?) sau khi bỏ dấu
# thanh — «ƯCMC», «ĐTĐ», «CHA₂DS₂-VA», «COPD», «LVEF» không phải âm tiết ⇒ giữ nguyên. Viết tắt y khoa TRÙNG dạng âm tiết thì liệt kê
# ở `_VIET_TAT_TRUNG_AM_TIET`. Đo 06/12/2026 trên 260 dashboard (590 cụm nhấn mạnh).
_DAU_THANH = {"\u0300", "\u0301", "\u0303", "\u0309", "\u0323"}
# v1.3 (06/12/2026): phần nguyên âm phải là MỘT VẦN tiếng Việt có thật — trước đó mọi dãy 1–3 nguyên âm đều được nhận nên «PII»,
# «AGREE II», «CEA», «DEEP» bị coi là âm tiết và hạ chữ thường («**không pii**», «AGREE ii»). Bảng vần gồm cả dạng KHÔNG dấu mũ/móc
# («LUU», «MUON», «VIET» — chữ hoa gõ không dấu) vì luật nhấn mạnh nhận cả từ không dấu ở `_TU_KHONG_DAU_NHAN_MANH`. Phép đo cùng ngày
# trên 3.851 tệp (NotebookLM · vault · phái sinh) + chữ của 260 dashboard: đổi đúng 4 nhóm, cả 4 là sửa lỗi, không hồi quy.
# Bản JS (`laAmTiet` trong khối EBM-TRINH-BAY-CHUAN) phải cùng bảng vần và cùng thứ tự thử phụ âm đầu.
_VAN_CO_DAU = ("a ă â e ê i o ô ơ u ư y ai ao au ay âu ây eo êu ia iê iu oa oă oe oi oo ôi ơi ua uâ uê ui uô uơ uy ưa ưi ươ ưu yê "
               "iêu yêu oai oay oeo uây uôi uya uyê uyu ươi ươu").split()
VAN_HOP_LE = frozenset(_VAN_CO_DAU) | frozenset(x.translate(str.maketrans("ăâêôơư", "aaeoou")) for x in _VAN_CO_DAU)
_PHU_AM_DAU = ("ngh", "ng", "nh", "ch", "gh", "gi", "kh", "ph", "qu", "th", "tr") + tuple("bcdđghklmnprstvx") + ("",)
_RE_VAN = re.compile(r"^([aăâeêioôơuưy]{1,3})(?:ch|ng|nh|[cmnpt])?$")
_VIET_TAT_TRUNG_AM_TIET = {"DOAC", "NOAC", "THA", "TIA", "CAP", "MAC", "HAP", "VAP", "MI", "PE", "CI", "MA", "TAC", "GI"}
# Từ tiếng Việt KHÔNG dấu hay bị viết hoa để nhấn mạnh («chứng cứ CAO», «tăng liều NHANH») — luật dấu không nhận ra nên liệt kê (kế thừa
# danh sách của bản đọc cũ). Đo 06/12/2026 trên 118 dashboard: «AN» và «TIM» trùng chữ viết tắt tên tác giả («Barkun AN», «Korevaar TIM»)
# — cùng «BA», «DA» («Lipson DA») — ⇒ KHÔNG liệt kê; đứng cạnh từ nhận được («AN TOÀN», «SUY TIM», «QUA DA») thì cụm vẫn được nhận.
# Bổ sung từ phép đo cùng ngày: SUY, NGAY, SAU, HAI.
_TU_KHONG_DAU_NHAN_MANH = {"NHANH", "SOM", "MUON", "CAO", "THAP", "MOI", "RUNG", "GAN", "THAN", "MAU", "NANG", "NHE", "DAI", "NGAN", "TOAN",
                           "SUY", "NGAY", "SAU", "HAI"}

# Danh từ riêng: sau khi hạ chữ hoa nhấn mạnh phải viết hoa lại đúng chính tả («VIỆT NAM» ⇒ «Việt Nam», không phải «Việt nam»).
# Đo 06/12/2026 trên 118 dashboard: Việt Nam 13 · Hàn Quốc 2 · châu Âu 1; các tên còn lại thêm để phủ cùng họ.
DANH_TU_RIENG = ("Việt Nam", "Hàn Quốc", "Nhật Bản", "Trung Quốc", "Hoa Kỳ", "Đông Nam Á", "châu Á", "châu Âu", "châu Phi", "châu Mỹ",
                 "Bộ Y tế", "Hà Nội", "Hồ Chí Minh")
_RE_DANH_TU_RIENG = re.compile(r"(?<!\w)(%s)(?!\w)" % "|".join(re.escape(x.lower()) for x in sorted(DANH_TU_RIENG, key=len, reverse=True)))
_DTR = {x.lower(): x for x in DANH_TU_RIENG}


def _bo_thanh(s: str) -> str:
    return unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", s) if c not in _DAU_THANH))


def _cau_truc_am_tiet(w: str) -> bool:
    """`w` (chữ thường, đã bỏ dấu thanh) = phụ âm đầu? + VẦN có thật + phụ âm cuối? — thử mọi cách tách phụ âm đầu («GIỮ» = gi+ư,
    «GÌ» = g+i; «QUỐC» = qu+ô)."""
    for d in _PHU_AM_DAU:
        if w.startswith(d):
            m = _RE_VAN.match(w[len(d):])
            if m and m.group(1) in VAN_HOP_LE:
                return True
    return False


def _la_am_tiet(tok: str) -> bool:
    return _cau_truc_am_tiet(_bo_thanh(tok.lower())) and tok not in _VIET_TAT_TRUNG_AM_TIET


def _co_dau(tok: str) -> bool:
    return any(ord(c) > 127 for c in tok)


def _cac_tu(t: str) -> list:
    """[(đầu, cuối)] của từng dãy CHỮ CÁI liền nhau (`str.isalpha`) — chữ số, «₂», gạch nối… cắt từ."""
    ra, i, n = [], 0, len(t)
    while i < n:
        if t[i].isalpha():
            j = i
            while j < n and t[j].isalpha():
                j += 1
            ra.append((i, j))
            i = j
        else:
            i += 1
    return ra


def _bo_trang_tri_cuoi(x: str) -> str:
    """Bỏ ở CUỐI `x`: khoảng trắng, dấu nhấn mạnh «*», ký hiệu TRANG TRÍ (biểu tượng ⚪ 🔴 ✅ — loại Unicode «So»; số khoanh ①; «•»;
    bộ chọn biến thể emoji) — để nhận đúng đầu câu/đầu ô/đầu tiêu đề khi chữ đứng sau biểu tượng (lỗi 06/12/2026: «> [!warning] ⚪
    chưa đo được», «. **ở NGƯỜI…**»). Bản JS: `boTrangTriCuoi` — hai bản phải cùng tập ký tự."""
    i = len(x)
    while i and (x[i - 1].isspace() or x[i - 1] in "*•\ufe0f\u200d" or "\u2460" <= x[i - 1] <= "\u24ff"
                 or unicodedata.category(x[i - 1]) == "So"):
        i -= 1
    return x[:i]


def _cum_nhan_manh(t: str, cam: list, dau_cau: str = ".!?:—") -> list:
    """[(đầu, cuối, chữ_mới)] của mỗi CỤM chữ hoa nhấn mạnh trong `t` (bỏ qua vị trí `cam[i]` = True) — lõi dùng chung cho
    `doan_nhan_manh` (một trường) và `chuan_hoa_md` (cả tài liệu Markdown). `dau_cau`: ký tự kết thúc câu/ô ⇒ chữ sau nó viết hoa."""
    tu = [(a, b) for a, b in _cac_tu(t) if not cam[a]]

    def hoa(x):
        # Từ dính chữ số (FEV1, SGLT2i, 2D) là KÝ HIỆU, không phải chữ nhấn mạnh — không vào cụm (lỗi 06/12/2026: «**và hoặc FEV**1»).
        w = t[x[0]:x[1]]
        sat_so = (x[0] > 0 and t[x[0] - 1].isdigit()) or (x[1] < len(t) and t[x[1]].isdigit())
        return len(w) >= 2 and w.isupper() and not sat_so
    def hoa1(x):
        # Chữ MỘT ký tự có dấu (Ý, Ở, Ủ…) là từ tiếng Việt: nhập cụm khi sát một từ hoa ≥ 2 chữ («Ý TƯỞNG TỰ SÁT»).
        w = t[x[0]:x[1]]
        return len(w) == 1 and w.isupper() and _co_dau(w)

    def sat(j, k):
        return re.fullmatch(r"[ \-–]+", t[tu[j][1]:tu[k][0]]) is not None
    ra, i = [], 0
    while i < len(tu):
        if not (hoa(tu[i]) or (hoa1(tu[i]) and i + 1 < len(tu) and hoa(tu[i + 1]) and sat(i, i + 1))):
            i += 1
            continue
        j = i
        while j + 1 < len(tu) and (hoa(tu[j + 1]) or hoa1(tu[j + 1])) and sat(j, j + 1):
            j += 1
        nhom = tu[i:j + 1]
        # Điều kiện «có từ tiếng Việt viết hoa» phải do một từ ≥ 2 chữ thoả — chữ MỘT ký tự chỉ được nhập cụm, không tự lập cụm
        # (lỗi 06/12/2026: «Ở EF ≥60%» đầu câu bị coi là cụm nhấn mạnh ⇒ «**Ở EF**», lần chạy sau hạ thành «**ở EF**»).
        if any(b - a >= 2 and (_co_dau(t[a:b]) or t[a:b] in _TU_KHONG_DAU_NHAN_MANH) and _la_am_tiet(t[a:b]) for a, b in nhom):
            a, b = nhom[0][0], nhom[-1][1]
            doan, p = [], a
            for x0, x1 in nhom:
                doan.append(t[p:x0])
                w = t[x0:x1]
                doan.append(w.lower() if _la_am_tiet(w) else w)
                p = x1
            chu = _RE_DANH_TU_RIENG.sub(lambda m: _DTR[m.group(1)], "".join(doan))
            truoc = _bo_trang_tri_cuoi(t[:a])   # «. **Ở …**», «| ⚪ …»: dấu nhấn mạnh/biểu tượng không che đầu câu (luỹ đẳng)
            if (not re.search(r"\w", truoc) or truoc[-1] in dau_cau) and chu[:1].islower():
                chu = chu[:1].upper() + chu[1:]
            ra.append((a, b, chu))
        i = j + 1
    return ra


# Ngày ISO «2026-12-06[T10:30]» trong chữ HIỂN THỊ ⇒ «06/12/2026[ 10:30]» (chuẩn ngày toàn hệ). Không khớp trong URL/đường dẫn/mã.
# Mốc có MÚI GIỜ («…T05:56:42Z», «…07:03:29+07:00» — dấu thời gian của sổ khoá/ảnh chụp) ⇒ đổi sang giờ Việt Nam, ghi «(giờ Việt Nam)»
# (lỗi 06/12/2026: phép đo độc lập bắt «2026-12-04T05:56:42Z» còn nguyên trong vault vì mẫu không nhận hậu tố múi giờ).
_RE_ISO = re.compile(r"(?<![\w/.-])(20[0-9]{2})-([01][0-9])-([0-3][0-9])"
                     r"(?:[T ]([0-2][0-9]):([0-5][0-9])(?::[0-5][0-9](?:\.[0-9]+)?)?(Z|[+-][01][0-9]:?[0-5][0-9])?|/([0-3][0-9])|([a-z]))?"
                     r"(?![\w/-]|[.:]\w)")   # «.»/«:» cuối câu, nhãn được


def _iso_vn(m) -> str:
    y, mo, d, h, mi, z, den, ban = m.groups()
    if den:                                        # khoảng ngày «2026-07-23/24» ⇒ «23–24/07/2026»; ngày sau không lớn hơn thì không đoán
        return "%s–%s/%s/%s" % (d, den, mo, y) if int(den) > int(d) else m.group(0)
    if ban:                                        # mã bản trong ngày «2026-11-20c» ⇒ «20/11/2026 bản c»
        return "%s/%s/%s bản %s" % (d, mo, y, ban)
    if h and z:
        try:
            lech = 0 if z == "Z" else (1 if z[0] == "+" else -1) * (int(z[1:3]) * 60 + int(z[-2:]))
            t = _dt.datetime(int(y), int(mo), int(d), int(h), int(mi)) + _dt.timedelta(minutes=7 * 60 - lech)
        except ValueError:
            return m.group(0)                      # mốc không hợp lệ ⇒ giữ nguyên, không đoán
        return t.strftime("%d/%m/%Y %H:%M") + " (giờ Việt Nam)"
    return "%s/%s/%s" % (d, mo, y) + ((" %s:%s" % (h, mi)) if h else "")


def _cam_truong(t: str) -> list:
    cam = [False] * len(t)
    for m in re.finditer(r"\[[^\]]*\]|«[^»]*»", t):
        for i in range(m.start(), m.end()):
            cam[i] = True
    return cam


def doan_nhan_manh(s) -> list:
    """Chia chữ thành [(đoạn, in_dam)]: mỗi CỤM chữ hoa nhấn mạnh (các từ viết hoa ≥ 2 chữ cái cách nhau bởi khoảng trắng/gạch nối, có
    ≥ 1 từ tiếng Việt CÓ DẤU — hoặc thuộc `_TU_KHONG_DAU_NHAN_MANH` — đúng cấu trúc âm tiết) ⇒ in đậm; trong cụm, từ đúng cấu trúc âm
    tiết hạ chữ thường, viết tắt giữ nguyên; danh từ riêng viết hoa lại; chữ đầu câu viết hoa lại. Không đụng: chữ trong [ ] (nhãn hệ
    thống [CẦN NGUỒN TOÀN VĂN]…) và « » (trích nguyên văn). Ngày ISO ngoài vùng đó ⇒ dd/mm/yyyy. Số mũ viết dính ⇒ ký tự mũ."""
    t = chuan_hoa(s)
    cam = _cam_truong(t)
    t = chuan_ky_hieu(_RE_ISO.sub(lambda m: m.group(0) if cam[m.start()] else _iso_vn(m), t))
    cam = _cam_truong(t)
    ra, bd = [], 0
    for a, b, chu in _cum_nhan_manh(t, cam):
        if a > bd:
            ra.append((t[bd:a], False))
        ra.append((chu, True))
        bd = b
    if bd < len(t):
        ra.append((t[bd:], False))
    return [x for x in ra if x[0]]


# ───────────────────────────── cửa ra Markdown ─────────────────────────────
# Mọi tài liệu Markdown DO HỆ SINH (vault Obsidian, sản phẩm phái sinh .md) đi qua `chuan_hoa_md` ngay trước khi ghi — chữ do mã bộ sinh
# viết cứng («Mục CHƯA kiểm rút bài», «ĐIỂM NHẤN CHO THỰC HÀNH»…; đo 06/12/2026: > 1.000 chuỗi trong 17 tệp) cũng theo chuẩn mà không
# phải sửa từng chuỗi. Không đụng: frontmatter, khối mã ``` (mermaid, dataview, base), chú thích %% / <!-- -->, mã nội dòng `…`,
# liên kết [[…]] và (…), thẻ HTML, URL, nhãn [ ] và trích « ». Cụm đã nằm trong **…** chỉ hạ chữ (không bọc thêm); tiêu đề # không bọc.
_RE_BAO_VE_MD = re.compile(
    r"`[^`]*`"                 # mã nội dòng
    r"|\[\[[^\]]*\]\]"          # liên kết wiki [[…]]
    r"|\]\([^)]*\)"             # đích liên kết (…)
    r"|</?[A-Za-z][\w:-]*(?:\s[^<>]*)?/?>"   # thẻ HTML (phải mở bằng chữ cái: «<1,4 mmol/L … >50%» KHÔNG phải thẻ)
    r"|https?://\S+"           # URL trần
    r"|%%[^%]*%%"              # chú thích Obsidian nội dòng
    r"|(?<![\w&#])#[^\s#]+"     # thẻ #tag (tiêu đề «# …» có khoảng trắng nên không khớp)
    r"|\[[^\]]*\]"              # nhãn hệ thống [ ] và chữ liên kết
    r"|«[^»]*»"                # trích nguyên văn
    r"|[^\s|()\[\]]*_[^\s|()\[\]]*"   # tên tệp/mã có «_» (DAT-CANH-CHUNG-CU-MOI_2026-11-13.md)
)
_RE_ISO_MD = _RE_ISO
_DAU_CAU_MD = ".!?:—|>"                 # thêm «|» (đầu ô bảng) và «>» (sau thẻ <br>/<span>): chữ đầu viết hoa


def _vung_bao_ve(x: str) -> list:
    cam = [False] * len(x)
    for m in _RE_BAO_VE_MD.finditer(x):
        for i in range(m.start(), m.end()):
            cam[i] = True
    return cam


def _tu_so_sanh(x: str) -> list:
    """Bộ từ để kiểm bảo toàn chữ: không phân biệt hoa/thường, ngày ISO quy về dd/mm/yyyy, số mũ viết dính quy về ký tự mũ."""
    return sorted(re.findall(r"\w+", chuan_ky_hieu(_RE_ISO_MD.sub(_iso_vn, x)).lower()))


_RE_TIEU_DE_MD = re.compile(r"\s*(?:#{1,6}\s|>\s*\[![^\]]+\])")    # tiêu đề # và dòng tiêu đề callout: vốn đã đậm
_RE_PHAN_CACH_BANG = re.compile(r"\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")


_RE_CHU_LIEN_KET = re.compile(r"(?<!\[)\[([^\[\]]+)\](?=\()|(\[\[[^\]|]+\|)([^\]]+)(\]\])")


def _chu_lien_ket(m) -> str:
    """Chữ HIỂN THỊ của liên kết ([chữ](đích) · [[đích|chữ]]) hạ chữ hoa nhấn mạnh (không in đậm trong liên kết); đích giữ nguyên."""
    if m.group(1) is not None:
        return "[%s]" % van_ban_thuong(m.group(1))
    return m.group(2) + van_ban_thuong(m.group(3)) + m.group(4)


# Trích dẫn tài liệu tham khảo là dữ liệu thư mục NGUYÊN VĂN (tên bài viết hoa của nguồn tiếng Việt, «Đông y», «Quân y 175»…) — không
# hạ chữ. Nhận diện ở mức Ô BẢNG (dòng bảng) hoặc cả dòng: «và cs.», «et al.», «doi:10.…», «2024;120(6):1187».
_RE_TRICH_DAN = re.compile(r"\bvà cs\.|\bet al\.|\bdoi:\s*10\.\d|\b\d{4};\s*\d+(?:\([^)]*\))?:\s*[A-Za-z]?\d")


def _vung_trich_dan(dong: str) -> list:
    """[(đầu, cuối)] của ô bảng (hoặc cả dòng) là trích dẫn tài liệu tham khảo."""
    if not _RE_TRICH_DAN.search(dong):
        return []
    if not dong.lstrip().startswith("|"):
        return [(0, len(dong))]
    ong = [i for i, c in enumerate(dong) if c == "|" and (i == 0 or dong[i - 1] != "\\")]
    return [(x + 1, y) for x, y in zip(ong, ong[1:] + [len(dong)]) if _RE_TRICH_DAN.search(dong[x + 1:y])]


def chuan_hoa_dong_md(dong: str, tieu_de=None) -> str:
    """MỘT dòng Markdown theo chuẩn (xem khối chú thích trên). `tieu_de` = True (hoặc dòng là tiêu đề #/callout): chỉ hạ chữ, không
    bọc **. Ô/dòng trích dẫn tài liệu tham khảo giữ nguyên văn. Tự kiểm bảo toàn chữ; không bảo toàn ⇒ trả nguyên dòng."""
    goc = dong = unicodedata.normalize("NFC", dong)
    dong = chuan_ky_hieu(dong)                          # kể cả dòng trích dẫn tài liệu tham khảo: tên bài gốc in «¹⁸F-FDG», «10⁹/L»
    if not _vung_trich_dan(dong):
        dong = _RE_CHU_LIEN_KET.sub(_chu_lien_ket, dong)
    cam = _vung_bao_ve(dong)
    for a, b in _vung_trich_dan(dong):
        for i in range(a, b):
            cam[i] = True
    if tieu_de is None:
        tieu_de = bool(_RE_TIEU_DE_MD.match(dong))
    ra, bd = [], 0
    for a, b, chu in _cum_nhan_manh(dong, cam, _DAU_CAU_MD):
        trong_dam = dong[:a].count("**") % 2 == 1          # đang ở trong **…** ⇒ chỉ hạ chữ, không bọc thêm
        ra.append(dong[bd:a])
        ra.append(chu if (trong_dam or tieu_de) else "**%s**" % chu)
        bd = b
    ra.append(dong[bd:])
    x = "".join(ra)
    cam2 = _vung_bao_ve(x)                              # ngày ISO trong chữ hiển thị ⇒ dd/mm/yyyy (vùng bảo vệ giữ nguyên)
    for a, b in _vung_trich_dan(x):
        for i in range(a, b):
            cam2[i] = True
    x = _RE_ISO_MD.sub(lambda m: m.group(0) if cam2[m.start()] else _iso_vn(m), x)
    m = re.match(r"\s*>\s*\[![^\]]+\][+-]?\s+", x)          # tiêu đề callout mở bằng chữ hoa (kể cả sau biểu tượng «⚪ …»)
    if m:
        k = m.end()
        while k < len(x) and _bo_trang_tri_cuoi(x[:k + 1]) == x[:m.end()].rstrip():
            k += 1
        if k < len(x) and x[k].islower():
            x = x[:k] + x[k].upper() + x[k + 1:]
    if _tu_so_sanh(goc) != _tu_so_sanh(x):
        return goc
    return x


def chuan_hoa_md(van: str) -> str:
    """Cả tài liệu Markdown do hệ sinh theo chuẩn trình bày (cửa ra chung). Lặp lại không đổi gì (điểm bất động); không đụng
    frontmatter, khối rào ``` / ~~~, khối chú thích %% … %% và <!-- … -->."""
    if not isinstance(van, str) or not van:
        return van
    dong = van.split("\n")
    ra, i = [], 0
    if dong[0].strip() == "---":
        j = next((k for k in range(1, len(dong)) if dong[k].strip() == "---"), None)
        if j is not None:
            ra.extend(dong[:j + 1])
            i = j + 1
    rao, trong_pct, trong_html = "", False, False
    for k in range(i, len(dong)):
        x = dong[k]
        s = x.lstrip(" >")
        if rao:
            ra.append(x)
            if s.startswith(rao):
                rao = ""
            continue
        if trong_html:
            ra.append(x)
            trong_html = "-->" not in x
            continue
        if trong_pct:
            ra.append(x)
            trong_pct = x.count("%%") % 2 == 0
            continue
        if s.startswith("```") or s.startswith("~~~"):
            rao = s[:3]
            ra.append(x)
            continue
        if s.startswith("<!--"):
            ra.append(x)
            trong_html = "-->" not in x
            continue
        if s.startswith("%%"):
            ra.append(x)
            trong_pct = x.count("%%") % 2 == 1
            continue
        hang_tieu_de = k + 1 < len(dong) and bool(_RE_PHAN_CACH_BANG.match(dong[k + 1])) and "|" in x   # hàng tiêu đề bảng
        ra.append(chuan_hoa_dong_md(x, True if hang_tieu_de else None))
    return "\n".join(ra)


# ───────────────────────────── cửa ra Word ─────────────────────────────
_RE_BAO_VE_TRUONG = re.compile(r"\[[^\]]*\]|«[^»]*»")


def _doan_lien_ke(khoi):
    """Mọi đoạn văn của một khối python-docx (thân bài, ô bảng, đầu/chân trang), kể cả bảng lồng nhau."""
    for p in getattr(khoi, "paragraphs", None) or []:
        yield p
    for t in getattr(khoi, "tables", None) or []:
        for hang in t.rows:
            for o in hang.cells:
                yield from _doan_lien_ke(o)


def chuan_hoa_docx(doc) -> int:
    """CỬA RA Word (tài liệu python-docx, gọi ngay trước `doc.save`): mọi run chữ của thân bài, bảng, đầu/chân trang theo chuẩn —
    cụm CHỮ HOA nhấn mạnh ⇒ chữ thường; run chưa đậm thì tách run và in đậm đúng cụm; đoạn tiêu đề (kiểu Heading/Title) và run đã đậm
    chỉ hạ chữ. Run có nền màu (nhãn) tính như đầu câu. Luỹ đẳng. Trả số run đã đổi."""
    import copy
    from docx.text.run import Run
    khoi = [doc]
    for sec in getattr(doc, "sections", []):
        for ten in ("header", "footer", "first_page_header", "first_page_footer", "even_page_header", "even_page_footer"):
            k = getattr(sec, ten, None)
            if k is not None:
                khoi.append(k)
    doi = 0
    for k in khoi:
        for p in _doan_lien_ke(k):
            ten_kieu = (getattr(getattr(p, "style", None), "name", "") or "").lower()
            tieu_de = ten_kieu.startswith(("heading", "title"))
            for r in p.runs:                             # số mũ viết dính ⇒ ký tự mũ (Times New Roman của Word có đủ các ký tự này)
                t_mu = chuan_ky_hieu(r.text)
                if t_mu != r.text:
                    r.text = t_mu
                    doi += 1
            if _RE_TRICH_DAN.search(p.text or ""):
                continue                                 # đoạn trích dẫn tài liệu tham khảo: nguyên văn thư mục
            truoc = ""
            for r in list(p.runs):
                t = r.text
                if not t:
                    continue
                cam_t = _cam_truong(t)
                t_iso = _RE_ISO.sub(lambda m: m.group(0) if cam_t[m.start()] else _iso_vn(m), t)   # ngày ISO ⇒ dd/mm/yyyy
                if t_iso != t:
                    r.text = t = t_iso
                    doi += 1
                rpr = r._r.rPr
                nhan = rpr is not None and (rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}shd") is not None
                                            or rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}highlight") is not None)
                tien_to = "" if nhan else truoc
                day = tien_to + t
                cam = [i < len(tien_to) for i in range(len(day))]
                for m in _RE_BAO_VE_TRUONG.finditer(day):
                    for i in range(max(m.start(), len(tien_to)), m.end()):
                        cam[i] = True
                cum = [(a - len(tien_to), b - len(tien_to), c) for a, b, c in _cum_nhan_manh(day, cam)]
                if cum:
                    doan, bd = [], 0
                    for a, b, c in cum:
                        if a > bd:
                            doan.append((t[bd:a], False))
                        doan.append((c, True))
                        bd = b
                    if bd < len(t):
                        doan.append((t[bd:], False))
                    dam_goc = r.bold
                    if dam_goc or tieu_de:
                        r.text = "".join(x for x, _ in doan)
                    else:
                        dich = r
                        for i, (x, dam) in enumerate(doan):
                            if i:
                                moi_r = copy.deepcopy(r._r)
                                dich._r.addnext(moi_r)
                                dich = Run(moi_r, p)
                            dich.text = x
                            dich.bold = True if dam else dam_goc
                    doi += 1
                    t = "".join(x for x, _ in doan)
                truoc += t                                           # ngữ cảnh đầu câu cho run kế tiếp
    return doi


# ───────────────────────────── cửa ra HTML ─────────────────────────────
_THE_KHOI_HTML = re.compile(r"(?i)^</?(?:p|div|li|ul|ol|td|th|tr|table|h[1-6]|br|section|article|header|footer|blockquote|dt|dd|title|"
                            r"caption|summary|details|hr|figcaption|nav|main|aside)\b")
_THE_BO_QUA_HTML = {"script", "style", "code", "pre", "textarea"}
_THE_DAM_HTML = {"strong", "b", "h1", "h2", "h3", "h4", "h5", "h6", "th", "title"}
_RE_BAO_VE_HTML = re.compile(r"\[[^\]]*\]|«[^»]*»|&[#\w]+;|https?://\S+")


def chuan_hoa_html(html: str) -> str:
    """CỬA RA HTML (trang đọc do hệ sinh, gọi ngay trước khi ghi): mọi nút chữ ngoài script/style/code/pre và ngoài thuộc tính thẻ theo
    chuẩn — cụm CHỮ HOA nhấn mạnh ⇒ chữ thường bọc <strong> (trong strong/b/h*/th/title chỉ hạ chữ), ngày ISO ⇒ dd/mm/yyyy; đoạn
    trích dẫn tài liệu tham khảo giữ nguyên văn. Ngữ cảnh đầu câu nối qua các thẻ nội dòng tới thẻ khối gần nhất. Luỹ đẳng."""
    if not isinstance(html, str) or not html:
        return html
    ra, bo_qua, dam, ngu_canh = [], 0, 0, ""
    for x in re.split(r"(<!--.*?-->|<[^<>]+>)", html, flags=re.S):
        if not x:
            continue
        if x.startswith("<"):
            m = re.match(r"<(/?)([A-Za-z][\w:-]*)", x)
            if m:
                ten, dong, tu_dong = m.group(2).lower(), m.group(1) == "/", x.endswith("/>")
                buoc = 0 if tu_dong else (-1 if dong else 1)
                if ten in _THE_BO_QUA_HTML:
                    bo_qua = max(0, bo_qua + buoc)
                elif ten in _THE_DAM_HTML:
                    dam = max(0, dam + buoc)
                if _THE_KHOI_HTML.match(x):
                    ngu_canh = ""
            ra.append(x)
            continue
        if not bo_qua:
            x = chuan_ky_hieu(x)
        if bo_qua or not x.strip() or _RE_TRICH_DAN.search(x):
            ra.append(x)
            ngu_canh += x
            continue
        cam = [False] * len(x)
        for mm in _RE_BAO_VE_HTML.finditer(x):
            for i in range(mm.start(), mm.end()):
                cam[i] = True
        y = _RE_ISO.sub(lambda mm: mm.group(0) if cam[mm.start()] else _iso_vn(mm), x)
        if y != x:
            cam = [False] * len(y)
            for mm in _RE_BAO_VE_HTML.finditer(y):
                for i in range(mm.start(), mm.end()):
                    cam[i] = True
        day = ngu_canh + y
        cam_day = [True] * len(ngu_canh) + cam
        doan, bd = [], 0
        for a, b2, chu in _cum_nhan_manh(day, cam_day):
            a, b2 = a - len(ngu_canh), b2 - len(ngu_canh)
            doan.append(y[bd:a])
            doan.append(chu if dam else "<strong>%s</strong>" % chu)
            bd = b2
        doan.append(y[bd:])
        z = "".join(doan)
        if _tu_so_sanh(x) != _tu_so_sanh(re.sub(r"</?strong>", "", z)):
            z = x
        ra.append(z)
        ngu_canh += re.sub(r"</?strong>", "", z)
    return gan_phong_so_mu("".join(ra))


# ───────────────────────────── kết xuất ─────────────────────────────
def ngay_vn(s) -> str:
    """Ngày ISO «2026-12-06» (có thể kèm giờ) ⇒ «06/12/2026» — cách ghi ngày DUY NHẤT trên mọi sản phẩm; chuỗi khác giữ nguyên."""
    x = chuan_hoa(s)
    mz = _RE_ISO.fullmatch(x)
    if mz and mz.group(6):                         # có múi giờ ⇒ ngày theo giờ Việt Nam
        return _iso_vn(mz)[:10]
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})(?:[T ].*)?$", x)
    return "%s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else x


def hoa_dau(s: str) -> str:
    """Viết hoa chữ cái ĐẦU của câu mở bằng một từ THƯỜNG ≥ 2 chữ cái («aspirin …» ⇒ «Aspirin …»). KHÔNG đụng viết tắt kiểu
    «aHR», «eGFR», «mRNA» (có chữ hoa bên trong), ký hiệu một chữ cái («n=347», «p<0,05») hay chữ đứng trước số/«=»."""
    m = re.match(r"[^\W\d_]+", s)
    if not m:
        return s
    w, sau = m.group(0), s[m.end():m.end() + 1]
    if len(w) < 2 or not w.islower() or (sau and (sau.isdigit() or sau == "=")):
        return s
    return s[:1].upper() + s[1:]


def html_nhan_manh(s) -> str:
    return "".join(("<strong>%s</strong>" % html.escape(x, quote=False)) if dam else html.escape(x, quote=False)
                   for x, dam in doan_nhan_manh(s))


def md_nhan_manh(s, thoat=None) -> str:
    """Markdown; `thoat` = hàm thoát ký tự Markdown của bộ sinh gọi (mặc định không thoát). Khoảng trắng BIÊN của từng mảnh luôn được
    giữ dù `thoat` có cắt khoảng trắng hay không (lỗi 06/12/2026: hàm thoát `_o` cắt ⇒ «**Không**coi»)."""
    f = thoat or (lambda x: x)

    def g(x):
        trai = x[:len(x) - len(x.lstrip())]
        phai = x[len(x.rstrip()):] if x.strip() else ""
        return trai + f(x.strip()) + phai if x.strip() else x
    return "".join(("**%s**" % f(x.strip())) if dam else g(x) for x, dam in doan_nhan_manh(s))


def van_ban_thuong(s) -> str:
    """Chữ thuần đã hạ chữ hoa nhấn mạnh (không định dạng) — cho kênh không có in đậm (tiêu đề, kịch bản, tên tệp…)."""
    return "".join(x for x, _ in doan_nhan_manh(s))


def lich_su_day_du(conclusion, question="", eyebrow="") -> list:
    """Lịch sử cập nhật hợp nhất: các bản trong kết luận + ghi chú phiên bản ở tiêu đề + đoạn lịch sử ở eyebrow (mới nhất trước).
    Đoạn không có ngày đọc được (dd/mm/yyyy hoặc «ngày … tháng … năm …») xếp cuối với ngày rỗng — KHÔNG bỏ chữ nào."""
    ls = [dict(b) for b in cau_truc_ket_luan(conclusion)["lich_su"]]
    them = []
    gc = tach_tieu_de(question)[1]
    if gc:
        them.append(gc)
    them += tach_eyebrow(eyebrow)[1]
    for chu in them:
        m = re.search(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)|ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})", chu)
        ngay = ""
        if m:
            g = m.groups()
            d, mo, y = (g[0], g[1], g[2]) if g[0] else (g[3], g[4], g[5])
            ngay = "%02d/%02d/%04d" % (int(d), int(mo), int(y))
        ls.append({"ngay": ngay, "cau": [chu]})

    gop = {}
    for b in ls:                                   # cùng ngày ⇒ MỘT mục (câu của kết luận trước, ghi chú tiêu đề/dòng mô tả sau)
        if b["ngay"] and b["ngay"] in gop:
            gop[b["ngay"]]["cau"] = gop[b["ngay"]]["cau"] + b["cau"]
        else:
            gop[b["ngay"] or id(b)] = {"ngay": b["ngay"], "cau": list(b["cau"])}

    def khoa(b):
        if not b["ngay"]:
            return (1, 0, 0, 0)
        d, mo, y = (int(x) for x in b["ngay"].split("/"))
        return (0, -y, -mo, -d)
    return sorted(gop.values(), key=khoa)


def html_ket_luan(s, question="", eyebrow="") -> str:
    """Khối HTML chuẩn của «Kết luận thực hành» (đoạn mở · ý đánh số · giới hạn và lưu ý · lịch sử cập nhật thu gọn)."""
    k = cau_truc_ket_luan(s)
    ra = []
    for c in k["mo_dau"]:
        ra.append('<p class="kl-mo">%s</p>' % html_nhan_manh(c))
    if k["y"]:
        ra.append('<ol class="kl-y">' + "".join("<li>%s</li>" % " ".join(html_nhan_manh(hoa_dau(c)) for c in khoi) for khoi in k["y"])
                  + "</ol>")
    if k["luu_y"]:
        ra.append('<div class="kl-luuy"><div class="kl-h">%s</div><ul>%s</ul></div>'
                  % (TIEU_DE_LUU_Y, "".join("<li>%s</li>" % html_nhan_manh(c) for c in k["luu_y"])))
    ls = lich_su_day_du(s, question, eyebrow)
    if ls:
        hang = "".join('<tr><td class="kl-ngay">%s</td><td>%s</td></tr>' % (b["ngay"] or "—", "".join(
            '<div class="kl-cau">%s</div>' % html_nhan_manh(hoa_dau(c)) for c in b["cau"])) for b in ls)
        ra.append('<details class="kl-ls"><summary>%s (%d)</summary><table><thead><tr><th>Ngày</th><th>Nội dung</th></tr></thead>'
                  '<tbody>%s</tbody></table></details>' % (TIEU_DE_LICH_SU, len(ls), hang))
    return "".join(ra) or "—"


def md_ket_luan(s, question="", eyebrow="", thoat=None, cap_tieu_de: str = "###") -> list:
    """Các dòng Markdown chuẩn của «Kết luận thực hành» (không gồm tiêu đề mục chính). Lịch sử: mục con, mới nhất trước."""
    k = cau_truc_ket_luan(s)
    L = []
    for c in k["mo_dau"]:
        L += [md_nhan_manh(c, thoat), ""]
    for i, khoi in enumerate(k["y"], 1):
        L.append("%d. %s" % (i, " ".join(md_nhan_manh(hoa_dau(c), thoat) for c in khoi)))
    if k["y"]:
        L.append("")
    if k["luu_y"]:
        L += ["**%s**" % TIEU_DE_LUU_Y, ""] + ["- " + md_nhan_manh(c, thoat) for c in k["luu_y"]] + [""]
    ls = lich_su_day_du(s, question, eyebrow)
    if ls:
        L += ["%s %s" % (cap_tieu_de, TIEU_DE_LICH_SU), ""]
        for b in ls:
            L.append("**%s**" % (b["ngay"] or "Không ghi ngày"))
            L += ["- " + md_nhan_manh(hoa_dau(c), thoat) for c in b["cau"]]
            L.append("")
    return L


# ───────────────────────────── trường văn bản của MỤC chứng cứ ─────────────────────────────
# Bác sĩ 06/12/2026 (ảnh thẻ «14. Đặc thù thai kỳ/hậu sản»): «Phần hành động việc trình bày cũng không được,không đúng chuẩn,hãy kiểm
# tra toàn bộ vấn đề trình bày của cả hệ thống». Đo 06/12/2026 trên 118 dashboard hiện hành (3.616 mục): mọi trường văn bản của mục
# dồn GHI CHÚ VẬN HÀNH vào cuối nội dung — «ĐẶT CẠNH (…)» 82, «đã kiểm phiên bản …» 344, «Đọc toàn văn …» 339, «Lượt vượt-qua …» 28,
# «CẦN BÁC SĨ XEM» 18, «Ghi chú:» 18, «Thẩm định máy …» 72, «NGUỒN MỚI HƠN CHƯA ĐỌC» … Chuẩn: phần NỘI DUNG (khuyến cáo, hiệu quả,
# cơ sở phân hạng…) đứng riêng, mỗi câu một dòng; ghi chú vận hành gom về MỘT khối «Đối chiếu và lịch sử thẩm định» theo loại, có
# ngày, mới nhất trước; việc cần bác sĩ quyết gom về khối «Việc chờ bác sĩ». Tên và thứ tự trường cố định trên MỌI kênh.
TIEU_DE_DOI_CHIEU = "Đối chiếu và lịch sử thẩm định"
TIEU_DE_CHO_BAC_SI = "Việc chờ bác sĩ"
THE_MUC = (("action", "Khuyến cáo / hành động"), ("effectText", "Hiệu quả và tác hại"), ("gradeSource", "Cơ sở phân hạng"),
           ("gradeBy", "Tổ chức phân hạng"), ("monitoring", "Theo dõi"), ("vn", "Bối cảnh Việt Nam"), ("safety", "An toàn / chuyển tuyến"),
           ("flag", "Lưu ý"))
# (loại, nhãn mục con, mẫu nhận diện ở ĐẦU đoạn — không phân biệt hoa/thường). Thứ tự = thứ tự hiển thị trong khối đối chiếu.
LOAI_GHI_CHU = (
    ("cho_bac_si", TIEU_DE_CHO_BAC_SI, r"cần bác sĩ (?!kiểm chứng)"),
    ("nguon_moi", "Nguồn mới hơn chưa đọc", r"nguồn mới hơn"),
    ("dat_canh", "Đặt cạnh (chưa phán chiều)", r"đặt cạnh"),
    ("kiem_phien_ban", "Kiểm phiên bản", r"đã kiểm phiên bản"),
    ("vuot_qua", "Kiểm vượt-qua", r"lượt vượt-qua"),
    ("muc_doc", "Mức đọc nguồn", r"(?:đã đọc toàn văn|chỉ đọc tóm tắt|đã đối chiếu toàn văn|đọc toàn văn)"),
    ("tham_dinh", "Thẩm định máy", r"thẩm định máy"),
    ("ghi_chu", "Ghi chú", r"ghi chú\s*:"),
    ("lich_su", TIEU_DE_LICH_SU, None),
)
_NHAN_LOAI = {k: n for k, n, _ in LOAI_GHI_CHU}


def ten_truong(khoa: str, item=None) -> str:
    """Tên hiển thị của một trường mục. Riêng `effectText`: nhãn theo LOẠI nội dung (quyết định hiệu đính 18/08/2026 theo phản hồi
    bác sĩ — mục có `effect{}` định lượng mang «Hiệu số (theo nguồn)», mục chỉ có văn xuôi mang «Tóm tắt nghiên cứu (theo nguồn)»)."""
    if khoa == "effectText":
        return "Hiệu số (theo nguồn)" if isinstance(item, dict) and item.get("effect") else "Tóm tắt nghiên cứu (theo nguồn)"
    return dict(THE_MUC).get(khoa, khoa)
_RE_MO_GHI_CHU = [(k, re.compile("^" + m, re.IGNORECASE)) for k, _, m in LOAI_GHI_CHU if m]
# Đoạn mở bằng các nhãn NỘI DUNG này luôn thuộc phần nội dung (cắt mạch «nối tiếp» của ghi chú đứng trước).
_RE_VE_NOI_DUNG = re.compile(r"^(?:tuyệt đối \(|tóm tắt pubmed:|toàn văn(?: pmc)?\s*[:(]|đề xuất|áp dụng|phần áp dụng|chống chỉ định"
                             r"|cảnh báo|tương tác|thận trọng|liều\s*:)", re.IGNORECASE)
_RE_NGAY_BAT_KY = re.compile(r"(?<!\d)(?:(\d{1,2})/(\d{1,2})/(\d{4})|ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})"
                             r"|(20\d\d)(0[1-9]|1[0-2])([0-3]\d))(?!\d)")


def _la_mo_ghi_chu(x: str):
    for k, r in _RE_MO_GHI_CHU:
        if r.match(x):
            return k
    return None


def _do_sau_ngoac(s: str) -> int:
    """Số ngoặc «(» / «[» còn MỞ ở cuối `s` (ngoặc đóng thừa không làm âm) — chỉ dùng để KHÔNG cắt đoạn bên trong ngoặc."""
    d = 0
    for ch in s:
        if ch in "([":
            d += 1
        elif ch in ")]" and d > 0:
            d -= 1
    return d


def _tach_doan(cau: str) -> list:
    """Cắt MỘT câu thành đoạn: luôn cắt tại « · »; cắt tại «; » / « — » / « | » / «. » (câu sau mở bằng chữ thường như «… ). đã kiểm
    phiên bản …» không được `tach_cau` cắt) chỉ khi phần sau mở một ghi chú (trừ «đặt cạnh» sau
    « — »: «… — ĐẶT CẠNH, không phán bên nào đúng» là lời bình của CẢ câu, không phải đoạn mới). Dấu phân cách bị bỏ, chữ giữ nguyên.

    KHÔNG BAO GIỜ cắt bên trong ngoặc «( )» / «[ ]» (v1.2, 06/12/2026): «ACG 2026 (GRADE; đọc toàn văn 30/10/2026): nghi hội chứng…»
    từng bị cắt tại «; » ⇒ nội dung còn «ACG 2026 (GRADE», toàn bộ hiệu số chạy sang ghi chú «Mức đọc nguồn» trên MỌI kênh."""
    ra = []
    phan, bd0 = [], 0
    for m in re.finditer(r"\s+·\s+", cau):
        if not _do_sau_ngoac(cau[:m.start()]):
            phan.append(cau[bd0:m.start()])
            bd0 = m.end()
    phan.append(cau[bd0:])
    for x in phan:
        bd = 0
        for m in re.finditer(r";\s+|\s+[—|]\s+|(?<=[.!?])\s+", x):
            if _do_sau_ngoac(x[:m.start()]):
                continue
            sau = x[m.end():]
            k = _la_mo_ghi_chu(sau)
            if k and not (k == "dat_canh" and "—" in m.group(0)):
                ra.append(x[bd:m.start()])
                bd = m.end()
        ra.append(x[bd:])
    return [y.strip() for y in ra if y.strip()]


def noi_doan(chinh, bien=None) -> str:
    """Ghép các đoạn NỘI DUNG (`phan_doan(...)["chinh"]`) thành MỘT dòng cho kênh không có gạch đầu dòng (khối EndNote, câu liền
    trong bản đọc): đoạn trước đã kết bằng dấu câu «. ! ? : ;» ⇒ nối bằng dấu cách; ngược lại nối bằng « · » — đúng dấu phân cách
    `_tach_doan` đã bỏ (v1.2, 06/12/2026: nối bằng dấu cách từng dính hai mệnh đề «Cập nhật thông tin Không nới lỏng…»).
    `bien` (vd `van_ban_thuong`, `html_nhan_manh`) áp lên TỪNG đoạn SAU khi đã chọn dấu nối theo chữ gốc (thẻ HTML không đánh lừa
    phép xét dấu câu cuối đoạn)."""
    doan = [d for d in (str(x).strip() for x in (chinh or [])) if d]
    ra = []
    for i, d in enumerate(doan):
        if i:
            ra.append(" " if doan[i - 1][-1] in ".!?:;" else " · ")
        ra.append(bien(d) if bien else d)
    return "".join(ra)


def _ngay_doan(x: str) -> str:
    m = _RE_NGAY_BAT_KY.search(x[:160])
    if not m:
        return ""
    y, mo, d = _ngay_tu_nhom(m.groups()) or (0, 0, 0)
    return "%02d/%02d/%04d" % (d, mo, y) if y else ""


def _chu_so(s: str) -> list:
    return re.findall(r"\w+", s)


def phan_doan(s) -> dict:
    """Phân đoạn MỘT trường văn bản của mục: {chinh: [đoạn nội dung theo thứ tự gốc], ghi_chu: [{loai, nhan, ngay, noi_dung}…] (theo
    thứ tự xuất hiện), kiem_chung: bool, bao_toan: bool}. Ghi chú bắt đầu khi đoạn MỞ bằng một nhãn ở `LOAI_GHI_CHU`, khi đoạn chứa
    «ĐẶT CẠNH» viết hoa, hoặc khi đoạn là câu mở một bản cập nhật (`RE_CAP_NHAT`); các đoạn kế tiếp không nhãn NỐI vào ghi chú đó (ghi
    chú luôn được nối vào CUỐI trường) cho tới nhãn khác hay nhãn nội dung (`_RE_VE_NOI_DUNG`). Bảo toàn: mọi chữ/số của bản gốc có
    mặt đúng thứ tự (chỉ bỏ dấu phân cách); không bảo toàn ⇒ trả toàn bộ là nội dung, `bao_toan=False`."""
    goc = tach_cau(s)
    kiem_chung = any(RE_KIEM_CHUNG.match(c) for c in goc)
    doan = [d for c in goc if not RE_KIEM_CHUNG.match(c) for d in _tach_doan(c)]
    chinh, ghi_chu, hien = [], [], None
    for d in doan:
        k = _la_mo_ghi_chu(d)
        if not k and "ĐẶT CẠNH" in d:
            k = "dat_canh"
        if not k and _ngay_cap_nhat(d):
            k = "lich_su"
        if k:
            hien = {"loai": k, "nhan": _NHAN_LOAI[k], "ngay": _ngay_doan(d), "noi_dung": [d]}
            ghi_chu.append(hien)
        elif hien is not None and not _RE_VE_NOI_DUNG.match(d):
            hien["noi_dung"].append(d)
        else:
            hien = None
            chinh.append(d)
    ra = {"chinh": chinh, "ghi_chu": ghi_chu, "kiem_chung": kiem_chung, "bao_toan": True}
    sau = chinh + [x for g in ghi_chu for x in g["noi_dung"]]
    goc_chu = _chu_so(" ".join(c for c in goc if not RE_KIEM_CHUNG.match(c)))
    if sorted(sau) != sorted(doan) or goc_chu != _chu_so(" ".join(doan)):
        return {"chinh": doan, "ghi_chu": [], "kiem_chung": kiem_chung, "bao_toan": False}
    return ra


def _khoa_ngay(ngay: str):
    if not ngay:
        return (1, 0, 0, 0)
    d, mo, y = (int(x) for x in ngay.split("/"))
    return (0, -y, -mo, -d)


def the_muc(item: dict) -> dict:
    """Thẻ mục chuẩn: {truong: [(khoá, tên trường, [đoạn nội dung])] theo `THE_MUC` (bỏ trường rỗng), cho_bac_si: [ghi chú],
    doi_chieu: [ghi chú + `truong` (tên trường gốc)] xếp theo loại (`LOAI_GHI_CHU`) rồi ngày MỚI NHẤT trước, bao_toan: bool}."""
    truong, cho, dc, bt = [], [], [], True
    for khoa, _ in THE_MUC:
        ten = ten_truong(khoa, item)
        v = item.get(khoa) if isinstance(item, dict) else None
        if not isinstance(v, str) or not v.strip():
            continue
        pd = phan_doan(v)
        bt = bt and pd["bao_toan"]
        if pd["chinh"]:
            truong.append((khoa, ten, pd["chinh"]))
        for g in pd["ghi_chu"]:
            g = dict(g, truong=ten)
            (cho if g["loai"] == "cho_bac_si" else dc).append(g)
    thu_tu = {k: i for i, (k, _, _) in enumerate(LOAI_GHI_CHU)}
    dc.sort(key=lambda g: (thu_tu[g["loai"]],) + _khoa_ngay(g["ngay"]))
    return {"truong": truong, "cho_bac_si": cho, "doi_chieu": dc, "bao_toan": bt}


def html_doan(chinh: list) -> str:
    """Nội dung một trường: 1 đoạn ⇒ <p>; nhiều đoạn ⇒ danh sách, mỗi câu một dòng."""
    if not chinh:
        return ""
    if len(chinh) == 1:
        return '<p class="tm-p">%s</p>' % html_nhan_manh(hoa_dau(chinh[0]))
    return '<ul class="tm-y">%s</ul>' % "".join("<li>%s</li>" % html_nhan_manh(hoa_dau(c)) for c in chinh)


def html_ghi_chu_muc(the: dict) -> str:
    """Khối «Việc chờ bác sĩ» (nổi) + khối «Đối chiếu và lịch sử thẩm định» (thu gọn; mục con theo loại, mỗi ghi chú một dòng
    «ngày · trường gốc» rồi nội dung — dạng danh sách để đọc được cả trong khung hẹp)."""
    ra = []
    if the["cho_bac_si"]:
        ra.append('<div class="tm-cho"><div class="kl-h">⚑ %s</div><ul>%s</ul></div>' % (TIEU_DE_CHO_BAC_SI, "".join(
            "<li>%s</li>" % noi_doan(g["noi_dung"], lambda c: html_nhan_manh(hoa_dau(c))) for g in the["cho_bac_si"])))
    if the["doi_chieu"]:
        nhom, loai = [], None
        for g in the["doi_chieu"]:
            if g["loai"] != loai:
                nhom.append([g["nhan"], []])
                loai = g["loai"]
            meta = ("%s · %s" % (g["ngay"], g["truong"])) if g["ngay"] else g["truong"]
            nhom[-1][1].append('<div class="tm-gc"><div class="tm-gm">%s</div><div>%s</div></div>' % (
                html.escape(meta, quote=False), noi_doan(g["noi_dung"], lambda c: html_nhan_manh(hoa_dau(c)))))
        ra.append('<details class="kl-ls tm-dc"><summary>%s (%d)</summary>%s</details>' % (TIEU_DE_DOI_CHIEU, len(the["doi_chieu"]), "".join(
            '<div class="tm-nhom"><div class="tm-nh">%s</div>%s</div>' % (n, "".join(x)) for n, x in nhom)))
    return "".join(ra)


def md_doan(chinh: list, thoat=None) -> list:
    if not chinh:
        return []
    if len(chinh) == 1:
        return [md_nhan_manh(hoa_dau(chinh[0]), thoat)]
    return ["- " + md_nhan_manh(hoa_dau(c), thoat) for c in chinh]


def md_ghi_chu_muc(the: dict, thoat=None, cap_tieu_de: str = "####") -> list:
    """Markdown của «Việc chờ bác sĩ» + «Đối chiếu và lịch sử thẩm định» (mục con theo loại, ngày in đậm, mới nhất trước)."""
    L = []
    if the["cho_bac_si"]:
        L += ["%s ⚑ %s" % (cap_tieu_de, TIEU_DE_CHO_BAC_SI), ""]
        L += ["- " + noi_doan(g["noi_dung"], lambda c: md_nhan_manh(hoa_dau(c), thoat)) for g in the["cho_bac_si"]] + [""]
    if the["doi_chieu"]:
        L += ["%s %s" % (cap_tieu_de, TIEU_DE_DOI_CHIEU), ""]
        loai = None
        for g in the["doi_chieu"]:
            if g["loai"] != loai:
                if loai is not None:
                    L.append("")
                L.append("**%s**" % g["nhan"])
                loai = g["loai"]
            dau = ("%s · %s — " % (g["ngay"], g["truong"])) if g["ngay"] else ("%s — " % g["truong"])
            L.append("- " + dau + noi_doan(g["noi_dung"], lambda c: md_nhan_manh(hoa_dau(c), thoat)))
        L.append("")
    return L


if __name__ == "__main__":       # tự thử nhanh: python3 trinh_bay_chuan.py "<kết luận>"
    import json
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    print(json.dumps(cau_truc_ket_luan(" ".join(sys.argv[1:])), ensure_ascii=False, indent=1))


# ───────────────────────────── Ô HÌNH ẢNH của mục (bác sĩ 25/12/2026) ─────────────────────────────
# «Chứng cứ hình ảnh phải luôn có hình ảnh kết hợp đi kèm»: mục mang `images:[{file,kind,caption,credit}]` (tệp ở EBM-Dashboards/hinh-anh/, sổ
# so-hinh-anh.json) và `imaging:{sign,disease,reliability,differential,impact,standard,context:{symptoms,history,labs,risks,ddx}}`. Bản JavaScript cùng
# tên trong _khoi-trinh-bay-chuan.js; mọi kênh (bảng, bản đọc, Word, Obsidian) đọc qua hàm này để cùng nhãn và cùng thứ tự.
TIEU_DE_DAU_HIEU = "Dấu hiệu hình ảnh"
TIEU_DE_BOI_CANH = "Đặt trong bối cảnh người bệnh"
TIEU_DE_ANH = "Hình minh hoạ"
DAU_HIEU = (("sign", "Đặc điểm hình ảnh"), ("disease", "Bệnh liên quan"), ("reliability", "Độ tin cậy của dấu hiệu"),
            ("differential", "Giúp phân biệt"), ("impact", "Ảnh hưởng đến điều trị"), ("standard", "Tiêu chuẩn và phân loại chuẩn hoá"))
BOI_CANH = (("symptoms", "Triệu chứng"), ("history", "Tiền sử"), ("labs", "Xét nghiệm"), ("risks", "Yếu tố nguy cơ"),
            ("ddx", "Chẩn đoán phân biệt"))
CSS_HINH_ANH = (".ha-luoi{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin:0 0 10px}"
                ".ha-f{margin:0;border:1px solid #d1d5db;border-radius:8px;overflow:hidden;break-inside:avoid}"
                ".ha-f img{display:block;width:100%;height:auto;background:#000}.ha-f figcaption{padding:8px 10px;font-size:.92em;line-height:1.5}"
                ".ha-f .ha-n{display:block;margin-top:4px;font-size:.85em;opacity:.75;overflow-wrap:anywhere}"
                ".ha-h{font-weight:700;margin:10px 0 4px}dl.ha-b{margin:0;display:grid;grid-template-columns:minmax(110px,24%) 1fr;gap:4px 12px}"
                "dl.ha-b dt{font-weight:600;opacity:.8}dl.ha-b dd{margin:0}.ha-muc{margin:0 0 22px}.ha-muc>h3{margin:0 0 8px}")
RE_TEP_ANH = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\.(?:jpg|jpeg|png|webp)")


def hinh_anh_muc(item) -> dict:
    """Ô hình ảnh của một mục: `dau_hieu` và `boi_canh` = [(nhãn, chữ)], `anh` = các ảnh có tên tệp hợp lệ."""
    item = item if isinstance(item, dict) else {}
    im = item.get("imaging") if isinstance(item.get("imaging"), dict) else {}
    bc = im.get("context") if isinstance(im.get("context"), dict) else {}

    def lay(ds, o):
        return [(n, o[k].strip()) for k, n in ds if isinstance(o.get(k), str) and o[k].strip()]

    anh = [a for a in (item.get("images") if isinstance(item.get("images"), list) else [])
           if isinstance(a, dict) and RE_TEP_ANH.fullmatch(str(a.get("file") or ""))]
    return {"dau_hieu": lay(DAU_HIEU, im), "boi_canh": lay(BOI_CANH, bc), "anh": anh}


def html_hinh_anh(item, duong=None) -> str:
    """HTML ô hình ảnh. `duong(tên tệp)` trả địa chỉ ảnh (đường dẫn hoặc data URI); trả rỗng ⇒ nói rõ ảnh không mở được."""
    import html as _h
    h = hinh_anh_muc(item)
    duong = duong or (lambda f: "hinh-anh/" + f)

    def bang(ten, ds):
        return ('<div class="ha-h">%s</div><dl class="ha-b">%s</dl>' % (
            ten, "".join("<dt>%s</dt><dd>%s</dd>" % (n, html_nhan_manh(c)) for n, c in ds))) if ds else ""

    ra = []
    if h["anh"]:
        o = []
        for a in h["anh"]:
            u, loai = duong(a["file"]), _h.escape(str(a.get("kind") or "Hình"))
            hinh = '<img src="%s" alt="%s">' % (_h.escape(u, quote=True), loai) if u else "<p>Không mở được tệp ảnh %s.</p>" % _h.escape(a["file"])
            o.append('<figure class="ha-f">%s<figcaption><b>%s.</b> %s<span class="ha-n">%s</span></figcaption></figure>' % (
                hinh, loai, html_nhan_manh(str(a.get("caption") or "")), _h.escape(str(a.get("credit") or ""))))
        ra.append('<div class="ha-luoi">%s</div>' % "".join(o))
    ra += [bang(TIEU_DE_DAU_HIEU, h["dau_hieu"]), bang(TIEU_DE_BOI_CANH, h["boi_canh"])]
    return "".join(ra)
