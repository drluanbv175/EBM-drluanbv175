"""Chốt: ẩn khung «Thuộc tính» của ghi chú DO HỆ SINH trong vault Obsidian (bác sĩ 06/12/2026: «Phần này không cần thiết phải hiện
như vậy» — ảnh khung Thuộc tính của hồ sơ suy tim).

Hành vi khoá ở đây:
- đoạn CSS `.obsidian/snippets/ebm-an-thuoc-tinh.css` nhắm ĐÚNG khoá frontmatter mà bộ ghi gắn cho ghi chú hệ sinh;
- lần đầu tạo ⇒ bật trong `appearance.json`, GIỮ mọi khoá khác; chạy lại không chạm tệp nào;
- bác sĩ tắt đoạn CSS ⇒ lượt sau KHÔNG bật lại; tệp CSS bị sửa ⇒ ghi lại đúng bản của hệ;
- `appearance.json` hỏng ⇒ không ghi đè;
- `khoi_tao` và nhánh `--ap-dung` đều gọi hàm (kiểm bằng AST trên DÒNG THI HÀNH, không khớp chuỗi cả tệp).
"""
from __future__ import annotations

import ast
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_an_thuoc_tinh", "xuat_obsidian.py")
TEN = X.TEN_DOAN_CSS_AN_THUOC_TINH


def _ap(vault: Path) -> dict:
    return json.loads((vault / ".obsidian" / "appearance.json").read_text(encoding="utf-8"))


def test_css_nham_dung_khoa_frontmatter_cua_ghi_chu_he_sinh():
    khoa = X.KHOA_GHI_CHU_HE_SINH
    assert '.metadata-property[data-property-key="%s"]' % khoa in X.CSS_AN_THUOC_TINH
    assert ".metadata-container:has(" in X.CSS_AN_THUOC_TINH
    # Live Preview có luật riêng của Obsidian thắng độ ưu tiên (đo 06/12/2026: không có !important thì khung vẫn hiện).
    assert "display: none !important" in X.CSS_AN_THUOC_TINH
    # Khoá phải đúng là khoá bộ ghi đặt vào frontmatter (đổi tên khoá mà quên CSS ⇒ khung thuộc tính hiện lại âm thầm).
    fm = X.khung_yaml({khoa: True, "loai": "chu-de"})
    assert "%s: true" % khoa in fm


def test_lan_dau_tao_css_va_bat_giu_khoa_khac(tmp_path):
    (tmp_path / ".obsidian").mkdir()
    (tmp_path / ".obsidian" / "appearance.json").write_text(
        json.dumps({"textFontFamily": "Times New Roman", "enabledCssSnippets": ["cua-bac-si"]}), encoding="utf-8")
    doi = X.dam_bao_an_thuoc_tinh(tmp_path)
    assert (tmp_path / ".obsidian" / "snippets" / (TEN + ".css")).read_text(encoding="utf-8") == X.CSS_AN_THUOC_TINH
    ap = _ap(tmp_path)
    assert ap["enabledCssSnippets"] == ["cua-bac-si", TEN]
    assert ap["textFontFamily"] == "Times New Roman"
    assert len(doi) == 2


def test_chua_co_appearance_thi_tao_moi(tmp_path):
    X.dam_bao_an_thuoc_tinh(tmp_path)
    assert _ap(tmp_path) == {"enabledCssSnippets": [TEN]}


def test_chay_lai_khong_cham_tep_nao(tmp_path):
    X.dam_bao_an_thuoc_tinh(tmp_path)
    css = tmp_path / ".obsidian" / "snippets" / (TEN + ".css")
    ap = tmp_path / ".obsidian" / "appearance.json"
    m1, m2 = css.stat().st_mtime_ns, ap.stat().st_mtime_ns
    assert X.dam_bao_an_thuoc_tinh(tmp_path) == []
    assert (css.stat().st_mtime_ns, ap.stat().st_mtime_ns) == (m1, m2)


def test_bac_si_tat_thi_khong_bat_lai(tmp_path):
    X.dam_bao_an_thuoc_tinh(tmp_path)
    ap = tmp_path / ".obsidian" / "appearance.json"
    ap.write_text(json.dumps({"enabledCssSnippets": []}), encoding="utf-8")
    assert X.dam_bao_an_thuoc_tinh(tmp_path) == []
    assert _ap(tmp_path)["enabledCssSnippets"] == []


def test_css_bi_sua_thi_ghi_lai_ban_cua_he_nhung_khong_bat_lai(tmp_path):
    X.dam_bao_an_thuoc_tinh(tmp_path)
    css = tmp_path / ".obsidian" / "snippets" / (TEN + ".css")
    css.write_text("/* sửa tay */", encoding="utf-8")
    (tmp_path / ".obsidian" / "appearance.json").write_text(json.dumps({"enabledCssSnippets": []}), encoding="utf-8")
    doi = X.dam_bao_an_thuoc_tinh(tmp_path)
    assert css.read_text(encoding="utf-8") == X.CSS_AN_THUOC_TINH
    assert _ap(tmp_path)["enabledCssSnippets"] == []
    assert doi == [".obsidian/snippets/%s.css" % TEN]


def test_appearance_hong_khong_ghi_de(tmp_path):
    (tmp_path / ".obsidian").mkdir()
    ap = tmp_path / ".obsidian" / "appearance.json"
    ap.write_text("{hỏng", encoding="utf-8")
    doi = X.dam_bao_an_thuoc_tinh(tmp_path)
    assert ap.read_text(encoding="utf-8") == "{hỏng"
    assert doi[-1].startswith("⚪")
    ap.write_text(json.dumps({"enabledCssSnippets": "khong-phai-danh-sach"}), encoding="utf-8")
    (tmp_path / ".obsidian" / "snippets" / (TEN + ".css")).unlink()
    X.dam_bao_an_thuoc_tinh(tmp_path)
    assert _ap(tmp_path)["enabledCssSnippets"] == "khong-phai-danh-sach"


def test_khoi_tao_goi_ham(tmp_path):
    X.khoi_tao(tmp_path / "v")
    assert (tmp_path / "v" / ".obsidian" / "snippets" / (TEN + ".css")).is_file()
    assert _ap(tmp_path / "v")["enabledCssSnippets"] == [TEN]


def _goi_trong(nut: ast.AST, ten: str) -> bool:
    return any(isinstance(n, ast.Call) and getattr(n.func, "id", None) == ten for n in ast.walk(nut))


def test_nhanh_ap_dung_goi_ham_tren_dong_thi_hanh():
    cay = ast.parse((REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8"))
    main = next(n for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and n.name == "_chay_chinh")
    nhanh = [n for n in ast.walk(main) if isinstance(n, ast.If) and isinstance(n.test, ast.Attribute)
             and n.test.attr == "ap_dung" and _goi_trong(ast.Module(body=n.body, type_ignores=[]), "dam_bao_an_thuoc_tinh")]
    assert nhanh, "nhánh `if a.ap_dung:` của _chay_chinh() phải gọi dam_bao_an_thuoc_tinh(vault)"
