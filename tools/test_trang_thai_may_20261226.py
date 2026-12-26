# -*- coding: utf-8 -*-
"""Mỗi máy tự báo trạng thái, máy kia đọc được (26/12/2026). Ngoại tuyến. Khoá: máy chưa ghi là ⚪ chứ không «khớp»; còn lệch sau tự sửa ⇒ nêu ra;
vừa gộp chưa kịp kéo thì không phải lệch; hòm việc chỉ nêu máy KIA. Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import datetime as dt
import importlib.util
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


T, X = _nap("_ttm_test", "trang_thai_may.py"), _nap("_ttm_tdxv_test", "tu_de_xuat_viec.py")
LUC = dt.datetime(2026, 12, 26, 12, 0, tzinfo=dt.timezone.utc)


def _d(may="Windows", **doi) -> dict:
    r = {"head": "a", "luc_commit": None, "sau_github": 0, "cho_tu": None}
    return {"may": may, "luc": LUC.isoformat(), "repo": {"goc": dict(r), "y_khoa": dict(r)}, "kiem": {"Skill đang chạy": {"ma": 0, "loi": ""}}, **doi}


def test_may_chua_ghi_la_chua_do_duoc(tmp_path):
    T.ghi(_d("Mac"), tmp_path)
    ma, dong = T.bang(tmp_path)
    assert ma == 2 and any(d.startswith("🟢 Mac") for d in dong) and any(d.startswith("⚪ Windows") for d in dong)
    (tmp_path / "Windows.json").write_text("{hỏng", encoding="utf-8")
    assert T.bang(tmp_path)[0] == 2


@pytest.mark.parametrize(("doi", "chu"), [
    ({"kiem": {"Skill đang chạy": {"ma": 1, "loi": "3 skill lệch"}}}, "3 skill lệch"),
    ({"kiem": {"Skill đang chạy": {"ma": None, "loi": "TimeoutExpired"}}}, "TimeoutExpired"),
    ({"repo": {"goc": {"head": "a", "sau_github": 0}}}, "không thấy trên máy"),
    ({"repo": {"goc": {"head": "a", "sau_github": None}, "y_khoa": {"head": "b", "sau_github": 0}}}, "không đo được so với GitHub"),
    ({"repo": {"goc": {"head": "a", "sau_github": 4, "cho_tu": (LUC - dt.timedelta(hours=5)).isoformat()},
               "y_khoa": {"head": "b", "sau_github": 0}}}, "4 lần gộp"),
])
def test_con_lech_thi_neu_ra_va_hom_viec_cua_may_kia_thay(tmp_path, doi, chu):
    T.ghi(_d(**doi), tmp_path)
    assert any(chu in x for x in T.con_lech(T.doc("Windows", tmp_path)))
    assert T.bang(tmp_path)[0] == 2                       # Mac chưa ghi vẫn là chưa đo được
    (viec,) = X.giac_quan_may_kia(tmp_path, "Mac")
    assert viec[1] == "🤖" and "Windows" in viec[2] and chu in viec[2]


def test_vua_gop_chua_kip_keo_khong_phai_lech():
    r = {"head": "a", "sau_github": 2, "cho_tu": (LUC - dt.timedelta(minutes=30)).isoformat()}
    assert T.con_lech(_d(repo={"goc": r, "y_khoa": dict(r)})) == []


def test_giac_quan_khong_im_khi_may_kia_chua_ghi(tmp_path, monkeypatch):
    chet = []
    monkeypatch.setattr(X, "_ghi_chet", lambda *a: chet.append(a))
    assert X.giac_quan_may_kia(tmp_path, "Mac") == [] and len(chet) == 1 and "Windows" in str(chet)
    T.ghi(_d(), tmp_path)
    assert X.giac_quan_may_kia(tmp_path, "Mac") == [] and len(chet) == 1
    assert X.giac_quan_may_kia(tmp_path, "Cloud") == [] and len(chet) == 1


def test_toi_luot_ghi():
    head = {"goc": "a", "y_khoa": "a"}
    assert T.can_ghi(None, head, LUC) and not T.can_ghi(_d(), head, LUC + dt.timedelta(hours=1))
    assert T.can_ghi(_d(), head, LUC + dt.timedelta(hours=T.HAN_GIO)) and T.can_ghi(_d(), {**head, "goc": "b"}, LUC + dt.timedelta(minutes=5))


def test_do_that_tren_may_nay_du_khoa():
    d = T.do_repo(TOOLS.parent, "nhanh-khong-co")
    assert d["sau_github"] is None                        # không có nhánh trên origin ⇒ không đo được, không phải 0


def test_da_noi_day():
    may = {d.strip() for t in ("tu_sua_chua.py", "tu_de_xuat_viec.py") for d in (TOOLS / t).read_text(encoding="utf-8").splitlines()}
    assert '[PY, "tools/trang_thai_may.py", "--kiem"],' in may and '[PY, "tools/trang_thai_may.py", "--phong-nen"], False),' in may
    assert "de_xuat += giac_quan_may_kia()" in may
