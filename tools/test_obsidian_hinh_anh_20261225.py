# -*- coding: utf-8 -*-
"""Hình ảnh thật trong vault Obsidian và trong sổ độ phủ định kỳ (25/12/2026, BH210).

Bác sĩ 25/12/2026, nguyên văn: «Nếu được hãy hợp nhất và các vấn đề của tôi trong hệ thống chứng cứ,Endnote và Obsidian;Và việc hợp nhất sẽ được
xây dựng đồng bộ vào hệ thống,vào tác vụ cập nhật định kỳ». Khoá ở đây:
  1. Trang vấn đề có mục «Hình ảnh của vấn đề này», thẻ ở bảng hình ảnh biết mình dùng cho vấn đề nào, tệp ảnh vào vault đúng băm.
  2. Ảnh bác sĩ đặt vào hoặc đã sửa thì không ghi đè, không xoá; ảnh hệ chép mà bác sĩ đã dời ra thì không chép lại.
  3. Trục «hình ảnh» của sổ độ phủ (tuần và tháng): chỗ nối gãy, ảnh sai băm, bài nguồn bị rút đều là thiếu; không đọc được sổ là ⚪.
  4. Bài nguồn của ảnh đi cùng đường tra rút bài với tài liệu tham khảo.
Ngoại tuyến, mọi tệp ở thư mục tạm, không PII. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: Path):
    sp = importlib.util.spec_from_file_location(ten, tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


G = _nap("_t_xo_ha", REPO / "tools" / "test_xuat_obsidian_20261201.py")
X, HA = G.X, G.X.HA
moi_truong = G.moi_truong                     # fixture tự dùng: khoá nền và sổ rút bài ở thư mục tạm
SD = _nap("_t_sdp_ha", REPO / "tools" / "so_do_phu_van_de.py")
V = _nap("_t_vd_ha", REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py")
ANH = b"\xff\xd8anh-thu-nghiem"
BAM = hashlib.sha256(ANH).hexdigest()
IM = {"sign": "Khuyết thuốc trong lòng động mạch", "disease": "Thuyên tắc phổi", "reliability": "Độ nhạy cao", "differential": "Phân biệt nhiễu ảnh",
      "impact": "Dùng thuốc chống đông", "standard": "PE-RADS", "context": {"symptoms": "khó thở", "history": "mới mổ", "labs": "D-dimer",
                                                                       "risks": "bất động", "ddx": "viêm phổi"}}
NOI = {"noi": {"TacMach": ["HinhAnh#ITEM-01"]}, "khong_can": {"LoAu": "chẩn đoán bằng hỏi bệnh và thang đo"}}


def _dash() -> dict[str, str]:
    anh = [{"file": "tac-phoi.jpg", "kind": "CT mạch phổi", "caption": "Huyết khối thân động mạch phổi", "credit": "Tran 2024, PMID 555, CC BY"}]
    return {"WebDashboard_EBM_HinhAnh_20261225.html": G.dash("Hình ảnh ngực", [G.muc(pmid="111", title="Khuyết thuốc", id="ITEM-01", images=anh, imaging=IM),
                                                                          G.muc(pmid="112", title="Mục không ảnh", id="ITEM-02")]),
            "WebDashboard_EBM_TacMach_20261201.html": G.dash("Tắc mạch phổi", [G.muc(pmid="222", title="Chống đông", id="ITEM-01")]),
            "WebDashboard_EBM_LoAu_20261201.html": G.dash("Lo âu", [G.muc(pmid="333", title="Trị liệu", id="ITEM-01")])}


def _kho_anh(goc: Path, du_lieu: bytes = ANH, **doi) -> None:
    d = goc / "EBM-Dashboards"
    (d / "hinh-anh").mkdir(parents=True, exist_ok=True)
    (d / "hinh-anh" / "tac-phoi.jpg").write_bytes(du_lieu)
    (d / "so-hinh-anh.json").write_text(json.dumps({"anh": {"tac-phoi.jpg": {"sha256": BAM, "pmid": "555", "rut_bai": "ok", **doi}}}), encoding="utf-8")


@pytest.fixture()
def vault(tmp_path, monkeypatch):
    """Vault dựng qua ĐÚNG cửa `chay`, với bảng nối giả."""
    monkeypatch.setattr(X, "TEP_HINH_ANH", tmp_path / "noi.json")
    (tmp_path / "noi.json").write_text(json.dumps(NOI), encoding="utf-8")
    goc = G.tao_goc(tmp_path, _dash())
    _kho_anh(goc)
    v = tmp_path / "vault"
    X.khoi_tao(v)
    assert X.chay(G.args(v, goc, ap_dung=True, im=True), G.BAY_GIO, G.cong_ok) == 0
    return v, goc


def _trang(v: Path, chua: str) -> str:
    ds = [p for p in (v / X.VD.THU_MUC).rglob("*.md") if chua in p.read_text(encoding="utf-8")]
    assert len(ds) == 1, (chua, ds)
    return ds[0].read_text(encoding="utf-8")


# ───────────── 1. trang vault ─────────────

def test_anh_vao_trang_van_de_va_the_biet_dung_cho_ai(vault):
    v, goc = vault
    van = _trang(v, "## " + HA.TIEU_DE_VAN_DE)
    assert "Tắc mạch phổi" in van and "](../06%20H%C3%ACnh%20%E1%BA%A3nh/tac-phoi.jpg)" in van
    for can in ("Khuyết thuốc trong lòng động mạch", "Thuyên tắc phổi", "Phân biệt nhiễu ảnh", "Dùng thuốc chống đông", "Mở thẻ đầy đủ", "Nguồn ảnh"):
        assert can in van, can
    bang = _trang(v, HA.NHAN_DUNG_CHO)
    for can in (HA.TIEU_DE_LOP, "PE-RADS", "bất động", "viêm phổi"):
        assert can in bang, can
    assert (v / HA.THU_MUC / "tac-phoi.jpg").read_bytes() == ANH
    assert HA.doc_so_chep(v) == {"tac-phoi.jpg": BAM}


def test_chay_lai_khong_doi_va_doi_bang_noi_thi_cu(vault, tmp_path):
    v, goc = vault
    truoc = G.chup_cay(v)
    assert X.chay(G.args(v, goc, ap_dung=True, im=True), G.BAY_GIO, G.cong_ok) == 0
    assert G.chup_cay(v) == truoc
    assert X.chay(G.args(v, goc, kiem=True, im=True), G.BAY_GIO, G.cong_ok) == 0
    (tmp_path / "noi.json").write_text(json.dumps({"noi": {}}), encoding="utf-8")
    assert X.chay(G.args(v, goc, kiem=True, im=True), G.BAY_GIO, G.cong_ok) == 1


def test_chay_thu_khong_chep_anh(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "TEP_HINH_ANH", tmp_path / "noi.json")
    (tmp_path / "noi.json").write_text(json.dumps(NOI), encoding="utf-8")
    goc = G.tao_goc(tmp_path, _dash())
    _kho_anh(goc)
    v = tmp_path / "vault"
    X.khoi_tao(v)
    assert X.chay(G.args(v, goc, im=True), G.BAY_GIO, G.cong_ok) == 0
    assert not (v / HA.THU_MUC).exists() and not (v / HA.TEN_SO_CHEP).exists()


# ───────────── 2. chép ảnh: không mất, không đè tệp của bác sĩ ─────────────

def _chep(v, goc, can=("tac-phoi.jpg",), **k):
    return HA.chep(v, goc / "EBM-Dashboards", set(can), True, **k)


def test_anh_bac_si_sua_hay_dat_vao_khong_bi_dung(vault):
    v, goc = vault
    tep = v / HA.THU_MUC / "tac-phoi.jpg"
    tep.write_bytes(b"bac si sua")
    assert _chep(v, goc)["la"] == ["tac-phoi.jpg"] and tep.read_bytes() == b"bac si sua"
    assert _chep(v, goc, ())["la"] == ["tac-phoi.jpg"] and tep.exists()      # trang không còn trỏ tới, nhưng bác sĩ đã sửa ⇒ không xoá
    rieng = v / HA.THU_MUC / "cua-bac-si.jpg"
    rieng.write_bytes(b"x")
    _chep(v, goc, ())
    assert rieng.exists()


def test_anh_vang_khong_chep_lai_tru_khi_bac_si_bao(vault):
    v, goc = vault
    tep = v / HA.THU_MUC / "tac-phoi.jpg"
    tep.unlink()
    assert _chep(v, goc)["vang"] == ["tac-phoi.jpg"] and not tep.exists()
    assert _chep(v, goc, tao_lai_vang=True)["moi"] == 1 and tep.read_bytes() == ANH


def test_anh_het_dung_thi_go_anh_moi_thi_thay(vault):
    v, goc = vault
    moi = b"\xff\xd8ban-net-hon"
    _kho_anh(goc, moi, sha256=hashlib.sha256(moi).hexdigest())
    assert _chep(v, goc)["doi"] == 1 and (v / HA.THU_MUC / "tac-phoi.jpg").read_bytes() == moi
    assert _chep(v, goc, ())["xoa"] == 1 and not (v / HA.THU_MUC / "tac-phoi.jpg").exists()


def test_anh_sai_bam_hoac_so_hong_khong_vao_vault(vault):
    v, goc = vault
    _kho_anh(goc, b"tep bi thay")
    kq = _chep(v, goc)
    assert kq["loi"] and (v / HA.THU_MUC / "tac-phoi.jpg").read_bytes() == ANH
    (goc / "EBM-Dashboards" / "so-hinh-anh.json").write_text("{hỏng", encoding="utf-8")
    assert _chep(v, goc)["loi"] and (v / HA.THU_MUC / "tac-phoi.jpg").exists()
    (v / HA.TEN_SO_CHEP).write_text("{hỏng", encoding="utf-8")
    assert "không xoá" in _chep(v, goc, ())["loi"][0] and (v / HA.THU_MUC / "tac-phoi.jpg").exists()


# ───────────── 3. bảng nối và trục hình ảnh của sổ độ phủ ─────────────

def test_bang_noi_sai_dang_phai_keu():
    assert HA.doc_noi("") == {} == HA.doc_khong_can("")
    assert HA.doc_noi(json.dumps(NOI)) == {"TacMach": (("HinhAnh", "ITEM-01"),)}
    for xau in ({"noi": {"A": ["HinhAnh ITEM-01"]}}, {"noi": {"A": ["x/../y#ITEM-01"]}}):
        with pytest.raises(ValueError):
            HA.doc_noi(json.dumps(xau))
    for xau in ({"khong_can": {"A": ""}}, {"noi": {"A": ["B#ITEM-01"]}, "khong_can": {"A": "chẩn đoán bằng hỏi bệnh"}}):
        with pytest.raises(ValueError):
            HA.doc_khong_can(json.dumps(xau))


def test_bang_noi_that_cua_repo_doc_duoc():
    chu = (REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8")
    noi, kc = HA.doc_noi(chu), HA.doc_khong_can(chu)
    assert kc and not set(noi) & set(kc)


def _truc(goc="TacMach", noi=None, kc=None, kho=None, anh=None, da_rut=frozenset(), **k):
    kho = {"HinhAnh": {"ITEM-01": ["tac-phoi.jpg"]}} if kho is None else kho
    anh = {"tac-phoi.jpg": {"loi": "", "pmid": "555"}} if anh is None else anh
    return SD.truc_hinh_anh(goc, {"TacMach": (("HinhAnh", "ITEM-01"),)} if noi is None else noi, kc or {}, kho, anh, da_rut, **k)


def test_truc_hinh_anh_ba_trang_thai():
    assert _truc()["tt"] == "du" and _truc("HinhAnh")["tt"] == "du"                       # bảng hình ảnh dùng ảnh của chính nó
    assert _truc("Khac")["tt"] == "thieu" and _truc("Khac", kc={"Khac": "lý do"})["tt"] == "khong_ap"
    assert "HinhAnh#ITEM-01" in _truc(kho={})["ly_do"] and _truc(kho={})["tt"] == "thieu"  # bảng hình ảnh lên bản mới, mục đổi mã
    assert _truc(anh={"tac-phoi.jpg": {"loi": "khác băm đã ghi", "pmid": "555"}})["tt"] == "thieu" and _truc(anh={})["tt"] == "thieu"
    r = _truc(da_rut={"555"})
    assert r["tt"] == "thieu" and "bị rút" in r["ly_do"] and r["rut"] == ["tac-phoi.jpg"]


def test_truc_hinh_anh_khong_do_duoc_khong_thanh_du():
    assert SD.truc_hinh_anh("TacMach", None, {}, {}, None, None, "hỏng")["tt"] == "khong_do"
    noi, kho = {"TacMach": (("HinhAnh", "ITEM-01"),)}, {"HinhAnh": {"ITEM-01": ["tac-phoi.jpg"]}}
    assert SD.truc_hinh_anh("TacMach", noi, {}, kho, None, set())["tt"] == "khong_do"
    assert _truc(da_rut=None)["tt"] == "khong_do"


def test_doc_du_lieu_that_tu_kho(tmp_path, monkeypatch):
    goc = G.tao_goc(tmp_path, _dash())
    _kho_anh(goc)
    monkeypatch.setattr(SD, "REPO", tmp_path)
    for ten, m in (("obsidian_hinh_anh", HA), ("_sxm_sdp", _nap("_sxm_sdp", REPO / "tools" / "so_xac_minh_nguon.py"))):
        monkeypatch.setitem(sys.modules, ten, m)
    (tmp_path / "sync").mkdir()
    (tmp_path / "sync" / HA.TEN_TEP_NOI).write_text(json.dumps(NOI), encoding="utf-8")
    so = goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json"
    so.write_text(json.dumps({"muc": {"pmid:555": {"da_rut": True, "ghi_chu_rut": "retracted"}, "pmid:9": {"ton_tai": True}}}), encoding="utf-8")
    boc = X.nap_module(REPO / "tools" / "build_ban_doc_chung_cu.py", "ebm_obs_bd").extract_data
    da_doc = {ten: ("s", boc(html), "") for ten, html in _dash().items()}
    d = SD.du_lieu_hinh_anh(goc, X, da_doc)
    assert d["kho"] == {"HinhAnh": {"ITEM-01": ["tac-phoi.jpg"]}} and d["anh"] == {"tac-phoi.jpg": {"loi": "", "pmid": "555"}}
    assert d["da_rut"] == {"555"} and d["noi"]["TacMach"] and d["khong_can"]["LoAu"]
    (goc / "EBM-Dashboards" / "hinh-anh" / "tac-phoi.jpg").write_bytes(b"khac")
    assert SD.du_lieu_hinh_anh(goc, X, da_doc)["anh"]["tac-phoi.jpg"]["loi"] == "khác băm đã ghi"
    (tmp_path / "sync" / HA.TEN_TEP_NOI).write_text("{hỏng", encoding="utf-8")
    so.unlink()
    d = SD.du_lieu_hinh_anh(goc, X, da_doc)
    assert d["noi"] is None and d["ly_do"] and d["da_rut"] is None


# ───────────── 4. bài nguồn của ảnh cũng được tra rút bài ─────────────

def test_pmid_nguon_anh_vao_duong_tra_rut_bai(tmp_path):
    html = _dash()["WebDashboard_EBM_HinhAnh_20261225.html"].replace('{"id": ', "{id: ").replace("const DATA", "const DATA")
    assert V.nguon_anh_trong_muc("images:[{credit:'A, PMID 7'},{\"credit\": \"B \\\"x\\\", PMID 8\"}]") == ["A, PMID 7", 'B \\"x\\", PMID 8']
    assert "555" in V.pmid_trong_references(html)
    f = tmp_path / "WebDashboard_X_20261225.html"
    f.write_text(html, encoding="utf-8")
    assert "pmid:555" in _nap("_t_sxm_ha", REPO / "tools" / "so_xac_minh_nguon.py").gom_nguon([f], V)
