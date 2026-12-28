"""Đếm commit chưa đẩy chỉ tính phần MỚI, kết quả vẫn đúng như `git cherry` (28/12/2026, YC-21).

Đo 28/12: 48 trong 60 giây của một lượt hòm việc là tính lại mã bản vá của cả lịch sử và trộn thử lại từng commit merge, càng nhiều commit càng chậm. Hai
kết quả ấy bất biến theo SHA nên nay nhớ trong thư mục git. Điều phải giữ: nhớ sai thì hòm việc báo oan hoặc bỏ sót việc chưa đẩy, nên mọi trường hợp
không chắc (tệp hỏng, đổi phiên bản git, lệnh lỗi, quá giờ) đều phải tính lại chứ không tin tệp.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_tu_de_xuat_viec_20261024_commit_merge_da_gop as G  # noqa: E402
import test_tu_de_xuat_viec_20261208_dem_commit_theo_lo as L  # noqa: E402

M = L.M


@pytest.fixture
def cay(tmp_path):
    c = L._repo(tmp_path)
    L._kich_ban_bon_nhanh(c)
    return c


def _luot(cay, monkeypatch, m=M):
    """Một lượt như tiến trình mới: bộ nhớ trong tiến trình trống. Trả (kết quả, danh sách SHA phải tính mã bản vá)."""
    monkeypatch.setattr(m, "_NHO_GIT", {})
    tinh: list[str] = []
    that = m._chay_ong

    def ong(dau, sau, dau_vao="", giay=300):
        if "patch-id" in sau:
            tinh.extend(dau_vao.split())
        return that(dau, sau, dau_vao, giay)
    monkeypatch.setattr(m, "_chay_ong", ong)
    nen, cha_cua, dinh, _chua = L._do_moi(cay)
    kq = m._trung_ban_va_lo(cay, nen, cha_cua, sorted(set(dinh.values())))
    monkeypatch.setattr(m, "_chay_ong", that)
    return kq, tinh


def _chuan(cay):
    return L._do_cu_bang_git_cherry(cay, *(L._do_moi(cay)[i] for i in (0, 2, 3)))[0]


def test_luot_sau_khong_tinh_lai_ma_van_dung(cay, monkeypatch):
    lan1, lan2 = _luot(cay, monkeypatch), _luot(cay, monkeypatch)
    assert lan1[0] == lan2[0] == _chuan(cay) and len(lan1[0]) == 2
    assert len(lan1[1]) > 5 and lan2[1] == []


def test_chi_tinh_commit_moi_ke_ca_khi_nhanh_chinh_co_commit_merge(cay, monkeypatch):
    _luot(cay, monkeypatch)
    L._g(cay, "switch", "-q", "main")
    L._g(cay, "cherry-pick", "b2", ngay="2026-12-04T08:00:00+07:00")
    moi = L._g(cay, "rev-parse", "HEAD")
    L._g(cay, "switch", "-q", "-c", "tam", "HEAD~1")
    tam = L._commit(cay, "tam.txt", "tam\n", "feat: nhanh se gop bang commit merge", "2026-12-04T09:00:00+07:00")
    L._g(cay, "switch", "-q", "main")
    L._g(cay, "merge", "-q", "--no-ff", "--no-edit", "tam", ngay="2026-12-04T10:00:00+07:00")
    L._g(cay, "push", "-q", "origin", "main")
    kq, tinh = _luot(cay, monkeypatch)
    assert sorted(tinh) == sorted([moi, tam]), "chỉ hai commit mới phải tính, commit merge không có mã bản vá nên không bao giờ hỏi"
    assert kq == _chuan(cay) and len(kq) == 3
    assert _luot(cay, monkeypatch) == (kq, [])


def _tep(cay) -> Path:
    return cay / ".git" / M.TEN_NHO_GIT


def test_tep_hong_hoac_la_thi_tinh_lai(cay, monkeypatch):
    dung, tinh = _luot(cay, monkeypatch)
    tot = json.loads(_tep(cay).read_text(encoding="utf-8"))
    sha = next(iter(tot["ma_ban_va"]))
    for hong in ("{", "[]", "null", "{}", json.dumps({**tot, "khoa": "git version 0"}), json.dumps({**tot, "ma_ban_va": {sha: "xyz"}}), json.dumps({**tot, "ma_ban_va": {sha: 1}}),
                 json.dumps({**tot, "merge_sach": {sha: "co"}}), json.dumps({**tot, "merge_sach": [sha]})):
        _tep(cay).write_text(hong, encoding="utf-8")
        assert _luot(cay, monkeypatch) == (dung, tinh), hong[:60]
        assert json.loads(_tep(cay).read_text(encoding="utf-8")) == tot


def test_doi_cau_hinh_diff_thi_bo_ma_cu(cay, monkeypatch):
    dung, tinh = _luot(cay, monkeypatch)
    L._g(cay, "config", "diff.algorithm", "patience")
    assert _luot(cay, monkeypatch) == (dung, tinh), "mã tính theo cấu hình cũ không so được với mã mới"


def test_kho_cat_nong_keo_du_lich_su_thi_bo_ma_cu(cay, tmp_path, monkeypatch):
    """Commit ở mép cắt trông như commit đầu tiên của kho nên mã bản vá khác; kéo đủ lịch sử rồi mà vẫn tin mã cũ là báo «chưa đẩy» oan mãi."""
    L._g(tmp_path, "clone", "-q", "--depth", "1", (tmp_path / "remote.git").as_uri(), str(tmp_path / "nong"))
    nong, sha = tmp_path / "nong", L._g(cay, "rev-parse", "main")
    truoc = M._ma_ban_va(nong, [sha], tung_commit=True)
    L._g(nong, "fetch", "-q", "--unshallow")
    monkeypatch.setattr(M, "_NHO_GIT", {})
    assert M._ma_ban_va(nong, [sha], tung_commit=True) == M._ma_ban_va(cay, [sha], tung_commit=True) != truoc


def test_lenh_loi_thi_khong_do_duoc_va_khong_nho_gi(cay, monkeypatch):
    that = M._chay_ong
    for tra in (None, "khong phai ma\n"):
        monkeypatch.setattr(M, "_NHO_GIT", {})
        monkeypatch.setattr(M, "_chay_ong", lambda dau, sau, dau_vao="", giay=300, tra=tra: tra if "patch-id" in sau else that(dau, sau, dau_vao, giay))
        assert M._ma_ban_va(cay, ["HEAD"], tung_commit=False) is None and not _tep(cay).exists()
    monkeypatch.setattr(M, "_chay_ong", lambda _dau, sau, *_a, **_k: "" if "patch-id" in sau else "khong phai ma\n")
    assert M._ma_ban_va(cay, ["HEAD"], tung_commit=False) is None, "danh sách commit lạ thì là không đo được, không phải khoảng rỗng"


def test_khong_ghi_duoc_thi_van_tra_dung_va_khong_de_rac(cay, monkeypatch):
    def loi(*_a):
        raise OSError("đĩa đầy")
    monkeypatch.setattr(M.os, "replace", loi)
    assert _luot(cay, monkeypatch)[0] == _chuan(cay)
    assert not [p.name for p in (cay / ".git").iterdir() if p.name.startswith(M.TEN_NHO_GIT)]


def test_moi_worktree_dung_chung_mot_tep_nho(cay, tmp_path, monkeypatch):
    L._g(cay, "worktree", "add", "-q", str(tmp_path / "phu"), "b1")
    assert M._nho_git(tmp_path / "phu")["tep"].resolve() == _tep(cay).resolve()
    assert M._nho_git(tmp_path / "khong-phai-repo")["tep"] is None
    monkeypatch.setattr(M, "_chay", lambda *_a, **_k: "")
    assert M._nho_git(tmp_path / "git-qua-gio")["tep"] is None, "không rõ thư mục git thì không ghi bừa vào thư mục đang đứng"


def test_commit_merge_chi_tron_thu_mot_lan(tmp_path, monkeypatch):
    c, gh = G._repo(tmp_path)
    G._nhanh_pr_co_merge(c, gh)
    G._gop_squash_pr(c, gh)
    m, that, dem = G.M, G.M._chay, []
    monkeypatch.setattr(m, "_chay", lambda cmd, giay=120, cwd=None: (dem.append(1) if "--remerge-diff" in cmd else None, that(cmd, giay, cwd))[1])
    for mong in (1, 1):
        monkeypatch.setattr(m, "_NHO_GIT", {})
        assert m.dem_commit_chua_co_tren_remote(c) == (0, []) and len(dem) == mong


def test_tron_thu_loi_hoac_qua_gio_thi_khong_goi_la_sach_va_khong_nho(tmp_path, monkeypatch):
    """Trước 28/12/2026 lệnh quá giờ trả chuỗi rỗng và bị đọc thành «trộn sạch», tức bỏ một commit có thể chưa đẩy khỏi số đếm."""
    c, gh = G._repo(tmp_path)
    G._nhanh_pr_co_merge(c, gh)
    m, that, sha = G.M, G.M._chay, G._g(c, "rev-parse", "phu")
    for loi in ("", "fatal: unrecognized argument: --remerge-diff"):
        monkeypatch.setattr(m, "_NHO_GIT", {})
        monkeypatch.setattr(m, "_chay", lambda cmd, giay=120, cwd=None, loi=loi: loi if "--remerge-diff" in cmd else that(cmd, giay, cwd))
        assert m._merge_sach(c, sha) is False
        monkeypatch.setattr(m, "_chay", that)
        assert m._merge_sach(c, sha) is True, "kết quả của lần lỗi không được nhớ"
    monkeypatch.setattr(m, "_chay", lambda cmd, giay=120, cwd=None: f"{sha}\n\ndiff --git a b\n" if "--remerge-diff" in cmd else that(cmd, giay, cwd))
    monkeypatch.setattr(m, "_NHO_GIT", {})
    assert m._merge_sach(c, sha) is False
    monkeypatch.setattr(m, "_chay", that)
    assert m._merge_sach(c, sha) is False, "đã biết commit này mang sửa tay thì không hỏi lại"
