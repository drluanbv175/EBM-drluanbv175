#!/usr/bin/env python3
"""Ô hình ảnh của khuyến cáo trên vault Obsidian: nhúng ảnh thật, dấu hiệu, bối cảnh người bệnh; nối hình ảnh vào từng vấn đề lâm sàng.

Bác sĩ 25/12/2026: «hãy hợp nhất và các vấn đề của tôi trong hệ thống chứng cứ, Endnote và Obsidian», «Chứng cứ hình ảnh nên phải luôn có hình ảnh
kết hợp đi kèm một cách chi tiết». Dữ liệu lấy từ `images`/`imaging` của mục trên dashboard qua `trinh_bay_chuan.hinh_anh_muc` (một nguồn với
dashboard, bản đọc, Word). Ảnh nằm ở `EBM-Dashboards/hinh-anh/`, hồ sơ nguồn ở `EBM-Dashboards/so-hinh-anh.json`.

Vault chỉ nhận ảnh mà (1) có trang của lượt này trỏ tới và (2) khớp băm trong sổ. Ảnh là tệp nhị phân nên không đi qua `ghi_ban_sao`; công cụ giữ
danh sách ảnh mình đã chép ở `.ebm-hinh-anh.json` của vault và chỉ ghi đè, xoá đúng các tệp đó khi chúng còn nguyên băm. Ảnh do bác sĩ đặt vào
hoặc đã sửa thì không đụng. Ảnh đã chép mà nay vắng thì không chép lại, cùng luật với ghi chú (`--tao-lai-tep-vang` mới chép lại)."""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from urllib.parse import quote

THU_MUC = "06 Hình ảnh"
TEN_SO_CHEP = ".ebm-hinh-anh.json"
THU_MUC_GOC, TEN_SO_ANH = "hinh-anh", "so-hinh-anh.json"      # trong EBM-Dashboards
TEN_TEP_NOI = "hinh-anh-theo-van-de.json"                    # sync/ — vấn đề lâm sàng ↔ mục hình ảnh
TIEU_DE_VAN_DE = "Hình ảnh của vấn đề này"
NHAN_DUNG_CHO = "Vấn đề lâm sàng dùng hình ảnh này"
TIEU_DE_LOP = "Hình ảnh và dấu hiệu"
BE_NGANG, BE_NGANG_NHO = 720, 480                            # điểm ảnh hiển thị; ảnh hẹp hơn thì Obsidian giữ cỡ thật
_DUONG = "../" + quote(THU_MUC) + "/"
RE_ANH_TRONG_TRANG = re.compile(re.escape(_DUONG) + r"([A-Za-z0-9][A-Za-z0-9_-]*\.(?:jpg|jpeg|png|webp))")


def sha256_tep(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def nhung(anh: dict, be_ngang: int = BE_NGANG) -> str:
    """Dòng nhúng một ảnh. Chữ thay thế chỉ là loại hình: chú thích dài để ở dòng riêng cho đọc được cả khi ảnh chưa hiện."""
    loai = re.sub(r"[\[\]|\n]+", " ", str(anh.get("kind") or "Hình")).strip()
    return "![%s|%d](%s%s)" % (loai, be_ngang, _DUONG, anh["file"])


def _anh(ds, chu, be_ngang: int) -> list[str]:
    L: list[str] = []
    for a in ds:
        L += [nhung(a, be_ngang), "", "**%s.** %s *Nguồn ảnh: %s*" % (
            chu(a.get("kind") or "Hình"), chu(a.get("caption") or ""), chu(a.get("credit") or "")), ""]
    return L


def khoi_day_du(h: dict, chu, tieu_de_dau_hieu: str, tieu_de_boi_canh: str) -> list[str]:
    """Ảnh, bảng dấu hiệu, bối cảnh người bệnh của MỘT mục (`h` = `TBC.hinh_anh_muc`). `chu`: hàm thoát chữ và nhấn mạnh."""
    L = _anh(h.get("anh") or [], chu, BE_NGANG)
    for ten, ds in ((tieu_de_dau_hieu, h.get("dau_hieu")), (tieu_de_boi_canh, h.get("boi_canh"))):
        if ds:
            L += ["**%s**" % ten, ""] + ["- **%s:** %s" % (n, chu(c)) for n, c in ds] + [""]
    return L


def khoi_gon(h: dict, chu, nhan_bo=("Tiêu chuẩn và phân loại chuẩn hoá",)) -> list[str]:
    """Bản gọn cho trang vấn đề: ảnh đầu tiên và các dấu hiệu; bối cảnh và phân loại đọc ở thẻ đầy đủ."""
    return _anh((h.get("anh") or [])[:1], chu, BE_NGANG_NHO) + [
        "- **%s:** %s" % (n, chu(c)) for n, c in (h.get("dau_hieu") or []) if n not in nhan_bo] + ([""] if h.get("dau_hieu") else [])


# ───────────────────────────── vấn đề lâm sàng ↔ mục hình ảnh ─────────────────────────────
def goc_slug(slug: str) -> str:
    """Tên lát cắt: mã dashboard bỏ ngày ở đuôi."""
    return re.sub(r"_?\d{8}$", "", str(slug))


def doc_noi(chu: str) -> dict:
    """`{"noi": {"<vấn đề>": ["<bảng hình ảnh>#ITEM-01", …]}}` ⇒ {vấn đề: ((bảng, mã), …)}. Dòng sai dạng ném lỗi: nối hỏng không được im lặng."""
    if not str(chu or "").strip():
        return {}
    o = json.loads(chu)
    ra = {}
    for vd, ds in (o.get("noi") or {}).items():
        cap = []
        for x in ds:
            m = re.fullmatch(r"([A-Za-z0-9_]+)#(ITEM-\d+)", str(x))
            if not m:
                raise ValueError("%s: «%s» không đúng dạng <bảng>#ITEM-<số>" % (vd, x))
            cap.append((m.group(1), m.group(2)))
        ra[goc_slug(vd)] = tuple(dict.fromkeys(cap))
    return ra


def doc_khong_can(chu: str) -> dict:
    """`{"khong_can": {"<vấn đề>": "<lý do>"}}` ⇒ {vấn đề: lý do}: vấn đề mà hình ảnh không giúp quyết định gì. Thiếu lý do, hoặc một vấn đề vừa
    nối vừa khai không cần, là khai mâu thuẫn ⇒ ném lỗi."""
    if not str(chu or "").strip():
        return {}
    o = json.loads(chu)
    ra = {goc_slug(vd): str(ld or "").strip() for vd, ld in (o.get("khong_can") or {}).items()}
    co = {goc_slug(vd) for vd in (o.get("noi") or {})}
    xau = sorted(vd for vd, ld in ra.items() if len(ld) < 10 or vd in co)
    if xau:
        raise ValueError("khai «không cần hình ảnh» thiếu lý do hoặc trùng với chỗ đã nối: %s" % ", ".join(xau[:5]))
    return ra


def noi_van_de(van_de: list, noi: dict) -> tuple[dict, dict, list]:
    """(vấn đề → các mục hình ảnh, mục hình ảnh → các vấn đề, chỗ nối gãy). Vấn đề và bảng tính theo bản HIỆN HÀNH của lượt này; mục chưa có ảnh
    hay dấu hiệu thì tính là gãy (bảng hình ảnh lên bản mới, mục đổi mã)."""
    theo_goc = {goc_slug(v.slug): v for v in van_de}
    xuoi: dict = {}
    nguoc: dict = {}
    gay: list = []
    for vd, ds in sorted((noi or {}).items()):
        v = theo_goc.get(vd)
        for bang, ma in ds:
            b = theo_goc.get(bang)
            m = next((x for x in b.muc if x.ma == ma), None) if b is not None else None
            if v is None or m is None or not (m.hinh or {}).get("anh"):
                gay.append("%s → %s#%s" % (vd, bang, ma))
                continue
            xuoi.setdefault(v.slug, []).append((b.slug, m))
            nguoc.setdefault((b.slug, ma), []).append(v.slug)
    return xuoi, nguoc, gay


# ───────────────────────────── chép ảnh vào vault ─────────────────────────────
def anh_can(ban_moi: dict) -> set:
    """Tên các ảnh mà trang của lượt này trỏ tới."""
    return {t for rel, van in ban_moi.items() if rel.endswith(".md") for t in RE_ANH_TRONG_TRANG.findall(van)}


def doc_so_anh(thu_muc: Path) -> dict | None:
    """Sổ hình ảnh; None = không đọc được (khác với sổ rỗng)."""
    try:
        o = json.loads((Path(thu_muc) / TEN_SO_ANH).read_text(encoding="utf-8"))["anh"]
        return o if isinstance(o, dict) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def doc_so_chep(vault: Path) -> dict | None:
    """{tệp: băm} các ảnh hệ đã chép. Chưa có tệp ⇒ {}; tệp hỏng ⇒ None, lượt chép dừng (không biết ảnh nào của hệ thì không ghi đè, không xoá)."""
    p = Path(vault) / TEN_SO_CHEP
    if not p.exists():
        return {}
    try:
        o = json.loads(p.read_text(encoding="utf-8"))["tep"]
        return {str(k): str(v) for k, v in o.items()}
    except (OSError, ValueError, KeyError, AttributeError):
        return None


def _ghi(d: Path, du_lieu: bytes) -> None:
    d.parent.mkdir(parents=True, exist_ok=True)
    tam = d.with_name("." + d.name + ".tmp")
    tam.write_bytes(du_lieu)
    os.replace(tam, d)


def chep(vault: Path, thu_muc: Path, can: set, ap_dung: bool, tao_lai_vang: bool = False) -> dict:
    """Đưa `06 Hình ảnh` về đúng tập `can`. `thu_muc` = EBM-Dashboards. Trả số đếm và danh sách ảnh có vấn đề."""
    kq = {"moi": 0, "doi": 0, "giu": 0, "xoa": 0, "vang": [], "la": [], "loi": []}
    cu = doc_so_chep(vault)
    if cu is None:
        kq["loi"].append("%s hỏng, không chép và không xoá ảnh nào" % TEN_SO_CHEP)
        return kq
    if not can and not cu:
        return kq
    so = doc_so_anh(thu_muc) if can else {}
    if so is None:
        kq["loi"].append("không đọc được %s, giữ nguyên ảnh đang có" % TEN_SO_ANH)
        return kq
    dich, moi = Path(vault) / THU_MUC, dict(cu)
    for t in sorted(can):
        bam = str((so.get(t) or {}).get("sha256") or "")
        try:
            du_lieu = (Path(thu_muc) / THU_MUC_GOC / t).read_bytes()
        except OSError:
            kq["loi"].append("%s: không có tệp gốc" % t)
            continue
        if not bam or hashlib.sha256(du_lieu).hexdigest() != bam:
            kq["loi"].append("%s: chưa có trong sổ hoặc khác băm đã ghi" % t)
            continue
        d = dich / t
        if d.exists():
            nay = sha256_tep(d)
            if nay == bam:
                kq["giu"] += 1
                moi[t] = bam
                continue
            if nay != cu.get(t):
                kq["la"].append(t)                 # tệp của bác sĩ, hoặc ảnh hệ chép mà bác sĩ đã sửa
                continue
            kq["doi"] += 1
        elif t in cu and not tao_lai_vang:
            kq["vang"].append(t)
            continue
        else:
            kq["moi"] += 1
        if ap_dung:
            _ghi(d, du_lieu)
        moi[t] = bam
    for t in sorted(set(cu) - set(can)):
        d = dich / t
        if d.exists() and sha256_tep(d) != cu[t]:
            kq["la"].append(t)
        elif d.exists():
            kq["xoa"] += 1
            if ap_dung:
                d.unlink()
        moi.pop(t, None)
    if ap_dung and moi != cu:
        _ghi(Path(vault) / TEN_SO_CHEP, (json.dumps({"tep": moi}, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    return kq


def dong_ket_qua(kq: dict) -> str:
    """Một dòng cho nhật ký lượt ghi; "" khi vault không dùng ảnh."""
    if not any(kq.values()):
        return ""
    loi = " · ".join("%s: %s" % (n, ", ".join(kq[k][:4]) + (" và %d ảnh nữa" % (len(kq[k]) - 4) if len(kq[k]) > 4 else ""))
                     for k, n in (("loi", "lỗi"), ("la", "không đụng vì đã sửa tay"), ("vang", "vắng, không chép lại")) if kq[k])
    return "hình ảnh: mới %d · đổi %d · giữ %d · xoá %d%s" % (kq["moi"], kq["doi"], kq["giu"], kq["xoa"], (" · " + loi) if loi else "")
