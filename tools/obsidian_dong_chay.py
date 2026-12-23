#!/usr/bin/env python3
"""Trang «Dòng chảy chứng cứ» của vault Obsidian — mô hình sáu khâu của thực hành lâm sàng dựa trên chứng cứ (05/12/2026).

Vì sao có (bác sĩ 05/12/2026, nguyên văn): «Kết nối hệ thống với Endnote,Obsidian  giúp tạo thành mô hình tư duy hệ thống của
Evidence-Based Clinical Practice, nơi không chỉ "đọc bài báo" mà hiểu toàn bộ dòng chảy từ việc tạo ra chứng cứ, đánh giá chất
lượng chứng cứ, chuyển hóa thành hướng dẫn điều trị, đến tác động cuối cùng trên người bệnh và cho một nghiên cứu y khoa đạt
chuẩn.Với những khoảng trống được phát hiện từ đó hãy giúp tôi lấp những khoảng trống đó một cách tốt nhất;Hãy kiểm tra và thực
hiện những vấn đề tôi đưa ra»

Sáu khâu, mỗi khâu đo trên dữ liệu THẬT của hệ (không phải sơ đồ giáo khoa):
  ① Tạo chứng cứ — họ thiết kế của từng mục dashboard (cùng bảng họ của cổng `verify_dashboard.DESIGN_FAMILIES`, khớp tiền tố)
  ② Thẩm định    — GRADE; trường thẩm định có cấu trúc theo thiết kế; mức thẩm định của mục «Áp dụng»; kiểm rút bài
  ③ Khuyến cáo   — khối Evidence-to-Decision; quyết định apply/consider/notyet; nguồn lệch giữa các chủ đề hiện hành
  ④ Điểm khám    — thẻ đã duyệt trong sổ cái EBM_MASTER (CÙNG tiêu chí lọc của `tools/tra_diem_kham.py`); cờ đỏ
  ⑤ Người bệnh   — hiệu số tuyệt đối (NNT/ARR…) của mục «Áp dụng»; gói triển khai `implementation/`; số nền chỉ số tác động
  ⑥ Nghiên cứu   — khoảng trống ưu tiên đã/chưa có đề tài trích nguồn; CAPA đang mở — vòng phản hồi về ①

Ranh giới (đọc trước khi sửa):
- Gương ĐỌC MỘT CHIỀU (KN-01): chỉ trình bày; không ghi về sổ cái/dashboard/EndNote; không có ô đánh dấu «đã xong».
- Không phán y khoa: không đổi `decision`/`gradeLevel`, không nói mục nào «nên» áp dụng. Khoảng trống ở đây là khoảng trống ĐO
  ĐƯỢC của dữ liệu (thiếu trường, thiếu thẻ, thiếu số nền) — không phải nhận định lâm sàng.
- Phân loại hiệu số và số nền là «đo theo chữ» (regex trên `effectText`/`effect`, ô Baseline) — trang ghi rõ; không suy ra NNT.
- Không đo được ≠ không có khoảng trống ≠ có: nguồn vắng/hỏng ⇒ ⚪ nói rõ (KN-02, §0.2); không bao giờ in 0 thay cho ⚪.
- Mỗi khoảng trống có cách lấp + lệnh + THẨM QUYỀN: 🤖 máy tự chạy được, miễn phí · 💲 máy làm được nhưng tốn token API ⇒ chờ
  bác sĩ duyệt chi · 👤 thẩm quyền bác sĩ (Cổng B ghi sổ cái, số liệu thật tại đơn vị, chốt đề tài, quyết định cho qua CAPA).
- Hàm dựng THUẦN, tất định (`trang`, `muc_chu_de`, `dem_khoang`); chỉ `doc_so_cai`/`doc_trien_khai`/`van_tay` đọc đĩa, chỉ ĐỌC.
  Không in giờ phút lúc sinh (KN-11).
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple


def _nap_dien_giai():
    """Mô-đun diễn giải nằm cạnh tệp này; đã nạp thì dùng lại. Không nạp được ⇒ ném lỗi (lớp này tắt và bên gọi báo rõ)."""
    ten = "dien_giai_khoang_trong"
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, Path(__file__).with_name(ten + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    try:
        spec.loader.exec_module(mod)
    except Exception:
        sys.modules.pop(ten, None)
        raise
    return mod


DG = _nap_dien_giai()

TEN_TRANG = "Dòng chảy chứng cứ"
TEN_MUC = "Chứng cứ của chủ đề mạnh đến đâu"
LOAI = "chi-muc-dong-chay"
TEP_SO_CAI = Path("EBM_MASTER") / "EBM_MASTER.json"
THU_MUC_GOI = Path("implementation")
TEN_TEP_CHI_SO = "CHI-SO-TAC-DONG.md"
NGUON_DUYET = frozenset({"from_doctor_master", "from_dashboard_master"})   # CÙNG tools/tra_diem_kham.NGUON_DUYET
TIEN_TO_XAC_MINH = "đã xác minh"                                         # CÙNG điều kiện lọc thẻ của tools/tra_diem_kham.main
CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"
TOP_UU_TIEN = 25                    # mặc định = KT.TOP_DE_XUAT (bên gọi truyền giá trị thật)
TOP_CHU_DE_LAP = 12                 # số chủ đề nêu tên cho mỗi khoảng trống 💲 (nhiều khoảng trống nhất trước)

KHAU = (
    ("1", "①", "Tạo chứng cứ", "ai sinh ra con số: thiết kế nghiên cứu, tổng hợp, hướng dẫn"),
    ("2", "②", "Thẩm định", "tin được đến đâu: nguy cơ sai lệch, GRADE, kiểm rút bài"),
    ("3", "③", "Khuyến cáo", "chuyển thành hành động: Evidence-to-Decision, quyết định"),
    ("4", "④", "Điểm khám", "tới tay bác sĩ: thẻ tra được tại phòng khám, cờ đỏ"),
    ("5", "⑤", "Người bệnh", "đổi gì cho người bệnh: hiệu số tuyệt đối, gói triển khai, chỉ số tác động"),
    ("6", "⑥", "Nghiên cứu", "khoảng trống thành đề tài đạt chuẩn — quay về ①"),
)
TEN_KHAU = {k[0]: "%s %s" % (k[1], k[2]) for k in KHAU}

# ── ① Họ thiết kế ────────────────────────────────────────────────────────────────────────────────────────────────────
# Bảng của cổng (`verify_dashboard.DESIGN_FAMILIES`, khớp TIỀN TỐ, không phân biệt hoa/thường). Chốt test giữ HỢP các tiền tố
# dưới đây BẰNG ĐÚNG bảng của cổng — cổng đổi mà quên ở đây ⇒ test đỏ.
HO_CONG = {
    "guideline": ("guideline", "hướng dẫn", "khuyến cáo", "so sánh đa-guideline", "so sánh guideline"),
    "tong_hop": ("meta", "phân tích gộp", "tổng quan hệ thống", "systematic"),
    "rct": ("rct", "thử nghiệm", "trial"),
    "quan_sat": ("cohort", "đoàn hệ", "case-control", "bệnh-chứng", "case series", "ca lâm sàng", "chuỗi ca",
                 "cross-sectional", "cắt ngang"),
    "dong_thuan": ("consensus", "đồng thuận"),
    # Họ «tiêu chuẩn phân loại / định nghĩa chính thức» (cổng 06/12/2026, quyết định bác sĩ Q2 «B: họ riêng cho phân loại»).
    "phan_loai": ("tiêu chuẩn phân loại", "phân loại chính thức", "định nghĩa chính thức",
                  "classification criteria", "official classification", "official definition"),
    "quan_ly": ("nhãn thuốc", "drug label", "tờ hướng dẫn sử dụng", "cảnh báo", "dược cảnh giác", "drug safety",
                "đặc tả nguy cơ", "rà soát an toàn", "kết luận tín hiệu an toàn", "tín hiệu an toàn", "phê duyệt", "regulatory"),
    "co_che": ("pk", "dược động", "cơ chế"),
}
# Ngoài bảng của cổng (cổng CẢNH BÁO mục mô tả, CHẶN mục apply) — chỉ để trình bày; khớp CHỨA, theo thứ tự.
HO_NGOAI = (
    ("chan_doan", re.compile(r"diagnostic|chẩn đoán|độ chính xác", re.I)),
    ("kinh_te", re.compile(r"kinh tế|economic|cost[- ]|markov|cheers", re.I)),
    ("tuong_thuat", re.compile(r"review|tổng quan|tóm lược|scoping", re.I)),
)
TEN_HO = {
    "tong_hop": "Tổng quan hệ thống / phân tích gộp",
    "guideline": "Hướng dẫn / khuyến cáo",
    "rct": "Thử nghiệm ngẫu nhiên",
    "quan_sat": "Quan sát (đoàn hệ, bệnh–chứng, cắt ngang, chuỗi ca)",
    "chan_doan": "Độ chính xác chẩn đoán",
    "dong_thuan": "Đồng thuận chuyên gia",
    "phan_loai": "Tiêu chuẩn phân loại / định nghĩa chính thức",
    "quan_ly": "Nhãn thuốc / cơ quan quản lý / dược cảnh giác",
    "co_che": "Dược động / cơ chế",
    "kinh_te": "Đánh giá kinh tế",
    "tuong_thuat": "Tổng quan tường thuật / phạm vi",
    "khac": "Chưa phân loại",
}
THU_TU_HO = tuple(TEN_HO)
# Công cụ thẩm định ĐÚNG theo thiết kế (CLAUDE.md §1: RoB 2 · ROBINS-I V2/ROBINS-E · QUADAS-3 · AMSTAR-2)
CONG_CU_THAM_DINH = {"rct": "RoB 2", "quan_sat": "ROBINS-I V2 / ROBINS-E", "chan_doan": "QUADAS-3", "tong_hop": "AMSTAR-2"}

GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp", "na": "Không phân hạng", "": "Chưa ghi"}
THU_TU_GRADE = tuple(GRADE)
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc chọn lọc", "notyet": "Chưa đủ thay đổi", "": "Chưa ghi quyết định"}
THU_TU_DEC = tuple(DEC)
RUT = {"da-rut": "🔴 đã rút", "quan-ngai": "🟠 có quan ngại", "da-kiem-con-han": "✅ đã kiểm (còn hạn 30 ngày)",
       "chua-kiem-rut-bai": "⚪ chưa kiểm rút bài"}
THU_TU_RUT = tuple(RUT)

# ── ⑤ Hiệu số (đo theo chữ) ─────────────────────────────────────────────────────────────────────────────────────────
# Viết tắt so khớp PHÂN BIỆT hoa/thường (tránh «md», «rd» trong chữ thường); cụm từ không phân biệt.
RE_TD_VIET_TAT = re.compile(r"\b(?:NN[TH]|ARR|ARI|RD|W?MD)\b")
RE_TD_CUM = re.compile(r"risk difference|chênh lệch nguy cơ|tuyệt đối|điểm phần trăm|/\s?1[.,]?000\b|trên 1[.,]?000|per 1,?000|"
                       r"\d+(?:[.,]\d+)?\s?%\s?(?:so với|vs\.?)\s?\d", re.I)
RE_TG_VIET_TAT = re.compile(r"\b(?:a?RR|RRR|a?OR|a?HR|sHR|IRR|SMD)\b")
RE_TG_CUM = re.compile(r"tỷ số|tỉ số|nguy cơ tương đối|odds ratio|hazard ratio|relative risk|risk ratio", re.I)
HIEU_SO = {"tuyet_doi": "Tuyệt đối (NNT/NNH, ARR, trên 1.000, MD theo đơn vị đo)", "tuong_doi": "Chỉ tương đối (RR/OR/HR/SMD…)",
           "so_khac": "Có số nhưng không phải hiệu số (liều, mức khuyến cáo, tiêu chí…)", "khong_so": "Không có con số"}
THU_TU_HIEU_SO = tuple(HIEU_SO)
CHUA_CO_HIEU_SO = ("so_khac", "khong_so")
# Họ mà nội dung là văn bản CHUẨN MỰC (khuyến cáo, nhãn thuốc, đồng thuận): thiếu hiệu số là bình thường của loại nguồn, nhưng tác
# động trên người bệnh vẫn chưa thấy ⇒ tách thành khoảng trống riêng (K15), không trộn với mục nghiên cứu thiếu hiệu số (K10).
HO_CHUAN_MUC = ("guideline", "quan_ly", "dong_thuan")

# ── ⑤ Gói triển khai + chỉ số ───────────────────────────────────────────────────────────────────────────────────────
RE_DONG_DAU_GOI = re.compile(r"^\[(EVID-\d{4}-\d{3,5})\]\s*(.+?)\s*(?:—\s*GÓI TRIỂN KHAI)?\s*$")
RE_CI = re.compile(r"\bCI-\d+\b")
RE_PMID = re.compile(r"PMID[:\s]*(\d{4,9})")
RE_NEN_CHUA = re.compile(r"\[CẦN|kỳ vọng|đo tháng đầu|chưa đo|chưa có", re.I)
RE_TEP_DASH = re.compile(r"(WebDashboard_[^\s()]+?\.html)")


# ───────────────────────────── dữ liệu vào (bên gọi dựng từ lượt xuất) ─────────────────────────────
@dataclass(frozen=True)
class MucDC:
    idx: int
    dec: str = ""
    grade: str = ""
    ho: str = "khac"
    trong_cong: bool = False          # họ thiết kế thuộc bảng của cổng
    co_tham_dinh: bool = False        # có trường `rob` hoặc `critical_appraisal` (không rỗng)
    muc_tham_dinh: str = ""           # `appraisalCompleteness` nguyên văn ("" = chưa khai)
    hieu_so: str = "khong_so"
    rut: str = "chua-kiem-rut-bai"
    chuan_muc: bool = False           # có `normativeBasis`
    ma: str = ""                      # mã khuyến cáo (ITEM-NN)
    chi_tiet: dict | None = field(default=None, hash=False, compare=False, repr=False)   # mục dashboard nguyên bản


@dataclass(frozen=True)
class ChuDeDC:
    slug: str
    tep: str
    cau_hoi: str = ""
    muc: tuple = ()
    co_etd: bool = False
    co_co_do: bool = False
    the_ban_nay: int | None = None    # thẻ đã duyệt mà tham chiếu dashboard MỚI NHẤT là đúng tệp này; None = không đo được sổ cái
    the_ban_cu: int | None = None     # thẻ đã duyệt của BẢN CŨ hơn cùng lát cắt
    goi: tuple = ()                   # mã gói triển khai gắn chủ đề
    so_kt: int | None = None          # số khoảng trống có mục của chủ đề; None = lớp khoảng trống không đo được
    de_tai: tuple = ()                # tên ghi chú đề tài trích nguồn của chủ đề

    @property
    def so_apply(self) -> int:
        return sum(1 for m in self.muc if m.dec == "apply")


@dataclass(frozen=True)
class DeTaiDC:
    ten: str                          # tên ghi chú đề tài trong vault
    ma: str
    do_duoc: bool = False
    khau_dang_mo: str = ""
    capa_mo: tuple = ()               # mã CAPA chưa ĐÓNG


class KtDC(NamedTuple):
    hang: int
    co_de_tai: bool                   # có đề tài trích nguồn của khoảng trống


@dataclass(frozen=True)
class GoiTK:
    ma: str
    tieu_de: str
    chi_so: tuple = ()
    nguon: tuple = ()                 # PMID ở dòng «Nguồn:»
    bat_dau: str = ""


@dataclass(frozen=True)
class ChiSo:
    ma: str
    ten: str
    loai: str = ""
    nen: str = ""                     # ô Baseline nguyên văn
    co_nen: bool = False


class SoCai(NamedTuple):
    the_theo_tep: dict | None         # {tên tệp dashboard: số thẻ}; None = không đo được
    tep_cua_the: dict                 # {mã thẻ: tên tệp dashboard mới nhất}
    loi: str | None


class TrienKhai(NamedTuple):
    goi: tuple
    chi_so: dict
    loi: str | None                   # None = đọc được (kể cả khi chưa có gói nào)


class Khoang(NamedTuple):
    ma: str
    khau: str
    nhan: str
    cach_lap: str
    lenh: str
    tham_quyen: str                   # 🤖 · 💲 · 👤


THAM_QUYEN = {"🤖": "Máy tự chạy (miễn phí, trong thẩm quyền)", "👤": "Thẩm quyền bác sĩ",
              "💲": "Máy làm được — tốn token API, chờ bác sĩ duyệt chi"}
LENH_NOI_TIEP = "cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/%s --noi-tiep"
# Nạp THƯỜNG (không `--noi-tiep`/`--thay-ban`) GHI THẬT sổ cái ngay — `ingest_dashboard.py` không có chạy khô cho chế độ này
# (`ghi_that = (not che_do_noi_tiep) or args.ap_dung`). Vì vậy lệnh in ra LUÔN kèm `--hub` trỏ BẢN SAO sổ cái: mọi tệp tool
# ghi (sổ, BACKUPS/, nhật ký) đều nằm trong hub ⇒ xem trước không chạm sổ thật. Bỏ `--hub` chỉ sau khi bác sĩ duyệt Cổng B.
HUB_BAN_SAO = "<thư mục tạm chứa BẢN SAO EBM_MASTER.json>"
LENH_NAP = "cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/%s --hub " + HUB_BAN_SAO
# Thẩm định/hiệu số/EtD làm TRONG PHIÊN (bác sĩ 05/12/2026: «Chỉ chạy API Claude khi các công cụ khác không thể thực hiện được
# tác vụ») — phiên đọc toàn văn, Python kiểm trích dẫn/tính điểm/ghi bản nối tiếp.
LENH_TRONG_PHIEN = "`python3 tools/tham_dinh_trong_phien.py` trich → kiem → ap-dung (trong phiên, không gọi Claude API)"
BANG_KHOANG = (
    Khoang("K01", "1", "Mục có thiết kế ngoài bảng họ của cổng (không phân tầng được)",
           "Ghi `design` theo đúng họ bằng đơn vị `thiet_ke` (bản nối tiếp, trích nguyên văn làm căn cứ); tổng quan tường thuật giữ "
           "đúng tên, KHÔNG đổi thành tổng quan hệ thống; overview/umbrella review là «tổng quan hệ thống các tổng quan», không "
           "chấm AMSTAR-2", LENH_TRONG_PHIEN, "🤖"),
    Khoang("K02", "2", "Nghiên cứu gốc / tổng quan hệ thống chưa có trường thẩm định có cấu trúc (`rob`/`critical_appraisal`)",
           "Thẩm định bằng đúng công cụ theo thiết kế (RoB 2 · ROBINS-I V2/ROBINS-E · QUADAS-3 · AMSTAR-2), ưu tiên mục «Áp dụng»",
           LENH_TRONG_PHIEN, "🤖"),
    Khoang("K03", "2", "Mục «Áp dụng» chưa khai mức thẩm định (`appraisalCompleteness`)",
           "Đọc toàn văn rồi khai mức thẩm định (toàn văn bị NXB chặn ⇒ làn Chrome, bác sĩ tự vượt chặn)",
           LENH_TRONG_PHIEN, "🤖"),
    Khoang("K04", "2", "Mục chưa kiểm rút bài trong 30 ngày",
           "Tra lại rút bài — gộp bất đối xứng: nguồn không tra được vẫn ghi «chưa kiểm rút bài»",
           "python3 tools/so_xac_minh_nguon.py --vong 3", "🤖"),
    Khoang("K05", "3", "Chủ đề chưa có khối Evidence-to-Decision",
           "Dựng khối GRADE EtD (10 tiêu chí + khuyến cáo và độ mạnh) — cầu nối chứng cứ → khuyến cáo",
           LENH_TRONG_PHIEN, "🤖"),
    Khoang("K06", "3", "Nguồn có quyết định/hạng chứng cứ khác nhau giữa các chủ đề hiện hành",
           "Đặt cạnh để bác sĩ so — không đoán bên nào đúng, không đổi `decision`", "trang [[Lệch giữa các chủ đề]]", "👤"),
    Khoang("K07", "4", "Chủ đề hiện hành chỉ có thẻ điểm khám ghi nguồn là BẢN CŨ (nội dung có thể đã khớp — chạy khô mới biết)",
           "Nạp nối tiếp vào sổ cái (Cổng B): chạy khô in kế hoạch → bác sĩ duyệt → thêm `--ap-dung`; chạy khô «0 mới · 0 cập "
           "nhật» nghĩa là thẻ đã khớp, chỉ lịch sử còn tên bản cũ",
           LENH_NOI_TIEP % "<tệp>", "👤"),
    Khoang("K08", "4", "Chủ đề hiện hành có mục «Áp dụng» nhưng chưa có thẻ điểm khám",
           "Nạp vào sổ cái (Cổng B). Nạp thường GHI THẬT ngay (không có chạy khô) ⇒ xem trước trên BẢN SAO sổ cái (`--hub`) "
           "→ bác sĩ duyệt → chạy không `--hub`; sau đó `tra_diem_kham.py` trả lời được",
           LENH_NAP % "<tệp>", "👤"),
    Khoang("K09", "4", "Chủ đề chưa có cờ đỏ / ngưỡng chuyển tuyến",
           "Bổ sung `summary.redFlags` có nguồn ở lượt cập nhật nối tiếp", "skill `cap-nhat-chung-cu-y-khoa`", "💲"),
    Khoang("K10", "5", "Mục «Áp dụng» từ nghiên cứu (thử nghiệm, tổng hợp, quan sát…) chưa có hiệu số nhận diện được",
           "Trích hiệu số + 95% CI từ toàn văn (không bịa)", LENH_TRONG_PHIEN, "🤖"),
    Khoang("K11", "5", "Mục «Áp dụng» chỉ có hiệu số tương đối (chưa có NNT/ARR)",
           "Quy ra hiệu số tuyệt đối với nguy cơ nền CÓ NGUỒN (NNT/NNH, ARR trên 1.000)", LENH_TRONG_PHIEN, "🤖"),
    Khoang("K15", "5", "Mục «Áp dụng» là khuyến cáo / nhãn thuốc / đồng thuận chưa kèm hiệu số của chứng cứ nền",
           "Ghi hiệu số tuyệt đối của thử nghiệm/tổng quan làm nền cho khuyến cáo (nhãn an toàn: tần suất biến cố); không có thì ghi "
           "rõ «khuyến cáo dựa trên đồng thuận/cơ chế»", LENH_TRONG_PHIEN, "🤖"),
    Khoang("K12", "5", "Chỉ số tác động của gói triển khai chưa có số nền tại đơn vị",
           "Đếm nền 2 tuần đầu tại phòng khám — số liệu thật của đơn vị, máy không sinh",
           "implementation/CHI-SO-TAC-DONG.md (cột Baseline)", "👤"),
    Khoang("K13", "6", "Khoảng trống ưu tiên chưa có đề tài nào trích nguồn",
           "Bác sĩ chốt đề tài từ khung đề xuất → hệ chạy G0–G10 tới đạt chuẩn",
           "trang đề xuất nghiên cứu → agent `dieu-phoi-nghien-cuu`", "👤"),
    Khoang("K14", "6", "Đề tài có CAPA đang mở (cổng sau bị chặn)",
           "Hoàn tất khắc phục ở đúng khâu rồi đóng CAPA, hoặc bác sĩ quyết cho qua",
           "cd medical-ebm-automation && python3 tools/buoc_dang_mo.py --study <mã>", "👤"),
)
KHOANG = {k.ma: k for k in BANG_KHOANG}


# ───────────────────────────── phân loại (thuần) ─────────────────────────────

_VD_MOD = None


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


def _bo_nhan_don_vi(s: str) -> str:
    """Bỏ họ nhãn «[CẦN … đơn vị / Việt Nam / tại cơ sở …]» khỏi chữ HIỆN (vòng 4, bác sĩ 05/12/2026: «Bỏ dòng xác nhận tại đơn vị
    với tất cả vấn đề tương tự»). Luật ở MỘT nơi — `obsidian_van_de.bo_nhan_don_vi`, nạp theo đường dẫn cạnh tệp này; không nạp
    được ⇒ giữ nguyên chữ (không đoán). Phép ĐO (`RE_NEN_CHUA`) vẫn chạy trên chữ gốc."""
    global _VD_MOD
    if _VD_MOD is None:
        mod = sys.modules.get("obsidian_van_de")      # xuat_obsidian đã nạp cùng tên ⇒ dùng lại, không nạp hai bản
        if mod is None:
            try:
                spec = importlib.util.spec_from_file_location("obsidian_van_de", Path(__file__).with_name("obsidian_van_de.py"))
                mod = importlib.util.module_from_spec(spec)
                sys.modules["obsidian_van_de"] = mod  # dataclass cần mô-đun có mặt trong sys.modules lúc thi hành
                spec.loader.exec_module(mod)
            except Exception:                        # noqa: BLE001 — không nạp được ⇒ giữ chữ gốc, test chốt bắt
                sys.modules.pop("obsidian_van_de", None)
                mod = None
        _VD_MOD = mod if mod is not None and hasattr(mod, "bo_nhan_don_vi") else False
    return _VD_MOD.bo_nhan_don_vi(s) if _VD_MOD else s


def o_so_nen(c) -> str:
    """Ô «Số nền tại đơn vị» của một chỉ số: có số nền ⇒ ✅ + chữ; chưa có ⇒ «⏳ chưa có số nền», kèm ghi chú gốc nếu sau khi bỏ
    nhãn đơn vị vẫn còn chữ."""
    goc = _o(c.nen)
    hien = _bo_nhan_don_vi(goc).lstrip("⏳ ")
    if c.co_nen:
        return "✅ " + (_o(hien, 60) or _o(goc, 60))
    if not goc:
        return "⏳ chưa có số nền — ô trống"
    return "⏳ chưa có số nền" + ((" — " + _o(hien, 60)) if hien.strip() else "")


def ho_thiet_ke(design) -> tuple[str, bool]:
    """(họ, thuộc bảng của cổng?). Bảng của cổng: tiền tố DÀI NHẤT khớp — cùng luật `verify_dashboard.design_khong_nhan_dien`."""
    d = str(design or "").strip().lower()
    if not d:
        return "khac", False
    tot, dai = "", 0
    for ho, tts in HO_CONG.items():
        for t in tts:
            if d.startswith(t) and len(t) > dai:
                tot, dai = ho, len(t)
    if tot:
        return tot, True
    for ho, rx in HO_NGOAI:
        if rx.search(d):
            return ho, False
    return "khac", False


def loai_hieu_so(effect, effect_text) -> str:
    """Loại hiệu số ĐO THEO CHỮ: «tuyet_doi» thắng «tuong_doi» (mục có cả hai đã có con số tuyệt đối cho người bệnh)."""
    phan = [str(effect_text or "")]
    if isinstance(effect, dict):
        phan.extend(str(v) for _, v in sorted(effect.items()) if isinstance(v, (str, int, float)) and not isinstance(v, bool))
    t = " ".join(phan)
    if RE_TD_VIET_TAT.search(t) or RE_TD_CUM.search(t):
        return "tuyet_doi"
    if RE_TG_VIET_TAT.search(t) or RE_TG_CUM.search(t):
        return "tuong_doi"
    if re.search(r"\d", t):
        return "so_khac"
    return "khong_so"


def _co(x) -> bool:
    if isinstance(x, (dict, list, tuple)):
        return bool(x)
    return bool(str(x or "").strip())


def muc_tu_dashboard(it: dict, idx: int, ma_rut: str) -> MucDC:
    """Một mục dashboard → MucDC. `ma_rut` là mã rút bài đã tra (bên gọi dùng CÙNG nguồn rút bài với ghi chú chủ đề)."""
    ho, trong = ho_thiet_ke(it.get("design"))
    return MucDC(idx=idx, dec=str(it.get("decision") or ""), grade=str(it.get("gradeLevel") or ""), ho=ho, trong_cong=trong,
                 co_tham_dinh=_co(it.get("rob")) or _co(it.get("critical_appraisal")),
                 muc_tham_dinh=str(it.get("appraisalCompleteness") or "").strip(),
                 hieu_so=loai_hieu_so(it.get("effect"), it.get("effectText")),
                 rut=ma_rut if ma_rut in RUT else "chua-kiem-rut-bai", chuan_muc=_co(it.get("normativeBasis")),
                 ma=str(it.get("id") or "").strip(), chi_tiet=it)


def co_so_nen(o: str) -> bool:
    """Ô Baseline có SỐ nền đo tại đơn vị (đo theo chữ): có chữ số và không mang nhãn chờ («[CẦN…]», «kỳ vọng», «đo tháng đầu»)."""
    o = str(o or "")
    return bool(re.search(r"\d", o)) and not RE_NEN_CHUA.search(o)


def tep_moi_nhat(history) -> str:
    """Tên tệp dashboard của mục history CUỐI CÙNG có nhắc «WebDashboard_…»; lấy tên ĐẦU TIÊN trong mục đó (với «cập nhật tại
    chỗ theo phiên bản nối tiếp <mới> (…; thay bản <cũ>)» tên đầu là bản mới)."""
    for h in reversed(history if isinstance(history, list) else []):
        m = RE_TEP_DASH.search(str(h.get("change") or "")) if isinstance(h, dict) else None
        if m:
            return m.group(1)
    return ""


# ───────────────────────────── đọc (chỉ ĐỌC) ─────────────────────────────
def doc_so_cai(goc: Path) -> SoCai:
    """Đếm thẻ đã duyệt theo dashboard (tham chiếu MỚI NHẤT trong history). Lọc CÙNG `tra_diem_kham`: provenance ∈ NGUON_DUYET
    và `verification_status` bắt đầu bằng «đã xác minh»."""
    ten = TEP_SO_CAI.as_posix()
    try:
        d = json.loads((Path(goc) / TEP_SO_CAI).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return SoCai(None, {}, "chưa có tệp %s" % ten)
    except (OSError, ValueError) as e:
        return SoCai(None, {}, "không đọc được %s (%s)" % (ten, type(e).__name__))
    the = d.get("evidence_cards") if isinstance(d, dict) else None
    if not isinstance(the, list):
        return SoCai(None, {}, "%s sai khuôn (thiếu danh sách evidence_cards)" % ten)
    dem: Counter = Counter()
    tep_cua: dict = {}
    for c in the:
        if not isinstance(c, dict) or c.get("provenance") not in NGUON_DUYET:
            continue
        if not str(c.get("verification_status") or "").startswith(TIEN_TO_XAC_MINH):
            continue
        tep = tep_moi_nhat(c.get("history"))
        if not tep:
            continue
        dem[tep] += 1
        if c.get("id"):
            tep_cua[str(c["id"])] = tep
    return SoCai(dict(sorted(dem.items())), dict(sorted(tep_cua.items())), None)


def _bang_chi_so(txt: str) -> dict:
    ra: dict = {}
    for dong in txt.splitlines():
        s = dong.strip()
        if not s.startswith("| CI-"):
            continue
        o = [x.strip() for x in s.strip("|").split("|")]
        if len(o) < 6:
            continue
        ma, ten, loai, nen = o[0], o[1], o[2].replace("*", ""), o[5]
        ra[ma] = ChiSo(ma=ma, ten=ten, loai=loai, nen=nen, co_nen=co_so_nen(nen))
    return ra


def _dong_dau(dong: list, dau: str) -> str:
    """Dòng ĐẦU TIÊN bắt đầu bằng `dau` ("" nếu không có)."""
    return next((x for x in dong if x.startswith(dau)), "")


def doc_trien_khai(goc: Path) -> TrienKhai:
    """Gói `implementation/EVID-*.md` + bảng `CHI-SO-TAC-DONG.md`. Một tệp hỏng ⇒ cả lớp ⚪ (không trình bày nửa vời)."""
    th = Path(goc) / THU_MUC_GOI
    if not th.is_dir():
        return TrienKhai((), {}, "chưa có thư mục %s/" % THU_MUC_GOI.as_posix())
    goi = []
    try:
        ds = sorted(th.glob("EVID-*.md"))
    except OSError as e:
        return TrienKhai((), {}, "không liệt kê được %s/ (%s)" % (THU_MUC_GOI.as_posix(), type(e).__name__))
    for f in ds:
        try:
            dong = f.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as e:
            return TrienKhai((), {}, "không đọc được %s (%s)" % (f.name, type(e).__name__))
        m = RE_DONG_DAU_GOI.match(dong[0].strip()) if dong else None
        bd = _dong_dau(dong, "Bắt đầu:")[len("Bắt đầu:"):].split("·")[0].strip()
        goi.append(GoiTK(ma=m.group(1) if m else f.stem, tieu_de=m.group(2) if m else "",   # dòng đầu sai khuôn ⇒ nói rõ, không lặp mã
                         chi_so=tuple(dict.fromkeys(RE_CI.findall(_dong_dau(dong, "Đo bằng:")))),
                         nguon=tuple(dict.fromkeys(RE_PMID.findall(_dong_dau(dong, "Nguồn:")))), bat_dau=bd))
    chi_so: dict = {}
    p = th / TEN_TEP_CHI_SO
    if p.is_file():
        try:
            chi_so = _bang_chi_so(p.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as e:
            return TrienKhai((), {}, "không đọc được %s (%s)" % (TEN_TEP_CHI_SO, type(e).__name__))
    return TrienKhai(tuple(goi), chi_so, None)


def van_tay(goc: Path) -> str:
    """Vân tay đầu vào RIÊNG của lớp này: sổ cái (cỡ + mtime — tệp 16 MB, không băm mỗi lần kiểm) + nội dung gói triển khai."""
    h = hashlib.sha256()
    p = Path(goc) / TEP_SO_CAI
    try:
        st = p.stat()
        h.update(("socai:%d:%d\n" % (st.st_size, st.st_mtime_ns)).encode())
    except OSError:
        h.update(b"socai:vang\n")
    th = Path(goc) / THU_MUC_GOI
    try:
        ds = sorted(list(th.glob("EVID-*.md")) + ([th / TEN_TEP_CHI_SO] if (th / TEN_TEP_CHI_SO).is_file() else []))
    except OSError:
        ds = []
    for f in ds:
        try:
            h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
        except OSError:
            h.update(f.name.encode() + b"\0vang\0")
    return h.hexdigest()[:16]


# ───────────────────────────── đếm khoảng trống (thuần) ─────────────────────────────
def _tat_ca_muc(cds) -> list:
    return [m for cd in cds for m in cd.muc]


def chi_so_dung(tk: TrienKhai | None) -> list:
    """Các chỉ số mà gói triển khai dùng (theo thứ tự mã), kèm định nghĩa nếu có trong bảng chỉ số."""
    if tk is None or tk.loi is not None:
        return []
    ma = sorted({c for g in tk.goi for c in g.chi_so}, key=lambda x: int(x.split("-")[1]))
    return [tk.chi_so.get(c) or ChiSo(ma=c, ten="(chưa định nghĩa trong %s)" % TEN_TEP_CHI_SO) for c in ma]


def thieu_hieu_so(ap: list, *, chuan_muc: bool) -> list:
    """Mục «Áp dụng» chưa có hiệu số nhận diện được, tách theo loại nguồn (chuẩn mực ⇒ K15 · nghiên cứu ⇒ K10). MỘT luật cho
    cả trang tổng lẫn mục trong ghi chú chủ đề."""
    return [m for m in ap if m.hieu_so in CHUA_CO_HIEU_SO and (m.ho in HO_CHUAN_MUC) == chuan_muc]


def dem_khoang(cds: list, *, de_tai: list | None, kts: list | None, trien_khai: TrienKhai | None,
               so_lech: tuple | None, top: int = TOP_UU_TIEN) -> dict:
    """{mã khoảng trống: (số, mẫu)} — None ở «số» = ⚪ không đo được. `so_lech` = (số nguồn lệch, số nguồn ở ≥2 chủ đề)."""
    mm = _tat_ca_muc(cds)
    ap = [m for m in mm if m.dec == "apply"]
    can_td = [m for m in mm if m.ho in CONG_CU_THAM_DINH]
    do_the = bool(cds) and all(cd.the_ban_nay is not None for cd in cds)
    co_ap = [cd for cd in cds if cd.so_apply]
    cs = chi_so_dung(trien_khai)
    ra = {
        "K01": (sum(1 for m in mm if not m.trong_cong), len(mm)),
        "K02": (sum(1 for m in can_td if not m.co_tham_dinh), len(can_td)),
        "K03": (sum(1 for m in ap if not m.muc_tham_dinh), len(ap)),
        "K04": (sum(1 for m in mm if m.rut == "chua-kiem-rut-bai"), len(mm)),
        "K05": (sum(1 for cd in cds if not cd.co_etd), len(cds)),
        "K06": (so_lech[0], so_lech[1]) if so_lech is not None else (None, None),
        "K07": ((sum(1 for cd in cds if cd.the_ban_nay == 0 and (cd.the_ban_cu or 0) > 0), len(cds)) if do_the else (None, len(cds))),
        "K08": ((sum(1 for cd in co_ap if cd.the_ban_nay == 0 and not cd.the_ban_cu), len(co_ap)) if do_the else (None, len(co_ap))),
        "K09": (sum(1 for cd in cds if not cd.co_co_do), len(cds)),
        "K10": (len(thieu_hieu_so(ap, chuan_muc=False)), sum(1 for m in ap if m.ho not in HO_CHUAN_MUC)),
        "K11": (sum(1 for m in ap if m.hieu_so == "tuong_doi"), len(ap)),
        "K15": (len(thieu_hieu_so(ap, chuan_muc=True)), sum(1 for m in ap if m.ho in HO_CHUAN_MUC)),
        "K12":((sum(1 for c in cs if not c.co_nen), len(cs)) if (trien_khai is not None and trien_khai.loi is None) else (None, None)),
        "K13": ((sum(1 for k in kts if k.hang <= top and not k.co_de_tai), min(top, len(kts))) if kts is not None else (None, None)),
        "K14": ((sum(1 for d in de_tai if d.capa_mo), sum(1 for d in de_tai if d.do_duoc)) if de_tai is not None else (None, None)),
    }
    return ra


def khoang_chu_de(cd: ChuDeDC) -> dict:
    """{mã: số} khoảng trống CỦA MỘT chủ đề (chỉ các mã đo được ở mức chủ đề). None = không đo được."""
    ap = [m for m in cd.muc if m.dec == "apply"]
    do = cd.the_ban_nay is not None
    return {
        "K01": sum(1 for m in cd.muc if not m.trong_cong),
        "K02": sum(1 for m in cd.muc if m.ho in CONG_CU_THAM_DINH and not m.co_tham_dinh),
        "K03": sum(1 for m in ap if not m.muc_tham_dinh),
        "K04": sum(1 for m in cd.muc if m.rut == "chua-kiem-rut-bai"),
        "K05": 0 if cd.co_etd else 1,
        "K07": (1 if (cd.the_ban_nay == 0 and (cd.the_ban_cu or 0) > 0) else 0) if do else None,
        "K08": (1 if (ap and cd.the_ban_nay == 0 and not cd.the_ban_cu) else 0) if do else None,
        "K09": 0 if cd.co_co_do else 1,
        "K10": len(thieu_hieu_so(ap, chuan_muc=False)),
        "K11": sum(1 for m in ap if m.hieu_so == "tuong_doi"),
        "K15": len(thieu_hieu_so(ap, chuan_muc=True)),
    }


# ───────────────────────────── trình bày (thuần) ─────────────────────────────
def _so(n) -> str:
    if n is None:
        return "⚪"
    return "{:,}".format(int(n)).replace(",", ".")


# Dấu «*» ĐƠN trong dữ liệu (tên alen «HLA-B*58:01», truy vấn «target*») phải thoát, không thì cặp dấu gần nhau thành chữ nghiêng và mất dấu.
RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def _o(s, toi_da: int = 0) -> str:
    """Ô bảng Markdown an toàn: một dòng, không «|», cắt khi quá dài."""
    t = re.sub(r"\s+", " ", str(s or "")).strip().replace("|", "/")
    return RE_SAO_DON.sub(r"\\*", _cat_tu(t, toi_da) if toi_da and len(t) > toi_da else t)


def _mm(s) -> str:
    """Nhãn Mermaid an toàn (bỏ ký tự cú pháp)."""
    return re.sub(r'["\[\]{}()<>|#;`]', " ", str(s or "")).strip()


def _phan_bo(dem: Counter, thu_tu, ten: dict) -> str:
    return " · ".join("%s %s" % (ten.get(k, k), _so(dem[k])) for k in thu_tu if dem.get(k)) or "—"


def _ti_le(so, mau) -> str:
    if so is None:
        return "⚪ không đo được"
    return "%s/%s" % (_so(so), _so(mau)) if mau else _so(so)


def _lien_ket(ten: str | None, chu: str) -> str:
    """Liên kết tới ghi chú có thật; KHÔNG dùng bí danh «[[a|b]]» — ký tự «|» làm vỡ cột khi nằm trong bảng Markdown."""
    return "[[%s]]" % ten if ten else chu


def _lenh(k: Khoang, ten_trang_de_xuat: str | None) -> str:
    """Lệnh / nơi làm của một khoảng trống, đã định dạng (liên kết trang giữ nguyên, lệnh shell bọc dấu code)."""
    lenh = k.lenh
    if k.ma == "K13" and ten_trang_de_xuat:
        lenh = "trang [[%s]] → agent `dieu-phoi-nghien-cuu`" % ten_trang_de_xuat
    return lenh if lenh.startswith(("trang ", "skill ", "agent ", "`")) else "`%s`" % lenh


def so_do(cds: list, kh: dict) -> list:
    """Sơ đồ Mermaid sáu khâu + mũi tên phản hồi ⑥ → ①; mỗi nút ghi số đo chính và số khoảng trống (⚪ khi không đo được)."""
    mm = _tat_ca_muc(cds)
    ap = [m for m in mm if m.dec == "apply"]

    def tong(khau):
        vals = [kh[k.ma][0] for k in BANG_KHOANG if k.khau == khau]
        if any(v is None for v in vals):
            return "⚪ có phần không đo được"
        return "⚠ %s khoảng trống" % _so(sum(vals))
    dong = {
        "1": "%s mục · %d họ thiết kế" % (_so(len(mm)), len({m.ho for m in mm})),
        "2": "%s mục GRADE cao/TB" % _so(sum(1 for m in mm if m.grade in ("high", "mod"))),
        "3": "%s mục Áp dụng ngay" % _so(len(ap)),
        "4": ("%s chủ đề có thẻ của bản này" % _so(sum(1 for cd in cds if cd.the_ban_nay)))
        if cds and all(cd.the_ban_nay is not None for cd in cds) else "⚪ sổ cái không đo được",
        "5": "%s mục Áp dụng có hiệu số tuyệt đối" % _so(sum(1 for m in ap if m.hieu_so == "tuyet_doi")),
        "6": "khoảng trống thành đề tài",
    }
    L = ["```mermaid", "flowchart LR"]
    for k, so_, ten, _ in KHAU:
        L.append('  K%s["%s %s<br/>%s<br/>%s"]' % (k, so_, _mm(ten), _mm(dong[k]), _mm(tong(k))))
    L += ["  K1 --> K2 --> K3 --> K4 --> K5 --> K6", "  K6 -. phản hồi .-> K1"]
    for k in ("1", "2", "3", "4", "5", "6"):
        L.append("  class K%s khau%s" % (k, k))
    L += ["  classDef khau1 fill:#e8f1fb,stroke:#3b6ea5", "  classDef khau2 fill:#eef7ee,stroke:#3f8a4a",
          "  classDef khau3 fill:#fff6e5,stroke:#b07a12", "  classDef khau4 fill:#fdeeee,stroke:#b2453f",
          "  classDef khau5 fill:#f3eefb,stroke:#6c4ba8", "  classDef khau6 fill:#eef6f7,stroke:#2f7f86", "```"]
    return L


def _hang_khoang(kh: dict, ten_trang_de_xuat: str | None) -> list:
    L = ["| Khâu | Khoảng trống | Số / trên | Cách lấp | Lệnh / nơi làm | Thẩm quyền |", "|---|---|---|---|---|---|"]
    for k in BANG_KHOANG:
        so_, mau = kh[k.ma]
        L.append("| %s | %s | %s | %s | %s | %s |" % (TEN_KHAU[k.khau], _o(k.nhan), _ti_le(so_, mau), _o(k.cach_lap),
                                                     _lenh(k, ten_trang_de_xuat), k.tham_quyen))
    return L


def _top_chu_de(cds: list, ma: str, ten_chu_de) -> str:
    xs = sorted(((khoang_chu_de(cd).get(ma) or 0, cd.slug) for cd in cds), key=lambda x: (-x[0], x[1]))
    xs = [(n, s) for n, s in xs if n]
    if not xs:
        return "—"
    co_so = any(n > 1 for n, _ in xs)              # khoảng trống mức chủ đề (0/1) thì không in «(1)» sau mỗi tên
    phan = [("%s (%d)" % (_lien_ket(ten_chu_de(s), s), n)) if co_so else _lien_ket(ten_chu_de(s), s) for n, s in xs[:TOP_CHU_DE_LAP]]
    return ", ".join(phan) + (" … và %d chủ đề khác" % (len(xs) - TOP_CHU_DE_LAP) if len(xs) > TOP_CHU_DE_LAP else "")


def trang(cds: list, *, de_tai: list | None, kts: list | None, trien_khai: TrienKhai | None, so_cai: SoCai | None,
          so_lech: tuple | None, ten_chu_de, ten_trang_kt: str | None = None, ten_trang_de_xuat: str | None = None,
          ten_goi_chu_de: dict | None = None, top: int = TOP_UU_TIEN) -> tuple[dict, list]:
    """(thuộc tính frontmatter, các dòng thân trang). `cds`: chủ đề HIỆN HÀNH; `ten_chu_de(slug)` → tên ghi chú (None ⇒ chữ trơn).
    `ten_goi_chu_de`: {mã gói: slug chủ đề hiện hành} (bên gọi nối qua sổ cái)."""
    cds = sorted(cds, key=lambda c: c.slug)
    kh = dem_khoang(cds, de_tai=de_tai, kts=kts, trien_khai=trien_khai, so_lech=so_lech, top=top)
    mm = _tat_ca_muc(cds)
    ap = [m for m in mm if m.dec == "apply"]
    do_the = bool(cds) and all(cd.the_ban_nay is not None for cd in cds)
    tt = {"loai": LOAI, "so_chu_de_hien_hanh": len(cds), "so_muc": len(mm), "so_muc_apply": len(ap),
          "khoang_trong_do_duoc": sum(v[0] for v in kh.values() if v[0] is not None),
          "khoang_trong_khong_do_duoc": sorted(k for k, v in kh.items() if v[0] is None),
          "do_duoc_so_cai": so_cai is not None and so_cai.the_theo_tep is not None,
          "do_duoc_trien_khai": trien_khai is not None and trien_khai.loi is None,
          "do_duoc_de_tai": de_tai is not None, "can_bac_si_kiem_chung": True, "tags": ["ebm/chi-muc"]}
    L = ["# %s" % TEN_TRANG, "",
         "> [!info] Mô hình sáu khâu của thực hành lâm sàng dựa trên chứng cứ",
         "> Đọc từ trái sang phải: chứng cứ được TẠO ra → THẨM ĐỊNH → chuyển thành KHUYẾN CÁO → tới ĐIỂM KHÁM → đổi gì cho NGƯỜI "
         "BỆNH → khoảng trống quay về NGHIÊN CỨU. Mỗi khâu đo trên kho thật (%s chủ đề hiện hành, %s mục). «Khoảng trống» là chỗ dữ "
         "liệu của khâu còn thiếu — không phải nhận định lâm sàng; ⚪ là không đo được, không phải 0. %s."
         % (_so(len(cds)), _so(len(mm)), CUNG_CO_KIEM_CHUNG), ""]
    L += so_do(cds, kh) + [""]
    L += ["## Khoảng trống theo khâu", ""] + _hang_khoang(kh, ten_trang_de_xuat) + [""]

    # ① Tạo chứng cứ
    ho = Counter(m.ho for m in mm)
    ho_ap = Counter(m.ho for m in ap)
    L += ["## ① Tạo chứng cứ — %s" % KHAU[0][3], "",
          "| Họ thiết kế | Số mục | Trong đó «Áp dụng» | Bảng họ của cổng |", "|---|---|---|---|"]
    for k in THU_TU_HO:
        if ho.get(k):
            L.append("| %s | %s | %s | %s |" % (TEN_HO[k], _so(ho[k]), _so(ho_ap.get(k, 0)), "có" if k in HO_CONG else "ngoài bảng"))
    L += ["", "*Phân họ theo tiền tố của trường `design` — cùng luật cổng `verify_dashboard.py`; họ «ngoài bảng» chỉ để trình bày "
          "(cổng cảnh báo mục mô tả, chặn mục «Áp dụng»).*", ""]

    # ② Thẩm định
    gr = Counter(m.grade if m.grade in GRADE else "" for m in mm)
    gr_ap = Counter(m.grade if m.grade in GRADE else "" for m in ap)
    L += ["## ② Thẩm định — %s" % KHAU[1][3], "", "| Mức GRADE | Số mục | «Áp dụng» |", "|---|---|---|"]
    L += ["| %s | %s | %s |" % (GRADE[k], _so(gr[k]), _so(gr_ap.get(k, 0))) for k in THU_TU_GRADE if gr.get(k)]
    L += ["", "| Thiết kế cần thẩm định | Số mục | Có trường thẩm định | Công cụ đúng |", "|---|---|---|---|"]
    for k in ("rct", "quan_sat", "chan_doan", "tong_hop"):
        n = [m for m in mm if m.ho == k]
        if n:
            L.append("| %s | %s | %s | %s |" % (TEN_HO[k], _so(len(n)), _so(sum(1 for m in n if m.co_tham_dinh)), CONG_CU_THAM_DINH[k]))
    mt = Counter(m.muc_tham_dinh or "(chưa khai)" for m in ap)
    rut = Counter(m.rut for m in mm)
    L += ["", "- **Mức thẩm định của mục «Áp dụng»** (`appraisalCompleteness`): %s." % (
        " · ".join("%s %s" % (k, _so(v)) for k, v in sorted(mt.items())) or "—"),
          "- **Rút bài** (cùng nguồn với ghi chú chủ đề, gộp bất đối xứng): %s." % _phan_bo(rut, THU_TU_RUT, RUT), ""]

    # ③ Khuyến cáo
    dec = Counter(m.dec if m.dec in DEC else "" for m in mm)
    thap = [m for m in ap if m.grade in ("low", "vlow", "na")]
    L += ["## ③ Khuyến cáo — %s" % KHAU[2][3], "",
          "- **Quyết định:** %s." % _phan_bo(dec, THU_TU_DEC, DEC),
          "- **Khối Evidence-to-Decision:** %s/%s chủ đề." % (_so(sum(1 for cd in cds if cd.co_etd)), _so(len(cds))),
          "- **«Áp dụng» trên chứng cứ thấp / không phân hạng:** %s mục — có cơ sở chuẩn mực (`normativeBasis`) %s · không có %s."
          % (_so(len(thap)), _so(sum(1 for m in thap if m.chuan_muc)), _so(sum(1 for m in thap if not m.chuan_muc))),
          "- **Nguồn lệch giữa các chủ đề hiện hành:** %s." % (
              ("%s/%s nguồn có mặt ở ≥ 2 chủ đề — xem [[Lệch giữa các chủ đề]]" % (_so(so_lech[0]), _so(so_lech[1])))
              if so_lech is not None else "⚪ không đo được"), ""]

    # ④ Điểm khám
    L += ["## ④ Điểm khám — %s" % KHAU[3][3], ""]
    if not do_the:
        L += ["- ⚪ **Sổ cái EBM_MASTER không đo được** (%s) — không biết chủ đề nào đã có thẻ tra tại điểm khám. KHÔNG có nghĩa là "
              "chưa có thẻ." % ((so_cai.loi if so_cai is not None else None) or "không được đưa vào lượt dựng")]
    else:
        tong_the = sum((so_cai.the_theo_tep or {}).values()) if so_cai is not None else 0
        L += ["- **Thẻ đã duyệt + đã xác minh trong sổ cái:** %s (cùng tiêu chí `tools/tra_diem_kham.py`)." % _so(tong_the),
              "- **Chủ đề hiện hành:** có thẻ của chính bản này %s · chỉ có thẻ của bản cũ %s · chưa có thẻ %s (trong đó có mục «Áp "
              "dụng» %s)." % (_so(sum(1 for cd in cds if cd.the_ban_nay)),
                              _so(sum(1 for cd in cds if not cd.the_ban_nay and cd.the_ban_cu)),
                              _so(sum(1 for cd in cds if not cd.the_ban_nay and not cd.the_ban_cu)),
                              _so(sum(1 for cd in cds if not cd.the_ban_nay and not cd.the_ban_cu and cd.so_apply)))]
    L += ["- **Cờ đỏ / chuyển tuyến:** %s/%s chủ đề có `summary.redFlags`." % (_so(sum(1 for cd in cds if cd.co_co_do)), _so(len(cds))), ""]

    # ⑤ Người bệnh
    hs_nc = Counter(m.hieu_so for m in ap if m.ho not in HO_CHUAN_MUC)
    hs_cm = Counter(m.hieu_so for m in ap if m.ho in HO_CHUAN_MUC)
    L += ["## ⑤ Người bệnh — %s" % KHAU[4][3], "",
          "| Hiệu số của mục «Áp dụng» (đo theo chữ) | Từ nghiên cứu | Từ khuyến cáo / nhãn / đồng thuận |", "|---|---|---|"]
    L += ["| %s | %s | %s |" % (HIEU_SO[k], _so(hs_nc.get(k, 0)), _so(hs_cm.get(k, 0))) for k in THU_TU_HIEU_SO]
    L += ["", "*Mục khuyến cáo/nhãn thường ghi mức khuyến cáo hoặc nội dung chuẩn mực thay cho hiệu số — đó là đặc điểm của loại "
          "nguồn, nhưng người bệnh được lợi bao nhiêu vẫn chưa hiện ra; vì vậy tách thành khoảng trống riêng (K15).*", ""]
    if trien_khai is None or trien_khai.loi is not None:
        L += ["- ⚪ **Gói triển khai không đo được** (%s)." % ((trien_khai.loi if trien_khai else None) or "không được đưa vào lượt dựng"), ""]
    else:
        L += ["**Gói triển khai** (`implementation/`) — %s gói:" % _so(len(trien_khai.goi)), "",
              "| Gói | Chủ đề hiện hành | Chỉ số | Bắt đầu | Nguồn |", "|---|---|---|---|---|"]
        for g in trien_khai.goi:
            slug = (ten_goi_chu_de or {}).get(g.ma)
            L.append("| %s — %s | %s | %s | %s | %s |" % (
                g.ma, _o(g.tieu_de, 90) or "⚪ dòng đầu không đúng khuôn «[EVID-…] tên gói»", _lien_ket(ten_chu_de(slug), slug) if slug else "⚪ chưa nối được qua sổ cái",
                ", ".join(g.chi_so) or "—", _o(g.bat_dau) or "—", ", ".join("PMID %s" % p for p in g.nguon) or "—"))
        cs = chi_so_dung(trien_khai)
        L += ["", "| Chỉ số | Tên | Loại | Số nền tại đơn vị |", "|---|---|---|---|"]
        L += ["| %s | %s | %s | %s |" % (c.ma, _o(c.ten, 110), _o(c.loai) or "—", o_so_nen(c)) for c in cs]
        L.append("")

    # ⑥ Nghiên cứu
    L += ["## ⑥ Nghiên cứu — %s" % KHAU[5][3], ""]
    if kts is None:
        L.append("- ⚪ **Lớp khoảng trống không đo được** lượt này.")
    else:
        so13, mau13 = kh["K13"]
        L.append("- **Khoảng trống của kho:** %s (xem %s); %s ưu tiên đầu chưa có đề tài nào trích nguồn: %s." % (
            _so(len(kts)), ("[[%s]]" % ten_trang_kt) if ten_trang_kt else "lớp khoảng trống", _so(mau13), _so(so13)))
    if de_tai is None:
        L.append("- ⚪ **Đề tài nghiên cứu không đo được** lượt này.")
    else:
        L += ["", "| Đề tài | Đo được | Khâu đang mở | CAPA đang mở |", "|---|---|---|---|"]
        for d in sorted(de_tai, key=lambda x: x.ma):
            L.append("| [[%s]] | %s | %s | %s |" % (d.ten, "có" if d.do_duoc else "⚪ không", _o(d.khau_dang_mo) or "—",
                                                   ", ".join(d.capa_mo) or "—"))
    L.append("")

    # Hàng lấp khoảng trống
    L += ["## Hàng lấp khoảng trống", "",
          "Xếp theo thẩm quyền. Máy không tự ghi sổ cái, không tự chi token, không tự chốt đề tài — mỗi dòng nêu đúng lệnh và ai quyết.", ""]
    for tq in ("🤖", "👤", "💲"):
        ds = [k for k in BANG_KHOANG if k.tham_quyen == tq and (kh[k.ma][0] is None or kh[k.ma][0] > 0)]
        if not ds:
            continue
        L += ["### %s %s" % (tq, THAM_QUYEN[tq]), ""]
        for k in ds:
            so_, mau = kh[k.ma]
            L.append("- **%s · %s** — %s (%s). %s." % (k.ma, TEN_KHAU[k.khau], _o(k.nhan), _ti_le(so_, mau), _o(k.cach_lap)))
            if k.ma in ("K07", "K08") and so_:
                L += ["", "  | Chủ đề | Dashboard | Mục «Áp dụng» | %s |" % (
                    "Lệnh chạy khô" if k.ma == "K07" else "Lệnh xem trước trên bản sao sổ cái"), "  |---|---|---|---|"]
                for cd in cds:
                    if khoang_chu_de(cd).get(k.ma):
                        L.append("  | %s | `%s` | %s | `%s` |" % (_lien_ket(ten_chu_de(cd.slug), cd.slug), cd.tep, _so(cd.so_apply),
                                                                (LENH_NOI_TIEP if k.ma == "K07" else LENH_NAP) % cd.tep))
                L.append("")
            elif k.ma == "K14" and de_tai:
                for d in sorted(de_tai, key=lambda x: x.ma):
                    if d.capa_mo:
                        L.append("  - [[%s]]: %s — `cd medical-ebm-automation && python3 tools/buoc_dang_mo.py --study %s`"
                                 % (d.ten, ", ".join(d.capa_mo), d.ma))
            elif k.ma == "K12" and trien_khai is not None and trien_khai.loi is None:
                L.append("  - Chỉ số chờ số nền: %s." % ", ".join(c.ma for c in chi_so_dung(trien_khai) if not c.co_nen))
            elif tq == "💲" or k.ma == "K04" or k.lenh == LENH_TRONG_PHIEN:
                L.append("  - Chủ đề nhiều nhất: %s." % _top_chu_de(cds, k.ma, ten_chu_de))
            else:
                L.append("  - Lệnh / nơi làm: %s" % _lenh(k, ten_trang_de_xuat))
        L.append("")
    L += ["## Cách đọc", "",
          "- Trang này đo HỆ chứng cứ (trường còn thiếu, thẻ chưa nạp, đề tài), không dùng để khám bệnh. Ở mỗi ghi chú chủ đề, mục «%s» "
          "nói khuyến cáo nào tin được để làm ngay và cần nhớ gì khi dùng." % TEN_MUC,
          "- Họ thiết kế, loại hiệu số và số nền là **đo theo chữ** của dashboard/gói triển khai; máy không suy ra NNT, không đổi "
          "`decision`/`gradeLevel`.",
          "- Thẻ điểm khám: một thẻ thuộc dashboard mà mục lịch sử MỚI NHẤT của thẻ nhắc tới; «bản cũ» = cùng chủ đề, ngày trong tên "
          "tệp nhỏ hơn bản hiện hành.",
          "- Trang này là gương một chiều: lấp khoảng trống ở hệ (dashboard, sổ cái, đề tài) rồi sinh lại vault. Không PII."]
    return tt, L


TRAN_BANG_MANH = 15        # số khuyến cáo «Áp dụng» trình bày trong bảng; phần còn lại nằm ở «Bằng chứng chi tiết»


def _cau_nen_tang(ap: list) -> str:
    """Một câu: các khuyến cáo nên áp dụng đứng trên loại chứng cứ nào — nói mức tin được, không liệt kê số đếm của hệ."""
    chac = sum(1 for m in ap if m.grade in ("high", "mod"))
    yeu = sum(1 for m in ap if m.grade in ("low", "vlow"))
    chuan = sum(1 for m in ap if m.grade not in ("high", "mod", "low", "vlow") and m.chuan_muc)
    con = len(ap) - chac - yeu - chuan
    ve = []
    if chac:
        ve.append("%d có chứng cứ mức cao hoặc trung bình" % chac)
    if chuan:
        ve.append("%d dựa trên khuyến cáo mạnh, nhãn thuốc hoặc tiêu chuẩn chính thức (nguồn không chấm độ chắc chắn theo GRADE)" % chuan)
    if yeu:
        ve.append("%d vẫn được khuyên làm dù chứng cứ thấp" % yeu)
    if con:
        ve.append("%d chưa ghi độ chắc chắn" % con)
    if len(ve) == 1 and len(ap) > 1:
        return re.sub(r"^\d+", "cả %d đều" % len(ap), ve[0])
    return "; ".join(ve)


def muc_chu_de(cd: ChuDeDC) -> list:
    """Mục «Chứng cứ của chủ đề mạnh đến đâu» trong ghi chú chủ đề HIỆN HÀNH."""
    return ["## %s" % TEN_MUC, ""] + than_do_manh(cd)


def than_do_manh(cd: ChuDeDC) -> list:
    """Thân của mục trên, dùng chung cho ghi chú chủ đề và trang vấn đề (bác sĩ 22/12/2026: bảng sáu khâu toàn số đếm «không thể
    hiểu là đang trình bày gì»). Bốn ý theo bảng tóm tắt phát hiện của GRADE: khuyến cáo · chứng cứ đứng sau · lợi ích đo được ·
    điều cần nhớ khi dùng; mỗi khuyến cáo một thẻ vì cả bốn đều là câu, không phải số để so cột (23/12/2026). Các phép đo của hệ (trường còn thiếu, thẻ, gói triển khai) chỉ ở trang tổng [[Dòng chảy chứng cứ]]."""
    co = frozenset(m.ma for m in cd.muc if m.ma)
    ap = [m for m in cd.muc if m.dec == "apply"]
    L = []
    if not ap:
        L += ["Chưa khuyến cáo nào trong %d khuyến cáo của chủ đề đủ chắc để áp dụng ngay cho mọi người bệnh phù hợp. Đọc phần chỗ chưa chắc "
              "bên dưới để biết nên cân nhắc cho ai." % len(cd.muc), ""]
    else:
        L += ["%d trong %d khuyến cáo của chủ đề nên áp dụng ngay: %s." % (len(ap), len(cd.muc), _cau_nen_tang(ap)), ""]
        thu = {k: i for i, k in enumerate(("high", "mod", "na", "", "low", "vlow"))}
        ds = sorted(ap, key=lambda m: (thu.get(m.grade, 3), m.idx))
        hang = []
        for m in ds[:TRAN_BANG_MANH]:
            it = m.chi_tiet or {}
            li, loai = DG.loi_ich(it)
            hang.append(["%s %s" % (DG.lien_muc(m.ma, bang=True) if m.ma else "Mục %d" % m.idx,
                                    DG.md(DG.cham(it.get("title") or "(không tiêu đề)"), co, bang=True)),
                         DG.md(DG.do_manh(it)), DG.md(li, co, bang=True), DG.md(DG.can_nho(it, loai), co, bang=True)])
        cot = ["Nên áp dụng", "Chứng cứ đứng sau", "Lợi ích đo được", "Khi dùng cần nhớ"]
        bo = [i for i, trong in ((2, DG.CHUA_CO_SO), (3, "")) if all(h[i] == trong for h in hang)]     # cột không có gì để nói thì bỏ, nói một câu
        for i_, h in enumerate(hang, 1):
            L += DG.TBO.the(h[0], [(cot[i], x or "Hồ sơ chưa ghi điều cần thận trọng.") for i, x in enumerate(h) if i and i not in bo], so=i_)
        if bo:
            L += ["Hồ sơ chưa ghi %s của các khuyến cáo này; đọc nguồn trước khi nói với người bệnh." % " và ".join(
                {2: "con số lợi ích", 3: "điều cần thận trọng khi dùng"}[i] for i in bo)]
        if len(ds) > TRAN_BANG_MANH:
            L += ([""] if L[-1] else []) + ["Còn %d khuyến cáo nên áp dụng khác: %s." % (
                len(ds) - TRAN_BANG_MANH, ", ".join(DG.lien_muc(m.ma) if m.ma else "mục %d" % m.idx for m in ds[TRAN_BANG_MANH:]))]
        L += ([""] if L[-1] else []) + [CACH_DOC_MANH, ""]
    if cd.the_ban_nay == 0 and ap:
        L += ["> [!note] Tra nhanh tại phòng khám chưa theo kịp trang này",
              ("> Công cụ tra điểm khám còn trả lời theo bản cũ của chủ đề. Khi hai nơi khác nhau, dùng nội dung ở trang này."
               if (cd.the_ban_cu or 0) > 0 else
               "> Công cụ tra điểm khám chưa có chủ đề này, nên hỏi ở đó sẽ nhận câu «chưa giám sát». Dùng nội dung ở trang này."), ""]
    if cd.goi:
        L += ["Đang triển khai tại phòng khám: %s." % ", ".join("`implementation/%s.md`" % g for g in cd.goi), ""]
    if cd.de_tai:
        L += ["Đề tài nghiên cứu dùng nguồn của chủ đề: %s." % ", ".join("[[%s]]" % t for t in cd.de_tai), ""]
    return L


CACH_DOC_MANH = ("*Độ chắc chắn cao: kết quả thật rất có thể gần với con số nêu trên. Trung bình: có thể gần, nhưng cũng có thể khác đáng kể. "
                 "Thấp hoặc rất thấp: kết quả thật có thể khác nhiều (định nghĩa của GRADE, PMID 21208779). Hướng dẫn và nhãn thuốc thường "
                 "không kèm mức này; độ mạnh của khuyến cáo ghi ngay trong câu.*")
