#!/usr/bin/env python3
"""Đối chiếu kho tóm tắt tiếng Việt `TomTatChungCu` ↔ hồ sơ nguồn «04 Bằng chứng» của vault (I8, 13/12/2026) — CHỈ ĐỌC.

Vì sao: số đo cloud 12/12/2026 — kho có 432 cặp Word/PDF, manifest vault ghi `tom_tat.so` = 416. Hai con số đếm HAI thứ khác nhau
(bản tóm tắt đã dựng · hồ sơ nguồn của vault ghi «có bản»), nhưng không công cụ nào nói chênh lệch nằm ở đâu ⇒ không phân biệt được
«lệch do lỗi đồng bộ» với «lệch đúng thiết kế». Công cụ này xếp MỖI bản tóm tắt vào đúng một hàng và MỖI hồ sơ «có bản» vào đúng một
bản, rồi cộng kiểm cả hai chiều.

Hàng của bản tóm tắt (mỗi khoá `_nguon/<khoá>.json` đúng một hàng):
  trong_vault           — ≥ 1 hồ sơ nguồn vault ghi `tom_tat_tieng_viet: "co"` tra ra bản này (cùng luật `KhoTomTat.tra`: PMID trước)
  ho_so_khong_nhan      — 🔴 vault có hồ sơ cho định danh này mà hồ sơ KHÔNG ghi «co» (lệch đồng bộ thật)
  muc_chinh_thieu_ho_so — 🔴 định danh là nguồn CHÍNH của một mục dashboard đã xuất mà vault không có hồ sơ (lệch thật)
  chi_nhac_ngoai_muc    — chỉ xuất hiện trong dashboard đã xuất NGOÀI nguồn chính của mục ⇒ theo thiết kế không thành hồ sơ
                          (`xuat_obsidian.gom_hub` chỉ gom nguồn chính)
  ngoai_dashboard       — không dashboard đã xuất nào nhắc tới (vd bản dựng cho đề tài) ⇒ không thuộc vault chứng cứ
  khong_dinh_danh       — tệp `_nguon` không có PMID lẫn DOI
Chiều hồ sơ: hồ sơ «co» mà kho không tra ra bản ⇒ 🔴; NHIỀU hồ sơ cùng tra ra MỘT bản ⇒ 🟠 «hồ sơ đôi» — cùng một bài có hai hồ sơ
nguồn (một khoá PMID, một khoá DOI) vì có dashboard trích bài đó chỉ bằng DOI; đây là chỗ hai con số chênh nhau mà KHÔNG phải mất bản.

Ranh giới: chỉ đọc kho, manifest + khung YAML hồ sơ nguồn, dashboard đã xuất; chỉ ghi `state/doi-chieu-tom-tat-vault.json` khi có `--ghi` (số đếm + mã, không nội dung); không in nội dung tóm
tắt hay tiêu đề — chỉ khoá/định danh và số đếm. Không đo được (kho/manifest/trang không đọc được) ⇒ mã 2, KHÔNG BAO GIỜ «khớp».
Mã thoát: 0 khớp (mọi bản và mọi hồ sơ xếp được, phép cộng hai chiều đúng, không 🔴) · 1 có 🔴 · 2 không đo được · 4 tham số sai.

NỐI DÂY 21/12/2026 (QĐ-4, bác sĩ: «Duyệt theo khuyến nghị»): một lượt đo mất ~2 phút nên hòm việc KHÔNG gọi trực tiếp — tác vụ
`kiem-tra-hoan-thien-he-thong-thang` chạy `--ghi` mỗi tháng; `tu_de_xuat_viec.giac_quan_tom_tat_vault` chỉ ĐỌC tệp trạng thái
(vắng/cũ/không đo được ⇒ ⚪, không bao giờ «khớp»). Đo tay: `python3 tools/doi_chieu_tom_tat_vault.py --ghi`.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (OSError, ValueError):
        pass

HANG = ("trong_vault", "ho_so_khong_nhan", "muc_chinh_thieu_ho_so", "chi_nhac_ngoai_muc", "ngoai_dashboard", "khong_dinh_danh")
HANG_DO = ("ho_so_khong_nhan", "muc_chinh_thieu_ho_so")
NHAN = {"trong_vault": "có hồ sơ nguồn vault tra ra bản", "ho_so_khong_nhan": "🔴 vault có hồ sơ mà hồ sơ KHÔNG nhận bản",
        "muc_chinh_thieu_ho_so": "🔴 nguồn chính của mục đã xuất mà vault thiếu hồ sơ",
        "chi_nhac_ngoai_muc": "chỉ nhắc ngoài nguồn chính của mục (đúng thiết kế: không thành hồ sơ)",
        "ngoai_dashboard": "không dashboard đã xuất nào nhắc (ngoài vault chứng cứ)", "khong_dinh_danh": "tệp không có PMID/DOI"}
DUOI = "_TomTatChungCu"
TEP_TRANG_THAI = Path(__file__).resolve().parent.parent / "state" / "doi-chieu-tom-tat-vault.json"
THU_MUC_HO_SO = "04 Bằng chứng"


def _chuan_doi(d) -> str:
    return str(d or "").strip().lower()


def _chuan_pmid(p) -> str:
    s = str(p or "").strip()
    return s if s.isdigit() else ""


def phan_hang(kho_ban: dict[str, dict], dung: dict[str, list[str]], ho_so_khac: dict[tuple[str, str], str],
              muc_chinh: set[tuple[str, str]], van_dashboard: str) -> dict[str, str]:
    """Hàm THUẦN. `kho_ban` {khoá: {"pmid","doi"}} · `dung` {khoá bản: [hồ sơ «co» tra ra nó]} · `ho_so_khac` {(loại, giá trị):
    trạng thái} của hồ sơ KHÔNG ghi «co» (chỉ mục theo CẢ PMID lẫn DOI) · `muc_chinh` khoá nguồn chính của mục dashboard đã xuất ·
    `van_dashboard` văn bản thường hoá (chữ thường) gộp các dashboard đã xuất. Trả {khoá: hàng}."""
    ra: dict[str, str] = {}
    for khoa, b in sorted(kho_ban.items()):
        pmid, doi = _chuan_pmid(b.get("pmid")), _chuan_doi(b.get("doi"))
        ung = ([("PMID", pmid)] if pmid else []) + ([("DOI", doi)] if doi else [])
        if dung.get(khoa):
            ra[khoa] = "trong_vault"
        elif not ung:
            ra[khoa] = "khong_dinh_danh"
        elif any(k in ho_so_khac for k in ung):
            ra[khoa] = "ho_so_khong_nhan"
        elif any(k in muc_chinh for k in ung):
            ra[khoa] = "muc_chinh_thieu_ho_so"
        elif (pmid and re.search(r"(?<!\d)%s(?!\d)" % re.escape(pmid), van_dashboard)) or (doi and doi in van_dashboard):
            ra[khoa] = "chi_nhac_ngoai_muc"
        else:
            ra[khoa] = "ngoai_dashboard"
    return ra


def tong_hop(ra: dict[str, str], dung: dict[str, list[str]], so_ho_so_co: int, ho_so_khong_ban: list[str], cap: dict,
             hong: list, trung: list) -> dict:
    """Bảng + phép cộng kiểm HAI chiều: Σ hàng = số bản của kho; Σ hồ sơ «co» = Σ hồ sơ tra ra một bản + hồ sơ không tra ra bản."""
    dem = Counter(ra.values())
    bang = {h: dem.get(h, 0) for h in HANG}
    doi = {k: sorted(v) for k, v in sorted(dung.items()) if len(v) > 1}
    loi = []
    if sum(bang.values()) != len(ra):
        loi.append("Σ hàng %d ≠ số bản của kho %d" % (sum(bang.values()), len(ra)))
    tra_ra = sum(len(v) for v in dung.values())
    if tra_ra + len(ho_so_khong_ban) != so_ho_so_co:
        loi.append("hồ sơ «co» %d ≠ hồ sơ tra ra bản %d + hồ sơ không tra ra bản %d" % (so_ho_so_co, tra_ra, len(ho_so_khong_ban)))
    if bang["trong_vault"] != len([k for k, v in dung.items() if v]):
        loi.append("bản «trong vault» %d ≠ số bản được hồ sơ tra ra %d" % (bang["trong_vault"], len([k for k, v in dung.items() if v])))
    do = sum(bang[h] for h in HANG_DO) + len(ho_so_khong_ban) + len(cap.get("thieu_ve") or []) + len(hong) + len(loi)
    return {"bang": bang, "so_ban": len(ra), "so_ho_so_co": so_ho_so_co, "ho_so_doi": doi, "so_ho_so_doi_thua": tra_ra - len(
        [k for k, v in dung.items() if v]), "ho_so_khong_ban": ho_so_khong_ban, "cap": cap, "hong": hong, "trung": trung,
            "loi_cong": loi, "ma": 1 if do else 0}


def _yaml(van: str) -> dict:
    """Khung YAML đầu trang của bộ sinh vault (`khoá: <JSON>` một dòng)."""
    ra: dict = {}
    dong = van.split("\n")
    if not dong or dong[0].strip() != "---":
        return ra
    for d in dong[1:]:
        if d.strip() == "---":
            break
        m = re.match(r"^([a-z_]+):\s*(.+)$", d)
        if m:
            try:
                ra[m.group(1)] = json.loads(m.group(2))
            except ValueError:
                pass
    return ra


def doc_ho_so(vault: Path, tep_vault) -> tuple[list[tuple[str, str, str]], dict, str]:
    """([(tên hồ sơ, pmid, doi) của hồ sơ ghi «co»], {(loại, giá trị): trạng thái} của hồ sơ KHÔNG ghi «co», lỗi). Trang không đọc
    được ⇒ lỗi (không đo được), không bỏ qua im lặng."""
    co: list = []
    khac: dict = {}
    for rel in sorted(r for r in tep_vault if r.startswith(THU_MUC_HO_SO + "/") and r.endswith(".md")):
        try:
            y = _yaml((vault / rel).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as e:
            return [], {}, "không đọc được hồ sơ nguồn (%s)" % type(e).__name__
        p, d = _chuan_pmid(y.get("pmid")), _chuan_doi(y.get("doi"))
        tt = str(y.get("tom_tat_tieng_viet") or "")
        if tt == "co":
            co.append((Path(rel).stem, p, d))
        else:
            for k in ([("PMID", p)] if p else []) + ([("DOI", d)] if d else []):
                khac.setdefault(k, tt)
    return co, khac, ""


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, Path(__file__).resolve().with_name(tep))
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


def do(goc: Path, vault: Path, thu_muc: Path | None, X, TT) -> tuple[dict | None, str]:
    """(kết quả tong_hop + chi tiết, lỗi không đo được)."""
    kho = TT.nap_kho(thu_muc)
    if not kho.do_duoc:
        return None, "kho tóm tắt: %s" % kho.loi
    try:
        mf = X.doc_manifest(vault)
    except Exception as e:  # noqa: BLE001
        return None, "manifest vault (%s)" % type(e).__name__
    if not mf or not mf.get("tep"):
        return None, "vault chưa có manifest"
    co, khac, loi = doc_ho_so(vault, list(mf["tep"]))
    if loi:
        return None, loi
    ban = {id(b): b for b in list(kho.theo_pmid.values()) + list(kho.theo_doi.values())}
    kho_ban = {b.khoa: {"pmid": b.tt.get("pmid"), "doi": b.tt.get("doi")} for b in ban.values()}
    dung: dict[str, list[str]] = {k: [] for k in kho_ban}
    khong_ban: list[str] = []
    for ten, p, d in co:
        b = kho.tra(p, d)
        if b is None:
            khong_ban.append(ten)
        else:
            dung.setdefault(b.khoa, []).append(ten)
    muc_chinh: set = set()
    van: list[str] = []
    gop = mf.get("gop_doi") or {}            # DOI đã gộp về hồ sơ PMID của cùng bài (22/12/2026) ⇒ so theo PMID
    for ten, r in sorted((mf.get("nguon") or {}).items()):
        if r.get("trang_thai") != "xuat":
            continue
        p = Path(goc) / "EBM-Dashboards" / ten
        try:
            van.append(p.read_text(encoding="utf-8", errors="replace").lower())
        except OSError as e:
            return None, "dashboard đã xuất %s (%s)" % (ten, type(e).__name__)
        data, _ = X.doc_dashboard(p)
        for it in (data or {}).get("items") or []:
            k = X.khoa_hub(*X.dinh_danh_muc(it))
            if k and k[0] == "DOI" and gop.get(k[1]):
                k = ("PMID", str(gop[k[1]]))
            if k:
                muc_chinh.add((k[0], _chuan_doi(k[1]) if k[0] == "DOI" else _chuan_pmid(k[1])))
    ra = phan_hang(kho_ban, dung, khac, muc_chinh, "\n".join(van))
    docx = {q.name[: -len(DUOI + ".docx")] for q in thu_muc.glob("*%s.docx" % DUOI)}
    pdf = {q.name[: -len(DUOI + ".pdf")] for q in thu_muc.glob("*%s.pdf" % DUOI)}
    cap = {"so_cap": len(docx & pdf), "thieu_ve": sorted(docx ^ pdf), "cap_khong_ban": sorted((docx & pdf) - set(kho_ban)),
           "ban_khong_cap": sorted(set(kho_ban) - (docx & pdf))}
    th = tong_hop(ra, dung, len(co), sorted(khong_ban), cap, list(kho.hong), list(kho.trung))
    th["theo_hang"] = {h: sorted(k for k, v in ra.items() if v == h) for h in HANG if h != "trong_vault"}
    th["manifest_tom_tat_so"] = (mf.get("tom_tat") or {}).get("so")
    return th, ""


def ban_ghi_trang_thai(th: dict | None, loi: str, luc: str) -> dict:
    """Bản ghi tệp trạng thái cho hòm việc — chỉ số đếm, mã và định danh khoá, không nội dung tóm tắt/tiêu đề."""
    if th is None:
        return {"luc": luc, "do_duoc": False, "loi": loi[:200], "ma": 2}
    return {"luc": luc, "do_duoc": True, "ma": th["ma"], "so_ban": th["so_ban"], "so_ho_so_co": th["so_ho_so_co"],
            "ho_so_khong_nhan": th["bang"]["ho_so_khong_nhan"], "muc_chinh_thieu_ho_so": th["bang"]["muc_chinh_thieu_ho_so"],
            "ho_so_khong_ban": len(th["ho_so_khong_ban"]), "thieu_ve": len(th["cap"].get("thieu_ve") or []),
            "hong": len(th["hong"]), "loi_cong": len(th["loi_cong"]), "so_ho_so_doi_thua": th["so_ho_so_doi_thua"]}


def ghi_trang_thai(bg: dict, tep: Path | None = None) -> Path:
    """Ghi nguyên tử (tệp tạm rồi thay) để hòm việc không bao giờ đọc nửa tệp."""
    tep = Path(tep) if tep else TEP_TRANG_THAI
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_suffix(".json.tam")
    tam.write_text(json.dumps(bg, ensure_ascii=False, indent=1), encoding="utf-8")
    tam.replace(tep)
    return tep


def in_bao_cao(th: dict, ra=print) -> None:
    c = th["cap"]
    ra("Kho TomTatChungCu: %d cặp Word/PDF · %d bản (_nguon) · hỏng %d · trùng định danh %d" % (
        c["so_cap"], th["so_ban"], len(th["hong"]), len(th["trung"])))
    ra("Vault: %d hồ sơ nguồn ghi «có bản tóm tắt» (manifest tom_tat.so = %s)" % (th["so_ho_so_co"], th["manifest_tom_tat_so"]))
    ra("Chiều BẢN (Σ = %d):" % th["so_ban"])
    for h in HANG:
        ds = th["theo_hang"].get(h) or []
        ra("  %4d  %s%s" % (th["bang"][h], NHAN[h], (" — " + ", ".join(ds[:20]) + (" …" if len(ds) > 20 else "")) if ds else ""))
    ra("Chiều HỒ SƠ (Σ = %d): %d bản được tra ra · %d hồ sơ thừa do hồ sơ đôi · %d hồ sơ không tra ra bản" % (
        th["so_ho_so_co"], th["bang"]["trong_vault"], th["so_ho_so_doi_thua"], len(th["ho_so_khong_ban"])))
    for k, v in th["ho_so_doi"].items():
        ra("  🟠 hồ sơ đôi (cùng một bài, khoá PMID và khoá DOI): %s ← %s" % (k, " · ".join(v)))
    for x in th["ho_so_khong_ban"]:
        ra("  🔴 hồ sơ vault ghi «có bản» mà kho không tra ra: %s" % x)
    for x in c["thieu_ve"]:
        ra("  🔴 cặp Word/PDF thiếu một vế: %s" % x)
    for x in th["hong"]:
        ra("  🔴 bản hỏng: %s" % x)
    for x in th["loi_cong"]:
        ra("  🔴 phép cộng kiểm: %s" % x)
    ra("Kết luận: %s" % ("KHỚP — mọi bản và mọi hồ sơ xếp được hàng, phép cộng hai chiều đúng, không lệch đồng bộ"
                         if th["ma"] == 0 else "CÓ LỆCH (🔴 ở trên)"))
    ra("Cần bác sĩ kiểm chứng.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đối chiếu kho TomTatChungCu ↔ hồ sơ nguồn vault (chỉ đọc).")
    ap.add_argument("--goc-du-lieu", default=None)
    ap.add_argument("--vault", default=None)
    ap.add_argument("--kho", default=None, help="thư mục TomTatChungCu (mặc định theo thư viện EndNote đã khai)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ghi", action="store_true", help="ghi state/doi-chieu-tom-tat-vault.json cho hòm việc")
    try:
        a = ap.parse_args(argv)
    except SystemExit:
        return 4
    X = _nap("_x_dc_tom_tat", "xuat_obsidian.py")
    TT = X.TT if getattr(X, "TT", None) is not None else _nap("_tt_dc_tom_tat", "obsidian_tom_tat.py")
    goc = X.goc_du_lieu(a.goc_du_lieu)
    vault = Path(a.vault).expanduser() if a.vault else X.vault_mac_dinh()
    thu_muc = Path(a.kho).expanduser() if a.kho else TT.thu_muc_mac_dinh()
    th, loi = do(goc, vault, thu_muc, X, TT)
    if a.ghi:
        import datetime as _dt
        ghi_trang_thai(ban_ghi_trang_thai(th, loi, _dt.datetime.now().astimezone().isoformat(timespec="minutes")))
    if th is None:
        print("⚪ KHÔNG ĐO ĐƯỢC: %s — không có nghĩa là khớp." % loi, file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(th, ensure_ascii=False, indent=1))
    else:
        in_bao_cao(th)
    return th["ma"]


if __name__ == "__main__":
    sys.exit(main())
