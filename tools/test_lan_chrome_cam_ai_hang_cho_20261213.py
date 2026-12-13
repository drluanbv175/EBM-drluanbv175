#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt «bảng hàng chờ làn Chrome nói ĐÚNG điều `--kiem` sẽ làm» (13/12/2026).

Sự cố đo trên phiên uỷ quyền 20261213-095203: `python3 tools/lan_chrome.py hang-cho` in miền www.auajournals.org (13 bài) với cột
«phạm vi phiên» = «✓», nhưng `phien_uy_quyen_chrome.py --kiem <PMID> --url https://www.auajournals.org/...` TỪ CHỐI vì AUA có
thông báo riêng cấm dùng nội dung với AI (`MIEN_CAM_AI_RIENG`). Đo từng bài cùng lúc: 23/56 bài lệch — 13 AUA (cấm AI) + 10 bài ở
doi.org, www.ncbi.nlm.nih.gov, kho lưu trữ đại học (bảng chỉ xét bài ĐẦU nhóm, và bỏ luật «trang bên thứ ba ngoài miền NXB»).
Gốc: `lan_chrome.pham_vi_nhom` tự chép một phần luật của `kiem` (tra NXB rồi so `duoc`). Sửa: tách phần TĨNH của `kiem` thành
`phien_uy_quyen_chrome.pham_vi_trang` — MỘT nguồn sự thật — và bảng gọi đúng hàm đó cho TỪNG bài.

Bất biến được chốt:
  • miền cấm AI riêng ⇒ nhãn «✗ cấm AI — bác sĩ tự đọc», kể cả khi NXB của DOI có uỷ quyền và miền có cấu hình DOM làn Chrome;
  • với MỌI loại kết quả, nhãn bảng là «✓» ⇔ `kiem` trả 0 trên phiên mở chưa có lịch sử (không còn chép luật);
  • nhóm miền lẫn nhiều NXB ⇒ không bao giờ «✓» trơn khi có bài bị từ chối; mỗi bài mang `pham_vi` trong JSON;
  • `lenh_hang_cho` thật (kho giả) in nhãn cấm AI cho www.auajournals.org và ghi `pham_vi` từng bài;
  • mọi loại PV_* có nhãn; loại lạ không bao giờ thành «✓».
Ngoại tuyến, bộ điều khoản giả, phiên trong thư mục tạm.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_lan_chrome_cam_ai_hang_cho_20261213.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


P = _nap("_puq_cam_ai_hc_20261213", "phien_uy_quyen_chrome.py")
L = _nap("_lan_chrome_cam_ai_hc_20261213", "lan_chrome.py")

T0 = datetime(2026, 12, 13, 9, 52, 3, tzinfo=timezone(timedelta(hours=7)))
LOI = "«Mở phiên làn Chrome» (chat 13/12/2026) — phiên giả của bộ test"
WK = "Wolters Kluwer Health"
URL_AUA = "https://www.auajournals.org/doi/10.1097/JU.0000000000004321"
DOI_AUA = "10.1097/JU.0000000000004321"
# Cấu hình DOM giả GIỐNG thật: «aua» có cấu hình làn Chrome (chỉ chứng nhận CẤU TRÚC trang, không chứng nhận điều khoản).
CAU_HINH = {"nxb": {"aua": {"mien": ["www.auajournals.org"]}, "pmc": {"mien": ["*.ncbi.nlm.nih.gov"]}}}


class _DtvGia:
    """Bộ điều khoản giả đủ hàm `nxb_duoc_luu`/`nxb_cua_lan` cần: bảng «cấm» + uỷ quyền + bảng TDM."""

    DIEU_KHOAN_NXB = {
        WK: {"ket_luan": "cam", "doi": "10.1097/", "mien": ["journals.lww.com", "www.ovid.com"]},
        "Elsevier": {"ket_luan": "cam", "doi": "10.1016/", "mien": ["sciencedirect.com"]},
        "NXB chưa uỷ quyền": {"ket_luan": "cam", "doi": "10.5555/", "mien": ["vi-du-chua-uq.org"]},
    }
    UY_QUYEN = {WK, "Elsevier"}
    TDM_CHO_PHEP_LUU = {"Cambridge University Press": {"doi": ["10.1017/"], "mien": ["cambridge.org"]}}

    def uy_quyen_bac_si(self, ten, hom_nay=None):
        return {"ngay": "2026-10-04"} if ten in self.UY_QUYEN else None

    def nxb_cua(self, doi: str = "", url: str = ""):
        """Như bản thật: tiền tố DOI TRƯỚC (mọi NXB), rồi mới tới miền."""
        h = P._mien(url)
        for ten, d in self.DIEU_KHOAN_NXB.items():
            if (doi or "").lower().startswith(d["doi"]):
                return ten, d
        for ten, d in self.DIEU_KHOAN_NXB.items():
            if h and P.mien_duoc_phep(h, tuple(d["mien"])):
                return ten, d
        return None, None

    def nxb_tdm_cho_phep(self, doi: str = "", url: str = ""):
        h = P._mien(url)
        for ten, d in self.TDM_CHO_PHEP_LUU.items():
            if any((doi or "").lower().startswith(t) for t in d["doi"]) or (h and P.mien_duoc_phep(h, tuple(d["mien"]))):
                return ten, d
        return None, None


DTV = _DtvGia()
DUOC = set(P.nxb_duoc_luu(DTV, T0.date()))

# (url, doi, loại PV_* kỳ vọng) — phủ MỌI loại của `pham_vi_trang`.
CA = [
    (URL_AUA, DOI_AUA, P.PV_CAM_AI),                                                     # AUA: DOI WK có uỷ quyền, miền có cấu hình
    ("https://uroweb.org/guidelines/x", "10.1016/j.eururo.2026.1", P.PV_CAM_AI),         # EAU: DOI Elsevier có uỷ quyền
    ("https://journals.lww.com/a/b", "10.1097/MD.0000000000012345", P.PV_DUOC),
    ("https://www.ovid.com/x", "10.1097/X.1", P.PV_DUOC),
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC1/", "10.1097/X.2", P.PV_DUOC),            # miền nền tảng của cấu hình làn
    ("https://www.cambridge.org/core/x", "10.1017/S1", P.PV_DUOC),                       # TDM trên miền chính NXB
    ("https://archive.lstmed.ac.uk/1/x.pdf", "10.1017/S2", P.PV_NGOAI_MIEN),             # TDM ở kho khác
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC2/", "10.1017/S3", P.PV_NGOAI_MIEN),      # TDM: miền nền tảng KHÔNG tính
    ("https://researchonline.lshtm.ac.uk/1/", "10.1016/j.x.1", P.PV_NGOAI_MIEN),         # trang bên thứ ba của bài Elsevier
    ("https://doi.org/10.1016/j.x.2", "10.1016/j.x.2", P.PV_NGOAI_MIEN),                 # chưa chuyển hướng
    ("https://vi-du-chua-uq.org/a", "10.5555/a", P.PV_NGOAI_PHAM_VI),
    ("https://www.vi-du-la.org/a", "", P.PV_CHUA_KIEM),
    ("", "10.9999/khong-bang", P.PV_THIEU_URL),
    ("", "10.1097/X.3", P.PV_THIEU_URL),                                                  # NXB trong phạm vi nhưng thiếu URL
]


@pytest.fixture()
def so(tmp_path: Path) -> Path:
    """Sổ phiên mở hôm nay, chưa có lịch sử (trần/nhịp không can thiệp)."""
    tep = tmp_path / "phien.json"
    ma, tb = P.mo(LOI, bay_gio=T0, tep=tep, dtv=DTV)
    assert ma == 0, tb
    return tep


def test_mien_cam_ai_thang_uy_quyen_va_cau_hinh_lan_chrome() -> None:
    loai, ly, ten, _ = P.pham_vi_trang(URL_AUA, DOI_AUA, dtv=DTV, cau_hinh=CAU_HINH, duoc=DUOC)
    assert loai == P.PV_CAM_AI and "cấm dùng với AI" in ly and ten is None
    assert WK in DUOC, "phép thử phải đặt NXB của DOI vào phạm vi — nếu không, ✗ là vì lý do khác"
    nhan = L.pham_vi_nhom(P, DTV, "www.auajournals.org", DOI_AUA, URL_AUA, DUOC, cau_hinh=CAU_HINH)
    assert nhan == "✗ cấm AI — bác sĩ tự đọc"


@pytest.mark.parametrize("url,doi,ky_vong", CA)
def test_moi_loai_dung_nhan_va_bang_trung_kiem(so: Path, url: str, doi: str, ky_vong: str) -> None:
    loai = P.pham_vi_trang(url, doi, dtv=DTV, cau_hinh=CAU_HINH, hom_nay=T0.date())[0]
    assert loai == ky_vong
    nhan = L.pham_vi_nhom(P, DTV, P._mien(url), doi, url, DUOC, cau_hinh=CAU_HINH)
    assert nhan == P.NHAN_PHAM_VI[ky_vong]
    ma, ly = P.kiem("41000001", url, doi, bay_gio=T0 + timedelta(minutes=1), tep=so, dtv=DTV, cau_hinh=CAU_HINH)
    assert (nhan == "✓") == (ma == 0), f"bảng «{nhan}» nhưng --kiem trả {ma}: {ly}"
    if ma != 0:
        assert ly == P.pham_vi_trang(url, doi, dtv=DTV, cau_hinh=CAU_HINH, hom_nay=T0.date())[1], \
            "--kiem phải từ chối bằng ĐÚNG lý do của phép kiểm tĩnh — không giữ một bản luật thứ hai"


def test_nhom_lan_khong_bao_gio_dau_tich_tron_va_moi_bai_mang_pham_vi() -> None:
    nhom = [
        {"pmid": "1", "url": "https://doi.org/10.1097/X.1", "doi": "10.1097/X.1", "mien": "doi.org"},
        {"pmid": "2", "url": "https://doi.org/10.9999/y", "doi": "10.9999/y", "mien": "doi.org"},
        {"pmid": "3", "url": "https://doi.org/10.9999/z", "doi": "10.9999/z", "mien": "doi.org"},
    ]
    pv = L.tom_pham_vi(nhom, P, DTV, DUOC, cau_hinh=CAU_HINH)
    assert pv == "✗ chưa kiểm điều khoản ×2 · ✗ ngoài miền NXB ×1", pv
    assert [x["pham_vi"] for x in nhom] == ["✗ ngoài miền NXB", "✗ chưa kiểm điều khoản", "✗ chưa kiểm điều khoản"]
    # Bài ĐẦU nhóm được mà bài sau bị từ chối ⇒ không in «✓» trơn.
    lan = [{"pmid": "4", "url": "https://journals.lww.com/a", "doi": "10.1097/A", "mien": "journals.lww.com"},
           {"pmid": "5", "url": "https://journals.lww.com/b", "doi": "10.5555/b", "mien": "journals.lww.com"}]
    pv = L.tom_pham_vi(lan, P, DTV, DUOC, cau_hinh=CAU_HINH)
    assert pv != "✓" and "✓ ×1" in pv and "✗ ngoài phạm vi ×1" in pv, pv
    ca_nhom = [{"pmid": str(i), "url": URL_AUA, "doi": DOI_AUA, "mien": "www.auajournals.org"} for i in range(6, 9)]
    assert L.tom_pham_vi(ca_nhom, P, DTV, DUOC, cau_hinh=CAU_HINH) == "✗ cấm AI — bác sĩ tự đọc"


def test_moi_loai_co_nhan_va_loai_la_khong_thanh_dau_tich(monkeypatch) -> None:
    loai = {v for k, v in vars(P).items() if k.startswith("PV_")}
    assert loai == set(P.NHAN_PHAM_VI), "mỗi loại PV_* phải có đúng một nhãn"
    assert [k for k, v in P.NHAN_PHAM_VI.items() if v.startswith("✓")] == [P.PV_DUOC]
    monkeypatch.setattr(P, "pham_vi_trang", lambda *a, **k: ("loai_moi_chua_co_nhan", "", None, False))
    assert L.pham_vi_nhom(P, DTV, "x.org", "", "https://x.org/a", DUOC) == "✗ loai_moi_chua_co_nhan"


class _NapGia:
    @staticmethod
    def _nap_doc_data():
        return lambda f: None


def test_lenh_hang_cho_that_in_cam_ai_cho_auajournals_va_ghi_pham_vi(tmp_path, monkeypatch, capsys) -> None:
    goc = tmp_path / "EBM-Dashboards"
    kho = goc / "toan_van_oa"
    (goc / "derivatives").mkdir(parents=True)
    kho.mkdir()
    dong = [f"| {i} | PMID {p} | ✗ chưa có | mở {u} trong Chrome |" for i, (p, u) in enumerate([
        ("41000011", URL_AUA), ("41000012", "https://www.auajournals.org/doi/10.1097/JU.0000000000004322"),
        ("41000013", "https://journals.lww.com/a/b"), ("41000014", "https://doi.org/10.9999/y")], 1)]
    (goc / "derivatives" / "Vi-du_toan-van.md").write_text("\n".join(dong) + "\n", encoding="utf-8")
    # Fixture hợp lệ theo luật 13/12/2026 (làn Chrome là cửa cuối): cả bốn bài đã hỏi PubMed/PMC + Unpaywall hôm nay, không có bản mở.
    hom_nay = date.today().isoformat()
    (kho / P.SO_PMC_DA_THU).write_text("".join(f"4100001{i} {hom_nay}\n" for i in range(1, 5)), encoding="utf-8")
    (kho / P.SO_UPW_DA_THU).write_text("".join(f"4100001{i} {hom_nay} khong_vi_tri_oa\n" for i in range(1, 5)), encoding="utf-8")
    dtv = _DtvGia()
    dtv._khong_truy_cap = lambda k, h: {}
    monkeypatch.setattr(P, "KHO", kho)
    monkeypatch.setattr(P, "_nap_dtv", lambda: dtv)
    monkeypatch.setattr(P, "nxb_duoc_luu", lambda d, hom_nay=None: sorted(DUOC))
    mo_dun = {"phien_uy_quyen_chrome": P, "doc_toan_van_co_nguoi": dtv, "nap_endnote_chu_de": _NapGia}
    monkeypatch.setattr(L, "_nap", lambda ten: mo_dun[ten])
    monkeypatch.setattr(L, "_hang_cho_khoang_trong", lambda da_co: ([], ""))
    monkeypatch.setattr(L, "doc_cau_hinh", lambda tep=None: dict(CAU_HINH, chuyen_huong={}))
    ra = tmp_path / "hang-cho.json"
    assert L.lenh_hang_cho(None, ra) == L.MA_OK
    in_ra = capsys.readouterr().out
    dong_aua = [d for d in in_ra.splitlines() if d.startswith("www.auajournals.org")]
    assert len(dong_aua) == 1 and dong_aua[0].rstrip().endswith("✗ cấm AI — bác sĩ tự đọc"), in_ra
    assert "✓" not in dong_aua[0]
    dong_lww = [d for d in in_ra.splitlines() if d.startswith("journals.lww.com")]
    assert len(dong_lww) == 1 and dong_lww[0].rstrip().endswith("✓"), in_ra
    bai = {x["pmid"]: x for x in json.loads(ra.read_text(encoding="utf-8"))}
    assert bai["41000011"]["pham_vi"] == bai["41000012"]["pham_vi"] == "✗ cấm AI — bác sĩ tự đọc"
    assert bai["41000013"]["pham_vi"] == "✓" and bai["41000014"]["pham_vi"] == "✗ chưa kiểm điều khoản"


def test_kiem_that_tu_choi_auajournals_tren_phien_mo(so: Path) -> None:
    ma, ly = P.kiem("41000001", URL_AUA, DOI_AUA, bay_gio=T0 + timedelta(minutes=1), tep=so, dtv=DTV, cau_hinh=CAU_HINH)
    assert ma == 3 and "cấm dùng với AI" in ly and "bác sĩ đọc trực tiếp" in ly
    assert date(2026, 12, 13) == T0.date()
