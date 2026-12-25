#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Con số của khuyến cáo đi tới tận trang Obsidian, và sổ hỏng thì không ghi (BH207, 25/12/2026).

Bác sĩ 25/12/2026: «- **Lợi ích đo được:** Hồ sơ chưa có con số. Phải rõ ràng vì đó là chứng cứ y khoa cho thực hành lâm sàng» và «Hãy đảm bảo tất
cả chứng cứ phải trung thực … được trình bày đúng chuẩn từng câu từng chữ và từng con số». Vault và kho dựng ở thư mục tạm; không mạng, không PII.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


T = _nap("_t_vault_goc_1225", "test_xuat_obsidian_20261201.py")
X, CS = T.X, T.X.CSK
CAU = "Tính trên 1.000 người (3 năm), nhập viện: 100 ở nhóm thuốc so với 150 ở nhóm giả dược, tức bớt 50 người (khoảng tin cậy 95%: bớt 30 đến 70)."
TEP = "WebDashboard_EBM_VanDeCuThe_SuyTim_20261224.html"


@pytest.fixture()
def kho(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    muc = [{**T.muc(pmid="111", doi="10.1000/aaa", title="Dùng thuốc A cho suy tim", grade="high", dec="apply"), "effectText": CAU, "design": "RCT"},
           {**T.muc(pmid="222", doi="10.1000/bbb", title="Hỏi về muối", grade="mod", dec="apply"), "effectText": "Khuyến cáo mạnh.", "design": "Guideline"}]
    for i, it in enumerate(muc, 1):
        it["id"] = "ITEM-%02d" % i
    goc = T.tao_goc(tmp_path, {TEP: T.dash("Suy tim", muc)})
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    ds = [(X.slug_chu_de(TEP), X.doc_dashboard(goc / "EBM-Dashboards" / TEP)[0]["items"])]
    so, loi = CS.nhap({"phien_ban": 1, "muc": {}}, ds, [{"bang": ds[0][0], "ma": "ITEM-01", "vai": "loi", "cau": CAU}], "2026-12-25")
    assert not loi, loi

    def chay():
        return X.chay(T.args(vault, goc, ap_dung=True, im=True), T.BAY_GIO, T.cong_ok)
    return goc, vault, ds, so, chay


def _chu(vault: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(vault.rglob("*.md")))


def _doi_chieu(so, ds):
    so["doi_chieu"] = {CS.khoa_cau(k, c): {"ngay": "2026-12-25", "kieu": "may", "phep": CS.PHEP_MAY, "nguon": "PMID 111"} for k, _, _, c, _ in CS.cau_hien_hanh(ds, so)}
    return so


def test_so_da_doi_chieu_len_trang_dung_nhan_va_muc_khong_so_neu_co_so(kho):
    goc, vault, ds, so, chay = kho
    CS.ghi_tep(goc, _doi_chieu(so, ds))
    assert chay() == 0
    chu = _chu(vault)
    assert "**Lợi ích đo được:** Tính trên 1.000 người" in chu and "bớt 50 người" in chu
    assert "Hồ sơ chưa có con số" not in chu and "**Cơ sở áp dụng:** Khuyến cáo mạnh." in chu and "không hứa một mức giảm cụ thể" in chu
    assert X.doc_manifest(vault)["con_so"]["van_tay"] == CS.van_tay(CS.doc_so(goc))


def test_chua_doi_chieu_thi_khong_goi_la_loi_ich(kho):
    goc, vault, ds, so, chay = kho
    CS.ghi_tep(goc, so)
    assert chay() == 0
    chu = _chu(vault)
    assert "Lợi ích đo được:" not in chu and CS.CHUA_DOI_CHIEU in chu


def test_doi_chieu_them_thi_vault_cu(kho):
    goc, vault, ds, so, chay = kho
    CS.ghi_tep(goc, so)
    assert chay() == 0 and "sổ con số" not in X.da_cu(vault, goc, T.BAY_GIO)[1]
    CS.ghi_tep(goc, _doi_chieu(so, ds))
    cu, ly_do = X.da_cu(vault, goc, T.BAY_GIO)
    assert cu and "sổ con số của khuyến cáo" in ly_do


@pytest.mark.parametrize("hong", ["mat", "vo"])
def test_so_doc_khong_duoc_thi_khong_ghi_de_vault(kho, capsys, hong):
    """KN-09: lần trước vault có con số đã đối chiếu; lượt này không đọc được sổ thì dừng mã 3, vault giữ nguyên từng byte."""
    goc, vault, ds, so, chay = kho
    tep = CS.ghi_tep(goc, _doi_chieu(so, ds))
    assert chay() == 0
    truoc = T.chup_cay(vault)
    if hong == "mat":
        tep.unlink()
    else:
        tep.write_text("{dở", encoding="utf-8")
    assert chay() == 3 and T.chup_cay(vault) == truoc
    assert "Không đọc được sổ con số" in capsys.readouterr().err


def test_ban_da_thay_khong_lay_so_va_khong_lam_nguon(kho):
    """Bản cũ của cùng chủ đề chứa đúng nội dung ấy: con số chỉ gắn ở bản hiện hành, và nguồn số phải trỏ về bản hiện hành."""
    _, _, ds, so, _ = kho
    moi = X.ChuDe(slug="SuyTim_20261224", tep=TEP, sha="b", data={"items": ds[0][1]})
    cu = X.ChuDe(slug="SuyTim_20261101", tep=TEP.replace("1224", "1101"), sha="a", data={"items": ds[0][1]})
    pb = {moi.slug: SimpleNamespace(hien_hanh=True), cu.slug: SimpleNamespace(hien_hanh=False)}
    r_cu, r_moi = X.gan_con_so([cu, moi], pb, _doi_chieu(so, ds))
    assert all("_con_so" not in it for it in r_cu.data["items"]) and all("_con_so" in it for it in r_moi.data["items"])
    assert all("_con_so" not in it for it in ds[0][1]), "gắn vào bản sao, không sửa dữ liệu gốc"


def test_the_viec_nen_lam_cua_trang_chuyen_khoa_dung_con_so_da_doi_chieu(kho, monkeypatch):
    _, _, ds, so, _ = kho
    monkeypatch.setattr(X.CK, "_chan_the", lambda *a: "nguồn")
    it = {**ds[0][1][0], "_con_so": CS.gan(ds, _doi_chieu(so, ds))[ds[0][0]][0]}
    chu = "\n".join(X.CK._the_ro([(SimpleNamespace(chi_tiet=it, tieu_de=it["title"], grade="high"), {})], X.KT))
    assert "**Lợi ích đo được:** Tính trên 1.000 người" in chu and "bớt 50 người" in chu
    khong = X.CK._the_ro([(SimpleNamespace(chi_tiet=ds[0][1][1], tieu_de="Hỏi về muối", grade="mod"), {})], X.KT)
    assert "**%s:** Khuyến cáo mạnh." % CS.NHAN_CO_SO in "\n".join(khong)


def test_kho_chua_tung_co_so_thi_van_ghi(kho):
    goc, vault, _, _, chay = kho
    assert chay() == 0 and "Lợi ích đo được:" not in _chu(vault)
