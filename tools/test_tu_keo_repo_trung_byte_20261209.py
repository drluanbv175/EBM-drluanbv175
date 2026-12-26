"""tu_keo_repo.py — tua nhanh khi tệp trùng GIỐNG TỪNG BYTE bản origin (09/12/2026). Ngoại tuyến.

Đo thật 09/12: cây chính y khoa lạc hậu 14 commit vì `git merge --ff-only` từ chối — 7 tệp `exports/…C1a…`
(`study_meta.json`, báo cáo/checkpoint G0·G1) «đang sửa» nhưng giống hệt bản đã vào origin qua PR (khoá v2 08/12).
Gỡ tay bằng `git update-index` + tua nhanh; bác sĩ giao «Cho tu_keo_repo tự tua nhanh khi tệp trùng giống từng byte».
Mỗi ca dựng origin TRẦN + hai bản clone trong tmp; mọi ca «không được kéo» kiểm HEAD, nội dung tệp VÀ chỉ mục không đổi.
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


TKR = _load(_TOOLS / "tu_keo_repo.py", "tu_keo_repo_trung_byte_20261209")
_DINH_VI = TKR._BIEN_GIT_DINH_VI
_POSIX = os.name != "nt"


def _g(cwd: Path, *args: str) -> str:
    """git cho fixture — gột biến GIT_* định vị (chạy dưới hook pre-commit), không ký, không hook."""
    env = {k: v for k, v in os.environ.items() if k not in _DINH_VI}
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
    """origin trần «EBM-drluanbv175.git» (nhánh chính `master`); cây `a` ở c1, cây `b` để đẩy thay đổi lên origin.
    `exports/` bị .gitignore nhưng `exports/s.json` được theo dõi (ép thêm) — đúng dáng repo y khoa."""
    tmp = tmp_path_factory.mktemp("t")
    origin = tmp / "EBM-drluanbv175.git"
    _g(tmp, "init", "-q", "--bare", str(origin))
    _g(origin, "symbolic-ref", "HEAD", "refs/heads/master")
    a = tmp / "a"
    # `-c core.autocrlf=false` lúc CLONE (không phải sau): runner Windows của GitHub đặt autocrlf=true toàn cục — clone
    # trước rồi mới tắt thì tệp đã lấy ra kèm CRLF, `_day` commit luôn ⇒ origin đổi cả tệp không định đổi (đỏ giả 09/12).
    _g(tmp, "clone", "-q", "-c", "core.autocrlf=false", str(origin), str(a))
    _g(a, "checkout", "-q", "-B", "master")
    _g(a, "config", "core.autocrlf", "false")
    _ghi(a, "x.txt", "1\n")
    _ghi(a, "y.txt", "y\n")
    _ghi(a, ".gitignore", "exports/\n")
    _ghi(a, "exports/s.json", '{"v": 1}\n')
    _g(a, "add", "x.txt", "y.txt", ".gitignore")
    _g(a, "add", "-f", "exports/s.json")
    _g(a, "commit", "-q", "-m", "c1")
    _g(a, "push", "-q", "origin", "master")
    b = tmp / "b"
    _g(tmp, "clone", "-q", "-c", "core.autocrlf=false", str(origin), str(b))
    _g(b, "config", "core.autocrlf", "false")
    return origin, a, b


def _day(b: Path, msg: str = "c2") -> None:
    _g(b, "add", "-A", "-f")
    _g(b, "commit", "-q", "-m", msg)
    _g(b, "push", "-q", "origin", "master")


class _AnToan:
    def __call__(self, _goc: Path) -> int:
        return 0


def _chay(a: Path) -> int:
    return TKR.chay(True, im=False, cac_cay=[a], an_toan=_AnToan(), moi_truong={})


def _head(cay: Path) -> str:
    return _g(cay, "rev-parse", "HEAD")


def _chi_muc(cay: Path) -> str:
    return _g(cay, "ls-files", "-s")


def _khong_doi(a: Path, head: str, chi_muc: str, noi_dung: dict[str, str]) -> None:
    assert _head(a) == head
    assert _chi_muc(a) == chi_muc, "chỉ mục phải y nguyên khi không kéo"
    for ten, nd in noi_dung.items():
        assert _doc(a, ten) == nd


# ── Được kéo ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tep_dang_sua_giong_het_origin_thi_tua_nhanh_va_khong_doi_noi_dung(kho, capsys):
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    _day(b)
    _ghi(a, "x.txt", "2\n")                                   # phiên khác chạy công cụ trên cây chính — ra đúng bản origin
    assert _chay(a) == 0
    assert _head(a) == _head(b)
    assert _doc(a, "x.txt") == "2\n"
    assert _g(a, "status", "--porcelain") == "", "sau khi kéo, tệp giống hệt không còn là «đang sửa»"
    out = capsys.readouterr().out
    assert "đã kéo 1 commit" in out and "GIỐNG TỪNG BYTE" in out and "x.txt" in out


def test_tep_bi_gitignore_nhung_duoc_theo_doi_van_keo(kho):
    """Đúng ca thật: `exports/` bị .gitignore — `git add` từ chối, nên công cụ phải dùng `update-index`."""
    _, a, b = kho
    _ghi(b, "exports/s.json", '{"v": 2}\n')
    _day(b)
    _ghi(a, "exports/s.json", '{"v": 2}\n')
    assert _chay(a) == 0
    assert _head(a) == _head(b)
    assert _g(a, "status", "--porcelain") == ""


def test_tep_chua_theo_doi_giong_het_tep_moi_cua_origin_thi_keo(kho):
    _, a, b = kho
    _ghi(b, "moi.txt", "mới\n")
    _day(b)
    _ghi(a, "moi.txt", "mới\n")
    assert _chay(a) == 0
    assert _head(a) == _head(b)
    assert _doc(a, "moi.txt") == "mới\n" and _g(a, "status", "--porcelain") == ""


def test_origin_xoa_tep_ma_cay_cung_da_xoa_thi_van_keo(kho):
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    (b / "y.txt").unlink()
    _day(b)
    _ghi(a, "x.txt", "2\n")
    (a / "y.txt").unlink()
    _g(a, "rm", "-q", "--cached", "y.txt")                   # xoá đã đưa vào chỉ mục — git sẽ từ chối nếu không xử lý
    assert _chay(a) == 0
    assert _head(a) == _head(b)
    assert not (a / "y.txt").exists() and _g(a, "status", "--porcelain") == ""


def test_sua_doi_khac_tep_khong_trung_van_giu_nguyen_sau_khi_keo(kho):
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    _day(b)
    _ghi(a, "x.txt", "2\n")
    _ghi(a, "y.txt", "việc dở của phiên khác\n")              # không nằm trong lần tua nhanh
    assert _chay(a) == 0
    assert _head(a) == _head(b)
    assert _doc(a, "y.txt") == "việc dở của phiên khác\n"
    assert _g(a, "status", "--porcelain") == "M y.txt"


# ── Không được kéo — cây, nội dung, chỉ mục y nguyên ──────────────────────────────────────────────────────────────────
def test_mot_tep_khac_thi_tu_choi_neu_ten_va_khong_dung_chi_muc(kho, capsys):
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    _ghi(b, "y.txt", "y2\n")
    _day(b)
    _ghi(a, "x.txt", "2\n")                                   # giống
    _ghi(a, "y.txt", "đang sửa dở\n")                          # KHÁC
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    _khong_doi(a, head, chi_muc, {"x.txt": "2\n", "y.txt": "đang sửa dở\n"})
    out = capsys.readouterr().out
    assert "git từ chối tua nhanh" in out and "KHÁC bản GitHub" in out and "y.txt" in out
    assert "x.txt" not in out.split("KHÁC bản GitHub")[1], "chỉ nêu tệp khác"


def test_tep_chua_theo_doi_khac_tep_moi_cua_origin_thi_tu_choi(kho, capsys):
    _, a, b = kho
    _ghi(b, "moi.txt", "bản origin\n")
    _day(b)
    _ghi(a, "moi.txt", "bản của phiên khác\n")
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    _khong_doi(a, head, chi_muc, {"moi.txt": "bản của phiên khác\n"})
    assert "moi.txt" in capsys.readouterr().out


def test_chi_muc_khac_du_cay_lam_viec_bang_head_thi_tu_choi(kho, capsys):
    """Chỉ mục đã chứa bản khác (cây làm việc bằng HEAD) — phải soi cả `diff --cached`."""
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    _day(b)
    _ghi(a, "x.txt", "bản đã stage\n")
    _g(a, "add", "x.txt")
    _ghi(a, "x.txt", "1\n")
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    _khong_doi(a, head, chi_muc, {"x.txt": "1\n"})
    out = capsys.readouterr().out
    assert "KHÁC bản GitHub" in out and "x.txt" in out


def test_doi_ten_o_origin_ma_ten_cu_dang_sua_thi_neu_ten_cu(kho, capsys):
    """Không `--no-renames` thì git gộp đổi tên thành một tên mới ⇒ tên cũ đang sửa lọt khỏi danh sách."""
    _, a, b = kho
    _g(b, "mv", "y.txt", "z.txt")
    _day(b)
    _ghi(a, "y.txt", "đang sửa tên cũ\n")
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    _khong_doi(a, head, chi_muc, {"y.txt": "đang sửa tên cũ\n"})
    out = capsys.readouterr().out
    assert "KHÁC bản GitHub" in out and "y.txt" in out


@pytest.mark.skipif(not _POSIX, reason="bit thực thi chỉ có nghĩa trên POSIX")
def test_khac_bit_thuc_thi_la_khac(kho, capsys):
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    os.chmod(b / "x.txt", 0o755)
    _day(b)
    _ghi(a, "x.txt", "2\n")
    os.chmod(a / "x.txt", 0o644)
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    _khong_doi(a, head, chi_muc, {"x.txt": "2\n"})
    assert "KHÁC bản GitHub" in capsys.readouterr().out


@pytest.mark.skipif(not _POSIX, reason="liên kết tắt cần quyền đặc biệt trên Windows")
def test_lien_ket_tat_tro_toi_noi_dung_giong_van_la_khac(kho, capsys):
    """`git hash-object` đi theo liên kết tắt (băm tệp đích) ⇒ không rào thì khớp nhầm."""
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    _day(b)
    _ghi(a, "ban-giong.txt", "2\n")
    (a / "x.txt").unlink()
    (a / "x.txt").symlink_to("ban-giong.txt")
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    assert _head(a) == head and _chi_muc(a) == chi_muc and (a / "x.txt").is_symlink()
    assert "KHÁC bản GitHub" in capsys.readouterr().out


@pytest.mark.skipif(not _POSIX, reason="liên kết tắt cần quyền đặc biệt trên Windows")
def test_dich_la_lien_ket_tat_con_cay_la_tep_thuong_cung_noi_dung_van_la_khac(kho, capsys):
    """Đích là liên kết tắt (mode 120000, blob = chữ đường dẫn); cây có tệp thường mang đúng chữ đó ⇒ băm trùng nhưng
    KHÔNG giống — chỉ nhận tệp thường ở đích."""
    _, a, b = kho
    (b / "x.txt").unlink()
    (b / "x.txt").symlink_to("y.txt")
    _day(b)
    (a / "x.txt").write_bytes(b"y.txt")
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    _khong_doi(a, head, chi_muc, {"x.txt": "y.txt"})
    assert "KHÁC bản GitHub" in capsys.readouterr().out


def test_chi_muc_dang_xung_dot_thi_khong_dung(kho, capsys):
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    _day(b)
    _ghi(a, "x.txt", "2\n")
    blob = _g(a, "hash-object", "-w", "x.txt")
    cu = _g(a, "rev-parse", "HEAD:x.txt")
    vao = f"0 {'0' * 40}\tx.txt\n100644 {cu} 1\tx.txt\n100644 {blob} 2\tx.txt\n"
    env = {k: v for k, v in os.environ.items() if k not in _DINH_VI}
    # stdin dạng BYTE: text=True trên Windows dịch «\n» thành «\r\n» ⇒ git đọc tên «x.txt\r», không tạo xung đột (đỏ giả 09/12).
    subprocess.run(["git", "update-index", "--index-info"], cwd=a, input=vao.encode("utf-8"), check=True, env=env)
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    assert _head(a) == head and _chi_muc(a) == chi_muc, "chỉ mục đang xung đột — không được đụng"
    assert "xung đột" in capsys.readouterr().out


def test_lan_hai_van_hong_thi_tra_chi_muc_ve_dung_ban_chup(kho, monkeypatch, capsys):
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    _ghi(b, "moi.txt", "mới\n")
    _day(b)
    _ghi(a, "x.txt", "2\n")                                   # tệp đã theo dõi
    _ghi(a, "moi.txt", "mới\n")                               # tệp chưa theo dõi — phải được gỡ khỏi chỉ mục khi trả lại
    head, chi_muc = _head(a), _chi_muc(a)
    git_that = TKR._git
    lan = {"merge": 0}

    def _git_gia(cay, *args, **kw):
        if args[:1] == ("merge",):
            lan["merge"] += 1
            if lan["merge"] == 2:
                return 1, "giả lập: lần tua nhanh thứ hai hỏng"
        return git_that(cay, *args, **kw)
    monkeypatch.setattr(TKR, "_git", _git_gia)
    assert _chay(a) == 1
    assert lan["merge"] == 2
    _khong_doi(a, head, chi_muc, {"x.txt": "2\n", "moi.txt": "mới\n"})
    assert "đã trả chỉ mục về như cũ" in capsys.readouterr().out


def test_khong_co_tep_trung_thi_giu_thong_bao_cu(kho, monkeypatch, capsys):
    """Git từ chối vì lý do khác (không có tệp trùng) ⇒ không đụng chỉ mục, giữ thông báo cũ."""
    _, a, b = kho
    _ghi(b, "x.txt", "2\n")
    _day(b)
    git_that = TKR._git
    goi: list[tuple] = []

    def _git_gia(cay, *args, **kw):
        goi.append(args)
        if args[:1] == ("merge",):
            return 1, "fatal: lý do khác"
        return git_that(cay, *args, **kw)
    monkeypatch.setattr(TKR, "_git", _git_gia)
    head, chi_muc = _head(a), _chi_muc(a)
    assert _chay(a) == 1
    _khong_doi(a, head, chi_muc, {"x.txt": "1\n"})
    assert not any(g[:1] == ("update-index",) for g in goi)
    assert "git từ chối tua nhanh (sửa đổi chưa commit trùng tệp sắp đổi?) — fatal: lý do khác" in capsys.readouterr().out


def test_chi_dung_update_index_khong_ghi_noi_dung():
    """Lời gọi thi hành (ast): nhánh mới chỉ thêm lệnh đọc + `update-index`; không lệnh ghi cây làm việc nào."""
    import ast
    cay = ast.parse((_TOOLS / "tu_keo_repo.py").read_text(encoding="utf-8"))

    def _lenh_git(nut_goc) -> list[str]:
        return [arg.value for nut in ast.walk(nut_goc)
                if isinstance(nut, ast.Call) and getattr(nut.func, "id", "") == "_git"
                for arg in nut.args[1:2] if isinstance(arg, ast.Constant) and isinstance(arg.value, str)]

    # Mục 9 (26/12/2026): lệnh ghi cây làm việc DUY NHẤT là `checkout-index` lấy lại tệp vừa kéo bị cắt cụt, gọi đúng
    # một chỗ trong `lay_lai_tep_cut`; `reflog` chỉ đọc. Mọi hàm khác giữ nguyên lệ cũ.
    ham_lay_lai = [n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "lay_lai_tep_cut"]
    assert len(ham_lay_lai) == 1 and _lenh_git(ham_lay_lai[0]) == ["checkout-index"]
    tat_ca = _lenh_git(cay)
    assert tat_ca.count("checkout-index") == 1
    lenh = set(tat_ca) - {"checkout-index", "reflog"}
    assert lenh <= {"rev-parse", "fetch", "rev-list", "merge", "diff", "ls-files", "ls-tree", "hash-object",
                    "config", "update-index", "show"}, lenh  # show: đọc .gitignore của bản mới (26/12/2026)
