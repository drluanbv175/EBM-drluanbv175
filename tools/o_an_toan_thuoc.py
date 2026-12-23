#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ô AN TOÀN CỦA MỤC «ÁP DỤNG»: mục nào còn trống, nhãn thuốc nói gì, điền có kiểm, và câu đã điền còn đúng với nhãn hiện hành không.

VÌ SAO CÓ (23/12/2026)
======================
Đo 23/12: 720 trong 1.367 mục «Áp dụng» bỏ trống ô an toàn. Người khám đọc «nên dùng thuốc X» mà không thấy chống chỉ định, hại chính và
điều phải theo dõi ở cùng chỗ. Ô trống chỉ được nhắc bằng một dòng cảnh báo nên tồn từ tháng này sang tháng khác.

HAI NGUỒN CỦA MỘT Ô
  · Câu theo thuốc: `sync/an-toan-thuoc-nhan.json`, mỗi thuốc một câu soạn từ nhãn FDA, kèm mã nhãn, ngày nhãn và các cụm tiếng Anh làm
    căn cứ. Mọi bảng dùng chung đúng một câu; nhãn đổi thì sửa một chỗ rồi tìm ra mọi ô đang chép câu cũ.
  · Câu riêng của mục: người soạn viết từ nội dung mục; con số phải có trong chính mục đó.

ĐIỀU CÔNG CỤ KHÔNG LÀM
  · Không tự gắn câu theo tên thuốc. Mục «bỏ thuốc lá ở người dùng thuốc ức chế JAK» nhắc tên thuốc mà không khuyên dùng; phải đọc mục.
  · Không ghi đè ô đã có chữ, không đổi khoá nào khác của mục, không đổi `decision`/`gradeLevel`.
  · Hỏi nhãn không được ⇒ «chưa đo được», không nói «nhãn không đổi».

TỰ KIỂM NHÃN: `tu_sua_chua.py` gọi `--kiem` mỗi phiên; quá 7 ngày thì phóng `--ghi` ở nền: hỏi openFDA (miễn phí, không khoá) ngày hiệu lực
của từng nhãn, nhãn đổi ngày thì tải về, tìm lại từng cụm căn cứ, từng con số, so cảnh báo đóng khung và chống chỉ định,
và dò các nhóm chống chỉ định lớn mà câu chưa nêu (`CCD_LON`; cố ý không nêu thì ghi lý do ở `khong_neu` của hồ sơ).

NHÃN HÃNG, KHÔNG PHẢI NHÃN ĐÓNG GÓI LẠI (24/12/2026): openFDA giữ cả nhãn của các hãng chia lẻ thuốc. Nhãn đó chép lại chữ của hãng sản xuất và
thường chậm cập nhật, nhưng mang ngày hiệu lực mới nên trông như bản mới nhất. Đo 24/12: 81/234 thuốc đang dùng loại nhãn này; câu simvastatin
vì thế còn ghi chống chỉ định khi mang thai, điều nhãn hãng đã bỏ. `--nhan-goc` tìm nhãn hãng cùng hoạt chất, cùng đường dùng, mới nhất;
câu còn đủ căn cứ thì đổi mã nhãn, không đủ thì báo để đọc, không tự sửa câu.

Dùng:
    python3 tools/o_an_toan_thuoc.py                       # bảng nào còn mục «Áp dụng» thiếu ô an toàn
    python3 tools/o_an_toan_thuoc.py <bảng>                # từng mục thiếu của bảng + câu nhãn để cân nhắc
    python3 tools/o_an_toan_thuoc.py --thuoc "apixaban"    # câu an toàn của một thuốc, kèm nhãn
    python3 tools/o_an_toan_thuoc.py --dien <kế hoạch.json> [--ap-dung --ma <mã>]   # kế hoạch: [{"b": bảng, "id": "ITEM-01", "safety": "…"}]
    python3 tools/o_an_toan_thuoc.py --ghi | --kiem | --phong-nen
    python3 tools/o_an_toan_thuoc.py --chot-nhan <khoá…>   # đã đọc nhãn mới và sửa câu: ghi ngày nhãn, băm mới vào sổ
    python3 tools/o_an_toan_thuoc.py --nhan-goc [<khoá> | <khoá>=<set_id> | "<khoá>=<set_id>@<tên hãng>" …] [--ap-dung]
                                                           # đổi nhãn đóng gói lại sang nhãn hãng; «@tên hãng» khi openFDA không khai hãng
Mã thoát: 0 = xong · 1 = `--kiem` thấy cần hỏi lại · 2 = KHÔNG ĐO ĐƯỢC · 3 = kế hoạch có ô không đạt, chưa ghi gì.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import functools
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 — stdout bị thay (pytest) thì bỏ qua
        pass

GOC = Path(__file__).resolve().parents[1]
TEP = GOC / "sync" / "an-toan-thuoc-nhan.json"
TEN_ANH = "o-an-toan-thuoc.json"
HAN_HOI_NGAY = 7
HAN_ANH_NGAY = 21
TOI_DA_CAU = 2                       # một ô chỉ mang tối đa hai câu nhãn: dài hơn thì người khám không đọc
TOI_DA_CHU = 125
RE_DAU_MAY = re.compile(r"máy soạn \d{2}/\d{2}/\d{4}, chưa qua người kiểm")
RE_THEO_NHAN = re.compile(r"Theo nhãn thuốc FDA")
RE_PHU_DINH = re.compile(r"(?i)(?:không|chưa|đừng|tránh|ngừng|ngưng|thôi|bỏ|thay|thất bại với|kháng|dị ứng|chống chỉ định)\b[^.;:]{0,40}$")
_SO = re.compile(r"\d+(?:[.,]\d+)*")
O_NHAN = ("boxed_warning", "contraindications", "warnings_and_cautions", "warnings", "drug_interactions", "pregnancy", "geriatric_use",
          "use_in_specific_populations", "precautions", "general_precautions", "adverse_reactions", "information_for_patients",
          "dosage_and_administration", "indications_and_usage", "ask_doctor", "ask_doctor_or_pharmacist", "do_not_use", "stop_use", "when_using")

# Chống chỉ định lớn: nhãn nêu (cột một) thì câu tiếng Việt phải nêu (cột hai). 23/12/2026: 64/234 câu từng chỉ nêu một phần.
CCD_LON: dict[str, tuple[str, str]] = {
    "thuốc ức chế MAO": (r"monoamine oxidase|\bmaois?\b|\bmao inhibitor", r"MAO"),
    "mang thai": (r"pregnan", r"thai"),
    "blốc nhĩ thất": (r"(?:atrioventricular|a-?v|heart) block", r"blốc"),
    "bệnh gan": (r"hepatic (?:impairment|disease|insufficiency|failure|dysfunction)|liver (?:disease|failure|impairment)|cirrhosis|hepatitis", r"\bgan\b"),
    "suy thận": (r"renal (?:impairment|disease|insufficiency|failure|dysfunction)|creatinine clearance|\begfr\b|dialysis|anuri", r"thận|thanh thải|eGFR|vô niệu"),
    "từng phù mạch": (r"(?:history of|hereditary|idiopathic)[\w ,/-]*angioedema", r"phù mạch"),
    "đang chảy máu": (r"(?:active|pathological)[\w ]*bleeding", r"chảy máu"),
    "hen": (r"\basthma", r"\bhen\b|cơn cấp"),
    "suy tim": (r"heart failure|cardiac failure", r"suy tim"),
    "dùng cùng nitrat": (r"\borganic nitrates?\b|nitric oxide", r"nitrat"),
    "quanh mổ bắc cầu": (r"coronary artery bypass|\bcabg\b", r"bắc cầu|phẫu thuật tim|mổ lớn"),
    "glôcôm": (r"glaucoma", r"glôcôm|nhãn áp"),
    "ức chế hô hấp": (r"respiratory (?:depression|insufficiency)", r"hô hấp"),
    "tắc ruột": (r"(?:gastrointestinal|bowel|intestinal) obstruction|paralytic ileus", r"tắc|liệt ruột"),
    "huyết khối": (r"thrombophleb|thromboembolic dis|venous thrombo|deep vein thrombo", r"huyết khối"),
    "bệnh mạch vành, đột quỵ": (r"myocardial infarction|coronary artery disease|ischemic heart disease|\bstroke\b", r"mạch vành|nhồi máu|đột quỵ|thiếu máu cơ tim|tim mạch"),
    "động kinh": (r"seizure disorder|history of seizure|epilep", r"co giật|động kinh"),
    "hạ calci máu": (r"hypocalc", r"calci"),
    "tăng kali máu": (r"hyperkal", r"kali"),
    "nhịp chậm": (r"bradycardia", r"nhịp chậm|nút xoang"),
    "hội chứng nút xoang": (r"sick sinus|sino-?atrial", r"nút xoang"),
    "sốc tim": (r"cardiogenic shock|circulatory failure", r"\bsốc\b"),
    "tăng huyết áp nặng": (r"(?:uncontrolled|malignant|severe)[\w ,-]*hypertension", r"huyết áp"),
    "tăng đông di truyền": (r"thrombophil|protein c\b|antithrombin", r"tăng đông"),
    "ra máu âm đạo chưa rõ nguyên nhân": (r"(?:undiagnosed|unexplained|abnormal)[\w ,-]*(?:genital|uterine|vaginal) bleeding", r"ra máu"),
    "chuyển dạ": (r"labor and delivery", r"chuyển dạ"),
    "sau cắt amidan ở trẻ": (r"years of age following tonsillectomy", r"amidan"),
    "thiếu máu cục bộ ruột": (r"ischemic (?:bowel|colitis)|bowel ischemi", r"cục bộ ruột"),
    "dị ứng protein sữa": (r"milk protein", r"protein sữa"),
    "bệnh porphyrin": (r"porphyri", r"porphyri"),
    "dùng cùng rilpivirin": (r"rilpivirin", r"rilpivirin"),
    "loét tiêu hoá": (r"peptic ulcer|gastric ulcer|gastrointestinal bleeding", r"loét|chảy máu"),
    "ung thư tuyến giáp thể tuỷ": (r"medullary thyroid", r"tuyến giáp"),
}
# Vế đứng ngay sau danh sách chống chỉ định phải mở đầu bằng một trong các chữ này. Mở đầu bằng tên tác hại («; viêm tuỵ, bệnh túi mật»)
# thì người đọc tưởng đó vẫn là chống chỉ định (23/12/2026: 28 câu).
RE_SAU_CCD = re.compile(r"(?:có thể|hay gây|không|nhìn chung không|chỉ|tránh|thận trọng|ngừng|phải|theo dõi|xét nghiệm|đo |tăng|giảm|làm|hạ|kéo dài|kém tác dụng"
                        r"|che dấu|cách|chỉnh|giới hạn|ức chế|chống chỉ định|nếu|khi|dùng|gây|cần|lọ|tiêm|uống|điều trị|suy thận:|nguy cơ|từ \d)")


# ───────────────────────── sổ câu an toàn theo nhãn ─────────────────────────
def nap(tep: Path = TEP) -> dict[str, dict]:
    """{khoá: hồ sơ}. Sổ hỏng hoặc thiếu ⇒ lỗi rõ, không trả rỗng."""
    d = json.loads(Path(tep).read_text(encoding="utf-8"))["thuoc"]
    if not d:
        raise ValueError("sổ câu an toàn rỗng")
    return d


def ten_hien(h: dict) -> str:
    return h["ten"][:1].upper() + h["ten"][1:]


def cau(h: dict) -> str:
    """Câu dùng nguyên văn trong ô: «Tên thuốc: ….»"""
    return f"{ten_hien(h)}: {h['cau'].rstrip('.')}."


def _ngay_vn(s: str) -> str:
    return "/".join(reversed(s.split("-")))


@functools.lru_cache(maxsize=512)
def _mau_ten(ten: str) -> re.Pattern[str]:
    return re.compile(r"(?i)(?<![\w-])" + re.escape(ten) + r"(?![\w])")


def thuoc_trong(van_ban: str, hs: dict[str, dict]) -> list[dict]:
    """Thuốc có hồ sơ được nhắc trong đoạn, theo thứ tự xuất hiện: {khoa, ten, cung_nhom, phu_dinh}."""
    ra = []
    for k, h in hs.items():
        cung = set(h.get("cung_nhom") or [])
        cho = [(m.start(), -len(t), t) for t in (h["ten"], *h.get("ten_khac", []), *cung) if (m := _mau_ten(t).search(van_ban))]
        if cho:
            vt, _, t = min(cho)
            ra.append({"khoa": k, "ten": t, "cung_nhom": t in cung, "phu_dinh": bool(RE_PHU_DINH.search(van_ban[:vt])), "vt": vt})
    return sorted(ra, key=lambda x: x["vt"])


def goi_y(it: dict, hs: dict[str, dict], toi_da: int = TOI_DA_CAU) -> list[dict]:
    """Câu nhãn để người soạn cân nhắc: thuốc ở tiêu đề trước, rồi thuốc ở việc cần làm; thuốc bị nhắc để tránh xếp cuối."""
    ds: dict[str, dict] = {}
    for uu, o in enumerate(("title", "action")):
        for t in thuoc_trong(str(it.get(o) or ""), hs):
            ds.setdefault(t["khoa"], {**t, "uu": uu})
    return sorted(ds.values(), key=lambda t: (t["phu_dinh"], t["uu"], t["vt"]))[:toi_da]


# ───────────────────────── bảng chứng cứ ─────────────────────────
def _nap_cu(ten: str):
    """Nạp công cụ cùng thư mục, không phụ thuộc PYTHONPATH."""
    khoa = "_oat_" + ten
    if khoa in sys.modules:
        return sys.modules[khoa]
    sp = importlib.util.spec_from_file_location(khoa, Path(__file__).resolve().parent / f"{ten}.py")
    mod = importlib.util.module_from_spec(sp)
    sys.modules[khoa] = mod
    sp.loader.exec_module(mod)
    return mod


def doc_kho(dash: Path) -> tuple[list[dict], list[str]]:
    """(mọi mục của các bảng hiện hành, bảng không đọc được)."""
    nq = _nap_cu("kiem_nhat_quan_lien_bang")
    muc, hong = [], []
    for f in nq.ban_hien_hanh(dash):
        try:
            muc += nq.doc_bang(f)
        except (OSError, ValueError) as e:
            hong.append(f"{f.name}: {e}")
    return muc, hong


def thieu_o(muc: list[dict]) -> list[dict]:
    return [m for m in muc if m["decision"] == "apply" and not m["safety"]]


def cau_lech(muc: list[dict], hs: dict[str, dict]) -> list[dict]:
    """Ô do máy soạn đang mang câu «Tên thuốc: …» khác câu hiện hành trong sổ."""
    ra = []
    for m in muc:
        o = m["safety"]
        if not (RE_THEO_NHAN.search(o) and RE_DAU_MAY.search(o)):
            continue
        for k, h in hs.items():
            if re.search(r"(?:^|\. )" + re.escape(ten_hien(h) + ": "), o) and cau(h) not in o:
                ra.append({"khoa": k, "bang": m["bang"], "id": m["id"]})
    return ra


# ───────────────────────── điền ô có kiểm ─────────────────────────
def _so(s: str) -> set[str]:
    return {x.replace(",", ".") for x in _SO.findall(s)}


def soat_o(o: str, it: dict, hs: dict[str, dict]) -> list[str]:
    """Lý do một ô không được ghi; rỗng ⇒ đạt."""
    loi = []
    if not RE_DAU_MAY.search(o):
        loi.append("thiếu dấu «máy soạn DD/MM/YYYY, chưa qua người kiểm»")
    if len(o.split()) > TOI_DA_CHU:
        loi.append(f"dài {len(o.split())} từ (tối đa {TOI_DA_CHU})")
    rieng, dung = RE_DAU_MAY.sub("", o), 0
    for h in hs.values():
        if cau(h) in rieng:
            rieng, dung = rieng.replace(cau(h), " "), dung + 1
        elif re.search(r"(?:^|\. )" + re.escape(ten_hien(h) + ": "), rieng):
            loi.append(f"câu của «{h['ten']}» khác câu trong sổ nhãn")
    if dung > TOI_DA_CAU:
        loi.append(f"mang {dung} câu nhãn (tối đa {TOI_DA_CAU})")
    if bool(dung) != bool(RE_THEO_NHAN.search(o)):
        loi.append("ghi nguồn không khớp: có câu nhãn thì phải ghi «Theo nhãn thuốc FDA», không có thì không được ghi")
    muc = " ".join(str(v) for v in di_chu({k: v for k, v in it.items() if k != "safety"}))
    la = sorted(_so(rieng) - _so(muc))
    if la:
        loi.append("con số không có trong mục: " + ", ".join(la))
    return loi


def di_chu(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from di_chu(v)
    elif isinstance(o, list):
        for v in o:
            yield from di_chu(v)
    elif o is not None:
        yield o


def dien_bang(html: str, ke_hoach: dict[str, str], hs: dict[str, dict], phan_tich) -> tuple[str, list[str]]:
    """(bản mới, lỗi). Chỉ thêm khoá `safety` (hoặc điền khoá đang rỗng) cho đúng các mục trong kế hoạch; đọc lại như trình duyệt rồi so từng lá."""
    tc = _nap_cu("thay_chu_hang_loat")
    truoc = phan_tich(html)
    vi_tri = {it.get("id"): (i, it) for i, it in enumerate(truoc["items"])}
    loi: list[str] = []
    cho = {}
    for ma, o in ke_hoach.items():
        if ma not in vi_tri:
            loi.append(f"{ma}: không có mục này")
            continue
        i, it = vi_tri[ma]
        if it.get("decision") != "apply":
            loi.append(f"{ma}: không phải mục «Áp dụng»")
        elif str(it.get("safety") or "").strip():
            loi.append(f"{ma}: ô an toàn đã có chữ, không ghi đè")
        else:
            loi += [f"{ma}: {x}" for x in soat_o(o, it, hs)]
            cho[i] = o
    if loi:
        return html, loi
    chen = []
    chuoi = {d: (a, b) for a, b, d in tc.chuoi_chu(html)}
    for i, o in cho.items():
        if ("items", i, "safety") in chuoi:
            a, b = chuoi["items", i, "safety"]
            chen.append((a, b, html[a] + tc._viet(o, html[a]) + html[a]))
        else:
            b = chuoi["items", i, "decision"][1]
            chen.append((b, b, ', safety:"' + tc._viet(o, '"') + '"'))
    moi = html
    for a, b, t in sorted(chen, reverse=True):
        moi = moi[:a] + t + moi[b:]
    sau = phan_tich(moi)
    mong = json.loads(json.dumps(truoc))
    for i, o in cho.items():
        mong["items"][i]["safety"] = o
    if sau != mong:
        return html, ["bản mới khác bản cũ ở chỗ ngoài ô an toàn, không ghi"]
    return moi, []


def dien(ke_hoach: list[dict], dash: Path, hs: dict[str, dict], phan_tich=None) -> tuple[list[dict], list[str]]:
    """(bảng sẽ ghi theo khuôn của `thay_chu_hang_loat.ghi`, lỗi)."""
    tc = _nap_cu("thay_chu_hang_loat")
    phan_tich = phan_tich or tc._cong()[1].phan_tich_data_chat
    theo: dict[str, dict[str, str]] = collections.defaultdict(dict)
    loi, kq = [], []
    for x in ke_hoach:
        ten = Path(str(x["b"])).name
        ten = ten if ten.endswith(".html") else ten + ".html"
        ten = next((t for t in (ten, "WebDashboard_" + ten, "WebDashboard_EBM_" + ten, "WebDashboard_EBM_VanDeCuThe_" + ten) if (dash / t).is_file()), ten)
        if x["id"] in theo[ten]:
            loi.append(f"{ten} {x['id']}: khai hai lần")
        theo[ten][x["id"]] = str(x["safety"]).strip()
    for ten, muc in sorted(theo.items()):
        p = dash / ten
        if not p.is_file():
            loi.append(f"{ten}: không thấy bảng")
            continue
        tho = p.read_bytes()
        html = tho.decode("utf-8")
        try:
            moi, e = dien_bang(html, muc, hs, phan_tich)
        except ValueError as exc:
            moi, e = html, [f"không đọc được như trình duyệt ({exc})"]
        loi += [f"{ten} {x}" for x in e]
        kq.append({"tep": str(p), "ten": ten, "cu": tc.bam(tho), "moi": tc.bam(moi.encode("utf-8")), "html": moi, "goc": html,
                   "doi": [{"duong": ["items", i, "safety"]} for i in muc]})
    return kq, loi


# ───────────────────────── nhãn hiện hành ─────────────────────────
def chuan(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("‑", "-").replace("–", "-")).strip().lower()


def chu_nhan(r: dict, o: tuple[str, ...] = O_NHAN) -> str:
    return chuan(" ".join(" ".join(r.get(k) or []) for k in o))


def bam_o(r: dict, o: str) -> str:
    t = chu_nhan(r, (o,))
    if re.fullmatch(r"(?:boxed )?warnings?:?", t):                 # chỉ có tiêu đề, không có chữ: nhãn không có cảnh báo đóng khung
        return ""
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:16] if t else ""


def _tai(tham: str, lan: int = 3) -> dict | None:
    """Hỏi openFDA. None = nhãn không còn (404); lỗi mạng ⇒ ném lỗi, không coi là «không đổi»."""
    loi: Exception | None = None
    for i in range(lan):
        try:
            yc = urllib.request.Request("https://api.fda.gov/drug/label.json?" + tham, headers={"User-Agent": "ebm-copilot/1.0"})
            with urllib.request.urlopen(yc, timeout=45) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            loi = e
        except (OSError, ValueError) as e:
            loi = e
        time.sleep(1.5 * (i + 1))
    raise OSError(f"openFDA không trả lời ({loi})")


def _tim(set_id: str) -> str:
    return "search=" + urllib.parse.quote(f'set_id:"{set_id}"')


def hoi_ngay(set_id: str) -> str | None:
    """Ngày hiệu lực của nhãn hiện hành (YYYY-MM-DD); None = nhãn đã gỡ."""
    d = _tai(_tim(set_id) + "&count=effective_time")
    if d is None:
        return None
    t = max(x["time"] for x in d["results"])
    return f"{t[:4]}-{t[4:6]}-{t[6:8]}"


def hoi_nhan(set_id: str) -> dict | None:
    d = _tai(_tim(set_id) + "&limit=1")
    return d["results"][0] if d else None


def nhan_hang(r: dict) -> bool | None:
    """True = nhãn của hãng sản xuất · False = nhãn đóng gói lại · None = openFDA không khai (không đoán)."""
    o = r.get("openfda") or {}
    return bool((o.get("is_original_packager") or [False])[0]) if o else None


def _ten_hang(r: dict) -> str:
    return ((r.get("openfda") or {}).get("manufacturer_name") or [""])[0]


def tim_nhan_hang(r: dict, tai=_tai) -> list[dict]:
    """Nhãn hãng cùng bộ hoạt chất, cùng đường dùng, cùng loại (kê đơn hay không) với nhãn `r`, mới nhất đứng trước.

    Biệt dược (hồ sơ NDA, BLA): nhãn cùng số đăng ký đứng trên mọi nhãn khác, vì đó chính là nhãn mà bản đóng gói lại chép;
    nhãn thuốc gốc có thể thiếu chỉ định và cập nhật sau. Thuốc gốc (ANDA): lấy nhãn hãng mới nhất."""
    o = r.get("openfda") or {}
    chat, duong, loai = o.get("substance_name") or [], o.get("route") or [], o.get("product_type") or []
    if not chat or not duong:
        return []
    dk = [f'openfda.substance_name.exact:"{c}"' for c in chat] + [f'openfda.route.exact:"{duong[0]}"', "openfda.is_original_packager:true"]
    dk += [f'openfda.product_type.exact:"{loai[0]}"'] if loai else []
    so = [x for x in o.get("application_number") or [] if x.startswith(("NDA", "BLA"))]
    for them in ([f'openfda.application_number.exact:"{so[0]}"'] if so else [], []):
        d = tai("search=" + urllib.parse.quote(" AND ".join(dk + them)) + "&sort=effective_time:desc&limit=25")
        ds = [x for x in (d or {}).get("results", []) if set((x.get("openfda") or {}).get("substance_name") or []) == set(chat) and nhan_hang(x)]
        if ds:
            return sorted(ds, key=lambda x: x["effective_time"], reverse=True)
    return []


def ccd_lon(r: dict) -> list[str]:
    """Nhóm chống chỉ định lớn mà mục chống chỉ định của nhãn nêu."""
    t = chu_nhan(r, ("contraindications", "do_not_use"))
    return [n for n, (nhan, _) in CCD_LON.items() if re.search(nhan, t)]


def bo_sot(h: dict, nhom: list[str]) -> list[str]:
    """Nhóm nhãn có nêu mà câu chưa nêu, trừ nhóm đã ghi lý do ở `khong_neu`."""
    return [n for n in nhom if n not in h.get("khong_neu", {}) and not re.search(CCD_LON[n][1], h["cau"])]


def de_doc_nham(cau_vi: str) -> list[str]:
    """Vế nêu tác hại đứng liền sau danh sách chống chỉ định mà không có chữ «có thể gây»."""
    ve = [x.strip() for x in cau_vi.split(";")]
    return [b for a, b in zip(ve, ve[1:]) if "chống chỉ định" in a and not RE_SAU_CCD.match(b)]


def _bo_gach(s: str) -> str:
    """«deep-vein», «second- or third- degree»: mỗi hãng đặt dấu gạch nối một kiểu, chữ thì như nhau."""
    return re.sub(r"[\s-]+", " ", s)


def soat_nhan(h: dict, r: dict) -> list[str]:
    """Những gì của câu đang dùng không còn đúng với nhãn mới."""
    t, ra = chu_nhan(r), [f"dễ đọc nhầm thành chống chỉ định: «{x}»" for x in de_doc_nham(h["cau"])]
    ra += [f"không còn cụm «{q}»" for q in h["can_cu"] if not any(_bo_gach(chuan(x)) in _bo_gach(t) for x in q.split("|"))]
    chu = re.sub(r"[A-Z]{2,}[\w*:-]*\d[\w*:]*", "", h["cau"])                 # CYP2C19, HLA-B*58:01: mã, không phải con số
    ra += [f"không còn số {s}" for s in sorted(set(_SO.findall(chu)))
           if not re.search(r"(?<!\d)" + re.escape(s.replace(",", ".")) + r"(?!\d)", t)]
    ra += [f"chưa nêu chống chỉ định của nhãn: {n}" for n in bo_sot(h, ccd_lon(r))]
    ra += [f"{nhan} đã đổi chữ" for o, k, nhan in (("boxed_warning", "hop_den", "cảnh báo đóng khung"), ("contraindications", "chong_chi_dinh", "chống chỉ định"))
           if bam_o(r, o) != h["nhan"][k]]
    return ra


def kiem_nhan(hs: dict[str, dict], ngay=hoi_ngay, nhan=hoi_nhan, luong: int = 4) -> dict:
    """{doi: {khoá: {ngay, thay}}, go: [...], hong: [...]}; nhãn đổi ngày mà câu còn đủ căn cứ thì `thay` rỗng."""
    def mot(kv):
        k, h = kv
        try:
            n = ngay(h["nhan"]["set_id"])
            if n is None:
                return k, "go", None
            if n == h["nhan"]["ngay"]:
                return k, "nguyen", None
            r = nhan(h["nhan"]["set_id"])
            return (k, "go", None) if r is None else (k, "doi", {"ngay": n, "thay": soat_nhan(h, r)})
        except (OSError, ValueError, KeyError, IndexError):
            return k, "hong", None
    ra: dict = {"doi": {}, "go": [], "hong": []}
    with ThreadPoolExecutor(luong) as ex:
        for k, loai, x in ex.map(mot, hs.items()):
            if loai == "doi":
                ra["doi"][k] = x
            elif loai != "nguyen":
                ra[loai].append(k)
    return ra


def _mat_can_cu(h: dict, r: dict) -> list[str]:
    """Điều của câu không còn đúng với nhãn `r`; đổi chữ mà câu vẫn đủ căn cứ thì không tính."""
    return [x for x in soat_nhan(h, r) if not x.endswith("đã đổi chữ")]


def _ghi_nhan(h: dict, r: dict, hang: str = "") -> None:
    """Chép dấu của nhãn `r` vào hồ sơ. `hang` = tên hãng đọc trên nhãn khi openFDA không khai."""
    t, o = r["effective_time"], r.get("openfda") or {}
    h["nhan"].update(ngay=f"{t[:4]}-{t[4:6]}-{t[6:8]}", hop_den=bam_o(r, "boxed_warning"), chong_chi_dinh=bam_o(r, "contraindications"), ccd_lon=ccd_lon(r))
    for k, nguon in (("ten", "brand_name"), ("hoat_chat", "generic_name"), ("loai", "product_type")):
        if o.get(nguon):
            h["nhan"][k] = o[nguon][0].lower()
    if o.get("route"):
        h["nhan"]["duong_dung"] = ", ".join(x.lower() for x in sorted(o["route"]))
    if hang or _ten_hang(r):
        h["nhan"].update(hang=hang or _ten_hang(r), nhan_goc=bool(hang) or bool(nhan_hang(r)))


def con_dong_goi_lai(hs: dict[str, dict]) -> list[str]:
    """Thuốc mà sổ chưa ghi là đang dùng nhãn hãng."""
    return [k for k, h in hs.items() if not h["nhan"].get("nhan_goc")]


def doi_nhan_goc(viec_doi: list[str], tep: Path = TEP, ghi: bool = False, nhan=hoi_nhan, tim=tim_nhan_hang, luong: int = 4) -> list[str]:
    """Đổi nhãn đóng gói lại sang nhãn hãng mới nhất. Không chọn nhãn cũ hơn chỉ vì nó hợp câu đang có: nhãn mới nhất làm câu mất căn cứ thì báo."""
    d = json.loads(tep.read_text(encoding="utf-8"))
    chon: dict[str, tuple[str, str]] = {}
    for x in viec_doi or con_dong_goi_lai(d["thuoc"]):
        k, _, sau = x.partition("=")
        ma, _, hang = sau.partition("@")
        chon[k] = (ma.strip(), hang.strip())

    def mot(kv: tuple[str, tuple[str, str]]) -> tuple[str, str, dict | None, str]:
        k, (ma, hang) = kv
        if k not in d["thuoc"]:
            return k, f"✗ {k}: không có trong sổ", None, ""
        h = d["thuoc"][k]
        try:
            r = nhan(ma or h["nhan"]["set_id"])
            if r is None:
                return k, f"✗ {k}: nhãn đã gỡ, chọn mã nhãn khác", None, ""
            if not nhan_hang(r) and not hang:
                if ma:
                    return k, f"✗ {k}: {ma} " + ("là nhãn đóng gói lại" if nhan_hang(r) is False else "openFDA không khai hãng, đọc nhãn rồi ghi thêm @<tên hãng>"), None, ""
                ds = tim(r)
                if not ds:
                    return k, f"⚪ {k}: chưa tìm được nhãn hãng (đang dùng nhãn của {_ten_hang(r) or 'hãng không khai'})", None, ""
                r = ds[0]
        except (OSError, ValueError, KeyError, IndexError) as e:
            return k, f"⚪ {k}: không hỏi được ({type(e).__name__})", None, ""
        ten = f"{hang or _ten_hang(r)}, {_ngay_vn('-'.join((r['effective_time'][:4], r['effective_time'][4:6], r['effective_time'][6:8])))}"
        con = _mat_can_cu(h, r)
        if con:
            return k, f"🛎 {k}: phải đọc nhãn {r['set_id']} ({ten}) — " + "; ".join(con), None, ""
        return k, f"✓ {k}: {ten}", r, hang

    with ThreadPoolExecutor(luong) as ex:
        kq = list(ex.map(mot, chon.items()))
    for k, _, r, hang in kq:
        if r is not None:
            d["thuoc"][k]["nhan"]["set_id"] = r["set_id"]
            _ghi_nhan(d["thuoc"][k], r, hang)
    if ghi:
        _ghi_so(d, tep)
    return [x[1] for x in kq]


def _ghi_so(d: dict, tep: Path) -> None:
    tam = tep.with_suffix(f".{os.getpid()}.tam")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, tep)


def chot_nhan(khoa: list[str], tep: Path = TEP, nhan=hoi_nhan) -> list[str]:
    """Sau khi đọc nhãn mới và sửa câu: ghi ngày và băm mới. Câu còn cụm hay số không có trong nhãn, hoặc bỏ sót chống chỉ định lớn ⇒ từ chối."""
    d = json.loads(tep.read_text(encoding="utf-8"))
    ra = []
    for k in khoa:
        if k not in d["thuoc"]:
            ra.append(f"✗ {k}: không có trong sổ")
            continue
        h = d["thuoc"][k]
        r = nhan(h["nhan"]["set_id"])
        if r is None:
            ra.append(f"✗ {k}: nhãn đã gỡ, chọn mã nhãn khác")
            continue
        if nhan_hang(r) is False and not h["nhan"].get("nhan_goc"):
            ra.append(f"✗ {k}: nhãn đóng gói lại của {_ten_hang(r)}, đổi sang nhãn hãng trước (--nhan-goc {k})")
            continue
        con = _mat_can_cu(h, r)
        if con:
            ra.append(f"✗ {k}: " + "; ".join(con))
            continue
        _ghi_nhan(h, r, h["nhan"].get("hang", "") if h["nhan"].get("nhan_goc") and not nhan_hang(r) else "")
        ra.append(f"✓ {k}: nhãn {_ngay_vn(h['nhan']['ngay'])}")
    _ghi_so(d, tep)
    return ra


# ───────────────────────── ảnh chụp cho hòm việc, tự làm mới ở nền ─────────────────────────
def doc_anh(state: Path) -> dict | None:
    try:
        d = json.loads((state / TEN_ANH).read_text(encoding="utf-8"))
        return d if {"ngay", "thu_gan_nhat", "nhan", "thieu", "lech"} <= set(d) else None
    except (OSError, ValueError, TypeError):
        return None


def ghi_anh(dash: Path, state: Path, hom_nay: dt.date, hs: dict[str, dict] | None = None, **kw) -> dict:
    hs = hs or nap()
    muc, hong = doc_kho(dash)
    ds = thieu_o(muc)
    nhan = kiem_nhan(hs, **kw)
    cu = doc_anh(state)
    qua_nua = len(nhan["hong"]) * 2 > len(hs)
    for k in nhan["hong"]:                                       # hỏi hỏng thì giữ điều đã biết của lượt trước
        if cu and k in cu["nhan"]["doi"]:
            nhan["doi"][k] = cu["nhan"]["doi"][k]
    d = {"ngay": cu["ngay"] if qua_nua and cu else "" if qua_nua else hom_nay.isoformat(), "thu_gan_nhat": hom_nay.isoformat(),
         "so_thuoc": len(hs), "nhan": nhan, "bang_hong": hong, "ap_dung": sum(m["decision"] == "apply" for m in muc),
         "thieu": dict(collections.Counter(m["bang"] for m in ds).most_common()), "lech": cau_lech(muc, hs)}
    state.mkdir(parents=True, exist_ok=True)
    tam = state / f"{TEN_ANH}.{os.getpid()}.tam"
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tam, state / TEN_ANH)
    return d


def can_lam_moi(state: Path, hom_nay: dt.date) -> str:
    """Lý do phải hỏi lại; rỗng khi chưa cần. Máy không có thư mục state (CI, bản sao) ⇒ không hỏi."""
    if not state.is_dir():
        return ""
    a = doc_anh(state)
    if a is None:
        return "chưa hỏi lần nào"
    lan = dt.date.fromisoformat(a["thu_gan_nhat"])
    return f"lần hỏi gần nhất {_ngay_vn(a['thu_gan_nhat'])}" if (hom_nay - lan).days >= (1 if a["nhan"]["hong"] else HAN_HOI_NGAY) else ""


def phong_nen(spawner=None) -> bool:
    """Phóng `--ghi` tách nền; khoá 30 phút. Test và máy tắt bằng biến môi trường thì không phóng."""
    if spawner is None and (os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("EBM_KHONG_PHONG_NEN")):
        return False
    khoa = Path.home() / ".claude" / "ebm-khoa" / "o-an-toan-thuoc.khoa"
    try:
        if khoa.exists() and time.time() - khoa.stat().st_mtime < 1800:
            return False
        khoa.parent.mkdir(parents=True, exist_ok=True)
        khoa.write_text(str(os.getpid()), encoding="utf-8")
        kw = {"creationflags": 0x00000008 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
        (spawner or subprocess.Popen)([sys.executable, "-B", str(Path(__file__).resolve()), "--ghi"], cwd=str(GOC), stdin=subprocess.DEVNULL,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)
        return True
    except OSError:
        return False


def con_phai_doc(a: dict, hs: dict[str, dict]) -> dict[str, list[str]]:
    """Thuốc có nhãn mới làm câu mất căn cứ, trừ hồ sơ đã chốt theo đúng nhãn đó."""
    return {k: x["thay"] for k, x in a["nhan"]["doi"].items() if x["thay"] and k in hs and hs[k]["nhan"]["ngay"] != x["ngay"]}


def viec(state: Path, hom_nay: dt.date) -> tuple[list[tuple[int, str, str, str]], list[str], list[str]]:
    """(việc, dòng ⓘ, dòng ⚪) cho hòm việc. Chỉ đọc ảnh chụp."""
    lenh = "python3 tools/o_an_toan_thuoc.py"
    try:
        hs = nap()
    except (OSError, ValueError, KeyError) as e:
        return [], [], [f"câu an toàn theo nhãn thuốc — không đọc được sổ ({type(e).__name__})"]
    a = doc_anh(state)
    if a is None:
        return [], [], [f"câu an toàn theo nhãn thuốc — chưa hỏi nhãn lần nào ({lenh} --ghi)"]
    ra, chua = [], []
    doc, go = con_phai_doc(a, hs), [k for k in a["nhan"]["go"] if k in hs]
    if doc:
        dau = "; ".join(hs[k]["ten"] + ": " + doc[k][0] for k in list(doc)[:3])
        ra.append((1, "🛎", f"Nhãn FDA của {len(doc)} thuốc đã đổi, câu an toàn phải đọc lại ({dau}): "
                   "đọc nhãn, sửa sync/an-toan-thuoc-nhan.json, chạy --chot-nhan", lenh + " --chot-nhan " + " ".join(list(doc)[:5])))
    if go:
        ra.append((2, "🛎", f"{len(go)} nhãn FDA đã gỡ ({', '.join(go[:5])}): chọn nhãn khác cùng hoạt chất, cùng đường dùng", lenh))
    if lai := con_dong_goi_lai(hs):
        ra.append((2, "🛎", f"{len(lai)} câu an toàn đang dựa trên nhãn đóng gói lại, có thể cũ hơn nhãn hãng ({', '.join(lai[:5])}): đổi sang nhãn hãng, "
                   "câu mất căn cứ thì đọc nhãn rồi trình bác sĩ sửa", lenh + " --nhan-goc"))
    if a["lech"]:
        ra.append((1, "🛎", f"{len(a['lech'])} ô an toàn còn chép câu cũ của {len({x['khoa'] for x in a['lech']})} thuốc: thay bằng câu hiện hành "
                   "(tools/thay_chu_hang_loat.py)", lenh))
    n = sum(a["thieu"].values())
    if n:
        ra.append((2, "🛎", f"{n}/{a['ap_dung']} mục «Áp dụng» chưa có ô an toàn, ở {len(a['thieu'])} bảng: đọc mục, soạn ô, ghi bằng --dien", lenh))
    if not a["ngay"] or (hom_nay - dt.date.fromisoformat(a["ngay"])).days > HAN_ANH_NGAY:
        chua.append("nhãn thuốc FDA — " + (f"lần hỏi được gần nhất {_ngay_vn(a['ngay'])}" if a["ngay"] else "chưa hỏi được"))
    elif a["nhan"]["hong"]:
        chua.append(f"nhãn thuốc FDA — {len(a['nhan']['hong'])}/{a['so_thuoc']} thuốc không hỏi được")
    if a["bang_hong"]:
        chua.append(f"ô an toàn — {len(a['bang_hong'])} bảng không đọc được")
    return ra, [f"Câu an toàn của {a['so_thuoc']} thuốc theo nhãn FDA: {len(a['nhan']['doi'])} nhãn có bản mới, {len(doc)} câu phải đọc lại; "
                f"{n} mục «Áp dụng» còn thiếu ô an toàn"], chua


# ───────────────────────── in ra ─────────────────────────
def in_thuoc(ten: str, hs: dict[str, dict]) -> int:
    ds = thuoc_trong(ten, hs)
    if not ds:
        print(f"Chưa có câu an toàn cho «{ten}». Đây không phải lời khẳng định thuốc an toàn.")
        return 0
    for t in ds:
        h = hs[t["khoa"]]
        print(cau(h))
        if t["cung_nhom"]:
            print(f"   ⚠ «{t['ten']}» cùng nhóm nhưng không phải thuốc của nhãn này: đọc nhãn thuốc đang kê trước khi dùng câu.")
        n = h["nhan"]
        if not n.get("nhan_goc"):
            print("   ⚠ Đây là nhãn đóng gói lại, có thể cũ hơn nhãn của hãng sản xuất.")
        print(f"   Nhãn FDA {n['ten']} ({n['duong_dung'] or 'đường dùng không khai'}), {_ngay_vn(n['ngay'])}: "
              f"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={n['set_id']}" + (" · có cảnh báo đóng khung" if n["hop_den"] else ""))
    print("Máy soạn từ nhãn, chưa qua người kiểm. Cần bác sĩ kiểm chứng.")
    return 0


def in_thieu(ds: list[dict], hs: dict[str, dict], chi_tiet: bool) -> None:
    if not chi_tiet:
        dem = collections.Counter(m["bang"] for m in ds)
        nang = {m["bang"] for m in ds if any(hs[t["khoa"]]["nhan"]["hop_den"] and not t["phu_dinh"] for t in goi_y(m, hs))}
        for b, n in sorted(dem.items(), key=lambda x: (x[0] not in nang, -x[1])):
            print(f"  {'🔴' if b in nang else '🟠'} {n:>3} mục · {b}")
        print("🔴 = có thuốc mang cảnh báo đóng khung. Xem từng mục: thêm tên bảng vào lệnh.")
        return
    for m in ds:
        print(f"\n● {m['id']} {m['title']}\n   Việc cần làm: {m['action'][:400]}")
        for t in goi_y(m, hs):
            print(f"   {'(mục nhắc để tránh) ' if t['phu_dinh'] else ''}{'(cùng nhóm) ' if t['cung_nhom'] else ''}{cau(hs[t['khoa']])}")
    print("\nĐọc mục trước khi dùng câu nhãn: mục chỉ nhắc tên thuốc mà không khuyên dùng thì viết câu riêng của mục.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Ô an toàn của mục «Áp dụng»: chỗ thiếu, câu theo nhãn thuốc, điền có kiểm, nhãn có đổi không")
    ap.add_argument("bang", nargs="*", help="tên bảng (một phần tên cũng được)")
    ap.add_argument("--dash", help="thư mục bảng (mặc định EBM-Dashboards/)")
    ap.add_argument("--state", help="thư mục ảnh chụp (mặc định state/)")
    ap.add_argument("--thuoc", help="in câu an toàn của thuốc")
    ap.add_argument("--dien", help="tệp JSON kế hoạch điền ô (mặc định chạy khô)")
    ap.add_argument("--ap-dung", action="store_true", help="ghi thật, phải kèm --ma của lượt chạy khô")
    ap.add_argument("--ma", help="mã kế hoạch in ra ở lượt chạy khô")
    ap.add_argument("--luu", help="kho sao lưu (mặc định ~/.ebm-csdl)")
    ap.add_argument("--chot-nhan", nargs="+", metavar="KHOÁ", help="ghi ngày nhãn mới sau khi đã đọc")
    ap.add_argument("--nhan-goc", nargs="*", metavar="KHOÁ", help="đổi nhãn đóng gói lại sang nhãn hãng (mặc định chạy khô, --ap-dung mới ghi)")
    ap.add_argument("--ghi", action="store_true", help="hỏi nhãn, đo kho và ghi ảnh chụp")
    ap.add_argument("--kiem", action="store_true", help="có cần hỏi lại không (mã 1 = cần)")
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ghi ở nền")
    a = ap.parse_args(argv)
    dash = Path(a.dash) if a.dash else GOC / "EBM-Dashboards"
    state = Path(a.state) if a.state else GOC / "state"
    if a.phong_nen:
        print("Đã phóng nền." if phong_nen() else "Không phóng nền (đang có lượt khác hoặc bị tắt).")
        return 0
    if a.kiem:
        ly_do = can_lam_moi(state, dt.date.today())
        print(f"Cần hỏi lại nhãn: {ly_do}." if ly_do else "Chưa cần hỏi lại, hoặc máy này không có thư mục state.")
        return 1 if ly_do else 0
    try:
        hs = nap()
        if a.thuoc:
            return in_thuoc(a.thuoc, hs)
        if a.chot_nhan:
            kq = chot_nhan(a.chot_nhan)
            print("\n".join(kq))
            return 3 if any(x.startswith("✗") for x in kq) else 0
        if a.nhan_goc is not None:
            kq = doi_nhan_goc(a.nhan_goc, ghi=a.ap_dung)
            print("\n".join(kq))
            dem = collections.Counter(x[0] for x in kq)
            print(f"{'Đã đổi' if a.ap_dung else 'Chạy khô, sẽ đổi'} {dem['✓']} nhãn · {dem['🛎']} phải đọc · {dem['⚪']} chưa tìm được hoặc không hỏi được · {dem['✗']} khai sai")
            return 3 if dem["✗"] else 0
        if not dash.is_dir():
            print(f"⚪ Không đo được: không có thư mục {dash}")
            return 2
        if a.ghi:
            d = ghi_anh(dash, state, dt.date.today(), hs)
            for k, x in d["nhan"]["doi"].items():
                print(f"{'🛎' if x['thay'] else 'ⓘ'} {hs[k]['ten']}: nhãn mới {_ngay_vn(x['ngay'])}" + (" — " + "; ".join(x["thay"]) if x["thay"] else ", câu còn đủ căn cứ"))
            print(f"Đã hỏi {d['so_thuoc']} nhãn: {len(d['nhan']['doi'])} có bản mới, {len(d['nhan']['go'])} đã gỡ, {len(d['nhan']['hong'])} không hỏi được · "
                  f"{sum(d['thieu'].values())}/{d['ap_dung']} mục «Áp dụng» thiếu ô an toàn · {len(d['lech'])} ô chép câu cũ")
            return 2 if not d["ngay"] else 0
        if a.dien:
            return _lenh_dien(Path(a.dien), dash, hs, a)
        muc, hong = doc_kho(dash)
    except (OSError, ValueError, KeyError) as exc:
        print(f"⚪ Không đo được: {exc}")
        return 2
    ds = [m for m in thieu_o(muc) if not a.bang or any(b.lower() in m["bang"].lower() for b in a.bang)]
    in_thieu(ds, hs, bool(a.bang))
    print(f"\n{len(ds)} mục «Áp dụng» thiếu ô an toàn ở {len({m['bang'] for m in ds})} bảng.")
    for h in hong:
        print(f"⚪ Không đọc được {h}")
    return 2 if hong else 0


def _lenh_dien(tep: Path, dash: Path, hs: dict[str, dict], a) -> int:
    tc = _nap_cu("thay_chu_hang_loat")
    kh = json.loads(tep.read_text(encoding="utf-8"))
    kq, loi = dien(kh, dash, hs)
    if loi:
        print("\n".join("✗ " + x for x in loi[:60]))
        print(f"🔴 {len(loi)} lỗi, chưa ghi gì.")
        return 3
    ma = tc.ma_ke_hoach(kq)
    print(f"{len(kh)} ô ở {len(kq)} bảng đạt mọi phép kiểm. Mã kế hoạch: {ma}")
    if not a.ap_dung:
        print(f"Chạy khô, chưa ghi. Ghi thật: thêm --ap-dung --ma {ma}")
        return 0
    if a.ma != ma:
        print("🔴 Mã không khớp lượt chạy khô (bảng hoặc kế hoạch đã đổi): đọc lại rồi chạy lại.")
        return 3
    with ThreadPoolExecutor(4) as ex:
        hong = [f"{k['ten']}: {x}" for k, x in zip(kq, ex.map(lambda k: tc.cong_dat(k["goc"], k["html"], k["ten"]), kq)) if x]
    if hong:
        print("\n".join("✗ " + x for x in hong) + "\n🔴 Cổng liêm chính không đạt, chưa ghi gì.")
        return 3
    luu = tc.ghi(kq, f"điền {len(kh)} ô an toàn", ma, Path(a.luu) if a.luu else tc.KHO_LUU)
    print(f"✓ Đã ghi {len(kq)} bảng. Sao lưu: {luu}\n  Trả lại: python3 tools/thay_chu_hang_loat.py --hoan-tac {luu}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
