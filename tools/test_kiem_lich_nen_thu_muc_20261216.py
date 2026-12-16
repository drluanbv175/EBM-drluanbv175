"""Cảm biến thư mục làm việc của tác vụ lịch (16/12/2026).

Lượt Governor tuần 13/12/2026 dừng ở bước 1 (git «Unable to read current working directory: Operation not permitted»)
vì tác vụ `ebm-governor-nghien-cuu-tuan` là tác vụ DUY NHẤT có thư mục làm việc `…/medical-ebm-automation` trong app,
trái với SKILL («THƯ MỤC LÀM VIỆC = gốc»). Test kiểm HÀNH VI của `kiem_lich_nen.kiem()` trên sổ app giả:
lệch thư mục ⇒ 🟠 `sai_thu_muc` (kể cả khi chưa kỳ nào đến hạn); đúng thư mục ⇒ im; chạy từ worktree so với CÂY CHÍNH.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("kln_tm", GOC / "tools" / "kiem_lich_nen.py")
kln = importlib.util.module_from_spec(sp)
sys.modules["kln_tm"] = kln
sp.loader.exec_module(kln)

KHAI = {"cua_so_ngay": 21, "tac_vu": [
    {"id": "luot-tuan", "cron": "30 18 * * 0", "tu_ngay": "2026-12-06", "grace_gio": 30,
     "dau_vet": {"loai": "log-ket-thuc", "path": "state/luot.log"}},
]}
BAY_GIO = dt.datetime(2026, 12, 16, 9, 0)


def _log(goc: Path) -> None:
    (goc / "state").mkdir(exist_ok=True)
    (goc / "state" / "luot.log").write_text(
        "===== 2026-12-06 18:40:43 : BẮT ĐẦU luot-tuan\n===== 2026-12-06 18:44:57 : KẾT THÚC luot-tuan (mã 1)\n"
        "===== 2026-12-13 18:40:57 : BẮT ĐẦU luot-tuan\n===== 2026-12-13 18:45:18 : KẾT THÚC luot-tuan (mã 1)\n",
        encoding="utf-8")


def _sai(kq: dict) -> list[dict]:
    return [p for p in kq["phat_hien"] if p["muc"] == "sai_thu_muc"]


def test_thu_muc_lech_bao_cam(tmp_path):
    _log(tmp_path)
    (tmp_path / "con").mkdir()
    kq = kln.kiem(BAY_GIO, KHAI, goc=tmp_path, ban_chay=tmp_path / "khong-co",
                  cau_hinh_app={"luot-tuan": {str(tmp_path / "con")}})
    sai = _sai(kq)
    assert len(sai) == 1 and sai[0]["uu"] == 1 and sai[0]["id"] == "luot-tuan"
    assert "Edit → Folder" in sai[0]["thong_diep"]
    # dấu vết kỳ vẫn được đo bình thường (cảm biến thư mục là kiểm THÊM, không thay phép đo kỳ)
    assert kq["ok"] == 1


def test_thu_muc_dung_im(tmp_path):
    _log(tmp_path)
    kq = kln.kiem(BAY_GIO, KHAI, goc=tmp_path, ban_chay=tmp_path / "khong-co",
                  cau_hinh_app={"luot-tuan": {str(tmp_path)}, "tac-vu-khac": {"/noi/khac"}})
    assert _sai(kq) == [] and kq["phat_hien"] == []


def test_lech_bao_ca_khi_chua_ky_nao_den_han(tmp_path):
    khai = {"cua_so_ngay": 21, "tac_vu": [dict(KHAI["tac_vu"][0], tu_ngay="2026-12-20")]}
    kq = kln.kiem(BAY_GIO, khai, goc=tmp_path, ban_chay=tmp_path / "khong-co",
                  cau_hinh_app={"luot-tuan": {str(tmp_path / "medical-ebm-automation")}})
    assert len(_sai(kq)) == 1


def test_thu_muc_lam_viec_khai_rieng(tmp_path):
    _log(tmp_path)
    (tmp_path / "con").mkdir()
    khai = {"cua_so_ngay": 21, "tac_vu": [dict(KHAI["tac_vu"][0], thu_muc_lam_viec="con")]}
    kq = kln.kiem(BAY_GIO, khai, goc=tmp_path, ban_chay=tmp_path / "khong-co",
                  cau_hinh_app={"luot-tuan": {str(tmp_path / "con")}})
    assert _sai(kq) == []


def test_so_khai_truyen_vao_khong_doc_so_app_that(tmp_path, monkeypatch):
    """Sổ khai tổng hợp ⇒ không đọc sổ app thật của máy (phép thử phải kín)."""
    goi = []
    monkeypatch.setattr(kln, "thu_muc_tac_vu_app", lambda *a, **k: goi.append(1) or {"luot-tuan": {"/x"}})
    _log(tmp_path)
    kq = kln.kiem(BAY_GIO, KHAI, goc=tmp_path, ban_chay=tmp_path / "khong-co")
    assert goi == [] and _sai(kq) == []


def test_doc_so_app(tmp_path, monkeypatch):
    tep = tmp_path / "scheduled-tasks.json"
    tep.write_text(json.dumps({"scheduledTasks": [
        {"id": "a", "cwd": "/goc"}, {"id": "b", "cwd": "/goc/con"}, {"id": "c"}, "rac"]}), encoding="utf-8")
    hong = tmp_path / "hong.json"
    hong.write_text("{khong phai json", encoding="utf-8")
    monkeypatch.setenv("EBM_CAU_HINH_LICH_APP", str(tep) + __import__("os").pathsep + str(hong))
    assert kln.thu_muc_tac_vu_app() == {"a": {"/goc"}, "b": {"/goc/con"}}
    monkeypatch.setenv("EBM_CAU_HINH_LICH_APP", "")
    assert kln.thu_muc_tac_vu_app() == {}


def test_worktree_so_voi_cay_chinh(tmp_path):
    """Chạy từ worktree: thư mục mong đợi là CÂY CHÍNH (`ebm.cayChinh`), không phải worktree."""
    chinh = tmp_path / "chinh"
    wt = tmp_path / "wt"
    chinh.mkdir()
    wt.mkdir()
    subprocess.run(["git", "init", "-q", str(wt)], check=True)
    subprocess.run(["git", "-C", str(wt), "config", "--local", "ebm.cayChinh", str(chinh)], check=True)
    assert kln.goc_cay_chinh(wt) == chinh
    kq = kln.kiem(BAY_GIO, KHAI, goc=wt, ban_chay=tmp_path / "khong-co", cau_hinh_app={"luot-tuan": {str(chinh)}})
    assert _sai(kq) == []
    kq2 = kln.kiem(BAY_GIO, KHAI, goc=wt, ban_chay=tmp_path / "khong-co", cau_hinh_app={"luot-tuan": {str(wt)}})
    assert len(_sai(kq2)) == 1
    # không phải repo ⇒ chính nó
    assert kln.goc_cay_chinh(chinh) == chinh
