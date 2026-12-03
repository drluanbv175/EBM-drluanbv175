#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐIỀN PMID VÀO «Accession Number» CHO BẢN GHI ENDNOTE CHỈ KHỚP QUA DOI — chạy khô mặc định (03/12/2026).

Vì sao có (bác sĩ 03/12/2026 duyệt «làm các bước nâng cấp được đề xuất», việc C): bộ đối chiếu ba nơi
(`tools/doi_chieu_ba_noi.py`) nhận một nguồn/TLTK có mặt khi BẤT KỲ định danh nào khớp (#583, #585), và liệt kê riêng những
nguồn chỉ tìm thấy qua DOI («khop_dinh_danh_phu»). Công cụ này xét từng nguồn đó và chỉ điền PMID vào ĐÚNG chỗ còn trống.

Đo 03/12/2026 trên thư viện thật (5 nguồn chỉ khớp qua DOI) — giả định «bản ghi thiếu PMID» chỉ đúng cho 1/5:
  • 3 bản mang mã Web of Science («WOS:…») ở Accession Number — mã của nguồn nhập, KHÔNG BAO GIỜ ghi đè; khớp qua DOI là đúng.
  • 1 bản mang «PMID: 35687369» — cảm biến `endnote_suc_khoe.tra_dinh_danh` nay đọc được dạng này (cùng bản vá).
  • 1 bản (rec 6499) Accession Number TRỐNG — chỗ duy nhất cần điền.

Luật (đọc trước khi sửa):
  • Cặp PMID↔DOI lấy từ PubMed efetch (DOI do PubMed ghi cho PMID), KHÔNG từ trí nhớ hay từ dashboard. PubMed không trả
    bản ghi hoặc không ghi DOI ⇒ KHÔNG ĐO ĐƯỢC (không bao giờ điền). NCBI chặn IP ⇒ mã 2, trừ khi bác sĩ cho lùi sang
    Europe PMC (`--europepmc-khi-ncbi-chan`, độc lập NCBI, báo cáo ghi rõ nguồn).
  • Chỉ điền khi Accession Number TRỐNG. Đúng PMID (số trần hoặc «PMID: n») ⇒ đã đúng. PMID KHÁC ⇒ mâu thuẫn, chỉ báo.
    Mã khác (WoS, mã nội bộ…) ⇒ giữ nguyên, chỉ báo. Bản ghi trong thùng rác ⇒ không điền. Một bản ghi KHÁC đã mang PMID
    này ⇒ không điền (tránh hai bản ghi cùng PMID), chỉ báo.
  • --ap-dung: sao lưu sdb.eni TRƯỚC (`tom_tat_endnote_vi.sao_luu_thu_vien`; hỏng ⇒ không ghi gì) · đọc lại trường ngay
    trước khi ghi (đổi từ lúc đo ⇒ bỏ qua bản đó) · ghi rồi đọc lại (`EndNoteMac.ghi_truong`, qua KHOÁ GHI — bác sĩ đang thao
    tác thì chờ/bỏ lượt). Nhả khoá ghi ⇒ chuỗi sự kiện có sẵn làm mới bộ đối chiếu ba nơi rồi vault Obsidian.
  • Không tự mở và KHÔNG BAO GIỜ đóng EndNote; không xoá bản ghi; không sửa thẳng sdb.eni. Gọi PubMed miễn phí, không gọi
    Claude API hay dịch vụ tính phí (KN-08). Lượt `--ap-dung` chỉ chạy trong phiên có bác sĩ.

Dùng:
  python3 tools/dien_pmid_endnote.py                          # chạy khô, ứng viên từ ảnh chụp đối chiếu ba nơi
  python3 tools/dien_pmid_endnote.py --pmid 39944421          # chỉ xét các PMID này
  python3 tools/dien_pmid_endnote.py --ap-dung [--json]
  python3 tools/dien_pmid_endnote.py --europepmc-khi-ncbi-chan
Mã thoát: 0 không còn bản cần điền · 1 còn bản cần điền (chạy khô) hoặc ghi lỗi · 2 không đo được (EndNote chưa mở đúng
thư viện, NCBI chặn, ảnh chụp vắng, hoặc có nguồn KHÔNG ĐO ĐƯỢC) · 3 tham số sai.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
MA_OK, MA_CON_VIEC, MA_KHONG_DO, MA_THAM_SO = 0, 1, 2, 3
TRUONG = "Accession Number"
TRUONG_DOI = "DOI"
LOAI = ("trong", "da_dung", "pmid_khac", "ma_khac", "thung_rac", "trung", "khong_thay", "khong_do")
_PMID = re.compile(r"(?:PMID:\s*)?(\d{1,9})", re.I)


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, ROOT / "tools" / tep)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


# ── ứng viên ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def ung_vien_tu_anh_chup(anh: dict | None) -> list[str] | None:
    """PMID của mọi nguồn Áp dụng / TLTK đề tài mà bộ đối chiếu chỉ thấy qua DOI. Ảnh chụp vắng/hỏng ⇒ None (không đo
    được — KHÔNG phải «không có ứng viên»). Định danh không phải PMID (nguồn khoá DOI) bị bỏ: không có PMID để điền."""
    if not isinstance(anh, dict) or not isinstance(anh.get("bang"), dict):
        return None
    bang = anh["bang"]
    tho = list(bang.get("khop_dinh_danh_phu") or [])
    for d in bang.get("de_tai") or []:
        if isinstance(d, dict):
            tho += list(d.get("khop_dinh_danh_phu") or [])
    ra = []
    for x in tho:
        m = re.fullmatch(r"(?:PMID\s+)?(\d{1,9})", str(x or "").strip(), flags=re.I)
        if m and m.group(1) not in ra:
            ra.append(m.group(1))
    return sorted(ra, key=int)


def phan_loai_truong(acc: str | None, pmid: str) -> str:
    """Accession Number hiện có → loại. None = không đọc được."""
    if acc is None:
        return "khong_do"
    s = acc.strip()
    if not s:
        return "trong"
    m = _PMID.fullmatch(s)
    if m:
        return "da_dung" if m.group(1) == pmid else "pmid_khac"
    return "ma_khac"


def _ma_ngan(ma: str) -> str:
    """`<RecordID database="1" recNum="6528" />` → «rec 6528» (số bản ghi bác sĩ thấy trong EndNote)."""
    m = re.search(r'recNum="(\d+)"', ma)
    return f"rec {m.group(1)}" if m else ma


def _so_rec(ma: str) -> int | None:
    m = re.search(r'recNum="(\d+)"', ma or "")
    return int(m.group(1)) if m else None


# ── đo và điền ────────────────────────────────────────────────────────────────────────────────────────────────────────
def lay_cap(pmids: list[str], lay_pm, lay_ep, ncbi_chan=RuntimeError) -> tuple[dict, str]:
    """({pmid: doi đã chuẩn hoá hoặc ""}, nhãn nguồn). PubMed trước; NCBI chặn mà được phép ⇒ Europe PMC. PMID vắng trong
    kết quả = nguồn không trả bản ghi (người gọi báo KHÔNG ĐO ĐƯỢC)."""
    try:
        meta, nguon = lay_pm(pmids), "PubMed efetch"
    except ncbi_chan:
        if lay_ep is None:
            raise
        meta, nguon = lay_ep(pmids), "Europe PMC (NCBI chặn IP — cờ --europepmc-khi-ncbi-chan)"
    return {p: str((meta.get(p) or {}).get("doi") or "").strip().lower() for p in pmids if p in meta}, nguon


def do_va_dien(endnote, pmids: list[str], *, ap_dung: bool, lay_pm, lay_ep=None, thung_rac=None, sao_luu=None,
               ncbi_chan=RuntimeError) -> dict:
    """Xét từng PMID; `ap_dung` ⇒ điền các bản loại «trong». Lỗi nguồn (NcbiChan, RuntimeError) ném cho người gọi —
    không đo được thì không báo gì là «đúng». `thung_rac(list[int]) -> set[int]` = rec đang ở thùng rác (đọc chỉ-đọc)."""
    bc: dict = {"pmid": len(pmids), "nguon_cap": None, "dem": dict.fromkeys(LOAI, 0), "chi_tiet": [], "se_dien": 0,
                "da_dien": 0, "loi": [], "sao_luu": None}
    if not pmids:
        return bc
    cap, bc["nguon_cap"] = lay_cap(pmids, lay_pm, lay_ep, ncbi_chan)

    def them(p: str, loai: str, **kw) -> None:
        bc["dem"][loai] += 1
        bc["chi_tiet"].append(dict({"pmid": p, "loai": loai}, **kw))

    doi_cua = {}
    for p in pmids:
        if p not in cap:
            them(p, "khong_do", ly_do="nguồn PMID↔DOI không trả bản ghi cho PMID này")
        elif not re.fullmatch(r"10\.\d{4,9}/\S+", cap[p]):
            them(p, "khong_do", ly_do="nguồn không ghi DOI cho PMID này — không xác minh được cặp, không điền")
        else:
            doi_cua[p] = cap[p]
    if not doi_cua:
        return bc
    dois = sorted(set(doi_cua.values()))
    theo_doi = endnote.tim_khop(dois + ["https://doi.org/" + d for d in dois], TRUONG_DOI)
    theo_pm = endnote.tim_khop(sorted(doi_cua) + [f"PMID: {p}" for p in sorted(doi_cua)], TRUONG)
    ban_ghi = {p: list(dict.fromkeys((theo_doi.get(d) or []) + (theo_doi.get("https://doi.org/" + d) or [])))
               for p, d in doi_cua.items()}
    moi_rec = sorted({r for rs in ban_ghi.values() for r in rs})
    acc = endnote.doc_truong(moi_rec, TRUONG) if moi_rec else {}
    rac = (thung_rac or (lambda _r: set()))([n for n in (_so_rec(r) for r in moi_rec) if n is not None]) if moi_rec else set()
    can_dien: list[tuple[str, str]] = []
    for p, d in doi_cua.items():
        if not ban_ghi[p]:
            them(p, "khong_thay", doi=d, ly_do="không bản ghi nào của thư viện mang DOI này (bộ đối chiếu đã đổi?)")
            continue
        da_mang = set((theo_pm.get(p) or []) + (theo_pm.get(f"PMID: {p}") or []))
        for r in ban_ghi[p]:
            loai = phan_loai_truong(acc.get(r), p)
            if loai == "trong" and _so_rec(r) in rac:
                loai = "thung_rac"
            elif loai == "trong" and da_mang - {r}:
                loai = "trung"
            kw = {"doi": d, "ma": r, "hien_co": (acc.get(r) or "").strip()[:60]}
            if loai == "trung":
                kw["ly_do"] = "bản ghi khác đã mang PMID này: " + ", ".join(_ma_ngan(x) for x in sorted(da_mang - {r}))
            them(p, loai, **kw)
            if loai == "trong":
                can_dien.append((p, r))
    bc["se_dien"] = len(can_dien)
    if not ap_dung or not can_dien:
        return bc

    bc["sao_luu"] = str((sao_luu or (lambda: _nap("_tt_dien_pmid", "tom_tat_endnote_vi.py").sao_luu_thu_vien(
        endnote.thu_vien)))())   # hỏng ⇒ ném, chưa ghi gì
    lai = endnote.doc_truong([r for _, r in can_dien], TRUONG)
    ghi: list[tuple[str, str]] = []
    for p, r in can_dien:
        if r not in lai or (lai[r] or "").strip():
            bc["loi"].append(f"{_ma_ngan(r)} (PMID {p}): Accession Number đổi từ lúc đo — bỏ qua, chạy lại để đo lại")
            continue
        ghi.append((r, p))
    if ghi:
        for r, loi in endnote.ghi_truong(ghi, TRUONG).items():
            if loi:
                bc["loi"].append(f"{_ma_ngan(r)}: {loi}")
            else:
                bc["da_dien"] += 1
    return bc


NHAN = (("trong", "Accession Number TRỐNG — {lam} PMID (cặp PMID↔DOI đã xác minh)"),
        ("da_dung", "Đã mang đúng PMID (số trần hoặc «PMID: n») — không cần điền"),
        ("ma_khac", "Mang mã KHÁC (vd Web of Science «WOS:…») — GIỮ NGUYÊN; khớp qua DOI là đúng"),
        ("pmid_khac", "Mang PMID KHÁC — định danh mâu thuẫn, KHÔNG ghi, xem tay"),
        ("thung_rac", "Bản ghi ở thùng rác — không điền"),
        ("trung", "Bản ghi khác đã mang PMID này — không điền (tránh hai bản ghi cùng PMID)"),
        ("khong_thay", "Không bản ghi nào mang DOI — chỉ báo"),
        ("khong_do", "KHÔNG ĐO ĐƯỢC — không phải «đã đúng»"))


def in_bao_cao(bc: dict, ap_dung: bool, ra=print) -> None:
    d = bc["dem"]
    ra(f"✓ PMID cho bản ghi EndNote chỉ khớp qua DOI: {bc['pmid']} PMID · trống {d['trong']} · đã đúng {d['da_dung']} · "
       f"mã khác giữ nguyên {d['ma_khac']} · PMID khác {d['pmid_khac']} · thùng rác {d['thung_rac']} · trùng {d['trung']} · "
       f"không thấy {d['khong_thay']} · KHÔNG ĐO ĐƯỢC {d['khong_do']}")
    if bc.get("nguon_cap"):
        ra(f"   Cặp PMID↔DOI: {bc['nguon_cap']}")
    lam = "đã điền" if ap_dung else "sẽ điền"
    for loai, tieu_de in NHAN:
        ds = [x for x in bc["chi_tiet"] if x["loai"] == loai]
        if not ds:
            continue
        ra(f"   {tieu_de.format(lam=lam)}: {len(ds)}")
        for x in ds[:40]:
            phu = " · ".join(s for s in (f"[{_ma_ngan(x['ma'])}]" if x.get("ma") else "", f"DOI {x['doi']}" if x.get("doi") else "",
                                         f"hiện có «{x['hien_co']}»" if x.get("hien_co") else "", x.get("ly_do", "")) if s)
            ra(f"     – PMID {x['pmid']} {phu}".rstrip())
    if bc.get("sao_luu"):
        ra(f"   Sao lưu trước khi ghi: {bc['sao_luu']}")
    if ap_dung:
        ra(f"   Đã điền {bc['da_dien']}/{bc['se_dien']}")
    for loi in bc["loi"][:12]:
        ra(f"   ✗ {loi}")
    if not ap_dung:
        ra("Chạy khô — chưa ghi gì." + (" Thêm --ap-dung để điền (sao lưu sdb.eni trước; phiên có bác sĩ)." if bc["se_dien"] else ""))


def ma_thoat(bc: dict, ap_dung: bool) -> int:
    if bc["loi"] or (not ap_dung and bc["se_dien"]):
        return MA_CON_VIEC
    return MA_KHONG_DO if bc["dem"]["khong_do"] else MA_OK


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--pmid", nargs="*", default=[], help="chỉ xét các PMID này (mặc định: ứng viên từ ảnh chụp đối chiếu)")
    ap.add_argument("--ap-dung", action="store_true", help="điền thật (mặc định chạy khô)")
    ap.add_argument("--europepmc-khi-ncbi-chan", action="store_true",
                    help="NCBI chặn IP thì lấy cặp PMID↔DOI từ Europe PMC (mặc định: không đo được, mã 2)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if any(not re.fullmatch(r"\d{1,9}", p) for p in a.pmid):
        print("✗ PMID phải là số")
        return MA_THAM_SO
    if a.pmid:
        pmids = list(dict.fromkeys(a.pmid))
    else:
        DC = _nap("_dc_dien_pmid", "doi_chieu_ba_noi.py")
        pmids = ung_vien_tu_anh_chup(DC.doc_anh_chup())
        if pmids is None:
            print(f"⚪ Không đo được: chưa có ảnh chụp đối chiếu ba nơi ({DC.TEP_ANH_CHUP}) — chạy "
                  f"`{DC.LENH_XEM_DOI_CHIEU}` trước, hoặc dùng --pmid")
            return MA_KHONG_DO
        if not pmids:
            print("✓ Ảnh chụp đối chiếu ba nơi không có nguồn nào chỉ khớp qua DOI — không có gì để điền.")
            return MA_OK

    N = _nap("_nap_endnote_dien_pmid", "nap_endnote_chu_de.py")
    sk = _nap("_sk_dien_pmid", "endnote_suc_khoe.py")
    try:
        if not N._la_mac():
            raise N.KhongChayDuoc("ghi trường EndNote chỉ chạy trên macOS (AppleScript điều khiển EndNote)")
        ch = N.doc_cau_hinh()
        if ch is None:
            hong = N.ly_do_cau_hinh_hong()
            raise N.KhongChayDuoc(f"tệp cấu hình hỏng — xem {N.CAU_HINH} ({hong})" if hong else
                                  f"chưa cấu hình thư viện EndNote ({N.CAU_HINH}) — chạy tools/nap_endnote_chu_de.py "
                                  "--ghi-cau-hinh \"<đường dẫn .enl>\"")
        endnote = N.EndNoteMac(ch["ung_dung"], Path(ch["thu_vien"]))
        if not endnote.dang_mo_dung_thu_vien():
            raise N.KhongChayDuoc(f"EndNote chưa mở thư viện {Path(ch['thu_vien']).name} — mở thư viện rồi chạy lại "
                                  "(công cụ không tự mở EndNote)")
    except N.KhongChayDuoc as e:
        print(f"⚪ Không đo được: {e}")
        return MA_KHONG_DO

    def thung_rac(rec: list[int]) -> set[int]:
        return set(sk.kiem_thung_rac(Path(ch["thu_vien"]), rec)["da_vao_thung_rac"])

    try:
        bc = do_va_dien(endnote, pmids, ap_dung=a.ap_dung, lay_pm=N.lay_pubmed,
                        lay_ep=N.lay_europepmc if a.europepmc_khi_ncbi_chan else None, thung_rac=thung_rac,
                        ncbi_chan=N.NcbiChan)
    except N.NcbiChan:
        print("⚪ Không đo được: NCBI đang chặn IP mạng này — không xác minh được cặp PMID↔DOI thì không điền. Chờ NCBI gỡ "
              "chặn, hoặc chạy lại với --europepmc-khi-ncbi-chan.")
        return MA_KHONG_DO
    except (RuntimeError, OSError, ET.ParseError, sqlite3.Error) as e:
        print(f"✗ {type(e).__name__}: {e} — không ghi gì sau lỗi này"[:300])
        return MA_KHONG_DO
    in_bao_cao(bc, a.ap_dung)
    if a.json:
        print(json.dumps(bc, ensure_ascii=False, indent=2))
    return ma_thoat(bc, a.ap_dung)


if __name__ == "__main__":
    sys.exit(main())
