#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THẨM ĐỊNH TRONG PHIÊN — lấp khoảng trống ②③⑤ của «Dòng chảy chứng cứ» KHÔNG qua Claude API (thí điểm T, 05/12/2026).

VÌ SAO CÓ
=========
Bác sĩ duyệt 05/12/2026 «duyệt thí điểm T, tối đa 2 USD (cái này là tính theo API Claude)»: thẩm định có cấu trúc cho mục
«Áp dụng» chưa có `rob`/`critical_appraisal`/`appraisalCompleteness` (K02∪K03), quy hiệu số tuyệt đối cho mục chỉ có hiệu số
tương đối (K11) và khối GRADE Evidence-to-Decision cho chủ đề chưa có (K05). Giữa lượt bác sĩ dặn, nguyên văn: «Chỉ chạy API
Claude khi các công cụ khác không thể thực hiện được tác vụ». Phiên Claude Code đọc được toàn văn trong kho và tự thẩm định ⇒
công cụ này KHÔNG có đường gọi API: phần phán đoán do phiên làm (ghi vào tệp kết quả JSON), phần TẤT ĐỊNH do Python làm.

BA LỆNH
=======
  trich   --dash <thư mục EBM-Dashboards> --tep <dashboard> --item ITEM-xx --cong-cu rob2|amstar2|agree2 [--k11]
          In các đoạn toàn văn liên quan tới miền của công cụ (kèm vị trí §đoạn / trang) để phiên đọc. Chỉ đọc kho.
  kiem    --dash … --ket-qua <tệp.json>
          Kiểm từng đơn vị: trích dẫn có NGUYÊN VĂN trong toàn văn (≤ 15 từ — bài có bản quyền), mã miền hợp lệ, mức tổng thể
          RoB 2 khớp thuật toán, AMSTAR-2 xếp theo luật Shea 2017 (BMJ 2017;358:j4008), AGREE II quy điểm miền (Brouwers 2010,
          CMAJ 182:E839), ARR/NNT tính từ số biến cố/cỡ nhánh có trong toàn văn, EtD đủ 12 khoá + con số có trong DATA.
          Ghi `<tệp>.kiem.json` (trường tính toán + trạng thái). Đơn vị không đạt KHÔNG được ghi vào dashboard.
  ap-dung --dash … --ket-qua <tệp.json> [--ngay YYYYMMDD] [--ghi]
          Từ kết quả ĐẠT, sinh BẢN NỐI TIẾP (tên mới mang ngày; bản cũ giữ nguyên): `rob` (RCT) · `critical_appraisal` ·
          `appraisalCompleteness:'full'` (chỉ khi cổng xác nhận đã có toàn văn) · nối `effectText` (hiệu số tuyệt đối) · nối
          `flag` «thẩm định máy, chưa qua người kiểm» · khối `etd`. Chạy khô mặc định; `--ghi` mới ghi, rồi đọc lại tệp mới và
          so TỪNG trường với bản cũ — lệch ngoài phần định đổi ⇒ xoá tệp mới, báo lỗi.

ĐƠN VỊ `thiet_ke` (K01 + nhãn sai, 05/12/2026)
=============================================
Sửa nhãn `design` qua BẢN NỐI TIẾP: đơn vị khai `design_cu` (phải khớp nhãn đang có), `design_moi` (phải thuộc bảng họ của
cổng — `verify_dashboard.design_khong_nhan_dien` là False), `trich` NGUYÊN VĂN ≤ 15 từ từ toàn văn làm căn cứ, `ly_do`. Nhãn mới
là TỔNG QUAN CÁC TỔNG QUAN (overview of reviews / umbrella review) thì `trich` phải chứa đúng cụm đó. Nhãn mới thuộc họ «tiêu
chuẩn phân loại / định nghĩa chính thức» (`verify_dashboard.la_phan_loai_chinh_thuc`, 06/12/2026) thì `trich` phải chứa cụm
phân loại/định nghĩa (classification/definition) VÀ mục phải khai `normativeBasis='official-classification'` — cổng chỉ miễn
họ này với đúng loại quy phạm đó. Chỉ đổi `design` + nối `flag`; không đụng decision/gradeLevel/gradeSource/title.
LUẬT «overview ≠ SR»: AMSTAR-2 là công cụ cho tổng quan hệ thống gồm nghiên cứu GỐC (Shea 2017, BMJ 358:j4008) ⇒ đơn vị
`amstar2` trên mục mà nhãn/tiêu đề/nguồn hoặc toàn văn TỰ GỌI là overview/umbrella review bị TỪ CHỐI.

THỬ NGHIỆM NGẪU NHIÊN CỤM · LỆCH CHÉO · KHÔNG GHI ĐÈ (06/12/2026 — lộ ra ở làn P2a)
==========================================================================
- `thiet_ke: "cum"`: RoB 2 bản cho thử nghiệm ngẫu nhiên CỤM (RoB 2 CRT, Eldridge và cộng sự, riskofbias.info, 2021) thêm
  miền 1b «thời điểm nhận diện/tuyển người tham gia so với ngẫu nhiên hoá cụm» ngay sau D1 (khoá `D1b`). Trước đây công cụ chỉ
  nhận song song/bắt chéo ⇒ phiên phải BỎ thử nghiệm cụm (INTERACT3) hoặc ép miền 1b vào D1 (Zhang 2004).
- LỆCH CHÉO: cùng một bài (PMID của tệp đã đọc) cùng công cụ đã có thẩm định ở dashboard HIỆN HÀNH khác (hoặc ở đơn vị khác
  trong cùng tệp kết quả) mà KẾT LUẬN khác ⇒ `kiem` in ⚠ và ghi `lech_cheo` vào `.kiem.json`; `ap-dung` ĐẶT CẠNH kết luận kia
  trong `critical_appraisal.dat_canh`. Không đoán bên nào đúng, không chặn (hai người chấm có thể khác nhau hợp lệ).
- KHÔNG GHI ĐÈ: mục đã có `critical_appraisal` (hoặc `rob`, với đơn vị RoB 2) khác rỗng ⇒ `ap-dung` bỏ đơn vị đó (thẩm định
  cũ có thể của người);
  muốn thay thì đặt cạnh qua lượt khác, không xoá âm thầm.

BẤT BIẾN
========
- KHÔNG đổi `decision`, KHÔNG đổi `gradeLevel`, KHÔNG đổi `gradeSource` — thẩm định máy là ĐỀ XUẤT, hiện kèm nhãn.
- Trích dẫn lưu ≤ 15 từ/lần (bài có bản quyền — cùng trần với `tools/doc_sau_toan_van.py`); không lưu toàn văn.
- NNT/ARR, mức tổng thể AMSTAR-2, điểm miền AGREE II do Python tính — không lấy số của người chấm.
- Không gọi mạng, không gọi API.
Mã thoát: 0 được · 1 có đơn vị không đạt / bản ghi lệch · 2 không đo được (thiếu kho/dashboard/tệp) · 3 từ chối (tệp đích đã có).
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
TU_TRICH_TOI_DA = 15
MA_OK, MA_KHONG_DAT, MA_KHONG_DO, MA_TU_CHOI = 0, 1, 2, 3
MUC_ROB = ("l", "s", "h")
TEN_MIEN_ROB = {"D1": "Ngẫu nhiên hóa", "D2": "Sai lệch can thiệp", "D3": "Dữ liệu thiếu", "D4": "Đo kết cục",
                "D5": "Báo cáo chọn lọc"}
# Thử nghiệm BẮT CHÉO: RoB 2 bản cho thiết kế bắt chéo thêm miền S (giai đoạn và tồn lưu) ngay sau D1.
TEN_MIEN_ROB_CHEO = {"D1": TEN_MIEN_ROB["D1"], "DS": "Giai đoạn và tồn lưu (bắt chéo)",
                     **{k: v for k, v in TEN_MIEN_ROB.items() if k != "D1"}}
# Thử nghiệm ngẫu nhiên CỤM: RoB 2 CRT thêm miền 1b (nhận diện/tuyển người tham gia sau khi đã biết phân bổ của cụm).
TEN_MIEN_ROB_CUM = {"D1": TEN_MIEN_ROB["D1"], "D1b": "Nhận diện/tuyển người tham gia (thử nghiệm cụm)",
                    **{k: v for k, v in TEN_MIEN_ROB.items() if k != "D1"}}
THIET_KE_ROB = {None: TEN_MIEN_ROB, "song_song": TEN_MIEN_ROB, "bat_cheo": TEN_MIEN_ROB_CHEO, "cum": TEN_MIEN_ROB_CUM}
NHAN_THIET_KE_ROB = {"bat_cheo": "Bắt chéo — RoB 2 bản cho thử nghiệm bắt chéo (thêm miền S: giai đoạn và tồn lưu)",
                     "cum": "Ngẫu nhiên cụm — RoB 2 bản cho thử nghiệm cụm (RoB 2 CRT 2021; thêm miền 1b: nhận diện/tuyển "
                            "người tham gia)"}
TEN_MUC_ROB = {"l": "nguy cơ thấp", "s": "có quan ngại", "h": "nguy cơ cao"}
# AMSTAR-2: 16 câu; câu THEN CHỐT theo Shea 2017 (bảng 3) — 2, 4, 7, 9, 11, 13, 15.
AMSTAR_THEN_CHOT = frozenset({2, 4, 7, 9, 11, 13, 15})
TRA_LOI_AMSTAR = ("co", "mot_phan", "khong", "kad")
XEP_AMSTAR = {"cao": "Cao", "trung_binh": "Trung bình", "thap": "Thấp", "rat_thap": "Rất thấp"}
# AGREE II: 23 mục, 6 miền (Brouwers 2010).
MIEN_AGREE = (("Phạm vi và mục đích", (1, 2, 3)), ("Sự tham gia của các bên liên quan", (4, 5, 6)),
              ("Tính chặt chẽ khi xây dựng", (7, 8, 9, 10, 11, 12, 13, 14)), ("Rõ ràng khi trình bày", (15, 16, 17)),
              ("Khả năng áp dụng", (18, 19, 20, 21)), ("Độc lập biên tập", (22, 23)))
KHUYEN_DUNG_AGREE = {"co": "Có", "co_sua_doi": "Có, kèm điều chỉnh", "khong": "Không"}
# ROBINS-I V2 (bản 20/11/2025, Sterne và cộng sự, riskofbias.info — cho nghiên cứu theo dõi/thuần tập): SÁU miền; bản này
# BỎ miền «sai lệch so với can thiệp dự định» của V1 (xử lý ở miền 1 biến thể B). Mức miền: thấp · trung bình · nghiêm trọng ·
# nguy kịch; ở miền 1 mức thấp mang tên «thấp, trừ quan ngại về nhiễu chưa kiểm soát» (`lc`) — miền 1 không bao giờ «thấp» trơn.
MUC_ROBINS = ("l", "lc", "m", "s", "c")
TEN_MIEN_ROBINS = {"D1": "Nhiễu", "D2": "Phân loại can thiệp", "D3": "Chọn người tham gia vào nghiên cứu (hoặc phân tích)",
                   "D4": "Dữ liệu thiếu", "D5": "Đo kết cục", "D6": "Chọn kết quả báo cáo"}
TEN_MUC_ROBINS = {"l": "nguy cơ thấp", "lc": "nguy cơ thấp (trừ quan ngại về nhiễu chưa kiểm soát)",
                  "m": "nguy cơ trung bình", "s": "nguy cơ nghiêm trọng", "c": "nguy cơ nguy kịch"}
_BAC_ROBINS = {"l": 0, "lc": 0, "m": 1, "s": 2, "c": 3}
# Câu cho người đang khám đứng trước, lời khai nguồn gốc đứng sau (23/12/2026: nhãn «Tuyệt đối (máy trích từ toàn văn qua Claude API …)» ở đầu câu
# làm bác sĩ không biết câu nói về cái gì). Mô hình và ngày nằm ở `flag` và `critical_appraisal`.
NHAN_MAY_TINH = " (Máy tính từ số liệu trong bài, chưa qua người kiểm.)"
KHOA_ETD = ("problem", "desirable", "undesirable", "certainty", "values", "balance", "resources", "equity",
            "acceptability", "feasibility", "recommendation", "strength")
DO_MANH_ETD = ("strong", "conditional")
NHAN_FLAG = "Thẩm định máy trong phiên (%s) — chưa qua người kiểm"
NHAN_THIET_KE = "Nhãn thiết kế sửa trong phiên (%s): «%s» → «%s» — máy đề xuất, chưa qua người kiểm"
# Tổng quan các tổng quan (overview of reviews / umbrella review / review of reviews) — KHÔNG phải tổng quan hệ thống gồm
# nghiên cứu gốc: AMSTAR-2 không áp cho chính nó (Cochrane Handbook ch. V; báo cáo theo PRIOR).
LA_OVERVIEW = re.compile(r"overviews? of (?:(?:systematic|cochrane|meta-analys\w*)\s+)*reviews|umbrella[- ]reviews?|"
                         r"reviews? of (?:systematic )?reviews|tổng quan (?:hệ thống )?(?:các|của các) tổng quan", re.I)
# Cụm cho thấy văn bản TỰ GỌI là tiêu chuẩn phân loại / định nghĩa (đòi khi nhãn mới thuộc họ phân loại chính thức).
LA_PHAN_LOAI = re.compile(r"classification|classify|definition|define[ds]?\b|nomenclature|phân loại|định nghĩa|danh pháp", re.I)
NHAN_ETD = " (Khối này do máy lập ngày %s từ các mục của bảng này, chưa qua người kiểm, cần bác sĩ duyệt.)"

# Từ khoá chọn đoạn theo miền của từng công cụ (chỉ để chọn đoạn cho phiên đọc — KHÔNG dùng để phán).
TU_KHOA = {
    "rob2": r"randomi[sz]|allocat|conceal|blind|mask|double-dummy|placebo|open-label|intention[- ]to[- ]treat|per-protocol|"
            r"adherence|discontinu|withdr[ae]w|lost to follow|missing|vital status|adjudicat|end ?point|primary outcome|"
            r"protocol|prespecified|pre-specified|statistical analysis plan|registered|clinicaltrials|NCT\d|stopped early|"
            r"interim|data and safety|monitoring committee",
    "k11": r"\d+(?:\.\d+)?\s?%|no\. of patients|events?\b|per 100 patient|patient-years|rate",
    "amstar2": r"protocol|prospero|a priori|search|medline|embase|central|databases|two (?:review )?authors|independent|"
               r"duplicate|inclusion criteria|selection criteria|excluded studies|risk of bias|quality|oxford quality|"
               r"jadad|meta-analys|pooled|fixed[- ]effect|random[- ]effects|heterogeneit|publication bias|funnel|"
               r"small study|declarations? of interest|conflicts? of interest|sources? of support|funding|sponsor",
    "agree2": r"objective|aim|scope|purpose|question|target (?:population|users)|task force|panel|working group|committee|"
              r"members|patients?(?:'| )(?:views|representative|preferences)|systematic (?:search|review|literature)|"
              r"search|grade|level of evidence|class of evidence|recommendation|strength|benefit|harm|side effect|"
              r"external review|peer review|update|implementation|barrier|cost|resource|audit|monitor|criteria|"
              r"conflicts? of interest|competing interests?|funding|declaration|independen",
    "robins_i": r"confound|adjust|propensity|matched|covariat|baseline|eligib|inclusion|exclusion|exposure|classif|"
                r"switch|discontinu|adheren|missing|lost to follow|complete case|imput|outcome|ascertain|blind|"
                r"registry|database|protocol|prespecified|pre-specified|sensitivity analys",
}
_TAI_LIEU_RE = re.compile(r"^\s*\[?\d{1,3}[.\])]?\s+[A-Z][A-Za-z'\-]+(?:\s+[A-Z]{1,3})?[,.]|google scholar|crossref|"
                          r"\bdoi:\s*10\.|pubmed\b", re.I)


# ───────────────────────── nạp mô-đun dùng chung ─────────────────────────

_DA_NAP: dict = {}


def _nap(ten: str, duong: Path):
    """Nạp mô-đun theo đường dẫn, MỘT lần mỗi tiến trình; đăng ký vào `sys.modules` trước khi chạy (dataclass cần)."""
    khoa = "_tdtp_" + ten
    if khoa in _DA_NAP:
        return _DA_NAP[khoa]
    sp = importlib.util.spec_from_file_location(khoa, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[khoa] = m
    sp.loader.exec_module(m)
    _DA_NAP[khoa] = m
    return m


def _knn():
    return _nap("knn", TOOLS / "kiem_ngu_nghia_api.py")


def _sm():
    return _nap("sm", TOOLS / "so_mu.py")


def _xo():
    return _nap("xo", TOOLS / "xuat_obsidian.py")


def _vd(dash: Path):
    return _nap("vd", Path(dash) / "tools" / "verify_dashboard.py")


# ───────────────────────── đọc toàn văn ─────────────────────────

def doan_pdf_co_trang(tep: Path) -> list[tuple[str, str]]:
    """[(«tr. N», đoạn)] từ PDF bằng pypdf; PDF hỏng/thiếu thư viện ⇒ []."""
    try:
        from pypdf import PdfReader
        trang = [_sm().chu_trang(pg) for pg in PdfReader(str(tep)).pages]
    except Exception:  # noqa: BLE001 — không đọc được ⇒ không có đoạn (bên gọi báo «không đo được»)
        return []
    ra = []
    for so, tr in enumerate(trang, 1):
        for d in re.split(r"\n\s*\n|(?=\n)" + _sm().SAU_CAU + r"\n(?=[A-Z])", tr):
            x = re.sub(r"\s+", " ", d).strip()
            if len(x) > 40:
                ra.append(("tr. %d" % so, x))
    return ra


def doan_toan_van(tep: Path) -> list[tuple[str, str]]:
    """[(vị trí, đoạn)] của một tệp kho. XML/HTML dùng CHÍNH bộ bóc của `kiem_ngu_nghia_api` (một nguồn); PDF giữ số trang."""
    tep = Path(tep)
    if tep.suffix.lower() == ".pdf":
        return doan_pdf_co_trang(tep)
    ds = _knn().boc_doan_toan_van(tep, co_bang=True)
    return [("§%d" % i, d) for i, d in enumerate(ds, 1)]


def cat_tai_lieu_tham_khao(doan: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Bỏ danh mục tài liệu tham khảo ở cuối: điểm cắt là đoạn đầu tiên (sau 40% văn bản) mà ≥ 5/8 đoạn từ đó trở đi trông như
    mục tài liệu («1. Smith AB, …», «Google Scholar», «doi: 10.…»)."""
    n = len(doan)
    for i in range(int(n * 0.4), n):
        cua_so = doan[i:i + 8]
        if len(cua_so) >= 5 and sum(1 for _, d in cua_so if _TAI_LIEU_RE.search(d)) >= 5:
            return doan[:i]
    return doan


def tep_toan_van(kho: Path, pmid: str) -> list[Path]:
    """Tệp kho của PMID theo thứ tự ưu tiên XML → HTML → PDF; CHỈ tên đúng mẫu của cổng (bỏ tệp tạm/bản cũ)."""
    mau = re.compile(r"PMID-%s_(PMC\d+\.xml|UPW\.(?:pdf|html)|WTDM\.pdf|CHR\.(?:pdf|html)|BANIN\.pdf)$" % re.escape(pmid))
    uu = {".xml": 0, ".html": 1, ".pdf": 2}
    return sorted((f for f in Path(kho).glob("PMID-%s_*" % pmid) if mau.fullmatch(f.name)),
                  key=lambda f: (uu.get(f.suffix.lower(), 9), f.name))


def chon_doan(doan: list[tuple[str, str]], cong_cu: str, k11: bool, toi_da: int) -> list[tuple[str, str]]:
    """Chọn đoạn theo điểm từ khoá (giữ 3 đoạn đầu — tiêu đề/tóm tắt), trả theo THỨ TỰ văn bản, tổng ≤ `toi_da` ký tự."""
    rx = re.compile(TU_KHOA[cong_cu] + ("|" + TU_KHOA["k11"] if k11 else ""), re.I)
    diem = [(len(rx.findall(d)), i) for i, (_, d) in enumerate(doan)]
    chon, tong = set(range(min(3, len(doan)))), sum(len(d) for _, d in doan[:3])
    for s, i in sorted(diem, key=lambda x: (-x[0], x[1])):
        if s == 0 or tong >= toi_da:
            break
        if i in chon:
            continue
        chon.add(i)
        tong += len(doan[i][1])
    return [doan[i] for i in sorted(chon)]


# ───────────────────────── kiểm trích dẫn, con số ─────────────────────────

_THAY = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-",
                       "−": "-", " ": " ", " ": " ", " ": " ", "ﬁ": "fi", "ﬂ": "fl",
                       "­": None, "·": "."})


def chuan_hoa(s: str) -> str:
    t = unicodedata.normalize("NFKC", str(s or "")).translate(_THAY).lower()
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"(\w)- (\w)", r"\1\2", t).strip()


class VanBan(str):
    """Toàn văn đã chuẩn hoá, kèm bản BỎ MỌI KHOẢNG TRẮNG (`ks`) cho tệp PDF — bộ bóc PDF hay chèn khoảng trắng giữa chữ
    («T wo review authors», «ar ti- cles»); so khớp không khoảng trắng vẫn là so NGUYÊN VĂN từng ký tự. `doc_so` là cùng chữ đó đã bỏ số
    chú thích, để tìm SỐ: `chuan_hoa` làm phẳng ký tự mũ nên «187²⁰ patients» thành «18720 patients»."""

    doc_so = ""

    @property
    def ks(self) -> str:
        if "_ks" not in self.__dict__:
            self.__dict__["_ks"] = re.sub(r"\s+", "", str(self))
        return self.__dict__["_ks"]


def van_ban_de_kiem(tho: str) -> VanBan:
    """Toàn văn thô ⇒ dạng để kiểm trích dẫn nguyên văn và kiểm số."""
    vb = VanBan(chuan_hoa(tho))
    vb.doc_so = chuan_hoa(_sm().doc_so_bai(tho))
    return vb


def co_nguyen_van(trich: str, van_ban: str) -> bool:
    t = chuan_hoa(trich)
    if t in van_ban:
        return True
    ks = van_ban.ks if isinstance(van_ban, VanBan) else re.sub(r"\s+", "", van_ban)
    return re.sub(r"\s+", "", t) in ks


def so_tu(s: str) -> int:
    return len(str(s or "").split())


def kiem_trich(trich: str, van_ban_chuan: str, bat_buoc: bool) -> str | None:
    """None = đạt; chuỗi = lý do không đạt. Trích rỗng chỉ được phép khi `bat_buoc` là False (phán «không báo cáo»)."""
    t = str(trich or "").strip()
    if not t:
        return "thiếu trích dẫn" if bat_buoc else None
    if so_tu(t) > TU_TRICH_TOI_DA:
        return "trích dẫn %d từ > %d" % (so_tu(t), TU_TRICH_TOI_DA)
    if not co_nguyen_van(t, van_ban_chuan):
        return "trích dẫn không có nguyên văn trong toàn văn: «%s»" % t[:80]
    return None


def mau_so_nguyen(n: int) -> re.Pattern:
    """Mẫu tìm số nguyên trong văn bản, chấp nhận dấu phân cách hàng nghìn («4187», «4,187», «4 187», «4.187»)."""
    ch = str(int(n))
    nhom = []
    while ch:
        nhom.insert(0, ch[-3:])
        ch = ch[:-3]
    return re.compile(r"(?<![\d.,])" + r"[,. ]?".join(nhom) + r"(?![\d]|[.,]\d)")


def so_co_trong(x, van_ban_chuan: str) -> bool:
    if x is None:
        return False
    if isinstance(x, bool):
        return False
    if getattr(van_ban_chuan, "doc_so", "") and so_co_trong(x, van_ban_chuan.doc_so):
        return True
    if isinstance(x, int) or (isinstance(x, float) and float(x).is_integer() and abs(x) >= 100):
        return bool(mau_so_nguyen(int(x)).search(van_ban_chuan))
    for dang in {("%.1f" % x), ("%.2f" % x), ("%g" % x)}:
        if re.search(r"(?<![\d.])" + re.escape(dang) + r"(?!\d)", van_ban_chuan) or \
                re.search(r"(?<![\d,])" + re.escape(dang.replace(".", ",")) + r"(?!\d)", van_ban_chuan):
            return True
    return False


def vn(x: float, chu_so: int = 1) -> str:
    return ("%.*f" % (chu_so, x)).replace(".", ",")


def tinh_tuyet_doi(k: dict, van_ban_chuan: str) -> tuple[dict | None, list[str]]:
    """ARR (điểm %) và NNT/NNH từ số biến cố/cỡ nhánh (ưu tiên) hoặc tỷ lệ % — mọi con số phải CÓ trong toàn văn."""
    loi: list[str] = []
    ti_le = {}
    for nhanh in ("can_thiep", "chung"):
        v = k.get(nhanh) or {}
        bc, n, pct = v.get("bien_co"), v.get("n"), v.get("ty_le_pct")
        if isinstance(bc, int) and isinstance(n, int) and n > 0 and 0 <= bc <= n:
            for so in (bc, n):
                if not so_co_trong(so, van_ban_chuan):
                    loi.append("%s: số %s không có trong toàn văn" % (nhanh, so))
            r = 100.0 * bc / n
            if isinstance(pct, (int, float)) and abs(float(pct) - r) > 0.15:
                loi.append("%s: tỷ lệ %s%% lệch số biến cố/cỡ nhánh (%.2f%%)" % (nhanh, pct, r))
            ti_le[nhanh] = r
        elif isinstance(pct, (int, float)) and 0 <= float(pct) <= 100:
            if not so_co_trong(float(pct), van_ban_chuan):
                loi.append("%s: tỷ lệ %s%% không có trong toàn văn" % (nhanh, pct))
            ti_le[nhanh] = float(pct)
        else:
            loi.append("%s: thiếu số biến cố/cỡ nhánh hoặc tỷ lệ" % nhanh)
    if loi:
        return None, loi
    arr = ti_le["chung"] - ti_le["can_thiep"]
    ra = {"ty_le_can_thiep_pct": round(ti_le["can_thiep"], 2), "ty_le_chung_pct": round(ti_le["chung"], 2),
          "arr_diem_pct": round(arr, 2)}
    if abs(arr) >= 0.05:
        ra["nnt" if arr > 0 else "nnh"] = math.ceil(100.0 / abs(arr))
    return ra, []


def chu_tuyet_doi(k: dict, tinh: dict) -> str:
    """Câu hiệu số tuyệt đối nối vào `effectText` (nhận diện được ở bảng đo): so hai nhóm, chênh bao nhiêu, NNT/NNH nghĩa là gì, rồi mới khai
    là máy tính. Kết cục ở đây là biến cố XẤU (`tinh_tuyet_doi` lấy nhóm chứng trừ nhóm can thiệp)."""
    ten = str(k.get("ket_cuc") or "kết cục chính").strip()
    cau = "%s: %s%% so với %s%%" % (ten[:1].upper() + ten[1:], vn(tinh["ty_le_can_thiep_pct"]), vn(tinh["ty_le_chung_pct"]))
    if k.get("thoi_gian"):
        cau += " sau %s" % str(k["thoi_gian"]).strip()
    cau += ", chênh %s điểm phần trăm" % vn(abs(tinh["arr_diem_pct"]))
    if "nnt" in tinh:
        cau += "; NNT %d, nghĩa là điều trị khoảng %d người để tránh cho một người" % (tinh["nnt"], tinh["nnt"])
    elif "nnh" in tinh:
        cau += "; NNH %d, nghĩa là cứ khoảng %d người dùng thì thêm một người gặp" % (tinh["nnh"], tinh["nnh"])
    if k.get("vi_tri"):
        cau += " (%s)" % str(k["vi_tri"]).strip()
    return cau + "." + NHAN_MAY_TINH


def _noi_cau(cu: str, moi: str) -> str:
    """Nối câu mới vào chữ sẵn có của mục thành câu riêng."""
    return moi if not cu else cu + (" " if cu[-1] in ".!?)" else ". ") + moi


# ───────────────────────── xếp hạng theo thuật toán công bố ─────────────────────────

def mien_cua(dv: dict) -> dict:
    """Bộ miền RoB 2 của một đơn vị: song song (5 miền) · bắt chéo (thêm miền S) · cụm (thêm miền 1b)."""
    return THIET_KE_ROB.get(dv.get("thiet_ke"), TEN_MIEN_ROB)


def tong_the_rob2(mien: dict, ten_mien: dict = TEN_MIEN_ROB) -> tuple[set, str]:
    """(tập mức tổng thể HỢP LỆ, mức gợi ý) theo thuật toán RoB 2: có miền «cao» ⇒ cao; mọi miền «thấp» ⇒ thấp; còn lại
    «có quan ngại», hoặc «cao» nếu nhiều miền quan ngại làm giảm đáng kể độ tin cậy (phán đoán người chấm)."""
    ma = [str((mien.get(k) or {}).get("muc")) for k in ten_mien]
    if "h" in ma:
        return {"h"}, "h"
    if all(m == "l" for m in ma):
        return {"l"}, "l"
    return {"s", "h"}, "s"


def xep_amstar2(tra_loi: dict) -> tuple[str, int, int]:
    """(xếp hạng, số lỗi then chốt, số điểm yếu không then chốt) — Shea 2017: «không» ở câu then chốt = lỗi then chốt."""
    loi_tc = sum(1 for k, v in tra_loi.items() if int(k) in AMSTAR_THEN_CHOT and v == "khong")
    yeu = sum(1 for k, v in tra_loi.items() if int(k) not in AMSTAR_THEN_CHOT and v == "khong")
    if loi_tc > 1:
        return "rat_thap", loi_tc, yeu
    if loi_tc == 1:
        return "thap", loi_tc, yeu
    return ("trung_binh" if yeu > 1 else "cao"), loi_tc, yeu


def diem_mien_agree(diem: dict) -> dict:
    """Điểm miền AGREE II quy về % với MỘT người chấm: (tổng − tối thiểu) / (tối đa − tối thiểu) × 100."""
    ra = {}
    for ten, muc in MIEN_AGREE:
        tong = sum(int(diem[str(m)]) for m in muc)
        ra[ten] = round(100.0 * (tong - len(muc)) / (6 * len(muc)))
    return ra


def tong_the_robins(mien: dict) -> tuple[set, str]:
    """(tập mức tổng thể HỢP LỆ, mức gợi ý) theo thuật toán tổng thể ROBINS-I V2 (20/11/2025): mọi miền thấp ⇒ «thấp, trừ
    quan ngại về nhiễu chưa kiểm soát»; miền nặng nhất trung bình ⇒ trung bình (hoặc nghiêm trọng khi ≥ 2 miền trung bình
    cộng dồn); nặng nhất nghiêm trọng ⇒ nghiêm trọng (hoặc nguy kịch khi ≥ 2 miền nghiêm trọng cộng dồn); có miền nguy kịch
    ⇒ nguy kịch. Miền thiếu/mức lạ ⇒ tập rỗng."""
    ma = [str((mien.get(k) or {}).get("muc")) for k in TEN_MIEN_ROBINS]
    if any(m not in _BAC_ROBINS for m in ma):
        return set(), ""
    bac = [_BAC_ROBINS[m] for m in ma]
    nang = max(bac)
    if nang == 0:
        return {"lc"}, "lc"
    if nang == 3:
        return {"c"}, "c"
    goi_y = "m" if nang == 1 else "s"
    hop_le = {goi_y}
    if bac.count(nang) >= 2:
        hop_le.add("s" if nang == 1 else "c")
    return hop_le, goi_y


# ───────────────────────── kiểm một đơn vị ─────────────────────────

def pmid_muc(it: dict) -> str:
    """PMID của mục theo CÙNG quy ước với bản sao Obsidian (`xuat_obsidian.chuan_pmid`): bỏ tiền tố «PMID:», chỉ nhận chữ
    số; khác ⇒ rỗng (bước kiểm tệp sau đó trượt — fail-closed)."""
    v = re.sub(r"(?i)^pmid[:\s]*", "", str(it.get("pmid") or "").strip())
    return v if re.fullmatch(r"\d{1,9}", v) else ""


def _van_ban_chuan_cua(kho: Path, tep: str) -> str | None:
    f = Path(kho) / tep
    if not f.is_file():
        return None
    return van_ban_de_kiem(" ".join(d for _, d in doan_toan_van(f)))


_HQTD: dict = {}


def _hqtd():
    """Công cụ trích hiệu quả tuyệt đối + cầu nối API + bộ tính — nạp MỘT lần (chỉ khi có đơn vị API)."""
    if not _HQTD:
        T = _nap("trich_hieu_qua_tuyet_doi", TOOLS / "trich_hieu_qua_tuyet_doi.py")
        goc = T.goc_du_lieu()
        _HQTD.update(T=T, API=T.nap_cau_noi(goc), calc=T.nap_bo_tinh(goc))
    return _HQTD


def van_ban_da_gui(dv: dict, kho: Path, tep: str) -> tuple[str | None, str | None]:
    """(chữ thô ĐÃ GỬI Claude API, lỗi). Đơn vị do API lập (`sha` có mặt) được kiểm trên ĐÚNG chữ đã gửi — bóc bằng
    cùng hàm của công cụ trích (`van_ban_gui`: đoạn + dòng bảng, cắt ở trần ký tự) — và chữ đó phải có băm khớp `sha`:
    kho đổi tệp sau lượt gọi ⇒ không đối chiếu được (fail-closed)."""
    f = Path(kho) / tep
    if not f.is_file():
        return None, "không có tệp toàn văn %s" % tep
    vb = _hqtd()["T"].van_ban_khop_bam(f, str(dv.get("sha") or ""))
    if vb is None:
        return None, "toàn văn %s đã đổi từ lúc gửi Claude API (băm khác) — không đối chiếu được" % tep
    return vb[0], None


def kiem_robins_i(dv: dict, vb: str) -> tuple[dict, list[str]]:
    """ROBINS-I V2 (20/11/2025): đủ 6 miền; miền 1 dùng l→`lc` (không bao giờ «thấp» trơn), miền 2–6 không dùng `lc`; có lý
    do; miền xếp thấp phải có trích nguyên văn; tổng thể đúng thuật toán (`tong_the_robins`)."""
    loi, mien = [], dv.get("mien") or {}
    thua = sorted(set(mien) - set(TEN_MIEN_ROBINS))
    if thua:
        loi.append("miền lạ (ROBINS-I V2 có 6 miền D1–D6): %s" % ", ".join(thua))
    for k in TEN_MIEN_ROBINS:
        m = mien.get(k) or {}
        hop = ("lc", "m", "s", "c") if k == "D1" else ("l", "m", "s", "c")
        if m.get("muc") not in hop:
            loi.append("%s: mức «%s» không hợp lệ (%s)" % (k, m.get("muc"), "/".join(hop)))
            continue
        if not str(m.get("ly_do") or "").strip():
            loi.append("%s: thiếu lý do" % k)
        x = kiem_trich(m.get("trich"), vb, bat_buoc=(m.get("muc") in ("l", "lc")))
        if x:
            loi.append("%s: %s" % (k, x))
    hop_le, goi_y = tong_the_robins(mien)
    tt = (dv.get("tong_the") or {}).get("muc")
    if tt not in ("lc", "m", "s", "c"):
        loi.append("tổng thể: mức «%s» không hợp lệ (lc/m/s/c)" % tt)
    elif hop_le and tt not in hop_le:
        loi.append("tổng thể «%s» trái thuật toán ROBINS-I V2 (hợp lệ: %s)" % (tt, "/".join(sorted(hop_le))))
    return {"tong_the_hop_le": sorted(hop_le), "tong_the_goi_y": goi_y}, loi


def kiem_tuyet_doi(dv: dict, it: dict, vb_tho: str, T, calc, co_nguyen_van) -> tuple[dict, list[str]]:
    """Hiệu số tuyệt đối do API trích: MỌI kết cục khai phải đạt bộ kiểm của công cụ trích (`kiem_ket_cuc` — số có trong
    đoạn trích nguyên văn, đoạn trích có trong toàn văn đã gửi, bộ tính clinical_calc, luật không nêu NNT). Câu đề xuất
    dựng TẤT ĐỊNH từ số đã kiểm (`cau_de_xuat`)."""
    ds = dv.get("ket_cuc")
    if not isinstance(ds, list) or not ds:
        return {}, ["thiếu danh sách kết cục"]
    pmid = pmid_muc(it)
    loi, cau = [], []
    for i, kc in enumerate(ds, 1):
        k = T.kiem_ket_cuc(kc, vb_tho, {str(dv.get("item"))}, calc, co_nguyen_van)
        if not k.get("dat"):
            loi.append("kết cục %d: %s" % (i, "; ".join(k.get("loi") or ["không đạt"])[:200]))
        else:
            cau.append(T.cau_de_xuat(k, pmid))
    return {"cau": cau}, loi


def kiem_rob2(dv: dict, vb: str) -> tuple[dict, list[str]]:
    loi, mien = [], dv.get("mien") or {}
    if dv.get("thiet_ke") not in THIET_KE_ROB:
        loi.append("thiết kế «%s» không hỗ trợ (song_song/bat_cheo/cum)" % dv.get("thiet_ke"))
    ten_mien = mien_cua(dv)
    thua = sorted(set(mien) - set(ten_mien))
    if thua:
        loi.append("miền lạ với thiết kế này: %s" % ", ".join(thua))
    for k in ten_mien:
        m = mien.get(k) or {}
        if m.get("muc") not in MUC_ROB:
            loi.append("%s: mức «%s» không hợp lệ (l/s/h)" % (k, m.get("muc")))
            continue
        if not str(m.get("ly_do") or "").strip():
            loi.append("%s: thiếu lý do" % k)
        x = kiem_trich(m.get("trich"), vb, bat_buoc=(m.get("muc") == "l"))
        if x:
            loi.append("%s: %s" % (k, x))
    hop_le, goi_y = tong_the_rob2(mien, ten_mien)
    tt = (dv.get("tong_the") or {}).get("muc")
    if tt not in MUC_ROB:
        loi.append("tổng thể: mức «%s» không hợp lệ" % tt)
    elif tt not in hop_le:
        loi.append("tổng thể «%s» trái thuật toán RoB 2 (hợp lệ: %s)" % (tt, "/".join(sorted(hop_le))))
    return {"tong_the_hop_le": sorted(hop_le), "tong_the_goi_y": goi_y}, loi


def kiem_amstar2(dv: dict, vb: str) -> tuple[dict, list[str]]:
    loi, muc = [], dv.get("muc") or {}
    tra = {}
    for i in range(1, 17):
        m = muc.get(str(i)) or {}
        if m.get("tra_loi") not in TRA_LOI_AMSTAR:
            loi.append("câu %d: trả lời «%s» không hợp lệ" % (i, m.get("tra_loi")))
            continue
        tra[str(i)] = m["tra_loi"]
        x = kiem_trich(m.get("trich"), vb, bat_buoc=m["tra_loi"] in ("co", "mot_phan"))
        if x:
            loi.append("câu %d: %s" % (i, x))
    if loi:
        return {}, loi
    xep, tc, yeu = xep_amstar2(tra)
    return {"xep_hang": xep, "loi_then_chot": tc, "diem_yeu_khong_then_chot": yeu}, []


def la_overview(*chuoi) -> bool:
    """True nếu một trong các chuỗi TỰ GỌI là tổng quan các tổng quan (overview/umbrella/review of reviews)."""
    return any(LA_OVERVIEW.search(str(c or "")) for c in chuoi)


def _loai_quy_pham(it: dict) -> str:
    """`normativeBasis` của mục — chấp nhận chuỗi hoặc đối tượng có khoá `loai`."""
    nb = it.get("normativeBasis")
    if isinstance(nb, dict):
        nb = nb.get("loai")
    return str(nb or "").strip()


def kiem_thiet_ke(dv: dict, vb: str, it: dict, nhan_dien, la_phan_loai=None) -> tuple[dict, list[str]]:
    """Đơn vị sửa nhãn `design`. `nhan_dien(design) -> bool` là `verify_dashboard.design_khong_nhan_dien` (True = ngoài bảng);
    `la_phan_loai(design) -> bool` là `verify_dashboard.la_phan_loai_chinh_thuc` (None = cổng cũ chưa có họ này)."""
    loi = []
    cu, moi = str(dv.get("design_cu") or ""), str(dv.get("design_moi") or "").strip()
    if cu != str(it.get("design") or ""):
        loi.append("design_cu «%s» không khớp nhãn đang có «%s»" % (cu, it.get("design")))
    if not moi:
        loi.append("thiếu design_moi")
    elif moi == str(it.get("design") or ""):
        loi.append("design_moi trùng nhãn đang có")
    elif nhan_dien(moi):
        loi.append("design_moi «%s» ngoài bảng họ của cổng (verify_dashboard.DESIGN_FAMILIES)" % moi)
    if not str(dv.get("ly_do") or "").strip():
        loi.append("thiếu lý do")
    x = kiem_trich(dv.get("trich"), vb, bat_buoc=True)
    if x:
        loi.append("trích: %s" % x)
    elif la_overview(moi) and not la_overview(dv.get("trich")):
        loi.append("nhãn mới là tổng quan các tổng quan nhưng trích dẫn không chứa cụm overview/umbrella review")
    if moi and la_phan_loai is not None and la_phan_loai(moi):
        if not LA_PHAN_LOAI.search(str(dv.get("trich") or "")):
            loi.append("nhãn mới thuộc họ tiêu chuẩn phân loại / định nghĩa chính thức nhưng trích dẫn không chứa cụm "
                       "phân loại/định nghĩa (classification/definition)")
        if _loai_quy_pham(it) != "official-classification":
            loi.append("nhãn mới thuộc họ tiêu chuẩn phân loại / định nghĩa chính thức nhưng mục khai normativeBasis=«%s» — "
                       "cổng chỉ miễn họ này với 'official-classification'" % (_loai_quy_pham(it) or "trống"))
    return {"design_moi": moi}, loi


def kiem_agree2(dv: dict, vb: str) -> tuple[dict, list[str]]:
    loi, muc = [], dv.get("muc") or {}
    diem = {}
    for i in range(1, 24):
        m = muc.get(str(i)) or {}
        d = m.get("diem")
        if not isinstance(d, int) or isinstance(d, bool) or not 1 <= d <= 7:
            loi.append("mục %d: điểm «%s» không hợp lệ (1–7)" % (i, d))
            continue
        diem[str(i)] = d
        x = kiem_trich(m.get("trich"), vb, bat_buoc=d >= 5)
        if x:
            loi.append("mục %d: %s" % (i, x))
    tt = dv.get("tong_the") or {}
    if not isinstance(tt.get("diem"), int) or isinstance(tt.get("diem"), bool) or not 1 <= tt["diem"] <= 7:
        loi.append("đánh giá tổng thể: điểm «%s» không hợp lệ" % tt.get("diem"))
    if tt.get("khuyen_dung") not in KHUYEN_DUNG_AGREE:
        loi.append("đánh giá tổng thể: khuyến dùng «%s» không hợp lệ" % tt.get("khuyen_dung"))
    if loi:
        return {}, loi
    return {"diem_mien_pct": diem_mien_agree(diem)}, []


_SO_RE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)?")


def _so_chuan(s: str) -> str:
    return s.replace(",", ".")


def kiem_etd(etd: dict, data: dict) -> list[str]:
    """EtD: đủ ĐÚNG 12 khoá, độ mạnh hợp lệ, mã ITEM nêu ra phải có, mọi con số (trừ số nguyên ≤ 12) phải có trong DATA."""
    loi = []
    if not isinstance(etd, dict):
        return ["etd không phải đối tượng"]
    thua, thieu = set(etd) - set(KHOA_ETD), [k for k in KHOA_ETD if not str(etd.get(k) or "").strip()]
    if thua:
        loi.append("khoá lạ: %s" % ", ".join(sorted(thua)))
    if thieu:
        loi.append("thiếu khoá: %s" % ", ".join(thieu))
    if etd.get("strength") not in DO_MANH_ETD:
        loi.append("strength «%s» không hợp lệ" % etd.get("strength"))
    blob = json.dumps(data, ensure_ascii=False)
    so_data = {_so_chuan(m.group(0)) for m in _SO_RE.finditer(blob)}
    id_data = {str(it.get("id")) for it in data.get("items") or []}
    for k in KHOA_ETD[:-1]:
        v = str(etd.get(k) or "")
        for ma in re.findall(r"ITEM-\d+", v):
            if ma not in id_data:
                loi.append("%s: %s không có trong dashboard" % (k, ma))
        for m in _SO_RE.finditer(v):
            s = _so_chuan(m.group(0))
            if re.fullmatch(r"\d+", s) and int(s) <= 12:
                continue
            if s not in so_data:
                loi.append("%s: con số «%s» không có trong DATA" % (k, m.group(0)))
    return loi


def kiem_don_vi(dv: dict, kho: Path, doc_dash) -> dict:
    """Kết quả kiểm MỘT đơn vị: {'dat': bool, 'loi': [...], 'tinh': {...}}. `doc_dash(tên) -> DATA`."""
    loi: list[str] = []
    tinh: dict = {}
    data = doc_dash(dv.get("dash", ""))
    if data is None:
        return {"dat": False, "loi": ["không đọc được dashboard %s" % dv.get("dash")], "tinh": {}}
    cc = dv.get("cong_cu")
    if cc == "etd":
        loi = kiem_etd(dv.get("etd"), data)
        return {"dat": not loi, "loi": loi, "tinh": {}}
    it = next((x for x in data.get("items") or [] if x.get("id") == dv.get("item")), None)
    if it is None:
        return {"dat": False, "loi": ["không có %s trong dashboard" % dv.get("item")], "tinh": {}}
    pmid = pmid_muc(it)
    tep = str(dv.get("tep") or "")
    if not re.fullmatch(r"PMID-%s_[A-Za-z0-9.]+" % re.escape(pmid), tep):
        return {"dat": False, "loi": ["tệp «%s» không thuộc PMID %s của mục" % (tep, pmid)], "tinh": {}}
    if dv.get("sha") is not None:
        # Đơn vị do Claude API lập: kiểm trên ĐÚNG chữ đã gửi (băm khớp) — không bóc lại bằng bộ bóc khác.
        tho, ly = van_ban_da_gui(dv, kho, tep)
        if tho is None:
            return {"dat": False, "loi": [ly], "tinh": {}}
        if cc == "tuyet_doi":
            h = _hqtd()
            tinh, loi = kiem_tuyet_doi(dv, it, tho, h["T"], h["calc"], h["API"].co_nguyen_van)
            return {"dat": not loi, "loi": loi, "tinh": tinh}
        vb = van_ban_de_kiem(tho)
    elif cc == "tuyet_doi":
        return {"dat": False, "loi": ["đơn vị tuyet_doi phải mang băm chữ đã gửi API (`sha`)"], "tinh": {}}
    else:
        vb = _van_ban_chuan_cua(kho, tep)
    if not vb:
        return {"dat": False, "loi": ["không đọc được toàn văn %s" % tep], "tinh": {}}
    if cc == "rob2":
        tinh, loi = kiem_rob2(dv, vb)
    elif cc == "amstar2":
        # Đầu toàn văn (tên bài + đầu tóm tắt) — không quét cả bài: phần mở đầu của SR có thể NHẮC tới overview khác.
        if la_overview(it.get("design"), it.get("title"), it.get("source"), vb[:1500]):
            return {"dat": False, "loi": ["mục là TỔNG QUAN CÁC TỔNG QUAN (overview/umbrella review) — AMSTAR-2 chỉ cho tổng "
                                          "quan hệ thống gồm nghiên cứu gốc (Shea 2017); sửa nhãn bằng đơn vị thiet_ke, "
                                          "không chấm AMSTAR-2 cho chính overview"], "tinh": {}}
        tinh, loi = kiem_amstar2(dv, vb)
    elif cc == "thiet_ke":
        vd = _vd(Path(kho).parent)
        tinh, loi = kiem_thiet_ke(dv, vb, it, vd.design_khong_nhan_dien, getattr(vd, "la_phan_loai_chinh_thuc", None))
        return {"dat": not loi, "loi": loi, "tinh": tinh}
    elif cc == "agree2":
        tinh, loi = kiem_agree2(dv, vb)
    elif cc == "robins_i":
        tinh, loi = kiem_robins_i(dv, vb)
    else:
        return {"dat": False, "loi": ["công cụ «%s» không hỗ trợ" % cc], "tinh": {}}
    if dv.get("k11") is not None:
        k = dv.get("k11") or {}
        x = kiem_trich(k.get("trich"), vb, bat_buoc=True)
        if x:
            loi.append("k11: %s" % x)
        t, l2 = tinh_tuyet_doi(k, vb)
        loi += ["k11: " + s for s in l2]
        if t:
            tinh["tuyet_doi"] = t
    return {"dat": not loi, "loi": loi, "tinh": tinh}


# ───────────────────────── lệch chéo: cùng bài · cùng công cụ · kết luận khác ─────────────────────────

TEN_CONG_CU = {"rob2": "RoB 2", "amstar2": "AMSTAR-2", "agree2": "AGREE II", "robins_i": "ROBINS-I V2 (20/11/2025)"}
_MUC_ROB_CHU = {v: k for k, v in TEN_MUC_ROB.items()}
_MUC_ROBINS_CHU = {v: k for k, v in TEN_MUC_ROBINS.items()}
_TEN_HIEN_HANH = re.compile(r"(WebDashboard_.+)_(\d{8})\.html")


def pmid_cua_tep(tep: str) -> str:
    m = re.match(r"PMID-(\d+)_", str(tep or ""))
    return m.group(1) if m else ""


def muc_cua_don_vi(dv: dict, tinh: dict) -> str | None:
    """Kết luận tóm tắt SO SÁNH ĐƯỢC của một đơn vị đạt: RoB 2 → l/s/h · AMSTAR-2 → xếp hạng · AGREE II → «n/7»."""
    cc = dv.get("cong_cu")
    if cc in ("rob2", "robins_i"):
        return (dv.get("tong_the") or {}).get("muc")
    if cc == "amstar2":
        return tinh.get("xep_hang")
    if cc == "agree2":
        d = (dv.get("tong_the") or {}).get("diem")
        return "%s/7" % d if d is not None else None
    return None


def muc_cua_muc(cc: str, it: dict) -> str | None:
    """Cùng phép tóm tắt, đọc từ một mục ĐÃ CÓ trong dashboard; không đọc được ⇒ None («không so được» ≠ «lệch»)."""
    ca = it.get("critical_appraisal")
    if not isinstance(ca, dict) or ca.get("cong_cu") != TEN_CONG_CU.get(cc):
        return None
    kl = str(ca.get("ket_luan") or "")
    if cc == "rob2":
        rob = it.get("rob")
        if isinstance(rob, dict) and rob.get("Tổng thể") in MUC_ROB:
            return rob["Tổng thể"]
        m = re.search("|".join(map(re.escape, _MUC_ROB_CHU)), kl)
        return _MUC_ROB_CHU[m.group(0)] if m else None
    if cc == "amstar2":
        m = re.search(r"Độ tin cậy tổng thể: (Rất thấp|Thấp|Trung bình|Cao)", kl)
        return {v: k for k, v in XEP_AMSTAR.items()}[m.group(1)] if m else None
    if cc == "robins_i":
        m = re.match(r"Tổng thể: (.+)$", kl.strip())
        return _MUC_ROBINS_CHU.get(m.group(1).strip()) if m else None
    m = re.search(r"tổng thể (\d)/7", kl)
    return "%s/7" % m.group(1) if m else None


def ban_hien_hanh(dash: Path) -> list[Path]:
    """Dashboard HIỆN HÀNH: mỗi gốc tên (bỏ hậu tố _YYYYMMDD) giữ bản ngày lớn nhất — bản nối tiếp thay bản trước."""
    moi: dict[str, tuple[str, Path]] = {}
    for f in Path(dash).glob("WebDashboard_*.html"):
        m = _TEN_HIEN_HANH.fullmatch(f.name)
        if m and (m.group(1) not in moi or m.group(2) > moi[m.group(1)][0]):
            moi[m.group(1)] = (m.group(2), f)
    return sorted(f for _, f in moi.values())


class TimLechCheo:
    """Tìm thẩm định đã có của CÙNG bài (PMID) bằng CÙNG công cụ ở dashboard hiện hành KHÁC chủ đề, kết luận khác.
    Chỉ đặt cạnh — không đoán bên nào đúng, không chặn."""

    def __init__(self, dash: Path, doc_dashboard):
        self.dash, self.doc = Path(dash), doc_dashboard
        self._hh: list[Path] | None = None
        self._chu: dict[Path, str] = {}
        self._data: dict[Path, dict | None] = {}

    def _goc(self, ten: str) -> str:
        m = _TEN_HIEN_HANH.fullmatch(str(ten or ""))
        return m.group(1) if m else str(ten or "")

    def tim(self, dv: dict, muc_moi: str | None) -> list[dict]:
        cc, pmid = dv.get("cong_cu"), pmid_cua_tep(dv.get("tep"))
        if cc not in TEN_CONG_CU or not pmid or muc_moi is None:
            return []
        if self._hh is None:
            self._hh = ban_hien_hanh(self.dash)
        ra, goc_minh, dau = [], self._goc(dv.get("dash")), "PMID-%s_" % pmid
        for f in self._hh:
            if self._goc(f.name) == goc_minh:
                continue
            if f not in self._chu:
                self._chu[f] = f.read_text(encoding="utf-8", errors="ignore")
            if pmid not in self._chu[f] or "critical_appraisal" not in self._chu[f]:
                continue
            if f not in self._data:
                self._data[f] = self.doc(f)
            for it in (self._data[f] or {}).get("items") or []:
                ca = it.get("critical_appraisal")
                if not isinstance(ca, dict):
                    continue
                if pmid_muc(it) != pmid and not str(ca.get("tep_da_doc") or "").startswith(dau):
                    continue
                m = muc_cua_muc(cc, it)
                if m is not None and m != muc_moi:
                    ra.append({"dashboard": f.name, "item": it.get("id"), "ket_luan": ca.get("ket_luan", ""),
                               "nguoi_danh_gia": ca.get("nguoi_danh_gia", ""), "ngay": ca.get("ngay", "")})
        return ra


def lech_trong_tep(cac: list[tuple[dict, str | None]]) -> dict[int, list[dict]]:
    """Lệch GIỮA các đơn vị đạt của cùng tệp kết quả: cùng PMID + công cụ, kết luận khác ⇒ {chỉ số: [đơn vị kia]}."""
    ra: dict[int, list[dict]] = {}
    for i, (a, ma) in enumerate(cac):
        for j, (b, mb) in enumerate(cac):
            if i != j and ma is not None and mb is not None and ma != mb and a.get("cong_cu") == b.get("cong_cu") \
                    and pmid_cua_tep(a.get("tep")) and pmid_cua_tep(a.get("tep")) == pmid_cua_tep(b.get("tep")):
                ra.setdefault(i, []).append({"dashboard": b.get("dash"), "item": b.get("item"),
                                             "ket_luan": "(cùng tệp kết quả) %s" % mb, "nguoi_danh_gia": "",
                                             "ngay": ""})
    return ra


# ───────────────────────── ghi bản nối tiếp (JS-aware) ─────────────────────────

def _quet(js: str, i: int, dong: str) -> int:
    """Từ vị trí `i` (ngay sau ký tự mở), trả vị trí ký tự `dong` khớp ở CÙNG tầng — bỏ qua chuỗi '…' "…" `…` và chú thích."""
    sau = 0
    n = len(js)
    while i < n:
        c = js[i]
        if c in "'\"`":
            q = c
            i += 1
            while i < n and js[i] != q:
                i += 2 if js[i] == "\\" else 1
        elif js.startswith("//", i):
            j = js.find("\n", i)
            i = n if j < 0 else j
        elif js.startswith("/*", i):
            j = js.find("*/", i + 2)
            i = n if j < 0 else j + 1
        elif c in "{[(":
            sau += 1
        elif c in "}])":
            if sau == 0:
                if c != dong:
                    raise ValueError("ngoặc lệch tại %d" % i)
                return i
            sau -= 1
        i += 1
    raise ValueError("không thấy ngoặc đóng")


def cac_khoa(js: str, mo: int) -> dict[str, tuple[int, int, int]]:
    """Khoá tầng trên cùng của object bắt đầu ở `mo` ('{'): {tên: (đầu khoá, đầu giá trị, cuối giá trị)}."""
    dong = _quet(js, mo + 1, "}")
    ra: dict[str, tuple[int, int, int]] = {}
    i = mo + 1
    while i < dong:
        m = re.compile(r"\s*(?://[^\n]*\n\s*|/\*.*?\*/\s*)*(?:([A-Za-z_$][\w$]*)|'([^']*)'|\"([^\"]*)\")\s*:", re.S)\
            .match(js, i)
        if not m:
            break
        ten = m.group(1) or m.group(2) or m.group(3)
        vt = m.end()
        j = vt
        while j < dong:
            c = js[j]
            if c in "'\"`":
                q = c
                j += 1
                while j < dong and js[j] != q:
                    j += 2 if js[j] == "\\" else 1
            elif js.startswith("//", j):
                j = js.find("\n", j)
            elif js.startswith("/*", j):
                j = js.find("*/", j + 2) + 1
            elif c in "{[(":
                j = _quet(js, j + 1, {"{": "}", "[": "]", "(": ")"}[c])
            elif c == ",":
                break
            j += 1
        cuoi = j
        while cuoi > vt and js[cuoi - 1] in " \t\r\n":
            cuoi -= 1
        ra[ten] = (m.start(1) if m.group(1) else m.start(), vt, cuoi)
        i = j + 1
    return ra


def vi_tri_data(html: str) -> int:
    i = html.find("const DATA")
    if i < 0:
        raise ValueError("không có khối const DATA")
    return html.index("{", i)


def cac_muc(html: str) -> dict[str, int]:
    """{id: vị trí '{' của object mục} trong mảng `items` của DATA."""
    mo = vi_tri_data(html)
    k = cac_khoa(html, mo)
    if "items" not in k:
        raise ValueError("DATA không có items")
    a = html.index("[", k["items"][1])
    dong = _quet(html, a + 1, "]")
    ra = {}
    i = a + 1
    while i < dong:
        if html[i] == "{":
            kk = cac_khoa(html, i)
            if "id" in kk:
                v = html[kk["id"][1]:kk["id"][2]].strip().strip("'\"")
                ra[v] = i
            i = _quet(html, i + 1, "}") + 1
            continue
        if html[i] in "'\"`":
            q = html[i]
            i += 1
            while i < dong and html[i] != q:
                i += 2 if html[i] == "\\" else 1
        i += 1
    return ra


def gia_tri_js(v) -> str:
    return json.dumps(v, ensure_ascii=False).replace("</", "<\\/")


def dat_khoa(html: str, mo: int, ten: str, gia_tri, sau_khoa: str = "id") -> str:
    """Đặt `ten: gia_tri` trong object mở ở `mo`: có khoá ⇒ thay giá trị; chưa có ⇒ chèn NGAY SAU khoá `sau_khoa` (mục phải
    MỞ ĐẦU bằng `id` — bộ tách mục của cổng nhận diện mục theo `{id:'…'`)."""
    k = cac_khoa(html, mo)
    s = gia_tri_js(gia_tri)
    if ten in k:
        _, vt, cuoi = k[ten]
        return html[:vt] + s + html[cuoi:]
    if sau_khoa not in k:
        raise ValueError("object không có khoá %s để chèn sau" % sau_khoa)
    cuoi = k[sau_khoa][2]
    phay = html.index(",", cuoi) if html[cuoi:].lstrip().startswith(",") else None
    if phay is None:
        return html[:cuoi] + ", " + ten + ":" + s + html[cuoi:]
    return html[:phay + 1] + " " + ten + ":" + s + "," + html[phay + 1:]


def them_vao_mang(html: str, mo_obj: int, ten: str, phan_tu) -> str:
    """Nối `phan_tu` vào cuối mảng `ten` (tầng trên cùng của object ở `mo_obj`); không có mảng ⇒ giữ nguyên."""
    k = cac_khoa(html, mo_obj)
    if ten not in k or not html[k[ten][1]:].lstrip().startswith("["):
        return html
    a = html.index("[", k[ten][1])
    dong = _quet(html, a + 1, "]")
    trong = html[a + 1:dong].strip()
    them = ("," if trong and not trong.endswith(",") else "") + " " + gia_tri_js(phan_tu)
    return html[:dong].rstrip() + them + html[dong:]


def ten_noi_tiep(ten: str, ngay: str) -> str:
    if not re.search(r"_\d{8}\.html?$", ten):
        raise ValueError("tên dashboard không mang ngày: %s" % ten)
    return re.sub(r"_\d{8}(\.html?)$", "_%s\\1" % ngay, ten)


def doi_cho_muc(it: dict, dv: dict, kq: dict, ngay_vn: str, co_toan_van: bool, nguoi: str,
                nhan_flag: str = NHAN_FLAG) -> dict:
    """Các trường MỚI cho một mục từ kết quả đạt (không đụng decision/gradeLevel/gradeSource). `nhan_flag` (có «%s» cho
    ngày) nói AI lập đơn vị — mặc định «trong phiên»; lượt Claude API ghi nhãn riêng nêu mô hình."""
    cc, tinh = dv["cong_cu"], kq.get("tinh") or {}
    doi: dict = {}
    if cc == "tuyet_doi":
        cu = str(it.get("effectText") or "").strip()
        moi = " ".join(tinh.get("cau") or []) + NHAN_MAY_TINH
        doi["effectText"] = _noi_cau(cu, moi)
        nhan = nhan_flag % ngay_vn
        if str(dv.get("model") or "").strip() and str(dv["model"]) not in nhan:
            nhan += " (%s)" % str(dv["model"]).strip()
        cu_flag = str(it.get("flag") or "").strip()
        doi["flag"] = (cu_flag + " · " + nhan) if cu_flag and nhan not in cu_flag else (cu_flag or nhan)
        return doi
    if cc == "thiet_ke":
        nhan = NHAN_THIET_KE % (ngay_vn, it.get("design"), dv["design_moi"].strip())
        cu_flag = str(it.get("flag") or "").strip()
        return {"design": dv["design_moi"].strip(), "flag": (cu_flag + " · " + nhan) if cu_flag else nhan}
    ten_cc = TEN_CONG_CU[cc]
    # Đơn vị tự khai người chấm (lượt Claude API nêu mô hình) thắng người chấm chung của tệp kết quả.
    ca = {"cong_cu": ten_cc, "nguoi_danh_gia": str(dv.get("nguoi_danh_gia") or "").strip() or nguoi, "ngay": ngay_vn,
          "tep_da_doc": dv.get("tep")}
    if cc == "rob2":
        mien = dv["mien"]
        ten_mien = mien_cua(dv)
        rob = {ten_mien[k]: mien[k]["muc"] for k in ten_mien}
        rob["Tổng thể"] = dv["tong_the"]["muc"]
        doi["rob"] = rob
        ca["ket_cuc_danh_gia"] = dv.get("ket_cuc", "")
        ca["ket_luan"] = "Tổng thể: %s" % TEN_MUC_ROB[dv["tong_the"]["muc"]]
        if dv.get("thiet_ke") in NHAN_THIET_KE_ROB:
            ca["thiet_ke"] = NHAN_THIET_KE_ROB[dv["thiet_ke"]]
        ca["mien"] = {ten_mien[k]: {"muc": TEN_MUC_ROB[mien[k]["muc"]], "ly_do": mien[k].get("ly_do", ""),
                                        "trich": mien[k].get("trich", ""), "vi_tri": mien[k].get("vi_tri", "")}
                      for k in ten_mien}
        ca["ly_do_tong_the"] = dv["tong_the"].get("ly_do", "")
    elif cc == "robins_i":
        mien = dv["mien"]
        ca["ket_cuc_danh_gia"] = dv.get("ket_cuc", "")
        ca["ket_luan"] = "Tổng thể: %s" % TEN_MUC_ROBINS[dv["tong_the"]["muc"]]
        ca["mien"] = {TEN_MIEN_ROBINS[k]: {"muc": TEN_MUC_ROBINS[mien[k]["muc"]], "ly_do": mien[k].get("ly_do", ""),
                                           "trich": mien[k].get("trich", ""), "vi_tri": mien[k].get("vi_tri", "")}
                      for k in TEN_MIEN_ROBINS}
        ca["ly_do_tong_the"] = dv["tong_the"].get("ly_do", "")
    elif cc == "amstar2":
        ca["ket_luan"] = "Độ tin cậy tổng thể: %s (lỗi then chốt %d · điểm yếu không then chốt %d; xếp theo Shea 2017)" % (
            XEP_AMSTAR[tinh["xep_hang"]], tinh["loi_then_chot"], tinh["diem_yeu_khong_then_chot"])
        ca["cau"] = dv["muc"]
    else:
        ca["ket_luan"] = "Đánh giá tổng thể %d/7 · khuyến dùng: %s" % (
            dv["tong_the"]["diem"], KHUYEN_DUNG_AGREE[dv["tong_the"]["khuyen_dung"]])
        ca["diem_mien_pct"] = tinh["diem_mien_pct"]
        ca["muc"] = dv["muc"]
        ca["ly_do_tong_the"] = dv["tong_the"].get("ly_do", "")
    if kq.get("lech_cheo"):
        ca["dat_canh"] = [dict(x) for x in kq["lech_cheo"]]
    doi["critical_appraisal"] = ca
    if co_toan_van:
        doi["appraisalCompleteness"] = "full"
    if "tuyet_doi" in tinh:
        cu = str(it.get("effectText") or "").strip()
        doi["effectText"] = _noi_cau(cu, chu_tuyet_doi(dv["k11"], tinh["tuyet_doi"]))
        ca["tuyet_doi"] = dict(tinh["tuyet_doi"], ket_cuc=dv["k11"].get("ket_cuc", ""),
                               thoi_gian=dv["k11"].get("thoi_gian", ""), trich=dv["k11"].get("trich", ""),
                               vi_tri=dv["k11"].get("vi_tri", ""))
    nhan = nhan_flag % ngay_vn
    cu_flag = str(it.get("flag") or "").strip()
    doi["flag"] = (cu_flag + " · " + nhan) if cu_flag and nhan not in cu_flag else (cu_flag or nhan)
    return doi


def _noi_phan_moi(cu: str, a: str, b: str) -> str:
    """Nối phần MỚI của hai giá trị cùng mở đầu bằng giá trị cũ `cu` (mỗi đơn vị nối «cũ · mới»); phần trùng chỉ giữ một."""
    them = []
    for f in (a, b):
        x = f[len(cu):].lstrip(" ·") if cu and f.startswith(cu) else f
        if x and x not in them:
            them.append(x)
    return " · ".join(x for x in [cu] + them if x)


def gop_doi(it: dict, a: dict, b: dict) -> dict:
    """Gộp hai bộ trường mới cho CÙNG một mục (thẩm định · thiet_ke · hiệu số tuyệt đối): `flag` và `effectText` nối phần
    mới của cả hai (không để đơn vị sau xoá phần đơn vị trước đã nối)."""
    ra = dict(a)
    for k, v in b.items():
        if k not in ("flag", "effectText"):
            ra[k] = v
    for k in ("flag", "effectText"):
        if k in a or k in b:
            cu = str(it.get(k) or "").strip()
            ra[k] = _noi_phan_moi(cu, str(a.get(k, cu)), str(b.get(k, cu)))
    return ra


def dung_noi_tiep(html: str, doi_muc: dict[str, dict], etd: dict | None, ngay: str, ghi_chu: str) -> str:
    """HTML bản nối tiếp: đặt trường mới cho từng mục, khối etd (chưa có thì chèn trước `items`), meta.updated, eyebrow và
    `standards.searchSources`. Làm từ CUỐI tệp lên đầu để vị trí phía trước không xê dịch."""
    vi_tri = cac_muc(html)
    for ma in sorted(doi_muc, key=lambda m: -vi_tri[m]):
        for ten, v in doi_muc[ma].items():
            html = dat_khoa(html, cac_muc(html)[ma], ten, v)
    mo = vi_tri_data(html)
    if etd is not None:
        k = cac_khoa(html, mo)
        if "etd" in k:
            raise ValueError("DATA đã có etd — không ghi đè khối EtD có sẵn")
        dau_items = k["items"][0]
        html = html[:dau_items] + "etd:" + gia_tri_js(etd) + ",\n  " + html[dau_items:]
    mo = vi_tri_data(html)
    k = cac_khoa(html, mo)
    if "standards" in k and html[k["standards"][1]:].lstrip().startswith("{"):
        html = them_vao_mang(html, html.index("{", k["standards"][1]), "searchSources", ghi_chu)
    mo = vi_tri_data(html)
    k = cac_khoa(html, mo)
    if "meta" in k:
        mm = html.index("{", k["meta"][1])
        km = cac_khoa(html, mm)
        iso = "%s-%s-%s" % (ngay[:4], ngay[4:6], ngay[6:])
        if "updated" in km:
            html = dat_khoa(html, mm, "updated", iso)
        km = cac_khoa(html, mm)
        if "eyebrow" in km:
            cu = json.loads(_js_chuoi_sang_json(html[km["eyebrow"][1]:km["eyebrow"][2]]))
            dau = cu.split(" · bản nối tiếp")[0]
            ngay_vn = "%s/%s/%s" % (ngay[6:], ngay[4:6], ngay[:4])
            html = dat_khoa(html, mm, "eyebrow", "%s · bản nối tiếp %s (%s)" % (dau, ngay_vn, ghi_chu_ngan(ghi_chu)))
    return html


def ghi_chu_ngan(ghi_chu: str) -> str:
    return ghi_chu.split(" — ")[0]


def _js_chuoi_sang_json(s: str) -> str:
    """Chuỗi JS '…' hoặc "…" ⇒ chuỗi JSON (chỉ cho literal đơn giản như eyebrow)."""
    s = s.strip()
    if s.startswith('"'):
        return s
    if s.startswith("'") and s.endswith("'"):
        noi = s[1:-1].replace("\\'", "'").replace('"', '\\"')
        return '"' + noi + '"'
    raise ValueError("eyebrow không phải chuỗi literal")


def so_khop(cu: dict, moi: dict, doi_muc: dict[str, dict], co_etd: bool) -> list[str]:
    """So DATA cũ và mới: mọi khác biệt phải nằm trong phần định đổi."""
    lech = []
    a, b = copy.deepcopy(cu), copy.deepcopy(moi)
    for d in (a, b):
        (d.get("meta") or {}).pop("updated", None)
        (d.get("meta") or {}).pop("eyebrow", None)
        ss = (d.get("standards") or {})
        if isinstance(ss.get("searchSources"), list):
            ss["searchSources"] = ss["searchSources"][:len((cu.get("standards") or {}).get("searchSources") or [])]
    if co_etd:
        b.pop("etd", None)
    ia = {it.get("id"): it for it in a.get("items") or []}
    ib = {it.get("id"): it for it in b.get("items") or []}
    if list(ia) != list(ib):
        lech.append("danh sách/thứ tự mục đổi")
    for ma, it in ib.items():
        for ten, v in (doi_muc.get(ma) or {}).items():
            if it.get(ten) != v:
                lech.append("%s.%s ghi không đúng giá trị định ghi" % (ma, ten))
            it.pop(ten, None)
            ia.get(ma, {}).pop(ten, None)
    for ma in ia:
        if ia[ma] != ib.get(ma):
            lech.append("%s: trường ngoài phần định đổi bị thay" % ma)
    a.pop("items", None)
    b.pop("items", None)
    if a != b:
        lech.append("phần ngoài items đổi ngoài dự kiến")
    return lech


# ───────────────────────── lệnh ─────────────────────────

def _doc_ket_qua(tep: Path) -> dict:
    d = json.loads(Path(tep).read_text(encoding="utf-8"))
    if not isinstance(d, dict) or not isinstance(d.get("don_vi"), list):
        raise ValueError("tệp kết quả sai khuôn (cần {'don_vi': [...]})")
    return d


def lenh_trich(a) -> int:
    dash = Path(a.dash)
    xo = _xo()
    data, ly = xo.doc_dashboard(dash / a.tep)
    if not data:
        print("⚪ KHÔNG ĐO ĐƯỢC: %s" % ly)
        return MA_KHONG_DO
    it = next((x for x in data.get("items") or [] if x.get("id") == a.item), None)
    if it is None:
        print("⚪ không có %s" % a.item)
        return MA_KHONG_DO
    pmid = pmid_muc(it)
    teps = tep_toan_van(dash / "toan_van_oa", pmid) if pmid else []
    if not teps:
        print("⚪ PMID %s không có tệp toàn văn trong kho" % pmid)
        return MA_KHONG_DO
    f = Path(a.tep_toan_van) if a.tep_toan_van else teps[0]
    if not f.is_absolute():
        f = dash / "toan_van_oa" / f.name
    doan = cat_tai_lieu_tham_khao(doan_toan_van(f))
    chon = chon_doan(doan, a.cong_cu, a.k11, a.toi_da)
    print("# %s · %s · PMID %s · tệp %s (%d/%d đoạn, %d ký tự)" % (a.tep, a.item, pmid, f.name, len(chon), len(doan),
                                                                 sum(len(d) for _, d in chon)))
    print("# tệp khác trong kho: %s" % ", ".join(t.name for t in teps if t != f))
    if a.cau:
        rx = re.compile(a.cau, re.I)
        for vt, d in doan:
            for c in re.split(r"(?<=[.;])\s+(?=[A-Z(])", d):
                if rx.search(c):
                    print("[%s] %s" % (vt, c[:a.dai_cau]))
        return MA_OK
    for vt, d in chon:
        print("[%s] %s" % (vt, d))
    return MA_OK


def lenh_kiem(a) -> int:
    dash = Path(a.dash)
    xo = _xo()
    bo_nho: dict = {}

    def doc_dash(ten: str):
        if ten not in bo_nho:
            bo_nho[ten] = xo.doc_dashboard(dash / ten)[0]
        return bo_nho[ten]
    kq = _doc_ket_qua(Path(a.ket_qua))
    ra, dat, cac = [], 0, []
    tim = TimLechCheo(dash, lambda f: xo.doc_dashboard(f)[0])
    for dv in kq["don_vi"]:
        r = kiem_don_vi(dv, dash / "toan_van_oa", doc_dash)
        muc = muc_cua_don_vi(dv, r["tinh"]) if r["dat"] else None
        cac.append((dv, muc))
        if r["dat"]:
            r["lech_cheo"] = tim.tim(dv, muc)
        ra.append({"dash": dv.get("dash"), "item": dv.get("item"), "cong_cu": dv.get("cong_cu"), **r})
        dat += r["dat"]
        print("%s %-48s %-8s %-8s %s" % ("🟢" if r["dat"] else "🔴", str(dv.get("dash"))[27:75], dv.get("item") or "-",
                                         dv.get("cong_cu"), "; ".join(r["loi"])[:300] or json.dumps(r["tinh"],
                                                                                                    ensure_ascii=False)[:200]))
    for i, ds in lech_trong_tep(cac).items():
        ra[i].setdefault("lech_cheo", []).extend(ds)
    so_lech = 0
    for r in ra:
        for x in r.get("lech_cheo") or []:
            so_lech += 1
            print("⚠ LỆCH CHÉO %s %s (%s): kết luận khác ở %s %s — «%s» — ĐẶT CẠNH, không đoán bên đúng" % (
                str(r.get("dash"))[27:75], r.get("item"), r.get("cong_cu"), x["dashboard"][27:75], x["item"],
                str(x["ket_luan"])[:120]))
    tep_ra = Path(str(a.ket_qua) + ".kiem.json")
    tep_ra.write_text(json.dumps({"ket_qua": ra}, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print("Đạt %d/%d đơn vị%s · ghi %s" % (dat, len(ra), (" · %d lệch chéo (đặt cạnh)" % so_lech) if so_lech else "",
                                          tep_ra.name))
    return MA_OK if dat == len(ra) else MA_KHONG_DAT


def lenh_ap_dung(a) -> int:
    dash = Path(a.dash)
    kq = _doc_ket_qua(Path(a.ket_qua))
    nguoi = str(kq.get("nguoi_danh_gia") or "").strip()
    # Nhãn do tệp kết quả khai (lượt Claude API nêu mô hình); phải giữ chỗ «%s» cho ngày — sai khuôn ⇒ từ chối.
    nhan_flag = str(kq.get("nhan_flag") or NHAN_FLAG)
    nhan_etd = str(kq.get("nhan_etd") or NHAN_ETD)
    if nhan_flag.count("%s") != 1 or nhan_etd.count("%s") != 1 or "chưa qua người kiểm" not in nhan_flag \
            or "cần bác sĩ" not in nhan_etd:
        print("🔴 nhan_flag/nhan_etd phải có đúng một «%s» (ngày) và nói rõ «chưa qua người kiểm» / «cần bác sĩ»")
        return MA_KHONG_DAT
    if not nguoi:
        print("🔴 tệp kết quả thiếu «nguoi_danh_gia»")
        return MA_KHONG_DAT
    xo = _xo()
    vd = _vd(dash)
    ngay = a.ngay
    ngay_vn = "%s/%s/%s" % (ngay[6:], ngay[4:6], ngay[:4])
    ghi_chu = str(kq.get("ghi_chu_nguon") or "").strip() or (
        "Lượt nối tiếp %s — thẩm định máy trong phiên (không tìm nguồn mới, không gọi Claude API); không đổi quyết định/"
        "mức chứng cứ" % ngay_vn)
    nhom: dict[str, list] = {}
    for dv in kq["don_vi"]:
        nhom.setdefault(dv.get("dash"), []).append(dv)
    tim_lech = TimLechCheo(dash, lambda f: xo.doc_dashboard(f)[0])
    ma = MA_OK
    for ten, ds in nhom.items():
        goc = dash / ten
        data, ly = xo.doc_dashboard(goc)
        if not data:
            print("⚪ %s: %s" % (ten, ly))
            ma = MA_KHONG_DO
            continue
        doi_muc: dict[str, dict] = {}
        da_co: dict[str, set] = {}
        etd = None
        bo_qua = []
        dat_ds = []
        for dv in ds:
            r = kiem_don_vi(dv, dash / "toan_van_oa", lambda _t, _d=data: _d)
            if not r["dat"]:
                bo_qua.append("%s/%s: %s" % (dv.get("item") or "etd", dv.get("cong_cu"), "; ".join(r["loi"])[:160]))
                continue
            dat_ds.append((dv, r))
        cac = [(dv, muc_cua_don_vi(dv, r["tinh"])) for dv, r in dat_ds]
        trong_tep = lech_trong_tep(cac)
        for i, (dv, r) in enumerate(dat_ds):
            r["lech_cheo"] = tim_lech.tim(dv, cac[i][1]) + trong_tep.get(i, [])
            if dv["cong_cu"] == "etd":
                etd = dict(dv["etd"])
                etd["recommendation"] = str(etd["recommendation"]).rstrip() + nhan_etd % ngay_vn
                continue
            it = next(x for x in data["items"] if x.get("id") == dv["item"])
            if dv["cong_cu"] in TEN_CONG_CU and (it.get("critical_appraisal") or
                                                 (dv["cong_cu"] == "rob2" and it.get("rob"))):
                bo_qua.append("%s: đã có thẩm định (critical_appraisal/rob) — KHÔNG ghi đè; đặt cạnh qua lượt khác"
                              % dv["item"])
                continue
            pmid = pmid_muc(it)
            co_tv = bool(pmid) and bool(vd.co_toan_van_trong_kho(pmid, dash / "toan_van_oa"))
            loai = dv["cong_cu"] if dv["cong_cu"] in ("thiet_ke", "tuyet_doi") else "tham_dinh"
            if loai in da_co.setdefault(dv["item"], set()):
                bo_qua.append("%s: hai đơn vị %s cùng mục — chỉ nhận đơn vị đầu" % (dv["item"], loai))
                continue
            da_co[dv["item"]].add(loai)
            doi = doi_cho_muc(it, dv, r, ngay_vn, co_tv, nguoi, nhan_flag)
            if dv["item"] in doi_muc:
                doi_muc[dv["item"]] = gop_doi(it, doi_muc[dv["item"]], doi)
            else:
                doi_muc[dv["item"]] = doi
        ten_moi = ten_noi_tiep(ten, ngay)
        moi = dash / ten_moi
        print("== %s → %s: %d mục%s%s" % (ten, ten_moi, len(doi_muc), " + EtD" if etd else "",
                                         (" · bỏ qua: " + " | ".join(bo_qua)) if bo_qua else ""))
        for m, d in doi_muc.items():
            print("   %s: %s" % (m, ", ".join(sorted(d))))
        if bo_qua:
            ma = MA_KHONG_DAT
        if not doi_muc and etd is None:
            continue
        if moi.exists():
            print("⛔ %s đã có — không ghi đè" % ten_moi)
            ma = MA_TU_CHOI
            continue
        html_moi = dung_noi_tiep(goc.read_text(encoding="utf-8"), doi_muc, etd, ngay, ghi_chu)
        if not a.ghi:
            continue
        moi.write_text(html_moi, encoding="utf-8", newline="")
        data_moi, ly2 = xo.doc_dashboard(moi)
        lech = ["không đọc lại được: %s" % ly2] if not data_moi else so_khop(data, data_moi, doi_muc, etd is not None)
        if etd is not None and data_moi and data_moi.get("etd") != etd:
            lech.append("etd ghi không đúng")
        if lech:
            moi.unlink()
            print("🔴 bản ghi lệch ⇒ đã xoá %s: %s" % (ten_moi, "; ".join(lech)[:400]))
            ma = MA_KHONG_DAT
        else:
            print("🟢 đã ghi %s (đọc lại khớp từng trường)" % ten_moi)
    if not a.ghi:
        print("(chạy khô — thêm --ghi để ghi bản nối tiếp)")
    return ma


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Thẩm định trong phiên — trích đoạn, kiểm tất định, ghi bản nối tiếp")
    sub = p.add_subparsers(dest="lenh", required=True)
    t = sub.add_parser("trich")
    t.add_argument("--dash", default=str(REPO / "EBM-Dashboards"))
    t.add_argument("--tep", required=True)
    t.add_argument("--item", required=True)
    t.add_argument("--cong-cu", required=True, choices=("rob2", "amstar2", "agree2", "robins_i"))
    t.add_argument("--k11", action="store_true")
    t.add_argument("--toi-da", type=int, default=12000)
    t.add_argument("--tep-toan-van", default="")
    t.add_argument("--cau", default="", help="biểu thức chính quy: chỉ in CÂU khớp (toàn bộ văn bản, kể cả đoạn không được chọn)")
    t.add_argument("--dai-cau", type=int, default=400)
    k = sub.add_parser("kiem")
    k.add_argument("--dash", default=str(REPO / "EBM-Dashboards"))
    k.add_argument("--ket-qua", required=True)
    d = sub.add_parser("ap-dung")
    d.add_argument("--dash", default=str(REPO / "EBM-Dashboards"))
    d.add_argument("--ket-qua", required=True)
    d.add_argument("--ngay", required=True, help="YYYYMMDD — ngày trong tên bản nối tiếp")
    d.add_argument("--ghi", action="store_true")
    a = p.parse_args(argv)
    if a.lenh == "ap-dung" and not re.fullmatch(r"20\d{6}", a.ngay):
        p.error("--ngay phải dạng YYYYMMDD")
    if not Path(a.dash).is_dir():
        print("⚪ KHÔNG ĐO ĐƯỢC: không thấy thư mục %s" % a.dash)
        return MA_KHONG_DO
    return {"trich": lenh_trich, "kiem": lenh_kiem, "ap-dung": lenh_ap_dung}[a.lenh](a)


if __name__ == "__main__":
    sys.exit(main())
