#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt đường API của bước ⑨ (`tools/tom_tat_chung_cu_api.py`, 07/12/2026).

Bác sĩ: «Làm cả 13 bài bằng API Claude nên hãy ước tính chi phí trước;» rồi «duyệt API tóm tắt 13 bài theo phương án B,
tối đa 30 USD». Các luật phải giữ:
- chỉ gửi tệp cổng quyền cho phép; PDF EndNote chỉ gửi khi TRÙNG BYTE tệp kho được phép, không thì PMC XML có mốc trang;
- kiểm chéo dựng đúng khuôn cổng `kiem_ket_qua_kiem_cheo` (băm đúng bản, đủ mục, mục sai/thiếu bị cổng bắt);
- bước sửa không đổi được khoá định danh; bản sửa làm kiểm chéo cũ hết hiệu lực;
- trần của bác sĩ chặn TRƯỚC khi nộp batch; thiếu trần/lời duyệt ⇒ không gọi; cầu nối nhận trần cho tiến trình.
NGOẠI TUYẾN: khách/lô giả tiêm vào; không gọi API, không đụng sổ thật (rào pytest của cầu nối)."""
from __future__ import annotations

import importlib.util
import json
import os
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


TA = _nap("_t_ttapi", HERE / "tom_tat_chung_cu_api.py")
TT = TA.tt()
CAU_NOI = Path(os.environ.get("EBM_CAU_NOI_API") or HERE.parent / "medical-ebm-automation" / "tools" / "api_claude_nc.py")
can_cau_noi = pytest.mark.skipif(not CAU_NOI.is_file(), reason="⚪ không có cầu nối API (CI/Cloud một repo)")


def _api():
    return _nap("_t_ttapi_cau_noi", CAU_NOI)


# ───────────── nguồn gửi ─────────────

def _kho(tmp_path, tep: dict) -> Path:
    kho = tmp_path / "EBM-Dashboards" / "toan_van_oa"
    kho.mkdir(parents=True)
    for ten, noi_dung in tep.items():
        (kho / ten).write_bytes(noi_dung)
    return kho


def _bg(tmp_path, pdf_bytes: bytes) -> dict:
    pdf = tmp_path / "endnote.pdf"
    pdf.write_bytes(pdf_bytes)
    return {"pmid": "123", "doi": "10.1/x", "khoa": "PMID-123", "pdf": [str(pdf)]}


def test_pdf_endnote_trung_byte_tep_duoc_phep_thi_gui_pdf(tmp_path):
    kho = _kho(tmp_path, {"PMID-123_UPW.pdf": b"%PDF upw"})
    ng = TA.nguon_gui(_bg(tmp_path, b"%PDF upw"), kho=kho, quyen=lambda f, doi: (f.name.endswith("_UPW.pdf"), "cc"))
    assert ng["loai"] == "pdf_endnote" and ng["tep"] == "PMID-123_UPW.pdf"


def test_ban_in_bi_tu_choi_thi_chuyen_pmc_xml_co_moc_trang(tmp_path):
    kho = _kho(tmp_path, {"PMID-123_BANIN.pdf": b"%PDF banin", "PMID-123_PMC9.xml": b"<article/>"})

    def quyen(f, doi):
        return (f.suffix == ".xml", "pmc cc" if f.suffix == ".xml" else "NXB chưa xác định")
    ng = TA.nguon_gui(_bg(tmp_path, b"%PDF banin"), kho=kho, quyen=quyen)
    assert ng["loai"] == "xml_can_trang" and ng["tep"] == "PMID-123_PMC9.xml"
    assert "BANIN" in ng["ly_do"], "phải nói rõ vì sao không gửi PDF EndNote"


def test_khong_tep_nao_duoc_phep_thi_khong_gui(tmp_path):
    kho = _kho(tmp_path, {"PMID-123_BANIN.pdf": b"%PDF banin", "PMID-123_PMC9.xml": b"<article/>"})
    ng = TA.nguon_gui(_bg(tmp_path, b"%PDF banin"), kho=kho, quyen=lambda f, doi: (False, "không"))
    assert ng["loai"] is None


def test_pdf_endnote_khong_trung_tep_kho_thi_khong_gui_du_tep_kho_duoc_phep(tmp_path):
    """Quyền xét theo TỆP KHO; PDF EndNote khác byte thì không chứng minh được nguồn ⇒ không gửi PDF đó."""
    kho = _kho(tmp_path, {"PMID-123_UPW.pdf": b"%PDF upw"})
    ng = TA.nguon_gui(_bg(tmp_path, b"%PDF khac"), kho=kho, quyen=lambda f, doi: (True, "cc"))
    assert ng["loai"] is None


def test_chen_trang_gan_doan_vao_dung_trang_va_dong_bang_ve_trang_cua_bang():
    trang = ["Methods recruited adults with chronic kidney disease across nine centres in Europe",
             "Results mortality was lower with the intervention hazard ratio was reported for the primary outcome",
             "Table two adverse events nausea vomiting and dizziness were reported by group"]
    doan = ["Results mortality was lower with the intervention hazard ratio was reported",
            "Methods recruited adults with chronic kidney disease across nine centres",
            "zzz qqq www không khớp trang nào cả",
            "[Table 2] adverse events nausea vomiting and dizziness were reported by group"]
    chu, tk = TA.chen_trang(doan, trang)
    assert tk == {"doan": 4, "khop": 3, "khong_khop": 1, "ngoai_trang": 0}
    t1, t2, t3 = chu.index("=== TRANG 1 ==="), chu.index("=== TRANG 2 ==="), chu.index("=== TRANG 3 ===")
    assert t1 < chu.index("Methods recruited") < t2 < chu.index("Results mortality") < t3 < chu.index("[Table 2]")
    # đoạn không khớp nhận trang của đoạn đứng trước nó (trang 1)
    assert t1 < chu.index("zzz qqq") < t2


def test_dong_bang_khong_tu_khop_nhan_trang_chung_cua_ca_bang():
    """Chữ bảng trong PDF bị xáo thứ tự: từng dòng < ngưỡng, nhưng GỘP cả bảng thì khớp trang của bảng."""
    trang = ["body text paragraph about something entirely different here", "aa bb cc xx gg hh ii yy"]
    doan = ["body text paragraph about something entirely different",
            "[T1 — cap] aa bb cc dd ee ff", "[T1 — cap] gg hh ii jj kk ll"]
    chu, tk = TA.chen_trang(doan, trang)
    assert tk["khop"] == 3
    assert chu.index("=== TRANG 2 ===") < chu.index("aa bb cc dd") and chu.index("=== TRANG 2 ===") < chu.index("gg hh ii jj")
    # dòng bảng không kéo «trang trước» của đoạn văn sau nó
    chu2, _ = TA.chen_trang(doan[1:] + ["zzz không khớp"], trang)
    assert chu2.index("=== TRANG 1 ===") < chu2.index("zzz không khớp")


def test_bang_khong_co_trong_lop_chu_pdf_vao_khoi_ngoai_trang_khong_doan_trang():
    trang = ["body text paragraph about something entirely different here", "aa bb cc xx gg hh ii yy"]
    doan = ["body text paragraph about something entirely different", "[T9 — ảnh] qq rr ss tt uu vv"]
    chu, tk = TA.chen_trang(doan, trang)
    assert tk["ngoai_trang"] == 1 and tk["khop"] == 1
    assert chu.index(TA.MOC_NGOAI_TRANG) < chu.index("qq rr ss"), "dòng bảng không định vị được nằm ở khối NGOÀI TRANG"
    assert chu.rstrip().endswith("qq rr ss tt uu vv") and "=== TRANG 2 ===" not in chu


# ───────────── áp kết quả ─────────────

def _tom_tat() -> dict:
    return {"phien_ban_khuon": TT.PHIEN_BAN_KHUON, "khoa": "PMID-123", "pmid": "123", "doi": "10.1/x",
            "loai_thiet_ke": "guideline", "thiet_ke_mo_ta": "Hướng dẫn",
            "ket_luan_thuc_hanh": ["Ý một.", "Ý hai."], "khuyen_cao": [{"noi_dung": "Nên làm X.", "trang": 2}],
            "nguoi_soan": "x"}


def _goi(tmp_path, tom: dict) -> Path:
    goi = tmp_path / "goi"
    goi.mkdir()
    (goi / "tom_tat.json").write_text(json.dumps(tom, ensure_ascii=False, indent=2), encoding="utf-8")
    return goi


def test_kiem_cheo_gon_dung_khuon_cong_va_du_muc_thi_dat(tmp_path):
    tom = _tom_tat()
    goi = _goi(tmp_path, tom)
    muc = TT.cac_muc_kiem_cheo(tom)
    tra = {"muc": [[d, "dung", [2], ""] for d, _ in muc] + [["duong_la", "dung", [1], ""], [muc[0][0], "sai", [1], "x"]]}
    kc = TA.ap_kiem_cheo(goi, tom, tra)
    assert kc["tom_tat_sha256"] == TT.bam_tom_tat(goi)
    assert len(kc["muc"]) == len(muc), "mục lạ và mục trùng bị bỏ"
    assert TT.kiem_ket_qua_kiem_cheo(goi, tom) == []


def test_kiem_cheo_thieu_muc_hoac_sai_bi_cong_bat(tmp_path):
    tom = _tom_tat()
    goi = _goi(tmp_path, tom)
    muc = TT.cac_muc_kiem_cheo(tom)
    tra = {"muc": [[d, "dung", [2], ""] for d, _ in muc[1:-1]] + [[muc[-1][0], "sai", [2], "bài ghi khác"]]}
    TA.ap_kiem_cheo(goi, tom, tra)
    loi = TT.kiem_ket_qua_kiem_cheo(goi, tom)
    assert any("bỏ sót" in x and muc[0][0] in x for x in loi)
    assert any("SAI" in x for x in loi)


def test_ban_sua_lam_kiem_cheo_cu_het_hieu_luc_va_khong_doi_khoa_dinh_danh(tmp_path):
    tom = _tom_tat()
    goi = _goi(tmp_path, tom)
    TA.ap_kiem_cheo(goi, tom, {"muc": [[d, "dung", [2], ""] for d, _ in TT.cac_muc_kiem_cheo(tom)]})
    bg = {"khoa": "PMID-123", "pmid": "123", "doi": "10.1/x"}
    moi, bo = TA.ap_sua(goi, tom, {"thay": {"pmid": "999", "khoa": "PMID-999", "loai_thiet_ke": "rct",
                                            "ket_luan_thuc_hanh": ["Ý một đã sửa.", "Ý hai."]}}, bg)
    assert sorted(bo) == ["khoa", "loai_thiet_ke", "pmid"]
    assert moi["pmid"] == "123" and moi["khoa"] == "PMID-123" and moi["loai_thiet_ke"] == "guideline"
    assert moi["ket_luan_thuc_hanh"][0] == "Ý một đã sửa."
    assert any("KHÁC" in x for x in TT.kiem_ket_qua_kiem_cheo(goi, moi)), "kiểm chéo của bản cũ không được dùng cho bản sửa"


def test_ban_soan_dat_lai_dinh_danh_tu_ban_ghi(tmp_path):
    goi = tmp_path / "g"
    goi.mkdir()
    moi = TA.ap_tom_tat(goi, dict(_tom_tat(), pmid="1", khoa="PMID-1", nguoi_soan="tôi", phien_ban_khuon=1),
                        {"khoa": "PMID-123", "pmid": "123", "doi": "10.1/x"})
    assert (moi["pmid"], moi["khoa"], moi["phien_ban_khuon"]) == ("123", "PMID-123", TT.PHIEN_BAN_KHUON)
    assert moi["nguoi_soan"] == TA.NGUOI_SOAN
    assert json.loads((goi / "tom_tat.json").read_text(encoding="utf-8")) == moi


def test_vuot_tran_chan_truoc_khi_nop():
    assert TA.vuot_tran(25.0, 6.0, 30.0) is True
    assert TA.vuot_tran(20.0, 6.0, 30.0) is False
    assert TA.vuot_tran(0.0, None, 30.0) is True, "không ước được tối đa ⇒ không nộp (fail-closed)"


# ───────────── vòng chạy với lô giả ─────────────

class _Lo:
    """Lô giả: ghi lại từng batch, trả kết quả theo kịch bản."""

    def __init__(self, API, tra):
        self.API, self.tra, self.batch = API, tra, []

    def __call__(self, yc, client=None, nguon=""):
        self.batch.append([(c, p["model"], p) for c, p in yc])
        return {c: self.API.KetQuaGoi(van_ban=self.tra(c, p), model=p["model"], token_vao=10, token_ra=10)
                for c, p in yc}


def _bai(tmp_path):
    goi = tmp_path / "PMID-123"
    goi.mkdir(parents=True, exist_ok=True)
    (goi / "ngu_canh.json").write_text(json.dumps({"ban_ghi": {"khoa": "PMID-123", "pmid": "123"}}), encoding="utf-8")
    return [{"khoa": "PMID-123", "goi": goi, "bg": {"khoa": "PMID-123", "pmid": "123", "doi": "10.1/x"},
             "nc": {"ban_ghi": {"khoa": "PMID-123"}}, "van_ban": "=== TRANG 1 ===\nNội dung bài."}]


@can_cau_noi
def test_thieu_tran_hoac_loi_duyet_thi_khong_goi(tmp_path, monkeypatch):
    API = _api()
    monkeypatch.setattr(TT, "CACHE", tmp_path / "cache")
    lo = _Lo(API, lambda c, p: "{}")
    assert TA.chay_api(API, _bai(tmp_path), tran=0, duyet="duyệt API tóm tắt", goi_lo=lo) == 3
    assert TA.chay_api(API, _bai(tmp_path), tran=30, duyet="", goi_lo=lo) == 3
    assert lo.batch == []


@can_cau_noi
def test_tron_vong_soan_kiem_sua_kiem_dung_model_va_dat(tmp_path, monkeypatch):
    API = _api()
    monkeypatch.setattr(TT, "CACHE", tmp_path / "cache")
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)
    tom = _tom_tat()
    ket_qua_cong = iter([(["số 5 không có trên trang 2"], ["kiểm chéo khuyen_cao[1]: SAI — x"],
                          [{"duong_dan": "khuyen_cao[1]", "ket_luan": "sai", "ghi_chu": "bài ghi Y"}]),
                         ([], [], [])])
    monkeypatch.setattr(TA, "danh_gia", lambda goi: next(ket_qua_cong))

    def tra(cid, p):
        if "_soan" in cid:
            return json.dumps(dict(tom, pmid="sai"), ensure_ascii=False)
        if "_kiem" in cid:
            return json.dumps({"muc": [[d, "dung", [1], ""] for d, _ in TT.cac_muc_kiem_cheo(tom)]})
        assert "số 5 không có trên trang 2" in p["messages"][0]["content"] and "bài ghi Y" in p["messages"][0]["content"]
        return json.dumps({"thay": {"khuyen_cao": [{"noi_dung": "Nên làm Y.", "trang": 2}]}}, ensure_ascii=False)
    lo = _Lo(API, tra)
    bai = _bai(tmp_path)
    rc = TA.chay_api(API, bai, tran=30, duyet="duyệt API tóm tắt 13 bài theo phương án B, tối đa 30 USD", goi_lo=lo)
    assert rc == 0 and bai[0]["st"]["buoc"] == "xong"
    assert [[(c.split("_")[1], m) for c, m, _ in b] for b in lo.batch] == [
        [("soan1", TA.MODEL_SOAN)], [("kiem1", TA.MODEL_KIEM)], [("sua1", TA.MODEL_SOAN)], [("kiem2", TA.MODEL_KIEM)]]
    for b in lo.batch:
        for _, _, p in b:
            assert p.get("thinking") == {"type": "adaptive"}
    luu = json.loads((bai[0]["goi"] / "tom_tat.json").read_text(encoding="utf-8"))
    assert luu["pmid"] == "123" and luu["khuyen_cao"][0]["noi_dung"] == "Nên làm Y."
    assert float(os.environ["EBM_API_CLAUDE_TRAN_USD_THANG"]) == pytest.approx(30.0), "cầu nối nhận trần cho tiến trình"
    so_lo = sorted((tmp_path / "cache" / "_api_lo").glob("lo_*.json"))
    assert json.loads(so_lo[-1].read_text(encoding="utf-8"))["duyet"].startswith("duyệt API tóm tắt 13 bài")
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)


@can_cau_noi
def test_het_vong_sua_thi_chua_dat_khong_xong(tmp_path, monkeypatch):
    API = _api()
    monkeypatch.setattr(TT, "CACHE", tmp_path / "cache")
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)
    tom = _tom_tat()
    monkeypatch.setattr(TA, "danh_gia", lambda goi: (["lỗi cổng"], [], []))
    lo = _Lo(API, lambda c, p: json.dumps({"thay": {}} if "_sua" in c else
                                          ({"muc": []} if "_kiem" in c else tom), ensure_ascii=False))
    bai = _bai(tmp_path)
    rc = TA.chay_api(API, bai, tran=30, duyet="duyệt API tóm tắt 13 bài", goi_lo=lo)
    assert rc == 1 and bai[0]["st"]["buoc"] == "chua_dat"
    assert sum(1 for b in lo.batch for c, _, _ in b if "_sua" in c) == TA.SO_VONG_SUA
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)


@can_cau_noi
def test_vuot_tran_thi_dung_truoc_khi_nop_batch(tmp_path, monkeypatch):
    API = _api()
    monkeypatch.setattr(TT, "CACHE", tmp_path / "cache")
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)
    lo = _Lo(API, lambda c, p: "{}")
    rc = TA.chay_api(API, _bai(tmp_path), tran=0.05, duyet="duyệt API tóm tắt 13 bài", goi_lo=lo)
    assert rc == 3 and lo.batch == [], "ước tối đa batch soạn (64k token ra) > 0,05 USD ⇒ không nộp"
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)


@can_cau_noi
def test_ket_qua_hong_gui_lai_mot_lan_roi_chua_dat(tmp_path, monkeypatch):
    API = _api()
    monkeypatch.setattr(TT, "CACHE", tmp_path / "cache")
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)
    lo = _Lo(API, lambda c, p: "không phải JSON")
    bai = _bai(tmp_path)
    rc = TA.chay_api(API, bai, tran=30, duyet="duyệt API tóm tắt 13 bài", goi_lo=lo)
    assert rc == 1 and bai[0]["st"]["buoc"] == "chua_dat"
    assert [c for b in lo.batch for c, _, _ in b] == ["PMID-123_soan1", "PMID-123_soan1"], "gửi lại đúng một lần"
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)


@can_cau_noi
def test_mac_dinh_chay_kho_khong_goi_api(tmp_path, monkeypatch, capsys):
    API = _api()
    monkeypatch.setattr(TA, "nap_cau_noi", lambda chi_dinh=None: API)
    monkeypatch.setattr(TT.mod("sk"), "thu_vien_cau_hinh", lambda: tmp_path)
    b = _bai(tmp_path)[0]
    b.update(nguon={"loai": "pdf_endnote", "tep": "PMID-123_UPW.pdf", "ly_do": "cc"}, thong_ke={"so_trang": 1})
    monkeypatch.setattr(TA, "chuan_bi_bai", lambda tv, ma: dict(b))
    goi = []
    monkeypatch.setattr(TA, "chay_api", lambda *a, **k: goi.append(1) or 0)
    assert TA.main(["PMID-123"]) == 0
    assert goi == [] and "CHẠY KHÔ" in capsys.readouterr().out


# ───────────── kiểm lại sau khi sửa trong phiên (`--kiem-lai`, 07/12/2026) ─────────────
# PMID-41081381 dừng «chua_dat» với 2 mục sai có thật; phiên phải sửa tay `trang_thai.json` để chạy lại lượt kiểm.
# Cửa `mo_kiem_lai` thay việc sửa tay: chỉ mở khi bản ghi sửa trong phiên gắn đúng băm, phủ mọi mục sai kèm căn cứ,
# bản sửa không còn lỗi cổng, và mỗi bản sửa chỉ mở MỘT lượt — không thành vòng sửa thứ ba.

import hashlib  # noqa: E402

SAI = [{"duong_dan": "diem_nhan.ket_qua", "ket_luan": "sai", "ghi_chu": "x"},
       {"duong_dan": "grade_de_xuat[3].ly_do", "ket_luan": "sai", "ghi_chu": "y"}]


def _goi_chua_dat(tmp_path, *, phu=("diem_nhan.ket_qua", "grade_de_xuat[3].ly_do"), can_cu="tr.34: Strong",
                  bo_khoa=None, bam=None) -> Path:
    goi = _goi(tmp_path, _tom_tat())
    (goi / "kiem_cheo.json").write_text("{}", encoding="utf-8")
    TA.ghi_trang_thai(goi, {"buoc": "chua_dat", "vong_sua": TA.SO_VONG_SUA, "lan_soan": 1, "lan_kiem": 3,
                            "lan_sua": 2, "gui_lai": 0, "lich_su": [], "loi_cong": [], "loi_kiem": list(SAI),
                            "ly_do": "còn 2 mục sai"})
    ghi = {"nguoi_sua": "Claude Code trong phiên", "ly_do": "kiểm chéo còn sai", "can_cu": {d: can_cu for d in phu},
           "sau": {d: "bản mới" for d in phu},
           "tom_tat_sha256_sau": bam or hashlib.sha256((goi / "tom_tat.json").read_bytes()).hexdigest()}
    if bo_khoa:
        ghi.pop(bo_khoa)
    (goi / "api" / TA.TEP_SUA_TRONG_PHIEN).write_text(json.dumps(ghi, ensure_ascii=False), encoding="utf-8")
    return goi


def test_kiem_lai_chi_mo_mot_luot_khi_ban_ghi_khop_bam_va_phu_moi_muc_sai(tmp_path, monkeypatch):
    monkeypatch.setattr(TA, "danh_gia", lambda goi: ([], [], []))
    goi = _goi_chua_dat(tmp_path)
    ok, _ = TA.mo_kiem_lai(goi, "PMID-123", ap_dung=False)
    assert ok and TA.doc_trang_thai(goi)["buoc"] == "chua_dat", "chạy khô không đổi trạng thái"
    ok, _ = TA.mo_kiem_lai(goi, "PMID-123", ap_dung=True)
    st = TA.doc_trang_thai(goi)
    assert ok and st["buoc"] == "kiem" and st["vong_sua"] == TA.SO_VONG_SUA
    assert not (goi / "kiem_cheo.json").exists(), "kiểm chéo của bản cũ hết hiệu lực"
    assert st["loi_kiem_truoc_sua_trong_phien"] == SAI and st["lich_su"][-1]["loai"] == "SuaTrongPhien"
    st["buoc"] = "chua_dat"  # lượt kiểm lại vẫn còn sai ⇒ cùng bản sửa không được mở lượt thứ hai
    TA.ghi_trang_thai(goi, st)
    ok, ly_do = TA.mo_kiem_lai(goi, "PMID-123", ap_dung=True)
    assert not ok and "đã được kiểm lại" in ly_do


@pytest.mark.parametrize("ca", ["khong_ban_ghi", "thieu_khoa", "lech_bam", "chua_phu", "can_cu_rong", "con_loi_cong",
                                "khong_phai_chua_dat"])
def test_kiem_lai_bi_chan_fail_closed(tmp_path, monkeypatch, ca):
    monkeypatch.setattr(TA, "danh_gia", lambda goi: ((["số 9 không có trên trang 2"] if ca == "con_loi_cong" else []),
                                                     [], []))
    goi = _goi_chua_dat(tmp_path, phu=("diem_nhan.ket_qua",) if ca == "chua_phu" else
                        ("diem_nhan.ket_qua", "grade_de_xuat[3].ly_do"),
                        can_cu="  " if ca == "can_cu_rong" else "tr.34: Strong",
                        bo_khoa="nguoi_sua" if ca == "thieu_khoa" else None,
                        bam="0" * 64 if ca == "lech_bam" else None)
    if ca == "khong_ban_ghi":
        (goi / "api" / TA.TEP_SUA_TRONG_PHIEN).unlink()
    if ca == "khong_phai_chua_dat":
        st = TA.doc_trang_thai(goi)
        st["buoc"] = "xong"
        TA.ghi_trang_thai(goi, st)
    truoc = (goi / "api" / "trang_thai.json").read_text(encoding="utf-8")
    ok, _ = TA.mo_kiem_lai(goi, "PMID-123", ap_dung=True)
    assert not ok
    assert (goi / "api" / "trang_thai.json").read_text(encoding="utf-8") == truoc, "bị chặn ⇒ trạng thái nguyên vẹn"
    assert (goi / "kiem_cheo.json").exists()


@can_cau_noi
def test_kiem_lai_chay_dung_mot_luot_kiem_khong_mo_vong_sua(tmp_path, monkeypatch):
    API = _api()
    monkeypatch.setattr(TT, "CACHE", tmp_path / "cache")
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)
    monkeypatch.setattr(TA, "danh_gia", lambda goi: ([], [], []))
    goi = _goi_chua_dat(tmp_path)
    assert TA.mo_kiem_lai(goi, "PMID-123", ap_dung=True)[0]
    tom = json.loads((goi / "tom_tat.json").read_text(encoding="utf-8"))
    # lượt kiểm lại vẫn còn một mục sai ⇒ «chua_dat», tuyệt đối không có batch sửa
    monkeypatch.setattr(TA, "danh_gia", lambda goi: ([], ["kiểm chéo diem_nhan.ket_qua: SAI"], [SAI[0]]))
    lo = _Lo(API, lambda c, p: json.dumps({"muc": [[d, "dung", [1], ""] for d, _ in TT.cac_muc_kiem_cheo(tom)]}))
    b = _bai(tmp_path)[0]
    b["goi"] = goi
    rc = TA.chay_api(API, [b], tran=1, duyet="duyệt API tóm tắt 13 bài theo phương án B, tối đa 30 USD", goi_lo=lo)
    assert rc == 1 and b["st"]["buoc"] == "chua_dat"
    assert [[(c.split("_")[1], m) for c, m, _ in bt] for bt in lo.batch] == [[("kiem4", TA.MODEL_KIEM)]]
    monkeypatch.delenv("EBM_API_CLAUDE_TRAN_USD_THANG", raising=False)


@can_cau_noi
def test_goi_api_khong_co_kiem_lai_thi_bai_chua_dat_bi_bo_qua(tmp_path, monkeypatch, capsys):
    API = _api()
    monkeypatch.setattr(TA, "nap_cau_noi", lambda chi_dinh=None: API)
    monkeypatch.setattr(TT.mod("sk"), "thu_vien_cau_hinh", lambda: tmp_path)
    b = _bai(tmp_path)[0]
    b.update(goi=_goi_chua_dat(tmp_path), nguon={"loai": "pdf_endnote", "tep": "PMID-123_UPW.pdf", "ly_do": "cc"},
             thong_ke={"so_trang": 1})
    monkeypatch.setattr(TA, "chuan_bi_bai", lambda tv, ma: dict(b))
    goi = []
    monkeypatch.setattr(TA, "chay_api", lambda *a, **k: goi.append(a) or 0)
    rc = TA.main(["PMID-123", "--goi-api", "--tran-usd", "1", "--duyet", "duyệt API tóm tắt 13 bài theo phương án B"])
    assert rc == 1 and goi == [] and "--kiem-lai" in capsys.readouterr().out
