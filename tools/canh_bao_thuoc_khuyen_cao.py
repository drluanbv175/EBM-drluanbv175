#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NỐI CẢNH BÁO THUỐC VỚI KHUYẾN CÁO ĐANG DÙNG THUỐC ĐÓ (23/12/2026). CHỈ ĐỌC.

Bác sĩ 23/12/2026 duyệt «Làm cả hai»: chạy thật kênh cảnh báo FDA, EMA và nối cảnh báo với khuyến cáo. Trước đó hai kho nằm cạnh nhau mà
không ai so: cảnh báo vào `medical_ebm.db` của repo y khoa và hiện một lần ở báo cáo tuần; khuyến cáo nằm trong dashboard. Cơ quan quản lý
đổi nhãn một thuốc thì không gì chỉ ra khuyến cáo nào đang bảo dùng thuốc đó.

Công cụ chỉ ĐẶT CẠNH: cảnh báo → tên thuốc → khuyến cáo hiện hành có thuốc ấy. Không kết luận khuyến cáo sai, không đổi `decision`, không gợi
ý đổi thuốc hay liều. Việc «khuyến cáo đã nói tới nguy cơ này chưa» phải có người đọc rồi ghi bằng `--ghi-doi-chieu`.

Luật:
  1. Chỉ cảnh báo về CÁCH DÙNG. Thu hồi lô, lỗi chất lượng, hàng giả là việc của kho thuốc nên chỉ đếm. Tín hiệu đếm FAERS không phải cảnh
     báo của cơ quan quản lý nên không vào.
  2. Phân loại ngoại trú/bệnh viện dùng ĐÚNG bộ lọc của báo cáo tuần (`app/reports/an_toan_thuoc_ngoai_tru.py`), không có bộ thứ hai. Thuốc bộ
     lọc xếp «bệnh viện» hoặc «chưa rõ» vẫn hiện khi kho CÓ khuyến cáo dùng nó, kèm nhãn; ví dụ sắt truyền tĩnh mạch cho người suy tim.
  3. Khớp theo tên hoạt chất, kể cả tên khác của cùng chất, và theo nhóm khi cảnh báo nói về cả nhóm. Cảnh báo về một hoạt chất mà khuyến
     cáo chỉ ghi tên nhóm thì đếm riêng. Từ quá chung («vắc xin», «dược liệu») không đủ để khớp.
  4. Khuyến cáo «tránh, ngừng, không dùng» thuốc đó được tách khỏi khuyến cáo đang bảo dùng.
  5. Không đọc được kho cảnh báo, danh mục thuốc hay dashboard ⇒ «chưa đo được», không bao giờ «không có cảnh báo nào liên quan».

Dùng:  python3 tools/canh_bao_thuoc_khuyen_cao.py                     # bảng cảnh báo ↔ khuyến cáo, 180 ngày
       python3 tools/canh_bao_thuoc_khuyen_cao.py --ghi               # thêm ảnh chụp cho Hòm thư và hòm việc
       python3 tools/canh_bao_thuoc_khuyen_cao.py --tep <chữ>         # chỉ dashboard có chữ này trong tên, dùng lúc dựng bản nối tiếp
       python3 tools/canh_bao_thuoc_khuyen_cao.py --chi-tiet <mã>     # in nguyên văn các khuyến cáo để đọc đối chiếu
       python3 tools/canh_bao_thuoc_khuyen_cao.py --ghi-doi-chieu <mã> --ket-luan da_co|can_bo_sung|khong_lien_quan|xong --ghi-chu "…"
Mã thoát: 0 đo được · 1 ảnh chụp cũ (`--kiem`) · 2 sai tham số · 3 không đo được.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import importlib.util
import json
import os
import re
import sqlite3
import subprocess
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

GOC = Path(__file__).resolve().parents[1]
if str(GOC / "tools") not in sys.path:
    sys.path.insert(0, str(GOC / "tools"))

SCHEMA = "canh-bao-thuoc-khuyen-cao/1"
TEN_ANH = "canh-bao-thuoc-khuyen-cao.json"
TEN_SO = "canh-bao-thuoc-da-doi-chieu.jsonl"
SO_NGAY = 180
BIEN_DA_CHUYEN = "_EBM_CBKC_DA_CHUYEN_VENV"  # chặn chạy lại vô hạn khi chính venv cũng thiếu gói
HAN_CHAY_LAI = 180  # giây
TRAN_CHU_DE = 4              # số vấn đề nêu tên cho mỗi cảnh báo ở Hòm thư
KET_LUAN = {"da_co": "khuyến cáo đã nói tới nguy cơ này", "can_bo_sung": "cần bổ sung, chờ bác sĩ duyệt",
            "khong_lien_quan": "không chạm tới cách dùng trong khuyến cáo", "xong": "đã bổ sung"}
CO_QUAN = {"feed_fda_dsc": "FDA", "feed_fda_medwatch": "FDA", "feed_fda_recalls": "FDA", "feed_ema_dhpc": "EMA", "feed_mhra_dsu": "MHRA",
           "feed_cgd_vn": "Trung tâm DI và ADR Quốc gia"}

# Tên khác của cùng một hoạt chất (gốc từ, khớp ở đầu từ).
DONG_NGHIA = (("paracetamol", "acetaminophen"), ("salbutamol", "albuterol"), ("rifampicin", "rifampin"), ("glibenclamid", "glyburid"),
              ("ciclosporin", "cyclosporin"), ("aciclovir", "acyclovir"), ("ursodeoxycholic", "ursodiol", "UDCA"), ("valproat", "valproic"),
              ("mesalazin", "mesalamin"), ("cefalexin", "cephalexin"), ("thiamazol", "methimazol"), ("clomifen", "clomiphen"),
              ("xuyên tâm liên", "andrographis"), ("folic", "folat"), ("nitroglycerin", "glyceryl trinitrat"), ("vitamin d", "cholecalciferol"),
              ("clorpheniramin", "chlorpheniramin"), ("prednisolon", "prednison"))
# Nhóm: (tên hiện ra, cách cảnh báo gọi CẢ NHÓM, cách khuyến cáo gọi nhóm hoặc thành viên, cách nhận một hoạt chất thuộc nhóm).
_NHOM = (
    ("đồng vận GLP-1", r"glp-?\s?1|glp-like peptide", r"GLP-?\s?1|\w+glutid|tirzepatid", r"\w+glutide?|tirzepatide?|exenatide?"),
    ("ức chế bơm proton", r"proton[- ]pump|bơm proton|\bPPIs?\b", r"bơm proton|\bPPIs?\b|\w{2,}prazol", r"\w{2,}prazole?"),
    ("statin", r"(?<!\w)statins?\b", r"statin", r"\w{2,}statin"),
    ("ức chế men chuyển", r"ACE[- ]?inhibitor|ức chế men chuyển|\bACEi\b", r"ức chế men chuyển|ƯCMC|\bACE-?i\b|\w{2,}pril\b", r"\w{2,}pril"),
    ("chẹn thụ thể angiotensin", r"angiotensin (?:II )?receptor|chẹn thụ thể angiotensin|sartans?\b", r"chẹn thụ thể|\bARB\b|\w{2,}sartan", r"\w{2,}sartan"),
    ("ức chế SGLT2", r"SGLT-?2", r"SGLT-?2|\w+gliflozin", r"\w+gliflozin"),
    ("ức chế DPP-4", r"DPP-?4", r"DPP-?4|\w+gliptin", r"\w+gliptin"),
    ("thuốc chống trầm cảm", r"antidepressant|chống trầm cảm|\bSSRIs?\b|\bSNRIs?\b|serotonin reuptake|tái hấp thu serotonin",
     r"chống trầm cảm|\bSSRIs?\b|\bSNRIs?\b|sertralin|escitalopram|citalopram|fluoxetin|paroxetin|venlafaxin|duloxetin|mirtazapin|bupropion|"
     r"amitriptylin|nortriptylin|trazodon", r"sertraline?|escitalopram|citalopram|fluoxetine?|paroxetine?|venlafaxine?|duloxetine?|mirtazapine?|"
     r"bupropion|amitriptyline?|nortriptyline?|trazodone?|fluvoxamine?"),
    ("thuốc chống loạn thần", r"antipsychotic|chống loạn thần", r"chống loạn thần|olanzapin|quetiapin|risperidon|aripiprazol|haloperidol|clozapin",
     r"olanzapine?|quetiapine?|risperidone?|aripiprazole?|haloperidol|clozapine?"),
    ("NSAID", r"\bNSAIDs?\b|non-?steroidal|chống viêm không steroid", r"\bNSAIDs?\b|chống viêm không steroid|ibuprofen|naproxen|diclofenac|meloxicam|"
     r"etoricoxib|celecoxib|indomethacin|ketorolac", r"ibuprofen|naproxen|diclofenac|meloxicam|\w+coxib|indomethacin|ketorolac|ketoprofen|piroxicam"),
    ("fluoroquinolon", r"fluoroquinolone?s?|quinolone?s?", r"quinolon|\w+floxacin", r"\w+floxacin"),
    ("benzodiazepin", r"benzodiazepine?s?", r"benzodiazepin|diazepam|lorazepam|alprazolam|clonazepam|bromazepam",
     r"diazepam|lorazepam|alprazolam|clonazepam|bromazepam"),
    ("corticosteroid", r"corticosteroids?|glucocorticoids?|corticoid", r"corticosteroid|glucocorticoid|corticoid|\w*prednisolon|prednison|dexamethason|"
     r"hydrocortison", r"\w*prednisolone?|prednisone?|dexamethasone?|hydrocortisone?"),
    ("progestogen", r"progestogens?|progestins?|progestogen", r"progestogen|progestin|progesteron|\w+gestrel|drospirenon|dydrogesteron|cyproteron",
     r"\w+gestrel|drospirenone?|dydrogesterone?|cyproterone?|medroxyprogesterone?|nomegestrol|chlormadinone?|medrogestone?|promegestone?"),
    ("ức chế JAK", r"JAK[- ]inhibitor|janus kinase|ức chế JAK", r"ức chế JAK|\bJAK\b|\w+citinib", r"\w+citinib"),
    ("opioid", r"opioids?", r"opioid|morphin|tramadol|oxycodon|codein|fentanyl|tapentadol", r"morphine?|tramadol|oxycodone?|codeine?|fentanyl|tapentadol"),
    ("chống đông đường uống trực tiếp", r"\bDOACs?\b|\bNOACs?\b|direct oral anticoagulant", r"\bDOACs?\b|\bNOACs?\b|\w+xaban|dabigatran",
     r"\w+xaban|dabigatran"),
    ("gabapentinoid", r"gabapentinoids?", r"gabapentin|pregabalin", r"gabapentin|pregabalin"),
    ("sắt truyền tĩnh mạch", r"ferric (?:carboxymaltose|derisomaltose)|iron sucrose|intravenous iron|sắt (?:tiêm|truyền)",
     r"carboxymaltos|derisomaltos|sắt (?:truyền )?(?:đường )?tĩnh mạch|sắt (?:tiêm|truyền)|\bFCM\b", r"(?!x)x"),
    ("kháng sinh nhóm macrolid", r"macrolides?", r"macrolid|azithromycin|clarithromycin|erythromycin", r"azithromycin|clarithromycin|erythromycin|roxithromycin"),
)
NHOM = tuple((ten, re.compile(a, re.I), re.compile(b, re.I), re.compile(r"(?<!\w)(?:" + c + r")\b", re.I)) for ten, a, b, c in _NHOM)
# Vắc xin: chữ «vắc xin» quá chung ⇒ phải trùng tác nhân.
KHANG_NGUYEN = ((r"chikungunya|ixchiq", r"chikungunya"), (r"\bHPV\b|papilloma", r"\bHPV\b"), (r"zoster|shingles|zona", r"zona|zoster"),
                (r"influenza|\bflu\b|cúm", r"\bcúm\b"), (r"pneumococ|phế cầu", r"phế cầu"), (r"covid|sars-cov-2", r"covid"),
                (r"hepatitis B|viêm gan (?:vi ?rút )?B", r"viêm gan (?:vi ?rút )?B"), (r"\bRSV\b|syncytial|hợp bào", r"\bRSV\b|hợp bào"),
                (r"dengue", r"dengue|sốt xuất huyết"), (r"measles|sởi", r"sởi"), (r"rabies|bệnh dại", r"bệnh dại"),
                (r"meningococ|não mô cầu", r"não mô cầu"))
_VAC_XIN = re.compile(r"vaccin|vắc[ -]?xin|live attenuated|tiêm chủng|tiêm ngừa", re.I)
# Từ danh mục dùng để LỌC báo cáo tuần, quá chung để KHỚP với khuyến cáo.
QUA_CHUNG = frozenset({"vaccine", "vaccination", "vắc xin", "vắc-xin", "live attenuated", "dược liệu", "herbal", "contracepti", "tránh thai", "menopaus",
                       "hormone replacement", "nicotin", "lợi tiểu", "estrogen", "iron", "ferrous"})
_THEM_TEN = re.compile(r"(?<!\w)(\w{4,}(?:mab|nib|cept))\b", re.I)          # kháng thể đơn dòng, ức chế kinase: đuôi tên quốc tế
_HOAT_CHAT_EMA = re.compile(r"Active substance: ?([^·]+)")
_CHONG = re.compile(r"không (?:nên |được |khởi trị |tự |dùng|kê|cho|phối hợp|thêm|bắt đầu)|\btránh|ngừng|dừng|chống chỉ định|đừng|không còn", re.I)
_CAT_VE = re.compile(r"[.;:\n—–(]|, (?:nhưng|còn|thay)")


_VO_MEDWATCH = re.compile(r"^\s*medwatch alert\s*:|[:\-–]\s*(?:fda )?(?:drug )?safety communication\s*$")
_TRONG_NGOAC = re.compile(r"\(([a-z][a-z-]{5,})(?: [a-z]+)?\)")                # «Duvyzat (givinostat)»: tên quốc tế viết thường trong ngoặc
_KHONG_LA_CHAT = frozenset({"human", "live", "strain", "virus", "sodium", "purified", "recombinant", "alpha", "inactivated", "conjugate"})
KENH_THUOC = frozenset({"feed_ema_dhpc", "feed_mhra_dsu", "feed_fda_dsc", "feed_cgd_vn"})     # kênh chỉ đăng tin về thuốc
# Nguy cơ: (tên hiện ra, cách cảnh báo gọi, cách dashboard gọi). Dùng để hỏi «vấn đề này đã nhắc nguy cơ đó ở đâu chưa». Không có trong bảng ⇒
# nói «máy chưa nhận ra nguy cơ», không suy ra là chưa nhắc.
_NGUY_CO = (
    ("u màng não", r"meningioma|u màng não", r"u màng não|meningioma"),
    ("bệnh thần kinh thị thiếu máu (NAION)", r"eye condition|NAION|ischa?emic optic|thần kinh thị", r"NAION|thần kinh thị|mất thị lực"),
    ("ý nghĩ tự sát", r"suicid|tự sát|tự tử", r"tự sát|tự tử|tự hại"),
    ("rối loạn tình dục kéo dài", r"sexual dysfunction|rối loạn (?:chức năng )?tình dục", r"tình dục"),
    ("hạ natri do tiết ADH không thích hợp (SIADH)", r"SIADH|chống bài niệu|hyponatr|hạ natri", r"SIADH|hạ natri|natri máu"),
    ("hạ magie máu", r"hypomagnes|hạ magie|hạ magnesi", r"magie|magnesi|Mg máu"),
    ("hạ phosphat máu", r"low phosphate|hypophosphat|hạ phosph?at", r"phosphat|phốt ?phát"),
    ("toan lactic", r"lactic", r"lactic"),
    ("bệnh ty thể", r"mitochondri|ty thể|ti thể", r"ty thể|ti thể|POLG|MELAS"),
    ("kéo dài QT", r"\bQTc?\b", r"\bQTc?\b"),
    ("u tuỷ thượng thận", r"pha?eochromocytoma|tu[ỷy] thượng thận", r"tu[ỷy] thượng thận|tủy thượng thận|ưa cr[oô]m|pha?eochromocytoma"),
    ("ngộ độc botulinum", r"botulism|ngộ độc (?:thịt|botulin)", r"botulism|ngộ độc|lan toả|lan tỏa|khó nuốt"),
    ("tổn thương gan", r"tổn thương gan|độc tính (?:cấp tính )?trên gan|liver injury|hepatotox", r"men gan|tổn thương gan|viêm gan do thuốc|độc gan|ALT\b"),
    ("rối loạn tâm thần do thuốc", r"rối loạn tâm thần|psychiatric", r"rối loạn tâm thần|loạn thần|hưng cảm|mất ngủ|khí sắc|trầm cảm"),
    ("ác mộng", r"ác mộng|nightmare", r"ác mộng"),
    ("phù mạch", r"angioedema|phù mạch", r"phù mạch"),
    ("hội chứng Cockayne", r"cockayne", r"cockayne"),
    ("huyết khối tĩnh mạch", r"thromboembol|\bVTE\b|huyết khối", r"huyết khối|\bVTE\b"),
    ("quái thai, thai kỳ", r"pregnan|teratogen|thai kỳ|dị tật", r"thai|tránh thai"),
    ("suy hô hấp, an thần quá mức", r"respiratory depression|suy hô hấp", r"suy hô hấp|ức chế hô hấp|an thần"),
    ("phản ứng da nặng", r"stevens|\bSJS\b|\bDRESS\b|\bTEN\b", r"Stevens|\bSJS\b|\bDRESS\b|phản ứng da|phát ban"),
    ("tiêu cơ vân", r"rhabdomyolysis|tiêu cơ vân", r"tiêu cơ|\bCK\b"),
    ("viêm tuỵ", r"pancreatitis|viêm t[uụ][ỵy]?", r"viêm t(?:uỵ|ụy)"),
    ("phản vệ, dị ứng nặng", r"anaphyla|phản vệ|dị ứng nghiêm trọng", r"phản vệ|dị ứng"),
)
NGUY_CO = tuple((ten, re.compile(a, re.I), re.compile(b, re.I)) for ten, a, b in _NGUY_CO)


# Hành động của cơ quan quản lý, nặng trước: quyết định thứ tự đọc, không quyết định khuyến cáo đúng hay sai.
_HANH_DONG = (
    ("thu hồi hoặc đình chỉ giấy phép", r"revocation|suspension|authori[sz]ation (?:is |was |has been )?(?:withdrawn|suspended|revoked)|withdrawal of (?:the )?"
     r"(?:marketing )?authori|thu hồi giấy|đình chỉ|rút giấy phép|ngừng lưu hành"),
    ("chống chỉ định mới hoặc thu hẹp chỉ định", r"contraindicat|restriction of indication|chống chỉ định|thu hẹp chỉ định|hạn chế chỉ định"),
    ("cảnh báo khung hoặc đổi nhãn", r"boxed warning|labell?ing change|safety label|cảnh báo khung|đổi nhãn"),
)
HANH_DONG = tuple((ten, re.compile(m, re.I)) for ten, m in _HANH_DONG)
# Thuốc bị rút giấy phép: bản thân việc rút là điều khuyến cáo phải nhắc, kể cả khi tiêu đề không nêu tác hại.
NGUY_CO += (("giấy phép bị thu hồi hoặc đình chỉ", HANH_DONG[0][1],
             re.compile(r"(?:rút|thu hồi|đình chỉ|tạm ngừng|treo)[^.;]{0,40}giấy phép|giấy phép[^.;]{0,40}(?:rút|thu hồi|đình chỉ|tạm ngừng|treo)|ngừng lưu hành", re.I)),)


class KhongDoDuoc(RuntimeError):
    """Thiếu kho, danh mục hay dashboard: người gọi phải nói «chưa đo được»."""


def _nfc(s) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def ma_canh_bao(tieu_de: str) -> str:
    """Mã ngắn của một cảnh báo theo tiêu đề. Cùng thông báo đăng ở hai kênh là một: MedWatch thêm chữ đầu, chữ cuối vào tiêu đề của trang DSC."""
    t = _VO_MEDWATCH.sub("", _nfc(tieu_de).lower())
    return hashlib.sha256(re.sub(r"\W+", "", t).encode("utf-8")).hexdigest()[:8]


# ─────────────────────────────── Đọc kho cảnh báo và danh mục thuốc (repo y khoa) ───────────────────────────────
def goc_y_khoa(goc: Path = GOC) -> Path | None:
    sp = importlib.util.spec_from_file_location("_attt_cbkc", Path(__file__).resolve().parent / "an_toan_thuoc_tuan.py")
    at = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(at)
    bc = at.thu_muc_bao_cao(goc)
    return bc.parents[1] if bc else None


def bo_loc(yk: Path):
    """Mô-đun phân loại của báo cáo tuần. Không nạp được ⇒ KhongDoDuoc, không tự chế bộ lọc thay thế."""
    if str(yk) not in sys.path:
        sys.path.insert(0, str(yk))
    try:
        from app.reports import an_toan_thuoc_ngoai_tru as loc
        loc.danh_muc()
    except Exception as exc:  # noqa: BLE001 — thiếu gói, danh mục hỏng, thiếu tệp đều là «không đo được»
        raise KhongDoDuoc(f"không nạp được bộ lọc thuốc ngoại trú ({type(exc).__name__})") from exc
    return loc


def doc_canh_bao(db: Path, tu_ngay: dt.date) -> list[dict]:
    """Cảnh báo của cơ quan quản lý từ `tu_ngay`, mở kho ở chế độ chỉ đọc."""
    if not db.is_file():
        raise KhongDoDuoc("máy này không có kho cảnh báo")
    try:
        c = sqlite3.connect(f"{db.resolve().as_uri()}?mode=ro", uri=True, timeout=10)
        try:
            ds = c.execute("select source, title, coalesce(publication_date, created_at), url, coalesce(safety_signal, abstract, '') from evidence_items "
                           "where source_type='drug_safety' and coalesce(is_mock, 0)=0 and source<>'openfda' "
                           "and substr(coalesce(publication_date, created_at),1,10) >= ? order by 3 desc", (tu_ngay.isoformat(),)).fetchall()
        finally:
            c.close()
    except sqlite3.Error as exc:
        raise KhongDoDuoc(f"không đọc được kho cảnh báo ({type(exc).__name__})") from exc
    ra, thay = [], set()
    for nguon, ten, ngay, url, tom in ds:
        ma = ma_canh_bao(ten)
        if ma in thay:
            continue
        thay.add(ma)
        ra.append({"ma": ma, "nguon": nguon, "co_quan": CO_QUAN.get(nguon, nguon), "tieu_de": _nfc(ten), "ngay": str(ngay)[:10], "url": url or "",
                   "tom_tat": _nfc(tom)})
    return ra


# ─────────────────────────────── Cảnh báo nói về thuốc nào ───────────────────────────────
def _dau_tu(ten: str) -> re.Pattern:
    return re.compile(r"(?<!\w)" + re.escape(ten), re.I)


def _goc(ten: str) -> str:
    """Bỏ «e» cuối của tên quốc tế để khớp cách viết Việt: «rosuvastatin», «metformin», «colchicine» → «colchicin»."""
    t = _nfc(ten).lower().strip()
    return t[:-1] if len(t) > 5 and t.endswith("e") else t


def thuoc_cua(cb: dict, danh_muc: dict) -> dict:
    """{'chat': {gốc tên: mẫu khớp}, 'nhom': {tên nhóm: mẫu khớp}, 'nhom_cua_chat': {tên nhóm: mẫu khớp tên nhóm}}."""
    m = _HOAT_CHAT_EMA.search(cb["tom_tat"])
    chu = re.sub(r"glucagon-like", "GLP-like", cb["tieu_de"], flags=re.I) + (" ; " + m.group(1) if m else "")
    if _VAC_XIN.search(chu):
        for canh, khop in KHANG_NGUYEN:
            if re.search(canh, chu, re.I):
                return {"chat": {}, "nhom": {"vắc xin " + khop.split("|")[0].replace("\\b", ""): _VacXin(re.compile(khop, re.I))}, "nhom_cua_chat": {}}
        return {"chat": {}, "nhom": {}, "nhom_cua_chat": {}}
    nhom = {ten: khop for ten, canh, khop, _tv in NHOM if canh.search(chu)}
    ten_thuoc = {_goc(x.group(1)) for k in ("hoat_chat", "tiem_tai_nha", "hau_to") for x in danh_muc[k].finditer(chu)}
    ten_thuoc |= {_goc(x.group(1)) for x in _THEM_TEN.finditer(chu)}
    ten_thuoc |= {_goc(x.group(1)) for x in _TRONG_NGOAC.finditer(cb["tieu_de"])}
    for chat_ema in (m.group(1).split(";") if m else ()):                     # EMA ghi sẵn hoạt chất: lấy thẳng, không cần có trong danh mục
        tu = [t for t in re.findall(r"[a-z][a-z-]{4,}", chat_ema.lower()) if t not in _KHONG_LA_CHAT]
        ten_thuoc |= {_goc(tu[0])} if tu else set()
    # Tên nằm trọn trong một tên dài hơn cùng cảnh báo («prednisolon» trong «methylprednisolon») là cùng một lần nhắc.
    ten_thuoc = {t for t in ten_thuoc if t not in QUA_CHUNG and not any(t != u and t in u for u in ten_thuoc)}
    chat = {}
    for t in sorted(ten_thuoc):
        if any(canh.search(t) for _ten, canh, _k, _tv in NHOM):
            continue                                                       # bản thân là tên nhóm («statin», «glp-1»): đã ở `nhom`
        cung = next((nh for nh in DONG_NGHIA if any(t.startswith(_goc(x)) or _goc(x).startswith(t) for x in nh)), (t,))
        chat[t] = re.compile("|".join(_dau_tu(x).pattern for x in dict.fromkeys((t, *cung))), re.I)
    # Hoạt chất thuộc một nhóm mà cảnh báo KHÔNG nói về cả nhóm: khuyến cáo chỉ ghi tên nhóm được đếm riêng.
    cua = {}
    for t in chat:
        for ten, canh, _khop, tv in NHOM:
            if ten not in nhom and tv.search(t):
                cua[ten] = canh
    return {"chat": chat, "nhom": nhom, "nhom_cua_chat": cua}


class _VacXin:
    """Mẫu khớp vắc xin: phải có cả tác nhân lẫn chữ vắc xin/tiêm chủng trong cùng khuyến cáo."""

    def __init__(self, tac_nhan: re.Pattern):
        self.tac_nhan = tac_nhan

    def finditer(self, chu: str):
        return self.tac_nhan.finditer(chu) if _VAC_XIN.search(chu) else iter(())


def nguy_co_cua(cb: dict) -> list[str]:
    return [ten for ten, canh, _k in NGUY_CO if canh.search(cb["tieu_de"] + " " + cb["tom_tat"])]


def hanh_dong_cua(cb: dict) -> int:
    """Chỉ số trong HANH_DONG; `len(HANH_DONG)` = cảnh báo thường."""
    chu = cb["tieu_de"] + " " + cb["tom_tat"]
    return next((i for i, (_t, m) in enumerate(HANH_DONG) if m.search(chu)), len(HANH_DONG))


_TRUONG_NHAC = ("title", "action", "flag", "monitoring", "safety", "effectText", "vn")          # `flag` = ô «⚠ Lưu ý», hay chứa chống chỉ định


def noi_nhac(nguy_co: list[str], muc: list[dict], thuoc: dict) -> list[str]:
    """Mã các mục trong MỘT dashboard nhắc cả thuốc lẫn nguy cơ. Chỉ nhắc nguy cơ mà không nhắc thuốc thì không tính."""
    mau = [k for ten, _c, k in NGUY_CO if ten in nguy_co]
    ten_thuoc = list(thuoc["chat"].values()) + list(thuoc["nhom"].values())
    ra = []
    for it in muc:
        chu = ". ".join(_nfc(it.get(k)) for k in _TRUONG_NHAC)
        if any(m.search(chu) for m in mau) and any(next(iter(t.finditer(chu)), None) for t in ten_thuoc):
            ra.append(str(it.get("id") or ""))
    return ra


def doc_muc_day_du(goc: Path, ten: str) -> list[dict] | None:
    """Mọi mục của một dashboard với đủ trường theo dõi, an toàn (chỉ mục không giữ hai trường này). None = không đọc được."""
    import build_ban_doc_chung_cu as bd
    try:
        d = bd.extract_data((goc / "EBM-Dashboards" / ten).read_text(encoding="utf-8"))
    except (SystemExit, OSError, UnicodeDecodeError, ValueError):
        return None
    return [it for it in d.get("items") or [] if isinstance(it, dict)] if isinstance(d, dict) else None


def _chieu(mau, chu: str) -> str:
    """'' không nhắc · 'dung' có ít nhất một chỗ nhắc không nằm sau «tránh/ngừng/không dùng» · 'tranh' mọi chỗ đều nằm sau."""
    co = False
    for m in mau.finditer(chu):
        co = True
        dau = max((x.end() for x in _CAT_VE.finditer(chu, 0, m.start())), default=0)
        if not _CHONG.search(chu, dau, m.start()):
            return "dung"
    return "tranh" if co else ""


def khop_khuyen_cao(thuoc: dict, tep: dict) -> dict:
    """So với mọi mục «Áp dụng»/«Cân nhắc» của dashboard hiện hành (chỉ mục của `ban_moi_chua_vao_so`)."""
    chinh = list(thuoc["chat"].values()) + list(thuoc["nhom"].values())
    phu = list(thuoc["nhom_cua_chat"].values())
    ra: dict = {"dung": [], "tranh": [], "chi_ten_nhom": 0}
    for ten in sorted(tep):
        for it in tep[ten].get("muc") or []:
            if it.get("decision") not in ("apply", "consider"):
                continue
            chu = _nfc(it.get("title")) + ". " + _nfc(it.get("action")) + ". " + _nfc(it.get("I"))
            ch = {_chieu(m, chu) for m in chinh}
            k = "dung" if "dung" in ch else "tranh" if "tranh" in ch else ""
            if k:
                ra[k].append({"tep": ten, "ma": it.get("id") or "", "decision": it["decision"]})
            elif any(_chieu(m, chu) for m in phu):
                ra["chi_ten_nhom"] += 1
    return ra


# ─────────────────────────────── Đo ───────────────────────────────
def doc_so(state: Path) -> dict:
    """{mã cảnh báo: dòng ghi SAU CÙNG}. Dòng hỏng được đếm ở khoá '' chứ không bỏ im lặng."""
    ra: dict = {}
    try:
        dong = (state / TEN_SO).read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return ra
    for ln in dong:
        try:
            d = json.loads(ln)
            if d["ket_luan"] in KET_LUAN:
                ra[d["ma"]] = d
                continue
        except (ValueError, KeyError, TypeError):
            pass
        if ln.strip():
            ra[""] = {"hong": ra.get("", {}).get("hong", 0) + 1}
    return ra


def chi_muc_hien_hanh(goc: Path) -> dict:
    import ban_moi_chua_vao_so as b
    try:
        tep = b.lam_moi(goc, goc / "state", tran=None, voi_vault=False, ghi=False)["chi_muc"]["tep"]
    except OSError as exc:
        raise KhongDoDuoc(f"không đọc được dashboard ({type(exc).__name__})") from exc
    if not any(v.get("muc") for v in tep.values()):
        raise KhongDoDuoc("không thấy dashboard nào ở EBM-Dashboards/")
    return tep


def van_tay(db: Path, tep_dau: dict) -> str:
    """Đổi khi kho có cảnh báo mới hoặc dashboard đổi; kèm tuần ISO để cảnh báo quá cửa sổ rơi ra."""
    try:
        c = sqlite3.connect(f"{db.resolve().as_uri()}?mode=ro", uri=True, timeout=10)
        try:
            k = c.execute("select count(*), max(id) from evidence_items where source_type='drug_safety' and source<>'openfda'").fetchone()
        finally:
            c.close()
    except (sqlite3.Error, OSError):
        k = None
    ma = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
    tuan = "%d-%02d" % dt.date.today().isocalendar()[:2]
    return hashlib.sha256(json.dumps([k, sorted(tep_dau.items()), tuan, ma], ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def _dau_dashboard(goc: Path) -> dict:
    import ban_moi_chua_vao_so as b
    return {f.name: b._dau_tep(f) for f in b.ban_hien_hanh(goc / "EBM-Dashboards")}


def do(goc: Path = GOC, hom_nay: dt.date | None = None, so_ngay: int = SO_NGAY, yk: Path | None = None, loc=None, tep: dict | None = None,
       doc_muc=doc_muc_day_du) -> dict:
    """Bảng cảnh báo ↔ khuyến cáo. Ném KhongDoDuoc khi thiếu một trong ba nguồn."""
    hom_nay = hom_nay or dt.date.today()
    yk = yk or goc_y_khoa(goc)
    if yk is None:
        raise KhongDoDuoc("máy này không có repo y khoa")
    db = yk / "data" / "medical_ebm.db"
    cbs = doc_canh_bao(db, hom_nay - dt.timedelta(days=so_ngay))
    loc = loc or bo_loc(yk)
    dau = _dau_dashboard(goc)
    tep = chi_muc_hien_hanh(goc) if tep is None else tep
    dem = {"tat_ca": len(cbs), "thu_hoi": 0, "khong_phai_thuoc": 0, "khong_cham": 0}
    ra, khong_cham = [], []
    bo_dem: dict[str, list[dict] | None] = {}
    for cb in cbs:
        nhom, _ = loc.phan_loai(cb["tieu_de"], cb["tom_tat"])
        if nhom == loc.TRON_THUOC or loc.la_thu_hoi(cb["tieu_de"]):
            dem["thu_hoi"] += 1
            continue
        th = thuoc_cua(cb, loc.danh_muc())
        if not th["chat"] and not th["nhom"]:
            dem["khong_phai_thuoc"] += 1
            if nhom == loc.NGOAI_TRU or cb["nguon"] in KENH_THUOC:
                khong_cham.append({**{k: cb[k] for k in ("ma", "co_quan", "tieu_de", "ngay")}, "ly_do": "máy không nhận ra tên thuốc, phải đọc"})
            continue
        kh = khop_khuyen_cao(th, tep)
        if not kh["dung"] and not kh["tranh"] and not kh["chi_ten_nhom"]:
            dem["khong_cham"] += 1
            if nhom == loc.NGOAI_TRU or cb["nguon"] in KENH_THUOC:
                khong_cham.append({**{k: cb[k] for k in ("ma", "co_quan", "tieu_de", "ngay")}, "ly_do": "kho không có khuyến cáo dùng thuốc này"})
            continue
        nc = nguy_co_cua(cb)
        nhac: dict[str, list[str] | None] = {}
        for t in sorted({m["tep"] for m in kh["dung"]}) if nc else ():
            if t not in bo_dem:
                bo_dem[t] = doc_muc(goc, t)
            nhac[t] = None if bo_dem[t] is None else noi_nhac(nc, bo_dem[t], th)
        ra.append({**{k: cb[k] for k in ("ma", "nguon", "co_quan", "tieu_de", "ngay", "url")}, "loc": nhom,
                   "thuoc": sorted(th["nhom"]) + sorted(th["chat"]), "nguy_co": nc, "nhac": nhac, "hanh_dong": hanh_dong_cua(cb), **kh})
    ten = {t: _ten_van_de(v, t) for t, v in tep.items() if any(m["tep"] == t for x in ra for m in x["dung"] + x["tranh"])}
    kenh = {}
    for cb in cbs:
        k = kenh.setdefault(cb["nguon"], {"so": 0, "cu_nhat": cb["ngay"], "moi_nhat": cb["ngay"]})
        k["so"] += 1
        k["cu_nhat"], k["moi_nhat"] = min(k["cu_nhat"], cb["ngay"]), max(k["moi_nhat"], cb["ngay"])
    return {"schema": SCHEMA, "luc": dt.datetime.now().isoformat(timespec="seconds"), "so_ngay": so_ngay, "dem": dem, "so_dashboard": len(tep),
            "khong_doc_duoc": sorted(t for t, v in tep.items() if v.get("loi")), "kenh": kenh, "canh_bao": ra, "khong_cham": khong_cham, "ten_van_de": ten,
            "van_tay": van_tay(db, dau)}


def _ten_van_de(v: dict, tep: str) -> str:
    import ban_moi_chua_vao_so as b
    return b._ten_ngan(v, 90) or tep


# ─────────────────────────────── Trình bày ───────────────────────────────
def _vn(iso: str) -> str:
    try:
        return dt.date.fromisoformat(iso).strftime("%d/%m/%Y")
    except ValueError:
        return "chưa rõ ngày"


def _theo_van_de(ds: list[dict]) -> list[tuple[str, list[str], int]]:
    """[(tên tệp, [mã mục], số mục «Áp dụng»)] — vấn đề có nhiều mục «Áp dụng» đứng trước."""
    gom: dict[str, list[dict]] = {}
    for m in ds:
        gom.setdefault(m["tep"], []).append(m)
    ra = [(t, [m["ma"] for m in sorted(v, key=lambda m: (m["decision"] != "apply", m["ma"]))], sum(m["decision"] == "apply" for m in v)) for t, v in gom.items()]
    return sorted(ra, key=lambda x: (-x[2], -len(x[1]), x[0]))


def cau_dem(x: dict) -> str:
    """Một câu đếm bằng lời: đang bảo dùng, khuyên tránh, chỉ ghi tên nhóm."""
    ad = sum(m["decision"] == "apply" for m in x["dung"])
    p = []
    if x["dung"]:
        p.append(f"{len(x['dung'])} khuyến cáo có dùng thuốc này ({ad} mục «Áp dụng»)")
    if x["tranh"]:
        p.append(f"{len(x['tranh'])} khuyến cáo tránh hoặc ngừng thuốc này")
    if x["chi_ten_nhom"]:
        p.append(f"{x['chi_ten_nhom']} khuyến cáo chỉ ghi tên nhóm")
    return "; ".join(p)


def chua_nhac(x: dict) -> list[str]:
    """Dashboard đang bảo dùng thuốc mà không mục nào nhắc nguy cơ của cảnh báo. Không nhận ra nguy cơ ⇒ [] và `cau_nhac` nói rõ."""
    return [t for t, ma in x["nhac"].items() if ma == []]


def nhan_hanh_dong(x: dict) -> str:
    return HANH_DONG[x["hanh_dong"]][0] if x["hanh_dong"] < len(HANH_DONG) else ""


def cau_nhac(x: dict) -> str:
    if not x["dung"]:
        return ""
    if not x["nguy_co"]:
        return "Máy chưa nhận ra nguy cơ trong tiêu đề, phải đọc để biết khuyến cáo đã nhắc chưa"
    co, chua = sum(bool(v) for v in x["nhac"].values()), len(chua_nhac(x))
    hong = sum(v is None for v in x["nhac"].values())
    return (f"Nguy cơ ({', '.join(x['nguy_co'])}): {co} vấn đề đã nhắc cùng thuốc này, {chua} vấn đề chưa nhắc" + (f", {hong} vấn đề không đọc được" if hong else ""))


def trang_thai(x: dict, so: dict) -> str:
    return (so.get(x["ma"]) or {}).get("ket_luan", "")


def can_doc(d: dict, so: dict) -> list[dict]:
    """Cảnh báo chạm khuyến cáo ĐANG BẢO DÙNG thuốc mà chưa ai đối chiếu. Hành động nặng đứng trước, rồi chạm mục «Áp dụng», rồi mới nhất."""
    ds = [x for x in d["canh_bao"] if x["dung"] and not trang_thai(x, so)]
    ds.sort(key=lambda x: x["ngay"], reverse=True)
    return sorted(ds, key=lambda x: (x["hanh_dong"], not any(m["decision"] == "apply" for m in x["dung"])))


def doc_anh(state: Path) -> tuple[dict | None, str]:
    p = state / TEN_ANH
    if not p.is_file():
        return None, "chưa có"
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("schema") != SCHEMA:
            return None, "sai khuôn"
        d["_luc"] = dt.datetime.fromisoformat(d["luc"])
        for x in d["canh_bao"]:
            _ = x["ma"], x["tieu_de"], x["dung"], x["tranh"], x["chi_ten_nhom"], x["ngay"], x["nguy_co"], x["nhac"].items(), x["hanh_dong"]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return None, f"không đọc được ({type(exc).__name__})"
    return d, ""


def khoi_html(state: Path, hom_nay: dt.date, loi: str = "") -> str:
    """Khối trong Hòm thư, đặt ngay dưới báo cáo an toàn thuốc tuần. `loi` = lý do lượt đo lại vừa rồi không chạy được."""
    dau = "<section><div class='dau-muc'><h2 class='muc'>Cảnh báo thuốc chạm khuyến cáo trong kho</h2></div>"
    d, ly_do = doc_anh(state)
    if d is None:
        return dau + f"<p class='mo'>⚪ Chưa đo được: ảnh chụp {html.escape(ly_do)}. Không có nghĩa là không có cảnh báo nào liên quan.</p></section>"
    so = doc_so(state)
    cho, bs = can_doc(d, so), [x for x in d["canh_bao"] if trang_thai(x, so) == "can_bo_sung"]
    than = [f"<p class='mo'>Đo {d['_luc']:%d/%m/%Y}, cảnh báo về cách dùng thuốc trong {d['so_ngay']} ngày so với {d['so_dashboard']} vấn đề hiện hành. "
            "Khớp theo tên thuốc, không kết luận khuyến cáo sai.</p>"]
    if loi:
        than.append(f"<p>⚪ Hôm nay chưa đo lại được: {html.escape(loi)}. Số dưới đây là của lần đo trước.</p>")
    tuoi = (hom_nay - d["_luc"].date()).days
    if tuoi > 10:
        than.append(f"<p>🟠 Số đo đã {tuoi} ngày, có thể thiếu cảnh báo mới.</p>")

    def dong(x: dict) -> str:
        ten = html.escape(x["tieu_de"])
        if str(x.get("url") or "").startswith(("https://", "http://")):
            ten = f"<a href='{html.escape(x['url'], quote=True)}'>{ten}</a>"
        chua = chua_nhac(x)
        vd = _theo_van_de([m for m in x["dung"] if m["tep"] in chua] or x["dung"] or x["tranh"])
        noi = "; ".join(f"{html.escape(d['ten_van_de'].get(t, t))} ({html.escape(', '.join(ma[:4]))}{'…' if len(ma) > 4 else ''})" for t, ma, _ in vd[:TRAN_CHU_DE])
        them = f"; và {len(vd) - TRAN_CHU_DE} vấn đề nữa" if len(vd) > TRAN_CHU_DE else ""
        gc = (so.get(x["ma"]) or {}).get("ghi_chu")
        return (f"<li>{html.escape(x['co_quan'])}, {_vn(x['ngay'])}: {ten}{f' <b>({nhan_hanh_dong(x)})</b>' if nhan_hanh_dong(x) else ''}<br>{html.escape(cau_dem(x))}. {html.escape(cau_nhac(x))}{'. Chưa nhắc: ' if chua else '. ' if x['dung'] else ''}{noi}{them}."
                + (f"<br><b>Đối chiếu:</b> {html.escape(gc)}" if gc else "") + "</li>")

    if bs:
        than.append(f"<h4>Đã đối chiếu, đề nghị bổ sung ({len(bs)})</h4><ul class='gach'>" + "".join(map(dong, bs)) + "</ul>")
    than.append(f"<h4>Chưa đối chiếu ({len(cho)})</h4>" + ("<ul class='gach'>" + "".join(map(dong, cho)) + "</ul>" if cho else
                                                           "<p class='mo'>Không còn cảnh báo nào chờ đối chiếu trong cửa sổ này.</p>"))
    return dau + "".join(than) + "<p class='mo'>Cần bác sĩ kiểm chứng.</p></section>"


def viec(state: Path, hom_nay: dt.date) -> tuple[list[tuple[int, str, str, str]], list[str], list[str]]:
    """(việc, dòng ⓘ, dòng ⚪) cho bảng tự đề xuất."""
    d, ly_do = doc_anh(state)
    if d is None:
        return [], [], [f"cảnh báo thuốc ↔ khuyến cáo — ảnh chụp {ly_do}; không phải «không có cảnh báo liên quan» (python3 tools/canh_bao_thuoc_khuyen_cao.py --ghi)"]
    so = doc_so(state)
    ra = []
    cho = can_doc(d, so)
    bs = [x for x in d["canh_bao"] if trang_thai(x, so) == "can_bo_sung"]
    if bs:
        ra.append((1, "👤", f"{len(bs)} cảnh báo thuốc cần bổ sung vào khuyến cáo ({', '.join(x['thuoc'][0] for x in bs[:4])}{'…' if len(bs) > 4 else ''}) — đọc ở "
                   "Hòm thư, duyệt nội dung", "python3 tools/canh_bao_thuoc_khuyen_cao.py", {"tham_quyen": ["TQ-04"]}))
    if cho:
        ra.append((1, "🛎", f"{len(cho)} cảnh báo thuốc chạm khuyến cáo đang dùng mà chưa đối chiếu ({', '.join(x['thuoc'][0] for x in cho[:4])}"
                   f"{'…' if len(cho) > 4 else ''}): đọc từng khuyến cáo rồi ghi kết luận", "python3 tools/canh_bao_thuoc_khuyen_cao.py --chi-tiet " + cho[0]["ma"]))
    chua = []
    if (hom_nay - d["_luc"].date()).days > 10:
        chua.append(f"cảnh báo thuốc ↔ khuyến cáo — số đo đã {(hom_nay - d['_luc'].date()).days} ngày")
    if so.get("", {}).get("hong"):
        chua.append(f"cảnh báo thuốc ↔ khuyến cáo — sổ đối chiếu có {so['']['hong']} dòng hỏng")
    return ra, [f"Cảnh báo thuốc ↔ khuyến cáo: {len(d['canh_bao'])} cảnh báo chạm kho trong {d['so_ngay']} ngày, {len(cho)} chưa đối chiếu"], chua


def in_bang(d: dict, so: dict, toi_da: int = 6) -> None:
    dem = d["dem"]
    print(f"Cảnh báo trong {d['so_ngay']} ngày: {dem['tat_ca']} mục · {dem['thu_hoi']} thu hồi/lỗi chất lượng (việc của kho thuốc) · "
          f"{dem['khong_phai_thuoc']} không nêu tên thuốc nhận ra được · {dem['khong_cham']} thuốc không có trong khuyến cáo · {len(d['canh_bao'])} chạm khuyến cáo")
    for ten, k in sorted(d["kenh"].items()):
        print(f"  {CO_QUAN.get(ten, ten)} ({ten}): {k['so']} mục, từ {_vn(k['cu_nhat'])} đến {_vn(k['moi_nhat'])}")
    if d["khong_doc_duoc"]:
        print(f"⚪ {len(d['khong_doc_duoc'])} dashboard không đọc được: {', '.join(d['khong_doc_duoc'][:5])}")
    for x in sorted(d["canh_bao"], key=lambda x: x["hanh_dong"]):
        tt = trang_thai(x, so)
        print(f"\n[{x['ma']}] {x['co_quan']} {_vn(x['ngay'])} — {x['tieu_de']}" + (f"  ⚠ {nhan_hanh_dong(x)}" if nhan_hanh_dong(x) else ""))
        nhan = {"benh_vien": " · bộ lọc tuần xếp «bệnh viện»", "chua_ro": " · bộ lọc tuần «chưa phân loại»"}.get(x["loc"], "")
        print(f"   {', '.join(x['thuoc'])}{nhan} → {cau_dem(x)}" + (f" · ĐÃ ĐỐI CHIẾU: {KET_LUAN[tt]}" if tt else ""))
        if x["dung"]:
            print(f"   {cau_nhac(x)}")
        for t, ma, ad in _theo_van_de(x["dung"] or x["tranh"])[:toi_da]:
            nhac = x["nhac"].get(t)
            print(f"     • {d['ten_van_de'].get(t, t)} — {', '.join(ma[:8])}{'…' if len(ma) > 8 else ''} ({ad} «Áp dụng»)"
                  + (f" · đã nhắc ở {', '.join(nhac[:4])}" if nhac else " · CHƯA nhắc" if nhac == [] else ""))
    if d["khong_cham"]:
        print("\nCảnh báo về thuốc mà không chạm khuyến cáo nào, hoặc máy không nhận ra tên thuốc:")
        for x in d["khong_cham"]:
            print(f"  {x['co_quan']} {_vn(x['ngay'])}: {x['tieu_de'][:130]} — {x['ly_do']}")
    print("\nChỉ đặt cạnh theo tên thuốc; không đổi quyết định nào. Cần bác sĩ kiểm chứng.")


def in_chi_tiet(goc: Path, d: dict, ma: str) -> int:
    x = next((c for c in d["canh_bao"] if c["ma"] == ma), None)
    if x is None:
        print(f"Không thấy cảnh báo mã {ma} trong lượt đo này.", file=sys.stderr)
        return 2
    import build_ban_doc_chung_cu as bd
    print(f"[{ma}] {x['co_quan']} {_vn(x['ngay'])} — {x['tieu_de']}\n{x['url']}\nThuốc: {', '.join(x['thuoc'])}\n")
    for t, mas, _ in _theo_van_de(x["dung"] + x["tranh"]):
        data = bd.extract_data((goc / "EBM-Dashboards" / t).read_text(encoding="utf-8"))
        print(f"## {d['ten_van_de'].get(t, t)}  [{t}]")
        for it in data["items"]:
            if it.get("id") in mas:
                print(f"- {it['id']} ({it.get('decision')}/{it.get('gradeLevel')}) {it.get('title')}")
                for k in ("action", "flag", "monitoring", "safety"):
                    if it.get(k):
                        print(f"    {k}: {it[k]}")
    return 0


# ─────────────────────────────── Ghi (chỉ vào state/, ngoài git) ───────────────────────────────
def ghi_anh(state: Path, d: dict) -> Path:
    state.mkdir(parents=True, exist_ok=True)
    p = state / TEN_ANH
    tam = p.with_suffix(f".json.{os.getpid()}.tam")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tam, p)
    return p


def ghi_doi_chieu(state: Path, d: dict, ma: str, ket_luan: str, ghi_chu: str) -> str:
    """Ghi kết quả ĐỌC đối chiếu. Đây không phải quyết định của bác sĩ và không đổi khuyến cáo. Trả lỗi bằng lời, rỗng khi ghi xong."""
    if ket_luan not in KET_LUAN:
        return "kết luận phải là một trong: " + ", ".join(KET_LUAN)
    if len(ghi_chu.strip()) < 20 or re.search(r"<[^<>\d][^<>]*>", ghi_chu):           # «eGFR <30» là chữ thật, «<đã đọc gì>» là chỗ giữ chỗ
        return "ghi chú phải nêu đã đọc mục nào và thấy gì"
    x = next((c for c in d["canh_bao"] if c["ma"] == ma), None)
    if x is None:
        return f"không thấy cảnh báo mã {ma}"
    state.mkdir(parents=True, exist_ok=True)
    with (state / TEN_SO).open("a", encoding="utf-8") as h:
        h.write(json.dumps({"ma": ma, "tieu_de": x["tieu_de"], "ngay_canh_bao": x["ngay"], "ket_luan": ket_luan, "ghi_chu": ghi_chu.strip(),
                            "luc": dt.datetime.now().isoformat(timespec="seconds")}, ensure_ascii=False) + "\n")
    return ""


def con_moi(goc: Path) -> bool | None:
    """True = ảnh chụp khớp kho và dashboard hiện tại; False = cũ; None = máy này không đo được (không phải việc của tự sửa chữa)."""
    yk = goc_y_khoa(goc)
    if yk is None or not (yk / "data" / "medical_ebm.db").is_file() or not (goc / "EBM-Dashboards").is_dir():
        return None
    d, _ = doc_anh(goc / "state")
    return bool(d) and d.get("van_tay") == van_tay(yk / "data" / "medical_ebm.db", _dau_dashboard(goc))


def _venv() -> Path | None:
    """Python của `~/.ebm-venv` khi máy có venv đó và tiến trình này CHƯA chạy bằng nó; không thì None."""
    import ban_sao_tran as bst
    py = bst.venv_python()
    if py is None or os.environ.get(BIEN_DA_CHUYEN) or Path(sys.prefix).resolve() == py.parent.parent.resolve():
        return None
    return py


def _chay_bang_venv(tham_so: list[str], exc: KhongDoDuoc, **kw) -> int | None:
    """Lượt tuần gọi `python3` của máy, bản đó thiếu gói của repo y khoa nên bộ lọc thuốc không nạp được. Thiếu GÓI thì chạy lại đúng MỘT
    lần bằng venv và trả mã thoát; mọi lý do khác (danh mục hỏng, thiếu tệp) thì trả None để báo «chưa đo được» như cũ."""
    py = _venv() if isinstance(exc.__cause__, ModuleNotFoundError) else None
    if py is None:
        return None
    try:
        return subprocess.run([str(py), "-B", str(Path(__file__).resolve()), *tham_so], env={**os.environ, BIEN_DA_CHUYEN: "1"}, check=False,
                              timeout=HAN_CHAY_LAI, **kw).returncode
    except (OSError, subprocess.TimeoutExpired):
        return None


def lam_moi_neu_cu(goc: Path) -> str:
    """Đo lại ngay (dưới 30 giây) khi ảnh chụp cũ, để Hòm thư của lượt tuần có cảnh báo vừa thu mà không cần thêm lệnh vào lượt lịch.
    Trả '' khi xong hoặc không phải việc của máy này; trả lý do khi không đo được."""
    if con_moi(goc) is not False:
        return ""
    try:
        ghi_anh(goc / "state", do(goc))
    except KhongDoDuoc as exc:
        if _chay_bang_venv(["--ghi", "--goc", str(goc)], exc, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
            return ""
        return str(exc)
    except OSError as exc:
        return str(exc) or type(exc).__name__
    return ""


def phong_nen(goc: Path) -> bool:
    """Phóng `--ghi` ở nền. Không phóng dưới pytest."""
    if os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("EBM_KHONG_PHONG_NEN"):
        return False
    kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": str(goc)}
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen([str(_venv() or sys.executable), "-B", str(Path(__file__).resolve()), "--ghi", "--goc", str(goc)], **kw)
        return True
    except OSError:
        return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Nối cảnh báo thuốc với khuyến cáo đang dùng thuốc đó (chỉ đọc).")
    ap.add_argument("--so-ngay", type=int, default=SO_NGAY)
    ap.add_argument("--ghi", action="store_true", help="ghi ảnh chụp vào state/ cho Hòm thư và hòm việc")
    ap.add_argument("--kiem", action="store_true", help="ảnh chụp còn khớp không (mã 1 = cũ)")
    ap.add_argument("--phong-nen", action="store_true", help="đo lại và ghi ở nền")
    ap.add_argument("--chi-tiet", metavar="MÃ")
    ap.add_argument("--ghi-doi-chieu", metavar="MÃ")
    ap.add_argument("--ket-luan", choices=sorted(KET_LUAN))
    ap.add_argument("--ghi-chu", default="")
    ap.add_argument("--het", action="store_true", help="liệt kê mọi vấn đề, không chỉ sáu vấn đề đầu")
    ap.add_argument("--tep", metavar="CHỮ", default="", help="chỉ cảnh báo chạm dashboard có chữ này trong tên tệp, ví dụ lúc dựng bản nối tiếp")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--goc", type=Path, default=GOC)
    a = ap.parse_args(argv)
    goc = a.goc.resolve()
    if a.kiem:
        moi = con_moi(goc)
        print({True: "Ảnh chụp còn khớp.", False: "Ảnh chụp cũ hoặc chưa có.", None: "⚪ Máy này không có kho cảnh báo hoặc dashboard."}[moi])
        return 1 if moi is False else 0
    if a.phong_nen:
        print("Đã phóng nền." if phong_nen(goc) else "Không phóng nền.")
        return 0
    try:
        d = do(goc, so_ngay=a.so_ngay)
    except KhongDoDuoc as exc:
        ma = _chay_bang_venv(list(sys.argv[1:] if argv is None else argv), exc)
        if ma is not None:
            return ma
        print(f"⚪ CHƯA ĐO ĐƯỢC: {exc}. Không có nghĩa là không có cảnh báo nào liên quan.", file=sys.stderr)
        return 3
    if a.ghi_doi_chieu:
        loi = ghi_doi_chieu(goc / "state", d, a.ghi_doi_chieu, a.ket_luan or "", a.ghi_chu)
        print(f"✗ {loi}" if loi else "✓ Đã ghi kết quả đối chiếu.", file=sys.stderr if loi else sys.stdout)
        return 2 if loi else 0
    if a.chi_tiet:
        return in_chi_tiet(goc, d, a.chi_tiet)
    if a.ghi:
        ghi_anh(goc / "state", d)
    if a.tep:
        d["canh_bao"] = [x for x in d["canh_bao"] if any(a.tep.lower() in m["tep"].lower() for m in x["dung"] + x["tranh"])]
        for x in d["canh_bao"]:
            for k in ("dung", "tranh"):
                x[k] = [m for m in x[k] if a.tep.lower() in m["tep"].lower()]
            x["nhac"] = {t: v for t, v in x["nhac"].items() if a.tep.lower() in t.lower()}
        d["khong_cham"] = []
        print(f"Chỉ xem dashboard có «{a.tep}» trong tên tệp.")
    if a.json:
        print(json.dumps(d, ensure_ascii=False, indent=1))
    else:
        in_bang(d, doc_so(goc / "state"), 999 if a.het else 6)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
