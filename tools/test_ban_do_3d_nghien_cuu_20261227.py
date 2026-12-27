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


# ── Trang ──
def test_chu_trong_ho_so_khong_dong_duoc_the_script():
    trang = B.dung_trang({"x": "</script><img onerror=1>\u2028"}, "<script>const D=/*DU_LIEU_BAN_DO*/null</script>")
    assert trang.count("</script>") == 1 and "<img" not in trang and "\u2028" not in trang


def test_khuon_that_nhung_du_ma_va_khong_goi_mang():
    trang = B.dung_trang({"cau_truc": {}, "de_tai": []})
    for cho in (B.CHO_DU_LIEU, *B.CHO_MA):
        assert cho not in trang
    assert not re.search(r"<(?:script|link|img)[^>]+(?:src|href)=", trang)  # mở được ngoại tuyến
    assert "mô phỏng theo bảng phân công thật" in trang  # nói rõ người đi lại không phải agent đang chạy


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
    assert "chịu trách nhiệm trước chủ nhiệm" in p and "14 việc của agent" in p and "hết13" in p and "Xac Thuc Thong Qua" in p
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


def test_viec_cua_cong_di_qua_dieu_phoi_tong():
    p = _phieu("quaTong", tong="tong", m="de-tai", o="cổng G3", den="dieu-phoi-g3", phieu="XONG KHI", chiRa=False)
    assert p.startswith("Vai: tong") and "Các cổng không gặp chủ nhiệm" in p and "Giao phiếu bên dưới cho dieu-phoi-g3" in p
    assert "bạn xử lý trước" in p and "tự đo" in p and p.rstrip().endswith("XONG KHI")
    assert "chỉ rà, không sửa" in _phieu("quaTong", tong="tong", m="x", o="G5", den="dieu-phoi-g5", phieu="x", chiRa=True)
    assert "GIỚI HẠN" in _phieu("quaTong", tong="tong", m="", o="nghề Cỡ mẫu", viec="Hỏi")


def test_trang_chi_giao_cho_dieu_phoi_tong_va_cong_khong_gap_chu_nhiem():
    mau, canh = B.MAU.read_text(encoding="utf-8"), (B.THU_VIEN / "canh.js").read_text(encoding="utf-8")
    assert "goi('/giao',{agent:CT.dieu_phoi_tong," in mau and mau.count("goi('/giao',") == 1
    assert "toi(tong,n)" in canh and "toi(dp,n)" not in canh and "trao(dp,n" not in canh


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
