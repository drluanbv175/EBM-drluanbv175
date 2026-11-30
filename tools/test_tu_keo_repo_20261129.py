"""tu_keo_repo.py — tự kéo (chỉ tua nhanh) cây chính khi mở phiên (29/11/2026). Ngoại tuyến.

Bác sĩ: «Tiếp tục làm 2 vấn đề còn lại, PR xanh thì gộp cho tôi» (sau câu hỏi «Có tự động tải repo…chưa»). Mỗi ca
dựng một origin TRẦN + bản clone ngay trong tmp (không mạng, không đụng repo thật); chốt an toàn OneDrive được thay
bằng hàm giả để đếm số lần gọi. Mọi ca «không được kéo» đều kiểm HEAD và tệp làm việc KHÔNG đổi.
"""
from __future__ import annotations

import ast
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

_TOOLS = Path(__file__).resolve().parent


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


TKR = _load(_TOOLS / "tu_keo_repo.py", "tu_keo_repo_20261129")
_DINH_VI = TKR._BIEN_GIT_DINH_VI


def _g(cwd: Path, *args: str) -> str:
    """git cho fixture — gột biến GIT_* định vị (chạy dưới hook pre-commit), không ký, không hook."""
    env = {k: v for k, v in os.environ.items() if k not in _DINH_VI}
    env.update(GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env, check=True, timeout=60)
    return r.stdout.strip()


def _commit(cay: Path, ten: str, noi_dung: str, msg: str) -> None:
    (cay / ten).write_text(noi_dung, encoding="utf-8", newline="\n")
    _g(cay, "add", ten)
    _g(cay, "commit", "-q", "-m", msg)


@pytest.fixture
def kho(tmp_path_factory: pytest.TempPathFactory):
    """origin trần tên «EBM-drluanbv175.git» (⇒ nhánh chính khai báo `master`), cây `a` LẠC HẬU 1 commit so với
    origin do cây `b` đẩy lên. Thư mục tạm ngắn (Windows MAX_PATH)."""
    tmp = tmp_path_factory.mktemp("k")
    origin = tmp / "EBM-drluanbv175.git"
    _g(tmp, "init", "-q", "--bare", str(origin))
    _g(origin, "symbolic-ref", "HEAD", "refs/heads/master")
    a = tmp / "a"
    _g(tmp, "clone", "-q", str(origin), str(a))
    _g(a, "checkout", "-q", "-B", "master")
    _commit(a, "x.txt", "1\n", "c1")
    _commit(a, "y.txt", "y\n", "c1b")
    _g(a, "push", "-q", "origin", "master")
    b = tmp / "b"
    _g(tmp, "clone", "-q", str(origin), str(b))
    _commit(b, "x.txt", "2\n", "c2")
    _g(b, "push", "-q", "origin", "master")
    return origin, a, b


class _AnToan:
    def __init__(self, ma: int = 0):
        self.ma, self.goi = ma, 0

    def __call__(self, _goc: Path) -> int:
        self.goi += 1
        return self.ma


def _head(cay: Path) -> str:
    return _g(cay, "rev-parse", "HEAD")


def _chay(a: Path, ap_dung: bool = True, an_toan: _AnToan | None = None, moi_truong: dict | None = None) -> int:
    return TKR.chay(ap_dung, im=False, cac_cay=[a], an_toan=an_toan or _AnToan(0),
                    moi_truong={} if moi_truong is None else moi_truong)


def test_keo_tua_nhanh_khi_cay_sach(kho, capsys):
    origin, a, b = kho
    assert _chay(a) == 0
    assert _head(a) == _head(b)
    assert (a / "x.txt").read_text(encoding="utf-8") == "2\n"
    assert "đã kéo 1 commit" in capsys.readouterr().out
    assert TKR.chay(False, im=True, cac_cay=[a], an_toan=_AnToan(0), moi_truong={}) == 0   # lượt kiểm lại: khớp


def test_che_do_kiem_khong_doi_cay(kho, capsys):
    _, a, _ = kho
    truoc = _head(a)
    assert _chay(a, ap_dung=False) == 1
    assert _head(a) == truoc
    assert "kéo được (chạy --ap-dung)" in capsys.readouterr().out


def test_lech_hai_phia_khong_tu_gop(kho, capsys):
    _, a, _ = kho
    _commit(a, "z.txt", "z\n", "cục bộ chưa đẩy")
    truoc = _head(a)
    assert _chay(a) == 1
    assert _head(a) == truoc
    assert "lệch hai phía" in capsys.readouterr().out


def test_sai_nhanh_khong_doi_nhanh_ho(kho, capsys):
    _, a, _ = kho
    _g(a, "checkout", "-q", "-b", "khac")
    truoc = _head(a)
    assert _chay(a) == 1
    assert _g(a, "rev-parse", "--abbrev-ref", "HEAD") == "khac"
    assert _head(a) == truoc
    assert "không đổi nhánh hộ" in capsys.readouterr().out


def test_sua_doi_chua_commit_trung_tep_git_tu_choi_va_giu_nguyen(kho, capsys):
    _, a, _ = kho
    (a / "x.txt").write_text("đang sửa dở của phiên khác\n", encoding="utf-8")
    truoc = _head(a)
    assert _chay(a) == 1
    assert _head(a) == truoc
    assert (a / "x.txt").read_text(encoding="utf-8") == "đang sửa dở của phiên khác\n"
    assert "git từ chối tua nhanh" in capsys.readouterr().out


def test_sua_doi_chua_commit_khac_tep_van_keo_va_giu_sua_doi(kho):
    _, a, b = kho
    (a / "y.txt").write_text("sửa dở tệp khác\n", encoding="utf-8")
    assert _chay(a) == 0
    assert _head(a) == _head(b)
    assert (a / "y.txt").read_text(encoding="utf-8") == "sửa dở tệp khác\n"


@pytest.mark.parametrize("ma", [2, 99])
def test_an_toan_onedrive_do_hoac_khong_chay_duoc_thi_khong_keo(kho, capsys, ma):
    _, a, _ = kho
    truoc = _head(a)
    at = _AnToan(ma)
    assert _chay(a, an_toan=at) == 1
    assert _head(a) == truoc and at.goi == 1
    out = capsys.readouterr().out
    assert ("🔴 DỪNG" if ma == 2 else "chưa biết an toàn") in out


def test_vang_van_keo(kho):
    _, a, b = kho
    assert _chay(a, an_toan=_AnToan(1)) == 0
    assert _head(a) == _head(b)


def test_khong_goi_chot_an_toan_khi_khong_co_gi_de_keo(kho):
    _, a, b = kho
    _g(a, "pull", "-q", "--ff-only", "origin", "master")
    at = _AnToan(0)
    assert _chay(a, an_toan=at) == 0
    assert at.goi == 0                                    # chốt ~10 giây chỉ chạy khi thật sự có commit cần kéo


def test_phien_cloud_khong_lam_gi(kho):
    _, a, _ = kho
    truoc = _head(a)
    at = _AnToan(0)
    assert _chay(a, an_toan=at, moi_truong={"CLAUDE_CODE_REMOTE": "true"}) == 0
    assert _head(a) == truoc and at.goi == 0


def test_khong_hoi_duoc_github_la_chua_kiem_khong_phai_loi(kho, capsys):
    _, a, _ = kho
    _g(a, "remote", "set-url", "origin", str(a.parent / "khong-ton-tai" / "EBM-drluanbv175.git"))
    truoc = _head(a)
    assert _chay(a) == 0
    assert _head(a) == truoc
    assert "chưa kiểm được" in capsys.readouterr().out


def test_thao_tac_git_do_thi_khong_keo(kho, capsys):
    _, a, _ = kho
    _g(a, "fetch", "-q", "origin")
    merge_head = Path(_g(a, "rev-parse", "--path-format=absolute", "--git-path", "MERGE_HEAD"))
    merge_head.write_text(_g(a, "rev-parse", "origin/master") + "\n", encoding="utf-8")
    truoc = _head(a)
    assert _chay(a) == 1
    assert _head(a) == truoc
    assert "thao tác git dở" in capsys.readouterr().out


def test_khong_phai_cay_git_la_chua_kiem(tmp_path, capsys):
    assert TKR.chay(True, im=False, cac_cay=[tmp_path], an_toan=_AnToan(0), moi_truong={}) == 0
    assert "chưa kiểm được" in capsys.readouterr().out


def test_im_khi_on_khong_noi_khi_khop(kho, capsys):
    _, a, _ = kho
    _g(a, "pull", "-q", "--ff-only", "origin", "master")
    assert TKR.chay(True, im=True, cac_cay=[a], an_toan=_AnToan(0), moi_truong={}) == 0
    assert capsys.readouterr().out == ""


def test_khong_co_lenh_git_ghi_nguy_hiem_trong_ma():
    """Khớp trên LỜI GỌI THI HÀNH (ast), không khớp chuỗi cả tệp — docstring nói «KHÔNG push» không được làm xanh giả."""
    cay = ast.parse((_TOOLS / "tu_keo_repo.py").read_text(encoding="utf-8"))
    cam = {"push", "reset", "checkout", "switch", "stash", "commit", "rebase", "clean", "restore", "pull"}
    lenh = set()
    for nut in ast.walk(cay):
        if isinstance(nut, ast.Call) and getattr(nut.func, "id", "") == "_git":
            for arg in nut.args[1:2]:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    lenh.add(arg.value)
    assert "merge" in lenh and "fetch" in lenh
    assert not (lenh & cam), lenh & cam
    nguon = (_TOOLS / "tu_keo_repo.py").read_text(encoding="utf-8")
    assert '"--ff-only"' in nguon


def test_nhanh_chinh_mot_noi_dinh_nghia():
    assert not hasattr(TKR, "NHANH_CHINH")
    assert TKR._KCL.NHANH_CHINH["EBM-drluanbv175"] == "master"


def test_tu_sua_chua_keo_dau_tien_va_dong_bo_bo_nho_truoc_nen_chi_muc():
    tsc = _load(_TOOLS / "tu_sua_chua.py", "tu_sua_chua_tkr_20261129")
    lenh = [" ".join(map(str, v[1])) for v in tsc.VIEC_MAY]
    assert "tu_keo_repo.py" in lenh[0] and tsc.VIEC_MAY[0][3] is False
    assert "--ap-dung" in tsc.VIEC_MAY[0][2]
    i_sync = next(i for i, x in enumerate(lenh) if "sync_memory.py" in x)
    i_nen = next(i for i, x in enumerate(lenh) if "chi_muc_bo_nho.py" in x)
    assert i_sync < i_nen
    assert tsc.VIEC_MAY[i_sync][1][2:] == ["--dry-run", "--im-khi-on"]
    assert tsc.VIEC_MAY[i_sync][2][2:] == ["--im-khi-on"] and tsc.VIEC_MAY[i_sync][3] is False


# ── 30/11/2026: kéo được mã mới ⇒ phóng làm mới hòm việc ở nền (hòm từng báo «7 PR chờ gộp» 11 giờ sau khi đã gộp) ──────
def test_keo_thanh_cong_thi_goi_sau_khi_keo_dung_mot_lan(kho):
    origin, a, b = kho
    goi: list[int] = []
    assert TKR.chay(True, im=True, cac_cay=[a], an_toan=_AnToan(0), moi_truong={},
                    sau_khi_keo=lambda: goi.append(1)) == 0
    assert goi == [1], "vừa kéo xong ⇒ bảng hòm việc sinh trước lần kéo đã cũ, phải phóng làm mới"
    goi.clear()
    assert TKR.chay(True, im=True, cac_cay=[a], an_toan=_AnToan(0), moi_truong={},
                    sau_khi_keo=lambda: goi.append(1)) == 0
    assert goi == [], "không có gì để kéo ⇒ không phóng (không đốt lượt nền vô ích)"


def test_chi_kiem_hoac_khong_duoc_keo_thi_khong_goi_sau_khi_keo(kho):
    origin, a, b = kho
    goi: list[int] = []
    TKR.chay(False, im=True, cac_cay=[a], an_toan=_AnToan(0), moi_truong={}, sau_khi_keo=lambda: goi.append(1))
    TKR.chay(True, im=True, cac_cay=[a], an_toan=_AnToan(2), moi_truong={}, sau_khi_keo=lambda: goi.append(1))
    assert goi == [] and _head(a) != _head(b)


def test_sau_khi_keo_loi_khong_lam_hong_viec_keo(kho):
    origin, a, b = kho

    def _vo():
        raise RuntimeError("giả lập lỗi phóng nền")
    assert TKR.chay(True, im=True, cac_cay=[a], an_toan=_AnToan(0), moi_truong={}, sau_khi_keo=_vo) == 0
    assert _head(a) == _head(b)


def test_main_noi_phong_hom_viec_nen_va_module_nap_ngoai_try():
    cay = ast.parse((_TOOLS / "tu_keo_repo.py").read_text(encoding="utf-8"))
    main = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    goi_chay = [n for n in ast.walk(main) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "chay"]
    assert any(k.arg == "sau_khi_keo" and getattr(k.value, "id", "") == "phong_hom_viec_nen"
               for c in goi_chay for k in c.keywords), "main() phải truyền sau_khi_keo=phong_hom_viec_nen"
    nap_dau_tep = [n for n in cay.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                   and getattr(n.value.func, "id", "") == "_nap"]
    assert any(isinstance(n.value.args[0], ast.Constant) and n.value.args[0].value == "hom_viec_mot_cua"
               for n in nap_dau_tep), "hom_viec_mot_cua nạp ở MỨC ĐẦU TỆP (tên sai phải vỡ to, không bị try nuốt)"
    assert callable(TKR._HV.phong_nen)
