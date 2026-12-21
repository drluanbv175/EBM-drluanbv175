"""Dọn lượt CI phí (21/12/2026) — phân loại đúng, huỷ đúng lượt, không bao giờ báo sạch khi chưa đo được.

Ngoại tuyến: `gh` giả (`GhGia`) trả đúng khuôn đầu ra của `gh api --paginate --jq '.workflow_runs[]'` (JSON mỗi dòng)
và `gh pr list/view --json`. Ca thật làm mẫu: PR#735 (đầu cũ còn job tổng hợp xếp hàng ⇒ lượt mới «pending»),
PR#726/#730 đã gộp mà job tổng hợp vẫn chờ máy.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import don_luot_ci_phi as D  # noqa: E402

YK = "drluanbv175/medical-ebm-automation"
GOC = "drluanbv175/EBM-drluanbv175"
NEN_YK = D.REPOS[YK]


def R(i, ev="pull_request", br="fix/a", sha="moi", st="queued", repo=YK, ten="offline-ci-hermetic"):
    return {"id": i, "event": ev, "head_branch": br, "head_sha": sha, "status": st, "name": ten,
            "head_repository": {"full_name": repo}, "created_at": f"2026-12-21T08:{i % 60:02d}:00Z"}


def P(n, br="fix/a", st="OPEN", sha="moi", chu="drluanbv175", luc="2026-12-21T09:00:00Z"):
    return {"number": n, "state": st, "headRefName": br, "headRefOid": sha,
            "headRepositoryOwner": {"login": chu}, "updatedAt": luc}


class GhGia:
    """gh giả: ghi lại thứ tự lời gọi; force-cancel làm lượt «completed» sau `tre` lần hỏi trạng thái."""

    def __init__(self, luot=None, pr=None, pr_xem=None, tre=0, khong_bao_gio_xong=False, hong=False):
        self.luot = luot or {}          # repo → [run]
        self.pr = pr or {}              # repo → [pr]
        self.pr_xem = pr_xem or {}      # số PR → {"state","headRefOid"}
        self.tre = tre
        self.khong_bao_gio_xong = khong_bao_gio_xong
        self.hong = hong
        self.goi: list[list[str]] = []
        self.huy: list[int] = []
        self.hoi: dict[int, int] = {}

    def __call__(self, args):
        self.goi.append(list(args))
        if self.hong:
            raise D.KhongDoDuoc("mạng hỏng (giả)")
        if args[:3] == ["api", "-X", "POST"]:
            self.huy.append(int(args[3].split("/")[-2]))
            return ""
        if args[0] == "api" and "--paginate" in args:
            duong = args[-1]
            repo = duong.split("/actions/")[0].removeprefix("repos/")
            st = duong.split("status=")[1].split("&")[0]
            return "\n".join(json.dumps(r) for r in self.luot.get(repo, []) if r["status"] == st) + "\n"
        if args[0] == "api" and args[-1] == ".status":
            i = int(args[1].split("/")[-1])
            self.hoi[i] = self.hoi.get(i, 0) + 1
            xong = i in self.huy and not self.khong_bao_gio_xong and self.hoi[i] > self.tre
            return "completed\n" if xong else "queued\n"
        if args[:2] == ["pr", "list"]:
            return json.dumps(self.pr.get(args[3], []))
        if args[:2] == ["pr", "view"]:
            return json.dumps(self.pr_xem[int(args[2])])
        raise AssertionError(f"lời gọi gh lạ: {args}")


def _pr_map(*ds):
    m = {}
    for p in ds:
        m.setdefault(p["headRefName"], []).append(p)
    return m


# ───────────────────────────── luật phân loại ─────────────────────────────
@pytest.mark.parametrize("run, prs, nhom, ma", [
    (R(1, sha="moi"), [P(1, sha="moi")], D.GIU, "dau_hien_hanh"),
    (R(2, sha="cu"), [P(1, sha="moi")], D.PHI, "dau_bi_thay"),
    (R(3), [P(1, st="MERGED")], D.PHI, "pr_dong"),
    (R(4), [P(1, st="CLOSED")], D.PHI, "pr_dong"),
    (R(5), [], D.GIU, "chua_pr"),
    (R(6, ev="schedule"), [P(1, st="MERGED")], D.GIU, "su_kien_khac"),
    (R(7, ev="workflow_dispatch", sha="cu"), [P(1, sha="moi")], D.GIU, "su_kien_khac"),
    (R(8, ev="push", br="feat/r1-1-2-design-gap-remediation", sha="cu"),
     [P(1, br="feat/r1-1-2-design-gap-remediation", sha="moi")], D.GIU, "nhanh_nen"),
    (R(9, repo="ai-do/fork"), [P(1, st="MERGED")], D.GIU, "fork"),
    (R(10, st="completed"), [P(1, st="MERGED")], D.GIU, "da_xong"),
    (R(11, ev="push", sha="cu"), [P(1, sha="moi")], D.PHI, "dau_bi_thay"),   # push nhánh PR (repo gốc)
    (R(12, sha="moi"), [P(1, st="MERGED", sha="x", luc="2026-12-01T00:00:00Z"), P(2, sha="moi")],
     D.GIU, "dau_hien_hanh"),                                                 # nhánh dùng lại: PR mở thắng PR cũ
])
def test_phan_loai_theo_luat(run, prs, nhom, ma):
    got = D.phan_loai(run, _pr_map(*prs), NEN_YK, YK)
    assert (got[0], got[1]) == (nhom, ma), got


def test_lay_luot_truoc_roi_moi_lay_pr():
    """Đảo thứ tự (PR trước) thì một lần đẩy chen giữa làm lượt của commit MỚI bị coi là «đầu đã bị thay»."""
    g = GhGia(luot={YK: [R(1)]}, pr={YK: [P(1)]})
    D.phan_loai_repo(YK, g)
    loai = ["luot" if a[0] == "api" else "pr" for a in g.goi]
    assert loai.index("pr") > max(i for i, x in enumerate(loai) if x == "luot"), loai


def test_lay_luot_du_bon_trang_thai_va_gop_theo_id():
    g = GhGia(luot={YK: [R(1, st="queued"), R(2, st="pending"), R(3, st="in_progress"), R(4, st="waiting"),
                         R(5, st="completed")]})
    ids = sorted(r["id"] for r in D.lay_luot(YK, g))
    assert ids == [1, 2, 3, 4]


def test_lay_pr_bo_pr_tu_fork():
    g = GhGia(pr={YK: [P(1, br="fix/a", chu="nguoi-la"), P(2, br="fix/a")]})
    m = D.lay_pr(YK, g)
    assert [p["number"] for p in m["fix/a"]] == [2]


# ───────────────────────────── chạy khô / áp dụng ─────────────────────────────
def _ca_that():
    """PR#735: lượt đầu cũ (phí) + lượt đầu mới (giữ); PR#726 đã gộp; nhánh nền; lượt chạy tay."""
    luot = {YK: [R(101, br="feat/qd5", sha="cu"), R(102, br="feat/qd5", sha="moi", st="pending"),
                 R(103, br="fix/f2", sha="x"),
                 R(104, ev="push", br="feat/r1-1-2-design-gap-remediation", sha="nen"),
                 R(105, ev="workflow_dispatch", br="fix/canary", sha="y")],
            GOC: [R(201, ev="push", br="fix/obs", sha="d8", repo=GOC)]}
    pr = {YK: [P(735, br="feat/qd5", sha="moi"), P(726, br="fix/f2", st="MERGED", sha="x"),
               P(729, br="fix/canary", st="MERGED", sha="y")],
          GOC: [P(850, br="fix/obs", sha="d8")]}
    xem = {735: {"state": "OPEN", "headRefOid": "moi"}, 726: {"state": "MERGED", "headRefOid": "x"}}
    return luot, pr, xem


def test_chay_kho_khong_huy_gi_va_bao_ma_1(capsys):
    luot, pr, xem = _ca_that()
    g = GhGia(luot, pr, xem)
    assert D.chay(ap_dung=False, im=False, goi=g) == 1
    assert g.huy == []
    ra = capsys.readouterr().out
    assert "101" in ra and "103" in ra and "2 PHÍ" in ra and "chạy khô" in ra


def test_ap_dung_chi_huy_luot_phi_va_xac_nhan_xong(capsys):
    luot, pr, xem = _ca_that()
    g = GhGia(luot, pr, xem, tre=1)
    ngu = []
    assert D.chay(ap_dung=True, im=True, goi=g, ngu=ngu.append, dong_ho=lambda: 0.0) == 0
    assert sorted(g.huy) == [101, 103], "chỉ lượt đầu cũ PR#735 và lượt PR#726 đã gộp"
    assert all(a[3].endswith("/force-cancel") for a in g.goi if a[:3] == ["api", "-X", "POST"])
    assert len(ngu) == 1


def test_doc_lai_pr_ngay_truoc_khi_huy():
    """Giữa lúc phân loại và lúc huỷ, PR được đặt lại đúng về commit của lượt ⇒ không còn phí, KHÔNG huỷ."""
    luot, pr, xem = _ca_that()
    xem[735] = {"state": "OPEN", "headRefOid": "cu"}
    g = GhGia(luot, pr, xem)
    D.chay(ap_dung=True, im=True, goi=g, ngu=lambda s: None, dong_ho=lambda: 0.0)
    assert 101 not in g.huy and 103 in g.huy


def test_xac_nhan_co_han_roi_bao_ma_1(capsys):
    luot, pr, xem = _ca_that()
    g = GhGia(luot, pr, xem, khong_bao_gio_xong=True)
    t = [0.0]

    def ngu(s):
        t[0] += s
    assert D.chay(ap_dung=True, im=True, goi=g, ngu=ngu, dong_ho=lambda: t[0]) == 1
    assert t[0] <= D.HAN_XAC_NHAN_GIAY + D.NHIP_XAC_NHAN_GIAY, "chờ xác nhận phải có hạn"
    assert "CHƯA xác nhận" in capsys.readouterr().out


def test_khong_do_duoc_la_ma_3_khong_bao_gio_bao_sach(capsys):
    g = GhGia(hong=True)
    assert D.chay(ap_dung=True, im=True, goi=g) == 3
    ra = capsys.readouterr().out
    assert "CHƯA ĐO ĐƯỢC" in ra and "🟢" not in ra and g.huy == []


def test_im_khi_on_khong_in_khi_sach(capsys):
    g = GhGia(luot={YK: [R(1, sha="moi")]}, pr={YK: [P(1, sha="moi")]})
    assert D.chay(ap_dung=False, im=True, goi=g, repos={YK: NEN_YK}) == 0
    assert capsys.readouterr().out == ""


def test_gh_thu_lai_roi_moi_bao_khong_do_duoc(monkeypatch):
    lan = []

    class Kq:
        def __init__(self, ma):
            self.returncode, self.stdout, self.stderr = ma, "ok" if ma == 0 else "", "hết giờ"

    def run(*a, **k):
        lan.append(1)
        return Kq(1 if len(lan) < 3 else 0)
    monkeypatch.setattr(D.subprocess, "run", run)
    monkeypatch.setattr(D.time, "sleep", lambda s: None)
    assert D._gh(["api", "x"]) == "ok" and len(lan) == 3
    lan.clear()
    monkeypatch.setattr(D.subprocess, "run", lambda *a, **k: Kq(1))
    with pytest.raises(D.KhongDoDuoc):
        D._gh(["api", "x"])


# ───────────────────────────── kiểm nhanh / phóng nền (cho tu_sua_chua) ─────────────────────────────
def test_kiem_nhanh(tmp_path):
    kq, khoa = tmp_path / "kq.json", tmp_path / "x.khoa"
    t = 1_000_000.0
    assert D.kiem_nhanh(bay_gio=t, tep_ket_qua=kq, tep_khoa=khoa, co_gh=False)[0] == 0   # không áp dụng
    assert D.kiem_nhanh(bay_gio=t, tep_ket_qua=kq, tep_khoa=khoa, co_gh=True)[0] == 1    # chưa từng chạy
    D.ghi_ket_qua(0, "sạch", kq, bay_gio=t - 60)
    assert D.kiem_nhanh(bay_gio=t, tep_ket_qua=kq, tep_khoa=khoa, co_gh=True)[0] == 0    # mới, sạch
    D.ghi_ket_qua(0, "sạch", kq, bay_gio=t - D.CHU_KY_GIAY - 1)
    assert D.kiem_nhanh(bay_gio=t, tep_ket_qua=kq, tep_khoa=khoa, co_gh=True)[0] == 1    # cũ
    khoa.write_text("1", encoding="utf-8")
    import os
    os.utime(khoa, (t, t))
    assert D.kiem_nhanh(bay_gio=t, tep_ket_qua=kq, tep_khoa=khoa, co_gh=True)[0] == 0    # đang dọn ở nền
    D.ghi_ket_qua(3, "CHƯA ĐO ĐƯỢC", kq, bay_gio=t - 60)
    ma, loi = D.kiem_nhanh(bay_gio=t, tep_ket_qua=kq, tep_khoa=khoa, co_gh=True)
    assert ma == 1 and "mã 3" in loi, "lỗi lượt trước không được ẩn sau «đang dọn»"


def test_phong_nen(tmp_path):
    khoa = tmp_path / "k" / "x.khoa"
    assert D.phong_nen(tep_khoa=khoa, moi_truong={"CLAUDE_CODE_REMOTE": "true"}) == "cloud"
    lenh = []
    assert D.phong_nen(spawner=lenh.append, tep_khoa=khoa, moi_truong={}) == "da_phong"
    assert lenh[0][-3:] == ["--ap-dung", "--im-khi-on", "--trong-nen"]
    assert D.phong_nen(spawner=lenh.append, tep_khoa=khoa, moi_truong={}) == "dang_chay"
    D.nha_khoa(khoa)

    def hong(_):
        raise OSError("không tạo được tiến trình")
    assert D.phong_nen(spawner=hong, tep_khoa=khoa, moi_truong={}) == "loi_phong"
    assert not khoa.exists(), "phóng hỏng phải nhả khoá"


def test_luot_nen_ghi_ket_qua_va_nha_khoa(tmp_path):
    kq, khoa = tmp_path / "kq.json", tmp_path / "x.khoa"
    assert D.lay_khoa(khoa)
    assert D.chay_trong_nen(tep_khoa=khoa, tep_ket_qua=kq, goi=GhGia(hong=True)) == 3
    d = D.doc_ket_qua(kq)
    assert d["ma"] == 3 and "CHƯA ĐO ĐƯỢC" in d["dau_ra"] and not khoa.exists()


def test_tu_sua_chua_noi_day():
    """Công cụ không ai gọi thì với dây chuyền hằng ngày nó không tồn tại (BH41)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_tsc_ci_phi", Path(__file__).resolve().parent / "tu_sua_chua.py")
    ts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ts)
    muc = [v for v in ts.VIEC_MAY if any("don_luot_ci_phi.py" in str(x) for x in (v[1] or []) + (v[2] or []))]
    assert len(muc) == 1
    _nhan, kiem, sua, cloud = muc[0]
    assert "--kiem-nhanh" in kiem and "--im-khi-on" in kiem
    assert sua and "--phong-nen" in sua and "--ap-dung" not in sua, "hook 60 giây: phải phóng nền, không chạy mạng"
    assert cloud is False
