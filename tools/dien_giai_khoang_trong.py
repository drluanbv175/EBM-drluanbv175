#!/usr/bin/env python3
"""Diễn giải một KHOẢNG TRỐNG chứng cứ thành lập luận lâm sàng đọc là hiểu và ra quyết định được. Hàm thuần, tất định, chỉ đọc.

Vì sao có (22/12/2026), nguyên văn bác sĩ:
«Cách ghi khoảng trống như vậy không thể tư duy được vấn đề gì nên hãy kiểm tra toàn diện vấn đề được trình bày phải đảm bảo tính
khoa học,tính tư duy ở đó»; «Cách trình bày vấn đề trên đọc cũng không hiểu và tư duy được cho thực hành lâm sàng dựa trên chứng
cứ»; «Với cách trình bày vấn đề này sẽ không hiểu được chứng cứ đó,không thể hiểu là đang trình bày gì và khi đọc vào thì thông tin
rất mù mờ».
Bản trước in nhãn phân loại của máy («Chưa đủ để đổi thực hành · hạng 216», «HR = 1»), không nói câu hỏi nào còn bỏ ngỏ, vì sao, và
người khám nên làm gì. Dữ liệu để trả lời đã nằm sẵn trong dashboard (đo 22/12/2026: 1.093 mục, 1.057 có đủ PICO, 1.093 có hành động).

Mỗi khoảng trống đọc theo một chuỗi lập luận cố định:
  câu hỏi lâm sàng → đã biết gì → vì sao chưa chắc → lúc này xử trí thế nào → điều gì sẽ làm đổi quyết định.

Ranh giới (giữ 8 ranh giới của vault, §6.5):
- KHÔNG đổi, không phán `decision`/`gradeLevel`. Chữ y khoa lấy NGUYÊN VĂN từ dashboard (chọn trọn câu hoặc trọn vế, không cắt giữa ý).
- Máy chỉ thêm ba thứ tính được: câu hỏi ghép từ PICO, lời đọc khoảng tin cậy, và loại nghiên cứu còn thiếu theo thiết kế của nguồn.
- Lời đọc khoảng tin cậy chỉ nói «thấp hơn / cao hơn», KHÔNG nói «lợi / hại»: với kết cục tốt (sống còn, lui bệnh) thì cao hơn là
  lợi. Số đo không phải tỷ số hay chênh lệch (AUC, độ nhạy, tỷ lệ hiện mắc) thì không đọc theo mốc không khác biệt.
- Ngưỡng «khác biệt đáng kể» = dưới 0,75 hoặc trên 1,25: mức gợi ý sơ bộ của GRADE cho tỷ số (Guyatt 2011, PMID 21839614).
"""
from __future__ import annotations

import importlib.util
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path


def _nap_trinh_bay():
    """Khuôn trình bày dùng chung của vault (bảng hay thẻ) nằm cạnh tệp này; đã nạp thì dùng lại."""
    ten = "obsidian_trinh_bay"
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


TBO = _nap_trinh_bay()

PMID_NGUONG = "21839614"        # GRADE guidelines 6 — imprecision: «an RR of under 0.75 or over 1.25 as a rough guide»
PMID_GRADE = "21208779"         # GRADE guidelines 3 — rating the quality of evidence
NGUONG_THAP, NGUONG_CAO = 0.75, 1.25
TRAN_DA_BIET = 260              # ký tự: dừng thêm vế khi vượt (vế đã chọn luôn giữ trọn)
TRAN_LY_DO = 3

# Nhóm theo cách người khám ra quyết định — THỨ TỰ = thứ tự trình bày.
NHOM = {
    "rut": ("Nguồn có vấn đề", "Nguồn đã bị rút hoặc có cảnh báo; đọc lại trước khi dùng."),
    "dang_lam": ("Nên làm, dù chứng cứ còn yếu", "Hướng dẫn vẫn khuyên làm. Chứng cứ yếu nên theo dõi đáp ứng và sẵn sàng đổi."),
    "can_nhac": ("Cân nhắc cho từng người bệnh", "Có thể có ích, nhưng lợi ích chưa chắc. Quyết định theo nguy cơ và mong muốn của người bệnh."),
    "khong_loi": ("Đã nghiên cứu, không thấy lợi ích hoặc có hại", "Không dùng để đổi cách làm; ngoại lệ (nếu có) ghi ở phần xử trí."),
    "chua_doi": ("Chưa nên đổi cách làm hiện nay", "Kết quả còn sơ bộ, gián tiếp hoặc chưa được kiểm lại."),
    "cho_quan_ly": ("Chờ kết luận chính thức", "Cơ quan quản lý hoặc hội chuyên khoa chưa ra bản cuối."),
}
# Nhãn dòng «vì sao» đổi theo nhóm: với nhóm đã rõ là không lợi, dòng đó là CƠ SỞ của kết luận chứ không phải chỗ chưa chắc.
NHAN_VI_SAO = {"dang_lam": "Chứng cứ yếu ở đâu", "khong_loi": "Cơ sở của kết luận", "rut": "Vấn đề của nguồn", "cho_quan_ly": "Vì sao phải chờ"}
DO_CHAC = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp"}
YEU = ("low", "vlow")

RE_TY_SO = re.compile(r"(?<![A-Za-z])(a|s|adj\.? ?|cs)?(HR|RR|OR|IRR|RaR|PR|SHR|ROR)(?![A-Za-z])|tỷ số (nguy cơ|nguy hại|chênh|tần suất|"
                      r"tỷ suất|hiện mắc)|rate ratio|risk ratio|odds ratio|hazard ratio", re.I)
RE_KHONG_DOC = re.compile(r"\bAUC\b|C-(?:statistic|index)|\bSe\b|\bSp\b|độ nhạy|độ đặc hiệu|\bLR[+−-]|tỷ lệ (hiện mắc|lưu hành|mới mắc) gộp|"
                          r"kappa|\bICC\b|tương quan|hiện mắc gộp|độ mạnh khuyến cáo", re.I)
# Hiệu số viết trong chữ khi dashboard không khai trường `effect`: «OR 0,82 (0,45–1,49)», «HR đa biến 0,88; KTC 95% 0,72–1,08».
RE_HIEU_SO_CHU = re.compile(r"(?<![A-Za-z])((?:a|s)?(?:HR|RR|OR|IRR))(?: (?:gộp|hiệu chỉnh|đa biến))?\s*[=:]?\s*(\d+[.,]\d+)\s*[(;,]\s*"
                            r"(?:(?:KTC|CI) ?95%:?|95% ?(?:KTC|CI):?)?\s*(\d+[.,]\d+)\s*(?:–|-|đến)\s*(\d+[.,]\d+)")

# Câu/vế nội bộ của hệ hoặc trạng thái soạn thảo: không nói gì về bệnh ⇒ không đưa vào lập luận.
RE_NOI_BO = re.compile(
    r"decision/gradeLevel|gradeLevel|đã kiểm phiên bản|bản nối tiếp|kho toan_van|toan_van_oa|làn (chrome|trình duyệt)|phiên uỷ quyền|"
    r"máy đề xuất|claude|API|dashboard|_20\d{6}\b|chưa qua người kiểm|bác sĩ duyệt|đánh giá vận hành|lượt (tìm|quét|A2)|ứng viên lượt|không trình|"
    r"đọc toàn văn|chỉ (có |đọc )?tóm tắt|chưa đọc toàn văn|tóm tắt pubmed|EndNote|PMID-\d+_|bản PDF|tối đa «|không thay khuyến cáo nguồn|"
    r"^mới \d|^mục mới|^⚡|ITEM-\d+$|số khớp|unpaywall|phân hạng GRADE\.?$|chấm GRADE\.?$|nêu GRADE( trong tóm tắt)?\.?$|"
    r"không (cung cấp )?phân hạng\.?$|chấm RoB|thẩm định AGREE|có toàn văn|truy cập mở|giấy phép mở", re.I)
# Vế nói được VÌ SAO chưa chắc (phương pháp, quần thể, độ chính xác) — chỉ giữ vế khớp.
RE_LY_DO = re.compile(
    r"mẫu (rất |còn )?nhỏ|ít (người|biến cố|nghiên cứu)|không đồng nhất|dị biệt|bất nhất|nhiễu|gián tiếp|sai lệch|nhãn mở|không (làm )?mù|"
    r"theo dõi (còn |quá )?ngắn|ngắn hạn|thời gian (theo dõi )?ngắn|kết cục (thay thế|trung gian|quá trình|phụ|gộp|phần mềm)|kết cục cứng|"
    r"(sai|khác) (dân số|quần thể)|ngoại suy|hậu kiểm|phân nhóm|quan sát|hồi cứu|cắt ngang|tài trợ|xung đột lợi ích|(thiếu|không đủ|chưa đủ) lực|"
    r"dừng sớm|đơn lẻ|(một|đơn|1) trung tâm|âm tính|hạ (mức|bậc|điểm)|khoảng dự báo|không vững|hạn chế|(không|chưa) chắc|kết luận|đồng thuận|"
    r"(ý kiến|nhận định)( của)? chuyên gia|pha (1|2|I|II)\b|kiểm định (ngoài|độc lập)|mâu thuẫn|chồng lấn|chính xác|trái chiều|trẻ em|chỉ \d+ (thử nghiệm|nghiên cứu|RCT)|"
    r"inconclusive|insufficient|uncertain|I²|chưa đủ (dữ liệu|nghiên cứu|chứng cứ|bằng chứng|dài|lớn)|suy diễn|sai lệch chọn|chọn lọc (mẫu|người|bệnh nhân)|(quá|còn) ít", re.I)
# Cụm nói ĐIỂM MẠNH hoặc trùng chữ tình cờ: gỡ đi rồi mới xét vế còn nói hạn chế nào không («nguy cơ sai lệch thấp» không phải lý do chưa chắc).
RE_DIEM_MANH = re.compile(r"(?:nguy cơ )?sai lệch (?:chung |tổng thể )?(?:rất )?thấp|đồng thuận \d[\d.,–-]* ?%|khuyến cáo mạnh|giữ nhất quán|thời gian quan sát|"
                          r"(?:không|chưa) (?:phát hiện|thấy|có) (?:hạn chế|sai lệch|xung đột lợi ích|dị biệt)|"
                          r"hạn chế (?:ăn|uống|phơi|muối|natri|dịch|vận động|dùng|kê|tiếp xúc|rượu)|(?:ăn|uống) quá hạn chế", re.I)
RE_IT_BAI_TOT = re.compile(r"(?:chỉ \d+|\d+/\d+) (?:nghiên cứu|thử nghiệm|RCT|mô hình)", re.I)      # «chỉ 3 nghiên cứu nguy cơ sai lệch thấp» LÀ hạn chế
RE_CHI_MUC_DO = re.compile(r"chứng cứ|bằng chứng|độ chắc chắn|mức|grade|rất|thấp|low|very|certainty|evidence|quality|yếu|đánh giá|theo|nguồn|tác giả|"
                           r"cochrane|quadas-?\d?|rob ?\d?|phần lớn|khuyến cáo|có điều kiện|conditional|recommendation|weak|[\W\d_]", re.I)
RE_CHI_TOM_TAT = re.compile(r"chỉ (có |đọc )?(được )?(bản )?tóm tắt|chưa (có|đọc)( được)? toàn văn|\(partial\)|trên tóm tắt|từ tóm tắt|dựa tóm tắt", re.I)

RE_THONG_KE = re.compile(r"(?<![A-Za-z])(a|s)?(HR|RR|OR|IRR|MD|SMD|ETD|AUC|NNT|NNH|ICER)(?![A-Za-z])|KTC|khoảng tin cậy|95% ?CI|\bp ?[=<]|C-index|I²|\d+(,\d+)?%")
# Nghiên cứu KHÁC nguồn của mục: cách ghi cũ («ĐẶT CẠNH — …») và cách ghi đọc được từ 23/12/2026 («Đọc cùng (…): …» đầu câu).
RE_DAT_CANH = re.compile(r"(?P<cu>ĐẶT CẠNH|CỦNG CỐ|BỔ SUNG)\b\s*(?:\((?P<cu_ngoac>[^()]*)\))?\s*—\s*|"
                         r"(?:^|(?<=[.!?)·|;»] ))(?P<moi>Đọc cùng|Nguồn cùng chiều|Bổ sung)\s*(?:\((?P<moi_ngoac>[^()]*)\))?\s*:\s*")
NHAN_DAT_CANH = {"ĐẶT CẠNH": "Chứng cứ khác để so", "CỦNG CỐ": "Chứng cứ cùng chiều", "BỔ SUNG": "Chứng cứ bổ sung",
                 "Đọc cùng": "Chứng cứ khác để so", "Nguồn cùng chiều": "Chứng cứ cùng chiều", "Bổ sung": "Chứng cứ bổ sung"}
# Lời dẫn về CÁCH ĐỌC nguồn ở đầu `effectText`: «Tóm tắt PubMed (đã đối chiếu …):», «Toàn văn PMC:», «Nguyên văn ý (…):».
RE_LOI_DAN = re.compile(r"^(?:Nguyên văn(?: ý| tóm tắt| nguồn)?|Tóm tắt(?: PubMed| Cochrane)?|Toàn văn|Số liệu|Tuyệt đối)\b[^:«]{0,170}:\s*", re.I)
RE_KHO = re.compile(r"[;,]?\s*(?:chỉ |mới |đã )?đọc (?:toàn văn|tóm tắt)[^;)]*(?=[;)])|\s*\(chỉ (?:có )?tóm tắt[^)]*\)|\s*\[(?:CẦN|CHƯA)[^\]]*\]")

RE_PHU_DINH_TIEU_DE = re.compile(
    r"\bKHÔNG\b(?! KÉM)|(?i:\bkhông (?:nên|khuyến cáo|khuyên|thường quy|giảm|cải thiện|khác|có lợi|lợi|hiệu quả|tốt hơn|vượt|phòng được|ngăn|"
    r"kéo dài|làm giảm|làm chậm|làm tăng|tăng)\b|âm tính|thất bại|dừng sớm|gây hại|phủ định|bác bỏ)")
# Tiêu đề nói thẳng là có hại hoặc đừng làm: giữ ở nhóm «không lợi/có hại» dù khoảng tin cậy rộng.
RE_HAI_TIEU_DE = re.compile(r"\bKHÔNG (?:DÙNG|dùng|NÊN|nên|khuyến cáo|KHUYẾN CÁO|thay|THAY|tiêm|kê|thường quy|làm|điều trị|phối hợp)\b|"
                            r"^(?i:không (?:dùng|nên|khuyến cáo|thay|tiêm|kê|làm|điều trị|phối hợp))\b|(?i:\bkhông (?:nên|khuyến cáo)\b|gây hại|dừng sớm|"
                            r"tăng (?:rõ )?(?:tử vong|biến cố|nguy cơ|đột quỵ|chảy máu)|nhiều biến cố hơn)")
RE_CHUA_CHAC_TIEU_DE = re.compile(r"chưa (đủ|rõ|chắc|có|được|biết|thống nhất)|mâu thuẫn|tranh cãi|hứa hẹn|tín hiệu|sơ bộ|thiếu cỡ mẫu|thiếu lực|không kém", re.I)
RE_KHONG_KEM = re.compile(r"không kém|non-?inferior", re.I)
RE_KHONG_DAT = re.compile(r"(không|chưa) (đạt|chứng minh)[^.;]{0,25}không kém", re.I)
KHONG_CO_SO_SANH = frozenset(("không áp dụng", "không có", "không so sánh", "n/a", "na", "không", "không có nhóm so sánh", "không có nhóm chứng"))
RE_KHONG_SO_SANH = re.compile(r"^(?:\([^()—]*— ?)?không (?:có )?(?:nhóm )?(?:so sánh|chứng)\)?$|^không nêu\b", re.I)      # «(ca bệnh — không có nhóm so sánh)»
DONG_TU_KET_CUC = ("tránh", "giảm", "phát hiện", "chẩn đoán", "dự phòng", "ngăn", "đạt", "cải thiện", "theo dõi", "chọn", "kiểm soát",
                   "nhận diện", "xác định", "loại trừ", "phòng", "duy trì", "tăng", "hạn chế", "bảo tồn", "làm", "rút ngắn", "kéo dài",
                   "phân biệt", "phân tầng", "nhận biết", "quyết định", "hướng dẫn", "tìm", "đánh giá", "lui", "không")
TEN_RIENG = frozenset("Cochrane Parkinson Alzheimer Crohn Helicobacter Bethesda Việt Nhật Hàn Trung Anh Pháp Mỹ Đức Wells Alvarado Rome "
                      "Beers Graves Hashimoto Sjögren Lynch Barrett Bell Dix Epley Charcot Holter Doppler Child Barthel Morse Tinetti "
                      "Berlin Epworth Mediterranean Địa Tai-chi Yoga Marfan Duke Framingham Bosniak Fleischner Tokyo Đông Tây".split())


@dataclass(frozen=True)
class DienGiai:
    nhom: str                    # khoá của NHOM
    cau_hoi: str
    doi_tuong: str
    ket_luan: str                # tiêu đề mục: câu kết quả do người soạn dashboard viết ("" khi câu hỏi đã dùng chính nó)
    da_biet: str                 # số liệu của nguồn
    khac: tuple                  # (("Chứng cứ khác để so", chữ), …)
    vi_sao: tuple
    xu_tri: str
    doi_khi: str
    chi_tom_tat: bool            # nguồn mới đọc ở mức tóm tắt


# ───────────────────────────── chữ ─────────────────────────────
def _gon(s) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s if s is not None else ""))).strip()


def thuong_dau(s: str) -> str:
    """Hạ chữ đầu khi ghép vào giữa câu; giữ chữ viết tắt (COPD, IDegAsp) và tên riêng."""
    t = _gon(s)
    m = re.match(r"[^\W\d_]+", t)
    if not m:
        return t
    w = m.group(0)
    if w in TEN_RIENG or (len(w) > 1 and w[1:] != w[1:].lower()) or (len(w) == 1 and t[1:2] in ".-*0123456789"):
        return t
    return w[0].lower() + t[1:]


def hoa_dau(s: str) -> str:
    t = _gon(s)
    return t[:1].upper() + t[1:]


def cham(s: str) -> str:
    """Kết câu bằng dấu chấm (giữ dấu kết sẵn có)."""
    t = _gon(s).rstrip(" ;,·—–-")
    return t if (not t or t[-1] in ".!?…:" or t.endswith((".»", ".)"))) else t + "."


def _tach(t: str, *ds: str) -> list:
    """Tách ở các chuỗi `ds` nằm NGOÀI ngoặc và ngoặc kép; giữ nguyên chữ của từng vế."""
    ra, bd, sau, i = [], 0, 0, 0
    while i < len(t):
        c = t[i]
        if c in "([{«“":
            sau += 1
        elif c in ")]}»”":
            sau = max(0, sau - 1)
        elif sau == 0:
            for d in ds:
                if t.startswith(d, i):
                    if t[bd:i].strip():
                        ra.append(t[bd:i].strip())
                    i += len(d) - 1
                    bd = i + 1
                    break
        i += 1
    if t[bd:].strip():
        ra.append(t[bd:].strip())
    return ra


RE_VIET_TAT = re.compile(r"(?:\b(?:vd|tr|cs|vs|al|et|ths|ts|pgs|gs|bs|st|no|fig|approx|adj|incl|e\.g|i\.e)|\b[A-ZĐ])\.$", re.I)


def tach_cau(s) -> list:
    t = _gon(s)
    ra, bd, sau = [], 0, 0
    for i, c in enumerate(t):
        if c in "([{":
            sau += 1
        elif c in ")]}":
            sau = max(0, sau - 1)
        elif c in ".!?" and sau == 0 and t[i + 1:i + 2] == " ":
            k = t[i + 2:i + 3]
            if (k.isupper() or k.isdigit() or k in "«(\"“⚡") and not RE_VIET_TAT.search(t[bd:i + 1]):
                ra.append(t[bd:i + 1].strip())
                bd = i + 2
    if t[bd:].strip():
        ra.append(t[bd:].strip())
    return ra


def _so(x) -> float | None:
    try:
        return float(str(x).replace(",", ".").replace("−", "-").strip())
    except (TypeError, ValueError):
        return None


def viet_so(x: float) -> str:
    t = ("%.3f" % x).rstrip("0").rstrip(".") if abs(x) < 10 else ("%.1f" % x).rstrip("0").rstrip(".")
    return t.replace(".", ",").replace("-", "−")


def _dang_so(x: float) -> list:
    """Các cách một con số có thể được viết trong chữ dashboard («0,9», «0,90», «−0,9»)."""
    ra = set()
    for d in (0, 1, 2, 3):
        s = "%.*f" % (d, abs(x))
        if abs(float(s) - abs(x)) < 1e-9:
            ra.update((s, s.replace(".", ",")))
    return sorted(ra, key=len, reverse=True)


# ───────────────────────────── câu hỏi ─────────────────────────────
def _bo_cuoi(s) -> str:
    return _gon(s).rstrip(" .;:?")


def _o_pico(s) -> str:
    """Một ô PICO để ghép vào giữa câu hỏi: dấu chấm phẩy ⇒ dấu phẩy (một câu hỏi không mang hai vế rời)."""
    return re.sub(r"\s*;\s*", ", ", _bo_cuoi(s))


def cau_hoi(pico: dict, tieu_de: str, khung: str = "") -> str:
    """Câu hỏi lâm sàng ghép từ PICO nguyên văn, đứng một mình vẫn hiểu: người bệnh nào, so cái gì với cái gì, về kết cục nào. Thiếu can thiệp ⇒
    dùng tiêu đề mục. Trước 26/12/2026 câu bỏ mất người bệnh («Phơi nhiễm thuốc so với không phơi nhiễm ảnh hưởng thế nào tới zona?»), bác sĩ:
    «Đọc thật sự không thể hiểu nổi»."""
    p, i, c, o = (_o_pico(pico.get(k) or "") for k in ("P", "I", "C", "O"))
    kh = _gon(khung).upper()
    if c.lower() in KHONG_CO_SO_SANH or RE_KHONG_SO_SANH.match(c):
        c = ""
    if not i:
        return hoa_dau(_bo_cuoi(tieu_de)) + ": áp dụng được đến đâu?"
    i = re.sub(r"^phơi nhiễm: ", "", i, flags=re.I)
    voi = "Với %s: " % thuong_dau(p) if p else ""
    i = thuong_dau(i) if p else hoa_dau(i)
    ss = " so với %s" % thuong_dau(c) if c else ""
    dau = thuong_dau(o)
    mo_hinh = re.search(r"mô hình|thang (điểm|đo)|công cụ|score|thuật toán|bộ câu hỏi", i, re.I)
    if "PIRT" in kh or "CHẨN ĐOÁN" in kh or (mo_hinh and re.search(r"AUC|C-index|phân biệt|độ nhạy|độ đặc hiệu|chính xác", o, re.I)):
        return "%s%s%s chính xác và hữu ích đến đâu%s?" % (voi, i, (" (đối chiếu với %s)" % thuong_dau(c)) if c else "", (", xét về %s" % dau) if o else "")
    if not o:
        return hoa_dau("%scó nên áp dụng %s%s không?" % (voi, thuong_dau(i), ss))
    if "PROGRESS" in kh:
        return "%s%s%s báo trước điều gì về %s?" % (voi, i, ss, dau)
    if "PECO" in kh:
        return "%s%s%s có làm thay đổi nguy cơ %s không?" % (voi, i, ss, re.sub(r"^nguy cơ ", "", dau))
    if dau.startswith(DONG_TU_KET_CUC):
        return "%s%s%s có giúp %s không?" % (voi, i, ss, dau)
    if c:
        return "%s%s%s thì %s khác nhau thế nào?" % (voi, i, ss, dau)
    return "%s%s ảnh hưởng thế nào tới %s?" % (voi, i, dau)


# ───────────────────────────── đọc khoảng tin cậy ─────────────────────────────
def la_ty_so(effect: dict) -> bool:
    do = str(effect.get("measure") or "")
    if RE_KHONG_DOC.search(do) or str(effect.get("scale") or "").lower() == "difference":
        return False
    if re.search(r"\b(S?MD|WMD|RD|ARD|ETD)\b|chênh lệch|^chênh|hiệu số|δ|β|hedges", do, re.I):
        return False
    return bool(RE_TY_SO.search(do)) or str(effect.get("scale") or "").lower() == "ratio"


def la_chenh(effect: dict) -> bool:
    do = str(effect.get("measure") or "")
    if RE_KHONG_DOC.search(do) or la_ty_so(effect):
        return False
    return str(effect.get("scale") or "").lower() == "difference" or bool(
        re.search(r"\b(S?MD|WMD|RD|ARD|ETD)\b|chênh|hiệu số|δ|β|hedges", do, re.I))


def _pt(x: float) -> str:
    """Tỷ số → lời: 0,66 ⇒ «thấp hơn 34%»; 1,43 ⇒ «cao hơn 43%»; từ 2 trở lên ⇒ «gấp 2,3 lần»."""
    if x >= 2:
        return "gấp %s lần" % viet_so(round(x, 1))
    d = round(abs(x - 1) * 100)
    if d == 0:
        return "không khác"
    return ("cao hơn %d%%" if x > 1 else "thấp hơn %d%%") % d


def _loi_ty_so(lo: float, hi: float) -> str:
    """Lời đọc khoảng tin cậy CẮT QUA 1 của một tỷ số."""
    xa_thap, xa_cao = lo < NGUONG_THAP, hi > NGUONG_CAO
    if xa_thap and xa_cao:
        return "chưa loại trừ được khác biệt đáng kể theo cả hai chiều"
    if xa_thap:
        return "có thể giảm đáng kể, nhưng cũng có thể không khác gì"
    if xa_cao:
        return "có thể không khác gì, nhưng chưa loại trừ được mức tăng đáng kể"
    return "khoảng hẹp quanh mốc không khác biệt, nên nếu có khác biệt thì cũng nhỏ"


def khoang(effect, chu: str = "") -> tuple | None:
    """(tên số đo, hiệu số, lo, hi, là tỷ số?) của khoảng tin cậy CẮT QUA mốc không khác biệt: đọc trường `effect` trước; không khai
    thì đọc hiệu số ĐẦU TIÊN cắt mốc trong chữ đã chọn. None = không có, hoặc số đo không đọc theo mốc này."""
    if isinstance(effect, dict):
        lo, hi, x = (_so(effect.get(k)) for k in ("lo", "hi", "hr"))
        if lo is not None and hi is not None and lo <= hi:
            ten = RE_TY_SO.search(str(effect.get("measure") or ""))
            if la_ty_so(effect):
                return (_gon(ten.group(0)) if ten else "tỷ số", x, lo, hi, True) if 0 < lo < 1 < hi else None
            if la_chenh(effect):
                return ("Mức chênh", x, lo, hi, False) if lo < 0 < hi else None
            return None
    for m in RE_HIEU_SO_CHU.finditer(chu or ""):
        x, lo, hi = (_so(m.group(k)) for k in (2, 3, 4))
        if 0 < lo < 1 < hi:
            return m.group(1), x, lo, hi, True
    return None


def doc_khoang(effect, chu: str = "", khong_kem: bool = False) -> str:
    """Lời đọc khoảng tin cậy 95% chưa vượt khỏi mốc không khác biệt; "" khi không có gì để đọc."""
    k = khoang(effect, chu)
    if k is None:
        return ""
    ten, x, lo, hi, ty_so = k
    dau = "%s%s (khoảng tin cậy 95%% %s đến %s)" % (ten[:1].upper() + ten[1:], (" " + viet_so(x)) if x is not None else "", viet_so(lo), viet_so(hi))
    if not ty_so:
        return dau + " gồm cả 0: chưa chứng minh được có khác biệt"
    if khong_kem:
        return "%s: đủ để nói không kém theo ngưỡng của thử nghiệm, chưa đủ để nói tốt hơn" % dau
    return "%s nghĩa là từ %s đến %s: %s" % (dau, _pt(lo), _pt(hi), _loi_ty_so(lo, hi))


# ───────────────────────────── đã biết gì ─────────────────────────────
def bo_loi_kho(t: str) -> str:
    """Bỏ lời dẫn về cách đọc («đọc toàn văn 08/12/2026»). Ngoặc chỉ có mỗi lời đó thì bỏ cả ngoặc: «BSR 2025 (đọc toàn văn): …» từng thành
    «BSR 2025 (): …» (đo 25/12/2026: 33 chỗ trong vault)."""
    return re.sub(r"\s*\(\s*\)", "", RE_KHO.sub("", t))


def _bo_dan(t: str) -> str:
    t = _gon(t)
    truoc = None
    while truoc != t:
        truoc = t
        t = RE_LOI_DAN.sub("", t, count=1)
    return hoa_dau(re.sub(r"\s+([;,.)])", r"\1", bo_loi_kho(t)))


def tach_dat_canh(effect_text) -> tuple:
    """(phần chính, [(nhãn, chữ)]) — các đoạn «ĐẶT CẠNH/CỦNG CỐ/BỔ SUNG — …» là nghiên cứu KHÁC nguồn của mục nên để dòng riêng."""
    t = _gon(effect_text)
    cho = list(RE_DAT_CANH.finditer(t))
    if not cho:
        return _bo_dan(t), []
    ra = []
    for j, m in enumerate(cho):
        cuoi = cho[j + 1].start() if j + 1 < len(cho) else len(t)
        than = _bo_dan(t[m.end():cuoi].strip(" ·|"))
        ngoac = m["cu_ngoac"] or m["moi_ngoac"]
        if ngoac:
            than = "(%s) %s" % (_gon(ngoac), than)
        if than:
            ra.append((NHAN_DAT_CANH[m["cu"] or m["moi"]], than))
    return _bo_dan(t[:cho[0].start()].strip(" ·|")), ra


def chon_ve(chu: str, effect=None, tran: int = TRAN_DA_BIET) -> str:
    """Chọn các vế TRỌN Ý nói đúng kết quả chính: vế chứa con số của `effect` trước, rồi vế có số liệu, rồi vế đầu. Giữ thứ tự gốc."""
    ve = [v for c in tach_cau(chu) for v in _tach(c, "; ", " · ")]
    ve = [v for v in ve if not RE_NOI_BO.search(v) or RE_THONG_KE.search(v)]
    # Vế ngắn chỉ nhắc lại con số vế trước đã nêu («HR 0,88 (KTC 95% 0,72–1,08)») ⇒ bỏ.
    sach: list = []
    for v in ve:
        s = set(re.findall(r"\d+(?:[.,]\d+)?", v))
        if not (len(v) < 70 and s and any(s <= set(re.findall(r"\d+(?:[.,]\d+)?", y)) for y in sach)):
            sach.append(v)
    ve = sach
    if not ve:
        return ""
    so = [x for x in (_so((effect or {}).get(k)) for k in ("hr", "lo", "hi")) if x is not None] if isinstance(effect, dict) else []

    def diem(j: int) -> float:
        v = ve[j]
        d = 6.0 if so and all(any(re.search(r"(?<![\d,.])%s(?!\d)" % re.escape(s), v) for s in _dang_so(x)) for x in so) else 0.0
        d += 2.0 if RE_THONG_KE.search(v) else 0.0
        d += 1.5 if j == 0 else 0.0
        d -= 2.5 if len(re.findall(r"\b(the|of|and|with|for|we|in)\b", v)) >= 3 else 0.0
        return d - j * 0.05
    chon, dai = set(), 0
    for j in sorted(range(len(ve)), key=lambda j: -diem(j)):
        if chon and dai + len(ve[j]) > tran:
            continue
        chon.add(j)
        dai += len(ve[j])
        if dai >= tran * 0.75:
            break
    return noi_ve([ve[j] for j in sorted(chon)])


def noi_ve(ve: list) -> str:
    """Nối các vế: vế sau viết hoa ⇒ câu mới; viết thường ⇒ dấu chấm phẩy."""
    ra = ""
    for v in ve:
        v = v.rstrip(" .;")
        ra = hoa_dau(v) if not ra else ra + ("; " if v[:1].islower() else ". ") + v
    return ra


RE_VIEC = re.compile(r"\b(dùng|chọn|khởi trị|khởi|ngừng|nên|ưu tiên|tránh|cân nhắc|hẹn|theo dõi|đề nghị|hỏi|đo|xét nghiệm|chuyển|giữ|kê|giảm liều|"
                     r"tầm soát|sàng lọc|trao đổi|đọc|đối chiếu|đổi thực hành|áp dụng|chỉ định|đánh giá|nhắc|tư vấn|coi|chú ý|lưu ý|không thay|chưa)\b", re.I)


def tach_hanh_dong(action, khung: str = "") -> tuple:
    """(kết quả nằm trong `action`, phần xử trí). Mục tiên lượng hay ghi số liệu vào `action`: câu mang số liệu thống kê (hoặc, với
    khung tiên lượng/phơi nhiễm, câu chỉ mô tả kết quả) thuộc về «đã biết»; câu còn lại mới là xử trí."""
    so, lam = [], []
    tien_luong = bool(re.search(r"PROGRESS|PECO", _gon(khung), re.I))
    for c in tach_cau(_gon(action)):
        co_so = bool(re.search(r"KTC|khoảng tin cậy|95% ?CI|(?<![A-Za-z])a?(?:HR|RR|OR|IRR|MD|SMD|ETD|AUC)(?![A-Za-z])|C-index", c))
        co_viec = bool(RE_VIEC.search(re.split(r"[:;—]", c)[0][:90]))
        (so if (co_so or tien_luong) and not co_viec else lam).append(c)
    return " ".join(so), " ".join(lam)


# ───────────────────────────── vì sao, xử trí, điều gì sẽ đổi ─────────────────────────────
def ho_thiet_ke(thiet_ke: str) -> str:
    d = _gon(thiet_ke).lower()
    for ho, tt in (("quan_ly", ("nhãn thuốc", "cơ quan quản lý", "regulatory", "fda", "ema", "prac", "thông báo")),
                   ("gop", ("meta", "tổng quan hệ thống", "systematic", "phân tích gộp", "network", "umbrella", "tổng quan cochrane")),
                   ("rct", ("rct", "thử nghiệm", "trial", "phân tích hậu kiểm")),
                   ("huong_dan", ("guideline", "hướng dẫn", "khuyến cáo")),
                   ("dong_thuan", ("consensus", "đồng thuận")),
                   ("quan_sat", ("cohort", "đoàn hệ", "quan sát", "bệnh–chứng", "bệnh-chứng", "case", "cắt ngang", "registry", "sổ bộ", "chuỗi ca",
                                 "chẩn đoán", "mô hình", "diagnostic"))):
        if d.startswith(tt):
            return ho
    return "quan_sat" if re.search(r"quan sát|đoàn hệ|cohort|hồi cứu|observational", d) else "khac"


CAU_THIET_KE = {
    "quan_sat": "Số liệu quan sát: khác biệt có thể do các yếu tố đi kèm, không hẳn do chính yếu tố đang xét",
    "rct": "Mới dựa trên một thử nghiệm",
    "dong_thuan": "Dựa trên ý kiến thống nhất của chuyên gia, chưa có thử nghiệm so sánh trực tiếp",
    "huong_dan": "Phần đã đọc của hướng dẫn không ghi độ chắc chắn của khuyến cáo này",
    "gop": "Phân tích gộp này không kèm đánh giá độ chắc chắn của từng kết cục",
    "quan_ly": "Cơ quan quản lý chưa ra kết luận cuối",
    "khac": "Nguồn không đánh giá độ chắc chắn của kết quả",
}


def _ve_ly_do(v: str) -> str:
    """Chuẩn một vế lý do: bỏ ngoặc bao cả vế, bỏ vế chỉ nói mức chứng cứ (mức đã có dòng riêng). "" ⇒ không dùng."""
    v = v.strip(" .,;—–")
    while len(v) > 2 and v[0] == "(" and v[-1] == ")" and v.count("(") == 1:
        v = v[1:-1].strip(" .,;—–")
    if len(RE_CHI_MUC_DO.sub("", v)) < 12 or v.count("(") != v.count(")"):
        return ""
    return v


def moi_doc_tom_tat(it: dict) -> bool:
    """Mục mới được đọc ở mức tóm tắt? Tệp toàn văn đã đọc (`critical_appraisal.tep_da_doc`) là bằng chứng mạnh hơn chữ «chỉ đọc tóm tắt» còn sót
    từ lượt soạn trước (đo 22/12/2026: 60/1.093 mục mang chữ cũ dù đã thẩm định trên toàn văn)."""
    ca = it.get("critical_appraisal")
    if isinstance(ca, dict) and _gon(ca.get("tep_da_doc")):
        return False
    return (bool(RE_CHI_TOM_TAT.search(" ".join(_gon(it.get(k)) for k in ("gradeSource", "flag"))))
            or str(it.get("appraisalCompleteness") or "").lower() == "partial")


def noi_han_che(v: str) -> bool:
    """Vế `v` có nói một hạn chế của chứng cứ không (không tính cụm nói điểm mạnh, không tính chữ nội bộ của hệ)."""
    if RE_NOI_BO.search(v) or re.match(r"(đặt cạnh|củng cố|bổ sung|thêm nguồn)", v, re.I):
        return False
    return bool(RE_LY_DO.search(RE_DIEM_MANH.sub(" ", v)) or RE_IT_BAI_TOT.search(v))


def ly_do(m, it: dict, da_biet: str = "") -> tuple:
    """Vì sao chưa chắc: (1) khoảng tin cậy; (2) hạn chế nguồn/người thẩm định đã nêu; (3) độ chắc chắn thấp; (4) thiết kế, chỉ khi ba ý
    trên trống."""
    ra, da = [], []

    def them(x: str) -> None:
        x = cham(hoa_dau(x))
        k = re.sub(r"\W+", " ", x.lower()).strip()
        if k and not any(k in y or y in k for y in da):
            da.append(k)
            ra.append(x)
    dk = doc_khoang(it.get("effect"), da_biet, khong_kem(m))
    if dk:
        them(dk)
    for tr in ("flag", "gradeSource"):
        for c in tach_cau(bo_loi_kho(_gon(it.get(tr)))):
            for v in _tach(c, "; ", " · ", " | "):
                v = _ve_ly_do(v)
                if len(ra) >= TRAN_LY_DO:
                    break
                if 8 <= len(v) <= 330 and noi_han_che(v):
                    them(v)
    if m.grade in YEU and len(ra) < TRAN_LY_DO and not any("thấp" in y or "low" in y for y in da):
        them("Độ chắc chắn %s: kết quả thật có thể khác nhiều so với con số trên" % DO_CHAC[m.grade].lower())
    ho = ho_thiet_ke(m.thiet_ke)
    tk = _gon(m.thiet_ke).lower()
    if ho == "gop" and re.search(r"quan sát|đoàn hệ|cohort|không ngẫu nhiên", tk):
        ho = "quan_sat"
    if not ra or (ho == "quan_sat" and len(ra) < TRAN_LY_DO and not any(re.search(r"quan sát|nhiễu", y) for y in da)):
        them(CAU_THIET_KE[ho])
    return tuple(ra)


def khong_kem(m) -> bool:
    td = _gon(m.tieu_de)
    return bool(RE_KHONG_KEM.search(td)) and not RE_KHONG_DAT.search(td)


def nhom(m, it: dict, la_theo_doi: bool = False, chu: str = "") -> str:
    """Nhóm theo quyết định (KHÔNG đổi quyết định): đọc `decision`, sổ rút bài và tiêu đề do người soạn dashboard viết."""
    if m.rut:
        return "rut"
    if la_theo_doi:
        return "cho_quan_ly"
    if m.dec == "apply":
        return "dang_lam"
    if m.dec == "consider":
        return "can_nhac"
    td = _gon(m.tieu_de)
    if RE_CHUA_CHAC_TIEU_DE.search(td) or not RE_PHU_DINH_TIEU_DE.search(td):
        return "chua_doi"
    k = khoang(it.get("effect"), chu)
    # Không chứng minh được khác biệt KHÔNG đồng nghĩa với chứng minh không có khác biệt: khoảng tin cậy còn chứa mức thay đổi
    # đáng kể thì câu hỏi vẫn mở, trừ khi tiêu đề nói thẳng là có hại hoặc đừng dùng.
    if k and k[4] and (k[2] < NGUONG_THAP or k[3] > NGUONG_CAO) and not RE_HAI_TIEU_DE.search(td):
        return "chua_doi"
    return "khong_loi"


CAU_QUYET_DINH = {
    "rut": "Không dựa vào nguồn này cho tới khi đọc lại.",
    "dang_lam": "Áp dụng theo khuyến cáo và theo dõi đáp ứng.",
    "can_nhac": "Cân nhắc cho từng người bệnh, chưa dùng thường quy.",
    "khong_loi": "Không làm.",
    "chua_doi": "Giữ cách làm hiện nay; chưa dùng kết quả này để đổi xử trí.",
    "cho_quan_ly": "Giữ cách làm hiện nay cho tới khi có bản chính thức.",
}


def dieu_lam_doi(m, it: dict, nh: str) -> str:
    """Loại chứng cứ còn thiếu, suy từ thiết kế của nguồn và loại câu hỏi."""
    kh = _gon(it.get("frame")).upper()
    p = dict(m.pico)
    i, c = _bo_cuoi(p.get("I") or ""), _bo_cuoi(p.get("C") or "")
    cap = "%s với %s" % (thuong_dau(i), thuong_dau(c)) if i and c and len(i) + len(c) <= 110 else ""
    if nh == "rut":
        return "có bản thay thế của chính nguồn, hoặc nghiên cứu khác trả lời cùng câu hỏi."
    if nh == "cho_quan_ly":
        return "bản chính thức được công bố."
    if "PIRT" in kh or "CHẨN ĐOÁN" in kh:
        return "có nghiên cứu độ chính xác trên đúng nhóm người bệnh ngoại trú, và cho thấy kết quả xét nghiệm làm đổi xử trí."
    if "PROGRESS" in kh:
        return "kết quả lặp lại ở nhóm người bệnh khác, và có nghiên cứu cho thấy xử trí dựa vào yếu tố này giúp người bệnh tốt hơn."
    if "PECO" in kh:
        return "có đoàn hệ lớn kiểm soát nhiễu tốt hơn, hoặc số liệu an toàn từ thử nghiệm ngẫu nhiên."
    if nh == "khong_loi":
        return "có thử nghiệm mới, lớn hơn, cho kết quả ngược lại."
    ho = ho_thiet_ke(m.thiet_ke)
    if ho in ("quan_sat", "dong_thuan", "khac"):
        return "có thử nghiệm ngẫu nhiên so sánh trực tiếp%s." % ((" " + cap) if cap else " trên kết cục quan trọng với người bệnh")
    if ho == "huong_dan":
        return "có thử nghiệm trực tiếp%s, hoặc hướng dẫn cập nhật với độ chắc chắn cao hơn." % ((" so sánh " + cap) if cap else " cho câu hỏi này")
    if khoang(it.get("effect")):
        return "có thử nghiệm lớn hơn hoặc phân tích gộp mới thu hẹp khoảng tin cậy, nằm hẳn về một phía."
    return "có thử nghiệm lớn, ít nguy cơ sai lệch hơn, đo kết cục quan trọng với người bệnh."


def dien_giai(m, it: dict, la_theo_doi: bool = False) -> DienGiai:
    """`m`: MucVao của `obsidian_khoang_trong`; `it`: mục dashboard nguyên bản."""
    p = dict(m.pico)
    chinh, khac = tach_dat_canh(it.get("effectText"))
    so, lam = tach_hanh_dong(it.get("action"), str(it.get("frame") or ""))
    biet = chon_ve(chinh, it.get("effect"))
    if not biet and so:
        biet = chon_ve(so, it.get("effect"))
    elif so and biet:
        lam = _gon(it.get("action"))          # đã có số liệu riêng ⇒ giữ hành động nguyên vẹn
    if not biet and re.search(r"\d", m.hieu_so or "") and not RE_DAT_CANH.match(m.hieu_so) and not m.hieu_so.endswith("…"):
        biet = m.hieu_so
    nh = nhom(m, it, la_theo_doi, biet)
    return DienGiai(
        nhom=nh, cau_hoi=cau_hoi(p, m.tieu_de, str(it.get("frame") or "")), doi_tuong=_bo_cuoi(p.get("P") or ""),
        ket_luan=cham(hoa_dau(m.tieu_de)) if _bo_cuoi(p.get("I") or "") else "", da_biet=cham(hoa_dau(biet)),
        khac=tuple((nhan, cham(chon_ve(t, None, 300) or t)) for nhan, t in khac), vi_sao=ly_do(m, it, biet),
        xu_tri=cham(lam) if lam else CAU_QUYET_DINH[nh], doi_khi=dieu_lam_doi(m, it, nh),
        chi_tom_tat=moi_doc_tom_tat(it))


# ───────────────────────────── trình bày Markdown (Obsidian) ─────────────────────────────
RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")
RE_MA_MUC = re.compile(r"(?<![\w#^|-])ITEM-\d+[A-Za-z]?\b(?!\]\])")
# Loại khung theo nhóm: màu nói mức hành động, chữ vẫn nói đủ (không dựa vào màu để hiểu).
KHUNG = {"rut": "warning", "dang_lam": "tip", "can_nhac": "question", "khong_loi": "failure", "chua_doi": "info", "cho_quan_ly": "quote"}
NHOM_GAP = ("khong_loi", "chua_doi", "cho_quan_ly")      # nhóm thu gọn khi danh sách dài (không đổi xử trí hôm nay)
GAP_KHI = 8                                              # trên 8 chỗ chưa chắc ⇒ thu gọn các nhóm trên
GOM_DOI_KHI = 3                                          # câu «điều sẽ làm đổi» trùng từ 3 mục trở lên ⇒ nói một lần ở cuối nhóm


def neo_muc(ma: str) -> str:
    """Mã khối (block id) của một khuyến cáo trong ghi chú chủ đề: «ITEM-09» ⇒ «item-09» (Obsidian chỉ nhận chữ La-tinh, số, gạch)."""
    return re.sub(r"[^a-z0-9-]+", "-", unicodedata.normalize("NFKD", str(ma or "")).lower()).strip("-")


def lien_muc(ma: str, slug: str = "", bang: bool = False) -> str:
    """Liên kết tới đúng khuyến cáo. `slug` rỗng ⇒ cùng trang. `bang` ⇒ thoát «|» để đặt trong ô bảng."""
    return "[[%s#^%s%s|%s]]" % (slug, neo_muc(ma), "\\" if bang else "", ma)


def md(s, co: frozenset = frozenset(), slug: str = "", bang: bool = False) -> str:
    """Chữ dashboard → Markdown một dòng: thoát «|», «*» đơn; mã khuyến cáo CÓ trong chủ đề ⇒ bấm được."""
    t = RE_SAO_DON.sub(r"\\*", _gon(s).replace("|", "\\|"))
    return RE_MA_MUC.sub(lambda m: lien_muc(m.group(0), slug, bang) if m.group(0) in co else m.group(0), t)


def nhan_vi_sao(nh: str) -> str:
    return NHAN_VI_SAO.get(nh, "Vì sao chưa chắc")


def khoi(d: DienGiai, chan: str, co: frozenset, gap: bool = False, kem_doi_khi: bool = True) -> list:
    """Một chỗ chưa chắc = một khung: câu hỏi ở tiêu đề, bên trong là chuỗi lập luận. `chan` = dòng nguồn (bên gọi dựng)."""
    L = ["> [!%s]%s %s" % (KHUNG[d.nhom], "-" if gap else "+", md(d.cau_hoi))]
    if d.doi_tuong and d.doi_tuong.lower() not in d.cau_hoi.lower():
        L.append("> - **Người bệnh:** %s" % md(cham(hoa_dau(d.doi_tuong)), co))
    biet = " ".join(x for x in (d.ket_luan, d.da_biet) if x)
    if biet:
        L.append("> - **Đã biết:** %s" % md(biet, co))
    L += ["> - **%s:** %s" % (nhan, md(t, co)) for nhan, t in d.khac]
    if d.vi_sao:
        L.append("> - **%s:** %s" % (nhan_vi_sao(d.nhom), md(" ".join(d.vi_sao), co)))
    L.append("> - **Lúc này nên:** %s" % md(d.xu_tri, co))
    if kem_doi_khi:
        L.append("> - **Quyết định sẽ đổi khi:** %s" % md(d.doi_khi, co))
    return L + ["> - *%s*" % chan, ""]


def o_da_biet(d: DienGiai) -> str:
    """Ô «Đã biết» của bảng: câu kết quả do người soạn viết; không có thì số liệu."""
    return d.ket_luan or d.da_biet or "—"


def o_xu_tri(d: DienGiai, tran: int = 240) -> str:
    """Ô «Xử trí lúc này»: các vế trọn ý, không cắt giữa câu."""
    ve = tach_cau(d.xu_tri)
    ra = ""
    for v in ve:
        if ra and len(ra) + len(v) > tran:
            break
        ra = (ra + " " + v).strip()
    return ra or d.xu_tri


HANG_BANG = ("Câu hỏi lâm sàng", "Đã biết", "Vì sao chưa chắc", "Xử trí lúc này")


def o_bang(d: DienGiai) -> tuple:
    """Bốn ý của mọi câu hỏi chưa chắc (trang chuyên khoa, trang tổng, trang đề xuất) — cùng một cách nói ở mọi nơi."""
    cot3 = d.vi_sao[0] if d.vi_sao else "—"
    if d.nhom == "khong_loi":
        cot3 = "Đã nghiên cứu, không thấy lợi ích hoặc có hại. " + cot3
    return md(d.cau_hoi), md(o_da_biet(d)), md(cot3), md(o_xu_tri(d))


def the_cau_hoi(d: DienGiai, chan: str, so: int | None = None) -> list:
    """Một câu hỏi chưa chắc thành một THẺ (23/12/2026, bác sĩ gửi ảnh bảng bảy cột không đọc được): câu hỏi đứng trước, rồi đã biết gì, vì sao
    chưa chắc, lúc này xử trí ra sao; `chan` = dòng cuối (chủ đề, nguồn). Bốn ý này là lập luận đọc từ trên xuống, không phải số liệu để so cột."""
    o = o_bang(d)
    return TBO.the(o[0], [*zip(HANG_BANG[1:], o[1:]), ("", chan)], so=so)


CACH_DOC = ("*Cách đọc khoảng tin cậy: kết quả thật nhiều khả năng nằm trong khoảng đó. Khoảng còn chứa mức «không khác» thì chưa kết luận "
            "được là có khác biệt; khoảng còn rộng quá 25%% về một phía thì cũng chưa loại trừ được khác biệt đáng kể (mốc gợi ý của GRADE, "
            "PMID %s).*" % PMID_NGUONG)


def trinh_bay(ds: list, co: frozenset) -> list:
    """`ds` = [(DienGiai, dòng nguồn, mã mục)] → các khung xếp theo nhóm quyết định, mỗi nhóm có một câu nói phải hiểu nhóm đó thế nào."""
    theo: dict = {}
    for x in ds:
        theo.setdefault(x[0].nhom, []).append(x)
    L = []
    for nh, (ten, giai) in NHOM.items():
        muc = theo.get(nh)
        if not muc:
            continue
        L += ["**%s (%d).** %s" % (ten, len(muc), giai), ""]
        dem: dict = {}
        for d, _, ma in muc:
            dem.setdefault(d.doi_khi, []).append(ma)
        for d, chan, _ in muc:
            L += khoi(d, chan, co, gap=len(ds) > GAP_KHI and nh in NHOM_GAP, kem_doi_khi=len(dem[d.doi_khi]) < GOM_DOI_KHI)
        for cau, mas in dem.items():
            if len(mas) >= GOM_DOI_KHI:
                L += ["**Quyết định sẽ đổi khi** (%s): %s" % (", ".join(lien_muc(m) if m in co else m for m in mas), md(cau, co)), ""]
    if any(re.search(r"khoảng tin cậy 95%", " ".join(d.vi_sao)) for d, *_ in ds):
        L += [CACH_DOC, ""]
    return L


# ───────────────────────────── độ mạnh của khuyến cáo nên áp dụng ─────────────────────────────
TEN_NGUON = {"quan_ly": "nhãn thuốc hoặc thông báo của cơ quan quản lý", "gop": "tổng quan hệ thống hoặc phân tích gộp",
             "rct": "thử nghiệm ngẫu nhiên", "huong_dan": "hướng dẫn thực hành", "dong_thuan": "đồng thuận chuyên gia",
             "quan_sat": "nghiên cứu quan sát", "khac": "loại nguồn khác"}
THU_TU_NGUON = ("huong_dan", "quan_ly", "gop", "rct", "quan_sat", "dong_thuan", "khac")
CO_SO = {"contraindication": "chống chỉ định", "drug-label": "nhãn thuốc đã được phê duyệt",
         "official-classification": "phân loại hoặc tiêu chuẩn chính thức", "guideline-strong-rec": "khuyến cáo mạnh",
         "guideline-explicit-criteria": "bộ tiêu chí tường minh"}
RE_TUYET_DOI = re.compile(r"\bNNT|\bNNH|\bARR\b|\bRD\b|/ ?1[.,]?000|trên 1[.,]?000|/ ?100\b|trên 100\b|điểm phần trăm|điểm %|\d%[^.;]{0,40}so với[^.;]{0,25}\d%", re.I)


def do_manh(it: dict) -> str:
    """«Chứng cứ đứng sau» một khuyến cáo, bằng lời: loại nguồn + mức chắc chắn (GRADE) hoặc cơ sở chuẩn mực. Không suy mức khi nguồn không ghi."""
    ho = ho_thiet_ke(str(it.get("design") or ""))
    gr, cs = str(it.get("gradeLevel") or ""), CO_SO.get(str(it.get("normativeBasis") or ""), "")
    ve = [hoa_dau(TEN_NGUON[ho])]
    if cs and not (ho == "quan_ly" and cs.startswith("nhãn")):
        ve.append(cs)
    if gr in DO_CHAC:
        ve.append("độ chắc chắn %s" % DO_CHAC[gr].lower())
    elif not cs:
        ve.append("nguồn không ghi độ chắc chắn")
    return "; ".join(ve)


CHUA_CO_SO = "Hồ sơ chưa có con số."


def cau_hieu_so(ef: dict) -> str:
    """Tỷ số có cấu trúc của mục thành một câu: đo kết cục nào, bao nhiêu, khoảng tin cậy, đọc thế nào. Khoảng còn chứa 1 thì KHÔNG nói
    «thấp hơn 5%»: nói thẳng là chưa chứng minh được khác biệt (25/12/2026). Không đủ số hoặc không phải tỷ số ⇒ ""."""
    x, lo, hi = (_so(ef.get(k)) for k in ("hr", "lo", "hi"))
    if x is None or lo is None or hi is None or not la_ty_so(ef):
        return ""
    do, ci = _gon(ef.get("measure")), _gon(ef.get("ci"))
    ten = RE_TY_SO.search(do)
    ten = _gon(ten.group(0)) if ten else "Tỷ số"
    ngoac = re.search(r"\(([^()]{8,140})\)", ci)       # «0,40–0,70 (tử vong mọi nguyên nhân)»: kết cục ghi ở ô khoảng tin cậy
    kc = _gon(ef.get("outcome")) or _gon(do.replace(ten, " ", 1)).strip(" :,;—–-") or (_gon(ngoac.group(1)) if ngoac else "")
    doc = "khoảng tin cậy còn chứa mức không khác nhau, nên chưa chứng minh được khác biệt" if lo <= 1 <= hi else _pt(x)
    le = max([len(s) for s in re.findall(r"\d[.,](\d+)", ci)] or [0])      # giữ số chữ số thập phân bài đã ghi: 0,70 chứ không phải 0,7
    so_ = [viet_so(v) if len(viet_so(v).partition(",")[2]) >= le else ("%.*f" % (le, v)).replace(".", ",") for v in (x, lo, hi)]
    return "%s %s (khoảng tin cậy 95%%: %s đến %s)%s: %s." % (ten, *so_, (", " + thuong_dau(kc)) if kc else "", doc)


def loi_ich(it: dict) -> tuple:
    """(chữ, loại) của lợi ích đo được: «tuyet_doi» (người bệnh được lợi bao nhiêu) · «tuong_doi» (chỉ tỷ số) · «khong» (hồ sơ không ghi)."""
    chinh, _ = tach_dat_canh(it.get("effectText"))
    ve = [v for c in tach_cau(chinh) for v in _tach(c, "; ", " · ") if not RE_NOI_BO.search(v) or RE_THONG_KE.search(v)]
    td = [v for v in ve if RE_TUYET_DOI.search(v)]
    if td:
        return cham(chon_ve(". ".join(hoa_dau(x) for x in td[:3]), it.get("effect"), 200)), "tuyet_doi"
    e = it.get("effect")
    hs = cau_hieu_so(e if isinstance(e, dict) else {})
    if hs:
        return hs, "tuong_doi"
    tg = [v for v in ve if RE_HIEU_SO_CHU.search(v) or re.search(r"(?<![A-Za-z])a?(HR|RR|OR|IRR|MD|SMD)(?![A-Za-z])[^.;]{0,12}\d", v)]
    if tg:
        return cham(hoa_dau(tg[0])), "tuong_doi"
    return CHUA_CO_SO, "khong"


def can_nho(it: dict, loai_loi_ich: str) -> str:
    """Điều cần nhớ khi đem dùng, tối đa ba ý: câu an toàn đầu tiên của hồ sơ đứng trước (chữ nguyên văn), rồi hệ quả của chỗ yếu, mỗi ý nói
    phải làm gì khác đi. Rỗng khi hồ sơ không ghi gì."""
    an = next((c for c in tach_cau(bo_loi_kho(_gon(it.get("safety")))) if 15 <= len(c) <= 220 and not RE_NOI_BO.search(c)), "")
    ra = [hoa_dau(an)] if an else []
    gr = str(it.get("gradeLevel") or "")
    if gr in YEU:
        ra.append("Chứng cứ %s: theo dõi đáp ứng, sẵn sàng đổi" % DO_CHAC[gr].lower())
    rob, ca = it.get("rob"), it.get("critical_appraisal")
    kl = _gon(ca.get("ket_luan")) if isinstance(ca, dict) else ""
    if (isinstance(rob, dict) and str(rob.get("Tổng thể") or rob.get("overall") or "").lower() == "h") or re.search(r"nguy cơ (cao|nghiêm trọng|nguy kịch)", kl):
        ra.append("Nguy cơ sai lệch cao: hiệu quả thật có thể nhỏ hơn kết quả nghiên cứu nêu")
    elif re.search(r"độ tin cậy tổng thể: (rất )?thấp", kl, re.I):
        ra.append("Phân tích gộp có lỗi phương pháp then chốt: đọc con số dè dặt")
    if loai_loi_ich == "tuong_doi":
        ra.append("Mới có mức giảm tương đối: nguy cơ nền của người bệnh thấp thì lợi ích thật nhỏ")
    if moi_doc_tom_tat(it):
        ra.append("Mới đọc bản tóm tắt: xem toàn văn trước khi dựa vào con số")
    for c in tach_cau(bo_loi_kho(_gon(it.get("flag")))):
        for v in _tach(c, "; ", " · "):
            v = _ve_ly_do(v)
            if len(ra) < 3 and 20 <= len(v) <= 220 and noi_han_che(v):
                ra.append(hoa_dau(v))
    return " ".join(cham(x) for x in ra[:3])
