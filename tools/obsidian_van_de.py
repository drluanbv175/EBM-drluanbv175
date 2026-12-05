#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HỒ SƠ VẤN ĐỀ LÂM SÀNG trên vault Obsidian — đọc MỘT vấn đề theo sáu khâu của thực hành dựa trên chứng cứ (05/12/2026).

Bác sĩ phản hồi 05/12/2026, nguyên văn: «Mở Obsidian với với vấn đề nôi dung trong đó chưa thể hiện được vấn đề gì,rất là rối ,không
thể hiểu được và không thể hiện được vấn đề tư duy hệ thống ở đây».

Lớp này KHÔNG thêm dữ liệu mới: nó sắp lại đúng các trường của dashboard đã qua cổng thành một câu chuyện đọc được cho TỪNG vấn đề:
  ① Nghiên cứu  — ai được nghiên cứu, thiết kế gì, nguồn nào (PMID/DOI)
  ② Độ tin cậy  — chứng cứ chắc đến đâu (GRADE, ai chấm; căn cứ chuẩn mực khi nguồn không phân hạng)
  ③ Khuyến cáo  — quyết định: áp dụng ngay · cân nhắc chọn lọc · chưa đủ để đổi thực hành
  ④ Phòng khám  — làm gì hôm nay với người bệnh, điều kiện tại đơn vị
  ⑤ Người bệnh  — được gì (con số kết cục), mất gì (an toàn), theo dõi gì
  ⑥ Còn mở      — câu hỏi chưa được trả lời → hướng nghiên cứu (lấy từ lớp khoảng trống)
và chỉ ra CHỖ CHUỖI BỊ ĐỨT ở từng khâu theo luật đo được (docstring `cho_dut`). Mỗi vấn đề có MỘT trang ở «00 Vấn đề lâm sàng»;
trang đầu vault liệt kê vấn đề theo chuyên khoa của CÂY NHÓM ENDNOTE (không theo dòng «eyebrow» của dashboard — đo 05/12/2026:
eyebrow xếp phần lớn chủ đề vào «Cập nhật chứng cứ»).

HÀM THUẦN, TẤT ĐỊNH. KHÔNG phán quyết: không đổi `decision`/`gradeLevel`; chữ của dashboard chép NGUYÊN VĂN (không rút gọn mệnh
đề — rút gọn có thể làm rơi điều kiện áp dụng). Trường dashboard để trống ⇒ ghi «dashboard chưa ghi», không đoán. Không PII.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

THU_MUC = "00 Vấn đề lâm sàng"
PHIEN_BAN = 1                  # đổi khuôn trang hồ sơ ⇒ tăng số này (manifest `van_de.phien_ban`) — KHÔNG đụng PHIEN_BAN_KHUON chung
CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"
CHUA_XEP = "Chưa xếp chuyên khoa"
BAN_TIN = "Bản tin cập nhật & công cụ"
CK_BO_QUA = ("Nghiên cứu khoa học",)   # bộ nhóm EndNote không phải chuyên khoa lâm sàng
TY_LE_CK_PHU = 25              # chuyên khoa phụ: điểm ≥ chừng này % điểm chuyên khoa chính (và ≥ NGUONG_CK_PHU)
NGUONG_CK_PHU = 3
DIEM_GAN = 100                 # nhóm được NGƯỜI gắn với dashboard (phiếu tháng) nặng hơn mọi số nguồn chung
TRAN_TIEU_DE = 80
TRAN_KHUYEN_CAO_MO = 12        # ≤ chừng này mục «Áp dụng ngay» ⇒ thẻ mở sẵn; nhiều hơn ⇒ gập (trang dài vẫn quét được)
TRAN_CAU_HOI_MO = 15
RE_BAN_TIN = re.compile(r"(?i)uptodate|bản tin|cập nhật[^·]*tuần|\btuần\b|công cụ|congcu|capnhattuan")
_TACH = re.compile(r"\s+[—–]\s+|:\s+|\s+·\s+|\s+-\s+|;\s+")

GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp", "na": "Không phân hạng GRADE", "": "Không phân hạng GRADE"}
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc chọn lọc", "notyet": "Chưa đủ để đổi thực hành", "": "Chưa ghi quyết định"}
THU_TU_DEC = ("apply", "consider", "notyet", "")
CALLOUT = {"apply": "success", "consider": "info", "notyet": "note", "": "note"}
# Đúng 5 mã `NORMATIVE_BASES` của cổng `verify_dashboard.py` (mã lạ ⇒ hiện nguyên mã, cổng đã chặn ở nguồn).
CHUAN_MUC = {"contraindication": "chống chỉ định", "drug-label": "nhãn thuốc của cơ quan quản lý",
             "official-classification": "phân loại/tiêu chuẩn chính thức", "guideline-strong-rec": "khuyến cáo mạnh của hướng dẫn",
             "guideline-explicit-criteria": "bộ tiêu chí tường minh của hướng dẫn (vd Beers, STOPP/START)"}
STRENGTH = {"strong": "Mạnh", "weak": "Yếu/có điều kiện", "conditional": "Có điều kiện"}
ETD = (("problem", "Vấn đề"), ("desirable", "Lợi ích mong muốn"), ("undesirable", "Tác hại"), ("certainty", "Độ chắc chắn"),
       ("values", "Giá trị – ưu tiên của người bệnh"), ("balance", "Cân bằng lợi – hại"), ("resources", "Nguồn lực"),
       ("equity", "Công bằng"), ("acceptability", "Chấp nhận"), ("feasibility", "Khả thi"), ("recommendation", "Khuyến cáo"),
       ("strength", "Độ mạnh"))
KHAU = (("1", "①", "Nghiên cứu", "ai được nghiên cứu, thiết kế gì, nguồn nào (PMID/DOI)"),
        ("2", "②", "Độ tin cậy", "chứng cứ chắc đến đâu — GRADE và ai chấm; nguồn không phân hạng thì dựa căn cứ chuẩn mực nào"),
        ("3", "③", "Khuyến cáo", "chứng cứ thành quyết định: áp dụng ngay · cân nhắc chọn lọc · chưa đủ để đổi thực hành"),
        ("4", "④", "Phòng khám", "làm gì hôm nay với người bệnh, cần điều kiện gì tại đơn vị"),
        ("5", "⑤", "Người bệnh", "được gì (con số kết cục), mất gì (an toàn), theo dõi gì"),
        ("6", "⑥", "Còn mở", "câu hỏi chưa được trả lời — chỗ cần nghiên cứu tiếp, rồi quay lại ①"))
MM_KIEU = ("classDef lanh fill:#e8f5e9,stroke:#2e7d32,color:#111",
           "classDef dut fill:#ffe0b2,stroke:#e65100,stroke-width:3px,color:#111",
           "classDef cho fill:#fff9c4,stroke:#f9a825,stroke-dasharray:4 3,color:#111",
           "classDef rut fill:#ffcdd2,stroke:#b71c1c,stroke-width:4px,color:#111",
           "classDef mo fill:#ede7f6,stroke:#4527a0,color:#111")
MM_CHI_THI = '%%{init: {"flowchart": {"wrappingWidth": 170, "nodeSpacing": 16, "rankSpacing": 26, "padding": 6}}}%%'
LOAI_KT = {"rut": "Nguồn đã rút / có quan ngại", "chua_du": "Chưa đủ để đổi thực hành", "ap_dung_yeu": "Áp dụng trên chứng cứ Thấp/Rất thấp",
           "bat_dinh": "Còn bất định"}


@dataclass(frozen=True)
class Muc:
    """MỘT điểm chứng cứ của dashboard (đúng các trường, chép nguyên văn)."""
    idx: int                       # số thứ tự trong dashboard = số ở «Bằng chứng chi tiết» của ghi chú chủ đề
    tieu_de: str
    nguon: str = ""                # source
    to_chuc: str = ""              # org
    nam: str = ""                  # dateVersion
    thiet_ke: str = ""             # design
    quan_the: str = ""             # population
    ho_so: str = ""                # tên hồ sơ nguồn ở «04 Bằng chứng» ("" nếu không có PMID/DOI)
    co_dinh_danh: bool = False     # có PMID/DOI
    rut: str = ""                  # mã rút bài của lượt dựng (da-rut · quan-ngai · da-kiem-con-han · chua-kiem-rut-bai)
    grade: str = ""
    grade_by: str = ""
    chuan_muc: str = ""            # normativeBasis
    dec: str = ""
    hanh_dong: str = ""            # action
    boi_canh: str = ""             # vn
    loi_ich: str = ""              # effectText (hoặc hiệu số đã định dạng khi effectText trống)
    an_toan: str = ""              # safety
    theo_doi: str = ""             # monitoring
    canh_bao: str = ""             # flag
    loai_kt: tuple = ()            # phân loại khoảng trống của lớp khoảng trống (mã LOAI_KT)


@dataclass(frozen=True)
class VanDe:
    slug: str                      # ghi chú chủ đề HIỆN HÀNH ở «03 Chủ đề»
    cau_hoi: str
    pico: tuple = ()               # (("P", văn bản), …) — meta.pico nguyên văn
    cap_nhat: str = ""
    ket_luan: str = ""
    nen_lam: tuple = ()
    khong_nen: tuple = ()
    co_do: tuple = ()
    etd: tuple = ()                # ((khoá, văn bản), …) theo thứ tự ETD, chỉ trường có chữ
    muc: tuple = ()
    chuyen_khoa: str = CHUA_XEP
    ck_phu: tuple = ()
    so_ban: int = 1
    ban_cu: tuple = ()             # slug các bản nối tiếp CŨ hơn
    kts: tuple = ()                # ((hạng, (mã loại…), số mục, tiêu đề mục), …) khoảng trống chạm chủ đề này
    de_tai: tuple = ()             # tên ghi chú đề tài nghiên cứu trích nguồn của chủ đề
    the_so_cai: int | None = None  # số thẻ sổ cái của bản này (None = không đo được)
    co_kt: bool = True             # lớp khoảng trống có nạp được không (False ⇒ ⑥ «chưa đo được»)


# ───────────────────────────── tiện ích chữ ─────────────────────────────
def _o(s) -> str:
    """Chữ dashboard trên MỘT dòng Markdown: NFC, gộp khoảng trắng, chống `[[ ]]` làm vỡ liên kết. Không rút gọn."""
    t = unicodedata.normalize("NFC", str(s if s is not None else ""))
    t = re.sub(r"\s+", " ", t).strip()
    return t.replace("[[", "[\\[").replace("]]", "]\\]")


def _mm(s, toi_da: int = 60) -> str:
    """Nhãn nút Mermaid an toàn (bỏ ký tự cú pháp), rút gọn."""
    t = unicodedata.normalize("NFC", str(s if s is not None else ""))
    t = re.sub(r"[\x00-\x1f\x7f]", " ", t)
    for x, y in (('"', "'"), ("`", "'"), ("\\", "/"), ("|", "/"), ("<", "‹"), (">", "›"), ("[", "("), ("]", ")"),
                 ("{", "("), ("}", ")"), (";", ","), ("#", "")):
        t = t.replace(x, y)
    t = re.sub(r"%+", "%", t)
    t = re.sub(r"\s+", " ", t).strip()
    return (t[:toi_da - 1].rstrip() + "…") if len(t) > toi_da else (t or "—")


def _cat(t: str, toi_da: int) -> str:
    if len(t) <= toi_da:
        return t
    return t[:toi_da].rsplit(" ", 1)[0].rstrip(" ,;:–—-") + "…"


def _tach_ngoai_ngoac(q: str) -> list:
    """Tách câu hỏi ở dấu phân đoạn (`_TACH`) NẰM NGOÀI ngoặc — dấu « – » trong «(hô hấp – tim mạch)» không phải ranh giới."""
    p, bd, sau = [], 0, 0
    i = 0
    while i < len(q):
        c = q[i]
        if c in "([{":
            sau += 1
        elif c in ")]}":
            sau = max(0, sau - 1)
        elif sau == 0:
            m = _TACH.match(q, i)
            if m and m.end() > i:
                p.append(q[bd:i])
                bd = i = m.end()
                continue
        i += 1
    p.append(q[bd:])
    return [x.strip(" .,;") for x in p if x.strip(" .,;")]


def _cat_can_ngoac(t: str, toi_da: int) -> str:
    """Cắt ở ranh giới từ; nếu chỗ cắt nằm TRONG ngoặc thì lùi về trước dấu mở ngoặc (tên tệp không bao giờ có ngoặc hở)."""
    t = _cat(t, toi_da)
    if t.count("(") > t.count(")"):
        t = t[:t.rfind("(")].rstrip(" ,;:–—-") + "…"
    return t


def tieu_de_ngan(cau_hoi: str, so_doan: int = 1, toi_da: int = TRAN_TIEU_DE) -> str:
    """Tiêu đề đọc được từ câu hỏi lâm sàng: `so_doan` đoạn đầu (tách ở « — », «: », « · », « - », «; » NGOÀI ngoặc), tối đa
    `toi_da` ký tự cắt ở ranh giới từ, không để ngoặc hở. Đoạn đầu quá ngắn (< 18 ký tự, vd «COPD») ⇒ lấy thêm một đoạn."""
    q = re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(cau_hoi or ""))).strip()
    p = _tach_ngoai_ngoac(q)
    if not p:
        return ""
    n = max(1, so_doan)
    if len(p[0]) < 18 and len(p) > 1:
        n = max(n, 2)
    return _cat_can_ngoac(" — ".join(p[:n]), toi_da)


def ten_tep_an_toan(s: str) -> str:
    """Tên tệp an toàn cho macOS + Windows + liên kết Obsidian (cùng luật `xuat_obsidian.lam_sach_ten_tep`)."""
    s = unicodedata.normalize("NFC", str(s or ""))
    s = s.replace("/", "-")            # «2/2026», «máu/gút»: xoá «/» làm dính chữ («22026», «máugút») — đo trên tên thật 05/12/2026
    s = re.sub(r'[\\:*?"<>|#^\[\]\x00-\x1f]', "", s)
    s = re.sub(r"\s+", " ", s).strip().rstrip(". ")
    if len(s) > 100:
        s = s[:100].rstrip(". ")
    if re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", s or ""):
        s = "_" + s
    return s or "Vấn đề không tên"


def _khoa(s: str) -> str:
    return unicodedata.normalize("NFC", s).casefold()


def _khoa_gan(s: str) -> str:
    """Khoá «gần trùng»: bỏ phần trong ngoặc + dấu câu — «Viêm khớp dạng thấp», «… (RA)», «… (VKDT)» là MỘT tên với người đọc."""
    t = re.sub(r"\([^()]*\)", " ", _khoa(s))
    return re.sub(r"[\W_]+", " ", t).strip()


def dat_ten(van_de: list, ten_da_dung=()) -> dict:
    """{slug: tên trang} DUY NHẤT (so không phân biệt hoa thường, kể cả với `ten_da_dung` = tên mọi ghi chú khác của vault — liên kết
    Obsidian phân giải theo tên). Gần trùng (chỉ khác phần trong ngoặc/dấu câu) ⇒ lấy thêm đoạn câu hỏi cho MỌI tên trong cụm; vẫn
    trùng hẳn ⇒ «(2)», «(3)» theo thứ tự slug. Tất định."""
    dung = {_khoa(x) for x in ten_da_dung}
    ung = {v.slug: ten_tep_an_toan(tieu_de_ngan(v.cau_hoi) or v.slug) for v in van_de}
    dem: dict = {}
    for t in ung.values():
        dem[_khoa_gan(t)] = dem.get(_khoa_gan(t), 0) + 1
    for v in van_de:
        if dem[_khoa_gan(ung[v.slug])] > 1 or _khoa(ung[v.slug]) in dung:
            ung[v.slug] = ten_tep_an_toan(tieu_de_ngan(v.cau_hoi, so_doan=2, toi_da=TRAN_TIEU_DE + 20) or v.slug)
    ra: dict = {}
    da: set = set(dung)
    for v in sorted(van_de, key=lambda x: x.slug):
        goc, n, t = ung[v.slug], 1, ung[v.slug]
        while _khoa(t) in da:
            n += 1
            t = ten_tep_an_toan("%s (%d)" % (goc, n))
        da.add(_khoa(t))
        ra[v.slug] = t
    return ra


# ───────────────────────────── chuyên khoa ─────────────────────────────
def diem_chuyen_khoa(mo_hinh_ck: dict | None) -> dict:
    """{slug: {chuyên khoa: điểm}} từ mô hình bản đồ chuyên khoa EndNote (`obsidian_chuyen_khoa.dung_mo_hinh`): mỗi nhóm nối với
    chủ đề cộng điểm cho chuyên khoa chứa nhóm — «gắn» (người khai ở phiếu tháng) = DIEM_GAN + số nguồn chung; «qua nguồn chung» =
    số PMID/DOI chung. Bỏ bộ «Chưa xếp chuyên khoa» và bộ không phải chuyên khoa lâm sàng."""
    ra: dict = {}
    if not mo_hinh_ck:
        return ra
    for c in mo_hinh_ck.get("chuyen_khoa") or []:
        if c.get("chua_xep") or c.get("ten") in CK_BO_QUA:
            continue
        for x in c.get("nhom") or []:
            for s, (cach, n) in (x.get("lien") or {}).items():
                d = ra.setdefault(s, {})
                d[c["ten"]] = d.get(c["ten"], 0) + (DIEM_GAN if cach == "gắn" else 0) + int(n or 0)
    return ra


def chon_chuyen_khoa(diem: dict | None, nhan_dang: str) -> tuple:
    """(chuyên khoa chính, (chuyên khoa phụ…)). Không nối được nhóm EndNote nào ⇒ «Bản tin cập nhật & công cụ» khi tên/dòng mô
    tả có dấu hiệu bản tin tuần/công cụ, ngược lại «Chưa xếp chuyên khoa» (nói thẳng, không đoán theo tên bệnh)."""
    if not diem:
        return (BAN_TIN if RE_BAN_TIN.search(nhan_dang or "") else CHUA_XEP), ()
    xep = sorted(diem.items(), key=lambda kv: (-kv[1], _khoa(kv[0])))
    chinh, d0 = xep[0]
    phu = tuple(t for t, d in xep[1:] if d >= NGUONG_CK_PHU and d * 100 >= TY_LE_CK_PHU * d0)
    return chinh, phu


# ───────────────────────────── đo chuỗi ─────────────────────────────
def _loai_thiet_ke(s: str) -> str:
    t = _khoa(s or "")
    if re.search(r"nhãn|fda|ema|mhra|prac|label|cơ quan quản lý|regulatory", t):
        return "nhãn thuốc/cơ quan quản lý"
    if re.search(r"guideline|hướng dẫn|khuyến cáo|đồng thuận|consensus|position|statement|phân loại|tiêu chuẩn", t):
        return "hướng dẫn/đồng thuận"
    if re.search(r"meta|gộp|tổng quan hệ thống|systematic|cochrane|umbrella", t):
        return "tổng quan/gộp"
    if re.search(r"rct|thử nghiệm|trial|ngẫu nhiên", t):
        return "thử nghiệm ngẫu nhiên"
    if re.search(r"cohort|đoàn hệ|quan sát|observational|case|bệnh chứng|cắt ngang|registry|sổ bộ", t):
        return "quan sát"
    return "khác"


def _la_huong_dan(m: Muc) -> bool:
    return _loai_thiet_ke(m.thiet_ke) in ("hướng dẫn/đồng thuận", "nhãn thuốc/cơ quan quản lý")


def _ds_so(ms) -> str:
    so = [str(m.idx) for m in ms]
    return ("mục " + ", ".join(so[:12]) + (" … (+%d)" % (len(so) - 12) if len(so) > 12 else "")) if so else ""


DUT, CHO = "dut", "cho"        # hai mức của một chỗ hở: «đứt» (thiếu dữ liệu/chứng cứ) · «chờ bác sĩ» (việc thuộc thẩm quyền người)


def cho_dut(v: VanDe) -> dict:
    """{mã khâu: [(mức, câu mô tả)]} — luật đo được, KHÔNG phán chất lượng nghiên cứu. Mức DUT = chuỗi đứt vì THIẾU dữ liệu/chứng cứ;
    mức CHO = chuỗi chờ một việc thuộc THẨM QUYỀN bác sĩ (máy không làm thay):
      ① DUT nguồn đã rút/có quan ngại; nghiên cứu (không phải hướng dẫn/nhãn) không có PMID/DOI ⇒ không kiểm được nguồn và rút bài;
      ② DUT «Áp dụng ngay» trên chứng cứ Thấp/Rất thấp; «Áp dụng ngay» không phân hạng mà không khai căn cứ chuẩn mực;
      ③ DUT «Áp dụng ngay» chưa ghi việc làm cụ thể (action); chủ đề chưa có khung lợi – hại (EtD);
      ④ DUT chưa có danh sách «nên làm» / «cờ đỏ»;
         CHO mục áp dụng mang nhãn «[CẦN…]» ở bối cảnh VN (điều kiện tại đơn vị chờ bác sĩ xác nhận); bản này chưa có thẻ nào trong
         sổ cái (Cổng B — bác sĩ duyệt nạp);
      ⑤ DUT «Áp dụng ngay» không có con số lợi ích cho người bệnh mà cũng không dựa căn cứ chuẩn mực; «Áp dụng ngay» chưa ghi theo dõi.
    ⑥ (câu hỏi còn mở) không phải «đứt» — là đầu vào của nghiên cứu; trình bày riêng.
    Đo trên kho thật 05/12/2026: gộp nhãn «[CẦN…]» vào «đứt» làm ④ cam ở 105/117 vấn đề — tín hiệu mất nghĩa, và sai bản chất (đó
    là việc chờ xác nhận, không phải dữ liệu thiếu)."""
    ap = [m for m in v.muc if m.dec == "apply"]
    d: dict = {k[0]: [] for k in KHAU[:5]}
    rut = [m for m in v.muc if m.rut in ("da-rut", "quan-ngai")]
    if rut:
        d["1"].append((DUT, "%d nguồn ĐÃ RÚT hoặc có quan ngại — %s" % (len(rut), _ds_so(rut))))
    kd = [m for m in v.muc if not m.co_dinh_danh and not _la_huong_dan(m)]
    if kd:
        d["1"].append((DUT, "%d nghiên cứu không có PMID/DOI — không kiểm được nguồn và rút bài (%s)" % (len(kd), _ds_so(kd))))
    yeu = [m for m in ap if m.grade in ("low", "vlow")]
    if yeu:
        d["2"].append((DUT, "%d mục «Áp dụng ngay» trên chứng cứ Thấp/Rất thấp (%s)" % (len(yeu), _ds_so(yeu))))
    na = [m for m in ap if m.grade in ("na", "") and not m.chuan_muc]
    if na:
        d["2"].append((DUT, "%d mục «Áp dụng ngay» không phân hạng mà không khai căn cứ chuẩn mực (%s)" % (len(na), _ds_so(na))))
    kh = [m for m in ap if not m.hanh_dong]
    if kh:
        d["3"].append((DUT, "%d mục «Áp dụng ngay» chưa ghi việc làm cụ thể ở phòng khám (%s)" % (len(kh), _ds_so(kh))))
    if not v.etd:
        d["3"].append((DUT, "chưa có khung cân nhắc lợi – hại (EtD) cho vấn đề này"))
    if not v.nen_lam:
        d["4"].append((DUT, "chưa có danh sách «nên làm ngay»"))
    if not v.co_do:
        d["4"].append((DUT, "chưa có danh sách cờ đỏ / ngưỡng chuyển tuyến"))
    bc = [m for m in ap if "[CẦN" in m.boi_canh]
    if bc:
        d["4"].append((CHO, "%d mục áp dụng chờ bác sĩ xác nhận điều kiện tại đơn vị — nhãn «[CẦN…]» (%s)" % (len(bc), _ds_so(bc))))
    if v.the_so_cai == 0:
        d["4"].append((CHO, "chưa có thẻ nào của bản này trong sổ cái EBM_MASTER (Cổng B — bác sĩ duyệt nạp)"))
    ks = [m for m in ap if not m.loi_ich and not m.chuan_muc]
    if ks:
        d["5"].append((DUT, "%d mục «Áp dụng ngay» không có con số lợi ích cho người bệnh (%s)" % (len(ks), _ds_so(ks))))
    td = [m for m in ap if not m.theo_doi]
    if td:
        d["5"].append((DUT, "%d mục «Áp dụng ngay» chưa ghi cách theo dõi (%s)" % (len(td), _ds_so(td))))
    return {k: x for k, x in d.items() if x}


def khau_theo_muc(dut: dict, muc_do: str) -> list:
    """Mã các khâu có ít nhất một chỗ hở ở mức `muc_do`."""
    return sorted(k for k, ds in dut.items() if any(m == muc_do for m, _ in ds))


def dem(v: VanDe) -> dict:
    """Số đếm cho sơ đồ sáu khâu và bảng trang đầu."""
    tk: dict = {}
    for m in v.muc:
        t = _loai_thiet_ke(m.thiet_ke)
        tk[t] = tk.get(t, 0) + 1
    hang = {k: sum(1 for m in v.muc if (m.grade or "na") == k) for k in ("high", "mod", "low", "vlow", "na")}
    quyet = {k: sum(1 for m in v.muc if m.dec == k) for k in ("apply", "consider", "notyet")}
    ap = [m for m in v.muc if m.dec == "apply"]
    return {"tk": tk, "hang": hang, "quyet": quyet, "ap": len(ap),
            "co_so": sum(1 for m in ap if m.loi_ich), "chuan_muc": sum(1 for m in ap if not m.loi_ich and m.chuan_muc),
            "co_dinh_danh": sum(1 for m in v.muc if m.co_dinh_danh), "rut": sum(1 for m in v.muc if m.rut in ("da-rut", "quan-ngai")),
            "chua_kiem_rut": sum(1 for m in v.muc if m.rut == "chua-kiem-rut-bai")}


# ───────────────────────────── sơ đồ ─────────────────────────────
def so_do(v: VanDe, dut: dict | None = None) -> list[str]:
    """Sơ đồ Mermaid sáu khâu cho MỘT vấn đề: mỗi ô ghi số đo thật; khâu có chỗ đứt tô cam, có nguồn đã rút tô đỏ; ⑥ quay về ①."""
    dut = cho_dut(v) if dut is None else dut
    d = dem(v)
    tk = " · ".join("%s %d" % (t, n) for t, n in sorted(d["tk"].items(), key=lambda kv: (-kv[1], kv[0])))
    h = d["hang"]
    nhan = {
        "1": "① Nghiên cứu<br/>%d nguồn · %s" % (len(v.muc), _mm(tk, 90)),
        "2": "② Độ tin cậy<br/>Cao %d · TB %d · Thấp %d · Rất thấp %d · không phân hạng %d" % (h["high"], h["mod"], h["low"], h["vlow"], h["na"]),
        "3": "③ Khuyến cáo<br/>áp dụng %d · cân nhắc %d · chưa %d" % (d["quyet"]["apply"], d["quyet"]["consider"], d["quyet"]["notyet"]),
        "4": "④ Phòng khám<br/>nên làm %d · không nên %d · cờ đỏ %d" % (len(v.nen_lam), len(v.khong_nen), len(v.co_do)),
        "5": "⑤ Người bệnh<br/>%d mục áp dụng: có con số lợi ích %d · dựa căn cứ chuẩn mực %d" % (d["ap"], d["co_so"], d["chuan_muc"]),
        "6": ("⑥ Còn mở<br/>%d câu hỏi cho nghiên cứu" % len(v.kts)) if v.co_kt else "⑥ Còn mở<br/>chưa đo được",
    }
    L = ["```mermaid", MM_CHI_THI, "flowchart LR"]
    for k, *_ in KHAU:
        L.append('  k%s["%s"]' % (k, nhan[k]))
    L.append("  k1 --> k2 --> k3 --> k4 --> k5 --> k6")
    L.append("  k6 -. câu hỏi mới .-> k1")
    lop = {"rut": [], "dut": [], "cho": [], "lanh": [], "mo": ["k6"]}
    k_dut, k_cho = set(khau_theo_muc(dut, DUT)), set(khau_theo_muc(dut, CHO))
    for k, *_ in KHAU[:5]:
        if k == "1" and d["rut"]:
            lop["rut"].append("k1")
        elif k in k_dut:
            lop["dut"].append("k" + k)
        elif k in k_cho:
            lop["cho"].append("k" + k)
        else:
            lop["lanh"].append("k" + k)
    for ten, ids in lop.items():
        if ids:
            L.append("  class %s %s" % (",".join(ids), ten))
    L.extend("  " + x for x in MM_KIEU)
    L.append("```")
    return L


def so_do_chung() -> list[str]:
    """Sơ đồ sáu khâu tổng quát cho trang đầu (không số liệu)."""
    L = ["```mermaid", MM_CHI_THI, "flowchart LR"]
    for k, so, ten, _ in KHAU:
        L.append('  k%s["%s %s"]' % (k, so, ten))
    L.append("  k1 --> k2 --> k3 --> k4 --> k5 --> k6")
    L.append("  k6 -. câu hỏi mới .-> k1")
    L.append("  class k1,k2,k3,k4,k5 lanh")
    L.append("  class k6 mo")
    L.extend("  " + x for x in MM_KIEU)
    L.append("```")
    return L


# ───────────────────────────── trang hồ sơ ─────────────────────────────
def _the(m: Muc, mo: bool) -> list[str]:
    """Thẻ chuỗi chứng cứ của MỘT khuyến cáo: ① → ⑤, chữ dashboard nguyên văn."""
    loai = "danger" if m.rut in ("da-rut", "quan-ngai") else CALLOUT.get(m.dec, "note")
    dau = "%s · %s" % (m.idx, _o(m.tieu_de) or "(không tiêu đề)")
    L = ["> [!%s]%s %s" % (loai, "+" if mo else "-", dau)]
    nguon = " · ".join(x for x in (_o(m.thiet_ke), _o(m.nguon), _o(m.to_chuc) if m.to_chuc and m.to_chuc not in m.nguon else "",
                                   _o(m.nam) if m.nam and m.nam not in m.nguon else "") if x)
    L.append("> **① Nghiên cứu** — %s%s" % (nguon or "dashboard chưa ghi nguồn", (" · [[%s]]" % m.ho_so) if m.ho_so else ""))
    if m.rut == "da-rut":
        L.append("> **⛔ Nguồn ĐÃ BỊ RÚT** — không dùng; xem hồ sơ nguồn.")
    elif m.rut == "quan-ngai":
        L.append("> **⚠ Nguồn có quan ngại (expression of concern)** — xem hồ sơ nguồn.")
    if m.quan_the:
        L.append("> *%s:* %s" % ("Áp dụng cho" if _la_huong_dan(m) else "Ai được nghiên cứu", _o(m.quan_the)))
    hang = GRADE.get(m.grade, m.grade)
    phu = []
    if m.grade_by:
        phu.append("chấm: %s" % _o(m.grade_by))
    if m.chuan_muc:
        phu.append("căn cứ chuẩn mực: %s" % CHUAN_MUC.get(m.chuan_muc, _o(m.chuan_muc)))
    L.append("> **② Độ tin cậy** — %s%s" % (hang, (" · " + " · ".join(phu)) if phu else ""))
    L.append("> **③ Khuyến cáo** — %s%s" % (DEC.get(m.dec, m.dec), (" · %s" % _o(m.canh_bao)) if m.canh_bao else ""))
    L.append("> **④ Ở phòng khám** — %s" % (_o(m.hanh_dong) or "dashboard chưa ghi việc làm cụ thể"))
    if m.boi_canh:
        L.append("> *Bối cảnh Việt Nam:* %s" % _o(m.boi_canh))
    if m.loi_ich:
        L.append("> **⑤ Người bệnh được gì** — %s" % _o(m.loi_ich))
    elif m.chuan_muc:
        L.append("> **⑤ Người bệnh được gì** — không có con số kết cục; khuyến cáo dựa %s" % CHUAN_MUC.get(m.chuan_muc, _o(m.chuan_muc)))
    else:
        L.append("> **⑤ Người bệnh được gì** — dashboard chưa ghi con số kết cục")
    if m.an_toan:
        L.append("> *Cái giá / an toàn:* %s" % _o(m.an_toan))
    if m.theo_doi:
        L.append("> *Theo dõi:* %s" % _o(m.theo_doi))
    return L + [""]


def trang(v: VanDe, ten_trang: str, ten_kt: str = "", ten_de_xuat: str = "", ten_ck: dict | None = None,
          ten_trang_dau: str = "00 Bắt đầu") -> list[str]:
    """Thân trang hồ sơ của MỘT vấn đề (không gồm khung YAML). `ten_ck` = {chuyên khoa: tên trang chuyên khoa EndNote} để nối."""
    dut = cho_dut(v)
    d = dem(v)
    ten_ck = ten_ck or {}
    L = ["# %s" % ten_trang, ""]
    mo_ta = [v.chuyen_khoa + ((" (cũng liên quan: %s)" % ", ".join(v.ck_phu)) if v.ck_phu else "")]
    if v.cap_nhat:
        mo_ta.append("cập nhật %s" % _o(v.cap_nhat))
    mo_ta.append("%d điểm chứng cứ" % len(v.muc))
    mo_ta.append("chi tiết đầy đủ: [[%s]]" % v.slug)
    L.append("*%s*" % " · ".join(mo_ta))
    L.append("")
    L.append("> [!warning] %s" % CUNG_CO_KIEM_CHUNG)
    L.append("> Trang sắp lại dashboard đã qua cổng liêm chính theo sáu khâu; chữ chép nguyên văn. Hệ chỉ ĐỀ XUẤT — áp dụng cho "
             "người bệnh khi bác sĩ duyệt.")
    L.append("")
    L.append("> [!question] Câu hỏi lâm sàng")
    L.append("> %s" % (_o(v.cau_hoi) or "dashboard chưa ghi câu hỏi"))
    for k, t in v.pico:
        if t:
            L.append("> - **%s:** %s" % (_o(k), _o(t)))
    L.append("")
    L.append("> [!tip] Kết luận cho thực hành")
    L.append("> %s" % (_o(v.ket_luan) or "dashboard chưa ghi kết luận"))
    L.append("")
    L.append("## Dòng chảy chứng cứ của vấn đề này")
    L.append("")
    L.append("*Đọc từ trái sang phải: nghiên cứu tạo ra chứng cứ → chứng cứ chắc đến đâu → thành khuyến cáo → làm gì ở phòng khám → "
             "người bệnh được gì → còn câu hỏi nào, rồi quay lại nghiên cứu. Ô **xanh** = liền mạch · **cam** = chuỗi đứt (thiếu dữ "
             "liệu/chứng cứ) · **vàng viền đứt** = chờ bác sĩ xác nhận/duyệt · **đỏ** = có nguồn đã rút. Chi tiết ở «Chuỗi bị đứt ở đâu».*")
    L.append("")
    L.extend(so_do(v, dut))
    L.append("")
    L.append("## Hôm nay ở phòng khám")
    L.append("")
    for loai, tieu, ds in (("check", "Nên làm ngay", v.nen_lam), ("failure", "Không nên làm", v.khong_nen),
                           ("danger", "Cờ đỏ — chuyển tuyến / cấp cứu", v.co_do)):
        L.append("> [!%s] %s" % (loai, tieu))
        if ds:
            L.extend("> - %s" % _o(x) for x in ds)
        else:
            L.append("> dashboard chưa ghi")
        L.append("")
    L.append("## Từng khuyến cáo — chuỗi từ nghiên cứu đến người bệnh")
    L.append("")
    L.append("*Mỗi thẻ đi ①→⑤. Xanh lá = áp dụng ngay · xanh dương = cân nhắc chọn lọc · xám = chưa đủ để đổi thực hành · đỏ = nguồn "
             "đã rút. Bấm tiêu đề thẻ để mở/gập. Số ở đầu thẻ = số mục trong ghi chú chi tiết.*")
    L.append("")
    for dec in THU_TU_DEC:
        ms = [m for m in v.muc if m.dec == dec]
        if not ms:
            continue
        L.append("### %s (%d)" % (DEC[dec], len(ms)))
        L.append("")
        mo = dec == "apply" and len(ms) <= TRAN_KHUYEN_CAO_MO
        for m in ms:
            L.extend(_the(m, mo or m.rut in ("da-rut", "quan-ngai")))
    L.append("## Chuỗi bị đứt ở đâu")
    L.append("")
    co_dut = [(k, so, ten, c) for k, so, ten, _ in KHAU[:5] for m_, c in dut.get(k, []) if m_ == DUT]
    co_cho = [(k, so, ten, c) for k, so, ten, _ in KHAU[:5] for m_, c in dut.get(k, []) if m_ == CHO]
    if co_dut:
        L.append("**Đứt — thiếu dữ liệu hoặc chứng cứ (sửa tại dashboard nguồn):**")
        L.append("")
        L.extend("- **%s %s** — %s" % (so, ten, c) for _, so, ten, c in co_dut)
        L.append("")
    if co_cho:
        L.append("**Chờ bác sĩ — việc thuộc thẩm quyền bác sĩ:**")
        L.append("")
        L.extend("- **%s %s** — %s" % (so, ten, c) for _, so, ten, c in co_cho)
        L.append("")
    if not dut:
        L.append("- Không phát hiện chỗ đứt nào theo các luật đo được (không có nghĩa là chứng cứ hoàn hảo).")
    if d["chua_kiem_rut"]:
        L.append("- ⚪ %d nguồn chưa có dấu vết kiểm rút bài còn hạn — «chưa kiểm» không có nghĩa là bài còn nguyên vẹn." % d["chua_kiem_rut"])
    L.append("")
    L.append("## Câu hỏi còn mở → hướng nghiên cứu")
    L.append("")
    if not v.co_kt:
        L.append("⚪ Lớp khoảng trống không nạp được ở lượt này — chưa đo được, không phải «không còn câu hỏi».")
    elif v.kts:
        if ten_de_xuat:
            L.append("*Khung đề xuất nghiên cứu và chứng cứ ứng viên cho từng câu hỏi: [[%s]] (tìm theo hạng #).*" % ten_de_xuat)
            L.append("")
        for hang, loai, idx, tieu in v.kts[:TRAN_CAU_HOI_MO]:
            L.append("- **#%s** %s — mục %s: %s" % (hang, " · ".join(LOAI_KT.get(x, x) for x in loai), idx, _o(tieu)))
        if len(v.kts) > TRAN_CAU_HOI_MO:
            L.append("- … và %d câu hỏi khác%s." % (len(v.kts) - TRAN_CAU_HOI_MO, (" ở [[%s]]" % ten_kt) if ten_kt else ""))
    else:
        L.append("- Lớp khoảng trống không xếp mục nào của vấn đề này là câu hỏi còn mở.")
    if v.de_tai:
        L.append("")
        L.append("**Đề tài nghiên cứu đang chạm vấn đề này:** %s" % " · ".join("[[%s]]" % t for t in v.de_tai))
    L.append("")
    if v.etd:
        L.append("## Cân nhắc lợi – hại (khung EtD)")
        L.append("")
        L.append("| Khía cạnh | Nội dung |")
        L.append("|---|---|")
        nhan = dict(ETD)
        for k, t in v.etd:
            gt = STRENGTH.get(t, t) if k == "strength" else t
            L.append("| %s | %s |" % (nhan.get(k, k), _o(gt).replace("|", "¦")))
        L.append("")
    L.append("## Xem thêm")
    L.append("")
    L.append("- Ghi chú chứng cứ đầy đủ (sơ đồ nguồn, bảng chi tiết, thay đổi so với bản trước): [[%s]]" % v.slug)
    if v.ban_cu:
        L.append("- Các bản trước (%d): %s" % (len(v.ban_cu), " · ".join("[[%s]]" % s for s in v.ban_cu)))
    for ck in (v.chuyen_khoa,) + tuple(v.ck_phu):
        if ck in ten_ck:
            L.append("- Nhóm EndNote của chuyên khoa %s: [[%s]]" % (ck, ten_ck[ck]))
    if v.the_so_cai is None:
        L.append("- Sổ cái EBM_MASTER: ⚪ chưa đo được ở lượt này")
    else:
        L.append("- Sổ cái EBM_MASTER: %d thẻ của bản này" % v.the_so_cai)
    L.extend(["", "---", "*%s. Quay lại: [[%s]]*" % (CUNG_CO_KIEM_CHUNG, ten_trang_dau)])
    return L


def truong_yaml(v: VanDe, khuon: int) -> dict:
    """Thuộc tính trang (Properties/Bases)."""
    d = dem(v)
    return {"ebm_sinh_tu_dong": True, "ebm_khuon": khuon, "ebm_van_de": PHIEN_BAN, "loai": "ho-so-van-de",
            "chuyen_khoa": v.chuyen_khoa, "chuyen_khoa_phu": list(v.ck_phu), "chu_de": v.slug, "cap_nhat": _o(v.cap_nhat),
            "so_ap_dung": d["quyet"]["apply"], "so_can_nhac": d["quyet"]["consider"], "so_chua": d["quyet"]["notyet"],
            "so_cau_hoi_mo": len(v.kts), "khau_dut": khau_theo_muc(cho_dut(v), DUT), "khau_cho": khau_theo_muc(cho_dut(v), CHO),
            "tags": ["ebm/van-de"]}


# ───────────────────────────── trang đầu ─────────────────────────────
def khoa_van(s: str) -> str:
    """Khoá sắp theo vần tiếng Việt: bỏ dấu (đ → d) rồi so không phân biệt hoa thường — «Tâm thần» đứng trước «Tiêu hoá»."""
    t = unicodedata.normalize("NFD", _khoa(s)).replace("đ", "d")
    return "".join(c for c in t if not unicodedata.combining(c))


def phan_van_de(van_de: list, ten: dict) -> list[str]:
    """Phần «Vấn đề lâm sàng theo chuyên khoa» của trang đầu."""
    nhom: dict = {}
    for v in van_de:
        nhom.setdefault(v.chuyen_khoa, []).append(v)
    thu_tu = sorted((k for k in nhom if k not in (CHUA_XEP, BAN_TIN)), key=khoa_van) + [k for k in (BAN_TIN, CHUA_XEP) if k in nhom]
    L = ["## Vấn đề lâm sàng theo chuyên khoa", "",
         "*Chuyên khoa theo cây nhóm EndNote của bác sĩ. Bấm tên vấn đề để mở hồ sơ. «Đứt ở» = khâu thiếu dữ liệu/chứng cứ; «Chờ bác "
         "sĩ» = khâu chờ việc thuộc thẩm quyền bác sĩ (① nghiên cứu · ② độ tin cậy · ③ khuyến cáo · ④ phòng khám · ⑤ người bệnh); "
         "«Câu hỏi còn mở» = số câu hỏi chuyển sang nghiên cứu.*", ""]
    so = dict((k, s) for k, s, _, _ in KHAU)
    for ck in thu_tu:
        ds = sorted(nhom[ck], key=lambda v: khoa_van(ten[v.slug]))
        L.append("### %s (%d)" % (ck, len(ds)))
        L.append("")
        L.append("| Vấn đề | Áp dụng · cân nhắc · chưa | Đứt ở | Chờ bác sĩ | Câu hỏi còn mở | Cập nhật |")
        L.append("|---|---|---|---|---|---|")
        for v in ds:
            d = dem(v)
            dut = cho_dut(v)
            phu = (" *(cũng: %s)*" % ", ".join(v.ck_phu)) if v.ck_phu else ""
            L.append("| [[%s]]%s | %d · %d · %d | %s | %s | %s | %s |" % (
                ten[v.slug], phu, d["quyet"]["apply"], d["quyet"]["consider"], d["quyet"]["notyet"],
                " ".join(so[k] for k in khau_theo_muc(dut, DUT)) or "—", " ".join(so[k] for k in khau_theo_muc(dut, CHO)) or "—",
                str(len(v.kts)) if v.co_kt else "⚪", _o(v.cap_nhat) or "—"))
        L.append("")
    return L


def phan_cach_doc() -> list[str]:
    """Phần «Đọc một vấn đề theo sáu bước» của trang đầu."""
    L = ["## Đọc một vấn đề theo sáu bước", "",
         "Mỗi vấn đề lâm sàng có MỘT trang hồ sơ đi đúng dòng chảy dưới đây — từ chỗ chứng cứ được tạo ra tới tác động trên người bệnh, "
         "rồi quay lại câu hỏi cho nghiên cứu:", ""]
    L.extend(so_do_chung())
    L.append("")
    for _, so, ten, mo_ta in KHAU:
        L.append("- **%s %s** — %s." % (so, ten, mo_ta))
    L.append("")
    return L
