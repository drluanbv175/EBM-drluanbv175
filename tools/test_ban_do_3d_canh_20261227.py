#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — cảnh 3D phải cho thấy MỘT vòng làm việc khép kín (bác sĩ: «Với sơ đồ 3D tôi chưa thấy được cách vận hành một cách
liền mạch hay quy trình làm việc khép kín») mà không rối (bác sĩ: «Điều phối tổng giải quyết tất cả vấn đề đưa thêm các bàn vào chỉ làm rối bản
đồ 3D») và vẫn thấy phản biện (bác sĩ: «Phản biện sao không còn»). Chạy chính trang đã dựng trong node với trình duyệt giả rồi tua nhanh: hồ sơ đi đủ sáu bước, chưa đạt thì quay về đúng nơi, khoá cổng này
thì cổng sau tự bắt đầu, chỉ điều phối tổng đi lại, cổng không gặp người có thẩm quyền."""
from __future__ import annotations

import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import phieu_ban_do as PB  # noqa: E402

_sp = importlib.util.spec_from_file_location("_t_ban_do_3d_canh", Path(__file__).resolve().parent / "ban_do_3d_nghien_cuu.py")
B = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(B)

NODE = shutil.which("node")
can_node = pytest.mark.skipif(not NODE, reason="máy không có node")
PHAN_BIEN = ["giam-khao-cong", "phan-bien-tranh-bien", "trong-tai-tranh-bien"]
KY = {2: ["IRB"], 4: ["STATISTICIAN", "PI"], 5: ["DATA_MANAGER", "PI"], 8: ["INDEPENDENT_PEER_REVIEWER"], 9: ["PI"], 10: ["PI"]}  # như gate_contract.py

# Trình duyệt giả: đủ cho trang chạy tới hết, không vẽ gì. Thư viện 3D là bản thật, chỉ thay bộ vẽ WebGL.
GIA = r"""
const fs=require('fs'),vm=require('vm'),[,,trang,viec]=process.argv;
const chuVe=[],but=new Proxy({},{get:(t,k)=>k in t?t[k]:k==='fillText'?s=>{chuVe.push(String(s));chuVe.length>4000&&chuVe.splice(0,2000)}:k==='measureText'?s=>({width:String(s).length*8}):/^create.*Gradient$/.test(k)?()=>({addColorStop(){}}):()=>{},set:(t,k,v)=>(t[k]=v,true)});
const phan=()=>({style:{},dataset:{},textContent:'',innerHTML:'',value:'',clientWidth:1000,clientHeight:700,offsetWidth:90,offsetHeight:30,scrollTop:0,
classList:{ds:new Set(),add(x){this.ds.add(x)},remove(x){this.ds.delete(x)},toggle(x,co=!this.ds.has(x)){co?this.ds.add(x):this.ds.delete(x)},contains(x){return this.ds.has(x)}},append(){},prepend(){},setAttribute(){},getAttribute:()=>null,addEventListener(k,f){(this.nghe??={})[k]=f},removeEventListener(){},
querySelector:()=>phan(),querySelectorAll:()=>[],contains:()=>false,focus(){},scrollIntoView(){},close(){},showModal(){},replaceChildren(){},options:[],get lastElementChild(){return phan()},getContext:()=>but,getRootNode:()=>tl,ownerDocument:tl});
var co={},tl={hidden:true,hien:[],activeElement:null,getElementById:i=>co[i]=co[i]||phan(),createElement:phan,createElementNS:phan,querySelector:()=>null,querySelectorAll:()=>[],head:phan(),body:phan(),addEventListener(k,f){if(k==='click')tl.nhanBam=f;if(/^pointer/.test(k))tl[k]=f;if(k==='visibilitychange')tl.hien.push(f)},removeEventListener(){}};
const kho={};
class Ve{constructor(){this.domElement=phan();this.shadowMap={};this.capabilities={maxTextureSize:4096};this.info={render:{}}}setPixelRatio(v){g.net=v}setSize(){}render(){g.lanVe++}}
const g={console,lanVe:0,net:0,chuVe,document:tl,performance,navigator:{},location:{hash:'',reload(){}},history:{replaceState(){}},CSS:{escape:String},sessionStorage:{getItem:k=>kho[k]??null,setItem:(k,v)=>{kho[k]=String(v)}},devicePixelRatio:1,matchMedia:()=>({matches:false}),requestAnimationFrame:f=>{g.khung=f;return 1},cancelAnimationFrame(){},setInterval(f){g.nhip=f},setTimeout(){},
ResizeObserver:class{constructor(f){this.f=f}observe(){this.f()}}};
g.nhanNut=x=>tl[x?'pointerdown':'pointerup']();g.bam=d=>{const b={dataset:d,id:''};tl.nhanBam({target:{closest:()=>b}})};g.globalThis=g;g.window=g;g.self=g;vm.createContext(g);
const ma=[...fs.readFileSync(trang,'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
/* mã đã gộp thành dòng rất dài: hỏng thì in riêng lời lỗi */const hong=e=>{console.error(String(e.stack||e).split('\n').filter(x=>x.length<300).join('\n'));process.exit(3)};
try{vm.runInContext(ma[0],g);g.THREE=Object.create(g.THREE,{WebGLRenderer:{value:Ve}});vm.runInContext(ma[1],g)}catch(e){hong(e)}
/* gộp nhiều nhịp tua thành một bản ghi */
const tua=(s=1200)=>{const r={giay:0,buoc:[],gap:[],ngoai:new Set(),di:new Set(),noi:new Set(),ngoi:new Set(),ke:[]};for(let i=0;i<s*4;i++){const k=g.banDo3D.tua(.25);r.giay+=k.giay;g.banDo3D.nguoi().forEach(([id,di,hien,noi,ten])=>{if(di)r.di.add(id);if(noi)r.noi.add((ten||id)+': '+noi);if(hien&&id.startsWith('nguoi:'))r.ngoi.add(k.vg[0]+' '+id)});r.buoc.push(...k.buoc);r.gap.push(...k.gap);k.ngoai.forEach(x=>r.ngoai.add(x));if(r.ke[r.ke.length-1]!==k.ke)r.ke.push(k.ke);Object.assign(r,{xong:k.xong,chuaVe:k.chuaVe,hoSo:k.hoSo,hien:k.hien,vg:k.vg});if(k.xong)break}r.ngoai=[...r.ngoai];for(const k of['di','noi','ngoi'])r[k]=[...r[k]];r.soDo=co['so-do'].innerHTML;r.loi=co['loi-buoc'].innerHTML;r.cau=co['ke'].textContent;return r};
Promise.resolve().then(()=>new Function('B','tua','co','cuaSo',fs.readFileSync(viec,'utf8'))(g.banDo3D,tua,co,g)).then(r=>process.stdout.write(JSON.stringify(r))).catch(hong);
"""


def _cau_truc():
    cong = [{"id": f"G{i}", "ten": f"Cổng {i}", "dieu_phoi": f"dieu-phoi-g{i}", "ky": KY.get(i, []), "so_tieu_chi": 3, "nguyen_tac": [],
             "quyet_dinh": [] if i in (5, 9) else [{"ma": "D", "cau_hoi": "Chọn gì", "tham_quyen": "PI"}],
             "nhiem_vu": [{"ma": f"G{i}-T{j}", "viec": f"việc {j}", "agent": "co-mau-nghien-cuu", "cham": [], "dieu_kien": None, "dau_ra": []}
                          for j in range(1, 4)]} for i in range(11)]
    return {"cong": cong, "cho": {"co-mau-nghien-cuu": "G3"}, "dieu_phoi_tong": B.DIEU_PHOI_TONG,
            "agent": [{"id": "co-mau-nghien-cuu", "ten": "Cỡ mẫu", "lam": ["G3-T1"], "cham": [], "cong_cu": 0}],
            "vai_nguoi": [{"id": k, "ten": v} for k, v in B.VAI_NGUOI.items()],
            "vai_chung": [{"id": k, "ten": v[0], "mo_ta": v[1]} for k, v in B.VAI_CHUNG.items()]}


def _do(mo, trang_thai, **them):
    cong = {}
    for i in range(11):
        tt = "da_khoa" if mo is None or i < mo else trang_thai if i == mo else "chua_toi_luot"
        cong[f"G{i}"] = {"trang_thai": tt, "so_dat": 2, "so_tieu_chi": 3, "cho_nguoi": [], "agent_con_viec": [], "cho_cong_truoc": [],
                         "chua_phan_cong": [], "ap_dung": {}, "danh_gia_cheo": {}, "chat_luong_chua_bao_dam": [], "mo_boi_capa": None, **(them if i == mo else {})}
    return {"study": "x", "do_luc": "2026-12-27T18:00+07:00", "khau_dang_mo": None if mo is None else f"G{mo}", "cong": cong}


def _chay(tmp_path, js, do=None, co_de_tai=True, may=None, hoi=(), kho=None):
    dl = {"dung_luc": "", "thu_muc": "/x", "cau_truc": _cau_truc(), "may": may,
          "de_tai": [{"study": "x", "ten": "Đề tài", "do": do, "cho_quyet": None if hoi is None else list(hoi)}] if co_de_tai else []}
    for ten, van in (("trang.html", B.dung_trang(dl)), ("gia.js", GIA.replace("const kho={};", f"const kho={json.dumps(kho or {})};")), ("viec.js", js)):
        (tmp_path / ten).write_text(van, encoding="utf-8")
    r = subprocess.run([NODE, str(tmp_path / "gia.js"), str(tmp_path / "trang.html"), str(tmp_path / "viec.js")], capture_output=True, text=True,
                       encoding="utf-8", timeout=300)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def _yen(r):
    """Kết thúc: không ai kẹt, không ai đi xuyên tường, mọi người về chỗ, và suốt lượt chỉ điều phối tổng đi lại."""
    assert r["xong"] and not r["ngoai"] and not r["chuaVe"], (r["ngoai"], r["chuaVe"], r["ke"][-3:])
    assert r["di"] == [B.DIEU_PHOI_TONG]


@can_node
def test_giua_phong_chi_co_mot_ban_va_ba_phan_bien_ngoi_ngay_ban_do(tmp_path):
    r = _chay(tmp_path, "return {ban:B.ban(),nguoi:Object.fromEntries(B.nguoi().map(x=>[x[0],[x[2],x[5]]])),so:B.nguoi().length}")
    assert len(r["ban"]) == 12, "mười một bàn cổng và MỘT bàn giữa phòng"
    giua = [b for b in r["ban"] if abs(b[0]) < 7 and b[1] > -5]
    assert len(giua) == 1 and giua[0][0] == 0
    ng = r["nguoi"]
    assert r["so"] == len(ng) and sorted(ng) == sorted([*(f"dieu-phoi-g{i}" for i in range(11)), B.DIEU_PHOI_TONG, *PHAN_BIEN, "nguoi:PI", "nguoi:IRB"])
    assert ng[B.DIEU_PHOI_TONG][1][1] < giua[0][1], "điều phối tổng ngồi phía trong bàn"
    assert [ng[p][0] for p in PHAN_BIEN] == [True] * 3 and len({ng[p][1][0] for p in PHAN_BIEN}) == 3
    for p in PHAN_BIEN:
        x, z = ng[p][1]
        assert abs(x) < 2.9 and giua[0][1] < z < giua[0][1] + 2, f"{p} ngồi ngay bàn, đối diện điều phối tổng"


@can_node
@pytest.mark.parametrize("cong,khach", [("G1", None), ("G2", "nguoi:IRB"), ("G4", None), ("G8", "nguoi:INDEPENDENT_PEER_REVIEWER")])
def test_nguoi_khac_chi_ngoi_vao_ban_o_cong_thuoc_tham_quyen_ho(tmp_path, cong, khach):
    r = _chay(tmp_path, f"B.dien('{cong}');return tua(30)", _do(0, "agent_con_viec"))
    assert {x for x in r["ngoi"] if x.startswith(cong + " ")} == {f"{cong} nguoi:PI", *([f"{cong} {khach}"] if khach else [])}


@can_node
def test_mot_cong_di_het_vong_roi_nam_lai_dung_cho_that(tmp_path):
    r = _chay(tmp_path, "B.dien('G3');return tua()", _do(3, "cho_tham_dinh"))
    _yen(r)
    assert r["buoc"] == [["G3", 2, 1], ["G3", 3, 1], ["G3", 4, 1], ["G3", 3, 2], ["G3", 4, 2], ["G3", 5, 2], ["G3", 6, 2],
                         ["G4", 2, 1], ["G3", 4, 1]], "chưa đạt thì về bước 3; khoá xong thì G4 tự ở bước 2; rồi hồ sơ nằm lại bước thật"
    ke = " | ".join(r["ke"])
    assert "Phần sau là mô phỏng" in ke and "không ai phải giao lại" in ke
    for i, viec in enumerate(["soát từng sản phẩm", "cố bác kết luận, xét 1 điểm phải quyết", "kiểm căn cứ, phân xử"], 1):
        assert f"phản biện độc lập {i}/3, {viec}" in ke
    assert {x for x in r["gap"] if any(p in x for p in PHAN_BIEN)} == {f"{B.DIEU_PHOI_TONG} > {p}" for p in PHAN_BIEN}, \
        "phản biện nhận hồ sơ từ điều phối tổng, không nhận thẳng từ cổng"
    for i, ten in enumerate(["vấn đề", "dữ liệu", "bằng chứng", "phản biện", "phương án", "rủi ro", "nhất quán"], 1):
        assert f"thẩm định bảy bước, {i}. {ten}" in ke
    dau = {x: next(i for i, k in enumerate(r["ke"]) if x in k) for x in ("agent sửa đúng chỗ sai", "thẩm định bảy bước, 1.")}
    assert dau["agent sửa đúng chỗ sai"] < dau["thẩm định bảy bước, 1."] and f"{PHAN_BIEN[2]}: lỗi có căn cứ, phải sửa" in r["noi"], \
        "phản biện còn thấy lỗi thì hồ sơ về nguồn ngay, chưa thẩm định bảy bước"
    assert sum("phản biện độc lập 1/3" in k for k in r["ke"]) == 2, "sửa xong thì phản biện soát lại"
    assert ke.count("Đề tài đang dừng thật ở đây") == 1 and r["cau"].startswith("Hồ sơ G3 đang ở bước 4")
    assert r["soDo"].count("<button") == 6 and 'class="tram dang that"' in r["soDo"]
    assert r["loi"].count("<span") == 6 and re.findall(r'<span class="dang">(\d)\.', r["loi"]) == ["4"], \
        "đủ sáu lời chồng nhau, chỉ hiện một: khung bên dưới không nhảy khi đổi bước nên bấm nút giao việc không trượt"


@can_node
def test_ca_chuoi_khep_ve_de_tai_sau_va_moi_duong_tra_ve_deu_thay(tmp_path):
    r = _chay(tmp_path, "B.dien(null);return tua()", _do(1, "agent_con_viec"))
    _yen(r)
    theo = {f"G{i}": [b for g, b, _ in r["buoc"] if g == f"G{i}"] for i in range(11)}
    for i in range(1, 11):
        di = theo[f"G{i}"]
        assert [b for j, b in enumerate(di) if b not in di[:j]][:5] == [2, 3, 4, 5, 6], (i, di)
    lui = {(a[1], b[1]) for a, b in zip(r["buoc"], r["buoc"][1:]) if a[0] == b[0] and b[1] < a[1] and b[2] > a[2]}
    assert lui == {(4, 3), (5, 2)}, lui
    assert r["buoc"][-2:] == [["G0", 1, 1], ["G1", 3, 1]], "hết G10 thì về bước 1 của đề tài sau, rồi hồ sơ về chỗ thật"
    assert any("sổ tay nghề" in k for k in r["ke"])
    for i in range(1, 11):
        assert any(k.startswith(f"G{i - 1} khoá xong thì G{i} tự bắt đầu") for k in r["ke"]), i
    for x in r["gap"]:
        a, b = x.split(" > ")
        assert B.DIEU_PHOI_TONG in (a, b), x
        assert not (re.match(r"dieu-phoi-g\d", a) and b.startswith("nguoi:")) and not (re.match(r"dieu-phoi-g\d", b) and a.startswith("nguoi:")), x
    assert {x.split(" > ")[1] for x in r["gap"] if x.startswith(B.DIEU_PHOI_TONG) and "nguoi:" in x} == {
        "nguoi:PI", "nguoi:IRB", "nguoi:INDEPENDENT_PEER_REVIEWER"}, "G4, G5 nhận chủ nhiệm hoặc vai khác: chủ nhiệm xác thực một lần cho cả gói"


@can_node
@pytest.mark.parametrize("do,vg", [(_do(5, "agent_con_viec"), ["G5", 3, 3]), (_do(0, "cho_nguoi"), ["G0", 5, 5]), (_do(2, "cho_nguoi"), ["G2", 5, 5]),
                                   (_do(1, "cho_tham_dinh"), ["G1", 4, 4]), (_do(1, "cho_quyet"), ["G1", 4, 4]), (_do(9, "dat_cho_khoa"), ["G9", 6, 6]),
                                   (_do(None, ""), ["G10", 7, 7]), (_do(4, "khong_do"), ["G4", 0, None]), (None, ["G0", 0, None])])
def test_ho_so_nam_dung_buoc_do_duoc_va_khong_do_thi_khong_doan(tmp_path, do, vg):
    a, r = _chay(tmp_path, "const a={...B.tua(1),cau:co.ke.textContent,soDo:co['so-do'].innerHTML,cho:Object.fromEntries(B.nguoi().map(x=>[x[0],x[5]]))};B.dien('G3');return[a,tua()]", do)
    _yen(r)
    if vg[2] in range(1, 7):  # hồ sơ nằm trước mặt đúng người đang phải làm, không phải chỗ nào khác
        x, _y, z = a["hoSo"]
        nguoi = min((f"dieu-phoi-g{vg[0][1:]}", "nguoi:PI", "nguoi:IRB", B.DIEU_PHOI_TONG), key=lambda k: math.dist((x, z), a["cho"][k]))
        assert nguoi == {3: f"dieu-phoi-g{vg[0][1:]}", 5: "nguoi:IRB" if vg[0] == "G2" else "nguoi:PI"}.get(vg[2], B.DIEU_PHOI_TONG)
    assert a["vg"] == r["vg"] == vg and a["hoSo"] == r["hoSo"] and a["cau"] == r["cau"], "mô phỏng xong thì cảnh trở lại đúng trạng thái thật"
    assert a["hien"] is r["hien"] is (vg[2] in range(1, 7)), "chưa đo được, hoặc đã khoá hết, thì không đặt hồ sơ lên bàn nào"
    if vg[2] is None:
        assert "Chưa đo được" in a["cau"] or "chưa được đo" in a["cau"]
        assert "Chưa đo được" in a["soDo"] and "Chưa bắt đầu" not in a["soDo"]


@can_node
def test_viec_that_di_theo_su_kien_may_chu(tmp_path):
    js = """
tua(.5);B.song('G1');const T='dieu-phoi-nghien-cuu',e=(loai,ai,den,chu)=>B.suKien({loai,ai,den,chu});const r=[];
for(const x of [['lam',T,,'Đọc hồ sơ'],['giao',T,'dieu-phoi-g1','Làm G1'],['lam','dieu-phoi-g1',,'Viết đề cương'],['xong','dieu-phoi-g1',T],['giao',T,'giam-khao-cong','Soát'],['lam','giam-khao-cong',,'Đọc đề cương'],['xong','giam-khao-cong',T],
['giao',T,'tham-dinh-dau-ra','Kiểm'],['xong','tham-dinh-dau-ra',T],['lam',T,,'Máy đo lại xem còn việc không'],['noi',T,,'Còn 2 việc, máy tự giao tiếp vòng 2'],['giao',T,'dieu-phoi-g1','Sửa'],['xong','dieu-phoi-g1',T],['giao',T,'dieu-phoi-g3','Tính lại cỡ mẫu'],['xong','dieu-phoi-g3',T],['giao',T,'thong-ke-vien-phan-bien','Rà']]){e(...x);r.push(tua(40))}
B.hetSong('xong');r.push(tua(60));const c=r[r.length-1];return{buoc:r.flatMap(x=>x.buoc),gap:r.flatMap(x=>x.gap),di:[...new Set(r.flatMap(x=>x.di))],noi:r.flatMap(x=>x.noi),xong:c.xong,ngoai:c.ngoai,cau:c.cau,vg:c.vg}"""
    r = _chay(tmp_path, js, _do(1, "agent_con_viec"))
    i = next(j for j, x in enumerate(r["buoc"]) if x[1] == 1)
    buoc = [x[:2] for x in r["buoc"][i:]]
    assert buoc == [["G1", 1], ["G1", 2], ["G1", 3], ["G1", 4], ["G1", 2], ["G1", 3], ["G1", 4], ["G3", 3], ["G3", 4], ["G3", 5]], buoc
    assert max(x[2] for x in r["buoc"]) == 2, "máy giao tiếp thì sơ đồ ghi lượt 2"
    assert r["xong"] and not r["ngoai"] and r["cau"].startswith("Việc thật.") and r["di"] == [B.DIEU_PHOI_TONG]
    assert not any(re.match(r"dieu-phoi-g\d", x) and "nguoi:" in x for x in r["gap"])
    for x in ("Phản biện soát lỗi: Đọc đề cương", "Chốt kiểm đầu ra: Kiểm", "thong-ke-vien-phan-bien: Rà", "dieu-phoi-g1: Viết đề cương",
              f"{B.DIEU_PHOI_TONG}: đọc nhận xét của phản biện soát lỗi"):
        assert x in r["noi"], (x, r["noi"])


@can_node
def test_nhieu_agent_soat_cung_luc_thi_moi_nguoi_mot_ghe_dung_ten(tmp_path):
    """Agent kiểm đầu ra ngồi nhờ ghế phản biện; người của ghế đó tới sau thì ngồi ghế rảnh. Xong thì trả ghế, hồ sơ về tay điều phối tổng."""
    js = """
tua(.5);B.song('G1');const T='dieu-phoi-nghien-cuu',e=(loai,ai,den,chu)=>B.suKien({loai,ai,den,chu}),ghe=()=>B.nguoi().filter(x=>x[4]).map(x=>[x[0],x[4],x[3]]);
e('giao',T,'dieu-phoi-g1','Làm');e('xong','dieu-phoi-g1',T);e('giao',T,'tham-dinh-dau-ra','thử bác bỏ');e('giao',T,'giam-khao-cong','soát');const a=tua(60),g1=ghe();
e('xong','tham-dinh-dau-ra',T);e('xong','giam-khao-cong',T);const b=tua(60);return{g1,g2:ghe(),a:a.hoSo,b:b.hoSo,ban:B.ban().find(x=>Math.abs(x[0])<1&&x[1]>0),noi:b.noi}"""
    r = _chay(tmp_path, js, _do(1, "agent_con_viec"))
    assert r["g1"] == [[PHAN_BIEN[0], "Chốt kiểm đầu ra", "thử bác bỏ"], [PHAN_BIEN[1], "Phản biện soát lỗi", "soát"]]
    assert r["g2"] == [] and r["a"][2] > r["ban"][1] > r["b"][2], (r["a"], r["b"])


@can_node
@pytest.mark.parametrize("ai", PHAN_BIEN)
def test_bam_vao_phan_bien_nao_cung_thay_ca_ba_va_san_pham_chua_duoc_phan_bien(tmp_path, ai):
    r = _chay(tmp_path, f"cuaSo.di('{ai}');return co['bang'].innerHTML", _do(3, "agent_con_viec", chat_luong_chua_bao_dam=["G3-T2"]))
    for ma in PHAN_BIEN:
        assert all(x in r for x in B.VAI_CHUNG[ma])
    assert "<h2>Ba phản biện độc lập</h2>" in r and "cũng không có tiêu chí máy: G3-T2." in r and "không nhận thẳng từ cổng" in r


@can_node
def test_giao_sang_cong_khac_thi_ho_so_ve_ban_dieu_phoi_tong_truoc(tmp_path):
    js = """
tua(.5);B.song('G1');const T='dieu-phoi-nghien-cuu',g=n=>B.suKien({loai:'giao',ai:T,den:'dieu-phoi-g'+n,chu:'Làm'});g(1);const a=tua(40);g(3);const b=tua(40);
B.hetSong('xong');tua(60);B.song('G3');g(3);const c=tua(40);return{a,b,c}"""
    r = _chay(tmp_path, js, _do(1, "agent_con_viec"))
    assert r["a"]["vg"][:2] == ["G1", 3] and [x[:2] for x in r["b"]["buoc"]] == [["G1", 4], ["G3", 3]]
    assert r["b"]["hoSo"] == r["c"]["hoSo"] != r["a"]["hoSo"], "hồ sơ phải nằm ở bàn G3, không nằm lại bàn G1"


@can_node
def test_goi_lai_cong_da_lam_la_tra_ve_sua_va_moi_cong_dem_luot_rieng(tmp_path):
    js = """
tua(.5);B.song('G1');const T='dieu-phoi-nghien-cuu',g=n=>B.suKien({loai:'giao',ai:T,den:'dieu-phoi-g'+n,chu:'Làm',lai:true}),x=n=>B.suKien({loai:'xong',ai:'dieu-phoi-g'+n,den:T});
const lui=[],r=[];for(const n of[1,1,3,1]){g(n);const b=[];for(let i=0;i<2000;i++){b.push(...B.tua(.05).buoc);if(co['so-do'].innerHTML.includes('Trả về bước 3')&&!lui.includes(n+' '+r.length))lui.push(n+' '+r.length)}r.push(b);x(n);tua(40)}
B.hetSong('xong');tua(60);B.song('G3');g(1);const sau=tua(60).buoc;return{r:r.map(b=>b.filter(y=>y[1]===3)),lui,sau:sau.filter(y=>y[1]===3)}"""
    r = _chay(tmp_path, js, _do(1, "agent_con_viec"))
    assert r["r"] == [[["G1", 3, 1]], [["G1", 3, 2]], [["G3", 3, 1]], [["G1", 3, 3]]], r["r"]
    assert r["lui"] == ["1 1", "1 3"], "cổng chưa từng làm thì là đi tiếp; cổng đã làm mà nhận lại hồ sơ thì phải thấy đường trả về"
    assert r["sau"] == [["G1", 3, 1]], "việc mới thì đếm lượt lại từ đầu"


@can_node
def test_mo_trang_giua_viec_dang_chay_thi_toi_ngay_cho_dang_lam(tmp_path):
    """Trang tải lại giữa một việc dài: hỏi máy chủ một lần rồi đứng ngay ở bước hiện tại, không diễn bù cả đoạn đã qua."""
    js = """
const T='dieu-phoi-nghien-cuu',ds=[['giao',T,'dieu-phoi-g1','Làm'],['xong','dieu-phoi-g1',T],['giao',T,'giam-khao-cong','Soát'],['xong','giam-khao-cong',T],['giao',T,'dieu-phoi-g1','Sửa'],
['lam','dieu-phoi-g1',,'Viết lại mục 4']].map(([loai,ai,den,chu],i)=>({loai,ai,den,chu,n:i+1}));let hoi=0;
cuaSo.fetch=async d=>({ok:true,json:async()=>d==='/trang-thai'?{do:{},dang_do:null,dang_lam:{x:'v'}}:(hoi++,{id:'v',agent:T,study:'x',cong:'G1',giay:300,xong:false,ket:null,su_kien:ds})});
cuaSo.document.hidden=false;cuaSo.nhip();for(let i=0;i<9;i++)await new Promise(r=>setImmediate(r));const k=B.tua(.05);
return{hoi,vg:k.vg,noi:B.nguoi().filter(p=>p[3]).map(p=>[p[0],p[3]]),con:tua(5).buoc,ke:k.ke}"""
    r = _chay(tmp_path, f"return(async()=>{{{js}}})()", _do(1, "agent_con_viec"), may={"ma": "m", "viec": []})
    assert r["hoi"] == 1 and r["vg"][:2] == ["G1", 3] and r["noi"] == [["dieu-phoi-g1", "Viết lại mục 4"]] and r["con"] == []
    assert "Viết lại mục 4" in r["ke"]


@can_node
def test_cau_cho_bac_si_hien_ngay_dau_khung_va_tra_loi_xong_thi_het(tmp_path):
    """28/12/2026: hệ đợi bác sĩ trả lời mà bản đồ ghi «Chờ thẩm định», nên bác sĩ tưởng máy đang làm."""
    cau = {"ma": "XN-1", "cau_hoi": "Đo bằng máy nào, <5 phút?", "lua_chon": ["A: máy", "B: hoãn"], "khuyen_nghi": "A: hỏi", "moc": "trước G1", "moc_chu": "Cần trước G1",
           "goi": "audit/G.md", "bam": "ab"}
    js = """
const doc=()=>[co.bang.innerHTML.includes('Điều phối tổng cần bác sĩ trả lời 1 câu'),co.bang.innerHTML.includes('Chờ bác sĩ trả lời')],a=doc(),chu=co.bang.innerHTML,ke=tua(60).ke;
cuaSo.fetch=async()=>({ok:true,json:async()=>({do:{},dang_do:null,dang_lam:{},cho_quyet:{x:[]}})});cuaSo.document.hidden=false;cuaSo.nhip();
for(let i=0;i<9;i++)await new Promise(r=>setImmediate(r));return{a,chu,ke,b:doc()}"""
    r = _chay(tmp_path, f"return(async()=>{{{js}}})()", _do(1, "cho_quyet"), may={"ma": "m", "viec": []}, hoi=[cau])
    assert r["a"] == [True, True] and r["b"][0] is False
    assert any("Hồ sơ G1 đang ở bước 4: điều phối tổng cần bác sĩ trả lời trước" in x for x in r["ke"]), r["ke"]
    for x in ("<legend>Đo bằng máy nào, &#60;5 phút?</legend>", "<span>A: máy <strong>(khuyến nghị)</strong></span>", "<span>B: hoãn</span>", "Khuyến nghị A: hỏi", 'data-doc="audit/G.md">Đọc căn cứ',
              "Cần trước G1, ", 'data-tl="giao"', 'data-tl="ghi"', "hộp xác nhận"):
        assert x in r["chu"], x
    tinh = _chay(tmp_path, "return co.bang.innerHTML", _do(1, "cho_quyet"), hoi=[cau])  # trang ảnh chụp không ghi được: chỉ đường khác
    assert "Trả lời trong khung chat" in tinh and "căn cứ: audit/G.md" in tinh and "data-tl" not in tinh and 'type="radio"' not in tinh
    assert r["chu"].index("Đo bằng máy nào") < r["chu"].index("Giao việc"), "việc của bác sĩ đứng trước"
    assert "Không đọc được sổ câu hỏi" in _chay(tmp_path, "return co.bang.innerHTML", _do(1, "cho_tham_dinh"), hoi=None)


GOI = {"viec": [{"ten": "Xác nhận G1", "noi_dung": ["a"], "doc": []}, {"ten": "Khoá sổ", "noi_dung": [], "doc": []}], "nhap_g2": False, "thong_qua": "", "luu_y": [],
       "tham_dinh": ["Kết luận: Đủ để xác thực", "Khuyến nghị: Xác thực một lần"], "cho": []}
MAY = {"ma": "m"}
MAY_HOP = {"ma": "m", "hop": True}  # máy Mac: xác thực trọn trên bản đồ
NHAN = """
const nhan=async(t)=>{cuaSo.fetch=async()=>({ok:true,json:async()=>({do:{},dang_do:null,dang_lam:{},cho_quyet:{x:[]},doi:[],he_thong:[],viec_hoi:{},...t})});cuaSo.document.hidden=false;cuaSo.nhip();
for(let i=0;i<9;i++)await new Promise(r=>setImmediate(r))},xem=()=>({chu:co.bang.innerHTML,ten:cuaSo.document.title,an:co['cho-bs'].hidden,nut:co['cho-bs'].textContent});
"""


@can_node
@pytest.mark.parametrize("may,nut,loi", [(MAY_HOP, "Xác thực", "gõ DONG-Y vào hộp"), (MAY, "Mở cửa sổ xác thực", "gõ DONG-Y ở đó; trang này không xác thực thay")])
def test_goi_cho_xac_thuc_hien_dau_khung_voi_nut_ngay_duoi_ten_goi(tmp_path, may, nut, loi):
    r = _chay(tmp_path, f"return(async()=>{{{NHAN}await nhan({{}});return xem()}})()", {**_do(1, "cho_nguoi"), "goi": GOI}, may=may)
    assert "Gói chờ bác sĩ xác thực, 2 mục" in r["chu"] and r["chu"].index("Gói chờ") < r["chu"].index("Xem việc phải làm ở G1")
    for x in ("<li>Xác nhận G1</li><li>Khoá sổ</li>", "<b>Kết luận:</b> Đủ để xác thực", "data-doc-goi", f'data-xac="1">{nut}</button>', loi):
        assert x in r["chu"], x
    assert r["chu"].index("Gói chờ") < r["chu"].index("data-xac") < r["chu"].index("data-doc-goi") < r["chu"].index("Khoá sổ") < r["chu"].index("<b>Kết luận:</b>"), \
        "khung bên trên màn hình bác sĩ chỉ cao chừng 430 điểm ảnh: nút nằm sau danh mục là phải cuộn mới thấy"
    assert r["ten"].startswith("(1) ") and r["nut"] == "1 việc chờ bác sĩ" and not r["an"]
    tinh = _chay(tmp_path, "return co.bang.innerHTML", {**_do(1, "cho_nguoi"), "goi": GOI})
    assert "data-doc-goi" in tinh and "data-xac" not in tinh and "Xac Thuc Thong Qua" in tinh


@can_node
@pytest.mark.parametrize("tt,goi", [("cho_tham_dinh", GOI), ("agent_con_viec", GOI), ("cho_nguoi", None), ("cho_nguoi", {**GOI, "viec": []})])
def test_chua_toi_luot_bac_si_thi_khong_moi_xac_thuc(tmp_path, tt, goi):
    r = _chay(tmp_path, f"return(async()=>{{{NHAN}await nhan({{}});return xem()}})()", {**_do(1, tt), "goi": goi}, may=MAY)
    assert "data-xac" not in r["chu"] and r["an"] and not r["ten"].startswith("(")


@can_node
def test_ho_so_da_doi_thi_goi_cu_khong_con_de_moi(tmp_path):
    """Vừa xác thực xong, hoặc agent vừa sửa: gói của lần đo trước mà còn hiện thì bác sĩ tưởng phải bấm lần nữa."""
    r = _chay(tmp_path, f"return(async()=>{{{NHAN}await nhan({{doi:['x']}});const a=xem();await nhan({{}});return[a,xem()]}})()", {**_do(1, "cho_nguoi"), "goi": GOI}, may=MAY)
    assert "Hồ sơ đã đổi sau lần đo" in r[0]["chu"] and "data-xac" not in r[0]["chu"] and r[0]["an"]
    assert "data-xac" in r[1]["chu"] and r[1]["nut"] == "1 việc chờ bác sĩ"


@can_node
@pytest.mark.parametrize("do,tt", [(None, "Đang đo, chừng vài phút"), ({**_do(1, "cho_tham_dinh"), "do_luc": "2026-12-20T18:00+07:00"}, "Hồ sơ đổi, đang đo lại")])
def test_may_dang_tu_do_thi_noi_dang_do_khong_bao_bac_si_chay_dong_lenh(tmp_path, do, tt):
    """28/12/2026: bản đồ mới bỏ số đo kiểu cũ; trong vài phút máy tự đo, trang lại hiện một dòng lệnh python cho bác sĩ chép."""
    js = f"return(async()=>{{{NHAN}co['tt-do']={{lastElementChild:{{}}}};await nhan({{dang_do:'x'}});return[xem().chu,co['tt-do'].lastElementChild.textContent]}})()"
    chu, tren = _chay(tmp_path, js, do, may=MAY)
    assert tren == tt and "ban_do_3d_nghien_cuu.py --do" not in chu and "Máy đang tự đo" in chu, "số đo cũ một ngày hay chưa có số đo đều do máy tự lo"
    tinh = _chay(tmp_path, "return co.bang.innerHTML", do)
    assert "--do --study x" in tinh and "Máy đang tự đo" not in tinh, "mở thẳng tệp thì không có máy nào tự đo"


@can_node
def test_so_viec_cho_dem_ca_goi_cau_hoi_viec_agent_hoi_va_he_thong(tmp_path):
    c = "{ma:'A',cau_hoi:'Câu <i>',lua_chon:[],khuyen_nghi:'x',goi:'g',bam:'',moc:'',moc_chu:''}"
    js = f"""return(async()=>{{{NHAN}await nhan({{cho_quyet:{{x:[{c}]}},he_thong:[{{...{c},ma:'B'}}],viec_hoi:{{x:'aaaaaaaaaaaa','':'bbbbbbbbbbbb'}}}});const a=xem();
cuaSo.bam({{ban:'cho'}});return[a,co.bang.innerHTML]}})()"""
    a, chu = _chay(tmp_path, js, {**_do(1, "cho_nguoi"), "goi": GOI}, may=MAY)
    assert a["nut"] == "5 việc chờ bác sĩ" and a["ten"].startswith("(5) ")
    assert re.findall(r'data-den="(-?\d)"(?: data-(?:toi|xem)="(\w+)")?', chu) == [("-1", "B"), ("-2", "bbbbbbbbbbbb")], "việc ở chỗ khác thì bấm là chuyển sang"
    for x in ("data-xac", 'data-xem="aaaaaaaaaaaa"', 'data-cau="A"', "data-tl"):
        assert x in chu, f"việc của đề tài đang xem thì làm ngay tại chỗ: {x}"
    assert "<i>" not in chu.replace('<i class="o"', "")


# ── Mọi lệnh thật nằm trên bản đồ (bác sĩ 28/12/2026: «Trên bản đồ mô phỏng 3D tôi không thực hiện được lệnh và không xác nhận được») ──
CAU = {"ma": "XN-1", "cau_hoi": "Đo bằng máy nào?", "lua_chon": ["A: máy"], "khuyen_nghi": "A: hỏi", "goi": "audit/G.md", "bam": "ab", "moc": "", "moc_chu": ""}


@can_node
def test_lenh_that_nam_ngay_tren_canh_va_tach_khoi_nut_mo_phong(tmp_path):
    canh = "return co.dieu.innerHTML"
    r = _chay(tmp_path, canh, {**_do(1, "cho_nguoi"), "goi": GOI}, may=MAY_HOP, hoi=[CAU])
    that, phu = r.split('<div class="hang phu">')
    assert re.findall(r">([^<>]+)</button>", that) == ["Giao việc", "Xác thực gói 2 mục", "Trả lời 1 câu hỏi"] and "data-lam" not in that
    assert re.findall(r">([^<>]+)</button>", phu) == ["Mô phỏng một vòng", "Mô phỏng cả chuỗi", "Toàn cảnh", "Nhìn từ trên"] and "data-ban" not in phu, "hàng dưới chỉ điều khiển hình"
    r = _chay(tmp_path, canh, _do(1, "agent_con_viec"), may=MAY_HOP)
    assert re.findall(r">([^<>]+)</button>", r.split('<div class="hang phu">')[0]) == ["Giao việc"], "chưa tới lượt bác sĩ thì không mời xác thực"


@can_node
@pytest.mark.parametrize("di", ["{di:'viec:cho'}", "{di:'nguoi:PI'}", "{ban:'cho'}"])
def test_tram_xac_thuc_va_nguoi_chu_nhiem_mo_dung_cho_xac_thuc(tmp_path, di):
    js = f"cuaSo.bam({di});return[co['so-do'].innerHTML,co.bang.innerHTML]"
    so_do, chu = _chay(tmp_path, js, {**_do(1, "cho_nguoi"), "goi": GOI}, may=MAY_HOP, hoi=[CAU])
    assert re.findall(r'data-di="(viec:\w+)"', so_do) == ["viec:giao", "viec:cho"], "trạm 1 và trạm 5 là việc của chính bác sĩ"
    assert "<h2>Việc chờ bác sĩ</h2>" in chu and "data-xac" in chu and "data-tl" in chu
    chua = _chay(tmp_path, js, _do(1, "agent_con_viec"), may=MAY_HOP)[1]
    assert "chưa có gói nào để xác thực" in chua and 'data-ban="giao"' in chua and "data-xac" not in chua, "khung trống thì bác sĩ không biết hỏng hay chưa tới lượt"


@can_node
@pytest.mark.parametrize("di", ["{di:'viec:giao'}", "{ban:'giao'}"])
def test_tram_giao_viec_mo_o_viet_voi_nut_ngay_ben_duoi(tmp_path, di):
    chu = _chay(tmp_path, f"cuaSo.bam({di});return co.bang.innerHTML", _do(1, "agent_con_viec"), may=MAY_HOP)
    assert chu.index("<h2>Giao việc</h2>") < chu.index('id="y-bs"') < chu.index('data-giao="y"') < chu.index("<details")
    assert chu.index("<details") < chu.index('id="loi"'), "lời giao máy soạn dài hàng trăm dòng: gập lại, không đẩy nút xuống dưới"


XT = """
const doi=[],di=[],ID='a'.repeat(12);let v={id:ID,study:'x',giay:3,xong:false,ma:null,loi:'',buoc:[{b:'san_sang'}]},tt={},loiPost=null;
cuaSo.setTimeout=f=>{doi.push(f);return 1};
cuaSo.fetch=async(d,o)=>{if(o?.method==='POST')di.push([d,JSON.parse(o.body)]);if(o?.method==='POST'&&loiPost)return{ok:false,json:async()=>({loi:loiPost})};
return{ok:true,json:async()=>d==='/xac-thuc'?{id:ID}:d==='/xac-thuc/'+ID?v:d==='/giao'?{id:'b'.repeat(12)}:d.startsWith('/giao/')?{id:'b'.repeat(12),agent:'dieu-phoi-nghien-cuu',study:'x',cong:'',giay:1,xong:false,ket:null,su_kien:[]}:
d==='/trang-thai'?{do:{},dang_do:null,dang_lam:{},cho_quyet:{x:[]},doi:[],he_thong:[],viec_hoi:{},xac_thuc:null,...tt}:{}}};
const nhip=async()=>{doi.splice(0).forEach(f=>f());for(let i=0;i<14;i++)await new Promise(r=>setImmediate(r))},
toi=async(...b)=>{v={...v,buoc:[...v.buoc,...b]};await nhip()},het=async(b,ma,loi='')=>{v={...v,buoc:[...v.buoc,b],xong:true,ma,loi};await nhip()},
xt=()=>({chu:co.xt.innerHTML,an:co.xt.hidden,lop:co.xt.className,bang:co.bang.innerHTML,tin:co.tin.textContent}),
dong=()=>[...co.xt.innerHTML.matchAll(/<li class="(\\w*)"/g)].map(m=>m[1]),nut=()=>[...co.xt.innerHTML.matchAll(/<button[^>]*>([^<]+)</g)].map(m=>m[1]);
tua(.5);cuaSo.document.hidden=false;cuaSo.bam({ban:'cho'});cuaSo.bam({xac:'1'});await nhip();
"""


def _xt(tmp_path, js, goi=None, tt="cho_nguoi"):
    return _chay(tmp_path, f"return(async()=>{{{XT}{js}}})()", {**_do(1, tt), "goi": goi or {**GOI, "dau": "d1"}}, may=MAY_HOP)


@can_node
def test_xac_thuc_tron_tren_ban_do_hien_tung_muc_dang_ghi(tmp_path):
    r = _xt(tmp_path, """
const s=xt(),ds=dong();await toi({b:'hoi'},{b:'hop',chu:'Đồng ý thì gõ'});const a=xt(),da=dong(),ca=tua(8);await toi({b:'hop_xong'},{b:'kiem'});const db=dong(),kb=tua(3).ke;await toi({b:'ghi',i:1,n:2,ten:'Xác nhận G1'});const c=xt(),dc=dong(),cc=tua(25);
await toi({b:'ghi',i:2,n:2,ten:'Khoá sổ'});const dd=dong();tt={doi:['x']};await het({b:'xong',n:2},0,'đã ghi');const e=xt(),de=dong(),ne=nut(),ce=tua(40);
return{di,s,ds,a,da,ca,db,kb,c,dc,cc,dd,e,de,ne,ce,an:(cuaSo.bam({dongXt:'1'}),co.xt.hidden)}""")
    assert r["di"] == [["/xac-thuc", {"study": "x", "dau": "d1"}]], "gửi đúng dấu của gói đang đọc, không gửi lời đồng ý nào"
    assert r["ds"] == ["dang", "", "", "", ""] and r["s"]["lop"] == "" and "Vài giây nữa một hộp hiện trên màn hình" in r["s"]["chu"], "máy xem ghi khoá được không rồi mới hỏi"
    assert not r["a"]["an"] and r["a"]["lop"] == "cho" and "Gõ DONG-Y vào hộp" in r["a"]["chu"] and r["da"] == ["xong", "dang", "", "", ""]
    assert "data-xac" not in r["a"]["bang"] and "Đang xác thực" in r["a"]["bang"], "đang xác thực thì không mời bấm lần nữa"
    assert r["ca"]["vg"][:2] == ["G1", 5] and any("chờ gõ DONG-Y" in x for x in r["ca"]["noi"]), "cảnh 3D: hồ sơ nằm ở bước 5, trước mặt chủ nhiệm"
    assert r["db"] == ["xong", "xong", "dang", "", ""] and any("so lại hồ sơ" in x for x in r["kb"])
    assert r["dc"] == ["xong", "xong", "xong", "dang", ""] and "Ghi mục 1: Xác nhận G1" in r["c"]["chu"]
    assert r["cc"]["vg"][:2] == ["G1", 6] and any("ghi mục 1 trên 2: Xác nhận G1" in x for x in r["cc"]["noi"]), "máy bắt đầu ghi thì cảnh sang bước 6"
    assert r["dd"] == ["xong"] * 4 + ["dang"] and r["de"] == ["xong"] * 5
    assert "Đã xác thực xong 2 mục" in r["e"]["chu"] and r["ne"] == ["Đóng"] and "data-xac" not in r["e"]["bang"] and r["an"] is True
    assert r["ce"]["xong"] and r["ce"]["cau"].endswith("đã vào hồ sơ. Máy đang đo lại để hiện bước kế tiếp")


@can_node
@pytest.mark.parametrize("buoc,cuoi,td,co_nut,ly", [
    ("", "{b:'chua_khoa_duoc',chu:'Máy chưa đủ điều kiện ghi khoá.'}", "Chưa ghi được", ["Xác thực lại", "Giao điều phối tổng gỡ", "Đóng"], "Máy chưa đủ điều kiện ghi khoá."),
    ("{b:'hoi'}", "{b:'thoi',chu:'Hộp đã đóng, nên chưa ghi gì.'}", "Chưa xác thực", ["Xác thực lại", "Đóng"], "Hộp đã đóng, nên chưa ghi gì."),
    ("{b:'hoi'},{b:'kiem'}", "{b:'da_doi',chu:'Hồ sơ đã khác bản bác sĩ đọc.'}", "Chưa ghi được", ["Xác thực lại", "Đóng"], "Hồ sơ đã khác bản bác sĩ đọc."),
    ("{b:'hoi'},{b:'kiem'},{b:'ghi',i:1,n:2,ten:'Xác nhận G1'},{b:'ghi',i:2,n:2,ten:'Khoá sổ'}", "{b:'tu_choi',i:2,n:2,ten:'Khoá sổ'}", "Dừng ở mục 2, đã ghi 1 mục trước đó",
     ["Xác thực lại", "Giao điều phối tổng gỡ", "Đóng"], "Công cụ từ chối mục «Khoá sổ»"),
    ("{b:'hoi'}", "{b:'khong_hop',chu:'Máy không hiện được hộp hỏi.'}", "Chưa ghi được", ["Xác thực lại", "Mở cửa sổ riêng", "Đóng"], "Máy không hiện được hộp hỏi."),
    ("{b:'hoi'},{b:'kiem'}", "{b:'kiem'}", "Chưa ghi được", ["Xác thực lại", "Giao điều phối tổng gỡ", "Đóng"], "Công cụ dừng giữa chừng."),
])
def test_xac_thuc_hong_o_dau_thi_noi_ro_o_do_va_co_duong_di_tiep(tmp_path, buoc, cuoi, td, co_nut, ly):
    r = _xt(tmp_path, f"await toi({buoc});await het({cuoi},1,'LỜI <CÔNG CỤ>');return{{...xt(),nut:nut(),dong:dong(),canh:tua(40)}}")
    assert r["lop"] == "hong" and td in r["chu"] and ly in r["chu"] and r["nut"] == co_nut
    assert ("LỜI &#60;CÔNG CỤ&#62;" in r["chu"]) is (co_nut[0] != "" and "thoi" not in cuoi), "lời của công cụ có sẵn để xem, đã bỏ mã HTML"
    assert r["canh"]["xong"] and "đã vào hồ sơ" not in " ".join(r["canh"]["ke"]) and "data-xac" in r["bang"]
    if "tu_choi" in cuoi:
        assert r["dong"] == ["xong"] * 4 + ["hong"]


@can_node
def test_may_chu_tu_choi_thi_ly_do_hien_o_dau_khung(tmp_path):
    """Lời báo nằm chữ nhỏ dưới nút thì bấm xong bác sĩ tưởng không có gì xảy ra."""
    r = _xt(tmp_path, "await het({b:'thoi',chu:'x'},1);loiPost='Điều phối tổng đang làm ở đề tài này.';cuaSo.bam({xac:'1'});await nhip();return xt()")
    assert r["tin"] == "Điều phối tổng đang làm ở đề tài này."


@can_node
def test_go_loi_xac_thuc_thi_giao_dieu_phoi_tong_kem_loi_cua_cong_cu(tmp_path):
    r = _xt(tmp_path, "await toi({b:'kiem'},{b:'ghi',i:1,n:2,ten:'Xác nhận G1'});await het({b:'tu_choi',i:1,n:2,ten:'Xác nhận G1'},1,'TỪ CHỐI: thiếu mục 4');cuaSo.bam({goXt:'1'});await nhip();return[di[1],co.xt.hidden]")
    (duong, than), an = r
    assert duong == "/giao" and than["agent"] == B.DIEU_PHOI_TONG and than["study"] == "x" and an is True
    assert "Dừng ở mục 1 (Xác nhận G1)" in than["loi"] and "TỪ CHỐI: thiếu mục 4" in than["loi"]


@can_node
def test_tai_lai_trang_giua_luc_xac_thuc_thi_noi_lai_dung_lan_dang_chay(tmp_path):
    js = f"""return(async()=>{{{XT.replace("cuaSo.bam({ban:'cho'});cuaSo.bam({xac:'1'});await nhip();", "")}
v.buoc.push({{b:'hoi'}},{{b:'kiem'}});tt={{xac_thuc:{{id:ID,study:'x',xong:false}}}};cuaSo.nhip();await nhip();return[di,dong(),co.xt.hidden]}})()"""
    r = _chay(tmp_path, js, {**_do(1, "cho_nguoi"), "goi": {**GOI, "dau": "d1"}}, may=MAY_HOP)
    assert r == [[], ["xong", "xong", "dang", "", ""], False]


@can_node
def test_dang_giu_nut_thi_khung_khong_dung_lai(tmp_path):
    """Bấm từ xa có khi giữ nút nửa giây; khung dựng lại giữa chừng là cú bấm rơi vào nút cũ và mất."""
    js = f"""return(async()=>{{const nghe={{}};{XT.replace("cuaSo.bam({ban:'cho'});cuaSo.bam({xac:'1'});await nhip();", "")}
tt={{doi:['x']}};cuaSo.nhanNut(true);cuaSo.nhip();await nhip();await nhip();const a=co.bang.innerHTML.includes('Hồ sơ đã đổi');cuaSo.nhanNut(false);await nhip();await nhip();return[a,co.bang.innerHTML.includes('Hồ sơ đã đổi')]}})()"""
    assert _chay(tmp_path, js, {**_do(1, "cho_nguoi"), "goi": GOI}, may=MAY_HOP) == [False, True]


KHONG_MO = XT.replace("cuaSo.bam({ban:'cho'});cuaSo.bam({xac:'1'});await nhip();", "")
CHUA_TAI_LAI = KHONG_MO + "cuaSo.sessionStorage.setItem('ban-do-tai-lai',0);let lan=0;cuaSo.location.reload=()=>lan++;"  # lúc mở trang giả chưa có máy chủ nên đã dùng một lượt


@can_node
def test_co_ban_moi_thi_trang_tu_tai_lai_nhung_khong_cat_ngang_bac_si(tmp_path):
    """Bác sĩ 28/12/2026: «đảm bảo bản đồ luôn được cập nhật». Tải lại giữa lúc đang gõ hay đang xác thực thì thành mất việc."""
    js = f"""return(async()=>{{{CHUA_TAI_LAI}const ra={{}},d=cuaSo.document,hoi=async t=>{{cuaSo.nhip();await nhip();ra[t]=lan}};
tt={{ban:'cu'}};await hoi('cung_ban');tt={{ban:'moi'}};
co.ben.contains=()=>true;d.activeElement={{tagName:'TEXTAREA'}};await hoi('dang_go');d.activeElement=null;
const q=d.querySelector;d.querySelector=s=>s==='dialog[open]'?{{}}:null;await hoi('dang_doc');d.querySelector=q;
tt={{ban:'moi',xac_thuc:{{id:ID,study:'x',xong:false}}}};await hoi('dang_xac_thuc');tt.xac_thuc.xong=true;await het({{b:'xong',n:2}},0);await hoi('con_xem_ket_qua');cuaSo.bam({{dongXt:'1'}});
await hoi('ranh');await hoi('ngay_sau_do');return ra}})()"""
    r = _chay(tmp_path, js, {**_do(1, "cho_nguoi"), "goi": {**GOI, "dau": "d1"}}, may={**MAY_HOP, "ban": "cu"})
    assert r == {"cung_ban": 0, "dang_go": 0, "dang_doc": 0, "dang_xac_thuc": 0, "con_xem_ket_qua": 0, "ranh": 1, "ngay_sau_do": 1}
    js = f"""return(async()=>{{{CHUA_TAI_LAI}tt={{ban:'moi',xac_thuc:{{id:ID,study:'x',xong:false}}}};
cuaSo.nhip();await nhip();tt.xac_thuc.xong=true;await het({{b:'xong',n:2}},0);const a=lan,gio=Date.now()+7e5;cuaSo.Date=class extends Date{{static now(){{return gio}}}};cuaSo.nhip();await nhip();return[a,lan]}})()"""
    assert _chay(tmp_path, js, {**_do(1, "cho_nguoi"), "goi": GOI}, may={**MAY_HOP, "ban": "cu"}) == [0, 1], "kết quả để mở qua đêm không được chặn bản mới mãi"


@can_node
def test_the_ghim_nam_nen_van_hoi_va_mo_ra_thi_hoi_ngay(tmp_path):
    """Thẻ đã ghim chỉ còn biểu tượng kèm số việc chờ: nằm nền mà thôi hỏi thì con số ấy sai."""
    js = f"""return(async()=>{{let mo=null;const them=cuaSo.document.addEventListener;{KHONG_MO}
const hoi=[],f=cuaSo.fetch;cuaSo.fetch=(d,o)=>{{if(d==='/trang-thai')hoi.push(1);return f(d,o)}};let gio=Date.now();cuaSo.Date=class extends Date{{static now(){{return gio}}}};
const dem=async()=>{{cuaSo.nhip();await nhip();return hoi.splice(0).length}};await dem();cuaSo.document.hidden=true;
const ra=[await dem()];gio+=31000;ra.push(await dem(),await dem());cuaSo.document.hidden=false;ra.push(await dem());return ra}})()"""
    assert _chay(tmp_path, js, _do(1, "agent_con_viec"), may=MAY_HOP) == [0, 1, 0, 1]


@can_node
def test_cong_tac_tu_mo_cung_may_ngay_tren_ban_do(tmp_path):
    """Bác sĩ 28/12/2026: «ghim bản đồ vào Chrome và đảm bảo bản đồ luôn được cập nhật»."""
    js = f"""return(async()=>{{{NHAN}const goi=[];const xemMay=()=>({{moi:co['bat-mo'].hidden,khung:co.bang.innerHTML,tin:co.tin?.textContent}}),ra=[xemMay()];
cuaSo.bam({{ban:'may'}});ra.push(xemMay());
cuaSo.fetch=async(d,o)=>{{if(o.body)goi.push([d,o.body]);return{{ok:tra!==null,json:async()=>tra?{{tu_mo:JSON.parse(o.body).bat}}:{{loi:'Chưa đổi gì'}}}}}};let tra=null;const doi=async()=>{{for(let i=0;i<9;i++)await new Promise(r=>setImmediate(r))}};
cuaSo.bam({{tuMo:'1'}});ra.push(co.tin.textContent);await doi();ra.push(xemMay());tra=1;cuaSo.bam({{tuMo:'1'}});await doi();ra.push(xemMay());cuaSo.bam({{tuMo:'0'}});await doi();ra.push(xemMay());
await nhan({{tu_mo:true}});ra.push(xemMay());return[ra,goi]}})()"""
    (dau, mo, cho, tu_choi, bat, tat, song), goi = _chay(tmp_path, js, _do(1, "agent_con_viec"), may={**MAY_HOP, "tu_mo": False})
    assert dau["moi"] is False and "Tự mở khi đăng nhập máy: đang tắt" in mo["khung"] and 'data-tu-mo="1">Bật tự mở</button>' in mo["khung"]
    for x in ("chọn «Ghim»", "địa chỉ không đổi", 'data-viec="do">Đo lại ngay', "có việc chờ bác sĩ", "mất kết nối"):
        assert x in mo["khung"], x
    assert "Bấm «Bật tự mở» ở hộp đó" in cho and tu_choi["tin"] == "Chưa đổi gì" and "đang tắt" in tu_choi["khung"] and tu_choi["moi"] is False, "chưa bấm hộp thì vẫn là đang tắt"
    assert "Đã bật" in bat["tin"] and bat["moi"] is True and "đang bật" in bat["khung"] and 'data-tu-mo="0">Tắt tự mở</button>' in bat["khung"]
    assert "Đã tắt" in tat["tin"] and tat["moi"] is False and song["moi"] is True and "đang bật" in song["khung"], "đổi ở nơi khác thì trang cũng theo"
    assert goi == [["/tu-mo", '{"bat":true}'], ["/tu-mo", '{"bat":true}'], ["/tu-mo", '{"bat":false}']]
    khac = "cuaSo.bam({ban:'may'});return[co['bat-mo'].hidden,co.bang.innerHTML]"
    an, chu = _chay(tmp_path, khac, _do(1, "agent_con_viec"), may={**MAY, "tu_mo": None})
    assert an is True and "data-tu-mo" not in chu and "Ghim" in chu, "máy không có launchd thì không mời bật thứ không bật được"
    an, chu = _chay(tmp_path, khac, _do(1, "agent_con_viec"))
    assert an is True and "ảnh chụp" in chu and "data-" not in chu.replace('data-di=""', "")


@can_node
def test_dang_doi_hop_cua_may_thi_trang_khong_tu_tai_lai(tmp_path):
    """Lộ ra khi tập dượt 28/12/2026: bản mới tới đúng lúc hộp đang chờ bấm, trang tải lại, bác sĩ không còn thấy lệnh đã xong hay chưa."""
    js = f"""return(async()=>{{{NHAN}let tai=0,xong;cuaSo.location.reload=()=>tai++;cuaSo.sessionStorage.setItem('ban-do-tai-lai','0');const cho=async()=>{{for(let i=0;i<9;i++)await new Promise(r=>setImmediate(r))}};
cuaSo.fetch=(d,o)=>new Promise(r=>xong=()=>r({{ok:true,json:async()=>({{tu_mo:true}})}}));cuaSo.bam({{tuMo:'1'}});await cho();await nhan({{ban:'moi',tu_mo:false}});const a=tai;xong();await cho();await nhan({{ban:'moi',tu_mo:true}});return[a,tai]}})()"""
    assert _chay(tmp_path, js, _do(1, "agent_con_viec"), may={**MAY_HOP, "tu_mo": False, "ban": "cu"}) == [0, 1]


# ── Phiếu bác sĩ điền ngay trên bản đồ (bác sĩ 28/12/2026: «Tất cả phải chi tiết và thực hiện tác vụ tại bản đồ») ──
G2 = {**GOI, "viec": [], "nhap_g2": True, "dau": "", "o_hoi": PB.o_g2("cross_sectional"), "ho_so": [{"tep": "exports/x/G2_A3.md [ab]", "ten": "Hồ sơ <đạo đức>"}]}
CHOT = {**GOI, "dau": "d9", "viec": [{"ten": "Chốt câu hỏi nghiên cứu", "noi_dung": ["a"], "doc": [{"tep": "p.md", "ten": "Phiếu"}], "tu_hoi": True}],
        "o_hoi": PB.o_chot([("G0 · Khả thi", "Phòng khám có đủ 200 người mỗi tháng"), ("G0 · Khả thi", "Có 2 người thu số liệu"), ("G1 · Thời gian", "Thu xong trong 6 tháng")], ["WHO ICTRP"])}
QD = {"nguoi_ky": "Chủ tịch Hội đồng", "hoi_dong": "Hội đồng A", "so": "12/QĐ-A", "ngay": "2026-12-01", "loai": "APPROVED", "de_cuong": "v1.1", "han": PB.CO_HAN, "den": "2099-12-01",
      "icf": PB.CO_ICF, "icf_ban": "v1.0", "tuyen": "RETROSPECTIVE_SECONDARY_DATA"}
DIEN = KHONG_MO + """const dien=(o,v)=>co.bang.nghe.input({target:{id:'o-'+o,value:v,closest:s=>s==='[data-o]'?{dataset:{o}}:null}}),o=()=>[...co.bang.innerHTML.matchAll(/data-o="(\\w+)"/g)].map(m=>m[1]),
bang=()=>co.bang.innerHTML,QD=%s;cuaSo.document.hidden=false;""" % json.dumps(QD, ensure_ascii=False)


@can_node
def test_quyet_dinh_hoi_dong_dien_mot_phieu_ngay_tren_trang(tmp_path):
    """Trước đó mười mấy hộp nối nhau, gõ sai một ô là làm lại từ đầu. Giờ nút dẫn tới phiếu; chỉ nút cuối phiếu mới gửi, và chỉ gửi ô đang hiện."""
    js = DIEN + """cuaSo.bam({ban:'cho'});const cho=bang(),nut0=co.dieu.innerHTML;cuaSo.bam({xac:'1'});const a=bang(),oa=o();await nhip();const chuaGui=di.length;
for(const[k,v]of Object.entries(QD))dien(k,v);dien('tuyen','PROSPECTIVE_NEW_PARTICIPANTS');const ob=o();dien('noi_dk','OSF');dien('tuyen',QD.tuyen);const oc=o();dien('so','');cuaSo.bam({xac:'phieu'});await nhip();const thieu=[co['loi-phieu'].textContent,di.length];
dien('so',' '+QD.so+' ');const con=co['loi-phieu'].textContent;cuaSo.bam({xac:'phieu'});await nhip();return{cho,nut:nut0,a,oa,ob,oc,chuaGui,thieu,con,di,sau:bang()}"""
    r = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(2, "cho_nguoi"), "goi": G2}, may=MAY_HOP)
    assert "Hồ sơ đã đủ để nộp Hội đồng Đạo đức" in r["cho"] and "Nộp Hội đồng, nhập quyết định" in r["nut"] and 'data-xac="1">Nhập quyết định của Hội đồng</button>' in r["cho"]
    assert "Hồ sơ &#60;đạo đức&#62;" in r["cho"] and 'data-doc="exports/x/G2_A3.md [ab]"' in r["cho"] and "data-thu-muc" in r["cho"], "mang hồ sơ đi nộp thì phải mở được ngay từ gói"
    assert "<h2>Quyết định của Hội đồng Đạo đức</h2>" in r["a"] and r["chuaGui"] == 0, "bấm nút của gói chỉ mở phiếu"
    assert r["oa"] == ["nguoi_ky", "hoi_dong", "so", "ngay", "loai", "de_cuong", "han", "icf", "tuyen", "pham_vi"] and "Còn 9 ô chưa điền." in r["a"]
    assert {"den", "icf_ban", "noi_dk", "ma_dk", "ngay_dk"} <= set(r["ob"]) and "noi_dk" not in r["oc"], "ô phụ chỉ hiện khi lựa chọn cần tới nó"
    assert r["thieu"] == ["Chưa điền ô «Số quyết định».", 0] and r["con"].startswith("Đã điền đủ.") and "gõ KY THAT" in r["con"]
    (duong, than), = r["di"]
    assert duong == "/xac-thuc" and than == {"study": "x", "dau": "", "dien": QD}, "không gửi ô của lựa chọn đã bỏ, không gửi lời đồng ý nào"
    assert PB.loi_phieu(PB.o_g2("cross_sectional"), than["dien"], "2026-12-28") == "" and "<h2>Việc chờ bác sĩ</h2>" in r["sau"]


@can_node
def test_ghi_phieu_thi_thay_dung_thu_tu_va_ghi_xong_thi_het_nhap(tmp_path):
    js = DIEN + """cuaSo.bam({ban:'phieu'});for(const[k,v]of Object.entries(QD))dien(k,v);cuaSo.bam({xac:'phieu'});await nhip();
await toi({b:'san_sang',phieu:'g2',muc:['Ghi quyết định','Khoá sổ']},{b:'kiem'});const a=xt(),da=dong();await toi({b:'hoi'},{b:'hop',chu:'Đúng thì gõ'});const b=xt(),db=dong(),canh=tua(8);
await toi({b:'hop_xong'},{b:'ghi',i:1,n:2,ten:'Ghi quyết định'});const c=xt(),dc=dong(),cc=tua(3);await toi({b:'ghi',i:2,n:2,ten:'Khoá sổ'});await het({b:'xong',n:2},0);const e=xt(),ce=tua(40);cuaSo.bam({dongXt:'1'});cuaSo.bam({ban:'phieu'});return{a,da,b,db,canh:canh.noi,c,dc,cc,e,ce,de:dong(),lai:bang()}"""
    r = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(2, "cho_nguoi"), "goi": G2}, may=MAY_HOP)
    assert r["da"] == ["dang", "", "", ""] and "Đang so lại hồ sơ" in r["a"]["chu"] and "Chừng một phút nữa một hộp hiện" in r["a"]["chu"], "máy so lại trước, rồi mới hỏi"
    assert r["db"] == ["xong", "dang", "", ""] and "đúng thì gõ KY THAT vào hộp" in r["b"]["chu"] and "DONG-Y" not in r["b"]["chu"] and any("chờ gõ KY THAT" in x for x in r["canh"])
    assert r["dc"] == ["xong", "xong", "dang", ""] and "Đang ghi quyết định của Hội đồng" in r["c"]["chu"]
    assert "Đã ghi quyết định của Hội đồng" in r["e"]["chu"] and r["de"] == ["xong"] * 4 and "Còn 9 ô chưa điền." in r["lai"], "ghi xong thì bỏ bản nháp"
    assert any("Đang ghi quyết định của Hội đồng, mục 1 trên 2: Ghi quyết định" in x for x in r["cc"]["ke"]), "cảnh 3D gọi đúng tên thứ đang ghi"
    assert r["ce"]["cau"].endswith("Quyết định của Hội đồng đã vào hồ sơ. Máy đang đo lại để hiện bước kế tiếp")
    assert "xác thực" not in " ".join(r["cc"]["ke"] + r["ce"]["ke"]), "phiếu của Hội đồng không phải là lời xác thực"


@can_node
def test_dong_hop_thi_phieu_con_nguyen_de_sua(tmp_path):
    js = DIEN + """cuaSo.bam({ban:'phieu'});for(const[k,v]of Object.entries(QD))dien(k,v);cuaSo.bam({xac:'phieu'});await nhip();
await toi({b:'san_sang',phieu:'g2',muc:['Ghi','Khoá']},{b:'kiem'},{b:'hoi'},{b:'hop',chu:'x'},{b:'hop_xong'});await het({b:'thoi',chu:'Hộp đã đóng, nên chưa ghi gì.'},1);const a=xt(),n=nut();cuaSo.bam({xac:'1'});return[a,n,bang(),di.length]"""
    a, nut, lai, gui = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(2, "cho_nguoi"), "goi": G2}, may=MAY_HOP)
    assert "Chưa ghi" in a["chu"] and nut == ["Mở lại phiếu", "Đóng"] and gui == 1
    assert 'value="12/QĐ-A"' in lai and 'value="2099-12-01"' in lai and "Đã điền đủ." in lai and re.search(r'value="APPROVED" checked', lai)


@can_node
def test_chot_de_tai_moi_tra_loi_tung_cau_va_cau_sai_thi_tra_ve_soan_lai(tmp_path):
    js = DIEN + """cuaSo.bam({ban:'cho'});const cho=bang(),nut0=co.dieu.innerHTML;cuaSo.bam({xac:'1'});const a=bang();dien('cau_1','dung');dien('cau_2','sai');dien('cau_3','dung');dien('tra_1','2026-12-20');const s=bang();
co.bang.nghe.input({target:{id:'ghi-sai',value:'Chỉ có 1 người.',closest:()=>null}});cuaSo.bam({soanLai:'1'});await nhip();const giao=di.splice(0);
cuaSo.bam({ban:'phieu'});const moi=bang();for(const k of['cau_1','cau_2','cau_3'])dien(k,'dung');dien('tra_1','2026-12-20');cuaSo.bam({xac:'phieu'});await nhip();return{cho,nut:nut0,a,s,giao,moi,di}"""
    r = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(0, "cho_nguoi"), "goi": CHOT}, may=MAY_HOP)
    assert "Đề tài mới chờ bác sĩ chốt" in r["cho"] and "Điền phiếu chốt" in r["cho"] and "Chốt câu hỏi, đề cương" in r["nut"] and "DONG-Y" not in r["cho"]
    assert r["a"].count("<h3>G0 · Khả thi</h3>") == 1 and "<h3>G1 · Thời gian</h3>" in r["a"] and r["a"].count("<span>Đúng</span>") == 3 and "trialsearch.who.int" in r["a"]
    assert "1 câu bác sĩ trả lời là sai" in r["s"] and 'data-xac="phieu"' not in r["s"] and "data-soan-lai" in r["s"], "có câu sai thì không còn nút chốt"
    (duong, than), = r["giao"]
    assert duong == "/giao" and than["agent"] == B.DIEU_PHOI_TONG and "CHỖ SAI\n- [G0 · Khả thi] Có 2 người thu số liệu\n" in than["loi"] and "Chỉ có 1 người." in than["loi"]
    assert "giữ nguyên\n- [G0 · Khả thi] Phòng khám có đủ 200 người mỗi tháng\n- [G1 · Thời gian] Thu xong trong 6 tháng" in than["loi"]
    assert "Còn 4 ô chưa điền." in r["moi"], "đã trả về soạn lại thì phiếu sau điền từ đầu"
    assert r["di"] == [["/xac-thuc", {"study": "x", "dau": "d9", "dien": {"cau_1": "dung", "cau_2": "dung", "cau_3": "dung", "tra_1": "2026-12-20"}}]]


@can_node
def test_cau_hoi_doi_thi_khong_mang_loi_tra_loi_cu_sang(tmp_path):
    """Đề xuất soạn lại thì câu số 1 đã là câu khác. Giữ chữ «đúng» của câu cũ là bác sĩ xác nhận một điều chưa đọc."""
    khac = {**CHOT, "o_hoi": PB.o_chot([("G0 · Khả thi", "Phòng khám có đủ 900 người mỗi tháng")], ["WHO ICTRP"])}
    js = DIEN + "cuaSo.bam({ban:'phieu'});dien('cau_1','dung');const a=bang();tt={do:{x:" + json.dumps({**_do(0, "cho_nguoi"), "do_luc": "2026-12-28T20:00+07:00", "goi": khac}, ensure_ascii=False) + "}};cuaSo.nhip();await nhip();return[a,bang()]"
    a, b = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(0, "cho_nguoi"), "goi": CHOT}, may=MAY_HOP)
    assert 'value="dung" checked' in a and "900 người" in b and "checked" not in b and "Còn 2 ô chưa điền." in b


@can_node
def test_dang_dien_phieu_thi_khong_tu_tai_lai_va_tai_lai_thi_con_nguyen(tmp_path):
    js = f"""return(async()=>{{{CHUA_TAI_LAI}{DIEN.replace(KHONG_MO, "")}cuaSo.bam({{ban:'phieu'}});dien('so','12/QĐ-A');tt={{ban:'moi'}};cuaSo.nhip();await nhip();const a=lan,gio=Date.now()+7e5;
cuaSo.Date=class extends Date{{static now(){{return gio}}}};cuaSo.nhip();await nhip();return[a,lan,cuaSo.sessionStorage.getItem('ban-do-nhap')]}})()"""
    do = {**_do(2, "cho_nguoi"), "goi": G2}
    a, b, nhap = _chay(tmp_path, js, do, may={**MAY_HOP, "ban": "cu"})
    assert (a, b) == (0, 1), "đang điền thì không cắt ngang; bỏ đó hơn mười phút thì vẫn nhận được bản mới"
    con = _chay(tmp_path, "return co.bang.innerHTML", do, may=MAY_HOP, kho={"ban-do-nhap": nhap})
    assert "<h2>Quyết định của Hội đồng Đạo đức</h2>" in con and 'value="12/QĐ-A"' in con and "Còn 8 ô chưa điền." in con


@can_node
def test_cau_chot_cho_thay_de_xuat_dang_ghi_gi_va_doc_thang_phieu(tmp_path):
    """Nhìn tận mắt 28/12/2026: phiếu hỏi «đúng thực tế không» mà không cho thấy điều đang được hỏi, bác sĩ phải mở phiếu dài ra dò."""
    ghi = {"Phòng khám có đủ 200 người mỗi tháng": "Đạt: <b>220</b> người<br>mỗi tháng", "COMET": "chưa có bộ kết cục cốt lõi"}
    g = {**CHOT, "o_hoi": PB.o_chot([("G0 · Khả thi", "Phòng khám có đủ 200 người mỗi tháng"), ("G1 · Thời gian", "Thu xong trong 6 tháng")], ["WHO ICTRP", "COMET"], ghi)}
    doi = {**g, "o_hoi": [{**o, **({"ghi": "Đạt: 90 người"} if o["khoa"] == "cau_1" else {})} for o in g["o_hoi"]]}
    js = DIEN + "cuaSo.bam({ban:'cho'});const cho=bang();cuaSo.bam({xac:'1'});dien('cau_1','dung');const a=bang();tt={do:{x:" + json.dumps(
        {**_do(0, "cho_nguoi"), "do_luc": "2026-12-28T20:00+07:00", "goi": doi}, ensure_ascii=False) + "}};cuaSo.nhip();await nhip();return[cho,a,bang()]"
    cho, a, b = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(0, "cho_nguoi"), "goi": g}, may=MAY_HOP)
    assert 'data-doc="p.md">Đọc phiếu</button>' in cho and "Đọc thẩm định" in cho and 'data-doc="p.md">Đọc phiếu</button> trước' in a, "nút «Đọc phiếu» mở đúng tệp phiếu"
    assert a.count("Đề xuất đang ghi:") == 2 and "&#60;b&#62;220&#60;/b&#62; người\nmỗi tháng" in a and "chưa có bộ kết cục cốt lõi" in a and a.count("đừng ghi ngày") == 2
    assert "checked" in a and "90 người" in b and "checked" not in b, "đề xuất đổi giá trị thì lời «đúng» cũ không còn nghĩa, dù câu hỏi giữ nguyên chữ"


@can_node
def test_khung_doc_quay_lai_dung_cho_dang_doc_do(tmp_path):
    """Đọc gói, mở tài liệu, từ đó bấm sang tài liệu khác: lùi từng bước về đúng chỗ đang đọc dở. Đóng khung là bắt đầu lại."""
    js = """const $=i=>cuaSo.document.getElementById(i),o=$('doc'),chu=$('doc-chu'),ra=[],kho={A:{ten:'A',noi_dung:'sang [B](b.md) ![h](h.png)',lien:{'b.md':'B.md'},anh:{'h.png':'data:image/png;base64,AA'}},B:{ten:'B',noi_dung:'chữ B',lien:{}}};
o.showModal=()=>{o.open=true};o.close=()=>{o.open=false};let giu=null;
cuaSo.fetch=async d=>{const t=new URL('http://x'+d).searchParams.get('tep')?.[0];if(t==='A'&&giu)await giu;return{ok:t!=='C',json:async()=>t==='C'?{loi:'Không thấy tệp này.'}:{...kho[t],sua_luc:'2026-12-29T02:00+07:00',word:''}}};
const bam=async(d,y=0)=>{chu.scrollTop=y;cuaSo.bam(d);for(let i=0;i<9;i++)await new Promise(r=>setTimeout(r,0));ra.push([$('doc-ten').textContent,chu.scrollTop,$('doc-lui').hidden?'':$('doc-lui').textContent])};
await bam({docGoi:'1'});await bam({doc:'A.md'},300);const nut=chu.innerHTML;await bam({doc:'B.md'},420);await bam({doc:'C.md'},50);await bam({docLui:'1'});await bam({docLui:'1'});await bam({docLui:'1'});
await bam({doc:'A.md'},10);o.close();await bam({doc:'B.md'});await bam({doc:'B.md'},90);
let tha;giu=new Promise(r=>tha=r);cuaSo.bam({doc:'A.md'});await bam({docLui:'1'});tha();giu=null;await bam({});return[nut,ra]"""
    nut, ra = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(1, "cho_nguoi"), "goi": GOI}, may=MAY)
    assert 'data-doc="B.md">B</button>' in nut and '<img src="data:image/png;base64,AA"' in nut
    goi = "Gói chờ bác sĩ xác thực"
    assert ra == [[goi, 0, ""], ["A", 0, "← Về gói"], ["B", 0, "← Quay lại"], ["Không mở được tài liệu này", 50, "← Quay lại"], ["B", 50, "← Quay lại"], ["A", 420, "← Về gói"],
                  [goi, 300, ""], ["A", 0, "← Về gói"], ["B", 0, ""], ["B", 0, ""], ["B", 0, ""], ["B", 0, ""]], ra


@can_node
def test_van_ban_hoi_dong_khac_ho_so_thi_giao_sua_ho_so(tmp_path):
    """Công cụ ký so phiên bản từng chữ: gõ «v1.0» khi hồ sơ ghi «1.0» là bị từ chối (tập dượt 28/12/2026). Nay chọn theo hồ sơ; khác thì có đường đi tiếp."""
    g = {**G2, "o_hoi": PB.o_g2("cross_sectional", {"de_cuong": "1.0", "icf_ban": "1.0"})}
    q = json.dumps({**QD, "de_cuong": "1.0", "icf_ban": "1.0"}, ensure_ascii=False)
    js = DIEN + f"const Q={q};" + """cuaSo.bam({ban:'phieu'});for(const[k,v]of Object.entries(Q))dien(k,v);const a=bang();dien('de_cuong','sai');const s=bang();co.bang.nghe.input({target:{id:'ghi-sai',value:'Văn bản ghi 1.2.',closest:()=>null}});
cuaSo.bam({soanLai:'1'});await nhip();const giao=di.splice(0);cuaSo.bam({ban:'phieu'});return[a,s,giao,bang()]"""
    a, s, giao, lai = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(2, "cho_nguoi"), "goi": g}, may=MAY_HOP)
    assert "Đã điền đủ." in a and a.count("1.0, đúng bản trong hồ sơ nộp") == 2 and a.count("Phiên bản khác") == 2
    assert "Văn bản của Hội đồng khác với hồ sơ đang có" in s and 'data-xac="phieu"' not in s and "Giao điều phối tổng sửa hồ sơ" in s
    assert "- Phiên bản đề cương được duyệt: hồ sơ đang ghi «1.0»" in giao[0][1]["loi"] and "Văn bản ghi 1.2." in giao[0][1]["loi"] and "soạn lại phiếu chốt" not in giao[0][1]["loi"]
    assert "Còn 1 ô chưa điền." in lai and 'value="12/QĐ-A"' in lai, "hồ sơ sửa xong thì chỉ trả lời lại đúng chỗ khác"


@can_node
def test_phien_ban_da_chon_ma_ho_so_sang_ban_khac_thi_hoi_lai(tmp_path):
    cu, moi = ({**G2, "o_hoi": PB.o_g2("cross_sectional", {"de_cuong": v})} for v in ("1.0", "1.1"))
    js = DIEN + "cuaSo.bam({ban:'phieu'});for(const[k,v]of Object.entries(QD))dien(k,v);dien('de_cuong','1.0');const a=bang();tt={do:{x:" + json.dumps(
        {**_do(2, "cho_nguoi"), "do_luc": "2026-12-28T20:00+07:00", "goi": moi}, ensure_ascii=False) + "}};cuaSo.nhip();await nhip();return[a,bang()]"
    a, b = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(2, "cho_nguoi"), "goi": cu}, may=MAY_HOP)
    assert "Đã điền đủ." in a and "1.1, đúng bản trong hồ sơ nộp" in b and "Còn 1 ô chưa điền." in b


@can_node
def test_dang_dien_hay_giao_viec_thi_khung_viec_chiem_tron_cot(tmp_path):
    js = KHONG_MO + "const k=()=>cuaSo.document.body.dataset.khung,r=[k()];for(const b of['cho','phieu','giao','may']){cuaSo.bam({ban:b});r.push(k())}cuaSo.bam({di:''});r.push(k());return r"
    assert _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(2, "cho_nguoi"), "goi": G2}, may=MAY_HOP) == ["", "cho", "phieu", "giao", "may", ""]
    mau = (Path(B.__file__).parent / "ban_do_3d_nghien_cuu.mau.html").read_text(encoding="utf-8")
    assert "#dieu .lenh-that{flex-wrap:wrap" in mau, "khung hẹp: nút xác thực xuống hàng, không tràn ra ngoài mép phải"
    assert "[data-khung=phieu] #vong,[data-khung=giao] #vong{display:none}" in mau and ".cau .o-nhap{display:block" in mau, "ô nhập nằm dưới nhãn, không ép nhãn thành cột hẹp"


def _roi(a, b):
    """Hai nhãn [mã, x, y, rộng, cao] không chạm nhau."""
    return a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1] or a[2] + a[4] <= b[2] or b[2] + b[4] <= a[2]


@can_node
@pytest.mark.parametrize("rong,cao", [(590, 700), (1000, 700), (810, 540), (380, 430)])
def test_nhan_dang_noi_viec_khong_de_len_nhau(tmp_path, rong, cao):
    """Nhìn tận mắt 28/12/2026: «Hội đồng Đạo đức» đè lên nửa nhãn «Chủ nhiệm đề tài: chờ nộp hồ sơ, rồi nhập quyết định»."""
    js = "cuaSo.document.hidden=false;cuaSo.document.hien.forEach(f=>f());let t=1e6;return[{},{di:'nguoi:PI'},{di:'giam-khao-cong'},{di:'G2'},{di:''}].map(d=>{if(d.di!==undefined)cuaSo.bam(d);for(let i=0;i<80;i++)cuaSo.khung(t+=16);return B.nhan()})"
    cu = GIA
    try:
        globals()["GIA"] = cu.replace("clientWidth:1000,clientHeight:700,offsetWidth:90,offsetHeight:30", f"clientWidth:{rong},clientHeight:{cao},offsetWidth:150,offsetHeight:40")
        assert GIA != cu
        mep = []
        for do in ({**_do(2, "cho_nguoi"), "goi": G2}, {**_do(8, "cho_nguoi"), "goi": None}, {**_do(4, "cho_nguoi"), "goi": GOI}):
            for lan in _chay(tmp_path, js, do, may=MAY_HOP):
                nguoi = [x for x in lan if not re.fullmatch(r"G\d+", x[0])]
                assert nguoi, lan
                for i, a in enumerate(nguoi):
                    assert a[1] >= 0 and a[1] + a[3] <= rong and a[2] >= 0 and a[2] + a[4] <= cao, (a, "nhãn ra ngoài khung")
                    for b in nguoi[i + 1:]:
                        assert _roi(a, b), (a, b)
                # phóng to vào giữa phòng thì bàn ở mép khung bị đẩy tên vào trong: được nằm sát mép, không được đè lên tên cổng bên cạnh
                cong = [x for x in lan if x not in nguoi]
                sat = [a for a in cong if a[1] <= 4 or a[1] + a[3] >= rong - 4] if rong >= 800 else []  # khung hẹp thì cỡ nhãn giả ở đây rộng hơn thật
                mep += sat
                assert all(_roi(a, b) for a in sat for b in cong if a is not b), cong
        assert mep or rong < 800, "không lần nào có tên cổng sát mép thì bài này không thử được gì"
    finally:
        globals()["GIA"] = cu


@can_node
def test_phong_nam_giua_vung_trong_va_nhan_khong_roi_xuong_hang_nut(tmp_path):
    """Nhìn tận mắt 28/12/2026 ở khung hẹp: hàng nút cao lên thì nhãn «Chủ nhiệm đề tài» đè đúng lên nút «Giao việc»."""
    js = KHONG_MO + """cuaSo.document.hidden=false;cuaSo.document.hien.forEach(f=>f());let t=1e6;const xem=()=>{for(let i=0;i<80;i++)cuaSo.khung(t+=16);return B.nhan()},r=[xem()];
co.dieu.offsetHeight=220;tt={do:{x:MOI}};cuaSo.nhip();await nhip();r.push(xem());cuaSo.bam({di:'nguoi:PI'});xem();const gan=xem();co.dieu.offsetHeight=30;tt={do:{x:CU}};cuaSo.nhip();await nhip();return[...r,gan,xem()]""".replace(
        "MOI", json.dumps({**_do(2, "cho_nguoi"), "do_luc": "2026-12-28T20:00+07:00", "goi": G2}, ensure_ascii=False)).replace("CU}", json.dumps({**_do(2, "agent_con_viec"), "do_luc": "2026-12-28T20:09+07:00", "goi": None}, ensure_ascii=False) + "}")
    thap, cao, gan, sau = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(2, "agent_con_viec"), "goi": None}, may=MAY_HOP)
    for nhan, tren, duoi in ((thap, 48, 650), (cao, 48, 460)):  # khung 1000 × 700; hàng nút cao 30 rồi 220
        cong = [x for x in nhan if re.fullmatch(r"G\d+", x[0])]
        assert len(cong) == 11 and all(x[2] >= tren - 10 and x[2] + x[4] <= duoi + 12 for x in nhan), (nhan, "nhãn không được chồng câu kể hay hàng nút")
        giua = (min(x[2] for x in cong) + max(x[2] + x[4] for x in cong)) / 2
        assert abs(giua - (tren + duoi) / 2) < 60, ("phòng đứng đúng giữa vùng trống, không dồn xuống dưới", giua)
    be_ngang = [max(x[1] for x in ds if x[0].startswith("G")) - min(x[1] for x in ds if x[0].startswith("G")) for ds in (thap, cao, gan, sau)]
    assert be_ngang[1] < be_ngang[0] - 20, ("vùng trống thấp đi thì lùi ra cho cả phòng lọt vào, không để mép dưới nằm sau hàng nút", be_ngang)
    assert be_ngang[2] == be_ngang[3], "bác sĩ đang nhìn gần một chỗ thì hàng nút đổi cũng không kéo về toàn cảnh"


@can_node
@pytest.mark.parametrize("rong,cao,ke,nut,nguoi,cong,xuong", [(351, 536, 62, 154, 190, 36, True), (830, 540, 40, 92, 230, 60, True), (351, 536, 62, 154, 190, 190, False)])
def test_nhan_bi_de_thi_doi_xuong_het_cho_moi_doi_len_va_khong_cham_hang_nut(tmp_path, rong, cao, ke, nut, nguoi, cong, xuong):
    """Hai ca đầu đúng cỡ thật (khung hẹp cỡ điện thoại, máy tính nhỏ): nhãn dời xuống, khỏi che người ngồi bàn. Ca sau tên cổng choán hết chỗ bên dưới."""
    js = f"""cuaSo.document.hidden=false;cuaSo.document.hien.forEach(f=>f());co.ke.offsetHeight={ke};co.dieu.offsetHeight={nut};cuaSo.bam({{lam:'canh'}});let t=1e6;for(let i=0;i<80;i++)cuaSo.khung(t+=16);return B.nhan()"""
    cu = GIA
    try:
        globals()["GIA"] = cu.replace("clientWidth:1000,clientHeight:700,offsetWidth:90,offsetHeight:30",
                                      f"clientWidth:{rong},clientHeight:{cao},get offsetWidth(){{return this.className==='bc'?{cong}:{nguoi}}},offsetHeight:42")
        assert GIA != cu
        nhan = {x[0]: x for x in _chay(tmp_path, js, {**_do(2, "cho_nguoi"), "goi": G2}, may=MAY_HOP)}
    finally:
        globals()["GIA"] = cu
    pi, irb = nhan["nguoi:PI"], nhan["nguoi:IRB"]
    assert _roi(pi, irb) and all(x[2] + x[4] <= cao - nut - 8 for x in (pi, irb)), (pi, irb)
    assert (pi[2] > irb[2]) == xuong, (pi, irb)


@can_node
def test_cong_cu_tu_choi_thi_ly_do_o_ngay_tren_the_va_do_lai_xong_thi_noi_xong(tmp_path):
    js = XT + """v={...v,ly_do:'TỪ CHỐI ký G2: chưa đủ\\n- thiếu <số>',het:1};await het({b:'tu_choi',ten:'Ghi'},1,'dài dòng');const a=xt();return a"""
    a = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(1, "cho_nguoi"), "goi": GOI}, may=MAY_HOP)
    assert "<b>Công cụ nói:</b> TỪ CHỐI ký G2: chưa đủ\n- thiếu &" in a["chu"] and a["chu"].index("Công cụ nói") < a["chu"].index("Lời của công cụ")
    js = XT + """await toi({b:'hoi'},{b:'kiem'});v={...v,het:Date.parse('2026-12-28T20:00:30+07:00')/1000};await het({b:'xong',n:2},0);tt={doi:['x']};cuaSo.nhip();await nhip();const b=xt().chu;
tt={do:{x:%s}};cuaSo.nhip();await nhip();return[b,xt().chu]""" % json.dumps({**_do(4, "agent_con_viec"), "do_luc": "2026-12-28T20:03+07:00", "goi": None}, ensure_ascii=False)
    # số đo ghi tới phút: đo ngay trước lúc ghi thì cùng phút 20:00, chỉ dấu «đã đổi» cho biết đó là số cũ
    b, c = _chay(tmp_path, f"return(async()=>{{{js}}})()", {**_do(1, "cho_nguoi"), "do_luc": "2026-12-28T20:00+07:00", "goi": GOI}, may=MAY_HOP)
    assert "Máy đang đo lại" in b and "Máy đã đo lại đề tài" in c and "Máy đang đo lại" not in c


@can_node
def test_may_khong_co_hop_thi_phieu_nhuong_cho_cua_so_cua_nut(tmp_path):
    js = f"return(async()=>{{{KHONG_MO}cuaSo.bam({{ban:'cho'}});const a=co.bang.innerHTML;cuaSo.bam({{xac:'1'}});await nhip();cuaSo.bam({{ban:'phieu'}});return[a,di,co.bang.innerHTML]}})()"
    a, di, b = _chay(tmp_path, js, {**_do(2, "cho_nguoi"), "goi": G2}, may=MAY)
    assert "Cửa sổ hỏi lần lượt từng ô" in a and di == [["/xac-thuc", {"study": "x", "dau": ""}]] and "data-o=" not in b


@can_node
def test_mo_de_tai_moi_chi_co_khi_may_chu_dang_chay(tmp_path):
    assert "Mở đề tài mới…" in _chay(tmp_path, "return co['de-tai'].innerHTML", may=MAY) and "Mở đề tài mới" not in _chay(tmp_path, "return co['de-tai'].innerHTML")


@can_node
def test_viec_that_hong_giua_chung_thi_ho_so_ve_ban_va_khong_bao_xong(tmp_path):
    js = """
tua(.5);B.song('G1');const T='dieu-phoi-nghien-cuu';B.suKien({loai:'giao',ai:T,den:'dieu-phoi-g1',chu:'Làm'});const a=tua(40);B.hetSong('hong');const b=tua(60);return{a,b}"""
    r = _chay(tmp_path, js, _do(1, "agent_con_viec"))
    assert r["a"]["vg"][1] == 3 and r["b"]["vg"][1] == 4 and r["b"]["xong"]
    assert not any("nguoi:" in x for x in r["b"]["gap"]), "việc hỏng thì không trình chủ nhiệm như đã xong"


@can_node
def test_chi_xem_cau_truc_van_chay_het_chuoi(tmp_path):
    a, r = _chay(tmp_path, "const a={...B.tua(1),soDo:co['so-do'].innerHTML,loi:co['loi-buoc'].innerHTML};B.dien(null);return[a,tua()]", co_de_tai=False)
    _yen(r)
    assert a["hien"] is r["hien"] is False and "Một vòng" in a["soDo"] and "cho mỗi cổng" in a["soDo"] and "Bấm một cổng" in a["loi"], "không gắn đề tài nào thì không bày hồ sơ giả"
    assert {b[0] for b in r["buoc"]} == {f"G{i}" for i in range(11)}


# ── Trung thực (bác sĩ 28/12/2026: «không gian bản đồ thể hiện sự sắc nét và trung thực») ──
NHAN_NGUOI = "Object.fromEntries(B.nguoi().filter(x=>x[3]).map(x=>[x[0],[x[3],x[6]]]))"
T_ = B.DIEU_PHOI_TONG


@can_node
def test_mo_ra_la_trang_thai_that_khong_ai_di_lai_hay_go_may(tmp_path):
    """Trước đó trang tự diễn một vòng ngay khi mở: người đi lại, gõ máy trong khi không có việc nào chạy."""
    r = _chay(tmp_path, "return{t:B.tua(5),mp:B.moPhong(),lop:co.san.classList.contains('mo-phong'),nguoi:B.nguoi(),cau:co.ke.textContent}", _do(3, "cho_tham_dinh"))
    assert r["t"]["giay"] == 0 and r["t"]["xong"] and r["mp"] is False and r["lop"] is False
    assert not any(x[1] or x[7] for x in r["nguoi"]), "không ai đi, không ai gõ máy khi không có việc đang chạy"
    assert r["cau"].startswith("Hồ sơ G3 đang ở bước 4") and r["t"]["hien"] is True


@can_node
@pytest.mark.parametrize("do,hoi,nhan", [
    ({**_do(1, "cho_nguoi"), "goi": GOI}, [CAU], {"nguoi:PI": ["chờ xác thực 2 mục, trả lời 1 câu", "treo"]}),
    (_do(1, "cho_quyet"), [CAU], {"nguoi:PI": ["chờ trả lời 1 câu", "treo"]}),
    (_do(3, "agent_con_viec", agent_con_viec=[{"id": "a", "agent": "x"}, {"id": "b", "agent": "x"}]), [], {"dieu-phoi-g3": ["còn 2 việc, chưa chạy", "con"]}),
    (_do(3, "cho_tham_dinh"), [], {T_: ["còn thẩm định, chưa chạy", "con"]}),
    ({**_do(2, "cho_nguoi"), "goi": {**GOI, "viec": [], "nhap_g2": True}}, [], {"nguoi:PI": ["chờ nộp hồ sơ, rồi nhập quyết định", "treo"], "nguoi:IRB": ["chưa có quyết định", "con"]}),
    (_do(8, "cho_nguoi"), [], {"nguoi:INDEPENDENT_PEER_REVIEWER": ["chờ người này trả lời", "treo"]}),
    (_do(4, "khong_do"), [], {}), (None, [], {}), (_do(None, ""), [], {}),
])
def test_ai_dang_phai_lam_gi_ghi_ngay_tren_dau_nguoi_do(tmp_path, do, hoi, nhan):
    assert _chay(tmp_path, f"return {NHAN_NGUOI}", do, may=MAY_HOP, hoi=hoi) == nhan


@can_node
def test_bam_mot_cong_thi_ho_so_van_nam_cho_that(tmp_path):
    js = """const a=B.tua(1);cuaSo.bam({di:'G7'});const b={...B.tua(1),cau:co.ke.textContent,nhan:NHAN,mp:B.moPhong(),bang:co.bang.innerHTML};cuaSo.bam({di:''});return[a,b,B.tua(1)]""".replace("NHAN", NHAN_NGUOI)
    a, b, c = _chay(tmp_path, js, _do(3, "cho_tham_dinh"))
    assert a["vg"] == c["vg"] == ["G3", 4, 4] and b["vg"] == ["G7", 0, 0], "sàn và sơ đồ chuyển sang cổng đang xem"
    assert a["hoSo"] == b["hoSo"] == c["hoSo"] and b["hien"] and b["mp"] is False, "hồ sơ thật không chạy theo cú bấm"
    assert b["cau"].startswith("G7 chưa bắt đầu") and b["nhan"] == {T_: ["còn thẩm định, chưa chạy", "con"]} and "<h2>G7." in b["bang"]


@can_node
def test_mo_phong_chi_khi_bam_co_khung_rieng_va_nut_ve_trang_thai_that(tmp_path):
    js = r"""const nut=()=>[...co.dieu.innerHTML.matchAll(/>([^<>]+)<\/button>/g)].map(m=>m[1]),xem=()=>({mp:co.san.classList.contains('mo-phong'),ke:co.ke.classList.contains('mp'),cau:co.ke.textContent,nut:nut()});
const a=B.tua(1);cuaSo.bam({lam:'mot'});const s=xem();tua(3);cuaSo.bam({lam:'dung'});const d=xem();cuaSo.bam({lam:'that'});const t=B.tua(5);return{a,s,d,k:xem(),t,nhan:NHAN}""".replace("NHAN", NHAN_NGUOI)
    r = _chay(tmp_path, js, {**_do(3, "cho_nguoi"), "goi": GOI}, may=MAY_HOP)
    assert r["s"]["mp"] and r["s"]["ke"] and r["s"]["cau"].startswith("Mô phỏng. ")
    assert r["s"]["nut"] == ["Giao việc", "Xác thực gói 2 mục", "Tạm dừng", "Nhanh gấp ba", "Về trạng thái thật", "Đi theo hồ sơ", "Toàn cảnh", "Nhìn từ trên"], "lệnh thật vẫn bấm được giữa lúc mô phỏng"
    assert "Chạy tiếp" in r["d"]["nut"] and r["d"]["mp"], "tạm dừng thì vẫn là mô phỏng"
    assert not r["k"]["mp"] and not r["k"]["ke"] and not r["k"]["cau"].startswith("Mô phỏng") and "Mô phỏng một vòng" in r["k"]["nut"]
    assert r["t"]["giay"] == 0 and r["t"]["hoSo"] == r["a"]["hoSo"] and r["t"]["vg"] == r["a"]["vg"] and r["nhan"] == {"nguoi:PI": ["chờ xác thực 2 mục", "treo"]}


@can_node
def test_bang_tuong_chep_dung_so_do_ca_khi_dang_mo_phong(tmp_path):
    js = "const a=[...cuaSo.chuVe];cuaSo.chuVe.length=0;B.dien('G3');tua();return[a,[...cuaSo.chuVe]]"
    a, sau = _chay(tmp_path, js, _do(3, "cho_tham_dinh"))
    for x in ("3/11", "cổng đã khoá", "Đang mở: G3 Cỡ mẫu, biến số", "Chờ thẩm định, đạt 2 trên 3 tiêu chí", "Chưa tới (7)", "Đang làm (1)", "Đã khoá (3)", "Một cổng", "đi sáu bước", "1. Giao việc", "6. Khoá"):
        assert x in a, (x, a[:60])
    assert any(x.startswith("Đo lúc ") for x in a)
    assert "4/11" not in sau and "Đã khoá (4)" not in sau, "mô phỏng khoá xong G3 thì số trên tường vẫn là số đo thật"
    chua = _chay(tmp_path, "return cuaSo.chuVe", None)
    assert "?" in chua and "chưa đo được" in chua and "0/11" not in chua, "chưa đo thì không ghi 0"
    khong = _chay(tmp_path, "return cuaSo.chuVe", co_de_tai=False)
    assert "11" in khong and "Chọn một đề tài để xem tiến độ thật" in khong


@can_node
def test_dong_ho_va_troi_ngoai_cua_so_theo_gio_may(tmp_path):
    js = """const giay=B.gio(),that=new Date();cuaSo.Date=class extends Date{constructor(...a){a.length?super(...a):super(2026,11,28,21,30)}};cuaSo.nhip();return[giay[2]===that.getHours(),B.gio()]"""
    dung, (gio, phut, troi) = _chay(tmp_path, js)
    assert dung and troi == 21 and abs(gio + 9.5 * math.pi / 6) < 1e-6 and abs(phut + math.pi) < 1e-6, "21 giờ 30: kim ngắn giữa 9 và 10, kim dài chỉ 6, trời đã tối"


@can_node
def test_ho_so_vua_doi_thi_canh_noi_dang_do_lai(tmp_path):
    js = KHONG_MO + "tt={do:{x:DO},doi:['x']};cuaSo.nhip();await nhip();return{nhan:NHAN,cau:co.ke.textContent,chu:cuaSo.chuVe}".replace("NHAN", NHAN_NGUOI)
    do = {**_do(1, "cho_nguoi"), "goi": GOI}
    r = _chay(tmp_path, f"return(async()=>{{{js.replace('DO', json.dumps(do, ensure_ascii=False))}}})()", do, may=MAY_HOP)
    assert r["nhan"] == {T_: ["hồ sơ vừa đổi, máy đang đo lại", "con"]}, "gói cũ không còn đúng nên không ghi là đang chờ bác sĩ xác thực"
    assert r["cau"].startswith("Hồ sơ vừa đổi, máy đang đo lại") and any("hồ sơ vừa đổi, đang đo lại" in x for x in r["chu"])


@can_node
def test_do_lai_xong_thi_loi_cu_tren_dau_nguoi_het(tmp_path):
    """Tập dượt 28/12/2026: đo xong rồi mà trên đầu điều phối tổng vẫn ghi «đã ghi, đang đo lại»."""
    r = _xt(tmp_path, """await toi({b:'hoi'},{b:'kiem'},{b:'ghi',i:1,n:1,ten:'x'});await het({b:'xong',n:1},0);tua(40);const a=NHAN;
tt={do:{x:{...DO,do_luc:'2026-12-28T20:00+07:00'}},doi:[]};cuaSo.nhip();await nhip();return[a,NHAN]""".replace("NHAN", NHAN_NGUOI).replace("DO,", json.dumps(_do(2, "cho_tham_dinh"), ensure_ascii=False) + ","))
    assert r[0][T_][0] == "đã ghi, đang đo lại" and r[1] == {T_: ["còn thẩm định, chưa chạy", "con"]}


VIEC = r"""
const viec=(id,study,them={})=>({id,agent:'dieu-phoi-nghien-cuu',study,cong:'G1',giay:5,xong:false,ket:null,su_kien:[{n:1,loai:'giao',ai:'dieu-phoi-nghien-cuu',den:'dieu-phoi-g1',chu:'Làm G1'},{n:2,loai:'lam',ai:'dieu-phoi-g1',chu:'Viết mục 4'}],...them});let ds={};
const f0=cuaSo.fetch;cuaSo.fetch=async(d,o)=>{const m=d.match(/^\/giao\/(\w+)/);return m&&!o?.body?{ok:true,json:async()=>ds[m[1]]}:f0(d,o)};
"""


@can_node
def test_dang_co_viec_chay_thi_nut_dan_toi_viec_do_va_the_xac_thuc_cu_tu_dong(tmp_path):
    js = VIEC + """await het({b:'xong',n:2},0);tua(40);const a=[co.xt.hidden,co.dieu.innerHTML.includes('Giao việc</button>')];
ds.vvvvvvvvvvvv=viec('vvvvvvvvvvvv','x');tt={dang_lam:{x:'vvvvvvvvvvvv'}};cuaSo.nhip();await nhip();const b=[co.xt.hidden,co.song.hidden,co.dieu.innerHTML,co.ke.textContent];cuaSo.bam({ban:'giao'});cuaSo.bam({xemSong:'1'});const g=co.bang.innerHTML.includes('id="y-bs"');
ds.vvvvvvvvvvvv={...ds.vvvvvvvvvvvv,xong:true,ket:{hong:false,van_ban:'Xong:\\n- soạn `a/G.md`\\n- <b>chờ</b>\\n\\nDòng một\\ndòng hai',lien:{'a/G.md':'audit/G.md'},bi_chan:[]}};tt={dang_lam:{}};await nhip();await nhip();return{a,b,g,c:co.dieu.innerHTML,song:co.song.innerHTML}"""
    r = _xt(tmp_path, js)
    assert r["a"] == [False, True]
    xt_an, song_an, nut, ke = r["b"]
    assert xt_an is True and song_an is False, "thẻ của lần xác thực đã xong không đè lên việc đang chạy"
    assert "Đang làm, xem từng bước" in nut and ">Giao việc</button>" not in nut and ke.startswith("Việc thật.") and r["g"] is False
    assert "Đang làm, xem từng bước" not in r["c"] and "đã xong" in r["song"]
    assert """<p>Xong:</p><ul><li>soạn <button class="nut" data-doc="audit/G.md"><code>a/G.md</code></button></li><li>&lt;b&gt;chờ&lt;/b&gt;</li></ul><p>Dòng một<br>dòng hai</p>""" in r["song"], \
        "câu trả lời của agent hiện đủ danh sách, tài liệu bấm mở được, xuống dòng đúng chỗ, không chèn được thẻ lạ"


@can_node
def test_viec_cua_de_tai_nay_khong_dien_tren_canh_cua_de_tai_khac(tmp_path):
    js = KHONG_MO + VIEC + """ds.aaaaaaaaaaaa=viec('aaaaaaaaaaaa','x');tt={dang_lam:{x:'aaaaaaaaaaaa'}};cuaSo.nhip();await nhip();
const xem=()=>({song:co.song.hidden,ke:co.ke.textContent,lam:co.dieu.innerHTML.includes('Đang làm'),bt:/2f73c4/.test(decodeURIComponent(bieu()))}),bieu=()=>cuoi?.href||'',chonDT=i=>co['de-tai'].onchange({target:{value:String(i)}});let cuoi=null;cuaSo.document.head.append=x=>cuoi=x;cuaSo.nhip();await nhip();
const a=xem();chonDT(-1);await nhip();const b=xem();chonDT(0);await nhip();await nhip();return[a,b,xem(),NHAN]""".replace("NHAN", NHAN_NGUOI)
    a, b, c, nhan = _chay(tmp_path, f"return(async()=>{{{js}}})()", _do(1, "agent_con_viec"), may=MAY_HOP)
    assert a["song"] is False and a["ke"].startswith("Việc thật.") and a["lam"] and a["bt"]
    assert b["song"] is True and not b["ke"].startswith("Việc thật.") and not b["lam"] and b["bt"], "sang chỗ khác thì cảnh hiện trạng thái của chỗ ấy; biểu tượng của thẻ vẫn báo có agent đang làm"
    assert c["song"] is False and c["lam"] and nhan.get("dieu-phoi-g1", [""])[0] == "Viết mục 4", "quay lại thì nối đúng chỗ đang làm"


@can_node
def test_dung_yen_thi_khong_ve_may_dong_thi_ve_va_may_duoi_thi_giam_net(tmp_path):
    """Thẻ ghim mở cả ngày: đứng yên mà vẽ 60 khung mỗi giây thì máy nóng vô ích. Máy đuối thì cảnh động bớt nét, đứng yên lại nét như cũ."""
    js = """cuaSo.document.hidden=false;let t=1e6;const chay=(n,buoc)=>{const a=cuaSo.lanVe;for(let i=0;i<n;i++){t+=buoc;cuaSo.khung(t)}return cuaSo.lanVe-a};cuaSo.document.hien.forEach(f=>f());chay(60,16);
const yen=chay(80,16),net0=cuaSo.net;B.dien('G3');const dong=chay(80,16),net1=cuaSo.net;chay(300,50);const net2=cuaSo.net;B.yen();chay(10,16);return{yen,net0,dong,net1,net2,net3:cuaSo.net}"""
    r = _chay(tmp_path, js, _do(3, "cho_tham_dinh"))
    assert r["yen"] <= 2 and r["dong"] == 80 and r["net0"] == r["net1"] == r["net3"] == 2 and r["net2"] < 2, r


@can_node
def test_chu_da_go_o_de_tai_moi_con_nguyen_qua_lan_tai_lai(tmp_path):
    js = """cuaSo.sessionStorage.setItem('ban-do-nhap',JSON.stringify({nhap:{'moi-ten':'Tên <b>','moi-biet':'Đã biết'}}));return 1"""
    assert _chay(tmp_path, js) == 1
    van = B.dung_trang({"dung_luc": "", "thu_muc": "/x", "cau_truc": _cau_truc(), "may": MAY_HOP, "de_tai": []})
    assert """value="${X(nhap['moi-ten']||'')}\"""" in van and """>${X(nhap['moi-biet']||'')}</textarea>""" in van


# ── Hàm thuần của vòng ──
def _vong(js):
    r = subprocess.run([NODE, "-e", f"const V=require({json.dumps(str(B.THU_VIEN / 'vong.js'))});process.stdout.write(JSON.stringify({js}))"],
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@can_node
def test_vong_khep_kin_va_cong_khong_bao_gio_gap_nguoi_co_tham_quyen():
    assert _vong("[1,2,3,4,5,6].map(b=>V.keTiep(b))") == [2, 3, 4, 5, 6, 2], "khoá xong thì về bước 2 của cổng sau, không về bước 1"
    assert _vong("[1,2,3,4,5,6].map(b=>V.keTiep(b,false))") == [1, 2, 3, 3, 2, 6]
    trao = _vong("V.TRAO")
    nguoi = set(_vong("V.NGUOI_THAT"))
    assert all("tong" in cap for cap in trao.values()), "mọi lần trao đều có điều phối tổng ở một đầu"
    assert not any("cong" in cap and nguoi & set(cap) for cap in trao.values())
    can = {f"{a}-{b}" for a, b in ((1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 2), (4, 3), (5, 2))}
    assert set(trao) == can


@can_node
def test_ai_xac_thuc_chu_nhiem_dung_truoc():
    ten = "{PI:'a',IRB:'b',STATISTICIAN:'c',INDEPENDENT_PEER_REVIEWER:'d'}"
    q = _vong(f"[[['STATISTICIAN','PI'],[]],[['IRB'],['PI']],[[],['IRB, PI']],[[],[]],[['LA'],[]]].map(([ky,cho])=>V.nguoiQuyet({{ky}},{{cho_nguoi:cho.map(vai=>({{vai}}))}},{ten}))")
    assert q == [["PI", "STATISTICIAN"], ["IRB"], ["PI", "IRB"], ["PI"], ["PI"]]


@can_node
def test_su_kien_that_ra_dung_buoc():
    T = "'dieu-phoi-nghien-cuu'"
    ds = [("{loai:'giao',den:'dieu-phoi-g4'}", 2, 3), ("{loai:'giao',den:'co-mau-nghien-cuu'}", 2, 3), ("{loai:'giao',den:'giam-khao-cong'}", 3, 4),
          ("{loai:'giao',den:'tham-dinh-dau-ra'}", 4, 4), ("{loai:'giao',den:'general-purpose'}", 3, 3), (f"{{loai:'xong',ai:'x',den:{T}}}", 3, 4),
          ("{loai:'xong',ai:'x',den:'dieu-phoi-g4'}", 3, 3), (f"{{loai:'lam',ai:{T},chu:'Máy đo lại'}}", 3, 4), (f"{{loai:'lam',ai:{T},chu:'Đọc'}}", 1, 2),
          (f"{{loai:'lam',ai:{T},chu:'Đọc'}}", 4, 4), ("{loai:'noi',chu:'Còn 1 việc, máy tự giao tiếp vòng 2'}", 4, 2),
          ("{loai:'noi',chu:'Thiếu phiếu, máy trả về làm tiếp'}", 4, 4), ("{loai:'noi',chu:'chào'}", 3, 3)]
    assert _vong("[" + ",".join(f"V.buocSuKien({e},{t},{T})" for e, t, _ in ds) + "]") == [m for *_, m in ds]


@can_node
def test_so_do_ve_duong_tra_ve_va_khong_do_thi_noi_ro():
    di = "['a','b','c','d','e','f']"
    r = _vong(f"[V.soDo({{cong:'G4',b:4,that:3,lan:2,lui:[4,3],di:{di}}}),V.soDo({{cong:'G4',b:7,that:7,lan:1,lui:null,di:{di},sau:'G5'}}),V.loiThat({{id:'G4'}},null,null,'x')]")
    assert 'class="lui"' in r[0] and "G4, lượt 2" in r[0] and "Trả về bước 3" in r[0] and "hồ sơ thật đang ở đây" in r[0]
    assert 'class="lui"' not in r[1] and "Đã khoá, sang G5" in r[1]
    assert r[2] == "Chưa đo được G4, không hiểu là đã đạt."


# ── Bàn tạp chí (bác sĩ 30/12/2026: «Hoàn thiện một Agent và một bàn về vấn đề tạp chí», «Phải đảm bảo một vòng khép kín») ──
TC = B.AGENT_TAP_CHI
VONG_TC = {"study": "x", "khau": 6, "ten_khau": "Trả lời phản biện", "ai": "agent", "viec": "trả lời đủ 5 nhận xét", "tap_chi": "Global Heart",
           "chi_tiet": ["hạn 20/01/2027"], "lich_su": [{"ngay": "2026-09-01", "chu": "nộp «Global Heart»"}], "khep_kin": False, "da_qua": [1, 2, 3, 4, 5]}
CHUNG_TC = {"khau": {str(i): f"Khâu số {i}" for i in range(1, 9)}, "danh_muc": {"theo_hang": {"Q1": 24}, "ngay_tra": "2026-12-29", "con_moi": True,
                                                                                    "so_the_le": 44, "the_le_doc_duoc": 20},
            "bai_hoc": {"theo_cong": [{"cong": "G4", "nguon": "y", "chu": "Định trước <b>phân tích</b> độ nhạy"}], "tap_chi": []}}


def _chay_tc(tmp_path, js, vong=VONG_TC, chung=CHUNG_TC, monkeypatch=None):
    ct = _cau_truc()
    ct["agent"].append({"id": TC, "ten": "Tạp chí", "lam": ["G9-T1"], "cham": [], "cong_cu": 3})
    ct["cho"][TC] = "G9"
    ct["tap_chi"] = {"id": TC}
    monkeypatch.setattr(sys.modules[__name__], "_cau_truc", lambda: ct)
    goc = B.dung_trang
    monkeypatch.setattr(B, "dung_trang", lambda dl: goc({**dl, "tap_chi": chung}))
    return _chay(tmp_path, js, {**_do(None, "da_khoa"), "tap_chi": vong})


@can_node
def test_them_dung_mot_ban_tap_chi_va_agent_ngoi_do_khong_di_lai(tmp_path, monkeypatch):
    js = "const n=Object.fromEntries(B.nguoi().map(x=>[x[0],x[5]]));cuaSo.bam({di:'" + TC + "'});return{ban:B.ban(),cho:n['" + TC + "'],chu:co.bang.innerHTML,san:cuaSo.chuVe}"
    r = _chay_tc(tmp_path, js, monkeypatch=monkeypatch)
    assert len(r["ban"]) == 13, "mười một bàn cổng, bàn giữa phòng và MỘT bàn tạp chí"
    x, z = r["ban"][-1]
    assert abs(x) > 7 and all(abs(x - a) + abs(z - b) > 5 for a, b in r["ban"][:-1]), "bàn tạp chí không chen vào bàn khác"
    assert abs(r["cho"][0] - x) < .1 and r["cho"][1] < z
    assert "Khâu 6/8: Trả lời phản biện" in r["chu"] and "Agent đang có việc:" in r["chu"] and "01/09/2026: nộp «Global Heart»" in r["chu"]
    assert "Định trước &#60;b&#62;" in r["chu"] and "<b>phân tích</b>" not in r["chu"]
    assert any("bàn tạp chí nộp bài, rồi bài học sang đề tài sau" in s for s in r["san"]), "sàn chỉ đường khép vòng về đề tài sau"


@can_node
def test_ban_tap_chi_noi_ro_dieu_chua_chac(tmp_path, monkeypatch):
    """Thẩm định 30/12/2026: số trung vị che những lần tạp chí im lặng, danh mục dự thảo hiện như đã duyệt."""
    chung = {**CHUNG_TC, "danh_muc": {**CHUNG_TC["danh_muc"], "trang_thai": "DỰ THẢO, chờ bác sĩ duyệt", "the_le_con_moi": 17},
             "bai_hoc": {"theo_cong": [], "khong_doc": ["DT-<b>HONG"], "tap_chi": [
                 {"ten": "A", "nop": 5, "so_co_quyet_dinh": 2, "ngay_toi_quyet_dinh_dau": 30, "ngay_chua_tra_loi": 210},
                 {"ten": "B", "nop": 1, "so_co_quyet_dinh": 1, "ngay_toi_quyet_dinh_dau": 12, "ngay_chua_tra_loi": None}]}}
    chu = _chay_tc(tmp_path, "cuaSo.bam({di:'" + TC + "'});return co.bang.innerHTML", chung=chung, monkeypatch=monkeypatch)
    assert "còn là bản dự thảo, chờ bác sĩ duyệt" in chu and "3 bản đọc đã quá hạn" in chu
    assert "quyết định đầu sau 30 ngày (tính trên 2/5 lần nộp), có lần 210 ngày chưa trả lời" in chu
    assert "B: nộp 1 lần, quyết định đầu sau 12 ngày<" in chu
    assert "Chưa đọc được sổ của DT-&#60;b&#62;HONG" in chu or "Chưa đọc được sổ của DT-&#60;b>HONG" in chu


@can_node
def test_bai_hoc_cua_chinh_de_tai_khong_goi_la_cua_de_tai_khac(tmp_path, monkeypatch):
    chung = {**CHUNG_TC, "bai_hoc": {"tap_chi": [], "theo_cong": [{"cong": "G4", "nguon": n, "chu": c} for n, c in (("x", "cua minh"), ("KHAC", "cua nguoi"))]}}
    js = "cuaSo.bam({di:'" + TC + "'});return co.bang.innerHTML"
    chu = _chay_tc(tmp_path, js, chung=chung, monkeypatch=monkeypatch)
    assert "Bài học từ các đề tài khác" in chu and "cua nguoi" in chu and "(KHAC)" in chu
    assert "cua minh" not in chu


def test_dau_do_co_ngay_du_chua_nop_lan_nao(tmp_path, monkeypatch):
    """Hạng tạp chí quá hạn theo ngày: đề tài chưa có sổ vẫn phải đo lại khi sang ngày."""
    monkeypatch.setattr(B, "cau_cho", lambda *_: [])
    monkeypatch.setattr(B.GV, "dau_ho_so", lambda *_: "x")
    assert B.dau_de_tai(tmp_path, "A") == "x|" + B.datetime.now().date().isoformat()


@can_node
def test_chua_do_vong_tap_chi_thi_noi_chua_do(tmp_path, monkeypatch):
    js = "cuaSo.bam({di:'" + TC + "'});return co.bang.innerHTML"
    chu = _chay_tc(tmp_path, js, vong=None, chung=None, monkeypatch=monkeypatch)
    assert "Chưa đo được vòng tạp chí" in chu and "Khâu 1" not in chu


@can_node
def test_co_ban_tap_chi_thi_ca_chuoi_van_chi_dieu_phoi_tong_di_lai(tmp_path, monkeypatch):
    r = _chay_tc(tmp_path, "B.dien('chuoi');return tua()", monkeypatch=monkeypatch)
    _yen(r)


@can_node
def test_giao_viec_o_ban_tap_chi_qua_dieu_phoi_tong_va_cam_nop_thay(tmp_path, monkeypatch):
    js = "cuaSo.bam({di:'" + TC + "'});cuaSo.bam({ban:'giao'});return co.bang.innerHTML+(co.loi?.value||'')"
    chu = _chay_tc(tmp_path, js, monkeypatch=monkeypatch)
    assert "điều phối tổng" in chu and "đang ở khâu 6/8" in chu and "giao thẳng cho " + TC in chu and "Không nộp bài, không chọn tạp chí" in chu


@can_node
def test_agent_tap_chi_do_cong_khac_giao_xong_thi_het_sang(tmp_path, monkeypatch):
    """Phản biện 30/12/2026: điều phối G9 giao, agent xong rồi mà bàn tạp chí vẫn «đang làm» tới hết phiên."""
    js = ("B.song('G9');const x=()=>B.nguoi().find(p=>p[0]==='" + TC + "');for(const e of[{loai:'giao',ai:'dieu-phoi-g9',den:'" + TC + "',chu:'viết bản khai'}])"
          "B.suKien(e);const r=[];B.tua(20);r.push(x()[3]);B.suKien({loai:'xong',ai:'" + TC + "',den:'dieu-phoi-g9'});B.tua(20);r.push(x()[3]);r.push(x()[1]);return r")
    assert _chay_tc(tmp_path, js, monkeypatch=monkeypatch) == ["viết bản khai", "", 0]


@can_node
def test_khau_chua_xay_ra_khong_co_dau_xong(tmp_path, monkeypatch):
    js = "cuaSo.bam({di:'" + TC + "'});return co.bang.innerHTML"
    chu = _chay_tc(tmp_path, js, vong={**VONG_TC, "khau": 8, "da_qua": [1], "khep_kin": True}, monkeypatch=monkeypatch)
    assert chu.count('class="xong"') == 1
