#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mach_chung_cu.py — MẠCH SUY LUẬN của một khuyến cáo: từ câu hỏi tới việc làm, qua tám phòng của hệ chứng cứ (bác sĩ 27/12/2026:
«Nhìn vào sơ đồ chưa thấy được vấn đề một cách liền mạch và tính tư duy ở đây»).

Mỗi bước là một câu hỏi, câu trả lời ngắn, căn cứ chép từ bảng chứng cứ, và «vì vậy» dẫn sang bước sau. Chữ y khoa lấy NGUYÊN từ bảng
đã qua cổng; máy chỉ viết câu nối theo luật cố định ở đây. CHỈ ĐỌC: không đổi quyết định hay mức chứng cứ. Thiếu số đo thì bước đó
mang `chua_biet`, không bao giờ `on`. Bước nào hệ còn làm được cho rõ hơn thì mang `lam`: đó là việc phải giao, làm xong đo lại đúng
bước đó (bác sĩ 27/12/2026: «Vận hành một cách liền mạch hay quy trình làm việc khép kín»).

  python3 tools/mach_chung_cu.py <khoá chủ đề> [ITEM-xx] [--goc <cây chính>]     # in mạch ra chữ
Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_O_DAY = Path(__file__).resolve().parent
QUYET = {"apply": "Nên áp dụng", "consider": "Cân nhắc từng người", "notyet": "Chưa nên làm"}
MUC = {"high": ("Tin cậy cao", "dựa được vào kết quả này để tư vấn."),
       "mod": ("Tin cậy vừa", "dùng được để tư vấn, nhưng nói rõ độ lớn của lợi ích còn có thể đổi khi có nghiên cứu tốt hơn."),
       "low": ("Tin cậy thấp", "không quyết chỉ bằng kết quả này; so thêm với cách khác và nguyện vọng của người bệnh."),
       "vlow": ("Tin cậy rất thấp", "kết quả chỉ để tham khảo, chưa đủ để dựa vào."),
       "na": ("Nguồn không chấm mức GRADE", "xét sức nặng bằng loại nguồn và kết quả ở trên; không có mức không có nghĩa là yếu.")}
CO_SO = {"official-classification": "bảng phân loại chính thức", "drug-label": "nhãn thuốc", "contraindication": "chống chỉ định", "guideline-strong-rec": "khuyến cáo mạnh của hướng dẫn",
         "guideline-explicit-criteria": "tiêu chí cụ thể trong hướng dẫn"}
PHAN_PICO = {"P": "người bệnh", "I": "cách can thiệp", "C": "nhóm so sánh", "O": "kết cục"}


def _nap(ten: str) -> Any:
    sp = importlib.util.spec_from_file_location(f"_{ten}_cho_mach", _O_DAY / f"{ten}.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = m
    sp.loader.exec_module(m)
    return m


XM = _nap("so_xac_minh_nguon")  # một luật duy nhất về hạn kiểm rút bài
_NHO: Dict[str, Tuple[float, Any]] = {}


def _json(p: Path) -> Any:
    """Đọc JSON, nhớ theo giờ sửa tệp: sổ xác minh có hơn mười bảy nghìn dòng."""
    try:
        gio = p.stat().st_mtime
        if _NHO.get(str(p), (None,))[0] != gio:
            _NHO[str(p)] = (gio, json.loads(p.read_text(encoding="utf-8")))
        return _NHO[str(p)][1]
    except (OSError, ValueError):
        return None


def doc_bang(p: Path) -> Optional[Dict[str, Any]]:
    """Khối DATA của một bảng, bóc bằng bộ đọc chung của hệ."""
    try:
        gio = p.stat().st_mtime
        if _NHO.get(str(p), (None,))[0] != gio:
            d = _nap("build_ban_doc_chung_cu").extract_data(p.read_text(encoding="utf-8"))
            _NHO[str(p)] = (gio, d if isinstance(d, dict) and isinstance(d.get("items"), list) else None)
        return _NHO[str(p)][1]
    except (OSError, ValueError, SystemExit):
        return None


def _ngay(s: Any) -> str:
    m = re.match(r"(\d{4})-?(\d\d)-?(\d\d)", str(s or ""))
    return f"{m[3]}/{m[2]}/{m[1]}" if m else ""


def _chu(x: Any) -> str:
    return re.sub(r"\s+", " ", str(x or "")).strip()


def _buoc(phong: str, hoi: str, dap: str, tt: str, vi_vay: str, *than: Any, lam: str = "") -> Dict[str, Any]:
    """`lam`: việc hệ phải làm để khép bước này; rỗng khi bước đã rõ hoặc chỉ còn là điều người khám phải hỏi."""
    return {"phong": phong, "hoi": hoi, "dap": dap, "tt": tt, "vi_vay": vi_vay, "lam": lam, "than": [t if isinstance(t, list) else ["", t] for t in than if t and (not isinstance(t, list) or t[1])]}


def _moi(goc: Path, v: Dict[str, Any], it: Dict[str, Any]) -> Dict[str, Any]:
    hang, hoi, ban = _json(goc / "state" / "hang-cho-ban-noi-tiep.json"), "Có gì mới hơn làm đổi câu trả lời không?", _ngay(v.get("ngay"))
    quet = (v.get("truc") or {}).get("quet") or {}
    so = int(re.sub(r"\D", "", it["id"]) or 0)
    bai: Dict[str, Dict[str, Any]] = {}
    for p in (hang or {}).get("phieu") or []:
        if p.get("dashboard") == v["tep"]:
            for k in p.get("khoang_trong") or []:
                if so in (k.get("muc") or []):
                    bai.update({str(u.get("pmid")): u for u in k.get("ung_vien") or []})
    nen = f"Bảng đang dùng là bản ngày {ban}." if ban else ""
    if bai:
        return _buoc("quet", hoi, f"{len(bai)} bài mới chưa ai đọc", "luu_y", "Vì vậy đọc tiếp như câu trả lời tốt nhất hiện có, chưa phải câu trả lời cuối: phải đọc các bài này xem có đúng câu hỏi không.",
                     nen, *[["Bài chưa đọc", f"{_chu(u.get('tieu_de'))} ({_chu(u.get('loai'))}, {u.get('nam')}, PMID {m})"] for m, u in list(bai.items())[:4]],
                     lam=f"Đọc {len(bai)} bài mới (PMID {', '.join(list(bai)[:12])}), nói bài nào đúng câu hỏi và có làm đổi khuyến cáo không.")
    if quet.get("tt") == "du" and quet.get("ngay") and isinstance(hang, dict):
        return _buoc("quet", hoi, "Chưa thấy bài mới", "on", "Vì vậy lấy bảng đang dùng làm nền để xét tiếp.", nen, f"Tìm tới ngày {_ngay(quet['ngay'])}, máy không gom được bài mới nào cho riêng khuyến cáo này. Điều đó không chứng minh là không có.")
    return _buoc("quet", hoi, "Chưa biết", "chua_biet", "Vì vậy chưa được gọi khuyến cáo này là mới nhất.", nen, "Chưa có lượt tìm bài mới nào còn hạn cho vấn đề này.", lam="Tìm bài mới cho vấn đề này, ghi rõ đã tìm ở đâu và tới ngày nào.")


def _da_doi_chieu(goc: Path) -> Dict[str, Dict[str, Any]]:
    """Kết luận sau cùng cho từng cảnh báo; dòng hỏng bị bỏ, cảnh báo đó tính là chưa đối chiếu."""
    ra: Dict[str, Dict[str, Any]] = {}
    try:
        for ln in (goc / "state" / "canh-bao-thuoc-da-doi-chieu.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(ln)
                ra[d["ma"]] = d
            except (ValueError, KeyError, TypeError):
                continue
    except OSError:
        pass
    return ra


def _an_toan(goc: Path, v: Dict[str, Any], it: Dict[str, Any]) -> Dict[str, Any]:
    cb, hoi = _json(goc / "state" / "canh-bao-thuoc-khuyen-cao.json"), "Có nguy hiểm nào phải biết trước không?"
    o = ["Bảng ghi", _chu(it.get("safety"))]
    if not isinstance(cb, dict) or not isinstance(cb.get("canh_bao"), list):
        return _buoc("thuoc", hoi, "Chưa biết", "chua_biet", "Vì vậy phải tự xem nhãn thuốc trước khi kê.", "Chưa đọc được cảnh báo của cơ quan quản lý thuốc.", o, lam="Đo lại cảnh báo thuốc của cơ quan quản lý.")
    trung = {k: [c for c in cb["canh_bao"] if any(x.get("tep") == v["tep"] and x.get("ma") == it["id"] for x in c.get(k) or [])] for k in ("dung", "tranh")}
    da = _da_doi_chieu(goc)
    kl = lambda c: (da.get(c.get("ma")) or {}).get("ket_luan")  # noqa: E731
    trung["dung"] = [c for c in trung["dung"] if kl(c) != "khong_lien_quan"]
    doc = {"da_co": "Đã đối chiếu: khuyến cáo có nói tới nguy cơ này", "xong": "Đã đối chiếu và bổ sung vào bảng", "can_bo_sung": "Đã đối chiếu: bảng còn thiếu, phải bổ sung"}
    dong = [[f"{_chu(c.get('co_quan'))}, {_ngay(c.get('ngay'))}", f"{_chu(c.get('tieu_de')).rstrip('.')}. {doc.get(kl(c), 'Chưa ai đối chiếu với khuyến cáo này')}."] for c in trung["dung"] + trung["tranh"]]
    if trung["dung"]:
        ho = [c for c in trung["dung"] if kl(c) not in ("da_co", "xong")]
        return _buoc("thuoc", hoi, f"Có, {len(trung['dung'])} cảnh báo thuốc", "luu_y", "Vì vậy hỏi đúng nguy cơ này ở từng người trước khi nghĩ tới lợi ích.", *dong, o,
                     lam=f"Đối chiếu {len(ho)} cảnh báo thuốc với khuyến cáo, soạn câu bổ sung nếu bảng còn thiếu: {'; '.join(_chu(c.get('tieu_de')) for c in ho)}." if ho else "")
    if trung["tranh"]:
        return _buoc("thuoc", hoi, "Cảnh báo cùng chiều", "on", "Vì vậy cảnh báo này củng cố lời khuyên tránh hoặc thận trọng, không trái với khuyến cáo.", *dong, o)
    sn = f"Không cảnh báo nào trong {cb.get('so_ngay')} ngày qua chạm khuyến cáo này." if cb.get("so_ngay") else "Không cảnh báo nào đã gom chạm khuyến cáo này."
    if o[1]:
        return _buoc("thuoc", hoi, "Có điều phải tránh", "luu_y", "Vì vậy loại trừ các tình huống này trước, rồi mới xét lợi ích.", o, sn)
    return _buoc("thuoc", hoi, "Không có cảnh báo mới", "on", "Vì vậy xét tiếp lợi ích, vẫn đọc nhãn thuốc khi kê.", sn, "Bảng không có ô an toàn riêng cho khuyến cáo này.")


def _bai_goc(it: Dict[str, Any]) -> Dict[str, Any]:
    tk = _chu(it.get("design"))
    loai = next((t for r, t in ((r"\bRCT\b|ngẫu nhiên", "Thử nghiệm ngẫu nhiên"), (r"^guideline|hướng dẫn", "Hướng dẫn điều trị"), (r"nhãn thuốc", "Nhãn thuốc"), (r"consensus|đồng thuận", "Đồng thuận chuyên gia"),
                                (r"cohort|thuần tập|cross|case|quan sát", "Nghiên cứu quan sát"), (r"narrative|tổng quan tường thuật", "Bài tổng quan"))
                 if re.search(r, tk, re.I)), None)
    if re.search(r"^meta|systematic|cochrane|tổng quan hệ thống|phân tích gộp", tk, re.I):
        loai = "Tổng quan hệ thống"
    pc = it.get("pico") if isinstance(it.get("pico"), dict) else {}
    o = {k: _chu(x[0]) for k, x in pc.items() if isinstance(x, list) and x}
    lech = [PHAN_PICO[k] for k, x in pc.items() if k in PHAN_PICO and isinstance(x, list) and len(x) > 1 and x[1] != "match"]
    return _buoc("toan_van", "Bài gốc xét ai, so cái gì với cái gì?", loai or tk[:60] or "Chưa rõ loại", "luu_y" if lech else "on",
                 f"Vì vậy đây là suy rộng: {', '.join(lech)} trong bài không khớp hẳn với câu hỏi." if lech else "Vì vậy kết quả chỉ chắc cho người giống nhóm này. Khác tuổi, bệnh kèm hay mức nặng thì là suy rộng.",
                 ["Người bệnh", o.get("P") or _chu(it.get("population"))], ["Can thiệp", o.get("I")], ["So với", o.get("C")], ["Kết cục", o.get("O")], ["Nguồn", _chu(it.get("source"))])


def _tin_cay(goc: Path, v: Dict[str, Any], it: Dict[str, Any]) -> Dict[str, Any]:
    nq, (ten, nghia) = _json(goc / "state" / "nhat-quan-lien-bang.json"), MUC.get(it.get("gradeLevel"), ("Chưa rõ mức", "chưa nói được tin tới đâu."))
    khac = [m for d in (nq or {}).get("lech") or [] if any(m.get("bang") == v["tep"] and m.get("id") == it["id"] for m in d.get("muc") or []) for m in d["muc"] if (m.get("bang"), m.get("id")) != (v["tep"], it["id"])]
    con = _chu(it.get("effectText"))
    vv = f"Vì vậy {nghia}" + (" Bảng chưa ghi con số lợi ích, nên chưa cân được lợi với hại bằng số." if not con else "")
    if khac:
        vv += " Hệ đang ghi nghiên cứu này không giống nhau ở các bảng, phải thống nhất trước khi dựa vào."
    return _buoc("tham_dinh", "Lợi ích bao nhiêu, tin được tới đâu?", ten, "chua_biet" if it.get("gradeLevel") not in MUC else "luu_y" if khac or not con or it.get("gradeLevel") in ("low", "vlow") else "on", vv,
                 ["Kết quả", con], ["Vì sao xếp như vậy", _chu(it.get("gradeSource"))], *[["Bảng khác ghi", f"{_chu(m.get('title'))}: {QUYET.get(m.get('decision'), m.get('decision'))}, {MUC.get(m.get('gradeLevel'), ('chưa rõ mức',))[0].lower()}"] for m in khac[:3]],
                 lam="Đặt cạnh các bảng ghi nghiên cứu này khác nhau, đề xuất một cách ghi thống nhất." if khac else "Tìm con số lợi ích trong bài gốc và ghi vào bảng." if not con else "")


def _da_ky_dinh_chinh(goc: Path, khoa: str, b: Dict[str, Any]) -> bool:
    """Bác sĩ đã ký «bản đính chính bị rút, không phải bài chính» cho đúng tập thông báo này? Hỏi hàm của cổng; không hỏi được ⇒ chưa ký."""
    ids = sorted({str(x).strip().lower() for x in b.get("thong_bao_ids") or [] if str(x).strip()})
    if not (b.get("sua_loi_bi_rut") and ids):
        return False
    try:
        if "cong" not in _NHO:
            sp = importlib.util.spec_from_file_location("_cong_cho_mach", _O_DAY.parent / "sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py")
            _NHO["cong"] = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(_NHO["cong"])
        return bool(_NHO["cong"]._da_xem_xet_thong_bao_dinh_chinh(str(goc / "EBM-Dashboards" / "a.html"), {
            "khoa": khoa, "loai": b.get("loai", ""), "gia_tri": b.get("gia_tri", ""), "tinh_trang": "retracted", "sua_loi_bi_rut": True, "thong_bao_ids": ids}))
    except Exception:  # noqa: BLE001 — không đối chiếu được chữ ký thì giữ báo đỏ
        return False


def _nguon(goc: Path, it: Dict[str, Any]) -> Dict[str, Any]:
    hoi, so = "Nguồn còn đứng vững không?", _json(goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json")
    ma = [f"{k}:{_chu(it.get(k))}" for k in ("pmid", "doi") if _chu(it.get(k))]
    ten = ["Mã nguồn", ", ".join(m.replace("pmid:", "PMID ").replace("doi:", "DOI ") for m in ma) or _chu(it.get("url"))]
    muc = (so or {}).get("muc") or {}
    bg = [muc[k] for m in ma for k in XM.cac_khoa_trong_so(muc, m)]
    rut = [(k, muc[k]) for m in ma for k in XM.cac_khoa_trong_so(muc, m) if muc[k].get("da_rut")]
    thay = [k for k, b in rut if b.get("rut_va_thay") and (it.get("replacementNoticePmid") or it.get("replacementNoticeDoi"))]
    ky = [k for k, b in rut if k not in thay and _da_ky_dinh_chinh(goc, k, b)]
    if rut and len(thay) + len(ky) == len(rut):
        if thay:
            return _buoc("rut_bai", hoi, "Đã rút, có bản sửa thay", "luu_y", "Vì vậy chỉ dùng số liệu của bản đã sửa, như bảng đang ghi.", ten, "Tạp chí rút bản đầu rồi đăng lại bản đã sửa; bảng đang trích bản đã sửa.")
        return _buoc("rut_bai", hoi, "Chỉ bản đính chính bị rút", "luu_y", "Vì vậy bài chính vẫn dùng được.", ten, "Bác sĩ đã đọc thông báo rút và ký: phần bị rút là bản đính chính, không phải bài này.")
    if rut:
        return _buoc("rut_bai", hoi, "Bài đã bị rút", "chan", "Vì vậy dừng ở đây: không dùng khuyến cáo này cho tới khi có nguồn khác thay.", ten, lam="Tìm nguồn còn đứng vững để thay, hoặc đề xuất gỡ khuyến cáo.")
    if any(b.get("quan_ngai") for b in bg):
        return _buoc("rut_bai", hoi, "Tạp chí nêu quan ngại", "luu_y", "Vì vậy tạm giảm sức nặng của nguồn này và chờ kết luận của tạp chí.", ten)
    con = [b for b in bg if XM.con_hieu_luc(b)[0]]
    if con:
        return _buoc("rut_bai", hoi, "Chưa thấy bị rút", "on", "Vì vậy nguồn dùng được, tính tới ngày kiểm.", ten, f"Hỏi lại tình trạng rút bài ngày {_ngay(max(_chu(b.get('kiem_rut_luc')) for b in con))}.")
    return _buoc("rut_bai", hoi, "Chưa kiểm rút bài", "chua_biet", "Vì vậy phải kiểm nguồn trước khi dựa vào.", ten, "Sổ xác minh không có lần kiểm nào còn hạn cho nguồn này." if ma else "Nguồn không có PMID hay DOI nên không hỏi tự động được; phải mở văn bản gốc.",
                 lam="Mở văn bản gốc, xác nhận còn hiệu lực và đúng nội dung." if not ma else "Hỏi lại tình trạng rút bài của nguồn này.")


def _ket_luan(it: Dict[str, Any], truoc: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Bước tổng hợp: nối lại các câu trả lời phía trên. Không tự đặt quyết định, chỉ đọc quyết định của bảng."""
    b = {x["phong"]: x for x in truoc}
    ha = lambda p: b[p]["dap"][0].lower() + b[p]["dap"][1:]  # noqa: E731
    an = {"on": "không vướng cảnh báo thuốc", "chua_biet": "chưa xem được cảnh báo thuốc"}.get(b["thuoc"]["tt"]) or (
        "nhưng phải hỏi trước nguy cơ mà cảnh báo thuốc nêu" if "cảnh báo thuốc" in b["thuoc"]["dap"] else "với điều kiện đã loại trừ các tình huống phải tránh")
    vi = (f"Ghép lại: {ha('toan_van')}, {ha('tham_dinh')}, nguồn {ha('rut_bai').replace('nguồn ', '')}, {an}"
          + ("; còn bài mới chưa đọc nên kết luận này là tạm" if b["quet"]["tt"] == "luu_y" else "") + ".")
    cs = CO_SO.get(it.get("normativeBasis"))
    if it.get("decision") == "apply" and it.get("gradeLevel") in ("na", "low", "vlow") and it.get("normativeBasis"):
        vi += f" Vẫn áp dụng vì dựa trên {cs or 'cơ sở chuẩn khai trong bảng'}, không dựa trên mức GRADE."
    chan = [x for x in truoc if x["tt"] == "chan"]
    return _buoc("dung_bang", "Vậy nên làm gì?", QUYET.get(it.get("decision"), "Chưa có quyết định") if not chan else "Tạm dừng, nguồn đã bị rút", "chan" if chan else "on" if it.get("decision") in QUYET else "chua_biet",
                 vi, ["Việc làm", _chu(it.get("action"))])


def _ba_noi(goc: Path, v: Dict[str, Any], it: Dict[str, Any]) -> Dict[str, Any]:
    t, ten = v.get("truc") or {}, {"endnote": "EndNote", "obsidian": "Obsidian", "toan_van": "toàn văn PDF", "ban_viet": "bản tiếng Việt"}
    tt = {k: (t.get(k) or {}).get("tt") for k in ten}
    thieu, kd = [ten[k] for k, x in tt.items() if x == "thieu"], [ten[k] for k, x in tt.items() if x not in ("du", "thieu", "khong_ap")]
    hoi = "Muốn đọc lại thì tìm ở đâu?"
    if thieu:
        return _buoc("dong_bo", hoi, "Còn thiếu " + ", ".join(thieu), "luu_y", "Vì vậy Điều phối tổng phải bù phần thiếu để ba nơi cùng nói một điều.", lam="Bù phần còn thiếu: " + ", ".join(thieu) + ".")
    if kd:
        return _buoc("dong_bo", hoi, "Chưa đo đủ", "chua_biet", "Vì vậy chưa nói được ba nơi có khớp nhau không.", "Chưa đo được: " + ", ".join(kd) + ".", lam="Đo lại ba nơi.")
    return _buoc("dong_bo", hoi, "Đủ ở cả ba nơi", "on", "Vì vậy mở nơi nào cũng thấy cùng một câu trả lời.", "Bảng chứng cứ, EndNote kèm toàn văn, và trang Obsidian của vấn đề này đều có.")


def _ap_dung(it: Dict[str, Any], truoc: List[Dict[str, Any]]) -> Dict[str, Any]:
    ho = {"quet": "bài mới đọc xong cho kết quả khác", "thuoc": "người bệnh có nguy cơ vừa nêu ở bước an toàn", "toan_van": "người bệnh khác nhóm trong bài", "tham_dinh": "có nghiên cứu mạnh hơn", "rut_bai": "nguồn kiểm lại mà không đứng vững", "dong_bo": ""}
    d = [ho[x["phong"]] for x in truoc if x["tt"] != "on" and ho.get(x["phong"])]
    return _buoc("tra_kham", "Ở phòng khám theo dõi gì, khi nào đổi ý?", "Có cách theo dõi" if _chu(it.get("monitoring")) else "Bảng chưa ghi cách theo dõi", "on" if _chu(it.get("monitoring")) else "chua_biet",
                 "Đổi ý khi: " + "; ".join(dict.fromkeys([*d, "có bài mới hơn trả lời khác", "có cảnh báo thuốc mới", "bài gốc bị rút"])) + ".", ["Theo dõi", _chu(it.get("monitoring"))], ["Ở Việt Nam", _chu(it.get("vn"))],
                 lam="" if _chu(it.get("monitoring")) else "Tìm trong nguồn cách theo dõi và soạn vào bảng.")


XAC_THUC = "soạn sẵn câu chữ kèm nguồn thành bản nối tiếp; bước này chỉ khép sau khi bác sĩ xác thực"


def _cach_khep(goc: Path, v: Dict[str, Any], it: Dict[str, Any], b: Dict[str, Any]) -> str:
    """Bước hở được khép ở sổ nào, bằng lệnh nào: có vậy lượt đo lại mới thấy. Việc sửa chữ của bảng luôn dừng ở bác sĩ."""
    if not b["lam"]:
        return ""
    if b["phong"] == "quet" and b["tt"] == "luu_y":
        cd = re.sub(r"^WebDashboard_|_\d{8}\.html$|\.html$", "", str(v.get("tep") or ""))
        return (f'mỗi bài đọc xong mà không đổi câu trả lời thì ghi «python3 tools/tim_chung_cu_khoang_trong.py --da-xem <PMID> --ket-luan lac_de|khong_du|da_trich --ly-do "<đã đọc gì, thấy gì>" --chu-de {cd} --item {it["id"]} --ghi», '
                f"xong cả thì «python3 tools/hang_cho_ban_noi_tiep.py --ghi»; bài làm đổi câu trả lời thì {XAC_THUC}")
    if b["phong"] == "thuoc" and b["tt"] == "luu_y":
        cb, da = _json(goc / "state" / "canh-bao-thuoc-khuyen-cao.json") or {}, _da_doi_chieu(goc)
        ma = [str(c.get("ma")) for c in cb.get("canh_bao") or [] if any(x.get("tep") == v["tep"] and x.get("ma") == it["id"] for x in c.get("dung") or []) and (da.get(c.get("ma")) or {}).get("ket_luan") not in ("da_co", "xong", "khong_lien_quan")]
        return (f'đọc xong thì ghi «python3 tools/canh_bao_thuoc_khuyen_cao.py --ghi-doi-chieu <mã> --ket-luan da_co|can_bo_sung|khong_lien_quan --ghi-chu "<đã đọc mục nào, thấy gì>"» cho mã {", ".join(ma)}; bảng còn thiếu thì {XAC_THUC}')
    if b["phong"] == "rut_bai" and b["tt"] == "chua_biet" and (_chu(it.get("pmid")) or _chu(it.get("doi"))):
        return f"«python3 tools/so_xac_minh_nguon.py --kiem-rut-bang {v['tep']}»"
    if b["phong"] == "thuoc":
        return "«python3 tools/canh_bao_thuoc_khuyen_cao.py --ghi»"
    if b["phong"] in ("quet", "dong_bo"):
        return "làm xong phần thiếu thì đo lại bằng «python3 tools/so_do_phu_van_de.py --ghi»"
    return XAC_THUC


def dung_mach(goc: Path, v: Dict[str, Any], ma: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Mạch của một khuyến cáo trong vấn đề `v` (một dòng của sổ độ phủ). Không đọc được bảng ⇒ None."""
    d = doc_bang(goc / "EBM-Dashboards" / str(v.get("tep") or "-"))
    ds = [i for i in (d or {}).get("items") or [] if isinstance(i, dict) and i.get("id")]
    if not ds:
        return None
    hang = lambda i: (list(QUYET).index(i["decision"]) if i.get("decision") in QUYET else 9, ("high", "mod", "na", "low", "vlow").index(i["gradeLevel"]) if i.get("gradeLevel") in MUC else 9)  # noqa: E731
    it = next((i for i in ds if i["id"] == ma), None) if ma else min(ds, key=hang)
    if it is None:
        return None
    b = [_moi(goc, v, it), _an_toan(goc, v, it), _bai_goc(it), _tin_cay(goc, v, it), _nguon(goc, it)]
    b.append(_ket_luan(it, b))
    b.append(_ba_noi(goc, v, it))
    b.append(_ap_dung(it, b))
    for x in b:
        x["khep"] = _cach_khep(goc, v, it, x)
    sm = d.get("summary") if isinstance(d.get("summary"), dict) else {}
    return {"cd": v["khoa"], "muc": it["id"], "van_de": _chu(v.get("hoi") or (d.get("meta") or {}).get("question")), "cau_hoi": _chu((d.get("meta") or {}).get("question")), "diem": _chu(it.get("title")),
            "ket": b[5]["dap"], "quyet": it.get("decision"), "muc_grade": it.get("gradeLevel"), "viec": _chu(it.get("action")), "buoc": b, "chung": _chu(sm.get("conclusion")), "co_do": [_chu(x) for x in sm.get("redFlags") or [] if _chu(x)],
            "nhanh": [{"ma": i["id"], "ten": _chu(i.get("title")), "quyet": i.get("decision"), "muc": MUC.get(i.get("gradeLevel"), ("chưa rõ mức",))[0]} for i in ds]}


def dang_nghi(goc: Path, van_de: List[Dict[str, Any]], toi_da: int = 12) -> Optional[Dict[str, Any]]:
    """Vấn đề mở sẵn: khuyến cáo «Áp dụng» mới bị một cảnh báo thuốc chạm, có con số; không có thì bảng mới nhất."""
    theo = {v.get("tep"): v for v in van_de if v.get("tep")}
    cb = _json(goc / "state" / "canh-bao-thuoc-khuyen-cao.json")
    thu = [(c, x) for c in sorted((cb or {}).get("canh_bao") or [], key=lambda c: str(c.get("ngay")), reverse=True) for x in c.get("dung") or [] if x.get("decision") == "apply" and x.get("tep") in theo]
    du_phong = None
    for c, x in thu[:toi_da]:
        m = dung_mach(goc, theo[x["tep"]], x.get("ma"))
        if m:
            m["vi_sao"] = f"Mở sẵn vấn đề này vì cảnh báo thuốc ngày {_ngay(c.get('ngay'))} chạm một khuyến cáo đang ghi «Nên áp dụng»."
            du_phong = du_phong or m
            if m["buoc"][4]["tt"] == "on" and not re.match(r"không|tránh|chưa|ngừng", m["diem"], re.I) and m["buoc"][3]["tt"] == "on" and m["buoc"][3]["dap"] in (MUC["high"][0], MUC["mod"][0]):
                return m
    if du_phong:
        return du_phong
    for v in sorted(theo.values(), key=lambda v: str(v.get("ngay")), reverse=True)[:toi_da]:
        m = dung_mach(goc, v)
        if m:
            return {**m, "vi_sao": "Mở sẵn vấn đề có bảng mới nhất."}
    return None


def viet(m: Dict[str, Any]) -> str:
    ra = [f"VẤN ĐỀ: {m['van_de']}", f"ĐANG XÉT: {m['diem']}", ""]
    for i, b in enumerate(m["buoc"], 1):
        ra += [f"{i}. {b['hoi']} {b['dap']}.", *[f"   {(n + ': ') if n else ''}{t}" for n, t in b["than"]], f"   → {b['vi_vay']}", *([f"   Còn phải làm: {b['lam']}", f"   Khép bằng cách: {b['khep']}."] if b["lam"] else [])]
    return "\n".join([*ra, "", "Cần bác sĩ kiểm chứng."])


def main(argv: Optional[List[str]] = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="In mạch suy luận của một khuyến cáo (chỉ đọc).")
    ap.add_argument("khoa", nargs="?", help="khoá hoặc một phần tên vấn đề; bỏ trống thì lấy vấn đề mở sẵn")
    ap.add_argument("muc", nargs="?")
    ap.add_argument("--goc", type=Path, default=_O_DAY.parent)
    a = ap.parse_args(argv)
    vd = [v for v in (_json(a.goc / "state" / "so-do-phu-van-de.json") or {}).get("van_de") or [] if v.get("khoa")]
    m = dang_nghi(a.goc, vd) if not a.khoa else next((dung_mach(a.goc, v, a.muc) for v in vd if v["khoa"] == a.khoa or a.khoa.lower() in str(v.get("hoi")).lower()), None)
    print(viet(m) if m else "⚪ Không dựng được mạch: không thấy vấn đề hoặc không đọc được bảng.")
    return 0 if m else 2


if __name__ == "__main__":
    raise SystemExit(main())
