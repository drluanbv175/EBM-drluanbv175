"""Chạy lại lượt CI đỏ CHỈ VÌ THIẾU MÁY (22/12/2026) — không bao giờ che một lỗi thật bằng cách thử lại tới khi xanh.

Ca thật: PR#879 đỏ ba lần liền vì `kiem-ket-noi-macos` không được cấp máy trong 15 phút (job «cancelled», không tên máy, không
bước nào, chú thích «The job was not acquired by Runner of type hosted even after multiple attempts»), `ci-ok` đỏ theo; ba lane
Linux/Windows xanh. Ngoại tuyến, `gh` giả.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import don_luot_ci_phi as D  # noqa: E402
from test_don_luot_ci_phi_20261221 import GOC, GhGia, P, R  # noqa: E402

THIEU = "The job was not acquired by Runner of type hosted even after multiple attempts"
NEN = {GOC: D.REPOS[GOC]}


def J(i, ten, kl="success", may="GitHub Actions 1", buoc=({"name": "x"},)):
    return {"id": i, "name": ten, "conclusion": kl, "runner_name": may, "steps": list(buoc)}


def J_THIEU(i=11, ten="kiem-ket-noi-macos"):
    return J(i, ten, "cancelled", "", ())


CI_OK_DO = J(19, "ci-ok", "failure")


class GhThieuMay(GhGia):
    """Thêm: danh sách job của lượt, chú thích của job, và lệnh chạy lại."""

    def __init__(self, *a, jobs=None, chu_thich=None, chay_lai_loi=False, trang_thai="queued", **k):
        super().__init__(*a, **k)
        self.jobs, self.chu_thich = jobs or {}, chu_thich or {}
        self.chay_lai_loi, self.trang_thai = chay_lai_loi, trang_thai
        self.da_chay_lai: list[int] = []

    def __call__(self, args):
        cuoi = args[-1]
        if args[0] == "api" and cuoi.endswith("/rerun-failed-jobs"):
            self.goi.append(list(args))
            self.da_chay_lai.append(int(cuoi.split("/")[-2]))
            if self.chay_lai_loi:
                raise D.KhongDoDuoc("403 (giả)")
            return ""
        if args[0] == "api" and "/jobs?" in cuoi:
            self.goi.append(list(args))
            return "\n".join(json.dumps(j) for j in self.jobs[int(cuoi.split("/runs/")[1].split("/")[0])])
        if args[0] == "api" and cuoi.endswith("/annotations"):
            self.goi.append(list(args))
            i = int(cuoi.split("/")[-2])
            return json.dumps([{"message": m} for m in self.chu_thich.get(i, [])])
        if args[0] == "api" and cuoi == ".status" and self.da_chay_lai:
            return self.trang_thai + "\n"
        return super().__call__(args)


def _ca(jobs, *, chu_thich=None, sha="moi", pr=None, lan=1, st="failure", **k):
    run = {**R(301, ev="push", br="fix/endnote", sha=sha, st=st, repo=GOC, ten="kiem-tinh-da-nen"), "run_attempt": lan}
    pr = P(879, br="fix/endnote", sha="moi") if pr is None else pr
    return GhThieuMay({GOC: [run]}, {GOC: [pr]}, {879: {"state": pr["state"], "headRefOid": pr["headRefOid"]}},
                      jobs={301: jobs}, chu_thich={11: [THIEU]} if chu_thich is None else chu_thich, **k)


def _chay(g, ap_dung=True):
    return D.chay(ap_dung=ap_dung, im=True, goi=g, repos=NEN, ngu=lambda s: None, dong_ho=lambda: 0.0)


def test_ca_that_879_duoc_chay_lai(capsys):
    g = _ca([J(1, "kiem-tinh (ubuntu)"), J(2, "kiem-tinh (windows)"), J_THIEU(), CI_OK_DO])
    assert _chay(g) == 0
    assert g.da_chay_lai == [301] and g.huy == []
    ra = capsys.readouterr().out
    assert "PR#879" in ra and "đã cho chạy lại" in ra


def test_chay_kho_chi_bao_khong_chay_lai(capsys):
    g = _ca([J_THIEU(), CI_OK_DO])
    assert _chay(g, ap_dung=False) == 1
    assert g.da_chay_lai == [] and "THIẾU MÁY" in capsys.readouterr().out


@pytest.mark.parametrize("jobs, chu_thich", [
    ([J_THIEU(), J(2, "kiem-tinh (windows)", "failure"), CI_OK_DO], None),            # có lỗi THẬT ở lane khác
    ([J(11, "kiem-ket-noi-macos", "failure"), CI_OK_DO], None),                       # chính lane macOS chạy và đỏ
    ([J(11, "kiem-ket-noi-macos", "cancelled"), CI_OK_DO], None),                     # có máy rồi mới bị huỷ (quá giờ)
    ([J(11, "kiem-ket-noi-macos", "cancelled", ""), CI_OK_DO], None),                 # đã chạy được bước ⇒ không phải thiếu máy
    ([J(11, "kiem-ket-noi-macos", "cancelled", buoc=()), CI_OK_DO], None),            # đã có máy, chưa kịp chạy bước nào
    ([J_THIEU(), CI_OK_DO], {11: []}),                                                # người huỷ tay khi còn xếp hàng
    ([J_THIEU(), J_THIEU(12, "kiem-tinh (windows)"), CI_OK_DO], {11: [THIEU]}),       # chỉ MỘT trong hai chứng minh được
    ([J(1, "kiem-tinh (ubuntu)"), CI_OK_DO], None),                                   # chỉ job tổng hợp đỏ — chưa rõ vì sao
])
def test_khong_chung_minh_duoc_thieu_may_thi_giu(jobs, chu_thich):
    g = _ca(jobs, chu_thich=chu_thich)
    assert _chay(g) == 0 and g.da_chay_lai == []


@pytest.mark.parametrize("k", [
    {"sha": "cu"},                                                    # lượt của commit đã bị thay
    {"pr": P(879, br="fix/endnote", st="MERGED", sha="moi")},         # PR đã gộp
])
def test_chi_chay_lai_dau_pr_dang_mo(k):
    """Lọc ngay từ bước TÌM (không dựa vào lần đọc lại PR trước khi gọi): không tốn lượt hỏi job, không báo «thiếu máy» giả."""
    g = _ca([J_THIEU(), CI_OK_DO], **k)
    assert D.tim_thieu_may(GOC, g) == [] and not any("/jobs?" in a[-1] for a in g.goi)
    assert _chay(g) == 0 and g.da_chay_lai == []


def test_pr_doi_ngay_truoc_khi_chay_lai_thi_bo_qua(capsys):
    g = _ca([J_THIEU(), CI_OK_DO])
    g.pr_xem[879] = {"state": "MERGED", "headRefOid": "moi"}
    assert _chay(g) == 0 and g.da_chay_lai == [] and "bỏ qua" in capsys.readouterr().out


def test_qua_tran_thi_bao_ma_1_khong_chay_nua(capsys):
    g = _ca([J_THIEU(), CI_OK_DO], lan=D.TRAN_LAN_CHAY)
    assert _chay(g) == 1 and g.da_chay_lai == []
    assert "QUÁ TRẦN" in capsys.readouterr().out
    g = _ca([J_THIEU(), CI_OK_DO], lan=D.TRAN_LAN_CHAY - 1)
    assert _chay(g) == 0 and g.da_chay_lai == [301]


def test_goi_chay_lai_loi_thi_hoi_trang_thai_that(capsys):
    """Phiên khác vừa bấm chạy lại ⇒ GitHub trả 403 nhưng lượt ĐANG chạy: không phải lỗi. Lượt vẫn đứng yên ⇒ mã 1."""
    assert _chay(_ca([J_THIEU(), CI_OK_DO], chay_lai_loi=True, trang_thai="queued")) == 0
    assert _chay(_ca([J_THIEU(), CI_OK_DO], chay_lai_loi=True, trang_thai="completed")) == 1
    assert "chưa chạy lại được" in capsys.readouterr().out


def test_ca_hai_ket_luan_deu_duoc_xet_va_co_moc_ngay():
    """Workflow không có job tổng hợp thì lượt mang kết luận «cancelled», không phải «failure»."""
    g = _ca([J_THIEU()], st="cancelled")
    assert _chay(g) == 0 and g.da_chay_lai == [301]
    g = GhGia()
    D.lay_luot_hong(GOC, g, bay_gio=1_797_944_400.0)      # 22/12/2026 13:00 UTC
    assert [a[-1].split("status=")[1].split("&")[0] for a in g.goi] == ["failure", "cancelled"]
    assert all(a[-1].endswith("created=%3E%3D2026-12-20T13:00:00Z") for a in g.goi), g.goi


def test_huy_luot_phi_truoc_roi_moi_chay_lai():
    """Nhường suất máy: lượt phí phải được huỷ trước khi xin thêm máy."""
    g = _ca([J_THIEU(), CI_OK_DO])
    g.luot[GOC].append(R(302, ev="push", br="fix/cu", sha="x", repo=GOC))
    g.pr[GOC].append(P(870, br="fix/cu", st="MERGED", sha="x"))
    g.pr_xem[870] = {"state": "MERGED", "headRefOid": "x"}
    assert _chay(g) == 0 and g.huy == [302] and g.da_chay_lai == [301]
    post = [a[-1].rsplit("/", 1)[1] for a in g.goi if a[:3] == ["api", "-X", "POST"]]
    assert post == ["force-cancel", "rerun-failed-jobs"]


def test_job_tong_hop_khop_workflow_that():
    """Tên job tổng hợp phải là tên THẬT trong workflow repo gốc — đổi tên mà quên ở đây thì không bao giờ chạy lại."""
    yml = (Path(__file__).resolve().parent.parent / ".github" / "workflows" / "kiem-tinh-da-nen.yml").read_text(encoding="utf-8")
    assert "ci-ok" in D.JOB_TONG_HOP and "\n    name: ci-ok\n" in yml
    assert "kiem-ket-noi-macos" not in D.JOB_TONG_HOP and "\n  kiem-ket-noi-macos:\n" in yml
