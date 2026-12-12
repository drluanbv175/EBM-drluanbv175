"""Kiểm nhóm C (12/12/2026, bác sĩ: «Làm cả A đến F») — bộ quét PII TẤT ĐỊNH tại biên ghi vault Obsidian.

Bộ mẫu cài PII GIẢ (số bịa, email example.com) phải bị bắt; định danh tài liệu (PMID/DOI/NCT/ISSN/ISBN/URL/liên kết wiki/mã tài
trợ/băm YAML) KHÔNG bị bắt (mục tiêu 0 báo nhầm); báo cáo chỉ nêu LOẠI + số dòng, không chép giá trị; chế độ báo vẫn xuất, chế
độ chặn không xuất; chạy lại cho cùng kết quả. Dữ liệu giả hoàn toàn, không mạng, mọi thư mục dưới tmp_path.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_quet_pii_bien_vault_20261212.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


Q = _nap("_obsidian_quet_pii_t", "obsidian_quet_pii.py")
X = _nap("_xuat_obsidian_pii_t", "xuat_obsidian.py")
BAY_GIO = dt.datetime(2026, 12, 12, 9, 0, 0)

# ── PII GIẢ (số bịa) ────────────────────────────────────────────────────────────────────────────────────────────────────
GIA_CCCD = "079201004321"
GIA_CMND = "271456123"
GIA_SDT = "0912 345 678"
GIA_EMAIL = "benh.nhan.gia@example.com"
MAU_PII = {
    "cccd": "Bệnh nhân có CCCD %s đến khám." % GIA_CCCD,
    "cmnd": "CMND %s cấp năm 2010." % GIA_CMND,
    "sdt": "Liên hệ %s khi cần." % GIA_SDT,
    "sdt+84": "Gọi +84 912 345 678 ngoài giờ.",
    "email": "Gửi kết quả về %s nhé." % GIA_EMAIL,
    "ma_benh_an": "Mã bệnh án: BA-2026-00417 tại khoa.",
    "ma_bn": "mã BN 26001234 tái khám",
    "so_ho_so": "Số hồ sơ: HS20260417",
    "ngay_sinh": "Ngày sinh: 03/07/1958, nam.",
    "nam_sinh": "năm sinh 1958",
}
LOAI_MONG = {"cccd": "cccd", "cmnd": "cmnd", "sdt": "sdt", "sdt+84": "sdt", "email": "email", "ma_benh_an": "ma_benh_an",
             "ma_bn": "ma_benh_an", "so_ho_so": "ma_benh_an", "ngay_sinh": "ngay_sinh", "nam_sinh": "ngay_sinh"}

# ── định danh tài liệu — PHẢI là 0 phát hiện ────────────────────────────────────────────────────────────────────────────
KHONG_PII = [
    "PMID 41234567 — RCT 2025.",
    "Nguồn [[PMID 123456789]] (PMID chín chữ số tương lai).",
    "PMID: 123456789012",
    "doi:10.1056/NEJMoa2034577 và https://doi.org/10.1016/S0140-6736(24)012345678",
    "DOI trần có ngoặc (kiểu Lancet): 10.1016/S0140-6736(24)012345678 · doi: 10.1016/S2213-8587(25)271456123",
    "ISBN 0912345674 (ISBN-10 bắt đầu bằng 09 — trông như số điện thoại)",
    "Lệnh mẫu `EBM_SEED=271456123 python3 x.py` trong dấu backtick",
    "Thử nghiệm NCT01234567 · ISRCTN12345678 · ChiCTR2000029308 · EudraCT 2015-001234-56",
    "ISSN 0028-4793 · ISBN 978-604-1-23456-7 · ISBN-13: 9786041234567",
    "[📄 Toàn văn](file:///Users/x/EndNote.Data/PDF/123456789/bai.pdf)",
    "Liên kết https://pubmed.ncbi.nlm.nih.gov/123456789012/ và `WebDashboard_EBM_Thu_123456789012.html`",
    "Tài trợ: Quỹ Nghiên cứu Đức (DFG, 501234567) · grant agreement No 101234567",
    "Scopus EID 2-s2.0-85123456789 · WOS:000123456789012 · Accession Number 123456789",
    "Cỡ mẫu 12 345 người, HR 0,85 (KTC 95% 0,78–0,93), p < 0,001; NNT 23.",
    "Phiên bản 2026.12.12 · mục ITEM-12 · tuổi 65–80 · eGFR 30–59 mL/phút/1,73 m²",
]


def test_bo_mau_pii_gia_bi_bat_du_moi_loai():
    for ten, van in MAU_PII.items():
        f = Q.quet(van)
        assert [x["loai"] for x in f] == [LOAI_MONG[ten]], (ten, f)


def test_dinh_danh_tai_lieu_khong_bao_nham():
    for van in KHONG_PII:
        assert Q.quet(van) == [], van
    assert Q.quet("\n".join(KHONG_PII)) == []


def test_khung_yaml_may_khong_bao_nham_nhung_noi_dung_van_quet():
    van = ("---\nebm_sinh_tu_dong: true\ndashboard_sha: \"123456789012\"\nma_nguon: \"271456123\"\n---\n"
           "# Chủ đề\n\nGọi %s.\n" % GIA_SDT)
    f = Q.quet(van)
    assert f == [{"loai": "sdt", "dong": 8}]


def test_so_dong_dung_va_khong_chep_gia_tri():
    van = "dòng 1\n\nCCCD %s\nemail %s\n" % (GIA_CCCD, GIA_EMAIL)
    f = Q.quet(van)
    assert f == [{"loai": "cccd", "dong": 3}, {"loai": "email", "dong": 4}]
    tom = Q.tom_loai(f)
    khoi = "\n".join(Q.dong_chi_muc({"03 Chủ đề/a.md": f}, "bao"))
    for gia_tri in (GIA_CCCD, GIA_EMAIL, "079201", "benh.nhan"):
        assert gia_tri not in tom and gia_tri not in khoi
    assert "số CCCD" in tom and "dòng 3" in tom


def test_co_che_do():
    assert Q.doc_che_do({}) == ("bao", "")
    assert Q.doc_che_do({Q.BIEN_CO: "CHAN"}) == ("chan", "")
    che, loi = Q.doc_che_do({Q.BIEN_CO: "block"})
    assert che == "bao" and "không hợp lệ" in loi


def test_khong_quet_duoc_noi_ra():
    assert "⚪" in "\n".join(Q.dong_chi_muc(None, "bao"))


# ── tích hợp tại biên ghi vault ─────────────────────────────────────────────────────────────────────────────────────────
def _dash(cau_hoi: str, pmid: str, action: str = "Hành động thử") -> str:
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": cau_hoi, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": "2026-12-01"},
            "summary": {"conclusion": "Kết luận thử", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": [{"id": "X", "title": "Mục thử", "source": "Nguồn", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
                       "population": "Người lớn", "gradeSource": "GRADE", "gradeLevel": "mod", "decision": "consider",
                       "action": action, "references": ["TL"], "pmid": pmid}]}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    monkeypatch.delenv(Q.BIEN_CO, raising=False)
    monkeypatch.setenv("EBM_VAULT_MAY_CHU", "tat")     # phép xét máy chủ (nhóm A) không thuộc phạm vi bài này


def _cong_ok(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


def _dung(tmp_path: Path) -> tuple[Path, Path]:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_Sach.html").write_text(_dash("Chủ đề sạch", "111"), encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_Lot.html").write_text(
        _dash("Chủ đề lọt PII", "222", action="Gọi BN số %s để hẹn" % GIA_SDT), encoding="utf-8")
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    return goc, vault


def _args(vault, goc, **kw):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def _chup(thu_muc: Path) -> dict:
    ra = {}
    for d, _, fs in os.walk(thu_muc):
        for f in fs:
            p = Path(d) / f
            ra[str(p.relative_to(thu_muc))] = (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
    return ra


def _ghi_chu_lot(vault: Path) -> list[Path]:
    return [p for p in (vault / X.THU_MUC_CHU_DE).glob("*.md") if "Lot" in p.name or "lọt" in p.read_text(encoding="utf-8")]


def test_che_do_bao_van_xuat_va_liet_ke_khong_gia_tri(tmp_path, capsys):
    goc, vault = _dung(tmp_path)
    assert X.chay(_args(vault, goc, ap_dung=True), BAY_GIO, _cong_ok) == 0
    out = capsys.readouterr().out
    lot = _ghi_chu_lot(vault)
    assert lot, "chế độ báo: ghi chú dính PII VẪN được xuất"
    trang = (vault / X.DUONG_KHONG_XUAT).read_text(encoding="utf-8")
    assert "nghi chứa PII" in trang and "số điện thoại VN" in trang
    assert lot[0].relative_to(vault).as_posix() in trang
    digits = GIA_SDT.replace(" ", "")
    for van in (trang, out):
        assert GIA_SDT not in van and digits not in van, "báo cáo không được chép giá trị PII"
    assert "nghi chứa PII" in out
    # chạy lại cùng đầu vào ⇒ 0 tệp đổi (KN-11)
    truoc = _chup(vault)
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), BAY_GIO, _cong_ok) == 0
    assert _chup(vault) == truoc


def test_che_do_chan_khong_xuat_ghi_chu_dinh_pii(tmp_path, monkeypatch):
    goc, vault = _dung(tmp_path)
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), BAY_GIO, _cong_ok) == 0
    assert _ghi_chu_lot(vault)
    monkeypatch.setenv(Q.BIEN_CO, "chan")
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), BAY_GIO, _cong_ok) == 0
    assert _ghi_chu_lot(vault) == [], "chế độ chặn: ghi chú dính PII không xuất (bản cũ bị gỡ)"
    trang = (vault / X.DUONG_KHONG_XUAT).read_text(encoding="utf-8")
    assert "**chặn**" in trang.lower() or "chặn" in trang
    assert any("Sach" in p.name or "sạch" in p.read_text(encoding="utf-8") for p in (vault / X.THU_MUC_CHU_DE).glob("*.md"))


def test_che_do_tat_khong_quet(tmp_path, monkeypatch):
    goc, vault = _dung(tmp_path)
    monkeypatch.setenv(Q.BIEN_CO, "tat")
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), BAY_GIO, _cong_ok) == 0
    assert "nghi chứa PII" not in (vault / X.DUONG_KHONG_XUAT).read_text(encoding="utf-8")


def test_ap_quet_pii_thuan_va_mo_dun_vang_thi_noi_ra(monkeypatch):
    ban = {X.DUONG_KHONG_XUAT: "# Không xuất\n\nx\n\n---\n*chân*\n", "03 Chủ đề/a.md": "Gọi %s\n" % GIA_SDT, "03 Chủ đề/b.md": "sạch\n"}
    r1 = X.ap_quet_pii(ban, "bao")
    r2 = X.ap_quet_pii(ban, "bao")
    assert r1 == r2 and set(r1[1]) == {"03 Chủ đề/a.md"} and "03 Chủ đề/a.md" in r1[0]
    assert r1[0][X.DUONG_KHONG_XUAT].rstrip().endswith("*chân*"), "khối PII chèn TRƯỚC chân trang"
    assert "03 Chủ đề/a.md" not in X.ap_quet_pii(ban, "chan")[0]
    monkeypatch.setattr(X, "QP", None)
    ra, ket = X.ap_quet_pii(ban, "bao")
    assert ket is None and "⚪" in ra[X.DUONG_KHONG_XUAT]


def test_bo_quet_loi_thi_noi_ra_khong_coi_la_sach(monkeypatch):
    ban = {X.DUONG_KHONG_XUAT: "# Không xuất\n\n---\n*chân*\n", "03 Chủ đề/a.md": "Gọi %s\n" % GIA_SDT}

    def hong(*a, **k):
        raise RuntimeError("giả lập lỗi")
    monkeypatch.setattr(X.QP, "quet_ban", hong)
    ra, ket = X.ap_quet_pii(ban, "chan")
    assert ket is None, "lỗi quét ⇒ None (⚪), không phải {} (sạch)"
    assert "⚪" in ra[X.DUONG_KHONG_XUAT] and "03 Chủ đề/a.md" in ra
