"""Giác quan CHẠY TRƯỚC, SONG SONG của hòm việc phải cho ĐÚNG kết quả và ĐÚNG thứ tự ghi chép như chạy tuần tự — vá 08/12/2026
(YC-21, `tu_de_xuat_viec.py` ≤ 120 giây).

Đo 08/12: sau khi vá bộ đếm commit, các giác quan chỉ đọc còn lại chạy tuần tự ≈ 195 giây (study_readiness C1a 47 · toàn văn 23
· tóm tắt Word 19 · cổng chặn 19 · khâu C1a 18 …). Bản vá đặt trước chúng ở luồng nền (`_chay_truoc`) và lấy kết quả đúng chỗ
gọi cũ (`_lay_truoc`). Rủi ro của song song là ghi chép (giác quan chết · ⓘ · ⚪ · số lệnh) lẫn thứ tự hoặc mất. Các phép thử
giữ: (1) ghi chép của luồng nền vào bộ đệm riêng, phát lại ĐÚNG CHỖ lấy kết quả; (2) `_song_song` phát lại theo thứ tự đầu vào
và ném lỗi ở đúng phần tử như vòng lặp tuần tự; (3) lời gọi đặt trước lệch hàm/đối số với lời gọi ở main ⇒ bỏ kết quả đặt
trước, chạy lại; (4) mỗi khoá đặt trước ở `_dat_truoc_giac_quan_cham` đều được main lấy với ĐÚNG hàm + đối số (không thì mất
tốc độ âm thầm). Ngoại tuyến, không gọi mạng.
"""
from __future__ import annotations

import ast
import importlib.util
import threading
import time
from pathlib import Path

import pytest

_TEP = Path(__file__).resolve().parent / "tu_de_xuat_viec.py"
_sp = importlib.util.spec_from_file_location("tu_de_xuat_viec_chay_truoc", _TEP)
M = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(M)


@pytest.fixture(autouse=True)
def _trang_thai_sach():
    """Lưu rồi khôi phục danh sách ghi chép chung, bộ đếm và bảng đặt trước của mô-đun."""
    cu = {ds.ten: _chung(ds) for ds in (M._GIAC_QUAN_CHET, M._THONG_TIN, M._CHUA_DO)}
    cu_dem = dict.__getitem__(M._SO_GIAC_QUAN, "chay")
    for ds in (M._GIAC_QUAN_CHET, M._THONG_TIN, M._CHUA_DO):
        list.clear(ds)
    dict.__setitem__(M._SO_GIAC_QUAN, "chay", 0)
    M._dong_chay_truoc()
    yield
    M._dong_chay_truoc()
    for ds in (M._GIAC_QUAN_CHET, M._THONG_TIN, M._CHUA_DO):
        list.clear(ds)
        list.extend(ds, cu[ds.ten])
    dict.__setitem__(M._SO_GIAC_QUAN, "chay", cu_dem)


def _chung(ds) -> list:
    """Nội dung THẬT của danh sách chung (bỏ qua bộ đệm theo luồng)."""
    return list(list.__iter__(ds))


def _giac_quan_gia(nhan: str, cho: float = 0.0, loi: Exception | None = None):
    """Giác quan giả: chờ `cho` giây, ghi một dòng chết + một dòng ⓘ + 2 lệnh, rồi trả `nhan` (hoặc ném `loi`)."""
    def ham(*_a, **_k):
        time.sleep(cho)
        M._GIAC_QUAN_CHET.append(f"chet-{nhan}")
        M._THONG_TIN.append(f"tt-{nhan}")
        M._SO_GIAC_QUAN["chay"] += 2
        if loi is not None:
            raise loi
        return nhan
    return ham


def test_song_song_phat_lai_dung_thu_tu_dau_vao_khi_xong_nguoc_thu_tu() -> None:
    """Phần tử đầu chậm nhất (xong sau cùng) mà ghi chép vẫn theo thứ tự đầu vào, số lệnh cộng đủ — như vòng lặp tuần tự."""
    cho = {"a": 0.30, "b": 0.15, "c": 0.0}
    ra = M._song_song(lambda x: _giac_quan_gia(x, cho[x])(), ["a", "b", "c"], 3)
    assert ra == ["a", "b", "c"]
    assert _chung(M._GIAC_QUAN_CHET) == ["chet-a", "chet-b", "chet-c"]
    assert _chung(M._THONG_TIN) == ["tt-a", "tt-b", "tt-c"]
    assert dict.__getitem__(M._SO_GIAC_QUAN, "chay") == 6


def test_song_song_nem_loi_o_phan_tu_dau_tien_loi_chi_phat_lai_phan_truoc() -> None:
    """Phần tử thứ hai lỗi ⇒ ném đúng lỗi đó; ghi chép phần tử 1–2 đã phát lại, phần tử 3 thì KHÔNG (tuần tự đã dừng ở 2)."""
    def ham(x):
        return _giac_quan_gia(x, loi=ValueError(f"hong-{x}") if x in ("b", "c") else None)()
    with pytest.raises(ValueError, match="hong-b"):
        M._song_song(ham, ["a", "b", "c"], 3)
    assert _chung(M._GIAC_QUAN_CHET) == ["chet-a", "chet-b"]
    assert dict.__getitem__(M._SO_GIAC_QUAN, "chay") == 4


def test_song_song_rong_tra_rong() -> None:
    assert M._song_song(lambda x: x, [], 4) == []


def test_lay_truoc_phat_lai_dung_cho_goi_khong_ghi_thang_vao_danh_sach_chung() -> None:
    """Luồng nền đã chạy XONG mà danh sách chung vẫn chưa có ghi chép của nó; main ghi «A» rồi mới lấy ⇒ thứ tự «A» trước —
    đúng như giác quan chạy ở lượt của nó."""
    ham = _giac_quan_gia("B")
    M._chay_truoc("k", ham, 1, x=2)
    M._TRUOC["k"][1].result(timeout=10)   # đợi luồng nền xong
    assert _chung(M._GIAC_QUAN_CHET) == [] and dict.__getitem__(M._SO_GIAC_QUAN, "chay") == 0
    M._GIAC_QUAN_CHET.append("chet-A")
    assert M._lay_truoc("k", ham, 1, x=2) == "B"
    assert _chung(M._GIAC_QUAN_CHET) == ["chet-A", "chet-B"]
    assert _chung(M._THONG_TIN) == ["tt-B"]
    assert dict.__getitem__(M._SO_GIAC_QUAN, "chay") == 2


def test_lay_truoc_chay_o_luong_khac_that() -> None:
    """Đặt trước thật sự chạy ở luồng nền (không phải chạy lại ở luồng chính khi lấy)."""
    luong: list[str] = []

    def ham():
        luong.append(threading.current_thread().name)
        return 1
    M._chay_truoc("k", ham)
    assert M._lay_truoc("k", ham) == 1
    assert luong and luong[0] != threading.current_thread().name and len(luong) == 1


def test_lay_truoc_chua_dat_truoc_thi_chay_ngay() -> None:
    goi: list[tuple] = []

    def ham(*a, **k):
        goi.append((a, k))
        return "ngay"
    assert M._lay_truoc("chua-dat", ham, 3, y=4) == "ngay"
    assert goi == [((3,), {"y": 4})]
    assert M._lay_truoc_neu_co("chua-dat") is None


def test_lay_truoc_lech_doi_so_bo_ket_qua_dat_truoc_chay_lai() -> None:
    """Ai sửa lệnh ở main mà quên chỗ đặt trước ⇒ KHÔNG được trả kết quả của phép đo khác; chạy lại với đối số mới."""
    def ham(x):
        return f"do-{x}"
    M._chay_truoc("k", ham, "cu")
    assert M._lay_truoc("k", ham, "moi") == "do-moi"
    M._chay_truoc("k2", ham, "cu")
    assert M._lay_truoc("k2", lambda x: f"khac-{x}", "cu") == "khac-cu"   # lệch HÀM cũng chạy lại


def test_lay_truoc_nem_lai_loi_cua_luong_nen_kem_ghi_chep() -> None:
    ham = _giac_quan_gia("L", loi=RuntimeError("giac quan hong"))
    M._chay_truoc("k", ham)
    with pytest.raises(RuntimeError, match="giac quan hong"):
        M._lay_truoc("k", ham)
    assert _chung(M._GIAC_QUAN_CHET) == ["chet-L"]


def test_lay_truoc_neu_co_tra_ket_qua_va_phat_lai() -> None:
    M._chay_truoc(("dem", "/x"), _giac_quan_gia("D"))
    assert M._lay_truoc_neu_co(("dem", "/x")) == "D"
    assert _chung(M._GIAC_QUAN_CHET) == ["chet-D"]
    assert M._lay_truoc_neu_co(("dem", "/x")) is None   # lấy một lần


def test_song_song_long_trong_luong_dat_truoc_phat_lai_vao_bo_dem_cua_luong_do() -> None:
    """`_song_song` gọi từ trong một giác quan đặt trước: ghi chép vào bộ đệm của luồng đặt trước, chỉ ra danh sách chung khi
    main lấy kết quả."""
    def giac_quan():
        M._THONG_TIN.append("truoc")
        return M._song_song(lambda x: _giac_quan_gia(x, 0.1 if x == "p" else 0.0)(), ["p", "q"], 2)
    M._chay_truoc("k", giac_quan)
    M._TRUOC["k"][1].result(timeout=10)
    assert _chung(M._THONG_TIN) == []
    assert M._lay_truoc("k", giac_quan) == ["p", "q"]
    assert _chung(M._THONG_TIN) == ["truoc", "tt-p", "tt-q"]
    assert dict.__getitem__(M._SO_GIAC_QUAN, "chay") == 4


def test_dong_chay_truoc_xoa_bang() -> None:
    M._chay_truoc("k", lambda: 1)
    M._dong_chay_truoc()
    assert M._TRUOC == {} and M._EX_TRUOC is None


def _cac_goi(cay: ast.AST, ten: str) -> list[ast.Call]:
    return [n for n in ast.walk(cay) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == ten]


def _khoa(goi: ast.Call) -> str:
    return ast.dump(goi.args[0])


def _chu_ky(goi: ast.Call) -> str:
    """Hàm + đối số + từ khoá (xếp theo tên) của một lời gọi `_chay_truoc`/`_lay_truoc`, bỏ đối số khoá."""
    return ast.dump(ast.Tuple(elts=list(goi.args[1:]), ctx=ast.Load())) + "|" + "|".join(
        f"{k.arg}={ast.dump(k.value)}" for k in sorted(goi.keywords, key=lambda k: k.arg or ""))


def test_moi_khoa_dat_truoc_deu_duoc_main_lay_dung_ham_va_doi_so() -> None:
    """Khoá đặt trước mà main không lấy (hoặc lấy với đối số khác) ⇒ luồng nền chạy uổng và main chạy lại — kết quả vẫn đúng
    nhưng mất tốc độ ÂM THẦM. Chốt tĩnh trên cây cú pháp: mỗi `_chay_truoc` ở `_dat_truoc_giac_quan_cham` có đúng MỘT chỗ lấy
    trong main, cùng hàm + đối số (hoặc `_lay_truoc_neu_co` cùng khoá); và main thật sự gọi `_dat_truoc_giac_quan_cham`."""
    cay = ast.parse(_TEP.read_text(encoding="utf-8"))
    ham = {n.name: n for n in cay.body if isinstance(n, ast.FunctionDef)}
    dat = _cac_goi(ham["_dat_truoc_giac_quan_cham"], "_chay_truoc")
    main = ham["main"]
    assert _cac_goi(main, "_dat_truoc_giac_quan_cham"), "main không gọi _dat_truoc_giac_quan_cham"
    lay = {_khoa(g): g for g in _cac_goi(main, "_lay_truoc")}
    lay_neu_co = {_khoa(g) for g in _cac_goi(main, "_lay_truoc_neu_co")}
    assert len(dat) >= 8, f"chỉ còn {len(dat)} giác quan đặt trước — kiểm lại bản vá tốc độ"
    for g in dat:
        k = _khoa(g)
        if k in lay_neu_co:
            continue
        assert k in lay, f"khoá đặt trước {ast.unparse(g.args[0])} không được main lấy"
        assert _chu_ky(g) == _chu_ky(lay[k]), (
            f"khoá {ast.unparse(g.args[0])}: đặt trước `{ast.unparse(g)}` lệch chỗ lấy `{ast.unparse(lay[k])}`")


def test_main_van_goi_truc_tiep_cam_bien_commit_nhieu_nhanh() -> None:
    """BH119: khối ⑦c của main phải GỌI `dem_commit_chua_co_tren_remote` (đường dự phòng khi không đặt trước) — bản vá tốc độ
    không được tháo lời gọi đó."""
    cay = ast.parse(_TEP.read_text(encoding="utf-8"))
    main = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    assert _cac_goi(main, "dem_commit_chua_co_tren_remote")
