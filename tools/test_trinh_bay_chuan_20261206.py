#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt: CHUẨN TRÌNH BÀY TOÀN HỆ — một nguồn chuẩn, mọi kênh gọi nguồn đó, Python và JavaScript khớp nhau.

VÌ SAO CÓ (bác sĩ 06/12/2026, nguyên văn):
  «Tất cả các vấn đề,văn bản phải được trình bày đồng bộ với các tiểu chuẩn quốc tế,cấu trúc văn bản chuẩn mực ,của một chuẩn cập
  nhật chứng cứ y khoa,của một nghiên cứu y khoa.»
  «Không riêng gì Obsidian mà là vấn đề của hệ thống và phải luôn thể hiện sự đồng bộ từ hệ thống,Endnote,Obsidian.....»
  «…hãy kiểm tra toàn bộ vấn đề trình bày của cả hệ thống,đảm bảo đã được xây dựng đúng chuẩn chứ không thể đi tìm và sửa từng vấn
  đề nhỏ nhặt được»

Nguyên nhân gốc: luật trình bày 05/12 chỉ cài ở bộ sinh Obsidian; dashboard, Word, bản đọc mỗi nơi tự trình bày nên lệch nhau.
Nguồn chuẩn duy nhất: `sync/skills/cap-nhat-chung-cu-y-khoa/tools/trinh_bay_chuan.py` (bản JS: khối EBM-TRINH-BAY-CHUAN).

Khoá ở đây (mã thật, fixture offline, không PII):
  1. Hành vi lõi: CHỮ HOA nhấn mạnh ⇒ chữ thường in đậm; viết tắt, tên tác giả, nhãn [CẦN …], trích «…» giữ nguyên; danh từ riêng
     viết hoa đúng; ngày dd/mm/yyyy; kết luận đánh số + giới hạn + lịch sử mới nhất trước; ghi chú dồn tách khỏi nội dung.
  2. BẢO TOÀN chữ: chỉ đổi bố cục — mọi ca mẫu `bao_toan=True` và dãy chữ của đầu ra trùng đầu vào.
  3. Python ↔ JavaScript trùng KẾT QUẢ trên cùng bộ mẫu (node; thiếu node ⇒ SKIP CÓ LÝ DO, riêng CI thì ĐỎ — chưa kiểm ≠ đạt).
  4. Khối JS/CSS trong 4 template trùng nguồn (`tools/dong_bo_khoi_trinh_bay.py` mã 0).
  5. DÂY NỐI: mọi bộ sinh gọi nguồn chuẩn trên DÒNG THI HÀNH (AST cho Python; dòng mã không phải chú thích cho template).
  6. Chữ độc (XSS) ở MỌI trường văn bản không lọt ra HTML của hai template (chạy engine thật trên DOM giả).
Kiểm đột biến: trỏ TBC_JS_UNDER_TEST / EW_TEMPLATE_UNDER_TEST / DA_TEMPLATE_UNDER_TEST tới bản đã gây đột biến.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa"
NGUON = SKILL / "tools" / "trinh_bay_chuan.py"
KHOI_JS = Path(os.environ.get("TBC_JS_UNDER_TEST") or (SKILL / "templates" / "_khoi-trinh-bay-chuan.js"))
EW = Path(os.environ.get("EW_TEMPLATE_UNDER_TEST") or (SKILL / "templates" / "web-dashboard-evidence-workbench.html"))
DA = Path(os.environ.get("DA_TEMPLATE_UNDER_TEST") or (SKILL / "templates" / "web-dashboard-dark-analyst.html"))
NODE = shutil.which("node")


def _nap(ten: str, duong: Path):
    spec = importlib.util.spec_from_file_location(ten, str(duong))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


T = _nap("trinh_bay_chuan_test_20261206", NGUON)


def _can_node():
    if NODE:
        return NODE
    if os.environ.get("CI", "").lower() == "true":
        pytest.fail("CI không có node — không kiểm được bản JavaScript của chuẩn trình bày (chưa kiểm ≠ đạt)")
    pytest.skip("không có node trong PATH — CHƯA KIỂM ĐƯỢC bản JavaScript (không phải ĐẠT)")


def _chu(s: str) -> list:
    """Dãy từ (không phân biệt hoa thường, bỏ thẻ HTML/định dạng) — so bảo toàn chữ."""
    return re.findall(r"\w+", re.sub(r"<[^>]+>", " ", s).lower())


# ───────────────────────────── 1. hành vi lõi ─────────────────────────────
@pytest.mark.parametrize("vao, ra", [
    ("KHÔNG dùng ở bệnh nhân suy THẬN NẶNG", "<strong>Không</strong> dùng ở bệnh nhân suy <strong>thận nặng</strong>"),
    ("ƯCMC hoặc CHẸN THỤ THỂ", "ƯCMC hoặc <strong>chẹn thụ thể</strong>"),
    ("chứng cứ CAO cho giảm đau", "chứng cứ <strong>cao</strong> cho giảm đau"),          # từ không dấu có trong danh sách
    ("SUY TIM mọi mức độ", "<strong>Suy tim</strong> mọi mức độ"),                       # cụm toàn từ không dấu
    ("dữ liệu VIỆT NAM còn ít", "dữ liệu <strong>Việt Nam</strong> còn ít"),             # danh từ riêng viết hoa lại
    ("theo CHÂU ÂU và HÀN QUỐC", "theo <strong>châu Âu</strong> và <strong>Hàn Quốc</strong>"),
])
def test_chu_hoa_nhan_manh_thanh_chu_thuong_in_dam(vao, ra):
    assert T.html_nhan_manh(vao) == ra
    assert _chu(T.html_nhan_manh(vao)) == _chu(vao)


@pytest.mark.parametrize("giu", [
    "ĐTĐ típ 2 + CKD", "CHA₂DS₂-VA ≥2", "DOAC ưu tiên", "aHR 0,80", "SERVE-HF và STRONG-HF", "LVEF ≤40%",
    "Barkun AN, Saltzman JR", "Korevaar TIM, Leung AM", "Lipson DA và cs.",     # chữ viết tắt tên tác giả (đo trên kho thật)
    "«KHÔNG dùng» theo nguồn",                                                   # trích nguyên văn
])
def test_viet_tat_ten_tac_gia_trich_nguyen_van_giu_nguyen(giu):
    assert T.html_nhan_manh(giu) == T.html_nhan_manh(giu).replace("<strong>", "") and "<strong>" not in T.html_nhan_manh(giu)


def test_nhan_he_thong_trong_ngoac_vuong_khong_doi():
    assert T.html_nhan_manh("[CẦN NGUỒN TOÀN VĂN] KHÔNG dùng") == "[CẦN NGUỒN TOÀN VĂN] <strong>không</strong> dùng"


def test_ngay_mot_cach_ghi():
    assert T.ngay_vn("2026-12-06") == "06/12/2026"
    assert T.ngay_vn("2026-12-06T08:00:00") == "06/12/2026"
    assert T.ngay_vn("12/2026") == "12/2026"            # không phải ISO ⇒ giữ nguyên, không đoán


def test_tieu_de_chi_neu_chu_de_ghi_chu_phien_ban_xuong_lich_su():
    assert T.tach_tieu_de("Suy tim mạn — chẩn đoán và điều trị (cập nhật 12/11/2026: ESC 2026)") == \
        ("Suy tim mạn — chẩn đoán và điều trị", "cập nhật 12/11/2026: ESC 2026")
    assert T.tach_eyebrow("Tim mạch · Ngoại trú — bản nối tiếp 05/12/2026") == ("Tim mạch · Ngoại trú", ["bản nối tiếp 05/12/2026"])


KET_LUAN = ("Suy tim phân suất tống máu giảm: dùng ĐỦ bốn nhóm thuốc nền. Khởi trị SỚM trong 2 tuần. "
            "⚠ Chứng cứ ở người ≥80 tuổi còn hạn chế. Cập nhật 12/11/2026: thêm finerenone theo ESC 2026. "
            "Bản nối tiếp 05/12/2026: bổ sung NNT. Cần bác sĩ kiểm chứng.")


def test_ket_luan_danh_so_luu_y_rieng_lich_su_moi_nhat_truoc():
    k = T.cau_truc_ket_luan(KET_LUAN)
    assert k["bao_toan"] is True and k["kiem_chung"] is True
    assert k["y"] == [["Suy tim phân suất tống máu giảm: dùng ĐỦ bốn nhóm thuốc nền."], ["Khởi trị SỚM trong 2 tuần."]]
    assert k["luu_y"] == ["⚠ Chứng cứ ở người ≥80 tuổi còn hạn chế."]
    assert [x["ngay"] for x in k["lich_su"]] == ["05/12/2026", "12/11/2026"]
    h = T.html_ket_luan(KET_LUAN)
    assert h.index("<ol") < h.index(T.TIEU_DE_LUU_Y) < h.index(T.TIEU_DE_LICH_SU)
    assert h.index("05/12/2026") < h.index("12/11/2026")


TRUONG_DON = ("Đề xuất dùng SGLT2i | ĐẶT CẠNH: ESC 2026 khác chiều (12/11/2026) · "
              "Đã kiểm phiên bản 01/12/2026: bản mới nhất")


def test_ghi_chu_don_trong_truong_tach_thanh_muc_rieng_ten_co_dinh():
    pd = T.phan_doan(TRUONG_DON)
    assert pd["bao_toan"] is True
    assert pd["chinh"] == ["Đề xuất dùng SGLT2i"]
    assert [(g["loai"], g["nhan"], g["ngay"]) for g in pd["ghi_chu"]] == [
        ("dat_canh", "Đặt cạnh (chưa phán chiều)", "12/11/2026"), ("kiem_phien_ban", "Kiểm phiên bản", "01/12/2026")]
    assert {k for k, _, _ in T.LOAI_GHI_CHU} >= {"cho_bac_si", "dat_canh", "kiem_phien_ban", "vuot_qua", "muc_doc", "lich_su"}


def test_noi_dung_co_dau_gach_dung_khong_bi_cat():
    pd = T.phan_doan("Liều 5 mg | tối đa 10 mg mỗi ngày")
    assert pd["chinh"] == ["Liều 5 mg | tối đa 10 mg mỗi ngày"] and pd["ghi_chu"] == []


MUC = {"id": "ITEM-1", "action": TRUONG_DON, "effect": {"hr": 0.8},
       "effectText": "HR 0,80 (0,73–0,87). Lượt vượt-qua 03/12/2026: không có bản mới",
       "flag": "CẦN BÁC SĨ duyệt chiều khuyến cáo", "monitoring": "Kali sau 1 tuần"}


def test_the_muc_ten_truong_thong_nhat_viec_cho_bac_si_va_doi_chieu_rieng():
    th = T.the_muc(MUC)
    assert th["bao_toan"] is True
    assert [(k, ten) for k, ten, _ in th["truong"]] == [
        ("action", "Khuyến cáo / hành động"), ("effectText", "Hiệu số (theo nguồn)"), ("monitoring", "Theo dõi")]
    assert [g["noi_dung"] for g in th["cho_bac_si"]] == [["CẦN BÁC SĨ duyệt chiều khuyến cáo"]]
    assert [g["loai"] for g in th["doi_chieu"]] == ["dat_canh", "kiem_phien_ban", "vuot_qua"]
    assert T.ten_truong("effectText", {}) == "Tóm tắt nghiên cứu (theo nguồn)"   # quyết định hiệu đính 18/08/2026
    h = T.html_ghi_chu_muc(th)
    assert T.TIEU_DE_CHO_BAC_SI in h and T.TIEU_DE_DOI_CHIEU in h


def test_bao_toan_chu_tren_moi_ca_mau():
    for s in (KET_LUAN, TRUONG_DON, MUC["effectText"], MUC["flag"]):
        pd = T.phan_doan(s)
        ra = " ".join(pd["chinh"] + [x for g in pd["ghi_chu"] for x in g["noi_dung"]])
        if pd["kiem_chung"]:          # câu nhắc «Cần bác sĩ kiểm chứng.» tách thành cờ — sản phẩm nào cũng in lời nhắc riêng
            ra += " Cần bác sĩ kiểm chứng."
        assert pd["bao_toan"] is True and sorted(_chu(ra)) == sorted(_chu(s))


def test_khong_cat_doan_ben_trong_ngoac():
    """Lỗi THẬT 06/12/2026 (PMID 42683623, Polyp đại trực tràng): «ACG 2026 (GRADE; đọc toàn văn 30/10/2026): …» bị cắt tại «; »
    ⇒ nội dung còn «ACG 2026 (GRADE», toàn bộ hiệu số chạy sang ghi chú «Mức đọc nguồn» trên dashboard, Word, Obsidian, EndNote."""
    s = ("ACG 2026 (GRADE; đọc toàn văn 30/10/2026): ≥20 u tuyến tích luỹ ⇒ khuyến cáo xét nghiệm đa gen dòng mầm (mạnh, chứng cứ "
         "thấp). USMSTF 2020 (đã đọc toàn văn): >10 u tuyến có thể cần cân nhắc xét nghiệm di truyền.")
    pd = T.phan_doan(s)
    assert pd["bao_toan"] is True and pd["ghi_chu"] == []
    assert pd["chinh"][0].startswith("ACG 2026 (GRADE; đọc toàn văn 30/10/2026): ≥20 u tuyến")
    assert T.phan_doan("Liều (5 mg · tối đa 10 mg) · ghi chú: chưa đối chiếu")["chinh"] == ["Liều (5 mg · tối đa 10 mg)"]
    # ngoài ngoặc vẫn tách ghi chú như cũ; ngoặc đóng thừa («1)») không chặn việc tách
    pd2 = T.phan_doan("1) uống sáng · 2) uống tối; đã kiểm phiên bản 2026")
    assert pd2["chinh"] == ["1) uống sáng", "2) uống tối"] and [g["loai"] for g in pd2["ghi_chu"]] == ["kiem_phien_ban"]


def test_noi_doan_giu_dau_phan_cach():
    """Lỗi THẬT 06/12/2026 (khối EndNote PMID 41733407): «Cập nhật thông tin · KHÔNG nới lỏng…» ghép bằng dấu cách thành «Cập nhật
    thông tin Không nới lỏng…» — hai mệnh đề dính nhau."""
    assert T.noi_doan(T.phan_doan("Cập nhật thông tin · KHÔNG nới lỏng cảnh báo ở phụ nữ")["chinh"], T.van_ban_thuong) == \
        "Cập nhật thông tin · Không nới lỏng cảnh báo ở phụ nữ"
    assert T.noi_doan(["Câu một.", "câu hai", "câu ba:", "x"]) == "Câu một. câu hai · câu ba: x"
    assert T.noi_doan(["A.", "B"], T.html_nhan_manh) == "A. B"    # dấu nối xét trên chữ GỐC, không trên thẻ HTML
    assert T.noi_doan([]) == "" and T.noi_doan(None) == ""
    # ghi chú nhiều đoạn (Markdown + HTML, Việc chờ bác sĩ + Đối chiếu) cũng giữ « · »
    th = T.the_muc({"action": "Đánh giá khẩn. Thẩm định máy trong phiên · chưa qua người kiểm",
                    "flag": "Cần bác sĩ duyệt chiều · ưu tiên tuần này"})
    md = "\n".join(T.md_ghi_chu_muc(th))
    assert "Thẩm định máy trong phiên · Chưa qua người kiểm" in md and "Cần bác sĩ duyệt chiều · Ưu tiên tuần này" in md
    h = T.html_ghi_chu_muc(th)
    assert "Thẩm định máy trong phiên · Chưa qua người kiểm" in h and "Cần bác sĩ duyệt chiều · Ưu tiên tuần này" in h


# ───────────────────────────── 2. Python ↔ JavaScript ─────────────────────────────
MAU_CHUOI = [
    "KHÔNG dùng ở bệnh nhân suy THẬN NẶNG", "chứng cứ CAO", "SUY TIM mọi mức độ", "dữ liệu VIỆT NAM", "Barkun AN, Saltzman JR",
    "Korevaar TIM", "[CẦN NGUỒN TOÀN VĂN] KHÔNG dùng", "«KHÔNG dùng»", "① KHÔNG dùng", "CHA₂DS₂-VA ≥2", "ĐTĐ típ 2",
    KET_LUAN, TRUONG_DON, MUC["effectText"], "Liều 5 mg | tối đa 10 mg", "Ngày 3 tháng 12 năm 2026: rà lại 20261203",
    "MỘT — dùng sớm. HAI — tăng liều nhanh.", "(1) đầu tiên (2) thứ hai", "<img src=x onerror=alert(1)> KHÔNG",
    # lỗi lõi sửa 06/12/2026 — hai bản phải cùng hành vi
    "doi:10.1002/14651858.CD012967.pub2. Xem www.NEJM.org", "TEER (TRILUMINATE, Tri.Fr): kiểm chứng.BỔ SUNG",
    "CAT ≥ 10, VÀ HOẶC FEV1 < 50%", "sàng lọc Ý TƯỞNG TỰ SÁT trước", "Vitamin D Ở NGƯỜI CAO TUỔI",
    "hiệu lực 2023-10-09 · cập nhật 2026-12-06T10:30 [2026-01-01] «2025-11-04» https://x.org/2026-01-01",
    "• Kiểm 2026-11-06: PubMed. Ngày 2026-11-07. tệp bao-cao-2026-11-13.md",
    "tương tác p=0,83. Ở EF ≥60%, riêng. Ở COPD, trích máu", "Ở SENATOR, Ý TƯỞNG TỰ SÁT", "xong.** KHÔNG DÙNG thuốc",
    "khoá lúc 2026-12-04T05:56:42Z (G1) · ảnh chụp 2026-12-06 07:03:29+07:00 · lệch 2026-12-31T20:15:00-05:00 · sai 2026-13-45T10:00Z",
    "Tổng hợp 2026-07-23/24 từ bảy nguồn (prompt 2026-11-20c); đợt 2026-07-23/05; mã 2026-11-20ca",
    "2026-12-04T20:30:00Z", "Kết quả: ⚪ CHƯA ĐO ĐƯỢC", "5 m² KHÔNG đổi", "Kết luận. ⚠️ KHÔNG DÙNG",
    # v1.2 (06/12/2026): không cắt bên trong ngoặc — hai bản phải cùng hành vi
    "ACG 2026 (GRADE; đọc toàn văn 30/10/2026): ≥20 u tuyến ⇒ xét nghiệm. USMSTF 2020 (đã đọc toàn văn): >10 u tuyến",
    "Cập nhật thông tin · KHÔNG nới lỏng cảnh báo ở phụ nữ", "Liều (5 mg · tối đa 10 mg) · đã kiểm phiên bản 2026",
    "1) uống sáng · 2) uống tối; đã kiểm phiên bản 2026", "[x; đặt cạnh ITEM-07] — xem thêm",
    # v1.3 (06/12/2026): chỉ VẦN có thật mới là âm tiết — chữ viết tắt/số La Mã giữ nguyên, từ Việt (cả không dấu) vẫn hạ
    "KHÔNG PII, KHÔNG bịa", "ĐTĐ TÍP II và GIAI ĐOẠN III", "AGREE II CHƯA chấm", "KHÔNG dùng CEA đơn độc", "LƯU Ý: KHÔNG DÙNG",
    "GIỮ NGUYÊN QUYẾT ĐỊNH", "LUU Y MUON", "KHUYẾN CÁO MỚI NGƯỜI CAO TUỔI", "CHUYỂN TUYẾN NGAY", "theo EAU KHÔNG khuyến cáo",
    # v1.4 (27/12/2026): số mũ viết dính ⇒ ký tự mũ; hai bản phải cùng bảng, cùng vùng giữ nguyên
    "giảm tiểu cầu (<50 × 109/L), HBV DNA >10^7 IU/mL, 5 × 10-8, 2 x 10^(-3)", "BMI ≥30 kg/m2; eGFR <60 mL/phút/1,73 m2 [3 mm2]",
    "dị biệt I2 81%; I2 = 0%; I2, tau2 và khoảng dự báo; χ2 (1) = 19,9; R2 = 0,927; I^2 &lt; 50%", "18F-FDG, 99mTc và 123I; Ca2+ 1,1 mmol/L",
    "bản in «0.5×109 per litre», mất định dạng số mũ", "thụ thể I2R, vitamin B2, 1·10–1·26, 103/µL, day-1, km2_linh_vuc, T2DM, CO2",
    "https://x.org/18F-FDG?m2=1 · doi:10.1016/j.x.18F-FDG.m2 · `kg/m2` · <a href=\"a/18F-FDG\">18F-FDG</a>", "mL·kg−1·min−1 KHÔNG đổi, nốt <80 mm3", "eGFR 45 mL·min−1·1,73 m−2, 90 ml min−1 [1.73 m]−2",
    "thuần (I2 61 phần trăm), I2 đến 79%; không báo I2; bằng I2, Tau2 và Chi2; I2 0,56–0,97", "the I1 and I2 groups; nhánh (I2), Can thiệp I2 40 mg; R2 — đề nghị",
    "hạ Na+ + tăng K+; (Na+ + K+), bơm H+/K+; vitamin K+ D, HLA-B27+", "[18F]FDG, (18F)FDG, [14C]metformin, 18F-FCH; test hơi thở urê (13C/14C), 13C- or 14C-UBT; tối đa (14C), 14A–14C",
]
_CHAY_JS = r"""
const fs=require('fs');const src=fs.readFileSync(process.argv[1],'utf8');   // node -e: argv[1] là đối số đầu
const TBC=new Function(src+';return TBC;')();
const v=JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify({
  nm:v.s.map(x=>TBC.htmlNhanManh(x)), vt:v.s.map(x=>TBC.vanBanThuong(x)), pd:v.s.map(x=>TBC.phanDoan(x)),
  nd:v.s.map(x=>TBC.noiDoan(TBC.phanDoan(x).chinh,TBC.vanBanThuong)), kl:v.s.map(x=>TBC.htmlKetLuan(x)), ck:v.s.map(x=>TBC.cauTrucKetLuan(x)), td:v.s.map(x=>TBC.tachTieuDe(x)),
  ng:v.s.map(x=>TBC.ngayVn(x)), kh:v.s.map(x=>TBC.chuanKyHieu(x)), bang:TBC.KY_HIEU.map(r=>r.source.split('\\/').join('/')), tm:v.m.map(it=>TBC.htmlGhiChuMuc(TBC.theMuc(it))),
  tmc:v.m.map(it=>TBC.theMuc(it).truong.map(([k,t,c])=>[k,t,TBC.htmlDoan(c)])), the:TBC.THE_MUC}));
"""


def test_python_va_javascript_trung_ket_qua():
    node = _can_node()
    muc = [MUC, {"id": "X", "effectText": "Đáp ứng 61% so với 38%", "vn": "Bối cảnh VIỆT NAM: BHYT chi trả"},
           {"id": "Y", "action": "Đánh giá khẩn. Thẩm định máy trong phiên · CHƯA qua người kiểm",
            "flag": "Cần bác sĩ duyệt chiều · ưu tiên tuần này"}]
    kq = subprocess.run([node, "-e", _CHAY_JS, str(KHOI_JS)], input=json.dumps({"s": MAU_CHUOI, "m": muc}, ensure_ascii=False),
                        capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert kq.returncode == 0, kq.stderr[-3000:]
    js = json.loads(kq.stdout)
    py = json.loads(json.dumps({
        "nm": [T.html_nhan_manh(x) for x in MAU_CHUOI], "vt": [T.van_ban_thuong(x) for x in MAU_CHUOI],
        "pd": [T.phan_doan(x) for x in MAU_CHUOI],
        "nd": [T.noi_doan(T.phan_doan(x)["chinh"], T.van_ban_thuong) for x in MAU_CHUOI], "kl": [T.html_ket_luan(x) for x in MAU_CHUOI],
        "ck": [T.cau_truc_ket_luan(x) for x in MAU_CHUOI], "td": [list(T.tach_tieu_de(x)) for x in MAU_CHUOI],
        "ng": [T.ngay_vn(x) for x in MAU_CHUOI], "kh": [T.chuan_ky_hieu(x) for x in MAU_CHUOI],
        "bang": list(T.KY_HIEU), "tm": [T.html_ghi_chu_muc(T.the_muc(it)) for it in muc],
        "tmc": [[[k, t, T.html_doan(c)] for k, t, c in T.the_muc(it)["truong"]] for it in muc],
        "the": [list(x) for x in T.THE_MUC]}, ensure_ascii=False))
    for khoa in py:
        lech = [i for i, (a, b) in enumerate(zip(py[khoa], js[khoa])) if a != b]
        assert len(py[khoa]) == len(js[khoa]) and not lech, (khoa, [(py[khoa][i], js[khoa][i]) for i in lech[:2]])


def test_khoi_trinh_bay_trong_moi_template_trung_nguon():
    kq = subprocess.run([sys.executable, str(REPO / "tools" / "dong_bo_khoi_trinh_bay.py")], capture_output=True, text=True,
                        encoding="utf-8", timeout=120)
    assert kq.returncode == 0, kq.stdout[-2000:] + kq.stderr[-2000:]


def test_hai_ban_nguon_chuan_trung_byte():
    assert NGUON.read_bytes() == (REPO / "sync" / "skills" / "dark-analyst" / "tools" / "trinh_bay_chuan.py").read_bytes()


# ───────────────────────────── 3. dây nối ─────────────────────────────
def _goi_tbc(nut) -> set:
    """Tên thuộc tính TBC.<x> được GỌI trong một nút AST (chỉ dòng thi hành — chú thích/chuỗi không tính)."""
    return {n.func.attr for n in ast.walk(nut) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and isinstance(n.func.value, ast.Name) and n.func.value.id == "TBC"}


def _ham(duong: Path, ten: str):
    cay = ast.parse(duong.read_text(encoding="utf-8"))
    for n in ast.walk(cay):
        if isinstance(n, ast.FunctionDef) and n.name == ten:
            return n
    raise AssertionError("%s không còn hàm %s()" % (duong.name, ten))


@pytest.mark.parametrize("tep, ham, can", [
    (SKILL / "tools" / "build_dashboard_docx.py", "build_item_table", {"the_muc"}),
    (SKILL / "tools" / "make_derivatives.py", "y_ket_luan", {"cau_truc_ket_luan"}),
    (REPO / "tools" / "build_ban_doc_chung_cu.py", "normalize_title", {"van_ban_thuong"}),
    (REPO / "tools" / "build_ban_doc_chung_cu.py", "nhan_manh_html", {"html_nhan_manh"}),
    (REPO / "tools" / "build_ban_doc_chung_cu.py", "hieu_qua_chinh", {"phan_doan"}),
    (REPO / "tools" / "obsidian_van_de.py", "_o_doan", {"md_nhan_manh"}),
])
def test_bo_sinh_python_goi_nguon_chuan(tep, ham, can):
    assert can <= _goi_tbc(_ham(tep, ham)), "%s::%s() phải gọi TBC.%s" % (tep.name, ham, sorted(can))


def test_obsidian_chu_de_goi_nguon_chuan():
    goi = _goi_tbc(ast.parse((REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8")))
    # noi_doan (v1.2): «Việc chờ bác sĩ» nhiều đoạn giữ « · », không ghép bằng dấu cách
    assert {"the_muc", "md_ket_luan", "md_nhan_manh", "tach_tieu_de", "van_ban_thuong", "noi_doan"} <= goi


def _dung_tbc(nut) -> set:
    """Tên thuộc tính TBC.<x> được GỌI hoặc TRUYỀN làm đối số (vd `TBC.noi_doan(..., TBC.van_ban_thuong)`) trong một nút AST."""
    return {n.attr for n in ast.walk(nut) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "TBC"}


@pytest.mark.parametrize("tep, ham, goi, dung", [
    (REPO / "tools" / "tom_tat_endnote_vi.py", "_chu_chuan", {"phan_doan", "noi_doan"}, {"van_ban_thuong"}),
    (REPO / "tools" / "tom_tat_endnote_vi.py", "_dong_doi_chieu", {"the_muc", "noi_doan"}, {"van_ban_thuong"}),
    (REPO / "tools" / "tom_tat_endnote_vi.py", "_khoi_muc", {"the_muc"}, set()),
    (REPO / "tools" / "build_ban_doc_chung_cu.py", "hieu_qua_chinh", {"phan_doan", "noi_doan"}, {"html_nhan_manh"}),
])
def test_endnote_goi_nguon_chuan(tep, ham, goi, dung):
    nut = _ham(tep, ham)
    assert goi <= _goi_tbc(nut), "%s::%s() phải gọi TBC.%s" % (tep.name, ham, sorted(goi))
    assert dung <= _dung_tbc(nut), "%s::%s() phải dùng TBC.%s" % (tep.name, ham, sorted(dung))


def test_khoi_endnote_tach_ghi_chu_doi_chieu_va_giu_dau_phan_cach():
    """Hai lỗi THẬT của khối ĐỌC NHANH EndNote đo 06/12/2026 trên thư viện thật (chạy thử chỉ-đọc, 1.974 bản ghi sẽ đổi):
    «Thẩm định máy trong phiên … — chưa qua người kiểm» (ghi chú đối chiếu) biến mất; « · » giữa hai mệnh đề bị nuốt."""
    import tom_tat_endnote_vi as TT  # noqa: PLC0415
    it = {"flag": "Cập nhật thông tin · KHÔNG nới lỏng cảnh báo ở phụ nữ",
          "action": "Đánh giá khẩn. Thẩm định máy trong phiên (06/12/2026) — chưa qua người kiểm",
          "monitoring": "Thẩm định máy: trường không in trong khối"}
    assert TT._chu_chuan(it["flag"]) == "Cập nhật thông tin · Không nới lỏng cảnh báo ở phụ nữ"
    assert TT._chu_chuan(it["action"]) == "Đánh giá khẩn."
    dc = TT._dong_doi_chieu(it)
    assert dc[0] == TT.NHAN_DONG["doi_chieu"] + ":" and len(dc) == 2, dc
    assert "Thẩm định máy trong phiên (06/12/2026) — chưa qua người kiểm" in dc[1] and "Khuyến cáo / hành động" in dc[1]
    assert TT.NHAN_DONG["doi_chieu"].endswith(T.TIEU_DE_DOI_CHIEU.upper())       # một bộ chữ với mọi kênh
    assert all(ord(c) <= 0xFFFF for c in TT.NHAN_DONG["doi_chieu"])               # EndNote đổi ký tự ngoài BMP thành «?»
    assert TT._dong_doi_chieu({"action": "Không có ghi chú"}) == []
    # dòng THI HÀNH của _khoi_muc phải nối khối đối chiếu (chú thích/chuỗi cùng tên không tính)
    goi = {n.func.id for n in ast.walk(_ham(REPO / "tools" / "tom_tat_endnote_vi.py", "_khoi_muc"))
           if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert "_dong_doi_chieu" in goi


@pytest.mark.parametrize("tep", ["build_dashboard_docx.py", "make_derivatives.py", "build_ban_doc_chung_cu.py"])
def test_ban_sao_ky_nghe_trung_byte_giua_hai_noi(tep):
    if tep == "build_ban_doc_chung_cu.py":
        assert (REPO / "tools" / tep).read_bytes() == (SKILL / "tools" / tep).read_bytes()
    else:
        assert (SKILL / "tools" / tep).read_bytes() == (REPO / "sync" / "skills" / "dark-analyst" / "tools" / tep).read_bytes()


_CAM_TEMPLATE = re.compile(r"escHtml\(\s*(?:e|it|s)\.(?:action|effectText|gradeSource|monitoring|vn|safety|flag|population"
                           r"|conclusion|doNow|dontDo|redFlags)\b")


@pytest.mark.parametrize("tpl", [EW, DA], ids=["EW", "DA"])
def test_template_khong_in_truong_van_ban_bang_escHtml_tho(tpl):
    """Trường văn bản phải qua TBC (tmH/tmNgan/htmlNhanManh) — escHtml thô in nguyên CHỮ HOA và ghi chú dồn."""
    vi_pham = [ln.strip()[:160] for ln in tpl.read_text(encoding="utf-8").splitlines()
               if not ln.lstrip().startswith(("//", "*", "/*")) and _CAM_TEMPLATE.search(ln)]
    assert not vi_pham, vi_pham
    s = tpl.read_text(encoding="utf-8")
    for goi in ("TBC.htmlKetLuan(", "TBC.theMuc(", "TBC.htmlGhiChuMuc(", "TBC.htmlNhanManh(e.title"):
        assert goi in s, "%s thiếu lời gọi %s" % (tpl.name, goi)


# ───────────────────────────── 4. chữ độc ở mọi trường ─────────────────────────────
DOC = "<img src=x onerror=alert(1)> KHÔNG"
_DOM_GIA = r"""
const __els=new Map();
function __el(id){if(!__els.has(id))__els.set(id,{id,innerHTML:'',textContent:'',value:'',style:{},dataset:{},
  classList:{add(){},remove(){},toggle(){},contains(){return false}},addEventListener(){},click(){},focus(){},
  querySelector(){return __el('qs')},querySelectorAll(){return []},appendChild(){},setAttribute(){}});return __els.get(id);}
globalThis.document={getElementById:__el,querySelector:s=>__el('qs:'+s),querySelectorAll:()=>[],
  createElement:t=>__el('ce:'+t),addEventListener(){},title:'',body:__el('body')};
globalThis.window=globalThis;
"""


def _du_lieu_doc() -> dict:
    truong = ("title", "action", "effectText", "gradeSource", "gradeBy", "monitoring", "vn", "safety", "flag", "population")
    it = {k: DOC for k in truong}
    it.update({"id": "DOC-1", "source": "Nguồn giả", "design": "RCT", "gradeLevel": "moderate", "decision": "apply",
               "groups": [], "pico": {"P": [DOC, "match"]}})
    it2 = dict(it, id="DOC-2", effect={"measure": "HR", "hr": 0.8, "lo": 0.7, "hi": 0.9, "ci": "0,7–0,9", "favors": True})
    return {"meta": {"eyebrow": DOC, "question": DOC, "updated": "2026-12-06", "pico": {k: DOC for k in "PICO"}},
            "etd": {"recommendation": DOC, "strength": "strong", "benefits": DOC},
            "summary": {"conclusion": DOC + ". Bản nối tiếp 05/12/2026: " + DOC, "doNow": [DOC], "dontDo": [DOC], "redFlags": [DOC]},
            "items": [it, it2]}


def _script(tpl: Path) -> str:
    html = tpl.read_text(encoding="utf-8")
    scripts = re.findall(r"<script>(.*?)</script>", html[html.index("<body>"):], re.S)
    assert len(scripts) == 1
    s = scripts[0]
    dau, moc = s.index("const DATA = {"), s.index("HẾT KHỐI DATA")
    return s[:dau] + "const DATA = " + json.dumps(_du_lieu_doc(), ensure_ascii=False) + ";\n" + s[s.rfind("/*", 0, moc):]


_KHAI = {
    "EW": r""";(()=>{for(const it of DATA.items){state.selected=it.id;renderDetail();tableView([it]);}
          for(const t of ['cqv','tbl','li','etd','q']){try{state.tab=t;renderCenter();}catch(e){}}
          console.log(JSON.stringify([...__els.values()].map(x=>x.innerHTML).join('\n')));})();""",
    "DA": r""";(()=>{for(const it of DATA.items){state.open=it.id;render();}
          console.log(JSON.stringify([...__els.values()].map(x=>x.innerHTML).join('\n')));})();""",
}


@pytest.mark.parametrize("ten, tpl", [("EW", EW), ("DA", DA)])
def test_chu_doc_o_moi_truong_khong_lot_ra_html(ten, tpl):
    node = _can_node()
    kq = subprocess.run([node, "-"], input=_DOM_GIA + _script(tpl) + _KHAI[ten], capture_output=True, text=True,
                        encoding="utf-8", timeout=120)
    assert kq.returncode == 0, kq.stderr[-3000:]
    ra = json.loads(kq.stdout.strip().splitlines()[-1])
    assert "<img src=x" not in ra, "chữ độc lọt ra HTML của %s" % ten
    assert ra.count("&lt;img src=x") >= 8, "phép thử không chạm đủ trường (chưa kiểm ≠ đạt)"
    assert "<strong>không</strong>" in ra or "<strong>Không</strong>" in ra   # chuẩn nhấn mạnh có chạy trên trường đó


# ───────────────────────────── 5. lỗi lõi phát hiện khi đo toàn hệ (06/12/2026) ─────────────────────────────
def test_cham_trong_doi_url_ten_viet_tat_khong_bi_chen_khoang_trang():
    assert T.chuan_hoa("doi:10.1002/14651858.CD012967.pub2") == "doi:10.1002/14651858.CD012967.pub2"
    assert T.chuan_hoa("www.NEJM.org · Tri.Fr · mã ABC.NCT01234567") == "www.NEJM.org · Tri.Fr · mã ABC.NCT01234567"
    assert T.chuan_hoa("kiểm chứng.BỔ SUNG; năm 2026.Bổ sung") == "kiểm chứng. BỔ SUNG; năm 2026. Bổ sung"   # câu dính vẫn tách


def test_cum_chu_hoa_khong_nuot_ky_hieu_co_so():
    assert T.doan_nhan_manh("CAT ≥ 10, VÀ HOẶC FEV1 < 50%") == [("CAT ≥ 10, ", False), ("và hoặc", True), (" FEV1 < 50%", False)]
    assert T.van_ban_thuong("KHÔNG DÙNG SGLT2i") == "Không dùng SGLT2i"


def test_chu_mot_ky_tu_co_dau_nhap_cum():
    assert T.doan_nhan_manh("sàng lọc Ý TƯỞNG TỰ SÁT trước")[1] == ("ý tưởng tự sát", True)
    assert T.doan_nhan_manh("Vitamin D Ở NGƯỜI CAO TUỔI")[0] == ("Vitamin D ", False)
    # Lỗi thật 06/12/2026 (vault thử, 5 ghi chú PMID): chữ một ký tự đầu câu + viết tắt KHÔNG tự lập cụm nhấn mạnh.
    assert T.van_ban_thuong("tương tác p=0,83. Ở EF ≥60%, riêng") == "tương tác p=0,83. Ở EF ≥60%, riêng"
    assert T.html_nhan_manh("Ở COPD, trích máu") == "Ở COPD, trích máu"
    assert T.doan_nhan_manh("Ở SENATOR, Ý TƯỞNG TỰ SÁT")[1] == ("ý tưởng tự sát", True)


def test_cua_ra_markdown_dau_nhan_manh_khong_che_dau_cau():
    # «. **Ở SENATOR**» đã có trong tệp cũ: lần chạy lại không được hạ «Ở» (điểm bất động).
    x = "Kết cục. **Ở SENATOR**, tỷ lệ 15%. Ở EF ≥60%, riêng."
    assert T.chuan_hoa_md(x) == x
    assert T.chuan_hoa_md("Kết cục. **Ở NGƯỜI CAO TUỔI**, tỷ lệ") == "Kết cục. **Ở người cao tuổi**, tỷ lệ"


def test_ngay_iso_trong_chu_hien_thi_thanh_dd_mm_yyyy():
    x = T.van_ban_thuong("hiệu lực 2023-10-09; lúc 2026-12-06T10:30 [2026-01-01] «2025-11-04» https://x.org/2026-01-01")
    assert x == "hiệu lực 09/10/2023; lúc 06/12/2026 10:30 [2026-01-01] «2025-11-04» https://x.org/2026-01-01"
    assert T.van_ban_thuong("Tổng hợp 2026-07-23/24 (prompt 2026-11-20c), đợt 2026-07-23/05") == \
        "Tổng hợp 23–24/07/2026 (prompt 20/11/2026 bản c), đợt 2026-07-23/05"          # ngày sau nhỏ hơn: không đoán
    assert T.van_ban_thuong("• Kiểm 2026-11-06: PubMed. Ngày 2026-11-07.") == "• Kiểm 06/11/2026: PubMed. Ngày 07/11/2026."
    assert T.van_ban_thuong("tệp bao-cao-2026-11-13.md và x_2026-11-13") == "tệp bao-cao-2026-11-13.md và x_2026-11-13"


def test_bieu_tuong_trang_tri_khong_che_dau_cau():
    # Lỗi thật 06/12/2026 (pytest rộng sau khi nối cửa ra vào vault): «> [!warning] ⚪ chưa đo được» — biểu tượng đứng trước chữ
    # che việc nhận đầu tiêu đề/đầu ô/đầu câu.
    assert T.chuan_hoa_md("> [!warning] ⚪ CHƯA ĐO ĐƯỢC") == "> [!warning] ⚪ Chưa đo được"
    assert T.chuan_hoa_md("| Mục | ⚪ CHƯA ĐO |") == "| Mục | ⚪ **Chưa đo** |"
    assert T.van_ban_thuong("Kết quả: ⚪ CHƯA ĐO ĐƯỢC") == "Kết quả: ⚪ Chưa đo được"
    assert T.van_ban_thuong("Kết luận. ⚠️ KHÔNG DÙNG") == "Kết luận. ⚠️ Không dùng"          # emoji kèm bộ chọn biến thể
    assert T.van_ban_thuong("5 m² KHÔNG đổi") == "5 m² không đổi"                             # số mũ KHÔNG phải trang trí
    assert T.chuan_hoa_md("> [!info] [[x|y]] KHÔNG") == "> [!info] [[x|y]] không"             # liên kết đầu tiêu đề: không viết hoa đích


def test_moc_co_mui_gio_doi_sang_gio_viet_nam():
    # Lỗi thật 06/12/2026: phép đo độc lập bắt «2026-12-04T05:56:42Z» còn nguyên trong vault (mẫu không nhận hậu tố múi giờ).
    assert T.van_ban_thuong("khoá lúc 2026-12-04T05:56:42Z (G1)") == "khoá lúc 04/12/2026 12:56 (giờ Việt Nam) (G1)"
    assert T.van_ban_thuong("ảnh chụp 2026-12-06 07:03:29+07:00.") == "ảnh chụp 06/12/2026 07:03 (giờ Việt Nam)."
    assert T.van_ban_thuong("lệch 2026-12-31T20:15:00-05:00") == "lệch 01/01/2027 08:15 (giờ Việt Nam)"   # qua nửa đêm, sang năm
    assert T.van_ban_thuong("sai 2026-13-45T10:00Z") == "sai 2026-13-45T10:00Z"                          # không hợp lệ ⇒ giữ nguyên
    assert T.ngay_vn("2026-12-04T20:30:00Z") == "05/12/2026"                                            # ngày theo giờ Việt Nam
    x = "- ghi lúc **2026-12-04T05:54:56Z** — ảnh chụp"
    ra = T.chuan_hoa_md(x)
    assert ra == "- ghi lúc **04/12/2026 12:54 (giờ Việt Nam)** — ảnh chụp" and T.chuan_hoa_md(ra) == ra


def test_md_nhan_manh_giu_khoang_trang_bien_du_ham_thoat_cat():
    # Lỗi thật 06/12/2026: hồ sơ vấn đề dùng hàm thoát cắt khoảng trắng ⇒ «**Không**coi».
    assert T.md_nhan_manh("KHÔNG coi gói, dược sĩ KHÔNG giảm", str.strip) == "**Không** coi gói, dược sĩ **không** giảm"


# ───────────────────────────── 6. cửa ra chung: Markdown · Word · HTML ─────────────────────────────
MD_VAO = """---
title: SUY TIM
ngay: 2026-12-06
---
# ĐIỂM NHẤN CHO THỰC HÀNH — 2026-12-06
- Mục CHƯA kiểm rút bài; xem [[SuyTim|SUY TIM MẠN]] và [ĐỌC THÊM](03%20Ch/SuyTim.md) #CẦN_DUYỆT
- **KHÔNG DÙNG NSAID** ở người suy tim; tệp DAT-CANH-CHUNG-CU-MOI_2026-11-13.md
| Mục | CẢNH BÁO |
|---|---|
| ĐANG DÙNG | [CẦN NGUỒN TOÀN VĂN] «KHÔNG ĐỔI» |
| Tài liệu tham khảo | Tú LTC và cs. (2025). HÀI LÒNG NGƯỜI BỆNH. doi:10.1002/x |
> [!warning] CẢNH BÁO RÚT BÀI
```mermaid
A[ĐANG DÙNG] --> B
```
%% ghi chú HỆ THỐNG %%
Đích LDL-C <1,4 mmol/L VÀ giảm >50%; VIỆT NAM KHÔNG ÁP DỤNG; `KHÔNG` lúc 2026-12-06T10:30.
"""
MD_RA = """---
title: SUY TIM
ngay: 2026-12-06
---
# Điểm nhấn cho thực hành — 06/12/2026
- Mục **chưa** kiểm rút bài; xem [[SuyTim|Suy tim mạn]] và [Đọc thêm](03%20Ch/SuyTim.md) #CẦN_DUYỆT
- **Không dùng NSAID** ở người suy tim; tệp DAT-CANH-CHUNG-CU-MOI_2026-11-13.md
| Mục | Cảnh báo |
|---|---|
| **Đang dùng** | [CẦN NGUỒN TOÀN VĂN] «KHÔNG ĐỔI» |
| Tài liệu tham khảo | Tú LTC và cs. (2025). HÀI LÒNG NGƯỜI BỆNH. doi:10.1002/x |
> [!warning] Cảnh báo rút bài
```mermaid
A[ĐANG DÙNG] --> B
```
%% ghi chú HỆ THỐNG %%
Đích LDL-C <1,4 mmol/L **và** giảm >50%; **Việt Nam không áp dụng**; `KHÔNG` lúc 06/12/2026 10:30.
"""


def test_cua_ra_markdown_dung_chuan_luy_dang_bao_toan():
    ra = T.chuan_hoa_md(MD_VAO)
    assert ra == MD_RA
    assert T.chuan_hoa_md(ra) == ra                                   # điểm bất động
    import unicodedata
    assert T.chuan_hoa_md(unicodedata.normalize("NFD", "Mục HÀI LÒNG cao")) == "Mục **hài lòng** cao"


def test_cua_ra_markdown_chu_du_lieu_khong_mat():
    for dong_vao, dong_ra in zip(MD_VAO.split("\n"), MD_RA.split("\n")):
        assert T._tu_so_sanh(dong_vao) == T._tu_so_sanh(dong_ra), dong_vao


try:
    import docx as _docx  # noqa: F401
    _CO_DOCX = True
except ImportError:  # CI bản sao trần không cài python-docx
    _CO_DOCX = False
CAN_DOCX = pytest.mark.skipif(not _CO_DOCX, reason="cần python-docx (venv ~/.ebm-venv)")


@CAN_DOCX
def test_cua_ra_word_moi_run_dung_chuan():
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    d = Document()
    d.add_heading("ĐIỂM NHẤN CHO THỰC HÀNH", level=1)
    p = d.add_paragraph()
    p.add_run("Nguồn không phân hạng ")
    nhan = p.add_run("CÂN NHẮC CHỌN LỌC")
    nhan.bold = True
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), "B45309")
    nhan._element.get_or_add_rPr().append(shd)
    d.add_paragraph("Tuyệt đối KHÔNG DÙNG ở người suy THẬN, hiệu lực 2023-10-09 [CẦN NGUỒN TOÀN VĂN]")
    d.add_paragraph("Tú LTC và cs. (2025). HÀI LÒNG NGƯỜI BỆNH. doi:10.1002/x")
    o = d.add_table(rows=1, cols=1).rows[0].cells[0]
    o.paragraphs[0].add_run("ĐANG DÙNG")
    assert T.chuan_hoa_docx(d) > 0
    doan = [pp for pp in d.paragraphs]
    assert doan[0].text == "Điểm nhấn cho thực hành"
    assert doan[1].text == "Nguồn không phân hạng Cân nhắc chọn lọc"            # nhãn nền màu = đầu câu
    van = [(r.text, bool(r.bold)) for r in doan[2].runs]
    assert van == [("Tuyệt đối ", False), ("không dùng", True), (" ở người suy ", False), ("thận", True),
                   (", hiệu lực 09/10/2023 [CẦN NGUỒN TOÀN VĂN]", False)]
    assert doan[3].text == "Tú LTC và cs. (2025). HÀI LÒNG NGƯỜI BỆNH. doi:10.1002/x"   # trích dẫn: nguyên văn
    assert [(r.text, bool(r.bold)) for r in o.paragraphs[0].runs] == [("Đang dùng", True)]
    assert T.chuan_hoa_docx(d) == 0                                                     # luỹ đẳng


def test_cua_ra_html_moi_nut_chu_dung_chuan():
    vao = ('<html><head><title>SUY TIM MẠN</title><style>.X{}</style></head><body><p>Nguồn <b>X</b> KHÔNG dùng, hiệu lực '
           '2023-10-09 &amp; [CẦN NGUỒN]</p><h2>ĐIỂM NHẤN</h2><p>Tú và cs. (2025). HÀI LÒNG.</p>'
           '<script>var A="KHÔNG"</script><p title="ĐANG DÙNG">ĐANG DÙNG</p></body></html>')
    ra = T.chuan_hoa_html(vao)
    assert ra == ('<html><head><title>Suy tim mạn</title><style>.X{}</style></head><body><p>Nguồn <b>X</b> <strong>không</strong> dùng, '
                  'hiệu lực 09/10/2023 &amp; [CẦN NGUỒN]</p><h2>Điểm nhấn</h2><p>Tú và cs. (2025). HÀI LÒNG.</p>'
                  '<script>var A="KHÔNG"</script><p title="ĐANG DÙNG"><strong>Đang dùng</strong></p></body></html>')
    assert T.chuan_hoa_html(ra) == ra


# ───────────────────────────── 7. dây nối: mọi bộ sinh ghi tệp QUA cửa ra ─────────────────────────────
def _goi_truoc(nut, truoc: str, sau_attr: str) -> bool:
    """Trong hàm `nut`: có lời gọi TBC.<truoc> nằm TRƯỚC lời gọi <x>.<sau_attr>(…) (dòng thi hành)."""
    a = [n.lineno for n in ast.walk(nut) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
         and isinstance(n.func.value, ast.Name) and n.func.value.id == "TBC" and n.func.attr == truoc]
    b = [n.lineno for n in ast.walk(nut) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
         and n.func.attr == sau_attr and not (isinstance(n.func.value, ast.Name) and n.func.value.id == "TBC")]
    return bool(a and b and min(a) <= max(b))


@pytest.mark.parametrize("tep, ham, cua_ra, ghi", [
    (REPO / "tools" / "xuat_obsidian.py", "dung_ban_sao", "chuan_hoa_md", None),
    (SKILL / "tools" / "make_derivatives.py", "main", "chuan_hoa_md", "write"),
    (SKILL / "tools" / "build_dashboard_docx.py", "build_docx", "chuan_hoa_docx", "save"),
    (REPO / "tools" / "build_ban_doc_chung_cu.py", "main", "chuan_hoa_html", "write_text"),
    (REPO / "tools" / "xuat_goi_cap_nhat.py", "xuat_ban_word_html", "chuan_hoa_html", "write_text"),   # bước ④ (06/12/2026)
])
def test_bo_sinh_ghi_tep_qua_cua_ra_chung(tep, ham, cua_ra, ghi):
    nut = _ham(tep, ham)
    assert cua_ra in _goi_tbc(nut), "%s::%s() phải gọi TBC.%s" % (tep.name, ham, cua_ra)
    if ghi:
        assert _goi_truoc(nut, cua_ra, ghi), "%s::%s(): TBC.%s phải chạy TRƯỚC .%s()" % (tep.name, ham, cua_ra, ghi)


def test_bo_kiem_tuan_thu_do_markdown_bang_diem_bat_dong_cua_cua_ra():
    K = _nap("kiem_chuan_trinh_bay_test_20261206", REPO / "tools" / "kiem_chuan_trinh_bay.py")
    assert K._loi_md(MD_RA) == ""
    assert "chưa qua cửa ra" in K._loi_md(MD_VAO)
    assert K._loi_dong(["Tú LTC và cs. (2025). HÀI LÒNG NGƯỜI BỆNH."]) == ""          # trích dẫn không chấm
    assert K._loi_dong(["Tuyệt đối KHÔNG dùng"]).startswith("CHỮ HOA")
    assert K._loi_dong(["hiệu lực 2023-10-09"]).startswith("ngày ISO")
    for x in ("giảm tiểu cầu (<50 × 109/L)", "BMI ≥30 kg/m2", "dị biệt I2 = 45%", "HBV DNA >10^7 IU/mL", "chụp 18F-FDG", "theo dõi K+ mỗi tháng"):
        assert K._loi_dong([x]).startswith("số mũ viết dính"), x
        assert K._loi_dong([T.van_ban_thuong(x)]) == "", x
    assert K._loi_dong(["bản văn bản in «0.5×109 per litre», mất định dạng số mũ", "xem https://x.org/m2 và vitamin B2"]) == ""


def test_bo_kiem_kenh_notebooklm(tmp_path, monkeypatch):
    """Kênh NotebookLM (06/12/2026): bản chạy lệch nguồn ⇒ vi phạm; tệp .md chưa qua cửa ra ⇒ vi phạm; thư mục vắng ⇒ ⚪ chưa đo."""
    K = _nap("kiem_chuan_trinh_bay_nlm_20261206", REPO / "tools" / "kiem_chuan_trinh_bay.py")
    assert "notebooklm" in K.CAC_KENH and K.KIEM["notebooklm"] is K.kiem_notebooklm
    nguon, chay, ra = tmp_path / "nguon.py", tmp_path / "tools" / "notebooklm_export.py", tmp_path / "ra"
    monkeypatch.setattr(K, "NLM_NGUON", nguon)
    monkeypatch.setattr(K, "NLM_CHAY", chay)
    monkeypatch.setattr(K, "NLM_RA", ra)
    monkeypatch.setattr(K, "NLM_DASH", tmp_path / "khong_co_dashboard")   # cô lập: không đo mồ côi trên thư mục thật
    assert K.kiem_notebooklm(5)["chua_do"] == 1                      # thư mục bản chạy vắng
    chay.parent.mkdir()
    ra.mkdir()
    nguon.write_text("# ban moi\n", encoding="utf-8")
    chay.write_text("# ban cu\n", encoding="utf-8")
    (ra / "a.md").write_text(MD_RA, encoding="utf-8")
    (ra / "b.md").write_text(MD_VAO, encoding="utf-8")
    k = K.kiem_notebooklm(5)
    assert (k["dat"], k["vi_pham"]) == (1, 2) and "lệch nguồn" in k["vi_du"][0] and "chưa qua cửa ra" in k["vi_du"][1]
    chay.write_text("# ban moi\r\n\n", encoding="utf-8")            # chỉ khác CRLF/khoảng trắng cuối ⇒ trùng
    assert K.kiem_notebooklm(5)["vi_pham"] == 1


def test_v13_chi_van_co_that_moi_la_am_tiet():
    """v1.3 (06/12/2026): «PII», «II», «III», «CEA», «DEEP», «EAU» KHÔNG phải âm tiết tiếng Việt (vần «ii», «ea», «ee», «eau» không có
    thật) ⇒ trong cụm nhấn mạnh vẫn giữ chữ hoa; từ tiếng Việt có dấu hay gõ không dấu («LUU», «MUON») vẫn hạ. Lỗi thật trước v1.3:
    «**KHÔNG PII.**» ⇒ «**Không pii.**» (README NotebookLM) và «AGREE II» ⇒ «AGREE ii» (dashboard)."""
    for w in ("PII", "II", "III", "VIII", "CEA", "DEEP", "EAU", "AAN", "AE", "MAOI", "TREAT"):
        assert not T._la_am_tiet(w), w
    for w in ("KHÔNG", "NGƯỜI", "QUYẾT", "GIỜ", "GÌ", "GIỮA", "THUỐC", "KHUYẾN", "TRƯỚC", "ĐƯỢC", "LOẠI", "XOAY", "HUỶ", "TUYỆT",
              "NGHIÊM", "YÊU", "ƯU", "ÍT", "ĂN", "KHUỶU", "THUỞ", "HUẤN", "QUỐC", "HOẶC", "NGHĨA", "KHUYA", "RƯỢU", "ĐIỀU", "XOONG",
              "LUU", "MUON", "VIET", "TIEU", "RIENG", "CHIEU", "VUOT"):
        assert T._la_am_tiet(w), w
    assert T.van_ban_thuong("KHÔNG PII, KHÔNG bịa") == "Không PII, không bịa"
    assert "TÍP II" not in T.van_ban_thuong("ĐTĐ TÍP II") and T.van_ban_thuong("ĐTĐ TÍP II").endswith("típ II")
    assert T.chuan_hoa_md("**KHÔNG PII.**") == "**Không PII.**"


def test_bo_kiem_bo_nam_do_ca_bo_nam_ten_day_du_va_khong_cat_dong_mem(tmp_path, monkeypatch):
    """06/12/2026: (1) kênh bộ năm từng chỉ tìm tệp có tiền tố NGẮN (Markdown `make_derivatives`) ⇒ chính bộ năm «<stem>_ban-doc.html»,
    «<stem>_TaiLieuChiTiet.docx|html», «<stem>_toan-van.md» không được đo (xanh giả); (2) xuống dòng trong mã HTML (pandoc gói cột 72)
    từng bị coi là ngắt dòng ⇒ nhãn «[CẦN XÁC NHẬN…]» bị cắt đôi, báo «CHỮ HOA còn sót» giả."""
    K = _nap("kiem_chuan_trinh_bay_bo_nam_20261206", REPO / "tools" / "kiem_chuan_trinh_bay.py")
    assert K._loi_dong(K._dong_html("<p>• Finerenone — [CẦN\nXÁC NHẬN TẠI ĐƠN VỊ] về BHYT.</p>")) == ""
    assert K._loi_dong(K._dong_html("<p>dòng một</p>\n<p>Tuyệt đối\nKHÔNG dùng</p>")).startswith("CHỮ HOA")
    dash = tmp_path / "WebDashboard_EBM_X_20260101.html"
    tat_ca = {"WebDashboard_EBM_X_20260101_ban-doc.html", "WebDashboard_EBM_X_20260101_TaiLieuChiTiet.docx",
              "X_20260101_kich-ban-tiktok.md", "Y_20260101_toan-van.md", "WebDashboard_EBM_X_20251231_ban-doc.html"}
    assert K.tep_phai_sinh(dash, tat_ca) == ["WebDashboard_EBM_X_20260101_TaiLieuChiTiet.docx",
                                             "WebDashboard_EBM_X_20260101_ban-doc.html", "X_20260101_kich-ban-tiktok.md"]
    deriv = tmp_path / "derivatives"
    deriv.mkdir()
    (deriv / "WebDashboard_EBM_X_20260101_ban-doc.html").write_text("<p>Bản đọc · 2026-01-01</p>", encoding="utf-8")
    monkeypatch.setattr(K, "DERIV", deriv)
    monkeypatch.setattr(K, "dashboard_hien_hanh", lambda: [dash])
    k = K.kiem_bo_nam(5)
    assert (k["dat"], k["vi_pham"], k["chua_do"]) == (0, 1, 0) and "ngày ISO" in k["vi_du"][0]


NLM_XUAT = REPO / "sync" / "ebm-master-tools" / "notebooklm_export.py"


def test_kenh_notebooklm_bao_tep_mo_coi_va_bo_xuat_doi_khong_xoa(tmp_path, monkeypatch):
    """06/12/2026 (bác sĩ, nguyên văn: «2 tệp NotebookLM còn sót của dashboard cũ dọn đi»): tệp nguồn .md không còn dashboard
    nguồn ⇒ bộ kiểm báo MỒ CÔI (README soạn tay không tính); bộ xuất `--don-mo-coi` DỜI sang lưu trữ theo ngày, bỏ mục manifest,
    không ghi đè tệp đã có ở đích — không xoá hẳn."""
    K = _nap("kiem_chuan_trinh_bay_mo_coi_20261206", REPO / "tools" / "kiem_chuan_trinh_bay.py")
    dash, ra = tmp_path / "WEB_DASHBOARDS", tmp_path / "ra"
    dash.mkdir()
    ra.mkdir()
    for ten in ("WebDashboard_EBM_A_20261020.html", "WebDashboard_EBM_VanDeCuThe_B_20261114.html"):
        (dash / ten).write_text("<html></html>", encoding="utf-8")
    for ten in ("A_20261020.md", "B_20261114.md", "C_20260610.md", "README_NOTEBOOKLM.md"):
        (ra / ten).write_text(MD_RA, encoding="utf-8")
    monkeypatch.setattr(K, "NLM_NGUON", NLM_XUAT)
    monkeypatch.setattr(K, "NLM_CHAY", NLM_XUAT)
    monkeypatch.setattr(K, "NLM_RA", ra)
    monkeypatch.setattr(K, "NLM_DASH", dash)
    k = K.kiem_notebooklm(9)
    assert k["vi_pham"] == 1 and k["chua_do"] == 0 and "C_20260610.md" in k["vi_du"][0] and "MỒ CÔI" in k["vi_du"][0]
    NX = _nap("notebooklm_export_test_mo_coi", NLM_XUAT)
    mo_coi = NX.tep_mo_coi({NX.slug_of(str(p)) for p in dash.iterdir()}, out_dir=str(ra))
    assert [Path(x).name for x in mo_coi] == ["C_20260610.md"]
    so = {"A_20261020": {}, "C_20260610": {}}
    da = NX.don_mo_coi(mo_coi, so, luu_tru=str(tmp_path / "luu"), ngay="20261206")
    dich = tmp_path / "luu" / "20261206" / "C_20260610.md"
    assert da and dich.read_text(encoding="utf-8") == MD_RA and not (ra / "C_20260610.md").exists()
    assert so == {"A_20261020": {}} and (ra / "README_NOTEBOOKLM.md").exists()
    (ra / "C_20260610.md").write_text("bản khác", encoding="utf-8")       # đích đã có cùng tên ⇒ không ghi đè, giữ nguyên nguồn
    assert NX.don_mo_coi([str(ra / "C_20260610.md")], {}, luu_tru=str(tmp_path / "luu"), ngay="20261206") == []
    assert dich.read_text(encoding="utf-8") == MD_RA and (ra / "C_20260610.md").exists()
    assert K.kiem_notebooklm(9)["vi_pham"] == 1                            # còn mồ côi ⇒ vẫn đỏ


# ───────────────── 4. bước ④ «Word dạng HTML» qua cửa ra HTML (06/12/2026) ─────────────────
_CAU_HOI_THO = "Bệnh ruột viêm — THEO DÕI AN TOÀN thuốc sinh học, cập nhật 2026-10-13"


def _dung_dash(tmp_path: Path) -> Path:
    dash = tmp_path / "WebDashboard_EBM_Thu_20261206.html"
    dash.write_text("<script>const DATA = { meta: { question: '%s' } };</script>" % _CAU_HOI_THO, encoding="utf-8")
    return dash


def _dung_dash_va_docx(tmp_path: Path) -> tuple[Path, Path]:
    docx = pytest.importorskip("docx")          # nhánh thật cần python-docx (CI gốc không cài) — bản giả lập dưới chạy mọi nơi
    dash = _dung_dash(tmp_path)
    d = docx.Document()
    d.add_paragraph("Nội dung thân bài đã đạt chuẩn.")
    p = tmp_path / "Thu_20261206_TaiLieuChiTiet.docx"
    d.save(str(p))
    return dash, p


def _kiem_html_dat(out: Path) -> None:
    k = _nap("kiem_chuan_trinh_bay_test_20261206", REPO / "tools" / "kiem_chuan_trinh_bay.py")
    van = out.read_text(encoding="utf-8")
    assert k._loi_dong(k._dong_html(van)) == "", k._loi_dong(k._dong_html(van))
    assert "13/10/2026" in van and "THEO DÕI AN TOÀN" not in van


@pytest.mark.parametrize("nhanh", ["du_phong", "pandoc"])
def test_word_dang_html_qua_cua_ra_chuan(tmp_path, monkeypatch, nhanh):
    """Tiêu đề trang lấy nguyên văn `question` của DATA từng hiện «THEO DÕI AN TOÀN», «2026-10-13» trên 24 bản Word dạng HTML thật
    (bản Word cùng tên đạt) — bước ④ phải đi qua `TBC.chuan_hoa_html` ở CẢ nhánh pandoc lẫn nhánh dự phòng."""
    if nhanh == "pandoc" and not shutil.which("pandoc"):
        pytest.skip("máy không có pandoc — test giả lập pandoc bên dưới vẫn kiểm cửa ra")
    x = _nap("xuat_goi_cap_nhat_test_20261206", REPO / "tools" / "xuat_goi_cap_nhat.py")
    if nhanh == "du_phong":
        monkeypatch.setattr(x.shutil, "which", lambda *_a, **_k: None)
    dash, p = _dung_dash_va_docx(tmp_path)
    out, ly = x.xuat_ban_word_html(p, dash)
    assert out is not None, ly
    _kiem_html_dat(out)


def test_word_dang_html_nhanh_pandoc_gia_lap_qua_cua_ra(tmp_path, monkeypatch):
    """Chạy được cả trên CI không có pandoc lẫn python-docx: giả lập pandoc ghi trang có tiêu đề THÔ (đúng như pandoc thật làm với
    `--metadata title=`) ⇒ bản trả về phải đã qua cửa ra."""
    x = _nap("xuat_goi_cap_nhat_gia_lap_20261206", REPO / "tools" / "xuat_goi_cap_nhat.py")
    dash = _dung_dash(tmp_path)
    p = tmp_path / "Thu_20261206_TaiLieuChiTiet.docx"
    p.write_bytes(b"")

    def pandoc_gia(cmd, *a, **k):
        out = Path(cmd[cmd.index("-o") + 1])
        tieu_de = next(c.split("=", 1)[1] for c in cmd if str(c).startswith("title="))
        out.write_text("<html><head><title>%s</title></head><body><h1 class=\"title\">%s</h1>"
                       "<p>Nội dung thân bài.</p></body></html>" % (tieu_de, tieu_de), encoding="utf-8")
        return 0, ""
    monkeypatch.setattr(x.shutil, "which", lambda *_a, **_k: "/usr/bin/pandoc")
    monkeypatch.setattr(x, "run", pandoc_gia)
    out, ly = x.xuat_ban_word_html(p, dash)
    assert out is not None, ly
    _kiem_html_dat(out)
