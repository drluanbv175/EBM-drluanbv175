"""Cảm biến CI của `tu_de_xuat_viec.py` bỏ qua lượt bị hàng đợi HUỶ — 29/11/2026.

Ca thật: offline-ci repo y khoa (nhánh mặc định) có lượt 12:04 và 12:20 bị concurrency huỷ xen giữa hai lượt xanh;
cảm biến lấy «lượt hoàn tất mới nhất» = lượt huỷ ⇒ hòm việc báo «Chưa đọc được phán quyết (thấy: cancelled)» dù phán
quyết mới nhất thật là xanh. Khoá:
  • đường API: chọn lượt đầu KHÔNG bị huỷ trong `per_page=10`; nhánh của lượt ĐƯỢC CHỌN vẫn phải khớp;
  • cả loạt bị huỷ ⇒ vẫn trả «cancelled» (🟡), KHÔNG BAO GIỜ thành xanh; rỗng ⇒ «» + giác quan chết;
  • đường `gh`: lời gọi thật mang `--limit 10` và biểu thức jq chung; biểu thức jq được chạy THẬT bằng `jq` khi máy
    có (CI ubuntu có sẵn) — cùng bộ ca với `chon_run_co_phan_quyet`.

Ngoại tuyến: `urlopen` giả, `_chay` giả, repo git dựng trong thư mục tạm.
"""
from __future__ import annotations

import importlib.util
import io
import json
import shutil
import subprocess
from pathlib import Path

import pytest

_TEP = Path(__file__).resolve().parent / "tu_de_xuat_viec.py"
_sp = importlib.util.spec_from_file_location("tu_de_xuat_viec_bo_huy", _TEP)
M = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(M)

HUY = {"conclusion": "cancelled", "head_branch": "master"}
XANH = {"conclusion": "success", "head_branch": "master"}
DO = {"conclusion": "failure", "head_branch": "master"}

# (danh sách lượt mới → cũ, kết luận kỳ vọng) — dùng chung cho Python lẫn jq
CA = [
    ([HUY, XANH, DO], "success"),     # lượt huỷ ở đầu không che lượt xanh ngay sau
    ([HUY, HUY, DO, XANH], "failure"),  # đỏ sau hai lượt huỷ vẫn là ĐỎ — bỏ huỷ không được làm mất đỏ
    ([DO, XANH], "failure"),          # không có lượt huỷ ⇒ y như cũ
    ([HUY, HUY], "cancelled"),        # cả loạt bị huỷ ⇒ không có phán quyết, KHÔNG xanh
]


def _repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "remote", "add", "origin", "https://github.com/chu/kho"], check=True)
    return tmp_path


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _gia(payload, bat=None):
    def mo(req, timeout=0):
        bat is not None and bat.append(req.full_url)
        return _Resp(json.dumps(payload).encode())
    return mo


@pytest.fixture(autouse=True)
def _sach():
    M._GIAC_QUAN_CHET.clear()
    M._SO_GIAC_QUAN["chay"] = 0
    M._MANG_GH["hong"] = False


@pytest.mark.parametrize("runs,ky_vong", CA)
def test_api_chon_luot_khong_bi_huy(tmp_path, runs, ky_vong):
    bat: list[str] = []
    kq = M.doc_ci_qua_api(_repo(tmp_path), "ci.yml", "master", urlopen=_gia({"workflow_runs": runs}, bat))
    assert kq == ky_vong
    assert "per_page=10" in bat[0] and "status=completed" in bat[0]
    assert M._GIAC_QUAN_CHET == []


def test_api_ca_loat_bi_huy_khong_bao_gio_xanh(tmp_path):
    kq = M.doc_ci_qua_api(_repo(tmp_path), "ci.yml", "master", urlopen=_gia({"workflow_runs": [HUY, HUY, HUY]}))
    assert kq == "cancelled" and kq not in ("success", "")


def test_api_nhanh_cua_luot_duoc_chon_van_phai_khop(tmp_path):
    """Lượt không-huỷ đầu tiên lại thuộc nhánh khác ⇒ không đo được (không đọc nhánh khác thành phán quyết)."""
    la = {"conclusion": "success", "head_branch": "claude/x"}
    kq = M.doc_ci_qua_api(_repo(tmp_path), "ci.yml", "master", urlopen=_gia({"workflow_runs": [HUY, la, DO]}))
    assert kq == "" and len(M._GIAC_QUAN_CHET) == 1


def test_api_rong_van_la_giac_quan_chet(tmp_path):
    kq = M.doc_ci_qua_api(_repo(tmp_path), "ci.yml", "master", urlopen=_gia({"workflow_runs": []}))
    assert kq == "" and len(M._GIAC_QUAN_CHET) == 1


def test_duong_gh_goi_dung_so_luot_va_bieu_thuc_jq(tmp_path, monkeypatch):
    bat: list[list[str]] = []

    def chay_gia(lenh, giay=0, cwd=None):
        bat.append(lenh)
        return "success master\n"

    monkeypatch.setattr(M, "_chay", chay_gia)
    monkeypatch.setattr(M, "_nhanh_mac_dinh", lambda *a, **k: "master")
    kq, nhanh = M.doc_ci_mot_repo("kho · ci.yml", _repo(tmp_path), "ci.yml", co_gh=True)
    assert (kq, nhanh) == ("success", "master")
    lenh = bat[0]
    assert lenh[lenh.index("--limit") + 1] == "10"
    assert lenh[lenh.index("--status") + 1] == "completed"
    assert lenh[lenh.index("--jq") + 1] == M._JQ_RUN_CO_PHAN_QUYET


@pytest.mark.skipif(not shutil.which("jq"), reason="máy không có jq — phần Python cùng luật đã kiểm ở trên")
@pytest.mark.parametrize("runs,ky_vong", [*CA, ([], "")])
def test_bieu_thuc_jq_cung_luat_voi_python(runs, ky_vong):
    du_lieu = [{"conclusion": r["conclusion"], "headBranch": r["head_branch"]} for r in runs]
    r = subprocess.run(["jq", "-r", M._JQ_RUN_CO_PHAN_QUYET], input=json.dumps(du_lieu), capture_output=True,
                       text=True, check=True)
    ok, kq, nhanh = M._doc_tra_loi_gh(r.stdout)
    assert ok and kq == ky_vong
    assert nhanh == ("master" if runs else "")
    chon = M.chon_run_co_phan_quyet(runs)
    assert (chon or {}).get("conclusion", "") == ky_vong
