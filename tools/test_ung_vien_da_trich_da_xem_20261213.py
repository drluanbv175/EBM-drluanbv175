"""Chốt ỨNG VIÊN KHOẢNG TRỐNG GIẢ: cờ «ĐÃ TRÍCH» + sổ «ĐÃ XEM» (13/12/2026).

Đo 13/12/2026 khi đọc 6 phiếu (7 ứng viên) của hàng chờ bản nối tiếp: hầu hết là ứng viên giả và không chỗ nào nhớ kết luận —
- APAGE 2026 PMID 41057234 đã trích ở ITEM-09 (`pmid`) và ITEM-13 (`references`) của Polyp dạ dày (bản 20261129) mà vẫn được trình
  là ứng viên mới cho ITEM-05/14;
- ESO/EANS 2025 PMID 40401775 đã nằm trong `references` của ITEM-14…21 BenhMachMauNao (bản 20261206);
- 43102106 (ViemGanB — lạc đề: HCV DAA thai kỳ), 42483679 (BeoPhi ITEM-21 — không đủ: trộn T2D với béo phì, không GRADE),
  41761267 · 42100257 (CKM ITEM-18 / DTD ITEM-08 — không đổi được khoảng trống nội tại SURPASS-CVOT).

Bất biến được chốt: ứng viên đã trích trong dashboard hiện hành KHÔNG vào phiếu và KHÔNG nâng `co_ung_vien` khi là ứng viên duy
nhất, nhưng VẪN HIỆN kèm nhãn «đã trích ở ITEM-xx»; ứng viên đã có kết luận ở MỌI khoá vòng không trình lại; bài/phiên bản mới
(PMID khác) vẫn trình; sổ hỏng ⇒ ⚪ không lọc, không ghi đè; CLI chạy thử mặc định, `--ghi` mới ghi, chạy lại không đổi; mọi nơi
tiêu thụ (hàng chờ bản nối tiếp · làn Chrome · sổ vòng · vault) đi qua MỘT luật `phan_ung_vien`.
Không mạng, dữ liệu giả dưới tmp_path.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_ung_vien_da_trich_da_xem_20261213.py
"""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


T = _nap("_tim_kt_da_xem", "tim_chung_cu_khoang_trong.py")
HCB = _nap("_hcb_da_xem", "hang_cho_ban_noi_tiep.py")
V = _nap("_vkt_da_xem", "vong_khoang_trong.py")
KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
LC = _nap("_lan_chrome_da_xem", "lan_chrome.py")
UV_OK = "✓ không phát hiện rút bài (tra 2026-12-13)"
HOM_NAY = dt.date(2026, 12, 13)

POLYP = "PolypDaDay_ChuyenSanRuotViemTeo_20261129"
POLYP_LC = "WebDashboard_EBM_VanDeCuThe_PolypDaDay_ChuyenSanRuotViemTeo.html"
MMN = "BenhMachMauNao_HopNhat_20261206"
MMN_LC = "WebDashboard_EBM_VanDeCuThe_BenhMachMauNao_HopNhat.html"
APAGE = ("Leung WK, Ang TL, Shah S, et al. Asian Pacific Association of Gastroenterology task force recommendations on surveillance "
         "for Helicobacter pylori associated gastric premalignant conditions. Gut. 2026;75(4):685-704. doi:10.1136/gutjnl-2025-335823. "
         "PMID 41057234.")
ACG = ("Morgan DR, Corral JE, Li D, et al. ACG Clinical Guideline: Diagnosis and Management of Gastric Premalignant Conditions. "
       "Am J Gastroenterol. 2025;120(4):709-737. PMID 40072510.")
ESO = ("Steiner T, et al. European Stroke Organisation (ESO) and European Association of Neurosurgical Societies (EANS) guideline on "
       "stroke due to spontaneous intracerebral haemorrhage. Eur Stroke J. 2025. PMID 40401775.")
AHA = "Greenberg SM, et al. 2022 Guideline for the Management of Spontaneous Intracerebral Hemorrhage. Stroke. 2022. PMID 35579034."

# Khoá vòng THẬT của bốn ca «đã xem» (state/vong-khoang-trong.json, đo 13/12/2026).
K_VGB1 = "WebDashboard_EBM_VanDeCuThe_ViemGanB_TienLuong_BenhKem_DoiTuongDacBiet.html|ITEM-22|PMID:42240959"
K_VGB2 = "WebDashboard_EBM_VanDeCuThe_ViemGanB_TiepCanChanDoan_DieuTri.html|ITEM-18|PMID:42240959"
K_BEO = "WebDashboard_EBM_VanDeCuThe_BeoPhi_BenhDongMac.html|ITEM-21|PMID:40960239"
K_CKM = "WebDashboard_EBM_VanDeCuThe_CKM_TimThanChuyenHoa.html|ITEM-18|PMID:41406444"
K_DTD = "WebDashboard_EBM_VanDeCuThe_DaiThaoDuong_ChanDoanDieuTriBienChung.html|ITEM-08|PMID:41406444"


def _than_ham(tep: str, ten: str) -> str:
    """Mã THI HÀNH của một hàm cấp tệp (ast.unparse — bỏ docstring và chú thích: chốt khớp mã chạy, không khớp chữ trong chú thích)."""
    cay = ast.parse((REPO / "tools" / tep).read_text(encoding="utf-8"))
    ham = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == ten)
    than = ham.body[1:] if (ham.body and isinstance(ham.body[0], ast.Expr) and isinstance(ham.body[0].value, ast.Constant)
                            and isinstance(ham.body[0].value.value, str)) else ham.body
    return "\n".join(ast.unparse(x) for x in than)


# ───────────────────────────── dữ liệu giả ─────────────────────────────
def it(id_, pmid="", refs=(), source=""):
    return {"id": id_, "title": "Mục %s" % id_, "pmid": pmid, "references": list(refs), "source": source}


def polyp_items():
    """Bản 20261129 của Polyp dạ dày (rút gọn đúng chỗ): ITEM-05/14 nguồn ACG; APAGE ở ITEM-09 (`pmid`) và ITEM-13 (`references`)."""
    ds = [it("ITEM-%02d" % i, pmid="4007251%d" % i) for i in range(1, 17)]
    ds[4] = it("ITEM-05", pmid="40072510", refs=[ACG])
    ds[8] = it("ITEM-09", pmid="41057234", refs=[APAGE])
    ds[12] = it("ITEM-13", pmid="40072510", refs=[ACG, APAGE])
    ds[13] = it("ITEM-14", pmid="40072510", refs=[ACG])
    return ds


def mmn_items():
    ds = [it("ITEM-%02d" % i, pmid="3557903%d" % (i % 10)) for i in range(1, 36)]
    for i in (14, 17, 21):
        ds[i - 1] = it("ITEM-%02d" % i, pmid="35579034", refs=[AHA, ESO])
    return ds


def chu_de_vong():
    return {POLYP: {"lat_cat": POLYP_LC, "hien_hanh": True, "tep": POLYP_LC.replace(".html", "_20261129.html"),
                    "items": polyp_items()},
            MMN: {"lat_cat": MMN_LC, "hien_hanh": True, "tep": MMN_LC.replace(".html", "_20261206.html"), "items": mmn_items()}}


def M(slug, idx, tieu_de="Giám sát dị sản ruột", pmid="40072510"):
    return KT.MucVao(slug=slug, idx=idx, tieu_de=tieu_de, dec="notyet", grade="low", khoa=("PMID", pmid))


def G(muc, khoa_nguon="PMID:40072510", hang=1):
    g = KT.KhoangTrong(khoa_gom="%s|%s#%d" % (khoa_nguon, muc[0].slug, muc[0].idx), loai=("chua_du",), muc=list(muc),
                       khoa_nguon=khoa_nguon)
    g.hang = hang
    return g


def UV(pmid, nam=2026, loai="Guideline", **kw):
    return dict({"pmid": pmid, "nam": nam, "loai": loai, "rut": UV_OK, "tieu_de": "T%s" % pmid, "tap_chi": "J"}, **kw)


def UVF(**ket):
    return {"phien_ban": 1, "do_luc": "2026-12-13", "ket": {k: {"do_duoc": True, "nam_goc": 2015, "do_luc": "2026-12-13",
                                                                  "ung_vien": list(v)} for k, v in ket.items()}}


def kts_that(*gs):
    """Khoảng trống đã gắn cờ trích + khoá vòng bằng ĐÚNG hàm của bộ tìm (luật khoá `vong_khoang_trong.phan_muc`)."""
    T.gan_trich_va_khoa(list(gs), chu_de_vong(), V.phan_muc)
    return list(gs)


def SO(*bo):
    """Sổ đã xem: mỗi phần tử (khoá vòng, PMID, kết luận, lý do)."""
    so = T.so_da_xem_rong()
    for k, p, kl, ly in bo:
        so, _ = T.them_da_xem(so, k, p, kl, ly, "2026-12-13")
    return so


# ───────────────────────────── ① PMID đã trích của một mục ─────────────────────────────
def test_pmid_trich_cua_muc_doc_pmid_references_source():
    assert T.pmid_trich_cua_muc(it("ITEM-13", pmid="40072510", refs=[ACG, APAGE])) == {"40072510", "41057234"}
    assert T.pmid_trich_cua_muc({"pmid": 41057234}) == {"41057234"}, "trường pmid kiểu số"
    assert T.pmid_trich_cua_muc({"source": "https://pubmed.ncbi.nlm.nih.gov/40401775/ · PMID: 35579034"}) == {"40401775", "35579034"}
    assert T.pmid_trich_cua_muc({"references": [{"text": "x", "ghi": ["PMID 123456"]}]}) == {"123456"}, "dict/danh sách lồng"
    assert T.pmid_trich_cua_muc({"references": ["PMCID PMC1234567", "PMCID: 7654321", "DOI 10.1/40401775"]}) == frozenset(), \
        "PMCID/DOI ≠ PMID (ranh giới từ «PMID»)"
    assert T.pmid_trich_cua_muc({"title": "PMID 999", "effectText": "PMID 888"}) == frozenset(), "chỉ pmid/source/references"
    assert T.pmid_trich_cua_muc(None) == frozenset()


def test_chi_muc_trich_theo_ma_muc_tat_dinh():
    ct = T.chi_muc_trich(polyp_items())
    assert ct["41057234"] == ["ITEM-09", "ITEM-13"]
    assert ct["40072510"] == ["ITEM-05", "ITEM-13", "ITEM-14"]
    assert T.chi_muc_trich([{"pmid": "7"}, "hỏng", {"id": "", "references": ["PMID 7"]}]) == {"7": ["#1", "#3"]}


def test_gan_trich_va_khoa_dung_luat_khoa_vong():
    g = kts_that(G([M(POLYP, 5), M(POLYP, 14)]))[0]
    assert g.khoa_vong == {"%s#5" % POLYP: "%s|ITEM-05|PMID:40072510" % POLYP_LC, "%s#14" % POLYP: "%s|ITEM-14|PMID:40072510" % POLYP_LC}
    assert g.da_trich[POLYP]["41057234"] == ["ITEM-09", "ITEM-13"] and set(g.da_trich) == {POLYP}
    assert KT.KhoangTrong(khoa_gom="x", loai=(), muc=[]).da_trich is None, "mặc định None = chưa đo (không suy ra «chưa trích»)"


def test_nap_kho_dung_chung_gan_co_trich():
    assert "gan_trich_va_khoa(kts, X.chu_de_vong(duoc, pb))" in _than_ham("tim_chung_cu_khoang_trong.py", "nap_kho_khoang_trong"), \
        "bộ nạp kho DÙNG CHUNG phải gắn cờ trích + khoá vòng — không thì hàng chờ/làn Chrome không lọc được gì"


# ───────────────────────────── ② luật phân loại một nguồn ─────────────────────────────
def test_phan_ung_vien_moi_da_trich_da_xem():
    ds = [UV("41057234"), UV("43000001"), UV("43102106")]
    trich = {"41057234": ["ITEM-09", "ITEM-13"]}
    so = SO(("k1", "43102106", "lac_de", "HCV DAA thai kỳ"))
    moi, cu, xem = T.phan_ung_vien(ds, trich, ["k1"], so)
    assert [u["pmid"] for u in moi] == ["43000001"]
    assert cu[0]["da_trich"] == ["ITEM-09", "ITEM-13"] and T.nhan_khong_trinh(cu[0]) == "đã trích ở ITEM-09, ITEM-13"
    assert xem[0]["da_xem"]["ket_luan"] == "lac_de" and "lạc đề — HCV DAA thai kỳ" in T.nhan_khong_trinh(xem[0])
    assert "da_trich" not in ds[0], "hàm THUẦN — không sửa ứng viên gốc"
    # chưa đo cờ trích / sổ ⚪ / không có khoá ⇒ không lọc gì (bất đối xứng: không giấu ứng viên khi không đo được)
    assert len(T.phan_ung_vien(ds, None, ["k1"], None)[0]) == 3
    assert len(T.phan_ung_vien(ds, None, [], so)[0]) == 3


def test_da_xem_chi_khi_moi_khoa_cua_khoang_trong_co_ket_luan():
    so = SO(("k5", "41057234", "da_trich", "đã ở ITEM-09/13"))
    assert T.phan_ung_vien([UV("41057234")], {}, ["k5", "k14"], so)[0], "một mục chưa xem ⇒ vẫn trình"
    so, _ = T.them_da_xem(so, "k14", "41057234", "da_trich", "đã ở ITEM-09/13", "2026-12-13")
    assert not T.phan_ung_vien([UV("41057234")], {}, ["k5", "k14"], so)[0]


def test_ban_cap_nhat_cua_bai_da_trich_van_la_bai_moi():
    """Dashboard trích bản cũ 20464758; ứng viên là bản hiện hành 23728670 (`thay_ban_cu`) ⇒ KHÔNG gắn cờ đã trích."""
    trich = T.chi_muc_trich([it("ITEM-01", pmid="20464758")])
    moi, cu, _ = T.phan_ung_vien([UV("23728670", thay_ban_cu="20464758")], trich, [], None)
    assert [u["pmid"] for u in moi] == ["23728670"] and not cu
    so = SO(("k", "20464758", "khong_du", "bản cũ"))
    assert T.phan_ung_vien([UV("23728670", thay_ban_cu="20464758")], None, ["k"], so)[0], "kết luận của bản cũ không chặn bản mới"


# ───────────────────────────── ③ hàng chờ bản nối tiếp (ca thật) ─────────────────────────────
def test_hang_cho_khong_trinh_apage_va_eso_da_trich():
    g_polyp = G([M(POLYP, 5), M(POLYP, 14)], hang=1)
    g_mmn = G([M(MMN, 21, tieu_de="Hạ huyết áp xuất huyết não", pmid="35579034")], khoa_nguon="PMID:35579034", hang=2)
    kts = kts_that(g_polyp, g_mmn)
    uv = UVF(**{"PMID:40072510": [UV("41057234")],
                "PMID:35579034": [UV("40975099", nam=2025, loai="Phân tích gộp"), UV("40401775", nam=2025)]})
    hc = HCB.lap_hang_cho(kts, uv, {}, None, T.so_da_xem_rong())
    assert [p["chu_de"] for p in hc["phieu"]] == [MMN], "Polyp chỉ có APAGE đã trích ⇒ KHÔNG lập phiếu"
    pm = [u["pmid"] for g in hc["phieu"][0]["khoang_trong"] for u in g["ung_vien"]]
    assert pm == ["40975099"] and hc["phieu"][0]["so_ung_vien"] == 1, "ESO/EANS 40401775 đã trích ⇒ không đếm là mới"
    kt = {(x["chu_de"], x["pmid"]): x["nhan"] for x in hc["ung_vien_khong_trinh"]}
    assert kt[(POLYP, "41057234")] == "đã trích ở ITEM-09, ITEM-13", "vẫn HIỆN kèm nhãn"
    assert kt[(MMN, "40401775")] == "đã trích ở ITEM-14, ITEM-17, ITEM-21"
    d = hc["dem"]
    assert d["ung_vien_da_trich"] == 2 and d["khoang_trong_co_ung_vien"] == 1 and d["khoang_trong_chi_ung_vien_cu"] == 1
    assert hc["so_da_xem"]["do_duoc"] is True


def test_hang_cho_khong_trinh_bon_ca_da_xem_nhung_trinh_bai_moi():
    """Bốn ca «đã xem» thật (khoá vòng thật) không trình lại; một bài MỚI cùng khoảng trống vẫn trình."""
    so = SO((K_VGB1, "43102106", "lac_de", "HCV DAA thai kỳ — khác bệnh"),
            (K_VGB2, "43102106", "lac_de", "HCV DAA thai kỳ — khác bệnh"),
            (K_BEO, "42483679", "khong_du", "trộn T2D với béo phì, không GRADE"),
            (K_CKM, "41761267", "khong_du", "không đổi được khoảng trống nội tại SURPASS-CVOT"),
            (K_CKM, "42100257", "khong_du", "không đổi được khoảng trống nội tại SURPASS-CVOT"),
            (K_DTD, "41761267", "khong_du", "không đổi được khoảng trống nội tại SURPASS-CVOT"),
            (K_DTD, "42100257", "khong_du", "không đổi được khoảng trống nội tại SURPASS-CVOT"))
    ca = [("VGB_A_20261105", K_VGB1, "PMID:42240959", ["43102106"]), ("VGB_B_20261107", K_VGB2, "PMID:42240959", ["43102106"]),
          ("BEO_20261212", K_BEO, "PMID:40960239", ["42483679"]), ("CKM_20261129", K_CKM, "PMID:41406444", ["41761267", "42100257"]),
          ("DTD_20261112", K_DTD, "PMID:41406444", ["41761267", "42100257"])]
    kts = []
    for i, (slug, k, nguon, _pm) in enumerate(ca, 1):
        g = G([M(slug, 1, pmid=nguon.split(":")[1])], khoa_nguon=nguon, hang=i)
        g.da_trich, g.khoa_vong = {slug: {}}, {"%s#1" % slug: k}
        kts.append(g)
    uv = UVF(**{"PMID:42240959": [UV("43102106", loai="Phân tích gộp", nam=2027)],
                "PMID:40960239": [UV("42483679", loai="Phân tích gộp")],
                "PMID:41406444": [UV("41761267", loai="Phân tích gộp"), UV("42100257", loai="Tổng quan hệ thống")]})
    hc = HCB.lap_hang_cho(kts, uv, {}, None, so)
    assert hc["phieu"] == [] and hc["dem"]["ung_vien_da_xem"] == 7 and hc["dem"]["khoang_trong_chi_ung_vien_cu"] == 5
    assert {x["pmid"] for x in hc["ung_vien_khong_trinh"]} == {"43102106", "42483679", "41761267", "42100257"}
    uv["ket"]["PMID:41406444"]["ung_vien"].append(UV("43200001", loai="Phân tích gộp", nam=2027))
    hc2 = HCB.lap_hang_cho(kts, uv, {}, None, so)
    assert sorted(p["chu_de"] for p in hc2["phieu"]) == ["CKM_20261129", "DTD_20261112"]
    assert {u["pmid"] for p in hc2["phieu"] for g in p["khoang_trong"] for u in g["ung_vien"]} == {"43200001"}, "bài mới vẫn trình"


def test_hang_cho_so_hong_khong_loc_va_bao_trang(capsys):
    g = G([M("BEO_20261212", 1, pmid="40960239")], khoa_nguon="PMID:40960239")
    g.da_trich, g.khoa_vong = {"BEO_20261212": {}}, {"BEO_20261212#1": K_BEO}
    hc = HCB.lap_hang_cho([g], UVF(**{"PMID:40960239": [UV("42483679", loai="Phân tích gộp")]}), {}, None, None)
    assert len(hc["phieu"]) == 1 and hc["so_da_xem"]["do_duoc"] is False
    HCB.in_bao_cao(HCB.danh_dau_toan_van(hc, (set(), set())), "CHẠY KHÔ", 1)
    assert "KHÔNG lọc ứng viên đã xem" in capsys.readouterr().out


def test_hang_cho_thieu_khoa_vong_cua_mot_muc_thi_van_trinh():
    """Khoảng trống hai mục; chỉ một mục có khoá vòng (mục kia không đo được) — kết luận ở mục có khoá KHÔNG được giấu ứng viên."""
    g = G([M(POLYP, 5), M(POLYP, 14)])
    g.da_trich, g.khoa_vong = {POLYP: {}}, {"%s#5" % POLYP: "k5"}
    hc = HCB.lap_hang_cho([g], UVF(**{"PMID:40072510": [UV("43300001")]}), {}, None, SO(("k5", "43300001", "lac_de", "x")))
    assert len(hc["phieu"]) == 1 and hc["dem"]["ung_vien_da_xem"] == 0


def test_hang_cho_khoang_trong_chua_gan_co_khong_loc():
    """kts không qua bộ nạp dùng chung (`da_trich` None) ⇒ đếm ⚪, KHÔNG giấu ứng viên."""
    g = G([M(POLYP, 5)])
    hc = HCB.lap_hang_cho([g], UVF(**{"PMID:40072510": [UV("41057234")]}), {}, None, T.so_da_xem_rong())
    assert len(hc["phieu"]) == 1 and hc["dem"]["khoang_trong_chua_gan_co_trich"] == 1


def test_lan_chrome_khong_dua_ung_vien_da_trich():
    kts = kts_that(G([M(POLYP, 5), M(POLYP, 14)]))
    uv = UVF(**{"PMID:40072510": [UV("41057234", doi="10.1136/gutjnl-2025-335823"), UV("43300001", doi="10.1/moi")]})
    hc = HCB.danh_dau_toan_van(HCB.lap_hang_cho(kts, uv, {}, None, T.so_da_xem_rong()), (set(), set()))
    assert [x["pmid"] for x in LC.dung_hang_cho_khoang_trong(hc)] == ["43300001"]
    assert "hc = hcb.danh_dau_toan_van(hcb.lap_hang_cho(kts, uv, tep, None, hcb._tim().doc_so_da_xem(goc)), " \
           "hcb.kho_toan_van(goc))" in _than_ham("lan_chrome.py", "_hang_cho_khoang_trong"), "làn Chrome phải đọc sổ đã xem"


# ───────────────────────────── ④ trạng thái co_ung_vien của sổ vòng ─────────────────────────────
def _so(kts, uv, da_xem=None, da_duyet=frozenset()):
    return V.dung_so(kts, chu_de_vong(), uv, set(da_duyet), None, None, HOM_NAY, da_xem=da_xem)


def test_vong_ung_vien_duy_nhat_da_trich_khong_la_co_ung_vien():
    g = G([M(POLYP, 5)])
    g.ung_vien = UVF(**{"PMID:40072510": [UV("41057234")]})["ket"]["PMID:40072510"]
    r = _so([g], {})["muc"]["%s|ITEM-05|PMID:40072510" % POLYP_LC]
    assert r["trang_thai"] == "phat_hien" and r["ung_vien"] == []
    assert r["ung_vien_khong_trinh"] == {"41057234": "đã trích ở ITEM-09, ITEM-13"}, "vẫn hiện kèm nhãn"
    assert r["ngay_tim_rong"] == ["2026-12-13"], "chỉ có ứng viên đã trích ⇒ lượt tìm tính là rỗng (G7)"
    g.ung_vien["ung_vien"].append(UV("43300001"))
    r = _so([g], {})["muc"]["%s|ITEM-05|PMID:40072510" % POLYP_LC]
    assert r["trang_thai"] == "co_ung_vien" and r["ung_vien"] == ["43300001"] and r["ngay_tim_rong"] == []


def test_vong_da_xem_va_da_duyet():
    g = G([M(MMN, 21, pmid="35579034")], khoa_nguon="PMID:35579034")
    g.ung_vien = {"do_duoc": True, "do_luc": "2026-12-13", "ung_vien": [UV("40975099")]}
    k = "%s|ITEM-21|PMID:35579034" % MMN_LC
    so = SO((k, "40975099", "lac_de", "khác bệnh"))
    r = _so([g], {}, da_xem=so)["muc"][k]
    assert r["trang_thai"] == "phat_hien" and r["ung_vien_khong_trinh"]["40975099"].startswith("đã xem: lạc đề")
    assert _so([g], {}, da_xem=so, da_duyet={"40975099"})["muc"][k]["trang_thai"] == "da_duyet", "bác sĩ duyệt thắng"
    s = _so([g], {}, da_xem=None)
    assert s["muc"][k]["trang_thai"] == "co_ung_vien" and s["da_xem_do_duoc"] is False
    assert "sổ ứng viên đã xem" in "\n".join(V.trang_vault(s, None)), "sổ ⚪ phải hiện trên trang vault"
    assert "không trình: PMID 40975099" in "\n".join(V.trang_vault(_so([g], {}, da_xem=so), None))


def test_xuat_obsidian_noi_so_da_xem_vao_so_vong_va_van_tay(tmp_path):
    X = _nap("_xo_da_xem", "xuat_obsidian.py")
    assert "'da_xem': VKT.doc_so_da_xem(Path(goc))}" in _than_ham("xuat_obsidian.py", "chuan_bi_vong")
    assert "da_xem=vong.get('da_xem')" in _than_ham("xuat_obsidian.py", "trang_vong")
    (tmp_path / "state").mkdir()
    a = X.van_tay_vong(tmp_path)
    T.ghi_so_da_xem(tmp_path, SO(("k", "1", "lac_de", "x")))
    assert X.van_tay_vong(tmp_path) != a, "sổ đã xem đổi ⇒ vault vòng cũ, phải làm mới"


# ───────────────────────────── ⑤ sổ + CLI ─────────────────────────────
def test_doc_so_vang_rong_hong_none(tmp_path):
    assert T.doc_so_da_xem(tmp_path)["muc"] == {}
    (tmp_path / "state").mkdir()
    for xau in ("{hỏng", json.dumps({"schema": "khac", "muc": {}}),
                json.dumps({"schema": T.SCHEMA_DA_XEM, "muc": {"k": {"1": {"ket_luan": "ap_dung"}}}}),
                json.dumps({"schema": T.SCHEMA_DA_XEM, "muc": {"k": {"10.1/x": {"ket_luan": "lac_de"}}}})):
        T.duong_so_da_xem(tmp_path).write_text(xau, encoding="utf-8")
        assert T.doc_so_da_xem(tmp_path) is None, xau


def test_them_da_xem_khong_doi_khi_trung_va_tu_choi_ket_luan_la():
    so, mt = T.them_da_xem(T.so_da_xem_rong(), K_BEO, "42483679", "khong_du", "  trộn T2D\n với béo phì ", "2026-12-13", "Tiêu đề")
    assert mt == "mới: khong_du" and so["muc"][K_BEO]["42483679"] == {"ket_luan": "khong_du", "ly_do": "trộn T2D với béo phì",
                                                                        "ngay": "2026-12-13", "tieu_de": "Tiêu đề"}
    so2, mt2 = T.them_da_xem(so, K_BEO, "42483679", "khong_du", "trộn T2D với béo phì", "2026-12-20")
    assert mt2 == "" and so2 == so, "cùng kết luận + lý do ⇒ không đổi (giữ ngày cũ)"
    assert T.them_da_xem(so, K_BEO, "42483679", "lac_de", "x", "2026-12-20")[1] == "khong_du → lac_de"
    with pytest.raises(ValueError):
        T.them_da_xem(so, K_BEO, "42483679", "ap_dung", "x", "2026-12-20")


def _kho_gia(kts):
    return lambda goc, cu: (kts, frozenset(), 1, None)


def _goc_co_ung_vien(tmp_path, uv):
    (tmp_path / "state").mkdir(exist_ok=True)
    (tmp_path / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps(uv), encoding="utf-8")
    return tmp_path


def test_cli_chay_thu_khong_ghi_roi_ghi_roi_chay_lai_khong_doi(tmp_path, capsys):
    kts = kts_that(G([M(POLYP, 5), M(POLYP, 14)]))
    goc = _goc_co_ung_vien(tmp_path, UVF(**{"PMID:40072510": [UV("41057234")]}))
    tep = T.duong_so_da_xem(goc)
    ma = T.lenh_da_xem(goc, ["41057234"], "da_trich", "đã ở ITEM-09/13", [], "polyp", "", False, HOM_NAY, _kho_gia(kts))
    assert ma == 0 and not tep.exists(), "chạy thử mặc định — KHÔNG ghi"
    assert T.lenh_da_xem(goc, ["41057234"], "da_trich", "đã ở ITEM-09/13", [], "polyp", "", True, HOM_NAY, _kho_gia(kts)) == 0
    so = json.loads(tep.read_text(encoding="utf-8"))
    assert sorted(so["muc"]) == ["%s|ITEM-05|PMID:40072510" % POLYP_LC, "%s|ITEM-14|PMID:40072510" % POLYP_LC]
    assert so["muc"]["%s|ITEM-05|PMID:40072510" % POLYP_LC]["41057234"]["tieu_de"] == "T41057234"
    truoc = tep.read_bytes()
    assert T.lenh_da_xem(goc, ["41057234"], "da_trich", "đã ở ITEM-09/13", [], "", "", True, HOM_NAY, _kho_gia(kts)) == 0
    assert tep.read_bytes() == truoc, "chạy lại cùng kết luận ⇒ 0 đổi"
    assert T.lenh_da_xem(goc, ["41057234"], "lac_de", "x", [], "", "ITEM-14", True, HOM_NAY, _kho_gia(kts)) == 0
    so = json.loads(tep.read_text(encoding="utf-8"))
    assert so["muc"]["%s|ITEM-14|PMID:40072510" % POLYP_LC]["41057234"]["ket_luan"] == "lac_de"
    assert so["muc"]["%s|ITEM-05|PMID:40072510" % POLYP_LC]["41057234"]["ket_luan"] == "da_trich", "lọc --item chỉ đổi mục đó"


def test_cli_tu_choi_tham_so_sai_so_hong_va_khong_thay_khoa(tmp_path):
    kts = kts_that(G([M(POLYP, 5)]))
    goc = _goc_co_ung_vien(tmp_path, UVF(**{"PMID:40072510": [UV("41057234")]}))
    assert T.lenh_da_xem(goc, ["41057234"], "ap_dung", "x", [], "", "", True, HOM_NAY, _kho_gia(kts)) == 2
    assert T.lenh_da_xem(goc, ["41057234"], "lac_de", "  ", [], "", "", True, HOM_NAY, _kho_gia(kts)) == 2, "phải có lý do"
    assert T.lenh_da_xem(goc, ["10.1/x"], "lac_de", "x", [], "", "", True, HOM_NAY, _kho_gia(kts)) == 2
    assert T.lenh_da_xem(goc, ["49999999"], "lac_de", "x", [], "", "", True, HOM_NAY, _kho_gia(kts)) == 3, "không là ứng viên"
    assert T.lenh_da_xem(goc, ["41057234"], "lac_de", "x", [], "MachMauNao", "", True, HOM_NAY, _kho_gia(kts)) == 3
    assert not T.duong_so_da_xem(goc).exists()
    T.duong_so_da_xem(goc).write_text("{hỏng", encoding="utf-8")
    assert T.lenh_da_xem(goc, ["41057234"], "lac_de", "x", [], "", "", True, HOM_NAY, _kho_gia(kts)) == 2
    assert T.duong_so_da_xem(goc).read_text(encoding="utf-8") == "{hỏng", "sổ hỏng KHÔNG bị ghi đè"


def test_cli_khoa_vong_chi_dinh_khong_nap_kho(tmp_path):
    goc = _goc_co_ung_vien(tmp_path, UVF(**{"PMID:40960239": [UV("42483679")]}))

    def cam(*_a):
        raise AssertionError("đã chỉ định khoá vòng thì không nạp kho")

    assert T.lenh_da_xem(goc, ["42483679"], "khong_du", "trộn T2D với béo phì", [K_BEO], "", "", True, HOM_NAY, cam) == 0
    assert T.doc_so_da_xem(goc)["muc"][K_BEO]["42483679"]["tieu_de"] == "T42483679"


def test_main_dinh_tuyen_da_xem(monkeypatch, tmp_path):
    goi = {}
    monkeypatch.setattr(T, "lenh_da_xem", lambda *a, **k: goi.setdefault("a", a) and 0)
    assert T.main(["--goc", str(tmp_path), "--da-xem", "42483679", "--ket-luan", "khong_du", "--ly-do", "x",
                   "--khoa-vong", K_BEO, "--ghi"]) == 0
    a = goi["a"]
    assert a[1] == ["42483679"] and a[2] == "khong_du" and a[4] == [K_BEO] and a[7] is True
