#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HỒ SƠ VẤN ĐỀ LÂM SÀNG trên vault Obsidian — MỘT trang cho MỘT vấn đề, trả lời lần lượt các câu hỏi khi khám (05/12/2026).

Bác sĩ phản hồi 05/12/2026, nguyên văn: «Mở Obsidian với với vấn đề nôi dung trong đó chưa thể hiện được vấn đề gì,rất là rối ,không
thể hiểu được và không thể hiện được vấn đề tư duy hệ thống ở đây».

Lớp này KHÔNG thêm dữ liệu mới: nó sắp lại đúng các trường của dashboard đã qua cổng theo thứ tự câu hỏi của người khám (`MUC`,
`CAU_HOI_MUC`): hôm nay làm gì → kết luận → áp dụng cho ai → chứng cứ mạnh đến đâu → từng khuyến cáo → hồ sơ còn thiếu gì, khi đó làm
sao → chỗ chưa chắc và cách xử trí lúc này → cân nhắc lợi và hại. Mỗi vấn đề có MỘT trang ở «00 Vấn đề lâm sàng»;
trang đầu vault liệt kê vấn đề theo chuyên khoa của CÂY NHÓM ENDNOTE (không theo dòng «eyebrow» của dashboard — đo 05/12/2026:
eyebrow xếp phần lớn chủ đề vào «Cập nhật chứng cứ»).

HÀM THUẦN, TẤT ĐỊNH. KHÔNG phán quyết: không đổi `decision`/`gradeLevel`; chữ của dashboard chép NGUYÊN VĂN (không rút gọn mệnh
đề — rút gọn có thể làm rơi điều kiện áp dụng). Trường dashboard để trống ⇒ ghi «dashboard chưa ghi», không đoán. Không PII.

Vòng 3 (bác sĩ 05/12/2026: «Trình bày này không đúng chuẩn quốc tế và đảm bảo văn phong;Tạo Hyperlink để truy cập nhanh;»):
  - thuật ngữ GRADE: «mức chắc chắn của bằng chứng», «quyết định thực hành»; thẻ khuyến cáo đánh theo MÃ dashboard (ITEM-NN) —
    đúng mã mà kết luận dẫn chiếu (đo 05/12/2026: mã lệch số thứ tự ở 1995/7190 mục; kết luận nhắc mã 776 lần);
  - kết luận tách câu theo thứ tự gốc + bảng «diễn biến qua các bản cập nhật» theo ngày (chữ nguyên văn, chỉ đổi bố cục);
  - KHÔNG callout `> [!…]` (trình xem Markdown chuẩn hiện thô, gộp dòng) — chỉ tiêu đề, danh sách, bảng, trích dẫn MỘT dòng;
  - liên kết Markdown chuẩn `[chữ](đường%20dẫn.md)` (`doi_lien_ket`) thay `[[…]]` — Obsidian phân giải được (đo bằng
    `obsidian eval`: đường dẫn tương đối, mã hoá %20 đều trúng tệp) và mọi trình xem Markdown hiện thành liên kết bấm được;
    mục lục đầu trang, mã khuyến cáo bấm tới thẻ, PubMed/DOI bấm ra nguồn gốc.

Vòng 4 (bác sĩ 05/12/2026: «Với cách trình bày này cũng chưa đạt chuẩn,hãy chỉnh sửa thể hiện được văn phong,đạt chuẩn quốc
tế;Bỏ dòng xác nhận tại đơn vị với tất cả vấn đề tương tự ;Hãy hoàn thiện tất cả trong Obsidian»):
  - thẻ khuyến cáo theo cấu trúc trình bày khuyến cáo của GRADE / RIGHT (mục 13a–c, 14) / MAGICapp: hàng tiêu đề bảng là TÊN
    khuyến cáo; rồi theo thứ tự nội dung khuyến cáo → quyết định thực hành → độ chắc chắn của bằng chứng (GRADE), người đánh giá,
    cơ sở của khuyến cáo → đối tượng → hiệu quả trên kết cục → tác hại → theo dõi → bối cảnh Việt Nam → loại bằng chứng → tài
    liệu tham khảo kiểu Vancouver (ICMJE) có liên kết PubMed/DOI. Bỏ cột «Thành phần | Nội dung», bỏ số khoanh ①–⑤ ở từng hàng
    (số khoanh chỉ còn ở sơ đồ sáu khâu), bỏ hàng «Khuyến cáo» lặp tiêu đề;
  - bỏ cụm từ «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» khỏi MỌI trang vault (`bo_nhan_don_vi`, `bo_nhan_don_vi_data`). Bác sĩ nói rõ
    cùng ngày: «Chỉ là bỏ cụm từ [CẦN XÁC NHẬN TẠI ĐƠN VỊ]» ⇒ ngoặc chỉ có cụm thì bỏ cả ngoặc và dọn dấu câu treo; ngoặc có cụm
    kèm chữ khác («[CẦN XÁC NHẬN TẠI ĐƠN VỊ — CANMAT không nêu tần suất]») thì chỉ bỏ cụm, giữ phần chữ còn lại. KHÔNG xoá chữ nào
    khác (không bỏ vế, không bỏ câu, không đụng văn xuôi ngoài ngoặc hay nhãn khác như «[CẦN ĐỌC TOÀN VĂN]», «[CẦN XÁC NHẬN]»).
    Chỉ đổi bản sao vault — dashboard, bản đọc, Word không đổi. Từ 22/12/2026: chỗ bỏ nhãn làm câu cụt hoặc biến điều chưa chắc
    thành khẳng định («… [Việt Nam]», «Sẵn có phế dung kế tại tuyến») thì thay bằng «chưa xác minh» (`_chu_thay_nhan`).

Vòng 7 (bác sĩ 22/12/2026: «Hãy hoàn thiện Obsidian để những chứng cứ được tốt nhất ở tất cả các mặt từ độ tin cậy,trình bày đúng
theo chuẩn,bố cục»), theo số đo trên 176 trang thật:
  - bố cục: «Hôm nay ở phòng khám» lên ĐẦU trang (trước đó nằm sau 2.124–9.435 ký tự, 0/176 trang có ở màn hình đầu); kết luận vẫn là
    mục 2 và các khuyến cáo vẫn là mục 5 nên mọi câu dẫn chiếu còn đúng;
  - độ tin cậy: thẻ nêu nguồn đã có bản mới hơn, đính chính, kết luận thẩm định phương pháp (1.506 mục có mà không hiện ở đâu), căn cứ
    phân hạng, so sánh và kết cục; mức chứng cứ KHÔNG do hội đồng của nguồn chấm GRADE mang dấu «†»;
  - chuẩn: tài liệu tham khảo chính theo bản ghi PubMed (NLM/ICMJE); bảng viết tắt dùng trong trang;
  - tìm kiếm: `aliases` (mã dashboard bỏ ngày, tên gọi khác của bệnh) để «Mở nhanh» ra đúng trang hiện hành;
  - trang đầu: «Tra nhanh» theo chuyên khoa trước bảng chi tiết; bản tin tuần và cảnh báo thuốc tách khỏi chuyên khoa.

Vòng 9 (bác sĩ 22/12/2026: «Cách trình bày vấn đề trên đọc cũng không hiểu và tư duy được cho thực hành lâm sàng dựa trên chứng cứ»;
«không thể hiểu là đang trình bày gì và khi đọc vào thì thông tin rất mù mờ»):
  - BỎ sơ đồ sáu khâu và mọi ô chỉ có số đếm. Mục 4 nói từng việc nên làm dựa vào đâu, được lợi bao nhiêu, cần nhớ gì (`do_manh`, lớp
    dòng chảy); mục 6 nói thiếu gì THÌ dùng trang thế nào; mục 7 viết mỗi chỗ chưa chắc thành một câu hỏi lâm sàng (`chua_chac`, lớp
    khoảng trống + `dien_giai_khoang_trong`);
  - hai khối dựng sẵn ở lớp khác dùng khung `> [!…]` (ghi chú chủ đề); trang này không khung ⇒ `_khong_khung` đổi sang tiêu đề và danh sách.
"""
from __future__ import annotations

import posixpath
import re
import unicodedata
import importlib.util
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote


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


def _nap(ten: str, duong: Path):
    """Nạp một mô-đun theo đường dẫn, dùng lại bản đã nạp."""
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, str(duong))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


# Nguồn chuẩn trình bày TOÀN HỆ (06/12/2026) — cùng cấu trúc kết luận/thẻ mục/tên mục với dashboard, Word, Markdown.
TBC = _nap("trinh_bay_chuan_van_de",
           Path(__file__).resolve().parents[1] / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "trinh_bay_chuan.py")
# Luật tên tệp mà OneDrive trên Mac nhầm là một (23/12/2026).
TTO = _nap("ten_tep_onedrive_van_de", Path(__file__).with_name("ten_tep_onedrive.py"))
# Ô hình ảnh của khuyến cáo và phần nối hình ảnh vào từng vấn đề (25/12/2026).
HA = _nap("obsidian_hinh_anh", Path(__file__).with_name("obsidian_hinh_anh.py"))


def _nap_trinh_bay():
    """Khuôn trình bày dùng chung của vault (bảng hay thẻ) nằm cạnh tệp này; đã nạp thì dùng lại."""
    ten = "obsidian_trinh_bay"
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, Path(__file__).with_name(ten + ".py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    try:
        spec.loader.exec_module(m)
    except Exception:
        sys.modules.pop(ten, None)
        raise
    return m


TBO = _nap_trinh_bay()

THU_MUC = "00 Vấn đề lâm sàng"
PHIEN_BAN = 14                 # đổi khuôn trang hồ sơ ⇒ tăng số này (manifest `van_de.phien_ban`) — KHÔNG đụng PHIEN_BAN_KHUON chung
CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"
CHUA_XEP = "Chưa xếp chuyên khoa"
BAN_TIN = "Bản tin cập nhật và công cụ"
CANH_BAO_THUOC = "Cảnh báo an toàn thuốc"
HINH_ANH = HA.TEN_NHOM                 # nhóm riêng ở trang đầu cho các bảng hình ảnh; chuyên khoa EndNote của bảng giữ làm phụ
# Tiền tố MÃ dashboard (không đoán theo chữ của câu hỏi): bản tin và cảnh báo thuốc không phải «vấn đề» của một chuyên khoa. Đo
# 22/12/2026: 12/14 trang loại này nằm lẫn giữa danh sách bệnh vì trùng nguồn với một nhóm EndNote.
MA_BAN_TIN = ("Uptodate_", "CapNhatTuan_")
MA_CANH_BAO_THUOC = ("AnToanThuoc_",)
MA_TIEN_LUONG = "TienLuong"
CK_BO_QUA = ("Nghiên cứu khoa học",)   # bộ nhóm EndNote không phải chuyên khoa lâm sàng
TY_LE_CK_PHU = 25              # chuyên khoa phụ: điểm ≥ chừng này % điểm chuyên khoa chính (và ≥ NGUONG_CK_PHU)
NGUONG_CK_PHU = 3
DIEM_GAN = 100                 # nhóm được NGƯỜI gắn với dashboard (phiếu tháng) nặng hơn mọi số nguồn chung
TRAN_TIEU_DE = 80
RE_BAN_TIN = re.compile(r"(?i)uptodate|bản tin|cập nhật[^·]*tuần|\btuần\b|công cụ|congcu|capnhattuan")
# « – » giữa «chẩn đoán – điều trị» là một cụm, không phải ranh giới; «, và» trước cụm viết hoa nhấn mạnh thì là ranh giới.
_TACH = re.compile(r"\s+—\s+|(?<!chẩn đoán)\s+–\s+|:\s+|\s+·\s+|\s+-\s+|;\s+|,\s+và\s+(?=[A-ZĐÀ-Ỹ]{3,}\s+[A-ZĐÀ-Ỹ]{2,})")

GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp", "na": "Không phân hạng theo GRADE",
         "": "Không phân hạng theo GRADE"}
# «certainty of evidence». KHÔNG ghi «(GRADE)» ở nhãn: đo 22/12/2026, phần lớn mức do NGƯỜI SOẠN dashboard gán chứ không phải hội đồng
# của nguồn chấm bằng GRADE ⇒ ai chấm và căn cứ nào nằm ở hai hàng ngay dưới, bảng tổng dùng dấu † ‡ (`dau_hang`).
NHAN_GRADE = "Mức chắc chắn của bằng chứng"
NHAN_CAN_CU = "Cơ sở phân hạng"
NHAN_CUNG_NGUON = "Cùng nguồn ở vấn đề khác"
MUC_DOC = {"full": "Thẩm định trên toàn văn", "partial": "Thẩm định trên tóm tắt — **chưa đọc toàn văn**"}
# Căn cứ phân hạng nói mức ấy được chấm trên TÓM TẮT (đo 22/12/2026 trên mọi `gradeSource` hiện hành: 245 khuyến cáo khai đã đọc toàn văn).
_TREN_TOM_TAT = r"(?: được| trên| từ| dựa)* (?:nguyên )?(?:bản )?(?:tóm tắt|abstract)"
RE_THAM_DINH_TOM_TAT = re.compile(r"(?i)thẩm định (?:chính )?(?:dựa trên|dựa vào|dựa|từ|trên) (?:bản )?(?:tóm tắt|abstract)")
RE_CHI_TOM_TAT = re.compile(r"(?i)\bchỉ (?:đọc|dùng|thẩm định|có|dựa(?: vào| trên)?)" + _TREN_TOM_TAT + r"|\bmới (?:đọc|thẩm định)" + _TREN_TOM_TAT
                            + r"|chưa đọc (?:được )?toàn văn|appraisalcompleteness:\s*partial|\bđọc từ (?:tóm tắt|abstract)|"
                            + RE_THAM_DINH_TOM_TAT.pattern[4:])
RE_DA_DOC_TOAN_VAN = re.compile(r"(?i)" + "".join("(?<!%s )" % x for x in ("chưa", "không", "cần", "chờ", "nên", "phải", "được", "hãy", "phép"))
                                + r"\b(?:đọc|đối chiếu) (?:lại )?toàn văn")
CAU_LECH_MUC_DOC = ("*Nhưng căn cứ phân hạng của dashboard còn ghi chỉ đọc tóm tắt; hai chỗ khác nhau, cần xem lại ở dashboard.*")
# Chỉ xét phần TRƯỚC dấu «|»: sau nó là ghi chú làn đọc («Cochrane tự chấm GRADE | người soạn trích từ tóm tắt» ⇒ Cochrane chấm).
RE_NGUOI_SOAN = re.compile(r"(?i)^\s*(?:người soạn|người tóm tắt|đánh giá vận hành|không có tổ chức chấm)|[—–-]\s*người (?:soạn|tóm tắt)\b")
DAU_NGUOI_SOAN, DAU_TOM_TAT = "†", "‡"
CHU_DAU = {DAU_NGUOI_SOAN: "mức do người soạn dashboard gán, hoặc dashboard chưa ghi ai phân hạng — không phải mức hội đồng của nguồn công bố",
           DAU_TOM_TAT: "mới thẩm định trên tóm tắt, chưa đọc toàn văn"}
TEN_THANG = "Viết tắt và thang phân hạng"   # trang giải nghĩa thang mức chứng cứ (`obsidian_nguon.TEN_THANG`)
TEN_DOC_LAI = "Nguồn cần đọc lại"          # trang chỉ mục của lớp nguồn (cùng tên với `obsidian_nguon.TEN_TRANG`)
NHAN_DEC = "Quyết định thực hành"
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc chọn lọc", "notyet": "Chưa đủ bằng chứng để thay đổi thực hành",
       "": "Chưa ghi quyết định"}
# Loại bằng chứng: dashboard ghi «design» bằng tên tiếng Anh ở ĐẦU chuỗi («Guideline», «RCT — đa trung tâm», «Meta — tổng quan
# Cochrane»…). Đo 05/12/2026 trên 7190 mục: 1682 giá trị khác nhau nhưng đầu chuỗi chỉ thuộc vài loại dưới đây ⇒ dịch ĐÚNG đầu
# chuỗi sang thuật ngữ tiếng Việt chuẩn, phần mô tả sau giữ nguyên văn; đầu chuỗi lạ ⇒ hiện nguyên văn (không đoán).
LOAI_BANG_CHUNG = {"guideline": "Hướng dẫn thực hành lâm sàng", "rct": "Thử nghiệm ngẫu nhiên có đối chứng (RCT)",
                   "meta": "Tổng quan hệ thống và phân tích gộp", "cohort": "Nghiên cứu đoàn hệ",
                   "consensus": "Đồng thuận chuyên gia", "narrative review": "Tổng quan tường thuật",
                   "cross-sectional": "Nghiên cứu cắt ngang", "cross-sectional study": "Nghiên cứu cắt ngang",
                   "case-control": "Nghiên cứu bệnh – chứng", "case series": "Loạt ca bệnh",
                   "systematic review": "Tổng quan hệ thống", "meta-analysis": "Phân tích gộp",
                   "systematic review dta": "Tổng quan hệ thống độ chính xác chẩn đoán",
                   "meta-analysis dta": "Phân tích gộp độ chính xác chẩn đoán", "review": "Tổng quan"}
RE_DAU_THIET_KE = re.compile(r"^\s*([A-Za-z][A-Za-z -]*?)\s*(?=$|\s[—–]\s|\s*\(|,)")
THU_TU_DEC = ("apply", "consider", "notyet", "")
# Nhóm bằng chứng (cột tóm tắt mục 5): mã của `_loai_thiet_ke` ⇒ chữ đầy đủ cho người đọc (không dùng «/» viết tắt).
# Tên ngắn cho ô ① của sơ đồ: mọi nhóm phải vừa một ô, không cắt giữa danh sách (22/12/2026: 97 trang bị cắt).
NHOM_BANG_CHUNG = {"nhãn thuốc/cơ quan quản lý": "Nhãn thuốc, cơ quan quản lý", "hướng dẫn/đồng thuận": "Hướng dẫn, đồng thuận",
                   "tổng quan/gộp": "Tổng quan hệ thống, phân tích gộp", "thử nghiệm ngẫu nhiên": "Thử nghiệm ngẫu nhiên",
                   "quan sát": "Nghiên cứu quan sát", "khác": "Khác"}
# Đúng 5 mã `NORMATIVE_BASES` của cổng `verify_dashboard.py` (mã lạ ⇒ hiện nguyên mã, cổng đã chặn ở nguồn).
CHUAN_MUC = {"contraindication": "chống chỉ định", "drug-label": "nhãn thuốc được cơ quan quản lý phê duyệt",
             "official-classification": "phân loại hoặc tiêu chuẩn chính thức",
             "guideline-strong-rec": "khuyến cáo mạnh của hướng dẫn thực hành",
             "guideline-explicit-criteria": "bộ tiêu chí tường minh của hướng dẫn thực hành (ví dụ Beers, STOPP/START)"}
STRENGTH = {"strong": "Mạnh", "weak": "Yếu/có điều kiện", "conditional": "Có điều kiện"}
ETD = (("problem", "Vấn đề"), ("benefits", "Lợi ích — từ chứng cứ"), ("harms", "Tác hại — từ chứng cứ"),
       ("desirable", "Lợi ích mong muốn"), ("undesirable", "Tác hại"), ("certainty", "Độ chắc chắn"),
       ("values", "Giá trị – ưu tiên của người bệnh"), ("balance", "Cân bằng lợi – hại"), ("resources", "Nguồn lực"),
       ("equity", "Công bằng"), ("acceptability", "Chấp nhận"), ("feasibility", "Khả thi"), ("recommendation", "Khuyến cáo"),
       ("strength", "Độ mạnh"))
# Tên khâu chỉ còn dùng cho sơ đồ lập luận của lớp bản đồ kết nối (`xuat_obsidian`) và khoá của `cho_dut`.
KHAU = (("1", "①", "Nghiên cứu", "ai được nghiên cứu, thiết kế gì, nguồn nào (PMID/DOI)"),
        ("2", "②", "Độ chắc chắn", "bằng chứng chắc chắn đến đâu — mức GRADE và người đánh giá; nguồn không phân hạng thì dựa "
                                   "trên cơ sở chuẩn mực nào"),
        ("3", "③", "Khuyến cáo", "chứng cứ thành quyết định: áp dụng ngay · cân nhắc chọn lọc · chưa đủ bằng chứng để thay đổi "
                                 "thực hành"),
        ("4", "④", "Phòng khám", "làm gì hôm nay với người bệnh, trong bối cảnh Việt Nam"),
        ("5", "⑤", "Người bệnh", "được gì (con số kết cục), mất gì (an toàn), theo dõi gì"),
        ("6", "⑥", "Còn mở", "câu hỏi chưa được trả lời — chỗ cần nghiên cứu tiếp, rồi quay lại ①"))
# Tiêu đề mục của trang hồ sơ — CHỈ chữ, số, dấu chấm, khoảng trắng: mục lục nhảy tới tiêu đề bằng đúng chữ này (neo `#…`), ký tự
# như «:», «(», «—» có thể bị Obsidian bỏ khi so tiêu đề ⇒ neo gãy. Mục 8 chỉ có khi dashboard có khung EtD.
MUC = ("1. Hôm nay ở phòng khám", "2. Kết luận cho thực hành", "3. Thông tin chung", "4. Chứng cứ mạnh đến đâu",
       "5. Các khuyến cáo", "6. Hồ sơ còn thiếu gì", "7. Chỗ chưa chắc và cách xử trí lúc này", "8. Cân nhắc lợi và hại theo khung EtD")
RE_TIEU_DE_AN_TOAN = re.compile(r"[\w .\-]+")
TIEU_DE_CAP_NHAT = TBC.TIEU_DE_LICH_SU      # tên mục thống nhất mọi kênh (chuẩn trình bày 06/12/2026)
# Câu mở một BẢN CẬP NHẬT trong kết luận: «Bản 04/11/2026 …», «Sửa theo toàn văn 20/11/2026: …», «(7) Cập nhật 14/11/2026 — …».
# Đo 05/12/2026 trên 249 dashboard: «Bản» 44, «Sửa» 39, «BẢN NỐI TIẾP»/«CẬP NHẬT» 6 lần đứng trước ngày dd/mm/yyyy.
RE_CAP_NHAT = re.compile(r"(?i)^(?:\(\d+\)\s*)?(?:bản nối tiếp|bản hợp nhất|bản|cập nhật|sửa|rà lại|rà soát|bổ sung|đối chiếu|đính chính)"
                         r"\b[^.:;]{0,80}?\b(\d{1,2})/(\d{1,2})/(\d{4})\b")
RE_CAU_KIEM_CHUNG = re.compile(r"(?i)^cần bác sĩ kiểm chứng\b")   # trang đã có lời nhắc ở đầu và cuối ⇒ không lặp trong kết luận
_VIET_TAT = re.compile(r"(?:\b(?:vd|v\.v|tr|cs|al|ts|bs|ths|pgs|gs|dr|mr|ms|no|fig|vol|tb|st|sl|n)|(?<![\w])[A-ZĐ])\.$", re.I)
RE_MA_MUC = re.compile(r"(?<![\w-])ITEM-(\d+)(?!\d)")
# NHÃN «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» — bác sĩ 05/12/2026: «Bỏ dòng xác nhận tại đơn vị với tất cả vấn đề tương tự», rồi nói rõ «Chỉ là
# bỏ cụm từ [CẦN XÁC NHẬN TẠI ĐƠN VỊ]». Nhãn = MỘT ngoặc vuông chứa cụm đó (kể cả khi ngoặc có thêm chữ giải thích: «[CẦN XÁC NHẬN TẠI
# ĐƠN VỊ — đếm 2 tuần đầu làm nền]», «[BHYT CẦN XÁC NHẬN TẠI ĐƠN VỊ]» — cả ngoặc là một nhãn). «CẦN XÁC NHẬN» viết hoa như mọi nhãn
# thật; ngoặc khác giữ nguyên.
RE_NHAN_DON_VI = re.compile(r"\[[^\[\]]*?CẦN\s+XÁC\s+NHẬN\s+TẠI\s+ĐƠN\s+VỊ[^\[\]]*\]", re.IGNORECASE)
RE_CUM_TU_DON_VI = re.compile(r"CẦN\s+XÁC\s+NHẬN\s+TẠI\s+ĐƠN\s+VỊ", re.IGNORECASE)
_KET_CAU = ".!?…"
# Bỏ nhãn mà câu cụt, hoặc điều CHƯA CHẮC thành lời khẳng định, thì thay nhãn bằng ba chữ này (22/12/2026). Đo trên 3.183 nhãn của
# dashboard hiện hành: «đã có mặt trên thị trường một số nước châu Á [Việt Nam CẦN…]» từng hiện «… [Việt Nam]»; «[CẦN…] sẵn có phế
# dung kế tại tuyến» từng hiện «Sẵn có phế dung kế tại tuyến». Chỗ nhãn đứng cuối một câu trọn nghĩa vẫn chỉ bỏ nhãn.
CHU_CHUA_XM = "chưa xác minh"
# Chữ kèm trong ngoặc tự nó đã trọn nghĩa: nguồn không nêu…, việc phải làm, hoặc một nhãn «CẦN …» khác ⇒ không thêm chữ.
_RE_NGOAC_TRON_NGHIA = re.compile(r"(?i)\bkhông nêu\b|\bchưa\b|^đếm\b|\bCẦN\s")
# Vế chỉ GỌI TÊN điều cần biết, chưa nói gì về nó («giá/BHYT/sẵn có», «danh mục BHYT»): nhãn chính là phần nói của vế.
_RE_VE_CHI_NEU_TEN = re.compile(
    r"(?i)(?:(?:giá thầu|giá|chi phí|BHYT|bảo hiểm y tế|sẵn có|danh mục|mức|chi trả|tại Việt Nam|tại VN|tình trạng|đăng ký|lưu hành|"
    r"điều kiện|thanh toán|còn|và)(?!\w)|[&/,\s])+")
_RE_CO_TEN_VIEC = re.compile(r"(?i)(?<!\w)(?:giá|chi phí|BHYT|bảo hiểm y tế|sẵn có|danh mục|chi trả|đăng ký|lưu hành)(?!\w)")
_RE_TACH_VE = re.compile(r"[.!?…\n;:—–()\[\]]|\s-\s")
# Chữ thường ngay sau nhãn chỉ nối tiếp câu (trạng ngữ, liên từ), không phải điều cần xác minh.
_RE_NOI_TIEP_CAU = re.compile(r"(?:trước|sau|khi|cho|trong|trên|qua|vì|và|bằng|tại|hoặc|nếu|để|do|từ|theo|với|ở|tùy|tuỳ|mà|nên|thì)(?!\w)")
_RE_SAN_CO = re.compile(r"(?:sẵn có|có sẵn|có|đã|được)(?!\w)")
_RE_NHAC_TEN_NHAN = re.compile(r"(?i)(?<!\w)(?:gắn nhãn|đánh dấu|gắn|có mục)$")      # không gồm «ngắn», «NGOÀI NHÃN», «dán nhãn» (hộp thuốc)

# Nhãn ba hàng I · C · O của một khuyến cáo. Dashboard khai `frameLabels` cho câu hỏi không phải can thiệp (đo 22/12/2026: tiên lượng 706,
# phơi nhiễm 331, xét nghiệm hoặc công cụ hơn 500) ⇒ dùng đúng nhãn đó; nhãn trống, chỉ là chữ cái, hoặc trùng tên hàng khác ⇒ nhãn thường.
NHAN_KHUNG_THUONG = {"I": "Can thiệp được xét", "C": "So sánh với", "O": "Kết cục"}
_NHAN_KHUNG_CHUNG = {"I": {"i", "e", "can thiệp", "khuyến cáo", "intervention"}, "C": {"c", "so sánh", "comparison"},
                     "O": {"o", "outcome"}}
_NHAN_KHUNG_ANH = {"index test": "Test chỉ số", "condition": "Tình trạng", "context": "Bối cảnh"}
_RE_DAU_KHUNG = re.compile(r"^(?:[PIECO]|Index)\s*[—–-]\s*")


def nhan_khung(khai) -> tuple:
    """`frameLabels` của một mục ⇒ (nhãn I, nhãn C, nhãn O) đọc được: bỏ chữ cái đầu khung («E — phơi nhiễm», «E (phơi nhiễm)» ⇒ «Phơi
    nhiễm»), hai nhãn trùng nhau ⇒ hàng sau dùng nhãn thường (một thẻ không có hai hàng cùng tên)."""
    khai, ra = khai if isinstance(khai, dict) else {}, []
    for chu in "ICO":
        t = _RE_DAU_KHUNG.sub("", re.sub(r"\s+", " ", str(khai.get(chu) or "")).strip())
        m = re.fullmatch(r"[PIECO]\s*\((.+)\)", t)
        t = re.sub(r"(?i)^(index test|condition|context)\b", lambda x: _NHAN_KHUNG_ANH[x.group(1).lower()], (m.group(1) if m else t).strip())
        t = t[:1].upper() + t[1:]
        if not co_chu(t) or t.casefold() in _NHAN_KHUNG_CHUNG[chu] or (chu == "O" and t.casefold().startswith("kết cục")) or t in ra:
            t = NHAN_KHUNG_THUONG[chu]
        ra.append(_o_bang(t))
    return tuple(ra)


@dataclass(frozen=True)
class Muc:
    """MỘT điểm chứng cứ của dashboard (đúng các trường, chép nguyên văn)."""
    idx: int                       # số thứ tự trong dashboard = số ở «Bằng chứng chi tiết» của ghi chú chủ đề
    tieu_de: str
    nguon: str = ""                # source
    to_chuc: str = ""              # org
    nam: str = ""                  # dateVersion
    thiet_ke: str = ""             # design
    quan_the: str = ""             # population
    ho_so: str = ""                # tên hồ sơ nguồn ở «04 Bằng chứng» ("" nếu không có PMID/DOI)
    co_dinh_danh: bool = False     # có PMID/DOI
    rut: str = ""                  # mã rút bài của lượt dựng (da-rut · quan-ngai · rut-va-thay · rut-da-xem-xet · da-kiem-con-han · chua-kiem-rut-bai)
    ghi_rut: str = ""              # ghi chú của sổ xác minh cho mã rút bài (người/ngày xem xét, nguồn kiểm) — chữ nguyên văn
    grade: str = ""
    grade_by: str = ""
    chuan_muc: str = ""            # normativeBasis
    dec: str = ""
    hanh_dong: str = ""            # action
    boi_canh: str = ""             # vn
    loi_ich: str = ""              # effectText (hoặc hiệu số đã định dạng khi effectText trống)
    goc_so: str = ""               # hiệu số là kết cục chính hay phụ, và nằm ở chỗ nào của bài (effect.outcome_role · outcome · source_location)
    an_toan: str = ""              # safety
    theo_doi: str = ""             # monitoring
    canh_bao: str = ""             # flag
    ma: str = ""                   # id của mục trong dashboard (ITEM-NN) — mã mà kết luận dẫn chiếu
    pmid: str = ""                 # PMID đã chuẩn hoá ⇒ liên kết PubMed
    doi: str = ""                  # DOI đã chuẩn hoá ⇒ liên kết doi.org
    tai_lieu: tuple = ()           # references — trích dẫn kiểu Vancouver của dashboard, nguyên văn
    trich_dan: str = ""            # trích dẫn NLM/ICMJE dựng từ bản ghi PubMed ("" = kho không có bản ghi)
    trich_dan_khac: tuple = ()     # ((chuỗi references, trích dẫn NLM/ICMJE), …) — tài liệu KHÁC bài chính mà kho PubMed có bản ghi khớp
    ghi_them: str = ""             # chữ dashboard ghi trong chuỗi trích dẫn mà bản ghi PubMed không có (tên thử nghiệm, điều khoản bản quyền)
    ban_moi: tuple = ()            # các dòng Markdown về bản MỚI HƠN của nguồn mà dashboard CHƯA ghi đã đối chiếu (lớp nguồn)
    ban_moi_da_xet: tuple = ()     # bản mới hơn mà chính dashboard ghi đã đối chiếu — chỉ hiện ở hàng của thẻ, không báo động
    thong_bao: tuple = ()          # nguồn là bản đăng lại, hoặc chính nó là thông báo rút bài khác (PubMed) — nối vào ô tình trạng rút bài
    dinh_chinh: tuple = ()         # các dòng Markdown về đính chính đã công bố (lớp nguồn)
    tham_dinh: str = ""            # kết luận thẩm định phương pháp, đã kèm người đánh giá (lớp nguồn)
    lech_trich_dan: tuple = ()     # trường mà trích dẫn của dashboard khác bản ghi PubMed
    can_cu: str = ""               # gradeSource — căn cứ phân hạng, nguyên văn
    can_thiep: str = ""            # pico.I của mục: can thiệp, phơi nhiễm, xét nghiệm hoặc yếu tố tiên lượng, kèm liều
    so_sanh: str = ""              # pico.C của mục
    ket_cuc: str = ""              # pico.O của mục
    nhan_khung: tuple = tuple(NHAN_KHUNG_THUONG.values())   # nhãn ba hàng I · C · O theo loại câu hỏi (`nhan_khung()`)
    muc_doc: str = ""              # appraisalCompleteness: full · partial · "" (dashboard chưa khai)
    url: str = ""                  # url của nguồn không có PMID/DOI (nhãn thuốc, trang của cơ quan quản lý)
    cung_nguon: tuple = ()         # khuyến cáo ở VẤN ĐỀ KHÁC dùng chính nguồn này (`CungNguon`, …) — điền ở `gan_lien_quan`
    hinh: dict | None = field(default=None, hash=False)     # ô hình ảnh (`TBC.hinh_anh_muc`): ảnh thật, dấu hiệu, bối cảnh; None ⇒ mục không có
    cho_van_de: tuple = ()         # tên các trang vấn đề dùng hình ảnh của mục này (sync/hinh-anh-theo-van-de.json)


@dataclass(frozen=True)
class CungNguon:
    """Một khuyến cáo ở trang vấn đề KHÁC dựa trên cùng nguồn (cùng hồ sơ nguồn, PMID hoặc DOI)."""
    trang: str                     # tên trang vấn đề
    the: str                       # tiêu đề thẻ khuyến cáo (neo)
    ma: str                        # mã hiển thị
    dec: str                       # quyết định Ở TRANG ĐÓ
    sat: bool = False              # cùng một điều được khuyến cáo: nguồn là một nghiên cứu, hoặc hai tên khuyến cáo gần trùng nhau
    khac: bool = False             # `sat` mà quyết định khác nhau — chỉ đặt cạnh, không phán bên nào đúng


@dataclass(frozen=True)
class VanDe:
    slug: str                      # ghi chú chủ đề HIỆN HÀNH ở «03 Chủ đề»
    cau_hoi: str
    pico: tuple = ()               # (("P", văn bản), …) — meta.pico nguyên văn
    cap_nhat: str = ""
    ket_luan: str = ""
    nen_lam: tuple = ()
    khong_nen: tuple = ()
    co_do: tuple = ()
    etd: tuple = ()                # ((khoá, văn bản), …) theo thứ tự ETD, chỉ trường có chữ
    muc: tuple = ()
    chuyen_khoa: str = CHUA_XEP
    ck_phu: tuple = ()
    so_ban: int = 1
    ban_cu: tuple = ()             # slug các bản nối tiếp CŨ hơn
    kts: tuple = ()                # ((hạng, (mã loại…), số mục, tiêu đề mục), …) khoảng trống chạm chủ đề này
    lien_quan: tuple = ()          # ((tên trang vấn đề khác, số nguồn chung, cập nhật ISO), …) — điền ở `tep` qua `gan_lien_quan`
    de_tai: tuple = ()             # tên ghi chú đề tài nghiên cứu trích nguồn của chủ đề
    the_so_cai: int | None = None  # số thẻ sổ cái của bản này (None = không đo được)
    co_kt: bool = True             # lớp khoảng trống có nạp được không (False ⇒ ⑥ «chưa đo được»)
    nguon_doi: str = ""            # ngày ISO của bản gần nhất mà DANH MỤC nguồn thật sự đổi ("" = không rõ)
    do_manh: tuple = ()            # thân mục 4 dựng sẵn (`obsidian_dong_chay.than_do_manh`); () = lớp đó không nạp được
    chua_chac: tuple = ()          # thân mục 7 dựng sẵn (`obsidian_khoang_trong.than_chua_chac`); () = lớp đó không nạp được
    trang_dieu_tri: tuple = ()     # trang TIÊN LƯỢNG không có khung EtD ⇒ tên trang xử trí cùng nguồn có khung đó (`gan_lien_quan`)
    ten_goi: tuple = ()            # tên gọi khác của bệnh (viết tắt, tiếng Anh) cho «Mở nhanh» — chỉ trang chính của bệnh đó
    hinh: tuple = ()               # ((tên trang của bảng hình ảnh, Muc), …) hình ảnh nối vào vấn đề này
    hinh_khong: str = ""           # lý do đã ghi vì sao vấn đề này không cần hình ảnh
    nhan: str = ""                 # tên đặt sẵn của trang (bảng hình ảnh: «Chẩn đoán hình ảnh — hô hấp»); "" ⇒ lấy từ câu hỏi


# ───────────────────────────── tiện ích chữ ─────────────────────────────
def _o(s) -> str:
    """Chữ dashboard trên MỘT dòng Markdown: NFC, gộp khoảng trắng, chống `[[ ]]` làm vỡ liên kết. Không rút gọn."""
    t = unicodedata.normalize("NFC", str(s if s is not None else ""))
    t = re.sub(r"\s+", " ", t).strip()
    return thoat_sao(t.replace("[[", "[\\[").replace("]]", "]\\]"))


# Dấu «*» ĐƠN trong chữ lâm sàng («HLA-B*58:01», «venlafaxine*», «mức A*»): hai dấu trên một dòng bị Markdown hiểu là in nghiêng và
# BIẾN MẤT khỏi màn hình («HLA-B58:01») — đo 22/12/2026 bằng bộ phân tích của Obsidian: 195 tên alen ở 22 ghi chú, 7 trang vấn đề.
# Thoát thành «\\*» khi chữ dashboard đi vào trang; «**…**» của hệ thống và dấu đã thoát giữ nguyên (gọi hai lần không đổi).
RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def thoat_sao(s: str) -> str:
    return RE_SAO_DON.sub(r"\\*", s)


_RE_TRONG = re.compile(r"[—–\-.\s]*")


def co_chu(s) -> bool:
    """Trường có NỘI DUNG: dashboard ghi «—» cho ô không áp dụng (đo 22/12/2026: 766 «Theo dõi», 89 «Bối cảnh Việt Nam») ⇒ coi là trống."""
    return not _RE_TRONG.fullmatch(_o(s))


def _o_bang(s) -> str:
    """Chữ trong MỘT ô bảng Markdown: như `_o`, thêm thoát «|» (không làm vỡ cột)."""
    return _o(s).replace("|", "\\|")


def ngay_vn(s) -> str:
    """Ngày ISO «2026-11-14» ⇒ «14/11/2026» (cách ghi ngày của người đọc); chuỗi khác giữ nguyên văn."""
    t = _o(s)
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", t)
    return "%s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else t


def _ngay_khoa(d: str, m: str, y: str) -> tuple:
    return int(y), int(m), int(d)


# ───────────────────────────── liên kết ─────────────────────────────
_MA_HOA = {"%": "%25", " ": "%20", "(": "%28", ")": "%29", "<": "%3C", ">": "%3E", "#": "%23", "^": "%5E", "[": "%5B", "]": "%5D",
           "|": "%7C", "\\": "%5C"}


def ma_hoa_duong(p: str) -> str:
    """Đường dẫn trong liên kết Markdown: mã hoá đúng các ký tự phá cú pháp (khoảng trắng, ngoặc, «|» trong bảng…); chữ Việt giữ
    nguyên để tệp `.md` vẫn đọc được. Obsidian giải mã rồi phân giải (đo bằng `obsidian eval` 05/12/2026)."""
    return "".join(_MA_HOA.get(c, c) for c in unicodedata.normalize("NFC", p))


def neo(tieu_de: str) -> str:
    """Neo `#…` tới một tiêu đề CÙNG trang (chữ tiêu đề nguyên văn, đã mã hoá)."""
    return "#" + ma_hoa_duong(tieu_de)


def _chu_lien_ket(s: str) -> str:
    """Chữ hiển thị của một liên kết Markdown, an toàn trong ô bảng."""
    return _o_bang(s).replace("[", "\\[").replace("]", "\\]")


def lien_md(chu: str, dich: str) -> str:
    return "[%s](%s)" % (_chu_lien_ket(chu), dich)


def url_pubmed(pmid: str) -> str:
    return "https://pubmed.ncbi.nlm.nih.gov/%s/" % quote(str(pmid).strip(), safe="")


def url_doi(doi: str) -> str:
    return "https://doi.org/" + quote(str(doi).strip(), safe="/")


def ma_hien(m) -> str:
    """Mã hiển thị của một khuyến cáo: id dashboard (ITEM-NN); dashboard không ghi id ⇒ «số <thứ tự>» (không bịa mã)."""
    return _o(m.ma) if m.ma else "số %d" % m.idx


def tieu_de_the(m) -> str:
    """Tiêu đề thẻ khuyến cáo — chỉ «Khuyến cáo <mã>» để neo luôn trúng (tên khuyến cáo nằm ở hàng đầu bảng của thẻ)."""
    t = "Khuyến cáo %s" % ma_hien(m)
    return t if RE_TIEU_DE_AN_TOAN.fullmatch(t) else "Khuyến cáo số %d" % m.idx


# TÊN TRƯỜNG VÀ MÃ GIÁ TRỊ của dashboard lọt vào chữ cho người đọc («không đổi decision/gradeLevel», «gradeLevel «na»», «apply/na/drug-
# label»). Đo 22/12/2026 trên vault: gradeLevel 4.570 chỗ, `decision` đi kèm nó, normativeBasis 369, effectText 205. Đổi sang đúng nhãn mà
# trang dùng ở hàng tương ứng; chỉ đổi tên trường và mã, không đổi mệnh đề nào. Chữ tiếng Anh thật («Clinical decision rules», «points to
# consider», «shared decision-making») không phải tên trường ⇒ giữ nguyên.
TEN_MAY = {"gradeLevel": "mức chắc chắn", "normativeBasis": "cơ sở của khuyến cáo", "effectText": "hiệu quả trên kết cục",
           "gradeSource": "cơ sở phân hạng", "gradeBy": "người phân hạng", "appraisalCompleteness": "mức đọc nguồn",
           "vietnamFit": "bối cảnh Việt Nam", "frameLabels": "nhãn khung câu hỏi", "decision": "quyết định"}
_MA_MUC_CC, _MA_QD = r"(?:high|mod|low|vlow|na)", r"(?:apply|consider|notyet)"
_MO, _DONG = r"[«'\"“‘]?", r"[»'\"”’]?"
_CAMEL = "|".join(k for k in TEN_MAY if k != "decision")
_RE_VUNG_GIU = re.compile(r"`[^`\n]*`|\]\([^)\n]*\)|\[\[[^\[\]|\n]*|https?://[^\s|<>)]+|<!--.*?-->")
_RE_DOI_MAY = [
    # cặp mã đi liền: «apply/na», «na · apply», «(consider, 'mod')»
    (re.compile(r"(?<![\w/-])(%s)(%s)(%s)(\s*[·/,]\s*)(%s)(%s)(%s)(?![\w-])" % (_MO, _MA_QD, _DONG, _MO, _MA_MUC_CC, _DONG)),
     lambda m: "«%s»%s«%s»" % (DEC[m[2]], m[4], _nhan_cc(m[6]))),
    (re.compile(r"(?<![\w/-])(%s)(%s)(%s)(\s*[·/,—–]\s*)(%s)(%s)(%s)(?![\w-])" % (_MO, _MA_MUC_CC, _DONG, _MO, _MA_QD, _DONG)),
     lambda m: "«%s»%s«%s»" % (_nhan_cc(m[2]), m[4], DEC[m[6]])),
    # mã đứng sau tên trường: «gradeLevel giữ «na»», «gradeLevel mod→na»
    (re.compile(r"(?<!\w)(gradeLevel(?!\w)[^.;|\n<]{0,40}?)(?<![\w-])%s(%s)%s(?![\w-])((?:\s*→\s*%s%s%s(?![\w-]))*)" % (
        _MO, _MA_MUC_CC, _DONG, _MO, _MA_MUC_CC, _DONG)),
     lambda m: "%s«%s»%s" % (m[1], _nhan_cc(m[2]), re.sub(r"%s(%s)%s(?![\w-])" % (_MO, _MA_MUC_CC, _DONG), lambda y: "«%s»" % _nhan_cc(y[1]), m[3]))),
    (re.compile(r"(?<!\w)(normativeBasis(?!\w)[^.;|\n<]{0,20}?)%s(contraindication|drug-label)%s(?![\w-])" % (_MO, _DONG)),
     lambda m: "%s«%s»" % (m[1], CHUAN_MUC[m[2]])),
    (re.compile(r"(?<!\w)(appraisalCompleteness(?!\w)\W{0,5})%s(full|partial)%s(?![\w-])" % (_MO, _DONG)),
     lambda m: "%s«%s»" % (m[1], {"full": "toàn văn", "partial": "tóm tắt"}[m[2]])),
    # mã đứng một mình nhưng không thể là chữ thường: trong ngoặc kép, hoặc từ ghép chỉ hệ này dùng
    (re.compile(r"(?<![\w/-])%s(%s)%s(\s*(?:→|/|\+|,|·|và|hoặc|hay)\s*)%s(%s)%s(?![\w-])" % (_MO, _MA_QD, _DONG, _MO, _MA_QD, _DONG)),
     lambda m: "«%s»%s«%s»" % (DEC[m[1]], m[2], DEC[m[3]])),
    (re.compile(r"[«'“‘](%s)[»'”’](?![\w-])" % _MA_QD), lambda m: "«%s»" % DEC[m[1]]),
    (re.compile(r"(?<![\w/-])(notyet)(?![\w-])|(?<=\()(apply|consider)(?=\)|[,;]\s)|(?<=[,—–:]\s)(apply|consider)(?=\))"),
     lambda m: "«%s»" % DEC[m[1] or m[2] or m[3]]),
    (re.compile(r"(?<!\w)([Mm]ục|đặt|giữ|xếp|vẫn|hạ|nâng) (apply|consider)(?![\w-])"), lambda m: "%s «%s»" % (m[1], DEC[m[2]])),
    (re.compile(r"%s(?<![\w-])(guideline-strong-rec|guideline-explicit-criteria|official-classification)%s(?![\w-])" % (_MO, _DONG)),
     lambda m: "«%s»" % CHUAN_MUC[m[1]]),
    # `decision` chỉ là tên trường khi đứng cạnh tên trường khác, cạnh mã, hoặc giữa câu tiếng Việt
    (re.compile(r"(?<![\w-])decision(?=\s*(?:/|,|hay|hoặc|và|\+|&|·)\s*(?:%s)(?!\w))" % _CAMEL), lambda m: TEN_MAY["decision"]),
    (re.compile(r"((?:%s)\s*(?:/|,|hay|hoặc|và|\+|&|·)\s*)decision(?![\w-])" % _CAMEL), lambda m: m[1] + TEN_MAY["decision"]),
    (re.compile(r"(?<![\w-])decision(?=\s*[=:]?\s*[«'“‘]|\s+(?:giữ|đã|như|cũ|của|là|không|vẫn|theo|ở|để|ghi|tối đa|bác sĩ)(?!\w))"), lambda m: TEN_MAY["decision"]),
    (re.compile(r"(?<!\w)(%s)(?!\w)" % _CAMEL), lambda m: TEN_MAY[m[1]]),
]
_RE_CO_MAY = re.compile(r"(?<!\w)(?:%s|%s|guideline-\w+-\w+|official-classification)(?!\w)" % (_CAMEL, _MA_QD))
_RE_DAU_CAU_MAY = re.compile(r"((?:^|[.!?]\s|<br>|\|\s|•\s|^\s*(?:[-*]|\d+\.)\s)(?:\*\*)?)(%s)" % "|".join(sorted(TEN_MAY.values(), key=len, reverse=True)))


def _nhan_cc(ma: str) -> str:
    return "Không phân hạng" if ma == "na" else GRADE[ma]


def doi_ten_truong(text: str) -> str:
    """Chữ Markdown của một ghi chú đã đổi tên trường và mã giá trị của dashboard sang nhãn tiếng Việt của trang. Không đụng khung YAML, khối
    mã, mã nội dòng, đích liên kết, địa chỉ web. Áp lần hai không đổi gì."""
    if not _RE_CO_MAY.search(text):
        return text
    dong, ra, ma, i = text.split("\n"), [], False, 0
    if dong[0].strip() == "---":
        i = next((k for k in range(1, len(dong)) if dong[k].strip() == "---"), -1) + 1
    ra = dong[:i]
    for d in dong[i:]:
        if d.lstrip("> ").startswith(("```", "~~~")):
            ma = not ma
        elif not ma and _RE_CO_MAY.search(d):
            d = _doi_may_dong(d)
        ra.append(d)
    return "\n".join(ra)


def _doi_may_dong(d: str) -> str:
    giu: list = []

    def cat(m):
        giu.append(m.group(0))
        return "\x00%d\x00" % (len(giu) - 1)
    t = goc = _RE_VUNG_GIU.sub(cat, d)
    for r, f in _RE_DOI_MAY:
        t = r.sub(f, t)
    if t == goc:
        return d
    t = _RE_DAU_CAU_MAY.sub(lambda m: m[1] + m[2][:1].upper() + m[2][1:], t)
    return re.sub("\x00(\\d+)\x00", lambda m: giu[int(m[1])], t)


# Mã khuyến cáo của DASHBOARD KHÁC: «SuyTim_…_20261217 ITEM-06, ITEM-21» hoặc «dashboard Trầm cảm 20261105 (ITEM-06, ITEM-21)». Ngược lại
# «(ITEM-30; dashboard Rượu)» là mã của CHÍNH trang này (đo 22/12/2026 trên mọi kết luận hiện hành).
# Bảng chi tiết của khuyến cáo nhắc mã theo nhiều cách hơn kết luận (đo 22/12/2026: 4.614 chỗ): không có ngày («dashboard Loãng xương
# ITEM-56»), không có chữ dashboard («BPH 20261106 ITEM-07»), hoặc tên đứng SAU mã («ITEM-08 của dashboard ThoaiHoaKhop_…_20261217»). Trỏ
# nhầm khuyến cáo nguy hiểm hơn không trỏ ⇒ có dấu hiệu là mã của nơi khác mà không biết CHẮC trang nào thì giữ nguyên chữ.
_DAY_MA = r"(?:[\s,;/+&(\[«]|và|mục|ITEM-\d+)*"
_SLUG = r"(?:WebDashboard_EBM_)?(?P<slug>\w+_\d{8})(?!\d)"
# Ngoặc đứng NGAY sau tên hoặc ngày của dashboard kia chứa mã nào thì mã ấy là của dashboard đó: «Rượu 20261106 (CTFPHC ITEM-28/29; ATS ITEM-32)».
_SAU_TEN = r"(?:\s*\((?:[^()|<]|\([^()|<]*\))*\))?" + _DAY_MA
_NGAY_THANG = r"(?:0?[1-9]|[12]\d|3[01])/(?:0?[1-9]|1[0-2])(?:/\d{4})?"
RE_MA_NOI_KHAC = re.compile(
    _SLUG + r"(?:\.html)?[`»)]*%s"
    r"|\bdashboard\s+(?!này\b|hiện\b|[^).;|<]{0,80}?\w_\d{8})[^).;|<]{2,80}?[\s(](?=ITEM-\d)%s"
    r"|(?<![\d_])20\d{6}(?!\d)[`»)]*%s"
    r"|(?<![\w/-])%s(?![\d/])[`»)]*%s"
    r"|(?<!\w)(?:[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+|(?:[A-Z][a-z]+){2,})\s*%s"          # tên dashboard bỏ ngày: «ViemDaDay ITEM-48»
    r"|\bnhất quán\s+(?:với\s+)?(?!ITEM-)[^().;,|<]{2,60}?\s(?=ITEM-\d)%s" % (_SAU_TEN, _DAY_MA, _SAU_TEN, _NGAY_THANG, _DAY_MA, _DAY_MA, _DAY_MA))
# «ITEM-08 của dashboard X_20261217», «ITEM-17 trang Béo phì», «ITEM-05 bản cũ»; «… bản này», «… trang này» là chính trang này.
RE_MA_NOI_SAU = re.compile(r"(?:ITEM-\d+\s*(?:,|/|và|–|-|\+)\s*)*ITEM-\d+\s*(?:\([^()]{0,60}\)\s*)?(?:của|ở|trong|bên|thuộc|tại)?\s*"
                           r"(?:(?:các |những )?(?:dashboard|bản|trang|hồ sơ|phiếu|gói)\s+(?!này\b|hiện\b|đầy đủ\b)[`«]?(?:" + _SLUG + r")?"
                           r"|(?<=của )[`«]?" + _SLUG.replace("slug", "slug2") + r")")
RE_CO_NHAC = re.compile(r"ITEM-\d|PMID|_\d{8}")
RE_LIEN_SAN = re.compile(r"\[\[[^\[\]\n]*\]\]|(?<!\\)\[(?:\\.|[^\[\]\\\n])*\]\([^)\s]*\)|`[^`\n]*`|https?://[^\s|<>)]+")
RE_NHAC_PMID = re.compile(r"(?<![\w/])PMID:?\s*(\d{6,9})(?![\d.]*\d)")
RE_NHAC_SLUG = re.compile(r"(?<![\w/])" + _SLUG + r"(?!\w)")


@dataclass(frozen=True)
class BanDoLien:
    """Đích liên kết có thật trong vault, dùng cho chữ của mọi trang vấn đề. Rỗng ⇒ chỉ nối trong trang."""
    the: dict = field(default_factory=dict)      # {mã dashboard HIỆN HÀNH: (tên trang vấn đề, {số ITEM: tiêu đề thẻ})}
    chu_de: frozenset = frozenset()              # mã dashboard có ghi chú ở «03 Chủ đề» (gồm bản cũ)
    ho_so: dict = field(default_factory=dict)    # {PMID: tên hồ sơ nguồn}


def the_theo_ma(muc) -> dict:
    """{số ITEM: tiêu đề thẻ} của một trang; mã trùng ⇒ thẻ đứng trước."""
    the: dict = {}
    for m in muc:
        mm = RE_MA_MUC.fullmatch(m.ma or "")
        if mm:
            the.setdefault(int(mm.group(1)), tieu_de_the(m))
    return the


def gan_lien_ma(text: str, muc, slug: str = "", bd: BanDoLien | None = None, bang: bool = False, bo_ma: str = "", bo_pmid: str = "",
                chi_pmid: bool = False) -> str:
    """Biến chỗ NHẮC trong chữ thành liên kết bấm được; chữ hiển thị giữ nguyên văn. «ITEM-NN» của trang này ⇒ thẻ trên trang; đứng cạnh
    mã dashboard khác còn hiện hành ⇒ đúng thẻ ở trang đó; của nơi khác mà không rõ trang, hoặc không có thẻ ⇒ giữ chữ. Với `bd`: «PMID n»
    ⇒ hồ sơ nguồn trong kho (không có ⇒ PubMed), mã dashboard ⇒ trang của nó. Chữ đã là liên kết hoặc mã nội dòng ⇒ không đụng. `bang`:
    đang ở ô bảng; `bo_ma`, `bo_pmid`: mã và PMID của chính thẻ (không tự trỏ mình); `chi_pmid`: chỉ nối PMID (ô tài liệu tham khảo)."""
    if not RE_CO_NHAC.search(text):
        return text
    san = [x.span() for x in RE_LIEN_SAN.finditer(text)]
    ngan, bd = "\\|" if bang else "|", bd or BanDoLien()
    the, thay = the_theo_ma(muc), []

    def trong(a: int, ds) -> bool:
        return any(x <= a < y for x, y in ds)

    def lien_trang(sl: str, so: int, chu: str) -> str:
        ten, ds = bd.the.get(sl, ("", {}))
        return "[[%s#%s%s%s]]" % (ten, ds[so], ngan, chu) if so in ds else chu
    if "ITEM-" in text and not chi_pmid:
        sau = list(RE_MA_NOI_SAU.finditer(text))
        khoang_sau = [x.span() for x in sau]
        dich: dict = {}                                     # vị trí mã ⇒ mã dashboard ("" = nơi khác, không rõ trang nào)
        for x in RE_MA_NOI_KHAC.finditer(text):
            if x.group("slug") and x.group("slug") == slug:
                continue
            # mã dashboard này đã là của khuyến cáo đứng TRƯỚC nó («ITEM-08 của dashboard X, ITEM-09») ⇒ không suy cho mã đứng sau
            sl = "" if x.group("slug") is None or trong(x.start("slug"), khoang_sau) else x.group("slug")
            for y in RE_MA_MUC.finditer(text, x.start(), x.end()):
                dich[y.start()] = sl
        for x in sau:
            sl, cac = x.group("slug") or x.group("slug2") or "", [y.start() for y in RE_MA_MUC.finditer(text, x.start(), x.end())]
            for y in cac:                                   # dãy «ITEM-12, ITEM-15 của dashboard X»: chỉ mã sát tên là chắc chắn
                dich[y] = sl if y == cac[-1] else ""
        for y in RE_MA_MUC.finditer(text):
            so = int(y.group(1))
            if trong(y.start(), san):
                continue
            noi = dich.get(y.start())
            if noi is not None and (noi != slug or not slug):
                moi = lien_trang(noi, so, y.group(0))
            else:
                moi = "[%s](%s)" % (y.group(0), neo(the[so])) if so in the and y.group(0) != bo_ma else y.group(0)
            if moi != y.group(0):
                thay.append((y.start(), y.end(), moi))
    for y in RE_NHAC_PMID.finditer(text) if bd.the else ():
        if y.group(1) != bo_pmid and not trong(y.start(), san):
            hs = bd.ho_so.get(y.group(1), "")
            thay.append((y.start(), y.end(), "[[%s%s%s]]" % (hs, ngan, y.group(0)) if hs else "[%s](%s)" % (y.group(0), url_pubmed(y.group(1)))))
    for y in RE_NHAC_SLUG.finditer(text) if bd.the and not chi_pmid else ():
        sl = y.group("slug")
        if sl != slug and not trong(y.start(), san) and (sl in bd.the or sl in bd.chu_de):
            thay.append((y.start(), y.end(), "[[%s]]" % (bd.the[sl][0] if sl in bd.the else sl)))
    ra, i = [], 0
    for a, b, moi in sorted(thay):
        # chữ gốc «[ITEM-12: …]» ⇒ «\[[ITEM-12](…): …]»: thoát «[» đứng trước để không thành «[[» (Obsidian đọc «[[» là mở liên kết
        # vault) — hiển thị vẫn là «[». Đo 05/12/2026: gặp ở hồ sơ «Tuân thủ điều trị ở bệnh mạn ngoại trú».
        truoc = text[i:a]
        if truoc.endswith("[") and not truoc.endswith("\\["):
            truoc = truoc[:-1] + "\\["
        ra += [truoc, moi]
        i = b
    return "".join(ra) + text[i:]


def tach_cau(s) -> list:
    """Tách chữ dashboard thành câu (theo thứ tự gốc, không bỏ chữ nào): cắt sau «. ! ?» + khoảng trắng khi chữ kế tiếp viết hoa,
    là số hoặc mở ngoặc/ngoặc kép; KHÔNG cắt trong ngoặc, sau chữ viết tắt («vd.», «TS.», «et al.») hay chữ cái đơn («A.»)."""
    return _tach_cau_tho(_o(s))


def _tach_cau_tho(t: str, mo: str = "«(\"“") -> list:
    """Thân của `tach_cau` trên chữ ĐÃ chuẩn hoá (không thoát Markdown). `mo` = ký tự mở câu mới sau dấu chấm."""
    ra, bd, sau, n = [], 0, 0, len(t)
    for i, c in enumerate(t):
        if c in "([{":
            sau += 1
        elif c in ")]}":
            sau = max(0, sau - 1)
        elif c in ".!?" and sau == 0 and i + 2 < n and t[i + 1] == " ":
            k = t[i + 2]
            if (k.isupper() or k.isdigit() or k in mo) and not _VIET_TAT.search(t[bd:i + 1]):
                ra.append(t[bd:i + 1].strip())
                bd = i + 2
    if t[bd:].strip():
        ra.append(t[bd:].strip())
    return ra


# ───────────────────────────── bỏ nhãn «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» ─────────────────────────────
def _phan_con_lai_trong_ngoac(trong: str) -> str:
    """Chữ còn lại trong một ngoặc sau khi bỏ cụm «CẦN XÁC NHẬN TẠI ĐƠN VỊ» cùng dấu nối dính với nó («—», «:», «,», chữ «về» ngay
    sau cụm). Ví dụ «CẦN XÁC NHẬN TẠI ĐƠN VỊ — CANMAT không nêu tần suất» ⇒ «CANMAT không nêu tần suất»; «BHYT CẦN XÁC NHẬN TẠI ĐƠN
    VỊ» ⇒ «BHYT»; chỉ có cụm ⇒ rỗng."""
    t = trong
    while True:
        m = RE_CUM_TU_DON_VI.search(t)
        if not m:
            return t.strip()
        truoc = t[:m.start()].rstrip(" \t,;:—–-")
        sau = re.sub(r"^[\s,;:—–-]*(?:về\s+)?", "", t[m.end():], flags=re.IGNORECASE).strip()
        t = truoc + (" — " if truoc.strip() and sau else "") + sau


def _chu_thay_nhan(truoc: str, sau: str) -> str:
    """Chữ đặt vào chỗ một nhãn «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» vừa bỏ; rỗng = chỉ bỏ nhãn (câu vẫn trọn nghĩa). `truoc`, `sau`: chữ
    đứng trước và sau nhãn. Có chữ thay khi bỏ nhãn làm câu cụt («Tờ hướng dẫn tại VN: [nhãn].», «còn … thì [nhãn] tại Cục …», «giá/BHYT
    [nhãn]», «[nhãn] về sẵn có»), biến điều chưa chắc thành khẳng định («[nhãn] sẵn có phế dung kế»), hoặc khi câu nói về chính cái nhãn
    («đều gắn nhãn [nhãn] vì …»)."""
    t, s = truoc.rstrip(), sau.lstrip()
    ve = _RE_TACH_VE.split(t.rstrip(" —–-"))[-1].strip()
    het = not s or s[0] in ".!?…);,(\n" or sau[:1] == "\n"
    thuong = s[:1].islower()
    if _RE_NHAC_TEN_NHAN.search(ve):
        return "«" + CHU_CHUA_XM + "»"
    if re.search(r"(?i)(?:^|\W)vẫn$", ve) or (re.search(r"(?i)(?:^|\W)cần$", ve) and not re.search(r"(?i)(?:^|\W)khi cần$", ve)):
        return "xác minh" if ve.lower().endswith("cần") else "cần xác minh"
    if re.search(r"(?i)(?:^|\W)thì$", ve):
        return CHU_CHUA_XM
    if t.endswith(":") and het:
        return CHU_CHUA_XM
    if het:
        return CHU_CHUA_XM if ve and _RE_VE_CHI_NEU_TEN.fullmatch(ve) and _RE_CO_TEN_VIEC.search(ve) else ""
    if (not t or t[-1] in _KET_CAU or t.endswith("\n")) and s[0] in ":—–":
        return CHU_CHUA_XM
    if thuong and (re.match(r"về(?!\w)", s) or _RE_SAN_CO.match(s)):
        return ("; " if ve.lower().startswith("cân nhắc") or t.endswith(")") else "") + CHU_CHUA_XM
    if thuong and t and (t[-1].isalnum() or t[-1] in "%),+") and not _RE_NOI_TIEP_CAU.match(s):
        return CHU_CHUA_XM if t[-1] in ",+" else "; " + CHU_CHUA_XM      # «khả thi tại phòng khám [nhãn] quy trình đo»: hai vế dính nhau
    return ""


def bo_nhan_don_vi(s) -> str:
    """Chữ dashboard đã bỏ cụm «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» (bác sĩ 05/12/2026: «Chỉ là bỏ cụm từ [CẦN XÁC NHẬN TẠI ĐƠN VỊ]»).
    Chữ không có cụm trong ngoặc ⇒ trả NGUYÊN đối tượng cũ. Ngoặc chỉ có cụm ⇒ bỏ cả ngoặc, rồi chỉ dọn dấu do chỗ bỏ để lại (khoảng
    trắng thừa, khoảng trắng trước dấu câu, ngoặc tròn rỗng, «—» treo, dấu phân cách lặp); nhãn đứng đầu câu thì viết hoa chữ đầu phần
    còn lại. Bỏ nhãn mà câu cụt hoặc đổi nghĩa ⇒ thay bằng «chưa xác minh» (`_chu_thay_nhan`, 22/12/2026). Ngoặc có cụm kèm chữ khác ⇒
    giữ ngoặc với chữ đó, thêm «: chưa xác minh» khi chữ còn lại đứng một mình không trọn nghĩa. Văn xuôi ngoài ngoặc, nhãn khác («[CẦN
    ĐỌC TOÀN VĂN]», «[CẦN XÁC NHẬN]»…), ngắt dòng: giữ nguyên. Không xoá chữ nào khác."""
    if not isinstance(s, str):
        return s
    t = unicodedata.normalize("NFC", s)
    if not RE_NHAN_DON_VI.search(t):
        return s
    ra, bd = [], 0
    for m in RE_NHAN_DON_VI.finditer(t):
        con = _phan_con_lai_trong_ngoac(m.group(0)[1:-1])
        if con:                                        # ngoặc còn chữ khác ⇒ giữ ngoặc, chỉ bỏ cụm
            duoi = "" if _RE_NGOAC_TRON_NGHIA.search(con) else ": " + CHU_CHUA_XM
            ra.append(t[bd:m.start()] + "[" + con + duoi + "]")
            bd = m.end()
            continue
        truoc = "".join(ra) + t[bd:m.start()]
        dau_cau = not truoc.strip() or truoc.rstrip()[-1:] in _KET_CAU
        thay = _chu_thay_nhan(truoc, t[m.end():])
        ra = [truoc]
        bd = m.end()
        if thay:
            if thay.startswith(";"):
                ra = [truoc.rstrip()]
            elif truoc.strip() and not truoc[-1:].isspace() and truoc[-1:] not in "(/":
                ra.append(" ")
            ra.append(thay[0].upper() + thay[1:] if dau_cau else thay)
            if t[bd:bd + 1].isalnum():
                ra.append(" ")
        elif dau_cau:                                  # nhãn mở câu ⇒ phần sau là đầu câu mới
            bd += re.match(r"[ \t:;,—–-]*", t[bd:]).end()
            if truoc.strip():
                ra.append(" ")
            if t[bd:bd + 1].islower():
                ra.append(t[bd].upper())
                bd += 1
    t = "".join(ra) + t[bd:]
    t = re.sub(r"\(\s*\)", "", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"[ \t]+(?:[:—–]|-(?=[ \t]))[ \t]*(?=[.,;:!?…)]|$)", "", t)  # «… — [nhãn])» ⇒ «…)»
    t = re.sub(r":[ \t]*(?=[.,;!?…)]|$)", "", t)
    t = re.sub(r"[ \t]+([.,;:!?…)])", r"\1", t)
    t = re.sub(r",[ \t]*(?=[,;])", "", t)                     # «X, [nhãn], Y» ⇒ «X, Y»
    t = re.sub(r";[ \t]*(?=;)", "", t)
    t = re.sub(r"([,;])[ \t]*(?=[.!?…)])", "", t)            # «, .» do bỏ nhãn giữa hai dấu
    t = re.sub(r"[ \t]+\n|\n[ \t]+", "\n", t)
    return t.strip()


def bo_nhan_don_vi_data(o):
    """Bản sao khối DATA (hoặc dữ liệu tóm tắt) đã bỏ nhãn «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» ở MỌI chuỗi; phần tử danh sách chỉ có mỗi nhãn
    (sau khi bỏ thành rỗng) thì bỏ khỏi danh sách. Không sửa dữ liệu đầu vào."""
    if isinstance(o, dict):
        return {k: bo_nhan_don_vi_data(v) for k, v in o.items()}
    if isinstance(o, list):
        ra = []
        for v in o:
            x = bo_nhan_don_vi_data(v)
            if not (isinstance(v, str) and v.strip() and x == ""):
                ra.append(x)
        return ra
    return bo_nhan_don_vi(o)


def ket_luan_cau_truc(s) -> tuple:
    """(câu kết luận chính…, ((ngày dd/mm/yyyy, chữ của bản cập nhật), …)) — nay ỦY QUYỀN cho nguồn chuẩn `TBC.cau_truc_ket_luan`
    (tách câu dính «kiểm chứng.BỔ SUNG», nhận ngày viết chữ, tự kiểm bảo toàn — hàm cũ từng làm MẤT câu, 06/12/2026). Bản cập nhật
    MỚI NHẤT trước; câu «Cần bác sĩ kiểm chứng.» bỏ (trang có lời nhắc riêng). Chỉ đổi bố cục, không rút gọn, không viết lại."""
    k = TBC.cau_truc_ket_luan(s)
    chinh = tuple(k["mo_dau"]) + tuple(" ".join(khoi) for khoi in k["y"]) + tuple(k["luu_y"])
    return chinh, tuple((b["ngay"], " ".join(b["cau"])) for b in k["lich_su"])


def _thoat_o(x: str) -> str:
    """Thoát MỘT mảnh chữ trong ô bảng (không cắt khoảng trắng — mảnh in đậm ghép liền mảnh thường)."""
    return thoat_sao(x.replace("\r", " ").replace("\n", " ").replace("[[", "[\\[").replace("]]", "]\\]").replace("|", "\\|"))


def _o_doan(chinh) -> str:
    """Ô bảng của một trường thẻ mục theo chuẩn: 1 đoạn ⇒ chữ; nhiều đoạn ⇒ mỗi câu một dòng «• …» (<br>)."""
    x = [TBC.md_nhan_manh(TBC.hoa_dau(c), _thoat_o) for c in TBO.noi_trich(chinh)]
    return x[0] if len(x) == 1 else "<br>".join("• " + y for y in x)


RE_WIKI = re.compile(r"\[\[([^\[\]|#\n\\]+)(#[^\[\]|\n\\]+)?(?:\\?\|([^\[\]\n]+))?\]\]")


def doi_lien_ket(text: str, nguon: str, duong: dict) -> str:
    """Đổi `[[tên]]`, `[[tên|chữ]]`, `[[tên#tiêu đề]]` thành liên kết Markdown chuẩn `[chữ](đường/dẫn/tương/đối.md)`.
    `nguon` = đường dẫn (trong vault) của chính trang; `duong` = {tên ghi chú: đường dẫn trong vault của tệp .md}. Tên không có trong
    `duong` (hoặc trùng tên giữa nhiều tệp) ⇒ GIỮ `[[…]]` (Obsidian vẫn phân giải theo tên) — không đoán đường dẫn. Bỏ qua khối mã."""
    goc = posixpath.dirname(nguon) or "."

    def thay(m):
        ten = m.group(1).strip()
        dich = duong.get(unicodedata.normalize("NFC", ten))
        if not dich:
            return m.group(0)
        rel = posixpath.relpath(dich, goc)
        sub = m.group(2) or ""
        chu = (m.group(3) or ten + (" › " + sub[1:] if sub else "")).strip()
        return lien_md(chu.replace("\\[", "[").replace("\\]", "]"), ma_hoa_duong(rel) + (neo(sub[1:]) if sub else ""))
    ra, trong_khoi = [], False
    for dong in text.split("\n"):
        if dong.lstrip().startswith("```"):
            trong_khoi = not trong_khoi
            ra.append(dong)
            continue
        ra.append(dong if trong_khoi else RE_WIKI.sub(thay, dong))
    return "\n".join(ra)


def ban_do_duong(cac_duong) -> dict:
    """{tên ghi chú (không đuôi .md): đường dẫn trong vault} từ danh sách đường dẫn tệp của vault; tên trùng ở nhiều thư mục ⇒ bỏ
    (liên kết giữ dạng `[[…]]`, không chọn bừa một tệp)."""
    dem: dict = {}
    for p in cac_duong:
        if p.endswith(".md"):
            ten = unicodedata.normalize("NFC", posixpath.basename(p)[:-3])
            dem.setdefault(ten, []).append(p)
    return {t: ds[0] for t, ds in dem.items() if len(ds) == 1}


def _cat(t: str, toi_da: int) -> str:
    if len(t) <= toi_da:
        return t
    return t[:toi_da].rsplit(" ", 1)[0].rstrip(" ,;:–—-") + "…"


def _tach_ngoai_ngoac(q: str) -> list:
    """Tách câu hỏi ở dấu phân đoạn (`_TACH`) NẰM NGOÀI ngoặc — dấu « – » trong «(hô hấp – tim mạch)» không phải ranh giới."""
    p, bd, sau = [], 0, 0
    i = 0
    while i < len(q):
        c = q[i]
        if c in "([{":
            sau += 1
        elif c in ")]}":
            sau = max(0, sau - 1)
        elif sau == 0:
            m = _TACH.match(q, i)
            if m and m.end() > i:
                p.append(q[bd:i])
                bd = i = m.end()
                continue
        i += 1
    p.append(q[bd:])
    return [x.strip(" .,;") for x in p if x.strip(" .,;")]


def _cat_can_ngoac(t: str, toi_da: int) -> str:
    """Cắt ở ranh giới từ; nếu chỗ cắt nằm TRONG ngoặc thì lùi về trước dấu mở ngoặc (tên tệp không bao giờ có ngoặc hở)."""
    t = _cat(t, toi_da)
    if t.count("(") > t.count(")"):
        t = t[:t.rfind("(")].rstrip(" ,;:–—-") + "…"
    return t


def tieu_de_ngan(cau_hoi: str, so_doan: int = 1, toi_da: int = TRAN_TIEU_DE) -> str:
    """Tiêu đề đọc được từ câu hỏi lâm sàng: `so_doan` đoạn đầu (tách ở « — », «: », « · », « - », «; » NGOÀI ngoặc), tối đa
    `toi_da` ký tự cắt ở ranh giới từ, không để ngoặc hở. Đoạn đầu quá ngắn (< 18 ký tự, vd «COPD») ⇒ lấy thêm một đoạn."""
    q = re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(cau_hoi or ""))).strip()
    p = _tach_ngoai_ngoac(q)
    if not p:
        return ""
    n = max(1, so_doan)
    if len(p[0]) < 18 and len(p) > 1:
        n = max(n, 2)
    return _cat_can_ngoac(" — ".join(p[:n]), toi_da)


def ten_tep_an_toan(s: str) -> str:
    """Tên tệp an toàn cho macOS + Windows + liên kết Obsidian (cùng luật `xuat_obsidian.lam_sach_ten_tep`)."""
    s = unicodedata.normalize("NFC", str(s or ""))
    s = s.replace("/", "-")            # «2/2026», «máu/gút»: xoá «/» làm dính chữ («22026», «máugút») — đo trên tên thật 05/12/2026
    s = re.sub(r'[\\:*?"<>|#^\[\]\x00-\x1f]', "", s)
    s = re.sub(r"\s+", " ", s).strip().rstrip(". ")
    if len(s) > 100:
        s = s[:100].rstrip(". ")
    if re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", s or ""):
        s = "_" + s
    return s or "Vấn đề không tên"


def _khoa(s: str) -> str:
    return unicodedata.normalize("NFC", s).casefold()


def _khoa_gan(s: str) -> str:
    """Khoá «gần trùng»: bỏ phần trong ngoặc + dấu câu — «Viêm khớp dạng thấp», «… (RA)», «… (VKDT)» là MỘT tên với người đọc."""
    t = re.sub(r"\([^()]*\)", " ", _khoa(s))
    return re.sub(r"[\W_]+", " ", t).strip()


def la_tien_luong(slug: str) -> bool:
    return str(slug or "").startswith(MA_TIEN_LUONG)


def _ten_goc(v, so_doan: int = 1, toi_da: int = TRAN_TIEU_DE) -> str:
    """Tên trang trước khi làm an toàn/khử trùng. Trang TIÊN LƯỢNG mà câu hỏi không nói «tiên lượng» ⇒ thêm chữ đó ở đầu: tên giống
    hệt trang điều trị thì người đọc mở nhầm (đo 22/12/2026: 1 trang). Bảng HÌNH ẢNH luôn mở đầu bằng «Chẩn đoán hình ảnh» (đo 26/12/2026: tám trên
    chín bảng mang tên như một lý do khám thường, bác sĩ không nhận ra)."""
    if v.nhan:
        return v.nhan
    t = tieu_de_ngan(v.cau_hoi, so_doan=so_doan, toi_da=toi_da) or v.slug
    if HA.la_bang(v.slug):
        return HA.TIEN_TO_TEN + t
    return "Tiên lượng — " + t if la_tien_luong(v.slug) and "tiên lượng" not in t.casefold() else t


def ten_day_du(v, ten: str) -> str:
    """Tiêu đề của trang khi TÊN TỆP đã bị rút gọn bằng «…»: câu hỏi của dashboard viết đủ (22/12/2026: 53 trang có tiêu đề cụt). Không dựng lại
    được đúng phần đã rút ⇒ giữ tên tệp."""
    if "…" not in ten:
        return ten
    dau = _khoa(ten.split("…")[0]).strip(" -—–")
    for n in (1, 2, 3):
        du = _ten_goc(v, so_doan=n, toi_da=400)
        if "…" not in du and _khoa(ten_tep_an_toan(du)).startswith(dau):
            return _o(du)
    return ten


def dat_ten(van_de: list, ten_da_dung=(), ten_da_co=()) -> dict:
    """{slug: tên trang} DUY NHẤT (so không phân biệt hoa thường, kể cả với `ten_da_dung` = tên mọi ghi chú khác của vault — liên kết
    Obsidian phân giải theo tên). Gần trùng (chỉ khác phần trong ngoặc/dấu câu) ⇒ lấy thêm đoạn câu hỏi cho MỌI tên trong cụm; vẫn
    trùng hẳn ⇒ «(2)», «(3)» theo thứ tự slug. Tất định.

    Hai tên mà OneDrive trên Mac nhầm là một (`ten_tep_onedrive`, 23/12/2026) ⇒ tách tên của trang CHƯA có trên đĩa; `ten_da_co` = tên các
    trang đang có trong vault, giữ nguyên."""
    dung = {_khoa(x) for x in ten_da_dung}
    ung = {v.slug: ten_tep_an_toan(_ten_goc(v)) for v in van_de}
    dem: dict = {}
    for t in ung.values():
        dem[_khoa_gan(t)] = dem.get(_khoa_gan(t), 0) + 1
    for v in van_de:
        if dem[_khoa_gan(ung[v.slug])] > 1 or _khoa(ung[v.slug]) in dung:
            ung[v.slug] = ten_tep_an_toan(_ten_goc(v, so_doan=2, toi_da=TRAN_TIEU_DE + 20))
    ra: dict = {}
    da: set = set(dung)
    for v in sorted(van_de, key=lambda x: x.slug):
        goc, n, t = ung[v.slug], 1, ung[v.slug]
        while _khoa(t) in da:
            n += 1
            t = ten_tep_an_toan("%s (%d)" % (goc, n))
        da.add(_khoa(t))
        ra[v.slug] = t
    return TTO.tach_ten(ra, ten_da_co, ten_da_dung)


# ───────────────────────────── chuyên khoa ─────────────────────────────
def diem_chuyen_khoa(mo_hinh_ck: dict | None) -> dict:
    """{slug: {chuyên khoa: điểm}} từ mô hình bản đồ chuyên khoa EndNote (`obsidian_chuyen_khoa.dung_mo_hinh`): mỗi nhóm nối với
    chủ đề cộng điểm cho chuyên khoa chứa nhóm — «gắn» (người khai ở phiếu tháng) = DIEM_GAN + số nguồn chung; «qua nguồn chung» =
    số PMID/DOI chung. Bỏ bộ «Chưa xếp chuyên khoa» và bộ không phải chuyên khoa lâm sàng."""
    ra: dict = {}
    if not mo_hinh_ck:
        return ra
    for c in mo_hinh_ck.get("chuyen_khoa") or []:
        if c.get("chua_xep") or c.get("ten") in CK_BO_QUA:
            continue
        for x in c.get("nhom") or []:
            for s, (cach, n) in (x.get("lien") or {}).items():
                d = ra.setdefault(s, {})
                d[c["ten"]] = d.get(c["ten"], 0) + (DIEM_GAN if cach == "gắn" else 0) + int(n or 0)
    return ra


def chon_chuyen_khoa(diem: dict | None, nhan_dang: str, slug: str = "") -> tuple:
    """(chuyên khoa chính, (chuyên khoa phụ…)). Không nối được nhóm EndNote nào ⇒ «Bản tin cập nhật & công cụ» khi tên/dòng mô
    tả có dấu hiệu bản tin tuần/công cụ, ngược lại «Chưa xếp chuyên khoa» (nói thẳng, không đoán theo tên bệnh).

    `slug` (22/12/2026): bản tin tuần và cảnh báo an toàn thuốc nhận ra theo MÃ dashboard do hệ đặt (`MA_BAN_TIN`,
    `MA_CANH_BAO_THUOC`) — chúng gom nhiều bệnh nên không thuộc một chuyên khoa nào; chuyên khoa EndNote đã nối vẫn giữ làm phụ."""
    loai = (CANH_BAO_THUOC if str(slug).startswith(MA_CANH_BAO_THUOC) else HINH_ANH if HA.la_bang(slug)
            else BAN_TIN if str(slug).startswith(MA_BAN_TIN) else "")
    if not diem:
        return loai or (BAN_TIN if RE_BAN_TIN.search(nhan_dang or "") else CHUA_XEP), ()
    xep = sorted(diem.items(), key=lambda kv: (-kv[1], _khoa(kv[0])))
    chinh, d0 = xep[0]
    phu = tuple(t for t, d in xep[1:] if d >= NGUONG_CK_PHU and d * 100 >= TY_LE_CK_PHU * d0)
    return (loai, (chinh,) + phu) if loai else (chinh, phu)


# ───────────────────────────── đo chuỗi ─────────────────────────────
# Loại bằng chứng đọc theo ĐẦU chuỗi `design` trước, rồi mới dò cả chuỗi với ranh giới từ. Dò tự do gán sai (đo 22/12/2026: 275 trên 5.301
# khuyến cáo): «nhãn mở» và «placebo ở thEMA…» thành nhãn thuốc, «practical» chứa «prac», «Meta — … các hướng dẫn» thành hướng dẫn.
_TK_NHAN, _TK_HD, _TK_TQ, _TK_RCT, _TK_QS = ("nhãn thuốc/cơ quan quản lý", "hướng dẫn/đồng thuận", "tổng quan/gộp", "thử nghiệm ngẫu nhiên",
                                             "quan sát")
_CO_QUAN = r"\bfda\b|\bema\b|\bmhra\b|\bprac\b|cơ quan quản lý|\bregulatory\b"
_LUAT_THIET_KE = tuple((loai, re.compile(mau)) for loai, mau in (
    (_TK_NHAN, r"^(?:drug label|label|nhãn thuốc|nhãn\b(?!\s*mở)|(?:fda|ema|mhra|prac|regulatory)\b"
               r"|(?:cảnh báo|kết luận|phê duyệt|thông báo)\b.*(?:" + _CO_QUAN + r"|dược cảnh giác))"),
    (_TK_HD, r"^(?:(?:clinical practice |practice )?(?:guideline|consensus|position|statement|best practice)"
             r"|hướng dẫn|khuyến cáo|đồng thuận|tuyên bố|tiêu chuẩn|phân loại)"),
    (_TK_TQ, r"^(?:(?:network )?(?:meta|systematic|umbrella|cochrane)|tổng quan (?:hệ thống|phạm vi|của các)|phân tích gộp|ipd)"),
    (_TK_RCT, r"^(?:rct|randomi[sz]ed|thử nghiệm ngẫu nhiên|post[- ]hoc)"),
    (_TK_QS, r"^(?:cohort|case|observational|registry|nghiên cứu (?:đoàn hệ|bệnh chứng|cắt ngang|quan sát)|đoàn hệ|bệnh chứng|cắt ngang)"),
    (_TK_HD, r"guideline|hướng dẫn|khuyến cáo|đồng thuận|consensus|position|statement|phân loại|tiêu chuẩn"),
    (_TK_TQ, r"\bmeta|gộp|tổng quan hệ thống|\bsystematic|cochrane|umbrella"),
    (_TK_RCT, r"\brct|thử nghiệm|\btrial|ngẫu nhiên"),
    (_TK_QS, r"cohort|đoàn hệ|quan sát|observational|\bcase\b|bệnh chứng|cắt ngang|registry|sổ bộ|đăng bạ"),
    (_TK_NHAN, r"\bnhãn(?! mở)|" + _CO_QUAN)))


def _loai_thiet_ke(s: str) -> str:
    t = _khoa(s or "").strip()
    return next((loai for loai, mau in _LUAT_THIET_KE if mau.search(t)), "khác")


def _la_huong_dan(m: Muc) -> bool:
    return _loai_thiet_ke(m.thiet_ke) in ("hướng dẫn/đồng thuận", "nhãn thuốc/cơ quan quản lý")


def _ds_so(ms) -> str:
    """Danh sách mã khuyến cáo (ITEM-NN — mã mà thẻ và kết luận dùng), tối đa 12 mã."""
    so = [ma_hien(m) for m in ms]
    return (", ".join(so[:12]) + (" … (+%d)" % (len(so) - 12) if len(so) > 12 else "")) if so else ""


DUT, CHO = "dut", "cho"        # hai mức của một chỗ hở: «đứt» (thiếu dữ liệu/chứng cứ) · «chờ bác sĩ» (việc thuộc thẩm quyền người)


def cho_dut(v: VanDe) -> dict:
    """{mã khâu: [(mức, câu đầy đủ, câu ngắn cho ô bảng, khi dùng trang này nên làm gì)]} — luật đo được, KHÔNG phán chất lượng nghiên cứu. Mức DUT = chuỗi đứt vì
    THIẾU dữ liệu/chứng cứ; mức CHO = chuỗi chờ một việc thuộc THẨM QUYỀN bác sĩ (máy không làm thay):
      ① DUT nguồn đã rút/có quan ngại; nghiên cứu (không phải hướng dẫn/nhãn) không có PMID/DOI ⇒ không kiểm được nguồn và rút bài;
      ② DUT «Áp dụng ngay» trên chứng cứ Thấp/Rất thấp; «Áp dụng ngay» không phân hạng mà không khai căn cứ chuẩn mực;
      ③ DUT «Áp dụng ngay» chưa ghi việc làm cụ thể (action); chủ đề chưa có khung lợi – hại (EtD);
      ④ DUT chưa có danh sách «nên làm» / «cờ đỏ»;
         CHO bản này chưa có thẻ nào trong sổ cái (Cổng B — bác sĩ duyệt nạp);
      ⑤ DUT «Áp dụng ngay» không có con số lợi ích cho người bệnh mà cũng không dựa căn cứ chuẩn mực; «Áp dụng ngay» chưa ghi theo dõi.
    ⑥ (câu hỏi còn mở) không phải «đứt» — là đầu vào của nghiên cứu; trình bày riêng.
    Đo trên kho thật 05/12/2026: gộp nhãn «[CẦN…]» vào «đứt» làm ④ cam ở 105/117 vấn đề — tín hiệu mất nghĩa, và sai bản chất (đó
    là việc chờ xác nhận, không phải dữ liệu thiếu). Câu ngắn dùng cho bảng trang đầu: bác sĩ 05/12/2026 chê ô chỉ có ký hiệu «②»,
    «④» là không hiểu «đứt ở gì, chờ gì» ⇒ mỗi ô ghi bằng lời: khâu + thiếu gì + bao nhiêu.
    Vòng 4 (bác sĩ 05/12/2026: «Bỏ dòng xác nhận tại đơn vị với tất cả vấn đề tương tự»): BỎ luật CHO «mục áp dụng mang nhãn
    [CẦN…] ở bối cảnh VN» — vault không còn nêu việc «xác nhận điều kiện tại đơn vị»."""
    ap = [m for m in v.muc if m.dec == "apply"]
    d: dict = {k[0]: [] for k in KHAU[:5]}
    rut = [m for m in v.muc if m.rut in ("da-rut", "quan-ngai")]
    if rut:
        d["1"].append((DUT, "%d nguồn ĐÃ RÚT hoặc có quan ngại: %s" % (len(rut), _ds_so(rut)),
                       "%d nguồn đã rút hoặc có quan ngại" % len(rut), "Không dựa vào các khuyến cáo này; dùng nguồn khác cho cùng câu hỏi."))
    kd = [m for m in v.muc if not m.co_dinh_danh and not _la_huong_dan(m)]
    if kd:
        d["1"].append((DUT, "%d nghiên cứu không có PMID hoặc DOI: %s" % (len(kd), _ds_so(kd)),
                       "%d nghiên cứu thiếu PMID/DOI" % len(kd), "Chưa kiểm được nguồn và việc rút bài; tìm bài gốc trước khi dựa vào."))
    yeu = [m for m in ap if m.grade in ("low", "vlow")]
    if yeu:
        d["2"].append((DUT, "%d khuyến cáo «Áp dụng ngay» dựa trên chứng cứ thấp hoặc rất thấp: %s" % (len(yeu), _ds_so(yeu)),
                       "%d khuyến cáo áp dụng dựa chứng cứ thấp" % len(yeu), "Vẫn làm, nhưng theo dõi đáp ứng và sẵn sàng đổi."))
    na = [m for m in ap if m.grade in ("na", "") and not m.chuan_muc]
    if na:
        d["2"].append((DUT, "%d khuyến cáo «Áp dụng ngay» không ghi độ chắc chắn và không ghi dựa vào đâu: %s" % (len(na), _ds_so(na)),
                       "%d khuyến cáo áp dụng không phân hạng, thiếu căn cứ" % len(na), "Đọc nguồn để biết khuyến cáo mạnh đến đâu trước khi làm thường quy."))
    kh = [m for m in ap if not m.hanh_dong]
    if kh:
        d["3"].append((DUT, "%d khuyến cáo «Áp dụng ngay» chưa ghi việc làm cụ thể: %s" % (len(kh), _ds_so(kh)),
                       "%d khuyến cáo áp dụng chưa ghi việc làm" % len(kh), "Đọc nguồn để biết cách làm và liều dùng."))
    if not v.etd:
        d["3"].append((DUT, "Chưa có phần cân nhắc lợi và hại chung cho vấn đề", "chưa có khung lợi – hại (EtD)",
                       "Cân nhắc lợi và hại ở từng khuyến cáo cùng người bệnh."))
    if not v.nen_lam:
        d["4"].append((DUT, "Chưa có danh sách việc nên làm ngay", "chưa có danh sách việc nên làm", "Đọc thẳng các khuyến cáo ghi «Áp dụng ngay» ở mục 5."))
    if not v.co_do:
        d["4"].append((DUT, "Chưa có danh sách cờ đỏ và ngưỡng chuyển tuyến", "chưa có danh sách cờ đỏ",
                       "Sàng dấu hiệu nguy hiểm theo triệu chứng của người bệnh trước khi dùng trang này."))
    if v.the_so_cai == 0:
        d["4"].append((CHO, "Công cụ tra điểm khám chưa có bản này (chờ bác sĩ duyệt nạp sổ cái, Cổng B)",
                       "chưa nạp sổ cái (Cổng B)", "Tra ở trang này, không dựa vào câu trả lời của công cụ tra điểm khám."))
    ks = [m for m in ap if not m.loi_ich and not m.chuan_muc]
    if ks:
        d["5"].append((DUT, "%d khuyến cáo «Áp dụng ngay» không có con số lợi ích cho người bệnh: %s" % (len(ks), _ds_so(ks)),
                       "%d khuyến cáo áp dụng thiếu con số lợi ích" % len(ks), "Nói với người bệnh rằng chưa có con số cụ thể về mức lợi ích."))
    td = [m for m in ap if not m.theo_doi]
    if td:
        d["5"].append((DUT, "%d khuyến cáo «Áp dụng ngay» chưa ghi cách theo dõi: %s" % (len(td), _ds_so(td)),
                       "%d khuyến cáo áp dụng chưa ghi theo dõi" % len(td), "Tự hẹn mốc tái khám và chỉ số cần theo dõi khi bắt đầu."))
    return {k: x for k, x in d.items() if x}


def khau_theo_muc(dut: dict, muc_do: str) -> list:
    """Mã các khâu có ít nhất một chỗ hở ở mức `muc_do`."""
    return sorted(k for k, ds in dut.items() if any(x[0] == muc_do for x in ds))


def _chu_quyet_dinh(v: VanDe) -> str:
    """«3 áp dụng ngay · 5 cân nhắc chọn lọc · 1 chưa đủ để áp dụng» — chỉ nêu loại có mặt."""
    q = dem(v)["quyet"]
    khac = len(v.muc) - sum(q.values())
    return " · ".join("%d %s" % (n, t) for n, t in ((q["apply"], "áp dụng ngay"), (q["consider"], "cân nhắc chọn lọc"),
                                                    (q["notyet"], "chưa đủ để áp dụng"), (khac, "chưa ghi quyết định")) if n) or "chưa có"


def o_dua_vao(v: VanDe) -> str:
    """Ô «Dựa vào chứng cứ thế nào» của trang đầu: những việc nên làm ngay chắc đến đâu, bằng lời (bác sĩ 22/12/2026: bảng «còn thiếu ·
    còn bất định · số câu hỏi» đọc «rất mù mờ»). Chỉ đọc lại mức chắc chắn đã ghi, không chấm lại."""
    ap = [m for m in v.muc if m.dec == "apply"]
    if not ap:
        dong = ["Chưa có khuyến cáo nào đủ chắc để làm thường quy."]
    else:
        manh = sum(1 for m in ap if m.grade in ("high", "mod"))
        yeu = sum(1 for m in ap if m.grade in ("low", "vlow"))
        ve = [("%d khuyến cáo có chứng cứ cao hoặc trung bình" % manh) if manh else "",
              ("%d theo hướng dẫn hoặc nhãn thuốc không xếp mức chứng cứ" % (len(ap) - manh - yeu)) if len(ap) > manh + yeu else "",
              ("%d dựa chứng cứ thấp, cần theo dõi đáp ứng" % yeu) if yeu else ""]
        cau = "; ".join(x for x in ve if x)
        dong = [("Mọi việc nên làm đều có chứng cứ cao hoặc trung bình (%d khuyến cáo)." % manh) if manh == len(ap) else
                cau[:1].upper() + cau[1:] + "."]
    rut = sum(1 for m in v.muc if m.rut in ("da-rut", "quan-ngai"))
    if rut:
        dong.insert(0, "**Có %d nguồn đã rút hoặc có quan ngại.**" % rut)
    if v.co_kt and v.kts:
        dong.append("Còn %d chỗ chưa chắc (mục 7 của trang)." % len(v.kts))
    return "<br>".join(dong)


def dem(v: VanDe) -> dict:
    """Số khuyến cáo theo quyết định, và số nguồn chưa có dấu kiểm rút bài còn hạn."""
    return {"quyet": {k: sum(1 for m in v.muc if m.dec == k) for k in ("apply", "consider", "notyet")},
            "chua_kiem_rut": sum(1 for m in v.muc if m.rut == "chua-kiem-rut-bai")}


# ───────────────────────────── liên kết tới thẻ khuyến cáo ─────────────────────────────
RE_LIEN_MUC = re.compile(r"\[\[#\^item-[^\]|\\]+\\?\|(ITEM-[0-9A-Za-z]+)\]\]")


def _lien_the(dong: str, v: VanDe) -> str:
    """Khối dựng sẵn trỏ tới neo `^item-xx` của ghi chú chủ đề ⇒ ở trang vấn đề trỏ tới thẻ khuyến cáo trên CHÍNH trang này."""
    the = {m.ma: m for m in v.muc if m.ma}
    return RE_LIEN_MUC.sub(lambda k: lien_md(ma_hien(the[k[1]]), neo(tieu_de_the(the[k[1]]))) if k[1] in the else k[1], dong)


_RE_DAU_KHUNG_MD = re.compile(r"^> \[!(\w+)\][+-]?\s*(.*)$")


def _khong_khung(dong: list, v: VanDe, bo: tuple = ()) -> list:
    """Khối dựng cho ghi chú chủ đề (khung `> [!…]`) ⇒ tiêu đề nhỏ + danh sách thường: trang vấn đề không dùng khung vì trình xem Markdown
    chuẩn hiện thô `[!tip]` và gộp dòng (ảnh bác sĩ gửi 05/12/2026). Câu hỏi thành tiêu đề «####», khung khác thành dòng in đậm. `bo`: loại
    khung bỏ hẳn vì trang đã nói điều đó ở mục khác."""
    ra, trong, boi = [], False, False
    for x in dong:
        k = _RE_DAU_KHUNG_MD.match(x)
        if k:
            trong, boi = True, k[1] in bo
            if not boi:
                ra += ["#### " + k[2] if k[1] in ("question", "info", "danger", "warning") else "**%s**" % k[2], ""]
        elif trong and x.startswith(">"):
            if not boi:
                ra.append(x[1:].removeprefix(" "))
        else:
            if not (boi and trong and not x):
                ra.append(x)
            trong = boi = False
    return [_lien_the(x, v) for x in ra]


# ───────────────────────────── trang hồ sơ ─────────────────────────────
RE_SET_ID = re.compile(r"(?i)^https://api\.fda\.gov/drug/label\.json\?.*set_id[:=](?:%22|\")?([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})")


def lien_url(url: str) -> str:
    """Liên kết bấm được tới trang gốc của nguồn KHÔNG có PMID/DOI. Địa chỉ openFDA trả dữ liệu thô cho máy ⇒ đặt trước nó trang nhãn
    thuốc của DailyMed (cùng mã `set_id`, thử 22/12/2026: mở đúng nhãn). Chỉ nhận http/https; dấu «%» đã mã hoá không mã hoá lần hai."""
    u = _o(url).replace("\\*", "*")
    if not re.match(r"(?i)https?://[^\s/]+", u):
        return ""
    dich = re.sub(r"%(?![0-9A-Fa-f]{2})", "%25", u)
    dich = "".join(c if c in "%#" else _MA_HOA.get(c, c) for c in dich)
    mien = re.sub(r"^https?://(?:www\.)?([^/:?#]+).*$", r"\1", u, flags=re.I)
    k = RE_SET_ID.match(u)
    if k:
        return "%s · %s" % (lien_md("Nhãn thuốc trên DailyMed", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=" + k.group(1).lower()),
                            lien_md("dữ liệu openFDA", dich))
    return lien_md("Tài liệu gốc (%s)" % mien, dich)


def _tai_lieu(m: Muc) -> str:
    """Ô «Tài liệu gốc»: PubMed/DOI bấm ra nguồn gốc + hồ sơ nguồn trong kho (liên kết vault, đổi sang đường dẫn ở lượt sinh). Nguồn
    không có PMID/DOI ⇒ trang của cơ quan ban hành (đo 22/12/2026: 248 khuyến cáo, 211 đang «Áp dụng ngay», trước đây không có đường
    tới tài liệu gốc dù thẻ dặn đối chiếu tài liệu gốc)."""
    x = []
    if m.pmid:
        x.append(lien_md("PubMed %s" % m.pmid, url_pubmed(m.pmid)))
    if m.doi:
        x.append(lien_md("DOI %s" % m.doi, url_doi(m.doi)))
    if m.ho_so:
        x.append("[[%s\\|Hồ sơ nguồn trong kho]]" % m.ho_so)
    if not x and m.url:
        x.append(lien_url(m.url))
    return " · ".join(x)


def loai_bang_chung(s: str) -> str:
    """«design» của dashboard ⇒ loại bằng chứng bằng thuật ngữ tiếng Việt chuẩn: dịch ĐÚNG đầu chuỗi tiếng Anh đã biết
    (`LOAI_BANG_CHUNG`), phần mô tả sau giữ nguyên văn; đầu chuỗi lạ hoặc đã viết tiếng Việt ⇒ giữ nguyên văn (không đoán)."""
    t = _o_bang(s)
    m = RE_DAU_THIET_KE.match(t)
    vi = LOAI_BANG_CHUNG.get(m.group(1).strip().lower()) if m else None
    if not vi:
        return t
    con = re.sub(r"^[—–,]\s*", "", t[m.end():].strip())
    if not con:
        return vi
    return vi + (" " if con.startswith("(") else " — ") + con


RE_GHI_CHU_KIEM = re.compile(r"(?i)^\s*(?:đã kiểm|kiểm)\s+rút bài\b")


def tach_tai_lieu(m: Muc) -> tuple:
    """(tài liệu, ghi chú kiểm rút bài) — `references` của dashboard lẫn dòng nhật ký «Đã kiểm rút bài …» (đo 22/12/2026); dòng đó là
    lịch sử thẩm định, không phải tài liệu tham khảo ⇒ chuyển sang hàng «Đối chiếu và lịch sử thẩm định», chữ nguyên văn."""
    tl = [x for x in m.tai_lieu if _o(x)]
    return tuple(x for x in tl if not RE_GHI_CHU_KIEM.match(x)), tuple(x for x in tl if RE_GHI_CHU_KIEM.match(x))


def _cung_bai(m: Muc, ref: str) -> bool:
    """Chuỗi `references` này là CHÍNH bài của mục (nhắc đúng PMID hoặc DOI của mục, không nhắc PMID khác)."""
    pm = set(re.findall(r"(?i)pmid:?\s*(\d{6,9})", ref))
    if m.pmid and pm:
        return pm == {m.pmid}
    return bool(m.doi and m.doi.lower() in ref.lower())


def _tham_khao(m: Muc) -> str:
    """Ô «Tài liệu tham khảo». Có bản ghi PubMed (`m.trich_dan`) ⇒ dòng đầu là trích dẫn kiểu NLM/ICMJE dựng từ PubMed, chuỗi của
    dashboard cho CHÍNH bài đó không in lặp (chỗ khác PubMed đã có hàng riêng; chữ PubMed không có in ở «Dashboard ghi thêm»). Tài liệu khác:
    dùng trích dẫn chuẩn khi kho có bản ghi khớp, không thì giữ nguyên văn; mỗi tài liệu một dòng, không in hai lần cùng một dòng.
    Không có bản ghi ⇒ chuỗi của dashboard; dashboard không ghi ⇒ nguồn · tổ chức · năm (như dashboard ghi)."""
    tl, _ = tach_tai_lieu(m)
    chuan = dict(m.trich_dan_khac)
    ds = ([_o_bang(m.trich_dan) + (("<br>*Dashboard ghi thêm:* " + _o_bang(m.ghi_them)) if _o(m.ghi_them) else "")] if _o(m.trich_dan) else [])
    ds = list(dict.fromkeys(ds + [_o_bang(chuan.get(x) or x) for x in tl if not (_o(m.trich_dan) and _cung_bai(m, x))]))
    if ds:
        return "<br>".join(ds) if len(ds) == 1 else "<br>".join("%d. %s" % (i, x) for i, x in enumerate(ds, 1))
    return " · ".join(x for x in (_o_bang(m.nguon),
                                  _o_bang(m.to_chuc) if m.to_chuc and m.to_chuc not in m.nguon else "",
                                  _o_bang(m.nam) if m.nam and m.nam not in m.nguon else "") if x)


TINH_TRANG_RUT = {
    "da-rut": "**Đã bị rút** — không dùng khuyến cáo dựa trên nguồn này.",
    "quan-ngai": "**Có quan ngại** (expression of concern) — đọc lại nguồn trước khi dùng.",
    "rut-va-thay": "**Rút và đăng lại bản sửa** — trích dẫn vẫn dùng được; số liệu phải lấy từ bản đã sửa.",
    "rut-da-xem-xet": "**Cờ rút bài đã được bác sĩ xem xét** — thông báo rút thuộc một bản đính chính, không phải bài chính; "
                      "khuyến cáo vẫn dùng được.",
    "da-kiem-con-han": "Đã kiểm trong sổ xác minh (còn hạn): không có tín hiệu rút bài hay quan ngại.",
}


def tinh_trang_rut(m: Muc) -> str:
    """Ô «Tình trạng rút bài của nguồn» = kết quả kiểm của sổ xác minh + thông báo của PubMed về chính bài này (bản đăng lại, thông báo
    rút bài khác) — hai tầng độc lập, đặt cạnh nhau."""
    return "<br>".join([_tinh_trang_so(m)] + list(m.thong_bao))


def _tinh_trang_so(m: Muc) -> str:
    """Ô «Tình trạng rút bài của nguồn» cho MỌI khuyến cáo (17/12/2026: người đọc ở phòng khám phải thấy nguồn đã được kiểm hay
    chưa ngay tại khuyến cáo, không phải mở trang chỉ mục). Bất đối xứng giữ nguyên: «chưa kiểm» KHÔNG BAO GIỜ viết thành «không bị
    rút»; nguồn không có PMID/DOI nói rõ là không kiểm được theo định danh và chỉ cách đối chiếu bản hiện hành."""
    if m.rut in TINH_TRANG_RUT:
        t = TINH_TRANG_RUT[m.rut]
        if m.rut != "da-kiem-con-han" and _o(m.ghi_rut):
            t += " " + _o_bang(m.ghi_rut)
        return t
    if not m.co_dinh_danh:
        return ("Chưa kiểm được — nguồn không có PMID/DOI (văn bản cơ quan quản lý, nhãn thuốc hoặc hướng dẫn đăng trên trang của tổ "
                "chức) nên không tra được cơ sở dữ liệu rút bài; đối chiếu phiên bản hiện hành tại tài liệu gốc trước khi áp dụng.")
    return "**Chưa kiểm** rút bài — không có nghĩa là nguồn còn nguyên vẹn; kiểm bằng `python3 tools/so_xac_minh_nguon.py` trước khi dựa vào."


def _dinh_danh_van_de(v: VanDe) -> set:
    return {("pmid:" + m.pmid) if m.pmid else ("doi:" + m.doi.lower()) for m in v.muc if m.pmid or m.doi}


def lien_quan(van_de: list, toi_thieu: int = 2, toi_da: int = 6) -> dict:
    """{slug: ((slug khác, số nguồn chung), …)} — vấn đề khác DÙNG CHUNG ≥ `toi_thieu` nguồn có PMID/DOI (17/12/2026: 122 trang vấn đề
    có nhiều trang chồng nhau, vd bệnh thận mạn có 5 trang; trang này không trỏ trang kia nên người đọc có thể bỏ sót khuyến cáo mới
    hơn ở trang bên cạnh). Tiêu chí khách quan (nguồn chung), không đoán theo chữ; xếp theo số nguồn chung giảm dần rồi slug. Tất định.
    Không vấn đề nào đạt ngưỡng ⇒ nhận cả vấn đề chung 1 nguồn (22/12/2026: 22 trang không có đường sang trang nào, 13 trang thật ra có
    chung một nguồn); số nguồn chung luôn in cạnh liên kết."""
    dd = {v.slug: _dinh_danh_van_de(v) for v in van_de}
    ra = {}
    for v in van_de:
        cap = [(len(dd[v.slug] & dd[w.slug]), w.slug) for w in van_de if w.slug != v.slug]
        du = [x for x in cap if x[0] >= toi_thieu] or [x for x in cap if x[0] >= 1]
        ra[v.slug] = tuple((s, n) for n, s in sorted(du, key=lambda x: (-x[0], x[1]))[:toi_da])
    return ra


NGUONG_TRUNG_TEN = 0.6         # tỉ lệ từ chung của hai tên khuyến cáo, từ mức này trở lên coi là cùng một điều được khuyến cáo


def _tu_cua(s: str) -> frozenset:
    return frozenset(re.findall(r"\w+", unicodedata.normalize("NFC", _o(s)).casefold()))


def cung_nguon(van_de: list, ten: dict) -> dict:
    """{(slug, số mục): (`CungNguon`, …)} — khuyến cáo ở vấn đề KHÁC dựa trên cùng nguồn (22/12/2026: 2.405 khuyến cáo có nguồn dùng ở
    trang khác mà không trang nào nói ra, kể cả khi quyết định khác nhau). Một nghiên cứu ⇒ mọi khuyến cáo dựa trên nó là cùng một chứng
    cứ. Một hướng dẫn chứa hàng chục khuyến cáo ⇒ chỉ coi là cùng một điều khi hai tên gần trùng nhau, để «khác quyết định» không báo nhầm.
    Cảnh báo của cơ quan quản lý dựa trên MỘT bài có PMID/DOI là một chứng cứ, không phải hướng dẫn nhiều khuyến cáo (đo 22/12/2026: gộp hai loại
    làm sót desogestrel–u màng não và thuốc ức chế JAK).
    Xếp: khác quyết định trước, rồi tên gần nhất, rồi tên trang. Không đổi quyết định nào."""
    nhom: dict = {}
    for v in van_de:
        if v.slug in ten:
            for m in v.muc:
                k = m.ho_so or (("pmid:" + m.pmid) if m.pmid else (("doi:" + m.doi.lower()) if m.doi else ""))
                if k:
                    nhom.setdefault(k, []).append((v.slug, m, _tu_cua(m.tieu_de), _loai_thiet_ke(m.thiet_ke) == "hướng dẫn/đồng thuận"))
    ra: dict = {}
    for ds in nhom.values():
        for s1, m, tu, hd in ds:
            cap = []
            for s2, w, tu2, hd2 in ds:
                if s2 != s1:
                    giong = len(tu & tu2) / len(tu | tu2) if tu and tu2 else 0.0
                    sat = not (hd or hd2) or giong >= NGUONG_TRUNG_TEN
                    cap.append((-int(sat and w.dec != m.dec), -int(sat), -giong, ten[s2], w.idx,
                                CungNguon(ten[s2], tieu_de_the(w), ma_hien(w), w.dec, sat, sat and w.dec != m.dec)))
            if cap:
                ra[(s1, m.idx)] = tuple(x[-1] for x in sorted(cap, key=lambda x: x[:-1]))
    return ra


def gan_lien_quan(van_de: list, ten: dict, **kw) -> list:
    """Bản sao các `VanDe` có `lien_quan` = ((tên trang, số nguồn chung, cập nhật), …) — tên trang theo `ten` (slug ⇒ tên), mỗi khuyến cáo có
    `cung_nguon`, và trang tiên lượng không có khung EtD có `trang_dieu_tri` (trang cùng nguồn có khung đó, tối đa 3)."""
    import dataclasses as _dc
    lq = lien_quan(van_de, **kw)
    cn = cung_nguon(van_de, ten)
    cap = {v.slug: _o(v.cap_nhat) for v in van_de}
    co_etd = {v.slug for v in van_de if v.etd and v.slug in ten}
    xa = lien_quan(van_de, toi_da=len(van_de)) if len(co_etd) < len(van_de) else {}
    ra = []
    for v in van_de:
        muc = tuple(_dc.replace(m, cung_nguon=cn[(v.slug, m.idx)]) if (v.slug, m.idx) in cn else m for m in v.muc)
        ra.append(_dc.replace(v, muc=muc, lien_quan=tuple((ten[s], n, cap.get(s, "")) for s, n in lq.get(v.slug, ()) if s in ten),
                              trang_dieu_tri=() if v.etd else tuple(ten[s] for s, _n in xa.get(v.slug, ()) if s in co_etd)[:3]))
    return ra


def _moi_hon(a: str, b: str) -> bool:
    """Ngày ISO `a` mới hơn `b` (chuỗi «YYYY-MM-DD»; khác khuôn ⇒ False — không đoán)."""
    k = re.compile(r"\d{4}-\d{2}-\d{2}")
    return bool(k.fullmatch(_o(a)) and k.fullmatch(_o(b)) and _o(a) > _o(b))


def lech_muc_doc(muc_doc: str, can_cu: str) -> bool:
    """Dashboard khai `full` mà chính `gradeSource` còn ghi chỉ thẩm định trên tóm tắt. Soi chữ GỐC của trường, không soi phần còn lại sau
    khi tách lịch sử thẩm định: câu ấy thường bị tách sang hàng khác. Có câu «đọc toàn văn»/«đối chiếu toàn văn» ⇒ câu cũ là lịch sử, không
    phải lệch — trừ khi căn cứ nói thẳng mức được THẨM ĐỊNH trên tóm tắt («Đọc toàn văn PMC (kho); thẩm định từ tóm tắt»)."""
    t = can_cu or ""
    return muc_doc == "full" and bool(RE_CHI_TOM_TAT.search(t)) and bool(RE_THAM_DINH_TOM_TAT.search(t) or not RE_DA_DOC_TOAN_VAN.search(t))


CO_HANG = ("high", "mod", "low", "vlow")


def dau_hang(m: Muc) -> str:
    """Dấu đặt cạnh mức chứng cứ ở bảng tổng: «†» khi mức do người soạn gán hoặc chưa ghi ai chấm, «‡» khi mới thẩm định trên tóm tắt.
    «‡» nói về việc ĐỌC NGUỒN nên có cả ở khuyến cáo không phân hạng (đa số hướng dẫn và RCT); «†» chỉ có nghĩa khi có mức."""
    ai = str(m.grade_by or "").split("|")[0]
    return ((DAU_NGUOI_SOAN if m.grade in CO_HANG and (not co_chu(ai) or RE_NGUOI_SOAN.search(ai)) else "")
            + (DAU_TOM_TAT if m.muc_doc == "partial" else ""))


def canh_bao_dau(v: VanDe, gon: bool = False) -> list[str]:
    """Các dòng cần thấy TRƯỚC khi đọc «Hôm nay ở phòng khám»: nguồn đã rút, có quan ngại, đã có bản mới hơn, cùng nguồn mà trang khác quyết
    định khác. Không có ⇒ []. `gon` (thẻ khám): bỏ dòng cuối — so hai trang là việc đọc ở trang đầy đủ, không phải việc lúc khám."""
    def ma(ms) -> str:
        return ", ".join(lien_md(ma_hien(m), neo(tieu_de_the(m))) for m in ms[:12]) + (" … (+%d)" % (len(ms) - 12) if len(ms) > 12 else "")
    ra = []
    for loai, chu in (("da-rut", "Nguồn đã bị rút, không dùng khuyến cáo dựa trên nó"), ("quan-ngai", "Nguồn có quan ngại, đọc lại trước khi dùng")):
        ms = [m for m in v.muc if m.rut == loai]
        if ms:
            ra.append("- **%s:** %s." % (chu, ma(ms)))
    ms = [m for dec in THU_TU_DEC for m in v.muc if m.ban_moi and m.dec == dec]
    if ms:
        ap = sum(1 for m in ms if m.dec == "apply")
        ra.append("- **Nguồn đã có bản mới hơn, khuyến cáo còn viết theo bản cũ:** %s%s. Chi tiết: [[%s]]." % (
            ma(ms), (" (%d đang áp dụng ngay)" % ap) if ap else "", TEN_DOC_LAI))
    ms = [] if gon else [m for dec in THU_TU_DEC for m in v.muc if m.dec == dec and any(x.khac for x in m.cung_nguon)]
    if ms:
        ra.append("- **Cùng một nguồn nhưng trang vấn đề khác quyết định khác:** %s. Xem dòng «%s» của khuyến cáo; hai bên chỉ được đặt cạnh, chưa "
                  "phán bên nào đúng." % (ma(ms), NHAN_CUNG_NGUON))
    return ["**Cần đọc trước:**", ""] + ra + [""] if ra else []


def _ghi_chu_thay_o(the: dict, khoa: str) -> str:
    """Chữ của một trường chỉ gồm ghi chú, dựng cho Ô CỦA CHÍNH NÓ: «*Đặt cạnh, chưa phán chiều:* …». Đánh dấu `da_dat` để hàng «Đối chiếu và
    lịch sử thẩm định» không in lặp. Chỉ có phần chờ bác sĩ ⇒ chỉ sang hàng đó. Không có ghi chú ⇒ ""."""
    ten, ra = TBC.ten_truong(khoa), []
    for g in the["doi_chieu"]:
        if g["truong"] == ten:
            g["da_dat"] = True
            chu = " ".join(TBC.md_nhan_manh(TBC.hoa_dau(c), _thoat_o) for c in g["noi_dung"])
            ra.append(chu if khoa == "gradeBy" else "*%s:* %s" % ("Đặt cạnh, chưa phán chiều" if g["loai"] == "dat_canh" else g["nhan"], chu))
    if not ra and any(g["truong"] == ten for g in the["cho_bac_si"]):
        return "Xem dòng «⚑ %s»." % TBC.TIEU_DE_CHO_BAC_SI
    return "<br>".join(ra)


GHI_CHU_VE_NGUON = frozenset({"muc_doc", "kiem_phien_ban", "tham_dinh", "vuot_qua"})     # nói về cả nguồn, không về riêng trường nào


def dong_lich_su(g: dict) -> str:
    """MỘT ghi chú của hàng «Đối chiếu và lịch sử thẩm định», đọc được thành câu: «*Mức đọc nguồn:* Đọc toàn văn ngày 22/12/2026».
    Bản trước in «Mức đọc nguồn · 22/12/2026 · Cơ sở phân hạng — Đọc toàn văn ngày 22/12/2026»: ngày lặp hai lần và tên trường của dashboard
    chen giữa câu. Nhãn hoặc ngày đã có sẵn trong câu ⇒ không in lại; tên trường chỉ ghi khi ghi chú nói về riêng trường ấy."""
    chu = " ".join(TBC.md_nhan_manh(TBC.hoa_dau(c), _thoat_o) for c in g["noi_dung"]).strip()
    dau = "" if g["nhan"].lower() in TBO.chu_hien(chu)[:len(g["nhan"]) + 4].lower() else "*%s:* " % g["nhan"]
    ghi = [x for x in ("ghi ở «%s»" % g["truong"] if g["loai"] not in GHI_CHU_VE_NGUON else "",
                       g["ngay"] if g["ngay"] and g["ngay"] not in chu else "") if x]
    return dau + chu + (" (%s)" % ", ".join(ghi) if ghi else "")


TRAN_CUNG_NGUON = 4


def _o_cung_nguon(m: Muc) -> str:
    """Ô «Cùng nguồn ở vấn đề khác»: liên kết tới đúng khuyến cáo ở trang khác kèm quyết định ở đó. Khác quyết định ⇒ nói ra, đặt cạnh, không
    phán bên nào đúng. Hướng dẫn dùng ở nhiều trang cho điều khác nhau ⇒ chỉ nêu trang, không liệt kê hàng chục khuyến cáo."""
    sat = [x for x in m.cung_nguon if x.sat]
    ra = ["• [[%s#%s\\|%s › %s]] — %s%s" % (x.trang, x.the, x.trang, x.ma, DEC.get(x.dec, _o_bang(x.dec)), " (**khác quyết định ở đây**)" if x.khac else "")
          for x in sat[:TRAN_CUNG_NGUON]]
    con = list(dict.fromkeys(x.trang for x in m.cung_nguon if not x.sat and x.trang not in {y.trang for y in sat}))
    du = len(sat) - TRAN_CUNG_NGUON
    if con and not sat:
        ra.append("Khuyến cáo khác của cùng tài liệu này được dùng ở: %s%s." % (
            " · ".join("[[%s]]" % x for x in con[:TRAN_CUNG_NGUON]), " và %d vấn đề khác" % (len(con) - TRAN_CUNG_NGUON) if len(con) > TRAN_CUNG_NGUON else ""))
    if (du > 0 or (con and (sat or len(con) > TRAN_CUNG_NGUON))) and m.ho_so:
        ra.append("%sxem đủ ở [[%s\\|hồ sơ nguồn]]." % ("Còn %d khuyến cáo nữa: " % du if du > 0 else "Các vấn đề khác dùng tài liệu này: ", m.ho_so))
    if any(x.khac for x in sat):
        ra.append("Quyết định khác nhau có thể do đối tượng hoặc câu hỏi khác nhau; hai bên chỉ được đặt cạnh, chưa phán bên nào đúng.")
    return "<br>".join(ra)


def _the(m: Muc, lien=None) -> list[str]:
    """Khuyến cáo MỘT mục: tiêu đề «Khuyến cáo <mã>» rồi bốn lớp đọc từ trên xuống, chữ dashboard NGUYÊN VĂN.

    Khuôn 23/12/2026 (bác sĩ gửi ảnh: «Trình bày trong Obsidian không phù hợp chút nào … phù hợp nhất,khoa học nhất»; bản trước là bảng hai
    cột khoảng 20 hàng, con số lợi ích nằm lẫn giữa ai phân hạng và mức đọc nguồn). Lớp theo cách trình bày một khuyến cáo của GRADE/MAGICapp
    và RIGHT: (1) khuyến cáo, quyết định, mức chắc chắn, loại bằng chứng; (2) cho ai, làm gì, lợi, hại, theo dõi; (3) căn cứ; (4) tài liệu.
    Mọi trường của bản trước còn đủ (`LOP_KHUYEN_CAO`), chỉ đổi chỗ đứng.

    Vòng 4 (bác sĩ 05/12/2026: «Với cách trình bày này cũng chưa đạt chuẩn, hãy chỉnh sửa thể hiện được văn phong, đạt chuẩn quốc
    tế»): bỏ ký hiệu khâu ①–⑤. Trường trống thì bỏ dòng (không in «chưa ghi» cho mọi trường), trừ các dòng cốt lõi luôn hiện. `lien(chữ, mục, chi_pmid)`: biến chỗ nhắc
    mã khuyến cáo, PMID, mã dashboard thành liên kết (`gan_lien_ma`); None ⇒ giữ chữ."""
    L = ["#### %s" % tieu_de_the(m), ""]
    if m.rut == "da-rut":
        L += ["> **Nguồn đã bị rút** — không dùng khuyến cáo này; xem hồ sơ nguồn.", ""]
    elif m.rut == "quan-ngai":
        L += ["> **Nguồn có quan ngại** (expression of concern) — xem hồ sơ nguồn trước khi dùng.", ""]
    elif m.rut == "rut-va-thay":
        L += ["> **Nguồn đã rút và đăng lại bản sửa** — khuyến cáo vẫn dùng được; đối chiếu số liệu với bản đã sửa (dòng «Tình trạng "
              "rút bài của nguồn»).", ""]
    elif m.rut == "rut-da-xem-xet":
        L += ["> **Cờ rút bài đã được bác sĩ xem xét** — thông báo rút thuộc một bản đính chính, không phải bài chính; khuyến cáo vẫn "
              "dùng được (dòng «Tình trạng rút bài của nguồn»).", ""]
    if m.ban_moi:
        L += ["> **Nguồn đã có bản mới hơn** — khuyến cáo này còn viết theo bản cũ; xem dòng «Bản mới hơn của nguồn».", ""]
    cm = CHUAN_MUC.get(m.chuan_muc, _o_bang(m.chuan_muc)) if m.chuan_muc else ""
    # Thẻ mục chuẩn (TBC.the_muc): nội dung tách khỏi ghi chú vận hành; ghi chú gom về hai hàng «Việc chờ bác sĩ» và «Đối chiếu và
    # lịch sử thẩm định» — CÙNG cách với dashboard, Word và ghi chú chủ đề.
    the = TBC.the_muc({"action": m.hanh_dong, "effectText": m.loi_ich, "gradeSource": m.can_cu, "gradeBy": m.grade_by, "monitoring": m.theo_doi,
                       "vn": m.boi_canh, "safety": m.an_toan, "flag": m.canh_bao})
    ch = {k: c for k, _, c in the["truong"] if any(co_chu(x) for x in c)}
    # Trường mà TOÀN BỘ chữ là ghi chú («ĐẶT CẠNH …», «Đọc toàn văn PMC — không tự gán GRADE»): đưa chữ ấy vào đúng hàng của nó, kèm nhãn,
    # thay cho câu «Chưa ghi…» sai sự thật (đo 22/12/2026: 104 ô thực hành, 26 ô hiệu quả, 94 ô người phân hạng); không lặp ở hàng đối chiếu.
    ho = {k: _ghi_chu_thay_o(the, k) if not ch.get(k) else "" for k in ("action", "effectText", "gradeBy")}
    if ch.get("effectText"):
        loi = _o_doan(ch["effectText"])
    elif ho["effectText"]:
        loi = ho["effectText"]
    elif cm:
        loi = "Nguồn không báo cáo hiệu quả định lượng trên kết cục; khuyến cáo dựa trên %s." % cm
    else:
        loi = "Chưa ghi nhận số liệu hiệu quả trên kết cục."
    huong_dan = _la_huong_dan(m)
    # (1) khuyến cáo và mức, đọc trong một hơi
    nhom_bc, bc = NHOM_BANG_CHUNG.get(_loai_thiet_ke(m.thiet_ke), "Khác"), loai_bang_chung(m.thiet_ke)
    muc_do = TBO.cap_ngan([(NHAN_DEC, DEC.get(m.dec, _o_bang(m.dec))), (NHAN_GRADE, GRADE.get(m.grade, _o_bang(m.grade)) + dau_hang(m)),
                           ("Loại bằng chứng", nhom_bc)])
    luu_y = " ".join(TBO.cac_dong(_o_doan(ch.get("flag"))))
    # (2) đem dùng: cho ai, làm gì, được gì, hại gì, theo dõi gì
    dung = [("Đối tượng áp dụng" if huong_dan else "Đối tượng nghiên cứu", _o_bang(m.quan_the)),
            (TBC.ten_truong("action"), _o_doan(ch.get("action")) or ho["action"] or "Chưa ghi nội dung thực hành cụ thể."),
            ("Hiệu quả trên kết cục", loi),
            (TBC.ten_truong("safety"), _o_doan(ch.get("safety"))),
            (TBC.ten_truong("monitoring"), _o_doan(ch.get("monitoring"))),
            (TBC.ten_truong("vn"), _o_doan(ch.get("vn"))),
            ("⚑ " + TBC.TIEU_DE_CHO_BAC_SI, "<br>".join("• " + " ".join(TBC.md_nhan_manh(TBC.hoa_dau(c), _thoat_o) for c in g["noi_dung"])
                                                       for g in the["cho_bac_si"]))]
    # (3) vì sao tin được đến mức đó
    can_cu = [("Thiết kế của nguồn", bc if bc != nhom_bc else ""),
              (m.nhan_khung[0], _o_bang(m.can_thiep)),
              (m.nhan_khung[1], _o_bang(m.so_sanh)),
              (m.nhan_khung[2], _o_bang(m.ket_cuc)),
              ("Cơ sở của khuyến cáo", cm[:1].upper() + cm[1:]),
              (NHAN_CAN_CU, _o_doan(ch.get("gradeSource"))),
              (TBC.ten_truong("gradeBy"), _o_doan(ch.get("gradeBy")) or ho["gradeBy"] or ("Dashboard chưa ghi ai phân hạng." if m.grade in CO_HANG else "")),
              ("Thẩm định phương pháp", m.tham_dinh),
              ("Mức đọc nguồn", MUC_DOC.get(m.muc_doc, "Dashboard chưa khai đã đọc toàn văn hay chỉ tóm tắt")
               + (("<br>" + CAU_LECH_MUC_DOC) if lech_muc_doc(m.muc_doc, m.can_cu) else "")),
              ("Nguồn gốc số liệu", TBC.md_nhan_manh(m.goc_so, _thoat_o)),
              (TBC.TIEU_DE_DOI_CHIEU, "<br>".join([dong_lich_su(g) for g in the["doi_chieu"] if not g.get("da_dat")]
                                                  + [_o_bang(x) for x in tach_tai_lieu(m)[1]]))]
    # (4) tài liệu
    tai_lieu = [("Tài liệu tham khảo", _tham_khao(m)),
                ("Bản mới hơn của nguồn", "<br>".join(m.ban_moi + m.ban_moi_da_xet)),
                ("Đính chính đã công bố", "<br>".join(m.dinh_chinh)),
                ("Trích dẫn cần sửa ở dashboard", ("Khác bản ghi PubMed ở: %s." % ", ".join(m.lech_trich_dan)) if m.lech_trich_dan else ""),
                ("Tình trạng rút bài của nguồn", tinh_trang_rut(m)),
                (NHAN_CUNG_NGUON, _o_cung_nguon(m)),
                ("Tài liệu gốc", _tai_lieu(m))]

    def dong(k: str, t: str) -> list:
        if not co_chu(t):
            return []
        if lien is not None and k not in ("Tài liệu gốc", NHAN_CUNG_NGUON):
            t = lien(t, m, k == "Tài liệu tham khảo")
        return TBO.dong_nhan(k, t)
    # mã → câu khuyến cáo → khung cảnh báo nguồn (đã rút, quan ngại, có bản mới) → mức: người đọc gặp cảnh báo TRƯỚC chữ «Áp dụng ngay»
    L[2:2] = ["**%s**" % (TBO.bo_thoat_o(_o_bang(m.tieu_de)).replace("**", "") or "Không có tiêu đề"), ""]
    L += [muc_do, ""]
    if m.cho_van_de:
        L += ["**%s:** %s" % (HA.NHAN_DUNG_CHO, " · ".join("[[%s]]" % t for t in m.cho_van_de)), ""]
    if m.hinh and (m.hinh.get("anh") or m.hinh.get("dau_hieu")):
        L += ["**%s**" % HA.TIEU_DE_LOP, ""] + HA.khoi_day_du(m.hinh, _chu_hinh(m, lien), TBC.TIEU_DE_DAU_HIEU, TBC.TIEU_DE_BOI_CANH)
    if luu_y:
        L += ["**Lưu ý:** %s" % (lien(luu_y, m, False) if lien is not None else luu_y), ""]
    for ten, hang in zip(LOP_KHUYEN_CAO, (dung, can_cu, tai_lieu)):
        ds = [y for k, t in hang for y in dong(k, t)]
        if ds:
            L += ["**%s**" % ten, ""] + ds + [""]
    return L


def _chu_hinh(m: Muc, lien=None):
    """Chữ của ô hình ảnh: nhấn mạnh theo chuẩn chung, PMID và mã khuyến cáo thành liên kết như các trường khác của thẻ."""
    def chu(c):
        t = TBC.md_nhan_manh(str(c), _o)
        return TBO.bo_thoat_o(lien(t, m, False)) if lien is not None else t
    return chu


def hinh_van_de(v: VanDe, lien=None) -> list[str]:
    """Mục «Hình ảnh của vấn đề này»: mỗi hình ảnh được nối vào vấn đề một khối (ảnh, dấu hiệu, liên kết tới thẻ đầy đủ ở bảng hình ảnh)."""
    if not v.hinh:
        return []
    L = ["## " + HA.TIEU_DE_VAN_DE, "", "Mỗi hình mở được thẻ đầy đủ: bối cảnh người bệnh, tiêu chuẩn phân loại, mức chắc chắn và tài liệu. "
         "Khi nào nên chụp, chọn kỹ thuật nào: %s." % " · ".join("[[%s]]" % t for t in dict.fromkeys(t for t, _m in v.hinh)), ""]
    for trang_, m in v.hinh:
        L += ["### %s" % TBO.bo_thoat_o(_o_bang(m.tieu_de)).replace("**", ""), ""]
        L += HA.khoi_gon(m.hinh or {}, _chu_hinh(m, lien))
        L += ["[[%s#%s|Mở thẻ đầy đủ]] · %s" % (trang_, tieu_de_the(m), DEC.get(m.dec, _o_bang(m.dec))), ""]
    return L


LOP_KHUYEN_CAO = ("Áp dụng tại phòng khám", "Căn cứ và thẩm định", "Tài liệu")      # nhãn ba lớp dưới dòng quyết định và mức chắc chắn


def _nhan_ban(slug: str) -> str:
    """«ViemKhopDangThap_20261020» ⇒ «bản 20/10/2026» (chữ cho người đọc); không có ngày ở đuôi ⇒ giữ tên."""
    m = re.search(r"_(\d{4})(\d{2})(\d{2})$", slug)
    return "bản %s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else slug


def trang(v: VanDe, ten_trang: str, ten_kt: str = "", ten_de_xuat: str = "", ten_ck: dict | None = None,
          ten_trang_dau: str = "00 Bắt đầu", lap_luan: str = "", bd: BanDoLien | None = None, ten_the: str = "") -> list[str]:
    """Thân trang hồ sơ của MỘT vấn đề (không gồm khung YAML). `ten_ck` = {chuyên khoa: tên trang chuyên khoa EndNote} để nối.
    Bố cục đánh số theo `MUC`, có mục lục bấm được; mọi dữ kiện nhiều trường đặt trong BẢNG, mỗi trường một hàng. Liên kết tới ghi
    chú khác viết dạng `[[…]]`; lượt sinh đổi sang liên kết Markdown chuẩn bằng `doi_lien_ket` (biết đường dẫn thật của cả vault).
    `lap_luan`: đường dẫn trong vault của sơ đồ lập luận (canvas, lớp bản đồ kết nối 20/12/2026); "" ⇒ không có liên kết.
    `bd`: đích liên kết của cả vault (`BanDoLien`); None ⇒ chỉ nối mã khuyến cáo trong trang. `ten_the`: tên thẻ khám nhanh của vấn đề; "" ⇒
    không có thẻ."""

    def lien_o(t: str, m: Muc | None = None, chi_pmid: bool = False) -> str:
        return gan_lien_ma(t, v.muc, v.slug, bd, bang=True, bo_ma=m.ma if m is not None else "", bo_pmid=m.pmid if m is not None else "",
                           chi_pmid=chi_pmid)

    def lien(t: str) -> str:
        return gan_lien_ma(t, v.muc, v.slug, bd)
    dut = cho_dut(v)
    d = dem(v)
    ten_ck = ten_ck or {}
    muc = MUC
    L = ["# %s" % ten_day_du(v, ten_trang), ""]
    L.append("> **%s.** Nội dung lấy nguyên văn từ hồ sơ chứng cứ đã qua kiểm tra nguồn. Hệ chỉ đề xuất; áp dụng cho người bệnh khi bác sĩ "
             "duyệt." % CUNG_CO_KIEM_CHUNG)
    L.append("")
    ap_dung = [t for k, t in v.pico if k == "P" and _o(t)]
    ngay = ngay_vn(v.cap_nhat)
    doi = ngay_vn(v.nguon_doi) if _moi_hon(v.cap_nhat, v.nguon_doi) else ""
    if ap_dung or ngay:
        L += [" · ".join((["**Áp dụng cho:** %s" % _o(ap_dung[0])] if ap_dung else [])
                         + (["**Cập nhật:** %s%s" % (ngay, (" (danh mục nguồn đổi lần gần nhất %s)" % doi) if doi else "")] if ngay else [])), ""]
    L += canh_bao_dau(v)
    hinh = hinh_van_de(v, lambda t, m, chi_pmid=False: gan_lien_ma(t, (), v.slug, bd, bo_pmid=m.pmid, chi_pmid=True))
    muc_luc = muc[:1] + ((HA.TIEU_DE_VAN_DE,) if hinh else ()) + muc[1:]
    L.append("**Mục lục:** " + " · ".join(lien_md(t, neo(t)) for t in muc_luc))
    L.append("")
    nhanh = (["[[%s|Thẻ khám nhanh]]" % ten_the] if ten_the else []) + ["[[%s|Trang đầu]]" % ten_trang_dau, "[[%s|Hồ sơ chứng cứ đầy đủ]]" % v.slug]
    if lap_luan:
        # canvas không phải ghi chú .md nên `doi_lien_ket` không đổi được ⇒ viết thẳng liên kết Markdown tương đối
        nhanh.append(lien_md("🗺 Sơ đồ lập luận", ma_hoa_duong(posixpath.relpath(lap_luan, THU_MUC))))
    if v.hinh or HA.la_bang(v.slug):
        nhanh.append("[[%s|Mọi hình ảnh]]" % HA.TEN_TRANG)
    if ten_de_xuat and v.kts:
        nhanh.append("[[%s|Gợi ý nghiên cứu từ các chỗ chưa chắc]]" % ten_de_xuat)
    L += ["**Liên kết nhanh:** " + " · ".join(nhanh), ""]
    if v.hinh:
        L += ["**Hình ảnh của vấn đề này:** " + " · ".join("[[%s#%s|%s]]" % (t, tieu_de_the(m), TBO.bo_thoat_o(_o_bang(m.tieu_de)).replace("**", ""))
                                                        for t, m in v.hinh), ""]
    elif v.hinh_khong:
        L += ["**Hình ảnh:** không cần cho quyết định ở đây, vì %s." % _o(v.hinh_khong).rstrip("."), ""]
    if v.lien_quan:
        L += ["**Vấn đề liên quan** (dùng chung nguồn chứng cứ — đọc cùng để không bỏ sót khuyến cáo ở trang bên cạnh): " + " · ".join(
            "[[%s]]%s" % (t, " (cập nhật %s, **mới hơn trang này**)" % ngay_vn(c) if _moi_hon(c, v.cap_nhat) else "")
            for t, _n, c in v.lien_quan[:4]), ""]
    else:
        L += ["**Vấn đề liên quan:** không có trang vấn đề nào khác dùng chung nguồn chứng cứ có PMID/DOI.", ""]
    # 1 — phòng khám
    L += ["## " + MUC[0], ""]
    for (_, tieu), ds in zip(TBC.MUC_TOM_TAT[1:], (v.nen_lam, v.khong_nen, v.co_do)):     # tên mục thống nhất mọi kênh
        L += ["### " + tieu, ""]
        L += (["%d. %s" % (i, lien(TBC.md_nhan_manh(_o(x), _o))) for i, x in enumerate(ds, 1)] if ds else ["Dashboard chưa ghi."])
        L.append("")
    L += hinh
    # 2 — kết luận: câu theo thứ tự gốc, bản cập nhật theo ngày (mới nhất trước)
    k = TBC.cau_truc_ket_luan(v.ket_luan)
    L += ["## " + MUC[1], ""]
    for c in k["mo_dau"]:
        L += [lien(TBC.md_nhan_manh(c, _o)), ""]
    if k["y"]:
        L += ["%d. %s" % (i, lien(" ".join(TBC.md_nhan_manh(TBC.hoa_dau(c), _o) for c in khoi)))
              for i, khoi in enumerate(k["y"], 1)]
    elif k["lich_su"]:
        L.append("Kết luận của dashboard nằm trọn trong các bản cập nhật dưới đây.")
    elif not k["mo_dau"]:
        L.append("Dashboard chưa ghi kết luận.")
    L.append("")
    if k["luu_y"]:
        L += ["**%s**" % TBC.TIEU_DE_LUU_Y, ""] + ["- " + lien(TBC.md_nhan_manh(c, _o)) for c in k["luu_y"]] + [""]
    if k["lich_su"]:
        # Đo 05/12/2026 trên 117 hồ sơ: chữ một bản cập nhật trung vị 575, p90 2308, tối đa 4948 ký tự ⇒ KHÔNG nhét vào ô bảng
        # (thành bức tường chữ). Mỗi bản một nhãn ngày, mỗi câu một dòng — giống mục «What's new» của tổng quan Cochrane.
        L += ["### " + TIEU_DE_CAP_NHAT, "",
              "Mới nhất trước. Chữ nguyên văn của kết luận dashboard, tách theo ngày cập nhật, mỗi câu một dòng.", ""]
        for b in k["lich_su"]:
            L += ["**Cập nhật ngày %s**" % b["ngay"], ""]
            L += ["- " + lien(TBC.md_nhan_manh(TBC.hoa_dau(c), _o)) for c in b["cau"]]
            L.append("")
    # 3 — thông tin chung
    L += ["## " + MUC[2], ""]
    L += TBO.dong_nhan("Câu hỏi lâm sàng", _o_doan([_o(v.cau_hoi)]) if _o(v.cau_hoi) else "Dashboard chưa ghi câu hỏi")
    pico_ten = {"P": "Đối tượng (P)", "I": "Can thiệp (I)", "C": "So sánh (C)", "O": "Kết cục (O)"}
    for k, t in v.pico:
        if t:
            L += TBO.dong_nhan(pico_ten.get(k, _o_bang(k)), _o_doan([_o(t)]))
    L += TBO.dong_nhan("Chuyên khoa", _o_bang(v.chuyen_khoa) + ((" (cũng liên quan: %s)" % ", ".join(_o_bang(x) for x in v.ck_phu)) if v.ck_phu else ""))
    L += TBO.dong_nhan("Số khuyến cáo", "%d — %s" % (len(v.muc), _chu_quyet_dinh(v)))
    L += TBO.dong_nhan("Cập nhật lần cuối", ngay_vn(v.cap_nhat) or "Dashboard chưa ghi")
    if doi:
        L += TBO.dong_nhan("Danh mục nguồn đổi lần gần nhất", "%s. Các bản sau ngày đó giữ nguyên danh mục nguồn; không suy ra được là đã tìm lại "
                           "hay chưa" % doi)
    L += TBO.dong_nhan("Hồ sơ chứng cứ đầy đủ", "[[%s|Mở hồ sơ chứng cứ đầy đủ của dashboard]]" % v.slug) + [""]
    # 4 — độ mạnh của chứng cứ
    L += ["## " + MUC[3], ""] + (_khong_khung(v.do_manh, v, bo=("note",)) or
                                 ["**Chưa đo được:** phần đo độ mạnh chứng cứ không nạp được ở lượt này. Đọc mức chắc chắn của từng khuyến cáo ở mục 5.", ""])
    # 5 — khuyến cáo
    L += ["## " + MUC[4], "",
          "Mã là mã khuyến cáo của dashboard; kết luận ở mục 2 dẫn chiếu theo mã này. Bấm mã để xem chi tiết từng khuyến cáo: "
          "thực hành tại phòng khám, quyết định, mức chắc chắn của bằng chứng, hiệu quả và tác hại trên người bệnh, tài liệu tham "
          "khảo.", ""]
    dec_truoc = None
    for m in [m for dec in THU_TU_DEC for m in v.muc if m.dec == dec] + [m for m in v.muc if m.dec not in THU_TU_DEC]:
        if m.dec != dec_truoc:             # mỗi quyết định một bảng: cột «Quyết định» lặp một chữ ở mọi hàng thì đưa lên tên bảng
            L += ([""] if dec_truoc is not None else []) + ["*%s: %s*" % (NHAN_DEC, DEC.get(m.dec, _o_bang(m.dec))), "",
                                                            "| Mã | Khuyến cáo | %s | Loại bằng chứng |" % NHAN_GRADE, "|---|---|---|---|"]
            dec_truoc = m.dec
        L.append("| %s | %s%s | %s | %s |" % (lien_md(ma_hien(m), neo(tieu_de_the(m))), _o_bang(m.tieu_de) or "(không tiêu đề)",
                                                  " — **nguồn đã rút**" if m.rut == "da-rut" else
                                                  (" — **nguồn có quan ngại**" if m.rut == "quan-ngai" else
                                                   (" — *nguồn rút và đăng lại bản sửa*" if m.rut == "rut-va-thay" else
                                                    (" — *cờ rút bài đã được xem xét*" if m.rut == "rut-da-xem-xet" else
                                                     (" — *nguồn đã có bản mới hơn*" if m.ban_moi else "")))),
                                                  GRADE.get(m.grade, _o_bang(m.grade)) + dau_hang(m),
                                                  NHOM_BANG_CHUNG.get(_loai_thiet_ke(m.thiet_ke), "Khác")))
    L.append("")
    dung = "".join(dau_hang(m) for m in v.muc)
    if dung:
        L += [" ".join("%s %s." % (d_, CHU_DAU[d_][:1].upper() + CHU_DAU[d_][1:]) for d_ in (DAU_NGUOI_SOAN, DAU_TOM_TAT) if d_ in dung)
              + " Nghĩa của từng mức: [[%s]]." % TEN_THANG, ""]
    for dec in THU_TU_DEC:
        ms = [m for m in v.muc if m.dec == dec]
        if ms:
            L += ["### %s (%d)" % (DEC[dec], len(ms)), ""]
            for m in ms:
                L.extend(_the(m, lien_o))
    khac = [m for m in v.muc if m.dec not in THU_TU_DEC]
    if khac:
        L += ["### Quyết định khác (%d)" % len(khac), ""]
        for m in khac:
            L.extend(_the(m, lien_o))
    # 6 — chuỗi còn thiếu
    L += ["## " + MUC[5], ""]
    hang = [x for muc_do in (DUT, CHO) for k, *_ in KHAU[:5] for x in dut.get(k, []) if x[0] == muc_do]
    if hang:
        L += TBO.bang_hoac_the(["Còn thiếu gì", "Khi dùng trang này nên làm gì"], [[lien_o(_o_bang(x[1])), _o_bang(x[3])] for x in hang])
    else:
        L += ["Không thấy chỗ thiếu nào trong những điều hệ kiểm được. Điều đó không có nghĩa là chứng cứ hoàn hảo.", ""]
    if d["chua_kiem_rut"]:
        L += ["**Chưa kiểm rút bài:** %d nguồn chưa có dấu vết kiểm rút bài còn hạn — «chưa kiểm» không có nghĩa là bài còn nguyên vẹn."
              % d["chua_kiem_rut"], ""]
    # 7 — chỗ chưa chắc
    L += ["## " + MUC[6], ""]
    if not v.co_kt or not v.chua_chac:
        L += ["**Chưa đo được:** phần đọc chỗ chưa chắc không nạp được ở lượt này; không có nghĩa là mọi điều đã rõ.", ""]
    else:
        L += _khong_khung(v.chua_chac, v)
    if v.de_tai:
        L += ["**Đề tài nghiên cứu đang chạm vấn đề này:** %s" % " · ".join("[[%s]]" % t for t in v.de_tai), ""]
    # 8 — EtD
    L += ["## " + MUC[7], ""]
    if not v.etd:
        # 22/12/2026: 54 trang tiên lượng im lặng bỏ mục này ⇒ người đọc không biết là không có hay bị rơi mất
        L.append("Dashboard không lập khung này." + (" Trang trả lời câu hỏi tiên lượng; khung EtD dùng để cân nhắc một lựa chọn xử trí."
                                                     if la_tien_luong(v.slug) else "")
                 + ((" Khung cân nhắc của trang xử trí dùng chung nguồn: %s." % " · ".join(
                     "[[%s#%s|%s]]" % (t, MUC[7], t) for t in v.trang_dieu_tri)) if v.trang_dieu_tri else ""))
        L.append("")
    else:
        nhan = dict(ETD)
        for k, t in v.etd:
            gt = STRENGTH.get(t, t) if k == "strength" else t
            L += TBO.dong_nhan(nhan.get(k, k), _o_bang(gt) if k == "strength" else lien_o(_o_doan([_o(gt)])))
        L.append("")
    L += ["## Xem thêm", ""]
    L.append("- [[%s|Hồ sơ chứng cứ đầy đủ]]: từng nguồn, bảng chi tiết, thay đổi so với bản trước." % v.slug)
    if v.lien_quan:
        L.append("- Vấn đề lâm sàng liên quan (%d, xếp theo số nguồn chung):" % len(v.lien_quan))
        L += ["    - [[%s]] — chung %d nguồn · cập nhật %s%s" % (t, n, ngay_vn(c) or "chưa ghi",
                                                              " · **mới hơn trang này**" if _moi_hon(c, v.cap_nhat) else "")
              for t, n, c in v.lien_quan]
    if v.ban_cu:
        L.append("- Các bản trước (%d): %s" % (len(v.ban_cu), " · ".join("[[%s|%s]]" % (s, _nhan_ban(s)) for s in v.ban_cu)))
    for ck in (v.chuyen_khoa,) + tuple(v.ck_phu):
        if ck in ten_ck:
            L.append("- Nhóm EndNote của chuyên khoa %s: [[%s]]" % (ck, ten_ck[ck]))
    if v.the_so_cai is None:
        L.append("- Sổ cái EBM_MASTER: chưa đo được ở lượt này")
    else:
        L.append("- Sổ cái EBM_MASTER: %d thẻ của bản này" % v.the_so_cai)
    L.extend(["", "---", "*%s.* [[%s|Về trang đầu]]" % (CUNG_CO_KIEM_CHUNG, ten_trang_dau)])
    return L


TRAN_BI_DANH = 60      # bí danh dài làm «Mở nhanh» khớp mờ sai (mô phỏng 22/12/2026 trên 81 từ khoá) ⇒ chỉ nhận tên ngắn


def bi_danh(v: VanDe) -> list:
    """`aliases` của trang: mã dashboard bỏ ngày (bác sĩ quen gõ mã) + tên gọi khác của bệnh. Không đưa câu hỏi đầy đủ."""
    ds = [re.sub(r"_?\d{8}$", "", v.slug)] + [_o(x) for x in v.ten_goi]
    return [x for x in dict.fromkeys(ds) if x and len(x) <= TRAN_BI_DANH]


def truong_yaml(v: VanDe, khuon: int) -> dict:
    """Thuộc tính trang (Properties/Bases)."""
    d = dem(v)
    return {"ebm_sinh_tu_dong": True, "ebm_khuon": khuon, "ebm_van_de": PHIEN_BAN, "loai": "ho-so-van-de",
            "chuyen_khoa": v.chuyen_khoa, "chuyen_khoa_phu": list(v.ck_phu), "chu_de": v.slug, "cap_nhat": _o(v.cap_nhat),
            "so_ap_dung": d["quyet"]["apply"], "so_can_nhac": d["quyet"]["consider"], "so_chua": d["quyet"]["notyet"],
            "aliases": bi_danh(v), "so_nguon_co_ban_moi": sum(1 for m in v.muc if m.ban_moi),
            "so_cau_hoi_mo": len(v.kts), "khau_dut": khau_theo_muc(cho_dut(v), DUT), "khau_cho": khau_theo_muc(cho_dut(v), CHO),
            "tags": ["ebm/van-de"]}


# ───────────────────────────── trang đầu ─────────────────────────────
def khoa_van(s: str) -> str:
    """Khoá sắp theo vần tiếng Việt: bỏ dấu (đ → d) rồi so không phân biệt hoa thường — «Tâm thần» đứng trước «Tiêu hoá»."""
    t = unicodedata.normalize("NFD", _khoa(s)).replace("đ", "d")
    return "".join(c for c in t if not unicodedata.combining(c))


COT_TRANG_DAU = (("Việc nên làm đầu tiên", "Dòng đầu của danh sách việc nên làm trong hồ sơ, chép nguyên văn; các việc còn lại ở mục 1 của trang."),
                 ("Dựa vào chứng cứ thế nào", "Độ chắc chắn của những khuyến cáo ghi «Áp dụng ngay», và số chỗ chứng cứ còn chưa chắc."),
                 ("Cập nhật", "Ngày cập nhật của bản hiện hành."))


TIEU_DE_VAN_DE = "Vấn đề lâm sàng theo chuyên khoa"
TIEU_DE_CACH_DOC = "Mỗi trang vấn đề trả lời những gì"
TIEU_DE_MUON = "Muốn làm gì"
TIEU_DE_PHU_LUC = "Phụ lục kỹ thuật cho quản lý kho"
TIEU_DE_TRA_NHANH = "Tra nhanh theo chuyên khoa"
DUOI_TRA_NHANH = " — tra nhanh"      # tiêu đề «Hô hấp — tra nhanh»: khác tiêu đề «Hô hấp» của phần chi tiết để neo không lẫn, gập được, có ở dàn bài
# Thứ tự các phần «##» của trang đầu (22/12/2026): việc cần làm và danh sách vấn đề đứng trước, phần giải thích cách đọc đứng sau —
# người mở vault ở phòng khám cần TÊN BỆNH ở màn hình đầu, không cần sơ đồ phương pháp.
MUC_TRANG_DAU = (TIEU_DE_MUON, TIEU_DE_TRA_NHANH, TIEU_DE_VAN_DE, TIEU_DE_CACH_DOC, TIEU_DE_PHU_LUC)


def muc_luc_trang_dau() -> str:
    """Dòng mục lục bấm được của trang đầu (neo tới đúng chữ các tiêu đề `MUC_TRANG_DAU`)."""
    return "**Mục lục:** " + " · ".join(lien_md(t, neo(t)) for t in MUC_TRANG_DAU)


def nhom_chuyen_khoa(van_de: list, ten: dict) -> list:
    """[(chuyên khoa, [vấn đề theo vần])] — cảnh báo an toàn thuốc và chẩn đoán hình ảnh trước, các chuyên khoa theo vần, bản tin và «chưa xếp» sau
    cùng."""
    nhom: dict = {}
    for v in van_de:
        nhom.setdefault(v.chuyen_khoa, []).append(v)
    dac_biet = (CANH_BAO_THUOC, HINH_ANH, BAN_TIN, CHUA_XEP)
    thu_tu = ([k for k in dac_biet[:2] if k in nhom] + sorted((k for k in nhom if k not in dac_biet), key=khoa_van)
              + [k for k in dac_biet[2:] if k in nhom])
    return [(ck, sorted(nhom[ck], key=lambda v: khoa_van(ten[v.slug]))) for ck in thu_tu]


def phan_tra_nhanh(van_de: list, ten: dict, ten_the: dict | None = None) -> list[str]:
    """Phần «Tra nhanh»: dòng nhảy tới chuyên khoa, rồi mỗi chuyên khoa một danh sách theo vần, mỗi tên bệnh MỘT dòng (trang tiên lượng gom
    riêng ở cuối). Bản trước dồn cả chuyên khoa vào một đoạn: hai chục liên kết gạch chân nối nhau, mắt không lần theo vần được (23/12/2026).
    `ten_the` = {mã hồ sơ: tên thẻ khám nhanh}."""
    ten_the = ten_the or {}

    def mot(v: VanDe) -> str:
        kem = (["[[%s|thẻ]]" % ten_the[v.slug]] if v.slug in ten_the else []) + ([HA.neo_van_de(ten[v.slug], "hình ảnh")] if v.hinh else [])
        return "[[%s]]" % ten[v.slug] + (" (%s)" % ", ".join(kem) if kem else "")
    L = ["## " + TIEU_DE_TRA_NHANH, "",
         "Bấm tên bệnh để mở trang đầy đủ%s%s. Đang ở trang khác: bấm ⌘O (Windows: Ctrl+O) rồi gõ tên bệnh, chữ viết tắt hoặc tên tiếng Anh, có dấu "
         "hay không dấu đều được («rung nhi», «AF»)." % (", bấm «thẻ» để mở thẻ khám nhanh một màn hình" if ten_the else "",
                                                       ", bấm «hình ảnh» để xem phim và dấu hiệu của bệnh đó" if any(v.hinh for v in van_de) else ""), "",
         "Bản cũ của các hồ sơ đứng cuối danh sách «Mở nhanh» và không hiện khi tìm toàn vault; không tệp nào bị xoá. Mở bản cũ từ dòng «Các bản trước» ở "
         "cuối trang vấn đề. Muốn tìm cả trong bản cũ thì gỡ mục «03 Chủ đề» ở Cài đặt → Tệp và liên kết → Tệp bị loại trừ.", ""]
    nhom = nhom_chuyen_khoa(van_de, ten)
    L += ["**Tới chuyên khoa:** " + " · ".join((lien_md(ck, neo(ck + DUOI_TRA_NHANH)) if RE_TIEU_DE_AN_TOAN.fullmatch(ck) else _o(ck))
                                               + " (%d)" % len(ds) for ck, ds in nhom), ""]
    for ck, ds in nhom:
        tl = [v for v in ds if la_tien_luong(v.slug)]
        con = [v for v in ds if not la_tien_luong(v.slug)]
        L += ["### " + ck + DUOI_TRA_NHANH, ""] + ["- " + mot(v) for v in con or tl]
        L += (["- *Tiên lượng*"] + ["    - " + mot(v) for v in tl] if con and tl else [])
        ha = [v for v in van_de if ck in v.ck_phu and v.chuyen_khoa == HINH_ANH]
        L += (["- *%s*" % HINH_ANH] + ["    - " + mot(v) for v in sorted(ha, key=lambda v: khoa_van(ten[v.slug]))] if ha else [])
        L += ["- [[%s|Tìm hình theo triệu chứng, theo bệnh]]" % HA.TEN_TRANG] if ck == HINH_ANH else []
        L += ["- " + lien_md("Việc nên làm đầu tiên của từng vấn đề", neo(ck))] if RE_TIEU_DE_AN_TOAN.fullmatch(ck) else []
        L.append("")
    return L


def phan_van_de(van_de: list, ten: dict) -> list[str]:
    """Phần «Vấn đề lâm sàng theo chuyên khoa» của trang đầu: cách đọc trước, rồi mỗi vấn đề một thẻ; mọi ý ghi bằng
    lời (bác sĩ 05/12/2026: «áp dụng ghi như vậy sao hiểu; đứt ở gì, chờ gì, câu hỏi gì»; 22/12/2026: số đếm «rất mù mờ»)."""
    nhom = nhom_chuyen_khoa(van_de, ten)
    L = ["## " + TIEU_DE_VAN_DE, "",
         "Chuyên khoa theo cây nhóm EndNote của bác sĩ; trong mỗi chuyên khoa, vấn đề xếp theo vần. Bấm tên vấn đề để mở.", "",
         "**Chuyên khoa:** " + " · ".join((lien_md(ck, neo(ck)) if RE_TIEU_DE_AN_TOAN.fullmatch(ck) else _o(ck))
                                          + " (%d)" % len(ds) for ck, ds in nhom), "",
         "**Mỗi vấn đề ghi ba điều**", ""]
    L += [d for c, y in COT_TRANG_DAU for d in TBO.dong_nhan(c, y)] + [""]
    chua_nap = sum(1 for v in van_de if v.the_so_cai == 0)
    if chua_nap:
        L += ["Công cụ tra điểm khám chưa có bản hiện hành của %d vấn đề (chờ bác sĩ duyệt nạp sổ cái, Cổng B): với các vấn đề đó, đọc "
              "trang ở đây thay cho câu trả lời của công cụ." % chua_nap, ""]
    for ck, ds in nhom:
        L += ["### %s" % ck, "", "%d vấn đề." % len(ds), ""]
        for v in ds:
            viec, dua, ngay = (c for c, _ in COT_TRANG_DAU)
            L += TBO.the("[[%s]]" % ten[v.slug], [
                (viec, _o_bang(v.nen_lam[0]) if v.nen_lam else "Hồ sơ chưa ghi việc nên làm"),
                (dua, " ".join(TBO.cac_dong(o_dua_vao(v)))),
                (ngay, (ngay_vn(v.cap_nhat) or "Chưa ghi") + (" · *Cũng liên quan: %s*" % ", ".join(v.ck_phu) if v.ck_phu else ""))])
        khac = sorted((v for v in van_de if ck in v.ck_phu and v.chuyen_khoa != ck), key=lambda v: khoa_van(ten[v.slug]))
        if khac:
            L += ["Xem thêm ở chuyên khoa khác: " + " · ".join("[[%s]]" % ten[v.slug] for v in khac)]
        L.append("")
    return L


CAU_HOI_MUC = ("Người bệnh có dấu hiệu nguy hiểm không; hôm nay nên làm gì, tránh gì", "Kết luận chung của chứng cứ là gì, gần đây có gì đổi",
               "Áp dụng cho ai, so với cách nào, nhằm kết cục nào", "Những việc nên làm chắc đến đâu, người bệnh được lợi bao nhiêu",
               "Làm cụ thể thế nào, theo dõi gì, nguồn nào", "Trang này chưa trả lời được điều gì, khi đó làm sao",
               "Điều gì y học chưa biết chắc, xử trí thế nào trong lúc chờ", "Cân lợi, hại, chi phí và mong muốn của người bệnh ra sao")


def phan_cach_doc() -> list[str]:
    """Phần cuối trang đầu: câu hỏi của người khám bệnh → mục trả lời (thay sơ đồ sáu khâu; bác sĩ 22/12/2026)."""
    L = ["## " + TIEU_DE_CACH_DOC, "", "| Câu hỏi khi khám | Đọc ở mục |", "|---|---|"]
    return L + ["| %s | %s |" % x for x in zip(CAU_HOI_MUC, MUC)] + [""]
