#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt «bảo hiểm y tế + hướng dẫn Bộ Y tế tại điểm khám» (`tra_bhyt_byt.py`, BH202): nhận tên thuốc, khớp bệnh, hiệu lực văn bản, dò văn bản mới,
nối vào `tra_diem_kham.py`, hòm việc và tự sửa chữa. Không chạm mạng, không chạm sổ thật."""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import tra_bhyt_byt as bb  # noqa: E402
import tra_diem_kham as tk  # noqa: E402

HOM = dt.date(2026, 12, 23)
B = bb.nap_bhyt()
D = bb.nap_byt()


def _ten(cau: str, **kw) -> list[str]:
    return [bb.bo_dau(t["ten"]) for t in bb.thuoc_trong_cau(cau, B, **kw)]


# ── dữ liệu ──
def test_danh_muc_du_1037_so_thu_tu():
    d = B["d"]
    assert {t["stt"] for t in d["thuoc"]} == set(range(1, 1038))
    assert {t["muc"] for t in d["thuoc"]} == {1, 2, 3, 4} and set(d["_muc"]) == {"1", "2", "3", "4"}
    assert all(t["duong"].strip() for t in d["thuoc"])
    assert d["_hieu_luc"]["van_ban"] == "Thông tư 20/2022/TT-BYT" and dt.date.fromisoformat(d["_hieu_luc"]["kiem_ngay"])


def test_ten_da_do_khong_co_thi_khong_nam_trong_danh_muc():
    assert not [x for x in B["d"]["khong_co"] if bb.khoa_ten(x) in B["chi_muc"]]
    assert not [a for a, b in B["khac"].items() if b not in B["chi_muc"]], "tên khác trỏ vào tên không có trong danh mục"


def test_van_ban_bo_y_te_du_truong():
    so, ma = {m["so"] for m in D["muc"]}, {bb.ma_qd(m) for m in D["muc"]}
    assert len(D["muc"]) >= 130 and len(ma) == len(D["muc"])
    for m in D["muc"]:
        dt.date.fromisoformat(m["ngay"])
        assert m["ten"].strip() and m["chu_de"].strip(), m["so"]
        assert m.get("thay_boi", "") == "" or m["thay_boi"] in so, m["so"]
    assert not ma & set(D["_da_xet"])
    assert sum(bool(m["tu_khoa"]) for m in D["muc"]) >= 120


# ── nhận tên thuốc ──
@pytest.mark.parametrize("cau,co", [
    ("suy tim dùng dapagliflozin", "dapagliflozin"), ("Amoxicillin/clavulanate cho viêm xoang", "amoxicillin"), ("thêm spironolactone", "spironolacton"),
    ("liều acid acetylsalicylic", "acid acetylsalicylic"), ("bù sắt uống", "sat sulfat"), ("sắt fumarat", "sat fumarat"), ("vitamin K tiêm", "vitamin k")])
def test_nhan_ten_thuoc(cau, co):
    ds = bb.thuoc_trong_cau(cau, B)
    assert any(co in bb.bo_dau(t["ten"]) and t["hang"] for t in ds), _ten(cau)


@pytest.mark.parametrize("cau", ["khoảng cách tái khám", "kali máu 5,8", "albumin niệu tăng", "as a result", "diễn giải kết quả", "huyết tương", "còn 70 phần trăm",
                                 "rối loạn lipid máu", "chụp MRA động mạch cảnh", "calci máu thấp", "tăng immunoglobulin huyết thanh", "nồng độ natri"])
def test_chu_thuong_khong_bi_nhan_la_thuoc(cau):
    assert _ten(cau) == []


def test_chu_viet_dung_sau_khong_dinh_vao_ten_thuoc():
    assert _ten("dùng budesonid để giảm viêm") == ["budesonid"]


def test_vitamin_giu_dung_chu_cai():
    (t,) = bb.thuoc_trong_cau("vitamin K tiêm", B)
    assert {h["ten"] for h in t["hang"]} and all("vitamin K" in h["ten"] or "Vitamin K" in h["ten"] or "K1" in h["ten"] for h in t["hang"])


@pytest.mark.parametrize("cau,co", [("SGLT2i", "empagliflozin"), ("ức chế SGLT-2", "dapagliflozin"), ("GLP-1 RA", "liraglutid"), ("DPP-4i", "linagliptin"),
                                    ("kháng aldosterone", "spironolacton"), ("JAKi", "tofacitinib"), ("statins", "atorvastatin"), ("sắt truyền tĩnh mạch", "sat sucrose"), ("viên sắt", "sat sulfat"), ("MRA trong suy tim", "spironolacton")])
def test_mo_nhom_thuoc_tu_cau_hoi(cau, co):
    assert any(co in x for x in _ten(cau))
    assert not any(co in x for x in _ten(cau, mo_nhom=False)), "tắt mở nhóm mà vẫn ra thuốc của nhóm"


def test_nhom_nhac_trong_the_khong_keo_ca_nhom(tmp_path):
    kq = bb.tra("suy tim dùng dapagliflozin", ["Giảm liều sulfonylurea khi thêm dapagliflozin; theo dõi furosemid."], state=tmp_path, hom_nay=HOM)
    ten = [bb.bo_dau(t["ten"]) for t in kq["thuoc"]]
    assert "gliclazid" not in ten and ten.count("dapagliflozin") == 1 and "furosemid" in ten


def test_thuoc_hit_chi_lay_dang_hit():
    for t in bb.thuoc_trong_cau("ICS cho người bệnh COPD", B):
        assert all(bb.RE_HIT.search(h["duong"]) for h in t["hang"]), t["ten"]


# ── dòng in ra ──
def _dong(cau, tmp_path, du=False, hom_nay=HOM, **kw):
    return "\n".join(bb.dong(bb.tra(cau, state=tmp_path, hom_nay=hom_nay, **kw), du))


def test_tra_du_van_ban_hang_va_dieu_kien(tmp_path):
    s = _dong("suy tim phân suất tống máu giảm dùng dapagliflozin", tmp_path)
    assert "Thông tư 20/2022/TT-BYT" in s and "kiểm hiệu lực 23/12/2026" in s
    assert "hạng II" in s and "quỹ trả 70%" in s and "Điều 8 Thông tư 37/2024/TT-BYT" in s
    assert "1857/QĐ-BYT (05/07/2022)" in s and "chưa qua người kiểm" in s


def test_thuoc_moi_tuyen_khong_kem_dong_vuot_hang(tmp_path):
    s = _dong("spironolacton", tmp_path)
    assert "bệnh viện mọi hạng" in s and "Điều 8" not in s


def test_ten_la_thi_im_ten_da_do_thi_noi_khong_co(tmp_path):
    assert _dong("thuốc zzyxumab cho bệnh lạ", tmp_path) == ""
    assert "không có trong danh mục" in _dong("semaglutid", tmp_path)


def test_qua_han_kiem_thi_noi_ro(tmp_path):
    assert "chưa kiểm lại" not in _dong("dapagliflozin", tmp_path)
    assert "quá 30 ngày chưa kiểm lại" in _dong("dapagliflozin", tmp_path, hom_nay=HOM + dt.timedelta(days=31))


def _anh(state: Path, moi=(), hong=(), ngay=HOM):
    state.mkdir(exist_ok=True)
    (state / bb.TEN_ANH).write_text(json.dumps({"ngay": ngay.isoformat(), "thu_gan_nhat": ngay.isoformat(), "moi": list(moi), "hong": list(hong)}), encoding="utf-8")


TT_MOI = {"so": "99/2027/TT-BYT", "ngay": "2027-01-10", "ten": "danh mục thuốc", "loai": "thong_tu"}
QD_MOI = {"so": "9999/QĐ-BYT", "ngay": "2027-01-10", "ten": "Hướng dẫn chẩn đoán và điều trị bệnh X", "loai": "huong_dan"}


def test_thong_tu_moi_phai_hien_canh_bao(tmp_path):
    _anh(tmp_path, [QD_MOI, TT_MOI])
    s = _dong("dapagliflozin", tmp_path)
    assert "🟠" in s and "99/2027/TT-BYT (10/01/2027)" in s and "9999/QĐ-BYT" not in s


def test_ngay_kiem_chi_doi_khi_lan_thong_tu_do_duoc(tmp_path):
    sau = HOM + dt.timedelta(days=10)
    _anh(tmp_path, ngay=sau)
    assert bb.ngay_kiem(B, tmp_path)[0] == sau.isoformat()
    _anh(tmp_path, hong=["thong_tu"], ngay=sau)
    assert bb.ngay_kiem(B, tmp_path)[0] == HOM.isoformat()


def test_du_lieu_hong_thi_noi_khong_doc_duoc(tmp_path):
    hong = tmp_path / "x.json"
    hong.write_text("{", encoding="utf-8")
    s = _dong("dapagliflozin suy tim", tmp_path, tep_bhyt=hong)
    assert "⚪ KHÔNG ĐỌC ĐƯỢC danh mục thuốc bảo hiểm y tế" in s and "1857/QĐ-BYT" in s


# ── khớp bệnh ──
def _so(cau):
    return [m["so"] for m in bb.van_ban_khop(cau, D)]


@pytest.mark.parametrize("cau,so", [("suy tim cấp", "1857/QĐ-BYT"), ("suy tim cap", "1857/QĐ-BYT"), ("lao phổi mới phát hiện", "162/QĐ-BYT")])
def test_khop_benh(cau, so):
    assert _so(cau)[0] == so


def test_ban_bi_thay_khong_hien():
    cu = {m["so"] for m in D["muc"] if m.get("thay_boi")}
    assert cu, "sổ không ghi bản nào đã bị thay"
    for m in D["muc"]:
        for k in m["tu_khoa"]:
            assert not cu & set(_so(k)), (m["so"], k)


def test_ban_bi_thay_khong_hien_du_moi_nhat_cua_chu_de():
    m = {"so": "1/QĐ-BYT", "ngay": "2024-01-01", "ten": "bệnh X", "chu_de": "x", "tu_khoa": ["bệnh x"]}
    assert bb.van_ban_khop("bệnh X", {"muc": [m]}) == [m]
    assert bb.van_ban_khop("bệnh X", {"muc": [{**m, "thay_boi": "2/QĐ-BYT"}]}) == []


def test_cum_bo_qua_va_tu_khoa_dai_thang_tu_khoa_ngan():
    thieu_mau = {m["so"] for m in D["muc"] if "thiếu máu" in m["tu_khoa"]}
    assert not thieu_mau & set(_so("bệnh tim thiếu máu cục bộ"))
    tien = [m for m in bb.van_ban_khop("tiền đái tháo đường", D)]
    assert tien and all("tiền đái tháo đường" in m["tu_khoa"] for m in tien)


def test_cau_khong_dau_khong_nhan_tu_mo_ho():
    assert not {m["so"] for m in D["muc"] if "hen" in m["tu_khoa"]} & set(_so("hen tai kham sau hai tuan"))


def test_huong_dan_cu_kem_nhac_doi_chieu():
    m = next(m for m in D["muc"] if m["ngay"] < "2016" and not m.get("thay_boi"))
    assert "đối chiếu hướng dẫn hiện hành" in bb.dong_van_ban([m], HOM)[0]
    assert "đối chiếu" not in bb.dong_van_ban([{**m, "ngay": "2025-01-01"}], HOM)[0]


# ── dò văn bản mới ──
HANG = [{"so": "37/2024/TT-BYT", "ngay": "2024-11-16", "ten": "a"}]
KCB_CU = "<p>Quyết định số 1857/QĐ-BYT ngày 05/07/2022 về việc ban hành Hướng dẫn chẩn đoán và điều trị suy tim</p>"


def test_do_moi_thay_van_ban_la():
    hang = HANG + [{"so": "99/2027/TT-BYT", "ngay": "2027-01-10", "ten": "danh mục thuốc"}, {"so": "5/2019/TT-BYT", "ngay": "2019-01-01", "ten": "cũ"},
                   {"so": "100/QĐ-BYT", "ngay": "2027-01-10", "ten": "quyết định"}]
    kcb = KCB_CU + "<p>Quyết định số 9999/QĐ-BYT ngày 10 tháng 1 năm 2027 ban hành “Hướng dẫn chẩn đoán và điều trị bệnh X”</p>"
    moi, hong = bb.do_moi(hoi=lambda tk_: hang, tai=lambda u: kcb)
    assert not hong and {x["so"] for x in moi} == {"99/2027/TT-BYT", "9999/QĐ-BYT"}
    assert {x["so"]: x["loai"] for x in moi} == {"99/2027/TT-BYT": "thong_tu", "9999/QĐ-BYT": "huong_dan"}


def test_so_quyet_dinh_trung_nhung_khac_nam_la_van_ban_moi():
    kcb = KCB_CU + "<p>Quyết định số 1857/QĐ-BYT ngày 10/01/2027 ban hành Hướng dẫn chẩn đoán và điều trị suy tim</p>"
    assert [(x["so"], x["ngay"]) for x in bb.do_moi(hoi=lambda tk_: HANG, tai=lambda u: kcb)[0]] == [("1857/QĐ-BYT", "2027-01-10")]


def test_khong_thay_lai_van_ban_da_biet_la_lan_hong():
    """Trang đổi cấu trúc trả về rỗng: phải ghi «hỏng», không được đọc thành «không có văn bản mới»."""
    assert bb.do_moi(hoi=lambda tk_: [], tai=lambda u: KCB_CU)[1] == ["thong_tu"]
    assert bb.do_moi(hoi=lambda tk_: HANG, tai=lambda u: "<p>bảo trì</p>")[1] == ["huong_dan"]


def test_lan_hong_giu_van_ban_moi_cua_luot_truoc(tmp_path):
    _anh(tmp_path, [TT_MOI, QD_MOI])

    def loi(*a):
        raise OSError("mất mạng")
    d = bb.ghi_anh(tmp_path, HOM + dt.timedelta(days=7), hoi=loi, tai=lambda u: KCB_CU)
    assert [x["so"] for x in d["moi"]] == ["99/2027/TT-BYT"] and d["hong"] == ["thong_tu"]
    d = bb.ghi_anh(tmp_path, HOM + dt.timedelta(days=8), hoi=loi, tai=loi)
    assert d["ngay"] == (HOM + dt.timedelta(days=7)).isoformat() and d["thu_gan_nhat"] == (HOM + dt.timedelta(days=8)).isoformat()
    assert not list(tmp_path.glob("*.tam"))


def test_can_lam_moi(tmp_path):
    assert bb.can_lam_moi(tmp_path / "khong-co", HOM) == ""
    assert "chưa dò" in bb.can_lam_moi(tmp_path, HOM)
    _anh(tmp_path)
    assert bb.can_lam_moi(tmp_path, HOM + dt.timedelta(days=6)) == "" and bb.can_lam_moi(tmp_path, HOM + dt.timedelta(days=7))
    _anh(tmp_path, hong=["thong_tu"])
    assert bb.can_lam_moi(tmp_path, HOM) == "" and "làn hỏng" in bb.can_lam_moi(tmp_path, HOM + dt.timedelta(days=1))


def test_phong_nen_khong_chay_duoi_pytest():
    assert bb.phong_nen() is False


# ── hòm việc ──
def test_viec_cho_hom_viec(tmp_path):
    ra, tt, chua = bb.viec(tmp_path, HOM)
    assert ra == [] and "chưa dò lần nào" in chua[0]
    _anh(tmp_path, [TT_MOI, QD_MOI])
    ra, tt, chua = bb.viec(tmp_path, HOM)
    assert [r[1] for r in ra] == ["🛎", "🛎"] and "99/2027/TT-BYT" in ra[0][2] and "9999/QĐ-BYT" in ra[1][2] and chua == [] and "134" in tt[0]
    _anh(tmp_path, hong=["thong_tu", "huong_dan"])
    ra, _, chua = bb.viec(tmp_path, HOM + dt.timedelta(days=40))
    assert ra == [] and len(chua) == 2 and "kiểm lần cuối 23/12/2026" in chua[0] and "kcb.vn" in chua[1]


def test_noi_vao_tu_sua_chua_va_hom_viec(tmp_path, monkeypatch):
    import tu_de_xuat_viec as td
    import tu_sua_chua as ts
    (v,) = [v for v in ts.VIEC_MAY if any("tra_bhyt_byt.py" in str(x) for x in v[1])]
    assert v[1][-1] == "--kiem" and v[2][-1] == "--phong-nen" and v[3] is False
    _anh(tmp_path, [TT_MOI])
    truoc = td._SO_GIAC_QUAN["chay"]
    assert "99/2027/TT-BYT" in td.giac_quan_bhyt_byt(tmp_path, HOM)[0][2] and td._SO_GIAC_QUAN["chay"] == truoc + 1
    assert "\n    de_xuat += giac_quan_bhyt_byt()\n" in (TOOLS / "tu_de_xuat_viec.py").read_text(encoding="utf-8")


# ── nối vào tra điểm khám ──
def _the(khuyen_cao, chu_de="Suy tim", **kw):
    return {"id": "X", "recommendation": khuyen_cao, "source": {"title": chu_de}, **kw}


def test_tra_diem_kham_goi_dung_the(monkeypatch):
    nhan = {}
    monkeypatch.setattr(bb, "tra", lambda cau, the=None, chu_de=None, state=None, **kw: nhan.update(the=the, chu_de=chu_de) or {"thuoc": [], "van_ban": [], "loi": []})
    tk._viet_nam("hỏi", [_the("dùng dapagliflozin"), _the("dùng digoxin", _dung_y=False)])
    assert nhan["the"] == ["dùng dapagliflozin"], "thẻ khác ý không được góp tên thuốc"
    tk._viet_nam("hỏi", [_the("a " * 400 + "digoxin")])
    assert "digoxin" not in nhan["the"][0], "thuốc nằm ngoài phần chữ đang hiện không được góp"


def test_phan_phu_hong_khong_lam_mat_cau_tra_loi(monkeypatch, capsys):
    def loi(*a, **kw):
        raise RuntimeError("hỏng")
    monkeypatch.setattr(bb, "tra", loi)
    kq = tk._viet_nam("suy tim", [])
    monkeypatch.undo()
    tk._in_viet_nam(kq)
    assert "KHÔNG ĐỌC ĐƯỢC" in capsys.readouterr().out


def test_in_ca_khi_so_chua_co_the(capsys):
    tk.in_quick_view("suy tim dapagliflozin", [], set(), 0.1, ghi=False, viet_nam=tk._viet_nam("suy tim dapagliflozin", []))
    s = capsys.readouterr().out
    assert "💊" in s and "🏛" in s and s.index("🏛") < s.index("Tra tay")


def test_main_truyen_khoi_viet_nam():
    ma = (TOOLS / "tra_diem_kham.py").read_text(encoding="utf-8")
    assert ma.count("viet_nam=_viet_nam(q, ket)") == 2


def test_dong_lenh_chay_duoc(tmp_path):
    r = subprocess.run([sys.executable, "-B", str(TOOLS / "tra_bhyt_byt.py"), "--state", str(tmp_path), "gút", "allopurinol"], capture_output=True, text=True,
                       encoding="utf-8", stdin=subprocess.DEVNULL)
    assert r.returncode == 0 and "Allopurinol" in r.stdout
    r = subprocess.run([sys.executable, "-B", str(TOOLS / "tra_bhyt_byt.py"), "--state", str(tmp_path), "--kiem"], capture_output=True, text=True,
                       encoding="utf-8", stdin=subprocess.DEVNULL)
    assert r.returncode == 1
