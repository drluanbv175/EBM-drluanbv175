"""Chốt 22/12/2026 — «352 khoảng trống có ứng viên» nhưng hàng chờ bản nối tiếp ghi 1 phiếu.

Hai lỗi gốc: (a) sổ vòng gộp «chỉ có thử nghiệm ngẫu nhiên» với «đủ điều kiện lập phiếu» thành một số; (b) hàng chờ chỉ tác vụ tháng
ghi nên đứng yên khi bản nối tiếp mới ra. Bất biến được chốt: luật «đủ điều kiện» một nguồn · sổ bản cũ ⇒ ⚪, không phải 0 · hàng chờ
lạc hậu bị báo và lập lại ở nền · trần bác sĩ đã đặt KHÔNG lan sang phiếu mới, lời bác sĩ không bị xoá. Dữ liệu giả, không mạng."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


V = _nap("vong_hc22", "vong_khoang_trong.py")
H = _nap("hang_cho_hc22", "hang_cho_ban_noi_tiep.py")
L = _nap("lam_moi_hc22", "lam_moi_hang_cho_noi_tiep.py")
KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
OK = "✓ không phát hiện rút bài (tra 2026-12-12)"
NGAY = dt.date(2026, 12, 22)


def _uv(pmid, loai="Phân tích gộp", nam=2026, rut=OK):
    return {"pmid": pmid, "nam": nam, "loai": loai, "tieu_de": "t", "rut": rut}


def _so(*ung_vien, nam_goc=2019, slug="A_20261218"):
    rec = {"do_duoc": True, "do_luc": "2026-12-12", "ung_vien": list(ung_vien)}
    if nam_goc is not None:
        rec["nam_goc"] = nam_goc
    m = KT.MucVao(slug=slug, idx=1, tieu_de="Thuốc Y", dec="notyet", grade="low", khoa=("PMID", "222"), pico=(), thiet_ke="Đoàn hệ")
    g = KT.KhoangTrong(khoa_gom="PMID:222|x", loai=("chua_du",), muc=[m], ung_vien=rec, khoa_nguon="PMID:222")
    cd = {slug: {"lat_cat": "A", "hien_hanh": True, "tep": "x.html", "items": [{"id": "ITEM-01", "title": "Thuốc Y"}]}}
    return V.dung_so([g], cd, {}, set(), None, None, NGAY)


def _hc(*cap, **them):
    """Hàng chờ giả: cap = (chủ đề, [pmid…])."""
    return dict({"so_phieu": len(cap), "tran_ngan_sach": None, "tran_ngan_sach_trang_thai": H.CHO_TRAN, "toan_van": {
        "do_duoc": True, "chua": 0}, "phieu": [{"chu_de": s, "khoang_trong": [{"ung_vien": [{"pmid": p} for p in pm]}]}
                                              for s, pm in cap]}, **them)


def _goc(tmp_path, so=None, hc=None):
    st = tmp_path / "state"
    st.mkdir(exist_ok=True)
    if so is not None:
        (st / V.TEN_TEP).write_text(json.dumps(so), encoding="utf-8")
    if hc is not None:
        (st / V.TEN_TEP_NOI_TIEP).write_text(json.dumps(hc), encoding="utf-8")
    return tmp_path


def _mot(so):
    return next(iter(so["muc"].values()))


# ───────────────────────────── sổ tách hai nhóm ─────────────────────────────
@pytest.mark.parametrize("uv, du, nhom", [
    ([_uv("9")], ["9"], "du_phieu"),
    ([_uv("9", "Guideline"), _uv("8", "RCT")], ["9"], "du_phieu"),
    ([_uv("8", "RCT")], [], "chua_du"),
    ([_uv("9", nam=2019)], [], "chua_du"),
])
def test_so_tach_du_dieu_kien_lap_phieu(uv, du, nhom):
    so = _so(*uv)
    r = _mot(so)
    assert r["trang_thai"] == "co_ung_vien", "mã trạng thái giữ nguyên"
    assert r["ung_vien_du_phieu"] == du
    assert V.tach_co_ung_vien(so) == dict({"du_phieu": 0, "chua_du": 0, "khong_do": 0}, **{nhom: 1})


def test_khong_ro_nam_hoac_so_cu_la_khong_do_duoc_khong_phai_0():
    so = _so(_uv("9"), nam_goc=None)
    assert _mot(so)["ung_vien_du_phieu"] is None and V.tach_co_ung_vien(so)["khong_do"] == 1
    cu = _so(_uv("9"))
    del _mot(cu)["ung_vien_du_phieu"]
    assert V.tach_co_ung_vien(cu) == {"du_phieu": 0, "chua_du": 0, "khong_do": 1}
    assert "⚪ 1 chưa đo được" in V.cau_tach(cu) and V.phieu_can_co(cu) is None


def test_tach_chi_dem_khoang_trong_con_mo_dang_co_ung_vien():
    for sua in ({"con_trong": False}, {"thay_boi": "k"}, {"trang_thai": "phat_hien"}):
        so = _so(_uv("9"))
        _mot(so).update(sua)
        assert sum(V.tach_co_ung_vien(so).values()) == 0 and V.cau_tach(so) == "", sua


def test_trang_vault_va_dong_lenh_in_cau_tach(tmp_path, capsys):
    so = _so(_uv("9"))
    than = "\n".join(V.trang_vault(so, None))
    assert "Trong 1 khoảng trống có ứng viên: 1 đủ điều kiện lập phiếu" in than and "| đủ điều kiện lập phiếu |" in than
    assert "| đủ điều kiện lập phiếu |" not in "\n".join(V.trang_vault(_so(_uv("8", "RCT")), None))
    goc = _goc(tmp_path, so, _hc(("Cu_20261201", ["1"])))
    assert V.main(["--goc", str(goc)]) == 0
    out = capsys.readouterr().out
    assert "1 đủ điều kiện lập phiếu" in out and "đã cũ" in out and "--ghi" in out


# ───────────────────────────── hàng chờ lạc hậu ─────────────────────────────
def test_lac_hau_khi_thieu_thua_hay_doi_ung_vien():
    so = _so(_uv("9"))
    assert V.hang_cho_lac_hau(so, _hc(("A_20261218", ["9"]))) == ""
    for hc, chu in ((_hc(), "thiếu 1 · thừa 0"), (_hc(("A_20261218", ["9"]), ("B", ["1"])), "thiếu 0 · thừa 1"),
                    (_hc(("A_20261218", ["7"])), "đổi ứng viên 1")):
        assert chu in V.hang_cho_lac_hau(so, hc)
    assert V.hang_cho_lac_hau(_so(_uv("8", "RCT")), _hc()) == "", "chỉ có thử nghiệm đơn lẻ ⇒ 0 phiếu là ĐÚNG"
    for khong_so_duoc in (None, [], {}, {"phieu": None}):
        assert V.hang_cho_lac_hau(so, khong_so_duoc) == ""


def test_so_ban_cu_chi_bao_phieu_cua_ban_khong_con_hien_hanh():
    so = _so(_uv("9"))
    del _mot(so)["ung_vien_du_phieu"]
    assert V.hang_cho_lac_hau(so, _hc(("A_20261218", ["1"]))) == ""
    assert "A_20261201" in V.hang_cho_lac_hau(so, _hc(("A_20261201", ["1"])))


def test_hom_viec_bao_hang_cho_cu_thay_vi_doc_so_lieu_cu(tmp_path):
    env = {V.BIEN_CO: "bat"}
    hc = _hc(("Cu_20261201", ["1"]), toan_van={"do_duoc": True, "chua": 5})
    ra, loi = V.giac_quan(_goc(tmp_path, _so(_uv("9")), hc), env, tmp_path)
    assert loi == "" and [x[1] for x in ra] == ["🛎"] and "CŨ" in ra[0][2] and ra[0][3] == V.LENH_LAP_NOI_TIEP
    assert "5 ứng viên" not in ra[0][2], "số bài thiếu của hàng chờ cũ không được đọc như số hiện tại"
    ra, _ = V.giac_quan(_goc(tmp_path, None, _hc(("A_20261218", ["9"]), toan_van={"do_duoc": True, "chua": 5})), env, tmp_path)
    assert [x[1] for x in ra] == ["🛎", "👤"] and "5 ứng viên" in ra[0][2]


def test_phieu_cho_duyet_la_goi_tq08_co_ly_do_pham_vi_chi_phi(tmp_path):
    N = _nap("nguyen_tac_duyet_hc22", "nguyen_tac_duyet.py")
    env = {V.BIEN_CO: "bat"}
    hc = _hc(("A_20261218", ["9"]), tong_uoc_tinh_token={"tham_khao_trieu_token": [0.5, 0.8]})
    ra, _ = V.giac_quan(_goc(tmp_path, _so(_uv("9")), hc), env, tmp_path)
    assert len(ra) == 1 and ra[0][1] == "👤" and "≈ 0,5–0,8 triệu token" in ra[0][2] and "1 chủ đề" in ra[0][2]
    assert N.phan_loai(ra[0][2], ra[0][3]) == "TQ-08"
    g = N.goi_duyet(ra[0][2], ra[0][3], "TQ-08", hom_nay=NGAY)
    dg = {x["ma"]: x["ket"] for x in g["bon_tru"]["danh_gia"]}
    assert dg["ly_do_chay"] == "đạt" and dg["pham_vi"] == "đạt" and not g["bon_tru"]["thong_tin"]["thieu"], g["bon_tru"]
    for het in ({"tran_ngan_sach": "2 triệu"}, {"phieu": [dict(hc["phieu"][0], quyet_dinh_bac_si="hoãn")]}):
        assert V.giac_quan(_goc(tmp_path, None, dict(hc, **het)), env, tmp_path)[0] == [], het


# ───────────────────────────── trần bác sĩ gắn đúng phiếu ─────────────────────────────
def test_tran_cu_khong_lan_sang_phieu_moi_va_loi_bac_si_con_nguyen():
    cu = _hc(("Cu_20261201", ["1"]), tran_ngan_sach="TẤT CẢ phiếu", tran_ngan_sach_trang_thai="bác sĩ đã đặt 15/12")
    moi = _hc(("A_20261218", ["9"]))
    r = H.gop_voi_cu(moi, cu)
    assert r["tran_ngan_sach"] is None and r["tran_ngan_sach_trang_thai"].startswith(H.CHO_TRAN)
    assert r["tran_da_dat"] == [{"tran_ngan_sach": "TẤT CẢ phiếu", "trang_thai": "bác sĩ đã đặt 15/12", "pham_vi": ["Cu_20261201"]}]
    assert H.gop_voi_cu(moi, r) == r, "chạy lại không đổi, không nhân đôi lịch sử"


def test_tran_giu_khi_khong_co_phieu_moi_ke_ca_khi_bot_phieu():
    cu = _hc(("A", ["9", "8"]), ("B", ["1"]), tran_ngan_sach="2 triệu", tran_ngan_sach_trang_thai="bác sĩ đặt")
    r = H.gop_voi_cu(_hc(("A", ["9"])), cu)
    assert r["tran_ngan_sach"] == "2 triệu" and "tran_da_dat" not in r
    r = H.gop_voi_cu(_hc(("A", ["9", "7"])), cu)
    assert r["tran_ngan_sach"] is None, "chủ đề cũ thêm ứng viên mới cũng là đối tượng mới"


def test_quyet_dinh_phieu_het_hieu_luc_khi_co_ung_vien_moi():
    cu = _hc(("A", ["9"]), ("B", ["1"]))
    for p in cu["phieu"]:
        p["quyet_dinh_bac_si"] = "duyệt"
    a, b = H.gop_voi_cu(_hc(("A", ["9", "7"]), ("B", ["1"])), cu)["phieu"]
    assert "quyet_dinh_bac_si" not in a and a["quyet_dinh_cu"] == ["duyệt"]
    assert b["quyet_dinh_bac_si"] == "duyệt" and "quyet_dinh_cu" not in b


# ───────────────────────────── dòng lệnh, nền, dây nối ─────────────────────────────
def test_kiem_va_phong_nen(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(L, "TEP_KHOA", tmp_path / "khoa" / "k")
    goi = []
    monkeypatch.setattr(L.subprocess, "Popen", lambda lenh, **kw: goi.append(lenh))
    assert L.main(["--goc", str(tmp_path), "--kiem"]) == 0, "chưa có sổ ⇒ không so được, không báo đỏ"
    goc = _goc(tmp_path, _so(_uv("9")))
    (goc / "state" / V.TEN_TEP_UNG_VIEN).write_text("{}", encoding="utf-8")
    assert L.main(["--goc", str(goc), "--kiem"]) == 1 and "chưa lập hàng chờ" in capsys.readouterr().out
    _goc(tmp_path, None, _hc(("Cu_20261201", ["1"])))
    assert L.main(["--goc", str(goc), "--kiem"]) == 1 and goi == []
    assert L.main(["--goc", str(goc), "--phong-nen"]) == 0
    assert len(goi) == 1 and goi[0][0] == sys.executable and goi[0][1].endswith("hang_cho_ban_noi_tiep.py") and goi[0][2:] == ["--ghi", "--goc", str(goc.resolve())]
    assert L.main(["--goc", str(goc), "--phong-nen"]) == 0 and len(goi) == 1, "lượt trước còn khoá ⇒ không phóng chồng"
    _goc(tmp_path, None, _hc(("A_20261218", ["9"])))
    assert L.main(["--goc", str(goc), "--kiem"]) == 0


def test_co_tat_thi_khong_kiem_khong_phong(tmp_path, monkeypatch):
    monkeypatch.setenv(H.CO, "tat")
    monkeypatch.setattr(L, "phong_nen", lambda *_a, **_k: pytest.fail("cờ tắt mà vẫn phóng"))
    goc = _goc(tmp_path, _so(_uv("9")), _hc(("Cu_20261201", ["1"])))
    assert L.main(["--goc", str(goc), "--phong-nen"]) == 0


def test_tu_sua_chua_goi_cong_cu():
    ts = _nap("tsc_hc22", "tu_sua_chua.py")
    muc = [v for v in ts.VIEC_MAY if "tools/lam_moi_hang_cho_noi_tiep.py" in (v[1] or [])]
    assert len(muc) == 1 and muc[0][1][-1] == "--kiem" and muc[0][2][-1] == "--phong-nen" and muc[0][3] is False
