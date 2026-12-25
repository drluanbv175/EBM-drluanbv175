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
TOP_RO_NHOM = 12            # mục «áp dụng được» liệt kê dưới mỗi vấn đề
TOP_KT_CK = 15              # khoảng trống ưu tiên của một chuyên khoa
TOP_RO_CK = 15              # khuyến cáo chứng cứ mạnh nhất nêu ở mục 2 của trang chuyên khoa (đủ hơn ở từng vấn đề)
TOP_GIAO = 20
MUC_LUC = "@@muc-luc@@"      # chỗ giữ của dòng mục lục: dựng sau cùng, từ các tiêu đề thật của trang
TOP_CANH = 24

PHIEU = {"a": ("🔁", "Có chứng cứ mới hơn — cần bản cập nhật"),
         "b": ("👁", "Có tổng hợp nhưng chưa được giám sát tự động"),
         "c": ("📭", "Chưa có bản tổng hợp chứng cứ"),
         "d": ("✅", "Đang được cập nhật")}
# Phân loại phụ của (c) — đúng `cap_nhat_thang_thu_muc_endnote.phan_loai_c`. Đo phiếu 2026-12: 70 nhóm (c) gồm 44 nhóm «EBM · …» của
# bản dashboard CŨ, 19 nội dung thật chưa có dashboard, 4 thư mục khung, 3 đề tài nghiên cứu — gộp cả 70 thành «chưa tổng hợp» là đỏ giả.
# Chữ hiển thị viết cho NGƯỜI ĐỌC (16/12/2026) — không dùng thuật ngữ vận hành («phiếu tháng», «trục»).
PHIEU_C = {"ebm_cu": ("🗂", "Nhóm của bản tổng hợp cũ"),
           "noi_dung_that": ("📭", "Chưa có bản tổng hợp riêng"),
           "khung": ("📁", "Thư mục phân loại"),
           "nc_tt": ("🎓", "Tài liệu đề tài nghiên cứu / tổng thuật")}
PHIEU_CHUA_DO = ("⚪", "Đang được cập nhật, còn phần chưa đo được")
# 25/12/2026, bác sĩ: «- **Tình trạng cập nhật:** ⚪ Chưa được rà soát định kỳ hãy đưa vào tác vụ tháng …». Một nhãn ⚪ ấy trước đây gộp bốn việc khác
# nhau: thư mục tạo sau lần rà gần nhất · bản tổng hợp dựng xong mà chưa tới lượt quét kế tiếp · thư mục không có bài · phiếu không đọc được. Chỉ việc
# cuối là «không đo được»; ba việc đầu nay nói đúng tên. Phiếu tự đo lại ở mỗi lượt tuần và lượt tháng (`cap_nhat_thang_thu_muc_endnote.do_lai_phieu`).
PHIEU_CHO_QUET = ("🕒", "Bản tổng hợp vừa dựng, chờ lượt quét chứng cứ mới kế tiếp")
PHIEU_MOI = ("🕒", "Thư mục mới, vào lượt rà soát định kỳ kế tiếp")
PHIEU_TRONG = ("📁", "Thư mục chưa có bài")
PHIEU_VIEC = ("📁", "Thư mục làm việc, không phải một vấn đề")
PHIEU_VANG = ("⚪", "Chưa đọc được kết quả rà soát định kỳ")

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
        t = _cat_tu(t, toi_da)
    return t or "—"


# Dấu «*» ĐƠN trong dữ liệu (tên alen «HLA-B*58:01», truy vấn «target*») phải thoát, không thì cặp dấu gần nhau thành chữ nghiêng và mất dấu.
RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def _o(s, toi_da: int = 0) -> str:
    t = re.sub(r"\s+", " ", str(s if s is not None else "")).strip().replace("|", "\\|")
    if toi_da and len(t) > toi_da:
        t = _cat_tu(t, toi_da)
    return RE_SAO_DON.sub(r"\\*", t)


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
                                   "khong_do": bool(x.get("khong_do")), "tuoi": x.get("tuoi_moi_nhat"),
                                   "ly_do_khong_do": [str(v) for v in (x.get("khong_do") or [])],
                                   "cho_quet": [{"watchlist": str(c.get("watchlist") or ""), "ngay_ban": str(c.get("ngay_ban") or "")}
                                                for c in (x.get("cho_quet") or []) if isinstance(c, dict)]}
    return {"thang": str(d.get("thang") or ""), "ngay": str(d.get("sinh_luc") or "")[:10], "nhom": nhom}


def van_tay_phieu(p) -> str:
    if not isinstance(p, dict):
        return ""
    return hashlib.sha256(json.dumps(p, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


# ───────────────────────────── mô hình ─────────────────────────────
def _trang_thai_phieu(rec: dict | None, *, co_phieu: bool = False, so_bai: int = 1, ten: str = "", loi: str = "") -> tuple:
    if not rec:
        if ten.startswith("_"):
            return PHIEU_VIEC
        if not so_bai and not loi:
            return PHIEU_TRONG
        return PHIEU_MOI if co_phieu and not loi else PHIEU_VANG
    if rec["nhom"] == "d" and rec["khong_do"]:
        # mọi phần chưa đo đều là «chưa có lượt quét sau ngày dựng bản» ⇒ chờ quét; còn lý do khác thì giữ ⚪
        return PHIEU_CHO_QUET if rec.get("cho_quet") and len(rec["cho_quet"]) == len(rec.get("ly_do_khong_do") or []) else PHIEU_CHUA_DO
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
                     "trang_thai": _trang_thai_phieu(rp, co_phieu=bool(pn), so_bai=len(song), ten=str(n.get("ten") or ""), loi=str(n.get("loi") or "")),
                     "lien": lien, "kts": kts_n, "dem": dem,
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
            "lien_ck": lien_ck, "cd": cd_theo, "thang": (phieu or {}).get("thang", ""), "ngay_ra": (phieu or {}).get("ngay", ""), "co_phieu": bool(pn),
            "goi_y": goi_y}


# ───────────────────────────── chữ cho người đọc ─────────────────────────────
# Trình bày khoa học (16/12/2026, bác sĩ, nguyên văn: «Với cách trình bày vấn đề ,chứng cứ như vậy thật sự rất khó để tiếp cận và
# không đúng chuẩn khoa học;Hãy kiểm tra và chỉnh sửa lại tốt nhất cho tôi» · «Rà soát lại toàn bộ các vấn đề trình bày trong Obsidian
# đảm bảo cho việc tiếp cận chứng cứ một cách dễ dàng và khoa học nhất»). Trang theo bố cục báo cáo khoa học: tóm tắt → Bảng 1 các vấn
# đề → Bảng 2 khuyến cáo áp dụng được (mức chứng cứ GRADE) → Bảng 3 khoảng trống (lý do bằng LỜI, không mã biểu tượng) → Hình 1 →
# chi tiết từng vấn đề → phương pháp & định nghĩa. Ô bảng ghi trọn câu (không cắt giữa chừng); bảng ≤ 6 cột; tên tổng hợp chứng cứ
# hiện bằng tên đọc được (exporter gắn bí danh cho `[[slug]]`); thuật ngữ vận hành nội bộ chỉ nằm ở mục phương pháp.
LOAI_CHU = {"rut": "có nguồn đã rút hoặc bị quan ngại", "chua_du": "chưa đủ chứng cứ để đổi cách làm",
            "ap_dung_yeu": "nên làm dù chứng cứ còn yếu", "bat_dinh": "cân nhắc cho từng người bệnh"}
TIEN_TO_NHOM_HE = "EBM · "         # nhóm do dây chuyền nạp EndNote đặt tên «EBM · <câu hỏi>» — bỏ tiền tố khi HIỂN THỊ (tên đầy đủ vẫn ghi)
REF_GRADE = ("Guyatt GH, Oxman AD, Vist GE, et al. GRADE: an emerging consensus on rating quality of evidence and strength of "
             "recommendations. BMJ. 2008;336(7650):924-6. [PMID 18436948](https://pubmed.ncbi.nlm.nih.gov/18436948/)")
REF_ROBINSON = ("Robinson KA, Saldanha IJ, McKoy NA. Development of a framework to identify research gaps from systematic reviews. "
                "J Clin Epidemiol. 2011;64(12):1325-30. [PMID 21937195](https://pubmed.ncbi.nlm.nih.gov/21937195/)")


def _alias(s) -> str:
    """Chữ hiển thị an toàn cho bí danh liên kết wiki trong ô bảng (không «|», «[», «]»)."""
    return re.sub(r"\s+", " ", str(s or "")).strip().replace("|", "/").replace("[", "(").replace("]", ")")


def ten_hien(x: dict) -> str:
    """Tên vấn đề để ĐỌC: bỏ tiền tố «EBM · » do hệ đặt (tên nhóm EndNote đầy đủ vẫn ghi ở phần chi tiết)."""
    t = str(x.get("ten") or "")
    return t[len(TIEN_TO_NHOM_HE):] if t.startswith(TIEN_TO_NHOM_HE) and len(t) > len(TIEN_TO_NHOM_HE) else t


def tinh_trang(x: dict) -> str:
    return "%s %s" % x["trang_thai"]


def _ngay_viet(t: str) -> str:
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(t or ""))
    return "%s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else ""


def _dong_ra(ph: dict, mh: dict) -> list:
    """Hai câu cho dòng «Tình trạng cập nhật»: lần rà gần nhất, và chủ đề giám sát nào còn chờ lượt quét sau ngày dựng bản."""
    if not ph:
        return []
    ra = ["Chủ đề giám sát «%s»: bản tổng hợp ngày %s, chưa có lượt quét nào sau ngày đó" % (c["watchlist"], _ngay_viet(c["ngay_ban"]) or "không rõ")
          for c in (ph.get("cho_quet") or [])[:3]]
    ra += [y for y in (ph.get("ly_do_khong_do") or []) if len(ph.get("cho_quet") or []) != len(ph.get("ly_do_khong_do") or [])][:3]
    ngay = _ngay_viet(mh.get("ngay_ra"))
    return ra + (["Lần rà soát định kỳ gần nhất: %s" % ngay] if ngay else [])


def _dem_kt_chu(dem: dict) -> str:
    """Số câu hỏi chưa chắc theo tình trạng, bằng LỜI (thay chuỗi mã «⛔ 8 ⚖ 11»)."""
    phan = ["%d %s" % (dem[k], LOAI_CHU[k]) for k in LOAI_CHU if dem.get(k)]
    return ", ".join(phan) if phan else "không có"


def _neo(i: int) -> str:
    return "vd-%d" % i


def _gan(x: dict) -> list:
    return sorted(s for s, (k, _c) in x["lien"].items() if k == "gắn")


def _chung(x: dict) -> list:
    return [s for s, (k, c) in sorted(x["lien"].items(), key=lambda t: (-t[1][1], t[0])) if k != "gắn"]


def _quan_he(x: dict, slug: str) -> str:
    """Vì sao một khuyến cáo/khoảng trống thuộc vấn đề: tổng hợp chính · tổng hợp liên quan · CHỈ qua tài liệu nằm trong nhóm."""
    k = x["lien"].get(slug)
    if k is None:
        return "le"
    return "gan" if k[0] == "gắn" else "chung"


def _lien_txt(x: dict) -> str:
    """Đủ mọi tổng hợp nối với vấn đề (phần chi tiết): chính trước, liên quan theo số tài liệu chung giảm dần."""
    dt_txt = ("đề tài %s" % _de_tai_txt(x)) if x.get("de_tai") else ""
    phan = ["[[%s]] (tổng hợp chính)" % s for s in _gan(x)] + [
        "[[%s]] (chung %d tài liệu)" % (s, x["lien"][s][1]) for s in _chung(x)]
    if not phan:
        if dt_txt:
            return dt_txt
        return "Chưa có (các khuyến cáo bên dưới nối qua tài liệu nằm trong nhóm)" if _co_noi(x) else "Chưa có"
    return "; ".join(phan) + (("; " + dt_txt) if dt_txt else "")


def _nguon_md(m) -> str:
    if getattr(m, "ten_nguon", ""):
        return "[[%s]]" % m.ten_nguon
    return "%s %s" % m.khoa if getattr(m, "khoa", None) else "—"


def _sap_kt(ds: list, x_cua=None) -> list:
    """Khoảng trống: liên quan TRỰC TIẾP (tổng hợp chính/liên quan) trước, chỉ-qua-tài-liệu sau; trong mỗi nhóm theo thứ tự ưu tiên
    toàn kho. `ds` = [(g, x)]."""
    return sorted(ds, key=lambda t: (_quan_he(t[1], t[0].chinh.slug) == "le", t[0].hang, t[0].khoa_gom))


def _sap_ro(ds: list, KT) -> list:
    thu = {k: i for i, k in enumerate(("high", "mod", "low", "vlow", "na", ""))}
    return sorted(ds, key=lambda t: (_quan_he(t[1], t[0].slug) == "le", thu.get(t[0].grade, 9), t[0].slug, t[0].idx))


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


def _nhan_nhom(x: dict, KT) -> str:
    return _mm("%s · %d bài · %d việc nên làm · %d câu hỏi chưa chắc" % (ten_hien(x), x["so_bai"], len(x["ro"]), len(x["kts"])), 120)


# ───────────────────────────── sơ đồ ─────────────────────────────
def so_do_ck(c: dict, mh: dict, KT) -> str:
    """Chuyên khoa → TỪNG vấn đề (số bài · áp dụng được · khoảng trống; màu = tình trạng) ⇢ chuyên khoa giao thoa."""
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
        L.append('  %s["%s"]' % (nid, _mm("(gợi ý) " + _nhan_nhom(x, KT), 130)))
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
        L.append('  c%d["%s"]' % (i, _mm("%s · %d vấn đề · %d bài · %d câu hỏi chưa chắc" % (
            c["ten"], len(c["nhom"]), sum(x["so_bai"] for x in c["nhom"]), sum(len(x["kts"]) for x in c["nhom"])), 110)))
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


# ───────────────────────────── phương pháp ─────────────────────────────
def _phuong_phap(KT, mh: dict, so_muc: str) -> list:
    """Mục cuối trang: nguồn dữ liệu, cách nối, định nghĩa (GRADE, khung lý do khoảng trống), ranh giới — thuật ngữ vận hành CHỈ ở đây."""
    thang = mh.get("thang") or ""
    ngay = _ngay_viet(mh.get("ngay_ra"))
    return ["## %s. Phương pháp và định nghĩa" % so_muc, "",
            "**Nguồn dữ liệu.** Chuyên khoa = bộ nhóm (Group Set) bác sĩ xếp trong EndNote; vấn đề = một nhóm trong bộ đó. "
            "Tổng hợp chứng cứ = các dashboard đã qua cổng liêm chính của hệ. Tình trạng cập nhật lấy từ đợt rà soát định kỳ thư "
            "viện EndNote%s; mỗi tuần và mỗi tháng phiếu được đo lại, nên thư mục mới tạo có mặt ở lượt kế tiếp." % (
                (" (phiếu tháng %s%s)" % (thang, ", đo ngày %s" % ngay if ngay else "")) if thang else ""), "",
            "**Nối vấn đề với tổng hợp chứng cứ.** (1) *Tổng hợp chính*: bác sĩ đã khai nhóm thuộc tổng hợp đó. (2) *Tổng hợp liên "
            "quan*: nhóm và tổng hợp có chung ít nhất %d tài liệu (PMID/DOI) — đo, không đoán theo tên. (3) Một khuyến cáo hay "
            "câu hỏi chưa chắc của tổng hợp khác chỉ được nối khi chính tài liệu nguồn của nó nằm trong nhóm; thẻ ghi «qua tài liệu trong "
            "nhóm» và xếp các mục này sau mục liên quan trực tiếp." % NGUONG_NGUON_CHUNG, "",
            "**Mức chứng cứ** theo GRADE: Cao · Trung bình · Thấp · Rất thấp; «không phân hạng» là nguồn không dùng thang GRADE "
            "(ví dụ hướng dẫn, nhãn thuốc), KHÔNG có nghĩa là chứng cứ yếu.", "",
            "**Việc nên làm, chứng cứ đủ chắc** = mục tổng hợp ghi «Áp dụng ngay» với mức chứng cứ Cao hoặc Trung bình. Đọc kèm điều kiện áp "
            "dụng trong bản tổng hợp trước khi dùng cho người bệnh.", "",
            "**Câu hỏi chưa có lời giải chắc chắn** (khoảng trống nghiên cứu) = điều mà chứng cứ hiện có chưa trả lời đủ, phân theo lý do: chưa đủ để đổi thực hành · "
            "hiệu quả còn bất định (khoảng tin cậy cắt qua mốc không khác biệt, hoặc mức chứng cứ thấp) · khuyến cáo áp dụng trên "
            "chứng cứ mức thấp · nguồn đã rút/có quan ngại. Các lý do này tương ứng nhóm «thông tin chưa đủ hoặc không chính xác» và "
            "«thông tin có sai lệch» của khung xác định khoảng trống nghiên cứu của Robinson và cs. Thứ tự ưu tiên là thứ tự toàn kho; "
            "khung đề xuất nghiên cứu (PICO) cho từng câu hỏi: [[%s]]." % KT.TEN_TRANG_DE_XUAT, "",
            "**Giao thoa liên chuyên khoa** = hai vấn đề thuộc hai chuyên khoa khác nhau chứa cùng ít nhất %d bản ghi EndNote. "
            "**Gợi ý chuyên khoa** cho nhóm chưa xếp: ít nhất %d bài và ít nhất %d%% số bài của nhóm cũng nằm trong nhóm của chuyên khoa "
            "đó — máy không ghi vào EndNote." % (NGUONG_GIAO, NGUONG_GIAO, TY_LE_GOI_Y), "",
            "**Màu sơ đồ:** xanh lá = đang cập nhật, không còn câu hỏi chưa chắc · vàng = còn câu hỏi chưa chắc · cam = cần bản cập nhật · xám nét "
            "đứt = chưa có tổng hợp chứng cứ · viền đỏ dày = có nguồn đã rút/quan ngại · nút trắng nét chấm = chuyên khoa giao thoa.", "",
            "**Ranh giới.** Bản sao đọc một chiều: không đổi quyết định hay mức chứng cứ của tổng hợp; mọi đề xuất là ứng viên — "
            "%s." % KT.CUNG_CO_KIEM_CHUNG, "",
            "**Tài liệu tham khảo**", "",
            "1. " + REF_GRADE,
            "2. " + REF_ROBINSON, ""]


# ───────────────────────────── trang ─────────────────────────────
def _viec_tiep(x: dict, mh: dict, KT) -> list:
    """Việc nên làm cho vấn đề — suy theo luật từ tình trạng (không phán chuyên môn)."""
    ra = []
    nh = (x["phieu"] or {}).get("nhom")
    gy = mh["goi_y"].get(x["group_id"])
    if gy:
        ra.append("Xếp nhóm vào chuyên khoa: %d/%d bài của nhóm cũng nằm trong «%s» ⇒ đồng ý thì kéo nhóm vào bộ nhóm đó trong "
                  "EndNote (máy không ghi vào EndNote)." % (gy[1], x["so_bai"], gy[0]))
    if x.get("de_tai"):
        ra.append("Đây là tài liệu tham khảo của đề tài %s ⇒ trạng thái cổng và danh mục tài liệu ở trang đề tài; nhóm KHÔNG cần "
                  "dashboard riêng." % _de_tai_txt(x))
    if not _co_noi(x):
        ra.append("Chưa có tổng hợp chứng cứ nào cho tài liệu của nhóm ⇒ muốn dùng cho thực hành: dựng tổng hợp qua skill "
                  "`cap-nhat-chung-cu-y-khoa` với câu hỏi lâm sàng của vấn đề này.")
    elif nh == "a":
        ra.append("Đã có chứng cứ mới hơn bản tổng hợp ⇒ làm bản cập nhật nối tiếp trước khi dựa vào khuyến cáo hiện có.")
    elif nh == "c" and (x["phieu"] or {}).get("phu_loai") == "ebm_cu":
        ra.append("Nhóm của bản tổng hợp cũ; tài liệu đã nằm trong tổng hợp hiện hành ở trên ⇒ gộp hay lưu trữ nhóm là việc sắp xếp "
                  "thư viện (máy không ghi vào EndNote).")
    elif nh == "c" and (x["phieu"] or {}).get("phu_loai") == "noi_dung_that":
        ra.append("Nhóm chưa được khai thuộc tổng hợp nào dù có chung tài liệu với tổng hợp ở trên ⇒ khai nhóm → tổng hợp "
                  "(khai ở `~/.ebm-endnote.json`) để rà soát định kỳ canh nhóm, hoặc dựng tổng hợp riêng nếu câu hỏi khác.")
    elif nh == "b":
        ra.append("Tổng hợp chưa được giám sát tự động ⇒ duyệt đề xuất danh sách theo dõi (watchlist) để chứng cứ mới tự về.")
    if x["kts"]:
        ra.append("%d câu hỏi chưa có lời giải chắc chắn; muốn chọn đề tài nghiên cứu, đọc [[%s]]." % (
            len(x["kts"]), KT.TEN_TRANG_DE_XUAT))
    return ra or ["Không có việc cần làm."]


def _chan_the(x: dict, m, i_van_de: dict | None) -> str:
    """Dòng cuối của thẻ: (vấn đề) · tổng hợp chứng cứ · nguồn. Mục chỉ nối qua tài liệu nằm trong nhóm thì nói rõ."""
    vd = "**Vấn đề:** [[#^%s|%s]] · " % (_neo(i_van_de[x["group_id"]]), _alias(ten_hien(x))) if i_van_de else ""
    return "%s**Chủ đề:** [[%s]]%s · **Nguồn:** %s%s" % (vd, m.slug, " (qua tài liệu trong nhóm)" if _quan_he(x, m.slug) == "le" else "",
                                                       _nguon_md(m), (" (%s)" % m.nam) if getattr(m, "nam", "") else "")


def _the_ro(ds: list, KT, i_van_de: dict | None = None) -> list:
    """Việc nên làm, mỗi khuyến cáo một thẻ: chữ khuyến cáo nguyên văn → chứng cứ đứng sau → con số đã đối chiếu với bài gốc, hoặc cơ sở
    áp dụng khi hồ sơ chưa có con số (`con_so_khuyen_cao`) → (vấn đề), chủ đề, nguồn.
    `ds` = [(m, x)]. Bản trước là bảng 5–6 cột, mỗi cột vài chữ (ảnh bác sĩ gửi 23/12/2026)."""
    L = []
    for i, (m, x) in enumerate(ds, 1):
        it = m.chi_tiet or {"gradeLevel": m.grade}
        L += KT.DG.TBO.the(_o(m.tieu_de), [("Chứng cứ đứng sau", _o(KT.DG.do_manh(it))), *KT.CS.hang_md(it, _o), ("", _chan_the(x, m, i_van_de))], so=i)
    return L


def _the_kt(ds: list, KT, i_van_de: dict | None = None) -> list:
    """Câu hỏi lâm sàng chưa chắc: cùng một thẻ với mọi trang khoảng trống (`dien_giai_khoang_trong.the_cau_hoi`)."""
    L = []
    for i, (g, x) in enumerate(ds, 1):
        L += KT.DG.the_cau_hoi(KT.dien_giai(g.chinh), _chan_the(x, g.chinh, i_van_de), so=i)
    return L


def muc_nhom(x: dict, mh: dict, KT, so: str = "", neo: str = "") -> list:
    """Chi tiết MỘT vấn đề: câu tóm tắt (mang neo khối để Bảng 1 trỏ tới) · hồ sơ từng dòng có nhãn · khuyến cáo · khoảng trống."""
    L = ["### %s%s" % (("%s " % so) if so else "", _o(ten_hien(x))), ""]
    tom = "**%d bài** trong EndNote%s · %s · %d việc nên làm, chứng cứ đủ chắc · %d câu hỏi chưa có lời giải chắc chắn." % (
        x["so_bai"], (" (mới nhất %s)" % x["nam_moi"]) if x["nam_moi"] else "", tinh_trang(x), len(x["ro"]), len(x["kts"]))
    L += [tom + ((" ^%s" % neo) if neo else ""), ""]
    ph = x["phieu"] or {}
    dong = KT.DG.TBO.dong_nhan
    L += dong("Nhóm trong EndNote", "«%s»" % _o(x["ten"]))
    L += dong("Tình trạng cập nhật", [_o(y) for y in [tinh_trang(x), *(ph.get("ly_do") or [])[:4], ph.get("ghi_chu") or "", *_dong_ra(ph, mh)]])
    if x["loi"]:
        L += dong("Đo được không", "⚪ %s" % _o(x["loi"]))
    L += dong("Tổng hợp chứng cứ", _lien_txt(x).split("; "))
    g_ds = mh["giao_cua"].get(x["group_id"], [])
    if g_ds:
        L += dong("Liên chuyên khoa", ["%s: «%s» (%d bản ghi chung)" % (", ".join(mh["ck_cua_nhom"].get(y["group_id"], [])), _o(ten_hien(y)), n)
                                       for y, n in sorted(g_ds, key=lambda t: (-t[1], _khoa_ten(t[0]["ten"])))[:6]])
    L += dong("Câu hỏi chưa có lời giải chắc chắn", _dem_kt_chu(x["dem"]))
    L += dong("Hồ sơ cần bổ sung", _viec_tiep(x, mh, KT)) + [""]
    if x["ro"]:
        ds = _sap_ro([(m, x) for m in x["ro"]], KT)
        L += ["**Nên làm, chứng cứ đủ chắc (%d)**%s" % (len(ds), "" if len(ds) <= TOP_RO_NHOM else " — %d đầu:" % TOP_RO_NHOM), ""]
        L += _the_ro(ds[:TOP_RO_NHOM], KT)
    if x["kts"]:
        ds = _sap_kt([(g, x) for g in x["kts"]])
        L += ["**Câu hỏi chưa có lời giải chắc chắn (%d)**%s" % (len(ds), "" if len(ds) <= TOP_KT_NHOM else
              " — %d câu nên đọc trước; các câu còn lại nằm ở ghi chú của từng chủ đề:" % TOP_KT_NHOM), ""]
        L += _the_kt(ds[:TOP_KT_NHOM], KT)
    return L


def _bang_nhom(ds: list, mh: dict, KT, cot_goi_y: bool = False, i_van_de: dict | None = None) -> list:
    """Bảng 1: mỗi vấn đề một dòng, chỉ số liệu so được theo cột — tên (bấm để tới phần chi tiết) · số bài · số việc nên làm · số câu hỏi
    chưa chắc · tình trạng cập nhật. Tên các bản tổng hợp chứng cứ là chữ dài nên nằm ở phần chi tiết của vấn đề."""
    L = ["| Vấn đề | Bài (mới nhất) | Việc nên làm, đủ chắc | Câu hỏi chưa chắc | Tình trạng cập nhật |", "|---|---:|---:|---:|---|"]
    for x in ds:
        gy = mh["goi_y"].get(x["group_id"])
        ten = (("[[#^%s\\|%s]]" % (_neo(i_van_de[x["group_id"]]), _alias(ten_hien(x))))
               if i_van_de and x["group_id"] in i_van_de else _o(ten_hien(x)))
        L.append("| %s%s | %d%s | %d | %d | %s |" % (
            ten, "<br>*Gợi ý: %s (%d/%d bài)*" % (gy[0], gy[1], x["so_bai"]) if cot_goi_y and gy else "", x["so_bai"],
            (" (%s)" % x["nam_moi"]) if x["nam_moi"] else "", len(x["ro"]), len(x["kts"]), tinh_trang(x)))
    L.append("")
    return L


def _muc_luc(L: list) -> str:
    """Dòng mục lục BẤM ĐƯỢC dựng từ chính các tiêu đề «##» của trang (bản trước là chữ thường, và phải sửa tay khi đổi tên mục)."""
    return "**Mục lục:** " + " · ".join("[[#%s|%s]]" % (x[3:], x[3:]) for x in L if x.startswith("## "))


def _tom_tat_ck(c: dict) -> str:
    ds = c["nhom"]
    cau = {g.khoa_gom: g for x in ds for g in x["kts"]}                      # một câu hỏi nối tới nhiều vấn đề chỉ đếm MỘT lần, một tình trạng
    tinh = [next((k for k in LOAI_CHU if k in g.loai), "") for g in cau.values()]
    dem = {k: tinh.count(k) for k in LOAI_CHU}
    kt_gop = len(cau)
    ro_gop = len({khoa_muc(m) or (m.slug, m.idx) for x in ds for m in x["ro"]})
    noi = sum(1 for x in ds if _co_noi(x))
    cap = sum(1 for x in ds if (x["phieu"] or {}).get("nhom") == "a")
    return ("Chuyên khoa «%s» gồm **%d vấn đề** (nhóm EndNote) với **%d bài**. %d/%d vấn đề đã nối với tổng hợp chứng cứ của hệ. "
            "Có **%d việc nên làm** với chứng cứ mức cao hoặc trung bình, và **%d câu hỏi lâm sàng chưa có lời giải chắc chắn** (%s)%s." % (
                c["ten"], len(ds), sum(x["so_bai"] for x in ds), noi, len(ds), ro_gop, kt_gop, _dem_kt_chu(dem),
                ("; %d vấn đề có chứng cứ mới hơn bản tổng hợp, cần cập nhật" % cap) if cap else ""))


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
    i_van_de = {x["group_id"]: i for i, x in enumerate(c["nhom"], 1)}
    i_van_de.update({x["group_id"]: len(c["nhom"]) + i for i, x in enumerate(c.get("goi_y") or [], 1)})
    co_goi_y = bool(c.get("goi_y"))
    so_pp = "7" if co_goi_y else "6"
    L += [_tom_tat_ck(c), "", MUC_LUC, ""]
    L += ["## 1. Các vấn đề", "",
          "*Bảng 1. Các vấn đề của chuyên khoa — bấm tên vấn đề để tới phần chi tiết.*", ""]
    L += _bang_nhom(c["nhom"], mh, KT, cot_goi_y=bool(c.get("chua_xep")), i_van_de=i_van_de)
    kt_ck: dict = {}
    ro_ck: dict = {}
    for x in c["nhom"]:
        for g in x["kts"]:
            cu = kt_ck.get(g.khoa_gom)
            if cu is None or (_quan_he(cu[1], g.chinh.slug) == "le" and _quan_he(x, g.chinh.slug) != "le"):
                kt_ck[g.khoa_gom] = (g, x)
        for m in x["ro"]:
            k = khoa_muc(m) or ("muc", "%s#%d" % (m.slug, m.idx))
            cu = ro_ck.get(k)
            if cu is None or (_quan_he(cu[1], m.slug) == "le" and _quan_he(x, m.slug) != "le"):
                ro_ck[k] = (m, x)
    L += ["## 2. Việc nên làm, chứng cứ đủ chắc", ""]
    if ro_ck:
        ds = _sap_ro(list(ro_ck.values()), KT)
        L += ["*%d khuyến cáo ghi «Áp dụng ngay», chứng cứ mức cao hoặc trung bình%s; chứng cứ mạnh hơn đứng trước. Đọc điều kiện áp "
              "dụng ở ghi chú của chủ đề trước khi dùng.*" % (
                  len(ds), "" if len(ds) <= TOP_RO_CK else " (%d đầu; đủ ở phần chi tiết từng vấn đề)" % TOP_RO_CK), ""]
        L += _the_ro(ds[:TOP_RO_CK], KT, i_van_de)
    else:
        L += ["Chưa có khuyến cáo nào đạt mức «Áp dụng ngay» với chứng cứ Cao/Trung bình trong chuyên khoa này.", ""]
    L += ["## 3. Câu hỏi lâm sàng chưa có lời giải chắc chắn", ""]
    if kt_ck:
        ds = _sap_kt(list(kt_ck.values()))
        bao = "%d câu hỏi" % len(ds) + (", dưới đây là %d câu nên đọc trước" % TOP_KT_CK if len(ds) > TOP_KT_CK else "")
        L += ["*%s. Mỗi câu đọc từ trên xuống: đã biết gì, vì sao chưa chắc, lúc này xử trí ra sao. Muốn chọn đề tài nghiên cứu: "
              "[[%s]].*" % (bao, KT.TEN_TRANG_DE_XUAT), ""]
        L += _the_kt(ds[:TOP_KT_CK], KT, i_van_de)
    else:
        L += ["Không khuyến cáo nào của chuyên khoa này vướng chứng cứ yếu, kết quả chưa ngã ngũ hoặc nguồn có vấn đề.", ""]
    L += ["## 4. Sơ đồ chuyên khoa → vấn đề", "",
          "*Hình 1. Mỗi nút là một vấn đề (số bài · việc nên làm · câu hỏi chưa chắc); màu theo tình trạng (xem mục "
          "Phương pháp); nút trắng nét chấm là chuyên khoa có tài liệu chung.*", "", so_do_ck(c, mh, KT), ""]
    L += ["## 5. Chi tiết từng vấn đề", ""]
    ck_cua: dict = {}
    for t in mh["chuyen_khoa"]:
        ck_cua.setdefault(t["ten"], t)
    for x in c["nhom"]:
        i = i_van_de[x["group_id"]]
        gy = mh["goi_y"].get(x["group_id"]) if c.get("chua_xep") else None
        if gy:
            # đã chi tiết đầy đủ ở trang chuyên khoa được gợi ý — ở đây một dòng trỏ thẳng tới khối chi tiết của nhóm ở trang đó
            # (neo khối cùng cách đánh số của `trang_ck`: vấn đề của chuyên khoa trước, rồi vấn đề gợi ý)
            t = ck_cua.get(gy[0])
            vt = [y["group_id"] for y in (t or {}).get("goi_y") or []]
            dich = ("%s#^%s" % (t["trang"], _neo(len(t["nhom"]) + vt.index(x["group_id"]) + 1))) if t and x["group_id"] in vt \
                else (t["trang"] if t else gy[0])
            L += ["### 5.%d %s" % (i, _o(ten_hien(x))), "",
                  "**%d bài** · %s · gợi ý «%s» (%d/%d bài chung) — chi tiết ở [[%s|chuyên khoa %s, mục 6]]. ^%s" % (
                      x["so_bai"], tinh_trang(x), gy[0], gy[1], x["so_bai"], dich, _alias(gy[0]), _neo(i)), ""]
            continue
        L += muc_nhom(x, mh, KT, so="5.%d" % i, neo=_neo(i))
    if co_goi_y:
        L += ["## 6. Vấn đề gợi ý thuộc chuyên khoa này", "",
              "%d nhóm EndNote CHƯA nằm trong bộ nhóm nào nhưng phần lớn bài của nhóm cũng nằm trong các nhóm của «%s» (≥ %d bài và "
              "≥ %d%% số bài). Chỉ là gợi ý đo theo bản ghi chung — máy không ghi vào EndNote; số liệu ở trên KHÔNG tính các nhóm "
              "này." % (len(c["goi_y"]), c["ten"], NGUONG_GIAO, TY_LE_GOI_Y), "",
              "*Bảng 2. Vấn đề gợi ý.*", ""] + _bang_nhom(c["goi_y"], mh, KT, cot_goi_y=True, i_van_de=i_van_de)
        for x in c["goi_y"]:
            L += muc_nhom(x, mh, KT, so="6.%d" % (i_van_de[x["group_id"]] - len(c["nhom"])), neo=_neo(i_van_de[x["group_id"]]))
    L += _phuong_phap(KT, mh, so_pp)
    L[L.index(MUC_LUC)] = _muc_luc(L)
    return L


def trang_tong(mh: dict, KT) -> list:
    cks = [c for c in mh["chuyen_khoa"]]
    tong_bai = sum(x["so_bai"] for c in cks for x in c["nhom"])
    L = ["# %s" % TEN_TRANG, "",
         "Bản đồ kết nối theo **cây nhóm EndNote của bác sĩ**: chuyên khoa → vấn đề → việc nên làm và câu hỏi "
         "chưa có lời giải chắc chắn. %d chuyên khoa (kể cả nhóm chưa xếp), %d bài. Mỗi chuyên khoa có trang riêng theo cùng bố "
         "cục: tóm tắt · bảng vấn đề · việc nên làm · câu hỏi chưa chắc · sơ đồ · chi tiết · phương pháp." % (len(cks), tong_bai), ""]
    if not mh["co_phieu"]:
        L += ["⚪ Chưa đọc được đợt rà soát định kỳ thư viện EndNote — cột «Cần cập nhật» là ⚪ (chạy "
              "`python3 tools/cap_nhat_thang_thu_muc_endnote.py --ghi`).", ""]
    L += [MUC_LUC, ""]
    L += ["## 1. Các chuyên khoa", "",
          "*Bảng 1. Số vấn đề, tài liệu, việc nên làm và câu hỏi chưa chắc theo chuyên khoa; bấm tên để mở trang chuyên khoa.*",
          "",
          "| Chuyên khoa | Vấn đề | Bài | Có tổng hợp chứng cứ | Việc nên làm, đủ chắc | Câu hỏi chưa chắc | Cần cập nhật |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for c in cks:
        ds = c["nhom"]
        ro = len({khoa_muc(m) or (m.slug, m.idx) for x in ds for m in x["ro"]})
        kt = len({g.khoa_gom for x in ds for g in x["kts"]})
        so_gy = (len(mh["goi_y"]) if c.get("chua_xep") else len(c.get("goi_y") or []))
        gy = (" (%d nhóm có gợi ý)" % so_gy) if c.get("chua_xep") and so_gy else ((" (+%d nhóm gợi ý)" % so_gy) if so_gy else "")
        L.append("| [[%s\\|%s]]%s | %d | %d | %d/%d | %d | %d | %s |" % (
            c["trang"], _alias(c["trang"][len(TIEN_TO_TRANG_CK):] if c["trang"].startswith(TIEN_TO_TRANG_CK) else c["ten"]), gy, len(ds), sum(x["so_bai"] for x in ds), sum(1 for x in ds if _co_noi(x)), len(ds), ro,
            kt, (str(sum(1 for x in ds if (x["phieu"] or {}).get("nhom") == "a"))) if mh["co_phieu"] else "⚪"))
    L += ["", "## 2. Sơ đồ liên chuyên khoa", "",
          "*Hình 1. Mỗi nút là một chuyên khoa; cạnh = số bản ghi EndNote nằm trong nhóm của cả hai chuyên khoa (≥ %d).*" % NGUONG_CANH_CK,
          "", so_do_tong(mh, KT), ""]
    chua_noi = sorted(({id(x): x for c in mh["chuyen_khoa"] for x in c["nhom"] if x["so_bai"] and not _co_noi(x)}).values(),
                      key=lambda x: (-x["so_bai"], _khoa_ten(x["ten"]), x["group_id"]))
    L += ["## 3. Vấn đề chưa có tổng hợp chứng cứ", ""]
    if chua_noi:
        L += ["%d nhóm EndNote có bài nhưng chưa nối được tổng hợp chứng cứ nào đã qua cổng (không khai, không chung ≥ %d tài liệu, "
              "không phải tài liệu đề tài nghiên cứu) — tài liệu đã gom mà hệ chưa tổng hợp thành khuyến cáo. Muốn dùng cho người "
              "bệnh: dựng tổng hợp qua skill `cap-nhat-chung-cu-y-khoa` với câu hỏi của vấn đề." % (len(chua_noi), NGUONG_NGUON_CHUNG),
              "", "*Bảng 2. Vấn đề chưa có tổng hợp chứng cứ, nhiều bài trước.*", "",
              "| Vấn đề (nhóm EndNote) | Chuyên khoa | Bài (mới nhất) | Tình trạng cập nhật |", "|---|---|---|---|"]
        for x in chua_noi:
            gy = mh["goi_y"].get(x["group_id"])
            cks_x = [t for t in mh["ck_cua_nhom"].get(x["group_id"], []) if t != CHUA_XEP]
            L.append("| %s | %s | %d%s | %s |" % (
                _o(ten_hien(x)), ", ".join(cks_x) or ("%s (gợi ý: %s)" % (CHUA_XEP, gy[0]) if gy else CHUA_XEP), x["so_bai"],
                (" (%s)" % x["nam_moi"]) if x["nam_moi"] else "", tinh_trang(x)))
        L.append("")
    else:
        L += ["Mọi nhóm có bài đều đã nối với ít nhất một tổng hợp chứng cứ.", ""]
    L += ["## 4. Giao thoa liên chuyên khoa", ""]
    if mh["giao"]:
        L += ["Hai vấn đề thuộc hai chuyên khoa khác nhau chứa cùng bản ghi EndNote — nơi câu hỏi liên chuyên khoa thường nằm. "
              "%d cặp, %d đầu:" % (len(mh["giao"]), min(len(mh["giao"]), TOP_GIAO)), "",
              "*Bảng 3. Cặp vấn đề giao thoa, nhiều bản ghi chung trước.*", "",
              "| Vấn đề A (chuyên khoa) | Vấn đề B (chuyên khoa) | Bản ghi chung |", "|---|---|---|"]
        for a, b, n in mh["giao"][:TOP_GIAO]:
            L.append("| %s (%s) | %s (%s) | %d |" % (
                _o(ten_hien(a)), ", ".join(mh["ck_cua_nhom"].get(a["group_id"], [])), _o(ten_hien(b)),
                ", ".join(mh["ck_cua_nhom"].get(b["group_id"], [])), n))
        L.append("")
    else:
        L += ["Chưa có cặp vấn đề nào giữa hai chuyên khoa chung ≥ %d bản ghi." % NGUONG_GIAO, ""]
    L += ["## 5. Tổng hợp chứng cứ dùng chung nhiều chuyên khoa", ""]
    if mh["lien_ck"]:
        L += ["*Bảng 4. Tổng hợp chứng cứ nối với vấn đề của từ hai chuyên khoa trở lên.*", "",
              "| Tổng hợp chứng cứ | Chuyên khoa |", "|---|---|"]
        for s, cks_s in mh["lien_ck"][:TOP_GIAO]:
            L.append("| [[%s]] | %s |" % (s, ", ".join(cks_s)))
        L.append("")
    else:
        L += ["Chưa có tổng hợp nào nối với vấn đề của hai chuyên khoa trở lên.", ""]
    L += _phuong_phap(KT, mh, "6")
    L += ["**Làm mới bản đồ (cho máy):** cây chuyên khoa `python3 tools/cay_chuyen_khoa_endnote.py --ghi` (đọc bản sao thư viện, "
          "không ghi EndNote) · rà soát định kỳ `tools/cap_nhat_thang_thu_muc_endnote.py` · ứng viên chứng cứ cho câu hỏi chưa chắc "
          "`python3 tools/tim_chung_cu_khoang_trong.py --ghi`.", ""]
    L[L.index(MUC_LUC)] = _muc_luc(L)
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
