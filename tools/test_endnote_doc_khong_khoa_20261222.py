# -*- coding: utf-8 -*-
"""Đọc thư viện EndNote KHÔNG được cản EndNote COMMIT (BH177, 22/12/2026).

Sự cố có thật 22/12/2026: EndNote treo giao dịch ghi hai lần trong một ngày (13:55 và 18:18). Công cụ của hệ mở `mode=ro` THẲNG
`sdb.eni`; kết nối đó giữ khoá SHARED suốt câu SELECT. EndNote COMMIT đúng lúc ấy ⇒ SQLite từ chối («database is locked»), EndNote
không thử lại và giữ PENDING + RESERVED tới khi khởi động lại; 12 byte đầu nhật ký còn 0. `test_dau_vet_cua_cach_doc_cu` dựng lại
đúng dấu vết đó. Các test còn lại khoá cách đọc mới: bản chép, hỏi khoá bằng F_GETLK, `immutable=1`. Ngoại tuyến, Mac/Windows/Linux."""
from __future__ import annotations

import ast
import importlib.util
import sqlite3
import subprocess
import sys
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
CO_FCNTL = importlib.util.find_spec("fcntl") is not None


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


SK = _nap("_sk_dkk_1222", "endnote_suc_khoe.py")
TV = _nap("_tv_dkk_1222", "tom_tat_endnote_vi.py")
NE = _nap("_ne_dkk_1222", "nap_endnote_chu_de.py")


class EndNoteGia:
    """Tiến trình KHÁC đang giữa giao dịch ghi; `commit()` thử chốt ĐÚNG MỘT lần, không chờ — như EndNote."""
    MA = ("import sqlite3, sys\n"
          "k = sqlite3.connect(sys.argv[1], timeout=0, isolation_level=None)\n"
          "k.execute('BEGIN IMMEDIATE'); k.execute(\"UPDATE refs SET title = 'moi' WHERE id = 1\"); print('ghi', flush=True)\n"
          "for _ in sys.stdin:\n"
          "    try: k.execute('COMMIT'); print('ok', flush=True)\n"
          "    except sqlite3.OperationalError as e: print('hong ' + str(e), flush=True)\n")

    def __init__(self, tv: Path):
        self.p = subprocess.Popen([sys.executable, "-c", self.MA, str(SK.sdb(tv))], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
        assert self.p.stdout.readline().strip() == "ghi"

    def commit(self) -> str:
        self.p.stdin.write("\n")
        self.p.stdin.flush()
        return self.p.stdout.readline().strip()

    def dong(self):
        self.p.stdin.close()
        self.p.wait(timeout=30)
        self.p.stdout.close()


@pytest.fixture
def tv(tmp_path) -> Path:
    t = tmp_path / "Thu vien.enl"
    t.write_bytes(b"enl")
    SK.sdb(t).parent.mkdir(parents=True)
    k = sqlite3.connect(SK.sdb(t))
    k.execute("CREATE TABLE refs (id INTEGER PRIMARY KEY, title TEXT, trash_state INTEGER, accession_number TEXT, "
              "electronic_resource_number TEXT)")
    k.executemany("INSERT INTO refs VALUES (?, ?, ?, ?, ?)",
                  [(i, "x" * 900, int(i == 7), str(30000000 + i), f"10.1000/{i}") for i in range(1, 401)])
    k.commit()
    k.close()
    return t


@pytest.fixture
def en(tv):
    e = EndNoteGia(tv)
    yield e
    e.dong()


@pytest.mark.skipif(not CO_FCNTL, reason="khoá POSIX")
def test_dau_vet_cua_cach_doc_cu(tv, en):
    """Bằng chứng nguyên nhân: đọc THẲNG tệp thật ⇒ COMMIT hỏng, để lại đúng dấu vết đo trên EndNote 18:18 ngày 22/12/2026."""
    doc = sqlite3.connect(SK.sdb(tv).as_uri() + "?mode=ro", uri=True)
    con = doc.execute("SELECT * FROM refs")
    con.fetchone()
    assert en.commit() == "hong database is locked"
    con.close()
    doc.close()                                                      # bên đọc đã đi hẳn…
    nk = Path(str(SK.sdb(tv)) + "-journal").read_bytes()
    assert nk[:12] == bytes(12) and any(nk[12:28])                   # …nhật ký vẫn chưa đồng bộ
    assert SK.khoa_ghi_sqlite(SK.sdb(tv)) == en.p.pid                # …và bên ghi vẫn giữ PENDING


@pytest.mark.parametrize("mo", ["_ket_noi", "ban_sao_csdl"])
def test_dang_doc_do_thi_endnote_van_commit_duoc(tv, en, mo):
    if mo == "_ket_noi":
        kn, xong = SK._ket_noi(tv), None
    else:
        xong = SK.ban_sao_csdl(tv)
        kn = xong.__enter__()
    con = kn.execute("SELECT * FROM refs")
    con.fetchone()                                                   # đang giữa câu SELECT
    assert en.commit() == "ok"
    con.close()
    kn.close() if xong is None else xong.__exit__(None, None, None)
    with SK.ban_sao_csdl(tv) as k:
        assert k.execute("SELECT title FROM refs WHERE id = 1").fetchone()[0] == "moi"


def _ghi_lai_ket_noi(monkeypatch, *mo_dun) -> list[str]:
    """Ghi lại mọi đích `sqlite3.connect` của các mô-đun (thay thuộc tính `sqlite3` của mô-đun, không đụng thư viện chuẩn)."""
    dich: list[str] = []
    gia = types.ModuleType("sqlite3")
    gia.__dict__.update(sqlite3.__dict__)

    def connect(d, *a, **k):
        dich.append(str(d))
        return sqlite3.connect(d, *a, **k)
    gia.connect = connect
    for m in mo_dun:
        monkeypatch.setattr(m, "sqlite3", gia)
    return dich


@pytest.mark.parametrize("viec", ["do_ranh", "sao_luu", "thung_rac", "kiem_thung_rac", "dem_ban_ghi"])
def test_khong_phep_doc_nao_xin_khoa_tren_tep_that(tv, tmp_path, monkeypatch, viec):
    k = sqlite3.connect(SK.sdb(tv))
    k.execute("CREATE TABLE file_res (refs_id INTEGER, file_path TEXT)")
    k.commit()
    k.close()
    dich = _ghi_lai_ket_noi(monkeypatch, SK, TV, NE, NE._sk(), TV._sk())
    if viec == "do_ranh":
        assert SK.do_ranh(tv, yen_giay=0) is None
    elif viec == "sao_luu":
        sl = TV.sao_luu_thu_vien(tv, tmp_path / "sl")
        assert (sl / "sdb.eni").read_bytes() == SK.sdb(tv).read_bytes()
    elif viec == "thung_rac":
        assert NE.doc_thung_rac(tv) == {"doi": {"10.1000/7"}, "pmid": {"30000007"}}
    elif viec == "kiem_thung_rac":
        assert SK.kiem_thung_rac(tv, [7, 8, 999]) == {"da_vao_thung_rac": [7], "con_o_thu_vien": [8], "khong_con_hang": [999]}
    else:
        assert SK.dem_ban_ghi(tv)["thung_rac"] == 1
    that = {SK.sdb(tv).as_uri(), SK.sdb(tv).resolve().as_uri(), str(SK.sdb(tv)), f"file:{SK.sdb(tv)}"}
    xin_khoa = [d for d in dich if d.split("?")[0] in that and "immutable=1" not in d]
    assert not xin_khoa or not CO_FCNTL and viec == "do_ranh", f"mở SQLite có khoá trên tệp thật: {xin_khoa}"
    if viec != "sao_luu":
        assert dich, "phép đo không ghi lại được kết nối nào — test không chạm tới mã cần kiểm"


def test_dong_ket_noi_don_thu_muc_tam(tv):
    kn = SK._ket_noi(tv)
    tam = Path(kn.thu_muc_tam.name)
    assert (tam / "sdb.eni").is_file()
    kn.close()
    assert not tam.exists()
    kn.close()                                                       # đóng hai lần vẫn êm


def test_giao_dich_da_tran_xuong_dia_thi_khong_do_duoc(tv):
    SK.tep_nhat_ky(tv).write_bytes(SK.MAGIC_NHAT_KY + bytes(520))
    with pytest.raises(SK.GiaoDichDangMo):
        SK._ket_noi(tv)


def test_sao_luu_chep_lai_khi_tep_doi_giua_chung(tv, tmp_path, monkeypatch):
    that, dem = TV.shutil.copyfile, []

    def chep(a, b, **k):
        kq = that(a, b, **k)
        if Path(a).name == "sdb.eni" and not dem:
            dem.append(1)
            with open(a, "ab") as f:                                 # EndNote ghi thêm đúng lúc đang chép
                f.write(b"\0" * 4096)
        return kq
    monkeypatch.setattr(TV.shutil, "copyfile", chep)
    sl = TV.sao_luu_thu_vien(tv, tmp_path / "sl", ngu=lambda s: None)
    assert dem and (sl / "sdb.eni").stat().st_size == SK.sdb(tv).stat().st_size


# (tệp, hàm) được phép gọi `*.connect(…)` trong công cụ có nhắc tới sdb.eni — thêm chỗ mới phải chứng minh nó không mở tệp thật.
DUOC_PHEP = {
    ("endnote_suc_khoe.py", "_mo_ban_chep"),        # mở bản chép tạm
    ("endnote_suc_khoe.py", "do_ranh"),             # immutable=1 (không xin khoá)
    ("tom_tat_endnote_vi.py", "_cuon_lai_va_kiem"),  # mở bản sao lưu
    ("tu_de_xuat_viec.py", "giac_quan_nguon_hong_keo_dai"),  # CSDL của pipeline, không phải EndNote
}


def test_khong_cong_cu_nao_khac_mo_thang_thu_vien():
    la = set()
    for p in sorted((REPO / "tools").glob("*.py")):
        if p.name.startswith("test_") or p.name in ("conftest.py", "chot_hoi_quy_bai_hoc.py"):
            continue
        ma = p.read_text(encoding="utf-8")
        if "sdb.eni" not in ma and "_ket_noi" not in ma:
            continue
        for ham in (n for n in ast.walk(ast.parse(ma)) if isinstance(n, ast.FunctionDef)):
            for g in ast.walk(ham):
                if (isinstance(g, ast.Call) and isinstance(g.func, ast.Attribute) and g.func.attr == "connect"
                        and isinstance(g.func.value, ast.Name) and "sq" in g.func.value.id.lower()):
                    la.add((p.name, ham.name))
    assert ("endnote_suc_khoe.py", "_mo_ban_chep") in la, "bộ quét không thấy chỗ mở đã biết — phép quét hỏng"
    assert la <= DUOC_PHEP, f"công cụ mở SQLite ngoài danh sách: {sorted(la - DUOC_PHEP)}"
