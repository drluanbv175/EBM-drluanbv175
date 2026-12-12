# -*- coding: utf-8 -*-
"""Chốt KN-11 × EndNote (12/12/2026) — test kết nối EndNote · Obsidian chạy KÍN MẠNG.

VÌ SAO CÓ. Phiên rà cổng 12/12 đo được hai test của `test_bien_nhan_toan_van_tltk_20261118.py`
(`test_dong_bien_nhan_tach_tltk_va_luan_cu`, `test_dong_luan_cu_mo_dun_cu_khong_doan_lan`) mở kết nối tới PubMed eutils
mà vẫn PASS; đo lại cùng ngày bằng plugin đếm socket: mỗi test 1 getaddrinfo + 1 create_connection + 1 connect :443
(6 lời gọi mạng, 2 kết nối TCP). Nguyên nhân: `_chay_bien_nhan` dùng `phan_giai_luan_cu` mặc định (tra PubMed thật) và
`phan_giai_pmid` nuốt mọi lỗi mạng thành «không đo được» — test xanh bất kể mạng, IP thoát hay NCBI chặn.

Chốt này chứng minh:
  (a) fixture kín mạng của `tools/conftest.py` THỰC SỰ áp cho mọi tệp test có chốt trong sổ
      `sync/nguyen-tac-ket-noi.json` + họ tệp EndNote/Obsidian — danh sách KỲ VỌNG giữ ĐỘC LẬP ở đây (thu hẹp phạm vi ở
      conftest ⇒ chốt đỏ, không «thu hẹp cả hai»); một kết nối thử trong phạm vi bị chặn; mở mạng bị mã nuốt vẫn làm
      test ĐỎ.
  (b) hai test trên chạy XANH khi mạng bị chặn bởi một bộ chặn ĐỘC LẬP (không dùng conftest) và không định mở mạng lần
      nào.

Dữ liệu thử là giả; chốt không bao giờ mở mạng thật: kiểm bộ chặn ĐÃ CÀI trước khi thử, đích thử là 192.0.2.1
(TEST-NET-1, RFC 5737). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import fnmatch
import importlib.util
import os
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEP_NAY = "tools/test_kin_mang_chot_ket_noi_20261212.py"
HAI_TEST = (
    "tools/test_bien_nhan_toan_van_tltk_20261118.py::test_dong_bien_nhan_tach_tltk_va_luan_cu",
    "tools/test_bien_nhan_toan_van_tltk_20261118.py::test_dong_luan_cu_mo_dun_cu_khong_doan_lan",
)
# KỲ VỌNG ĐỘC LẬP với conftest — đổi ở đây phải có lý do, không chép lại hằng của conftest.
HO_KY_VONG = ("test_endnote*.py", "test_obsidian*.py", "test_xuat_obsidian*.py", "test_doi_chieu*.py")
TUONG_MINH_KY_VONG = ("test_bien_nhan_toan_van_tltk_20261118.py", "test_kin_mang_chot_ket_noi_20261212.py")
DICH_THU = ("192.0.2.1", 443)   # TEST-NET-1: không có máy thật nào ở đó


def _conftest(request):
    """`tools/conftest.py` ĐÚNG bản pytest đã nạp (cùng lớp `KetNoiMangBiChan`) — không nạp bản thứ hai."""
    dich = (ROOT / "tools" / "conftest.py").resolve()
    for p in request.config.pluginmanager.get_plugins():
        f = getattr(p, "__file__", None)
        if f and Path(f).resolve() == dich:
            return p
    pytest.fail("không tìm thấy tools/conftest.py trong các plugin pytest đã nạp")


def _tep_trong_so_doc_lap() -> set[str]:
    """Tên tệp test có chốt trong sổ — đọc qua `tools/nguyen_tac_ket_noi.py` (công cụ chấm sổ), KHÔNG qua conftest."""
    sp = importlib.util.spec_from_file_location("_ntkn_kin_mang", ROOT / "tools" / "nguyen_tac_ket_noi.py")
    nt = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(nt)
    ra: set[str] = set()
    for o_nguyen_tac in nt.nap_so(ROOT)["ma_tran"].values():
        for o in o_nguyen_tac.values():
            for chot in o.get("chot") or []:
                m = nt._CHOT_TEST.match(str(chot))
                if m:
                    ra.add(Path(m.group(1)).name)
    return ra


def _bo_chan_da_cai(ct, bo) -> None:
    """Dừng NGAY (không thử mở gì) nếu bộ chặn không chạy hay coi đích thử là nội bộ — để chính chốt không bao giờ chạm
    mạng thật khi conftest bị đột biến."""
    if bo is None or not getattr(bo, "dang_chan", False):
        pytest.fail("tệp nằm trong phạm vi kín mạng mà không có bộ chặn đang chạy (fixture `kin_mang_ket_noi` tắt/hỏng)")
    for doi_tuong, ten in ((socket.socket, "connect"), (socket.socket, "connect_ex"), (socket, "create_connection"),
                           (socket, "getaddrinfo")):
        if not getattr(getattr(doi_tuong, ten), "_ebm_kin_mang", False):
            pytest.fail(f"bộ chặn không vá {getattr(doi_tuong, '__name__', doi_tuong)}.{ten} — không thử mở mạng")
    if ct._dich_noi_bo(DICH_THU) or ct._ten_may_noi_bo("eutils.ncbi.nlm.nih.gov"):
        pytest.fail("bộ chặn coi đích ngoài máy là nội bộ — không thử mở mạng")


# ── (a) phạm vi ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_moi_tep_trong_so_chot_va_ho_ket_noi_deu_kin_mang(request):
    ct = _conftest(request)
    trong_so = _tep_trong_so_doc_lap()
    assert Path(TEP_NAY).name in trong_so, f"{TEP_NAY} phải có chốt trong sổ (ô KN-11 × endnote)"
    ho = {p.name for p in (ROOT / "tools").glob("test_*.py") if any(fnmatch.fnmatchcase(p.name, m) for m in HO_KY_VONG)}
    assert ho, "họ tệp EndNote/Obsidian rỗng — mẫu glob kỳ vọng hỏng"
    ky_vong = trong_so | ho | set(TUONG_MINH_KY_VONG)
    thieu_tep = sorted(t for t in ky_vong if not (ROOT / "tools" / t).is_file())
    assert not thieu_tep, f"tệp kỳ vọng không tồn tại: {thieu_tep}"
    assert ct.pham_vi_kin_mang() is not None, "conftest không đọc được sổ chốt kết nối (đang kín mạng tất cả — sửa sổ)"
    bo_ngoai = sorted(t for t in ky_vong if ct.bo_chan_cho(ROOT / "tools" / t, f"tools/{t}::x") is None)
    assert not bo_ngoai, f"tệp phải kín mạng mà fixture của conftest bỏ ngoài phạm vi: {bo_ngoai}"
    # CHỈ áp cho phạm vi: tệp test ngoài danh sách không bị đụng.
    ngoai_pham_vi = sorted(p.name for p in (ROOT / "tools").glob("test_*.py") if p.name not in ky_vong)
    assert ngoai_pham_vi and ct.bo_chan_cho(ROOT / "tools" / ngoai_pham_vi[0], "x") is None
    # Bộ chặn TỰ BẬT (autouse) ở test này dù test không xin fixture `kin_mang_ket_noi`.
    _bo_chan_da_cai(ct, getattr(request.node, "_ebm_bo_chan_mang", None))


def test_pham_vi_thuan_so_hong_kin_tat_ca_ngoai_pham_vi_khong_dong(request, tmp_path):
    ct = _conftest(request)
    assert ct.tep_kin_mang("test_bat_ky_khong_lien_quan.py", None) is True        # sổ hỏng ⇒ kín mạng mọi tệp
    assert ct.tep_kin_mang("test_bat_ky_khong_lien_quan.py", frozenset()) is False  # ngoài phạm vi ⇒ không đụng
    assert ct.tep_kin_mang("test_moi_trong_so.py", frozenset({"test_moi_trong_so.py"})) is True
    assert ct.tep_kin_mang("test_ENDNOTE_hoa.py", frozenset()) is False             # khớp phân biệt hoa-thường mọi máy
    hong = tmp_path / "so-hong.json"
    hong.write_text("{ khong phai json", encoding="utf-8")
    with pytest.raises(ValueError):
        ct.tep_trong_so_chot_ket_noi(hong)
    thieu_khoi = tmp_path / "so-thieu.json"
    thieu_khoi.write_text("{}", encoding="utf-8")
    with pytest.raises(KeyError):
        ct.tep_trong_so_chot_ket_noi(thieu_khoi)
    # Sổ hỏng/thiếu/vắng ⇒ None (kín mạng tất cả), KHÔNG BAO GIỜ tập rỗng (= mở mạng cho cả phạm vi).
    for so in (hong, thieu_khoi, tmp_path / "khong-co.json"):
        assert ct.pham_vi_tu_so(so) is None, so
    tot = tmp_path / "so-tot.json"
    tot.write_text('{"ma_tran": {"KN-99": {"endnote": {"chot": ["tools/test_a_1.py::test_x", "BH1", '
                   '"khong/phai/tools.py::t"]}}}}', encoding="utf-8")
    assert ct.tep_trong_so_chot_ket_noi(tot) == frozenset({"test_a_1.py"})
    assert ct.pham_vi_tu_so(tot) == frozenset({"test_a_1.py"})


def test_dich_noi_bo_chi_loopback_va_unix(request):
    ct = _conftest(request)
    for dich in (("127.0.0.1", 1), ("127.8.9.10", 1), ("::1", 1, 0, 0), ("[::1]", 1), ("localhost", 80),
                 ("LOCALHOST", 80), ("api.localhost", 80), ("::ffff:127.0.0.1", 80), "/tmp/x.sock", b"\0abstract"):
        assert ct._dich_noi_bo(dich) is True, dich
    for dich in (DICH_THU, ("eutils.ncbi.nlm.nih.gov", 443), ("127.0.0.1.nip.io", 80), ("10.0.0.1", 80),
                 ("::ffff:8.8.8.8", 53), ("2001:db8::1", 443), (), None):
        assert ct._dich_noi_bo(dich) is False, dich
    assert ct._ten_may_noi_bo(None) is True and ct._ten_may_noi_bo("") is True
    assert ct._ten_may_noi_bo("api.crossref.org") is False


# ── (a) chặn thật trong phạm vi ─────────────────────────────────────────────────────────────────────────────────────────
def test_ket_noi_thu_trong_pham_vi_bi_chan_loopback_van_duoc(request, kin_mang_ket_noi):
    ct = _conftest(request)
    _bo_chan_da_cai(ct, kin_mang_ket_noi)
    with pytest.raises(ct.KetNoiMangBiChan, match="KÍN MẠNG"):
        socket.create_connection(DICH_THU, timeout=0.5)
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.settimeout(0.5)
        with pytest.raises(ct.KetNoiMangBiChan):
            s.connect(DICH_THU)
        with pytest.raises(ct.KetNoiMangBiChan):
            s.connect_ex(DICH_THU)
    finally:
        s.close()
    with pytest.raises(ct.KetNoiMangBiChan):
        socket.getaddrinfo("eutils.ncbi.nlm.nih.gov", 443)
    # Đúng đường mã thật dùng (urllib → http.client): lỗi bị bọc trong URLError nhưng vẫn bị chặn và ghi lại.
    with pytest.raises(urllib.error.URLError) as e:
        urllib.request.urlopen("https://192.0.2.1/entrez/eutils/esearch.fcgi?db=pubmed", timeout=0.5)
    assert isinstance(e.value.reason, ct.KetNoiMangBiChan)
    assert urllib.request.proxy_bypass("eutils.ncbi.nlm.nih.gov"), "proxy cục bộ phải bị bỏ qua trong lúc kín mạng"
    lan = kin_mang_ket_noi.nhan_lan_bi_chan()
    assert [x.split(" → ")[0] for x in lan] == ["socket.create_connection", "socket.connect", "socket.connect_ex",
                                                "socket.getaddrinfo", "socket.create_connection"], lan
    # Loopback KHÔNG bị chặn (máy chủ thử cục bộ của test vẫn chạy).
    may_chu = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        may_chu.bind(("127.0.0.1", 0))
        may_chu.listen(1)
        with socket.create_connection(may_chu.getsockname(), timeout=2):
            pass
    finally:
        may_chu.close()
    assert kin_mang_ket_noi.lan_bi_chan == []


def test_mo_mang_bi_ma_nuot_van_lam_test_do(request):
    ct = _conftest(request)
    bo = ct.BoChanMang("tools/test_gia.py::test_nuot")
    bc = SimpleNamespace(passed=True, outcome="passed", longrepr=None, when="call")
    assert ct._danh_do_khi_mo_mang(bc, bo) is False and bc.outcome == "passed"      # không mở mạng ⇒ giữ nguyên
    with pytest.raises(ct.KetNoiMangBiChan):
        bo._chan("socket.create_connection", DICH_THU)
    assert ct._danh_do_khi_mo_mang(bc, bo) is True
    assert bc.outcome == "failed" and "192.0.2.1" in bc.longrepr and "xanh giả" in bc.longrepr
    bc2 = SimpleNamespace(passed=True, outcome="passed", longrepr=None, when="teardown")
    assert ct._danh_do_khi_mo_mang(bc2, bo) is False and bc2.outcome == "passed"    # đã báo ⇒ không báo lại
    assert ct._danh_do_khi_mo_mang(bc, None) is False                               # ngoài phạm vi
    assert issubclass(ct.KetNoiMangBiChan, OSError)


# ── (b) hai test biên nhận chạy được khi mạng bị chặn ĐỘC LẬP ────────────────────────────────────────────────────────────
_PLUGIN_DOC_LAP = '''
import os, socket
LAN = []
def _noi_bo(dich):
    if isinstance(dich, (str, bytes, bytearray)):
        return True
    h = str(dich[0] if isinstance(dich, tuple) and dich else dich).strip("[]").lower()
    return h in ("localhost", "::1") or h.startswith("127.")
def _chan(kieu, dich):
    LAN.append(kieu + " " + repr(dich))
    raise OSError("kin mang doc lap: " + kieu + " " + repr(dich))
_c, _cx, _cc, _g = socket.socket.connect, socket.socket.connect_ex, socket.create_connection, socket.getaddrinfo
def connect(s, d, *a, **k):
    return _c(s, d, *a, **k) if _noi_bo(d) else _chan("connect", d)
def connect_ex(s, d, *a, **k):
    return _cx(s, d, *a, **k) if _noi_bo(d) else _chan("connect_ex", d)
def create_connection(d, *a, **k):
    return _cc(d, *a, **k) if _noi_bo(d) else _chan("create_connection", d)
def getaddrinfo(h, *a, **k):
    return _g(h, *a, **k) if (h is None or _noi_bo((h,))) else _chan("getaddrinfo", h)
socket.socket.connect, socket.socket.connect_ex = connect, connect_ex
socket.create_connection, socket.getaddrinfo = create_connection, getaddrinfo
def pytest_sessionfinish(session, exitstatus):
    with open(os.environ["KIN_MANG_DOC_LAP_RA"], "w", encoding="utf-8") as f:
        f.write("\\n".join(LAN))
'''


def test_hai_test_bien_nhan_chay_xanh_khi_mang_bi_chan_doc_lap(tmp_path):
    (tmp_path / "kin_mang_doc_lap_plugin.py").write_text(_PLUGIN_DOC_LAP, encoding="utf-8")
    ra = tmp_path / "lan-mo-mang.txt"
    env = {**os.environ, "PYTHONPATH": str(tmp_path) + os.pathsep + os.environ.get("PYTHONPATH", ""),
           "KIN_MANG_DOC_LAP_RA": str(ra), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
    # --noconftest: bộ chặn ở đây KHÔNG dựa vào conftest đang được chốt — đo riêng việc hai test đã tiêm đường tra giả.
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-rA", "--noconftest", "-p", "no:cacheprovider",
                        "-p", "kin_mang_doc_lap_plugin", *HAI_TEST], cwd=str(ROOT), env=env, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=600)
    duoi = (r.stdout + r.stderr)[-3000:]
    assert r.returncode == 0, duoi
    assert "2 passed" in r.stdout and "skipped" not in r.stdout, duoi
    assert ra.is_file(), "plugin chặn độc lập không chạy — phép đo không hợp lệ"
    lan = ra.read_text(encoding="utf-8").strip()
    assert lan == "", f"hai test vẫn định mở mạng khi bị chặn (mã nuốt lỗi nên tự xanh): {lan}"
