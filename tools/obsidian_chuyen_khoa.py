#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BẢN ĐỒ CHUYÊN KHOA ENDNOTE trên vault Obsidian — chuyên khoa → vấn đề → vấn đề con → khoảng trống / áp dụng (05/12/2026).

Bác sĩ yêu cầu 05/12/2026, nguyên văn: «Với từng vấn đề ,từng chuyên khoa và từng vấn đề trong mỗi chuyên khoa trong Endnote
hãy giúp tôi có một bản đồ kết nối,từ đó sẽ tìm được khoảng trống cho nghiên cứu và áp dụng cho thực hành lâm sàng,hãy giúp tôi
vấn đề này thật tốt».

HÀM THUẦN, TẤT ĐỊNH. Đầu vào:
  • ảnh chụp cây EndNote (`tools/cay_chuyen_khoa_endnote.py`): bộ nhóm = CHUYÊN KHOA → nhóm = VẤN ĐỀ → bản ghi (PMID/DOI/năm);
  • phiếu tháng thư mục EndNote (`tools/cap_nhat_thang_thu_muc_endnote.py`): mỗi nhóm một trạng thái hành động a/b/c/d + lý do;
  • lớp khoảng trống (`tools/obsidian_khoang_trong.py`): chủ đề hiện hành đã qua cổng, từng mục (= VẤN ĐỀ CON) và khoảng trống.

NỐI NHÓM ↔ CHỦ ĐỀ (hai đường, ghi rõ đường nào trên trang):
  (1) «gắn»: phiếu tháng ghi nhóm này thuộc dashboard nào (ánh xạ do NGƯỜI khai ở ~/.ebm-endnote.json → nhom_theo_chu_de);
  (2) «qua n nguồn chung»: nhóm và chủ đề chung ≥ NGUONG_NGUON_CHUNG định danh (PMID/DOI) — đo, không đoán theo tên.
GIAO THOA LIÊN CHUYÊN KHOA: hai nhóm thuộc hai chuyên khoa khác nhau chứa CÙNG bản ghi EndNote (≥ NGUONG_GIAO bản ghi).

KHÔNG phán quyết: không đổi `decision`/`gradeLevel`; khoảng trống và «áp dụng được» chỉ đọc lại phân loại của lớp khoảng trống
(dashboard đã qua cổng). Trạng thái phiếu tháng chép nguyên lý do của phiếu. Ảnh chụp/phiếu không đọc được ⇒ ⚪ «chưa đo được»,
không bao giờ hiện như «không có vấn đề». Không chép tiêu đề/tóm tắt bài từ EndNote (chỉ định danh + năm).
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata

THU_MUC_CON = "Chuyên khoa EndNote"                  # trong «01 Chỉ mục»
TEN_TRANG = "Bản đồ chuyên khoa EndNote"            # trang tổng quan ở «01 Chỉ mục»
TIEN_TO_TRANG_CK = "Chuyên khoa · "
CHUA_XEP = "Chưa xếp chuyên khoa"
TEN_TEP_CAY = "endnote-cay-chuyen-khoa.json"         # <gốc>/state/ — do tools/cay_chuyen_khoa_endnote.py ghi
TIEN_TO_PHIEU = "CAP-NHAT-THANG-THU-MUC_"            # <gốc>/EBM-Dashboards/derivatives/<tiền tố>YYYY-MM.json
NGUONG_NGUON_CHUNG = 2      # nhóm ↔ chủ đề chung ít nhất chừng này PMID/DOI mới tính là liên quan (một nguồn chung là ngẫu nhiên)
NGUONG_GIAO = 2             # hai nhóm khác chuyên khoa chung ít nhất chừng này bản ghi mới tính là giao thoa
NGUONG_CANH_CK = 3          # cạnh giữa hai chuyên khoa trên sơ đồ tổng quan: ít nhất chừng này bản ghi chung
TY_LE_GOI_Y = 25            # gợi ý chuyên khoa cho nhóm chưa xếp: bài chung ≥ chừng này % số bài của nhóm (và ≥ NGUONG_GIAO bài)
TOP_KT_NHOM = 12            # khoảng trống liệt kê dưới mỗi vấn đề (đủ số đếm ở bảng)
TOP_RO_NHOM = 8             # mục «áp dụng được» liệt kê dưới mỗi vấn đề
TOP_KT_CK = 15              # khoảng trống ưu tiên của một chuyên khoa
TOP_RO_CK = 15
TOP_GIAO = 20
TOP_CANH = 24

PHIEU = {"a": ("🔁", "Cần bản nối tiếp — đã có chứng cứ mới hơn dashboard"),
         "b": ("👁", "Có dashboard nhưng chưa được bộ quét canh (cần thêm watchlist)"),
         "c": ("📭", "Chưa gắn dashboard"),
         "d": ("✅", "Ổn theo phiếu tháng")}
# Phân loại phụ của (c) — đúng `cap_nhat_thang_thu_muc_endnote.phan_loai_c`. Đo phiếu 2026-12: 70 nhóm (c) gồm 44 nhóm «EBM · …» của
# bản dashboard CŨ, 19 nội dung thật chưa có dashboard, 4 thư mục khung, 3 đề tài nghiên cứu — gộp cả 70 thành «chưa tổng hợp» là đỏ giả.
PHIEU_C = {"ebm_cu": ("🗂", "Nhóm «EBM · …» của bản dashboard cũ/bản tin"),
           "noi_dung_that": ("📭", "Nội dung thật, chưa có dashboard riêng"),
           "khung": ("📁", "Thư mục khung phân loại (ít bài)"),
           "nc_tt": ("🎓", "Đề tài nghiên cứu / tổng thuật — ngoài nhịp chứng cứ tháng")}
PHIEU_CHUA_DO = ("⚪", "Ổn ở các trục đã đo — còn trục CHƯA ĐO ĐƯỢC")
PHIEU_VANG = ("⚪", "Chưa có trong phiếu tháng")

MM_CHI_THI = '%%{init: {"flowchart": {"wrappingWidth": 360, "nodeSpacing": 12, "rankSpacing": 50, "padding": 8}}}%%'
MM_KIEU = (
    "classDef ck_goc fill:#d1c4e9,stroke:#4527a0,color:#111",
    "classDef ck_on fill:#a5d6a7,stroke:#1b5e20,color:#111",
    "classDef ck_kt fill:#fff59d,stroke:#f57f17,color:#111",
    "classDef ck_noi_tiep fill:#ffcc80,stroke:#e65100,color:#111",
    "classDef ck_chua fill:#eceff1,stroke:#607d8b,stroke-dasharray:4 3,color:#111",
    "classDef ck_rut fill:#ffcdd2,stroke:#b71c1c,stroke-width:4px,color:#111",
    "classDef ck_giao fill:#ffffff,stroke:#90a4ae,stroke-dasharray:2 2,color:#111",
)


# ───────────────────────────── tiện ích ─────────────────────────────
def _mm(s, toi_da: int = 70) -> str:
    """Nhãn Mermaid an toàn (cùng luật `xuat_obsidian.mm_nhan`)."""
    t = unicodedata.normalize("NFC", str(s if s is not None else ""))
    t = re.sub(r"[\x00-\x1f\x7f]", " ", t)
    for x, y in (('"', "'"), ("`", "'"), ("\\", "/"), ("|", "/"), ("<", "‹"), (">", "›"), ("[", "("), ("]", ")"),
                 ("{", "("), ("}", ")"), (";", ","), ("#", "")):
        t = t.replace(x, y)
    t = re.sub(r"%+", "%", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > toi_da:
        t = t[:toi_da - 1].rstrip() + "…"
    return t or "—"


def _o(s, toi_da: int = 0) -> str:
    t = re.sub(r"\s+", " ", str(s if s is not None else "")).strip().replace("|", "\\|")
    if toi_da and len(t) > toi_da:
        t = t[:toi_da - 1].rstrip() + "…"
    return t


def _khoa_ten(s: str) -> str:
    return unicodedata.normalize("NFC", str(s or "")).strip().casefold()


def ten_tep_an_toan(s: str) -> str:
    """Tên ghi chú dùng được trên macOS/Windows/Obsidian (không / \\ : * ? " < > | # ^ [ ])."""
    t = unicodedata.normalize("NFC", str(s or ""))
    t = re.sub(r'[/\\:*?"<>|#^\[\]\x00-\x1f]', " ", t)
    t = re.sub(r"\s+", " ", t).strip().rstrip(".")
    return t[:120] or "không tên"


def ten_trang_ck(ten_ck: str) -> str:
    return ten_tep_an_toan(TIEN_TO_TRANG_CK + ten_ck)


def khoa_muc(m) -> tuple | None:
    """Khoá định danh của một mục lớp khoảng trống: ("PMID", "123") | ("DOI", "10.x/y") (chữ thường) | None."""
    k = getattr(m, "khoa", None)
    if not k:
        return None
    return (k[0], str(k[1]).strip().lower()) if k[0] == "DOI" else (k[0], str(k[1]).strip())


# ───────────────────────────── kiểm khuôn & vân tay ─────────────────────────────
def kiem_phieu(d) -> dict | None:
    """Phiếu tháng hợp khuôn ⇒ {thang, nhom: {group_id: {...}}}; sai khuôn ⇒ None."""
    if not isinstance(d, dict) or not isinstance(d.get("thu_muc"), list):
        return None
    nhom = {}
    for x in d["thu_muc"]:
        if isinstance(x, dict) and isinstance(x.get("group_id"), int):
            nhom[x["group_id"]] = {"nhom": str(x.get("nhom") or ""), "ly_do": [str(v) for v in (x.get("ly_do") or [])],
                                   "phu_loai": str(x.get("phu_loai") or ""), "ghi_chu": str(x.get("ghi_chu") or ""),
                                   "khoa": [str(v) for v in (x.get("khoa") or [])],
                                   "khong_do": bool(x.get("khong_do")), "tuoi": x.get("tuoi_moi_nhat")}
    return {"thang": str(d.get("thang") or ""), "nhom": nhom}


def van_tay_phieu(p) -> str:
    if not isinstance(p, dict):
        return ""
    return hashlib.sha256(json.dumps(p, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


# ───────────────────────────── mô hình ─────────────────────────────
def _trang_thai_phieu(rec: dict | None) -> tuple:
    if not rec:
        return PHIEU_VANG
    if rec["nhom"] == "d" and rec["khong_do"]:
        return PHIEU_CHUA_DO
    if rec["nhom"] == "c" and rec.get("phu_loai") in PHIEU_C:
        return PHIEU_C[rec["phu_loai"]]
    return PHIEU.get(rec["nhom"], PHIEU_VANG)


def de_tai_cua_nhom(ten_nhom: str, de_tai: dict | None) -> list:
    """Đề tài nghiên cứu mà TÊN nhóm EndNote mang nguyên mã (vd «NC · hai-long-benh-nhan-C1a-BVQY175 · TLTK đã thay») —
    [(mã, tên ghi chú)]. Khớp NGUYÊN mã (không là một phần của mã/từ dài hơn); nhóm không ghi mã thì không đoán theo nội dung
    (vd «Đánh giá sự hài lòng tại khoa khám bệnh» KHÔNG được nối vào đề tài hài lòng)."""
    ten = str(ten_nhom or "")
    return [(ma, tg) for ma, tg in sorted((de_tai or {}).items())
            if ma and re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(ma), ten)]


def dung_mo_hinh(cay: dict, phieu: dict | None, chu_de: list, kts: list, khoa_sang_slug: dict, KT,
                 de_tai: dict | None = None) -> dict:
    """Mô hình đầy đủ của bản đồ. `KT` = mô-đun lớp khoảng trống (dùng `trang_thai`, `phan_loai`). `de_tai` = {mã đề tài: tên
    ghi chú trong «02 Nghiên cứu»} — nhóm mang mã đề tài thì nối về trang đề tài (05/12/2026)."""
    ban_ghi = cay.get("ban_ghi") or {}
    pn = (phieu or {}).get("nhom") or {}
    # chủ đề: định danh + mục
    id_cd: dict = {}
    cd_theo: dict = {}
    for cd in chu_de:
        cd_theo[cd.slug] = cd
        id_cd[cd.slug] = {khoa_muc(m) for m in cd.muc if khoa_muc(m)}
    # Chỉ mục khoảng trống theo chủ đề và theo ĐỊNH DANH nguồn của từng mục. Đo 05/12/2026: nếu lấy MỌI khoảng trống của mọi chủ
    # đề «qua nguồn chung» thì 3.992 liên kết khoảng trống–nhóm (nhóm Fibromyalgia chung 8 PMID với chủ đề viêm khớp dạng thấp kéo
    # về cả 70 khoảng trống của chủ đề đó); luật chặt dưới đây còn 1.098 — đúng vấn đề con của nhóm.
    kt_theo_slug: dict = {}
    kt_theo_id: dict = {}
    for g in kts:
        for s in sorted({m.slug for m in g.muc}):
            kt_theo_slug.setdefault(s, []).append(g)
        for k in sorted({khoa_muc(m) for m in g.muc if khoa_muc(m)}):
            kt_theo_id.setdefault(k, []).append(g)
    ro_theo_slug: dict = {}
    ro_theo_id: dict = {}
    for cd in chu_de:
        for m in cd.muc:
            if KT.trang_thai(m) == "ro":
                ro_theo_slug.setdefault(cd.slug, []).append(m)
                if khoa_muc(m):
                    ro_theo_id.setdefault(khoa_muc(m), []).append(m)
    # nhóm
    nhom = []
    for n in cay.get("nhom") or []:
        song = [r for r in n.get("rec") or [] if str(r) in ban_ghi and not ban_ghi[str(r)][3]]
        ids = set()
        nam = []
        for r in song:
            p, d, y = ban_ghi[str(r)][:3]
            if p:
                ids.add(("PMID", p))
            if d:
                ids.add(("DOI", d))
            if re.fullmatch(r"(19|20)\d{2}", y or ""):
                nam.append(y)
        rp = pn.get(n["group_id"])
        gan = sorted({khoa_sang_slug[k] for k in (rp or {}).get("khoa", []) if k in khoa_sang_slug})
        lien = {s: ("gắn", len(ids & id_cd.get(s, set()))) for s in gan}
        for s, t in id_cd.items():
            c = len(ids & t)
            if s not in lien and c >= NGUONG_NGUON_CHUNG:
                lien[s] = ("chung", c)
        # VẤN ĐỀ CON của nhóm: (1) mọi mục của chủ đề được GẮN với nhóm (người khai nhóm thuộc dashboard đó), hoặc (2) mục mà
        # NGUỒN của chính nó nằm trong nhóm. Chủ đề chỉ «qua nguồn chung» KHÔNG kéo về các mục khác của nó.
        kt_ds: dict = {}
        for s in gan:
            for g in kt_theo_slug.get(s, []):
                kt_ds.setdefault(g.khoa_gom, g)
        for k in sorted(ids):
            for g in kt_theo_id.get(k, []):
                kt_ds.setdefault(g.khoa_gom, g)
        kts_n = sorted(kt_ds.values(), key=lambda g: (g.hang, g.khoa_gom))
        ro: dict = {}
        for m in [m for s in gan for m in ro_theo_slug.get(s, [])] + [m for k in sorted(ids) for m in ro_theo_id.get(k, [])]:
            ro.setdefault(khoa_muc(m) or ("muc", "%s#%d" % (m.slug, m.idx)), m)
        dem = {k: 0 for k in KT.THU_TU_LOAI}
        for g in kts_n:
            for k in g.loai:
                dem[k] += 1
        nhom.append({"group_id": n["group_id"], "uuid": n.get("uuid", ""), "ten": n.get("ten", ""), "rec": song,
                     "ids": ids, "so_bai": len(song), "nam_moi": max(nam) if nam else "", "phieu": rp,
                     "trang_thai": _trang_thai_phieu(rp), "lien": lien, "kts": kts_n, "dem": dem,
                     "de_tai": de_tai_cua_nhom(n.get("ten", ""), de_tai),
                     "ro": [ro[k] for k in sorted(ro, key=lambda x: (x[0], x[1]))], "loi": n.get("loi", "")})
    theo_uuid = {n["uuid"]: n for n in nhom if n["uuid"]}
    # chuyên khoa
    ck = []
    da_xep = set()
    for b in cay.get("chuyen_khoa") or []:
        ds = [theo_uuid[u] for u in b.get("nhom") or [] if u in theo_uuid]
        ds = sorted({id(x): x for x in ds}.values(), key=lambda x: (_khoa_ten(x["ten"]), x["group_id"]))
        da_xep.update(x["group_id"] for x in ds)
        ck.append({"ten": b.get("ten") or "(không tên)", "nhom": ds,
                   "uuid_lac": len([u for u in b.get("nhom") or [] if u not in theo_uuid])})
    con = sorted((x for x in nhom if x["group_id"] not in da_xep and x["so_bai"]),
                 key=lambda x: (_khoa_ten(x["ten"]), x["group_id"]))
    if con:
        ck.append({"ten": CHUA_XEP, "nhom": con, "uuid_lac": 0, "chua_xep": True})
    # tên trang DUY NHẤT: hai bộ nhóm trùng tên (hoặc bộ tên «Chưa xếp chuyên khoa») không được ghi đè trang của nhau
    dung_ten: set = set()
    for c in ck:
        goc_ten, n = ten_trang_ck(c["ten"]), 1
        c["trang"] = goc_ten
        while _khoa_ten(c["trang"]) in dung_ten:
            n += 1
            c["trang"] = ten_tep_an_toan("%s (%d)" % (goc_ten, n))
        dung_ten.add(_khoa_ten(c["trang"]))
    # giao thoa: bản ghi → các (chuyên khoa, nhóm)
    ck_cua_nhom: dict = {}
    for c in ck:
        for x in c["nhom"]:
            ck_cua_nhom.setdefault(x["group_id"], []).append(c["ten"])
    rec_nhom: dict = {}
    for x in nhom:
        for r in x["rec"]:
            rec_nhom.setdefault(r, []).append(x)
    cap_nhom: dict = {}
    canh: dict = {}
    for r, ds in rec_nhom.items():
        cks_r = set()
        for x in ds:
            cks_r.update(c for c in ck_cua_nhom.get(x["group_id"], []) if c != CHUA_XEP)
        for a in sorted(cks_r):
            for b in sorted(cks_r):
                if a < b:
                    canh[(a, b)] = canh.get((a, b), 0) + 1
        for i, x in enumerate(ds):
            for y in ds[i + 1:]:
                # chỉ hai nhóm ĐÃ xếp chuyên khoa và KHÔNG chung chuyên khoa nào mới là giao thoa liên chuyên khoa
                ca = set(ck_cua_nhom.get(x["group_id"], [])) - {CHUA_XEP}
                cb = set(ck_cua_nhom.get(y["group_id"], [])) - {CHUA_XEP}
                if ca and cb and not (ca & cb):
                    k = tuple(sorted((x["group_id"], y["group_id"])))
                    cap_nhom[k] = cap_nhom.get(k, 0) + 1
    theo_gid = {x["group_id"]: x for x in nhom}
    giao = sorted(([theo_gid[a], theo_gid[b], c] for (a, b), c in cap_nhom.items() if c >= NGUONG_GIAO),
                  key=lambda t: (-t[2], _khoa_ten(t[0]["ten"]), _khoa_ten(t[1]["ten"])))
    giao_cua: dict = {}
    for a, b, c in giao:
        giao_cua.setdefault(a["group_id"], []).append((b, c))
        giao_cua.setdefault(b["group_id"], []).append((a, c))
    # GỢI Ý chuyên khoa cho nhóm chưa xếp — đo theo bản ghi chung với các nhóm ĐÃ xếp: chuyên khoa chung nhiều bài nhất, chỉ khi
    # ≥ NGUONG_GIAO bài VÀ ≥ TY_LE_GOI_Y % số bài của nhóm (đo 05/12/2026: 1–2 bài chung trong nhóm 40 bài là ngẫu nhiên, vd nhóm
    # thiếu máu → «Lão Khoa» 1 bài). Máy KHÔNG ghi vào EndNote; đồng ý thì bác sĩ kéo nhóm vào bộ nhóm đó.
    rec_ck: dict = {}
    for x in nhom:
        cks = [t for t in ck_cua_nhom.get(x["group_id"], []) if t != CHUA_XEP]
        for r in x["rec"]:
            rec_ck.setdefault(r, set()).update(cks)
    goi_y: dict = {}
    for x in con:
        dem_ck: dict = {}
        for r in x["rec"]:
            for t in rec_ck.get(r, ()):
                dem_ck[t] = dem_ck.get(t, 0) + 1
        if dem_ck:
            t, n = sorted(dem_ck.items(), key=lambda kv: (-kv[1], _khoa_ten(kv[0])))[0]
            if n >= NGUONG_GIAO and n * 100 >= TY_LE_GOI_Y * x["so_bai"]:
                goi_y[x["group_id"]] = (t, n)
    for c in ck:
        c["goi_y"] = [] if c.get("chua_xep") else [x for x in con if goi_y.get(x["group_id"], ("",))[0] == c["ten"]]
    # chủ đề nối ≥ 2 chuyên khoa
    cd_ck: dict = {}
    for c in ck:
        if c.get("chua_xep"):
            continue
        for x in c["nhom"]:
            for s in x["lien"]:
                cd_ck.setdefault(s, set()).add(c["ten"])
    lien_ck = sorted(((s, sorted(v)) for s, v in cd_ck.items() if len(v) >= 2), key=lambda t: (-len(t[1]), t[0]))
    return {"chuyen_khoa": ck, "nhom": nhom, "giao": giao, "giao_cua": giao_cua, "ck_cua_nhom": ck_cua_nhom,
            "canh": sorted(((a, b, c) for (a, b), c in canh.items() if c >= NGUONG_CANH_CK), key=lambda t: (-t[2], t[0], t[1])),
            "lien_ck": lien_ck, "cd": cd_theo, "thang": (phieu or {}).get("thang", ""), "co_phieu": phieu is not None,
            "goi_y": goi_y}


# ───────────────────────────── hiển thị một nhóm ─────────────────────────────
def _co_noi(x: dict) -> bool:
    """Nhóm có nối với hệ: có chủ đề (gắn / ≥ NGUONG_NGUON_CHUNG nguồn chung) HOẶC có vấn đề con mà nguồn nằm ngay trong nhóm
    HOẶC là nhóm tài liệu của một đề tài nghiên cứu (tên nhóm mang mã đề tài)."""
    return bool(x["lien"] or x["kts"] or x["ro"] or x.get("de_tai"))


def _de_tai_txt(x: dict) -> str:
    return ", ".join("[[%s]]" % tg for _ma, tg in x.get("de_tai") or [])


def _lop_nhom(x: dict) -> str:
    if any("rut" in g.loai for g in x["kts"]):
        return "ck_rut"
    if not _co_noi(x):
        return "ck_chua"
    if (x["phieu"] or {}).get("nhom") == "a":
        return "ck_noi_tiep"
    return "ck_kt" if x["kts"] else "ck_on"


def _dem_kt_txt(dem: dict, KT, rut_gon: bool = True) -> str:
    phan = ["%s %d" % (KT.LOAI[k][0], dem[k]) for k in KT.THU_TU_LOAI if dem.get(k)]
    return " ".join(phan) if phan else ("0 khoảng trống" if rut_gon else "không có khoảng trống theo luật")


def _nhan_nhom(x: dict, KT) -> str:
    bt = x["trang_thai"][0]
    return _mm("%s · %d bài · %s · ✅ %d áp dụng được · %s" % (x["ten"], x["so_bai"], bt, len(x["ro"]),
                                                                _dem_kt_txt(x["dem"], KT)), 150)


def _lien_txt(x: dict) -> str:
    dt_txt = ("đề tài %s" % _de_tai_txt(x)) if x.get("de_tai") else ""
    if not x["lien"]:
        if dt_txt:
            return dt_txt + ("; vấn đề con nối qua từng nguồn, xem bảng" if (x["kts"] or x["ro"]) else "")
        return "— (vấn đề con nối qua từng nguồn, xem bảng)" if _co_noi(x) else "—"
    return ", ".join("[[%s]] (%s)" % (s, "gắn" if k == "gắn" else "qua %d nguồn chung" % c)
                     for s, (k, c) in sorted(x["lien"].items(), key=lambda t: (t[1][0] != "gắn", -t[1][1], t[0]))) + (
        ("; " + dt_txt) if dt_txt else "")


def _nguon_md(m) -> str:
    if getattr(m, "ten_nguon", ""):
        return "[[%s]]" % m.ten_nguon
    return "%s %s" % m.khoa if getattr(m, "khoa", None) else "—"


def _uv_txt(g) -> str:
    rec = g.ung_vien
    if not isinstance(rec, dict):
        return "chưa tìm"
    if not rec.get("do_duoc"):
        return "⚪ chưa hỏi được"
    n = len(rec.get("ung_vien") or [])
    return "%d ứng viên" % n if n else "0 ứng viên đúng chủ đề"


# ───────────────────────────── sơ đồ ─────────────────────────────
def so_do_ck(c: dict, mh: dict, KT) -> str:
    """Chuyên khoa → TỪNG vấn đề (nhóm EndNote: số bài · trạng thái phiếu · áp dụng được · khoảng trống) ⇢ chuyên khoa giao thoa."""
    L = ["```mermaid", MM_CHI_THI, "flowchart LR",
         '  ck["%s"]' % _mm("%s · %d vấn đề · %d bài" % (c["ten"], len(c["nhom"]), sum(x["so_bai"] for x in c["nhom"])), 80)]
    lop: dict = {"ck_goc": ["ck"]}
    giao_nut: dict = {}
    for i, x in enumerate(c["nhom"]):
        nid = "g%d" % i
        L.append('  %s["%s"]' % (nid, _nhan_nhom(x, KT)))
        L.append("  ck --> %s" % nid)
        lop.setdefault(_lop_nhom(x), []).append(nid)
        theo_ck: dict = {}
        for y, n in mh["giao_cua"].get(x["group_id"], []):
            for t in mh["ck_cua_nhom"].get(y["group_id"], []):
                if t != c["ten"]:
                    theo_ck[t] = theo_ck.get(t, 0) + n
        for t, n in sorted(theo_ck.items(), key=lambda kv: (-kv[1], kv[0]))[:2]:
            if t not in giao_nut:
                giao_nut[t] = "x%d" % len(giao_nut)
                L.append('  %s["%s"]' % (giao_nut[t], _mm("↔ " + t, 50)))
                lop.setdefault("ck_giao", []).append(giao_nut[t])
            L.append("  %s -.-> %s" % (nid, giao_nut[t]))
    for i, x in enumerate(c.get("goi_y") or []):
        nid = "y%d" % i
        L.append('  %s["%s"]' % (nid, _mm("(gợi ý) " + _nhan_nhom(x, KT), 150)))
        L.append("  ck -.->|gợi ý| %s" % nid)
        lop.setdefault(_lop_nhom(x), []).append(nid)
    for ten, ids in lop.items():
        if ids:
            L.append("  class %s %s" % (",".join(ids), ten))
    L.extend("  " + k for k in MM_KIEU)
    L.append("```")
    return "\n".join(L)


def so_do_tong(mh: dict, KT) -> str:
    """Mỗi chuyên khoa một nút (số vấn đề · bài · khoảng trống); cạnh = số bản ghi EndNote chung giữa hai chuyên khoa."""
    L = ["```mermaid", MM_CHI_THI, "flowchart LR"]
    nut, lop = {}, {"ck_goc": [], "ck_chua": []}
    for i, c in enumerate(mh["chuyen_khoa"]):
        nut[c["ten"]] = "c%d" % i
        dem = {k: sum(x["dem"][k] for x in c["nhom"]) for k in KT.THU_TU_LOAI}
        L.append('  c%d["%s"]' % (i, _mm("%s · %d vấn đề · %d bài · %s" % (
            c["ten"], len(c["nhom"]), sum(x["so_bai"] for x in c["nhom"]), _dem_kt_txt(dem, KT)), 110)))
        lop["ck_chua" if c.get("chua_xep") or not c["nhom"] else "ck_goc"].append("c%d" % i)
    for a, b, n in mh["canh"][:TOP_CANH]:
        if a in nut and b in nut:
            L.append("  %s ---|%d bài chung| %s" % (nut[a], n, nut[b]))
    if CHUA_XEP in nut:
        for c in mh["chuyen_khoa"]:
            if c.get("goi_y"):
                L.append("  %s -.->|gợi ý %d nhóm| %s" % (nut[CHUA_XEP], len(c["goi_y"]), nut[c["ten"]]))
    for ten, ids in lop.items():
        if ids:
            L.append("  class %s %s" % (",".join(ids), ten))
    L.extend("  " + k for k in MM_KIEU)
    L.append("```")
    return "\n".join(L)


# ───────────────────────────── trang ─────────────────────────────
def _chu_thich(KT) -> list:
    return ["> [!info] Cách đọc",
            "> - **Chuyên khoa** = bộ nhóm (Group Set) bác sĩ tự xếp trong EndNote; **vấn đề** = nhóm trong bộ đó; **vấn đề con** = "
            "từng mục của các chủ đề (dashboard đã qua cổng) nối với nhóm.",
            "> - Nhóm ↔ chủ đề: «gắn» = phiếu tháng ghi nhóm thuộc dashboard đó (ánh xạ người khai); «qua n nguồn chung» = nhóm và "
            "chủ đề chung ≥ %d PMID/DOI (đo, không đoán theo tên)." % NGUONG_NGUON_CHUNG,
            "> - Trạng thái phiếu tháng: " + " · ".join("%s %s" % v for k, v in PHIEU.items() if k != "c") + "; nhóm chưa gắn dashboard: "
            + " · ".join("%s %s" % v for v in PHIEU_C.values()) + " · %s %s." % PHIEU_VANG,
            "> - Khoảng trống: " + " · ".join("%s %s" % KT.LOAI[k][:2] for k in KT.THU_TU_LOAI) +
            "; ✅ = mục đã đủ rõ để áp dụng (Áp dụng ngay · chứng cứ Cao/Trung bình). Định nghĩa và bảng điểm: [[%s]]." % KT.TEN_TRANG_DE_XUAT,
            "> - Vấn đề con thuộc một vấn đề khi chủ đề được «gắn» với nhóm, hoặc khi NGUỒN của chính mục đó nằm trong nhóm — chủ đề chỉ "
            "«qua nguồn chung» không kéo về các mục khác của nó.",
            "> - Nhóm chưa nằm trong bộ nhóm nào được GỢI Ý chuyên khoa khi ≥ %d bài và ≥ %d%% số bài cũng nằm trong nhóm của chuyên khoa đó "
            "(nút «(gợi ý)», cạnh nét đứt). Máy không ghi vào EndNote." % (NGUONG_GIAO, TY_LE_GOI_Y),
            "> - Màu sơ đồ: xanh lá = ổn · vàng = có khoảng trống · cam = cần bản nối tiếp · xám nét đứt = chưa nối được chủ đề "
            "nào của hệ · viền đỏ dày = có nguồn đã rút/quan ngại · nút trắng nét chấm = chuyên khoa giao thoa (chung bản ghi EndNote).",
            "> - Bản sao ĐỌC MỘT CHIỀU: không đổi quyết định hay mức chứng cứ; mọi đề xuất là ứng viên, cần bác sĩ kiểm chứng.", ""]


def _viec_tiep(x: dict, mh: dict, KT) -> list:
    """Bước tiếp theo theo LUẬT (không phán chuyên môn)."""
    ra = []
    nh = (x["phieu"] or {}).get("nhom")
    gy = mh["goi_y"].get(x["group_id"])
    if gy:
        ra.append("Nhóm chưa nằm trong bộ nhóm nào; gợi ý theo bản ghi chung: «%s» (%d/%d bài) ⇒ đồng ý thì kéo nhóm vào bộ nhóm "
                  "đó trong EndNote (máy không ghi vào EndNote)." % (gy[0], gy[1], x["so_bai"]))
    if x.get("de_tai"):
        ra.append("Nhóm tài liệu tham khảo của đề tài %s ⇒ trạng thái cổng, danh mục TLTK và đối chiếu EndNote ở trang đề tài; "
                  "nhóm KHÔNG cần dashboard riêng." % _de_tai_txt(x))
    if not _co_noi(x):
        ra.append("Tài liệu trong nhóm chưa nối với chủ đề nào của hệ ⇒ muốn áp dụng cho thực hành: dựng dashboard qua cửa vào "
                  "cập nhật chứng cứ (skill `cap-nhat-chung-cu-y-khoa`) với câu hỏi của vấn đề này.")
    elif nh == "a":
        ra.append("Phiếu tháng: đã có chứng cứ mới hơn dashboard ⇒ làm bản nối tiếp trước khi dựa vào khuyến cáo cũ.")
    elif nh == "c" and (x["phieu"] or {}).get("phu_loai") == "ebm_cu":
        ra.append("Phiếu tháng: nhóm của bản dashboard cũ/bản tin; bài của nhóm đã nằm trong chủ đề hiện hành ở trên ⇒ gộp hay lưu trữ "
                  "nhóm là việc sắp xếp thư viện (máy không ghi vào EndNote).")
    elif nh == "c" and (x["phieu"] or {}).get("phu_loai") == "noi_dung_that":
        ra.append("Phiếu tháng: nhóm có nội dung thật nhưng chưa được khai thuộc dashboard nào, dù đo được chung nguồn với chủ đề ở "
                  "trên ⇒ khai ánh xạ nhóm → chủ đề (~/.ebm-endnote.json → nhom_theo_chu_de) để phiếu tháng canh nhóm, hoặc dựng "
                  "dashboard riêng nếu câu hỏi khác.")
    elif nh == "b":
        ra.append("Phiếu tháng: chủ đề chưa được bộ quét canh ⇒ duyệt đề xuất watchlist để chứng cứ mới tự về.")
    if x["kts"]:
        ra.append("Có %d khoảng trống ⇒ khung đề xuất nghiên cứu và ứng viên chứng cứ: [[%s]]." % (len(x["kts"]), KT.TEN_TRANG_DE_XUAT))
    if x["ro"]:
        ra.append("Có %d mục đã đủ rõ để áp dụng ⇒ xem bảng «Áp dụng được» bên dưới (đọc kèm điều kiện trong chủ đề)." % len(x["ro"]))
    return ra or ["Không có việc theo luật."]


def muc_nhom(x: dict, mh: dict, KT) -> list:
    L = ["### %s" % _o(x["ten"]), ""]
    bt, nh = x["trang_thai"]
    L.append("- **%d bài** trong nhóm EndNote%s · %s %s" % (x["so_bai"], (" · bài mới nhất %s" % x["nam_moi"]) if x["nam_moi"] else "",
                                                           bt, nh))
    for ld in (x["phieu"] or {}).get("ly_do", [])[:4]:
        L.append("  - lý do (phiếu tháng): %s" % _o(ld, 200))
    if (x["phieu"] or {}).get("ghi_chu"):
        L.append("  - ghi chú (phiếu tháng): %s" % _o(x["phieu"]["ghi_chu"], 200))
    if x["loi"]:
        L.append("- ⚪ %s" % _o(x["loi"]))
    L.append("- Chủ đề trên hệ: %s" % _lien_txt(x))
    g_ds = mh["giao_cua"].get(x["group_id"], [])
    if g_ds:
        L.append("- Giao thoa liên chuyên khoa: " + "; ".join(
            "«%s» (%s · %d bản ghi chung)" % (_o(y["ten"], 70), ", ".join(mh["ck_cua_nhom"].get(y["group_id"], [])), n)
            for y, n in sorted(g_ds, key=lambda t: (-t[1], _khoa_ten(t[0]["ten"])))[:6]))
    L.append("- Việc tiếp theo (theo luật):")
    L.extend("  - " + v for v in _viec_tiep(x, mh, KT))
    L.append("")
    if x["kts"]:
        L.append("**Khoảng trống (%s)** — %d, liệt kê %d đầu theo hạng toàn kho:" % (
            _dem_kt_txt(x["dem"], KT), len(x["kts"]), min(len(x["kts"]), TOP_KT_NHOM)))
        L.append("")
        L += ["| Hạng | Loại | Vấn đề con | Chủ đề | Nguồn | Nguồn có trong nhóm | Ứng viên |", "|---|---|---|---|---|---|---|"]
        for g in x["kts"][:TOP_KT_NHOM]:
            m = g.chinh
            co = "có" if khoa_muc(m) and khoa_muc(m) in x["ids"] else "—"
            L.append("| %d | %s | %s | [[%s]] | %s | %s | %s |" % (g.hang, " ".join(KT.LOAI[k][0] for k in g.loai), _o(m.tieu_de, 110),
                                                                 m.slug, _nguon_md(m), co, _uv_txt(g)))
        L.append("")
    if x["ro"]:
        L.append("**✅ Áp dụng được (Áp dụng ngay · Cao/Trung bình)** — %d, liệt kê %d:" % (len(x["ro"]), min(len(x["ro"]), TOP_RO_NHOM)))
        L.append("")
        L += ["| Vấn đề con | Mức | Chủ đề | Nguồn |", "|---|---|---|---|"]
        for m in x["ro"][:TOP_RO_NHOM]:
            L.append("| %s | %s | [[%s]] | %s |" % (_o(m.tieu_de, 120), KT.GRADE.get(m.grade, m.grade), m.slug, _nguon_md(m)))
        L.append("")
    return L


def _bang_nhom(ds: list, mh: dict, KT, cot_goi_y: bool = False) -> list:
    L = ["| Vấn đề (nhóm EndNote) | Bài | Phiếu tháng | Chủ đề trên hệ | ✅ Áp dụng được | Khoảng trống |%s" % (
        " Gợi ý chuyên khoa |" if cot_goi_y else ""), "|---|---|---|---|---|---|%s" % ("---|" if cot_goi_y else "")]
    for x in ds:
        gy = mh["goi_y"].get(x["group_id"])
        L.append("| %s | %d | %s | %s | %d | %s |%s" % (
            _o(x["ten"], 90), x["so_bai"], "%s %s" % x["trang_thai"], _lien_txt(x), len(x["ro"]), _dem_kt_txt(x["dem"], KT),
            (" %s |" % ("%s (%d/%d bài)" % (gy[0], gy[1], x["so_bai"]) if gy else "—")) if cot_goi_y else ""))
    L.append("")
    return L


def trang_ck(c: dict, mh: dict, KT) -> list:
    L = ["# %s" % c["trang"], ""]
    if c.get("chua_xep"):
        L += ["Các nhóm EndNote CÓ BÀI nhưng chưa nằm trong bộ nhóm (chuyên khoa) nào. Kéo nhóm vào một Group Set trong EndNote thì "
              "lượt làm mới sau tự xếp đúng chuyên khoa (máy không ghi vào EndNote).", ""]
    if c["uuid_lac"]:
        L += ["⚪ %d thành viên của bộ nhóm không khớp nhóm nào còn trong thư viện (nhóm đã xoá/đổi?) — không tính." % c["uuid_lac"], ""]
    if not c["nhom"] and not c.get("goi_y"):
        L += ["Bộ nhóm này chưa có nhóm nào.", ""]
        return L
    L += _chu_thich(KT)
    L += ["## Sơ đồ chuyên khoa → vấn đề", "", so_do_ck(c, mh, KT), ""]
    L += ["## Các vấn đề", ""] + _bang_nhom(c["nhom"], mh, KT, cot_goi_y=bool(c.get("chua_xep")))
    if c.get("goi_y"):
        L += ["## Vấn đề gợi ý thuộc chuyên khoa này", "",
              "%d nhóm EndNote CHƯA nằm trong bộ nhóm nào nhưng phần lớn bài của nhóm cũng nằm trong các nhóm của «%s» (≥ %d bài và "
              "≥ %d%% số bài). Chỉ là gợi ý đo theo bản ghi chung — máy không ghi vào EndNote; số liệu chuyên khoa ở trên KHÔNG tính "
              "các nhóm này." % (len(c["goi_y"]), c["ten"], NGUONG_GIAO, TY_LE_GOI_Y), ""] + _bang_nhom(c["goi_y"], mh, KT, cot_goi_y=True)
    kt_ck: dict = {}
    ro_ck: dict = {}
    for x in c["nhom"]:
        for g in x["kts"]:
            kt_ck.setdefault(g.khoa_gom, (g, x))
        for m in x["ro"]:
            ro_ck.setdefault(khoa_muc(m) or ("muc", "%s#%d" % (m.slug, m.idx)), (m, x))
    if kt_ck:
        ds = sorted(kt_ck.values(), key=lambda t: (t[0].hang, t[0].khoa_gom))
        L += ["## Khoảng trống ưu tiên của chuyên khoa", "",
              "%d khoảng trống (gộp theo nguồn + vấn đề con), %d đầu theo hạng toàn kho. Khung đề xuất nghiên cứu từng khoảng trống: "
              "[[%s]]." % (len(ds), min(len(ds), TOP_KT_CK), KT.TEN_TRANG_DE_XUAT), "",
              "| Hạng | Loại | Vấn đề con | Vấn đề (nhóm) | Chủ đề | Nguồn | Ứng viên |", "|---|---|---|---|---|---|---|"]
        for g, x in ds[:TOP_KT_CK]:
            m = g.chinh
            L.append("| %d | %s | %s | %s | [[%s]] | %s | %s |" % (g.hang, " ".join(KT.LOAI[k][0] for k in g.loai), _o(m.tieu_de, 100),
                                                                 _o(x["ten"], 50), m.slug, _nguon_md(m), _uv_txt(g)))
        L.append("")
    if ro_ck:
        ds = sorted(ro_ck.values(), key=lambda t: (t[0].slug, t[0].idx))
        L += ["## Áp dụng được cho thực hành", "",
              "%d mục đã đủ rõ để áp dụng (Áp dụng ngay · chứng cứ Cao/Trung bình), %d đầu. Đọc kèm điều kiện áp dụng trong ghi chú "
              "chủ đề." % (len(ds), min(len(ds), TOP_RO_CK)), "",
              "| Vấn đề con | Mức | Vấn đề (nhóm) | Chủ đề | Nguồn |", "|---|---|---|---|---|"]
        for m, x in ds[:TOP_RO_CK]:
            L.append("| %s | %s | %s | [[%s]] | %s |" % (_o(m.tieu_de, 110), KT.GRADE.get(m.grade, m.grade), _o(x["ten"], 50), m.slug,
                                                       _nguon_md(m)))
        L.append("")
    L += ["## Từng vấn đề", ""]
    trang_cua = {}
    for t in mh["chuyen_khoa"]:
        trang_cua.setdefault(t["ten"], t["trang"])
    for x in c["nhom"]:
        gy = mh["goi_y"].get(x["group_id"]) if c.get("chua_xep") else None
        if gy:
            # đã chi tiết đầy đủ ở trang chuyên khoa được gợi ý — ở đây một dòng trỏ sang (trang «chưa xếp» khỏi phình gấp đôi)
            L += ["### %s" % _o(x["ten"]), "",
                  "- **%d bài** · %s %s · gợi ý «%s» (%d/%d bài chung) — chi tiết ở [[%s]] (mục «Từng vấn đề gợi ý»)." % (
                      x["so_bai"], x["trang_thai"][0], x["trang_thai"][1], gy[0], gy[1], x["so_bai"], trang_cua.get(gy[0], gy[0])), ""]
            continue
        L += muc_nhom(x, mh, KT)
    if c.get("goi_y"):
        L += ["## Từng vấn đề gợi ý", ""]
        for x in c["goi_y"]:
            L += muc_nhom(x, mh, KT)
    return L


def trang_tong(mh: dict, KT) -> list:
    L = ["# %s" % TEN_TRANG, "",
         "Bản đồ kết nối theo **cây nhóm EndNote của bác sĩ**: chuyên khoa → vấn đề → vấn đề con (mục của chủ đề đã qua cổng) → "
         "khoảng trống cho nghiên cứu và mục áp dụng được cho thực hành. Mỗi chuyên khoa có trang riêng.", ""]
    if not mh["co_phieu"]:
        L += ["⚪ Chưa đọc được phiếu tháng thư mục EndNote — cột «Phiếu tháng» là ⚪ (chạy "
              "`python3 tools/cap_nhat_thang_thu_muc_endnote.py --ghi`).", ""]
    else:
        L += ["Trạng thái thư mục theo phiếu tháng %s." % (mh["thang"] or "(không ghi tháng)"), ""]
    L += _chu_thich(KT)
    L += ["## Sơ đồ liên chuyên khoa", "", so_do_tong(mh, KT), "",
          "*Cạnh = số bản ghi EndNote nằm trong nhóm của cả hai chuyên khoa (≥ %d).*" % NGUONG_CANH_CK, ""]
    L += ["## Các chuyên khoa", "",
          "| Chuyên khoa | Vấn đề | Bài | Nối chủ đề | 🔁 Cần nối tiếp | Chưa nối chủ đề | ✅ Áp dụng được | Khoảng trống | Gợi ý thêm | Trang |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for c in mh["chuyen_khoa"]:
        ds = c["nhom"]
        dem = {k: sum(x["dem"][k] for x in ds) for k in KT.THU_TU_LOAI}
        ro = len({khoa_muc(m) or (m.slug, m.idx) for x in ds for m in x["ro"]})
        so_gy = (len(mh["goi_y"]) if c.get("chua_xep") else len(c.get("goi_y") or []))
        L.append("| %s | %d | %d | %d | %d | %d | %d | %s | %s | [[%s]] |" % (
            _o(c["ten"]), len(ds), sum(x["so_bai"] for x in ds), sum(1 for x in ds if _co_noi(x)),
            sum(1 for x in ds if (x["phieu"] or {}).get("nhom") == "a"),
            sum(1 for x in ds if x["so_bai"] and not _co_noi(x)), ro, _dem_kt_txt(dem, KT),
            ("%d có gợi ý" % so_gy) if c.get("chua_xep") else (("+%d nhóm" % so_gy) if so_gy else "—"), c["trang"]))
    L.append("")
    chua_noi = sorted(({id(x): x for c in mh["chuyen_khoa"] for x in c["nhom"] if x["so_bai"] and not _co_noi(x)}).values(),
                      key=lambda x: (-x["so_bai"], _khoa_ten(x["ten"]), x["group_id"]))
    if chua_noi:
        L += ["## Vấn đề chưa có chủ đề nào trên hệ", "",
              "%d nhóm EndNote có bài nhưng KHÔNG nối được chủ đề nào đã qua cổng (không gắn, không chung ≥ %d nguồn, không mang mã "
              "đề tài nghiên cứu) — tài liệu bác sĩ "
              "đã gom mà hệ chưa tổng hợp thành khuyến cáo: khoảng trống tổng hợp cho thực hành. Muốn dùng cho bệnh nhân: dựng dashboard "
              "qua skill `cap-nhat-chung-cu-y-khoa` với câu hỏi của vấn đề." % (len(chua_noi), NGUONG_NGUON_CHUNG), "",
              "| Vấn đề (nhóm EndNote) | Chuyên khoa | Bài | Bài mới nhất | Phiếu tháng |", "|---|---|---|---|---|"]
        for x in chua_noi:
            gy = mh["goi_y"].get(x["group_id"])
            cks = [t for t in mh["ck_cua_nhom"].get(x["group_id"], []) if t != CHUA_XEP]
            L.append("| %s | %s | %d | %s | %s %s |" % (
                _o(x["ten"], 90), ", ".join(cks) or ("%s (gợi ý: %s)" % (CHUA_XEP, gy[0]) if gy else CHUA_XEP), x["so_bai"],
                x["nam_moi"] or "—", x["trang_thai"][0], x["trang_thai"][1]))
        L.append("")
    if mh["giao"]:
        L += ["## Giao thoa liên chuyên khoa", "",
              "Hai vấn đề thuộc hai chuyên khoa khác nhau chứa cùng bản ghi EndNote — nơi câu hỏi liên chuyên khoa thường nằm. "
              "%d cặp, %d đầu:" % (len(mh["giao"]), min(len(mh["giao"]), TOP_GIAO)), "",
              "| Vấn đề A | Chuyên khoa A | Vấn đề B | Chuyên khoa B | Bản ghi chung | Khoảng trống A · B |", "|---|---|---|---|---|---|"]
        for a, b, n in mh["giao"][:TOP_GIAO]:
            L.append("| %s | %s | %s | %s | %d | %s · %s |" % (
                _o(a["ten"], 60), ", ".join(mh["ck_cua_nhom"].get(a["group_id"], [])), _o(b["ten"], 60),
                ", ".join(mh["ck_cua_nhom"].get(b["group_id"], [])), n, _dem_kt_txt(a["dem"], KT), _dem_kt_txt(b["dem"], KT)))
        L.append("")
    if mh["lien_ck"]:
        L += ["## Chủ đề nối nhiều chuyên khoa", "", "| Chủ đề | Chuyên khoa |", "|---|---|"]
        for s, cks in mh["lien_ck"][:TOP_GIAO]:
            L.append("| [[%s]] | %s |" % (s, ", ".join(cks)))
        L.append("")
    L += ["## Cập nhật bản đồ", "",
          "- Cây chuyên khoa: `python3 tools/cay_chuyen_khoa_endnote.py --ghi` (đọc bản sao thư viện, không ghi EndNote; mục tự sửa "
          "mỗi phiên chụp lại khi thư viện đổi).",
          "- Trạng thái thư mục: phiếu tháng `tools/cap_nhat_thang_thu_muc_endnote.py`.",
          "- Ứng viên chứng cứ cho khoảng trống: `python3 tools/tim_chung_cu_khoang_trong.py --ghi`.", ""]
    return L


def trang_chua_do(ly_do: str) -> list:
    return ["# %s" % TEN_TRANG, "",
            "⚪ **CHƯA ĐO ĐƯỢC** cây chuyên khoa EndNote: %s." % _o(ly_do or "chưa có ảnh chụp"),
            "",
            "Đây KHÔNG có nghĩa là thư viện không có chuyên khoa nào. Chụp cây: `python3 tools/cay_chuyen_khoa_endnote.py --ghi` "
            "(đọc bản sao thư viện, không ghi EndNote).", ""]


def cac_trang(cay: dict | None, phieu: dict | None, chu_de: list, kts: list, khoa_sang_slug: dict, KT,
              de_tai: dict | None = None) -> dict:
    """{đường tương đối trong «01 Chỉ mục»: (loại, tên chuyên khoa | "", dòng thân)} — exporter bọc YAML + chân trang.
    `de_tai` = {mã: tên ghi chú đề tài} (None ⇒ không nối nhóm đề tài)."""
    if not isinstance(cay, dict) or not cay.get("do_duoc"):
        return {"%s.md" % TEN_TRANG: ("ban-do-chuyen-khoa", "", trang_chua_do((cay or {}).get("ly_do", "")))}
    mh = dung_mo_hinh(cay, phieu, chu_de, kts, khoa_sang_slug, KT, de_tai=de_tai)
    ra = {"%s.md" % TEN_TRANG: ("ban-do-chuyen-khoa", "", trang_tong(mh, KT))}
    for c in mh["chuyen_khoa"]:
        ra["%s/%s.md" % (THU_MUC_CON, c["trang"])] = ("chuyen-khoa-endnote", c["ten"], trang_ck(c, mh, KT))
    return ra
