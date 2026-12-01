#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt quyết định đã duyệt lần theo BẢN THAY khi bước loại trùng dời file cũ (ca thật 30/11/2026).

Ca thật: `EBM_MASTER/tools/dedupe.py` (chạy trong sync_all 30/11) dời 18 dashboard bản cũ có cùng
bộ PMID với bản nối tiếp vào `EBM_MASTER/BACKUPS/duplicates_20261130/`. Sổ
`quyet-dinh-da-duyet.json` vẫn ghi tên cũ ⇒ 179/284 quyết định của bác sĩ rơi về ⚪ «FILE không
còn» — chốt chống tái phạm mù đúng ở phần lớn sổ. Bản vá: tìm bản sao loại trùng → bản thay cùng
danh tính → mục tương ứng (neo pmid/doi/url, rỗng thì tiêu đề; nhiều ứng viên thì cùng ITEM id) →
so kỳ vọng trên bản thay. Không xác định duy nhất ⇒ ⚪, không bao giờ ✓ đoán.

Ngoại tuyến, dữ liệu giả: `_nap_vd`/`_nap_dd` được thay bằng bản giả (dedupe.py và
verify_dashboard.py nằm ngoài git) — gọi THẲNG `kiem()`, không grep mã nguồn.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kiem_quyet_dinh_da_duyet as kqd  # noqa: E402


class _VD:
    """verify_dashboard giả: «khối DATA» là JSON {"idv":…, "items":[…]} ghi thẳng trong file."""

    @staticmethod
    def extract_data_block(text: str) -> str:
        return text

    @staticmethod
    def split_items(blk: str):
        return json.loads(blk)["items"]

    @staticmethod
    def field(item: dict, key: str):
        return item.get(key)


class _DD:
    """dedupe giả: danh tính = trường "idv" trong file; ngày phiên bản = cụm _YYYYMMDD cuối tên."""

    @staticmethod
    def identity(path: str):
        try:
            return json.loads(Path(path).read_text(encoding="utf-8")).get("idv")
        except Exception:  # noqa: BLE001
            return None

    @staticmethod
    def ngay_phien_ban(fn: str) -> int:
        m = re.findall(r"_(\d{8})(?=[_.])", Path(fn).name)
        return int(m[-1]) if m else 0

    @staticmethod
    def is_default_skin(fn: str) -> bool:
        return "_DarkAnalyst" not in fn


CU = "WebDashboard_EBM_VanDeCuThe_X_20261106.html"
MOI = "WebDashboard_EBM_VanDeCuThe_X_20261114.html"


def _ghi(p: Path, idv: str, items: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"idv": idv, "items": items}, ensure_ascii=False), encoding="utf-8", newline="\n")


def _dung(tmp_path: Path, quyet_dinh: list[dict], items_cu: list[dict] | None, ban_thay: dict[str, list[dict]],
          idv_thay: str = "PMIDS::1,2") -> tuple[Path, Path, Path]:
    dash = tmp_path / "EBM-Dashboards"
    dash.mkdir()
    hub = tmp_path / "EBM_MASTER"
    if items_cu is not None:
        _ghi(hub / "BACKUPS" / "duplicates_20261130" / f"EBM-Dashboards__{CU}", "PMIDS::1,2", items_cu)
    for ten, items in ban_thay.items():
        _ghi(dash / ten, idv_thay, items)
    so = tmp_path / "so.json"
    so.write_text(json.dumps({"quyet_dinh": quyet_dinh}, ensure_ascii=False), encoding="utf-8", newline="\n")
    return so, dash, hub


@pytest.fixture(autouse=True)
def _gia(monkeypatch):
    monkeypatch.setattr(kqd, "_nap_vd", lambda: _VD)
    monkeypatch.setattr(kqd, "_nap_dd", lambda hub: _DD)


def _qd(item="ITEM-01", pmid="1", **kv):
    d = {"file": CU, "item": item, "ky_vong": kv or {"decision": "consider"}, "duyet": "2026-11-08", "ly_do": "x"}
    if pmid is not None:
        d["pmid"] = pmid
    return d


A = {"id": "ITEM-01", "pmid": "1", "title": "A", "decision": "consider"}
B = {"id": "ITEM-02", "pmid": "2", "title": "B", "decision": "apply"}


def test_khong_co_ban_sao_van_bao_file_khong_con(tmp_path):
    so, dash, hub = _dung(tmp_path, [_qd()], None, {})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert (khop, lech) == ([], []) and len(mu) == 1 and "FILE không còn" in mu[0]


def test_ban_thay_giu_quyet_dinh_la_khop(tmp_path):
    so, dash, hub = _dung(tmp_path, [_qd()], [A, B], {MOI: [A, B]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert lech == [] and mu == [] and len(khop) == 1 and f"bản thay {MOI}" in khop[0]


def test_ban_thay_lat_quyet_dinh_la_tai_pham(tmp_path):
    so, dash, hub = _dung(tmp_path, [_qd()], [A, B], {MOI: [dict(A, decision="apply"), B]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert khop == [] and mu == [] and len(lech) == 1 and "decision='apply'" in lech[0]


def test_danh_so_lai_van_theo_neo_pmid(tmp_path):
    """Bản nối tiếp đánh số lại ITEM: mục PMID 1 thành ITEM-05 — vẫn tìm đúng theo neo."""
    so, dash, hub = _dung(tmp_path, [_qd()], [A, B], {MOI: [dict(B, id="ITEM-01"), dict(A, id="ITEM-05")]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert lech == [] and mu == [] and khop[0].endswith("ITEM-05")


def test_khong_pmid_neo_theo_url_va_uu_tien_cung_id(tmp_path):
    g1 = {"id": "ITEM-01", "pmid": "", "url": "https://fda.gov/x", "title": "T1", "decision": "apply"}
    g2 = {"id": "ITEM-02", "pmid": "", "url": "https://fda.gov/x", "title": "T2", "decision": "consider"}
    so, dash, hub = _dung(tmp_path, [_qd(pmid=None, decision="apply")], [g1, g2], {MOI: [g2, g1]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert lech == [] and mu == [] and khop[0].endswith("ITEM-01")


def test_cung_nguon_cung_tieu_de_thi_cung_id_quyet(tmp_path):
    """Một guideline sinh nhiều mục cùng pmid + cùng tiêu đề: chỉ ITEM id phân biệt được."""
    g1 = {"id": "ITEM-01", "pmid": "1", "title": "KDIGO", "decision": "consider"}
    g2 = {"id": "ITEM-02", "pmid": "1", "title": "KDIGO", "decision": "apply"}
    so, dash, hub = _dung(tmp_path, [_qd()], [g1, g2], {MOI: [g2, g1]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert lech == [] and mu == [] and khop[0].endswith("ITEM-01")


def test_nhieu_ung_vien_khong_duy_nhat_la_khong_kiem_duoc(tmp_path):
    """Hai mục cùng nguồn + cùng tiêu đề, không mục nào giữ ITEM id ⇒ ⚪, không đoán ✓."""
    g = {"id": "ITEM-01", "pmid": "1", "title": "A", "decision": "consider"}
    so, dash, hub = _dung(tmp_path, [_qd()], [g, B],
                          {MOI: [dict(g, id="ITEM-07"), dict(g, id="ITEM-08", decision="apply"), B]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert (khop, lech) == ([], []) and "không xác định duy nhất" in mu[0]


def test_khong_con_ban_cung_bo_nguon(tmp_path):
    so, dash, hub = _dung(tmp_path, [_qd()], [A, B], {MOI: [A, B]}, idv_thay="PMIDS::9")
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert (khop, lech) == ([], []) and "không còn bản cùng bộ nguồn" in mu[0]


def test_khong_nap_duoc_dedupe_thi_khong_kiem_duoc(tmp_path, monkeypatch):
    monkeypatch.setattr(kqd, "_nap_dd", lambda hub: None)
    so, dash, hub = _dung(tmp_path, [_qd()], [A, B], {MOI: [A, B]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert (khop, lech) == ([], []) and "không nạp được dedupe.py" in mu[0]


def test_chon_ban_thay_moi_nhat_va_da_mac_dinh(tmp_path):
    """Hai bản cùng danh tính: chọn ngày phiên bản mới nhất, bỏ da Dark Analyst — đúng luật dedupe."""
    cu_hon = "WebDashboard_EBM_VanDeCuThe_X_20261110.html"
    toi = "WebDashboard_EBM_VanDeCuThe_X_20261120_DarkAnalyst.html"
    so, dash, hub = _dung(tmp_path, [_qd()], [A, B], {
        cu_hon: [dict(A, decision="apply"), B], MOI: [A, B], toi: [dict(A, decision="apply"), B]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert lech == [] and mu == [] and f"bản thay {MOI}" in khop[0]


def test_muc_bien_mat_khoi_ban_sao(tmp_path):
    so, dash, hub = _dung(tmp_path, [_qd(item="ITEM-09", pmid=None)], [A, B], {MOI: [A, B]})
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert (khop, lech) == ([], []) and "bản sao loại trùng" in mu[0]


def test_muc_da_duyet_bi_bo_khoi_ban_thay(tmp_path):
    so, dash, hub = _dung(tmp_path, [_qd()], [A, B], {MOI: [B]}, idv_thay="PMIDS::1,2")
    khop, lech, mu = kqd.kiem(so, dash, hub)
    assert (khop, lech) == ([], []) and "không còn trong bản thay" in mu[0]


def test_file_con_nguyen_van_theo_luat_cu(tmp_path):
    """File nêu trong sổ còn ⇒ đi đúng đường cũ, không đụng BACKUPS."""
    dash = tmp_path / "EBM-Dashboards"
    _ghi(dash / CU, "PMIDS::1,2", [dict(A, decision="apply"), B])
    so = tmp_path / "so.json"
    so.write_text(json.dumps({"quyet_dinh": [_qd()]}), encoding="utf-8", newline="\n")
    khop, lech, mu = kqd.kiem(so, dash, tmp_path / "EBM_MASTER")
    assert khop == [] and mu == [] and len(lech) == 1


def test_hop_dong_voi_dedupe_that_trong_git(tmp_path, monkeypatch):
    """`_nap_dd` đọc dedupe.py THẬT (nguồn git sync/ebm-master-tools/) — giao diện và luật danh tính
    phải đúng như chốt giả định: cùng bộ PMID ⇒ cùng danh tính; ngày phiên bản từ tên; da Dark Analyst."""
    monkeypatch.undo()
    hub = tmp_path / "EBM_MASTER"
    (hub / "tools").mkdir(parents=True)
    goc = Path(__file__).resolve().parents[1] / "sync" / "ebm-master-tools" / "dedupe.py"
    (hub / "tools" / "dedupe.py").write_bytes(goc.read_bytes())
    dd = kqd._nap_dd(hub)
    assert dd is not None
    a, b = tmp_path / "a.html", tmp_path / "b.html"
    a.write_text("pmid: '2', pmid: '1'", encoding="utf-8")
    b.write_text("pmid: \"1\" pmid: '2' pmid: '1'", encoding="utf-8")
    assert dd.identity(str(a)) == dd.identity(str(b)) == "PMIDS::1,2"
    assert dd.ngay_phien_ban(MOI) == 20261114 and dd.ngay_phien_ban("x.html") == 0
    assert dd.is_default_skin(MOI) and not dd.is_default_skin("X_20261120_DarkAnalyst.html")
    assert kqd._nap_dd(tmp_path / "khong-co") is None
