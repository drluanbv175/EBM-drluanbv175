# -*- coding: utf-8 -*-
"""Hồi quy GOM + loại trùng của sync_all/dedupe (nguồn sync/ebm-master-tools/) — 30/11/2026.

Ca thật: bước loại trùng dời Orlistat_20260612 khỏi EBM-Dashboards/ (đã có bản nối tiếp 20261020 cùng
bộ PMID, mang quyết định bác sĩ đã duyệt). Lượt sync kế tiếp, GOM chỉ hỏi «tên này có trong staging
chưa» ⇒ chép lại bản CŨ từ hub cũ ⇒ mtime mới ⇒ loại trùng (chọn theo mtime) GIỮ bản cũ và dời bản
20261020 vào BACKUPS. Bộ test này khoá cả hai mắt xích: dedupe chọn theo NGÀY PHIÊN BẢN trong tên,
không đè bản sao lưu; GOM không chép bản đã có phiên bản thay. Mọi thứ dựng trong tmp_path.
"""
from __future__ import annotations

import importlib.util
import os
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
NGUON = REPO / "sync" / "ebm-master-tools"

ORL_CU = "WebDashboard_EBM_AnToanThuoc_Orlistat_20260612.html"
ORL_MOI = "WebDashboard_EBM_AnToanThuoc_Orlistat_AKI_FDA_20261020.html"
PMID_ORL = ("11111111", "22222222")


def _nap(ten: str, monkeypatch):
    """Nạp module nguồn bằng importlib (sync_all import ledger_ids nằm cùng thư mục)."""
    monkeypatch.syspath_prepend(str(NGUON))
    spec = importlib.util.spec_from_file_location("_test_%s_20261130" % ten, NGUON / ("%s.py" % ten))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture()
def dd(monkeypatch):
    return _nap("dedupe", monkeypatch)


@pytest.fixture()
def sa(monkeypatch):
    return _nap("sync_all", monkeypatch)


def _dash(pmids, question="Orlistat AKI") -> str:
    items = ",".join("{id:'ITEM-%02d', pmid:'%s'}" % (i + 1, p) for i, p in enumerate(pmids))
    return ("<script>const DATA = {meta:{question:'%s'}, items:[%s]};\n// HẾT KHỐI DATA\n</script>\n"
            % (question, items))


def _ghi(p: Path, text: str, mtime: float | None = None) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    if mtime is not None:
        os.utime(p, (mtime, mtime))
    return p


# ---------------------------------------------------------------- dedupe.py


@pytest.mark.parametrize("ten, mong", [
    ("WebDashboard_EBM_X_20260612.html", 20260612),
    ("WebDashboard_EBM_X_20260612_DarkAnalyst.html", 20260612),
    ("WebDashboard_EBM_X_20260612_20261020.html", 20261020),   # cụm CUỐI là phiên bản
    ("WebDashboard_EBM_X.html", 0),
    ("WebDashboard_EBM_X_2026061.html", 0),                    # 7 chữ số không phải ngày
])
def test_ngay_phien_ban_lay_cum_cuoi_trong_ten(dd, ten, mong):
    assert dd.ngay_phien_ban(ten) == mong


def test_dedupe_giu_ban_ngay_moi_nhat_du_mtime_cu_hon(dd, tmp_path):
    """Tái hiện ca Orlistat: bản CŨ vừa được chép lại (mtime mới nhất) không được thắng bản 20261020."""
    thu_muc = tmp_path / "EBM-Dashboards"
    cach_ly = tmp_path / "BACKUPS" / "duplicates_20261130"
    bay_gio = time.time()
    _ghi(thu_muc / ORL_MOI, _dash(PMID_ORL), mtime=bay_gio - 40 * 86400)
    _ghi(thu_muc / ORL_CU, _dash(PMID_ORL), mtime=bay_gio)
    da_doi = dd.dedupe_folder(str(thu_muc), str(cach_ly))
    assert da_doi == [("EBM-Dashboards", ORL_CU, ORL_MOI)]
    assert (thu_muc / ORL_MOI).exists()
    assert not (thu_muc / ORL_CU).exists()
    assert (cach_ly / ("EBM-Dashboards__" + ORL_CU)).exists()


def test_dedupe_cung_ngay_thi_mtime_phan_xu(dd, tmp_path):
    thu_muc = tmp_path / "EBM-Dashboards"
    bay_gio = time.time()
    _ghi(thu_muc / "WebDashboard_EBM_A_20261020.html", _dash(PMID_ORL), mtime=bay_gio - 3600)
    _ghi(thu_muc / "WebDashboard_EBM_B_20261020.html", _dash(PMID_ORL), mtime=bay_gio)
    dd.dedupe_folder(str(thu_muc), str(tmp_path / "q"))
    assert sorted(os.listdir(thu_muc)) == ["WebDashboard_EBM_B_20261020.html"]


def test_dedupe_van_uu_tien_ban_ew_hon_dark_analyst(dd, tmp_path):
    thu_muc = tmp_path / "EBM-Dashboards"
    _ghi(thu_muc / "WebDashboard_EBM_X_20261001.html", _dash(PMID_ORL))
    _ghi(thu_muc / "WebDashboard_EBM_X_20261101_DarkAnalyst.html", _dash(PMID_ORL))
    dd.dedupe_folder(str(thu_muc), str(tmp_path / "q"))
    assert sorted(os.listdir(thu_muc)) == ["WebDashboard_EBM_X_20261001.html"]


def test_dedupe_khong_de_ban_sao_luu_cung_ten(dd, tmp_path):
    """Lượt loại trùng thứ hai cùng ngày không được đè bản đã cách ly trước đó."""
    thu_muc = tmp_path / "EBM-Dashboards"
    cach_ly = tmp_path / "q"
    _ghi(cach_ly / ("EBM-Dashboards__" + ORL_CU), "ban sao luu luot truoc\n")
    _ghi(thu_muc / ORL_MOI, _dash(PMID_ORL))
    _ghi(thu_muc / ORL_CU, _dash(PMID_ORL))
    dd.dedupe_folder(str(thu_muc), str(cach_ly))
    goc = cach_ly / ("EBM-Dashboards__" + ORL_CU)
    lan2 = cach_ly / ("EBM-Dashboards__" + ORL_CU[:-len(".html")] + ".lan2.html")
    assert goc.read_text(encoding="utf-8") == "ban sao luu luot truoc\n"
    assert "const DATA" in lan2.read_text(encoding="utf-8")


# ---------------------------------------------------------------- sync_all.ly_do_khong_gom


@pytest.fixture()
def cay(tmp_path):
    """staging (EBM-Dashboards/) có bản nối tiếp 20261020; hub có thư mục BACKUPS rỗng."""
    staging = tmp_path / "Claude AI" / "EBM-Dashboards"
    hub = tmp_path / "EBM_MASTER"
    _ghi(staging / ORL_MOI, _dash(PMID_ORL))
    (hub / "BACKUPS").mkdir(parents=True)
    return staging, hub


def _ly_do(sa, dd, p, staging, hub):
    chi_muc = sa._chi_muc_danh_tinh(str(staging), dd)
    return sa.ly_do_khong_gom(str(p), chi_muc, dd, staging=str(staging), hub=str(hub))


@pytest.mark.parametrize("ten_sao_luu", [
    "EBM-Dashboards__WebDashboard_EBM_Khac_20260101.html",
    "EBM-Dashboards__WebDashboard_EBM_Khac_20260101.lan2.html",
])
def test_khong_gom_ten_da_bi_loai_trung_khoi_staging(sa, dd, cay, tmp_path, ten_sao_luu):
    staging, hub = cay
    _ghi(hub / "BACKUPS" / "duplicates_20261130" / ten_sao_luu, "x\n")
    ung_vien = _ghi(tmp_path / "ngoai" / "WebDashboard_EBM_Khac_20260101.html", _dash(("999",)))
    assert "loại trùng" in _ly_do(sa, dd, ung_vien, staging, hub)


def test_ban_sao_luu_cua_thu_muc_khac_khong_chan_gom(sa, dd, cay, tmp_path):
    """Chỉ tên bị loại khỏi CHÍNH staging mới chặn; bản cách ly từ WEB_DASHBOARDS/ thì không."""
    staging, hub = cay
    _ghi(hub / "BACKUPS" / "duplicates_20261130" / "WEB_DASHBOARDS__WebDashboard_EBM_Khac_20260101.html", "x\n")
    ung_vien = _ghi(tmp_path / "ngoai" / "WebDashboard_EBM_Khac_20260101.html", _dash(("999",)))
    assert _ly_do(sa, dd, ung_vien, staging, hub) == ""


@pytest.mark.parametrize("ten, bi_chan", [
    (ORL_CU, True),                                               # cũ hơn bản trong staging
    ("WebDashboard_EBM_AnToanThuoc_Orlistat_Ban2_20261020.html", True),   # cùng ngày ⇒ không cũ hơn
    ("WebDashboard_EBM_AnToanThuoc_Orlistat_20261101.html", False),       # mới hơn ⇒ vẫn gom
])
def test_khong_gom_khi_staging_co_cung_bo_nguon_khong_cu_hon(sa, dd, cay, tmp_path, ten, bi_chan):
    staging, hub = cay
    ung_vien = _ghi(tmp_path / "ngoai" / ten, _dash(PMID_ORL))
    ly_do = _ly_do(sa, dd, ung_vien, staging, hub)
    assert ("cùng bộ nguồn" in ly_do) is bi_chan
    if not bi_chan:
        assert ly_do == ""


def test_bo_nguon_khac_van_duoc_gom(sa, dd, cay, tmp_path):
    staging, hub = cay
    ung_vien = _ghi(tmp_path / "ngoai" / "WebDashboard_EBM_ChuDeKhac_20260101.html", _dash(("333", "444")))
    assert _ly_do(sa, dd, ung_vien, staging, hub) == ""


@pytest.mark.parametrize("co_dd, co_chi_muc", [(False, True), (True, False), (False, False)])
def test_khong_nap_duoc_dedupe_thi_khong_gom(sa, dd, cay, tmp_path, co_dd, co_chi_muc):
    staging, hub = cay
    ung_vien = _ghi(tmp_path / "ngoai" / "WebDashboard_EBM_ChuDeKhac_20260101.html", _dash(("333",)))
    ly_do = sa.ly_do_khong_gom(str(ung_vien), {} if co_chi_muc else None, dd if co_dd else None,
                               staging=str(staging), hub=str(hub))
    assert "fail-closed" in ly_do


# ---------------------------------------------------------------- sync_all.harvest (tích hợp)


@pytest.fixture()
def nha(sa, cay, tmp_path, monkeypatch):
    """HOME giả + staging/hub giả; cổng liêm chính coi như PASS (nó có test riêng)."""
    staging, hub = cay
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))
    monkeypatch.setattr(sa, "STAGING", str(staging))
    monkeypatch.setattr(sa, "HUB", str(hub))
    monkeypatch.setattr(sa, "_passes_offline_gate", lambda p, online=False: True)
    hub_cu = home / "Cập nhật hướng dẫn điều trị" / "EBM_MASTER" / "WEB_DASHBOARDS"
    return staging, home, hub_cu


def test_harvest_khong_chep_lai_ban_cu_orlistat_nhung_van_gom_ban_moi(sa, nha, capsys):
    staging, home, hub_cu = nha
    _ghi(hub_cu / ORL_CU, _dash(PMID_ORL))
    moi = "WebDashboard_EBM_VanDeCuThe_ChuDeMoi_20261130.html"
    _ghi(home / "Downloads" / moi, _dash(("55555555",), question="Chu de moi"))
    assert sa.harvest() == 1
    assert not (staging / ORL_CU).exists()
    assert (staging / moi).exists()
    assert "không gom " + ORL_CU in capsys.readouterr().out


def test_harvest_so_ca_voi_ban_vua_gom_trong_cung_luot(sa, nha, capsys):
    """Hai ứng viên cùng bộ nguồn trong MỘT lượt: gom bản mới, bản cũ đến sau phải bị chặn."""
    staging, home, hub_cu = nha
    pmid = ("77777777",)
    moi = "WebDashboard_EBM_ChuDeC_20261020.html"
    cu = "WebDashboard_EBM_ChuDeC_20260612.html"
    _ghi(hub_cu / moi, _dash(pmid, question="C"))           # «Cập nhật…» xếp trước «Downloads»
    _ghi(home / "Downloads" / cu, _dash(pmid, question="C"))
    assert sa.harvest() == 1
    assert (staging / moi).exists()
    assert not (staging / cu).exists()
    assert "không gom " + cu in capsys.readouterr().out
