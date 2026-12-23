"""Chốt trình bày khoa học của vault Obsidian (16/12/2026).

Bác sĩ (16/12/2026, kèm ảnh trang «Chuyên khoa · Khớp»): «Với cách trình bày vấn đề ,chứng cứ như vậy thật sự rất khó để tiếp cận
và không đúng chuẩn khoa học» · «Rà soát lại toàn bộ các vấn đề trình bày trong Obsidian đảm bảo cho việc tiếp cận chứng cứ một
cách dễ dàng và khoa học nhất». Đo trên vault thật trước khi sửa: 14.115 ô liên kết ở «04 Bằng chứng» và 3.063 ở trang chuyên khoa
hiện MÃ slug («HoiChungDauVungPhucHop_CRPS_20261216»); 1.467 + 1.880 chữ bị cắt giữa từ; bảng tới 9 cột với chuỗi mã biểu tượng
(«📚 7 · ✅ 2 · 🕳 3») phải tra chú giải; thuật ngữ vận hành («phiếu tháng», «trục», «hạng toàn kho») trong chữ cho người đọc.

Mỗi chốt kiểm HÀNH VI trên mã sống (không khớp chuỗi cả tệp mã nguồn):
  • `_cat_tu` — một luật cắt chữ duy nhất, chép đồng nhất ở mọi mô-đun vault, không cắt giữa từ;
  • `xuat_obsidian.gan_ten_lien_ket` / `ten_hien_chu_de` — liên kết chủ đề mang tên đọc được, đích giữ nguyên, luỹ đẳng, không
    đụng YAML/khối mã/mã nội dòng/nhúng, thoát «\\|» trong bảng; bản cũ ghi «(bản dd/mm/yyyy)»;
  • trang chuyên khoa — bố cục đánh số, bảng ≤ 7 cột, mọi liên kết neo khối có đích thật, nhãn «qua tài liệu trong nhóm» và thứ tự
    «liên quan trực tiếp trước», mục Phương pháp có GRADE + khung khoảng trống Robinson (PMID đã tra PubMed 16/12/2026);
  • lớp khoảng trống — lý do bằng lời trong ô dữ liệu.
"""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


# dữ liệu giả dùng chung với chốt bản đồ chuyên khoa 05/12 (cây nhóm, phiếu, chủ đề) — nạp dưới tên riêng
T = _nap("test_ck_du_lieu_tbkh_1216", "test_obsidian_chuyen_khoa_20261205.py")
KT, CK = T.KT, T.CK
X = _nap("xuat_obsidian_tbkh_1216", "xuat_obsidian.py")
HOM_NAY = dt.date(2026, 12, 16)

MO_DUN_CAT_TU = ("xuat_obsidian.py", "obsidian_chuyen_khoa.py", "obsidian_khoang_trong.py", "obsidian_ban_do.py",
                 "obsidian_thay_doi.py", "obsidian_viec_cho.py", "obsidian_dong_chay.py", "obsidian_van_de.py")
RE_BANG_TRAN = re.compile(r"(?<!!)\[\[([^\[\]|#^\n\\]+)\]\]")
RE_NEO_LIEN = re.compile(r"\[\[([^\[\]|#\n]*)#\^(vd-\d+)(?:\\?\|[^\]]*)?\]\]")


def _than(van: str) -> list[str]:
    """Các dòng chữ cho người đọc: bỏ phần đầu YAML và khối mã."""
    L = van.split("\n")
    if L and L[0].strip() == "---":
        k = next((j for j in range(1, len(L)) if L[j].strip() == "---"), 0)
        L = L[k + 1:]
    ra, trong = [], False
    for d in L:
        if d.lstrip().startswith(("```", "~~~")):
            trong = not trong
            continue
        if not trong:
            ra.append(d)
    return ra


def _bang(dong: list[str]) -> list[list[str]]:
    """Các bảng Markdown (mỗi bảng = các dòng liền nhau bắt đầu bằng «|»)."""
    ra, cur = [], []
    for d in dong + [""]:
        if d.lstrip().startswith("|"):
            cur.append(d)
        elif cur:
            ra.append(cur)
            cur = []
    return ra


def _so_cot(dong_tieu_de: str) -> int:
    return len(re.split(r"(?<!\\)\|", dong_tieu_de.strip().strip("|")))


# ───────────────────────────── cắt chữ theo ranh giới từ ─────────────────────────────
def _ham(tep: str, ten: str):
    cay = ast.parse((REPO / "tools" / tep).read_text(encoding="utf-8"))
    for n in cay.body:
        if isinstance(n, ast.FunctionDef) and n.name == ten:
            if n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant):
                n.body = n.body[1:]      # bỏ docstring: so phần THI HÀNH
            return ast.dump(n)
    return None


def test_cat_tu_dong_nhat_o_moi_mo_dun_vault():
    """Một luật cắt chữ: mô-đun nào viết luật riêng (hay cắt cứng `t[:n]`) là lệch chuẩn trình bày toàn vault (§6.7)."""
    ban = {t: _ham(t, "_cat_tu") for t in MO_DUN_CAT_TU}
    assert all(ban.values()), "thiếu `_cat_tu` ở: %s" % [t for t, v in ban.items() if not v]
    assert len(set(ban.values())) == 1, "`_cat_tu` lệch giữa các mô-đun"


@pytest.mark.parametrize("mo_dun", ["X", "CK", "KT"])
def test_cat_tu_khong_cat_giua_tu(mo_dun):
    f = {"X": X, "CK": CK, "KT": KT}[mo_dun]._cat_tu
    goc = "Hội chứng đau vùng phức hợp typ 1 sau gãy đầu dưới xương quay"
    assert f(goc, 200) == goc and f("ngắn", 4) == "ngắn"
    for n in range(8, len(goc)):
        r = f(goc, n)
        assert len(r) <= n and r.endswith("…")
        tu = r[:-1].split()
        assert tu and all(w in goc.split() for w in tu), "cắt giữa từ ở n=%d: %r" % (n, r)
    assert f("Khôngcókhoảngtrắngnàotrongchuỗinày", 12) == "Khôngcókhoả…", "một khối liền ⇒ cắt cứng, không vượt trần"


# ───────────────────────────── tên đọc được cho liên kết chủ đề ─────────────────────────────
TEN = {"A_20261120": "Đau vùng phức hợp", "A_20261101": "Đau vùng phức hợp (bản 01/11/2026)"}


def test_gan_ten_doan_van_va_bang():
    f = X.gan_ten_lien_ket
    assert f("Xem [[A_20261120]].", TEN) == "Xem [[A_20261120|Đau vùng phức hợp]]."
    assert f("| [[A_20261120]] | 3 |", TEN) == "| [[A_20261120\\|Đau vùng phức hợp]] | 3 |", "trong bảng phải thoát «\\|»"
    assert f("> | [[A_20261101]] |", TEN) == "> | [[A_20261101\\|Đau vùng phức hợp (bản 01/11/2026)]] |", "bảng trong khung chú thích"
    assert f("[[KhongCo_20261201]] và [[PMID 111]]", TEN) == "[[KhongCo_20261201]] và [[PMID 111]]", "chỉ đổi slug chủ đề đã biết"


@pytest.mark.parametrize("van", [
    "---\nlien_quan: \"[[A_20261120]]\"\n---\nthân",
    "```mermaid\nflowchart LR\n  a[\"[[A_20261120]]\"]\n```",
    "~~~\n[[A_20261120]]\n~~~",
    "viết `[[A_20261120]]` trong ghi chú",
    "![[A_20261120]]",
    "[[A_20261120|tên bác sĩ đặt]] · [[A_20261120#Bằng chứng]] · [[#^vd-1\\|Suy tim]]",
])
def test_gan_ten_khong_dung_vung_bao_ve(van):
    assert X.gan_ten_lien_ket(van, TEN) == van


def test_gan_ten_luy_dang_va_giu_dich():
    van = "# Tiêu đề\n\n| Chủ đề |\n|---|\n| [[A_20261120]] |\n\nĐoạn [[A_20261101]] và `[[A_20261120]]`."
    mot = X.gan_ten_lien_ket(van, TEN)
    assert X.gan_ten_lien_ket(mot, TEN) == mot, "KN-11: chạy lại không đổi"
    ngoai_ma = "".join(mot.split("`")[0::2])
    assert RE_BANG_TRAN.findall(ngoai_ma) == [], "không còn liên kết trần ngoài mã nội dòng"
    assert "`[[A_20261120]]`" in mot, "mã nội dòng giữ nguyên"
    dich = re.findall(r"\[\[([^\[\]|\\#^]+)(?:\\?\|[^\]]*)?\]\]", mot)
    assert dich == ["A_20261120", "A_20261101", "A_20261120"], "đích liên kết giữ nguyên, chỉ thêm chữ hiển thị"


def _cd(slug, q):
    return SimpleNamespace(slug=slug, data={"meta": {"question": q}})


def test_ten_hien_ban_hien_hanh_ban_cu_va_ky_tu_cu_phap():
    q = "Hội chứng đau vùng phức hợp: điều trị nào có hiệu quả?"
    cds = [_cd("A_20261101", q), _cd("A_20261120", q), _cd("B", "Tăng huyết áp [ẩn] | người cao tuổi"), _cd("C", "")]
    pb = {"A_20261101": SimpleNamespace(hien_hanh=False, ban_hien_hanh="A_20261120"),
          "A_20261120": SimpleNamespace(hien_hanh=True, ban_hien_hanh="A_20261120")}
    t = X.ten_hien_chu_de(cds, pb)
    assert t["A_20261120"] and "_" not in t["A_20261120"] and "2026" not in t["A_20261120"], "bản hiện hành: tên, không mã"
    assert t["A_20261101"] == t["A_20261120"] + " (bản 01/11/2026)", "bản cũ: tên bản hiện hành + ngày của bản"
    assert not set("|[]") & set(t["B"]), "chữ hiển thị không mang ký tự cú pháp liên kết"
    assert t["C"] == "C", "không có câu hỏi ⇒ giữ slug (không bịa tên)"
    t2 = X.ten_hien_chu_de(cds, pb, {"A_20261120": "Đau vùng phức hợp"})
    assert t2["A_20261120"] == "Đau vùng phức hợp" and t2["A_20261101"] == "Đau vùng phức hợp (bản 01/11/2026)", \
        "tên hồ sơ vấn đề (đã duy nhất) thắng câu hỏi rút gọn"


def _chu_de_that(ten_tep, q):
    return X.ChuDe(slug=X.slug_chu_de(ten_tep), tep=ten_tep, sha="s", data={"meta": {"question": q}, "summary": {}, "items": [
        {"id": "ITEM-01", "pmid": "111", "decision": "apply", "gradeLevel": "high", "title": "Mục một"}]})


def test_dung_ban_sao_moi_lien_ket_chu_de_co_ten_doc_duoc():
    q = "Hội chứng đau vùng phức hợp typ 1: điều trị nào có hiệu quả?"
    kho = [_chu_de_that("WebDashboard_EBM_A_20261101.html", q), _chu_de_that("WebDashboard_EBM_A_20261120.html", q)]
    a = X.dung_ban_sao(kho, [], X.NguonRut(), HOM_NAY)
    slug = {cd.slug for cd in kho}
    tran = []
    for rel, van in a.items():
        if not rel.endswith(".md"):
            continue
        for d in _than(van):
            for j, doan in enumerate(d.split("`")):
                if j % 2 == 0:
                    tran += [(rel, s) for s in RE_BANG_TRAN.findall(doan) if s.strip() in slug]
    assert tran == [], "liên kết chủ đề còn hiện mã slug: %s" % tran[:5]
    noi = _than(a["%s/Cập nhật nối tiếp.md" % X.THU_MUC_CHI_MUC])
    assert any("[[A_20261120\\|" in d for d in noi)
    assert any("(bản 01/11/2026)" in v for v in a.values()), "bản cũ hiện kèm ngày của bản"
    assert X.dung_ban_sao(kho, [], X.NguonRut(), HOM_NAY) == a, "tất định"


# ───────────────────────────── trang chuyên khoa ─────────────────────────────
@pytest.fixture(scope="module")
def trang():
    return {rel: "\n".join(v[2]) for rel, v in T._trang().items()}


def test_trang_chuyen_khoa_bang_gon_va_khong_ma_bieu_tuong_dem(trang):
    ma_dem = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]️?\s?\d")
    for rel, van in trang.items():
        for b in _bang(_than(van)):
            assert _so_cot(b[0]) <= 7, "%s: bảng %d cột — %s" % (rel, _so_cot(b[0]), b[0])
            for d in b[2:]:
                assert not ma_dem.search(d), "%s: ô bảng còn mã biểu tượng đếm số — %s" % (rel, d)


def test_trang_chuyen_khoa_khong_thuat_ngu_van_hanh(trang):
    for rel, van in trang.items():
        doc = re.split(r"^## \d+\. Phương pháp và định nghĩa", van, flags=re.M)[0].lower()
        for t in ("phiếu tháng", "trục", "hạng toàn kho", "(gắn)", "(chung)"):
            assert t not in doc, "%s: chữ cho người đọc còn thuật ngữ vận hành «%s»" % (rel, t)


def test_trang_chuyen_khoa_bo_cuc_danh_so_va_phuong_phap(trang):
    tm = trang["%s/%s.md" % (CK.THU_MUC_CON, CK.ten_trang_ck("Tim mạch"))]
    muc = re.findall(r"^## (\d+)\. ", tm, flags=re.M)
    assert muc == [str(i) for i in range(1, len(muc) + 1)] and len(muc) >= 6, "mục đánh số liên tục 1…n"
    for t in ("## 1. Các vấn đề", "## 2. Việc nên làm, chứng cứ đủ chắc", "## 3. Câu hỏi lâm sàng chưa có lời giải chắc chắn",
              "## 4. Sơ đồ chuyên khoa → vấn đề", "## 5. Chi tiết từng vấn đề"):
        assert t in tm
    assert re.search(r"\*Bảng 1\..*\*", tm) and re.search(r"\*Hình 1\..*\*", tm), "bảng/hình có số và chú thích"
    pp = tm.split("Phương pháp và định nghĩa", 1)[1]
    assert "GRADE" in pp and "PMID 18436948" in pp and "Robinson" in pp and "PMID 21937195" in pp
    assert "KHÔNG có nghĩa là chứng cứ yếu" in pp, "«không phân hạng» ≠ chứng cứ yếu"


def test_moi_lien_ket_neo_khoi_co_dich_that(trang):
    ten_trang = {rel.rsplit("/", 1)[-1][:-3]: van for rel, van in trang.items()}
    so = 0
    for rel, van in trang.items():
        neo = re.findall(r" \^(vd-\d+)$", van, flags=re.M)
        assert len(neo) == len(set(neo)), "%s: neo khối trùng" % rel
        for dich, n in RE_NEO_LIEN.findall(van):
            dich_van = ten_trang.get(dich) if dich else van
            assert dich_van is not None, "%s: trỏ tới trang không có — %s" % (rel, dich)
            assert re.search(r" \^%s$" % re.escape(n), dich_van, flags=re.M), "%s: neo ^%s không có ở %s" % (rel, n, dich or rel)
            so += 1
    assert so >= 8


def test_lien_quan_truc_tiep_truoc_va_nhan_qua_tai_lieu_trong_nhom(trang):
    th = trang["%s/%s.md" % (CK.THU_MUC_CON, CK.ten_trang_ck("Thận"))]
    kt = th.split("## 3. Câu hỏi lâm sàng chưa có lời giải chắc chắn", 1)[1].split("## 4.", 1)[0]
    assert "(qua tài liệu trong nhóm) · **Nguồn:** PMID 222" in kt
    assert kt.index("PMID 666") < kt.index("PMID 222"), "mục của tổng hợp chính đứng trước mục chỉ nối qua một tài liệu"
    hang = next(d for d in kt.split("\n\n") if "PMID 666" in d)
    assert "Độ chắc chắn rất thấp: kết quả thật có thể khác nhiều" in hang and "Áp dụng theo khuyến cáo và theo dõi đáp ứng." in hang, \
        "nói vì sao chưa chắc và lúc này làm gì, không chỉ gọi tên mức chứng cứ"


def test_sap_xep_truc_tiep_truoc_khi_muc_qua_tai_lieu_co_hang_cao_hon():
    """Mục chỉ nối qua MỘT tài liệu trong nhóm (đo 16/12: 8% khoảng trống, 12% khuyến cáo) không được chen lên trước mục của tổng
    hợp chính dù hạng/mức chứng cứ của nó cao hơn."""
    x = {"lien": {"Chinh_20261201": ("gắn", 0), "LienQuan_20261201": ("chung", 3)}}
    g = lambda slug, hang: SimpleNamespace(chinh=SimpleNamespace(slug=slug), hang=hang, khoa_gom="k%d" % hang)
    kts = [(g("Le_20261201", 1), x), (g("LienQuan_20261201", 3), x), (g("Chinh_20261201", 2), x)]
    assert [t[0].chinh.slug for t in CK._sap_kt(kts)] == ["Chinh_20261201", "LienQuan_20261201", "Le_20261201"]
    m = lambda slug, grade: SimpleNamespace(slug=slug, grade=grade, idx=1)
    ros = [(m("Le_20261201", "high"), x), (m("Chinh_20261201", "mod"), x)]
    assert [t[0].slug for t in CK._sap_ro(ros, KT)] == ["Chinh_20261201", "Le_20261201"]


def test_trang_tong_ten_chuyen_khoa_doc_duoc(trang):
    tong = trang["%s.md" % CK.TEN_TRANG]
    assert "| [[Chuyên khoa · Tim mạch\\|Tim mạch]]" in tong and "## 1. Các chuyên khoa" in tong
    assert "## 3. Vấn đề chưa có tổng hợp chứng cứ" in tong


# ───────────────────────────── lớp khoảng trống ─────────────────────────────
def test_the_cho_chua_chac_moi_noi_cung_bon_y_va_doc_duoc_khong_can_tra_ma(trang):
    """Bác sĩ 22/12/2026: «Cách trình bày vấn đề trên đọc cũng không hiểu và tư duy được»; 23/12/2026: «Trình bày trong Obsidian không phù hợp
    chút nào». Mọi nơi nêu chỗ chưa chắc dùng cùng một thẻ bốn ý, ý nào cũng có chữ, không mã biểu tượng, không điểm hạng, không tên tệp."""
    kts = KT.gom_khoang_trong(T.CHU_DE, {}, None)
    bieu = {KT.LOAI[x][0] for x in KT.THU_TU_LOAI}
    noi = {"tong_quan": KT.trang_tong_quan(T.CHU_DE, kts)}
    noi.update({rel: _than(v) for rel, v in trang.items()})
    dem = 0
    for ten, L in noi.items():
        assert not [b for b in _bang(L) if KT.DG.HANG_BANG[1] in b[0]], "%s: câu dài lại nằm trong bảng" % ten
        for i, d in enumerate(L):
            m = re.match(r"\d+\. \*\*(.+\?)\*\*", d)
            if not m:
                continue
            than = []
            for x in L[i + 1:]:
                if not x.startswith("    "):
                    break
                than.append(x)
            y = KT.DG.TBO.doc_y(than)
            assert tuple(list(y)[:3]) == KT.DG.HANG_BANG[1:4] and all(y.values()), "%s: %s thiếu ý" % (ten, d)
            chu = "".join([d, *(y[k] for k in KT.DG.HANG_BANG[1:4])])
            assert not bieu & set(chu) and not re.search(r"WebDashboard|\d+ điểm|CẦN BỔ SUNG", chu), "%s: %s" % (ten, d)
            dem += 1
    assert dem >= 6, "phép kiểm phải chạm tới các thẻ thật (%d thẻ)" % dem
