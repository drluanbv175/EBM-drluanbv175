"""Chốt «bảng hay thẻ» của vault Obsidian (23/12/2026).

Bác sĩ 23/12/2026, kèm ảnh một bảng bảy cột mỗi cột vài chữ: «Trình bày trong Obsidian không phù hợp chút nào;Hãy kiểm tra toàn diện đảm
bảo cách trình bày phù hợp nhất,khoa học nhất». Ước tính trên vault thật trước khi sửa: 7.655 trên 15.227 bảng quá khổ đọc.

Mỗi chốt kiểm HÀNH VI của `obsidian_trinh_bay.py` và của cửa ra `xuat_obsidian.dung_ban_sao`:
  • phép đo «quá khổ» khớp chiều cao hàng đo trong Obsidian 1.15.1 (khổ đọc 700 px);
  • đổi bảng thành thẻ không rơi chữ nào, không gãy liên kết nào, chạy lần hai không đổi gì;
  • bảng vừa khổ, khối mã, phần đầu YAML giữ nguyên từng byte;
  • cả bản sao sinh từ dữ liệu giả không còn bảng quá khổ; cảnh báo nguồn rút đứng TRƯỚC mức chứng cứ trong thẻ khuyến cáo.
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


T = _nap("obsidian_trinh_bay_test_1223", "obsidian_trinh_bay.py")
CAU = "Ở người bệnh cao tuổi có bệnh thận mạn, thuốc làm giảm nhập viện vì suy tim nhưng làm tăng kali máu, nên phải kiểm tra lại sau bốn tuần"


def _bang(dau, hang):
    return "\n".join(["| " + " | ".join(dau) + " |", "|" + "---|" * len(dau)] + ["| " + " | ".join(h) + " |" for h in hang])


def _tu(s: str) -> list:
    """Các chữ người đọc thấy, bỏ dấu Markdown; đích của liên kết cũng tính để bắt liên kết bị rơi."""
    return sorted(re.findall(r"[^\W_]+", s))


# ───────────────────────────── phép đo ─────────────────────────────
@pytest.mark.parametrize("dau,hang,xau", [
    (["Năm", "Mức chứng cứ", "Số khuyến cáo"], [["2025", "Cao", "12"], ["2026", "Thấp", "3"]], False),
    (["Chủ đề", "Ngày"], [["[[A_B_C_20261222|Suy tim: khởi trị nhanh]]", "22/12/2026"]], False),
    (["#", "Câu hỏi", "Đã biết gì", "Vì sao chưa chắc", "Hiện nên làm gì"], [["1", CAU, CAU, CAU, CAU]], True),
    (["Mục", "Nội dung"], [["Hiệu quả", " ".join([CAU] * 6)]], True),
    (["A", "B", "C"], [], False),
])
def test_qua_kho_theo_cach_doc(dau, hang, xau):
    assert T.qua_kho(dau, hang) is xau


def test_tu_dai_khong_ngat_duoc_thi_tran_ngang():
    ma = "WebDashboard" * 5
    assert T.so_dong_hang(["Mã", "Tệp"], [[ma, ma]])[1] is True and T.qua_kho(["Mã", "Tệp"], [[ma, ma]])
    assert T.so_dong_hang(["Mã", "Tệp"], [["[[%s|Suy tim]]" % ma, "Gút"]])[1] is False, "liên kết tính theo chữ hiển thị"


def test_vai_hang_ca_biet_cao_khong_keo_ca_bang_dai():
    cao, thap = [" ".join([CAU] * 3), "Cao", "2025"], ["Suy tim", "Cao", "2025"]
    dau = ["Vấn đề", "Mức", "Năm"]
    n = T.so_dong_hang(dau, [cao])[0][0]
    assert T.DONG_TOI_DA < n <= T.DONG_CAM, "hàng thử phải nằm giữa hai ngưỡng (đang %d dòng)" % n
    assert not T.qua_kho(dau, [cao] + [thap] * 19) and T.qua_kho(dau, [cao] + [thap] * 5)


# ───────────────────────────── đổi bảng thành thẻ ─────────────────────────────
def test_doi_bang_giu_du_chu_lien_ket_va_chay_lai_khong_doi():
    dau = ["#", "Câu hỏi", "Đã biết gì", "Mức", "Năm", "Đọc tiếp"]
    hang = [[str(i), "Thuốc %d có giúp không?" % i, "• %s. %s<br>• Ý thứ hai của hàng %d" % (CAU, CAU, i), "Thấp", "2025",
             "[[Chu_De_%d\\|Chủ đề %d]], [PMID %d](https://pubmed.ncbi.nlm.nih.gov/%d/)" % (i, i, 100 + i, 100 + i)] for i in range(1, 4)]
    goc = "# Trang\n\nMở đầu.\n" + _bang(dau, hang) + "\n\n## Phần sau\nCuối trang.\n"
    moi = T.doi_bang_qua_kho(goc)
    assert "|---" not in moi and T.so_bang_qua_kho(moi) == 0 and T.so_bang_qua_kho(goc) == 1
    for i, h in enumerate(hang, 1):
        khoi = moi[moi.index("%d. **Thuốc %d" % (i, i)):].split("\n\n")[0]
        assert not set(_tu(" ".join(h).replace("<br>", " "))) - set(_tu(khoi)), "rơi chữ ở hàng %d" % i
        assert "[[Chu_De_%d|Chủ đề %d]]" % (i, i) in khoi, "«\\|» để lại ngoài bảng thì liên kết gãy"
        assert "    - **Đã biết gì:**\n        - Ở người bệnh" in khoi and "\n        - Ý thứ hai của hàng %d" % i in khoi, "gạch «•» giả thành ý con thật"
        assert "    - **Mức:** Thấp · **Năm:** 2025" in khoi, "các ô ngắn gom một dòng"
    assert moi.startswith("# Trang\n\nMở đầu.\n\n1. **") and moi.endswith("\n\n## Phần sau\nCuối trang.\n")
    assert T.doi_bang_qua_kho(moi) == moi, "luỹ đẳng"


def test_bang_vua_kho_khoi_ma_va_yaml_giu_nguyen_tung_byte():
    xau = _bang(["A", "B", "C", "D"], [[CAU] * 4])
    assert T.qua_kho(["A", "B", "C", "D"], [[CAU] * 4])
    for s in ("---\nmo_ta: |\n%s\n---\n# T\n" % xau, "```\n%s\n```\n" % xau, "~~~md\n```\n%s\n~~~\n" % xau,
              "# T\n\n%s\n" % _bang(["Năm", "Mức"], [["2025", "Cao"]]), "Không có bảng nào.\n"):
        assert T.doi_bang_qua_kho(s) == s
    ca_hai = "```\n%s\n```\n\n%s\n" % (xau, xau)
    assert T.doi_bang_qua_kho(ca_hai).startswith("```\n%s\n```\n\n- **" % xau)


def test_danh_so_tu_100_van_thut_du_va_cot_ma_ghep_ten():
    L = T.bang_thanh_the(["#", "Câu hỏi", "Đã biết gì"], [["9", "Hỏi?", CAU], ["100", "Hỏi khác?", CAU]])
    assert "9. **Hỏi?**" in L and "100. **Hỏi khác?**" in L
    k = L.index("100. **Hỏi khác?**")
    assert L[k + 1].startswith("     - **Đã biết gì:** "), "«100. » rộng 5 ký tự: ý con thụt ít hơn thì rơi ra ngoài mục"
    M = T.bang_thanh_the(["Mã", "Phép kiểm", "Kết quả"], [["B1", "Nguồn rút", CAU], ["", "Trùng nguồn", CAU]])
    assert "- **B1 · Nguồn rút**" in M and "- **Trùng nguồn**" in M


def test_bang_hai_cot_noi_dung_lay_cot_trai_lam_nhan():
    L = T.bang_thanh_the(["Mục", "Nội dung"], [["Hiệu quả", CAU], ["**Theo dõi**", "• a<br>• b"], ["Chưa ghi", ""]])
    assert L == ["- **Hiệu quả:** " + CAU, "- **Theo dõi:**", "    - a", "    - b", "- **Chưa ghi**", ""]


def test_doc_y_doc_nguoc_dung_the():
    L = T.the("Tên", [("Lợi ích", CAU), ("Tác hại", "• a<br>• b"), ("", T.cap_ngan([("Mức", "Cao"), ("Năm", "2025")])), ("Trống", "")], so=3)
    assert L[0] == "3. **Tên**" and L[-1] == "" and "Trống" not in "\n".join(L)
    assert T.doc_y(L) == {"Lợi ích": CAU, "Tác hại": "a<br>b", "Mức": "Cao", "Năm": "2025"}
    assert T.doc_y("**Quyết định:** Áp dụng · **Mức:** Cao") == {"Quyết định": "Áp dụng", "Mức": "Cao"}


# ───────────────────────────── cửa ra của cả bản sao ─────────────────────────────
@pytest.fixture(scope="module")
def ban_sao():
    d = _nap("test_db3_du_lieu_1223", "test_dong_bo_ba_noi_vault_20261202.py")
    kho = d._kho()
    for c in kho:
        for it in getattr(c, "muc", None) or []:
            if hasattr(it, "effectText"):
                it.effectText = " ".join([CAU] * 4)
    return d.X, d.X.dung_ban_sao(kho, [], d.X.NguonRut(), d.HOM_NAY)


def test_ca_ban_sao_khong_con_bang_qua_kho(ban_sao):
    X, a = ban_sao
    md = {k: v for k, v in a.items() if k.endswith(".md")}
    assert len(md) > 10
    assert {k: X.TBO.so_bang_qua_kho(v) for k, v in md.items() if X.TBO.so_bang_qua_kho(v)} == {}


def test_cua_ra_chan_ca_bo_sinh_viet_sau_nay(ban_sao, monkeypatch):
    """Một bộ sinh mới quên luật vẫn phải bị cửa ra đổi: chèn bảng quá khổ vào một trang rồi dựng lại."""
    X, _a = ban_sao
    d = sys.modules["test_db3_du_lieu_1223"]
    goc = X.TBC.chuan_hoa_md
    monkeypatch.setattr(X.TBC, "chuan_hoa_md", lambda s: goc(s) + "\n\n" + _bang(["A", "B", "C", "D"], [[CAU] * 4]) + "\n")
    b = X.dung_ban_sao(d._kho(), [], X.NguonRut(), d.HOM_NAY)
    md = [v for k, v in b.items() if k.endswith(".md")]
    assert sum("- **%s**" % CAU in v or "**A:**" in v or ("- **" + CAU[:30]) in v for v in md) > 10
    assert not any(X.TBO.so_bang_qua_kho(v) for v in md)
