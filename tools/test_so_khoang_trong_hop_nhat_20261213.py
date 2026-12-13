"""Chốt I0 (13/12/2026) — SỔ KHOẢNG TRỐNG HỢP NHẤT `tools/so_khoang_trong.py` + điểm nối `xuat_obsidian.py`.

Số đo từ cloud 12/12: «Bản đồ vấn đề và khoảng trống» / «Khoảng trống và đề xuất nghiên cứu» ghi 831 (số NHÓM) còn «Vòng khoảng
trống» ghi 857 (số MỤC), manifest giữ hai vân tay riêng. Bất biến được chốt: cờ TẮT mặc định ⇒ vault/manifest/state y hệt trước ·
mã ổn định theo khoá vòng (giữ qua bản nối tiếp) · hai đơn vị đếm đặt tên riêng, cùng số trên mọi trang · mọi trang của họ khoảng
trống (Bản đồ · Đề xuất · Vòng · Việc đang chờ · Bắt đầu · hồ sơ vấn đề) mang CÙNG dấu ảnh chụp của cùng lượt · lệch ⇒ không ghi một
byte nào (vault, manifest, state), 🔴, mã 3 · chạy khô không ghi state · chạy lại 0 tệp đổi (KN-11) · một vân tay đầu vào.

Dữ liệu GIẢ (dashboard giả, vault tạm, HOME giả) — không mạng, không vault thật, không EndNote.
Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_so_khoang_trong_hop_nhat_20261213.py
"""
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


S = _nap("so_khoang_trong_t", "so_khoang_trong.py")
V = _nap("vong_khoang_trong_skt_t", "vong_khoang_trong.py")
KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
X = _nap("xuat_obsidian_skt_t", "xuat_obsidian.py")
BAY_GIO = dt.datetime(2026, 12, 13, 9, 0, 0)
HOM_NAY = BAY_GIO.date()


# ───────────────────────────── dữ liệu giả thuần ─────────────────────────────
def M(slug="A_20261201", idx=1, tieu_de="Thuốc Y", pmid="222"):
    return KT.MucVao(slug=slug, idx=idx, tieu_de=tieu_de, dec="notyet", grade="low", khoa=("PMID", pmid) if pmid else None)


def G(muc, khoa_nguon="PMID:222"):
    return KT.KhoangTrong(khoa_gom="%s|%s#%d" % (khoa_nguon, muc[0].slug, muc[0].idx), loai=("chua_du",), muc=list(muc),
                          khoa_nguon=khoa_nguon)


def CHU_DE():
    """Hai chủ đề hiện hành: A (3 mục) và B (1 mục)."""
    return {"A_20261201": {"lat_cat": "A", "hien_hanh": True, "tep": "WebDashboard_EBM_A_20261201.html",
                           "items": [{"id": "ITEM-01"}, {"id": "ITEM-02"}, {"id": "ITEM-03"}]},
            "B_20261201": {"lat_cat": "B", "hien_hanh": True, "tep": "WebDashboard_EBM_B_20261201.html",
                           "items": [{"id": "ITEM-01"}]}}


def KTS():
    """Nhóm 1 = hai mục cùng nguồn (A#1 + B#1, mục chép sang hai chủ đề); nhóm 2 = A#3."""
    return [G([M("A_20261201", 1), M("B_20261201", 1)]), G([M("A_20261201", 3, "Thuốc Z", "333")], khoa_nguon="PMID:333")]


def SO_VONG(kts=None, chu_de=None):
    return V.dung_so(kts or KTS(), chu_de or CHU_DE(), {}, set(), None, None, HOM_NAY)


# ───────────────────────────── cờ · mã ổn định ─────────────────────────────
def test_co_tat_mac_dinh_bien_moi_truong_thang_loi_khai(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    assert S.bat({}, home) == (False, "")
    (home / ".ebm-obsidian-vault.json").write_text(json.dumps({"so_khoang_trong_hop_nhat": True}), encoding="utf-8")
    assert S.bat({}, home)[0] is True
    assert S.bat({S.BIEN_CO: "tat"}, home)[0] is False, "biến môi trường thắng lời khai"
    (home / ".ebm-obsidian-vault.json").write_text(json.dumps({"so_khoang_trong_hop_nhat": "true"}), encoding="utf-8")
    assert S.bat({}, home)[0] is False, "khoá khai phải đúng kiểu true"
    b, loi = S.bat({S.BIEN_CO: "co le"}, home)
    assert b is False and "không hợp lệ" in loi


def test_ma_on_dinh_theo_khoa_vong_va_ma_nhom_theo_muc_nho_nhat():
    k = "WebDashboard_EBM_A.html|ITEM-02|PMID:222"
    assert S.ma_muc(k) == S.ma_muc(k) and S.ma_muc(k).startswith("KT-") and len(S.ma_muc(k)) == 13
    assert S.ma_muc(k) != S.ma_muc(k.replace("ITEM-02", "ITEM-03"))
    assert S.ma_nhom(["KT-bbbbbbbbbb", "KT-aaaaaaaaaa"]) == "KTN-aaaaaaaaaa"
    # bản nối tiếp: slug đổi ngày, chuỗi chủ đề (lat_cat) giữ nguyên ⇒ cùng mã
    cd1 = {"A_20261201": {"lat_cat": "A", "items": [{"id": "ITEM-01"}]}}
    cd2 = {"A_20261210": {"lat_cat": "A", "items": [{"id": "ITEM-01"}]}}
    s1 = S.dung_so([G([M("A_20261201", 1)])], None, cd1, V.phan_muc)
    s2 = S.dung_so([G([M("A_20261210", 1)])], None, cd2, V.phan_muc)
    assert set(s1["muc"]) == set(s2["muc"]) and set(s1["nhom"]) == set(s2["nhom"])


# ───────────────────────────── dựng sổ ─────────────────────────────
def test_hai_don_vi_dem_khop_so_vong_va_khong_loi():
    so = S.dung_so(KTS(), SO_VONG(), CHU_DE(), V.phan_muc, hom_nay=HOM_NAY)
    assert so["schema"] == S.SCHEMA and so["loi"] == []
    assert so["dem"]["nhom_mo"] == 2 and so["dem"]["muc_mo"] == 3 and so["dem"]["muc_so_vong"] == 3
    assert so["dem"]["theo_trang_thai"] == {"phat_hien": 3}
    assert S.so_nhom_theo_chu_de(so) == {"A_20261201": 2, "B_20261201": 1}
    # mọi mục mở đều thuộc ĐÚNG một nhóm, mọi nhóm có ≥ 1 mục
    for ma, r in so["muc"].items():
        assert [n for n, x in so["nhom"].items() if ma in x["muc"]] == [r["nhom"]]
    assert all(x["muc"] for x in so["nhom"].values())
    # dấu ảnh chụp: tất định, đổi khi trạng thái đổi
    so2 = S.dung_so(KTS(), SO_VONG(), CHU_DE(), V.phan_muc, hom_nay=HOM_NAY + dt.timedelta(days=3))
    assert so2["anh"] == so["anh"], "ngày đo không thuộc ảnh chụp"
    sv = SO_VONG()
    next(iter(sv["muc"].values()))["trang_thai"] = "co_ung_vien"
    assert S.dung_so(KTS(), sv, CHU_DE(), V.phan_muc)["anh"] != so["anh"]


def test_bat_bien_noi_tai_vo_thi_co_loi():
    sv = SO_VONG()
    k_thua = "A|ITEM-09|PMID:999"
    sv["muc"][k_thua] = {"chu_de": "A", "con_trong": True, "trang_thai": "phat_hien"}
    so = S.dung_so(KTS(), sv, CHU_DE(), V.phan_muc)
    assert any("MỞ của sổ vòng không thuộc nhóm" in x for x in so["loi"])
    sv = SO_VONG()
    sv["muc"].pop(next(iter(sv["muc"])))
    assert any("không MỞ trong sổ vòng" in x for x in S.dung_so(KTS(), sv, CHU_DE(), V.phan_muc)["loi"])
    kts = KTS() + [G([M("Z_20261201", 1, pmid="555")], khoa_nguon="PMID:555")]
    so = S.dung_so(kts, None, CHU_DE(), V.phan_muc)
    assert any("không thuộc chủ đề nào" in x for x in so["loi"]) and any("không còn mục nào" in x for x in so["loi"])
    kts = KTS() + [G([M("A_20261201", 1, "Thuốc Y lặp")])]          # cùng khoá vòng với nhóm 1 nhưng nằm ở nhóm khác
    assert any("hai nhóm" in x for x in S.dung_so(kts, None, CHU_DE(), V.phan_muc)["loi"])


def test_muc_da_dong_cua_so_vong_vao_so_nhung_khong_dem_mo():
    sv = SO_VONG()
    sv["muc"]["A|ITEM-08|PMID:888"] = {"chu_de": "A", "con_trong": False, "trang_thai": "da_lap"}
    sv["muc"]["A|ITEM-07|PMID:777"] = {"chu_de": "A", "con_trong": False, "trang_thai": "phat_hien", "thay_boi": "x"}
    so = S.dung_so(KTS(), sv, CHU_DE(), V.phan_muc)
    assert so["loi"] == [] and so["dem"]["muc_mo"] == 3 and so["dem"]["muc_so_vong"] == 4
    assert so["muc"][S.ma_muc("A|ITEM-08|PMID:888")]["nhom"] is None


# ───────────────────────────── đối chiếu trang ─────────────────────────────
def _trang(**tt):
    return "---\n" + "\n".join("%s: %s" % (k, json.dumps(v, ensure_ascii=False)) for k, v in tt.items()) + "\n---\n\n# x\n"


def _ban(so):
    a, d = so["anh"], so["dem"]
    return {"BD.md": _trang(so_khoang_trong=d["nhom_mo"], **{S.TRUONG_ANH: a}),
            "DX.md": _trang(so_khoang_trong=d["nhom_mo"], **{S.TRUONG_ANH: a}),
            "V.md": _trang(so_khoang_trong=d["nhom_mo"], so_muc_khoang_trong=d["muc_mo"], **{S.TRUONG_ANH: a}),
            "VC.md": _trang(so_nhom_khoang_trong=d["nhom_mo"], so_muc_khoang_trong=d["muc_mo"], **{S.TRUONG_ANH: a}),
            "00 Bắt đầu.md": _trang(**{S.TRUONG_ANH: a}),
            "VD/A.md": _trang(chu_de="A_20261201", so_cau_hoi_mo=2, **{S.TRUONG_ANH: a}),
            "VD/B.md": _trang(chu_de="B_20261201", so_cau_hoi_mo=1, **{S.TRUONG_ANH: a})}


DUONG = {"ban_do": "BD.md", "de_xuat": "DX.md", "vong": "V.md", "viec_cho": "VC.md", "trang_dau": "00 Bắt đầu.md", "van_de_thu_muc": "VD"}


def test_kiem_trang_khop_thi_rong_lech_thi_bao_dung_cho():
    so = S.dung_so(KTS(), SO_VONG(), CHU_DE(), V.phan_muc)
    assert S.kiem_trang(so, _ban(so), DUONG) == []
    for rel, cu, moi, mau in (("V.md", "so_khoang_trong: 2", "so_khoang_trong: 3", "V.md: so_khoang_trong"),
                              ("BD.md", "so_khoang_trong: 2", "so_khoang_trong: 3", "BD.md: so_khoang_trong"),
                              ("VC.md", "so_muc_khoang_trong: 3", "so_muc_khoang_trong: 2", "VC.md: so_muc_khoang_trong"),
                              ("VD/A.md", "so_cau_hoi_mo: 2", "so_cau_hoi_mo: 1", "VD/A.md: so_cau_hoi_mo"),
                              ("DX.md", so["anh"], "0" * 16, "DX.md: ảnh chụp"),
                              ("00 Bắt đầu.md", so["anh"], "1" * 16, "Bắt đầu.md: ảnh chụp")):
        ban = _ban(so)
        assert cu in ban[rel]
        ban[rel] = ban[rel].replace(cu, moi)
        loi = S.kiem_trang(so, ban, DUONG)
        assert len(loi) == 1 and mau in loi[0], (rel, loi)
    ban = _ban(so)
    del ban["VD/B.md"]
    assert any("không có hồ sơ vấn đề" in x for x in S.kiem_trang(so, ban, DUONG))
    ban = _ban(so)
    del ban["VC.md"]
    assert S.kiem_trang(so, ban, DUONG) == ["thiếu trang VC.md trong lượt dựng"]
    assert S.kiem_trang(so, ban, DUONG, bo_qua={"VC.md"}) == [], "trang bộ quét PII (chặn) đã bỏ không tính là thiếu"
    so_hong = dict(so, loi=["x"])
    assert S.kiem_trang(so_hong, _ban(so), DUONG) == ["sổ hợp nhất: x"]


def test_dong_dau_them_dau_khong_ghi_de_so_trang_tu_dem():
    so = S.dung_so(KTS(), SO_VONG(), CHU_DE(), V.phan_muc)
    van = _trang(loai="x", so_khoang_trong=99)
    moi = S.dong_dau(van, so, day_du=True)
    tt = S.doc_thuoc_tinh(moi)
    assert tt[S.TRUONG_ANH] == so["anh"] and tt[S.TRUONG_NHOM] == 2 and tt[S.TRUONG_MUC] == 3
    assert tt["so_khoang_trong"] == 99, "không bao giờ ghi đè số trang tự đếm"
    assert S.dong_dau(moi, so, day_du=True) == moi, "đóng dấu lần hai không đổi gì"
    tt2 = S.doc_thuoc_tinh(S.dong_dau(_trang(**{S.TRUONG_MUC: 7}), so, day_du=True))
    assert tt2[S.TRUONG_MUC] == 7
    assert S.dong_dau("# không có thuộc tính\n", so, day_du=True) == "# không có thuộc tính\n"


# ───────────────────────────── nối vào xuat_obsidian (vault tạm) ─────────────────────────────
def _muc_dash(pmid, title, dec, grade, id_):
    return {"id": id_, "title": title, "source": "Nguồn", "org": "Tổ chức", "dateVersion": "2024", "design": "RCT",
            "population": "Người lớn", "gradeSource": "GRADE", "gradeLevel": grade, "decision": dec, "action": "Hành động",
            "references": ["TL"], "pmid": pmid, "pico": {"P": "người lớn", "I": "thuốc X", "C": "giả dược", "O": "tử vong"}}


def _dash(items, q="Điều trị A?"):
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": q, "updated": "2026-10-20"},
            "summary": {"conclusion": "K", "doNow": ["A"], "dontDo": ["B"], "redFlags": ["C"]}, "items": items,
            "etd": {"certainty": "Thấp"}}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


@pytest.fixture
def goc_vault(tmp_path, monkeypatch):
    if X.KT is None or X.VKT is None or X.SKT is None:
        pytest.skip("lớp khoảng trống/sổ vòng/sổ hợp nhất không nạp được")
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))          # Windows: Path.home() đọc USERPROFILE, không đọc HOME
    monkeypatch.delenv(V.BIEN_CO, raising=False)
    monkeypatch.setenv(S.BIEN_CO, "tat")
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A_20261201.html").write_text(_dash([
        _muc_dash("111", "Thuốc X giảm tử vong", "apply", "high", "ITEM-01"),
        _muc_dash("222", "Thuốc Y — chưa đủ chứng cứ", "notyet", "low", "ITEM-02"),
        _muc_dash("333", "Thuốc Z — cân nhắc", "consider", "low", "ITEM-03")]), encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B_20261201.html").write_text(_dash([
        _muc_dash("222", "Thuốc Y — chưa đủ chứng cứ", "notyet", "low", "ITEM-01")], q="Điều trị B?"), encoding="utf-8")
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    return goc, vault


def _chay(goc, vault, ap_dung=True):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    a.ap_dung, a.im = ap_dung, True
    return X.chay(a, BAY_GIO, lambda duong, g: {"ma": 0, "loi": [], "ly_do": ""})


def _anh_vault(vault):
    return {p.relative_to(vault).as_posix(): p.read_bytes() for p in vault.rglob("*") if p.is_file()}


def _ho(vault):
    """{rel: thuộc tính} của mọi trang thuộc họ khoảng trống đang có trong vault."""
    duong = X.duong_ho_khoang_trong(X.VD is not None)
    ban = {p.relative_to(vault).as_posix(): p.read_text(encoding="utf-8") for p in vault.rglob("*.md")}
    return {rel: S.doc_thuoc_tinh(ban[rel]) for rel in S.ho_trang(duong, ban)}


def test_co_tat_vault_manifest_state_y_het_truoc(goc_vault, monkeypatch):
    goc, vault = goc_vault
    assert _chay(goc, vault) == 0
    assert not (goc / "state" / S.TEN_TEP).exists() and "so_khoang_trong" not in X.doc_manifest(vault)
    assert all(S.TRUONG_ANH not in (t or {}) for t in _ho(vault).values())
    truoc = _anh_vault(vault)
    monkeypatch.setattr(X, "SKT", None)        # như trước khi có lớp này
    assert _chay(goc, vault) == 0
    assert _anh_vault(vault) == truoc, "cờ tắt ⇒ vault y hệt bản không có sổ hợp nhất"


def test_bat_co_moi_trang_cung_anh_chup_cung_so_va_chay_lai_khong_doi(goc_vault, monkeypatch):
    goc, vault = goc_vault
    monkeypatch.setenv(S.BIEN_CO, "bat")
    assert X.da_cu(vault, goc, BAY_GIO)[0] is True
    assert _chay(goc, vault) == 0
    so = json.loads((goc / "state" / S.TEN_TEP).read_text(encoding="utf-8"))
    assert so["schema"] == S.SCHEMA and so["loi"] == []
    assert (goc / "state" / V.TEN_TEP).is_file(), "sổ hợp nhất BẬT kéo theo sổ vòng"
    d = so["dem"]
    assert d["nhom_mo"] >= 2 and d["muc_mo"] > d["nhom_mo"], "fixture có một nhóm hai mục (cùng nguồn ở hai chủ đề)"
    ho = _ho(vault)
    assert X.DUONG_KHOANG_TRONG in ho and X.DUONG_DE_XUAT in ho and X.DUONG_VONG in ho
    if X.VC is not None:
        assert X.DUONG_VIEC_CHO in ho
    if X.VD is not None:
        assert sum(1 for r in ho if r.startswith(X.VD.THU_MUC + "/")) == 2 and X.TEN_TRANG_DAU in ho
    assert {t[S.TRUONG_ANH] for t in ho.values()} == {so["anh"]}, "mọi trang của họ khoảng trống cùng MỘT ảnh chụp"
    for rel in (X.DUONG_KHOANG_TRONG, X.DUONG_DE_XUAT, X.DUONG_VONG):
        assert ho[rel]["so_khoang_trong"] == d["nhom_mo"] and ho[rel][S.TRUONG_NHOM] == d["nhom_mo"], rel
        assert ho[rel][S.TRUONG_MUC] == d["muc_mo"], rel
    assert ho[X.DUONG_VONG]["so_muc_lich_su"] == d["muc_so_vong"]
    if X.VC is not None:
        assert ho[X.DUONG_VIEC_CHO][S.TRUONG_NHOM] == d["nhom_mo"] and ho[X.DUONG_VIEC_CHO][S.TRUONG_MUC] == d["muc_mo"]
        vc = (vault / X.DUONG_VIEC_CHO).read_text(encoding="utf-8")
        assert "## Khoảng trống chứng cứ — sổ hợp nhất" in vc and so["anh"] in vc
    mf = X.doc_manifest(vault)
    assert mf["so_khoang_trong"] == {"van_tay": X.van_tay_so_hop_nhat(goc), "anh": so["anh"]}
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    truoc = _anh_vault(vault)
    st = {p.name: p.stat().st_mtime_ns for p in (goc / "state").iterdir()}
    assert _chay(goc, vault) == 0
    assert _anh_vault(vault) == truoc, "KN-11: chạy lại cùng đầu vào ⇒ 0 tệp đổi"
    assert {p.name: p.stat().st_mtime_ns for p in (goc / "state").iterdir()} == st, "nội dung không đổi ⇒ không chạm state/"


def test_lech_thi_khong_ghi_mot_byte_bao_do_ma_3(goc_vault, monkeypatch, capsys):
    goc, vault = goc_vault
    monkeypatch.setenv(S.BIEN_CO, "bat")
    assert _chay(goc, vault) == 0
    truoc = _anh_vault(vault)
    st = {p.name: p.read_bytes() for p in (goc / "state").iterdir()}
    # một chủ đề mới vào kho ⇒ lượt sau phải dựng lại; gây LỆCH: trang Vòng tự đếm thêm một nhóm
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_C_20261201.html").write_text(_dash([
        _muc_dash("444", "Thuốc W — chưa đủ", "notyet", "low", "ITEM-01")], q="Điều trị C?"), encoding="utf-8")
    goc_trang_vong = X.trang_vong

    def _vong_lech(*a, **k):
        return goc_trang_vong(*a, **k).replace("\nso_khoang_trong: ", "\nso_khoang_trong: 9", 1)

    monkeypatch.setattr(X, "trang_vong", _vong_lech)
    capsys.readouterr()
    assert _chay(goc, vault) == 3
    err = capsys.readouterr().err
    assert "🔴 Sổ khoảng trống hợp nhất LỆCH" in err and "Vòng khoảng trống.md: so_khoang_trong" in err
    assert _anh_vault(vault) == truoc, "lệch ⇒ không ghi một byte nào vào vault (kể cả manifest)"
    assert {p.name: p.read_bytes() for p in (goc / "state").iterdir()} == st, "lệch ⇒ state/ giữ nguyên"
    monkeypatch.setattr(X, "trang_vong", goc_trang_vong)
    assert _chay(goc, vault) == 0, "hết lệch ⇒ ghi bình thường"


def test_trang_cua_anh_chup_khac_la_lech(goc_vault, monkeypatch, capsys):
    goc, vault = goc_vault
    monkeypatch.setenv(S.BIEN_CO, "bat")
    goc_dong_dau = X.SKT.dong_dau

    def _dau_cu(van, so, day_du):
        moi = goc_dong_dau(van, so, day_du)
        return moi.replace('"%s"' % so["anh"], '"%s"' % ("f" * 16), 1) if "loai: \"de-xuat-nghien-cuu\"" in moi else moi

    monkeypatch.setattr(X.SKT, "dong_dau", _dau_cu)
    assert _chay(goc, vault) == 3
    assert "ảnh chụp ffffffffffffffff" in capsys.readouterr().err
    assert not (goc / "state" / S.TEN_TEP).exists() and not (vault / X.DUONG_KHOANG_TRONG).exists()


def test_chay_kho_khong_ghi_state(goc_vault, monkeypatch):
    goc, vault = goc_vault
    monkeypatch.setenv(S.BIEN_CO, "bat")
    truoc = _anh_vault(vault)
    assert _chay(goc, vault, ap_dung=False) == 0
    assert not (goc / "state" / S.TEN_TEP).exists() and _anh_vault(vault) == truoc


def test_mot_van_tay_dau_vao_cho_ca_ho(goc_vault, monkeypatch):
    goc, vault = goc_vault
    monkeypatch.setenv(V.BIEN_CO, "bat")                  # sổ vòng đã chạy từ trước, sổ hợp nhất chưa bật
    assert _chay(goc, vault) == 0
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    monkeypatch.setenv(S.BIEN_CO, "bat")
    assert X.da_cu(vault, goc, BAY_GIO) == (True, "sổ khoảng trống hợp nhất chưa có hoặc đầu vào của nó đã đổi"), \
        "bật cờ ⇒ vault cũ cho tới khi họ trang được đóng dấu ảnh chụp"
    assert _chay(goc, vault) == 0
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    uv = {"phien_ban": 1, "do_luc": "2026-12-13", "ket": {}}
    (goc / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps(uv), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu is True and ("ứng viên" in vi_sao or "sổ khoảng trống hợp nhất" in vi_sao)
    vt = X.van_tay_so_hop_nhat(goc)
    assert vt != X.doc_manifest(vault)["so_khoang_trong"]["van_tay"]
    assert _chay(goc, vault) == 0 and X.doc_manifest(vault)["so_khoang_trong"]["van_tay"] == vt


def test_xuat_obsidian_doi_chieu_truoc_khi_ghi():
    """Nối dây: `_chay_chinh` đối chiếu họ khoảng trống TRƯỚC `ghi_ban_sao`, lệch thì `return 3` trước khi tới bộ ghi."""
    nguon = (REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8").splitlines()
    thi_hanh = [d.strip() for d in nguon if d.strip() and not d.strip().startswith("#")]
    i_kiem = next(i for i, d in enumerate(thi_hanh) if d.startswith("loi_skt = SKT.kiem_trang(skt[\"so\"], ban_moi"))
    i_ghi = next(i for i, d in enumerate(thi_hanh) if d.startswith("kq = ghi_ban_sao(vault, ban_moi"))
    assert i_kiem < i_ghi and "return 3" in thi_hanh[i_kiem:i_ghi]
    assert any(d.startswith('"hop_nhat": {} if so_hop_nhat_bat(env, home) else None') for d in thi_hanh)
