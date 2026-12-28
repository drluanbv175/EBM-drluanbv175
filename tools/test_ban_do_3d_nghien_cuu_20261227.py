#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — `tools/ban_do_3d_nghien_cuu.py`: bản đồ không được báo xanh khi chưa đo, và nút «Chạy ngay» không được
thành cửa chạy lệnh tuỳ ý. Dùng cấu trúc và đề tài TỰ ĐẶT, không cần repo y khoa."""
from __future__ import annotations

import http.client
import importlib.util
import json
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

import pytest

_sp = importlib.util.spec_from_file_location("_t_ban_do_3d", Path(__file__).resolve().parent / "ban_do_3d_nghien_cuu.py")
B = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(B)


# ── Trạng thái ──
@pytest.mark.parametrize("buoc,tn,mong", [
    (None, {"ket_luan": "DAT_TIEU_CHI"}, "khong_do"),
    ({"khong_do": True, "da_khoa": True}, None, "khong_do"),
    ({"da_khoa": True, "vi_tri": "DA_KHOA"}, None, "da_khoa"),
    ({"da_khoa": False, "vi_tri": "CHUA_TOI_LUOT"}, {"ket_luan": "AGENT_CON_VIEC"}, "chua_toi_luot"),
    ({"da_khoa": False, "vi_tri": "CHUA_LAM_TIEP"}, {"ket_luan": "AGENT_XONG_CHO_NGUOI"}, "cho_cong_truoc"),
    ({"da_khoa": False, "vi_tri": "KHAU_CAN_HOAN_THIEN"}, {"ket_luan": "AGENT_XONG_CHO_NGUOI"}, "cho_nguoi"),
    ({"da_khoa": False, "vi_tri": "KHAU_CAN_HOAN_THIEN"}, None, "khong_do"),
    ({"da_khoa": False, "vi_tri": "KHAU_CAN_HOAN_THIEN"}, {"ket_luan": "DAT_TIEU_CHI"}, "dat_cho_khoa"),
    ({"da_khoa": False, "vi_tri": "KHAU_CAN_HOAN_THIEN"}, {"ket_luan": "MA_LA"}, "khong_do"),
])
def test_thieu_so_do_khong_bao_gio_thanh_dat(buoc, tn, mong):
    assert B.trang_thai_cong(buoc, tn) == mong


def test_phep_do_hong_van_du_muoi_mot_cong_va_deu_chua_do():
    kq = B.gop_trang_thai("mau", None, {}, "2026-12-27T15:00+07:00")
    assert [*kq["cong"]] == [f"G{i}" for i in range(11)]
    assert {c["trang_thai"] for c in kq["cong"].values()} == {"khong_do"}


def _hai_cong(mo, *cho_nguoi):
    return {"khau_dang_mo": mo, "cong": {f"G{i}": {"trang_thai": "cho_nguoi" if f"G{i}" in cho_nguoi else "da_khoa"} for i in range(11)}}


@pytest.mark.parametrize("mo,cho,tay_ai,mong", [
    ("G1", ("G1",), "cho_tham_dinh", {"G1": "cho_tham_dinh"}),                      # còn việc của điều phối tổng: không mời chủ nhiệm
    ("G1", ("G1",), "cho_nguoi", {"G1": "cho_nguoi"}), ("G1", ("G1",), "khong_do", {"G1": "khong_do"}),
    ("G2", ("G2", "G4"), "cho_quyet", {"G2": "cho_quyet", "G4": "cho_tham_dinh"}),  # gói chỉ lập cho khâu đang mở
    ("G8", ("G8",), "cho_tham_dinh", {"G8": "cho_nguoi"}),                          # người phản biện quyết, không qua gói xác thực
])
def test_goi_chua_tham_dinh_thi_khong_noi_cho_nguoi_quyet(mo, cho, tay_ai, mong):
    hoi = []
    kq = B.xet_goi(_hai_cong(mo, *cho), lambda: hoi.append(1) or tay_ai)
    assert {g: c["trang_thai"] for g, c in kq["cong"].items() if c["trang_thai"] != "da_khoa"} == mong
    assert len(hoi) == (0 if mo == "G8" else 1), "đo gói tốn gần một phút: chỉ đo khi cần, và một lần"


@pytest.mark.parametrize("nut,mong", [
    (None, "khong_do"), ({"dau": "ab"}, "cho_tham_dinh"), ({"cho": [["agent", "soạn"]]}, "cho_tham_dinh"), ({"cho": []}, "cho_nguoi"),
    ({"cho": [["Hội đồng Đạo đức", "nộp"]]}, "cho_nguoi"), ({"cho": [["agent", "soạn"], ["bác sĩ", "1 câu"]]}, "cho_quyet"),
])
def test_trang_thai_lay_theo_dung_nut_xac_thuc(monkeypatch, tmp_path, nut, mong):
    monkeypatch.setattr(B, "_chay_json", lambda _yk, ds: nut if "ky_mot_lan" in ds[0] else pytest.fail(str(ds)))
    assert B.trang_thai_goi(B._xem_goi(tmp_path, "x")) == mong


def _so_cau(goc, *ma, **them):
    (goc / "state").mkdir(exist_ok=True)
    (goc / "state" / "quyet-dinh-cho.json").write_text(json.dumps({"schema": "ebm.quyet_dinh_cho/1", "muc": [
        {"ma": m, "de_tai": "de-tai-mau", "cau_hoi": f"Khoa trả lời câu {m} thế nào?", "tham_quyen": "TQ-01", "goi": "audit/GOI-X.md",
         "khuyen_nghi": "ĐỀ XUẤT: A: hỏi", "lenh_ghi": "ghi", "truoc_cong": "G1", "lua_chon": ["A: hỏi", "B: hoãn", "C: không"], **them} for m in ma]}),
        encoding="utf-8")


def test_cau_cho_bac_si_doc_song_tu_so_chung_va_tra_loi_xong_thi_do_lai(may, tmp_path):
    """28/12/2026: bản đồ từng ghi «Chờ thẩm định» trong khi hệ đang đợi chính bác sĩ trả lời."""
    truoc = may.canh.dau("de-tai-mau")
    assert B.cau_cho(tmp_path, "de-tai-mau") == [] and '"cho_quyet":[]' in _goi(may, "GET", "/")[1]
    _so_cau(tmp_path, "XN-1", han="2099-12-30")
    cau = json.loads(_goi(may, "GET", "/trang-thai", **{"X-Ma-Phien": _ma(may)})[1])["cho_quyet"]["de-tai-mau"]
    assert cau[0]["ma"] == "XN-1" and cau[0]["khuyen_nghi"] == "A: hỏi" and cau[0]["moc"].startswith("trước G1, hạn 30/12/2099")
    assert "Khoa trả lời câu XN-1 thế nào?" in _goi(may, "GET", "/")[1]
    co_cau = may.canh.dau("de-tai-mau")
    assert co_cau != truoc, "có câu mới thì phải đo lại, dù hồ sơ không đổi"
    _so_cau(tmp_path, "XN-1", trang_thai="da_quyet", quyet={"loi": "A"})
    assert may.canh.dau("de-tai-mau") == truoc and B.cau_cho(tmp_path, "de-tai-mau") == []
    (tmp_path / "state" / "quyet-dinh-cho.json").write_text("{", encoding="utf-8")
    assert B.cau_cho(tmp_path, "de-tai-mau") is None and may.canh.dau("de-tai-mau") != truoc, "sổ hỏng không phải là hết câu"


def test_phieu_giao_neu_cau_chu_nhiem_chua_tra_loi():
    hoi = [{"ma": "XN-1", "cau_hoi": "Đo bằng máy nào?", "moc": "trước G1"}, {"ma": "XN-2", "cau_hoi": "Có ngoại kiểm không?", "moc": ""}]
    ct = {"dieu_phoi_tong": "tong", "cong": [CONG_MAU]}
    for p in (_phieu("dieuPhoiTong", ct=ct, s=None, m="x", mo=None, hoi=hoi), _phieu("quaTong", tong="tong", m="x", o="G3", viec="làm", hoi=hoi)):
        assert "- Đo bằng máy nào? (trước G1, mã XN-1)\n- Có ngoại kiểm không? (mã XN-2)" in p and "không trả lời thay" in p
    assert "CHƯA TRẢ LỜI" not in _phieu("quaTong", tong="tong", m="x", o="G3", viec="làm", hoi=[])


def test_het_viec_cua_agent_thi_do_song_xet_ca_goi(monkeypatch, tmp_path):
    lenh = []

    def chay(_yk, ds):
        lenh.append(Path(ds[0]).name)
        if "buoc_dang_mo" in ds[0]:
            return {"khau_dang_mo": "G0", "cong": [{"gate": "G0", "da_khoa": False, "vi_tri": "KHAU_CAN_HOAN_THIEN"}]}
        return {"dau": "ab", "thieu": []} if "ky_mot_lan" in ds[0] else XONG
    monkeypatch.setattr(B, "_chay_json", chay)
    kq = B.do_song(tmp_path, "x", 2)
    assert kq["cong"]["G0"]["trang_thai"] == "cho_tham_dinh" and lenh.count("ky_mot_lan.py") == 1


def test_so_do_kieu_cu_coi_nhu_chua_do(tmp_path, monkeypatch):
    """Nghĩa của «chờ người» đã đổi ngày 27/12/2026: số đo cũ mà hiện ra thì thành báo nhầm là gói đã trình."""
    (tmp_path / "state").mkdir()
    so = tmp_path / "state" / B.TEN_SO_DO
    so.write_text(json.dumps({"cu": {"cong": {}}, "moi": {"cong": {}, "ban": B.BAN_SO_DO}}), encoding="utf-8")
    assert [*B.doc_so_do(tmp_path)] == ["moi"]
    monkeypatch.setattr(B, "do_song", lambda *_a: {"cong": {}})
    (tmp_path / "medical-ebm-automation" / "exports" / "cu").mkdir(parents=True)
    B.do_va_luu(tmp_path, "cu", 1)
    assert sorted(B.doc_so_do(tmp_path)) == ["cu", "moi"]
    so.write_text("[1]", encoding="utf-8")
    assert B.doc_so_do(tmp_path) == {}


def test_moi_trang_thai_deu_co_ten_mau_va_loi_giai_thich():
    mau, canh = B.MAU.read_text(encoding="utf-8"), (B.THU_VIEN / "canh.js").read_text(encoding="utf-8")
    vong = (B.THU_VIEN / "vong.js").read_text(encoding="utf-8")
    khoa = lambda van, ten: set(re.findall(r"(\w+):", re.search(rf"const {ten}={{(.*?)}};", van, re.S).group(1).split("//")[0]))  # noqa: E731
    tt = {"da_khoa", "dat_cho_khoa", "cho_tham_dinh", "cho_quyet", "cho_nguoi", "agent_con_viec", "cho_cong_truoc", "chua_toi_luot", "khong_do", "loi_phan_cong"}
    assert khoa(mau, "TT") == khoa(canh, "MAU_TT") == tt and tt <= khoa(mau, "CAU")
    assert khoa(vong, "BUOC_THAT") == tt - {"khong_do"}, "không đo được thì không có bước"
    assert all(f"--{k}:" in mau for k in tt)


# ── Trang ──
def test_chu_trong_ho_so_khong_dong_duoc_the_script():
    trang = B.dung_trang({"x": "</script><img onerror=1>\u2028"}, "<script>const D=/*DU_LIEU_BAN_DO*/null</script>")
    assert trang.count("</script>") == 1 and "<img" not in trang and "\u2028" not in trang


def test_khuon_that_nhung_du_ma_va_khong_goi_mang():
    trang = B.dung_trang({"cau_truc": {}, "de_tai": []})
    for cho in (B.CHO_DU_LIEU, *B.CHO_MA):
        assert cho not in trang
    goi = re.findall(r"<(?:script|link|img)[^>]+?(?:src|href)=\S*", trang)  # mở được ngoại tuyến
    assert goi == ['<img src="${ANH[d]}"'], "chỗ duy nhất đặt hình là khung đọc, và ở đó chỉ nhận hình máy chủ gửi kèm (test_ho_so_hien_tron_…)"
    assert "Người chỉ đi lại khi có việc đang chạy thật, hoặc khi bác sĩ bấm «Mô phỏng»" in trang  # nói rõ khi nào hình là thật


def test_agent_chuyen_mon_thuoc_cong_dung_no_truoc_nhat():
    cong = [{"id": g, "nhiem_vu": [{"agent": a, "cham": c} for a, c in ds]} for g, ds in (
        ("G1", [("thiet-ke", ["co-mau", "tham-dinh"])]), ("G3", [("co-mau", ["thiet-ke"])]), ("G4", [("thiet-ke", [])]))]
    assert B.cong_cua_agent(cong) == {"thiet-ke": "G1", "co-mau": "G3", "tham-dinh": "G1"}


def test_ba_vai_soat_deu_la_phan_bien():
    ds = [B.VAI_CHUNG[k][0] for k in ("giam-khao-cong", "phan-bien-tranh-bien", "trong-tai-tranh-bien")]
    assert ds == ["Phản biện soát lỗi", "Phản biện đối lập", "Phản biện phân xử"]


# ── Phiếu giao việc ──
def _phieu(ham, **vao):
    node = shutil.which("node")
    if not node:
        pytest.skip("máy không có node")
    js = (f"const P=require({json.dumps(str(B.THU_VIEN / 'phieu.js'))});"
          f"const v={json.dumps(vao)};v.vai=x=>'vai '+x;v.ten=(g,s)=>s;process.stdout.write(P.{ham}(v))")
    r = subprocess.run([node, "-e", js], capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_viec_lap_lien_nhau_gop_mot_dong_kem_so_lan():
    node = shutil.which("node")
    if not node:
        pytest.skip("máy không có node")
    js = (f"const P=require({json.dumps(str(B.THU_VIEN / 'phieu.js'))});"
          "process.stdout.write(JSON.stringify([P.gopLap(['a','b','b','b','c','b'],3),P.gopLap([],7)]))")
    r = subprocess.run([node, "-e", js], capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert json.loads(r.stdout) == [["b (3 lần)", "c", "b"], []], r.stderr
    assert "PHIEU.gopLap(buocSong.map(chuSK),7)" in B.MAU.read_text(encoding="utf-8"), "trang phải dùng đúng hàm này"


CONG_MAU = {"id": "G3", "ten": "Cỡ mẫu", "dieu_phoi": "dieu-phoi-g3", "nguyen_tac": [{"ten": "Không bịa cỡ hiệu ứng", "do_duoc": False}],
            "quyet_dinh": [{"ma": "DP", "cau_hoi": "Chọn cỡ hiệu ứng nào", "tham_quyen": "PI"}],
            "nhiem_vu": [{"ma": "G3-T1", "viec": "Tính cỡ mẫu", "agent": "co-mau", "cham": ["ra-thong-ke"], "dau_ra": ["A5.md"]},
                         {"ma": "G3-T9", "viec": "Không áp dụng", "agent": "x", "cham": [], "dau_ra": []}]}


def _so_do(trang_thai):
    return {"trang_thai": trang_thai, "ap_dung": {"G3-T9": False}, "chat_luong_chua_bao_dam": ["G3-T3"],
            "agent_con_viec": [{"id": f"G3-AUTO-{i:02d}", "label": "dài " * 60 + f"hết{i}", "agent": "co-mau"} for i in range(14)],
            "cho_nguoi": [{"id": "G3-HUMAN-01", "label": "Xác nhận", "vai": "PI"}]}


def test_phieu_cong_du_moi_muc_khong_cat():
    p = _phieu("cong", c=CONG_MAU, v=_so_do("agent_con_viec"), m="de-tai", mo="G3", tong="tong")
    for i in range(14):
        assert f"G3-AUTO-{i:02d}" in p and f"hết{i}" in p
    for chu in ("Báo cho: tong", "XONG KHI", "Sổ tay: co-mau", "Sản phẩm: A5.md", "ra-thong-ke", "G3-T3", "Không bịa cỡ hiệu ứng",
                "Chọn cỡ hiệu ứng nào (thẩm quyền: vai PI)", "G3-HUMAN-01", "nguyên nhân gốc", "GIỚI HẠN", "BÀN GIAO", "--gate G3"):
        assert chu in p, chu
    assert "G3-T9" not in p and "undefined" not in p


@pytest.mark.parametrize("tt,cau", [("da_khoa", "không sửa"), ("chua_toi_luot", "chưa tới lượt"), ("cho_cong_truoc", "chưa tới lượt")])
def test_phieu_cong_chua_duoc_lam_thi_khong_giao_sua(tt, cau):
    p = _phieu("cong", c=CONG_MAU, v=_so_do(tt), m="de-tai", mo="G1", tong="tong")
    assert cau in p and "TIÊU CHÍ CÒN" not in p and "GIỚI HẠN" in p


def test_phieu_dieu_phoi_tong_chiu_trach_nhiem():
    ct = {"dieu_phoi_tong": "tong", "cong": [CONG_MAU]}
    p = _phieu("dieuPhoiTong", ct=ct, s={"cong": {"G3": _so_do("agent_con_viec")}}, m="de-tai", mo="G3")
    assert "chịu trách nhiệm trước chủ nhiệm" in p and "14 việc của agent" in p and "hết13" in p and "bấm «Xác thực» ngay trên bản đồ 3D" in p
    assert "undefined" not in _phieu("dieuPhoiTong", ct=ct, s=None, m="de-tai", mo=None)


@pytest.mark.parametrize("cong,buoc,tn,mong", [
    ("G3", {"khau_dang_mo": "G3"}, {"ket_luan": "AGENT_CON_VIEC", "agent_con_viec": [{"id": "A", "label": "b"}]}, ["G3 A: b"]),
    ("", {"khau_dang_mo": "G3"}, {"ket_luan": "AGENT_XONG_CHO_NGUOI", "agent_con_viec": []}, []),
    ("G1", {"khau_dang_mo": "G3"}, {"ket_luan": "AGENT_CON_VIEC", "agent_con_viec": [{"id": "A"}]}, []),
    ("G3", None, None, None), ("G3", {"khau_dang_mo": "G3"}, None, None),
])
def test_do_viec_con_cua_agent(monkeypatch, tmp_path, cong, buoc, tn, mong):
    monkeypatch.setattr(B, "_chay_json", lambda _yk, ds: buoc if "buoc_dang_mo" in ds[0] else tn)
    assert B.viec_con_cua_agent(tmp_path, "x", cong) == mong


XONG = {"ket_luan": "AGENT_XONG_CHO_NGUOI", "agent_con_viec": []}


@pytest.mark.parametrize("cong,chot,goi,mong", [
    ("", True, {"dau": "ab12", "thieu": ["chưa có phiếu"]}, ["dấu ab12"]),                       # giao cả đề tài: gói phải được thẩm định
    ("", True, {"khong_can": "x", "cho": [["chủ nhiệm", "a"], ["agent", "soạn đề xuất"], ["hệ", "chờ G1 khoá trước"]]}, ["soạn đề xuất"]),
    ("", True, {"khong_can": "x", "cho": []}, []), ("", True, None, None),                         # không đo được thì không nói đã xong
    ("", True, {"khong_can": "x", "cho": [["bác sĩ", "1 câu phải trả lời trước"]]}, []),           # câu của bác sĩ không phải việc agent nợ
    ("G1", True, {"dau": "ab12", "thieu": []}, []),                                                # giao một cổng: gói là việc sau đó
    ("G1", False, {"khong_can": "x", "cho": [["agent", "in phiếu chốt"]]}, ["in phiếu chốt"]),     # đề tài mới: cổng chỉ xong khi có phiếu chốt
])
def test_het_viec_o_cong_thi_xem_goi_da_san_sang_chua(monkeypatch, tmp_path, cong, chot, goi, mong):
    lenh = []

    def chay(_yk, ds):
        lenh.append(ds)
        return {"khau_dang_mo": "G1"} if "buoc_dang_mo" in ds[0] else goi if "ky_mot_lan" in ds[0] else XONG
    monkeypatch.setattr(B, "_chay_json", chay)
    (tmp_path / "exports" / "x").mkdir(parents=True)
    ts = {"dau_van_tay_chot": "a"} if chot else {}
    (tmp_path / "exports" / "x" / "study_meta.json").write_text(json.dumps({"gate_params": {"G0": {"dau_van_tay_chot": "a"}, "G1": ts}}), encoding="utf-8")
    ra = B.viec_con_cua_agent(tmp_path, "x", cong)
    assert ra is None if mong is None else (len(ra) == len(mong) and all(m in r for m, r in zip(mong, ra)))
    for ds in lenh:
        assert "--ky" not in ds and ("ky_mot_lan" not in ds[0] or ds[-1] == "--cho-tham-dinh")


def test_may_doc_phieu_tham_dinh_cua_dung_viec(monkeypatch, tmp_path):
    lenh = []
    monkeypatch.setattr(B, "_chay_json", lambda _yk, ds: lenh.append(ds) or {"dat": True})
    assert B.phieu_tham_dinh(tmp_path, "x", "ab12") == {"dat": True}
    B.phieu_tham_dinh(tmp_path, "", "ab12")
    assert lenh == [["tools/tham_dinh_ket_luan.py", "xem", "--study", "x", "--loai", "viec_giao", "--ma", "ab12", "--json"],
                    ["tools/tham_dinh_ket_luan.py", "xem", "--loai", "viec_giao", "--ma", "ab12", "--json"]]


def test_phieu_giao_doi_tham_dinh_bay_buoc_va_so_phuong_an():
    ct = {"dieu_phoi_tong": "tong", "cong": [CONG_MAU]}
    tong = _phieu("dieuPhoiTong", ct=ct, s=None, m="de-tai", mo=None)
    qua = _phieu("quaTong", tong="tong", m="x", o="G3", den="dieu-phoi-g3", phieu="P", chiRa=False)
    for p in (tong, qua):
        assert "đủ bảy bước" in p and "so các phương án theo cùng tiêu chí rồi mới đề xuất" in p and "phương án đã so" in p
    assert "phiếu thẩm định bảy bước còn hiệu lực" in tong.split("TÌNH TRẠNG")[0], "là điều kiện xong, không chỉ là lời khuyên"
    assert "de_xuat_g0_g1.py" in _phieu("cong", c={**CONG_MAU, "id": "G1"}, v=None, m="x", mo="G1", tong="t")
    assert "de_xuat_g0_g1.py" not in _phieu("cong", c=CONG_MAU, v=None, m="x", mo="G3", tong="t")


def test_trang_bao_ngay_khi_ket_luan_chua_tham_dinh():
    node = shutil.which("node")
    if not node:
        pytest.skip("máy không có node")
    mau = B.MAU.read_text(encoding="utf-8")
    ham = re.search(r"^const veThamDinh=.*$", mau, re.M).group(0)
    js = ("const X=s=>String(s).replace(/</g,'&lt;');" + ham + "console.log(JSON.stringify([undefined,{dat:true,doc:['Kết luận <b>'],thieu:[]},"
          "{dat:false,doc:[],thieu:['bước 4 <i>']}].map(veThamDinh)))")
    r = subprocess.run([node, "-e", js], capture_output=True, text=True, encoding="utf-8", timeout=60)
    khong, dat, thieu = json.loads(r.stdout)
    assert khong == ["", ""] and dat[0] == "" and "<details" in dat[1] and "Kết luận &lt;b>" in dat[1]
    assert "chưa thẩm định đủ bảy bước" in thieu[0] and "bước 4 &lt;i>" in thieu[0] and thieu[1] == ""
    assert "${canhTD}<div class=\"kqv\">" in mau, "cảnh báo đứng trước câu trả lời"


def test_viec_cua_cong_di_qua_dieu_phoi_tong():
    p = _phieu("quaTong", tong="tong", m="de-tai", o="cổng G3", den="dieu-phoi-g3", phieu="XONG KHI", chiRa=False)
    assert p.startswith("Vai: tong") and "Các cổng không gặp chủ nhiệm" in p and "Giao phiếu bên dưới cho dieu-phoi-g3" in p
    assert "bạn xử lý trước" in p and "tự đo" in p and p.rstrip().endswith("XONG KHI")
    assert "chỉ rà, không sửa" in _phieu("quaTong", tong="tong", m="x", o="G5", den="dieu-phoi-g5", phieu="x", chiRa=True)
    assert "GIỚI HẠN" in _phieu("quaTong", tong="tong", m="", o="nghề Cỡ mẫu", viec="Hỏi")


def test_trang_chi_giao_cho_dieu_phoi_tong_va_cong_khong_gap_chu_nhiem():
    mau = B.MAU.read_text(encoding="utf-8")  # cảnh 3D không cho cổng gặp chủ nhiệm: test_ban_do_3d_canh_20261227.py chạy cảnh thật
    assert "goi('/giao',{agent:CT.dieu_phoi_tong," in mau and mau.count("goi('/giao',") == 1


def test_thu_da_an_thi_khong_hien():
    """29/12/2026: nút «Xác thực» trong khung đọc tài liệu mang thuộc tính hidden mà vẫn hiện thành ô đen không chữ, bấm được, vì
    lớp «chinh» đặt display. Mọi thứ mang hidden phải ẩn, dù lớp nào đặt display."""
    kieu = re.search(r"<style>(.*?)</style>", B.MAU.read_text(encoding="utf-8"), re.S).group(1)
    assert "[hidden]{display:none!important}" in kieu
    con_lai = kieu.replace("[hidden]{display:none!important}", "")
    assert not re.search(r"display:(?!none)[a-z-]+\s*!important", con_lai), "luật display khác mang !important sẽ làm thứ đã ẩn hiện lại"


# ── Danh mục chạy ngay ──
STUDY, AGENT = {"de-tai-mau"}, {"co-mau-nghien-cuu"}


def test_lenh_dung_gia_tri_that():
    assert B.lenh_cua_viec({"viec": "cham_cong", "study": "de-tai-mau", "gate": "G4"}, STUDY, AGENT) == [
        "tools/hoi_dong_cong.py", "trach-nhiem", "--study", "de-tai-mau", "--gate", "G4"]


@pytest.mark.parametrize("yc", [
    None, [], {}, {"viec": "approve_gate"}, {"viec": "cham_cong", "study": "de-tai-mau"},
    {"viec": "cham_cong", "study": "de-tai-mau", "gate": "G11"}, {"viec": "cham_cong", "study": "../..", "gate": "G1"},
    {"viec": "con_gi", "study": "--all"}, {"viec": "con_gi", "study": ["de-tai-mau"]}, {"viec": "agent", "agent": "x; rm"},
])
def test_yeu_cau_la_bi_tu_choi(yc):
    with pytest.raises(ValueError):
        B.lenh_cua_viec(yc, STUDY, AGENT)


def test_danh_muc_khong_co_lenh_ky_khoa_hay_ghi():
    for v in B.VIEC_CHAY_NGAY.values():
        dong = " ".join(v["lenh"] or [])
        assert not re.search(r"approve|xac_nhan|so_khoa|--ghi|--ap-dung|--i-know|--goi-api|chay_sap|capa", dong), dong


# ── Máy chủ ──
@pytest.fixture()
def may(tmp_path, monkeypatch):
    yk = tmp_path / "medical-ebm-automation"
    (yk / "exports" / "de-tai-mau").mkdir(parents=True)
    (yk / "exports" / "de-tai-mau" / "study_meta.json").write_text('{"title": "Đề tài mẫu"}', encoding="utf-8")
    (yk / "tools").mkdir()
    (yk / "tools" / "study_readiness.py").write_text("import sys; print('đã nhận', sys.argv[2]); sys.exit(1)", encoding="utf-8")
    monkeypatch.setattr(B, "doc_cau_truc", lambda _yk: {"agent": [{"id": "co-mau-nghien-cuu"}], "cong": []})
    m = B.tao_may_chu(tmp_path)
    threading.Thread(target=m.serve_forever, daemon=True).start()
    yield m
    m.shutdown()
    m.server_close()


def _goi(m, kieu, duong, than=None, **dau):
    cong = m.server_address[1]
    k = http.client.HTTPConnection("127.0.0.1", cong, timeout=20)
    k.request(kieu, duong, body=json.dumps(than) if than is not None else None, headers={"Host": f"127.0.0.1:{cong}", **dau})
    r = k.getresponse()
    return r.status, r.read().decode("utf-8")


def _ma(m):
    return re.search(r'"may":\{"ma":"([^"]+)"', _goi(m, "GET", "/")[1]).group(1)


def test_chi_nghe_tren_may_nay(may):
    assert may.server_address[0] == "127.0.0.1"


def test_chay_viec_va_nhan_ket_qua(may):
    ma = _ma(may)
    st, th = _goi(may, "POST", "/viec", {"viec": "con_gi", "study": "de-tai-mau"}, **{"X-Ma-Phien": ma})
    assert st == 202
    for _ in range(100):
        v = json.loads(_goi(may, "GET", "/viec/" + json.loads(th)["id"], **{"X-Ma-Phien": ma})[1])
        if v["xong"]:
            break
        time.sleep(0.1)
    assert v["ma"] == 1 and v["van_ban"] == "đã nhận de-tai-mau"  # mã 1 là «còn việc», không phải hỏng


def test_tai_lieu_agent_nhac_toi_trong_cau_tra_loi_bam_mo_duoc(may, tmp_path, monkeypatch):
    (tmp_path / "audit").mkdir()
    (tmp_path / "audit" / "GOI.md").write_text("gói", encoding="utf-8")
    v = {"id": "0" * 12, "agent": B.DIEU_PHOI_TONG, "study": "de-tai-mau", "xong": True, "su_kien": [], "ket": {"hong": False, "van_ban": "Đã soạn `audit/GOI.md`, còn `audit/mat.md`.", "bi_chan": []}}
    monkeypatch.setattr(may.giao, "xem", lambda ma, tu=0: v)
    ket = json.loads(_goi(may, "GET", "/giao/" + "0" * 12, **{"X-Ma-Phien": _ma(may)})[1])["ket"]
    assert ket["lien"] == {"audit/GOI.md": "audit/GOI.md"} and ket["van_ban"] == v["ket"]["van_ban"] and "lien" not in v["ket"], "bản lưu của việc không bị đổi"
    v["ket"] = None
    assert json.loads(_goi(may, "GET", "/giao/" + "0" * 12, **{"X-Ma-Phien": _ma(may)})[1])["ket"] is None, "việc đang chạy chưa có câu trả lời"


def test_thieu_ma_phien_hay_sai_nguon_deu_bi_chan(may):
    ma, yc = _ma(may), {"viec": "con_gi", "study": "de-tai-mau"}
    assert _goi(may, "POST", "/viec", yc)[0] == 403
    assert _goi(may, "POST", "/viec", yc, **{"X-Ma-Phien": ma, "Origin": "https://trang-la.example"})[0] == 403
    assert _goi(may, "GET", "/", Host="trang-la.example")[0] == 403  # đổi tên miền về 127.0.0.1 cũng không lấy được mã
    assert _goi(may, "POST", "/viec", {"viec": "approve_gate"}, **{"X-Ma-Phien": ma})[0] == 400


def test_may_chu_tu_choi_giao_thang_cho_cong(may, monkeypatch):
    nhan = []
    monkeypatch.setattr(may.giao, "giao", lambda *a: nhan.append(a) or "0" * 12)
    dau = {"X-Ma-Phien": _ma(may)}
    for ai in ("dieu-phoi-g3", "co-mau-nghien-cuu", "giam-khao-cong", None):
        st, th = _goi(may, "POST", "/giao", {"agent": ai, "study": "de-tai-mau", "loi": "làm"}, **dau)
        assert st == 400 and "Giao cho điều phối tổng" in json.loads(th)["loi"]
    than = {"agent": B.DIEU_PHOI_TONG, "study": "de-tai-mau", "loi": "làm"}
    assert _goi(may, "POST", "/giao", {**than, "cong": "G11"}, **dau)[0] == 400
    assert _goi(may, "POST", "/giao", {**than, "cong": "G3"}, **dau)[0] == 202
    assert nhan == [(B.DIEU_PHOI_TONG, "de-tai-mau", "làm", None, "G3")]


def test_cau_truc_that_khop_ten_agent():
    """Có repo y khoa trên máy thì mọi agent thật phải có tên tiếng Việt và chỗ ngồi; CI không có repo đó thì bỏ qua."""
    try:
        yk = B.cay_chinh() / "medical-ebm-automation"
    except SystemExit:
        pytest.skip("không có repo y khoa")
    ct = B.doc_cau_truc(yk)
    assert len(ct["cong"]) == 11 and {a["id"] for a in ct["agent"]} == set(B.TEN_AGENT)
    assert {v["id"] for v in ct["vai_nguoi"]} == set(B.VAI_NGUOI)
