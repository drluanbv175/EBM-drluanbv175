"""Chốt: chữ trong vault Obsidian hiện đúng ở CẢ chế độ soạn lẫn chế độ đọc (bác sĩ 25/12/2026, kèm ảnh dòng chữ có «^vd-1» ở cuối: «Lỗi định
dạng,hãy kiểm tra những lỗi tương tự và sửa giúp tôi»).

Căn cứ của từng luật là phép vẽ thật trên Obsidian 1.15.1 (ghi ở đầu mục «cửa ra chữ» của `obsidian_trinh_bay.py`):
- mã neo khối giữ trong tệp (đích của liên kết), ẩn bằng CSS, CHỈ ở ghi chú do hệ sinh;
- trong thẻ màu: đậm, nghiêng, ký tự thoát viết bằng HTML; ngoài thẻ: «<» không viết `&lt;`;
- dấu câu thừa, ngoặc rỗng, «(**)» không lọt ra trang.
"""
from __future__ import annotations

import html
import importlib.util
import re
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, GOC / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_cua_ra_chu", "xuat_obsidian.py")
T, TT = X.TBO, X.TT
DO, XAM = '<span style="color:var(--color-red)">', '<span style="color:var(--text-muted)">'


def _nhin(s: str) -> str:
    """Chữ người đọc thấy."""
    s = re.sub(r"</?(?:span|b|i|br)\b[^<>]*>", "", s)
    return html.unescape(re.sub(r"\\([^\w\s]|_)", r"\1", re.sub(r"(?<!\\)\*", "", s)))


# ── mã neo ──────────────────────────────────────────────────────────────────────────────────────────

def test_ma_neo_an_o_che_do_soan_chi_tren_ghi_chu_he_sinh():
    luat = [x for x in X.CSS_AN_THUOC_TINH.split("\n") if ".cm-blockid" in x]
    assert len(luat) == 1 and "display: none !important" in luat[0]
    assert '.view-content:has(.metadata-property[data-property-key="%s"])' % X.KHOA_GHI_CHU_HE_SINH in luat[0], "không đụng ghi chú của bác sĩ"


def test_neo_van_nam_trong_tep_vi_lien_ket_tro_toi():
    v = "**66 bài** trong EndNote. ^vd-1\n\n- **Khuyến cáo** ^item-02"
    assert T.cua_ra_chu(v) == v


# ── thẻ màu ─────────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("vao,ra", [
    (DO + "**Nên làm**</span> hết", DO + "<b>Nên làm</b></span> hết"),
    (XAM + "*Trình bày lại **nguyên văn** bản*</span>", XAM + "<i>Trình bày lại <b>nguyên văn</b> bản</i></span>"),
    (DO + r"**\[CẦN tra giá\]**</span>", DO + "<b>&#91;CẦN tra giá&#93;</b></span>"),
    (DO + r"**HLA-B\*58:01 a\_b 20\%\%**</span>", DO + "<b>HLA-B&#42;58:01 a&#95;b 20&#37;&#37;</b></span>"),
    (DO + "**Không dùng (&lt;21 ngày) & bú**</span>", DO + "<b>Không dùng (&lt;21 ngày) &amp; bú</b></span>"),
    ("chữ<span>**(ghi chú)**</span>chữ", "chữ<span><b>(ghi chú)</b></span>chữ"),
    (DO + "***vừa đậm vừa nghiêng***</span>", DO + "<b><i>vừa đậm vừa nghiêng</i></b></span>"),
])
def test_trong_the_mau_dung_html_khong_dung_dau_markdown(vao, ra):
    assert T.cua_ra_chu(vao) == ra and T.cua_ra_chu(ra) == ra, "luỹ đẳng"
    assert _nhin(vao) == _nhin(ra), "chữ người đọc thấy không đổi"
    assert T.loi_hien_chu(vao) and not T.loi_hien_chu(ra)


def test_dau_nho_hon_tran_trong_the_mau_phai_thanh_ma_html():
    """«<21» trần trong thẻ màu làm Obsidian đọc phần còn lại của cả trang thành HTML (đo 25/12/2026)."""
    assert T.cua_ra_chu(DO + "tuổi <21</span>") == DO + "tuổi &lt;21</span>"


@pytest.mark.parametrize("trong", ["xem [[PMID 1|nguồn]]", "chạy `lenh`", "xem [web](https://a.b)", "**không khép", "**a *b** c*"])
def test_the_mau_co_lien_ket_hay_dau_khong_khep_thi_bo_mau_giu_chu(trong):
    assert T.cua_ra_chu("a " + DO + trong + "</span> b") == "a " + trong + " b"


# ── ngoài thẻ ───────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("vao,ra", [
    ("mốc (&lt;21, 21 đến &lt;30, &lt; 6,5%, >42)", "mốc (<21, 21 đến <30, < 6,5%, >42)"),
    ("gõ --duyet \"&lt;lời duyệt>\"", "gõ --duyet \"\\<lời duyệt>\""),
    ("chạy --file <bản này> cho mọi mục", "chạy --file \\<bản này> cho mọi mục"),
    ("chạy `duyet --tham-chieu &lt;mã> --ap-dung`", "chạy `duyet --tham-chieu <mã> --ap-dung`"),
    ("Vị có dấu (**), như mã tiền **rất độc**", "Vị có dấu (\\*\\*), như mã tiền **rất độc**"),
    ("không dùng GRADE.. Câu sau", "không dùng GRADE. Câu sau"),
    ("PMID: 42248158.. 22/12/2026 — viết lại", "PMID: 42248158. 22/12/2026 — viết lại"),
    ("không chính xác của ước lượng . Độ không đồng nhất ; còn lại", "không chính xác của ước lượng. Độ không đồng nhất; còn lại"),
    ('"\\\\"Cochrane Database Syst Rev\\\\"[ta]"', '""Cochrane Database Syst Rev"[ta]"'),
    ("(2014). <b>mediation</b>          :      <i>R</i>   gói", "(2014). <b>mediation</b> : <i>R</i> gói"),
])
def test_chu_thuong_khong_lo_ky_hieu(vao, ra):
    assert T.cua_ra_chu(vao) == ra and T.cua_ra_chu(ra) == ra


@pytest.mark.parametrize("v", [
    "Thêm ITEM-32..39 và ô «..» là không có dữ liệu", "còn nữa… và ../thu-muc/tep.md", "p<0,05 và <1%", "dòng một<br/>dòng hai <sub>2</sub>",
    "[mở](https://a.b/x?y=1&lt;2..) và [[Chủ đề ; lạ|tên]]", "`a  ..  b ; c`", "```mermaid\nA[\"x &lt; y ..\"]\n```", "| a | — ; |\n|---|---|\n| , | b |",
    "---\ntieu_de: \"a .. &lt; b ;\"\n---\nchữ", "- ý\n    - ý con", "<https://pubmed.ncbi.nlm.nih.gov/1/>", "đã thoát \\<tên>",
])
def test_cho_dung_thi_giu_nguyen_tung_byte(v):
    assert T.cua_ra_chu(v) == v


def test_moi_ghi_chu_cua_ban_sao_qua_cua_ra(monkeypatch):
    """Gỡ cửa ra khỏi `dung_ban_sao` ⇒ đỏ: chữ hỏng chèn ở bước ngay trước phải sạch ở mọi ghi chú."""
    d = _nap("du_lieu_cua_ra_chu", "test_dong_bo_ba_noi_vault_20261202.py")
    X2 = d.X
    goc = X2.TBC.chuan_hoa_md
    monkeypatch.setattr(X2.TBC, "chuan_hoa_md", lambda v: goc(v) + "\n\n" + DO + "**đậm &lt;21**</span> và &lt;30 câu..\n")
    b = X2.dung_ban_sao(d._kho(), [], X2.NguonRut(), d.HOM_NAY)
    md = [v for k, v in b.items() if k.endswith(".md") and "đậm &lt;21" in v]
    assert len(md) > 5 and all(DO + "<b>đậm &lt;21</b></span> và <30 câu." in v for v in md)
    assert not [x for v in md for x in T.loi_hien_chu(v)]


def test_ban_tom_tat_co_mau_ra_vault_sach():
    md = "\n".join([TT.viet("A [!nguy hiểm <21!] B [+lợi+] C [CẦN tra giá] D [ngoài bài: số X] E **đậm** <30"), TT._nhan("NÊN LÀM", "la")])
    assert T.loi_hien_chu(md), "phép thử phải chạm lỗi thật"
    r = T.cua_ra_chu(X.TBC.chuan_hoa_md(md))
    assert not T.loi_hien_chu(r) and "**đậm** <30" in r and "[CẦN tra giá]" in _nhin(r)


# ── ngoặc rỗng, chữ «dashboard ghi thêm» ─────────────────────────────────────────────────────────────

def test_bo_loi_dan_cach_doc_khong_de_ngoac_rong():
    G = _nap("dien_giai_cua_ra", "dien_giai_khoang_trong.py")
    assert G.bo_loi_kho("BSR 2025 (đọc toàn văn): khuyến cáo 11c") == "BSR 2025: khuyến cáo 11c"
    assert G.bo_loi_kho("BSR 2025 khuyến cáo 16 (đọc toàn văn 08/12/2026): người") == "BSR 2025 khuyến cáo 16: người"
    assert G.bo_loi_kho("nhãn FDA (mục 4; đọc toàn văn): không dùng") == "nhãn FDA (mục 4): không dùng"
    assert G._bo_dan("không có dữ liệu vi sinh (đọc toàn văn 08/12/2026)") == "Không có dữ liệu vi sinh"
