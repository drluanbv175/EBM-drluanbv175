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
BA = _nap("_t_ba_ha", REPO / "tools" / "build_antifacts.py")
GT = _nap("_t_gt_ha", REPO / "tools" / "gan_tag_endnote.py")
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
    assert len(bang) == 9 and all(HA.la_bang(k) for k in bang)
    assert HA.TIEN_TO_TEN == GT.TAG_HINH_ANH + " — "


@pytest.mark.parametrize("sua", [{"ten": "Hô hấp"}, {"ten": "Chẩn đoán hình ảnh — "}, {"khi": ""}])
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
    co, khong = trang[_co(trang, "Tắc mạch phổi", "## " + HA.TIEU_DE_VAN_DE)], trang[_co(trang, "chẩn đoán bằng hỏi bệnh và thang đo")]
    assert co.index("[[#" + HA.TIEU_DE_VAN_DE) < co.index("## " + HA.TIEU_DE_VAN_DE) if "[[#" + HA.TIEU_DE_VAN_DE in co else HA.TIEU_DE_VAN_DE in co[:3000]
    assert "## " + HA.TIEU_DE_VAN_DE not in khong


# ───────────────────────────── thẻ EndNote và mặt tiền ─────────────────────────────
def test_nhom_hinh_anh_nhan_hai_the():
    ck = lambda q: "Hô hấp"  # noqa: E731
    assert GT.tag_cua_nhom(292, "EBM · " + TEN, {}, ck, "Hô hấp") == ["Hô hấp", GT.TAG_HINH_ANH]
    assert GT.tag_cua_nhom(292, "EBM · " + TEN, {}, ck) == ["Hô hấp", GT.TAG_HINH_ANH]
    assert GT.tag_cua_nhom(1, "EBM · Hen phế quản", {}, ck, "Hô hấp") == ["Hô hấp"]
    assert GT.tag_cua_nhom(2, "EBM · Câu hỏi có nhắc chẩn đoán hình ảnh", {}, ck, "Hô hấp") == ["Hô hấp"]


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
      "cay": {"do_duoc": True, "chuyen_khoa": [{"ten": "Hô hấp", "nhom": ["u1"]}], "nhom": [{"uuid": "u1", "ten": "EBM · " + TEN}]}, "mat_tien": "… %s …" % TEP}


def _do(bang=BANG, hh=None, **k):
    d = {**DU, **k}
    return SD.hinh_anh_ba_noi(bang, hh or {"HinhAnh_HoHap": TEP}, d["manifest"], d["cay"], d["mat_tien"], CHUNG, TM)


def _dong(h: dict) -> str:
    v = {"khoa": "EBM_VanDeCuThe_HinhAnh_HoHap", "truc": {t: {"tt": "du"} for t in ("hinh_anh", "giam_sat", "quet")}}
    dem = {"du": 143, "khong_ap": 92, "thieu": 0, "khong_do": 0}
    return "\n".join(SD.dong_hinh_anh({"hinh_anh_ba_noi": h, "tong_hop": {"dem": {"hinh_anh": dem}}, "van_de": [v], "cua_so_ngay": 35}))


def test_du_ca_ba_noi():
    chu = _dong(_do())
    assert chu.startswith(SD.TIEU_DE_HINH) and chu.count("✓ đủ lối vào") == 3 and "✗" not in chu
    assert "1 bảng hình ảnh · 142 vấn đề có ảnh thật" in chu and "1/1 đã quét đạt trong 35 ngày" in chu


@pytest.mark.parametrize("doi, noi", [
    ({"manifest": {"tep": {"%s/%s.md" % (TM, TEN): {}}}}, "Obsidian"),
    ({"manifest": {"tep": {CHUNG: {}, "%s/Người lớn ho.md" % TM: {}}}}, "Obsidian"),
    ({"cay": {**DU["cay"], "nhom": [{"uuid": "u1", "ten": "EBM · Người lớn khám ngoại trú vì ho"}]}}, "EndNote"),
    ({"cay": {**DU["cay"], "chuyen_khoa": []}}, "EndNote"),
    ({"mat_tien": "bản dựng cũ"}, "Mặt tiền Antifacts")])
def test_thieu_loi_vao_thi_neu_ten_va_lenh(doi, noi):
    chu = _dong(_do(**doi))
    dong = [d for d in chu.splitlines() if "✗" in d]
    assert len(dong) == 1 and dong[0].strip().startswith(noi + ":") and "⇒" in dong[0], chu


@pytest.mark.parametrize("doi", [{"manifest": None}, {"cay": None}, {"cay": {"do_duoc": False}}, {"mat_tien": None}])
def test_khong_do_duoc_khong_thanh_du_hay_thieu(doi):
    chu = _dong(_do(**doi))
    assert chu.count("⚪ không đo được") == 1 + 1 and "✗" not in chu        # một ở dòng Hệ thống (số đếm), một ở nơi không đo được


def test_bang_moi_chua_khai_ten_thi_bao():
    chu = _dong(_do(hh={"HinhAnh_HoHap": TEP, "HinhAnh_Moi": "WebDashboard_EBM_VanDeCuThe_HinhAnh_Moi_20270101.html"}))
    assert "bảng chưa khai tên" in chu and "HinhAnh_Moi" in chu


def test_doc_that_dung_mo_dun_va_khong_vo_khi_thieu_tep(tmp_path):
    h = SD.doc_hinh_anh_ba_noi(tmp_path, X, None, {TEP.replace("_HoHap_", "_HoHap_NgoaiTru_"): {}, "WebDashboard_EBM_VanDeCuThe_COPD_20261225.html": {}})
    assert h["so_bang"] == 1 and h["chua_khai"] == [] and not any(h[k]["do_duoc"] for k in ("obsidian", "endnote", "mat_tien"))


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
