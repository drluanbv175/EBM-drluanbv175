"""Thẻ khám nhanh, tên gọi khác, bản cũ xuống cuối, mẫu ghi chú trong vault Obsidian (23/12/2026).

Bác sĩ duyệt bốn mục: thẻ khám nhanh một màn hình (việc nên làm, không nên, cờ đỏ, liên kết tới chứng cứ) · tên viết tắt, tiếng Anh, không dấu ·
bản cũ xuống cuối kết quả tìm kiếm, không xoá · mẫu ghi chú ca ẩn danh và thẻ ôn tập. Chốt:
① không ý nào của ba danh sách biến mất khỏi thẻ, chữ nguyên văn, cờ đỏ đủ ý và đứng đầu; nguồn đã rút phải thấy trên thẻ;
② liên kết của thẻ trúng trang vấn đề và tiêu đề có thật; bản tin và cảnh báo thuốc không có thẻ;
③ một tên gọi chỉ thuộc một trang; ④ bộ lọc bản cũ khớp ĐÚNG bản cũ, không đụng mục của bác sĩ, bác sĩ gỡ thì không thêm lại, `app.json`
hỏng thì không sửa; ⑤ mẫu không mang dấu «hệ sinh», không ghi vào thư mục của bác sĩ.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_the_kham_dut", "xuat_obsidian.py")
VD, TK, TI = X.VD, X.TK, X.TI


def _m(idx=1, dec="apply", grade="mod", **kw):
    g = dict(idx=idx, tieu_de="Mục %d" % idx, nguon="Nguồn thử", thiet_ke="RCT", co_dinh_danh=True, ho_so="PMID %d" % (100 + idx),
             rut="da-kiem-con-han", grade=grade, dec=dec, hanh_dong="Làm X", loi_ich="NNT 10", theo_doi="Đo lại sau 3 tháng",
             ma="ITEM-%02d" % idx, pmid=str(100 + idx))
    g.update(kw)
    return VD.Muc(**g)


def _v(slug="A_20261101", muc=None, **kw):
    g = dict(slug=slug, cau_hoi="Bệnh A ở người lớn ngoại trú: tiếp cận", nen_lam=("Làm A",), khong_nen=("Không B",), co_do=("Cờ C",),
             pico=(("P", "Người lớn"),), muc=tuple(muc if muc is not None else [_m()]), chuyen_khoa="Tim mạch", cap_nhat="2026-11-01")
    g.update(kw)
    return VD.VanDe(**g)


def _y(tien_to: str, so_y: int, so_chu: int) -> tuple:
    return tuple("%s%d " % (tien_to, i) + " ".join("chữ" for _ in range(so_chu - 1)) for i in range(1, so_y + 1))


# ───────────────────────────── ① nội dung thẻ ─────────────────────────────
def test_the_du_moi_y_nguyen_van_co_do_dung_dau_va_day_du():
    v = _v(co_do=_y("co", 6, 20), nen_lam=_y("nen", 12, 40), khong_nen=_y("tranh", 9, 40))
    L = TK.the(v, "Bệnh A", VD)
    t = "\n".join(L)
    for y in v.co_do + v.nen_lam + v.khong_nen:
        assert sum(1 for d in L if d.endswith(". " + y)) == 1, "mỗi ý hiện đúng một lần, nguyên văn"
    vt = [t.index("## " + x) for x in ("Cờ đỏ", "Nên làm", "Không nên", TK.TIEU_DE_CON_LAI, TK.TIEU_DE_CHUNG_CU)]
    assert vt == sorted(vt)
    truoc = t[:t.index("## " + TK.TIEU_DE_CON_LAI)]
    assert all(y in truoc for y in v.co_do), "cờ đỏ không bao giờ bị đẩy xuống dưới"
    n = truoc.count(". nen")
    assert 3 <= n < 12 and "Còn %d ý" % (12 - n) in truoc and "%d. nen%d" % (n + 1, n + 1) in t, "đánh số tiếp, ghi rõ còn bao nhiêu ý"


def test_ngan_sach_chu_mot_man_hinh_va_nhuong_cho_nhau():
    v = _v(co_do=_y("co", 4, 15), nen_lam=_y("nen", 20, 20), khong_nen=_y("tranh", 20, 20))
    assert TK.chu_man_hinh_dau(TK.the(v, "Bệnh A", VD)) <= TK.NGAN_SACH_CHU + 80
    # danh sách kia ngắn ⇒ danh sách này được dùng phần còn thừa
    c, n = list(_y("c", 3, 20)), list(_y("n", 20, 20))
    assert TK.chia(c, n, ["ngắn"])[0] > TK.chia(c, n, list(_y("k", 20, 20)))[0]
    # cờ đỏ rất dài ⇒ vẫn còn việc nên làm và không nên
    assert TK.chia(list(_y("c", 10, 60)), list(_y("n", 9, 20)), list(_y("k", 9, 20))) >= (3, 2)
    # ý đầu dài hơn cả ngân sách ⇒ vẫn hiện, không để trống mục
    assert TK.chia(list(_y("c", 10, 60)), list(_y("n", 4, 200)), list(_y("k", 4, 200))) == (3, 2)
    # không để lại đúng một ý ngắn ở phần dưới
    assert TK._lay_dau(["a " * 30, "b " * 30, "ý ngắn"], 60, 1) == 3
    assert TK.so_chu("[hai chữ](x/y%20z.md) và [[đích|ba chữ nữa]]") == 6


def test_the_neu_nguon_da_rut_va_bang_khuyen_cao_co_ten():
    v = _v(muc=[_m(1), _m(2, rut="da-rut"), _m(3, dec="consider"), _m(4, ban_moi=("Bản 2026",))])
    L = TK.the(v, "Bệnh A", VD)
    t = "\n".join(L)
    assert t.index("Nguồn đã bị rút") < t.index("## Cờ đỏ"), "nguồn đã rút phải đọc trước mọi việc cần làm"
    hang = [d for d in L if d.startswith("| [[")]
    assert len(hang) == 3 and "Mục 1" in hang[0] and "**nguồn đã rút**" in hang[1] and "bản mới hơn" in hang[2], "bảng nêu TÊN khuyến cáo, không chỉ mã"
    assert "Mục 3" not in t, "bảng cuối thẻ chỉ gồm khuyến cáo áp dụng ngay"
    assert "không có khuyến cáo nào ở mức áp dụng ngay" in "\n".join(TK.the(_v(muc=[_m(1, dec="notyet")]), "Bệnh A", VD))


def test_the_khong_dung_khung_va_noi_ro_khi_ho_so_trong():
    t = "\n".join(TK.the(_v(co_do=(), khong_nen=()), "Bệnh A", VD))
    assert "> [!" not in t and "không có nghĩa là không có dấu hiệu nguy hiểm" in t and "Hồ sơ chưa ghi mục này." in t
    assert VD.CUNG_CO_KIEM_CHUNG in t


def test_the_mang_lop_css_va_doan_css_cua_he_co_luat_cho_lop_do():
    y = TK.truong_yaml(_v(), X.PHIEN_BAN_KHUON, VD)
    assert y["cssclasses"] == [TK.LOP_CSS] and re.search(r"^\.%s \{ --file-line-width: \d+px;" % TK.LOP_CSS, X.CSS_AN_THUOC_TINH, re.M)
    assert "cssclasses" not in VD.truong_yaml(_v(), X.PHIEN_BAN_KHUON), "chỉ riêng thẻ khám đổi bề rộng cột"


def test_ban_tin_canh_bao_thuoc_va_ho_so_rong_khong_co_the():
    assert TK.co_the(_v(), VD)
    assert not TK.co_the(_v(chuyen_khoa=VD.BAN_TIN), VD) and not TK.co_the(_v(chuyen_khoa=VD.CANH_BAO_THUOC), VD)
    assert not TK.co_the(_v(co_do=(), nen_lam=(), khong_nen=()), VD)


# ───────────────────────────── ② liên kết ─────────────────────────────
def test_lien_ket_cua_the_trung_trang_va_tieu_de_co_that():
    v = _v(nen_lam=("Làm A (ITEM-01)",), muc=[_m(1, ban_moi=("Bản 2026",)), _m(2)])
    ten = {v.slug: "Bệnh A"}
    the = X.ten_the_kham([v], ten)
    ra = {**X.tep_van_de([v], ten, None, ten_the=the), **X.tep_the_kham([v], ten, the)}
    duong = VD.ban_do_duong(ra)
    ra = {k: VD.doi_lien_ket(t, k, duong) for k, t in ra.items()}
    t_the, t_trang = ra["00 Thẻ khám nhanh/Bệnh A · thẻ khám.md"], ra["00 Vấn đề lâm sàng/Bệnh A.md"]
    assert "[Thẻ khám nhanh](../00%20Thẻ%20khám%20nhanh/Bệnh%20A%20·%20thẻ%20khám.md)" in t_trang
    tieu_de = {re.sub(r"^#+ ", "", d) for d in t_trang.split("\n") if d.startswith("#")}
    neo = re.findall(r"\]\(\.\./00%20Vấn%20đề%20lâm%20sàng/Bệnh%20A\.md#([^)]+)\)", t_the)
    assert len(neo) >= 4 and all(unquote(x) in tieu_de for x in neo), "mã khuyến cáo trên thẻ mở đúng thẻ chứng cứ của trang đầy đủ"
    cung_trang = {unquote(x) for x in re.findall(r"\]\(#([^)]+)\)", t_the)}
    assert cung_trang <= {re.sub(r"^#+ ", "", d) for d in t_the.split("\n") if d.startswith("#")}, "neo trong thẻ phải là tiêu đề của chính thẻ"
    dau = "\n".join(VD.phan_tra_nhanh([v], ten, the))
    assert "[[Bệnh A]] ([[Bệnh A · thẻ khám|thẻ]])" in dau and "thẻ khám nhanh một màn hình" in dau
    assert "thẻ" not in "\n".join(VD.phan_tra_nhanh([v], ten)).split("**Tim mạch")[0].replace("có thể", ""), "không có thẻ thì không hứa thẻ"


# ───────────────────────────── ③ tên gọi ─────────────────────────────
def test_ten_goi_moi_ten_mot_trang_ngan_va_khong_trung_ma():
    bang = TI.doc_ten_goi((REPO / "sync" / TI.TEN_TEP_TEN_GOI).read_text(encoding="utf-8"))
    assert len(bang) >= 150 and TI.ten_trung(bang) == {}, "hai trang cùng tên ⇒ «Mở nhanh» không biết đưa trang nào lên đầu"
    ma = {TI.khoa_ten(k) for k in bang}
    for k, ds in bang.items():
        assert not re.search(r"\d{8}$", k) and ds, k
        for x in ds:
            assert len(x + TK.HAU_TO) <= VD.TRAN_BI_DANH and x == x.strip() == unicodedata.normalize("NFC", x), (k, x)
            assert TI.khoa_ten(x) not in ma or TI.khoa_ten(x) == TI.khoa_ten(k), (k, x)
    # không ghi thêm dạng không dấu của chính một tên có dấu trong cùng trang (Obsidian tự bỏ dấu)
    assert "AF" in bang["RungNhi_NgoaiTru"] and "THA" in bang["TangHuyetAp_NgoaiTru"] and "CKD" in bang["BenhThanMan_CKD"]


def test_ten_goi_vao_bi_danh_trang_va_the():
    v = _v("RungNhi_NgoaiTru_20261222", ten_goi=TI.ten_goi_cua("RungNhi_NgoaiTru_20261222", {"RungNhi_NgoaiTru": ("AF", "atrial fibrillation")}))
    assert VD.bi_danh(v) == ["RungNhi_NgoaiTru", "AF", "atrial fibrillation"]
    assert TK.bi_danh(v, VD) == ["AF · thẻ khám", "atrial fibrillation · thẻ khám"]
    assert TI.doc_ten_goi("{hỏng") == TI.doc_ten_goi("[]") == TI.doc_ten_goi("{}") == {}
    assert TI.ten_trung({"A": ("rung nhĩ",), "B": ("Rung Nhi",)}) == {"rung nhi": ["A", "B"]}


# ───────────────────────────── ④ bản cũ xuống cuối ─────────────────────────────
def _khop(bo_loc: str, duong: str) -> bool:
    """Áp biểu thức như Obsidian: phần tử `/…/` là biểu thức chính quy (cú pháp dùng ở đây trùng nghĩa với `re`)."""
    assert bo_loc.startswith("/") and bo_loc.endswith("/")
    return re.search(bo_loc[1:-1].replace("\\/", "/"), duong) is not None


def test_bo_loc_khop_dung_ban_cu():
    b = TI.bo_loc_ban_cu("03 Chủ đề", ["A_B_20260901", "A_B_20261001", "C(x)+_20260101", "KhongNgay"])
    for s in ("A_B_20260901", "A_B_20261001", "C(x)+_20260101", "KhongNgay"):
        assert _khop(b, "03 Chủ đề/%s.md" % s), s
    for s in ("03 Chủ đề/A_B_20261101.md", "03 Chủ đề/KhongNgay2.md", "03 Chủ đề/XA_B_20260901.md", "Ghi chú của tôi/A_B_20260901.md",
              "00 Vấn đề lâm sàng/A_B_20260901.md", "03 Chủ đề/A_B_20260901.md.md"):
        assert not _khop(b, s), s
    assert TI.bo_loc_ban_cu("03 Chủ đề", []) == ""


def test_loai_tru_giu_muc_cua_bac_si_va_ton_trong_viec_go():
    b1, b2 = TI.bo_loc_ban_cu("03 Chủ đề", ["A_20260901"]), TI.bo_loc_ban_cu("03 Chủ đề", ["A_20260901", "B_20260901"])
    moi, co = TI.cap_nhat_loai_tru({"x": 1, "userIgnoreFilters": ["Riêng/"]}, "03 Chủ đề", b1, False)
    assert moi == {"x": 1, "userIgnoreFilters": ["Riêng/", b1]} and co
    assert TI.cap_nhat_loai_tru(moi, "03 Chủ đề", b1, True) == (None, True), "chạy lại không ghi"
    assert TI.cap_nhat_loai_tru(moi, "03 Chủ đề", b2, True)[0]["userIgnoreFilters"] == ["Riêng/", b2], "danh sách bản cũ đổi ⇒ thay đúng mục của hệ"
    assert TI.cap_nhat_loai_tru({"userIgnoreFilters": ["Riêng/"]}, "03 Chủ đề", b2, True) == (None, False), "bác sĩ đã gỡ ⇒ không thêm lại"
    assert TI.cap_nhat_loai_tru({"userIgnoreFilters": [b1]}, "03 Chủ đề", "", True)[0] == {}
    for hong in ([], {"userIgnoreFilters": "x"}, {"userIgnoreFilters": [1]}):
        with pytest.raises(ValueError):
            TI.cap_nhat_loai_tru(hong, "03 Chủ đề", b1, False)


def test_dam_bao_loai_tru_app_json_hong_khong_sua(tmp_path):
    ap = tmp_path / ".obsidian" / "app.json"
    ap.parent.mkdir()
    ap.write_text("{hỏng", encoding="utf-8")
    doi, da = X.dam_bao_loai_tru(tmp_path, TI.bo_loc_ban_cu("03 Chủ đề", ["A_20260901"]), False)
    assert doi[0].startswith("⚪") and da is False and ap.read_text(encoding="utf-8") == "{hỏng"
    ap.unlink()
    doi, da = X.dam_bao_loai_tru(tmp_path, TI.bo_loc_ban_cu("03 Chủ đề", ["A_20260901"]), False)
    assert da and json.loads(ap.read_text(encoding="utf-8"))["userIgnoreFilters"][0].startswith("/^03 Chủ đề")


# ───────────────────────────── ⑤ mẫu ghi chú ─────────────────────────────
def test_mau_khong_mang_dau_he_sinh_va_nhac_an_danh(tmp_path):
    ra = TI.tep_mau(X.khung_yaml)
    assert len(ra) == 5 and all(k.startswith(TI.THU_MUC_MAU + "/") for k in ra)
    mau = {k: t for k, t in ra.items() if not k.split("/")[1].startswith("00 ")}
    assert len(mau) == 4 and all("ebm_sinh_tu_dong" not in t and t.startswith("---\nloai: ") for t in mau.values())
    assert all("họ tên" in ra["%s/%s.md" % (TI.THU_MUC_MAU, t)] for t in ("Ca đã ẩn danh", "Câu hỏi lâm sàng", "Ba dòng sau khám"))
    assert "{{date:YYYY-MM-DD}}" in ra["%s/Thẻ ôn tập.md" % TI.THU_MUC_MAU]
    bang = X.BS.bang_cua_toi(X.THU_MUC_CUA_TOI)
    for t in mau.values():                                   # mỗi loại ghi chú có khung nhìn; thuộc tính khung nhìn lọc có trong mẫu
        assert json.loads(re.search(r"^loai: (.+)$", t, re.M)[1]) in bang
    for thuoc_tinh in ("ngay_on", "da_co_ket_cuc", "da_tra_loi"):
        assert any(re.search(r"^%s: " % thuoc_tinh, t, re.M) for t in mau.values()) and thuoc_tinh in bang


def test_thu_muc_mau_chi_dat_khi_chua_co_cau_hinh(tmp_path):
    assert X.dam_bao_thu_muc_mau(tmp_path) and json.loads((tmp_path / ".obsidian/templates.json").read_text(encoding="utf-8")) == {"folder": TI.THU_MUC_MAU}
    (tmp_path / ".obsidian/templates.json").write_text('{"folder":"Riêng"}', encoding="utf-8")
    assert X.dam_bao_thu_muc_mau(tmp_path) == [] and "Riêng" in (tmp_path / ".obsidian/templates.json").read_text(encoding="utf-8")


# ───────────────────────────── nối vào lượt sinh ─────────────────────────────
def _vault_hai_ban(tmp_path, monkeypatch):
    """Vault thật thu nhỏ: chủ đề «A» có hai bản nối tiếp; dữ liệu tổng hợp, không mạng, không đụng khoá/trạng thái máy."""
    import datetime as dt
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    monkeypatch.setattr(X, "doc_chu_ten_goi", lambda: json.dumps({"ten_goi": {"A": ["AF", "atrial fibrillation"]}}))
    goc, vault = tmp_path / "goc", tmp_path / "vault"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    for ngay in ("2026-09-01", "2026-11-20"):
        d = {"meta": {"eyebrow": "Tim mạch · thử", "question": "Câu hỏi A", "pico": {"P": "p", "I": "i", "C": "c", "O": "o"}, "updated": ngay},
             "summary": {"conclusion": "Kết luận thử", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
             "items": [{"id": "ITEM-01", "title": "Mục A", "pmid": "111", "doi": "10.1000/aaa", "design": "RCT", "gradeLevel": "mod",
                        "decision": "apply", "action": "Làm A"}]}
        (goc / "EBM-Dashboards" / ("WebDashboard_EBM_A_%s.html" % ngay.replace("-", ""))).write_text(
            "<html><script>const DATA = " + json.dumps(d, ensure_ascii=False) + ";</script></html>", encoding="utf-8")
    X.khoi_tao(vault)

    def chay(luc=dt.datetime(2026, 12, 1, 8, 0, 0)):
        a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
        a.ap_dung = a.im = True
        return X.chay(a, luc, lambda duong, goc: {"ma": 0, "loi": []})
    assert chay() == 0
    return goc, vault, chay


def test_vault_that_co_the_ten_goi_mau_va_ban_cu_xuong_cuoi(tmp_path, monkeypatch):
    import datetime as dt
    goc, vault, chay = _vault_hai_ban(tmp_path, monkeypatch)
    trang = [p.stem for p in (vault / VD.THU_MUC).glob("*.md")]
    assert len(trang) == 1 and [p.stem for p in (vault / TK.THU_MUC).glob("*.md")] == [trang[0] + TK.HAU_TO]
    chu = (vault / VD.THU_MUC / (trang[0] + ".md")).read_text(encoding="utf-8")
    assert re.search(r'^aliases: \[.*"AF", "atrial fibrillation".*\]$', chu, re.M)
    # bộ lọc: khớp đúng ghi chú bản cũ CÓ TRÊN ĐĨA; ghi chú bản hiện hành và mọi thư mục khác không bị ẩn; không tệp nào bị xoá
    loc = json.loads((vault / ".obsidian/app.json").read_text(encoding="utf-8"))["userIgnoreFilters"]
    assert len(loc) == 1
    an = [p.relative_to(vault).as_posix() for p in vault.rglob("*.md") if _khop(loc[0], p.relative_to(vault).as_posix())]
    assert an == ["%s/A_20260901.md" % X.THU_MUC_CHU_DE] and (vault / X.THU_MUC_CHU_DE / "A_20261120.md").is_file()
    # mẫu ghi chú còn nguyên cú pháp của plugin «Mẫu»; trang đầu dẫn tới bằng liên kết Markdown có đích thật; không ghi vào thư mục của bác sĩ
    assert "{{date:YYYY-MM-DD}}" in (vault / TI.THU_MUC_MAU / "Thẻ ôn tập.md").read_text(encoding="utf-8")
    dau = (vault / X.TEN_TRANG_DAU).read_text(encoding="utf-8")
    dich = re.search(r"\]\(([^)]*C%C3%A1ch[^)]*|[^)]*Cách[^)]*)\)", dau)
    assert dich and (vault / unquote(dich[1])).is_file() and "[[00 Cách dùng mẫu" not in dau
    assert not [p for p in (vault / X.THU_MUC_CUA_TOI).rglob("*") if "mẫu" in p.name.lower() or "ẩn danh" in p.name]
    # chạy lại: không tệp nào đổi; bác sĩ gỡ bộ lọc trong Cài đặt ⇒ không thêm lại
    chup = {p: p.read_bytes() for p in vault.rglob("*") if p.is_file() and p.name != X.TEN_MANIFEST}
    assert chay(dt.datetime(2026, 12, 1, 9, 0, 0)) == 0
    assert {p: p.read_bytes() for p in vault.rglob("*") if p.is_file() and p.name != X.TEN_MANIFEST} == chup
    (vault / ".obsidian/app.json").write_text("{}", encoding="utf-8")
    assert chay(dt.datetime(2026, 12, 1, 10, 0, 0)) == 0
    assert json.loads((vault / ".obsidian/app.json").read_text(encoding="utf-8")) == {}


def test_da_cu_theo_khuon_the_va_danh_sach_ten_goi(tmp_path, monkeypatch):
    import datetime as dt
    goc, vault, _ = _vault_hai_ban(tmp_path, monkeypatch)
    luc, mf_p = dt.datetime(2026, 12, 1, 9, 0, 0), vault / X.TEN_MANIFEST
    goc_mf = mf_p.read_text(encoding="utf-8")
    assert "tên gọi" not in X.da_cu(vault, goc, luc)[1] and "thẻ khám" not in X.da_cu(vault, goc, luc)[1]
    for khoa, gia_tri, chu in (("the_kham", {"phien_ban": TK.PHIEN_BAN - 1}, "thẻ khám nhanh"), ("ten_goi", "x", "tên gọi khác")):
        mf_p.write_text(json.dumps({**json.loads(goc_mf), khoa: gia_tri}, ensure_ascii=False), encoding="utf-8")
        cu, vi_sao = X.da_cu(vault, goc, luc)
        assert cu is True and chu in vi_sao, (khoa, vi_sao)


def test_da_cu_khi_lop_the_hoac_ten_goi_doi_va_khong_de_ma_cu_ghi_de():
    assert "thẻ khám" in X.khuon_moi_hon({"phien_ban_khuon": X.PHIEN_BAN_KHUON, "the_kham": {"phien_ban": TK.PHIEN_BAN + 1}})
    assert X.khuon_moi_hon({"phien_ban_khuon": X.PHIEN_BAN_KHUON, "the_kham": {"phien_ban": TK.PHIEN_BAN}}) == ""
