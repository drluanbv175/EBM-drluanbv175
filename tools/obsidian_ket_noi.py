#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BẢN ĐỒ KẾT NỐI CHỨNG CỨ trên vault Obsidian — chuỗi lập luận của từng vấn đề và mạng nối giữa các vấn đề (20/12/2026).

Bác sĩ 20/12/2026, nguyên văn: «Các chứng cứ đã được trình bày trong Obsidian đã đúng chuẩn tốt nhất,xây dựng bản đồ kết nối chứng
cứ đã hoàn thiện và thể hiện được tính tư duy logic và khoa học» — rồi «Đưa vào hệ thống» (bản dựng tay trong «Ghi chú của tôi»
được đưa thành một lớp của bộ sinh vault, tự sinh lại cùng kho).

Lớp này KHÔNG thêm dữ liệu: nó sắp lại các trường của dashboard đã qua cổng (qua `VanDe` của lớp hồ sơ vấn đề) theo vòng lập luận EBM
  ① Câu hỏi (PICO) → ② Chứng cứ theo thiết kế → ③ Thẩm định (GRADE) → ④ Quyết định → ⑤ Trạng thái tri thức (đúng phân loại của
  lớp khoảng trống `obsidian_khoang_trong.trang_thai`) → ⑥ Thực hành | Cân nhắc lợi – hại (EtD) | Câu hỏi còn mở →
  ⑦ Nghiên cứu & cập nhật ↺ (quay lại ①)
và sinh, ở «01 Chỉ mục»:
  - «Bản đồ kết nối chứng cứ.canvas» — mỗi vấn đề một thẻ (màu = chuỗi sáu khâu do hệ đo), nhóm theo chuyên khoa, cạnh = dùng chung
    nguồn chứng cứ, đề tài nghiên cứu nối với vấn đề chung nguồn;
  - «Bản đồ kết nối chứng cứ.md» — logic của bản đồ, cách đọc, bảng toàn kho theo chuyên khoa, nguồn cầu nối, giới hạn;
  - «Kiểm tra logic chứng cứ.md» — phép đo nhất quán (không phải phán quyết) để bác sĩ xem;
  - «Sơ đồ lập luận/<tên vấn đề> · sơ đồ.canvas» — sơ đồ lập luận của từng vấn đề: mỗi mục ITEM là một thẻ trong khung thiết kế ⊃ quyết định,
    khung nối tới đúng ô quyết định.

LUẬT ĐỐI NGHỊCH (đo trên kho thật 20/12/2026): hướng dẫn, đồng thuận và nhãn thuốc là văn bản NHIỀU khuyến cáo — hai vấn đề trích hai
khuyến cáo khác nhau của cùng văn bản mà khác quyết định KHÔNG phải mâu thuẫn (23/23 cặp «Áp dụng ngay ↔ Chưa đủ» giữa các vấn đề
đều từ văn bản loại này; 109/121 nguồn hệ gắn `lech_decision` cũng vậy). Vì vậy cờ ⚡, cạnh đỏ và phép kiểm B3/B4 CHỈ tính trên
nghiên cứu gốc (tổng quan hệ thống/phân tích gộp, RCT, quan sát); văn bản nhiều khuyến cáo được đếm riêng (B3b), ghi rõ là không mâu
thuẫn.

HÀM THUẦN, TẤT ĐỊNH (KN-11): không đọc đĩa, không đọc giờ máy — ngày duy nhất in ra là ngày cập nhật MỚI NHẤT của dữ liệu; id nút
canvas băm từ khoá ổn định; mọi danh sách sắp theo khoá đầy đủ. Canvas đúng từng byte kiểu Obsidian tự ghi (`json_canvas`, cùng
định dạng `obsidian_ban_do.json_canvas`). Không phán quyết: không đổi `decision`/`gradeLevel`, không chấm lại GRADE. Không PII.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass

TEN_TRANG = "Bản đồ kết nối chứng cứ"          # 01 Chỉ mục/<TEN_TRANG>.md + .canvas
TEN_KIEM = "Kiểm tra logic chứng cứ"           # 01 Chỉ mục/<TEN_KIEM>.md
THU_MUC_LAP_LUAN = "Sơ đồ lập luận"            # 01 Chỉ mục/<THU_MUC_LAP_LUAN>/<tên vấn đề> · sơ đồ.canvas
# Thư mục và đuôi tên sơ đồ là KHÔNG GIAN TÊN MỚI, chưa từng dùng (bác sĩ 20/12/2026: «Do việc lập bản đồ kết nối chứng cứ với các
# file đặt tên làm đồng bộ bị lỗi, chỉnh sửa lại vấn đề đó và đồng bộ lại sẽ được»). Nhật ký OneDrive (SyncEngine-*.odl, giải mã
# bằng general.keystore cục bộ) ghi `FoundSameNamesUnderFolder` → `disconnectDrive` ở MỌI lượt khởi động, luôn trong thư mục cũ
# «Lập luận theo vấn đề» (hai `FileAddition` cho cùng một đường dẫn), CẢ trước lẫn sau khi đổi đuôi « — lập luận» ⇒ lỗi bám THƯ
# MỤC, không bám đuôi tên. Không dùng lại «Lập luận theo vấn đề», « — lập luận», hay «<tên vấn đề>.canvas» trơn (tên bản dựng tay
# cũ còn treo trong dbfs.db). Đuôi không có ngoặc: «(» «)» gãy liên kết Markdown và bị chốt nhãn Mermaid cấm.
# ĐÍNH CHÍNH 21/12/2026: lỗi KHÔNG bám thư mục — 21/12 nó tái phát y hệt ở «Sơ đồ lập luận». Cơ chế đo được: tệp bị XOÁ (bác sĩ dời
# ra iCloud, bộ sinh dọn mồ côi khi đổi tên) rồi được TẠO LẠI đúng đường dẫn ⇒ OneDrive đi nhánh `HandleRecycledFile` ⇒ hai
# `FileAddition` cùng tên. Sửa ở `xuat_obsidian.ghi_ban_sao`: tệp vắng không tự tạo lại. KHÔNG đổi tên thư mục/đuôi lần nữa — đổi tên
# là xoá + tạo hàng loạt, chính là điều kiện gây lỗi (audit/nhat-ky/2026-12-21-onedrive-tep-tai-che-so-do-lap-luan.md).
DUOI_SO_DO = " · sơ đồ"
PHIEN_BAN = 3                 # đổi bố cục canvas ⇒ tăng số này (manifest `ket_noi.phien_ban`): lượt nền tự dựng lại, chỉ tệp đổi nội dung mới ghi
TRAN_BYTE_TEN = 240           # tên tệp tối đa 255 byte (APFS/NTFS/OneDrive); chừa lề
CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"

# tầng thiết kế: (mã của `obsidian_van_de._loai_thiet_ke`, chữ ngắn, tên) — THỨ TỰ = thứ tự trình bày trên sơ đồ lập luận
# Chữ ngắn phải ĐỌC ĐƯỢC ngay, không phải mã (HD, SR, KPH, ÁD…) — nó đứng một mình trên thẻ sơ đồ, xa mọi dòng giải nghĩa (23/12/2026)
TANG = (("hướng dẫn/đồng thuận", "Hướng dẫn", "Hướng dẫn, đồng thuận"),
        ("tổng quan/gộp", "Tổng quan", "Tổng quan hệ thống, phân tích gộp"),
        ("thử nghiệm ngẫu nhiên", "Thử nghiệm", "Thử nghiệm ngẫu nhiên (RCT)"),
        ("quan sát", "Quan sát", "Quan sát, chẩn đoán, tiên lượng"),
        ("nhãn thuốc/cơ quan quản lý", "Nhãn thuốc", "Nhãn thuốc, cơ quan quản lý"),
        ("khác", "Khác", "Thiết kế khác"))
TANG_NGAN = {k: s for k, s, _ in TANG}
TANG_TEN = {k: t for k, _, t in TANG}
NHIEU_KHUYEN_CAO = ("hướng dẫn/đồng thuận", "nhãn thuốc/cơ quan quản lý")   # một văn bản chứa nhiều khuyến cáo khác nhau
NGHIEN_CUU_GOC = ("tổng quan/gộp", "thử nghiệm ngẫu nhiên", "quan sát")

# (mã dashboard, chữ ngắn, tên, màu canvas)
GRADE = (("high", "Cao", "Cao", "4"), ("mod", "Trung bình", "Trung bình", "5"), ("low", "Thấp", "Thấp", "3"), ("vlow", "Rất thấp", "Rất thấp", "2"),
         ("na", "Không phân hạng", "Không phân hạng", ""))
GRADE_NGAN = {k: s for k, s, _, _ in GRADE}
GRADE_TEN = {k: t for k, _, t, _ in GRADE}
GRADE_MAU = {k: c for k, _, _, c in GRADE}
DEC = (("apply", "Áp dụng", "Áp dụng ngay", "4"), ("consider", "Cân nhắc", "Cân nhắc chọn lọc", "3"), ("notyet", "Chưa đổi", "Chưa đủ thay đổi", "2"),
       ("", "Chưa ghi", "Chưa ghi quyết định", ""))
DEC_NGAN = {k: s for k, s, _, _ in DEC}
DEC_TEN = {k: t for k, _, t, _ in DEC}
DEC_MAU = {k: c for k, _, _, c in DEC}

# trạng thái tri thức = mã `obsidian_khoang_trong.trang_thai`: (mã, màu canvas, đầu ra). Biểu tượng + nhãn lấy từ lớp khoảng trống
# (`nhan_trang_thai` của `dung_lop`); bản dưới là mặc định, có chốt test giữ khớp. Đầu ra: TH thực hành · ETD cân nhắc · MO câu hỏi mở.
TRANG_THAI = (("ro", "4", "TH"), ("ap_dung_yeu", "3", "TH"), ("ro_khong", "5", "TH"), ("khac", "", "ETD"),
              ("bat_dinh", "6", "MO"), ("chua_du", "2", "MO"), ("rut", "1", "MO"))
NHAN_TRANG_THAI = {"ro": ("✅", "Đã đủ rõ để áp dụng"), "ap_dung_yeu": ("🟡", "Áp dụng trên chứng cứ Thấp/Rất thấp"),
                   "ro_khong": ("✋", "Đã khá rõ: chưa/không nên đổi thực hành"),
                   "khac": ("◻", "Cân nhắc / nguồn không phân hạng — chưa xếp là khoảng trống"),
                   "bat_dinh": ("⚖", "Còn bất định"), "chua_du": ("⛔", "Chưa đủ để đổi thực hành"),
                   "rut": ("🔴", "Nguồn đã rút / có quan ngại")}
DAU_RA = {k: o for k, _, o in TRANG_THAI}
MAU_TRANG_THAI = {k: c for k, c, _ in TRANG_THAI}

RUT_CHAN = ("da-rut", "quan-ngai")
CO_RUT = {"da-rut": "⛔ nguồn đã rút", "quan-ngai": "⛔ nguồn có quan ngại", "rut-va-thay": "⚠ rút và đã thay bản sửa",
          "rut-da-xem-xet": "⚠ cờ rút bài đã được bác sĩ xem xét", "chua-kiem-rut-bai": "⚪ chưa kiểm rút bài"}
CK_CUOI = ("Bản tin cập nhật và công cụ", "Chưa xếp chuyên khoa")
NGUONG_CANH_CUNG_CK = 5      # cạnh giữa hai vấn đề CÙNG chuyên khoa trên bản đồ tổng: ≥ chừng này nguồn chung
NGUONG_CANH_KHAC_CK = 3      # … KHÁC chuyên khoa (cầu nối liên chuyên khoa)
TRAN_CANH = 260              # bản đồ tổng vẫn đọc được
NGUONG_DE_TAI = 2            # cạnh vấn đề ↔ đề tài: ≥ chừng này nguồn chung
TOP_CAU_NOI = 30
TRAN_DS = 300                # tối đa dòng của một danh sách ở trang kiểm tra (phần còn lại đếm)
ETD_CHON = (("balance", "Cân bằng lợi – hại"), ("certainty", "Độ chắc chắn"), ("recommendation", "Khuyến cáo"), ("strength", "Độ mạnh"))


@dataclass(frozen=True)
class MucKN:
    """MỘT mục chứng cứ của vấn đề, đã chép đúng trường dashboard (qua `obsidian_van_de.Muc`)."""
    so: int                        # thứ tự trong dashboard
    ma: str                        # ITEM-NN (hoặc «số N» khi dashboard không ghi id)
    tieu_de: str
    tang: str = "khác"             # mã tầng thiết kế (`TANG`)
    grade: str = ""                # mã GRADE dashboard
    dec: str = ""                  # mã quyết định dashboard
    trang_thai: str = "khac"       # mã trạng thái tri thức (`TRANG_THAI`)
    ho_so: str = ""                # tên hồ sơ nguồn ở «04 Bằng chứng» ("" nếu không có)
    khoa: str = ""                 # "pmid:…" | "doi:…" | ""
    rut: str = ""                  # mã rút bài của lượt dựng
    co_hieu_so: bool = False       # có con số lợi ích (effectText/hiệu số)
    neo: str = ""                  # tiêu đề thẻ của mục trong trang hồ sơ vấn đề («Khuyến cáo ITEM-NN»)
    thieu: tuple = ()              # tên các trường bắt buộc dashboard để trống (Nguồn, Thiết kế, Quần thể, …)


@dataclass(frozen=True)
class VanDeKN:
    slug: str                      # ghi chú chủ đề hiện hành
    ten: str                       # tên trang hồ sơ vấn đề (duy nhất trong vault)
    cau_hoi: str = ""
    chuyen_khoa: str = "Chưa xếp chuyên khoa"
    cap_nhat: str = ""             # ISO
    pico: tuple = ()               # (("P", chữ), …)
    ket_luan: tuple = ()           # các câu kết luận theo thứ tự gốc
    nen_lam: tuple = ()
    khong_nen: tuple = ()
    co_do: tuple = ()
    etd: tuple = ()                # ((khoá, chữ), …)
    muc: tuple = ()                # MucKN
    khau_dut: tuple = ()           # nhãn khâu đứt («② Độ chắc chắn», …)
    khau_cho: tuple = ()           # nhãn khâu chờ bác sĩ
    thieu: tuple = ()              # ((nhãn khâu, câu ngắn), …) — chỗ chuỗi chứng cứ còn thiếu (lớp hồ sơ vấn đề đo)
    cau_hoi_mo: tuple = ()         # ((hạng, tiêu đề mục, lý do), …) — khoảng trống của lớp khoảng trống
    so_ban: int = 1


@dataclass(frozen=True)
class DeTaiKN:
    ten: str                       # tên ghi chú đề tài
    tieu_de: str = ""
    khau: str = ""                 # cổng đang mở
    chung: tuple = ()              # ((slug vấn đề, số nguồn chung), …)


@dataclass(frozen=True)
class KetQua:
    than_trang: tuple
    than_kiem: tuple
    canvas_tong: str
    canvas_lap_luan: dict          # {tên vấn đề: chuỗi canvas}
    so_lieu: dict                  # số liệu cho thuộc tính trang (YAML)


# ───────────────────────────── tiện ích chữ ─────────────────────────────
RE_WIKI = re.compile(r"\[\[([^\[\]|\n]+?)(?:\\?\|([^\[\]\n]+))?\]\]")
RE_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")


def _mot_dong(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def _cat(s, toi_da: int) -> str:
    t = _mot_dong(s).replace("**", "")
    return t if len(t) <= toi_da else t[:toi_da - 1].rstrip() + "…"


# Dấu «*» ĐƠN trong dữ liệu (tên alen «HLA-B*58:01», truy vấn «target*») phải thoát, không thì cặp dấu gần nhau thành chữ nghiêng và mất dấu.
RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def _o(s, toi_da: int = 0) -> str:
    """Chữ an toàn trong ô bảng Markdown."""
    t = _cat(s, toi_da) if toi_da else _mot_dong(s)
    return RE_SAO_DON.sub(r"\\*", t.replace("|", "/"))


def ngay(s) -> str:
    m = RE_ISO.match(str(s or ""))
    return "%s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else _mot_dong(s)


def wl(dich: str, chu: str | None = None, bang: bool = False) -> str:
    """Liên kết wiki; trong ô bảng «|» của bí danh phải thoát."""
    if not chu:
        return "[[%s]]" % dich
    return "[[%s%s%s]]" % (dich, "\\|" if bang else "|", chu.replace("[", "(").replace("]", ")").replace("|", "/"))


def dem_chuoi(c: Counter, bang: tuple, sep: str = " · ") -> str:
    """«Áp dụng 3 · Cân nhắc 2» theo thứ tự của `bang` ((mã, chữ ngắn, …), …); bỏ mã đếm 0."""
    return sep.join("%s %d" % (x[1], c[x[0]]) for x in bang if c.get(x[0]))


def _grade(m: MucKN) -> str:
    return m.grade if m.grade in GRADE_TEN else "na"


def _dec(m: MucKN) -> str:
    return m.dec if m.dec in DEC_TEN else ""


def dau_ra(m: MucKN) -> str:
    """Mục đi về đâu: ◻ «cân nhắc / không phân hạng» mà quyết định «Áp dụng ngay» (thường là khuyến cáo hướng dẫn, nhãn thuốc) vẫn
    vào thực hành; còn lại theo trạng thái."""
    if m.trang_thai == "khac":
        return "TH" if m.dec == "apply" else "ETD"
    return DAU_RA.get(m.trang_thai, "ETD")


def ten_so_do(ten: str) -> str:
    """Tên tệp (không đuôi .canvas) sơ đồ lập luận của một vấn đề: «<tên vấn đề> · sơ đồ». Cắt bớt tên vấn đề (không cắt đuôi)
    khi cả tên tệp vượt TRAN_BYTE_TEN byte UTF-8 — tiếng Việt 2–3 byte/ký tự nên 100 ký tự có thể quá 255 byte."""
    goc = ten
    while goc and len((goc + DUOI_SO_DO + ".canvas").encode("utf-8")) > TRAN_BYTE_TEN:
        goc = goc[:-1]
    return goc.rstrip(". ") + DUOI_SO_DO


def duong_lap_luan(thu_muc: str, ten: str) -> str:
    return "%s/%s/%s.canvas" % (thu_muc, THU_MUC_LAP_LUAN, ten_so_do(ten))


def duong_tong(thu_muc: str) -> str:
    return "%s/%s.canvas" % (thu_muc, TEN_TRANG)


def lk_trang(thu_muc: str, ten: str, chu: str | None = None) -> str:
    """Liên kết tới trang của CHÍNH lớp này bằng ĐƯỜNG DẪN (không theo tên): ghi chú riêng của bác sĩ có thể trùng tên (bản dựng tay
    20/12/2026 nằm ở «Ghi chú của tôi») — liên kết theo tên khi đó trỏ mơ hồ."""
    return wl("%s/%s" % (thu_muc, ten), chu or ten)


# ───────────────────────────── canvas ─────────────────────────────
def json_canvas(nodes: list, edges: list) -> str:
    """Chuỗi JSON Canvas ĐÚNG từng byte như Obsidian tự ghi (một dòng/nút, thụt tab, mảng rỗng `[]`, không dòng trống cuối) —
    cùng định dạng `obsidian_ban_do.json_canvas` (chốt test so hai hàm). Kiểu khác bị Obsidian ghi lại khi mở ⇒ manifest coi là
    «sửa tay», cất `.bak` vô ích mỗi lượt."""
    def _mang(ds: list) -> str:
        if not ds:
            return "[]"
        return "[\n\t\t" + ",\n\t\t".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in ds) + "\n\t]"
    return '{\n\t"nodes":%s,\n\t"edges":%s\n}' % (_mang(nodes), _mang(edges))


def _id(*phan) -> str:
    return hashlib.sha1("|".join(map(str, phan)).encode("utf-8")).hexdigest()[:16]


def _tron(dong: str) -> str:
    return RE_WIKI.sub(lambda m: m.group(2) or m.group(1), dong)


def uoc_cao(chu: str, rong: int) -> int:
    """Chiều cao ước lượng của thẻ chữ (đủ để không cắt chữ ở cỡ chữ mặc định)."""
    moi_dong = max(18, int((rong - 40) / 8.4))
    dong = 0.0
    for d in chu.split("\n"):
        p = _tron(d).replace("**", "").lstrip("#> ").strip()
        dong += max(1, -(-len(p) // moi_dong))
        if d.startswith("# "):
            dong += 0.9
        elif d.startswith("## ") or d.startswith("### "):
            dong += 0.5
    return int(36 + dong * 25)


class Canvas:
    def __init__(self, khoa: str, chu=None):
        self.khoa, self.chu, self.nodes, self.edges = khoa, chu, [], []

    def the(self, k: str, x, y, rong: int, chu: str, mau: str = "", cao=None) -> dict:
        n = {"id": _id(self.khoa, k), "type": "text", "text": self.chu(chu) if self.chu else chu, "x": int(x), "y": int(y),
             "width": int(rong), "height": int(cao or uoc_cao(chu, rong))}
        if mau:
            n["color"] = mau
        self.nodes.append(n)
        return n

    def khung(self, k: str, x, y, rong, cao, nhan: str, mau: str = "") -> dict:
        n = {"id": _id(self.khoa, "g", k), "type": "group", "x": int(x), "y": int(y), "width": int(rong), "height": int(cao),
             "label": nhan}
        if mau:
            n["color"] = mau
        self.nodes.append(n)
        return n

    def canh(self, a: dict, b: dict, nhan: str = "", mau: str = "", tu: str = "right", toi: str = "left", mui: bool = True) -> None:
        e = {"id": _id(self.khoa, "e", a["id"], b["id"], nhan), "fromNode": a["id"], "fromSide": tu, "toNode": b["id"], "toSide": toi}
        if not mui:
            e["toEnd"] = "none"
        if nhan:
            e["label"] = nhan
        if mau:
            e["color"] = mau
        self.edges.append(e)

    def van(self) -> str:
        return json_canvas(self.nodes, self.edges)


def xep_cot(the: list, cach: int = 60) -> dict:
    """[(khoá, tâm y mong muốn, cao)] ⇒ {khoá: y}: giữ thứ tự theo tâm mong muốn, đẩy xuống để không chồng nhau."""
    ra, day = {}, None
    for k, tam, cao in sorted(the, key=lambda t: (t[1], str(t[0]))):
        y = tam - cao / 2
        if day is not None and y < day + cach:
            y = day + cach
        ra[k] = y
        day = y + cao
    return ra


# ───────────────────────────── phân tích toàn kho ─────────────────────────────
@dataclass
class PhanTich:
    dung: dict                     # {khoá nguồn: {slug: {mã quyết định}}}
    tang_nguon: dict               # {khoá nguồn: mã tầng} (tầng hay gặp nhất)
    ho_so: dict                    # {khoá nguồn: tên hồ sơ nguồn}
    tieu_de: dict                  # {khoá nguồn: tiêu đề}
    cap: Counter                   # {(slug a, slug b): số nguồn chung}
    doi_nghich: Counter            # … chỉ nghiên cứu gốc, «Áp dụng ngay» ↔ «Chưa đủ thay đổi»
    doi_nghich_vb: Counter         # … văn bản nhiều khuyến cáo (không phải mâu thuẫn)
    lech: set                      # khoá nghiên cứu gốc có quyết định khác nhau giữa các vấn đề
    lang_gieng: dict               # {slug: [(slug khác, số chung, số đối nghịch)]}


def phan_tich(van_de: list) -> PhanTich:
    dung: dict = {}
    dem_tang: dict = {}
    ho_so: dict = {}
    tieu_de: dict = {}
    for v in van_de:
        for m in v.muc:
            if not m.khoa:
                continue
            dung.setdefault(m.khoa, {}).setdefault(v.slug, set()).add(_dec(m))
            dem_tang.setdefault(m.khoa, Counter())[m.tang] += 1
            if m.ho_so and m.khoa not in ho_so:
                ho_so[m.khoa] = m.ho_so
            tieu_de.setdefault(m.khoa, m.tieu_de)
    thu_tu = {k: i for i, (k, _, _) in enumerate(TANG)}
    tang_nguon = {k: sorted(c.items(), key=lambda x: (-x[1], thu_tu.get(x[0], 99)))[0][0] for k, c in dem_tang.items()}
    cap, dn, dnv = Counter(), Counter(), Counter()
    lech = set()
    for k in sorted(dung):
        theo = dung[k]
        ss = sorted(theo)
        goc = tang_nguon[k] in NGHIEN_CUU_GOC
        if goc and len({d for s in ss for d in theo[s]}) > 1 and len(ss) > 1:
            lech.add(k)
        for i in range(len(ss)):
            for j in range(i + 1, len(ss)):
                cap[(ss[i], ss[j])] += 1
                a, b = theo[ss[i]], theo[ss[j]]
                if ("apply" in a and "notyet" in b) or ("notyet" in a and "apply" in b):
                    if tang_nguon[k] in NHIEU_KHUYEN_CAO:
                        dnv[(ss[i], ss[j])] += 1
                    elif goc:
                        dn[(ss[i], ss[j])] += 1
    lg: dict = {v.slug: [] for v in van_de}
    for (a, b), n in cap.items():
        c = dn.get((a, b), 0)
        lg[a].append((b, n, c))
        lg[b].append((a, n, c))
    for s in lg:
        lg[s].sort(key=lambda x: (-x[2], -x[1], x[0]))
    return PhanTich(dung, tang_nguon, ho_so, tieu_de, cap, dn, dnv, lech, lg)


def tong(van_de: list, de_tai: list | None) -> dict:
    muc = [m for v in van_de for m in v.muc]
    return {"van_de": len(van_de), "muc": len(muc), "nguon": len({m.khoa for m in muc if m.khoa}),
            "tang": Counter(m.tang for m in muc), "grade": Counter(_grade(m) for m in muc), "dec": Counter(_dec(m) for m in muc),
            "trang_thai": Counter(m.trang_thai for m in muc), "dau_ra": Counter(dau_ra(m) for m in muc),
            "cau_hoi_mo": sum(len(v.cau_hoi_mo) for v in van_de), "de_tai": None if de_tai is None else len(de_tai),
            "du_lieu_den": max((v.cap_nhat[:10] for v in van_de if RE_ISO.match(v.cap_nhat or "")), default="")}


def chuyen_khoa(van_de: list) -> list:
    c = Counter(v.chuyen_khoa for v in van_de)
    return sorted(c, key=lambda s: (s in CK_CUOI, -c[s], s))


def mau_van_de(v: VanDeKN) -> str:
    """Màu thẻ vấn đề: đỏ nguồn đã rút/quan ngại · cam khâu đứt · vàng chờ bác sĩ · xanh lá liền mạch."""
    if any(m.rut in RUT_CHAN for m in v.muc):
        return "1"
    if v.khau_dut:
        return "2"
    if v.khau_cho:
        return "3"
    return "4"


def _nhan(nhan_tt: dict, k: str) -> tuple:
    return nhan_tt.get(k) or NHAN_TRANG_THAI.get(k) or ("◻", k)


def _dem_tt_chu(c: Counter, nhan_tt: dict) -> str:
    """Như `_dem_tt` nhưng có CHỮ sau biểu tượng («✅ đã đủ rõ để áp dụng 3»): dòng trong danh sách đủ chỗ, người đọc không phải nhớ biểu tượng."""
    ra = []
    for k, _, _ in TRANG_THAI:
        if c.get(k):
            bieu, chu = _nhan(nhan_tt, k)[:2]
            chu = chu.split(" — ")[0]
            ra.append("%s %s %d" % (bieu, chu[:1].lower() + chu[1:], c[k]))
    return " · ".join(ra)


def _dem_tt(c: Counter, nhan_tt: dict, sep: str = " · ") -> str:
    return sep.join("%s %d" % (_nhan(nhan_tt, k)[0], c[k]) for k, _, _ in TRANG_THAI if c.get(k))


# ───────────────────────────── sơ đồ lập luận của một vấn đề ─────────────────────────────
# Bố cục 22/12/2026 (đo trên hình chụp trong Obsidian: mỗi mục một dây ⇒ dây của cột trái xuyên thẻ cột phải; dây ↺ cắt chéo cả sơ đồ;
# hai nhãn cạnh bị thẻ che; dây «tổng hợp» xuyên thẻ cân nhắc). Luật mới: KHÔNG dây nào đi qua thẻ — mục cùng thiết kế + cùng quyết
# định nằm chung một khung, khung nối MỘT dây tới ô quyết định; ↺ đi dưới mọi thẻ; khe giữa hai cột đủ rộng cho nhãn cạnh.
XA, XB, XC = 0, 640, 1400
RONG_THE, CACH = 380, 26
RONG_B, RONG_D, RONG_E, RONG_F, RONG_G = 480, 400, 400, 560, 520
KHE_D, KHE_E, KHE_F, KHE_G = 260, 220, 220, 360


def so_cot(so_muc: int) -> int:
    """Số cột thẻ của khung chứng cứ: vấn đề nhiều mục trải ngang thay vì kéo dài (105 thẻ hai cột từng cao 8.446 px)."""
    return 2 if so_muc <= 12 else 3 if so_muc <= 30 else 4


def the_muc(v: VanDeKN, m: MucKN, pt: PhanTich) -> tuple:
    """(chữ, màu) của thẻ một mục: mã · thiết kế · GRADE, tiêu đề, con số, cờ, liên kết hồ sơ nguồn + thẻ ở hồ sơ vấn đề."""
    L = ["**%s** · %s · GRADE **%s**" % (m.ma, TANG_NGAN.get(m.tang, m.tang), GRADE_TEN[_grade(m)]), _cat(m.tieu_de, 150)]
    co = []
    if m.khoa in pt.lech:
        co.append("⚡ cùng nghiên cứu, quyết định khác ở vấn đề khác")
    if CO_RUT.get(m.rut):
        co.append(CO_RUT[m.rut])
    if co:
        L.append(" · ".join(co))
    lk = [wl(m.ho_so)] if m.ho_so else ["*không có hồ sơ PMID/DOI*"]
    if m.neo:
        lk.append(wl("%s#%s" % (v.ten, m.neo), "chi tiết"))
    L.append(" · ".join(lk))
    return "\n".join(L), ("1" if m.rut in RUT_CHAN else GRADE_MAU[_grade(m)])


def canvas_lap_luan(v: VanDeKN, pt: PhanTich, de_tai: list | None, ten_cua: dict, *, thu_muc: str, ten_de_xuat: str,
                    nhan_tt: dict, chu=None) -> str:
    cv = Canvas(duong_lap_luan(thu_muc, v.ten), chu)
    muc = list(v.muc)
    # A — vấn đề
    khau = (["🟠 còn thiếu ở " + ", ".join(v.khau_dut)] if v.khau_dut else []) + (["🟡 chờ duyệt ở " + ", ".join(v.khau_cho)]
                                                                          if v.khau_cho else [])
    nA = cv.the("A", XA, 0, 440, "\n".join([
        "# " + v.ten,
        "**Chuyên khoa:** %s · **Cập nhật:** %s" % (v.chuyen_khoa, ngay(v.cap_nhat) or "dashboard chưa ghi"),
        "📄 %s · %s" % (wl(v.ten, "Hồ sơ vấn đề"), wl(v.slug, "Hồ sơ chứng cứ đầy đủ")),
        "**Hồ sơ:** " + ("; ".join(khau) if khau else "🟢 đủ các phần hệ kiểm được"),
        "↩ %s · %s" % (wl(duong_tong(thu_muc), "Bản đồ tổng"), lk_trang(thu_muc, TEN_TRANG, "Trang giải thích"))]), "6")
    # B — câu hỏi PICO
    B = ["## ① Câu hỏi lâm sàng (PICO)"]
    if _mot_dong(v.cau_hoi):
        B.append("*%s*" % _cat(v.cau_hoi, 220))
    ten_pico = {"P": "Đối tượng (P)", "I": "Can thiệp (I)", "C": "So sánh (C)", "O": "Kết cục (O)"}
    for k, t in v.pico:
        if _mot_dong(t):
            B.append("- **%s:** %s" % (ten_pico.get(k, k), _cat(t, 260)))
    B.append("*%d mục chứng cứ · %d nguồn có PMID/DOI*" % (len(muc), len({m.khoa for m in muc if m.khoa})))
    # C — chứng cứ: khung thiết kế ⊃ khung quyết định ⊃ thẻ mục
    th_gr = {k: i for i, (k, *_) in enumerate(GRADE)}
    cot_toi_da = so_cot(len(muc))
    rong_trong = cot_toi_da * RONG_THE + (cot_toi_da + 1) * CACH
    rong_tang = rong_trong + 2 * CACH
    y = 0
    nut_muc, nut_tang, khung_dec = {}, [], []
    for tk, _, tten in TANG:
        nhom = [m for m in muc if m.tang == tk]
        if not nhom:
            continue
        yy, trong = y + 60, []
        for d, _, dten, dmau in DEC:
            tv = sorted((m for m in nhom if _dec(m) == d), key=lambda m: (th_gr[_grade(m)], m.so))
            if not tv:
                continue
            y0, o = yy, []
            yy += CACH
            the = [(m,) + the_muc(v, m, pt) for m in tv]
            for i in range(0, len(the), cot_toi_da):
                hang = the[i:i + cot_toi_da]
                cao = max(uoc_cao(t[1], RONG_THE) for t in hang)
                o += [(m, t, mau, XC + 2 * CACH + c * (RONG_THE + CACH), yy, cao) for c, (m, t, mau) in enumerate(hang)]
                yy += cao + CACH
            trong.append((d, dten, dmau, y0, yy - y0, o))
            yy += 60
        cao_k = yy - 60 + CACH - y
        nut_tang.append(cv.khung(tk, XC, y, rong_tang, cao_k, "② %s · %d mục" % (tten, len(nhom))))
        for d, dten, dmau, y0, cao, o in trong:           # khung trước, thẻ sau: thứ tự mảng = lớp dưới → lớp trên (JSON Canvas 1.0)
            khung_dec.append((d, cv.khung(tk + "|" + d, XC + CACH, y0, rong_trong, cao, "%s · %d mục" % (dten, len(o)), dmau)))
            for m, t, mau, x, yo, c in o:
                nut_muc[m.so] = cv.the("muc%d" % m.so, x, yo, RONG_THE, t, mau, cao=c)
        y += cao_k + 90
    XD = XC + rong_tang + KHE_D
    XE = XD + RONG_D + KHE_E
    XF = XE + RONG_E + KHE_F
    XG = XF + RONG_F + KHE_G
    cao_tong = max(y - 90, 600)
    nB = cv.the("B", XB, max(0, cao_tong / 2 - 200), RONG_B, "\n".join(B), "6")
    cv.canh(nA, nB, "① đặt câu hỏi")
    for i, g in enumerate(nut_tang):
        cv.canh(nB, g, "② tìm chứng cứ" if i == 0 else "")
    # D — quyết định
    the_d = []
    for d, _, dten, _ in DEC:
        tv = [m for m in muc if _dec(m) == d]
        if not tv:
            continue
        tam = sum(nut_muc[m.so]["y"] + nut_muc[m.so]["height"] / 2 for m in tv) / len(tv)
        t = "\n".join(["## ④ %s — %d mục" % (dten, len(tv)),
                       "**GRADE:** " + dem_chuoi(Counter(_grade(m) for m in tv), GRADE),
                       "**Thiết kế:** " + dem_chuoi(Counter(m.tang for m in tv), TANG)])
        the_d.append((d, tam, uoc_cao(t, RONG_D), t, tv))
    vt = xep_cot([(d, tam, cao) for d, tam, cao, _, _ in the_d])
    nut_d = {}
    for d, _, cao, t, tv in the_d:
        nut_d[d] = cv.the("dec" + (d or "chua"), XD, vt[d], RONG_D, t, DEC_MAU[d], cao=cao)
        for dk, k in khung_dec:
            if dk == d:
                cv.canh(k, nut_d[d], "", DEC_MAU[d])
    # E — trạng thái tri thức
    the_e = []
    for sk, mau, _ in TRANG_THAI:
        tv = [m for m in muc if m.trang_thai == sk]
        if not tv:
            continue
        tam = sum(nut_d[_dec(m)]["y"] + nut_d[_dec(m)]["height"] / 2 for m in tv) / len(tv)
        bt, nh = _nhan(nhan_tt, sk)
        t = "\n".join(["## ⑤ %s %s — %d" % (bt, nh, len(tv)),
                       "Mục: " + ", ".join(m.ma.replace("ITEM-", "") for m in sorted(tv, key=lambda m: m.so))])
        the_e.append((sk, tam, uoc_cao(t, RONG_E), t, tv, mau))
    vt = xep_cot([(k, tam, cao) for k, tam, cao, _, _, _ in the_e])
    nut_e, ra_e = {}, {}
    for sk, _, cao, t, tv, mau in the_e:
        nut_e[sk] = cv.the("tt" + sk, XE, vt[sk], RONG_E, t, mau, cao=cao)
        ra_e[sk] = sorted({dau_ra(m) for m in tv})
        for d, n in sorted(Counter(_dec(m) for m in tv).items()):
            cv.canh(nut_d[d], nut_e[sk], str(n))
    # F — thực hành · cân nhắc (EtD) · câu hỏi mở · kết luận
    the_f = []

    def tam_cua(dau: str):
        ns = [nut_e[k] for k in nut_e if dau in ra_e[k]]
        return sum(n["y"] + n["height"] / 2 for n in ns) / len(ns) if ns else None
    th = ["## ⑥ Thực hành hôm nay"]
    for nhan, ds in (("Nên làm", v.nen_lam), ("Không nên / giới hạn", v.khong_nen), ("Cờ đỏ / chuyển tuyến", v.co_do)):
        if ds:
            th.append("**%s**" % nhan)
            th += ["- " + _cat(x, 200) for x in ds]
    if len(th) > 1:
        tam = tam_cua("TH")
        the_f.append(("TH", 0 if tam is None else tam, "\n".join(th), "4"))
    etd = dict(v.etd)
    E = ["## ⑥ Cân nhắc lợi – hại (EtD)"] + ["**%s:** %s" % (nh, _cat(etd[k], 260)) for k, nh in ETD_CHON if _mot_dong(etd.get(k))]
    if len(E) > 1 or tam_cua("ETD") is not None:
        if len(E) == 1:
            E.append("*Dashboard chưa có khung cân nhắc lợi – hại; các mục ◻ cân nhắc theo bối cảnh người bệnh.*")
        tam = tam_cua("ETD")
        the_f.append(("ETD", cao_tong / 2 if tam is None else tam, "\n".join(E), ""))
    if v.cau_hoi_mo or tam_cua("MO") is not None:
        M = ["## ⑥ Chỗ chứng cứ chưa chắc (%d)" % len(v.cau_hoi_mo)]
        for hang, td, ly_do in v.cau_hoi_mo[:12]:
            M.append("- **#%s** %s — *%s*" % (hang, _cat(td, 150), _cat(ly_do, 70)))
        if len(v.cau_hoi_mo) > 12:
            M.append("- … và %d câu hỏi nữa (xem hồ sơ vấn đề)" % (len(v.cau_hoi_mo) - 12))
        if not v.cau_hoi_mo:
            M.append("*Chưa có câu hỏi nào được xếp thứ tự cho vấn đề này; xem các thẻ mang dấu ⚖/⛔/🔴.*")
        tam = tam_cua("MO")
        the_f.append(("MO", cao_tong if tam is None else tam, "\n".join(M), "6"))
    if v.ket_luan:
        K = ["## Kết luận thực hành (tổng hợp)"] + ["%d. %s" % (i + 1, _cat(x, 230)) for i, x in enumerate(v.ket_luan[:8])]
        if len(v.ket_luan) > 8:
            K.append("*… và %d câu nữa ở hồ sơ vấn đề.*" % (len(v.ket_luan) - 8))
        neo_y = min((t[1] for t in the_f if t[0] in ("TH", "ETD")), default=0)
        the_f.append(("KL", neo_y - 400, "\n".join(K), "6"))
    # thứ tự đọc cố định Kết luận → Thực hành → Cân nhắc → Câu hỏi mở: thẻ khác không chen vào giữa dây «tổng hợp»
    the_f.sort(key=lambda t: ("KL", "TH", "ETD", "MO").index(t[0]))
    for i in range(1, len(the_f)):
        k, tam, t, mau = the_f[i]
        the_f[i] = (k, max(tam, the_f[i - 1][1] + 1), t, mau)
    vt = xep_cot([(k, tam, uoc_cao(t, RONG_F)) for k, tam, t, _ in the_f])
    nut_f = {k: cv.the("F" + k, XF, vt[k], RONG_F, t, mau) for k, _, t, mau in the_f}
    for sk in nut_e:
        for dau in ra_e[sk]:
            if dau in nut_f:
                cv.canh(nut_e[sk], nut_f[dau])
            elif dau == "TH" and "KL" in nut_f:
                cv.canh(nut_e[sk], nut_f["KL"])
    if "KL" in nut_f:
        ke = min((k for k in ("TH", "ETD") if k in nut_f), key=lambda k: nut_f[k]["y"], default=None)   # thẻ nằm ngay dưới kết luận
        for k in ("TH", "ETD"):
            if k in nut_f:
                cv.canh(nut_f[k], nut_f["KL"], "tổng hợp" if k == ke else "", tu="top" if k == ke else "right",
                        toi="bottom" if k == ke else "right")
    # G — nghiên cứu & cập nhật ↺ · N — vấn đề nối chung nguồn
    G = ["## ⑦ Nghiên cứu & cập nhật ↺"]
    if v.thieu:
        G.append("**Hồ sơ của vấn đề còn thiếu:**")
        G += ["- %s: %s" % (k, _cat(t, 160)) for k, t in v.thieu]
    if de_tai is None:
        G.append("- ⚪ Lớp nghiên cứu không đo được ở lượt này — chưa nêu được đề tài chung nguồn.")
    else:
        for d in de_tai:
            n = dict(d.chung).get(v.slug, 0)
            if n:
                G.append("- 🔬 Đề tài %s (cổng %s) — %d nguồn chung" % (wl(d.ten), d.khau or "?", n))
    if ten_de_xuat:
        G.append("- Hàng đề xuất nghiên cứu toàn kho: " + wl(ten_de_xuat))
    G.append("- Bản nối tiếp & thay đổi: %s%s" % (wl("Cập nhật nối tiếp"), (" · %d bản trước của chủ đề" % (v.so_ban - 1))
                                                    if v.so_ban > 1 else ""))
    gy = nut_f["MO"]["y"] if "MO" in nut_f else cao_tong / 2
    N = ["## 🔗 Vấn đề nối chung nguồn chứng cứ", "*Chung nguồn ≠ chung kết luận — đọc cạnh nhau để không sót khuyến cáo.*"]
    lg = pt.lang_gieng.get(v.slug, [])
    for s, n, c in lg[:14]:
        if s in ten_cua:
            N.append("- %s — %d nguồn chung%s · %s" % (wl(duong_lap_luan(thu_muc, ten_cua[s]), _cat(ten_cua[s], 70)), n,
                                                        (" · **⚡ %d đối nghịch**" % c) if c else "", wl(ten_cua[s], "hồ sơ")))
    if len(lg) > 14:
        N.append("- … và %d vấn đề nữa" % (len(lg) - 14))
    if not lg:
        N.append("- (chưa có vấn đề hiện hành nào dùng chung nguồn)")
    nN = cv.the("N", XA, nA["y"] + nA["height"] + 100, 440, "\n".join(N), "6")
    cv.the("chu_giai", XA, nN["y"] + nN["height"] + 40, 440, "\n".join([
        "**Cách đọc** (trái → phải)",
        "① Câu hỏi → ② Chứng cứ theo thiết kế → ③ Thẩm định (màu thẻ = GRADE) → ④ Quyết định → ⑤ Trạng thái tri thức → "
        "⑥ Thực hành | Cân nhắc | Câu hỏi mở → ⑦ Nghiên cứu & cập nhật ↺",
        "Mỗi khung gom các mục cùng thiết kế và cùng quyết định; dây từ khung tới đúng ô quyết định ④.",
        "Màu thẻ: xanh lá Cao · xanh ngọc Trung bình · vàng Thấp · cam Rất thấp · không màu = Không phân hạng (không có nghĩa là yếu) "
        "· đỏ = nguồn đã rút/có quan ngại.",
        "*Sơ đồ chỉ sắp lại dữ liệu đã qua cổng — không đổi quyết định hay GRADE. %s.*" % CUNG_CO_KIEM_CHUNG]))
    nG = cv.the("G", XG, gy, RONG_G, "\n".join(G), "6")
    if "MO" in nut_f:
        cv.canh(nut_f["MO"], nG, "câu hỏi → nghiên cứu")
    # ↺ đi DƯỚI mọi thẻ: G ↓ thẻ cập nhật ← … ← thẻ quay lại ↑ B (mỗi đoạn thẳng đứng hoặc nằm ngang, không cắt thẻ nào)
    day = max(n["y"] + n["height"] for n in cv.nodes) + 140
    nM = cv.the("vong_moi", XG, day, RONG_G, "**↺ Có chứng cứ mới**\nBản nối tiếp thay bản này; quyết định và GRADE đi theo bản mới.", "6",
                cao=130)
    nQ = cv.the("vong_ve", XB, day, RONG_B, "**↺ Quay lại ①**\nĐặt lại câu hỏi trên chứng cứ của bản nối tiếp.", "6", cao=130)
    cv.canh(nG, nM, "", tu="bottom", toi="top")
    cv.canh(nM, nQ, "↺ chứng cứ mới → bản nối tiếp", tu="left", toi="right")
    cv.canh(nQ, nB, "", tu="top", toi="bottom")
    cv.canh(nA, nN, "chung nguồn", tu="bottom", toi="top")
    return cv.van()


# ───────────────────────────── bản đồ tổng ─────────────────────────────
def canvas_tong(van_de: list, pt: PhanTich, de_tai: list | None, so: dict, *, thu_muc: str, nhan_tt: dict, chu=None) -> tuple:
    """(chuỗi canvas, số cạnh vấn đề–vấn đề đủ ngưỡng, số đã vẽ)."""
    cv = Canvas(duong_tong(thu_muc), chu)
    nH = cv.the("dau", 0, 0, 900, "\n".join([
        "# " + TEN_TRANG,
        "*Dữ liệu đến %s · sinh tự động từ dashboard đã qua cổng · %s*" % (ngay(so["du_lieu_den"]) or "không rõ", CUNG_CO_KIEM_CHUNG),
        "",
        "**Mỗi thẻ là một vấn đề lâm sàng** — bấm «🗺 Sơ đồ lập luận» để thấy từng mục chứng cứ nối tới quyết định.",
        "**Màu thẻ:** xanh lá = hồ sơ đủ các phần hệ kiểm được · vàng = chờ bác sĩ duyệt · cam = hồ sơ còn thiếu phần nào đó · đỏ = có nguồn đã rút/quan ngại.",
        "**Cạnh** = dùng chung nguồn chứng cứ (số = số nguồn chung): đỏ = đối nghịch trên cùng **nghiên cứu gốc** (một bên «Áp dụng "
        "ngay», bên kia «Chưa đủ thay đổi») · tím = cầu nối khác chuyên khoa · xám = cùng chuyên khoa. Hai vấn đề trích hai khuyến "
        "cáo khác nhau của cùng một hướng dẫn **không** tính là đối nghịch.",
        "",
        "📖 %s · 🔎 %s" % (lk_trang(thu_muc, TEN_TRANG, "Trang giải thích logic"), lk_trang(thu_muc, TEN_KIEM))]), "6")
    xich = [("① Câu hỏi", "%d vấn đề lâm sàng · mỗi vấn đề một câu hỏi PICO hiện hành" % so["van_de"]),
            ("② Chứng cứ", "%d mục · %d nguồn PMID/DOI\n%s" % (so["muc"], so["nguon"], dem_chuoi(so["tang"], TANG))),
            ("③ Thẩm định (GRADE)", dem_chuoi(so["grade"], GRADE)),
            ("④ Quyết định", dem_chuoi(so["dec"], DEC)),
            ("⑤ Trạng thái tri thức", _dem_tt(so["trang_thai"], nhan_tt, "\n")),
            ("⑥ Thực hành | Chỗ chưa chắc", "Vào thực hành: %d mục\nCân nhắc theo bối cảnh: %d\nChưa chắc (⚖ ⛔ 🔴): %d" % (
                so["dau_ra"]["TH"], so["dau_ra"]["ETD"], so["dau_ra"]["MO"])),
            ("⑦ Nghiên cứu & cập nhật", "%s · %d câu hỏi xếp hạng ưu tiên\n↺ chứng cứ mới → bản nối tiếp" % (
                ("%d đề tài" % so["de_tai"]) if so["de_tai"] is not None else "⚪ đề tài chưa đo được", so["cau_hoi_mo"]))]
    truoc, dau, x = None, None, 980
    for i, (nh, t) in enumerate(xich):
        n = cv.the("xich%d" % i, x, 0, 300, "## %s\n%s" % (nh, t), "6" if i in (0, 6) else "")
        if truoc is not None:
            cv.canh(truoc, n)
        dau = dau or n
        truoc, x = n, x + 360
    cv.canh(truoc, dau, "↺ câu hỏi mới", tu="bottom", toi="bottom")
    cau_noi = sorted(pt.dung.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:14]
    Bn = ["## Nguồn cầu nối (dùng ở nhiều vấn đề nhất)"]
    for k, theo in cau_noi:
        Bn.append("- %s — %d vấn đề · %s%s" % (wl(pt.ho_so[k]) if k in pt.ho_so else k, len(theo),
                                                dem_chuoi(Counter(d for s in theo.values() for d in s), DEC), " · ⚡" if k in pt.lech else ""))
    nBr = cv.the("cau_noi", x, 0, 560, "\n".join(Bn), "5")
    ten_cua = {v.slug: v.ten for v in van_de}
    nut_dt, ry, rx = {}, 0, x + 620
    if de_tai is None:
        cv.the("de_tai_chua_do", rx, 0, 560, "## 🔬 Đề tài nghiên cứu\n⚪ Lớp nghiên cứu không đo được ở lượt này.", "6")
    for d in de_tai or []:
        lq = sorted(((s, n) for s, n in d.chung if s in ten_cua), key=lambda t: (-t[1], t[0]))
        t = "## 🔬 %s\n%sCổng đang mở: **%s** · %s" % (d.ten, ("*%s*\n" % _cat(d.tieu_de, 160)) if d.tieu_de else "", d.khau or "?",
                                                        wl(d.ten, "Hồ sơ đề tài"))
        t += ("\n**Vấn đề chung nguồn:** " + " · ".join("%s (%d)" % (wl(duong_lap_luan(thu_muc, ten_cua[s]), _cat(ten_cua[s], 40)), n)
                                                       for s, n in lq)) if lq else "\n*Chưa có vấn đề hiện hành nào chung nguồn.*"
        nut_dt[d.ten] = cv.the("dt" + d.ten, rx, ry, 560, t, "6")
        ry += nut_dt[d.ten]["height"] + 40
    tren = max(nH["height"], nBr["y"] + nBr["height"], ry) + 160
    RONG, GIUA, MOI_HANG = 440, 30, 4
    RONG_K = MOI_HANG * RONG + (MOI_HANG + 1) * GIUA
    nut_v = {}
    cot_y = [tren, tren, tren]
    for s in chuyen_khoa(van_de):
        tv = sorted((v for v in van_de if v.chuyen_khoa == s), key=lambda v: (-len(v.muc), v.ten))
        cot = cot_y.index(min(cot_y))
        gx, gy = cot * (RONG_K + 160), cot_y[cot]
        the = []
        for v in tv:
            ctt = Counter(m.trang_thai for m in v.muc)
            them = (["❓ %d câu hỏi mở" % len(v.cau_hoi_mo)] if v.cau_hoi_mo else []) + \
                   (["⚡ %d nguồn lệch" % len({m.khoa for m in v.muc if m.khoa in pt.lech})]
                    if any(m.khoa in pt.lech for m in v.muc) else []) + \
                   (["⛔ %d nguồn đã rút/quan ngại" % sum(1 for m in v.muc if m.rut in RUT_CHAN)]
                    if any(m.rut in RUT_CHAN for m in v.muc) else []) + \
                   (["🔬 có đề tài"] if any(dict(d.chung).get(v.slug) for d in de_tai or []) else [])
            t = "\n".join(x for x in [
                "### " + wl(v.ten),
                "🗺 %s · 📄 %s" % (wl(duong_lap_luan(thu_muc, v.ten), "Sơ đồ lập luận"), wl(v.slug, "Hồ sơ chứng cứ")),
                "② %d mục: %s" % (len(v.muc), dem_chuoi(Counter(m.tang for m in v.muc), TANG)),
                "③ " + dem_chuoi(Counter(_grade(m) for m in v.muc), GRADE),
                "④ " + dem_chuoi(Counter(_dec(m) for m in v.muc), DEC),
                "⑤ " + _dem_tt(ctt, nhan_tt),
                ("⑥ " + " · ".join(them)) if them else "",
                ("Chuỗi đứt: " + ", ".join(v.khau_dut)) if v.khau_dut else ""] if x.strip(" ②③④⑤"))
            the.append((v, t))
        yy = gy + 50
        for i in range(0, len(the), MOI_HANG):
            hang = the[i:i + MOI_HANG]
            cao = max(uoc_cao(t, RONG) for _, t in hang)
            for c, (v, t) in enumerate(hang):
                nut_v[v.slug] = cv.the("v" + v.slug, gx + GIUA + c * (RONG + GIUA), yy, RONG, t, mau_van_de(v), cao=cao)
            yy += cao + GIUA
        cao_k = yy - gy + 20
        cv.khung("ck" + s, gx, gy, RONG_K, cao_k, "%s · %d vấn đề" % (s, len(tv)))
        cot_y[cot] = gy + cao_k + 180
    ck_cua = {v.slug: v.chuyen_khoa for v in van_de}
    ung = []
    for (a, b), n in sorted(pt.cap.items()):
        c = pt.doi_nghich.get((a, b), 0)
        khac = ck_cua[a] != ck_cua[b]
        if c or (khac and n >= NGUONG_CANH_KHAC_CK) or (not khac and n >= NGUONG_CANH_CUNG_CK):
            ung.append((a, b, n, c, khac))
    ung.sort(key=lambda e: (-e[3], -e[2], e[0], e[1]))
    for a, b, n, c, khac in ung[:TRAN_CANH]:
        cv.canh(nut_v[a], nut_v[b], ("⚡ %d đối nghịch · %d chung" % (c, n)) if c else "%d chung" % n, "1" if c else ("6" if khac else ""),
                mui=False)
    for d in de_tai or []:
        for s, n in sorted(d.chung):
            if n >= NGUONG_DE_TAI and s in nut_v:
                cv.canh(nut_v[s], nut_dt[d.ten], "%d nguồn chung với đề tài" % n, "6", tu="top", toi="left")
    return cv.van(), len(ung), min(len(ung), TRAN_CANH)


# ───────────────────────────── trang giải thích ─────────────────────────────
def than_trang(van_de: list, pt: PhanTich, de_tai: list | None, so: dict, *, thu_muc: str, nhan_tt: dict, so_canh: tuple) -> list:
    ten_cua = {v.slug: v.ten for v in van_de}
    tt = [(k,) + _nhan(nhan_tt, k) for k, _, _ in TRANG_THAI]
    L = ["# " + TEN_TRANG, "",
         "> **%s.** Bản đồ này **sắp lại** dữ liệu đã qua cổng liêm chính theo chuỗi lập luận của y học dựa trên chứng cứ. Nó không đổi "
         "quyết định, không đổi mức GRADE và không phải chứng cứ mới; muốn sửa nội dung thì sửa ở dashboard nguồn — vault tự sinh lại."
         % CUNG_CO_KIEM_CHUNG, "",
         "**Mở:** 🗺 %s · 🔎 %s · dữ liệu đến %s" % (wl(duong_tong(thu_muc), "Bản đồ tổng (canvas)"), lk_trang(thu_muc, TEN_KIEM),
                                                     so["du_lieu_den"] or "không rõ"), ""]
    L += ["## 1. Logic của bản đồ", "",
          "Mỗi vấn đề lâm sàng được trình bày thành **một chuỗi suy luận khép kín**: từ câu hỏi, qua chứng cứ và thẩm định, tới quyết "
          "định, rồi trở lại nghiên cứu. Mỗi mắt xích có liên kết về hồ sơ gốc, nên lần ngược được từ một khuyến cáo về đúng nguồn đã "
          "sinh ra nó.", "",
          "```mermaid", "flowchart LR",
          '  A["① Câu hỏi<br/>%d vấn đề · PICO"]' % so["van_de"],
          '  B["② Chứng cứ<br/>%d mục · %d nguồn"]' % (so["muc"], so["nguon"]),
          '  C["③ Thẩm định<br/>GRADE: %s"]' % dem_chuoi(so["grade"], GRADE),
          '  D["④ Quyết định<br/>%s"]' % dem_chuoi(so["dec"], DEC),
          '  E["⑤ Trạng thái tri thức<br/>%s"]' % _dem_tt(so["trang_thai"], nhan_tt),
          '  F1["⑥ Thực hành<br/>%d mục"]' % so["dau_ra"]["TH"],
          '  F2["⑥ Cân nhắc theo bối cảnh<br/>%d mục"]' % so["dau_ra"]["ETD"],
          '  F3["⑥ Câu hỏi mở<br/>%d mục"]' % so["dau_ra"]["MO"],
          '  G["⑦ Nghiên cứu và cập nhật<br/>%s · bản nối tiếp"]' % (("%d đề tài" % so["de_tai"]) if so["de_tai"] is not None
                                                                  else "đề tài chưa đo được"),
          "  A --> B --> C --> D --> E", "  E --> F1", "  E --> F2", "  E --> F3 --> G", "  G -. chứng cứ mới .-> A",
          "  classDef q fill:#d1c4e9,stroke:#4527a0,color:#111", "  classDef ok fill:#a5d6a7,stroke:#1b5e20,color:#111",
          "  classDef mid fill:#eceff1,stroke:#607d8b,color:#111", "  classDef gap fill:#fff59d,stroke:#f57f17,color:#111",
          "  class A,G q", "  class F1 ok", "  class B,C,D,E,F2 mid", "  class F3 gap", "```", ""]
    L += ["| Mắt xích | Nguyên tắc khoa học | Trên sơ đồ lập luận | Dữ liệu |", "|---|---|---|---|",
          "| ① Câu hỏi | Câu hỏi PICO xác định quần thể, can thiệp, so sánh, kết cục — chứng cứ chỉ có nghĩa khi trả lời đúng câu hỏi "
          "| Thẻ tím bên trái | Câu hỏi và PICO của dashboard |",
          "| ② Chứng cứ | Xếp theo thiết kế: hướng dẫn, đồng thuận → tổng quan hệ thống, phân tích gộp → RCT → quan sát → nhãn thuốc → "
          "khác | Mỗi khung = một tầng thiết kế; mỗi thẻ = một mục ITEM | «Thiết kế» của từng mục |",
          "| ③ Thẩm định | Mức chắc chắn theo GRADE do dashboard ghi; «Không phân hạng» **không** có nghĩa là yếu (thường là khuyến cáo, "
          "nhãn thuốc không chấm GRADE) | Màu thẻ và màu cạnh | «GRADE» của từng mục |",
          "| ④ Quyết định | Quyết định của dashboard đã qua cổng | Mỗi mục có một cạnh tới đúng ô quyết định | «Quyết định» của từng mục |",
          "| ⑤ Trạng thái tri thức | Ghép quyết định với độ chắc chắn để biết điều gì đã rõ, điều gì còn bất định | Ô trạng thái liệt kê "
          "mã mục | Phân loại của trang «Bản đồ vấn đề và khoảng trống» (cùng luật) |",
          "| ⑥ Thực hành, chỗ chưa chắc | Chỉ điều đã rõ mới vào thực hành; điều bất định thành câu hỏi nghiên cứu; phần còn lại cân nhắc "
          "theo khung lợi – hại (EtD) | Thẻ «Thực hành hôm nay», «Cân nhắc lợi – hại», «Chỗ chứng cứ chưa chắc» | Trang vấn đề mục 1, 7, 8 |",
          "| ⑦ Nghiên cứu và cập nhật | Câu hỏi mở → đề tài → chứng cứ mới → bản nối tiếp của chủ đề (vòng EBM khép kín) | Thẻ tím bên "
          "phải, cạnh quay về câu hỏi | Câu hỏi chưa chắc, đề tài G0–G10, bản nối tiếp |", "",
          "**Đọc tiếp ở trang vấn đề:** ③ độ chắc chắn ở mục 4 · ④ quyết định của từng khuyến cáo ở mục 5 · ⑥ thực hành ở mục 1, "
          "chỗ chưa chắc ở mục 7.", ""]
    L += ["## 2. Cách đọc màu và ký hiệu", "", "| Ký hiệu | Nghĩa |", "|---|---|",
          "| Thẻ mục xanh lá / xanh ngọc / vàng / cam / không màu | GRADE Cao / Trung bình / Thấp / Rất thấp / Không phân hạng |",
          "| Thẻ mục đỏ | Nguồn đã rút hoặc có quan ngại |"]
    L += ["| %s | %s |" % (bt, _o(nh)) for _, bt, nh in tt]
    L += ["| ⚡ | Cùng một **nghiên cứu gốc** (tổng quan hệ thống, RCT, quan sát) nhưng vấn đề hiện hành khác ghi quyết định khác — đọc "
          "cạnh nhau. Không gắn cho hướng dẫn, đồng thuận, nhãn thuốc vì một văn bản chứa nhiều khuyến cáo khác nhau |",
          "| Cạnh đỏ trên bản đồ tổng | Đối nghịch: cùng nghiên cứu gốc, một vấn đề «Áp dụng ngay», vấn đề kia «Chưa đủ thay đổi» |",
          "| Cạnh tím trên bản đồ tổng | Cầu nối giữa hai chuyên khoa (≥ %d nguồn chung) |" % NGUONG_CANH_KHAC_CK,
          "| Thẻ vấn đề xanh lá / vàng / cam / đỏ | Hồ sơ đủ / chờ bác sĩ duyệt / còn thiếu / có nguồn đã rút |", ""]
    L += ["## 3. Toàn kho theo chuyên khoa", "",
          "| Chuyên khoa | Vấn đề | Khuyến cáo | Câu hỏi chưa chắc | Hồ sơ còn thiếu |", "|---|---|---|---|---|"]
    hai = ["", "Số khuyến cáo theo trạng thái (ký hiệu ở mục 2):", "",          # mười hai cột trong một bảng rộng hơn khổ đọc ⇒ hai bảng
           "| Chuyên khoa | %s |" % " | ".join(bt for _, bt, _ in tt), "|---|%s" % ("---|" * len(tt))]
    for s in chuyen_khoa(van_de):
        tv = [v for v in van_de if v.chuyen_khoa == s]
        c = Counter(m.trang_thai for v in tv for m in v.muc)
        L.append("| %s | %d | %d | %d | %d |" % (_o(s), len(tv), sum(len(v.muc) for v in tv), sum(len(v.cau_hoi_mo) for v in tv),
                                                 sum(1 for v in tv if v.khau_dut)))
        hai.append("| %s | %s |" % (_o(s), " | ".join(str(c.get(k, 0)) for k, *_ in tt)))
    # Mỗi vấn đề là một THẺ (tên, rồi từng dòng có nhãn), không phải một hàng bảy cột: chữ dài trong cột hẹp gãy vụn (bác sĩ 23/12/2026)
    L += hai + ["", "## 4. Từng vấn đề → sơ đồ lập luận", "", "Con số đứng sau mỗi nhãn là số khuyến cáo của vấn đề.", ""]
    for s in chuyen_khoa(van_de):
        tv = sorted((v for v in van_de if v.chuyen_khoa == s), key=lambda v: v.ten)
        L += ["### %s (%d)" % (_o(s), len(tv)), ""]
        for v in tv:
            lg = pt.lang_gieng.get(v.slug) or []
            nb = lg[0] if lg and lg[0][0] in ten_cua else None
            L += ["- **%s** · %s" % (wl(v.ten), wl(duong_lap_luan(thu_muc, v.ten), "sơ đồ lập luận")),
                  "    - Thiết kế: " + (dem_chuoi(Counter(m.tang for m in v.muc), TANG) or "chưa có khuyến cáo"),
                  "    - Mức chắc chắn (GRADE): " + (dem_chuoi(Counter(_grade(m) for m in v.muc), GRADE) or "—"),
                  "    - Quyết định: " + (dem_chuoi(Counter(_dec(m) for m in v.muc), DEC) or "—"),
                  "    - Trạng thái: " + (_dem_tt_chu(Counter(m.trang_thai for m in v.muc), nhan_tt) or "—")]
            if nb:
                L.append("    - Nối nhiều nhất với: %s — %d nguồn chung%s" % (
                    wl(duong_lap_luan(thu_muc, ten_cua[nb[0]]), _cat(ten_cua[nb[0]], 80)), nb[1],
                    ", %d nguồn ⚡ quyết định khác nhau" % nb[2] if nb[2] else ""))
        L.append("")
    L += ["## 5. Nguồn cầu nối", "",
          "Nguồn được nhiều vấn đề hiện hành cùng dựa vào là «xương sống» của kho: nguồn đó đổi (bản mới, rút bài) thì mọi vấn đề nối với "
          "nó cần xem lại.", ""]
    for i, (k, theo) in enumerate(sorted(pt.dung.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:TOP_CAU_NOI], 1):
        L += ["%d. %s%s — %s" % (i, wl(pt.ho_so[k]) if k in pt.ho_so else _o(k), " ⚡" if k in pt.lech else "", _o(pt.tieu_de.get(k), 160) or "chưa có tiêu đề"),
              "    - %d vấn đề dùng · %s · quyết định: %s" % (
                  len(theo), TANG_TEN.get(pt.tang_nguon.get(k), "Thiết kế chưa rõ"), dem_chuoi(Counter(d for s in theo.values() for d in s), DEC) or "—")]
    L += ["", "## 6. Giới hạn", "",
          "- Chỉ dùng **bản hiện hành** của mỗi chủ đề; bản cũ không tính vào cạnh nối hay đối nghịch.",
          "- Tầng thiết kế theo chữ «Thiết kế» của dashboard (cùng luật với hồ sơ vấn đề); mục ghi tự do có thể xếp sai tầng — tầng chỉ "
          "để sắp xếp, không đổi GRADE.",
          "- Cạnh trên bản đồ tổng: mọi cặp đối nghịch, cặp khác chuyên khoa có ≥ %d nguồn chung, cặp cùng chuyên khoa có ≥ %d nguồn chung "
          "(tối đa %d cạnh; lượt này đủ ngưỡng %d, đã vẽ %d)." % (NGUONG_CANH_KHAC_CK, NGUONG_CANH_CUNG_CK, TRAN_CANH, so_canh[0], so_canh[1]),
          "- Trang và các canvas do hệ sinh: sửa tay sẽ bị ghi đè (bản sửa cất ở `_ban-sua-tay/`). Ghi chú riêng đặt trong «Ghi chú của "
          "tôi».", ""]
    return L


# ───────────────────────────── trang kiểm tra logic ─────────────────────────────
def _khoi(tieu_de: str, dong: list) -> list:
    ra = ["> [!note]- %s (%d)" % (tieu_de, len(dong))]
    ra += ["> - " + d for d in dong[:TRAN_DS]]
    if len(dong) > TRAN_DS:
        ra.append("> - … và %d dòng nữa" % (len(dong) - TRAN_DS))
    return ra + [""]


def _pt(a: int, b: int) -> str:
    return ("%.1f" % (100.0 * a / b)).replace(".", ",").removesuffix(",0") + "%" if b else "—"


NHAN_RUT = {"da-rut": "đã rút", "quan-ngai": "có quan ngại", "rut-va-thay": "đã rút và đăng lại bản sửa", "da-kiem-con-han": "đã kiểm, còn hạn",
            "rut-da-xem-xet": "cờ rút bài đã được bác sĩ xem xét", "chua-kiem-rut-bai": "chưa kiểm", "chua-do": "chưa đo"}


def than_kiem(van_de: list, pt: PhanTich, *, thu_muc: str) -> tuple:
    """(dòng trang, số đo) — phép ĐO nhất quán để bác sĩ xem; không phải phán quyết rằng dashboard sai."""
    ten_cua = {v.slug: v.ten for v in van_de}
    cap = [(v, m) for v in van_de for m in v.muc]
    N = len(cap)

    def lk(v):
        return wl(duong_lap_luan(thu_muc, v.ten), _cat(v.ten, 55))

    def dm(vm):
        v, m = vm
        return "%s · %s · %s · %s — %s" % (lk(v), m.ma, TANG_NGAN.get(m.tang, m.tang), GRADE_TEN[_grade(m)], _cat(m.tieu_de, 110))
    b1 = [(v, m) for v, m in cap if m.dec == "apply" and m.grade in ("low", "vlow")]
    b2 = [(v, m) for v, m in cap if m.dec == "notyet" and m.grade in ("high", "mod")]
    b3 = sorted(pt.doi_nghich.items(), key=lambda kv: (-kv[1], kv[0]))
    b3b = sorted(pt.doi_nghich_vb.items(), key=lambda kv: (-kv[1], kv[0]))
    vb_lech = sorted(k for k, theo in pt.dung.items() if pt.tang_nguon[k] in NHIEU_KHUYEN_CAO and len(theo) > 1
                     and len({d for s in theo.values() for d in s}) > 1)
    b4 = sorted(pt.lech)
    b5 = [(v, m) for v, m in cap if m.tang in NGHIEN_CUU_GOC and _grade(m) == "na" and m.dec in ("apply", "notyet")]
    b6 = [(v, m) for v, m in cap if m.dec == "apply" and m.tang in NGHIEN_CUU_GOC and not m.co_hieu_so]
    b7 = [(v, m) for v, m in cap if not m.khoa]
    b8 = [v for v in van_de if v.khau_dut]
    dut = Counter(k for v in van_de for k in v.khau_dut)
    thieu_truong = Counter(t for _, m in cap for t in m.thieu)
    pico_du = [v for v in van_de if {"P", "I", "C", "O"} <= {k for k, t in v.pico if _mot_dong(t)}]
    co_ma = sum(1 for _, m in cap if m.ma.startswith("ITEM-"))
    rut = Counter(m.rut or "chua-do" for _, m in cap)
    co_hs = sum(1 for _, m in cap if m.ho_so)
    so = {"b1": len(b1), "b2": len(b2), "b3": len(b3), "b3b": len(b3b), "b4": len(b4), "b5": len(b5), "b6": len(b6), "b7": len(b7),
          "b8": len(b8)}
    L = ["# " + TEN_KIEM, "",
         "> **Đây là phép đo, không phải phán quyết.** Mỗi dòng dưới đây là một **điểm cần bác sĩ xem**, không phải kết luận rằng "
         "dashboard sai. Hệ và bản đồ không tự đổi quyết định hay GRADE. %s." % CUNG_CO_KIEM_CHUNG, "",
         "↩ %s · 🗺 %s" % (lk_trang(thu_muc, TEN_TRANG), wl(duong_tong(thu_muc), "Bản đồ tổng")), ""]
    L += ["## A. Độ đầy đủ của dữ liệu", "", "| Kiểm | Kết quả | Đạt? |", "|---|---|---|",
          "| Vấn đề có câu hỏi PICO đủ P/I/C/O | %d/%d | %s |" % (len(pico_du), len(van_de), "✅" if len(pico_du) == len(van_de) else "🟠"),
          "| Mục có mã ITEM của dashboard | %d/%d (%s) | %s |" % (co_ma, N, _pt(co_ma, N), "✅" if co_ma == N else "🟠")]
    for t in ("Nguồn", "Thiết kế", "Quần thể", "GRADE", "Quyết định"):
        co = N - thieu_truong.get(t, 0)
        L.append("| Mục có trường «%s» | %d/%d (%s) | %s |" % (t, co, N, _pt(co, N), "✅" if co == N else "🟠"))
    L += ["| Mục có hồ sơ nguồn PMID/DOI | %d/%d (%s) | ℹ️ |" % (co_hs, N, _pt(co_hs, N)),
          "| Tình trạng rút bài của nguồn | %s | %s |" % (" · ".join("%s: %d" % (NHAN_RUT.get(k, k), n) for k, n in sorted(rut.items(), key=lambda x: (-x[1], x[0]))),
                                                        "🔴" if any(rut.get(k) for k in RUT_CHAN) else "✅"), ""]
    L += ["## B. Nhất quán logic", "", "| # | Phép kiểm | Số | Vì sao cần xem | Ai xử lý |", "|---|---|---|---|---|",
          "| B1 | «Áp dụng ngay» trên GRADE Thấp/Rất thấp | %d | GRADE chỉ cho khuyến cáo mạnh trên chứng cứ thấp ở vài tình huống đặc "
          "thù (nguy hiểm tính mạng, tác hại nghiêm trọng tránh được…) — cần ghi rõ lý do | Bác sĩ |" % len(b1),
          "| B2 | «Chưa đủ thay đổi» trên GRADE Cao/Trung bình | %d | Nhất quán khi chứng cứ chắc chắn cho thấy **không** lợi ích hoặc có "
          "hại; cần lý do rõ trong cơ sở phân hạng | Bác sĩ |" % len(b2),
          "| B3 | Cặp vấn đề đối nghịch trên cùng **nghiên cứu gốc** | %d cặp | Cùng một nghiên cứu mà nơi «Áp dụng ngay», nơi «Chưa đủ "
          "thay đổi» — đọc cạnh nhau (khác quần thể hay mâu thuẫn thật?) | Bác sĩ |" % len(b3),
          "| B3b | Cặp vấn đề khác quyết định trên cùng **văn bản hướng dẫn, đồng thuận, nhãn thuốc** | %d cặp | **Không** phải mâu thuẫn: "
          "mỗi vấn đề trích một khuyến cáo khác nhau của cùng văn bản | — |" % len(b3b),
          "| B4 | Nghiên cứu gốc có quyết định khác nhau giữa các vấn đề hiện hành | %d nguồn (thêm %d văn bản nhiều khuyến cáo, không "
          "tính) | Cùng nghiên cứu, quyết định khác (kể cả chênh nhẹ Áp dụng ↔ Cân nhắc) — đọc cạnh nhau | Bác sĩ |" % (len(b4), len(vb_lech)),
          "| B5 | Nghiên cứu gốc dùng để «Áp dụng ngay»/«Chưa đủ thay đổi» mà chưa gắn GRADE | %d | GRADE chấm khối chứng cứ cho một "
          "kết cục nên một nghiên cứu đơn lẻ «không phân hạng» có thể hợp lệ; mục đã dùng để ra quyết định thì nên ghi mức chắc chắn "
          "của khối chứng cứ chứa nó | Hệ — bổ sung tại dashboard, qua lại cổng |" % len(b5),
          "| B6 | «Áp dụng ngay» từ nghiên cứu gốc mà thiếu con số lợi ích | %d | Người bệnh được gì phải có con số | Hệ — bổ sung tại "
          "dashboard |" % len(b6),
          "| B7 | Mục không có PMID/DOI | %d | Không lần ngược được tới nguồn có định danh (thường là văn bản hướng dẫn, nhãn thuốc) | "
          "Hệ |" % len(b7),
          "| B8 | Vấn đề mà hồ sơ còn thiếu | %d (%s) | Hệ tự đo: thiếu một phần giữa nghiên cứu và người bệnh | Hệ / bác sĩ |" % (
              len(b8), ", ".join("%s: %d" % (k, n) for k, n in sorted(dut.items())) or "—"), ""]
    L += _khoi("B1 · Áp dụng trên chứng cứ thấp", [dm(x) for x in b1])
    L += _khoi("B2 · Chưa đủ thay đổi trên chứng cứ Cao/Trung bình", [dm(x) for x in b2])
    L += _khoi("B3 · Cặp vấn đề đối nghịch trên nghiên cứu gốc",
               ["%s ⟷ %s — %d nguồn" % (wl(duong_lap_luan(thu_muc, ten_cua[a]), _cat(ten_cua[a], 55)),
                                        wl(duong_lap_luan(thu_muc, ten_cua[b]), _cat(ten_cua[b], 55)), n) for (a, b), n in b3])

    def dn(k):
        theo = pt.dung.get(k, {})
        noi = " · ".join("%s: %s" % (wl(duong_lap_luan(thu_muc, ten_cua[s]), _cat(ten_cua[s], 40)), "/".join(DEC_NGAN[d] for d in sorted(ds)))
                         for s, ds in sorted(theo.items()) if s in ten_cua)
        return "%s (%s) — %s — %s" % (wl(pt.ho_so[k]) if k in pt.ho_so else k, TANG_NGAN.get(pt.tang_nguon.get(k), "—"),
                                      _cat(pt.tieu_de.get(k), 90), noi)
    L += _khoi("B4 · Nghiên cứu gốc lệch quyết định giữa các vấn đề", [dn(k) for k in b4])
    theo_vd = Counter(v.slug for v, _ in b5)
    L += _khoi("B5 · Số mục nghiên cứu gốc dùng để ra quyết định mà chưa gắn GRADE, theo vấn đề",
               ["%s — %d mục" % (wl(duong_lap_luan(thu_muc, ten_cua[s]), _cat(ten_cua[s], 70)), n)
                for s, n in sorted(theo_vd.items(), key=lambda x: (-x[1], x[0]))])
    L += _khoi("B6 · Áp dụng ngay từ nghiên cứu gốc, thiếu con số lợi ích", [dm(x) for x in b6])
    L += ["**B7 theo tầng thiết kế:** " + (dem_chuoi(Counter(m.tang for _, m in b7), TANG) or "—"), ""]
    kph = [m for _, m in cap if _grade(m) == "na"]
    giai_thich = sum(1 for m in kph if m.tang not in NGHIEN_CUU_GOC or m.dec == "consider")
    L += ["## C. Kết luận đo", "",
          "- Truy vết nguồn: %s mục có hồ sơ PMID/DOI; %d mục chỉ có trích dẫn chữ." % (_pt(co_hs, N), N - co_hs),
          "- Thẩm định: %s mục là «Không phân hạng» (theo thiết kế: %s); %s trong số đó là hướng dẫn, đồng thuận, nhãn thuốc, thiết kế "
          "khác hoặc mục «Cân nhắc chọn lọc», nên «không phân hạng» không có nghĩa là chứng cứ yếu. Điểm cần bổ sung là %d mục nghiên "
          "cứu gốc đã dùng để ra quyết định mà chưa gắn GRADE (B5)." % (_pt(len(kph), N), dem_chuoi(Counter(m.tang for m in kph), TANG) or "—",
                                                                       _pt(giai_thich, len(kph)), len(b5)),
          "- Lập luận cần bác sĩ xem: %d mục B1, %d mục B2, %d cặp đối nghịch trên nghiên cứu gốc (B3), %d nghiên cứu gốc lệch quyết "
          "định giữa vấn đề (B4). %d cặp khác quyết định trên cùng văn bản hướng dẫn (B3b) là khác khuyến cáo, không phải mâu thuẫn."
          % (len(b1), len(b2), len(b3), len(b4), len(b3b)), ""]
    return L, so


# ───────────────────────────── lớp ─────────────────────────────
def dung_lop(van_de: list, de_tai: list | None, *, thu_muc: str, ten_de_xuat: str = "", nhan_trang_thai: dict | None = None,
             chu=None) -> KetQua:
    """Dựng cả lớp. `van_de`: VanDeKN (bản hiện hành); `de_tai`: DeTaiKN (None = lớp nghiên cứu không đo được); `thu_muc`: thư mục
    chỉ mục của vault; `ten_de_xuat`: tên trang đề xuất nghiên cứu của lớp khoảng trống; `nhan_trang_thai`: {mã: (biểu tượng, nhãn)}
    của lớp khoảng trống; `chu`: hàm chuẩn hoá chữ cho thẻ canvas (cửa ra chung của vault). Hàm thuần."""
    van_de = sorted(van_de, key=lambda v: v.slug)
    de_tai = None if de_tai is None else sorted(de_tai, key=lambda d: d.ten)
    nhan_tt = dict(NHAN_TRANG_THAI)
    nhan_tt.update(nhan_trang_thai or {})
    pt = phan_tich(van_de)
    so = tong(van_de, de_tai)
    ten_cua = {v.slug: v.ten for v in van_de}
    cv_tong, n_du, n_ve = canvas_tong(van_de, pt, de_tai, so, thu_muc=thu_muc, nhan_tt=nhan_tt, chu=chu)
    lap_luan = {v.ten: canvas_lap_luan(v, pt, de_tai, ten_cua, thu_muc=thu_muc, ten_de_xuat=ten_de_xuat, nhan_tt=nhan_tt, chu=chu)
                for v in van_de}
    kiem, so_kiem = than_kiem(van_de, pt, thu_muc=thu_muc)
    so_lieu = {"so_van_de": so["van_de"], "so_muc": so["muc"], "so_nguon": so["nguon"], "so_canh": n_ve,
               "so_doi_nghich": so_kiem["b3"], "so_cap_van_ban": so_kiem["b3b"], "so_nghien_cuu_lech": so_kiem["b4"],
               "du_lieu_den": so["du_lieu_den"]}
    return KetQua(than_trang=tuple(than_trang(van_de, pt, de_tai, so, thu_muc=thu_muc, nhan_tt=nhan_tt, so_canh=(n_du, n_ve))),
                  than_kiem=tuple(kiem), canvas_tong=cv_tong, canvas_lap_luan=lap_luan, so_lieu=so_lieu)
