#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt hồi quy (23/12/2026): bảng chứng cứ không tràn ngang và ô kết quả đọc được.

VÌ SAO CÓ. Đợt 22–23/12 lấp ô kết quả cho hàng nghìn mục bằng câu đầy đủ. Mẫu Evidence Workbench cấm xuống dòng ở mọi cột trừ cột 1,
nên cột «Hiệu số (nguồn)» kéo thành một dòng rộng tới 17.886 px; đo 23/12: 176/176 bảng hiện hành tràn. Cổng liêm chính vẫn xanh vì chỉ
kiểm DATA, không nhìn giao diện. Bốn lỗi trình bày khác lộ ra cùng lúc: gạch đầu dòng dùng flex làm mỗi cụm in đậm thành một cột; ô số
không ghi tên chỉ số; ô «Nguồn mới nhất» xếp theo chữ cái («KDIGO 2024» đứng trên «2026»); nhãn «95% CI» đặt trước câu chữ.

Hai tầng: engine JS thật trên DOM giả (node) và bố cục thật bằng Chrome headless. Thiếu node hoặc Chrome ⇒ SKIP có lý do (chưa kiểm được,
không phải ĐẠT). Kiểm đột biến: trỏ EW_TEMPLATE_UNDER_TEST / DA_TEMPLATE_UNDER_TEST tới bản đã gây đột biến.

Fixture offline, dữ liệu giả, không PII.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "sync" / "skills"
TPL = "templates/web-dashboard-{}.html"
EW = Path(os.environ.get("EW_TEMPLATE_UNDER_TEST") or SKILL / "cap-nhat-chung-cu-y-khoa" / TPL.format("evidence-workbench"))
DA = Path(os.environ.get("DA_TEMPLATE_UNDER_TEST") or SKILL / "cap-nhat-chung-cu-y-khoa" / TPL.format("dark-analyst"))
NODE = shutil.which("node")
CHROME = next((p for p in (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome"), shutil.which("chromium"),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
) if p and Path(p).exists()), None)

CAU_DAI = ("Hướng dẫn 2026 khuyên dùng cả bốn nhóm thuốc nền cho người có phân suất tống máu giảm, bắt đầu cùng lúc ở liều thấp rồi tăng "
           "liều mỗi một đến hai tuần khi huyết áp và kali cho phép. ") * 6
CI_CHU = "nhóm can thiệp giảm nhiều hơn ở cả ba thời điểm đo, chênh lệch lớn nhất ở tuần 12 và vẫn còn ở tuần 52"
CHUOI_LIEN = "https://example.org/" + "a" * 180


def _muc(id_, **kw):
    return {"id": id_, "title": "Mục " + id_, "source": "Nguồn giả", "design": "Guideline", "gradeLevel": "na",
            "decision": "consider", "groups": [], "pico": {}, "dateVersion": "2024", **kw}


MUC = [
    _muc("CHU-DAI", effectText=CAU_DAI, rob="Chưa chấm RoB 2 vì bài chỉ có tóm tắt, cần đọc toàn văn trước khi kết luận nguy cơ sai lệch"),
    _muc("CO-SO", effect={"measure": "HR tử vong chung", "hr": 0.8, "lo": 0.73, "hi": 0.87, "ci": "0,73–0,87", "favors": True},
         effectText="Tử vong 21,8% so với 26,5%.", dateVersion="2026-08"),
    _muc("CI-LA-CHU", effect={"measure": "Chênh điểm đau", "hr": -1.2, "ci": CI_CHU, "favors": True, "scale": "difference"},
         dateVersion="KDIGO 2024-04"),
    # Nhãn thiết kế dài nhất của mẫu: nhãn không xuống dòng thì đè sang cột bên cạnh.
    _muc("NHAN-DAI", design="Tiêu chuẩn phân loại", gradeLevel="vlow", decision="notyet"),
    _muc("CHUOI-LIEN", title="Liên kết " + CHUOI_LIEN, effectText=CHUOI_LIEN, dateVersion="dự kiến 2029"),
    # Cột truy nguyên ở tab «Chuẩn & chất lượng»: PMID kèm DOI dài hơn cột 118–126 px (đo 23/12: 181/181 dòng của ba bản mới tràn).
    _muc("DINH-DANH", pmid="12345678", doi="10.9999/S0000-0000(26)00000-0.fixture-dai", references=["Fixture."]),
]
DU_LIEU = {
    "meta": {"eyebrow": "Fixture", "question": "Fixture bố cục bảng", "updated": "2026-12-23",
             "pico": {"P": "p", "I": "i", "C": "c", "O": "o"}},
    "etd": None,
    "standards": {"questionFrame": "Fixture", "searchSources": ["Fixture"], "currency": "2026-12-23"},
    "summary": {"conclusion": "Fixture offline, không phải khuyến cáo.", "doNow": ["Chẩn đoán khi có ĐIỆN TÂM ĐỒ do bác sĩ đọc"],
                "dontDo": ["KHÔNG áp dụng cho người bệnh"], "redFlags": ["Không có"]},
    "items": MUC,
}


def _thay_data(s: str) -> str:
    dau, moc = s.index("const DATA = {"), s.index("HẾT KHỐI DATA")
    return s[:dau] + "const DATA = " + json.dumps(DU_LIEU, ensure_ascii=False) + ";\n" + s[s.rfind("/*", 0, moc):]


_DOM_GIA = r"""
const __els=new Map();
function __el(id){if(!__els.has(id))__els.set(id,{id,innerHTML:'',textContent:'',value:'',style:{},dataset:{},
  classList:{add(){},remove(){},toggle(){},contains(){return false}},addEventListener(){},click(){},focus(){}});
  return __els.get(id);}
globalThis.document={getElementById:__el,querySelector:s=>__el('qs:'+s),querySelectorAll:()=>[],
  createElement:t=>__el('ce:'+t),addEventListener(){},title:''};
globalThis.window=globalThis;
"""


def _node(duong: Path, khai: str) -> dict:
    if not NODE:
        pytest.skip("không có node trong PATH — CHƯA KIỂM ĐƯỢC engine của mẫu")
    trang = duong.read_text(encoding="utf-8")
    than = re.findall(r"<script>(.*?)</script>", trang[trang.index("<body>"):], re.S)
    assert len(than) == 1
    kq = subprocess.run([NODE, "-"], input=_DOM_GIA + _thay_data(than[0]) + khai, capture_output=True, text=True,
                        encoding="utf-8", timeout=120)
    assert kq.returncode == 0, kq.stderr[-3000:]
    return json.loads(kq.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def ew():
    return _node(EW, r"""
;(()=>{const o={hang:{},ct:{}};
  for(const it of DATA.items){o.hang[it.id]=tableView([it]);state.selected=it.id;renderDetail();o.ct[it.id]=document.getElementById('detail').innerHTML;}
  o.nam=namMoiNhat(DATA.items);o.kpi=(renderKPIs(),[...__els.values()].map(e=>e.innerHTML).join(''));console.log(JSON.stringify(o));})();
""")


@pytest.fixture(scope="module")
def da():
    return _node(DA, r"""
;(()=>{const o={o:{},ct:{}};
  for(const it of DATA.items){o.o[it.id]=effCell(it);state.open=it.id;render();o.ct[it.id]=document.getElementById('rows').innerHTML;}
  o.nam=namMoiNhat(DATA.items);console.log(JSON.stringify(o));})();
""")


def test_hai_ban_sao_trong_git_trung_byte():
    for ten in ("evidence-workbench", "dark-analyst"):
        a, b = (SKILL / s / TPL.format(ten) for s in ("cap-nhat-chung-cu-y-khoa", "dark-analyst"))
        assert a.read_bytes() == b.read_bytes(), f"mẫu {ten}: hai bản sao trong sync/skills lệch nhau"


# ───────────── Nội dung ô ─────────────

def test_cau_ket_qua_dai_nam_trong_o_cat_dong_va_con_du_chu_o_tooltip(ew, da):
    for o in (ew["hang"]["CHU-DAI"], da["o"]["CHU-DAI"]):
        assert '<div class="effcell">' in o and 'class="effchu" title="' in o
        assert re.search(r'title="[^"]*tuần khi huyết áp và kali cho phép\."', o), "tooltip phải giữ đủ chữ"


def test_o_so_ghi_ten_chi_so(ew, da):
    for o in (ew["hang"]["CO-SO"], da["o"]["CO-SO"]):
        assert '<span class="eml" title="HR tử vong chung">HR</span>' in o and "0.80" in o
    for o in (ew["hang"]["CI-LA-CHU"], da["o"]["CI-LA-CHU"]):
        assert ">Chênh điểm đau</span>" in o, "không có chữ viết tắt chuẩn ⇒ in nguyên tên"


def test_nam_moi_nhat_doc_theo_so_khong_theo_chu_cai(ew, da):
    assert ew["nam"] == da["nam"] == "2026", "2029 là năm dự kiến; «KDIGO 2024-04» không được đứng trên 2026"
    o = ew["kpi"].split("Nguồn mới nhất")[1][:200]
    assert ">2026<" in o and "2029" not in o, "ô «Nguồn mới nhất» phải dùng chính phép đọc năm này"


def test_khung_chi_tiet_khong_nhet_cau_vao_o_so(ew, da):
    o = ew["ct"]["CHU-DAI"]
    assert '<div class="stat rong">' in o and '<div class="effdoan">' in o and "Forest</div>" not in o
    assert '<div class="n"' not in o.split("effdoan")[0].split('class="stats"')[1]
    assert '<div class="effdoan">' in da["ct"]["CHU-DAI"]
    assert '<div class="n" style="color:var(--g-high)">0.80</div>' in ew["ct"]["CO-SO"]


def test_nhan_95_ci_chi_dung_truoc_khoang_so(ew):
    assert "95% CI 0,73–0,87" in ew["ct"]["CO-SO"]
    assert CI_CHU in ew["ct"]["CI-LA-CHU"] and "95% CI nhóm" not in ew["ct"]["CI-LA-CHU"]


def test_cot_khong_co_du_lieu_thi_an(ew):
    assert 'class="bangcc khong-forest"' in ew["hang"]["CHU-DAI"]
    assert 'class="bangcc khong-rob"' in ew["hang"]["CO-SO"]


# ───────────── Bố cục thật ─────────────

_DO = r"""<script>window.addEventListener('load',()=>setTimeout(()=>{const o={};
const khung=document.querySelector('.center-scroll')||document.querySelector('.main');
const do1=n=>{const t=khung.querySelector('table');o[n]=Math.max(khung.scrollWidth,t.getBoundingClientRect().width)-khung.clientWidth;};
do1('dong');if(typeof toggle==='function'&&typeof select!=='function'){toggle('CHU-DAI');do1('mo');}
o.nhan=Math.max(0,...[...khung.querySelectorAll('td .badge,td .dec,td .grade')].map(e=>{const a=e.getBoundingClientRect(),b=e.closest('td').getBoundingClientRect();return a.width&&b.width?Math.round(a.right-b.right):0;}));
o.cotTen=Math.round((khung.querySelector('.ttl')||khung).getBoundingClientRect().width);
if(typeof select==='function'){select('CHU-DAI');do1('mo');select('CHUOI-LIEN');const d=document.querySelector('.detail');o.chiTiet=d.scrollWidth-d.clientWidth;}
const li=[...document.querySelectorAll('.scard.do li,.qvc.do li')].find(x=>x.querySelector('strong'));o.li=li?getComputedStyle(li).display:'thieu';
if(typeof setTab==='function')setTab('quality');
const dong=[...document.querySelectorAll('.trace-row,.qtrace .row')];o.soDong=dong.length;
o.chuan=Math.max(khung.scrollWidth-khung.clientWidth,...dong.map(e=>e.scrollWidth-e.clientWidth));
const p=document.createElement('pre');p.id='DO';p.textContent=JSON.stringify(o);document.body.appendChild(p);},60))</script>"""


# Máy CI chạy Linux dùng phông thay thế rộng hơn phông của Mac: khuôn chỉ vừa với một phông là khuôn hỏng (PR 891 lượt CI đầu, tràn 210 px).
PHONG_RONG = "<style>*{font-family:Verdana,'DejaVu Sans',sans-serif !important;letter-spacing:.4px !important}</style>"


def _chrome(duong: Path, rong: int, thu_muc: Path, them: str = "") -> dict:
    if not CHROME:
        pytest.skip("máy không có Chrome — CHƯA ĐO ĐƯỢC bố cục thật")
    trang = _thay_data(duong.read_text(encoding="utf-8"))
    i = trang.rfind("</body>")
    tep = thu_muc / f"{duong.stem}-{rong}.html"
    tep.write_text(trang[:i] + them + _DO + trang[i:], encoding="utf-8")
    lenh = [CHROME, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={thu_muc / f'p{rong}'}",
            f"--window-size={rong},900", "--virtual-time-budget=3000", "--dump-dom", tep.as_uri()]
    try:
        kq = subprocess.run(lenh, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    except (OSError, subprocess.TimeoutExpired) as loi:
        pytest.skip(f"Chrome không chạy được ở máy này ({type(loi).__name__}) — CHƯA ĐO ĐƯỢC")
    m = re.search(r'<pre id="DO">(.*?)</pre>', kq.stdout or "", re.S)
    if not m:
        pytest.skip("Chrome không trả trang (máy chặn sandbox?) — CHƯA ĐO ĐƯỢC")
    return json.loads(html.unescape(m.group(1)))


CO_MAN = pytest.mark.parametrize("rong", [1600, 1440, 1200, 1000, 768])
HAI_PHONG = pytest.mark.parametrize("phong", ["", PHONG_RONG], ids=["phong-may", "phong-rong"])


@HAI_PHONG
@CO_MAN
def test_ew_bang_khong_tran_ngang(rong, phong, tmp_path):
    o = _chrome(EW, rong, tmp_path, phong)
    assert o["dong"] <= 2 and o["mo"] <= 2, f"{rong}px: bảng rộng hơn khung {o['dong']}/{o['mo']} px"
    assert o["nhan"] <= 0, f"{rong}px: nhãn đè sang cột bên {o['nhan']} px"
    assert o["chiTiet"] <= 2, f"{rong}px: khung chi tiết tràn {o['chiTiet']} px"
    assert o["li"] == "block" or o["li"] == "list-item", "gạch đầu dòng không được là flex: cụm in đậm sẽ tách cột"
    assert o["soDong"] == len(MUC) and o["chuan"] <= 2, f"{rong}px: tab «Chuẩn & chất lượng» tràn {o['chuan']} px ({o['soDong']} dòng)"


@HAI_PHONG
@CO_MAN
def test_da_bang_khong_tran_ngang(rong, phong, tmp_path):
    o = _chrome(DA, rong, tmp_path, phong)
    assert o["dong"] <= 2 and o["mo"] <= 2, f"{rong}px: bảng rộng hơn khung {o['dong']}/{o['mo']} px"
    assert o["nhan"] <= 0, f"{rong}px: nhãn đè sang cột bên {o['nhan']} px"
    assert o["cotTen"] >= 180, f"{rong}px: cột tên điểm chứng cứ chỉ còn {o['cotTen']} px"
    assert o["li"] in ("block", "list-item")
    assert o["soDong"] == len(MUC) and o["chuan"] <= 2, f"{rong}px: phần «Chuẩn & chất lượng» tràn {o['chuan']} px ({o['soDong']} dòng)"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
