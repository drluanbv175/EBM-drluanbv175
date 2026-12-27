#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HOÀN THIỆN VẤN ĐỀ OBSIDIAN BẰNG CLAUDE API — Gói 0 · Gói 1 · gói gộp 2+3 (17/12/2026).

VÌ SAO CÓ
=========
Bác sĩ 17/12/2026: «Sử dụng API Claude hãy hoàn thiện tốt nhất các vấn đề trong Obsidian cho tôi một cách tốt nhất,chuẩn chứng
cứ y khoa và một cách khoa học nhất», rồi duyệt nguyên văn «Gói 0, Gói 1,gói 2 với Sonnet» và «Gộp Gói 2 và Gói 3 luôn cho
giảm chi phí». Vault Obsidian là gương ĐỌC MỘT CHIỀU của dashboard đã qua cổng ⇒ hoàn thiện vault = hoàn thiện dashboard qua
BẢN NỐI TIẾP (`tham_dinh_trong_phien.py ap-dung`), qua cổng `verify_dashboard.py`, rồi vault tự sinh lại.

PHẠM VI (bản HIỆN HÀNH của mỗi lát cắt chủ đề; thước đo K của `obsidian_dong_chay.py`)
- Gói 0 (0 USD): kết cục đã kiểm ở lượt `trich_hieu_qua_tuyet_doi.py` 17/12 (Opus) ⇒ đơn vị `tuyet_doi`.
- Gói 1: khối EtD cho dashboard chưa có (K05) + thẩm định có cấu trúc cho nguồn «Áp dụng» chưa có `rob`/`critical_appraisal`
  (K02): RCT → RoB 2 · tổng quan hệ thống → AMSTAR-2 · quan sát → ROBINS-I V2 (20/11/2025).
- Gói gộp 2+3: mỗi nguồn «Cân nhắc» đọc toàn văn MỘT lần, một lượt trả cả hiệu số tuyệt đối (K11/K10) lẫn thẩm định có cấu
  trúc (K02) — không trả tiền đọc lại phần trùng.
Họ chẩn đoán (QUADAS-3) chưa có bộ kiểm tất định ⇒ không gửi, ghi lý do. Nguồn không có toàn văn ĐƯỢC PHÉP gửi (cổng quyền
`kiem_ngu_nghia_api.ham_quyen_theo_thu_muc`) ⇒ không gửi, ghi lý do.

LỆNH
  kho     [--goi 1|23]                         chạy khô: phạm vi + ước chi phí Sonnet Batch — 0 USD (mặc định)
  chay    --goi 1|23 --goi-api --tran-usd N --duyet "<nguyên văn lời duyệt>" [--gioi-han K]
          gọi Batch API qua vòng chung `trich_hieu_qua_tuyet_doi.chay_api` (mỗi batch chỉ nộp khi đã chi + ước TỐI ĐA ≤ trần)
  don-vi  --lo <sổ lô> [--lo …] [--lo-hqtd <sổ lô 17/12>] --ra <tệp>.json
          dựng tệp đơn vị cho `tham_dinh_trong_phien.py` từ câu trả lời ĐÃ LƯU — 0 USD, chạy lại bao nhiêu lần cũng được
Sau đó: `tham_dinh_trong_phien.py kiem` → `ap-dung --ngay YYYYMMDD --ghi` → `verify_dashboard.py` → bộ năm `--khong-api`.

KIỂM (fail-closed, tất định — model không tự chấm mình)
- Đơn vị mang `sha` của chữ đã gửi; `tham_dinh_trong_phien` kiểm trên đúng chữ đó (kho đổi tệp ⇒ băm khác ⇒ trượt).
- Trích nguyên văn ≤ 15 từ; tổng thể RoB 2 / ROBINS-I V2 đúng thuật toán; AMSTAR-2 do Python xếp hạng (Shea 2017).
- Hiệu số tuyệt đối: mọi số nằm trong đoạn trích nguyên văn, NNT/ARR do `clinical_calc` tính; kết cục không đạt bị loại
  NGAY khi dựng đơn vị (cùng bộ kiểm `kiem_ket_cuc`), lý do ghi vào báo cáo.
- EtD: đủ 12 khoá, ITEM có thật, mọi con số có trong DATA (`kiem_etd`); thêm luật ở đây: `strength:"strong"` chỉ khi khuyến
  cáo/độ chắc chắn dẫn ≥ 1 mục «Áp dụng» có gradeLevel high/mod hoặc có `normativeBasis` — không thì loại đơn vị.

BẤT BIẾN
- Không đổi decision / gradeLevel / gradeSource; không ghi đè thẩm định cũ (`ap-dung` tự bỏ mục đã có).
- Mọi trường mới gắn nhãn «Claude API … máy đề xuất, chưa qua người kiểm»; EtD gắn «cần bác sĩ duyệt».
- Chỉ gọi API khi có `--goi-api --tran-usd --duyet` (lời duyệt nguyên văn của bác sĩ trong chat); không PII; câu trả lời thô
  lưu ngoài OneDrive (`~/.ebm-cache/hoan-thien-api/`); không lưu toàn văn ngoài kho.
Mã thoát: 0 được · 1 có phần không đạt · 2 không đo được · 3 từ chối / dừng vì trần.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
NGUON = "hoan_thien_api"
MODEL = "claude-sonnet-5-5"
EFFORT = "high"
MAX_TOKENS = 32000
CACHE = Path(os.environ.get("EBM_CACHE_HOAN_THIEN") or (Path.home() / ".ebm-cache" / "hoan-thien-api"))
KY_TU_MOI_TOKEN = 3.5       # chỉ để BÁO QUY MÔ khi chạy khô; phép chặn trần dùng `uoc_toi_da` của cầu nối (bảo thủ)
TOKEN_HE_THONG_UOC = 3_500
TOKEN_RA_UOC = 7_000        # suy nghĩ + JSON mỗi yêu cầu (ước, để báo quy mô)
HO_CONG_CU = {"rct": "rob2", "tong_hop": "amstar2", "quan_sat": "robins_i"}
HO_CHUA_HO_TRO = {"chan_doan": "họ chẩn đoán (QUADAS-3) chưa có bộ kiểm tất định — không gửi"}
GRADE_MANH = {"high", "mod", "moderate"}
NGUOI = "Claude API (%s) qua hoan_thien_api.py — máy đề xuất, chưa qua người kiểm"
NHAN_FLAG = "Thẩm định/trích số do Claude API lập (%s) — máy đề xuất, chưa qua người kiểm"
NHAN_ETD = " (Khối này do máy (Claude API) lập ngày %s từ các mục của bảng này, chưa qua người kiểm, cần bác sĩ duyệt.)"
GHI_CHU = ("Lượt nối tiếp hoàn thiện bằng Claude API theo duyệt của bác sĩ 17/12/2026 (Gói 0 · 1 · gộp 2+3): thẩm định có "
           "cấu trúc, hiệu số tuyệt đối, dự thảo EtD — không tìm nguồn mới, không đổi quyết định/mức chứng cứ")
LOI_DUYET = "«Gói 0, Gói 1,gói 2 với Sonnet» · «Gộp Gói 2 và Gói 3 luôn cho giảm chi phí»"


# ── nạp mô-đun anh em ─────────────────────────────────────────────────────────────────────────────────────────────
def _nap(ten: str, duong: Path):
    if ten in sys.modules:
        return sys.modules[ten]
    sp = importlib.util.spec_from_file_location(ten, duong)
    if sp is None or sp.loader is None:
        raise ImportError(str(duong))
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    if str(Path(duong).parent) not in sys.path:
        sys.path.insert(0, str(Path(duong).parent))
    sp.loader.exec_module(m)
    return m


def T():
    """Công cụ trích hiệu quả tuyệt đối: bản hiện hành, cổng quyền, bóc chữ, kiểm kết cục, vòng Batch có trần."""
    return _nap("_htapi_hqtd", TOOLS / "trich_hieu_qua_tuyet_doi.py")


def DC():
    """Thước đo dòng chảy của vault (họ thiết kế, «đã có thẩm định») — cùng thước với K02."""
    return _nap("_htapi_dc", TOOLS / "obsidian_dong_chay.py")


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ── phạm vi ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def _co_etd(d: Dict[str, Any]) -> bool:
    e = d.get("etd")
    return isinstance(e, dict) and any(str(v).strip() for v in e.values())


def _muc(f: str, it: Dict[str, Any], dec: str, ho: str, can_td: bool, nhom: str) -> Dict[str, Any]:
    return {"tep": f, "id": str(it.get("id") or ""), "quyet_dinh": dec, "ho": ho, "can_td": can_td, "nhom": nhom,
            "tieu_de": str(it.get("title") or ""), "hieu_qua": str(it.get("effectText") or ""),
            "thiet_ke": str(it.get("design") or ""), "quan_the": str(it.get("population") or ""),
            "pico": it.get("pico") if isinstance(it.get("pico"), dict) else {}, "nguon": str(it.get("source") or "")}


def gom_viec(goc: Path) -> Dict[str, Any]:
    """{"etd": [{dash, data}], "nguon": {khoá: {pmid, doi, muc}}, "khong": [mục không gửi + lý do]}.
    Mục cần THẨM ĐỊNH: «Áp dụng»/«Cân nhắc», họ có công cụ, chưa có `rob`/`critical_appraisal`. Mục cần HIỆU SỐ: «Cân nhắc»
    theo `can_trich` (mục «Áp dụng» đã làm ở lượt 17/12 — Gói 0)."""
    Tm, D = T(), DC()
    X = Tm.xo()
    dash = goc / "EBM-Dashboards"
    etd: List[Dict[str, Any]] = []
    nguon: Dict[str, Dict[str, Any]] = {}
    khong: List[Dict[str, Any]] = []
    for f in Tm.ban_hien_hanh(dash):
        d, _ = X.doc_dashboard(f)
        if not d or (d.get("meta") or {}).get("kind") == "cong-cu" or X.la_mau_gia(d):
            continue
        if not _co_etd(d):
            etd.append({"dash": f.name, "data": d})
        for it in d.get("items") or []:
            dec = str(it.get("decision") or "")
            if dec not in ("apply", "consider"):
                continue
            ho, _ = D.ho_thiet_ke(it.get("design"))
            chua_td = not D._co(it.get("rob")) and not D._co(it.get("critical_appraisal"))
            pmid, doi = X.dinh_danh_muc(it)
            nhom = (Tm.can_trich(it, (pmid, doi), ("consider",)) or "") if dec == "consider" else ""
            if chua_td and ho in HO_CHUA_HO_TRO:
                khong.append({"khoa": pmid or doi or "-", "muc": ["%s#%s" % (f.name, it.get("id"))],
                              "ly_do": HO_CHUA_HO_TRO[ho]})
            can_td = chua_td and ho in HO_CONG_CU
            if not (can_td or nhom):
                continue
            if not (pmid or doi):
                khong.append({"khoa": "-", "muc": ["%s#%s" % (f.name, it.get("id"))], "ly_do": "mục không có PMID/DOI"})
                continue
            k = ("pmid:" + pmid) if pmid else ("doi:" + doi.lower())
            n = nguon.setdefault(k, {"pmid": pmid or "", "doi": doi or "", "muc": []})
            n["doi"] = n["doi"] or doi or ""
            n["muc"].append(_muc(f.name, it, dec, ho, can_td, nhom))
    return {"etd": etd, "nguon": nguon, "khong": khong}


def cong_cu_nguon(n: Dict[str, Any]) -> Tuple[Optional[str], List[Dict[str, Any]]]:
    """(công cụ thẩm định của nguồn, mục bỏ vì nhãn họ khác đa số). Một bài chỉ chấm bằng MỘT công cụ: nhãn thiết kế lệch nhau
    giữa các dashboard ⇒ theo họ có nhiều mục nhất; mục lệch nhãn không nhận thẩm định (cần sửa nhãn trước)."""
    td = [m for m in n["muc"] if m["can_td"]]
    if not td:
        return None, []
    dem = Counter(m["ho"] for m in td)
    ho = sorted(dem, key=lambda h: (-dem[h], h))[0]
    return HO_CONG_CU[ho], [m for m in td if m["ho"] != ho]


def goi_cua(n: Dict[str, Any]) -> str:
    """Gói 1 nếu nguồn có mục «Áp dụng» cần thẩm định; còn lại gói gộp 2+3."""
    return "1" if any(m["can_td"] and m["quyet_dinh"] == "apply" for m in n["muc"]) else "23"


def du_lieu_etd(data: Dict[str, Any]) -> Dict[str, Any]:
    """Phần DATA gửi để lập EtD: đề mục, tóm tắt 4 khoá và các trường chứng cứ của từng mục (không gửi lịch sử/HTML)."""
    meta = data.get("meta") or {}
    khoa = ("id", "title", "decision", "gradeLevel", "gradeSource", "design", "population", "effectText", "safety",
            "monitoring", "vn", "normativeBasis", "pmid")
    return {"meta": {k: meta[k] for k in ("title", "subtitle", "topic", "question", "specialty", "scope") if meta.get(k)},
            "summary": data.get("summary") or {},
            "items": [{k: it[k] for k in khoa if it.get(k) not in (None, "", [], {})} for it in data.get("items") or []]}


def noi_dung_etd(dash: str, data: Dict[str, Any]) -> str:
    return ('<dashboard ten="' + dash + '">\n' + json.dumps(du_lieu_etd(data), ensure_ascii=False, indent=1)
            + "\n</dashboard>")


def chuan_bi(goc: Path) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """(yêu cầu gửi được — mỗi phần tử mang `goi` 1/23 và `loai` etd/nguon, không gửi được + lý do)."""
    Tm = T()
    v = gom_viec(goc)
    dash = goc / "EBM-Dashboards"
    quyen = Tm.kna().ham_quyen_theo_thu_muc(dash)
    kho = dash / "toan_van_oa"
    gui: List[Dict[str, Any]] = []
    khong = list(v["khong"])
    for e in v["etd"]:
        vb = noi_dung_etd(e["dash"], e["data"])
        gui.append({"loai": "etd", "goi": "1", "khoa": "etd:" + e["dash"], "cid": "etd_" + sha(e["dash"])[:24], "pmid": "",
                    "tep": e["dash"], "sha": sha(vb), "cat": False, "muc": [], "van_ban": vb, "data": e["data"]})
    for k, n in sorted(v["nguon"].items()):
        cc, bo = cong_cu_nguon(n)
        for m in bo:
            m["can_td"] = False
            khong.append({"khoa": k, "muc": ["%s#%s" % (m["tep"], m["id"])],
                          "ly_do": "nhãn thiết kế thuộc họ «%s», khác họ đa số của cùng bài — sửa nhãn trước" % m["ho"]})
        if not any(m["can_td"] or m["nhom"] for m in n["muc"]):
            continue
        t = Tm.chon_tep_gui(n["pmid"], n["doi"], kho, quyen)
        if t["tep"] is None:
            khong.append({"khoa": k, "muc": ["%s#%s" % (m["tep"], m["id"]) for m in n["muc"]], "ly_do": t["ly_do"]})
            continue
        vb, cat = Tm.van_ban_gui(t["tep"])
        gui.append(dict(n, loai="nguon", goi=goi_cua(n), khoa=k, cid=Tm.custom_id(k), cong_cu=cc, tep=t["tep"].name, duong=t["tep"],
                        quyen=t["ly_do"], van_ban=vb, cat=cat, sha=Tm.sha(vb)))
    return gui, khong


# ── lời nhắn ────────────────────────────────────────────────────────────────────────────────────────────────────────
HE_THONG_ETD = """Bạn lập khối GRADE Evidence-to-Decision (EtD; Alonso-Coello 2016, BMJ 353:i2016) cho MỘT chủ đề lâm sàng \
ngoại trú, CHỈ từ dữ liệu dashboard được cung cấp. Mỗi mục chứng cứ có mã ITEM-xx, quyết định `decision` (apply = áp dụng, \
consider = cân nhắc, notyet = chưa áp dụng) và mức chứng cứ `gradeLevel` (high, mod, low, vlow, na = chưa xếp).

LUẬT CỨNG
- Chỉ dùng thông tin có trong dữ liệu. Không thêm nghiên cứu, thuốc, liều, ngưỡng hay con số nào ngoài dữ liệu. Mỗi con số \
phải CHÉP ĐÚNG như trong dữ liệu (cả dấu thập phân) và ghi mã ITEM-xx nguồn ngay cạnh.
- Không đổi kết luận của dashboard: khuyến cáo chỉ tóm lại các mục `apply` (mục `consider` nêu là cân nhắc); không biến mục \
consider/notyet thành khuyến cáo, không hạ chống chỉ định hay cảnh báo an toàn.
- Chỗ dữ liệu không nói tới (chi phí và nguồn lực tại Việt Nam, giá trị và ưu tiên của người bệnh, công bằng, khả thi tại \
đơn vị) viết rõ «Đánh giá vận hành:» hoặc «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» — không bịa.
- `certainty` phản ánh gradeLevel của các mục chính (nêu mã ITEM).
- `strength` = "strong" CHỈ khi khuyến cáo dựa trên ít nhất một mục apply có gradeLevel high hoặc mod, hoặc có \
normativeBasis, và lợi ích rõ ràng vượt tác hại — nêu mã các mục đó trong `recommendation`. Còn lại "conditional".
- Tiếng Việt, ngắn gọn: mỗi khoá 1–3 câu; `recommendation` tối đa 4 câu.

TRẢ LỜI CHỈ MỘT KHỐI JSON, đúng khuôn:
{"etd": {"problem": "...", "desirable": "...", "undesirable": "...", "certainty": "...", "values": "...", "balance": "...",
 "resources": "...", "equity": "...", "acceptability": "...", "feasibility": "...", "recommendation": "...",
 "strength": "strong|conditional"}}"""

HE_THONG_NGUON = """Bạn thẩm định một bài báo y khoa cho bác sĩ ngoại trú. Bạn nhận TOÀN VĂN bài (đoạn văn và từng dòng \
bảng; dòng bảng có dạng «[TABLE n — chú thích] ô | ô | ô») và một YÊU CẦU có tối đa hai việc.

VIỆC A — THẨM ĐỊNH CÓ CẤU TRÚC bằng đúng công cụ trong `cong_cu_tham_dinh` ("khong" = bỏ việc A, để "tham_dinh": null).
- "rob2" — RoB 2 (Sterne 2019) cho thử nghiệm ngẫu nhiên, chấm cho kết cục chính khớp các khuyến cáo được nêu. `thiet_ke`: \
"song_song" | "bat_cheo" (thêm miền DS: giai đoạn và tồn lưu) | "cum" (ngẫu nhiên cụm, thêm miền D1b: nhận diện/tuyển người \
tham gia). Miền D1 quá trình ngẫu nhiên hoá · D2 sai lệch so với can thiệp dự định · D3 dữ liệu kết cục thiếu · D4 đo kết \
cục · D5 chọn kết quả báo cáo (+ DS hoặc D1b theo thiết kế). Mức: "l" thấp · "s" có quan ngại · "h" cao. Tổng thể: có miền \
"h" ⇒ "h"; mọi miền "l" ⇒ "l"; còn lại "s" (hoặc "h" nếu nhiều miền "s" làm giảm đáng kể độ tin cậy).
- "robins_i" — ROBINS-I V2 (bản 20/11/2025) cho nghiên cứu can thiệp không ngẫu nhiên (thuần tập/theo dõi). SÁU miền: D1 \
nhiễu · D2 phân loại can thiệp · D3 chọn người tham gia vào nghiên cứu (hoặc vào phân tích) · D4 dữ liệu thiếu · D5 đo kết \
cục · D6 chọn kết quả báo cáo. Mức: "l" thấp (ở D1 BẮT BUỘC dùng "lc" = thấp, trừ quan ngại về nhiễu chưa kiểm soát) · \
"m" trung bình · "s" nghiêm trọng · "c" nguy kịch. Tổng thể: mọi miền thấp ⇒ "lc"; nặng nhất "m" ⇒ "m" (≥ 2 miền "m" cộng \
dồn có thể ⇒ "s"); nặng nhất "s" ⇒ "s" (≥ 2 miền "s" có thể ⇒ "c"); có miền "c" ⇒ "c".
- "amstar2" — AMSTAR-2 (Shea 2017) cho tổng quan hệ thống gồm nghiên cứu gốc: trả lời ĐỦ 16 câu, mỗi câu "co" | "mot_phan" \
| "khong" | "kad" (không áp dụng — chỉ câu 11, 12, 15 khi không gộp số liệu). KHÔNG tự xếp hạng. Bài là tổng quan các tổng \
quan (overview/umbrella review) ⇒ không chấm.
Mỗi miền/câu có `ly_do` (tiếng Việt, 1–2 câu), `vi_tri` (Methods, Results, Table n…) và `trich`: MỘT đoạn CHÉP ĐÚNG TỪNG KÝ \
TỰ từ toàn văn, NGẮN 8–12 TỪ (đếm theo khoảng trắng; quá 15 từ thì cả đơn vị bị loại), bắt buộc khi xếp mức thấp ("l"/"lc") hoặc trả lời "co"/"mot_phan"; bài không báo cáo điều đó \
⇒ để "" và nói rõ trong lý do. Không chắc ⇒ chọn mức thận trọng hơn và nói vì sao. Công cụ không hợp với thiết kế thật của \
bài, hoặc toàn văn không đủ để chấm ⇒ "tham_dinh": null và ghi `khong_tham_dinh` (nêu thiết kế thật).

VIỆC B — SỐ LIỆU TỪNG NHÁNH cho mỗi khuyến cáo trong `khuyen_cao_can_so` (rỗng ⇒ bỏ việc B): tìm kết cục NHỊ PHÂN chính \
đúng với khuyến cáo và CHÉP số người có biến cố và số người của từng nhánh, hoặc tỷ lệ % từng nhánh (kể cả tỷ lệ tích luỹ \
Kaplan–Meier tại một thời điểm). Ưu tiên kết cục chính, phân tích theo ý định điều trị.
- KHÔNG tính toán gì (không NNT, không hiệu số, không quy đổi). Chỉ CHÉP số có trong bài.
- Mọi con số khai PHẢI nằm trong `trich_nguyen_van`: tối đa 3 đoạn, mỗi đoạn CHÉP ĐÚNG TỪNG KÝ TỰ (một câu hoặc một dòng bảng).
- Không chắc nhánh nào là can thiệp, kết cục không nhị phân, chỉ có HR/RR/OR mà không có số từng nhánh, hoặc không tìm thấy ⇒ \
đưa khuyến cáo vào `khong_tim_thay` kèm lý do. Không đoán.
- `huong`: "xau" nếu biến cố là điều không mong muốn (tử vong, đột quỵ, nhập viện, đợt cấp…); "tot" nếu là điều mong muốn.
- Số người là số nguyên; tỷ lệ % dùng dấu chấm thập phân như trong bài; không có thì null.

TRẢ LỜI CHỈ MỘT KHỐI JSON, đúng khuôn (một trong ba dạng `tham_dinh`):
{"tham_dinh": {"cong_cu": "rob2", "thiet_ke": "song_song", "ket_cuc": "kết cục được chấm",
   "mien": {"D1": {"muc": "l", "ly_do": "...", "trich": "...", "vi_tri": "..."}, "D2": {...}, "D3": {...}, "D4": {...},
            "D5": {...}}, "tong_the": {"muc": "s", "ly_do": "..."}}
  | {"cong_cu": "robins_i", "ket_cuc": "...", "mien": {"D1": {"muc": "lc", ...}, "D2": {...}, …, "D6": {...}},
     "tong_the": {"muc": "m", "ly_do": "..."}}
  | {"cong_cu": "amstar2", "muc": {"1": {"tra_loi": "co", "ly_do": "...", "trich": "...", "vi_tri": "..."}, …, "16": {...}}}
  | null,
 "khong_tham_dinh": null,
 "ket_cuc": [{"muc_id": ["ITEM-.."], "ten_ket_cuc": "...", "thoi_diem": "...", "huong": "xau|tot",
   "nhom_can_thiep": {"ten": "...", "so_bien_co": 0, "so_nguoi": 0, "ty_le_phan_tram": null},
   "nhom_chung": {"ten": "...", "so_bien_co": 0, "so_nguoi": 0, "ty_le_phan_tram": null},
   "hieu_qua_tuong_doi": {"loai": "HR|RR|OR", "gia_tri": 0.0, "ktc_duoi": 0.0, "ktc_tren": 0.0},
   "trich_nguyen_van": ["..."], "vi_tri": "Table 2 / Results"}],
 "khong_tim_thay": [{"muc_id": "ITEM-..", "ly_do": "..."}]}"""


def _ds_muc(ds: Sequence[Dict[str, Any]], co_so: bool) -> List[Dict[str, Any]]:
    thay, ra = set(), []
    for m in ds:
        k = (m["id"], m["tieu_de"])
        if k in thay:
            continue
        thay.add(k)
        x = {"muc_id": m["id"], "khuyen_cao": m["tieu_de"], "thiet_ke_ghi": m["thiet_ke"], "quan_the": m["quan_the"]}
        if co_so:
            x["hieu_qua_hien_ghi"] = m["hieu_qua"]
            x["PICO"] = {k2: (v[0] if isinstance(v, list) and v else v) for k2, v in m["pico"].items()}
        ra.append(x)
    return ra


def noi_dung_nguon(n: Dict[str, Any]) -> str:
    yc = {"cong_cu_tham_dinh": n.get("cong_cu") or "khong",
          "khuyen_cao_duoc_tham_dinh": _ds_muc([m for m in n["muc"] if m["can_td"]], False),
          "khuyen_cao_can_so": _ds_muc([m for m in n["muc"] if m["nhom"]], True)}
    dau = "PMID " + n["pmid"] + (" · DOI " + n["doi"] if n.get("doi") else "")
    the = '<toan_van da_cat="co">' if n.get("cat") else "<toan_van>"
    return ('<yeu_cau nguon="' + dau + '">\n' + json.dumps(yc, ensure_ascii=False, indent=1) + "\n</yeu_cau>\n\n" + the
            + "\n" + n["van_ban"] + "\n</toan_van>")


def tham_so(API, n: Dict[str, Any]) -> Dict[str, Any]:
    if n["loai"] == "etd":
        return API.tham_so(n["van_ban"], he_thong=HE_THONG_ETD, model=MODEL, max_tokens=MAX_TOKENS, effort=EFFORT)
    return API.tham_so(noi_dung_nguon(n), he_thong=HE_THONG_NGUON, model=MODEL, max_tokens=MAX_TOKENS, effort=EFFORT)


# ── dựng đơn vị từ câu trả lời (tất định, 0 USD) ────────────────────────────────────────────────────────────────────
def kiem_etd_manh(etd: Dict[str, Any], data: Dict[str, Any]) -> Optional[str]:
    """None = đạt. `strong` phải dẫn (ở recommendation/certainty) ≥ 1 mục apply có gradeLevel high/mod hoặc normativeBasis."""
    if not isinstance(etd, dict) or etd.get("strength") != "strong":
        return None
    ma = set(re.findall(r"ITEM-\d+", str(etd.get("recommendation") or "") + " " + str(etd.get("certainty") or "")))
    for it in data.get("items") or []:
        if str(it.get("id")) in ma and it.get("decision") == "apply" and (
                str(it.get("gradeLevel") or "") in GRADE_MANH or it.get("normativeBasis")):
            return None
    return "strength «strong» nhưng không dẫn mục apply nào có gradeLevel high/mod hoặc normativeBasis"


def don_vi_k11(n: Dict[str, Any], js: Dict[str, Any], calc, API, model: str) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Đơn vị `tuyet_doi` cho mỗi (dashboard, mục) cần hiệu số: chỉ giữ kết cục ĐẠT bộ kiểm `kiem_ket_cuc` (cùng bộ kiểm mà
    `tham_dinh_trong_phien` chạy lại); kết cục trượt ⇒ ghi lý do, không vào đơn vị."""
    Tm = T()
    ra, ghi = [], []
    kcs = [x for x in js.get("ket_cuc") or [] if isinstance(x, dict)]
    for m in [m for m in n["muc"] if m.get("nhom")]:
        dat = []
        for kc in kcs:
            ids = kc.get("muc_id")
            ids = [ids] if isinstance(ids, str) else [str(i) for i in ids or []]
            if m["id"] not in ids:
                continue
            kc1 = dict(kc, muc_id=[m["id"]])
            k = Tm.kiem_ket_cuc(kc1, n["van_ban"], {m["id"]}, calc, API.co_nguyen_van)
            if k.get("dat"):
                dat.append(kc1)
            else:
                ghi.append("%s#%s: kết cục «%s» không đạt — %s" % (m["tep"], m["id"], str(kc.get("ten_ket_cuc") or "")[:60],
                                                                   "; ".join(k.get("loi") or [])[:160]))
        if dat:
            ra.append({"dash": m["tep"], "item": m["id"], "tep": n["tep"], "sha": n["sha"], "cong_cu": "tuyet_doi",
                       "model": model, "ket_cuc": dat})
    return ra, ghi


def don_vi_nguon(n: Dict[str, Any], js: Dict[str, Any], calc, API, model: str) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Đơn vị thẩm định (mỗi mục cần thẩm định của nguồn dùng CHUNG một bản chấm của bài) + đơn vị hiệu số."""
    ra, ghi = [], []
    can = [m for m in n["muc"] if m.get("can_td")]
    td = js.get("tham_dinh")
    if can:
        if isinstance(td, dict) and td.get("cong_cu") == n.get("cong_cu"):
            goc = {k: td[k] for k in ("thiet_ke", "ket_cuc", "mien", "tong_the", "muc") if k in td}
            for m in can:
                ra.append(dict(goc, dash=m["tep"], item=m["id"], tep=n["tep"], sha=n["sha"], cong_cu=n["cong_cu"],
                               model=model, nguoi_danh_gia=NGUOI % model))
        else:
            ly = str(js.get("khong_tham_dinh") or "").strip() or (
                "không trả thẩm định đúng công cụ %s" % n.get("cong_cu"))
            ghi.append("%s: không thẩm định — %s" % (n["khoa"], ly[:200]))
    k, g = don_vi_k11(n, js, calc, API, model)
    return ra + k, ghi + g


def doc_lo(tep_lo: Path) -> Dict[str, Any]:
    lo = json.loads(Path(tep_lo).read_text(encoding="utf-8"))
    if not isinstance(lo, dict) or "nguon" not in lo or "ten" not in lo:
        raise ValueError("sổ lô sai khuôn: %s" % tep_lo)
    return lo


def _tra_loi(tep_lo: Path, lo: Dict[str, Any], cid: str) -> Optional[str]:
    f = Path(tep_lo).parent / str(lo["ten"]) / ("%s.txt" % cid)
    return f.read_text(encoding="utf-8") if f.is_file() else None


def dung_don_vi(goc: Path, cac_lo: Sequence[Path], lo_hqtd: Optional[Path], calc, API) -> Dict[str, Any]:
    """Tệp kết quả cho `tham_dinh_trong_phien.py` từ câu trả lời đã lưu + báo cáo (đếm, lý do không đạt)."""
    Tm = T()
    don_vi: List[Dict[str, Any]] = []
    ghi: List[str] = []
    dem: Counter = Counter()
    if cac_lo:
        gui, _ = chuan_bi(goc)
        theo_cid = {n["cid"]: n for n in gui}
        for tep in cac_lo:
            lo = doc_lo(tep)
            model = str(lo.get("model") or MODEL)
            for cid, meta in (lo.get("nguon") or {}).items():
                n = theo_cid.get(cid)
                if n is None:
                    ghi.append("%s: không còn trong phạm vi (đã có thẩm định/EtD hoặc mục đổi) — bỏ" % meta.get("khoa"))
                    continue
                n = Tm.dung_chu_da_gui(n, str(meta.get("sha")))
                if n is None:
                    ghi.append("%s: chữ gửi lúc gọi API khác chữ hiện tại — không đối chiếu được, cần gọi lại" % theo_cid[cid]["khoa"])
                    dem["sha_lech"] += 1
                    continue
                van = _tra_loi(tep, lo, cid)
                if van is None:
                    ghi.append("%s: không có câu trả lời (%s)" % (n["khoa"], ((lo.get("ket_qua") or {}).get(cid) or {})
                                                                 .get("ly_do") or "chưa gửi"))
                    dem["khong_tra_loi"] += 1
                    continue
                try:
                    js = API.doc_json(van)
                except Exception as exc:  # noqa: BLE001 — JSON hỏng ⇒ nguồn lỗi, ghi lý do
                    ghi.append("%s: JSON hỏng — %s" % (n["khoa"], str(exc)[:120]))
                    dem["json_hong"] += 1
                    continue
                if not isinstance(js, dict):
                    ghi.append("%s: JSON không phải đối tượng" % n["khoa"])
                    continue
                if n["loai"] == "etd":
                    etd = js.get("etd")
                    ly = kiem_etd_manh(etd, n["data"])
                    if ly or not isinstance(etd, dict):
                        ghi.append("%s: EtD bị loại — %s" % (n["tep"], ly or "không có khối etd"))
                        continue
                    don_vi.append({"dash": n["tep"], "cong_cu": "etd", "model": model, "etd": etd})
                    continue
                dv, g = don_vi_nguon(n, js, calc, API, model)
                don_vi += dv
                ghi += g
    if lo_hqtd:
        lo = doc_lo(lo_hqtd)
        model = str(lo.get("model") or "")
        gui0, _ = Tm.chuan_bi(goc, chi_pmid=[str(v.get("pmid") or "") for v in lo["nguon"].values()])
        for n in gui0:
            meta = (lo.get("nguon") or {}).get(n["cid"]) or {}
            khoa, n = n["khoa"], Tm.dung_chu_da_gui(n, str(meta.get("sha")))
            if n is None:
                ghi.append("Gói 0 %s: chữ gửi khác chữ hiện tại — bỏ" % khoa)
                continue
            van = _tra_loi(lo_hqtd, lo, n["cid"])
            if van is None:
                continue
            try:
                js = API.doc_json(van)
            except Exception:  # noqa: BLE001
                ghi.append("Gói 0 %s: JSON hỏng — bỏ" % n["khoa"])
                continue
            dv, g = don_vi_k11(n, js if isinstance(js, dict) else {}, calc, API, model)
            don_vi += dv
            ghi += ["Gói 0 " + x for x in g]
    for dv in don_vi:
        dem["don_vi_" + dv["cong_cu"]] += 1
    return {"nguoi_danh_gia": NGUOI % MODEL, "ghi_chu_nguon": GHI_CHU, "nhan_flag": NHAN_FLAG, "nhan_etd": NHAN_ETD,
            "loi_duyet": LOI_DUYET, "don_vi": don_vi, "bao_cao": {"dem": dict(sorted(dem.items())), "ghi": ghi}}


# ── báo quy mô / chạy ───────────────────────────────────────────────────────────────────────────────────────────────
def in_chay_kho(API, gui: List[Dict[str, Any]], khong: List[Dict[str, Any]], goi: Optional[str]) -> None:
    for g in ("1", "23"):
        if goi and g != goi:
            continue
        ds = [n for n in gui if n["goi"] == g]
        etd = [n for n in ds if n["loai"] == "etd"]
        ng = [n for n in ds if n["loai"] == "nguon"]
        cc = Counter(n.get("cong_cu") or "chỉ hiệu số" for n in ng)
        so_td = sum(1 for n in ng for m in n["muc"] if m["can_td"])
        so_k11 = sum(1 for n in ng for m in n["muc"] if m["nhom"])
        ky_tu = sum(len(n["van_ban"]) for n in ds) + sum(len(noi_dung_nguon(n)) - len(n["van_ban"]) for n in ng)
        vao = int(ky_tu / KY_TU_MOI_TOKEN) + TOKEN_HE_THONG_UOC * len(ds)
        uoc = API.uoc_chi_phi(vao, TOKEN_RA_UOC * len(ds), MODEL, batch=True) if ds else 0.0
        toi_da = sum(API.uoc_toi_da(tham_so(API, n), batch=True) or 0.0 for n in ds)
        print("── Gói %s: %d yêu cầu (EtD %d · nguồn %d: %s) · mục thẩm định %d · mục hiệu số %d"
              % ("1" if g == "1" else "gộp 2+3", len(ds), len(etd), len(ng),
                 ", ".join("%s %d" % kv for kv in sorted(cc.items())), so_td, so_k11))
        print("   token vào ~%.2fM · ước %s Batch ~%.2f USD · ước TỐI ĐA (chặn trần) %.2f USD"
              % (vao / 1e6, MODEL, uoc, toi_da))
    ly = Counter(re.sub(r"PMID-\d+_\S+", "<tệp>", x["ly_do"])[:90] for x in khong)
    print("── Không gửi: %d nhóm mục" % len(khong))
    for k, v in ly.most_common(8):
        print("   %4d × %s" % (v, k))


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Hoàn thiện vấn đề Obsidian bằng Claude API — Gói 0 · 1 · gộp 2+3")
    p.add_argument("--goc-du-lieu", default=None, help="thư mục chứa EBM-Dashboards")
    sub = p.add_subparsers(dest="lenh")
    k = sub.add_parser("kho", help="chạy khô: phạm vi + ước chi phí (0 USD)")
    k.add_argument("--goi", choices=("1", "23"), default=None)
    c = sub.add_parser("chay", help="gọi Batch API cho một gói")
    c.add_argument("--goi", choices=("1", "23"), required=True)
    c.add_argument("--goi-api", action="store_true", help="GỌI API THẬT (tính phí)")
    c.add_argument("--tran-usd", type=float, default=None)
    c.add_argument("--duyet", default="", help="nguyên văn lời duyệt của bác sĩ trong chat")
    c.add_argument("--gioi-han", type=int, default=0, help="chỉ K yêu cầu đầu (thử nhỏ)")
    d = sub.add_parser("don-vi", help="dựng tệp đơn vị từ câu trả lời đã lưu (0 USD)")
    d.add_argument("--lo", action="append", default=[], help="sổ lô của công cụ này (lặp được)")
    d.add_argument("--lo-hqtd", default=None, help="sổ lô trich_hieu_qua_tuyet_doi (Gói 0)")
    d.add_argument("--ra", required=True, help="tệp kết quả .json cho tham_dinh_trong_phien")
    a = p.parse_args(argv)
    Tm = T()
    goc = Tm.goc_du_lieu(a.goc_du_lieu)
    API = Tm.nap_cau_noi(goc)
    calc = Tm.nap_bo_tinh(goc)
    if API is None or calc is None:
        print("⚪ thiếu cầu nối API hoặc bộ tính clinical_calc dưới %s — không đo được" % goc.as_posix())
        return 2
    lenh = a.lenh or "kho"
    if lenh == "don-vi":
        kq = dung_don_vi(goc, [Path(x).expanduser() for x in a.lo], Path(a.lo_hqtd).expanduser() if a.lo_hqtd else None,
                         calc, API)
        ra = Path(a.ra).expanduser()
        ra.parent.mkdir(parents=True, exist_ok=True)
        ra.write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        print("Đơn vị: %s · ghi %s" % (json.dumps(kq["bao_cao"]["dem"], ensure_ascii=False), ra.as_posix()))
        for x in kq["bao_cao"]["ghi"][:30]:
            print("   · " + x)
        if len(kq["bao_cao"]["ghi"]) > 30:
            print("   … còn %d dòng trong tệp (khoá bao_cao.ghi)" % (len(kq["bao_cao"]["ghi"]) - 30))
        return 0
    gui, khong = chuan_bi(goc)
    if lenh == "kho" or not getattr(a, "goi_api", False):
        in_chay_kho(API, gui, khong, getattr(a, "goi", None))
        print("(chạy khô — 0 USD; gọi thật cần: chay --goi … --goi-api --tran-usd N --duyet \"<nguyên văn>\")")
        return 0
    ds = [n for n in gui if n["goi"] == a.goi]
    if a.gioi_han and a.gioi_han > 0:
        ds = ds[:a.gioi_han]
    if not ds:
        print("Gói %s: không còn yêu cầu nào trong phạm vi" % a.goi)
        return 0
    CACHE.mkdir(parents=True, exist_ok=True)
    ma, lo = Tm.chay_api(API, ds, tran=a.tran_usd, duyet=a.duyet, thu_muc_lo=CACHE, tham_so_fn=tham_so, model=MODEL,
                         effort=EFFORT, nguon=NGUON)
    if lo.get("_tep"):
        print("Dựng đơn vị (0 USD): python3 tools/hoan_thien_api.py don-vi --lo %s --ra <tệp>.json" % lo["_tep"])
    return ma


if __name__ == "__main__":
    sys.exit(main())
