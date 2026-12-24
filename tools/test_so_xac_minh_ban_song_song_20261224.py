"""Sổ xác minh ghi rõ cảnh báo đến từ BẢN ĐĂNG SONG SONG nào (24/12/2026). Ngoại tuyến, sổ trong bộ nhớ, không gọi mạng."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
_sp = importlib.util.spec_from_file_location("sxmn_ban_song_song", _TOOLS / "so_xac_minh_nguon.py")
S = importlib.util.module_from_spec(_sp)
sys.modules["sxmn_ban_song_song"] = S
_sp.loader.exec_module(S)

BSS = {"status": "expression_of_concern", "source": "ban_song_song",
       "ban_song_song": {"ket_luan": "co_tin_hieu", "pmid": "43186068", "journal": "Circulation", "trang_thai": "expression_of_concern"}}
THANG = {"status": "expression_of_concern", "source": "pubmed", "ban_song_song": {"ket_luan": "khong_thay"}}
BAY_GIO = "2026-12-24T08:00:00+00:00"


def _bg(**them):
    return {"loai": "pmid", "gia_tri": "43191139", "nguon_xac_minh": "pubmed", "tieu_de": "x", **them}


def test_ghi_ro_ban_song_song_va_cong_doc_duoc():
    bg = _bg()
    assert "43186068" in S._dat_quan_ngai(bg, BSS)
    assert bg["quan_ngai"] is True and bg["quan_ngai_qua"] == "43186068"
    cong = S._ban_ghi_cong("pmid:43191139", bg)
    assert cong["tinh_trang"] == "expression_of_concern" and "43186068" in cong["nguon"]


def test_thong_bao_gan_thang_vao_bai_thi_khong_nhac_ban_song_song():
    bg = _bg(quan_ngai_qua="43186068")
    assert S._dat_quan_ngai(bg, THANG) == "" and "quan_ngai_qua" not in bg
    assert S._ban_ghi_cong("pmid:43191139", bg)["nguon"] == "pubmed"


def test_kiem_qua_pmid_cua_doi_cung_ghi_ban_song_song(monkeypatch, capsys):
    monkeypatch.setattr(S, "kiem_rut_bai", lambda ds: {p: BSS for p in ds})
    muc = {"doi:10.1016/j.jacc.2026.10.060": {"loai": "doi", "gia_tri": "10.1016/j.jacc.2026.10.060"}}
    assert S.kiem_rut_doi_qua_pmid(muc, [("doi:10.1016/j.jacc.2026.10.060", "43191139")], BAY_GIO) == (1, 0)
    assert next(iter(muc.values()))["quan_ngai_qua"] == "43186068"
    assert "bản đăng song song PMID 43186068" in capsys.readouterr().out


def test_gop_so_khong_lam_mat_ban_song_song():
    """Tiến trình khác vừa ghi «quan ngại qua bản song song»; lượt «ok» của ta không được xoá cả cờ lẫn nguồn của cờ."""
    goc = _bg(ghi_chu_rut="ok")
    dia = _bg(ghi_chu_rut="expression_of_concern", quan_ngai=True, quan_ngai_qua="43186068", kiem_rut_luc=BAY_GIO)
    ra = S._gop_ban_ghi(goc, _bg(ghi_chu_rut="ok", kiem_rut_luc="2026-12-24T09:00:00+00:00"), dia)
    assert ra["quan_ngai"] is True and ra["quan_ngai_qua"] == "43186068" and ra["ghi_chu_rut"] == "expression_of_concern"
    # Ta vừa bỏ cờ cũ (qua bản khác) trong lúc tiến trình kia ghi cờ mới: cờ dính phải về đủ cả PMID bản mang thông báo.
    ra = S._gop_ban_ghi({**dia, "quan_ngai_qua": "1"}, _bg(ghi_chu_rut="ok"), dia)
    assert ra["quan_ngai"] is True and ra["quan_ngai_qua"] == "43186068"
