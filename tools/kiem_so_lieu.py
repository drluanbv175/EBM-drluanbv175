#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HIỆU SỐ TRÍCH TRONG DASHBOARD CÓ THẬT TRONG BÀI KHÔNG? — đối chiếu với tóm tắt.

VÌ SAO CÓ (14/08/2026)
======================
Hệ đang xác minh **"PMID có thật + tiêu đề khớp"**. Nó KHÔNG xác minh thứ bác sĩ thật
sự đọc: **con số**. Một mục có thể trích đúng PMID, đúng tiêu đề, mà hiệu số lại là số
của một kết cục khác, một phân nhóm khác, hoặc đơn giản là gõ sai — và không cổng nào
bắt được. Đây là khoảng trống lớn nhất còn lại về ĐỘ TIN CẬY sau khi đã đóng chuỗi
"nguồn có thật / chưa bị rút".

CÁCH ĐỌC KẾT QUẢ — QUAN TRỌNG
==============================
Tóm tắt PubMed **thường không chứa** mọi con số của bài. Vì vậy công cụ này phân ba
mức và **cố ý không có mức "SAI"**:

  ✓ KHỚP        — tìm thấy cả ước lượng điểm lẫn hai đầu khoảng tin cậy trong tóm tắt.
  🟠 MỘT PHẦN   — thấy ước lượng điểm nhưng không thấy đủ khoảng tin cậy.
  ⚪ KHÔNG THẤY — tóm tắt không nêu con số nào khớp. **KHÔNG kết luận là trích sai**:
                  rất nhiều bài chỉ để số trong toàn văn/bảng.

Nói "sai" từ việc vắng mặt trong tóm tắt chính là biến *không biết* thành *có vấn đề* —
lỗi BH08 đã trả giá nhiều lần trong kho này. Nên mức nặng nhất ở đây là **cảnh báo để
đọc lại**, không phải phán quyết.

Xử lý được cả ba lối viết số: `0.72` · `0·72` (Lancet dùng dấu chấm giữa) · `0,72`.

Dùng:
    python tools/kiem_so_lieu.py                 # mọi item có effect{hr,lo,hi}
    python tools/kiem_so_lieu.py --file F
    python tools/kiem_so_lieu.py --chi-apply     # chỉ mục decision='apply'

Mã thoát: 0 = không có mục nào ở mức MỘT PHẦN/KHÔNG THẤY · 1 = có mục cần đọc lại.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", line_buffering=True)
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
DASH = REPO / "EBM-Dashboards"

import importlib.util as _ilu_ksl  # noqa: E402
_sp_ksl = _ilu_ksl.spec_from_file_location("_bst_ksl", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst_ksl = _ilu_ksl.module_from_spec(_sp_ksl)
_sp_ksl.loader.exec_module(_bst_ksl)
EFETCH = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
          "?db=pubmed&rettype=abstract&retmode=text&id=")


def lay_tom_tat(pmid: str) -> str | None:
    # Lưới bắt phải gồm CẢ http.client.HTTPException/OSError — 15/08 một
    # IncompleteRead đơn lẻ (thoát lưới URLError vì nổ TRONG r.read()) giết trọn
    # lượt 234 mục; cùng họ bệnh đã vá ở gom_toan_van_oa cùng ngày. Bài lỗi trả
    # None = «chưa kiểm», caller đếm riêng, không chết cả lượt.
    import http.client
    req = urllib.request.Request(EFETCH + pmid, headers={"User-Agent": "EBM-Copilot/1.0"})
    for lan in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                t = r.read().decode("utf-8", "replace")
            dau = t.lstrip()[:200].lower()
            if "<html" in dau:
                raise ValueError("NCBI trả HTML")
            # Vá 22/09/2026 (phản biện vòng 2, review:cong-rut-bai #5): efetch đôi khi trả HTTP 200
            # với THÂN RỖNG hoặc một bản lỗi JSON ({"error":"API rate limit exceeded",...}) thay vì
            # tóm tắt văn bản thật — trước đây chỉ HTML bị bắt, nên hai dạng này bị đọc thành «tóm
            # tắt đã đọc» (chuỗi rỗng/JSON lỗi đi thẳng vào can_doc phía dưới) và mất-đo hoàn toàn
            # bị trình bày như ⚪ KHÔNG THẤY bình thường, không vào nhánh hong/mã 2 mà bản vá 21/09
            # dựng riêng cho trường hợp không đọc được.
            if not t.strip():
                raise ValueError("NCBI trả thân rỗng")
            if dau.startswith("{") and '"error"' in dau:
                raise ValueError("NCBI trả bản lỗi JSON thay vì tóm tắt")
            return t
        except (urllib.error.URLError, ValueError, http.client.HTTPException, OSError):
            if lan < 2:
                time.sleep(1.5 * (lan + 1))
    return None


_SM = None


def _so_mu():
    """Số mũ, số chú thích giữ đúng dạng khi rút chữ của bài (`so_mu.py`), nạp một lần."""
    global _SM
    if _SM is None:
        sp = importlib.util.spec_from_file_location("_so_mu_ksl", Path(__file__).resolve().parent / "so_mu.py")
        _SM = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(_SM)
    return _SM


def lay_tom_tat_nxb(doi: str) -> str:
    """Tóm tắt do nhà xuất bản gửi Crossref, cho bài mà PubMed chỉ có tên và tác giả; không lấy được ⇒ chuỗi rỗng («chưa thấy», không phải «không có»)."""
    import html
    import http.client
    import urllib.parse
    req = urllib.request.Request("https://api.crossref.org/works/" + urllib.parse.quote(doi), headers={"User-Agent": "EBM-Copilot/1.0"})
    for lan in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                ban = json.loads(r.read().decode("utf-8", "replace"))
            return html.unescape(re.sub(r"<[^>]+>", " ", _so_mu().doi_sup_html((ban.get("message") or {}).get("abstract") or "")))
        except (urllib.error.URLError, ValueError, http.client.HTTPException, OSError) as e:
            if getattr(e, "code", 0) == 404:
                break
            if lan < 2:
                time.sleep(1.5 * (lan + 1))
    return ""


def _chuan_hoa(t: str) -> str:
    """Đưa mọi lối viết số về dạng dấu chấm để so được: 0·72 và 0,72 → 0.72; «× 109/L» của tóm tắt PubMed là 10⁹, không phải số 109."""
    return re.sub(r"(?<=\d)[·,](?=\d)", ".", _so_mu().chuan_ky_hieu(t))


# ── TẦNG TOÀN VĂN (nâng cấp A, 15/08/2026 — bác sĩ duyệt) ────────────────────
# Kho OA dùng chung do tools/gom_toan_van_dashboard.py tải về. LEO THANG trung
# thực: tóm tắt trước; KHÔNG đủ mới mở toàn văn; nhãn kết quả ghi rõ tầng nào
# tìm thấy. ⚪ từ nay nghĩa là «CẢ tóm tắt LẪN toàn văn đang có đều không nêu»
# — hẹp hơn hẳn nghĩa cũ, đúng lớp tồn đọng 73,4%-nằm-trong-bảng.
KHO_TV = DASH / "toan_van_oa"
_tv_cache: dict[str, str | None] = {}


def lay_toan_van(pmid: str) -> str | None:
    """Văn bản toàn văn từ kho OA chung (đã tải sẵn, KHÔNG gọi mạng ở đây).
    Không có file / XML hỏng → None — «chưa có toàn văn», không phải «không nêu»."""
    if pmid in _tv_cache:
        return _tv_cache[pmid]
    ra: str | None = None
    for f in KHO_TV.glob(f"PMID-{pmid}_*.xml"):
        try:
            from xml.etree import ElementTree as ET
            goc = ET.fromstring(f.read_bytes())
            ra = re.sub(r"\s+", " ", _so_mu().chu_xml(goc)) or None
        except Exception:  # noqa: BLE001 — một file hỏng không được giết cả lượt
            ra = None
        break
    _tv_cache[pmid] = ra
    return ra


def _khop_so_doc_lap(van_ban: str, x: float):
    """Sinh các match của x như MỘT SỐ RIÊNG trong văn bản (không phải phần của
    số khác, và không phải bị ĐỔI DẤU bởi một dấu trừ đứng ngay trước) — logic
    ranh giới DÙNG CHUNG cho `co_so()` và `nhan_lech()`.

    SỬA 2026-09-04 (Workflow đối kháng đa-agent, phát hiện MEDIUM) — hai lỗ ranh
    giới, cùng một họ với chính mục đích của công cụ này (bắt số bị chép sai):
    (1) lookbehind cũ (loại trừ chữ số/dấu chấm đứng trước) không loại trừ DẤU
    TRỪ đứng trước, nên tra x=0.72 khớp NHẦM bên trong "-0.72" — một số khác
    hẳn, đổi cả CHIỀU tác dụng lâm sàng (bảo vệ ↔ có hại). (2) lookahead cũ
    (chỉ loại trừ chữ số theo sau) không loại trừ DẤU CHẤM theo sau, nên tra
    x=5 khớp nhầm bên trong "5.2".
    Vá (2) đơn giản: thêm "." vào lookahead. Vá (1) cần tinh hơn vì "-" đứng
    trước một số có HAI nghĩa khác nhau — dấu ÂM ("-0.72", cần loại) hay RANH
    GIỚI khoảng ("0.60-0.86", cần GIỮ để không mất khả năng khớp cận CI) — phân
    biệt bằng: dấu "-" có đứng ngay SAU MỘT CHỮ SỐ khác không (nếu có → ranh
    giới khoảng, giữ; nếu không → dấu âm, loại). Chỉ áp cho x KHÔNG ÂM — khi x
    âm, `s` đã tự mang dấu "-" nên khớp đúng nguyên văn, không cần lọc thêm.
    Đúng chiều an toàn đã ghi trong docstring module: thà bỏ sót (⚪ KHÔNG THẤY,
    không kết luận sai) còn hơn báo ✓ KHỚP nhầm cho một số đã đổi dấu.

    Lỗi giống hệt này từng nằm THÊM ở `nhan_lech()` (bên dưới) — cùng biểu thức
    regex cũ, khiến nhãn đo lường (HR/RR/OR/MD/SMD) quanh một số KHÔNG THẬT SỰ
    có trong văn bản (vd "5" khớp nhầm bên trong "5.2", hoặc bên trong "-5.0")
    bị báo LỆCH — báo động giả về một trị số không hề tồn tại. Tách chung một
    hàm để không còn hai bản sao của cùng một lỗi ranh giới trong file này."""
    s = f"{x:g}"
    for m in re.finditer(r"(?<![\d.])" + re.escape(s) + r"(?![\d.])", van_ban):
        if x >= 0 and m.start() > 0 and van_ban[m.start() - 1] == "-":
            truoc_dau_tru = van_ban[m.start() - 2] if m.start() > 1 else ""
            if not truoc_dau_tru.isdigit():
                continue  # dấu trừ đứng một mình → số ÂM, không phải x không âm
        yield m


def co_so(van_ban: str, x: float) -> bool:
    """Số x có xuất hiện như MỘT SỐ RIÊNG trong văn bản không — xem
    `_khop_so_doc_lap()` cho logic ranh giới đầy đủ."""
    return next(_khop_so_doc_lap(van_ban, x), None) is not None


def doc_effect(chunk: str) -> tuple[float, float, float] | None:
    def num(k):
        m = re.search(rf"\b{k}\s*:\s*(-?\d+(?:\.\d+)?)", chunk)
        return float(m.group(1)) if m else None
    hr, lo, hi = num("hr"), num("lo"), num("hi")
    if hr is None or lo is None or hi is None:
        return None
    return hr, lo, hi


# ── NHÃN HIỆU SỐ (PHA 4 LÔ H, 15/08/2026) ─────────────────────────────────────
# Lỗi «đổi HR thành RR» nguy hiểm vì TRỊ SỐ vẫn khớp — lớp so-số ở trên mù hoàn
# toàn với nó. Lớp này so NHÃN đo lường đứng quanh trị số trong tóm tắt với nhãn
# item TỰ KHAI (trường `measure`). Item không khai → KHÔNG suy đoán (BH08).
NHAN_DO = {
    "hr": r"\b(?:hazard ratio|adjusted hazard ratio|a?hr)s?\b",
    "rr": r"\b(?:risk ratio|relative risk|rr)s?\b",
    "or": r"\b(?:odds ratio|a?or)s?\b",
    "md": r"\b(?:mean difference|md)\b",
    "smd": r"\b(?:standardi[sz]ed mean difference|smd)\b",
}


def nhan_lech(van_ban: str, measure: str | None, x: float) -> str | None:
    """Nhãn đo lường quanh trị số x trong tóm tắt có KHÁC nhãn item khai không.

    Trả tên nhãn TÌM THẤY nếu lệch rõ ràng; None = khớp HOẶC không kết luận được
    (không thấy trị số, không thấy nhãn nào, item không khai) — vắng mặt không
    bao giờ bị đọc thành sai (BH08). KHÔNG quy đổi lẫn nhau các loại hiệu số.
    """
    if not measure or measure.lower() not in NHAN_DO:
        return None
    vb = _chuan_hoa(van_ban)
    m = next(_khop_so_doc_lap(vb, x), None)
    if not m:
        return None
    cua_so = vb[max(0, m.start() - 80):m.start() + 20].lower()
    khai = measure.lower()
    thay = [ten for ten, mau in NHAN_DO.items() if re.search(mau, cua_so, re.I)]
    if thay and khai not in thay:
        return "/".join(thay)
    return None


def _self_test_nhan() -> int:
    tt = "In the intention-to-treat analysis, the hazard ratio was 0.72 (95% CI 0.64-0.82)."
    ca = [
        ("khai rr, nguồn nói HR → phải LỆCH", nhan_lech(tt, "rr", 0.72) == "hr"),
        ("khai hr, nguồn nói HR → khớp", nhan_lech(tt, "hr", 0.72) is None),
        ("không khai measure → không suy đoán", nhan_lech(tt, None, 0.72) is None),
        ("trị số không có trong tóm tắt → không kết luận", nhan_lech(tt, "rr", 0.55) is None),
    ]
    ok = True
    for ten, dat in ca:
        print(f"  {'✓' if dat else '✗'} {ten}")
        ok = ok and dat
    print("🟢 self-test nhãn ĐẠT" if ok else "🔴 TRƯỢT")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Đối chiếu hiệu số trong dashboard với tóm tắt bài")
    ap.add_argument("--file", help="chỉ một dashboard")
    ap.add_argument("--chi-apply", action="store_true", help="chỉ mục decision='apply'")
    ap.add_argument("--gioi-han", type=int, help="chỉ N mục đầu")
    ap.add_argument("--self-test", action="store_true",
                    help="kiểm lớp so NHÃN hiệu số (HR≠RR) bằng ca có đáp án")
    a = ap.parse_args()
    if a.self_test:
        return _self_test_nhan()

    # VÁ 08/09/2026: lùi về bản git-vendor khi EBM-Dashboards vắng (mọi checkout
    # git-only) thay vì ném FileNotFoundError thô — xem
    # tools/ban_sao_tran.py::duong_cong_cu_pipeline.
    duong_vd = _bst_ksl.duong_cong_cu_pipeline("verify_dashboard.py", REPO)
    if duong_vd is None:
        print("⚪ Không tìm thấy verify_dashboard.py ở EBM-Dashboards/tools/ lẫn bản "
              "git-vendor — KHÔNG đối chiếu được trên máy này (chưa đo, không phải «khớp»).")
        return 2
    spec = importlib.util.spec_from_file_location("vd_so", duong_vd)
    vd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vd)

    viec: list[tuple] = []
    files = [Path(a.file)] if a.file else sorted(DASH.glob("WebDashboard_*.html"))
    for f in files:
        try:
            blk = vd.extract_data_block(f.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if not blk:
            continue
        for c in vd.split_items(blk):
            pm = vd.field(c, "pmid")
            dec = vd.field(c, "decision") or ""
            if not pm or (a.chi_apply and dec != "apply"):
                continue
            e = doc_effect(c)
            if e:
                viec.append((f.name, vd.field(c, "id"), pm, dec, e,
                             vd.field(c, "measure")))
    tong_co_so = len(viec)
    if a.gioi_han:
        viec = viec[:a.gioi_han]
    la_mau = bool(a.gioi_han and a.gioi_han < tong_co_so) or bool(a.file) or a.chi_apply
    print(f"Đối chiếu {len(viec)}/{tong_co_so} mục có hiệu số định lượng…")
    print(f"  tham số: phạm vi={'MỘT FILE' if a.file else 'TOÀN KHO'} · chi-apply={'có' if a.chi_apply else 'không'} · "
          f"gioi-han={a.gioi_han or 'không'}" + ("  ⇒ KẾT QUẢ CHỈ LÀ MẪU" if la_mau else ""))
    tom_tat: dict[str, str | None] = {}
    khop = khop_tv = mot_phan = khong_thay = hong = nhan_lech_dem = 0
    can_doc: list[tuple] = []
    for k, (fn, iid, pm, dec, (hr, lo, hi), meas) in enumerate(viec, 1):
        if pm not in tom_tat:
            tom_tat[pm] = lay_tom_tat(pm)
            time.sleep(0.34)
        tt = tom_tat[pm]
        if tt is None:
            hong += 1
            continue
        t = _chuan_hoa(tt)
        c_hr, c_lo, c_hi = co_so(t, hr), co_so(t, lo), co_so(t, hi)
        lech = nhan_lech(t, meas, hr)
        if lech:
            # SỐ khớp mà NHÃN khác = nguy hiểm hơn số sai: trông rất hợp lý (LÔ H).
            can_doc.append(("🔴 NHÃN LỆCH " + lech.upper(), fn, iid, pm, dec, hr, lo, hi))
            nhan_lech_dem += 1
            # Vá 22/09/2026 (phản biện vòng 2, review:cong-rut-bai #6): KHÔNG cộng mục này vào
            # khop/khop_tv/mot_phan/khong_thay — trước đây một mục vừa bị gắn "🔴 NHÃN LỆCH" ở
            # can_doc VẪN được cộng vào "✓ KHỚP đầy đủ" nếu số khớp, khiến bảng tổng kết MÂU
            # THUẪN cho CÙNG một mục (✓ KHỚP và 🔴 NHÃN LỆCH cùng lúc). Nhãn lệch là loại vấn đề
            # RIÊNG (đo lường/chiều khác với measure khai), có mức ưu tiên cao hơn "số khớp hay
            # không" — không được để chồng lấn vào các khối khác.
            continue
        if c_hr and c_lo and c_hi:
            khop += 1
        else:
            # LEO THANG TOÀN VĂN (nâng cấp A): tóm tắt không đủ → mở toàn văn OA
            # đã gom sẵn. Nhiều bài chỉ để số trong thân bài/bảng — lớp ⚪ cũ.
            tv = lay_toan_van(pm)
            if tv is not None:
                v = _chuan_hoa(tv)
                if co_so(v, hr) and co_so(v, lo) and co_so(v, hi):
                    khop_tv += 1
                    continue
                c_hr = c_hr or co_so(v, hr)
            if c_hr:
                mot_phan += 1
                can_doc.append(("🟠 MỘT PHẦN", fn, iid, pm, dec, hr, lo, hi))
            else:
                khong_thay += 1
                nhan_o = ("⚪ KHÔNG THẤY (cả toàn văn)" if tv is not None
                          else "⚪ KHÔNG THẤY (chưa có toàn văn)")
                can_doc.append((nhan_o, fn, iid, pm, dec, hr, lo, hi))
        if k % 25 == 0:
            print(f"  … {k}/{len(viec)}")

    print("\n" + "=" * 70)
    print(f"  ✓ KHỚP đầy đủ : {khop} (tóm tắt)"
          + (f"  +  {khop_tv} (chỉ thấy đủ trong TOÀN VĂN)" if khop_tv else ""))
    print(f"  🟠 MỘT PHẦN   : {mot_phan}  (thấy ước lượng điểm, không đủ khoảng tin cậy)")
    print(f"  ⚪ KHÔNG THẤY : {khong_thay}  (cả tóm tắt lẫn toàn văn ĐANG CÓ đều không nêu — "
          "KHÔNG kết luận là trích sai)")
    if nhan_lech_dem:
        # Vá 22/09/2026 (review:cong-rut-bai #6): dòng RIÊNG, tách khỏi "✓ KHỚP đầy đủ" — mục
        # nhãn lệch không được tính là "khớp" dù số có trùng, để bảng tổng kết không tự mâu thuẫn.
        print(f"  🔴 NHÃN LỆCH  : {nhan_lech_dem}  (đo lường/chiều khác 'measure' đã khai — xem "
              "chi tiết dưới, KHÔNG tính vào ✓ KHỚP)")
    if hong:
        print(f"  ⚠ Không lấy được tóm tắt: {hong}/{len(viec)} — 'chưa kiểm', không phải 'không sao'")
    print("=" * 70)
    # VÁ 21/09/2026: bản cũ in «🟢 Mọi hiệu số đều tìm thấy đủ» và thoát 0 khi `can_doc` rỗng — kể cả khi MỌI truy vấn
    # tóm tắt hỏng (hong == tổng) hoặc mới dò một MẪU. «Không có mục nào cần đọc» vì không mục nào ĐƯỢC ĐỌC là chưa đo,
    # không phải sạch (cùng họ BH27/BH32). Mã thoát: 0 sạch TRỌN · 1 có mục cần đọc · 2 KHÔNG ĐO ĐƯỢC hết/một phần.
    do_duoc = len(viec) - hong
    if not viec:
        print("  ⚪ 0 mục có hiệu số định lượng để đối chiếu — CHƯA đo gì (không phải «khớp hết»; nếu dashboard chắc chắn có "
              "hiệu số thì kiểm parser `effect{hr,lo,hi}`).")
        return 2
    if do_duoc == 0 or hong:
        print(f"  ⚪ KHÔNG ĐO ĐƯỢC {hong}/{len(viec)} mục (truy vấn tóm tắt hỏng — mạng/NCBI chặn?) — "
              "KHÔNG kết luận «khớp», KHÔNG in xanh.")
        if not can_doc:
            return 2
    if not can_doc:
        if la_mau:
            print(f"  ⚪ Mẫu {len(viec)}/{tong_co_so} mục đều khớp — KHÔNG được đọc là «cả kho sạch».")
            return 0
        print("  🟢 Mọi hiệu số đều tìm thấy đủ trong tóm tắt.")
        return 0
    print("  Danh sách nên đọc lại (ưu tiên decision='apply'):\n")
    can_doc.sort(key=lambda x: (x[4] != "apply", x[0]))
    for muc, fn, iid, pm, dec, hr, lo, hi in can_doc[:40]:
        print(f"  {muc}  {fn.replace('WebDashboard_EBM_VanDeCuThe_', '')[:34]:36} {iid:8} "
              f"dec={dec:9} PMID {pm}  trích {hr} ({lo}–{hi})")
    if len(can_doc) > 40:
        print(f"  … và {len(can_doc) - 40} mục nữa")
    print("\n  ⚪ KHÔNG THẤY là chuyện BÌNH THƯỜNG: nhiều bài chỉ để số trong toàn văn/bảng.")
    print("  Công cụ KHÔNG kết luận trích sai và KHÔNG sửa gì. Cần bác sĩ kiểm chứng.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
