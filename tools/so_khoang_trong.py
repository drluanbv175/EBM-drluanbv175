#!/usr/bin/env python3
"""SỔ KHOẢNG TRỐNG HỢP NHẤT — I0 (13/12/2026). Hàm thuần, tất định, không mạng, không ghi gì (người gọi ghi).

Vì sao có — số đo từ cloud 12/12/2026: trang «Bản đồ vấn đề và khoảng trống» và «Khoảng trống và đề xuất nghiên cứu» ghi
`so_khoang_trong: 831` (số NHÓM khoảng trống, gộp theo vấn đề con — `obsidian_khoang_trong.gom_khoang_trong`), còn «Vòng khoảng
trống» ghi 857 (số MỤC «chuỗi chủ đề|ITEM|nguồn» của sổ `state/vong-khoang-trong.json`, kể cả mục đã đóng); manifest giữ HAI vân tay
riêng (`khoang_trong` · `vong_khoang_trong`). Hai sổ, hai đơn vị đếm, cùng một tên trường ⇒ người đọc thấy lệch mà không biết vì
sao. Bác sĩ (12/12/2026, việc «Kiểm Obsidian và EndNote»): bản đồ vấn đề, khoảng trống, vòng khoảng trống và mọi vấn đề phải đồng
bộ cùng nhau — «I0: hợp nhất khoang_trong + vong_khoang_trong thành một sổ, mã ổn định; các trang Bản đồ, Vòng, Khoảng trống và đề
xuất NC, Vấn đề lâm sàng, Việc đang chờ sinh từ cùng ảnh chụp, cùng lượt; lệch ⇒ không xuất chỉ mục, báo 🔴».

SỔ `state/so-khoang-trong.json` (schema `ebm.so_khoang_trong/1`) — MỘT ảnh chụp mỗi lượt sinh vault:
- `muc`: mỗi mục khoảng trống MỘT mã ổn định `KT-<10 hex>` = băm SHA-256 của khoá vòng «chuỗi chủ đề|ITEM|nguồn» (luật khoá DUY
  NHẤT `vong_khoang_trong.phan_muc`, nên mã giữ nguyên qua các bản nối tiếp); mang trạng thái của sổ vòng + nhóm chứa nó.
- `nhom`: mỗi nhóm khoảng trống (vấn đề con) của lượt — mã `KTN-<10 hex>` lấy theo mã mục NHỎ NHẤT trong nhóm (ổn định khi nhóm
  còn mục đó), hạng, loại, danh sách mã mục, chủ đề.
- `dem`: `nhom_mo` (số nhóm còn mở) · `muc_mo` (số mục còn mở) · `muc_so_vong` (mọi mục của sổ vòng, kể cả đã đóng/⚪) · theo
  trạng thái. Hai đơn vị ĐẶT TÊN RIÊNG ở mọi trang (`so_nhom_khoang_trong` · `so_muc_khoang_trong`).
- `anh`: dấu ảnh chụp = băm nội dung (`nhom` + `muc`, không kể ngày) — đóng vào thuộc tính `ebm_anh_khoang_trong` của mọi trang
  thuộc họ khoảng trống; trang mang dấu khác ⇒ không cùng ảnh chụp.
- `loi`: bất biến nội tại vỡ (nhóm không có mục nào thuộc chủ đề của lượt · một mục nằm ở hai nhóm · mục mở của sổ vòng không
  thuộc nhóm nào hoặc ngược lại · trùng mã).

`kiem_trang` đối chiếu các trang ĐÃ DỰNG (đúng văn bản sắp ghi) với ảnh chụp: mỗi trang tự đếm bằng bộ sinh của nó, so với số của
sổ — lệch ⇒ danh sách lỗi; `xuat_obsidian` khi đó KHÔNG ghi lượt này (giữ nguyên vault + state cũ), báo 🔴, mã 3. Không bỏ riêng
trang chỉ mục: bộ ghi xoá tệp sinh mồ côi, bỏ trang = xoá trang và trộn hai ảnh chụp trong vault.

Cờ `EBM_SO_KHOANG_TRONG_HOP_NHAT` — TẮT mặc định (bat/1 · tat/0); vắng ⇒ khoá `"so_khoang_trong_hop_nhat": true` trong
`~/.ebm-obsidian-vault.json`. Tắt ⇒ vault, manifest, state y hệt trước. Bật ⇒ kéo theo sổ vòng (trang «Vòng khoảng trống» là một
trang của họ). KHÔNG sinh nội dung lâm sàng, KHÔNG đổi `decision`/`gradeLevel`, KHÔNG ghi EndNote, KHÔNG gọi API. Cần bác sĩ kiểm chứng.

CLI (chỉ đọc): `python3 tools/so_khoang_trong.py [--json]` — tóm tắt sổ hợp nhất hiện có.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BIEN_CO = "EBM_SO_KHOANG_TRONG_HOP_NHAT"
KHOA_KHAI = "so_khoang_trong_hop_nhat"
SCHEMA = "ebm.so_khoang_trong/1"
TEN_TEP = "so-khoang-trong.json"
TRUONG_ANH = "ebm_anh_khoang_trong"
TRUONG_NHOM = "so_nhom_khoang_trong"
TRUONG_MUC = "so_muc_khoang_trong"
TIEN_TO_MUC = "KT-"
TIEN_TO_NHOM = "KTN-"
SO_VI_DU = 3
_CO_BAT = {"1", "bat", "true", "yes", "on", "co"}
_CO_TAT = {"0", "tat", "false", "no", "off", "khong"}


# ───────────────────────────── cờ ─────────────────────────────
def bat(env: dict | None = None, home: Path | None = None) -> tuple[bool, str]:
    """(bật?, lời báo cờ hỏng). Biến môi trường thắng; vắng ⇒ khoá `so_khoang_trong_hop_nhat` (đúng kiểu true) trong lời khai vault
    (lượt nền launchd không thấy biến môi trường của shell)."""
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


# ───────────────────────────── mã ổn định ─────────────────────────────
def _nfc(s) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def ma_muc(khoa_vong: str) -> str:
    """Mã ổn định của MỘT mục khoảng trống: `KT-` + 10 ký tự hex đầu của SHA-256(NFC(khoá vòng))."""
    return TIEN_TO_MUC + hashlib.sha256(_nfc(khoa_vong).encode("utf-8")).hexdigest()[:10]


def ma_nhom(cac_ma_muc) -> str:
    """Mã nhóm = mã mục NHỎ NHẤT của nhóm, đổi tiền tố — ổn định chừng nào nhóm còn mục đó."""
    return TIEN_TO_NHOM + min(cac_ma_muc)[len(TIEN_TO_MUC):]


def _sha16(du_lieu) -> str:
    return hashlib.sha256(json.dumps(du_lieu, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16]


def _vi_du(xs) -> str:
    xs = sorted(xs)
    return ", ".join(xs[:SO_VI_DU]) + (" …" if len(xs) > SO_VI_DU else "")


# ───────────────────────────── dựng sổ ─────────────────────────────
def dung_so(kts: list, so_vong: dict | None, chu_de: dict, phan_muc, khoa_kdd=None, hom_nay=None) -> dict:
    """Ảnh chụp hợp nhất của MỘT lượt. `kts`: [KhoangTrong] của lượt (lớp khoảng trống); `so_vong`: sổ vòng VỪA dựng cùng lượt
    (`vong_khoang_trong.dung_so`; None ⇒ chưa có trạng thái, mọi mục `trang_thai` None); `chu_de`: {slug: {lat_cat, items, …}} như
    sổ vòng dùng; `phan_muc`: `vong_khoang_trong.phan_muc` (luật khoá duy nhất)."""
    muc_vong = (so_vong or {}).get("muc") or {}
    loi: list[str] = []
    nhom: dict[str, dict] = {}
    muc: dict[str, dict] = {}
    khoa_cua_ma: dict[str, str] = {}
    nhom_cua_khoa: dict[str, int] = {}
    khong_ma_duoc: list[str] = []
    rong: list[str] = []
    hai_nhom: set[str] = set()
    for i, g in enumerate(kts):
        thanh_vien: dict[str, str] = {}
        slugs: set[str] = set()
        for m in g.muc:
            p = phan_muc(g, m, chu_de, khoa_kdd)
            if p is None:
                khong_ma_duoc.append("%s#%d" % (m.slug, m.idx))
                continue
            k = p[0]
            if k in nhom_cua_khoa and nhom_cua_khoa[k] != i:
                hai_nhom.add(k)
                continue
            nhom_cua_khoa[k] = i
            ma = ma_muc(k)
            if khoa_cua_ma.get(ma, k) != k:
                loi.append("trùng mã %s cho hai khoá khác nhau (%s · %s)" % (ma, khoa_cua_ma[ma], k))
            khoa_cua_ma[ma] = k
            thanh_vien[ma] = k
            slugs.add(m.slug)
        if not thanh_vien:
            rong.append(g.khoa_gom)
            continue
        mn = ma_nhom(thanh_vien)
        nhom[mn] = {"khoa_gom": _nfc(g.khoa_gom), "hang": int(getattr(g, "hang", 0) or 0), "loai": list(g.loai),
                    "muc": sorted(thanh_vien), "chu_de": sorted(slugs)}
        for ma, k in thanh_vien.items():
            r = muc_vong.get(k) or {}
            muc[ma] = {"khoa": k, "nhom": mn, "con_trong": True, "trang_thai": r.get("trang_thai") if so_vong is not None else None,
                       "chu_de": r.get("chu_de"), "slug": r.get("slug_hien_hanh"), "item": r.get("item"), "nguon": r.get("nguon")}
    if khong_ma_duoc:
        loi.append("%d mục khoảng trống không thuộc chủ đề nào của lượt (không ra được khoá): %s" % (
            len(khong_ma_duoc), _vi_du(khong_ma_duoc)))
    if rong:
        loi.append("%d nhóm khoảng trống không còn mục nào: %s" % (len(rong), _vi_du(rong)))
    if hai_nhom:
        loi.append("%d mục nằm ở hai nhóm khoảng trống khác nhau: %s" % (len(hai_nhom), _vi_du(hai_nhom)))
    if so_vong is not None:
        mo_vong = {k for k, r in muc_vong.items() if r.get("con_trong") and not r.get("thay_boi")}
        tu_nhom = set(nhom_cua_khoa)
        if mo_vong - tu_nhom:
            loi.append("%d mục MỞ của sổ vòng không thuộc nhóm khoảng trống nào: %s" % (len(mo_vong - tu_nhom), _vi_du(mo_vong - tu_nhom)))
        if tu_nhom - mo_vong:
            loi.append("%d mục của nhóm khoảng trống không MỞ trong sổ vòng: %s" % (len(tu_nhom - mo_vong), _vi_du(tu_nhom - mo_vong)))
        for k, r in muc_vong.items():
            if k in nhom_cua_khoa or r.get("thay_boi"):
                continue
            ma = ma_muc(k)
            if khoa_cua_ma.get(ma, k) != k:
                loi.append("trùng mã %s cho hai khoá khác nhau (%s · %s)" % (ma, khoa_cua_ma[ma], k))
            khoa_cua_ma[ma] = k
            muc[ma] = {"khoa": k, "nhom": None, "con_trong": bool(r.get("con_trong")), "trang_thai": r.get("trang_thai"),
                       "chu_de": r.get("chu_de"), "slug": r.get("slug_hien_hanh"), "item": r.get("item"), "nguon": r.get("nguon")}
    theo_tt: dict[str, int] = {}
    for r in muc.values():
        t = str(r.get("trang_thai") or "khong_do_duoc")
        theo_tt[t] = theo_tt.get(t, 0) + 1
    noi_dung = {"nhom": dict(sorted(nhom.items())), "muc": dict(sorted(muc.items()))}
    return {"schema": SCHEMA, "do_ngay": hom_nay.isoformat() if hom_nay is not None else None, "anh": _sha16(noi_dung),
            "co_so_vong": so_vong is not None,
            "dem": {"nhom_mo": len(nhom), "muc_mo": sum(1 for r in muc.values() if r["nhom"] is not None),
                    "muc_so_vong": len(muc), "theo_trang_thai": dict(sorted(theo_tt.items()))},
            "loi": loi, **noi_dung}


def so_nhom_theo_chu_de(so: dict) -> dict[str, int]:
    """{slug: số nhóm khoảng trống có ít nhất một mục ở chủ đề đó} — đúng luật đếm `so_cau_hoi_mo` của hồ sơ vấn đề."""
    ra: dict[str, int] = {}
    for n in (so.get("nhom") or {}).values():
        for s in n.get("chu_de") or []:
            ra[s] = ra.get(s, 0) + 1
    return ra


# ───────────────────────────── thuộc tính trang ─────────────────────────────
def doc_thuoc_tinh(van: str) -> dict | None:
    """Thuộc tính (khối YAML đầu trang) — mỗi dòng `khoá: <JSON>` như `xuat_obsidian.khung_yaml` ghi. Không có khối ⇒ None."""
    if not van.startswith("---\n"):
        return None
    cuoi = van.find("\n---\n", 3)
    if cuoi < 0:
        return None
    ra: dict = {}
    for dong in van[4:cuoi].split("\n"):
        k, sep, v = dong.partition(": ")
        if not sep or not k or k.startswith((" ", "-")):
            continue
        try:
            ra[k] = json.loads(v)
        except ValueError:
            ra[k] = v
    return ra


def dong_dau(van: str, so: dict, day_du: bool) -> str:
    """Đóng dấu ảnh chụp vào khối thuộc tính: luôn `ebm_anh_khoang_trong`; `day_du` ⇒ thêm `so_nhom_khoang_trong` ·
    `so_muc_khoang_trong` (chỉ khi trang CHƯA tự ghi — không bao giờ ghi đè số trang tự đếm, để phép đối chiếu còn ý nghĩa)."""
    tt = doc_thuoc_tinh(van)
    if tt is None:
        return van
    them = ['%s: "%s"' % (TRUONG_ANH, so["anh"])] if TRUONG_ANH not in tt else []
    if day_du:
        for k, v in ((TRUONG_NHOM, so["dem"]["nhom_mo"]), (TRUONG_MUC, so["dem"]["muc_mo"])):
            if k not in tt:
                them.append("%s: %d" % (k, v))
    if not them:
        return van
    cuoi = van.find("\n---\n", 3)
    return van[:cuoi] + "\n" + "\n".join(them) + van[cuoi:]


# ───────────────────────────── đối chiếu các trang với sổ ─────────────────────────────
def kiem_trang(so: dict, ban: dict[str, str], duong: dict, bo_qua: set | None = None) -> list[str]:
    """Đối chiếu văn bản SẮP GHI của họ trang khoảng trống với ảnh chụp `so`. `duong`: {"ban_do", "de_xuat", "vong", "viec_cho",
    "trang_dau", "van_de_thu_muc"} (None = lớp đó tắt). `bo_qua`: trang bộ quét PII chế độ chặn đã bỏ (không tính là thiếu).
    Trả danh sách lỗi (rỗng = mọi trang cùng ảnh chụp và cùng số)."""
    bo_qua = set(bo_qua or ())
    loi = ["sổ hợp nhất: " + x for x in so.get("loi") or []]
    anh, d = so["anh"], so["dem"]

    def _tt(rel: str) -> dict | None:
        if rel not in ban:
            if rel not in bo_qua:
                loi.append("thiếu trang %s trong lượt dựng" % rel)
            return None
        t = doc_thuoc_tinh(ban[rel])
        if t is None:
            loi.append("%s: không có khối thuộc tính" % rel)
            return None
        if t.get(TRUONG_ANH) != anh:
            loi.append("%s: ảnh chụp %s ≠ sổ %s" % (rel, t.get(TRUONG_ANH) or "(không có)", anh))
        return t

    def _bang(rel: str, t: dict | None, truong: str, mong: int) -> None:
        if t is not None and t.get(truong) != mong:
            loi.append("%s: %s = %s ≠ sổ %d" % (rel, truong, t.get(truong), mong))

    for khoa in ("ban_do", "de_xuat"):
        rel = duong.get(khoa)
        if rel:
            _bang(rel, _tt(rel), "so_khoang_trong", d["nhom_mo"])
    if duong.get("vong"):
        rel = duong["vong"]
        t = _tt(rel)
        _bang(rel, t, "so_khoang_trong", d["nhom_mo"])
        _bang(rel, t, TRUONG_MUC, d["muc_mo"])
    if duong.get("viec_cho"):
        rel = duong["viec_cho"]
        t = _tt(rel)
        _bang(rel, t, TRUONG_NHOM, d["nhom_mo"])
        _bang(rel, t, TRUONG_MUC, d["muc_mo"])
    if duong.get("trang_dau"):
        _tt(duong["trang_dau"])
    thu_muc = duong.get("van_de_thu_muc")
    if thu_muc:
        theo = so_nhom_theo_chu_de(so)
        co_trang: set[str] = set()
        for rel in sorted(k for k in ban if k.startswith(thu_muc + "/") and k.endswith(".md")):
            t = _tt(rel)
            if t is None:
                continue
            slug = str(t.get("chu_de") or "")
            co_trang.add(slug)
            _bang(rel, t, "so_cau_hoi_mo", theo.get(slug, 0))
        thieu = sorted(set(theo) - co_trang)
        if thieu and not any(x.startswith(thu_muc + "/") for x in bo_qua):
            loi.append("%d chủ đề có khoảng trống mở mà không có hồ sơ vấn đề: %s" % (len(thieu), _vi_du(thieu)))
    return loi


def ho_trang(duong: dict, ban: dict[str, str]) -> list[str]:
    """Mọi trang thuộc họ khoảng trống có trong lượt dựng (để đóng dấu)."""
    ra = [duong[k] for k in ("ban_do", "de_xuat", "vong", "viec_cho", "trang_dau") if duong.get(k) and duong[k] in ban]
    if duong.get("van_de_thu_muc"):
        ra += sorted(k for k in ban if k.startswith(duong["van_de_thu_muc"] + "/") and k.endswith(".md"))
    return ra


# ───────────────────────────── trang «Việc đang chờ» ─────────────────────────────
def khoi_viec_cho(so: dict, ten_trang_vong: str, ten_trang_ban_do: str, so_du_thao: int, so_chua_dong_bo: int) -> list[str]:
    """Mục «Khoảng trống chứng cứ» của trang «Việc đang chờ» — đọc từ CHÍNH ảnh chụp mà các trang khác của họ dùng."""
    d = so["dem"]
    tt = d.get("theo_trang_thai") or {}
    L = ["## Khoảng trống chứng cứ — sổ hợp nhất", "",
         "Ảnh chụp `%s` — cùng lượt sinh với [[%s]], «Khoảng trống và đề xuất nghiên cứu», [[%s]] và các hồ sơ vấn đề lâm sàng. "
         "Đơn vị đếm: **nhóm** = một vấn đề con (gộp các mục cùng nguồn, tiêu đề gần trùng); **mục** = một dòng «chủ đề · ITEM · "
         "nguồn»." % (so["anh"], ten_trang_ban_do, ten_trang_vong), "",
         "- **%d** nhóm khoảng trống còn mở · **%d** mục còn mở · sổ vòng giữ %d mục (kể cả đã đóng/⚪)" % (
             d["nhom_mo"], d["muc_mo"], d["muc_so_vong"])]
    if tt:
        L.append("- Theo trạng thái: " + " · ".join("%s %d" % (k, v) for k, v in tt.items()))
    if so_du_thao:
        L.append("- 👤 %d khung PICO [DỰ THẢO] chờ bác sĩ xem (không thay G0) — [[%s]]" % (so_du_thao, ten_trang_vong))
    if so_chua_dong_bo:
        L.append("- 🛎 %d khoảng trống đã lấp mà nguồn «Áp dụng» chưa đồng bộ EndNote — nạp ở phiên có người (bước ⑧)" % so_chua_dong_bo)
    return L + [""]


# ───────────────────────────── CLI chỉ đọc ─────────────────────────────
def doc_so(p: Path) -> dict | None:
    try:
        d = json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get("schema") == SCHEMA and isinstance(d.get("dem"), dict) else None


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Tóm tắt sổ khoảng trống hợp nhất (chỉ đọc).")
    ap.add_argument("--goc", default=str(REPO))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    so = doc_so(Path(a.goc) / "state" / TEN_TEP)
    b, loi_co = bat()
    if a.json:
        print(json.dumps({"bat": b, "loi_co": loi_co, "anh": so and so.get("anh"), "dem": so and so.get("dem"),
                          "loi": so and so.get("loi")}, ensure_ascii=False))
        return 0
    if loi_co:
        print("⚠ " + loi_co)
    if so is None:
        print("⚪ Chưa có sổ khoảng trống hợp nhất (cờ %s %s) — bật rồi chạy `python3 tools/xuat_obsidian.py --ap-dung`." % (
            BIEN_CO, "BẬT" if b else "TẮT"))
        return 0
    d = so["dem"]
    print("Sổ khoảng trống hợp nhất (%s · ảnh %s): %d nhóm mở · %d mục mở · sổ vòng %d mục%s" % (
        so.get("do_ngay"), so.get("anh"), d["nhom_mo"], d["muc_mo"], d["muc_so_vong"],
        "" if not so.get("loi") else " · 🔴 %d lỗi bất biến" % len(so["loi"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
