"""Chốt hồi quy cho «Bản đồ chuyên khoa EndNote» (05/12/2026): ảnh chụp chỉ-đọc cây bộ nhóm → nhóm → bản ghi
(`cay_chuyen_khoa_endnote.py`), mô hình chuyên khoa → vấn đề → vấn đề con (`obsidian_chuyen_khoa.py`) và nối vào `xuat_obsidian`.

Mỗi luật có ca lấy từ số đo thật 05/12: thẻ bao `<sets>` từng nuốt bộ đầu tiên; chủ đề chỉ «qua nguồn chung» từng kéo về MỌI khoảng
trống của nó (3.992 → 1.098 liên kết); 44 nhóm «EBM · …» cũ từng hiện «chưa tổng hợp»; nhóm chưa xếp được gợi ý theo bản ghi chung.
Không mở EndNote thật: SQLite trong bộ nhớ + `es` giả.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import random
import re
import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
CK = _nap("obsidian_chuyen_khoa", "obsidian_chuyen_khoa.py")
CAY = _nap("cay_ck_dut_1205", "cay_chuyen_khoa_endnote.py")
X = _nap("xuat_obsidian_ck_dut", "xuat_obsidian.py")
BAY_GIO = dt.datetime(2026, 12, 5, 9, 0, 0)
HOM_NAY = BAY_GIO.date()


# ───────────────────────────── giải XML EndNote ─────────────────────────────
def test_giai_bo_nhom_va_bo_dong_khac():
    xml = ("<groupset><ids><id> S-1 </id></ids><name>Tim m&#7841;ch &amp; m&#7841;ch</name>"
           "<members><member>U1</member><member> U2 </member><member></member></members></groupset>")
    assert CAY.giai_bo_nhom(xml) == {"uuid": "S-1", "ten": "Tim mạch & mạch", "nhom": ["U1", "U2"]}
    assert CAY.giai_bo_nhom(xml.encode("utf-8"))["uuid"] == "S-1"
    assert CAY.giai_bo_nhom("<setlist><sets><set>S-1</set></sets></setlist>") is None
    assert CAY.giai_bo_nhom("<groupset><name>không id</name></groupset>") is None


def test_thu_tu_bo_nhom_khong_nuot_the_bao_sets():
    """Đo 05/12: mẫu `<set[^>]*>` khớp cả `<sets>` ⇒ bộ đầu tiên «Tim mạch» mất chỗ và rơi xuống cuối."""
    xml = '<setlist><sets><set collapsed="0">S-1</set><set>S-2</set><set collapsed="1"> S-3 </set></sets></setlist>'
    assert CAY.giai_thu_tu(xml) == ["S-1", "S-2", "S-3"]


@pytest.mark.parametrize("acc,doi,ky_vong", [
    ("12345", "", ("12345", "")),
    (" PMID: 678 ", "https://doi.org/10.1/ABC", ("678", "10.1/abc")),
    ("pmid:9", "http://dx.doi.org/10.2/X", ("9", "10.2/x")),
    ("WOS:000123456", "10.3/y", ("", "10.3/y")),
    (None, None, ("", "")),
])
def test_dinh_danh_cung_luat_cam_bien(acc, doi, ky_vong):
    assert CAY.dinh_danh(acc, doi) == ky_vong


class _EsGia:
    """`endnote_suc_khoe` giả: spec «ten|loai», members «1,2,3»; members «HONG» ⇒ ValueError."""

    def __init__(self, kn=None, loi=None):
        self.kn, self.loi = kn, loi

    @staticmethod
    def _giai_spec(spec):
        s = spec.decode() if isinstance(spec, bytes) else spec
        m = re.search(r"<name>(.*?)</name>.*?<type>(.*?)</type>", s, re.S)
        return m.group(1), m.group(2)

    @staticmethod
    def giai_thanh_vien(mem):
        if mem == "HONG":
            raise ValueError("blob hỏng")
        return [int(x) for x in mem.split(",") if x]

    @contextmanager
    def ban_sao_csdl(self, _tv):
        if self.loi:
            raise self.loi
        yield self.kn

    @staticmethod
    def sdb(tv):
        return Path(tv)


def _spec(uuid, ten, loai="custom"):
    return "<group><ids><id>%s</id></ids><name>%s</name><type>%s</type></group>" % (uuid, ten, loai)


def _kn():
    kn = sqlite3.connect(":memory:")
    kn.executescript("CREATE TABLE misc(code, subcode, value); CREATE TABLE groups(group_id, spec, members);"
                     "CREATE TABLE refs(id, year, trash_state, accession_number, electronic_resource_number);")
    kn.executemany("INSERT INTO misc VALUES (?,?,?)", [
        (17, 1, "<groupset><ids><id>S-B</id></ids><name>Bộ B</name><members><member>U2</member></members></groupset>"),
        (17, 2, "<groupset><ids><id>S-A</id></ids><name>Bộ A</name><members><member>U1</member></members></groupset>"),
        (17, 3, "<groupset><ids><id>S-Z</id></ids><name>Bộ ngoài thứ tự</name><members></members></groupset>"),
        (18, 0, "<setlist><sets><set>S-A</set><set>S-B</set></sets></setlist>")])
    kn.executemany("INSERT INTO groups VALUES (?,?,?)", [
        (10, _spec("U1", "Nhóm một"), "1,2"), (11, _spec("U2", "Nhóm hai"), "2,3"),
        (12, _spec("U3", "Nhóm thông minh", "smart"), "1"), (13, _spec("U4", "Nhóm hỏng"), "HONG")])
    kn.executemany("INSERT INTO refs VALUES (?,?,?,?,?)", [
        (1, "2021", 0, "111", ""), (2, 2024, 0, "PMID: 222", "doi.org/10.9/Z"), (3, "2019abc", 1, "WOS:1", "10.9/w"),
        (4, "2020", 0, "444", "")])
    return kn


def test_doc_cay_thu_tu_nhom_tuy_bien_va_ban_ghi():
    cay = CAY.doc_cay(_kn(), _EsGia())
    assert [b["ten"] for b in cay["chuyen_khoa"]] == ["Bộ A", "Bộ B", "Bộ ngoài thứ tự"]
    assert [n["group_id"] for n in cay["nhom"]] == [10, 11, 13], "chỉ nhóm tuỳ biến (custom), không nhóm thông minh"
    hong = next(n for n in cay["nhom"] if n["group_id"] == 13)
    assert hong["rec"] == [] and "KHÔNG ĐO ĐƯỢC" in hong["loi"]
    assert cay["ban_ghi"] == {"1": ["111", "", "2021", False], "2": ["222", "doi.org/10.9/z", "2024", False],
                              "3": ["", "10.9/w", "2019", True]}, "ban_ghi chỉ gồm bản ghi thành viên; rác giữ cờ"
    assert "4" not in cay["ban_ghi"]


def test_chup_khong_do_duoc_khong_bao_gio_la_cay_rong(tmp_path):
    for tv, es in ((None, _EsGia()), (tmp_path / "vang.enl", _EsGia()),
                   (tmp_path / "co.enl", _EsGia(loi=sqlite3.DatabaseError("database disk image is malformed")))):
        if tv is not None and tv.name == "co.enl":
            tv.write_text("x", encoding="utf-8")
        d = CAY.chup(tv, HOM_NAY, es)
        assert d["do_duoc"] is False and d["ly_do"] and "nhom" not in d and "chuyen_khoa" not in d
    assert "DatabaseError" in d["ly_do"]
    tv = tmp_path / "tot.enl"
    tv.write_text("x", encoding="utf-8")
    d = CAY.chup(tv, HOM_NAY, _EsGia(kn=_kn()))
    assert d["do_duoc"] is True and d["dau_van"] and len(d["nhom"]) == 3
    assert CAY.kiem_cay(json.loads(json.dumps(d))) is not None


def test_kiem_cay_va_van_tay_bo_ngay_chup():
    tot = {"phien_ban": CAY.PHIEN_BAN, "do_luc": "2026-12-05", "do_duoc": True, "ly_do": "", "dau_van": "a",
           "chuyen_khoa": [], "nhom": [], "ban_ghi": {}}
    assert CAY.kiem_cay(tot) is tot
    assert CAY.kiem_cay(dict(tot, phien_ban=99)) is None
    assert CAY.kiem_cay(dict(tot, nhom=None)) is None
    hong = {"phien_ban": CAY.PHIEN_BAN, "do_duoc": False, "ly_do": "x"}
    assert CAY.kiem_cay(hong) is hong and CAY.kiem_cay({"phien_ban": CAY.PHIEN_BAN, "do_duoc": False}) is None
    assert CAY.van_tay(tot) == CAY.van_tay(dict(tot, do_luc="2027-01-01", dau_van="b"))
    assert CAY.van_tay(tot) != CAY.van_tay(dict(tot, nhom=[{"group_id": 1}])) and CAY.van_tay(None) == ""


def test_tinh_trang_cu_khi_chua_co_hong_doi_hoac_qua_han():
    tot = {"do_duoc": True, "do_luc": "2026-12-01", "dau_van": "v1", "chuyen_khoa": [1], "nhom": [1, 2]}
    assert CAY.tinh_trang(None, "v1", HOM_NAY)[0] is True
    assert CAY.tinh_trang({"do_duoc": False, "ly_do": "x"}, "v1", HOM_NAY)[0] is True
    assert CAY.tinh_trang(tot, "v2", HOM_NAY) == (True, CAY.tinh_trang(tot, "v1", HOM_NAY)[1] + " — thư viện EndNote đã đổi")
    assert CAY.tinh_trang(tot, "v1", HOM_NAY)[0] is False
    assert CAY.tinh_trang(tot, "", HOM_NAY)[0] is False, "không đo được dấu vân tay ⇒ chỉ xét tuổi"
    assert CAY.tinh_trang(tot, "v1", HOM_NAY + dt.timedelta(days=CAY.HAN_NGAY + 4))[0] is True
    assert CAY.tinh_trang(dict(tot, do_luc="hỏng"), "v1", HOM_NAY)[0] is True


def test_main_ghi_giu_anh_chup_tot_khi_lan_sau_khong_doc_duoc(tmp_path, monkeypatch):
    # `main()` đo tuổi ảnh chụp theo đồng hồ THẬT (`dt.date.today()`) ⇒ ảnh chụp giả phải mang ngày thật; ghim HOM_NAY cố định
    # (05/12) làm test tự đỏ sau HAN_NGAY = 7 ngày (đo 13/12/2026: đỏ trên master — sửa fixture, không nới assertion).
    tot = {"phien_ban": CAY.PHIEN_BAN, "do_luc": dt.date.today().isoformat(), "do_duoc": True, "ly_do": "", "dau_van": "v1",
           "chuyen_khoa": [{"uuid": "S", "ten": "Tim mạch", "nhom": ["U"]}],
           "nhom": [{"group_id": 1, "uuid": "U", "ten": "Suy tim", "rec": [1]}], "ban_ghi": {"1": ["111", "", "2024", False]}}
    lam_moi = []
    monkeypatch.setattr(CAY, "thu_vien_khai", lambda: tmp_path / "tv.enl")
    monkeypatch.setattr(CAY, "dau_van", lambda tv, es=None: "v1")
    monkeypatch.setattr(CAY, "lam_moi_vault", lambda goc: lam_moi.append(goc))
    monkeypatch.setattr(CAY, "chup", lambda tv, hn, es=None: dict(tot))
    goc = tmp_path / "goc"
    assert CAY.main(["--kiem", "--goc", str(goc)]) == 1, "chưa có ảnh chụp ⇒ cũ"
    assert CAY.main(["--ghi", "--goc", str(goc)]) == 0 and lam_moi == [goc]
    p = CAY.duong_tep(goc)
    truoc = p.read_bytes()
    assert CAY.main(["--kiem", "--goc", str(goc)]) == 0
    assert CAY.main(["--ghi", "--goc", str(goc)]) == 0 and lam_moi == [goc], "nội dung y hệt ⇒ không làm mới vault"
    monkeypatch.setattr(CAY, "chup", lambda tv, hn, es=None: {"phien_ban": CAY.PHIEN_BAN, "do_luc": "x", "do_duoc": False,
                                                              "ly_do": "tệp vắng"})
    assert CAY.main(["--ghi", "--goc", str(goc)]) == 2
    assert p.read_bytes() == truoc, "không đọc được ≠ đã hết: GIỮ ảnh chụp tốt lần trước"
    assert CAY.main(["--goc", str(goc)]) == 2 and p.read_bytes() == truoc, "mặc định chạy khô"


def test_phong_nen_mot_tien_trinh_va_khoa_ngoai_onedrive(tmp_path, monkeypatch):
    monkeypatch.setattr(CAY, "TEP_KHOA", tmp_path / "khoa" / "cay.khoa")
    assert "OneDrive" not in str(Path.home() / ".cache")
    lenh = []
    assert CAY.phong_nen(tmp_path / "goc", spawner=lenh.append) is True
    assert lenh[0][-4:] == ["--ghi", "--trong-nen", "--goc", str(tmp_path / "goc")]
    assert CAY.phong_nen(tmp_path / "goc", spawner=lenh.append) is False and len(lenh) == 1, "khoá còn hạn ⇒ không phóng chồng"


def test_lam_moi_vault_khong_chay_duoi_pytest(monkeypatch, tmp_path):
    def cam(*a, **k):
        raise AssertionError("không được gọi tiến trình con dưới pytest")
    monkeypatch.setattr(CAY.subprocess, "run", cam)
    CAY.lam_moi_vault(tmp_path)


def test_tu_sua_chua_co_muc_chup_cay_chuyen_khoa():
    TS = _nap("_ts_ck1205", "tu_sua_chua.py")
    muc = [v for v in TS.VIEC_MAY if "cây chuyên khoa EndNote" in v[0]]
    assert len(muc) == 1 and muc[0][1][1:] == ["tools/cay_chuyen_khoa_endnote.py", "--kiem"]
    assert muc[0][2][1:] == ["tools/cay_chuyen_khoa_endnote.py", "--phong-nen"] and muc[0][3] is False


# ───────────────────────────── mô hình ─────────────────────────────
def M(slug, idx, pmid, dec, grade, tieu_de=None):
    return KT.MucVao(slug=slug, idx=idx, tieu_de=tieu_de or "Mục %s#%d" % (slug, idx), dec=dec, grade=grade,
                     khoa=("PMID", pmid) if pmid else None,
                     pico=(("P", "người lớn"), ("I", "thuốc"), ("C", "giả dược"), ("O", "tử vong")))


def CD(slug, muc):
    return KT.ChuDeVao(slug=slug, cau_hoi="Câu hỏi %s" % slug, nhom="Riêng lẻ", muc=tuple(muc))


CHU_DE = [
    CD("SuyTim_20261201", [M("SuyTim_20261201", 1, "111", "apply", "high"),        # ✅ rõ
                           M("SuyTim_20261201", 2, "222", "notyet", "low"),        # ⛔ chưa đủ
                           M("SuyTim_20261201", 3, "555", "consider", "low")]),    # ⚖ bất định — nguồn KHÔNG ở nhóm «EBM · cũ»
    CD("CKD_20261201", [M("CKD_20261201", 1, "333", "apply", "high"),
                        M("CKD_20261201", 2, "666", "apply", "vlow")]),            # 🟡 áp dụng trên chứng cứ yếu
]
K2S = {"EBM_SuyTim": "SuyTim_20261201", "EBM_CKD": "CKD_20261201"}


def _cay():
    return {"phien_ban": 1, "do_luc": "2026-12-05", "do_duoc": True, "ly_do": "", "dau_van": "v",
            "chuyen_khoa": [{"uuid": "S1", "ten": "Tim mạch", "nhom": ["U1", "U2"]},
                            {"uuid": "S2", "ten": "Thận", "nhom": ["U3", "U-LAC"]},
                            {"uuid": "S3", "ten": "Bộ rỗng", "nhom": []}],
            "nhom": [{"group_id": 1, "uuid": "U1", "ten": "Suy tim", "rec": [1, 2, 3]},
                     {"group_id": 2, "uuid": "U2", "ten": "Rung nhĩ", "rec": [2, 3, 4, 5]},
                     {"group_id": 3, "uuid": "U3", "ten": "CKD", "rec": [2, 3, 6, 7]},
                     {"group_id": 4, "uuid": "U4", "ten": "EBM · Suy tim cũ", "rec": [1, 2, 8]},
                     {"group_id": 5, "uuid": "U5", "ten": "Trống ngoài bộ", "rec": []},
                     {"group_id": 6, "uuid": "U6", "ten": "Một bài lẻ", "rec": [9]}],
            "ban_ghi": {"1": ["111", "", "2020", False], "2": ["222", "", "2021", False], "3": ["333", "", "2022", False],
                        "4": ["444", "10.1/x", "2023", False], "5": ["", "10.1/y", "2019", False],
                        "6": ["666", "", "2024", False], "7": ["777", "", "2018", True], "8": ["888", "", "2025", False],
                        "9": ["999", "", "2020", False]}}


def _phieu():
    return CK.kiem_phieu({"thang": "2026-12", "thu_muc": [
        {"group_id": 1, "nhom": "a", "ly_do": ["có guideline mới hơn"], "khoa": ["EBM_SuyTim"]},
        {"group_id": 3, "nhom": "d", "khoa": ["EBM_CKD"], "khong_do": []},
        {"group_id": 4, "nhom": "c", "phu_loai": "ebm_cu", "ghi_chu": "nhóm của bản dashboard CŨ"},
        {"group_id": 6, "nhom": "c", "phu_loai": "noi_dung_that", "ghi_chu": "nội dung thật"}]})


def _mh(cay=None, phieu="mac_dinh"):
    kts = KT.gom_khoang_trong(CHU_DE, {}, None)
    return CK.dung_mo_hinh(cay or _cay(), _phieu() if phieu == "mac_dinh" else phieu, CHU_DE, kts, K2S, KT), kts


def _nhom(mh, gid):
    return next(x for x in mh["nhom"] if x["group_id"] == gid)


def test_noi_nhom_chu_de_gan_va_qua_nguon_chung():
    mh, _ = _mh()
    assert _nhom(mh, 1)["lien"] == {"SuyTim_20261201": ("gắn", 2)}, "chung 1 nguồn (333) với CKD là ngẫu nhiên — dưới ngưỡng"
    assert _nhom(mh, 4)["lien"] == {"SuyTim_20261201": ("chung", 2)}
    assert _nhom(mh, 3)["lien"] == {"CKD_20261201": ("gắn", 2)}
    assert _nhom(mh, 3)["rec"] == [2, 3, 6], "bản ghi trong thùng rác không tính"


def test_van_de_con_qua_nguon_chung_chi_lay_muc_co_nguon_trong_nhom():
    """Đo 05/12: chủ đề «qua nguồn chung» kéo về MỌI khoảng trống ⇒ 3.992 liên kết; luật chặt còn 1.098."""
    mh, _ = _mh()
    nguon_kt = lambda x: sorted(g.chinh.khoa[1] for g in x["kts"])  # noqa: E731
    assert nguon_kt(_nhom(mh, 1)) == ["222", "555"], "gắn ⇒ mọi khoảng trống của chủ đề"
    assert nguon_kt(_nhom(mh, 4)) == ["222"], "qua nguồn chung ⇒ chỉ vấn đề con có NGUỒN nằm trong nhóm (555 thì không)"
    assert [m.khoa[1] for m in _nhom(mh, 4)["ro"]] == ["111"]
    assert nguon_kt(_nhom(mh, 3)) == ["222", "666"], "gắn CKD + mục SuyTim có nguồn 222 nằm trong nhóm"
    assert [m.khoa[1] for m in _nhom(mh, 3)["ro"]] == ["333"]
    assert sorted(m.khoa[1] for m in _nhom(mh, 1)["ro"]) == ["111", "333"]
    assert nguon_kt(_nhom(mh, 2)) == ["222"] and _nhom(mh, 2)["lien"] == {}
    assert CK._co_noi(_nhom(mh, 2)) is True, "vấn đề con nối qua nguồn riêng lẻ ⇒ không phải «chưa nối»"
    assert CK._co_noi(_nhom(mh, 6)) is False


def test_chua_xep_va_goi_y_chuyen_khoa_theo_ban_ghi_chung():
    mh, _ = _mh()
    ten = [c["ten"] for c in mh["chuyen_khoa"]]
    assert ten == ["Tim mạch", "Thận", "Bộ rỗng", CK.CHUA_XEP]
    con = mh["chuyen_khoa"][-1]
    assert [x["group_id"] for x in con["nhom"]] == [4, 6], "xếp theo tên (không phân biệt hoa thường)"
    assert 5 not in [x["group_id"] for x in con["nhom"]], "nhóm 0 bài không vào «chưa xếp»"
    assert mh["chuyen_khoa"][1]["uuid_lac"] == 1
    assert mh["goi_y"] == {4: ("Tim mạch", 2)}, "2/3 bài chung với Tim mạch ⇒ gợi ý; nhóm một bài lẻ ⇒ không"
    assert [x["group_id"] for x in mh["chuyen_khoa"][0]["goi_y"]] == [4] and con["goi_y"] == []


def test_goi_y_can_du_ty_le_va_so_bai():
    cay = _cay()
    cay["nhom"][3]["rec"] = [1, 2, 8, 10, 11, 12, 13, 14, 15]          # 2/9 bài chung < 25 %
    for r in range(10, 16):
        cay["ban_ghi"][str(r)] = ["9%d" % r, "", "2024", False]
    mh, _ = _mh(cay)
    assert mh["goi_y"] == {}


def test_giao_thoa_chi_giua_hai_chuyen_khoa_khac_nhau_da_xep():
    mh, _ = _mh()
    cap = sorted(tuple(sorted((a["group_id"], b["group_id"]))) + (n,) for a, b, n in mh["giao"])
    assert cap == [(1, 3, 2), (2, 3, 2)], "cùng chuyên khoa (1–2) và nhóm chưa xếp (4) không là giao thoa"
    assert mh["canh"] == [], "2 bản ghi chung giữa hai chuyên khoa < ngưỡng cạnh"


def test_trang_thai_phieu_va_phan_loai_phu_c():
    mh, _ = _mh()
    assert _nhom(mh, 1)["trang_thai"] == CK.PHIEU["a"]
    assert _nhom(mh, 3)["trang_thai"] == CK.PHIEU["d"]
    assert _nhom(mh, 4)["trang_thai"] == CK.PHIEU_C["ebm_cu"], "nhóm «EBM · …» cũ không phải «chưa tổng hợp»"
    assert _nhom(mh, 6)["trang_thai"] == CK.PHIEU_C["noi_dung_that"]
    # 25/12/2026: phiếu có mà thiếu dòng của một thư mục nghĩa là thư mục tạo sau lần rà, không phải «chưa được rà soát định kỳ»
    assert _nhom(mh, 2)["trang_thai"] == CK.PHIEU_MOI and _nhom(mh, 5)["trang_thai"] == CK.PHIEU_TRONG
    khong_phieu, _ = _mh(phieu=None)
    assert _nhom(khong_phieu, 2)["trang_thai"] == CK.PHIEU_VANG, "không đọc được phiếu thì không được nói là «thư mục mới»"
    trang, _ = _mh(phieu=CK.kiem_phieu({"thang": "2026-12", "thu_muc": []}))
    assert _nhom(trang, 2)["trang_thai"] == CK.PHIEU_VANG, "phiếu lập lúc không đọc được thư viện: không thư mục nào có mã ⇒ không đo được"
    assert CK._lop_nhom(_nhom(mh, 4)) != "ck_chua" and CK._lop_nhom(_nhom(mh, 6)) == "ck_chua"
    assert CK._lop_nhom(_nhom(mh, 1)) == "ck_noi_tiep"
    mh2, _ = _mh(phieu=CK.kiem_phieu({"thu_muc": [{"group_id": 3, "nhom": "d", "khong_do": ["số bài"]}]}))
    assert _nhom(mh2, 3)["trang_thai"] == CK.PHIEU_CHUA_DO, "d nhưng còn trục chưa đo ⇒ ⚪, không ✅"


def _phieu_d(khong_do, cho_quet):
    return CK.kiem_phieu({"thang": "2026-12", "sinh_luc": "2026-12-25T07:03", "thu_muc": [
        {"group_id": 3, "nhom": "d", "khoa": ["EBM_CKD"], "khong_do": khong_do, "cho_quet": cho_quet}]})


def test_ban_vua_dung_cho_luot_quet_thi_noi_dung_ten_va_neu_ngay():
    """Đo 25/12/2026: 76 lý do «chưa đo được» đều là bản tổng hợp dựng 22–24/12 mà chưa có lượt quét nào sau ngày đó."""
    cq = [{"watchlist": "CKD (KDIGO)", "ngay_ban": "2026-12-24"}]
    mh, _ = _mh(phieu=_phieu_d(["ứng viên của «CKD (KDIGO)»"], cq))
    assert _nhom(mh, 3)["trang_thai"] == CK.PHIEU_CHO_QUET
    chu = "\n".join(CK.muc_nhom(_nhom(mh, 3), mh, KT))
    assert "Chủ đề giám sát «CKD (KDIGO)»: bản tổng hợp ngày 24/12/2026, chưa có lượt quét nào sau ngày đó" in chu
    assert "Lần rà soát định kỳ gần nhất: 25/12/2026" in chu and "ứng viên của" not in chu
    con_khac, _ = _mh(phieu=_phieu_d(["ứng viên của «CKD (KDIGO)»", "dashboard của khoá X vắng"], cq))
    assert _nhom(con_khac, 3)["trang_thai"] == CK.PHIEU_CHUA_DO, "còn lý do khác ngoài chờ quét ⇒ vẫn ⚪"
    assert "dashboard của khoá X vắng" in "\n".join(CK.muc_nhom(_nhom(con_khac, 3), con_khac, KT))


def test_thu_muc_lam_viec_va_thu_muc_loi():
    cay = _cay()
    cay["nhom"][1]["ten"] = "_Chờ xếp"
    cay["nhom"][5]["loi"] = "không đo được thành viên"
    mh, _ = _mh(cay=cay, phieu=_phieu_d([], []))
    assert _nhom(mh, 2)["trang_thai"] == CK.PHIEU_VIEC and _nhom(mh, 6)["trang_thai"] == CK.PHIEU_VANG
    assert "Chưa được rà soát định kỳ" not in Path(CK.__file__).read_text(encoding="utf-8").split("PHIEU_VANG = ")[1]


def test_kiem_phieu_sai_khuon():
    assert CK.kiem_phieu(None) is None and CK.kiem_phieu({"thu_muc": "x"}) is None
    assert CK.kiem_phieu({"thu_muc": [{"group_id": "1"}, 5]})["nhom"] == {}
    assert CK.van_tay_phieu(None) == "" and CK.van_tay_phieu(_phieu()) == CK.van_tay_phieu(_phieu())


# ───────────────────────────── trang ─────────────────────────────
_NHAN_CAM = re.compile(r'["`\\|<>\[\]{};#]|%%')


def kiem_mermaid(khoi: str) -> None:
    """Cú pháp Mermaid mức dòng cho các dạng lớp này sinh: nút, `-->`, `-.->`, `-.->|nhãn|`, `---|nhãn|`, class/classDef."""
    dong = khoi.split("\n")
    assert dong[0] == CK.MM_CHI_THI and dong[1] == "flowchart LR"
    nut, lop_dung, lop_def = set(), set(), set()
    for d in dong[2:]:
        m = re.match(r'^  ([A-Za-z0-9_]+)\["(.*)"\]$', d)
        if m:
            nut.add(m.group(1))
            assert not _NHAN_CAM.search(m.group(2)), "nhãn còn ký tự cú pháp: %r" % d
            continue
        m = re.match(r"^  ([A-Za-z0-9_]+) (-->|-\.->|-\.->\|[^|\"]+\||---\|[^|\"]+\|) ([A-Za-z0-9_]+)$", d)
        if m:
            assert m.group(1) in nut and m.group(3) in nut, "cạnh trỏ tới nút chưa định nghĩa: %r" % d
            continue
        m = re.match(r"^  class ([A-Za-z0-9_,]+) ([a-z_]+)$", d)
        if m:
            lop_dung.add(m.group(2))
            assert all(i in nut for i in m.group(1).split(",")), d
            continue
        m = re.match(r"^  classDef ([a-z_]+) .+$", d)
        assert m, "dòng Mermaid lạ: %r" % d
        lop_def.add(m.group(1))
    assert lop_dung <= lop_def


def _khoi(van: str) -> list[str]:
    return re.findall(r"```mermaid\n(.*?)\n```", van, re.S)


def _trang(cay=None, phieu="mac_dinh"):
    kts = KT.gom_khoang_trong(CHU_DE, {}, None)
    return CK.cac_trang(cay if cay is not None else _cay(), _phieu() if phieu == "mac_dinh" else phieu, CHU_DE, kts, K2S, KT)


CHUA_NOI = "## 3. Vấn đề chưa có tổng hợp chứng cứ"


def test_cac_trang_du_va_moi_so_do_hop_cu_phap():
    tr = _trang()
    assert set(tr) == {"%s.md" % CK.TEN_TRANG} | {"%s/%s.md" % (CK.THU_MUC_CON, CK.ten_trang_ck(t))
                                                  for t in ("Tim mạch", "Thận", "Bộ rỗng", CK.CHUA_XEP)}
    for _rel, (_loai, _ten, than) in tr.items():
        for k in _khoi("\n".join(than)):
            kiem_mermaid(k)
    tong = "\n".join(tr["%s.md" % CK.TEN_TRANG][2])
    assert "[[Chuyên khoa · Tim mạch\\|Tim mạch]]" in tong and CHUA_NOI in tong
    assert "Một bài lẻ" in tong.split(CHUA_NOI)[1].split("##")[0]
    assert "Rung nhĩ" not in tong.split(CHUA_NOI)[1].split("##")[0]
    assert "-.->|gợi ý 1 nhóm|" in tong and "## 4. Giao thoa liên chuyên khoa" in tong


def test_de_tai_cua_nhom_khop_nguyen_ma_khong_doan_theo_noi_dung():
    dt_ = {"hai-long-benh-nhan-C1a-BVQY175": "hai-long-benh-nhan-C1a-BVQY175", "btm-dtd2-ngoai-tru-BVQY175": "btm-dtd2-ngoai-tru-BVQY175"}
    f = CK.de_tai_cua_nhom
    assert f("NC · hai-long-benh-nhan-C1a-BVQY175", dt_) == [("hai-long-benh-nhan-C1a-BVQY175",) * 2]
    assert f("NC · hai-long-benh-nhan-C1a-BVQY175 · TLTK đã thay", dt_) == [("hai-long-benh-nhan-C1a-BVQY175",) * 2]
    assert f("NC · Chăm sóc thận ĐTĐ típ 2 ngoại trú BVQY175 (btm-dtd2-ngoai-tru-BVQY175)", dt_)[0][0] == "btm-dtd2-ngoai-tru-BVQY175"
    # đo thật 05/12: nhóm 11 cùng chủ đề hài lòng nhưng KHÔNG mang mã ⇒ không đoán
    assert f("Đánh giá sự hài lòng tại khoa khám bệnh", dt_) == []
    # mã là một phần của mã dài hơn / có hậu tố ⇒ không khớp
    assert f("NC · hai-long-benh-nhan-C1a-BVQY175-v2", dt_) == [] and f("xhai-long-benh-nhan-C1a-BVQY175", dt_) == []
    assert f("NC · hai-long-benh-nhan-C1a-BVQY175", None) == [] and f("", dt_) == []


def test_nhom_de_tai_noi_ve_trang_de_tai_khong_vao_chua_noi():
    cay = _cay()
    cay["nhom"].append({"group_id": 7, "uuid": "U7", "ten": "NC · DT-01 · TLTK", "rec": [9]})
    kts = KT.gom_khoang_trong(CHU_DE, {}, None)
    mh = CK.dung_mo_hinh(cay, _phieu(), CHU_DE, kts, K2S, KT, de_tai={"DT-01": "DT-01"})
    x = _nhom(mh, 7)
    assert x["de_tai"] == [("DT-01", "DT-01")] and x["lien"] == {} and not x["kts"] and CK._co_noi(x) is True
    assert CK._lien_txt(x) == "đề tài [[DT-01]]"
    assert any("[[DT-01]]" in v and "KHÔNG cần dashboard riêng" in v for v in CK._viec_tiep(x, mh, KT))
    assert not any("Chưa có tổng hợp chứng cứ nào" in v for v in CK._viec_tiep(x, mh, KT))
    tr = CK.cac_trang(cay, _phieu(), CHU_DE, kts, K2S, KT, de_tai={"DT-01": "DT-01"})
    tong = "\n".join(tr["%s.md" % CK.TEN_TRANG][2])
    chua = tong.split(CHUA_NOI)[1].split("##")[0]
    assert "NC · DT-01" not in chua and "Một bài lẻ" in chua
    for _rel, (_loai, _ten, than) in tr.items():
        for k in _khoi("\n".join(than)):
            kiem_mermaid(k)
    # không truyền de_tai ⇒ hành vi cũ (nhóm vẫn «chưa nối»)
    tr0 = CK.cac_trang(cay, _phieu(), CHU_DE, kts, K2S, KT)
    assert "NC · DT-01" in "\n".join(tr0["%s.md" % CK.TEN_TRANG][2]).split(CHUA_NOI)[1].split("##")[0]
    # nhóm đề tài CÓ chủ đề: liên kết đề tài nối sau chủ đề
    y = dict(_nhom(mh, 1), de_tai=[("DT-01", "DT-01")])
    assert CK._lien_txt(y) == "[[SuyTim_20261201]] (tổng hợp chính); đề tài [[DT-01]]"


def test_exporter_truyen_de_tai_sang_ban_do_chuyen_khoa():
    """Dòng THI HÀNH (AST, không khớp chuỗi cả tệp): `dung_ban_sao` gọi `tep_chuyen_khoa(..., de_tai=ten_dt)`; `tep_chuyen_khoa`
    chuyển tiếp `de_tai` vào `CK.cac_trang`."""
    import ast
    cay_x = ast.parse((REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8"))
    ham = {n.name: n for n in ast.walk(cay_x) if isinstance(n, ast.FunctionDef)}
    goi = [c for c in ast.walk(ham["dung_ban_sao"]) if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "tep_chuyen_khoa"]
    assert goi and all(any(k.arg == "de_tai" and getattr(k.value, "id", "") == "ten_dt" for k in c.keywords) for c in goi)
    cay = _cay()
    cay["nhom"].append({"group_id": 7, "uuid": "U7", "ten": "NC · DT-01", "rec": [9]})
    kt = {"chu_de": CHU_DE, "kts": KT.gom_khoang_trong(CHU_DE, {}, None)}
    ra = X.tep_chuyen_khoa(cay, _phieu(), kt, K2S, de_tai={"DT-01": "DT-01"})
    assert any("đề tài [[DT-01]]" in v for v in ra.values())


def test_trang_chuyen_khoa_co_goi_y_khoang_trong_va_ap_dung():
    tr = _trang()
    tm = "\n".join(tr["%s/%s.md" % (CK.THU_MUC_CON, CK.ten_trang_ck("Tim mạch"))][2])
    assert "## 6. Vấn đề gợi ý thuộc chuyên khoa này" in tm and "«EBM · Suy tim cũ»" in tm and "Tim mạch (2/3 bài)" in tm
    assert "### 6.1 Suy tim cũ" in tm, "tên hiển thị bỏ tiền tố «EBM · » của nhóm hệ; ô «Nhóm trong EndNote» giữ nguyên tên"
    assert "ck -.->|gợi ý| y0" in tm
    assert "## 3. Câu hỏi lâm sàng chưa có lời giải chắc chắn" in tm and "## 2. Việc nên làm, chứng cứ đủ chắc" in tm
    assert "**2 câu hỏi lâm sàng chưa có lời giải chắc chắn** (1 cân nhắc cho từng người bệnh, 1 chưa nên đổi cách làm hiện nay)" in tm, \
        "câu hỏi nối tới hai vấn đề chỉ đếm một lần: các tình trạng cộng lại đúng bằng tổng"
    assert "**Việc nên làm:**" not in tm and "\n- **Việc còn phải làm cho hồ sơ:**" in tm, "«việc nên làm» chỉ dùng cho khuyến cáo lâm sàng, không cho việc của hồ sơ"
    assert "[[%s]]" % KT.TEN_TRANG_DE_XUAT in tm and "Có chứng cứ mới hơn — cần bản cập nhật" in tm
    assert "Nhóm của bản tổng hợp cũ\n    - nhóm của bản dashboard CŨ" in tm, "lý do của đợt rà soát chép nguyên văn"
    assert "phiếu tháng" not in tm.split("## 7. Phương pháp")[0].lower(), "không dùng thuật ngữ vận hành ngoài mục phương pháp"
    rong = "\n".join(tr["%s/%s.md" % (CK.THU_MUC_CON, CK.ten_trang_ck("Bộ rỗng"))][2])
    assert "chưa có nhóm nào" in rong
    con = "\n".join(tr["%s/%s.md" % (CK.THU_MUC_CON, CK.ten_trang_ck(CK.CHUA_XEP))][2])
    assert "<br>*Gợi ý: Tim mạch (2/3 bài)* |" in con and "kéo nhóm vào" not in con.split("## 5. Chi tiết từng vấn đề")[1].split("### 5.2 Một bài lẻ")[0]
    assert "chi tiết ở [[Chuyên khoa · Tim mạch#^vd-3|chuyên khoa Tim mạch, mục 6]]" in con, "nhóm có gợi ý: một dòng trỏ thẳng tới khối"
    assert "Suy tim cũ · 3 bài · 1 việc nên làm · 1 câu hỏi chưa chắc ^vd-3" not in tm and re.search(r"(?m)^Vấn đề này chưa có bản tổng hợp riêng; .* \^vd-3$", tm), \
        "neo khối đích có thật ở trang được trỏ tới"
    assert "kéo nhóm vào" in tm, "chi tiết + việc tiếp theo nằm ở trang chuyên khoa được gợi ý"
    assert KT.cum_tu_cam("\n".join("\n".join(v[2]) for v in tr.values())) == []


def test_tat_dinh_khi_xao_dau_vao_va_khong_in_gio():
    goc = _trang()
    cay = _cay()
    rd = random.Random(7)
    rd.shuffle(cay["nhom"])
    for n in cay["nhom"]:
        rd.shuffle(n["rec"])
    cay["ban_ghi"] = dict(sorted(cay["ban_ghi"].items(), key=lambda kv: rd.random()))
    assert _trang(cay) == goc
    van = json.dumps(goc, ensure_ascii=False)
    assert not re.search(r"\d{1,2}:\d{2}", van), "KN-11: không in giờ chạy"


def test_khong_do_duoc_la_trang_chua_do_khong_phai_rong():
    for cay in (None, {"do_duoc": False, "ly_do": "tệp thư viện .enl vắng"}):
        tr = CK.cac_trang(cay, None, CHU_DE, [], K2S, KT)
        assert list(tr) == ["%s.md" % CK.TEN_TRANG]
        van = "\n".join(tr["%s.md" % CK.TEN_TRANG][2])
        assert "CHƯA ĐO ĐƯỢC" in van and "KHÔNG có nghĩa" in van
    van = "\n".join(_trang(phieu=None)["%s.md" % CK.TEN_TRANG][2])
    assert "Chưa đọc được đợt rà soát định kỳ thư viện EndNote" in van


def test_bo_nhom_trung_ten_khong_ghi_de_trang_nhau():
    cay = _cay()
    cay["chuyen_khoa"].append({"uuid": "S4", "ten": "Tim mạch", "nhom": ["U6"]})
    cay["chuyen_khoa"].append({"uuid": "S5", "ten": CK.CHUA_XEP, "nhom": []})
    tr = _trang(cay)
    ten = sorted(r for r in tr if r.startswith(CK.THU_MUC_CON + "/"))
    assert len(ten) == 6 and len(set(ten)) == 6, "mỗi bộ nhóm một trang, không mất trang nào"
    assert "%s/%s (2).md" % (CK.THU_MUC_CON, CK.ten_trang_ck("Tim mạch")) in tr
    tong = "\n".join(tr["%s.md" % CK.TEN_TRANG][2])
    assert "[[%s (2)\\|Tim mạch (2)]]" % CK.ten_trang_ck("Tim mạch") in tong, "hai bộ nhóm cùng tên: chữ hiển thị phân biệt"


def test_ten_nhom_co_ky_tu_cu_phap_van_ra_mermaid_hop_le():
    """Tên nhóm/bộ nhóm do bác sĩ đặt tự do: nháy, gạch đứng, ngoặc, chấm phẩy, # không được làm vỡ sơ đồ."""
    cay = _cay()
    cay["nhom"][0]["ten"] = 'Suy "tim" | [HF] {EF} ; #1 <x> `y` %%z'
    cay["chuyen_khoa"][0]["ten"] = 'Tim | mạch [A]'
    tr = _trang(cay)
    so = 0
    for _rel, (_loai, _ten, than) in tr.items():
        for k in _khoi("\n".join(than)):
            kiem_mermaid(k)
            so += 1
    assert so == len(tr) - 1, "mọi trang có nhóm đều có sơ đồ (trừ bộ rỗng)"


def test_ten_tep_an_toan():
    assert CK.ten_tep_an_toan('A/B: "c"?|#^[x]') == "A B c x"
    assert CK.ten_tep_an_toan("") == "không tên" and len(CK.ten_tep_an_toan("x" * 300)) == 120


# ───────────────────────────── nối vào xuat_obsidian ─────────────────────────────
def _muc_dash(pmid, title, dec, grade):
    return {"id": "X", "title": title, "source": "Nguồn", "org": "Tổ chức", "dateVersion": "2024", "design": "RCT",
            "population": "Người lớn", "gradeSource": "GRADE", "gradeLevel": grade, "decision": dec, "action": "Hành động",
            "references": ["TL"], "pmid": pmid, "pico": {"P": "người lớn", "I": "thuốc X", "C": "giả dược", "O": "tử vong"}}


def _dash(items):
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": "Điều trị A?", "updated": "2026-10-20"},
            "summary": {"conclusion": "K", "doNow": ["A"], "dontDo": ["B"], "redFlags": ["C"]}, "items": items,
            "etd": {"certainty": "Thấp"}}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


@pytest.fixture
def goc_vault(tmp_path, monkeypatch):
    if X.CK is None:
        pytest.skip("lớp chuyên khoa không nạp được")
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A_20261201.html").write_text(_dash([
        _muc_dash("111", "Thuốc X giảm tử vong", "apply", "high"),
        _muc_dash("222", "Thuốc Y — chưa đủ chứng cứ", "notyet", "low")]), encoding="utf-8")
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    return goc, vault


def _ghi_cay(goc, them_nhom=False):
    cay = {"phien_ban": CAY.PHIEN_BAN, "do_luc": "2026-12-05", "do_duoc": True, "ly_do": "", "dau_van": "v",
           "chuyen_khoa": [{"uuid": "S1", "ten": "Tim mạch", "nhom": ["U1"]}],
           "nhom": [{"group_id": 1, "uuid": "U1", "ten": "Điều trị A", "rec": [1, 2]}],
           "ban_ghi": {"1": ["111", "", "2024", False], "2": ["222", "", "2023", False]}}
    if them_nhom:
        cay["nhom"].append({"group_id": 2, "uuid": "U2", "ten": "Nhóm mới", "rec": [1]})
    CAY.ghi_tep(goc, cay)
    d = goc / "EBM-Dashboards" / "derivatives"
    d.mkdir(parents=True, exist_ok=True)
    (d / "CAP-NHAT-THANG-THU-MUC_2026-12.json").write_text(json.dumps({"thang": "2026-12", "thu_muc": [
        {"group_id": 1, "nhom": "d", "khoa": ["EBM_A"], "khong_do": []}]}), encoding="utf-8")


def _chay(goc, vault):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    a.ap_dung, a.im = True, True
    return X.chay(a, BAY_GIO, lambda duong, g: {"ma": 0, "loi": [], "ly_do": ""})


def test_xuat_obsidian_khong_anh_chup_thi_lop_tat(goc_vault):
    goc, vault = goc_vault
    assert _chay(goc, vault) == 0
    assert not (vault / X.DUONG_CHUYEN_KHOA).exists()
    assert "%s]" % CK.TEN_TRANG not in (vault / X.TEN_TRANG_DAU).read_text(encoding="utf-8")   # «X]» bắt cả [[X]] lẫn [X](…)
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")


def test_xuat_obsidian_sinh_ban_do_chuyen_khoa_va_chay_lai_khong_doi(goc_vault):
    goc, vault = goc_vault
    _ghi_cay(goc)
    assert _chay(goc, vault) == 0
    tong = (vault / X.DUONG_CHUYEN_KHOA).read_text(encoding="utf-8")
    trang_tm = vault / X.THU_MUC_CHI_MUC / CK.THU_MUC_CON / ("%s.md" % CK.ten_trang_ck("Tim mạch"))
    tm = trang_tm.read_text(encoding="utf-8")
    assert 'loai: "ban-do-chuyen-khoa"' in tong and 'loai: "chuyen-khoa-endnote"' in tm and 'chuyen_khoa: "Tim mạch"' in tm
    assert re.search(r"\[\[A_20261201\|[^\]\\]+\]\] \(tổng hợp chính\)", tm), \
        "khoá phiếu tháng EBM_A → slug bản hiện hành; liên kết mang tên đọc được, và ngoài bảng thì «|» không thoát (thoát là gãy liên kết)"
    assert "Thuốc Y — chưa đủ chứng cứ" in tm and "Thuốc X giảm tử vong" in tm
    assert X.lien_trang_dau(CK.TEN_TRANG, X.DUONG_CHUYEN_KHOA) in (vault / X.TEN_TRANG_DAU).read_text(encoding="utf-8")
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    truoc = {p: p.read_bytes() for p in (vault / X.DUONG_CHUYEN_KHOA, trang_tm)}
    assert _chay(goc, vault) == 0
    assert {p: p.read_bytes() for p in truoc} == truoc, "KN-11: chạy lại không đổi tệp"


def test_cay_doi_hoac_mat_thi_vault_cu_va_trang_bi_go(goc_vault):
    goc, vault = goc_vault
    _ghi_cay(goc)
    assert _chay(goc, vault) == 0
    _ghi_cay(goc, them_nhom=True)
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu is True and "chuyên khoa" in vi_sao
    assert _chay(goc, vault) == 0 and X.da_cu(vault, goc, BAY_GIO) == (False, "")
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    mf["tep"] = {k: v for k, v in mf["tep"].items() if k != X.DUONG_CHUYEN_KHOA}
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu is True and "chưa có" in vi_sao
    assert _chay(goc, vault) == 0
    CAY.duong_tep(goc).unlink()
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu is True and "chuyên khoa" in vi_sao
    assert _chay(goc, vault) == 0
    assert not (vault / X.DUONG_CHUYEN_KHOA).exists(), "ảnh chụp mất ⇒ lớp tắt, trang sinh tự động được gỡ"
