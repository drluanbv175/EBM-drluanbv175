# -*- coding: utf-8 -*-
"""Giác quan «phiên EndNote kẹt ghi» đọc NGUYÊN NHÂN từ hộp thoại modal của EndNote (15/12/2026).

Số đo của phiên chính (15/12/2026): EndNote 2025 (PID 5662, mở 04:56) đang mở một hộp thoại modal — cửa sổ 1 subrole AXDialog,
AXModal=true, tên rỗng, nút OK. 05:25 chữ «EndNote, Service Error: Database Is Read-Only»; ~05:45 (phiên này đo lại) chữ
«Database error. Please verify that no other user has this library open simultaneously with write access. …». Trong lúc hộp
thoại mở, AppleScript `import` chạy không lỗi mà không lưu (ChamSocMat 0/25, DauCanCo 0/1); `os.access W_OK` = True; OneDrive
đang tải (`sync_safety_check.py` ⚠). ~05:36 bác sĩ bấm OK ⇒ lệnh nhập lưu bình thường cùng phiên (4248→4276). Trước bản vá: giác
quan chỉ nói «kẹt ghi» chung chung (cách chữa ⌘Q), không đọc được hộp thoại, và không thấy gì khi chưa có lượt ghi phát hiện.

Các chốt khoá:
  ① tách đầu ra AppleScript đúng khuôn — kể cả trường rỗng cuối (Python `str.strip()` coi \\x1c–\\x1f là khoảng trắng);
  ② phân loại: «read-only» ⇒ `thu_vien_chi_doc`, «database error … write access» ⇒ `loi_csdl_ghi`, hộp thoại khác chỉ liệt kê;
  ③ phép đo CHỈ ĐỌC: không gửi gì khi EndNote không chạy; kịch bản kiểm `is running` trước, không có lệnh bấm/gõ/đóng (KN-08);
     thiếu quyền Trợ năng / lỗi / quá giờ ⇒ `do_duoc: False`; dưới pytest, ngoài macOS, hay khi cách ly ⇒ KHÔNG gửi Apple Event;
  ④ `danh_gia`: hộp thoại lỗi đang mở ⇒ `ket_ghi` + `nguyen_nhan` (cả khi tệp nhớ nói «không» hay phiên cũ đã khởi động lại);
     không đo được hộp thoại khi EndNote chạy ⇒ `khong_do_duoc`, không bao giờ «không kẹt»; hộp thoại đã đóng thì không giữ kẹt
     (05:37 nhập được sau OK) và không ghi tệp trạng thái;
  ⑤ cửa ghi chặn ghi, mang cách chữa đã đo (OK → OneDrive xanh → ⌘Q); `EndNoteMac` bỏ lượt ghi với đúng cách chữa;
  ⑥ `endnote_suc_khoe` + hòm việc 🔴 ưu tiên 0 kèm lệnh đo đồng bộ; CLI báo nguyên nhân, mã 1/2;
  ⑦ lượt chốt hồi quy (chạy ngoài pytest) tắt phép đo sống — hộp thoại thật không làm chốt khác đỏ giả (họ BH189).

Ngoại tuyến; `osascript` và `ps` đều giả lập; mọi tệp trong tmp_path; không chạm EndNote thật.
"""
from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


EKG = _nap("_ekg_ht1215", "endnote_ket_ghi.py")
N = _nap("_nec_ht1215", "nap_endnote_chu_de.py")
KG = _nap("_kge_ht1215", "khoa_ghi_endnote.py")
SK = _nap("_sk_ht1215", "endnote_suc_khoe.py")
TD = _nap("_tdxv_ht1215", "tu_de_xuat_viec.py")

PHIEN = {"dang_chay": True, "pid": 5662, "khoi_dong_epoch": 1797285402.0, "ten": "EndNote 2025"}  # 04:56:42 15/12
RS, FS, LS = "\x1e", "\x1f", "\x1d"
CHU_CHI_DOC = "Service Error: Database Is Read-Only"
CHU_LOI_CSDL = ("Database error.  Please verify that no other user has this library open simultaneously with write access.\n\n"
                "If this error persists after restarting EndNote, then the library may be damaged.  To repair it, please use "
                "the \"Recover Library\" command on the \"Tools\" menu.")


def _ra(*cua_so: tuple) -> str:
    """Đầu ra `osascript` đúng như đo thật (kết thúc bằng xuống dòng; cửa sổ thư viện có hai trường rỗng cuối)."""
    return "CO_CHAY" + "".join(RS + FS.join(c) for c in cua_so) + "\n"


HOP_CHI_DOC = ("window", "AXDialog", "true", "", "EndNote" + LS + CHU_CHI_DOC, "OK")
HOP_LOI_CSDL = ("window", "AXDialog", "true", "", "EndNote" + LS + CHU_LOI_CSDL, "OK")
CUA_SO_THU_VIEN = ("window", "AXStandardWindow", "false", "My EndNote Library.enl", "", "")
RA_CHI_DOC = _ra(HOP_CHI_DOC, CUA_SO_THU_VIEN)
RA_LOI_CSDL = _ra(HOP_LOI_CSDL, CUA_SO_THU_VIEN)  # nguyên văn byte đo 15/12 ~05:45 (phiên này)


class _Chay:
    """Bộ chạy giả cho `do_hop_thoai(chay=...)`: ghi lại mọi lệnh; trả đầu ra/mã/lỗi đã định."""

    def __init__(self, stdout: str = RA_CHI_DOC, *, ma: int = 0, stderr: str = "", nem: Exception | None = None):
        self.stdout, self.ma, self.stderr, self.nem = stdout, ma, stderr, nem
        self.lenh: list[tuple[list, dict]] = []

    def __call__(self, args, **kw):
        self.lenh.append((list(args), kw))
        if self.nem:
            raise self.nem
        return subprocess.CompletedProcess(args, self.ma, self.stdout, self.stderr)


@pytest.fixture()
def tep(tmp_path, monkeypatch):
    p = tmp_path / "ket-ghi.json"
    monkeypatch.setenv("EBM_ENDNOTE_KET_GHI_TEP", str(p))
    return p


@pytest.fixture()
def cam_subprocess(monkeypatch):
    """Mọi lần gọi tiến trình con THẬT trong mô-đun đều nổ — chứng minh phép đo mặc định không gửi Apple Event."""
    def _no(*a, **k):
        raise AssertionError(f"đã gọi tiến trình con thật: {a[:1]}")
    monkeypatch.setattr(EKG.subprocess, "run", _no)
    EKG._BO_NHO_HOP_THOAI.clear()
    yield
    EKG._BO_NHO_HOP_THOAI.clear()


# ── ① tách đầu ra ─────────────────────────────────────────────────────────────────────────────────────────────────────

def test_tach_dau_ra_giu_truong_rong_cuoi():
    kq = EKG.phan_tich_hop_thoai(RA_LOI_CSDL)
    assert kq["dang_chay"] and len(kq["cua_so"]) == 2
    hop, tv = kq["cua_so"]
    assert hop == {"loai": "window", "subrole": "AXDialog", "modal": True, "ten": "", "chu": ["EndNote", CHU_LOI_CSDL],
                   "nut": ["OK"]}
    assert tv["ten"] == "My EndNote Library.enl" and tv["modal"] is False and tv["chu"] == [] and tv["nut"] == []
    assert EKG.phan_tich_hop_thoai("KHONG_CHAY\n") == {"dang_chay": False, "cua_so": []}


@pytest.mark.parametrize("ra", ["", "execution error", "CO_CHAY" + RS + "window" + FS + "AXDialog"])
def test_tach_dau_ra_khuon_la_la_loi(ra):
    with pytest.raises(ValueError):
        EKG.phan_tich_hop_thoai(ra)


# ── ② phân loại ───────────────────────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("ra,nn", [(RA_CHI_DOC, "thu_vien_chi_doc"), (RA_LOI_CSDL, "loi_csdl_ghi")])
def test_phan_loai_hai_ho_hop_thoai_da_do(ra, nn):
    kq = EKG.phan_loai_hop_thoai(EKG.phan_tich_hop_thoai(ra)["cua_so"])
    assert kq["mo"] and kq["nguyen_nhan"] == nn and kq["nut"] == ["OK"] and kq["khac"] == []
    assert not kq["noi_dung"].startswith("EndNote ·")  # bỏ dòng tiêu đề «EndNote»


def test_hop_thoai_khac_chi_liet_ke_va_cua_so_thuong_bo_qua():
    khac = ("window", "AXDialog", "true", "", "EndNote" + LS + "Find Full Text is running", "Cancel")
    sheet = ("sheet", "AXSheet", "true", "My EndNote Library.enl", "Save changes?", "Save" + LS + "Don't Save")
    thuong = ("window", "AXStandardWindow", "false", "Read-Only notes.enl", "", "")  # tên có «Read-Only» nhưng không modal
    kq = EKG.phan_loai_hop_thoai(EKG.phan_tich_hop_thoai(_ra(khac, sheet, thuong))["cua_so"])
    assert not kq["mo"] and kq["nguyen_nhan"] is None
    assert kq["khac"] == ["Find Full Text is running", "Save changes?"]


def test_sheet_chi_doc_cung_la_nguyen_nhan():
    sheet = ("sheet", "AXSheet", "true", "My EndNote Library.enl", "The library is read only", "OK")
    kq = EKG.phan_loai_hop_thoai(EKG.phan_tich_hop_thoai(_ra(CUA_SO_THU_VIEN, sheet))["cua_so"])
    assert kq["mo"] and kq["nguyen_nhan"] == "thu_vien_chi_doc"


# ── ③ phép đo chỉ đọc ─────────────────────────────────────────────────────────────────────────────────────────────────

def test_do_gui_dung_mot_lenh_osascript_kem_ten_tien_trinh():
    ch = _Chay(RA_CHI_DOC)
    kq = EKG.do_hop_thoai(PHIEN, chay=ch, bay_gio=1797287100.0)
    assert kq["do_duoc"] is True and kq["mo"] and kq["nguyen_nhan"] == "thu_vien_chi_doc" and kq["that"] is False
    assert len(ch.lenh) == 1
    args, kw = ch.lenh[0]
    assert args == ["osascript", "-", "EndNote 2025"]  # tên là THAM SỐ, không ghép vào chuỗi kịch bản
    assert kw["input"] == EKG.KICH_BAN_HOP_THOAI and kw["timeout"] > 0


def test_endnote_khong_chay_thi_khong_gui_gi():
    ch = _Chay()
    kq = EKG.do_hop_thoai({"dang_chay": False}, chay=ch)
    assert kq["do_duoc"] is True and kq["mo"] is False and ch.lenh == []


@pytest.mark.parametrize("ch,tu", [
    (_Chay("", ma=1, stderr="execution error: osascript is not allowed assistive access. (-1719)"), "Trợ năng"),
    (_Chay("", ma=1, stderr="execution error: System Events got an error (-1728)"), "System Events lỗi"),
    (_Chay(nem=subprocess.TimeoutExpired("osascript", 15)), "không trả lời"),
    (_Chay("CO_CHAY" + RS + "window"), "sai khuôn"),
])
def test_do_hong_la_khong_do_duoc(ch, tu):
    kq = EKG.do_hop_thoai(PHIEN, chay=ch)
    assert kq["do_duoc"] is False and tu in kq["ly_do"]


def test_khong_do_duoc_tien_trinh_la_khong_do_duoc():
    ch = _Chay(ma=1)  # `ps` hỏng
    kq = EKG.do_hop_thoai(None, chay=ch)
    assert kq["do_duoc"] is False and "ps" in kq["ly_do"] and ch.lenh[0][0][0] == "ps"


def test_duoi_pytest_mac_dinh_khong_gui_apple_event(cam_subprocess):
    kq = EKG.do_hop_thoai(PHIEN)
    assert kq["do_duoc"] is None and "pytest" in kq["ly_do"]


@pytest.mark.parametrize("bien,nen_tang,tu", [("0", "darwin", "cách ly"), (None, "win32", "macOS"), (None, "linux", "macOS")])
def test_ngoai_pytest_cach_ly_hay_khong_phai_mac_thi_khong_do(monkeypatch, cam_subprocess, bien, nen_tang, tu):
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setattr(EKG.sys, "platform", nen_tang)
    if bien is None:
        monkeypatch.delenv(EKG.BIEN_TAT_HOP_THOAI, raising=False)
    else:
        monkeypatch.setenv(EKG.BIEN_TAT_HOP_THOAI, bien)
    kq = EKG.do_hop_thoai(PHIEN)
    assert kq["do_duoc"] is None and tu in kq["ly_do"]


def test_do_that_ngoai_pytest_dung_dem_5_giay(monkeypatch):
    goi = []

    def _run(args, **kw):
        goi.append(args)
        return subprocess.CompletedProcess(args, 0, RA_CHI_DOC, "")
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.delenv(EKG.BIEN_TAT_HOP_THOAI, raising=False)
    monkeypatch.setattr(EKG.sys, "platform", "darwin")
    monkeypatch.setattr(EKG.subprocess, "run", _run)
    EKG._BO_NHO_HOP_THOAI.clear()
    try:
        # Mốc thật sau lúc EndNote khởi động: mốc gần 1970 (vd 1000.0) làm `astimezone()` của Windows nổ Errno 22
        # (CI windows 15/12) — fixture phải hợp lệ, không nới mã.
        a = EKG.do_hop_thoai(PHIEN, bay_gio=1797287100.0)
        b = EKG.do_hop_thoai(PHIEN, bay_gio=1797287103.0)
        c = EKG.do_hop_thoai(PHIEN, bay_gio=1797287106.0)
    finally:
        EKG._BO_NHO_HOP_THOAI.clear()
    assert a["that"] is True and a["nguyen_nhan"] == b["nguyen_nhan"] == c["nguyen_nhan"] == "thu_vien_chi_doc"
    assert len(goi) == 2  # lần 2 trong 5 giây dùng đệm; lần 3 đo lại


def _dong_thi_hanh(kich_ban: str) -> list[str]:
    return [d.strip() for d in kich_ban.splitlines() if d.strip() and not d.strip().startswith("--")]


def test_kich_ban_chi_doc_kiem_dang_chay_truoc_khong_bam_khong_go():
    dong = _dong_thi_hanh(EKG.KICH_BAN_HOP_THOAI)
    cam = re.compile(r"\b(click|keystroke|key code|perform|activate|launch|quit|close|reopen|select|delete)\b|"
                     r"set (value|focused|selected)\b", re.I)
    assert [d for d in dong if cam.search(d)] == []
    tell = [d for d in dong if d.startswith("tell application")]
    assert tell == ['tell application "System Events"']  # không bao giờ `tell application <EndNote>` (có thể khởi động nó)
    i_chay = next(i for i, d in enumerate(dong) if "is running" in d)
    i_se = next(i for i, d in enumerate(dong) if d.startswith("tell application"))
    assert i_chay < i_se and dong[i_chay].endswith('return "KHONG_CHAY"')


# ── ④ danh_gia ────────────────────────────────────────────────────────────────────────────────────────────────────────

def _ht(ra: str = RA_CHI_DOC) -> dict:
    return EKG.do_hop_thoai(PHIEN, chay=_Chay(ra), bay_gio=1797287100.0)


@pytest.mark.parametrize("ra,nn,nhan", [(RA_CHI_DOC, "thu_vien_chi_doc", "CHỈ-ĐỌC"),
                                        (RA_LOI_CSDL, "loi_csdl_ghi", "lỗi cơ sở dữ liệu")])
def test_hop_thoai_mo_la_ket_ghi_kem_nguyen_nhan_va_cach_chua(tep, ra, nn, nhan):
    kq = EKG.danh_gia(phien=PHIEN, hop_thoai=_ht(ra))
    assert kq["trang_thai"] == "ket_ghi" and kq["nguyen_nhan"] == nn and nhan in kq["mo_ta"]
    for buoc in ("bấm OK", "OneDrive", "sync_safety_check.py", "⌘Q", "mở lại"):
        assert buoc in kq["mo_ta"], buoc
    assert kq["mo_ta"].index("bấm OK") < kq["mo_ta"].index("OneDrive") < kq["mo_ta"].index("⌘Q")
    assert ("Recover Library" in kq["mo_ta"]) is (nn == "loi_csdl_ghi")
    assert not tep.exists()  # phép đo không ghi tệp trạng thái


def test_hop_thoai_thang_phien_cu_da_khoi_dong_lai(tep):
    cu = {"schema": EKG.SCHEMA, "ket_ghi": True, "phat_hien_epoch": 1797253260.0, "phat_hien_luc": "2026-12-14T21:01:00+07:00",
          "so_lan": 3, "nguon": "nhap", "chi_tiet": "nhập 25, 0 vào", "endnote_pid": 4321,
          "endnote_khoi_dong_epoch": 1797230820.0}
    kq = EKG.danh_gia(trang_thai=cu, phien=PHIEN, hop_thoai=_ht())
    assert kq["trang_thai"] == "ket_ghi" and kq["nguyen_nhan"] == "thu_vien_chi_doc"
    assert kq["phat_hien_luc"] != cu["phat_hien_luc"] and "chi_tiet" not in kq and kq["lenh"] == EKG.LENH_DO


def test_hop_thoai_cung_phien_da_ket_giu_gio_phat_hien_va_lenh(tep):
    cu = {"schema": EKG.SCHEMA, "ket_ghi": True, "phat_hien_epoch": 1797287000.0, "phat_hien_luc": "2026-12-15T05:23:20+07:00",
          "so_lan": 1, "nguon": "nhap", "chi_tiet": "0/25", "lenh_chay_lai": "python3 tools/nap_endnote_chu_de.py --ap-dung",
          "endnote_pid": PHIEN["pid"], "endnote_khoi_dong_epoch": PHIEN["khoi_dong_epoch"]}
    kq = EKG.danh_gia(trang_thai=cu, phien=PHIEN, hop_thoai=_ht())
    assert kq["trang_thai"] == "ket_ghi" and kq["nguyen_nhan"] == "thu_vien_chi_doc"
    assert kq["phat_hien_luc"] == cu["phat_hien_luc"] and kq["lenh"] == cu["lenh_chay_lai"]


def test_khong_do_duoc_hop_thoai_khi_endnote_chay_khong_bao_gio_la_khong_ket(tep):
    ht = EKG.do_hop_thoai(PHIEN, chay=_Chay("", ma=1, stderr="not allowed assistive access (-1719)"))
    kq = EKG.danh_gia(phien=PHIEN, hop_thoai=ht)
    assert kq["trang_thai"] == "khong_do_duoc" and "Trợ năng" in kq["mo_ta"]


def test_hop_thoai_da_dong_khong_giu_ket_va_khong_bo_qua_ket_do_luot_ghi(tep):
    dong = EKG.do_hop_thoai(PHIEN, chay=_Chay(_ra(CUA_SO_THU_VIEN)))
    assert EKG.danh_gia(phien=PHIEN, hop_thoai=dong)["trang_thai"] == "khong"  # 05:37: OK xong nhập được
    cu = {"schema": EKG.SCHEMA, "ket_ghi": True, "phat_hien_epoch": 1797287000.0, "phat_hien_luc": "05:23", "so_lan": 1,
          "nguon": "nhap", "chi_tiet": "0/25", "endnote_pid": PHIEN["pid"], "endnote_khoi_dong_epoch": PHIEN["khoi_dong_epoch"]}
    kq = EKG.danh_gia(trang_thai=cu, phien=PHIEN, hop_thoai=dong)
    assert kq["trang_thai"] == "ket_ghi" and kq["nguyen_nhan"] == "chua_ro"


def test_khong_do_khi_bi_tat_thi_trang_thai_cu_giu_nguyen(tep, cam_subprocess):
    kq = EKG.danh_gia(phien=PHIEN)
    assert kq["trang_thai"] == "khong" and kq["hop_thoai"]["do_duoc"] is None


# ── ⑤ cửa ghi ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_cua_ghi_chan_va_mang_cach_chua_hop_thoai():
    kq = EKG.danh_gia(phien=PHIEN, hop_thoai=_ht())
    with pytest.raises(KG.EndNoteDangKetGhi) as e:
        KG.kiem_ket_ghi(danh_gia=lambda: kq)
    assert e.value.nguyen_nhan == "thu_vien_chi_doc" and "Read-Only" in e.value.ngan
    for buoc in ("bấm OK", "OneDrive", "⌘Q"):
        assert buoc in e.value.cach_chua
    assert isinstance(e.value, KG.GiaoDichEndNoteTreo)


def test_cua_ghi_ket_do_luot_ghi_khong_co_cach_chua_rieng():
    with pytest.raises(KG.EndNoteDangKetGhi) as e:
        KG.kiem_ket_ghi(danh_gia=lambda: {"trang_thai": "ket_ghi", "mo_ta": "m", "phat_hien_luc": "18:58",
                                          "nguyen_nhan": "chua_ro", "hop_thoai": {"do_duoc": True, "mo": False}})
    assert e.value.cach_chua is None and "18:58" in e.value.ngan


class _EnMacCua(N.EndNoteMac):
    """`EndNoteMac` với `_truoc_khi_ghi` THẬT (đi qua cửa ghi) và `_chay` giả — đếm lệnh ghi."""

    def __init__(self, tmp_path: Path):
        self.thu_vien = tmp_path / "My EndNote Library.enl"
        self.ten, self.ung_dung = self.thu_vien.name, "EndNote 2025"
        self.so_lenh = 0

    def ten_cua_so(self):
        return []

    def _chay(self, than, *doi_so, **_k):
        self.so_lenh += 1
        return ""


def test_endnotemac_bo_luot_ghi_voi_cach_chua_cua_hop_thoai(tmp_path, monkeypatch):
    kq = EKG.danh_gia(phien=PHIEN, hop_thoai=_ht())

    class _Kg:
        @staticmethod
        def cho_phep_ghi(*a, **k):
            KG.kiem_ket_ghi(danh_gia=lambda: kq)

    monkeypatch.setattr(N, "nap_khoa_ghi", lambda: _Kg)
    en = _EnMacCua(tmp_path)
    with pytest.raises(N.EndNoteBoQuaGhi) as e:
        en.nhap(tmp_path / "a.xml")
    assert en.so_lenh == 0
    assert "Read-Only" in str(e.value) and "OneDrive" in str(e.value) and "bấm OK" in str(e.value)


# ── ⑥ giác quan ───────────────────────────────────────────────────────────────────────────────────────────────────────

def test_suc_khoe_va_hom_viec_bao_nguyen_nhan_uu_tien_0():
    kq = EKG.danh_gia(phien=PHIEN, hop_thoai=_ht())
    assert SK.danh_gia_ket_ghi(lambda: kq)["nguyen_nhan"] == "thu_vien_chi_doc"
    ra = TD.giac_quan_endnote(lambda: {"do_duoc": True, "canh_bao": [], "giao_dich_mo": {}, "ket_ghi": kq})
    assert ra[0][0] == 0 and ra[0][1] == "👤" and "CHỈ-ĐỌC" in ra[0][2] and "sync_safety_check.py" in ra[0][3]


def test_hom_viec_ket_chua_ro_giu_lenh_cu():
    kg = {"trang_thai": "ket_ghi", "nguyen_nhan": "chua_ro", "mo_ta": "KẸT GHI", "lenh": "L"}
    ra = TD.giac_quan_endnote(lambda: {"do_duoc": True, "canh_bao": [], "giao_dich_mo": {}, "ket_ghi": kg})
    assert ra[0][3] == "L"


def test_cli_bao_nguyen_nhan_va_ma_thoat(tep, monkeypatch, capsys):
    ht_mo = _ht()  # tính TRƯỚC khi vá `do_hop_thoai` (`_ht` gọi chính hàm ấy)
    khac = ("window", "AXDialog", "true", "", "Find Full Text is running", "Cancel")
    ht_khac = EKG.do_hop_thoai(PHIEN, chay=_Chay(_ra(khac, CUA_SO_THU_VIEN)))
    monkeypatch.setattr(EKG, "do_hop_thoai", lambda *a, **k: ht_mo)
    assert EKG.main([]) == 1
    ra = capsys.readouterr().out
    assert ra.startswith("🔴") and "CHỈ-ĐỌC" in ra and "Read-Only" in ra
    monkeypatch.setattr(EKG, "do_hop_thoai", lambda *a, **k: {"do_duoc": False, "ly_do": "thiếu quyền Trợ năng"})
    assert EKG.main([]) == 2 and capsys.readouterr().out.startswith("⚪")
    monkeypatch.setattr(EKG, "do_hop_thoai", lambda *a, **k: ht_khac)
    assert EKG.main([]) == 0
    ra = capsys.readouterr().out
    assert ra.startswith("🟢") and "ℹ" in ra and "Find Full Text" in ra


# ── ⑦ lượt chốt hồi quy cách ly phép đo sống ───────────────────────────────────────────────────────────────────────────

def test_chot_hoi_quy_tat_do_song_va_tra_lai_bien(monkeypatch, cam_subprocess):
    C = _nap("_chq_ht1215", "chot_hoi_quy_bai_hoc.py")
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setattr(EKG.sys, "platform", "darwin")
    monkeypatch.delenv(EKG.BIEN_TAT_HOP_THOAI, raising=False)
    with C.cach_ly_trang_thai_that():
        assert os.environ.get(EKG.BIEN_TAT_HOP_THOAI) == "0"
        kq = EKG.do_hop_thoai(PHIEN)
        assert kq["do_duoc"] is None and "cách ly" in kq["ly_do"]
    assert EKG.BIEN_TAT_HOP_THOAI not in os.environ


def test_chot_hoi_quy_bh190_xanh():
    C = _nap("_chq_bh190_ht1215", "chot_hoi_quy_bai_hoc.py")
    ok, ct = C.bh190_endnote_hop_thoai_database_read_only()
    assert ok, ct
