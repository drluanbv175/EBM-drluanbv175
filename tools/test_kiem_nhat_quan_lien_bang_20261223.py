#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt «cùng một nguồn, nhiều bảng» (`kiem_nhat_quan_lien_bang.py`, BH200): nghiên cứu bị ghi khác nhau, mục dẫn hướng dẫn cũ, bản hướng
dẫn mới trên PubMed, ảnh chụp cho hòm việc. Kho và PubMed đều giả lập, không chạm mạng."""
from __future__ import annotations

import ast
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import kiem_nhat_quan_lien_bang as nq  # noqa: E402

HOM = dt.date(2026, 12, 23)
HO = [{"ma": "esc", "ten": "Hội Tim mạch châu Âu — suy tim", "ban": [{"nam": 2021, "pmid": ["21"]}, {"nam": 2026, "pmid": ["26"]}],
       "truy_van": "ESC", "mau_tieu_de": "ESC guidelines.*heart failure", "da_xem": ["99"]},
      {"ma": "gold", "ten": "GOLD", "ban": [{"nam": 2027, "pmid": []}], "mau_nam": r"GOLD (20[2-3]\d)"},
      {"ma": "ocd", "ten": "CANMAT", "ban": [{"nam": 2014, "pmid": ["14"]}, {"nam": 2026, "pmid": ["16"]}], "chi_khi": "ám ảnh"}]


def _muc(i="ITEM-01", **kw):
    return {"id": i, "title": "Thuốc A giảm tử vong", "decision": "apply", "gradeLevel": "high", "design": "RCT", "pmid": "111", "doi": "",
            "source": "", "gradeSource": "", **kw}


def _bang(dash: Path, ten: str, *muc, ngay="20261223") -> Path:
    dash.mkdir(parents=True, exist_ok=True)
    p = dash / f"WebDashboard_EBM_VanDeCuThe_{ten}_{ngay}.html"
    than = ",\n".join("{" + ", ".join(f"{k}:{json.dumps(v, ensure_ascii=False)}" for k, v in m.items()) + "}" for m in muc)
    p.write_text(f"<script>\nconst DATA = {{ meta:{{title:\"{ten}\"}}, items:[\n{than}\n] }};\n</script>", encoding="utf-8")
    return p


@pytest.fixture
def kho(tmp_path, monkeypatch):
    so = tmp_path / "ho.json"
    so.write_text(json.dumps({"ho": HO}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(nq, "SO_HO", so)
    monkeypatch.setattr(nq, "TEP_KHOA", tmp_path / "khoa" / "x.khoa")
    monkeypatch.setattr(nq.do_kho, "__defaults__", (so,))
    monkeypatch.setattr(nq.doc_ho, "__defaults__", (so,))
    monkeypatch.setattr(nq.van_tay, "__defaults__", (so,))
    return tmp_path / "EBM-Dashboards"


def _m(bang, **kw):
    return {**_muc(), "bang": f"WebDashboard_EBM_VanDeCuThe_{bang}_20261223.html", **kw}


# ── N1 ──
@pytest.mark.parametrize("doi,khac", [({"gradeLevel": "mod"}, ["gradeLevel"]), ({"decision": "consider"}, ["decision"]),
                                      ({"gradeLevel": "na", "decision": "notyet"}, ["gradeLevel", "decision"])])
def test_cung_nghien_cuu_ghi_khac_thi_bao(doi, khac):
    lech, duyet, _ = nq.lech_cung_nguon([_m("COPD"), _m("SuyTim", **doi)])
    assert [x["khac"] for x in lech] == [khac] and duyet == []


def test_ghi_giong_nhau_hoac_mot_bang_thi_im():
    assert nq.lech_cung_nguon([_m("COPD"), _m("SuyTim")])[0] == []
    assert nq.lech_cung_nguon([_m("COPD"), _m("COPD", id="ITEM-02", decision="consider")])[0] == []


def test_huong_dan_khong_dem_so_va_nhieu_muc_cung_bang_thi_noi_khong_so_duoc():
    hd = [_m("A", design="Guideline"), _m("B", design="Guideline", decision="consider")]
    assert nq.lech_cung_nguon(hd) == ([], [], 0)
    ds = [_m("A"), _m("A", id="ITEM-02", decision="consider"), _m("B", decision="consider")]
    assert nq.lech_cung_nguon(ds) == ([], [], 1)


def test_khong_pmid_thi_so_theo_doi_khong_phan_biet_hoa_thuong():
    a, b = _m("A", pmid="", doi="10.1/Ab"), _m("B", pmid="", doi="10.1/aB", decision="consider")
    assert len(nq.lech_cung_nguon([a, b])[0]) == 1
    assert nq.lech_cung_nguon([_m("A", pmid=""), _m("B", pmid="", decision="consider")])[0] == [], "không có định danh thì không ghép bừa"


def test_loi_duyet_chi_phu_dung_chu_de(kho):
    ds = [_m("COPD_TimMach"), _m("COPD", decision="consider")]
    assert nq.lech_cung_nguon(ds, {"111": {"COPD"}})[0] == [] and len(nq.lech_cung_nguon(ds, {"111": {"COPD"}})[1]) == 1
    ngoai = [*ds, _m("SuyTim", decision="notyet")]
    assert len(nq.lech_cung_nguon(ngoai, {"111": {"COPD"}})[0]) == 1, "bảng ngoài chủ đề đã duyệt ghi khác thì vẫn phải báo"
    assert nq.lech_cung_nguon(ngoai, {"111": {"lien-bang"}})[0] == []
    assert len(nq.lech_cung_nguon(ds, {"111": {""}})[0]) == 1, "chủ đề trống không được phủ mọi bảng"


# ── N2 ──
def test_dan_ban_cu_thi_bao_kem_ma_ban_moi():
    cu, khai = nq.huong_dan_cu([_m("A", pmid="21", design="Guideline"), _m("A", id="ITEM-02", pmid="26", design="Guideline")], HO)
    assert [(x["muc"]["id"], x["dang_dan"], x["ban_moi"], x["pmid_moi"]) for x in cu] == [("ITEM-01", 2021, 2026, ["26"])] and khai == []


@pytest.mark.parametrize("cs,da_khai", [("bản thay thế ESC 2026 giữ nguyên", True), ("bản ESC 2026 không bàn lại điểm này", True),
                                        ("đã kiểm phiên bản 07/11/2026: chưa có bản thay thế", False), ("bản thay thế ESC 2023 giữ nguyên", False), ("", False)])
def test_ly_do_giu_phai_neu_dung_ban_moi_nhat(cs, da_khai):
    cu, khai = nq.huong_dan_cu([_m("A", pmid="21", gradeSource=cs)], HO)
    assert (len(khai), len(cu)) == ((1, 0) if da_khai else (0, 1))


def test_nam_doc_tu_chu_ghi_nguon_thang_va_chi_khi_chi_xet_tieu_de():
    assert nq.nam_cua_muc(_m("A", source="GOLD 2026 (dẫn GOLD 2024)"), HO[1]) == 2026
    assert nq.nam_cua_muc(_m("A", pmid="14", title="Lo âu lan toả", population="có ám ảnh"), HO[2]) is None
    assert nq.nam_cua_muc(_m("A", pmid="14", title="Rối loạn ám ảnh"), HO[2]) == 2014


@pytest.mark.parametrize("ho,nguon,nam", [
    ("ada-dai-thao-duong", "Hướng dẫn Canada 2025 về dự phòng HIV (toàn văn)", None),
    ("ada-dai-thao-duong", "ADA 2025–2026, tiêu chuẩn chăm sóc thừa cân béo phì: thuốc điều trị béo phì ở người lớn", None),
    ("ada-dai-thao-duong", "ADA 2025, Standards of care in overweight and obesity", None),
    ("ada-dai-thao-duong", "ADA 2026, chương 8: béo phì và quản lý cân nặng ở người đái tháo đường", 2026),
    ("ada-dai-thao-duong", "Standards of Care in Diabetes—2027", 2027),
    ("gina", "ESC Angina 2024", None), ("gina", "GINA 2026", 2026),
    ("gold", "Marigold 2024", None), ("gold", "Báo cáo GOLD 2027", 2027)])
def test_ten_viet_tat_nam_trong_chu_khac_khong_phai_ho_do(ho, nguon, nam):
    """23/12/2026: «Canada 2025» bị đọc thành «ADA 2025», bộ béo phì của ADA bị coi là bản cũ của bộ đái tháo đường."""
    h = next(x for x in nq.doc_ho() if x["ma"] == ho)
    assert nq.nam_cua_muc(_m("A", source=nguon, pmid=""), h) == nam


def test_kho_da_dan_ban_moi_hon_so_thi_lay_ban_do_lam_moc():
    cu, _ = nq.huong_dan_cu([_m("A", source="GOLD 2027"), _m("B", source="GOLD 2028")], HO)
    assert [(x["dang_dan"], x["ban_moi"]) for x in cu] == [(2027, 2028)]


def test_so_ho_that_dung_khuon():
    ho = nq.doc_ho(TOOLS.parent / "sync" / "ho-huong-dan.json")
    assert len(ho) >= 89 and len({h["ma"] for h in ho}) == len(ho)
    pm = [p for h in ho for b in h["ban"] for p in b["pmid"] if "chi_khi" not in h]
    assert len(pm) == len(set(pm)), "một PMID nằm ở hai bản hướng dẫn"
    for h in ho:
        for k in ("mau_tieu_de", "mau_nam", "chi_khi", "bo_khi"):
            nq.re.compile(h.get(k, ""))


def test_so_ho_sai_thu_tu_nam_thi_khong_doc(tmp_path):
    p = tmp_path / "x.json"
    p.write_text(json.dumps({"ho": [{"ma": "a", "ten": "a", "ban": [{"nam": 2026, "pmid": []}, {"nam": 2021, "pmid": []}]}]}), encoding="utf-8")
    with pytest.raises(ValueError):
        nq.doc_ho(p)


# ── N3 ──
def _t(td, ngay="2026/12/01 00:00", loai=("Journal Article",)):
    return {"title": td, "sortpubdate": ngay, "pubtype": list(loai)}


@pytest.mark.parametrize("t,nhan", [
    (_t("2027 ESC Guidelines for heart failure"), True),
    (_t("2026 ESC Guidelines for heart failure"), False),                                          # đồng xuất bản của bản đang khai
    (_t("Critical Update: ESC Guidelines for heart failure", "2027/02/01 00:00"), True),
    (_t("Commentary on the 2027 ESC Guidelines for heart failure"), False),
    (_t("2027 ESC Guidelines for heart failure", loai=("Comment",)), False),
    (_t("ESC Guidelines for heart failure", "2027/01/05 00:00", ("Practice Guideline",)), True),
    (_t("ESC Guidelines for heart failure", "2025/01/05 00:00", ("Practice Guideline",)), False),   # ra trước bản đang khai
    (_t("ESC Guidelines for heart failure", "2026/12/01 00:00"), True),                             # mới vào, chưa gán loại (BH38)
    (_t("ESC Guidelines for heart failure", "2026/12/01 00:00", ("Review",)), False),
    (_t("2027 ESC Guidelines for heart failure", ""), False)])                                      # không có ngày thì không kết luận
def test_chi_nhan_chinh_ban_huong_dan(t, nhan):
    assert nq.la_ban_huong_dan(t, 2026, HOM) is nhan


def _hoi(ids, tom, hong=False):
    def f(duong, tham):
        if hong:
            raise ConnectionError("mất mạng")
        return {"esearchresult": {"idlist": ids}} if duong.startswith("esearch") else {"result": tom}
    return f


def test_hoi_pubmed_bo_bai_da_biet_da_xem_va_tieu_de_lac():
    tom = {"30": _t("2027 ESC Guidelines for heart failure"), "31": _t("2027 ESC Guidelines for hypertension"), "99": _t("2027 ESC Guidelines for heart failure")}
    moi, hong = nq.ban_moi_tren_pubmed(HO, hoi=_hoi(["26", "30", "31", "99"], tom), nghi=0, hom_nay=HOM)
    assert [x["pmid"] for x in moi] == ["30"] and hong == []


def test_pubmed_hong_thi_noi_ra():
    assert nq.ban_moi_tren_pubmed(HO, hoi=_hoi([], {}, hong=True), nghi=0, hom_nay=HOM) == ([], ["esc"])


# ── cả kho, dòng lệnh ──
def test_ca_kho_va_goc_nhin_mot_bang(kho, capsys):
    _bang(kho, "COPD", _muc())
    f = _bang(kho, "SuyTim", _muc(decision="consider"), _muc("ITEM-02", pmid="21", design="Guideline"))
    _bang(kho, "Gout", _muc(pmid="555"), _muc("ITEM-02", pmid="21", design="Guideline"))
    _bang(kho, "SuyTim", _muc(decision="notyet"), ngay="20260101")     # bản cũ của cùng lát cắt không được đem so
    assert nq.main(["--dash", str(kho)]) == 1
    ra = capsys.readouterr().out
    assert "3 bảng, 5 mục · 1 nghiên cứu ghi khác nhau · 2 mục dẫn" in ra and "chưa đủ" not in ra
    assert nq.main(["--bang", str(f)]) == 1
    assert "1 nghiên cứu ghi khác nhau · 1 mục dẫn" in capsys.readouterr().out
    assert nq.main(["--dash", str(kho), "--ho-so", "111"]) == 0
    assert "2 mục ở 2 bảng" in capsys.readouterr().out


def test_kho_trong_la_khong_do_duoc_khong_phai_sach(kho, capsys):
    kho.mkdir()
    assert nq.main(["--dash", str(kho)]) == 2 and "⚪" in capsys.readouterr().out


def test_bang_hong_phai_hien_ra(kho, capsys):
    _bang(kho, "COPD", _muc())
    (kho / "WebDashboard_EBM_VanDeCuThe_Hong_20261223.html").write_text("<html>trống</html>", encoding="utf-8")
    assert nq.main(["--dash", str(kho)]) == 1 and "⚪ Không đọc được bảng" in capsys.readouterr().out


# ── ảnh chụp ──
def test_anh_chup_lam_moi_khi_bang_doi_va_dinh_ky_hoi_pubmed(kho, tmp_path):
    st = tmp_path / "state"
    f = _bang(kho, "COPD", _muc())
    _bang(kho, "SuyTim", _muc(decision="consider"))
    assert nq.can_lam_moi(kho, st, HOM) == "chưa có ảnh chụp"
    d = nq.ghi_anh(kho, st, HOM, hoi=_hoi(["30"], {"30": _t("2027 ESC Guidelines for heart failure")}), nghi=0)
    assert [x["pmid"] for x in d["moi"]] == ["30"] and d["ngay_hoi_pubmed"] == "2026-12-23"
    assert nq.can_lam_moi(kho, st, HOM) == ""
    assert "PubMed" in nq.can_lam_moi(kho, st, HOM + dt.timedelta(days=nq.HAN_HOI_NGAY))
    f.write_text(f.read_text(encoding="utf-8") + " ", encoding="utf-8")
    assert "đổi" in nq.can_lam_moi(kho, st, HOM)

    def cam(*_a):
        raise AssertionError("chưa tới kỳ mà vẫn hỏi PubMed")
    assert [x["pmid"] for x in nq.ghi_anh(kho, st, HOM, hoi=cam, nghi=0)["moi"]] == ["30"], "kết quả hỏi lần trước phải được giữ"


def test_pubmed_hong_thi_khong_ghi_ngay_hoi_va_hom_viec_noi_chua_hoi_duoc(kho, tmp_path):
    st = tmp_path / "state"
    _bang(kho, "COPD", _muc())
    d = nq.ghi_anh(kho, st, HOM, hoi=_hoi([], {}, hong=True), nghi=0)
    assert d["ngay_hoi_pubmed"] == "" and nq.can_lam_moi(kho, st, HOM)
    assert any("PubMed" in x for x in nq.viec(st, HOM)[2])


def test_may_khong_co_kho_thi_khong_nhac(kho, tmp_path):
    kho.mkdir()
    assert nq.can_lam_moi(kho, tmp_path / "state", HOM) == ""


def test_viec_cho_hom_viec(kho, tmp_path):
    st = tmp_path / "state"
    assert nq.viec(st, HOM)[0] == [] and nq.viec(st, HOM)[2], "chưa đo phải nói ⚪"
    _bang(kho, "COPD", _muc())
    _bang(kho, "SuyTim", _muc(decision="consider"), _muc("ITEM-02", pmid="21", design="Guideline"))
    nq.ghi_anh(kho, st, HOM, hoi=_hoi(["30"], {"30": _t("2027 ESC Guidelines for heart failure")}), nghi=0)
    ra, tt, chua = nq.viec(st, HOM)
    assert [x[1] for x in ra] == ["🛎", "🛎", "👤"] and "1 khác quyết định" in ra[2][2] and tt and chua == []
    assert any("ngày" in x for x in nq.viec(st, HOM + dt.timedelta(days=11))[2])


def test_phong_nen_khong_chong_nhau(kho):
    lenh = []
    assert nq.phong_nen(lenh.append) and lenh[0][-1] == "--ghi"
    assert not nq.phong_nen(lenh.append) and len(lenh) == 1
    cu = time.time() - nq.HAN_KHOA_GIAY - 5
    os.utime(nq.TEP_KHOA, (cu, cu))
    assert nq.phong_nen(lenh.append)
    assert not nq.phong_nen(), "dưới pytest không được phóng thật"


# ── nối dây: chốt không ai gọi thì không tồn tại ──
def _goi(tep: str, ham: str) -> set[str]:
    cay = ast.parse((TOOLS / tep).read_text(encoding="utf-8"))
    f = next(n for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and n.name == ham)
    return {n.func.id for n in ast.walk(f) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)} | {
        n.value for n in ast.walk(f) if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def test_noi_day_bo_nam_hom_viec_tu_sua():
    assert "kiem_nhat_quan_lien_bang.py" in _goi("xuat_goi_cap_nhat.py", "main")
    assert "giac_quan_nhat_quan_lien_bang" in _goi("tu_de_xuat_viec.py", "main")
    import tu_sua_chua as ts
    (v,) = [v for v in ts.VIEC_MAY if any("kiem_nhat_quan_lien_bang.py" in str(x) for x in v[1])]
    assert v[1][-1] == "--kiem" and v[2][-1] == "--phong-nen" and v[3] is False


def test_giac_quan_hong_thi_hien_ra(tmp_path, monkeypatch):
    import tu_de_xuat_viec as td
    chet = []
    monkeypatch.setattr(td, "_ghi_chet", lambda *a: chet.append(a))
    truoc = len(td._CHUA_DO)
    assert td.giac_quan_nhat_quan_lien_bang(tmp_path, HOM) == [] and len(td._CHUA_DO) == truoc + 1 and chet == []
    monkeypatch.setattr(td._ilu_mea, "spec_from_file_location", lambda *a, **k: None)
    assert td.giac_quan_nhat_quan_lien_bang(tmp_path, HOM) == [] and chet, "cảm biến hỏng mà im lặng"
