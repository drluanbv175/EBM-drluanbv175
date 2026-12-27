#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRÍCH DẪN CHUẨN + THÔNG BÁO BIÊN TẬP của mọi hồ sơ nguồn, lấy từ chính bản ghi PubMed (22/12/2026).

VÌ SAO CÓ
=========
Bác sĩ 22/12/2026: «Hãy hoàn thiện Obsidian để những chứng cứ được tốt nhất ở tất cả các mặt từ độ tin cậy,trình bày đúng theo
chuẩn,bố cục». Đo cùng ngày trên 3.396 hồ sơ nguồn của vault: KHÔNG hồ sơ nào có tác giả, tên bài gốc, tạp chí, năm — người đọc chỉ
thấy «PMID n» và tên mục tiếng Việt, không tự đánh giá được nguồn và không chép được trích dẫn vào bài viết. Cũng bản ghi PubMed ấy
mang thông báo biên tập mà hệ chưa trình bày: 238 nguồn đã có ĐÍNH CHÍNH công bố (57 nguồn đang «Áp dụng»), 3 nguồn đã có BẢN CẬP
NHẬT của chính nó (vd tổng quan Cochrane về ngưỡng truyền máu: bản 2021 được cập nhật 10/2025).

LÀM GÌ
======
- Tải bản ghi PubMed (efetch XML, miễn phí, nhóm 200 PMID) ⇒ `state/trich-dan-nguon.json` (NGOÀI git, dữ liệu suy ra được).
- `vancouver(bai)`: một dòng trích dẫn theo khuôn NLM/ICMJE — 6 tác giả rồi «et al.», tên tạp chí viết tắt của NLM, năm;tập(số):trang,
  doi, PMID. Thiếu trường nào thì BỎ trường ấy, không đoán.
- `thong_bao(bai)`: thông báo biên tập PubMed gắn với bài (đính chính · bản cập nhật · quan ngại · rút · đăng lại).
- Nguồn không có bản ghi PubMed (chỉ có DOI) ⇒ vault dùng nguyên văn chuỗi `references` của dashboard. KHÔNG lấy chữ từ EndNote: luật
  KN-01 chỉ cho đọc ngược EndNote để đo trạng thái.

RANH GIỚI
=========
- Chỉ TRÌNH BÀY siêu dữ liệu thư mục; không đổi `decision`/`gradeLevel`, không ghi vào dashboard/EndNote/sổ xác minh.
- Rút bài BẤT ĐỐI XỨNG: thấy `RetractionIn`/`ExpressionOfConcernIn` thì nêu ngay; KHÔNG thấy thì không kết luận gì (việc của
  `so_xac_minh_nguon.py`). «Không có thông báo» ≠ «bài còn nguyên vẹn».
- KHÔNG gọi mạng khi dựng vault: `xuat_obsidian.py` chỉ ĐỌC kho này. Bổ sung kho chạy ngay trước bước ⑩ của `xuat_goi_cap_nhat.py
  --online` (lượt cập nhật vốn đã dùng mạng) hoặc gọi tay; còn thiếu thì hòm việc nhắc (`tu_de_xuat_viec.giac_quan_obsidian`).

Dùng:  python3 tools/trich_dan_nguon.py                 # độ phủ của kho (chỉ đọc, mã 1 = còn thiếu)
       python3 tools/trich_dan_nguon.py --bo-sung       # tải bản ghi còn THIẾU hoặc đã quá hạn, ghi kho
       python3 tools/trich_dan_nguon.py --lam-moi       # tải lại TẤT CẢ (thông báo biên tập mới)
Mã thoát: 0 đủ/đã xong · 1 còn thiếu · 2 không tải được (kho cũ giữ nguyên) · 3 không đo được. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import http.client
import importlib.util
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
SCHEMA = "trich-dan-nguon/1"
TEN_TEP = "trich-dan-nguon.json"
EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
CO_NHOM = 200
SO_LUONG = 2                       # NCBI cho 3 yêu cầu/giây khi không có khoá; 2 luồng, mỗi yêu cầu > 1 giây
HAN_NGAY = 90                      # quá hạn ⇒ `--bo-sung` tải lại (thông báo biên tập có thể đã thêm)
TOI_DA_TAC_GIA = 6                 # khuôn NLM/ICMJE: sáu tác giả đầu rồi «et al.»

# Kiểu công bố của PubMed ⇒ chữ tiếng Việt cho người đọc. Chỉ kiểu nói lên THIẾT KẾ/loại tài liệu; kiểu chỉ nói về tài trợ hay ngôn ngữ
# («Research Support…», «English Abstract», «Journal Article») không giúp đánh giá chứng cứ nên không trình bày.
LOAI = (("Retracted Publication", "Bài đã bị rút"), ("Retraction Notice", "Thông báo rút bài"),
        ("Expression of Concern", "Thông báo quan ngại"), ("Practice Guideline", "Hướng dẫn thực hành"), ("Guideline", "Hướng dẫn"),
        ("Consensus Statement", "Tuyên bố đồng thuận"), ("Consensus Development Conference", "Hội nghị đồng thuận"),
        ("Network Meta-Analysis", "Phân tích gộp mạng"), ("Meta-Analysis", "Phân tích gộp"), ("Systematic Review", "Tổng quan hệ thống"),
        ("Scoping Review", "Tổng quan phạm vi"), ("Randomized Controlled Trial", "Thử nghiệm ngẫu nhiên có đối chứng"),
        ("Equivalence Trial", "Thử nghiệm tương đương/không thua kém"), ("Pragmatic Clinical Trial", "Thử nghiệm thực dụng"),
        ("Adaptive Clinical Trial", "Thử nghiệm thích nghi"), ("Controlled Clinical Trial", "Thử nghiệm lâm sàng có đối chứng"),
        ("Clinical Trial, Phase I", "Pha I"), ("Clinical Trial, Phase II", "Pha II"), ("Clinical Trial, Phase III", "Pha III"),
        ("Clinical Trial, Phase IV", "Pha IV"), ("Clinical Trial Protocol", "Đề cương thử nghiệm (chưa có kết quả)"),
        ("Clinical Trial", "Thử nghiệm lâm sàng"), ("Observational Study", "Nghiên cứu quan sát"),
        ("Validation Study", "Nghiên cứu thẩm định công cụ"), ("Case Reports", "Báo cáo ca"), ("Review", "Bài tổng quan"),
        ("Editorial", "Xã luận"), ("Letter", "Thư gửi toà soạn"), ("Comment", "Bình luận"), ("Preprint", "Bản thảo chưa bình duyệt"),
        ("Published Erratum", "Bản đính chính"))
_LOAI_VI = dict(LOAI)
# kiểu rộng bị kiểu hẹp hơn thay thế (RCT đã là thử nghiệm lâm sàng; tổng quan hệ thống đã là bài tổng quan)
_BI_THAY = {"Clinical Trial": ("Randomized Controlled Trial", "Clinical Trial, Phase I", "Clinical Trial, Phase II",
                               "Clinical Trial, Phase III", "Clinical Trial, Phase IV", "Pragmatic Clinical Trial", "Equivalence Trial",
                               "Controlled Clinical Trial", "Adaptive Clinical Trial", "Clinical Trial Protocol"),
            "Review": ("Systematic Review", "Meta-Analysis", "Network Meta-Analysis", "Practice Guideline", "Guideline",
                       "Consensus Statement", "Scoping Review"),
            "Guideline": ("Practice Guideline",), "Meta-Analysis": ("Network Meta-Analysis",)}

# Quan hệ PubMed (RefType) ⇒ (nhóm, câu tiếng Việt). Nhóm: `rut` đỏ · `moi` có bản mới · `sua` đính chính · `dang_lai`/`la_thong_bao`.
QUAN_HE = {"RetractionIn": ("rut", "PubMed ghi nhận thông báo RÚT bài này"),
           "ExpressionOfConcernIn": ("rut", "PubMed ghi nhận thông báo quan ngại (expression of concern) về bài này"),
           "RetractedandRepublishedIn": ("dang_lai", "Bài đã rút và đăng lại bản sửa"),
           "RetractedandRepublishedFrom": ("dang_lai", "Đây là bản sửa, đăng lại sau khi rút bản trước"),
           "CorrectedandRepublishedIn": ("dang_lai", "Đã sửa và đăng lại bản mới"),
           "CorrectedandRepublishedFrom": ("dang_lai", "Đây là bản sửa, đăng lại thay bản trước"),
           "UpdateIn": ("moi", "Đã có bản cập nhật của chính bài này"),
           "ErratumIn": ("sua", "Đã công bố đính chính"),
           "RetractionOf": ("la_thong_bao", "Bản thân tài liệu này là thông báo rút bài khác")}


def _gon(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def _nguyen(x, mac: int) -> int:
    """Số nguyên dương từ dữ liệu kho; thiếu hoặc sai kiểu ⇒ `mac` (kho sửa tay hỏng một ô không được làm dừng cả lượt dựng vault)."""
    try:
        return int(x) or mac
    except (TypeError, ValueError):
        return mac


_SM = None


def _so_mu():
    global _SM
    if _SM is None:
        sp = importlib.util.spec_from_file_location("_so_mu_tdn", Path(__file__).resolve().parent / "so_mu.py")
        _SM = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(_SM)
    return _SM


def _chu(nut) -> str:
    """Toàn bộ chữ của một nút XML (tên bài có thẻ <i>; <sup> thành ký tự mũ: «¹⁸F-FDG», «10⁹»)."""
    return _gon(_so_mu().chu_xml(nut))


RE_BAN_SOAN = re.compile(r"(?i)(?:writing committee(?: members)?|authors?/task force members?|task force members?|wri?ting group(?: members)?)")


def _ten_tac_gia(s) -> str:
    """Tên tác giả sạch: PubMed gắn «Electronic address: …@…» vào tên tập thể — địa chỉ thư không thuộc tên, và biên quét PII của vault bắt
    nó (đo 22/12/2026: 2 hướng dẫn EASL, SMFM). Dấu chú thích cuối tên cũng bỏ."""
    t = re.sub(r"(?i)[.;,]?\s*electronic address\s*:.*$", "", _gon(s))
    return re.sub(r"\s*\S+@\S+", "", t).rstrip(".*†‡§;, ")


def _tac_gia(cha) -> tuple[list[str], int]:
    """(tối đa 6 tác giả «Họ TĐ», tổng số). Tập thể đứng tên giữ nguyên tên tập thể."""
    ds = []
    for tg in (cha.findall("Author") if cha is not None else []):
        ho = _gon(tg.findtext("LastName"))
        if ho:
            ds.append(_gon("%s %s %s" % (ho, _gon(tg.findtext("Initials")), _gon(tg.findtext("Suffix")))))
        elif _gon(tg.findtext("CollectiveName")):
            ds.append(_ten_tac_gia(tg.findtext("CollectiveName")))
    return ds[:TOI_DA_TAC_GIA], len(ds)


def _nam(nut) -> str:
    if nut is None:
        return ""
    y = _gon(nut.findtext("Year"))
    if y:
        return y
    m = re.search(r"(?:19|20)\d{2}", _gon(nut.findtext("MedlineDate")))
    return m.group(0) if m else ""


def _doi_bai(bai, art) -> str:
    """DOI của CHÍNH bài: `ArticleIdList` nằm ngay dưới PubmedData, rồi ELocationID — KHÔNG quét hậu duệ (danh mục tham khảo cũng mang
    ArticleId, bài học 04/10/2026: 5 mục từng nhận DOI của tài liệu tham khảo)."""
    for x in bai.findall("PubmedData/ArticleIdList/ArticleId"):
        if x.get("IdType") == "doi" and _gon(x.text):
            return _gon(x.text)
    for x in (art.findall("ELocationID") if art is not None else []):
        if x.get("EIdType") == "doi" and x.get("ValidYN", "Y") == "Y" and _gon(x.text):
            return _gon(x.text)
    return ""


RE_SO_BAI = re.compile(r"(?:[eE]|[A-Z]{2})?\d{1,8}")      # số bài báo điện tử («e2018», «CD002042», «858»), không phải PII của nhà xuất bản («S0140-…»)


def _trang(art) -> str:
    """Trang hoặc SỐ BÀI: `MedlinePgn` → `StartPage`–`EndPage` → số bài ở `ELocationID` kiểu «pii» khi bài đã có tập. Đo 22/12/2026: 217 bản
    ghi có tập mà không có `MedlinePgn` (bài chỉ đăng điện tử) ⇒ trích dẫn dừng ở số tập, không tra được bài."""
    t = _gon(art.findtext("Pagination/MedlinePgn"))
    if t:
        return t
    dau, cuoi = _gon(art.findtext("Pagination/StartPage")), _gon(art.findtext("Pagination/EndPage"))
    if dau:
        return "%s-%s" % (dau, cuoi) if cuoi and cuoi != dau else dau
    if not _gon(art.findtext("Journal/JournalIssue/Volume")):
        return ""
    for x in art.findall("ELocationID"):
        if x.get("EIdType") == "pii" and x.get("ValidYN", "Y") == "Y" and RE_SO_BAI.fullmatch(_gon(x.text)):
            return _gon(x.text)
    return ""


def phan_tich_xml(noi_dung: bytes) -> dict[str, dict]:
    """efetch XML ⇒ {PMID: bài}. Đọc cả bài báo (`PubmedArticle`) lẫn sách/hướng dẫn trên NCBI Bookshelf (`PubmedBookArticle` — các hướng
    dẫn WHO nằm ở đây). Hàm thuần; XML hỏng ⇒ ném `ET.ParseError`."""
    goc = ET.fromstring(noi_dung)
    ra: dict[str, dict] = {}
    for bai in goc.findall("PubmedArticle"):
        mc = bai.find("MedlineCitation")
        art = mc.find("Article") if mc is not None else None
        pmid = _gon(mc.findtext("PMID")) if mc is not None else ""
        if not pmid or art is None:
            continue
        ji = art.find("Journal/JournalIssue")
        tg, tong = _tac_gia(art.find("AuthorList"))
        ra[pmid] = {"goc": "pubmed", "tg": tg, "so_tg": tong, "ten": _chu(art.find("ArticleTitle")).rstrip("."),
                    "tc": _gon(mc.findtext("MedlineJournalInfo/MedlineTA")) or _gon(art.findtext("Journal/ISOAbbreviation")),
                    "nam": _nam(ji.find("PubDate") if ji is not None else None) or _nam(art.find("ArticleDate")),
                    "tap": _gon(ji.findtext("Volume")) if ji is not None else "", "so": _gon(ji.findtext("Issue")) if ji is not None else "",
                    "tr": _trang(art), "doi": _doi_bai(bai, art),
                    "loai": [_gon(x.text) for x in art.findall("PublicationTypeList/PublicationType") if _gon(x.text)],
                    "chua_in": _gon(bai.findtext("PubmedData/PublicationStatus")) == "aheadofprint",
                    "bt": [[x.get("RefType"), _gon(x.findtext("RefSource")), _gon(x.findtext("PMID"))]
                           for x in mc.findall("CommentsCorrectionsList/CommentsCorrections") if x.get("RefType") in QUAN_HE]}
    for bai in goc.findall("PubmedBookArticle"):
        bd = bai.find("BookDocument")
        sach = bd.find("Book") if bd is not None else None
        pmid = _gon(bd.findtext("PMID")) if bd is not None else ""
        if not pmid or sach is None:
            continue
        tg, tong = _tac_gia(bd.find("AuthorList"))
        if not tg:
            tg, tong = _tac_gia(sach.find("AuthorList"))
        ra[pmid] = {"goc": "pubmed", "sach": True, "tg": tg, "so_tg": tong,
                    "ten": (_chu(bd.find("ArticleTitle")) or _chu(sach.find("BookTitle"))).rstrip("."),
                    "nxb": _gon(sach.findtext("Publisher/PublisherName")), "noi": _gon(sach.findtext("Publisher/PublisherLocation")),
                    "nam": _nam(sach.find("PubDate")), "tc": "", "tap": "", "so": "", "tr": "", "doi": "", "loai": [
                        _gon(x.text) for x in bd.findall("PublicationType") if _gon(x.text)], "chua_in": False, "bt": []}
    return ra


def vancouver(b: dict | None, pmid: str = "", doi: str = "") -> str:
    """Một dòng trích dẫn kiểu Vancouver theo khuôn NLM/ICMJE; thiếu tên bài ⇒ "" (không dựng trích dẫn rỗng)."""
    if not b or not _gon(b.get("ten")):
        return ""
    doi = _gon(b.get("doi")) or _gon(doi)
    tg = [x for x in map(_ten_tac_gia, b.get("tg") or []) if x][:TOI_DA_TAC_GIA]
    ra = []
    if tg:
        ra.append(", ".join(tg) + (", et al." if _nguyen(b.get("so_tg"), len(tg)) > len(tg) else "."))
    ten = _gon(b["ten"])
    ra.append(ten + ("" if ten[-1] in ".?!" else "."))
    if b.get("sach"):
        nxb = _gon(b.get("nxb"))
        noi = _gon(b.get("noi"))
        dau = ("%s: %s" % (noi, nxb)) if (noi and nxb) else (nxb or noi)
        duoi = "; ".join(x for x in (dau, _gon(b.get("nam"))) if x)
        if duoi:
            ra.append(duoi + ".")
    else:
        if _gon(b.get("tc")):
            ra.append(_gon(b["tc"]).rstrip(".") + ".")
        vt = _gon(b.get("nam"))
        if _gon(b.get("tap")):
            vt += (";" if vt else "") + _gon(b["tap"])
        if _gon(b.get("so")):
            vt += "(%s)" % _gon(b["so"])
        if _gon(b.get("tr")):
            vt += ":" + _gon(b["tr"])
        if vt:
            ra.append(vt + ".")
        if b.get("chua_in"):
            ra.append("[Epub ahead of print].")
    if doi:
        ra.append("doi: %s." % doi)
    if pmid:
        ra.append("PMID: %s." % pmid)
    return " ".join(ra)


def ngan(b: dict | None) -> str:
    """«Löwe B và cs., 2024» — tên gọi ngắn để tìm nhanh theo tác giả và năm; thiếu tác giả hoặc năm ⇒ ""."""
    if not b or not b.get("tg") or not _gon(b.get("nam")):
        return ""
    tg = [x for x in map(_ten_tac_gia, b["tg"]) if x]
    tg = [x for x in tg if not RE_BAN_SOAN.fullmatch(x)] or tg      # «Writing Committee Members» không phân biệt được hướng dẫn nào
    if not tg:
        return ""
    return "%s%s, %s" % (tg[0], " và cs." if _nguyen(b.get("so_tg"), 1) > 1 else "", _gon(b["nam"]))


def loai_vi(b: dict | None) -> list[str]:
    """Kiểu công bố PubMed bằng tiếng Việt, bỏ kiểu rộng khi đã có kiểu hẹp. Không có kiểu nói lên thiết kế ⇒ []."""
    co = set((b or {}).get("loai") or [])
    return [vi for en, vi in LOAI if en in co and not (set(_BI_THAY.get(en, ())) & co)]


def thong_bao(b: dict | None) -> dict[str, list[dict]]:
    """{nhóm: [{cau, nguon, pmid}]} — thông báo biên tập của PubMed gắn với bài; quan hệ lạ bỏ qua."""
    ra: dict[str, list[dict]] = {}
    for x in (b or {}).get("bt") or []:
        if not isinstance(x, (list, tuple)) or len(x) != 3 or x[0] not in QUAN_HE:
            continue
        nhom, cau = QUAN_HE[x[0]]
        ra.setdefault(nhom, []).append({"cau": cau, "nguon": _gon(x[1]), "pmid": _gon(x[2])})
    return ra


# ───────────────────────────── kho ─────────────────────────────
def duong_kho(goc: Path | None = None) -> Path:
    return Path(goc or REPO) / "state" / TEN_TEP


def _chuan_bai(b: dict) -> dict:
    """Bản ghi với các trường danh sách đúng kiểu: một ô hỏng (null, chữ thay danh sách) chỉ mất ô đó, không làm dừng cả lượt dựng vault."""
    ra = dict(b)
    for k in ("tg", "loai"):
        if k in ra:
            ra[k] = [str(x) for x in ra[k] if isinstance(x, (str, int, float))] if isinstance(ra[k], (list, tuple)) else []
    if "bt" in ra:
        ra["bt"] = [[_gon(y) for y in x] for x in ra["bt"] if isinstance(x, (list, tuple)) and len(x) == 3] if isinstance(ra["bt"], (list, tuple)) else []
    return ra


def kho_hong(goc: Path | None = None, cho_giay: tuple = (1, 3)) -> bool:
    """Kho CÓ trên đĩa mà không đọc được (OneDrive chưa tải xong, JSON dở dang, sai khuôn) — khác hẳn «chưa có kho»: ghi đè lên nó là mất
    các bản ghi đang có. Thử đọc lại vài lần trước khi kết luận."""
    if not duong_kho(goc).exists():
        return False
    for cho in (0,) + tuple(cho_giay):
        time.sleep(cho)
        if doc_kho(goc) is not None:
            return False
    return True


def doc_kho(goc: Path | None = None) -> dict[str, dict] | None:
    """{PMID: bài}; chưa có/hỏng/sai khuôn ⇒ None («không đo được», KHÔNG phải «không bài nào có trích dẫn»)."""
    try:
        d = json.loads(duong_kho(goc).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict) or d.get("schema") != SCHEMA or not isinstance(d.get("bai"), dict):
        return None
    return {str(k): _chuan_bai(v) for k, v in d["bai"].items() if isinstance(v, dict)}


def ghi_kho(bai: dict[str, dict], goc: Path | None = None) -> None:
    p = duong_kho(goc)
    p.parent.mkdir(parents=True, exist_ok=True)
    tam = p.with_name(p.name + ".tam-%d" % os.getpid())
    tam.write_text(json.dumps({"schema": SCHEMA, "bai": bai}, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
                   encoding="utf-8", newline="\n")
    os.replace(tam, p)


def can_tai(pmids, kho: dict | None, hom_nay: dt.date, tat_ca: bool = False) -> list[str]:
    """PMID chưa có trong kho, hoặc bản ghi đã quá `HAN_NGAY` ngày (thông báo biên tập có thể đã thêm)."""
    ra = []
    for p in sorted({str(x) for x in pmids if re.fullmatch(r"\d{1,9}", str(x))}):
        b = (kho or {}).get(p)
        try:
            cu = b is None or (hom_nay - dt.date.fromisoformat(str(b.get("luc")))).days >= HAN_NGAY
        except ValueError:
            cu = True
        if tat_ca or cu:
            ra.append(p)
    return ra


def _tai_nhom(nhom: list[str]) -> bytes:
    du_lieu = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(nhom), "retmode": "xml"}).encode()
    loi: Exception | None = None
    for lan in range(3):
        try:
            yc = urllib.request.Request(EFETCH, data=du_lieu, headers={"User-Agent": "ebm-trich-dan-nguon/1.0"})
            with urllib.request.urlopen(yc, timeout=60) as r:
                return r.read()
        except (OSError, ValueError, http.client.HTTPException) as e:      # IncompleteRead là HTTPException, không phải OSError
            loi = e
            time.sleep(2 * (lan + 1))
    raise OSError("không tải được nhóm %s…: %s" % (nhom[0], str(loi)[:100]))


def tai(pmids: list[str], hom_nay: dt.date, tai_nhom=_tai_nhom) -> tuple[dict[str, dict], list[str]]:
    """Tải các PMID. Trả ({PMID: bài}, [lỗi từng nhóm]); nhóm lỗi KHÔNG làm mất nhóm khác. Bài PubMed không trả ⇒ không có trong kết quả."""
    cac = [pmids[i:i + CO_NHOM] for i in range(0, len(pmids), CO_NHOM)]
    ra: dict[str, dict] = {}
    loi: list[str] = []

    def mot(nhom):
        try:
            return phan_tich_xml(tai_nhom(nhom)), ""
        except (OSError, ET.ParseError, http.client.HTTPException) as e:
            return {}, (str(e) or type(e).__name__)[:160]

    with cf.ThreadPoolExecutor(SO_LUONG) as ex:
        for nhom, (kq, l) in zip(cac, ex.map(mot, cac)):
            if l:
                loi.append(l)
            for p in nhom:                      # chỉ nhận đúng PMID đã hỏi
                if p in kq:
                    ra[p] = dict(kq[p], luc=hom_nay.isoformat())
    return ra, loi


# ───────────────────────────── CLI ─────────────────────────────
def _xuat_obsidian():
    X = sys.modules.get("_x_tdn")
    if X is None:
        sp = importlib.util.spec_from_file_location("_x_tdn", str(Path(__file__).with_name("xuat_obsidian.py")))
        X = importlib.util.module_from_spec(sp)
        sys.modules["_x_tdn"] = X
        sp.loader.exec_module(X)
    return X


def goc_kho(chi_dinh: str | None = None) -> Path:
    """Thư mục chứa `state/` — CÙNG luật với bộ dựng vault (`xuat_obsidian.goc_du_lieu`): chạy từ worktree vẫn ghi kho ở cây chính, đúng
    nơi bộ dựng đọc."""
    return Path(chi_dinh) if chi_dinh else Path(_xuat_obsidian().goc_du_lieu(None))


def pmid_cua_vault() -> list[str] | None:
    """PMID của mọi hồ sơ nguồn theo manifest vault; vault chưa có ⇒ None."""
    X = _xuat_obsidian()
    mf = X.doc_manifest(X.vault_mac_dinh())
    if not mf:
        return None
    tien_to = X.THU_MUC_BANG_CHUNG + "/PMID "
    return sorted(k[len(tien_to):-3] for k in (mf.get("tep") or {}) if k.startswith(tien_to))


def pmid_cua_dashboard(cac_tep) -> list[str]:
    """PMID nguồn chính của các dashboard vừa dựng (chưa có trong manifest vault). Tệp không đọc được ⇒ bỏ qua tệp đó."""
    X = _xuat_obsidian()
    ra = set()
    for t in cac_tep:
        data, _loi = X.doc_dashboard(Path(t))
        for it in (data.get("items") or []) if isinstance(data, dict) else []:
            p = X.dinh_danh_muc(it)[0]
            if p:
                ra.add(p)
    return sorted(ra)


def bo_sung(pmids, goc: Path | None = None, hom_nay: dt.date | None = None, tat_ca: bool = False, tai_nhom=_tai_nhom) -> dict:
    """Bổ sung kho cho `pmids`. Trả {can, them, con_thieu, loi, hong}. Không tải được gì ⇒ KHÔNG chạm kho cũ. Kho có mà không đọc được
    (`hong`) ⇒ không ghi: bổ sung vào kho hỏng là thay hàng nghìn bản ghi bằng vài bản mới; chỉ `tat_ca` (tải lại TẤT CẢ) tải đủ không
    lỗi mới được dựng lại."""
    hom_nay = hom_nay or dt.date.today()
    hong = kho_hong(goc)
    if hong and not tat_ca:
        return {"can": 0, "them": 0, "con_thieu": sorted({str(p) for p in pmids}), "loi": [], "hong": True}
    kho = doc_kho(goc)
    can = can_tai(pmids, kho, hom_nay, tat_ca)
    moi, loi = tai(can, hom_nay, tai_nhom) if can else ({}, [])
    ghi = bool(moi) and not (hong and loi)
    if ghi:
        ghi_kho({**(kho or {}), **moi}, goc)
    co = set(kho or {}) | set(moi if ghi else ())
    return {"can": len(can), "them": len(moi) if ghi else 0, "con_thieu": sorted({str(p) for p in pmids} - co), "loi": loi,
            "hong": hong and not ghi}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Trích dẫn chuẩn + thông báo biên tập PubMed của mọi hồ sơ nguồn")
    ap.add_argument("--bo-sung", action="store_true", help="tải bản ghi còn thiếu/quá hạn rồi ghi kho state/")
    ap.add_argument("--lam-moi", action="store_true", help="tải lại tất cả")
    ap.add_argument("--dashboard", action="append", default=[], metavar="TỆP", help="kèm PMID của dashboard vừa dựng, chưa có trong vault")
    ap.add_argument("--goc", default=None, help="thư mục gốc chứa state/ (mặc định: như xuat_obsidian — cây chính)")
    a = ap.parse_args(argv)
    goc = goc_kho(a.goc)
    pmids = pmid_cua_vault()
    if a.dashboard:
        pmids = sorted(set(pmids or []) | set(pmid_cua_dashboard(a.dashboard)))
    if pmids is None:
        print("⚪ Chưa có vault (manifest) — không biết cần trích dẫn cho nguồn nào")
        return 3
    if a.bo_sung or a.lam_moi:
        kq = bo_sung(pmids, goc, tat_ca=a.lam_moi)
        if kq["hong"]:
            print("⚪ Kho %s có mà không đọc được (OneDrive chưa tải xong hoặc tệp hỏng) — KHÔNG ghi đè. Chờ tải xong rồi chạy lại; tệp hỏng "
                  "thật thì dựng lại bằng --lam-moi." % duong_kho(goc), file=sys.stderr)
            for x in kq["loi"][:3]:
                print("  ✗ %s" % x, file=sys.stderr)
            return 3
        print("Trích dẫn nguồn: cần tải %d · đã tải %d · còn thiếu %d%s" % (
            kq["can"], kq["them"], len(kq["con_thieu"]), (" (%s)" % ", ".join(kq["con_thieu"][:8])) if kq["con_thieu"] else ""))
        for x in kq["loi"][:3]:
            print("  ✗ %s" % x)
        if kq["loi"]:
            return 2
    kho = doc_kho(goc)
    if kho is None:
        print("⚪ Chưa có kho trích dẫn — chạy --bo-sung")
        return 1
    thieu = [p for p in pmids if p not in kho]
    dem = {n: sum(1 for p in pmids if n in thong_bao(kho.get(p))) for n in ("rut", "moi", "sua", "dang_lai", "la_thong_bao")}
    print("Kho trích dẫn: %d/%d hồ sơ PMID có bản ghi PubMed · thông báo biên tập: %d rút/quan ngại · %d có bản cập nhật · %d có đính "
          "chính. Cần bác sĩ kiểm chứng." % (len(pmids) - len(thieu), len(pmids), dem["rut"], dem["moi"], dem["sua"]))
    return 1 if thieu else 0


if __name__ == "__main__":
    raise SystemExit(main())
