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
from collections import Counter
from pathlib import Path
from urllib.parse import quote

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
TOP_RO_NHOM = 12            # mục «áp dụng được» liệt kê dưới mỗi vấn đề
TOP_KT_CK = 15              # khoảng trống ưu tiên của một chuyên khoa
TOP_RO_CK = 15              # khuyến cáo chứng cứ mạnh nhất nêu ở mục 2 của trang chuyên khoa (đủ hơn ở từng vấn đề)
TOP_GIAO = 20
PHIEN_BAN = 4               # đổi khuôn trang chuyên khoa ⇒ tăng số này: chỉ các trang này được làm mới, không sinh lại cả vault
TEP_DA_XET = Path(__file__).resolve().parents[1] / "sync" / "da-xet-tinh-moi.json"
NGUONG_CAU_GAN_TRUNG = 0.5  # hai câu hỏi cùng nguồn giống nhau từ chừng này (Jaccard từ khoá) thì coi là gần như một câu
TOP_LIEN_CK = 6             # vấn đề liên chuyên khoa nêu kèm câu hỏi và bài dùng chung; số còn lại nêu tên, vẫn bấm được
TOP_BAI_CHUNG = 8           # bài dùng chung liệt kê cho mỗi cặp vấn đề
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
PHIEU_DA_XET = ("✅", "Đã xét chứng cứ mới, câu trả lời không đổi")
PHIEU_VAN_BAN_CU = ("🕒", "Không có bài mới phải đọc; còn văn bản từ 5 năm cần kiểm bản thay thế")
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
def _lat_cat(c: dict) -> dict:
    """Phần của một lát cắt mà trang cần: văn bản từ 5 năm chưa kiểm, và TÊN từng bài mới (phiếu có sẵn, trang cũ chỉ in số đếm)."""
    uv = c.get("ung_vien") if isinstance(c.get("ung_vien"), dict) else {}
    do = c.get("do") if isinstance(c.get("do"), dict) else {}
    return {"khoa": str(c["khoa"]), "lat": str(c.get("lat") or ""), "ngay": str(c.get("ngay") or ""), "watchlist": str(c.get("watchlist") or ""),
            "cu": [str(v) for v in (do.get("m1_ds") or [])],
            "moi": [(loai, str(v.get("pmid") or ""), str(v.get("tieu_de") or ""), str(v.get("ngay") or "")[:4])
                    for k, loai in (("guideline", "hướng dẫn hoặc đồng thuận"), ("sr_ma", "tổng quan"), ("rct", "thử nghiệm ngẫu nhiên"))
                    for v in (uv.get(k) or []) if isinstance(v, dict) and v.get("pmid")]}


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
                                   "lat_cat": [_lat_cat(c) for c in (x.get("lat_cat") or []) if isinstance(c, dict) and c.get("khoa")],
                                   "ly_do_khong_do": [str(v) for v in (x.get("khong_do") or [])],
                                   "cho_quet": [{"watchlist": str(c.get("watchlist") or ""), "ngay_ban": str(c.get("ngay_ban") or "")}
                                                for c in (x.get("cho_quet") or []) if isinstance(c, dict)]}
    return {"thang": str(d.get("thang") or ""), "ngay": str(d.get("sinh_luc") or "")[:10], "nhom": nhom}


def doc_da_xet(tep: Path | None = None) -> dict:
    """Sổ kết luận đã xét (bài mới, văn bản cũ). Vắng hoặc hỏng ⇒ rỗng: trang nói «chưa xét», không bao giờ nói «đã xét»."""
    try:
        d = json.loads((tep or TEP_DA_XET).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = None
    d = d if isinstance(d, dict) else {}
    return {k: d[k] if isinstance(d.get(k), dict) else {} for k in ("bai_moi", "van_ban")}


def van_tay_lop(vt_cay: str, phieu) -> str:
    """Vân tay cả lớp: cây EndNote, phiếu rà định kỳ, sổ đã xét, khuôn trang."""
    return "%s:%s:%s:%d" % (vt_cay, van_tay_phieu(phieu), van_tay_phieu(doc_da_xet()), PHIEN_BAN)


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
                 de_tai: dict | None = None, da_xet: dict | None = None, hinh: dict | None = None) -> dict:
    """Mô hình đầy đủ của bản đồ. `hinh` = {slug vấn đề: ((slug bảng hình ảnh, mã mục, tiêu đề), …)} (`obsidian_hinh_anh.noi_du_lieu`). `KT` = mô-đun lớp khoảng trống (dùng `trang_thai`, `phan_loai`). `de_tai` = {mã đề tài: tên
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
        xet_xong = _da_xet_het(rp, da_xet, cd_theo, khoa_sang_slug)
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
        nhom.append({"group_id": n["group_id"], "uuid": n.get("uuid", ""), "ten": n.get("ten", ""), "ten_doc": n.get("ten_doc", ""), "rec": song,
                     "ids": ids, "so_bai": len(song), "nam_moi": max(nam) if nam else "", "phieu": rp, "xet_xong": xet_xong,
                     "trang_thai": xet_xong or _trang_thai_phieu(rp, co_phieu=bool(pn), so_bai=len(song), ten=str(n.get("ten") or ""), loi=str(n.get("loi") or "")),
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
    # chỗ đứng của từng vấn đề: [(chuyên khoa, tên trang, mã khối)] — cùng cách đánh số của `trang_ck`, để trang nào nhắc tới vấn đề cũng bấm tới được
    cho: dict = {}
    for c in ck:
        for i, x in enumerate(c["nhom"], 1):
            cho.setdefault(x["group_id"], []).append((c["ten"], c["trang"], _neo(i)))
    trang_cua: dict = {}
    for c in ck:
        trang_cua.setdefault(c["ten"], c["trang"])
    ten_nguon = {khoa_muc(m): m.ten_nguon for cd in chu_de for m in cd.muc if khoa_muc(m) and getattr(m, "ten_nguon", "")}
    dung_cho: dict = {}
    for s, muc_h in sorted((hinh or {}).items()):
        for b in dict.fromkeys(b for b, _ma, _t in muc_h):
            dung_cho.setdefault(b, []).append(s)
    return {"hinh": hinh or {}, "hinh_dung_cho": dung_cho, "chuyen_khoa": ck, "da_xet": da_xet or {"bai_moi": {}, "van_ban": {}}, "cho": cho, "trang_cua": trang_cua, "ten_nguon": ten_nguon, "ban_ghi": ban_ghi, "k2s": dict(khoa_sang_slug),
            "ma_cua": {cd.slug: frozenset(m.ma for m in cd.muc if m.ma) for cd in chu_de}, "nhom": nhom, "giao": giao, "giao_cua": giao_cua, "ck_cua_nhom": ck_cua_nhom,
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
    if x.get("ten_doc"):
        return x["ten_doc"]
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


def _lien_ck(ten: str, mh: dict, bang: bool = False) -> str:
    """Tên chuyên khoa bấm được tới trang của nó; không có trang ⇒ chữ thường."""
    t = mh["trang_cua"].get(ten)
    return "[[%s%s|%s]]" % (t, "\\" if bang else "", _alias(ten)) if t else _o(ten)


def _lien_vd(x: dict, mh: dict, ck: str = "", bang: bool = False) -> str:
    """Tên vấn đề bấm được tới đúng phần chi tiết của nó (`ck`: ưu tiên trang của chuyên khoa này)."""
    ds = mh["cho"].get(x["group_id"]) or []
    if not ds:
        return "«%s»" % _o(ten_hien(x))
    _t, trang, neo = next((d for d in ds if d[0] == ck), ds[0])
    return "[[%s#^%s%s|%s]]" % (trang, neo, "\\" if bang else "", _alias(ten_hien(x)))


def _lien_bai(r: int, mh: dict) -> str:
    """Một bản ghi EndNote bấm được: hồ sơ nguồn trong vault, không có thì trang PubMed hoặc DOI."""
    p, d = mh["ban_ghi"][str(r)][:2]
    for k in (("PMID", p), ("DOI", str(d or "").strip().lower())):
        if k[1] and mh["ten_nguon"].get(k):
            return "[[%s]]" % mh["ten_nguon"][k]
    if p:
        return "[PMID %s](https://pubmed.ncbi.nlm.nih.gov/%s/)" % (p, p)
    return "[DOI %s](https://doi.org/%s)" % (d, quote(str(d), safe="/:.;-_")) if d else ""


def _lien_muc_cua(m, chu: str) -> str:
    """`chu` bấm được tới đúng khuyến cáo trong ghi chú chủ đề."""
    neo = "#^%s" % _neo_muc(m.ma) if getattr(m, "ma", "") else ""
    return "[[%s%s|%s]]" % (m.slug, neo, _alias(re.sub(r"\\?\*", "", chu)))


def _neo_muc(ma: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", unicodedata.normalize("NFKD", ma).lower()).strip("-")


def dong_lien_ck(x: dict, mh: dict, KT) -> list:
    """Mục «Liên chuyên khoa»: mỗi vấn đề liên quan bấm tới được, kèm CÁI GÌ nối hai vấn đề: câu hỏi cùng vướng và bài dùng chung (26/12/2026, bác
    sĩ: «Tạo Hyperlink tạo kết nối vấn đề một cách liên tục»; bản trước chỉ ghi «6 bản ghi chung»)."""
    ds = sorted(mh["giao_cua"].get(x["group_id"], []), key=lambda t: (-t[1], _khoa_ten(t[0]["ten"]), t[0]["group_id"]))
    if not ds:
        return []
    L = ["- **Liên chuyên khoa:**"]
    for y, n in ds[:TOP_LIEN_CK]:
        cks = [t for t in mh["ck_cua_nhom"].get(y["group_id"], []) if t != CHUA_XEP]
        L.append("    - %s: %s" % (", ".join(_lien_ck(t, mh) for t in cks), _lien_vd(y, mh, cks[0] if cks else "")))
        khoa_y = {g.khoa_gom for g in y["kts"]}
        chung = _sap_kt([(g, x) for g in x["kts"] if g.khoa_gom in khoa_y])
        if chung:
            L.append("        - Cùng câu hỏi chưa chắc: %s" % "; ".join(_lien_muc_cua(g.chinh, KT.dien_giai(g.chinh).cau_hoi) for g, _x in chung))
        bai = [b for b in (_lien_bai(r, mh) for r in sorted(set(x["rec"]) & set(y["rec"]))) if b]
        L.append("        - %d bài dùng chung: %s" % (n, "; ".join(bai[:TOP_BAI_CHUNG]) + (
            " và %d bài khác" % (n - TOP_BAI_CHUNG) if len(bai) > TOP_BAI_CHUNG else "")) if bai else "        - %d bài dùng chung" % n)
    con = ds[TOP_LIEN_CK:]
    if con:
        L.append("    - Liên quan ít hơn: %s" % "; ".join("%s (%d bài)" % (_lien_vd(y, mh), n) for y, n in con))
    return L


def _khoa_van_ban(m) -> str:
    """Khoá của một văn bản trong sổ đã xét: PMID, không có thì số hiệu «361/QĐ-BYT»."""
    k = khoa_muc(m)
    if k and k[0] == "PMID":
        return k[1]
    s = re.search(r"\b(\d+/[A-ZĐ0-9][\w-]*)", str((m.chi_tiet or {}).get("source") or ""))
    return s.group(1) if s else (k[1] if k else "")


def _van_ban_cu(lc: dict, cd) -> list:
    """Các mục «từ 5 năm» gộp theo VĂN BẢN: [(khoá, [mục])]. Đo 26/12/2026: trang đau lưng ghi «7 guideline» mà chỉ có ba văn bản."""
    theo: dict = {}
    for m in (cd.muc if cd else ()):
        if m.ma in lc["cu"]:
            theo.setdefault(_khoa_van_ban(m) or m.ma, []).append(m)
    return list(theo.items())


def _da_xet_het(rp: dict | None, da_xet: dict | None, cd_theo: dict, k2s: dict) -> tuple | None:
    """Nhãn thật của một vấn đề mà phiếu xếp «có chứng cứ mới»: mọi bài mới và văn bản cũ đã có kết luận ⇒ đã xét; không còn bài mới phải đọc nhưng còn
    văn bản cũ chưa kiểm xong ⇒ nói đúng như thế. Còn bài chưa xét, văn bản đã có bản mới, hoặc phiếu không kê chi tiết ⇒ None (giữ nhãn phiếu)."""
    if not rp or rp["nhom"] != "a":
        return None
    da_xet = da_xet or {"bai_moi": {}, "van_ban": {}}
    co, con_cu = False, False
    for lc in rp.get("lat_cat") or []:
        so = da_xet["bai_moi"].get(lc["lat"]) or {}
        if any(p not in so for _l, p, _t, _n in lc["moi"]):
            return None
        cd = cd_theo.get(k2s.get(lc["khoa"], ""))
        vb = _van_ban_cu(lc, cd)
        thay = [(da_xet["van_ban"].get(k) or {}).get("thay") for k, _m in vb]
        if "co_ban_moi" in thay:
            return None
        con_cu = con_cu or bool(lc["cu"]) and (not vb or any(v != "khong_thay" for v in thay))
        co = co or bool(lc["moi"] or lc["cu"])
    return (PHIEU_VAN_BAN_CU if con_cu else PHIEU_DA_XET) if co else None


def dong_tra_loi(x: dict, mh: dict, KT, neo: str) -> list:
    """Mở đầu của một vấn đề: câu trả lời ngắn, nên làm, không nên làm, dấu hiệu nguy hiểm, lấy nguyên văn từ bản tổng hợp chính (26/12/2026, bác sĩ:
    «không thể đọc và hiểu vấn đề một cách liên tục»; bản trước mở đầu bằng «51 bài trong EndNote · 🔁 … · 6 câu hỏi»)."""
    s = _chinh(x, mh)
    tt = mh["cd"][s].tom_tat if s and mh["cd"][s].tom_tat else {}
    co = mh["ma_cua"].get(s, frozenset())
    duoi = (" ^%s" % neo) if neo else ""
    if not tt.get("conclusion"):
        ds = _gan(x) + _chung(x)
        cau = ("Vấn đề này chưa có bản tổng hợp riêng; câu trả lời nằm rải ở %s." % ", ".join("[[%s]]" % t for t in ds[:3])) if ds else (
            "Chưa có bản tổng hợp nào trả lời vấn đề này." if not _co_noi(x) else
            "Vấn đề này chưa có bản tổng hợp riêng; các khuyến cáo và câu hỏi bên dưới lấy từ bản tổng hợp khác dùng cùng tài liệu.")
        return [cau + duoi, ""]
    y = [c for c in KT.DG.tach_cau(tt["conclusion"]) if not RE_CAU_HO_SO.search(c)] or [str(tt["conclusion"])]
    L = ["**Trả lời ngắn.** %s%s" % (_chu(y[0], co, s, KT), duoi), ""] + ["- %s" % _chu(c, co, s, KT) for c in y[1:]] + [
        "- Đọc đầy đủ: [[%s]]." % s, ""]
    for k, nhan in (("doNow", "Nên làm"), ("dontDo", "Không nên làm"), ("redFlags", "Dấu hiệu nguy hiểm")):
        ds = tt.get(k)
        L += KT.DG.TBO.dong_nhan(nhan, [_viec_co_can_cu(y, s, mh, KT) for y in ds if str(y or "").strip()] if isinstance(ds, list) else "")
    return L + [""]


# Câu THUẦN về việc soạn hồ sơ, không nói gì về người bệnh: bỏ khỏi phần trả lời (vẫn còn nguyên ở ghi chú chủ đề). Câu «Bản 14/11/2026: … nhãn FDA
# cảnh báo …» mang nội dung lâm sàng nên GIỮ (đo 26/12/2026: phép lọc theo chữ đầu câu từng bỏ mất một cảnh báo thuốc).
RE_CAU_HO_SO = re.compile(r"^Bản [\d/]+ thêm (?:\[?ITEM-\w+\]?(?:…|, | và )?)+, đều ở mức [^.]*\.?$|^Bản [\d/]+ gồm \d+ mục chứng cứ|^Cần bác sĩ kiểm chứng\.?$|"
                         r"^Quyết định của (?:các )?mục cũ giữ nguyên\.?$", re.I)


def _chu(s, co, slug: str, KT) -> str:
    """Chữ hồ sơ cho người đọc: «ITEM-40» ⇒ «mục 40» bấm được; mã không có trong chủ đề thì giữ nguyên."""
    s = RE_VAN_HANH.sub("do hệ gợi ý, không phải chữ của nguồn", str(s).replace("[ITEM-", "[ ITEM-"))
    return re.sub(r"\|ITEM-0*(\d+\w?)\]\]", r"|mục \1]]", KT.DG.md(s, co, slug))


RE_VAN_HANH = re.compile(r"(?:là )?(?:bước vận hành|đánh giá vận hành)(?: của (?:dashboard|nhóm soạn|bảng))?", re.I)
RE_CAN_CU = re.compile(r"\s*\((ITEM-\d+[A-Za-z]?(?:\s*[,;]\s*ITEM-\d+[A-Za-z]?)*)\)\s*\.?$")


def _viec_co_can_cu(y, s: str, mh: dict, KT) -> str:
    """Một việc trong câu trả lời: mã «(ITEM-12)» ở cuối đổi thành loại chứng cứ và độ chắc chắn, bấm vào thì mở đúng khuyến cáo. Mã không cho người
    đọc biết việc ấy dựa trên cái gì."""
    y, co = str(y).replace("[ITEM-", "[ ITEM-").strip(), mh["ma_cua"].get(s, frozenset())
    k = RE_CAN_CU.search(y)
    theo = {m.ma: m for m in mh["cd"][s].muc}
    mas = re.findall(r"ITEM-\w+", k.group(1)) if k else []
    if not mas or any(a not in theo for a in mas):
        return _chu(y, co, s, KT)
    cc = []
    for a in mas:
        chu = KT.DG.do_manh(theo[a].chi_tiet or {"gradeLevel": theo[a].grade})
        cc.append(_lien_muc_cua(theo[a], chu[0].lower() + chu[1:] if chu else a))
    return "%s. *Căn cứ:* %s." % (_chu(y[:k.start()], co, s, KT).rstrip(". "), "; ".join(cc))


def _pmid_bam(chu: str) -> str:
    return re.sub(r"(?<![\[\w])PMID (\d{5,9})\b(?!\])", r"[PMID \1](https://pubmed.ncbi.nlm.nih.gov/\1/)", chu)


def _chinh(x: dict, mh: dict) -> str:
    """Bản tổng hợp chính của vấn đề (đã khai); nhiều bản ⇒ bản dùng chung nhiều tài liệu nhất."""
    ds = [s for s in _gan(x) if s in mh["cd"]]
    return min(ds, key=lambda s: (-x["lien"][s][1], s)) if ds else ""


def cau_hoi_day_du(x: dict, mh: dict) -> str:
    """Tên vấn đề để đặt tiêu đề: tên nhóm EndNote bị cắt «…» thì lấy câu hỏi đầy đủ của bản tổng hợp có cùng phần đầu."""
    t = ten_hien(x)
    if t.endswith("…"):
        dau = _khoa_ten(re.sub(r"\s+", " ", t[:-1]))
        for s in _gan(x):
            h = re.sub(r"\s+", " ", re.sub(r"\*+", "", str(mh["cd"][s].cau_hoi))).strip() if s in mh["cd"] else ""
            if _khoa_ten(h).startswith(dau):
                return h
    return t


def dong_con_moi(x: dict, mh: dict, KT) -> list:
    """Mục «Chứng cứ này còn mới không»: gọi TÊN từng bài mới và từng văn bản cũ, kèm kết luận đã xét hoặc việc phải làm. Bản trước ghi
    «DauLung_ThanKinhToa_NgoaiTru: M1 7 guideline ≥ 5 năm chưa kiểm phiên bản (ITEM-01…)» và «5 tổng quan/RCT mới (≥ 5)»."""
    ph, dong = x["phieu"] or {}, KT.DG.TBO.dong_nhan
    lat = [lc for lc in ph.get("lat_cat") or [] if lc["moi"] or lc["cu"]]
    if not lat:
        return dong("Chứng cứ này còn mới không", [_o(tinh_trang(x)), *[_ly_do_phieu(y, mh, KT) for y in (ph.get("ly_do") or [])[:4]],
                                                   *[_o(y) for y in [ph.get("ghi_chu") or "", *_dong_ra(ph, mh)]]])
    L, da = ["- **Chứng cứ này còn mới không:** %s." % _o(x["trang_thai"][1][0].lower() + x["trang_thai"][1][1:] if x.get("xet_xong") else (
        "bộ quét tìm được bài mới hoặc văn bản đã cũ, phần chưa xét ghi rõ dưới đây" if can_cap_nhat(x) else "không có gì phải cập nhật gấp"))], mh["da_xet"]
    for lc in lat:
        s = mh["k2s"].get(lc["khoa"], "")
        co = mh["ma_cua"].get(s, frozenset())
        so = da["bai_moi"].get(lc["lat"]) or {}
        xong = [b for b in lc["moi"] if b[1] in so]
        chua = [b for b in lc["moi"] if b[1] not in so]
        bai = lambda b: "[%s](https://pubmed.ncbi.nlm.nih.gov/%s/) (%s, %s)" % (  # noqa: E731
            _o(b[2]).replace("[", "(").replace("]", ")").rstrip(". "), b[1], b[0], b[3] or "chưa rõ năm")
        if len(lat) > 1 and s:
            L.append("    - Bản tổng hợp [[%s]]:" % s)
        if xong:
            L.append("    - **Bài mới đã xét, đọc ở bản tóm tắt trên PubMed (%d):**" % len(xong))
            L += ["        - %s: %s (xét ngày %s)." % (bai(b), _pmid_bam(KT.DG.md(so[b[1]].get("ket_luan"))), _ngay_viet(so[b[1]].get("ngay"))) for b in xong]
        if chua:
            L.append("    - **Bài mới chưa xét (%d).** Bộ quét lấy theo danh sách giám sát%s, nên có thể có bài nói về bệnh khác; chưa dùng cho người bệnh:" % (
                len(chua), " «%s»" % _o(lc["watchlist"]) if lc["watchlist"] else ""))
            L += ["        - %s" % bai(b) for b in chua]
        vb = _van_ban_cu(lc, mh["cd"].get(s))
        if vb:
            L.append("    - **Văn bản từ 5 năm trở lên (%d):**" % len(vb))
        for k, ms in vb:
            r = da["van_ban"].get(k)
            m = ms[0]
            ten = _nguon_md(m) if getattr(m, "ten_nguon", "") else _o((m.chi_tiet or {}).get("source") or k)
            L.append("        - %s%s, nền của %s. %s" % (
                ten, " (%s)" % m.nam if m.nam else "", ", ".join(KT.DG.lien_muc(y.ma, s) if y.ma in co else y.ma for y in ms),
                "Đã kiểm ngày %s: %s." % (_ngay_viet(r.get("ngay")), _pmid_bam(KT.DG.md(r.get("ket_luan")))) if r else
                "Chưa kiểm có bản thay thế hay chưa; khi dùng phải nhớ đây là bản cũ."))
    return L + ["    - %s." % y for y in _dong_ra(ph, mh)]


def _chia_cau_hoi(ds: list, x: dict) -> tuple:
    """(câu của chính vấn đề, câu của chủ đề liên quan). Chính vấn đề = bản tổng hợp chính; chưa có thì bản góp nhiều câu nhất. Trước 26/12/2026 hai
    loại trộn vào nhau: vấn đề tiên lượng lupus mở đầu bằng câu về gãy xương do corticoid."""
    chinh = {g.chinh.slug for g, _x in ds} & set(_gan(x))
    if not chinh and ds:
        dem = Counter(g.chinh.slug for g, _x in ds)
        chinh = {min(dem, key=lambda s: (-dem[s], s))}
    return [t for t in ds if t[0].chinh.slug in chinh], [t for t in ds if t[0].chinh.slug not in chinh]


def dong_cau_hoi(ds: list, x: dict, mh: dict, KT, neo: str) -> list:
    """Phần «Những điều chưa chắc»: mỗi câu hỏi hiện ĐÚNG MỘT LẦN, đọc từ trên xuống là một lập luận: hỏi gì ở người bệnh nào → kết quả hiện có → chắc
    đến đâu → nên làm gì. Xếp theo cách ra quyết định, câu của chủ đề liên quan gập lại phía sau (26/12/2026, bác sĩ: «Phải rõ ràng là câu hỏi gì và
    phải đề xuất hay giải quyết triệt để», «không thể liền mạch tư duy»; bản trước in mỗi câu hai lần và lặp cùng câu khuôn ở từng câu)."""
    if not ds:
        return ["**Những điều chưa chắc:** không có câu nào.", ""]
    rieng, khac = _chia_cau_hoi(ds, x)
    dg = [KT.dien_giai(g.chinh) for g, _x in rieng]
    L = ["**Những điều chưa chắc, và nên làm gì lúc này (%d câu hỏi)**" % len(rieng), ""]
    so, xep = 0, [(k, [i for i, d in enumerate(dg) if d.nhom == k]) for k in KT.DG.NHOM]
    thu_tu = {i: n for n, i in enumerate((i for _k, ii in xep for i in ii), 1)}
    for k, ii in xep:
        if not ii:
            continue
        L += ["*%s (%d).* %s" % (KT.DG.NHOM[k][0], len(ii), KT.DG.NHOM[k][1]), ""]
        for i in ii:
            so += 1
            g, d = rieng[i][0], dg[i]
            m, co = g.chinh, mh["ma_cua"].get(g.chinh.slug, frozenset())
            tt, bai = KT.bai_moi_phai_doc(g)
            L += KT.DG.TBO.the(KT.DG.md(d.cau_hoi), [
                ("Đã biết", _chu(KT.DG.o_da_biet(d), co, m.slug, KT)),
                ("Vì sao chưa chắc", _chu(" ".join(RE_DO_CHAC_KHUON.sub(r"\1.", y) for y in d.vi_sao[:2]), co, m.slug, KT)),
                ("Xử trí lúc này", _chu(d.xu_tri, co, m.slug, KT) + _trung_nguon(i, rieng, dg, thu_tu, KT)),
                (NHAN_BAI_MOI.get(tt, ""), bai),
                ("Căn cứ", "%s · nguồn %s%s" % (_lien_muc_cua(m, "đọc khuyến cáo đầy đủ"), _nguon_md(m), (" (%s)" % m.nam) if getattr(m, "nam", "") else ""))],
                so=so, neo=_neo_cau(neo, thu_tu[i]) if neo else "")
    tt = Counter(KT.bai_moi_phai_doc(g)[0] for g, _x in rieng)
    cau = [chu % tt[k] for k, chu in (("co", "%d câu có bài mới hơn chờ đọc, đã ghi ở từng câu"), ("het", "%d câu đã tìm, không còn bài mới hơn phải đọc"),
                                      ("chua", "⚪ %d câu chưa tìm")) if tt[k]]
    L += [("*Bài mới hơn trên PubMed: %s.* " % "; ".join(cau) if cau else "") + "Muốn chọn câu hỏi làm đề tài nghiên cứu: [[%s]]." % KT.TEN_TRANG_DE_XUAT, ""]
    theo: dict = {}
    for g, _x in khac:
        theo.setdefault(g.chinh.slug, []).append(g)
    for s, gs in sorted(theo.items(), key=lambda t: (-len(t[1]), t[0])):
        L.append("> [!note]- Câu hỏi của chủ đề liên quan (%d): %s" % (len(gs), _ten_chu_de(s, mh)))
        for g in gs:
            d = KT.dien_giai(g.chinh)
            L.append("> - %s" % _lien_muc_cua(g.chinh, d.cau_hoi))
            L.append(">     - **%s.** %s" % (KT.DG.NHOM[d.nhom][0], _chu(KT.DG.o_xu_tri(d), mh["ma_cua"].get(s, frozenset()), s, KT)))
        L.append("")
    return L


NHAN_BAI_MOI = {"co": "Bài mới hơn chờ đọc", "rut": "Việc phải làm", "cho": "Đang chờ"}
RE_DO_CHAC_KHUON = re.compile(r"^(Độ chắc chắn (?:rất )?thấp): kết quả thật có thể khác nhiều so với con số trên\.?$")


def _ten_chu_de(s: str, mh: dict) -> str:
    """Tên người đọc hiểu của một bản tổng hợp: phần đầu câu hỏi của nó, bấm được."""
    h = re.sub(r"\s+", " ", re.sub(r"\*+", "", str(mh["cd"][s].cau_hoi or ""))).strip() if s in mh["cd"] else ""
    ten = re.split(r"[:;?(]| — ", h)[0].strip()
    return "[[%s|%s]]" % (s, _alias(ten)) if 6 <= len(ten) <= 120 else "[[%s]]" % s


def _trung_nguon(i: int, ds: list, dg: list, thu_tu: dict, KT) -> str:
    """Hai câu gần như một, cùng một nguồn, mà hồ sơ đề xuất khác nhau ⇒ nói ra để người đọc so, không chọn thay (đo 26/12/2026: hai câu về thuốc
    giãn cơ cùng PMID 34233900, một câu ghi tối đa 2 tuần, một câu ghi 5–7 ngày)."""
    g, d = ds[i][0], dg[i]
    for j, ((h, _x), e) in enumerate(zip(ds, dg)):
        if j != i and g.khoa_nguon and h.khoa_nguon == g.khoa_nguon and e.xu_tri != d.xu_tri and \
                KT.jaccard(KT.tu_khoa(e.cau_hoi), KT.tu_khoa(d.cau_hoi)) >= NGUONG_CAU_GAN_TRUNG:
            return " *Cùng nguồn và gần như cùng câu hỏi với câu %d nhưng đề xuất ghi khác; đọc cả hai trước khi quyết định.*" % thu_tu[j]
    return ""


def _neo_cau(neo: str, i: int) -> str:
    return "%s-cau-%d" % (neo, i)


def _ly_do_phieu(t: str, mh: dict, KT) -> str:
    """Lý do của đợt rà soát: «<khoá dashboard>: M1 7 guideline … (ITEM-01)» ⇒ tên chủ đề và mã khuyến cáo bấm được, bỏ mã phép đo của máy."""
    m = re.match(r"([A-Za-z0-9_]+):\s+(?:M\d+\s+)?(.+)$", t, re.S)
    s = mh["k2s"].get(m.group(1)) if m else None
    return "[[%s]]: %s" % (s, KT.DG.md(m.group(2), mh["ma_cua"].get(s, frozenset()), s)) if s else _o(t)


def _dem_kt_chu(kts, KT) -> str:
    """Số câu hỏi chưa chắc theo tình trạng, cùng tên nhóm với danh sách câu hỏi; mỗi câu thuộc đúng MỘT nhóm nên các số cộng lại bằng tổng."""
    tinh = [KT.dien_giai(g.chinh).nhom for g in kts]
    return ", ".join("%d %s" % (tinh.count(k), KT._CAU_DEM[k]) for k in KT.DG.NHOM if k in tinh) or "không có"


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


def can_cap_nhat(x: dict) -> bool:
    """Phiếu nói có bài mới hoặc văn bản cũ, và phần đó CHƯA được xét xong."""
    return (x["phieu"] or {}).get("nhom") == "a" and not x.get("xet_xong")


def _lop_nhom(x: dict) -> str:
    if any("rut" in g.loai for g in x["kts"]):
        return "ck_rut"
    if not _co_noi(x):
        return "ck_chua"
    if can_cap_nhat(x):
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
        if can_cap_nhat(x):
            ra.append("Đọc các bài và văn bản chưa xét ở mục «Chứng cứ này còn mới không»; bài nào làm đổi câu trả lời thì dựng bản tổng hợp nối tiếp.")
    elif nh == "c" and (x["phieu"] or {}).get("phu_loai") == "ebm_cu":
        ra.append("Nhóm của bản tổng hợp cũ; tài liệu đã nằm trong tổng hợp hiện hành ở trên ⇒ gộp hay lưu trữ nhóm là việc sắp xếp "
                  "thư viện (máy không ghi vào EndNote).")
    elif nh == "c" and (x["phieu"] or {}).get("phu_loai") == "noi_dung_that":
        ra.append("Nhóm chưa được khai thuộc tổng hợp nào dù có chung tài liệu với tổng hợp ở trên ⇒ khai nhóm → tổng hợp "
                  "(khai ở `~/.ebm-endnote.json`) để rà soát định kỳ canh nhóm, hoặc dựng tổng hợp riêng nếu câu hỏi khác.")
    elif nh == "b":
        ra.append("Tổng hợp chưa được giám sát tự động ⇒ duyệt đề xuất danh sách theo dõi (watchlist) để chứng cứ mới tự về.")
    return ra


def _chan_the(x: dict, m, i_van_de: dict | None) -> str:
    """Dòng cuối của thẻ: (vấn đề) · tổng hợp chứng cứ · nguồn. Mục chỉ nối qua tài liệu nằm trong nhóm thì nói rõ."""
    vd = "**Vấn đề:** [[#^%s|%s]] · " % (_neo(i_van_de[x["group_id"]]), _alias(ten_hien(x))) if i_van_de else ""
    mo = " (%s)" % _lien_muc_cua(m, "mở đúng khuyến cáo") if getattr(m, "ma", "") else ""
    return "%s**Chủ đề:** [[%s]]%s%s · **Nguồn:** %s%s" % (vd, m.slug, mo, " (qua tài liệu trong nhóm)" if _quan_he(x, m.slug) == "le" else "",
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


def _hinh_cua(x: dict, mh: dict) -> list:
    """Các hình ảnh nối vào vấn đề, theo bản tổng hợp đã gắn với nhóm; mỗi hình một lần."""
    return list(dict.fromkeys(h for s in _gan(x) for h in mh["hinh"].get(s, ())))


def dong_hinh(x: dict, mh: dict) -> list:
    """Dòng nối vấn đề với hình ảnh, hai chiều: vấn đề → từng hình (bấm tới thẻ có ảnh); bảng hình ảnh → các vấn đề dùng nó (26/12/2026, bác sĩ:
    «chưa có sự kết nối liền mạch với các vấn đề, các chuyên khoa»)."""
    dung = list(dict.fromkeys(v for s in _gan(x) for v in mh["hinh_dung_cho"].get(s, ())))
    if dung:
        return ["- **Dùng cho các vấn đề (%d):** %s" % (len(dung), " · ".join("[[%s]]" % v for v in dung)), ""]
    ds = _hinh_cua(x, mh)
    return ["- **Hình ảnh giúp quyết định (%d):** %s" % (len(ds), " · ".join("[[%s#^%s|%s]]" % (b, _neo_muc(ma), _alias(re.sub(r"\*+", "", t)))
                                                                         for b, ma, t in ds)), ""] if ds else []


def dong_hinh_ck(c: dict, mh: dict) -> list:
    """Đầu trang chuyên khoa: bảng hình ảnh của chuyên khoa, bao nhiêu vấn đề đã có hình. Bảng nằm ngay trong chuyên khoa đứng trước, rồi bảng mà các
    vấn đề của chuyên khoa dùng nhiều nhất."""
    rieng = [s for x in c["nhom"] for s in _gan(x) if s in mh["hinh_dung_cho"]]
    vd = [x for x in c["nhom"] if not any(s in mh["hinh_dung_cho"] for s in _gan(x))]
    dem = Counter(b for x in vd for b in dict.fromkeys(b for b, _ma, _t in _hinh_cua(x, mh)))
    bang = list(dict.fromkeys(rieng + [b for b, _n in sorted(dem.items(), key=lambda t: (-t[1], t[0]))]))
    if not bang:
        return []
    return ["**Chẩn đoán hình ảnh của chuyên khoa:** %s. %d/%d vấn đề có hình, xem dòng «Hình ảnh giúp quyết định» ở từng vấn đề. Tìm theo triệu "
            "chứng: [[00 Chẩn đoán hình ảnh]]." % (" · ".join("[[%s]]" % b for b in bang), sum(1 for x in vd if _hinh_cua(x, mh)), len(vd)), ""]


def muc_nhom(x: dict, mh: dict, KT, so: str = "", neo: str = "", di_tiep: str = "") -> list:
    """Chi tiết MỘT vấn đề, theo mạch lập luận khi khám: câu hỏi → trả lời ngắn (mang neo khối để Bảng 1 trỏ tới) → hình ảnh giúp quyết định → việc làm và căn cứ → khuyến cáo chắc
    nhất kèm con số → câu còn chưa chắc, đề xuất, lập luận → chứng cứ còn mới không → vấn đề liên quan → việc của hồ sơ."""
    L = ["### %s%s" % (("%s " % so) if so else "", _o(cau_hoi_day_du(x, mh))), ""]
    L += dong_tra_loi(x, mh, KT, neo) + dong_hinh(x, mh)
    dong = KT.DG.TBO.dong_nhan
    if x["ro"]:
        ds = _sap_ro([(m, x) for m in x["ro"]], KT)
        L += ["**Những việc có chứng cứ chắc, kèm con số (%d)**%s" % (len(ds), "" if len(ds) <= TOP_RO_NHOM else " — %d đầu:" % TOP_RO_NHOM), ""]
        L += _the_ro(ds[:TOP_RO_NHOM], KT)
    L += dong_cau_hoi(_sap_kt([(g, x) for g in x["kts"]]), x, mh, KT, neo)
    L += dong_con_moi(x, mh, KT)
    if x["loi"]:
        L += dong("Đo được không", "⚪ %s" % _o(x["loi"]))
    L += dong_lien_ck(x, mh, KT)
    L += dong("Tài liệu của vấn đề", [*_lien_txt(x).split("; "), "%d bài trong EndNote%s, nhóm «%s»" % (
        x["so_bai"], (", mới nhất năm %s" % x["nam_moi"]) if x["nam_moi"] else "", _o(x["ten"]))])
    L += dong("Việc còn phải làm cho hồ sơ", _viec_tiep(x, mh, KT)) + [""]
    if di_tiep:
        L += [di_tiep, ""]
    return L


def _di_tiep(ds: list, i: int, i_van_de: dict) -> str:
    """Dòng cuối của một vấn đề: sang vấn đề trước, vấn đề sau, về bảng các vấn đề."""
    phan = [(nhan, ds[j]) for nhan, j in (("Vấn đề trước", i - 1), ("Vấn đề sau", i + 1)) if 0 <= j < len(ds)]
    return " · ".join(["**%s:** [[#^%s|%s]]" % (n, _neo(i_van_de[y["group_id"]]), _alias(ten_hien(y))) for n, y in phan]
                      + ["[[#1. Các vấn đề|Về bảng các vấn đề]]"])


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


def _tom_tat_ck(c: dict, KT) -> str:
    ds = c["nhom"]
    cau = {g.khoa_gom: g for x in ds for g in x["kts"]}                      # một câu hỏi nối tới nhiều vấn đề chỉ đếm MỘT lần, một tình trạng
    kt_gop = len(cau)
    ro_gop = len({khoa_muc(m) or (m.slug, m.idx) for x in ds for m in x["ro"]})
    noi = sum(1 for x in ds if _co_noi(x))
    cap = sum(1 for x in ds if can_cap_nhat(x))
    return ("Chuyên khoa «%s» gồm **%d vấn đề** (nhóm EndNote) với **%d bài**. %d/%d vấn đề đã nối với tổng hợp chứng cứ của hệ. "
            "Có **%d việc nên làm** với chứng cứ mức cao hoặc trung bình, và **%d câu hỏi lâm sàng chưa có lời giải chắc chắn** (%s)%s." % (
                c["ten"], len(ds), sum(x["so_bai"] for x in ds), noi, len(ds), ro_gop, kt_gop, _dem_kt_chu(cau.values(), KT),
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
    L += [_tom_tat_ck(c, KT), "", *dong_hinh_ck(c, mh), MUC_LUC, ""]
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
        L += muc_nhom(x, mh, KT, so="5.%d" % i, neo=_neo(i), di_tiep=_di_tiep(c["nhom"], i - 1, i_van_de))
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
            kt, (str(sum(1 for x in ds if can_cap_nhat(x)))) if mh["co_phieu"] else "⚪"))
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
                _lien_vd(x, mh, bang=True), ", ".join(_lien_ck(t, mh, bang=True) for t in cks_x) or ("%s (gợi ý: %s)" % (CHUA_XEP, gy[0]) if gy else CHUA_XEP), x["so_bai"],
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
                _lien_vd(a, mh, bang=True), ", ".join(_lien_ck(t, mh, bang=True) for t in mh["ck_cua_nhom"].get(a["group_id"], [])), _lien_vd(b, mh, bang=True),
                ", ".join(_lien_ck(t, mh, bang=True) for t in mh["ck_cua_nhom"].get(b["group_id"], [])), n))
        L.append("")
    else:
        L += ["Chưa có cặp vấn đề nào giữa hai chuyên khoa chung ≥ %d bản ghi." % NGUONG_GIAO, ""]
    L += ["## 5. Tổng hợp chứng cứ dùng chung nhiều chuyên khoa", ""]
    if mh["lien_ck"]:
        L += ["*Bảng 4. Tổng hợp chứng cứ nối với vấn đề của từ hai chuyên khoa trở lên.*", "",
              "| Tổng hợp chứng cứ | Chuyên khoa |", "|---|---|"]
        for s, cks_s in mh["lien_ck"][:TOP_GIAO]:
            L.append("| [[%s]] | %s |" % (s, ", ".join(_lien_ck(t, mh, bang=True) for t in cks_s)))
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
              de_tai: dict | None = None, da_xet: dict | None = None, hinh: dict | None = None) -> dict:
    """{đường tương đối trong «01 Chỉ mục»: (loại, tên chuyên khoa | "", dòng thân)} — exporter bọc YAML + chân trang.
    `de_tai` = {mã: tên ghi chú đề tài} (None ⇒ không nối nhóm đề tài)."""
    if not isinstance(cay, dict) or not cay.get("do_duoc"):
        return {"%s.md" % TEN_TRANG: ("ban-do-chuyen-khoa", "", trang_chua_do((cay or {}).get("ly_do", "")))}
    mh = dung_mo_hinh(cay, phieu, chu_de, kts, khoa_sang_slug, KT, de_tai=de_tai, da_xet=da_xet, hinh=hinh)
    ra = {"%s.md" % TEN_TRANG: ("ban-do-chuyen-khoa", "", trang_tong(mh, KT))}
    for c in mh["chuyen_khoa"]:
        ra["%s/%s.md" % (THU_MUC_CON, c["trang"])] = ("chuyen-khoa-endnote", c["ten"], trang_ck(c, mh, KT))
    return ra
