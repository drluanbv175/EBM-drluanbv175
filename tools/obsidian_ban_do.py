#!/usr/bin/env python3
"""Bản đồ tổng quan cho vault Obsidian — nhìn TOÀN CẢNH các chủ đề, các nguồn trích dẫn và đề tài nghiên cứu, KHÔNG cần plugin.

Vì sao có (02/12/2026, bác sĩ: «Obsidian có thể tạo sơ đồ liên kết giữa các vấn đề, giữa các trích dẫn để tôi có cái nhìn tổng
quát áp dụng cho thực hành lâm sàng và cho nghiên cứu y khoa»): Graph view gốc của Obsidian với ~2.800 ghi chú là một «cục len»
(đo thật 02/12: 117 chủ đề · 2.550 nguồn, 274 nguồn được ≥ 2 chủ đề cùng trích) — không thấy được chủ đề nào gần chủ đề nào,
nguồn nào nối các mảng, đề tài nghiên cứu chạm tới phần nào của kho chứng cứ. Module này dựng THÊM ba lớp nhìn, tất cả từ
dữ liệu hệ đã có:

1. **Bản đồ chủ đề** (Canvas): chủ đề được gom thành NHÓM theo số nguồn chung (thuật toán gom cộng đồng tham lam
   Clauset–Newman–Moore, số nguyên, TẤT ĐỊNH). Mỗi nhóm là một khung; đường nối giữa các khung ghi số nguồn chung; viền
   đỏ = chủ đề có nguồn đã rút/quan ngại; cam = có nguồn mà hai chủ đề ra quyết định ĐỐI NGHỊCH («Áp dụng ngay» ↔ «Chưa đủ thay đổi»;
   chênh nhẹ «Áp dụng» ↔ «Cân nhắc» chiếm 148/177 cặp lệch đo thật 02/12/2026 nên không tô — vẫn đủ ở «Lệch giữa các chủ đề»).
2. **Bản đồ đề tài** (Canvas): đề tài nghiên cứu G0–G10 → nguồn tài liệu tham khảo có hồ sơ trong kho → chủ đề lâm sàng
   cùng trích nguồn đó (nơi một nguồn bị rút sẽ lan tới).
3. **Trang «Bản đồ tổng quan»** + mục «Chủ đề liên quan» ở mỗi chủ đề + mục «Thường được trích cùng» ở mỗi nguồn: các liên
   kết Obsidian thật ⇒ Graph view/Local graph/Backlinks cho thấy hàng xóm gần nhất thay vì cả cục len.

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
NHOM_RIENG = "Riêng lẻ"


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
    canh: dict                      # {(a, b): {"n": int, "khac": int, "nghich": int, "nguon": [tên...]}} a < b, chỉ nguồn không phải nền
    cum: list
    le: list
    nen: list                       # [(tên nguồn, số chủ đề)]
    cau_noi: list
    nhom_cua: dict
    rut: set
    nghich: set                     # chủ đề có nguồn mà hai chủ đề ra quyết định ĐỐI NGHỊCH (Áp dụng ngay ↔ Chưa đủ thay đổi)
    canh_cum: list                  # [{"a": so, "b": so, "n": int, "nghich": int, "rut": bool}] đã lọc để vẽ
    cap_cung_trich: dict            # {tên nguồn: [(tên nguồn khác, số chủ đề chung)]}


@dataclass
class KetQua:
    ban_do: BanDo
    canvas_chu_de: str
    canvas_de_tai: str | None
    than_trang: list
    lien_quan: dict                 # {slug: [dòng markdown]}
    cung_trich: dict                # {tên nguồn: [dòng markdown]}
    nhom: dict                      # {slug: "Nhóm 03" | "Riêng lẻ"}


# ───────────────────────────── tiện ích ─────────────────────────────
def _id(*phan) -> str:
    return hashlib.sha256("|".join(str(p) for p in phan).encode("utf-8")).hexdigest()[:16]


def ten_ngan(slug: str, toi_da: int = 26) -> str:
    """Tên chủ đề rút gọn để đọc nhanh: bỏ hậu tố ngày `_YYYYMMDD`, cắt bớt."""
    s = re.sub(r"_\d{8}$", "", str(slug))
    return s if len(s) <= toi_da else s[: toi_da - 1] + "…"


def _gon(s, toi_da: int) -> str:
    """Một dòng, không ký tự làm hỏng liên kết/bảng Markdown."""
    t = re.sub(r"\s+", " ", str(s or "")).strip().replace("[[", "[").replace("]]", "]").replace("|", "/")
    return t if len(t) <= toi_da else t[: toi_da - 1].rstrip() + "…"


def _mm(s, toi_da: int = 60) -> str:
    """Nhãn Mermaid an toàn: bỏ ký tự điều khiển cú pháp (nháy, ngoặc, |, #, %, ;, \\)."""
    t = re.sub(r"[\"'\[\]{}()|<>#%;\\`]", " ", str(s or ""))
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= toi_da else t[: toi_da - 1].rstrip() + "…"


def _tieu_de(bd, ten: str, toi_da: int) -> str:
    n = bd.nguon.get(ten)
    return _gon(n.tieu_de, toi_da) if n is not None else ""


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
                e = canh.setdefault((a, b), {"n": 0, "khac": 0, "nghich": 0, "nguon": []})
                e["n"] += 1
                e["nguon"].append(n.ten)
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
                 canh_cum=canh_cum, cap_cung_trich=cap_cung)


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


def canvas_chu_de(bd: BanDo) -> str:
    nodes: list = []
    pos: dict = {}                       # {số nhóm (0 = riêng lẻ): (x, y, rộng, cao)}
    kich = {c.so: _kich_thuoc_khung(len(c.thanh_vien)) for c in bd.cum}
    cum_theo_so = {c.so: c for c in bd.cum}
    luoi = _dat_luoi(bd)
    khoi = [(so, cum_theo_so[so].thanh_vien) for so in sorted(luoi, key=lambda s: (luoi[s][1], luoi[s][0]))]
    # Lưới: mỗi cột rộng bằng khung rộng nhất của cột, mỗi hàng cao bằng khung cao nhất của hàng; khung căn giữa ô
    # ⇒ khung cùng hàng/cùng cột thẳng hàng, đường nối giữa hai ô kề nhau ngắn và không cắt khung khác.
    rong_cot: dict = {}
    cao_hang: dict = {}
    for so, (c, r) in luoi.items():
        rong_cot[c] = max(rong_cot.get(c, 0), kich[so][2])
        cao_hang[r] = max(cao_hang.get(r, 0), kich[so][3])
    x_cot, y_hang = {}, {}
    x = y = 0
    for c in sorted(rong_cot):
        x_cot[c], x = x, x + rong_cot[c] + KHE_NHOM_X
    for r in sorted(cao_hang):
        y_hang[r], y = y, y + cao_hang[r] + KHE_NHOM_Y
    for so, (c, r) in luoi.items():
        rong, cao = kich[so][2], kich[so][3]
        pos[so] = (x_cot[c] + (rong_cot[c] - rong) // 2, y_hang[r] + (cao_hang[r] - cao) // 2, rong, cao)
    if bd.le:
        khoi.append((0, bd.le))
        kich[0] = _kich_thuoc_khung(len(bd.le))
        pos[0] = (0, y, kich[0][2], kich[0][3])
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
    for so, tv in khoi:
        px, py, rong, cao = pos[so]
        cot = kich[so][0]
        for i, s in enumerate(tv):
            nut = {"id": _id("chu-de", s), "type": "text", "text": _nhan_nut_chu_de(bd, s),
                   "x": px + KHE + (i % cot) * (NUT_RONG + KHE), "y": py + DAU_NHOM + (i // cot) * (NUT_CAO + KHE),
                   "width": NUT_RONG, "height": NUT_CAO}
            m = _mau_nut(bd, s)
            if m:
                nut["color"] = m
            nodes.append(nut)
    nodes.append({"id": _id("chu-giai"), "type": "text", "x": 0, "y": -(CHU_GIAI_CAO + 90), "width": CHU_GIAI_RONG, "height": CHU_GIAI_CAO,
                  "text": ("# Bản đồ chủ đề\n"
                           "Mỗi **khung** là một NHÓM chủ đề chung nhiều nguồn chứng cứ (gom tự động theo số nguồn chung, không theo chuyên khoa). "
                           "**Đường nối** giữa hai khung ghi số nguồn chung; đường **cam** = trong các nguồn chung có nguồn mà hai chủ đề ra quyết định "
                           "ĐỐI NGHỊCH (một bên «Áp dụng ngay», một bên «Chưa đủ thay đổi»).\n\n"
                           "🔴 viền đỏ = chủ đề có nguồn đã rút/quan ngại · 🟠 viền cam = có nguồn bị hai chủ đề nhìn ĐỐI NGHỊCH. "
                           "Chênh nhẹ hơn (Áp dụng ngay ↔ Cân nhắc chọn lọc, rất thường gặp) không tô màu — xem «Lệch giữa các chủ đề».\n\n"
                           "Chung nguồn ≠ chung kết luận; sơ đồ chỉ TRÌNH BÀY, không đổi quyết định hay mức chứng cứ. "
                           "Ctrl/Cmd + bấm tên chủ đề để mở ghi chú. %s." % CUNG_CO_KIEM_CHUNG)})
    edges: list = []
    for e in bd.canh_cum:
        ax, ay = _hop(pos, e["a"])
        bx, by = _hop(pos, e["b"])
        dx, dy = bx - ax, by - ay
        if abs(dx) >= abs(dy):
            tu, den = ("right", "left") if dx > 0 else ("left", "right")
        else:
            tu, den = ("bottom", "top") if dy > 0 else ("top", "bottom")
        nhan = "%d nguồn chung" % e["n"] + (" · %d đối nghịch" % e["nghich"] if e["nghich"] else "")
        ed = {"id": _id("canh-cum", e["a"], e["b"]), "fromNode": _id("nhom", e["a"]), "fromSide": tu,
              "toNode": _id("nhom", e["b"]), "toSide": den, "label": nhan}
        if e["rut"]:
            ed["color"] = MAU_RUT
        elif e["nghich"]:
            ed["color"] = MAU_LECH
        edges.append(ed)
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


def dong_lien_quan(bd: BanDo, slug: str) -> list:
    """Mục «Chủ đề liên quan» của một chủ đề (rỗng nếu chủ đề không thuộc bản đồ — vd. bản cũ)."""
    if slug not in bd.chu_de:
        return []
    kq = lien_quan(bd, slug)
    nhom = bd.nhom_cua.get(slug, NHOM_RIENG)
    L = ["## Chủ đề liên quan (chung nguồn chứng cứ)", "",
         "*%s*%s. Chung nguồn ≠ chung kết luận — hệ chỉ ĐẶT CẠNH, không đổi quyết định/mức chứng cứ. Toàn cảnh: [[%s]]." % (
             ("Nhóm chứng cứ: **%s**" % nhom) if nhom != NHOM_RIENG else "Chủ đề **riêng lẻ**: chưa chung đủ %d nguồn với chủ đề nào" % NGUONG_CHUNG,
             (" · 🔴 có nguồn đã rút/quan ngại" if slug in bd.rut else ""), TEN_TRANG), ""]
    if not kq:
        L.append("Không chung nguồn nào với chủ đề khác (không kể nguồn nền) — đây KHÔNG phải kết luận «không liên quan», chỉ là kho chưa có nguồn nối.")
        L.append("")
        return L
    hien = kq[:TOI_DA_LIEN_QUAN]
    L.extend(_bang(["Chủ đề", "Nguồn chung", "Khác quyết định/mức", "Đối nghịch"], [
        ["[[%s]]" % s, str(n), str(khac) if khac else "—", ("🟠 %d" % nghich) if nghich else "—"] for s, n, khac, nghich in hien]))
    L.append("")
    L.append("*Đối nghịch = một chủ đề «Áp dụng ngay», chủ đề kia «Chưa đủ thay đổi» với CÙNG nguồn; «Khác quyết định/mức» gồm cả chênh nhẹ (vd. Áp dụng ngay ↔ Cân nhắc).*")
    if len(kq) > len(hien):
        L.append("")
        L.append("… và %d chủ đề khác chung ít nguồn hơn." % (len(kq) - len(hien)))
    L.append("")
    return L


def dong_cung_trich(bd: BanDo, ten: str) -> list:
    """Mục «Thường được trích cùng» của một hồ sơ nguồn (rỗng nếu không có cặp nào chung ≥ 2 chủ đề)."""
    kq = bd.cap_cung_trich.get(ten) or []
    if not kq:
        return []
    L = ["## Thường được trích cùng", "",
         "*Nguồn khác được ≥ 2 chủ đề trích CÙNG với nguồn này (thường là hướng dẫn và thử nghiệm làm nền cho nó). Trình bày, không phán đúng/sai.*", ""]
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


def than_trang(bd: BanDo, de_tai: list | None, co_de_tai: bool) -> list:
    """Phần thân của «Bản đồ tổng quan» (bên gọi thêm khung YAML và chân trang)."""
    n_cd = len(bd.chu_de)
    L = ["# %s" % TEN_TRANG,
         "Nhìn **toàn cảnh** kho chứng cứ và các đề tài nghiên cứu: chủ đề nào gần nhau, nguồn nào nối các mảng, đề tài nghiên cứu chạm tới phần nào. "
         "Sinh tự động, một chiều, từ dữ liệu hệ đã có — **chỉ trình bày**: không đổi quyết định hay mức chứng cứ, không phải nguồn chứng cứ mới. "
         "%s." % CUNG_CO_KIEM_CHUNG, "",
         "## Mở nhanh", "",
         "- [[%s.canvas]] — **bản đồ chủ đề**: %d chủ đề hiện hành xếp thành %d nhóm chung nguồn; đường nối cam = nguồn chung bị hai chủ đề ra quyết định ĐỐI NGHỊCH; "
         "viền đỏ = có nguồn đã rút/quan ngại." % (TEN_CANVAS_CHU_DE, n_cd, len(bd.cum))]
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
    return KetQua(ban_do=bd, canvas_chu_de=canvas_chu_de(bd),
                  canvas_de_tai=canvas_de_tai(bd, de_tai) if (de_tai is not None and de_tai) else None,
                  than_trang=than_trang(bd, de_tai, co_dt),
                  lien_quan={s: dong_lien_quan(bd, s) for s in sorted(bd.chu_de)},
                  cung_trich={t: dong_cung_trich(bd, t) for t in sorted(bd.cap_cung_trich)},
                  nhom={s: bd.nhom_cua.get(s, NHOM_RIENG) for s in sorted(bd.chu_de)})
