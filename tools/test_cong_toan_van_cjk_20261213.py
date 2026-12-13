# -*- coding: utf-8 -*-
"""Cổng nội dung toàn văn đọc được TOÀN VĂN TIẾNG TRUNG (13/12/2026 — `audit/nhat-ky/2026-12-13-cong-toan-van-cjk.md`).

Ca thật: làn Chrome từ chối PMID 35435192 (Beijing Da Xue Xue Bao Yi Xue Ban, toàn văn tiếng Trung PMC9069046, đề mục
«1. 资料与方法 · 2. 结果 · 3. 讨论») với «1270 từ thân bài, 2 nhóm đề mục IMRaD, 5 mục». Hai gốc: chữ Hán không có khoảng trắng nên
`len(x.split())` đếm cả câu là một «từ»; đề mục IMRaD chỉ có tiếng Anh. Sửa: một hàm đếm «từ tương đương» dùng chung
(`gom_toan_van_dashboard.dem_tu` · `verify_dashboard._dem_tu_kho`) = token khoảng trắng phần không CJK + số ký tự CJK // 2; đề mục
IMRaD tiếng Trung (giản thể/phồn thể) vào đúng nhóm khi là thẻ đề mục; «参考文献» là hậu bài, «摘要» là tóm tắt. Ngưỡng không đổi.

Mọi fixture là HTML TỔNG HỢP cùng HÌNH đề mục với trang thật (chữ Hán sinh từ một bảng chữ cố định — không chép nội dung bài); mạng
giả hoàn toàn. Mỗi fixture cô lập ĐÚNG MỘT lớp để kiểm đột biến làm đỏ đúng test của lớp đó.
"""
from __future__ import annotations

import importlib.util
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(rel: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / rel)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


g = _nap("tools/gom_toan_van_dashboard.py", "_gom_cjk1213")
vd = _nap("sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py", "_vd_cjk1213")
dtv = _nap("tools/doc_toan_van_co_nguoi.py", "_dtv_cjk1213")
P = _nap("tools/phien_uy_quyen_chrome.py", "_puq_cjk1213")

PMID = "35435192"
URL = "https://europepmc.org/article/PMC/PMC9069046"
DOI = "10.19723/j.issn.1671-167X.2022.02.010"

# Bảng chữ tổng hợp: 47 chữ (nguyên tố cùng 7) ⇒ bước 7 đi qua mọi chữ. Không chứa chữ nào của đề mục IMRaD tiếng Trung.
_BANG_HAN = "患者病例临床观察指标评估量表疼痛关节炎症活动度生活质量心理情绪数据组间差异统计显著样本年龄性别"
assert len(_BANG_HAN) == 47


def _han(n: int, lech: int = 0) -> str:
    """n chữ Hán tổng hợp, chèn «，» sau mỗi 15 chữ và «。» sau mỗi 40 chữ — dấu câu CJK không phải từ."""
    ra = []
    for i in range(n):
        ra.append(_BANG_HAN[(i * 7 + lech) % len(_BANG_HAN)])
        if i % 40 == 39:
            ra.append("。")
        elif i % 15 == 14:
            ra.append("，")
    return "".join(ra)


def _tu(n: int, goc: str) -> str:
    return " ".join(f"{goc}{i % 97}" for i in range(n))


def _muc(the: str, de_muc: str, so_han: int, lech: int = 0) -> str:
    """Đề mục + thân chữ Hán chia đoạn 200 chữ (như trang Europe PMC)."""
    doan = [f"<p>{_han(min(200, so_han - i), lech + i)}</p>" for i in range(0, so_han, 200)]
    return f"<{the}>{de_muc}</{the}>" + "".join(doan)


def _muc_en(the: str, de_muc: str, so_tu: int, goc: str) -> str:
    return f"<{the}>{de_muc}</{the}><p>{_tu(so_tu, goc)}</p>" if so_tu else f"<{the}>{de_muc}</{the}>"


def _trang(*khoi: str) -> str:
    return ('<!doctype html><html><head><meta charset="utf-8"><title>PMC</title></head><body><div id="fulltextcontent">'
            + "".join(khoi) + "</div></body></html>")


TOM_TAT_TRUNG = ("<h2>Abstract</h2>" + _muc("h3", "目的", 110, 2) + _muc("h3", "方法", 150, 3) + _muc("h3", "结果", 170, 4)
                 + _muc("h3", "结论", 80, 5))
TOM_TAT_ANH = ("<h2>Abstract</h2>" + _muc_en("h3", "Objective", 60, "ob") + _muc_en("h3", "Methods", 90, "me")
               + _muc_en("h3", "Results", 110, "rs") + _muc_en("h3", "Conclusion", 50, "co"))
THAM_KHAO_ANH = "<h2>References</h2><ol>" + "".join(f"<li>{_tu(30, f'ref{i}x')}</li>" for i in range(40)) + "</ol>"

# (a) Cùng HÌNH trang 35435192 (Europe PMC): tiêu đề Trung + Anh, hai tóm tắt có cấu trúc, mở bài không đề mục, «1. 资料与方法» ·
# «2. 结果» (mục cha rỗng + tiểu mục) · «3. 讨论», References tiếng Anh. Thân bài ngoài tóm tắt 5 500 chữ Hán ≈ 2 750 từ tương đương.
TRUNG_TOAN_VAN = _trang(
    "<h1>" + _han(24, 1) + "</h1>", "<h1>Validation of synthetic classification criteria</h1>",
    TOM_TAT_TRUNG, TOM_TAT_ANH, "<p>" + _han(500, 6) + "</p>",
    _muc("h2", "1. 资料与方法", 0), _muc("h3", "1.1. 研究对象", 600, 7), _muc("h3", "1.2. 观察指标", 700, 8),
    _muc("h3", "1.3. 统计学分析", 300, 9),
    _muc("h2", "2. 结果", 0), _muc("h3", "2.1. 两组一般资料的比较", 700, 10), _muc("h3", "2.2. 敏感度和特异度", 600, 11),
    _muc("h3", "2.3. 临床特点", 700, 12),
    _muc("h2", "3. 讨论", 1400, 13), THAM_KHAO_ANH)

# (b) Trang tiếng Trung CHỈ có tóm tắt ngắn — đề mục tóm tắt «摘要» (trang tạp chí) hoặc «Abstract» (Europe PMC/PMC).
TRUNG_CHI_TOM_TAT_ZHAIYAO = _trang(
    "<h1>" + _han(24, 1) + "</h1>", "<h2>摘要</h2>", _muc("h3", "目的", 100, 2), _muc("h3", "方法", 150, 3),
    _muc("h3", "结果", 200, 4), _muc("h3", "结论", 80, 5), "<p>关键词：" + _han(12, 6) + "</p>",
    "<h2>Abstract</h2>", f"<p>{_tu(250, 'ab')}</p>", THAM_KHAO_ANH)
TRUNG_CHI_TOM_TAT_ABSTRACT = _trang("<h1>" + _han(24, 1) + "</h1>", TOM_TAT_TRUNG, TOM_TAT_ANH, THAM_KHAO_ANH)

# Ngưỡng tính theo TỪ TƯƠNG ĐƯƠNG (//2): bài ngắn 3 mục IMRaD tiếng Trung, 3 900 chữ Hán ≈ 1 950 từ — bị từ chối như bài tiếng Anh
# cùng cỡ (1 950 từ, 3 mục). Nếu đếm MỖI chữ Hán là một từ thì 3 900 ≥ 2 500 ⇒ lọt.
TRUNG_BAI_NGAN_BA_MUC = _trang(_muc("h2", "资料与方法", 1300, 1), _muc("h2", "结果", 1300, 2), _muc("h2", "讨论", 1300, 3))
ANH_BAI_NGAN_BA_MUC = _trang(_muc_en("h2", "Methods", 650, "me"), _muc_en("h2", "Results", 650, "rs"),
                             _muc_en("h2", "Discussion", 650, "di"))


# Chiều chặt: chữ Hán nay được đếm ⇒ danh mục tham khảo tiếng Trung dài phải bị bỏ khỏi thân bài như References. Trang tường phí:
# tóm tắt + 13 000 chữ Hán tham khảo ≈ 6 500 từ — nếu không bỏ thì lọt ngưỡng 6000 «guideline dài».
def _tuong_phi_tham_khao_trung(de_muc: str) -> str:
    return _trang("<h2>摘要</h2>", _muc("p", "", 300, 1), f"<h2>{de_muc}</h2>",
                  "<ol>" + "".join(f"<li>{_han(130, i)}</li>" for i in range(100)) + "</ol>")


# «摘要» là tóm tắt: tiểu mục 方法/结果/讨论 TRONG tóm tắt không phải đề mục thân bài.
TOM_TAT_ZHAIYAO_DU_BA_NHOM = _trang("<h2>摘要</h2>", _muc("h3", "方法", 200, 1), _muc("h3", "结果", 200, 2),
                                    _muc("h3", "讨论", 200, 3))


def _dem(ban: str):
    """Hàm đếm của bản cổng — tra lúc CHẠY test (mã cũ thiếu hàm ⇒ đỏ đúng test này, không làm hỏng cả tệp lúc thu thập)."""
    return g.dem_tu if ban == "gom" else vd._dem_tu_kho


# ── 1. Hàm đếm «từ tương đương» (d) ──────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("ban", ["gom", "verify_dashboard"])
@pytest.mark.parametrize("chuoi, ky_vong", [
    ("Methods 资料与方法 were used, 结果显示 p<0.05。", 8),  # 4 token Latin + 9 chữ Hán // 2
    ("RA合并FM患者", 4),                                     # chữ Hán dính chữ Latin vẫn tách: RA · FM + 4 // 2
    ("研究，结果。", 2),                                     # dấu câu CJK không phải từ
    ("（研究）", 1),
    ("これはテストです 한국어 문장입니다", 8),                # Kana 8 + Hangul 8 = 16 // 2
    ("中", 0), ("中文", 1), ("中文字", 1),                   # chia 2 làm tròn xuống — ước bảo thủ
    ("\U00020000\U00020001", 1),                             # chữ Hán mở rộng B (ngoài BMP)
])
def test_dem_tu_tuong_duong_tren_chuoi_tron(ban, chuoi, ky_vong):
    assert _dem(ban)(chuoi) == ky_vong


@pytest.mark.parametrize("ban", ["gom", "verify_dashboard"])
@pytest.mark.parametrize("chuoi", ["", "Methods and Results", "  p < 0.05 ;  n = 12 — (95% CI 1.2–3.4)  ",
                                    "Tài liệu tham khảo – kết quả điều trị", "Ünïcödé  naïve café\tŁódź\nÆsir"])
def test_khong_co_chu_cjk_dem_dung_nhu_cu(ban, chuoi):
    assert _dem(ban)(chuoi) == len(chuoi.split())


# ── 2. (a) Toàn văn tiếng Trung qua CẢ HAI bản cổng ─────────────────────────────────────────────────────────────────────
def test_toan_van_tieng_trung_qua_ca_hai_cong():
    ok, ly = g.la_toan_van_html(TRUNG_TOAN_VAN)
    assert ok and "3 nhóm đề mục IMRaD" in ly, ly
    assert vd._la_toan_van_kho(TRUNG_TOAN_VAN)
    assert g.la_toan_van_html(TRUNG_TOAN_VAN, loai_bai=(), tieu_de="")[0], "không cần metadata guideline"


def test_toan_van_tieng_trung_doc_dung_cau_truc_ca_hai_ban():
    pt = g.phan_tich_trang_html(TRUNG_TOAN_VAN)
    assert pt["nhom_imrad"] == {"phuong_phap", "ket_qua", "ban_luan"}, pt["nhom_imrad"]
    assert pt["so_muc_noi_dung"] == 7 and pt["hau_bai"] == ["References"], pt
    assert g.dem_tu(pt["than_bai"]) >= g.SO_TU_TOAN_VAN_IMRAD
    than, tuong_phi, nhom, muc = vd._phan_tich_than_bai_kho(TRUNG_TOAN_VAN)
    assert (nhom, muc, tuong_phi) == ({"phuong_phap", "ket_qua", "ban_luan"}, 7, False)
    assert vd._dem_tu_kho(than) == g.dem_tu(pt["than_bai"])


@pytest.mark.parametrize("chu, nhom", [
    ("引言", "mo_bai"), ("前言", "mo_bai"), ("背景", "mo_bai"), ("一、引言", "mo_bai"),
    ("资料与方法", "phuong_phap"), ("資料與方法", "phuong_phap"), ("材料与方法", "phuong_phap"), ("材料與方法", "phuong_phap"),
    ("对象与方法", "phuong_phap"), ("對象與方法", "phuong_phap"), ("对象和方法", "phuong_phap"), ("方法", "phuong_phap"),
    ("1. 资料与方法", "phuong_phap"), ("1 对象与方法", "phuong_phap"),
    ("结果", "ket_qua"), ("結果", "ket_qua"), ("2 结果", "ket_qua"), ("2　結果", "ket_qua"),
    ("讨论", "ban_luan"), ("討論", "ban_luan"), ("3. 讨论", "ban_luan"), ("四、討論：", "ban_luan"),
])
def test_de_muc_imrad_tieng_trung_vao_dung_nhom_ca_hai_ban(chu, nhom):
    trang = _trang(_muc("h2", chu, 200, 1))
    assert g.phan_tich_trang_html(trang)["nhom_imrad"] == {nhom}
    assert vd._phan_tich_than_bai_kho(trang)[2] == {nhom}


@pytest.mark.parametrize("chu", ["治疗结果比较", "方法学评价", "讨论与展望部分", "研究背景资料"])
def test_cau_chua_tu_imrad_khong_phai_de_muc(chu):
    trang = _trang(_muc("h2", chu, 200, 1))
    assert g.phan_tich_trang_html(trang)["nhom_imrad"] == set()
    assert vd._phan_tich_than_bai_kho(trang)[2] == set()


# ── 3. (b) Không nới: trang tiếng Trung không phải toàn văn bị CẢ HAI bản cổng từ chối ──────────────────────────────────────
@pytest.mark.parametrize("html", [TRUNG_CHI_TOM_TAT_ZHAIYAO, TRUNG_CHI_TOM_TAT_ABSTRACT], ids=["zhaiyao", "abstract"])
def test_trang_tieng_trung_chi_tom_tat_bi_tu_choi(html):
    ok, ly = g.la_toan_van_html(html)
    assert not ok and "không đủ dấu hiệu toàn văn" in ly, ly
    assert not vd._la_toan_van_kho(html)


def test_bai_ngan_tieng_trung_tinh_theo_tu_tuong_duong_nhu_bai_tieng_anh():
    assert g.dem_tu(g.phan_tich_trang_html(TRUNG_BAI_NGAN_BA_MUC)["than_bai"]) < g.SO_TU_TOAN_VAN_IMRAD
    for html in (TRUNG_BAI_NGAN_BA_MUC, ANH_BAI_NGAN_BA_MUC):
        ok, ly = g.la_toan_van_html(html)
        assert not ok and "3 nhóm đề mục IMRaD, 3 mục" in ly, ly
        assert not vd._la_toan_van_kho(html)


@pytest.mark.parametrize("de_muc", ["参考文献", "參考文獻", "参考文献："])
def test_tham_khao_tieng_trung_dai_la_hau_bai(de_muc):
    html = _tuong_phi_tham_khao_trung(de_muc)
    pt = g.phan_tich_trang_html(html)
    assert pt["hau_bai"] == [de_muc] and g.dem_tu(pt["than_bai"]) < 500, pt["hau_bai"]
    ok, ly = g.la_toan_van_html(html)
    assert not ok, ly
    assert not vd._la_toan_van_kho(html)


def test_zhaiyao_la_tom_tat_tieu_muc_khong_tinh():
    pt = g.phan_tich_trang_html(TOM_TAT_ZHAIYAO_DU_BA_NHOM)
    assert pt["nhom_imrad"] == set() and pt["so_muc_noi_dung"] == 0, pt
    _than, _tp, nhom, muc = vd._phan_tich_than_bai_kho(TOM_TAT_ZHAIYAO_DU_BA_NHOM)
    assert nhom == set() and muc == 0


def test_chu_tho_tieng_trung_dung_luat_chu_tho():
    dai, ngan = _han(13000), _han(4000)
    ok, ly = g.la_toan_van_html(dai)
    assert ok and "chữ thô" in ly and ly.startswith("6500 từ"), ly
    assert vd._la_toan_van_kho(dai)
    assert not g.la_toan_van_html(ngan)[0] and not vd._la_toan_van_kho(ngan)


# ── 4. (c) Trang tiếng Anh: kết luận cũ giữ nguyên ở CẢ HAI bản cổng ───────────────────────────────────────────────────────
def _m(the: str, de_muc: str, n: int, goc: str) -> str:
    return "<%s>%s</%s><p>%s</p>" % (the, de_muc, the, " ".join("%s%d" % (goc, i % 89) for i in range(n)))


def _t(*khoi: str) -> str:
    return "<html><body><article><h1>T</h1>" + "".join(khoi) + "</article></body></html>"


_TT = _m("h2", "Abstract", 0, "x") + _m("h3", "Background", 70, "a") + _m("h3", "Methods", 80, "b") + _m("h3", "Results", 90, "c")
_IMRAD = _m("h2", "Introduction", 700, "i") + _m("h2", "Methods", 900, "me") + _m("h2", "Results", 900, "r") + _m("h2", "Discussion", 700, "di")
CA_TIENG_ANH = {
    "Nature không quyền (Access options + tham khảo dài)": (_t(_m("h2", "Key Points", 120, "k"), _m("h2", "Abstract", 250, "ab"),
        _m("h2", "Access options", 30, "ac"), _m("h2", "References", 8000, "re")), False),
    "chỉ tóm tắt + tham khảo dài": (_t(_m("h2", "Abstract", 250, "ab"), _m("h2", "References", 8000, "re")), False),
    "SAGE có quyền (h4 Access options)": (_t(_TT, _IMRAD, _m("h2", "References", 1400, "re"), _m("h4", "Access options", 100, "ac")), True),
    "CMAJ (Interpretation)": (_t(_TT, _m("h2", "Methods", 1200, "me"), _m("h2", "Results", 1200, "r"),
        _m("h2", "Interpretation", 1100, "it")), True),
    "tóm tắt + bình luận dài": (_t(_TT, _m("h2", "Commentary", 2800, "co")), False),
    "guideline dài không IMRaD": (_t(*(_m("h2", "Recommendation %d" % i, 700, "g%d" % i) for i in range(10))), True),
    "bài ngắn IMRaD 1 950 từ 3 mục": (ANH_BAI_NGAN_BA_MUC, False),
    "bài ngắn IMRaD đủ 5 mục": (_t(_m("h2", "Introduction", 300, "i"), _m("h2", "Methods", 400, "m"), _m("h3", "Design", 200, "d"),
        _m("h2", "Results", 400, "r"), _m("h2", "Discussion", 400, "di")), True),
    "trang giới thiệu kho": (_t(_m("h2", "Abstract", 600, "ab"), "<p>Fingerprint Research output Link to publication</p>"), False),
    "chữ thô ≥ 6000 từ": ("Recommendation " + "x " * 7000, True),
    "chữ thô 3000 từ có Methods/Results/Discussion": ("Methods Results Discussion " + "w " * 3000, True),
    "chữ thô 1000 từ": ("w " * 1000, False),
}


@pytest.mark.parametrize("ten", list(CA_TIENG_ANH))
def test_trang_tieng_anh_giu_nguyen_ket_luan_ca_hai_ban(ten):
    html, ky_vong = CA_TIENG_ANH[ten]
    assert g.la_toan_van_html(html)[0] is ky_vong, g.la_toan_van_html(html)[1]
    assert vd._la_toan_van_kho(html) is ky_vong


# ── 5. Hai bản cổng cùng luật ──────────────────────────────────────────────────────────────────────────────────────────
def test_hai_ban_cong_cung_luat_cjk():
    assert g._KY_TU_CJK.pattern == vd._KY_TU_CJK_KHO.pattern
    assert g._DAU_CAU_CJK.pattern == vd._DAU_CAU_CJK_KHO.pattern
    assert [(t, m.pattern) for t, m in g.NHOM_IMRAD_CJK] == [(t, m.pattern) for t, m in vd._NHOM_IMRAD_CJK_KHO]
    assert g.DE_MUC_HAU_BAI_CJK.pattern == vd._DE_MUC_HAU_BAI_CJK_KHO.pattern
    assert g.DE_MUC_TOM_TAT_CJK.pattern == vd._DE_MUC_TOM_TAT_CJK_KHO.pattern
    for html in (TRUNG_TOAN_VAN, TRUNG_CHI_TOM_TAT_ZHAIYAO, TRUNG_CHI_TOM_TAT_ABSTRACT, TRUNG_BAI_NGAN_BA_MUC,
                 _tuong_phi_tham_khao_trung("参考文献"), TOM_TAT_ZHAIYAO_DU_BA_NHOM, _han(13000), _han(4000),
                 *(h for h, _ in CA_TIENG_ANH.values())):
        assert g.la_toan_van_html(html)[0] is vd._la_toan_van_kho(html)


def test_hai_ban_verify_dashboard_trung_byte():
    a = REPO / "sync/skills/cap-nhat-chung-cu-y-khoa/tools/verify_dashboard.py"
    assert a.read_bytes() == (REPO / "sync/skills/dark-analyst/tools/verify_dashboard.py").read_bytes()


# ── 6. Phiên Chrome `--nhan`: toàn văn tiếng Trung vào kho, kiểm kho ngoại tuyến đồng ý; trang chỉ tóm tắt bị từ chối ─────────
T0 = datetime(2026, 12, 13, 13, 0, 0, tzinfo=timezone(timedelta(hours=7)))
LOI = "uỷ quyền phiên: đọc và lưu toàn văn các bài trong phiếu hôm nay"
TEN_NXB = "Peking University Health Science Center"


def _dtv_gia():
    bang = {TEN_NXB: {"ket_luan": "cam", "doi": ("10.19723/",), "mien": ("europepmc.org",)}}

    def nxb_cua(doi="", url="", tieu_de=""):
        return (TEN_NXB, bang[TEN_NXB]) if P._mien(url).endswith("europepmc.org") else (None, None)
    return types.SimpleNamespace(DIEU_KHOAN_NXB=bang, nxb_cua=nxb_cua, uy_quyen_bac_si=lambda ten, hom_nay=None: {"nxb": ten})


def _phien(tmp_path):
    so, kho = tmp_path / "state" / "phien.json", tmp_path / "kho"
    kho.mkdir()
    assert P.mo(LOI, bay_gio=T0, tep=so, dtv=_dtv_gia())[0] == 0
    return so, kho, P.doc_phien(so)["ma"]


def _tai(tmp_path, ma, than):
    t = tmp_path / f"PMID-{PMID}_phien.html"
    t.write_text(f"<!-- ebm-phien:{ma} pmid:{PMID} url:{URL} -->\n{than}", encoding="utf-8")
    return t


def _khong_tra(pm):
    raise AssertionError("trang đã quyết được bằng luật chung — không tra PubMed")


def test_nhan_toan_van_tieng_trung_vao_kho_va_kiem_kho_dong_y(tmp_path):
    so, kho, ma = _phien(tmp_path)
    t = _tai(tmp_path, ma, TRUNG_TOAN_VAN)
    ma_ra, tb = P.nhan(PMID, t, URL, DOI, bay_gio=T0, so=so, kho=kho, dtv=_dtv_gia(), tra_loai_bai=_khong_tra)
    assert ma_ra == 0, tb
    q = kho / f"PMID-{PMID}_CHR.html"
    assert q.is_file() and dtv.la_html_toan_van(q) and vd.co_toan_van_trong_kho(PMID, kho)


@pytest.mark.parametrize("html", [TRUNG_CHI_TOM_TAT_ZHAIYAO, TRUNG_CHI_TOM_TAT_ABSTRACT], ids=["zhaiyao", "abstract"])
def test_nhan_trang_tieng_trung_chi_tom_tat_bi_tu_choi(tmp_path, html):
    so, kho, ma = _phien(tmp_path)
    t = _tai(tmp_path, ma, html)
    ma_ra, tb = P.nhan(PMID, t, URL, DOI, bay_gio=T0, so=so, kho=kho, dtv=_dtv_gia(), tra_loai_bai=_khong_tra)
    assert ma_ra == 3 and not list(kho.iterdir()), tb
    assert t.exists(), "tệp tải về giữ nguyên chỗ cho bác sĩ xem"
