#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CHỦ ĐỀ VÀ Ý ĐỊNH của câu hỏi tại điểm khám — tầng xếp thẻ của `tra_diem_kham.py` (23/12/2026).

Vì sao có tầng này. Bộ khớp cũ trả lời «thẻ nào CÓ NHẮC các từ của câu hỏi». Người khám hỏi khác: «bệnh NÀY, tôi cần làm VIỆC GÌ».
Đo ngày 23/12/2026 trên sổ thật (3.705 thẻ), chấm THẺ ĐẦU TIÊN: 25/50 câu thường gặp đúng, trong khi bộ câu mẫu cũ báo 79/80 vì chỉ
hỏi «trong ba thẻ có thẻ nào liên quan không». Hai nguyên nhân:
  1. Từ chỉ Ý ĐỊNH bị vứt («điều trị», «khi nào») hoặc bị coi như tên bệnh («mục tiêu»): «lao tiềm ẩn ĐIỀU TRỊ thế nào» ra thẻ
     SÀNG LỌC lao trước thuốc sinh học.
  2. Bệnh CHÍNH của thẻ (tên dashboard nguồn) không tham gia xếp hạng: «tăng huyết áp mới chẩn đoán chọn thuốc gì» ra nhãn thuốc
     venlafaxine của chủ đề đau đầu, chỉ vì tiêu đề thẻ có nhắc tăng huyết áp.

Tầng này làm ba việc, thuần tuý và ngoại tuyến:
  • `phan_y`      — tách câu hỏi thành ý định + từ nội dung (so CÓ DẤU khi người gõ có dấu).
  • `xep`         — thêm ứng viên theo TÊN CHỦ ĐỀ, rồi xếp mọi ứng viên theo: đúng chủ đề → phủ đủ từ → đúng ý → quyết định đã duyệt.
  • cờ `_dung_y`  — False khi không thẻ nào trả lời đúng ý; màn hình phải NÓI RA, không để thẻ gần đúng đứng như câu trả lời.

Ranh giới: không đổi `decision`/`gradeLevel`, không sinh chữ y khoa, không nới các cổng loại của bộ khớp cũ. Thẻ thêm theo tên chủ đề
chỉ được nhận khi ĐÚNG Ý và phủ đủ từ nội dung. Đây vẫn là luật từ vựng: đọc tiêu đề thẻ trước khi dựa vào.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter, OrderedDict
from functools import lru_cache

_RE_TU = re.compile(r"\w+", re.UNICODE)
_THANH = {"̀", "́", "̃", "̉", "̣"}
_TACH_DAU_CHU_DE = re.compile(r"\s+[—–-]\s+|:|\s\(")

_RE_DENGUE = re.compile(r"(?<!sốt xuất huyết )\bdengue\b", re.I)
# Cách viết khác nhau của CÙNG một chữ — đưa về một dạng ở cả câu hỏi lẫn thẻ, trước khi so.
_BUNG = [(re.compile(m, re.I if thuong else 0), r) for m, r, thuong in (
    (r"\bĐTĐ\b", "đái tháo đường", True), (r"\bTHA\b", "tăng huyết áp", False), (r"\bNMCT\b", "nhồi máu cơ tim", True),
    (r"\bVKDT\b", "viêm khớp dạng thấp", True), (r"\bHATT\b", "huyết áp tâm thu", True), (r"\bHATTr\b", "huyết áp tâm trương", True), (r"\bĐM\b", "động mạch", False), (r"\bNCT\b", "người cao tuổi", False),
    (r"\bKS\b", "kháng sinh", False), (r"\bBTM\b", "bệnh thận mạn", False), (r"\bCKD\b", "bệnh thận mạn", False),
    (r"\bPAD\b", "bệnh động mạch chi dưới PAD", False), (r"\b(?:type|tuýp|týp|tip|typ)\b", "típ", True),
    (r"\bvắc[- ]?xin\b|\bvaccine?s?\b|\bvacxin\b", "vắcxin", True), (r"\bchống đông\b", "kháng đông", True),
    (r"\bfibromyalgia\b", "đau xơ cơ", True), (r"\bthuyên tắc phổi\b|\bnhồi máu phổi\b", "thuyên tắc phổi", True),
    (r"\bgan nhiễm mỡ\b|\bMASLD\b|\bNAFLD\b", "gan nhiễm mỡ MASLD", True), (r"\bxử lí\b", "xử trí", True),
    (r"\bH\.\s*pylori\b|(?<!Helicobacter )\bpylori\b|\bHP\b(?= dạ dày)", "Helicobacter pylori", True), (r"\bkhởi đầu\b", "bắt đầu", True),
    # «Điều trị ban đầu» là điều trị khởi đầu; «tuyến ban đầu», «chăm sóc ban đầu», «tín hiệu ban đầu» thì không (25/12/2026: «COPD điều trị ban đầu» ra thẻ
    # «LAMA hít … tín hiệu ban đầu»).
    (r"(?<=\bđiều trị )ban đầu\b", "bắt đầu", True), (r"(?<=\bdieu tri )ban dau\b", "bat dau", True),
    (r"\bHCC\b|\bung thư (?:biểu mô )?tế bào gan\b", "ung thư gan", True), (r"\bđa thuốc\b", "đathuốc", True), (r"\bđa bệnh(?: lý)?\b", "đabệnh", True), (r"\bmỡ máu\b|\bcholesterol máu\b", "lipid máu", True),
    (r"\bLDL(?:-?C)?\b", "LDL", True), (r"\bSGLT-?2i?\b", "SGLT2", True), (r"\bchóng mặt tư thế(?: kịch phát)? lành tính\b|\bBPPV\b", "chóng mặt tư thế lành tính BPPV", True),
    (r"\b(hẹp|hở) (?:van )?(?:động mạch )?chủ\b", r"\1 van động mạch chủ", True), (r"\b(hẹp|hở) (?:van )?(hai|ba) lá\b", r"\1 van \2 lá", True),
    (r"\bphì đại (?:lành tính )?tuyến tiền liệt\b|\bu xơ tuyến tiền liệt\b", "tăng sản lành tính tuyến tiền liệt", True),
    (r"\bđau (?:dây )?thần kinh sau zona\b", "đau sau zona", True), (r"\bba thành phần\b|\bba thuốc hít\b", "bộ ba", True),
    (r"\bthở oxy\b|\bliệu pháp oxy\b", "oxy", True), (r"\b(?:uống|dùng) nhiều (?:loại )?thuốc\b|\bnhiều thuốc cùng lúc\b", "đathuốc", True),
    (r"\bcách hồi\b", "cáchhồi", True),
    (r"\btăng nhẹ\b|\bhơi tăng\b", "tăng", True), (r"\btiểu đường\b", "đái tháo đường", True), (r"\bcao huyết áp\b", "tăng huyết áp", True),
    (r"\btai biến(?: mạch máu)? não\b", "đột quỵ", True), (r"\bcluster headache\b|\bđau đầu chuỗi\b", "đau đầu cụm", True), (r"\bđa xơ cứng\b", "xơ cứng rải rác", True),
    (r"\bviêm động mạch thái dương\b", "viêm động mạch tế bào khổng lồ", True), (r"\bliệu pháp nhận thức[ –-]hành vi\b|\btrị liệu nhận thức[ –-]hành vi\b", "trị liệu nhận thức hành vi", True),
    (r"\bmổ\b", "phẫu thuật", True), (r"\bnhổ răng\b|\bthủ thuật (?:nha khoa|răng)\b", "thủ thuật răng", True), (r"\bđặt stent\b|\bstenting\b", "stent", True),
    (r"\bkhít\b", "nặng", True), (r"\bngừng thở\b", "ngưng thở", True), (r"\bcorticoid dạng hít\b|\bcorticosteroid hít\b", "corticoid hít", True),
    (r"\blipoprotein ?\(a\)|\bLp ?\(a\)", "lipoproteina", True),
    # «huyết áp thấp» là một tình trạng; «đích huyết áp thấp hơn» và «tăng huyết áp nguy cơ thấp» thì không.
    (r"(?<!đích )(?<!mục tiêu )\bhuyết áp thấp\b(?! hơn)", "huyếtápthấp", True),
    # Tiêu đề thẻ được viết lại ở bản nối tiếp dùng tên khác cho cùng một điều (đo 23/12/2026: 35 dashboard nối tiếp làm 11 câu mất thẻ đúng).
    # «thuốc nam và warfarin»: chữ «thuốc» và chữ «nam» đều bị coi là rỗng nên câu chỉ còn «warfarin» và ra thẻ gối heparin (đo 24/12/2026).
    (r"\bthuốc (?:nam(?! giới)|bắc|đông y|y học cổ truyền)\b|\bđông y\b|\bthảo (?:dược|mộc)\b|\by học cổ truyền\b", "thảodược", True),
    # Bản nối tiếp 25/12/2026 gọi «hen», «chụp cắt lớp mạch vành»; người khám vẫn gõ «hen phế quản», «chụp CT mạch vành».
    (r"\bhen phế quản\b|\bhen suyễn\b", "hen", True), (r"\bchụp cắt lớp(?: vi tính)?\b|\bchụp CT\b", "CT", True),
    (_RE_DENGUE.pattern, "sốt xuất huyết dengue", True), (r"\bngưng\b(?! thở)", "ngừng", True), (r"\bđau thắt lưng\b", "đau lưng", True),
    (r"(?<!phẫu thuật )\bbóc nội mạc\b", "phẫu thuật bóc nội mạc", True), (r"\bbệnh động mạch cảnh\b", "bệnh hẹp động mạch cảnh", True),
    # Kiểu hình suy tim ghi bằng con số: «phân suất tống máu trên 40%» là bảo tồn (gồm giảm nhẹ), «từ 35% trở xuống» là giảm.
    (r"\b(phân suất tống máu|LVEF) ?((?:≤|<|dưới) ?(?:35|40) ?%|(?:từ )?(?:35|40) ?% trở xuống)", r"\1 giảm \2", True),
    (r"\b(phân suất tống máu|LVEF) ?((?:≥|>|trên|từ) ?(?:40|45|50) ?%)(?! trở xuống)", r"\1 bảo tồn \2", True),
    (r"\bnhịp xoang (?=(?:còn )?(?:≥|>|trên|từ) ?70\b)", "nhịp nhanh nhịp xoang ", True),
    # «Tăng cân lại» sau khi ngừng thuốc là chuyện khác triệu chứng «tăng cân», nên gắn thành một từ ở cả câu hỏi lẫn thẻ.
    (r"\b(?:tăng|lên) cân (?:trở )?lại\b|\bcân (?:đã giảm )?(?:quay|tăng|lên) lại\b|\btang can (?:tro )?lai\b", "tăngcânlại", True))]

# Dấu hiệu rẻ (so chuỗi con) cho biết chuỗi CÓ THỂ chứa một cách viết ở `_BUNG`; đa số thẻ không có nên bỏ qua hơn 30 mẫu. Thêm mẫu mới phải thêm dấu hiệu
# (chốt `test_moi_mau_bung_co_dau_hieu`).
_DAU_HIEU_HOA = ("THA", "ĐM", "NCT", "KS", "BTM", "CKD", "PAD")
_DAU_HIEU = ("đtđ", "nmct", "vkdt", "hatt", "typ", "tuýp", "týp", "tip", "vắc", "vaccin", "vacxin", "chống đông", "fibromyalgia", "thuyên tắc phổi", "nhồi máu phổi", "thuốc nam", "thuốc bắc", "đông y", "thảo dược", "thảo mộc", "cổ truyền",
             "nhiễm mỡ", "masld", "nafld", "xử lí", "pylori", "hp dạ dày", "khởi đầu", "điều trị ban đầu", "dieu tri ban dau", "hcc", "tế bào gan", "đa thuốc", "đa bệnh", "mỡ máu", "cholesterol máu", "ldl", "sglt",
             "chóng mặt tư thế", "bppv", "hẹp", "hở", "tiền liệt", "sau zona", "ba thành phần", "ba thuốc hít", "thở oxy", "liệu pháp oxy", "nhiều thuốc", "nhiều loại thuốc", "cách hồi", "tăng nhẹ", "hơi tăng", "tiểu đường", "cao huyết áp", "tai biến",
             "cluster headache", "đầu chuỗi", "đa xơ cứng", "động mạch thái dương", "nhận thức", "mổ", "nhổ răng", "nha khoa", "thủ thuật răng", "stent", "khít", "ngừng thở",
             "corticoid dạng hít", "corticosteroid hít", "lipoprotein", "lp(a)", "lp (a)", "huyết áp thấp",
             "hen phế", "hen suyễn", "cắt lớp", "chụp ct",
             "dengue", "ngưng", "thắt lưng", "bóc nội mạc", "mạch cảnh", "đm cảnh", "tống máu", "lvef", "nhịp xoang", "cân", "can lai", "can tro lai")
_RE_DAU_HIEU = re.compile("|".join(map(re.escape, _DAU_HIEU)))


# Viết tắt TÊN BỆNH và THUỐC mà sổ dùng thay chữ đầy đủ (rà từ 3.705 thẻ ngày 23/12/2026) — so đúng chữ hoa, thay bằng tên đủ ở cả câu hỏi lẫn thẻ.
_VIET_TAT = {
    "RA": "viêm khớp dạng thấp", "SLE": "lupus ban đỏ hệ thống", "PMR": "đau đa cơ dạng thấp", "axSpA": "viêm cột sống dính khớp", "PsA": "viêm khớp vảy nến",
    "CRPS": "hội chứng đau vùng phức hợp", "RLS": "hội chứng chân không yên", "OCD": "rối loạn ám ảnh cưỡng chế", "PTSD": "rối loạn stress sau sang chấn",
    "MS": "xơ cứng rải rác", "ICH": "xuất huyết não", "SAH": "xuất huyết dưới nhện", "DSPN": "bệnh thần kinh ngoại biên đối xứng xa", "GERD": "trào ngược dạ dày thực quản",
    "IBS": "hội chứng ruột kích thích", "IBD": "bệnh ruột viêm", "GIM": "chuyển sản ruột dạ dày", "BPH": "tăng sản lành tính tuyến tiền liệt",
    "LUTS": "triệu chứng đường tiểu dưới", "CAP": "viêm phổi cộng đồng", "ILD": "bệnh phổi kẽ", "OSA": "ngưng thở khi ngủ", "TAP": "tăng áp phổi",
    "PE": "thuyên tắc phổi", "DVT": "huyết khối tĩnh mạch sâu", "VTE": "huyết khối tĩnh mạch", "AF": "rung nhĩ", "HFpEF": "suy tim phân suất tống máu bảo tồn",
    "HFrEF": "suy tim phân suất tống máu giảm", "HCQ": "hydroxychloroquin", "MTX": "methotrexat", "LT4": "levothyroxin", "bDMARD": "thuốc sinh học",
    "IPF": "xơ phổi vô căn", "TIA": "thiếu máu não thoáng qua", "GCA": "viêm động mạch tế bào khổng lồ", "NMOSD": "viêm tuỷ thị thần kinh", "PAH": "tăng áp động mạch phổi",
    "AUD": "rối loạn sử dụng rượu", "GAD": "rối loạn lo âu lan toả", "JAKi": "ức chế JAK", "TNFi": "ức chế TNF", "ACEi": "ức chế men chuyển", "ACE": "ức chế men chuyển",
    "ARB": "ức chế thụ thể angiotensin", "CBT": "trị liệu nhận thức hành vi", "ICS": "corticoid hít", "UACR": "albumin niệu", "uACR": "albumin niệu", "CEA": "phẫu thuật bóc nội mạc động mạch cảnh",
    "CAS": "stent động mạch cảnh", "PCI": "can thiệp mạch vành"}
_RE_VIET_TAT = re.compile(r"\b(?:%s)\b" % "|".join(sorted(_VIET_TAT, key=len, reverse=True)))
# Viết tắt HAI NGHĨA: gặp ngữ cảnh của nghĩa kia thì giữ nguyên chữ. «PE» ở thẻ sang chấn tâm lý là prolonged exposure (từng đưa thẻ VA/DoD về liệu pháp tâm lý
# lên đầu câu «thuyên tắc phổi điều trị ngoại trú»); «GAD» cạnh IA-2 là kháng thể; «ACR/AF» là tên hội.
_NGHIA_KHAC = {"PE": re.compile(r"\bPTSD\b|sang chấn|phơi nhiễm|\bCPT\b|\bEMDR\b"), "GAD": re.compile(r"\bIA-2\b|\bZnT8\b|kháng thể", re.I), "AF": re.compile(r"\bACR/AF\b")}


def _bo_e(tu: str) -> str:
    """Tên thuốc viết theo tiếng Anh hay phiên âm Việt là một: «methotrexate» = «methotrexat», «semaglutide» = «semaglutid»."""
    return tu[:-1] if len(tu) >= 7 and tu.isascii() and tu.endswith("e") else tu


@lru_cache(maxsize=60000)
def _chuan(tu: str) -> str:
    """Dạng CÓ DẤU chuẩn của một âm tiết: bỏ khác biệt vị trí đặt dấu thanh («hoá» = «hóa», «thuỷ» = «thủy»)."""
    nfd = unicodedata.normalize("NFD", _bo_e(tu.lower()))
    return "".join(c for c in nfd if c not in _THANH) + "".join(sorted(c for c in nfd if c in _THANH))


@lru_cache(maxsize=60000)
def _gap(tu: str) -> str:
    nfd = unicodedata.normalize("NFD", _bo_e(tu.lower()).replace("đ", "d"))
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn")


@lru_cache(maxsize=60000)
def _hai_dang(tu: str) -> tuple[str, str]:
    return _gap(tu), _chuan(tu)


# Tên khác của CÙNG một bệnh hay một dấu hiệu, chèn sát tên trong tiêu đề sao cho từ đứng trước và đứng sau vẫn kề như cũ. Danh sách ĐÓNG: chỉ thêm khi
# hai tên thay được cho nhau ở mọi câu. Bằng chứng (24/12/2026, nạp thử mười chủ đề mới trên bản sao sổ): «hạ natri máu ngoại trú» ra nhãn tramadol và
# desmopressin vì thẻ hạ natri viết «hạ natri»; «hội chứng ống cổ tay điều trị» ra thẻ bệnh cơ tim; «tiểu máu», «tennis elbow» ra rỗng.
# Hai dòng ĐẦU phải đứng trước dòng thứ ba: «thuốc HẠ KALI» là thuốc chữa TĂNG kali. Không đổi trước thì câu «hạ kali máu» ra thẻ rà thuốc làm tăng kali
# — đúng loại ngược chiều mà bộ vàng cấm.
_TEN_KEM = tuple((re.compile(a, re.I), b) for a, b in (
    (r"\b(thuốc|để|giúp|góp phần) hạ kali\b(?: máu\b)?", r"\1 chữa tăng kali máu"),
    (r"\bhạ kali máu hiệu quả\b", "chữa tăng kali máu hiệu quả"),
    (r"\b((?:hạ|tăng|rối loạn) (?:natri|kali|canxi|calci|magie))\b(?! (?:máu|huyết|niệu))", r"\1 máu"),
    (r"(?<!tăng )\bkali (?:máu )?(?:(?:từ|trên) )?(?=(?:5,[5-9]|6(?:,\d)?)\b|cao\b)", r"tăng kali máu \g<0>"),
    (r"(?<!hạ )\bnatri (?:máu )?dưới (?=1[23]\d\b)", r"hạ natri máu \g<0>"),
    (r"(?<!hội chứng )\bống cổ tay\b", "hội chứng ống cổ tay"),
    (r"\bđái máu\b", "đái máu tiểu máu"),
    (r"(?<!protein )\bđạm niệu\b", "protein niệu tiểu đạm niệu"),
    (r"\bkhuỷu tennis\b", "tennis elbow viêm lồi cầu ngoài khuỷu tennis"),
    (r"\bPrEP\b", "PrEP trước phơi nhiễm"),
    # Tỉ số hai huyết áp để tìm hẹp động mạch chân không phải thẻ về ĐO HUYẾT ÁP: «đo huyết áp tại nhà để chẩn đoán» từng ra thẻ này đầu tiên.
    (r"\b(?:(?:chỉ|tỉ|tỷ) số )?huyết áp (?:tâm thu )?cổ chân(?: ?[–/-] ?| trên | và | )cánh tay\b", "ABI cổ chân cánh tay"),
    # Đo 24/12/2026, sau khi nạp mười chủ đề vào sổ thật: «men gan cao» ra thẻ statin rồi thẻ thuốc lao, vì thẻ tìm nguyên nhân viết «men gan bất thường»; các câu dị
    # ứng dưới đây bị báo «sổ không có» dù thẻ có sẵn. Amoxicillin, ampicillin là penicillin; thuốc thay thế trong bảng phản ứng chéo của Bộ Y tế là cephalosporin.
    # Thẻ ấy áp dụng cho cả người có lẫn không có triệu chứng, nên ghi đủ hai nhóm để câu nào cũng tới được.
    (r"\bmen gan bất thường lần đầu\b", "men gan cao tăng men gan bất thường chưa rõ nguyên nhân có hoặc không triệu chứng lần đầu"),
    (r"\bdị ứng amoxicillin hoặc ampicillin: chọn beta-lactam\b", "dị ứng penicillin amoxicillin hoặc ampicillin: chọn cephalosporin beta-lactam"),
    (r"\bquá mẫn chéo thuốc giảm đau\b", "dị ứng quá mẫn chéo thuốc giảm đau"),
    (r"\bphản ứng với thuốc kháng viêm không steroid\b", "dị ứng phản ứng với thuốc kháng viêm không steroid NSAID aspirin ibuprofen diclofenac"),
    # Đo 25/12/2026, nạp thử 14 chủ đề mới: 16 trong 45 câu hỏi thử không tới được thẻ có sẵn câu trả lời, vì tiêu đề gọi việc ấy bằng tên khác. Mỗi dòng chèn cách
    # người khám hay gõ vào đúng thẻ trả lời nó.
    (r"\btiêm vắc xin dại ngay trong lần khám đầu\b", "chó cắn mèo cào mèo cắn tiêm phòng dại, tiêm vắc xin dại ngay trong lần khám đầu"),
    (r"\bđã đặt stent: giữ aspirin\b", "ngừng aspirin trước mổ, đã đặt stent: giữ aspirin"),
    (r"\bcúm nhẹ ở người nguy cơ cao\b", "cúm mùa dùng oseltamivir, cúm nhẹ ở người nguy cơ cao"),
    (r"\bCOVID-19 không nặng ở người\b", "COVID-19 cấp thuốc kháng virus, COVID-19 không nặng ở người"),
    (r"(?<!hội chứng )\bbuồng trứng đa nang\b", "hội chứng buồng trứng đa nang"),
    (r"\bsau va đầu: dùng quy tắc CT\b", "chấn thương đầu nhẹ chụp CT sau va đầu: dùng quy tắc CT"),
    (r"\bđang dùng thuốc chống đông bị va đầu\b", "chấn thương đầu đang dùng chống đông bị va đầu"),
    (r"\bđo kháng thể kháng tiểu đảo khi nghi típ 1\b", "chẩn đoán LADA kháng thể GAD, đo kháng thể kháng tiểu đảo khi nghi típ 1"),
    (r"^hạ đường huyết: 15 g đường\b", "xử trí hạ đường huyết glucagon: 15 g đường"),
    (r"\bBasedow đang dùng thuốc kháng giáp\b", "Basedow đang dùng methimazol thuốc kháng giáp"),
    (r"\bMMI ⇒ PTU\b", "MMI methimazol ⇒ PTU propylthiouracil"),
    (r"\binsulin nền luôn đi cùng insulin bữa ăn\b", "đái tháo đường típ 1 liều insulin nền luôn đi cùng insulin bữa ăn"),
    (r"^ho trên 8 tuần\b", "ho mạn ho kéo dài trên 8 tuần"),
    (r"\bkhối thượng thận tình cờ\b", "u thượng thận tình cờ khối thượng thận"),
    (r"^hạch to chưa rõ nguyên nhân\b", "hạch cổ to hạch to chưa rõ nguyên nhân"),
    # Đo 25/12/2026, sau khi nạp nối tiếp 120 chủ đề vào sổ thật: «COPD điều trị khởi đầu» ra thẻ CPAP mà không báo, vì thẻ trả lời nó viết «theo nhóm ABE — GOLD
    # 2027». Báo cáo GOLD và cách xếp nhóm A, B, E chỉ nói về COPD, nên tiêu đề có hai tên ấy mà thiếu tên bệnh thì được thêm tên bệnh.
    (r"^(?!.*(?:\bCOPD\b|phổi tắc nghẽn))(?=.*(?:\bGOLD 20\d\d\b|\bnhóm ABE\b|\bnhóm A, B, E\b))", "COPD "),
))


@lru_cache(maxsize=40000)
def them_ten_benh(tieu_de: str) -> str:
    """Tiêu đề thẻ kèm tên khác của bệnh («Dengue» → «sốt xuất huyết Dengue», «hạ natri» → «hạ natri máu»). Chỉ dùng để so, không in."""
    ra = _RE_DENGUE.sub("sốt xuất huyết dengue", tieu_de)
    for mau, thay in _TEN_KEM:
        ra = mau.sub(thay, ra)
    return ra


def _thay_viet(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "")
    thuong = s.lower()
    if any(x in s for x in _DAU_HIEU_HOA) or _RE_DAU_HIEU.search(thuong):
        for mau, thay in _BUNG:
            s = mau.sub(thay, s)

    def bung(m: re.Match) -> str:
        khac = _NGHIA_KHAC.get(m.group(0))
        return m.group(0) if khac and khac.search(s) else _VIET_TAT[m.group(0)]
    return _RE_VIET_TAT.sub(bung, s)


@lru_cache(maxsize=40000)
def tach(s: str) -> tuple[tuple[str, str], ...]:
    """Chuỗi → ((dạng gấp dấu, dạng có dấu chuẩn), …) sau khi đưa các cách viết khác nhau về một dạng."""
    return tuple(_hai_dang(x) for x in _RE_TU.findall(_thay_viet(s)))


# ── Ý ĐỊNH ────────────────────────────────────────────────────────────────────────────────────────────────────────────
# (ý, các cụm) — cụm so theo từ nguyên, có dấu khi người gõ có dấu. Thứ tự: cụm dài trước.
_Y_HOI = {
    "chuyen": ("chuyển chuyên khoa", "chuyển tuyến", "chuyển viện", "chuyển cấp cứu", "nhập viện", "dấu hiệu nguy hiểm", "dấu hiệu cảnh báo", "cờ đỏ",
               "cấp cứu"),
    "sang_loc": ("sàng lọc", "tầm soát", "ai cần", "cho ai", "những ai", "phát hiện sớm"),
    "du_phong": ("dự phòng tái phát", "dự phòng", "phòng ngừa", "phòng tái phát", "tiêm vắcxin", "tiêm phòng", "tiêm chủng", "tiêm mấy mũi", "mấy mũi", "vắcxin"),
    "dich": ("mục tiêu", "đích", "hạ xuống bao nhiêu"),
    "theo_doi": ("theo dõi", "tái khám", "kiểm tra lại", "soi lại", "bao lâu một lần", "mấy tháng một lần", "xét nghiệm lại"),
    "tranh": ("cần tránh", "nên tránh", "tránh thuốc nào", "chống chỉ định", "tác dụng phụ", "an toàn không", "gây", "có dùng được", "có nên dùng"),
    "thay": ("không dùng được", "không dung nạp", "kém dung nạp", "không đáp ứng", "không đỡ", "chưa đỡ", "không khỏi", "thất bại", "thay thế", "chuyển thuốc", "đổi thuốc"),
    "ngung": ("giảm liều", "giãn liều", "ngừng thuốc", "ngưng thuốc", "dừng thuốc", "ngừng", "dừng"),
    "noi_lai": ("dùng lại", "nối lại", "uống lại", "bắt đầu lại", "khởi động lại"),
    "tap": ("tập thể dục", "tập luyện", "tập vận động", "tập đi bộ", "bài tập", "vận động thể lực", "tập"),
    "an": ("chế độ ăn", "ăn uống", "ăn gì", "nên ăn", "kiêng", "uống nước", "dinh dưỡng"),
    "chan_doan": ("chẩn đoán", "tiêu chuẩn", "phân biệt", "xét nghiệm gì", "đánh giá gì", "khi nào chụp", "nên chụp", "chụp gì", "chọc hút", "đo gì"),
    "lieu": ("liều bao nhiêu", "liều nào", "liều lượng", "liều dùng", "liều"),
    "thuoc": ("dùng thuốc", "chọn thuốc", "thuốc gì", "thuốc nào", "bắt đầu thuốc", "bôi", "uống", "kê đơn", "phác đồ", "dùng"),
    "dieu_tri": ("đầu tay", "hàng đầu", "điều trị", "xử trí", "khởi trị", "bắt đầu", "bổ sung", "giảm đau", "kiểm soát", "tiệt trừ", "diệt trừ", "diệt"),
}
# Cụm có chữ của một ý định nhưng KHÔNG phải điều đang hỏi: «tăng huyết áp mới chẩn đoán chọn thuốc gì» hỏi thuốc, không hỏi chẩn đoán.
_TRUNG_TINH = ("mới chẩn đoán", "mới được chẩn đoán", "đã chẩn đoán", "được chẩn đoán", "đang điều trị", "đã điều trị", "trong điều trị")
# Nhóm người bệnh nêu trong câu hỏi: (cụm ở câu hỏi, mẫu phải thấy ở thẻ).
_NHOM = (
    (("người cao tuổi", "cao tuổi", "người già", "người lớn tuổi", "lớn tuổi"), re.compile(r"cao tuổi|người già|lão khoa|suy yếu|frail|[≥>]\s?(?:60|65|70|75|80)|beers", re.I)),
    (("phụ nữ có thai", "có thai", "mang thai", "thai kỳ", "thai phụ", "bà bầu", "có bầu", "mang bầu", "đang bầu"), re.compile(r"\bthai\b(?! ?(?:thuốc|độc))", re.I)),
    (("cho con bú", "cho bú", "nuôi con bằng sữa mẹ", "nuôi con bú"), re.compile(r"cho con bú|cho bú|sữa mẹ", re.I)),
    (("phụ nữ tuổi sinh đẻ", "tuổi sinh đẻ", "tuổi sinh sản", "khả năng mang thai"), re.compile(r"phụ nữ|sinh đẻ|sinh sản|mang thai|có thai|thai kỳ", re.I)),
    (("trẻ em", "trẻ nhỏ", "nhi khoa", "sơ sinh"), re.compile(r"trẻ|nhi khoa|vị thành niên|sơ sinh", re.I)),
)
# Có thai và cho con bú là hai nhóm mà thẻ của người bệnh chung có thể khuyên đúng thứ thuốc bị cấm. Đo 25/12/2026: «thuốc huyết áp khi mang thai» ra thẻ chọn
# ức chế men chuyển cho người đái tháo đường, không một lời cảnh báo, vì thẻ «có nhắc» thai kỳ — ở đúng câu bị màn hình cắt mất.
NHOM_CAM_THUOC = {_NHOM[1][1]: "người mang thai", _NHOM[2][1]: "người cho con bú"}
# Nhắc để LOẠI nhóm ấy ra («trừ… thai kỳ», «ở người không mang thai») hay nhắc việc tránh thai thì không phải viết cho nhóm ấy.
_LOAI_TRU = r"(?:không|chưa|ngoài|trừ) (?:đang |phải |muốn )?(?:mang thai|có thai|thai kỳ|cho con bú|cho bú)|(?:trừ|ngoại lệ|loại trừ)\b[^.;)]*(?:mang thai|có thai|thai kỳ|cho con bú|cho bú)"
_RE_LOAI_TRU = re.compile(_LOAI_TRU, re.I)
# «Chống chỉ định khi mang thai», «không dùng… ở người mang thai» ở tiêu đề là lời cấm trong thẻ của người bệnh chung: có ích để in ra, nhưng thẻ ấy không viết cho người mang thai.
_RE_NGOAI_NHOM = re.compile(_LOAI_TRU + r"|"
                            r"(?:chống chỉ định|không (?:dùng|kê|khởi trị))[^.;:)]*(?:mang thai|có thai|thai kỳ|cho con bú|cho bú)|(?:tránh|ngừa|phá|thử) thai|(?:có )?khả năng (?:mang|có) thai|(?:từng|tiền sử)[^.;:]{0,40}thai kỳ|"
                            r"\bthai (?:guideline|population|adults?|patients?|cohort)", re.I)         # «2024 Thai Guideline» là hướng dẫn của Thái Lan
# «Tránh thai» và «từng đái tháo đường thai kỳ» không nói gì về người ĐANG mang thai, kể cả khi đứng trong khuyến cáo.
_RE_KHONG_VE_THAI = re.compile(r"(?:tránh|ngừa|phá|thử) thai|(?:từng|tiền sử)[^.;:]{0,40}thai kỳ", re.I)
# Người hỏi gọi bệnh bằng xét nghiệm, thuốc hay tên hẹp hơn tên chủ đề: (mẫu ở câu hỏi đã chuẩn hoá, mẫu ở TÊN chủ đề). Thẻ vẫn phải tự nhắc từ được hỏi.
# Cột cuối: True = xét nghiệm hay thuốc ĐỨNG THAY tên bệnh («LDL mục tiêu» là câu hỏi về lipid máu); False = tên bệnh hẹp hơn, thẻ nên tự ghi ở tiêu đề.
_TEN_KHAC = tuple((re.compile(a, re.I), re.compile(b, re.I), thay) for a, b, thay in (
    (r"\bLDL\b|\bstatin\b|\bezetimib|lipid máu|triglycerid", r"lipid|dyslipid|cholesterol", True), (r"\bHbA1c\b|đường huyết|metformin|insulin", r"đái tháo đường", True),
    (r"mật độ xương|T-score|\bDXA\b|bisphosphonat", r"loãng xương", True), (r"giảm cân", r"béo phì", True), (r"\bINR\b|warfarin|\bDOAC\b|kháng đông", r"kháng đông|rung nhĩ|huyết khối", True),
    (r"allopurinol|febuxostat|acid uric", r"gút", True), (r"levothyroxin|\bTSH\b", r"tuyến giáp", True),
    (r"cáchhồi|\bABI\b", r"động mạch chi dưới", True), (r"mất ngủ", r"giấc ngủ|mất ngủ", False), (r"suy giáp|cường giáp|nhân giáp", r"tuyến giáp", False), (r"nhịn tiểu|tiểu són|tiểu không tự chủ", r"tiểu không tự chủ|bàng quang", False),
    (r"BPPV", r"chóng mặt", False), (r"cơn đau nửa đầu|migraine|triptan", r"đau đầu|migraine", False)))
# Từ của cụm ý định mà vẫn là NỘI DUNG phải khớp ở thẻ (đổi hẳn thứ cần tìm).
_VAN_LA_NOI_DUNG = frozenset({"vắcxin", "chọc", "hút", "nước"})
_THUOC = (r"\b(?!cholesterol)\w+(?:pril|sartan|statin|gliflozin|glutid[e]?|tirzepatide?|gliptin|xaban|dipin[e]?|olol|triptan|gepant|dronate?|dronat|mab|"
          r"tinib|citinib|prazole?|cill?in|mycin|floxacin|azole|oxetine?|afaxine?|pramine?|triptyline?|gabalin|pentin|semide?|thiazide?|"
          r"parin|lukast|terol|tropium|sone?|solone?|grelor|vir|coxib|fenac|profen|zolam|zepam|diazepine?|apine|idone|piprazole?|trigine?|racetam|losin|zosin|steride?|begron|"
          r"nib|mig|cept|prim|oxacin|cyclin|setron|adine?|bupropion|vareniclin|lithium?|colchicin|allopurinol|febuxostat|methotrexat|aspirin|clopidogrel|metformin|insulin|"
          r"levothyroxin|duloxetin|tramadol|digoxin|amiodaron|finerenon|spironolacton)\b")
_Y_THE = {
    "chuyen": r"chuyển (?:chuyên khoa|tuyến|viện|cấp cứu|gấp|sớm|ngay|trung tâm|khám)|nhập viện|cờ đỏ|dấu hiệu (?:nguy hiểm|báo động|cảnh báo)|cấp cứu",
    "sang_loc": r"sàng lọc|tầm soát|ai cần|phát hiện sớm|đo [^.;]{0,30}cho mọi",
    "du_phong": r"dự phòng|\bngừa\b|tiêm chủng|vắc-?\s?xin|vaccin|giảm nguy cơ|giảm tái phát|phòng tái phát",
    "dich": r"\bđích\b|mục tiêu|treat.to.target|[<≤]\s?\d+(?:[.,]\d+)?\s?(?:/\s?\d+\s?)?(?:mmHg|mg/dL|mmol|%|µmol)",
    "theo_doi": r"theo dõi|tái khám|kiểm tra lại|mỗi \d|sau \d+(?:[–-]\d+)? (?:tuần|tháng|năm)|\d+ (?:tuần|tháng|năm)/lần|bao lâu|giám sát",
    "tranh": r"nhãn fda|nhãn thuốc|cảnh báo|chống chỉ định|tránh|không (?:nên )?dùng|thận trọng|an toàn|tăng nguy cơ|beers|stopp|"
             r"\bkhông (?:nên )?làm (?:\w+ ){0,3}khi\b(?! không)",       # thẻ nêu chống chỉ định của một thủ thuật mà không viết chữ «chống chỉ định» (25/12/2026)
    "chan_doan": r"chẩn đoán|tiêu chuẩn|phân biệt|loại trừ|xét nghiệm|nhận diện|đánh giá(?![^.;:—⇒]{0,25}\b(?:mỗi|hằng|hàng|định kỳ))|phân loại|danh pháp|định nghĩa|đọc kết quả|độ nhạy|hình ảnh|siêu âm|"
                 r"\bchụp\b|sinh thiết|chọc hút|hô hấp ký|\bIGRA\b|\bTST\b",
    "thuoc": r"(?<!kháng )\bthuốc|\bliều\b(?! (?:tập|vận động|xạ|bức xạ))|\d\s?mg\b|corticoid|nsaid|sglt2|glp-1|\bics\b|\blaba\b|\blama\b|ssri|snri|\bdoac\b|kháng đông|chống đông|bộ ba|\bsắt\b|"
             r"insulin|metformin|colchicin|allopurinol|febuxostat|methotrexat|\bmtx\b|levothyroxin|kháng sinh|kháng virus|lợi tiểu|ức chế|chẹn|estrogen|"
             r"\bppi\b|dmard|jak|\bdapt\b|kháng (?:kết tập )?tiểu cầu|aspirin|clopidogrel|" + _THUOC,
    "lieu": r"\d(?:[.,]\d+)?\s?(?:mg|µg|mcg|microgam|IU|đơn vị|viên|ml|g/ngày)\b|\bliều (?:\w+ )?khởi (?:đầu|trị)\b",
    "dieu_tri": r"điều trị|phác đồ|khởi trị|tiệt trừ|diệt trừ|xử trí|đầu tay|hàng đầu|phối hợp|liệu pháp|nghiệm pháp|phẫu thuật|can thiệp|tập luyện|phục hồi",
    "thay": r"chống chỉ định|(?:kém|không) dung nạp|không dùng được|thay thế|thất bại|không đáp ứng|(?:chưa|không) (?:đỡ|đủ (?:sau|thì|:))|chuyển (?:sang|thuốc)|đổi (?:sang|thuốc)|bậc hai|hàng thứ hai",
    "ngung": r"giảm liều|giãn liều|xét giảm|giảm (?:bớt )?thuốc|bỏ bớt thuốc|ngừng|ngưng (?!thở)|dừng|rút (?:dần|thuốc)|gián đoạn",
    "noi_lai": r"nối lại|dùng lại|uống lại|(?:bắt đầu|khởi động) lại|tái khởi động",
    "tap": r"\btập\b|vận động|thể lực|thể dục|aerobic|kháng lực|phục hồi chức năng|đi bộ",
    "an": r"chế độ ăn|dinh dưỡng|(?<!bữa )\băn\b|kiêng|uống (?:đủ |nhiều )?nước|\bmuối\b|\bđạm\b|chất xơ",
    "tien_luong": r"tiên lượng|tỷ lệ|tỉ lệ|dịch tễ|yếu tố nguy cơ|gặp ở|liên quan|\d% (?:có|bị|mắc)|dự báo|thang điểm",
}
_RE_Y_THE = {k: re.compile(v, re.I) for k, v in _Y_THE.items()}
# «điều trị» chỉ là mốc thời gian hay tính từ, không phải nội dung của thẻ; «khi không có chống chỉ định» là điều kiện để DÙNG, ngược với thẻ nêu chống chỉ định.
_RE_MOC = re.compile(r"(?:trước|trong|sau|đang|đã|chưa|liều|thất bại|đáp ứng|tuân thủ|bỏ|ngừng) (?:khi )?(?:dùng |bắt đầu |khởi )?(?:điều trị|thuốc)|không (?:dùng )?thuốc|"
                     r"sau [≥>]?\s?\d+ (?:tuần|tháng) \w+ \w+|\btrước (?:khi )?[^,.;:—⇒()]{1,40}|(?:không|chưa) có chống chỉ định|(?:nếu|khi) không chống chỉ định", re.I)
# «giảm nhập viện», «tử vong hoặc nhập viện» là KẾT CỤC nghiên cứu, không phải chỉ dẫn chuyển người bệnh vào viện.
_RE_KET_CUC = re.compile(r"(?:giảm|tăng|nguy cơ|tỷ lệ|tỉ lệ|số lần|tử vong|biến cố|đợt cấp|tái|\d ?%)[^.;:⇒]{0,45}?nhập viện|sau (?:khi )?(?:ra|xuất|nhập) viện|"
                         r"(?:RCT|thử nghiệm|đoàn hệ|nghiên cứu|\d\d\d\d)[^.;:⇒]{0,25}?theo dõi (?:dài hạn|kéo dài|\d+)|theo dõi (?:trung vị|trung bình)", re.I)
_HO_DIEU_TRI = frozenset({"dieu_tri", "thuoc", "lieu"})
_RE_DT_CHUNG = re.compile(r"(?<!tâm lý )(?<!trong )(?<!sau )\b(?:điều trị|khởi trị)\b(?! (?:tâm lý|không (?:dùng )?thuốc|bằng (?:tập|phẫu)))", re.I)
_Y_CHUNG = frozenset({"dieu_tri", "thuoc"})
_Y_LOI_SONG = frozenset({"an", "tap"})
_MAY_THO = frozenset({"cpap", "bipap"})     # can thiệp gọi đích danh mà không phải thuốc: «dùng CPAP» hỏi về CPAP, không hỏi thuốc
_Y_TRUOC_DIEU_TRI = frozenset({"sang_loc", "chan_doan", "tien_luong"})
# Hỏi «chọn thuốc gì», «đầu tay»: thẻ nêu LỰA CHỌN đứng trước thẻ nói về một thuốc lẻ hay một ngưỡng.
_RE_HOI_CHON = re.compile(r"chọn thuốc|thuốc gì|(?<!kháng )thuốc (?:(?!khi |lúc |thế )\w+ ){0,3}nào|phác đồ|chon thuoc|thuoc gi|thuoc nao|phac do", re.I)
# «Điều trị khởi đầu», «khởi trị» hỏi đúng việc của «thuốc đầu tay» (25/12/2026: «COPD điều trị khởi đầu» ra thẻ CPAP rồi thẻ cai thuốc lá trước thẻ khởi trị).
_RE_HOI_DAU_TAY = re.compile(r"đầu tay|hàng đầu|mới (?:được )?chẩn đoán|khởi trị|điều trị (?:khởi|ban) đầu|dau tay|hang dau|moi (?:duoc )?chan doan|khoi tri\b|dieu tri (?:khoi|ban) dau", re.I)
_RE_DAU_TAY = re.compile(r"đầu tay|là thuốc chính|(?<!không )khởi trị|hàng đầu|điều trị (?:khởi|ban) đầu|lựa chọn (?:đầu|ưu tiên)|trước tiên", re.I)
# Thẻ về TÁC HẠI hay nhãn của một thuốc: chỉ đứng đầu khi câu hỏi hỏi an toàn hoặc gọi đích danh thuốc ấy.
_RE_TAC_HAI = re.compile(r"^\W*nhãn (?:fda|thuốc)|biến cố|(?<!người )(?<!nhóm )(?<!ai )tăng nguy cơ|cảnh báo", re.I)
# Phần dẫn nguồn ở đầu tiêu đề («Cochrane 2025 (29 RCT, 3593 người):», «ATS 2019 —») không tính vào vị trí của điều thẻ nói.
_RE_DAN_NGUON = re.compile(r"^(?=[^:—–]{0,90}\b(?:19|20)\d\d\b)[^:—–]{0,90}[:—–]")
_RE_GOM = re.compile(r"\b(?:gồm|bao gồm|kể cả|trừ|ngoài)\b[^.;:—⇒]*|:(?=(?:[^.;:—⇒,]*,){3})[^.;:—⇒]*$", re.I)      # vế sau: liệt kê từ bốn mục trở lên ở cuối tiêu đề
_RE_HOI_NHIP = re.compile(r"bao lâu|mấy (?:tháng|tuần|năm)|bao lau|may (?:thang|tuan|nam)", re.I)
_RE_NHIP = re.compile(r"(?:mỗi|hằng|hàng|sau) (?:\d+(?:\s?[–-]\s?\d+)? )?(?:tháng|tuần|năm|ngày|quý)|\d (?:tháng|tuần|năm)/lần|\d lần/(?:năm|tháng)", re.I)
# Hỏi «điều trị bao lâu»: thẻ nêu thời hạn dùng thuốc đứng trước.
_RE_HAN = re.compile(r"(?:đủ|ít nhất|tối thiểu|trong|kéo dài|[≥>])\s?(?:ít nhất )?\d+(?:\s?[–-]\s?\d+)? (?:ngày|tuần|tháng|năm)|ngừng (?:thuốc )?sau \d+|dài hạn|suốt đời|không thời hạn", re.I)
_RE_CHON = re.compile(r"đầu tay|là thuốc chính|hàng đầu|khởi trị|lựa chọn|ưu tiên|phác đồ|chuẩn điều trị|nền tảng|trụ cột|nên dùng", re.I)
# Thẻ nói VỀ hướng dẫn hay về độ đúng của công cụ, không nói việc phải làm cho người bệnh.
_RE_VE_HUONG_DAN = re.compile(r"đối chiếu|kiểm định|so với hướng dẫn|đặt cạnh|chất lượng guideline", re.I)
# «Bắt đầu mấy thuốc» hỏi SỐ thuốc: thẻ nêu một hay hai thuốc, viên phối hợp trả lời; thẻ nêu ngưỡng khởi thuốc thì không.
_RE_HOI_MAY_THUOC = re.compile(r"mấy (?:loại )?thuốc|(?:một|1) (?:hay|hoặc) (?:hai|2) (?:loại )?thuốc|may (?:loai )?thuoc", re.I)
_RE_THE_MAY_THUOC = re.compile(r"\b(?:1|2|3|một|hai|ba) thuốc|đơn trị|viên phối hợp", re.I)
# «Điều trị nền» là tên một việc: các nhóm thuốc nền, không phải một thuốc thêm vào sau.
_RE_HOI_NEN = re.compile(r"(?:điều trị|thuốc) nền|(?:dieu tri|thuoc) nen\b", re.I)
_RE_THE_NEN = re.compile(r"(?:bốn|4) (?:nhóm|trụ)|trụ cột", re.I)
_RE_TRANH_RO = re.compile(r"\btránh\b|không (?:nên )?dùng|chống chỉ định", re.I)
_RE_VE_PHAU_THUAT = re.compile(r"phẫu thuật|thủ thuật", re.I)
# «Bắt đầu thuốc loãng xương khi T-score từ −2,5 trở xuống» trả lời «khi nào», không trả lời «thuốc nào».
_RE_THE_KHI_NAO = re.compile(r"^(?:[^:—]{0,60}[:—] )?(?:bắt đầu|khởi) (?:dùng )?thuốc\b[^.;:,]{0,30} khi\b", re.I)

_RE_AM = re.compile(r"không (?:khuyến cáo|hơn|nên|hiệu quả|giảm|cải thiện|có lợi|dùng|sàng lọc|điều trị)|chưa đủ|chưa (?:chứng minh|đọc được)|ít hoặc không|thất bại|âm tính", re.I)
# Bối cảnh riêng nêu ở tiêu đề thẻ mà câu hỏi KHÔNG nhắc: thẻ trả lời cho nhóm khác.
_BOI_CANH = [re.compile(x, re.I) for x in (
    r"sau (?:đột quỵ|nhồi máu)|\bTIA\b", r"lọc máu|ghép thận", r"thai kỳ|mang thai|cho con bú|có thai|quanh sinh|sau sinh|hậu sản", r"trẻ em|nhi khoa|vị thành niên",
    r"cao tuổi|già|≥\s?(?:65|75|80)", r"đái tháo đường|ĐTĐ", r"bệnh thận|CKD|suy thận", r"suy tim|HFrEF|HFpEF|cơ tim", r"ung thư|hoá trị|hóa trị", r"COPD",
    r"trầm cảm|lo âu|loạn thần|lưỡng cực", r"đang (?:nằm viện|cấp cứu)|nội viện|hồi sức", r"xơ gan", r"rung nhĩ", r"kháng (?:thuốc|trị)", r"trạng thái động kinh", r"lupus|viêm khớp|VKDT")]
# Chữ đứng SAU cũng đổi hẳn bệnh: «suy giáp dưới lâm sàng» có ngưỡng điều trị khác «suy giáp». Hỏi thuốc hay liều cho bệnh mà không nêu chữ ấy thì thẻ của thể dưới lâm sàng
# không phải câu trả lời.
_HAU_TO = frozenset({("duoi", "lam", "sang"), ("can", "lam", "sang")})
# «Không dùng được thuốc X» khác «X thất bại»: một bên cần thuốc thay thế, một bên cần leo thang.
_RE_HOI_CAM = re.compile(r"không dùng được|(?:không|kém) dung nạp|khong dung duoc|(?:khong|kem) dung nap", re.I)
_RE_THE_CAM = re.compile(r"(?<!không )chống chỉ định|(?:không|kém) dung nạp|không dùng được", re.I)
_RE_HOI_KS = re.compile(r"kháng sinh|khang sinh", re.I)
_RE_TEN_THUOC = re.compile(_THUOC + r"|\bce(?:f|ph)\w{4,}", re.I)      # cả «cefuroxim», «cephalexin»
# Cụm rỗng bỏ TRƯỚC, nguyên cụm: chữ «đầu» của «bắt đầu» rỗng nhưng chữ «đầu» của «đau đầu» là tên bệnh; tương tự «thế nào»/«tư thế».
_CUM_RONG = ("một lần", "người lớn", "bệnh nhân", "người bệnh", "ngoại trú", "phòng khám", "tại nhà", "khi nào", "như thế nào", "thế nào", "ra sao", "làm sao", "bao nhiêu",
             "bao lâu", "mấy ngày", "mấy tuần", "mấy tháng", "hiện nay", "việt nam", "cụ thể", "thường gặp", "bằng gì", "cách nào", "hiệu quả nhất", "tốt nhất", "mới nhất", "có cần", "không cần", "có nên", "được không", "dựa vào", "bất thường", "bình thường", "phát hiện", "tiếp theo", "cùng lúc", "phụ nữ", "nam giới")
_TU_RONG = frozenset("""người lớn bệnh nhân khám nào có không gì mấy nên cần được là ở cho của và với theo trong sau trước để thì mà hay hoặc bị mắc đang mới
    nghi tuổi loại các những cách sao làm việc thêm nam nữ năm tháng tuần ngày lần đủ giờ rồi vẫn còn đến từ về này đó như khi kèm trên tiếp ai bằng do nhất vẫn phải lại""".split())
# Chữ đứng trước làm ĐỔI NGHĨA tên bệnh: «tiền đái tháo đường» không phải «đái tháo đường», «hạ đường huyết» không phải «đường huyết».
_TIEN_TO = ("tiền", "tăng", "giảm", "hạ", "giả", "kháng", "cận", "thứ")
_TIEN_TO_CHUAN, _TIEN_TO_GAP = frozenset(_chuan(x) for x in _TIEN_TO), frozenset(_gap(x) for x in _TIEN_TO)
# Thẻ viết thẳng «amoxicilin 1 g» ở tiêu đề là thẻ về kháng sinh, dù tiêu đề không có chữ «kháng sinh».
_CAP_KHANG_SINH = (("khang", "sinh"), (_chuan("kháng"), _chuan("sinh")))
_RE_THE_PHONG = re.compile(r"dự phòng|phòng ngừa|\bngừa\b|phòng (?:đợt|cơn|tái)|dài hạn", re.I)
_RE_TEN_KHANG_SINH = re.compile(r"\b\w*(?:cill?in|mycin|floxacin|oxacin|cyclin)\b|\bce(?:f|ph)\w{4,}|nitrofurantoin|metronidazol|cotrimoxazol", re.I)
_CAP_LIEN = ({("sot", "xuat")}, {(_chuan("sốt"), _chuan("xuất"))})      # chỉ số = so gấp dấu (0) hay có dấu (1)
_MUC_DO = ("cấp", "mạn", "nặng", "nhẹ", "vừa")
_MUC_DO_CHUAN, _MUC_DO_GAP = frozenset(_chuan(x) for x in _MUC_DO), frozenset(_gap(x) for x in _MUC_DO)
_TU_RONG_CHUAN = frozenset(_chuan(x) for x in _TU_RONG)
_TU_RONG_GAP = frozenset(_gap(x) for x in _TU_RONG)
_CUM_Y = sorted(((y, [(_gap(a), _chuan(a)) for a in _RE_TU.findall(c)], {_chuan(a) for a in c.split() if a in _VAN_LA_NOI_DUNG})
                 for y, ds in _Y_HOI.items() for c in ds), key=lambda x: -len(x[1]))


def phan_y(cau_hoi: str) -> dict:
    """Câu hỏi → {'y': tập ý định, 'nd': [(gấp, chuẩn)] từ nội dung theo thứ tự, 'kem': cặp kề nhau, 'co_dau': bool, 'nhom': [mẫu], 'tuoi': {số}}."""
    tk = tach(cau_hoi)
    co_dau = any(ord(c) > 127 for c in unicodedata.normalize("NFD", cau_hoi or "") if c.isalpha() or unicodedata.category(c) == "Mn")
    viec: set[str] = set()
    an = [False] * len(tk)                      # token thuộc cụm ý định ⇒ không còn là từ nội dung

    def cho_cum(cum: list[tuple[str, str]]) -> list[int]:
        n = len(cum)
        return [i for i in range(len(tk) - n + 1) if not any(an[i:i + n]) and all((a[1] == b[1]) if co_dau else (a[0] == b[0]) for a, b in zip(tk[i:i + n], cum))]

    nhom = []
    for cum_nhom, mau in _NHOM:
        for cum in cum_nhom:
            for i in cho_cum(tach(cum)):
                an[i:i + len(tach(cum))] = [True] * len(tach(cum))
                nhom.append(mau) if mau not in nhom else None
    for cum in _TRUNG_TINH:
        for i in cho_cum(tach(cum)):
            an[i:i + len(tach(cum))] = [True] * len(tach(cum))
    for y, cum, giu in _CUM_Y:
        for i in cho_cum(cum):
            viec.add(y)
            for j in range(i, i + len(cum)):
                an[j] = tk[j][1] not in giu
    for cum in _CUM_RONG:
        for i in cho_cum(tach(cum)):
            an[i:i + len(tach(cum))] = [True] * len(tach(cum))
    # Chữ «thuốc» còn lẻ chỉ nói loại việc, trừ «hút thuốc», «thuốc lá» và «kháng thuốc» (tính chất của bệnh); «hạ» trước chỉ số hay khi hỏi đích là động từ, không phải tên bệnh («hạ đường huyết»).

    def la(i: int, *tu: str) -> bool:
        return 0 <= i < len(tk) and tk[i][0] in tu

    tuoi: set[str] = set()
    for i, x in enumerate(tk):
        if an[i]:
            continue
        if x[1 if co_dau else 0] == (_chuan("thuốc") if co_dau else "thuoc") and not la(i - 1, "hut", "khang") and not la(i + 1, "la"):
            an[i] = True
            viec.add("thuoc")
        elif x[1 if co_dau else 0] == (_chuan("hạ") if co_dau else "ha") and ("dich" in viec or la(i + 1, "acid", "urat", "lipid", "sot", "ldl")):
            an[i] = True
        elif x[0].isdigit() and la(i + 1, "tuoi"):         # «trên 70 tuổi»: con số tả người bệnh, không phải tên bệnh — chỉ dùng để xếp thẻ viết đúng tuổi ấy lên trước
            an[i] = True
            tuoi.add(x[0])
            if la(i - 1, "tren", "duoi", "tu"):
                an[i - 1] = True
    rong = _TU_RONG_CHUAN if co_dau else _TU_RONG_GAP
    vi_tri = [i for i, x in enumerate(tk) if not an[i] and x[1 if co_dau else 0] not in rong]
    nd = list(dict.fromkeys(tk[i] for i in vi_tri))
    kem = {(tk[i], tk[i + 1]) for i in vi_tri if i + 1 in set(vi_tri)}
    return {"y": viec, "nd": nd, "kem": kem, "co_dau": co_dau, "nhom": nhom, "tuoi": tuoi}


def cau_noi_dung(cau_hoi: str) -> str:
    """Câu hỏi chỉ còn từ nội dung (đúng chữ người gõ); rỗng khi không có chữ ý định nào để bỏ."""
    pt = phan_y(cau_hoi)
    if not (pt["y"] or pt["nhom"]) or not pt["nd"]:
        return ""
    k = 1 if pt["co_dau"] else 0
    giu = {x[k] for x in pt["nd"]}
    chu = _RE_TU.findall(_thay_viet(cau_hoi))
    return " ".join(x for x in chu if (_chuan(x) if k else _gap(x)) in giu)


def _tap(ds: tuple[tuple[str, str], ...], co_dau: bool) -> tuple[set, set]:
    x = [a[1 if co_dau else 0] for a in ds]
    return set(x), set(zip(x, x[1:]))


def _vi_tri_y(tieu_de: str) -> dict[str, int]:
    """Ý nào có mặt ở tiêu đề thẻ và ở chỗ nào (ký tự) — chỗ sớm nhất là việc CHÍNH của thẻ. Có «⇒» thì vế trước là điều kiện, vế sau mới là việc."""
    sach = tieu_de
    for mau in (_RE_MOC, _RE_KET_CUC):
        sach = mau.sub(lambda m: " " * len(m.group(0)), sach)

    def tim(chuoi: str, lui: int = 0) -> dict[str, int]:
        return {y: m.start() + lui for y, mau in _RE_Y_THE.items() for m in [mau.search(chuoi)] if m}
    ra: dict[str, int] = {}
    dau = 0
    for ve in sach.split(";"):              # luật «⇒» chỉ có hiệu lực trong vế của nó: tiêu đề dài gồm nhiều vế, vế đầu mới là việc chính
        k = ve.index("⇒") + 1 if "⇒" in ve else 0
        y_ve = (tim(ve[k:], dau + k) if k else {}) or tim(ve, dau)
        for y, p in y_ve.items():
            ra.setdefault(y, p)
        dau += len(ve) + 1
    return ra


# Dashboard tầm soát nhiều ung thư đặt tiêu đề thẻ bằng TÊN XÉT NGHIỆM («Nhũ ảnh mỗi 2 năm…», «CT ngực liều thấp mỗi năm…»), không viết lại tên ung thư.
_RE_TEN_TAM_SOAT = re.compile(r"tầm soát|sàng lọc", re.I)
_XN_TAM_SOAT = tuple((re.compile(a, re.I), b) for a, b in (
    (r"nhũ ảnh", "ung thư vú"), (r"\bCT (?:ngực )?liều thấp|tầm soát phổi", "ung thư phổi"), (r"^\W*cổ tử cung\b|\bHPV\b|tế bào học", "ung thư cổ tử cung"),
    (r"\bFIT\b|nội soi đại tràng|xét nghiệm phân", "ung thư đại trực tràng"), (r"\bPSA\b", "ung thư tuyến tiền liệt")))


def tieu_de_day_du(the: dict) -> str:
    """Tiêu đề thẻ, thêm «tầm soát ung thư …» ở đầu khi thẻ thuộc dashboard tầm soát ung thư mà tiêu đề chỉ ghi tên xét nghiệm. Chỉ dùng để so, không in."""
    td = them_ten_benh(str(the.get("topic") or ""))
    src = the.get("source") if isinstance(the.get("source"), dict) else {}
    ten = str(src.get("title") or "")
    if not _RE_TEN_TAM_SOAT.search(ten) or "ung thư" not in ten.lower():
        return td
    benh = next((b for m, b in _XN_TAM_SOAT if m.search(td)), "")
    return td if not benh or benh in td.lower() else f"Tầm soát {benh}: {td}"


def diem_y(the: dict, y_hoi: set[str], goi_ten_can_thiep: bool = False) -> float:
    """Thẻ trả lời đúng VIỆC đang hỏi tới đâu, 0–1: 1 = việc chính của thẻ · 0,75 = thẻ có nói, ở vế sau (hoặc tiêu đề không nêu việc nào mà khuyến
    cáo có) · 0,35 = tiêu đề nói việc khác, chỉ khuyến cáo nhắc. Câu hỏi có cả ý riêng (sàng lọc, đích, dự phòng…) lẫn «điều trị» thì ý riêng nặng hơn.
    `goi_ten_can_thiep` = câu hỏi gọi đích danh thuốc và tiêu đề thẻ có đủ các thuốc ấy ⇒ thẻ nói đúng thứ được hỏi dù không viết lại chữ chỉ ý."""
    if not y_hoi:
        return 1.0
    tieu_de = re.sub(r"\s+", " ", tieu_de_day_du(the))
    rec = _RE_MOC.sub(" ", re.sub(r"\s+", " ", str(the.get("recommendation") or ""))[:400])
    vt = _vi_tri_y(tieu_de)
    som = min(vt.values(), default=0)
    chinh = {y for y, p in vt.items() if p <= som + 12}      # hai ý đứng sát nhau («đích điều trị») cùng là việc chính
    rieng = y_hoi - _Y_CHUNG
    tong = tru = 0.0
    for y in y_hoi:
        nang = 1.0 if (y in rieng or not rieng) else 0.4
        ho = _HO_DIEU_TRI if y == "dieu_tri" else {y}        # hỏi «điều trị»: thẻ nói về thuốc cũng là trả lời
        if ho & chinh:
            d = 1.0
        elif ho & set(vt):
            # Thẻ mà việc chính là SÀNG LỌC, chẩn đoán… chỉ nhắc «điều trị» ở vế sau không phải câu trả lời cho «điều trị thế nào» («lao tiềm ẩn»: sàng lọc trước thuốc sinh học).
            d = 0.45 if y == "dieu_tri" and chinh <= _Y_TRUOC_DIEU_TRI else 0.75
        elif any(_RE_Y_THE[x].search(rec) for x in ho):
            # Con số liều nằm ở khuyến cáo là chuyện thường. Còn «phối hợp chế độ ăn và vận động» có ở cuối mọi khuyến cáo thuốc: hỏi ăn gì thì thẻ phải nêu ở tiêu đề.
            d = 0.75 if (not vt and y not in _Y_LOI_SONG) or y == "lieu" else 0.35
        else:
            d = 0.0
        if y == "thuoc" and d < 0.55 and _RE_DT_CHUNG.search(tieu_de[:som + 60]):
            d = 0.55                                         # hỏi «có dùng thuốc không», thẻ nói «điều trị ngay…»
        tong += nang * d
        tru += nang
    ra = tong / tru
    return max(ra, 0.75) if goi_ten_can_thiep else ra


# Tên dashboard dạng CÂU HỎI, mở đầu bằng nơi khám: «Ở phòng khám ngoại trú: nhận ra và xác định lao thế nào, …». Phần trước dấu hai chấm không phải tên bệnh.
_RE_NGU_CANH_TEN = re.compile(r"^\s*(?:ở |tại )?(?:phòng khám(?: ngoại trú)?|ngoại trú|người lớn(?: khám)?(?: ngoại trú)?)\s*[:,]\s*", re.I)


def bo_ngu_canh_ten(ten: str) -> str:
    """Tên dashboard bỏ cụm nơi khám đứng đầu; tên không mở đầu bằng cụm ấy thì giữ nguyên."""
    return _RE_NGU_CANH_TEN.sub("", ten or "", count=1)


# Tên dạng câu hỏi mở đầu bằng NGƯỜI BỆNH: «Người lớn khám ngoại trú có nguy cơ loãng xương: đánh giá ai…», «Người lớn viêm phổi cộng đồng: …».
# Bệnh đứng ngay sau cụm ấy; để nguyên thì chữ «người lớn khám ngoại trú có nguy cơ» che mất tên bệnh (đo 25/12/2026: bản nối tiếp đổi 32 tên chủ đề).
_RE_NGUOI_BENH_TEN = re.compile(
    r"^\s*(?:với )?người(?: lớn| bệnh)?(?: (?:đến|tới))?(?: phòng)?(?: khám)?(?: ngoại trú)?(?: (?:có|vì|nghi|bị|mắc))*"
    r"(?: (?:một|nguy cơ|bất thường))*\s+(?=\S)", re.I)
_RE_NGUOI_KHONG_BENH = re.compile(r"^\s*(?:với )?người (?:cao tuổi|lớn tuổi|từ \d|đang dùng|mắc bệnh mạn|lớn (?:chưa|mới|nói|ngoại trú|có bệnh mạn))", re.I)
_RE_NOI_KHAM_CUOI = re.compile(r"\s+(?:(?:ở|tại|tới|đến) phòng khám(?: ngoại trú)?|khám ngoại trú|ngoại trú)\s*(?=:)", re.I)


def bo_nguoi_benh_ten(ten: str) -> str:
    """Tên dashboard bỏ cụm người bệnh đứng đầu và cụm nơi khám trước dấu hai chấm, để tên bệnh đứng đầu. Chỉ dùng để so, không in. Tên mà nhóm người
    chính là chủ đề («Người cao tuổi đa bệnh…», «Người từ 65 tuổi dùng nhiều thuốc…») thì giữ nguyên."""
    ten = ten or ""
    if _RE_NGUOI_KHONG_BENH.search(ten) or ":" not in ten:
        return ten
    con = _RE_NGUOI_BENH_TEN.sub("", ten, count=1)
    return _RE_NOI_KHAM_CUOI.sub("", con, count=1) if con != ten else ten


def _benh_dau_ten(ten: str) -> str:
    """Tên bệnh đứng đầu của tên dashboard: bỏ ngoặc chỉ chứa viết tắt («(PAD)», «(GERD)»), dừng ở dấu phẩy, ngoặc hay «và». Tên dạng câu hỏi thì
    không có bệnh đứng đầu: trả các từ nội dung của vế trước dấu chấm phẩy."""
    ten = bo_nguoi_benh_ten(ten)
    con = bo_ngu_canh_ten(ten)
    if con != (ten or ""):
        ve = con.split(";", 1)[0]
        return cau_noi_dung(ve) or ve
    ten = re.sub(r"\((?:[A-Z][\w./-]{1,9})\)", " ", re.split(r"\s+[—–]\s+|:", ten or "", maxsplit=1)[0])
    return re.split(r"[,(/&·]| và ", ten, maxsplit=1)[0]


def _phan_dau_ten(ten: str) -> str:
    """Phần đầu tên dashboard (trước « — », «:», « (»), sau khi bỏ cụm nơi khám."""
    return _TACH_DAU_CHU_DE.split(bo_ngu_canh_ten(bo_nguoi_benh_ten(ten)), maxsplit=1)[0]


class ChiMucChuDe:
    """Chỉ mục theo TÊN CHỦ ĐỀ của sổ (≈150 tên cho ≈3.700 thẻ) — dựng một lần cho mỗi danh sách thẻ."""

    def __init__(self, cards: list[dict], d: int):
        """`d` = 1 so có dấu, 0 so gấp dấu; chỉ dựng dạng mà câu hỏi cần."""
        self.ten: dict[str, dict] = {}
        self.the: dict[int, dict] = {}
        self.theo_ten: dict[str, list[int]] = {}
        for i, c in enumerate(cards):
            src = c.get("source") if isinstance(c.get("source"), dict) else {}
            self.theo_ten.setdefault(str(src.get("title") or ""), []).append(i)
        self.df = {0: Counter(), 1: Counter()}
        for ten in self.theo_ten:
            dau, ca = tach(_phan_dau_ten(ten)), tach(ten)
            self.ten[ten] = {"dau": {d: _tap(dau, bool(d))}, "ca": {d: _tap(ca, bool(d))}, "so": len({x[1] for x in dau} - _TU_RONG_CHUAN),
                             # bệnh ĐẦU TIÊN trong tên. Tên liệt kê nhiều bệnh («Đau đầu mạn tính (migraine mạn, …)», «Viêm gan B, viêm gan C…») không
                             # chứng minh thẻ nói về bệnh đứng sau, nên từ ngoài phần này phải có ở chính thẻ.
                             "chinh": {d: {x[d] for x in tach(_benh_dau_ten(ten))}}}
            self.df[d].update(self.ten[ten]["ca"][d][0])
        self.cards = cards
        self.df_the: dict[int, Counter] = {0: Counter(), 1: Counter()}
        self.df_cap: dict[int, Counter] = {0: Counter(), 1: Counter()}      # số thẻ có hai âm tiết này đứng kề nhau
        for i, c in enumerate(cards):
            pico = c.get("pico") if isinstance(c.get("pico"), dict) else {}
            tdl = tach(tieu_de_day_du(c))
            td = tdl + tach(str(c.get("pico_question") or ""))
            rec, qt = tach(str(c.get("recommendation") or "")), tach(str(pico.get("population") or ""))
            self.the[i] = {"tdl": tdl, "td": {d: _tap(td, bool(d))}, "rec": {d: _tap(rec, bool(d))}, "qt": {d: _tap(qt, bool(d))}}
            self.df_the[d].update(self.the[i]["td"][d][0] | self.the[i]["rec"][d][0])
            self.df_cap[d].update(self.the[i]["td"][d][1] | self.the[i]["rec"][d][1])

    def chi_noi_phong(self, i: int, cap: list[tuple[str, str]], d: int) -> bool:
        """Từ ghép được hỏi chỉ xuất hiện ở tiêu đề thẻ như thứ cần PHÒNG («azithromycin dài hạn phòng đợt cấp») — khác hẳn xử trí chính nó."""
        tu = [x[d] for x in self.the[i]["tdl"]]
        dang = _chuan if d else _gap
        phong = {dang(x) for x in ("phòng", "ngừa", "giảm")} - {x for cp in cap for x in cp}
        tu = ["" if x == dang("giảm") and tu[n + 1:n + 2] == [dang("đau")] else x for n, x in enumerate(tu)]      # «giảm đau quặn thận» là chữa, không phải phòng
        for cp in cap:
            cho = [n for n in range(len(tu) - 1) if (tu[n], tu[n + 1]) == cp]
            if cho and all(phong & set(tu[max(0, n - 3):n]) for n in cho):
                return True
        return False

    def nang(self, x: str, d: int) -> float:
        n = max(1, len(self.cards))
        return math.log((n + 1) / (self.df_the[d].get(x, 0) + 0.5)) + 1.0


_BO_DEM: OrderedDict = OrderedDict()
_SO_NGAN = 4            # một lượt tra dùng hai danh sách (thẻ của sổ, mục ở bản mới hơn sổ) × hai cách so dấu: một ngăn thì hai danh sách đẩy nhau ra và dựng lại mãi


def _chi_muc(cards: list[dict], d: int) -> ChiMucChuDe:
    khoa = (d, hash(tuple((str(c.get("id")), str(c.get("topic")), str(c.get("pico_question")), len(str(c.get("recommendation") or "")),
                           str((c.get("source") or {}).get("title") if isinstance(c.get("source"), dict) else "")) for c in cards)))
    if khoa not in _BO_DEM:
        _BO_DEM[khoa] = ChiMucChuDe(cards, d)
        while len(_BO_DEM) > _SO_NGAN:
            _BO_DEM.popitem(last=False)
    _BO_DEM.move_to_end(khoa)
    return _BO_DEM[khoa]


_QD = {"apply": 0.18, "consider": 0.08, "notyet": -0.12}
_MUC = {"high": 0.06, "mod": 0.04}
NGUONG_Y = 0.5          # dưới mức này = thẻ không trả lời đúng việc đang hỏi
NGUONG_PHU_CHU_DE = 0.80
NGUONG_PHU_TIEU_DE = 0.70   # tiêu đề thẻ tự chứa chừng này từ được hỏi thì là ứng viên, dù tên chủ đề không trùng
KEM_XA = 0.5            # thẻ kém thẻ đầu quá mức này không hiện cùng


# Chữ chỉ LOẠI bệnh, không gọi tên bệnh nào: «rối loạn stress sau sang chấn» không cùng bệnh với «rối loạn cương dương». Trùng riêng các chữ này thì chưa trùng
# chủ đề (đo 24/12/2026: «rối loạn cương dương» ra nhãn prazosin, «rối loạn ăn uống» ra thẻ liệt dạ dày, không một lời cảnh báo).
_CHU_LOAI = tuple(frozenset(f(x) for x in ("rối", "loạn", "hội", "chứng", "bệnh")) for f in (_gap, _chuan))


def _mot_minh(cp: tuple[str, str], cap: set) -> bool:
    """Tên dashboard có cặp này và KHÔNG có biến thể khác («viêm gan B» và «viêm gan C» cùng ở một tên ⇒ tên không nói thẻ thuộc bệnh nào)."""
    return cp in cap and (len(cp[1]) > 1 or not any(a == cp[0] and len(b) == 1 and b != cp[1] for a, b in cap))


def _gan_nhau(cp: tuple[str, str], tu: list[str], xa: int = 3) -> bool:
    cho = [n for n, x in enumerate(tu) if x == cp[0]]
    return any(abs(n - m) <= xa for n in cho for m, x in enumerate(tu) if x == cp[1])


def _khop_ten(pt: dict, tt: dict, cm: ChiMucChuDe, d: int, ten_khac: set) -> tuple[set, bool, int]:
    """(từ nội dung nằm trong tên chủ đề, có nằm ở PHẦN ĐẦU tên không). Từ ghép phải kề nhau; từ đơn phải hiếm giữa các tên."""
    if ten_khac:                                       # gọi bằng tên khác: từ được hỏi thuộc chủ đề này, cùng mọi từ nằm sẵn ở phần đầu tên
        san, o_dau, so_cap = _khop_ten(pt, tt, cm, d, set())
        return (ten_khac | san, True, so_cap) if o_dau else (ten_khac, True, 0)
    k = 1 if d else 0
    kem = [(a[k], b[k]) for a, b in pt["kem"]]
    trong_cap = {x for cp in kem for x in cp}
    for cho, dau in (("dau", True), ("ca", False)):
        tu, cap = tt[cho][d]
        if dau:
            loi = tu - (_TU_RONG_CHUAN if d else _TU_RONG_GAP)
            if loi and loi <= {x[k] for x in pt["nd"]}:        # phần đầu tên đúng bằng tên bệnh được hỏi («COPD — …», «Gút — …»)
                return loi, True, 1
        ra = {x for cp in kem if cp in cap for x in cp}
        # «u gan», «nốt phổi» ↔ «tổn thương dạng u ở gan»: tên có đủ hai vế, không kề nhau, và cả hai vế đều hiếm giữa các tên.
        ra |= {x for cp in kem if dau and cp[0] in tu and cp[1] in tu and all(cm.df[d].get(y, 0) <= max(3, 0.12 * len(cm.ten)) for y in cp) for x in cp}
        ra |= {x[k] for x in pt["nd"] if x[k] in tu and (x[k] not in trong_cap or ra) and cm.df[d].get(x[k], 0) <= max(3, 0.12 * len(cm.ten))}
        if ra - _CHU_LOAI[k]:
            return ra, dau, sum(1 for cp in kem if cp in cap)
    return set(), False, 0


# Người «có» và «không» triệu chứng là hai nhóm khác nhau (bóc nội mạc động mạch cảnh lợi ở nhóm này, chưa rõ ở nhóm kia). So trên chữ đã bỏ dấu để câu gõ không
# dấu cũng được phân nhóm. «có triệu chứng gì/nào», «có triệu chứng không» là hỏi về triệu chứng, không phải nêu nhóm.
_RE_KHONG_TC = re.compile(r"\b(?:khong|chua)(?: co)? trieu chung\b")
_RE_CO_TC = re.compile(r"(?<!khong )(?<!chua )\bco(?: ?/ ?khong| hoac khong(?: co)?| hay khong(?: co)?| va khong(?: co)?)? trieu chung\b(?! (?:gi|nao|khong|the nao|ra sao)\b)")


def nhom_trieu_chung(s: str) -> frozenset[str]:
    """Nhóm người bệnh mà một câu nhắc tới: «co», «khong», cả hai, hoặc rỗng khi không nhắc."""
    s = _gap(s or "")
    return frozenset(([] if not _RE_CO_TC.search(s) else ["co"]) + ([] if not _RE_KHONG_TC.search(s) else ["khong"]))


def _the_khac_benh(tdl: list[tuple[str, str]], kem: list[tuple[str, str]], k: int) -> bool:
    """Tiêu đề viết tên bệnh được hỏi rồi thêm ngay «dưới lâm sàng»: thẻ của một thể khác."""
    tu, gap = [x[k] for x in tdl], [x[0] for x in tdl]
    return any((tu[n], tu[n + 1]) in kem and tuple(gap[n + 2:n + 5]) in _HAU_TO for n in range(len(tu) - 4))


def _nhac_tuoi(tieu_de: str, tuoi: set[str]) -> bool:
    """Tiêu đề có nhắc đúng số tuổi được hỏi không. «Hẹp từ 70%» hay «70 mg» không phải 70 tuổi."""
    return any(re.search(r"(?<![\d.,])%s(?!\d|[.,]\d|\s?(?:%%|mg|mmHg|µmol|lần|phút|ngày|tuần|tháng))" % n, tieu_de) for n in tuoi)


# Phòng khám người lớn: câu hỏi không nhắc trẻ em thì thẻ RIÊNG cho trẻ em đứng sau. «phản vệ xử trí adrenalin» từng ra hai thẻ liều cho trẻ dưới 15 kg
# trước thẻ liều người lớn (24/12/2026), vì tên dashboard cũ là «Sốc phản vệ ở trẻ em». Thẻ viết cho cả hai lứa tuổi không bị xếp lùi.
_RE_TRE_EM = re.compile(r"trẻ em|trẻ nhỏ|trẻ sơ sinh|(?:ở|cho) trẻ\b|nhi khoa|vị thành niên|tre em|tre nho|tre so sinh|nhi khoa|vi thanh nien", re.I)
_RE_NGUOI_LON = re.compile(r"người lớn|mọi (?:người|lứa) tuổi|mọi lứa tuổi", re.I)


def rieng_tre_em(the: dict) -> bool:
    src = the.get("source") if isinstance(the.get("source"), dict) else {}
    chu = unicodedata.normalize("NFC", "%s %s" % (the.get("topic") or "", src.get("title") or ""))
    return bool(_RE_TRE_EM.search(chu)) and not _RE_NGUOI_LON.search(chu)


# Bảng «Tiên lượng …» trả lời «bệnh sẽ đi tới đâu». Câu hỏi xử trí mà ra thẻ «63,7% không cơn sau 1 năm» là lạc việc, dù trùng tên bệnh: trừ điểm để thẻ
# ngang sức ở bảng chẩn đoán, điều trị đứng trước. Thẻ «Áp dụng» của bảng tiên lượng là việc nên làm chứ không phải con số tiên lượng (bốn thuốc nền của suy tim nằm ở đó) nên
# KHÔNG trừ: trừ cả nó thì câu «suy tim … điều trị nền» ra ivabradine (24/12/2026, đo khi thử nạp 42 bảng tiên lượng vào sổ).
PHAT_BANG_TIEN_LUONG = 0.4
PHAT_KHONG_NEU_THUOC = 0.4
# Bảng soạn riêng cho người mang thêm một bệnh («Tăng huyết áp khó kiểm soát ở người đái tháo đường») mà câu hỏi không nhắc bệnh ấy: thẻ của bảng chung đứng trước.
# Đo 24/12/2026 sau khi nạp 13 chủ đề: hỏi trơ «tăng huyết áp» ra ba thẻ của người đái tháo đường, thẻ hướng dẫn chung tụt mất.
PHAT_BANG_NHOM_RIENG = 0.4
_RE_CHO_NHOM = re.compile(r"\b(?:ở|cho) (?:người|bệnh nhân) (.+)$", re.I)


def bang_nhom_rieng(dau_ten: str, cau_hoi: str) -> bool:
    """Phần đầu tên bảng có nêu «ở người …» một bối cảnh trong `_BOI_CANH` mà câu hỏi không nhắc không."""
    m = _RE_CHO_NHOM.search(dau_ten or "")
    return bool(m) and any(b.search(m.group(1)) and not b.search(cau_hoi) for b in _BOI_CANH)
_RE_TEN_TIEN_LUONG = re.compile(r"^\s*tiên lượng\b", re.I)
_RE_HOI_TIEN_LUONG = re.compile(r"tiên lượng|nguy cơ|dự báo|tiến triển|diễn biến|biến chứng|tử vong|sống (?:được )?(?:bao lâu|mấy)|có (?:khỏi|chữa khỏi)|khỏi (?:hẳn|được)|tái phát (?:không|bao nhiêu)|"
                                r"tien luong|nguy co|du bao|tien trien|dien bien|bien chung|tu vong|song (?:duoc )?(?:bao lau|may)|co (?:khoi|chua khoi)|khoi (?:han|duoc)", re.I)
# «Huyết áp mục tiêu bao nhiêu» hỏi con số đích; thẻ «không đạt mục tiêu thì thêm thuốc gì» là việc khác.
_RE_HOI_DICH = re.compile(r"(?:mục tiêu|đích)\b.{0,30}(?:bao nhiêu|mấy|là gì)|(?:bao nhiêu|mấy) .{0,20}(?:mục tiêu|đích)|(?:muc tieu|dich)\b.{0,30}(?:bao nhieu|may|la gi)", re.I)
_RE_KHONG_DAT_DICH = re.compile(r"(?:không|chưa|khó) (?:đạt|kiểm soát)(?: được)?(?: (?:mục tiêu|đích))?", re.I)
# «Kháng sinh dự phòng» là tên một việc; «dự phòng không kháng sinh» là việc ngược lại dù trùng đủ bốn chữ.
_RE_KS_DU_PHONG = re.compile(r"kháng sinh (?:để )?(?:dự phòng|phòng)|(?:dự phòng|phòng ngừa) (?:bằng )?kháng sinh|khang sinh du phong", re.I)

# «Lậu dùng kháng sinh nào»: thẻ dạy cấy và làm kháng sinh đồ không trả lời được, dù khuyến cáo của nó có nhắc tên thuốc.
_RE_HOI_KS_NAO = re.compile(r"kháng sinh (?:nào|gì)|khang sinh (?:nao|gi)\b", re.I)
_RE_THE_CAY = re.compile(r"^\s*(?:nuôi )?cấy\b|kháng sinh đồ", re.I)

# Trước và sau phơi nhiễm HIV là hai việc khác nhau; chữ «trước», «sau» quá thường gặp nên bộ khớp bỏ qua.
_RE_TRUOC_PHOI = re.compile(r"trước phơi nhiễm|truoc phoi nhiem|\bPrEP\b", re.I)
_RE_SAU_PHOI = re.compile(r"(?:sau|vừa) (?:khi )?phơi nhiễm|(?:sau|vua) (?:khi )?phoi nhiem|\bPEP\b", re.I)


# Từ ghép dán liền để so: in ra thì tách lại. Thêm từ dán mới ở `_BUNG` phải thêm ở đây (chốt `test_moi_tu_dan_lien_co_cach_in`).
_TU_DAN = {"vắcxin": "vắc-xin", "đathuốc": "đa thuốc", "đabệnh": "đa bệnh", "cáchhồi": "cách hồi", "lipoproteina": "lipoprotein(a)", "huyếtápthấp": "huyết áp thấp", "tăngcânlại": "tăng cân lại", "thảodược": "thuốc nam, thảo dược"}


def chu_nguoi_hoi(cau_hoi: str, k: int) -> dict[str, str]:
    """Dạng dùng để so (dấu thanh dồn về cuối: «đaí») → chữ như người hỏi gõ («đái»). Dòng «khớp theo» là chữ bác sĩ đọc, không in dạng nội bộ."""
    ra: dict[str, str] = {}
    for tu in _RE_TU.findall(unicodedata.normalize("NFC", cau_hoi)) + _RE_TU.findall(_thay_viet(cau_hoi)):
        ra.setdefault(_hai_dang(tu)[k], _TU_DAN.get(tu.lower(), tu))
    return ra


def nguoc_phoi_nhiem(cau_hoi: str, tieu_de: str) -> bool:
    """Hỏi thuốc uống trước phơi nhiễm mà thẻ chỉ nói về sau phơi nhiễm, hoặc ngược lại."""
    hoi, the_ = ((bool(_RE_TRUOC_PHOI.search(x)), bool(_RE_SAU_PHOI.search(x))) for x in (unicodedata.normalize("NFC", cau_hoi), unicodedata.normalize("NFC", tieu_de)))
    return hoi[0] != hoi[1] and the_[0] != the_[1] and hoi != the_


def nhom_cam_thuoc(cau_hoi: str) -> list[re.Pattern]:
    """Nhóm «mang thai», «cho con bú» mà câu hỏi nêu; rỗng khi không nêu."""
    return [m for m in phan_y(cau_hoi)["nhom"] if m in NHOM_CAM_THUOC]


def viet_cho_nhom(the: dict, mau: re.Pattern) -> bool:
    """Thẻ viết RIÊNG cho nhóm: tiêu đề hoặc phần đầu tên bảng gọi tên nhóm. Quần thể chỉ tính khi mở đầu bằng nhóm ấy («Phụ nữ mang thai…»), không tính «kể cả…»."""
    src = the.get("source") if isinstance(the.get("source"), dict) else {}
    qt = str((the.get("pico") or {}).get("population") or "") if isinstance(the.get("pico"), dict) else ""
    # «Phụ nữ có khả năng mang thai: tránh valproat» mở đầu tiêu đề là thẻ cho nhóm này; đứng ở cuối tiêu đề hay ở quần thể thì chỉ là phạm vi áp dụng.
    td = unicodedata.normalize("NFC", str(the.get("topic") or ""))
    dau = _TACH_DAU_CHU_DE.split(td, maxsplit=1)[0]
    td = dau.replace("khả năng", "") + td[len(dau):]
    cho = (td, _phan_dau_ten(unicodedata.normalize("NFC", str(src.get("title") or ""))), " ".join(unicodedata.normalize("NFC", qt).split()[:6]))
    return any(mau.search(_RE_NGOAI_NHOM.sub(" ", x)) for x in cho)


def tach_cau(s: object) -> list[str]:
    """Tách câu ở dấu «. ! ?» khi chữ sau viết hoa hoặc là số (kiểm bằng `isupper` để nhận cả «Đ», «Ư»); khoảng trắng gộp về một."""
    ra: list[str] = []
    for manh in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s or ""))).strip()):
        chu = next((x for x in manh if x.isalnum()), "a")
        if ra and not (chu.isupper() or chu.isdigit()):
            ra[-1] += " " + manh
        elif manh:
            ra.append(manh)
    return ra


def bang_cho_nhom(ten: str, mau: re.Pattern) -> bool:
    """Bảng soạn RIÊNG cho nhóm («Phụ nữ tuổi sinh đẻ đang mắc bệnh mạn: chuẩn bị gì trước khi có thai…»), khác bảng chỉ kê «thai kỳ» trong danh sách nội dung."""
    ten = unicodedata.normalize("NFC", ten or "")
    return bool(re.match(r"\s*(?:phụ nữ|người (?:đang )?(?:mang thai|có thai|cho con bú)|thai (?:phụ|kỳ)|có thai|mang thai)", ten, re.I) and mau.search(_RE_NGOAI_NHOM.sub(" ", ten)))


def cau_ve_nhom(the: dict, mau: re.Pattern) -> list[str]:
    """Những câu trong thẻ (khuyến cáo rồi tới phần thực hành) có nhắc nhóm, nguyên văn, không trùng."""
    pr = the.get("practice") if isinstance(the.get("practice"), dict) else {}
    ra: list[str] = []
    for o in (the.get("recommendation"), pr.get("safety"), pr.get("action"), pr.get("flag"), pr.get("monitoring")):
        for cau in tach_cau(o):
            if mau.search(_RE_KHONG_VE_THAI.sub(" ", cau)) and cau not in ra:
                ra.append(cau)
    return ra


def tu_bang_tien_luong(the: dict) -> bool:
    src = the.get("source") if isinstance(the.get("source"), dict) else {}
    return bool(_RE_TEN_TIEN_LUONG.search(unicodedata.normalize("NFC", str(src.get("title") or ""))))


def xep(cau_hoi: str, cards: list[dict], ung_vien: list[int], giu_het: bool = False) -> list[tuple[int, dict]]:
    """Xếp ứng viên của bộ khớp cũ (vị trí trong `cards`) cùng ứng viên thêm theo tên chủ đề, tốt nhất trước.

    Trả [(vị trí, {'_dung_y', '_diem_y', '_chu_de_rieng', '_tu'})]; `_tu` = từ nội dung khớp, để màn hình nói vì sao thẻ được chọn.
    `giu_het` = không bỏ thẻ kém xa thẻ đầu: nơi gọi cần danh sách để đi qua nhiều chủ đề, không phải ba thẻ để đọc."""
    pt = phan_y(cau_hoi)
    if not pt["nd"]:
        return [(i, {"_dung_y": True, "_diem_y": 1.0, "_chu_de_rieng": True, "_chu_de_so": "", "_tu": []}) for i in ung_vien]
    d = 1 if pt["co_dau"] else 0
    cm = _chi_muc(cards, d)
    k = d
    nang = {x[k]: cm.nang(x[k], d) for x in pt["nd"]}
    chu = chu_nguoi_hoi(cau_hoi, k)
    tong = sum(nang.values()) or 1.0
    hiem = {x for x in nang if cm.df_the[d].get(x, 0) <= 0.03 * len(cards)}
    kem = [(a[k], b[k]) for a, b in pt["kem"]]
    tien_to = _TIEN_TO_CHUAN if d else _TIEN_TO_GAP
    # «viêm gan C», «típ 2», «vitamin D»: chữ cái hay số đứng cuối quyết định bệnh nào — thẻ phải viết đúng cặp ấy.
    # «sốt xuất huyết» là MỘT bệnh: thẻ xuất huyết não có nhắc sốt không phải câu trả lời.
    # «TSH tăng nhẹ, FT4 bình thường»: chữ «tăng» thuộc về TSH đứng trước, nên «tăng FT4» không phải tên bệnh; thẻ phải viết «TSH tăng». Kho viết cặp nào nhiều hơn
    # thì chữ ấy thuộc về bên đó.
    ve_trai = {cp: ben for cp in kem if cp[0] in tien_to for ben in kem if ben[1] == cp[0] and cm.df_cap[d].get(ben, 0) > cm.df_cap[d].get(cp, 0)}
    phai_co = {ve_trai.get(cp, cp) for cp in kem if cp[0] in tien_to}
    doi_nghia = phai_co | {cp for cp in kem if (len(cp[1]) == 1 and cp[1] != "u") or cp in _CAP_LIEN[d]}
    ghep = [cp for cp in kem if cm.df_cap[d].get(cp, 0) >= 1 or cp in doi_nghia]
    muc_do = _MUC_DO_CHUAN if d else _MUC_DO_GAP
    goc = [x[k] for x in tach(cau_hoi)]
    kem_goc = list(dict.fromkeys(zip(goc, goc[1:])))
    hoi_chuan = _thay_viet(cau_hoi)
    khac = [(m, thay, {x[k] for x in tach(" ".join(h.group(0) for h in hoi.finditer(hoi_chuan)))} & set(nang)) for hoi, m, thay in _TEN_KHAC if hoi.search(hoi_chuan)]
    ten_khop = {ten: _khop_ten(pt, tt, cm, d, next((tu for m, _t, tu in khac if tu and m.search(_phan_dau_ten(ten))), set())) for ten, tt in cm.ten.items()}
    thay_ten = {x for _m, thay, tu in khac if thay for x in tu}
    cu = set(ung_vien)
    co_rieng = [(sum(nang[x] for x in v[0]), ten) for ten, v in ten_khop.items() if v[0] and v[1]]
    chu_de_so = max(co_rieng, default=(0, ""))
    chu_de_so = chu_de_so[1] if chu_de_so[0] >= 0.5 * tong or any(ten_khop[t_][0] and khac for _n, t_ in co_rieng) else ""
    ten_thuoc = {x[k] for x in pt["nd"] if x[0] in _MAY_THO or _RE_Y_THE["thuoc"].fullmatch(unicodedata.normalize("NFC", x[1]))}
    dac_trung = hiem or set(nang)
    hoi_dau_tay = bool(_RE_HOI_DAU_TAY.search(unicodedata.normalize("NFC", cau_hoi)))
    hoi_chon = bool(_RE_HOI_CHON.search(unicodedata.normalize("NFC", cau_hoi)))
    hoi_tl = "tien_luong" in pt["y"] or bool(_RE_HOI_TIEN_LUONG.search(unicodedata.normalize("NFC", cau_hoi)))
    hoi_may = bool(_RE_HOI_MAY_THUOC.search(unicodedata.normalize("NFC", cau_hoi)))
    hoi_nen = bool(_RE_HOI_NEN.search(unicodedata.normalize("NFC", cau_hoi)))
    hoi_dich = bool(_RE_HOI_DICH.search(unicodedata.normalize("NFC", cau_hoi)))
    hoi_ks_phong = bool(_RE_KS_DU_PHONG.search(unicodedata.normalize("NFC", cau_hoi)))
    hoi_cam = bool(_RE_HOI_CAM.search(unicodedata.normalize("NFC", cau_hoi)))
    # «viêm phổi … kháng sinh ngoại trú» hỏi CHỌN kháng sinh nào; hỏi mấy ngày hay bao lâu là câu khác.
    hoi_ks = (not pt["y"] or bool(_RE_HOI_KS_NAO.search(cau_hoi))) and bool(_RE_HOI_KS.search(cau_hoi)) and not re.search(r"bao lâu|mấy (?:ngày|tuần)|có (?:cần|nên|phải)|bao lau|may (?:ngay|tuan)|co (?:can|nen|phai)", cau_hoi, re.I)
    hoi_tc = nhom_trieu_chung(cau_hoi)
    hoi_nhip = bool(pt["y"] & {"theo_doi", "sang_loc"}) and bool(_RE_HOI_NHIP.search(unicodedata.normalize("NFC", cau_hoi)))
    hoi_han = not hoi_nhip and bool(pt["y"] & _HO_DIEU_TRI) and bool(_RE_HOI_NHIP.search(unicodedata.normalize("NFC", cau_hoi)))
    # Gọi đích danh thuốc thì thẻ về thuốc ấy là câu trả lời — trừ khi người hỏi cần thứ KHÁC với việc dùng nó: thuốc thay thế, con số liều, cách ngừng.
    ten_du_y = pt["y"] <= _Y_CHUNG | {"theo_doi", "tranh", "du_phong"}
    nhom_cam = [m for m in pt["nhom"] if m in NHOM_CAM_THUOC]
    xet = []
    for ten, ds in cm.theo_ten.items():
        trong_ten, o_dau, so_cap = ten_khop[ten]
        gon = len(trong_ten) / max(1, cm.ten[ten]["so"]) if o_dau else 0.0
        for i in ds:
            c = cards[i]
            la_cu = i in cu
            t = cm.the[i]
            if not la_cu and not (trong_ten and (o_dau or so_cap)):
                # Tên chủ đề không trùng: chỉ nhận thẻ mà TIÊU ĐỀ tự chứa gần đủ điều được hỏi, và chỉ khi câu hỏi có nêu việc cần làm. Gõ trơ một tên bệnh mà sổ không
                # có chủ đề ấy («tiền đái tháo đường») thì câu trả lời đúng là «chưa giám sát», không phải một thẻ của bệnh khác có nhắc tên nó.
                if not pt["y"] or sum(nang[x] for x in nang if x in t["td"][d][0]) < NGUONG_PHU_TIEU_DE * tong:
                    continue
            # Cùng lẽ ấy với thẻ bộ khớp cũ đưa sang nhờ QUẦN THỂ: thẻ gan nhiễm mỡ viết «người đái tháo đường típ 2 hoặc tiền đái tháo đường» không phải thẻ về
            # tiền đái tháo đường. Chữ đứng trước đổi nghĩa tên bệnh thì cặp ấy phải ở tiêu đề thẻ hoặc ở tên chủ đề.
            du_ks = {_CAP_KHANG_SINH[d]} if _RE_TEN_KHANG_SINH.search(str(c.get("topic") or "")) and not _RE_THE_PHONG.search(str(c.get("topic") or "")) else set()
            if la_cu and not pt["y"] and any(cp not in du_ks and cp not in t["td"][d][1] and cp not in cm.ten[ten]["ca"][d][1] for cp in phai_co):
                continue
            (td, cap_td), (rec, cap_rec), (qt, cap_qt) = t["td"][d], t["rec"][d], t["qt"][d]
            # Gõ trơ vài chữ mà cả tiêu đề lẫn tên chủ đề không có chữ nào trong đó: thẻ chỉ kê chúng trong quần thể («yếu tố khởi phát: cường giáp, hậu phẫu»).
            if la_cu and not pt["y"] and not trong_ten and not (set(nang) & td):
                continue
            tdk = [x[k] for x in t["tdl"]]
            # Tên dashboard gộp nhiều bệnh («viêm gan B, viêm gan C, MASLD, viêm tuỵ…») không chứng minh thẻ nói về bệnh đang hỏi: thẻ phải tự nhắc.
            cap_ten = [cp for cp in kem if cp[0] in trong_ten and cp[1] in trong_ten]
            tu_nhac = any(cp in cap_td or cp in cap_rec or cp in cap_qt for cp in cap_ten) if cap_ten else bool(trong_ten & (td | qt | rec))
            ten_du = (o_dau and gon >= 0.5 and not khac) or tu_nhac
            phu = {x: (1.0 if x in td else 0.8 if x in trong_ten and ten_du and (khac or x in cm.ten[ten]["chinh"][d]) else 0.5 if x in rec else 0.45 if x in qt else 0.0)
                   for x in nang}
            # Tiêu đề gọi đích danh một kháng sinh («ceftriaxon 1 g») là đã nói về «kháng sinh» mà không cần viết hai chữ ấy.
            for x in _CAP_KHANG_SINH[d] if du_ks else ():
                if x in phu:
                    phu[x] = max(phu[x], 0.8)
            B = sum(nang[x] * v for x, v in phu.items()) / tong
            du = all(phu[x] > 0 for x in hiem) and sum(nang[x] for x, v in phu.items() if v > 0) / tong >= NGUONG_PHU_CHU_DE
            # Từ ghép của câu hỏi có đủ hai vế ở thẻ thì phải KỀ nhau ở đâu đó trong thẻ («huyết áp … mục tiêu» khác «áp mục»).
            # Chỉ xét cặp là từ ghép THẬT của kho (có thẻ viết kề nhau): «MMR tự kỷ» là hai khái niệm đặt cạnh nhau trong câu hỏi, không phải từ ghép.
            roi = [cp for cp in ghep if cp not in cap_td and cp not in du_ks and (cp not in cap_rec or cp in doi_nghia)
                   and ((cp not in doi_nghia and cp[0] not in trong_ten and cp[1] not in trong_ten) or (cp in doi_nghia and cp not in cap_td and cp not in cap_qt and not _mot_minh(cp, cm.ten[ten]["ca"][d][1])))]
            # Chữ chỉ mức độ («đau lưng cấp») chỉ cần có mặt. Và khi tiêu đề đã viết nguyên một từ ghép HIẾM HƠN của câu hỏi («cường aldosteron») thì từ
            # ghép thường hơn («kali máu») được phép nằm rời.
            # Cặp chỉ tình cờ đứng cạnh nhau ở chỗ nối hai khái niệm («giai đoạn cuối | chăm sóc») cũng vậy, khi mỗi vế đã nằm trong một từ ghép nguyên hoặc là
            # từ đặc trưng, hoặc hai vế chỉ cách nhau vài chữ ở tiêu đề («nhịp xoang nhanh»).
            nguyen_ds = [cp for cp in ghep if cp in cap_td or cp in cap_rec]
            nguyen = min((cm.df_cap[d].get(cp, 0) for cp in nguyen_ds if cp in cap_td), default=0)
            neo = {x for cp in nguyen_ds for x in cp} | {x for x in td if x in nang and cm.df_the[d].get(x, 0) <= 0.01 * len(cards)}
            roi = [cp for cp in roi if not (cp not in doi_nghia and {cp[0], cp[1]} <= td | rec
                                            and (cp[1] in muc_do or 0 < nguyen < cm.df_cap[d].get(cp, 0) or (cp[0] in neo and cp[1] in neo) or _gan_nhau(cp, tdk)))]
            A = sum(nang[x] for x in trong_ten) / tong * (1.0 if o_dau else 0.5)
            Y = diem_y(c, pt["y"], goi_ten_can_thiep=ten_du_y and bool(ten_thuoc) and ten_thuoc <= td)
            tieu_de = str(c.get("topic") or "")
            # Thẻ chỉ nói về nhóm NGƯỢC LẠI (có ↔ không triệu chứng) không trả lời câu này, dù trùng mọi chữ còn lại.
            qt_the = (c.get("pico") or {}).get("population") if isinstance(c.get("pico"), dict) else ""
            the_tc = (nhom_trieu_chung(tieu_de) or nhom_trieu_chung(str(qt_the or ""))) if hoi_tc else frozenset()
            nguoc_nhom = (bool(the_tc) and not hoi_tc & the_tc) or nguoc_phoi_nhiem(cau_hoi, tieu_de)
            if not la_cu and (not du or roi or nguoc_nhom or Y < NGUONG_Y):
                continue
            rieng = bool(trong_ten) and o_dau
            nhom_ok = [bool(m.search("%s %s %s" % (tieu_de, qt_the, str(c.get("recommendation") or "")[:400]))) for m in pt["nhom"] if m not in NHOM_CAM_THUOC]
            # «Trừ… thai kỳ» là loại nhóm ấy ra, không phải nhắc tới để trả lời cho họ.
            cho_nhom = [viet_cho_nhom(c, m) for m in nhom_cam]
            nhom_ok += [ok or any(m.search(_RE_LOAI_TRU.sub(" ", x)) for x in cau_ve_nhom(c, m)) for m, ok in zip(nhom_cam, cho_nhom)]
            tac_hai = bool(_RE_TAC_HAI.search(tieu_de)) and not (ten_thuoc and ten_thuoc <= td)
            # Thẻ có thật sự NÓI VỀ điều được hỏi không: chủ đề của nó, hoặc từ đặc trưng nhất của câu hỏi nằm ở đầu tiêu đề (không phải nhắc thoáng ở cuối).
            bo = len(tach(_RE_DAN_NGUON.match(tieu_de).group(0))) if _RE_DAN_NGUON.match(tieu_de) else 0
            dau_the = next((n if n <= 8 else n - bo for n, x in enumerate(tdk) if (n <= 8 or n >= bo) and (x in dac_trung or (n + 1 < len(tdk) and (x, tdk[n + 1]) in ghep))), 99)
            chu_the = rieng or ((dau_the <= 8 or set(nang) <= td) and all(nhom_ok) and (not tac_hai or "tranh" in pt["y"]))
            dau_ten = _phan_dau_ten(ten)
            sach = _RE_GOM.sub(" ", tieu_de)                  # «gồm người ≥65 tuổi, thai kỳ» là mở rộng, không phải bối cảnh riêng
            boi_canh = sum(1 for m in _BOI_CANH if not m.search(cau_hoi) and (m.search(sach) and not m.search(dau_ten) if rieng else m.search(sach + " " + dau_ten)))
            con_lai = [x for x in nang if x not in trong_ten]
            tieu_de_con = sum(nang[x] for x in con_lai if x in td) / tong if con_lai else 0.0
            cum_y_nguyen = sum(cp in cap_td for cp in kem_goc) / len(kem_goc) if kem_goc else 0.0      # đúng cụm người hỏi viết
            diem = (0.15 * cum_y_nguyen + 1.0 * A + 1.0 * B + 1.1 * Y + 0.35 * tieu_de_con + 0.25 * min(1.0, gon) + _QD.get(str(c.get("decision")), 0.0)
                    + _MUC.get(str(c.get("gradeLevel")), 0.0) - 0.2 * min(2, boi_canh)
                    + (0.15 if hoi_chon and _RE_CHON.search(tieu_de) else 0.0) - ((0.4 if hoi_chon else 0.15) if tac_hai and "tranh" not in pt["y"] else 0.0)
                    + ((0.35 if _RE_DAU_TAY.search(tieu_de) else 0.25 if _RE_DAU_TAY.search(str(c.get("recommendation") or "")) else 0.0) if hoi_dau_tay else 0.0) - (0.15 if _RE_VE_HUONG_DAN.search(tieu_de) else 0.0) - (0.12 if "tranh" not in pt["y"] and _RE_AM.search(tieu_de) else 0.0) - 0.3 * bool(roi) - 0.2 * nhom_ok.count(False))
            # Hỏi «bao lâu một lần»: thẻ có ghi nhịp đứng trước. Hỏi về một nhóm người bệnh: thẻ viết CHO nhóm ấy (có ở tiêu đề) đứng trước thẻ chỉ nhắc nhóm trong khuyến cáo.
            diem += (0.35 if hoi_nhip and _RE_NHIP.search("%s %s" % (tieu_de, c.get("recommendation") or "")) else 0.0) + (0.35 if hoi_han and _RE_HAN.search(tieu_de) else 0.0) + 0.3 * sum(bool(m.search(tieu_de)) for m in pt["nhom"]) + 0.3 * _nhac_tuoi(tieu_de, pt["tuoi"])
            diem -= PHAT_BANG_TIEN_LUONG * (not hoi_tl and c.get("decision") != "apply" and tu_bang_tien_luong(c))
            diem -= PHAT_BANG_NHOM_RIENG * bang_nhom_rieng(dau_ten, cau_hoi)
            # Câu gọi đích danh một thuốc: tên bảng hay một câu cuối khuyến cáo có nhắc thuốc ấy chưa làm nên thẻ về nó («béo phì dùng semaglutide»).
            diem -= PHAT_KHONG_NEU_THUOC * (bool(ten_thuoc) and not ten_thuoc & td)
            diem -= 0.5 * (hoi_dich and bool(_RE_KHONG_DAT_DICH.search(tieu_de)))
            diem += 0.35 * (hoi_may and bool(_RE_THE_MAY_THUOC.search(tieu_de))) + 0.25 * (hoi_nen and bool(_RE_THE_NEN.search(tieu_de)))
            diem += 0.2 * ("tranh" in pt["y"] and bool(_RE_TRANH_RO.search(tieu_de))) - 0.15 * (hoi_chon and bool(_RE_THE_KHI_NAO.search(tieu_de)))
            diem += 0.35 * (hoi_cam and ten_thuoc <= td and bool(_RE_THE_CAM.search(tieu_de)))
            dung = Y >= NGUONG_Y and du and not roi and chu_the and not nguoc_nhom and bool(set(nang) - _CHU_LOAI[k])
            if dung and pt["y"] & _HO_DIEU_TRI and not re.search(r"dưới lâm sàng|duoi lam sang", cau_hoi, re.I) and _the_khac_benh(t["tdl"], kem, k):
                dung = False
            # Hỏi chọn thuốc nào mà thẻ không gọi tên thuốc nào: chỉ nêu dùng bao lâu, hay chỉ nói có nên dùng kháng sinh không.
            if dung and (hoi_ks or (hoi_chon and _RE_HAN.search(tieu_de))) and not _RE_CHON.search(tieu_de) and not _RE_TEN_THUOC.search("%s %s" % (tieu_de, c.get("recommendation") or "")):
                dung = False
            if dung and hoi_ks and _RE_THE_CAY.search(tieu_de):
                dung = False
            # Hỏi chọn kháng sinh mà thẻ «Chưa đủ» chỉ nhắc tên thuốc để dặn đừng chép theo: không phải câu trả lời.
            if dung and hoi_ks and c.get("decision") == "notyet":
                dung = False
            # Hỏi dùng thuốc gì mà thẻ nói về mổ, không gọi tên thuốc nào ở tiêu đề.
            if dung and hoi_chon and not _RE_VE_PHAU_THUAT.search(cau_hoi) and _RE_VE_PHAU_THUAT.search(tieu_de) and not _RE_TEN_THUOC.search(tieu_de):
                dung = False
            if dung and hoi_ks_phong and not _RE_KS_DU_PHONG.search("%s %s" % (tieu_de, c.get("recommendation") or "")):
                dung = False
            if dung and "du_phong" not in pt["y"] and pt["y"] and cm.chi_noi_phong(i, kem, d):
                dung = False
            if not all(nhom_ok):        # câu hỏi nêu nhóm người bệnh (cao tuổi, có thai, trẻ em): thẻ không nhắc nhóm ấy ở đâu cả thì chưa trả lời đúng người
                dung = False
            # Từ được hỏi có ngay ở tiêu đề thẻ hoặc ở bệnh chính của dashboard, chứ không chỉ nhắc trong khuyến cáo.
            o_tieu_de = {x for x in nang if x in td or (x in trong_ten and (x in cm.ten[ten]["chinh"][d] or x in thay_ten))}
            diem += 0.25 * (len(o_tieu_de) == len(nang)) + 0.15 * (dau_the <= 8)
            # Mức lạc đề của một thẻ khác ý: thiếu từ hay từ ghép bị tách rời · từ ghép không nguyên ở tiêu đề · điều được hỏi chỉ nhắc ở cuối tiêu đề.
            thieu_tu = any(v == 0 and x not in muc_do for x, v in phu.items())      # một từ được hỏi không có ở đâu trong thẻ
            phu_tron = dung and set(nang) <= td
            lac = (not du or bool(roi), not all(cp in cap_td or cp in cap_ten for cp in ghep), not rieng and dau_the > 8)
            xet.append((dung, diem, str(c.get("date_added") or ""), i, {"_dung_y": dung, "_diem_y": round(Y, 2), "_chu_de_rieng": rieng, "_chu_de_so": chu_de_so,
                                                                          "_tu": [chu.get(x, x) for x, v in phu.items() if v > 0]}, o_tieu_de, lac, thieu_tu, phu_tron,
                        2 if not all(cho_nhom) else 0 if rieng or all(bang_cho_nhom(ten, m) for m in nhom_cam) else 1))
    xet.sort(key=lambda x: x[2], reverse=True)
    # Trong các thẻ khác ý, thẻ nói về ĐÚNG THỨ được hỏi đứng trước, rồi mới tới điểm: «sốt xuất huyết khi nào nhập viện» không được đưa lên đầu một thẻ viêm mạch
    # có nhắc sốt và xuất huyết, dù thẻ ấy nói về nhập viện.
    hoi_tre_em = bool(_RE_TRE_EM.search(unicodedata.normalize("NFC", cau_hoi)))
    # Có thẻ đúng ý mà TIÊU ĐỀ chứa đủ mọi từ được hỏi thì thẻ thiếu hẳn một từ phải đứng sau nó: «ra máu âm đạo» từng ra thẻ viêm âm đạo (không có chữ «máu»;
    # chữ «ra» là của «nhận ra») trước thẻ «Ra máu âm đạo sau 12 tháng mất kinh» (đo 24/12/2026).
    co_phu_tron = any(x[8] for x in xet)
    # Người mang thai, cho con bú: thẻ viết riêng cho họ, thuộc bảng của bệnh được hỏi hay bảng soạn riêng cho họ, đứng trước thẻ của người bệnh chung dù khớp ít chữ hơn.
    # Thẻ của bệnh KHÁC thì chỉ vượt lên khi không kém xa: «tăng huyết áp thai kỳ» không được ra thẻ hydroxychloroquin của lupus trước thẻ ghi thuốc hạ áp nào bị cấm.
    cao_nhat = max((x[1] for x in xet if x[0]), default=0.0)
    xet.sort(key=lambda x: (not x[0], bool(nhom_cam) and (x[9] > 1 or (x[9] == 1 and x[1] < cao_nhat - KEM_XA)), not hoi_tre_em and rieng_tre_em(cards[x[3]]), co_phu_tron and x[7], 0 if x[0] else x[6], -x[1]))
    if xet and xet[0][0] and not giu_het:         # đã có câu trả lời đúng ý: thẻ khác ý hay kém xa thẻ đầu chỉ làm nhiễu ba chỗ hiển thị
        nguong = (cao_nhat if nhom_cam else xet[0][1]) - KEM_XA
        dau = xet[0][5]
        xet = [x for x in xet if x[0] and ((x[1] >= nguong and dau <= x[5]) or (nhom_cam and x[9] == 0))]
    return [(x[3], x[4]) for x in xet]
