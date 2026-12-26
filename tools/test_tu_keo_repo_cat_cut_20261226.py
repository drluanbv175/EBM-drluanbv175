"""tu_keo_repo.py — tệp vừa kéo bị CẮT CỤT thì lấy lại từ kho (26/12/2026). Ngoại tuyến.

Đo thật 26/12: sau lần kéo 18:11, `tools/run_g7_auto.py` của cây chính y khoa còn 983.040/1.092.981 byte (đúng 15 khối
64 KiB), là phần đầu nguyên vẹn của bản trong kho; công cụ vẫn in «🟢 khớp GitHub» vì chỉ so HEAD. Mỗi ca dựng origin
TRẦN + hai bản clone trong tmp; ca «không được đụng» kiểm nội dung tệp trên đĩa còn nguyên.
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

_TOOLS = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("tu_keo_repo_cat_cut_20261226", _TOOLS / "tu_keo_repo.py")
TKR = importlib.util.module_from_spec(_spec)
sys.modules["tu_keo_repo_cat_cut_20261226"] = TKR
_spec.loader.exec_module(TKR)

NHANH = {"EBM-drluanbv175": "master"}
MOI = "".join(f"dòng {i}: nội dung bản mới\n" for i in range(6000)).encode("utf-8")
CUT = MOI[:65536]


def _g(cwd: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if k not in TKR._BIEN_GIT_DINH_VI}
    env.update(GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env, check=True, timeout=60)
    return r.stdout.strip()


@pytest.fixture
def cay(tmp_path: Path) -> Path:
    """Cây `a` lạc hậu một commit: origin có `to.py` bản mới; `khac.py` không đổi trong commit đó."""
    origin = tmp_path / "EBM-drluanbv175.git"
    _g(tmp_path, "init", "-q", "--bare", str(origin))
    _g(origin, "symbolic-ref", "HEAD", "refs/heads/master")
    for ten in ("a", "b"):
        _g(tmp_path, "clone", "-q", "-c", "core.autocrlf=false", str(origin), str(tmp_path / ten))
        _g(tmp_path / ten, "config", "core.autocrlf", "false")
        _g(tmp_path / ten, "checkout", "-q", "-B", "master")
        if ten == "a":
            (tmp_path / ten / "to.py").write_bytes(b"ban cu\n")
            (tmp_path / ten / "khac.py").write_bytes(MOI)
            _g(tmp_path / ten, "add", ".")
            _g(tmp_path / ten, "commit", "-q", "-m", "c1")
            _g(tmp_path / ten, "push", "-q", "origin", "master")
    b = tmp_path / "b"
    (b / "to.py").write_bytes(MOI)
    _g(b, "commit", "-qam", "c2")
    _g(b, "push", "-q", "origin", "master")
    return tmp_path / "a"


def _keo_tay(a: Path) -> None:
    """Một tiến trình KHÁC kéo (đúng ca 26/12: lượt của công cụ chỉ thấy «khớp»)."""
    _g(a, "fetch", "-q", "origin", "master")
    _g(a, "merge", "-q", "--ff-only", "origin/master")


def _cat(a: Path, ten: str, noi_dung: bytes = CUT, tre: float = 0) -> None:
    """Cắt tệp; giờ ghi = lúc HEAD đổi + `tre` giây."""
    (a / ten).write_bytes(noi_dung)
    moc = int(TKR.re.search(r"\{(\d+)", _g(a, "reflog", "show", "-1", "--date=unix", "--format=%gd", "HEAD")).group(1))
    os.utime(a / ten, (moc + tre, moc + tre))


def _chay(a: Path, ap_dung: bool = True, im: bool = False) -> int:
    return TKR.chay(ap_dung, im, cac_cay=[a], an_toan=lambda _: 0, moi_truong={}, nhanh_chinh=NHANH)


def test_cay_da_khop_ma_tep_cut_thi_lay_lai_va_noi_ra_ca_khi_im(cay, capsys):
    _keo_tay(cay)
    _cat(cay, "to.py")
    assert _chay(cay, im=True) == 0
    ra = capsys.readouterr().out
    assert (cay / "to.py").read_bytes() == MOI
    assert "cắt cụt, đã lấy lại đủ" in ra and f"to.py ({len(CUT)}/{len(MOI)} byte)" in ra
    assert _g(cay, "status", "--porcelain") == ""
    assert _chay(cay, im=True) == 0 and capsys.readouterr().out == ""      # lượt sau: im, không báo lại


def test_chi_kiem_thi_bao_do_va_khong_ghi(cay, capsys):
    _keo_tay(cay)
    _cat(cay, "to.py")
    assert _chay(cay, ap_dung=False) == 1
    ra = capsys.readouterr().out
    assert "CẮT CỤT" in ra and "🟢" not in ra
    assert (cay / "to.py").read_bytes() == CUT


def test_chinh_lan_keo_cua_cong_cu_bi_cat_thi_lay_lai_ngay_trong_luot(cay, monkeypatch, capsys):
    that = TKR._tua_nhanh

    def keo_roi_cat(c, ref, bo_qua):
        kq = that(c, ref, bo_qua)
        _cat(c, "to.py")
        return kq

    monkeypatch.setattr(TKR, "_tua_nhanh", keo_roi_cat)
    assert _chay(cay) == 0
    assert "đã kéo 1 commit" in capsys.readouterr().out
    assert (cay / "to.py").read_bytes() == MOI


def test_ghi_sau_lan_keo_thi_de_nguyen(cay, capsys):
    """Có người bỏ phần cuối tệp SAU khi kéo: cũng là phần đầu của bản trong kho nhưng là bản sửa."""
    _keo_tay(cay)
    _cat(cay, "to.py", tre=TKR.TRE_HEAD_GIAY + 60)
    assert _chay(cay) == 0
    assert (cay / "to.py").read_bytes() == CUT
    assert "🟢" in capsys.readouterr().out


def test_khac_chu_thi_de_nguyen(cay):
    _keo_tay(cay)
    _cat(cay, "to.py", CUT[:-1] + b"#")
    assert _chay(cay) == 0
    assert (cay / "to.py").read_bytes() == CUT[:-1] + b"#"


def test_tep_khong_thuoc_lan_keo_thi_de_nguyen(cay):
    """`khac.py` đang bị bỏ phần cuối từ TRƯỚC, lần kéo không ghi nó ⇒ là việc của phiên khác."""
    _keo_tay(cay)
    _cat(cay, "khac.py", tre=-3600)
    assert _chay(cay) == 0
    assert (cay / "khac.py").read_bytes() == CUT


def test_da_xep_vao_chi_muc_thi_de_nguyen(cay):
    _keo_tay(cay)
    _cat(cay, "to.py", CUT + b"x")
    _g(cay, "add", "to.py")
    _cat(cay, "to.py")
    assert _chay(cay) == 0
    assert (cay / "to.py").read_bytes() == CUT


def test_ghi_lai_khong_duoc_thi_bao_do(cay, monkeypatch, capsys):
    _keo_tay(cay)
    _cat(cay, "to.py")
    that = TKR._git
    monkeypatch.setattr(TKR, "_git", lambda c, *a, **k: (1, "") if a[0] == "checkout-index" else that(c, *a, **k))
    assert _chay(cay, im=True) == 1
    assert "chưa lấy lại được" in capsys.readouterr().out


def test_khong_do_duoc_thi_khong_noi_la_khong_co(cay, monkeypatch, capsys):
    _keo_tay(cay)
    _cat(cay, "to.py")
    monkeypatch.setattr(TKR, "_git_byte", lambda *a, **k: None)
    assert _chay(cay) == 0
    assert "⚪" in capsys.readouterr().out
    assert (cay / "to.py").read_bytes() == CUT


def test_tep_rong_cung_la_cat_cut_va_cay_moi_clone_thi_khong_soi(cay):
    assert TKR.tep_cat_cut(cay.parent / "b") is not None
    _keo_tay(cay)
    _cat(cay, "to.py", b"")
    assert TKR.tep_cat_cut(cay) == [("to.py", 0, len(MOI))]
    moi = cay.parent / "clone-moi"
    _g(cay.parent, "clone", "-q", str(cay.parent / "EBM-drluanbv175.git"), str(moi))
    assert TKR.tep_cat_cut(moi) == []
