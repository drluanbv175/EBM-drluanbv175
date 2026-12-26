# -*- coding: utf-8 -*-
"""Chẩn đoán hình ảnh phải NHÌN THẤY ở mọi nơi bác sĩ mở (26/12/2026, BH213).

Bác sĩ 26/12/2026, nguyên văn: «Vấn đề chẩn đoán hình ảnh cho thực hành lâm sàng chưa thấy cập nhật động bộ vào hệ thống,Obsidian và Endnote,chưa có
sự kết nối liền mạch với các vấn đề ,các chuyên khoa;Các tác vụ cập nhật đã bổ sung đồng bộ chưa rõ sao». Hôm đó sổ độ phủ báo đủ 142/142 vì chỉ đo dữ
liệu đã nối; trang đầu, trang chuyên khoa, thẻ khám, trang lý do khám, nhóm EndNote và mặt tiền không chỗ nào nói «hình ảnh». Khoá ở đây:
  1. Mọi bảng hình ảnh mang tên mở đầu «Chẩn đoán hình ảnh — »; khai hỏng thì lượt ghi kêu.
  2. Obsidian có trang chung, và đi được từ trang đầu, trang vấn đề, trang chuyên khoa tới ảnh, rồi quay lại.
  3. Nhóm EndNote của hình ảnh nhận cả thẻ chuyên khoa lẫn thẻ «Chẩn đoán hình ảnh»; mặt tiền có mục riêng, chỉ hiện bản mới nhất.
  4. Sổ độ phủ đo lối vào ở từng nơi; không đo được thì không nói là đủ, cũng không nói là thiếu.
  5. Ba tác vụ định kỳ đều có phần hình ảnh; thiếu ở một tác vụ thì phép kiểm đỏ.
Ngoại tuyến, mọi tệp ở thư mục tạm, không PII. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import posixpath
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: Path):
    sp = importlib.util.spec_from_file_location(ten, tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


B = _nap("_t_ha_goc", REPO / "tools" / "test_obsidian_hinh_anh_20261225.py")
G, X, HA, SD = B.G, B.X, B.HA, B.SD
moi_truong = G.moi_truong
C = _nap("_t_ck_ha", REPO / "tools" / "test_obsidian_chuyen_khoa_20261205.py")
BA = _nap("_t_ba_ha", REPO / "tools" / "build_antifacts.py")
GT = _nap("_t_gt_ha", REPO / "tools" / "gan_tag_endnote.py")
NE = _nap("_t_ne_ha", REPO / "tools" / "nap_endnote_chu_de.py")
NH = _nap("_t_nh_ha", REPO / "tools" / "noi_hinh_anh_endnote.py")
KN = _nap("_t_kn_ha", REPO / "tools" / "kiem_thong_nhat_nhip_chung_cu.py")
TEN = "Chẩn đoán hình ảnh — hô hấp"
BANG = {"HinhAnh_HoHap": {"ten": TEN, "khi": "Ho, khó thở", "ten_khac": ["X-quang ngực"]}}
KHAI = {"bang": BANG, "noi": {"TacMach": ["HinhAnh_HoHap#ITEM-01"]}, "khong_can": {"LoAu": "chẩn đoán bằng hỏi bệnh và thang đo"}}


# ───────────────────────────── tên bảng ─────────────────────────────
def test_khai_that_phu_het_va_dung_tien_to():
    chu = (REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8")
    bang = HA.doc_bang(chu)
    dung = {b for ds in HA.doc_noi(chu).values() for b, _ in ds}
    assert dung <= set(bang), "bảng đang nối mà chưa khai tên: %s" % sorted(dung - set(bang))
    assert len(bang) == 18 and all(HA.la_bang(k) for k in bang)
    assert HA.TIEN_TO_TEN == GT.TAG_HINH_ANH + " — "


@pytest.mark.parametrize("sua", [{"ten": "Người lớn khám ngoại trú vì ho kéo dài trên tám tuần"}, {"ten": "Chẩn đoán hình ảnh — "}, {"khi": ""}])
def test_khai_hong_thi_keu(sua):
    with pytest.raises(ValueError):
        HA.doc_bang(json.dumps({"bang": {"HinhAnh_HoHap": {**BANG["HinhAnh_HoHap"], **sua}}}))


def test_hai_bang_trung_ten_thi_keu():
    with pytest.raises(ValueError):
        HA.doc_bang(json.dumps({"bang": {"HinhAnh_A": BANG["HinhAnh_HoHap"], "HinhAnh_B": BANG["HinhAnh_HoHap"]}}))


# ───────────────────────────── Obsidian ─────────────────────────────
@pytest.fixture()
def trang(tmp_path, monkeypatch) -> dict[str, str]:
    monkeypatch.setattr(X, "TEP_HINH_ANH", tmp_path / "noi.json")
    (tmp_path / "noi.json").write_text(json.dumps(KHAI), encoding="utf-8")
    goc = G.tao_goc(tmp_path, {k.replace("EBM_HinhAnh_", "EBM_HinhAnh_HoHap_"): v for k, v in B._dash().items()})
    B._kho_anh(goc)
    v = tmp_path / "vault"
    X.khoi_tao(v)
    assert X.chay(G.args(v, goc, ap_dung=True, im=True), G.BAY_GIO, G.cong_ok) == 0
    return {p.relative_to(v).as_posix(): p.read_text(encoding="utf-8") for p in v.rglob("*.md")}


def _co(trang: dict, *chua: str) -> str:
    ds = [k for k, t in trang.items() if k.startswith(X.VD.THU_MUC) and all(c in t for c in chua)]
    assert len(ds) == 1, ds
    return ds[0]


def test_trang_chung_di_tu_trang_dau_va_ve_lai(trang):
    chung = trang[X.DUONG_HINH_ANH]
    assert X.DUONG_HINH_ANH in _dich(trang["00 Bắt đầu.md"], "") and "00 Bắt đầu.md" in _dich(chung, "06 Hình ảnh")
    muon = trang["00 Bắt đầu.md"].split("## Muốn làm gì", 1)[1].split("\n## ", 1)[0]
    assert any("chụp" in d and "Chẩn%20đoán%20hình%20ảnh.md" in d for d in muon.splitlines()), "phần «Muốn làm gì» phải có đường tới hình ảnh"
    thu_tu = [chung.index("## " + x) for x in ("Đang ở bước nào", "Theo triệu chứng", "Theo bệnh đã biết", "Mọi tình huống trong từng bảng",
                                               "Vấn đề không cần hình ảnh, và vì sao")]
    assert thu_tu == sorted(thu_tu)
    assert "Ho, khó thở → [%s](" % TEN in chung


def test_trang_bang_mang_ten_hinh_anh(trang):
    assert "%s/%s.md" % (X.VD.THU_MUC, TEN) in trang


def _lien_ket(van: str, thu_muc: str) -> list[tuple[str, str]]:
    """(tệp đích, mục đích) của mọi liên kết trong trang, tính từ thư mục của trang đó."""
    ra = []
    for d in re.findall(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)", van):
        tep, _, neo = unquote(d).partition("#")
        ra.append((posixpath.normpath(posixpath.join(thu_muc, tep)) if tep else "", neo))
    return ra


def _dich(van: str, thu_muc: str) -> set[str]:
    return {t for t, _ in _lien_ket(van, thu_muc)}


def test_moi_lien_ket_o_trang_chung_deu_co_dich(trang):
    chung = trang[X.DUONG_HINH_ANH]
    ds = _lien_ket(chung, HA.THU_MUC)
    assert len(ds) >= 6 and "[[" not in chung
    for dich, neo in ds:
        van = trang[dich] if dich else chung                  # đích vắng ⇒ KeyError nêu đúng tên trang
        tieu_de = {re.sub(r"[^\w]+", " ", d).strip() for d in re.findall(r"^#+ (.+)$", van, re.M)}
        assert not neo or re.sub(r"[^\w]+", " ", neo).strip() in tieu_de, (dich, neo)


def test_van_de_co_hinh_va_khong_can_deu_noi_ro_o_dau_trang(trang):
    co, khong = trang[_co(trang, "# Tắc mạch phổi", "## " + HA.TIEU_DE_VAN_DE)], trang[_co(trang, "chẩn đoán bằng hỏi bệnh và thang đo")]
    dau = co.split("\n## ", 1)[0]
    assert "**Hình ảnh:** 1 tình huống có ảnh thật" in dau and ("", HA.TIEU_DE_VAN_DE) in _lien_ket(dau, X.VD.THU_MUC)
    assert X.DUONG_HINH_ANH in _dich(co, X.VD.THU_MUC) and "%s/%s.md" % (X.VD.THU_MUC, TEN) in _dich(co, X.VD.THU_MUC)
    assert "**Hình ảnh:** không cần" in khong.split("\n## ", 1)[0] and "## " + HA.TIEU_DE_VAN_DE not in khong


def test_trang_dau_va_the_kham_co_loi_tat_toi_hinh(trang):
    mo = [d for d in trang["00 Bắt đầu.md"].splitlines() if d.startswith("- [Tắc mạch phổi]")]
    assert len(mo) == 1 and "[hình ảnh](" in mo[0]
    the = next(t for k, t in trang.items() if k.startswith("00 Thẻ khám nhanh/Tắc mạch phổi"))
    assert "[Xem hình ảnh](" in the.split("\n## ", 1)[0] and "%s/%s.md" % (X.VD.THU_MUC, TEN) in _dich(the, "00 Thẻ khám nhanh")


# ───────────────────────────── trang lý do khám và trang chuyên khoa ─────────────────────────────
def _vd(slug, *hinh, **k):
    return X.VD.VanDe(slug=slug, cau_hoi=slug, cap_nhat="2026-12-01", muc=(), hinh=tuple((t, None) for t in hinh), **k)


def _ly_do_kham(ds) -> str:
    dl = {"ly_do": [{"ma": "lung", "ten": "Đau lưng", "co_do": "", "van_de": [{"nghi": v.slug, "khoa": v.slug.rsplit("_", 1)[0]}
                                                                         for v in ds], "chua_co": []}], "chua_co": []}
    ra = X.LK.tep(dl, ds, {v.slug: "Trang " + v.slug for v in ds}, {}, {"hoi_chung": {}}, X.VD, X.khung_yaml, "01 Chỉ mục", 9)
    return next(t for k, t in ra.items() if "Đau lưng" in k)


def test_ly_do_kham_goi_bang_lien_quan_khong_liet_ke_het():
    khop = _vd("HinhAnh_Khop_20261226")
    ds = [_vd("Lung_20261201", "Trang HinhAnh_Khop_20261226", "Bảng phiếu"), _vd("Xuong_20261201", "Bảng phiếu", "Bảng não"),
          _vd("Than_20261201", "Bảng thận"), _vd("CanCo_20261201", hinh_khong="chẩn đoán bằng khám"), _vd("Khac_20261201"), khop]
    t = _ly_do_kham(ds)
    dong = {d.split("|")[1].strip(): d for d in t.splitlines() if d.startswith("| ") and "20261201" in d or "HinhAnh_Khop" in d and d.startswith("| ")}
    assert "2 hình" in dong["Lung_20261201"] and "không cần" in dong["CanCo_20261201"] and "| — |" in dong["Khac_20261201"]
    assert "chính là trang này" in dong["HinhAnh_Khop_20261226"]
    chup = next(d for d in t.splitlines() if d.startswith("**Khi nào chụp"))
    assert chup.index("HinhAnh_Khop") < chup.index("Bảng phiếu") and "Bảng não" not in chup and "Bảng thận" not in chup, chup
    assert HA.TEN_TRANG in chup
    nhieu = [_vd("A%d_20261201" % i, "B1", "B2", "B3", "B4", "B5") for i in range(2)]
    chup = next(d for d in _ly_do_kham(nhieu).splitlines() if d.startswith("**Khi nào chụp"))
    assert re.findall(r"\[\[(B\d)\]\]", chup) == ["B1", "B2", "B3"]


def test_trang_chuyen_khoa_noi_hai_chieu_voi_hinh_anh():
    hinh = {"SuyTim_20261201": (("CKD_20261201", "ITEM-02", "Siêu âm tim khi nghi suy tim"),)}      # CKD đóng vai bảng hình ảnh
    kts = C.KT.gom_khoang_trong(C.CHU_DE, {}, None)
    mh = C.CK.dung_mo_hinh(C._cay(), C._phieu(), C.CHU_DE, kts, C.K2S, C.KT, hinh=hinh)
    xuoi, nguoc = "\n".join(C.CK.dong_hinh(C._nhom(mh, 1), mh)), "\n".join(C.CK.dong_hinh(C._nhom(mh, 3), mh))
    assert "Hình ảnh giúp quyết định (1)" in xuoi and "[[CKD_20261201#^item-02|Siêu âm tim khi nghi suy tim]]" in xuoi
    assert "Dùng cho các vấn đề (1)" in nguoc and "[[SuyTim_20261201]]" in nguoc
    tim = next(c for c in mh["chuyen_khoa"] if c["ten"] == "Tim mạch")
    dau = "\n".join(C.CK.dong_hinh_ck(tim, mh))
    assert "[[CKD_20261201]]" in dau and ". 1/2 vấn đề có hình" in dau and "[[%s]]" % HA.TEN_TRANG in dau
    khong = C.CK.dung_mo_hinh(C._cay(), C._phieu(), C.CHU_DE, kts, C.K2S, C.KT)
    assert C.CK.dong_hinh(C._nhom(khong, 1), khong) == [] and C.CK.dong_hinh_ck(khong["chuyen_khoa"][0], khong) == []


# ───────────────────────────── thẻ EndNote và mặt tiền ─────────────────────────────
def test_nhom_hinh_anh_nhan_hai_the():
    ck = lambda q: "Hô hấp"  # noqa: E731
    assert GT.tag_cua_nhom(292, "EBM · " + TEN, {}, ck, "Hô hấp") == ["Hô hấp", GT.TAG_HINH_ANH]
    assert GT.tag_cua_nhom(292, "EBM · " + TEN, {}, ck) == ["Hô hấp", GT.TAG_HINH_ANH]
    assert GT.tag_cua_nhom(1, "EBM · Hen phế quản", {}, ck, "Hô hấp") == ["Hô hấp"]
    assert GT.tag_cua_nhom(2, "EBM · Câu hỏi có nhắc chẩn đoán hình ảnh", {}, ck, "Hô hấp") == ["Hô hấp"]


def test_nhom_moi_cua_bang_hinh_anh_lay_ten_khai_san(tmp_path):
    khai = json.loads((REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8"))["bang"]
    assert NE.ten_nhom_hinh_anh("EBM_VanDeCuThe_HinhAnh_HoHap_NgoaiTru") == "EBM · " + khai["HinhAnh_HoHap_NgoaiTru"]["ten"]
    for khoa, tien_to in (("EBM_VanDeCuThe_COPD", "EBM · "), ("EBM_VanDeCuThe_HinhAnh_ChuaKhai", "EBM · "), ("EBM_VanDeCuThe_HinhAnh_HoHap_NgoaiTru", "TT · ")):
        assert NE.ten_nhom_hinh_anh(khoa, tien_to) is None
    assert NE.ten_nhom_hinh_anh("EBM_VanDeCuThe_HinhAnh_HoHap_NgoaiTru", tep=tmp_path / "vang.json") is None


def test_mat_tien_co_muc_rieng_va_chi_ban_moi_nhat(tmp_path, monkeypatch):
    for t in ("WebDashboard_EBM_VanDeCuThe_HinhAnh_HoHap_NgoaiTru_20261225.html", "WebDashboard_EBM_VanDeCuThe_HinhAnh_HoHap_NgoaiTru_20261226.html",
              "WebDashboard_EBM_VanDeCuThe_COPD_20261225.html"):
        (tmp_path / t).write_text("x", encoding="utf-8")
    monkeypatch.setattr(BA, "DASH_DIR", tmp_path)
    monkeypatch.setattr(BA, "LIBRARY_JSON", tmp_path / "khong-co.json")
    ds = {u["file"].split("/")[-1]: u for u in BA.load_updates()}
    assert sorted(ds) == ["WebDashboard_EBM_VanDeCuThe_COPD_20261225.html", "WebDashboard_EBM_VanDeCuThe_HinhAnh_HoHap_NgoaiTru_20261226.html"]
    h = ds["WebDashboard_EBM_VanDeCuThe_HinhAnh_HoHap_NgoaiTru_20261226.html"]
    assert (h["specialty"], h["title"]) == ("Chẩn đoán hình ảnh", TEN)
    assert "Chẩn đoán hình ảnh" in BA.SPEC_NAMES and ds["WebDashboard_EBM_VanDeCuThe_COPD_20261225.html"]["specialty"] == "Hô hấp"


# ───────────────────────────── phép đo «bác sĩ mở được ở đâu» ─────────────────────────────
TEP = "WebDashboard_EBM_VanDeCuThe_HinhAnh_HoHap_20261226.html"
CHUNG, TM = X.DUONG_HINH_ANH, X.VD.THU_MUC
DU = {"manifest": {"tep": {CHUNG: {}, "%s/%s.md" % (TM, TEN): {}}},
      "cay": {"do_duoc": True, "chuyen_khoa": [{"ten": "Hô hấp", "nhom": ["u1"]}], "nhom": [{"uuid": "u1", "ten": "EBM · " + TEN}]}, "mat_tien": "… %s …" % TEP,
      "benh": {"cap": {}, "nhom_vang": [], "bai_vang": []}}


def _do(bang=BANG, hh=None, **k):
    d = {**DU, **k}
    return SD.hinh_anh_ba_noi(bang, hh or {"HinhAnh_HoHap": TEP}, d["manifest"], d["cay"], d["mat_tien"], CHUNG, TM, d["benh"])


def _dong(h: dict) -> str:
    v = {"khoa": "EBM_VanDeCuThe_HinhAnh_HoHap", "truc": {t: {"tt": "du"} for t in ("hinh_anh", "giam_sat", "quet")}}
    dem = {"du": 143, "khong_ap": 92, "thieu": 0, "khong_do": 0}
    return "\n".join(SD.dong_hinh_anh({"hinh_anh_ba_noi": h, "tong_hop": {"dem": {"hinh_anh": dem}}, "van_de": [v], "cua_so_ngay": 35}))


def test_du_ca_ba_noi():
    chu = _dong(_do())
    assert chu.startswith(SD.TIEU_DE_HINH) and chu.count("✓ đủ lối vào") == 4 and "✗" not in chu
    assert "1 bảng hình ảnh · 142 vấn đề có ảnh thật" in chu and "1/1 đã quét đạt trong 35 ngày" in chu


@pytest.mark.parametrize("doi, noi", [
    ({"manifest": {"tep": {"%s/%s.md" % (TM, TEN): {}}}}, "Obsidian"),
    ({"manifest": {"tep": {CHUNG: {}, "%s/Người lớn ho.md" % TM: {}}}}, "Obsidian"),
    ({"cay": {**DU["cay"], "nhom": [{"uuid": "u1", "ten": "EBM · Người lớn khám ngoại trú vì ho"}]}}, "EndNote"),
    ({"cay": {**DU["cay"], "chuyen_khoa": []}}, "EndNote"),
    ({"benh": {"cap": {"EBM · Hen": [3, 4]}, "nhom_vang": [], "bai_vang": []}}, "EndNote, bài hình ảnh trong nhóm bệnh"),
    ({"mat_tien": "bản dựng cũ"}, "Mặt tiền Antifacts")])
def test_thieu_loi_vao_thi_neu_ten_va_lenh(doi, noi):
    chu = _dong(_do(**doi))
    dong = [d for d in chu.splitlines() if "✗" in d]
    assert len(dong) == 1 and dong[0].strip().startswith(noi + ":") and "⇒" in dong[0], chu


@pytest.mark.parametrize("doi", [{"manifest": None}, {"cay": None}, {"cay": {"do_duoc": False}}, {"benh": None}, {"mat_tien": None}])
def test_khong_do_duoc_khong_thanh_du_hay_thieu(doi):
    chu = _dong(_do(**doi))
    assert chu.count("⚪ không đo được") == 1 + 1 and "✗" not in chu        # một ở dòng Hệ thống (số đếm), một ở nơi không đo được


def test_bang_moi_chua_khai_ten_thi_bao():
    chu = _dong(_do(hh={"HinhAnh_HoHap": TEP, "HinhAnh_Moi": "WebDashboard_EBM_VanDeCuThe_HinhAnh_Moi_20270101.html"}))
    assert "bảng chưa khai tên" in chu and "HinhAnh_Moi" in chu


def test_doc_that_dung_mo_dun_va_khong_vo_khi_thieu_tep(tmp_path):
    h = SD.doc_hinh_anh_ba_noi(tmp_path, X, None, {TEP.replace("_HoHap_", "_HoHap_NgoaiTru_"): {}, "WebDashboard_EBM_VanDeCuThe_COPD_20261225.html": {}})
    assert h["so_bang"] == 1 and h["chua_khai"] == [] and not any(h[k]["do_duoc"] for k in ("obsidian", "endnote", "mat_tien"))


# ───────────────────────────── bài hình ảnh nằm trong nhóm bệnh của EndNote ─────────────────────────────
NOI = {"COPD": (("HinhAnh_HoHap", "ITEM-01"), ("HinhAnh_HoHap", "ITEM-02")), "Hen": (("HinhAnh_HoHap", "ITEM-01"),)}
MUC = {("HinhAnh_HoHap", "ITEM-01"): ("111", ""), ("HinhAnh_HoHap", "ITEM-02"): ("", "10.1/Ab")}
NHOM_CUA = {"EBM_VanDeCuThe_COPD": "COPD", "EBM_Hen": "EBM · Hen"}


def _cay(copd=(), hen=(), them=(), ban_ghi=None):
    return {"do_duoc": True, "nhom": [{"ten": "COPD", "rec": list(copd)}, {"ten": "EBM · Hen", "rec": list(hen)}, *them],
            "ban_ghi": ban_ghi or {"5": ["111", "", "2024", False], "6": ["", "10.1/AB", "2025", False], "9": ["111", "", "2024", True]}}


def test_neu_dung_bai_con_thieu_o_dung_nhom():
    assert NH.cap_thieu(NOI, MUC, NHOM_CUA, _cay()) == {"cap": {"COPD": [5, 6], "EBM · Hen": [5]}, "nhom_vang": [], "bai_vang": []}
    assert NH.cap_thieu(NOI, MUC, NHOM_CUA, _cay(copd=[5, 6], hen=[5]))["cap"] == {}
    assert NH.cap_thieu(NOI, MUC, NHOM_CUA, _cay(copd=[6], hen=[5]))["cap"] == {"COPD": [5]}


def test_nhom_trung_ten_bai_trong_thung_rac_hay_chua_co_thi_noi_ro_khong_dua_bua():
    k = NH.cap_thieu(NOI, MUC, NHOM_CUA, _cay(them=[{"ten": "COPD", "rec": []}]))
    assert k["nhom_vang"] == ["COPD"] and list(k["cap"]) == ["EBM · Hen"]
    k = NH.cap_thieu(NOI, MUC, NHOM_CUA, _cay(ban_ghi={"9": ["111", "", "2024", True]}))
    assert k["cap"] == {} and k["bai_vang"] == ["HinhAnh_HoHap#ITEM-01", "HinhAnh_HoHap#ITEM-02"]
    assert NH.cap_thieu(NOI, MUC, {}, _cay())["nhom_vang"] == ["COPD", "Hen"]


def test_muc_chi_lay_o_bang_hinh_anh():
    d = {"items": [{"id": "ITEM-01", "pmid": 111, "doi": None}, {"id": ""}, "x"]}
    assert NH.muc_cua({TEP: d, "WebDashboard_EBM_VanDeCuThe_COPD_20261225.html": d}, X.slug_chu_de, HA) == {("HinhAnh_HoHap", "ITEM-01"): ("111", "")}


DAI = "EBM · Người lớn bị ngất hoặc hồi hộp đánh trống ngực tới phòng khám ngoại trú: ai phải chuyển viện ngay, ai theo dõi"
MENU = ["Create Custom Group...", "missing value", "Hen", "   COPD", "   EBM · Hen", "   " + DAI[:90] + "…", "   Hen"]


@pytest.mark.parametrize("ten, mong", [("COPD", 4), ("EBM · Hen", 5), (DAI, 6), ("Hen", 7), ("EBM · Hen phế quản", None), ("Gút", None)])
def test_dong_menu_dung_nhom_ke_ca_ten_bi_cat(ten, mong):
    assert NH.vi_tri_menu(MENU, ten) == mong


def test_hai_dong_cung_khop_thi_khong_bam():
    assert NH.vi_tri_menu([*MENU, "   " + DAI[:60] + "…"], DAI) is None


class _EN:
    ung_dung, ten = "EndNote X", "Tv.enl"

    def __init__(self):
        self.goi = []

    def so_csdl(self):
        return "77"

    def _chay(self, than, *ds):
        self.goi.append((than, ds))


def _osa(menu: list[str], ma_bam: int = 0):
    lenh = []

    def chay(a, **k):
        lenh.append((a[2:], k["input"]))
        bam = k["input"] == NH._BAM
        return type("K", (), {"returncode": ma_bam if bam else 0, "stdout": "" if bam else "\n".join(menu) + "\n", "stderr": "lỗi giả" if bam and ma_bam else ""})()
    return lenh, chay


def test_them_vao_nhom_to_sang_dung_bai_roi_bam_dung_dong():
    en, (lenh, chay) = _EN(), _osa(MENU)
    assert NH.them_vao_nhom(en, DAI, [5, 6], chay=chay, nghi=lambda s: None) == ""
    assert en.goi[0][1] == ("Tv.enl", '<RecordID database="77" recNum="5" />', '<RecordID database="77" recNum="6" />')
    assert "highlight records" in en.goi[0][0] and lenh[-1] == (["EndNote X", "Tv.enl", "6", MENU[5], "2"], NH._BAM)


def test_kich_ban_bam_du_dieu_kien_moi_bam():
    """Đo 26/12/2026: EndNote nằm sau hoặc tiêu điểm ở cột nhóm thì cú bấm được nhận mà không thêm bài; AXPress lên mục cha làm EndNote treo menu."""
    dong = [x.strip() for x in NH._BAM.split("\n")]
    thu_tu = [next(i for i, x in enumerate(dong) if x.startswith(d)) for d in (
        "set frontmost to true", "set focused of b to true", "if n is not ((item 5 of argv) as integer) then error", "if name of mi is not (item 4 of argv) then error",
        "if not (enabled of mi) then error", "click mi")]
    assert thu_tu == sorted(thu_tu) and dong.count("click mi") == 1
    assert "perform action" not in NH._BAM + NH._TEN_MENU and "click" not in NH._TEN_MENU


def test_loi_thao_tac_thi_dung_nhom_vang_menu_thi_di_tiep(monkeypatch, capsys):
    cap = {"A": [1], "B": [2], "C": [3]}
    monkeypatch.setattr(NH, "do", lambda goc: {"do_duoc": True, "cap": cap, "nhom_vang": [], "bai_vang": []})
    monkeypatch.setattr(NH.sys, "platform", "darwin")
    monkeypatch.setattr(NH.time, "sleep", lambda s: None)
    kg = type("KG", (), {"khoa_giao_dien_khac": staticmethod(lambda: {"pid": 1})})
    ne = type("NE", (), {"nap_khoa_ghi": staticmethod(lambda: kg), "doc_cau_hinh": staticmethod(lambda: {"ung_dung": "EndNote X", "thu_vien": "/x/Tv.enl"}),
                         "EndNoteMac": staticmethod(lambda ung_dung, thu_vien: (ung_dung, thu_vien))})
    monkeypatch.setattr(NH, "_nap", lambda t, f: ne)
    goi = []

    def chay(loi):
        goi.clear()
        monkeypatch.setattr(NH, "them_vao_nhom", lambda en, t, r: goi.append((en, t)) or (loi if t == "A" else ""))
        return NH.main(["--ap-dung"])
    assert chay(NH.MENU_VANG) == 1 and [t for _, t in goi] == ["A", "B", "C"] and goi[0][0] == ("EndNote X", Path("/x/Tv.enl"))
    assert chay("menu chưa bật") == 1 and [t for _, t in goi] == ["A"] and "dừng ở đây" in capsys.readouterr().out


def test_khong_thay_nhom_thi_khong_dong_vao_endnote_va_loi_bam_thi_bao():
    en, (lenh, chay) = _EN(), _osa(MENU)
    assert "không có đúng một dòng" in NH.them_vao_nhom(en, "Gút", [5], chay=chay, nghi=lambda s: None) and not en.goi and len(lenh) == 1
    assert "lỗi giả" in NH.them_vao_nhom(_EN(), "COPD", [5], chay=_osa(MENU, 1)[1], nghi=lambda s: None)


@pytest.mark.parametrize("k, ma, chu", [({"do_duoc": False, "ly_do": "bận"}, 2, "KHÔNG ĐO ĐƯỢC"),
                                        ({"do_duoc": True, "cap": {}, "nhom_vang": [], "bai_vang": []}, 0, "✓"),
                                        ({"do_duoc": True, "cap": {"COPD": [5]}, "nhom_vang": ["Hen"], "bai_vang": []}, 1, "1 lượt bài")])
def test_lenh_do_mac_dinh_khong_ghi_gi(monkeypatch, capsys, k, ma, chu):
    monkeypatch.setattr(NH, "do", lambda goc: k)
    monkeypatch.setattr(NH, "them_vao_nhom", lambda *a, **b: pytest.fail("chạy đo mà lại thêm bài"))
    assert NH.main([]) == ma and chu in capsys.readouterr().out


def test_ap_dung_doi_giu_khoa_giao_dien(monkeypatch, capsys):
    monkeypatch.setattr(NH, "do", lambda goc: {"do_duoc": True, "cap": {"COPD": [5]}, "nhom_vang": [], "bai_vang": []})
    monkeypatch.setattr(NH.sys, "platform", "darwin")
    monkeypatch.setattr(NH, "them_vao_nhom", lambda *a, **b: pytest.fail("chưa giữ khoá mà đã thêm bài"))
    kg = type("KG", (), {"khoa_giao_dien_khac": staticmethod(lambda: None)})
    monkeypatch.setattr(NH, "_nap", lambda t, f: type("NE", (), {"nap_khoa_ghi": staticmethod(lambda: kg)}))
    assert NH.main(["--ap-dung"]) == 2 and "--giu-khoa" in capsys.readouterr().out


def test_do_that_tren_kho_khai_va_bang_thi_so_do_phu_dem_dung(tmp_path, monkeypatch):
    cay = {**_cay(), "phien_ban": 1, "chuyen_khoa": []}
    monkeypatch.setattr(SD, "_nap", lambda t, f, _g=SD._nap: type("CK", (), {"doc_tep": staticmethod(lambda goc: cay)}) if f == "cay_chuyen_khoa_endnote.py" else _g(t, f))
    noi = HA.doc_noi((REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8"))
    benh, ds = next((b, d) for b, d in noi.items() if d[0][0] == "HinhAnh_HoHap_NgoaiTru")
    da_doc = {"WebDashboard_EBM_VanDeCuThe_HinhAnh_HoHap_NgoaiTru_20261226.html": ("sha", {"items": [{"id": ds[0][1], "pmid": "111"}]}, "")}
    h = SD.doc_hinh_anh_ba_noi(tmp_path, X, None, da_doc, {"EBM_VanDeCuThe_" + benh: "COPD"})
    assert h["endnote"]["benh"] == {"luot": 1, "nhom": ["COPD"]}
    for trong in (None, {}):                                                    # máy chưa khai nhóm nào ⇒ không đo được, không phải «đủ»
        assert SD.doc_hinh_anh_ba_noi(tmp_path, X, None, da_doc, trong)["endnote"]["benh"] is None


# ───────────────────────────── ba tác vụ định kỳ ─────────────────────────────
@pytest.fixture()
def goc(tmp_path):
    shutil.copytree(REPO / "sync/scheduled-tasks", tmp_path / "sync/scheduled-tasks")
    shutil.copy(REPO / "sync/quyen-lich-nen.json", tmp_path / "sync")
    shutil.copytree(REPO / "tools", tmp_path / "tools", ignore=lambda d, ds: [x for x in ds if x not in ("cap_nhat_thang_thu_muc_endnote.py", "so_do_phu_van_de.py")])
    return tmp_path


@pytest.mark.parametrize("tac_vu", KN.TAC_VU)
def test_moi_tac_vu_phai_co_phan_hinh_anh(goc, tac_vu):
    assert KN.kiem(goc) == []
    chu = next(h[2].strip("«»") for h in KN.bang((goc / KN.CHUAN).read_text(encoding="utf-8"), "1b.") if h[0] == tac_vu)
    f = goc / "sync/scheduled-tasks" / tac_vu / "SKILL.md"
    f.write_text(f.read_text(encoding="utf-8").replace(chu, "x"), encoding="utf-8")
    assert any("hình ảnh" in x and tac_vu in x for x in KN.kiem(goc))


def test_bo_mot_dong_trong_chuan_thi_do(goc):
    f = goc / KN.CHUAN
    f.write_text(re.sub(r"^\| kiem-rut-bai-kho-thang \|.*\n", "", f.read_text(encoding="utf-8"), count=1, flags=re.M), encoding="utf-8")
    assert any("không nói kiem-rut-bai-kho-thang" in x for x in KN.kiem(goc))


def test_skill_chep_dung_tieu_de_khoi():
    for t in (KN.TUAN, KN.THANG):
        chu = re.sub(r"\s+", " ", (REPO / "sync/scheduled-tasks" / t / "SKILL.md").read_text(encoding="utf-8"))
        assert SD.TIEU_DE_HINH in chu, t
