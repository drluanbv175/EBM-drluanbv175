#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐỐI CHIẾU TỪNG CON SỐ của câu «Lợi ích đo được» với bài gốc (25/12/2026, BH207).

Vì sao có. Bác sĩ 25/12/2026: «Hãy đảm bảo tất cả chứng cứ phải trung thực, có độ tin cậy cao nhất, mới nhất và được trình bày đúng chuẩn
từng câu từng chữ và từng con số». Lượt đầu soi 751 câu số liệu với chính nguồn của mục: gần hết khớp, ba câu không tìm được con số ở đâu
cả (đã bỏ khỏi dòng số liệu), năm câu dùng số ca thô của nghiên cứu quan sát (đã thay bằng hiệu số đã hiệu chỉnh). Việc đó phải lặp lại được.

Cách đo. Lấy các số cốt lõi của câu (số thập phân, phần trăm, số nguyên từ 13; bỏ năm, ngày, số hiệu mục, chữ «95%» của khoảng tin cậy) rồi
tìm từng số trong chữ gốc: toàn văn ở kho `toan_van_oa` (xml, html, pdf), bản lưu nguồn cơ quan ở `nguon_chinh_thuc`, tóm tắt PubMed.
Mức giảm suy thẳng từ tỷ số (0,79 ⇒ 21%) được nhận. Khớp ĐỦ mọi số mới ghi `may`; thiếu một số ⇒ liệt kê để người đọc mở bài.

Đọc kết quả. Khớp nghĩa là con số CÓ trong bài, không nói nó đúng kết cục hay đúng nhóm: bước đó là lượt đọc duyệt của sổ. «Thiếu» không có
nghĩa là sai: số có thể nằm trong hình, phụ lục hoặc tính từ số ca. Câu chưa có kết quả thì trang Obsidian nói thẳng là chưa đối chiếu.

Dùng:  python3 tools/doi_chieu_con_so.py                    # đo: câu nào chưa đối chiếu
       python3 tools/doi_chieu_con_so.py --chay [--bang X]   # đối chiếu câu chưa có kết quả (mạng: chỉ tóm tắt PubMed; --khong-mang để tắt)
       python3 tools/doi_chieu_con_so.py --chay --ghi        # như trên và ghi các câu khớp đủ vào sổ
       python3 tools/doi_chieu_con_so.py --doc-tay <tệp.json> --ghi   # ghi kết quả đọc tay: [{"bang","ma","cau","nguon":"đọc ở đâu, thấy gì"}]
Mã thoát: 0 mọi câu đã đối chiếu · 1 còn câu chưa khớp · 2 sai dữ liệu nhập · 3 không đo được. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import importlib.util
import json
import re
import sys
import warnings
from pathlib import Path


def _nap(ten: str):
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, str(Path(__file__).with_name(ten + ".py")))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


CS = _nap("con_so_khuyen_cao")
KIEU = {"may": "máy khớp đủ mọi số với toàn văn hoặc tóm tắt", "toan_van": "khớp sau khi đọc bản PDF", "nhan_openfda": "khớp nhãn hiện hành trên openFDA",
        "doc_tay": "đọc tay ở nguồn"}
NGUON_TOI_THIEU = 12
_SO = re.compile(r"(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+(?:[.,]\d+)?)(?!\d)")
_BO = re.compile(r"\d{1,2}/\d{1,2}/\d{4}|PMID:? *\d+|(?:ITEM-|mục |[Kk]huyến cáo |Bảng |Mục |CG|NG)\d+(?:\.\d+)*[a-z]?|(?:khoảng tin cậy|KTC|CI)(?: \d\d%|:? *\d\d%)")


# ───────────────────────────── so số (hàm thuần) ─────────────────────────────
def chuan_goc(t: str) -> str:
    """Đưa mọi lối viết số của bài về một dạng: 0·72 và 0,72 ⇒ 0.72; 5,441 và 5 441 ⇒ 5441; mọi dấu trừ ⇒ «-»."""
    t = re.sub("[·∙]", ".", t)
    t = re.sub("[‐‑−–]", "-", t)
    t = re.sub("[\u2009\u00a0\u202f]", " ", t)
    t = re.sub(r"(?<=\d)[, ](?=\d{3}(?!\d))", "", t)
    return re.sub(r"(?<=\d),(?=\d)", ".", t)


def so_cua(cau: str) -> list:
    """[(chữ, giá trị, có dấu %)] các số cốt lõi của câu tiếng Việt (hàng nghìn dấu chấm, thập phân dấu phẩy)."""
    ra, c = [], _BO.sub("", cau)
    for m in _SO.finditer(c):
        x = m[1]
        v = x.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+", x) and not x.startswith("0.") else x.replace(",", ".")
        phan_tram = c[m.end():m.end() + 2].strip().startswith("%")
        if not phan_tram and (re.fullmatch(r"(19|20)\d\d", v) or ("." not in v and int(v) < 13) or (v == "1000" and re.search(r"(trên|/) ?$", c[:m.start()]))):
            continue
        ra.append((x, v, phan_tram))
    return ra


def co(v: str, t: str) -> bool:
    """Số `v` có đứng riêng trong chữ gốc đã chuẩn hoá không (0.5 nhận cả 0.50 và .5; 5 không khớp trong 5.2 hay 15)."""
    ds = {v}
    if "." in v:
        a = v.rstrip("0").rstrip(".")
        ds |= {a, a + "0", a + "00", a + ".0", a + ".00"} if "." not in a else {a, a + "0", a + "00"}
        ds |= {x[1:] for x in list(ds) if x.startswith("0.")}
    else:
        ds |= {v + ".0", v + ".00"}
    return any(re.search(r"(?<!\d)%s(?!\d)" % re.escape(d) if d.startswith(".") else r"(?<![\d.])%s(?!\d|\.\d)" % re.escape(d), t) for d in ds)


def _goc(x: float) -> str:
    return ("%.3f" % x).rstrip("0").rstrip(".")


def thieu(cau: str, goc: str) -> list:
    """Các số của câu KHÔNG thấy trong `goc` (đã qua `chuan_goc`)."""
    ra = []
    for x, v, phan_tram in so_cua(cau):
        if co(v, goc):
            continue
        f = float(v)
        if phan_tram and any(y > 0 and co(_goc(y), goc) for y in (1 - f / 100, 1 + f / 100)):
            continue                       # «giảm 21%» suy thẳng từ 0,79; «tăng 49%» từ 1,49
        if phan_tram and any(co("%.*f" % (k, f / 100), goc) for k in (2, 3, 4)):
            continue                       # bài ghi tỷ lệ 0.264, câu ghi 26,4%
        ra.append(x)
    return ra


# ───────────────────────────── chữ gốc ─────────────────────────────
def _chu_tep(p: Path) -> str:
    try:
        if p.suffix == ".pdf":
            import logging
            logging.getLogger("pypdf").setLevel(logging.CRITICAL)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                from pypdf import PdfReader
                return " ".join((t.extract_text() or "") for t in PdfReader(str(p)).pages[:150])
        t = p.read_text(encoding="utf-8", errors="replace")
        return t if p.suffix == ".txt" else html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", t)))
    except Exception:  # noqa: BLE001 — một tệp hỏng không được giết cả lượt; vắng chữ ⇒ câu ở lại danh sách chưa khớp
        return ""


class Kho:
    """Chữ gốc theo PMID (toàn văn, tóm tắt) và theo URL (bản lưu nguồn cơ quan). Toàn văn đọc trước, PDF đọc sau cùng vì chậm."""

    def __init__(self, goc: Path, mang: bool = True, lay_tom_tat=None):
        k = Path(goc) / "EBM-Dashboards" / "toan_van_oa"
        self.mang, self.tep, self.url, self._nho = mang, {}, {}, {}
        self._tom_tat = lay_tom_tat or (lambda pm: _nap("kiem_so_lieu").lay_tom_tat(pm))
        for p in sorted(k.iterdir()) if k.is_dir() else []:
            m = re.match(r"PMID-(\d+)[_.]", p.name)
            if m and p.suffix in (".xml", ".html", ".pdf", ".txt"):
                self.tep.setdefault(m[1], []).append(p)
        for p in sorted((k / "nguon_chinh_thuc").glob("*.json")) if (k / "nguon_chinh_thuc").is_dir() else []:
            try:
                h = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if p.with_suffix(".txt").is_file():
                for u in {h.get("url"), h.get("url_cuoi")} - {None, ""}:
                    self.url[u] = p.with_suffix(".txt")

    def _doc(self, khoa: str, lay) -> str:
        if khoa not in self._nho:
            self._nho[khoa] = chuan_goc(lay() or "")
        return self._nho[khoa]

    def cac_lop(self, pmid: list, url: str):
        """Sinh dần chữ gốc, lớp rẻ trước: chữ của kho và nguồn cơ quan ⇒ tóm tắt PubMed ⇒ PDF."""
        for p in [t for pm in pmid for t in self.tep.get(pm, []) if t.suffix != ".pdf"] + ([self.url[url]] if url in self.url else []):
            yield p.name, self._doc(str(p), lambda p=p: _chu_tep(p))
        if self.mang:
            for pm in pmid:
                yield "tóm tắt PMID " + pm, self._doc("ab:" + pm, lambda pm=pm: self._tom_tat(pm))
        for p in [t for pm in pmid for t in self.tep.get(pm, []) if t.suffix == ".pdf"]:
            yield p.name, self._doc(str(p), lambda p=p: _chu_tep(p))


def nguon_cua(it: dict, cau: str) -> tuple:
    """(PMID của mục trước, rồi PMID nêu trong câu và tài liệu tham khảo; URL của mục)."""
    chinh = re.findall(r"\d{7,8}", str(it.get("pmid") or ""))
    phu = re.findall(r"PMID:? *(\d{7,8})", "%s %s" % (cau, json.dumps([it.get(k) for k in ("references", "effectText", "gradeSource")], ensure_ascii=False)))
    return list(dict.fromkeys(chinh + phu)), str(it.get("url") or "")


def doi_chieu(cau: str, it: dict, kho: Kho) -> tuple:
    """(các số chưa thấy, chỗ đã đọc). Số gom dần qua các lớp: hiệu số ở tóm tắt, số ca ở bảng toàn văn. Không có chữ gốc nào ⇒ (None, [])."""
    con, doc = None, []
    pmid, url = nguon_cua(it, cau)
    if not so_cua(cau):
        return [], ["câu không có số cốt lõi"]
    for ten, chu in kho.cac_lop(pmid, url):
        if len(chu) < 50:
            continue
        doc.append(ten)
        t = thieu(cau, chu)
        con = t if con is None else [x for x in con if x in t]
        if not con:
            break
    return con, doc


# ───────────────────────────── ghi sổ ─────────────────────────────
def nhap_doc_tay(so: dict, ds: list, ban_ghi: list, ngay: str) -> tuple:
    """(sổ mới, lỗi). Kết quả đọc tay phải nói đọc ở đâu; câu phải là câu đang hiện của đúng mục ở bản hiện hành."""
    theo = {}
    for kk, slug, ma, cau, _it in CS.cau_hien_hanh(ds, so):
        theo.setdefault((slug, ma), []).append((kk, cau))
    moi, loi = dict(so.get("doi_chieu") or {}), []
    for i, b in enumerate(ban_ghi, 1):
        cac = [(kk, c) for kk, c in theo.get((b.get("bang"), b.get("ma")), []) if CS._chuan(c) == CS._chuan(b.get("cau") or "")]
        if not cac:
            loi.append("bản ghi %d: %s %s không có câu này ở bản hiện hành" % (i, b.get("bang"), b.get("ma")))
        elif len(CS._gon(b.get("nguon"))) < NGUON_TOI_THIEU:
            loi.append("bản ghi %d: chưa nói đọc ở nguồn nào" % i)
        else:
            moi[CS.khoa_cau(*cac[0])] = {"ngay": ngay, "kieu": "doc_tay", "nguon": CS._gon(b["nguon"])}
    return (so, loi) if loi else ({**so, "doi_chieu": moi}, [])


def main(argv: list | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description="Đối chiếu từng con số của câu số liệu với bài gốc")
    p.add_argument("--goc", default=str(Path(__file__).resolve().parents[1]))
    p.add_argument("--chay", action="store_true", help="đối chiếu các câu chưa có kết quả")
    p.add_argument("--bang", default="", help="chỉ các bảng có tên chứa chuỗi này")
    p.add_argument("--khong-mang", action="store_true", help="chỉ dùng chữ trong kho, không gọi PubMed")
    p.add_argument("--doc-tay", metavar="TỆP", help="nhập kết quả đọc tay (JSON)")
    p.add_argument("--ghi", action="store_true", help="ghi kết quả vào sổ")
    a = p.parse_args(argv)
    goc = Path(a.goc)
    ds, so = CS._bang_hien_hanh(goc), CS.doc_so(goc)
    if not ds or so is None:
        print("⚪ Không đo được: thiếu bảng hoặc thiếu sổ EBM-Dashboards/%s" % CS.TEN_SO)
        return 3
    ngay, doi = dt.date.today().isoformat(), False
    if a.doc_tay:
        try:
            ban_ghi = json.loads(Path(a.doc_tay).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print("✗ Không đọc được %s: %s" % (a.doc_tay, e))
            return 2
        so, loi = nhap_doc_tay(so, ds, ban_ghi, ngay)
        if loi:
            print("✗ KHÔNG ghi: %d lỗi" % len(loi) + "".join("\n  · " + x for x in loi[:20]))
            return 2
        doi = True
        print("✓ %d kết quả đọc tay hợp lệ" % len(ban_ghi))
    if a.chay:
        kho, moi, khop = Kho(goc, mang=not a.khong_mang), dict(so.get("doi_chieu") or {}), 0
        for kk, slug, ma, cau, it in CS.cho_doi_chieu(ds, so):
            if a.bang not in slug:
                continue
            con, doc = doi_chieu(cau, it, kho)
            if con == []:
                khop += 1
                moi[CS.khoa_cau(kk, cau)] = {"ngay": ngay, "kieu": "may", "nguon": "; ".join(doc)[:200]}
            else:
                print("🟠 %s · %s · %s\n    %s" % (slug, ma, "không có chữ gốc" if con is None else "chưa thấy: " + ", ".join(con), cau))
        so, doi = {**so, "doi_chieu": moi}, doi or khop > 0
        print("Máy khớp đủ %d câu" % khop)
    if doi:
        print("✓ Đã ghi vào %s" % CS.ghi_tep(goc, so).name if a.ghi else "(chạy khô: thêm --ghi để lưu)")
    con = CS.cho_doi_chieu(ds, so)
    print("%s %d câu số liệu đang hiện · %d chưa đối chiếu với bài gốc" % ("🟠" if con else "✓", len(CS.cau_hien_hanh(ds, so)), len(con)))
    return 1 if con else 0


if __name__ == "__main__":
    raise SystemExit(main())
