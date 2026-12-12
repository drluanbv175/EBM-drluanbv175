# -*- coding: utf-8 -*-
"""G4 đề xuất watchlist cho khoảng trống ⛔/⚖ + G5 hàng chờ bản nối tiếp (12/12/2026) — dữ liệu GIẢ, không mạng.

Bác sĩ 12/12/2026: «…với các khoảng trống cũng phải tự động hoàn thiện giúp tôi…» · «Ghép G vào». Bộ test khoá:
- G4: chủ đề có ⛔/⚖ mà KHÔNG mục watchlist nào canh ⇒ có đề xuất; chủ đề đã canh / bản tin gộp / đã có đề xuất chờ ⇒ không;
  đề xuất qua được hàm kiểm của `ap_dung_de_xuat_watchlist` (và chính công cụ đó chấp nhận ở chạy khô khi đã đo sản lượng);
  `watchlist.json` không đổi một byte; chỉ thêm khoá riêng, khoá khác giữ nguyên; chạy lại 0 đổi; tệp nguồn thiếu ⇒ ⚪.
- G5: phiếu chỉ lấy SR/MA/guideline MỚI HƠN nguồn và rút bài ✓; `tran_ngan_sach` null «chờ bác sĩ đặt»; không chạy agent
  (không tiến trình con, không mạng); chạy lại 0 đổi, giữ trần bác sĩ đã đặt; tệp ứng viên thiếu ⇒ ⚪, không «0 phiếu».
"""
from __future__ import annotations

import copy
import json
import socket
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ap_dung_de_xuat_watchlist as A  # noqa: E402
import cap_nhat_thang_thu_muc_endnote as CN  # noqa: E402
import de_xuat_watchlist_khoang_trong as G  # noqa: E402
import hang_cho_ban_noi_tiep as H  # noqa: E402

KT = G._kt()

TEP = {
    "AlphaBenh_TongHop_20261201": "WebDashboard_EBM_VanDeCuThe_AlphaBenh_TongHop_20261201.html",
    "BetaBenh_20261201": "WebDashboard_EBM_VanDeCuThe_BetaBenh_20261201.html",
    "GammaBenh_20261201": "WebDashboard_EBM_VanDeCuThe_GammaBenh_20261201.html",
    "Uptodate_20261201": "WebDashboard_EBM_Uptodate_20261201.html",
    "DeltaBenh_20261201": "WebDashboard_EBM_VanDeCuThe_DeltaBenh_20261201.html",
}
CHI_TIET = {
    "AlphaBenh_TongHop_20261201": {"cau_hoi": "Bệnh Alpha — điều trị ngoại trú", "source": {
        1: "Nguyen A, Tran B, et al. Finerenone and kidney outcomes in diabetic kidney disease. N Engl J Med. 2020",
        2: "Am J Respir Crit Care Med 2025 (phân tích RCT)"}},
    "GammaBenh_20261201": {"cau_hoi": "Bệnh Gamma", "source": {1: "Gamma Study Group. Colchicine after myocardial "
                                                                  "infarction in older adults. Lancet. 2024"}},
    "DeltaBenh_20261201": {"cau_hoi": "Bệnh Delta", "source": {1: "Tạp chí Y học 2025 — nghiên cứu trong nước"}},
}
WL_BAT = "Beta — điều trị"
WL_TAT = "Gamma — đã tắt"


def _muc(slug, idx, dec, grade, pmid, tieu_de="Mục giả"):
    return KT.MucVao(slug=slug, idx=idx, tieu_de=tieu_de, dec=dec, grade=grade, khoa=("PMID", pmid) if pmid else None)


def _kts(ung_vien=None):
    cds = [
        KT.ChuDeVao(slug="AlphaBenh_TongHop_20261201", cau_hoi="Alpha", muc=(
            _muc("AlphaBenh_TongHop_20261201", 1, "notyet", "low", "111", "Thuốc X cho bệnh Alpha"),
            _muc("AlphaBenh_TongHop_20261201", 2, "consider", "vlow", "222"),
            _muc("AlphaBenh_TongHop_20261201", 3, "apply", "high", "333"))),
        KT.ChuDeVao(slug="BetaBenh_20261201", cau_hoi="Beta", muc=(_muc("BetaBenh_20261201", 1, "consider", "low", "444"),)),
        KT.ChuDeVao(slug="GammaBenh_20261201", cau_hoi="Gamma", muc=(_muc("GammaBenh_20261201", 1, "notyet", "low", "555"),)),
        KT.ChuDeVao(slug="Uptodate_20261201", cau_hoi="Bản tin", muc=(_muc("Uptodate_20261201", 1, "notyet", "low", "666"),)),
        KT.ChuDeVao(slug="DeltaBenh_20261201", cau_hoi="Delta", muc=(_muc("DeltaBenh_20261201", 1, "notyet", "low", "777"),)),
    ]
    return KT.gom_khoang_trong(cds, {}, ung_vien)


def _du(**doi):
    p = Path("x.html")
    du = {"watchlist": [WL_BAT], "watchlist_tat_ca": [WL_BAT, WL_TAT],
          "muc": {"BetaBenh": WL_BAT, "GammaBenh": WL_TAT}, "khong_can": {"Uptodate": "bản tin gộp"},
          "theo_goc": {"AlphaBenh": [("20261201", "AlphaBenh_TongHop", p)], "BetaBenh": [("20261201", "BetaBenh", p)],
                       "GammaBenh": [("20261201", "GammaBenh", p)], "Uptodate": [("20261201", "Uptodate", p)],
                       "DeltaBenh": [("20261201", "DeltaBenh", p)]}, "loi": []}
    du.update(doi)
    return du


def _uv():
    return {"do_luc": "2026-12-05", "phien_ban": 1, "ket": {
        "PMID:111": {"do_duoc": True, "do_luc": "2026-12-05", "nam_goc": 2019, "so_lac": 0, "cau_tim": "",
                     "tieu_de_goc": "Sodium glucose cotransporter inhibitors and heart failure hospitalization in older adults",
                     "ung_vien": [
                         {"pmid": "9001", "loai": "Tổng quan hệ thống", "nam": 2024, "tap_chi": "J1", "tieu_de": "SR mới",
                          "tuyen": "tong_quan", "rut": "✓ không phát hiện rút bài (tra 2026-12-05)"},
                         {"pmid": "9002", "loai": "Phân tích gộp", "nam": 2018, "tap_chi": "J2", "tieu_de": "MA cũ hơn nguồn",
                          "tuyen": "tong_quan", "rut": "✓ không phát hiện rút bài (tra 2026-12-05)"},
                         {"pmid": "9003", "loai": "Guideline", "nam": 2025, "tap_chi": "J3", "tieu_de": "Guideline chưa kiểm rút",
                          "tuyen": "tong_quan", "rut": "⚠️ chưa kiểm rút bài"},
                         {"pmid": "9004", "loai": "RCT", "nam": 2025, "tap_chi": "J4", "tieu_de": "RCT mới",
                          "tuyen": "rct", "rut": "✓ không phát hiện rút bài (tra 2026-12-05)"},
                         {"pmid": "9005", "loai": "Phân tích gộp", "nam": 2019, "tap_chi": "J5", "tieu_de": "MA cùng năm nguồn",
                          "tuyen": "tong_quan", "rut": "✓ không phát hiện rút bài (tra 2026-12-05)"},
                         {"pmid": "9006", "loai": "Guideline", "nam": 2026, "tap_chi": "J6", "tieu_de": "Guideline mới",
                          "tuyen": "tu_khoa", "rut": "✓ không phát hiện rút bài (tra 2026-12-05)"},
                     ]},
        "PMID:444": {"do_duoc": True, "do_luc": "2026-12-05", "nam_goc": 2021, "so_lac": 0, "cau_tim": "",
                     "tieu_de_goc": "Beta", "ung_vien": [
                         {"pmid": "9101", "loai": "RCT", "nam": 2025, "tap_chi": "J", "tieu_de": "RCT", "tuyen": "rct",
                          "rut": "✓ không phát hiện rút bài (tra 2026-12-05)"}]},
        "PMID:555": {"do_duoc": False, "ly_do": "NCBI không trả lời", "ung_vien": []},
    }}


def _lap(de_xuat_cu=None, du=None, uv="mac_dinh"):
    uv = _uv() if uv == "mac_dinh" else uv
    return G.lap_de_xuat(_kts(uv), TEP, du or _du(), de_xuat_cu, uv, lambda s: CHI_TIET.get(s, {}))


def _bo_tep(goc: Path, dx: dict | None = None) -> dict:
    d = goc / "EBM-Dashboards"
    d.mkdir(parents=True, exist_ok=True)
    wl = {"_updated": "2026-12-01", "topics": [{"topic": WL_BAT, "query": "beta", "active": True, "queries": []},
                                               {"topic": WL_TAT, "query": "gamma", "active": False}]}
    gs = {"_about": "ánh xạ", "muc": {"BetaBenh": WL_BAT, "GammaBenh": WL_TAT}, "khong_can": {"Uptodate": "bản tin gộp"}}
    dx = dx if dx is not None else {"_about": "đợt cũ", "topics": [{"topic": "Cũ", "queries": []}],
                                    A.KHOA_THU_MUC: {"thang": "2026-12", "chu_de": []}}
    ps = {}
    for ten, v in (("watchlist.json", wl), ("giam-sat-chu-de.json", gs), ("watchlist.de-xuat.json", dx)):
        (d / ten).write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        ps[ten] = d / ten
    return ps


def _gia_nap(monkeypatch, uv="mac_dinh", du=None):
    uv = _uv() if uv == "mac_dinh" else uv
    monkeypatch.setattr(G, "thu_thap", lambda goc: (_kts(uv), dict(TEP), uv, None))
    monkeypatch.setattr(G, "nap_du_lieu_doi_chieu", lambda goc: du or _du())
    monkeypatch.setattr(G, "doc_chi_tiet_that", lambda goc, tep: (lambda s: CHI_TIET.get(s, {})))
    monkeypatch.setattr(H, "thu_thap", lambda goc: (_kts(uv), dict(TEP), uv, None))


# ───────────────────────────── G4 ─────────────────────────────
def test_hang_so_khop_giua_cac_cong_cu():
    assert G.KHOA == A.KHOA_KHOANG_TRONG and G.KHOA_THU_MUC == A.KHOA_THU_MUC == CN.KHOA_DE_XUAT
    assert G.TT_CHUA_SOAN == A.TT_CHUA_SOAN == CN.TT_CHUA_SOAN and G.TT_DA_AP_DUNG == A.TT_DA_AP_DUNG
    assert tuple(t[0] for t in G.TANG) == A.BO_TANG_CHUAN
    T = G._tim()
    for pt in (["Systematic Review"], ["Meta-Analysis"], ["Practice Guideline"]):
        assert T._loai_tong_quan(pt) in H.LOAI_NHAN


def test_kt_chua_canh_co_de_xuat_chu_de_da_canh_khong():
    kq = _lap()
    goc_dx = [m["chu_de_goc"] for m in kq["de_xuat"]]
    assert "AlphaBenh" in goc_dx                                   # ⛔/⚖ mà không mục watchlist nào canh
    assert "BetaBenh" not in goc_dx                                # đã canh bằng mục đang bật
    assert [x["slug"] for x in kq["da_canh"]] == ["BetaBenh_20261201"]
    assert "Uptodate" not in goc_dx and [x["slug"] for x in kq["khong_can"]] == ["Uptodate_20261201"]
    # ánh xạ trỏ mục ĐANG TẮT ⇒ chưa canh, nhưng KHÔNG soạn chủ đề mới (ap_dung sẽ từ chối đổi ánh xạ) — chỉ báo bật lại
    assert "GammaBenh" not in goc_dx and kq["muc_tat"] == ["GammaBenh"]
    assert any("không bật" in x["ly_do"] for x in kq["chua_canh"] if x["goc"] == "GammaBenh")
    alpha = next(m for m in kq["de_xuat"] if m["chu_de_goc"] == "AlphaBenh")
    assert alpha["nhan"] == "chờ bác sĩ duyệt" and alpha["trang_thai"] == G.TT_DA_SOAN
    assert {x["nguon"] for x in alpha["khoang_trong"]} == {"PMID:111", "PMID:222"}    # mục apply/high không phải khoảng trống
    assert kq["so_khoang_trong"] == 6 and kq["so_chua_canh"] == 3 and len(kq["de_xuat"]) == 2


def test_tieu_de_pubmed_uu_tien_roi_moi_toi_source():
    alpha = next(m for m in _lap()["de_xuat"] if m["chu_de_goc"] == "AlphaBenh")
    kt = {x["nguon"]: x for x in alpha["khoang_trong"]}
    assert kt["PMID:111"]["nguon_tu_chu_de"].startswith("tiêu đề PubMed")
    assert kt["PMID:111"]["tu_chu_de"][:2] == ["sodium", "glucose"]
    assert kt["PMID:222"]["tu_chu_de"] == [] and kt["PMID:222"]["nguon_tu_chu_de"].startswith("⚪")
    du = _du(muc={"BetaBenh": WL_BAT})                              # Gamma chưa khai ánh xạ ⇒ có đề xuất
    gamma = next(m for m in _lap(du=du)["de_xuat"] if m["chu_de_goc"] == "GammaBenh")
    assert gamma["khoang_trong"][0]["nguon_tu_chu_de"].startswith("đoạn tiêu đề trong trường source")
    assert "colchicine*[tiab]" in gamma["queries"][0]["query"]


@pytest.mark.parametrize("src, mong", [
    ("Bakris GL, Agarwal R, Anker SD, Pitt B, et al. Effect of Finerenone on Chronic Kidney Disease Outcomes in Type 2 "
     "Diabetes. N Engl J Med. 2020;383(23):2219-2229", "Effect of Finerenone on Chronic Kidney Disease Outcomes in Type 2 Diabetes"),
    ("ASGE Standards of Practice Committee. ASGE guideline on the role of endoscopy in the evaluation and management of "
     "choledocholithiasis. Gastrointest Endosc. 2019",
     "ASGE guideline on the role of endoscopy in the evaluation and management of choledocholithiasis"),
    ("Singh D và cộng sự. Am J Respir Crit Care Med. 2025 (phân tích RCT pha 3 ETHOS)", None),
    ("Earley CJ, et al. Sleep 2024", None),
    ("", None),
])
def test_tieu_de_tu_source(src, mong):
    assert G.tieu_de_tu_source(src) == mong


def test_de_xuat_qua_ham_kiem_cua_ap_dung_de_xuat_watchlist():
    kq = _lap()
    da_soan = [m for m in kq["de_xuat"] if m["trang_thai"] == G.TT_DA_SOAN]
    assert da_soan
    khung = {"queries": [{"tang": t} for t in A.BO_TANG_CHUAN]}
    for m in da_soan:
        assert A.kiem_tung_chu_de(khung, m) == [], m["chu_de_goc"]
        moi = next(t for t in m["queries"] if t["tang"] == A.TANG_MOI)
        assert moi["datetype"] == "edat" and moi["loc_thiet_ke"] is False
    wl = {"topics": [{"topic": WL_BAT, "active": True}, {"topic": WL_TAT, "active": False}]}
    gs = {"muc": {"BetaBenh": WL_BAT, "GammaBenh": WL_TAT}}
    dx = {A.KHOA_KHOANG_TRONG: {"chu_de": copy.deepcopy(kq["de_xuat"])}}
    them, loi, bo_qua = A.lap_ke_hoach_thu_muc(wl, dx, gs, "", A.KHOA_KHOANG_TRONG)
    # chưa đo sản lượng ⇒ chính công cụ từ chối — đúng thiết kế (không trình bác sĩ thứ chưa đo)
    assert loi and all("chưa có số đo sản lượng" in x for x in loi)
    for m in dx[A.KHOA_KHOANG_TRONG]["chu_de"]:
        m["san_luong_90_ngay"] = {"tong": 40, "do_luc": "2026-12-12"}
    them, loi, bo_qua = A.lap_ke_hoach_thu_muc(wl, dx, {"muc": {"BetaBenh": WL_BAT}}, "", A.KHOA_KHOANG_TRONG)
    assert loi == [] and {x["chu_de_goc"] for x in them} == {m["chu_de_goc"] for m in da_soan}
    assert any("chưa soạn truy vấn" in x for x in bo_qua)          # DeltaBenh: không có tiêu đề tiếng Anh


def test_khong_tieu_de_tieng_anh_thi_chua_soan_khong_bia_truy_van():
    delta = next(m for m in _lap()["de_xuat"] if m["chu_de_goc"] == "DeltaBenh")
    assert delta["trang_thai"] == A.TT_CHUA_SOAN and delta["queries"] is None and delta["query"] is None


def test_chu_de_da_co_de_xuat_dang_cho_khong_de_xuat_trung():
    cu = {A.KHOA_THU_MUC: {"chu_de": [{"chu_de_goc": "AlphaBenh", "trang_thai": "DA_SOAN"},
                                      {"chu_de_goc": "DeltaBenh", "trang_thai": A.TT_DA_AP_DUNG}]}}
    kq = _lap(de_xuat_cu=cu)
    assert kq["da_co_de_xuat"] == ["AlphaBenh"]
    assert "AlphaBenh" not in [m["chu_de_goc"] for m in kq["de_xuat"]]
    assert "DeltaBenh" in [m["chu_de_goc"] for m in kq["de_xuat"]]   # đề xuất cũ đã áp dụng không chặn


def test_tep_nguon_thieu_la_khong_doi_chieu_khong_phai_0(tmp_path, monkeypatch, capsys):
    kq = _lap(du=_du(loi=["watchlist.json: FileNotFoundError"]))
    assert kq["so_chua_canh"] is None and kq["de_xuat"] is None and kq["loi"]
    _gia_nap(monkeypatch, du=_du(loi=["watchlist.json: FileNotFoundError"]))
    ps = _bo_tep(tmp_path)
    truoc = ps["watchlist.de-xuat.json"].read_bytes()
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 2
    out = capsys.readouterr().out
    assert "KHÔNG ĐỐI CHIẾU ĐƯỢC" in out and "CHƯA CANH 0" not in out
    assert ps["watchlist.de-xuat.json"].read_bytes() == truoc


def test_watchlist_json_khong_doi_mot_byte(tmp_path, monkeypatch):
    _gia_nap(monkeypatch)
    ps = _bo_tep(tmp_path)
    wl, gs = ps["watchlist.json"].read_bytes(), ps["giam-sat-chu-de.json"].read_bytes()
    assert G.main(["--goc", str(tmp_path)]) == 0                         # chạy khô: không ghi gì
    assert ps["watchlist.de-xuat.json"].read_text(encoding="utf-8").count(G.KHOA) == 0
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 0
    assert ps["watchlist.json"].read_bytes() == wl and ps["giam-sat-chu-de.json"].read_bytes() == gs


def test_de_xuat_chi_them_khoa_rieng_giu_nguyen_khoa_khac_va_chay_lai_0_doi(tmp_path, monkeypatch, capsys):
    _gia_nap(monkeypatch)
    ps = _bo_tep(tmp_path)
    cu = json.loads(ps["watchlist.de-xuat.json"].read_text(encoding="utf-8"))
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 0
    moi = json.loads(ps["watchlist.de-xuat.json"].read_text(encoding="utf-8"))
    assert set(moi) == set(cu) | {G.KHOA} and all(moi[k] == v for k, v in cu.items())
    assert {m["chu_de_goc"] for m in moi[G.KHOA]["chu_de"]} == {"AlphaBenh", "DeltaBenh"}
    assert all(m["nhan"] == "chờ bác sĩ duyệt" for m in moi[G.KHOA]["chu_de"])
    bak = sorted(ps["watchlist.de-xuat.json"].parent.glob("watchlist.de-xuat.json.bak-*"))
    assert len(bak) == 1 and json.loads(bak[0].read_text(encoding="utf-8")) == cu
    lan1 = ps["watchlist.de-xuat.json"].read_bytes()
    capsys.readouterr()
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 0
    assert "không đổi" in capsys.readouterr().out
    assert ps["watchlist.de-xuat.json"].read_bytes() == lan1
    assert len(sorted(ps["watchlist.de-xuat.json"].parent.glob("watchlist.de-xuat.json.bak-*"))) == 1


def test_chay_lai_giu_muc_da_do_san_luong_hoac_da_ap_dung(tmp_path, monkeypatch):
    _gia_nap(monkeypatch)
    ps = _bo_tep(tmp_path)
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 0
    d = json.loads(ps["watchlist.de-xuat.json"].read_text(encoding="utf-8"))
    alpha = next(m for m in d[G.KHOA]["chu_de"] if m["chu_de_goc"] == "AlphaBenh")
    alpha["san_luong_90_ngay"] = {"tong": 77, "do_luc": "2026-12-12"}
    alpha["topic_de_xuat"] = "Tên bác sĩ sửa"
    d[G.KHOA]["chu_de"].append({"chu_de_goc": "CuDaApDung", "trang_thai": A.TT_DA_AP_DUNG})
    ps["watchlist.de-xuat.json"].write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 0
    d2 = json.loads(ps["watchlist.de-xuat.json"].read_text(encoding="utf-8"))
    alpha2 = next(m for m in d2[G.KHOA]["chu_de"] if m["chu_de_goc"] == "AlphaBenh")
    assert alpha2["san_luong_90_ngay"]["tong"] == 77 and alpha2["topic_de_xuat"] == "Tên bác sĩ sửa"
    assert any(m["chu_de_goc"] == "CuDaApDung" for m in d2[G.KHOA]["chu_de"])


def test_ap_dung_chap_nhan_o_chay_kho_khi_da_do_san_luong(tmp_path, monkeypatch, capsys):
    _gia_nap(monkeypatch)
    ps = _bo_tep(tmp_path)
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 0
    co = ["--thu-muc-endnote", "--khoa", A.KHOA_KHOANG_TRONG, "--watchlist", str(ps["watchlist.json"]),
          "--giam-sat", str(ps["giam-sat-chu-de.json"]), "--de-xuat", str(ps["watchlist.de-xuat.json"])]
    assert A.main(co) == 1                                                 # chưa đo sản lượng ⇒ từ chối, không ghi
    d = json.loads(ps["watchlist.de-xuat.json"].read_text(encoding="utf-8"))
    for m in d[G.KHOA]["chu_de"]:
        m["san_luong_90_ngay"] = {"tong": 40, "do_luc": "2026-12-12"}
    ps["watchlist.de-xuat.json"].write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    truoc = {k: p.read_bytes() for k, p in ps.items()}
    capsys.readouterr()
    assert A.main(co) == 0                                                 # CHẠY KHÔ của chính công cụ áp dụng: hợp lệ
    out = capsys.readouterr().out
    assert "CHẠY KHÔ (%s) — 1 chủ đề MỚI" % A.KHOA_KHOANG_TRONG in out and "+ Bệnh Alpha — điều trị ngoại trú" in out
    assert "DeltaBenh: chưa soạn truy vấn" in out                         # mục CHUA_SOAN bị bỏ qua, không thành lỗi
    assert {k: p.read_bytes() for k, p in ps.items()} == truoc


def test_ban_nhap_do_chi_mang_muc_da_soan(tmp_path, monkeypatch):
    _gia_nap(monkeypatch)
    _bo_tep(tmp_path)
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 0
    ra = tmp_path / "nhap.json"
    assert G.main(["--goc", str(tmp_path), "--ban-nhap-do", str(ra)]) == 0
    d = json.loads(ra.read_text(encoding="utf-8"))
    assert {t["topic"] for t in d["topics"]} == {"Bệnh Alpha — điều trị ngoại trú"}
    assert all(len(t["queries"]) == 4 for t in d["topics"])


def test_co_tat_khong_doc_khong_ghi(tmp_path, monkeypatch, capsys):
    ps = _bo_tep(tmp_path)
    truoc = ps["watchlist.de-xuat.json"].read_bytes()

    def cam(*_a, **_k):
        raise AssertionError("cờ tắt mà vẫn đọc dữ liệu")
    monkeypatch.setattr(G, "thu_thap", cam)
    monkeypatch.setattr(H, "thu_thap", cam)
    monkeypatch.setenv(G.CO, "tat")
    monkeypatch.setenv(H.CO, "tat")
    assert G.main(["--goc", str(tmp_path), "--ghi"]) == 0
    assert H.main(["--goc", str(tmp_path), "--ghi"]) == 0
    assert "ĐÃ TẮT" in capsys.readouterr().out
    assert ps["watchlist.de-xuat.json"].read_bytes() == truoc and not (tmp_path / "state").exists()


# ───────────────────────────── G5 ─────────────────────────────
def test_phieu_chi_lay_ung_vien_moi_hon_va_rut_bai_ok():
    hc = H.lap_hang_cho(_kts(_uv()), _uv(), TEP, (0.5, 0.8))
    assert [p["chu_de"] for p in hc["phieu"]] == ["AlphaBenh_TongHop_20261201"]   # Beta chỉ có RCT ⇒ không phiếu
    uv = {u["pmid"] for x in hc["phieu"][0]["khoang_trong"] for u in x["ung_vien"]}
    assert uv == {"9001", "9006"}            # loại: 9002 cũ hơn · 9005 cùng năm · 9003 chưa kiểm rút · 9004 RCT
    d = hc["dem"]
    assert d["khong_moi_hon"] == 2 and d["chua_ro_rut_bai"] == 1 and d["khong_phai_sr_ma_guideline"] == 2
    assert d["khong_hoi_duoc"] == 1 and d["chua_tim"] >= 1
    p = hc["phieu"][0]
    assert p["dashboard"] == TEP["AlphaBenh_TongHop_20261201"] and p["nhan"] == "chờ bác sĩ duyệt"
    assert p["khoang_trong"][0]["nam_goc"] == 2019 and p["khoang_trong"][0]["nguon"] == "PMID:111"


def test_tran_ngan_sach_null_va_khong_chay_agent_khong_mang(tmp_path, monkeypatch):
    _gia_nap(monkeypatch)

    def cam(*_a, **_k):
        raise AssertionError("G5 không được chạy tiến trình con / agent / mạng")
    for ten in ("Popen", "run", "call", "check_call", "check_output"):
        monkeypatch.setattr(subprocess, ten, cam)
    monkeypatch.setattr(socket.socket, "connect", cam)
    assert H.main(["--goc", str(tmp_path), "--ghi"]) == 0
    d = json.loads((tmp_path / "state" / H.TEN_TEP).read_text(encoding="utf-8"))
    assert d["tran_ngan_sach"] is None and d["tran_ngan_sach_trang_thai"] == "chờ bác sĩ đặt"
    assert d["chay_agent"].startswith("KHÔNG") and d["so_phieu"] == 1


def test_uoc_tinh_token_co_nguon_hoac_trang(tmp_path):
    assert H.uoc_tinh_tham_khao() == tuple(float(x) for x in CN.UOC_TINH_NOI_TIEP)
    o = H.o_uoc_tinh(H.uoc_tinh_tham_khao())
    assert o["so_do"] is None and o["nhan"].startswith("⚪") and "UOC_TINH_NOI_TIEP" in o["nguon_tham_khao"]
    gia = tmp_path / "khong_co.py"
    gia.write_text("X = 1\n", encoding="utf-8")
    assert H.uoc_tinh_tham_khao(gia) is None
    o2 = H.o_uoc_tinh(None)
    assert o2["so_do"] is None and "tham_khao_trieu_token" not in o2 and o2["nguon_tham_khao"].startswith("⚪")


def test_hang_cho_luy_dang_va_giu_tran_bac_si_da_dat(tmp_path, monkeypatch, capsys):
    _gia_nap(monkeypatch)
    assert H.main(["--goc", str(tmp_path), "--ghi"]) == 0
    p = tmp_path / "state" / H.TEN_TEP
    lan1 = p.read_bytes()
    capsys.readouterr()
    assert H.main(["--goc", str(tmp_path), "--ghi"]) == 0
    assert "không đổi" in capsys.readouterr().out and p.read_bytes() == lan1
    d = json.loads(lan1.decode("utf-8"))
    d["tran_ngan_sach"] = {"trieu_token": 2.0}
    d["tran_ngan_sach_trang_thai"] = "bác sĩ đặt 12/12"
    d["phieu"][0]["quyet_dinh_bac_si"] = "duyệt"
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    assert H.main(["--goc", str(tmp_path), "--ghi"]) == 0
    d2 = json.loads(p.read_text(encoding="utf-8"))
    assert d2["tran_ngan_sach"] == {"trieu_token": 2.0} and d2["phieu"][0]["quyet_dinh_bac_si"] == "duyệt"


def test_tep_ung_vien_thieu_la_khong_do_duoc_khong_phai_0_phieu(tmp_path, monkeypatch, capsys):
    assert H.lap_hang_cho(_kts(None), None, TEP) is None
    assert H.lap_hang_cho(_kts(None), {"ket": "hỏng"}, TEP) is None
    _gia_nap(monkeypatch, uv=None)
    assert H.main(["--goc", str(tmp_path), "--ghi"]) == 2
    out = capsys.readouterr().out
    assert "KHÔNG ĐO ĐƯỢC" in out and "PHIẾU: 0" not in out
    assert not (tmp_path / "state" / H.TEN_TEP).exists()
