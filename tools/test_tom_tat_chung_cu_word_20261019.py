# -*- coding: utf-8 -*-
"""Kiểm cổng của `tom_tat_chung_cu_word.py` (19/10/2026): bản Word tóm tắt chứng cứ mà bác sĩ DỰA VÀO để thực hành không
được để lọt số không có trong bài, trích dẫn bịa, công cụ nguy cơ sai lệch sai thiết kế, hay làm mất PDF khi gắn vào EndNote."""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

import pytest

_sp = importlib.util.spec_from_file_location("_ttcc_test", Path(__file__).resolve().parent / "tom_tat_chung_cu_word.py")
T = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(T)

# Hai ca dựng Word cần python-docx; CI bản sao trần không cài thư viện này ⇒ bỏ qua CÓ KHAI BÁO, mọi ca kiểm cổng vẫn chạy.
CAN_DOCX = pytest.mark.skipif(importlib.util.find_spec("docx") is None, reason="thiếu python-docx (CI bản sao trần không cài)")

TRANG = [
    "Trial of drug X versus placebo in heart failure. DOI: 10.1000/xyz123",
    "Patients were randomly assigned with concealed allocation. The study was double-blind.",
    "The primary outcome occurred in 914 patients (21.8%) and 1117 patients (26.5%) "
    "(hazard ratio, 0·80; 95% CI, 0.73 to 0.87; P<0.001). No patient had airway compromise or required mechanical air -\n"
    "way protection.",
    "Cough occurred in 474 (11.3) and 601 (14.3) patients, P<0.001. Enrolled 10,513 patients.",
]
NGU_CANH = {"ban_ghi": {"rec": 1, "pmid": "123", "doi": "10.1000/xyz123", "tieu_de": "Trial of drug X", "khoa": "PMID-123",
                        "nam": "2014", "tac_gia": "A", "tap_chi": "J"},
            "pdf": {"tep": "PMID-123.pdf", "sha256": "ab" * 32, "so_trang": 4},
            "rut_bai": {"trang_thai": "khong_thay_rut", "luc": "2026-10-19T00:00:00", "nguon": "pubmed"},
            "ngu_canh_dashboard": []}


def _dien(x):
    """Điền ô «…» của khuôn bằng chữ thật (cổng coi «…» là RỖNG — đúng ý: khuôn chưa điền không được ra Word)."""
    if isinstance(x, dict):
        return {k: _dien(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_dien(v) for v in x]
    return "nội dung thật" if x in ("…", "...") else x


def _hop_le() -> dict:
    tt = _dien(copy.deepcopy(T.MAU))
    tt.update({"khoa": "PMID-123", "pmid": "123", "doi": "10.1000/xyz123"})
    tt["ket_qua"] = [{"ket_cuc": "Kết cục chính", "chinh": True, "nhom_can_thiep": "914 (21.8%)",
                      "nhom_so_sanh": "1117 (26.5%)", "hieu_ung": "HR 0.80", "ktc95": "0.73–0.87", "p": "<0.001",
                      "tuyet_doi": "4.7 điểm %", "nnt": "", "may_tinh": ["tuyet_doi"], "trang": 3}]
    tt["tac_hai"] = [{"ket_cuc": "Ho", "chinh": False, "nhom_can_thiep": "474 (11.3%)", "nhom_so_sanh": "601 (14.3%)",
                      "hieu_ung": "", "ktc95": "", "p": "<0.001", "tuyet_doi": "", "nnt": "", "may_tinh": [], "trang": 4}]
    tt["trich_nguyen_van"] = [{"cau": "No patient had airway compromise or required mechanical airway protection.",
                               "trang": 3}]
    tt["ket_luan_thuc_hanh"] = ["Kết luận một.", "Kết luận hai."]
    return tt


def test_hop_le_dat():
    assert T.kiem_tom_tat(_hop_le(), TRANG, NGU_CANH) == []


def test_khuon_chua_dien_bi_chan():
    tt = copy.deepcopy(T.MAU)
    tt.update({"khoa": "PMID-123", "pmid": "123"})
    assert any("goi_y_ap_dung" in x or "rỗng" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_so_khong_co_tren_trang_bi_chan():
    tt = _hop_le()
    tt["ket_qua"][0]["hieu_ung"] = "HR 0.78"
    loi = T.kiem_tom_tat(tt, TRANG, NGU_CANH)
    assert any("0.78" in x for x in loi)


def test_so_trang_trong_cau_khong_phai_so_lieu():
    """«(trang 39–41)» là chỗ đứng: bài không cần có con số ấy. Số vượt số trang của tệp và số liệu đứng sau vẫn phải kiểm."""
    def loi(cau: str) -> list[str]:
        tt = _hop_le()
        tt["diem_manh"] = [cau]
        return T.kiem_tom_tat(tt, TRANG, NGU_CANH)
    for cau in ("Phân nhóm ngẫu nhiên có giấu (trang 2).", "Xem tr. 1–2, 4 và tr.2.", "Xem Trang 1 và trang 2; trang 4.", "Xem trang 1 và 3."):
        assert loi(cau) == [], cau
    for cau, so in (("Xem trang 88.", "88"), ("Xem trang 2, 88% người bệnh.", "88"), ("Xem trang 2, 7.5 mg.", "7.5"), ("Có 2 người (trang 4).", "2"), ("Xem trang 2, 3% người bệnh.", "3"), ("Xem trang 2, 3.5 mg.", "3.5"),
                    ("Xem trang 1–77.", "77")):
        assert any(f"số {so} " in x or f", {so} " in x or f"{so}, " in x for x in loi(cau)), cau


def test_so_dung_nhung_sai_trang_bi_chan():
    tt = _hop_le()
    tt["tac_hai"][0]["trang"] = 1  # số 474 nằm ở trang 4, không ở trang 1±1
    assert any("474" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_so_may_tinh_phai_khai_moi_duoc_bo_qua():
    tt = _hop_le()
    tt["ket_qua"][0]["may_tinh"] = []  # 4.7 không có trong bài ⇒ phải bị bắt
    assert any("4.7" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_trich_qua_15_tu_bi_chan():
    tt = _hop_le()
    tt["trich_nguyen_van"][0]["cau"] = " ".join(["word"] * 16)
    assert any("tối đa" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_trich_khong_co_trong_bai_bi_chan():
    tt = _hop_le()
    tt["trich_nguyen_van"][0]["cau"] = "The drug cured every patient completely"
    assert any("không tìm thấy" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_rob2_cho_thuan_tap_bi_chan():
    tt = _hop_le()
    tt["loai_thiet_ke"] = "cohort"
    loi = T.kiem_tom_tat(tt, TRANG, NGU_CANH)
    assert any("RoB 2 chỉ dùng cho RCT" in x for x in loi)


def test_robins_cho_rct_bi_chan():
    tt = _hop_le()
    tt["nguy_co_sai_lech"]["cong_cu"] = "ROBINS-I"
    assert any("không đúng thiết kế rct" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_muc_grade_la_bi_chan():
    tt = _hop_le()
    tt["grade_de_xuat"][0]["muc"] = "rất cao"
    assert any("grade_de_xuat" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_pmid_lech_ban_ghi_bi_chan():
    tt = _hop_le()
    tt["pmid"] = "999"
    assert any("pmid" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_guideline_phai_co_khuyen_cao():
    tt = _hop_le()
    tt["loai_thiet_ke"] = "guideline"
    tt["nguy_co_sai_lech"]["cong_cu"] = "AGREE II"
    tt["khuyen_cao"] = []
    assert any("khuyen_cao" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_chuan_so_hai_cach_viet():
    assert T.cac_so("0·70") == ["0.70"]
    assert "10513" in T.cac_so("10,513 patients")
    assert T._so_khop("0.8", {"0.80"}) and not T._so_khop("8", {"80"})
    assert not T._so_khop("8", {"8.0"})  # số nguyên phải trùng nguyên văn, không so theo giá trị


def _chu_word(doc) -> tuple[str, str]:
    """(thân văn bản, mục Lưu ý cuối) — tách tại đoạn tiêu đề «Lưu ý»."""
    doan = ["".join(t.text or "" for t in p.iter() if t.tag.endswith("}t"))
            for p in doc.element.body.iter() if p.tag.endswith("}p")]
    i = doan.index("Lưu ý")
    return "\n".join(doan[:i]), "\n".join(doan[i:])


@CAN_DOCX
def test_word_11_muc_co_mau_va_luu_y_o_cuoi():
    tt = _hop_le()
    tt["ket_luan_thuc_hanh"][0] = "[!Không dùng!] cho người [+có lợi+] **đậm**."
    tt["can_xac_nhan"] = ["BHYT tại đơn vị."]
    doc = T.dung_word(tt, NGU_CANH)
    muc = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
    assert len(muc) == 11 and not any(k in " ".join(muc) for k in ("Đối chiếu", "Trích nguyên văn", "Câu hỏi còn mở"))
    xml = doc.element.xml
    assert 'w:val="C00000"' in xml and 'w:val="1E7B34"' in xml  # đỏ cảnh báo · xanh lá lợi ích
    assert 'w:fill="E2F0D9"' in xml  # nền xanh lá: điểm nhấn / kết cục chính
    assert "4,7 điểm % †" in xml  # Word in thập phân dấu phẩy (04/11/2026); JSON vẫn «4.7»
    than, cuoi = _chu_word(doc)
    assert not T.CUM_CAM_THAN_BAI.search(than) and "đề xuất" not in than.lower()
    assert "CẦN BÁC SĨ KIỂM CHỨNG" in cuoi and "do máy đánh giá" in cuoi and "BHYT tại đơn vị." in cuoi


def test_cum_cam_trong_than_bi_chan():
    for truong, gt in (("kha_nang_ap_dung", {"tuong_dong": "a", "khac_biet": "b", "trien_khai_viet_nam": "BHYT [CẦN XÁC NHẬN]"}),
                       ("han_che", ["Mức này là đề xuất của máy"]),
                       ("diem_manh", ["Kết luận cần bác sĩ kiểm chứng"])):
        tt = _hop_le()
        tt[truong] = gt
        assert any("thân văn bản chứa" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH)), truong


def test_cum_cho_phep_o_can_xac_nhan():
    tt = _hop_le()
    tt["can_xac_nhan"] = ["Cần xác nhận BHYT; cần bác sĩ kiểm chứng."]
    assert T.kiem_tom_tat(tt, TRANG, NGU_CANH) == []


def test_so_tu_cong_o_truong_chu_bi_chan():
    tt = _hop_le()
    tt["diem_manh"] = ["Cỡ mẫu lớn, 2031 biến cố chính"]  # 914 + 1117 — máy tự cộng, bài không ghi
    assert any("2031" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_so_ngoai_bai_duoc_mien_khi_ghi_nguon():
    tt = _hop_le()
    tt["goi_y_ap_dung"]["khong_nen"] = ["Ngừng ACEi ≥ 36 giờ [ngoài bài: nhãn thuốc]"]
    assert T.kiem_tom_tat(tt, TRANG, NGU_CANH) == []
    tt["goi_y_ap_dung"]["khong_nen"] = ["Ngừng ACEi ≥ 36 giờ"]
    assert any("36" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_diem_nhan_thieu_bi_chan():
    tt = _hop_le()
    tt["diem_nhan"]["grade"] = ""
    assert any("diem_nhan.grade" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_dau_cach_thuong_khong_gop_so_bang_pdf():
    assert T.cac_so("122±15 121±15") == ["122", "15", "121", "15"]
    assert "696100" not in T.cac_so("LCZ696 100 mg")
    assert T.cac_so("08/12/2009") == ["8", "12", "2009"]


def test_so_thap_phan_bi_pdf_tach_van_khop():
    """28/10/2026: pypdf tách «7.9%» thành «7 .9%», «1·01» thành «1 ·01», «2·12» xuống dòng — số đúng của bài bị báo «không có trong
    bài» và người soạn phải viết lách «7 phẩy 9%». Chấm có dấu cách đứng TRƯỚC và chấm giữa có khoảng trắng được ghép lại."""
    assert T.cac_so("7 .9%") == ["7.9"]
    assert T.cac_so("HR 1 ·01 (0·85–1·21)") == ["1.01", "0.85", "1.21"]
    assert T.cac_so("1·62–2·\n12") == ["1.62", "2.12"]
    # chấm cuối câu rồi số mới KHÔNG được ghép thành số thập phân giả
    assert T.cac_so("Figure 3. 12 patients") == ["3", "12"]
    assert T.cac_so("group 7.\n9 patients") == ["7", "9"]


def test_phan_cach_nghin_dau_cach_dac_biet_van_khop():
    """29/10/2026: phân cách nghìn của bài là U+2008 (Lancet XML PMC «480 942») hoặc U+2007; người soạn viết liền hoặc dùng dấu
    cách mảnh — hai phía phải ra cùng một số. Dấu cách THƯỜNG giữa hai số vẫn KHÔNG được gộp (bảng PDF)."""
    for ky_tu in ("\u2008", "\u2007", "\u2009", "\u202f", "\u00a0"):
        assert T.cac_so(f"480{ky_tu}942 patients") == ["480942"], repr(ky_tu)
    assert T.cac_so("£14\u2008641·20") == ["14641.20"]
    assert T.cac_so("122±15 121±15") == ["122", "15", "121", "15"]


def test_huong_dan_day_moi_truong_so_va_luat_cong():
    hd = T.huong_dan_doc()
    for k in T.TRUONG_SO + T.KHOA_DIEM_NHAN + ("may_tinh", "can_xac_nhan", "danh_gia", "[ngoài bài", "RoB 2", "AMSTAR-2",
                                              "ROBINS-I", "QUADAS", "AGREE II"):
        assert k in hd, k


def test_khop_dinh_danh():
    assert T.khop_dinh_danh(TRANG, "10.1000/xyz123", "")[0]
    assert not T.khop_dinh_danh(TRANG, "10.9999/khac", "Completely unrelated cardiology paper title words")[0]


class _EnGia:
    def __init__(self, cu: str, mat_tep_cu: bool = False):
        self.gia_tri = cu
        self.mat = mat_tep_cu
        self.ghi: list[str] = []

    def so_csdl(self):
        return "1"

    def doc_truong(self, ids, truong):
        return {ids[0]: self.gia_tri}

    def _truoc_khi_ghi(self, ly_do):
        pass

    def _chay(self, than, ma, gt):
        self.ghi.append(gt)
        self.gia_tri = gt.split("\r")[-1] if self.mat else gt
        return self.gia_tri


def test_gan_endnote_chay_kho_khong_ghi(tmp_path):
    en = _EnGia("internal-pdf://1/a.pdf")
    tep = tmp_path / "PMID-123_TomTatChungCu.docx"
    tep.write_bytes(b"x")
    assert T.gan_vao_endnote(tmp_path, {"rec": 5}, tep, ap_dung=False, endnote=en) == 0
    assert en.ghi == []


def test_gan_endnote_giu_pdf_cu(tmp_path):
    en = _EnGia("internal-pdf://1/a.pdf")
    tep = tmp_path / "PMID-123_TomTatChungCu.docx"
    tep.write_bytes(b"x")
    assert T.gan_vao_endnote(tmp_path, {"rec": 5}, tep, ap_dung=True, endnote=en) == 0
    assert en.gia_tri.startswith("internal-pdf://1/a.pdf\r") and tep.name in en.gia_tri


def test_gan_endnote_mat_tep_cu_thi_ghi_tra(tmp_path):
    en = _EnGia("internal-pdf://1/a.pdf", mat_tep_cu=True)
    tep = tmp_path / "PMID-123_TomTatChungCu.docx"
    tep.write_bytes(b"x")
    assert T.gan_vao_endnote(tmp_path, {"rec": 5}, tep, ap_dung=True, endnote=en) == 1
    assert en.ghi[-1] == "internal-pdf://1/a.pdf"


def test_gan_endnote_khong_doc_duoc_tep_cu_thi_khong_ghi(tmp_path):
    en = _EnGia("")
    tep = tmp_path / "x.docx"
    tep.write_bytes(b"x")
    assert T.gan_vao_endnote(tmp_path, {"rec": 5}, tep, ap_dung=True, endnote=en) == 2
    assert en.ghi == []


def test_khong_co_lenh_xoa_ban_ghi():
    nguon = (Path(__file__).resolve().parent / "tom_tat_chung_cu_word.py").read_text(encoding="utf-8")
    assert "delete record" not in nguon


@pytest.mark.parametrize("trang_thai,ma", [("da_rut", 3)])
def test_bai_da_rut_bi_chan_khi_dung(tmp_path, monkeypatch, trang_thai, ma):
    goi = tmp_path / "cache" / "PMID-123"
    goi.mkdir(parents=True)
    (goi / "van_ban.txt").write_text(T.ghep_van_ban(TRANG), encoding="utf-8")
    import json
    nc = dict(NGU_CANH, dinh_danh={"khop": True, "ly_do": "DOI"})
    (goi / "ngu_canh.json").write_text(json.dumps(nc, ensure_ascii=False), encoding="utf-8")
    (goi / "tom_tat.json").write_text(json.dumps(_hop_le(), ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(T, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(T, "tim_ban_ghi", lambda tv, ma_: {"rec": 1, "pmid": "123", "doi": "10.1000/xyz123",
                                                            "khoa": "PMID-123"})
    rb = lambda p, d: {"trang_thai": trang_thai, "luc": "x", "nguon": "test"}  # noqa: E731
    assert T.dung(tmp_path / "lib.enl", "123", rut_bai=rb) == ma
    assert not (tmp_path / T.TEN_THU_MUC_RA).exists()


# ── Lớp kiểm tất định nhất quán dòng (bác sĩ 19/10/2026: «không được phép sai sót về chứng cứ và số liệu») ──

def _dong(**k):
    h = {"ket_cuc": "X", "nhom_can_thiep": "914 (21.8%)", "nhom_so_sanh": "1117 (26.5%)", "hieu_ung": "HR 0.80",
         "ktc95": "0.73–0.87", "p": "<0.001"}
    h.update(k)
    return h


def test_dong_nhat_quan_dat():
    assert T.kiem_nhat_quan_dong(_dong(), "r") == []
    assert T.kiem_nhat_quan_dong(_dong(hieu_ung="Chênh lệch 1.64 điểm", ktc95="0.63–2.65", p="0.001",
                                       nhom_can_thiep="−2.99", nhom_so_sanh="−4.63"), "r") == []
    assert T.kiem_nhat_quan_dong(_dong(hieu_ung="HR 0.97", ktc95="0.72–1.31", p="0.83",
                                       nhom_can_thiep="84 (3.1%)", nhom_so_sanh="83 (3.1%)"), "r") == []


def test_uoc_luong_ngoai_ktc_bi_bat():
    assert any("NGOÀI KTC" in x for x in T.kiem_nhat_quan_dong(_dong(ktc95="0.71–0.79"), "r"))


def test_dao_hai_nhom_bi_bat():
    loi = T.kiem_nhat_quan_dong(_dong(nhom_can_thiep="1117 (26.5%)", nhom_so_sanh="914 (21.8%)"), "r")
    assert any("đảo hai nhóm" in x for x in loi)


def test_p_mau_thuan_ktc_bi_bat():
    assert any("mâu thuẫn" in x for x in T.kiem_nhat_quan_dong(_dong(p="0.28"), "r"))
    assert any("mâu thuẫn" in x for x in T.kiem_nhat_quan_dong(_dong(hieu_ung="HR 0.97", ktc95="0.72–1.31"), "r"))


def test_danh_gia_tac_hai_nguoc_ty_le_bi_bat():
    h = _dong(hieu_ung="", ktc95="", danh_gia="bat_loi")  # can thiệp 21.8% < so sánh 26.5% mà ghi «bất lợi»
    assert any("danh_gia" in x for x in T.kiem_nhat_quan_dong(h, "r"))


def test_so_gan_dung_bi_chan():
    tt = _hop_le()
    tt["diem_manh"] = ["Nền beta-blocker ≈ 93%"]
    assert any("số gần đúng" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


def test_cong_kiem_nhat_quan_chay_trong_kiem_tom_tat():
    tt = _hop_le()
    tt["ket_qua"][0]["ktc95"] = "0.71–0.79"  # số có trong bài? không — nhưng lỗi nhất quán phải được báo riêng
    assert any("NGOÀI KTC" in x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH))


# ── Cổng kiểm chéo độc lập ──

def _goi_kiem_cheo(tmp_path, tt, ket_luan="dung", bo=None, bam=None):
    import json
    goi = tmp_path / "goi"
    goi.mkdir(exist_ok=True)
    (goi / "tom_tat.json").write_text(json.dumps(tt, ensure_ascii=False), encoding="utf-8")
    muc = [{"duong_dan": d, "ket_luan": ket_luan, "trang": [3], "ghi_chu": "x"} for d, _ in T.cac_muc_kiem_cheo(tt)
           if d != bo]
    (goi / "kiem_cheo.json").write_text(json.dumps({"phien_ban": 1, "tom_tat_sha256": bam or T.bam_tom_tat(goi),
                                                    "muc": muc}, ensure_ascii=False), encoding="utf-8")
    return goi


def test_kiem_cheo_du_va_dung_thi_dat(tmp_path):
    tt = _hop_le()
    assert T.kiem_ket_qua_kiem_cheo(_goi_kiem_cheo(tmp_path, tt), tt) == []


def test_kiem_cheo_vang_bi_chan(tmp_path):
    goi = tmp_path / "g"
    goi.mkdir()
    assert any("chưa có kiem_cheo" in x for x in T.kiem_ket_qua_kiem_cheo(goi, _hop_le()))


def test_kiem_cheo_bo_sot_muc_bi_chan(tmp_path):
    tt = _hop_le()
    assert any("bỏ sót" in x for x in T.kiem_ket_qua_kiem_cheo(_goi_kiem_cheo(tmp_path, tt, bo="ket_qua[1]"), tt))


def test_kiem_cheo_co_muc_sai_bi_chan(tmp_path):
    tt = _hop_le()
    assert any("SAI" in x for x in T.kiem_ket_qua_kiem_cheo(_goi_kiem_cheo(tmp_path, tt, ket_luan="sai"), tt))
    assert any("KHONG_CO_TRONG_BAI" in x
               for x in T.kiem_ket_qua_kiem_cheo(_goi_kiem_cheo(tmp_path, tt, ket_luan="khong_co_trong_bai"), tt))


def test_kiem_cheo_cua_ban_cu_bi_chan(tmp_path):
    tt = _hop_le()
    assert any("bản tom_tat.json KHÁC" in x
               for x in T.kiem_ket_qua_kiem_cheo(_goi_kiem_cheo(tmp_path, tt, bam="0" * 64), tt))


def test_moi_dong_bang_la_mot_muc_kiem_cheo():
    duong = [d for d, _ in T.cac_muc_kiem_cheo(_hop_le())]
    assert "ket_qua[1]" in duong and "tac_hai[1]" in duong
    assert not any(d.startswith("ket_qua[1].") for d in duong)
    assert "pmid" not in duong and "can_xac_nhan[1]" not in duong


@CAN_DOCX
def test_dung_dau_cuoi_can_kiem_cheo(tmp_path, monkeypatch):
    import json
    tt = _hop_le()
    cache = tmp_path / "cache"
    goi = cache / "PMID-123"
    goi.mkdir(parents=True)
    (goi / "van_ban.txt").write_text(T.ghep_van_ban(TRANG), encoding="utf-8")
    (goi / "ngu_canh.json").write_text(json.dumps(dict(NGU_CANH, dinh_danh={"khop": True, "ly_do": "DOI"}),
                                                  ensure_ascii=False), encoding="utf-8")
    (goi / "tom_tat.json").write_text(json.dumps(tt, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(T, "CACHE", cache)
    monkeypatch.setattr(T, "tim_ban_ghi", lambda tv, ma_: {"rec": 1, "pmid": "123", "doi": "10.1000/xyz123",
                                                            "khoa": "PMID-123"})
    rb = lambda p, d: {"trang_thai": "khong_thay_rut", "luc": "x", "nguon": "test"}  # noqa: E731
    lib = tmp_path / "lib" / "My.enl"
    assert T.dung(lib, "123", rut_bai=rb) == 1  # chưa kiểm chéo ⇒ không ra Word
    assert not T.tep_word(lib, "PMID-123").exists()
    muc = [{"duong_dan": d, "ket_luan": "dung", "trang": [3], "ghi_chu": ""} for d, _ in T.cac_muc_kiem_cheo(tt)]
    (goi / "kiem_cheo.json").write_text(json.dumps({"phien_ban": 1, "tom_tat_sha256": T.bam_tom_tat(goi), "muc": muc}),
                                        encoding="utf-8")
    assert T.dung(lib, "123", rut_bai=rb) == 0
    assert T.tep_word(lib, "PMID-123").is_file()


def test_kiem_cheo_giao_ca_phan_quyet_tung_mien_va_ket_cuc_chinh():
    # 26/10/2026 (PMID 37142273): mức «có một phần» ở mục 11 AMSTAR-2 (chỉ Có/Không) lọt kiểm chéo vì `danh_gia` của miền và
    # `ket_cuc.chinh` không được giao cho người chấm.
    tt = _hop_le()
    muc = dict(T.cac_muc_kiem_cheo(tt))
    ten = tt["nguy_co_sai_lech"]["mien"][0]["ten"]
    assert muc["nguy_co_sai_lech.mien[1].danh_gia"] == f"{ten} → đánh giá: {tt['nguy_co_sai_lech']['mien'][0]['danh_gia']}"
    assert muc["ket_cuc.chinh"] == tt["ket_cuc"]["chinh"]
    assert "ket_qua[1]" in muc and not any(d.startswith("ket_qua[1].") for d in muc), "dòng bảng vẫn là MỘT mục"
    assert not any(d.endswith(".chinh") and d != "ket_cuc.chinh" for d in muc), "cờ chinh của dòng bảng không thành mục"


@CAN_DOCX
def test_agree_ii_tieu_de_chat_luong_phuong_phap():
    """26/10/2026 (kiểm chéo PMID 42799440): AGREE II đo CHẤT LƯỢNG ⇒ tiêu đề mục không được là «nguy cơ sai lệch»
    (chữ «thấp» dưới tiêu đề đó bị đọc thành «nguy cơ sai lệch thấp»)."""
    tt = _hop_le()
    tt["loai_thiet_ke"] = "guideline"
    tt["nguy_co_sai_lech"]["cong_cu"] = "AGREE II"
    tt["khuyen_cao"] = [{"noi_dung": "Khuyến cáo mẫu (trang 1).", "luc_khuyen_cao": "nên", "muc_chung_cu": "Không phân hạng",
                         "trang": 1}]
    muc = [p.text for p in T.dung_word(tt, NGU_CANH).paragraphs if p.style.name.startswith("Heading")]
    assert any("Thẩm định chất lượng phương pháp — AGREE II" in m for m in muc)
    assert not any("nguy cơ sai lệch" in m.lower() for m in muc)


def test_amstar_dao_chieu_mau_va_bo_so_dem_nc_goc():
    """26/10/2026 (PMID 37142273, 37696529): AMSTAR-2 đo ĐỘ TIN CẬY (cao = tốt) ⇒ «độ tin cậy thấp» phải đỏ, không xanh lá;
    màu TỔNG THỂ không bị số đếm nghiên cứu gốc («22 thấp, 18 cao, 35 không rõ») kéo lệch. Không cần python-docx."""
    assert T._do_chat_luong("AMSTAR-2") and T._do_chat_luong("AGREE II") and not T._do_chat_luong("RoB 2")
    assert not T._do_chat_luong("ROBIS")
    amstar = T._do_chat_luong("AMSTAR-2")
    assert T._mau_danh_gia("Độ tin cậy thấp", agree=amstar) == "do"
    assert T._mau_danh_gia("Độ tin cậy cao", agree=amstar) == "la"
    assert T._mau_danh_gia("Nguy cơ thấp", agree=T._do_chat_luong("RoB 2")) == "la"
    tong = "Độ tin cậy thấp theo AMSTAR-2: một lỗi then chốt. RoB 1: 22 thấp, 18 cao, 35 không rõ."
    assert T._mau_danh_gia(T._bo_so_dem_nc_goc(tong), agree=amstar) == "do"
    tong2 = "Độ tin cậy tổng thể theo AMSTAR-2: CAO — không có điểm yếu; nghiên cứu gốc (RoB 1): 51 nguy cơ thấp, 104 nguy cơ cao."
    assert T._mau_danh_gia(T._bo_so_dem_nc_goc(tong2), agree=amstar) == "la"
    assert T._bo_so_dem_nc_goc("Nguy cơ thấp") == "Nguy cơ thấp"


def test_amstar2_co_mot_phan_chi_o_muc_2_4_7_8_9():
    """27/10/2026 (PMID 38770818): «Có một phần» ở mục 14 AMSTAR-2 (thang chỉ Có/Không) làm mức tổng thể lên «cao» sai — người
    soạn lẫn người chấm bỏ qua. Shea 2017: «Có một phần» CHỈ ở mục 2, 4, 7, 8, 9; mục gộp «12–13» không được «Có một phần»."""
    def loi_amstar(mien):
        tt = _hop_le()
        tt["loai_thiet_ke"] = "sr_ma"
        tt["nguy_co_sai_lech"]["cong_cu"] = "AMSTAR-2"
        tt["nguy_co_sai_lech"]["mien"] = [dict(m, ly_do="lý do", trang=2) for m in mien]
        return [x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH) if "Shea 2017" in x]

    assert loi_amstar([{"ten": "Mục 14 — Giải thích không đồng nhất", "danh_gia": "Có một phần"}])
    assert loi_amstar([{"ten": "Mục 12–13 — Tác động của nguy cơ sai lệch", "danh_gia": "đạt một phần — lo ngại nhẹ"}])
    assert loi_amstar([{"ten": "Mục 16 — Xung đột lợi ích", "danh_gia": "Đạt một phần"}])
    assert not loi_amstar([{"ten": "Mục 7 — Danh sách nghiên cứu bị loại", "danh_gia": "Có một phần"},
                           {"ten": "Mục 8–9 — Mô tả và nguy cơ sai lệch nghiên cứu gốc", "danh_gia": "Có một phần"},
                           {"ten": "Mục 14 — Giải thích không đồng nhất", "danh_gia": "Có"},
                           {"ten": "Miền không đánh số", "danh_gia": "Có một phần"}])
    # Công cụ khác (RoB 2) không bị luật AMSTAR-2 chạm tới.
    tt = _hop_le()
    tt["nguy_co_sai_lech"]["mien"] = [{"ten": "Mục 14", "danh_gia": "Có một phần", "ly_do": "x", "trang": 2}]
    assert not [x for x in T.kiem_tom_tat(tt, TRANG, NGU_CANH) if "Shea 2017" in x]
