#!/usr/bin/env python3
"""Bản đồ tổng quan cho vault Obsidian — nhìn TOÀN CẢNH các chủ đề, các nguồn trích dẫn và đề tài nghiên cứu, KHÔNG cần plugin.

Vì sao có (02/12/2026, bác sĩ: «Obsidian có thể tạo sơ đồ liên kết giữa các vấn đề, giữa các trích dẫn để tôi có cái nhìn tổng
quát áp dụng cho thực hành lâm sàng và cho nghiên cứu y khoa»): Graph view gốc của Obsidian với ~2.800 ghi chú là một «cục len»
(đo thật 02/12: 117 chủ đề · 2.550 nguồn, 274 nguồn được ≥ 2 chủ đề cùng trích) — không thấy được chủ đề nào gần chủ đề nào,
nguồn nào nối các mảng, đề tài nghiên cứu chạm tới phần nào của kho chứng cứ. Module này dựng THÊM ba lớp nhìn, tất cả từ
dữ liệu hệ đã có:

1. **Bản đồ chủ đề** (Canvas): chủ đề được gom thành NHÓM theo số nguồn chung (thuật toán gom cộng đồng tham lam
   Clauset–Newman–Moore, số nguyên, TẤT ĐỊNH). Mỗi nhóm là một khung, chủ đề xếp VÒNG trong khung và có ĐƯỜNG NỐI giữa hai chủ
   đề cùng nhóm chung ≥ 2 nguồn (số trên đường = số nguồn chung; dây cung không đè nút khác); đường nối giữa các khung ghi số
   nguồn nối hai nhóm; viền/đường đỏ = có nguồn đã rút/quan ngại; cam = có nguồn mà hai chủ đề ra quyết định ĐỐI NGHỊCH
   («Áp dụng ngay» ↔ «Chưa đủ thay đổi»; chênh nhẹ «Áp dụng» ↔ «Cân nhắc» chiếm 148/177 cặp lệch đo thật 02/12/2026 nên không tô
   — vẫn đủ ở «Lệch giữa các chủ đề»). Mỗi khung có nút 📎 mở sơ đồ trích dẫn của nhóm.
2. **Sơ đồ trích dẫn từng nhóm** (Canvas, thư mục «Sơ đồ trích dẫn theo nhóm»; bác sĩ 02/12/2026: «không có sự kết nối giữa
   các vấn đề và giữa các trích dẫn»): chủ đề của nhóm (trái) — TỪNG nguồn được ≥ 2 chủ đề ấy cùng trích hoặc nối sang nhóm
   khác (giữa; 🔴 rút/quan ngại, 🇻🇳 có bản tóm tắt chứng cứ tiếng Việt) — chủ đề nhóm khác (phải, ↗ mở sơ đồ nhóm kia). Màu
   đường = quyết định của chủ đề với nguồn đó (xanh lá «Áp dụng ngay», xanh lơ «Cân nhắc», xám «Chưa đủ», cam = cùng chủ đề ghi
   cả hai thái cực). Hai cột sắp trọng tâm (kiểu Sugiyama) cho ít đường cắt; trần số nguồn/chủ đề ngoài, cắt trần thì nói rõ.
3. **Bản đồ đề tài** (Canvas): đề tài nghiên cứu G0–G10 → nguồn tài liệu tham khảo có hồ sơ trong kho → chủ đề lâm sàng
   cùng trích nguồn đó (nơi một nguồn bị rút sẽ lan tới).
4. **Trang «Bản đồ tổng quan»** + mục «Chủ đề liên quan» ở mỗi chủ đề (sơ đồ Mermaid hình sao, bấm tên để mở) + mục «Sơ đồ liên
   kết của nguồn»/«Thường được trích cùng» ở mỗi nguồn (Mermaid: chủ đề trích nó, chữ trên đường = quyết định — nguồn trích
   cùng): các liên kết Obsidian thật ⇒ Graph view/Local graph/Backlinks cho thấy hàng xóm gần nhất thay vì cả cục len.

Nguyên tắc (giữ nguyên luật của vault):
- ĐỌC MỘT CHIỀU, chỉ TRÌNH BÀY: không đổi `decision`/`gradeLevel`, không phán bên nào đúng, không nâng/hạ mức chứng cứ. Hai chủ
  đề cùng trích một nguồn KHÔNG có nghĩa cùng kết luận — nhóm chỉ nói «chung nhiều nguồn».
- Chỉ tính các bản HIỆN HÀNH của chủ đề (bản cũ là lịch sử cập nhật, không phải chủ đề khác).
- Nguồn «nền» (quá nhiều chủ đề cùng trích, vd. danh mục thuốc Beers) KHÔNG dùng để gom nhóm — nối mọi thứ với mọi thứ thì không
  còn phân biệt; chúng được liệt kê riêng, không ẩn.
- Không đo được ≠ ổn: chủ đề chưa nối với chủ đề nào được xếp nhóm «riêng lẻ» và nói rõ, không giấu, không gán nhóm giả.
- Hàm THUẦN, tất định (không in giờ chạy, mọi sắp xếp có khoá phụ) ⇒ chạy lại không đổi tệp nào. Không nhập thư viện đồ thị
  (CI chỉ có pytest): gom nhóm tự viết, số nguyên.
- Canvas theo JSON Canvas 1.0 (obsidian.md/canvas): nút `text`/`group`, cạnh có `fromSide`/`toSide`, màu «1»–«6». Tệp sinh
  tự động thuộc manifest như mọi tệp khác — kéo thả trong Canvas làm Obsidian ghi lại ⇒ lượt sinh sau lưu bản sửa vào `.bak`
  rồi ghi lại bản chuẩn; muốn bản riêng thì nhân bản sang `Ghi chú của tôi/`.

Hàm chính: `dung_ban_do(chu_de, nguon, de_tai=None) -> KetQua` (thuần). Bên gọi (xuat_obsidian) lo đường dẫn, khung YAML, ghi tệp.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass, field

TEN_TRANG = "Bản đồ tổng quan"
TEN_CANVAS_CHU_DE = "Bản đồ chủ đề"
TEN_CANVAS_DE_TAI = "Bản đồ đề tài"
THU_MUC_NHOM = "Sơ đồ trích dẫn theo nhóm"   # thư mục con (trong «01 Chỉ mục») chứa mỗi nhóm một canvas chủ đề ↔ nguồn ↔ chủ đề nhóm khác
TEN_CANVAS_LE = "Riêng lẻ — chủ đề và nguồn nối ra ngoài"
CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"

NGUONG_CHUNG = 2          # hai chủ đề «gần nhau» khi chung ≥ 2 nguồn (chung 1 nguồn có thể là nguồn đại cương, không đủ để gom nhóm)
TRAN_NGUON_NEN = 12       # nguồn được > 12 chủ đề hiện hành cùng trích = nguồn nền, không dùng để nối/gom
TOI_DA_LIEN_QUAN = 6      # hàng xóm liệt kê ở mỗi chủ đề
TOI_DA_CUNG_TRICH = 6     # hàng xóm liệt kê ở mỗi nguồn
TOI_DA_CANH_CUM = 2       # mỗi nhóm giữ tối đa 2 đường nối mạnh nhất tới nhóm khác (cho sơ đồ đọc được)
TOI_THIEU_CANH_CUM = 2    # đường nối giữa hai nhóm cần ≥ 2 nguồn chung
TOI_DA_CAU_NOI = 30       # dòng bảng «nguồn cầu nối»
TOI_DA_CAP_CUNG_TRICH = 15
TOI_DA_NGUON_DE_TAI = 40  # nguồn vẽ cho MỘT đề tài trong bản đồ đề tài
TOI_DA_CHU_DE_DE_TAI = 60
TRAN_CAU_HOI = 90         # độ dài câu hỏi hiện trong nút

# Hình học Canvas (đơn vị px của Canvas)
NUT_RONG, NUT_CAO, KHE = 300, 96, 24
DAU_NHOM = 44             # chừa chỗ cho nhãn khung
KHE_NHOM_X, KHE_NHOM_Y = 360, 260   # khe rộng để nhãn đường nối nằm trong khe, không đè lên tiêu đề khung (đo trên Obsidian thật 02/12)
COT_LUOI_TOI_THIEU = 3
VONG_CAI_THIEN = 30       # trần số vòng cải thiện cục bộ khi xếp lưới (thường dừng sau 1–3 vòng)
CHU_GIAI_RONG, CHU_GIAI_CAO = 980, 270

MAU_NHOM = ("4", "5", "6")     # xanh lá · xanh lơ · tím — cố ý KHÔNG dùng đỏ/cam/vàng (dành cho cảnh báo)
MAU_RUT, MAU_LECH = "1", "2"   # đỏ · cam
MAU_AP_DUNG, MAU_CAN_NHAC = "4", "5"   # đường chủ đề → nguồn trong sơ đồ nhóm: xanh lá «Áp dụng ngay» · xanh lơ «Cân nhắc» (xám = «Chưa đủ»)
NHOM_RIENG = "Riêng lẻ"
LINK_CAO, LINK_RONG = 60, 440  # nút «📎 mở sơ đồ trích dẫn của nhóm» đặt ngay dưới nhãn khung
RONG_KHUNG_TOI_THIEU = 2 * NUT_RONG + 3 * KHE   # khung hẹp hơn thì nhãn khung bị cắt
TOI_DA_NGUON_NHOM = 80         # nguồn vẽ trong MỘT sơ đồ nhóm (đo thật 02/12: nhiều nhất 30 nguồn chung + 23 nguồn cầu nối)
TOI_DA_NGOAI_NHOM = 40         # chủ đề nhóm khác vẽ ở cột phải
TOI_DA_LIEN_QUAN_MM = 6        # hàng xóm vẽ trong sơ đồ Mermaid của một chủ đề / nguồn trích cùng ở sơ đồ của một nguồn
VONG_TRONG_TAM = 4             # số lượt sắp trọng tâm (Sugiyama) giữa cột chủ đề và cột nguồn
COT_NHOM_X = (0, 640, 1300)    # sơ đồ nhóm: cột chủ đề của nhóm · cột nguồn · cột chủ đề nhóm khác
RONG_NGUON_NHOM, CAO_NGUON_NHOM = 360, 120
MAU_HEX = {"1": "#c62828", "2": "#e65100", "4": "#2e7d32", "5": "#00838f"}   # cùng nghĩa màu Canvas, dùng cho Mermaid


# ───────────────────────────── dữ liệu vào ─────────────────────────────
@dataclass(frozen=True)
class ChuDeBD:
    slug: str
    cau_hoi: str = ""


@dataclass(frozen=True)
class NguonBD:
    ten: str                       # tên ghi chú hồ sơ nguồn (không đuôi .md)
    tieu_de: str = ""
    rut: bool = False              # đã rút / có quan ngại
    dong: tuple = ()               # ((slug chủ đề, decision, gradeLevel), ...) — CHỈ bản hiện hành
    tom_tat: bool = False          # có bản tóm tắt chứng cứ tiếng Việt đầy đủ trong hồ sơ nguồn (🇻🇳 trên sơ đồ)


@dataclass(frozen=True)
class DeTaiBD:
    ma: str                        # tên ghi chú đề tài
    khau: str = ""
    do_duoc: bool = False
    so_tltk: int = 0
    nguon: tuple = ()              # ((tên hồ sơ nguồn, rút?, (slug chủ đề hiện hành, ...)), ...) — chỉ TLTK CÓ hồ sơ trong kho


# ───────────────────────────── kết quả phân tích ─────────────────────────────
@dataclass
class Cum:
    so: int
    thanh_vien: list
    dai_dien: list = field(default_factory=list)
    nguon_noi: list = field(default_factory=list)       # [(tên nguồn, số thành viên cùng trích)]

    @property
    def nhan(self) -> str:
        return "Nhóm %02d" % self.so


@dataclass
class BanDo:
    chu_de: dict
    nguon: dict
    canh: dict                      # {(a, b): {"n", "khac", "nghich", "rut": int, "nguon": [tên...]}} a < b, chỉ nguồn không phải nền
    cum: list
    le: list
    nen: list                       # [(tên nguồn, số chủ đề)]
    cau_noi: list
    nhom_cua: dict
    rut: set
    nghich: set                     # chủ đề có nguồn mà hai chủ đề ra quyết định ĐỐI NGHỊCH (Áp dụng ngay ↔ Chưa đủ thay đổi)
    canh_cum: list                  # [{"a": so, "b": so, "n": int, "nghich": int, "rut": bool}] đã lọc để vẽ
    cap_cung_trich: dict            # {tên nguồn: [(tên nguồn khác, số chủ đề chung)]}
    chu_de_cua: dict = field(default_factory=dict)   # {tên nguồn: [slug chủ đề hiện hành trích nó]} (kể cả nguồn nền)


@dataclass
class KetQua:
    ban_do: BanDo
    canvas_chu_de: str
    canvas_de_tai: str | None
    than_trang: list
    lien_quan: dict                 # {slug: [dòng markdown]}
    cung_trich: dict                # {tên nguồn: [dòng markdown]}
    nhom: dict                      # {slug: "Nhóm 03" | "Riêng lẻ"}
    canvas_nhom: dict = field(default_factory=dict)   # {tên tệp (không đuôi): JSON Canvas} — sơ đồ trích dẫn của từng nhóm


# ───────────────────────────── tiện ích ─────────────────────────────
def _cat_tu(t: str, toi_da: int) -> str:
    """Rút gọn ở RANH GIỚI TỪ (16/12/2026, bác sĩ: trình bày «khó tiếp cận», chữ bị cắt giữa từ «chu…», «m…»): chỗ cắt rơi vào
    giữa một từ ⇒ lùi về khoảng trắng gần nhất (một khối liền không khoảng trắng ⇒ cắt cứng); bỏ dấu câu treo; thêm «…». Cùng luật ở mọi mô-đun
    obsidian_* (chốt đồng nhất trong tools/test_obsidian_trinh_bay_khoa_hoc_20261216.py)."""
    if len(t) <= toi_da:
        return t
    c = t[:max(1, toi_da - 1)]
    if c[-1:].isalnum() and t[len(c):len(c) + 1].isalnum():
        k = c.rfind(" ")
        if k > 0:
            c = c[:k]
    return c.rstrip(" ,;:–—-·/\\") + "…"


def _id(*phan) -> str:
    return hashlib.sha256("|".join(str(p) for p in phan).encode("utf-8")).hexdigest()[:16]


def ten_ngan(slug: str, toi_da: int = 26) -> str:
    """Tên chủ đề rút gọn để đọc nhanh: bỏ hậu tố ngày `_YYYYMMDD`, cắt bớt."""
    s = re.sub(r"_\d{8}$", "", str(slug))
    return s if len(s) <= toi_da else _cat_tu(s, toi_da)


def _gon(s, toi_da: int) -> str:
    """Một dòng, không ký tự làm hỏng liên kết/bảng Markdown."""
    t = re.sub(r"\s+", " ", str(s or "")).strip().replace("[[", "[").replace("]]", "]").replace("|", "/")
    return t if len(t) <= toi_da else _cat_tu(t, toi_da)


def _mm(s, toi_da: int = 60) -> str:
    """Nhãn Mermaid an toàn: bỏ ký tự điều khiển cú pháp (nháy, ngoặc, |, #, %, ;, \\)."""
    t = re.sub(r"[\"'\[\]{}()|<>#%;\\`]", " ", str(s or ""))
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= toi_da else _cat_tu(t, toi_da)


def _tieu_de(bd, ten: str, toi_da: int) -> str:
    n = bd.nguon.get(ten)
    return _gon(n.tieu_de, toi_da) if n is not None else ""


def _y_dau(chu: str, tran: int = 130) -> str:
    """Phần đầu TRỌN Ý của một tiêu đề dài: cắt ở ranh giới vế ngoài ngoặc, không bao giờ cắt giữa câu; không có chỗ cắt hợp lý ⇒ để nguyên."""
    s = " ".join(str(chu or "").split())
    if len(s) <= tran:
        return s
    sau, cat = 0, 0
    for i, c in enumerate(s[:tran + 1]):
        if c in "([«“":
            sau += 1
        elif c in ")]»”":
            sau = max(0, sau - 1)
        elif sau == 0 and i >= 30 and (s.startswith(("; ", ": "), i) or s.startswith((" — ", ". "), i)):
            cat = i
    return s[:cat] if cat else s


def _khoa_cap(a: str, b: str) -> tuple:
    return (a, b) if a <= b else (b, a)


def _bang(tieu_de: list, hang: list) -> list:
    ra = ["| " + " | ".join(tieu_de) + " |", "|" + "|".join("---" for _ in tieu_de) + "|"]
    ra.extend("| " + " | ".join(h) + " |" for h in hang)
    return ra


# ───────────────────────────── gom nhóm (CNM tham lam, số nguyên) ─────────────────────────────
def gom_cum(nut: list, trong_so: dict) -> list:
    """Gom cộng đồng tham lam kiểu Clauset–Newman–Moore trên đồ thị có trọng số. TẤT ĐỊNH và chính xác (toàn số nguyên).

    `nut`: danh sách tên nút; `trong_so`: {(a, b): w > 0}. Mỗi bước gộp hai cộng đồng kề nhau có độ tăng modularity lớn nhất
    (ΔQ ∝ 2W·L_ij − D_i·D_j, so sánh bằng số nguyên); hoà thì lấy cặp có chỉ số nhỏ nhất. Dừng khi không còn ΔQ > 0.
    Trả về danh sách cộng đồng (mỗi cộng đồng là danh sách tên nút đã sắp xếp), sắp theo (-cỡ, tên nhỏ nhất).
    """
    nut = sorted(set(nut))
    chi = {n: i for i, n in enumerate(nut)}
    tv = {i: [n] for n, i in chi.items()}
    deg = {i: 0 for i in tv}
    lien = {i: {} for i in tv}
    tong = 0
    for (a, b), w in sorted(trong_so.items()):
        if a == b or w <= 0 or a not in chi or b not in chi:
            continue
        i, j = chi[a], chi[b]
        lien[i][j] = lien[i].get(j, 0) + w
        lien[j][i] = lien[j].get(i, 0) + w
        deg[i] += w
        deg[j] += w
        tong += w
    while tong > 0:
        tot = None
        for i in sorted(lien):
            for j, lk in lien[i].items():
                if j <= i:
                    continue
                khoa = (2 * tong * lk - deg[i] * deg[j], -i, -j)
                if tot is None or khoa > tot:
                    tot = khoa
        if tot is None or tot[0] <= 0:
            break
        i, j = -tot[1], -tot[2]
        for k, lk in lien[j].items():           # gộp j vào i
            if k == i:
                continue
            lien[i][k] = lien[i].get(k, 0) + lk
            lien[k][i] = lien[k].get(i, 0) + lk
            del lien[k][j]
        lien[i].pop(j, None)
        del lien[j]
        tv[i].extend(tv.pop(j))
        deg[i] += deg.pop(j)
    return sorted((sorted(v) for v in tv.values()), key=lambda c: (-len(c), c[0]))


# ───────────────────────────── phân tích ─────────────────────────────
def _tap_dec_hang(dong: tuple, slug: str) -> tuple:
    decs = {d for s, d, _ in dong if s == slug}
    hang = {g for s, _, g in dong if s == slug} - {"na", ""}
    return decs, hang


def _khac_nhau(nguon: NguonBD, a: str, b: str) -> bool:
    """Hai chủ đề nhìn CÙNG một nguồn mà quyết định hoặc mức chứng cứ khác nhau? (`na` không phải «yếu» — không tính là lệch)."""
    da, ga = _tap_dec_hang(nguon.dong, a)
    db, gb = _tap_dec_hang(nguon.dong, b)
    if len(da | db) > 1:
        return True
    return bool(ga and gb and len(ga | gb) > 1)


def _doi_nghich(nguon: NguonBD, a: str, b: str) -> bool:
    """ĐỐI NGHỊCH: hai chủ đề nhìn cùng một nguồn mà một bên «Áp dụng ngay», bên kia «Chưa đủ thay đổi» (hoặc một chủ đề tự ghi cả hai).
    «Áp dụng ngay» ↔ «Cân nhắc chọn lọc» là chênh thường gặp (cùng nguồn, bối cảnh khác) nên KHÔNG lên bản đồ — đo thật 02/12/2026:
    148/177 cặp lệch thuộc loại đó, gắn cờ hết thì cờ mất tác dụng. Chênh nhẹ vẫn đủ ở «Lệch giữa các chủ đề»."""
    da, _ = _tap_dec_hang(nguon.dong, a)
    db, _ = _tap_dec_hang(nguon.dong, b)
    return {"apply", "notyet"} <= (da | db)


def phan_tich(chu_de: list, nguon: list, tran_nen: int = TRAN_NGUON_NEN, nguong: int = NGUONG_CHUNG) -> BanDo:
    cd = {c.slug: c for c in chu_de}
    ng = {n.ten: n for n in nguon}
    canh: dict = {}
    nen: list = []
    topics_of: dict = {}
    for n in sorted(ng.values(), key=lambda x: x.ten):
        ts = sorted({s for s, _, _ in n.dong if s in cd})
        topics_of[n.ten] = ts
        if len(ts) > tran_nen:
            nen.append((n.ten, len(ts)))
            continue
        for i, a in enumerate(ts):
            for b in ts[i + 1:]:
                e = canh.setdefault((a, b), {"n": 0, "khac": 0, "nghich": 0, "rut": 0, "nguon": []})
                e["n"] += 1
                e["nguon"].append(n.ten)
                if n.rut:
                    e["rut"] += 1
                if _khac_nhau(n, a, b):
                    e["khac"] += 1
                if _doi_nghich(n, a, b):
                    e["nghich"] += 1
    nen.sort(key=lambda x: (-x[1], x[0]))
    rut = {s for n in ng.values() if n.rut for s in topics_of[n.ten]}
    nghich = {s for (a, b), e in canh.items() if e["nghich"] for s in (a, b)}

    trong_so = {k: e["n"] for k, e in canh.items() if e["n"] >= nguong}
    cong_dong = gom_cum(list(cd), trong_so)
    lop = [c for c in cong_dong if len(c) >= 2]
    le = sorted(s for c in cong_dong if len(c) < 2 for s in c)
    cum: list = []
    nhom_cua: dict = {s: NHOM_RIENG for s in le}
    for so, tv in enumerate(lop, 1):
        trong = {s: 0 for s in tv}
        for (a, b), w in trong_so.items():
            if a in trong and b in trong:
                trong[a] += w
                trong[b] += w
        tv_xep = sorted(tv, key=lambda s: (-trong[s], s))
        dem = {}
        for ten, ts in topics_of.items():
            k = sum(1 for s in ts if s in trong)
            if k >= 2 and len(ts) <= tran_nen:
                dem[ten] = k
        top = sorted(dem.items(), key=lambda x: (-x[1], x[0]))[:3]
        cum.append(Cum(so=so, thanh_vien=tv_xep, dai_dien=tv_xep[:3], nguon_noi=top))
        for s in tv:
            nhom_cua[s] = "Nhóm %02d" % so
    cum_cua = {s: c.so for c in cum for s in c.thanh_vien}

    # nguồn cầu nối (trải trên ≥ 2 nhóm) và đường nối giữa các nhóm
    cau_noi: list = []
    theo_cap: dict = {}
    for n in sorted(ng.values(), key=lambda x: x.ten):
        ts = topics_of[n.ten]
        if len(ts) < 2 or len(ts) > tran_nen:
            continue
        cac_cum = sorted({cum_cua[s] for s in ts if s in cum_cua})
        if len(cac_cum) < 2:
            continue
        co_nghich = any(_doi_nghich(n, a, b) for i, a in enumerate(ts) for b in ts[i + 1:] if cum_cua.get(a) != cum_cua.get(b))
        cau_noi.append({"ten": n.ten, "tieu_de": n.tieu_de, "so_chu_de": len(ts), "so_cum": len(cac_cum), "nghich": co_nghich, "rut": n.rut})
        for i, a in enumerate(cac_cum):
            for b in cac_cum[i + 1:]:
                e = theo_cap.setdefault((a, b), {"n": 0, "nghich": 0, "rut": False})
                e["n"] += 1
                e["nghich"] += 1 if co_nghich else 0
                e["rut"] = e["rut"] or n.rut
    cau_noi.sort(key=lambda x: (-x["so_cum"], -x["so_chu_de"], x["ten"]))

    tat_ca = sorted(((a, b, e) for (a, b), e in theo_cap.items() if e["n"] >= TOI_THIEU_CANH_CUM), key=lambda x: (-x[2]["n"], x[0], x[1]))
    giu: set = set()
    dem_c: dict = {}
    for a, b, e in tat_ca:
        if dem_c.get(a, 0) < TOI_DA_CANH_CUM or dem_c.get(b, 0) < TOI_DA_CANH_CUM:
            giu.add((a, b))
            dem_c[a] = dem_c.get(a, 0) + 1
            dem_c[b] = dem_c.get(b, 0) + 1
    canh_cum = [{"a": a, "b": b, "n": e["n"], "nghich": e["nghich"], "rut": e["rut"]} for a, b, e in tat_ca if (a, b) in giu]

    # cặp nguồn «thường được trích cùng»: chung ≥ 2 chủ đề (không tính nguồn nền)
    cap_cung: dict = {}
    ten_ok = [t for t, ts in sorted(topics_of.items()) if 2 <= len(ts) <= tran_nen]
    for i, t1 in enumerate(ten_ok):
        s1 = set(topics_of[t1])
        for t2 in ten_ok[i + 1:]:
            k = len(s1 & set(topics_of[t2]))
            if k >= 2:
                cap_cung.setdefault(t1, []).append((t2, k))
                cap_cung.setdefault(t2, []).append((t1, k))
    for t in cap_cung:
        cap_cung[t].sort(key=lambda x: (-x[1], x[0]))
    return BanDo(chu_de=cd, nguon=ng, canh=canh, cum=cum, le=le, nen=nen, cau_noi=cau_noi, nhom_cua=nhom_cua, rut=rut, nghich=nghich,
                 canh_cum=canh_cum, cap_cung_trich=cap_cung, chu_de_cua=topics_of)


# ───────────────────────────── Canvas ─────────────────────────────
def _nhan_nut_chu_de(bd: BanDo, slug: str) -> str:
    c = bd.chu_de[slug]
    co = ("🔴 " if slug in bd.rut else "") + ("🟠 " if slug in bd.nghich else "")
    return "%s[[%s]]\n%s" % (co, slug, _gon(c.cau_hoi, TRAN_CAU_HOI))


def _mau_nut(bd: BanDo, slug: str) -> str | None:
    return MAU_RUT if slug in bd.rut else (MAU_LECH if slug in bd.nghich else None)


def _kich_thuoc_khung(n: int) -> tuple:
    cot = max(1, min(5, math.ceil(math.sqrt(n))))
    hang = math.ceil(n / cot)
    return cot, hang, KHE + cot * (NUT_RONG + KHE), DAU_NHOM + hang * (NUT_CAO + KHE)


def _w(bd: BanDo, a: str, b: str) -> int:
    """Số nguồn chung của hai chủ đề nếu đủ ngưỡng «gần nhau», ngược lại 0."""
    e = bd.canh.get(_khoa_cap(a, b))
    return e["n"] if e and e["n"] >= NGUONG_CHUNG else 0


def _thu_tu_vong(bd: BanDo, tv: list) -> list:
    """Thứ tự các chủ đề quanh vòng: chuỗi tham lam — bắt đầu từ chủ đề nối chặt nhất (đầu `tv`), mỗi bước lấy chủ đề chung nhiều
    nguồn nhất với chủ đề vừa đặt (hoà: với chủ đề đầu vòng, rồi thứ tự trong `tv`) ⇒ cặp nối mạnh nằm KỀ nhau, dây cung ngắn."""
    con = list(tv)
    ra = [con.pop(0)] if con else []
    while con:
        k = max(range(len(con)), key=lambda i: (_w(bd, ra[-1], con[i]), _w(bd, ra[0], con[i]), -i))
        ra.append(con.pop(k))
    return ra


def _vi_tri_vong(n: int) -> tuple:
    """([(x, y) góc trên-trái từng nút], rộng, cao) của n nút đặt quanh một ellipse, gốc ở góc trên-trái khung bao.

    Vì sao vòng (bác sĩ 02/12: «không có sự kết nối giữa các vấn đề»): đường nối giữa các chủ đề trong nhóm là DÂY CUNG — không đè
    lên nút khác như khi xếp lưới. Bán trục tăng từng nấc (số nguyên) tới khi mọi cặp nút cách nhau ≥ KHE theo một trục; sin/cos
    làm tròn 6 chữ số trước khi nhân ⇒ cùng kết quả trên mọi máy."""
    if n <= 1:
        return [(0, 0)] * n, NUT_RONG, NUT_CAO
    huong = [(round(math.sin(2 * math.pi * i / n), 6), round(-math.cos(2 * math.pi * i / n), 6)) for i in range(n)]
    nac = 0
    while True:
        nac += 1
        rx, ry = 160 + 20 * nac, 60 + 8 * nac
        tam = [(int(round(rx * sx)), int(round(ry * sy))) for sx, sy in huong]
        if all(abs(a[0] - b[0]) >= NUT_RONG + KHE or abs(a[1] - b[1]) >= NUT_CAO + KHE for i, a in enumerate(tam) for b in tam[i + 1:]):
            break
    x0, y0 = min(x for x, _ in tam), min(y for _, y in tam)
    goc = [(x - x0, y - y0) for x, y in tam]
    return goc, max(x for x, _ in goc) + NUT_RONG, max(y for _, y in goc) + NUT_CAO


def _bo_cuc_khung(bd: BanDo, tv: list, vong: bool, co_lien_ket: bool) -> tuple:
    """(rộng, cao, [(slug, x, y)] toạ độ tương đối trong khung, (x, y, rộng) nút liên kết | None) của một khung nhóm.
    Nhóm thật xếp VÒNG; khung «riêng lẻ» (không có đường nối bên trong) xếp lưới cho gọn."""
    dau = DAU_NHOM + ((LINK_CAO + KHE) if co_lien_ket else 0)
    if vong:
        thu_tu = _thu_tu_vong(bd, tv)
        goc, rong, cao = _vi_tri_vong(len(thu_tu))
        rong_khung = max(rong + 2 * KHE, RONG_KHUNG_TOI_THIEU)
        lech = (rong_khung - rong) // 2
        nut = [(s, lech + x, dau + y) for s, (x, y) in zip(thu_tu, goc)]
        cao_khung = dau + cao + KHE
    else:
        cot, _, rong_khung, cao0 = _kich_thuoc_khung(len(tv))
        nut = [(s, KHE + (i % cot) * (NUT_RONG + KHE), dau + (i // cot) * (NUT_CAO + KHE)) for i, s in enumerate(tv)]
        cao_khung = cao0 + (dau - DAU_NHOM)
    lk = (KHE, DAU_NHOM, min(LINK_RONG, rong_khung - 2 * KHE)) if co_lien_ket else None
    return rong_khung, cao_khung, nut, lk


def _canh_canvas(id_: str, tu_nut: str, tu: tuple, den_nut: str, den: tuple, nhan: str = "", mau: str | None = None,
                 ti_le: tuple = (1, 1)) -> dict:
    """Cạnh Canvas KHÔNG mũi tên (quan hệ «chung nguồn» là đối xứng); cạnh nối hai nút theo phía đối diện gần nhất.
    `ti_le` = (rộng, cao) để so độ lệch ngang/dọc THEO KÍCH THƯỚC NÚT: nút chủ đề rộng gấp ~3 lần cao, so thô |dx| với |dy| làm
    cạnh nối nút trên với nút dưới-chéo ra phía bên rồi cong vòng ngược lại (thấy trên Obsidian thật 02/12/2026)."""
    dx, dy = den[0] - tu[0], den[1] - tu[1]
    if abs(dx) * ti_le[1] >= abs(dy) * ti_le[0]:
        p1, p2 = ("right", "left") if dx > 0 else ("left", "right")
    else:
        p1, p2 = ("bottom", "top") if dy > 0 else ("top", "bottom")
    e = {"id": id_, "fromNode": tu_nut, "fromSide": p1, "toNode": den_nut, "toSide": p2, "toEnd": "none"}
    if nhan:
        e["label"] = nhan
    if mau:
        e["color"] = mau
    return e


def _thu_tu_dat(bd: BanDo) -> list:
    """Thứ tự đặt các nhóm: theo THÀNH PHẦN LIÊN THÔNG của đồ thị đường nối (thành phần lớn trước); trong mỗi thành phần đi
    theo chiều rộng từ nhóm có tổng trọng số nối lớn nhất ⇒ một nhóm được đặt khi láng giềng của nó phần lớn đã có chỗ."""
    if not bd.cum:
        return []
    ke = {c.so: {} for c in bd.cum}
    for e in bd.canh_cum:
        ke[e["a"]][e["b"]] = e["n"]
        ke[e["b"]][e["a"]] = e["n"]
    bac = {s: sum(v.values()) for s, v in ke.items()}
    da: set = set()
    thanh_phan = []
    for s in sorted(ke):
        if s in da:
            continue
        tp, ngan = [], [s]
        da.add(s)
        while ngan:
            u = ngan.pop()
            tp.append(u)
            for v in ke[u]:
                if v not in da:
                    da.add(v)
                    ngan.append(v)
        thanh_phan.append(sorted(tp))
    thanh_phan.sort(key=lambda tp: (-len(tp), tp[0]))
    thu_tu = []
    for tp in thanh_phan:
        goc = min(tp, key=lambda s: (-bac[s], s))
        hang_doi, da_tham = [goc], {goc}
        while hang_doi:
            u = hang_doi.pop(0)
            thu_tu.append(u)
            for v in sorted(ke[u], key=lambda v: (-ke[u][v], v)):
                if v not in da_tham:
                    da_tham.add(v)
                    hang_doi.append(v)
    return thu_tu


def _dat_luoi(bd: BanDo) -> dict:
    """{số nhóm: (cột, hàng)} trên lưới ô — nhóm có đường nối được đặt ở ô KỀ nhau (kể cả chéo) khi còn ô.

    Vì sao (đo trên Obsidian thật 02/12/2026): xếp khung theo hàng như xếp sách làm đường nối Nhóm 08 → Nhóm 12 chạy ngang qua
    cả bản đồ, nhãn đè lên tiêu đề khung khác. Ở đây mỗi nhóm chọn ô trống gần các láng giềng đã đặt nhất (tổng khoảng cách
    Chebyshev có trọng số); nhóm đầu của mỗi thành phần chọn ô trống có NHIỀU ô trống quanh nó nhất (để láng giềng có chỗ);
    sau đó cải thiện cục bộ bằng dời/đổi chỗ (đo 3.000 đồ thị ngẫu nhiên 02/12: cạnh không kề 13,9% → 4,3%; ≤ 3 ms/lần).
    Các quy tắc thứ tự (thành phần lớn trước, gốc = nhóm nối mạnh nhất, nhóm đầu chọn ô nhiều chỗ trống) được CHỌN bằng đo
    16 tổ hợp trên 1.000 đồ thị dạng cụm thật (cây nhỏ, ít vòng): tổ hợp này ít cạnh không kề nhất (36) và 0/8 trên dữ liệu
    thật 02/12; tổ hợp khác chỉ thắng trên đồ thị ngẫu nhiên dày, không giống dữ liệu kho.
    Hàng/cột bỏ trống không cần nén: bố cục pixel trong `canvas_chu_de` chỉ tính cột/hàng có khung. Mọi so sánh có khoá phụ,
    thứ tự duyệt cố định ⇒ tất định. Không phải lúc nào cũng xếp kề được hết (đồ thị nhiều vòng) — khi đó đường nối dài hơn
    nhưng vẫn vẽ đủ."""
    thu_tu = _thu_tu_dat(bd)
    if not thu_tu:
        return {}
    ke = {s: {} for s in thu_tu}
    for e in bd.canh_cum:
        ke[e["a"]][e["b"]] = e["n"]
        ke[e["b"]][e["a"]] = e["n"]
    so_cot = max(COT_LUOI_TOI_THIEU, math.ceil(math.sqrt(len(thu_tu))))
    so_hang = math.ceil(len(thu_tu) / so_cot) + 1
    o_luoi = [(c, r) for r in range(so_hang) for c in range(so_cot)]
    o: dict = {}
    dung: set = set()

    def _trong_quanh(cr):
        return sum(1 for dc in (-1, 0, 1) for dr in (-1, 0, 1)
                   if (dc or dr) and 0 <= cr[0] + dc < so_cot and 0 <= cr[1] + dr < so_hang and (cr[0] + dc, cr[1] + dr) not in dung)

    for s in thu_tu:
        trong = [cr for cr in o_luoi if cr not in dung]
        lg = [(o[v], w) for v, w in sorted(ke[s].items()) if v in o]
        if not ke[s]:                    # nhóm không nối với ai: lấp ô trống đầu tiên theo thứ tự đọc
            chon = min(trong, key=lambda cr: (cr[1], cr[0]))
        elif lg:
            chon = min(trong, key=lambda cr: (sum(w * max(abs(cr[0] - p[0]), abs(cr[1] - p[1])) for p, w in lg),
                                              sum(abs(cr[0] - p[0]) + abs(cr[1] - p[1]) for p, _ in lg), cr[1], cr[0]))
        else:
            chon = min(trong, key=lambda cr: (-_trong_quanh(cr), cr[1], cr[0]))
        o[s] = chon
        dung.add(chon)
    # Cải thiện cục bộ: thử dời từng nhóm có nối sang mọi ô (ô có nhóm khác thì đổi chỗ); nhận nước đi khi GIẢM tổng
    # (trọng số × khoảng cách Chebyshev). Đặt tham lam một lượt hay kẹt khi đồ thị có vòng. (Thêm hạng «số bước vượt ô kề»
    # làm khoá chính cho kết quả y hệt trên 4.000 đồ thị thử 02/12 ⇒ không thêm.)
    canh = sorted((e["a"], e["b"], e["n"]) for e in bd.canh_cum)

    def _chi_phi(vt):
        return sum(w * max(abs(vt[a][0] - vt[b][0]), abs(vt[a][1] - vt[b][1])) for a, b, w in canh)

    tot = _chi_phi(o)
    for _ in range(VONG_CAI_THIEN):
        co_doi = False
        for s in thu_tu:
            if not ke[s]:
                continue
            for cr in o_luoi:
                cu = o[s]
                if cr == cu:
                    continue
                khac = next((t for t in thu_tu if o[t] == cr), None)
                o[s] = cr
                if khac is not None:
                    o[khac] = cu
                cp = _chi_phi(o)
                if cp < tot:
                    tot, co_doi = cp, True
                else:
                    o[s] = cu
                    if khac is not None:
                        o[khac] = cr
        if not co_doi:
            break
    return o


def json_canvas(nodes: list, edges: list) -> str:
    """Chuỗi JSON Canvas ĐÚNG từng byte như Obsidian tự ghi lại.

    Vì sao (đo trên Obsidian thật 02/12/2026): chỉ cần MỞ một canvas là Obsidian ghi lại tệp theo kiểu riêng — mỗi nút/cạnh một
    dòng JSON gọn, thụt bằng tab, mảng rỗng là `[]`, KHÔNG có dòng trống cuối tệp. Tệp sinh theo kiểu khác (vd. `indent`) bị
    ghi lại ⇒ mã băm trong manifest lệch ⇒ lượt sinh sau coi là «sửa tay», cất `.bak` vô ích mỗi lần. Tệp đã đúng kiểu này thì
    mở hay ghi đè khi Obsidian đang mở đều giữ nguyên byte (đã thử cả hai)."""
    def _mang(ds: list) -> str:
        if not ds:
            return "[]"
        return "[\n\t\t" + ",\n\t\t".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in ds) + "\n\t]"
    return '{\n\t"nodes":%s,\n\t"edges":%s\n}' % (_mang(nodes), _mang(edges))


def _hop(pos: dict, so: int) -> tuple:
    x, y, r, c = pos[so]
    return x + r / 2.0, y + c / 2.0


def canvas_chu_de(bd: BanDo, ten_so_do: dict | None = None) -> str:
    """Bản đồ chủ đề: mỗi nhóm một khung, chủ đề xếp VÒNG trong khung, ĐƯỜNG NỐI giữa hai chủ đề chung ≥ 2 nguồn (số trên đường =
    số nguồn chung), đường nối giữa các khung, và trong mỗi khung một nút 📎 mở sơ đồ trích dẫn của nhóm.
    `ten_so_do`: {số nhóm (0 = riêng lẻ): tên tệp canvas sơ đồ trích dẫn}; None ⇒ tự tính."""
    if ten_so_do is None:
        ten_so_do = {sd.so: sd.ten for sd in danh_sach_so_do(bd)}
    nodes: list = []
    pos: dict = {}                       # {số nhóm (0 = riêng lẻ): (x, y, rộng, cao)}
    cum_theo_so = {c.so: c for c in bd.cum}
    bo_cuc = {c.so: _bo_cuc_khung(bd, c.thanh_vien, True, c.so in ten_so_do) for c in bd.cum}
    luoi = _dat_luoi(bd)
    khoi = [(so, cum_theo_so[so].thanh_vien) for so in sorted(luoi, key=lambda s: (luoi[s][1], luoi[s][0]))]
    # Lưới: mỗi cột rộng bằng khung rộng nhất của cột, mỗi hàng cao bằng khung cao nhất của hàng; khung căn giữa ô
    # ⇒ khung cùng hàng/cùng cột thẳng hàng, đường nối giữa hai ô kề nhau ngắn và không cắt khung khác.
    rong_cot: dict = {}
    cao_hang: dict = {}
    for so, (c, r) in luoi.items():
        rong_cot[c] = max(rong_cot.get(c, 0), bo_cuc[so][0])
        cao_hang[r] = max(cao_hang.get(r, 0), bo_cuc[so][1])
    x_cot, y_hang = {}, {}
    x = y = 0
    for c in sorted(rong_cot):
        x_cot[c], x = x, x + rong_cot[c] + KHE_NHOM_X
    for r in sorted(cao_hang):
        y_hang[r], y = y, y + cao_hang[r] + KHE_NHOM_Y
    for so, (c, r) in luoi.items():
        rong, cao = bo_cuc[so][0], bo_cuc[so][1]
        pos[so] = (x_cot[c] + (rong_cot[c] - rong) // 2, y_hang[r] + (cao_hang[r] - cao) // 2, rong, cao)
    if bd.le:
        khoi.append((0, bd.le))
        bo_cuc[0] = _bo_cuc_khung(bd, bd.le, False, 0 in ten_so_do)
        pos[0] = (0, y, bo_cuc[0][0], bo_cuc[0][1])
    for so, tv in khoi:
        px, py, rong, cao = pos[so]
        if so == 0:
            nhan = "%s · %d chủ đề · chung < %d nguồn với chủ đề khác" % (NHOM_RIENG, len(tv), NGUONG_CHUNG)
            mau = None
        else:
            c = cum_theo_so[so]
            nhan = "%s · %d chủ đề · %s" % (c.nhan, len(tv), " · ".join(ten_ngan(s, 20) for s in c.dai_dien))
            mau = MAU_NHOM[(so - 1) % len(MAU_NHOM)]
        g = {"id": _id("nhom", so), "type": "group", "x": px, "y": py, "width": rong, "height": cao, "label": nhan}
        if mau:
            g["color"] = mau
        nodes.append(g)
    for so, _ in khoi:
        lk = bo_cuc[so][3]
        if lk:
            nodes.append({"id": _id("lien-ket-so-do", so), "type": "text",
                          "text": "📎 [[%s.canvas|Sơ đồ trích dẫn — %s]]" % (ten_so_do[so], cum_theo_so[so].nhan if so else "chủ đề riêng lẻ"),
                          "x": pos[so][0] + lk[0], "y": pos[so][1] + lk[1], "width": lk[2], "height": LINK_CAO})
    tam_nut: dict = {}
    for so, _ in khoi:
        px, py = pos[so][0], pos[so][1]
        for s, rx, ry in bo_cuc[so][2]:
            nut = {"id": _id("chu-de", s), "type": "text", "text": _nhan_nut_chu_de(bd, s),
                   "x": px + rx, "y": py + ry, "width": NUT_RONG, "height": NUT_CAO}
            m = _mau_nut(bd, s)
            if m:
                nut["color"] = m
            nodes.append(nut)
            tam_nut[s] = (px + rx + NUT_RONG / 2.0, py + ry + NUT_CAO / 2.0)
    nodes.append({"id": _id("chu-giai"), "type": "text", "x": 0, "y": -(CHU_GIAI_CAO + 90), "width": CHU_GIAI_RONG, "height": CHU_GIAI_CAO,
                  "text": ("# Bản đồ chủ đề\n"
                           "Mỗi **khung** là một NHÓM chủ đề chung nhiều nguồn chứng cứ (gom tự động theo số nguồn chung, không theo chuyên khoa). "
                           "**Đường giữa hai chủ đề** = hai chủ đề chung ≥ %d nguồn (số trên đường = số nguồn chung); **đường giữa hai khung** "
                           "ghi số nguồn nối hai nhóm. Đường **đỏ** = trong các nguồn chung có nguồn đã rút/quan ngại; **cam** = có nguồn mà hai chủ đề "
                           "ra quyết định ĐỐI NGHỊCH (một bên «Áp dụng ngay», một bên «Chưa đủ thay đổi»).\n\n"
                           "🔴 viền đỏ = chủ đề có nguồn đã rút/quan ngại · 🟠 viền cam = có nguồn bị hai chủ đề nhìn ĐỐI NGHỊCH. "
                           "📎 trong mỗi khung mở **sơ đồ trích dẫn** của nhóm: chủ đề ↔ từng nguồn ↔ chủ đề nhóm khác.\n\n"
                           "Chung nguồn ≠ chung kết luận; sơ đồ chỉ TRÌNH BÀY, không đổi quyết định hay mức chứng cứ. "
                           "Ctrl/Cmd + bấm tên để mở ghi chú. %s." % (NGUONG_CHUNG, CUNG_CO_KIEM_CHUNG))})
    edges: list = []
    for e in bd.canh_cum:
        nhan = "%d nguồn chung" % e["n"] + (" · %d đối nghịch" % e["nghich"] if e["nghich"] else "")
        edges.append(_canh_canvas(_id("canh-cum", e["a"], e["b"]), _id("nhom", e["a"]), _hop(pos, e["a"]), _id("nhom", e["b"]),
                                  _hop(pos, e["b"]), nhan, MAU_RUT if e["rut"] else (MAU_LECH if e["nghich"] else None)))
    for (a, b), e in sorted(bd.canh.items()):
        if e["n"] < NGUONG_CHUNG or bd.nhom_cua.get(a) != bd.nhom_cua.get(b) or bd.nhom_cua.get(a, NHOM_RIENG) == NHOM_RIENG:
            continue
        edges.append(_canh_canvas(_id("canh-cd", a, b), _id("chu-de", a), tam_nut[a], _id("chu-de", b), tam_nut[b], str(e["n"]),
                                  MAU_RUT if e["rut"] else (MAU_LECH if e["nghich"] else None), ti_le=(NUT_RONG + KHE, NUT_CAO + KHE)))
    return json_canvas(nodes, edges)


def canvas_de_tai(bd: BanDo, de_tai: list) -> str:
    """Đề tài (trái) → nguồn tài liệu tham khảo CÓ hồ sơ trong kho (giữa) → chủ đề lâm sàng cùng trích nguồn đó (phải)."""
    X0, X1, X2 = 0, 520, 1080
    RONG_DT, RONG_NG, RONG_CD = 380, 300, 320
    BUOC = NUT_CAO + KHE
    nodes: list = []
    edges: list = []
    da_ve_nguon: dict = {}
    chu_de_ve: dict = {}
    y = 0
    nguon_bd = bd.nguon
    for d in sorted(de_tai, key=lambda x: x.ma):
        ds = []
        for ten, rut, cd in d.nguon:
            ds.append((ten, bool(rut), tuple(s for s in cd if s in bd.chu_de)))
        ds.sort(key=lambda x: (not x[1], -len(x[2]), x[0]))
        hien = ds[:TOI_DA_NGUON_DE_TAI]
        n_rut = sum(1 for _, r, _ in ds if r)
        cho = max(1, len(hien))
        dong = ["**[[%s]]**" % d.ma, "Khâu đang mở: %s" % (d.khau or ("⚪ không đo được" if not d.do_duoc else "—")),
                "TLTK: %d · có hồ sơ trong kho: %d · đã rút/quan ngại: %d" % (d.so_tltk, len(ds), n_rut)]
        if len(ds) > len(hien):
            dong.append("(vẽ %d/%d nguồn, ưu tiên nguồn đã rút rồi nguồn nhiều chủ đề; còn lại xem ghi chú đề tài)" % (len(hien), len(ds)))
        nut_dt = {"id": _id("de-tai", d.ma), "type": "text", "text": "\n\n".join(dong), "x": X0, "y": y + max(0, (cho * BUOC - 190) // 2),
                  "width": RONG_DT, "height": 190}
        if n_rut:
            nut_dt["color"] = MAU_RUT
        nodes.append(nut_dt)
        for i, (ten, rut, cd) in enumerate(hien):
            if ten not in da_ve_nguon:
                n = nguon_bd.get(ten)
                nen = any(ten == t for t, _ in bd.nen)
                phu = ("nguồn nền · %d chủ đề" % len(cd)) if nen else ("%d chủ đề" % len(cd))
                nut = {"id": _id("nguon", ten), "type": "text", "x": X1, "y": y + i * BUOC, "width": RONG_NG, "height": NUT_CAO,
                       "text": "%s[[%s]]\n%s · %s" % ("🔴 " if rut else "", ten, _gon(n.tieu_de if n else "", 70), phu)}
                if rut:
                    nut["color"] = MAU_RUT
                nodes.append(nut)
                da_ve_nguon[ten] = nut["id"]
                if not nen:
                    for s in cd:
                        chu_de_ve.setdefault(s, set()).add(ten)
            e = {"id": _id("dt-nguon", d.ma, ten), "fromNode": _id("de-tai", d.ma), "fromSide": "right", "toNode": da_ve_nguon[ten], "toSide": "left"}
            if rut:
                e["color"] = MAU_RUT
            edges.append(e)
        y += max(cho * BUOC, 190 + KHE) + KHE_NHOM_Y // 3
    cd_xep = sorted(chu_de_ve, key=lambda s: (-len(chu_de_ve[s]), s))[:TOI_DA_CHU_DE_DE_TAI]
    cd_ve = set(cd_xep)
    for i, s in enumerate(cd_xep):
        nut = {"id": _id("chu-de-dt", s), "type": "text", "text": _nhan_nut_chu_de(bd, s), "x": X2, "y": i * BUOC, "width": RONG_CD, "height": NUT_CAO}
        m = _mau_nut(bd, s)
        if m:
            nut["color"] = m
        nodes.append(nut)
    for ten in sorted(da_ve_nguon):
        for s in sorted(chu_de_ve_nguon(bd, ten)):
            if s in cd_ve:
                edges.append({"id": _id("nguon-cd", ten, s), "fromNode": da_ve_nguon[ten], "fromSide": "right",
                              "toNode": _id("chu-de-dt", s), "toSide": "left"})
    nodes.append({"id": _id("chu-giai-dt"), "type": "text", "x": 0, "y": -300, "width": 900, "height": 230,
                  "text": ("# Bản đồ đề tài\n"
                           "**Trái:** đề tài nghiên cứu G0–G10 · **giữa:** nguồn trong danh mục tài liệu tham khảo của đề tài mà kho chứng cứ CÓ hồ sơ · "
                           "**phải:** chủ đề lâm sàng cùng trích nguồn đó.\n\n"
                           "Dùng để biết một nguồn bị rút hay đổi quyết định sẽ lan tới đề tài nào và chủ đề nào. 🔴 = đã rút/quan ngại. "
                           "Nguồn «nền» (quá nhiều chủ đề cùng trích) được vẽ nhưng không nối tới từng chủ đề. "
                           "Chỉ TRÌNH BÀY; chữ ký cổng và duyệt đề cương vẫn ở hệ G0–G10. %s." % CUNG_CO_KIEM_CHUNG)})
    return json_canvas(nodes, edges)


def chu_de_ve_nguon(bd: BanDo, ten: str) -> list:
    """Chủ đề hiện hành cùng trích một nguồn (rỗng nếu nguồn là nguồn nền hoặc không có)."""
    n = bd.nguon.get(ten)
    if n is None or any(ten == t for t, _ in bd.nen):
        return []
    return sorted({s for s, _, _ in n.dong if s in bd.chu_de})


# ───────────────────────────── sơ đồ trích dẫn của từng nhóm ─────────────────────────────
@dataclass
class SoDo:
    so: int                         # số nhóm; 0 = riêng lẻ
    nhan: str                       # «Nhóm 03» | «Riêng lẻ»
    ten: str                        # tên tệp canvas (không đuôi), dùng làm đích liên kết
    chu_de: list                    # chủ đề ở cột trái
    nguon: list                     # [(tên nguồn, [chủ đề trong nhóm], [chủ đề ngoài nhóm])] đã chọn để vẽ
    tong_nguon: int                 # số nguồn đủ điều kiện trước khi cắt trần


def _ten_tep_an_toan(s: str) -> str:
    """Tên tệp dùng được làm đích `[[…]]`: thay ký tự hệ tệp/Obsidian cấm hoặc làm gãy liên kết (\\ / : * ? \" < > | # ^ [ ])."""
    t = re.sub(r'[\\/:*?"<>|#^\[\]]', "-", str(s))
    return re.sub(r"\s+", " ", t).strip(" .-")


def ten_canvas_nhom(c: Cum) -> str:
    """«Nhóm nguồn — <chủ đề đại diện bỏ hậu tố ngày>»; KHÔNG mang số nhóm. Số nhóm xếp theo cỡ nên một nhóm lớn lên là cả dãy đổi số ⇒ đổi
    tên hàng loạt tệp trên OneDrive và gãy liên kết của bác sĩ (22/12/2026). Số vẫn hiện ở tiêu đề và bảng. Tên đủ, không cắt: hai nhóm
    có đại diện trùng 40 ký tự đầu sẽ ghi đè nhau."""
    if not c.dai_dien:
        return c.nhan
    return _ten_tep_an_toan("Nhóm nguồn — %s" % re.sub(r"_\d{8}$", "", str(c.dai_dien[0])))


def _chon_nguon(bd: BanDo, thanh_vien: list) -> tuple:
    """Nguồn vẽ trong sơ đồ của một nhóm: được ≥ 2 chủ đề của nhóm cùng trích, HOẶC nối một chủ đề của nhóm sang chủ đề ngoài nhóm.
    Nguồn nền không vẽ (nối mọi thứ). Ưu tiên khi vượt trần: nguồn đã rút/quan ngại → nhiều chủ đề trong nhóm → nhiều chủ đề ngoài.
    Trả về (đã chọn, tổng số đủ điều kiện)."""
    tv = set(thanh_vien)
    nen = {t for t, _ in bd.nen}
    ung = []
    for ten in sorted(bd.chu_de_cua):
        if ten in nen:
            continue
        ts = bd.chu_de_cua[ten]
        trong = [s for s in ts if s in tv]
        ngoai = [s for s in ts if s not in tv]
        if trong and (len(trong) >= 2 or ngoai):
            ung.append((ten, trong, ngoai))
    ung.sort(key=lambda x: (not bd.nguon[x[0]].rut, -len(x[1]), -len(x[2]), x[0]))
    return ung[:TOI_DA_NGUON_NHOM], len(ung)


def danh_sach_so_do(bd: BanDo) -> list:
    """Mỗi nhóm một sơ đồ trích dẫn; thêm một sơ đồ «riêng lẻ» cho chủ đề riêng lẻ CÓ nguồn nối ra ngoài (không có thì không dựng)."""
    ra = []
    for c in bd.cum:
        chon, tong = _chon_nguon(bd, c.thanh_vien)
        ra.append(SoDo(c.so, c.nhan, ten_canvas_nhom(c), list(c.thanh_vien), chon, tong))
    if bd.le:
        chon, tong = _chon_nguon(bd, bd.le)
        co = sorted({s for _, trong, _ in chon for s in trong})
        if co:
            ra.append(SoDo(0, NHOM_RIENG, TEN_CANVAS_LE, co, chon, tong))
    return ra


def _tb(ds: list, mac_dinh: float) -> float:
    return sum(ds) / len(ds) if ds else mac_dinh


def _trong_tam(trai: list, giua: list, ke_trai: dict, ke_giua: dict) -> tuple:
    """Sắp hai cột theo TRỌNG TÂM (kiểu Sugiyama) để đường nối ít cắt nhau: nguồn xếp theo vị trí trung bình của các chủ đề trích nó,
    rồi chủ đề xếp theo vị trí trung bình các nguồn của nó; lặp VONG_TRONG_TAM lượt. Hoà ⇒ giữ thứ tự lượt trước, rồi theo tên."""
    for _ in range(VONG_TRONG_TAM):
        vt = {s: i for i, s in enumerate(trai)}
        cu = {t: i for i, t in enumerate(giua)}
        giua = sorted(giua, key=lambda t: (_tb([vt[s] for s in ke_giua[t]], len(trai)), cu[t], t))
        vt_g = {t: i for i, t in enumerate(giua)}
        trai = sorted(trai, key=lambda s: (_tb([vt_g[t] for t in ke_trai[s]], len(giua)), vt[s], s))
    return trai, giua


def _xep_doc(muc_tieu: list, buoc: int) -> dict:
    """{tên: y}: mỗi nút muốn nằm ở y mục tiêu (ngang trọng tâm các nguồn của nó); xếp theo mục tiêu, đẩy xuống khi chồng nút trên."""
    ra: dict = {}
    truoc = None
    for ten, y in sorted(muc_tieu, key=lambda x: (x[1], x[0])):
        if truoc is not None and y < truoc + buoc:
            y = truoc + buoc
        ra[ten] = y
        truoc = y
    return ra


def _mau_quyet_dinh(decs: set) -> str | None:
    """Màu đường chủ đề — nguồn theo quyết định của CHỦ ĐỀ đó với nguồn đó (xám = «Chưa đủ thay đổi» hoặc không ghi)."""
    if {"apply", "notyet"} <= decs:
        return MAU_LECH
    if "apply" in decs:
        return MAU_AP_DUNG
    if "consider" in decs:
        return MAU_CAN_NHAC
    return None


def _dec(bd: BanDo, ten: str, slug: str) -> set:
    return {d for s, d, _ in bd.nguon[ten].dong if s == slug}


def canvas_nhom(bd: BanDo, sd: SoDo, cua_chu_de: dict) -> str:
    """Sơ đồ trích dẫn của MỘT nhóm: chủ đề của nhóm (trái) — nguồn chung/nguồn cầu nối (giữa) — chủ đề nhóm khác cùng trích (phải).
    Đường tô theo quyết định của chủ đề với nguồn; nguồn ghi 🔴 rút/quan ngại, 🇻🇳 có bản tóm tắt tiếng Việt. `cua_chu_de`:
    {slug: (tên canvas, nhãn nhóm)} để chủ đề nhóm khác có liên kết ↗ sang sơ đồ của nhóm đó."""
    ke_giua = {ten: list(trong) for ten, trong, _ in sd.nguon}
    ke_trai: dict = {s: [] for s in sd.chu_de}
    ke_phai: dict = {}
    for ten, trong, ngoai in sd.nguon:
        for s in trong:
            ke_trai.setdefault(s, []).append(ten)
        for s in ngoai:
            ke_phai.setdefault(s, []).append(ten)
    trai, giua = _trong_tam(list(sd.chu_de), [t for t, _, _ in sd.nguon], ke_trai, ke_giua)
    phai_tat_ca = sorted(ke_phai, key=lambda s: (-len(ke_phai[s]), s))
    phai = phai_tat_ca[:TOI_DA_NGOAI_NHOM]
    buoc_ng = CAO_NGUON_NHOM + KHE
    y_ng = {t: i * buoc_ng for i, t in enumerate(giua)}

    def _muc_tieu(ds):
        tam = [y_ng[t] + CAO_NGUON_NHOM // 2 for t in ds]
        return (sum(tam) // len(tam) if tam else len(giua) * buoc_ng) - NUT_CAO // 2

    y_trai = _xep_doc([(s, _muc_tieu(ke_trai.get(s, []))) for s in trai], NUT_CAO + KHE)
    y_phai = _xep_doc([(s, _muc_tieu(ke_phai[s])) for s in phai], NUT_CAO + KHE)
    la_nhom = sd.so != 0
    nodes: list = []
    id_trai = {s: _id("sd-cd", sd.ten, s) for s in trai}
    id_giua = {t: _id("sd-ng", sd.ten, t) for t in giua}
    id_phai = {s: _id("sd-ngoai", sd.ten, s) for s in phai}
    for s in trai:
        nut = {"id": id_trai[s], "type": "text", "text": _nhan_nut_chu_de(bd, s), "x": COT_NHOM_X[0], "y": y_trai[s],
               "width": NUT_RONG, "height": NUT_CAO}
        m = _mau_nut(bd, s)
        if m:
            nut["color"] = m
        nodes.append(nut)
    for ten, trong, ngoai in sorted(sd.nguon, key=lambda x: y_ng[x[0]]):
        n = bd.nguon[ten]
        nut = {"id": id_giua[ten], "type": "text", "x": COT_NHOM_X[1], "y": y_ng[ten], "width": RONG_NGUON_NHOM, "height": CAO_NGUON_NHOM,
               "text": "%s%s[[%s]]\n%s\n%d chủ đề %s · %d ngoài" % (
                   "🔴 " if n.rut else "", "🇻🇳 " if n.tom_tat else "", ten, _gon(n.tieu_de, 44), len(trong),
                   "trong nhóm" if la_nhom else "riêng lẻ", len(ngoai))}
        if n.rut:
            nut["color"] = MAU_RUT
        nodes.append(nut)
    for s in phai:
        dich = cua_chu_de.get(s)
        co = ("🔴 " if s in bd.rut else "") + ("🟠 " if s in bd.nghich else "")
        di = ("↗ [[%s.canvas|%s]]" % dich) if dich else bd.nhom_cua.get(s, NHOM_RIENG)
        nut = {"id": id_phai[s], "type": "text", "text": "%s[[%s]]\n%s" % (co, s, di), "x": COT_NHOM_X[2], "y": y_phai[s],
               "width": NUT_RONG, "height": NUT_CAO}
        m = _mau_nut(bd, s)
        if m:
            nut["color"] = m
        nodes.append(nut)
    chu_giai_cao = 380
    nodes.append({"id": _id("sd-chu-giai", sd.ten), "type": "text", "x": 0, "y": -(chu_giai_cao + 80),
                  "width": COT_NHOM_X[2] + NUT_RONG, "height": chu_giai_cao,
                  "text": ("# %s — sơ đồ trích dẫn\n"
                           "**Trái:** %d chủ đề %s · **giữa:** nguồn được ≥ 2 chủ đề ấy cùng trích, hoặc nối sang chủ đề khác · "
                           "**phải:** chủ đề %s cùng trích các nguồn đó (↗ mở sơ đồ của nhóm kia).\n\n"
                           "**Màu đường** = quyết định của CHỦ ĐỀ ở đầu kia với nguồn đó: xanh lá «Áp dụng ngay» · xanh lơ «Cân nhắc chọn lọc» · "
                           "xám «Chưa đủ thay đổi» · cam = cùng chủ đề ghi cả «Áp dụng ngay» lẫn «Chưa đủ thay đổi». Một nguồn có cả đường xanh lá "
                           "lẫn đường xám = hai chủ đề nhìn ĐỐI NGHỊCH — đọc lại nguồn.\n\n"
                           "🔴 = nguồn đã rút/quan ngại · 🇻🇳 = hồ sơ nguồn có bản tóm tắt chứng cứ tiếng Việt đầy đủ.\n\n"
                           "Vẽ %d/%d nguồn (ưu tiên nguồn đã rút, rồi nguồn nhiều chủ đề trong nhóm) · %d/%d chủ đề ngoài; nguồn nền "
                           "(> %d chủ đề cùng trích) không vẽ. Chung nguồn ≠ chung kết luận — chỉ trình bày, không đổi quyết định hay mức chứng cứ. "
                           "[[%s.canvas|← Bản đồ chủ đề]] · [[%s]]. %s.") % (
                      sd.nhan if la_nhom else "Chủ đề riêng lẻ", len(trai), "của nhóm" if la_nhom else "riêng lẻ (chưa chung đủ %d nguồn với chủ đề nào)" % NGUONG_CHUNG,
                      "nhóm khác" if la_nhom else "khác", len(giua), sd.tong_nguon, len(phai), len(phai_tat_ca), TRAN_NGUON_NEN,
                      TEN_CANVAS_CHU_DE, TEN_TRANG, CUNG_CO_KIEM_CHUNG)})
    edges: list = []
    for ten, trong, ngoai in sd.nguon:
        for s in trong:
            edges.append(_canh_canvas(_id("sd-e1", sd.ten, s, ten), id_trai[s], (0, 0), id_giua[ten], (1, 0),
                                      mau=_mau_quyet_dinh(_dec(bd, ten, s))))
        for s in ngoai:
            if s in id_phai:
                edges.append(_canh_canvas(_id("sd-e2", sd.ten, ten, s), id_giua[ten], (0, 0), id_phai[s], (1, 0),
                                          mau=_mau_quyet_dinh(_dec(bd, ten, s))))
    return json_canvas(nodes, edges)


# ───────────────────────────── liên kết Obsidian thật ─────────────────────────────
def lien_quan(bd: BanDo, slug: str) -> list:
    """Hàng xóm của một chủ đề theo số nguồn chung: [(slug, số nguồn chung, số nguồn khác quyết định/mức)]."""
    ra = []
    for (a, b), e in bd.canh.items():
        if slug == a:
            ra.append((b, e["n"], e["khac"], e["nghich"]))
        elif slug == b:
            ra.append((a, e["n"], e["khac"], e["nghich"]))
    ra.sort(key=lambda x: (-x[1], -x[3], -x[2], x[0]))
    return ra


def _nhan_mm_ghi_chu(ten: str) -> tuple:
    """(nhãn nút Mermaid, bấm được?). Nhãn TRÙNG tên ghi chú thì Obsidian cho bấm mở (lớp `internal-link`); tên có ký tự cú pháp
    Mermaid thì rút gọn an toàn và không gắn liên kết (thà không bấm được còn hơn sơ đồ gãy)."""
    return (ten, True) if _mm(ten, 500) == ten else (_mm(ten_ngan(ten, 40), 40), False)


def _ket_mm(L: list, mau_canh: list, nut_lk: list, nut_tam: str) -> list:
    """Đuôi khối Mermaid chung: tô đường theo màu, đánh dấu nút trung tâm, gắn liên kết Obsidian."""
    for i, m in enumerate(mau_canh):
        if m:
            L.append("    linkStyle %d stroke:%s,stroke-width:3px" % (i, MAU_HEX[m]))
    L.append("    classDef trung_tam fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#111")
    L.append("    class %s trung_tam" % nut_tam)
    if nut_lk:
        L.append("    class %s internal-link" % ",".join(nut_lk))
    L.append("```")
    return L


TOI_DA_NGUON_NEU_TEN = 3       # số nguồn chung nêu tên cho mỗi chủ đề liên quan
NHAN_QD = {"apply": "áp dụng ngay", "consider": "cân nhắc chọn lọc", "notyet": "chưa đủ để đổi thực hành"}


def _qd(ds: set) -> str:
    return " và ".join(NHAN_QD.get(d, "chưa ghi quyết định") for d in sorted(ds, key=lambda x: list(NHAN_QD).index(x) if x in NHAN_QD else 9))


def _dung_khac_nhau(bd: BanDo, a: str, b: str, ds_nguon: list) -> list:
    """[(nguồn, quyết định của a, quyết định của b, đối nghịch?)] — chỉ nguồn hai bên quyết định KHÁC nhau; đối nghịch xếp trước."""
    ra = []
    for t in ds_nguon:
        x, y = _dec(bd, t, a), _dec(bd, t, b)
        if x != y:
            ra.append((t, x, y, ("apply" in x and "notyet" in y) or ("notyet" in x and "apply" in y)))
    return sorted(ra, key=lambda r: (not r[3], r[0]))


def dong_lien_quan(bd: BanDo, slug: str, cua_chu_de: dict | None = None) -> list:
    """Mục «Chủ đề liên quan» của một chủ đề (rỗng nếu chủ đề không thuộc bản đồ — vd. bản cũ): mỗi chủ đề nói dùng chung chứng cứ VỀ VIỆC GÌ
    và hai bên kết luận khác nhau ở đâu (bác sĩ 22/12/2026: «Nhóm 19», tên tệp và bảng số nguồn chung «không thể hiểu là đang trình bày
    gì»). `cua_chu_de`: {slug: (tên canvas, nhãn)} ⇒ liên kết tới sơ đồ trích dẫn của nhóm."""
    if slug not in bd.chu_de:
        return []
    kq = lien_quan(bd, slug)
    L = ["## Chủ đề liên quan", ""]
    if not kq:
        return L + ["Chưa chủ đề nào khác trong kho dùng chung chứng cứ với trang này. Điều đó không có nghĩa là không liên quan về lâm sàng.", ""]
    L += ["Các chủ đề dưới đây dựa vào cùng chứng cứ với trang này. Đọc thêm khi người bệnh có cả hai vấn đề, hoặc khi hai trang kết luận khác "
          "nhau về cùng một nguồn.", ""]
    hien = kq[:TOI_DA_LIEN_QUAN]
    for s, n, _, _ in hien:
        ds = list(bd.canh[_khoa_cap(slug, s)]["nguon"])
        khac = _dung_khac_nhau(bd, slug, s, ds)
        uu = [r[0] for r in khac] + [t for t in ds if t not in {r[0] for r in khac}]
        neu = "; ".join("%s ([[%s]])" % (_y_dau(bd.nguon[t].tieu_de) if t in bd.nguon and bd.nguon[t].tieu_de else "nguồn", t) for t in uu[:TOI_DA_NGUON_NEU_TEN])
        them = n - min(n, TOI_DA_NGUON_NEU_TEN)
        L.append("- **[[%s]]**" % s)
        L.append("    - *Cùng dựa vào:* %s%s." % (neu.rstrip("."), (" và %d nguồn khác" % them) if them > 0 else ""))
        if khac:
            cau = "; ".join("[[%s]] trang này ghi «%s», trang kia ghi «%s»" % (t, _qd(x), _qd(y)) for t, x, y, _ in khac[:TOI_DA_NGUON_NEU_TEN])
            nghich = any(r[3] for r in khac)
            L.append("    - %s %s%s. %s" % (
                "🟠 *Kết luận ngược nhau:*" if nghich else "*Dùng ở mức khác nhau:*", cau,
                (" và %d nguồn khác" % (len(khac) - TOI_DA_NGUON_NEU_TEN)) if len(khac) > TOI_DA_NGUON_NEU_TEN else "",
                "Đọc lại nguồn, xem hai bên có nói về cùng nhóm người bệnh và cùng kết cục không." if nghich else
                "Thường do nhóm người bệnh hoặc kết cục khác nhau."))
    L.append("")
    if len(kq) > len(hien):
        L += ["Còn %d chủ đề khác dùng chung ít nguồn hơn." % (len(kq) - len(hien)), ""]
    dich = (cua_chu_de or {}).get(slug)
    L += ["*Xem bằng sơ đồ: %s[[%s]].*" % (("[[%s.canvas|chủ đề này và từng nguồn dùng chung]] · " % dich[0]) if dich else "", TEN_TRANG), ""]
    return L


def so_do_mm_nguon(bd: BanDo, ten: str) -> list:
    """Sơ đồ Mermaid «trích cùng» của một nguồn: HÌNH SAO — nguồn ở giữa, ≤ 6 nguồn được ≥ 2 chủ đề trích CÙNG nó chia hai phía (số
    trên đường = số chủ đề chung; đỏ = nguồn kia đã rút/quan ngại; bấm tên để mở). Phía CHỦ ĐỀ không vẽ ở đây: hồ sơ nguồn đã có
    «Sơ đồ — cùng nguồn» (nguồn → quyết định → chủ đề, kèm mức chứng cứ) — vẽ lại là trùng (pytest toàn bộ 02/12/2026 bắt được hai
    khối cùng nội dung). Rỗng nếu không có cặp trích cùng."""
    tat_ca = bd.cap_cung_trich.get(ten) or []
    cung = tat_ca[:TOI_DA_LIEN_QUAN_MM]
    if not cung:
        return []
    L = ["```mermaid", "flowchart LR"]
    lk = []
    nhan, bam = _nhan_mm_ghi_chu(ten)
    L.append('    S0(("%s"))' % nhan)
    if bam:
        lk.append("S0")
    for i, (t, _) in enumerate(cung, 1):
        nhan, bam = _nhan_mm_ghi_chu(t)
        L.append('    N%d["%s"]' % (i, nhan))
        if bam:
            lk.append("N%d" % i)
    if len(tat_ca) > len(cung):
        L.append('    NK["… và %d nguồn khác"]' % (len(tat_ca) - len(cung)))
    mau = []
    for i, (t, k) in enumerate(cung, 1):
        if i % 2:                                   # lẻ sang trái, chẵn sang phải ⇒ sao cân hai phía
            L.append("    N%d ---|%d chủ đề chung| S0" % (i, k))
        else:
            L.append("    S0 ---|%d chủ đề chung| N%d" % (k, i))
        mau.append(MAU_RUT if bd.nguon[t].rut else None)
    if len(tat_ca) > len(cung):
        L.append("    S0 -.- NK")
        mau.append(None)
    return _ket_mm(L, mau, lk, "S0")


def dong_cung_trich(bd: BanDo, ten: str, cua_nguon: dict | None = None) -> list:
    """Phần «kết nối» của một hồ sơ nguồn: dòng 📎 tới sơ đồ trích dẫn của (các) nhóm có vẽ nguồn này, rồi mục «Thường được trích
    cùng» (Mermaid hình sao + bảng). Rỗng nếu nguồn không nằm trên sơ đồ nhóm nào và không có cặp trích cùng.
    `cua_nguon`: {tên nguồn: [(tên canvas, nhãn)]}."""
    kq = bd.cap_cung_trich.get(ten) or []
    so_do = (cua_nguon or {}).get(ten) or []
    if not kq and not so_do:
        return []
    L = []
    if so_do:
        L.extend(["📎 Nguồn này trên **sơ đồ trích dẫn** (chủ đề ↔ từng nguồn, đường tô theo quyết định của từng chủ đề): " + " · ".join(
            "[[%s.canvas|%s]]" % (t, nh if nh != NHOM_RIENG else "chủ đề riêng lẻ") for t, nh in so_do), ""])
    if kq:
        L.extend(["## Thường được trích cùng", "",
                  "*Nguồn khác được ≥ 2 chủ đề trích CÙNG với nguồn này (thường là hướng dẫn và thử nghiệm làm nền cho nó). Số trên đường = số "
                  "chủ đề chung; đỏ = nguồn kia đã rút/quan ngại; bấm tên để mở. Trích cùng ≠ cùng kết luận.*", ""])
        L.extend(so_do_mm_nguon(bd, ten))
        L.append("")
        L.extend(_bang(["Nguồn", "Tiêu đề", "Chủ đề chung"], [["[[%s]]" % t, _tieu_de(bd, t, 80), str(k)] for t, k in kq[:TOI_DA_CUNG_TRICH]]))
        if len(kq) > TOI_DA_CUNG_TRICH:
            L.append("")
            L.append("… và %d nguồn khác chung ít chủ đề hơn." % (len(kq) - TOI_DA_CUNG_TRICH))
        L.append("")
    return L


# ───────────────────────────── trang «Bản đồ tổng quan» ─────────────────────────────
def _so_do_nhom(bd: BanDo) -> list:
    if not bd.cum:
        return []
    L = ["```mermaid", "flowchart LR"]
    for c in bd.cum:
        L.append('    N%d["%s · %d chủ đề<br/>%s"]' % (c.so, c.nhan, len(c.thanh_vien), _mm(" · ".join(ten_ngan(s, 16) for s in c.dai_dien), 54)))
    lech_idx = []
    for i, e in enumerate(bd.canh_cum):
        L.append("    N%d ---|%d nguồn%s| N%d" % (e["a"], e["n"], (" · %d đối nghịch" % e["nghich"]) if e["nghich"] else "", e["b"]))
        if e["nghich"]:
            lech_idx.append(i)
    for i in lech_idx:
        L.append("    linkStyle %d stroke:#e65100,stroke-width:3px" % i)
    L.append("    classDef nhom fill:#eceff1,stroke:#37474f,color:#111")
    L.append("    class %s nhom" % ",".join("N%d" % c.so for c in bd.cum))
    L.append("```")
    return L


def than_trang(bd: BanDo, de_tai: list | None, co_de_tai: bool, so_do: list | None = None) -> list:
    """Phần thân của «Bản đồ tổng quan» (bên gọi thêm khung YAML và chân trang). `so_do`: danh sách sơ đồ trích dẫn từng nhóm
    (None ⇒ tự tính)."""
    if so_do is None:
        so_do = danh_sach_so_do(bd)
    ten_so_do = {sd.so: sd.ten for sd in so_do}
    n_cd = len(bd.chu_de)
    n_canh_cd = sum(1 for (a, b), e in bd.canh.items()
                    if e["n"] >= NGUONG_CHUNG and bd.nhom_cua.get(a) == bd.nhom_cua.get(b) != NHOM_RIENG)
    L = ["# %s" % TEN_TRANG,
         "Nhìn **toàn cảnh** kho chứng cứ và các đề tài nghiên cứu: chủ đề nào gần nhau, nguồn nào nối các mảng, đề tài nghiên cứu chạm tới phần nào. "
         "Sinh tự động, một chiều, từ dữ liệu hệ đã có — **chỉ trình bày**: không đổi quyết định hay mức chứng cứ, không phải nguồn chứng cứ mới. "
         "%s." % CUNG_CO_KIEM_CHUNG, "",
         "## Mở nhanh", "",
         "- [[%s.canvas]] — **bản đồ chủ đề**: %d chủ đề hiện hành xếp thành %d nhóm chung nguồn, %d đường nối giữa các chủ đề trong nhóm "
         "(số trên đường = số nguồn chung); đường cam = nguồn chung bị hai chủ đề ra quyết định ĐỐI NGHỊCH; đỏ / viền đỏ = có nguồn đã rút/quan ngại."
         % (TEN_CANVAS_CHU_DE, n_cd, len(bd.cum), n_canh_cd)]
    if so_do:
        L.append("- **Sơ đồ trích dẫn từng nhóm** — chủ đề ↔ TỪNG nguồn (màu theo quyết định, 🔴 rút bài, 🇻🇳 có tóm tắt tiếng Việt) ↔ chủ đề nhóm khác: "
                 + " · ".join("[[%s.canvas|%s]]" % (sd.ten, sd.nhan if sd.so else "riêng lẻ") for sd in so_do))
    if co_de_tai:
        L.append("- [[%s.canvas]] — **bản đồ đề tài**: đề tài nghiên cứu → nguồn tài liệu tham khảo có hồ sơ → chủ đề lâm sàng cùng trích." % TEN_CANVAS_DE_TAI)
    L.extend(["- Mỗi **chủ đề** có mục «Chủ đề liên quan» và mỗi **nguồn** có mục «Thường được trích cùng» — đó là liên kết thật: mở **Local graph** "
              "(biểu tượng đồ thị ở góc ghi chú) để thấy hàng xóm gần nhất thay vì cả đồ thị.",
              "- Muốn Graph view gọn: bộ lọc `path:\"03 Chủ đề\" OR path:\"04 Bằng chứng\"` rồi bật «Existing files only»; nhóm theo thuộc tính `nhom_chu_de` "
              "trong bảng «Bảng canh chủ đề».", ""])
    L.append("## Các nhóm chủ đề")
    L.append("")
    if not bd.cum:
        L.append("Chưa có nhóm nào (chưa có hai chủ đề nào chung ≥ %d nguồn)." % NGUONG_CHUNG)
        L.append("")
    else:
        L.append("Gom bằng thuật toán gom cộng đồng tham lam (Clauset–Newman–Moore) trên số nguồn chung giữa các chủ đề hiện hành, TẤT ĐỊNH; "
                 "hai chủ đề «gần nhau» khi chung ≥ %d nguồn. Nhóm hình thành từ dữ liệu, KHÔNG phải chuyên khoa; tên «đại diện» là các chủ đề nối chặt nhất "
                 "trong nhóm." % NGUONG_CHUNG)
        L.append("")
        L.extend(_so_do_nhom(bd))
        L.append("")
        L.extend(_bang(["Nhóm", "Chủ đề", "Đại diện", "🔴", "🟠"], [
            [c.nhan, str(len(c.thanh_vien)), _gon(" · ".join(ten_ngan(s, 24) for s in c.dai_dien), 90),
             str(sum(1 for s in c.thanh_vien if s in bd.rut)) if any(s in bd.rut for s in c.thanh_vien) else "—",
             str(sum(1 for s in c.thanh_vien if s in bd.nghich)) if any(s in bd.nghich for s in c.thanh_vien) else "—"] for c in bd.cum]))
        L.append("")
        for c in bd.cum:
            L.append("> [!abstract]- %s · %d chủ đề · %s" % (c.nhan, len(c.thanh_vien), _gon(" · ".join(ten_ngan(s, 24) for s in c.dai_dien), 90)))
            if c.so in ten_so_do:
                L.append("> 📎 [[%s.canvas|Sơ đồ trích dẫn của %s]]" % (ten_so_do[c.so], c.nhan))
            if c.nguon_noi:
                L.append("> Nguồn nối nhiều chủ đề trong nhóm: " + "; ".join("[[%s]] (%d chủ đề)" % (t, k) for t, k in c.nguon_noi))
            for s in sorted(c.thanh_vien):
                L.append("> - [[%s]]%s%s — %s" % (s, " 🔴" if s in bd.rut else "", " 🟠" if s in bd.nghich else "",
                                                  _gon(bd.chu_de[s].cau_hoi, 110)))
            L.append("")
    L.append("## Chủ đề riêng lẻ (%d)" % len(bd.le))
    L.append("")
    if bd.le:
        L.append("Chưa chung đủ %d nguồn với chủ đề nào — chưa có nguồn nối, KHÔNG có nghĩa là không liên quan lâm sàng." % NGUONG_CHUNG)
        L.append("")
        for s in bd.le:
            gan = lien_quan(bd, s)
            L.append("- [[%s]]%s%s%s" % (s, " 🔴" if s in bd.rut else "", " 🟠" if s in bd.nghich else "",
                                         (" — gần nhất: [[%s]] (%d nguồn chung)" % (gan[0][0], gan[0][1])) if gan else " — chưa chung nguồn nào"))
    else:
        L.append("Không có — mọi chủ đề đều thuộc một nhóm.")
    L.append("")
    L.append("## Nguồn cầu nối (trải trên ≥ 2 nhóm)")
    L.append("")
    if bd.cau_noi:
        L.append("Nguồn mà các chủ đề cùng trích nằm ở nhiều nhóm khác nhau: nơi một thay đổi (rút bài, đổi khuyến cáo) lan sang nhóm khác. "
                 "🟠 = ở hai nhóm khác nhau, quyết định ĐỐI NGHỊCH (một bên «Áp dụng ngay», một bên «Chưa đủ thay đổi»).")
        L.append("")
        L.extend(_bang(["Nguồn", "Tiêu đề", "Chủ đề", "Nhóm", "Cờ"], [
            ["[[%s]]" % x["ten"], _gon(x["tieu_de"], 70), str(x["so_chu_de"]), str(x["so_cum"]),
             ("🔴 " if x["rut"] else "") + ("🟠" if x["nghich"] else "")] for x in bd.cau_noi[:TOI_DA_CAU_NOI]]))
        if len(bd.cau_noi) > TOI_DA_CAU_NOI:
            L.append("")
            L.append("… và %d nguồn cầu nối khác (xem «Lệch giữa các chủ đề» và «Bảng canh nguồn»)." % (len(bd.cau_noi) - TOI_DA_CAU_NOI))
    else:
        L.append("Không có nguồn nào nối hai nhóm.")
    L.append("")
    cap = sorted(((a, b, k) for a, ds in bd.cap_cung_trich.items() for b, k in ds if a < b), key=lambda x: (-x[2], x[0], x[1]))
    L.append("## Cặp trích dẫn đi cùng nhau")
    L.append("")
    if cap:
        L.append("Hai nguồn được ≥ 2 chủ đề trích CÙNG (thường là hướng dẫn và thử nghiệm làm nền cho nhau). Mỗi hồ sơ nguồn có mục «Thường được trích cùng» đầy đủ.")
        L.append("")
        L.extend(_bang(["Nguồn A", "Nguồn B", "Chủ đề chung"], [
            ["[[%s]] %s" % (a, _tieu_de(bd, a, 55)), "[[%s]] %s" % (b, _tieu_de(bd, b, 55)), str(k)] for a, b, k in cap[:TOI_DA_CAP_CUNG_TRICH]]))
        if len(cap) > TOI_DA_CAP_CUNG_TRICH:
            L.append("")
            L.append("… và %d cặp khác." % (len(cap) - TOI_DA_CAP_CUNG_TRICH))
    else:
        L.append("Chưa có cặp nguồn nào cùng xuất hiện trong ≥ 2 chủ đề.")
    L.append("")
    if bd.nen:
        L.append("## Nguồn nền (không dùng để gom nhóm)")
        L.append("")
        L.append("Được hơn %d chủ đề cùng trích — nối mọi chủ đề với mọi chủ đề nên không giúp phân biệt; vẫn hiện đầy đủ ở hồ sơ nguồn." % TRAN_NGUON_NEN)
        L.append("")
        for t, k in bd.nen:
            L.append("- [[%s]] — %d chủ đề — %s" % (t, k, _gon(bd.nguon[t].tieu_de, 90)))
        L.append("")
    L.append("## Đề tài nghiên cứu")
    L.append("")
    if de_tai is None:
        L.append("⚪ Lượt này không đo được lớp nghiên cứu (máy không có hệ G0–G10)%s." % (
            " — bản đồ đề tài giữ nguyên bản lần trước" if co_de_tai else ""))
    elif not de_tai:
        L.append("Không thấy đề tài thật nào trong `exports/` của máy này.")
    else:
        hang = []
        for d in sorted(de_tai, key=lambda x: x.ma):
            cd = {s for _, _, cds in d.nguon for s in cds if s in bd.chu_de}
            n_rut = sum(1 for _, r, _ in d.nguon if r)
            hang.append(["[[%s]]" % d.ma, _gon(d.khau or ("⚪ không đo được" if not d.do_duoc else "—"), 40), str(d.so_tltk), str(len(d.nguon)),
                         str(len(cd)), ("🔴 %d" % n_rut) if n_rut else "—"])
        L.extend(_bang(["Đề tài", "Khâu đang mở", "TLTK", "Có hồ sơ trong kho", "Chủ đề lâm sàng chạm tới", "Đã rút"], hang))
    L.extend(["", "## Cách đọc và giới hạn", "",
              "- **Chung nguồn ≠ chung kết luận.** Hai chủ đề trích cùng một nguồn có thể dùng nó cho hai câu hỏi khác nhau; hệ chỉ đặt cạnh, bác sĩ đọc lại nguồn rồi mới quyết.",
              "- **Nhóm do dữ liệu quyết định**, không do chuyên khoa: thêm/bớt chủ đề hoặc đổi nguồn có thể làm nhóm đổi chỗ — số nhóm (Nhóm 01…) xếp theo cỡ giảm dần.",
              "- **Chủ đề riêng lẻ** = chưa có nguồn nối, không phải «không liên quan». **Không đo được ≠ ổn**: thiếu hồ sơ nguồn thì không vẽ, không suy.",
              "- Chỉ tính bản HIỆN HÀNH của chủ đề. Mọi thứ ở đây sinh tự động — đừng sửa tay; ghi chú riêng đặt trong `Ghi chú của tôi/`."])
    return L


# ───────────────────────────── điểm vào ─────────────────────────────
def dung_ban_do(chu_de: list, nguon: list, de_tai: list | None = None, co_de_tai: bool | None = None) -> KetQua:
    """Toàn bộ sản phẩm bản đồ (thuần, tất định). `de_tai`: None = lớp nghiên cứu không đo được lượt này (không dựng bản đồ đề tài);
    `co_de_tai`: có đặt liên kết tới bản đồ đề tài ở trang tổng quan không (mặc định: có khi `de_tai` không None)."""
    bd = phan_tich(chu_de, nguon)
    co_dt = (de_tai is not None) if co_de_tai is None else co_de_tai
    so_do = danh_sach_so_do(bd)
    cua_chu_de = {s: (sd.ten, sd.nhan) for sd in so_do for s in sd.chu_de}
    cua_nguon: dict = {}
    for sd in so_do:
        for t, _, _ in sd.nguon:
            cua_nguon.setdefault(t, []).append((sd.ten, sd.nhan))
    cung_trich = {}
    for t in sorted(bd.chu_de_cua):
        dong = dong_cung_trich(bd, t, cua_nguon)
        if dong:
            cung_trich[t] = dong
    return KetQua(ban_do=bd, canvas_chu_de=canvas_chu_de(bd, {sd.so: sd.ten for sd in so_do}),
                  canvas_de_tai=canvas_de_tai(bd, de_tai) if (de_tai is not None and de_tai) else None,
                  than_trang=than_trang(bd, de_tai, co_dt, so_do),
                  lien_quan={s: dong_lien_quan(bd, s, cua_chu_de) for s in sorted(bd.chu_de)},
                  cung_trich=cung_trich,
                  nhom={s: bd.nhom_cua.get(s, NHOM_RIENG) for s in sorted(bd.chu_de)},
                  canvas_nhom={sd.ten: canvas_nhom(bd, sd, cua_chu_de) for sd in so_do})
