#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐẶT CẠNH — kết luận ĐANG DÙNG vs kết luận NGUỒN TỔNG HỢP MỚI HƠN (16/08/2026).

VÌ SAO CÓ
=========
`kiem_chung_cu_vuot_qua.py` (14/08) đo được: 125/172 mục `apply` có tổng quan/
guideline MỚI HƠN — nhưng sản phẩm dừng ở DANH SÁCH PMID. Không bác sĩ nào đọc
nổi 125 dòng tiêu đề để biết mục nào đáng mở trước. Tool này đi thêm đúng MỘT
bậc mà không vượt thẩm quyền: chọn các mục nặng ký nhất, lấy NGUYÊN VĂN phần
kết luận trong abstract của nguồn mới, rồi ĐẶT CẠNH kết luận đang dùng.

BA LUẬT — kế thừa trực tiếp BH28/BH10 và luật rút bài:
  1. KHÔNG PHÁN CHIỀU: không nói «củng cố» hay «lật lại» — chỉ đặt hai kết luận
     cạnh nhau, nguyên văn, kèm định danh. Phán đoán ngữ nghĩa là của bác sĩ.
  2. KHÔNG GHI vào dashboard (`decision`/`gradeLevel` nguyên vẹn — BH10).
  3. PMID mới TRA rút bài bằng công cụ (chuỗi 3 tầng qua
     check_citation_retraction.py); không tra được ⇒ ghi «chưa kiểm rút bài»,
     TUYỆT ĐỐI không ghi «chưa bị rút».

Dùng:
    python3 tools/dat_canh_chung_cu_moi.py                # top 12 mục nặng nhất
    python3 tools/dat_canh_chung_cu_moi.py --top 20
    python3 tools/dat_canh_chung_cu_moi.py --gioi-han 40  # chỉ quét N mục đầu (thử nhanh)

Ra: EBM-Dashboards/derivatives/DAT-CANH-CHUNG-CU-MOI_<ngày>.md
Mã thoát: 0 = xong (kể cả 0 mục) · 2 = không gọi được mạng. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", line_buffering=True)
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
DASH = REPO / "EBM-Dashboards"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

import importlib.util as _ilu_dccm_top  # noqa: E402
_sp_dccm_top = _ilu_dccm_top.spec_from_file_location(
    "_bst_dccm_top", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst_dccm_top = _ilu_dccm_top.module_from_spec(_sp_dccm_top)
_sp_dccm_top.loader.exec_module(_bst_dccm_top)


def _nap(ten: str, duong: Path):
    spec = importlib.util.spec_from_file_location(ten, duong)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


SM = _nap("_so_mu_dccm", Path(__file__).resolve().parent / "so_mu.py")      # số mũ, số chú thích giữ đúng dạng khi bỏ thẻ
DA_XET = DASH / "vuot-qua-da-xet.json"

# Nhóm dashboard KHÔNG có phần chủ đề (tach_ten() lấy chính tên nhóm làm lát cắt): các bản tin theo tuần/đợt KHÔNG thay thế
# nhau như phiên bản nối tiếp — giữ đủ.
NHOM_KHONG_CHU_DE = {"VanDeCuThe", "Uptodate", "CapNhatTuan", "AnToanThuoc", "CongCuKeDon"}


def _tach_ten_chu_de():
    """`dang_ky_chu_de.tach_ten` — nạp RIÊNG (không qua `_nap`, vốn chỉ dành cho verify_dashboard/kiem_chung_cu_vuot_qua)."""
    spec = importlib.util.spec_from_file_location("_dkc_dat_canh", Path(__file__).resolve().parent / "dang_ky_chu_de.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_dkc_dat_canh"] = mod
    spec.loader.exec_module(mod)
    return mod.tach_ten


def chi_ban_moi_nhat(cac_tep: list[Path], tach_ten) -> list[Path]:
    """Bỏ dashboard đã bị PHIÊN BẢN NỐI TIẾP thay (cùng lát cắt, ngày cũ hơn) — vá 24/10/2026.

    Bản cũ gom mục `apply` từ MỌI dashboard, kể cả bản đã bị bản nối tiếp thay: một mục bác sĩ đã HẠ khỏi `apply` ở bản
    mới (vd ITEM-06 mạch máu não 18/10, ITEM-06 Thận 21/10) vẫn bị đếm vào «mục apply có nguồn mới hơn chờ so» (Đài E-MOI),
    và các lát cắt có nhiều phiên bản (SuyTim_TongHop 5 bản) được rà theo bản cũ. «Cùng lát cắt, ngày mới hơn ⇒ thay bản cũ»
    lấy từ CHÍNH `dang_ky_chu_de.tach_ten` (một nguồn sự thật, không viết luật thứ hai). Tên không tách được hoặc thuộc
    nhóm không có phần chủ đề ⇒ GIỮ (thừa an toàn hơn bỏ sót)."""
    moi_nhat: dict[str, tuple[str, Path]] = {}
    giu: list[Path] = []
    for f in cac_tep:
        r = tach_ten(f.name)
        if not r or r[0] in NHOM_KHONG_CHU_DE:
            giu.append(f)
            continue
        lat_cat, _goc, ngay = r
        if lat_cat not in moi_nhat or ngay > moi_nhat[lat_cat][0]:
            moi_nhat[lat_cat] = (ngay, f)
    return sorted(giu + [f for _ngay, f in moi_nhat.values()])
# Kết luận ĐÓNG của bác sĩ: mục không còn là việc «chờ so». `can_cap_nhat` KHÔNG đóng — mục vẫn được đếm tới khi gói
# được cập nhật (lúc đó PMID đang dùng/nguồn mới đổi và mục tự rời danh sách). `da_cap_nhat` (29/10/2026) ĐÓNG: cập nhật
# bằng PHIÊN BẢN NỐI TIẾP giữ mục cũ `apply` + `flag` sang mục mới, nên PMID cũ không bao giờ đổi — trước vá, 7 mục U đã
# cập nhật 25/10 vẫn nằm mãi trong hòm việc. `ghi_vuot_qua_da_xet.py` chỉ nhận `da_cap_nhat` khi đo được gói đã cập nhật.
KET_LUAN_DONG = {"lac_chu_de", "chinh_nguon", "da_so_giu", "da_cap_nhat"}


def doc_da_xet(p: Path) -> dict:
    """Sổ BÁC SĨ đã xét (18/10/2026): {pmid đang dùng: {"pmid_moi_da_xet", "ket_luan", "ngay", "loi_bac_si"}}.

    Vì sao có: trước đây không có chỗ ghi «đã so» nên con số «N mục có tổng quan/guideline mới hơn» không bao giờ giảm
    (đo 18/10: 112/155 mục, 358 cặp — sàng lọc theo tiêu đề thấy 29 mục mọi nguồn «mới hơn» đều LẠC CHỦ ĐỀ, 4 mục là
    chính nguồn đang dùng). Chỉ `tools/ghi_vuot_qua_da_xet.py` ghi sổ này, theo lời bác sĩ. Sổ vắng/hỏng ⇒ coi như rỗng
    ⇒ mọi mục vẫn được đếm (không bao giờ im lặng như xanh).
    """
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    muc = d.get("muc") if isinstance(d, dict) else None
    return {str(k): v for k, v in muc.items() if isinstance(v, dict)} if isinstance(muc, dict) else {}


def da_xet_het(pmid: str, moi: list, da_xet: dict) -> bool:
    """True khi bác sĩ đã xét MỌI nguồn mới hiện có của mục với kết luận đóng. Nguồn MỚI chưa xét ⇒ mục tự mở lại."""
    v = da_xet.get(str(pmid))
    if not v or v.get("ket_luan") not in KET_LUAN_DONG or not moi:
        return False
    da = {str(x) for x in (v.get("pmid_moi_da_xet") or [])}
    return {str(b.get("pmid")) for b in moi} <= da


def nguon_chua_xet(pmid: str, moi: list, da_xet: dict) -> list:
    """Nguồn mới của mục mà sổ đã xét CHƯA ghi (16/12/2026); mọi nguồn đều đã xét ⇒ trả cả danh sách.

    Lỗi đo thật 16/12: mục 38852583 · 29422793 · 28631728 bác sĩ đã xét 12/12 (41201884 · 31320109 · 40628573) tự mở
    lại đúng luật vì PubMed trả thêm nguồn chưa xét (40089151, 40518897 · 33317930, 30848854 · 39718517) — nhưng báo cáo
    vẫn chọn trình nguồn ĐÃ xét (điểm cao nhất trên CẢ danh sách) ⇒ bác sĩ thấy lại đúng bài cũ, nguồn mới bị giấu.
    Mục `can_cap_nhat` (mọi nguồn đã xét, mục chưa đóng) vẫn trình nguồn đã xét làm lời nhắc.
    """
    v = da_xet.get(str(pmid)) or {}
    da = {str(x) for x in (v.get("pmid_moi_da_xet") or [])}
    con = [b for b in moi if str(b.get("pmid")) not in da]
    return con or list(moi)


def _diem_bai_moi(b: dict) -> int:
    """Xếp ưu tiên đọc: guideline > SR/MA; càng mới càng cao. KHÔNG phải chất lượng."""
    pts = " ".join(b.get("pubtype") or []).lower()
    d = 0
    if "guideline" in pts:
        d += 3
    if "meta-analysis" in pts or "systematic review" in pts:
        d += 1
    d += max(0, b.get("nam", 0) - 2024)
    return d


def _ket_luan_tu_abstract(xml: str, pmid: str) -> str:
    """Nguyên văn phần kết luận trong abstract của MỘT bài (efetch XML đã tải).

    Abstract có cấu trúc: lấy AbstractText nhãn CONCLUSION(S)/INTERPRETATION.
    Không cấu trúc: lấy 2 câu cuối. Không có abstract ⇒ nói thẳng.
    """
    m = re.search(rf"<PubmedArticle>(?:(?!</PubmedArticle>).)*?<PMID[^>]*>{pmid}</PMID>"
                  r"((?:(?!</PubmedArticle>).)*)</PubmedArticle>", xml, re.S)
    khoi = m.group(1) if m else ""
    if not khoi:
        return "«tóm tắt không tải được»"
    phan = re.findall(r'<AbstractText\b([^>]*)>((?:(?!</AbstractText>).)*)</AbstractText>',
                      khoi, re.S)
    if not phan:
        return "«bài không có abstract trên PubMed»"

    def sach(t: str) -> str:
        t = re.sub(r"<[^>]+>", "", SM.doi_sup_html(t))
        return re.sub(r"\s+", " ", t).strip()

    for thuoc_tinh, noi_dung in phan:
        nhan = (re.search(r'Label="([^"]*)"', thuoc_tinh) or [None, ""])[1].upper()
        if any(k in nhan for k in ("CONCLUSION", "INTERPRETATION")):
            return sach(noi_dung)
    # không nhãn kết luận → 2 câu cuối của toàn abstract, NÓI RÕ đó không phải mục kết luận
    toan = " ".join(sach(nd) for _, nd in phan)
    cau = SM.HET_CAU.split(toan)
    duoi = " ".join(cau[-2:]) if len(cau) >= 2 else toan
    return f"(abstract không có mục kết luận — trích 2 câu cuối) {duoi}"


# Tra rút bài theo LÔ (13/12/2026). Bản cũ gọi CLI MỘT lần cho mọi PMID với trần 240 giây: đo thật 13/12 lượt khoảng trống
# 1.594 PMID chạy trọn mất 704 giây (1.592 ok) ⇒ tiến trình bị cắt ở 240 giây, MỌI ứng viên rơi về «chưa kiểm rút bài», hàng
# chờ bản nối tiếp tụt 579 → 0 phiếu. Chia lô thì một lô hỏng chỉ mất đúng lô đó; hai lô liền nhau hỏng trọn (mạng/nguồn sập)
# thì dừng sớm — phần còn lại giữ «chưa kiểm» để lượt sau tra lại, không treo hàng giờ.
LO_RUT_BAI = 50                # số PMID mỗi lần gọi CLI (đo 13/12: ~0,44 giây/PMID ⇒ ~22 giây/lô)
TRAN_GIAY_LO_RUT = 240         # trần thời gian MỘT lô (gấp ~10 lần mức đo)
DUNG_SAU_LO_HONG = 2           # số lô liền nhau không ra phán quyết nào thì dừng


def _goi_cli_rut_bai(lo: list[str]) -> dict:
    """Gọi CLI chuỗi 3 tầng cho MỘT lô PMID, trả JSON đã đọc. Lỗi tiến trình/quá trần/JSON hỏng ⇒ ném lỗi cho bên gọi."""
    import importlib.util as _ilu_mea
    _sp_mea = _ilu_mea.spec_from_file_location("_bst_dccm", Path(__file__).resolve().parent / "ban_sao_tran.py")
    _bst_mea = _ilu_mea.module_from_spec(_sp_mea)
    _sp_mea.loader.exec_module(_bst_mea)
    cli = (_bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")) / "tools" / "check_citation_retraction.py"
    # VÁ 26/09/2026 (#38): venv đa nền (bin/python rồi Scripts/python.exe) — bản cũ chỉ dò
    # bố cục POSIX nên trên Windows chạy check_citation_retraction bằng python hệ thống
    # (thiếu thư viện) ⇒ mọi PMID mang nhãn «chưa kiểm rút bài» dù venv đủ thư viện.
    venv_py = _bst_mea.venv_python()
    py = str(venv_py) if venv_py is not None else sys.executable
    if not cli.exists():
        raise FileNotFoundError(str(cli))
    r = subprocess.run([py, str(cli), "--pmids", ",".join(lo), "--json"],
                       capture_output=True, text=True, timeout=TRAN_GIAY_LO_RUT,
                       cwd=cli.parent.parent, encoding="utf-8", errors="replace")
    return json.loads(r.stdout or "{}")


def _tra_rut_bai(pmids: list[str], goi=None, lo: int = LO_RUT_BAI) -> dict[str, str]:
    """Phán quyết rút bài qua CLI chuỗi 3 tầng (--json), theo lô `lo` PMID. PMID không có phán quyết ⇒ «chưa kiểm»
    (KHÔNG BIẾT không được thành ok). `goi(lo) -> dict` thay CLI khi kiểm thử."""
    nhan = {p: "⚠️ chưa kiểm rút bài" for p in pmids}
    if not pmids:
        return nhan
    goi = goi or _goi_cli_rut_bai
    hom_nay = dt.date.today().isoformat()
    hong_lien = 0
    for i in range(0, len(pmids), max(1, lo)):
        phan = pmids[i:i + max(1, lo)]
        co_phan_quyet = 0
        try:
            du_lieu = goi(phan) or {}
            for p, kq in du_lieu.items():
                if p not in nhan:
                    continue
                st = (kq or {}).get("status", "")
                if st in ("retracted", "retract_and_replace", "expression_of_concern"):
                    nhan[p] = (f"🔴 {kq.get('nature') or st} — notice PMID "
                               f"{kq.get('notice_pmid', '?')}; ĐỌC PHÁN QUYẾT trước khi dùng")
                    co_phan_quyet += 1
                elif st == "ok":
                    nhan[p] = f"✓ không phát hiện rút bài (tra {hom_nay})"
                    co_phan_quyet += 1
                # mọi status khác giữ «chưa kiểm» — KHÔNG BIẾT không được thành ok
        except FileNotFoundError:
            return nhan
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError, AttributeError, TypeError):
            pass
        hong_lien = 0 if co_phan_quyet else hong_lien + 1
        if hong_lien >= DUNG_SAU_LO_HONG:
            break
    return nhan


def _title_goc(pmids: list[str]) -> dict[str, str]:
    """Title tiếng Anh của các bài GỐC — đặt cạnh title bài mới để bác sĩ loại
    nhanh mục lạc chủ đề (đã ĐO: cosine title không phân tách được lạc/đúng —
    cặp lạc «Screening…USPSTF» đạt 0.550 > cặp đúng 0.468 vì trùng khung câu,
    nên KHÔNG lọc máy; làm cho sự lạc NHÌN THẤY ĐƯỢC thay vì lọc sai)."""
    ra: dict[str, str] = {}
    if not pmids:
        return ra
    try:
        with urllib.request.urlopen(
                f"{EUTILS}esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(pmids),
                timeout=40) as r:
            s = json.load(r).get("result", {})
        for p in pmids:
            ra[p] = (s.get(p) or {}).get("title", "")
    except (OSError, json.JSONDecodeError):
        pass
    return ra


def main() -> int:
    ap = argparse.ArgumentParser(description="Đặt cạnh kết luận đang dùng vs nguồn mới hơn")
    ap.add_argument("--top", type=int, default=12, help="số mục nặng ký đưa vào báo cáo")
    ap.add_argument("--gioi-han", type=int, default=0, help="chỉ quét N mục apply đầu (thử nhanh)")
    a = ap.parse_args()

    # VÁ 08/09/2026: lùi về bản git-vendor khi EBM-Dashboards vắng (mọi checkout
    # git-only) thay vì ném FileNotFoundError thô — xem
    # tools/ban_sao_tran.py::duong_cong_cu_pipeline.
    duong_vd = _bst_dccm_top.duong_cong_cu_pipeline("verify_dashboard.py", REPO)
    if duong_vd is None:
        print("⚪ Không tìm thấy verify_dashboard.py ở EBM-Dashboards/tools/ lẫn bản "
              "git-vendor — không đặt cạnh được trên máy này.")
        return 0
    vd = _nap("_vd_dc", duong_vd)
    kcv = _nap("_kcv_dc", REPO / "tools" / "kiem_chung_cu_vuot_qua.py")

    # ① gom mục apply có PMID (mỗi PMID một lần, nhớ mọi nơi nó xuất hiện) — CHỈ bản mới nhất của mỗi lát cắt
    tat_ca = sorted(DASH.glob("WebDashboard_*.html"))
    hien_hanh = chi_ban_moi_nhat(tat_ca, _tach_ten_chu_de())
    print(f"Dashboard hiện hành: {len(hien_hanh)}/{len(tat_ca)} (bỏ {len(tat_ca) - len(hien_hanh)} bản đã bị bản nối tiếp thay)")
    muc: dict[str, dict] = {}
    for f in hien_hanh:
        try:
            blk = vd.extract_data_block(f.read_text(encoding="utf-8", errors="replace"))
        except Exception:  # noqa: BLE001 — dashboard hỏng khối DATA thì bỏ qua, không chết cả lượt
            continue
        for c in vd.split_items(blk):
            if vd.field(c, "decision") != "apply":
                continue
            pm = (vd.field(c, "pmid") or "").strip()
            if not pm.isdigit():
                continue
            m = muc.setdefault(pm, {"title": vd.field(c, "title") or "(không tiêu đề)",
                                    "noi": [], "nam": None})
            m["noi"].append(f"{f.name} · {vd.field(c, 'id')}")
            n = re.search(r"(20\d\d)", vd.field(c, "dateVersion") or "")
            if n and m["nam"] is None:
                m["nam"] = int(n.group(1))

    ds = list(muc.items())
    if a.gioi_han:
        ds = ds[: a.gioi_han]
    print(f"Quét {len(ds)} PMID đang 'apply'…")

    # ② hỏi PubMed từng mục (tái dùng tool 14/08 — không tự dựng truy vấn)
    ung_vien = []
    da_xet = doc_da_xet(DA_XET)
    n_da_xet = hong = 0
    for i, (pm, m) in enumerate(ds, 1):
        moi = kcv.tong_quan_moi_hon(pm, m["nam"], None)
        if moi is None:  # không hỏi được (mạng/NCBI chặn) — khác «hỏi được, không có bài»
            hong += 1
        elif moi and da_xet_het(pm, moi, da_xet):
            n_da_xet += 1
        elif moi:
            tot = max(nguon_chua_xet(pm, moi, da_xet), key=_diem_bai_moi)
            ung_vien.append((_diem_bai_moi(tot), pm, m, tot))
        if i % 25 == 0:
            print(f"  …{i}/{len(ds)}")
        time.sleep(0.35)  # nhịp E-utilities không key
    if ds and hong == len(ds):
        print("Không hỏi được PubMed cho mục nào — kiểm mạng rồi chạy lại.")
        return 2

    ung_vien.sort(key=lambda x: -x[0])
    chon = ung_vien[: a.top]
    print(f"{len(ung_vien)} mục có nguồn tổng hợp mới hơn → đặt cạnh top {len(chon)}.")

    # ③ abstract nguồn mới (một lượt efetch) + tra rút bài + title EN bài gốc
    pmids_moi = [t["pmid"] for _, _, _, t in chon]
    title_goc = _title_goc([pm for _, pm, _, _ in chon])
    xml = ""
    if pmids_moi:
        url = (f"{EUTILS}efetch.fcgi?db=pubmed&retmode=xml&id="
               + urllib.parse.quote(",".join(pmids_moi)))
        try:
            with urllib.request.urlopen(url, timeout=40) as r:
                xml = r.read().decode("utf-8", "replace")
        except OSError:
            print("⚠️ không tải được abstract — báo cáo sẽ ghi «tóm tắt không tải được».")
    rut = _tra_rut_bai(pmids_moi)

    # ④ báo cáo đặt-cạnh
    hom_nay = dt.date.today().isoformat()
    ra = DASH / "derivatives" / f"DAT-CANH-CHUNG-CU-MOI_{hom_nay}.md"
    dong = [
        f"# ĐẶT CẠNH — chứng cứ đang `apply` vs nguồn tổng hợp mới hơn ({hom_nay})",
        "",
        f"> Quét {len(ds)} PMID đang `apply` · {len(ung_vien)} mục có tổng quan/guideline",
        f"> mới hơn · trình {len(chon)} mục nặng ký nhất (guideline > SR/MA, ưu tiên năm mới).",
        "> **Tool KHÔNG phán chiều** — nguồn mới có thể CỦNG CỐ hoặc LẬT kết luận đang",
        "> dùng; hai cột chỉ được đặt cạnh nhau, nguyên văn, để bác sĩ tự so. Không đổi",
        "> `decision`/`gradeLevel`.",
        "> ⚠️ Danh sách «liên quan» do chính PubMed trả (`pubmed_pubmed_reviews`) và",
        "> **có thể lạc chủ đề** (đã đo: không lọc máy được — cặp lạc còn giống khung",
        "> câu hơn cặp đúng). Title bài gốc in kèm để bác sĩ loại mục lạc trong vài",
        "> giây. Cần bác sĩ kiểm chứng.",
    ]
    if n_da_xet:
        dong.append(f"> ({n_da_xet} mục khác có nguồn mới hơn nhưng bác sĩ ĐÃ XÉT HẾT — sổ `vuot-qua-da-xet.json`; "
                    "nguồn MỚI xuất hiện thì mục tự mở lại.)")
    if hong:
        dong.append(f"> ⚠️ {hong} PMID KHÔNG hỏi được PubMed lượt này — chưa kiểm, không phải «không có bài mới».")
    dong.append("")
    for stt, (_, pm, m, tot) in enumerate(chon, 1):
        pts = ", ".join(tot.get("pubtype") or [])
        tg = title_goc.get(pm, "")
        dong += [
            f"## {stt}. {m['title']}",
            f"- **Đang dùng:** PMID {pm}" + (f" (năm ghi trên gói: {m['nam']})" if m["nam"] else "")
            + (f" — *{tg[:110]}*" if tg else ""),
            f"  - nơi dùng: {'; '.join(m['noi'][:3])}" + (" …" if len(m["noi"]) > 3 else ""),
            f"- **Nguồn tổng hợp mới hơn:** {tot['title']} — *{tot['journal']}*, "
            f"{tot['nam']} · PMID {tot['pmid']} · [{pts}] · {rut.get(tot['pmid'], '⚠️ chưa kiểm rút bài')}",
            f"  - **Kết luận nguyên văn (abstract):** {_ket_luan_tu_abstract(xml, tot['pmid'])}",
        ]
        da_truoc = [str(x) for x in ((da_xet.get(pm) or {}).get("pmid_moi_da_xet") or [])]
        if da_truoc and str(tot["pmid"]) not in da_truoc:
            dong.append(f"  - mục MỞ LẠI vì có nguồn chưa xét; bác sĩ đã xét "
                        f"{(da_xet.get(pm) or {}).get('ngay') or '(không ghi ngày)'}: PMID {', '.join(da_truoc)}")
        dong.append("")
    if len(ung_vien) > len(chon):
        dong += [f"_Còn {len(ung_vien) - len(chon)} mục khác có nguồn mới hơn — chạy lại với "
                 f"`--top {len(ung_vien)}` để xem đủ, hoặc đọc báo cáo kiem_chung_cu_vuot_qua._", ""]
    dong += ["---", "Sinh bởi `tools/dat_canh_chung_cu_moi.py` — đặt cạnh, không phán chiều "
             "(BH28), không ghi vào dashboard (BH10). Cần bác sĩ kiểm chứng."]
    ra.parent.mkdir(parents=True, exist_ok=True)
    ra.write_text("\n".join(dong), encoding="utf-8", newline="\n")
    print(f"→ {ra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
