#!/usr/bin/env python3
"""Sổ VÒNG KHOẢNG TRỐNG chứng cứ — nhóm G1 · G6 · G7 (12/12/2026). Hàm thuần, tất định, không mạng.

Vì sao có — bác sĩ (12/12/2026, nguyên văn): «Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên khoa đã được đồng bộ
giữa hệ thống với Endnote và Obsidian;Nhưng với những chứng cứ được cập nhật hãy xây dựng tính tự động,với các khoảng trống cũng
phải tự động hoàn thiện giúp tôi.Hãy cho đề xuất thực hiện vấn đề trên một cách tốt nhất» · «Ghép G vào».
Lớp khoảng trống (`obsidian_khoang_trong`) và bộ tìm ứng viên (`tim_chung_cu_khoang_trong`) đã có, nhưng không nơi nào theo dõi
MỘT khoảng trống đi tới đâu: đã có ứng viên chưa, bác sĩ đã duyệt chưa, bản nối tiếp đã lấp chưa, đã đồng bộ EndNote/Obsidian chưa.

SỔ `state/vong-khoang-trong.json` — mỗi khoảng trống MỘT khoá ổn định «<chuỗi chủ đề>|<ITEM>|<định danh nguồn>»: chuỗi chủ đề =
`lat_cat` (tên dashboard bỏ ngày — giữ qua các bản nối tiếp), ITEM = `id` của mục (thiếu ⇒ «#<thứ tự>»), nguồn = PMID/DOI; nguồn
không PMID/DOI dùng khoá ổn định của nhóm F (`obsidian_nghien_cuu.khoa_on_dinh_kdd`, nếu có) trên nguyên văn `source`+`references`.

TRẠNG THÁI — TÍNH LẠI TỪ DỮ LIỆU mỗi lượt, không ai tự khai (thứ tự): `phat_hien` → `co_ung_vien` (≥1 ứng viên có PMID và nhãn rút
bài «✓» của bộ tìm) → `da_duyet` (một ứng viên nằm trên thẻ tuần mà quyết định sau cùng của bác sĩ là «ap_dung») → `da_lap` (G6:
khoảng trống KHÔNG còn trong bản HIỆN HÀNH của chuỗi, và bản hiện hành là bản NỐI TIẾP đã qua cổng — khác bản lúc phát hiện) →
`da_dong_bo` (G6: mọi nguồn «Áp dụng» của bản nối tiếp đã `dong_bo` trong ảnh chụp đối chiếu ba nơi).
Bất đối xứng: chuỗi chủ đề không còn trong kho đã qua cổng lượt này ⇒ `khong_do_duoc` (⚪), KHÔNG BAO GIỜ «đã lấp»; tệp ứng viên/sổ
duyệt/ảnh chụp không đọc được ⇒ ghi ⚪ ở trường tương ứng, không suy ra «không có»; cùng bản mà hết phân loại khoảng trống (luật/
quyết định đổi) ⇒ giữ trạng thái cũ kèm ghi chú, KHÔNG tính là lấp.

G7 — khoảng trống đã tìm ≥ 2 lượt (2 ngày tìm khác nhau, PubMed hỏi được) mà KHÔNG có ứng viên ✓ ⇒ khung PICO [DỰ THẢO] vào hàng chờ
`state/hang-cho-governor-khoang-trong.json`: đặc trưng PICOS từ PICO NGUYÊN VĂN của dashboard + lý do theo bốn nhóm Robinson 2011
(PMID 21937195) suy TẤT ĐỊNH từ loại khoảng trống, kiểm bằng bộ kiểm Robinson tất định của `g0_tong_hop` (nguồn nhãn của
`engine_khoang_trong.py`, repo y khoa) khi có repo y khoa — không có ⇒ ⚪ «chưa kiểm khuôn». Dự thảo KHÔNG thay bác sĩ qua G0, không
mở đề tài, không ghi gì vào repo y khoa.

Cờ `EBM_VONG_KHOANG_TRONG` — TẮT mặc định (bat/1 · tat/0); vắng ⇒ khoá `"vong_khoang_trong": true` trong `~/.ebm-obsidian-vault.json`
(lượt nền launchd không thấy biến môi trường của shell). Bật ⇒ `xuat_obsidian.py --ap-dung` (tay hoặc nhịp nền B, chỉ trên máy chủ
ghi vault — nhóm A) dựng sổ + trang «01 Chỉ mục/Vòng khoảng trống» (đi qua bộ quét PII của nhóm C như mọi ghi chú) + hàng chờ G7.
KHÔNG sinh nội dung lâm sàng, KHÔNG đổi `decision`/`gradeLevel`, KHÔNG ghi watchlist/EndNote, KHÔNG gọi API.

CLI (chỉ đọc): `python3 tools/vong_khoang_trong.py [--json]` — tóm tắt sổ hiện có theo trạng thái/chuyên khoa.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BIEN_CO = "EBM_VONG_KHOANG_TRONG"
KHOA_KHAI = "vong_khoang_trong"
SCHEMA = "ebm.vong_khoang_trong/1"
SCHEMA_HANG_CHO = "ebm.hang_cho_governor_khoang_trong/1"
TEN_TEP = "vong-khoang-trong.json"
TEN_TEP_HANG_CHO = "hang-cho-governor-khoang-trong.json"
TEN_TEP_NOI_TIEP = "hang-cho-ban-noi-tiep.json"        # = hang_cho_ban_noi_tiep.TEN_TEP (test canh khớp)
TEN_TEP_UNG_VIEN = "khoang-trong-ung-vien.json"
LENH_LAN_CHROME_KT = "python3 tools/lan_chrome.py hang-cho --khoang-trong"
LENH_LAP_NOI_TIEP = "python3 tools/hang_cho_ban_noi_tiep.py --ghi"
TRANG_THAI = ("phat_hien", "co_ung_vien", "da_duyet", "da_lap", "da_dong_bo")
KHONG_DO = "khong_do_duoc"
NHAN = {"phat_hien": "🔎 phát hiện", "co_ung_vien": "📚 có ứng viên", "da_duyet": "✅ bác sĩ đã duyệt ứng viên",
        "da_lap": "🧩 đã lấp (bản nối tiếp qua cổng)", "da_dong_bo": "🔗 đã lấp + đồng bộ ba nơi", KHONG_DO: "⚪ không đo được"}
NHAN_LOAI = {"rut": "🔴", "chua_du": "⛔", "ap_dung_yeu": "🟡", "bat_dinh": "⚖"}
SO_LUOT_TOI_THIEU_G7 = 2
TRAN_DONG_MOI_CHUYEN_KHOA = 40
_CO_BAT = {"1", "bat", "true", "yes", "on", "co"}
_CO_TAT = {"0", "tat", "false", "no", "off", "khong"}
# loại khoảng trống (obsidian_khoang_trong) ⇒ lý do Robinson 2011 (nhãn của g0_tong_hop.LY_DO_KHOANG_TRONG) — luật cố định
LY_DO_THEO_LOAI = {
    "rut": ("sai_lech", "nguồn đỡ khuyến cáo đã bị rút hoặc có quan ngại liêm chính — thông tin hiện có không tin được"),
    "chua_du": ("thieu_hoac_khong_chinh_xac", "dashboard ghi «chưa đủ thay đổi» với mức chứng cứ thấp/không phân hạng"),
    "ap_dung_yeu": ("thieu_hoac_khong_chinh_xac", "khuyến cáo «áp dụng» dựa trên chứng cứ thấp/rất thấp"),
    "bat_dinh": ("thieu_hoac_khong_chinh_xac", "«cân nhắc» với chứng cứ thấp hoặc 95% CI cắt qua mốc không khác biệt"),
}
PICO_SANG_PICOS = {"P": "quan_the", "I": "can_thiep_phoi_nhiem", "C": "so_sanh", "O": "ket_cuc"}


# ───────────────────────────── cờ ─────────────────────────────
def bat(env: dict | None = None, home: Path | None = None) -> tuple[bool, str]:
    """(bật?, lời báo cờ hỏng). Biến môi trường thắng; vắng ⇒ khoá `vong_khoang_trong` (đúng kiểu true) trong lời khai vault."""
    e = os.environ if env is None else env
    v = str(e.get(BIEN_CO) or "").strip().lower()
    if v in _CO_BAT:
        return True, ""
    if v in _CO_TAT:
        return False, ""
    if v:
        return False, "cờ %s=%r không hợp lệ (bat/tat) — coi như TẮT" % (BIEN_CO, v)
    try:
        khai = json.loads(((Path(home) if home else Path.home()) / ".ebm-obsidian-vault.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, ""
    return (isinstance(khai, dict) and khai.get(KHOA_KHAI) is True), ""


# ───────────────────────────── đọc nguồn (chỉ đọc; hỏng ⇒ None) ─────────────────────────────
def doc_json(p: Path):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def doc_so(p: Path) -> dict | None:
    d = doc_json(p)
    return d if isinstance(d, dict) and d.get("schema") == SCHEMA and isinstance(d.get("muc"), dict) else None


def the_sang_pmid(van_goi: str) -> dict[str, str]:
    """{mã thẻ «W49-01»: PMID đầu tiên trong khối của thẻ} — đọc gói `queue/tuan-*.md`."""
    ra: dict[str, str] = {}
    khoi = re.split(r"(?=\[W\d{1,2}-\d{2}\])", van_goi or "")
    for k in khoi:
        m = re.match(r"\[(W\d{1,2}-\d{2})\]", k)
        p = re.search(r"\bPMID[:\s]*(\d{1,9})\b", k)
        if m and p and m.group(1) not in ra:
            ra[m.group(1)] = p.group(1)
    return ra


def pmid_da_duyet(so_duyet: Path, queue: Path) -> set[str] | None:
    """PMID của các thẻ tuần mà quyết định SAU CÙNG của bác sĩ là «ap_dung» (`state/duyet-the-tuan.jsonl` + `queue/tuan-*.md`).
    Sổ duyệt vắng ⇒ tập rỗng (chưa duyệt gì); sổ có mà không đọc được ⇒ None (⚪)."""
    if not Path(so_duyet).exists():
        return set()
    try:
        dong = Path(so_duyet).read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    cuoi: dict[str, str] = {}
    for d in dong:
        try:
            x = json.loads(d)
            cuoi[str(x["the"])] = str(x.get("quyet_dinh") or "")
        except (ValueError, KeyError, TypeError):
            continue
    the_pmid: dict[str, str] = {}
    for g in sorted(Path(queue).glob("tuan-*.md")) if Path(queue).is_dir() else []:
        try:
            for k, v in the_sang_pmid(g.read_text(encoding="utf-8", errors="replace")).items():
                the_pmid.setdefault(k, v)
        except OSError:
            continue
    return {the_pmid[t] for t, q in cuoi.items() if q == "ap_dung" and t in the_pmid}


# ───────────────────────────── khoá ─────────────────────────────
def _nfc(s) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def khoa_nguon_item(khoa_nguon: str, item: dict, khoa_kdd=None) -> str:
    """«PMID:1» / «DOI:x» (khoá của lớp khoảng trống) — mục không PMID/DOI ⇒ khoá F trên `source`+`references` (nếu có hàm)."""
    if khoa_nguon:
        return khoa_nguon
    if khoa_kdd is None or not isinstance(item, dict):
        return ""
    refs = item.get("references") or []
    van = " ".join([_nfc(item.get("source"))] + [_nfc(r) for r in (refs if isinstance(refs, list) else [refs])]).strip()
    k = khoa_kdd(van) if van else None
    return ("%s:%s" % k) if k else ""


def khoa_vong(lat_cat: str, item_id: str, nguon: str) -> str:
    return "%s|%s|%s" % (lat_cat, item_id, nguon or "-")


def phan_muc(g, m, chu_de: dict, khoa_kdd=None) -> tuple[str, str, str] | None:
    """(khoá vòng, ITEM, nguồn) của MỘT mục `m` thuộc khoảng trống `g` — luật khoá DUY NHẤT, dùng chung cho sổ vòng (`dung_so`) và
    sổ khoảng trống hợp nhất (`so_khoang_trong.py`, 13/12/2026) để hai sổ không bao giờ tính khoá khác nhau. Chủ đề của mục không có
    trong lượt (`chu_de`) ⇒ None."""
    info = chu_de.get(m.slug)
    if not info:
        return None
    items = info.get("items") or []
    item = items[m.idx - 1] if 0 < m.idx <= len(items) and isinstance(items[m.idx - 1], dict) else {}
    item_id = _nfc(item.get("id")).strip() or "#%d" % m.idx
    nguon = khoa_nguon_item(g.khoa_nguon, item, khoa_kdd)
    return khoa_vong(info["lat_cat"], item_id, nguon), item_id, nguon


CHUA_CO_CAY = "⚪ Chưa có cây chuyên khoa EndNote"
CHUA_XEP = "Chưa xếp chuyên khoa EndNote"


def chuyen_khoa_cua(slug: str, ck_cua_slug: dict | None) -> list[str]:
    """Chuyên khoa = các CHUYÊN KHOA của cây EndNote có nhóm nối tới bản hiện hành (`obsidian_chuyen_khoa`, cùng luật trang «Bản đồ
    chuyên khoa EndNote»). Không có ảnh chụp cây ⇒ [⚪ …]; có cây mà chủ đề chưa nằm trong nhóm nào ⇒ [«Chưa xếp…»]. Đo 12/12/2026:
    `meta.eyebrow` KHÔNG dùng được (781/823 khoảng trống ghi «Cập nhật chứng cứ»)."""
    if ck_cua_slug is None:
        return [CHUA_CO_CAY]
    return sorted(ck_cua_slug.get(slug) or []) or [CHUA_XEP]


def _tim():
    """Bộ tìm ứng viên (`tim_chung_cu_khoang_trong`) — luật «đã trích» + sổ «đã xem» MỘT nguồn (13/12/2026)."""
    if "_tim_vkt" not in sys.modules:
        sp = importlib.util.spec_from_file_location("_tim_vkt", Path(__file__).with_name("tim_chung_cu_khoang_trong.py"))
        m = importlib.util.module_from_spec(sp)
        sys.modules["_tim_vkt"] = m
        sp.loader.exec_module(m)
    return sys.modules["_tim_vkt"]


def _hcb():
    """Hàng chờ bản nối tiếp (`hang_cho_ban_noi_tiep`) — luật «đủ điều kiện lập phiếu» MỘT nguồn (22/12/2026)."""
    if "_hcb_vkt" not in sys.modules:
        sp = importlib.util.spec_from_file_location("_hcb_vkt", Path(__file__).with_name("hang_cho_ban_noi_tiep.py"))
        m = importlib.util.module_from_spec(sp)
        sys.modules["_hcb_vkt"] = m
        sp.loader.exec_module(m)
    return sys.modules["_hcb_vkt"]


def _du_phieu(rec, ok_moi: list[dict]) -> list[str] | None:
    """PMID ứng viên mới ĐỦ điều kiện lập phiếu bản nối tiếp (tổng quan/phân tích gộp/guideline mới hơn nguồn, rút bài ✓).
    Bản ghi không có năm nguồn ⇒ None (⚪ không so được — KHÔNG phải «không đủ»)."""
    try:
        int((rec or {}).get("nam_goc"))
    except (TypeError, ValueError):
        return None
    du = {u["pmid"] for u in _hcb().ung_vien_du_dieu_kien(rec)[0]}
    return [x["pmid"] for x in ok_moi if x["pmid"] in du]


def doc_so_da_xem(goc: Path) -> dict | None:
    """Sổ ứng viên đã xem của `<goc>/state/` (vắng ⇒ sổ rỗng; hỏng ⇒ None ⚪) — đọc qua bộ tìm, một nguồn."""
    return _tim().doc_so_da_xem(Path(goc))


def _uv_ok(rec) -> list[dict]:
    if not (isinstance(rec, dict) and rec.get("do_duoc")):
        return []
    return [c for c in rec.get("ung_vien") or [] if isinstance(c, dict) and re.fullmatch(r"\d{1,9}", str(c.get("pmid") or ""))
            and str(c.get("rut") or "").startswith("✓")]


# ───────────────────────────── dựng sổ (G1 · G6) ─────────────────────────────
def dung_so(kts: list, chu_de: dict, ung_vien: dict | None, da_duyet: set | None, anh_dong_bo: dict | None,
            so_cu: dict | None, hom_nay: dt.date, khoa_kdd=None, ck_cua_slug: dict | None = None, da_xem: dict | None = None) -> dict:
    """Sổ mới. `kts`: [KhoangTrong] của lượt dựng (chỉ bản hiện hành đã qua cổng). `chu_de`: {slug: {lat_cat, hien_hanh, tep,
    items, eyebrow}} của MỌI chủ đề đã qua cổng lượt này. `ung_vien`: tệp ứng viên (None ⇒ ⚪). `da_duyet`: tập PMID đã duyệt (None ⇒
    ⚪). `anh_dong_bo`: ảnh chụp đối chiếu ba nơi (None ⇒ ⚪). `so_cu`: sổ lần trước (None ⇒ chưa có lịch sử). `ck_cua_slug`:
    {slug: [chuyên khoa EndNote]} (None ⇒ chưa có cây). `da_xem`: sổ ứng viên đã xem (`tim_chung_cu_khoang_trong.doc_so_da_xem`;
    None ⇒ ⚪ không lọc).
    13/12/2026: ứng viên ĐÃ TRÍCH trong dashboard hiện hành của mục (`pmid`/`source`/`references` của bất kỳ mục nào) hoặc ĐÃ XEM ở khoá
    vòng của mục KHÔNG tính là ứng viên mới — không nâng `co_ung_vien`, ngày tìm vẫn tính là «rỗng» cho G7; ghi kèm nhãn ở
    `ung_vien_khong_trinh` (luật `tim_chung_cu_khoang_trong.phan_ung_vien`)."""
    ngay = hom_nay.isoformat()
    cu = (so_cu or {}).get("muc") or {}
    hien_hanh_cua = {v["lat_cat"]: s for s, v in chu_de.items() if v.get("hien_hanh")}
    muc: dict[str, dict] = {}
    T = _tim()
    bo_trich: dict = {}
    for g in kts:
        rec = g.ung_vien if ung_vien is not None else None
        ok = _uv_ok(rec)
        for m in g.muc:
            p = phan_muc(g, m, chu_de, khoa_kdd)
            if p is None:
                continue
            info = chu_de[m.slug]
            k, item_id, nguon = p
            if k in muc:
                continue
            c = cu.get(k) or {}
            if m.slug not in bo_trich:
                bo_trich[m.slug] = T.chi_muc_trich(info.get("items"))
            ok_moi, ok_trich, ok_xem = T.phan_ung_vien(ok, bo_trich[m.slug], [k], da_xem)
            ngay_tim = sorted(set(c.get("ngay_tim") or []) | ({str(rec.get("do_luc"))[:10]} if isinstance(rec, dict) and rec.get("do_duoc")
                                                               and rec.get("do_luc") else set()))
            ngay_tim_rong = sorted(set(c.get("ngay_tim_rong") or []) | ({str(rec.get("do_luc"))[:10]} if isinstance(rec, dict)
                                                                         and rec.get("do_duoc") and rec.get("do_luc") and not ok_moi
                                                                         else set()))
            tt = "phat_hien"
            if ok_moi:
                tt = "co_ung_vien"
            if da_duyet and any(x["pmid"] in da_duyet for x in ok):
                tt = "da_duyet"
            muc[k] = {"chu_de": info["lat_cat"], "slug_phat_hien": c.get("slug_phat_hien") or m.slug, "slug_mo_cuoi": m.slug,
                      "slug_hien_hanh": m.slug, "item": item_id, "nguon": nguon, "tieu_de": _nfc(m.tieu_de)[:200],
                      "loai": list(g.loai), "chuyen_khoa": chuyen_khoa_cua(m.slug, ck_cua_slug)[0],
                      "chuyen_khoa_ds": chuyen_khoa_cua(m.slug, ck_cua_slug), "trang_thai": tt, "con_trong": True,
                      "ung_vien": [x["pmid"] for x in ok_moi] if ung_vien is not None else None,
                      "lan_dau": c.get("lan_dau") or ngay, "ngay_tim": ngay_tim, "ngay_tim_rong": ngay_tim_rong if not ok_moi else [],
                      "pico": [list(x) for x in (m.pico or ())], "thiet_ke": _nfc(m.thiet_ke)[:120],
                      "boi_canh_vn": bool(getattr(m, "vn_can_xac_nhan", False))}
            if ok_moi:
                muc[k]["ung_vien_du_phieu"] = _du_phieu(rec, ok_moi)
            if ok_trich or ok_xem:
                muc[k]["ung_vien_khong_trinh"] = {x["pmid"]: T.nhan_khong_trinh(x) for x in ok_xem + ok_trich}
    mo_theo_nguon: dict[tuple, list[str]] = {}
    for k, r in sorted(muc.items()):
        if r["nguon"]:
            mo_theo_nguon.setdefault((r["chu_de"], r["nguon"]), []).append(k)
    for k, c in sorted(cu.items()):
        if k in muc:
            continue
        r = {x: y for x, y in c.items() if x not in ("ghi_chu", "thay_boi", "dong_bo")}
        r["con_trong"] = False
        slug_nay = hien_hanh_cua.get(c.get("chu_de"))
        thay = _khoa_thay(c, mo_theo_nguon, muc, chu_de.get(slug_nay) if slug_nay else None)
        if slug_nay is None:
            # chuỗi chủ đề không có bản đã qua cổng ở lượt này (cổng đỏ, tệp đổi tên, OneDrive chưa tải) ⇒ ⚪, KHÔNG BAO GIỜ «đã lấp»
            r["trang_thai_truoc"] = c.get("trang_thai_truoc") or c.get("trang_thai")
            r["trang_thai"] = KHONG_DO
            r["ghi_chu"] = "chuỗi chủ đề không có bản đã qua cổng ở lượt này — không biết đã lấp hay chưa"
            muc[k] = r
            continue
        truoc = c.get("trang_thai_truoc") if c.get("trang_thai") == KHONG_DO else c.get("trang_thai")
        r.pop("trang_thai_truoc", None)
        r["trang_thai"] = truoc or "phat_hien"
        r["slug_hien_hanh"] = slug_nay
        if thay is not None:
            # cùng nguồn vẫn là khoảng trống mở trong chuỗi (mục đổi mã ở bản mới) ⇒ KHÔNG lấp; không đếm hai lần
            r["thay_boi"] = thay
            r["ghi_chu"] = "mục đổi mã ở bản mới — khoảng trống vẫn mở dưới khoá %s" % thay
        elif r["trang_thai"] in ("da_lap", "da_dong_bo") or slug_nay != (c.get("slug_mo_cuoi") or c.get("slug_phat_hien")):
            # G6: bản HIỆN HÀNH (đã qua cổng) là bản NỐI TIẾP khác bản cuối còn thấy khoảng trống ⇒ đã lấp; đồng bộ đo trên bản hiện hành
            r["slug_lap"] = c.get("slug_lap") or slug_nay
            r["ngay_lap"] = c.get("ngay_lap") or ngay
            r["tep_hien_hanh"] = chu_de[slug_nay].get("tep", "")
            r["trang_thai"], r["dong_bo"] = _dong_bo(r["tep_hien_hanh"], anh_dong_bo)
        else:
            r["ghi_chu"] = "cùng bản mà không còn phân loại là khoảng trống — KHÔNG tính là lấp (chỉ bản nối tiếp qua cổng mới lấp)"
        muc[k] = r
    return {"schema": SCHEMA, "do_ngay": ngay, "ung_vien_do_duoc": ung_vien is not None, "duyet_do_duoc": da_duyet is not None,
            "dong_bo_do_duoc": _anh_doc_duoc(anh_dong_bo), "da_xem_do_duoc": da_xem is not None, "muc": dict(sorted(muc.items()))}


def _ten_chuan(s) -> str:
    return " ".join(_nfc(s).casefold().split())[:200]


def _khoa_thay(c: dict, mo_theo_nguon: dict, muc: dict, info_nay: dict | None) -> str | None:
    """Khoá của khoảng trống CÒN MỞ đang thay bản ghi cũ `c` (mục đổi mã ở bản mới), hay None khi `c` không bị thay.

    Lỗi gốc 13/12/2026 (bản nối tiếp Polyp dạ dày 20261213): một guideline (ACG 2025, PMID 40072510) là nguồn của NHIỀU mục; bác sĩ
    duyệt nâng ITEM-05 và ITEM-14 nên hai khoảng trống đó hết, còn ITEM-13 cùng nguồn vẫn mở ⇒ luật cũ chỉ khớp (chuỗi, nguồn) nên
    ghi ITEM-05/ITEM-14 «đổi mã thành ITEM-13», không bao giờ thành «đã lấp». Luật mới: ứng viên cùng (chuỗi, nguồn) VÀ cùng tiêu đề
    ⇒ đổi mã; không ứng viên nào cùng tiêu đề mà mục cũ (cùng mã, cùng tiêu đề) VẪN CÒN trong bản hiện hành ⇒ chính mục đó đã hết là
    khoảng trống, KHÔNG phải đổi mã. Không phân định được (mục cũ không còn nguyên mã+tiêu đề) ⇒ giữ chiều thận trọng: coi là đổi mã."""
    if not c.get("nguon"):
        return None
    ung = mo_theo_nguon.get((c.get("chu_de"), c.get("nguon"))) or []
    if not ung:
        return None
    ten_cu = _ten_chuan(c.get("tieu_de"))
    cung_ten = [x for x in ung if _ten_chuan(muc[x].get("tieu_de")) == ten_cu]
    if cung_ten:
        return cung_ten[0]
    items = (info_nay or {}).get("items") or []
    con_muc_cu = any(isinstance(it, dict) and _nfc(it.get("id")).strip() == c.get("item")
                     and _ten_chuan(it.get("title") or "(không tiêu đề)") == ten_cu for it in items)
    return None if con_muc_cu else ung[0]


def _anh_doc_duoc(anh) -> bool:
    return bool(isinstance(anh, dict) and isinstance((anh.get("bang") or {}).get("hang"), list)
                and (anh.get("endnote") or {}).get("do_duoc") and (anh.get("obsidian") or {}).get("do_duoc"))


def _dong_bo(tep: str, anh) -> tuple[str, str]:
    """(trạng thái, ghi chú đồng bộ) cho khoảng trống ĐÃ LẤP: mọi nguồn «Áp dụng» của bản nối tiếp `dong_bo` ⇒ `da_dong_bo`."""
    if not _anh_doc_duoc(anh):
        return "da_lap", "⚪ ảnh chụp đối chiếu ba nơi không đọc được/không đo được EndNote hay Obsidian — chưa đo đồng bộ"
    hang = [h for h in anh["bang"]["hang"] if isinstance(h, dict) and tep in (h.get("chu_de") or [])]
    if not hang:
        return "da_lap", "⚪ ảnh chụp chưa có nguồn «Áp dụng» nào của bản nối tiếp — chưa đo đồng bộ"
    thieu = sorted({str(h.get("trang_thai")) for h in hang if h.get("trang_thai") != "dong_bo"})
    if thieu:
        return "da_lap", "chưa đồng bộ: %s — nạp EndNote ở phiên có người (bước ⑧ `xuat_goi_cap_nhat.py`)" % ", ".join(thieu)
    return "da_dong_bo", "%d nguồn «Áp dụng» đã đồng bộ EndNote + Obsidian" % len(hang)


def dem(so: dict | None) -> dict[str, int]:
    d = {t: 0 for t in TRANG_THAI + (KHONG_DO,)}
    for r in ((so or {}).get("muc") or {}).values():
        if r.get("thay_boi"):
            continue
        d[r.get("trang_thai", KHONG_DO)] = d.get(r.get("trang_thai", KHONG_DO), 0) + 1
    return d


def _muc_co_ung_vien(so: dict | None) -> list[dict]:
    return [r for r in ((so or {}).get("muc") or {}).values() if isinstance(r, dict) and not r.get("thay_boi")
            and r.get("con_trong") and r.get("trang_thai") == "co_ung_vien"]


def tach_co_ung_vien(so: dict | None) -> dict[str, int]:
    """Tách «có ứng viên» thành {du_phieu, chua_du, khong_do} (22/12/2026). Đo thật: 352 khoảng trống «có ứng viên» mà chỉ 53 đủ điều
    kiện lập phiếu; 299 chỉ có thử nghiệm ngẫu nhiên đơn lẻ — theo thiết kế không vào hàng chờ, nên in chung một số làm hàng chờ
    trông như hỏng. Mã trạng thái `co_ung_vien` giữ nguyên. Sổ cũ chưa có ô này hoặc không rõ năm nguồn ⇒ khong_do."""
    d = {"du_phieu": 0, "chua_du": 0, "khong_do": 0}
    for r in _muc_co_ung_vien(so):
        u = r.get("ung_vien_du_phieu")
        d["khong_do" if u is None else "du_phieu" if u else "chua_du"] += 1
    return d


def cau_tach(so: dict | None) -> str:
    """Một câu đọc được của `tach_co_ung_vien`; không có khoảng trống «có ứng viên» nào ⇒ rỗng."""
    d = tach_co_ung_vien(so)
    if not sum(d.values()):
        return ""
    phan = ["%d đủ điều kiện lập phiếu bản nối tiếp (tổng quan, phân tích gộp hoặc hướng dẫn mới hơn nguồn)" % d["du_phieu"],
            "%d chưa đủ (chỉ có thử nghiệm ngẫu nhiên đơn lẻ — theo dõi, không lập phiếu)" % d["chua_du"]]
    if d["khong_do"]:
        phan.append("⚪ %d chưa đo được (sổ bản cũ hoặc không rõ năm nguồn)" % d["khong_do"])
    return "Trong %d khoảng trống có ứng viên: %s." % (sum(d.values()), " · ".join(phan))


def phieu_can_co(so: dict | None) -> dict[str, set[str]] | None:
    """{chủ đề hiện hành: PMID đủ điều kiện} mà hàng chờ PHẢI có theo sổ. Sổ bản cũ (mục «có ứng viên» chưa có ô
    `ung_vien_du_phieu`) ⇒ None: không suy ra được."""
    ra: dict[str, set[str]] = {}
    for r in ((so or {}).get("muc") or {}).values():
        if not isinstance(r, dict) or r.get("thay_boi") or not r.get("con_trong") or not r.get("ung_vien"):
            continue
        if "ung_vien_du_phieu" not in r:
            return None
        if r["ung_vien_du_phieu"]:
            ra.setdefault(str(r.get("slug_hien_hanh")), set()).update(r["ung_vien_du_phieu"])
    return ra


def hang_cho_lac_hau(so: dict | None, hc) -> str:
    """Hàng chờ bản nối tiếp có còn khớp sổ vòng không — THUẦN, trả lý do hoặc "" (khớp / không so được).

    Lỗi gốc 22/12/2026: hàng chờ chỉ được ghi trong tác vụ tháng, còn sổ vòng tính lại mỗi lượt dựng vault. Loạt bản nối tiếp ra
    ngày 17–18/12 làm danh sách phiếu đổi từ 1 thành 25 mà tệp 16/12 vẫn ghi 1 phiếu (của một bản đã bị thay), không ai báo."""
    if not isinstance(so, dict) or not isinstance(hc, dict) or not isinstance(hc.get("phieu"), list):
        return ""
    co = {str(p.get("chu_de")): {str(u.get("pmid")) for g in p.get("khoang_trong") or [] for u in g.get("ung_vien") or []}
          for p in hc["phieu"] if isinstance(p, dict)}
    can = phieu_can_co(so)
    if can is None:
        # sổ bản cũ: chỉ biết chắc MỘT điều — phiếu của bản không còn hiện hành là phiếu cũ
        hien_hanh = {str(r.get("slug_hien_hanh")) for r in (so.get("muc") or {}).values() if isinstance(r, dict)}
        cu = sorted(s for s in co if s not in hien_hanh)
        return ("%d phiếu thuộc bản không còn hiện hành (%s)" % (len(cu), ", ".join(cu[:3]))) if cu else ""
    if co == can:
        return ""
    them, bot = sorted(set(can) - set(co)), sorted(set(co) - set(can))
    doi = sorted(s for s in set(co) & set(can) if co[s] != can[s])
    return "hàng chờ ghi %d phiếu, sổ vòng cho thấy %d (thiếu %d · thừa %d · đổi ứng viên %d)" % (
        len(co), len(can), len(them), len(bot), len(doi))


def lat_cat_cua(chu_de) -> str:
    """Lát cắt dashboard từ khoá chủ đề của sổ: bỏ tiền tố `WebDashboard_EBM_VanDeCuThe_` và đuôi `.html` (21/12/2026)."""
    return str(chu_de or "").replace("WebDashboard_EBM_VanDeCuThe_", "").replace(".html", "")


def dem_theo_chu_de(so: dict | None) -> dict[str, dict[str, int]]:
    """{lát cắt: {trạng thái: số khoảng trống CÒN MỞ}} — thay lệnh `python3 -c …` nội tuyến trong SKILL tác vụ lịch
    `ebm-thu-moi-hoi-thao-tuan` (21/12/2026): lệnh nội tuyến có `;` và nháy lồng không khai được trong sổ quyền lượt lịch
    (BH173). Chỉ đếm mục `con_trong`, bỏ mục đã bị thay (`thay_boi`) như `dem()`. Thuần."""
    ra: dict[str, dict[str, int]] = {}
    for r in ((so or {}).get("muc") or {}).values():
        if not isinstance(r, dict) or r.get("thay_boi") or not r.get("con_trong"):
            continue
        o = ra.setdefault(lat_cat_cua(r.get("chu_de")), {})
        t = r.get("trang_thai", KHONG_DO)
        o[t] = o.get(t, 0) + 1
    return ra


# ───────────────────────────── G7: khung PICO [DỰ THẢO] ─────────────────────────────
def _kiem_robinson():
    """Bộ kiểm Robinson TẤT ĐỊNH của repo y khoa (`g0_tong_hop._kiem_ly_do_robinson`) — None khi không có repo y khoa."""
    p = REPO / "medical-ebm-automation" / "tools" / "g0_tong_hop.py"
    if not p.is_file():
        return None
    try:
        sys.path.insert(0, str(p.parent))
        sp = importlib.util.spec_from_file_location("_g0_tong_hop_vkt", p)
        m = importlib.util.module_from_spec(sp)
        sys.modules["_g0_tong_hop_vkt"] = m
        sp.loader.exec_module(m)
        return m._kiem_ly_do_robinson
    except Exception:  # noqa: BLE001 — không nạp được ⇒ ⚪ chưa kiểm khuôn, không chặn
        return None
    finally:
        if sys.path and sys.path[0] == str(p.parent):
            sys.path.pop(0)


def khung_pico(k: str, r: dict) -> dict:
    """Khung PICO [DỰ THẢO] cho MỘT khoảng trống — chỉ chép PICO nguyên văn của dashboard + lý do Robinson theo luật cố định."""
    dt_ = {PICO_SANG_PICOS[a]: _nfc(b) for a, b in (r.get("pico") or []) if a in PICO_SANG_PICOS and _nfc(b).strip()}
    if r.get("thiet_ke"):
        dt_["thiet_ke"] = _nfc(r["thiet_ke"])
    if r.get("boi_canh_vn"):
        dt_["boi_canh"] = "dashboard đánh dấu [CẦN…] xác nhận dữ liệu trong nước — chưa có chứng cứ bối cảnh Việt Nam"
    ly, da = [], set()
    for lo in r.get("loai") or []:
        if lo in LY_DO_THEO_LOAI and LY_DO_THEO_LOAI[lo][0] not in da:
            da.add(LY_DO_THEO_LOAI[lo][0])
            ly.append({"ly_do": LY_DO_THEO_LOAI[lo][0], "giai_thich": LY_DO_THEO_LOAI[lo][1]})
    return {"khoa": k, "nhan": "[DỰ THẢO]", "chu_de": r.get("chu_de"), "item": r.get("item"), "nguon": r.get("nguon"),
            "tieu_de": r.get("tieu_de"), "chuyen_khoa": r.get("chuyen_khoa"), "dac_trung_picos": dt_, "ly_do_khoang_trong": ly,
            "tong_quan_lam_nen": {"khong_co": "bộ tìm khoảng trống (PubMed: reviews/từ chủ đề/RCT) đã tra %d lượt (%s) mà không có "
                                  "ứng viên đã kiểm rút bài" % (len(r.get("ngay_tim_rong") or []), ", ".join(r.get("ngay_tim_rong") or []))},
            "khong_thay_g0": True, "can_bac_si_kiem_chung": True}


def hang_cho_governor(so: dict, kiem=None) -> dict:
    """Hàng chờ G7: khoảng trống CÒN TRỐNG, tìm ≥ 2 ngày khác nhau (hỏi được PubMed) mà 0 ứng viên ✓. `kiem`: bộ kiểm Robinson
    (None ⇒ mỗi dự thảo ⚪ «chưa kiểm khuôn»)."""
    ds = []
    for k, r in sorted(((so or {}).get("muc") or {}).items()):
        if not r.get("con_trong") or r.get("trang_thai") != "phat_hien" or r.get("ung_vien") is None:
            continue
        if len(set(r.get("ngay_tim_rong") or [])) < SO_LUOT_TOI_THIEU_G7:
            continue
        d = khung_pico(k, r)
        if kiem is None:
            d["kiem_khuon"] = "⚪ chưa kiểm khuôn (không có repo y khoa/không nạp được g0_tong_hop)"
        else:
            loi: list = []
            try:
                kiem(d, "dự thảo %s" % k, loi, None)
            except Exception as exc:  # noqa: BLE001
                loi = ["bộ kiểm lỗi: %s" % type(exc).__name__]
            d["kiem_khuon"] = "đạt" if not loi else "chưa đạt"
            d["loi_khuon"] = loi
        ds.append(d)
    return {"schema": SCHEMA_HANG_CHO, "do_ngay": (so or {}).get("do_ngay"), "so_luot_toi_thieu": SO_LUOT_TOI_THIEU_G7,
            "ghi_chu": "[DỰ THẢO] — khung PICO máy dựng từ PICO nguyên văn của dashboard; KHÔNG thay bác sĩ qua G0, không mở đề tài. "
                       "Cần bác sĩ kiểm chứng.", "du_thao": ds}


# ───────────────────────────── trang vault ─────────────────────────────
def _o(s) -> str:
    return _nfc(s).replace("|", "／").replace("\n", " ").strip()


def trang_vault(so: dict | None, hang_cho: dict | None) -> list[str]:
    """THÂN trang «01 Chỉ mục/Vòng khoảng trống» (không YAML/chân trang — `xuat_obsidian` bọc như mọi trang chỉ mục), theo chuyên khoa.
    Không in ngày/giờ đo (chạy lại cùng dữ liệu ⇒ cùng tệp — KN-11)."""
    L = ["# Vòng khoảng trống chứng cứ", "",
         "> [!warning] Cần bác sĩ kiểm chứng",
         "> Sổ **tính lại từ dữ liệu** mỗi lượt: phát hiện → có ứng viên → bác sĩ đã duyệt → đã lấp (bản nối tiếp qua cổng) → đồng bộ "
         "EndNote + Obsidian. Máy không tự khai trạng thái, không đổi quyết định/mức chứng cứ. ⚪ = không đo được, không phải «xong».", ""]
    if so is None:
        return L + ["⚪ Lượt này không dựng được sổ (lớp khoảng trống không chạy) — KHÔNG có nghĩa là không có khoảng trống.", ""]
    d = dem(so)
    L.append(" · ".join("%s **%d**" % (NHAN[t], d[t]) for t in TRANG_THAI + (KHONG_DO,)))
    if cau_tach(so):
        L.extend(["", cau_tach(so)])
    L.append("")
    for ten, ok in (("tệp ứng viên", so.get("ung_vien_do_duoc")), ("sổ duyệt thẻ tuần", so.get("duyet_do_duoc")),
                    ("ảnh chụp đồng bộ ba nơi", so.get("dong_bo_do_duoc")),
                    ("sổ ứng viên đã xem (ứng viên đã xem chưa được lọc)", so.get("da_xem_do_duoc", True))):
        if not ok:
            L.append("- ⚪ %s không đọc được lượt này — trạng thái phụ thuộc nó không được nâng." % ten)
    theo: dict[str, list] = {}
    for k, r in (so.get("muc") or {}).items():
        if not r.get("thay_boi"):
            theo.setdefault(r.get("chuyen_khoa") or CHUA_XEP, []).append((k, r))
    for ck in sorted(theo):
        ds = sorted(theo[ck], key=lambda kr: (TRANG_THAI.index(kr[1]["trang_thai"]) if kr[1]["trang_thai"] in TRANG_THAI else 9, kr[0]))
        dck = {t: sum(1 for _, r in ds if r.get("trang_thai") == t) for t in TRANG_THAI + (KHONG_DO,)}
        L.extend(["", "## %s (%d)" % (_o(ck), len(ds)), "",
                  " · ".join("%s %d" % (NHAN[t].split(" ")[0], dck[t]) for t in TRANG_THAI + (KHONG_DO,) if dck[t]), "",
                  "| Chủ đề · mục | Trạng thái | Loại | Nguồn | Ứng viên | Ghi chú |", "|---|---|---|---|---|---|"])
        for _k, r in ds[:TRAN_DONG_MOI_CHUYEN_KHOA]:
            uv = "⚪" if r.get("ung_vien") is None else (", ".join("PMID %s" % x for x in r["ung_vien"][:3]) or "—")
            kt_ = r.get("ung_vien_khong_trinh") or {}
            if kt_:
                uv += " · không trình: " + "; ".join("PMID %s %s" % (p, _o(n)[:60]) for p, n in sorted(kt_.items())[:2])
            L.append("| [[%s]] · %s — %s | %s | %s | %s | %s | %s |" % (
                _o(r.get("slug_hien_hanh")), _o(r.get("item")), _o(r.get("tieu_de"))[:90],
                NHAN.get(r.get("trang_thai"), "⚪"), "".join(NHAN_LOAI.get(x, "") for x in r.get("loai") or []), _o(r.get("nguon")) or "—", uv,
                _o(r.get("dong_bo") or r.get("ghi_chu") or ("đủ điều kiện lập phiếu" if r.get("ung_vien_du_phieu") else ""))))
        if len(ds) > TRAN_DONG_MOI_CHUYEN_KHOA:
            L.append("")                               # không có dòng trống thì Markdown đọc câu này thành một hàng của bảng
            L.append("*… và %d khoảng trống nữa (đủ ở `state/%s`).*" % (len(ds) - TRAN_DONG_MOI_CHUYEN_KHOA, TEN_TEP))
    du = (hang_cho or {}).get("du_thao") or []
    L.extend(["", "## Hàng chờ đề xuất nghiên cứu [DỰ THẢO] (%d)" % len(du), "",
              "Khoảng trống tìm ≥ %d lượt mà không có ứng viên ⇒ khung PICO dự thảo cho Research Governor (`state/%s`). "
              "KHÔNG thay bác sĩ qua G0." % (SO_LUOT_TOI_THIEU_G7, TEN_TEP_HANG_CHO), ""])
    for x in du[:TRAN_DONG_MOI_CHUYEN_KHOA]:
        L.append("- [DỰ THẢO] %s — %s · kiểm khuôn Robinson: %s" % (_o(x.get("chu_de")), _o(x.get("tieu_de"))[:90], _o(x.get("kiem_khuon"))))
    return L + [""]


def giu_ngay(moi: dict, cu: dict | None, khoa: str = "do_ngay") -> dict:
    """Nội dung không đổi (trừ ngày đo) ⇒ giữ NGÀY CŨ để tệp không bị ghi lại mỗi ngày (KN-11)."""
    if isinstance(cu, dict) and {k: v for k, v in moi.items() if k != khoa} == {k: v for k, v in cu.items() if k != khoa}:
        return dict(moi, **{khoa: cu.get(khoa)})
    return moi


def ghi_nguyen_tu(p: Path, du_lieu: dict) -> bool:
    """Ghi JSON nguyên tử; nội dung không đổi ⇒ không ghi (KN-11). Trả True khi đã ghi."""
    van = json.dumps(du_lieu, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    try:
        if Path(p).read_text(encoding="utf-8") == van:
            return False
    except OSError:
        pass
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    tam = Path(p).with_name(Path(p).name + ".tam-%d" % os.getpid())
    tam.write_text(van, encoding="utf-8", newline="\n")
    os.replace(tam, p)
    return True


def giac_quan(goc: Path, env: dict | None = None, home: Path | None = None) -> tuple[list[tuple[int, str, str, str]], str]:
    """Hòm việc (G6 · G7) — CHỈ ĐỌC sổ + hàng chờ. Trả ([(ưu tiên, nhãn, mô tả, lệnh)], lỗi cảm biến). Cờ tắt / chưa có sổ ⇒ ([], "")
    (chưa bật thì không phải việc, cũng không phải giác quan chết); sổ có mà hỏng ⇒ ([], lý do) để hòm việc ghi giác quan chết ⚪.
    🛎 khoảng trống đã lấp mà nguồn chưa đồng bộ EndNote: nạp ở phiên CÓ NGƯỜI (bước ⑧ `nap_endnote_chu_de.py`, khoá ghi EndNote
    của phiên ấy) — máy KHÔNG tự ghi EndNote. 👤 khung PICO [DỰ THẢO] chờ bác sĩ xem (không thay G0)."""
    b, _ = bat(env, home)
    if not b:
        return [], ""
    p = Path(goc) / "state" / TEN_TEP
    if not p.exists():
        return [], ""
    so = doc_so(p)
    if so is None:
        return [], "sổ %s không đọc được/sai khuôn" % TEN_TEP
    ra: list[tuple[int, str, str, str]] = []
    chua = sorted({r.get("tep_hien_hanh") for r in so["muc"].values() if r.get("trang_thai") == "da_lap" and not r.get("thay_boi")
                   and r.get("tep_hien_hanh") and not str(r.get("dong_bo") or "").startswith("⚪")})
    if chua:
        ra.append((2, "🛎", "Vòng khoảng trống: %d bản nối tiếp đã lấp khoảng trống mà nguồn «Áp dụng» CHƯA đồng bộ EndNote (%s) — nạp ở "
                   "phiên có người (bước ⑧; chạy khô trước, thêm --ap-dung khi khoá ghi EndNote rảnh)" % (len(chua), ", ".join(chua[:3])),
                   "python3 tools/nap_endnote_chu_de.py --file EBM-Dashboards/%s" % chua[0]))
    cu = _viec_hang_cho(Path(goc), so)
    ra.extend(cu)
    if not cu:
        ra.extend(_viec_toan_van(Path(goc)))
    ra.extend(_viec_phieu(Path(goc), so))
    hc = doc_json(Path(goc) / "state" / TEN_TEP_HANG_CHO)
    du = (hc or {}).get("du_thao") if isinstance(hc, dict) and hc.get("schema") == SCHEMA_HANG_CHO else None
    if du:
        ra.append((3, "👤", "Vòng khoảng trống: %d khung PICO [DỰ THẢO] cho khoảng trống tìm ≥ %d lượt không có ứng viên — bác sĩ xem, "
                   "chọn đề tài thì mới vào G0 (máy không thay G0)" % (len(du), SO_LUOT_TOI_THIEU_G7),
                   "python3 tools/vong_khoang_trong.py"))
    return ra, ""


def _viec_hang_cho(goc: Path, so: dict) -> list[tuple[int, str, str, str]]:
    """Hàng chờ LẠC HẬU so với sổ ⇒ 🛎 lập lại TRƯỚC, và không đọc ô toàn văn của hàng chờ cũ (số bài thiếu ở đó là số cũ)."""
    ly = hang_cho_lac_hau(so, doc_json(goc / "state" / TEN_TEP_NOI_TIEP))
    if not ly:
        return []
    return [(2, "🛎", "Vòng khoảng trống: hàng chờ bản nối tiếp đã CŨ — %s; lập lại (không chạy agent, không mạng) rồi mới đọc số bài "
             "chờ làn Chrome" % ly, LENH_LAP_NOI_TIEP)]


def _viec_phieu(goc: Path, so: dict) -> list[tuple[int, str, str, str]]:
    """👤 TQ-08: phiếu bản nối tiếp chờ duyệt + trần token — CHỈ khi hàng chờ còn khớp sổ và bác sĩ chưa đặt trần cho đúng các phiếu này
    (máy xong phần mình trước, NTD-00)."""
    hc = doc_json(goc / "state" / TEN_TEP_NOI_TIEP)
    if not isinstance(hc, dict) or hc.get("tran_ngan_sach") is not None or hang_cho_lac_hau(so, hc):
        return []
    phieu = [p for p in hc.get("phieu") or [] if isinstance(p, dict) and not p.get("quyet_dinh_bac_si")]
    if not phieu:
        return []
    tk = (hc.get("tong_uoc_tinh_token") or {}).get("tham_khao_trieu_token") if len(phieu) == len(hc["phieu"]) else None
    chi = ("tổng tham khảo ≈ %s–%s triệu token" % tuple(str(x).replace(".", ",") for x in tk)) if tk else \
        "⚪ chưa có ước tính triệu token"
    return [(3, "👤", "Vòng khoảng trống: %d chủ đề có dashboard CŨ hơn tổng quan/phân tích gộp/hướng dẫn mới — phiếu bản nối tiếp chờ bác "
             "sĩ duyệt danh sách + đặt trần (%s, 0 USD API)" % (len(phieu), chi),
             "xem danh sách: python3 tools/hang_cho_ban_noi_tiep.py — phạm vi %d chủ đề, duyệt xong mỗi chủ đề một lệnh: python3 "
             "ops/orchestrator.py --topic \"%s\" --online%s" % (len(phieu), re.sub(r"_\d{8}$", "", str(phieu[0].get("chu_de"))),
                                                              " … (+%d chủ đề)" % (len(phieu) - 1) if len(phieu) > 1 else ""))]


def _viec_toan_van(goc: Path) -> list[tuple[int, str, str, str]]:
    """LÀN CHROME cho khoảng trống (13/12/2026 — bác sĩ nói trong chat, nguyên văn: «Đã xây dựng làn Chrome giúp hoàn thiện các
    chứng cứ,khoảng trống;Hãy luôn ghi nhớ không để tôi phải nhắc lại và bỏ sót»). Đọc ô `toan_van` của
    `state/hang-cho-ban-noi-tiep.json`: còn ứng viên đủ điều kiện CHƯA có toàn văn ⇒ 🛎 ① làn gom OA ② làn Chrome. Hàng chờ chưa
    lập (mà đã có tệp ứng viên) / lập bằng bản cũ chưa đo toàn văn / kho không đo được ⇒ vẫn hiện một dòng — KHÔNG im như «0 thiếu»."""
    st = goc / "state"
    hc = doc_json(st / TEN_TEP_NOI_TIEP)
    if not isinstance(hc, dict):
        if (st / TEN_TEP_UNG_VIEN).exists():
            return [(2, "🛎", "Vòng khoảng trống: có ứng viên mà CHƯA lập hàng chờ bản nối tiếp ⇒ toàn văn ứng viên chưa đo, làn Chrome "
                     "chưa có việc — lập hàng chờ (không chạy agent, không mạng)", LENH_LAP_NOI_TIEP)]
        return []
    tv = hc.get("toan_van")
    if not isinstance(tv, dict):
        return [(2, "🛎", "Vòng khoảng trống: hàng chờ bản nối tiếp lập bằng bản cũ, CHƯA đo toàn văn ứng viên — lập lại để làn Chrome "
                 "nhận việc", LENH_LAP_NOI_TIEP)]
    if not tv.get("do_duoc"):
        return [(2, "🛎", "Vòng khoảng trống: ⚪ không đo được toàn văn ứng viên (%s) — không phải «0 bài thiếu»" % (
            tv.get("nhan") or "kho toàn văn"), LENH_LAP_NOI_TIEP)]
    try:
        chua = int(tv.get("chua") or 0)
    except (TypeError, ValueError):
        chua = 0
    if chua <= 0:
        return []
    return [(2, "🛎", "Vòng khoảng trống: %d ứng viên đủ điều kiện (SR/MA/guideline mới hơn, rút bài ✓) CHƯA có toàn văn — ① làn gom "
             "OA hợp lệ ② còn thiếu ⇒ LÀN CHROME uỷ quyền (bác sĩ mở phiên, tự bấm xác minh/đăng nhập); bản nối tiếp vẫn chờ duyệt "
             "phiếu + trần token" % chua, LENH_LAN_CHROME_KT)]


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Tóm tắt sổ vòng khoảng trống (chỉ đọc).")
    ap.add_argument("--goc", default=str(REPO))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--theo-chu-de", action="store_true",
                    help="số khoảng trống CÒN MỞ theo lát cắt dashboard × trạng thái (cho tác vụ thư mời hội thảo)")
    a = ap.parse_args(argv)
    so = doc_so(Path(a.goc) / "state" / TEN_TEP)
    b, loi = bat()
    if a.json:
        print(json.dumps({"bat": b, "loi_co": loi, "dem": dem(so) if so else None}, ensure_ascii=False))
        return 0
    if loi:
        print("⚠ " + loi)
    if so is None:
        print("⚪ Chưa có sổ vòng khoảng trống (cờ %s %s) — bật rồi chạy `python3 tools/xuat_obsidian.py --ap-dung`." % (
            BIEN_CO, "BẬT" if b else "TẮT"))
        return 0
    if a.theo_chu_de:
        print("Sổ vòng khoảng trống (do_ngay %s) — khoảng trống CÒN MỞ theo lát cắt:" % so.get("do_ngay"))
        for lc, o in sorted(dem_theo_chu_de(so).items()):
            print("  %s: %s" % (lc, " · ".join("%s %d" % (t, n) for t, n in sorted(o.items()))))
        return 0
    d = dem(so)
    print("Sổ vòng khoảng trống (%s): " % so.get("do_ngay") + " · ".join("%s %d" % (NHAN[t], d[t]) for t in TRANG_THAI + (KHONG_DO,)))
    if cau_tach(so):
        print("  " + cau_tach(so))
    ly = hang_cho_lac_hau(so, doc_json(Path(a.goc) / "state" / TEN_TEP_NOI_TIEP))
    if ly:
        print("  🟠 Hàng chờ bản nối tiếp đã cũ: %s ⇒ %s" % (ly, LENH_LAP_NOI_TIEP))
    return 0


if __name__ == "__main__":
    sys.exit(main())
