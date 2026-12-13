"""Hồi quy hai lỗi đo được khi THI HÀNH quyết định của bác sĩ ngày 13/12/2026 (bác sĩ: «Hoàn thiện các vấn đề còn lại để đạt chuẩn»).

1. `tim_chung_cu_khoang_trong.thong_tin_nguon` gửi MỌI PMID trong MỘT URL esummary. Lượt 180 nguồn chạy được; lượt `--top 600`
   gửi 534 PMID ⇒ NCBI từ chối ⇒ cả 534 nguồn thành «không hỏi được PubMed» dù mạng thông. Vá: chia lô ≤ 200 UID.
2. `obsidian_may_chu.dat_che_do_khai`: hai lệnh liền nhau (A rồi C) cùng một giây ⇒ tên sao lưu trùng ⇒ bản thứ hai ĐÈ bản thứ
   nhất (mất trạng thái trước lệnh đầu). Vá: tên mang khoá + mở «x», trùng ⇒ hậu tố -2, -3…
Không mạng (lời gọi NCBI là hàm giả), HOME giả dưới tmp_path.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_lo_esummary_sao_luu_20261213.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


TK = _nap("_tim_kt_lo_esummary", "tim_chung_cu_khoang_trong.py")
MC = _nap("_obsidian_may_chu_sao_luu", "obsidian_may_chu.py")


class _NcbiGia:
    """esummary giả: trả năm/tiêu đề cho mọi id; lô > `tran` UID ⇒ lỗi như NCBI thật; ghi lại số id mỗi lời gọi."""

    def __init__(self, tran: int = 200, hong_lo: int | None = None):
        self.tran, self.hong_lo, self.lo = tran, hong_lo, []

    def __call__(self, url: str):
        ids = re.search(r"[?&]id=([^&]*)", url).group(1).split(",")
        self.lo.append(len(ids))
        if len(ids) > self.tran or (self.hong_lo is not None and len(self.lo) == self.hong_lo):
            return None
        return {"result": {i: {"pubdate": "2020 Jan", "title": "Bài %s" % i} for i in ids}}


def test_esummary_chia_lo_khong_qua_tran_ncbi(monkeypatch):
    monkeypatch.setattr(TK, "NGHI_GIUA_LOI_GOI", 0)
    pmids = [str(10_000_000 + i) for i in range(534)]
    goi = _NcbiGia()
    tt = TK.thong_tin_nguon(pmids, goi=goi)
    assert goi.lo == [200, 200, 134]
    assert tt is not None and set(tt) == set(pmids) and tt[pmids[0]] == (2020, "Bài %s" % pmids[0])


def test_mot_lo_hong_thi_ca_luot_khong_hoi_duoc(monkeypatch):
    monkeypatch.setattr(TK, "NGHI_GIUA_LOI_GOI", 0)
    pmids = [str(20_000_000 + i) for i in range(450)]
    assert TK.thong_tin_nguon(pmids, goi=_NcbiGia(hong_lo=2)) is None, "kết quả nửa vời ⇒ nguồn thiếu năm bị tìm sai nghĩa"


def test_luot_lon_khong_con_thanh_khong_hoi_duoc_ca_lo(monkeypatch):
    monkeypatch.setattr(TK, "NGHI_GIUA_LOI_GOI", 0)
    pmids = [str(30_000_000 + i) for i in range(534)]
    goi = _NcbiGia()
    ket, hoi_duoc = TK.tim(pmids, ham_nguon=lambda ps: TK.thong_tin_nguon(ps, goi=goi),
                           ham_mot=lambda p, nam, td: {"do_duoc": True, "ung_vien": [], "so_lac": 0}, in_ra=lambda s: None)
    assert hoi_duoc == 534
    assert not [k for k, v in ket.items() if v.get("do_duoc") is False]


def test_hai_lenh_cung_giay_khong_de_sao_luu(tmp_path):
    nha = tmp_path / "nha"
    nha.mkdir()
    tep = nha / ".ebm-obsidian-vault.json"
    tep.write_text(json.dumps({"vault": str(tmp_path / "v"), "duyet": "x"}), encoding="utf-8")
    goc = tep.read_bytes()
    luc = dt.datetime(2026, 12, 13, 8, 2, 16, tzinfo=dt.timezone(dt.timedelta(hours=7)))
    loi = "Chặn cả A và C (Khuyến nghị)"
    assert MC.dat_che_do_khai("may_chu_che_do", "chan", MC.CHE_DO_HOP_LE, loi, True, home=nha, bay_gio=luc)[0] == 0
    sau_a = tep.read_bytes()
    assert MC.dat_che_do_khai("quet_pii_che_do", "chan", MC.CHE_DO_HOP_LE, loi, True, home=nha, bay_gio=luc)[0] == 0
    bak = sorted(nha.glob(".ebm-obsidian-vault.json.bak-*"))
    assert len(bak) == 2, [b.name for b in bak]
    noi_dung = {b.read_bytes() for b in bak}
    assert noi_dung == {goc, sau_a}, "bản sao lưu trước lệnh ĐẦU phải còn"
    ten = {b.name: b.read_bytes() for b in bak}
    assert any("may_chu_che_do" in t and v == goc for t, v in ten.items()), "tên sao lưu nói lệnh nào sinh ra nó (truy vết)"
    # cùng khoá, cùng giây (chạy lại) ⇒ hậu tố -2, không đè
    assert MC.dat_che_do_khai("quet_pii_che_do", "bao", MC.CHE_DO_HOP_LE, loi, True, home=nha, bay_gio=luc)[0] == 0
    assert len(list(nha.glob(".ebm-obsidian-vault.json.bak-*"))) == 3
