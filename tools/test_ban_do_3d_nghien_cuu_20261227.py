#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — `tools/ban_do_3d_nghien_cuu.py`: bản đồ không được báo xanh khi chưa đo, và nút «Chạy ngay» không được
thành cửa chạy lệnh tuỳ ý. Dùng cấu trúc và đề tài TỰ ĐẶT, không cần repo y khoa."""
from __future__ import annotations

import http.client
import importlib.util
import json
import re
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


def _cong(ma, ky=(), **viec):
    return {"id": ma, "dieu_phoi": "dieu-phoi-" + ma.lower(), "ky": list(ky),
            "nhiem_vu": [{"agent": a.replace("_", "-"), "cham": list(c)} for a, c in viec.items()]}


def test_moi_cong_la_phong_cua_chinh_agent_lam_cong_do():
    cong = [_cong("G1", thiet_ke=["tham-dinh", "co-mau"], an_toan=["tham-dinh"]),
            _cong("G3", co_mau=["tham-dinh"], dieu_phoi_g3=["thiet-ke"]),
            _cong("G4", ["TK", "PI"], thiet_ke=["co-mau"]), _cong("G10", ["PI"], so_cai=[])]
    cho = B.xep_cho(cong, ["PI", "TK", "LE"])
    assert cho["G1"]["ban"] == ["thiet-ke", "an-toan"] and cho["G4"]["ban"] == ["thiet-ke"]  # làm hai cổng, có bàn ở cả hai
    assert cho["G4"]["nha"] == ["nguoi:TK"] and "thiet-ke" in cho["G1"]["nha"]
    assert cho["G3"]["ban"] == ["co-mau", "tham-dinh"]  # chỉ chấm chéo: cổng ít người nhất; điều phối cổng không chiếm bàn agent
    assert cho["G4"]["ky"] == "nguoi:TK" and cho["G10"]["ky"] == "nguoi:PI" and cho["G1"]["ky"] is None
    ngoi = [x for c in cho.values() for x in c["nha"]]
    assert len(ngoi) == len(set(ngoi))  # mỗi người đúng một chỗ quen


def test_ba_vai_soat_deu_la_phan_bien():
    ds = [B.VAI_CHUNG[k][0] for k in ("giam-khao-cong", "phan-bien-tranh-bien", "trong-tai-tranh-bien")]
    assert ds == ["Phản biện soát lỗi", "Phản biện đối lập", "Phản biện phân xử"]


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


def test_cau_truc_that_khop_ten_agent():
    """Có repo y khoa trên máy thì mọi agent thật phải có tên tiếng Việt và chỗ ngồi; CI không có repo đó thì bỏ qua."""
    try:
        yk = B.cay_chinh() / "medical-ebm-automation"
    except SystemExit:
        pytest.skip("không có repo y khoa")
    ct = B.doc_cau_truc(yk)
    assert len(ct["cong"]) == 11 and {a["id"] for a in ct["agent"]} == set(B.TEN_AGENT)
    assert {v["id"] for v in ct["vai_nguoi"]} == set(B.VAI_NGUOI)
