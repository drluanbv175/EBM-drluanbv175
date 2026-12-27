"""Nguồn chứng cứ `active` mà lâu không quét phải hiện ra (22/12/2026).

Ca thật: SRC-016 («EMA + MHRA») và SRC-020 (Bộ Y tế) khai nhịp tuần, mốc 09/11/2026, tới 22/12 im 43 ngày mà
`sources_health.py` in «active khoẻ», mã 0; EMA thì chưa từng được quét vì mục gộp chỉ đọc trang MHRA.
Mọi ca chạy trên cây giả trong tmp_path, không gọi mạng.
"""
from __future__ import annotations

import importlib.util
import json
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
NAY = date.today()


class _NgayGhim(date):
    """Đồng hồ của công cụ ghim vào NAY. NAY tính lúc NẠP tệp còn `main()` hỏi ngày lúc CHẠY, nên lượt chạy vắt qua nửa
    đêm lệch một ngày (CI Windows 27/12/2026, 23:58 tới 00:14 UTC: chờ «im 43 ngày», công cụ in «im 44 ngày»)."""

    @classmethod
    def today(cls):
        return NAY


def _nap(ten: str):
    spec = importlib.util.spec_from_file_location(f"{ten}_qua_han_test", GOC / "tools" / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _truoc(n: int) -> str:
    return (NAY - timedelta(days=n)).isoformat()


def _muc(sid="SRC-020", moc=None, nhip="monthly", **k) -> dict:
    return {"id": sid, "name": f"{sid} — thử", "status": "active", "access": "html-watch", "scan_frequency": nhip,
            "endpoint_or_url": "https://vi.du", "domain": ["thử"], "last_success_at": moc, **k}


@pytest.fixture
def cay(tmp_path, monkeypatch):
    """Cây máy thật giả: có gốc dữ liệu ngoài git (engine + CSDL), sổ nguồn riêng."""
    sh = _nap("sources_health")
    monkeypatch.setattr(sh, "date", _NgayGhim)
    (tmp_path / "data").mkdir()
    db = tmp_path / "medical-ebm-automation" / "data" / "medical_ebm.db"
    db.parent.mkdir(parents=True)
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE source_log (run_at TEXT, source TEXT, record_count INT, status TEXT, mode TEXT)")
    con.commit()
    con.close()
    monkeypatch.setattr(sh, "GOC", tmp_path)
    monkeypatch.setattr(sh, "SO", tmp_path / "data" / "sources.json")
    monkeypatch.setattr(sh, "_goc_engine", lambda: tmp_path / "medical-ebm-automation")
    monkeypatch.setattr(sh, "la_ban_sao_tran", lambda: False)
    monkeypatch.setattr(sh, "la_phien_cloud", lambda: False)
    sh.db_thu = db

    def ghi(*dong):
        with sqlite3.connect(db) as c:
            c.executemany("INSERT INTO source_log VALUES (?,?,?,?,?)", dong)
    sh.ghi_log = ghi

    def chay(muc, *co):
        sh.SO.write_text(json.dumps({"updated": "x", "sources": muc}, ensure_ascii=False), encoding="utf-8")
        monkeypatch.setattr(sys, "argv", ["sources_health", "--khong-mang", *co])
        return sh.main()
    sh.chay = chay
    return sh


@pytest.mark.parametrize("nhip,ngay,qua", [("monthly", 38, False), ("monthly", 39, True), ("weekly", 10, False),
                                           ("weekly", 11, True), ("quarterly", 106, False), ("quarterly", 107, True),
                                           ("ad-hoc", 900, False)])
def test_han_theo_nhip(nhip, ngay, qua):
    assert bool(_nap("sources_health").qua_han(_muc(moc=_truoc(ngay), nhip=nhip), NAY)) is qua


@pytest.mark.parametrize("k", [{"status": "not-covered"}, {"status": "degraded"}, {"access": "manual"}])
def test_khong_xet_nguon_khong_active_hay_nhap_tay(k):
    assert _nap("sources_health").qua_han(_muc(moc=None, **k), NAY) is None


def test_active_chua_tung_chay_hoac_moc_hong_la_qua_han():
    sh = _nap("sources_health")
    assert "CHƯA có lần chạy" in sh.qua_han(_muc(moc=None), NAY)
    assert "không đọc được" in sh.qua_han(_muc(moc="hôm qua"), NAY)


def test_qua_han_thi_bao_do_ma_1_va_khong_doi_nhan_active(cay, capsys):
    assert cay.chay([_muc("SRC-010", _truoc(43))], "--im-khi-on") == 1
    ra = capsys.readouterr().out
    assert "🔴" in ra and "1 QUÁ HẠN CHẠY" in ra and "im 43 ngày" in ra and "giam_sat_to_chuc.py" in ra
    assert json.loads(cay.SO.read_text(encoding="utf-8"))["sources"][0]["status"] == "active"    # chưa chạy ≠ hỏng


def test_con_han_thi_im_va_ma_0(cay, capsys):
    assert cay.chay([_muc("SRC-010", _truoc(20))], "--im-khi-on") == 0
    assert capsys.readouterr().out == ""


def test_moc_lay_tu_luot_engine_that(cay):
    """Engine quét hôm qua thì sổ tự tươi, không chờ ai sửa tay; lượt lỗi/mock/bỏ qua không tính."""
    cay.ghi_log((_truoc(1) + " 08:00:00", "feed_kcb_vn", 0, "ok", "live"))
    assert cay.chay([_muc("SRC-020", _truoc(43))]) == 0
    assert json.loads(cay.SO.read_text(encoding="utf-8"))["sources"][0]["last_success_at"] == _truoc(1)


@pytest.mark.parametrize("trang_thai,che_do", [("error", "live"), ("skipped", "live"), ("mock", "mock"), ("ok", "mock")])
def test_luot_khong_thu_hoach_khong_lam_tuoi_so(cay, trang_thai, che_do):
    cay.ghi_log((_truoc(1), "feed_kcb_vn", 3, trang_thai, che_do))
    assert cay.chay([_muc("SRC-020", _truoc(43))]) == 1


def test_muc_gop_lay_moc_cu_nhat_va_doi_du_thanh_phan(cay):
    cay.ghi_log((_truoc(1), "feed_fda_medwatch", 1, "ok", "live"), (_truoc(2), "feed_fda_recalls", 1, "degraded", "live"))
    assert cay.moc_engine("SRC-054") is None                                  # DSC chưa chạy ⇒ không được coi là đủ
    cay.ghi_log((_truoc(60), "feed_fda_dsc", 1, "ok", "live"))
    assert cay.moc_engine("SRC-054") == _truoc(60)


def test_moc_engine_cu_hon_khong_keo_lui_so(cay):
    cay.ghi_log((_truoc(50), "feed_mhra_dsu", 1, "ok", "live"))
    assert cay.chay([_muc("SRC-016", _truoc(3), access="rss")]) == 0
    assert json.loads(cay.SO.read_text(encoding="utf-8"))["sources"][0]["last_success_at"] == _truoc(3)


def test_csdl_vang_la_khong_biet_khong_phai_tuoi(cay):
    cay.db_thu.unlink()
    assert cay.moc_engine("SRC-020") is None and cay.chay([_muc("SRC-020", _truoc(43))]) == 1


def test_ban_sao_tran_chi_noi_theo_so_khong_doi_ma_thoat(cay, monkeypatch, capsys):
    monkeypatch.setattr(cay, "la_ban_sao_tran", lambda: True)
    assert cay.chay([_muc("SRC-010", _truoc(43))]) == 0
    ra = capsys.readouterr().out
    assert "THEO SỔ" in ra and "QUÁ HẠN CHẠY" not in ra


def test_bang_viec_gop_theo_lenh_va_uu_tien_an_toan_thuoc(cay):
    td = _nap("tu_de_xuat_viec")
    cay.chay([_muc("SRC-020", _truoc(43)), _muc("SRC-053", None, access="api", domain=["an toàn thuốc"]),
              _muc("SRC-010", _truoc(120), nhip="quarterly"), _muc("SRC-011", _truoc(5))])
    ra = td.giac_quan_nguon_qua_han(cay, NAY)
    assert [(u, n, lenh.split()[1]) for u, n, _, lenh in ra] == [
        (1, "🛎", "medical-ebm-automation/scripts/weekly_safety.sh"), (2, "🛎", "tools/giam_sat_to_chuc.py")]
    assert "2 nguồn chứng cứ QUÁ HẠN" in ra[0][2] and "SRC-053" in ra[0][2] and "SRC-011" not in ra[1][2]


def test_bang_viec_khong_doc_duoc_so_la_giac_quan_chet(cay):
    td = _nap("tu_de_xuat_viec")
    cay.SO.write_text("{hỏng", encoding="utf-8")
    truoc = len(td._GIAC_QUAN_CHET)
    assert td.giac_quan_nguon_qua_han(cay, NAY) == [] and len(td._GIAC_QUAN_CHET) == truoc + 1


def test_bang_viec_tu_nap_cong_cu_that():
    """Đường chạy thật (không tiêm `sh`) không được gãy; cây trần ⇒ giác quan chết, có dữ liệu ⇒ danh sách."""
    td = _nap("tu_de_xuat_viec")
    chay_truoc, chet_truoc = td._SO_GIAC_QUAN["chay"], len(td._GIAC_QUAN_CHET)
    ra = td.giac_quan_nguon_qua_han()
    assert td._SO_GIAC_QUAN["chay"] == chay_truoc + 1
    if _nap("sources_health").la_ban_sao_tran():
        assert ra == [] and "bản sao git trần" in td._GIAC_QUAN_CHET[chet_truoc]


def test_so_that_tach_ema_khoi_mhra_va_moi_nguon_engine_co_muc():
    so = {s["id"]: s for s in json.loads((GOC / "data" / "sources.json").read_text(encoding="utf-8"))["sources"]}
    sh = _nap("sources_health")
    assert set(sh.NGUON_ENGINE) <= set(so)
    assert "EMA" not in so["SRC-016"]["name"] and so["SRC-053"]["org"] == "EMA" and so["SRC-054"]["org"] == "FDA"
    # 22/12/2026 bác sĩ đưa lại nhịp TUẦN (weekly_safety.sh chạy live-update cho mọi nguồn engine) ⇒ nguồn im quá một tuần phải lộ ra
    assert {so[k]["scan_frequency"] for k in sh.NGUON_ENGINE} == {"weekly"} and "SRC-055" in sh.NGUON_ENGINE
