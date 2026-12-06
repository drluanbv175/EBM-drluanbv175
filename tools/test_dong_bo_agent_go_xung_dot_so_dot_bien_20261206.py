# -*- coding: utf-8 -*-
"""`--go-xung-dot` gỡ luôn xung đột SỔ ĐỘT BIẾN `config/dot_bien_dinh_ky.json` (06/12/2026). Ngoại tuyến, repo git tạm.

Bối cảnh: mọi PR thêm chốt đều nối mục vào cuối mảng `dot_bien` ⇒ hai PR song song LUÔN xung đột ở đuôi tệp (06/12/2026: PR
y khoa #540 gộp nền 4 lần, #537 3 lần, #542 1 lần; mỗi phiên tự viết script gộp riêng). Chốt: (1) hàm gộp ba chiều thuần: hai
bên nối mục khác nhau ⇒ hợp, thứ tự nhánh chính trước; một bên sửa ⇒ lấy bên sửa; một bên xoá ⇒ xoá; hai bên sửa khác nhau /
xoá–sửa / thêm khác nhau cùng mã ⇒ xung đột thật; trùng mã ⇒ từ chối; khoá cấp trên gộp ba chiều; (2) merge thật chỉ xung đột
sổ ⇒ gỡ xong, đúng định dạng byte (thụt lề 1, ensure_ascii=False, LF), đã stage, KHÔNG commit; (3) merge thật xung đột cả
registry lẫn sổ ⇒ gỡ cả hai; (4) xung đột thật trong sổ ⇒ mã 1, KHÔNG đụng tệp nào (cả registry); (5) `cu` lệch cây đã gộp ⇒
mã 1, không ghi; (6) CLI trả đúng mã. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(duong: Path, ten: str):
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


D = _nap(REPO / "tools" / "dong_bo_agent_y_khoa.py", "_dbay_gxd_sdb")
T = _nap(REPO / "tools" / "test_dong_bo_agent_go_xung_dot_20261204.py", "_dbay_gxd_test_goc")
SO = "config/dot_bien_dinh_ky.json"
CHOT = "tools/chot.py"


def _muc(ma: str, cu: str, moi: str = "pass\n", test: str = "tests/test_chot.py") -> dict:
    return {"ma": ma, "chot": f"chốt {ma}", "tep": CHOT, "cu": cu, "moi": moi, "test": test}


def _ghi_so(p: Path, muc: list[dict], ghi_chu: str = "Sổ đột biến định kỳ.") -> None:
    T._ghi(p, SO, json.dumps({"ghi_chu": ghi_chu, "dot_bien": muc}, ensure_ascii=False, indent=1) + "\n")


def _doc_so(p: Path) -> dict:
    return json.loads((p / SO).read_text(encoding="utf-8"))


def _cay_co_so(tmp_path: Path) -> Path:
    p = T._cay(tmp_path)
    T._ghi(p, CHOT, "A = 1\nB = 2\nC = 3\nD = 4\n")
    _ghi_so(p, [_muc("M-A", "A = 1\n")])
    T._g(p, "add", "-A")
    T._g(p, "commit", "-q", "-m", "so dot bien")
    return p


def _merge(p: Path, *, sua_pr, sua_main) -> Path:
    """Nhánh PR và nhánh chính sửa song song rồi `git merge --no-commit main` vào PR (phải xung đột thật)."""
    T._g(p, "checkout", "-q", "-b", "pr")
    sua_pr(p)
    T._g(p, "add", "-A")
    T._g(p, "commit", "-qm", "pr")
    T._g(p, "checkout", "-q", "main")
    sua_main(p)
    T._g(p, "add", "-A")
    T._g(p, "commit", "-qm", "main: them chot")
    T._g(p, "checkout", "-q", "pr")
    r = T._g(p, "merge", "--no-commit", "--no-ff", "main", check=False)
    assert r.returncode != 0, "kịch bản phải tạo xung đột thật"
    return p


# ---------- (1) hàm gộp thuần ----------

def _so(*muc: dict, **khac) -> dict:
    return {"ghi_chu": "g", **khac, "dot_bien": list(muc)}


def test_hai_ben_noi_muc_khac_nhau_thi_hop_thu_tu_nhanh_chinh_truoc():
    a, b, c = _muc("A", "A = 1\n"), _muc("B", "B = 2\n"), _muc("C", "C = 3\n")
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a), _so(a, b), _so(a, c))
    assert xung == [] and [m["ma"] for m in kq["dot_bien"]] == ["A", "C", "B"]


def test_mot_ben_sua_mot_ben_xoa_va_sua_giong_nhau():
    a, b = _muc("A", "A = 1\n"), _muc("B", "B = 2\n")
    a_sua = dict(a, test="tests/test_moi.py")
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a, b), _so(a_sua, b), _so(a, b))
    assert xung == [] and kq["dot_bien"][0]["test"] == "tests/test_moi.py", "nhánh PR sửa ⇒ giữ bản sửa"
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a, b), _so(a, b), _so(a_sua, b))
    assert xung == [] and kq["dot_bien"][0]["test"] == "tests/test_moi.py", "nhánh chính sửa ⇒ giữ bản sửa"
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a, b), _so(b), _so(a, b))
    assert xung == [] and [m["ma"] for m in kq["dot_bien"]] == ["B"], "một bên xoá, bên kia không đổi ⇒ xoá"
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a), _so(a_sua), _so(a_sua))
    assert xung == [] and kq["dot_bien"] == [a_sua], "hai bên sửa giống nhau ⇒ một bản"


@pytest.mark.parametrize("ten,chung,ours,theirs,loai", [
    ("sửa khác nhau", ["A"], ["A1"], ["A2"], "hai bên sửa khác nhau"),
    ("xoá – sửa", ["A"], [], ["A2"], "một bên xoá, bên kia sửa"),
    ("sửa – xoá", ["A"], ["A1"], [], "một bên xoá, bên kia sửa"),
    ("thêm khác nhau", [], ["A1"], ["A2"], "hai bên thêm khác nhau"),
])
def test_xung_dot_that_thi_tra_none(ten, chung, ours, theirs, loai):
    ban = {"A": _muc("A", "A = 1\n"), "A1": _muc("A", "B = 2\n"), "A2": _muc("A", "C = 3\n")}
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(*[ban[x] for x in chung]), _so(*[ban[x] for x in ours]),
                                         _so(*[ban[x] for x in theirs]))
    assert kq is None and xung == [f"A ({loai})"], (ten, xung)


def test_trung_ma_hoac_thieu_ma_thi_tu_choi_va_khoa_cap_tren_gop_ba_chieu():
    a = _muc("A", "A = 1\n")
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a), _so(a, dict(a, cu="B = 2\n")), _so(a))
    assert kq is None and "HEAD trùng mã: A" in xung[0]
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a), _so(a, {"chot": "x"}), _so(a))
    assert kq is None and "thiếu khoá `ma`" in xung[0]
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a), dict(_so(a), ghi_chu="mới"), _so(a))
    assert xung == [] and kq["ghi_chu"] == "mới", "khoá cấp trên chỉ nhánh PR đổi ⇒ giữ"
    kq, xung = D.gop_so_dot_bien_3_chieu(_so(a), dict(_so(a), ghi_chu="x"), dict(_so(a), ghi_chu="y"))
    assert kq is None and xung == ["khoá «ghi_chu» (hai bên sửa khác nhau)"]
    with pytest.raises(ValueError):
        D.gop_so_dot_bien_3_chieu({"dot_bien": []}, {}, {"dot_bien": []})


# ---------- (2)–(6) merge thật ----------

def test_merge_that_chi_xung_dot_so_thi_go_xong_dung_dinh_dang_khong_commit(tmp_path):
    p = _merge(_cay_co_so(tmp_path),
               sua_pr=lambda p: _ghi_so(p, [_muc("M-A", "A = 1\n"), _muc("M-B", "B = 2\n")]),
               sua_main=lambda p: _ghi_so(p, [_muc("M-A", "A = 1\n"), _muc("M-C", "C = 3\n"), _muc("M-D", "D = 4\n")]))
    assert T._xung_dot(p) == [SO]
    truoc = T._g(p, "rev-parse", "HEAD").stdout.strip()
    ma, dong = D.go_xung_dot_registry(p, luc=dt.datetime(2026, 12, 6, 17, 0))
    assert ma == 0, dong
    assert T._xung_dot(p) == []
    tho = (p / SO).read_text(encoding="utf-8")
    assert "<<<<<<<" not in tho and ">>>>>>>" not in tho
    assert [m["ma"] for m in _doc_so(p)["dot_bien"]] == ["M-A", "M-C", "M-D", "M-B"]
    assert tho == json.dumps(_doc_so(p), ensure_ascii=False, indent=1) + "\n", "giữ định dạng thụt lề 1 + LF cuối tệp"
    assert "4 mục, 0 trùng, 0 lệch cây" in "\n".join(dong)
    assert SO in T._g(p, "diff", "--cached", "--name-only").stdout and SO not in T._g(p, "diff", "--name-only").stdout
    assert T._g(p, "rev-parse", "HEAD").stdout.strip() == truoc, "KHÔNG commit"
    assert (p / ".git/MERGE_HEAD").is_file()
    assert "runtime/agent_registry.py" not in T._g(p, "diff", "--cached", "--name-only").stdout, \
        "registry không xung đột thì không đụng"


def test_merge_that_xung_dot_ca_registry_lan_so_thi_go_ca_hai(tmp_path):
    def pr(p):
        T._ghi(p, ".claude/agents/a.md", "A-PR\n")
        T._sinh_lai(p, "05/12/2026: PR đổi agent a.")
        _ghi_so(p, [_muc("M-A", "A = 1\n"), _muc("M-B", "B = 2\n")])

    def main(p):
        T._ghi(p, ".claude/agents/b.md", "B-MAIN\n")
        T._sinh_lai(p, "06/12/2026: nhánh chính đổi agent b.")
        _ghi_so(p, [_muc("M-A", "A = 1\n"), _muc("M-C", "C = 3\n")])

    p = _merge(_cay_co_so(tmp_path), sua_pr=pr, sua_main=main)
    assert set(T._xung_dot(p)) >= {SO, "runtime/agent_registry.py"}
    ma, dong = D.go_xung_dot_registry(p, luc=dt.datetime(2026, 12, 6, 17, 0))
    assert ma == 0, dong
    assert T._xung_dot(p) == [] and T._check(p) == 0
    assert [m["ma"] for m in _doc_so(p)["dot_bien"]] == ["M-A", "M-C", "M-B"]
    van = "\n".join(dong)
    assert "đã gỡ xung đột sổ đăng ký" in van and f"`git add` {SO}" in van


def test_xung_dot_that_trong_so_thi_ma_1_khong_dung_tep_nao(tmp_path):
    def pr(p):
        T._ghi(p, ".claude/agents/a.md", "A-PR\n")
        T._sinh_lai(p, "05/12/2026: PR đổi agent a.")
        _ghi_so(p, [_muc("M-A", "A = 1\n", moi="A = 0  # PR\n")])

    def main(p):
        T._ghi(p, ".claude/agents/b.md", "B-MAIN\n")
        T._sinh_lai(p, "06/12/2026: nhánh chính đổi agent b.")
        _ghi_so(p, [_muc("M-A", "A = 1\n", moi="A = 0  # MAIN\n")])

    p = _merge(_cay_co_so(tmp_path), sua_pr=pr, sua_main=main)
    reg_truoc, so_truoc = (p / "runtime/agent_registry.py").read_bytes(), (p / SO).read_bytes()
    ma, dong = D.go_xung_dot_registry(p)
    assert ma == 1 and "xung đột thật" in dong[0] and "M-A (hai bên sửa khác nhau)" in dong[0], dong
    assert (p / SO).read_bytes() == so_truoc and (p / "runtime/agent_registry.py").read_bytes() == reg_truoc, \
        "từ chối thì không đụng tệp nào — kể cả registry đang gỡ được"
    assert set(T._xung_dot(p)) >= {SO, "runtime/agent_registry.py"}


def test_cu_lech_cay_da_gop_thi_ma_1_khong_ghi(tmp_path):
    def main(p):
        T._ghi(p, CHOT, "A = 1\nB = 2\nC = 33\nD = 4\n")  # nhánh chính sửa chốt C nhưng KHÔNG sửa sổ
        _ghi_so(p, [_muc("M-A", "A = 1\n"), _muc("M-D", "D = 4\n")])

    p = _merge(_cay_co_so(tmp_path),
               sua_pr=lambda p: _ghi_so(p, [_muc("M-A", "A = 1\n"), _muc("M-C", "C = 3\n")]), sua_main=main)
    so_truoc = (p / SO).read_bytes()
    ma, dong = D.go_xung_dot_registry(p)
    assert ma == 1 and "LỆCH cây đã gộp" in dong[0] and "M-C (`cu` có 0 lần trong tools/chot.py)" in dong[0], dong
    assert (p / SO).read_bytes() == so_truoc and T._xung_dot(p) == [SO]


def test_cli_tra_dung_ma(tmp_path, capsys):
    p = _merge(_cay_co_so(tmp_path),
               sua_pr=lambda p: _ghi_so(p, [_muc("M-A", "A = 1\n"), _muc("M-B", "B = 2\n")]),
               sua_main=lambda p: _ghi_so(p, [_muc("M-A", "A = 1\n"), _muc("M-C", "C = 3\n")]))
    assert D.main(["--go-xung-dot", str(p)]) == 0
    assert "sổ đột biến gộp ba chiều" in capsys.readouterr().out
    assert subprocess.run(["git", "-C", str(p), "diff", "--name-only", "--diff-filter=U"],
                          capture_output=True, text=True).stdout == ""
