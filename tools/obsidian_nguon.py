#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LỚP «NGUỒN» của vault Obsidian: trích dẫn chuẩn, bản mới hơn, đính chính, thẩm định phương pháp (22/12/2026).

Bác sĩ 22/12/2026: «Hãy hoàn thiện Obsidian để những chứng cứ được tốt nhất ở tất cả các mặt từ độ tin cậy,trình bày đúng theo
chuẩn,bố cục». Đo cùng ngày trên vault thật (3.396 hồ sơ nguồn, 176 hồ sơ vấn đề, 5.301 khuyến cáo hiện hành):
  - 3.396/3.396 hồ sơ nguồn có tiêu đề là mã «PMID n», không có tác giả, tên bài, tạp chí, năm;
  - 34 khuyến cáo (21 «Áp dụng ngay») dựa vào tài liệu ĐÃ CÓ bản mới hơn mà vault không nói (ADA 2026 → 2027, Cochrane, AHS);
  - 57 nguồn đang «Áp dụng» đã có đính chính công bố, vault không nói;
  - 1.506 khuyến cáo đã có kết luận thẩm định (AMSTAR-2, RoB 2, ROBINS-I, AGREE II) trong dashboard, không hiện ở trang nào.

HÀM THUẦN, TẤT ĐỊNH, KHÔNG gọi mạng: đọc kho `state/trich-dan-nguon.json` (`tools/trich_dan_nguon.py`) và sổ ấn bản
`data/huong-dan-ban-ke-nhiem.json` (`tools/ban_ke_nhiem.py`). Thiếu kho ⇒ lớp trả rỗng, trang giữ bố cục cũ.

RANH GIỚI: chỉ TRÌNH BÀY và ĐẶT CẠNH. Không đổi `decision`/`gradeLevel`; bản mới hơn chưa được hệ đọc nên không nói khuyến cáo sai
hay đúng. Rút bài BẤT ĐỐI XỨNG: PubMed ghi rút/quan ngại thì nêu ngay; không ghi thì KHÔNG kết luận gì.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path


def _nap(ten: str, tep: str):
    if ten in sys.modules:
        return sys.modules[ten]
    sp = importlib.util.spec_from_file_location(ten, str(Path(__file__).with_name(tep)))
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


TDN = _nap("trich_dan_nguon_obs", "trich_dan_nguon.py")
BKN = _nap("ban_ke_nhiem_obs", "ban_ke_nhiem.py")
SM = _nap("so_mu_obs", "so_mu.py")                 # «18F-FDG» trong tên bài ⇒ «¹⁸F-FDG»

TEN_TRANG = "Nguồn cần đọc lại"
TEN_THANG = "Viết tắt và thang phân hạng"
TEN_SO_DA_XET = "vuot-qua-da-xet.json"            # sổ bác sĩ đã xét nguồn mới hơn (chỉ `ghi_vuot_qua_da_xet.py` ghi)
# Bốn kết luận ĐÓNG của sổ, viết bằng lời; `can_cap_nhat` = còn mở. Không in lời bác sĩ, chỉ in kết luận và ngày.
KET_LUAN_XET = {"da_so_giu": "đã so với nguồn mới hơn, giữ khuyến cáo", "chinh_nguon": "nguồn mới tìm thấy chính là nguồn này",
                "lac_chu_de": "nguồn mới tìm thấy lạc chủ đề", "da_cap_nhat": "đã cập nhật khuyến cáo theo nguồn mới",
                "can_cap_nhat": "cần cập nhật khuyến cáo"}
SO_TEN_MUC = 6                 # số tên mục hiện hành liệt kê ở đầu hồ sơ nguồn (còn lại nằm ở bảng bên dưới)
LUU_Y_BAN_MOI = "Hệ chưa đọc bản mới và không tự đổi khuyến cáo; bác sĩ đối chiếu trước khi áp dụng."
LUU_Y_CO_HO_SO = "Bản mới đã có hồ sơ trong kho. Hệ không tự đổi khuyến cáo; bác sĩ đối chiếu hai bản trước khi áp dụng."
LUU_Y_PUBMED = "Kiểm xem bản cập nhật có đụng tới nội dung này không"      # `UpdateIn` nối hai BÀI, không nói phần nào của bài cũ bị thay


# ───────────────────────────── kho ─────────────────────────────
@dataclass
class LopNguon:
    """Kho trích dẫn + bảng bản kế nhiệm đã nạp. `kho` None = KHÔNG ĐO ĐƯỢC (khác «không có gì»)."""
    kho: dict | None = None
    bang: dict = field(default_factory=dict)
    theo_doi: dict = field(default_factory=dict)      # DOI (chữ thường) ⇒ PMID, để nhận ra hồ sơ chỉ ghi DOI
    da_xet: dict = field(default_factory=dict)        # PMID ⇒ {ket_luan, ngay} của sổ bác sĩ đã xét nguồn mới hơn
    co_so: bool = True                                # sổ ấn bản đọc được; False ⇒ chỉ còn biết quan hệ `UpdateIn` của PubMed

    def __post_init__(self):
        if self.kho and not self.theo_doi:
            self.theo_doi = {str(b["doi"]).lower(): p for p, b in sorted(self.kho.items()) if b.get("doi")}

    def pmid_cua(self, pmid: str, doi: str) -> str:
        return pmid or self.theo_doi.get(str(doi or "").lower(), "")

    def bai(self, pmid: str, doi: str = "") -> dict | None:
        return (self.kho or {}).get(self.pmid_cua(pmid, doi))

    def trich_dan(self, pmid: str, doi: str = "") -> str:
        return TDN.vancouver(self.bai(pmid, doi), self.pmid_cua(pmid, doi), doi)

    def thong_bao(self, pmid: str, doi: str = "") -> dict:
        return TDN.thong_bao(self.bai(pmid, doi))

    def ban_moi(self, pmid: str, doi: str = "", nguon: str = "") -> list[dict]:
        """Bản mới của CHÍNH tài liệu (đầu hồ sơ nguồn)."""
        return BKN.tra(self.bang, self.kho, self.pmid_cua(pmid, doi), doi, nguon)

    def ban_moi_muc(self, it: dict, pmid: str, doi: str = "") -> list[dict]:
        """Bản mới liên quan MỘT khuyến cáo: nguồn chính, hướng dẫn mà nguồn trình bày, tài liệu phụ; kèm ngày dashboard đã đối chiếu."""
        return BKN.tra_muc(self.bang, self.kho, it, self.pmid_cua(pmid, doi), doi)


def doc_da_xet(goc: Path) -> dict:
    """{pmid: {ket_luan, ngay}} từ sổ bác sĩ đã xét; thiếu/hỏng ⇒ {} (trang không nói gì — không suy ra «chưa xét»)."""
    try:
        d = json.loads((Path(goc) / "EBM-Dashboards" / TEN_SO_DA_XET).read_text(encoding="utf-8"))
        return {str(p): {"ket_luan": str(r.get("ket_luan") or ""), "ngay": str(r.get("ngay") or "")}
                for p, r in (d.get("muc") or {}).items() if isinstance(r, dict) and r.get("ket_luan") in KET_LUAN_XET}
    except (OSError, ValueError, AttributeError):
        return {}


def nap(goc: Path) -> LopNguon:
    """Nạp lớp nguồn; kho thiếu/hỏng ⇒ `kho` None; sổ ấn bản thiếu/hỏng ⇒ `co_so` False (chỉ còn quan hệ `UpdateIn` của PubMed, và trang
    «Nguồn cần đọc lại» nói rõ là chưa đo được)."""
    so = BKN.doc_so()
    return LopNguon(kho=TDN.doc_kho(Path(goc)), bang=BKN.lap_bang(so), da_xet=doc_da_xet(Path(goc)), co_so=so is not None)


def van_tay(ln: LopNguon | None) -> str:
    """Vân tay NỘI DUNG (không kể ngày tải `luc`): tải lại mà PubMed không đổi gì thì vault không phải ghi lại. "" = không đo được."""
    if ln is None or ln.kho is None:
        return ""
    gon = {p: {k: v for k, v in b.items() if k != "luc"} for p, b in ln.kho.items()}
    van = json.dumps([gon, ln.bang, ln.da_xet], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(van.encode("utf-8")).hexdigest()[:16]


# ───────────────────────────── tiện ích chữ ─────────────────────────────
def _o(s) -> str:
    """Chữ DỮ LIỆU trên MỘT dòng Markdown: NFC, gộp khoảng trắng, không làm vỡ `[[ ]]`, dấu «*» đơn không thành in nghiêng (tên alen
    «HLA-B*58:01»). Không dùng cho chữ đã có định dạng Markdown của hệ."""
    t = re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s if s is not None else ""))).strip()
    return re.sub(r"(?<![\\*])\*(?!\*)", r"\\*", t.replace("[[", "[\\[").replace("]]", "]\\]"))


def _ngay(s) -> str:
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(s or ""))
    return "%s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else str(s or "")


def _o_bang(s) -> str:
    return _o(s).replace("|", "\\|")


def url_pubmed(pmid: str) -> str:
    return "https://pubmed.ncbi.nlm.nih.gov/%s/" % pmid


def url_doi(doi: str) -> str:
    from urllib.parse import quote
    return "https://doi.org/" + quote(str(doi).strip(), safe="/")


def lien_ngoai(pmid: str, doi: str = "", url: str = "") -> str:
    """Một liên kết bấm được tới bản gốc: PubMed trước, không có thì DOI, rồi trang của tổ chức ban hành; không có gì ⇒ ""."""
    if pmid:
        return "[PMID %s](%s)" % (pmid, url_pubmed(pmid))
    if doi:
        return "[DOI %s](%s)" % (_o(doi).replace("[", "\\[").replace("]", "\\]"), url_doi(doi))
    return "[%s](%s)" % (re.sub(r"^https?://([^/]+).*$", r"\1", url), url) if url else ""


# ───────────────────────────── đầu hồ sơ nguồn ─────────────────────────────
def ten_hien_hub(ten: str, b: dict | None) -> str:
    """Chữ hiển thị của liên kết tới một hồ sơ nguồn: «Pitt B và cs., 2014 (PMID 24716680)»; không có bản ghi ⇒ tên tệp."""
    n = TDN.ngan(b)
    return "%s (%s)" % (n, ten) if n else ten


def truong_hub(b: dict | None, co_moi: bool, co_sua: bool) -> dict:
    """Thuộc tính thêm vào hồ sơ nguồn (Bases, Mở nhanh, tìm kiếm)."""
    ra: dict = {}
    if b and TDN._gon(b.get("ten")):
        n = TDN.ngan(b)
        # CHỈ bí danh ngắn «Pitt B và cs., 2014»: đưa cả tên bài vào thì «Mở nhanh» khớp mờ hồ sơ nguồn lên trước trang bệnh (mô phỏng
        # 22/12/2026 trên 81 từ khoá). Tên bài đầy đủ nằm ở `ten_goc` và ở tiêu đề trang ⇒ tìm toàn vault vẫn ra.
        ra["aliases"] = [n] if n else []
        ra["ten_goc"] = SM.chuan_ky_hieu(TDN._gon(b["ten"])).rstrip(".")
        if n:
            ra["tac_gia_nam"] = n
        if re.fullmatch(r"\d{4}", str(b.get("nam") or "")):
            ra["nam_cong_bo"] = int(b["nam"])
        if TDN._gon(b.get("tc")):
            ra["tap_chi"] = TDN._gon(b["tc"])
        loai = TDN.loai_vi(b)
        if loai:
            ra["loai_cong_bo"] = loai
    ra["co_ban_moi"] = bool(co_moi)
    ra["co_dinh_chinh"] = bool(co_sua)
    return ra


def dau_hub(ten: str, pmid: str, doi: str, b: dict | None, trich_dan: str, ten_muc: list[str], trich_dan_dashboard: str = "",
            quan_the: str = "", thiet_ke: str = "", con_dung: bool = True, da_xet: dict | None = None) -> list[str]:
    """Tiêu đề + trích dẫn + liên kết + «hệ dùng nguồn này để nói gì» của một hồ sơ nguồn.

    Có bản ghi PubMed ⇒ tiêu đề là TÊN BÀI GỐC, dưới là dòng trích dẫn NLM/ICMJE. Không có ⇒ giữ mã làm tiêu đề, trích dẫn lấy nguyên
    văn chuỗi `references` của dashboard. `ten_muc`: tên các mục HIỆN HÀNH (rỗng ⇒ tên của bản cũ, caller đã chọn)."""
    goc = _o((b or {}).get("ten"))
    L = ["# %s" % (goc or ten)]
    if trich_dan:
        L += ["", "**Trích dẫn:** %s" % _o(trich_dan)]
    elif trich_dan_dashboard:
        L += ["", "**Trích dẫn (dashboard ghi):** %s" % _o(trich_dan_dashboard)]
    lk = (["[PubMed](%s)" % url_pubmed(pmid)] if pmid else []) + (["[DOI](%s)" % url_doi(doi)] if doi else [])
    if lk:
        L += ["", " · ".join(lk)]
    loai = TDN.loai_vi(b)
    if re.sub(r"\s*\([^()]*\)", "", thiet_ke).strip().casefold() in {x.casefold() for x in loai}:
        thiet_ke = ""                                  # dashboard ghi đúng như PubMed ⇒ không in hai lần
    if loai or thiet_ke:
        L += ["", " · ".join(["**Loại tài liệu (PubMed):** " + ", ".join(loai)] * bool(loai)
                             + ["**Loại bằng chứng (dashboard ghi):** " + _o(thiet_ke)] * bool(thiet_ke))]
    if quan_the:
        L += ["", "**Người được nghiên cứu hoặc đối tượng áp dụng:** " + _o(quan_the)]
    if da_xet:
        L += ["", "**Nguồn mới hơn:** bác sĩ đã xét ngày %s — %s." % (_ngay(da_xet.get("ngay")), KET_LUAN_XET[da_xet["ket_luan"]])]
    ds = [_o(x) for x in dict.fromkeys(ten_muc) if _o(x)]
    nhan = "Kho dùng nguồn này để nói" if con_dung else "Bản cũ từng dùng nguồn này để nói"
    if len(ds) == 1:
        L += ["", "**%s:** %s" % (nhan, ds[0])]
    elif ds:
        L += ["", "**%s:**" % nhan, ""] + ["- %s" % x for x in ds[:SO_TEN_MUC]]
        if len(ds) > SO_TEN_MUC:
            L.append("- … và %d ý khác ở bảng bên dưới." % (len(ds) - SO_TEN_MUC))
    return L + [""]


def _dong_ban_moi(x: dict, ho_so=None) -> str:
    lk = lien_ngoai(x.get("pmid", ""), x.get("doi", ""), x.get("url", ""))
    hs = ho_so(x.get("pmid", ""), x.get("doi", "")) if ho_so else ""
    ten = _o(x.get("nhan"))
    if x.get("goc") == "pubmed":
        chu = ". ".join(t for t in (_o(x.get("ten")), _o(x.get("trich_dan"))) if t)
        ten += (": " + chu) if chu else ""
    ra = ten + ((" — " + lk) if lk else "") + ((" · trong kho: [[%s]]" % hs) if hs else "")
    if x.get("da_doi_chieu"):
        return ra.rstrip(".") + ". Dashboard đã đối chiếu ngày %s, xem hàng «Đối chiếu và lịch sử thẩm định»" % x["da_doi_chieu"]
    return ra.rstrip(".") + ((". " + LUU_Y_PUBMED) if x.get("goc") == "pubmed" else "")


def dong_bang(xs: list[dict], ho_so=None) -> tuple:
    """Các dòng «bản mới hơn» đặt trong MỘT ô bảng (đã thoát «|»)."""
    return tuple(_dong_ban_moi(x, ho_so).replace("|", "\\|") for x in xs)


def dong_thong_bao(tb: dict) -> tuple:
    """Thông báo của PubMed mà khuyến cáo phải nêu cạnh tình trạng rút bài: nguồn là bản sửa đăng lại, hoặc chính nguồn là thông báo rút bài
    khác. Tín hiệu rút/quan ngại đi đường `NguonRut` (cùng mã với sổ xác minh) nên không nằm ở đây."""
    return tuple("%s: %s%s" % (x["cau"], _o_bang(x["nguon"]), (" — " + lien_ngoai(x["pmid"])) if x["pmid"] else "")
                 for n in ("dang_lai", "la_thong_bao") for x in tb.get(n) or [])


def dong_dinh_chinh(tb: dict) -> tuple:
    return tuple((_o_bang(x["nguon"]) + ((" — " + lien_ngoai(x["pmid"])) if x["pmid"] else "")) for x in tb.get("sua") or [])


def khung_hub(tb: dict, moi: list[dict], rut_ma: str, ma_rut_da_neu: tuple = (), ho_so=None) -> list[str]:
    """Các khung cảnh báo của PubMed ở đầu hồ sơ nguồn: rút/quan ngại mà sổ xác minh CHƯA nêu · tài liệu là thông báo rút bài · bản
    mới hơn · rút và đăng lại · đính chính. Không có thông báo ⇒ [] (không nói «bài còn nguyên vẹn»)."""
    L: list[str] = []
    if tb.get("rut") and rut_ma not in ma_rut_da_neu:
        L += ["> [!danger] PubMed ghi nhận thông báo rút bài hoặc quan ngại"]
        L += ["> - %s: %s%s" % (x["cau"], _o(x["nguon"]), (" — " + lien_ngoai(x["pmid"])) if x["pmid"] else "") for x in tb["rut"]]
        L += ["> ", "> Sổ xác minh nguồn chưa ghi tín hiệu này. Không dùng làm căn cứ cho tới khi bác sĩ đọc thông báo.", ""]
    if tb.get("la_thong_bao"):
        L += ["> [!warning] Tài liệu này là thông báo rút bài"]
        L += ["> - Bài bị rút: %s%s" % (_o(x["nguon"]), (" — " + lien_ngoai(x["pmid"])) if x["pmid"] else "") for x in tb["la_thong_bao"]]
        L += ["> ", "> Đây không phải nghiên cứu gốc; chỉ dùng để nói rằng bài kia đã bị rút.", ""]
    if moi:
        L += ["> [!warning] Đã có bản mới hơn của tài liệu này"]
        L += ["> - %s" % _dong_ban_moi(x, ho_so) for x in moi]
        L += ["> ", "> " + (LUU_Y_CO_HO_SO if ho_so and all(ho_so(x.get("pmid", ""), x.get("doi", "")) for x in moi) else LUU_Y_BAN_MOI), ""]
    if tb.get("dang_lai") and rut_ma not in ma_rut_da_neu:
        L += ["> [!info] " + ("Rút và đăng lại bản sửa" if any("rút" in x["cau"].casefold() for x in tb["dang_lai"]) else "Đã sửa và đăng lại")]
        L += ["> - %s: %s%s" % (x["cau"], _o(x["nguon"]), (" — " + lien_ngoai(x["pmid"])) if x["pmid"] else "") for x in tb["dang_lai"]]
        L += ["> ", "> Số liệu phải lấy từ bản đã sửa.", ""]
    if tb.get("sua"):
        L += ["> [!info] Đã có đính chính công bố (%d)" % len(tb["sua"])]
        L += ["> - %s%s" % (_o(x["nguon"]), (" — " + lien_ngoai(x["pmid"])) if x["pmid"] else "") for x in tb["sua"]]
        L += ["> ", "> Đối chiếu số liệu đang dùng với bản đính chính.", ""]
    return L


# ───────────────────────────── thẩm định phương pháp ─────────────────────────────
_XAU = (("amstar", re.compile(r"(?i)rất thấp")), ("rob 2", re.compile(r"(?i)nguy cơ cao")),
        ("robins", re.compile(r"(?i)nguy cơ (?:nghiêm trọng|nguy kịch)")))


def tham_dinh(it: dict) -> dict | None:
    """{cong_cu, ket_luan, nguoi, xau} từ `critical_appraisal` của mục; không có công cụ hoặc kết luận ⇒ None (không suy ra)."""
    ca = it.get("critical_appraisal") if isinstance(it, dict) else None
    if not isinstance(ca, dict) or not _o(ca.get("cong_cu")) or not _o(ca.get("ket_luan")):
        return None
    kl = ca["ket_luan"]
    kl = "; ".join(str(x) for x in kl if str(x or "").strip()) if isinstance(kl, (list, tuple)) else kl
    cc, kl, ng, ngay = _o(ca["cong_cu"]), _o(kl), _o(ca.get("nguoi_danh_gia")), _o(ca.get("ngay"))
    if not kl:
        return None
    if re.search(r"(?i)chưa qua người kiểm", ng):
        ng = "Máy đề xuất%s, chưa qua người kiểm" % ((" ngày " + ngay) if ngay else "")
    elif ng:
        ng = "Người đánh giá: %s%s" % (ng, (" (%s)" % ngay) if ngay else "")
    khac = []
    for x in ca.get("dat_canh") or []:
        if isinstance(x, dict) and _o(x.get("ket_luan")):
            khac.append("%s%s" % (_o(x["ket_luan"]), (", ngày " + _o(x.get("ngay"))) if _o(x.get("ngay")) else ""))
    return {"cong_cu": cc, "ket_luan": kl, "nguoi": ng or "Dashboard không ghi người đánh giá", "khac": tuple(khac),
            "xau": any(t in cc.casefold() and r.search(kl) for t, r in _XAU)}


def chu_tham_dinh(t: dict | None) -> str:
    """«AMSTAR-2: Độ tin cậy tổng thể: Rất thấp (…). Máy đề xuất ngày 17/12/2026, chưa qua người kiểm.»"""
    if not t:
        return ""
    kl = t["ket_luan"].rstrip(". ")
    ra = "**%s** — %s. *%s.*" % (t["cong_cu"], kl[:1].upper() + kl[1:], t["nguoi"].rstrip(". "))
    if "amstar" in t["cong_cu"].casefold():
        ra += " AMSTAR-2 chấm cách làm tổng quan, không phải mức chắc chắn của bằng chứng."
    if t.get("khac"):
        ra += " Lần thẩm định khác của cùng bài kết luận khác: %s." % "; ".join(t["khac"])
    return ra


# ───────────────────────────── trích dẫn dashboard lệch bản ghi PubMed ─────────────────────────────
def _bo_dau(s: str) -> str:
    t = unicodedata.normalize("NFD", str(s or "").casefold()).replace("đ", "d").replace("ø", "o").replace("ł", "l").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip()


_RE_TAC_GIA = re.compile(r"^\s*(?:\d+\.\s*)?([^\W\d_][\w'’\-. ]{0,40}?)\s+([A-ZĐ]{1,4})(?=[,.;:]|\s+et\b|\s+và\b)")
_RE_VI_TRI = re.compile(r"\b((?:19|20)\d{2})[^;:()\d]{0,20}(?:\d{1,2})?\s*;\s*(\d+)\s*(?:\(([^)]*)\))?\s*:\s*([A-Za-z]?\d+)")


def lech_trich_dan(ref: str, b: dict | None, pmid: str = "") -> list[str]:
    """Các trường mà chuỗi trích dẫn của dashboard GHI KHÁC bản ghi PubMed của CHÍNH bài đó: «tác giả đầu» · «năm» · «tập» · «trang».

    Chỉ so trường mà CẢ HAI bên đều có và đọc ra được; chuỗi nhắc PMID khác, tác giả tập thể, bài chưa có tập ⇒ không kết luận. Năm chỉ
    báo khi lệch ≥ 2 (năm đăng trước in và năm in hay lệch 1). Không nói bên nào đúng."""
    ref = _o(ref)
    if not b or not ref or not _o(b.get("ten")):
        return []
    pm = set(re.findall(r"(?i)pmid:?\s*(\d{6,9})", ref))
    if pmid and pm and pm != {pmid}:
        return []
    ra = []
    tg = (b.get("tg") or [""])[0]
    m, g = _RE_TAC_GIA.match(ref), re.match(r"^(.*\S)\s+[A-Z]{1,4}$", tg)
    if m and g:
        a, c = _bo_dau(m.group(1)), _bo_dau(g.group(1))
        if a and c and a not in c and c not in a:
            ra.append("tác giả đầu")
    v = _RE_VI_TRI.search(ref)
    if v:
        nam, tap, _, tr = v.groups()
        if not re.fullmatch(r"\d+", str(b.get("tap") or "")):
            return ra                                  # bài chưa có tập: «năm;tập:trang» trong chuỗi là của bài KHÁC được nhắc trong tên
        if re.fullmatch(r"\d{4}", str(b.get("nam") or "")) and abs(int(nam) - int(b["nam"])) >= 2:
            ra.append("năm")
        if tap != str(b["tap"]):
            ra.append("tập")
        dau = re.match(r"([A-Za-z]?\d+)", str(b.get("tr") or ""))
        if dau and dau.group(1).lower().removeprefix("e") != tr.lower().removeprefix("e"):
            ra.append("trang")                         # «e5113702» và «5113702» là CÙNG một số bài điện tử
    return ra


_RE_DINH_DANH = re.compile(r"(?i)https?://\S+|\bdoi:?\s*10\.\S+|\b10\.\d{4,9}/\S+|\bpmid:?\s*\d+|\bpmcid:?\s*pmc\d+|\bpmc\d+")
_RE_MANH = re.compile(r"[.;](?=\s|$)|[()\[\]]|\s[—–|·-]\s")
_RE_CHU_VIET = re.compile(r"(?i)[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]")


def _chu_ban_ghi(b: dict, trich_dan: str) -> set:
    return set(_bo_dau(" ".join([trich_dan, str(b.get("ten") or ""), str(b.get("tc") or "")] + [str(x) for x in b.get("tg") or []])).split())


def phan_du(ref: str, b: dict | None, trich_dan: str) -> str:
    """Phần chuỗi trích dẫn của dashboard KHÔNG có trong bản ghi PubMed (tên thử nghiệm, điều khoản bản quyền, mục hay bảng được dẫn): in
    thêm cạnh trích dẫn chuẩn để không mất chữ. Một mảnh được giữ khi có từ 3 từ lạ trở lên và từ lạ chiếm ít nhất nửa mảnh; danh sách tác
    giả («et al.») bỏ qua. Đo 22/12/2026: 69 trên 5.615 chuỗi. Không có bản ghi ⇒ "" (chuỗi dashboard đã được in nguyên)."""
    if not b or not trich_dan:
        return ""
    kho, ra = _chu_ban_ghi(b, trich_dan), []
    for m in _RE_MANH.split(_RE_DINH_DANH.sub(" ", _o(ref))):
        if re.search(r"(?i)\bet al\b|cộng sự|\bvà cs\b", m):
            continue
        tu = [x for x in _bo_dau(m).split() if len(x) > 1 and not x.isdigit()]
        la = [x for x in tu if x not in kho]
        if len(la) >= 3 and len(la) * 2 >= len(tu):
            ra.append(re.sub(r"\s+([,;])", r"\1", re.sub(r"\s+", " ", m)).strip(" ,;:.—–-"))
    return "; ".join(ra)


def chuan_tai_lieu(ref: str, ln: LopNguon | None) -> str:
    """Trích dẫn NLM/ICMJE cho một tài liệu KHÁC trong `references` (không phải bài chính của mục). "" ⇒ giữ nguyên văn chuỗi dashboard:
    không có đúng một PMID, kho không có bài, chuỗi lệch bản ghi, hoặc chuỗi còn chữ riêng của người soạn («Bản trước: …»)."""
    pm = set(re.findall(r"(?i)pmid:?\s*(\d{6,9})", str(ref or "")))
    if ln is None or len(pm) != 1:
        return ""
    p = next(iter(pm))
    b, td = ln.bai(p), ln.trich_dan(p)
    if not td or lech_trich_dan(ref, b, p) or phan_du(ref, b, td):
        return ""
    kho = _chu_ban_ghi(b, td)
    if any(_RE_CHU_VIET.search(x) and not set(_bo_dau(x).split()) <= kho for x in _RE_DINH_DANH.sub(" ", _o(ref)).split()):
        return ""
    return td


# ───────────────────────────── trang «Nguồn cần đọc lại» ─────────────────────────────
def _bang(cot: list[str], hang: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(cot) + " |", "|" + "---|" * len(cot)] + ["| " + " | ".join(h) + " |" for h in hang] + [""]


def dem_doc_lai(van: str) -> dict:
    """{co_ban_moi, ap_dung} đọc từ hàng 1 của trang `trang_doc_lai` vừa dựng; trang không đo được/không có ⇒ {} (không phải 0)."""
    m = re.search(r"^\| \d\. Nguồn đã có bản mới hơn \| (\d+) \((\d+) đang", str(van or ""), re.M)
    return {"co_ban_moi": int(m.group(1)), "ap_dung": int(m.group(2))} if m else {}


def trang_doc_lai(hang: list[dict], do_duoc: bool, dec: dict, grade: dict, co_so: bool = True, nhan_rut: dict | None = None) -> list[str]:
    """Thân trang chỉ mục. `hang`: mỗi khuyến cáo hiện hành có việc cần đọc lại — {vd (tên trang vấn đề), neo, ma, tieu_de, dec, grade,
    ho_so, ten_bai, moi, sua, lech, ref, trich_dan, tham_dinh, rut (mã), ghi_rut, thong_bao}. `do_duoc` False ⇒ nói rõ không đo được;
    `co_so` False ⇒ sổ ấn bản không đọc được, riêng phần «bản mới hơn» chưa đo được. `nhan_rut`: mã rút bài ⇒ chữ."""
    thu_tu = {"apply": 0, "consider": 1, "notyet": 2}
    hang = sorted(hang, key=lambda r: (thu_tu.get(r["dec"], 3), r["vd"], r["ma"]))
    rut = [r for r in hang if r.get("rut") or r.get("thong_bao")]
    moi = [{**r, "moi": BKN.con_mo(r["moi"])} for r in hang if BKN.con_mo(r["moi"])]
    xong = [r for r in hang if r["moi"] and not BKN.con_mo(r["moi"])]
    sua = [r for r in hang if r["sua"] and r["dec"] == "apply"]
    lech = [r for r in hang if r["lech"]]
    xau = [r for r in hang if r["tham_dinh"] and r["tham_dinh"]["xau"] and r["dec"] == "apply"]
    ap = sum(1 for r in moi if r["dec"] == "apply")

    def kc(r) -> str:
        return "[[%s#%s\\|%s]] — %s" % (r["vd"], r["neo"], r["ma"], _o_bang(r["tieu_de"]))

    def nguon(r) -> str:
        return ("[[%s]]" % r["ho_so"] + (("<br>" + _o_bang(r["ten_bai"])) if r.get("ten_bai") else "")) if r["ho_so"] else "Không có PMID/DOI"

    L = ["Trang này gom các khuyến cáo hiện hành mà **nguồn** của nó cần bác sĩ đọc lại. Máy chỉ đặt cạnh, không đổi quyết định hay mức "
         "chứng cứ nào.", ""]
    if not do_duoc:
        return L + ["⚪ **Chưa đo được:** kho trích dẫn PubMed chưa có hoặc không đọc được, nên trang này không kết luận gì. Tạo kho bằng "
                    "`python3 tools/trich_dan_nguon.py --bo-sung`.", ""]
    L += _bang(["Việc cần đọc lại", "Số khuyến cáo", "Vì sao"], [
        ["1. Nguồn bị rút, có quan ngại, là bản đăng lại hoặc là thông báo rút bài", str(len(rut)), "Phải đọc thông báo trước khi dùng số liệu"],
        ["2. Nguồn đã có bản mới hơn", "%d (%d đang «Áp dụng ngay»)" % (len(moi), ap) if co_so else "Chưa đo được", "Khuyến cáo còn viết theo bản cũ"],
        ["3. Nguồn đã có đính chính, đang «Áp dụng ngay»", "%d (dựa trên %d nguồn)" % (len(sua), len({r["ho_so"] for r in sua})),
         "Con số có thể đã được sửa"],
        ["4. Thẩm định phương pháp xấu, đang «Áp dụng ngay»", str(len(xau)), "Nền chứng cứ có thể yếu hơn mức đang ghi"],
        ["5. Trích dẫn trong dashboard khác bản ghi PubMed", str(len(lech)), "Sai tác giả, năm, tập hoặc trang"]])
    L += ["Không có tên ở trang này **không** có nghĩa là nguồn còn hiện hành: máy chỉ thấy bản mới khi PubMed nối hai bản với nhau hoặc "
          "khi bộ hướng dẫn đã được khai (hiện có ADA Standards of Care và GOLD Report).", ""]
    L += ["## 1. Nguồn bị rút hoặc đăng lại", ""]
    L += _bang(["Khuyến cáo", "Vấn đề", "Quyết định", "Nguồn đang dùng", "Thông báo"], [
        [kc(r), "[[%s]]" % r["vd"], dec.get(r["dec"], r["dec"]), nguon(r),
         "<br>".join(([(nhan_rut or {}).get(r["rut"], r["rut"]) + ((" — " + _o_bang(r["ghi_rut"])) if r.get("ghi_rut") else "")] if r.get("rut") else [])
                     + list(r.get("thong_bao") or ()))] for r in rut]) if rut else [
        "Không khuyến cáo hiện hành nào dựa vào nguồn có thông báo rút, quan ngại hay đăng lại trong các sổ đã tra. Nguồn chưa kiểm được liệt kê "
        "ở trang [[Cần kiểm rút bài]].", ""]
    L += ["## 2. Nguồn đã có bản mới hơn", ""]
    if not co_so:
        L += ["⚪ **Chưa đo được đầy đủ:** không đọc được sổ ấn bản `data/huong-dan-ban-ke-nhiem.json`. Danh sách dưới đây chỉ gồm quan hệ cập nhật "
              "do PubMed ghi, thiếu các bộ hướng dẫn ra ấn bản hằng năm.", ""]
    L += _bang(["Khuyến cáo", "Vấn đề", "Quyết định", "Nguồn đang dùng", "Bản mới hơn"], [
        [kc(r), "[[%s]]" % r["vd"], dec.get(r["dec"], r["dec"]), nguon(r), "<br>".join(dong_bang(r["moi"]))]
        for r in moi]) if moi else (["Máy không thấy nguồn nào có bản mới hơn.", ""] if co_so else [])
    if xong:
        L += ["Đã đối chiếu với bản mới trong dashboard, không tính vào bảng trên: " + " · ".join(
            "[[%s#%s\\|%s]] ([[%s]], ngày %s)" % (r["vd"], r["neo"], r["ma"], r["vd"], ", ".join(dict.fromkeys(m["da_doi_chieu"] for m in r["moi"])))
            for r in xong).replace("\\|", "|") + ".", ""]
    L += ["## 3. Nguồn đã có đính chính", "",
          "Mỗi hàng một nguồn, chỉ gồm nguồn của khuyến cáo đang «Áp dụng ngay». Các nguồn khác có đính chính: khung nhìn «Có đính chính» ở "
          "«Bảng canh nguồn».", ""]
    theo_nguon: dict = {}
    for r in sua:
        theo_nguon.setdefault(r["ho_so"], []).append(r)
    L += _bang(["Nguồn đang dùng", "Đính chính đã công bố", "Khuyến cáo «Áp dụng ngay» dựa vào nguồn"], [
        [nguon(rs[0]), "<br>".join(dong_dinh_chinh({"sua": rs[0]["sua"]})),
         "<br>".join("[[%s#%s\\|%s]] · %s" % (r["vd"], r["neo"], r["ma"], r["vd"]) for r in rs)] for _, rs in sorted(theo_nguon.items())]) \
        if sua else ["Không có khuyến cáo «Áp dụng ngay» nào dựa vào nguồn đã có đính chính trong PubMed.", ""]
    L += ["## 4. Thẩm định phương pháp xấu mà đang áp dụng ngay", "",
          "Ngưỡng: AMSTAR-2 «Rất thấp», RoB 2 «nguy cơ cao», ROBINS-I «nghiêm trọng» hoặc «nguy kịch». Thẩm định do máy lập, chưa qua người "
          "kiểm; mức chứng cứ của dashboard có thể vẫn đúng khi chấm trên toàn bộ chứng cứ chứ không phải một bài.", ""]
    L += _bang(["Khuyến cáo", "Vấn đề", "Mức chứng cứ đang ghi", "Kết luận thẩm định", "Nguồn"], [
        [kc(r), "[[%s]]" % r["vd"], grade.get(r["grade"], r["grade"]), chu_tham_dinh(r["tham_dinh"]).replace("|", "\\|"), nguon(r)] for r in xau]) \
        if xau else ["Không có.", ""]
    L += ["## 5. Trích dẫn trong dashboard khác bản ghi PubMed", "",
          "Vault hiện trích dẫn theo PubMed. Chữ ở dashboard sửa tại dashboard, trong bản cập nhật kế tiếp.", ""]
    L += _bang(["Khuyến cáo", "Vấn đề", "Khác ở", "Dashboard ghi", "PubMed ghi"], [
        [kc(r), "[[%s]]" % r["vd"], ", ".join(r["lech"]), _o_bang(r["ref"]), _o_bang(r["trich_dan"])] for r in lech]) \
        if lech else ["Không phát hiện chỗ khác nào trong các trích dẫn đọc được.", ""]
    return L


# ───────────────────────────── trang «Viết tắt và thang phân hạng» ─────────────────────────────
# Trích dẫn đã đối chiếu bản ghi PubMed ngày 22/12/2026. Chữ định nghĩa là bản tóm ý tiếng Việt, không phải bản dịch chính thức.
THANG_TAI_LIEU = (
    ("GRADE", "Guyatt GH, Oxman AD, Vist GE, và cs. BMJ. 2008;336(7650):924-6.", "18436948", "10.1136/bmj.39489.470347.AD"),
    ("GRADE, cách chấm mức chắc chắn", "Balshem H, Helfand M, Schünemann HJ, và cs. J Clin Epidemiol. 2011;64(4):401-6.", "21208779",
     "10.1016/j.jclinepi.2010.07.015"),
    ("ACC/AHA", "Halperin JL, Levine GN, Al-Khatib SM, và cs. Circulation. 2016;133(14):1426-8.", "26399660", "10.1161/CIR.0000000000000312"),
    ("ESC", "Ví dụ bảng thang trong Vrints C, Andreotti F, Koskinas KC, và cs. Eur Heart J. 2024;45(36):3415-3537.", "39210710",
     "10.1093/eurheartj/ehae177"),
    ("ADA", "American Diabetes Association Professional Practice Committee for Diabetes. Diabetes Care. 2027;50(Suppl 1):S1-S5.", "43183008",
     "10.2337/dc27-SINT"),
    ("AMSTAR-2", "Shea BJ, Reeves BC, Wells G, và cs. BMJ. 2017;358:j4008.", "28935701", "10.1136/bmj.j4008"),
    ("RoB 2", "Sterne JAC, Savović J, Page MJ, và cs. BMJ. 2019;366:l4898.", "31462531", "10.1136/bmj.l4898"),
    ("ROBINS-I", "Sterne JA, Hernán MA, Reeves BC, và cs. BMJ. 2016;355:i4919.", "27733354", "10.1136/bmj.i4919"),
    ("AGREE II", "Brouwers MC, Kho ME, Browman GP, và cs. CMAJ. 2010;182(18):E839-42.", "20603348", "10.1503/cmaj.090449"),
    ("ROBINS-E", "Higgins JPT, Morgan RL, Rooney AA, và cs. Environ Int. 2024;186:108602.", "38555664", "10.1016/j.envint.2024.108602"),
    ("QUADAS-2", "Whiting PF, Rutjes AW, Westwood ME, và cs. Ann Intern Med. 2011;155(8):529-36.", "22007046",
     "10.7326/0003-4819-155-8-201110180-00009"),
    ("PROBAST", "Wolff RF, Moons KGM, Riley RD, và cs. Ann Intern Med. 2019;170(1):51-58.", "30596875", "10.7326/M18-1376"),
    ("QUIPS", "Hayden JA, van der Windt DA, Cartwright JL, và cs. Ann Intern Med. 2013;158(4):280-6.", "23420236",
     "10.7326/0003-4819-158-4-201302190-00009"),
    ("Newcastle-Ottawa (NOS), bài đánh giá thang", "Stang A. Eur J Epidemiol. 2010;25(9):603-5.", "20652370", "10.1007/s10654-010-9491-z"),
    ("JBI, bản cho thử nghiệm ngẫu nhiên", "Barker TH, Stone JC, Sears K, và cs. JBI Evid Synth. 2023;21(3):494-506.", "36727247",
     "10.11124/JBIES-22-00430"),
    ("CINeMA", "Nikolakopoulou A, Higgins JPT, Papakonstantinou T, và cs. PLoS Med. 2020;17(4):e1003082.", "32243458",
     "10.1371/journal.pmed.1003082"),
    ("ICEMAN", "Schandelmaier S, Briel M, Varadhan R, và cs. CMAJ. 2020;192(32):E901-E906.", "32778601", "10.1503/cmaj.200077"),
)
URL_USPSTF = "https://www.uspreventiveservicestaskforce.org/uspstf/about-uspstf/methods-and-processes/grade-definitions"
VIET_TAT = (
    ("GRADE", "Hệ thống chấm mức chắc chắn của bằng chứng và độ mạnh khuyến cáo"),
    ("EtD", "Khung đi từ bằng chứng tới quyết định của GRADE (Evidence to Decision)"),
    ("PICO", "Người bệnh, can thiệp, so sánh, kết cục"),
    ("RCT", "Thử nghiệm ngẫu nhiên có đối chứng"),
    ("HR", "Tỷ số nguy cơ tức thời (hazard ratio): dưới 1 là biến cố xảy ra chậm hoặc ít hơn ở nhóm can thiệp"),
    ("RR", "Tỷ số nguy cơ (risk ratio)"),
    ("OR", "Tỷ số chênh (odds ratio): xa 1 hơn RR khi biến cố thường gặp"),
    ("ARR, RD", "Mức giảm hoặc hiệu nguy cơ tuyệt đối"),
    ("NNT, NNH", "Số người cần điều trị để thêm một người có lợi, hoặc thêm một người bị hại"),
    ("MD, SMD", "Hiệu số trung bình, hiệu số trung bình chuẩn hoá"),
    ("KTC 95%, CI", "Khoảng tin cậy 95%"),
    ("CrI", "Khoảng khả tín (credible interval) trong phân tích Bayes"),
    ("I²", "Phần khác biệt giữa các nghiên cứu không do ngẫu nhiên"),
    ("RoB", "Nguy cơ sai lệch (risk of bias)"),
    ("COR, LOE", "Nhóm khuyến cáo và mức bằng chứng của ACC/AHA"),
    ("PMID, DOI", "Mã bài báo trên PubMed, mã định danh số của tài liệu"),
    ("ITEM-NN", "Mã khuyến cáo trong dashboard; cùng một mã ở kết luận, bảng và thẻ khuyến cáo"),
    ("G0 đến G10", "Các cổng của một đề tài nghiên cứu, từ đặt câu hỏi tới công bố"),
)


def trang_thang() -> list[str]:
    """Thân trang giải nghĩa các mức chứng cứ, thang của từng hội và chữ viết tắt mà vault dùng. Hằng, không phụ thuộc dữ liệu."""
    L = ["Trang tra nghĩa các mức chứng cứ và chữ viết tắt trong vault. Định nghĩa là phần tóm ý bằng tiếng Việt; văn bản gốc ở mục «Tài "
         "liệu gốc của các thang».", "",
         "## Mức chắc chắn của bằng chứng dùng trong kho", ""]
    L += _bang(["Mức", "Nghĩa theo GRADE"], [
        ["Cao", "Rất tin rằng hiệu quả thật gần với con số ước lượng"],
        ["Trung bình", "Tin tương đối: hiệu quả thật có lẽ gần con số ước lượng, nhưng có thể khác đáng kể"],
        ["Thấp", "Độ tin hạn chế: hiệu quả thật có thể khác đáng kể"],
        ["Rất thấp", "Rất ít tin vào con số ước lượng"],
        ["Không phân hạng", "Nguồn không chấm bằng GRADE, ví dụ nhãn thuốc hoặc văn bản quản lý. Không có nghĩa là chứng cứ yếu"]])
    L += ["Hai dấu ở bảng khuyến cáo của trang vấn đề:", "",
          "- **†** Mức do người soạn dashboard gán, hoặc dashboard chưa ghi ai phân hạng. Đây không phải mức mà hội đồng của nguồn công bố.",
          "- **‡** Mới thẩm định trên tóm tắt, chưa đọc toàn văn.", "",
          "Mức **không** có dấu † là mức do chính nguồn công bố. Nguồn có thể chấm bằng GRADE hoặc bằng thang riêng của hội; hàng «Cơ sở phân "
          "hạng» của từng khuyến cáo ghi rõ thang nào.", "",
          "## Thang riêng của các tổ chức", "",
          "Các thang dưới đây **không** quy đổi chính thức sang nhau hay sang GRADE. Vault giữ nguyên cách ghi của nguồn ở hàng «Cơ sở phân "
          "hạng».", ""]
    L += _bang(["Tổ chức", "Độ mạnh khuyến cáo", "Mức bằng chứng"], [
        ["ACC/AHA (Hoa Kỳ)", "1: mạnh, lợi ích vượt xa nguy cơ<br>2a: vừa<br>2b: yếu<br>3: không có lợi, hoặc có hại",
         "A: nhiều RCT chất lượng cao<br>B-R: RCT chất lượng vừa<br>B-NR: nghiên cứu không ngẫu nhiên<br>C-LD: dữ liệu hạn chế<br>C-EO: ý kiến chuyên gia"],
        ["ESC (châu Âu)", "I: được khuyến cáo<br>IIa: nên cân nhắc<br>IIb: có thể cân nhắc<br>III: không khuyến cáo",
         "A: nhiều RCT hoặc phân tích gộp<br>B: một RCT hoặc nghiên cứu lớn không ngẫu nhiên<br>C: đồng thuận chuyên gia, nghiên cứu nhỏ, hồi cứu, sổ bộ<br>B1, B2 (có ở vài hướng dẫn mới): trang này chưa có định nghĩa đã "
         "kiểm, xem bảng thang trong chính hướng dẫn đó"],
        ["ADA (đái tháo đường)", "Không chấm riêng độ mạnh",
         "A: RCT tiến hành tốt, đủ cỡ mẫu<br>B: nghiên cứu đoàn hệ tiến hành tốt<br>C: nghiên cứu kiểm soát kém hoặc không đối chứng<br>E: đồng thuận chuyên gia, kinh nghiệm lâm sàng"],
        ["USPSTF (dự phòng)", "A, B: khuyến cáo thực hiện<br>C: chọn lọc theo từng người<br>D: khuyến cáo không làm<br>I: chưa đủ bằng chứng",
         "Độ chắc chắn về lợi ích ròng: cao, vừa, thấp"]])
    L += ["## Công cụ thẩm định phương pháp", "", "Các công cụ này chấm **cách làm** của một nghiên cứu, không chấm mức chắc chắn của toàn bộ "
          "bằng chứng. Phần lớn kết luận trong vault do máy đề xuất, chưa qua người kiểm.", ""]
    L += _bang(["Công cụ", "Dùng cho", "Các mức kết luận"], [
        ["AMSTAR-2", "Tổng quan hệ thống, phân tích gộp", "Độ tin cậy cao · trung bình · thấp · rất thấp"],
        ["RoB 2", "Thử nghiệm ngẫu nhiên", "Nguy cơ sai lệch thấp · có quan ngại · cao"],
        ["ROBINS-I", "Nghiên cứu can thiệp không ngẫu nhiên", "Nguy cơ thấp · trung bình · nghiêm trọng · nguy kịch"],
        ["ROBINS-E", "Nghiên cứu theo dõi về ảnh hưởng của phơi nhiễm", "Nguy cơ thấp · có quan ngại · cao · rất cao"],
        ["Newcastle-Ottawa (NOS)", "Nghiên cứu đoàn hệ, bệnh chứng", "0 đến 9 sao, chia ba nhóm: chọn mẫu, tính so sánh được, kết cục hoặc phơi nhiễm"],
        ["QUADAS-2", "Nghiên cứu độ chính xác của xét nghiệm chẩn đoán", "Từng miền: nguy cơ sai lệch thấp · cao · không rõ, kèm lo ngại về khả năng áp dụng"],
        ["PROBAST", "Mô hình tiên đoán chẩn đoán hoặc tiên lượng", "Nguy cơ sai lệch thấp · cao · không rõ, kèm lo ngại về khả năng áp dụng"],
        ["QUIPS", "Nghiên cứu yếu tố tiên lượng", "Sáu miền, mỗi miền nguy cơ thấp · trung bình · cao"],
        ["JBI", "Danh sách kiểm riêng cho từng thiết kế nghiên cứu", "Từng câu: có · không · không rõ · không áp dụng"],
        ["ICEMAN", "Kết quả phân tích dưới nhóm", "Độ đáng tin rất thấp · thấp · trung bình · cao"],
        ["AGREE II", "Hướng dẫn thực hành lâm sàng", "Sáu miền, điểm tổng thể 1 đến 7, kèm ý kiến có khuyến dùng hay không"],
        ["CINeMA", "Phân tích gộp mạng", "Khác các công cụ trên: chấm mức tin vào từng kết quả so sánh (cao · trung bình · thấp · rất thấp)"]])
    L += ["## Chữ viết tắt", ""] + _bang(["Viết tắt", "Nghĩa"], [[a, b] for a, b in VIET_TAT])
    L += ["## Tài liệu gốc của các thang", ""]
    L += ["- **%s:** %s %s · %s" % (a, b, lien_ngoai(p), lien_ngoai("", d)) for a, b, p, d in THANG_TAI_LIEU]
    return L + ["- **USPSTF:** trang định nghĩa mức khuyến cáo của U.S. Preventive Services Task Force — %s" % lien_ngoai("", "", URL_USPSTF), ""]
