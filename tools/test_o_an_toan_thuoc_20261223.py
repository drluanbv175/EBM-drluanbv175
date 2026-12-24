# -*- coding: utf-8 -*-
"""BH203 — ô an toàn của mục «Áp dụng»: câu theo nhãn, điền có kiểm, nhãn đổi thì báo."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "tools"))
_sp = importlib.util.spec_from_file_location("_o_an_toan_test", GOC / "tools" / "o_an_toan_thuoc.py")
oat = importlib.util.module_from_spec(_sp)
sys.modules["_o_an_toan_test"] = oat
_sp.loader.exec_module(oat)

HOM = dt.date(2026, 12, 23)
DUOI = "máy soạn 23/12/2026, chưa qua người kiểm.)"
NHAN_A = {"effective_time": "20260101", "boxed_warning": ["WARNING: BLEEDING RISK"], "contraindications": ["active bleeding"],
          "warnings": ["Bleeding risk is higher from age 60 or older"]}


def ho_so(**kw) -> dict:
    h = {"ten": "thuốc alpha", "ten_khac": ["alphadrug"], "cung_nhom": ["alphamat"], "cau": "chảy máu, nguy cơ cao hơn từ 60 tuổi",
         "nhan": {"set_id": "a-1", "ngay": "2026-01-01", "ten": "alpha", "duong_dung": "oral", "hang": "Hãng A", "nhan_goc": True,
                  "hop_den": oat.bam_o(NHAN_A, "boxed_warning"), "chong_chi_dinh": oat.bam_o(NHAN_A, "contraindications")},
         "can_cu": ["age 60 or older", "active bleeding|haemorrhage"]}
    h.update(kw)
    return h


@pytest.fixture
def hs() -> dict:
    return {"alpha": ho_so(), "beta": ho_so(ten="beta", ten_khac=[], cung_nhom=[], cau="hạ kali máu"),
            "gama": ho_so(ten="gama", ten_khac=[], cung_nhom=[], cau="buồn ngủ")}


def bang(muc: str) -> str:
    return ('<html><script>\nconst DATA = {meta:{title:"T"}, items:[\n' + muc + '\n]};\n/* ▲▲▲ HẾT KHỐI DATA ▲▲▲ */\nvẽ(DATA);</script></html>')


MUC1 = '{id:"ITEM-01", title:"Dùng thuốc alpha", decision:\'apply\', gradeLevel:"mod", action:"Uống 5 mg mỗi ngày", references:["PMID 1"]}'
MUC2 = '{id:"ITEM-02", title:"Khác", decision:"consider", gradeLevel:"low", action:"Cân nhắc", references:[]}'
MUC3 = '{id:"ITEM-03", title:"Ô rỗng", decision:"apply", gradeLevel:"mod", safety:\'\', action:"Tập 30 phút", references:[]}'


def phan_tich(html: str) -> dict:
    """Bộ đọc nhỏ cho fixture: khoá không nháy, nháy đơn hoặc kép."""
    t = html[html.index("{", html.index("const DATA")):html.index(";\n/* ▲▲▲")]
    t = re.sub(r"'((?:\\.|[^'\\])*)'", lambda m: json.dumps(m[1].replace("\\'", "'"), ensure_ascii=False), t)
    return json.loads(re.sub(r"([{,]\s*)([A-Za-z_]\w*)\s*:", r'\1"\2":', t))


O_NHAN = "Thuốc alpha: chảy máu, nguy cơ cao hơn từ 60 tuổi. (Theo nhãn thuốc FDA; " + DUOI


# ───────── sổ thật ─────────
def test_so_that_du_truong_va_ten_khong_trung():
    d = oat.nap()
    assert len(d) >= 230
    ten: dict[str, str] = {}
    for k, h in d.items():
        assert h["ten"] and h["cau"] and h["can_cu"], k
        assert re.fullmatch(r"[0-9a-f-]{36}", h["nhan"]["set_id"]), k
        dt.date.fromisoformat(h["nhan"]["ngay"])
        assert isinstance(h["nhan"].get("nhan_goc", False), bool) and (h["nhan"].get("hang") or not h["nhan"].get("nhan_goc")), k
        assert not h["cau"].endswith("."), k
        assert len(h["cau"].split()) <= 62, k
        for t in (h["ten"], *h["ten_khac"], *h.get("cung_nhom", [])):
            assert ten.setdefault(t.lower(), k) == k, f"{t} ở hai hồ sơ {ten[t.lower()]}, {k}"


def test_so_that_dung_dang_dung_cho_thuoc_uong():
    """23/12: tám hồ sơ từng lấy nhầm nhãn tiêm, bôi, xịt của thuốc người bệnh ngoại trú uống."""
    d = oat.nap()
    for k in ("diclofenac", "hydrocortison", "sumatriptan", "olanzapin", "furosemid", "lorazepam", "tamoxifen", "prazosin", "omeprazol", "warfarin"):
        assert "oral" in d[k]["nhan"]["duong_dung"], k


def test_so_that_khong_loai_thuoc_cung_nhom_vao_ten_khac():
    d = oat.nap()
    assert "gliclazid" in d["glimepirid"]["cung_nhom"] and "gliclazid" not in d["glimepirid"]["ten_khac"]
    assert "perindopril" in d["lisinopril"]["cung_nhom"]


def test_so_that_cau_neu_du_chong_chi_dinh_lon():
    """23/12: 70/234 câu từng chỉ nêu một phần chống chỉ định của nhãn (thuốc ức chế MAO, mang thai, blốc nhĩ thất…)."""
    d = oat.nap()
    assert all(isinstance(h["nhan"]["ccd_lon"], list) for h in d.values())
    assert sum(len(h["nhan"]["ccd_lon"]) for h in d.values()) >= 240, "sổ mất nhóm chống chỉ định thì phép kiểm thành rỗng"
    assert {k: oat.bo_sot(h, h["nhan"]["ccd_lon"]) for k, h in d.items() if oat.bo_sot(h, h["nhan"]["ccd_lon"])} == {}
    for k, h in d.items():
        for n, ly_do in h.get("khong_neu", {}).items():
            assert n in oat.CCD_LON and n in h["nhan"]["ccd_lon"] and len(ly_do.split()) >= 8, k


def test_so_hong_thi_bao_loi(tmp_path):
    p = tmp_path / "s.json"
    p.write_text('{"thuoc": {}}', encoding="utf-8")
    with pytest.raises(ValueError):
        oat.nap(p)


# ───────── nhận tên, gợi ý ─────────
def test_nhan_ten_theo_tu_nguyen(hs):
    assert [t["khoa"] for t in oat.thuoc_trong("Alphadrug rồi beta", hs)] == ["alpha", "beta"]
    assert not oat.thuoc_trong("alphadrugs betamethason", {"alpha": hs["alpha"], "beta": hs["beta"]})


def test_cung_nhom_va_phu_dinh(hs):
    a = oat.thuoc_trong("dùng alphamat", hs)[0]
    assert a["cung_nhom"] and not a["phu_dinh"]
    assert oat.thuoc_trong("không dùng thuốc alpha cho người suy thận", hs)[0]["phu_dinh"]
    assert not oat.thuoc_trong("không hút thuốc. Dùng beta", hs)[0]["phu_dinh"]


def test_goi_y_uu_tien_tieu_de_va_toi_da_hai(hs):
    it = {"title": "Dùng beta", "action": "Thêm thuốc alpha rồi gama"}
    assert [t["khoa"] for t in oat.goi_y(it, hs)] == ["beta", "alpha"]
    it = {"title": "Tránh beta", "action": "Dùng thuốc alpha rồi gama"}
    assert [t["khoa"] for t in oat.goi_y(it, hs)] == ["alpha", "gama"]


# ───────── kiểm ô ─────────
def test_o_dat(hs):
    it = {"title": "x", "action": "Uống 5 mg"}
    assert oat.soat_o(O_NHAN, it, hs) == []
    assert oat.soat_o("Không quá 5 mg. (Theo nội dung mục; " + DUOI, it, hs) == []


@pytest.mark.parametrize("o,cum", [
    ("Thuốc alpha: chảy máu, nguy cơ cao hơn từ 60 tuổi. (Theo nhãn thuốc FDA)", "thiếu dấu"),
    ("Không quá 7 mg. (Theo nội dung mục; " + DUOI, "con số không có trong mục: 7"),
    ("Thuốc alpha: hay chảy máu. (Theo nhãn thuốc FDA; " + DUOI, "khác câu trong sổ nhãn"),
    ("Thuốc alpha: chảy máu, nguy cơ cao hơn từ 60 tuổi. (Theo nội dung mục; " + DUOI, "ghi nguồn không khớp"),
    ("Theo dõi sát. (Theo nhãn thuốc FDA; " + DUOI, "ghi nguồn không khớp"),
    ("từ " * 130 + "(Theo nội dung mục; " + DUOI, "dài"),
    ("Thuốc alpha: chảy máu, nguy cơ cao hơn từ 60 tuổi. Beta: hạ kali máu. Gama: buồn ngủ. (Theo nhãn thuốc FDA; " + DUOI, "3 câu nhãn"),
])
def test_o_khong_dat(hs, o, cum):
    assert any(cum in x for x in oat.soat_o(o, {"title": "x", "action": "Uống 5 mg"}, hs))


def test_so_thap_phan_viet_hai_kieu_la_mot(hs):
    assert oat.soat_o("Kali dưới 3,5. (Theo nội dung mục; " + DUOI, {"action": "K < 3.5"}, hs) == []


# ───────── điền bảng ─────────
def test_dien_them_khoa_va_dien_khoa_rong(hs):
    h = bang(",\n".join((MUC1, MUC2, MUC3)))
    moi, loi = oat.dien_bang(h, {"ITEM-01": O_NHAN, "ITEM-03": 'Đau "nhói" thì ngừng, không quá 30 phút. (Theo nội dung mục; ' + DUOI}, hs, phan_tich)
    assert loi == []
    d = phan_tich(moi)
    assert d["items"][0]["safety"] == O_NHAN
    assert d["items"][2]["safety"].startswith('Đau "nhói"')
    assert "safety" not in d["items"][1]
    goc = phan_tich(h)
    for x, y in zip(goc["items"], d["items"]):
        assert {k: v for k, v in x.items() if k != "safety"} == {k: v for k, v in y.items() if k != "safety"}
    assert moi.split("const DATA")[0] == h.split("const DATA")[0] and moi.split("▲▲▲ HẾT")[1] == h.split("▲▲▲ HẾT")[1]


@pytest.mark.parametrize("ma,cum", [("ITEM-02", "không phải mục «Áp dụng»"), ("ITEM-09", "không có mục này")])
def test_dien_tu_choi_muc_sai(hs, ma, cum):
    h = bang(",\n".join((MUC1, MUC2)))
    moi, loi = oat.dien_bang(h, {ma: O_NHAN}, hs, phan_tich)
    assert moi == h and cum in loi[0]


def test_dien_khong_ghi_de_o_da_co_chu(hs):
    h = bang(MUC1.replace("action:", 'safety:"Bác sĩ viết", action:'))
    moi, loi = oat.dien_bang(h, {"ITEM-01": O_NHAN}, hs, phan_tich)
    assert moi == h and "không ghi đè" in loi[0]


def test_dien_mot_o_hong_thi_ca_bang_khong_doi(hs):
    h = bang(",\n".join((MUC1, MUC3)))
    moi, loi = oat.dien_bang(h, {"ITEM-01": O_NHAN, "ITEM-03": "Tập 45 phút. (Theo nội dung mục; " + DUOI}, hs, phan_tich)
    assert moi == h and loi == ["ITEM-03: con số không có trong mục: 45"]


def test_dien_doc_lai_thay_khac_thi_khong_ghi(hs):
    h = bang(MUC1)
    dem = []

    def doc_sai(s):
        d = phan_tich(s)
        dem.append(1)
        if len(dem) > 1:
            d["items"][0]["gradeLevel"] = "high"
        return d
    moi, loi = oat.dien_bang(h, {"ITEM-01": O_NHAN}, hs, doc_sai)
    assert moi == h and "ngoài ô an toàn" in loi[0]


def test_dien_ca_kho_ten_ngan_khai_hai_lan_thieu_bang(tmp_path, hs):
    (tmp_path / "WebDashboard_EBM_VanDeCuThe_A_20261223.html").write_text(bang(MUC1), encoding="utf-8", newline="\n")
    kq, loi = oat.dien([{"b": "A_20261223", "id": "ITEM-01", "safety": O_NHAN}], tmp_path, hs, phan_tich)
    assert loi == [] and kq[0]["ten"] == "WebDashboard_EBM_VanDeCuThe_A_20261223.html" and kq[0]["cu"] != kq[0]["moi"]
    _, loi = oat.dien([{"b": "A_20261223", "id": "ITEM-01", "safety": O_NHAN}] * 2, tmp_path, hs, phan_tich)
    assert any("khai hai lần" in x for x in loi)
    _, loi = oat.dien([{"b": "B_20261223", "id": "ITEM-01", "safety": O_NHAN}], tmp_path, hs, phan_tich)
    assert "không thấy bảng" in loi[0]


def _chay_dien(tmp_path, monkeypatch, hs, *them, o=O_NHAN):
    monkeypatch.setattr(oat, "nap", lambda tep=None: hs)
    tc = oat._nap_cu("thay_chu_hang_loat")
    goc = oat.dien
    monkeypatch.setattr(oat, "dien", lambda kh, dash, h: goc(kh, dash, h, phan_tich))
    monkeypatch.setattr(tc, "cong_dat", lambda *a: None)
    kh = tmp_path / "kh.json"
    kh.write_text(json.dumps([{"b": "A_20261223", "id": "ITEM-01", "safety": o}], ensure_ascii=False), encoding="utf-8")
    return oat.main(["--dash", str(tmp_path), "--dien", str(kh), "--luu", str(tmp_path / "luu"), *them])


def test_lenh_dien_chay_kho_roi_ghi_dung_ma(tmp_path, monkeypatch, hs, capsys):
    p = tmp_path / "WebDashboard_EBM_VanDeCuThe_A_20261223.html"
    p.write_text(bang(MUC1), encoding="utf-8", newline="\n")
    assert _chay_dien(tmp_path, monkeypatch, hs) == 0
    assert "safety" not in p.read_text(encoding="utf-8")
    ma = re.search(r"Mã kế hoạch: (\w+)", capsys.readouterr().out)[1]
    monkeypatch.undo()
    assert _chay_dien(tmp_path, monkeypatch, hs, "--ap-dung", "--ma", "sai") == 3
    assert "safety" not in p.read_text(encoding="utf-8")
    monkeypatch.undo()
    assert _chay_dien(tmp_path, monkeypatch, hs, "--ap-dung", "--ma", ma) == 0
    assert O_NHAN in p.read_text(encoding="utf-8") and list((tmp_path / "luu").glob("thay-chu-*/*.html"))


def test_lenh_dien_cong_khong_dat_thi_khong_ghi(tmp_path, monkeypatch, hs, capsys):
    p = tmp_path / "WebDashboard_EBM_VanDeCuThe_A_20261223.html"
    p.write_text(bang(MUC1), encoding="utf-8", newline="\n")
    _chay_dien(tmp_path, monkeypatch, hs)
    ma = re.search(r"Mã kế hoạch: (\w+)", capsys.readouterr().out)[1]
    tc = oat._nap_cu("thay_chu_hang_loat")
    monkeypatch.setattr(tc, "cong_dat", lambda *a: "cổng hỏng")
    monkeypatch.setattr(sys.modules[oat.__name__], "main", oat.main)
    kh = tmp_path / "kh.json"
    assert oat.main(["--dash", str(tmp_path), "--dien", str(kh), "--ap-dung", "--ma", ma, "--luu", str(tmp_path / "luu")]) == 3
    assert "safety" not in p.read_text(encoding="utf-8")


def test_lenh_dien_o_hong_ma_3(tmp_path, monkeypatch, hs):
    (tmp_path / "WebDashboard_EBM_VanDeCuThe_A_20261223.html").write_text(bang(MUC1), encoding="utf-8", newline="\n")
    assert _chay_dien(tmp_path, monkeypatch, hs, o="Không có dấu máy soạn.") == 3


# ───────── đo kho ─────────
def _muc(**kw):
    return {"bang": "B.html", "id": "ITEM-01", "title": "t", "action": "a", "decision": "apply", "safety": "", **kw}


def test_thieu_o_chi_tinh_ap_dung(hs):
    assert len(oat.thieu_o([_muc(), _muc(decision="consider"), _muc(safety="có")])) == 1


def test_cau_lech_chi_bat_o_may_soan(hs):
    cu = O_NHAN.replace("60 tuổi", "65 tuổi")
    assert oat.cau_lech([_muc(safety=cu)], hs) == [{"khoa": "alpha", "bang": "B.html", "id": "ITEM-01"}]
    assert oat.cau_lech([_muc(safety=O_NHAN)], hs) == []
    assert oat.cau_lech([_muc(safety=cu.replace("chưa qua người kiểm", "bác sĩ đã sửa"))], hs) == []


# ───────── nhãn ─────────
def test_soat_nhan_con_du_can_cu(hs):
    assert oat.soat_nhan(hs["alpha"], NHAN_A) == []


@pytest.mark.parametrize("doi,cum", [
    ({"warnings": ["Bleeding risk"]}, "không còn cụm «age 60 or older»"),
    ({"warnings": ["Bleeding risk is higher from age sixty; age 60 or older"], "contraindications": ["none"]}, "không còn cụm «active bleeding|haemorrhage»"),
    ({"boxed_warning": ["WARNING: DEATH"]}, "cảnh báo đóng khung đã đổi chữ"),
    ({"boxed_warning": None}, "cảnh báo đóng khung đã đổi chữ"),
    ({"contraindications": ["active bleeding; pregnancy"]}, "chống chỉ định đã đổi chữ"),
])
def test_soat_nhan_doi(hs, doi, cum):
    assert cum in oat.soat_nhan(hs["alpha"], {**NHAN_A, **doi})


def test_soat_nhan_bo_sot_chong_chi_dinh_lon():
    r = {**NHAN_A, "contraindications": ["active bleeding; use with MAOIs; pregnancy; second degree AV block"]}
    con = [x for x in oat.soat_nhan(ho_so(), r) if x.startswith("chưa nêu")]
    assert con == [f"chưa nêu chống chỉ định của nhãn: {n}" for n in ("thuốc ức chế MAO", "mang thai", "blốc nhĩ thất")]
    du = ho_so(cau="chảy máu từ 60 tuổi; không dùng cùng thuốc ức chế MAO, khi mang thai", khong_neu={"blốc nhĩ thất": "lý do"})
    assert not [x for x in oat.soat_nhan(du, r) if x.startswith("chưa nêu")]


@pytest.mark.parametrize("nhan,nhom", [
    ("hypersensitivity reactions such as angioedema have occurred", []),
    ("history of angioedema related to previous ACE inhibitor", ["từng phù mạch"]),
    ("hereditary or idiopathic angioedema", ["từng phù mạch"]),
    ("severe hepatic impairment", ["bệnh gan"]),
    ("sick sinus syndrome", ["hội chứng nút xoang"]),
    ("bradycardia", ["nhịp chậm"]),
    ("cardiogenic shock", ["sốc tim"]),
    ("anaphylactic shock", []),
    ("malignant hypertension", ["tăng huyết áp nặng"]),
    ("known thrombophilic conditions", ["tăng đông di truyền"]),
    ("undiagnosed abnormal genital bleeding", ["ra máu âm đạo chưa rõ nguyên nhân"]),
    ("labor and delivery", ["chuyển dạ"]),
    ("younger than 18 years of age following tonsillectomy", ["sau cắt amidan ở trẻ"]),
    ("ischemic bowel disease", ["thiếu máu cục bộ ruột"]),
    ("severe hypersensitivity to milk proteins", ["dị ứng protein sữa"]),
    ("patients with porphyria", ["bệnh porphyrin"]),
    ("rilpivirine-containing products", ["dùng cùng rilpivirin"]),
    ("none", []),
])
def test_nhom_chong_chi_dinh_lon(nhan, nhom):
    assert oat.ccd_lon({"contraindications": [nhan]}) == nhom


def test_nhom_chi_doc_muc_chong_chi_dinh():
    assert oat.ccd_lon({"warnings": ["pregnancy"], "drug_interactions": ["MAOIs"]}) == []


def test_soat_nhan_so_khong_con(hs):
    h = ho_so(can_cu=["active bleeding"])
    assert oat.soat_nhan(h, {**NHAN_A, "warnings": ["Bleeding, 160 mg"]}) == ["không còn số 60"]


def test_ma_gen_khong_tinh_la_con_so():
    h = ho_so(cau="đang chảy máu; kém tác dụng ở người CYP2C19 chuyển hoá kém, HLA-B*58:01", can_cu=["active bleeding"])
    assert oat.soat_nhan(h, NHAN_A) == []


def test_kiem_nhan_bon_loai(hs):
    ngay = {"a-1": "2026-01-01", "b": "2026-06-01", "c": None}
    hs["beta"]["nhan"] = {**hs["beta"]["nhan"], "set_id": "b"}
    hs["gama"]["nhan"] = {**hs["gama"]["nhan"], "set_id": "c"}
    hs["delta"] = ho_so(ten="delta", nhan={**ho_so()["nhan"], "set_id": "d"})
    goi = []

    def hoi(s):
        if s == "d":
            raise OSError("mạng")
        return ngay[s]

    def tai(s):
        goi.append(s)
        return {**NHAN_A, "warnings": ["khác"]}
    kq = oat.kiem_nhan(hs, ngay=hoi, nhan=tai)
    assert goi == ["b"], "nhãn không đổi ngày thì không tải về"
    assert kq["go"] == ["gama"] and kq["hong"] == ["delta"]
    assert kq["doi"]["beta"]["ngay"] == "2026-06-01" and kq["doi"]["beta"]["thay"]
    assert "alpha" not in kq["doi"]


def test_hoi_404_la_da_go_loi_khac_la_hong(monkeypatch):
    import urllib.error

    def mo(yc, timeout=0):
        raise urllib.error.HTTPError(yc.full_url, ma, "x", {}, None)
    monkeypatch.setattr(oat.urllib.request, "urlopen", mo)
    monkeypatch.setattr(oat.time, "sleep", lambda s: None)
    ma = 404
    assert oat.hoi_ngay("x") is None and oat.hoi_nhan("x") is None
    ma = 500
    with pytest.raises(OSError):
        oat.hoi_ngay("x")


def test_chot_nhan(tmp_path):
    p = tmp_path / "s.json"
    p.write_text(json.dumps({"thuoc": {"alpha": ho_so(), "beta": ho_so(can_cu=["không có"])}}, ensure_ascii=False), encoding="utf-8")
    moi = {**NHAN_A, "effective_time": "20260909", "boxed_warning": ["NEW BOX"]}
    kq = oat.chot_nhan(["alpha", "beta", "la"], p, nhan=lambda s: moi)
    d = json.loads(p.read_text(encoding="utf-8"))["thuoc"]
    assert kq[0].startswith("✓") and kq[1].startswith("✗") and kq[2].startswith("✗")
    assert d["alpha"]["nhan"]["ngay"] == "2026-09-09" and oat.soat_nhan(d["alpha"], moi) == []
    assert d["beta"]["nhan"]["ngay"] == "2026-01-01"


def test_chot_nhan_tu_choi_cau_thieu_chong_chi_dinh(tmp_path):
    p = tmp_path / "s.json"
    p.write_text(json.dumps({"thuoc": {"alpha": ho_so()}}, ensure_ascii=False), encoding="utf-8")
    moi = {**NHAN_A, "effective_time": "20260909", "contraindications": ["active bleeding; pregnancy"]}
    assert "mang thai" in oat.chot_nhan(["alpha"], p, nhan=lambda s: moi)[0]
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["thuoc"]["alpha"]["nhan"]["ngay"] == "2026-01-01"
    d["thuoc"]["alpha"]["cau"] += "; chống chỉ định khi mang thai"
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    assert oat.chot_nhan(["alpha"], p, nhan=lambda s: moi)[0].startswith("✓")
    assert json.loads(p.read_text(encoding="utf-8"))["thuoc"]["alpha"]["nhan"]["ccd_lon"] == ["mang thai", "đang chảy máu"]


# ───────── ảnh chụp, hòm việc ─────────
def _anh(tmp_path, monkeypatch, hs, muc=(), hom=HOM, **kw):
    monkeypatch.setattr(oat, "doc_kho", lambda dash: (list(muc), []))
    return oat.ghi_anh(tmp_path, tmp_path, hom, hs, **kw)


def _viec(tmp_path, monkeypatch, hs, hom=HOM):
    monkeypatch.setattr(oat, "nap", lambda tep=None: hs)
    return oat.viec(tmp_path, hom)


def test_viec_chua_co_anh(tmp_path, monkeypatch, hs):
    ra, tt, chua = _viec(tmp_path, monkeypatch, hs)
    assert not ra and not tt and "chưa hỏi nhãn lần nào" in chua[0]


def test_viec_nhan_doi_thieu_o_cau_cu(tmp_path, monkeypatch, hs):
    muc = [_muc(), _muc(id="ITEM-02", safety=O_NHAN.replace("60", "65"))]
    _anh(tmp_path, monkeypatch, hs, muc, ngay=lambda s: "2026-06-01", nhan=lambda s: {**NHAN_A, "boxed_warning": ["X"]})
    ra, tt, chua = _viec(tmp_path, monkeypatch, hs)
    chu = " ".join(x[2] for x in ra)
    assert {x[1] for x in ra} == {"🛎"} and not chua
    assert "3 thuốc đã đổi" in chu and "1 ô an toàn còn chép câu cũ" in chu and "1/2 mục" in chu
    for h in hs.values():                                         # đã chốt theo nhãn mới ⇒ hết báo, không phải đợi lượt hỏi sau
        h["nhan"]["ngay"] = "2026-06-01"
    assert "đã đổi" not in " ".join(x[2] for x in _viec(tmp_path, monkeypatch, hs)[0])


def test_viec_nhan_moi_van_du_can_cu_thi_im(tmp_path, monkeypatch, hs):
    for k in ("beta", "gama"):
        hs[k].update(cau="chảy máu")
    _anh(tmp_path, monkeypatch, hs, ngay=lambda s: "2026-06-01", nhan=lambda s: NHAN_A)
    ra, tt, chua = _viec(tmp_path, monkeypatch, hs)
    assert not ra and not chua and "3 nhãn có bản mới, 0 câu phải đọc lại" in tt[0]


def _hong(s):
    raise OSError("mạng")


def test_hoi_hong_khong_thanh_khong_doi(tmp_path, monkeypatch, hs):
    d = _anh(tmp_path, monkeypatch, hs, ngay=_hong)
    assert d["ngay"] == "" and len(d["nhan"]["hong"]) == 3
    assert any("chưa hỏi được" in x for x in _viec(tmp_path, monkeypatch, hs)[2])
    assert oat.can_lam_moi(tmp_path, HOM) == "" and oat.can_lam_moi(tmp_path, HOM + dt.timedelta(1))


def test_hoi_hong_giu_dieu_da_biet(tmp_path, monkeypatch, hs):
    _anh(tmp_path, monkeypatch, hs, ngay=lambda s: "2026-06-01", nhan=lambda s: {**NHAN_A, "boxed_warning": ["X"]})
    d = _anh(tmp_path, monkeypatch, hs, hom=HOM + dt.timedelta(8), ngay=_hong)
    assert set(d["nhan"]["doi"]) == {"alpha", "beta", "gama"} and d["ngay"] == HOM.isoformat()


def test_anh_cu_thi_noi_chua_do(tmp_path, monkeypatch, hs):
    _anh(tmp_path, monkeypatch, hs, ngay=lambda s: "2026-01-01")
    assert not _viec(tmp_path, monkeypatch, hs, HOM + dt.timedelta(21))[2]
    assert "lần hỏi được gần nhất" in _viec(tmp_path, monkeypatch, hs, HOM + dt.timedelta(22))[2][0]


def test_kiem_theo_han(tmp_path, monkeypatch, hs):
    assert oat.can_lam_moi(tmp_path / "khong-co", HOM) == ""
    assert oat.can_lam_moi(tmp_path, HOM) == "chưa hỏi lần nào"
    _anh(tmp_path, monkeypatch, hs, ngay=lambda s: "2026-01-01")
    assert oat.can_lam_moi(tmp_path, HOM + dt.timedelta(6)) == "" and oat.can_lam_moi(tmp_path, HOM + dt.timedelta(7))


def test_phong_nen(monkeypatch, tmp_path):
    monkeypatch.setattr(oat.Path, "home", lambda: tmp_path)
    goi = []
    assert not oat.phong_nen()
    assert oat.phong_nen(lambda *a, **k: goi.append(a)) and goi[0][0][-1] == "--ghi"
    assert not oat.phong_nen(lambda *a, **k: goi.append(a)), "đang có lượt khác thì không phóng thêm"


# ───────── nối dây ─────────
def test_noi_vao_hom_viec_va_tu_sua(monkeypatch, tmp_path):
    import tu_de_xuat_viec as tdx
    (tmp_path / oat.TEN_ANH).write_text(json.dumps({"ngay": HOM.isoformat(), "thu_gan_nhat": HOM.isoformat(), "so_thuoc": 234, "bang_hong": [],
                                                    "nhan": {"doi": {}, "go": [], "hong": []}, "ap_dung": 9, "thieu": {"B.html": 4}, "lech": []}), encoding="utf-8")
    assert any("4/9 mục" in x[2] for x in tdx.giac_quan_o_an_toan_thuoc(tmp_path, HOM))
    s = (GOC / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    assert re.search(r"^    de_xuat \+= giac_quan_o_an_toan_thuoc\(\)", s, re.M)
    import tu_sua_chua as tsc
    assert any("tools/o_an_toan_thuoc.py" in x[1] and "--phong-nen" in x[2] and x[3] is False for x in tsc.VIEC_MAY)


def test_canh_bao_c6_chi_dung_lenh():
    import kiem_trinh_bay_dashboard as kt
    assert "o_an_toan_thuoc.py" in kt.CACH_SUA["C6"]


def test_in_thuoc(capsys, monkeypatch, hs):
    assert oat.in_thuoc("alphamat", hs) == 0
    ra = capsys.readouterr().out
    assert "cùng nhóm nhưng không phải thuốc của nhãn này" in ra and "setid=a-1" in ra and "đóng khung" in ra
    oat.in_thuoc("lạ hoắc", hs)
    assert "không phải lời khẳng định thuốc an toàn" in capsys.readouterr().out


def test_main_khong_co_kho_thi_ma_2(tmp_path):
    assert oat.main(["--dash", str(tmp_path / "x")]) == 2


# ───────── năm chỗ đột biến 23/12 từng lọt ─────────
def test_so_trong_o_cu_khong_phai_so_cua_muc(hs):
    o = "Theo dõi mỗi 7 ngày. (Theo nội dung mục; " + DUOI
    assert any("7" in x for x in oat.soat_o(o, {"title": "T", "action": "Theo dõi", "safety": "mỗi 7 ngày"}, hs))


@pytest.mark.parametrize("ten", ["WebDashboard_A_20261223", "WebDashboard_EBM_A_20261223", "WebDashboard_EBM_VanDeCuThe_A_20261223"])
def test_ten_bang_viet_gon_nhan_ca_ba_kieu(tmp_path, hs, ten):
    (tmp_path / f"{ten}.html").write_text(bang(MUC1), encoding="utf-8", newline="\n")
    kq, loi = oat.dien([{"b": "A_20261223", "id": "ITEM-01", "safety": O_NHAN}], tmp_path, hs, phan_tich)
    assert loi == [] and kq[0]["ten"] == ten + ".html"


def test_viec_nhan_go_hong_mot_phan_bang_hong(tmp_path, monkeypatch, hs):
    monkeypatch.setattr(oat, "nap", lambda tep=None: hs)
    a = {"ngay": "2026-12-23", "thu_gan_nhat": "2026-12-23", "so_thuoc": 3, "ap_dung": 5, "thieu": {}, "lech": [], "bang_hong": ["X.html: lỗi"],
         "nhan": {"doi": {}, "go": ["gama", "da-bo-khoi-so"], "hong": ["beta"]}}
    (tmp_path / oat.TEN_ANH).write_text(json.dumps(a), encoding="utf-8")
    ra, _, chua = oat.viec(tmp_path, HOM)
    assert len(ra) == 1 and ra[0][2].startswith("1 nhãn FDA đã gỡ (gama)")
    assert "nhãn thuốc FDA — 1/3 thuốc không hỏi được" in chua and "ô an toàn — 1 bảng không đọc được" in chua


def test_tu_sua_phong_dung_lenh():
    assert re.search(r'^     \[PY, "tools/o_an_toan_thuoc\.py", "--phong-nen"\]', (GOC / "tools/tu_sua_chua.py").read_text(encoding="utf-8"), re.M)


# ───────────── câu dễ đọc nhầm tác hại thành chống chỉ định ─────────────
@pytest.mark.parametrize("cau,sai", [
    ("chống chỉ định khi hội chứng MEN 2; viêm tuỵ, bệnh túi mật", ["viêm tuỵ, bệnh túi mật"]),
    ("chống chỉ định khi hội chứng MEN 2; có thể gây viêm tuỵ, bệnh túi mật", []),
    ("viêm tuỵ; độc gan; chống chỉ định khi hội chứng MEN 2", []),
    ("chống chỉ định khi đang chảy máu; ngừng 5 ngày trước mổ; khó thở", []),
    ("độc gan: chống chỉ định khi xơ gan; độc thận", ["độc thận"]),
    ("độc thận; chống chỉ định khi xơ gan; độc gan", ["độc gan"]),
])
def test_ve_sau_danh_sach_chong_chi_dinh(cau, sai):
    assert oat.de_doc_nham(cau) == sai


def test_soat_nhan_bao_cau_de_doc_nham():
    r = {"contraindications": ["pregnancy"]}
    h = {"cau": "chống chỉ định khi mang thai; độc gan", "can_cu": ["pregnancy"],
         "nhan": {"hop_den": oat.bam_o(r, "boxed_warning"), "chong_chi_dinh": oat.bam_o(r, "contraindications")}}
    assert oat.soat_nhan(h, r) == ["dễ đọc nhầm thành chống chỉ định: «độc gan»"]
    h["cau"] = "chống chỉ định khi mang thai; có thể gây độc gan"
    assert oat.soat_nhan(h, r) == []


def test_so_that_khong_con_cau_de_doc_nham():
    assert {k: x for k, h in oat.nap().items() if (x := oat.de_doc_nham(h["cau"]))} == {}


# ───────── nhãn hãng, không phải nhãn đóng gói lại (24/12/2026) ─────────
def nhan_fda(ma: str, ngay: str, hang: str, goc: bool, so: str = "ANDA1", chat=("ALPHA",), **kw) -> dict:
    o = {"manufacturer_name": [hang], "substance_name": list(chat), "route": ["ORAL"], "product_type": ["HUMAN PRESCRIPTION DRUG"],
         "application_number": [so], "brand_name": ["Alpha"], "generic_name": ["ALPHA"]}
    return {**NHAN_A, "set_id": ma, "effective_time": ngay, "openfda": {**o, **({"is_original_packager": [True]} if goc else {})}, **kw}


def test_nhan_hang_ba_trang_thai():
    assert oat.nhan_hang(nhan_fda("x", "20260101", "H", True)) is True
    assert oat.nhan_hang(nhan_fda("x", "20260101", "H", False)) is False
    assert oat.nhan_hang({"openfda": {}}) is None and oat.nhan_hang({}) is None


def test_tim_nhan_hang_thuoc_goc_lay_moi_nhat_dung_hoat_chat():
    ds = [nhan_fda("cu", "20250101", "A", True), nhan_fda("moi", "20260601", "B", True), nhan_fda("chia-le", "20261201", "C", False),
          nhan_fda("phoi-hop", "20261130", "D", True, chat=("ALPHA", "BETA"))]
    hoi = []
    kq = oat.tim_nhan_hang(nhan_fda("x", "20261220", "C", False), tai=lambda q: hoi.append(q) or {"results": ds})
    assert [x["set_id"] for x in kq] == ["moi", "cu"] and len(hoi) == 1 and "ANDA" not in hoi[0]


def test_tim_nhan_hang_biet_duoc_theo_so_dang_ky_truoc():
    """Xarelto đóng gói lại phải về nhãn Janssen, không về thuốc gốc rivaroxaban dù nhãn đó mới hơn."""
    r = nhan_fda("x", "20261204", "Kho", False, so="NDA9")

    def tai(q):
        return {"results": [nhan_fda("biet-duoc", "20260910", "Hãng", True, so="NDA9")]} if "NDA9" in q else {"results": [nhan_fda("goc", "20261021", "G", True)]}
    assert [x["set_id"] for x in oat.tim_nhan_hang(r, tai=tai)] == ["biet-duoc"]
    assert [x["set_id"] for x in oat.tim_nhan_hang(r, tai=lambda q: None if "NDA9" in q else tai(q))] == ["goc"]
    assert oat.tim_nhan_hang({"openfda": {}}, tai=tai) == []


def _so_tam(tmp_path, **nhan) -> Path:
    p, h = tmp_path / "s.json", ho_so()
    h["nhan"].update({"hang": "Kho", "nhan_goc": False, **nhan})
    p.write_text(json.dumps({"thuoc": {"alpha": h}}, ensure_ascii=False), encoding="utf-8")
    return p


def test_doi_nhan_goc_chay_kho_roi_ghi(tmp_path):
    p = _so_tam(tmp_path)
    truoc, moi = p.read_bytes(), nhan_fda("b-2", "20260505", "Hãng B", True)
    kw = {"nhan": lambda s: nhan_fda(s, "20261220", "Kho", False), "tim": lambda r: [moi]}
    assert oat.doi_nhan_goc([], p, **kw)[0].startswith("✓") and p.read_bytes() == truoc
    oat.doi_nhan_goc([], p, ghi=True, **kw)
    n = json.loads(p.read_text(encoding="utf-8"))["thuoc"]["alpha"]["nhan"]
    assert (n["set_id"], n["ngay"], n["hang"], n["nhan_goc"]) == ("b-2", "2026-05-05", "Hãng B", True)
    assert n["hop_den"] == oat.bam_o(moi, "boxed_warning")
    assert oat.con_dong_goi_lai(json.loads(p.read_text(encoding="utf-8"))["thuoc"]) == []


def test_doi_nhan_goc_cau_mat_can_cu_thi_bao_khong_lui_ve_nhan_cu_hon(tmp_path):
    """Ca simvastatin: nhãn hãng mới nhất bỏ một chống chỉ định thì phải báo để đọc, không lùi về nhãn hãng cũ còn khớp câu."""
    p = _so_tam(tmp_path)
    truoc = p.read_bytes()
    ds = [nhan_fda("moi", "20261216", "N", True, contraindications=["hypersensitivity"], warnings=["age 60 or older"]), nhan_fda("cu", "20200101", "O", True)]
    kq = oat.doi_nhan_goc([], p, ghi=True, nhan=lambda s: nhan_fda(s, "20260827", "Kho", False), tim=lambda r: ds)
    assert kq[0].startswith("🛎 alpha: phải đọc nhãn moi") and "active bleeding" in kq[0]
    assert json.loads(p.read_bytes()) == json.loads(truoc)


def test_doi_nhan_goc_khai_tay(tmp_path):
    p = _so_tam(tmp_path)
    khong_khai = {k: v for k, v in nhan_fda("c-3", "20260601", "", True).items() if k != "openfda"}
    assert "@<tên hãng>" in oat.doi_nhan_goc(["alpha=c-3"], p, ghi=True, nhan=lambda s: khong_khai)[0]
    assert "đóng gói lại" in oat.doi_nhan_goc(["alpha=d-4"], p, ghi=True, nhan=lambda s: nhan_fda(s, "20260601", "Kho", False))[0]
    assert oat.doi_nhan_goc(["la"], p)[0].startswith("✗")
    assert not json.loads(p.read_text(encoding="utf-8"))["thuoc"]["alpha"]["nhan"]["nhan_goc"]
    assert oat.doi_nhan_goc(["alpha=c-3@Novo Nordisk"], p, ghi=True, nhan=lambda s: khong_khai)[0].startswith("✓")
    n = json.loads(p.read_text(encoding="utf-8"))["thuoc"]["alpha"]["nhan"]
    assert (n["set_id"], n["hang"], n["nhan_goc"], n["ten"]) == ("c-3", "Novo Nordisk", True, "alpha")
    assert oat.chot_nhan(["alpha"], p, nhan=lambda s: khong_khai)[0].startswith("✓")
    assert json.loads(p.read_text(encoding="utf-8"))["thuoc"]["alpha"]["nhan"]["hang"] == "Novo Nordisk"


def test_doi_nhan_goc_khong_thay_va_hoi_hong(tmp_path):
    p = _so_tam(tmp_path)
    assert oat.doi_nhan_goc([], p, nhan=lambda s: nhan_fda(s, "20260601", "Kho", False), tim=lambda r: [])[0].startswith("⚪ alpha: chưa tìm được")
    assert oat.doi_nhan_goc([], p, nhan=_hong)[0].startswith("⚪ alpha: không hỏi được")


def test_chot_nhan_tu_choi_nhan_dong_goi_lai(tmp_path):
    p = _so_tam(tmp_path)
    assert "đóng gói lại của Kho" in oat.chot_nhan(["alpha"], p, nhan=lambda s: nhan_fda(s, "20261220", "Kho", False))[0]
    assert json.loads(p.read_text(encoding="utf-8"))["thuoc"]["alpha"]["nhan"]["ngay"] == "2026-01-01"


def test_hom_viec_va_man_hinh_noi_nhan_dong_goi_lai(tmp_path, monkeypatch, hs, capsys):
    hs["alpha"]["nhan"]["nhan_goc"] = False
    _anh(tmp_path, monkeypatch, hs, ngay=lambda s: "2026-01-01")
    ra, _, _ = _viec(tmp_path, monkeypatch, hs)
    assert len(ra) == 1 and "1 câu an toàn đang dựa trên nhãn đóng gói lại" in ra[0][2] and "alpha" in ra[0][2] and ra[0][3].endswith("--nhan-goc")
    oat.in_thuoc("thuốc alpha", hs)
    assert "nhãn đóng gói lại" in capsys.readouterr().out
    oat.in_thuoc("beta", hs)
    assert "nhãn đóng gói lại" not in capsys.readouterr().out


def test_lenh_nhan_goc_chay_kho_mac_dinh(monkeypatch, capsys):
    goi = []
    monkeypatch.setattr(oat, "doi_nhan_goc", lambda ds, ghi=False: goi.append((ds, ghi)) or ["✓ a", "🛎 b"])
    assert oat.main(["--nhan-goc"]) == 0 and oat.main(["--nhan-goc", "a", "--ap-dung"]) == 0
    assert goi == [([], False), (["a"], True)] and "Chạy khô, sẽ đổi 1 nhãn · 1 phải đọc" in capsys.readouterr().out
    monkeypatch.setattr(oat, "doi_nhan_goc", lambda ds, ghi=False: ["✗ la: không có trong sổ"])
    assert oat.main(["--nhan-goc", "la"]) == 3


def test_soat_nhan_bo_qua_dau_gach_noi():
    h = ho_so(cau="từng huyết khối tĩnh mạch sâu", can_cu=["history of deep vein thrombosis", "second- or third-degree"])
    r = {"contraindications": ["History of deep-vein  thrombosis; second- or third- degree heart block"]}
    assert not [x for x in oat.soat_nhan(h, r) if "cụm" in x]
    assert [x for x in oat.soat_nhan(h, {"contraindications": ["deep-vein thrombosis"]}) if "cụm" in x]


def test_so_that_gan_het_la_nhan_hang():
    """Còn sót thì hòm việc nêu tên từng thuốc; sổ thật không được quay lại dùng hàng loạt nhãn đóng gói lại."""
    d = oat.nap()
    assert d["semaglutid"]["nhan"]["hang"] == "Novo Nordisk" and len(oat.con_dong_goi_lai(d)) * 20 < len(d)


def test_khung_canh_bao_chi_co_tieu_de_la_khong_co():
    assert oat.bam_o({"boxed_warning": ["BOXED WARNING"]}, "boxed_warning") == "" != oat.bam_o({"boxed_warning": ["WARNING: SUICIDALITY"]}, "boxed_warning")


def test_chot_nhan_giu_ten_hang_da_doc_tren_nhan(tmp_path):
    """Hãng do người đọc nhãn ghi; openFDA khai thiếu cờ về sau không được biến nhãn đó thành nhãn đóng gói lại."""
    p = _so_tam(tmp_path, hang="Novo Nordisk", nhan_goc=True)
    assert oat.chot_nhan(["alpha"], p, nhan=lambda s: nhan_fda(s, "20261220", "NOVO", False))[0].startswith("✓")
    n = json.loads(p.read_text(encoding="utf-8"))["thuoc"]["alpha"]["nhan"]
    assert (n["hang"], n["nhan_goc"], n["ngay"]) == ("Novo Nordisk", True, "2026-12-20")
