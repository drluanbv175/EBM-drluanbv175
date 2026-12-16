#!/usr/bin/env python3
"""Tìm CHỨNG CỨ ỨNG VIÊN cho các khoảng trống ưu tiên của kho (lớp «Bản đồ vấn đề và khoảng trống» trên Obsidian).

Vì sao có (05/12/2026), bác sĩ yêu cầu:
«…giúp tìm ra các khoảng trống, những vấn đề chưa được rõ ràng sau đó giúp đưa ra cho tôi đề xuất cho nghiên cứu và tìm các
chứng cứ giúp giải quyết các vấn đề áp dụng cho thực hành lâm sàng một cách tốt nhất».
`obsidian_khoang_trong` xếp hạng khoảng trống từ các trường dashboard. Công cụ này đi tìm, cho từng khoảng trống ưu tiên có
PMID, các bài MỚI HƠN nguồn đang dùng có thể giải quyết nó. Nguồn tìm là PubMed E-utilities (miễn phí, không khoá):
- tổng quan hệ thống / phân tích gộp / guideline — liên kết `pubmed_pubmed_reviews`, dùng lại `kiem_chung_cu_vuot_qua`;
- RCT — liên kết bài tương tự `pubmed_pubmed`, lọc loại «Randomized Controlled Trial»;
- tìm theo từ chủ đề — ≤ 4 từ chủ đề đầu của tiêu đề nguồn (AND, [tiab]) + loại bài cao + năm > nguồn (`cau_tim`, tất định;
  câu tìm lưu kèm kết quả để tái lập). Thêm vì liên kết «reviews» của nguồn là guideline rất nhiễu (đo 05/12: 6 nguồn đầu
  bảng ⇒ 4 nguồn 0 ứng viên đúng chủ đề).
Ứng viên phải CHUNG TỪ CHỦ ĐỀ với tiêu đề nguồn (bỏ khung câu «Screening for… / Interventions for… / systematic review…»):
liên kết PubMed trả nhiều bài lạc chủ đề cùng khung câu; số bài bị loại ghi lại (`so_lac`) để bác sĩ thấy.
Từ chung còn phải gồm ít nhất MỘT TỪ NEO — từ nêu ĐỐI TƯỢNG của nguồn (bệnh/quần thể/kết cục: đoạn sau giới từ đầu tiên
«for/in/among/on», viết tắt bệnh được mở rộng) — vì hai từ chung toàn là từ CAN THIỆP hay KHUNG THIẾT KẾ không nói cùng vấn đề.
Đo 13/12/2026 trên `state/khoang-trong-ung-vien.json` (734 nguồn · 1910 ứng viên): nguồn «Antibiotic prophylaxis for preventing
bacterial endocarditis following dental procedures» (chủ đề BenhVanTim) nhận 38483067 «Antibiotic prophylaxis for leptospirosis»
và 40231786 «Prophylactic antibiotics for uterine evacuation procedures…» chỉ vì khớp «antibiotic»+«prophylaxis»/«procedure»;
cùng kiểu: «double»+«blind», «botulinum»+«toxin» (đau cân cơ ↔ nếp nhăn), «cognitive»+«behavioural» (đau xơ cơ ↔ ù tai).
Ứng viên đã có BẢN CẬP NHẬT trên PubMed (esummary `references[].reftype` «Update in») được THAY bằng bản hiện hành (theo chuỗi,
`thay_ban_cu` giữ PMID bản cũ); không lấy được bản mới ⇒ bỏ bản cũ khỏi danh sách, ghi `ban_bi_thay` và báo phần lỗi — KHÔNG
BAO GIỜ đưa bản cũ vào hàng chờ làn Chrome. Đo 13/12/2026 trong làn Chrome: 20464758 = CD007891.pub2 (2010) — trang Cochrane ghi
«This is not the most recent version», PubMed «Update in» 23728670 (pub3, 31/05/2013). Hai bản cùng tổng quan Cochrane (DOI
`…CDxxxxxx.pubN`) trong một nguồn ⇒ giữ bản `pubN` cao nhất.
Mỗi ứng viên được tra rút bài bằng CLI chuỗi 3 tầng của repo y khoa (`dat_canh_chung_cu_moi._tra_rut_bai`).

Ranh giới:
- Ứng viên là CANDIDATE chưa thẩm định: KHÔNG vào dashboard, KHÔNG đổi quyết định/mức chứng cứ. Muốn dùng cho bệnh nhân phải
  qua dây chuyền `cap-nhat-chung-cu-y-khoa` (cổng liêm chính, Cổng A/B nguyên vẹn).
- Bất đối xứng:
  - không hỏi được PubMed ⇒ `do_duoc: false` (⚪ chưa biết), KHÔNG BAO GIỜ thành «không có bài mới»;
  - đã hỏi được mà 0 ứng viên ≠ «không có chứng cứ mới» (chỉ là liên kết PubMed không thấy);
  - một phần lỗi nhưng đã thấy ứng viên ⇒ vẫn giữ ứng viên (tín hiệu dương nhận từ bất kỳ đâu) và ghi rõ phần lỗi;
  - rút bài chỉ lấy nhãn của công cụ chuỗi 3 tầng; không tra được ⇒ «⚠️ chưa kiểm rút bài».
- Không gửi định danh người dùng ra ngoài (User-Agent chung của hệ). Không chép tóm tắt/toàn văn NXB, chỉ ghi
  PMID · năm · loại · tiêu đề · tạp chí.
- Chạy thử mặc định: chỉ IN. `--ghi` mới ghi `<gốc>/state/khoang-trong-ung-vien.json` (gộp với kết quả cũ, từng nguồn mang
  ngày tìm của nó), rồi phóng làm mới vault Obsidian ở nền (vân tay tệp ứng viên đổi ⇒ vault cũ).

Cách dùng:
- `python3 tools/tim_chung_cu_khoang_trong.py [--top 20]` — chạy thử, in kết quả.
- `python3 tools/tim_chung_cu_khoang_trong.py --ghi` — ghi tệp ứng viên + làm mới vault.
- `python3 tools/tim_chung_cu_khoang_trong.py --kiem` — < 1 giây, không mạng: mã 1 khi chưa tìm hoặc lượt gần nhất đã quá
  `HAN_NGAY` ngày (mục tự sửa mỗi phiên dùng).
- `python3 tools/tim_chung_cu_khoang_trong.py --phong-nen` — phóng `--ghi` ở nền nếu `--kiem` báo cũ.
- `python3 tools/tim_chung_cu_khoang_trong.py --kiem-rut [--ghi]` — chỉ tra lại rút bài cho ứng viên «chưa kiểm» của tệp đã có
  (theo lô 50 PMID, không tìm lại PubMed, giữ ngày tìm). `--kiem` báo cũ khi còn «chưa kiểm» để lượt nền tự tra lại.
- `python3 tools/tim_chung_cu_khoang_trong.py --da-xem <PMID…> --ket-luan lac_de|khong_du|da_trich --ly-do "…" [--chu-de X]
  [--item ITEM-xx | --khoa-vong <khoá>] [--ghi]` — ghi sổ ỨNG VIÊN ĐÃ XEM (`state/ung-vien-khoang-trong-da-xem.json`, 13/12/2026);
  không mạng, không đổi tệp ứng viên. Cùng lúc, nơi tiêu thụ (`hang_cho_ban_noi_tiep` · `lan_chrome hang-cho --khoang-trong` ·
  trạng thái `co_ung_vien` của `vong_khoang_trong`) gắn nhãn ứng viên ĐÃ TRÍCH trong dashboard hiện hành — xem khối «ứng viên ĐÃ
  TRÍCH · sổ ứng viên ĐÃ XEM» trong tệp.

Mã thoát: 0 ổn · 1 (`--kiem`) cũ/chưa có · 2 không hỏi được PubMed lần nào (`--da-xem`: sổ hỏng/tham số sai) · 3 không có dữ liệu
để tìm (`--da-xem`: không thấy khoá vòng).
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", line_buffering=True)
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
HAN_NGAY = 30                 # một nguồn đã tìm trong vòng chừng này ngày thì lượt sau bỏ qua (trừ --lam-lai)
TOP_MAC_DINH = 20
SO_RCT_TOI_DA = 3
SO_TUONG_TU_XET = 60          # số bài tương tự đầu danh sách (xếp theo độ giống của PubMed) đem lọc RCT
NGHI_GIUA_LOI_GOI = 0.4       # giây — dưới ngưỡng 3 lời gọi/giây của NCBI khi không có khoá
DUNG_SAU_LOI_LIEN_TIEP = 4    # NCBI không trả lời chừng này nguồn liên tiếp ⇒ dừng lượt (đừng dội vào IP đang bị chặn)
# esummary GET nhận tối đa ~200 UID (NCBI: nhiều hơn phải POST/chia lô). Đo 13/12/2026: lượt `--top 600` gửi 534 PMID trong MỘT URL
# ⇒ NCBI từ chối ⇒ CẢ 534 nguồn thành «không hỏi được PubMed» dù mạng thông (do_mang_nguon: NCBI OK 1,2 giây). Chia lô ≤ 200.
LO_ESUMMARY = 200
TEP_KHOA = Path.home() / ".cache" / "ebm-locks" / "tim-chung-cu-khoang-trong.khoa"
HAN_KHOA_GIAY = 3600


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


def _x():
    return _nap("xuat_obsidian", "xuat_obsidian.py")


def _kt():
    return _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")


# ───────────────────────────── PubMed ─────────────────────────────
def _pubmed():
    return _nap("_kcvq_tim_kt", "kiem_chung_cu_vuot_qua.py")


# Từ chung/khung câu tiếng Anh KHÔNG mang chủ đề — bỏ trước khi so tiêu đề ứng viên với tiêu đề nguồn. Đo 05/12/2026: liên kết
# `pubmed_pubmed_reviews` của một nguồn về gánh nặng kháng cholinergic trả «Interventions for preventing falls…», của khuyến cáo
# USPSTF tuyến giáp trả «Screening for Celiac Disease: USPSTF…» — cùng khung câu, khác chủ đề (bài học cũ: cosine tiêu đề không
# tách được lạc/đúng vì trùng khung câu). Bỏ khung câu rồi đòi CHUNG TỪ CHỦ ĐỀ thì các cặp đó tách được.
_TU_CHUNG_EN = frozenset("""
a an the of in on for and or with without to from by at as vs versus among between into over under after before during within
is are was were be been being its their this that these those than not no non how what which who whom
study studies trial trials randomized randomised controlled clinical systematic review reviews meta analysis analyses metaanalysis
network umbrella guideline guidelines recommendation recommendations statement consensus update updated practice evidence based
task force preventive services us uspstf society association american european international national comprehensive management
treatment treatments therapy therapies therapeutic patients patient people person persons adults adult older elderly children
effect effects efficacy effectiveness comparative safety outcomes outcome risk risks associated association use using used care
interventions intervention approach approaches role new cochrane database report results prospective retrospective cohort
observational population screening disease diseases disorder disorders chronic acute primary secondary prevention preventing
year years living one two three early late post prior pre reducing reduce reduction individual individuals experiencing
high low strategy strategies pharmacological pharmacologic nonpharmacological among factor factors impact following related pilot
program phase lesson lessons learned advance advances current focused perspective overview evaluation assessment implication
implications women men american european canadian british japanese chinese korean australian asian world college academy
federation institute foundation organization joint expert panel working group service
""".split())
# Tên tổ chức trong tiêu đề guideline («American Heart Association/American Stroke Association») — bỏ cả cụm để «heart» của tên
# hội không thành từ chủ đề của một guideline đột quỵ.
_RE_TO_CHUC = r"\b(american|european|canadian|british|japanese|chinese|korean|australian|asian|world)\s+[a-z ]{0,40}?" \
              r"(association|society|college|academy|federation|foundation|organization)\b"


def _so_it(w: str) -> str:
    """Bỏ số nhiều tiếng Anh đơn giản: -ies → -y; -s (trừ -ss, -us, -is)."""
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        return w[:-1]
    return w


def tu_khoa_en_thu_tu(tieu_de: str) -> list:
    """Từ chủ đề của một tiêu đề tiếng Anh THEO THỨ TỰ xuất hiện (chữ thường, tách gạch nối, bỏ số nhiều đơn giản, bỏ khung
    câu, bỏ trùng)."""
    import re as _re
    ra: list = []
    t = _re.sub(_RE_TO_CHUC, " ", str(tieu_de or "").lower())
    for w in _re.findall(r"[a-z][a-z0-9]+", t.replace("-", " ")):
        if w in _TU_CHUNG_EN:
            continue
        w = _so_it(w)
        if len(w) > 2 and w not in _TU_CHUNG_EN and w not in ra:
            ra.append(w)
    return ra


# ── So khớp (KHÔNG dùng cho câu tìm `cau_tim`): chuẩn chính tả Anh–Mỹ + mở rộng viết tắt bệnh. Đo 13/12/2026: «Budesonide/
# formoterol vs. salmeterol/fluticasone in COPD» không chung từ đối tượng nào với nguồn «…in chronic obstructive pulmonary
# disease» nếu không mở «copd»; «apnoea»/«apnea», «behavioural»/«behavioral» là cùng một từ.
_CHINH_TA = {"apnoea": "apnea", "oesophageal": "esophageal", "oesophagitis": "esophagitis", "behavioural": "behavioral",
             "behaviour": "behavior", "haemorrhage": "hemorrhage", "haemorrhagic": "hemorrhagic", "anaemia": "anemia",
             "oedema": "edema", "paediatric": "pediatric", "tumour": "tumor", "diarrhoea": "diarrhea", "leukaemia": "leukemia",
             "ischaemic": "ischemic", "ischaemia": "ischemia", "hospitalisation": "hospitalization", "programme": "program",
             "glycaemic": "glycemic", "hypoglycaemia": "hypoglycemia", "haematological": "hematological"}
_VIET_TAT = {"copd": ("obstructive", "pulmonary"), "aecopd": ("obstructive", "pulmonary"), "osa": ("obstructive", "sleep", "apnea"),
             "ckd": ("kidney",), "aki": ("kidney", "injury"), "gerd": ("reflux",), "gord": ("reflux",), "ibs": ("irritable", "bowel"),
             "ibd": ("inflammatory", "bowel"), "ptsd": ("posttraumatic", "traumatic", "stress"), "t2d": ("diabete",),
             "t2dm": ("diabete",), "hcc": ("hepatocellular", "carcinoma"), "nafld": ("fatty", "liver"), "masld": ("steatotic", "liver"),
             "nash": ("steatohepatitis",), "mash": ("steatohepatitis",), "uti": ("urinary", "infection"),
             "bph": ("prostatic", "hyperplasia"), "oab": ("overactive", "bladder"), "vte": ("venous", "thromboembolism"),
             "dvt": ("venous", "thrombosis"), "adhd": ("attention", "deficit", "hyperactivity"), "mdd": ("depressive",),
             "gad": ("anxiety",), "sle": ("lupus", "erythematosus"), "crps": ("regional", "pain"),
             "axspa": ("axial", "spondyloarthritis"), "hfref": ("heart", "failure"), "hfpef": ("heart", "failure"),
             "nsclc": ("lung", "cancer")}


def tu_khoa_en(tieu_de: str) -> frozenset:
    """Từ chủ đề để SO KHỚP: như `tu_khoa_en_thu_tu`, thêm chuẩn chính tả Anh→Mỹ và từ của dạng viết đủ cho viết tắt bệnh."""
    ra = set()
    for w in tu_khoa_en_thu_tu(tieu_de):
        ra.add(_CHINH_TA.get(w, w))
        ra.update(_VIET_TAT.get(w, ()))
    return frozenset(ra)


# Từ KHÔNG BAO GIỜ làm NEO chủ đề (vẫn được đếm vào «≥ 2 từ chung», nhưng một mình chúng không nói hai bài cùng vấn đề): khung
# thiết kế/thời gian, tên hội/chuyên khoa, nhóm can thiệp chung, kết cục chung, bối cảnh. Mỗi từ có mặt trong một cặp khớp lạc
# chủ đề đo 13/12/2026 (vd «double»+«blind»: naltrexone đau xơ cơ ↔ oxytocin sa sút trí tuệ; «antibiotic»+«prophylaxis»;
# «diagnostic»+«accuracy»: HCC ↔ hoại tử chỏm xương đùi; «eta» làm neo duy nhất của «2013 ETA Guideline: …»; từ QUẦN THỂ:
# «…Unhealthy Alcohol Use in Adolescents and Adults» có neo duy nhất «adolescent» ⇒ loại oan bài cùng vấn đề).
_TU_KHONG_NEO = frozenset("""
double blind single placebo multicentre multicenter multicentric open label parallel crossover term long short week month daily
once twice hoc ancillary pooled protocol version official guidance synopsis executive summary inform
diagnosis diagnostic accuracy prevalence incidence test testing classification criteria
acg aga aua eau kdigo esc esmo eular acr ats ers jrs alat aasld easl ada easd aha acc idsa nccn asco gina seom aace eta ata
rheumatology cardiology gastroenterology hepatology endocrinology neurology urology oncology psychiatry pulmonology nephrology
dermatology medicine physician surgeon
antibiotic antimicrobial prophylaxis prophylactic procedure dose dosing drug medication agent inhibitor supplement
supplementation symptom sign program
mortality survival hospitalization death quality event adverse function
health setting outpatient inpatient hospital clinic community dwelling age compared matched control improve influence
adolescent youth veteran military participant resident volunteer healthy vietnamese
""".split())
# Giới từ mở đoạn ĐỐI TƯỢNG trong tiêu đề («X for Y», «X in Y», «X among Y», «Effect of X on Y»); đoạn dừng ở «:» «.» «;» «?».
_RE_NOI = re.compile(r"\b(for|in|among|on)\b")


def tu_doan_doi_tuong(tieu_de: str) -> frozenset | None:
    """Từ chủ đề (trừ `_TU_KHONG_NEO`) của ĐOẠN ĐỐI TƯỢNG: sau giới từ đầu tiên `_RE_NOI` tới dấu ngắt câu «: . ; ?» — cộng nhãn
    trước dấu «:» nếu giới từ đứng sau nó («Atrial fibrillation: rate control in …»). Tiêu đề không có giới từ ⇒ None."""
    t = re.sub(_RE_TO_CHUC, " ", str(tieu_de or "").lower())
    m = _RE_NOI.search(t)
    if not m:
        return None
    doan = re.split(r"[:.;?]", t[m.end():], maxsplit=1)[0]
    c = t.find(":")
    if 0 <= c < m.start():
        doan += " " + t[:c]
    return tu_khoa_en(doan) - _TU_KHONG_NEO


def tu_neo_chu_de(tieu_de_goc: str) -> frozenset:
    """Từ NEO của một tiêu đề nguồn = `tu_doan_doi_tuong`; không có giới từ, hoặc đoạn rỗng (toàn từ chung: «in adult
    patients», «in outpatient settings») ⇒ lùi về cả tiêu đề (trừ `_TU_KHONG_NEO`). Vẫn rỗng ⇒ frozenset() = không đòi neo
    (giữ luật cũ ≥ 2 từ chung). Tất định, không mạng."""
    return tu_doan_doi_tuong(tieu_de_goc) or (tu_khoa_en(tieu_de_goc) - _TU_KHONG_NEO)


SO_TU_TIM = 4                  # số từ chủ đề đầu tiên của tiêu đề nguồn đem tìm (AND, trường tiêu đề/tóm tắt)
LOAI_TIM = ('(systematic review[pt] OR meta-analysis[pt] OR guideline[pt] OR practice guideline[pt] OR '
            'randomized controlled trial[pt])')


def cau_tim(tieu_de_goc: str, nam_goc: int | None, so_tu: int = SO_TU_TIM) -> str:
    """Câu tìm PubMed TẤT ĐỊNH từ tiêu đề nguồn: ≤ `so_tu` từ chủ đề đầu tiên (AND, [tiab]; từ ≥ 5 ký tự cắt đuôi `*` để bắt cả
    số nhiều, vì [tiab] không tự biến hình) · loại bài cao · năm > nguồn. Tiêu đề không có từ chủ đề ⇒ "" (không tìm)."""
    tu = tu_khoa_en_thu_tu(tieu_de_goc)[:so_tu]
    if not tu:
        return ""
    cau = "(%s) AND %s" % (" AND ".join(("%s*[tiab]" if len(w) >= 5 else "%s[tiab]") % w for w in tu), LOAI_TIM)
    if nam_goc:
        cau += " AND %d:3000[dp]" % (nam_goc + 1)
    return cau


def doi_esummary(m: dict) -> str:
    """DOI của một bản ghi esummary (`articleids` idtype=doi; thiếu ⇒ `elocationid` «doi: …»); không có ⇒ "". 13/12/2026 (bác sĩ:
    «Đã xây dựng làn Chrome giúp hoàn thiện các chứng cứ,khoảng trống»): ứng viên khoảng trống chưa có toàn văn đi LÀN CHROME, mà
    làn cần URL bài — giữ DOI ngay từ lượt tìm thay vì đoán sau (KHÔNG đoán DOI)."""
    for a in (m or {}).get("articleids") or []:
        if isinstance(a, dict) and a.get("idtype") == "doi" and str(a.get("value") or "").strip().startswith("10."):
            return str(a["value"]).strip()
    e = re.search(r"doi:\s*(10\.\S+)", str((m or {}).get("elocationid") or ""), re.I)
    return e.group(1).rstrip(".;,") if e else ""


def khop_chu_de(nguon_tk: frozenset, tieu_de_uv: str, neo: frozenset = frozenset()) -> tuple | None:
    """Từ chủ đề chung giữa nguồn và ứng viên nếu ĐỦ (≥ 2, hoặc = số từ chủ đề của nguồn khi nguồn chỉ có 1) VÀ — khi `neo`
    (từ neo của nguồn, `tu_neo_chu_de`) không rỗng — gồm ít nhất một từ neo của nguồn HOẶC một từ thuộc đoạn đối tượng của
    CHÍNH ứng viên (đối xứng: nguồn «Vitamin C to Prevent Complex Regional Pain Syndrome in Patients With Distal Radius
    Fractures» có neo «distal radius fracture», ứng viên «Effect of Perioperative Vitamin C on the Incidence of Complex Regional
    Pain Syndrome» nêu đối tượng của nó đúng bằng từ của nguồn ⇒ cùng vấn đề; «Antibiotic prophylaxis for leptospirosis» có đối
    tượng «leptospirosis» không chung ⇒ lạc). Không đủ ⇒ None.
    Nguồn không có từ chủ đề nào (tiêu đề vắng) ⇒ () = chưa đối chiếu được, giữ ứng viên."""
    if not nguon_tk:
        return ()
    chung = nguon_tk & tu_khoa_en(tieu_de_uv)
    if len(chung) < min(2, len(nguon_tk)):
        return None
    if neo and not (chung & neo) and not (chung & (tu_doan_doi_tuong(tieu_de_uv) or frozenset())):
        return None             # chỉ chung từ can thiệp/khung thiết kế — khác vấn đề (đo 13/12/2026, xem đầu tệp)
    return tuple(sorted(chung))


SO_BUOC_CAP_NHAT = 4            # số bước tối đa theo chuỗi «Update in» (pub2 → pub3 → pub4 …), chống vòng lặp
_RE_COCHRANE = re.compile(r"^10\.1002/14651858\.(cd\d+)(?:\.pub(\d+))?$", re.I)


def ban_cap_nhat(m: dict) -> list:
    """PMID các BẢN CẬP NHẬT của một bản ghi esummary: phần tử `references` có `reftype` «Update in» (PubMed
    CommentsCorrections). Đo 13/12/2026 trên 20464758 (CD007891.pub2): `"references": [{"refsource": "…CD007891.pub3.",
    "reftype": "Update in", "pmid": 23728670, "note": ""}]`; bản mới mang «Update of» (không phải bản cập nhật). Không có ⇒ []."""
    ra = []
    for r in (m or {}).get("references") or []:
        if isinstance(r, dict) and re.sub(r"[\s_]", "", str(r.get("reftype") or "")).lower() == "updatein":
            p = str(r.get("pmid") or "").strip()
            if p.isdigit() and p not in ra:
                ra.append(p)
    return ra


def khoa_cochrane(doi: str) -> tuple | None:
    """(mã CD, số bản) của DOI tổng quan Cochrane `10.1002/14651858.CDxxxxxx[.pubN]` (không «.pubN» = bản 1); khác ⇒ None."""
    m = _RE_COCHRANE.match(str(doi or "").strip())
    return (m.group(1).upper(), int(m.group(2) or 1)) if m else None


def _ban_hien_hanh(pmid: str, tom: dict) -> tuple:
    """Theo chuỗi «Update in» trong các bản ghi đã có `tom` → ("xong", PMID bản hiện hành) hoặc ("thieu", PMID chưa có bản ghi).
    Nhiều bản cập nhật ⇒ PMID lớn nhất (cấp sau). Vòng lặp/chuỗi quá dài ⇒ dừng ở bản cuối đã đi tới."""
    p, da = str(pmid), set()
    for _ in range(SO_BUOC_CAP_NHAT + 1):
        da.add(p)
        moi = [x for x in ban_cap_nhat(tom.get(p)) if x not in da]
        if not moi:
            return "xong", p
        p = max(moi, key=int)
        if p not in tom:
            return "thieu", p
    return "xong", p


def thay_ban_hien_hanh(ra: list, tom: dict, goi, eutils: str, dung_uv) -> tuple:
    """Thay mỗi ứng viên ĐÃ CÓ BẢN CẬP NHẬT bằng bản hiện hành. `ra`: ứng viên đã lọc; `tom`: {pmid: bản ghi esummary} đã có;
    `dung_uv(pmid, bản ghi, cũ)` dựng ứng viên mới. Trả (ứng viên, [bản bị thay], thiếu_bản_mới?).
    Bản mới chưa có ⇒ esummary thêm (một lời gọi mỗi bước chuỗi). Không lấy được ⇒ bản cũ RA KHỎI danh sách (ghi `ban_bi_thay`
    kèm PMID bản mới) và báo thiếu — không bao giờ giữ bản cũ như ứng viên, không đoán metadata bản mới."""
    tom = dict(tom)
    thieu, da_tra = False, set()
    for _ in range(SO_BUOC_CAP_NHAT):
        can = sorted({p for u in ra for (tt, p) in [_ban_hien_hanh(u["pmid"], tom)] if tt == "thieu" and p not in da_tra}, key=int)
        if not can:
            break
        da_tra.update(can)
        time.sleep(NGHI_GIUA_LOI_GOI)
        s = goi("%sesummary.fcgi?db=pubmed&retmode=json&id=%s" % (eutils, ",".join(can)))
        if s is None or s.get("error") or "result" not in s:
            thieu = True
            break
        for p in can:
            m = (s.get("result") or {}).get(p)
            if m and not m.get("error"):
                tom[p] = m
        if not any(p in tom for p in can):
            thieu = True
            break
    moi, bi_thay, co = [], [], {u["pmid"] for u in ra if not ban_cap_nhat(tom.get(u["pmid"]))}
    for u in ra:
        tt, p = _ban_hien_hanh(u["pmid"], tom)
        if p == u["pmid"]:
            moi.append(u)
            continue
        if tt != "xong":
            thieu = True
            bi_thay.append({"pmid": u["pmid"], "ban_moi": p, "ly_do": "có bản cập nhật trên PubMed — chưa lấy được thông tin bản mới"})
            continue
        bi_thay.append({"pmid": u["pmid"], "ban_moi": p, "ly_do": "có bản cập nhật trên PubMed (Update in)"})
        if p in co:
            continue                                  # bản hiện hành đã là ứng viên — chỉ bỏ bản cũ
        co.add(p)
        moi.append(dung_uv(p, tom[p], u))
    return moi, bi_thay, thieu


def thong_tin_nguon(pmids: list[str], goi=None, lo: int = LO_ESUMMARY) -> dict | None:
    """{pmid: (năm | None, tiêu đề)} từ esummary, chia lô ≤ `lo` UID mỗi lời gọi (giới hạn GET của NCBI). Một lô không hỏi được
    ⇒ None cho CẢ lượt (đóng theo mặc định: nguồn thiếu năm sẽ bị tìm không lọc năm — sai nghĩa — nên không trả kết quả nửa vời)."""
    if not pmids:
        return {}
    pm = _pubmed()
    goi = goi or pm._goi
    lo = max(1, int(lo))
    ra = {}
    for k in range(0, len(pmids), lo):
        phan = pmids[k:k + lo]
        if k:
            time.sleep(NGHI_GIUA_LOI_GOI)
        s = goi("%sesummary.fcgi?db=pubmed&retmode=json&id=%s" % (pm.EUTILS, ",".join(phan)))
        if s is None or s.get("error") or "result" not in s:
            return None
        for p in phan:
            m = (s.get("result") or {}).get(p) or {}
            if m and not m.get("error"):
                ra[p] = (pm._nam(str(m.get("pubdate") or "")), str(m.get("title") or ""))
    return ra


def _loai_tong_quan(pubtype) -> str:
    pts = " ".join(pubtype or []).lower()
    if "guideline" in pts:
        return "Guideline"
    if "meta-analysis" in pts:
        return "Phân tích gộp"
    return "Tổng quan hệ thống"


def _loai_moi(pubtype) -> str:
    pts = " ".join(pubtype or []).lower()
    return "RCT" if ("randomized controlled trial" in pts and not any(x in pts for x in ("meta-analysis", "systematic review",
                                                                                          "guideline"))) else _loai_tong_quan(pubtype)


# (linkname, lọc loại bài, nhãn loại, số bài liên kết đầu danh sách đem xét, số ứng viên tối đa, xếp mới nhất trước?)
TUYEN = {
    "tong_quan": ("pubmed_pubmed_reviews", lambda pts: any(x in pts for x in ("systematic review", "meta-analysis", "guideline")),
                  _loai_tong_quan, 40, 4, True),
    "rct": ("pubmed_pubmed", lambda pts: "randomized controlled trial" in pts, lambda _pt: "RCT", SO_TUONG_TU_XET, SO_RCT_TOI_DA,
            False),
    "tu_khoa": ("", lambda pts: any(x in pts for x in ("systematic review", "meta-analysis", "guideline",
                                                       "randomized controlled trial")), _loai_moi, 20, 3, False),
}


def lien_ket_moi_hon(pmid: str, tuyen: str, nam_goc: int | None, nguon_tk: frozenset, goi=None, tieu_de_goc: str = "") -> dict | None:
    """Ứng viên MỚI HƠN qua một tuyến PubMed (liên kết `tong_quan`/`rct`, hoặc tìm theo từ chủ đề `tu_khoa`), lọc loại bài +
    CHUNG TỪ CHỦ ĐỀ với nguồn. Trả {"ung_vien": [...], "so_lac": n} — đã hỏi được (danh sách có thể rỗng); None — không hỏi được."""
    linkname, loc, loai_cua, so_xet, toi_da, moi_truoc = TUYEN[tuyen]
    pm = _pubmed()
    goi = goi or pm._goi
    if tuyen == "tu_khoa":
        import urllib.parse as _up
        cau, ids = "", []
        for so_tu in (SO_TU_TIM, 2):          # 4 từ AND quá hẹp (0 kết quả) ⇒ nới về 2 từ đầu, một lần
            cau_thu = cau_tim(tieu_de_goc, nam_goc, so_tu)
            if not cau_thu or cau_thu == cau:
                break
            cau = cau_thu
            j = goi("%sesearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax=%d&term=%s" % (pm.EUTILS, so_xet, _up.quote(cau)))
            if j is None or j.get("error") or "esearchresult" not in j:
                return None
            ids = [str(x) for x in ((j.get("esearchresult") or {}).get("idlist") or [])]
            if ids:
                break
            time.sleep(NGHI_GIUA_LOI_GOI)
        if not cau:
            return {"ung_vien": [], "so_lac": 0}
    else:
        j = goi("%selink.fcgi?dbfrom=pubmed&db=pubmed&retmode=json&linkname=%s&id=%s" % (pm.EUTILS, linkname, pmid))
        if j is None or j.get("error") or "linksets" not in j:
            return None
        ids = []
        for ls in (j.get("linksets") or []):
            for db in (ls.get("linksetdbs") or []):
                ids += [str(x) for x in (db.get("links") or [])]
    ids = [i for i in dict.fromkeys(ids) if i != str(pmid)][:so_xet]
    if not ids:
        return {"ung_vien": [], "so_lac": 0, **({"cau_tim": cau} if tuyen == "tu_khoa" else {})}
    time.sleep(NGHI_GIUA_LOI_GOI)
    s = goi("%sesummary.fcgi?db=pubmed&retmode=json&id=%s" % (pm.EUTILS, ",".join(ids)))
    if s is None or s.get("error") or "result" not in s:
        return None
    neo = tu_neo_chu_de(tieu_de_goc) if tieu_de_goc else frozenset()

    def dung_uv(i: str, m: dict, khop) -> dict:
        tieu_de = str(m.get("title") or "")
        uv = {"pmid": i, "nam": pm._nam(str(m.get("pubdate") or "")), "tieu_de": tieu_de[:200], "tap_chi": str(m.get("source") or ""),
              "loai": loai_cua(m.get("pubtype")), "khop": list(khop)}
        doi = doi_esummary(m)
        if doi:
            uv["doi"] = doi
        return uv

    ra, lac, doc_duoc, tom = [], 0, 0, {}
    for i in ids:
        m = (s.get("result") or {}).get(i)
        if not m or m.get("error"):
            continue
        doc_duoc += 1
        tom[i] = m
        n = pm._nam(str(m.get("pubdate") or ""))
        pts = " ".join(m.get("pubtype") or []).lower()
        if n is None or (nam_goc is not None and n <= nam_goc) or not loc(pts):
            continue
        khop = khop_chu_de(nguon_tk, str(m.get("title") or ""), neo)
        if khop is None:
            lac += 1
            continue
        ra.append(dung_uv(i, m, khop))
    if not doc_duoc:
        return None            # mọi bài liên kết đều đọc lỗi từng-id ⇒ chưa kiểm được gì, KHÔNG đọc thành «không có»

    def dung_ban_moi(p: str, m: dict, cu: dict) -> dict:
        # Bản hiện hành của CÙNG bài (PubMed nối «Update in») — cùng vấn đề theo xuất xứ, nên giữ từ khớp của bản cũ nếu tiêu đề
        # bản mới đổi chữ; nhãn rút bài tra lại (không mang `rut` của bản cũ).
        uv = dung_uv(p, m, khop_chu_de(nguon_tk, str(m.get("title") or ""), neo) or cu.get("khop") or ())
        uv["nam"] = uv["nam"] or cu.get("nam")
        uv["thay_ban_cu"] = cu["pmid"]
        return uv

    ra, bi_thay, thieu_ban_moi = thay_ban_hien_hanh(ra, tom, goi, pm.EUTILS, dung_ban_moi)
    if moi_truoc:
        ra.sort(key=lambda x: -(x["nam"] or 0))
    kq = {"ung_vien": ra[:toi_da], "so_lac": lac}
    if bi_thay:
        kq["ban_bi_thay"] = bi_thay
    if thieu_ban_moi:
        kq["thieu_ban_moi"] = True
    if tuyen == "tu_khoa":
        kq["cau_tim"] = cau
    return kq


TEN_TUYEN = {"tong_quan": "tổng quan/gộp/guideline liên kết", "rct": "RCT tương tự", "tu_khoa": "tìm theo từ chủ đề"}


def tim_mot_nguon(pmid: str, nam_goc: int | None, tieu_de_goc: str = "", ham_lk=None) -> dict:
    """Bản ghi kết quả cho MỘT nguồn (chưa có nhãn rút bài)."""
    ham_lk = ham_lk or lien_ket_moi_hon
    tk = tu_khoa_en(tieu_de_goc)
    kq = {}
    for t in ("tong_quan", "rct", "tu_khoa"):
        kq[t] = ham_lk(pmid, t, nam_goc, tk, tieu_de_goc=tieu_de_goc)
        time.sleep(NGHI_GIUA_LOI_GOI)
    uv, thay, bi_thay = [], set(), {}
    for t in ("tong_quan", "tu_khoa", "rct"):          # tổng quan trước, rồi tìm theo từ chủ đề, rồi RCT tương tự; bỏ trùng PMID
        for u in (kq[t] or {}).get("ung_vien") or []:
            if u["pmid"] not in thay:
                thay.add(u["pmid"])
                uv.append(dict(u, tuyen=t))
        for b in (kq[t] or {}).get("ban_bi_thay") or []:
            bi_thay.setdefault(b["pmid"], b)
    uv, cu_cochrane = bo_ban_cochrane_cu(uv)
    for b in cu_cochrane:
        bi_thay.setdefault(b["pmid"], b)
    hong = [TEN_TUYEN[t] for t in ("tong_quan", "rct", "tu_khoa") if kq[t] is None]
    if any((kq[t] or {}).get("thieu_ban_moi") for t in kq):
        hong.append("bản cập nhật (Update in)")
    rec = {"do_duoc": bool(uv) or not hong, "nam_goc": nam_goc, "tieu_de_goc": tieu_de_goc[:200], "ung_vien": uv,
           "so_lac": sum(int((kq[t] or {}).get("so_lac") or 0) for t in kq), "cau_tim": str((kq["tu_khoa"] or {}).get("cau_tim") or "")}
    if bi_thay:
        rec["ban_bi_thay"] = [bi_thay[k] for k in sorted(bi_thay, key=int)]
    if hong:
        rec["ly_do"] = "không hỏi được PubMed phần %s" % " và ".join(hong)
    return rec


def bo_ban_cochrane_cu(uv: list) -> tuple:
    """Hai ứng viên là hai bản của CÙNG tổng quan Cochrane (DOI `…CDxxxxxx.pubN`) ⇒ giữ bản `pubN` cao nhất, bản kia vào danh
    sách bị thay. Chỉ dựa DOI do PubMed trả (không đoán); ứng viên không DOI Cochrane giữ nguyên. Trả (ứng viên, [bị thay])."""
    cao: dict = {}
    for u in uv:
        k = khoa_cochrane(u.get("doi"))
        if k and (k[0] not in cao or k[1] > cao[k[0]][0]):
            cao[k[0]] = (k[1], u["pmid"])
    giu, bo = [], []
    for u in uv:
        k = khoa_cochrane(u.get("doi"))
        if k and cao[k[0]][1] != u["pmid"]:
            bo.append({"pmid": u["pmid"], "ban_moi": cao[k[0]][1],
                       "ly_do": "cùng tổng quan Cochrane %s — bản .pub%d cũ hơn .pub%d" % (k[0], k[1], cao[k[0]][0])})
        else:
            giu.append(u)
    return giu, bo


NHAN_CHUA_KIEM = "⚠️ chưa kiểm rút bài"


def _can_tra_rut(u: dict) -> bool:
    """Ứng viên cần tra rút bài: chưa có nhãn, hoặc nhãn «chưa kiểm» của lượt trước (KHÔNG BIẾT phải được tra lại — bản cũ coi
    «chưa kiểm» là đã có nhãn nên không bao giờ tra lại: đo 13/12/2026, 1.724/1.730 ứng viên kẹt «chưa kiểm» vĩnh viễn)."""
    rut = u.get("rut")
    return not rut or str(rut).startswith("⚠️ chưa kiểm")


def dem_chua_kiem(ket: dict) -> int:
    """Số ứng viên đang mang nhãn «chưa kiểm rút bài» (hoặc chưa có nhãn)."""
    return sum(1 for r in (ket or {}).values() if isinstance(r, dict)
               for u in (r.get("ung_vien") or []) if isinstance(u, dict) and _can_tra_rut(u))


def gan_rut_bai(ket: dict, ham_rut=None, goc: Path | None = None) -> None:
    """Gắn nhãn rút bài (chuỗi 3 tầng) cho MỌI ứng viên chưa có nhãn hoặc còn «chưa kiểm». Không tra được ⇒ «⚠️ chưa kiểm rút
    bài» (không đoán). Nhãn ✓/🔴 đã có giữ nguyên.
    `goc`: thư mục dữ liệu (cây chính). Chạy từ worktree thì repo y khoa không nằm cạnh tools/ ⇒ trỏ `REPO` của mô-đun mượn về
    `goc` để CLI rút bài tìm thấy repo y khoa (đo 05/12: từ worktree mọi ứng viên rơi về «chưa kiểm» vì lý do này)."""
    if ham_rut is None:
        dccm = _nap("_dccm_tim_kt", "dat_canh_chung_cu_moi.py")
        if goc is not None and (Path(goc) / "medical-ebm-automation").is_dir():
            dccm.REPO = Path(goc)
        ham_rut = dccm._tra_rut_bai
    pmids = sorted({u["pmid"] for r in ket.values() for u in (r.get("ung_vien") or []) if _can_tra_rut(u)})
    if not pmids:
        return
    try:
        nhan = ham_rut(pmids) or {}
    except Exception:  # noqa: BLE001 — lỗi công cụ rút bài ⇒ giữ «chưa kiểm», không làm hỏng cả lượt
        nhan = {}
    for r in ket.values():
        for u in (r.get("ung_vien") or []):
            if _can_tra_rut(u):
                u["rut"] = nhan.get(u["pmid"]) or NHAN_CHUA_KIEM


# ───────────────────────────── chọn khoảng trống ─────────────────────────────
def chon_nguon(kts: list, cu: dict, hom_nay: dt.date, top: int, lam_lai: bool = False) -> tuple[list, int]:
    """(danh sách PMID nguồn cần tìm theo thứ tự hạng, số khoảng trống ưu tiên bỏ qua vì nguồn chỉ có DOI). Bỏ nguồn đã tìm
    được trong `HAN_NGAY` ngày (trừ `lam_lai`); nguồn lần trước không hỏi được thì tìm lại."""
    chon, chi_doi, thay = [], 0, set()
    for g in kts:
        k = g.khoa_nguon
        if not k or k in thay:
            continue
        thay.add(k)
        if not k.startswith("PMID:"):
            chi_doi += 1
            continue
        rec = cu.get(k)
        if not lam_lai and isinstance(rec, dict) and rec.get("do_duoc"):
            try:
                if (hom_nay - dt.date.fromisoformat(str(rec.get("do_luc") or ""))).days <= HAN_NGAY:
                    continue
            except ValueError:
                pass
        chon.append(k.split(":", 1)[1])
        if len(chon) >= top:
            break
    return chon, chi_doi


def chon_nguon_doi(kts: list, cu: dict, hom_nay: dt.date, top: int, lam_lai: bool = False) -> list[str]:
    """DOI của khoảng trống ưu tiên mà nguồn CHỈ mang DOI (khoá «DOI:…»), theo thứ tự hạng, bỏ nguồn đã tìm được trong `HAN_NGAY`
    ngày (trừ `lam_lai`). 16/12/2026 (bác sĩ: «Việc kiểm ra hoàn thiện chứng cứ và khoảng trống sao vấn chưa hoàn thiện…»): lượt
    tìm cũ BỎ mọi nguồn chỉ DOI («chưa tìm theo DOI») nên khoảng trống ấy mãi đứng ở «⚪ chưa tìm» của hàng chờ — nay phân giải
    DOI → PMID (`doi_sang_pmid`) rồi tìm như nguồn PMID, ghi kết quả dưới CHÍNH khoá «DOI:…» mà hàng chờ tra."""
    ra, thay, tran = [], set(), max(0, int(top))
    if not tran:
        return ra
    for g in kts:
        k = str(getattr(g, "khoa_nguon", "") or "")
        if not k.startswith("DOI:") or k in thay:
            continue
        thay.add(k)
        rec = cu.get(k)
        if not lam_lai and isinstance(rec, dict) and rec.get("do_duoc"):
            try:
                if (hom_nay - dt.date.fromisoformat(str(rec.get("do_luc") or ""))).days <= HAN_NGAY:
                    continue
            except ValueError:
                pass
        ra.append(k.split(":", 1)[1])
        if len(ra) >= tran:
            break
    return ra


def doi_sang_pmid(dois: list[str], goi=None) -> dict:
    """{doi: PMID | "" | None}. PMID chỉ nhận khi PubMed `"<doi>"[aid]` trả ĐÚNG MỘT PMID và DOI của chính bản ghi esummary đó
    TRÙNG DOI hỏi (hai chiều — cùng luật `nap_endnote_de_tai.phan_giai_pmid`; không đoán). "" = đã hỏi được mà PubMed không có
    đúng một bản ghi khớp (KHÔNG tìm theo liên kết PubMed được); None = không hỏi được (mạng/NCBI chặn) — không phải «không có»."""
    pm = _pubmed()
    goi = goi or pm._goi
    ra: dict = {}
    for i, d in enumerate(dois):
        if i:
            time.sleep(NGHI_GIUA_LOI_GOI)
        s = goi("%sesearch.fcgi?db=pubmed&retmode=json&retmax=3&term=%s" % (
            pm.EUTILS, urllib.parse.quote('"' + d + '"[aid]')))
        if s is None or "esearchresult" not in s:
            ra[d] = None
            continue
        ids = [str(x) for x in (s.get("esearchresult") or {}).get("idlist") or []]
        if len(ids) != 1:
            ra[d] = ""
            continue
        time.sleep(NGHI_GIUA_LOI_GOI)
        m = goi("%sesummary.fcgi?db=pubmed&retmode=json&id=%s" % (pm.EUTILS, ids[0]))
        if m is None or "result" not in m:
            ra[d] = None
            continue
        ra[d] = ids[0] if doi_esummary((m.get("result") or {}).get(ids[0]) or {}).lower() == d.strip().lower() else ""
    return ra


def gan_ket_qua_doi(moi: dict, doi_pmid: dict, pmid_chon: set | None = None) -> dict:
    """Chép bản ghi tìm theo PMID sang khoá «DOI:…» của nguồn chỉ DOI (thêm `pmid_phan_giai`; bản sao sâu — không dùng chung
    danh sách ứng viên). PMID chỉ tìm VÌ phân giải DOI (không thuộc `pmid_chon`) không giữ khoá «PMID:…» riêng — không khoảng trống
    nào tra khoá đó. DOI không phân giải được ⇒ bản ghi `do_duoc` False có lý do — hàng chờ báo ⚪ có lời, không im lặng ở «chưa
    tìm»; `gop_ket_qua` không để bản này đè bản cũ tốt."""
    ra = dict(moi)
    for d, p in doi_pmid.items():
        k = "DOI:" + d
        if p and isinstance(moi.get("PMID:" + p), dict):
            ra[k] = dict(json.loads(json.dumps(moi["PMID:" + p])), pmid_phan_giai=p)
            if pmid_chon is not None and p not in pmid_chon:
                ra.pop("PMID:" + p, None)
        elif p == "":
            ra[k] = {"do_duoc": False, "ung_vien": [],
                     "ly_do": "DOI không có đúng một bản ghi PubMed trùng DOI — không tìm theo liên kết PubMed được"}
        else:
            ra[k] = {"do_duoc": False, "ung_vien": [], "ly_do": "không hỏi được PubMed để phân giải DOI sang PMID"}
    return ra


def tim(pmids: list[str], ham_nguon=None, ham_mot=None, in_ra=print) -> tuple[dict, int]:
    """Tìm cho danh sách nguồn. Trả ({«PMID:x»: bản ghi}, số nguồn hỏi được PubMed)."""
    ham_nguon = ham_nguon or thong_tin_nguon
    ham_mot = ham_mot or tim_mot_nguon
    ket: dict = {}
    tt = ham_nguon(pmids)
    if tt is None:
        for p in pmids:
            ket["PMID:" + p] = {"do_duoc": False, "ly_do": "không hỏi được PubMed (esummary năm xuất bản)", "ung_vien": []}
        return ket, 0
    hoi_duoc, loi_lien = 0, 0
    for i, p in enumerate(pmids):
        if loi_lien >= DUNG_SAU_LOI_LIEN_TIEP:
            ket["PMID:" + p] = {"do_duoc": False, "ly_do": "lượt dừng sớm: PubMed không trả lời %d nguồn liên tiếp" % loi_lien,
                                "ung_vien": []}
            continue
        nam_goc, tieu_de_goc = tt.get(p, (None, ""))
        rec = ham_mot(p, nam_goc, tieu_de_goc)
        ket["PMID:" + p] = rec
        if rec.get("do_duoc") and "ly_do" not in rec:
            hoi_duoc += 1
            loi_lien = 0
        elif rec.get("do_duoc"):
            hoi_duoc += 1
            loi_lien += 1
        else:
            loi_lien += 1
        in_ra("  [%d/%d] PMID %s (%s): %s" % (i + 1, len(pmids), p, nam_goc or "?",
                                             ("%d ứng viên · loại %d bài lạc chủ đề" % (len(rec.get("ung_vien") or []),
                                                                                        int(rec.get("so_lac") or 0)))
                                             if rec.get("do_duoc") else "⚪ " + str(rec.get("ly_do"))))
        time.sleep(NGHI_GIUA_LOI_GOI)
    return ket, hoi_duoc


def gop_ket_qua(cu: dict | None, moi: dict, hom_nay: dt.date) -> dict:
    """Gộp kết quả mới vào tệp cũ. Mỗi nguồn mang `do_luc` riêng. Bản cũ ĐÃ hỏi được KHÔNG bị bản mới không hỏi được đè
    (không đo được ≠ đã hết ứng viên)."""
    ket = dict(((cu or {}).get("ket") or {})) if isinstance(cu, dict) else {}
    for k, rec in moi.items():
        rec = dict(rec, do_luc=hom_nay.isoformat())
        if not rec.get("do_duoc") and isinstance(ket.get(k), dict) and ket[k].get("do_duoc"):
            continue
        ket[k] = rec
    return {"phien_ban": 1, "do_luc": hom_nay.isoformat(), "ket": dict(sorted(ket.items()))}


# ───────────────────────────── dữ liệu kho ─────────────────────────────
def nap_kho_khoang_trong(goc: Path, ung_vien: dict | None):
    """MỘT trình tự nạp kho khoảng trống DÙNG CHUNG (12/12/2026 — trước đó `chon_ung_vien_khoang_trong.doc_kho` (G2) chép lại
    trình tự này; sửa một bên quên bên kia ⇒ hai làn phân loại lệch nhau). Dashboard HIỆN HÀNH đã qua cổng liêm chính ngoại
    tuyến (cache cổng của manifest vault — chỉ dashboard đổi mới chạy lại cổng) → `gom_khoang_trong`.
    Trả (kts, tập định danh của kho, số dashboard qua cổng, lỗi | None). Chỉ ĐỌC, không mạng."""
    goc = Path(goc)
    X = _x()
    KT = X.KT
    if KT is None:
        return [], frozenset(), 0, "không nạp được tools/obsidian_khoang_trong.py"
    thu_muc = goc / "EBM-Dashboards"
    if not thu_muc.is_dir() or not (thu_muc / "tools" / "verify_dashboard.py").exists():
        return [], frozenset(), 0, "không có EBM-Dashboards (hoặc thiếu verify_dashboard.py) ở %s" % goc.name
    try:
        mf = X.doc_manifest(X.vault_mac_dinh())
    except Exception:  # noqa: BLE001 — không có vault ⇒ cổng chạy lại cho mọi dashboard (chậm nhưng đúng)
        mf = {}
    duoc, _khong, _ = X.thu_thap(goc, mf.get("nguon") or {}, dt.datetime.now())
    pb = X.chuoi_phien_ban(duoc)
    ids = X.tat_ca_dinh_danh(duoc)
    nguon_rut = X.nap_nguon_rut(ids, goc)
    de_tai = X.NC.thu_thap(goc) if X.NC is not None else None
    trich = X.trich_theo_hub(de_tai, mf.get("de_tai")) if X.NC is not None else {}
    vao = X.vao_khoang_trong(duoc, pb, nguon_rut, {}, None)
    kts = KT.gom_khoang_trong(vao, {k: tuple(v) for k, v in (trich or {}).items()}, ung_vien)
    gan_trich_va_khoa(kts, X.chu_de_vong(duoc, pb))
    return kts, frozenset(ids), len(duoc), None


def khoang_trong_hien_hanh(goc: Path, ung_vien: dict | None):
    """Khoảng trống của các chủ đề HIỆN HÀNH đã qua cổng — qua `nap_kho_khoang_trong` (một trình tự dùng chung).
    Trả (kts, lỗi | None)."""
    kts, _ids, _so_duoc, loi = nap_kho_khoang_trong(goc, ung_vien)
    return kts, loi


# ───────────────────────────── ứng viên ĐÃ TRÍCH · sổ ứng viên ĐÃ XEM (13/12/2026) ─────────────────────────────
# Đo 13/12/2026 khi đọc 6 phiếu (7 ứng viên) của hàng chờ bản nối tiếp: hầu hết là ứng viên GIẢ — APAGE 2026 PMID 41057234 đã trích ở
# ITEM-09/13 Polyp dạ dày mà vẫn được trình là ứng viên mới cho ITEM-05/14; ESO/EANS 2025 PMID 40401775 đã nằm trong `references` của
# ITEM-14…21 BenhMachMauNao; số còn lại lạc đề hoặc không đủ đổi khoảng trống — và không chỗ nào nhớ kết luận, lượt sau trình lại.
# Hai lớp lọc ở NƠI TIÊU THỤ (tệp ứng viên giữ nguyên kết quả tìm PubMed):
# ① «đã trích»: PMID ứng viên có trong `pmid`/`source`/`references` của BẤT KỲ mục nào của dashboard HIỆN HÀNH cùng chủ đề — vẫn hiện,
#   nhãn «đã trích ở ITEM-xx», KHÔNG tính là ứng viên mới (không lập phiếu, không nâng trạng thái `co_ung_vien` khi là ứng viên duy
#   nhất). Bản cập nhật (PMID khác — `thay_ban_cu`) của bài đã trích là bài MỚI, không bị gắn cờ.
# ② sổ «đã xem» `state/ung-vien-khoang-trong-da-xem.json`: {khoá vòng: {PMID: {ket_luan, ly_do, ngay, tieu_de}}}, khoá vòng theo
#   `vong_khoang_trong.phan_muc`. Ứng viên đã có kết luận ở MỌI khoá vòng của khoảng trống trong chủ đề ⇒ không trình lại; bài mới
#   hay phiên bản mới (PMID khác) vẫn trình. Ghi sổ CHỈ qua CLI `--da-xem` (chạy thử mặc định, `--ghi` mới ghi).
# Bất đối xứng: chưa gắn được cờ trích (`da_trich` None) ⇒ không lọc gì; sổ hỏng ⇒ None ⇒ không lọc + báo ⚪, KHÔNG BAO GIỜ đè sổ hỏng.
TEN_TEP_DA_XEM = "ung-vien-khoang-trong-da-xem.json"
SCHEMA_DA_XEM = "ebm.ung_vien_khoang_trong_da_xem/1"
KET_LUAN_DA_XEM = {"lac_de": "lạc đề", "khong_du": "không đủ để đổi khoảng trống", "da_trich": "đã trích trong dashboard"}
_RE_PMID_TRICH = re.compile(r"(?:\bPMID\b\s*:?\s*|pubmed\.ncbi\.nlm\.nih\.gov/)(\d{1,9})\b", re.I)
TRUONG_TRICH = ("source", "references")


def _chuoi_trong(v) -> list:
    """Mọi chuỗi trong một giá trị (chuỗi, danh sách, dict lồng)."""
    if isinstance(v, str):
        return [v]
    if isinstance(v, dict):
        return [s for x in v.values() for s in _chuoi_trong(x)]
    if isinstance(v, (list, tuple)):
        return [s for x in v for s in _chuoi_trong(x)]
    return [str(v)] if isinstance(v, int) and not isinstance(v, bool) else []


def pmid_trich_cua_muc(it) -> frozenset:
    """PMID một mục dashboard ĐÃ TRÍCH: trường `pmid` (số) + mọi «PMID n» / URL PubMed trong `source` và `references`."""
    if not isinstance(it, dict):
        return frozenset()
    ra = set()
    p = str(it.get("pmid") or "").strip()
    if re.fullmatch(r"\d{1,9}", p):
        ra.add(p)
    for k in ("pmid",) + TRUONG_TRICH:
        for s in _chuoi_trong(it.get(k)):
            ra.update(_RE_PMID_TRICH.findall(s))
    return frozenset(ra)


def chi_muc_trich(items) -> dict:
    """{PMID: [mã mục, …]} của MỘT dashboard; mã mục = `id` («ITEM-13»), thiếu ⇒ «#<thứ tự>». Thuần, tất định."""
    ra: dict = {}
    for i, it in enumerate(items or [], 1):
        if not isinstance(it, dict):
            continue
        ma = str(it.get("id") or "").strip() or "#%d" % i
        for p in sorted(pmid_trich_cua_muc(it), key=int):
            if ma not in ra.setdefault(p, []):
                ra[p].append(ma)
    return ra


def _vkt():
    return _nap("_vkt_tim_kt", "vong_khoang_trong.py")


def gan_trich_va_khoa(kts: list, chu_de: dict, phan_muc=None) -> None:
    """Gắn cho MỖI khoảng trống (tại chỗ): `da_trich` = {slug: chi_muc_trich(items)} của các chủ đề có mục thuộc khoảng trống, và
    `khoa_vong` = {"<slug>#<idx>": khoá vòng} theo `vong_khoang_trong.phan_muc` (luật khoá DUY NHẤT). `chu_de` = `chu_de_vong`
    ({slug: {lat_cat, items, …}}); chủ đề vắng ⇒ không có khoá/cờ cho mục đó (người dùng coi như chưa xem, không lọc)."""
    phan_muc = phan_muc or _vkt().phan_muc
    bo_dem: dict = {}
    for g in kts:
        g.da_trich = {s: bo_dem.setdefault(s, chi_muc_trich((chu_de.get(s) or {}).get("items")))
                      for s in sorted({m.slug for m in g.muc}) if s in chu_de}
        kv = {}
        for m in g.muc:
            p = phan_muc(g, m, chu_de)
            if p:
                kv["%s#%d" % (m.slug, m.idx)] = p[0]
        g.khoa_vong = kv


def duong_so_da_xem(goc: Path) -> Path:
    return Path(goc) / "state" / TEN_TEP_DA_XEM


def so_da_xem_rong() -> dict:
    return {"schema": SCHEMA_DA_XEM, "_about": (
        "Sổ ỨNG VIÊN KHOẢNG TRỐNG ĐÃ XEM: {khoá vòng: {PMID: kết luận}} — ứng viên đã có kết luận ở mọi khoá vòng của khoảng trống "
        "không được trình lại trong hàng chờ bản nối tiếp (bài/phiên bản mới mang PMID khác vẫn trình). Ghi CHỈ qua "
        "tools/tim_chung_cu_khoang_trong.py --da-xem … --ghi. Không đổi decision/gradeLevel. Cần bác sĩ kiểm chứng."), "muc": {}}


def kiem_so_da_xem(d) -> dict | None:
    """Sổ đúng khuôn ⇒ chính nó; sai khuôn ⇒ None (⚪). Mỗi mục: kết luận thuộc `KET_LUAN_DA_XEM`, PMID là số."""
    if not (isinstance(d, dict) and d.get("schema") == SCHEMA_DA_XEM and isinstance(d.get("muc"), dict)):
        return None
    for khoa, theo in d["muc"].items():
        if not (isinstance(khoa, str) and isinstance(theo, dict)):
            return None
        for p, r in theo.items():
            if not (re.fullmatch(r"\d{1,9}", str(p)) and isinstance(r, dict) and r.get("ket_luan") in KET_LUAN_DA_XEM):
                return None
    return d


def doc_so_da_xem(goc: Path) -> dict | None:
    """Sổ đã xem: tệp vắng ⇒ sổ rỗng (chưa xem gì); tệp hỏng/sai khuôn ⇒ None (⚪ — người dùng KHÔNG lọc, KHÔNG ghi đè)."""
    p = duong_so_da_xem(goc)
    if not p.exists():
        return so_da_xem_rong()
    try:
        return kiem_so_da_xem(json.loads(p.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return None


def tra_da_xem(so: dict | None, khoa: str, pmid: str) -> dict | None:
    r = ((((so or {}).get("muc") or {}).get(khoa)) or {}).get(str(pmid))
    return r if isinstance(r, dict) else None


def phan_ung_vien(ds: list, trich: dict | None, khoa: list, so: dict | None) -> tuple[list, list, list]:
    """Chia ứng viên của MỘT khoảng trống trong MỘT chủ đề thành (mới, đã trích, đã xem) — thuần, giữ thứ tự.
    `trich`: {PMID: [mã mục]} của dashboard hiện hành (None ⇒ chưa đo: không gắn cờ). `khoa`: khoá vòng của MỌI mục thuộc khoảng
    trống trong chủ đề; «đã xem» khi MỌI khoá đã có kết luận cho PMID (một mục chưa xem ⇒ vẫn trình); `khoa` rỗng hoặc `so` None ⇒
    không lọc. Ứng viên trả về là BẢN SAO; đã trích mang `da_trich` = [mã mục], đã xem mang `da_xem` = kết luận đầu tiên."""
    moi, cu, xem = [], [], []
    for u in ds:
        p = str(u.get("pmid"))
        kl = [tra_da_xem(so, k, p) for k in khoa] if (so is not None and khoa) else []
        if kl and all(kl):
            xem.append(dict(u, da_xem={x: kl[0].get(x, "") for x in ("ket_luan", "ly_do", "ngay")}))
        elif trich is not None and p in trich:
            cu.append(dict(u, da_trich=list(trich[p])))
        else:
            moi.append(u)
    return moi, cu, xem


def nhan_khong_trinh(u: dict) -> str:
    """Nhãn một ứng viên KHÔNG trình: «đã trích ở ITEM-xx» hoặc «đã xem: <kết luận> — <lý do>»."""
    if u.get("da_xem"):
        x = u["da_xem"]
        return "đã xem: %s — %s" % (KET_LUAN_DA_XEM.get(x.get("ket_luan"), x.get("ket_luan")), x.get("ly_do") or "")
    return "đã trích ở %s" % ", ".join(u.get("da_trich") or [])


def them_da_xem(so: dict, khoa: str, pmid: str, ket_luan: str, ly_do: str, ngay: str, tieu_de: str = "") -> tuple[dict, str]:
    """Bản sổ MỚI có kết luận cho (khoá vòng, PMID) + mô tả thay đổi ("" = không đổi). Cùng kết luận + lý do ⇒ giữ nguyên (cả ngày)."""
    if ket_luan not in KET_LUAN_DA_XEM:
        raise ValueError("kết luận phải là một trong %s" % ", ".join(KET_LUAN_DA_XEM))
    ra = json.loads(json.dumps(so))
    cu = tra_da_xem(ra, khoa, pmid)
    ly_do = re.sub(r"\s+", " ", str(ly_do or "")).strip()[:300]
    if cu and cu.get("ket_luan") == ket_luan and cu.get("ly_do") == ly_do:
        return ra, ""
    r = {"ket_luan": ket_luan, "ly_do": ly_do, "ngay": ngay}
    if tieu_de:
        r["tieu_de"] = str(tieu_de)[:160]
    ra["muc"].setdefault(khoa, {})[str(pmid)] = r
    ra["muc"] = {k: dict(sorted(v.items(), key=lambda kv: int(kv[0]))) for k, v in sorted(ra["muc"].items())}
    return ra, ("%s → %s" % (cu.get("ket_luan"), ket_luan) if cu else "mới: %s" % ket_luan)


def khoa_vong_cua_ung_vien(kts: list, ket: dict, pmid: str, chu_de: str = "", item: str = "") -> list:
    """[(khoá vòng, tiêu đề ứng viên)] của mọi mục thuộc khoảng trống HIỆN HÀNH có PMID trong danh sách ứng viên của nguồn
    (tệp ứng viên `ket`), lọc theo `chu_de` (chuỗi con của slug hoặc khoá, không phân biệt hoa thường) và `item` (mã mục đúng)."""
    ra: dict = {}
    for g in kts:
        rec = ket.get(g.khoa_nguon) if g.khoa_nguon else None
        uv = [u for u in ((rec or {}).get("ung_vien") or []) if isinstance(u, dict) and str(u.get("pmid")) == str(pmid)]
        if not uv:
            continue
        for m in g.muc:
            k = (g.khoa_vong or {}).get("%s#%d" % (m.slug, m.idx))
            if not k:
                continue
            if chu_de and chu_de.lower() not in m.slug.lower() and chu_de.lower() not in k.lower():
                continue
            if item and k.split("|")[1:2] != [item]:
                continue
            ra.setdefault(k, str(uv[0].get("tieu_de") or ""))
    return sorted(ra.items())


def ghi_so_da_xem(goc: Path, so: dict) -> None:
    p = duong_so_da_xem(goc)
    p.parent.mkdir(parents=True, exist_ok=True)
    _x().ghi_nguyen_tu(p, json.dumps(so, ensure_ascii=False, indent=1) + "\n")


def lenh_da_xem(goc: Path, pmids: list, ket_luan: str, ly_do: str, khoa: list, chu_de: str, item: str, ghi: bool,
                hom_nay: dt.date, nap_kho=None) -> int:
    """CLI `--da-xem`: ghi kết luận cho (khoá vòng, PMID). Khoá: `--khoa-vong` chỉ định, vắng ⇒ tự tìm trong kho HIỆN HÀNH mọi mục
    có PMID là ứng viên (lọc `--chu-de`/`--item`). Mã 0 xong (chạy thử hoặc đã ghi) · 2 sổ hỏng/tham số sai · 3 không thấy khoá."""
    if ket_luan not in KET_LUAN_DA_XEM or not str(ly_do or "").strip():
        print("⚪ Cần --ket-luan (%s) và --ly-do ngắn" % " | ".join(KET_LUAN_DA_XEM), file=sys.stderr)
        return 2
    sai = [p for p in pmids if not re.fullmatch(r"\d{1,9}", str(p))]
    if sai:
        print("⚪ PMID không hợp lệ: %s" % ", ".join(map(str, sai)), file=sys.stderr)
        return 2
    so = doc_so_da_xem(goc)
    if so is None:
        print("⚪ %s hỏng/sai khuôn — KHÔNG ghi đè; sửa tay trước" % TEN_TEP_DA_XEM, file=sys.stderr)
        return 2
    cu = doc_tep(goc)
    ket = (cu or {}).get("ket") or {}
    if not khoa:
        kts, _ids, _n, loi = (nap_kho or nap_kho_khoang_trong)(goc, cu)
        if loi:
            print("⚪ Không đọc được kho: %s" % loi, file=sys.stderr)
            return 3
    viec = []
    for p in pmids:
        if khoa:
            tieu = next((str(u.get("tieu_de") or "") for r in ket.values() if isinstance(r, dict)
                         for u in (r.get("ung_vien") or []) if isinstance(u, dict) and str(u.get("pmid")) == p), "")
            ds = [(k, tieu) for k in khoa]
        else:
            ds = khoa_vong_cua_ung_vien(kts, ket, p, chu_de, item)
        if not ds:
            print("⚪ PMID %s: không thấy là ứng viên của khoảng trống hiện hành nào%s — không ghi" % (
                p, (" (lọc chủ đề «%s»%s)" % (chu_de, (", mục %s" % item) if item else "")) if (chu_de or item) else ""))
            return 3
        viec += [(k, p, t) for k, t in ds]
    doi = 0
    for k, p, t in viec:
        so, mo_ta = them_da_xem(so, k, p, ket_luan, ly_do, hom_nay.isoformat(), t)
        print("  %s PMID %s · %s%s" % ("✎" if mo_ta else "=", p, k, (" · " + mo_ta) if mo_ta else " · không đổi"))
        doi += bool(mo_ta)
    if not ghi:
        print("(chạy thử — %d mục sẽ đổi; thêm --ghi để ghi state/%s)" % (doi, TEN_TEP_DA_XEM))
        return 0
    if doi:
        ghi_so_da_xem(goc, so)
        lam_moi_vault(goc)
    print("✓ %s: %d mục đổi · tổng %d kết luận" % (TEN_TEP_DA_XEM, doi, sum(len(v) for v in so["muc"].values())))
    return 0


def duong_tep(goc: Path) -> Path:
    return Path(goc) / "state" / _kt().TEN_TEP_UNG_VIEN


def doc_tep(goc: Path) -> dict | None:
    try:
        return _kt().kiem_ung_vien(json.loads(duong_tep(goc).read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return None


def tinh_trang(du_lieu: dict | None, hom_nay: dt.date) -> tuple[bool, str]:
    """(cũ?, mô tả). Chưa có tệp / sai khuôn / ngày hỏng / quá HAN_NGAY ⇒ cũ."""
    if not isinstance(du_lieu, dict):
        return True, "chưa có lượt tìm ứng viên cho khoảng trống"
    try:
        tuoi = (hom_nay - dt.date.fromisoformat(str(du_lieu.get("do_luc") or ""))).days
    except ValueError:
        return True, "tệp ứng viên không ghi ngày tìm"
    ket = du_lieu.get("ket") or {}
    co = sum(1 for r in ket.values() if r.get("do_duoc") and r.get("ung_vien"))
    hong = sum(1 for r in ket.values() if not r.get("do_duoc"))
    mo_ta = "lượt gần nhất %s (%d ngày) · %d nguồn đã tìm · %d có ứng viên · %d không hỏi được" % (
        du_lieu.get("do_luc"), tuoi, len(ket), co, hong)
    chua_kiem = dem_chua_kiem(ket)
    if chua_kiem:
        mo_ta += " · %d ứng viên «chưa kiểm rút bài»" % chua_kiem
    if hong:
        # Còn nguồn KHÔNG hỏi được PubMed (mạng chập / NCBI chặn) ⇒ «cũ», để lượt nền sau tìm lại đúng các nguồn đó (`chon_nguon`
        # bỏ qua nguồn đã hỏi được). Đo thật 05/12/2026: một lượt 20/20 «không hỏi được» (Errno 51, chỉ NCBI) mà `--kiem` vẫn
        # báo tươi 30 ngày ⇒ không ai thử lại — đọng im lặng. Không đo được ≠ đã tìm.
        return True, mo_ta + " ⇒ tìm lại các nguồn không hỏi được"
    if chua_kiem:
        # Ứng viên «chưa kiểm» bị hàng chờ bản nối tiếp loại (chỉ nhận ✓) ⇒ «cũ», để lượt nền tra lại rút bài (13/12/2026).
        return True, mo_ta + " ⇒ tra lại rút bài"
    return tuoi > HAN_NGAY, mo_ta


def tra_lai_rut_bai(cu: dict | None, goc: Path, ghi: bool, ham_rut=None) -> int:
    """Tra lại rút bài cho ứng viên «chưa kiểm» của tệp ĐÃ có — KHÔNG tìm lại PubMed, giữ nguyên `do_luc` của lượt tìm (đổi ngày
    tìm khi không tìm sẽ che tín hiệu «cũ» của `tinh_trang`). Mã 0: không còn «chưa kiểm»; 2: còn; 3: chưa có tệp."""
    if not isinstance(cu, dict) or not isinstance(cu.get("ket"), dict):
        print("⚪ Chưa có tệp ứng viên — tìm trước: python3 tools/tim_chung_cu_khoang_trong.py --ghi", file=sys.stderr)
        return 3
    truoc = dem_chua_kiem(cu["ket"])
    if not truoc:
        print("✓ Không còn ứng viên «chưa kiểm rút bài»")
        return 0
    gan_rut_bai(cu["ket"], ham_rut=ham_rut, goc=goc)
    sau = dem_chua_kiem(cu["ket"])
    do = sum(1 for r in cu["ket"].values() for u in (r.get("ung_vien") or []) if str(u.get("rut", "")).startswith("🔴"))
    print("Tra lại rút bài: %d ứng viên «chưa kiểm» → còn %d · 🔴 rút/quan ngại (cả tệp) %d" % (truoc, sau, do))
    if not ghi:
        print("(chạy thử — chưa ghi; thêm --ghi để ghi nhãn mới)")
        return 2 if sau else 0
    cu["rut_tra_lai_luc"] = dt.date.today().isoformat()
    p = duong_tep(goc)
    _x().ghi_nguyen_tu(p, json.dumps(cu, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    print("✓ Đã ghi %s" % p)
    lam_moi_vault(goc)
    return 2 if sau else 0


# ───────────────────────────── nền ─────────────────────────────
def _khoa_dang_chay() -> bool:
    try:
        return time.time() - TEP_KHOA.stat().st_mtime < HAN_KHOA_GIAY
    except OSError:
        return False


def _giu_khoa() -> None:
    """Lượt nền chạy dài (lịch tháng 180 nguồn ≈ 27 phút, đo 12/12/2026) tự gia hạn khoá sau mỗi nguồn — khoá chỉ hết hạn
    `HAN_KHOA_GIAY` sau khi tiến trình thật sự dừng, nên `--phong-nen` của phiên khác không phóng chồng lượt đang chạy."""
    try:
        os.utime(TEP_KHOA)
    except OSError:
        pass


def phong_nen(goc: Path, spawner=None, top: int | None = None) -> bool:
    """Phóng một lượt `--ghi` ở nền (tách phiên, không chờ). `top` None ⇒ giữ mặc định `TOP_MAC_DINH` của lượt con."""
    if _khoa_dang_chay():
        return False
    try:
        TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
        TEP_KHOA.write_text(str(os.getpid()), encoding="utf-8")
    except OSError:
        return False
    lenh = [sys.executable, str(Path(__file__).resolve()), "--ghi"]
    if top is not None:
        lenh += ["--top", str(max(1, int(top)))]
    lenh += ["--trong-nen", "--goc", str(goc)]
    if spawner is not None:
        spawner(lenh)
        return True
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(TOOLS.parent)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen(lenh, **kw)
    except OSError:
        return False
    return True


def lam_moi_vault(goc: Path) -> None:
    """Phóng làm mới vault Obsidian ở nền (vân tay tệp ứng viên đổi ⇒ `xuat_obsidian --phong-nen` thấy vault cũ). Bỏ qua dưới
    pytest — test không được phóng tiến trình thật."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return
    try:
        subprocess.run([sys.executable, str(TOOLS / "xuat_obsidian.py"), "--phong-nen", "--im", "--goc-du-lieu", str(goc)],
                       timeout=120, capture_output=True)
    except (OSError, subprocess.SubprocessError):
        pass


# ───────────────────────────── chính ─────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Tìm chứng cứ ứng viên (PubMed) cho khoảng trống ưu tiên của kho chứng cứ")
    ap.add_argument("--top", type=int, default=TOP_MAC_DINH, help="số nguồn (PMID) tối đa tìm trong lượt này")
    ap.add_argument("--ghi", action="store_true", help="ghi state/khoang-trong-ung-vien.json + làm mới vault (mặc định chạy thử)")
    ap.add_argument("--lam-lai", action="store_true", help="tìm lại cả nguồn đã tìm trong %d ngày" % HAN_NGAY)
    ap.add_argument("--kiem", action="store_true", help="không mạng: mã 1 khi chưa tìm hoặc lượt gần nhất quá %d ngày" % HAN_NGAY)
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ghi ở nền nếu --kiem báo cũ")
    ap.add_argument("--phong-ngay", action="store_true",
                    help="phóng NGAY một lượt --ghi ở nền với --top đã cho (lượt lịch tháng; khoá chống phóng chồng vẫn áp)")
    ap.add_argument("--kiem-rut", action="store_true",
                    help="chỉ tra lại rút bài cho ứng viên «chưa kiểm» của tệp đã có (không tìm lại PubMed; kèm --ghi để ghi)")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--goc", default=None, help="thư mục chứa EBM-Dashboards/ và state/ (mặc định như xuat_obsidian)")
    ap.add_argument("--da-xem", nargs="+", metavar="PMID",
                    help="ghi kết luận ĐÃ XEM cho ứng viên vào state/%s (chạy thử; kèm --ghi để ghi)" % TEN_TEP_DA_XEM)
    ap.add_argument("--ket-luan", choices=sorted(KET_LUAN_DA_XEM), help="kết luận cho --da-xem")
    ap.add_argument("--ly-do", default="", help="lý do ngắn cho --da-xem")
    ap.add_argument("--khoa-vong", action="append", default=[], help="khoá vòng chỉ định (lặp được); vắng ⇒ tự tìm trong kho")
    ap.add_argument("--chu-de", default="", help="lọc khoá vòng tự tìm theo chuỗi con của chủ đề (slug/lát cắt)")
    ap.add_argument("--item", default="", help="lọc khoá vòng tự tìm theo mã mục (vd ITEM-21)")
    a = ap.parse_args(argv)
    hom_nay = dt.date.today()
    goc = _x().goc_du_lieu(a.goc)
    if a.da_xem:
        return lenh_da_xem(goc, a.da_xem, a.ket_luan or "", a.ly_do, a.khoa_vong, a.chu_de, a.item, a.ghi, hom_nay)
    cu = doc_tep(goc)
    if a.kiem or a.phong_nen:
        cu_qua, mo_ta = tinh_trang(cu, hom_nay)
        if a.kiem:
            print(("🟡 " if cu_qua else "✓ ") + "Ứng viên chứng cứ cho khoảng trống: " + mo_ta)
            return 1 if cu_qua else 0
        if cu_qua and phong_nen(goc):
            print("⏳ Đã phóng lượt tìm ứng viên cho khoảng trống ở nền (%s)" % mo_ta)
        return 0
    if a.phong_ngay:
        # Lượt lịch tháng (12/12/2026): 180 nguồn ≈ 27 phút > trần 10 phút của một lệnh trong lượt lịch ⇒ phóng nền, không chờ.
        # In trạng thái tệp HIỆN CÓ (lượt trước) để báo cáo có số; kết quả lượt nền vào tệp khi xong.
        print("Ứng viên chứng cứ cho khoảng trống (tệp hiện có): " + tinh_trang(cu, hom_nay)[1])
        if _khoa_dang_chay():
            print("⏳ Một lượt tìm ứng viên đang chạy ở nền (khoá còn hiệu lực) — không phóng chồng")
            return 0
        if phong_nen(goc, top=a.top):
            print("⏳ Đã phóng lượt tìm ứng viên %d nguồn ở nền — kết quả ghi %s khi xong" % (max(1, a.top), duong_tep(goc).name))
            return 0
        print("⚪ KHÔNG phóng được lượt tìm ứng viên ở nền (không ghi được khoá hoặc không tạo được tiến trình)", file=sys.stderr)
        return 2
    if a.kiem_rut:
        # Cùng khoá với lượt tìm nền: hai tiến trình cùng ghi tệp ứng viên thì bản ghi sau đè bản trước.
        if _khoa_dang_chay():
            print("⏳ Một lượt tìm ứng viên đang chạy ở nền (khoá còn hiệu lực) — không tra rút bài chồng; lượt đó tự tra lại")
            return 0
        try:
            TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
            TEP_KHOA.write_text(str(os.getpid()), encoding="utf-8")
        except OSError:
            pass
        try:
            return tra_lai_rut_bai(cu, goc, a.ghi)
        finally:
            try:
                TEP_KHOA.unlink()
            except OSError:
                pass
    try:
        kts, loi = khoang_trong_hien_hanh(goc, cu)
        if loi:
            print("⚪ Không tìm được: %s" % loi, file=sys.stderr)
            return 3
        pmids, chi_doi = chon_nguon(kts, (cu or {}).get("ket") or {}, hom_nay, max(1, a.top), a.lam_lai)
        dois = chon_nguon_doi(kts, (cu or {}).get("ket") or {}, hom_nay, max(1, a.top) - len(pmids), a.lam_lai)
        doi_pmid = doi_sang_pmid(dois) if dois else {}
        pmid_chon = set(pmids)
        for p in doi_pmid.values():
            if p and p not in pmids:
                pmids.append(p)
        print("Khoảng trống: %d · nguồn chọn tìm lượt này: %d%s%s" % (
            len(kts), len(pmids), (" · %d khoảng trống ưu tiên có nguồn chỉ DOI" % chi_doi) if chi_doi else "",
            (" · DOI tìm lượt này %d (phân giải ra PMID %d · không có bản ghi PubMed %d · không hỏi được %d)" % (
                len(doi_pmid), sum(1 for p in doi_pmid.values() if p), sum(1 for p in doi_pmid.values() if p == ""),
                sum(1 for p in doi_pmid.values() if p is None))) if doi_pmid else ""))
        if not pmids and not doi_pmid:
            print("✓ Mọi nguồn ưu tiên đã tìm trong %d ngày — dùng --lam-lai để tìm lại." % HAN_NGAY)
            # Không có nguồn để tìm vẫn tra lại ứng viên «chưa kiểm» (lượt nền do `tinh_trang` phóng vì lý do đó).
            return tra_lai_rut_bai(cu, goc, a.ghi) if dem_chua_kiem((cu or {}).get("ket") or {}) else 0
        if a.trong_nen:
            def _in_ra(s: str) -> None:
                print(s)
                _giu_khoa()
            moi, hoi_duoc = tim(pmids, in_ra=_in_ra) if pmids else ({}, 0)
        else:
            moi, hoi_duoc = tim(pmids) if pmids else ({}, 0)
        moi = gan_ket_qua_doi(moi, doi_pmid, pmid_chon)
        hoi_duoc += sum(1 for p in doi_pmid.values() if p == "")  # đã hỏi được: PubMed không có bản ghi khớp DOI
        gan_rut_bai(moi, goc=goc)
        for k, r in moi.items():
            for u in r.get("ung_vien") or []:
                print("    %s → PMID %s (%s) %s · %s · khớp: %s · %s%s" % (
                    k, u["pmid"], u.get("nam"), u.get("loai"), str(u.get("tieu_de"))[:90], ", ".join(u.get("khop") or []) or "—",
                    u.get("rut"), (" · thay bản cũ PMID %s" % u["thay_ban_cu"]) if u.get("thay_ban_cu") else ""))
            for b in r.get("ban_bi_thay") or []:
                print("    %s ⟲ bỏ PMID %s — %s (bản mới PMID %s)" % (k, b["pmid"], b.get("ly_do"), b.get("ban_moi")))
        if not a.ghi:
            print("(chạy thử — chưa ghi; thêm --ghi để ghi tệp ứng viên và làm mới vault)")
            return 0 if hoi_duoc else 2
        du_lieu = gop_ket_qua(cu, moi, hom_nay)
        gan_rut_bai(du_lieu["ket"], goc=goc)  # tra lại cả ứng viên «chưa kiểm» của các lượt trước
        p = duong_tep(goc)
        p.parent.mkdir(parents=True, exist_ok=True)
        _x().ghi_nguyen_tu(p, json.dumps(du_lieu, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
        print("✓ Đã ghi %s (%d nguồn)" % (p, len(du_lieu["ket"])))
        lam_moi_vault(goc)
        return 0 if hoi_duoc else 2
    finally:
        if a.trong_nen:
            try:
                TEP_KHOA.unlink()
            except OSError:
                pass


if __name__ == "__main__":
    sys.exit(main())
