#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt sự cố 02/12/2026 — `tools/api_khi_can.py` ước SAI chi phí và không giữ trần trong lời duyệt của bác sĩ.

Bác sĩ duyệt nguyên văn «Duyệt 6 việc, ≤ 0,90 USD (Recommended)». Lượt «kiểm đề cương khi đổi» ước 0,60 USD cho 4 việc
(hằng 0,15 USD/việc), chi THẬT ≈ 1,36 USD (phản biện máy 0,33 + 0,46 — có thêm lượt thẩm tra Opus; A12 Batch 0,32 + 0,25).

Vá tại nguồn: (1) ước mỗi việc = max(chi phí thật ở đầu báo cáo lần trước × dự phòng, sàn đo thật của loại việc);
(2) lời duyệt có trần ⇒ TRƯỚC mỗi việc, đã chi + ước việc kế > trần thì DỪNG; «đã chi» là chi phí thật của báo cáo vừa ghi,
chưa có (lô Batch mới nộp) thì tính bằng ước — không bao giờ coi việc đã gọi API là miễn phí.

NGOẠI TUYẾN: công cụ y khoa là hàm giả tiêm vào; báo cáo ở tmp_path."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _nap(ten: str, duong: Path):
    if str(duong.parent) not in sys.path:
        sys.path.insert(0, str(duong.parent))
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


@pytest.fixture
def akc(tmp_path, monkeypatch):
    m = _nap(f"_akc_tran_{tmp_path.name}", HERE / "api_khi_can.py")
    monkeypatch.setattr(m, "SO", tmp_path / "so.json")
    cs = tmp_path / "chinh-sach.json"
    cs.write_text(json.dumps({"tu_chay": {"chu_de": False, "de_cuong": False, "cafes": False}}), encoding="utf-8",
                  newline="\n")
    monkeypatch.setattr(m, "CHINH_SACH", cs)
    return m


# Đầu báo cáo THẬT (02/12/2026, rút gọn đường dẫn) — đúng định dạng công cụ y khoa ghi.
DAU_PHAN_BIEN = (
    "# Phản biện máy đề cương nộp — {s}\n\n"
    "- Tệp: `DE_CUONG_NOP_HOI_DONG_{s}.md` · lúc 2026-12-02T19:43:01 · model `claude-sonnet-5-5` · ~100,060 token vào "
    "+ ~2,505 token ra ≈ {a} USD (claude-sonnet-5-5, gọi trực tiếp)\n"
    "- Phát hiện đã xác minh nguyên văn: cao 0 · vừa 1 · thấp 3\n"
    "- Thẩm tra phát hiện: model `claude-opus-5-5` · loại 5 báo động giả · ~14,233 token vào + ~1,937 token ra "
    "≈ {b} USD (claude-opus-5-5, gọi trực tiếp)\n")
DAU_A12 = (
    "# Kiểm nội dung trích dẫn bằng máy — {s}\n\n"
    "- Tệp: `DE_CUONG_NOP_HOI_DONG_{s}.md` · lúc 2026-12-02T19:48:40 · model `claude-sonnet-5-5` · 29 lượt gọi (0 lỗi) "
    "· ~186,733 token vào + ~27,308 token ra ≈ {a} USD (claude-sonnet-5-5, Batch API) · batch `msgbatch_x`\n")


def _bao_cao(akc, goc: Path, study: str, loai: str, noi_dung: str) -> Path:
    tep = akc.bao_cao_de_cuong(goc, {"study": study, "loai": loai})
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(noi_dung, encoding="utf-8", newline="\n")
    return tep


def _cong_cu(goc: Path) -> None:
    (goc / "tools").mkdir(exist_ok=True)
    for ten in ("kiem_noi_dung_trich_dan.py", "phan_bien_may_de_cuong.py"):
        (goc / "tools" / ten).write_text('ap.add_argument("--batch")\nap.add_argument("--chi-lay")\n',
                                          encoding="utf-8", newline="\n")


# ════════════════ trần trong lời duyệt ════════════════
@pytest.mark.parametrize("loi, tran", [
    ("Duyệt 6 việc, ≤ 0,90 USD (Recommended)", 0.90),       # nguyên văn bác sĩ 02/12/2026
    ("duyệt tối đa 1 USD", 1.0),
    ("không quá $2", 2.0),
    ("trần 3 đô", 3.0),
    ("≤0.5USD và ≤ 0,4 USD", 0.4),                         # nêu nhiều trần ⇒ lấy trần chặt nhất
    ("Duyệt chạy", None),                                  # không nêu trần ⇒ không áp trần
    ("Duyệt 6 việc", None),                                # «6 việc» không phải tiền
    ("", None),
    (None, None),
])
def test_tran_doc_tu_nguyen_van_loi_duyet(akc, loi, tran):
    assert akc.tran_tu_loi_duyet(loi) == tran


# ════════════════ ước theo chi phí thật ════════════════
def test_chi_phi_bao_cao_cong_ca_luot_doc_va_luot_tham_tra(tmp_path, akc):
    tep = _bao_cao(akc, tmp_path, "btm", "PHAN_BIEN", DAU_PHAN_BIEN.format(s="btm", a="0.23", b="0.10"))
    assert akc.chi_phi_bao_cao(tep) == pytest.approx(0.33)
    tep2 = _bao_cao(akc, tmp_path, "btm", "A12", DAU_A12.format(s="btm", a="0,32"))   # dấu phẩy thập phân
    assert akc.chi_phi_bao_cao(tep2) == pytest.approx(0.32)
    assert akc.chi_phi_bao_cao(tmp_path / "vang.md") is None
    khong = _bao_cao(akc, tmp_path, "c1a", "A12", "# Báo cáo\n\nkhông ghi chi phí\n")
    assert akc.chi_phi_bao_cao(khong) is None


def test_chi_phi_chi_doc_dau_bao_cao_khong_cong_so_trong_than(tmp_path, akc):
    """Thân báo cáo có thể trích «≈ 5 USD» (vd trong một phát hiện) — không được cộng vào chi phí lượt."""
    than = "\n".join(f"| {i} | dòng thân |" for i in range(40)) + "\n| x | giá thuốc ≈ 5 USD mỗi hộp |\n"
    tep = _bao_cao(akc, tmp_path, "btm", "A12", DAU_A12.format(s="btm", a="0.32") + than)
    assert akc.chi_phi_bao_cao(tep) == pytest.approx(0.32)


def test_uoc_dung_lan_truoc_nhan_du_phong_va_khong_duoi_san(tmp_path, akc):
    _bao_cao(akc, tmp_path, "c1a", "PHAN_BIEN", DAU_PHAN_BIEN.format(s="c1a", a="1.10", b="0.20"))
    _bao_cao(akc, tmp_path, "c1a", "A12", DAU_A12.format(s="c1a", a="0.05"))
    assert akc.uoc_de_cuong_mot({"study": "c1a", "loai": "PHAN_BIEN"}, tmp_path) == pytest.approx(1.56)  # 1,30 × 1,2
    assert akc.uoc_de_cuong_mot({"study": "c1a", "loai": "A12"}, tmp_path) == akc.SAN_UOC_DE_CUONG["A12"]
    assert akc.uoc_de_cuong_mot({"study": "moi", "loai": "PHAN_BIEN"}, tmp_path) == akc.SAN_UOC_DE_CUONG["PHAN_BIEN"]


def test_san_uoc_khong_thap_hon_chi_phi_that_da_do(akc):
    """Sàn phải ≥ số chạy khô Opus 5.6 ngày 22/12/2026 của đề tài tốn hơn — sàn đo bằng Sonnet 5.5 ước thiếu 3–6 lần."""
    san = akc.SAN_UOC_DE_CUONG
    assert san["A12"] >= 2.19 and san["PHAN_BIEN"] >= 1.25 and san["G0"] >= 3.14 and san["A12_TOAN_VAN"] >= 0.46
    assert akc.HE_SO_DU_PHONG >= 1.0


def test_xet_cong_uoc_tung_viec_khong_dung_hang_015(tmp_path, akc, monkeypatch):
    """Ca thật 02/12/2026: 4 việc — bộ ước mới phải ≥ chi phí thật đã chi (≈ 1,36), không còn 0,60."""
    for s, pb, pb2, a12 in (("btm", "0.23", "0.10", "0.32"), ("c1a", "0.31", "0.15", "0.25")):
        _bao_cao(akc, tmp_path, s, "PHAN_BIEN", DAU_PHAN_BIEN.format(s=s, a=pb, b=pb2))
        _bao_cao(akc, tmp_path, s, "A12", DAU_A12.format(s=s, a=a12))
    can = [{"study": s, "loai": lo, "ten": lo, "ly_do": "cũ"} for s in ("btm", "c1a") for lo in ("A12", "PHAN_BIEN")]
    monkeypatch.setattr(akc, "can_de_cuong", lambda goc_mea: ([dict(x) for x in can], ""))
    p = akc.xet({"tu_chay": {}}, ("de_cuong",), tmp_path, tmp_path)["de_cuong"]
    assert p["uoc_usd"] >= 1.36
    assert all(x["uoc_usd"] > 0.15 for x in p["can"])
    assert p["uoc_usd"] == pytest.approx(sum(x["uoc_usd"] for x in p["can"]), abs=0.01)


# ════════════════ giữ trần khi chạy ════════════════
def _chay_gia(akc, goc: Path, chi_phi: dict, ma_a12: int = 0):
    """Công cụ y khoa giả: ghi lại báo cáo với chi phí thật cho trước (A12 mã 4 = mới nộp Batch, chưa ghi báo cáo)."""
    da_chay = []

    def chay(lenh, cwd, timeout):
        study = lenh[lenh.index("--study") + 1]
        loai = "A12" if "kiem_noi_dung_trich_dan.py" in lenh[1] else "PHAN_BIEN"
        da_chay.append((study, loai))
        if loai == "A12" and ma_a12 == 4:
            return 4, "📤 Đã nộp batch"
        a = chi_phi[(study, loai)]
        noi = (DAU_A12.format(s=study, a=a) if loai == "A12"
               else DAU_PHAN_BIEN.format(s=study, a=a, b="0.00"))
        tep = akc.bao_cao_de_cuong(goc, {"study": study, "loai": loai})
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(noi + "\n<!-- lượt mới -->\n", encoding="utf-8", newline="\n")
        return 0, "xong"
    return chay, da_chay


CAN_4 = [{"study": "btm", "loai": "A12", "uoc_usd": 0.38}, {"study": "btm", "loai": "PHAN_BIEN", "uoc_usd": 0.50},
         {"study": "c1a", "loai": "A12", "uoc_usd": 0.35}, {"study": "c1a", "loai": "PHAN_BIEN", "uoc_usd": 0.55}]


def test_dung_truoc_viec_lam_vuot_tran_bac_si_duyet(tmp_path, akc):
    """Ca thật: trần 0,90. A12 BTM nộp Batch (tính ước 0,38) · phản biện BTM 0,38+0,50 = 0,88 ≤ 0,90 ⇒ chạy (thật 0,33)
    · A12 C1a 0,71+0,35 > 0,90 ⇒ DỪNG; việc thứ tư cũng không chạy."""
    _cong_cu(tmp_path)
    chay, da_chay = _chay_gia(akc, tmp_path, {("btm", "PHAN_BIEN"): "0.33"}, ma_a12=4)
    r = akc.chay_de_cuong([dict(x) for x in CAN_4], tmp_path, chay, tran_usd=0.90)
    assert da_chay == [("btm", "A12"), ("btm", "PHAN_BIEN")]
    assert r["da_chay"] == 2 and r["con_lai"] == 2 and "vượt trần" in r["dung"] and "0.90" in r["dung"]
    assert r["chi_usd"] == pytest.approx(0.71)
    assert r["chi_tiet"][0]["chi_la_that"] is False and r["chi_tiet"][1]["chi_la_that"] is True


def test_chi_phi_that_thap_hon_uoc_thi_duoc_chay_tiep(tmp_path, akc):
    """«Đã chi» dùng chi phí THẬT vừa ghi: thật rẻ hơn ước ⇒ còn trần cho việc kế (không dừng oan theo ước)."""
    _cong_cu(tmp_path)
    chi = {("btm", "A12"): "0.10", ("btm", "PHAN_BIEN"): "0.10", ("c1a", "A12"): "0.10", ("c1a", "PHAN_BIEN"): "0.10"}
    chay, da_chay = _chay_gia(akc, tmp_path, chi)
    r = akc.chay_de_cuong([dict(x) for x in CAN_4], tmp_path, chay, tran_usd=1.0)
    assert len(da_chay) == 4 and r["dung"] == "" and r["con_lai"] == 0 and r["chi_usd"] == pytest.approx(0.40)


def test_bao_cao_cu_khong_doi_thi_khong_lay_chi_phi_cu_lam_chi_phi_that(tmp_path, akc):
    """Công cụ lỗi không ghi lại báo cáo ⇒ chi phí ở báo cáo CŨ không phải của lượt này ⇒ tính bằng ước."""
    _cong_cu(tmp_path)
    _bao_cao(akc, tmp_path, "btm", "PHAN_BIEN", DAU_PHAN_BIEN.format(s="btm", a="0.01", b="0.01"))
    r = akc.chay_de_cuong([{"study": "btm", "loai": "PHAN_BIEN", "uoc_usd": 0.50}], tmp_path,
                          lambda lenh, cwd, t: (2, "lỗi mạng"), tran_usd=5.0)
    assert r["chi_tiet"][0]["chi_la_that"] is False and r["chi_usd"] == pytest.approx(0.50)


def test_khong_co_tran_thi_giu_hanh_vi_cu(tmp_path, akc):
    _cong_cu(tmp_path)
    chi = {k: "0.40" for k in (("btm", "A12"), ("btm", "PHAN_BIEN"), ("c1a", "A12"), ("c1a", "PHAN_BIEN"))}
    chay, da_chay = _chay_gia(akc, tmp_path, chi)
    r = akc.chay_de_cuong([dict(x) for x in CAN_4], tmp_path, chay)
    assert len(da_chay) == 4 and r["dung"] == ""


def test_viec_dau_da_vuot_tran_thi_khong_goi_lan_nao(tmp_path, akc):
    _cong_cu(tmp_path)
    r = akc.chay_de_cuong([{"study": "btm", "loai": "PHAN_BIEN", "uoc_usd": 0.50}], tmp_path,
                          lambda *a: pytest.fail("vượt trần mà vẫn gọi công cụ"), tran_usd=0.30)
    assert r["da_chay"] == 0 and r["con_lai"] == 1 and "vượt trần" in r["dung"]


def test_chay_truyen_tran_tu_loi_duyet_va_ghi_so(tmp_path, akc, monkeypatch):
    nhan = {}
    monkeypatch.setattr(akc, "xet", lambda cs, chi, goc, goc_mea, bay_gio, co_duyet=False: {
        "de_cuong": {"can": [dict(x) for x in CAN_4], "uoc_usd": 1.78, "ghi_chu": "", "do_duoc": True}})

    def gia(can, goc_mea, chay_lenh, tran_usd=None):
        nhan["tran"] = tran_usd
        return {"ket_qua": "ok", "da_chay": 2, "so_loi": 0, "dung": "dừng: vượt trần", "chi_usd": 0.71,
                "con_lai": 2, "chi_tiet": []}
    monkeypatch.setattr(akc, "chay_de_cuong", gia)
    assert akc.chay(chi=("de_cuong",), goc=tmp_path, goc_mea=tmp_path,
                    duyet="Duyệt 6 việc, ≤ 0,90 USD (Recommended)") == 0
    luot = akc.doc_so()["luot"][-1]
    assert nhan["tran"] == pytest.approx(0.90)
    assert luot["duyet"]["tran_usd"] == pytest.approx(0.90) and luot["duyet"]["uoc_usd"] == pytest.approx(1.78)


def test_viec_khac_uoc_vuot_phan_tran_con_lai_thi_khong_chay(tmp_path, akc, monkeypatch):
    """CAFÉ-S ước 3 USD mà lời duyệt chỉ ≤ 1 USD ⇒ KHÔNG chạy, sổ ghi «vuot_tran»."""
    monkeypatch.setattr(akc, "xet", lambda cs, chi, goc, goc_mea, bay_gio, co_duyet=False: {
        "cafes": {"can": [{"agent_doi": ["sang-loc-co-do"], "luc_do_truoc": ""}], "uoc_usd": 3.0, "ghi_chu": "",
                  "do_duoc": True}})
    monkeypatch.setattr(akc, "chay_cafes", lambda *a, **k: pytest.fail("vượt trần mà vẫn chạy CAFÉ-S"))
    akc.chay(chi=("cafes",), goc=tmp_path, goc_mea=tmp_path, duyet="duyệt CAFÉ-S tối đa 1 USD")
    v = akc.doc_so()["luot"][-1]["viec"]["cafes"]
    assert v["ket_qua"] == "vuot_tran" and v["con_lai_usd"] == pytest.approx(1.0)
    assert "vượt phần trần" in akc._tom_tat(v)


def test_chay_kho_in_uoc_tung_viec(akc):
    assert "ước ~0.38 USD" in akc._mo_ta_viec({"study": "btm", "ten": "A12", "ly_do": "cũ", "uoc_usd": 0.38})
