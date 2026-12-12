"""Giác quan CHẠY TRƯỚC, SONG SONG của hòm việc phải cho ĐÚNG kết quả và ĐÚNG thứ tự ghi chép như chạy tuần tự — vá 08/12/2026
(YC-21, `tu_de_xuat_viec.py` ≤ 120 giây).

Đo 08/12: sau khi vá bộ đếm commit, các giác quan chỉ đọc còn lại chạy tuần tự ≈ 195 giây (study_readiness C1a 47 · toàn văn 23
· tóm tắt Word 19 · cổng chặn 19 · khâu C1a 18 …). Bản vá đặt trước chúng ở luồng nền (`_chay_truoc`) và lấy kết quả đúng chỗ
gọi cũ qua lớp bọc `_co_the_chay_truoc` — dòng thi hành trong `main()` giữ NGUYÊN VĂN (các chốt khớp dòng gọi vẫn đúng). Rủi
ro của song song là ghi chép (giác quan chết · ⓘ · ⚪ · số lệnh) lẫn thứ tự hoặc mất. Các phép thử giữ: (1) ghi chép của luồng
nền vào bộ đệm riêng, phát lại ĐÚNG CHỖ gọi; (2) `_song_song` phát lại theo thứ tự đầu vào và ném lỗi ở đúng phần tử như vòng
lặp tuần tự; (3) lệch hàm/đối số ⇒ chạy lại, không trả kết quả của phép đo khác; (4) luồng có bộ đệm không tiêu thụ (không
đợi việc xếp hàng sau chính nó); (5) mỗi lời đặt trước ở `_dat_truoc_giac_quan_cham` khớp một dòng gọi trong main (không thì
mất tốc độ âm thầm). Ngoại tuyến, không gọi mạng.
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


def _boc(nhan: str, cho: float = 0.0, loi: Exception | None = None):
    """Giác quan giả ĐÃ BỌC `_co_the_chay_truoc` (như giác quan thật của hòm việc)."""
    return M._co_the_chay_truoc(_giac_quan_gia(nhan, cho, loi))


def test_goi_y_nguyen_nhan_ket_qua_dat_truoc_phat_lai_dung_cho_goi() -> None:
    """Luồng nền đã XONG mà danh sách chung chưa có ghi chép của nó; main ghi «A» rồi mới gọi ⇒ «A» trước — đúng như giác quan
    chạy ở lượt của nó; số lệnh cộng đúng một lần."""
    ham = _boc("B")
    assert M._chay_truoc(ham, 1, x=2) is True
    M._TRUOC[ham.__wrapped__][0][1].result(timeout=10)
    assert _chung(M._GIAC_QUAN_CHET) == [] and dict.__getitem__(M._SO_GIAC_QUAN, "chay") == 0
    M._GIAC_QUAN_CHET.append("chet-A")
    assert ham(1, x=2) == "B"
    assert _chung(M._GIAC_QUAN_CHET) == ["chet-A", "chet-B"]
    assert _chung(M._THONG_TIN) == ["tt-B"]
    assert dict.__getitem__(M._SO_GIAC_QUAN, "chay") == 2


def test_dat_truoc_chay_o_luong_khac_va_chi_mot_lan() -> None:
    luong: list[str] = []

    @M._co_the_chay_truoc
    def ham():
        luong.append(threading.current_thread().name)
        return 1
    M._chay_truoc(ham)
    assert ham() == 1
    assert len(luong) == 1 and luong[0] != threading.current_thread().name


def test_chua_dat_truoc_thi_chay_ngay() -> None:
    goi: list[tuple] = []

    @M._co_the_chay_truoc
    def ham(*a, **k):
        goi.append((a, k))
        return "ngay"
    assert ham(3, y=4) == "ngay"
    assert goi == [((3,), {"y": 4})]


def test_lech_doi_so_hoac_lech_ham_thi_chay_lai() -> None:
    """Ai sửa dòng gọi ở main mà quên chỗ đặt trước ⇒ KHÔNG được trả kết quả của phép đo khác."""
    @M._co_the_chay_truoc
    def ham(x):
        return f"do-{x}"

    @M._co_the_chay_truoc
    def ham_khac(x):
        return f"khac-{x}"
    M._chay_truoc(ham, "cu")
    assert ham("moi") == "do-moi"
    assert ham_khac("cu") == "khac-cu"
    assert ham("cu") == "do-cu"   # lời đặt trước đúng đối số vẫn còn và được dùng


def test_nem_lai_loi_cua_luong_nen_kem_ghi_chep() -> None:
    ham = _boc("L", loi=RuntimeError("giac quan hong"))
    M._chay_truoc(ham)
    with pytest.raises(RuntimeError, match="giac quan hong"):
        ham()
    assert _chung(M._GIAC_QUAN_CHET) == ["chet-L"]


def test_tham_so_ra_chep_chi_tiet_sang_dict_cua_cho_goi() -> None:
    """`dem_commit_chua_co_tren_remote(duong, chi_tiet)` ghi chi tiết vào dict của chỗ gọi: lời đặt trước dùng dict riêng,
    khi trúng phải chép sang dict của main; dict khác nội dung không làm lệch phép so."""
    goi: list[str] = []

    @M._co_the_chay_truoc(tham_so_ra=(1,))
    def dem(duong, chi_tiet=None):
        goi.append(duong)
        if chi_tiet is not None:
            chi_tiet["nen"] = f"nen-{duong}"
        return (3, [duong])
    M._chay_truoc(dem, "r1", {})
    M._TRUOC[dem.__wrapped__][0][1].result(timeout=10)
    ct: dict = {}
    assert dem("r1", ct) == (3, ["r1"]) and ct == {"nen": "nen-r1"}
    assert goi == ["r1"]                      # chỉ chạy MỘT lần (ở luồng nền)
    ct2: dict = {}
    assert dem("r2", ct2) == (3, ["r2"]) and ct2 == {"nen": "nen-r2"}


def test_luong_co_bo_dem_khong_tieu_thu_dat_truoc() -> None:
    """Gọi từ luồng có bộ đệm (luồng nền, luồng `_song_song`) ⇒ chạy thẳng, không đợi một việc có thể còn xếp hàng."""
    goi: list[str] = []

    @M._co_the_chay_truoc
    def ham():
        goi.append(threading.current_thread().name)
        return "x"
    M._chay_truoc(ham)
    M._TRUOC[ham.__wrapped__][0][1].result(timeout=10)
    (loai, gia_tri), _bd, _dem = M._chay_co_bo_dem(ham)
    assert (loai, gia_tri) == ("ok", "x")
    assert len(goi) == 2 and len(M._TRUOC[ham.__wrapped__]) == 1   # lời đặt trước vẫn còn cho luồng chính


def test_chay_truoc_tu_choi_ham_khong_boc() -> None:
    """Hàm thay thế lúc kiểm thử (không bọc) ⇒ không đặt trước; main gọi thẳng hàm thay thế như cũ."""
    assert M._chay_truoc(lambda: 1) is False
    assert M._TRUOC == {}


def test_song_song_long_trong_luong_dat_truoc_phat_lai_vao_bo_dem_cua_luong_do() -> None:
    """`_song_song` gọi từ trong một giác quan đặt trước: ghi chép vào bộ đệm của luồng đặt trước, chỉ ra danh sách chung khi
    main gọi."""
    @M._co_the_chay_truoc
    def giac_quan():
        M._THONG_TIN.append("truoc")
        return M._song_song(lambda x: _giac_quan_gia(x, 0.1 if x == "p" else 0.0)(), ["p", "q"], 2)
    M._chay_truoc(giac_quan)
    M._TRUOC[giac_quan.__wrapped__][0][1].result(timeout=10)
    assert _chung(M._THONG_TIN) == []
    assert giac_quan() == ["p", "q"]
    assert _chung(M._THONG_TIN) == ["truoc", "tt-p", "tt-q"]
    assert dict.__getitem__(M._SO_GIAC_QUAN, "chay") == 4


def test_dong_chay_truoc_doi_viec_dang_chay_va_xoa_bang() -> None:
    xong: list[bool] = []

    @M._co_the_chay_truoc
    def cham():
        time.sleep(0.2)
        xong.append(True)
    M._chay_truoc(cham)
    time.sleep(0.05)
    M._dong_chay_truoc()
    assert xong == [True]
    assert M._TRUOC == {} and M._EX_TRUOC is None


def _cac_goi(cay: ast.AST, ten: str) -> list[ast.Call]:
    return [n for n in ast.walk(cay) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == ten]


def _chu_ky(args: list[ast.expr], keywords: list[ast.keyword], bo: tuple[int, ...]) -> str:
    """Đối số (bỏ vị trí ĐẦU RA) + từ khoá xếp theo tên — để so lời đặt trước với dòng gọi trong main."""
    return "|".join("RA" if i in bo else ast.dump(x) for i, x in enumerate(args)) + "||" + "|".join(
        f"{k.arg}={ast.dump(k.value)}" for k in sorted(keywords, key=lambda k: k.arg or ""))


def test_moi_loi_dat_truoc_khop_mot_dong_goi_trong_main() -> None:
    """Lời đặt trước không khớp dòng gọi nào trong main ⇒ luồng nền chạy uổng, main chạy lại — kết quả vẫn đúng nhưng mất tốc
    độ ÂM THẦM. Chốt tĩnh: mỗi `_chay_truoc(f, …)` ở `_dat_truoc_giac_quan_cham` có ít nhất một lời gọi `f(…)` trong main cùng
    đối số + từ khoá (trừ vị trí đầu ra khai ở `_co_the_chay_truoc`); `f` phải là hàm đã bọc (không thì `_chay_truoc` lặng lẽ
    bỏ qua); main thật sự gọi `_dat_truoc_giac_quan_cham`."""
    cay = ast.parse(_TEP.read_text(encoding="utf-8"))
    ham = {n.name: n for n in cay.body if isinstance(n, ast.FunctionDef)}
    dat = _cac_goi(ham["_dat_truoc_giac_quan_cham"], "_chay_truoc")
    main = ham["main"]
    assert _cac_goi(main, "_dat_truoc_giac_quan_cham"), "main không gọi _dat_truoc_giac_quan_cham"
    assert len(dat) >= 8, f"chỉ còn {len(dat)} giác quan đặt trước — kiểm lại bản vá tốc độ"
    # Nơi tiêu thụ: main + các hàm cấp mô-đun main gọi TRỰC TIẾP (12/12/2026: NTD-11 được gọi trong ap_nguyen_tac_duyet).
    noi = [main] + [ham[t] for t in sorted({c.func.id for c in ast.walk(main) if isinstance(c, ast.Call)
                                            and isinstance(c.func, ast.Name)} & set(ham) - {"_dat_truoc_giac_quan_cham"})]
    for g in dat:
        ten = g.args[0].id
        f = getattr(M, ten)
        assert hasattr(f, "_tham_so_ra"), f"{ten} chưa bọc @_co_the_chay_truoc — _chay_truoc sẽ bỏ qua"
        bo = f._tham_so_ra
        muon = _chu_ky(list(g.args[1:]), g.keywords, bo)
        co = [_chu_ky(list(c.args), c.keywords, bo) for n in noi for c in _cac_goi(n, ten)]
        assert muon in co, f"đặt trước `{ast.unparse(g)}` không khớp dòng gọi nào của {ten} trong main (hay hàm main gọi)"


def test_giac_quan_cuoi_luot_duoc_dat_truoc_20261212() -> None:
    """YC-21 (12/12/2026): đo trên máy thật, nửa sau của main còn ba giác quan chỉ đọc chạy TUẦN TỰ trên đường găng — skill
    tài khoản 4,5 · PR chờ gộp 2,1 · NTD-11 (lời duyệt hết hiệu lực, trong `ap_nguyen_tac_duyet`) 9,6 giây; lượt sau khởi
    động máy (tải ~11) đo 165 > 120 giây. Ba giác quan này phải nằm trong `_dat_truoc_giac_quan_cham`, và `ap_nguyen_tac_duyet`
    phải lấy NTD-11 qua lớp bọc `loi_duyet_het_hieu_luc` (gọi thẳng `nguyen_tac_duyet` ⇒ bỏ qua kết quả chạy trước)."""
    cay = ast.parse(_TEP.read_text(encoding="utf-8"))
    ham = {n.name: n for n in cay.body if isinstance(n, ast.FunctionDef)}
    dat = {g.args[0].id for g in _cac_goi(ham["_dat_truoc_giac_quan_cham"], "_chay_truoc")}
    thieu = {"giac_quan_skill_tai_khoan", "giac_quan_pr_cho_gop", "loi_duyet_het_hieu_luc"} - dat
    assert not thieu, f"chưa đặt trước: {sorted(thieu)}"
    assert _cac_goi(ham["ap_nguyen_tac_duyet"], "loi_duyet_het_hieu_luc"), "ap_nguyen_tac_duyet không lấy NTD-11 qua lớp bọc"


def test_ntd11_dat_truoc_loi_van_thanh_giac_quan_chet(monkeypatch) -> None:
    """Lỗi của NTD-11 ở luồng nền phải ném lại ĐÚNG CHỖ trong `ap_nguyen_tac_duyet` ⇒ giác quan chết (⚪) và bảng giữ nguyên —
    như khi chạy tuần tự; không được nuốt lỗi thành «không có lời duyệt hết hiệu lực»."""
    def _hong(goc_mea):
        raise ValueError("so-nguyen-tac-hong")
    boc = M._co_the_chay_truoc(_hong)
    monkeypatch.setattr(M, "loi_duyet_het_hieu_luc", boc)
    assert M._chay_truoc(M.loi_duyet_het_hieu_luc, M._GOC_MEA)
    dong = [(2, "🤖", "việc thử", "lệnh thử")]
    assert M.ap_nguyen_tac_duyet(list(dong)) == dong
    assert any("nguyên tắc duyệt" in str(x) and "ValueError" in str(x) for x in _chung(M._GIAC_QUAN_CHET))


def test_ntd11_than_ham_that_khong_nuot_loi_cua_nguyen_tac_duyet(monkeypatch, tmp_path) -> None:
    """Thân THẬT của `loi_duyet_het_hieu_luc` (không thay bằng hàm giả): `nguyen_tac_duyet` ném lỗi ⇒ lỗi đi qua luồng nền
    tới `ap_nguyen_tac_duyet` ⇒ giác quan chết mang đúng tên lỗi, bảng giữ nguyên. Bắt đột biến bọc try/except trong thân
    hàm (nuốt lỗi thành «0 lời duyệt hết hiệu lực» = xanh giả)."""
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "nguyen_tac_duyet.py").write_text(
        "class LoiNtd11Gia(Exception):\n    pass\n\n\n"
        "def giac_quan_loi_duyet_het_hieu_luc(goc_mea=None):\n    raise LoiNtd11Gia('so-nguyen-tac-hong')\n\n\n"
        "def chuan_hoa(ds):\n    return ds, {'ngoai_danh_muc': [], 'he_con_viec': []}\n",
        encoding="utf-8", newline="\n")
    monkeypatch.setattr(M, "REPO", tmp_path)
    assert M._chay_truoc(M.loi_duyet_het_hieu_luc, M._GOC_MEA)
    dong = [(2, "🤖", "việc thử", "lệnh thử")]
    assert M.ap_nguyen_tac_duyet(list(dong)) == dong
    assert any("nguyên tắc duyệt" in str(x) and "LoiNtd11Gia" in str(x) for x in _chung(M._GIAC_QUAN_CHET))

def test_main_van_goi_truc_tiep_cam_bien_commit_nhieu_nhanh() -> None:
    """BH119: khối ⑦c của main phải GỌI `dem_commit_chua_co_tren_remote` — bản vá tốc độ không được tháo lời gọi đó."""
    cay = ast.parse(_TEP.read_text(encoding="utf-8"))
    main = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    assert _cac_goi(main, "dem_commit_chua_co_tren_remote")
