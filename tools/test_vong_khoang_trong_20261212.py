"""Chốt sổ VÒNG KHOẢNG TRỐNG (12/12/2026, nhóm G1 · G6 · G7) — `tools/vong_khoang_trong.py` + điểm nối `xuat_obsidian.py` + giác quan
hòm việc `tu_de_xuat_viec.giac_quan_vong_khoang_trong`. Dữ liệu GIẢ (dashboard giả, vault tạm, HOME giả) — không mạng, không vault
thật, không EndNote.

Bất biến được chốt: cờ TẮT mặc định ⇒ vault/manifest/state y hệt trước · khoá ổn định «chuỗi chủ đề|ITEM|nguồn» · trạng thái TÍNH LẠI
từ dữ liệu (ứng viên ✓, quyết định CUỐI của bác sĩ ở thẻ tuần, bản nối tiếp qua cổng, ảnh chụp ba nơi) · không đọc được ⇒ ⚪, KHÔNG
BAO GIỜ «đã lấp» · cùng bản hết phân loại ≠ lấp · mục đổi mã ở bản mới ≠ lấp · chỉ lượt GHI thật mới ghi `state/` · chạy lại 0 tệp đổi
(KN-11) · G7 khung PICO [DỰ THẢO] sau ≥ 2 lượt tìm rỗng · hòm việc tách chưa bật / chết / đo được (KN-06)."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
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


V = _nap("vong_khoang_trong_t", "vong_khoang_trong.py")
KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
X = _nap("xuat_obsidian_vkt_t", "xuat_obsidian.py")
BAY_GIO = dt.datetime(2026, 12, 12, 9, 0, 0)
HOM_NAY = BAY_GIO.date()
UV_OK = "✓ không phát hiện rút bài (tra 2026-12-12)"


# ───────────────────────────── tiện ích dữ liệu giả ─────────────────────────────
def M(slug="A_20261201", idx=1, tieu_de="Thuốc Y", pmid="222", **kw):
    return KT.MucVao(slug=slug, idx=idx, tieu_de=tieu_de, dec=kw.pop("dec", "notyet"), grade=kw.pop("grade", "low"),
                     khoa=("PMID", pmid) if pmid else None,
                     pico=kw.pop("pico", (("P", "người lớn tăng huyết áp"), ("I", "thuốc Y"), ("C", "giả dược"), ("O", "đột quỵ"))),
                     thiet_ke=kw.pop("thiet_ke", "Đoàn hệ"), **kw)


def G(muc, loai=("chua_du",), ung_vien=None, khoa_nguon="PMID:222"):
    return KT.KhoangTrong(khoa_gom="%s|%s#%d" % (khoa_nguon, muc[0].slug, muc[0].idx), loai=tuple(loai), muc=list(muc),
                          ung_vien=ung_vien, khoa_nguon=khoa_nguon)


def CHU_DE(*slugs, hien_hanh=None, item_id="ITEM-02"):
    """{slug: info} cho một chuỗi chủ đề «A»: bản cuối (hoặc `hien_hanh`) là bản hiện hành."""
    hh = hien_hanh or slugs[-1]
    return {s: {"lat_cat": "A", "hien_hanh": s == hh, "tep": "WebDashboard_EBM_%s.html" % s,
                "items": [{"id": item_id, "title": "Thuốc Y"}]} for s in slugs}


CK = {"A_20261201": ["Tim mạch", "Nội tiết"]}


def REC(*ung_vien, do_luc="2026-12-05", do_duoc=True):
    return {"do_duoc": do_duoc, "do_luc": do_luc, "ung_vien": list(ung_vien)}


def UV(pmid="999", rut=UV_OK):
    return {"pmid": pmid, "nam": 2026, "loai": "Phân tích gộp", "tieu_de": "Drug Y meta-analysis", "rut": rut}


def ANH(*hang, en=True, ob=True):
    return {"bang": {"hang": list(hang)}, "endnote": {"do_duoc": en}, "obsidian": {"do_duoc": ob}}


def so_(kts, chu_de, ung_vien=None, da_duyet=frozenset(), anh=None, so_cu=None, hom_nay=HOM_NAY, **kw):
    return V.dung_so(kts, chu_de, ung_vien if ung_vien is not None else {}, None if da_duyet is None else set(da_duyet), anh, so_cu,
                     hom_nay, **kw)


K = "A|ITEM-02|PMID:222"


# ───────────────────────────── cờ ─────────────────────────────
def test_co_tat_mac_dinh_bien_moi_truong_thang_loi_khai_vault(tmp_path):
    assert V.bat({}, tmp_path) == (False, "")
    assert V.bat({V.BIEN_CO: "bat"}, tmp_path) == (True, "")
    assert V.bat({V.BIEN_CO: "1"}, tmp_path) == (True, "")
    b, loi = V.bat({V.BIEN_CO: "co le"}, tmp_path)
    assert b is False and V.BIEN_CO in loi
    (tmp_path / ".ebm-obsidian-vault.json").write_text(json.dumps({"vong_khoang_trong": True}), encoding="utf-8")
    assert V.bat({}, tmp_path) == (True, "")
    assert V.bat({V.BIEN_CO: "tat"}, tmp_path) == (False, ""), "biến môi trường TẮT thắng lời khai vault"
    (tmp_path / ".ebm-obsidian-vault.json").write_text(json.dumps({"vong_khoang_trong": "true"}), encoding="utf-8")
    assert V.bat({}, tmp_path) == (False, ""), "chỉ đúng kiểu true mới bật"
    (tmp_path / ".ebm-obsidian-vault.json").write_text("{hỏng", encoding="utf-8")
    assert V.bat({}, tmp_path) == (False, "")


# ───────────────────────────── khoá + trạng thái (hàm thuần) ─────────────────────────────
def test_khoa_on_dinh_va_chuyen_khoa_theo_cay_endnote():
    s = so_([G([M()])], CHU_DE("A_20261201"), ck_cua_slug=CK)
    assert list(s["muc"]) == [K]
    r = s["muc"][K]
    assert r["trang_thai"] == "phat_hien" and r["con_trong"] is True and r["chuyen_khoa"] == "Nội tiết"
    assert r["chuyen_khoa_ds"] == ["Nội tiết", "Tim mạch"]
    assert so_([G([M()])], CHU_DE("A_20261201"))["muc"][K]["chuyen_khoa"] == V.CHUA_CO_CAY, "không có cây ⇒ ⚪"
    assert so_([G([M()])], CHU_DE("A_20261201"), ck_cua_slug={})["muc"][K]["chuyen_khoa"] == V.CHUA_XEP
    assert r["slug_phat_hien"] == r["slug_mo_cuoi"] == "A_20261201" and r["lan_dau"] == "2026-12-12"
    # mục không có id ⇒ «#<thứ tự>»; nguồn không PMID/DOI ⇒ khoá F khi có hàm, không có ⇒ «-»
    cd = CHU_DE("A_20261201", item_id="")
    cd["A_20261201"]["items"][0]["source"] = "Quyết định 56/QĐ-BYT ngày 01/02/2024"
    s2 = so_([G([M(pmid=None)], khoa_nguon="")], cd)
    assert list(s2["muc"]) == ["A|#1|-"]
    s3 = so_([G([M(pmid=None)], khoa_nguon="")], cd, khoa_kdd=lambda v: ("VB", "56/QĐ-BYT (2024)") if "56/QĐ-BYT" in v else None)
    assert list(s3["muc"]) == ["A|#1|VB:56/QĐ-BYT (2024)"]
    assert V.chuyen_khoa_cua("B", CK) == [V.CHUA_XEP] and V.chuyen_khoa_cua("A_20261201", None) == [V.CHUA_CO_CAY]


def test_ung_vien_chi_nhan_pmid_va_da_kiem_rut_bai():
    cd = CHU_DE("A_20261201")
    assert so_([G([M()], ung_vien=REC(UV()))], cd)["muc"][K]["trang_thai"] == "co_ung_vien"
    for xau in (UV(rut="⚠️ chưa kiểm rút bài"), UV(pmid=""), UV(pmid="10.1/x"), UV(rut="")):
        r = so_([G([M()], ung_vien=REC(xau))], cd)["muc"][K]
        assert r["trang_thai"] == "phat_hien" and r["ung_vien"] == [], xau
    r = so_([G([M()], ung_vien=REC(UV(), do_duoc=False))], cd)["muc"][K]
    assert r["trang_thai"] == "phat_hien", "lượt tìm KHÔNG hỏi được PubMed ⇒ không nhận ứng viên"
    # tệp ứng viên không đọc được ⇒ ⚪ (None), KHÔNG phải «không có ứng viên»
    r = V.dung_so([G([M()], ung_vien=REC(UV()))], cd, None, set(), None, None, HOM_NAY)["muc"][K]
    assert r["ung_vien"] is None and r["trang_thai"] == "phat_hien"


def test_da_duyet_theo_quyet_dinh_cuoi_cua_bac_si_va_tinh_lai():
    cd = CHU_DE("A_20261201")
    kts = [G([M()], ung_vien=REC(UV()))]
    assert so_(kts, cd, da_duyet={"999"})["muc"][K]["trang_thai"] == "da_duyet"
    assert so_(kts, cd, da_duyet={"123"})["muc"][K]["trang_thai"] == "co_ung_vien"
    assert so_(kts, cd, da_duyet=None)["muc"][K]["trang_thai"] == "co_ung_vien", "sổ duyệt không đọc được ⇒ không nâng"
    s_cu = so_(kts, cd, da_duyet={"999"})
    assert so_(kts, cd, da_duyet=set(), so_cu=s_cu)["muc"][K]["trang_thai"] == "co_ung_vien", "tính lại, không giữ trạng thái tự khai"


def test_pmid_da_duyet_doc_quyet_dinh_cuoi_va_goi_tuan(tmp_path):
    q = tmp_path / "queue"
    q.mkdir()
    (q / "tuan-2026-W50.md").write_text(
        "# Gói\n\n**[W50-01] Thuốc Y — Phân tích gộp — Cân nhắc**\nNguồn: · PMID 999 · doi:10.1/y\n\n"
        "**[W50-02] Thuốc Z**\nNguồn: PMID 888\n\n**[W50-03] Không PMID**\nNguồn: doi:10.1/z\n", encoding="utf-8")
    so = tmp_path / "duyet.jsonl"
    assert V.pmid_da_duyet(so, q) == set(), "chưa có sổ duyệt ⇒ chưa duyệt gì"
    so.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in (
        {"the": "W50-01", "quyet_dinh": "ap_dung"}, {"the": "W50-02", "quyet_dinh": "ap_dung"},
        {"the": "W50-02", "quyet_dinh": "khong"}, {"the": "W50-03", "quyet_dinh": "ap_dung"})) + "\nhỏng\n", encoding="utf-8")
    assert V.pmid_da_duyet(so, q) == {"999"}, "W50-02 đổi ý sau cùng ⇒ không; W50-03 không PMID ⇒ không"
    assert V.the_sang_pmid("**[W50-01] x**\nPMID 999\n**[W50-02] y**\nPMID: 888") == {"W50-01": "999", "W50-02": "888"}
    so.unlink()
    so.mkdir()
    assert V.pmid_da_duyet(so, q) is None, "sổ có mà không đọc được ⇒ ⚪ (None)"


def test_ban_noi_tiep_qua_cong_la_da_lap_va_do_dong_bo():
    s1 = so_([G([M()])], CHU_DE("A_20261201"))
    cd2 = CHU_DE("A_20261201", "A_20261210")
    s2 = so_([], cd2, so_cu=s1)
    r = s2["muc"][K]
    assert r["trang_thai"] == "da_lap" and r["con_trong"] is False and r["slug_lap"] == "A_20261210"
    assert r["tep_hien_hanh"] == "WebDashboard_EBM_A_20261210.html" and r["dong_bo"].startswith("⚪"), "chưa có ảnh chụp ⇒ ⚪"
    h_ok = {"chu_de": ["WebDashboard_EBM_A_20261210.html"], "khoa": "pmid:1", "trang_thai": "dong_bo"}
    h_thieu = {"chu_de": ["WebDashboard_EBM_A_20261210.html"], "khoa": "pmid:2", "trang_thai": "thieu_endnote"}
    h_khac = {"chu_de": ["WebDashboard_EBM_B_20261210.html"], "khoa": "pmid:3", "trang_thai": "thieu_endnote"}
    assert so_([], cd2, so_cu=s1, anh=ANH(h_ok, h_khac))["muc"][K]["trang_thai"] == "da_dong_bo"
    r = so_([], cd2, so_cu=s1, anh=ANH(h_ok, h_thieu))["muc"][K]
    assert r["trang_thai"] == "da_lap" and "thieu_endnote" in r["dong_bo"] and "⑧" in r["dong_bo"]
    for anh in (ANH(h_ok, en=False), ANH(h_ok, ob=False), {"bang": {}}, ANH(h_khac)):
        r = so_([], cd2, so_cu=s1, anh=anh)["muc"][K]
        assert r["trang_thai"] == "da_lap" and r["dong_bo"].startswith("⚪"), anh
    # đã lấp rồi thì lượt sau (cùng bản nối tiếp) vẫn là lấp, đồng bộ TÍNH LẠI
    s3 = so_([], cd2, so_cu=so_([], cd2, so_cu=s1, anh=ANH(h_ok)), anh=ANH(h_ok, h_thieu))
    assert s3["muc"][K]["trang_thai"] == "da_lap" and s3["muc"][K]["ngay_lap"] == "2026-12-12"


def test_mat_chuoi_la_khong_do_duoc_va_tro_lai_khong_thanh_da_lap():
    s1 = so_([G([M()], ung_vien=REC(UV()))], CHU_DE("A_20261201"))
    s2 = so_([], {}, so_cu=s1)
    r = s2["muc"][K]
    assert r["trang_thai"] == V.KHONG_DO and r["trang_thai_truoc"] == "co_ung_vien", "⚪, KHÔNG BAO GIỜ «đã lấp»"
    s3 = so_([], {}, so_cu=s2)
    assert s3["muc"][K]["trang_thai_truoc"] == "co_ung_vien", "⚪ hai lượt liền không làm mất trạng thái trước"
    s4 = so_([], CHU_DE("A_20261201"), so_cu=s3)
    assert s4["muc"][K]["trang_thai"] == "co_ung_vien" and "KHÔNG tính là lấp" in s4["muc"][K]["ghi_chu"]
    assert "trang_thai_truoc" not in s4["muc"][K]


def test_cung_ban_het_phan_loai_khong_tinh_la_lap():
    s1 = so_([G([M()])], CHU_DE("A_20261201"))
    s2 = so_([], CHU_DE("A_20261201"), so_cu=s1)
    assert s2["muc"][K]["trang_thai"] == "phat_hien" and "KHÔNG tính là lấp" in s2["muc"][K]["ghi_chu"]
    # khoảng trống còn mở ở bản 2 (bản nối tiếp chưa lấp) rồi hết phân loại ở CHÍNH bản 2 ⇒ vẫn không lấp
    cd2 = CHU_DE("A_20261201", "A_20261210")
    s3 = so_([G([M(slug="A_20261210")])], cd2, so_cu=s1)
    assert s3["muc"][K]["slug_mo_cuoi"] == "A_20261210" and s3["muc"][K]["slug_phat_hien"] == "A_20261201"
    s4 = so_([], cd2, so_cu=s3)
    assert s4["muc"][K]["trang_thai"] == "phat_hien", "slug_mo_cuoi = bản hiện hành ⇒ không phải bản nối tiếp lấp"


def test_muc_doi_ma_o_ban_moi_khong_la_lap_va_khong_dem_hai_lan():
    s1 = so_([G([M()])], CHU_DE("A_20261201"))
    cd2 = CHU_DE("A_20261201", "A_20261210")
    cd2["A_20261210"]["items"][0]["id"] = "ITEM-07"
    s2 = so_([G([M(slug="A_20261210")])], cd2, so_cu=s1)
    k_moi = "A|ITEM-07|PMID:222"
    assert s2["muc"][k_moi]["con_trong"] is True
    assert s2["muc"][K]["thay_boi"] == k_moi and s2["muc"][K]["trang_thai"] == "phat_hien"
    assert V.dem(s2)["phat_hien"] == 1 and V.dem(s2)["da_lap"] == 0
    van = "\n".join(V.trang_vault(s2, None))
    assert "· ITEM-07 —" in van and "· ITEM-02 —" not in van, "bản ghi đã thay khoá không hiện lần hai"


def test_mot_nguon_nhieu_muc_lap_mot_muc_la_da_lap_khong_phai_doi_ma():
    """Ca thật 13/12/2026 (Polyp dạ dày 20261213): guideline ACG 2025 là nguồn của ITEM-05 và ITEM-13; bác sĩ duyệt nâng ITEM-05 ở
    bản nối tiếp ⇒ ITEM-05 hết là khoảng trống, ITEM-13 vẫn mở. Luật cũ ghi ITEM-05 «đổi mã thành ITEM-13» — không bao giờ «đã lấp»."""
    def cd(*slugs):
        return {s: {"lat_cat": "A", "hien_hanh": s == slugs[-1], "tep": "WebDashboard_EBM_%s.html" % s,
                    "items": [{"id": "ITEM-05", "title": "Nội soi theo dõi GIM"}, {"id": "ITEM-13", "title": "Chuyển loạn sản"}]}
                for s in slugs}
    m5 = M(idx=1, tieu_de="Nội soi theo dõi GIM")
    m13 = M(idx=2, tieu_de="Chuyển loạn sản")
    s1 = so_([G([m5]), G([m13])], cd("A_20261201"))
    k5, k13 = "A|ITEM-05|PMID:222", "A|ITEM-13|PMID:222"
    assert s1["muc"][k5]["con_trong"] and s1["muc"][k13]["con_trong"]
    cd2 = cd("A_20261201", "A_20261210")
    s2 = so_([G([M(slug="A_20261210", idx=2, tieu_de="Chuyển loạn sản")])], cd2, so_cu=s1)
    r5 = s2["muc"][k5]
    assert "thay_boi" not in r5, "mục cũ còn nguyên mã + tiêu đề trong bản hiện hành ⇒ KHÔNG phải đổi mã"
    assert r5["trang_thai"] == "da_lap" and r5["slug_lap"] == "A_20261210"
    assert s2["muc"][k13]["con_trong"] is True and s2["muc"][k13]["trang_thai"] == "phat_hien"
    assert V.dem(s2)["da_lap"] == 1 and V.dem(s2)["phat_hien"] == 1
    # cùng bản (không có bản nối tiếp) mà hết phân loại ⇒ vẫn KHÔNG tính là lấp dù có mục khác cùng nguồn còn mở
    s3 = so_([G([m13])], cd("A_20261201"), so_cu=s1)
    assert s3["muc"][k5]["trang_thai"] == "phat_hien" and "KHÔNG tính là lấp" in s3["muc"][k5]["ghi_chu"]
    # mục cũ không còn nguyên mã + tiêu đề (đổi cả hai) ⇒ không phân định được ⇒ chiều thận trọng: coi là đổi mã, không lấp
    cd3 = cd("A_20261201", "A_20261210")
    cd3["A_20261210"]["items"][0] = {"id": "ITEM-06", "title": "Nội soi theo dõi GIM nguy cơ cao"}
    s4 = so_([G([M(slug="A_20261210", idx=2, tieu_de="Chuyển loạn sản")])], cd3, so_cu=s1)
    assert s4["muc"][k5]["thay_boi"] == k13 and s4["muc"][k5]["trang_thai"] == "phat_hien"
    # cùng mã mà khác tiêu đề (đánh số lại) ⇒ không phải «mục cũ còn nguyên» ⇒ vẫn thận trọng
    cd3["A_20261210"]["items"][0] = {"id": "ITEM-05", "title": "Mục khác đã đánh số lại"}
    s5 = so_([G([M(slug="A_20261210", idx=2, tieu_de="Chuyển loạn sản")])], cd3, so_cu=s1)
    assert s5["muc"][k5]["thay_boi"] == k13 and s5["muc"][k5]["trang_thai"] == "phat_hien"


def test_doi_ma_chon_dung_muc_cung_tieu_de_khi_nhieu_muc_cung_nguon():
    s1 = so_([G([M()])], CHU_DE("A_20261201"))
    cd2 = {s: {"lat_cat": "A", "hien_hanh": s == "A_20261210", "tep": "WebDashboard_EBM_%s.html" % s,
               "items": [{"id": "ITEM-01", "title": "Thuốc Z"}, {"id": "ITEM-07", "title": "Thuốc Y"}]}
           for s in ("A_20261201", "A_20261210")}
    s2 = so_([G([M(slug="A_20261210", idx=1, tieu_de="Thuốc Z")]), G([M(slug="A_20261210", idx=2, tieu_de="Thuốc Y")])], cd2,
             so_cu=s1)
    assert s2["muc"][K]["thay_boi"] == "A|ITEM-07|PMID:222", "đổi mã phải trỏ đúng mục cùng tiêu đề, không phải mục đầu cùng nguồn"


def test_g7_hai_luot_rong_ra_khung_pico_du_thao_va_kiem_khuon():
    cd = CHU_DE("A_20261201")
    s1 = so_([G([M()], ung_vien=REC(do_luc="2026-12-05"))], cd)
    assert s1["muc"][K]["ngay_tim_rong"] == ["2026-12-05"] and V.hang_cho_governor(s1)["du_thao"] == []
    s1b = so_([G([M()], ung_vien=REC(do_luc="2026-12-05T10:00"))], cd, so_cu=s1)
    assert V.hang_cho_governor(s1b)["du_thao"] == [], "cùng NGÀY tìm ⇒ vẫn một lượt"
    s2 = so_([G([M()], ung_vien=REC(do_luc="2026-12-12"))], cd, so_cu=s1b)
    hc = V.hang_cho_governor(s2)
    assert len(hc["du_thao"]) == 1
    d = hc["du_thao"][0]
    assert d["nhan"] == "[DỰ THẢO]" and d["khong_thay_g0"] is True and d["can_bac_si_kiem_chung"] is True
    assert d["dac_trung_picos"] == {"quan_the": "người lớn tăng huyết áp", "can_thiep_phoi_nhiem": "thuốc Y", "so_sanh": "giả dược",
                                    "ket_cuc": "đột quỵ", "thiet_ke": "Đoàn hệ"}
    assert d["ly_do_khoang_trong"][0]["ly_do"] == "thieu_hoac_khong_chinh_xac"
    assert "2026-12-05, 2026-12-12" in d["tong_quan_lam_nen"]["khong_co"]
    assert d["kiem_khuon"].startswith("⚪"), "không có bộ kiểm ⇒ ⚪ chưa kiểm khuôn, không phải «đạt»"
    goi = []
    hc2 = V.hang_cho_governor(s2, lambda du, nhan, loi, t3: goi.append(du))
    assert goi and hc2["du_thao"][0]["kiem_khuon"] == "đạt"
    hc3 = V.hang_cho_governor(s2, lambda du, nhan, loi, t3: loi.append("thiếu"))
    assert hc3["du_thao"][0]["kiem_khuon"] == "chưa đạt" and hc3["du_thao"][0]["loi_khuon"] == ["thiếu"]
    # có ứng viên ✓ ⇒ đếm lượt rỗng về 0, rời hàng chờ
    s3 = so_([G([M()], ung_vien=REC(UV(), do_luc="2026-12-20"))], cd, so_cu=s2)
    assert s3["muc"][K]["ngay_tim_rong"] == [] and V.hang_cho_governor(s3)["du_thao"] == []
    # nguồn đã rút ⇒ lý do Robinson «sai_lech»; bối cảnh VN ⇒ đặc trưng «boi_canh»
    s4 = so_([G([M(vn_can_xac_nhan=True)], loai=("rut", "chua_du"), ung_vien=REC(do_luc="2026-12-12"))], cd, so_cu=s1)
    d4 = V.hang_cho_governor(s4)["du_thao"][0]
    assert [x["ly_do"] for x in d4["ly_do_khoang_trong"]] == ["sai_lech", "thieu_hoac_khong_chinh_xac"]
    assert "boi_canh" in d4["dac_trung_picos"]


def test_g7_khuon_dat_bo_kiem_robinson_that_khi_co_repo_y_khoa():
    kiem = V._kiem_robinson()
    if kiem is None:
        pytest.skip("máy này không có repo y khoa (g0_tong_hop) — dự thảo ghi ⚪ «chưa kiểm khuôn»")
    cd = CHU_DE("A_20261201")
    s1 = so_([G([M()], ung_vien=REC(do_luc="2026-12-05"))], cd)
    s2 = so_([G([M()], ung_vien=REC(do_luc="2026-12-12"))], cd, so_cu=s1)
    d = V.hang_cho_governor(s2, kiem)["du_thao"][0]
    assert d["kiem_khuon"] == "đạt", d.get("loi_khuon")


def test_giu_ngay_khi_noi_dung_khong_doi():
    s1 = so_([G([M()])], CHU_DE("A_20261201"))
    s2 = V.giu_ngay(so_([G([M()])], CHU_DE("A_20261201"), so_cu=s1, hom_nay=dt.date(2026, 12, 20)), s1)
    assert s2 == s1, "nội dung y hệt ⇒ giữ ngày đo cũ (KN-11)"
    s3 = V.giu_ngay(so_([G([M()], ung_vien=REC(UV()))], CHU_DE("A_20261201"), so_cu=s1, hom_nay=dt.date(2026, 12, 20)), s1)
    assert s3["do_ngay"] == "2026-12-20"


def test_trang_vault_khong_ngay_gio_va_bao_ro_khi_khong_do_duoc():
    s = so_([G([M()], ung_vien=REC(UV()))], CHU_DE("A_20261201"), ck_cua_slug=CK)
    van = "\n".join(V.trang_vault(s, V.hang_cho_governor(s)))
    assert "## Nội tiết (1)" in van and "[[A_20261201]]" in van and "PMID 999" in van and "Cần bác sĩ kiểm chứng" in van
    assert "2026-12-12" not in van and "12/12/2026" not in van, "không in ngày đo (KN-11)"
    van_n = "\n".join(V.trang_vault(None, None))
    assert "⚪" in van_n and "KHÔNG có nghĩa là không có khoảng trống" in van_n
    s_x = V.dung_so([G([M()])], CHU_DE("A_20261201"), None, None, None, None, HOM_NAY)
    van_x = "\n".join(V.trang_vault(s_x, None))
    assert "tệp ứng viên không đọc được" in van_x and "sổ duyệt thẻ tuần không đọc được" in van_x
    assert "ảnh chụp đồng bộ ba nơi không đọc được" in van_x


# ───────────────────────────── nối vào xuat_obsidian (vault tạm) ─────────────────────────────
def _muc_dash(pmid, title, dec, grade, id_):
    return {"id": id_, "title": title, "source": "Nguồn", "org": "Tổ chức", "dateVersion": "2024", "design": "RCT",
            "population": "Người lớn", "gradeSource": "GRADE", "gradeLevel": grade, "decision": dec, "action": "Hành động",
            "references": ["TL"], "pmid": pmid, "pico": {"P": "người lớn", "I": "thuốc X", "C": "giả dược", "O": "tử vong"}}


def _dash(items):
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": "Điều trị A?", "updated": "2026-10-20"},
            "summary": {"conclusion": "K", "doNow": ["A"], "dontDo": ["B"], "redFlags": ["C"]}, "items": items,
            "etd": {"certainty": "Thấp"}}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


@pytest.fixture
def goc_vault(tmp_path, monkeypatch):
    if X.KT is None or X.VKT is None:
        pytest.skip("lớp khoảng trống/sổ vòng không nạp được")
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv(V.BIEN_CO, raising=False)
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A_20261201.html").write_text(_dash([
        _muc_dash("111", "Thuốc X giảm tử vong", "apply", "high", "ITEM-01"),
        _muc_dash("222", "Thuốc Y — chưa đủ chứng cứ", "notyet", "low", "ITEM-02")]), encoding="utf-8")
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    return goc, vault


KV = "WebDashboard_EBM_A.html|ITEM-02|PMID:222"     # chuỗi chủ đề = `lat_cat` (tên tệp bỏ ngày) — giữ qua các bản nối tiếp


def _chay(goc, vault, ap_dung=True):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    a.ap_dung, a.im = ap_dung, True
    return X.chay(a, BAY_GIO, lambda duong, g: {"ma": 0, "loi": [], "ly_do": ""})


def _anh_vault(vault):
    return {p.relative_to(vault).as_posix(): p.read_bytes() for p in vault.rglob("*") if p.is_file()}


def test_co_tat_vault_manifest_state_y_het_truoc(goc_vault, monkeypatch):
    goc, vault = goc_vault
    assert _chay(goc, vault) == 0
    assert not (vault / X.DUONG_VONG).exists() and not (goc / "state" / V.TEN_TEP).exists()
    assert "vong_khoang_trong" not in X.doc_manifest(vault)
    truoc = _anh_vault(vault)
    monkeypatch.setattr(X, "VKT", None)        # như trước khi có lớp này
    assert _chay(goc, vault) == 0
    assert _anh_vault(vault) == truoc, "cờ tắt ⇒ vault y hệt bản không có lớp vòng"
    monkeypatch.undo()
    monkeypatch.setenv("HOME", str(goc.parent / "home"))
    monkeypatch.setenv(V.BIEN_CO, "bat")
    cu_, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu_ is True and "sổ vòng khoảng trống chưa có" in vi_sao, "bật cờ ⇒ vault cũ cho tới khi có trang sổ"


def test_bat_co_dung_so_trang_va_chay_lai_khong_doi(goc_vault, monkeypatch):
    goc, vault = goc_vault
    monkeypatch.setenv(V.BIEN_CO, "bat")
    assert X.da_cu(vault, goc, BAY_GIO)[0] is True
    assert _chay(goc, vault) == 0
    so = json.loads((goc / "state" / V.TEN_TEP).read_text(encoding="utf-8"))
    assert so["schema"] == V.SCHEMA and KV in so["muc"]
    assert so["muc"][KV]["trang_thai"] == "phat_hien"
    assert so["muc"][KV]["chuyen_khoa"] == V.CHUA_CO_CAY, "vault tạm không có cây chuyên khoa EndNote ⇒ ⚪"
    assert (goc / "state" / V.TEN_TEP_HANG_CHO).is_file()
    trang = (vault / X.DUONG_VONG).read_text(encoding="utf-8")
    assert 'loai: "vong-khoang-trong"' in trang and "## ⚪ Chưa có cây chuyên khoa EndNote" in trang
    assert X.doc_manifest(vault)["vong_khoang_trong"]["van_tay"] == X.van_tay_vong(goc)
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    truoc = _anh_vault(vault)
    st = {p.name: p.read_bytes() for p in (goc / "state").iterdir()}
    mt = {p.name: p.stat().st_mtime_ns for p in (goc / "state").iterdir()}
    assert _chay(goc, vault) == 0
    assert _anh_vault(vault) == truoc and {p.name: p.read_bytes() for p in (goc / "state").iterdir()} == st, "KN-11"
    assert {p.name: p.stat().st_mtime_ns for p in (goc / "state").iterdir()} == mt, "nội dung không đổi ⇒ không chạm tệp"


def test_so_duyet_doi_lam_vault_cu_va_nang_da_duyet(goc_vault, monkeypatch):
    goc, vault = goc_vault
    monkeypatch.setenv(V.BIEN_CO, "bat")
    (goc / "state").mkdir()
    uv = {"phien_ban": 1, "do_luc": "2026-12-12", "ket": {"PMID:222": {"do_duoc": True, "do_luc": "2026-12-12", "ung_vien": [
        {"pmid": "999", "nam": 2026, "loai": "Phân tích gộp", "tieu_de": "Drug Y", "tap_chi": "J", "khop": ["drug"], "rut": UV_OK}]}}}
    (goc / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps(uv), encoding="utf-8")
    assert _chay(goc, vault) == 0
    assert json.loads((goc / "state" / V.TEN_TEP).read_text(encoding="utf-8"))["muc"][KV]["trang_thai"] == "co_ung_vien"
    (goc / "queue").mkdir()
    (goc / "queue" / "tuan-2026-W50.md").write_text("**[W50-01] Thuốc Y**\nNguồn: PMID 999\n", encoding="utf-8")
    (goc / "state" / "duyet-the-tuan.jsonl").write_text(json.dumps({"the": "W50-01", "quyet_dinh": "ap_dung"}) + "\n", encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu is True and "vòng khoảng trống" in vi_sao
    assert _chay(goc, vault) == 0
    assert json.loads((goc / "state" / V.TEN_TEP).read_text(encoding="utf-8"))["muc"][KV]["trang_thai"] == "da_duyet"
    assert "bác sĩ đã duyệt" in (vault / X.DUONG_VONG).read_text(encoding="utf-8")
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    (goc / "queue" / "tuan-2026-W51.md").write_text("**[W51-01] Thuốc Z**\nNguồn: PMID 777\n", encoding="utf-8")
    assert X.da_cu(vault, goc, BAY_GIO)[0] is True, "gói tuần mới (chỉ queue/ đổi) ⇒ vault cũ"


def test_ban_noi_tiep_trong_vault_tam_la_da_lap(goc_vault, monkeypatch):
    goc, vault = goc_vault
    monkeypatch.setenv(V.BIEN_CO, "bat")
    assert _chay(goc, vault) == 0
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A_20261210.html").write_text(_dash([
        _muc_dash("111", "Thuốc X giảm tử vong", "apply", "high", "ITEM-01"),
        _muc_dash("444", "Thuốc Y — RCT mới", "apply", "high", "ITEM-02")]), encoding="utf-8")
    assert _chay(goc, vault) == 0
    r = json.loads((goc / "state" / V.TEN_TEP).read_text(encoding="utf-8"))["muc"][KV]
    assert r["trang_thai"] == "da_lap" and r["slug_lap"].endswith("A_20261210")


def test_chay_kho_khong_ghi_state(goc_vault, monkeypatch):
    goc, vault = goc_vault
    monkeypatch.setenv(V.BIEN_CO, "bat")
    assert _chay(goc, vault, ap_dung=False) == 0
    assert not (goc / "state" / V.TEN_TEP).exists() and not (goc / "state" / V.TEN_TEP_HANG_CHO).exists()


def test_may_khong_phai_may_chu_ha_chay_kho_khong_ghi_state(goc_vault, monkeypatch):
    goc, vault = goc_vault
    if X.MC is None:
        pytest.skip("không nạp được lớp máy chủ vault (nhóm A)")
    monkeypatch.setenv(V.BIEN_CO, "bat")

    class _Xet:
        duoc_ghi, chan, loi_co, thong_diep, trang_thai, may_chu, may_nay = False, False, "", "⚠ máy lạ", "may_la", {}, {}

    monkeypatch.setattr(X, "xet_may_chu", lambda v: _Xet())
    assert _chay(goc, vault) == 0
    assert not (goc / "state" / V.TEN_TEP).exists(), "lượt bị hạ xuống chạy khô không ghi state/"


# ───────────────────────────── giác quan hòm việc ─────────────────────────────
def test_giac_quan_tach_chua_bat_chet_va_do_duoc(tmp_path):
    env_bat = {V.BIEN_CO: "bat"}
    assert V.giac_quan(tmp_path, {}, tmp_path) == ([], ""), "cờ tắt ⇒ im lặng"
    assert V.giac_quan(tmp_path, env_bat, tmp_path) == ([], ""), "chưa có sổ ⇒ im lặng (chưa bật ≠ chết)"
    (tmp_path / "state").mkdir()
    (tmp_path / "state" / V.TEN_TEP).write_text("{hỏng", encoding="utf-8")
    ra, loi = V.giac_quan(tmp_path, env_bat, tmp_path)
    assert ra == [] and loi
    s1 = so_([G([M()])], CHU_DE("A_20261201"))
    h_thieu = {"chu_de": ["WebDashboard_EBM_A_20261210.html"], "khoa": "pmid:2", "trang_thai": "thieu_endnote"}
    s2 = so_([], CHU_DE("A_20261201", "A_20261210"), so_cu=s1, anh=ANH(h_thieu))
    V.ghi_nguyen_tu(tmp_path / "state" / V.TEN_TEP, s2)
    ra, loi = V.giac_quan(tmp_path, env_bat, tmp_path)
    assert loi == "" and len(ra) == 1 and ra[0][1] == "🛎" and "nap_endnote_chu_de.py --file EBM-Dashboards/" in ra[0][3]
    assert "--ap-dung" not in ra[0][3], "lệnh in ra chạy KHÔ — ghi EndNote chỉ ở phiên có người"
    s3 = so_([], CHU_DE("A_20261201", "A_20261210"), so_cu=s1)          # chưa có ảnh chụp ⇒ ⚪, không xếp việc nạp
    V.ghi_nguyen_tu(tmp_path / "state" / V.TEN_TEP, s3)
    assert V.giac_quan(tmp_path, env_bat, tmp_path) == ([], "")
    cd = CHU_DE("A_20261201")
    g2 = so_([G([M()], ung_vien=REC(do_luc="2026-12-12"))], cd, so_cu=so_([G([M()], ung_vien=REC(do_luc="2026-12-05"))], cd))
    V.ghi_nguyen_tu(tmp_path / "state" / V.TEN_TEP_HANG_CHO, V.hang_cho_governor(g2))
    ra, _ = V.giac_quan(tmp_path, env_bat, tmp_path)
    assert [x[1] for x in ra] == ["👤"] and "[DỰ THẢO]" in ra[0][2] and "G0" in ra[0][2]
    assert V.giac_quan(tmp_path, {}, tmp_path) == ([], ""), "cờ tắt ⇒ im lặng kể cả khi sổ/hàng chờ cũ còn trên đĩa"


def test_hom_viec_goi_giac_quan_vong_va_ghi_chet_khi_loi(monkeypatch):
    td = _nap("tu_de_xuat_viec_vkt_t", "tu_de_xuat_viec.py")

    class _Hong:
        @staticmethod
        def giac_quan(goc):
            return [], "sổ hỏng"

    class _No:
        @staticmethod
        def giac_quan(goc):
            raise RuntimeError("x")

    class _Tot:
        @staticmethod
        def giac_quan(goc):
            return [(2, "🛎", "việc", "lệnh")], ""

    td._GIAC_QUAN_CHET.clear()
    assert td.giac_quan_vong_khoang_trong(vkt=_Tot) == [(2, "🛎", "việc", "lệnh")]
    assert td.giac_quan_vong_khoang_trong(vkt=_Hong) == [] and any("vòng khoảng trống" in x for x in td._GIAC_QUAN_CHET)
    td._GIAC_QUAN_CHET.clear()
    assert td.giac_quan_vong_khoang_trong(vkt=_No) == [] and any("RuntimeError" in x for x in td._GIAC_QUAN_CHET)
    nguon = (REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    assert any(d.strip() == "de_xuat += giac_quan_vong_khoang_trong()" for d in nguon.splitlines()), "KN-05: hòm việc thật sự gọi"


def test_ck_theo_slug_cung_luat_ban_do_chuyen_khoa():
    mh = {"chuyen_khoa": [{"ten": "Tim mạch", "nhom": [{"lien": ["A", "B"]}, {"lien": ["A"]}]},
                          {"ten": "Nội tiết", "nhom": [{"lien": ["A"]}]},
                          {"ten": "Chưa xếp", "chua_xep": True, "nhom": [{"lien": ["C"]}]}]}
    assert X.ck_theo_slug(mh) == {"A": ["Nội tiết", "Tim mạch"], "B": ["Tim mạch"]}
    assert X.ck_theo_slug(None) == {}


def test_xuat_obsidian_main_that_su_noi_lop_vong():
    nguon = (REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8").splitlines()
    assert any(d.strip() == "vong = chuan_bi_vong(goc)" for d in nguon), "KN-05: _chay_chinh dựng đầu vào sổ"
    # 23/12/2026: lời gọi có thêm tham số «ten_goi» ở dòng kế ⇒ dòng này kết bằng dấu phẩy thay vì ngoặc đóng.
    assert any(d.strip() == "xung_dot=xung_dot, co_quet_xung_dot=MC is not None, vong=vong, nguon=lop_nguon," for d in nguon)
    assert any(d.strip() == "ten_goi=TI.doc_ten_goi(chu_ten_goi) if TI is not None else None)" for d in nguon)
    assert any(d.strip() == "VKT.ghi_nguyen_tu(goc / \"state\" / VKT.TEN_TEP, vong[\"so\"])" for d in nguon)
