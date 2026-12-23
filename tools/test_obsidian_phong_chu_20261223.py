"""Chốt: MỌI chữ trong vault Obsidian là Times New Roman — bác sĩ 23/12/2026: «Font chữ bị lỗi,định dạng là font Times New Roman cho tất cả».

Hành vi khoá ở đây (đo phông thật đã vẽ bằng Obsidian ngày 23/12/2026):
- ba biến phông của Obsidian (giao diện, chữ, chữ đều nét) mặc định là Times New Roman, kể cả vault chưa chọn phông trong Cài đặt;
- đồ thị viết cứng `ui-sans-serif` trong mã Obsidian ⇒ phông TÊN đó phải trỏ về Times New Roman, đủ thường/đậm/nghiêng;
- ký hiệu Times New Roman không có hình chữ mượn phông có chân, khoanh đúng khối ký hiệu, KHÔNG chạm biểu tượng màu hay chữ tiếng Việt;
- ba ô phông trong Cài đặt chỉ được điền khi còn trống, chỉ ở lần đầu; bác sĩ đổi hay tắt thì lượt sau không đổi lại;
- `khoi_tao` và nhánh `--ap-dung` đều gọi hàm (AST trên dòng thi hành).
"""
from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("xuat_obsidian_phong_chu", REPO / "tools" / "xuat_obsidian.py")
X = importlib.util.module_from_spec(_s)
sys.modules["xuat_obsidian_phong_chu"] = X
_s.loader.exec_module(X)
TEN, TNR = X.TEN_DOAN_CSS_PHONG, "Times New Roman"


def _ap(vault: Path) -> dict:
    return json.loads((vault / ".obsidian" / "appearance.json").read_text(encoding="utf-8"))


def _mat_chu(ten: str) -> list:
    return re.findall(r'@font-face \{ font-family: "%s";([^}]*)\}' % re.escape(ten), X.CSS_PHONG)


@pytest.mark.parametrize("bien", ["interface", "text", "monospace"])
def test_ba_bien_phong_cua_obsidian_deu_la_times(bien):
    than = re.search(r"\nbody \{([^}]*)\}", X.CSS_PHONG).group(1)
    assert '--font-%s-theme: "%s", "%s";' % (bien, TNR, X.PHONG_KY_HIEU) in than


@pytest.mark.parametrize("ten", ["ui-sans-serif", "ui-monospace"])
def test_phong_viet_cung_cua_do_thi_tro_ve_times_du_bon_kieu(ten):
    mat = _mat_chu(ten)
    kieu = {(re.search(r"font-weight: (\d+) (\d+)", m).groups(), re.search(r"font-style: (\w+)", m).group(1)): m for m in mat}
    assert set(kieu) == {((a, b), c) for a, b in (("100", "500"), ("600", "900")) for c in ("normal", "italic")}
    for ((nhe, _), nghieng), m in kieu.items():
        ho = TNR + (" Bold" if nhe == "600" else "") + (" Italic" if nghieng == "italic" else "")
        assert 'local("%s")' % ho in m, "%s %s phải là %s" % (nhe, nghieng, ho)
    assert "url(" not in X.CSS_PHONG, "chỉ dùng phông có sẵn trong máy, không tải qua mạng"


def _trong_dai(ch: str) -> bool:
    dai = [tuple(int(x, 16) for x in (d.split("-") * 2)[:2]) for d in X.DAI_KY_HIEU.replace("U+", "").split(", ")]
    return any(a <= ord(ch) <= b for a, b in dai)


def test_ky_hieu_muon_phong_khoanh_dung_khoi():
    m, = _mat_chu(X.PHONG_KY_HIEU)
    assert "unicode-range: %s;" % X.DAI_KY_HIEU in m and "ascent-override" in m, "phông toán có hàng rất cao, không ép thì dòng giãn ra"
    assert 'local("STIX Two Math")' in m and 'local("Cambria Math")' in m, "có đường cho cả Mac lẫn Windows"
    assert all(_trong_dai(c) for c in "⇒⇔₂₃⁹⊕⊝∅①⑨⟷★✓⚑")
    assert not any(_trong_dai(c) for c in "aĐệữ0–—…·⚠⚪🔴✅⚡📄🗺"), "chữ thường và biểu tượng màu không đi qua phông ký hiệu"


def test_lan_dau_dien_o_trong_giu_phong_bac_si_da_chon(tmp_path):
    (tmp_path / ".obsidian").mkdir()
    (tmp_path / ".obsidian" / "appearance.json").write_text(
        json.dumps({"textFontFamily": "Georgia", "monospaceFontFamily": "", "showRibbon": True}), encoding="utf-8")
    X.dam_bao_phong_chu(tmp_path)
    assert _ap(tmp_path) == {"textFontFamily": "Georgia", "monospaceFontFamily": TNR, "interfaceFontFamily": TNR, "showRibbon": True,
                             "enabledCssSnippets": [TEN]}
    assert (tmp_path / ".obsidian" / "snippets" / (TEN + ".css")).read_text(encoding="utf-8") == X.CSS_PHONG


def test_chay_lai_khong_cham_tep_va_ton_trong_viec_tat_hay_doi_phong(tmp_path):
    X.dam_bao_phong_chu(tmp_path)
    ap, css = tmp_path / ".obsidian" / "appearance.json", tmp_path / ".obsidian" / "snippets" / (TEN + ".css")
    moc = ap.stat().st_mtime_ns, css.stat().st_mtime_ns
    assert X.dam_bao_phong_chu(tmp_path) == [] and (ap.stat().st_mtime_ns, css.stat().st_mtime_ns) == moc
    ap.write_text(json.dumps({"enabledCssSnippets": []}), encoding="utf-8")
    css.write_text("/* sửa tay */", encoding="utf-8")
    assert X.dam_bao_phong_chu(tmp_path) == [".obsidian/snippets/%s.css" % TEN]
    assert _ap(tmp_path) == {"enabledCssSnippets": []} and css.read_text(encoding="utf-8") == X.CSS_PHONG


def test_khoi_tao_dat_phong_va_giu_doan_css_an_thuoc_tinh(tmp_path):
    X.khoi_tao(tmp_path / "v")
    ap = _ap(tmp_path / "v")
    assert ap["enabledCssSnippets"] == [X.TEN_DOAN_CSS_AN_THUOC_TINH, TEN] and all(ap[k] == TNR for k in X.KHOA_PHONG_CAI_DAT)


def test_nhanh_ap_dung_goi_ham_tren_dong_thi_hanh():
    cay = ast.parse((REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8"))
    chinh = next(n for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and n.name == "_chay_chinh")
    assert any(isinstance(n, ast.If) and isinstance(n.test, ast.Attribute) and n.test.attr == "ap_dung"
               and any(isinstance(c, ast.Call) and getattr(c.func, "id", None) == "dam_bao_phong_chu" for b in n.body for c in ast.walk(b))
               for n in ast.walk(chinh))
