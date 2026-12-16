# -*- coding: utf-8 -*-
"""TRẦN SỐ BẢN + BỎ BẢN TRÙNG cho kho sao lưu thư viện EndNote (16/12/2026).

Số đo thật: lúc EndNote kẹt ghi (14–16/12/2026) công cụ thử ghi lặp lại, mỗi lần thử chụp một bản ~94 MB vào
`~/.ebm-endnote-sao-luu`: 130 bản trong ba ngày (74 bản riêng ngày 15/12). Tầng ① của luật giữ–xoá («giữ MỌI bản trong
48 giờ») không có trần nên giữ hết ⇒ kho 13,8 GB, máy còn 28,9 GiB, bác sĩ hỏi «dung lượng bị chiếm dụng hết không rõ».
Hai bản cuối (11:44 và 11:49 ngày 16/12) trùng md5 sdb.eni — thư viện không đổi mà vẫn tốn thêm 94 MB.

Các chốt khoá:
  ① tầng ① giữ tối đa `giu_toi_da_trong_gio` bản MỚI NHẤT trong khung giờ; bản tràn trần xét tiếp như tầng ② (mốc ngày);
     bản giữ ở tầng ① cũng đánh dấu mốc ngày của nó (không giữ thêm bản «mốc ngày» trùng lặp);
  ② tái hiện bão ghi 15–16/12: 97 bản trong 48 giờ ⇒ giữ đúng 11 (10 trần + mốc ngày 15/12);
  ③ trần rất lớn ⇒ hành vi cũ (giữ mọi bản trong khung); trần 0 ⇒ chỉ còn mốc ngày;
  ④ `sao_luu_thu_vien`: bản vừa chụp trùng từng byte bản MỚI NHẤT ⇒ bỏ bản mới, trả bản cũ; khác một byte / khác danh sách
     tệp / chỉ trùng một bản CŨ HƠN ⇒ giữ bản mới; so sánh hỏng ⇒ giữ bản mới (bỏ trùng không bao giờ làm hỏng sao lưu);
  ⑤ CLI `--toi-da-trong-gio` truyền đúng xuống hàm dọn.

Ngoại tuyến; kho thử trong tmp_path, dọn bằng `xoa_han=True` — không bao giờ đổ thư mục thử vào Thùng rác thật.
"""
from __future__ import annotations

import importlib.util
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(rel: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / rel)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


tt = _nap("tools/tom_tat_endnote_vi.py", "_tt_tran_sao_luu")
BAY_GIO = datetime(2026, 12, 16, 12, 0, 0)


def _ban(goc: Path, moc: datetime, noi_dung: bytes = b"x" * 8192) -> Path:
    d = goc / f"My EndNote Library-{moc.strftime('%Y%m%d-%H%M%S')}"
    d.mkdir(parents=True)
    (d / "sdb.eni").write_bytes(noi_dung)
    return d


def _don(goc: Path, **kw) -> dict:
    kw.setdefault("giu_it_nhat", 0)
    return tt.don_sao_luu_cu(goc, ap_dung=True, xoa_han=True, bay_gio=BAY_GIO, **kw)


def _con(goc: Path) -> list[str]:
    return sorted(p.name.removeprefix("My EndNote Library-") for p in goc.iterdir())


# ── ① ② ③ Trần số bản của tầng ① ─────────────────────────────────────────────────────────────────────────────────


def test_tran_giu_10_ban_moi_nhat_ban_tran_roi_xuong_moc_ngay(tmp_path):
    goc = tmp_path / "kho"
    hom_nay = [datetime(2026, 12, 16, h, 0) for h in range(1, 12)] + [datetime(2026, 12, 16, 0, 30)]   # 12 bản
    hom_qua = [datetime(2026, 12, 15, h, 0) for h in range(13, 19)]                                     # 6 bản
    for m in hom_nay + hom_qua:
        _ban(goc, m)
    bc = _don(goc)
    assert _con(goc) == [
        "20261215-180000",                                       # tràn trần ⇒ tầng ②: bản MỚI NHẤT của ngày 15/12
        *(f"20261216-{h:02d}0000" for h in range(2, 12)),       # 10 bản mới nhất (02:00…11:00)
    ]
    assert (bc["xet"], bc["giu"], len(bc["xoa"])) == (18, 11, 7)
    # 01:00 và 00:30 cùng ngày 16/12 — ngày đó đã có mốc (bản 11:00 ở tầng ①) ⇒ bị dọn, không giữ thêm làm «mốc ngày»
    assert {"My EndNote Library-20261216-010000", "My EndNote Library-20261216-003000"} <= set(bc["xoa"])


def test_tai_hien_bao_ghi_15_16_12_giu_11_ban(tmp_path):
    goc = tmp_path / "kho"
    moc = [datetime(2026, 12, 15, 0, 5) + timedelta(minutes=19 * i) for i in range(74)]   # 74 bản rải ngày 15/12
    moc += [datetime(2026, 12, 16, 4, 0) + timedelta(minutes=20 * i) for i in range(23)]  # 23 bản sáng 16/12
    assert all(m.date() == datetime(2026, 12, 15).date() for m in moc[:74])
    for m in moc:
        _ban(goc, m)
    bc = _don(goc, giu_it_nhat=tt.GIU_IT_NHAT_SAO_LUU)            # tham số MẶC ĐỊNH như đường ghi tự động
    assert tt.GIU_TOI_DA_TRONG_GIO_SAO_LUU == 10
    assert bc["giu"] == 11 and len(list(goc.iterdir())) == 11    # trước 16/12: giữ cả 97 (≈ 9,1 GB)


def test_tran_rat_lon_la_hanh_vi_cu_tran_0_chi_con_moc_ngay(tmp_path):
    goc = tmp_path / "kho"
    for h in range(1, 12):
        _ban(goc, datetime(2026, 12, 16, h, 0))
    _ban(goc, datetime(2026, 12, 15, 20, 0))
    _ban(goc, datetime(2026, 12, 15, 8, 0))
    bc = _don(goc, giu_toi_da_trong_gio=10**6)
    assert bc["giu"] == 13 and not bc["xoa"]                      # mọi bản trong 48 giờ — đúng luật cũ
    bc0 = _don(goc, giu_toi_da_trong_gio=0)
    assert _con(goc) == ["20261215-200000", "20261216-110000"]   # chỉ còn bản mới nhất của mỗi ngày
    assert bc0["giu"] == 2


def test_ba_tang_ngay_thang_khong_doi_khi_duoi_tran(tmp_path):
    goc = tmp_path / "kho"
    for s in ("20261216-110000", "20261216-090000", "20261215-130000",
              "20261213-200000", "20261213-080000", "20261212-100000",
              "20261113-100000", "20261112-100000", "20261020-100000"):
        _ban(goc, datetime.strptime(s, "%Y%m%d-%H%M%S"))
    bc = _don(goc)
    assert _con(goc) == ["20261020-100000", "20261113-100000", "20261212-100000", "20261213-200000",
                         "20261215-130000", "20261216-090000", "20261216-110000"]
    assert (bc["giu"], len(bc["xoa"])) == (7, 2)


# ── ④ Bỏ bản trùng ngay lúc sao lưu ─────────────────────────────────────────────────────────────────────────────────


def _thu_vien(tmp_path: Path, so_dong: int = 40) -> Path:
    tv = tmp_path / "Lib.enl"
    tv.write_bytes(b"enl")
    sdb = tmp_path / "Lib.Data" / "sdb"
    sdb.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(sdb / "sdb.eni")
    c.execute("create table if not exists refs(id integer, abstract text)")
    c.executemany("insert into refs values (?, ?)", [(i, "x" * 500) for i in range(so_dong)])
    c.commit()
    c.close()
    return tv


def _them_dong(tv: Path) -> None:
    c = sqlite3.connect(tv.with_suffix(".Data") / "sdb" / "sdb.eni")
    c.execute("insert into refs values (999, 'đổi')")
    c.commit()
    c.close()


def _lui_moc(d: Path, phut: int) -> Path:
    """Đổi tên bản sao lưu sang mốc SỚM hơn — hai lần sao lưu trong cùng một giây sẽ trùng tên thư mục."""
    moc = datetime.strptime(d.name[-15:], "%Y%m%d-%H%M%S") - timedelta(minutes=phut)
    moi = d.with_name(f"{d.name[:-15]}{moc.strftime('%Y%m%d-%H%M%S')}")
    d.rename(moi)
    return moi


def _khong_don(monkeypatch):
    monkeypatch.setattr(tt, "don_sao_luu_cu", lambda *a, **k: {})


def test_thu_vien_khong_doi_thi_khong_tao_ban_moi(tmp_path, monkeypatch):
    _khong_don(monkeypatch)
    tv = _thu_vien(tmp_path)
    kho = tmp_path / "sl"
    cu = _lui_moc(tt.sao_luu_thu_vien(tv, kho), 5)
    d = tt.sao_luu_thu_vien(tv, kho)
    assert d == cu and [p.name for p in kho.iterdir()] == [cu.name]
    assert (d / "sdb.eni").is_file() and (d / "Lib.enl").read_bytes() == b"enl"


def test_thu_vien_doi_mot_dong_thi_giu_ban_moi(tmp_path, monkeypatch):
    _khong_don(monkeypatch)
    tv = _thu_vien(tmp_path)
    kho = tmp_path / "sl"
    cu = _lui_moc(tt.sao_luu_thu_vien(tv, kho), 5)
    _them_dong(tv)
    d = tt.sao_luu_thu_vien(tv, kho)
    assert d != cu and len(list(kho.iterdir())) == 2


def test_khac_danh_sach_tep_thi_giu_ban_moi(tmp_path, monkeypatch):
    _khong_don(monkeypatch)
    tv = _thu_vien(tmp_path)
    kho = tmp_path / "sl"
    cu = _lui_moc(tt.sao_luu_thu_vien(tv, kho), 5)
    (cu / "GIAO-DICH-MO.txt").write_text("bản cũ chụp giữa giao dịch", encoding="utf-8")
    d = tt.sao_luu_thu_vien(tv, kho)
    assert d != cu and len(list(kho.iterdir())) == 2


def test_chi_trung_ban_cu_hon_ban_moi_nhat_thi_van_giu(tmp_path, monkeypatch):
    _khong_don(monkeypatch)
    tv = _thu_vien(tmp_path)
    kho = tmp_path / "sl"
    a = _lui_moc(tt.sao_luu_thu_vien(tv, kho), 10)              # trạng thái 1
    sdb = tv.with_suffix(".Data") / "sdb" / "sdb.eni"
    goc_byte = sdb.read_bytes()
    _them_dong(tv)
    _lui_moc(tt.sao_luu_thu_vien(tv, kho), 5)                    # trạng thái 2 = bản MỚI NHẤT
    sdb.write_bytes(goc_byte)                                    # thư viện quay về trạng thái 1
    d = tt.sao_luu_thu_vien(tv, kho)
    assert d != a and len(list(kho.iterdir())) == 3              # vẫn có mốc theo thời gian


def test_so_sanh_hong_thi_giu_ban_moi(tmp_path, monkeypatch):
    _khong_don(monkeypatch)
    tv = _thu_vien(tmp_path)
    kho = tmp_path / "sl"
    cu = _lui_moc(tt.sao_luu_thu_vien(tv, kho), 5)

    def no(*_a, **_k):
        raise OSError("đọc hỏng")

    monkeypatch.setattr(tt, "_ban_truoc_trung_noi_dung", no)
    d = tt.sao_luu_thu_vien(tv, kho)
    assert d != cu and (d / "sdb.eni").is_file() and len(list(kho.iterdir())) == 2


def test_ban_truoc_trung_bo_qua_muc_khong_phai_sao_luu(tmp_path):
    goc = tmp_path / "kho"
    moi = _ban(goc, datetime(2026, 12, 16, 11, 0))
    khac = goc / "san-pham-khac-20261216-115900"                 # mới hơn nhưng KHÔNG có sdb.eni ⇒ không phải sao lưu
    khac.mkdir()
    (khac / "noi-dung.txt").write_text("x", encoding="utf-8")
    assert tt._ban_truoc_trung_noi_dung(goc, moi) is None        # không có bản sao lưu nào khác để so
    cu = _ban(goc, datetime(2026, 12, 16, 10, 0))
    assert tt._ban_truoc_trung_noi_dung(goc, moi) == cu


# ── ⑤ CLI ────────────────────────────────────────────────────────────────────────────────────────────────────────


def test_cli_truyen_tran_xuong_ham_don(monkeypatch, capsys):
    nhan: dict = {}

    def gia(**kw):
        nhan.update(kw)
        return {"goc": "kho", "xet": 0, "giu": 0, "xoa": [], "byte": 0, "loi": [], "ap_dung": False,
                "xoa_han": False, "noi_cho_xoa": "", "bo_qua_khong_khop": 0}

    monkeypatch.setattr(tt, "don_sao_luu_cu", gia)
    assert tt.main(["--don-sao-luu", "--toi-da-trong-gio", "3"]) == 0
    assert nhan["giu_toi_da_trong_gio"] == 3 and nhan["ap_dung"] is False
    assert tt.main(["--don-sao-luu"]) == 0 and nhan["giu_toi_da_trong_gio"] == tt.GIU_TOI_DA_TRONG_GIO_SAO_LUU
    capsys.readouterr()
