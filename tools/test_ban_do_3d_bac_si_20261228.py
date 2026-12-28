#!/usr/bin/env python3
"""Hồi quy 28/12/2026 — `tools/ban_do_3d_bac_si.py` (bác sĩ: «Các tác vụ được thực hiện một cách đầy đủ trên bàn đồ 3D»).

Hai điều phải giữ cùng lúc: bác sĩ làm trọn việc của mình trên bản đồ, và bản đồ không thành chỗ để agent đóng vai bác sĩ. Agent trên máy
này gọi được máy chủ bản đồ, nên câu trả lời chỉ được ghi khi có người bấm hộp xác nhận của máy; còn xác thực thì máy chủ chỉ khởi động công cụ,
lời DONG-Y do chính công cụ ấy hỏi bằng hộp của máy, trang và máy chủ không có đường nào chuyển lời ấy.
Dữ liệu tự đặt, không đọc sổ hay hồ sơ thật; không mở hộp, không mở cửa sổ nào khi chạy kiểm."""
from __future__ import annotations

import base64
import http.client
import http.server
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import unicodedata
from pathlib import Path, PureWindowsPath

import pytest

_sp = importlib.util.spec_from_file_location("_t_ban_do_3d_bac_si", Path(__file__).resolve().parent / "ban_do_3d_nghien_cuu.py")
B = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(B)
BS, PB, QDC = B.BS, B.PB, B.QDC
S = "de-tai-mau"


@pytest.fixture(autouse=True)
def _khong_dung_may_that(monkeypatch):
    """Bài kiểm nào lỡ gọi tới hộp xác nhận hay ứng dụng của máy thì hỏng ngay, không hiện gì lên màn hình bác sĩ."""
    that, mo = subprocess.run, subprocess.Popen

    def chay(lenh, *a, **k):
        if Path(lenh[0]).name in ("osascript", "open", "xdg-open", "powershell"):
            pytest.fail(f"gọi máy thật: {lenh}")
        return that(lenh, *a, **k)

    class Mo(mo):
        def __init__(self, lenh, *a, **k):
            if any(Path(str(x)) == Path(__file__).resolve().parent / "ky_mot_lan.py" for x in lenh):
                pytest.fail("gọi công cụ xác thực thật")
            super().__init__(lenh, *a, **k)
    monkeypatch.setattr(BS.subprocess, "run", chay)
    monkeypatch.setattr(BS.subprocess, "Popen", Mo)
    monkeypatch.delenv("CLAUDECODE", raising=False)  # bài nào thử việc từ chối phiên Claude thì tự đặt lại


@pytest.fixture()
def goc(tmp_path):
    hs = tmp_path / "medical-ebm-automation" / "exports" / S
    hs.mkdir(parents=True)
    (tmp_path / "audit").mkdir()
    (hs / "study_meta.json").write_text('{"title": "Đề tài mẫu"}', encoding="utf-8")
    (hs / f"G1_A2_PROTOCOL_DESIGN_{S}.md").write_text("# Thiết kế\n\nNội dung", encoding="utf-8")
    (hs / f"G1_A2_PROTOCOL_DESIGN_{S}.docx").write_bytes(b"PK")
    (tmp_path / "audit" / "GOI-A.md").write_text("gói A", encoding="utf-8")
    (tmp_path / "audit" / "GOI-B.md").write_text("gói B", encoding="utf-8")
    return tmp_path


def _so(goc, *muc):
    ds = [{"ma": "XN-1", "de_tai": S, "cau_hoi": "Đo bằng máy nào?", "tham_quyen": "TQ-01", "goi": "audit/GOI-A.md", "khuyen_nghi": "ĐỀ XUẤT: A: máy",
           "lenh_ghi": "ghi cách đo", "lua_chon": ["A: máy", "B: hoãn", "C: không"], **({} if m.get("de_tai") == QDC.HE_THONG else {"truoc_cong": "G1"}), **m}
          for m in muc]
    (goc / "state").mkdir(exist_ok=True)
    (goc / "state" / QDC.TEN_SO).write_text(json.dumps({"schema": "ebm.quyet_dinh_cho/1", "muc": ds}, ensure_ascii=False), encoding="utf-8")


def _muc(goc, ma="XN-1"):
    return next(m for m in QDC.doc(goc / "state" / QDC.TEN_SO)[0] if m["ma"] == ma)


def _tl(goc, loi="A: máy", ma="XN-1", goi="audit/GOI-A.md"):
    return {"ma": ma, "loi": loi, "bam": QDC.bam_goi(goi, goc)}


# ── Đọc và mở hồ sơ ──
@pytest.mark.parametrize("duong,study", [
    (f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.md [84b5dfcbccef41cd]", ""), (f"G1_A2_PROTOCOL_DESIGN_{S}.md", S), ("audit/GOI-A.md", ""),
])
def test_doc_duoc_dung_ho_so_goi_neu(goc, duong, study):
    assert BS.doc_tep(goc, duong, study)["noi_dung"]


def test_doc_kem_ten_tieng_viet_va_ban_word(goc):
    d = BS.doc_tep(goc, f"G1_A2_PROTOCOL_DESIGN_{S}.md", S)
    assert d["ten"] == "Thiết kế, đề cương lõi" and d["word"] == f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.docx"
    assert BS.doc_tep(goc, "audit/GOI-A.md")["word"] == ""


def test_lien_ket_trong_ho_so_chi_ke_thu_bam_vao_la_mo_duoc(goc):
    """29/12/2026: gói quyết định dẫn tới bản đặt cạnh câu cũ, câu mới, mà trên bản đồ chỗ ấy chỉ là chữ, muốn đọc phải rời bản đồ đi tìm tệp."""
    for t in ("state/x.md", "audit/chay.command", "audit/bang.html"):
        (goc / t).parent.mkdir(exist_ok=True)
        (goc / t).write_text("x", encoding="utf-8")
    (goc / "audit" / "GOI C.md").write_text("gói C", encoding="utf-8")
    ho_so = f"../medical-ebm-automation/exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}"
    mo_duoc = {"GOI-B.md": "audit/GOI-B.md", "./GOI-B.md#muc-2": "audit/GOI-B.md", "GOI%20C.md": "audit/GOI C.md",
               f"{ho_so}.md": f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.md", f"{ho_so}.docx": f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.docx"}
    khong = ["khong-co.md", "../state/x.md", "chay.command", "bang.html", "../../ngoai.md", "/etc/hosts.md", "#muc", "https://a.vn/x.md", "../audit"]
    trong_huyen = {"audit/GOI-B.md": "audit/GOI-B.md", f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.md": f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.md"}
    (goc / "audit" / "GOI-A.md").write_text("".join(f"[chữ]({d}) " for d in [*mo_duoc, *khong]) + "".join(
        f"`{d}` " for d in [*trong_huyen, "python3 a.py audit/GOI-B.md", "audit/*.md", "state/x.md", "eGFR"]), encoding="utf-8")
    assert BS.doc_tep(goc, "audit/GOI-A.md")["lien"] == {**mo_duoc, **trong_huyen}
    tu_ho_so = goc / "medical-ebm-automation" / "exports" / S / f"G1_A2_PROTOCOL_DESIGN_{S}.md"
    tu_ho_so.write_text("[gói](../../../audit/GOI-B.md)", encoding="utf-8")
    assert BS.doc_tep(goc, tu_ho_so.name, S)["lien"] == {"../../../audit/GOI-B.md": "audit/GOI-B.md"}, "liên kết tính từ thư mục chứa hồ sơ"


def test_hinh_trong_ho_so_di_kem_ho_so(goc, monkeypatch):
    """29/12/2026: đề cương nộp Hội đồng có năm hình, trên bản đồ không hiện hình nào. Hình cũng chỉ lấy từ hồ sơ, như mọi tệp khác."""
    hs = goc / "medical-ebm-automation" / "exports" / S
    for t, b in ((hs / "bieu-bang/h1.png", b"PNG-1"), (hs / "bieu-bang/h2.jpg", b"JPG-2"), (goc / "audit/h3.png", b"PNG-3"), (goc / "state/la.png", b"PNG-4")):
        t.parent.mkdir(exist_ok=True)
        t.write_bytes(b)
    tep = hs / f"G1_A2_PROTOCOL_DESIGN_{S}.md"
    tep.write_text("![a](bieu-bang/h1.png) ![b](bieu-bang/h2.jpg) [c](../../../audit/h3.png) ![d](../../../state/la.png) ![e](mat.png)", encoding="utf-8")
    h1, h2 = (f"data:image/{k};base64,{base64.b64encode(b).decode()}" for k, b in (("png", b"PNG-1"), ("jpeg", b"JPG-2")))
    assert BS.doc_tep(goc, tep.name, S)["anh"] == {"bieu-bang/h1.png": h1, "bieu-bang/h2.jpg": h2}
    monkeypatch.setattr(BS, "TRAN_ANH", 9)
    d = BS.doc_tep(goc, tep.name, S)
    assert d["anh"] == {"bieu-bang/h1.png": h1} and "bieu-bang/h2.jpg" in d["lien"], "quá trần của một hồ sơ thì hình sau còn nút mở bằng ứng dụng của máy"


def test_duong_dan_hien_luon_dung_gach_xuoi():
    """28/12/2026, mục Windows của CI: đường dẫn ra «exports\\a.md», lệch với gói xác thực và sổ câu hỏi luôn ghi «exports/a.md»."""
    class Win(PureWindowsPath):
        def resolve(self):
            return self
    goc = Win("C:/kho")
    assert [BS.duong_hien(goc, Win(x)) for x in ("C:/kho/medical-ebm-automation/exports/x/a.md", "C:/kho/audit/b.md", "D:/la/c.md")] == [
        "exports/x/a.md", "audit/b.md", "c.md"]


@pytest.mark.parametrize("duong", [
    None, "", "  ", 5, ["a.md"], "/etc/hosts.md", "../GOI-A.md", "audit/../state/x.md", ".git/config.md", "audit/.an.md", "state/x.md", "CLAUDE.md",
    f"exports/{S}/study_meta.json", "audit/chay.command", "audit/chay.sh", "audit/khong-co.md", "audit", "audit/ngoai.md",
    "<gốc>/audit/GOI-A.md", "audit/../audit/GOI-A.md", "config/a.md", "medical-ebm-automation/config/a.md", "audit/doi-ten.md",
])
def test_khong_mo_duoc_gi_ngoai_ho_so(goc, tmp_path_factory, duong):
    """Trang gửi đường dẫn nào lên cũng không đọc được sổ, tệp máy, tệp chạy hay tệp nằm ngoài kho qua liên kết."""
    for t in ("state/x.md", "CLAUDE.md", "audit/chay.command", "audit/chay.sh", "audit/.an.md", "medical-ebm-automation/config/a.md"):
        (goc / t).parent.mkdir(exist_ok=True)
        (goc / t).write_text("x", encoding="utf-8")
    ngoai = tmp_path_factory.mktemp("ngoai") / "bi-mat.md"
    ngoai.write_text("x", encoding="utf-8")
    try:
        (goc / "audit" / "ngoai.md").symlink_to(ngoai)
        (goc / "audit" / "doi-ten.md").symlink_to(goc / "audit" / "chay.command")  # tên là tài liệu, bấm vào lại chạy lệnh
    except OSError:
        pass  # Windows không cho tạo liên kết: bài «không có tệp» vẫn đúng
    with pytest.raises(ValueError):
        BS.tep_ho_so(goc, duong.replace("<gốc>", str(goc)) if isinstance(duong, str) else duong, S)


def test_loi_mo_tep_noi_dung_ly_do(goc):
    """Tệp có đó mà không được mở thì không được bảo là «không thấy»: bác sĩ sẽ đi tìm một tệp không mất."""
    (goc / "audit" / "chay.command").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="không mở được từ bản đồ"):
        BS.tep_ho_so(goc, "audit/chay.command")
    with pytest.raises(ValueError, match="Không thấy tệp"):
        BS.tep_ho_so(goc, "audit/khong-co.md")


def test_goi_can_cu_ngoai_audit_chi_doc_duoc_khi_cau_con_cho(goc):
    (goc / "state" / "bao-tri").mkdir(parents=True)
    (goc / "state" / "bao-tri" / "goi.md").write_text("căn cứ", encoding="utf-8")
    _so(goc, {"goi": "state/bao-tri/goi.md"})
    assert BS.doc_tep(goc, "state/bao-tri/goi.md")["noi_dung"] == "căn cứ"
    _so(goc, {"goi": "state/bao-tri/goi.md", "trang_thai": "da_quyet", "quyet": {"loi": "A"}})
    with pytest.raises(ValueError):
        BS.tep_ho_so(goc, "state/bao-tri/goi.md")


def test_tep_word_mo_bang_may_khong_doc_tren_trang(goc, monkeypatch):
    with pytest.raises(ValueError, match="ứng dụng của máy"):
        BS.doc_tep(goc, f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.docx")
    monkeypatch.setattr(BS, "TRAN_DOC", 3)
    with pytest.raises(ValueError):
        BS.doc_tep(goc, "audit/GOI-A.md")


def test_tai_lieu_cong_moi_thu_mot_dong_va_bo_ban_luu(goc):
    hs = goc / "medical-ebm-automation" / "exports" / S
    for t in (f"G2_A3_ETHICS_PACKAGE_{S}.docx", f"DE_CUONG_NOP_HOI_DONG_{S}.md", f"G1_A2_PROTOCOL_DESIGN_{S}.ban-luu.md", f"G2_A3_ETHICS_PACKAGE_{S}.md.bak"):
        (hs / t).write_text("x", encoding="utf-8")
    ra = BS.tai_lieu_cong(goc, S, "G1", ["G1_A2_PROTOCOL_DESIGN_<mã>.md hoặc G1_KINH_TE_Y_TE_<mã>.md", "so_lieu.json"])
    assert [(x["ten"], bool(x["doc"]), bool(x["mo"])) for x in ra] == [("Thiết kế, đề cương lõi", True, True)]
    g2 = BS.tai_lieu_cong(goc, S, "G2", ["G2_A3_ETHICS_PACKAGE_<mã>.md"])
    assert [(x["ten"], x["doc"], bool(x["mo"])) for x in g2] == [
        ("Hồ sơ đạo đức", "", True), ("Đề cương nộp Hội đồng", f"exports/{S}/DE_CUONG_NOP_HOI_DONG_{S}.md", False)]
    for x in ra + g2:  # đường dẫn máy chủ đưa ra thì chính máy chủ phải nhận lại được
        assert all(BS.tep_ho_so(goc, d, S) for d in (x["doc"], x["mo"]) if d)


# ── Xác thực: cửa sổ của nút là đường dự phòng ──
@pytest.mark.skipif(os.name == "nt", reason="Windows mở thẳng tệp .bat")
def test_mo_cua_so_xac_thuc_dung_de_tai_va_tu_don_tep_tam(goc, monkeypatch):
    ra = goc / "ra.txt"
    nut = goc / f"{BS.NUT}.command"
    nut.write_text(f'#!/bin/bash\nprintf "%s|" "$@" > "{ra}"\n', encoding="utf-8")
    mo = []

    def nhu_finder(p):
        assert p.suffix == ".command" and os.access(p, os.X_OK) and not ra.exists()
        mo.append(p)
        subprocess.run(["/bin/bash", str(p)], check=True, timeout=30)
    monkeypatch.setattr(BS.sys, "platform", "darwin")
    monkeypatch.setattr(BS, "mo_bang_may", nhu_finder)
    BS.mo_xac_thuc(goc, S)
    assert ra.read_text(encoding="utf-8") == f"--study|{S}|" and not mo[0].parent.exists()


@pytest.mark.skipif(os.name == "nt", reason="Windows mở thẳng tệp .bat")
def test_goi_mo_cua_so_ma_khong_thay_no_chay_thi_noi_chua_mo_duoc(goc, monkeypatch):
    """28/12/2026: trang báo «đã mở cửa sổ» ngay khi vừa gọi, nên lúc cửa sổ không hiện bác sĩ vẫn ngồi đợi."""
    (goc / f"{BS.NUT}.command").write_text("", encoding="utf-8")
    monkeypatch.setattr(BS.sys, "platform", "darwin")
    monkeypatch.setattr(BS, "CHO_CUA_SO", 0.3)
    mo = []
    monkeypatch.setattr(BS, "mo_bang_may", mo.append)
    with pytest.raises(ValueError, match="chưa thấy nó chạy"):
        BS.mo_xac_thuc(goc, S)
    shutil.rmtree(mo[0].parent)


@pytest.mark.parametrize("study", ["", "--ky", "a b", "x;rm", "$(id)", "../x", "a\nb", "é"])
def test_ma_de_tai_la_khong_vao_duoc_dong_lenh(goc, monkeypatch, study):
    (goc / f"{BS.NUT}.command").write_text("", encoding="utf-8")
    (goc / f"{BS.NUT}.bat").write_text("", encoding="utf-8")
    monkeypatch.setattr(BS, "mo_bang_may", lambda p: pytest.fail("đã mở"))
    with pytest.raises(ValueError, match="không hợp lệ"):
        BS.mo_xac_thuc(goc, study)


def test_khong_co_nut_thi_noi_ro(goc):
    with pytest.raises(ValueError, match="Không thấy nút"):
        BS.mo_xac_thuc(goc, S)


def test_ban_do_khong_co_duong_nao_ky_thay():
    """Mã máy chủ và phần việc của bác sĩ chỉ gọi nút ở chế độ xem, mở cửa sổ của nút, hoặc khởi động công cụ TỰ HỎI bác sĩ; không dòng nào chạy
    lệnh ký, không dòng nào mang sẵn lời đồng ý."""
    for t in ("ban_do_3d_bac_si.py", "ban_do_3d_nghien_cuu.py"):
        ma = (Path(__file__).resolve().parent / t).read_text(encoding="utf-8")
        dong = [x for x in ma.splitlines() if not x.lstrip().startswith("#")]
        assert not [x for x in dong if re.search(r"""["']--ky["']|approve_gate|xac_nhan_lai_cong|["']DONG-Y["']""", x)], t


# ── Xác thực ngay trên bản đồ ──
# Công cụ giả: in các bước như công cụ thật, dừng ở «hộp» tới khi bài kiểm cho đi tiếp, và chép lại đúng gói nó được đưa.
CONG_CU_GIA = r'''
import json, sys, time
from pathlib import Path
day = Path(__file__).parent
i = sys.argv.index("--ky-tren-ban-do")
(day / "nhan.json").write_text(json.dumps({"lenh": sys.argv[1:i], "goi": json.loads(Path(sys.argv[i + 1]).read_text(encoding="utf-8")), "stdin": sys.stdin.read()}), encoding="utf-8")
def bao(b, **k): print("\n@@" + json.dumps({"b": b, **k}, ensure_ascii=False), flush=True)
bao("hoi"); bao("hop", chu="Đồng ý thì gõ")
for _ in range(600):
    if (day / "di-tiep").exists(): break
    time.sleep(.05)
bao("hop_xong"); bao("kiem"); bao("ghi", i=1, n=2, ten="Xác nhận G1"); print("đang ghi G1")
if (day / "hong").exists():
    print("✗ TỪ CHỐI: thiếu mục"); bao("tu_choi", i=1, n=2, ten="Xác nhận G1"); sys.exit(1)
bao("ghi", i=2, n=2, ten="Khoá sổ"); time.sleep(.3); (day / "da-ghi").write_text("x"); bao("xong", n=2)
'''
GOI = {"dau": "d1", "nhap_g2": False, "viec": [{"ma": "G1", "ten": "Xác nhận G1", "noi_dung": ["a"], "doc": [{"tep": "x.md [ab]", "ten": "Thiết kế"}]},
                                               {"ma": "khoa", "ten": "Khoá sổ", "noi_dung": [], "doc": []}]}


@pytest.fixture()
def cong_cu(tmp_path_factory):
    d = tmp_path_factory.mktemp("cong-cu")
    (d / "ky.py").write_text(CONG_CU_GIA, encoding="utf-8")
    return d / "ky.py"


def _doi_xong(xem, dk=lambda v: v["xong"], cho=20):
    v = None
    for _ in range(cho * 20):
        v = xem()
        if v and dk(v):
            return v
        time.sleep(0.05)
    pytest.fail(f"đợi quá lâu: {v}")


def _co_goi(may, goi=GOI, dau=None):
    """Số đo đang hiện có gói chờ xác thực, đo trên đúng hồ sơ lúc này."""
    goc = may.goc_thu
    (goc / "state").mkdir(exist_ok=True)
    (goc / "state" / B.TEN_SO_DO).write_text(json.dumps({S: {"ban": B.BAN_SO_DO, "do_luc": "2026-12-28T10:00+07:00", "dau": dau or may.canh.dau(S), "khau_dang_mo": "G1",
                                                          "goi": goi, "cong": {"G1": {"trang_thai": "cho_nguoi"}}}}), encoding="utf-8")


def test_xac_thuc_tren_ban_do_dua_dung_goi_va_thuat_tung_buoc(may, cong_cu, monkeypatch):
    monkeypatch.setattr(BS, "co_hop_go", lambda: True)
    monkeypatch.setattr(BS, "mo_xac_thuc", lambda *_: pytest.fail("mở cửa sổ khi máy có hộp"))
    may.xac_thuc.cong_cu = cong_cu
    _co_goi(may)
    ma = _ma(may)
    assert '"hop":true' in _goi(may, "GET", "/")[1].replace(" ", "")
    st, ra, _ = _goi(may, "POST", "/xac-thuc", {"study": S, "dau": "d1", "loi": "DONG-Y", "dong_y": True}, **ma)
    assert st == 200 and set(ra) == {"id"}
    xem = lambda: _goi(may, "GET", f"/xac-thuc/{ra['id']}", **ma)[1]  # noqa: E731
    v = _doi_xong(xem, lambda v: len(v["buoc"]) == 2)
    assert [b["b"] for b in v["buoc"]] == ["hoi", "hop"] and not v["xong"] and v["study"] == S
    assert _goi(may, "GET", "/trang-thai", **ma)[1]["xac_thuc"] == {"id": ra["id"], "study": S, "xong": False}, "trang tải lại vẫn thấy lần đang chạy"
    assert _goi(may, "POST", "/xac-thuc", {"study": S, "dau": "d1"}, **ma)[1] == ra, "bấm lần nữa không hiện hộp thứ hai"
    st, tu_choi, _ = _goi(may, "POST", "/giao", {"agent": B.DIEU_PHOI_TONG, "cong": "", "study": S, "loi": "làm tiếp"}, **ma)
    assert st == 400 and "đang ghi lời xác thực" in tu_choi["loi"] and may.canh.can_do(S, time.time() + 1e6) is None, "đang ghi thì không đo, không giao"
    nhan = json.loads((cong_cu.parent / "nhan.json").read_text(encoding="utf-8"))
    assert nhan["lenh"] == ["--study", S, "--yk", str(may.goc_thu / "medical-ebm-automation")], "ghi đúng cây hồ sơ mà bản đồ đang hiện"
    assert nhan["stdin"] == "" and "DONG-Y" not in json.dumps(nhan), "trang gửi gì thêm cũng không tới được công cụ"
    assert [(x["ma"], x["ten"], x["noi_dung"], x["doc"]) for x in nhan["goi"]["viec"]] == [("G1", "Xác nhận G1", ["a"], ["x.md [ab]"]), ("khoa", "Khoá sổ", [], [])]
    assert nhan["goi"]["ten"] == "Đề tài mẫu"
    (cong_cu.parent / "di-tiep").touch()
    v = _doi_xong(xem)
    assert [b["b"] for b in v["buoc"]] == ["hoi", "hop", "hop_xong", "kiem", "ghi", "ghi", "xong"] and v["ma"] == 0 and v["loi"] == "đang ghi G1"
    assert _doi_xong(lambda: S in may.canh.sat and {"xong": True}) and may.canh.can_do(S, time.time() + 1), "ghi xong thì đo lại ngay"
    assert not may.xac_thuc._lan[ra["id"]]["thu_muc"].exists(), "không để lại tệp tạm"


def test_cong_cu_tu_choi_thi_trang_co_du_ly_do(may, cong_cu, monkeypatch):
    monkeypatch.setattr(BS, "co_hop_go", lambda: True)
    may.xac_thuc.cong_cu = cong_cu
    for t in ("di-tiep", "hong"):
        (cong_cu.parent / t).touch()
    _co_goi(may)
    ma = _ma(may)
    i = _goi(may, "POST", "/xac-thuc", {"study": S, "dau": "d1"}, **ma)[1]["id"]
    v = _doi_xong(lambda: _goi(may, "GET", f"/xac-thuc/{i}", **ma)[1])
    assert v["ma"] == 1 and v["buoc"][-1]["b"] == "tu_choi" and "TỪ CHỐI: thiếu mục" in v["loi"] and "@@" not in v["loi"]
    assert isinstance(v["het"], float) and v["ly_do"] == "TỪ CHỐI: thiếu mục"
    j = _goi(may, "POST", "/xac-thuc", {"study": S, "dau": "d1"}, **ma)[1].get("id")
    assert j != i, "lần đã xong không giữ chỗ cho lần sau"


@pytest.mark.parametrize("loi,ra", [
    ("📋 Lớp chất lượng G2: ĐẠT\n✗ cũ\nhỏi\n✗ TỪ CHỐI ký G2 — chưa đủ:\n   - thiếu số\n   - thiếu ngày\n\n«Ghi» chưa được ghi.", "TỪ CHỐI ký G2 — chưa đủ:\n- thiếu số\n- thiếu ngày"),
    ("⛔ hỏng\n⇒ ĐÃ HOÀN NGUYÊN", "hỏng"), ("Traceback (most recent call last):\nValueError: x", ""), ("", "")])
def test_ly_do_rut_dung_dong_tu_choi_cuoi(loi, ra):
    """Lời đầy đủ dài cả trang mà lý do nằm ở cuối (tập dượt 28/12/2026). Không có dòng từ chối thì không đoán."""
    assert BS.ly_do_dung(loi) == ra
    assert len(BS.ly_do_dung("✗ " + "chữ " * 900)) <= 901


QD = {"nguoi_ky": "Chủ tịch Hội đồng", "hoi_dong": "Hội đồng A", "so": "12/QĐ-A", "ngay": "2026-12-01", "loai": "APPROVED", "de_cuong": "v1.1", "han": PB.KHONG_HAN,
      "icf": PB.MIEN_ICF, "tuyen": "RETROSPECTIVE_SECONDARY_DATA"}


@pytest.mark.parametrize("goi,dien,thieu", [
    ({"dau": "", "nhap_g2": True, "viec": [], "o_hoi": PB.o_g2("cross_sectional")}, QD, "so"),
    ({"dau": "d1", "nhap_g2": False, "viec": [{"ma": "chot", "ten": "Chốt", "noi_dung": [], "doc": [], "tu_hoi": True}],
      "o_hoi": PB.o_chot([("G0 · Khả thi", "Có đủ 200 người")], ["WHO ICTRP"])}, {"cau_1": "dung", "tra_1": "2026-12-20"}, "tra_1")])
def test_goi_co_phieu_chi_hien_hop_khi_phieu_da_du(may, cong_cu, monkeypatch, goi, dien, thieu):
    monkeypatch.setattr(BS, "co_hop_go", lambda: True)
    may.xac_thuc.cong_cu = cong_cu
    (cong_cu.parent / "di-tiep").touch()
    _co_goi(may, goi)
    ma, than = _ma(may), {"study": S, "dau": goi["dau"]}
    thieu_o = {k: v for k, v in dien.items() if k != thieu}
    for d, loi in ((None, "Phiếu không đọc được"), ("x", "Phiếu không đọc được"), (thieu_o, "Chưa điền ô"), ({**dien, "la": "x"}, "không còn dùng")):
        st, ra, _ = _goi(may, "POST", "/xac-thuc", {**than, **({} if d is None else {"dien": d})}, **ma)
        assert st == 400 and loi in ra["loi"] and may.xac_thuc.dang() is None, "phiếu chưa đủ thì nói ngay trên trang, không mở công cụ"
    st, ra, _ = _goi(may, "POST", "/xac-thuc", {**than, "dien": dien, "dong_y": "KY THAT"}, **ma)
    assert st == 200, ra
    _doi_xong(lambda: _goi(may, "GET", f"/xac-thuc/{ra['id']}", **ma)[1])
    nhan = json.loads((cong_cu.parent / "nhan.json").read_text(encoding="utf-8"))["goi"]
    assert nhan["dien"] == dien and nhan["o_hoi"] == json.loads(json.dumps(goi["o_hoi"])) and "KY THAT" not in json.dumps(nhan, ensure_ascii=False)


def test_so_do_cu_chua_ghi_o_thi_do_lai_chu_khong_hien_phieu_trong(may):
    for g in ({"dau": "", "nhap_g2": True, "viec": []}, {"dau": "d", "nhap_g2": False, "viec": [{"ten": "Chốt", "noi_dung": [], "doc": [], "tu_hoi": True}]}):
        _co_goi(may, g)
        assert B.doc_so_do(may.goc_thu) == {}
        _co_goi(may, {**g, "o_hoi": PB.o_g2("rct")})
        assert S in B.doc_so_do(may.goc_thu)


@pytest.mark.parametrize("than,goi", [({"dau": "khac"}, GOI), ({}, GOI), ({"dau": "d1"}, None), ({"dau": "d1"}, {**GOI, "viec": []})])
def test_goi_khac_ban_dang_doc_thi_khong_hien_hop(may, monkeypatch, than, goi):
    monkeypatch.setattr(BS, "co_hop_go", lambda: True)
    _co_goi(may, goi)
    st, ra, _ = _goi(may, "POST", "/xac-thuc", {"study": S, **than}, **_ma(may))
    assert st == 400 and "đã khác bản" in ra["loi"] and may.xac_thuc.dang() is None


def test_ho_so_vua_doi_hay_agent_dang_lam_hay_phien_claude_thi_khong_xac_thuc(may, monkeypatch):
    monkeypatch.setattr(BS, "co_hop_go", lambda: True)
    ma, than = _ma(may), {"study": S, "dau": "d1"}
    _co_goi(may, dau="cũ")
    may.canh.can_do(S, 0)
    assert "Hồ sơ vừa đổi" in _goi(may, "POST", "/xac-thuc", than, **ma)[1]["loi"]
    _co_goi(may)
    may.giao.viec["a" * 12] = {"study": S, "xong": False}
    assert "Điều phối tổng đang làm" in _goi(may, "POST", "/xac-thuc", than, **ma)[1]["loi"]
    may.giao.viec["a" * 12]["xong"] = True
    monkeypatch.setenv("CLAUDECODE", "1")
    assert "một phiên Claude mở" in _goi(may, "POST", "/xac-thuc", than, **ma)[1]["loi"] and may.xac_thuc.dang() is None


@pytest.mark.skipif(os.name == "nt", reason="Windows dùng cửa sổ của nút")
def test_ban_do_tat_giua_chung_thi_phan_dang_ghi_van_chay_tron(goc, cong_cu, monkeypatch):
    (cong_cu.parent / "di-tiep").touch()
    tam = goc / "tam"
    for ten, tuoi in (("xac-thuc-cu", 2 * 86400), ("xac-thuc-moi", 60), ("viec-khac", 9 * 86400)):
        (tam / ten).mkdir(parents=True)
        os.utime(tam / ten, (time.time() - tuoi,) * 2)
    monkeypatch.setenv("TMPDIR", str(tam))
    ma = (f"import sys\nsys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\nimport ban_do_3d_bac_si as BS\nfrom pathlib import Path\nimport os\n"
          f"BS.XacThuc(Path({str(goc)!r}), Path({str(cong_cu)!r}), sys.executable).bat_dau('x', {GOI!r}, 'Đề tài')\nos._exit(0)")
    subprocess.run([sys.executable, "-B", "-c", ma], check=True, timeout=60)
    assert _doi_xong(lambda: (cong_cu.parent / "da-ghi").exists() and {"xong": True})
    assert not (tam / "xac-thuc-cu").exists() and (tam / "xac-thuc-moi").exists() and (tam / "viec-khac").exists(), "chỉ dọn thư mục tạm cũ của chính mình"


def test_hai_de_tai_khong_xac_thuc_cung_luc(goc, cong_cu):
    x = BS.XacThuc(goc, cong_cu, sys.executable)
    i = x.bat_dau("a", GOI, "A")
    with pytest.raises(ValueError, match="đề tài khác đang được xác thực"):
        x.bat_dau("b", GOI, "B")
    (cong_cu.parent / "di-tiep").touch()
    _doi_xong(lambda: x.xem(i))
    assert x.dang() == {"id": i, "study": "a", "xong": True} and not x.dang_ghi("a") and x.xem("0" * 12) is None


def test_moi_lenh_bam_tren_trang_de_lai_mot_dong_khong_ten_de_tai(may, monkeypatch):
    """28/12/2026: bác sĩ báo «không thực hiện được lệnh» mà máy không có dấu vết nào để biết cú bấm có tới nơi không."""
    monkeypatch.setattr(BS, "co_hop_go", lambda: True)
    monkeypatch.setattr(BS, "DONG_NHAT_KY", 3)
    ma = _ma(may)
    for _ in range(3):
        _goi(may, "POST", "/xac-thuc", {"study": S, "dau": "x"}, **ma)
    _goi(may, "POST", "/mo", {"study": "la"}, **ma)
    _doi_xong(lambda: {"xong": (may.goc_thu / "state" / BS.TEN_NHAT_KY).read_text(encoding="utf-8").count("/mo") == 1})
    chu = (may.goc_thu / "state" / BS.TEN_NHAT_KY).read_text(encoding="utf-8")
    dong = [json.loads(x) for x in chu.splitlines()]
    assert [(x["viec"], x["ma"]) for x in dong] == [("/xac-thuc", 400)] * 2 + [("/mo", 400)] and all(x["loi"] for x in dong) and S not in chu


# ── Trả lời câu hỏi ──
def test_nguoi_bam_dong_y_thi_ghi_dung_nguyen_van(goc):
    _so(goc, {}, {"ma": "XN-2", "cau_hoi": "Có ngoại kiểm không?", "goi": "audit/GOI-B.md"})
    hop = []
    ra = BS.ghi_tra_loi(goc, S, [_tl(goc, "  A: máy. Ghi thêm: máy cũ  "), _tl(goc, "không rõ", "XN-2", "audit/GOI-B.md")], lambda c: hop.append(c) or True)
    assert len(hop) == 1, "một lần trả lời là một hộp"
    for chu in ("Đo bằng máy nào?\nTrả lời: A: máy. Ghi thêm: máy cũ", "Có ngoại kiểm không?\nTrả lời: không rõ", BS.DONG_Y):
        assert chu in hop[0]
    m = _muc(goc)
    assert m["trang_thai"] == "da_quyet" and m["quyet"]["loi"] == "A: máy. Ghi thêm: máy cũ" and m["quyet"]["nguon"] == BS.NGUON
    assert m["quyet"]["bam_goi"] == QDC.bam_goi("audit/GOI-A.md", goc) and _muc(goc, "XN-2")["quyet"]["loi"] == "không rõ"
    assert ra[0] == {"ma": "XN-1", "cau_hoi": "Đo bằng máy nào?", "goi": "audit/GOI-A.md", "lenh_ghi": "ghi cách đo", "loi": "A: máy. Ghi thêm: máy cũ"}


def test_khong_ai_bam_thi_khong_ghi(goc):
    _so(goc, {})
    truoc = (goc / "state" / QDC.TEN_SO).read_bytes()
    with pytest.raises(ValueError, match="Chưa ghi gì"):
        BS.ghi_tra_loi(goc, S, [_tl(goc)], lambda _c: False)
    assert (goc / "state" / QDC.TEN_SO).read_bytes() == truoc and not BS._MOT_HOP.locked()


@pytest.mark.parametrize("tl,loi", [
    (None, "Chưa có"), ([], "Chưa có"), ({}, "Chưa có"), ([{"ma": "KHAC-1", "loi": "A", "bam": ""}], "không còn chờ"), (["XN-1"], "không còn chờ"),
    ([{"ma": "XN-1", "loi": " "}], "trống"), ([{"ma": "XN-1", "loi": "x" * (BS.TRAN_LOI + 1)}], "quá dài"), ([{"ma": "XN-1", "loi": 5}], "trống"),
    ([{"ma": "XN-1", "loi": "A"}], "vừa đổi"), ([{"ma": "XN-1", "loi": "A", "bam": "0" * 64}], "vừa đổi"), ([{"ma": "HT-1", "loi": "A"}], "không còn chờ"),
])
def test_cau_tra_loi_sai_khuon_thi_khong_hien_hop(goc, tl, loi):
    _so(goc, {}, {"ma": "XN-3", "trang_thai": "da_quyet", "quyet": {"loi": "A"}}, {"ma": "HT-1", "de_tai": QDC.HE_THONG})
    with pytest.raises(ValueError, match=loi):
        BS.ghi_tra_loi(goc, S, tl, lambda _c: pytest.fail("không được hỏi"))


def test_mot_cau_hai_loi_thi_tu_choi_ca_hai(goc):
    _so(goc, {})
    with pytest.raises(ValueError, match="không còn chờ"):
        BS.ghi_tra_loi(goc, S, [_tl(goc, "A: máy"), _tl(goc, "B: hoãn")], lambda _c: pytest.fail("không được hỏi"))
    assert _muc(goc).get("trang_thai", "cho") == "cho"


def test_goi_doi_trong_luc_doc_thi_phai_doc_lai(goc):
    _so(goc, {})
    cu = _tl(goc)
    (goc / "audit" / "GOI-A.md").write_text("gói A, bản khác", encoding="utf-8")
    with pytest.raises(ValueError, match="vừa đổi"):
        BS.ghi_tra_loi(goc, S, [cu], lambda _c: True)
    assert _muc(goc).get("trang_thai", "cho") == "cho"


def test_hop_qua_dai_hay_dang_co_hop_khac_thi_tu_choi(goc):
    _so(goc, {}, {"ma": "XN-2", "goi": "audit/GOI-B.md"})
    dai = [_tl(goc, "x" * 900), _tl(goc, "y" * 900, "XN-2", "audit/GOI-B.md")]
    with pytest.raises(ValueError, match="quá một hộp"):
        BS.ghi_tra_loi(goc, S, dai, lambda _c: True)
    with BS._MOT_HOP, pytest.raises(ValueError, match="Đang có một hộp"):
        BS.ghi_tra_loi(goc, S, [_tl(goc)], lambda _c: True)


def test_cau_cua_he_thong_tra_loi_duoc_khong_can_de_tai(goc):
    _so(goc, {"ma": "HT-1", "de_tai": QDC.HE_THONG})
    assert BS.ghi_tra_loi(goc, "", [_tl(goc, "B: hoãn", "HT-1")], lambda _c: True)[0]["loi"] == "B: hoãn"


def test_so_hong_thi_noi_hong_khong_ghi_de(goc):
    _so(goc, {})
    (goc / "state" / QDC.TEN_SO).write_text("{", encoding="utf-8")
    with pytest.raises(ValueError, match="không đọc được"):
        BS.ghi_tra_loi(goc, S, [{"ma": "XN-1", "loi": "A"}], lambda _c: True)
    assert (goc / "state" / QDC.TEN_SO).read_text(encoding="utf-8") == "{"


def _kq(ma=0, ra=""):
    return subprocess.CompletedProcess([], ma, ra, "")


@pytest.mark.parametrize("kq,mong", [
    (_kq(0, f"button returned:{BS.DONG_Y}, gave up:false\n"), True), (_kq(0, unicodedata.normalize("NFD", f"button returned:{BS.DONG_Y}, gave up:false\n")), True),
    (_kq(1, ""), False), (_kq(0, "button returned:, gave up:true\n"), False), (_kq(0, f"button returned:{BS.DONG_Y}, gave up:true\n"), False),
    (_kq(0, f"button returned:{BS.KHONG}, gave up:false\n"), False), (_kq(0, ""), False), (_kq(1, f"button returned:{BS.DONG_Y}, gave up:false\n"), False),
    (OSError("không có"), False), (subprocess.TimeoutExpired("x", 1), False),
])
def test_hop_may_mac_chi_nhan_dung_nut_dong_y(monkeypatch, kq, mong):
    goi = []

    def chay(lenh, **k):
        goi.append(lenh)
        if isinstance(kq, Exception):
            raise kq
        return kq
    monkeypatch.setattr(BS.sys, "platform", "darwin")
    monkeypatch.setattr(BS.subprocess, "run", chay)
    assert BS.hoi_nguoi('Ghi "lời" này? \\ & do shell script', 9) is mong
    lenh, = goi
    assert lenh[-5:] == ['Ghi "lời" này? \\ & do shell script', "Bản đồ hệ nghiên cứu", BS.KHONG, BS.DONG_Y, "9"], "lời bác sĩ đi bằng tham số, không ghép vào mã"
    ma = " ".join(lenh[:-5])
    assert "default button 1 cancel button 1" in ma and "giving up after" in ma, "Enter hay bỏ đi là không ghi"


def test_may_khong_co_hop_xac_nhan_thi_khong_ghi(monkeypatch):
    monkeypatch.setattr(BS.sys, "platform", "linux")
    if os.name != "nt":
        assert BS.hoi_nguoi("x") is False


# ── Địa chỉ cố định ──
class _Khac(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"trang khac")

    def log_message(self, *_a):
        pass


def _phuc_vu(m):
    threading.Thread(target=m.serve_forever, daemon=True).start()
    return m


def _tat(m):
    m.shutdown()
    m.server_close()


@pytest.fixture()
def may(goc, monkeypatch):
    monkeypatch.setattr(B, "doc_cau_truc", lambda _yk: {"agent": [], "cong": [{"id": "G1", "dieu_phoi": "dieu-phoi-g1", "nhiem_vu": [
        {"ma": "G1-T1", "dau_ra": ["G1_A2_PROTOCOL_DESIGN_<mã>.md"]}]}]})
    m = _phuc_vu(B.tao_may_chu(goc))
    m.goc_thu = goc
    yield m
    _tat(m)


def test_mo_lan_hai_dung_lai_trang_dang_chay(may):
    cong = may.server_address[1]
    assert BS.mo_may_chu(lambda _c: pytest.fail("mở trùng"), cong, B.DAU_HIEU) == (None, f"http://127.0.0.1:{cong}/")


def test_cong_mang_bi_chuong_trinh_khac_giu_thi_van_mo_duoc(goc, monkeypatch):
    monkeypatch.setattr(B, "doc_cau_truc", lambda _yk: {"agent": [], "cong": []})
    khac = _phuc_vu(http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Khac))
    try:
        m, dia_chi = BS.mo_may_chu(lambda c: B.tao_may_chu(goc, c), khac.server_address[1], B.DAU_HIEU)
        assert m.server_address[1] != khac.server_address[1] and dia_chi == f"http://127.0.0.1:{m.server_address[1]}/"
        m.server_close()
        trong = m.server_address[1]
        m2, dc2 = BS.mo_may_chu(lambda c: B.tao_may_chu(goc, c), trong, B.DAU_HIEU)
        assert dc2 == f"http://127.0.0.1:{trong}/", "cổng trống thì giữ đúng địa chỉ quen"
        m2.server_close()
    finally:
        _tat(khac)


def test_hai_ban_do_moi_ban_mot_dia_chi_co_dinh_va_dung_dau_hieu():
    import ban_do_3d_chung_cu as C
    assert BS.CONG_MANG == 8977 and C.CONG_MANG == 8978, "đổi số này là mọi tab bác sĩ đã ghim đều hỏng"
    assert B.DAU_HIEU in B.MAU.read_text(encoding="utf-8")[:4000] and C.DAU_HIEU in C.MAU.read_text(encoding="utf-8")[:4000] and C.DAU_HIEU != B.DAU_HIEU


# ── Máy chủ ──
def _goi(m, kieu, duong, than=None, **dau):
    cong = m.server_address[1]
    k = http.client.HTTPConnection("127.0.0.1", cong, timeout=20)
    k.request(kieu, duong, body=json.dumps(than) if than is not None else None, headers={"Host": f"127.0.0.1:{cong}", **dau})
    r = k.getresponse()
    chu = r.read().decode("utf-8")
    return r.status, json.loads(chu) if chu.startswith("{") else chu, r


def _ma(m):
    return {"X-Ma-Phien": re.search(r'"may":\{"ma":"([^"]+)"', _goi(m, "GET", "/")[1]).group(1)}


def test_go_localhost_thi_ve_dung_dia_chi_va_khong_lo_gi(may):
    cong = may.server_address[1]
    st, chu, r = _goi(may, "GET", "/", Host=f"localhost:{cong}")
    assert (st, chu, r.getheader("Location")) == (302, "", f"http://127.0.0.1:{cong}/")
    assert _goi(may, "GET", "/trang-thai", Host=f"localhost:{cong}")[0] == 403 and _goi(may, "GET", "/", Host="trang-la.example")[0] == 403


def test_khong_co_ma_phien_thi_khong_doc_khong_mo_khong_ghi(may, monkeypatch):
    for ten in ("mo_xac_thuc", "ghi_tra_loi", "mo_bang_may", "doc_tep"):
        monkeypatch.setattr(BS, ten, lambda *a, **k: pytest.fail("đã chạy"))
    for d in ("/doc?tep=audit/GOI-A.md", f"/tai-lieu?study={S}&cong=G1", f"/lich-su?study={S}"):
        assert _goi(may, "GET", d)[0] == 404
    may.xac_thuc.bat_dau = lambda *_a: pytest.fail("đã chạy")
    for d in ("/xac-thuc", "/tra-loi", "/mo"):
        assert _goi(may, "POST", d, {"study": S})[0] == 403
    assert _goi(may, "GET", "/xac-thuc/" + "a" * 12)[0] == 404


def test_doc_ho_so_va_tai_lieu_cong_qua_trang(may):
    ma = _ma(may)
    assert _goi(may, "GET", f"/doc?tep=audit/GOI-A.md&study={S}", **ma)[1]["noi_dung"] == "gói A"
    assert _goi(may, "GET", f"/tai-lieu?study={S}&cong=G1", **ma)[1]["tai_lieu"][0]["ten"] == "Thiết kế, đề cương lõi"
    for d in ("/doc?tep=state/x.md", "/doc?tep=audit/GOI-A.md&study=la", f"/tai-lieu?study={S}&cong=G9", "/tai-lieu?study=&cong=G1", "/lich-su?study=la"):
        assert _goi(may, "GET", d, **ma)[0] == 400, d


@pytest.mark.parametrize("hop,them", [(False, {}), (True, {"cua_so": True})])
def test_may_khong_co_hop_hay_trang_xin_cua_so_thi_mo_cua_so_cua_nut(may, monkeypatch, hop, them):
    mo = []
    monkeypatch.setattr(BS, "co_hop_go", lambda: hop)
    monkeypatch.setattr(BS, "mo_xac_thuc", lambda g, s: mo.append((g, s)))
    ma = _ma(may)
    for s in ("", "la", None, [S]):
        assert _goi(may, "POST", "/xac-thuc", {"study": s, **them}, **ma)[0] == 400
    assert not mo and not may.canh.sat
    assert _goi(may, "POST", "/xac-thuc", {"study": S, **them}, **ma)[:2] == (200, {"mo": True})
    assert mo == [(may.goc_thu, S)] and S in may.canh.sat, "xác thực xong thì kết quả phải lên bản đồ sớm"


def test_mo_thu_muc_va_tep_qua_trang(may, monkeypatch):
    mo = []
    monkeypatch.setattr(BS, "mo_bang_may", lambda p: mo.append(p.name))
    ma = _ma(may)
    assert _goi(may, "POST", "/mo", {"study": S}, **ma)[0] == 200
    assert _goi(may, "POST", "/mo", {"study": S, "tep": f"G1_A2_PROTOCOL_DESIGN_{S}.docx"}, **ma)[0] == 200
    assert _goi(may, "POST", "/mo", {"study": "", "tep": "audit/GOI-A.md"}, **ma)[0] == 200
    for than in ({"study": ""}, {"study": S, "tep": "../x.md"}, {"study": S, "tep": f"exports/{S}/study_meta.json"}, [], None):
        assert _goi(may, "POST", "/mo", than, **ma)[0] == 400
    assert mo == [S, f"G1_A2_PROTOCOL_DESIGN_{S}.docx", "GOI-A.md"]


def test_tra_loi_qua_trang_roi_trang_thai_theo_kip_ngay(may, monkeypatch):
    goc, ma = may.goc_thu, _ma(may)
    _so(goc, {})
    (goc / "state" / B.TEN_SO_DO).write_text(json.dumps({S: {"ban": B.BAN_SO_DO, "do_luc": "2026-12-28T10:00+07:00", "dau": "cũ", "khau_dang_mo": "G1",
                                                          "cong": {"G0": {"trang_thai": "da_khoa"}, "G1": {"trang_thai": "cho_quyet"}}}}), encoding="utf-8")
    cau = _goi(may, "GET", "/trang-thai", **ma)[1]["cho_quyet"][S][0]
    assert cau["moc_chu"] == "Cần trước G1" and cau["bam"] == QDC.bam_goi("audit/GOI-A.md", goc)
    monkeypatch.setattr(BS, "hoi_nguoi", lambda *_a: False)
    than = {"study": S, "tra_loi": [{"ma": "XN-1", "loi": "A: máy", "bam": cau["bam"]}]}
    assert _goi(may, "POST", "/tra-loi", than, **ma)[0] == 400 and _muc(goc).get("trang_thai", "cho") == "cho" and not may.canh.sat
    monkeypatch.setattr(BS, "hoi_nguoi", lambda *_a: True)
    st, ra, _ = _goi(may, "POST", "/tra-loi", than, **ma)
    assert st == 200 and ra["da_ghi"][0]["loi"] == "A: máy" and S in may.canh.sat
    t = _goi(may, "GET", "/trang-thai", **ma)[1]
    assert t["cho_quyet"][S] == [] and t["do"][S]["cong"]["G1"]["trang_thai"] == "cho_tham_dinh", "hết câu thì không còn bảo là chờ bác sĩ"
    may.canh.can_do(S, 0)
    assert _goi(may, "GET", "/trang-thai", **ma)[1]["doi"] == [S], "hồ sơ khác bản đã đo thì trang phải biết"


def test_trang_thai_bao_ca_cau_cua_he_thong_va_viec_agent_dang_hoi(may):
    """Việc chờ bác sĩ nằm ở ba nơi; trang chỉ hỏi máy chủ một lần nên thiếu nơi nào là bác sĩ không bao giờ thấy nơi đó."""
    goc = may.goc_thu
    _so(goc, {"ma": "HT-1", "de_tai": QDC.HE_THONG})
    nk = B.GV.tep_nhat_ky(goc)
    nk.parent.mkdir(parents=True, exist_ok=True)
    nk.write_text(json.dumps({"id": "a" * 12, "study": S, "luc": B.datetime.now().astimezone().isoformat(timespec="minutes"),
                              "ket": {"hong": False, "van_ban": f"Đã soạn xong.\n{B.GV.CAN_TRA_LOI} chọn mẫu nào?"}}) + "\n", encoding="utf-8")
    t = _goi(may, "GET", "/trang-thai", **_ma(may))[1]
    assert [c["ma"] for c in t["he_thong"]] == ["HT-1"] and t["viec_hoi"] == {S: "a" * 12} and t["cho_quyet"][S] == []


def test_so_hong_thi_khong_coi_la_het_cau():
    so = {"cong": {"G1": {"trang_thai": "cho_quyet"}}}
    assert B.khop_cau(so, None) is so and B.khop_cau(so, [{}]) is so and B.khop_cau(None, []) is None


def test_do_song_giu_noi_dung_goi_de_bac_si_doc(monkeypatch, tmp_path):
    goi = {"viec": [{"ten": "Xác nhận G1", "noi_dung": ["a"], "doc": [f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.md [ab]"]}], "nhap_g2": False,
           "thong_qua": "", "tham_dinh": [], "luu_y": [], "cho": []}

    def chay(vi_tri, ket_luan):
        def f(_yk, ds):
            if "buoc_dang_mo" in ds[0]:
                return {"khau_dang_mo": "G0", "cong": [{"gate": "G0", "da_khoa": False, "vi_tri": vi_tri}]}
            return json.loads(json.dumps({"cho": [], "goi": goi})) if "ky_mot_lan" in ds[0] else {"ket_luan": ket_luan}
        return f
    for kl, tt in (("AGENT_XONG_CHO_NGUOI", "cho_nguoi"), ("DAT_TIEU_CHI", "dat_cho_khoa")):
        monkeypatch.setattr(B, "_chay_json", chay("KHAU_CAN_HOAN_THIEN", kl))
        kq = B.do_song(tmp_path, S, 2)
        assert kq["cong"]["G0"]["trang_thai"] == tt and kq["goi"]["viec"][0]["doc"] == [
            {"tep": f"exports/{S}/G1_A2_PROTOCOL_DESIGN_{S}.md [ab]", "ten": "Thiết kế, đề cương lõi"}]
    goi.update(viec=[], nhap_g2=True, o_hoi=[], ho_so=[f"exports/{S}/DE_CUONG_NOP_HOI_DONG_{S}.md [ab]"])
    monkeypatch.setattr(B, "_chay_json", chay("KHAU_CAN_HOAN_THIEN", "AGENT_XONG_CHO_NGUOI"))
    assert B.do_song(tmp_path, S, 2)["goi"]["ho_so"] == [{"tep": f"exports/{S}/DE_CUONG_NOP_HOI_DONG_{S}.md [ab]", "ten": "Đề cương nộp Hội đồng"}]
    monkeypatch.setattr(B, "_chay_json", chay("KHAU_CAN_HOAN_THIEN", "AGENT_CON_VIEC"))
    assert B.do_song(tmp_path, S, 2)["goi"] is None, "còn việc của agent thì không có gói nào để mời"


# ── Chữ trên trang ──
def _node(js):
    node = shutil.which("node")
    if not node:
        pytest.skip("máy không có node")
    dau = f"const D=require({json.dumps(str(B.THU_VIEN / 'doc.js'))}),P=require({json.dumps(str(B.THU_VIEN / 'phieu.js'))});"
    r = subprocess.Popen([node, "-e", f"{dau}process.stdout.write(JSON.stringify((()=>{{{js}}})()))"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    ra, loi = r.communicate(timeout=60)
    assert r.returncode == 0, loi.decode("utf-8", "replace")
    return json.loads(ra.decode("utf-8"))


HO_SO = r"""---
ma: x
---
# Tên hồ sơ

<!-- ghi chú máy -->
Câu một nối
câu hai có **đậm**, *nghiêng*, `mã <b>`, m<sup>2</sup> và [liên kết](https://a.vn/x).

| Biến | Ý nghĩa |
|---|---|
| a \| b | dòng 1<br>dòng 2 |
| <img src=x onerror=1> | javascript |

- mục một
  - mục con
    nối tiếp
- mục hai
1. thứ nhất
2. thứ hai

> trích

```
if a < b:
```
"""


def test_ho_so_hien_dung_khuon_va_khong_chen_duoc_the_la():
    h = _node(f"return D.html({json.dumps(HO_SO)})")
    for x in ("<h2>Tên hồ sơ</h2>", "Câu một nối câu hai có <b>đậm</b>, <i>nghiêng</i>, <code>mã &lt;b&gt;</code>, m<sup>2</sup>",
              '<a href="https://a.vn/x" target="_blank" rel="noopener noreferrer">liên kết</a>', "<th>Biến</th><th>Ý nghĩa</th>", "<td>a | b</td><td>dòng 1<br>dòng 2</td>",
              "<li>mục một<ul><li>mục con nối tiếp</li></ul></li><li>mục hai</li></ul><ol><li>thứ nhất</li><li>thứ hai</li></ol>",
              "<blockquote><p>trích</p></blockquote>", "<pre>if a &lt; b:</pre>", "&lt;img src=x onerror=1&gt;"):
        assert x in h, x
    assert "<img" not in h and "ghi chú máy" not in h and "ma: x" not in h
    assert 'href="javascript' not in _node("return D.html('[x](javascript:alert(1)) <a href=\"javascript:1\">y</a>')")


def test_lien_ket_sang_tai_lieu_khac_thanh_nut_con_lai_la_chu():
    chu = "Xem [`mã` **đậm**](B.md), [bản Word](C.docx), [mất](D.md), `B.md`, `D.md`.\n\n> [trích](B.md)\n\n| a |\n|---|\n| [bảng](B.md) |\n\n- [mục](constructor)"
    h, sau = _node(f"""return[D.html({json.dumps(chu)},{{'B.md':'audit/B "x".md','C.docx':'exports/C.docx'}}),D.nhan('[b](B.md)')]""")
    mo = '<button class="nut" data-doc="audit/B &quot;x&quot;.md">'
    for x in (f"Xem {mo}<code>mã</code> <b>đậm</b></button>, <button class=\"nut\" data-mo=\"exports/C.docx\">bản Word</button>, mất, {mo}<code>B.md</code></button>, <code>D.md</code>.",
              f"<blockquote><p>{mo}trích</button></p></blockquote>", f"<td>{mo}bảng</button></td>", "<li>mục</li>"):
        assert x in h, x
    assert sau == "b", "bảng liên kết của hồ sơ vừa đọc không dính sang gói mở sau đó"


def test_ho_so_hien_tron_hinh_gach_bo_o_danh_dau_dia_chi_web():
    """29/12/2026: bản đặt cạnh ghi «chữ gạch ngang là chữ bỏ» mà trên bản đồ hiện «~~», không biết câu nào bị bỏ."""
    chu = """Bỏ ~~câu cũ~~ thay **câu mới**.

![Hình 1](a/h.png) ![Hình 2](to.png) ![Hình 3](mat.png)

- [x] đã xong
- [ ] còn thiếu
- [khác] thường

Xem https://doi.org/10.1016/S0140-6736(20)30183-5, (https://a.vn/x?b=1&c=2). [bài](https://a.vn/S1(2)3) [xem https://b.vn](https://b.vn)

mã `dài
cả hai dòng` và **đậm
hai dòng**

Đề tài: A\x20\x20
Chủ nhiệm: B

_(nguồn: mục 2)_ nhưng xn_eGFR_lan2 và ___ giữ nguyên"""
    h = _node(f"return D.html({json.dumps(chu)},{{'to.png':'audit/to.png'}},{{'a/h.png':'data:image/png;base64,AA'}})")

    def web(d, chu=None):
        return f'<a href="{d}" target="_blank" rel="noopener noreferrer">{chu or d}</a>'
    for x in ("<p>Bỏ <del>câu cũ</del> thay <b>câu mới</b>.</p>",
              '<p><img src="data:image/png;base64,AA" alt="Hình 1"> <button class="nut" data-mo="audit/to.png">Hình 2</button> Hình 3</p>',
              '<ul><li class="o-kiem">☑ đã xong</li><li class="o-kiem">☐ còn thiếu</li><li>[khác] thường</li></ul>',
              f"Xem {web('https://doi.org/10.1016/S0140-6736(20)30183-5')}, ({web('https://a.vn/x?b=1&amp;c=2')}). {web('https://a.vn/S1(2)3', 'bài')} {web('https://b.vn', 'xem https://b.vn')}</p>",
              "<p>mã <code>dài cả hai dòng</code> và <b>đậm hai dòng</b></p>", "<p>Đề tài: A<br>Chủ nhiệm: B</p>",
              "<p><i>(nguồn: mục 2)</i> nhưng xn_eGFR_lan2 và ___ giữ nguyên</p>"):
        assert x in h, x
    assert _node("return D.html('![h](a.png)',{},{'a.png':'https://a.vn/a.png'})") == "<p>h</p>", "không tải hình từ một địa chỉ nào"


GOI = {"viec": [{"ten": "Duyệt <b> công thức", "noi_dung": ["egfr: eGFR gần nhất\n      = f(a, \"b\")", "    · điểm xem", "      ô a", "        cũ : 8,84", "        mới: 10"],
                 "doc": [{"tep": "a.md", "ten": "Bộ biến"}]}], "nhap_g2": False, "thong_qua": "Đã thông qua.", "luu_y": ["Điều cần biết"],
       "tham_dinh": ["Kết luận: Đủ (mức chắc chắn cao)", "Khuyến nghị: Xác thực. Lý do: rõ", "Vấn đề: Đủ chưa? Đạt khi: đạt", "Đã kiểm: một", "Đã kiểm: hai",
                     "Kết luận sẽ sai nếu máy hỏng. Đã tìm: x", "Kiểm độc lập bởi thong-ke: có ý kiến. Đã kiểm sơ đồ", "Dòng lạ không có nhãn"]}


def test_goi_doc_mot_mach_ket_luan_truoc_va_khong_bo_dong_nao():
    h = _node(f"return D.goi({json.dumps(GOI)},x=>'[mở '+x.ten+']',x=>x==='thong-ke'?'Thống kê viên':x)")
    thu_tu = ["Kết luận của điều phối tổng", "<b>Kết luận:</b> Đủ", "<b>Khuyến nghị:</b> Xác thực", "Đã thông qua.", "Điều cần biết trước khi xác thực",
              "1 mục sẽ được xác thực", "1. Duyệt &lt;b&gt; công thức", "<pre>f(a, &quot;b&quot;)</pre>", "điểm xem", "<b>Cũ:</b> 8,84", "<b>Mới:</b> 10", "[mở Bộ biến]",
              "Các bước thẩm định", "<h3>Vấn đề</h3><p>Đủ chưa?", "<h3>Đã kiểm</h3><ul><li>một</li><li>hai</li></ul>", "<h3>Kết luận sẽ sai nếu</h3><p>máy hỏng.",
              "Phản biện độc lập</h3><ul><li>Thống kê viên: có ý kiến", "Dòng lạ không có nhãn"]
    vi_tri = [h.find(x) for x in thu_tu]
    assert -1 not in vi_tri, [x for x, v in zip(thu_tu, vi_tri) if v < 0]
    assert vi_tri == sorted(vi_tri)


def test_phieu_lam_tiep_sau_khi_bac_si_tra_loi():
    p = _node("return P.sauTraLoi({tong:'tong',m:'x',ds:[{ma:'XN-1',cau_hoi:'Đo bằng máy nào?',goi:'audit/G.md',lenh_ghi:'ghi cách đo',loi:'B: hoãn. Ghi thêm: hỏi lại'}]})")
    assert "Đo bằng máy nào? (mã XN-1, gói audit/G.md). Trả lời: «B: hoãn. Ghi thêm: hỏi lại». Việc của máy khi chủ nhiệm đồng ý: ghi cách đo" in p
    assert "không ghi lại" in p and "không hoặc hoãn thì không làm phần ấy" in p and p.count("\nXONG KHI\n") == 1 and "GIỚI HẠN" in p and "đủ bảy bước" in p


def test_phieu_de_tai_moi_chi_can_ten():
    p = _node("return P.deTaiMoi({tong:'tong',ten:' Tỷ lệ tuân thủ ',biet:''})")
    assert "ĐỀ TÀI MỚI: Tỷ lệ tuân thủ\n" in p and "CHỦ NHIỆM ĐÃ BIẾT" not in p and "study_meta.json" in p and "MỘT phiếu đề xuất" in p and "trùng" in p
    assert "CHỦ NHIỆM ĐÃ BIẾT\nngoại trú\n" in _node("return P.deTaiMoi({tong:'tong',ten:'abc',biet:' ngoại trú '})")


def test_ten_viec_doc_la_hieu():
    ds = _node("""const t={tong:'tong',m:'x'};return[P.tenViec({loi:P.deTaiMoi({tong:'tong',ten:'Tỷ lệ A'})}),P.tenViec({loi:P.sauTraLoi({...t,ds:[{}]}),cong:''}),
P.tenViec({loi:P.quaTong({...t,o:'G3',den:'g3',phieu:'P'}),cong:'G3'}),P.tenViec({loi:P.quaTong({...t,o:'nghề',viec:'Việc tôi muốn giao: soát lại cỡ mẫu'})}),
P.tenViec({loi:'Vì sao G1 dừng?\\nThêm'}),P.tenViec({loi:P.quaTong({...t,o:'cả đề tài'}),cong:''}),P.tenViec({})]""")
    assert ds == ["Mở đề tài mới: Tỷ lệ A", "Làm tiếp theo câu trả lời của bác sĩ", "Làm việc của cổng G3", "soát lại cỡ mẫu", "Vì sao G1 dừng?", "Làm tiếp cả đề tài", ""]


def test_agent_tu_ban_do_khong_goi_duoc_may_chu_hay_hop_xac_nhan():
    for x in ("Bash(*127.0.0.1:*)", "Bash(*localhost:*)", "Bash(*osascript*)", "Bash(*ghi_loi_bac_si*)", "Bash(*ghi_tra_loi*)", "Bash(*quyet_dinh_cho.py*xong*)"):
        assert x in B.GV.CAM


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
