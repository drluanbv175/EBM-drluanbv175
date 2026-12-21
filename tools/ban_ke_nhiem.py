#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BẢN KẾ NHIỆM — nguồn đang dùng đã có ấn bản/bản cập nhật MỚI HƠN chưa, và mục nào của dashboard hiện hành phải đối chiếu lại (22/12/2026).

VÌ SAO CÓ
=========
ADA Standards of Care 2027 vào PubMed 14/12/2026, thay trọn bộ 2026. Hệ có bắt được các chương mới (sổ cái EBM_MASTER) nhưng không ai
nói cho bác sĩ rằng 30 mục ở 16 dashboard hiện hành — phần lớn «Áp dụng ngay» — vẫn dựa vào chương 2026; người đọc vault thấy «đã kiểm
rút bài» và tưởng nguồn còn là bản hiện hành. Rút bài và BỊ THAY là hai câu hỏi khác nhau: bản cũ không sai, nhưng không còn là
khuyến cáo hiện hành của tổ chức ban hành. Cùng lớp lỗi: tổng quan Cochrane có bản cập nhật (PubMed `UpdateIn`).

HAI NGUỒN, KHÔNG ĐOÁN
=====================
① Sổ `data/huong-dan-ban-ke-nhiem.json` (git): bộ hướng dẫn ra ẤN BẢN MỚI ĐỊNH KỲ mà PubMed không nối hai ấn bản. Mỗi cặp nối ĐÚNG phần với
   phần (chương 9 ↔ chương 9), lấy bằng máy từ PubMed (`--cap-nhat-so`), không gõ tay.
   Bộ KHÔNG có trong PubMed (GOLD Report) khai `mau_nguon`: nhận ra mục dashboard theo chữ ghi ở `source`, bản mới dẫn bằng liên kết của
   tổ chức ban hành. Mục đã nhắc ấn bản mới nhất ở `source` thì không báo. Mục có PMID/DOI mà `source` nhắc bộ ấy ⇒ bản thân bài báo KHÔNG
   bị thay, chỉ hướng dẫn mà nó trình bày đã có bản mới (`goc` = «nhac»).
② Quan hệ `UpdateIn` của chính bản ghi PubMed (kho `state/trich-dan-nguon.json`, xem `trich_dan_nguon.py`).
③ Tài liệu PHỤ của mục (`references`) có tên trong sổ ở ① (`goc` = «phu»): mục dựa trên chương 9 và dẫn thêm chương 6 thì phải đọc lại cả hai.

Mục mà dashboard ĐÃ ghi «đã kiểm phiên bản dd/mm/yyyy: …» cho đúng bản mới ấy, và không còn để ngỏ, mang `da_doi_chieu` = ngày: nêu ra, không
tính là việc còn phải làm.

RANH GIỚI
=========
- Chỉ ĐẶT CẠNH và liệt kê. KHÔNG đổi `decision`/`gradeLevel`, không sửa dashboard, không kết luận «khuyến cáo đã đổi»: hệ chưa đọc toàn văn
  bản mới (điều khoản ADA/Elsevier không cho máy đọc toàn văn) ⇒ bác sĩ đọc phần tương ứng của bản mới.
- Bất đối xứng: có cặp ⇒ nêu; không có cặp ⇒ KHÔNG nói «nguồn còn hiện hành» (sổ chỉ biết các bộ đã khai và quan hệ PubMed đã ghi).

Dùng:  python3 tools/ban_ke_nhiem.py                    # liệt kê mục hiện hành dựa vào bản cũ (chỉ đọc; mã 1 = có mục)
       python3 tools/ban_ke_nhiem.py --phieu <tệp.md>   # ghi phiếu đối chiếu cho bác sĩ
       python3 tools/ban_ke_nhiem.py --cap-nhat-so      # hỏi PubMed ấn bản mới của các bộ đã khai (chạy khô; --ghi để ghi sổ)
Mã thoát: 0 không có mục · 1 có mục cần đối chiếu · 2 lỗi mạng/sổ hỏng · 3 không đo được. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import http.client
import importlib.util
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
SO = REPO / "data" / "huong-dan-ban-ke-nhiem.json"
SCHEMA = "huong-dan-ban-ke-nhiem/1"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
HAN_NHAC_THIEU = 60        # số ngày sau lần lấy ấn bản mà còn nhắc «thiếu chương» (chương có thể vào PubMed muộn; quá hạn ⇒ coi là bộ đã bỏ chương)
RE_DA_KIEM_BAN = re.compile(r"(?i)đã kiểm phiên bản\s+(\d{1,2}/\d{1,2}/\d{4})\s*:")
RE_CON_NGO = re.compile(r"(?i)chưa (?:thẩm định|đọc|đối chiếu)|chờ bác sĩ")
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc chọn lọc", "notyet": "Chưa đủ để thay đổi thực hành"}


def _nap(ten: str, tep: str):
    if ten in sys.modules:
        return sys.modules[ten]
    sp = importlib.util.spec_from_file_location(ten, str(Path(__file__).with_name(tep)))
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


def chuan_doi(d) -> str:
    return re.sub(r"(?i)^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", str(d or "").strip()).rstrip(".").lower()


def doc_so(tep: Path | None = None) -> dict | None:
    """Sổ ấn bản; thiếu/hỏng/sai khuôn ⇒ None (KHÔNG ĐO ĐƯỢC, không phải «không bộ nào có bản mới»)."""
    try:
        d = json.loads(Path(tep or SO).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get("schema") == SCHEMA and isinstance(d.get("bo"), list) else None


def _nam_ab(ab) -> int:
    """Năm của một ấn bản trong sổ; thiếu/sai kiểu ⇒ 0 (bỏ qua ấn bản đó, không làm dừng lượt dựng vault)."""
    try:
        return int(ab["nam"])
    except (TypeError, ValueError, KeyError):
        return 0


def _mau_dung(mau) -> bool:
    """Biểu thức `mau_nguon` khai tay dùng được; viết sai ⇒ bỏ mẫu đó, không làm dừng lượt dựng vault."""
    try:
        return bool(mau) and re.compile(str(mau).replace("{nam}", "2000")) is not None
    except re.error:
        return False


def lap_bang(so: dict | None) -> dict[str, dict]:
    """{"pmid:…"/"doi:…" của ẤN BẢN CŨ: {bo, phan, cu, moi}} — `moi` luôn là ấn bản MỚI NHẤT của đúng phần ấy (2025 → 2027, không dừng ở
    2026). Phần không còn ở ấn bản mới nhất ⇒ lấy ấn bản mới nhất CÓ phần đó; không có ⇒ không có cặp. Hàm thuần."""
    ra: dict[str, dict] = {}
    for bo in (so or {}).get("bo") or []:
        theo_phan: dict[str, list] = {}
        for ab in sorted((x for x in bo.get("an_ban") or [] if _nam_ab(x)), key=_nam_ab):
            for p in ab.get("phan") or []:
                if isinstance(p, dict) and str(p.get("ma") or "") and p.get("ten"):
                    theo_phan.setdefault(str(p["ma"]), []).append({**p, "nam": _nam_ab(ab)})
        for ma, ds in theo_phan.items():
            for cu in ds[:-1]:
                v = {"bo": bo.get("ten", ""), "phan": ma, "cu": cu, "moi": ds[-1], "goc": "so"}
                if cu.get("pmid"):
                    ra["pmid:%s" % cu["pmid"]] = v
                if cu.get("doi"):
                    ra["doi:%s" % chuan_doi(cu["doi"])] = v
                if _mau_dung(bo.get("mau_nguon")):
                    ra["nguon:" + bo["mau_nguon"].replace("{nam}", str(cu["nam"]))] = {
                        **v, "da_moi": bo["mau_nguon"].replace("{nam}", str(ds[-1]["nam"]))}
    return ra


def _theo_nguon(bang: dict, nguon: str) -> dict | None:
    """Cặp ấn bản nhận ra bằng chữ `source` của mục (bộ không có trong PubMed); chữ đã nhắc ấn bản mới nhất ⇒ None."""
    for k in sorted(k for k in bang if k.startswith("nguon:")):
        v = bang[k]
        if re.search(k[len("nguon:"):], nguon) and not re.search(v["da_moi"], nguon):
            return v
    return None


def _ban_moi_cua_so(c: dict, goc: str) -> dict:
    """Một dòng «bản mới» từ cặp của sổ. `ten` = tên bản mới; `nhan` = câu cho người đọc, nói rõ quan hệ (nguồn chính · nguồn phụ · bài trình
    bày hướng dẫn)."""
    m, cu = c["moi"], c["cu"]
    ten = "%s %d — %s" % (c["bo"], m["nam"], m["ten"])
    nhan = {"phu": "Nguồn phụ %s %d%s đã có bản mới: %s" % (c["bo"], cu["nam"], (", chương %s," % c["phan"]) if str(c["phan"]).isdigit() else "", ten),
            "nhac": "Hướng dẫn mà nguồn này trình bày đã có bản mới: %s" % ten}.get(goc, ten)
    return {"nhan": nhan, "ten": ten, "pmid": m.get("pmid", ""), "doi": m.get("doi", ""), "trich_dan": m.get("trich_dan", ""), "goc": goc,
            **({"url": m["url"]} if m.get("url") else {})}


def tra(bang: dict, kho: dict | None, pmid: str, doi: str, nguon: str = "", tham_khao=()) -> list[dict]:
    """Các bản MỚI HƠN của một nguồn: [{nhan, ten, pmid, doi, trich_dan, goc}] — sổ ấn bản trước, rồi quan hệ `UpdateIn` của PubMed, rồi tài
    liệu phụ. Không có ⇒ [] (không nói «còn hiện hành»). `nguon` = chữ `source` của mục (chỉ dùng cho bộ khai `mau_nguon`); `tham_khao` =
    `references` của mục; khoá «url» có khi bản mới không có PMID/DOI."""
    ra: list[dict] = []
    c = (bang.get("pmid:%s" % pmid) if pmid else None) or (bang.get("doi:%s" % chuan_doi(doi)) if doi else None)
    if c:
        ra.append(_ban_moi_cua_so(c, "so"))
    elif nguon:
        c = _theo_nguon(bang, nguon)
        if c:
            ra.append(_ban_moi_cua_so(c, "nhac" if pmid or doi else "so"))
    for x in ((kho or {}).get(str(pmid)) or {}).get("bt") or []:
        if isinstance(x, (list, tuple)) and len(x) == 3 and x[0] == "UpdateIn" and not any(r["pmid"] == x[2] and x[2] for r in ra):
            d = re.search(r"doi:\s*(10\.\S+)", str(x[1]))
            ten = str(((kho or {}).get(str(x[2])) or {}).get("ten") or "").strip().rstrip(".")
            ra.append({"nhan": "PubMed ghi có bản cập nhật", "ten": ten, "pmid": str(x[2] or ""), "doi": d.group(1).rstrip(".") if d else "",
                       "trich_dan": str(x[1] or ""), "goc": "pubmed"})
    chu = " ".join(str(x) for x in tham_khao if isinstance(x, (str, int, float))) if isinstance(tham_khao, (list, tuple)) else ""
    ma = (["pmid:%s" % p for p in re.findall(r"(?i)pmid:?\s*(\d{6,9})", chu) if p != str(pmid)]
          + ["doi:%s" % chuan_doi(d) for d in re.findall(r"10\.\d{4,9}/[^\s;,)\]]+", chu) if chuan_doi(d) != chuan_doi(doi)])
    for k in dict.fromkeys(ma):
        c = bang.get(k)
        if not c:
            continue
        m = c["moi"]
        da_dan = (m.get("pmid") and re.search(r"(?<!\d)%s(?!\d)" % re.escape(str(m["pmid"])), chu)) or (m.get("doi") and chuan_doi(m["doi"]) in chu.lower())
        if not da_dan and not any(r["pmid"] == m.get("pmid", "") and r["doi"] == m.get("doi", "") for r in ra):
            ra.append(_ban_moi_cua_so(c, "phu"))
    return ra


def _cac_chu(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for x in o.values():
            yield from _cac_chu(x)
    elif isinstance(o, (list, tuple)):
        for x in o:
            yield from _cac_chu(x)


def ngay_da_doi_chieu(it: dict, m: dict) -> str:
    """Ngày dd/mm/yyyy mà chính dashboard ghi «đã kiểm phiên bản …» cho ĐÚNG bản mới `m` (nhắc PMID hoặc DOI của nó); ghi chú còn để ngỏ
    («chưa thẩm định», «chờ bác sĩ») hoặc không có ⇒ "". Đo 22/12/2026: 4 mục có ghi chú, 2 đã giải, 2 còn chờ bác sĩ."""
    for s in _cac_chu(it):
        for k in RE_DA_KIEM_BAN.finditer(s):
            doan = re.split(r"\s·\s|(?=đã kiểm phiên bản)", s[k.end():], maxsplit=1)[0]
            nhac = (m.get("pmid") and m["pmid"] in doan) or (m.get("doi") and chuan_doi(m["doi"]) in doan.lower())
            if nhac and not RE_CON_NGO.search(doan):
                return k.group(1)
    return ""


def tra_muc(bang: dict, kho: dict | None, it: dict, pmid: str, doi: str) -> list[dict]:
    """`tra` cho MỘT khuyến cáo: xét cả chữ `source`, tài liệu phụ, và ghi chú đã đối chiếu của dashboard (khoá `da_doi_chieu`)."""
    ra = tra(bang, kho, pmid, doi, str(it.get("source") or ""), it.get("references") or ())
    for m in ra:
        ngay = ngay_da_doi_chieu(it, m)
        if ngay:
            m["da_doi_chieu"] = ngay
    return ra


def con_mo(moi: list[dict]) -> list[dict]:
    """Các bản mới mà dashboard CHƯA ghi là đã đối chiếu xong."""
    return [m for m in moi if not m.get("da_doi_chieu")]


# ───────────────────────────── quét dashboard hiện hành ─────────────────────────────
def quet(goc: Path, bang: dict, kho: dict | None, X=None) -> list[dict] | None:
    """Mục của dashboard HIỆN HÀNH (ngày lớn nhất trong tên của mỗi lát cắt) có NGUỒN CHÍNH đã có bản mới hơn. Không có thư mục
    dashboard ⇒ None (không đo được)."""
    X = X or _nap("_x_bkn", "xuat_obsidian.py")
    thu_muc = Path(goc) / "EBM-Dashboards"
    tep = sorted(thu_muc.glob("WebDashboard_*.html"))
    if not tep:
        return None
    hien: dict[str, tuple[str, Path]] = {}
    for t in tep:
        lc, ngay = X.lat_cat(t.name), X.ngay_trong_ten(t.name)
        if lc not in hien or ngay > hien[lc][0]:
            hien[lc] = (ngay, t)
    ra = []
    for lc, (_ngay, t) in sorted(hien.items()):
        # đọc rẻ: tệp không chứa định danh nào có bản mới ⇒ khỏi bóc DATA
        data, _loi = X.doc_dashboard(t)
        if not isinstance(data, dict):
            continue
        for i, it in enumerate(data.get("items") or [], 1):
            pmid, doi = X.dinh_danh_muc(it)
            moi = tra_muc(bang, kho, it, pmid, doi)
            if moi:
                ra.append({"tep": t.name, "slug": X.slug_chu_de(t.name), "cau_hoi": str((data.get("meta") or {}).get("question") or ""),
                           "muc": i, "id": str(it.get("id") or ""), "tieu_de": str(it.get("title") or ""), "pmid": pmid, "doi": doi,
                           "nguon": str(it.get("source") or ""), "decision": str(it.get("decision") or ""), "grade": str(it.get("gradeLevel") or ""), "moi": moi})
    return ra


def _o(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).replace("|", "\\|").strip()


def phieu_md(ds: list[dict], hom_nay: dt.date, kho: dict | None = None, ten_cua=None) -> str:
    """Phiếu đối chiếu cho bác sĩ: mỗi dashboard một bảng, ô tích để đánh dấu; mục «Áp dụng ngay» xếp trước. Hàm thuần."""
    T = _nap("_tdn_bkn", "trich_dan_nguon.py")
    GR = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp", "na": "Không phân hạng"}
    xong = [r for r in ds if not con_mo(r["moi"])]
    ds = [{**r, "moi": con_mo(r["moi"])} for r in ds if con_mo(r["moi"])]
    theo: dict[str, list] = {}
    for r in ds:
        theo.setdefault(r["slug"], []).append(r)
    ap = sum(r["decision"] == "apply" for r in ds)
    L = ["# Phiếu đối chiếu nguồn đã có bản mới hơn — %s" % hom_nay.strftime("%d/%m/%Y"), "",
         "> **Cần bác sĩ kiểm chứng.** Phiếu do máy lập từ dashboard hiện hành và bản ghi PubMed. Máy chỉ đặt cạnh bản cũ và bản mới, "
         "chưa đọc toàn văn bản mới, không đổi quyết định hay mức chứng cứ của mục nào.", "",
         "**Tóm tắt:** %d mục ở %d dashboard hiện hành dựa vào nguồn đã có bản mới hơn; %d mục trong đó đang ở mức «Áp dụng ngay»." % (
             len(ds), len(theo), ap), "",
         "**Cách dùng:** mở bản mới theo liên kết, đọc đúng phần tương ứng, rồi ghi một trong ba kết luận: *giữ nguyên* · *đổi nội dung* · "
         "*bỏ mục*. Kết luận được đưa vào bản nối tiếp của dashboard qua cổng liêm chính; phiếu này không tự sửa dashboard.", ""]
    moi_nhat: dict[str, dict] = {}
    for r in ds:
        for m in r["moi"]:
            moi_nhat.setdefault(m["pmid"] or m["doi"] or m.get("url", ""), {**m, "so": 0})["so"] += 1
    L += ["## Bảng 1. Bản mới cần đọc, xếp theo số mục phụ thuộc", "", "| Bản mới | Số mục phụ thuộc | Liên kết |", "|---|---|---|"]
    for m in sorted(moi_nhat.values(), key=lambda x: (-x["so"], _ten_ban_moi(x), x["pmid"])):
        L.append("| %s | %d | %s |" % (_o(_ten_ban_moi(m)), m["so"], _lk(m)))
    L += ["", "## Bảng 2. Mục cần đối chiếu theo từng dashboard", ""]
    for slug in sorted(theo, key=lambda s: (-sum(r["decision"] == "apply" for r in theo[s]), s)):
        cac = sorted(theo[slug], key=lambda r: ({"apply": 0, "consider": 1}.get(r["decision"], 2), r["muc"]))
        L += ["### %s" % _o((ten_cua(slug) if ten_cua else "") or cac[0]["cau_hoi"] or slug), "", "Dashboard: `%s`" % cac[0]["tep"], "",
              "| Mục | Khuyến cáo đang ghi | Quyết định | Mức chứng cứ | Nguồn đang dùng | Bản mới tương ứng | Kết luận của bác sĩ |",
              "|---|---|---|---|---|---|---|"]
        for r in cac:
            cu = T.ngan((kho or {}).get(r["pmid"])) or r.get("nguon") or "Nguồn"
            L.append("| %s | %s | %s | %s | %s %s | %s | ☐ giữ ☐ đổi ☐ bỏ |" % (
                _o(r["id"] or r["muc"]), _o(r["tieu_de"]), DEC.get(r["decision"], _o(r["decision"])), GR.get(r["grade"], _o(r["grade"])),
                _o(cu), _lk(r), "<br>".join("%s %s" % (_o(m["nhan"] if m["goc"] != "pubmed" else "%s: %s" % (m["nhan"], _ten_ban_moi(m))), _lk(m))
                                            for m in r["moi"])))
        L.append("")
    if xong:
        L += ["## Bảng 3. Mục dashboard đã ghi đối chiếu với bản mới", "",
              "Không tính vào hai bảng trên. Ghi chú đối chiếu nằm trong dashboard; mở lại nếu bác sĩ muốn xét khác.", "",
              "| Dashboard | Mục | Khuyến cáo đang ghi | Bản mới | Ngày đối chiếu |", "|---|---|---|---|---|"]
        for r in sorted(xong, key=lambda r: (r["slug"], r["muc"])):
            L.append("| %s | %s | %s | %s | %s |" % (_o((ten_cua(r["slug"]) if ten_cua else "") or r["cau_hoi"] or r["slug"]), _o(r["id"] or r["muc"]),
                                                    _o(r["tieu_de"]), "<br>".join("%s %s" % (_o(_ten_ban_moi(m)), _lk(m)) for m in r["moi"]),
                                                    "<br>".join(m["da_doi_chieu"] for m in r["moi"])))
        L.append("")
    L += ["---", "*Lập bởi `tools/ban_ke_nhiem.py`. Không có trong phiếu không có nghĩa là nguồn còn hiện hành: máy chỉ biết các bộ hướng dẫn "
          "đã khai trong `data/huong-dan-ban-ke-nhiem.json` và quan hệ cập nhật PubMed đã ghi. Cần bác sĩ kiểm chứng.*"]
    return "\n".join(L) + "\n"


def _ten_ban_moi(m: dict) -> str:
    """Tên bản mới: tên phần trong sổ; bản cập nhật của PubMed ⇒ tên bài (khi kho có) + chỗ đăng."""
    if m.get("goc") != "pubmed":
        return m.get("ten") or m["nhan"]
    return ". ".join(x for x in (m.get("ten"), str(m.get("trich_dan") or "").strip()) if x) or m["nhan"]


def _lk(m: dict) -> str:
    if m.get("pmid"):
        return "[PMID %s](https://pubmed.ncbi.nlm.nih.gov/%s/)" % (m["pmid"], m["pmid"])
    if m.get("doi"):
        return "[DOI %s](https://doi.org/%s)" % (m["doi"], m["doi"])
    return "[%s](%s)" % (urllib.parse.urlsplit(m["url"]).netloc, m["url"]) if m.get("url") else ""


# ───────────────────────────── cập nhật sổ từ PubMed ─────────────────────────────
def _json(duong: str, **k) -> dict:
    u = EUTILS + duong + "?" + urllib.parse.urlencode({**k, "retmode": "json"})
    loi: Exception | None = None
    for lan in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ebm-ban-ke-nhiem/1.0"}), timeout=30) as r:
                d = json.loads(r.read())
            if "error" in d:
                raise ValueError(str(d["error"])[:80])
            return d
        except (OSError, ValueError, http.client.HTTPException) as e:
            loi = e
            time.sleep(1.5 * (lan + 1))
    raise OSError(str(loi)[:160])


def ma_phan(ten: str, bo: dict) -> tuple[str, str] | None:
    """(mã phần, tên phần) từ tên bài: «9. Pharmacologic …: Standards of Care in Diabetes-2027.» ⇒ («9», «Pharmacologic …»). Phần không
    đánh số dùng chính tên làm mã. Tên bài không thuộc bộ ⇒ None."""
    m = re.fullmatch(bo["mau_ten"], re.sub(r"\s+", " ", ten).strip().rstrip("."))
    if not m:
        return None
    dau = m.group("phan").strip()
    so = re.match(r"(\d+)\.\s+(.*)", dau)
    return (so.group(1), so.group(2)) if so else (dau.lower(), dau)


def _khoa_phan(p: dict) -> tuple:
    ma = str(p["ma"])
    return not ma.isdigit(), int(ma) if ma.isdigit() else 0, ma


def lay_an_ban(bo: dict, nam: int, hoi=_json) -> dict | None:
    """Ấn bản `nam` của một bộ từ PubMed ⇒ {"nam", "phan": [...], "lay_luc"}; PubMed chưa có ⇒ None. Lỗi mạng ⇒ ném OSError."""
    ids = hoi("esearch.fcgi", db="pubmed", term=bo["truy_van"].replace("{nam2}", "%02d" % (nam % 100)).replace("{nam}", str(nam)), retmax=200)["esearchresult"].get("idlist") or []
    if not ids:
        return None
    time.sleep(0.4)
    kq = hoi("esummary.fcgi", db="pubmed", id=",".join(sorted(ids)))["result"]
    phan = []
    for i in kq.get("uids") or []:
        d = kq[i]
        mp = ma_phan(d.get("title", ""), {**bo, "mau_ten": bo["mau_ten"].replace("{nam}", str(nam))})
        if mp is None:
            continue
        doi = next((a["value"] for a in d.get("articleids") or [] if a.get("idtype") == "doi"), "")
        phan.append({"ma": mp[0], "ten": mp[1], "pmid": str(i), "doi": doi,
                     "trich_dan": "%s. %d;%s(%s):%s." % (d.get("source", ""), nam, d.get("volume", ""),
                                                         "Suppl 1" if "1" in d.get("issue", "") else d.get("issue", ""), d.get("pages", ""))})
    phan.sort(key=_khoa_phan)
    return {"nam": nam, "phan": phan} if phan else None


def thieu_chuong(bo: dict) -> list[str]:
    """Chương ĐÁNH SỐ có ở ấn bản liền trước mà chưa có ở ấn bản mới nhất của sổ (PubMed nhập từng chương một, lấy sớm có thể sót)."""
    ab = sorted((x for x in bo.get("an_ban") or [] if _nam_ab(x)), key=_nam_ab)
    if len(ab) < 2:
        return []
    cu, moi = ({str(p.get("ma")) for p in x.get("phan") or []} for x in ab[-2:])
    return sorted((m for m in cu - moi if m.isdigit()), key=int)


def den_ky(so: dict | None, hom_nay: dt.date) -> list[tuple[str, int, bool]]:
    """[(tên bộ, ấn bản cần hỏi, máy tự hỏi được)] của các bộ ĐÃ TỚI KỲ ra ấn bản mới mà sổ chưa có: ấn bản năm N+1 ra tháng `thang_ra` của
    năm N, tính từ ngày 15. Ấn bản mới nhất vừa lấy mà còn THIẾU chương ⇒ nhắc hỏi lại chính nó trong `HAN_NHAC_THIEU` ngày. Không khai
    `thang_ra` ⇒ không nhắc. Hàm thuần, không gọi mạng."""
    ra = []
    for bo in (so or {}).get("bo") or []:
        nam = max((_nam_ab(a) for a in bo.get("an_ban") or []), default=0)
        if bo.get("truy_van") and thieu_chuong(bo):
            luc = next((str(a.get("lay_luc") or "") for a in bo["an_ban"] if _nam_ab(a) == nam), "")
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", luc) and 0 <= (hom_nay - dt.date.fromisoformat(luc)).days <= HAN_NHAC_THIEU:
                ra.append((str(bo.get("ten") or ""), nam, True))
                continue
        if nam and bo.get("thang_ra") and hom_nay >= dt.date(nam, int(bo["thang_ra"]), 15):
            ra.append((str(bo.get("ten") or ""), nam + 1, bool(bo.get("truy_van"))))
    return ra


def cap_nhat_so(so: dict, hom_nay: dt.date, hoi=_json) -> tuple[dict, list[str]]:
    """Hỏi PubMed ấn bản MỚI NHẤT đã có (bổ sung chương còn thiếu, không sửa chương đã ghi) và các ấn bản kế tiếp (tới năm nay + 1) của từng
    bộ. Trả (sổ mới, [dòng thay đổi]). Hàm không ghi tệp."""
    moi = json.loads(json.dumps(so))
    dong = []
    for bo in moi["bo"]:
        if not bo.get("truy_van"):
            continue                       # bộ không có trong PubMed (GOLD Report): ấn bản mới khai bằng tay
        co = {_nam_ab(a): a for a in bo.get("an_ban") or []}
        dau = max(co) if co else int(bo["nam_dau"])
        for nam in range(dau, hom_nay.year + 2):
            ab = lay_an_ban(bo, nam, hoi)
            if ab is None:
                continue
            if nam in co:
                da = {str(p.get("ma")) for p in co[nam].get("phan") or []}
                them = [p for p in ab["phan"] if p["ma"] not in da]
                if them:
                    co[nam]["phan"] = sorted((co[nam].get("phan") or []) + them, key=_khoa_phan)
                    co[nam]["lay_luc"] = hom_nay.isoformat()
                    dong.append("%s %d: thêm %d phần (%s)" % (bo["ten"], nam, len(them), ", ".join(p["ma"] for p in them)))
                continue
            ab["lay_luc"] = hom_nay.isoformat()
            bo.setdefault("an_ban", []).append(ab)
            dong.append("%s %d: %d phần (PubMed)" % (bo["ten"], nam, len(ab["phan"])))
    return moi, dong


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Nguồn đang dùng đã có ấn bản/bản cập nhật mới hơn chưa")
    ap.add_argument("--goc", default=None, help="thư mục chứa EBM-Dashboards/ và state/ (mặc định như xuat_obsidian)")
    ap.add_argument("--phieu", default=None, metavar="TỆP", help="ghi phiếu đối chiếu Markdown")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--cap-nhat-so", action="store_true", help="hỏi PubMed ấn bản mới của các bộ đã khai (chạy khô)")
    ap.add_argument("--ghi", action="store_true", help="với --cap-nhat-so: ghi sổ data/")
    a = ap.parse_args(argv)
    so = doc_so()
    if so is None:
        print("🔴 Sổ ấn bản hỏng hoặc thiếu: %s" % SO)
        return 2
    if a.cap_nhat_so:
        try:
            moi, dong = cap_nhat_so(so, dt.date.today())
        except OSError as e:
            print("✗ Không hỏi được PubMed: %s — sổ giữ nguyên" % e)
            return 2
        for d in dong:
            print("  + %s" % d)
        if not dong:
            print("Không có ấn bản mới so với sổ.")
        elif a.ghi:
            SO.write_text(json.dumps(moi, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            print("Đã ghi %s" % SO)
        else:
            print("Chạy khô — thêm --ghi để ghi sổ.")
        return 0
    X = _nap("_x_bkn", "xuat_obsidian.py")
    T = _nap("_tdn_bkn", "trich_dan_nguon.py")
    goc = X.goc_du_lieu(a.goc)
    kho = T.doc_kho(goc)
    ds = quet(goc, lap_bang(so), kho, X)
    if ds is None:
        print("⚪ Không thấy dashboard ở %s — không đo được" % (goc / "EBM-Dashboards"))
        return 3
    mo = [r for r in ds if con_mo(r["moi"])]
    if a.json:
        print(json.dumps(ds, ensure_ascii=False, indent=1))
    else:
        print("Nguồn đã có bản mới hơn: %d mục ở %d dashboard hiện hành (%d mục «Áp dụng ngay»)%s%s. Cần bác sĩ kiểm chứng." % (
            len(mo), len({r["tep"] for r in mo}), sum(r["decision"] == "apply" for r in mo),
            (" · %d mục khác dashboard đã ghi đối chiếu" % (len(ds) - len(mo))) if len(ds) > len(mo) else "",
            "" if kho is not None else " · ⚪ chưa có kho PubMed nên chưa xét quan hệ cập nhật"))
        for r in ds:
            print("  • %s · %s · %s → %s" % (r["slug"], r["id"] or r["muc"], r["pmid"] or r["doi"], " · ".join(
                "%s%s (%s)" % (("đã đối chiếu %s: " % m["da_doi_chieu"]) if m.get("da_doi_chieu") else "", _ten_ban_moi(m)[:70],
                               ("PMID " + m["pmid"]) if m["pmid"] else m["doi"] or m.get("url", "")) for m in r["moi"])))
    if a.phieu:
        p = Path(a.phieu)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(phieu_md(ds, dt.date.today(), kho), encoding="utf-8", newline="\n")
        print("Đã ghi phiếu: %s" % p)
    return 1 if mo else 0


if __name__ == "__main__":
    raise SystemExit(main())
