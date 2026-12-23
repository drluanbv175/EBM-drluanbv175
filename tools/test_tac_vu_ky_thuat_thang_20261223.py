"""Tác vụ kỹ thuật tháng sau lượt thật 03/12/2026 + ba tác vụ tháng mỗi tác vụ một Chủ nhật (23/12/2026).

Khoá: (1) `nhanh_chua_vao_chinh` nêu đúng nhánh có commit riêng mà chưa mở PR, không nêu nhánh đã gộp kiểu squash, và ⚪ khi không đọc
được danh sách PR; (2) lịch ba tác vụ tháng luôn rơi vào ba Chủ nhật khác nhau; (3) SKILL không dựa vào công cụ mà phiên lịch không
có, đọc CI đúng nhánh chính, bảng luân phiên phủ đủ 11 cổng, báo cáo lưu trong vùng được ghi.
"""
from __future__ import annotations

import datetime as dt
import fnmatch
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "tools"))

import kiem_lich_nen as KLN  # noqa: E402
import nhanh_chua_vao_chinh as N  # noqa: E402

TV = "kiem-tra-hoan-thien-he-thong-thang"
SKILL = (GOC / "sync" / "scheduled-tasks" / TV / "SKILL.md").read_text(encoding="utf-8")
KHAI = json.loads((GOC / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))["tac_vu"][TV]
KY_VONG = {t["id"]: t for t in json.loads((GOC / "sync" / "lich-nen-ky-vong.json").read_text(encoding="utf-8"))["tac_vu"]}
CHU_NHAT_THU = {"cap-nhat-thang-ebm": 1, TV: 2, "kiem-rut-bai-kho-thang": 3}


# ── (1) nhánh chưa vào nhánh chính ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture()
def kho(tmp_path):
    """Kho git thật: `origin/master` + các nhánh; hàm `nhanh(tên, số ngày tuổi, tệp)` tạo nhánh có MỘT commit riêng."""
    cay = tmp_path / "EBM-drluanbv175"
    cay.mkdir()

    def git(*a, luc=None):
        moc = {} if luc is None else {"GIT_COMMITTER_DATE": f"{int(luc)} +0000", "GIT_AUTHOR_DATE": f"{int(luc)} +0000"}
        r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=", *a], cwd=cay,
                           capture_output=True, text=True, env={**os.environ, **moc}, check=True)
        return r.stdout.strip()

    git("init", "-q", "-b", "master")
    git("remote", "add", "origin", "https://example.invalid/EBM-drluanbv175.git")
    (cay / "goc.txt").write_text("0", encoding="utf-8")
    git("add", "."), git("commit", "-qm", "gốc", luc=time.time() - 400 * 86400)
    goc = git("rev-parse", "HEAD")

    def nhanh(ten, ngay, tep):
        git("checkout", "-q", "-B", "tam", goc)
        (cay / tep).write_text(tep, encoding="utf-8")
        git("add", "."), git("commit", "-qm", f"việc {ten}", luc=time.time() - ngay * 86400)
        git("update-ref", f"refs/heads/{ten}", "HEAD")
        git("checkout", "-q", "--detach", goc), git("branch", "-qD", "tam")

    git("update-ref", "refs/remotes/origin/master", goc)
    return cay, git, nhanh, goc


def _ten(muc):
    return sorted(t for m in muc for t in m["ten"])


def test_phan_loai_nhanh(kho):
    cay, git, nhanh, goc = kho
    nhanh("mo-coi", 10, "a.txt")
    nhanh("da-gop-squash", 10, "b.txt")                 # PR gộp squash: git vẫn coi là «chưa gộp»
    nhanh("rescue/cuu-ho-co-pr", 10, "c.txt")
    nhanh("pr-77", 10, "d.txt")
    nhanh("dang-mo", 0.5, "e.txt")
    nhanh("rat-cu", 200, "f.txt")
    nhanh("da-vao-bang-cherry", 10, "g.txt")
    # Nội dung của «da-vao-bang-cherry» đã nằm trong nhánh chính dưới commit khác (cùng bản vá).
    git("checkout", "-q", "--detach", goc)
    git("cherry-pick", "da-vao-bang-cherry")
    git("commit", "-q", "--amend", "-m", "gộp tay")
    git("update-ref", "refs/remotes/origin/master", "HEAD")
    kq = N.soi(cay, [{"number": 5, "headRefName": "da-gop-squash"}, {"number": 6, "headRefName": "cuu-ho-co-pr"},
                     {"number": 77, "headRefName": "ten-khac"}])
    assert (_ten(kq["can_xem"]), _ten(kq["dang_lam"]), _ten(kq["cu"])) == (["mo-coi"], ["dang-mo"], ["rat-cu"])
    assert kq["can_xem"][0]["rieng"] == 1


def test_ma_thoat_va_khong_do_duoc(kho, capsys):
    cay, _git, nhanh, _goc = kho
    assert N.main([], [cay], lambda _t: []) == 0
    nhanh("mo-coi", 10, "a.txt")
    assert N.main([], [cay], lambda _t: []) == 1 and "mo-coi" in capsys.readouterr().out

    def hong(_t):
        raise N.KhongDoDuoc("gh pr list lỗi")
    assert N.main([], [cay], hong) == 2, "không đọc được danh sách PR thì không được kết luận"
    ra = capsys.readouterr().out
    assert "⚪" in ra and "🟢" not in ra


def test_doc_pr_loi_hoac_bi_cat_la_khong_do_duoc(monkeypatch):
    class R:
        def __init__(self, ma, ra):
            self.returncode, self.stdout, self.stderr = ma, ra, "x"
    for kq in (R(1, ""), R(0, "không phải json"), R(0, json.dumps([{"number": i, "headRefName": "n"} for i in range(3)]))):
        monkeypatch.setattr(N, "TRAN_PR", 3)
        monkeypatch.setattr(N.subprocess, "run", lambda *a, _k=kq, **k: _k)
        with pytest.raises(N.KhongDoDuoc):
            N.doc_pr("r")


# ── (2) mỗi tác vụ tháng một Chủ nhật ──────────────────────────────────────────────────────────────────────────────────────
def test_ba_tac_vu_thang_ba_chu_nhat_khac_nhau():
    tu, den = dt.date(2027, 1, 1), dt.date(2030, 12, 31)
    ngay = {ma: [k.date() for k in KLN.cac_ky(KY_VONG[ma]["cron"], tu, den)] for ma in CHU_NHAT_THU}
    for ma, thu in CHU_NHAT_THU.items():
        assert len(ngay[ma]) == 48, (ma, "mỗi tháng đúng một kỳ")
        assert {(d.weekday(), (d.day - 1) // 7 + 1) for d in ngay[ma]} == {(6, thu)}, ma
    tat_ca = [d for ds in ngay.values() for d in ds]
    assert len(set(tat_ca)) == len(tat_ca), "hai tác vụ tháng dồn cùng một ngày"


def test_moi_tac_vu_theo_ngay_trong_thang_deu_co_chu_nhat_rieng():
    # Thêm tác vụ tháng mới mà quên xếp Chủ nhật ⇒ đỏ ở đây.
    thang = {ma for ma, t in KY_VONG.items() if t["cron"].split()[2] != "*"}
    assert thang == set(CHU_NHAT_THU)


# ── (3) SKILL khớp phiên lịch thật ─────────────────────────────────────────────────────────────────────────────────────────
def test_skill_khong_dua_vao_cong_cu_grep_glob():
    assert not re.search(r"công cụ (?:Read/)?(?:Grep|Glob)|dùng Grep", SKILL)
    assert any(c.startswith("git grep") for c in KHAI["lenh"])


def test_ci_loc_nhanh_chinh_va_luot_da_xong():
    lenh = [c for c in re.findall(r"`(gh run list [^`]+)`", SKILL)]
    assert len(lenh) == 2
    for c in lenh:
        repo = re.search(r"--repo drluanbv175/(\S+)", c).group(1)
        assert f"--branch {N.KC.NHANH_CHINH[repo]} " in c and "--status completed" in c, c
    assert "`cancelled`" in SKILL


def test_bang_luan_phien_phu_du_11_cong_va_12_thang():
    dong = re.findall(r"^\| (\d+) · (\d+) · (\d+) \| ([G0-9, ]+) \|$", SKILL, re.M)
    assert sorted(int(t) for d in dong for t in d[:3]) == list(range(1, 13))
    assert sorted(re.findall(r"G\d+", " ".join(d[3] for d in dong)), key=lambda g: int(g[1:])) == [f"G{i}" for i in range(11)]


def test_bao_cao_luu_trong_vung_duoc_ghi_va_truoc_ket_thuc():
    tep = f"state/{'kiem-tra-hoan-thien-he-thong'}/2027-01.md"
    assert f"`{Path(tep).parent.as_posix()}/<YYYY-MM tháng này>.md`" in SKILL
    assert any(fnmatch.fnmatch(tep, g) for g in KHAI["ghi"])


def test_moi_lenh_da_khai_deu_con_duoc_skill_dung():
    # Quyền khai thừa là quyền mở không ai cần: mỗi mục `lenh` phải còn một lệnh trong SKILL khớp nó.
    import quyen_lich_nen as Q
    trong = Q.lenh_trong_skill(SKILL)
    assert [c for c in KHAI["lenh"] if not any(Q.duoc_phu(l, [c]) for l in trong)] == []


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
