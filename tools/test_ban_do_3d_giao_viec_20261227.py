#!/usr/bin/env python3
"""Hồi quy 27/12/2026 — giao việc thật từ bản đồ 3D và tự đo lại khi hồ sơ đổi. Dùng Claude GIẢ (một tệp Python), không gọi mạng."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from datetime import datetime, timedelta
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


def _he(phu, ma, **k):
    return _d(type="system", subtype=phu, tool_use_id=ma, task_id="a1", **k)


def test_goi_lai_agent_da_bao_cao_hien_thanh_mot_luot_giao():
    """Dòng thật của Claude Code 27/12/2026: agent đã báo cáo rồi được nhắn làm tiếp thì việc của nó vẫn mang mã của lượt gọi ĐẦU, còn bắt đầu
    và kết thúc mang mã của lượt nhắn. Bỏ sót thì trang không hiện khúc «trả về sửa rồi soát lại»."""
    con = {}
    p = G.PhienDich("dieu-phoi-nghien-cuu", con)
    p.dong(_goi("t1", "Agent", {"subagent_type": "dieu-phoi-g3", "description": "Làm G3"}))
    assert p.dong(_he("task_started", "t1", subagent_type="dieu-phoi-g3", is_backgrounded=False)) == []  # lượt gọi đầu đã báo rồi
    p.dong(_tra("t1"))
    p = G.PhienDich("dieu-phoi-nghien-cuu", con)  # vòng sau của cùng một việc: bộ đọc mới, vẫn nhớ ai là ai
    assert p.dong(_goi("t9", "SendMessage", {"to": "a1", "summary": "Sửa số ca biến cố"})) == [
        {"loai": "lam", "ai": "dieu-phoi-nghien-cuu", "chu": "Nhắn agent làm tiếp: Sửa số ca biến cố"}]
    assert p.dong(_he("task_started", "t9", subagent_type="dieu-phoi-g3", is_backgrounded=True)) == [
        {"loai": "giao", "ai": "dieu-phoi-nghien-cuu", "den": "dieu-phoi-g3", "chu": "Sửa số ca biến cố", "lai": True}]
    assert p.dong(_tra("t9", tool_use_result={"success": True, "resumedAgentId": "a1"})) == [], "mới nhắn được, chưa phải làm xong"
    assert p.dong(_goi("t10", "Edit", {"file_path": "/x/G3.md"}, "t1")) == [{"loai": "lam", "ai": "dieu-phoi-g3", "chu": "Sửa G3.md"}]
    assert p.dong(_he("task_notification", "t9")) == [{"loai": "xong", "ai": "dieu-phoi-g3", "den": "dieu-phoi-nghien-cuu"}]
    assert p.dong(_he("task_started", "la", subagent_type="x")) == []


def _ket(chu, hong=False, chan=(), phu="success"):
    return _d(type="result", subtype=phu, is_error=hong, result=chu, permission_denials=[{"tool_name": "Read", "tool_input": {"file_path": x}} for x in chan])


def test_dong_ket_thuc_rong_khong_xoa_cau_tra_loi_va_khong_giau_viec_bi_chan():
    p = G.PhienDich("a")
    for d in (_ket("Báo cáo nháp", chan=["/k/1.md"]), _ket("Báo cáo cuối", chan=["/k/1.md", "/k/2.md"]), _ket("", chan=["/k/3.md"])):
        p.dong(d)
    assert p.ket == {"hong": False, "van_ban": "Báo cáo cuối", "bi_chan": ["Đọc 1.md", "Đọc 2.md", "Đọc 3.md"]}
    p.dong(_ket("", hong=True, phu="error_max_turns"))
    assert p.ket["hong"] and p.ket["van_ban"] == "Agent dừng vì lỗi (error_max_turns)."
    q = G.PhienDich("a")
    q.dong(_ket(""))
    assert q.ket["van_ban"] == G.KHONG_TRA_LOI and not q.ket["hong"], "không có câu trả lời thì nói không có, không ghi «success»"
    q.dong(_ket("Đây rồi"))
    assert q.ket["van_ban"] == "Đây rồi"


@pytest.mark.parametrize("dong", ["", "không phải json", "[]", "3", '{"type":"assistant","message":{"content":"chữ"}}', '{"type":"la"}'])
def test_dong_la_khong_lam_hong(dong):
    assert G.PhienDich("a").dong(dong) == []


@pytest.mark.parametrize("lenh,mong", [  # lệnh thật của agent 27/12/2026, không kèm ghi chú nào
    ('cd medical-ebm-automation && ls exports/x/ 2>&1 | head -50; python3 tools/buoc_dang_mo.py --study x; echo "MA=$?"', "Xem khâu đang mở"),
    ("PY=~/.ebm-venv/bin/python; $PY tools/hoi_dong_cong.py trach-nhiem --study x --gate ALL; echo MA=$?; cat x/study_meta.json | head -80",
     "Đo phần việc của agent ở các cổng"),
    ("PY=a; $PY tools/nhat_quan_xuyen_cong.py --study x | tail; $PY -B tools/hoi_dong_cong.py tom-tat; $PY tools/hoi_dong_cong.py x",
     "Đối chiếu giữa các cổng, đo phần việc của agent ở các cổng"),
    ("~/.ebm-venv/bin/python -B tools/g3_quality_gate.py --study x && python3 tools/run_g3_auto.py", "Chấm cổng G3, dựng hồ sơ G3"),
    ("sed -n 60,122p exports/x/GOI_DE_XUAT_*.md", "Đọc hồ sơ"), ("PY=a; sed -n 53,127p tools/de_xuat_g0_g1.py | head", "Đọc hồ sơ"),
    ("python3 tools/la_lam.py", "Chạy công cụ la_lam"), ("rm -rf x; ls", "Chạy lệnh"), ("", "Chạy lệnh"),
    ("cat > /tmp/phieu.json <<'EOF'\n{\"gia_tri\": \"python3 tools/buoc_dang_mo.py\"}\nEOF\npython3 tools/tham_dinh_ket_luan.py kiem --tep /tmp/phieu.json",
     "Viết phieu.json, lập phiếu thẩm định bảy bước")])
def test_lenh_khong_ghi_chu_van_noi_duoc_dang_lam_gi(lenh, mong):
    assert G._ten_viec("Bash", {"command": lenh}) == mong
    assert G._ten_viec("Bash", {"command": lenh, "description": "Đo lại G1"}) == "Đo lại G1"


# ── Môi trường và chốt cấm ──
def test_moi_truong_khong_mang_khoa_api():
    ra = G.moi_truong({"PATH": "x", "ANTHROPIC_API_KEY": "k", "CLAUDE_CODE_SESSION_ID": "s", "CLAUDECODE": "1", "CLAUDE_CONFIG_DIR": "/c"})
    assert ra == {"PATH": "x", "CLAUDE_CONFIG_DIR": "/c", "PYTHONUTF8": "1"}


@pytest.mark.parametrize("ten", ["approve_gate", "xac_nhan_lai_cong", "ebm-secrets", "api_khi_can", "--goi-api", "--no-verify", "Phat Khoa", "quyet_dinh_cho.py*xong"])
def test_lenh_cua_nguoi_bi_cam(ten):
    assert f"Bash(*{ten}*)" in G.CAM


# ── Chạy với Claude giả ──
GIA = r'''
import json, sys, time
loi = sys.stdin.read()
print(json.dumps({"type": "system", "subtype": "init", "session_id": "phien-gia"}), flush=True)
if "treo" in loi:
    time.sleep(60)
if "GIA-HONG" in loi:
    sys.stderr.write("lỗi giả"); sys.exit(1)
if "goi-kiem" in loi:
    print(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "k1", "name": "Agent", "input": {"subagent_type": "tham-dinh-dau-ra"}}]}}), flush=True)
if "lam-tiep" in loi:
    print(json.dumps({"type": "assistant", "parent_tool_use_id": "k1", "message": {"content": [{"type": "tool_use", "id": "k2", "name": "Read", "input": {"file_path": "/x/a.md"}}]}}), flush=True)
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


def test_noi_tiep_van_nho_ai_la_ai(giao):
    ma = giao.giao("dieu-phoi-nghien-cuu", "mau", "goi-kiem một lượt")
    _doi(giao, ma)
    v = _doi(giao, giao.giao("", "", "lam-tiep phần đó", ma))
    assert {"loai": "lam", "ai": "tham-dinh-dau-ra", "chu": "Đọc a.md"} in [{k: e[k] for k in ("loai", "ai", "chu")} for e in v["su_kien"] if e["loai"] == "lam"]


def _nhat_ky(goc, *ds):
    G.tep_nhat_ky(goc).parent.mkdir(exist_ok=True)
    G.tep_nhat_ky(goc).write_text("\n".join(x if isinstance(x, str) else json.dumps(
        {"id": "0" * 12, "luc": datetime.now().astimezone().isoformat(), "agent": "a", "study": "mau", "loi": "việc", "phien": "p", "giay": 5,
         "ket": {"hong": False, "van_ban": "xong"}, **x}) for x in ds) + "\n", encoding="utf-8")


def test_mo_lai_ban_do_van_doc_va_noi_tiep_duoc_viec_cu(giao, tmp_path):
    """28/12/2026: đóng bản đồ là mất câu trả lời của điều phối tổng, bác sĩ không nói tiếp được."""
    ma = giao.giao("dieu-phoi-nghien-cuu", "mau", "việc đầu", cong="G3")
    _doi(giao, ma)
    time.sleep(0.2)
    moi = G.GiaoViec(tmp_path, giao.lenh)
    v = moi.xem(ma)
    assert v["xong"] and v["cong"] == "G3" and "việc đầu" in v["ket"]["van_ban"] and v["su_kien"] == []
    _, ds = json.loads(_doi(moi, moi.giao("", "", "tiếp đi", ma))["ket"]["van_ban"].split("\n\n")[0])
    assert ds[ds.index("--resume") + 1] == "phien-gia" and ds[ds.index("--agent") + 1] == "dieu-phoi-nghien-cuu"
    time.sleep(0.2)
    assert [x["id"] for x in moi.lich_su("mau")][-1] == ma and len(moi.lich_su("mau")) == 2 and moi.lich_su("khác") == []
    assert moi.xem("f" * 12) is None


def test_nhat_ky_hong_mot_dong_khong_mat_ca_lich_su(tmp_path):
    _nhat_ky(tmp_path, "{hỏng", {"id": "1" * 12}, "[1]", {"id": None}, {"id": "2" * 12, "ket": None}, {"id": "3" * 12, "loi": "x" * 5000})
    ra = G.GiaoViec(tmp_path, ["x"]).lich_su("mau")
    assert [x["id"][0] for x in ra] == ["3", "1"] and len(ra[0]["loi"]) == 1200
    assert G.GiaoViec(tmp_path / "trong", ["x"]).lich_su("mau") == []


HOI_BS = {"hong": False, "van_ban": "Đã xong.\n**" + G.CAN_TRA_LOI + "** A hay B?"}


@pytest.mark.parametrize("ds,mong", [
    ([{"id": "1" * 12, "ket": HOI_BS}], {"mau": "1" * 12}), ([{"id": "1" * 12, "ket": HOI_BS}, {"id": "2" * 12}], {}),  # đã nói tiếp hay giao việc khác
    ([{"id": "1" * 12, "ket": {**HOI_BS, "hong": True}}], {}), ([{"id": "1" * 12, "ket": HOI_BS, "luc": "2020-01-01T00:00+07:00"}], {}),
    ([{"id": "1" * 12, "ket": HOI_BS, "luc": "hỏng"}], {}), ([{"id": "1" * 12, "ket": HOI_BS}, {"id": "2" * 12, "study": "khác"}], {"mau": "1" * 12}),
    ([{"id": "1" * 12, "ket": HOI_BS, "study": ""}], {"": "1" * 12}),
])
def test_viec_dang_dung_de_hoi_thi_nhac_bac_si(tmp_path, ds, mong):
    _nhat_ky(tmp_path, *ds)
    g = G.GiaoViec(tmp_path, ["x"])
    assert g.cho_tra_loi() == mong
    assert [x["id"] for x in g.lich_su("mau") if x["hoi"]] == [v for k, v in mong.items() if k == "mau"]
    g.viec["a"] = {"study": "mau", "xong": False}
    assert "mau" not in g.cho_tra_loi(), "đang làm tiếp thì không nhắc nữa"


def test_mot_de_tai_mot_viec_va_dung_duoc(giao):
    ma = giao.giao("a", "mau", "treo máy")
    with pytest.raises(ValueError, match="Đề tài này đang có một việc"):
        giao.giao("b", "mau", "việc khác")
    assert giao.dung(ma)
    v = _doi(giao, ma)
    assert v["ket"]["hong"] and "đã dừng" in v["ket"]["van_ban"]


def test_bao_viec_dang_chay_theo_dung_de_tai(giao):
    """28/12/2026: bản đồ đang xem đề tài này mà diễn việc của đề tài kia thì hình không còn trung thực."""
    a, b = giao.giao("dieu-phoi-nghien-cuu", "mau", "treo máy"), giao.giao("dieu-phoi-nghien-cuu", "khac", "treo máy")
    assert giao.theo_de_tai() == {"mau": a, "khac": b}
    assert giao.dung(a)
    _doi(giao, a)
    assert giao.theo_de_tai() == {"khac": b}, "việc đã dừng thì không còn là đang chạy"


def test_agent_chet_giua_chung_bao_hong_khong_bao_xong(giao):
    v = _doi(giao, giao.giao("a", "mau", "GIA-HONG nhé"))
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


@pytest.mark.parametrize("study,loi", [("mau", HOI), ("", PHIEU), ("mau", PHIEU + " GIA-HONG"), ("mau", "Vì sao G1 dừng?")])
def test_cho_bac_si_hay_hong_hay_chi_hoi_thi_khong_tu_giao_tiep(tmp_path, study, loi):
    g = _giao_co_do(tmp_path, ["a"])
    v = _doi(g, g.giao("a", study, loi))
    assert "da_do_lai" not in v["ket"]


def test_tra_loi_cau_hoi_thi_viec_cu_di_tiep_con_hoi_them_thi_khong(tmp_path):
    g, nhan = _giao_co_do(tmp_path, []), []
    g.con_viec = lambda *a: nhan.append(a) or []
    ma = g.giao("a", "mau", HOI, cong="G3")
    assert _doi(g, ma)["cong"] == "G3", "cảnh 3D phải biết việc thuộc cổng nào"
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


# ── Thẩm định bảy bước trước khi nói với bác sĩ (bác sĩ 27/12/2026) ──
def _dat(muc="day_du", phut=0, ai="tham-dinh-dau-ra"):
    return {"dat": True, "thieu": [], "doc": ["Kết luận: xong"], "muc": muc, "nguoi_kiem": ai,
            "luc_cat": (datetime.now().astimezone() - timedelta(minutes=phut)).isoformat(timespec="seconds")}


THIEU = {"dat": False, "thieu": ["bước 4: chưa nêu điều gì làm kết luận này sai"], "doc": [], "muc": None, "luc_cat": None, "nguoi_kiem": None}


def _giao_co_phieu(tmp_path, *phieu, con=()):
    """`phieu`: mỗi vòng máy đọc được một phiếu (hàm thì gọi tới, để giờ cất là giờ thật); hết thì lặp cái cuối."""
    g, ds = _giao_co_do(tmp_path, *(con or ([],))), list(phieu)

    def doc(*_a):
        x = ds.pop(0) if len(ds) > 1 else ds[0]
        return x() if callable(x) else x
    g.phieu, g.luot, mo = doc, [], g._mo
    g._mo = lambda *a: g.luot.append(a) or mo(*a)
    return g


def test_loi_giao_mang_ma_viec_ma_khong_doi_loi_bac_si(tmp_path):
    g = _giao_co_phieu(tmp_path, _dat)
    ma = g.giao("a", "mau", PHIEU + " goi-kiem")
    v = _doi(g, ma)
    nhan = json.loads(v["ket"]["van_ban"].split("\n\n")[0])[0]
    assert v["loi"] == PHIEU + " goi-kiem" and nhan.startswith(v["loi"]) and ma in nhan and "--study mau" in nhan and "day_du" in nhan
    assert v["ket"]["tham_dinh"] == {"dat": True, "doc": ["Kết luận: xong"], "thieu": []} and len(g.luot) == 1
    assert "lời thường" in nhan and "mã trạng thái của máy" in nhan, "câu trả lời viết cho bác sĩ đọc"
    assert "--study" not in G.loi_tham_dinh("ab", "", False) and "gon" in G.loi_tham_dinh("ab", "", False)


def test_ma_viec_khong_giong_so_dinh_danh(tmp_path, monkeypatch):
    """Phiếu thẩm định mang mã việc; mã có dãy số dài thì bộ lọc định danh của repo y khoa chặn phiếu."""
    cap = ["0123" + "45678901", "a123" + "45678bcd", "0912" + "345678ab", "a1b2c3d4e5f6", "ffffffffffff"]
    monkeypatch.setattr(G.secrets, "token_hex", lambda n: cap.pop(0))
    ma = _giao_co_phieu(tmp_path, _dat).giao("a", "mau", PHIEU)
    assert ma == "a1b2c3d4e5f6" and cap == ["ffffffffffff"]


def test_ban_do_khac_co_luat_tham_dinh_rieng_thi_khong_bi_chen_loi_dan(tmp_path):
    """Bản đồ hệ chứng cứ dùng chung lớp này, có sổ bảy bước riêng: chèn lời dặn của hệ nghiên cứu là giao sai việc cho agent."""
    g = _giao_co_do(tmp_path, [])
    v = _doi(g, g.giao("dieu-phoi-chung-cu", "", "Xem cảnh báo thuốc tuần này"))
    assert json.loads(v["ket"]["van_ban"])[0] == "Xem cảnh báo thuốc tuần này" and "tham_dinh" not in v["ket"]
    sp = importlib.util.spec_from_file_location("_t_ban_do_chung_cu_dung_chung", Path(__file__).resolve().parent / "ban_do_3d_chung_cu.py")
    chung_cu = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(chung_cu)
    may = chung_cu.tao_may_chu(tmp_path)  # máy chủ thật của bản đồ chứng cứ, chưa phục vụ ai
    try:
        assert may.giao.phieu is None and "tham_dinh_bay_buoc.py" in chung_cu.GV.LOI_NEN
    finally:
        may.server_close()


@pytest.mark.parametrize("loi", [PHIEU, "Vì sao G1 dừng?", HOI], ids=["viec-lon", "cau-hoi", "agent-dang-hoi"])
def test_chua_tham_dinh_thi_tra_ve_dung_mot_lan_roi_bao_bac_si(tmp_path, loi):
    g = _giao_co_phieu(tmp_path, THIEU)
    v = _doi(g, g.giao("a", "mau", loi))
    assert len(g.luot) == 2 and not v["ket"]["hong"]
    assert v["ket"]["tham_dinh"] == {"dat": False, "doc": [], "thieu": THIEU["thieu"]}
    assert sum("trả về làm tiếp" in s.get("chu", "") for s in v["su_kien"]) == 1
    assert "bước 4: chưa nêu" in v["ket"]["van_ban"], "agent phải được nghe đúng chỗ còn thiếu"


def test_bo_sung_phieu_xong_thi_dat(tmp_path):
    g = _giao_co_phieu(tmp_path, {**THIEU, "thieu": ["goi-kiem"]}, _dat)
    v = _doi(g, g.giao("a", "mau", PHIEU))
    assert len(g.luot) == 2 and v["ket"]["tham_dinh"]["dat"] and v["ket"]["tham_dinh"]["doc"]


@pytest.mark.parametrize("phieu,loi,cau", [
    (lambda: _dat(phut=30), PHIEU + " goi-kiem", "từ trước lượt làm vừa rồi"),
    (lambda: _dat("gon", ai=None), PHIEU, "cần phiếu mức day_du"),
    (_dat, PHIEU, "chưa được gọi lần nào"),
    (_dat, "Có nên hoãn không?", "chưa được gọi lần nào"),
    (lambda: _dat(ai="phan-bien-doc-lap"), PHIEU + " goi-kiem", "phan-bien-doc-lap đã kiểm"),
], ids=["phieu-cu", "viec-lon-muc-gon", "khong-goi-nguoi-kiem", "cau-hoi-khai-khong", "khai-nham-nguoi-kiem"])
def test_phieu_khai_khong_dung_viec_that_thi_khong_tinh(tmp_path, phieu, loi, cau):
    g = _giao_co_phieu(tmp_path, phieu)
    td = _doi(g, g.giao("a", "mau", loi))["ket"]["tham_dinh"]
    assert not td["dat"] and td["doc"] == [] and cau in " ".join(td["thieu"]) and len(td["thieu"]) == 1


def test_cau_hoi_nho_dung_phieu_gon(tmp_path):
    g = _giao_co_phieu(tmp_path, lambda: _dat("gon", ai=None))
    assert _doi(g, g.giao("a", "", "Vì sao G1 dừng?"))["ket"]["tham_dinh"]["dat"] and len(g.luot) == 1


def test_viec_lon_da_xong_ma_hoi_them_thi_phieu_gon_la_du(tmp_path):
    g = _giao_co_phieu(tmp_path, _dat, lambda: _dat("gon", ai=None))
    ma = g.giao("a", "mau", PHIEU + " goi-kiem")
    assert _doi(g, ma)["ket"]["tham_dinh"]["dat"]
    v = _doi(g, g.giao("a", "mau", "Giải thích thêm giúp tôi", ma))
    assert v["ket"]["tham_dinh"] == {"dat": True, "doc": ["Kết luận: xong"], "thieu": []} and len(g.luot) == 2


@pytest.mark.parametrize("phieu", [None, {}, {"dat": True}, lambda: 1 / 0])
def test_khong_doc_duoc_phieu_thi_noi_khong_doc_duoc(tmp_path, phieu):
    g = _giao_co_phieu(tmp_path, phieu)
    v = _doi(g, g.giao("a", "mau", PHIEU))
    assert not v["ket"]["tham_dinh"]["dat"] and "chưa đọc được phiếu" in v["ket"]["tham_dinh"]["thieu"][0] and len(g.luot) == 1


def test_con_viec_thi_lam_het_viec_truoc_roi_moi_doi_phieu(tmp_path):
    g = _giao_co_phieu(tmp_path, THIEU, con=(["a", "b"], ["b"], []))
    v = _doi(g, g.giao("a", "mau", PHIEU), 40)
    chu = [s["chu"] for s in v["su_kien"] if "máy" in s.get("chu", "") and s["loai"] == "noi"]
    assert ["máy tự giao tiếp" in c for c in chu if "tự giao tiếp" in c or "trả về" in c] == [True, True, False] and len(g.luot) == 4
    assert "không còn việc" in v["ket"]["da_do_lai"] and not v["ket"]["tham_dinh"]["dat"]


def test_hong_thi_khong_noi_gi_ve_tham_dinh(tmp_path):
    g = _giao_co_phieu(tmp_path, THIEU)
    assert "tham_dinh" not in _doi(g, g.giao("a", "mau", "GIA-HONG"))["ket"] and len(g.luot) == 1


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


def test_bac_si_vua_lam_xong_thi_do_som(canh, monkeypatch):
    monkeypatch.setattr(G.time, "time", lambda: T0)
    canh.do("mau", canh.can_do("mau", T0))
    canh.lan_do["mau"] = T0
    assert not canh.da_doi("mau")
    so = canh.so_do()
    monkeypatch.setattr(canh, "so_do", lambda: {**so, "chưa nhìn": {"dau": "x"}})
    assert not canh.da_doi("chưa nhìn"), "chưa nhìn hồ sơ lần nào thì chưa được bảo là đã đổi"
    monkeypatch.undo()
    monkeypatch.setattr(G.time, "time", lambda: T0)
    (canh.hs / "a.md").write_text("22", encoding="utf-8")
    assert canh.can_do("mau", T0 + 70) is None and canh.da_doi("mau"), "hồ sơ đổi thì gói cũ hết đúng, dù chưa đo lại"
    assert canh.can_do("mau", T0 + 120) is None, "bình thường phải cách lần trước mười phút"
    canh.theo_sat("mau")
    assert canh.can_do("mau", T0 + 120), "bác sĩ vừa xác thực hay trả lời: yên là đo ngay"
    canh.lan_do["mau"] = T0 + 3700
    assert canh.can_do("mau", T0 + 3770) is None, "hết một giờ thì về nhịp thường"


def test_dau_bo_qua_tep_an_va_thay_xoa_tep(tmp_path):
    (tmp_path / "a").write_text("1", encoding="utf-8")
    d = G.dau_ho_so(tmp_path)
    (tmp_path / ".DS_Store").write_text("x", encoding="utf-8")
    (tmp_path / "~$mo.docx").write_text("x", encoding="utf-8")
    assert G.dau_ho_so(tmp_path) == d
    os.remove(tmp_path / "a")
    assert G.dau_ho_so(tmp_path) != d
