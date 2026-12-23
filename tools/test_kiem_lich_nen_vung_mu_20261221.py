# -*- coding: utf-8 -*-
"""Chốt VÙNG MÙ của cảm biến lịch nền (21/12/2026).

Gốc: tác vụ `ebm-thu-moi-hoi-thao-tuan` (bác sĩ lập 14/12) đang BẬT trong app nhưng không có trong
`sync/lich-nen-ky-vong.json` và không có nguồn git — lượt 21/12 «stopped» giữa chừng mà không cảm biến nào báo.
Đồng thời bản kiểm 21/12 đếm thư mục bản chạy (29, gồm xác tác vụ đã xoá) thay vì sổ app (8 tác vụ, 6 bật định kỳ).
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]


def _nap(ten: str):
    spec = importlib.util.spec_from_file_location(f"_{ten}_vm", GOC / "tools" / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


klm = _nap("kiem_lich_nen")
HOM_NAY = dt.datetime(2026, 12, 21, 21, 0)


def _goc_co_nguon(tmp_path: Path, *ma: str) -> Path:
    for m in ma:
        d = tmp_path / "sync" / "scheduled-tasks" / m
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
    return tmp_path


def _kiem(goc: Path, so_khai: dict, tac_vu: dict) -> dict:
    return klm.kiem(hom_nay=HOM_NAY, so_khai=so_khai, goc=goc, ban_chay=goc / "khong-co",
                    cau_hinh_app={}, tac_vu_trong_app=tac_vu)


def _muc(kq: dict) -> list[tuple[str, str, int]]:
    return sorted((p["id"], p["muc"], p["uu"]) for p in kq["phat_hien"])


def test_tac_vu_bat_dinh_ky_chua_khai_la_vung_mu(tmp_path):
    goc = _goc_co_nguon(tmp_path, "a")
    kq = _kiem(goc, {"tac_vu": []}, {"a": {"bat": True, "cron": "0 20 * * 0"}})
    assert _muc(kq) == [("a", "vung_mu", 1)]


def test_khai_khong_canh_kem_ly_do_thi_khong_bao(tmp_path):
    goc = _goc_co_nguon(tmp_path, "a")
    kq = _kiem(goc, {"tac_vu": [], "khong_canh": {"a": "tác vụ thử, bác sĩ tự theo dõi"}},
               {"a": {"bat": True, "cron": "0 20 * * 0"}})
    assert _muc(kq) == []


def test_tac_vu_tat_hoac_mot_lan_khong_xet(tmp_path):
    kq = _kiem(tmp_path, {"tac_vu": []},
               {"tat": {"bat": False, "cron": "0 20 * * 0"}, "mot-lan": {"bat": True, "cron": None}})
    assert _muc(kq) == []


def test_thieu_nguon_git_bao_ca_khi_da_khai(tmp_path):
    so_khai = {"tac_vu": [{"id": "b", "cron": "0 20 * * 0", "tu_ngay": "2026-12-27",
                           "dau_vet": {"loai": "khong-co"}}]}
    kq = _kiem(tmp_path, so_khai, {"b": {"bat": True, "cron": "0 20 * * 0"}})
    assert _muc(kq) == [("b", "thieu_nguon_git", 1)]


def test_so_khai_truyen_vao_khong_doc_so_app_that(tmp_path, monkeypatch):
    # Ngữ cảnh tổng hợp phải kín: không trộn tác vụ thật của máy vào phép thử.
    monkeypatch.setattr(klm, "tac_vu_app", lambda *a, **k: {"that": {"bat": True, "cron": "* * * * *"}})
    kq = klm.kiem(hom_nay=HOM_NAY, so_khai={"tac_vu": []}, goc=tmp_path, ban_chay=tmp_path, cau_hinh_app={})
    assert _muc(kq) == []


def test_doc_so_app_gop_nhieu_tep(tmp_path):
    t1 = tmp_path / "1.json"
    t2 = tmp_path / "2.json"
    t1.write_text(json.dumps({"scheduledTasks": [{"id": "x", "enabled": False, "cronExpression": "0 1 * * *"},
                                                 {"id": "y", "enabled": True}]}), encoding="utf-8")
    t2.write_text(json.dumps({"scheduledTasks": [{"id": "x", "enabled": True, "cronExpression": "0 1 * * *"}]}),
                  encoding="utf-8")
    (tmp_path / "hong.json").write_text("{", encoding="utf-8")
    ra = klm.tac_vu_app([t1, t2, tmp_path / "hong.json"])
    assert ra == {"x": {"bat": True, "cron": "0 1 * * *"}, "y": {"bat": True, "cron": None}}


def test_hom_viec_xep_vung_mu_la_viec_may():
    tdx = _nap("tu_de_xuat_viec")
    viec, _tt = tdx.phan_loai_lich_nen([{"id": "a", "muc": "vung_mu", "uu": 1, "thong_diep": "m"},
                                        {"id": "a", "muc": "thieu_nguon_git", "uu": 1, "thong_diep": "n"}])
    assert [v[1] for v in viec] == ["🤖", "🤖"]


def test_so_khai_that_bo_tac_vu_hoi_thao_va_che_do():
    so = json.loads((GOC / "sync" / "lich-nen-ky-vong.json").read_text(encoding="utf-8"))
    ids = {t["id"] for t in so["tac_vu"]}
    # 23/12/2026: bác sĩ bỏ tác vụ này — còn khai thì mỗi Chủ nhật cảm biến báo đỏ một tác vụ không tồn tại
    assert "ebm-thu-moi-hoi-thao-tuan" not in ids
    for m in ids:
        assert (GOC / "sync" / "scheduled-tasks" / m / "SKILL.md").is_file(), m
    # 22/12/2026: chế độ «chỉ còn tác vụ tháng» (17/12) thôi hiệu lực — còn khai thế thì gói tuần vắng sẽ bị coi là đúng thiết kế
    assert so["che_do_chung_cu"]["tu_ngay"] == "2026-12-22" and "ĐÚNG THIẾT KẾ" not in so["che_do_chung_cu"]["tom_tat"]
    assert "goi-duyet-tuan-ebm" in ids
