# -*- coding: utf-8 -*-
"""Kiểm thử `tools/canh_dung_luong_may.py` (29/11/2026) — canh dung lượng máy + dọn phần an toàn.

Mọi phép thử chạy trên «home giả» dựng trong thư mục tạm; KHÔNG đụng home thật, KHÔNG xoá gì ngoài thư mục tạm.
Trọng tâm là các KHẢ NĂNG GÂY MẤT DỮ LIỆU: chính sách dọn chỉ được xoá đúng ba loại tái sinh được, và phải giữ nguyên
`memory/`, nhật ký chính `*.jsonl`, worktree git, thư mục sao lưu `_…`. Kèm hai bẫy đã đo thật: liên kết cứng làm số phình
gấp 4, và `os.walk` nuốt lỗi quyền làm thư mục không đọc được trông như rỗng (xanh giả).
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import canh_dung_luong_may as cdl  # noqa: E402

NGAY = 86400.0


# ───────────────────────── tiện ích dựng home giả ─────────────────────────
def _tao(duong: Path, noi_dung: str = "x", *, tuoi_ngay: float = 0.0, tuoi_phut: float = 0.0) -> Path:
    """Tạo tệp (kèm thư mục cha) rồi đặt mtime lùi `tuoi_ngay` ngày + `tuoi_phut` phút."""
    duong.parent.mkdir(parents=True, exist_ok=True)
    duong.write_text(noi_dung, encoding="utf-8")
    t = time.time() - tuoi_ngay * NGAY - tuoi_phut * 60
    os.utime(duong, (t, t))
    return duong


def _gia_hoa_cay(goc: Path, tuoi_ngay: float) -> None:
    """Đặt mtime mọi tệp + thư mục trong cây về `tuoi_ngay` ngày trước (thư mục con trước, thư mục gốc sau)."""
    t = time.time() - tuoi_ngay * NGAY
    for g, thu_muc, tep in os.walk(goc, topdown=False):
        for ten in (*tep, *thu_muc):
            os.utime(os.path.join(g, ten), (t, t))
    os.utime(goc, (t, t))


def _spot(home: Path) -> Path:
    return home / "Library" / "Metadata" / "CoreSpotlight" / "DocumentProcessing" / "PipelineStorage"


# ───────────────────────── ngưỡng ─────────────────────────
def test_muc_theo_nguong_hai_chieu():
    assert cdl.muc_theo_nguong(1, 2, 6) == "xanh"
    assert cdl.muc_theo_nguong(3, 2, 6) == "vang"
    assert cdl.muc_theo_nguong(7, 2, 6) == "do"
    # đại lượng «càng nhỏ càng xấu» (đĩa trống)
    assert cdl.muc_theo_nguong(50, 40, 20, nho_hon_la_xau=True) == "xanh"
    assert cdl.muc_theo_nguong(30, 40, 20, nho_hon_la_xau=True) == "vang"
    assert cdl.muc_theo_nguong(10, 40, 20, nho_hon_la_xau=True) == "do"


def test_ma_thoat_theo_muc_cao_nhat():
    assert cdl.ma_thoat({"muc_cao_nhat": "xanh"}) == 0
    assert cdl.ma_thoat({"muc_cao_nhat": "vang"}) == 1
    assert cdl.ma_thoat({"muc_cao_nhat": "do"}) == 2
    assert cdl.ma_thoat({"muc_cao_nhat": "khong_do"}) == 3
    assert cdl.ma_thoat({}) == 3   # thiếu dữ liệu ⇒ KHÔNG đo được, không bao giờ 0


# ───────────────────────── đo dung lượng: hai bẫy đã gặp ─────────────────────────
@pytest.mark.skipif(not hasattr(os, "link"), reason="hệ thống tệp không có liên kết cứng")
def test_lien_ket_cung_chi_tinh_mot_lan(tmp_path):
    goc = tmp_path / "ps"
    goc.mkdir()
    a = goc / "a.journal"
    a.write_bytes(b"z" * 200_000)
    try:
        for i in range(3):
            os.link(a, goc / f"hl{i}.journal")
    except OSError:
        pytest.skip("không tạo được liên kết cứng ở đây")
    mot_tep, _ = cdl.dung_luong_thuc(a)
    ca_cay, day_du = cdl.dung_luong_thuc(goc)
    assert day_du
    assert ca_cay == mot_tep, "4 tên cùng một inode phải tính MỘT lần (đo thật: số phình gấp 4)"


@pytest.mark.skipif(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0),
                    reason="cần POSIX và không phải root để dựng thư mục không đọc được")
def test_thu_muc_khong_doc_duoc_la_do_dang_khong_phai_rong(tmp_path):
    goc = tmp_path / "r"
    kin = goc / "kin"
    kin.mkdir(parents=True)
    (kin / "f").write_text("x" * 50_000)
    (goc / "ok").write_text("y")
    os.chmod(kin, 0)
    try:
        _byte, day_du = cdl.dung_luong_thuc(goc)
    finally:
        os.chmod(kin, 0o700)
    assert day_du is False, "thư mục không đọc được phải hạ đo_đầy_đủ (không báo xanh giả)"


def test_dung_luong_het_han_la_do_do_day(tmp_path):
    goc = tmp_path / "h"
    for i in range(5):
        _tao(goc / f"d{i}" / "f.txt")
    _byte, day_du = cdl.dung_luong_thuc(goc, han_chot=time.monotonic() - 1)
    assert day_du is False


def test_duong_khong_ton_tai_dem_la_khong(tmp_path):
    assert cdl.dung_luong_thuc(tmp_path / "khong-co") == (0, True)


# ───────────────────────── ứng viên Spotlight ─────────────────────────
def test_spotlight_chi_chon_journal_da_dong_va_cu(tmp_path):
    cu = _tao(_spot(tmp_path) / "A" / "Journals" / "cu.journal", tuoi_phut=60)
    moi = _tao(_spot(tmp_path) / "A" / "Journals" / "moi.journal", tuoi_phut=2)
    dang_mo = _tao(_spot(tmp_path) / "A" / "Journals" / "dang-mo.journal", tuoi_phut=120)
    khac = _tao(_spot(tmp_path) / "A" / "Journals" / "chi-muc.dat", tuoi_phut=120)
    ds, ly_do = cdl.ung_vien_spotlight(tmp_path, dang_mo={str(dang_mo)})
    assert ly_do is None
    assert ds == [cu]
    assert moi not in ds and dang_mo not in ds and khac not in ds


def test_spotlight_khong_biet_tep_nao_dang_mo_thi_khong_xoa_gi(tmp_path, monkeypatch):
    _tao(_spot(tmp_path) / "A" / "x.journal", tuoi_phut=600)
    # dang_mo=None nghĩa «tự hỏi lsof»; để cô lập, thay lsof bằng «không biết».
    monkeypatch.setattr(cdl, "tep_dang_mo", lambda _d: None)
    ds, ly_do = cdl.ung_vien_spotlight(tmp_path)
    assert ds == []
    assert ly_do and "không xoá" in ly_do


def test_spotlight_vang_thu_muc_thi_noi_ro_ly_do(tmp_path):
    ds, ly_do = cdl.ung_vien_spotlight(tmp_path, dang_mo=set())
    assert ds == [] and ly_do


# ───────────────────────── ứng viên subagents ─────────────────────────
def _phien(home: Path, ma="P", uuid="u1", *, tuoi_chinh: float, tuoi_sub: float) -> Path:
    du_an = home / ".claude" / "projects" / ma
    _tao(du_an / f"{uuid}.jsonl", "chinh", tuoi_ngay=tuoi_chinh)
    sa = du_an / uuid / "subagents"
    _tao(sa / "agent-1.jsonl", "phu", tuoi_ngay=tuoi_sub)
    _gia_hoa_cay(sa, tuoi_sub)
    return sa


def test_subagents_phien_cu_duoc_chon(tmp_path):
    sa = _phien(tmp_path, tuoi_chinh=30, tuoi_sub=30)
    assert cdl.ung_vien_subagents(tmp_path) == [sa]


def test_subagents_phien_con_hoat_dong_khong_dung(tmp_path):
    _phien(tmp_path, uuid="dang-chay", tuoi_chinh=1, tuoi_sub=30)       # nhật ký chính mới ⇒ phiên còn sống
    _phien(tmp_path, uuid="vua-co-tac-tu", tuoi_chinh=30, tuoi_sub=2)   # tác tử phụ vừa ghi ⇒ còn sống
    assert cdl.ung_vien_subagents(tmp_path) == []


def test_subagents_khong_bao_gio_dung_memory_va_nhat_ky_chinh(tmp_path):
    du_an = tmp_path / ".claude" / "projects" / "P"
    mem = _tao(du_an / "memory" / "MEMORY.md", "bo nho", tuoi_ngay=200)
    _tao(du_an / "memory" / "subagents" / "x.md", "bay", tuoi_ngay=200)   # cố ý đặt bẫy tên `subagents` trong memory/
    _gia_hoa_cay(du_an / "memory", 200)
    chinh = _tao(du_an / "u9.jsonl", "chinh", tuoi_ngay=200)
    assert cdl.ung_vien_subagents(tmp_path) == []
    assert mem.exists() and chinh.exists()


# ───────────────────────── ứng viên giả lập ─────────────────────────
def _thu_muc_wt(home: Path, ten: str, *, tuoi: float, git: bool = False) -> Path:
    d = home / ".ebm-worktrees" / ten
    _tao(d / "src" / "a.py", "x")
    if git:
        (d / ".git").write_text("gitdir: /nowhere\n", encoding="utf-8")
    _gia_hoa_cay(d, tuoi)
    return d


def test_gia_lap_chi_chon_dung_tien_to_cu_va_khong_git(tmp_path):
    chon = [_thu_muc_wt(tmp_path, ten, tuoi=30) for ten in ("gl-kiem-1", "gia-lap-x", "tq-gia-lap-9", "ci-gia-lap-2", "abc-tmp-77")]
    giu = {
        "co_git": _thu_muc_wt(tmp_path, "gl-co-git", tuoi=30, git=True),
        "sao_luu": _thu_muc_wt(tmp_path, "_sao-luu-endnote", tuoi=300),
        "sao_luu_gl": _thu_muc_wt(tmp_path, "_gl-do-dang", tuoi=300),
        # tên KHỚP mẫu giả lập (`-tmp-`) nhưng bắt đầu bằng `_` ⇒ chỉ chốt `_…` mới cứu được nó
        "sao_luu_khop_mau": _thu_muc_wt(tmp_path, "_endnote-tmp-sao-luu", tuoi=300),
        "vua_dung": _thu_muc_wt(tmp_path, "gl-moi", tuoi=2),
        "ten_la": _thu_muc_wt(tmp_path, "worktree-that", tuoi=300),
    }
    kq = cdl.ung_vien_gia_lap(tmp_path)
    assert sorted(kq) == sorted(chon)
    for d in giu.values():
        assert d not in kq


# ───────────────────────── xoá + nhật ký ─────────────────────────
def test_xoa_danh_sach_ghi_nhat_ky_va_khong_dung_muc_khac(tmp_path):
    a = _tao(tmp_path / "a" / "f", "1")
    b = _tao(tmp_path / "b" / "f", "2")
    nk = tmp_path / "nk.jsonl"
    kq = cdl.xoa_danh_sach([tmp_path / "a"], "thu", nk)
    assert kq["da_xoa"] == 1 and kq["loi"] == 0
    assert not a.exists() and b.exists()
    dong = nk.read_text(encoding="utf-8").strip().splitlines()
    assert len(dong) == 1
    # Đọc lại JSON thay vì tìm chuỗi thô: JSON thoát dấu `\\` nên đường dẫn Windows (`C:\\Users\\…`) không khớp so chuỗi thô.
    ban_ghi = json.loads(dong[0])
    assert ban_ghi["loai"] == "thu" and ban_ghi["duong_dan"] == str(tmp_path / "a")


def test_xoa_danh_sach_loi_mot_muc_khong_dung_ca_lo(tmp_path):
    ok = _tao(tmp_path / "ok" / "f")
    kq = cdl.xoa_danh_sach([tmp_path / "khong-co", tmp_path / "ok"], "thu", tmp_path / "nk.jsonl")
    assert kq["da_xoa"] == 1 and kq["loi"] == 1
    assert not ok.exists()


# ───────────────────────── tốc độ OneDrive giữ lệnh xoá ─────────────────────────
def test_giu_xoa_khong_doc_duoc_la_khong_do():
    assert cdl.danh_gia_toc_do_giu_xoa(None, None, 1000.0)["muc"] == "khong_do"


def test_giu_xoa_mau_dau_la_xanh_co_so_giu():
    kq = cdl.danh_gia_toc_do_giu_xoa(None, 7251, 1000.0)
    assert kq["muc"] == "xanh" and kq["so_giu"] == 7251


@pytest.mark.parametrize("tang,muc", [(10, "xanh"), (500, "vang"), (3000, "do"), (-5000, "xanh")])
def test_giu_xoa_toc_do_tang(tang, muc):
    truoc = {"so_giu": 7000, "luc_epoch": 1000.0}
    kq = cdl.danh_gia_toc_do_giu_xoa(truoc, 7000 + tang, 1000.0 + 1800)
    assert kq["muc"] == muc


def test_giu_xoa_hai_mau_qua_gan_hoac_qua_xa_khong_ket_luan_toc_do():
    truoc = {"so_giu": 100, "luc_epoch": 1000.0}
    gan = cdl.danh_gia_toc_do_giu_xoa(truoc, 9000, 1000.0 + 10)
    xa = cdl.danh_gia_toc_do_giu_xoa(truoc, 9000, 1000.0 + 7 * 3600)
    assert gan["muc"] == "xanh" and xa["muc"] == "xanh"
    assert gan.get("giu_mau_truoc") and xa.get("giu_mau_truoc")


# ───────────────────────── mầm hộp «Remove» ─────────────────────────
def _od(home: Path) -> Path:
    d = home / "Library" / "CloudStorage" / "OneDrive-Personal"
    d.mkdir(parents=True)
    return d


def test_rui_ro_khong_thay_onedrive_la_khong_do(tmp_path):
    assert cdl.kiem_rui_ro_onedrive(tmp_path, [])["muc"] == "khong_do"


def test_rui_ro_dotgit_that_trong_onedrive_la_do(tmp_path):
    repo = _od(tmp_path) / "Claude AI"
    (repo / ".git").mkdir(parents=True)
    kq = cdl.kiem_rui_ro_onedrive(tmp_path, [repo])
    assert kq["muc"] == "do" and "THƯ MỤC" in kq["ghi_chu"]


def test_rui_ro_dotgit_la_tep_tro_ra_ngoai_la_xanh(tmp_path):
    repo = _od(tmp_path) / "Claude AI"
    repo.mkdir()
    (repo / ".git").write_text("gitdir: /ngoai/.ebm-git/x.git\n", encoding="utf-8")
    assert cdl.kiem_rui_ro_onedrive(tmp_path, [repo])["muc"] == "xanh"


def test_rui_ro_nhieu_worktree_phien_trong_onedrive_la_vang(tmp_path):
    repo = _od(tmp_path) / "Claude AI"
    repo.mkdir()
    (repo / ".git").write_text("gitdir: /ngoai/x.git\n", encoding="utf-8")
    for i in range(cdl.SO_WORKTREE_TRONG_ONEDRIVE_VANG):
        (repo / ".claude" / "worktrees" / f"wt{i}").mkdir(parents=True)
    kq = cdl.kiem_rui_ro_onedrive(tmp_path, [repo])
    assert kq["muc"] == "vang" and kq["so_worktree"] == cdl.SO_WORKTREE_TRONG_ONEDRIVE_VANG


# ───────────────────────── đo + dọn trọn vòng trên home giả ─────────────────────────
def _dung_home_day_du(home: Path) -> dict[str, Path]:
    """Dựng home giả có cả thứ PHẢI xoá lẫn thứ TUYỆT ĐỐI KHÔNG ĐƯỢC xoá, đều đã cũ."""
    du_an = home / ".claude" / "projects" / "P"
    cay: dict[str, Path] = {}
    cay["memory"] = _tao(du_an / "memory" / "MEMORY.md", "ghi nho", tuoi_ngay=400)
    cay["chinh"] = _tao(du_an / "u1.jsonl", "nhat ky chinh", tuoi_ngay=400)
    cay["ket_qua_tool"] = _tao(du_an / "u1" / "tool-results" / "r.txt", "ket qua", tuoi_ngay=400)
    cay["sub"] = _tao(du_an / "u1" / "subagents" / "a.jsonl", "tac tu phu", tuoi_ngay=400)
    _gia_hoa_cay(du_an / "u1" / "subagents", 400)
    cay["gl"] = _thu_muc_wt(home, "gl-cu", tuoi=60)
    cay["sao_luu"] = _thu_muc_wt(home, "_sao-luu-endnote", tuoi=400)
    cay["wt_git"] = _thu_muc_wt(home, "wt-that", tuoi=400, git=True)
    return cay


def _khong_lsof(monkeypatch):
    monkeypatch.setattr(cdl, "tep_dang_mo", lambda _d: set())


def test_tu_don_xoa_dung_loai_va_giu_nguyen_phan_con_lai(tmp_path, monkeypatch):
    _khong_lsof(monkeypatch)
    monkeypatch.setattr(cdl, "TEP_NHAT_KY", tmp_path / "nk.jsonl")
    cay = _dung_home_day_du(tmp_path)
    ban_ghi = cdl.do_tat_ca(tmp_path, tu_don=True, kho=[])
    # đã xoá: nhật ký tác tử phụ cũ
    assert not cay["sub"].exists()
    # TUYỆT ĐỐI còn nguyên; «gl» = giả lập, bác sĩ 22/12/2026: «Tắt tự xoá giả lập»
    for ten in ("gl", "memory", "chinh", "ket_qua_tool", "sao_luu", "wt_git"):
        assert cay[ten].exists(), f"{ten} bị xoá nhầm"
    loai = {d["loai"] for d in ban_ghi["da_don"]}
    assert "subagents" in loai and "gia_lap" not in loai
    wt = next(m for m in ban_ghi["ket_qua"] if m["ma"] == "worktree_tam")
    assert "1 thư mục giả lập" in wt["ghi_chu"]
    assert ban_ghi["tu_don"] is True


def test_chi_bao_cao_khong_xoa_gi(tmp_path, monkeypatch):
    _khong_lsof(monkeypatch)
    cay = _dung_home_day_du(tmp_path)
    ban_ghi = cdl.do_tat_ca(tmp_path, tu_don=False, kho=[])
    assert all(p.exists() for p in cay.values())
    assert ban_ghi["da_don"] == []


@pytest.mark.skipif(sys.platform != "darwin", reason="mục Spotlight chỉ áp dụng cho macOS")
def test_tu_don_spotlight_xoa_journal_da_dong_con_tep_khac(tmp_path, monkeypatch):
    dang_mo = _tao(_spot(tmp_path) / "A" / "dang-mo.journal", "x" * 1000, tuoi_phut=300)
    cu = _tao(_spot(tmp_path) / "A" / "cu.journal", "x" * 1000, tuoi_phut=300)
    khac = _tao(_spot(tmp_path) / "A" / "index.db", "x" * 1000, tuoi_phut=300)
    monkeypatch.setattr(cdl, "tep_dang_mo", lambda _d: {str(dang_mo)})
    monkeypatch.setattr(cdl, "TEP_NHAT_KY", tmp_path / "nk.jsonl")
    cdl.do_tat_ca(tmp_path, tu_don=True, kho=[])
    assert not cu.exists()
    assert dang_mo.exists() and khac.exists()


def test_do_tat_ca_muc_cao_nhat_la_muc_xau_nhat(tmp_path, monkeypatch):
    _khong_lsof(monkeypatch)
    monkeypatch.setattr(cdl, "NGUONG_PHIEN_GIB", (0.0000001, 0.0000002))   # ép «đỏ» để thấy mức cao nhất leo lên
    _tao(tmp_path / ".claude" / "projects" / "P" / "u.jsonl", "x" * 4096)
    ban_ghi = cdl.do_tat_ca(tmp_path, tu_don=False, kho=[])
    phien = next(m for m in ban_ghi["ket_qua"] if m["ma"] == "phien_claude")
    assert phien["muc"] == "do"
    assert ban_ghi["muc_cao_nhat"] == "do"


def test_muc_khong_do_khong_bao_gio_la_xanh(tmp_path, monkeypatch):
    """Home trống: các mục vắng thư mục phải là ⚪, và mức tổng không được tụt xuống 🟢 nhờ đó."""
    _khong_lsof(monkeypatch)
    ban_ghi = cdl.do_tat_ca(tmp_path, tu_don=False, kho=[])
    cac = {m["ma"]: m["muc"] for m in ban_ghi["ket_qua"]}
    assert cac["phien_claude"] == "khong_do"
    assert cac["worktree_tam"] == "khong_do"
    assert cac["rui_ro_onedrive"] == "khong_do"
    assert ban_ghi["muc_cao_nhat"] != "xanh", "có mục ⚪ thì tổng không được là 🟢"
    assert cdl.ma_thoat(ban_ghi) != 0


def test_thu_tu_xep_hang_do_thang_vang_thang_khong_do_thang_xanh():
    t = cdl.THU_TU
    assert t["do"] > t["vang"] > t["khong_do"] > t["xanh"]


# ───────────────────────── state, khoá, hook ─────────────────────────
def test_state_ghi_doc_khu_hoi(tmp_path):
    tep = tmp_path / "s" / "st.json"
    cdl.ghi_state({"a": 1, "luc_epoch": 5.0}, tep)
    assert cdl.doc_state(tep) == {"a": 1, "luc_epoch": 5.0}
    assert cdl.doc_state(tmp_path / "khong-co.json") is None
    (tmp_path / "hong.json").write_text("{khong phai json", encoding="utf-8")
    assert cdl.doc_state(tmp_path / "hong.json") is None


def test_khoa_chong_chay_chong(tmp_path):
    khoa = tmp_path / "k.khoa"
    cac_lenh: list[list[str]] = []
    assert cdl.phong_luot_nen(spawner=cac_lenh.append, tep_khoa=khoa) is True
    assert cdl.phong_luot_nen(spawner=cac_lenh.append, tep_khoa=khoa) is False, "đang có khoá còn hạn thì không phóng lần hai"
    assert len(cac_lenh) == 1
    lenh = cac_lenh[0]
    assert lenh[0] == sys.executable and "--chay" in lenh and "--tu-don" in lenh
    cu = time.time() - cdl.HAN_KHOA_GIAY - 60
    os.utime(khoa, (cu, cu))
    assert cdl.phong_luot_nen(spawner=cac_lenh.append, tep_khoa=khoa) is True, "khoá quá hạn (tiến trình chết) phải được bỏ qua"


def _dat_doc(monkeypatch, tmp_path, state):
    tep = tmp_path / "state.json"
    if state is not None:
        cdl.ghi_state(state, tep)
    monkeypatch.setattr(cdl, "TEP_STATE", tep)
    da_phong: list[int] = []
    monkeypatch.setattr(cdl, "phong_luot_nen", lambda *a, **k: da_phong.append(1) or True)
    return da_phong


def test_doc_xanh_va_moi_thi_im_va_khong_phong(tmp_path, monkeypatch, capsys):
    da_phong = _dat_doc(monkeypatch, tmp_path, {"luc_epoch": time.time(), "muc_cao_nhat": "xanh",
                                                 "ket_qua": [{"ma": "x", "ten": "X", "muc": "xanh", "ghi_chu": "ổn"}]})
    assert cdl.main(["--doc"]) == 0
    assert capsys.readouterr().out == ""
    assert da_phong == []


def test_doc_chua_co_ket_qua_noi_ro_va_phong_luot_nen(tmp_path, monkeypatch, capsys):
    da_phong = _dat_doc(monkeypatch, tmp_path, None)
    assert cdl.main(["--doc"]) == 3
    assert "CHƯA có kết quả đo" in capsys.readouterr().out
    assert da_phong == [1]


def test_doc_cu_thi_phong_lai_va_noi_la_cu_khong_im_nhu_xanh(tmp_path, monkeypatch, capsys):
    cu = time.time() - cdl.HAN_CU_GIAY - 600
    da_phong = _dat_doc(monkeypatch, tmp_path, {"luc_epoch": cu, "muc_cao_nhat": "xanh", "ket_qua": []})
    assert cdl.main(["--doc"]) == 0
    assert "CŨ" in capsys.readouterr().out
    assert da_phong == [1]


def test_doc_muc_do_in_dong_xau_va_tra_ma_hai(tmp_path, monkeypatch, capsys):
    _dat_doc(monkeypatch, tmp_path, {"luc_epoch": time.time(), "muc_cao_nhat": "do",
                                      "ket_qua": [{"ma": "dia", "ten": "Đĩa trống", "muc": "do", "ghi_chu": "trống 5 GiB"},
                                                  {"ma": "k", "ten": "Khác", "muc": "xanh", "ghi_chu": "ổn"}]})
    assert cdl.main(["--doc"]) == 2
    ra = capsys.readouterr().out
    assert "🔴 Đĩa trống" in ra and "Khác" not in ra


def test_main_khong_doi_so_in_tro_giup_khong_lam_gi(capsys):
    assert cdl.main([]) == 0
    assert "usage" in capsys.readouterr().out.lower()


def _main_tren_home_gia(monkeypatch, tmp_path):
    monkeypatch.setattr(cdl.Path, "home", classmethod(lambda _cls: tmp_path))
    monkeypatch.setattr(cdl, "TEP_STATE", tmp_path / "out" / "state.json")
    monkeypatch.setattr(cdl, "TEP_NHAT_KY", tmp_path / "out" / "nk.jsonl")
    monkeypatch.setattr(cdl, "TEP_KHOA", tmp_path / "out" / "k.khoa")
    _khong_lsof(monkeypatch)


def test_main_bao_cao_kem_tu_don_van_khong_xoa_gi(tmp_path, monkeypatch, capsys):
    """`--bao-cao` là lời hứa «chỉ đo»: dù kèm `--tu-don` cũng KHÔNG được xoá."""
    cay = _dung_home_day_du(tmp_path)
    _main_tren_home_gia(monkeypatch, tmp_path)
    cdl.main(["--bao-cao", "--tu-don"])
    assert all(p.exists() for p in cay.values())
    assert cdl.doc_state()["tu_don"] is False


def test_main_chay_tu_don_don_that_ghi_state_va_nha_khoa(tmp_path, monkeypatch, capsys):
    cay = _dung_home_day_du(tmp_path)
    _main_tren_home_gia(monkeypatch, tmp_path)
    cdl.TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
    cdl.TEP_KHOA.write_text("1", encoding="utf-8")
    cdl.main(["--chay", "--tu-don", "--im"])
    assert capsys.readouterr().out == "", "lượt nền (--im) không được in gì"
    assert not cay["sub"].exists() and cay["gl"].exists()
    assert cay["memory"].exists() and cay["chinh"].exists() and cay["wt_git"].exists() and cay["sao_luu"].exists()
    assert cdl.doc_state()["tu_don"] is True
    assert not cdl.TEP_KHOA.exists(), "xong phải nhả khoá để lượt sau chạy được"


@pytest.mark.skipif(not hasattr(os, "link"), reason="hệ thống tệp không có liên kết cứng")
def test_xoa_danh_sach_lien_ket_cung_chi_bao_dung_luong_mot_lan(tmp_path):
    goc = tmp_path / "j"
    goc.mkdir()
    a = goc / "a.journal"
    a.write_bytes(b"z" * 300_000)
    try:
        os.link(a, goc / "b.journal")
    except OSError:
        pytest.skip("không tạo được liên kết cứng ở đây")
    mot, _ = cdl.dung_luong_thuc(a)
    kq = cdl.xoa_danh_sach([a, goc / "b.journal"], "thu", tmp_path / "nk.jsonl")
    assert kq["da_xoa"] == 2
    assert kq["byte"] == mot, "báo «giải phóng» phải đúng, không nhân đôi vì liên kết cứng (lần đầu báo 3,32 GiB thay vì ~0,7)"
