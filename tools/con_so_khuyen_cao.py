#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CON SỐ CỦA MỘT KHUYẾN CÁO: dòng «Lợi ích đo được» phải nói rõ, không để câu trống (25/12/2026, BH207).

Vì sao có. Bác sĩ 25/12/2026: «**Lợi ích đo được:** Hồ sơ chưa có con số. Phải rõ ràng vì đó là chứng cứ y khoa cho thực hành lâm sàng».
Đo cùng ngày trên 223 bảng hiện hành: 1.441 trong 1.751 mục «Áp dụng» (82%) hiện câu ấy. Ba nguyên nhân: (1) bộ đọc cũ chỉ nhận HR/RR/OR,
NNT và «trên 1.000», bỏ sót mức giảm, độ nhạy, tỷ lệ gặp; (2) số đo NGUY CƠ hay ĐỘ CHÍNH XÁC cũng bị gọi là «lợi ích»; (3) hướng dẫn chỉ
công bố mức khuyến cáo, con số nằm ở nghiên cứu nền đã có sẵn ở mục khác của hồ sơ.

Vì sao dùng SỔ ĐÃ ĐỌC mà không dùng mẫu chữ. Mẫu chữ nhận đúng khoảng 82% câu có số, và cặp «khuyến cáo ↔ nghiên cứu nền» do máy ghép chỉ
đúng 35–45%. Gọi nhầm một liều hay một nguy cơ là «lợi ích» nguy hiểm hơn là nói chưa có số. Vì vậy từng câu được đọc rồi mới vào sổ
`EBM-Dashboards/so-con-so-khuyen-cao.json` (ngoài git, đi theo OneDrive như dashboard). Khoá của sổ là vân tay của tiêu đề và ô kết quả: bản
nối tiếp giữ nguyên nội dung thì vẫn dùng được; nội dung đổi thì mục rụng khỏi sổ và lộ ra ở `--cho-doc` để đọc lại.

TRUNG THỰC TỪNG CON SỐ (bác sĩ 25/12/2026: «Hãy đảm bảo tất cả chứng cứ phải trung thực, có độ tin cậy cao nhất, mới nhất và được trình bày
đúng chuẩn từng câu từng chữ và từng con số»). Ba luật cứng, `nhap` và `kiem_so` cùng giữ:
  • câu có số chỉ được gọi là «Lợi ích đo được», «Kết quả so sánh»… khi ĐÃ đối chiếu với bài gốc (khoá `doi_chieu` của sổ, ghi bằng
    `tools/doi_chieu_con_so.py`); chưa đối chiếu ⇒ nhãn trung tính, nói rõ là chưa đối chiếu;
  • nghiên cứu QUAN SÁT không được nêu lợi ích «trên 1.000 người» tính từ số ca thô: hai nhóm vốn đã khác nhau. Ca thật: mổ van hai lá sớm
    «78 so với 225 trên 1.000, NNT 7» trong khi hiệu số đã hiệu chỉnh là HR 0,69; chẹn beta ở COPD «bớt 73» trong khi HR 1,01. Phải dùng
    hiệu số đã hiệu chỉnh, dưới nhãn «Mối liên quan đo được», kèm câu chưa chứng minh được là do điều trị;
  • câu «trên 1.000 người» phải tự khớp (chiều, hiệu, khoảng tin cậy) và NNT phải đúng với hiệu đó.

ĐÚNG LOẠI NGHIÊN CỨU (25/12/2026). Hướng dẫn và phân tích gộp hay dẫn số từ đoàn hệ («nghiên cứu quan sát thấy … giảm 22–44%») hoặc từ mô hình
(«theo mô hình, tránh được 6,7 ca»). Nhãn thiết kế của mục không nói điều đó, nên các câu ấy từng mang nhãn «Lợi ích đo được». Ô `nguon_so` của
bản ghi khai con số lấy từ `thu_nghiem`, `quan_sat` hay `mo_hinh`; hồ sơ có dấu hiệu mà chưa khai thì sổ báo lỗi, không tự đoán.

RÕ TỪNG CON SỐ (25/12/2026). Câu trong sổ giữ nguyên văn hồ sơ, nên có câu đứng một mình không đọc được: «Tăng kali 18,7% so với 9,1%»
(nhóm nào?), «Methotrexat RR 0,72» (kết cục gì?). Ô `ro` của bản ghi nói nốt điều thiếu: số trước, số sau là nhóm nào, kết cục là gì. Ô này
đứng ngay sau câu, không mang con số nào ngoài hồ sơ của mục. Câu «số so với số» mà không gọi tên hai nhóm thì phải có `ro`, sổ mới nhận.

Trình bày (`dong`):
  • có số ở chính nguồn ⇒ nhãn theo bản chất: Lợi ích đo được · Kết quả so sánh · Nguy cơ đo được · Độ chính xác đo được · Con số cần biết;
  • có số ở nghiên cứu nền ⇒ «Số đo từ nghiên cứu nền», kèm tên và liên kết tới đúng mục;
  • không có số ⇒ «Cơ sở áp dụng»: câu nguồn nguyên văn, rồi nói thẳng vì sao chưa có con số và nên nói với người bệnh thế nào.
Mục chưa đọc duyệt mà bộ đọc chắc chắn (`dien_giai_khoang_trong.loi_ich`) thấy số ⇒ nhãn trung tính «Kết quả đo được».

Ranh giới. Không mạng, không tính số mới, không đổi `decision`/`gradeLevel`; câu trong sổ phải có nguyên văn trong hồ sơ (`kiem_so`).

Dùng:  python3 tools/con_so_khuyen_cao.py                      # đo: bao nhiêu mục có số, nền, chưa có, chờ đọc, chờ đối chiếu
       python3 tools/con_so_khuyen_cao.py --cho-doc [--bang X]  # liệt kê mục «Áp dụng» có chữ số mà chưa đọc duyệt
       python3 tools/con_so_khuyen_cao.py --ghi <tệp.json>      # nhập kết quả đọc: [{"bang","ma","vai","cau",["nen":{"bang","ma","vai","cau"}]}]
                                                                (câu rỗng = lấy hiệu số của mục; `ket_cuc`, `thuoc_do` nói rõ kết cục, tên tỷ số;
                                                                `ro` nói hai số là nhóm nào, kết cục gì khi câu chưa nói;
                                                                `nguon_so` = thu_nghiem | quan_sat | mo_hinh)
Mã thoát: 0 đo/ghi xong · 2 sai dữ liệu nhập (không ghi gì) · 3 không đo được. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path

TEN_SO = "so-con-so-khuyen-cao.json"
VAI = {"loi": "Lợi ích đo được", "kq": "Kết quả so sánh", "hai": "Nguy cơ đo được", "cx": "Độ chính xác đo được", "nen": "Con số cần biết"}
NHAN_NEN, NHAN_CO_SO, NHAN_CHUA_DOC = "Số đo từ nghiên cứu nền", "Cơ sở áp dụng", "Kết quả ghi trong hồ sơ"
CHUA_DOI_CHIEU = "Con số này chưa được đối chiếu lại với bài gốc."
# Nghiên cứu quan sát: hai nhóm không được chia ngẫu nhiên ⇒ con số là mối liên quan, không phải lợi ích của điều trị.
NHAN_LIEN_QUAN, CAU_LIEN_QUAN = "Mối liên quan đo được", "Đây là nghiên cứu quan sát: chưa chứng minh được khác biệt là do điều trị."
RE_QUAN_SAT = re.compile(r"cohort|đoàn hệ|thuần tập|quan sát|observational|registry|sổ (bộ|đăng ký)|bệnh.chứng|case.control|cắt ngang|cross.sectional|hồi cứu|"
                         r"mô phỏng thử nghiệm|real.world", re.I)
RE_KHONG_QUAN_SAT = re.compile(r"\s*(guideline|hướng dẫn|meta|syst|tổng quan|phân tích gộp|rct|thử nghiệm ngẫu|nhãn|cơ quan)", re.I)
# Nhãn thiết kế chỉ nói về CHÍNH MỤC: hướng dẫn hay phân tích gộp vẫn dẫn số từ đoàn hệ hoặc từ mô hình. Người đọc duyệt khai ở ô `nguon_so`
# của bản ghi; câu hay hồ sơ mục có dấu hiệu mà chưa khai ⇒ sổ báo lỗi, không tự đoán.
NGUON_SO = {
    "quan_sat": (NHAN_LIEN_QUAN, "Số này lấy từ nghiên cứu quan sát: chưa chứng minh được khác biệt là do điều trị."),
    "mo_hinh": ("Con số ước tính", "Đây là ước tính bằng mô hình hoặc bằng tính toán, không phải kết quả đo trực tiếp ở người bệnh."),
    "thu_nghiem": ("", ""),
}
RE_RCT = re.compile(r"\s*(rct\b|thử nghiệm ngẫu)", re.I)
RE_DAU_QUAN_SAT = re.compile(r"quan sát|đoàn hệ|thuần tập|bệnh.chứng|hồi cứu|sổ bộ|observational|cohort|case.control|registry", re.I)
RE_DAU_MO_HINH = re.compile(r"theo mô hình|mô phỏng|ước tính (?:bằng|từ) mô hình|liên thử nghiệm", re.I)
CAU_SO_THO = ("Lưu ý: số «trên 1.000 người» ở đây lấy từ tỷ lệ gặp thô của nghiên cứu quan sát, chưa hiệu chỉnh khác biệt giữa hai nhóm, nên "
              "không đọc thành mức lợi ích hay mức hại của điều trị.")
RE_1000_THO = re.compile(r"trên 1\.000 người(?!-)", re.I)
RE_NNT = re.compile(r"tức (?:bớt|thêm) (\d+(?:,\d+)?) người.{0,140}?NNT (\d+(?:,\d+)?)")
# Vai đã đọc và quyết là chữ số trong ô chỉ là liều, ngưỡng, định nghĩa ⇒ không đưa ra như con số kết quả, và không đòi đọc lại.
VAI_KHONG_SO = "khong"
TRAN_CO_SO = 320
VI_SAO_CHUA_CO = {
    "official-classification": "Đây là tiêu chuẩn xếp loại, không phải điều trị, nên không có con số lợi ích.",
    "contraindication": "Căn cứ là chống chỉ định: lợi ích là tránh được hại này; hồ sơ không ghi tỷ lệ người gặp.",
    "drug-label": "Căn cứ là nhãn thuốc đã phê duyệt; hồ sơ không ghi tỷ lệ người được lợi hay gặp hại.",
    "": "Hồ sơ chưa ghi con số lợi ích của riêng khuyến cáo này: nói với người bệnh theo mức khuyến cáo và độ chắc chắn, không hứa một mức giảm cụ thể.",
}


def _nap(ten: str):
    """Nạp mô-đun cùng thư mục theo đường dẫn (không đụng sys.path); dùng lại bản đã nạp để không có hai bản song song."""
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, str(Path(__file__).with_name(ten + ".py")))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


DG = _nap("dien_giai_khoang_trong")


def quan_sat(it: dict) -> bool:
    """Thiết kế của chính mục là nghiên cứu quan sát (không phải hướng dẫn, phân tích gộp, thử nghiệm ngẫu nhiên, nhãn thuốc)."""
    d = str(it.get("design") or "")
    return bool(RE_QUAN_SAT.search(d)) and not RE_KHONG_QUAN_SAT.match(d)


# ───────────────────────────── khoá nội dung ─────────────────────────────
def nguon_so(it: dict, x: dict | None = None) -> str:
    """Con số của bản ghi `x` đến từ đâu: ô đã khai khi đọc duyệt; mục vốn là nghiên cứu quan sát thì không khai nào nâng thành thử nghiệm được."""
    khai = str((x or {}).get("nguon_so") or "")
    return "quan_sat" if quan_sat(it) and khai != "mo_hinh" else khai


def loi_nguon_so(it: dict, x: dict) -> str:
    """Câu lợi ích hay so sánh ở hướng dẫn, phân tích gộp mà hồ sơ nói tới nghiên cứu quan sát hoặc mô hình thì phải khai nguồn của con số."""
    khai = x.get("nguon_so")
    if khai:
        if khai not in NGUON_SO:
            return "ô «nguon_so» lạ «%s»" % khai
        return "mục là nghiên cứu quan sát, không khai «thu_nghiem» được" if khai == "thu_nghiem" and quan_sat(it) else ""
    if x.get("vai") not in ("loi", "kq") or quan_sat(it) or RE_RCT.match(str(it.get("design") or "")):
        return ""
    chu = " ".join([cau_cua(it, x), ket_qua(it)] + [_gon(it.get(o)) for o in ("title", "design", "gradeSource", "rob")])
    m = RE_DAU_QUAN_SAT.search(chu) or RE_DAU_MO_HINH.search(chu)
    return "hồ sơ nhắc «%s» mà chưa nói con số lấy từ thử nghiệm, nghiên cứu quan sát hay mô hình: thêm ô «nguon_so»" % m[0] if m else ""


def _gon(s) -> str:
    return re.sub(r"\s+", " ", str(s if s is not None else "")).strip()


def ket_qua(it: dict) -> str:
    """Ô kết quả của mục: `effectText` cấp mục và bản lồng trong `effect` (cùng luật gộp với `xuat_obsidian.chu_hieu_qua`)."""
    e = it.get("effect")
    a, b = _gon(it.get("effectText")), _gon(e.get("effectText") if isinstance(e, dict) else "")
    if not a or not b or a in b:
        return b or a
    return a if b in a else "%s %s" % (b if b[-1] in ".!?…" else b + ".", a)


def _hieu_so(it: dict) -> str:
    e = it.get("effect") if isinstance(it.get("effect"), dict) else {}
    return "|".join(str(e.get(k) if e.get(k) is not None else "") for k in ("measure", "hr", "lo", "hi"))


def khoa(it: dict) -> str:
    """Vân tay nội dung (tiêu đề · ô kết quả · hiệu số). Chữ hoa, dấu câu, khoảng trắng không làm đổi khoá; con số hay chữ đổi thì đổi."""
    t = unicodedata.normalize("NFC", "%s|%s|%s" % (_gon(it.get("title")), ket_qua(it), _hieu_so(it))).casefold()
    return hashlib.sha1(re.sub(r"[^\w|<>≥≤%−+/.,-]+", " ", t).encode("utf-8")).hexdigest()[:16]


# ───────────────────────────── sổ ─────────────────────────────
def doc_so(goc: Path) -> dict | None:
    """Sổ đã đọc duyệt; vắng/hỏng ⇒ None (không đo được, khác với «chưa có mục nào»)."""
    try:
        d = json.loads((Path(goc) / "EBM-Dashboards" / TEN_SO).read_text(encoding="utf-8"))
        return d if isinstance(d.get("muc"), dict) else None
    except (OSError, ValueError, AttributeError):
        return None


def ghi_tep(goc: Path, so: dict) -> Path:
    """Ghi sổ qua tệp tạm rồi thay (OneDrive không bao giờ thấy tệp viết dở)."""
    tep = Path(goc) / "EBM-Dashboards" / TEN_SO
    tam = tep.with_suffix(".json.tam")
    tam.write_text(json.dumps(so, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    tam.replace(tep)
    return tep


def van_tay(so: dict | None) -> str:
    return hashlib.sha1(json.dumps([so["muc"], sorted(so.get("doi_chieu") or {})], ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16] if so else ""


def khoa_cau(khoa_muc: str, cau: str) -> str:
    """Khoá của MỘT câu số liệu ở MỘT mục nguồn: chữ hay nội dung mục đổi thì kết quả đối chiếu cũ không còn áp dụng."""
    return "%s:%s" % (khoa_muc, hashlib.sha1(_chuan(cau).encode("utf-8")).hexdigest()[:12])


PHEP_MAY = 2   # phép đối chiếu của máy: 1 = hỏi từng số có trong bài không · 2 = cả cụm số phải đứng cạnh nhau, không nhận số làm tròn


def da_doi_chieu(so: dict | None, khoa_muc: str, cau: str) -> bool:
    """Câu đã đối chiếu với bài gốc chưa. Kết quả máy của phép cũ không còn được tính: phép 1 từng cho qua hai con số sai (BH207)."""
    r = ((so or {}).get("doi_chieu") or {}).get(khoa_cau(khoa_muc, cau))
    return bool(r) and (r.get("kieu") not in ("may", "toan_van") or r.get("phep", 1) >= PHEP_MAY)


def lap_chi_muc(ds: list) -> dict:
    """{khoá: (slug, mã, tiêu đề, ô kết quả)} của các mục ở bản HIỆN HÀNH; `ds` = [(slug, items)]. Trùng nội dung ⇒ giữ mục đứng trước."""
    ra: dict = {}
    for slug, items in ds:
        for it in items:
            if isinstance(it, dict):
                ra.setdefault(khoa(it), (slug, _gon(it.get("id")), _gon(it.get("title")), ket_qua(it), it))
    return ra


def _chuan(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).strip().rstrip(".").casefold()


def co_nguyen_van(cau: str, it: dict) -> bool:
    """Từng câu của `cau` phải nằm nguyên văn trong ô kết quả (viết hoa đầu câu và dấu chấm cuối được phép khác)."""
    goc = _chuan(ket_qua(it))
    return bool(cau) and all(_chuan(c) in goc for c in DG.tach_cau(cau))


def cau_hieu_so(it: dict, r: dict | None = None) -> str:
    """Hiệu số có cấu trúc của mục thành một câu nêu ĐỦ: đo cái gì, bao nhiêu, khoảng tin cậy, đọc thế nào. Không có ⇒ "".
    `r` = bản ghi của sổ: `ket_cuc` nói rõ kết cục khi ô hiệu số chỉ ghi «HR», `thuoc_do` sửa tên tỷ số theo bài gốc."""
    ef = it.get("effect")
    if not isinstance(ef, dict):
        return ""
    r = r or {}
    return DG.cau_hieu_so({**ef, **({"outcome": r["ket_cuc"]} if r.get("ket_cuc") else {}), **({"measure": r["thuoc_do"]} if r.get("thuoc_do") else {})})


def cau_cua(it: dict, r: dict) -> str:
    """Câu số liệu của một bản ghi: câu đã đọc duyệt, hoặc hiệu số của mục khi bản ghi để trống câu."""
    return r.get("cau") or cau_hieu_so(it, r)


# ───────────────────────────── chữ hiện ra ─────────────────────────────
_SO_MUC_TRUOC = re.compile(r"(mục|khuyến cáo|cảnh báo|bảng|hình|phần|chương|điều|phiên bản|GRADE|GPS|v)\.? ?\(?$", re.I)
# Chữ ghi chép của máy và của lượt tìm: người khám không cần, bỏ hẳn hoặc đổi thành lời. Giữ lại điều ảnh hưởng độ tin («lấy từ bản tóm tắt»).
_DON_CHU = [(re.compile(m, re.I), t) for m, t in (
    (r"[;,]?\s*đã đọc toàn văn( \d{1,2}/\d{1,2}/\d{4})?", ""),
    (r"lượt vượt-qua( \d{1,2}/\d{1,2}/\d{4})?\s*(—|:)\s*", ""),
    (r"[;,]\s*tóm tắt, lượt vượt-qua", "; số liệu lấy từ bản tóm tắt"),
    (r"\(tóm tắt; ", "(số liệu lấy từ bản tóm tắt; "),
    (r"\s*—\s*củng cố(?=\.|$)", ""),
    (r"(—|;|,)?\s*số liệu từ tóm tắt PubMed", "; số liệu lấy từ bản tóm tắt"),
    (r"đọc trên trang; toàn văn đang khoá", "số liệu lấy từ bản tóm tắt"),
    (r"^theo tóm tắt:", "Theo bản tóm tắt của bài:"),
    (r"^theo trang \d+(–\d+)?:\s*", ""),
    (r"\s*\(toàn văn tr\. ?\d+\)", ""),
    (r"openFDA\s*(,|—)\s*", ""),
    (r"\s*\(ITEM-\d+\)", ""),
    (r"\s*[,;—]\s*(xem )?ITEM-\d+", ""),
    (r"^(ĐẶT CẠNH|BỔ SUNG|CỦNG CỐ)\s*(—|:)\s*", ""),
)]


def thap_phan(cau: str) -> str:
    """«HR 1.58 (1.29–1.95)» ⇒ «HR 1,58 (1,29–1,95)». Không đụng hàng nghìn (77.000), số hiệu mục (5.1, 1.2a), phiên bản ba phần."""
    def doi(m: re.Match) -> str:
        x, sau = m[0], cau[m.end():m.end() + 2]
        phan = x.split(".")
        if len(phan) != 2 or (len(phan[1]) == 3 and phan[0] != "0") or re.match(r"[A-Za-z]", sau) or _SO_MUC_TRUOC.search(cau[max(0, m.start() - 14):m.start()]):
            return x
        if re.match(r":| [A-Z][a-z]", cau[m.end():m.end() + 3]) and (m.start() == 0 or cau[m.start() - 1] == "("):
            return x                       # «5.2: trong PCPT…», «(5.2 Neurologic Reactions)» là số hiệu mục của nhãn thuốc
        return ",".join(phan)
    return re.sub(r"(?<![\d.,])\d+(?:\.\d+)+(?![\d])", doi, cau)


def trinh_bay(cau: str, it: dict | None = None) -> str:
    """Chữ hiện ra của một câu trong sổ: bỏ ghi chép nội bộ, số thập phân dấu phẩy, nói rõ «Nhãn thuốc, mục 5.1». Không đổi con số nào."""
    t = _gon(cau)
    for mau, thay in _DON_CHU:
        t = mau.sub(thay, t)
    if it is not None and re.match(r"\s*nhãn", str(it.get("design") or ""), re.I):
        t = re.sub(r"^(?:mục |cảnh báo )?(\d+\.\d+)(?=\s*[:—(])", r"Nhãn thuốc, mục \1", t, count=1, flags=re.I)
        t = re.sub(r"^(Nhãn thuốc, mục \d+\.\d+) —", r"\1:", t)
    return DG.cham(DG.hoa_dau(re.sub(r"\s+([,;.)])", r"\1", thap_phan(t))))


# ───────────────────────────── dòng trình bày ─────────────────────────────
def _loai(cau: str) -> str:
    return "tuyet_doi" if DG.RE_TUYET_DOI.search(cau) else "tuong_doi" if re.search(r"(?<![A-Za-z])a?(?:HR|RR|OR|IRR)(?![A-Za-z])[^.;]{0,40}\d", cau) else "khong"


def _co_so(it: dict) -> str:
    """Câu nguồn nói gì, nguyên văn: các câu đầu của ô kết quả, trọn câu; câu đầu quá dài thì lấy các vế đầu trọn ý."""
    chinh, _ = DG.tach_dat_canh(ket_qua(it))
    cau = [c for c in DG.tach_cau(chinh) if len(c) > 12] or [_gon(it.get("title"))]
    ra = ""
    for c in cau[:3]:
        if ra and len(ra) + len(c) > TRAN_CO_SO:
            break
        ra = (ra + " " + DG.cham(c)).strip()
    if len(ra) > TRAN_CO_SO + 100:
        ve, dai = [], 0
        for v in DG._tach(ra, "; "):
            if ve and dai + len(v) > TRAN_CO_SO:
                break
            ve.append(v)
            dai += len(v)
        ra = DG.cham("; ".join(ve))
    return DG.hoa_dau(ra)


def dong(it: dict, so: dict | None = None, chi_muc: dict | None = None) -> dict:
    """Con số của MỘT mục: {"loai": co|nen|chua_doc|khong, "loi": tuyet_doi|tuong_doi|khong, "hang": [(nhãn, chữ, (slug, mã, tiêu đề) | None)]}.
    `loi` chỉ khác «khong» khi con số là LỢI ÍCH: điều cần nhớ «mới có mức giảm tương đối» không được gắn cho một nguy cơ."""
    k = khoa(it)
    r = ((so or {}).get("muc") or {}).get(k)
    hang, loi, loai = [], [], "khong"

    def chu_hien(x: dict, muc: dict, k_: str) -> tuple:
        """(chữ hiện ra, đã đối chiếu với bài gốc?, nhãn thay khi số không đo từ thử nghiệm) của một bản ghi."""
        cau, xong = cau_cua(muc, x), da_doi_chieu(so, k_, cau_cua(muc, x))
        lq, them = NGUON_SO.get(nguon_so(muc, x), ("", "")) if x.get("vai") in ("loi", "kq") else ("", "")
        them = CAU_LIEN_QUAN if lq and quan_sat(muc) and not x.get("nguon_so") else them
        ro = " " + DG.cham(DG.hoa_dau(_gon(x["ro"]))) if x.get("ro") else ""
        return (trinh_bay(cau, muc) + ro + (" " + them if them else "") + ("" if xong else " " + CHUA_DOI_CHIEU) if cau else "", xong, lq)
    if r and r.get("vai") in VAI:
        chu, xong, lq = chu_hien(r, it, k)
        if chu:
            hang.append((NHAN_CHUA_DOC if not xong else lq or VAI[r["vai"]], chu, None))
            loai = "co"
            loi += [_loai(chu)] if r["vai"] == "loi" and not lq else []
    for n in (r or {}).get("nen") or []:
        nguon = (chi_muc or {}).get(n.get("khoa"))
        if nguon is None:
            continue                       # nghiên cứu nền không còn ở bản hiện hành, hoặc chữ đã đổi ⇒ không trích lại chữ cũ
        chu, _xong, lq = chu_hien(n, nguon[4], n["khoa"])
        if chu:
            hang.append((NHAN_NEN if n.get("vai") != "hai" else NHAN_NEN + " (nguy cơ)", chu, nguon[:3]))
            loai = "nen" if loai == "khong" else loai
            loi += [_loai(chu)] if n.get("vai") == "loi" and not lq else []
    if not hang and r is None:
        chu, l_ = DG.loi_ich({**it, "effectText": ket_qua(it)})
        if l_ != "khong":
            hang.append((NHAN_CHUA_DOC, trinh_bay(chu, it) + " " + CHUA_DOI_CHIEU, None))
            loai = "chua_doc"
    if not hang:
        hang.append((NHAN_CO_SO, "%s %s" % (_co_so(it), VI_SAO_CHUA_CO.get(str(it.get("normativeBasis") or ""), VI_SAO_CHUA_CO[""])), None))
    return {"loai": loai, "loi": "tuyet_doi" if "tuyet_doi" in loi else "tuong_doi" if "tuong_doi" in loi else "khong", "hang": hang}


def hang_md(it: dict, thoat, slug_trang: str = "") -> list:
    """[(nhãn, chữ Markdown)] cho thẻ Obsidian; `thoat` = hàm thoát chữ của trang gọi. Kết quả đã tính nằm ở `it["_con_so"]` (`gan`)."""
    ra = []
    for nhan, chu, nguon in (it.get("_con_so") or dong(it))["hang"]:
        t = thoat(chu)
        if nguon:
            slug, ma, ten = nguon
            t = "%s Nguồn số: %s" % (t, "%s [[%s#^%s|%s]]." % (thoat(ten.rstrip(". ")), "" if slug == slug_trang else slug, DG.neo_muc(ma), "mở mục"))
        ra.append((nhan, t))
    return ra


_SO_DO = r"[−\-+]?\d[\d.,]*(?:\s?%| ca| người| ngày| tuần| tháng| năm| điểm)?(?:\s*\([^)]*\))?"
RE_HAI_SO = re.compile(_SO_DO + r"\s*(?:so với|vs\.?)\s*" + _SO_DO + r"(?!\s*(?:ở|với|của|khi|trong nhóm|nhóm)\b)", re.I)
RE_CO_NHOM = re.compile(r"nhóm|giả dược|đối chứng|chăm sóc thường|thường quy|không dùng|không điều trị|khi không|(?:so với|vs\.?)\s+(?:thuốc |cách |uống |tập |chỉ )?[A-Za-zÀ-ỹ]{4,}"
                        r"|\((?!n ?=|khoảng)[^)\d]{2,40}\)\s*so với|\bvới (?!\d)(?:\S+ ){1,5}so với|\bso (?:với )?[^.;:%]{4,70}:\s", re.I)
TRAN_RO = 200


def thieu_nhom(cau: str) -> bool:
    """Câu «số so với số» mà không gọi tên nhóm nào: người khám không biết con số nào của ai."""
    return bool(RE_HAI_SO.search(cau or "")) and not RE_CO_NHOM.search(cau or "")


def loi_ro(it: dict, x: dict) -> str:
    """Ô làm rõ: bắt buộc khi câu thiếu nhóm; ngắn; mọi con số trong đó phải có sẵn trong hồ sơ của mục. Hợp lệ ⇒ ""."""
    ro, cau = _gon(x.get("ro")), cau_cua(it, x)
    if not ro:
        return "câu so hai con số mà không nói số nào của nhóm nào: thêm ô «ro»" if thieu_nhom(cau) else ""
    if len(ro) > TRAN_RO:
        return "ô «ro» dài quá %d ký tự" % TRAN_RO
    ho_so = json.dumps(it, ensure_ascii=False)
    la = [n for n in re.findall(r"\d+(?:[.,]\d+)*", ro) if not re.search(r"(?<![\d.,])%s(?![\d]|[.,]\d)" % re.escape(n), ho_so)]
    return "ô «ro» có con số không có trong hồ sơ: %s" % ", ".join(la) if la else ""


def bao_so_tho(it: dict) -> str:
    """Câu báo đặt cuối ô kết quả của nghiên cứu QUAN SÁT có câu «trên 1.000 người» tính từ tỷ lệ gặp thô; không thuộc loại đó ⇒ "".
    Bảng giữ nguyên chữ (đổi bảng là việc của bản nối tiếp); trang đọc phải nói rõ để không ai đọc số ấy thành mức lợi ích."""
    return CAU_SO_THO if quan_sat(it) and RE_1000_THO.search(ket_qua(it)) else ""


def gan(ds: list, so: dict | None) -> dict:
    """{slug: [kết quả `dong` | None theo thứ tự mục]} cho mọi mục «Áp dụng» ở bản hiện hành. `ds` = [(slug, items nguyên văn)]. Hàm thuần."""
    cm = lap_chi_muc(ds) if so else {}
    return {slug: [dong(it, so, cm) if isinstance(it, dict) and it.get("decision") == "apply" else None for it in items] for slug, items in ds}


# ───────────────────────────── đo và nhập kết quả đọc ─────────────────────────────
def cho_doc(ds: list, so: dict | None) -> list:
    """Mục «Áp dụng» có chữ số trong ô kết quả hoặc có hiệu số mà CHƯA đọc duyệt: [(slug, mục)]."""
    co = (so or {}).get("muc") or {}
    return [(slug, it) for slug, items in ds for it in items if isinstance(it, dict) and it.get("decision") == "apply"
            and khoa(it) not in co and (re.search(r"\d", ket_qua(it)) or cau_hieu_so(it))]


def cau_hien_hanh(ds: list, so: dict | None) -> list:
    """[(khoá mục nguồn, slug, mã, câu, mục nguồn)] của mọi câu số liệu đang được trích ở bản hiện hành, mỗi câu một lần."""
    cm, ra, da = lap_chi_muc(ds), [], set()
    for k, r in ((so or {}).get("muc") or {}).items():
        if k not in cm:
            continue
        for kk, x in [(k, r)] + [(n.get("khoa"), n) for n in r.get("nen") or []]:
            if x.get("vai") in VAI and kk in cm:
                cau = cau_cua(cm[kk][4], x)
                if cau and khoa_cau(kk, cau) not in da:
                    da.add(khoa_cau(kk, cau))
                    ra.append((kk, cm[kk][0], cm[kk][1], cau, cm[kk][4]))
    return ra


def cho_doi_chieu(ds: list, so: dict | None) -> list:
    """Câu số liệu đang hiện mà chưa có kết quả đối chiếu với bài gốc."""
    return [x for x in cau_hien_hanh(ds, so) if not da_doi_chieu(so, x[0], x[3])]


def do(ds: list, so: dict | None) -> dict:
    dem = {"apply": 0, "co": 0, "nen": 0, "chua_doc": 0, "khong": 0, "cho_doc": len(cho_doc(ds, so)), "cho_doi_chieu": len(cho_doi_chieu(ds, so))}
    for cac in gan(ds, so).values():
        for r in cac:
            if r is not None:
                dem["apply"] += 1
                dem[r["loai"]] += 1
    return dem


def loi_cau(cau: str, vai: str, it: dict) -> str:
    """Câu số liệu trái luật trung thực: số ca thô của nghiên cứu quan sát, câu «trên 1.000 người» không tự khớp, NNT sai. Hợp lệ ⇒ ""."""
    if vai in ("loi", "kq", "hai") and quan_sat(it) and RE_1000_THO.search(cau):
        return "nghiên cứu quan sát mà nêu số ca thô trên 1.000 người: dùng hiệu số đã hiệu chỉnh của bài"
    sai = _nap("kiem_trinh_bay_dashboard").loi_1000(cau)
    if sai:
        return "câu trên 1.000 người không tự khớp: " + sai[0]
    for m in RE_NNT.finditer(cau):
        n, nnt = (float(x.replace(",", ".")) for x in m.groups())
        # Hiệu in ra đã làm tròn: NNT đúng nằm trong khoảng ứng với ±0,5 đơn vị cuối của hiệu, làm tròn lên.
        nua = 0.05 if "," in m[1] else 0.5
        if not 1000 / (n + nua) - 1 <= nnt <= 1000 / max(n - nua, 1e-9) + 1:
            return "NNT %s không khớp với hiệu %s trên 1.000 người" % (m[2], m[1])
    return ""


def kiem_so(so: dict, ds: list) -> list:
    """Lỗi của sổ so với bảng hiện hành: vai lạ, câu không có nguyên văn trong ô kết quả của mục hoặc của nghiên cứu nền, câu trái luật."""
    cm, loi = lap_chi_muc(ds), []
    for k, r in so.get("muc", {}).items():
        if r.get("vai") not in (*VAI, VAI_KHONG_SO):
            loi.append("%s: vai lạ «%s»" % (k, r.get("vai")))
        for kk, x in [(k, r)] + [(n.get("khoa"), n) for n in r.get("nen") or []]:
            if x is not r and x.get("vai") not in VAI:
                loi.append("%s: vai nền lạ «%s»" % (k, x.get("vai")))
            if x.get("cau") and kk in cm and not co_nguyen_van(x["cau"], cm[kk][4]):
                loi.append("%s: câu không có nguyên văn trong %s %s" % (k, cm[kk][0], cm[kk][1]))
            if x.get("vai") in VAI and kk in cm:
                s_ = loi_cau(cau_cua(cm[kk][4], x), x["vai"], cm[kk][4]) or loi_ro(cm[kk][4], x) or loi_nguon_so(cm[kk][4], x)
                if s_:
                    loi.append("%s %s: %s" % (cm[kk][0], cm[kk][1], s_))
    return loi


def nhap(so: dict, ds: list, ban_ghi: list, ngay: str) -> tuple:
    """(sổ mới, lỗi). Mỗi bản ghi chỉ tới mục theo bảng + mã; khoá do máy tính từ nội dung hiện hành. Có lỗi ⇒ sổ giữ nguyên."""
    theo = {(slug, _gon(it.get("id"))): it for slug, items in ds for it in items if isinstance(it, dict)}
    moi, loi = dict(so.get("muc") or {}), []

    def mot(b: dict, ten: str) -> dict | None:
        it = theo.get((b.get("bang"), b.get("ma")))
        if it is None:
            loi.append("%s: không có %s %s ở bản hiện hành" % (ten, b.get("bang"), b.get("ma")))
        elif b.get("vai") not in (*VAI, VAI_KHONG_SO):
            loi.append("%s: vai lạ «%s»" % (ten, b.get("vai")))
        elif b.get("cau") and not co_nguyen_van(b["cau"], it):
            loi.append("%s: câu không có nguyên văn trong ô kết quả" % ten)
        elif b["vai"] in VAI and not cau_cua(it, b):
            loi.append("%s: khai có số mà không nêu câu, mục cũng không có hiệu số" % ten)
        elif b["vai"] in VAI and loi_cau(cau_cua(it, b), b["vai"], it):
            loi.append("%s (%s %s): %s" % (ten, b["bang"], b["ma"], loi_cau(cau_cua(it, b), b["vai"], it)))
        elif b["vai"] in VAI and (loi_ro(it, b) or loi_nguon_so(it, b)):
            loi.append("%s (%s %s): %s" % (ten, b["bang"], b["ma"], loi_ro(it, b) or loi_nguon_so(it, b)))
        else:
            return {"khoa": khoa(it), "vai": b["vai"], "cau": b.get("cau") or "", "tieu_de": _gon(it.get("title")),
                    **{x: _gon(b[x]) for x in ("ket_cuc", "thuoc_do", "cach", "ro", "nguon_so") if b.get(x)}}
        return None
    for i, b in enumerate(ban_ghi, 1):
        r = mot(b, "bản ghi %d" % i)
        nen = [mot(n, "bản ghi %d, nền %d" % (i, j)) for j, n in enumerate(b.get("nen") or [], 1)]
        if r and all(nen):
            moi[r.pop("khoa")] = {**r, "ngay": ngay, **({"nen": nen} if nen else {})}
    return (so, loi) if loi else ({**so, "muc": moi}, [])


def _bang_hien_hanh(goc: Path) -> list:
    """[(slug, items nguyên văn)] của các bảng hiện hành, đọc bằng chính bộ đọc của bộ xuất Obsidian (một nguồn)."""
    X = _nap("xuat_obsidian")
    moi: dict = {}
    for t, p in X.tep_dashboard(goc).items():
        k = X.lat_cat(t)
        if k not in moi or X.ngay_trong_ten(t) > X.ngay_trong_ten(moi[k][0]):
            moi[k] = (t, p)
    ra = []
    for _, (t, p) in sorted(moi.items()):
        d, _loi = X.doc_dashboard(p)
        if d:
            ra.append((X.slug_chu_de(t), d.get("items") or []))
    return ra


def main(argv: list | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description="Con số của khuyến cáo: đo, liệt kê mục chờ đọc, nhập kết quả đọc")
    p.add_argument("--goc", default=str(Path(__file__).resolve().parents[1]))
    p.add_argument("--cho-doc", action="store_true", help="liệt kê mục «Áp dụng» có chữ số mà chưa đọc duyệt")
    p.add_argument("--bang", default="", help="chỉ liệt kê bảng có tên chứa chuỗi này")
    p.add_argument("--ghi", metavar="TỆP", help="nhập kết quả đọc (JSON) vào sổ")
    a = p.parse_args(argv)
    goc = Path(a.goc)
    ds, so = _bang_hien_hanh(goc), doc_so(goc)
    if not ds:
        print("⚪ Không đo được: không đọc được bảng nào ở %s/EBM-Dashboards" % goc)
        return 3
    if so is None and (goc / "EBM-Dashboards" / TEN_SO).exists():
        print("⚪ Có sổ EBM-Dashboards/%s nhưng không đọc được (OneDrive chưa tải xong?): KHÔNG ghi đè. Chờ tải xong rồi chạy lại." % TEN_SO)
        return 3
    if a.ghi:
        import datetime as dt
        try:
            ban_ghi = json.loads(Path(a.ghi).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print("✗ Không đọc được %s: %s" % (a.ghi, e))
            return 2
        moi, loi = nhap(so or {"phien_ban": 1, "muc": {}}, ds, ban_ghi, dt.date.today().isoformat())
        if loi:
            print("✗ KHÔNG ghi: %d lỗi" % len(loi) + "".join("\n  · " + x for x in loi[:20]))
            return 2
        so = moi
        print("✓ Đã ghi %d bản ghi vào %s" % (len(ban_ghi), ghi_tep(goc, moi).name))
    if a.cho_doc:
        for slug, it in cho_doc(ds, so):
            if a.bang in slug:
                print("%s · %s · %s\n    %s" % (slug, _gon(it.get("id")), _gon(it.get("title")), ket_qua(it) or cau_hieu_so(it)))
    print(cau_do(do(ds, so), so is not None))
    return 0


def cau_do(d: dict, co_so: bool = True) -> str:
    """Một dòng báo cáo dùng chung (công cụ này và sổ độ phủ)."""
    if not co_so:
        return "⚪ Con số của khuyến cáo: không đọc được sổ EBM-Dashboards/%s" % TEN_SO
    return ("%s Con số của %d khuyến cáo «Áp dụng»: %d có số ở chính nguồn · %d có số ở nghiên cứu nền · %d nêu cơ sở áp dụng, chưa có con số · "
            "%d chờ đọc duyệt · %d câu chưa đối chiếu với bài gốc") % ("🟠" if d["cho_doc"] or d["cho_doi_chieu"] else "✓", d["apply"],
                                                                      d["co"] + d["chua_doc"], d["nen"], d["khong"], d["cho_doc"], d["cho_doi_chieu"])


if __name__ == "__main__":
    raise SystemExit(main())
