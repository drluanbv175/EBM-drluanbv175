#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — bản đồ 3D của hệ cập nhật chứng cứ. Dữ liệu dựng tại chỗ: không đọc kho thật, không gọi mạng, không gọi Claude."""
from __future__ import annotations

import http.client
import importlib.util
import json
import re
import sys
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent


def _nap(ten, bi_danh):
    sp = importlib.util.spec_from_file_location(bi_danh, TOOLS / f"{ten}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


B = _nap("ban_do_3d_chung_cu", "_t_ban_do_chung_cu")
BG = datetime(2026, 12, 27, 10, 0, tzinfo=timezone(timedelta(hours=7)))


LOI = "Xem lại chủ đề này rồi báo cáo."
THE_TUAN = "### [W52-01] Thẻ thử\n"
QUYET_DINH = {"the": "W52-01", "quyet_dinh": "duyet"}


def _dem(du, thieu=0, khong_do=0):
    return {"du": du, "thieu": thieu, "khong_do": khong_do, "khong_ap": 0}


def _ghi(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(d if isinstance(d, str) else json.dumps(d, ensure_ascii=False), encoding="utf-8")


@pytest.fixture()
def goc(tmp_path):
    """Một kho giả đủ ảnh chụp, mọi phòng đều đạt."""
    luc = BG.isoformat()
    ngay = BG.date().isoformat()
    _ghi(tmp_path / "state/so-do-phu-van-de.json", {
        "do_luc": luc, "tong_hop": {"dem": {m: _dem(3) for m in B.MAT}},
        "con_so": {"apply": 9, "cho_doc": 0, "cho_doi_chieu": 0, "khong": 1},
        "van_de": [{"khoa": "gut", "hoi": "Điều trị gút", "ngay": "20261220", "tep": "WebDashboard_gut.html", "so_ban": 2,
                    "truc": {m: {"tt": "du"} for m in B.MAT}}]})
    _ghi(tmp_path / "state/canh-bao-thuoc-khuyen-cao.json", {"luc": luc, "canh_bao": []})
    _ghi(tmp_path / "state/hang-cho-ban-noi-tiep.json", {"nguon_ung_vien": {"do_luc": luc}, "so_phieu": 0})
    _ghi(tmp_path / "state/nhat-quan-lien-bang.json", {"ngay": ngay, "lech": [], "cu": [], "moi": []})
    _ghi(tmp_path / "state/doi-chieu-ba-noi.json", {"do_luc": luc, "bang": {"dem": {"dong_bo": 5, "rut_bai_con_apply": 0}}})
    _ghi(tmp_path / "state/cham-tra-diem-kham.json", {"do_luc": luc, "so_the": 9, "the_dau": {"tong": 4, "sai_im_lang": 0, "co_ma_noi_chua_co": 0}})
    _ghi(tmp_path / "state/hom-viec.json", {"sinh_luc": luc, "viec": []})
    _ghi(tmp_path / f"state/{B.TEN_SO_DO}", {"luc": luc, "rut_bai": {"ma": 0, "luc": luc}, "vao_so": {
        "muc_chua_vao_so": 0, "ap_dung_chua_vao_so": 0, "the_khac_quyet_dinh": 0, "the_khac_muc": 0, "the_khac_cach_lam": 0}})
    _ghi(tmp_path / "queue/tuan-2026-W52.md", THE_TUAN)
    _ghi(tmp_path / "state/duyet-the-tuan.jsonl", json.dumps(QUYET_DINH, ensure_ascii=False) + "\n")
    _ghi(tmp_path / "EBM-Dashboards/WebDashboard_gut.html", "<html>bảng gút</html>")
    _ghi(tmp_path / "EBM-Dashboards/watchlist.json", "{}")
    return tmp_path


def _tt(goc, bay_gio=BG):
    return {k: v["tt"] for k, v in B.dung_du_lieu(goc, bay_gio=bay_gio)["khau"].items()}


def _viec(goc, *ds, luc=BG):
    _ghi(goc / "state/hom-viec.json", {"sinh_luc": luc.isoformat(), "viec": list(ds)})


# ── Cấu trúc khớp hệ thật ──
def test_cong_cu_va_agent_co_that():
    co = {p.name for t in ("tools", "EBM-Dashboards/tools", "sync/skills/cap-nhat-chung-cu-y-khoa/tools", "medical-ebm-automation/tools",
                           "sync/scheduled-tasks", "EBM_MASTER/tools", "ops") for p in (REPO / t).glob("**/*.py")}
    thieu = {c for k in B.KHAU for c in k["cong_cu"]} - co
    assert not thieu
    assert set(B.TEN_AGENT) <= {p.stem for p in (REPO / ".claude/agents").glob("*.md")}
    for k in B.KHAU:
        assert k["buoc"] and set(k["do"]) <= set(B.VIEC_CHAY_NGAY) and k["so_do"] and set(k["so_do"]) <= set(B.TEN_SO_DO_PHONG)


def test_moi_phong_dung_mot_agent_va_khop_hien_chuong():
    hc = json.loads((REPO / "sync/hien-chuong-chung-cu.json").read_text(encoding="utf-8"))
    ct = B.doc_cau_truc()
    ag = [k["agent"] for k in ct["khau"]]
    assert all(isinstance(a, str) for a in ag) and len(set(ag)) == len(ag) == 8
    assert [(k["id"], k["agent"]) for k in ct["khau"]] == [(p["ma"], p["agent"]) for p in hc["phong"]]
    assert set(B.TEN_AGENT) == {B.DIEU_PHOI, *ag}


def test_moi_phong_deu_duoc_xep_viec():
    ids = [k["id"] for k in B.KHAU]
    assert len(ids) == len(set(ids)) == 8 and sorted(B.THU_TU_XEP) == sorted(ids)
    assert [k["chang"] for k in B.KHAU] == [0] * 3 + [1] * 2 + [2] * 3  # mỗi chặng một dãy liền nhau; cảnh chia đều chiều ngang


# ── Trạng thái: thiếu hoặc cũ thì không bao giờ «đạt» ──
def test_du_so_moi_thi_dat(goc):
    assert set(_tt(goc).values()) == {"dat"}


def test_phong_hai_so_do_thieu_mot_thi_khong_dat(goc):
    (goc / "state/duyet-the-tuan.jsonl").unlink()
    (goc / "queue/tuan-2026-W52.md").unlink()
    assert _tt(goc)["dung_bang"] == "khong_do"
    _ghi(goc / f"state/{B.TEN_SO_DO}", {"luc": BG.isoformat(), "rut_bai": {"ma": 0, "luc": BG.isoformat()}})
    assert _tt(goc)["dong_bo"] == "khong_do"


def test_kho_trong_thi_khong_khau_nao_dat(tmp_path):
    assert set(_tt(tmp_path).values()) == {"khong_do"}


def test_so_cu_khong_thanh_dat(goc):
    sau = BG + timedelta(days=60)
    _viec(goc, luc=sau)
    assert "dat" not in _tt(goc, sau).values()


@pytest.mark.parametrize("hom", [None, BG - timedelta(days=3)])
def test_hom_viec_vang_hay_cu_khong_thanh_dat(goc, hom):
    (goc / "state/hom-viec.json").unlink() if hom is None else _viec(goc, luc=hom)
    assert "dat" not in _tt(goc).values()


def test_thieu_mot_khoa_la_chua_do_khong_phai_khong(goc):
    p = goc / "state/so-do-phu-van-de.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    del d["tong_hop"]["dem"]["toan_van"]["khong_do"]
    _ghi(p, d)
    assert _tt(goc)["toan_van"] == "khong_do"


def test_khong_do_cua_van_de_tinh_la_con_viec(goc):
    p = goc / "state/so-do-phu-van-de.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["tong_hop"]["dem"]["toan_van"] = _dem(2, 0, 1)
    _ghi(p, d)
    assert _tt(goc)["toan_van"] == "con_viec"


def test_ap_dung_dua_bai_da_rut_la_khan(goc):
    _ghi(goc / "state/doi-chieu-ba-noi.json", {"do_luc": BG.isoformat(), "bang": {"dem": {"dong_bo": 5, "rut_bai_con_apply": 1}}})
    assert _tt(goc)["rut_bai"] == "khan"


@pytest.mark.parametrize("ai,uu,du,mong", [("👤", 1, True, "can_quyet"), ("👤", 2, True, "cho_bac_si"), ("👤", 1, False, "con_viec"), ("🤖", 1, True, "con_viec")])
def test_viec_cho_doi_mau_phong(goc, ai, uu, du, mong):
    _viec(goc, {"ai": ai, "uu": uu, "viec": "3 thẻ", "loai": "TQ-04", "goi": {"bon_tru": {"san_sang_quyet": du}},
                "lenh": "python3 tools/kiem_nhat_quan_lien_bang.py"})
    assert _tt(goc)["tham_dinh"] == mong


def test_xep_viec():
    v = [{"ai": "👤", "uu": 2, "viec": "chủ đề chưa có PDF trong EndNote", "lenh": "x"},
         {"ai": "👤", "uu": 1, "viec": "[NTD-00] gói chưa đủ", "lenh": "endnote"},
         {"ai": "🤖", "uu": 1, "viec": "việc của hệ nghiên cứu", "lenh": "approve"}]
    ra = B.xep_viec({"viec": v})
    assert len(ra["toan_van"]) == 1 and ra["dong_bo"] == [] and len(ra["ngoai"]) == 1


@pytest.mark.parametrize("cron,mong", [("0 7 * * 1", "2026-12-28T07:00+07:00"), ("0 8 1-7 * */7", "2027-01-03T08:00+07:00"),
                                       ("0 9 * * 0", "2027-01-03T09:00+07:00"), ("*/5 * * * *", None)])
def test_ky_toi(cron, mong):
    assert B.ky_toi(cron, BG) == mong


# ── Quyền của bản đồ ──
def test_danh_muc_do_khong_co_lenh_ghi():
    cam = re.compile(r"--(ghi|ap-dung|duyet|goi-api|mo|sua|nap)|ghi_|nap_|ingest|sync_all|approve|manage_ledger|xuat_")
    for ten, lenh in B.VIEC_CHAY_NGAY.values():
        assert not cam.search(" ".join(lenh)), ten
        assert (REPO / lenh[0]).is_file()


def test_agent_duoc_giao_bi_chan_ghi_so(tmp_path):
    for c in ("ghi_vuot_qua_da_xet", "manage_ledger", "sync_all", "approve_gate", "api_khi_can"):
        assert f"Bash(*{c}*)" in B.GV.CAM
    assert {"Edit(EBM_MASTER/**)", "Edit(EBM-Dashboards/quyet-dinh-da-duyet.json)"} <= set(B.GV.CAM)
    assert any("ghi_duyet_the_tuan" in c for c in B.GV.CAM)
    assert B.GV.tep_nhat_ky(tmp_path).name == "giao-viec-3d-chung-cu.jsonl"


def test_ban_do_nghien_cuu_khong_bi_doi():
    goc_ = _nap("ban_do_3d_giao_viec", "_t_giao_viec_goc")
    assert not set(B.CAM_THEM) & set(goc_.CAM)
    assert "cập nhật chứng cứ" not in goc_.LOI_NEN and "cập nhật chứng cứ" in B.GV.LOI_NEN


# ── Trang ──
def test_trang_tu_chua(goc):
    t = B.dung_trang(B.dung_du_lieu(goc, bay_gio=BG))
    assert B.CHO_CANH not in t and "DU_LIEU_BAN_DO*/null" not in t and "Điều trị gút" in t
    khuon = B.MAU.read_text(encoding="utf-8") + B.CANH.read_text(encoding="utf-8")
    assert not re.search(r"https?://|<link|<script src|@import", khuon)
    assert "Mô phỏng. " in khuon and "Cần bác sĩ kiểm chứng" in khuon


def test_du_lieu_khong_thoat_khoi_script(goc):
    p = goc / "state/so-do-phu-van-de.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["van_de"][0]["hoi"] = "</script><script>alert(1)</script>"
    _ghi(p, d)
    assert "</script><script>alert(1)" not in B.dung_trang(B.dung_du_lieu(goc, bay_gio=BG))


def test_mau_trang_thai_co_du_chu():
    khuon, canh = B.MAU.read_text(encoding="utf-8"), B.CANH.read_text(encoding="utf-8")
    for s in ("khan", "can_quyet", "cho_bac_si", "con_viec", "so_cu", "khong_do", "dat"):
        assert f"--{s}:" in khuon and re.search(rf"MAU=\{{[^}}]*\b{s}:", canh) and re.search(rf"const TT=\{{[^}}]*\b{s}:", khuon)


# ── Máy chủ ──
@pytest.fixture()
def may(goc):
    m = B.tao_may_chu(goc)
    gia = goc / "claude_gia.py"  # đứng thay Claude thật: chốt mà hỏng thì chỉ chạy tệp rỗng này, không tốn token
    gia.write_text("", encoding="utf-8")
    m.giao.lenh = [sys.executable, str(gia)]
    threading.Thread(target=m.serve_forever, daemon=True).start()
    yield m
    m.shutdown()
    m.giao.dung_het()
    m.server_close()


def _goi(may, duong, than=None, **dau):
    c = http.client.HTTPConnection("127.0.0.1", may.server_address[1], timeout=20)
    try:
        c.request("GET" if than is None else "POST", duong, None if than is None else json.dumps(than).encode("utf-8"), dau)
        r = c.getresponse()
        return r.status, r.read().decode("utf-8"), dict(r.getheaders())
    finally:
        c.close()


def _ma(may):
    return re.search(r'"ma": ?"([\w-]{20,})"', _goi(may, "/")[1])[1]


def test_thieu_ma_phien_hay_sai_nguon_bi_tu_choi(may):
    assert may.server_address[0] == "127.0.0.1"
    assert _goi(may, "/trang-thai")[0] == 403
    assert _goi(may, "/viec", {"viec": "do_tuoi"})[0] == 403
    assert _goi(may, "/", Origin="http://la.example")[0] == 403
    assert _goi(may, "/", Host="la.example")[0] == 403
    assert _goi(may, "/trang-thai", **{"X-Ma-Phien": _ma(may)})[0] == 200


@pytest.mark.parametrize("duong,than", [("/viec", {"viec": "rm"}), ("/viec", {"viec": ["do_tuoi"]}), ("/viec", []), ("/giao", {"agent": "la", "loi": LOI}),
                                        ("/giao", {"agent": "ke-don-an-toan", "loi": LOI}), ("/giao", {"agent": "dieu-phoi-chung-cu", "study": "../x", "loi": LOI}),
                                        ("/giao", {"agent": "dieu-phoi-chung-cu", "study": "chu-de-khong-co", "loi": LOI}), ("/khac", {"a": 1})])
def test_yeu_cau_la_bi_tu_choi(may, duong, than):
    assert _goi(may, duong, than, **{"X-Ma-Phien": _ma(may)})[0] == 400


def test_giao_dieu_phoi_tong_theo_chu_de_co_that_thi_nhan(may):
    ma, than, _ = _goi(may, "/giao", {"agent": "dieu-phoi-chung-cu", "study": "gut", "loi": LOI}, **{"X-Ma-Phien": _ma(may)})
    assert ma == 202, than


def test_mach_can_ma_phien_va_chi_theo_van_de_co_that(may, monkeypatch):
    monkeypatch.setattr(B.MC, "dung_mach", lambda goc, v, muc=None: {"cd": v["khoa"], "muc": muc})
    assert _goi(may, "/mach?cd=gut")[0] == 403
    d = {"X-Ma-Phien": _ma(may)}
    ma, than, _ = _goi(may, "/mach?cd=gut&muc=ITEM-02", **d)
    assert ma == 200 and json.loads(than) == {"cd": "gut", "muc": "ITEM-02"}
    for la in ("/mach?cd=..%2Fx", "/mach?cd=", "/mach?muc=ITEM-01"):
        assert _goi(may, la, **d)[0] == 404


def test_mo_bang_chi_trong_danh_sach_va_trong_hop_cat(may):
    ma, than, dau = _goi(may, "/bang/WebDashboard_gut.html")
    assert ma == 200 and "bảng gút" in than
    csp = dau["Content-Security-Policy"]
    assert csp.startswith("sandbox") and "allow-same-origin" not in csp
    for la in ("watchlist.json", "..%2Fstate%2Fhom-viec.json", "../state/hom-viec.json"):
        assert _goi(may, "/bang/" + la)[0] == 404
