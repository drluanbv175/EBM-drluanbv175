"""Chốt tên tệp tiếng Việt mà OneDrive trên Mac nhầm là một (`tools/ten_tep_onedrive.py`, 23/12/2026).

Bác sĩ 23/12/2026 (ảnh hộp thoại «A File Can't Be Synced»), nguyên văn: «Lại phát sinh lỗi đồng bộ Endnote như trước đây».

Đo thật: lượt sinh đầu tiên của lớp thẻ khám thêm 175 tệp; «Tiên lượng — Người loãng xương hoặc đã gãy xương · thẻ khám» và «Tiên lượng —
Người lớn viêm phổi cộng đồng tới phòng khám · thẻ khám» bị OneDrive gộp làm một ⇒ `FoundSameNamesUnderFolder` ⇒ ngừng đồng bộ.

Dữ liệu giả, thư mục tạm, không mạng, không đụng OneDrive. Phép đối chiếu với macOS chỉ chạy trên Mac.
Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_ten_tep_onedrive_20261223.py
"""
from __future__ import annotations

import ctypes
import datetime as dt
import importlib.util
import itertools
import json
import sys
import types
import unicodedata
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


T = _nap("ten_tep_onedrive_test", "ten_tep_onedrive.py")
X = _nap("xuat_obsidian_ten_tep", "xuat_obsidian.py")
S = _nap("obsidian_suc_khoe_ten_tep", "obsidian_suc_khoe.py")

LOANG = "Tiên lượng — Người loãng xương hoặc đã gãy xương"
LON = "Tiên lượng — Người lớn viêm phổi cộng đồng tới phòng khám"
RUOU = "Tiên lượng — Người lớn uống rượu nhiều"
THUOC, THUA = "Thuốc điều trị đái tháo đường", "Thừa cân — béo phì"
BAY_GIO = dt.datetime(2026, 12, 23, 17, 30)


# ───────────────────────────── luật nhầm ─────────────────────────────
@pytest.mark.parametrize("a,b", [(LOANG, LON), (LOANG, RUOU), (THUOC, THUA), ("Không xuất.md", "Khoảng trống và đề xuất nghiên cứu.md"),
                                 ("TIÊN LƯỢNG NGƯỜI LOÃNG XƯƠNG", "tiên lượng người lớn tuổi")])
def test_cap_ten_gay_loi_that_bi_nhan_ra_hai_chieu_va_ca_dang_tach_dau(a, b):
    assert T.de_nham(a, b) and T.de_nham(b, a)
    assert T.de_nham(unicodedata.normalize("NFD", a), b), "tên trên đĩa có thể ở dạng tách dấu"


@pytest.mark.parametrize("a,b", [(LON, RUOU), ("Loan", "Lớn"), ("Lo", "Lớn"), ("Bệnh gút", "Bệnh gan"), ("Hen", "Hen"), ("Suy tim", "Suy thận"),
                                 ("Lớn", "Lợn"), ("a", "")])
def test_cap_ten_phan_biet_duoc_khong_bi_bao(a, b):
    assert not T.de_nham(a, b) and not T.de_nham(b, a)


def test_cho_nham_chi_dung_ten_mang_chu_tron():
    i, ai = T.cho_nham(LOANG, LON)
    assert LOANG[i] == "o" and LON[i] == "ớ" and ai == 0 and T.cho_nham(LON, LOANG) == (i, 1)


def _tap_ten() -> list:
    dau, giua = ("Tiên lượng", "Người", "T"), ("lớn", "loãng", "loan", "lo", "thuốc", "thừa", "thu", "khoảng", "không", "khó", "ê", "e ấm", "Ộ", "OẢ")
    return ["%s %s%s" % (d, g, c) for d in dau for g in giua for c in ("", " xương", "ạ")] + ["", "ß ấ", "ss ấ"]


def test_quet_ca_thu_muc_cho_dung_moi_cap_nhu_so_tung_cap():
    ds = _tap_ten()
    nhanh = {frozenset(x[:2]) for x in T.cap_de_nham(ds)}
    assert nhanh == {frozenset((a, b)) for a, b in itertools.combinations(ds, 2) if T.de_nham(a, b)} and len(nhanh) > 20
    for tron, dau, i in T.cap_de_nham(ds):
        assert T.cho_nham(tron, dau) == (i, 0), "phần tử đầu là tên mang chữ trơn"


@pytest.mark.skipif(sys.platform != "darwin", reason="chỉ macOS có CoreFoundation")
def test_luat_khop_phep_so_ten_cua_macos():
    cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
    cf.CFStringCreateWithCharacters.restype = ctypes.c_void_p
    cf.CFStringCreateWithCharacters.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long]
    cf.CFStringCompare.restype = ctypes.c_long
    cf.CFStringCompare.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]

    def tao(s):
        b = s.encode("utf-16-le")
        return cf.CFStringCreateWithCharacters(None, b, len(b) // 2)
    ds = [t for t in _tap_ten() if "ß" not in t] + [LOANG, LON, RUOU, THUOC, THUA]
    ma = {t: tao(t) for t in ds}
    co = 1 | 16                                   # kCFCompareCaseInsensitive | kCFCompareNonliteral
    dem = 0
    for a, b in itertools.combinations(ds, 2):
        hai_chieu = cf.CFStringCompare(ma[a], ma[b], co) > 0 and cf.CFStringCompare(ma[b], ma[a], co) > 0
        assert hai_chieu == T.de_nham(a, b), (a, b)
        dem += hai_chieu
    assert dem > 20


# ───────────────────────────── tách tên ─────────────────────────────
def test_tach_ten_doi_ten_chua_co_giu_ten_dang_co_va_goi_lai_khong_doi():
    ten = {"a": LOANG, "b": LON, "c": RUOU, "d": THUOC, "e": THUA}
    ra = T.tach_ten(ten)
    assert ra == {**ten, "a": "Tiên lượng — Người · loãng xương hoặc đã gãy xương", "d": "Chủ đề · " + THUOC}
    assert T.cap_de_nham(ra.values()) == [] and T.tach_ten(dict(reversed(list(ten.items())))) == ra, "tất định"
    # tên mang chữ trơn đã có trên đĩa ⇒ đổi tên mới; cả hai đã có ⇒ để yên
    ra2 = T.tach_ten(ten, da_co=[LOANG, THUOC, THUA])
    assert ra2["a"] == LOANG and ra2["b"].startswith("Tiên lượng — Người · lớn") and ra2["c"].startswith("Tiên lượng — Người · lớn")
    assert ra2["d"] == THUOC and ra2["e"] == THUA
    # lượt sau: tên đã tách nằm trên đĩa ⇒ cùng kết quả
    assert T.tach_ten(ten, da_co=ra.values()) == ra and T.tach_ten(ten, da_co=ra2.values()) == ra2


def test_tach_ten_so_ca_voi_tep_dang_co_khong_thuoc_luot_nay_va_khong_sinh_ten_trung():
    assert T.tach_ten({"a": LON}, da_co=[LOANG])["a"] != LON, "tệp đang nằm trong thư mục cũng tính, dù lượt này không sinh nó"
    ra = T.tach_ten({"a": LOANG, "b": LON, "c": T.tach(LOANG, T.cho_nham(LOANG, LON)[0])})
    assert len({t.casefold() for t in ra.values()}) == 3 and T.cap_de_nham(ra.values()) == []
    assert T.tach_ten({"a": LOANG, "b": LON}, da_dung=["Tiên lượng — Người · loãng xương hoặc đã gãy xương"])["a"].startswith("Chủ đề · ")
    ra = T.tach_ten({"a": "Tiên lượng — loãng xương", "b": "Tiên lượng — lớn tuổi"})
    assert ra["a"] == "Chủ đề · Tiên lượng — loãng xương", "không để hai dấu câu liền nhau"


def test_lenh_quet_thu_muc_chi_doc(tmp_path, capsys):
    (tmp_path / "con").mkdir()
    for t in (LOANG, LON):
        (tmp_path / "con" / (t + ".md")).write_text("x", encoding="utf-8")
    truoc = sorted(p.name for p in tmp_path.rglob("*"))
    assert T.main([str(tmp_path)]) == 1 and "loãng" in unicodedata.normalize("NFC", capsys.readouterr().out)
    assert sorted(p.name for p in tmp_path.rglob("*")) == truoc
    (tmp_path / "con" / (LOANG + ".md")).unlink()
    assert T.main([str(tmp_path)]) == 0 and T.main([]) == 2 and T.main([str(tmp_path / "khong-co")]) == 2


# ───────────────────────────── bộ sinh vault ─────────────────────────────
def test_the_kham_moi_duoc_tach_ten_the_dang_co_giu_nguyen(monkeypatch):
    monkeypatch.setattr(X.TK, "co_the", lambda v, vd: True)
    vd = [types.SimpleNamespace(slug=s) for s in ("a", "b")]
    ten = {"a": LOANG, "b": LON}
    ra = X.ten_the_kham(vd, ten)
    assert ra["b"] == X.TK.ten_the(LON) and ra["a"] == "Tiên lượng — Người · loãng xương hoặc đã gãy xương" + X.TK.HAU_TO
    assert X.ten_the_kham(vd, ten, [X.TK.ten_the(LOANG)])["a"] == X.TK.ten_the(LOANG)


def test_trang_van_de_dang_co_giu_ten_trang_moi_duoc_tach():
    vd = [types.SimpleNamespace(slug=s, cau_hoi=q) for s, q in (("a", LOANG), ("b", LON))]
    goc = X.VD._ten_goc
    X.VD._ten_goc = lambda v, so_doan=1, toi_da=0: v.cau_hoi
    try:
        assert T.cap_de_nham(X.VD.dat_ten(vd).values()) == []
        assert X.VD.dat_ten(vd, (), [LOANG, LON]) == {"a": LOANG, "b": LON}, "hai trang đã lên đám mây: đổi tên là xoá rồi tạo, không đổi"
        assert X.VD.dat_ten(vd, (), [LOANG])["a"] == LOANG
    finally:
        X.VD._ten_goc = goc


def test_ten_dang_co_lay_dung_thu_muc_va_chi_tep_con_tren_dia(tmp_path):
    (tmp_path / "00 A").mkdir()
    (tmp_path / "00 A" / "x.y.md").write_text("x", encoding="utf-8")
    co = X.tep_he_dang_co(tmp_path, {"tep": {"00 A/x.y.md": "1", "00 A/da-doi.md": "2"}})
    assert co == {"00 A/x.y.md"} and X.ten_co_trong(co, "00 A") == {"x.y"} and X.ten_co_trong(co, "00 B") == set()
    assert X.tep_he_dang_co(tmp_path, {}) == frozenset()


def _ghi(vault, ban, mf, gio=0, **k):
    return X.ghi_ban_sao(vault, ban, mf, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t", bay_gio=BAY_GIO + dt.timedelta(hours=gio),
                         **{"tranh_nham_ten": True, **k})


def test_hai_ten_de_nham_cung_moi_chi_tao_mot_tep_moi_luot(tmp_path):
    a, b, c = ("01 Chỉ mục/%s.md" % t for t in (LOANG, LON, "Khác"))
    ban = {a: "1\n", b: "2\n", c: "3\n"}
    kq = _ghi(tmp_path, ban, {})
    assert (tmp_path / b).exists() != (tmp_path / a).exists() and (tmp_path / c).exists(), "hai tên dễ nhầm không cùng lên một mẻ"
    (cho,) = kq["cho_tach"]
    assert kq["moi"] == 2 and cho not in kq["tep_moi"] and kq["cho_tach"][cho] == BAY_GIO.isoformat()
    # chưa đủ giờ ⇒ vẫn chờ, giờ bắt đầu giữ nguyên; đủ giờ ⇒ tạo
    mf = {"tep": kq["tep_moi"], "cho_tach": kq["cho_tach"]}
    kq2 = _ghi(tmp_path, ban, mf, gio=X.CHO_TACH_GIO - 1)
    assert kq2["cho_tach"] == kq["cho_tach"] and not (tmp_path / cho).exists()
    kq3 = _ghi(tmp_path, ban, mf, gio=X.CHO_TACH_GIO)
    assert kq3["cho_tach"] == {} and (tmp_path / cho).exists() and set(kq3["tep_moi"]) == set(ban)


def test_luoi_do_chi_bat_trong_cay_dong_bo_va_khong_dung_tep_dang_co(tmp_path):
    ban = {"%s.md" % LOANG: "1\n", "%s.md" % LON: "2\n"}
    kq = X.ghi_ban_sao(tmp_path / "v", ban, {}, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t", bay_gio=BAY_GIO)
    assert kq["moi"] == 2 and kq["cho_tach"] == {}, "vault ngoài đám mây không cần chờ"
    kq = X.ghi_ban_sao(tmp_path / "OneDrive" / "v", ban, {}, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t", bay_gio=BAY_GIO)
    assert kq["moi"] == 1 and len(kq["cho_tach"]) == 1
    # hai tệp cùng có trên đĩa: cập nhật tại chỗ như thường
    kq = _ghi(tmp_path / "v", {k: v + "mới\n" for k, v in ban.items()}, {"tep": {k: X.sha16(v) for k, v in ban.items()}})
    assert kq["doi"] == 2 and kq["cho_tach"] == {}


def test_tao_lai_tep_vang_theo_lenh_cung_qua_luoi_va_giu_khoa(tmp_path):
    ban = {"%s.md" % LOANG: "1\n", "%s.md" % LON: "2\n"}
    kq = _ghi(tmp_path, ban, {"tep": {k: X.sha16(v) for k, v in ban.items()}}, tao_lai_vang=True)
    assert len(kq["cho_tach"]) == 1 and len(list(tmp_path.iterdir())) == 1 and set(kq["tep_moi"]) == set(ban), "tệp chờ vẫn thuộc hệ"


def test_tep_cho_du_gio_lam_ban_sao_thanh_cu(tmp_path, monkeypatch):
    (tmp_path / X.TEN_MANIFEST).write_text(json.dumps({"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tep": {}, "cho_tach": {"x.md": BAY_GIO.isoformat()}}),
                                           encoding="utf-8")
    monkeypatch.setattr(X, "khuon_moi_hon", lambda mf: "")
    cu, vi_sao = X.da_cu(tmp_path, tmp_path, BAY_GIO + dt.timedelta(hours=X.CHO_TACH_GIO))
    assert cu and "x.md" in vi_sao
    assert "x.md" not in X.da_cu(tmp_path, tmp_path, BAY_GIO)[1]
    # tệp đang chờ mà bộ kiểm độ cũ vốn đòi phải có (bản đồ tổng quan): chưa đủ giờ thì không kêu «chưa có» — kẻo lượt nền chạy lại mãi vô ích
    bases = {r: X.sha16(v) for r, v in X.khung_nhin_bases().items()}
    for cho, thieu in (({}, True), ({X.DUONG_BAN_DO_TRANG: BAY_GIO.isoformat()}, False)):
        (tmp_path / X.TEN_MANIFEST).write_text(json.dumps({"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tep": bases, "cho_tach": cho}), encoding="utf-8")
        assert ("bản đồ tổng quan" in X.da_cu(tmp_path, tmp_path, BAY_GIO)[1]) == thieu


# ───────────────────────────── đầu–cuối ─────────────────────────────
def _dash(goc, ten, hoi, pmid):
    muc = {"id": "ITEM-01", "title": "Mục " + pmid, "source": "Nguồn thử", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT", "population": "Người lớn",
           "gradeSource": "GRADE thử", "gradeLevel": "mod", "decision": "apply", "action": "Hành động thử", "references": ["Tài liệu thử"], "pmid": pmid}
    data = {"meta": {"eyebrow": "Thử", "question": hoi, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"}, "updated": "2026-12-20"},
            "summary": {"conclusion": "Kết luận thử", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]}, "items": [muc]}
    (goc / "EBM-Dashboards" / ("WebDashboard_EBM_VanDeCuThe_%s_20261220.html" % ten)).write_text(
        "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>", encoding="utf-8")


def _ten(vault, thu_muc):
    return sorted(unicodedata.normalize("NFC", p.stem) for p in (vault / thu_muc).glob("*.md"))


@pytest.fixture
def vault_thu(tmp_path, monkeypatch):
    """(gốc dữ liệu, vault, hàm chạy một lượt sinh) — dữ liệu tổng hợp, không mạng, không đụng khoá/trạng thái máy."""
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    goc, vault = tmp_path / "goc", tmp_path / "vault"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    X.khoi_tao(vault)

    def chay():
        a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
        a.ap_dung, a.im = True, True
        assert X.chay(a, BAY_GIO, lambda duong, g: {"ma": 0, "loi": [], "ly_do": ""}) == 0
    return goc, vault, chay


def test_vault_that_them_van_de_moi_thi_tach_ten_moi_va_giu_ten_da_co(vault_thu):
    goc, vault, chay = vault_thu
    _dash(goc, "LoangXuong", "Người loãng xương", "111")
    chay()
    trang, the = _ten(vault, X.VD.THU_MUC), _ten(vault, X.TK.THU_MUC)
    cu_trang, cu_the = [t for t in trang if "loãng" in t], [t for t in the if "loãng" in t]
    assert len(cu_trang) == len(cu_the) == 1 and "·" not in cu_trang[0]
    _dash(goc, "NguoiLon", "Người lớn viêm phổi", "222")
    chay()
    for thu_muc, cu in ((X.VD.THU_MUC, cu_trang), (X.TK.THU_MUC, cu_the)):
        nay = _ten(vault, thu_muc)
        assert cu[0] in nay, "tên đang có trên đĩa không đổi"
        assert any("lớn" in t for t in nay) and T.cap_de_nham(nay) == []


def test_hai_trang_da_len_dam_may_giu_ten_the_moi_duoc_tach(vault_thu, monkeypatch):
    """Đúng tình huống 23/12/2026: hai trang vấn đề có từ trước, lớp thẻ khám thêm sau."""
    goc, vault, chay = vault_thu
    _dash(goc, "LoangXuong", "Người loãng xương", "111")
    _dash(goc, "NguoiLon", "Người lớn viêm phổi", "222")
    loang, lon = "Người loãng xương", "Người lớn viêm phổi"
    monkeypatch.setattr(X, "tep_he_dang_co", lambda v, mf: frozenset(
        ["%s/%s.md" % (X.VD.THU_MUC, t) for t in (loang, lon)] + ["%s/%s.md" % (X.TK.THU_MUC, X.TK.ten_the(loang))]))
    chay()
    assert _ten(vault, X.VD.THU_MUC) == sorted([loang, lon])
    the = _ten(vault, X.TK.THU_MUC)
    assert X.TK.ten_the(loang) in the and len(the) == 2 and T.cap_de_nham(the) == [], "thẻ đang có giữ tên, thẻ mới được tách"


# ───────────────────────────── công cụ sức khoẻ ─────────────────────────────
def test_suc_khoe_neu_cap_ten_dang_cho_len(monkeypatch, capsys, tmp_path):
    a, b, c = "The/%s.md" % LOANG, "The/%s.md" % LON, "Khac/%s.md" % LON
    kq = S.so_khop({a, b, c}, {})
    assert kq["nham_ten"] == [(a, LON + ".md")]
    assert S.so_khop({a, b}, {b: [2]})["nham_ten"] == [], "một tệp đã lên thì không gộp hai tệp thêm mới"
    monkeypatch.setattr(S, "do_onedrive", lambda v: (kq, ""))
    monkeypatch.setattr(S, "do_lien_ket", lambda v: (None, "tắt"))
    assert S.kiem(tmp_path) == 1 and "🔴 OneDrive nhầm hai tên này" in capsys.readouterr().out
