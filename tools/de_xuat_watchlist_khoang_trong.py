#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐỀ XUẤT WATCHLIST CHO KHOẢNG TRỐNG CHỨNG CỨ (G4, 12/12/2026) — chỉ ĐỀ XUẤT, không bao giờ ghi watchlist.json.

VÌ SAO CÓ. Bác sĩ nói trong chat 12/12/2026, nguyên văn: «Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên khoa
đã được đồng bộ giữa hệ thống với Endnote và Obsidian;Nhưng với những chứng cứ được cập nhật hãy xây dựng tính tự động,với
các khoảng trống cũng phải tự động hoàn thiện giúp tôi.Hãy cho đề xuất thực hiện vấn đề trên một cách tốt nhất» và «Ghép G
vào». Lớp «Bản đồ vấn đề và khoảng trống» (`tools/obsidian_khoang_trong.py`) chỉ ra chỗ chứng cứ còn chưa đủ (⛔) hay còn bất
định (⚖), nhưng không công cụ nào hỏi tiếp: «chủ đề chứa khoảng trống đó có được lượt quét định kỳ canh không?». Chủ đề không
có mục watchlist thì không lượt quét nào tìm bài mới cho nó — khoảng trống đứng yên, im lặng.

LÀM GÌ (chạy khô mặc định, không mạng, tất định):
  1. Liệt kê khoảng trống ⛔ `chua_du` / ⚖ `bat_dinh` của các chủ đề HIỆN HÀNH đã qua cổng (cùng nguồn với vault:
     `tim_chung_cu_khoang_trong.khoang_trong_hien_hanh`), theo từng chủ đề (dashboard).
  2. Đối chiếu với watchlist theo QUY LUẬT dưới đây.
  3. Chủ đề CHƯA CANH ⇒ soạn MỘT đề xuất / chủ đề gốc: truy vấn 4 tầng {guideline, sr_ma, rct, moi_vao_pubmed} đúng bất biến
     của `tools/ap_dung_de_xuat_watchlist.py`, kèm nhãn «chờ bác sĩ duyệt».
  4. `--ghi` mới ghi `EBM-Dashboards/watchlist.de-xuat.json` dưới khoá RIÊNG `_de_xuat_khoang_trong`: sao lưu trước, ghi
     nguyên tử, mọi khoá khác giữ nguyên từng giá trị (tự kiểm trước khi thay tệp). Dữ liệu không đổi ⇒ không ghi (0 đổi).

QUY LUẬT ĐỐI CHIẾU «chủ đề đã có mục canh» — chỉ tin ánh xạ NGƯỜI khai (BH28), không ghép theo độ giống tên:
  • Một chủ đề = một dashboard hiện hành (slug của vault). Tên tệp ⇒ (lát cắt, chủ đề gốc) bằng `dang_ky_chu_de.tach_ten`.
  • Lát cắt ⇒ mục watchlist bằng `chu_de_resolver.resolve` (một cửa duy nhất của hệ: ánh xạ người khai ở
    `EBM-Dashboards/giam-sat-chu-de.json` → `muc`, cấp lát cắt thắng cấp gốc; tên watchlist đúng nguyên văn).
  • ĐÃ CANH ⇔ resolver trả `watchlist` VÀ mục đó đang bật (`active`) trong watchlist.json. Mục bật mà không có tầng
    (nhóm cơ quan thẩm quyền, cố ý không áp thứ bậc) vẫn tính là canh.
  • CỐ Ý KHÔNG CANH ⇔ resolver trả `khong_can` (bản tin gộp người đã khai trong `khong_can`) ⇒ KHÔNG đề xuất, chỉ đếm.
  • CHƯA CANH ⇔ mọi trường hợp còn lại (gốc chưa khai ánh xạ, hoặc ánh xạ trỏ mục đang tắt/không có). Ánh xạ trỏ mục ĐANG
    TẮT ⇒ chỉ báo «bật lại mục X là quyết định của bác sĩ», KHÔNG soạn chủ đề mới (`ap_dung_de_xuat_watchlist` từ chối thêm
    chủ đề mới cho gốc đã ánh xạ — không âm thầm đổi ánh xạ người đã khai).
  • ⚪ KHÔNG ĐỐI CHIẾU ĐƯỢC ⇔ không thấy tệp dashboard của slug, tên tệp ngoài quy ước, hoặc không nạp được watchlist/ánh xạ
    (`loi` của resolver) — không bao giờ đọc thành «đã canh» hay «0 chủ đề chưa canh».
  • Chủ đề gốc đã có đề xuất ĐANG CHỜ ở khoá `_de_xuat_thu_muc_endnote` (phiếu tháng EndNote, trạng thái khác `DA_AP_DUNG`)
    ⇒ không đề xuất trùng, chỉ đếm.

SOẠN TRUY VẤN — tất định, không dịch, không phán y khoa:
  • Từ chủ đề tiếng Anh của tiêu đề NGUỒN mỗi khoảng trống, theo thứ tự ưu tiên: (a) tiêu đề PubMed trong tệp ứng viên
    `state/khoang-trong-ung-vien.json` (`tieu_de_goc`); (b) đoạn mang dáng tiêu đề trong trường `source` của mục dashboard
    (`tieu_de_tu_source`: thuần ASCII, ≥ 5 từ, có từ thường, không dáng danh sách tác giả/tên tạp chí). Không có ⇒ không dựng.
  • Tách từ bằng ĐÚNG `tim_chung_cu_khoang_trong.tu_khoa_en_thu_tu` và định dạng từ của `cau_tim` (≤ `SO_TU_TIM` từ đầu,
    AND, [tiab], từ ≥ 5 ký tự cắt đuôi `*`) — một nguồn với bộ tìm ứng viên khoảng trống. Mỗi khoảng trống một khối; các khối
    OR với nhau (≤ `TOI_DA_KHOI`, theo hạng ưu tiên của lớp khoảng trống).
  • Bộ lọc từng tầng chép nguyên từ mục người soạn «Đái tháo đường type 2 — điều trị» của watchlist (tầng rct bỏ danh sách tạp
    chí chuyên ngành — chọn tạp chí là phán đoán chuyên môn). `moi_vao_pubmed` = `edat` + `loc_thiet_ke:false`.
  • Không dựng được khối nào ⇒ mục mang `CHUA_SOAN_TRUY_VAN` (vòng đời của khuôn phiếu tháng: phiên người soạn).
  • Khuôn mục = khuôn `_de_xuat_thu_muc_endnote` (`cap_nhat_thang_thu_muc_endnote.de_xuat_watchlist`): `dashboard`,
    `chu_de_goc`, `topic_de_xuat`, `query`, `queries`, `trang_thai`, `san_luong_90_ngay`, `goi_y_watchlist_gan_ten`,
    `can_bac_si` — thêm `nhan`, `lat_cat`, `khoang_trong`, `soan_boi`. Không dựng khuôn thứ hai.

VÒNG ĐỜI (chỉ đề xuất; chép vào watchlist là quyết định của bác sĩ):
  `--ghi` (đề xuất `DA_SOAN`, `san_luong_90_ngay: null`) → đo sản lượng (cần mạng):
  `python3 tools/de_xuat_watchlist_khoang_trong.py --ban-nhap-do <tệp>` rồi
  `python3 tools/kiem_san_luong_giam_sat.py --watchlist <tệp>`; ghi số đo vào `san_luong_90_ngay` của mục → bác sĩ duyệt ⇒
  `python3 tools/ap_dung_de_xuat_watchlist.py --thu-muc-endnote --khoa _de_xuat_khoang_trong [--ap-dung]`.
  Chưa có số đo ⇒ chính `ap_dung_de_xuat_watchlist` từ chối («chưa có số đo sản lượng») — đúng thiết kế.
  Chạy lại `--ghi`: mục đã đo sản lượng, đã áp dụng hay có khoá `bac_si` được GIỮ NGUYÊN; mục nháp còn lại soạn lại từ dữ liệu.

CỜ `EBM_DE_XUAT_WATCHLIST_KHOANG_TRONG`: vắng/`bao` (mặc định) ⇒ chạy khô, chỉ báo; `--ghi` mới ghi. TẮT hẳn:
`EBM_DE_XUAT_WATCHLIST_KHOANG_TRONG=tat` (hoặc `0`/`off`) ⇒ in một dòng «đã tắt», mã 0, không đọc không ghi.

KHÔNG làm: không ghi `EBM-Dashboards/watchlist.json`, `giam-sat-chu-de.json`, dashboard, EndNote; không đổi
`decision`/`gradeLevel`; không gọi mạng/Claude API; không chạy agent.

Cách dùng:
  python3 tools/de_xuat_watchlist_khoang_trong.py [--goc <thư mục dữ liệu>]      # chạy khô: in số đo + đề xuất
  python3 tools/de_xuat_watchlist_khoang_trong.py --ghi                           # ghi khoá _de_xuat_khoang_trong
  python3 tools/de_xuat_watchlist_khoang_trong.py --ban-nhap-do <tệp.json>        # bản nháp watchlist để đo sản lượng
Mã thoát: 0 xong · 2 KHÔNG ĐỐI CHIẾU ĐƯỢC (watchlist/ánh xạ không đọc được; tệp đề xuất hỏng khi --ghi) · 3 không có dữ
liệu kho (EBM-Dashboards). Chạy Mac lẫn Windows (`Path`, UTF-8, `sys.executable`). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import importlib.util
import json
import os
import re
import shutil
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
KHOA = "_de_xuat_khoang_trong"
KHOA_THU_MUC = "_de_xuat_thu_muc_endnote"   # khoá của phiếu tháng EndNote (= ap_dung_de_xuat_watchlist.KHOA_THU_MUC)
CO = "EBM_DE_XUAT_WATCHLIST_KHOANG_TRONG"
GIA_TRI_TAT = ("0", "tat", "tắt", "off", "false", "no")
NHAN_CHO = "chờ bác sĩ duyệt"
LOAI_XET = ("chua_du", "bat_dinh")          # ⛔ · ⚖ — hai loại khoảng trống G4 xét
BIEU_TUONG = {"chua_du": "⛔", "bat_dinh": "⚖"}
TT_DA_SOAN = "DA_SOAN"
TT_CHUA_SOAN = "CHUA_SOAN_TRUY_VAN"         # = cap_nhat_thang_thu_muc_endnote.TT_CHUA_SOAN (test khoá hai bên khớp)
TT_DA_AP_DUNG = "DA_AP_DUNG"
TOI_DA_KHOI = 6                              # số khối khái niệm (khoảng trống) tối đa OR trong một đề xuất
DO_DAI_TEN = 120                             # cùng trần tên chủ đề đề xuất của khuôn phiếu tháng
SOAN_BOI = ("máy — tools/de_xuat_watchlist_khoang_trong.py (tất định: từ chủ đề tiêu đề nguồn của khoảng trống, tách bằng "
            "tim_chung_cu_khoang_trong.tu_khoa_en_thu_tu; bộ lọc tầng chép từ mục «Đái tháo đường type 2 — điều trị»; "
            "không dịch, không phán y khoa)")

# Bộ lọc tầng — chép nguyên từ mục người soạn «Đái tháo đường type 2 — điều trị» của EBM-Dashboards/watchlist.json.
LOC_GUIDELINE = '(practice guideline[pt] OR guideline[pt] OR "consensus statement"[pt])'
LOC_SR_MA = '(systematic review[pt] OR meta-analysis[pt] OR "Cochrane Database Syst Rev"[ta])'
LOC_RCT = "randomized controlled trial[pt]"
LOC_MOI = ('(randomized[ti] OR randomised[ti] OR trial[ti] OR "systematic review"[ti] OR meta-analysis[ti] OR '
           '"meta-analyses"[ti] OR "network meta-analysis"[ti] OR "umbrella review"[ti] OR "pooled analysis"[ti] OR '
           'guideline[ti] OR guidelines[ti] OR consensus[ti] OR "position statement"[ti] OR "scientific statement"[ti] OR '
           'recommendations[ti])')
# (tầng, bộ lọc, datetype, loc_thiet_ke) — thứ tự = BO_TANG_CHUAN của ap_dung_de_xuat_watchlist
TANG = (("guideline", LOC_GUIDELINE, "pdat", False), ("sr_ma", LOC_SR_MA, "pdat", True), ("rct", LOC_RCT, "pdat", True),
        ("moi_vao_pubmed", LOC_MOI, "edat", False))

_MOD: dict = {}


def _nap(ten: str, tep: str):
    """Nạp một công cụ dùng chung của tools/ (một nguồn, không chép logic). Tên riêng để không đè mô-đun người khác đã nạp."""
    if ten not in _MOD:
        spec = importlib.util.spec_from_file_location(ten, TOOLS / tep)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[ten] = mod
        spec.loader.exec_module(mod)
        _MOD[ten] = mod
    return _MOD[ten]


def _kt():
    return _nap("_g4_obsidian_khoang_trong", "obsidian_khoang_trong.py")


def _tim():
    return _nap("_g4_tim_chung_cu_khoang_trong", "tim_chung_cu_khoang_trong.py")


def _rs():
    return _nap("_g4_chu_de_resolver", "chu_de_resolver.py")


def _dk():
    return _nap("_g4_dang_ky_chu_de", "dang_ky_chu_de.py")


def co_tat(env: dict | None = None) -> bool:
    """Cờ tắt hẳn (`EBM_DE_XUAT_WATCHLIST_KHOANG_TRONG=tat`)."""
    return str((env if env is not None else os.environ).get(CO, "")).strip().lower() in GIA_TRI_TAT


# ───────────────────────────── soạn truy vấn ─────────────────────────────
_RE_INITIAL = re.compile(r"^[A-Z]{1,3}$")


def tieu_de_tu_source(source: str) -> str | None:
    """Đoạn mang dáng TIÊU ĐỀ tiếng Anh trong trường `source` (trích dẫn) của một mục dashboard; không có ⇒ None.
    Luật cố định (không đoán nghĩa): bỏ phần trong ngoặc; tách theo «. », « — », « – », «; »; một đoạn hợp lệ khi thuần ASCII,
    ≥ 5 từ, có ≥ 1 từ viết thường (tên tạp chí viết tắt như «Am J Respir Crit Care Med» không có), từ dáng chữ viết tắt tên
    (1–3 chữ hoa) ≤ 25% (danh sách tác giả), không chứa «et al». Chọn đoạn có nhiều từ chủ đề nhất; bằng nhau ⇒ đoạn nhiều từ
    hơn (tác giả tập thể «ASGE Standards of Practice Committee» ngắn hơn tiêu đề đứng sau nó); vẫn bằng ⇒ đoạn đầu."""
    s = unicodedata.normalize("NFC", str(source or ""))
    s = re.sub(r"\([^)]*\)", " ", s)
    tot, so_tot = None, (1, 0)
    for doan in re.split(r"\.\s+|\s+[—–]\s+|;\s+", s):
        doan = doan.strip(" .,:")
        if not doan or not doan.isascii() or "et al" in doan.lower():
            continue
        tu = re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", doan)
        if len(tu) < 5 or not any(t[0].islower() for t in tu):
            continue
        if sum(1 for t in tu if _RE_INITIAL.match(t)) > 0.25 * len(tu):
            continue
        n = (len(_tim().tu_khoa_en_thu_tu(doan)), len(tu))
        if n[0] >= 2 and n > so_tot:
            tot, so_tot = doan, n
    return tot


def khoi_khai_niem(tieu_de_en: str) -> tuple[str, list]:
    """(khối «(w1 AND w2 …)», danh sách từ) từ tiêu đề tiếng Anh — ĐÚNG phép tách và định dạng từ của `cau_tim`.
    Dưới 2 từ chủ đề ⇒ ("", từ) (một từ là quá rộng để canh một khoảng trống)."""
    T = _tim()
    tu = T.tu_khoa_en_thu_tu(tieu_de_en)[:T.SO_TU_TIM]
    if len(tu) < 2:
        return "", tu
    return "(%s)" % " AND ".join(("%s*[tiab]" if len(w) >= 5 else "%s[tiab]") % w for w in tu), tu


def tang_truy_van(khoi: list[str]) -> list[dict]:
    """Bốn tầng từ các khối khái niệm (OR) + bộ lọc tầng cố định."""
    kn = "(%s)" % " OR ".join(khoi)
    return [{"tang": t, "query": "%s AND %s" % (kn, loc), "datetype": dtype, "loc_thiet_ke": ltk}
            for t, loc, dtype, ltk in TANG]


# ───────────────────────────── đối chiếu ─────────────────────────────
def khoang_trong_xet(kts: list) -> list[tuple]:
    """[(khoảng trống, mục)] — mục thuộc loại ⛔/⚖ của từng khoảng trống (mỗi mục giữ slug chủ đề của nó)."""
    KT = _kt()
    ra = []
    for g in kts:
        for m in g.muc:
            if set(KT.phan_loai(m)) & set(LOAI_XET):
                ra.append((g, m))
    return ra


def de_xuat_dang_cho(de_xuat_cu: dict | None) -> set:
    """Chủ đề gốc đã có đề xuất ĐANG CHỜ ở khoá phiếu tháng EndNote (không đề xuất trùng)."""
    khoi = (de_xuat_cu or {}).get(KHOA_THU_MUC) if isinstance(de_xuat_cu, dict) else None
    ds = khoi.get("chu_de") if isinstance(khoi, dict) else None
    return {m.get("chu_de_goc") for m in (ds or []) if isinstance(m, dict) and m.get("chu_de_goc")
            and m.get("trang_thai") != TT_DA_AP_DUNG}


def doi_chieu_chu_de(slug: str, tep: str | None, du: dict) -> dict:
    """Trạng thái canh của MỘT chủ đề theo quy luật ở docstring mô-đun."""
    kq = {"slug": slug, "tep": tep, "lat": None, "goc": None, "trang": "khong_doi_chieu", "muc_wl": None, "ly_do": "",
          "gan_dung": []}
    if not tep:
        kq["ly_do"] = "không thấy tệp dashboard của chủ đề"
        return kq
    r = _dk().tach_ten(tep)
    if not r:
        kq["ly_do"] = "tên tệp ngoài quy ước WebDashboard_EBM_<nhóm>_…_<ngày>.html"
        return kq
    kq["lat"], kq["goc"] = r[0], r[1]
    if du.get("loi"):
        kq["ly_do"] = "không nạp được watchlist/ánh xạ: " + "; ".join(du["loi"])
        return kq
    k = _rs().resolve(r[0], du)
    if k.get("loi_nap"):
        kq["ly_do"] = "không nạp được dữ liệu phân giải: " + k["loi_nap"]
        return kq
    kq["gan_dung"] = list(k.get("gan_dung") or [])[:5]
    if k.get("loai") == "watchlist" and k.get("a2_arg") in (du.get("watchlist") or []):
        kq.update(trang="da_canh", muc_wl=k["a2_arg"])
    elif k.get("loai") == "khong_can":
        kq.update(trang="khong_can", ly_do=str(k.get("ly_do") or "bản tin gộp — người khai cố ý không canh"))
    else:
        kq.update(trang="chua_canh", muc_wl=k.get("a2_arg"),
                  ly_do=("mục watchlist «%s» không bật" % k["a2_arg"]) if k.get("a2_arg") else
                  (k.get("ly_do") or "chủ đề chưa khai ánh xạ giám sát"))
    return kq


def soan_muc(goc: str, cap: list[tuple], chi_tiet: dict, tep_theo_slug: dict, ung_vien: dict | None,
             ten_da_co: set, gan_dung: list) -> dict:
    """Một mục đề xuất (khuôn `_de_xuat_thu_muc_endnote`) cho MỘT chủ đề gốc chưa canh. `cap`: [(khoảng trống, mục)] đã
    xếp theo hạng ưu tiên; `chi_tiet`: {slug: {"cau_hoi": str, "source": {idx: str}}}."""
    KT = _kt()
    ket = ((ung_vien or {}).get("ket") or {}) if isinstance(ung_vien, dict) else {}
    khoi: list[str] = []
    ds_kt: list[dict] = []
    tu_dau: list[str] = []
    for g, m in cap:
        kn = KT.khoa_chuoi(m.khoa)
        rec = ket.get(kn) if kn else None
        td, tu_nguon = "", ""
        if isinstance(rec, dict) and str(rec.get("tieu_de_goc") or "").strip():
            td, tu_nguon = str(rec["tieu_de_goc"]), "tiêu đề PubMed — state/khoang-trong-ung-vien.json"
        else:
            src = ((chi_tiet.get(m.slug) or {}).get("source") or {}).get(m.idx)
            t2 = tieu_de_tu_source(src) if src else None
            if t2:
                td, tu_nguon = t2, "đoạn tiêu đề trong trường source của dashboard"
        k, tu = khoi_khai_niem(td) if td else ("", [])
        if k and k not in khoi and len(khoi) < TOI_DA_KHOI:
            khoi.append(k)
            if not tu_dau:
                tu_dau = tu
        ds_kt.append({"khoa_gom": g.khoa_gom, "hang": g.hang, "chu_de": m.slug, "muc": m.idx,
                      "loai": [x for x in KT.phan_loai(m) if x in LOAI_XET],
                      "bieu_tuong": "".join(BIEU_TUONG[x] for x in KT.phan_loai(m) if x in LOAI_XET),
                      "tieu_de_muc": str(m.tieu_de)[:160], "nguon": kn or None,
                      "tu_chu_de": tu if k else [], "nguon_tu_chu_de": tu_nguon if k else "⚪ không có tiêu đề tiếng Anh"})
    slugs = sorted({m.slug for _g, m in cap})
    cau_hoi = next((str((chi_tiet.get(s) or {}).get("cau_hoi") or "").strip() for s in slugs
                    if (chi_tiet.get(s) or {}).get("cau_hoi")), "") or goc
    ten = re.sub(r"\s+", " ", cau_hoi)[:DO_DAI_TEN].rstrip(" ,;:—–-")
    if ten in ten_da_co:
        ten = (ten[:DO_DAI_TEN - 18].rstrip() + " (khoảng trống)")
    lat = sorted({r[0] for r in (_dk().tach_ten(tep_theo_slug.get(s) or "") for s in slugs) if r})
    muc = {"dashboard": tep_theo_slug.get(slugs[0]), "lat_cat": lat,
           "chu_de_goc": goc, "topic_de_xuat": ten, "nhan": NHAN_CHO,
           "query": " ".join(tu_dau) if khoi else None, "queries": tang_truy_van(khoi) if khoi else None,
           "trang_thai": TT_DA_SOAN if khoi else TT_CHUA_SOAN, "san_luong_90_ngay": None,
           "goi_y_watchlist_gan_ten": list(gan_dung)[:5],
           "can_bac_si": ("đo sản lượng (cần mạng): --ban-nhap-do <tệp> rồi kiem_san_luong_giam_sat.py --watchlist <tệp>, ghi "
                          "san_luong_90_ngay → bác sĩ duyệt ⇒ ap_dung_de_xuat_watchlist.py --thu-muc-endnote --khoa "
                          "%s [--ap-dung]" % KHOA) if khoi else
                         "không có tiêu đề tiếng Anh của nguồn để dựng từ chủ đề — phiên người soạn truy vấn theo tầng",
           "khoang_trong": ds_kt, "soan_boi": SOAN_BOI}
    if gan_dung:
        muc["can_bac_si"] += (" · gợi ý gần tên chỉ để bác sĩ xem — máy KHÔNG ghép (BH28); nếu một mục watchlist đã phủ chủ "
                              "đề thì chỉ khai ánh xạ ở giam-sat-chu-de.json → muc")
    return muc


def lap_de_xuat(kts: list, tep_theo_slug: dict, du: dict, de_xuat_cu: dict | None, ung_vien: dict | None,
                doc_chi_tiet) -> dict:
    """Hàm chính THUẦN. `doc_chi_tiet(slug) -> {"cau_hoi", "source": {idx: str}}` chỉ được gọi cho chủ đề CHƯA CANH.
    Trả số đo + đề xuất; `so_chua_canh`/`de_xuat` là None khi không đối chiếu được (⚪ — không bao giờ «0»)."""
    xet = khoang_trong_xet(kts)
    theo_slug: dict = {}
    for g, m in xet:
        theo_slug.setdefault(m.slug, []).append((g, m))
    kq = {"so_khoang_trong": len({g.khoa_gom for g, _m in xet}), "so_chu_de_co_kt": len(theo_slug),
          "da_canh": [], "khong_can": [], "chua_canh": [], "khong_doi_chieu": [], "da_co_de_xuat": [], "muc_tat": [],
          "so_chua_canh": None, "de_xuat": None, "loi": ""}
    if du.get("loi"):
        kq["loi"] = "không nạp được watchlist/ánh xạ giám sát: " + "; ".join(du["loi"])
        kq["khong_doi_chieu"] = sorted(theo_slug)
        return kq
    theo_goc: dict = {}
    gan_dung: dict = {}
    for slug in sorted(theo_slug):
        dc = doi_chieu_chu_de(slug, tep_theo_slug.get(slug), du)
        nhom = {"da_canh": "da_canh", "khong_can": "khong_can", "chua_canh": "chua_canh"}.get(dc["trang"], "khong_doi_chieu")
        kq[nhom].append({"slug": slug, "goc": dc["goc"], "muc_wl": dc["muc_wl"], "ly_do": dc["ly_do"],
                         "so_khoang_trong": len({g.khoa_gom for g, _m in theo_slug[slug]})})
        if nhom == "chua_canh" and dc["muc_wl"]:
            if dc["goc"] not in kq["muc_tat"]:
                kq["muc_tat"].append(dc["goc"])
        elif nhom == "chua_canh":
            theo_goc.setdefault(dc["goc"], []).extend(theo_slug[slug])
            gan_dung.setdefault(dc["goc"], dc["gan_dung"])
    cho = de_xuat_dang_cho(de_xuat_cu)
    ten_da_co = set()
    wl_tat_ca = du.get("watchlist_tat_ca")
    for t in (wl_tat_ca if wl_tat_ca is not None else du.get("watchlist") or []):
        ten_da_co.add(t)
    de_xuat = []
    for goc in sorted(theo_goc):
        if goc in cho:
            kq["da_co_de_xuat"].append(goc)
            continue
        cap = sorted(theo_goc[goc], key=lambda x: (x[0].hang, x[1].slug, x[1].idx))
        slugs = sorted({m.slug for _g, m in cap})
        chi_tiet = {s: (doc_chi_tiet(s) or {}) for s in slugs}
        muc = soan_muc(goc, cap, chi_tiet, tep_theo_slug, ung_vien, ten_da_co, gan_dung.get(goc) or [])
        ten_da_co.add(muc["topic_de_xuat"])
        de_xuat.append(muc)
    kq["so_chua_canh"] = len(theo_goc) + len(kq["muc_tat"])
    kq["de_xuat"] = de_xuat
    return kq


# ───────────────────────────── ghi tệp đề xuất ─────────────────────────────
def _giu_nguyen(m: object) -> bool:
    """Mục của khoá riêng mà phiên người/bác sĩ đã chạm: đã đo sản lượng, đã áp dụng, hoặc có khoá `bac_si`."""
    return isinstance(m, dict) and (m.get("trang_thai") == TT_DA_AP_DUNG or isinstance(m.get("san_luong_90_ngay"), dict)
                                    or "bac_si" in m)


def khoi_moi(de_xuat: list[dict], cu_khoi: object) -> dict:
    """Khối ghi dưới KHOA: mục đã chạm giữ NGUYÊN (theo `chu_de_goc`), còn lại là bản soạn mới; không có giờ chạy (luỹ đẳng)."""
    cu_ds = [m for m in ((cu_khoi or {}).get("chu_de") or [] if isinstance(cu_khoi, dict) else []) if isinstance(m, dict)]
    giu = {m.get("chu_de_goc"): m for m in cu_ds if _giu_nguyen(m)}
    ra, da = [], set()
    for m in de_xuat:
        g = m.get("chu_de_goc")
        ra.append(copy.deepcopy(giu[g]) if g in giu else m)
        da.add(g)
    ra.extend(copy.deepcopy(m) for m in cu_ds if _giu_nguyen(m) and m.get("chu_de_goc") not in da)
    return {"_about": ("ĐỀ XUẤT WATCHLIST CHO KHOẢNG TRỐNG ⛔/⚖ (máy soạn, CHƯA ÁP DỤNG — %s): chủ đề có khoảng trống mà không "
                       "mục watchlist nào canh. Đo sản lượng rồi bác sĩ duyệt ⇒ ap_dung_de_xuat_watchlist.py --thu-muc-endnote "
                       "--khoa %s. Cần bác sĩ kiểm chứng." % (NHAN_CHO, KHOA)),
            "nhan": NHAN_CHO, "sinh_tu": "tools/de_xuat_watchlist_khoang_trong.py", "chu_de": ra}


def ghi_de_xuat(tep: Path, de_xuat: list[dict], luc: dt.datetime) -> tuple[int, str]:
    """Ghi khối KHOA vào `watchlist.de-xuat.json`: giữ nguyên MỌI khoá khác, sao lưu trước, ghi nguyên tử, tự kiểm. Tệp hỏng
    ⇒ không ghi (mã 2). Không đổi ⇒ không ghi (mã 0, «= không đổi»)."""
    cu: dict = {}
    co_tep = tep.exists()
    if co_tep:
        try:
            cu = json.loads(tep.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            return 2, "⚪ không ghi: %s hỏng (%s) — sửa tay trước" % (tep.name, type(e).__name__)
        if not isinstance(cu, dict):
            return 2, "⚪ không ghi: %s không phải đối tượng JSON" % tep.name
    khoi = khoi_moi(de_xuat, cu.get(KHOA))
    if cu.get(KHOA) == khoi or (KHOA not in cu and not khoi["chu_de"]):
        return 0, "= %s: đề xuất không đổi (0 tệp ghi)" % tep.name
    moi = dict(cu)
    moi[KHOA] = khoi
    if any(moi.get(k) != v for k, v in cu.items() if k != KHOA) or set(moi) - set(cu) - {KHOA}:
        return 2, "✗ tự kiểm hỏng: khoá khác bị đổi — không ghi"
    if co_tep:
        bak = tep.with_name("%s.bak-%s-truoc-khoang-trong" % (tep.name, luc.strftime("%Y%m%d-%H%M%S")))
        shutil.copyfile(tep, bak)
        if bak.read_bytes() != tep.read_bytes():
            return 2, "✗ bản sao lưu không khớp byte — không ghi"
    tam = tep.with_name(tep.name + ".tmp%d" % os.getpid())
    tam.write_text(json.dumps(moi, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    doc_lai = json.loads(tam.read_text(encoding="utf-8"))
    if any(doc_lai.get(k) != v for k, v in cu.items() if k != KHOA):
        tam.unlink()
        return 2, "✗ tự kiểm sau ghi tạm hỏng — không thay tệp"
    os.replace(tam, tep)
    return 0, "✓ %s: khoá %s — %d mục (%s)" % (tep.name, KHOA, len(khoi["chu_de"]), NHAN_CHO)


def ban_nhap_do(de_xuat_tep: Path, ra: Path) -> tuple[int, str]:
    """Bản nháp watchlist (chỉ mục DA_SOAN chưa áp dụng của khoá KHOA) để `kiem_san_luong_giam_sat.py --watchlist` đo."""
    try:
        khoi = json.loads(de_xuat_tep.read_text(encoding="utf-8")).get(KHOA) or {}
    except (OSError, ValueError, AttributeError) as e:
        return 2, "⚪ không đọc được %s: %s" % (de_xuat_tep.name, type(e).__name__)
    topics = [{"topic": m["topic_de_xuat"], "query": m.get("query") or "", "active": True, "queries": m["queries"]}
              for m in khoi.get("chu_de") or [] if isinstance(m, dict) and m.get("trang_thai") == TT_DA_SOAN and m.get("queries")]
    if not topics:
        return 0, "Không có mục DA_SOAN nào cần đo."
    ra.parent.mkdir(parents=True, exist_ok=True)
    ra.write_text(json.dumps({"_about": "BẢN NHÁP đo sản lượng — KHÔNG phải watchlist thật", "topics": topics},
                             ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0, "✓ %s: %d chủ đề — đo: python3 tools/kiem_san_luong_giam_sat.py --watchlist %s" % (ra.name, len(topics), ra.as_posix())


# ───────────────────────────── dữ liệu thật ─────────────────────────────
def thu_thap(goc: Path) -> tuple[list, dict, dict | None, str | None]:
    """(khoảng trống hiện hành, {slug: tên tệp}, tệp ứng viên | None, lỗi | None) — CHỈ ĐỌC cây dữ liệu."""
    T = _tim()
    uv = T.doc_tep(goc)
    kts, loi = T.khoang_trong_hien_hanh(goc, uv)
    if loi:
        return [], {}, uv, loi
    X = sys.modules.get("xuat_obsidian") or T._x()
    tep = {X.slug_chu_de(p.name): p.name for p in sorted((goc / "EBM-Dashboards").glob("WebDashboard_*.html"))}
    return kts, tep, uv, None


def doc_chi_tiet_that(goc: Path, tep_theo_slug: dict):
    """Hàm đọc câu hỏi + trường `source` của từng mục cho một slug (dùng bộ bóc DATA của vault — một nguồn)."""
    X = sys.modules.get("xuat_obsidian") or _tim()._x()

    def doc(slug: str) -> dict:
        ten = tep_theo_slug.get(slug)
        if not ten:
            return {}
        data, _loi = X.doc_dashboard(goc / "EBM-Dashboards" / ten)
        if not isinstance(data, dict):
            return {}
        return {"cau_hoi": str((data.get("meta") or {}).get("question") or ""),
                "source": {i: str(it.get("source") or "") for i, it in enumerate(data.get("items") or [], 1)
                           if isinstance(it, dict)}}
    return doc


def nap_du_lieu_doi_chieu(goc: Path) -> dict:
    """Dữ liệu của resolver + tên MỌI mục watchlist (kể cả tắt) để tránh trùng tên đề xuất."""
    du = _rs().nap_du_lieu(goc / "EBM-Dashboards")
    try:
        wl = json.loads((goc / "EBM-Dashboards" / "watchlist.json").read_text(encoding="utf-8"))
        du["watchlist_tat_ca"] = [t.get("topic") for t in wl.get("topics", []) if isinstance(t, dict) and t.get("topic")]
    except (OSError, ValueError, AttributeError):
        pass
    return du


def in_bao_cao(kq: dict, che_do: str) -> None:
    print("ĐỀ XUẤT WATCHLIST CHO KHOẢNG TRỐNG ⛔/⚖ (G4) — %s" % che_do)
    print("  Khoảng trống ⛔/⚖: %d · chủ đề có ⛔/⚖: %d" % (kq["so_khoang_trong"], kq["so_chu_de_co_kt"]))
    if kq["loi"]:
        print("  ⚪ KHÔNG ĐỐI CHIẾU ĐƯỢC: %s — không phải «0 chủ đề chưa canh»." % kq["loi"])
        return
    print("  Đối chiếu watchlist: đã canh %d · cố ý không canh (bản tin gộp) %d · CHƯA CANH %d · ⚪ không đối chiếu được %d" % (
        len(kq["da_canh"]), len(kq["khong_can"]), len(kq["chua_canh"]), len(kq["khong_doi_chieu"])))
    for x in kq["khong_doi_chieu"]:
        print("    ⚪ %s — %s" % (x["slug"], x["ly_do"]))
    for x in kq["chua_canh"]:
        print("    · chưa canh: %s (gốc %s, %d khoảng trống) — %s" % (x["slug"], x["goc"], x["so_khoang_trong"], x["ly_do"]))
    dx = kq["de_xuat"] or []
    print("  Chủ đề gốc chưa canh: %d — ánh xạ trỏ mục đang tắt %d · đã có đề xuất chờ duyệt (phiếu tháng EndNote) %d · đề xuất "
          "mới %d (soạn truy vấn %d · chưa soạn được %d)" % (kq["so_chua_canh"], len(kq["muc_tat"]), len(kq["da_co_de_xuat"]), len(dx),
                                 sum(1 for m in dx if m["trang_thai"] == TT_DA_SOAN),
                                 sum(1 for m in dx if m["trang_thai"] != TT_DA_SOAN)))
    for g in kq["muc_tat"]:
        print("    ⏸ %s: ánh xạ trỏ mục watchlist đang tắt — bật lại là quyết định của bác sĩ (không soạn chủ đề mới)" % g)
    for g in kq["da_co_de_xuat"]:
        print("    = %s: đã có đề xuất đang chờ ở khoá %s" % (g, KHOA_THU_MUC))
    for m in dx:
        print("    + %s → «%s» · %d khoảng trống · %s · %s" % (
            m["chu_de_goc"], m["topic_de_xuat"], len(m["khoang_trong"]),
            ("4 tầng (%s)" % ", ".join(t["tang"] for t in m["queries"])) if m["queries"] else "⚪ chưa soạn được truy vấn",
            NHAN_CHO))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đề xuất watchlist cho khoảng trống ⛔/⚖ chưa được canh (mặc định chạy khô)")
    ap.add_argument("--goc", default=None, help="thư mục chứa EBM-Dashboards/ và state/ (mặc định như xuat_obsidian)")
    ap.add_argument("--de-xuat", default=None, help="tệp đề xuất (mặc định <goc>/EBM-Dashboards/watchlist.de-xuat.json)")
    ap.add_argument("--ghi", action="store_true", help="ghi khoá %s (mặc định chạy khô)" % KHOA)
    ap.add_argument("--ban-nhap-do", default=None, metavar="TỆP", help="ghi bản nháp watchlist các mục DA_SOAN để đo sản lượng")
    a = ap.parse_args(argv)
    if co_tat():
        print("⚪ G4 đề xuất watchlist khoảng trống ĐÃ TẮT bằng %s — không đọc, không ghi." % CO)
        return 0
    T = _tim()
    goc = Path(a.goc).expanduser().resolve() if a.goc else T._x().goc_du_lieu(None)
    tep_dx = Path(a.de_xuat) if a.de_xuat else goc / "EBM-Dashboards" / "watchlist.de-xuat.json"
    if a.ban_nhap_do:
        ma, tb = ban_nhap_do(tep_dx, Path(a.ban_nhap_do))
        print(tb)
        return ma
    kts, tep_theo_slug, uv, loi = thu_thap(goc)
    if loi:
        print("⚪ Không có dữ liệu kho: %s" % loi)
        return 3
    try:
        de_xuat_cu = json.loads(tep_dx.read_text(encoding="utf-8")) if tep_dx.exists() else None
    except (OSError, ValueError):
        de_xuat_cu = None
    kq = lap_de_xuat(kts, tep_theo_slug, nap_du_lieu_doi_chieu(goc), de_xuat_cu, uv, doc_chi_tiet_that(goc, tep_theo_slug))
    in_bao_cao(kq, "GHI" if a.ghi else "CHẠY KHÔ")
    if kq["loi"]:
        return 2
    if not a.ghi:
        print("\n(Chạy khô — chưa ghi; thêm --ghi để ghi khoá %s của %s. watchlist.json không bao giờ bị ghi.)" % (KHOA, tep_dx.name))
        print("Cần bác sĩ kiểm chứng.")
        return 0
    ma, tb = ghi_de_xuat(tep_dx, kq["de_xuat"], dt.datetime.now())
    print("\n" + tb)
    print("Cần bác sĩ kiểm chứng.")
    return ma


if __name__ == "__main__":
    sys.exit(main())
