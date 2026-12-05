# -*- coding: utf-8 -*-
"""Hòm việc: «bước tiếp» của C1a lấy từ phép đo thứ tự khâu `buoc_dang_mo`, không suy từ số chữ ký (03/12/2026).

Sự cố: bảng 03/12 19:51 đặt ở ưu tiên 1 dòng 👤 «C1a: 0/6 cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật» trong
khi khâu cần hoàn thiện của C1a là G0, đang MỞ CÓ KIỂM SOÁT bởi CAPA-20261203-01. Kiểm HÀNH VI của hàm thuần
`viec_cong_cung_c1a`, của bộ đo `khau_can_hoan_thien` (chạy một `buoc_dang_mo.py` giả trong thư mục tạm — repo gốc chạy CI
không kèm repo y khoa) và dòng thi hành nối hai hàm. Ngoại tuyến, không đọc dữ liệu thật.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import tu_de_xuat_viec as T  # noqa: E402

DONG_NGUOI = "C1a: 0/6 cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật"


# ─────────────────────────────────────────────────────────── hàm thuần
def test_khau_truoc_g2_dang_mo_boi_capa_thi_cho_toi_luot():
    uu, nhan, mo_ta, lenh = T.viec_cong_cung_c1a("6", ("G0", "CAPA-20261203-01"))
    assert (uu, nhan) == (3, "🤖")
    assert "⏳" in mo_ta and "chưa tới lượt" in mo_ta and "khâu cần hoàn thiện là G0" in mo_ta
    assert "MỞ CÓ KIỂM SOÁT bởi CAPA-20261203-01" in mo_ta and "bước tiếp là" not in mo_ta
    assert lenh == f"cd medical-ebm-automation && python3 tools/buoc_dang_mo.py --study {T.C1A}"


def test_khau_truoc_g2_khong_do_capa_van_cho_toi_luot():
    uu, nhan, mo_ta, _ = T.viec_cong_cung_c1a("6", ("G1", None))
    assert (uu, nhan) == (3, "🤖") and "khâu cần hoàn thiện là G1;" in mo_ta and "CAPA" not in mo_ta


@pytest.mark.parametrize("khau", [("G2", None), ("G4", None), ("G10", "CAPA-X"), None])
def test_g2_da_toi_luot_hoac_khong_do_duoc_thi_giu_viec_bac_si(khau):
    """G2 là khâu cần hoàn thiện (hay sau G2), hoặc không đo được ⇒ dòng 👤 cũ, nguyên chữ (bộ phân loại NTD khớp TQ-02)."""
    uu, nhan, mo_ta, lenh = T.viec_cong_cung_c1a("6", khau)
    assert (uu, nhan, mo_ta) == (1, "👤", DONG_NGUOI)
    assert f"exports/{T.C1A}/HO-SO-NOP-IRB-G2_2026-10-03/00_PHIEU-KIEM-TRUOC-KHI-NOP.md" in lenh
    assert f"trach-nhiem --study {T.C1A} --gate G2" in lenh


# ─────────────────────────────────────────────────────────── bộ đo (công cụ giả)
def _mea(tmp_path: Path, than: str) -> Path:
    goc = tmp_path / "mea"
    (goc / "tools").mkdir(parents=True)
    (goc / "tools" / "buoc_dang_mo.py").write_text(than, encoding="utf-8", newline="\n")
    return goc


def _tool(kq, ma_thoat: int = 1) -> str:
    return (f"import json, sys\nprint(json.dumps({kq!r}, ensure_ascii=False))\nsys.exit({ma_thoat})\n")


def _kq(khau, cong=None, schema="buoc_dang_mo/v1"):
    return {"schema": schema, "study": "x", "khau_dang_mo": khau, "khau_can_hoan_thien": khau, "cong": cong or []}


@pytest.fixture(autouse=True)
def _sach():
    T._GIAC_QUAN_CHET.clear()
    yield
    T._GIAC_QUAN_CHET.clear()


def test_doc_khau_va_ma_capa_cua_dung_khau(tmp_path):
    cong = [{"gate": "G0", "mo_boi_capa": "CAPA-20261203-01"}, {"gate": "G1", "mo_boi_capa": "CAPA-KHAC"}]
    assert T.khau_can_hoan_thien(_mea(tmp_path, _tool(_kq("G0", cong))), "c1a") == ("G0", "CAPA-20261203-01")
    assert T._GIAC_QUAN_CHET == []


def test_khau_khong_mo_boi_capa(tmp_path):
    cong = [{"gate": "G0", "mo_boi_capa": "CAPA-X"}, {"gate": "G2"}]
    assert T.khau_can_hoan_thien(_mea(tmp_path, _tool(_kq("G2", cong), ma_thoat=0)), "c1a") == ("G2", None)


@pytest.mark.parametrize("than", [
    _tool(_kq("G0"), ma_thoat=3),                     # mã 3 = lỗi công cụ, dù có in JSON
    "print('không phải json')\n",
    _tool(_kq("G0", schema="khac/v1")),
    _tool(_kq(None), ma_thoat=0),                     # không còn khâu cần hoàn thiện ⇒ không suy «bước tiếp»
    _tool(_kq("G0; rm -rf")),
    _tool(["G0"]),
])
def test_khong_doc_duoc_la_giac_quan_chet_khong_phai_khau(tmp_path, than):
    assert T.khau_can_hoan_thien(_mea(tmp_path, than), "c1a") is None
    assert len(T._GIAC_QUAN_CHET) == 1 and "khâu đang mở c1a" in T._GIAC_QUAN_CHET[0]


def test_cong_cu_vang_la_giac_quan_chet(tmp_path):
    assert T.khau_can_hoan_thien(tmp_path / "khong-co", "c1a") is None
    assert len(T._GIAC_QUAN_CHET) == 1 and "buoc_dang_mo.py" in T._GIAC_QUAN_CHET[0]


def test_chay_dung_lenh_json_chi_doc(tmp_path):
    """Đối số thật: `--study <mã> --json` — công cụ giả ghi argv nó nhận được ra tệp cạnh nó."""
    than = ("import json, sys\nfrom pathlib import Path\n"
            "Path(__file__).with_name('argv.json').write_text(json.dumps(sys.argv[1:]))\n"
            "print(json.dumps({'schema': 'buoc_dang_mo/v1', 'khau_can_hoan_thien': 'G1'}))\n")
    goc = _mea(tmp_path, than)
    assert T.khau_can_hoan_thien(goc, "ma-de-tai") == ("G1", None)
    assert json.loads((goc / "tools" / "argv.json").read_text()) == ["--study", "ma-de-tai", "--json"]


# ─────────────────────────────────────────────────────────── dòng thi hành
def test_dong_thi_hanh_noi_phep_do_khau():
    """Giác quan không ai gọi thì với hòm việc nó không tồn tại (luật §6.4) — khớp DÒNG THI HÀNH, không khớp cả tệp."""
    dong = [x.strip() for x in (TOOLS / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines()]
    # 05/12/2026: khâu đo MỘT lần vào _khau_c1a (dùng chung với dòng G0 — test_hom_viec_tham_quyen_capa_20261205).
    assert ("_khau_c1a = khau_can_hoan_thien(_GOC_MEA, C1A) if (\"CHƯA được bác sĩ chốt\" in out or _so_cc) "
            "else None") in dong
    assert "de_xuat.append(viec_cong_cung_c1a(_so_cc, _khau_c1a))" in dong
    assert not any(x.startswith("de_xuat.append((1, \"👤\", f\"C1a: 0/{_so_cc}") for x in dong)
