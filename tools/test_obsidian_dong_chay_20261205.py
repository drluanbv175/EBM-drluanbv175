"""Trang «Dòng chảy chứng cứ» — mô hình sáu khâu tạo → thẩm định → khuyến cáo → điểm khám → người bệnh → nghiên cứu (05/12/2026).

Bác sĩ (nguyên văn, 05/12/2026): «Kết nối hệ thống với Endnote,Obsidian  giúp tạo thành mô hình tư duy hệ thống của Evidence-Based
Clinical Practice, nơi không chỉ "đọc bài báo" mà hiểu toàn bộ dòng chảy từ việc tạo ra chứng cứ, đánh giá chất lượng chứng cứ,
chuyển hóa thành hướng dẫn điều trị, đến tác động cuối cùng trên người bệnh và cho một nghiên cứu y khoa đạt chuẩn.Với những khoảng
trống được phát hiện từ đó hãy giúp tôi lấp những khoảng trống đó một cách tốt nhất;Hãy kiểm tra và thực hiện những vấn đề tôi đưa ra»

Chốt:
① phân loại: họ thiết kế theo ĐÚNG bảng tiền tố của cổng (đồng bộ bằng AST), hiệu số đo theo chữ (tuyệt đối thắng tương đối,
  viết tắt phân biệt hoa/thường), tham chiếu dashboard MỚI NHẤT của thẻ, số nền chỉ khi có số và không mang nhãn chờ;
② đọc CHỈ ĐỌC: sổ cái lọc CÙNG tiêu chí `tra_diem_kham` (đồng bộ bằng AST), vắng/hỏng/sai khuôn ⇒ ⚪ có lý do; gói triển khai một
  tệp hỏng ⇒ cả lớp ⚪; không chép nội dung thẻ (không PII);
③ đếm khoảng trống: mỗi mã đúng mẫu số; nguồn không đo được ⇒ None (⚪), không bao giờ 0; K10/K15 tách theo loại nguồn;
④ trình bày: tất định, không giờ phút, không bí danh «[[a|b]]» trong bảng, không cụm «chưa bị rút», lệnh K07/K08 là CHẠY KHÔ;
⑤ nối vào `xuat_obsidian`: trang + liên kết trang đầu + mục trong ghi chú chủ đề HIỆN HÀNH (bản cũ không có); thẻ của bản cũ chỉ
  tính khi ngày nhỏ hơn; gói nối chủ đề qua sổ cái + lát cắt; `da_cu` báo cũ khi thiếu trang/vân tay lệch; vân tay lấy TRƯỚC khi
  đọc; tắt mô-đun ⇒ lượt sinh vẫn chạy; lượt `--ap-dung` thật ghi vân tay và chạy lại không đổi tệp.
"""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _tran(t: str) -> str:
    """Bỏ bí danh liên kết wiki (`[[x|tên]]`, `[[x\\|tên]]` → `[[x]]`): từ 16/12/2026 `xuat_obsidian.gan_ten_lien_ket` gắn tên đọc
    được cho liên kết chủ đề; khẳng định ở đây kiểm ĐÍCH liên kết, tên hiển thị có chốt riêng ở
    `test_obsidian_trinh_bay_khoa_hoc_20261216.py`."""
    return re.sub(r"\[\[([^\[\]|\\\n]+)\\?\|[^\[\]\n]*\]\]", r"[[\1]]", t)


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


D = _nap("obsidian_dong_chay_dut", "obsidian_dong_chay.py")
X = _nap("xuat_obsidian_dong_chay_dut", "xuat_obsidian.py")
CONG = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
TRA = REPO / "tools" / "tra_diem_kham.py"


def _ghi(p: Path, txt: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-8", newline="\n")


def _gan_gia_tri(tep: Path, ten: str):
    """Giá trị literal của phép gán cấp mô-đun `ten = …` (đọc bằng AST — không import công cụ)."""
    for n in ast.parse(tep.read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == ten for t in n.targets):
            return ast.literal_eval(n.value)
    raise AssertionError("không thấy %s trong %s" % (ten, tep))


# ───────────────────────────── ① phân loại ─────────────────────────────
@pytest.mark.parametrize("design,ho,trong", [
    ("RCT", "rct", True), ("Guideline — ACG 2022", "guideline", True), ("Tổng quan hệ thống + phân tích gộp", "tong_hop", True),
    ("Meta-analysis", "tong_hop", True), ("Nhãn thuốc — FDA", "quan_ly", True), ("Cảnh báo dược cảnh giác", "quan_ly", True),
    ("kết luận tín hiệu an toàn (PRAC)", "quan_ly", True), ("Đoàn hệ hồi cứu", "quan_sat", True), ("Consensus statement", "dong_thuan", True),
    ("Dược động học", "co_che", True), ("Narrative review", "tuong_thuat", False), ("Tổng quan so sánh guideline (ACC/AHA)", "tuong_thuat", False),
    ("Diagnostic accuracy study", "chan_doan", False), ("Đánh giá kinh tế — mô hình Markov (CHEERS)", "kinh_te", False),
    ("", "khac", False), (None, "khac", False), ("Ý kiến chuyên gia", "khac", False),
    ("Tiêu chuẩn phân loại ACR/EULAR 2010", "phan_loai", True), ("Official definition — HFA/HFSA/JHFS 2026", "phan_loai", True),
])
def test_ho_thiet_ke_khop_tien_to_cua_cong(design, ho, trong):
    assert D.ho_thiet_ke(design) == (ho, trong)


def test_bang_ho_dong_bo_voi_cong_verify_dashboard():
    """Hợp các tiền tố của HO_CONG PHẢI bằng đúng DESIGN_FAMILIES của cổng; KNOWN_DESIGNS phải rơi vào họ của bảng."""
    cong = set(_gan_gia_tri(CONG, "DESIGN_FAMILIES"))
    cua_ta = [t for tts in D.HO_CONG.values() for t in tts]
    assert len(cua_ta) == len(set(cua_ta)), "một tiền tố ở hai họ"
    assert set(cua_ta) == cong
    for k in _gan_gia_tri(CONG, "KNOWN_DESIGNS"):
        assert D.ho_thiet_ke(k)[1] is True, k
    assert set(D.THU_TU_HO) == set(D.TEN_HO) and set(D.HO_CONG) <= set(D.TEN_HO)
    assert set(D.CONG_CU_THAM_DINH) <= set(D.TEN_HO) and set(D.HO_CHUAN_MUC) <= set(D.HO_CONG)


@pytest.mark.parametrize("effect,txt,loai", [
    (None, "NNT 25 (95% CI 18–40)", "tuyet_doi"), (None, "giảm 12 biến cố trên 1.000 người", "tuyet_doi"),
    (None, "MD −5 mmHg (−7 đến −3)", "tuyet_doi"), (None, "biến cố 12% so với 18%", "tuyet_doi"),
    (None, "HR 0,74 (0,65–0,85); ARR 2,1%", "tuyet_doi"), (None, "HR 0,74 (0,65–0,85)", "tuong_doi"),
    ({"measure": "RR", "hr": 0.8, "ci": "0,7–0,9"}, "", "tuong_doi"), (None, "SMD −0,3", "tuong_doi"),
    (None, "tỷ số chênh hiệu chỉnh 1,4", "tuong_doi"), (None, "liều 70 mg mỗi tuần (I, A)", "so_khac"),
    (None, "standard md · rd · hr thấp", "khong_so"), (None, "", "khong_so"), ({"measure": "NNT", "hr": 30}, None, "tuyet_doi"),
])
def test_loai_hieu_so_do_theo_chu(effect, txt, loai):
    assert D.loai_hieu_so(effect, txt) == loai


def test_tep_moi_nhat_lay_muc_cuoi_va_ten_dau():
    h = [{"change": "nạp từ dashboard WebDashboard_EBM_A_20260601.html"}, {"change": "gán chuyên khoa"},
         {"change": "cập nhật tại chỗ theo phiên bản nối tiếp WebDashboard_EBM_A_20261020.html (ITEM-01; thay bản "
                    "WebDashboard_EBM_A_20260601.html)"}, {"change": "gán chuyên khoa (backfill)"}]
    assert D.tep_moi_nhat(h) == "WebDashboard_EBM_A_20261020.html"
    assert D.tep_moi_nhat(h[:2]) == "WebDashboard_EBM_A_20260601.html"
    assert D.tep_moi_nhat([{"change": "không nhắc"}]) == "" and D.tep_moi_nhat(None) == "" and D.tep_moi_nhat(["x"]) == ""


@pytest.mark.parametrize("o,co", [("42% (đếm 2 tuần đầu 10/2026)", True), ("[CẦN XÁC NHẬN TẠI ĐƠN VỊ]", False),
                                  ("kỳ vọng nền <100% — đo tháng đầu", False), ("", False), ("chưa đo", False), ("12 phút", True)])
def test_so_nen_chi_khi_co_so_va_khong_mang_nhan_cho(o, co):
    assert D.co_so_nen(o) is co


# ───────────────────────────── ② đọc (chỉ ĐỌC) ─────────────────────────────
def _the(id_, tep, prov="from_doctor_master", vs="đã xác minh", **kw):
    t = {"id": id_, "provenance": prov, "verification_status": vs, "topic": kw.pop("topic", "chủ đề"),
         "history": [{"change": "nạp từ dashboard %s" % tep}] if tep else []}
    t.update(kw)
    return t


def _so_cai(goc: Path, the: list) -> None:
    _ghi(goc / "EBM_MASTER" / "EBM_MASTER.json", json.dumps({"meta": {}, "evidence_cards": the}, ensure_ascii=False))


def test_doc_so_cai_loc_cung_tieu_chi_tra_diem_kham(tmp_path):
    _so_cai(tmp_path, [_the("EVID-1", "WebDashboard_EBM_A_20261101.html"),
                       _the("EVID-2", "WebDashboard_EBM_A_20261101.html", prov="from_dashboard_master", vs="đã xác minh nguồn chính"),
                       _the("EVID-3", "WebDashboard_EBM_A_20261101.html", prov="from_engine"),
                       _the("EVID-4", "WebDashboard_EBM_A_20261101.html", vs="cần bác sĩ xác minh"),
                       _the("EVID-5", ""), _the("EVID-6", "WebDashboard_EBM_B_20261001.html"), "không phải thẻ"])
    sc = D.doc_so_cai(tmp_path)
    assert sc.loi is None
    assert sc.the_theo_tep == {"WebDashboard_EBM_A_20261101.html": 2, "WebDashboard_EBM_B_20261001.html": 1}
    assert sc.tep_cua_the == {"EVID-1": "WebDashboard_EBM_A_20261101.html", "EVID-2": "WebDashboard_EBM_A_20261101.html",
                              "EVID-6": "WebDashboard_EBM_B_20261001.html"}


def test_tieu_chi_loc_dong_bo_voi_tra_diem_kham_bang_ast():
    """NGUON_DUYET và tiền tố «đã xác minh» phải khớp DÒNG THI HÀNH của tra_diem_kham (không khớp chuỗi trong bình luận)."""
    assert set(_gan_gia_tri(TRA, "NGUON_DUYET")) == set(D.NGUON_DUYET)
    co = [n for n in ast.walk(ast.parse(TRA.read_text(encoding="utf-8")))
          if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "startswith"
          and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == D.TIEN_TO_XAC_MINH]
    assert co, "tra_diem_kham không còn lọc startswith(«đã xác minh») — hai nơi lệch tiêu chí"


@pytest.mark.parametrize("noi_dung,chua", [(None, "chưa có tệp"), ("{ hỏng", "không đọc được"),
                                           ('{"evidence_cards": {}}', "sai khuôn"), ("[]", "sai khuôn")])
def test_doc_so_cai_vang_hong_sai_khuon_la_khong_do_duoc(tmp_path, noi_dung, chua):
    if noi_dung is not None:
        _ghi(tmp_path / "EBM_MASTER" / "EBM_MASTER.json", noi_dung)
    sc = D.doc_so_cai(tmp_path)
    assert sc.the_theo_tep is None and chua in sc.loi


GOI_A = """[EVID-2026-0084] COPD — bộ ba ICS/LABA/LAMA — GÓI TRIỂN KHAI
Điều gì đổi: …
Bắt đầu: 18/08/2026 · phạm vi: THỬ HẸP
Đo bằng: CI-1 (% ca làm đúng) · CI-3 (thời gian khám) · CI-1 (nhắc lại)
Nguồn: GOLD 2020 · PMID 32162970 · PMID 32162970 · thẻ 06/2026.
"""
CHI_SO = """| Mã | Chỉ số | Loại | Tử/Mẫu | Nhịp | Baseline |
|---|---|---|---|---|---|
| CI-1 | % ca đúng | Quy trình | a/b | Tháng | [CẦN XÁC NHẬN TẠI ĐƠN VỊ] |
| CI-3 | Thời gian khám | **CÂN BẰNG** | phút/ca | Tháng | 14 phút (sổ khám 10/2026) |
"""


def test_doc_trien_khai_goi_va_chi_so(tmp_path):
    _ghi(tmp_path / "implementation" / "EVID-2026-0084.md", GOI_A)
    _ghi(tmp_path / "implementation" / "EVID-2026-0077.md", "[EVID-2026-0077] Beers — GÓI TRIỂN KHAI\nĐo bằng: CI-2 (x)\n")
    _ghi(tmp_path / "implementation" / "CHI-SO-TAC-DONG.md", CHI_SO)
    tk = D.doc_trien_khai(tmp_path)
    assert tk.loi is None and [g.ma for g in tk.goi] == ["EVID-2026-0077", "EVID-2026-0084"]
    g = tk.goi[1]
    assert (g.tieu_de, g.chi_so, g.nguon, g.bat_dau) == ("COPD — bộ ba ICS/LABA/LAMA", ("CI-1", "CI-3"), ("32162970",), "18/08/2026")
    assert tk.chi_so["CI-1"].co_nen is False and tk.chi_so["CI-3"].co_nen is True and tk.chi_so["CI-3"].loai == "CÂN BẰNG"
    cs = D.chi_so_dung(tk)
    assert [c.ma for c in cs] == ["CI-1", "CI-2", "CI-3"] and "chưa định nghĩa" in cs[1].ten and cs[1].co_nen is False


def test_doc_trien_khai_vang_hoac_mot_tep_hong_la_ca_lop_khong_do_duoc(tmp_path):
    assert "chưa có thư mục" in D.doc_trien_khai(tmp_path).loi
    _ghi(tmp_path / "implementation" / "EVID-2026-0084.md", GOI_A)
    (tmp_path / "implementation" / "EVID-2026-0099.md").write_bytes(b"\xff\xfe\x00 h\xf4ng utf-8")
    tk = D.doc_trien_khai(tmp_path)
    assert tk.goi == () and "EVID-2026-0099.md" in tk.loi


def test_van_tay_doi_khi_goi_doi_va_khong_doc_noi_dung_so_cai(tmp_path):
    _so_cai(tmp_path, [])
    _ghi(tmp_path / "implementation" / "EVID-2026-0084.md", GOI_A)
    a = D.van_tay(tmp_path)
    assert D.van_tay(tmp_path) == a
    _ghi(tmp_path / "implementation" / "EVID-2026-0084.md", GOI_A + "thêm\n")
    assert D.van_tay(tmp_path) != a
    assert D.van_tay(tmp_path / "khong-co") != a


# ───────────────────────────── ③ đếm khoảng trống ─────────────────────────────
def _m(i, dec="consider", grade="mod", design="RCT", rob=False, tham="", hs="", rut="da-kiem-con-han", chuan=False):
    it = {"decision": dec, "gradeLevel": grade, "design": design, "effectText": hs, "appraisalCompleteness": tham}
    if rob:
        it["rob"] = {"D1": "low"}
    if chuan:
        it["normativeBasis"] = {"loai": "official-classification"}
    return D.muc_tu_dashboard(it, i, rut)


def _cd(slug, muc, **kw):
    kw.setdefault("the_ban_nay", 3)
    kw.setdefault("the_ban_cu", 0)
    kw.setdefault("so_kt", 0)
    return D.ChuDeDC(slug=slug, tep="WebDashboard_EBM_%s.html" % slug, cau_hoi=slug, muc=tuple(muc), **kw)


CHUA_THEO_KIP = "Tra nhanh tại phòng khám chưa theo kịp trang này"


def _mc(i, **kw):
    """Mục đủ trường như dashboard thật (mã, tiêu đề, lợi ích, an toàn) cho bảng độ mạnh."""
    it = {"id": "ITEM-%02d" % i, "title": kw.pop("title", "Khuyến cáo số %d" % i), "decision": "apply", "gradeLevel": "mod", "design": "RCT"}
    it.update(kw)
    return D.muc_tu_dashboard(it, i, "da-kiem-con-han")


def _the_manh(cd):
    """[(tên khuyến cáo, {nhãn: chữ})] của các thẻ độ mạnh; khuôn 23/12/2026: mỗi khuyến cáo một thẻ đánh số, không còn bảng bốn cột câu dài."""
    ra, L = [], D.muc_chu_de(cd)
    assert not [d for d in L if d.startswith("|")]
    moc = [i for i, d in enumerate(L) if re.match(r"\d+\. ", d)]
    for i, k in zip(moc, moc[1:] + [len(L)]):
        ra.append((L[i], D.DG.TBO.doc_y(L[i + 1:k])))
    return ra


def _bo():
    a = _cd("A_20261101", [_m(1, dec="apply", design="RCT", rob=True, tham="full", hs="NNT 20"),
                           _m(2, dec="apply", design="Guideline", grade="na", hs="Class I, A", chuan=True),
                           _m(3, dec="apply", design="Meta-analysis", hs="HR 0,8"),
                           _m(4, design="Narrative review", rut="chua-kiem-rut-bai"),
                           _m(5, dec="apply", design="Cohort", hs="", tham="full")],
            co_etd=True, co_co_do=True)
    b = _cd("B_20261101", [_m(1, dec="apply", design="Nhãn thuốc — FDA", grade="na", hs="", tham="full", chuan=True)],
            the_ban_nay=0, the_ban_cu=4)
    c = _cd("C_20261101", [_m(1, design="RCT")], the_ban_nay=0, the_ban_cu=0)
    return [a, b, c]


def test_dem_khoang_dung_mau_so_tung_ma():
    kts = [D.KtDC(1, False), D.KtDC(2, True), D.KtDC(30, False)]
    dts = [D.DeTaiDC("dt-a", "dt-a", True, "G2", ("CAPA-1",)), D.DeTaiDC("dt-b", "dt-b", True, "G0")]
    tk = D.TrienKhai((D.GoiTK("EVID-1", "g", ("CI-1", "CI-2")),), {"CI-1": D.ChiSo("CI-1", "x", nen="10%", co_nen=True)}, None)
    kh = D.dem_khoang(_bo(), de_tai=dts, kts=kts, trien_khai=tk, so_lech=(3, 9), top=2)
    assert kh["K01"] == (1, 7)                  # narrative review ngoài bảng họ
    assert kh["K02"] == (3, 4)                  # mẫu số RCT×2 + meta + cohort = 4; chỉ A1 có rob ⇒ thiếu 3
    assert kh["K03"] == (2, 5)                  # 5 «Áp dụng», 2 chưa khai mức thẩm định
    assert kh["K04"] == (1, 7) and kh["K05"] == (2, 3) and kh["K06"] == (3, 9)
    assert kh["K07"] == (1, 3)                  # B chỉ có thẻ bản cũ
    assert kh["K08"] == (0, 2)                  # C không có «Áp dụng» ⇒ không vào mẫu số
    assert kh["K09"] == (2, 3)
    assert kh["K10"] == (1, 3)                  # nghiên cứu: RCT (NNT) · meta (HR) · cohort (không số) ⇒ 1
    assert kh["K11"] == (1, 5)                  # meta chỉ HR
    assert kh["K15"] == (2, 2)                  # guideline «Class I, A» + nhãn không số
    assert kh["K12"] == (1, 2) and kh["K13"] == (1, 2) and kh["K14"] == (1, 2)
    assert set(kh) == {k.ma for k in D.BANG_KHOANG}


def test_nguon_khong_do_duoc_la_none_khong_bao_gio_0():
    cds = [_cd("A_20261101", [_m(1, dec="apply")], the_ban_nay=None, the_ban_cu=None, so_kt=None)]
    kh = D.dem_khoang(cds, de_tai=None, kts=None, trien_khai=None, so_lech=None)
    for ma in ("K06", "K07", "K08", "K12", "K13", "K14"):
        assert kh[ma][0] is None, ma
    tt, L = D.trang(cds, de_tai=None, kts=None, trien_khai=D.TrienKhai((), {}, "chưa có thư mục implementation/"), so_cai=None,
                    so_lech=None, ten_chu_de=lambda s: s)
    t = "\n".join(L)
    assert "⚪ **Sổ cái EBM_MASTER không đo được**" in t and "⚪ **Gói triển khai không đo được** (chưa có thư mục" in t
    assert "⚪ **Lớp khoảng trống không đo được**" in t and "⚪ **Đề tài nghiên cứu không đo được**" in t
    assert "chưa có thẻ 0" not in t and tt["do_duoc_so_cai"] is False and "K07" in tt["khoang_trong_khong_do_duoc"]
    assert "⚪ có phần không đo được" in t                    # nút sơ đồ của khâu có phần ⚪
    muc = "\n".join(D.muc_chu_de(cds[0]))
    assert CHUA_THEO_KIP not in muc, "sổ cái không đọc được ≠ sổ cái chưa có chủ đề: ghi chú không được kết luận «chưa theo kịp»"


def test_khoang_chu_de_cung_luat_voi_trang_tong():
    cds = _bo()
    kh = D.dem_khoang(cds, de_tai=[], kts=[], trien_khai=D.TrienKhai((), {}, None), so_lech=(0, 0))
    for ma in ("K01", "K02", "K03", "K04", "K05", "K07", "K08", "K09", "K10", "K11", "K15"):
        assert sum(D.khoang_chu_de(c)[ma] for c in cds) == kh[ma][0], ma


# ───────────────────────────── ④ trình bày ─────────────────────────────
def _trang(cds=None, **kw):
    kw.setdefault("de_tai", [D.DeTaiDC("dt-a", "dt-a", True, "G2", ("CAPA-1",))])
    kw.setdefault("kts", [D.KtDC(1, False)])
    kw.setdefault("trien_khai", D.TrienKhai((D.GoiTK("EVID-1", "Gói | có gạch", ("CI-1",), ("123",), "18/08/2026"),),
                                            {"CI-1": D.ChiSo("CI-1", "x", "Quy trình", "[CẦN XÁC NHẬN]", False)}, None))
    kw.setdefault("so_cai", D.SoCai({"WebDashboard_EBM_A_20261101.html": 3}, {}, None))
    kw.setdefault("so_lech", (1, 2))
    kw.setdefault("ten_goi_chu_de", {"EVID-1": "A_20261101"})
    return D.trang(cds if cds is not None else _bo(), ten_chu_de=lambda s: s, ten_trang_kt="Bản đồ vấn đề và khoảng trống",
                   ten_trang_de_xuat="Khoảng trống và đề xuất nghiên cứu", **kw)


def test_trang_tat_dinh_khong_gio_phut_khong_bi_danh_trong_bang():
    tt, L = _trang()
    assert _trang() == (tt, L)
    assert _trang(list(reversed(_bo()))) == (tt, L), "thứ tự chủ đề đưa vào không đổi đầu ra"
    t = "\n".join(L)
    assert not re.search(r"\[\[[^\]]*\|", t), "bí danh «[[a|b]]» làm vỡ bảng Markdown"
    assert not re.search(r"chưa bị rút", t, re.I)
    assert not re.search(r"\b\d{1,2}:\d{2}\b", t), "không in giờ phút (KN-11)"
    assert "Gói / có gạch" in t, "chữ «|» trong dữ liệu bị thay để không vỡ cột"
    assert "```mermaid" in t and "K6 -. phản hồi .-> K1" in t
    for _, so_, ten, _ in D.KHAU:
        assert "## %s %s" % (so_, ten) in t


def test_bang_co_so_cot_deu():
    _, L = _trang()
    bang = []
    for dong in L + [""]:
        if dong.lstrip().startswith("|"):
            bang.append(dong.strip().count("|"))
        elif bang:
            assert len(set(bang)) == 1, bang
            bang = []


def test_hang_lap_k07_k08_la_lenh_chay_kho_dung_tep_va_xep_theo_tham_quyen():
    a = _cd("A_20261101", [_m(1, dec="apply"), _m(2, rut="chua-kiem-rut-bai")], the_ban_nay=0, the_ban_cu=2)
    b = _cd("B_20261101", [_m(1, dec="apply")], the_ban_nay=0, the_ban_cu=0)
    _, L = _trang([a, b])
    t = "\n".join(L)
    assert "`%s`" % (D.LENH_NOI_TIEP % a.tep) in t and "`%s`" % (D.LENH_NAP % b.tep) in t
    assert "--ap-dung`" not in t.replace("thêm `--ap-dung`", ""), "lệnh trong hàng lấp phải là CHẠY KHÔ"
    i_may, i_bs, i_tien = (t.index("### %s" % x) for x in ("🤖", "👤", "💲"))
    assert i_may < i_bs < i_tien
    assert "[[Khoảng trống và đề xuất nghiên cứu]] → agent `dieu-phoi-nghien-cuu`" in t
    assert "`trang " not in t, "liên kết trang không bị bọc dấu code"


def test_khoang_bang_0_khong_vao_hang_lap():
    a = _cd("A_20261101", [_m(1, dec="apply", design="RCT", rob=True, tham="full", hs="NNT 20")], co_etd=True, co_co_do=True)
    _, L = _trang([a], so_lech=(0, 0), kts=[D.KtDC(1, True)], de_tai=[D.DeTaiDC("dt-a", "dt-a", True, "G2")],
                  trien_khai=D.TrienKhai((), {}, None))
    t = "\n".join(L)
    hang = t[t.index("## Hàng lấp khoảng trống"):]
    assert "**K07" not in hang and "**K10" not in hang and "**K01" not in hang


def test_khong_chep_noi_dung_the_so_cai(tmp_path):
    """Sổ cái chỉ được ĐẾM: chữ trong thẻ (topic, khuyến cáo, bất cứ tên người nào lọt vào) không bao giờ ra trang."""
    _so_cai(tmp_path, [_the("EVID-1", "WebDashboard_EBM_A_20261101.html", topic="Nguyễn Văn Bí Mật 1950",
                            recommendation="khuyến cáo riêng XYZ")])
    sc = D.doc_so_cai(tmp_path)
    _, L = _trang(so_cai=sc)
    t = "\n".join(L)
    assert "Bí Mật" not in t and "XYZ" not in t and "1950" not in t


def test_muc_chu_de_noi_do_manh_bang_cau_khong_bang_so_dem():
    """Bác sĩ 22/12/2026 (ảnh bảng sáu khâu): «không thể hiểu là đang trình bày gì». Mục phải trả lời: khuyến cáo nào dùng được ngay, dựa
    vào chứng cứ gì, lợi ích bao nhiêu, dùng cần nhớ gì."""
    a = _cd("A_20261101", [_mc(1, gradeLevel="low", effectText="HR 0,80 (KTC 95% 0,70–0,92)", safety="Theo dõi kali máu"),
                           _mc(2, gradeLevel="high", effectText="NNT 20 trong 3 năm"),
                           _mc(3, gradeLevel="na", design="Guideline", normativeBasis="guideline-strong-rec"),
                           _mc(4, decision="consider")])
    L = D.muc_chu_de(a)
    t = "\n".join(L)
    assert L[0] == "## %s" % D.TEN_MUC
    assert ("3 trong 4 khuyến cáo của chủ đề nên áp dụng ngay: 1 có chứng cứ mức cao hoặc trung bình; 1 dựa trên khuyến cáo mạnh, nhãn thuốc "
            "hoặc tiêu chuẩn chính thức (nguồn không chấm độ chắc chắn theo GRADE); 1 vẫn được khuyên làm dù chứng cứ thấp.") in t
    the = _the_manh(a)
    CS = D.CS
    assert [list(y) for _, y in the] == [["Chứng cứ đứng sau", x, "Khi dùng cần nhớ"] for x in (CS.NHAN_CHUA_DOC, CS.NHAN_CO_SO, CS.NHAN_CHUA_DOC)], \
        "số chưa đối chiếu với bài gốc thì không được mang nhãn «Lợi ích đo được» (bác sĩ 25/12/2026)"
    assert [re.search(r"ITEM-\d\d", ten).group() for ten, _ in the] == ["ITEM-02", "ITEM-03", "ITEM-01"], "chứng cứ mạnh hơn đứng trước"
    hang = [[ten, *y.values()] for ten, y in the]
    assert "Khuyến cáo số 2" in hang[0][0] and "NNT 20 trong 3 năm" in hang[0][2]
    assert hang[2][3].startswith("Theo dõi kali máu.") and "Chứng cứ thấp: theo dõi đáp ứng, sẵn sàng đổi." in hang[2][3], "an toàn đứng trước"
    assert hang[0][3] == "Hồ sơ chưa ghi điều cần thận trọng.", "thiếu thì nói thiếu, không để ô trống"
    assert "HR 0,80" in hang[2][2] and all(CS.CHUA_DOI_CHIEU in hang[i][2] for i in (0, 2))
    assert "Hồ sơ chưa ghi con số lợi ích của riêng khuyến cáo này" in hang[1][2] and hang[1][1] == "Hướng dẫn thực hành; khuyến cáo mạnh"
    assert D.DG.CHUA_CO_SO not in t, "không còn câu trống «Hồ sơ chưa có con số»"
    assert D.CACH_DOC_MANH in t and "ITEM-04" not in t, "mục «cân nhắc» thuộc phần chỗ chưa chắc, không lẫn vào bảng này"
    for cu in ("Khâu", "bảng họ của cổng", "EtD: có", "sổ cái", "Cổng B", "hiệu số"):
        assert cu not in t, "chữ nội bộ của hệ: %s" % cu


def test_muc_chu_de_khong_co_dieu_can_nho_thi_noi_mot_cau_va_moi_the_van_co_dong_so_lieu():
    a = _cd("A_20261101", [_mc(1, effectText=""), _mc(2, effectText="")])
    assert _the_manh(a) and all(list(y) == ["Chứng cứ đứng sau", D.CS.NHAN_CO_SO] for _, y in _the_manh(a))
    t = "\n".join(D.muc_chu_de(a))
    assert t.count("Hồ sơ chưa ghi điều cần thận trọng khi dùng của các khuyến cáo này; đọc nguồn trước khi nói với người bệnh.") == 1
    assert "cả 2 đều có chứng cứ mức cao hoặc trung bình" in t
    so = {"loai": "co", "loi": "tuyet_doi", "hang": [("Lợi ích đo được", "NNT 20.", None)]}
    b = _cd("A_20261101", [_mc(1, effectText="NNT 20", _con_so=so), _mc(2, effectText="")])
    assert [list(y)[1] for _, y in _the_manh(b)] == ["Lợi ích đo được", D.CS.NHAN_CO_SO], "mỗi thẻ mang nhãn của chính nó"
    assert "Hồ sơ chưa ghi điều cần thận trọng khi dùng của các khuyến cáo này" in "\n".join(D.muc_chu_de(b))


def test_muc_chu_de_khong_co_gi_de_ap_dung_thi_noi_thang():
    c = _cd("C_20261101", [_mc(1, decision="consider"), _mc(2, decision="notyet")], the_ban_nay=0, the_ban_cu=0)
    t = "\n".join(D.muc_chu_de(c))
    assert "Chưa khuyến cáo nào trong 2 khuyến cáo của chủ đề đủ chắc để áp dụng ngay cho mọi người bệnh phù hợp." in t
    assert "| " not in t and CHUA_THEO_KIP not in t, "không có gì để áp dụng thì không cần nhắc nơi tra nhanh"


def test_muc_chu_de_qua_dai_thi_noi_ro_con_khuyen_cao_nao():
    n = D.TRAN_BANG_MANH + 2
    a = _cd("A_20261101", [_mc(i) for i in range(1, n + 1)])
    assert len(_the_manh(a)) == D.TRAN_BANG_MANH
    con = next(d for d in D.muc_chu_de(a) if d.startswith("Còn "))
    assert con.startswith("Còn 2 khuyến cáo nên áp dụng khác: ") and "ITEM-%02d" % (n - 1) in con and "ITEM-%02d" % n in con


@pytest.mark.parametrize("nay,cu,co", [(0, 4, "còn trả lời theo bản cũ của chủ đề"), (0, 0, "chưa có chủ đề này, nên hỏi ở đó sẽ nhận câu «chưa giám sát»"),
                                       (3, 4, ""), (None, None, "")])
def test_muc_chu_de_noi_tra_nhanh_co_theo_kip_khong(nay, cu, co):
    t = "\n".join(D.muc_chu_de(_cd("A_20261101", [_mc(1)], the_ban_nay=nay, the_ban_cu=cu)))
    assert (CHUA_THEO_KIP in t) is bool(co) and co in t


def test_muc_chu_de_lien_ket_goi_trien_khai_va_de_tai():
    t = "\n".join(D.muc_chu_de(_cd("A_20261101", [_mc(1)], goi=("EVID-1",), de_tai=("dt-a",))))
    assert "Đang triển khai tại phòng khám: `implementation/EVID-1.md`." in t
    assert "Đề tài nghiên cứu dùng nguồn của chủ đề: [[dt-a]]." in t
    t0 = "\n".join(D.muc_chu_de(_cd("A_20261101", [_mc(1)])))
    assert "implementation/" not in t0 and "Đề tài nghiên cứu" not in t0


# ───────────────────────────── ⑤ nối vào xuat_obsidian ─────────────────────────────
def _chu_de(ten_tep, items, red=True, etd=True):
    data = {"meta": {"question": "Câu hỏi %s" % ten_tep}, "summary": {"conclusion": "k", "redFlags": ["x"] if red else []},
            "items": items}
    if etd:
        data["etd"] = {"recommendation": "r"}
    return X.ChuDe(slug=X.slug_chu_de(ten_tep), tep=ten_tep, sha="s", data=data)


def _it(pmid, dec="apply", design="RCT", hs="NNT 10", grade="mod"):
    return {"title": "Mục %s" % pmid, "pmid": pmid, "decision": dec, "design": design, "effectText": hs, "gradeLevel": grade,
            "appraisalCompleteness": "full", "source": "Nguồn", "dateVersion": "2025"}


def _hai_ban():
    cu = _chu_de("WebDashboard_EBM_VanDeCuThe_A_20260601.html", [_it("111")])
    moi = _chu_de("WebDashboard_EBM_VanDeCuThe_A_20261101.html", [_it("111"), _it("222", design="Guideline", hs="", grade="na")])
    return cu, moi


def _dc(the=None, goi=(), tep_cua=None):
    sc = D.SoCai(the if the is not None else {}, tep_cua or {}, None)
    return sc, D.TrienKhai(tuple(goi), {}, None)


def test_dung_ban_sao_co_trang_lien_ket_trang_dau_va_muc_chi_o_ban_hien_hanh():
    cu, moi = _hai_ban()
    a = X.dung_ban_sao([cu, moi], [], X.NguonRut(), dt.date(2026, 12, 5),
                       dong_chay=_dc({cu.tep: 2, "WebDashboard_EBM_VanDeCuThe_A_20261201.html": 5}))
    assert X.DUONG_DONG_CHAY in a and X.lien_trang_dau(D.TEN_TRANG, X.DUONG_DONG_CHAY) in a[X.TEN_TRANG_DAU]
    t_moi, t_cu = a["%s/%s.md" % (X.THU_MUC_CHU_DE, moi.slug)], a["%s/%s.md" % (X.THU_MUC_CHU_DE, cu.slug)]
    assert "## %s" % D.TEN_MUC in t_moi and "## %s" % D.TEN_MUC not in t_cu
    assert "còn trả lời theo bản cũ của chủ đề" in t_moi
    trang = _tran(a[X.DUONG_DONG_CHAY])
    assert trang.startswith("---\nebm_sinh_tu_dong: true") and 'loai: "chi-muc-dong-chay"' in trang
    assert "so_chu_de_hien_hanh: 1" in trang and "[[%s]]" % moi.slug in trang and "[[%s]]" % cu.slug not in trang
    assert trang.rstrip().endswith("[[00 Bắt đầu]]*")
    b = X.dung_ban_sao([cu, moi], [], X.NguonRut(), dt.date(2026, 12, 5),
                       dong_chay=_dc({"WebDashboard_EBM_VanDeCuThe_A_20261201.html": 5}))
    t_b = b["%s/%s.md" % (X.THU_MUC_CHU_DE, moi.slug)]
    assert "chưa có chủ đề này" in t_b and "theo bản cũ" not in t_b, "thẻ của bản NGÀY LỚN HƠN (chưa xuất) không tính là bản cũ"


def test_goi_noi_chu_de_hien_hanh_qua_so_cai_va_lat_cat():
    cu, moi = _hai_ban()
    g = D.GoiTK("EVID-9", "Gói", ("CI-1",))
    dc = X.vao_dong_chay([cu, moi], X.chuoi_phien_ban([cu, moi]), X.gom_hub([cu, moi], X.NguonRut()), X.NguonRut(),
                         _dc({cu.tep: 1}, [g], {"EVID-9": cu.tep}), None, {}, None)
    assert dc["goi_chu_de"] == {"EVID-9": moi.slug} and [c.goi for c in dc["cds"]] == [("EVID-9",)]
    assert dc["kts"] is None and dc["de_tai"] is None and dc["cds"][0].so_kt is None


def test_khong_dua_dong_chay_thi_khau_4_5_la_trang_khong_do_duoc():
    _, moi = _hai_ban()
    a = X.dung_ban_sao([moi], [], X.NguonRut(), dt.date(2026, 12, 5))
    t = a[X.DUONG_DONG_CHAY]
    assert "do_duoc_so_cai: false" in t and "⚪ **Sổ cái EBM_MASTER không đo được** (không được đưa vào lượt dựng)" in t
    assert "⚪ **Gói triển khai không đo được**" in t
    assert X.doc_dong_chay(Path("/khong-co"))[0].the_theo_tep is None


def test_tat_mo_dun_thi_luot_sinh_van_chay(monkeypatch):
    monkeypatch.setattr(X, "DCC", None)
    _, moi = _hai_ban()
    a = X.dung_ban_sao([moi], [], X.NguonRut(), dt.date(2026, 12, 5), dong_chay=None)
    assert X.DUONG_DONG_CHAY not in a and "%s]" % D.TEN_TRANG not in a[X.TEN_TRANG_DAU]   # «X]» bắt cả [[X]] lẫn [X](…)
    assert "## %s" % D.TEN_MUC not in a["%s/%s.md" % (X.THU_MUC_CHU_DE, moi.slug)]
    assert X.doc_dong_chay(Path("/khong-co")) is None and X.van_tay_dong_chay(Path("/khong-co")) is None


def _goi_ham(ham: ast.FunctionDef, ten: str) -> list:
    return [n for n in ast.walk(ham) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == ten]


def test_chay_lay_van_tay_truoc_khi_doc_va_truyen_dong_chay_bang_ast():
    cay = ast.parse((REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8"))
    chay = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "_chay_chinh")
    vt, doc = _goi_ham(chay, "van_tay_dong_chay"), _goi_ham(chay, "doc_dong_chay")
    assert len(vt) == 1 and len(doc) == 1 and vt[0].lineno < doc[0].lineno, "vân tay phải lấy TRƯỚC khi đọc"
    dbs = _goi_ham(chay, "dung_ban_sao")
    assert any(k.arg == "dong_chay" and isinstance(k.value, ast.Name) and k.value.id == "dong_chay" for c in dbs for k in c.keywords)
    gan = [n for n in ast.walk(chay) if isinstance(n, ast.Assign) and any(
        isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value == "dong_chay" for t in n.targets)]
    assert gan and "vt_dc" in ast.unparse(gan[0].value)
    dbsao = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "dung_ban_sao")
    rc = _goi_ham(dbsao, "render_chu_de")
    assert any(k.arg == "dong_chay" for c in rc for k in c.keywords), "ghi chú chủ đề phải nhận mục dòng chảy"


def _cay_gia(tmp_path):
    goc = tmp_path / "goc"
    _ghi(goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py", "# cổng giả\n")
    data = {"meta": {"question": "Chủ đề A", "updated": "2026-11-01"},
            "summary": {"conclusion": "k", "doNow": [], "dontDo": [], "redFlags": ["x"]}, "items": [_it("111")]}
    _ghi(goc / "EBM-Dashboards" / "WebDashboard_EBM_A_20261101.html",
         "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>")
    _so_cai(goc, [_the("EVID-2026-0001", "WebDashboard_EBM_A_20261101.html")])
    _ghi(goc / "implementation" / "EVID-2026-0001.md", "[EVID-2026-0001] Gói A — GÓI TRIỂN KHAI\nĐo bằng: CI-1 (x)\n")
    return goc


def test_main_ghi_van_tay_da_cu_va_chay_lai_khong_doi(tmp_path, monkeypatch):
    """Lượt `--ap-dung` thật trên cây giả: trang có, vân tay vào manifest; thiếu trang/gói đổi ⇒ `da_cu` báo đúng lý do."""
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    goc = _cay_gia(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    bg = dt.datetime(2026, 12, 5, 12, 0, 0)

    def chay():
        a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc), "--ap-dung", "--im"])
        return X.chay(a, bg, lambda duong, goc_: {"ma": 0, "loi": [], "ly_do": ""})

    assert chay() == 0
    t = (vault / X.DUONG_DONG_CHAY).read_text(encoding="utf-8")
    assert "do_duoc_so_cai: true" in t and "có thẻ của chính bản này 1" in t and "EVID-2026-0001 — Gói A" in t
    assert X.doc_manifest(vault)["dong_chay"] == {"van_tay": X.van_tay_dong_chay(goc)}
    ly_do = "sổ cái EBM_MASTER hoặc gói triển khai đã đổi (dòng chảy chứng cứ)"
    assert X.da_cu(vault, goc, bg)[1] not in (ly_do, "trang dòng chảy chứng cứ chưa có (%s)" % X.DUONG_DONG_CHAY)
    truoc = {p: p.read_bytes() for p in vault.rglob("*") if p.is_file()}
    assert chay() == 0
    assert {p: p.read_bytes() for p in vault.rglob("*") if p.is_file()} == truoc, "chạy lại không đổi tệp nào (KN-11)"
    _ghi(goc / "implementation" / "EVID-2026-0001.md", "[EVID-2026-0001] Gói A — GÓI TRIỂN KHAI\nĐo bằng: CI-1 (x) · CI-2 (y)\n")
    assert X.da_cu(vault, goc, bg) == (True, ly_do)
    mf = X.doc_manifest(vault)
    del mf["tep"][X.DUONG_DONG_CHAY]
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8", newline="\n")
    cu, vi_sao = X.da_cu(vault, goc, bg)
    # tệp vẫn còn trên đĩa mà manifest mất khoá ⇒ lý do nói rõ đó là tệp LẠ (21/12/2026, manifest bị OneDrive lùi bản)
    assert cu is True and vi_sao.startswith("trang dòng chảy chứng cứ chưa có (%s) — " % X.DUONG_DONG_CHAY) and "tệp LẠ" in vi_sao


def test_goi_sai_khuon_dong_dau_noi_ro_khong_lap_ma(tmp_path):
    """Dòng đầu không đúng «[EVID-YYYY-NNNN] tên» ⇒ mã lấy theo tên tệp, tiêu đề rỗng, trang ghi ⚪ — không in «X — X»."""
    _ghi(tmp_path / "implementation" / "EVID-9.md", "Gói viết tay không theo khuôn\nĐo bằng: CI-1 (x)\n")
    tk = D.doc_trien_khai(tmp_path)
    assert tk.loi is None and tk.goi[0].ma == "EVID-9" and tk.goi[0].tieu_de == ""
    t = "\n".join(_trang(trien_khai=tk)[1])
    assert "EVID-9 — ⚪ dòng đầu không đúng khuôn" in t and "EVID-9 — EVID-9" not in t


@pytest.mark.skipif(X.NC is None, reason="lớp nghiên cứu không nạp được")
def test_capa_da_dong_khong_tinh_la_dang_mo():
    """K14 chỉ đếm CAPA CHƯA đóng: trạng thái «DONG» ⇒ không tính; mọi trạng thái khác (kể cả trống) ⇒ đang mở."""
    from types import SimpleNamespace as NS
    d = NS(ma="dt-a", do_duoc=True, khau_dang_mo="G2",
           qms={"capa": [{"ma": "CAPA-2", "trang_thai": "DONG"}, {"ma": "CAPA-1", "trang_thai": "DANG_KHAC_PHUC"},
                         {"ma": "CAPA-3"}, "rác"]})
    dc = X.vao_dong_chay([], {}, {}, X.NguonRut(), None, None, {}, [d])
    assert [x.capa_mo for x in dc["de_tai"]] == [("CAPA-1", "CAPA-3")]
    d.qms = {"capa": [{"ma": "CAPA-2", "trang_thai": "DONG"}]}
    dc = X.vao_dong_chay([], {}, {}, X.NguonRut(), None, None, {}, [d])
    assert dc["de_tai"][0].capa_mo == () and D.dem_khoang([], de_tai=dc["de_tai"], kts=None, trien_khai=None,
                                                         so_lech=None, top=1)["K14"] == (0, 1)


INGEST = REPO / "sync" / "ebm-master-tools" / "ingest_dashboard.py"


def test_moi_lenh_nap_in_ra_deu_khong_ghi_so_that():
    """Lệnh `ingest_dashboard.py` trên trang: nối tiếp ⇒ chạy khô mặc định; nạp thường ⇒ BẮT BUỘC `--hub` (bản sao). Không bao
    giờ in lệnh ghi sổ thật (`--ap-dung` hay nạp thường trần) — ghi sổ cái là Cổng B."""
    a = _cd("A_20261101", [_m(1, dec="apply")], the_ban_nay=0, the_ban_cu=2)
    b = _cd("B_20261101", [_m(1, dec="apply")], the_ban_nay=0, the_ban_cu=0)
    t = "\n".join(_trang([a, b])[1])
    lenh = re.findall(r"python3 tools/ingest_dashboard\.py[^`|]*", t)
    assert len(lenh) >= 4, lenh                     # 2 trong bảng khoảng trống + 2 trong hàng lấp
    for x in lenh:
        assert "--ap-dung" not in x, x
        assert ("--noi-tiep" in x or "--thay-ban" in x) or "--hub" in x, "nạp thường trần là GHI THẬT: %s" % x
    assert "Lệnh xem trước trên bản sao sổ cái" in t and "Lệnh chạy khô" in t


def test_tien_de_ingest_nap_thuong_ghi_that_va_hub_chua_moi_tep_ghi():
    """Tiền đề của lệnh K08 trên mã SỐNG: nạp thường ghi thật (nên phải `--hub`), `--hub` có thật và mọi chỗ ghi nằm trong hub.
    Tool đổi luật (vd thêm chạy khô cho nạp thường) ⇒ chốt này đỏ để sửa lại lệnh in trên trang."""
    cay = ast.parse(INGEST.read_text(encoding="utf-8"))
    main = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    gan = {ast.unparse(n.targets[0]): ast.unparse(n.value) for n in ast.walk(main)
           if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)}
    assert gan.get("ghi_that") == "not che_do_noi_tiep or args.ap_dung"
    assert gan.get("master_path") == "os.path.join(hub, 'EBM_MASTER.json')"
    assert gan.get("backups") == "os.path.join(hub, 'BACKUPS')"
    co_hub = [n for n in ast.walk(main) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_argument"
              and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == "--hub"]
    assert co_hub, "thiếu cờ --hub"
    ghi_ngoai = [ast.unparse(n) for n in ast.walk(main) if isinstance(n, ast.Call) and ast.unparse(n.func) in ("open", "shutil.copy")
                 and not any(x in ast.unparse(n) for x in ("master_path", "backups"))]
    assert not [g for g in ghi_ngoai if "'w'" in g or "shutil" in g], ghi_ngoai


def test_khoang_tham_dinh_tro_lenh_trong_phien_va_van_neu_chu_de():
    """Thí điểm T (05/12/2026): sáu khoảng trống thẩm định/hiệu số/EtD trỏ về công cụ trong phiên (🤖, không gọi API),
    trang vẫn nêu chủ đề nhiều khoảng trống nhất để biết lấp ở đâu trước."""
    trong_phien = {k.ma for k in D.BANG_KHOANG if k.lenh == D.LENH_TRONG_PHIEN}
    assert trong_phien == {"K01", "K02", "K03", "K05", "K10", "K11", "K15"}  # K01: đơn vị thiet_ke (05/12)
    assert all(D.KHOANG[m].tham_quyen == "🤖" for m in trong_phien)
    assert "tham_dinh_trong_phien.py" in D.LENH_TRONG_PHIEN
    assert (REPO / "tools" / "tham_dinh_trong_phien.py").is_file()
    t = "\n".join(_trang()[1])
    assert re.search(r"\*\*K02 [^\n]*\n  - Chủ đề nhiều nhất: ", t), "khoảng trống trong phiên phải nêu chủ đề lấp trước"
