#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt 17/12/2026 — vault Obsidian trình bày đúng chuẩn chứng cứ cho thực hành lâm sàng.

Bác sĩ 17/12/2026: «Các chứng cứ trên Obsidian đã được trình bày một cách tốt nhất, đúng chuẩn chứng cứ y khoa cho thực hành
lâm sàng · Cho tôi đề xuất và hoàn thiện tốt nhất».

Lỗi có thật (đo trên vault thật 17/12/2026):
  (1) Guideline CCS/CHFS 2025 (PMID 41110921, «Áp dụng ngay», GRADE Cao) — thông báo rút gắn vào nó là của MỘT BẢN ĐÍNH CHÍNH, bác
      sĩ đã ký xem xét trong `rut-bai-da-xem-xet.json`, cổng liêm chính và bản đọc chứng cứ đều cho dùng — nhưng trang vấn đề
      «Tiên lượng suy tim» vẫn in «Nguồn đã bị rút — không dùng khuyến cáo này», khâu ① «Đứt», khoảng trống «cần chứng cứ thay thế».
      Cùng lỗi với bài «rút và đăng lại bản sửa» (JAMA Oncol 2018, ViemGanB ITEM-05 trích BẢN ĐÃ THAY).
  (2) Trang vấn đề không cho biết nguồn của TỪNG khuyến cáo đã được kiểm rút bài hay chưa (197 mục hiện hành không có PMID/DOI,
      trong đó 165 mục «Áp dụng ngay», im lặng như mục đã kiểm).
  (3) Trang vấn đề chồng nhau (vd bệnh thận mạn: 5 trang) không trỏ nhau — người đọc có thể bỏ sót khuyến cáo mới hơn ở trang bên.

Không gọi mạng, không đụng vault/sổ thật (sổ ký dựng trong tmp_path).
"""
from __future__ import annotations

import importlib.util
import json
import sys
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_rut_giai_20261217", "xuat_obsidian.py")
VD = X.VD
KY = {"da_xem_boi": "Lê Văn Hùng", "ngay": "2026-09-24",
      "ly_do": "Đã đọc thông báo rút của bản đính chính và các đính chính còn hiệu lực; khuyến cáo đang dùng không đổi."}


# ───────────────────────── (1) mã rút bài đã giải ─────────────────────────
def _so_gia(ban_ghi, rw=None):
    return types.SimpleNamespace(SO=None, dinh_danh_da_rut=lambda ids: [dict(b) for b in ban_ghi],
                                 pham_vi_kiem_rut_bai=lambda ids: {"co": list(ids), "chua": []},
                                 rut_bai_retraction_watch_ngoai_tuyen=lambda pm: list(rw or []))


def _bg(gia_tri="41110921", loai="pmid", **kw):
    g = {"khoa": "%s:%s" % (loai, gia_tri), "loai": loai, "gia_tri": gia_tri, "tinh_trang": "retracted", "kiem_luc": "2026-11-29",
         "nguon": "pubmed", "rut_va_thay": False, "sua_loi_bi_rut": False, "thong_bao_ids": []}
    g.update(kw)
    return g


def _nguon(monkeypatch, ban_ghi, rw=None, ham_ky=None):
    monkeypatch.setattr(X, "nap_module", lambda duong, ten: _so_gia(ban_ghi, rw))
    monkeypatch.setattr(X, "ham_kiem_so_ky_rut_bai", lambda: ham_ky)
    return X.nap_nguon_rut(["41110921", "10.1/x"], Path("/khong-co"))


def test_dinh_chinh_bi_rut_co_chu_ky_hop_le_thanh_ma_da_xem_xet(monkeypatch):
    nr = _nguon(monkeypatch, [_bg(sua_loi_bi_rut=True, thong_bao_ids=["41422828"])], ham_ky=lambda duong, r: dict(KY))
    ma, ghi = nr.tra("41110921", "")
    assert ma == "rut-da-xem-xet"
    assert "Lê Văn Hùng" in ghi and "2026-09-24" in ghi and "41422828" in ghi, "ghi chú phải nêu người ký, ngày, thông báo"


@pytest.mark.parametrize("ham_ky", [None, lambda duong, r: None, lambda duong, r: {}, lambda duong, r: 1 / 0])
def test_khong_co_chu_ky_hop_le_van_la_da_rut(monkeypatch, ham_ky):
    """Fail-closed: cổng không nạp được / chữ ký không khớp / hàm lỗi ⇒ «đã rút» (không bao giờ tự hạ)."""
    nr = _nguon(monkeypatch, [_bg(sua_loi_bi_rut=True, thong_bao_ids=["41422828"])], ham_ky=ham_ky)
    assert nr.tra("41110921", "")[0] == "da-rut"


def test_rut_that_khong_bao_gio_ha_qua_so_ky(monkeypatch):
    """Bản ghi rút thật (không cờ `sua_loi_bi_rut`) ⇒ không gọi sổ ký; vẫn «đã rút» dù hàm ký trả có."""
    nr = _nguon(monkeypatch, [_bg()], ham_ky=lambda duong, r: dict(KY))
    assert nr.tra("41110921", "")[0] == "da-rut"


def test_rut_va_dang_lai_ban_sua(monkeypatch):
    nr = _nguon(monkeypatch, [_bg("10.1/x", "doi", rut_va_thay=True)])
    assert nr.tra("", "10.1/x")[0] == "rut-va-thay"


def test_retraction_watch_rut_thuong_xoa_cach_giai_cua_so(monkeypatch):
    """RW độc lập báo rút thường cho cùng định danh ⇒ bỏ cách giải của sổ (chữ ký chỉ đúng khi RW im lặng)."""
    rw = [_bg(nguon="Retraction Watch")]
    nr = _nguon(monkeypatch, [_bg(sua_loi_bi_rut=True, thong_bao_ids=["41422828"])], rw=rw, ham_ky=lambda duong, r: dict(KY))
    assert nr.tra("41110921", "")[0] == "da-rut"


def test_mot_dinh_danh_rut_that_thang_dinh_danh_da_giai(monkeypatch):
    """Mục có cả PMID và DOI: một định danh đã giải, định danh kia rút thật ⇒ «đã rút»."""
    nr = _nguon(monkeypatch, [_bg("10.1/x", "doi", rut_va_thay=True), _bg()])
    assert nr.tra("41110921", "10.1/x")[0] == "da-rut"


def test_eoc_van_la_quan_ngai(monkeypatch):
    nr = _nguon(monkeypatch, [_bg(tinh_trang="expression_of_concern", rut_va_thay=True)])
    assert nr.tra("41110921", "")[0] == "quan-ngai"


@pytest.mark.parametrize("ban_doc", ["loi", "khong_goi_duoc"])
def test_bo_nap_ham_ky_fail_closed(monkeypatch, ban_doc):
    """Không nạp được bộ đọc chứng cứ, hoặc nó không trả hàm kiểm của cổng ⇒ None (= CHƯA KÝ), không bao giờ là hàm «luôn ký»."""
    def nap(duong, ten):
        if ban_doc == "loi":
            raise ImportError("vắng module")
        return types.SimpleNamespace(_ham_kiem_so_ky_rut_bai=lambda: None)
    monkeypatch.setattr(X, "nap_module", nap)
    assert X.ham_kiem_so_ky_rut_bai() is None


def test_thu_tu_nang_nhe_cua_ma_rut():
    assert X.MA_RUT.index("da-rut") < X.MA_RUT.index("rut-va-thay") < X.MA_RUT.index("da-kiem-con-han")
    assert set(X.MA_RUT_CHAN).isdisjoint(X.MA_RUT_DA_GIAI) and set(X.NHAN_RUT) == set(X.MA_RUT)


def test_cong_that_kiem_chu_ky_va_van_tay(tmp_path):
    """Chữ ký kiểm bằng ĐÚNG hàm của cổng (không chép luật): khớp vân tay ⇒ có; thông báo đổi ⇒ None."""
    ham = X.ham_kiem_so_ky_rut_bai()
    if ham is None:
        pytest.skip("không nạp được cổng verify_dashboard trên máy này — CHƯA ĐO (không phải đạt)")
    so = tmp_path / "EBM-Dashboards"
    so.mkdir()
    (so / "rut-bai-da-xem-xet.json").write_text(json.dumps(
        {"muc": [dict(KY, khoa="pmid:41110921", thong_bao_ids=["41422828"])]}, ensure_ascii=False), encoding="utf-8")
    assert X._da_ky_xem_xet(ham, tmp_path, _bg(sua_loi_bi_rut=True, thong_bao_ids=["41422828"]))
    assert X._da_ky_xem_xet(ham, tmp_path, _bg(sua_loi_bi_rut=True, thong_bao_ids=["41422828", "999"])) is None
    assert X._da_ky_xem_xet(ham, tmp_path, _bg(sua_loi_bi_rut=False, thong_bao_ids=["41422828"])) is None


# ───────────────────────── trình bày: trang vấn đề, hồ sơ nguồn ─────────────────────────
def _m(**kw):
    g = dict(idx=1, tieu_de="Guideline X", nguon="N", thiet_ke="Guideline", co_dinh_danh=True, ho_so="PMID 1", rut="da-kiem-con-han",
             grade="high", dec="apply", hanh_dong="Làm X", loi_ich="NNT 10", theo_doi="Đo lại", ma="ITEM-11", pmid="1")
    g.update(kw)
    return VD.Muc(**g)


def _v(slug="A_20261101", muc=None, **kw):
    g = dict(slug=slug, cau_hoi="Bệnh A: tiếp cận", nen_lam=("Làm A",), khong_nen=("Không B",), co_do=("Cờ C",),
             etd=(("recommendation", "r"),), muc=tuple(muc if muc is not None else [_m()]), chuyen_khoa="Tim mạch", the_so_cai=3,
             cap_nhat="2026-11-01")
    g.update(kw)
    return VD.VanDe(**g)


def _hang(L, ten):
    """Dòng «- **Nhãn:** …» của thẻ khuyến cáo (khuôn 23/12/2026)."""
    return VD.TBO.doc_y(L).get(ten, "")


@pytest.mark.parametrize("ma", ["rut-da-xem-xet", "rut-va-thay"])
def test_the_khuyen_cao_da_giai_khong_noi_khong_dung(ma):
    L = VD._the(_m(rut=ma, ghi_rut="bác sĩ Lê Văn Hùng đã xem xét ngày 2026-09-24"))
    chu = "\n".join(L)
    assert "không dùng khuyến cáo" not in chu and "vẫn dùng được" in chu
    if ma == "rut-da-xem-xet":
        assert "Lê Văn Hùng" in _hang(L, "Tình trạng rút bài của nguồn")
    v = _v(muc=[_m(rut=ma)])
    assert "1" not in VD.cho_dut(v), "tín hiệu đã giải KHÔNG làm đứt khâu ① nghiên cứu"


def test_the_rut_that_van_chan():
    L = VD._the(_m(rut="da-rut"))
    assert "không dùng khuyến cáo này" in "\n".join(L) and "Đã bị rút" in _hang(L, "Tình trạng rút bài của nguồn")
    assert "1" in VD.cho_dut(_v(muc=[_m(rut="da-rut")]))


def test_hang_tinh_trang_rut_moi_khuyen_cao_va_bat_doi_xung():
    """Mọi khuyến cáo có hàng; «chưa kiểm» KHÔNG BAO GIỜ thành «không bị rút»; nguồn không định danh nói rõ cách đối chiếu."""
    for ma in X.MA_RUT:
        assert _hang(VD._the(_m(rut=ma)), "Tình trạng rút bài của nguồn"), ma
    kd = VD.tinh_trang_rut(_m(rut="chua-kiem-rut-bai", co_dinh_danh=False, pmid="", ho_so=""))
    assert "không có PMID/DOI" in kd and "phiên bản hiện hành" in kd
    assert kd.startswith("Chưa kiểm được") and "đã kiểm" not in kd.lower()   # không định danh ⇒ không bao giờ nghe như đã kiểm
    ck = VD.tinh_trang_rut(_m(rut="chua-kiem-rut-bai"))
    assert "Chưa kiểm" in ck and "không có nghĩa là nguồn còn nguyên vẹn" in ck
    for ma in ("chua-kiem-rut-bai", "da-kiem-con-han"):
        t = VD.tinh_trang_rut(_m(rut=ma)).lower()
        assert "không bị rút" not in t and "chưa bị rút" not in t


def test_ho_so_nguon_da_giai_la_info_khong_tag_da_rut():
    h = X.HoSoHub(loai="pmid", gia_tri="41110921", pmid="41110921", rut="rut-da-xem-xet", ghi_rut="bác sĩ đã xem xét",
                  dong=[{"slug": "TienLuongSuyTim_20261215", "title": "CCS/CHFS 2025", "source": "", "year": "2025", "grade": "high",
                         "dec": "apply", "grade_source": "", "lc": "TienLuongSuyTim", "cur": True, "q": "Tiên lượng suy tim"}])
    t = X.render_hub(h)
    assert "[!info]" in t and "[!danger]" not in t and "ebm/da-rut" not in t
    h.rut = "da-rut"
    t = X.render_hub(h)
    assert "[!danger]" in t and "ebm/da-rut" in t


# ───────────────────────── (3) vấn đề liên quan ─────────────────────────
def _vd_nguon(slug, pmids, cap):
    return _v(slug=slug, muc=[_m(idx=i, pmid=p, ma="ITEM-%02d" % i) for i, p in enumerate(pmids, 1)], cap_nhat=cap)


def test_lien_quan_theo_nguon_chung_nguong_va_thu_tu():
    a = _vd_nguon("A", ["1", "2", "3", "4"], "2026-11-14")
    b = _vd_nguon("B", ["1", "2", "3"], "2026-12-15")
    c = _vd_nguon("C", ["4", "9"], "2026-10-01")
    d = _vd_nguon("D", ["1", "8"], "2026-12-01")     # chung 1 nguồn < ngưỡng 2
    e = _vd_nguon("E", ["77"], "2026-12-01")         # không chung nguồn nào
    lq = VD.lien_quan([a, b, c, d, e])
    assert lq["A"] == (("B", 3),), "chỉ trang chung ≥ 2 nguồn; C chung 1, D chung 1"
    assert lq["B"] == (("A", 3),), "đã có trang đạt ngưỡng thì không kể trang chung 1 nguồn (D)"
    # 22/12/2026: không trang nào đạt ngưỡng ⇒ nhận trang chung 1 nguồn thay vì bỏ trống (13 trang thật từng không có đường sang trang nào)
    assert lq["C"] == (("A", 1),) and lq["D"] == (("A", 1), ("B", 1)) and lq["E"] == ()
    assert VD.lien_quan([e, d, c, b, a]) == lq, "tất định, không phụ thuộc thứ tự vào"


def test_trang_van_de_hien_lien_quan_va_danh_dau_moi_hon():
    a = _vd_nguon("A", ["1", "2", "3"], "2026-11-14")
    b = _vd_nguon("B", ["1", "2", "3"], "2026-12-15")
    ds = VD.gan_lien_quan([a, b], {"A": "Bệnh A", "B": "Bệnh A kèm suy tim"})
    ta = "\n".join(VD.trang(ds[0], "Bệnh A"))
    tb = "\n".join(VD.trang(ds[1], "Bệnh A kèm suy tim"))
    assert "**Vấn đề liên quan**" in ta and "[[Bệnh A kèm suy tim]]" in ta and "mới hơn trang này" in ta
    assert "chung 3 nguồn · cập nhật 15/12/2026" in ta
    assert "[[Bệnh A]]" in tb and "mới hơn trang này" not in tb, "trang cũ hơn không bị gắn «mới hơn»"


def test_khong_lien_quan_thi_noi_ro():
    t = "\n".join(VD.trang(_v(), "Bệnh A"))
    assert "**Vấn đề liên quan:** không có trang vấn đề nào khác dùng chung nguồn chứng cứ" in t and "Vấn đề lâm sàng liên quan (" not in t


@pytest.mark.parametrize("giai, co_danger", [({("pmid", "41110921"): "rut-da-xem-xet"}, False), ({}, True)])
def test_trang_chu_de_tach_canh_bao_chua_giai_va_da_giai(giai, co_danger):
    cd = X.ChuDe(slug="TienLuongSuyTim_20261215", tep="WebDashboard_TienLuongSuyTim_20261215.html", sha="x",
                 data={"meta": {"question": "Tiên lượng suy tim"}, "summary": {},
                       "items": [{"title": "CCS/CHFS 2025", "pmid": "41110921", "decision": "apply", "gradeLevel": "high"}]})
    nr = X.NguonRut(duong_tinh={("pmid", "41110921"): "retracted"}, giai=dict(giai))
    t, _dem = X.render_chu_de(cd, nr)
    assert ("[!danger] CÓ NGUỒN ĐÃ RÚT" in t) is co_danger and ("ebm/da-rut" in t) is co_danger
    assert ("[!info] Tín hiệu rút bài ĐÃ ĐƯỢC GIẢI" in t) is (not co_danger)
