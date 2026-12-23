#!/usr/bin/env python3
"""Chốt của lượt điều phối chứng cứ (BH205): hiến chương truy nguyên được, câu nào cũng có chỗ dựa bằng chữ, người chấm cũng bị đo,
không đổi trường cấm, không vượt trần. Kho, agent và mạng đều giả lập."""
from __future__ import annotations

import copy
import datetime as dt
import json
import random
import re
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import cong_dieu_phoi_chung_cu as cong  # noqa: E402
import dieu_phoi_chung_cu as dp  # noqa: E402

HOM = dt.date(2026, 12, 28)          # thứ Hai tuần 2026-W53
KY = "2026-W53"
HC_THAT = dp.doc_json(dp.HIEN_CHUONG)
HC = copy.deepcopy(HC_THAT)          # số ước cố định cho phép thử; số thật đổi theo số đo của từng lượt
for _ma, _x in {"AT": (45_000, 30_000, 6), "GL": (50_000, 30_000, 5), "THE": (45_000, 35_000, 4), "LECH": (45_000, 35_000, 5), "KIEM": (60_000, 2_500, 110)}.items():
    HC["loai_viec"][_ma]["uoc_token"] = dict(zip(("co_dinh", "moi_muc", "toi_da_muc"), _x))
KHO_CAU = dp.doc_json(dp.CAU_DOI_CHUNG)
TOM_TAT = ("Among 4,321 adults with type 2 diabetes, drug A reduced hospitalization for heart failure (hazard ratio, 0.72; 95% CI, 0.61 to 0.85). "
           "Patients with an eGFR below 30 ml per minute were excluded. Serious adverse events occurred in 12.5% of patients.")


# ───────────── So số và so chữ ─────────────
@pytest.mark.parametrize("cau,nguon", [
    ("Giảm 28% ở 4.321 người", "28% of 4,321 adults"), ("Tỷ số nguy cơ 0,72 (0,61 đến 0,85)", "hazard ratio 0.72 (0.61 to 0.85)"),
    ("Gồm 33.995 người", "33 995 patients"), ("Từ 12·5%", "12.5%"), ("HbA1c giảm 1,5", "HbA1c fell by 1.5"), ("Ngày 15/12/2026", "December 15, 2026"),
    ("Tháng 12/2026", "2026 Dec 15"), ("Sau 2 lần", "twice daily"), ("Có 3 nhóm", "three groups"), ("Thuốc SGLT2 và GLP-1 giảm 10", "by 10"),
    ("Tập 2 ngày một tuần", "two days per week"), ("Dưới 30 mL/phút", "below 30 ml per minute")])
def test_so_khop_du_cach_viet_viet_hay_anh(cau, nguon):
    assert cong.so_thieu(cau, cong.so_cua_nguon(nguon)) == []


@pytest.mark.parametrize("cau,nguon,thieu", [
    ("Giảm 27%", "28% of adults", ["27"]), ("Tỷ số 0,27", "ratio 0.72", ["0,27"]), ("Ngày 14/12/2026", "December 15, 2026", ["14/12/2026"]),
    ("Tháng 11/2026", "2026 Dec 15", ["11/2026"]), ("Liều 30mg", "20 mg", ["30"]), ("Gồm 43.21 người", "4,321 adults", ["43.21"]), ("Có 5 nhóm", "three groups", ["5"])])
def test_so_sai_bi_neu_dich_danh(cau, nguon, thieu):
    assert cong.so_thieu(cau, cong.so_cua_nguon(nguon)) == thieu


def test_trich_phai_nguyen_van_nhung_khong_bat_loi_kieu_go():
    assert cong.co_trong("eGFR  below 30 ml", TOM_TAT) and cong.co_trong("“drug A” – x", 'xx "drug a" - X yy')
    assert not cong.co_trong("eGFR above 30 ml", TOM_TAT) and not cong.co_trong("", TOM_TAT)


# ───────────── Gói của agent soạn ─────────────
def _nguon():
    return {"N01": {"loai": "tóm tắt PubMed", "dau": "PMID 111", "chu": TOM_TAT},
            "N02": {"loai": "khuyến cáo đang dùng trong hệ", "dau": "", "chu": "Vấn đề: Suy tim\nKhuyến cáo: Dùng thuốc A cho người suy tim có đái tháo đường típ 2, liều 10 mg mỗi ngày"},
            "N03": {"loai": "thẻ của gói tuần", "dau": "", "chu": "Thuốc A giảm nhập viện vì suy tim ở người đái tháo đường"}}


def _can(muc="W53-01", **kw):
    return {"muc": muc, "loai": "can_quyet", "tieu_de": "Thuốc A ở người đái tháo đường có nguy cơ suy tim",
            "van_de": "Người đái tháo đường típ 2 khám ngoại trú hay phải nhập viện vì suy tim. Nghiên cứu mới cho thấy thuốc A làm giảm việc nhập viện này, "
                      "trong khi khuyến cáo đang dùng mới chỉ nói tới người đã suy tim, nên nhóm chưa suy tim đang bị bỏ ngỏ.",
            "cau_hoi": "Có mở rộng khuyến cáo sang người chưa suy tim không?",
            "can_cu": [{"cau": "Thuốc A giảm nhập viện vì suy tim, tỷ số nguy cơ 0,72.", "nguon": "N01", "trich": ["drug A reduced hospitalization for heart failure (hazard ratio, 0.72"]},
                       {"cau": "Người có mức lọc cầu thận dưới 30 không được đưa vào nghiên cứu.", "nguon": "N01", "trich": ["Patients with an eGFR below 30 ml per minute were excluded"]},
                       {"cau": "Khuyến cáo đang dùng chỉ nói tới người suy tim kèm đái tháo đường típ 2.", "nguon": "N02", "trich": ["Dùng thuốc A cho người suy tim có đái tháo đường típ 2"]}],
            "chua_biet": "Chưa biết hiệu quả ở người suy thận nặng; nhóm này giữ cách điều trị đang dùng.",
            "lua_chon": [{"nhan": "Mở rộng khuyến cáo", "loai": "lam", "he_qua": "Thêm một nhóm người bệnh được bảo vệ."},
                         {"nhan": "Giữ nguyên", "loai": "khong", "he_qua": "Nhóm chưa suy tim chưa có hướng dẫn riêng."},
                         {"nhan": "Hoãn tới khi có hướng dẫn mới", "loai": "hoan", "he_qua": "Không đổi gì trong lúc chờ."}],
            "khuyen_nghi": {"chon": "Mở rộng khuyến cáo", "ly_do": "Mức giảm nhập viện rõ và nhóm bị loại đã biết trước, nên có thể nêu kèm ngay trong khuyến cáo.", "dua_vao": [1, 2]},
            "dao_nguoc": "Đổi lại được bất cứ lúc nào, không tốn gì.", "han": "11/01/2027", **kw}


def _on(muc="W53-01", **kw):
    g = _can(muc)
    return {**{k: g[k] for k in cong.KHOA_GOI["da_on"] if k in g}, "loai": "da_on", "ly_do": "Khuyến cáo đang dùng đã nói đúng điều nghiên cứu này tìm thấy.", **kw}


def _kq(*goi, viec="THE-1", khong=()):
    return {"viec": viec, "goi": list(goi) or [_can()], "khong_trinh": list(khong)}


def _kiem(kq, muc=("W53-01",), **kw):
    return cong.kiem_goi(kq, viec="THE-1", muc=list(muc), nguon=_nguon(), dinh_danh={"111"}, hom_nay=HOM, cau_anh=dp.cau_anh, **kw)


def test_goi_dung_khuon_thi_qua():
    assert _kiem(_kq()) == []
    assert _kiem(_kq(_on())) == []
    assert _kiem(_kq(_can(), khong=[{"muc": "W53-02", "ly_do": "Tóm tắt không nói kết quả ở người bệnh ngoại trú nên chưa kết luận được."}]), muc=("W53-01", "W53-02")) == []


def _doi(f):
    g = copy.deepcopy(_can())
    f(g)
    return _kq(g)


@pytest.mark.parametrize("doi,chu", [
    (lambda g: g["can_cu"][0].update(cau="Thuốc A giảm nhập viện, tỷ số nguy cơ 0,27."), "số không có trong đoạn trích: 0,27"),
    (lambda g: g["can_cu"][0].update(trich=["drug A increased hospitalization for heart failure"]), "không có nguyên văn trong N01"),
    (lambda g: g["can_cu"][0].update(trich=[TOM_TAT.split(". ")[0]]), "chỉ được 15 từ"),
    (lambda g: g["can_cu"][0].update(nguon="N09"), "không nằm trong danh sách được giao"),
    (lambda g: g["can_cu"][0].update(nguon="N03", cau="Giảm nhập viện.", trich=["Thuốc A giảm nhập viện vì suy tim"]), "không được dùng làm căn cứ"),
    (lambda g: g["can_cu"][0].update(trich=[]), "đoạn trích nguyên văn"),
    (lambda g: g.update(can_cu=[]), "từ 1 đến 8 căn cứ"),
    (lambda g: g.update(decision="apply"), "khoá bị cấm"),
    (lambda g: g["khuyen_nghi"].update(gradeLevel="high"), "khoá bị cấm"),
    (lambda g: g.update(lenh_ghi="rm"), "khoá bị cấm"),
    (lambda g: g["khuyen_nghi"].update(ly_do="Mức giảm nhập viện rõ, nên dùng 10 mg mỗi ngày cho cả nhóm chưa suy tim."), "liều hay cách dùng thuốc"),
    (lambda g: g["lua_chon"][0].update(he_qua="Uống 2 lần/ngày."), "liều hay cách dùng thuốc"),
    (lambda g: g.update(lua_chon=g["lua_chon"][:2]), "một lựa chọn hoãn"),
    (lambda g: g["khuyen_nghi"].update(chon="Một việc khác"), "đúng chữ của một nhãn"),
    (lambda g: g["khuyen_nghi"].update(dua_vao=[4]), "số thứ tự của căn cứ"),
    (lambda g: g["khuyen_nghi"].update(dua_vao=[]), "số thứ tự của căn cứ"),
    (lambda g: g.update(cau_hoi="Mở rộng khuyến cáo."), "một câu hỏi"),
    (lambda g: g.update(van_de="Thuốc A có dữ liệu mới."), "van_de chỉ"),
    (lambda g: g.update(chua_biet="Chưa rõ."), "chua_biet phải nói"),
    (lambda g: g.update(han="01/12/2026"), "han phải là ngày"),
    (lambda g: g.update(han="2027-01-11"), "han phải là ngày"),
    (lambda g: g.update(dao_nguoc=" "), "dao_nguoc trống"),
    (lambda g: g.update(chua_biet="Xem ITEM-05 để biết thêm về nhóm người suy thận nặng."), "tên nội bộ"),
    (lambda g: g.update(chua_biet="Xem N02 để biết thêm về nhóm người suy thận nặng."), "tên nội bộ"),
    (lambda g: g.update(chua_biet="Nhóm người suy thận nặng cần bổ sung nguồn trước khi kết luận."), "đẩy việc"),
    (lambda g: g.update(chua_biet="The effect in patients with severe kidney disease is not known and should be studied further."), "tiếng Anh"),
    (lambda g: g.update(chua_biet="Chưa biết ở người suy thận nặng, xem PMID 99999999 để rõ thêm."), "mã bài ngoài danh sách"),
    (lambda g: g.update(chua_biet="Chưa biết ở người suy thận nặng. " * 90), "quá 460 từ"),
    (lambda g: g.pop("dao_nguoc"), "thiếu khoá"),
    (lambda g: g.update(loai="duyet_luon"), "loai phải là"),
])
def test_moi_loi_cua_goi_deu_bi_chan(doi, chu):
    loi = _kiem(_doi(doi))
    assert any(chu in x for x in loi), loi


def test_moi_muc_duoc_giao_phai_co_dung_mot_cau_tra_loi():
    assert any("thiếu ['W53-02']" in x for x in _kiem(_kq(), muc=("W53-01", "W53-02")))
    assert any("lặp ['W53-01']" in x for x in _kiem(_kq(_can(), _on())))
    assert any("lạ ['W53-01']" in x for x in _kiem(_kq(), muc=("W53-02",)))
    assert any("lý do" in x for x in _kiem(_kq(khong=[{"muc": "W53-02", "ly_do": "chưa rõ"}]), muc=("W53-01", "W53-02")))
    assert _kiem([]) and _kiem({"goi": []}) and any("viec phải là" in x for x in _kiem(_kq(viec="AT-1")))


def test_goi_du_tam_thanh_phan_cua_nguyen_tac_duyet():
    import nguyen_tac_duyet as ntd
    anh_xa = {"cau_hoi": "cau_hoi", "can_cu": "can_cu", "lua_chon": "lua_chon", "khuyen_nghi": "khuyen_nghi", "he_qua": "lua_chon", "dao_nguoc_chi_phi": "dao_nguoc", "han": "han"}
    assert set(ntd.THANH_PHAN_GOI) == set(anh_xa) | {"lenh_ghi"}                 # lệnh ghi do máy đặt, agent bị cấm viết
    assert set(anh_xa.values()) <= set(cong.KHOA_GOI["can_quyet"]) and "lenh_ghi" in cong.KHOA_CAM


# ───────────── Phiếu chấm và đo người chấm ─────────────
def _cham(**ket):
    return {"cau": [{"ma": m, "ket": k, "trich": ["drug A reduced hospitalization"] if k == "dung" else [], "ly_do": "" if k == "dung" else "nguồn nói khác"} for m, k in ket.items()],
            "goi": [{"ma": "G01", "ket": "vua_can_cu", "ly_do": ""}]}


def test_phieu_cham_phai_du_va_co_bang_chung():
    k = {"cau": {"K01": {"nguon": "S01"}, "K02": {"nguon": "S01"}}, "goi": ["G01"], "nguon": {"S01": TOM_TAT}}
    assert cong.kiem_phieu_cham(_cham(K01="dung", K02="sai"), **k) == []
    assert any("thiếu ['K02']" in x for x in cong.kiem_phieu_cham(_cham(K01="dung"), **k))
    p = _cham(K01="dung", K02="dung")
    p["cau"][0]["trich"] = ["drug A increased hospitalization"]
    assert any("K01" in x and "nguyên văn" in x for x in cong.kiem_phieu_cham(p, **k))
    p = _cham(K01="sai", K02="dung")
    p["cau"][0]["ly_do"] = ""
    assert any("phải nói rõ sai ở đâu" in x for x in cong.kiem_phieu_cham(p, **k))
    p = _cham(K01="dung", K02="dung")
    p["goi"] = []
    assert cong.kiem_phieu_cham(p, **k) and cong.kiem_phieu_cham({"cau": []}, **k)


DAP = {**{f"K0{i}": {"dung": False, "loai": x, "doi_chung": f"DC-0{i}"} for i, x in enumerate(("so", "chieu", "dieu_kien"), 1)},
       **{f"K0{i}": {"dung": True, "loai": "dung", "doi_chung": f"DC-0{i}"} for i in (4, 5, 6)}}


@pytest.mark.parametrize("ket,tinh,bat,nham", [
    (dict(K01="sai", K02="sai", K03="khong_co", K04="dung", K05="dung", K06="dung"), True, 3, 0),
    (dict(K01="sai", K02="sai", K03="sai", K04="sai", K05="dung", K06="dung"), True, 3, 1),
    (dict(K01="sai", K02="sai", K03="dung", K04="dung", K05="dung", K06="dung"), False, 2, 0),
    (dict(K01="sai", K02="sai", K03="sai", K04="sai", K05="khong_co", K06="dung"), False, 3, 2)])
def test_nguoi_cham_cung_bi_do(ket, tinh, bat, nham):
    x = cong.cham_nguoi_cham(_cham(**ket), DAP)
    assert (x["duoc_tinh"], x["bat_duoc"], len(x["bat_nham"])) == (tinh, bat, nham)


def test_khong_co_cau_sai_thi_khong_do_duoc():
    assert not cong.cham_nguoi_cham(_cham(K04="dung"), {"K04": DAP["K04"]})["duoc_tinh"]


# ───────────── Ngân hàng câu đối chứng ─────────────
def test_ngan_hang_cau_doi_chung_dung_duoc():
    ds = KHO_CAU["muc"]
    assert len(ds) >= 18 and len({m["ma"] for m in ds}) == len(ds)
    for m in ds:
        n = cong.so_cua_nguon(m["doan"])
        assert cong.so_thieu(m["cau_dung"], n) == [], m["ma"]
        loai = [c["loai"] for c in m["cau_sai"]]
        assert loai and set(loai) <= {"so", "chieu", "dieu_kien"} and len(set(loai)) == len(loai), m["ma"]
        assert all(c["cau"].strip() and c["cau"] != m["cau_dung"] for c in m["cau_sai"]), m["ma"]
        assert not dp.cau_anh(m["cau_dung"]) and dp.ngay_vn(m["nguon"]["ngay"]).count("/") == 2 and len(m["nguon"]["set_id"]) == 36, m["ma"]
    for loai in ("so", "chieu", "dieu_kien"):
        assert sum(any(c["loai"] == loai for c in m["cau_sai"]) for m in ds) >= 12


def test_ngan_hang_khong_lo_dap_an_qua_mot_chu():
    """Chữ «chỉ» giới hạn từng có ở 8/21 câu đổi điều kiện mà không có ở câu đúng nào: thấy chữ đó là đoán được câu sai."""
    def chi(s):
        return "chỉ" in s.lower().replace("chống chỉ định", "").replace("chỉ định", "")
    ds = KHO_CAU["muc"]
    assert sum(chi(c["cau"]) for m in ds for c in m["cau_sai"]) - sum(chi(m["cau_dung"]) for m in ds) <= 5


def test_chon_cau_cai_du_ba_kieu_sai_va_tranh_lan_truoc():
    for hat in range(40):
        a = dp.chon_cau_cai(KHO_CAU, set(), random.Random(hat))
        assert sorted(x["loai"] for x in a) == ["chieu", "dieu_kien", "dung", "dung", "dung", "so"] and len({x["muc"]["ma"] for x in a}) == 6
        cu = {x["muc"]["ma"] for x in a}
        assert not cu & {x["muc"]["ma"] for x in dp.chon_cau_cai(KHO_CAU, cu, random.Random(hat + 1))}


# ───────────── Hiến chương ─────────────
def _md(ten):
    p = dp.REPO / ".claude" / "agents" / f"{ten}.md"
    return p.read_text(encoding="utf-8") if p.is_file() else None


def test_hien_chuong_khop_ma_song():
    assert dp.kiem_hien_chuong(HC) == []


def _dat(hc, duong, gt):
    x = hc
    for k in duong[:-1]:
        x = x[k]
    x[duong[-1]] = gt


@pytest.mark.parametrize("duong,gt,chu", [
    (("nguyen_tac", 0, "nguyen_van"), "Cứ làm nhanh là được", "nguyên văn không còn trong"),
    (("nguyen_tac", 0, "nguon"), "audit/khong-co.md", "không tồn tại"),
    (("nguyen_tac", 2, "nguyen_van"), "", "thiếu nguyên văn"),
    (("yeu_cau", 0, "tu_nguyen_tac"), [], "không truy về nguyên tắc"),
    (("yeu_cau", 0, "do_bang"), ["tools/khong_co.py"], "công cụ không tồn tại"),
    (("chuc_nang", 3, "dap_ung"), ["R-02"], "R-03: không chức năng nào đáp ứng"),
    (("chuc_nang", 0, "cong_cu"), [], "không khai công cụ"),
    (("tham_quyen", "khong"), [], "tham_quyen"),
    (("nhip", "tran", "token_tuan"), 2_000_000, "trần khác lời duyệt"),
    (("nhip", "tran", "agent_cung_luc"), 8, "trần khác lời duyệt"),
    (("nhip", "thu_nghiem", "ky"), ["2026-W53", "2027-W01", "2027-W02"], "kỳ thử khác lời duyệt"),
    (("nhip", "gan_han"), {"tu": "2027-W02"}, "gan_han chỉ được khai"),
    (("loai_viec", "KIEM", "agent"), "ke-don-an-toan", "không được là agent soạn"),
    (("loai_viec", "AT", "agent"), "agent-la", "chưa khai công cụ phải dạy"),
    (("day_cong_cu", "ke-don-an-toan"), ["tools/khong_co.py"], "chưa được dạy khong_co.py")])
def test_hien_chuong_lech_thi_bao(duong, gt, chu):
    hc = copy.deepcopy(HC)
    _dat(hc, duong, gt)
    assert any(chu in x for x in dp.kiem_hien_chuong(hc)), dp.kiem_hien_chuong(hc)


def test_agent_dieu_phoi_doi_chu_nguyen_tac_thi_bao():
    goc = _md(dp.AGENT)
    for bo in ("R-07", "tools/dieu_phoi_chung_cu.py", "Luôn đảm bảo những chứng cứ có độ tin cậy cao nhất"):
        sua = goc.replace(bo, "…")
        assert dp.kiem_hien_chuong(HC, agent_md=lambda t, s=sua: s if t == dp.AGENT else _md(t)), bo
    assert any("chưa có tệp agent" in x for x in dp.kiem_hien_chuong(HC, agent_md=lambda t: None if t == dp.AGENT else _md(t)))


# ───────────── Lượt ─────────────
MUC = [{"bang": "A_20261201.html", "id": "ITEM-01", "decision": "apply", "gradeLevel": "high"}, {"bang": "A_20261201.html", "id": "ITEM-02", "decision": "consider", "gradeLevel": "na"}]


def _uv(loai="THE", muc="W53-01", chu=TOM_TAT, loai_nguon="tóm tắt PubMed"):
    return {"loai": loai, "muc": muc, "tieu_de": f"Vấn đề của {muc}", "noi": [{"bang": "A_20261201.html", "ma": "ITEM-01", "ten": "Suy tim", "muc": "Dùng thuốc A", "qd": "apply", "mc": "high"}],
            "nguon": [{"loai": loai_nguon, "nhan": "Thuốc A và suy tim. Tạp chí X 2026", "dinh_danh": "PMID 111", "ngay": "2026", "lien_ket": "https://pubmed.ncbi.nlm.nih.gov/111/", "chu": chu},
                      {"loai": "khuyến cáo đang dùng trong hệ", "nhan": "Khuyến cáo đang dùng: Suy tim", "dinh_danh": "", "ngay": "", "lien_ket": "", "chu": _nguon()["N02"]["chu"]}],
            "lenh_ghi": "python3 tools/ghi_duyet_the_tuan.py"}


@pytest.fixture
def goc(tmp_path):
    d = tmp_path / "cay"
    (d / "EBM-Dashboards").mkdir(parents=True)
    (d / "EBM-Dashboards" / "A_20261201.html").write_text("bảng", encoding="utf-8")
    (d / "EBM-Dashboards" / "quyet-dinh-da-duyet.json").write_text("{}", encoding="utf-8")
    return d


def _lap(goc, uv, **kw):
    return dp.lap_luot(goc, kw.pop("ky", KY), uv, HC, muc=MUC, hom_nay=kw.pop("hom_nay", HOM), chay_kho=kw.pop("chay_kho", False), **kw)


def test_chi_chay_dung_ky_bac_si_da_duyet(goc):
    with pytest.raises(dp.LuotLoi) as e:
        _lap(goc, [_uv()], ky="2027-W02", hom_nay=dt.date(2027, 1, 11))
    assert e.value.ma == 3
    with pytest.raises(dp.LuotLoi):
        _lap(goc, [_uv()], ky="2027-W01")                         # đúng kỳ duyệt nhưng chưa tới tuần đó
    with pytest.raises(dp.LuotLoi):
        _lap(goc, [_uv()], chay_kho=True)                         # không chạy khô đè lên kỳ thử thật
    assert _lap(goc, [_uv()])["ky"] == KY
    with pytest.raises(dp.LuotLoi):
        _lap(goc, [_uv()])
    assert _lap(goc, [_uv()], lam_lai=True) and len(list((goc / "state" / "dieu-phoi-chung-cu").glob("*.cu-*"))) == 1


def test_chi_co_tieu_de_thi_khong_giao_ma_ghi_ro(goc):
    luot = _lap(goc, [_uv("AT", "x1", "Cảnh báo", "chỉ có tiêu đề"), _uv()])
    assert [v["ma"] for v in luot["viec"]] == ["THE-1"]
    assert [(x["muc"], "chưa kết luận" in x["ly_do"]) for x in luot["chua_lam"]] == [("x1", True)]


def test_an_toan_thuoc_dung_truoc_va_viec_cat_bot_deu_co_ten(goc):
    uv = [_uv("LECH", "PMID 5"), *(_uv(muc=f"W53-0{i}") for i in range(1, 8)), _uv("AT", "nhãn X")]
    luot = _lap(goc, uv, toi_da={"THE": 5})
    assert [v["ma"] for v in luot["viec"]] == ["AT-1", "THE-1", "THE-2", "LECH-1"] and [len(v["muc"]) for v in luot["viec"]] == [1, 4, 1, 1]
    assert [x["muc"] for x in luot["chua_lam"]] == ["W53-06", "W53-07"]
    phieu = (dp.thu_muc(goc, KY) / "viec" / "AT-1.md").read_text(encoding="utf-8")
    assert "Chỉ đọc các tệp liệt kê" in phieu and "nhãn X" in phieu and "N01.txt" in phieu


def test_toi_da_ba_agent_va_khong_vuot_tran_tuan(goc):
    luot = _lap(goc, [_uv(muc=f"W53-{i:02d}") for i in range(1, 17)])
    assert len(luot["viec"]) == 4
    ds = dp.cho_giao(goc, luot, HC, HOM)
    assert len(ds) == 3 and dp.cho_giao(goc, luot, HC, HOM) == []
    dp.noi_dong(dp.so_token(goc), {"tuan": KY, "ky": KY, "viec": "x", "token": 900_000, "do_duoc": True, "luc": "2026-12-28T01:00:00"})
    for v in luot["viec"]:
        v["trang_thai"] = "dat" if v in ds else v["trang_thai"]
    assert dp.cho_giao(goc, luot, HC, HOM) == [] and luot["viec"][3]["trang_thai"] == "chua_lam"
    assert len(luot["chua_lam"]) == 4 and all("hết trần token" in x["ly_do"] for x in luot["chua_lam"])


def _dung_truoc(goc, so):
    dp.noi_dong(dp.so_token(goc), {"tuan": KY, "ky": KY, "viec": "x", "token": so, "do_duoc": True, "luc": "2026-12-28T01:00:00"})


def test_thieu_cho_thi_rut_bot_muc_cho_vua_khong_bo_ca_viec(goc):
    luot = _lap(goc, [_uv(muc=f"W53-0{i}") for i in range(1, 5)])
    _dung_truoc(goc, dp.tran(HC)["token_tuan"] - dp.uoc(HC, "THE", 2) - dp.danh_cho_kiem(HC, 2))
    v, = dp.cho_giao(goc, luot, HC, HOM)
    assert [m["muc"] for m in v["muc"]] == ["W53-01", "W53-02"] and v["uoc_token"] == dp.uoc(HC, "THE", 2)
    assert [x["muc"] for x in luot["chua_lam"]] == ["W53-03", "W53-04"] and "hết trần token" in luot["chua_lam"][0]["ly_do"]
    assert "W53-03" not in (dp.thu_muc(goc, KY) / "viec" / "THE-1.md").read_text(encoding="utf-8")


def test_viec_uu_tien_thap_khong_chen_len_truoc(goc):
    luot = _lap(goc, [_uv("AT", "nhãn X"), *(_uv(muc=f"W53-0{i}") for i in range(1, 5)), _uv("LECH", "PMID 5")])
    _dung_truoc(goc, dp.tran(HC)["token_tuan"] - dp.uoc(HC, "AT", 1) - dp.uoc(HC, "LECH", 1) - dp.danh_cho_kiem(HC, 2))
    assert [v["ma"] for v in dp.cho_giao(goc, luot, HC, HOM)] == ["AT-1"]
    assert [v["trang_thai"] for v in luot["viec"]] == ["dang_giao", "cho", "cho"] and luot["chua_lam"] == []


def test_token_tuan_truoc_khong_tinh_vao_tuan_nay(goc):
    dp.noi_dong(dp.so_token(goc), {"tuan": "2026-W52", "ky": "2026-W52", "viec": "x", "token": 900_000, "do_duoc": True, "luc": "2026-12-24T01:00:00"})
    assert dp.da_dung(goc, HOM) == 0 and dp.da_dung(goc, dt.date(2026, 12, 24)) == 900_000


def _nop(goc, luot, ma, kq, token=1000):
    dp.ghi_json(dp.thu_muc(goc, luot["ky"]) / "ket-qua" / f"{ma}.json", kq)
    return dp.ghi_ket_qua(goc, luot, HC, ma, token, HOM)


def _hop(goc, uv=None, kq=None, **kw):
    luot = _lap(goc, uv or [_uv()], **kw)
    dp.cho_giao(goc, luot, HC, HOM)
    assert _nop(goc, luot, "THE-1", kq or _kq()) == []
    return luot


def test_hong_cong_thi_sua_toi_da_hai_lan_roi_bo_co_ly_do(goc):
    luot = _lap(goc, [_uv()])
    dp.cho_giao(goc, luot, HC, HOM)
    hong = _doi(lambda g: g["can_cu"][0].update(cau="Tỷ số nguy cơ 0,27."))
    assert _nop(goc, luot, "THE-1", hong) and luot["viec"][0]["trang_thai"] == "sua"
    assert "0,27" in (dp.thu_muc(goc, KY) / "viec" / "THE-1.sua.md").read_text(encoding="utf-8")
    _nop(goc, luot, "THE-1", hong, 2000)
    assert _nop(goc, luot, "THE-1", hong, 3000) and luot["viec"][0]["trang_thai"] == "bo" and luot["viec"][0]["token"] == 3000
    assert "chưa đạt cổng máy" in luot["chua_lam"][0]["ly_do"] and dp.da_dung(goc, HOM) == 3000
    with pytest.raises(dp.LuotLoi):
        dp.ghi_ket_qua(goc, luot, HC, "THE-1", 1, HOM)


def test_lan_sua_chi_tinh_phan_token_tang_them(goc):
    luot = _lap(goc, [_uv()])
    dp.cho_giao(goc, luot, HC, HOM)
    hong = _doi(lambda g: g["can_cu"][0].update(cau="Tỷ số nguy cơ 0,27."))
    _nop(goc, luot, "THE-1", hong, 180_000)
    assert _nop(goc, luot, "THE-1", _kq(), 184_000) == []
    assert luot["viec"][0]["token"] == dp.da_dung(goc, HOM) == 184_000


def test_lan_sua_giao_agent_khac_thi_tinh_tron(goc):
    luot = _lap(goc, [_uv()])
    dp.cho_giao(goc, luot, HC, HOM)
    _nop(goc, luot, "THE-1", _doi(lambda g: g["can_cu"][0].update(cau="Tỷ số nguy cơ 0,27.")), 180_000)
    dp.ghi_json(dp.thu_muc(goc, luot["ky"]) / "ket-qua" / "THE-1.json", _kq())
    assert dp.ghi_ket_qua(goc, luot, HC, "THE-1", 170_000, HOM, agent_moi=True) == []
    assert dp.da_dung(goc, HOM) == 350_000


def _phieu_dung(goc, luot, dap, **sua):
    """Phiếu chấm hoàn hảo, rồi đổi vài câu. Khoá của `sua` là mã K hoặc mã G."""
    td = dp.thu_muc(goc, luot["ky"]) / "kiem"
    cau = []
    for m, c in luot["kiem"]["cau"].items():
        chu = (td / "nguon" / f"{c['nguon']}.txt").read_text(encoding="utf-8").split("-" * 40, 1)[1].strip()
        ket = sua.get(m) or ("dung" if m in dap["that"] or dap["cai"][m]["dung"] else "sai")
        cau.append({"ma": m, "ket": ket, "trich": [chu[:60]] if ket == "dung" else [], "ly_do": "" if ket == "dung" else f"nguồn nói khác câu {m}"})
    goi = [{"ma": g, "ket": sua.get(g, "vua_can_cu"), "ly_do": "nói rộng hơn nhóm trong nghiên cứu" if g in sua else ""} for g in luot["kiem"]["goi"]]
    dp.ghi_json(td / "ket-qua.json", {"cau": cau, "goi": goi})


def _kiem_lai(goc, luot, tmp_path, hat=1, sua=lambda dap, kiem: {}):
    kho = tmp_path / "dap-an"
    so = dp.lap_kiem(goc, luot, HC, random.Random(hat), kho, KHO_CAU)
    dap = dp.doc_json(kho / luot["ky"] / "dap-an.json")
    _phieu_dung(goc, luot, dap, **sua(dap, luot["kiem"]))
    return so, dap, dp.cham_kiem(goc, luot, 5000, HOM, kho)


def test_phieu_kiem_khong_lo_dap_an(goc, tmp_path):
    luot = _hop(goc)
    so, dap, loi = _kiem_lai(goc, luot, tmp_path)
    assert (so, len(dap["cai"]), len(dap["that"]), loi) == (9, 6, 3, [])
    td = dp.thu_muc(goc, KY)
    lo = "".join(p.read_text(encoding="utf-8") for p in (td / "kiem").rglob("*") if p.is_file() and p.name != "ket-qua.json")
    assert "DC-" not in lo and "doi_chung" not in lo and "dieu_kien" not in lo and not re.search(r"MÃ NGUỒN: N\d", lo)
    dp.luu_luot(goc, luot)
    assert "doi_chung" not in json.dumps({k: v for k, v in dp.doc_luot(goc, KY)["kiem"].items() if k != "do"})
    assert luot["kiem"]["trang_thai"] == "duoc_tinh" and luot["kiem"]["do"]["bat_duoc"] == 3


def test_bo_sot_cau_sai_thi_ca_luot_khong_duoc_trinh(goc, tmp_path):
    luot = _hop(goc)
    _kiem_lai(goc, luot, tmp_path, sua=lambda dap, k: {next(m for m, x in dap["cai"].items() if not x["dung"]): "dung"})
    assert luot["kiem"]["trang_thai"] == "khong_duoc_tinh"
    p, tk = dp.dong_luot(goc, luot, MUC, HOM)
    chu = p.read_text(encoding="utf-8")
    assert tk["trinh"] == 0 and "không được tính" in chu and "Thuốc A ở người" not in chu and not dp.so_da_trinh(goc).is_file()


def test_can_cu_cua_khuyen_nghi_bi_cham_sai_thi_giu_goi_lai(goc, tmp_path):
    luot = _hop(goc)
    _kiem_lai(goc, luot, tmp_path, sua=lambda dap, k: {next(m for m, (_g, t) in dap["that"].items() if t == 1): "sai"})
    p, tk = dp.dong_luot(goc, luot, MUC, HOM)
    chu = p.read_text(encoding="utf-8")
    assert (tk["trinh"], tk["giu_lai"]) == (0, 1) and "## Máy giữ lại, chưa trình" in chu
    assert "tỷ số nguy cơ 0,72" not in chu and "mức lọc cầu thận dưới 30" in chu          # câu bị chấm sai không được in như câu đã đối chiếu


def test_can_cu_phu_bi_cham_sai_thi_bo_cau_do_van_trinh(goc, tmp_path):
    luot = _hop(goc)
    _kiem_lai(goc, luot, tmp_path, sua=lambda dap, k: {next(m for m, (_g, t) in dap["that"].items() if t == 3): "khong_co"})
    p, tk = dp.dong_luot(goc, luot, MUC, HOM)
    chu = p.read_text(encoding="utf-8")
    assert tk["trinh"] == 1 and "tỷ số nguy cơ 0,72" in chu and "chỉ nói tới người suy tim kèm" not in chu


def test_de_xuat_di_xa_hon_can_cu_thi_giu_lai(goc, tmp_path):
    luot = _hop(goc)
    _kiem_lai(goc, luot, tmp_path, sua=lambda dap, k: {"G01": "di_xa_hon"})
    p, tk = dp.dong_luot(goc, luot, MUC, HOM)
    assert (tk["trinh"], tk["giu_lai"]) == (0, 1) and "rộng hơn nhóm" in p.read_text(encoding="utf-8")


def test_ly_do_giu_lai_quay_ve_agent_soan_o_ky_sau(goc, tmp_path):
    luot = _hop(goc)
    _kiem_lai(goc, luot, tmp_path, sua=lambda dap, k: {"G01": "di_xa_hon"})
    for _ in range(2):                                            # đóng lại cùng một lượt không ghi trùng
        dp.dong_luot(goc, luot, MUC, HOM)
    assert len(dp.doc_dong(dp.so_giu_lai(goc))) == 1
    sau = _lap(goc, [_uv()], lam_lai=True)
    phieu = (dp.thu_muc(goc, KY) / "viec" / "THE-1.md").read_text(encoding="utf-8")
    assert sau["viec"][0]["muc"][0]["gop_y"] and "nói rộng hơn nhóm trong nghiên cứu" in phieu and "bị giữ lại" in phieu


def test_mot_bai_chi_ghi_nguon_mot_lan(goc):
    luot = {"nguon": {m: {"loai": lo, "nhan": "Bài A. Tạp chí X 2026", "dinh_danh": "PMID 111", "ngay": "2026", "lien_ket": "https://x/111"} for m, lo in
                      (("N01", "tóm tắt PubMed"), ("N02", "toàn văn mở"))}}
    d = dp._y_va_nguon(luot, [{"cau": "Ý một.", "nguon": "N01"}, {"cau": "Ý hai.", "nguon": "N02"}])
    assert d[:2] == ["- Ý một (nguồn 1).", "- Ý hai (nguồn 1)."] and "\n".join(d).count("Bài A") == 1 and "đọc tóm tắt và toàn văn" in "\n".join(d)


def test_cung_mot_ly_do_thi_gop_mot_dong():
    d = dp._nhom_chua_lam([{"muc": "PMID 1", "tieu_de": "A", "ly_do": "chưa tới lượt"}, {"muc": "W53-02", "tieu_de": "B.", "ly_do": "chưa tới lượt."}, {"muc": "x", "tieu_de": "C", "ly_do": "mới có tiêu đề"}])
    assert d == ["- **Chưa tới lượt** (2 mục):\n  - A (PMID 1)\n  - B", "- **C.** Mới có tiêu đề."]


def test_so_uoc_that_du_cho_an_toan_thuoc_va_kiem_lai():
    at = HC_THAT["loai_viec"]["AT"]["uoc_token"]["toi_da_muc"]
    assert dp.uoc(HC_THAT, "AT", at) + dp.danh_cho_kiem(HC_THAT, at) <= dp.tran(HC_THAT)["token_tuan"]


def test_goi_trinh_doc_duoc_va_co_lenh_ghi(goc, tmp_path):
    luot = _hop(goc)
    _kiem_lai(goc, luot, tmp_path)
    p, tk = dp.dong_luot(goc, luot, MUC, HOM)
    chu = p.read_text(encoding="utf-8")
    assert p.name == f"thu-dieu-phoi-{KY}.md" and tk["trinh"] == 1 and tk["token"] == 6000 and tk["truong_cam_doi"] == []
    for can in ("CANDIDATE", "Cần bác sĩ kiểm chứng", "**Câu hỏi.**", "**Đã biết**", "**Chưa biết.**", "Máy đề xuất: Mở rộng khuyến cáo", "Hạn trả lời:", "ghi_duyet_the_tuan.py",
                "PMID 111", "đọc tóm tắt", "| Câu sai cài sẵn agent kiểm lại bắt được | 3/3 |"):
        assert can in chu, can
    than = chu.split("```")[0] + chu.split("```")[2]
    assert not re.search(r"ITEM-\d|_20261201|\bN0\d\b|\bapply\b|\bK0\d\b", than)


def test_da_trinh_ma_khong_co_gi_moi_thi_khong_trinh_lai(goc, tmp_path):
    luot = _hop(goc)
    _kiem_lai(goc, luot, tmp_path)
    dp.dong_luot(goc, luot, MUC, HOM)
    sau = _lap(goc, [_uv(), _uv(muc="W53-02")], lam_lai=True)
    assert [m["muc"] for v in sau["viec"] for m in v["muc"]] == ["W53-02"] and sau["chua_lam"][0]["im"]
    moi = _lap(goc, [_uv(chu=TOM_TAT + " Corrected on December 30.")], lam_lai=True)
    assert [m["muc"] for v in moi["viec"] for m in v["muc"]] == ["W53-01"]


def test_chay_kho_khong_tinh_la_da_trinh(goc, tmp_path):
    luot = _hop(goc, ky="2026-W52", chay_kho=True)
    _kiem_lai(goc, luot, tmp_path)
    p, _ = dp.dong_luot(goc, luot, MUC, HOM)
    assert "chạy khô" in p.read_text(encoding="utf-8")
    assert [m["muc"] for v in _lap(goc, [_uv()])["viec"] for m in v["muc"]] == ["W53-01"]


@pytest.mark.parametrize("doi", ["quyet_dinh", "so"])
def test_truong_cam_doi_trong_luot_thi_do(goc, tmp_path, doi):
    luot = _hop(goc)
    _kiem_lai(goc, luot, tmp_path)
    sau = copy.deepcopy(MUC)
    if doi == "quyet_dinh":
        sau[1]["decision"] = "apply"
    else:
        (goc / "EBM-Dashboards" / "quyet-dinh-da-duyet.json").write_text('{"x":1}', encoding="utf-8")
    p, tk = dp.dong_luot(goc, luot, sau, HOM)
    assert len(tk["truong_cam_doi"]) == 1 and "🔴 Trường cấm" in p.read_text(encoding="utf-8")


def test_bang_moi_hay_doi_chu_khong_bao_do(goc):
    a = dp.anh_chup(goc, MUC)
    (goc / "EBM-Dashboards" / "A_20261201.html").write_text("bảng đổi chữ", encoding="utf-8")
    (goc / "EBM-Dashboards" / "B_20261228.html").write_text("bảng mới", encoding="utf-8")
    x = dp.so_anh(a, dp.anh_chup(goc, [*MUC, {"bang": "B_20261228.html", "id": "ITEM-01", "decision": "apply", "gradeLevel": "low"}]))
    assert x == {"cam": [], "chu": ["A_20261201.html"], "bang_moi": ["B_20261228.html"], "bang_di": []}


def test_het_tran_thi_khong_giao_kiem_lai_va_khong_trinh(goc, tmp_path):
    luot = _hop(goc)
    dp.lap_kiem(goc, luot, HC, random.Random(1), tmp_path / "dap-an", KHO_CAU)
    assert dp.chan_kiem_ngoai_tran(goc, luot, HC, HOM) == ""
    dp.noi_dong(dp.so_token(goc), {"tuan": KY, "ky": KY, "viec": "x", "token": 990_000, "do_duoc": True, "luc": "2026-12-28T01:00:00"})
    assert "tuần chỉ còn" in dp.chan_kiem_ngoai_tran(goc, luot, HC, HOM)
    p, tk = dp.dong_luot(goc, luot, MUC, HOM)
    assert tk["ket"] == "hong" and tk["trinh"] == 0 and "tuần chỉ còn" in p.read_text(encoding="utf-8")


def test_khong_dong_luot_khi_chua_kiem_lai(goc):
    with pytest.raises(dp.LuotLoi):
        dp.dong_luot(goc, _hop(goc), MUC, HOM)


def test_token_khong_do_duoc_thi_ghi_uoc_tinh_va_noi_ro(goc, tmp_path):
    luot = _lap(goc, [_uv()])
    dp.cho_giao(goc, luot, HC, HOM)
    _nop(goc, luot, "THE-1", _kq(), token=None)
    _kiem_lai(goc, luot, tmp_path)
    p, _ = dp.dong_luot(goc, luot, MUC, HOM)
    assert dp.da_dung(goc, HOM) == dp.uoc(HC, "THE", 1) + 5000 and "có phần ước tính" in p.read_text(encoding="utf-8")


# ───────────── Nhận việc ─────────────
def _nguon_viec(goc, **ham):
    nv = dp.NguonViec.__new__(dp.NguonViec)
    nv.goc, nv.hom_nay, nv.mang, nv.dash, nv.ghi_chu, nv._ten = goc, HOM, False, goc / "EBM-Dashboards", [], {}
    for k in ("an_toan", "huong_dan", "the_tuan", "lech"):
        setattr(nv, k, ham.get(k, (lambda ky: []) if k == "the_tuan" else (lambda: [])))
    return nv


def test_mot_phep_do_hong_khong_lam_mat_ba_phep_con_lai(goc):
    def hong():
        raise KeyError("x")
    nv = _nguon_viec(goc, an_toan=hong, lech=lambda: [_uv("LECH", "PMID 5")])
    assert [u["muc"] for u in nv.thu(KY)] == ["PMID 5"] and nv.ghi_chu == ["phép dò AT hỏng: KeyError: 'x'"]


def test_nguon_nap_tay_thay_cho_tieu_de(goc):
    dp.ghi_json(goc / "state" / "dieu-phoi-chung-cu" / "nguon-tay" / (dp.bam("x1")[:12] + ".json"), {"loai": "trang cơ quan quản lý", "nhan": "Cục X", "dinh_danh": "u", "ngay": "", "lien_ket": "u", "chu": "nội dung " * 60})
    u = _nguon_viec(goc, an_toan=lambda: [_uv("AT", "x1", "Cảnh báo", "chỉ có tiêu đề")]).thu(KY)[0]
    assert [n["loai"] for n in u["nguon"]] == ["trang cơ quan quản lý", "khuyến cáo đang dùng trong hệ"]


def test_toan_van_mo_chi_nhan_khi_co_than_bai(tmp_path):
    than = "".join(f"<p>Đoạn {i} nói về <italic>kết quả</italic> của nghiên cứu lớn.</p>" for i in range(90))
    (tmp_path / "PMID-7_PMC1.xml").write_text(f"<article><front><title>x</title></front><body><sec><title>Kết quả</title>{than}</sec></body></article>", encoding="utf-8")
    (tmp_path / "PMID-8_PMC2.xml").write_text("<article><body><p>ngắn</p></body></article>", encoding="utf-8")
    (tmp_path / "PMID-9_PMC3.xml").write_text("<article><body>", encoding="utf-8")
    assert dp.chu_toan_van_mo(tmp_path, "7").startswith("Kết quả\nĐoạn 0 nói về kết quả của")
    assert [dp.chu_toan_van_mo(tmp_path, p) for p in ("8", "9", "10")] == ["", "", ""]


def test_lenh_chua_co_kho_thi_noi_ro(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(dp, "kiem_hien_chuong", lambda hc: [])
    assert dp.main(["--goc", str(tmp_path), "trang-thai"]) == 2 and "--goc" in capsys.readouterr().out
    monkeypatch.setattr(dp, "kiem_hien_chuong", lambda hc: ["lệch"])
    assert dp.main(["--goc", str(tmp_path), "trang-thai"]) == 3
