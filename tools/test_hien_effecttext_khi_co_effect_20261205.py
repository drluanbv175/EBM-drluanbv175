#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt hồi quy (05/12/2026): mục có CẢ `effect` (ước lượng điểm) lẫn `effectText` phải hiện CẢ HAI.

VÌ SAO CÓ. Thí điểm T (PR #634) ghi hiệu số tuyệt đối (ARR/NNT) vào `effectText` của 5 RCT suy tim.
Cả 5 mục đã có `effect` (HR + CI). Lúc đó template Evidence Workbench, template Dark Analyst và bản
đọc chỉ in `effectText` khi mục KHÔNG có `effect`, hoặc khi `effect` không có `hr`. Kết quả là NNT
nằm trong DATA nhưng bác sĩ không thấy ở danh sách, ở khung chi tiết hay ở bản đọc. Bản Word không
dính lỗi vì đã ưu tiên `effectText`.

Canh ba bộ hiển thị, chạy mã thật:
  • template EW và DA: chạy engine JS thật trên DOM giả (máy không có node ⇒ SKIP CÓ LÝ DO —
    chưa kiểm được ≠ ĐẠT);
  • bản đọc: `build_page` của `tools/build_ban_doc_chung_cu.py`.
Mỗi bộ có bốn ca: có cả hai · chỉ effect · chỉ effectText · effect không có hr kèm effectText. Có thêm
ca chữ độc (XSS) phải được escape.

Kiểm đột biến không sửa tệp thật: trỏ EW_TEMPLATE_UNDER_TEST / DA_TEMPLATE_UNDER_TEST /
BAN_DOC_UNDER_TEST tới bản đã gây đột biến trong thư mục tạm.

Fixture offline, dữ liệu giả, không PII.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
THU_MUC_TPL = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "templates"
EW = THU_MUC_TPL / "web-dashboard-evidence-workbench.html"
DA = THU_MUC_TPL / "web-dashboard-dark-analyst.html"
BAN_DOC = REPO / "tools" / "build_ban_doc_chung_cu.py"
NODE = shutil.which("node")

CHU = "HR 0,80 (0,73–0,87). Tuyệt đối: ARR 4,7 điểm %; NNT 22 (27 tháng)"
# Chuẩn trình bày toàn hệ (06/12/2026, `trinh_bay_chuan.py`): CHỮ HOA nhấn mạnh hiện thành chữ thường in đậm; viết tắt giữ nguyên.
CHI_CHU_CHUAN = "Khuyến cáo <strong>không</strong> dùng thường quy"
# Khung chi tiết: mỗi câu nội dung một dòng (TBC.html_doan — nhiều đoạn ⇒ danh sách), đủ chữ, không cắt.
EFFTEXT_CHUAN = (r'<div class="efftext"><ul class="tm-y"><li>HR 0,80 \(0,73–0,87\)\.</li>'
                 r'<li>Tuyệt đối: ARR 4,7 điểm %; NNT 22 \(27 tháng\)</li></ul></div>')
DOC = "<img src=x onerror=alert(1)> NNT 9"

_DOM_GIA = r"""
const __els=new Map();
function __el(id){if(!__els.has(id))__els.set(id,{id,innerHTML:'',textContent:'',value:'',style:{},dataset:{},
  classList:{add(){},remove(){},toggle(){},contains(){return false}},addEventListener(){},click(){},focus(){}});
  return __els.get(id);}
globalThis.document={getElementById:__el,querySelector:s=>__el('qs:'+s),querySelectorAll:()=>[],
  createElement:t=>__el('ce:'+t),addEventListener(){},title:''};
globalThis.window=globalThis;
"""


def _muc(id_, *, effect=None, effect_text=None):
    it = {"id": id_, "title": "Mục " + id_, "source": "Nguồn giả", "design": "RCT", "gradeLevel": "moderate",
          "decision": "apply", "groups": [], "pico": {}}
    if effect is not None:
        it["effect"] = effect
    if effect_text is not None:
        it["effectText"] = effect_text
    return it


HR = {"measure": "HR", "hr": 0.80, "lo": 0.73, "hi": 0.87, "ci": "0,73–0,87", "favors": True}
CAC_MUC = [
    _muc("CA-HAI", effect=HR, effect_text=CHU),                      # lỗi cũ: chữ bị giấu
    _muc("CHI-EFFECT", effect=HR),                                  # không có chữ ⇒ không thêm gì
    _muc("CHI-CHU", effect_text="Khuyến cáo KHÔNG dùng thường quy"),  # đường cũ: chữ thay ô số
    _muc("KHONG-HR", effect={"measure": "Tỷ lệ đáp ứng"}, effect_text="Đáp ứng 61% so với 38%"),
    _muc("XSS", effect=HR, effect_text=DOC),
]
DU_LIEU = {
    "meta": {"eyebrow": "Fixture", "question": "Fixture effectText", "updated": "2026-12-05",
             "pico": {"P": "p", "I": "i", "C": "c", "O": "o"}},
    "etd": None,
    "summary": {"conclusion": "Fixture offline, không phải khuyến cáo.", "doNow": ["Chỉ để kiểm thử"],
                "dontDo": ["Không áp dụng cho người bệnh"], "redFlags": ["Không có"]},
    "items": CAC_MUC,
}


def _script(duong: Path) -> str:
    html = duong.read_text(encoding="utf-8")
    than = html[html.index("<body>"):]
    scripts = re.findall(r"<script>(.*?)</script>", than, re.S)
    assert len(scripts) == 1, "template phải có đúng một khối <script> engine (sau <body>)"
    s = scripts[0]
    dau, moc = s.index("const DATA = {"), s.index("HẾT KHỐI DATA")
    return s[:dau] + "const DATA = " + json.dumps(DU_LIEU, ensure_ascii=False) + ";\n" + s[s.rfind("/*", 0, moc):]


def _chay(duong: Path, khai_thac: str) -> dict:
    if not NODE:
        pytest.skip("không có node trong PATH — CHƯA KIỂM ĐƯỢC hành vi JS của template (không phải ĐẠT)")
    kq = subprocess.run([NODE, "-"], input=_DOM_GIA + _script(duong) + khai_thac, capture_output=True,
                        text=True, encoding="utf-8", timeout=120)
    assert kq.returncode == 0, f"engine template lỗi khi chạy:\n{kq.stderr[-3000:]}"
    return json.loads(kq.stdout.strip().splitlines()[-1])


_KHAI_EW = r"""
;(()=>{
  const out={bang:{},chiTiet:{}};
  for(const it of DATA.items){
    out.bang[it.id]=tableView([it]);
    state.selected=it.id; renderDetail(); out.chiTiet[it.id]=document.getElementById('detail').innerHTML;
  }
  console.log(JSON.stringify(out));
})();
"""

_KHAI_DA = r"""
;(()=>{
  const out={o:{},mo:{}};
  for(const it of DATA.items){
    out.o[it.id]=effCell(it);
    state.open=it.id; render(); out.mo[it.id]=document.getElementById('rows').innerHTML;
  }
  console.log(JSON.stringify(out));
})();
"""


@pytest.fixture(scope="module")
def ew():
    return _chay(Path(os.environ.get("EW_TEMPLATE_UNDER_TEST") or EW), _KHAI_EW)


@pytest.fixture(scope="module")
def da():
    return _chay(Path(os.environ.get("DA_TEMPLATE_UNDER_TEST") or DA), _KHAI_DA)


def _so_lan(html: str, chu: str) -> int:
    return html.count(chu)


# ───────────── Evidence Workbench ─────────────

def test_ew_danh_sach_hien_ca_hr_lan_chu(ew):
    o = ew["bang"]["CA-HAI"]
    assert "0.80" in o, "danh sách phải giữ ước lượng điểm"
    assert 'class="efftx"' in o and "NNT 22 (27 tháng)" in o, "danh sách phải hiện effectText khi đã có effect"


def test_ew_danh_sach_khong_them_gi_khi_khong_co_chu(ew):
    assert "efftx" not in ew["bang"]["CHI-EFFECT"]


def test_ew_danh_sach_duong_cu_chi_chu_giu_nguyen(ew):
    o = ew["bang"]["CHI-CHU"]
    assert CHI_CHU_CHUAN in o and "efftx" not in o


def test_ew_danh_sach_effect_khong_hr_van_hien_chu(ew):
    assert "Đáp ứng 61% so với 38%" in ew["bang"]["KHONG-HR"]


def test_ew_chi_tiet_hien_doan_chu_day_du(ew):
    o = ew["chiTiet"]["CA-HAI"]
    assert "0.80" in o, "khung chi tiết phải giữ ô HR"
    assert re.search(EFFTEXT_CHUAN, o), "khung chi tiết phải in đủ effectText"


def test_ew_chi_tiet_khong_lap_chu_khi_khong_hr(ew):
    o = ew["chiTiet"]["KHONG-HR"]
    assert _so_lan(o, "Đáp ứng 61% so với 38%") == 1, "ô số đã in chữ thì không in lần hai"
    assert "efftext" not in o


def test_ew_chi_tiet_khong_them_gi_khi_khong_co_chu(ew):
    assert "efftext" not in ew["chiTiet"]["CHI-EFFECT"]


def test_ew_chu_doc_duoc_escape(ew):
    for o in (ew["bang"]["XSS"], ew["chiTiet"]["XSS"]):
        assert "<img src=x" not in o and "&lt;img src=x" in o


# ───────────── Dark Analyst ─────────────

def test_da_o_hieu_so_hien_ca_hr_lan_chu(da):
    o = da["o"]["CA-HAI"]
    assert "0.80" in o and 'class="efftx"' in o and "NNT 22 (27 tháng)" in o


def test_da_o_hieu_so_khong_them_gi_khi_khong_co_chu(da):
    assert "efftx" not in da["o"]["CHI-EFFECT"]


def test_da_o_hieu_so_duong_cu_giu_nguyen(da):
    assert CHI_CHU_CHUAN in da["o"]["CHI-CHU"]
    assert "Đáp ứng 61% so với 38%" in da["o"]["KHONG-HR"]


def test_da_chi_tiet_hien_doan_chu_day_du(da):
    o = da["mo"]["CA-HAI"]
    assert re.search(EFFTEXT_CHUAN, o), "khung mở rộng phải in đủ effectText"


def test_da_chi_tiet_khong_them_khi_khong_hr_hoac_khong_chu(da):
    assert "efftext" not in da["mo"]["CHI-EFFECT"]
    assert "efftext" not in da["mo"]["KHONG-HR"], "ô «Hiệu số (nguồn)» đã in chữ thì không in lần hai"


def test_da_chu_doc_duoc_escape(da):
    for o in (da["o"]["XSS"], da["mo"]["XSS"]):
        assert "<img src=x" not in o and "&lt;img src=x" in o


# ───────────── Bản đọc ─────────────

@pytest.fixture(scope="module")
def bd():
    duong = Path(os.environ.get("BAN_DOC_UNDER_TEST") or BAN_DOC)
    spec = importlib.util.spec_from_file_location("ban_doc_effecttext", duong)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _dong(trang: str, ten: str) -> str:
    """Khối `<div class="trial …">` của một mục, tìm theo tiêu đề."""
    i = trang.index(ten)
    dau = trang.rindex('<div class="trial', 0, i)
    return trang[dau:trang.index('<div class="tagcell">', i)]


@pytest.fixture(scope="module")
def trang(bd):
    muc = [
        _muc("B-TYSO", effect=HR, effect_text=CHU),
        _muc("B-CHENH", effect={"measure": "MD điểm đau", "hr": -1.2, "lo": -1.9, "hi": -0.5, "scale": "difference"},
             effect_text="MD −1,2 điểm; NNT 6 cho giảm ≥ 30%"),
        _muc("B-KHONGCHU", effect=HR),
        _muc("B-CHICHU", effect_text="Khuyến cáo dựa trên đồng thuận"),
        _muc("B-XSS", effect=HR, effect_text=DOC),
    ]
    du = {"meta": {"question": "Fixture bản đọc effectText", "updated": "2026-12-05"},
          "summary": DU_LIEU["summary"], "items": muc}
    return bd.build_page(du, "fixture-effecttext.html")


def test_ban_doc_ty_so_co_bieu_do_van_hien_chu(trang):
    d = _dong(trang, "Mục B-TYSO")
    assert 'class="dot"' in d, "hàng tỷ số phải vẽ biểu đồ"
    assert re.search(r'<small class="efftx">[^<]*NNT 22 \(27 tháng\)</small>', d)


def test_ban_doc_chenh_lech_co_bieu_do_van_hien_chu(trang):
    d = _dong(trang, "Mục B-CHENH")
    assert 'class="dot"' in d and "NNT 6 cho giảm ≥ 30%" in d


def test_ban_doc_khong_them_gi_khi_khong_co_chu(trang):
    assert "efftx" not in _dong(trang, "Mục B-KHONGCHU")


def test_ban_doc_duong_cu_chi_chu_giu_nguyen(trang):
    # Mục không có hiệu số định lượng KHÔNG vào hàng biểu đồ: bố cục cũ đặt nó ở danh sách
    # «noeffs» (tên + nguồn). Bản vá không được kéo mục này vào hàng biểu đồ hay gắn dòng efftx.
    assert "<li><b>Mục B-CHICHU</b>" in trang
    assert not re.search(r'<div class="trial[^"]*">\s*<div class="name">Mục B-CHICHU', trang)
    assert trang.count('class="efftx"') == 3, "chỉ ba hàng có biểu đồ VÀ có chữ mới mang dòng efftx"


def test_ban_doc_chu_doc_duoc_escape(trang):
    d = _dong(trang, "Mục B-XSS")
    assert "<img src=x" not in d and "&lt;img src=x" in d


def test_ban_doc_chu_rong_khong_sinh_the(bd):
    assert bd.dong_chu_hieu_so({"effectText": "   "}) == ""
    assert bd.dong_chu_hieu_so({"effectText": None}) == ""
    assert bd.dong_chu_hieu_so({}) == ""
