#!/usr/bin/env python3
"""Hồi quy 28/12/2026 — bản đồ hệ chứng cứ nói bằng nội dung và giao việc ngay trên cảnh (bác sĩ: «Bản đồ phải thể hiện một cách chi tiết các vấn đề và
nội dung;Giao việc trực tiếp trên bản đồ»). Kho giả dựng tại chỗ; trang thật chạy trong node với trình duyệt giả; không gọi mạng, không gọi Claude."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import test_ban_do_3d_canh_20261227 as TC  # noqa: E402
import test_ban_do_3d_chung_cu_20261227 as TB  # noqa: E402
from test_ban_do_3d_chung_cu_20261227 import goc  # noqa: E402,F401

B, ND = TB.B, TB.B.ND
can_node = pytest.mark.skipif(not shutil.which("node"), reason="máy không có node")
GIA = TC.GIA.replace("const g={console", "const g={addEventListener(){},fetch:()=>new Promise(()=>{}),console").replace("head:phan(),", "head:phan(),body:phan(),querySelectorAll:()=>[],").replace("k==='measureText'?", "k==='createLinearGradient'?()=>({addColorStop(){}}):k==='measureText'?").replace("({style:{},", "({style:{setProperty(k,v){this[k]=v}},")
PHONG = ["quet", "thuoc", "toan_van", "tham_dinh", "rut_bai", "dung_bang", "dong_bo", "tra_kham"]
UV = {"tieu_de": "Bài mới.", "loai": "Tổng quan", "nam": 2026, "tap_chi": "BMJ", "toan_van": "chua"}


def _phieu(tep, *pmid):
    return {"dashboard": tep, "khoang_trong": [{"tieu_de_muc": "Colchicin liều thấp", "ung_vien": [{**UV, "pmid": p} for p in pmid]}]}


def _day(goc):  # noqa: F811
    """Kho giả có việc ở mọi phòng."""
    s = goc / "state"
    p = json.loads((s / "so-do-phu-van-de.json").read_text(encoding="utf-8"))
    p["van_de"][0]["truc"]["obsidian"] = {"tt": "thieu", "ly_do": "chưa có trang"}
    TB._ghi(s / "so-do-phu-van-de.json", p)
    TB._ghi(s / "hang-cho-ban-noi-tiep.json", {"nguon_ung_vien": {"do_luc": TB.BG.isoformat()}, "so_phieu": 2,
                                               "phieu": [_phieu("WebDashboard_la_20261201.html", "11"), _phieu("WebDashboard_gut.html", "21", "22", "21")]})
    cb = [{"ma": m, "tieu_de": f"Cảnh báo {m}", "co_quan": "FDA", "ngay": n, "thuoc": ["colchicin"], "nguy_co": [],
           "dung": [{"tep": "WebDashboard_gut.html", "ma": "ITEM-01", "decision": "apply"}]} for m, n in (("moi-xong", "2026-12-20"), ("cu-chua", "2026-11-01"))]
    TB._ghi(s / "canh-bao-thuoc-khuyen-cao.json", {"luc": TB.BG.isoformat(), "canh_bao": cb})
    TB._ghi(s / "canh-bao-thuoc-da-doi-chieu.jsonl", json.dumps({"ma": "moi-xong", "ket_luan": "da_co"}) + "\n")
    m = {"bang": "WebDashboard_gut.html", "title": "Colchicin", "gradeLevel": "high"}
    TB._ghi(s / "nhat-quan-lien-bang.json", {"ngay": TB.BG.date().isoformat(), "cu": [], "moi": [],
                                             "lech": [{"nguon": "PMID 9", "muc": [{**m, "id": "ITEM-01", "decision": "apply"}, {**m, "id": "ITEM-02", "decision": "notyet"}]}]})
    TB._ghi(s / "doi-chieu-ba-noi.json", {"do_luc": TB.BG.isoformat(), "bang": {"dem": {"dong_bo": 5, "rut_bai_con_apply": 1},
                                                                             "hang": [{"id": "PMID 5", "rut_bai": True, "chu_de": ["WebDashboard_gut.html"]}, {"id": "PMID 6"}]}})
    TB._ghi(s / "cham-tra-diem-kham.json", {"do_luc": TB.BG.isoformat(), "so_the": 9, "the_dau": {"tong": 4, "sai_im_lang": 1, "co_ma_noi_chua_co": 1, "cau_chua_dat": [
        {"q": "câu nhẹ", "ket_cuc": "co_ma_noi_chua_co"}, {"q": "câu nặng", "ket_cuc": "sai_im_lang"}]}})
    TB._ghi(goc / "queue/tuan-2026-W52.md", "**[W52-01] Thẻ đã quyết**\n\n**[W52-02] Thẻ còn chờ**\nĐiều gì thay đổi: hạ liều\nNguồn: PMID 7\n")
    return goc


def _nd(goc):  # noqa: F811
    return ND.dung(goc, goc / "queue/tuan-2026-W52.md", lambda: ["W52-02"])


# ── Nội dung của phòng ──
def test_kho_trong_la_chua_doc_duoc_khong_phai_het_viec(tmp_path):
    assert ND.dung(tmp_path) == dict.fromkeys(PHONG)


@pytest.mark.parametrize("tep,phong", [("so-do-phu-van-de", "dong_bo"), ("hang-cho-ban-noi-tiep", "quet"), ("hang-cho-ban-noi-tiep", "toan_van"), ("canh-bao-thuoc-khuyen-cao", "thuoc"),
                                       ("nhat-quan-lien-bang", "tham_dinh"), ("doi-chieu-ba-noi", "rut_bai"), ("cham-tra-diem-kham", "tra_kham")])
@pytest.mark.parametrize("chu", ["{hỏng", "{}", "[]"])
def test_anh_chup_hong_thi_phong_do_noi_chua_doc_duoc(goc, tep, phong, chu):  # noqa: F811
    TB._ghi(_day(goc) / f"state/{tep}.json", chu)
    assert _nd(goc)[phong] is None


def test_moi_phong_neu_ten_viec_va_cach_giao(goc):  # noqa: F811
    nd = _nd(_day(goc))
    assert list(nd) == PHONG and all(nd.values())
    for ds in nd.values():
        for h in ds:
            assert h["ten"] and not h["chu"][0].islower() and h["lam"].endswith((".", "»"))
    assert nd["quet"][0]["ten"] == "Điều trị gút" and nd["quet"][0]["so"] == 2 and nd["quet"][0]["cd"] == "gut", "nhiều bài nhất đứng trước, bài lặp đếm một lần"
    assert "cd" not in nd["quet"][1], "bảng lạ thì không bịa nơi mở"
    assert [h["ho"] for h in nd["thuoc"]] == [True, False], "chưa đối chiếu đứng trước dù cũ hơn"
    assert "Nên áp dụng" in nd["tham_dinh"][0]["chu"] and nd["tham_dinh"][0]["chi"][1]["muc"] == "ITEM-02"
    assert len(nd["rut_bai"]) == 1
    assert [h["ma"] for h in nd["dung_bang"]] == ["W52-02"] and nd["dung_bang"][0]["xac_thuc"] and nd["dung_bang"][0]["chu"] == "Hạ liều"
    assert nd["tra_kham"][0]["ten"] == "«câu nặng»", "trả sai mà không nói phải đứng trước"


def test_chua_dem_duoc_the_tuan_khong_thanh_het_the(goc):  # noqa: F811
    assert ND.dung(_day(goc), goc / "queue/tuan-2026-W52.md", lambda: None)["dung_bang"] is None
    assert ND.dung(goc, goc / "queue/tuan-2026-W52.md", lambda: [])["dung_bang"] == []


def test_cau_hoi_khong_bi_cat_giua_chu():
    assert ND.ten_van_de({"hoi": ("điều gì thay đổi " * 20)[:200]}).endswith(("điều…", "gì…", "thay…", "đổi…"))
    assert ND.ten_van_de({"hoi": "Điều trị gút"}) == "Điều trị gút"
    sp = importlib.util.spec_from_file_location("_t_sdp", TOOLS / "so_do_phu_van_de.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_t_sdp"] = m
    sp.loader.exec_module(m)
    c = m.gon_cau_hoi("điều gì thay đổi " * 20)
    assert len(c) < 200 and c.endswith(("điều…", "gì…", "thay…", "đổi…")) and m.gon_cau_hoi(" ngắn ") == "ngắn"


# ── Trang: biển và phiếu giao việc ──
MACH = {"cd": "gut", "muc": "ITEM-01", "van_de": "Điều trị gút", "cau_hoi": "Dùng gì?", "diem": "Colchicin", "ket": "Nên áp dụng", "viec": "Kê", "quyet": "apply", "muc_grade": "high",
        "nhanh": [{"ma": "ITEM-01", "ten": "Colchicin", "quyet": "apply", "muc": "Tin cậy cao"}], "chung": "", "co_do": [], "vi_sao": "",
        "buoc": [{"phong": p, "hoi": f"Hỏi {i}?", "dap": f"Đáp {i}", "than": [["Nguồn", f"thân {i}"]], "vi_vay": f"Vì vậy {i}.", "tt": "luu_y" if i in (1, 4) else "on",
                  **({"lam": f"Làm bước {i + 1}", "khep": "ghi sổ"} if i in (1, 4) else {})} for i, p in enumerate(PHONG)]}


def _chay(tmp_path, kho, js, mach=None, may=True):
    dl = B.dung_du_lieu(kho, bay_gio=TB.BG)
    dl["noi_dung"], dl["mach"], dl["may"] = _nd(kho), mach, {"khoa": "k"} if may else None
    for ten, van in (("trang.html", B.dung_trang(dl)), ("gia.js", GIA), ("viec.js", js)):
        (tmp_path / ten).write_text(van, encoding="utf-8")
    r = subprocess.run([TC.NODE, str(tmp_path / "gia.js"), str(tmp_path / "trang.html"), str(tmp_path / "viec.js")], capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@can_node
def test_bien_moi_phong_chep_noi_dung_that(tmp_path, goc):  # noqa: F811
    r = _chay(tmp_path, _day(goc), f"return {json.dumps(PHONG)}.map(p=>cuaSo.chuBien(p))")
    assert [x["so"] for x in r] == list(range(1, 9))
    assert r[0]["dap"].startswith("2 ") and "Điều trị gút" in r[0]["dong"] and r[1]["dap"].startswith("1 "), "cảnh báo đã đối chiếu không đếm là đang mở"


@can_node
def test_phong_khong_doc_duoc_thi_bien_noi_chua_doc_duoc(tmp_path, goc):  # noqa: F811
    TB._ghi(_day(goc) / "state/nhat-quan-lien-bang.json", "{hỏng")
    assert _chay(tmp_path, goc, "return cuaSo.chuBien('tham_dinh')")["dap"] == "Chưa đọc được hồ sơ"


@can_node
def test_xet_mot_van_de_thi_bien_la_cau_hoi_va_cau_tra_loi(tmp_path, goc):  # noqa: F811
    r = _chay(tmp_path, _day(goc), "return [cuaSo.chuBien('rut_bai'),cuaSo.hoSo('rut_bai'),cuaSo.hoSo('quet')]", MACH)
    assert r[0]["hoi"] == "Hỏi 4?" and r[0]["dap"] == "Đáp 4" and r[0]["dong"] == ["Nguồn: thân 4"] and r[0]["cuoi"] == "Vì vậy 4."
    assert len(r[1]) == 1 and r[2] == [], "chỉ bước còn hở mới có hồ sơ trên khay"


@can_node
def test_phieu_chi_giao_dung_viec_da_chon(tmp_path, goc):  # noqa: F811
    r = _chay(tmp_path, _day(goc), "const g=cuaSo,h=g.hoSo('quet');g.moPhieu('quet',[h[0].khoa],true);return {loi:g.loiPhieu(),phieu:co.phieu.innerHTML,an:co.phieu.hidden,ten:h.map(x=>x.ten)}")
    assert not r["an"] and "Hồ sơ đã tới bàn" in r["phieu"] and "Giao ngay 1 việc" in r["phieu"]
    assert f"«{r['ten'][0]}»" in r["loi"] and f"«{r['ten'][1]}»" not in r["loi"]
    assert B.DIEU_PHOI in r["loi"] and "không đổi quyết định" in r["loi"] and "bảy bước" in r["loi"]


@can_node
def test_mo_phieu_khong_tu_giao(tmp_path, goc):  # noqa: F811
    js = "const g=cuaSo,goi=[];g.fetch=(u,o)=>{goi.push(u);return new Promise(()=>{})};g.moPhieu('quet',[g.hoSo('quet')[0].khoa],true);g.moPhieu('tong');return goi"
    assert _chay(tmp_path, _day(goc), js) == [], "kéo hồ sơ hay mở phiếu không được gọi máy chủ; phải bấm «Giao ngay»"


@can_node
def test_phieu_khep_vong_liet_ke_dung_buoc_ho(tmp_path, goc):  # noqa: F811
    loi = _chay(tmp_path, _day(goc), "cuaSo.moPhieu('tong');return cuaSo.loiPhieu()", MACH)
    assert "Bước 2, phòng" in loi and "Bước 5, phòng" in loi and "Bước 1, phòng" not in loi and "gut ITEM-01" in loi
    mot = _chay(tmp_path, goc, "cuaSo.moPhieu('rut_bai',[cuaSo.hoSo('rut_bai')[0].khoa]);return cuaSo.loiPhieu()", MACH)
    assert "Bước 5, phòng" in mot and "Bước 2, phòng" not in mot


@can_node
def test_loi_giao_khong_vuot_tran_va_noi_con_bao_nhieu(tmp_path, goc):  # noqa: F811
    _day(goc)
    TB._ghi(goc / "state/hang-cho-ban-noi-tiep.json", {"nguon_ung_vien": {"do_luc": TB.BG.isoformat()}, "so_phieu": 90,
                                                       "phieu": [_phieu(f"WebDashboard_{'Van_de_rat_dai_' * 6}{i}.html", *(str(i * 100 + j) for j in range(12))) for i in range(90)]})
    loi = _chay(tmp_path, goc, "const g=cuaSo;g.moPhieu('quet',g.hoSo('quet').map(h=>h.khoa));return g.loiPhieu()")
    assert len(loi) <= 7500 and "không vừa một phiếu" in loi and "không đổi quyết định" in loi, "bị cắt thì cắt việc, không cắt giới hạn"


@can_node
@pytest.mark.parametrize("mach", [None, MACH])
def test_canh_chay_tron_vong_khong_ai_ra_ngoai_san(tmp_path, goc, mach):  # noqa: F811
    r = _chay(tmp_path, _day(goc), "B.chay();const ngoai=new Set();let k;for(let i=0;i<4000;i++){k=B.tua(.25);k.ngoai.forEach(x=>ngoai.add(x));if(k.xong)break}return {...k,ngoai:[...ngoai]}", mach)
    assert r["xong"] and not r["ngoai"] and not r["chuaVe"]


@can_node
@pytest.mark.parametrize("noi", ["bac-si", "tham_dinh", B.DIEU_PHOI, "gut"])
def test_bam_vao_dau_tren_canh_cung_mo_duoc(tmp_path, goc, noi):  # noqa: F811
    """28/12/2026: bấm bàn bác sĩ từng làm trang ngắt giữa chừng vì máy ảnh hỏi bề rộng của một phòng không có."""
    assert _chay(tmp_path, _day(goc), f"cuaSo.di({json.dumps(noi)});return co.bang.innerHTML.length>200")


def test_chat_lieu_va_thu_vien_khop_nhau():
    """Chất liệu theo vật lý khai lại bằng tay: đổi bản three phải còn phần tô mà lớp ấy dùng."""
    three = next((TOOLS / "ban_do_3d_thu_vien").glob("three-*.min.js")).read_text(encoding="utf-8")
    for can in ('MeshStandardMaterial:"physical"', "isMeshStandardMaterial", "environmentIntensity", "fromEquirectangular", "isMeshLambertMaterial"):
        assert can in three, can
    assert "MeshLambertMaterial({" not in B.CANH.read_text(encoding="utf-8"), "vật dùng chất liệu cũ sẽ phẳng lì giữa đồ thật"
