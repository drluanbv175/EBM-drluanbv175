"""Tác vụ lịch chạy ở chế độ quyền «auto» (28/12/2026, BH173 mục 15, 16).

Tác vụ tuần bảo trì hệ nghiên cứu là tác vụ lịch đầu tiên có lệnh SỬA (commit, đẩy, gộp PR của chính nó). Hai điều phải giữ: lệnh sửa không bao giờ
được chép vào allow, vì allow có hiệu lực với mọi phiên; và lượt dừng ngay khi ứng dụng để tác vụ ở chế độ khác «auto».
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import dong_bo_tac_vu_lich as D  # noqa: E402
import quyen_lich_nen as Q  # noqa: E402
import tu_de_xuat_viec as T  # noqa: E402

SUA = "gh pr merge * --repo * --merge"
SKILL = "`python3 tools/do.py`\n`gh pr merge <PR> --repo <kho> --merge`\n"


@pytest.fixture
def goc(tmp_path):
    def dung(che_do="auto", allow=(), skill=SKILL, **them):
        tv = {"lenh": ["python3 tools/do.py"], "lenh_auto": [SUA], "khong_chay": [], "ghi": ["state/**"], **them}
        if che_do:
            tv["che_do"] = che_do
        for p, van in (("sync/scheduled-tasks/sua/SKILL.md", skill), ("sync/scheduled-tasks/do/SKILL.md", "`python3 tools/chung.py`\n"),
                       ("sync/quyen-lich-nen.json", json.dumps({"nen_tang": "darwin", "tac_vu": {
                           "sua": tv, "do": {"lenh": ["python3 tools/chung.py"], "khong_chay": [], "ghi": []}}})),
                       (".claude/settings.local.json", json.dumps({"permissions": {"allow": list(allow)}}))):
            (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / p).write_text(van, encoding="utf-8")
        return tmp_path
    return dung


def _so_app(thu_muc: Path, *cac_so, monkeypatch) -> None:
    tep = []
    for i, ds in enumerate(cac_so):
        p = thu_muc / f"so-{i}.json"
        p.write_text(ds if isinstance(ds, str) else json.dumps({"scheduledTasks": ds}), encoding="utf-8")
        tep.append(str(p))
    monkeypatch.setenv("EBM_CAU_HINH_LICH_APP", os.pathsep.join(tep))


def _tv(che_do, bat=True, ma="sua"):
    return {"id": ma, "enabled": bat, **({"permissionMode": che_do} if che_do else {})}


def test_doc_che_do_that_trong_so_ung_dung(tmp_path, monkeypatch):
    for so, cho in (([[_tv("auto")]], "auto"), ([[_tv("default")]], "default"), ([[_tv(None)]], "default"), ([[_tv("auto", bat=False)]], None),
                    ([[_tv("auto", ma="khac")]], None), ([[_tv("auto")], [_tv("acceptEdits")]], "acceptEdits"), (["{hỏng", [_tv("auto")]], "auto"), ([], None)):
        _so_app(tmp_path, *so, monkeypatch=monkeypatch)
        assert Q.che_do_ung_dung("sua") == cho, so


def test_che_do_auto_thi_lenh_chua_nam_trong_allow_khong_dung_luot(goc):
    kq = Q.kiem(goc(), nen_tang="darwin", tac_vu=["sua"], che_do=lambda _t: "auto")
    assert not (kq["thieu_khai"] or kq["thieu_may"] or kq["sai_che_do"] or kq["khong_do"])
    assert kq["cho_bo_xet"] == ["Bash(python3 tools/do.py)", f"Edit(//{str(goc()).lstrip('/')}/state/**)"]


def test_che_do_khac_auto_hay_khong_ro_thi_khong_bao_du(goc):
    kq = Q.kiem(goc(), nen_tang="darwin", tac_vu=["sua"], che_do=lambda _t: "default")
    assert kq["sai_che_do"] == [("sua", "default")]
    kq = Q.kiem(goc(), nen_tang="darwin", tac_vu=["sua"], che_do=lambda _t: None)
    assert kq["khong_do"] and "auto" in kq["khong_do"][0] and not kq["sai_che_do"]


def test_khong_khai_auto_thi_lenh_sua_la_lenh_chua_khai(goc):
    kq = Q.kiem(goc(che_do=None), nen_tang="darwin", tac_vu=["sua"], che_do=lambda _t: "auto")
    assert kq["thieu_khai"] == [("sua", "gh pr merge <PR> --repo <kho> --merge")] and "Bash(python3 tools/do.py)" in kq["thieu_may"]


def test_lenh_sua_moi_trong_skill_van_phai_khai(goc):
    kq = Q.kiem(goc(skill=SKILL + "`gh pr close <PR> --repo <kho>`\n"), nen_tang="darwin", tac_vu=["sua"], che_do=lambda _t: "auto")
    assert kq["thieu_khai"] == [("sua", "gh pr close <PR> --repo <kho>")]
    kq = Q.kiem(goc(lenh_auto=[SUA, "git add . && git push"]), nen_tang="darwin", tac_vu=["sua"], che_do=lambda _t: "auto")
    assert ("sua", "git add . && git push") in kq["thieu_khai"]


def test_tac_vu_thuong_van_can_allow_du_co_tac_vu_auto_ben_canh(goc):
    kq = Q.kiem(goc(), nen_tang="darwin", che_do=lambda _t: "auto")
    assert kq["thieu_may"] == ["Bash(python3 tools/chung.py)"]
    kq = Q.kiem(goc(lenh=["python3 tools/do.py", "python3 tools/chung.py"], skill=SKILL + "`python3 tools/chung.py`\n"), nen_tang="darwin", che_do=lambda _t: "auto")
    assert kq["thieu_may"] == ["Bash(python3 tools/chung.py)"], "lệnh dùng chung với tác vụ thường thì vẫn phải nằm sẵn trong allow"


def test_ap_dung_khong_bao_gio_chep_lenh_sua_vao_allow(goc):
    g = goc()
    khai = json.loads((g / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))
    assert not [q for q in Q.quy_tac_may(khai, g) if "merge" in q]
    Q.ap_dung(g)
    assert "merge" not in (g / ".claude" / "settings.local.json").read_text(encoding="utf-8")


def test_lenh_kiem_noi_ro_cach_doi_che_do(goc, monkeypatch, capsys):
    monkeypatch.setattr(Q, "kiem", lambda **_k: {"khong_do": [], "thieu_khai": [], "thieu_may": [], "thieu_thu": [], "sai_che_do": [("sua", "default")], "cho_bo_xet": []})
    assert Q.main(["--tac-vu", "sua"]) == 1
    ra = capsys.readouterr().out
    assert "«default»" in ra and "Edit" in ra and "--ap-dung" not in ra
    monkeypatch.setattr(Q, "kiem", lambda **_k: {"khong_do": [], "thieu_khai": [], "thieu_may": [], "thieu_thu": [], "sai_che_do": [], "cho_bo_xet": ["Bash(x)"]})
    assert Q.main(["--tac-vu", "sua"]) == 0 and "1 lệnh" in capsys.readouterr().out


def test_khong_chep_loi_dan_moi_vao_ban_chay_khi_che_do_sai(goc, tmp_path, monkeypatch):
    _so_app(tmp_path, [_tv("default")], monkeypatch=monkeypatch)
    tt, ly_do = D.cong_quyen(goc(), "sua", nen_tang="darwin")
    assert tt == "thieu" and "auto" in ly_do[0]
    _so_app(tmp_path, [_tv("auto")], monkeypatch=monkeypatch)
    assert D.cong_quyen(goc(), "sua", nen_tang="darwin") == ("du", [])


def test_hom_viec_neu_tac_vu_dang_o_che_do_sai():
    trong = {"khong_do": [], "thieu_khai": [], "thieu_may": [], "thieu_thu": [], "sai_che_do": [], "cho_bo_xet": ["Bash(x)"]}
    assert T.giac_quan_quyen_lich_nen(lambda: trong) == []
    v = T.giac_quan_quyen_lich_nen(lambda: {**trong, "sai_che_do": [("sua", "default")]})
    assert [(x[0], x[1], x[4]["tham_quyen"]) for x in v] == [(0, "👤", ["TQ-09"])] and "sua" in v[0][2] and "«default»" in v[0][2]
