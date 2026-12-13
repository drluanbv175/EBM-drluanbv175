"""Chốt HÀNG CHỜ KHOẢNG TRỐNG THEO NXB của làn Chrome (13/12/2026).

Bác sĩ trả lời «Làm ở đây» cho câu hỏi tra DOI ra nhà xuất bản cho 596 ứng viên khoảng trống. Đo cùng ngày: cả 1910 ứng viên trong
`state/khoang-trong-ung-vien.json` KHÔNG có DOI (tệp ghi 09:35, mã giữ DOI của lượt tìm gộp sau) ⇒ `lan_chrome.py hang-cho
--khoang-trong` chỉ đưa trang PubMed, và kể cả khi có DOI thì URL doi.org gom mọi bài vào MỘT «miền» — không chạy làn theo miền
được (trần 20 bài/miền/phiên, nhịp 60 giây/miền).

Bất biến được chốt: nhóm theo NXB tra từ tiền tố DOI bằng CÙNG phép tra của `--kiem` (`phien_uy_quyen_chrome.nxb_cua_lan`) ·
không DOI ⇒ nhóm riêng, không đoán NXB · phạm vi phiên ✓ chỉ khi NXB thuộc `nxb_duoc_luu` · không bài nào rơi khỏi bảng · mỗi
bài mang `nxb` trước khi ghi JSON · dòng tóm tắt in tỉ lệ có DOI và CẢNH BÁO khi có ứng viên mà không bài nào mang DOI.
Không mạng, bộ điều khoản giả.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_lan_chrome_kt_theo_nxb_20261213.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


LC = _nap("_lan_chrome_kt_nxb", "lan_chrome.py")
PHIEN = _nap("_phien_uq_kt_nxb", "phien_uy_quyen_chrome.py")


class _DtvGia:
    """Bộ điều khoản giả: tra NXB theo tiền tố DOI như `doc_toan_van_co_nguoi.nxb_cua` (không có bảng TDM)."""

    BANG = {"NEJM": ("10.1056/", "nejm.org"), "Elsevier": ("10.1016/", "sciencedirect.com")}

    def nxb_cua(self, doi: str = "", url: str = ""):
        for ten, (tien_to, mien) in self.BANG.items():
            if (doi or "").lower().startswith(tien_to):
                return ten, {"mien": [mien]}
        return None, None


def _kt():
    return [
        {"pmid": "1", "doi": "10.1056/NEJMoa1", "url": "https://doi.org/10.1056/NEJMoa1", "chu_de": "A"},
        {"pmid": "2", "doi": "10.1056/NEJMoa2", "url": "https://doi.org/10.1056/NEJMoa2", "chu_de": "A"},
        {"pmid": "3", "doi": "10.1056/NEJMoa3", "url": "https://doi.org/10.1056/NEJMoa3", "chu_de": "B"},
        {"pmid": "4", "doi": "10.1016/j.x.4", "url": "https://doi.org/10.1016/j.x.4", "chu_de": "B"},
        {"pmid": "5", "doi": "10.9999/khac.5", "url": "https://doi.org/10.9999/khac.5", "chu_de": "C"},
        {"pmid": "6", "doi": "", "url": "https://pubmed.ncbi.nlm.nih.gov/6/", "chu_de": "C"},
    ]


def _dong_thi_hanh(tep: str) -> list[str]:
    """Dòng mã THI HÀNH (bỏ chú thích/chuỗi tài liệu đầu dòng) — chốt khớp dòng, không khớp cả tệp."""
    ra = []
    for d in (REPO / "tools" / tep).read_text(encoding="utf-8").splitlines():
        t = d.strip()
        if t and not t.startswith(("#", '"', "'")):
            ra.append(t)
    return ra


def test_nhom_theo_nxb_tu_tien_to_doi_cung_phep_tra_kiem():
    kt = _kt()
    nhom = LC.nhom_khoang_trong_theo_nxb(kt, PHIEN, _DtvGia(), {"NEJM"})
    theo = {n: (len(ds), pv) for n, ds, pv in nhom}
    assert theo["NEJM"] == (3, "✓"), "NXB trong phạm vi phiên ⇒ ✓ — cùng phép tra với `--kiem`"
    assert theo["Elsevier"] == (1, "✗ ngoài phạm vi"), "NXB đã khai nhưng không có uỷ quyền còn hiệu lực ⇒ không được ✓"
    assert theo[LC.NHOM_CHUA_KHAI] == (1, "✗ chưa kiểm điều khoản"), "tiền tố lạ ⇒ chưa kiểm, không gán bừa NXB"
    assert theo[LC.NHOM_KHONG_DOI][0] == 1 and not theo[LC.NHOM_KHONG_DOI][1].startswith("✓"), "không DOI ⇒ nhóm riêng"
    assert nhom[0][0] == "NEJM", "nhóm chạy được (✓) đứng đầu bảng"
    assert sum(len(ds) for _, ds, _ in nhom) == len(kt), "không bài nào rơi khỏi bảng"


def test_moi_bai_mang_nxb_khong_doan_khi_khong_doi():
    kt = _kt()
    LC.nhom_khoang_trong_theo_nxb(kt, PHIEN, _DtvGia(), set())
    theo = {x["pmid"]: x["nxb"] for x in kt}
    assert theo["1"] == "NEJM" and theo["4"] == "Elsevier"
    assert theo["5"] == "" and theo["6"] == "", "tiền tố lạ / không DOI ⇒ nxb rỗng, KHÔNG đoán từ tên tạp chí"


def test_tom_tat_in_ty_le_doi_va_canh_bao_tep_khong_doi(capsys):
    khong_doi = [{"pmid": "1", "chu_de": "A", "doi": ""}, {"pmid": "2", "chu_de": "B"}]
    LC.in_khoang_trong(khong_doi, "", False)
    out = capsys.readouterr().out
    assert "có DOI 0/2" in out
    assert "⚠" in out and "tim_chung_cu_khoang_trong.py --ghi --lam-lai" in out, "tệp ứng viên không DOI phải nói ra, không im"
    LC.in_khoang_trong([{"pmid": "1", "chu_de": "A", "doi": "10.1056/x"}], "", False)
    out = capsys.readouterr().out
    assert "có DOI 1/1" in out and "⚠" not in out
    LC.in_khoang_trong([], "", False)
    assert "⚠" not in capsys.readouterr().out, "hàng chờ rỗng không phải tệp cũ"


def test_chi_tiet_in_bang_theo_nxb(capsys):
    kt = _kt()
    nhom = LC.nhom_khoang_trong_theo_nxb(kt, PHIEN, _DtvGia(), {"NEJM"})
    LC.in_khoang_trong(kt, "", True, nhom)
    out = capsys.readouterr().out
    assert "Theo NXB" in out
    dong_nejm = next(d for d in out.splitlines() if d.strip().startswith("NEJM"))
    assert " 3 " in dong_nejm and dong_nejm.rstrip().endswith("✓")
    assert LC.NHOM_KHONG_DOI in out and "② còn thiếu ⇒ LÀN CHROME" in out


def test_lenh_hang_cho_nhom_truoc_khi_in_va_ghi_json():
    dong = _dong_thi_hanh("lan_chrome.py")
    i_nhom = dong.index("nhom_kt = nhom_khoang_trong_theo_nxb(kt, phien, dtv, duoc)")
    assert dong.index("duoc = set(phien.nxb_duoc_luu(dtv, date.today()))") < i_nhom
    assert "in_khoang_trong(kt, loi_kt, True, nhom_kt)" in dong, "--khoang-trong phải in bảng NXB"
    i_ghi = dong.index('ra_json.write_text(json.dumps(kt + chua_kt, ensure_ascii=False, indent=1) + "\\n", encoding="utf-8")')
    assert i_nhom < i_ghi, "gắn `nxb` cho từng bài TRƯỚC khi ghi JSON"
