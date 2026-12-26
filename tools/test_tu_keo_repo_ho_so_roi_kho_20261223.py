"""tu_keo_repo.py — hồ sơ đề tài rời kho công khai thì tệp trên đĩa ở lại (23/12/2026). Ngoại tuyến.

Bác sĩ: «Đồng ý, tạo kho riêng». Hồ sơ hai đề tài chuyển sang kho riêng tư rồi gỡ khỏi kho công khai. Đo trên bản sao:
`git merge --ff-only` thường XOÁ các tệp đó khỏi đĩa (cây chính nằm trong OneDrive ⇒ việc xoá lan sang máy kia), mà cây
chính được kéo tự động mỗi phiên và mỗi 15 phút. Mỗi ca dưới đây dựng origin TRẦN + hai bản clone trong tmp.
"""
from __future__ import annotations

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


TKR = _load(_TOOLS / "tu_keo_repo.py", "tu_keo_repo_ho_so_roi_kho_20261223")
HO_SO = {"exports/de-tai-a/meta.json": '{"v": 1}\n', "exports/de-tai-a/sau/bảng số.csv": "a,b\n1,2\n",
         "exports/de-tai-a/sap.md": "kế hoạch\n"}
O_LAI = {"exports/de-tai-b/meta.json": '{"b": 1}\n', "exports/de-tai-b/cu.csv": "cũ\n"}
GOI = {"audit/GOI KÝ_1.md": "gói\n", "audit/goi-2/a.py": "a = 1\n", "audit/goi-2/sau/b [1].md": "b\n",
       "audit/goi-3/c.md": "c\n"}
KHAC = {"audit/goi-3x.md": "tên gần giống\n", "audit/cu.md": "bỏ hẳn\n", "nhat_ky.log": "một\n",
        "audit/phu_dinh.md": "lấy lại\n", "audit/thut.md": "thụt đầu dòng\n"}
NEU_TEN = "/audit/GOI KÝ_1.md\n/audit/goi-2/  \n/audit/goi-3\n"
KHONG_NEU = "*.log\n/nhat_*\n#audit/cu.md\n!audit/phu_dinh.md\n /audit/thut.md\n"


def _g(cwd: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if k not in TKR._BIEN_GIT_DINH_VI}
    env.update(GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env, check=True, timeout=60)
    return r.stdout.strip()


def _ghi(cay: Path, ten: str, noi_dung: str) -> None:
    p = cay / ten
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(noi_dung, encoding="utf-8", newline="\n")


def _doc(cay: Path, ten: str) -> str:
    return (cay / ten).read_text(encoding="utf-8")


@pytest.fixture
def kho(tmp_path_factory: pytest.TempPathFactory):
    """Cây `a` là cây chính đang có hồ sơ hai đề tài; cây `b` đẩy bản mới lên origin."""
    tmp = tmp_path_factory.mktemp("t")
    origin, a, b = tmp / "EBM-drluanbv175.git", tmp / "a", tmp / "b"
    _g(tmp, "init", "-q", "--bare", str(origin))
    _g(origin, "symbolic-ref", "HEAD", "refs/heads/master")
    _g(tmp, "clone", "-q", "-c", "core.autocrlf=false", str(origin), str(a))
    _g(a, "checkout", "-q", "-B", "master")
    for ten, nd in {"x.txt": "1\n", ".gitignore": "/exports/\n", "exports/ghi_chu.md": "lẻ\n", **HO_SO, **O_LAI, **GOI,
                    **KHAC}.items():
        _ghi(a, ten, nd)
    _g(a, "add", "-A", "-f")
    _g(a, "commit", "-q", "-m", "c1")
    _g(a, "push", "-q", "origin", "master")
    _g(tmp, "clone", "-q", "-c", "core.autocrlf=false", str(origin), str(b))
    return a, b


def _go_de_tai_a(b: Path, them: dict[str, str] | None = None) -> None:
    _g(b, "rm", "-r", "-q", "exports/de-tai-a")
    for ten, nd in (them or {}).items():
        _ghi(b, ten, nd)
    _g(b, "add", "-A", "-f")
    _g(b, "commit", "-q", "-m", "gỡ hồ sơ đề tài a")
    _g(b, "push", "-q", "origin", "master")


def _chay(a: Path) -> int:
    return TKR.chay(True, im=False, cac_cay=[a], an_toan=lambda _goc: 0, moi_truong={})


def _con_du(a: Path, sua: dict[str, str] | None = None) -> None:
    for ten, nd in {**HO_SO, **(sua or {})}.items():
        assert _doc(a, ten) == nd, ten


def test_tua_nhanh_thuong_that_su_xoa_tep(kho):
    """Đối chứng: không có lớp bảo vệ thì git xoá tệp — phép thử dưới không xanh vì lý do khác."""
    a, b = kho
    _go_de_tai_a(b)
    _g(a, "fetch", "-q", "origin", "master")
    _g(a, "merge", "--ff-only", "-q", "origin/master")
    assert not (a / "exports/de-tai-a").exists()


def test_de_tai_roi_kho_thi_tep_tren_dia_o_lai(kho, capsys):
    a, b = kho
    _go_de_tai_a(b, {"x.txt": "2\n"})
    assert _chay(a) == 0
    _con_du(a)
    assert _doc(a, "x.txt") == "2\n", "phần còn lại vẫn phải kéo"
    assert _g(a, "rev-parse", "HEAD") == _g(b, "rev-parse", "HEAD")
    assert _g(a, "ls-files", "exports/de-tai-a") == "", "kho công khai thôi theo dõi hồ sơ"
    assert _g(a, "status", "--porcelain") == "", "tệp ở lại nằm trong vùng .gitignore, cây sạch"
    ra = capsys.readouterr().out
    assert "3/3 tệp hồ sơ GIỮ NGUYÊN trên đĩa" in ra and "de-tai-a" in ra and "🔴" not in ra


def test_phan_sua_chua_commit_cung_o_lai(kho):
    a, b = kho
    _go_de_tai_a(b)
    sua = {"exports/de-tai-a/meta.json": '{"v": 2, "đang": "sửa"}\n'}
    _ghi(a, "exports/de-tai-a/meta.json", sua["exports/de-tai-a/meta.json"])
    _ghi(a, "exports/de-tai-a/so_cai.json", "chưa từng theo dõi\n")
    assert _chay(a) == 0
    _con_du(a, sua)
    assert _doc(a, "exports/de-tai-a/so_cai.json") == "chưa từng theo dõi\n"


def test_tep_khac_giong_tung_byte_van_keo_cung_luc(kho):
    """Hai ngoại lệ gặp nhau: hồ sơ rời kho + một tệp thường đang sửa giống hệt bản GitHub."""
    a, b = kho
    _go_de_tai_a(b, {"x.txt": "2\n"})
    _ghi(a, "x.txt", "2\n")
    assert _chay(a) == 0
    _con_du(a)
    assert _g(a, "status", "--porcelain") == ""


def test_git_tu_choi_vi_tep_khac_thi_tra_chi_muc_nhu_cu(kho, capsys):
    a, b = kho
    _go_de_tai_a(b, {"x.txt": "2\n"})
    _ghi(a, "x.txt", "bản khác\n")
    head, chi_muc = _g(a, "rev-parse", "HEAD"), _g(a, "ls-files", "-s")
    assert _chay(a) == 1
    assert _g(a, "rev-parse", "HEAD") == head
    assert _g(a, "ls-files", "-s") == chi_muc, "không kéo được thì hồ sơ phải còn trong chỉ mục như cũ"
    _con_du(a)
    ra = capsys.readouterr().out
    assert "1 tệp đang sửa KHÁC bản GitHub — x.txt" in ra


def test_de_tai_con_trong_kho_thi_tep_bi_xoa_van_xoa(kho):
    """Bản mới bỏ MỘT tệp của đề tài vẫn ở trong kho: tệp cũ không được nằm lại trên đĩa làm số liệu cũ."""
    a, b = kho
    _g(b, "rm", "-q", "exports/de-tai-b/cu.csv", "exports/ghi_chu.md")
    _g(b, "commit", "-q", "-m", "bỏ bảng cũ")
    _g(b, "push", "-q", "origin", "master")
    assert _chay(a) == 0
    assert not (a / "exports/de-tai-b/cu.csv").exists() and not (a / "exports/ghi_chu.md").exists()
    assert _doc(a, "exports/de-tai-b/meta.json") == O_LAI["exports/de-tai-b/meta.json"]


def _thoi_theo_doi(b: Path, tep: dict[str, str], dong: str) -> None:
    _g(b, "rm", "-q", "--cached", *tep)
    _ghi(b, ".gitignore", "/exports/\n" + dong)
    _g(b, "add", ".gitignore")
    _g(b, "commit", "-q", "-m", "thôi theo dõi")
    _g(b, "push", "-q", "origin", "master")


def test_tep_gitignore_neu_dich_danh_o_lai_tep_khac_van_xoa(kho, capsys):
    """26/12/2026: gói trình bác sĩ chép chữ của hồ sơ thôi theo dõi ở kho công khai, tệp trên đĩa phải còn nguyên."""
    a, b = kho
    _ghi(a, "audit/goi-2/a.py", "a = 2  # đang sửa\n")
    _thoi_theo_doi(b, {**GOI, **KHAC}, NEU_TEN + KHONG_NEU)
    assert _chay(a) == 0
    for ten, nd in {**GOI, "audit/goi-2/a.py": "a = 2  # đang sửa\n"}.items():
        assert _doc(a, ten) == nd, ten
    assert [x for x in KHAC if (a / x).exists()] == [], "không được nêu đích danh thì git xoá như thường"
    assert _g(a, "ls-files", "audit") == "" and _g(a, "status", "--porcelain") == ""
    ra = capsys.readouterr().out
    assert "4/4 tệp hồ sơ GIỮ NGUYÊN trên đĩa" in ra and "audit/goi-2/a.py" in ra and "🔴" not in ra


def test_exports_van_theo_luat_ca_de_tai_du_gitignore_neu_ten(kho):
    a, b = kho
    _thoi_theo_doi(b, {"exports/de-tai-b/cu.csv": ""}, "/exports/de-tai-b/cu.csv\n")
    assert _chay(a) == 0
    assert not (a / "exports/de-tai-b/cu.csv").exists(), "đề tài còn trong kho: tệp cũ không nằm lại làm số liệu cũ"


def test_ban_moi_khong_co_gitignore_thi_xoa_nhu_thuong(kho):
    a, b = kho
    _g(b, "rm", "-q", ".gitignore", *GOI)
    _g(b, "commit", "-q", "-m", "bỏ hẳn")
    _g(b, "push", "-q", "origin", "master")
    assert _chay(a) == 0 and not [x for x in GOI if (a / x).exists()]


@pytest.mark.parametrize("lenh", [("diff", "--name-only"), ("ls-tree", "-z"), ("show",)])
def test_khong_do_duoc_tep_thoi_theo_doi_thi_khong_keo(kho, monkeypatch, capsys, lenh):
    a, b = kho
    _thoi_theo_doi(b, GOI, NEU_TEN)
    head, that = _g(a, "rev-parse", "HEAD"), TKR._git
    monkeypatch.setattr(TKR, "_git",
                        lambda cay, *a_, **k: (99, "") if a_[:len(lenh)] == lenh else that(cay, *a_, **k))
    assert _chay(a) == 1 and _g(a, "rev-parse", "HEAD") == head
    assert not [x for x in GOI if not (a / x).is_file()] and "không đo được" in capsys.readouterr().out


def test_khong_do_duoc_thi_khong_keo(kho, monkeypatch, capsys):
    a, b = kho
    _go_de_tai_a(b)
    head = _g(a, "rev-parse", "HEAD")
    that = TKR._git
    monkeypatch.setattr(TKR, "_git", lambda cay, *a_, **k: (99, "") if a_[:2] == ("ls-tree", "-r") else that(cay, *a_, **k))
    assert _chay(a) == 1
    assert _g(a, "rev-parse", "HEAD") == head
    _con_du(a)
    assert "không đo được" in capsys.readouterr().out


def test_nhieu_tep_chia_lo_va_van_du(kho):
    """Hơn một lô 100 tệp: lô sau cũng phải được bỏ khỏi chỉ mục, nếu không git xoá phần đuôi."""
    a, b = kho
    for i in range(230):
        _ghi(b, f"exports/de-tai-c/t{i:03}.txt", f"{i}\n")
    _g(b, "add", "-A", "-f")
    _g(b, "commit", "-q", "-m", "đề tài c")
    _g(b, "push", "-q", "origin", "master")
    _g(a, "pull", "-q", "--ff-only", "origin", "master")
    _g(b, "rm", "-r", "-q", "exports/de-tai-c")
    _g(b, "commit", "-q", "-m", "gỡ c")
    _g(b, "push", "-q", "origin", "master")
    _g(a, "fetch", "-q", "origin", "master")
    assert _chay(a) == 0
    assert len(list((a / "exports/de-tai-c").glob("t*.txt"))) == 230


def test_lo_tep_bi_mat_thi_noi_do(kho, monkeypatch, capsys):
    """Tệp biến mất trong lúc kéo (OneDrive, phiên khác) ⇒ phải nói rõ, không báo giữ đủ."""
    a, b = kho
    _go_de_tai_a(b)
    that = TKR._tua_nhanh

    def _mat(cay, ref, bo_qua):
        kq = that(cay, ref, bo_qua)
        (cay / "exports/de-tai-a/sap.md").unlink()
        return kq

    monkeypatch.setattr(TKR, "_tua_nhanh", _mat)
    assert _chay(a) == 0
    ra = capsys.readouterr().out
    assert "2/3 tệp hồ sơ GIỮ NGUYÊN" in ra and "🔴 1 tệp hồ sơ KHÔNG còn trên đĩa: exports/de-tai-a/sap.md" in ra
