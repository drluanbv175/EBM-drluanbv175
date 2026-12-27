#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — giao việc thật từ bản đồ 3D và tự đo lại khi hồ sơ đổi. Dùng Claude GIẢ (một tệp Python), không gọi mạng."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import pytest

_sp = importlib.util.spec_from_file_location("_t_giao_viec_3d", Path(__file__).resolve().parent / "ban_do_3d_giao_viec.py")
G = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(G)


def _d(**k):
    return json.dumps(k, ensure_ascii=False)


def _goi(ma, ten, vao, cha=None):
    return _d(type="assistant", session_id="s1", parent_tool_use_id=cha,
              message={"content": [{"type": "tool_use", "id": ma, "name": ten, "input": vao}]})


def _tra(ma, cha=None, **k):
    return _d(type="user", parent_tool_use_id=cha, message={"content": [{"type": "tool_result", "tool_use_id": ma}]}, **k)


# ── Phiên dịch luồng ──
def test_giao_lam_xong_dung_nguoi():
    p = G.PhienDich("dieu-phoi-g3")
    assert p.dong(_goi("t1", "Agent", {"subagent_type": "co-mau-nghien-cuu", "description": "Tính cỡ mẫu"})) == [
        {"loai": "giao", "ai": "dieu-phoi-g3", "den": "co-mau-nghien-cuu", "chu": "Tính cỡ mẫu"}]
    assert p.dong(_goi("t2", "Read", {"file_path": "/a/b/de-cuong.md"}, "t1")) == [
        {"loai": "lam", "ai": "co-mau-nghien-cuu", "chu": "Đọc de-cuong.md"}]
    assert p.dong(_goi("t3", "SubagentHandback", {}, "t1")) == []
    assert p.dong(_tra("t2", "t1")) == []
    assert p.dong(_tra("t1")) == [{"loai": "xong", "ai": "co-mau-nghien-cuu", "den": "dieu-phoi-g3"}]
    assert p.phien == "s1"


def test_agent_chay_nen_chi_xong_khi_co_thong_bao():
    p = G.PhienDich("dieu-phoi-g3")
    p.dong(_goi("t1", "Agent", {"subagent_type": "co-mau-nghien-cuu"}))
    assert p.dong(_tra("t1", tool_use_result={"status": "async_launched"})) == []
    assert [e["loai"] for e in p.dong(_d(type="system", subtype="task_notification", tool_use_id="t1"))] == ["xong"]


@pytest.mark.parametrize("dong", ["", "không phải json", "[]", "3", '{"type":"assistant","message":{"content":"chữ"}}', '{"type":"la"}'])
def test_dong_la_khong_lam_hong(dong):
    assert G.PhienDich("a").dong(dong) == []


# ── Môi trường và chốt cấm ──
def test_moi_truong_khong_mang_khoa_api():
    ra = G.moi_truong({"PATH": "x", "ANTHROPIC_API_KEY": "k", "CLAUDE_CODE_SESSION_ID": "s", "CLAUDECODE": "1", "CLAUDE_CONFIG_DIR": "/c"})
    assert ra == {"PATH": "x", "CLAUDE_CONFIG_DIR": "/c", "PYTHONUTF8": "1"}


@pytest.mark.parametrize("ten", ["approve_gate", "xac_nhan_lai_cong", "ebm-secrets", "api_khi_can", "--goi-api", "--no-verify", "Phat Khoa"])
def test_lenh_cua_nguoi_bi_cam(ten):
    assert f"Bash(*{ten}*)" in G.CAM


# ── Chạy với Claude giả ──
GIA = r'''
import json, sys, time
loi = sys.stdin.read()
print(json.dumps({"type": "system", "subtype": "init", "session_id": "phien-gia"}), flush=True)
if "treo" in loi:
    time.sleep(60)
if "hong" in loi:
    sys.stderr.write("lỗi giả"); sys.exit(1)
print(json.dumps({"type": "result", "is_error": False, "session_id": "phien-gia", "result": loi if "TRẢ LỜI" in loi else json.dumps([loi, sys.argv[1:]], ensure_ascii=False)}), flush=True)
'''


@pytest.fixture()
def giao(tmp_path):
    (tmp_path / "gia.py").write_text(GIA, encoding="utf-8")
    g = G.GiaoViec(tmp_path, [sys.executable, str(tmp_path / "gia.py")])
    yield g
    g.dung_het()


def _doi(g, ma, giay=20):
    het = time.time() + giay
    while time.time() < het:
        v = g.xem(ma)
        if v["xong"]:
            return v
        time.sleep(0.05)
    raise AssertionError("việc không xong")


def test_giao_roi_noi_tiep_cung_cuoc(giao, tmp_path):
    ma = giao.giao("dieu-phoi-g3", "mau", "--dangerously-skip-permissions làm việc này")
    v = _doi(giao, ma)
    loi, doi_so = json.loads(v["ket"]["van_ban"].split("\n\n")[0])
    assert loi.startswith("--dangerously") and not any("dangerously" in x for x in doi_so)  # lời giao không thành cờ lệnh
    assert doi_so[doi_so.index("--permission-mode") + 1] == "auto" and "Bash(*approve_gate*)" in doi_so
    assert doi_so[doi_so.index("--agent") + 1] == "dieu-phoi-g3" and "--resume" not in doi_so
    _, ds2 = json.loads(_doi(giao, giao.giao("", "", "tiếp đi", ma))["ket"]["van_ban"].split("\n\n")[0])
    assert ds2[ds2.index("--resume") + 1] == "phien-gia" and ds2[ds2.index("--agent") + 1] == "dieu-phoi-g3"
    time.sleep(0.2)
    assert len(G.tep_nhat_ky(tmp_path).read_text(encoding="utf-8").splitlines()) == 2


def test_mot_de_tai_mot_viec_va_dung_duoc(giao):
    ma = giao.giao("a", "mau", "treo máy")
    with pytest.raises(ValueError, match="Đề tài này đang có một việc"):
        giao.giao("b", "mau", "việc khác")
    assert giao.dung(ma)
    v = _doi(giao, ma)
    assert v["ket"]["hong"] and "đã dừng" in v["ket"]["van_ban"]


def test_agent_chet_giua_chung_bao_hong_khong_bao_xong(giao):
    v = _doi(giao, giao.giao("a", "mau", "hong nhé"))
    assert v["ket"]["hong"] and "lỗi giả" in v["ket"]["van_ban"]


@pytest.mark.parametrize("loi", ["", "  ", None, 5, "x" * 17000])
def test_loi_giao_xau_bi_tu_choi(giao, loi):
    with pytest.raises(ValueError):
        giao.giao("a", "mau", loi)
    assert not giao.viec


def _giao_co_do(tmp_path, *lan_do):
    """Mỗi lần đo lại lấy một kết quả trong `lan_do`; hết thì lặp cái cuối."""
    (tmp_path / "gia.py").write_text(GIA, encoding="utf-8")
    ds = list(lan_do)
    return G.GiaoViec(tmp_path, [sys.executable, str(tmp_path / "gia.py")], lambda *_: ds.pop(0) if len(ds) > 1 else ds[0])


PHIEU = f"{G.DIEU_KIEN_XONG}\n- không còn việc nào của agent"


@pytest.mark.parametrize("lan_do,vong,cau", [
    (([],), 1, "không còn việc"), ((["a", "b"], ["b"], []), 3, "không còn việc"), ((["a"], ["a"]), 2, "không bớt được việc nào"),
    ((["a", "b", "c", "d", "e"], ["b", "c", "d", "e"], ["c", "d", "e"], ["d", "e"]), 4, "còn 2 việc chưa xong"),
    ((None,), 1, "không hiểu là đã đạt"),
])
def test_tu_do_lai_va_giao_tiep_toi_khi_het_viec(tmp_path, lan_do, vong, cau):
    g = _giao_co_do(tmp_path, *lan_do)
    ma = g.giao("dieu-phoi-tong", "mau", PHIEU, cong="G3")
    v = _doi(g, ma, 40)
    assert cau in v["ket"]["da_do_lai"] and not v["ket"]["hong"]
    assert sum("Máy đo lại" in s.get("chu", "") for s in v["su_kien"]) == vong
    if vong > 1:
        loi, ds = json.loads(v["ket"]["van_ban"].split("\n\n")[0])
        assert "vẫn còn việc" in loi and ds[ds.index("--resume") + 1] == "phien-gia"


HOI = PHIEU + "\nĐã xong phần đầu.\n**" + G.CAN_TRA_LOI + "** chọn A hay B?"


@pytest.mark.parametrize("study,loi", [("mau", HOI), ("", PHIEU), ("mau", PHIEU + " hong"), ("mau", "Vì sao G1 dừng?")])
def test_cho_bac_si_hay_hong_hay_chi_hoi_thi_khong_tu_giao_tiep(tmp_path, study, loi):
    g = _giao_co_do(tmp_path, ["a"])
    v = _doi(g, g.giao("a", study, loi))
    assert "da_do_lai" not in v["ket"]


def test_tra_loi_cau_hoi_thi_viec_cu_di_tiep_con_hoi_them_thi_khong(tmp_path):
    g, nhan = _giao_co_do(tmp_path, []), []
    g.con_viec = lambda *a: nhan.append(a) or []
    ma = g.giao("a", "mau", HOI, cong="G3")
    _doi(g, ma)
    sau = g.giao("a", "mau", "Chọn A", ma)
    assert "da_do_lai" in _doi(g, sau)["ket"] and nhan == [("mau", "G3")]  # vẫn đo đúng cổng được giao lúc đầu
    assert "da_do_lai" not in _doi(g, g.giao("a", "mau", "Giải thích thêm giúp tôi", sau))["ket"] and len(nhan) == 1


def test_dung_giua_hai_vong_thi_khong_chay_tiep(tmp_path):
    g, mo, luot = _giao_co_do(tmp_path, ["a"]), None, []
    mo, g._mo = g._mo, lambda *a: luot.append(a) or mo(*a)

    def do(*_a):  # bác sĩ bấm Dừng đúng lúc máy đang đo lại
        assert g.dung(g.dang_chay()[0])
        return ["a"]
    g.con_viec = do
    v = _doi(g, g.giao("a", "mau", PHIEU))
    assert v["ket"]["hong"] and "đã dừng" in v["ket"]["van_ban"] and len(luot) == 1


# ── Canh hồ sơ ──
@pytest.fixture()
def canh(tmp_path):
    hs = tmp_path / "mau"
    hs.mkdir()
    (hs / "a.md").write_text("1", encoding="utf-8")
    so, lan = {}, []

    def do(s, dau):
        lan.append(dau)
        so[s] = {"do_luc": "2026-12-27T15:00+07:00", "dau": dau}
    c = G.CanhHoSo(lambda: ["mau"], lambda s: hs, lambda: so, do)
    c.hs, c.lan, c.so = hs, lan, so
    return c


T0 = 1798358400.0  # 27/12/2026 15:00 giờ Việt Nam


def test_mo_lan_dau_do_ngay_xong_thi_thoi(canh):
    dau = canh.can_do("mau", T0)
    assert dau
    canh.do("mau", dau)
    assert canh.can_do("mau", T0 + 1000) is None


def test_ho_so_doi_thi_do_nhung_doi_yen(canh):
    canh.do("mau", canh.can_do("mau", T0))
    (canh.hs / "a.md").write_text("22", encoding="utf-8")
    assert canh.can_do("mau", T0 + 1000) is None        # vừa đổi, chưa yên
    assert canh.can_do("mau", T0 + 1041) not in (None, canh.lan[0])


def test_so_do_qua_cu_thi_do_lai(canh):
    canh.do("mau", canh.can_do("mau", T0))
    assert canh.can_do("mau", T0 + 7 * 3600)


def test_khong_do_lap_lien_tuc(canh):
    canh.lan_do["mau"] = T0
    assert canh.can_do("mau", T0 + 599) is None and canh.can_do("mau", T0 + 601)


def test_dau_bo_qua_tep_an_va_thay_xoa_tep(tmp_path):
    (tmp_path / "a").write_text("1", encoding="utf-8")
    d = G.dau_ho_so(tmp_path)
    (tmp_path / ".DS_Store").write_text("x", encoding="utf-8")
    (tmp_path / "~$mo.docx").write_text("x", encoding="utf-8")
    assert G.dau_ho_so(tmp_path) == d
    os.remove(tmp_path / "a")
    assert G.dau_ho_so(tmp_path) != d
