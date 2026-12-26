# -*- coding: utf-8 -*-
"""Sổ độ phủ từng vấn đề, bản quét tuần tự lưu, và ba tác vụ chứng cứ theo cùng một chuẩn (23/12/2026, BH199).

Bác sĩ 23/12/2026: «Hãy đảm bảo việc cập nhật rà soát và bổ sung tất cả các vấn đề trong hệ thống chứng cứ,trong Obsidian và trong
Endnote … Các tác vụ tuần và các tác vụ liên quan về cập nhật chứng cứ luôn phải thống nhất với tác vụ tháng». Đo trước bản vá: lượt quét
01/12/2026 không để lại bản W49 (1.392 ứng viên mất khỏi mọi phép đo sau, con trỏ đã tiến); chủ đề giám sát ngoài thư mục EndNote không bao
giờ vào danh sách quét bù của tháng; tác vụ tuần không có bước ba nơi. Ngoại tuyến, mọi tệp ghi ở thư mục tạm. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
QUET = ROOT / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "surveillance_scan.py"


def _nap(ten: str, tep: Path):
    sp = importlib.util.spec_from_file_location(ten, tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


SD = _nap("_t_sdp_1223", TOOLS / "so_do_phu_van_de.py")
CN = _nap("_t_cn_1223", TOOLS / "cap_nhat_thang_thu_muc_endnote.py")
DC = _nap("_t_dc_1223", TOOLS / "doi_chieu_ba_noi.py")
TN = _nap("_t_tn_1223", TOOLS / "kiem_thong_nhat_nhip_chung_cu.py")
S = _nap("_t_quet_1223", QUET)
GIO = dt.datetime(2026, 12, 23, 19, 0)


# ───────────── 1. sổ độ phủ: ba trạng thái không gộp ─────────────

def test_giam_sat_va_quet():
    co = SD.truc_giam_sat({"loai": "watchlist", "a2_arg": "Gút"})
    assert co["tt"] == "du" and co["chu_de"] == "Gút"
    assert SD.truc_giam_sat({"loai": "khong_ro"})["tt"] == "thieu"
    assert SD.truc_giam_sat({"loai": "khong_can", "ly_do": "bản tin gộp"})["tt"] == "khong_ap"
    assert SD.truc_giam_sat({"loai": "khong_ro", "loi_nap": "hỏng"})["tt"] == "khong_do"
    assert SD.truc_quet(co, {"Gút": GIO}, 35)["tt"] == "du"
    assert SD.truc_quet(co, {}, 35)["tt"] == "thieu"
    assert SD.truc_quet(co, None, 35)["tt"] == "khong_do"  # không có báo cáo quét nào đọc được ≠ chưa quét


def test_obsidian_dung_ban():
    mf = {"nguon": {"a.html": {"sha": "1", "trang_thai": "xuat"}, "b.html": {"sha": "1", "trang_thai": "chan", "cong_loi": ["x"]}}}
    assert SD.truc_obsidian("a.html", "1", mf)["tt"] == "du"
    assert SD.truc_obsidian("a.html", "2", mf)["tt"] == "thieu"
    assert SD.truc_obsidian("b.html", "1", mf)["tt"] == "thieu"
    assert SD.truc_obsidian("c.html", "1", mf)["tt"] == "thieu"
    assert SD.truc_obsidian("a.html", "1", None)["tt"] == "khong_do"


def test_endnote_khong_dem_bai_bac_si_da_loai_va_uu_tien_ap_dung():
    nguon = [{"khoa": "pmid:1", "dinh_danh": ["1"], "decision": "apply"}, {"khoa": "pmid:2", "dinh_danh": ["2"], "decision": "consider"},
             {"khoa": "pmid:2", "dinh_danh": ["2"], "decision": "apply"}, {"khoa": "pmid:3", "dinh_danh": ["3"], "decision": "consider"}]
    t = SD.truc_endnote(nguon, {"pmid:1"}, {"3"})
    assert t["tt"] == "thieu" and t["thieu_ap_dung"] == ["pmid:2"] and t["thieu_can_nhac"] == [] and t["bac_si_da_loai"] == 1
    assert SD.truc_endnote(nguon, {"pmid:1", "pmid:2"}, {"3"})["tt"] == "du"
    assert SD.truc_endnote(nguon, None, set(), "giao dịch treo") == {"tt": "khong_do", "ly_do": "giao dịch treo"}


def test_muc_chi_ghi_doi_so_bang_pmid_khi_vault_da_gop():
    """26/12/2026: mục chỉ ghi DOI của hai hướng dẫn KDIGO bị báo thiếu dù EndNote có đủ, vì ảnh chụp ba nơi giữ khoá PMID."""
    class X:
        @staticmethod
        def dinh_danh_muc(it):
            return it.get("pmid", ""), it.get("doi", "")
    muc = [{"doi": "10.1016/J.kint.1", "decision": "apply"}, {"doi": "10.1/khac", "decision": "consider"}]
    nguon = SD.nguon_cua(X, muc, {"10.1016/j.kint.1": "36272764"})
    assert [n["khoa"] for n in nguon] == ["pmid:36272764", "doi:10.1/khac"]
    t = SD.truc_endnote(nguon, {"pmid:36272764"}, set())
    assert t["thieu_ap_dung"] == [] and t["thieu_can_nhac"] == ["doi:10.1/khac"], "DOI chưa gộp vẫn phải bị báo thiếu"
    assert SD.nguon_cua(X, muc[:1])[0]["khoa"] == "doi:10.1016/J.kint.1"


def test_ap_dung_phai_co_pdf_va_ban_tieng_viet():
    """Bác sĩ 24/12/2026: chứng cứ áp dụng, tin cậy cao nhất, phải có toàn văn PDF và bản tiếng Việt, luôn đồng bộ."""
    du = {"id": "PMID 1", "dat_sao": True, "toan_van": True, "tom_tat_pdf": ["a.pdf"], "chu_de": ["A.html", "B.html"]}
    thieu_viet = {**du, "id": "PMID 2", "tom_tat_pdf": [], "chu_de": ["B.html"]}
    thieu_pdf = {**du, "id": "PMID 3", "toan_van": False, "tom_tat_pdf": [], "chu_de": ["C.html"]}
    khong_sao = {**du, "id": "PMID 4", "dat_sao": False, "tom_tat_pdf": [], "chu_de": ["D.html"]}
    anh = {"bang": {"hang": [du, thieu_viet, thieu_pdf, khong_sao]}}
    tb = SD.ap_dung_theo_bang(anh, True)
    assert SD.truc_toan_van(tb["A.html"])["tt"] == SD.truc_ban_viet(tb["A.html"])["tt"] == "du"
    assert SD.truc_toan_van(tb["B.html"])["tt"] == "du" and SD.truc_ban_viet(tb["B.html"])["thieu"] == ["PMID 2"]
    assert SD.truc_toan_van(tb["C.html"])["thieu"] == ["PMID 3"] and "1/1" in SD.truc_toan_van(tb["C.html"])["ly_do"]
    assert SD.truc_ban_viet(tb["D.html"])["tt"] == "du", "nguồn chưa đạt luật ★ thì không đòi bản tiếng Việt"
    assert SD.ap_dung_theo_bang(anh, False) is None and SD.ap_dung_theo_bang(None, True) is None
    for f in (SD.truc_toan_van, SD.truc_ban_viet):
        assert f(None, "ảnh chụp cũ") == {"tt": "khong_do", "ly_do": "ảnh chụp cũ"}
        assert f([])["tt"] == "du"  # bảng không có mục «Áp dụng» nào thì không thiếu gì


def test_so_voi_so_cu_chi_co_sau_mat():
    cu, moi = _so("du"), _so("thieu")
    for t in ("toan_van", "ban_viet"):
        del cu["tong_hop"]["dem"][t], cu["van_de"][0]["truc"][t]
    chu = "\n".join(SD.dong_so_sanh(cu, moi))
    assert "không so tổng" in chu and "nguồn có trong EndNote 0 → 1" in chu and "bản tiếng Việt" not in chu


def test_anh_chup_cu_thi_khong_do_duoc():
    gio = dt.datetime(2026, 12, 23, 19, 0, tzinfo=dt.timezone.utc)
    anh = {"do_luc": (gio - dt.timedelta(hours=2)).isoformat(), "endnote": {"do_duoc": True},
           "bang": {"hang": [{"khoa": "pmid:1", "endnote": "co"}, {"khoa": "pmid:9", "endnote": "thieu"}], "mo_nhanh": {"pmid:2": 1}}}
    assert SD.khoa_co_endnote(anh, gio) == ({"pmid:1", "pmid:2"}, "")
    anh["do_luc"] = (gio - dt.timedelta(hours=SD.HAN_ANH_CHUP_GIO + 1)).isoformat()
    assert SD.khoa_co_endnote(anh, gio)[0] is None
    assert SD.khoa_co_endnote({"do_luc": gio.isoformat(), "endnote": {"do_duoc": False, "ly_do": "treo"}}, gio)[0] is None


def test_chuan_chi_dat_khi_cong_da_do_dung_ban():
    mf = {"nguon": {"a.html": {"sha": "1", "verify_sha": "v", "cong_ma": 0}, "b.html": {"sha": "1", "verify_sha": "v", "cong_ma": 1}}}
    tb = {"loi": [], "canh_bao": []}
    assert SD.truc_chuan("a.html", "1", "v", mf, tb)["tt"] == "du"
    assert SD.truc_chuan("a.html", "2", "v", mf, tb)["tt"] == "khong_do"  # nội dung đổi, cổng chưa đo lại
    assert SD.truc_chuan("a.html", "1", "v2", mf, tb)["tt"] == "khong_do"  # cổng đổi phiên bản
    assert SD.truc_chuan("b.html", "1", "v", mf, tb)["tt"] == "thieu"
    assert SD.truc_chuan("a.html", "1", "v", mf, {"loi": ["x"], "canh_bao": []})["tt"] == "thieu"


def _so(tt_endnote: str) -> dict:
    truc = {t: {"tt": "du", "ly_do": ""} for t in SD.TRUC}
    truc["endnote"] = {"tt": tt_endnote, "ly_do": "thiếu", "thieu_ap_dung": ["pmid:1"], "thieu_can_nhac": []}
    vd = [{"khoa": "K", "tep": "WebDashboard_K_20261223.html", "ngay": "20261223", "so_ban": 1, "hoi": "Hỏi | gì", "truc": truc}]
    return {"do_luc": "2026-12-23T19:00:00", "cua_so_ngay": 35, "tong_hop": SD.tong_hop(vd), "van_de": vd, "khong_tinh": [],
            "giam_sat": {"so_chu_de": 2, "chua_quet": ["Lao"]}, "chi_o_obsidian": [],
            "the_duyet": {"do_duoc": True, "tong": 3, "khong_ma": ["W01-03"],
                          "chua_vao": [{"the": "W01-02", "ten": "Đích | huyết áp", "pmid": "42", "doi": "10.1/x"}]},
            "chi_o_endnote": {"do_duoc": True, "phieu": "p", "thu_muc": [{"ten": "Heart", "so_bai": 4}]},
            "ra_dinh_ky": {"do_duoc": True, "ly_do": "", "phieu": "CAP-NHAT-THANG-THU-MUC_2026-12.json", "sinh_luc": "2026-12-25T07:03",
                           "so_thu_muc": 265, "chua_vao": [{"group_id": 7, "ten": "Loét tá tràng", "so_bai": 6}], "cho_quet": ["Lao", "Gút"]},
            "con_so": {"apply": 5, "co": 1, "nen": 1, "chua_doc": 0, "khong": 1, "cho_doc": 2, "cho_doi_chieu": 0}}


def test_khong_do_duoc_khong_bao_gio_la_du():
    assert SD.tong_hop(_so("khong_do")["van_de"])["du_moi_truc"] == 0
    assert SD.tong_hop(_so("khong_do")["van_de"])["chi_khong_do"] == 1
    assert SD.tong_hop(_so("du")["van_de"])["du_moi_truc"] == 1


def test_bao_cao_neu_ten_va_so_voi_lan_truoc():
    so = _so("thieu")
    chu = "\n".join(SD.dong_tom_tat(so) + SD.dong_so_sanh(_so("du"), so))
    for can in ("Lao", "W01-02", "W01-03", "WebDashboard_K_20261223.html", "Heart (4 bài)", "đủ cả chín mặt 1 → 0", "vừa thiếu «nguồn có trong EndNote»",
                "265 thư mục · chưa vào phiếu 1 — Loét tá tràng (6 bài) · bản tổng hợp chờ lượt quét kế tiếp ở 2 chủ đề giám sát",
                "cap_nhat_thang_thu_muc_endnote.py --ghi", "🟠 Con số của 5 khuyến cáo «Áp dụng»", "2 chờ đọc duyệt"):
        assert can in chu, can
    so["ra_dinh_ky"], so["con_so"] = {"do_duoc": False, "ly_do": "không đọc được ảnh chụp"}, {"ly_do": "sổ hỏng"}
    chu = "\n".join(SD.dong_tom_tat(so))
    assert "Rà định kỳ thư mục EndNote: ⚪ không đo được (không đọc được ảnh chụp)" in chu and "Con số của khuyến cáo: ⚪ không đo được (sổ hỏng)" in chu
    assert SD.dong_so_sanh(None, so) == [] and SD.dong_so_sanh({"tong_hop": {}}, so) == []
    md = SD.bang_md(so)
    assert "| W01-02 | Đích \\| huyết áp | PMID 42 · 10.1/x |" in md
    assert "Hỏi \\| gì" in md and "nap_endnote_chu_de.py --file EBM-Dashboards/WebDashboard_K_20261223.html" in md
    assert "--ap-dung`" in md and not re.search(r"^python3 .*--ap-dung", md, re.M)  # bảng chỉ in lệnh chạy khô


def test_the_da_duyet_ma_chua_vao_bang(tmp_path):
    (tmp_path / "queue").mkdir()
    (tmp_path / "state").mkdir()
    (tmp_path / "queue" / "tuan-2026-W49.md").write_text(
        "xem [W49-01]\n\n**[W49-01] Suy tim — Cân nhắc**\nNguồn: PMID 111 · doi:10.1016/S2213-2600(26)00123-4.\n**[W49-02] Gút**\nPMID 222\n"
        "**[W49-03] Hen**\nPMID 333\n**[W49-04] Lao**\nkhông mã\n", encoding="utf-8")
    assert SD.the_da_duyet(tmp_path) == []  # chưa có sổ duyệt
    dong = [("W49-01", "hoan"), ("W49-01", "ap_dung"), ("W49-02", "ap_dung"), ("W49-03", "khong"), ("W49-04", "ap_dung")]
    (tmp_path / "state" / "duyet-the-tuan.jsonl").write_text(
        "".join(json.dumps({"the": t, "quyet_dinh": q, "luc": "2026-12-16T00:00:00"}) + "\n" for t, q in dong), encoding="utf-8")
    the = SD.the_da_duyet(tmp_path)
    assert [(t["the"], t["pmid"], t["doi"]) for t in the] == [("W49-01", "111", "10.1016/s2213-2600(26)00123-4"), ("W49-02", "222", ""), ("W49-04", "", "")]
    assert the[0]["ten"] == "Suy tim — Cân nhắc"
    kq = SD.the_chua_vao(the, {"10.1016/s2213-2600(26)00123-4"})  # bảng chỉ ghi DOI vẫn tính là đã vào
    assert [t["the"] for t in kq["chua_vao"]] == ["W49-02"] and kq["khong_ma"] == ["W49-04"] and kq["tong"] == 3
    assert SD.the_chua_vao(None, set())["do_duoc"] is False


def test_the_dan_ban_dang_song_song_van_la_da_vao():
    """Đo 23/12/2026: thẻ W46-03 dẫn bản J Am Coll Cardiol, dashboard suy tim dẫn bản Circulation; sổ báo nhầm là chưa vào."""
    the = [{"the": "W46-03", "ten": "", "pmid": "42370864", "doi": ""}, {"the": "W49-01", "ten": "", "pmid": "", "doi": "10.2337/dci26-0122"},
           {"the": "W50-01", "ten": "", "pmid": "999", "doi": ""}]
    assert [t["the"] for t in SD.the_chua_vao(the, {"42366997", "10.1007/s00125-026-06833-z"})["chua_vao"]] == ["W50-01"]
    assert [t["the"] for t in SD.the_chua_vao(the, {"42742157"})["chua_vao"]] == ["W46-03", "W50-01"]
    ma = [x for n in SD.BAI_SONG_SONG for x in n]
    assert len(ma) == len(set(ma)) and all(x == x.lower() for x in ma)  # một mã chỉ thuộc một nhóm; DOI so bằng chữ thường


# ───────────── 2. phiếu tháng: chủ đề chưa quét đi đầu ─────────────

def test_chu_de_chua_quet():
    bc = [{"luc": GIO, "topics": {"A": []}}]
    assert CN.chu_de_chua_quet(["A", "B"], bc) == ["B"]
    assert CN.chu_de_chua_quet(["A"], []) is None and CN.chu_de_chua_quet(None, bc) is None


def test_quet_bu_di_dau_ke_ca_chu_de_ngoai_endnote():
    pt = {"thu_muc": [{"ten": "Gút", "nhom": "a", "lat_cat": [{"lat": "Gut", "watchlist": "Gút"}, {"lat": "L", "watchlist": "Lao"}]}],
          "chua_quet": ["Lao", "Zona"]}
    ke = CN.ke_hoach_quet(pt, 8)
    assert [x["watchlist"] for x in ke] == ["Lao", "Zona", "Gút"]  # Lao một lần dù có cả thư mục
    assert ke[1]["lenh"][2:] == ["--topic", "Zona", "--online", "--khong-endnote"]
    assert len(CN.ke_hoach_quet({**pt, "chua_quet": [str(i) for i in range(99)]}, 99)) == CN.TRAN_QUET
    assert [x["watchlist"] for x in CN.ke_hoach_quet({**pt, "chua_quet": None}, 8)] == ["Gút", "Lao"]


def test_ung_vien_cua_chu_de_ngoai_thu_muc_khong_roi_mat():
    bai = {"pmid": "42", "title": "Vắc xin zona", "pubtype": ["Meta-Analysis"], "rut_bai": "ok", "publication_date": "2026 Dec"}
    bc = [{"tep": "t", "luc": GIO, "topics": {"Zona": [bai, {"pmid": "43", "pubtype": ["Letter"]}], "Gút": [dict(bai, pmid="44")], "Lao": []}}]
    tm = [{"ten": "Gút", "lat_cat": [{"lat": "Gut", "watchlist": "Gút"}]}]
    (x,) = CN.ung_vien_ngoai_thu_muc(tm, ["Gút", "Zona", "Lao"], bc, GIO.date())
    assert x["watchlist"] == "Zona" and [c["pmid"] for c in x["sr_ma"]] == ["42"]
    assert CN.ung_vien_ngoai_thu_muc(tm, None, bc, GIO.date()) is None and CN.ung_vien_ngoai_thu_muc(tm, ["Zona"], [], GIO.date()) is None


# ───────────── 3. bộ quét tự lưu bản tuần ─────────────

@pytest.fixture()
def kho(monkeypatch, tmp_path):
    wl = tmp_path / "kho" / "watchlist.json"
    wl.parent.mkdir()
    wl.write_text(json.dumps({"topics": [{"topic": t, "query": f"q {t}", "active": True} for t in ("Alpha", "Beta")]}), encoding="utf-8")
    monkeypatch.setattr(S, "DEFAULT_WATCHLIST", wl)
    for ten in ("search_preprint_lane", "search_trials_lane", "search_scopus_lane", "search_core_lane"):
        monkeypatch.setattr(S, ten, lambda *a, **k: [])
    monkeypatch.setattr(S, "gan_do_tin_cay", lambda ds: list(ds))
    monkeypatch.setattr(S, "_pmid_da_co_trong_kho", lambda: set())
    monkeypatch.setattr(S, "bo_sung_du_phong_lane", lambda *a, **k: ([], ""))
    S._NCBI_CHAN["bi_chan"] = False
    S._SUY_GIAM.clear()
    S._VUOT_TRAN.clear()

    def dat(pmid):
        monkeypatch.setattr(S, "search", lambda query, days, retmax, **kw: [pmid + str(len(query))])
        monkeypatch.setattr(S, "summarize", lambda ids: [S.Candidate(pmid=p, publication_date="2026 Dec 20", title="Bài " + p,
                                                                     url="https://pubmed.ncbi.nlm.nih.gov/%s/" % p) for p in ids])
    dat("1")
    return wl.parent, dat


def _ban_tuan(kho):
    return sorted((kho[0] / "surveillance").glob("tuan-*-quet.json"))


def _chay(kho, *them):
    return S.main(["--watchlist", str(kho[0] / "watchlist.json"), "--days", "30", "--tran-du-phong", "0", *them])


def test_quet_ca_danh_sach_thi_tu_luu(kho, capsys):
    assert _chay(kho) == 0
    (f,) = _ban_tuan(kho)
    nam, tuan, _ = dt.date.today().isocalendar()
    assert f.name == "tuan-%d-W%02d-quet.json" % (nam, tuan) and "Đã lưu bản tuần" in capsys.readouterr().out
    d = json.loads(f.read_text(encoding="utf-8"))
    assert d["successful_topics"] == 2 and len(d["cac_luot"]) == 1


@pytest.mark.parametrize("co", [("--topic", "Alpha"), ("--khong-cursor",)])
def test_luot_le_hoac_luot_dem_khong_luu(kho, co):
    _chay(kho, *co)
    assert _ban_tuan(kho) == []


def test_danh_sach_tam_khong_luu(kho, monkeypatch, tmp_path):
    monkeypatch.setattr(S, "DEFAULT_WATCHLIST", tmp_path / "khac" / "watchlist.json")
    _chay(kho)
    assert not list(tmp_path.rglob("tuan-*-quet.json"))


def test_ban_nguon_trong_skill_khong_luu(kho, monkeypatch, tmp_path):
    """Bản nguồn của bộ quét nằm trong skill, cạnh nó không có danh sách thật: chạy thử ở đó không được đẻ ra bản tuần giả."""
    khong_co = tmp_path / "nguon" / "watchlist.json"
    khong_co.parent.mkdir()
    monkeypatch.setattr(S, "DEFAULT_WATCHLIST", khong_co)
    monkeypatch.setattr(S, "load_watchlist", lambda p: [{"topic": "T", "query": "q"}])
    assert S.main(["--watchlist", str(khong_co), "--days", "30", "--tran-du-phong", "0"]) == 0
    assert not list(tmp_path.rglob("tuan-*-quet.json"))


def test_luu_hong_thi_con_tro_dung_yen(kho, monkeypatch):
    def no(*a, **k):
        raise OSError("đĩa đầy")
    monkeypatch.setattr(S, "luu_ban_tuan", no)
    with pytest.raises(OSError):
        _chay(kho)
    assert not (kho[0] / ".quet-cursor.json").exists()


def test_hai_luot_cung_tuan_thi_hop_khong_mat_ung_vien(kho):
    _chay(kho)
    kho[1]("2")
    _chay(kho)
    (f,) = _ban_tuan(kho)
    d = json.loads(f.read_text(encoding="utf-8"))
    assert {t["topic"]: sorted(c["pmid"] for c in t["candidates"]) for t in d["topics"]} == {"Alpha": ["17", "27"], "Beta": ["16", "26"]}
    assert d["candidate_count"] == 4
    assert d["topic_count"] == 2 and len(d["cac_luot"]) == 2


def _bc(luc: str, *chu_de) -> dict:
    return {"started_at": luc, "finished_at": luc, "status": "x", "topics": [
        {"topic": t, "status": tt, "candidates": [{"pmid": p} for p in pm], "khong_trinh": [{"pmid": p} for p in kt]} for t, tt, pm, kt in chu_de]}


def test_hop_theo_tung_chu_de(tmp_path):
    ngay = dt.date(2026, 12, 23)
    S.luu_ban_tuan(_bc("1", ("A", "PASS", "12", "9"), ("B", "FAIL", "", ""), ("C", "PASS", "7", "")), tmp_path, ngay)
    f = S.luu_ban_tuan(_bc("2", ("A", "PASS_DEGRADED", "23", "1"), ("B", "PASS_DEGRADED", "5", "")), tmp_path, ngay)
    d = json.loads(f.read_text(encoding="utf-8"))
    t = {x["topic"]: x for x in d["topics"]}
    assert f.name == "tuan-2026-W52-quet.json"
    assert [c["pmid"] for c in t["A"]["candidates"]] == ["2", "3", "1"] and t["A"]["status"] == "PASS"
    assert t["B"]["status"] == "PASS_DEGRADED" and [c["pmid"] for c in t["C"]["candidates"]] == ["7"]
    assert (d["status"], d["topic_count"], d["successful_topics"], d["degraded_topics"], d["failed_topics"], d["candidate_count"]) == (
        "PARTIAL", 3, 2, 1, 1, 5)
    assert [x["started_at"] for x in d["cac_luot"]] == ["1", "2"]


def test_ban_tuan_cu_hong_thi_giu_lai(tmp_path):
    cu = tmp_path / "tuan-2026-W52-quet.json"
    cu.write_text("{hỏng", encoding="utf-8")
    S.luu_ban_tuan(_bc("1", ("A", "PASS", "1", "")), tmp_path, dt.date(2026, 12, 23))
    (giu,) = tmp_path.glob("tuan-2026-W52-quet.hong-*.json")
    assert giu.read_text(encoding="utf-8") == "{hỏng" and len(json.loads(cu.read_text(encoding="utf-8"))["topics"]) == 1
    assert not list(tmp_path.glob("tuan-*-quet.json"))[1:]  # bản hỏng không lọt vào mẫu tên mà các công cụ khác đọc


def test_ban_song_sinh_trung_byte():
    assert QUET.read_bytes() == (ROOT / "sync" / "skills" / "dark-analyst" / "tools" / "surveillance_scan.py").read_bytes()


# ───────────── 4. đối chiếu ba nơi tự lập sổ ─────────────

def _gia(tep: str, chay):
    return SimpleNamespace(chay=chay) if tep == "so_do_phu_van_de.py" else SimpleNamespace(thu_vien_cau_hinh=lambda: None)


@pytest.fixture()
def dc(monkeypatch, tmp_path):
    goi = []
    monkeypatch.setattr(DC, "TEP_ANH_CHUP", tmp_path / "state" / "doi-chieu-ba-noi.json")
    monkeypatch.setattr(DC, "ghi_theo_su_kien", lambda *a, **k: {"anh": {"x": 1}, "da_ghi": True, "do_lai": False, "phong": False})
    monkeypatch.setattr(DC, "chup", lambda **k: {"x": 1})
    monkeypatch.setattr(DC, "in_bang", lambda *a, **k: None)
    monkeypatch.setattr(DC, "nha_khoa", lambda: None)
    monkeypatch.setattr(DC, "_nap", lambda ten, tep: _gia(tep, lambda *a, **k: goi.append((a, k))))
    return goi, tmp_path


def test_ghi_thi_lap_so_o_dung_goc(dc):
    assert DC.main(["--ghi"]) == 0
    ((a, k),) = dc[0]
    assert a[0] == dc[1] and a[2] == {"x": 1} and k == {"ghi": True}


@pytest.mark.parametrize("co", [[], ["--ghi", "--im"], ["--ghi", "--json"], ["--ghi", "--trong-nen"]])
def test_luot_nen_va_luot_chi_xem_khong_lap_so(dc, co):
    assert DC.main(co) == 0 and dc[0] == []


def test_so_hong_khong_lam_hong_doi_chieu(dc, monkeypatch, capsys):
    def no(*a, **k):
        raise RuntimeError("vỡ")
    monkeypatch.setattr(DC, "_nap", lambda ten, tep: _gia(tep, no))
    assert DC.main(["--ghi"]) == 0 and "⚪ KHÔNG ĐO ĐƯỢC — RuntimeError: vỡ" in capsys.readouterr().out


# ───────────── 5. ba tác vụ theo cùng một chuẩn ─────────────

@pytest.fixture()
def goc(tmp_path):
    (tmp_path / "sync").mkdir()
    shutil.copytree(ROOT / "sync" / "scheduled-tasks", tmp_path / "sync" / "scheduled-tasks")
    shutil.copy(ROOT / "sync" / "quyen-lich-nen.json", tmp_path / "sync")
    (tmp_path / "tools").mkdir()
    for t in ("cap_nhat_thang_thu_muc_endnote.py", "so_do_phu_van_de.py"):
        shutil.copy(TOOLS / t, tmp_path / "tools")
    return tmp_path


def _sua(tep: Path, a: str, b: str):
    s = tep.read_text(encoding="utf-8")
    assert a in s, a
    tep.write_text(s.replace(a, b), encoding="utf-8")


def _skill(goc: Path, t: str) -> Path:
    return goc / "sync" / "scheduled-tasks" / t / "SKILL.md"


def test_repo_dang_thong_nhat():
    assert TN.kiem(ROOT) == []


@pytest.mark.parametrize("sua, dau_hieu", [
    (lambda g: _sua(_skill(g, TN.TUAN), "`python3 tools/doi_chieu_ba_noi.py --ghi`", "`python3 tools/khac.py`"), "SKILL không có lệnh"),
    (lambda g: _sua(_skill(g, TN.THANG), "--quet --toi-da 8", "--quet --toi-da 3"), "Trần quét bù"),
    (lambda g: _sua(_skill(g, TN.TUAN), "TỐI ĐA 7 thẻ", "TỐI ĐA 9 thẻ"), "Trần thẻ"),
    (lambda g: _sua(_skill(g, "kiem-rut-bai-kho-thang"), TN.CHUAN, "x"), "không dẫn tới"),
    (lambda g: _sua(g / "tools" / "cap_nhat_thang_thu_muc_endnote.py", "CUA_SO_UNG_VIEN_NGAY = 35", "CUA_SO_UNG_VIEN_NGAY = 60"), "trong mã là 60"),
    (lambda g: _sua(g / "sync" / "quyen-lich-nen.json", '"python3 tools/mau_ky_rut_bai.py"',
                    '"python3 tools/mau_ky_rut_bai.py", "python3 tools/doi_chieu_ba_noi.py --ghi"'), "bảng chủ việc không ghi"),
    (lambda g: _sua(g / "sync" / "quyen-lich-nen.json", '"python3 tools/mau_ky_rut_bai.py"',
                    '"python3 tools/mau_ky_rut_bai.py", "python3 tools/kiem_chuoi_0_ung_vien.py"'), "việc chưa có chủ"),
])
def test_lech_thi_do(goc, sua, dau_hieu):
    assert TN.kiem(goc) == []
    sua(goc)
    assert any(dau_hieu in x for x in TN.kiem(goc)) and TN.main(["--goc", str(goc)]) == 1


def test_thieu_bang_la_khong_do_duoc(goc):
    _sua(goc / TN.CHUAN, "## 2. Chủ việc", "## 2x Chủ việc")
    assert TN.main(["--goc", str(goc)]) == 2


# ───────────── 6. SKILL tuần và tháng ─────────────

def _van(t: str) -> str:
    return _skill(ROOT, t).read_text(encoding="utf-8")


def test_tuan_co_ba_noi_dung_thu_tu_va_thang_bo_qua_phan_do():
    van = _van(TN.TUAN)
    c = van[van.index("PHẦN C — BA NƠI"):van.index("QUY TRÌNH (mẫu chuẩn")]
    vt = [c.index("`%s`" % x) for x in ("python3 tools/xuat_obsidian.py --phong-nen", "python3 tools/endnote_suc_khoe.py",
                                       "python3 tools/doi_chieu_ba_noi.py --ghi")]
    assert vt == sorted(vt) and "KHÔNG GHI EndNote (BH173)" in c and "⚪" in c
    assert "phần A–C" in van and "phần A–C" in _van(TN.THANG)  # hai bên cùng nói lượt tháng không làm lại phần C


def test_tuan_khong_con_chep_tay_ban_quet():
    van = _van(TN.TUAN)
    assert "Read rồi Write — không `cp`" not in van and "[Đã lưu bản tuần" in van and "KHÔNG chép tay" in van


def test_thang_do_truoc_va_sau_roi_tra_loi_tung_van_de():
    van = _van(TN.THANG)
    b1, b2, b6c, b7 = (van.index("\n%s. " % x) for x in ("1b", "2", "6c", "7"))
    lenh = "`python3 tools/doi_chieu_ba_noi.py --ghi`"
    assert lenh in van[b1:b2] and lenh in van[b6c:b7] and "(g) TỪNG VẤN ĐỀ" in van[b7:]
