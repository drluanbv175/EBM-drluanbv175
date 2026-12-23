# -*- coding: utf-8 -*-
"""Hòm việc: «bước tiếp» của C1a lấy từ phép đo thứ tự khâu `buoc_dang_mo`, không suy từ số chữ ký (03/12/2026).

Sự cố: bảng 03/12 19:51 đặt ở ưu tiên 1 dòng 👤 «C1a: 0/6 cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật» trong
khi khâu cần hoàn thiện của C1a là G0, đang MỞ CÓ KIỂM SOÁT bởi CAPA-20261203-01. Kiểm HÀNH VI của hàm thuần
`viec_cong_cung_c1a`, của bộ đo `khau_can_hoan_thien` (chạy một `buoc_dang_mo.py` giả trong thư mục tạm — repo gốc chạy CI
không kèm repo y khoa) và dòng thi hành nối hai hàm. Ngoại tuyến, không đọc dữ liệu thật.
"""
from __future__ import annotations

import io
import json
import sys
import zipfile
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
def test_g2_da_toi_luot_hoac_khong_do_duoc_thi_giu_viec_bac_si(khau, tmp_path):
    """G2 là khâu cần hoàn thiện (hay sau G2), hoặc không đo được ⇒ dòng 👤 cũ, nguyên chữ (bộ phân loại NTD khớp TQ-02)."""
    _goi(tmp_path, "20261222", b"de cuong v1", b"de cuong v1")
    uu, nhan, mo_ta, lenh = T.viec_cong_cung_c1a("6", khau, tmp_path)
    assert (uu, nhan, mo_ta) == (1, "👤", DONG_NGUOI)
    assert lenh.startswith(f"xem medical-ebm-automation/exports/{T.C1A}/ho_so_hdd/ban_nop_20261222/Quyen-2_day-du.pdf · ")
    assert f"trach-nhiem --study {T.C1A} --gate G2" in lenh and "⚠" not in lenh


# ─────────────────────────────────────────────────────────── gói nộp hiện hành (22/12/2026)
def _goi(mea: Path, ngay: str, trong_goi: bytes | None, hien_hanh: bytes | None, quyen_2: bool = True) -> Path:
    """Dựng một thư mục gói nộp giả + đề cương nộp hiện hành giả của C1a."""
    goc = mea / "exports" / T.C1A
    goi = goc / "ho_so_hdd" / f"ban_nop_{ngay}"
    (goi / "word").mkdir(parents=True)
    ten = f"DE_CUONG_NOP_HOI_DONG_{T.C1A}.docx"
    if quyen_2:
        (goi / "Quyen-2_day-du.pdf").write_bytes(b"%PDF")
    if trong_goi is not None:
        (goi / "word" / ten).write_bytes(trong_goi)
    if hien_hanh is not None:
        (goc / ten).write_bytes(hien_hanh)
    return goi


def test_goi_nop_lay_ban_moi_nhat_khong_lay_bo_co_ngay_co_dinh(tmp_path):
    cu = tmp_path / "exports" / T.C1A / "HO-SO-NOP-IRB-G2_2026-10-03"
    cu.mkdir(parents=True)
    (cu / "00_PHIEU-KIEM-TRUOC-KHI-NOP.md").write_text("bộ cũ", encoding="utf-8")
    assert T.goi_nop_irb(tmp_path, T.C1A) == (None, None)
    lenh = T.viec_cong_cung_c1a("6", None, tmp_path)[3]
    assert "chưa có gói nộp" in lenh and "HO-SO-NOP-IRB" not in lenh
    _goi(tmp_path, "20261222", b"a", b"a")
    _goi(tmp_path, "20261219", b"a", b"a")
    _goi(tmp_path, "20261231", b"a", b"a", quyen_2=False)  # thư mục dở (chưa có Quyển 2) không phải gói nộp
    assert T.goi_nop_irb(tmp_path, T.C1A) == (f"exports/{T.C1A}/ho_so_hdd/ban_nop_20261222/Quyen-2_day-du.pdf", None)


def test_goi_nop_khac_de_cuong_hien_hanh_thi_canh_bao(tmp_path):
    _goi(tmp_path, "20261222", b"ban cu", b"ban moi")
    lenh = T.viec_cong_cung_c1a("6", ("G2", None), tmp_path)[3]
    assert "⚠ đề cương trong gói KHÁC bản hiện hành" in lenh and "TRƯỚC khi nộp" in lenh


@pytest.mark.parametrize("trong_goi, hien_hanh", [(None, b"x"), (b"x", None)])
def test_goi_nop_thieu_tep_word_thi_noi_chua_doi_chieu_duoc(tmp_path, trong_goi, hien_hanh):
    _goi(tmp_path, "20261222", trong_goi, hien_hanh)
    assert "chưa đối chiếu được" in T.goi_nop_irb(tmp_path, T.C1A)[1]


def _docx(chu: str, gio: tuple[int, ...], tao: str, tieu_de: str = "Đề cương") -> bytes:
    """Tệp .docx tối giản: giờ nén `gio` và giờ tạo ở core.xml đổi theo lần dựng, chữ ở document.xml do phép thử đặt."""
    dem = io.BytesIO()
    with zipfile.ZipFile(dem, "w", zipfile.ZIP_DEFLATED) as z:
        for ten, than in (("word/document.xml", f"<w:t>{chu}</w:t>"),
                          ("docProps/core.xml", f"<dc:title>{tieu_de}</dc:title><dcterms:created xsi:type=\"dcterms:W3CDTF\">"
                                                f"{tao}</dcterms:created>")):
            z.writestr(zipfile.ZipInfo(ten, gio), than)
    return dem.getvalue()


def test_goi_nop_dung_lai_khac_gio_nhung_cung_noi_dung_thi_khong_canh_bao(tmp_path):
    """Đo 23/12/2026 trên C1a: hai tệp Word trùng từng thành phần, chỉ khác giờ nén ⇒ báo «KHÁC bản hiện hành» là oan."""
    a = _docx("cỡ mẫu", (2026, 12, 22, 9, 0, 0), "2026-12-22T09:00:00Z")
    b = _docx("cỡ mẫu", (2026, 12, 23, 5, 0, 0), "2026-12-23T05:00:00Z")
    assert a != b
    _goi(tmp_path, "20261222", a, b)
    assert T.goi_nop_irb(tmp_path, T.C1A)[1] is None


@pytest.mark.parametrize("khac", [{"chu": "cỡ mẫu 500"}, {"tieu_de": "Đề cương khác"}])
def test_goi_nop_khac_noi_dung_thi_van_canh_bao(tmp_path, khac):
    goc = {"chu": "cỡ mẫu", "gio": (2026, 12, 22, 9, 0, 0), "tao": "2026-12-22T09:00:00Z"}
    _goi(tmp_path, "20261222", _docx(**goc), _docx(**{**goc, **khac}))
    assert "KHÁC bản hiện hành" in T.goi_nop_irb(tmp_path, T.C1A)[1]


def test_chi_co_danh_muc_thi_tro_danh_muc_va_noi_chua_co_goi(tmp_path):
    hdd = tmp_path / "exports" / T.C1A / "ho_so_hdd"
    hdd.mkdir(parents=True)
    (hdd / f"DANH_MUC_HO_SO_HDD_{T.C1A}.md").write_text("x", encoding="utf-8")
    tep, canh = T.goi_nop_irb(tmp_path, T.C1A)
    assert tep.endswith(f"DANH_MUC_HO_SO_HDD_{T.C1A}.md") and "chưa có thư mục gói nộp" in canh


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
