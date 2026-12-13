"""Chốt I8 (13/12/2026) — `tools/doi_chieu_tom_tat_vault.py`: kho TomTatChungCu ↔ hồ sơ nguồn vault, cộng kiểm hai chiều, CHỈ ĐỌC.

Số đo thật 13/12/2026 (chỉ đọc): kho 432 bản = 413 có hồ sơ vault + 14 chỉ nhắc ngoài nguồn chính của mục + 5 không dashboard nào
nhắc; vault 416 hồ sơ «có bản» = 413 + 3 hồ sơ đôi (cùng bài, khoá PMID và khoá DOI). Dữ liệu ở đây là GIẢ (thư mục tạm).
Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_doi_chieu_tom_tat_vault_20261213.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


D = _nap("doi_chieu_tom_tat_vault_t", "doi_chieu_tom_tat_vault.py")
TT = _nap("obsidian_tom_tat_dctt_t", "obsidian_tom_tat.py")


def test_phan_hang_moi_ban_dung_mot_hang():
    kho = {"PMID-1": {"pmid": "1"}, "PMID-2": {"pmid": "2"}, "PMID-3": {"pmid": "3"}, "PMID-4": {"pmid": "4"},
           "PMID-5": {"pmid": "5"}, "REC-9": {}, "DOI-x": {"doi": "10.1/X"}}
    ra = D.phan_hang(kho, {"PMID-1": ["PMID 1"]}, {("PMID", "2"): "chua-co"}, {("PMID", "3")}, "... pmid 4 ... 10.1/x ... 55 ...")
    assert ra == {"PMID-1": "trong_vault", "PMID-2": "ho_so_khong_nhan", "PMID-3": "muc_chinh_thieu_ho_so",
                  "PMID-4": "chi_nhac_ngoai_muc", "PMID-5": "ngoai_dashboard", "REC-9": "khong_dinh_danh",
                  "DOI-x": "chi_nhac_ngoai_muc"}
    assert D.phan_hang({"PMID-5": {"pmid": "5"}}, {}, {}, set(), "pmid 55 và 15")["PMID-5"] == "ngoai_dashboard", \
        "PMID khớp nguyên số, không khớp chuỗi con"


def test_tong_hop_cong_kiem_hai_chieu_va_ho_so_doi():
    ra = {"PMID-1": "trong_vault", "PMID-2": "chi_nhac_ngoai_muc"}
    dung = {"PMID-1": ["DOI 10.1_a", "PMID 1"], "PMID-2": []}
    th = D.tong_hop(ra, dung, 2, [], {"thieu_ve": []}, [], [])
    assert th["ma"] == 0 and th["ho_so_doi"] == {"PMID-1": ["DOI 10.1_a", "PMID 1"]} and th["so_ho_so_doi_thua"] == 1, th
    sai = D.tong_hop(ra, dung, 5, [], {"thieu_ve": []}, [], [])
    assert sai["ma"] == 1 and sai["loi_cong"], "Σ hồ sơ «co» không cộng đủ ⇒ đỏ, không im lặng"
    assert D.tong_hop(ra, dung, 3, ["PMID 7"], {"thieu_ve": []}, [], [])["ma"] == 1, "hồ sơ «co» không tra ra bản ⇒ đỏ"
    assert D.tong_hop(ra, dung, 2, [], {"thieu_ve": ["PMID-8"]}, [], [])["ma"] == 1, "cặp thiếu một vế ⇒ đỏ"
    assert D.tong_hop({"PMID-3": "muc_chinh_thieu_ho_so"}, {}, 0, [], {"thieu_ve": []}, [], [])["ma"] == 1


class XGia:
    """Lớp xuat_obsidian giả: manifest + dashboard theo đúng các hàm công cụ dùng."""

    def __init__(self, mf, dash):
        self.mf, self.dash = mf, dash

    def doc_manifest(self, vault):
        return self.mf

    def doc_dashboard(self, p):
        return self.dash.get(Path(p).name), ""

    def khoa_hub(self, pmid, doi):
        return ("PMID", pmid) if pmid else (("DOI", doi) if doi else None)

    def dinh_danh_muc(self, it):
        return str(it.get("pmid") or ""), str(it.get("doi") or "")


def _ho_so(vault: Path, ten: str, pmid: str, doi: str, tt: str):
    p = vault / "04 Bằng chứng" / ("%s.md" % ten)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('---\nloai: "bang-chung"\npmid: %s\ndoi: %s\ntom_tat_tieng_viet: %s\n---\n\n# %s\n' % (
        json.dumps(pmid), json.dumps(doi), json.dumps(tt), ten), encoding="utf-8")
    return "04 Bằng chứng/%s.md" % ten


def test_do_dau_cuoi_chi_doc_va_khong_do_duoc(tmp_path):
    kho = tmp_path / "TomTatChungCu"
    (kho / "_nguon").mkdir(parents=True)
    for khoa, tt in (("PMID-1", {"pmid": "1", "doi": "10.1/a"}), ("PMID-2", {"pmid": "2"}), ("PMID-3", {"pmid": "3"})):
        (kho / "_nguon" / ("%s.json" % khoa)).write_text(json.dumps({"loai_thiet_ke": "RCT", **tt}), encoding="utf-8")
        for duoi in (".docx", ".pdf"):
            (kho / ("%s_TomTatChungCu%s" % (khoa, duoi))).write_bytes(b"x")
    vault = tmp_path / "vault"
    tep = {_ho_so(vault, "PMID 1", "1", "10.1/a", "co"): {}, _ho_so(vault, "DOI 10.1_a", "", "10.1/a", "co"): {}}
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "WebDashboard_A.html").write_text("trích kèm PMID 2", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_B.html").write_text("bản không xuất nhắc PMID 3", encoding="utf-8")
    X = XGia({"tep": tep, "nguon": {"WebDashboard_A.html": {"trang_thai": "xuat"}, "WebDashboard_B.html": {"trang_thai": "khong-xuat"}},
              "tom_tat": {"so": 2}},
             {"WebDashboard_A.html": {"items": [{"pmid": "1"}]}, "WebDashboard_B.html": {"items": [{"pmid": "3"}]}})
    truoc = sorted((p.as_posix(), p.read_bytes()) for p in tmp_path.rglob("*") if p.is_file())
    th, loi = D.do(goc, vault, kho, X, TT)
    assert loi == "" and th["ma"] == 0, (loi, th)
    assert th["bang"]["trong_vault"] == 1 and th["bang"]["chi_nhac_ngoai_muc"] == 1 and th["bang"]["ngoai_dashboard"] == 1
    assert th["ho_so_doi"] == {"PMID-1": ["DOI 10.1_a", "PMID 1"]}, "cùng bài hai hồ sơ ⇒ hồ sơ đôi, không phải mất bản"
    assert sorted((p.as_posix(), p.read_bytes()) for p in tmp_path.rglob("*") if p.is_file()) == truoc, "CHỈ ĐỌC"
    # không đo được ⇒ lỗi, không bao giờ «khớp»
    assert D.do(goc, vault, tmp_path / "khong-co", X, TT)[0] is None
    assert D.do(goc, vault, kho, XGia({}, {}), TT) == (None, "vault chưa có manifest")
    (vault / "04 Bằng chứng" / "PMID 1.md").unlink()
    th2, loi2 = D.do(goc, vault, kho, X, TT)
    assert th2 is None and "hồ sơ nguồn" in loi2, "trang theo manifest không đọc được ⇒ không đo được"


def test_in_bao_cao_khong_in_noi_dung_tom_tat(tmp_path):
    th = D.tong_hop({"PMID-1": "trong_vault"}, {"PMID-1": ["PMID 1"]}, 1, [], {"so_cap": 1, "thieu_ve": []}, [], [])
    th.update(theo_hang={h: [] for h in D.HANG if h != "trong_vault"}, manifest_tom_tat_so=1)
    dong: list[str] = []
    D.in_bao_cao(th, ra=dong.append)
    assert "KHỚP" in dong[-2] and dong[-1] == "Cần bác sĩ kiểm chứng."
