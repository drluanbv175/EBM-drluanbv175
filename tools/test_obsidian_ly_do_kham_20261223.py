"""Lối vào theo lý do khám trong vault Obsidian (23/12/2026).

Chốt:
① dấu hiệu nguy hiểm chỉ lấy ở khối có nguồn và không còn chờ bác sĩ chuẩn y; thiếu thì trang nói là chưa có, và nhắc «chưa có danh sách không có
  nghĩa là không có dấu hiệu nguy hiểm»;
② mọi liên kết trúng một ghi chú có thật; hồ sơ đã rời vault thì không để lại liên kết gãy;
③ vấn đề đã có hồ sơ thì tự rời danh sách «chưa có», vấn đề chưa có thì phải hiện ra ở cả trang lý do khám lẫn trang danh sách;
④ dữ liệu nối thật khớp ngân hàng cờ đỏ thật, không khoá trùng, không mã treo;
⑤ nối vào lượt sinh: mọi liên kết trúng tệp, trang đầu dẫn tới, dữ liệu đổi thì lượt nền tự dựng lại, dữ liệu hỏng thì không gỡ trang cũ;
⑥ mẫu ghi chú dùng chung `loai` với «Câu hỏi lâm sàng» và không mang dấu «hệ sinh».
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import posixpath
import re
import sys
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


X = _nap("xuat_obsidian_ly_do_kham_dut", "xuat_obsidian.py")
LK, VD = X.LK, X.VD
THAT, NGAN_HANG, VAN_TAY = X.doc_ly_do_kham()

DL = {"ly_do": [
    {"ma": "sot", "ten": "Sốt", "ten_khac": ["fever"], "co_do": "sot", "muc_chung": "muỗi",
     "van_de": [{"nghi": "Dengue", "khoa": "Dengue"}, {"nghi": "Lao", "khoa": "Lao"}], "chua_co": ["sot-mo"]},
    {"ma": "ngat", "ten": "Hồi hộp, ngất", "co_do": "", "van_de": [], "chua_co": ["ngat", "sot-mo"]}],
    "chua_co": [{"ma": "sot-mo", "ten": "Sốt mò", "nhan_ra": ["SotMo"], "chuyen_khoa": "Truyền nhiễm", "dot": "Ưu tiên 1"},
                {"ma": "ngat", "ten": "Ngất", "nhan_ra": ["Ngat"], "chuyen_khoa": "Tim mạch", "dot": "Đang làm"}]}
KHOI = {"tieu_chi": [{"mo_ta": "Thở nhanh"}, {"mo_ta": "Tụt huyết áp"}], "muc_dich": "Nhận ra nhiễm khuẩn nặng (vòng 4 — bình duyệt đối kháng).",
        "nguon": {"ten": "Nguồn A", "pmid": "123"}, "gioi_han_nguyen_van_cua_nguon": "Chỉ ở bệnh viện."}


def _nh(**kw):
    return {"hoi_chung": {"sot": {"trang_thai": "co-nguon", "co_do_cho_bac_si": {**KHOI, **kw}}}}


def _v(slug, muc=()):
    return VD.VanDe(slug=slug, cau_hoi=slug, cap_nhat="2026-12-01", muc=tuple(muc))


def _tep(slugs=("Dengue_20261201",), dl=DL, nh=None, the=None, muc=()):
    vd = [_v(s) for s in slugs] + ([_v(LK.KHOA_CHUNG + "_20261201", muc)] if muc else [])
    ten = {v.slug: "Trang " + v.slug for v in vd}
    return LK.tep(dl, vd, ten, {s: "Thẻ " + s for s in (slugs if the is None else the)}, _nh() if nh is None else nh, VD, X.khung_yaml, "01 Chỉ mục", 9)


SOT, NGAT = "00 Lý do khám/Lý do khám · Sốt.md", "00 Lý do khám/Lý do khám · Hồi hộp, ngất.md"
TONG, CHUA = "00 Lý do khám/00 Tìm theo lý do khám.md", "01 Chỉ mục/Vấn đề chưa có hồ sơ.md"


# ───────────────────────────── ① dấu hiệu nguy hiểm ─────────────────────────────
def test_khoi_co_nguon_ra_du_y_kem_nguon_va_gioi_han_khong_kem_ghi_chu_noi_bo():
    t = _tep()[SOT]
    assert "1. Thở nhanh\n2. Tụt huyết áp" in t and "Chỉ ở bệnh viện." in t
    assert "[PMID 123](https://pubmed.ncbi.nlm.nih.gov/123/)" in t
    assert "Nhận ra nhiễm khuẩn nặng." in t and "vòng 4" not in t
    assert t.index("Dấu hiệu nguy hiểm") < t.index("Nghĩ tới bệnh nào")


@pytest.mark.parametrize("nh", [_nh(de_xuat="[ĐỀ XUẤT]"), _nh(tieu_chi=[]), {}, {"hoi_chung": {"sot": {"trang_thai": "chua-co-nguon", "co_do_cho_bac_si": KHOI}}}])
def test_khoi_con_cho_chuan_y_hoac_thieu_nguon_thi_noi_chua_co_khong_muon_chu(nh):
    kq = _tep(nh=nh)
    assert "Thở nhanh" not in kq[SOT] and "Chưa có danh sách riêng" in kq[SOT]
    assert "không có nghĩa là không có dấu hiệu nguy hiểm" in re.sub(r"\s+", " ", kq[SOT])
    assert "Sốt]] | 1 | chưa có |" in kq[TONG]


def test_ly_do_kham_khong_khai_khoi_co_do_thi_khong_lay_cua_ly_do_khac():
    assert "Thở nhanh" not in _tep()[NGAT] and "Chưa có danh sách riêng" in _tep()[NGAT]


# ───────────────────────────── ② liên kết ─────────────────────────────
def test_ho_so_da_roi_vault_khong_de_lai_lien_ket_gay():
    t = _tep()[SOT]
    assert "[[Thẻ Dengue_20261201\\|thẻ khám]]" in t and "[[Trang Dengue_20261201\\|trang đầy đủ]]" in t and "01/12/2026" in t
    assert "| Lao |" not in t


def test_moi_lien_ket_noi_bo_trung_mot_ghi_chu_co_that():
    kq = _tep(slugs=("Dengue_20261201", "Lao_20261101"), the=("Dengue_20261201",))
    co = {p.rsplit("/", 1)[1][:-3] for p in kq} | {"00 Bắt đầu", "Trang Dengue_20261201", "Trang Lao_20261101", "Thẻ Dengue_20261201"}
    lk = {m.split("#")[0] for t in kq.values() for m in re.findall(r"\[\[([^\]|\\]+)", t)}
    assert lk <= co, lk - co
    assert "| Lao | — | [[Trang Lao_20261101" in kq[SOT]


def test_muc_cua_bang_chung_noi_theo_tieu_de_kem_quyet_dinh_va_muc_chac_chan():
    m = [VD.Muc(idx=1, tieu_de="Bệnh do muỗi truyền", dec="consider", grade="low", ma="ITEM-01"),
         VD.Muc(idx=3, tieu_de="Muỗi vằn", dec="consider", grade="na", ma="ITEM-03"),
         VD.Muc(idx=2, tieu_de="Đau lưng", dec="apply", grade="mod", ma="ITEM-02")]
    t = _tep(muc=m)[SOT]
    assert "Bệnh do muỗi truyền. *%s; mức chắc chắn: %s.*" % (VD.DEC["consider"], VD.GRADE["low"].lower()) in t and "Đau lưng" not in t
    assert "#" + VD.tieu_de_the(m[0]) + "|" in t and "mức chắc chắn: không phân hạng theo GRADE.*" in t
    assert "Hỏi, khám" not in _tep(muc=m)[NGAT]


# ───────────────────────────── ③ vấn đề chưa có hồ sơ ─────────────────────────────
def test_van_de_chua_co_hien_o_ca_hai_trang_va_roi_danh_sach_khi_co_ho_so():
    truoc, sau = _tep(), _tep(slugs=("Dengue_20261201", "SotMo_NgoaiTru_20261224"))
    assert "- Sốt mò (ưu tiên 1)" in truoc[SOT] and "Sốt mò" in truoc[CHUA] and "so_van_de: 2" in truoc[CHUA]
    assert "Sốt mò" not in sau[SOT] and "Sốt mò" not in sau[CHUA] and "so_van_de: 1" in sau[CHUA]


def test_thu_tu_dot_va_ly_do_kham_lien_quan():
    t = _tep()[CHUA]
    assert t.index("## Đang làm (1)") < t.index("## Ưu tiên 1 (1)")
    assert "| Sốt mò | Truyền nhiễm | [[Lý do khám · Sốt\\|Sốt]], [[Lý do khám · Hồi hộp, ngất\\|Hồi hộp, ngất]] |" in t


def test_khoa_la_bat_khoa_khong_co_trong_vault_va_ma_treo():
    dl = json.loads(json.dumps(DL))
    dl["ly_do"][0]["chua_co"].append("ma-treo")
    assert LK.khoa_la(DL, ["Dengue", "Lao"]) == [] and LK.khoa_la(dl, ["Dengue"]) == ["Lao", "ma-treo"]


@pytest.mark.parametrize("hong", ["{", "[]", '{"ly_do": []}', '{"ly_do": [{"ma": "a", "ten": "A", "van_de": [{"nghi": "x"}]}], "chua_co": []}',
                                  '{"ly_do": [{"ma": "a", "ten": "A", "van_de": [], "muc_chung": "("}], "chua_co": []}',
                                  '{"ly_do": [], "chua_co": [{"ma": "a", "ten": "A", "nhan_ra": ["A"], "dot": "Lúc nào đó"}]}'])
def test_du_lieu_hong_thi_tat_lop_khong_nem_loi(hong):
    assert LK.doc_du_lieu(hong) is None


# ───────────────────────────── ④ dữ liệu thật ─────────────────────────────
def test_du_lieu_that_hop_le_va_khop_ngan_hang_co_do():
    assert THAT is not None and len(THAT["ly_do"]) >= 30
    ma = [r["ma"] for r in THAT["ly_do"]]
    assert len(ma) == len(set(ma)) and len({LK.ten_trang(r) for r in THAT["ly_do"]}) == len(ma)
    khai = {r["co_do"] for r in THAT["ly_do"] if r.get("co_do")}
    assert khai <= set(NGAN_HANG["hoi_chung"])
    assert not {k for k in khai if LK.co_do_duyet(NGAN_HANG, k) is None}, "khai khối cờ đỏ mà khối chưa dùng được"
    dung_duoc = {k for k in NGAN_HANG["hoi_chung"] if LK.co_do_duyet(NGAN_HANG, k)}
    assert dung_duoc <= khai, "ngân hàng có khối dùng được mà không lý do khám nào dẫn tới: %s" % (dung_duoc - khai)


def test_du_lieu_that_khong_ma_treo_khong_trung_khoa_trong_mot_ly_do():
    chua = [c["ma"] for c in THAT["chua_co"]]
    assert len(chua) == len(set(chua))
    for r in THAT["ly_do"]:
        khoa = [v["khoa"] for v in r["van_de"]]
        assert len(khoa) == len(set(khoa)), r["ten"]
        assert not any(re.search(r"\d{8}$", k) for k in khoa), "khoá phải bỏ ngày, nếu không bản nối tiếp sẽ rơi khỏi trang"
        assert set(r.get("chua_co") or ()) <= set(chua), r["ten"]


def test_du_lieu_that_moi_trang_co_viec_de_lam():
    khoa = {v["khoa"] for r in THAT["ly_do"] for v in r["van_de"]}
    kq = _tep(slugs=tuple(k + "_20261201" for k in khoa), dl=THAT, nh=NGAN_HANG)
    assert len(kq) == len(THAT["ly_do"]) + 2
    for r in THAT["ly_do"]:
        t = kq["00 Lý do khám/%s.md" % LK.ten_trang(r)]
        assert "Cần bác sĩ kiểm chứng" in t and "trang đầy đủ" in t, r["ten"]


# ───────────────────────────── ⑥ mẫu ─────────────────────────────
def test_mau_ba_dong_hien_o_bang_cau_hoi_va_khong_mang_dau_he_sinh():
    kq = X.TI.tep_mau(X.khung_yaml)
    m = kq["%s/Ba dòng sau khám.md" % X.TI.THU_MUC_MAU]
    assert 'loai: "cau-hoi-lam-sang"' in m and "da_tra_loi: false" in m and "ebm_sinh_tu_dong" not in m
    assert X.TI.LUU_Y_AN_DANH in m
    assert [d[:2] for d in m.splitlines() if re.match(r"\d\. ", d)] == ["1.", "2.", "3."]
    hd = kq["%s/00 Cách dùng mẫu.md" % X.TI.THU_MUC_MAU]
    ten = {Path(k).stem for k in kq} - {"00 Cách dùng mẫu"}
    assert len(ten) == 4 and "Bốn mẫu" in hd and all("| [[%s]] |" % t in hd for t in ten)


# ───────────────────────────── ⑤ nối vào lượt sinh ─────────────────────────────
def _ban(khoa, ldk):
    ds = [X.ChuDe(slug="%s_20261201" % k, tep="%s_20261201.html" % k, sha="s", data={
        "meta": {"question": "Bệnh số %d ở người lớn: tiếp cận" % i, "updated": "2026-12-01"},
        "summary": {"conclusion": "Kết luận", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
        "items": [{"id": "ITEM-01", "title": "Mục", "pmid": str(900 + i), "decision": "apply", "design": "RCT", "effectText": "NNT 10",
                   "gradeLevel": "mod", "source": "Nguồn", "action": "Làm X"}]}) for i, k in enumerate(khoa)]
    return X.dung_ban_sao(ds, [], X.NguonRut(), dt.date(2026, 12, 23), ly_do_kham=ldk)


def test_luot_sinh_co_trang_ly_do_kham_lien_ket_markdown_trung_tep_va_trang_dau_dan_toi():
    r = next(r for r in THAT["ly_do"] if r["ma"] == "sot")
    a = _ban([v["khoa"] for v in r["van_de"]][:3], X.doc_ly_do_kham())
    lop = [k for k in a if k.startswith(X.LK.tien_to(X.THU_MUC_CHI_MUC))]
    assert len(lop) == len(THAT["ly_do"]) + 2
    hong = []
    for rel in lop:
        assert "[[" not in a[rel], rel
        for d in re.findall(r"\]\((?!https?:)([^)#]+)", a[rel]):
            # khoá của `a` là đường dẫn kiểu POSIX; `str(Path)` trên Windows ra dấu gạch ngược nên so bằng posixpath
            if posixpath.normpath(posixpath.join(posixpath.dirname(rel), unquote(d))) not in a:
                hong.append((rel, d))
    assert not hong
    sot = a["%s/%s.md" % (LK.THU_MUC, LK.ten_trang(r))]
    assert sot.count("[thẻ khám](") == 3 and sot.count("[trang đầy đủ](") == 3
    dau = a[X.TEN_TRANG_DAU]
    assert "Người bệnh có một triệu chứng, chưa rõ bệnh gì" in dau and "Vấn đề nào hệ chưa có hồ sơ" in dau
    assert dau.index("Người bệnh có một triệu chứng") < dau.index("Có một người bệnh với vấn đề X")


def test_khong_co_du_lieu_noi_thi_khong_trang_khong_dong_dan():
    a = _ban(["Dengue"], None)
    assert not [k for k in a if "ý do khám" in k or "chưa có hồ sơ" in k] and "lý do khám" not in a[X.TEN_TRANG_DAU]


def test_ten_trang_khong_bi_onedrive_nham_voi_nhau():
    assert X.TTO.cap_de_nham(sorted(LK.ten_co_dinh(THAT))) == []


def test_da_cu_khi_du_lieu_noi_hoac_khuon_doi_va_ma_cu_khong_ghi_de(monkeypatch, tmp_path):
    dau = X.dau_ly_do_kham(X.doc_ly_do_kham())
    assert dau == {"phien_ban": LK.PHIEN_BAN, "van_tay": VAN_TAY}
    assert "khuôn trang lý do khám" in X.khuon_moi_hon({"ly_do_kham": {"phien_ban": LK.PHIEN_BAN + 1}})
    assert X.khuon_moi_hon({"ly_do_kham": dau}) == ""
    moi = tmp_path / "ly-do-kham.json"
    moi.write_text(X.TEP_LY_DO_KHAM.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(X, "TEP_LY_DO_KHAM", moi)
    assert X.dau_ly_do_kham(X.doc_ly_do_kham())["van_tay"] != VAN_TAY


def test_vault_that_tu_dung_lai_khi_du_lieu_doi_va_khong_go_trang_khi_du_lieu_hong(tmp_path, monkeypatch, capsys):
    h = _nap("the_kham_dung_chung_ly_do", "test_obsidian_the_kham_20261223.py")
    x = h.X
    goc, vault, chay = h._vault_hai_ban(tmp_path, monkeypatch)
    thu_muc, luc = vault / LK.THU_MUC, dt.datetime(2026, 12, 1, 9, 0, 0)
    truoc = {p.name: p.read_bytes() for p in thu_muc.glob("*.md")}
    assert len(truoc) == len(THAT["ly_do"]) + 1 and (vault / x.THU_MUC_CHI_MUC / (LK.TEN_CHUA_CO + ".md")).is_file()
    assert "lý do khám" not in x.da_cu(vault, goc, luc)[1]
    # dữ liệu nối đổi ⇒ lượt nền tự dựng lại
    moi = tmp_path / "ly-do-kham.json"
    dl = json.loads(json.dumps(THAT))
    dl["ly_do"][0]["ten_khac"].append("nóng người")
    moi.write_text(json.dumps(dl, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(x, "TEP_LY_DO_KHAM", moi)
    cu, vi_sao = x.da_cu(vault, goc, luc)
    assert cu is True and "lý do khám" in vi_sao
    assert chay(luc) == 0 and "lý do khám" not in x.da_cu(vault, goc, luc)[1]
    assert "nóng người" in (thu_muc / (LK.ten_trang(dl["ly_do"][0]) + ".md")).read_text(encoding="utf-8")
    # dữ liệu nối hỏng ⇒ không ghi gì, trang cũ còn nguyên, nói ra lý do
    moi.write_text("{", encoding="utf-8")
    capsys.readouterr()
    assert chay(dt.datetime(2026, 12, 1, 10, 0, 0)) == 3 and "KHÔNG ghi" in capsys.readouterr().err
    assert {p.name for p in thu_muc.glob("*.md")} == set(truoc)


@pytest.mark.parametrize("ten,chu", [("TEP_LY_DO_KHAM", "{"), ("TEP_NGAN_HANG_CO_DO", "{}"), ("TEP_NGAN_HANG_CO_DO", None)])
def test_mot_trong_hai_tep_hong_thi_khong_dung_trang(monkeypatch, tmp_path, ten, chu):
    p = tmp_path / "x.json"
    if chu is not None:
        p.write_text(chu, encoding="utf-8")
    monkeypatch.setattr(X, ten, p)
    assert X.doc_ly_do_kham() is None and X.dau_ly_do_kham(None) is None
