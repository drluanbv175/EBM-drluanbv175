"""Chốt 18/12/2026 — Claude Duet ĐỌC và GHI Obsidian + EndNote qua đúng cổng của hệ.

Yêu cầu của bác sĩ (18/12/2026): «giải quyết vấn đề Claude Duet có quyền ghi và đọc Obsidian và Endnote». Đường GHI:
  `tools/soan_goi_duet.py` (đám mây soạn + kiểm trước gói bằng CHÍNH hàm kiểm của bên nhận) → hòm thư OneDrive →
  `Ap Hop Thu Claude Duet.command` (bác sĩ bấm; chạy khô rồi chờ gõ CO) → `nhan_hop_thu_duet.py` (vault một lần) →
  `nap_endnote_chu_de.py --hop-thu` (EndNote qua khoá ghi, nhóm «Duet · <chủ đề>»).

Dữ liệu GIẢ — không mạng, không vault thật, không EndNote thật.
Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_duet_doc_ghi_20261218.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import io
import json
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


S = _nap("soan_goi_duet_t", "soan_goi_duet.py")
H = S.H
N = _nap("nap_endnote_chu_de_hop_thu_t", "nap_endnote_chu_de.py")
LUC = dt.datetime(2026, 12, 18, 9, 30, tzinfo=S.GIO_VN)
NUT = REPO / "Ap Hop Thu Claude Duet.command"


def NC():
    so_kt = {"muc": {"KT-aaaaaaaaaa": {"slug": "A_20261201", "chu_de": "A"}}}
    return H.ngu_canh(so_kt, {"A_20261201", "B_20261201"}, {"Vấn đề A": "A_20261201"})


def GOI(chu_de="A_20261201", **k):
    tham = dict(ma_van_de=["Vấn đề A"], pmid=["111", "222"], ghi_chu="gợi ý từ buổi đọc báo", bay_gio=LUC)
    tham.update(k)
    return S.dung_goi(chu_de, **tham)


def pm_that(ids):
    return {p: {"co": True, "doi": None} for p in ids}


def pm_gia(ids):
    return {p: {"co": False, "doi": None} for p in ids}


# ───────────────────────────── ① dựng gói ─────────────────────────────
def test_goi_dung_schema_dong_va_khuon_ma():
    g = GOI()
    assert tuple(g) == H.TRUONG_GOI
    assert g["schema"] == H.SCHEMA and g["nguon"] == "Claude Duet"
    assert H.R_MA_GOI.match(g["ma_goi"]) and g["ma_goi"].startswith("DUET-20261218-")
    assert g["tao_luc"] == "2026-12-18T09:30+07:00"


def test_ma_goi_theo_noi_dung_cung_noi_dung_cung_ma():
    a, b = GOI(), GOI(bay_gio=LUC + dt.timedelta(minutes=5))
    assert a["ma_goi"] == b["ma_goi"]                      # giờ khác, nội dung y hệt ⇒ cùng mã (bên nhận coi là trùng)
    assert GOI(pmid=["111"])["ma_goi"] != a["ma_goi"]       # nội dung khác ⇒ mã khác
    assert a["ma_goi"].endswith(H.bam_goi(a)[:8])


def test_goi_ten_tep_khong_chua_chu_tu_do(tmp_path):
    rc = S.main(["--chu-de", "A_20261201", "--ma-van-de", "Vấn đề A", "--pmid", "111", "--ra", str(tmp_path)])
    assert rc == 0
    tep = list(tmp_path.iterdir())
    assert len(tep) == 1 and re.fullmatch(r"DUET-\d{8}-[0-9a-f]{8}\.json", tep[0].name)
    goi = json.loads(tep[0].read_text(encoding="utf-8"))
    assert tep[0].stem == goi["ma_goi"]


def test_thieu_dinh_danh_la_tham_so_sai():
    assert S.main(["--chu-de", "A_20261201", "--ma-van-de", "Vấn đề A"]) == 2


# ───────────────────────────── ② kiểm trước = luật bên nhận ─────────────────────────────
def test_khong_danh_muc_thi_dung_duoc_nhung_mac_se_xet_khong_xanh_gia():
    kq = S.kiem_truoc(GOI(), None)
    assert kq["ket_luan"] == "dung_duoc"
    assert any("danh mục" in x for x in kq["phan_mac_se_xet"])
    assert any("chưa xác minh" in x for x in kq["phan_mac_se_xet"])


def test_co_danh_muc_va_xac_minh_thi_du_xanh():
    kq = S.kiem_truoc(GOI(), NC(), pm_that, H.khong_mang)
    assert kq == {"ket_luan": "dung_duoc", "trang_thai": H.TT_NHAN, "ly_do": [], "phan_mac_se_xet": []}


def test_pii_bi_tu_choi_o_dam_may_khong_chep_gia_tri():
    sdt = "09" + "1234" + "5678"                               # số giả, ghép lúc chạy để repo công khai không chứa chuỗi giống SĐT
    kq = S.kiem_truoc(GOI(ghi_chu="BN gọi " + sdt), None)
    assert kq["ket_luan"] == "tu_choi"
    assert sdt not in json.dumps(kq, ensure_ascii=False)


def test_khong_nap_duoc_bo_quet_pii_thi_tu_choi(monkeypatch):
    monkeypatch.setattr(H, "QP", None)
    assert S.kiem_truoc(GOI(), None)["ket_luan"] == "tu_choi"


@pytest.mark.parametrize("sua", [dict(pmid=["12x"]), dict(ma_van_de=[], ma_khoang_trong=[]), dict(ma_khoang_trong=["KT-123"])])
def test_sai_khuon_bi_tu_choi(sua):
    assert S.kiem_truoc(GOI(**sua), None)["ket_luan"] == "tu_choi"


def test_thieu_chu_de_bi_tu_choi():
    assert S.kiem_truoc(S.dung_goi("", ma_van_de=["Vấn đề A"], pmid=["1"], bay_gio=LUC), None)["ket_luan"] == "tu_choi"


def test_pmid_gia_bi_tu_choi_khi_xac_minh():
    kq = S.kiem_truoc(GOI(), None, pm_gia, H.khong_mang)
    assert kq["ket_luan"] == "tu_choi" and "không có thật" in kq["ly_do"][0]


def test_khong_tra_duoc_thi_mac_se_xac_minh_khong_bao_da_xac_minh():
    kq = S.kiem_truoc(GOI(), None, H.khong_mang, H.khong_mang)
    assert kq["ket_luan"] == "dung_duoc" and any("chưa xác minh được" in x for x in kq["phan_mac_se_xet"])


@pytest.mark.parametrize("chu_de,van_de,ly", [("Z_20261201", ["Vấn đề A"], "không có trong vault"),
                                              ("B_20261201", ["Vấn đề A"], "thuộc chủ đề khác")])
def test_co_danh_muc_thi_xet_chu_de_va_ma_ngay(chu_de, van_de, ly):
    kq = S.kiem_truoc(S.dung_goi(chu_de, ma_van_de=van_de, pmid=["1"], bay_gio=LUC), NC())
    assert kq["ket_luan"] == "tu_choi" and any(ly in x for x in kq["ly_do"])


def test_goi_dam_may_qua_duoc_cong_ben_nhan_nguyen_van():
    g = GOI()
    k = H.kiem_goi(json.loads(json.dumps(g, ensure_ascii=False)), NC())
    assert k["trang_thai"] == H.TT_HOP_LE and k["ma_goi"] == g["ma_goi"]


def test_chu_de_tu_manifest():
    mf = {"tep": {"03 Chủ đề/A_20261201.md": "x", "04 Bằng chứng/PMID 1.md": "y"}}
    assert S.chu_de_tu_manifest(mf) == {"A_20261201"}
    assert S.chu_de_tu_manifest(None) is None and S.chu_de_tu_manifest({"tep": []}) is None


# ───────────────────────────── ③ sổ hòm thư → EndNote ─────────────────────────────
def SO(*goi_nhan, them=None):
    ket = []
    for g in goi_nhan:
        k = H.kiem_goi(g, NC())
        k["trang_thai"] = H.TT_NHAN
        ket.append(k)
    so = H.dung_so(ket, None, {"do_duoc": False}, {}, dt.date(2026, 12, 18))
    so["goi"].update(them or {})
    return so


def test_nhom_hop_thu_chi_lay_goi_da_nhan_moi_chu_de_mot_nhom():
    g1 = GOI()
    nc = NC()
    nc["van_de"]["Vấn đề B"] = "B_20261201"
    g2 = S.dung_goi("B_20261201", ma_van_de=["Vấn đề B"], pmid=["333"], doi=["10.1000/XYZ"], bay_gio=LUC)
    k2 = H.kiem_goi(g2, nc)
    k2["trang_thai"] = H.TT_NHAN
    k1 = H.kiem_goi(g1, NC())
    k1["trang_thai"] = H.TT_NHAN
    so = H.dung_so([k1, k2], None, {"do_duoc": False}, {}, dt.date(2026, 12, 18))
    so["goi"]["DUET-20261218-tuchoi01"] = {"trang_thai": H.TT_TU_CHOI, "ly_do": ["x"]}
    so["goi"]["DUET-20261218-cho00001"] = {"trang_thai": H.TT_CHO, "ly_do": ["y"],
                                         "goi": {"chu_de": "A_20261201", "trich_dan": [{"pmid": "999"}]}}
    cap = N.nhom_hop_thu(so)
    assert [gia.name for _, gia in cap] == ["HOP-THU_A_20261201.json", "HOP-THU_B_20261201.json"]
    ids = {gia.name: [(i["pmid"], i["doi"]) for i in d["items"]] for d, gia in cap}
    assert ids["HOP-THU_A_20261201.json"] == [("111", None), ("222", None)]
    assert ids["HOP-THU_B_20261201.json"] == [("333", None), (None, "10.1000/xyz")]
    assert all(d["meta"]["question"] in ("A_20261201", "B_20261201") for d, _ in cap)
    assert "999" not in json.dumps([d for d, _ in cap])                       # gói CHỜ không bao giờ vào EndNote


def test_nhom_hop_thu_gop_trich_dan_trung_giua_cac_goi():
    g1, g2 = GOI(), GOI(pmid=["222", "444"])
    cap = N.nhom_hop_thu(SO(g1, g2))
    pm = [i["pmid"] for i in cap[0][0]["items"]]
    assert sorted(pm) == ["111", "222", "444"] and len(pm) == 3          # «222» ở hai gói ⇒ một bản ghi (thứ tự theo mã gói)


def test_khoa_chu_de_nhom_ben_qua_ban_cap_nhat_chu_de():
    assert N.khoa_chu_de(Path(N._ten_tep_hop_thu("A_20261201"))) == "HOP-THU_A"
    assert "/" not in N._ten_tep_hop_thu("a/b\\c")


def test_so_vang_hong_sai_khuon(tmp_path):
    with pytest.raises(N.KhongChayDuoc):
        N.nhom_hop_thu(None)
    with pytest.raises(N.KhongChayDuoc):
        N.nhom_hop_thu({"schema": "khac", "goi": {}})
    with pytest.raises(N.KhongChayDuoc):
        N.nhom_hop_thu({"schema": H.SCHEMA_SO, "goi": {"DUET-1": {"trang_thai": "da_nhan", "goi": {"trich_dan": []}}}})
    assert N.nhom_hop_thu({"schema": H.SCHEMA_SO, "goi": {}}) == []
    hong = tmp_path / "so.json"
    hong.write_text("{hỏng", encoding="utf-8")
    with pytest.raises(N.KhongChayDuoc):
        N.doc_so_hop_thu(hong)
    assert N.doc_so_hop_thu(tmp_path / "vang.json") is None


def _chay(argv):
    ra = io.StringIO()
    with redirect_stdout(ra):
        rc = N.main(argv)
    return rc, ra.getvalue()


@pytest.mark.parametrize("them", [["--file", "x.html"], ["--de-tai", "X"], ["--tat-ca"], ["--ten-nhom", "Y"], ["--kem-tong-hop"],
                                  ["--xuat-xml", "a.xml"], ["--loai-tru", "123"]])
def test_hop_thu_chay_rieng(them):
    assert _chay(["--hop-thu"] + them)[0] == N.MA_THAM_SO


def test_so_hop_thu_can_hop_thu():
    assert _chay(["--so-hop-thu", "x.json"])[0] == N.MA_THAM_SO


def test_so_vang_thi_khong_nap_gi(tmp_path):
    rc, ra = _chay(["--hop-thu", "--so-hop-thu", str(tmp_path / "vang.json")])
    assert rc == N.MA_KHONG_CHAY and "chưa có sổ hòm thư" in ra


def test_so_rong_thi_ma_0(tmp_path):
    p = tmp_path / "so.json"
    p.write_text(json.dumps({"schema": H.SCHEMA_SO, "goi": {}}), encoding="utf-8")
    rc, ra = _chay(["--hop-thu", "--so-hop-thu", str(p)])
    assert rc == 0 and "chưa có gói đã nhận" in ra


def test_hop_thu_di_dung_duong_nap_nhieu_nhom_duet_khong_tom_tat(tmp_path, monkeypatch):
    p = tmp_path / "so.json"
    p.write_text(json.dumps(SO(GOI()), ensure_ascii=False), encoding="utf-8")
    bat = {}

    def nap_nhieu_gia(files, **kw):
        bat.update(files=list(files), tien_to=kw["tien_to"], ap_dung=kw["ap_dung"],
                   data=[kw["doc_data"](f) for f in files])
        return []

    monkeypatch.setattr(N, "nap_nhieu", nap_nhieu_gia)
    monkeypatch.setattr(N, "doc_loai_tru", lambda *a, **k: {"doi": {}, "pmid": {}})
    monkeypatch.setattr(N, "_la_mac", lambda: False)
    monkeypatch.setattr(N, "chay_tom_tat", lambda *a, **k: pytest.fail("không được ghi tóm tắt cho gói hòm thư"))
    rc, ra = _chay(["--hop-thu", "--so-hop-thu", str(p)])
    assert rc == 0
    assert bat["tien_to"] == N.TIEN_TO_NHOM_HOP_THU == "Duet · "
    assert [f.name for f in bat["files"]] == ["HOP-THU_A_20261201.json"]
    assert [i["pmid"] for i in bat["data"][0]["items"]] == ["111", "222"]
    assert bat["ap_dung"] is False and "Chạy khô" in ra


def test_hop_thu_ap_dung_ngoai_mac_khong_nap(tmp_path, monkeypatch):
    p = tmp_path / "so.json"
    p.write_text(json.dumps(SO(GOI()), ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(N, "_la_mac", lambda: False)
    monkeypatch.setattr(N, "nap_nhieu", lambda *a, **k: pytest.fail("không được nạp khi không điều khiển được EndNote"))
    rc, _ = _chay(["--hop-thu", "--so-hop-thu", str(p), "--ap-dung"])
    assert rc == N.MA_KHONG_CHAY


# ───────────────────────────── ④ nút một chạm trên Mac ─────────────────────────────
def test_nut_ton_tai_duoc_theo_doi_va_khong_tu_ghi():
    assert NUT.is_file()
    assert "!/Ap Hop Thu Claude Duet.command" in (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
    van = NUT.read_text(encoding="utf-8")
    lenh = [d for d in van.splitlines() if not d.lstrip().startswith("#")]
    assert not any(re.search(r"\bgit\s+(push|commit)\b|--no-verify|hop_thu_duet\"?\s*:\s*true\s*>", d) for d in lenh)


def test_nut_moi_buoc_ghi_deu_sau_chay_kho_va_cau_hoi_co():
    dong = [d for d in NUT.read_text(encoding="utf-8").splitlines() if not d.lstrip().startswith("#")]
    ghi = [i for i, d in enumerate(dong) if "--ap-dung" in d and d.lstrip().startswith("chay ")]
    assert len(ghi) == 2
    for i in ghi:
        truoc = dong[:i]
        hoi = max(j for j, d in enumerate(truoc) if "hoi_co " in d)
        kho = max(j for j, d in enumerate(truoc) if d.lstrip().startswith("chay ") and "--ap-dung" not in d)
        assert kho < hoi < i                                   # chạy khô → hỏi CO → mới ghi
        assert hoi == i - 1                                    # lệnh ghi nằm ngay trong khối của câu hỏi
        assert re.fullmatch(r'\s*if hoi_co "[^"]+"; then\s*', dong[hoi])  # không có «true ||» hay nhánh tắt
    an_toan = next(i for i, d in enumerate(dong) if "sync_safety_check.py" in d)
    assert an_toan < min(ghi)
    assert any('[ "$tl" = "CO" ]' in d for d in dong)          # chỉ đúng chữ CO mới ghi


def test_nut_ghi_endnote_chi_sau_khi_vault_khong_loi():
    van = NUT.read_text(encoding="utf-8")
    assert van.index("Ghi hòm thư lỗi") < van.index("② Hòm thư → EndNote · chạy khô")


def test_hop_thu_ap_dung_tren_mac_khong_ghi_tom_tat(tmp_path, monkeypatch):
    """Gói hòm thư không mang mục «ĐỌC NHANH» của dashboard ⇒ lượt nạp thật KHÔNG chạy bước tóm tắt tiếng Việt."""
    p = tmp_path / "so.json"
    p.write_text(json.dumps(SO(GOI()), ensure_ascii=False), encoding="utf-8")
    tv = tmp_path / "Thu vien.enl"
    tv.write_bytes(b"")

    class EN:
        def __init__(self, ung_dung, thu_vien):
            self.thu_vien = thu_vien

        def dang_mo_dung_thu_vien(self):
            return True

    bat = {}
    monkeypatch.setattr(N, "_la_mac", lambda: True)
    monkeypatch.setattr(N, "doc_cau_hinh", lambda *a, **k: {"thu_vien": str(tv), "ung_dung": "EndNote 2025"})
    monkeypatch.setattr(N, "EndNoteMac", EN)
    monkeypatch.setattr(N, "chan_ghi_khi_thieu_kho", lambda *a, **k: None)
    monkeypatch.setattr(N, "doc_loai_tru", lambda *a, **k: {"doi": {}, "pmid": {}})
    monkeypatch.setattr(N, "nap_nhieu", lambda files, **kw: bat.update(ap_dung=kw["ap_dung"], tien_to=kw["tien_to"]) or [])
    monkeypatch.setattr(N, "bao_gan_tag", lambda *a, **k: "")
    monkeypatch.setattr(N, "bao_trang_thai_ket_ghi", lambda *a, **k: "")
    monkeypatch.setattr(N, "chay_tom_tat", lambda *a, **k: pytest.fail("không được ghi tóm tắt cho gói hòm thư"))
    rc, _ = _chay(["--hop-thu", "--so-hop-thu", str(p), "--ap-dung"])
    assert rc == 0 and bat == {"ap_dung": True, "tien_to": "Duet · "}
