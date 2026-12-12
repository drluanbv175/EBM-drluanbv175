# -*- coding: utf-8 -*-
"""Chốt MỞ RỘNG bộ kín mạng của test kết nối EndNote · Obsidian (KN-11, 12/12/2026).

Rủi ro còn lại agent E báo sau PR #720: (1) tiến trình con không được phủ; (2) mã chạy lúc nhập module (trước fixture) không
được phủ; (3) `_socket` dùng trực tiếp không vá được. Bác sĩ: «Gộp» rồi «Sau đó hoàn thiện các vấn đè còn lại» (12/12/2026).
Các chốt dưới chứng minh: tiến trình con Python bị chặn VÀ cha thấy dù con nuốt lỗi; loopback vẫn được; module mở mạng lúc
nhập ⇒ thu thập ĐỎ; ngoài phạm vi thì không đụng; không tệp nào ở tools/ nhập `_socket`. Không chạm mạng thật: đích thử là
tên miền `.invalid` (RFC 6761) và bộ chặn ném lỗi TRƯỚC khi phân giải. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ast
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "tools" / "_kin_mang_site"
MA_CON_MO_MANG = ("import socket\ntry:\n    socket.getaddrinfo('vi-du-kin-mang.invalid', 443)\n"
                  "except OSError as e:\n    print('NUOT_LOI', e)\n")


def _conftest(request):
    dich = (ROOT / "tools" / "conftest.py").resolve()
    for p in request.config.pluginmanager.get_plugins():
        f = getattr(p, "__file__", None)
        if f and Path(f).resolve() == dich:
            return p
    pytest.fail("không tìm thấy tools/conftest.py trong các plugin pytest đã nạp")


def _chay_con(ma: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-c", ma], capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=60, env=env)


def test_bien_so_hai_ben_khop(request):
    sp = importlib.util.spec_from_file_location("_site_kin_mang_doc", SITE / "sitecustomize.py")
    van = sp.loader.get_source("_site_kin_mang_doc")
    assert 'BIEN_SO = "%s"' % _conftest(request).BIEN_SO_TIEN_TRINH_CON in van


def test_tien_trinh_con_python_bi_chan_va_cha_thay_du_con_nuot_loi(kin_mang_ket_noi):
    assert kin_mang_ket_noi is not None and kin_mang_ket_noi.dang_chan, "tệp này phải thuộc phạm vi kín mạng"
    r = _chay_con(MA_CON_MO_MANG)
    assert "NUOT_LOI" in r.stdout and "KÍN MẠNG" in r.stdout, (r.stdout, r.stderr)
    ds = kin_mang_ket_noi.nhan_lan_bi_chan()
    assert any("tiến trình con" in x and "getaddrinfo" in x for x in ds), ds


def test_tien_trinh_con_env_chep_tu_os_environ_van_bi_chan(kin_mang_ket_noi):
    r = _chay_con(MA_CON_MO_MANG, env=dict(os.environ, EBM_THU="1"))
    assert "KÍN MẠNG" in r.stdout, (r.stdout, r.stderr)
    assert any("tiến trình con" in x for x in kin_mang_ket_noi.nhan_lan_bi_chan())


def test_tien_trinh_con_loopback_van_duoc(kin_mang_ket_noi):
    r = _chay_con("import socket\nsocket.getaddrinfo('localhost', 80)\nprint('OK')\n")
    assert r.returncode == 0 and "OK" in r.stdout, (r.stdout, r.stderr)
    assert kin_mang_ket_noi.nhan_lan_bi_chan() == []


def _du_an_tam(tmp_path: Path, ten_tep: str) -> Path:
    """Dự án pytest tối thiểu: bản chép conftest + thư mục site + ban_sao_tran + sổ chốt rỗng + MỘT tệp test mở mạng lúc nhập."""
    (tmp_path / "tools").mkdir()
    (tmp_path / "sync").mkdir()
    for ten in ("conftest.py", "ban_sao_tran.py"):
        shutil.copy2(ROOT / "tools" / ten, tmp_path / "tools" / ten)
    shutil.copytree(SITE, tmp_path / "tools" / "_kin_mang_site", ignore=shutil.ignore_patterns("__pycache__"))
    (tmp_path / "sync" / "nguyen-tac-ket-noi.json").write_text('{"ma_tran": {}}', encoding="utf-8")
    (tmp_path / "tools" / ten_tep).write_text(MA_CON_MO_MANG + "\n\ndef test_rong():\n    pass\n", encoding="utf-8")
    return tmp_path


def _pytest_con(goc: Path, ten_tep: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("EBM_KIN_MANG_TIEN_TRINH_CON", "PYTHONPATH")}
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tools/" + ten_tep],
                          cwd=goc, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
                          env=env)


def test_module_trong_pham_vi_mo_mang_luc_nhap_lam_thu_thap_do(tmp_path):
    goc = _du_an_tam(tmp_path, "test_endnote_mo_mang_luc_nhap.py")
    r = _pytest_con(goc, "test_endnote_mo_mang_luc_nhap.py")
    ra = r.stdout + r.stderr
    assert r.returncode != 0 and "LÚC NHẬP MODULE" in ra and "getaddrinfo" in ra, ra[-1500:]


def test_module_ngoai_pham_vi_khong_bi_dung(tmp_path):
    goc = _du_an_tam(tmp_path, "test_khac_ngoai_pham_vi.py")
    r = _pytest_con(goc, "test_khac_ngoai_pham_vi.py")
    assert r.returncode == 0 and "LÚC NHẬP MODULE" not in (r.stdout + r.stderr), (r.stdout + r.stderr)[-1500:]


def test_khong_tep_nao_o_tools_nhap_socket_c_truc_tiep():
    vi_pham = []
    for p in sorted((ROOT / "tools").rglob("*.py")):
        if "__pycache__" in p.parts:
            continue
        try:
            cay = ast.parse(p.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for nut in ast.walk(cay):
            ten = ([a.name for a in nut.names] if isinstance(nut, ast.Import)
                   else [nut.module or ""] if isinstance(nut, ast.ImportFrom) else [])
            if any(t == "_socket" or t.startswith("_socket.") for t in ten):
                vi_pham.append("%s:%d" % (p.relative_to(ROOT).as_posix(), nut.lineno))
    assert not vi_pham, "nhập `_socket` (lớp C, bộ chặn kín mạng không vá được): %s" % vi_pham
