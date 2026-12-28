#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HỆ TỰ ĐỀ XUẤT VIỆC — đóng vòng meta: danh sách «nâng cấp tiếp theo» tự sinh (16/08/2026).

Vì sao: suốt các vòng «đề xuất để tôi chọn», danh sách việc luôn do NGƯỜI/agent
ngồi gom tay từ hàng chục bộ đếm. Các bộ đếm đã sống sẵn — mảnh thiếu là một chỗ
ĐỌC CHÚNG CÙNG LÚC và xếp hạng thành việc kèm LỆNH chạy ngay. Từ nay «hệ còn gì
để hoàn thiện?» có câu trả lời tự động, chạy được mỗi tối thứ Hai trong gói tuần
(cron "0 18 * * 1" — đổi từ sáng thứ Bảy ngày 17/08/2026).

Ba luật của bảng đề xuất — kế thừa toàn bộ bài học BH:
  1. Mỗi dòng phải có SỐ ĐO THẬT đứng sau (không đề xuất từ cảm giác).
  2. Việc thuộc thẩm quyền BÁC SĨ ghi rõ «👤» — máy không bao giờ tự làm nhóm đó.
  3. «Không còn gì» là kết quả hợp lệ và PHẢI in ra được — một bộ tự-đề-xuất
     không biết nói «đủ rồi» sẽ chế việc để tồn tại.

Dùng:  python3 tools/tu_de_xuat_viec.py [--gon]
Mã thoát: 0 luôn (bảng đề xuất là sản phẩm, không phải phán quyết).
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
import unicodedata
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
import importlib.util as _ilu_mea  # noqa: E402
_sp_mea = _ilu_mea.spec_from_file_location("_bst_tdxv", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst_mea = _ilu_mea.module_from_spec(_sp_mea)
_sp_mea.loader.exec_module(_bst_mea)
_GOC_MEA = _bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")
# Vá 14/09/2026 (workflow kiểm tra toàn diện): mục ⑥ trước đây hardcode
# "~/.ebm-venv/bin/python" (bố cục POSIX) để chạy study_readiness.py — trên
# Windows venv có bố cục "Scripts\python.exe", không có "bin/python", nên
# subprocess.run ném FileNotFoundError, bị _chay() bắt và trả CHUỖI RỖNG một
# cách IM LẶNG (không log, không cảnh báo). Hệ quả: mục ⑥ (nhắc bác sĩ về đề
# tài C1a — G0 chờ 5 cờ FINER, hoặc 0/4 cổng cứng có chữ ký) vĩnh viễn vắng
# mặt khỏi bảng đề xuất trên Windows — một trong hai máy chính bác sĩ dùng.
# Khuôn theo đúng VENV_PY đã dùng ở audit_ebm_system.py/upgrade_verify.py/
# chot_hoi_quy_bai_hoc.py — không phát minh cách mới.
VENV_PY = (
    Path.home() / ".ebm-venv" / "Scripts" / "python.exe"
    if os.name == "nt"
    else Path.home() / ".ebm-venv" / "bin" / "python"
)
DASH = _bst_mea.duong_goc("EBM-Dashboards", REPO) or (REPO / "EBM-Dashboards")


# Giác quan CHẾT (T4-08, 20/09/2026): `_chay` trả chuỗi RỖNG khi công cụ không chạy được và các regex phía trên
# không khớp chuỗi rỗng ⇒ không dòng nào được thêm ⇒ cuối bảng in «🟢 KHÔNG CÒN VIỆC NÀO» — sự im lặng của một cảm
# biến hỏng bị đọc thành «đủ rồi». Nay mỗi lệnh chạy hỏng (không khởi động được / quá giờ / traceback) được GHI
# NHẬN, và bảng không bao giờ in xanh khi còn giác quan không đo được.
# 08/12/2026 (YC-21): vài giác quan CHỈ ĐỌC chậm được chạy TRƯỚC, song song (`_chay_truoc`/`_co_the_chay_truoc`). Ghi chép của luồng
# chạy trước (giác quan chết, ⓘ, ⚪, số lệnh) vào BỘ ĐỆM RIÊNG của luồng và được phát lại ĐÚNG CHỖ gọi tuần tự cũ ⇒ thứ tự
# dòng và số đếm y như chạy tuần tự; không luồng nào ghi thẳng vào danh sách chung.
_LUONG = threading.local()


class _DemTheoLuong(dict):
    """Bộ đếm `_SO_GIAC_QUAN`: trong luồng chạy trước, khoá «chay» đọc/ghi bộ đếm riêng của luồng (`_LUONG.dem`)."""

    def __getitem__(self, k):
        dem = getattr(_LUONG, "dem", None)
        if dem is not None and k == "chay":
            return dem[0]
        return super().__getitem__(k)

    def __setitem__(self, k, v):
        dem = getattr(_LUONG, "dem", None)
        if dem is not None and k == "chay":
            dem[0] = v
            return
        super().__setitem__(k, v)


class _DanhSachTheoLuong(list):
    """Danh sách ghi chép chung: trong luồng chạy trước, mọi thao tác ghi/đọc phần tử đi vào bộ đệm riêng của luồng."""

    def __init__(self, ten: str):
        super().__init__()
        self.ten = ten

    def _dich(self) -> list | None:
        bo_dem = getattr(_LUONG, "bo_dem", None)
        return None if bo_dem is None else bo_dem.setdefault(self.ten, [])

    def append(self, x):
        d = self._dich()
        d.append(x) if d is not None else super().append(x)

    def extend(self, xs):
        d = self._dich()
        d.extend(xs) if d is not None else super().extend(xs)

    def __iadd__(self, xs):
        self.extend(xs)
        return self

    def __getitem__(self, i):
        d = self._dich()
        return d[i] if d is not None else super().__getitem__(i)

    def __setitem__(self, i, v):
        d = self._dich()
        d.__setitem__(i, v) if d is not None else super().__setitem__(i, v)

    def __len__(self):
        d = self._dich()
        return len(d) if d is not None else super().__len__()


_SO_GIAC_QUAN = _DemTheoLuong({"chay": 0})
HAN_BAN_SAO_OBSIDIAN_CU_GIO = 48  # bản sao Obsidian cũ quá ngần này giờ mà vẫn cũ ⇒ lượt nền không làm mới được
HAN_DOI_CHIEU_BA_NOI_CU_GIO = 48  # ảnh chụp «đối chiếu ba nơi» cũ quá ngần này giờ ⇒ lượt nền không làm mới được
_GIAC_QUAN_CHET: list[str] = _DanhSachTheoLuong("chet")
# Dòng THÔNG TIN (ⓘ) — sự kiện đã qua, không còn việc: in riêng, KHÔNG tính vào danh sách việc (để «🟢 không còn việc» vẫn in được).
_THONG_TIN: list[str] = _DanhSachTheoLuong("thong_tin")
# Mục CHƯA ĐO ĐƯỢC (⚪, 14/11/2026, sau thẩm định #356): giác quan CHẠY ĐƯỢC nhưng một phần tử của nó không đo được — vd một
# tác vụ lịch nền trước mốc dấu vết, một kỳ có dòng KẾT THÚC mà không đọc được mã. Khác giác quan CHẾT (cả công cụ hỏng) nên KHÔNG
# trừ vào «Giác quan đo được X/Y»; nhưng như giác quan chết, còn mục ⚪ thì bảng và hòm việc KHÔNG BAO GIỜ nói «🟢 không còn việc»
# (BH08: «không đo được» không phải «ổn»). Trước đó `khong_do_duoc` của cảm biến lịch nền bị bỏ rơi ⇒ im lặng như xanh.
_CHUA_DO: list[str] = _DanhSachTheoLuong("chua_do")


def _dong_kiem_ke_gradeby(out: str) -> str | None:
    """Dòng ⓘ kiểm kê quý gradeBy từ đầu ra `kiem_phan_hang.py`; None khi 0 item hoặc không đọc được số.

    Bác sĩ chấp nhận là khoảng trống đã biết (03/10/2026, «5b») nên đây là THÔNG TIN, không phải việc 👤.
    Không đọc được số (công cụ hỏng) ⇒ None; giác quan chết đã được `_chay` ghi nhận riêng."""
    m = re.search(r"(\d+) CHƯA khai `gradeBy` \((\d+)", out or "")
    if not m or not int(m.group(1)):
        return None
    return (f"Kiểm kê quý gradeBy: {m.group(1)} item chưa khai ({m.group(2)} đang apply) — KHOẢNG TRỐNG ĐÃ BIẾT, "
            "bác sĩ chấp nhận 03/10/2026; 'na' là trung thực, số tự giảm khi cập nhật chủ đề "
            "(xem: python3 tools/de_xuat_gradeby.py)")


def _ghi_chet(lenh: list[str], ly_do: str) -> None:
    ten = " ".join(str(x) for x in lenh[1:3])[:70] or str(lenh[0])
    _GIAC_QUAN_CHET.append(f"{ten} ({ly_do})")


def _chay_co_bo_dem(ham, *a, **k) -> tuple[tuple[str, object], dict[str, list], int]:
    """Chạy `ham` trong luồng hiện tại với bộ đệm ghi chép MỚI; trả ((«ok»|«loi», kết quả|ngoại lệ), bộ đệm, số lệnh)."""
    cu_bd, cu_dem = getattr(_LUONG, "bo_dem", None), getattr(_LUONG, "dem", None)
    _LUONG.bo_dem, _LUONG.dem = {}, [0]
    try:
        try:
            kq: tuple[str, object] = ("ok", ham(*a, **k))
        except Exception as exc:  # noqa: BLE001 — chuyển nguyên ngoại lệ về chỗ gọi tuần tự (nơi tiêu thụ ném lại)
            kq = ("loi", exc)
        return kq, _LUONG.bo_dem, _LUONG.dem[0]
    finally:
        _LUONG.bo_dem, _LUONG.dem = cu_bd, cu_dem


def _phat_lai(bo_dem: dict[str, list], dem: int) -> None:
    """Phát lại ghi chép của một lượt có bộ đệm vào ngữ cảnh hiện tại (danh sách chung, hoặc bộ đệm của luồng gọi)."""
    for ds in (_GIAC_QUAN_CHET, _THONG_TIN, _CHUA_DO):
        ten = getattr(ds, "ten", None)
        if ten and bo_dem.get(ten):
            ds.extend(bo_dem[ten])
    if dem:
        _SO_GIAC_QUAN["chay"] += dem


def _song_song(ham, cac_dau_vao: list, so_luong: int) -> list:
    """`[ham(x) for x in cac_dau_vao]` chạy song song (`so_luong` luồng) — ghi chép phát lại THEO THỨ TỰ đầu vào; ngoại lệ ném
    lại ở đúng phần tử đầu tiên lỗi (ghi chép các phần tử trước nó đã phát lại), như vòng lặp tuần tự."""
    if not cac_dau_vao:
        return []
    with ThreadPoolExecutor(max_workers=max(1, min(so_luong, len(cac_dau_vao)))) as ex:
        lo = list(ex.map(lambda x: _chay_co_bo_dem(ham, x), cac_dau_vao))
    ra = []
    for (loai, gia_tri), bo_dem, dem in lo:
        _phat_lai(bo_dem, dem)
        if loai == "loi":
            raise gia_tri  # type: ignore[misc]
        ra.append(gia_tri)
    return ra


_EX_TRUOC: ThreadPoolExecutor | None = None
_TRUOC: dict = {}   # hàm gốc → [((đối số, từ khoá), tương lai)] — chỉ luồng chính tiêu thụ
_KHOA_TRUOC = threading.Lock()
_LUONG_TRUOC = 6


def _co_the_chay_truoc(ham=None, *, tham_so_ra: tuple[int, ...] = ()):
    """Bọc một giác quan CHỈ ĐỌC để `main` gọi Y NGUYÊN như cũ mà nhận kết quả đã chạy trước ở luồng nền (nếu có lời đặt
    trước cùng đối số) — dòng thi hành trong main không đổi (luật «khớp dòng thi hành»), các chốt soi dòng gọi vẫn đúng.

    `tham_so_ra`: vị trí đối số là dict ĐẦU RA (hàm ghi chi tiết vào đó) — bỏ khỏi phép so đối số; khi trúng thì chép nội
    dung dict của lượt chạy trước sang dict của chỗ gọi. Gọi từ luồng có bộ đệm (luồng chạy trước, luồng `_song_song`) thì
    KHÔNG tiêu thụ — chạy thẳng, nên không luồng nào phải đợi một việc còn xếp hàng sau chính nó."""
    def boc_ngoai(f):
        def boc(*a, **k):
            if getattr(_LUONG, "bo_dem", None) is None:
                trung = _tieu_thu_truoc(f, a, k, tham_so_ra)
                if trung is not None:
                    return trung[0]
            return f(*a, **k)
        boc.__wrapped__ = f
        boc.__name__, boc.__qualname__, boc.__doc__ = f.__name__, f.__qualname__, f.__doc__
        boc.__module__ = f.__module__
        boc._tham_so_ra = tham_so_ra
        return boc
    return boc_ngoai(ham) if ham is not None else boc_ngoai


def _bo_ra(a: tuple, tham_so_ra: tuple[int, ...]) -> tuple:
    return tuple(None if i in tham_so_ra else x for i, x in enumerate(a))


def _tieu_thu_truoc(f, a: tuple, k: dict, tham_so_ra: tuple[int, ...]):
    """(kết quả,) của lời đặt trước khớp hàm + đối số, đã phát lại ghi chép ĐÚNG CHỖ gọi; None khi không có lời nào khớp."""
    with _KHOA_TRUOC:
        ds = _TRUOC.get(f) or []
        for i, ((a0, k0), tuong_lai) in enumerate(ds):
            if (_bo_ra(a0, tham_so_ra), k0) == (_bo_ra(a, tham_so_ra), k):
                del ds[i]
                break
        else:
            return None
    (loai, gia_tri), bo_dem, dem = tuong_lai.result()
    for vt in tham_so_ra:
        if vt < len(a) and isinstance(a[vt], dict) and isinstance(a0[vt], dict):
            a[vt].update(a0[vt])
    _phat_lai(bo_dem, dem)
    if loai == "loi":
        raise gia_tri  # type: ignore[misc]
    return (gia_tri,)


def _chay_truoc(ham, *a, **k) -> bool:
    """Đặt trước MỘT giác quan chỉ đọc chạy ngay ở luồng nền. Chỉ nhận hàm đã bọc `_co_the_chay_truoc` (hàm thay thế lúc
    kiểm thử ⇒ bỏ qua, main gọi thẳng như cũ). Trả True khi đã đặt."""
    global _EX_TRUOC
    f = getattr(ham, "__wrapped__", None)
    if f is None or not hasattr(ham, "_tham_so_ra"):
        return False
    with _KHOA_TRUOC:
        if _EX_TRUOC is None:
            _EX_TRUOC = ThreadPoolExecutor(max_workers=_LUONG_TRUOC, thread_name_prefix="giac-quan-truoc")
        _TRUOC.setdefault(f, []).append(((a, k), _EX_TRUOC.submit(_chay_co_bo_dem, f, *a, **k)))
    return True


def _dong_chay_truoc() -> None:
    """Huỷ việc đặt trước chưa bắt đầu, đợi việc đang chạy dở (không để luồng nền chạy tiếp sau main) — gọi khi main kết
    thúc. Lượt thật: mọi việc đã xong từ lâu nên không tốn thêm thời gian."""
    global _EX_TRUOC
    with _KHOA_TRUOC:
        _TRUOC.clear()
        ex, _EX_TRUOC = _EX_TRUOC, None
    if ex is not None:
        ex.shutdown(wait=True, cancel_futures=True)


def so_cong_cung_chua_ky(out: str) -> str | None:
    """Số cổng cứng (n) khi study_readiness báo «chữ ký thật: 0/<n>» — tức CHƯA cổng cứng nào có chữ ký; None nếu không.

    Chỉ khớp ĐÚNG cụm «chữ ký thật: 0/<n>» (bản cũ in «…: 0/4», bản 04/10/2026 in «…: 0/6») — không dò chuỗi «0/4» trơn,
    vì ngày tháng («10/4», «20/4») trong đầu ra sẽ bật nhầm dòng nhắc."""
    m = re.search(r"chữ ký thật: 0/(\d+)\b", out or "")
    return m.group(1) if m else None


C1A = "hai-long-benh-nhan-C1a-BVQY175"


@_co_the_chay_truoc
def khau_can_hoan_thien(goc_mea: Path, ma: str, giay: int = 180) -> tuple[str, str | None] | None:
    """Khâu CẦN HOÀN THIỆN của đề tài theo `medical-ebm-automation/tools/buoc_dang_mo.py --json` (chỉ ĐỌC exports, ~9 s)
    + mã CAPA nếu khâu đó đang MỞ CÓ KIỂM SOÁT. Đây là phép đo DUY NHẤT của thứ tự khâu mà governor, `approve_gate.py`
    và `nguyen_tac_cong thong-bao` cùng dùng — hòm việc không tự suy «bước tiếp» từ số chữ ký.
    Công cụ vắng · mã thoát 3 · JSON hỏng/sai khuôn ⇒ None (không đo được) và ghi giác quan chết — nơi gọi giữ hành vi cũ."""
    nhan = ["", f"khâu đang mở {ma}"]
    cong_cu = goc_mea / "tools" / "buoc_dang_mo.py"
    if not cong_cu.is_file():
        _ghi_chet(nhan, "repo y khoa chưa có buoc_dang_mo.py")
        return None
    py = str(VENV_PY) if VENV_PY.is_file() else sys.executable
    _SO_GIAC_QUAN["chay"] += 1
    try:
        r = subprocess.run([py, "-B", str(cong_cu), "--study", ma, "--json"], capture_output=True, text=True,
                           timeout=giay, cwd=goc_mea, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        _ghi_chet(nhan, f"quá {giay}s")
        return None
    except (OSError, subprocess.SubprocessError):
        _ghi_chet(nhan, "không chạy được")
        return None
    try:
        kq = json.loads(r.stdout or "") if r.returncode != 3 else None
    except ValueError:
        kq = None
    khau = kq.get("khau_can_hoan_thien") if isinstance(kq, dict) and kq.get("schema") == "buoc_dang_mo/v1" else None
    if not isinstance(khau, str) or not re.fullmatch(r"G\d{1,2}", khau):
        _ghi_chet(nhan, f"mã thoát {r.returncode}, đầu ra không đọc được")
        return None
    capa = next((c.get("mo_boi_capa") for c in kq.get("cong") or []
                 if isinstance(c, dict) and c.get("gate") == khau), None)
    return khau, (capa if isinstance(capa, str) and capa else None)


def noi_dung_word(tep: Path) -> object:
    """Nội dung so được của một tệp .docx: {tên thành phần: SHA-256}, bỏ qua giờ nén của zip và giờ tạo/sửa ở core.xml.

    23/12/2026: đề cương C1a trong gói nộp trùng bản hiện hành từng thành phần (0 dòng chữ khác) mà hòm việc vẫn báo KHÁC,
    vì trước đây băm cả tệp — .docx là zip, dựng lại lúc khác là đổi byte. Tệp không phải zip ⇒ trả nguyên byte."""
    du_lieu = tep.read_bytes()
    try:
        with zipfile.ZipFile(io.BytesIO(du_lieu)) as z:
            phan = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
    except zipfile.BadZipFile:
        return du_lieu
    if "docProps/core.xml" in phan:
        phan["docProps/core.xml"] = re.sub(rb"<dcterms:(created|modified)\b[^>]*>[^<]*</dcterms:\1>", b"",
                                           phan["docProps/core.xml"])
    return {t: hashlib.sha256(d).hexdigest() for t, d in phan.items()}


def goi_nop_irb(goc_mea: Path, ma: str) -> tuple[str | None, str | None]:
    """Gói nộp Hội đồng Đạo đức HIỆN HÀNH của một đề tài: (đường dẫn tương đối từ repo y khoa, cảnh báo | None).

    22/12/2026: dòng việc C1a viết cứng tên bộ hồ sơ ngày 03/10, trong khi đề cương và biểu mẫu đã dựng lại nhiều lần
    (bộ cũ còn ghi «không dùng hồ sơ bệnh án», trái đề cương hiện hành) — bác sĩ mở theo dòng đó là nộp nhầm bản cũ.
    Nay tìm trên đĩa, theo thứ tự: thư mục `ho_so_hdd/ban_nop_<YYYYMMDD>/` MỚI NHẤT có tệp Quyển 2 → danh mục
    `ho_so_hdd/DANH_MUC_HO_SO_HDD_<mã>.md` → không có (None). KHÔNG bao giờ lùi về bộ có tên ngày cố định.
    Cảnh báo khi đề cương Word nằm trong gói KHÁC NỘI DUNG đề cương nộp hiện hành: gói dựng từ bản khác, nộp lúc này là
    Quyển 1 và nguồn lệch nhau. Không đọc được một trong hai tệp ⇒ nói «chưa đối chiếu được», không im lặng."""
    goc = goc_mea / "exports" / ma
    hdd = goc / "ho_so_hdd"
    ds = sorted((d for d in hdd.glob("ban_nop_*") if re.fullmatch(r"ban_nop_\d{8}", d.name)
                 and any(d.glob("Quyen-2_*.pdf"))), key=lambda d: d.name) if hdd.is_dir() else []
    if not ds:
        dm = hdd / f"DANH_MUC_HO_SO_HDD_{ma}.md"
        return (str(dm.relative_to(goc_mea).as_posix()), "chưa có thư mục gói nộp ban_nop_<ngày>") if dm.is_file() \
            else (None, None)
    goi = ds[-1]
    dai_dien = sorted(goi.glob("Quyen-2_*.pdf"))[0]
    ten = f"DE_CUONG_NOP_HOI_DONG_{ma}.docx"
    try:
        lech = noi_dung_word(goi / "word" / ten) != noi_dung_word(goc / ten)
    except OSError:
        canh = "chưa đối chiếu được đề cương trong gói với đề cương hiện hành (thiếu tệp Word)"
    else:
        canh = ("đề cương trong gói KHÁC bản hiện hành trong kho — gộp PR đề cương đang chờ hoặc dựng lại gói TRƯỚC khi "
                "nộp" if lech else None)
    return str(dai_dien.relative_to(goc_mea).as_posix()), canh


def viec_cong_cung_c1a(so_cc: str, khau: tuple[str, str | None] | None, goc_mea: Path | None = None
                       ) -> tuple[int, str, str, str]:
    """Dòng hòm việc khi C1a chưa có chữ ký cổng cứng nào (03/12/2026).

    Sự cố: bảng 03/12 19:51 đặt ở ưu tiên 1 dòng 👤 «bước tiếp là hồ sơ G2 nộp IRB thật» trong khi `buoc_dang_mo` đo khâu
    cần hoàn thiện của C1a là G0, đang MỞ CÓ KIỂM SOÁT bởi CAPA-20261203-01 (trích dẫn khâu trước) — nộp IRB lúc này là
    nộp đề cương đang sửa. Khâu cần hoàn thiện đứng TRƯỚC G2 ⇒ ⏳ (🤖 ưu tiên 3): G2 chỉ trình trên đề cương đã khoá lại.
    Khâu là G2 hoặc sau, hay không đo được (None) ⇒ giữ dòng 👤 cũ (thận trọng: không giấu việc của bác sĩ)."""
    if khau and int(khau[0][1:]) < 2:
        g, capa = khau
        mo = f" (đang MỞ CÓ KIỂM SOÁT bởi {capa})" if capa else ""
        return (3, "🤖", f"C1a: 0/{so_cc} cổng cứng có chữ ký — ⏳ hồ sơ G2 nộp IRB chưa tới lượt: khâu cần hoàn thiện là "
                         f"{g}{mo}; G2 chỉ trình trên đề cương đã khoá lại {g}",
                f"cd medical-ebm-automation && python3 tools/buoc_dang_mo.py --study {C1A}")
    # 01/12/2026 (NTD-00 «đủ thông tin»): căn cứ trỏ ĐÚNG gói nộp IRB hiện hành, đường dẫn đầy đủ mở được — bản cũ trỏ
    # hồ sơ khởi động tháng 8 (rút gọn, không phải gói G2). 22/12/2026: tìm gói trên đĩa thay tên bộ viết cứng.
    tep, canh = goi_nop_irb(goc_mea or _GOC_MEA, C1A)
    xem = f"xem medical-ebm-automation/{tep}" if tep else (
        f"chưa có gói nộp — dựng: cd medical-ebm-automation && python3 tools/ho_so_hdd_bvqy175.py dung --study {C1A} "
        "--quy-trinh ca_hai --ghi")
    return (1, "👤", f"C1a: 0/{so_cc} cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật",
            xem + (f" (⚠ {canh})" if canh else "")
            + f" · đo lại: cd medical-ebm-automation && python3 tools/hoi_dong_cong.py trach-nhiem --study {C1A} --gate G2")


HUONG_DAN_G0_C1A = "HUONG_DAN_PI_CHOT_G3_G4_G10_20261017.md"


def viec_g0_c1a(khau: tuple[str, str | None] | None, goc_mea: Path, goc: Path = REPO
                ) -> tuple[int, str, str, str] | None:
    """Dòng hòm việc khi study_readiness báo G0 của C1a «CHƯA được bác sĩ chốt» (05/12/2026 — kiểm toán, việc M3).

    Sự cố: dòng cũ viết cứng 👤 «G0 chờ PI chốt — một cú đúp» với căn cứ là đường dẫn KHUÔN ngoặc nhọn tới
    HUONG_DAN_…_20261017.md (khuôn không mở được — NTD-00 «đủ thông tin» chấm thiếu căn cứ) và không nhìn khâu
    đang mở: từ 03/12 G0 của C1a đang MỞ CÓ KIỂM SOÁT bởi CAPA-20261203-01 — chốt lúc này là chốt bản đang sửa.
    Nay lấy khâu từ `buoc_dang_mo` (`khau` của `khau_can_hoan_thien`):
      • G0 mở bởi CAPA ⇒ 🤖: hệ sửa tại nguồn theo CAPA, kiểm bằng chốt G0, khoá lại phiên bản mới (P-13); PI chốt lại
        G0 trên phiên bản mới khi hệ xong (NGUYÊN TẮC TỔNG (a), NTD-02 «máy làm xong phần mình trước khi trình»);
      • G0 là khâu cần hoàn thiện, không CAPA ⇒ 👤 (TQ-01 chốt đề tài) với ĐƯỜNG DẪN THẬT tới nút và hướng dẫn — chỉ
        nêu tệp có thật trên đĩa;
      • khâu cần hoàn thiện ở SAU G0 ⇒ hai phép đo lệch nhau ⇒ None + ⚪ «chưa đo được» (không báo đỏ giả, không im);
      • không đo được khâu (None) ⇒ giữ 👤 (thận trọng: không giấu việc của bác sĩ), căn cứ vẫn chỉ gồm tệp có thật."""
    lenh_do = f"cd medical-ebm-automation && python3 tools/buoc_dang_mo.py --study {C1A}"
    if khau and khau[0] != "G0":
        _CHUA_DO.append(f"C1a: study_readiness báo G0 «CHƯA được bác sĩ chốt» mà buoc_dang_mo đo khâu cần hoàn thiện là "
                        f"{khau[0]} — hai phép đo lệch, chưa kết luận; đo lại: {lenh_do}")
        return None
    if khau and khau[1]:
        return (2, "🤖", f"C1a: G0 đang MỞ CÓ KIỂM SOÁT bởi {khau[1]} — hệ sửa tại nguồn theo CAPA, kiểm bằng chốt G0 và "
                         "khoá lại phiên bản mới (P-13); PI chốt lại G0 (FINER · tính mới · ICTRP · PICO) trên phiên "
                         "bản mới khi hệ xong",
                f"{lenh_do} · cd medical-ebm-automation && python3 tools/capa.py xem {khau[1]} --study {C1A}")
    can_cu = []
    nut = [t for t in ("Chot G0 C1a.command", "Chot G0 C1a.ps1") if (goc / t).is_file()]
    if nut:
        can_cu.append("mở «" + "» (Mac) / «".join(nut) + ("» (Windows)" if len(nut) > 1 else "»"))
    hd = goc_mea / "exports" / C1A / HUONG_DAN_G0_C1A
    if hd.is_file():
        can_cu.append(f"hướng dẫn: medical-ebm-automation/exports/{C1A}/{HUONG_DAN_G0_C1A} BƯỚC 0b")
    can_cu.append(f"đo lại: {lenh_do}; xong nhắn Claude «ghi biên bản xử lý G0»")
    return (1, "👤", "C1a: G0 chờ PI chốt (FINER · tính mới · ICTRP · PICO)" + (" — một cú đúp" if nut else ""),
            " — ".join(can_cu))


@_co_the_chay_truoc
def _chay(lenh: list[str], giay: int = 120, cwd: Path | None = None) -> str:
    _SO_GIAC_QUAN["chay"] += 1
    try:
        # encoding tường minh: Windows mặc định cp1252 → thread đọc output chết
        # UnicodeDecodeError với tiếng Việt/UTF-8 (lớp lỗi đã ghi ở CLAUDE.md)
        r = subprocess.run(lenh, capture_output=True, text=True, timeout=giay,
                           cwd=cwd or REPO, encoding="utf-8", errors="replace")
        ra = (r.stdout or "") + (r.stderr or "")
        if "Traceback (most recent call last)" in ra:
            _ghi_chet(lenh, "công cụ văng traceback")
        return ra
    except subprocess.TimeoutExpired:
        _ghi_chet(lenh, f"quá {giay}s")
        return ""
    except (OSError, subprocess.SubprocessError):
        _ghi_chet(lenh, "không chạy được")
        return ""


def _owner_repo_tu_remote(duong_repo: Path) -> str:
    """«owner/repo» suy từ `git remote get-url origin` — chấp nhận https/ssh/URL proxy cục bộ
    (phiên Cloud trỏ `http://…@127.0.0.1:…/git/owner/repo`). Không suy được ⇒ chuỗi rỗng."""
    try:
        r = subprocess.run(["git", "-C", str(duong_repo), "remote", "get-url", "origin"],
                           capture_output=True, text=True, timeout=10, encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError):
        return ""
    m = re.search(r"([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", (r.stdout or "").strip())
    return f"{m.group(1)}/{m.group(2)}" if m else ""


# Tên nhánh hợp lệ để đưa vào truy vấn (không khoảng trắng/ký tự lạ) — chặn đầu ra lỗi của gh/API
# bị đọc nhầm thành tên nhánh.
_TEN_NHANH_HOP_LE = re.compile(r"[\w.][\w./-]*")


def _nhanh_khai_bao(duong_repo: Path) -> str:
    """Nấc lùi CUỐI: nhánh chính khai báo theo CLAUDE.md — MỘT nguồn duy nhất là
    `kiem_cay_lam_viec.NHANH_CHINH` (khoá theo tên repo suy từ remote, lùi về tên thư mục)."""
    try:
        sp = _ilu_mea.spec_from_file_location(
            "_kcl_tdxv", Path(__file__).resolve().parent / "kiem_cay_lam_viec.py")
        kcl = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(kcl)
        bang = dict(kcl.NHANH_CHINH)
    except Exception:  # noqa: BLE001 — thiếu nguồn khai báo ⇒ không có nấc lùi, không đoán
        return ""
    ten = _owner_repo_tu_remote(duong_repo).split("/")[-1] or duong_repo.resolve().name
    return bang.get(ten, "")


# Sự kiện tạo run TRÊN NHÁNH MẶC ĐỊNH — workflow có một trong hai thì cảm biến CI phải canh.
_SU_KIEN_NHANH_MAC_DINH = frozenset({"push", "schedule"})
# Phán quyết của run đã hoàn tất mà là LỖI THẬT (ưu tiên 0). `startup_failure` = workflow hỏng ngay từ đầu (YAML sai,
# quyền thiếu) — đúng loại đỏ mà không ai thấy nếu chỉ đọc «failure». `cancelled` không vào đây: hàng đợi tự huỷ run
# cũ khi có run mới là chuyện thường.
_KET_LUAN_DO = frozenset({"failure", "timed_out", "startup_failure"})
# Lượt bị hàng đợi tự huỷ (`cancelled` — concurrency huỷ lượt cũ khi có lượt mới) KHÔNG phải phán quyết về mã: đọc lượt
# hoàn tất GẦN NHẤT không bị huỷ trong `_SO_RUN_XET` lượt. Đo 29/11/2026: offline-ci repo y khoa có 2 lượt bị huỷ
# (12:04, 12:20) xen giữa hai lượt xanh ⇒ cảm biến đọc đúng lượt huỷ và báo «chưa đọc được phán quyết» dù lượt xanh
# ngay trước đó vẫn là phán quyết mới nhất. Cả loạt đều bị huỷ ⇒ trả lượt đầu («cancelled» ⇒ 🟡, KHÔNG BAO GIỜ xanh).
_SO_RUN_XET = 10
_JQ_RUN_CO_PHAN_QUYET = '((map(select(.conclusion != "cancelled")) | .[0]) // .[0]) | .conclusion + " " + .headBranch'


def chon_run_co_phan_quyet(runs: list[dict]) -> dict | None:
    """Lượt đầu tiên (mới nhất) không bị huỷ; cả loạt bị huỷ ⇒ lượt đầu; rỗng ⇒ None — cùng luật `_JQ_RUN_CO_PHAN_QUYET`."""
    return next((r for r in runs if r.get("conclusion") != "cancelled"), runs[0] if runs else None)
_KHOA_ON_RE = re.compile(r"""^(?:on|"on"|'on'|true)\s*:\s*(.*?)\s*(?:#.*)?$""")
_KHOA_CON_RE = re.compile(r"^(\s+)([A-Za-z_][A-Za-z0-9_-]*)\s*:")


def kich_hoat_workflow(van_ban: str) -> set[str]:
    """Tập sự kiện khai ở khoá `on:` của một workflow GitHub Actions — đọc chữ, KHÔNG cần PyYAML.

    Công cụ chạy bằng `python3` hệ thống (có thể thiếu PyYAML), nên đọc ba dạng hay gặp: `on: push` ·
    `on: [push, pull_request]` · khối nhiều dòng (chỉ lấy khoá CẤP MỘT dưới `on:` — `branches:` lồng bên trong
    không phải sự kiện). Không thấy khoá `on:` hoặc khối rỗng ⇒ tập rỗng (bên gọi coi là «không rõ» và VẪN canh).
    """
    dong = van_ban.splitlines()
    for i, d in enumerate(dong):
        m = _KHOA_ON_RE.match(d)
        if not m:
            continue
        sau = m.group(1)
        if sau:
            return {x.strip().strip("\"'") for x in sau.strip("[]").split(",") if x.strip()}
        ra: set[str] = set()
        thut_cap_mot = None
        for d2 in dong[i + 1:]:
            if not d2.strip() or d2.lstrip().startswith("#"):
                continue
            if not d2[0].isspace():
                break                                    # hết khối `on:`
            m2 = _KHOA_CON_RE.match(d2)
            if not m2:
                continue
            thut = len(m2.group(1))
            if thut_cap_mot is None:
                thut_cap_mot = thut
            if thut == thut_cap_mot:
                ra.add(m2.group(2))
        return ra
    return set()


def workflow_can_canh(duong_repo: Path) -> tuple[list[str], list[str]]:
    """(workflow PHẢI canh, workflow không có run trên nhánh mặc định) của một repo — TỰ DÒ `.github/workflows/`.

    Vì sao (29/11/2026): cảm biến CI từng viết cứng MỘT workflow mỗi repo (`offline-ci.yml`, `kiem-tinh-da-nen.yml`).
    Đo cùng ngày: repo có 5 workflow, 3 chạy theo lịch không ai canh — giả lập 30 kịch bản thiết kế
    (`gia-lap-16.yml`) đỏ 5 đêm liền 25→29/11, giám sát tuần (`giam-sat-dinh-ky.yml`) đỏ 23/11 (và 3 tuần liền
    26/10→02/11), hòm việc không có dòng nào; lỗi chỉ được vá vì phiên khác tình cờ gặp. Thêm workflow mới thì cảm
    biến tự thấy — không còn danh sách cứng để quên cập nhật.
    Workflow chỉ có `pull_request`/`workflow_dispatch` không tạo run trên nhánh mặc định ⇒ trả ở danh sách thứ hai
    (bên gọi in thông tin, không báo «không đo được» mỗi lượt). Không đọc được tệp hoặc không thấy `on:` ⇒ vẫn canh
    (đọc CI là cách duy nhất biết workflow có chạy không — không im lặng bỏ qua).
    """
    thu_muc = duong_repo / ".github" / "workflows"
    if not thu_muc.is_dir():
        return [], []
    canh: list[str] = []
    bo: list[str] = []
    for p in sorted([*thu_muc.glob("*.yml"), *thu_muc.glob("*.yaml")], key=lambda x: x.name):
        try:
            kh = kich_hoat_workflow(p.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            kh = set()
        (canh if (not kh or kh & _SU_KIEN_NHANH_MAC_DINH) else bo).append(p.name)
    return canh, bo


def dong_cho_vao_nhom(cho: list[dict]) -> list[tuple[int, str, str, str]]:
    """Dòng 🛎 «bản ghi EndNote chờ đưa vào nhóm» — GỘP khi ≥ 2 nhóm (21/12/2026, D1). Thuần.

    Vì sao: hòm việc 21/12 có 5 dòng gần như giống hệt «1 bản ghi EndNote chờ đưa vào nhóm «…»» chiếm 5/34 dòng, đẩy việc khác xuống.
    Cùng một thao tác (một phiên Claude làm qua menu EndNote cho cả hàng chờ) ⇒ một dòng, liệt kê tên nhóm rút gọn; lệnh không tên
    nhóm in cả hàng chờ. Một nhóm ⇒ giữ dòng cũ (có tên nhóm trong lệnh để EndNote hiện đúng các bài)."""
    cho = [n for n in cho if isinstance(n, dict) and n.get("ten")]
    if not cho:
        return []
    if len(cho) == 1:
        n = cho[0]
        return [(2, "🛎", f"{len(n.get('rec') or [])} bản ghi EndNote chờ đưa vào nhóm «{n['ten'][:70]}» — phiên Claude làm qua menu "
                 "EndNote (Groups › Add References To), hoặc bác sĩ kéo tay",
                 f"python3 tools/nap_endnote_chu_de.py --cho-vao-nhom \"{n['ten']}\"")]
    tong = sum(len(n.get("rec") or []) for n in cho)
    ten = " · ".join(f"«{n['ten'][:40]}…»" if len(n["ten"]) > 40 else f"«{n['ten']}»" for n in cho[:3])
    them = f" +{len(cho) - 3} nhóm" if len(cho) > 3 else ""
    return [(2, "🛎", f"{tong} bản ghi EndNote chờ đưa vào {len(cho)} nhóm đã có ({ten}{them}) — MỘT phiên Claude làm cả hàng chờ "
             "qua menu EndNote (Groups › Add References To), hoặc bác sĩ kéo tay",
             "python3 tools/nap_endnote_chu_de.py --cho-vao-nhom")]


def dong_xung_dot_vault(xd: list[dict]) -> tuple[int, str, str, str]:
    """Dòng 👤 cho bản xung đột OneDrive trong vault, KÈM thao tác người (21/12/2026). Thuần.

    Vì sao: dòng cũ chỉ nói «hệ CHỈ liệt kê» ⇒ cổng NTD-00 sinh thêm dòng 🤖 «hoàn thiện gói duyệt — thiếu thao tác cần người» mỗi
    phiên, và bác sĩ không biết phải làm gì. Đo 21/12: cả 2 bản là `.obsidian/workspace-<máy Windows>.json` — trạng thái bố cục tab
    do OneDrive tách khi hai máy cùng mở vault; tệp gốc `workspace.json` mới hơn. Loại đó vô hại: bỏ vào Thùng rác không mất nội dung.
    Bản xung đột của GHI CHÚ thì khác: phải so nội dung với tệp gốc trước. Hệ vẫn KHÔNG xoá (xoá bản sao OneDrive từng kéo bản gốc
    đi theo — CLAUDE.md §0.7)."""
    vo_hai = all(str(x.get("goc", "")).startswith(".obsidian/workspace") for x in xd)
    huong = ("chỉ là trạng thái bố cục tab Obsidian, tệp gốc workspace.json giữ nguyên — bác sĩ bỏ các bản này vào Thùng rác qua Finder"
             if vo_hai else "bác sĩ so nội dung từng bản với tệp gốc rồi bỏ bản thừa vào Thùng rác qua Finder")
    return (2, "👤", f"Obsidian: {len(xd)} bản xung đột OneDrive trong vault ({_ds_ngan([x['rel'] for x in xd], 3)}) — {huong}; "
            "hệ không xoá/đổi tên", "python3 tools/obsidian_may_chu.py kiem")


def giac_quan_ci(cac_repo, co_gh: bool | None = None, doc=None) -> list[tuple]:
    """Dòng đề xuất của giác quan CI cho từng (tên repo, đường dẫn) — MỌI workflow có run trên nhánh mặc định.

    Phán quyết đỏ (`_KET_LUAN_DO`) ⇒ ưu tiên 0; không đọc được / chưa có run hoàn tất ⇒ ưu tiên 2 (KHÔNG BIẾT ≠ CÓ
    VẤN ĐỀ, BH08); xanh ⇒ không dòng nào. Workflow chỉ chạy trên PR/chạy tay ⇒ ghi `_THONG_TIN`. `doc` thay
    `doc_ci_mot_repo` khi kiểm thử.
    """
    doc = doc or doc_ci_mot_repo
    ra: list[tuple] = []
    for ten_repo, cwd_ci in cac_repo:
        ds_canh, ds_bo = workflow_can_canh(cwd_ci)
        if ds_bo:
            _THONG_TIN.append(f"CI repo {ten_repo}: {len(ds_bo)} workflow chỉ chạy trên PR/chạy tay, không có run "
                              f"trên nhánh mặc định để canh: {', '.join(ds_bo)}")
        for wf in ds_canh:
            ten_ci = f"{ten_repo} · {wf}"
            kq_ci, nhanh = doc(ten_ci, cwd_ci, wf, co_gh=co_gh)
            nhan = f"[{nhanh}]" if nhanh else "[nhánh mặc định: KHÔNG xác định]"
            loc = f"--branch {nhanh}" if nhanh else "--branch <nhánh-mặc-định>"
            if kq_ci in _KET_LUAN_DO:
                ra.append((0, "🤖", f"CI repo {ten_ci} {nhan} {kq_ci.upper()} — đọc log, sửa tới xanh, "
                           "đừng để đỏ qua đêm",
                           f"cd \"{cwd_ci.name}\" && gh run list --workflow {wf} {loc} --limit 3 "
                           "&& gh run view <id> --log-failed"))
            elif kq_ci != "success":
                # đang chạy / gh lỗi / mạng / chưa có run — KHÔNG BIẾT ≠ CÓ VẤN ĐỀ (BH08): mức nhắc
                ra.append((2, "🤖", f"Chưa đọc được phán quyết CI repo {ten_ci} {nhan} "
                           f"(thấy: {kq_ci or 'rỗng'}) — kiểm tay khi tiện",
                           f"cd \"{cwd_ci.name}\" && gh run list --workflow {wf} {loc} --limit 3"))
    return ra


@_co_the_chay_truoc
def giac_quan_lich_github(cac_repo, do=None) -> list[tuple]:
    """LỊCH CHẠY Ở GITHUB CÒN BẬT VÀ ĐÚNG KỲ KHÔNG (28/12/2026, BH217) — hỏi `bao_tri_he_nghien_cuu.do_lich_github`, CHỈ ĐỌC.

    `giac_quan_ci` đọc kết quả lượt gần nhất mà không xem lượt đó cũ bao lâu. GitHub tự tắt lịch của kho công khai sau 60 ngày không có hoạt
    động: lượt cuối vẫn xanh nên hòm việc im, trong khi diễn tập đêm, cài lỗi giả tuần và giám sát tuần đã ngừng. Lịch bị GitHub tắt hay lỡ kỳ
    ⇒ 🤖; lịch bị người tắt bằng tay ⇒ 👤 (TQ-09); không đo được ⇒ giác quan chết (⚪), KHÔNG phải «lịch còn chạy». `do` để kiểm thử."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "lịch chạy ở GitHub"]
    if la_phien_cloud():
        _ghi_chet(nhan, "phiên Cloud — gh không có xác thực ở đây")
        return []
    ra: list[tuple] = []
    try:
        sp = _ilu_mea.spec_from_file_location("_btnc_tdxv", Path(__file__).resolve().parent / "bao_tri_he_nghien_cuu.py")
        bt = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(bt)
        bay_gio = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
        for ma, ten, cay in cac_repo:
            for v in (do or bt.do_lich_github)(bt.Kho(ma, ten, cay, _owner_repo_tu_remote(cay), ""), bay_gio):
                if v["nhom"] == "bac_si":
                    ra.append((v["uu"], "👤", v["mo_ta"], v["lenh"], {"tham_quyen": ["TQ-09"], "goi": {
                        "cau_hoi": f"Bác sĩ có bật lại lịch này ở kho {ten} không?", "can_cu": f"GitHub trả trạng thái của lịch: {v['mo_ta']}",
                        "lua_chon": ["Bật lại bằng lệnh ở dòng việc", "Hoãn, hệ nhắc lại lượt sau", "Bỏ hẳn lịch: gỡ phần schedule trong tệp workflow qua PR"],
                        "khuyen_nghi": "ĐỀ XUẤT: bật lại nếu không nhớ đã chủ ý tắt; lịch này kiểm hệ khi không ai mở phiên",
                        "he_qua": "Để tắt ⇒ phép kiểm theo lịch không chạy, lỗi chỉ lộ khi có người đẩy mã",
                        "lenh_ghi": f"bác sĩ nói «bật lại» ⇒ máy chạy {v['lenh']}"}}))
                else:
                    ra.append((v["uu"], "🤖", v["mo_ta"], v["lenh"]))
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra, không im như «lịch còn chạy»
        _ghi_chet(nhan, f"{type(exc).__name__}: {str(exc)[:110]}")
        return []
    return ra


def _nhanh_mac_dinh(duong_repo: Path, urlopen=None, co_gh: bool | None = None) -> str:
    """Nhánh MẶC ĐỊNH của repo để lọc cảm biến CI (26/09/2026).

    Vì sao: cả hai workflow chạy trên MỌI nhánh (`push: branches: ["**"]`), nên «run hoàn tất mới
    nhất» sau mỗi lần merge gần như luôn là run của nhánh `claude/*` được đẩy lên CÙNG commit — đo
    thật 26/09: run #838 (claude/*, success) che run #837 (nhánh mặc định repo y khoa, FAILURE).
    Thứ tự dò: (a) `git symbolic-ref refs/remotes/origin/HEAD` (hỏng thật trên clone Cloud ở CẢ HAI
    repo) → (b) `gh repo view` rồi API `GET /repos/{owner}/{repo}` → `default_branch` → (c) nhánh
    chính khai báo (`kiem_cay_lam_viec.NHANH_CHINH`). Hỏng hết ⇒ «» (bên gọi ghi giác quan chết ⇒ ⚪).
    TUYỆT ĐỐI không viết cứng «main» (repo y khoa CÓ origin/main nhưng đó là nhánh bỏ) và không bao
    giờ để bên gọi lùi về truy vấn KHÔNG lọc nhánh.

    Rào origin/HEAD CŨ (rà phản biện 26/09/2026): `origin/HEAD` là bản chụp CỤC BỘ lúc clone, git
    không tự cập nhật khi GitHub đổi nhánh mặc định — một clone cũ của repo y khoa có thể còn trỏ
    `origin/main` (nhánh bỏ, run cuối có thể xanh ⇒ xanh giả). Nên (a) chỉ được dùng NGAY khi repo
    không có khai báo hoặc KHỚP khai báo; lệch khai báo ⇒ hỏi nguồn có thẩm quyền (gh/API); nguồn
    đó cũng hỏng ⇒ «» (hai nguồn cục bộ mâu thuẫn, không đoán bên nào đúng).
    """
    import urllib.request
    khai_bao = _nhanh_khai_bao(duong_repo)
    lech_khai_bao = ""
    try:
        r = subprocess.run(["git", "-C", str(duong_repo), "symbolic-ref", "--quiet", "--short",
                            "refs/remotes/origin/HEAD"], capture_output=True, text=True, timeout=10,
                           encoding="utf-8", errors="replace")
        ra = (r.stdout or "").strip()
        if r.returncode == 0 and ra.startswith("origin/") and _TEN_NHANH_HOP_LE.fullmatch(ra[7:]):
            if not khai_bao or ra[7:] == khai_bao:
                return ra[7:]
            lech_khai_bao = ra[7:]
    except (OSError, subprocess.SubprocessError):
        pass
    if co_gh is None:
        co_gh = bool(shutil.which("gh"))
    if co_gh:
        try:
            r = subprocess.run(["gh", "repo", "view", "--json", "defaultBranchRef", "--jq",
                                ".defaultBranchRef.name"], capture_output=True, text=True, timeout=30,
                               cwd=duong_repo, encoding="utf-8", errors="replace")
            ra = (r.stdout or "").strip()
            if r.returncode == 0 and _TEN_NHANH_HOP_LE.fullmatch(ra):
                return ra
        except (OSError, subprocess.SubprocessError):
            pass
    repo = _owner_repo_tu_remote(duong_repo)
    if repo:
        try:
            mo = urlopen or urllib.request.urlopen
            with mo(urllib.request.Request(f"https://api.github.com/repos/{repo}",
                                           headers={"Accept": "application/vnd.github+json"}),
                    timeout=20) as r:
                du_lieu = json.loads(r.read().decode("utf-8"))
            ra = str(du_lieu.get("default_branch") or "").strip()
            if _TEN_NHANH_HOP_LE.fullmatch(ra):
                return ra
        except Exception:  # noqa: BLE001 — mạng/giới hạn nhịp/JSON lạ ⇒ thử nấc sau
            pass
    if lech_khai_bao:
        return ""   # origin/HEAD cục bộ ≠ khai báo, không nguồn thẩm quyền nào phân xử ⇒ không đo được
    return khai_bao


def doc_ci_qua_api(duong_repo: Path, wf: str, nhanh: str, urlopen=None) -> str:
    """Phán quyết run mới nhất của workflow `wf` TRÊN NHÁNH `nhanh` qua GitHub REST API công khai —
    đường LÙI khi máy không có `gh` (phiên Cloud: đo 26/09/2026, `gh` vắng nên cảm biến CI luôn ⚪
    «không đo được» dù API đọc được cả hai repo). Trả `conclusion` («success»/«failure»/…) của run
    ĐÃ HOÀN TẤT gần nhất (`status=completed`; sửa 26/09/2026: bản đầu lấy run mới nhất kể cả đang
    chạy ⇒ `conclusion=null` và bảng báo 🟡 «rỗng» mỗi lần vừa push/merge) mà KHÔNG bị hàng đợi huỷ
    (`chon_run_co_phan_quyet`, 29/11/2026).
    Lọc `branch=` (26/09/2026): không lọc thì run xanh của nhánh `claude/*` che nhánh mặc định đỏ.
    Phòng thủ thêm: run trả về mang `head_branch` khác `nhanh` ⇒ không đo được. `nhanh` rỗng ⇒ không
    đo được, KHÔNG BAO GIỜ gửi truy vấn không lọc nhánh.
    Không đọc được (mạng, repo riêng tư, giới hạn nhịp) ⇒ ghi GIÁC QUAN CHẾT, trả «» — không bao giờ
    đoán «success» (BH08)."""
    import urllib.parse
    import urllib.request
    _SO_GIAC_QUAN["chay"] += 1
    if not nhanh:
        _ghi_chet(["api.github.com", wf], "không có nhánh mặc định để lọc — không đọc run không lọc nhánh")
        return ""
    repo = _owner_repo_tu_remote(duong_repo)
    if not repo:
        _ghi_chet(["api.github.com", wf], "không suy được owner/repo")
        return ""
    tham_so = urllib.parse.urlencode({"status": "completed", "per_page": _SO_RUN_XET, "branch": nhanh})
    url = f"https://api.github.com/repos/{repo}/actions/workflows/{wf}/runs?{tham_so}"
    try:
        mo = urlopen or urllib.request.urlopen
        with mo(urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"}),
                timeout=20) as r:
            du_lieu = json.loads(r.read().decode("utf-8"))
        run = chon_run_co_phan_quyet(du_lieu.get("workflow_runs") or [])
    except Exception as exc:  # noqa: BLE001 — mọi lỗi đều là «không đo được»
        _ghi_chet(["api.github.com", wf], f"không đọc được ({type(exc).__name__})")
        return ""
    if not run:
        _ghi_chet(["api.github.com", wf], f"chưa có run nào hoàn tất trên nhánh {nhanh}")
        return ""
    if run.get("head_branch") != nhanh:
        _ghi_chet(["api.github.com", wf], f"run trả về nhánh «{run.get('head_branch')}» ≠ «{nhanh}»")
        return ""
    return str(run.get("conclusion") or "")


# Phán quyết hợp lệ của một run ĐÃ HOÀN TẤT (`conclusion` của GitHub Actions) — để phân biệt CÂU TRẢ LỜI của gh với
# THÔNG BÁO LỖI của gh. `_chay` gộp stderr vào stdout, nên «error connecting to api.github.com» từng bị tách thành
# conclusion=«error», nhánh=«connecting» rồi in «run trả về nhánh «connecting»» (đo 28–30/09/2026 trên máy Windows).
_KET_LUAN_CI = frozenset({"success", "failure", "cancelled", "skipped", "timed_out", "action_required",
                          "neutral", "stale", "startup_failure"})
# Lỗi KẾT NỐI của gh — đáng thử lại: DNS nội bộ hay trượt lần phân giải ĐẦU sau khi bộ đệm nguội (đo 30/09: lần 1 lỗi sau
# 12 s, lần 2 được, các lần sau < 1 s). Lỗi khác (token hỏng, HTTP 4xx, gh không chạy) thử lại vô ích ⇒ lùi sang API.
_LOI_KET_NOI_GH = re.compile(r"error connecting|could not resolve|no such host|dial tcp|timed? ?out|"
                             r"connection (?:reset|refused)|TLS handshake|unexpected EOF", re.I)
_NGHI_THU_LAI_GH = 2.0           # giây nghỉ trước lần thử thứ hai
# Repo trước đã trượt kết nối ở MỌI lần thử ⇒ repo sau chỉ thử một lần: bên gọi (`xuat_trang_thai_cloud`) cho cả công cụ
# 90 s, mà mỗi lần gh trượt DNS mất ~12 s.
_MANG_GH = {"hong": False}


def _doc_tra_loi_gh(out: str) -> tuple[bool, str, str]:
    """(đây có phải CÂU TRẢ LỜI của `gh run list` không, conclusion, nhánh). Rỗng = chưa có run hoàn tất trên nhánh —
    vẫn là câu trả lời. Mọi dạng khác (nhiều dòng, nhiều chữ, conclusion lạ) là thông báo lỗi, KHÔNG đọc thành nhánh."""
    dong = [d for d in out.strip().splitlines() if d.strip()]
    if not dong:
        return True, "", ""
    phan = dong[0].split()
    if len(dong) == 1 and len(phan) == 2 and phan[0] in _KET_LUAN_CI and _TEN_NHANH_HOP_LE.fullmatch(phan[1]):
        return True, phan[0], phan[1]
    return False, "", ""


def doc_ci_mot_repo(ten_ci: str, cwd_ci: Path, wf: str, co_gh: bool | None = None,
                    urlopen=None, ngu=None) -> tuple[str, str]:
    """Phán quyết CI của NHÁNH MẶC ĐỊNH một repo → (conclusion hoặc «», tên nhánh hoặc «»).

    «» nghĩa là KHÔNG ĐO ĐƯỢC (đã ghi giác quan chết) — bảng hiện ⚪/🟡, không bao giờ xanh.

    Vá 30/09/2026 (BH134): có `gh` mà gọi trượt MỘT nhịp là ⚪ ngay — không thử lại, không lùi sang API công khai, còn
    chữ trong thông báo lỗi bị đọc thành tên nhánh. Nay: lỗi kết nối ⇒ thử lại một lần; gh hỏng vì lý do khác ⇒ lùi
    sang `doc_ci_qua_api`; mọi đường hỏng vẫn là «» kèm ĐÚNG nguyên nhân, và vẫn chỉ tính MỘT giác quan.
    """
    if co_gh is None:
        co_gh = bool(shutil.which("gh"))
    nhanh = _nhanh_mac_dinh(cwd_ci, urlopen=urlopen, co_gh=co_gh)
    if not nhanh:
        _SO_GIAC_QUAN["chay"] += 1
        _ghi_chet(["CI", ten_ci], "không xác định được nhánh mặc định (symbolic-ref, gh/API, khai báo "
                                  "đều hỏng) — KHÔNG đọc run không lọc nhánh")
        return "", ""
    if not co_gh:
        return doc_ci_qua_api(cwd_ci, wf, nhanh, urlopen=urlopen), nhanh
    so_chet, dem = len(_GIAC_QUAN_CHET), _SO_GIAC_QUAN["chay"]
    nhan = ["gh", f"run list · CI {ten_ci}"]
    loi_gh, loi_mang, lan = "", False, 0
    for lan in range(1 if _MANG_GH["hong"] else 2):
        if lan:
            (ngu or time.sleep)(_NGHI_THU_LAI_GH)
        chet_truoc = len(_GIAC_QUAN_CHET)
        out = _chay(["gh", "run", "list", "--workflow", wf, "--branch", nhanh, "--status", "completed", "--limit",
                     str(_SO_RUN_XET), "--json", "conclusion,headBranch", "--jq", _JQ_RUN_CO_PHAN_QUYET],
                    giay=30, cwd=cwd_ci)
        khong_chay = len(_GIAC_QUAN_CHET) > chet_truoc       # `_chay` tự ghi: quá giờ / không khởi động được / traceback
        la_tra_loi, kq_ci, dau = (False, "", "") if khong_chay else _doc_tra_loi_gh(out)
        if la_tra_loi:
            _SO_GIAC_QUAN["chay"] = dem + 1                  # MỘT giác quan, dù thử mấy lần
            if dau != nhanh:
                _ghi_chet(nhan, f"run trả về nhánh «{dau}» ≠ «{nhanh}»" if dau
                          else f"chưa có run nào hoàn tất trên nhánh {nhanh}")
                return "", nhanh
            return kq_ci, nhanh
        if khong_chay:
            loi_gh = _GIAC_QUAN_CHET[-1]
            loi_mang = "quá " in loi_gh                      # treo hết 30 s ⇒ coi như mạng; «không chạy được» ⇒ gh hỏng
            break                                            # đằng nào cũng không thử lại gh
        loi_gh = (out.strip().splitlines() or ["?"])[0][:120]
        loi_mang = bool(_LOI_KET_NOI_GH.search(out))
        if not loi_mang:
            break                                            # token hỏng / HTTP 4xx: thử lại vô ích ⇒ lùi sang API
    del _GIAC_QUAN_CHET[so_chet:]
    _SO_GIAC_QUAN["chay"] = dem
    if loi_mang:
        # Cùng máy chủ api.github.com vừa trượt ⇒ không gọi API thêm (chỉ tốn thêm ~12 s); ghi ĐÚNG nguyên nhân.
        _MANG_GH["hong"] = True
        _SO_GIAC_QUAN["chay"] += 1
        _ghi_chet(nhan, f"gh không gọi được GitHub sau {lan + 1} lần ({loi_gh}) — mạng/DNS, KHÔNG phải CI đỏ")
        return "", nhanh
    kq = doc_ci_qua_api(cwd_ci, wf, nhanh, urlopen=urlopen)  # tự đếm 1 giác quan, tự ghi chết nếu cũng hỏng
    if not kq and len(_GIAC_QUAN_CHET) > so_chet:
        _GIAC_QUAN_CHET[-1] += f" — trước đó gh lỗi: {loi_gh}"
    return kq, nhanh


def la_phien_cloud() -> bool:
    """Phiên claude.ai/code (container Cloud) — nơi dữ liệu OneDrive/log máy thật vắng mặt."""
    return os.environ.get("CLAUDE_CODE_REMOTE", "").strip().lower() == "true"


def de_xuat_plugin(rc: int, cloud: bool) -> list[tuple[int, str, str, str]]:
    """Dòng đề xuất từ mã thoát của `kiem_plugin_day_du.py` (26/09/2026, mục ⑨).

    Máy thật: giữ nguyên hành vi cũ (rc=2 thiếu ⇒ 🟠, rc=1 lệch nhẹ ⇒ 🟡, cả hai gợi ý nghi thức
    sau-cập-nhật). Phiên CLOUD: plugin được cài BẢN MỚI NHẤT mỗi phiên (không ghim phiên bản) nên
    lệch phiên bản so với mốc là thường trực — KHÔNG sinh mục 🤖 nào; và KHÔNG BAO GIỜ gợi ý
    `sau_cap_nhat_plugin.py` (trên Cloud nó từng ghi đè DANH-MUC/INDEX gộp hai máy đang track bằng
    dữ liệu một máy). rc=2 (THIẾU plugin) trên Cloud vẫn cảnh báo, gợi ý cài lại plugin phiên Cloud.
    """
    if cloud:
        if rc == 2:
            return [(1, "🤖", "Kho plugin phiên Cloud THIẾU so với mốc chuẩn — xem chi tiết rồi cài lại "
                     "plugin thiếu (KHÔNG chạy nghi thức sau-cập-nhật trên Cloud: nó ghi đè danh mục "
                     "gộp hai máy đang track)",
                     "python3 tools/kiem_plugin_day_du.py && python3 tools/cai_plugin_phien_cloud.py --ap-dung")]
        return []
    if rc == 2:
        return [(1, "🤖", "Kho plugin THIẾU so với mốc chuẩn — xem chi tiết rồi "
                 "chạy nghi thức sau-cập-nhật (hoặc cài lại plugin thiếu)",
                 "python3 tools/kiem_plugin_day_du.py && python3 tools/sau_cap_nhat_plugin.py --ghi-moc")]
    if rc == 1:
        return [(2, "🤖", "Plugin đổi phiên bản/kho lệch nhẹ so với mốc — chạy "
                 "nghi thức sau-cập-nhật để danh mục+trang tra+mốc khớp thực tế",
                 "python3 tools/sau_cap_nhat_plugin.py --ghi-moc")]
    return []


@_co_the_chay_truoc
def giac_quan_skill_chua_doc(giay: int = 120) -> list[tuple[int, str, str, str]]:
    """Skill, plugin đang nạp có lời dặn hay lệnh tự chạy MỚI mà chưa ai đọc (27/12/2026, BH216) — hỏi `quet_an_toan_skill.py`.

    Kho của tài khoản tự đổi giữa phiên: `kiem_plugin_day_du.py` chỉ thấy số skill và phiên bản, không thấy bản mới dặn mô hình làm gì; skill lưu trên
    claude.ai thì không có mốc nào. Phiên Cloud cài mới mỗi lần nên không hỏi. Không đo được ⇒ giác quan chết, KHÔNG phải «không có gì mới»."""
    if la_phien_cloud():
        return []
    nhan = ["", "quét an toàn skill"]
    _SO_GIAC_QUAN["chay"] += 1
    try:
        r = subprocess.run([sys.executable, "-B", "tools/quet_an_toan_skill.py", "--json"], capture_output=True, text=True, timeout=giay, cwd=REPO,
                           encoding="utf-8", errors="replace")
        d = json.loads(r.stdout or "")
        moi, so_do = d["moi"], int(d["do"])
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as e:
        _ghi_chet(nhan, f"không đo được ({type(e).__name__})")
        return []
    if not moi:
        return []
    goi = sorted({c["goi"] for c in moi})
    ke = ", ".join(goi[:3]) + (f" và {len(goi) - 3} gói khác" if len(goi) > 3 else "")
    return [(1 if so_do else 2, "🤖", f"Skill hoặc plugin có {len(moi)} chỗ mới chưa ai đọc ({so_do} chỗ nguy hiểm) ở {ke} — đọc từng chỗ trước khi dùng tiếp",
             "python3 tools/quet_an_toan_skill.py")]


# Nguồn mà «hỏng kéo dài» là việc gấp hơn (ưu tiên 1): ba nguồn khám phá lõi + nguồn an toàn thuốc của engine.
_NGUON_THIET_YEU = frozenset({"pubmed", "europepmc", "crossref", "openfda", "feed_fda_medwatch", "feed_fda_recalls",
                              "feed_mhra_dsu"})


def giac_quan_nguon_hong_keo_dai(db: Path) -> list[tuple[int, str, str]]:
    """Nguồn engine báo «hỏng kéo dài» ở lượt live gần nhất có số đo nguồn — [(ưu tiên, mô tả, lệnh)] (01/10/2026).

    Vì sao (BH145): RSS NEJM bị Cloudflare chặn 9/9 lần gọi từ lượt 07/09 tới 29/09, kho không nhận bài NEJM nào, mà lượt
    nào cũng PASS — trạng thái lượt cố ý không đổi vì một feed lẻ hỏng — nên chỉ lộ khi đo tay 30/09 (15 feed BMJ cũng hỏng
    từ 13/08 như vậy). Engine y khoa ghi `source_health["hong_keo_dai"]` (≥ 3 lượt live liền, trải ≥ 7 ngày) vào
    `pipeline_runs.stats`; cảm biến này đưa nó lên hòm việc. CHỈ ĐỌC (sqlite `mode=ro`), không đổi gì.
    - CSDL vắng/không đọc được ⇒ giác quan chết (⚪ — bảng không in «đủ rồi»), KHÔNG phải «không nguồn nào hỏng».
    - Lượt live mới nhất có số đo do engine CŨ ghi (chưa có khoá) ⇒ [] — chưa có số đo thì không báo động.
    - `hong_keo_dai` None (engine không đọc được lịch sử) ⇒ một dòng «không đo được».
    Ưu tiên: nguồn lõi/an toàn thuốc 1 · nguồn khác 2 · đã có ghi chú chấp nhận trong lượt (vd Scopus) 3.
    """
    import sqlite3

    _SO_GIAC_QUAN["chay"] += 1
    if not db.exists():
        _ghi_chet(["", "nguồn hỏng kéo dài"], "không thấy CSDL engine data/medical_ebm.db ở cây này")
        return []
    try:
        con = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
        try:
            dong_csdl = con.execute("SELECT stats FROM pipeline_runs WHERE mode = 'live' AND finished_at IS NOT NULL "
                                    "ORDER BY started_at DESC, id DESC LIMIT 20").fetchall()
        finally:
            con.close()
    except sqlite3.Error as exc:
        _ghi_chet(["", "nguồn hỏng kéo dài"], f"không đọc được CSDL engine ({type(exc).__name__})")
        return []
    lenh = "cd medical-ebm-automation && python tools/do_mang_nguon.py  # đo đường mạng tới từng nguồn"
    for (stats,) in dong_csdl:
        try:
            sh = (json.loads(stats) if isinstance(stats, str) else (stats or {})).get("source_health") or {}
        except (ValueError, AttributeError):
            continue
        if not isinstance(sh, dict) or not isinstance(sh.get("sources"), dict):
            continue  # lượt nạp sẵn bản ghi (vd lượt lấy bù) — không có số đo nguồn
        if "hong_keo_dai" not in sh:
            return []
        hong = sh["hong_keo_dai"]
        if hong is None:
            return [(2, "Engine KHÔNG đo được nguồn hỏng kéo dài ở lượt live gần nhất "
                     f"({sh.get('hong_keo_dai_loi') or 'không rõ lỗi'}) — không phải «không có nguồn nào hỏng»",
                     "xem medical-ebm-automation/data/archive/launchd_weekly.log")]
        ra: list[tuple[int, str, str]] = []
        for ten, ct in sorted((hong or {}).items()):
            if not isinstance(ct, dict):
                continue
            kieu = ",".join(sorted(ct.get("kieu_duong_mang") or {})) or "chưa phân loại"
            ghi_chu = ct.get("da_co_ghi_chu")
            uu = 3 if ghi_chu else (1 if ten in _NGUON_THIET_YEU else 2)
            mo_ta = (f"Nguồn {ten} HỎNG KÉO DÀI: {ct.get('so_luot_lien')} lượt live liền từ {ct.get('hong_tu')} "
                     f"({ct.get('so_ngay')} ngày, kiểu: {kieu}) — lượt vẫn PASS nên không tự lộ; đo lại đường mạng, "
                     "chặn ở biên/mạng thì chuyển nguồn sang lane không phụ thuộc mạng (Crossref/Europe PMC)")
            if ghi_chu:
                mo_ta += f" · đã có ghi chú chấp nhận {ghi_chu}"
            ra.append((uu, mo_ta, lenh))
        return ra
    return []


def giac_quan_nguon_qua_han(sh=None, hom_nay: dt.date | None = None) -> list[tuple[int, str, str, str]]:
    """Nguồn chứng cứ `active` mà quá hạn chưa quét — [(ưu tiên, nhãn, mô tả, lệnh)] (22/12/2026).

    Vì sao: SRC-016/SRC-020 (cảnh báo thuốc, Bộ Y tế) im 43 ngày mà sổ vẫn «active khoẻ»; cảm biến «hỏng kéo dài» ở trên chỉ
    thấy nguồn ĐƯỢC GỌI mà lỗi, không thấy nguồn không ai gọi. Luật và mốc lấy từ `tools/sources_health.py` (một nguồn sự thật).
    CHỈ ĐỌC. Sổ hỏng hoặc cây không có dấu vết chạy thật ⇒ giác quan chết (⚪), KHÔNG phải «không nguồn nào quá hạn».
    Gộp theo lệnh quét lại; có nguồn an toàn thuốc thì ưu tiên 1, còn lại 2."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if sh is None:
            spec = _ilu_mea.spec_from_file_location("_sh_qua_han", REPO / "tools" / "sources_health.py")
            sh = _ilu_mea.module_from_spec(spec)
            spec.loader.exec_module(sh)
        if sh.la_ban_sao_tran():
            _ghi_chet(["", "nguồn quá hạn"], "cây này không có dấu vết chạy thật (bản sao git trần)")
            return []
        qua = sh.danh_sach_qua_han(json.loads(sh.SO.read_text(encoding="utf-8"))["sources"], hom_nay or dt.date.today())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        _ghi_chet(["", "nguồn quá hạn"], f"không đọc được sổ nguồn ({type(exc).__name__})")
        return []
    nhom: dict[str, list] = {}
    for s, ly_do in qua:
        nhom.setdefault(sh.lenh_chay_lai(s), []).append((s, ly_do))
    ra = []
    for lenh, ds in nhom.items():
        thuoc = any("an toàn thuốc" in str(m) for s, _ in ds for m in s.get("domain") or [])
        ten = " · ".join(f"{s['id']} {str(s.get('name', '')).split('—')[0].strip()[:34]} ({ly_do})" for s, ly_do in ds[:4])
        them = f" · và {len(ds) - 4} nguồn nữa" if len(ds) > 4 else ""
        ra.append((1 if thuoc else 2, "🛎", f"{len(ds)} nguồn chứng cứ QUÁ HẠN chưa quét: {ten}{them}", lenh))
    return ra


def giac_quan_so_tra_cham(do_phu=None) -> list[tuple[int, str, str, str]]:
    """Sổ tra điểm khám chậm hơn dashboard hiện hành — [(ưu tiên, nhãn, mô tả, lệnh)] (22/12/2026, BH194).

    👤 vì nạp sổ và đổi quyết định là thẩm quyền bác sĩ (TQ-04). Có thẻ sổ còn «Áp dụng» mà bản hiện hành đã hạ ⇒ ưu tiên 1: đó là thẻ
    đang nói mạnh hơn chứng cứ ngay tại điểm khám. CHỈ ĐỌC. Máy không có sổ/dashboard ⇒ giác quan chết (⚪)."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if do_phu is None:
            spec = _ilu_mea.spec_from_file_location("_bm_so_tra", REPO / "tools" / "ban_moi_chua_vao_so.py")
            bm = _ilu_mea.module_from_spec(spec)
            spec.loader.exec_module(bm)
            do_phu = bm.do_phu
        d = do_phu()
        ha, thieu = len(d["the_ap_dung_da_ha"]), d["ap_dung_chua_vao_so"]
        if not d["ban"]:
            raise ValueError("không thấy dashboard hiện hành")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError) as exc:
        _ghi_chet(["", "sổ tra điểm khám"], f"không đo được sổ so với dashboard ({type(exc).__name__})")
        return []
    if not (ha or thieu or d["the_khac_quyet_dinh"]):
        return []
    mo_ta = (f"Sổ tra điểm khám chậm hơn dashboard: {ha} thẻ còn ghi «Áp dụng» mà bản hiện hành đã hạ · {thieu} mục «Áp dụng» và "
             f"{d['muc_chua_vao_so']} mục tổng chưa vào sổ ({d['chua_tung_nap']} chủ đề chưa từng nạp, {d['so_con_ban_cu']} chủ đề còn bản cũ)")
    return [(1 if ha else 2, "👤", mo_ta, "python3 tools/ban_moi_chua_vao_so.py --do-phu", {"tham_quyen": ["TQ-04"]})]


def giac_quan_cham_tra_diem_kham(anh: dict | None = None, van_tay: str | None = None, bay_gio: dt.datetime | None = None) -> list[tuple[int, str, str, str]]:
    """Công cụ tra điểm khám có tụt trên sổ thật không — [(ưu tiên, nhãn, mô tả, lệnh)] (23/12/2026).

    CI không có sổ nên bộ câu mẫu ở đó luôn bị bỏ qua: bộ vàng từng đỏ trên sổ thật mà không nơi nào báo. Chỉ ĐỌC ảnh chụp do `cham_tra_diem_kham.py --ghi`
    ghi (lượt nền của `tu_sua_chua`). Dưới mốc ⇒ 🛎 ưu tiên 1; chưa chấm, hoặc ảnh cũ ≥ 48 giờ mà lượt nền chưa làm mới ⇒ 🛎; máy không có sổ ⇒ ⚪."""
    _SO_GIAC_QUAN["chay"] += 1
    lenh = "python3 tools/cham_tra_diem_kham.py -v"
    try:
        spec = _ilu_mea.spec_from_file_location("_cham_tdk", REPO / "tools" / "cham_tra_diem_kham.py")
        ch = _ilu_mea.module_from_spec(spec)
        spec.loader.exec_module(ch)
        if van_tay is None:
            if not (REPO / "EBM_MASTER" / "EBM_MASTER.json").is_file():
                raise ValueError("máy không có sổ EBM_MASTER.json")
            anh, van_tay = ch.doc_anh(REPO / "state"), ch._van_tay(REPO)
        if not anh:
            return [(3, "🛎", "Công cụ tra điểm khám chưa được chấm trên sổ thật lần nào", "python3 tools/cham_tra_diem_kham.py --ghi")]
        if anh["duoi_moc"]:
            return [(1, "🛎", "Tra điểm khám TỤT trên sổ thật: %s" % "; ".join(anh["duoi_moc"]), lenh)]
        tuoi = (bay_gio or dt.datetime.now().astimezone()) - dt.datetime.fromisoformat(anh["do_luc"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError) as exc:
        _ghi_chet(["", "chấm tra điểm khám"], f"không đo được ({type(exc).__name__}: {str(exc)[:80]})")
        return []
    if anh.get("van_tay") != van_tay and tuoi >= dt.timedelta(hours=48):
        return [(3, "🛎", "Sổ hoặc mã tra điểm khám đã đổi mà chưa chấm lại từ %s" % anh["do_luc"][:10], "python3 tools/cham_tra_diem_kham.py --ghi")]
    return []


def giac_quan_url_chan_bot(dash_dir: Path) -> list[tuple[int, str, str]]:
    """URL miền chặn bot (vd www.fda.gov) đang được dashboard trích mà THIẾU/SẮP HẾT HẠN bằng chứng trình duyệt (02/10/2026).

    Thiếu bằng chứng ⇒ cổng `--strict-sources` chặn gói và (trước 02/10) dừng cả lô orchestrator. Việc 👤: Claude mở trang, bác sĩ TỰ
    bấm xác nhận chống bot, Claude đọc tiêu đề rồi ghi sổ (`tools/xac_nhan_trinh_duyet.py`). Ngoại tuyến. Vắng EBM-Dashboards/
    hoặc công cụ hỏng ⇒ giác quan chết (⚪), KHÔNG phải «không có URL chờ»."""
    _SO_GIAC_QUAN["chay"] += 1
    if not dash_dir.is_dir():
        _ghi_chet(["", "URL chặn bot"], "không có EBM-Dashboards/ ở cây này")
        return []
    try:
        sp = _ilu_mea.spec_from_file_location("_xntd_tdxv", Path(__file__).resolve().parent / "xac_nhan_trinh_duyet.py")
        xn = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(xn)
        cho = xn.can_xac_nhan(xn.quet(xn.nap_cong(), dash_dir))
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "URL chặn bot"], f"lỗi {type(exc).__name__}")
        return []
    if not cho:
        return []
    thieu = sum(1 for m in cho if m["trang_thai"] == "THIEU")
    return [(1 if thieu else 3, f"{len(cho)} URL miền chặn bot chờ bác sĩ xác nhận trên trình duyệt "
             f"({thieu} thiếu bằng chứng — cổng đang chặn gói; {len(cho) - thieu} sắp hết hạn) — ~1 phút/URL",
             "python3 tools/xac_nhan_trinh_duyet.py --huong-dan  # Claude mở trang, bác sĩ tự bấm xác nhận chống bot")]


@_co_the_chay_truoc
def giac_quan_no_toan_van(dash_dir: Path, hom_nay: dt.date | None = None) -> list[tuple[int, str, str]]:
    """BẢO ĐẢM ĐỌC TOÀN VĂN (04/10/2026, bác sĩ: «Hãy xây dựng đảm bảo việc đọc toàn văn cho tôi»).

    Mục «Áp dụng ngay» CHƯA đọc toàn văn: ngoài sổ nợ hoặc nợ QUÁ HẠN ⇒ cổng `verify_dashboard` ĐANG CHẶN (ưu tiên 1); nợ trong hạn
    ⇒ nhắc kèm số ngày còn lại (ưu tiên 1 khi ≤ 7 ngày). Nguồn: `tools/so_toan_van.py` (dùng `bao_phu_cuc_bo`). Ngoại tuyến. Vắng
    kho/công cụ hỏng ⇒ giác quan chết (⚪), KHÔNG phải «đủ toàn văn»."""
    _SO_GIAC_QUAN["chay"] += 1
    hom_nay = hom_nay or dt.date.today()
    kho = dash_dir / "toan_van_oa"
    if not kho.is_dir():
        _ghi_chet(["", "bảo đảm toàn văn"], "không có kho toàn văn ở cây này")
        return []
    try:
        sp = _ilu_mea.spec_from_file_location("_stv_tdxv", Path(__file__).resolve().parent / "so_toan_van.py")
        stv = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(stv)
        no = stv.phan_loai_no(stv.quet_muc(dash_dir, kho, hom_nay), stv.doc_so_no(dash_dir), hom_nay)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "bảo đảm toàn văn"], f"lỗi {type(exc).__name__}")
        return []
    ra = []
    chan = len(no["ngoai_so"]) + len(no["qua_han"])
    if chan:
        ra.append((1, f"{chan} mục «Áp dụng ngay» CHƯA đọc toàn văn — cổng ĐANG CHẶN (ngoài sổ nợ hoặc nợ quá hạn): đọc toàn văn, "
                      "bác sĩ xác nhận đã đọc, hoặc hạ «Cân nhắc»", "python3 tools/so_toan_van.py"))
    if no["trong_han"]:
        con = (dt.date.fromisoformat(no["han"]) - hom_nay).days
        ra.append((1 if con <= 7 else 2, f"{len(no['trong_han'])} mục «Áp dụng ngay» còn NỢ toàn văn — hạn {no['han']} (còn {con} "
                                         "ngày; quá hạn cổng chặn) — làn trình duyệt hoặc bác sĩ xác nhận đã đọc",
                   "python3 tools/so_toan_van.py"))
    # 20/11/2026: mục apply KHÔNG có PMID — nguồn chính thức (DOI/URL) chưa có bằng chứng đã đọc. Cổng CHẶN (bác sĩ chọn «Chặn,
    # có sổ nợ»): ngoài sổ nợ / quá hạn / không DOI-URL ⇒ ưu tiên 1; nợ trong hạn ⇒ nhắc kèm số ngày (ưu tiên 1 khi ≤ 7 ngày).
    try:
        ng = stv.quet_nguon_chinh_thuc(dash_dir, kho, hom_nay)
    except Exception as exc:  # noqa: BLE001 — phần mở rộng hỏng phải hiện ra, không làm câm phần PMID
        _ghi_chet(["", "đọc nguồn chính thức"], f"lỗi {type(exc).__name__}")
        return ra
    if ng["chan"]:
        ra.append((1, f"{ng['chan']} mục «Áp dụng ngay» KHÔNG PMID bị cổng ĐANG CHẶN — nguồn chính thức (DOI/URL) chưa có bằng "
                      "chứng đã đọc (ngoài sổ nợ, nợ quá hạn, hoặc không DOI/URL): máy tải trọn trang, làn trình duyệt, bác sĩ "
                      "xác nhận đã đọc, hoặc hạ «Cân nhắc»", "python3 tools/doc_nguon_chinh_thuc.py so-no"))
    if ng["no_trong_han"]:
        con = (dt.date.fromisoformat(ng["han"]) - hom_nay).days
        ra.append((1 if con <= 7 else 2, f"{ng['no_trong_han']} mục «Áp dụng ngay» KHÔNG PMID còn NỢ đọc nguồn chính thức — hạn "
                                         f"{ng['han']} (còn {con} ngày; quá hạn cổng chặn) — làn trình duyệt hoặc bác sĩ xác "
                                         "nhận đã đọc", "python3 tools/doc_nguon_chinh_thuc.py so-no"))
    return ra


@_co_the_chay_truoc
def giac_quan_skill_tai_khoan(bundle: Path | None = None, hub: Path | None = None,
                              ra: Path | None = None) -> list[tuple[int, str, str]]:
    """Skill của bác sĩ trên TÀI KHOẢN claude.ai cũ hơn repo (04/10/2026, BH163).

    Cowork · claude.ai web · Routine nạp bộ skill của TÀI KHOẢN — chỉ đổi khi bác sĩ tự tải lên; đẩy vào ~/.claude/skills hay thư
    mục chạy của Claude Desktop KHÔNG lan lên. Đo 04/10: 21/25 skill trên tài khoản đã cũ (cap-nhat-chung-cu-y-khoa v1.15.0 so với
    repo v1.53.0) mà không giác quan nào nhắc. So CẢ thư mục skill (`tools/dong_goi_skill_tai_khoan.py`). Skill «mới» (chưa từng
    lên) là TUỲ CHỌN ⇒ chỉ nhắc kèm, không đẩy ưu tiên. Máy không có bộ skill tài khoản / công cụ hỏng ⇒ giác quan chết (⚪), KHÔNG
    phải «đã khớp».

    23/10/2026 (BH168): «bộ skill tài khoản» là GƯƠNG cục bộ, dừng ở 02/10 ⇒ dòng này báo «21 skill CŨ» dù bác sĩ đã tải đủ ZIP
    21/10. Skill mà gương cũ hơn ZIP cùng nội dung (`dong_goi_skill_tai_khoan` xếp «khong_do_duoc») ⇒ ⚪ KHÔNG đo được, không vào
    dòng 🟡. Sổ lượt chỉ đọc khi dùng bộ mặc định (`ra` bỏ trống + không truyền bundle/hub); truyền `ra` để đọc sổ khác."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_dgsk_tdxv", Path(__file__).resolve().parent / "dong_goi_skill_tai_khoan.py")
        dg = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(dg)
        so = ra if ra is not None else (dg.RA_MAC_DINH if bundle is None and hub is None else None)
        ket = dg.danh_gia(hub or dg.HUB, bundle or dg.tim_guong(), ra=so)
        nhom = dg.tom_tat(ket)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng/thiếu bộ tài khoản phải hiện ra, không im lặng như «đã khớp»
        _ghi_chet(["", "skill tài khoản claude.ai"], f"{type(exc).__name__}: {str(exc)[:90]}")
        return []
    cap, moi, khac = nhom.get("cap_nhat", []), nhom.get("moi", []), nhom.get("khac_han", [])
    kdd = [m for m in ket if m["trang_thai"] == "khong_do_duoc"]
    if kdd:
        # 25/10/2026: nêu đích danh ZIP đóng gói MỚI NHẤT — bác sĩ cần biết tải tệp nào, không chỉ «không đo được».
        moi_nhat = max(m["dong_goi_luc"] for m in kdd)
        ten_moi = [m["ten"] for m in kdd if m["dong_goi_luc"][:10] == moi_nhat[:10]]
        _ghi_chet(["", "skill tài khoản claude.ai"],
                  f"{len(kdd)} skill: gương cục bộ đồng bộ {kdd[0]['guong'][:10]}, cũ hơn ZIP cùng nội dung đóng gói "
                  f"{moi_nhat[:10]} — không thấy đã tải lên chưa; ZIP mới nhất ({moi_nhat[:16].replace('T', ' ')}): "
                  f"{', '.join(ten_moi[:4])}{'…' if len(ten_moi) > 4 else ''} — đã tải đúng ZIP này thì bỏ qua")
    lenh = ("python3 tools/dong_goi_skill_tai_khoan.py --thu-muc-luu  # rồi gọi SavePlugin từng thư mục in ra (bác sĩ bấm đồng ý), xong "
            "chạy lại với --da-luu <tên>; máy không có SavePlugin thì tải tay theo CLAUDE_AI_SKILLS/DANH-SACH-TAI-LEN.md")
    if cap or khac:
        dau = ", ".join(cap[:3]) + ("…" if len(cap) > 3 else "")
        # 25/10/2026: câu cũ «bác sĩ tải ZIP lên» khiến bác sĩ tải lại ZIP CŨ còn trong CLAUDE_AI_SKILLS/ (đóng TRƯỚC khi repo đổi)
        # nhiều lần mà cảnh báo không hết. ZIP phải đóng lại từ repo trước (tools/tu_sua_chua.py --ap-dung nay tự làm).
        return [(2, f"{len(cap)} skill của bác sĩ trên TÀI KHOẢN claude.ai đã CŨ hơn repo ({dau}) — Cowork/claude.ai/Routine "
                    "đang chạy bản cũ; phiên Claude Code làm ngay: MÁY đóng lại ZIP từ repo (lệnh dưới) rồi lưu thẳng lên tài khoản, bác sĩ chỉ bấm đồng ý — tải "
                    "lại ZIP cũ trong CLAUDE_AI_SKILLS/ không hết cảnh báo"
                    + (f"; {len(khac)} skill trùng tên mà KHÁC HẲN — bác sĩ quyết" if khac else "")
                    + (f"; thêm {len(moi)} skill chưa từng lên (tuỳ chọn)" if moi else ""), lenh)]
    if moi:
        return [(3, f"{len(moi)} skill trong repo chưa từng lên tài khoản claude.ai (tuỳ chọn — đọc mô tả trong danh sách)", lenh)]
    return []


def giac_quan_chuan_moi(repo: Path = REPO, tep: Path | None = None) -> list[tuple[int, str, str, str]]:
    """Chuẩn báo cáo có phiên bản mới hơn sổ quy chuẩn (26/12/2026) — đọc kết quả lượt dò tuần của `do_chuan_moi.py`, không gọi mạng.
    Chưa có lượt nào, lượt quá 14 ngày hoặc dò thiếu họ ⇒ giác quan chết (⚪), không phải «không có chuẩn mới»."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_dcm_tdxv", Path(__file__).resolve().parent / "do_chuan_moi.py")
        dc = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(dc)
        d = dc.doc_ket_qua(tep or repo / "state" / "do-chuan-moi.json")
        if d is None or dt.datetime.now() - dt.datetime.fromisoformat(d["luc"]) > dt.timedelta(days=14):
            _ghi_chet(["", "chuẩn mới"], "chưa có lượt dò phiên bản chuẩn trong 14 ngày — python3 tools/do_chuan_moi.py")
            return []
        if d.get("hong"):
            _ghi_chet(["", "chuẩn mới"], f"lượt dò gần nhất thiếu {len(d['hong'])} họ chuẩn")
        ung = dc.con_hieu_luc(d, json.loads((repo / "sync" / "chuan-skill.json").read_text(encoding="utf-8")))
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "chuẩn mới"], f"{type(exc).__name__}: {str(exc)[:90]}")
        return []
    if not ung:
        return []
    dau = "; ".join(f"{u['ho']} {u['moi']} (sổ giữ {u['dang_giu']}, PMID {u['pmid']})" for u in ung[:3])
    return [(2, "🤖", f"{len(ung)} ứng viên phiên bản chuẩn mới hơn sổ quy chuẩn: {dau}{'…' if len(ung) > 3 else ''} — đọc nguồn chính thức rồi "
                      "mới sửa config/lop_quy_chuan.json ở repo y khoa", "python3 tools/do_chuan_moi.py")]


def giac_quan_may_kia(noi: Path | None = None, may_nay: str | None = None) -> list[tuple[int, str, str, str]]:
    """Máy KIA của bác sĩ (Mac ↔ Windows) còn lệch sau khi đã tự sửa (26/12/2026) — đọc `state/may/<máy>.json` máy đó tự ghi, không gọi mạng.
    Máy kia chưa ghi lần nào ⇒ giác quan chết (⚪), không phải «đã khớp». Đứng ở Cloud ⇒ không có state/ ⇒ im."""
    _SO_GIAC_QUAN["chay"] += 1
    ra = []
    try:
        sp = _ilu_mea.spec_from_file_location("_ttm_tdxv", Path(__file__).resolve().parent / "trang_thai_may.py")
        tt = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(tt)
        nay = may_nay or tt.ten_may()
        for may in tt.MAY_CUA_BAC_SI if nay in tt.MAY_CUA_BAC_SI else ():
            if may == nay:
                continue
            d = tt.doc(may, noi)
            if d is None:
                _ghi_chet(["", f"trạng thái đồng bộ máy {may}"], "máy này chưa tự ghi lần nào — mở một phiên Claude Code trên máy đó là có")
            elif lech := tt.con_lech(d):
                ra.append((2, "🤖", f"Máy {may} lần mở {d['luc'][:10]} đã tự sửa mà còn {len(lech)} chỗ lệch: {'; '.join(lech[:2])[:260]}"
                                    f"{'…' if len(lech) > 2 else ''}", "python3 tools/trang_thai_may.py"))
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "trạng thái máy kia"], f"{type(exc).__name__}: {str(exc)[:90]}")
    return ra


def giac_quan_rao_cam(canh=None) -> list[tuple]:
    """Rào cấm agent mà bác sĩ đã tự bật (QĐ-3) có còn nguyên không (28/12/2026) — hỏi `khoa_quyen_agent.canh()`, CHỈ ĐO.

    Rào nằm trong settings.json, tệp ứng dụng Claude từng ghi đè 17/08 và 21/08/2026: mất rào thì agent chạy tiếp như thường, không công cụ
    nào báo. Bật lại là đổi cài đặt máy (TQ-09) nên máy chỉ mời, không làm thay. Chưa bật lần nào ở máy này, hoặc bác sĩ đã gỡ ⇒ im.
    Phiên Cloud không mang rào này ⇒ im. Không đo được ⇒ giác quan chết (⚪), KHÔNG phải «còn nguyên»."""
    if la_phien_cloud():
        return []
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if canh is None:
            sp = _ilu_mea.spec_from_file_location("_kqa_tdxv", Path(__file__).resolve().parent / "khoa_quyen_agent.py")
            kq = _ilu_mea.module_from_spec(sp)
            sp.loader.exec_module(kq)
            canh = kq.canh
        d = canh()
        muc, hong = d["muc"], d["hong"]
        ke = "; ".join(f"{noi} {dieu}" for noi, dieu in d["thieu"].items())
        if muc not in ("chua_bat", "du", "mat", "cu") or (muc == "mat") != bool(ke):
            raise ValueError(f"kết quả lạ «{muc}»")
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra, không im như «rào còn nguyên»
        _ghi_chet(["", "rào cấm agent"], f"{type(exc).__name__}: {str(exc)[:90]}")
        return []
    if muc in ("chua_bat", "du"):
        return []
    bat = "python3 tools/khoa_quyen_agent.py --ap-dung"
    goi = {"cau_hoi": "Bác sĩ có bật lại rào cấm agent trên máy này không?",
           "can_cu": "đo lại bằng: python3 tools/khoa_quyen_agent.py kiem · bác sĩ đã quyết bật ở QĐ-3",
           "lua_chon": ["Bật lại bằng lệnh ở dòng việc", "Hoãn — hệ nhắc lại tới khi rào đủ", "Không dùng rào nữa: chạy lệnh đó với --go, hệ thôi nhắc"],
           "khuyen_nghi": "ĐỀ XUẤT: bật lại; chỉ một lệnh ở Terminal, có sao lưu cài đặt cũ",
           "he_qua": "Chưa bật ⇒ lệnh ký vẫn tự từ chối khi không có người gõ ở Terminal, nhưng agent lỡ đọc tệp khoá hay sửa sổ cái thì không bị "
                     "chặn và không để lại vết",
           "lenh_ghi": f"bác sĩ tự chạy ở Terminal: {bat}"}
    if muc == "cu":
        return [(2, "👤", f"Rào cấm agent còn chặn nhưng theo kịch bản cũ — khi tiện, chạy lại {bat} ở Terminal để cài đặt theo kịp bản mới", bat,
                 {"tham_quyen": ["TQ-09"], "goi": {**goi, "he_qua": "Chưa cập nhật ⇒ rào cũ vẫn chặn, chỉ thiếu phần mới của kịch bản"}})]
    if hong:                                    # lệnh bật từ chối chạy khi có tệp cài đặt hỏng: đừng mời một lệnh sẽ hỏng
        return [(1, "👤", f"Tệp cài đặt của Claude bị hỏng ({', '.join(hong)}) nên rào cấm agent mất tác dụng — bảo Claude khôi phục tệp từ bản sao trước, "
                          f"rồi chạy {bat} ở Terminal. Đo được: {ke}", "python3 tools/khoa_quyen_agent.py",
                 {"tham_quyen": ["TQ-09"], "goi": {**goi, "khuyen_nghi": "ĐỀ XUẤT: khôi phục tệp cài đặt trước, rồi bật lại rào"}})]
    return [(1, "👤", f"Rào cấm agent trong cài đặt Claude không còn đủ — chạy lại {bat} ở Terminal. Đo được: {ke}", bat, {"tham_quyen": ["TQ-09"], "goi": goi})]


def giac_quan_nang_luc_agent(goc_mea: Path | None = None, doc=None) -> list[tuple[int, str, str, str]]:
    """Vai của hệ nghiên cứu (điều phối tổng, ba phản biện, mười một cổng) mà bản tệp ĐANG DÙNG chưa thi hoặc thi chưa đạt (28/12/2026).
    Chỉ đọc điểm đã ghi ở repo y khoa, không mở agent. Sửa một chữ trong tệp agent là điểm cũ hết giá trị, nên dòng này tự hiện sau mỗi
    lần sửa: ngày 18/11/2026 mọi vai đạt đủ phần khai báo mà vẫn cho qua một phép đổi đơn vị lệch gần chín lần. Máy không có repo y khoa
    ⇒ im; đọc không được ⇒ giác quan chết (⚪), KHÔNG phải «đủ năng lực»."""
    goc = goc_mea or _GOC_MEA
    if not (goc / "tools").is_dir():
        return []
    lenh = [str(VENV_PY) if VENV_PY.is_file() else sys.executable, "tools/thi_nang_luc_agent.py", "trang-thai", "--json"]
    ra = (doc or _chay)(lenh, 120, goc)
    try:
        tt = json.loads(ra[ra.index("{"):ra.rindex("}") + 1])
        theo = {k: [t for t, x in tt.items() if x["ket"] == k] for k in ("dat", "chua_dat", "chua_thi")}
        if not tt or sum(map(len, theo.values())) != len(tt):
            raise ValueError("không có vai nào, hoặc kết quả lạ")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        _ghi_chet(lenh, f"không đọc được điểm thi của agent ({type(exc).__name__}: {str(exc)[:60]})")
        return []
    xem = "python3 medical-ebm-automation/tools/thi_nang_luc_agent.py trang-thai"
    viec = []
    if theo["chua_dat"]:
        viec.append((1, "🤖", f"{len(theo['chua_dat'])} vai của hệ nghiên cứu thi CHƯA ĐẠT ở bản đang dùng: {_ds_ngan(theo['chua_dat'])}. Tìm câu "
                              "trượt, sửa tệp agent rồi thi lại", xem))
    if theo["chua_thi"]:
        viec.append((2, "🛎", f"{len(theo['chua_thi'])} trên {len(tt)} vai của hệ nghiên cứu chưa thi đúng bản đang dùng: {_ds_ngan(theo['chua_thi'])}. "
                              "Mỗi lượt thi là một agent đơn, chừng năm phút", xem))
    return viec


def giac_quan_skill_theo_chuan(repo: Path = REPO) -> list[tuple[int, str, str, str]]:
    """Skill còn CÂU CHỮ trích phiên bản chuẩn đã bị thay (26/12/2026). Đo: 4 skill dạy CONSORT 2010, ICH E6(R2) hoặc TRIPOD 2015 mà
    không giác quan nào nhắc. Khối tự sinh do `tu_sua_chua` mở PR; câu chữ phải đọc rồi sửa cả đoạn ⇒ việc 🤖 của phiên. Không đọc
    được bản chụp/luật ⇒ giác quan chết (⚪), không im như «đã khớp»."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_cnstc_tdxv", Path(__file__).resolve().parent / "cap_nhat_skill_theo_chuan.py")
        cn = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(cn)
        cu = cn.kiem(repo)["cu"]
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "skill theo chuẩn"], f"{type(exc).__name__}: {str(exc)[:90]}")
        return []
    if not cu:
        return []
    dau = "; ".join(f"{c['tep']}:{c['dong']} «{c['trich']}»" for c in cu[:3])
    return [(2, "🤖", f"{len(cu)} chỗ trong skill còn trích phiên bản chuẩn đã bị thay ({dau}{'…' if len(cu) > 3 else ''}) — đọc và sửa "
                      "cả đoạn theo bản hiện hành, không chỉ đổi số hiệu", "python3 tools/cap_nhat_skill_theo_chuan.py")]


# Tác vụ kiểm tháng chạy mùng 3 ⇒ 31 ngày + 9 ngày ân hạn cho kỳ lỡ.
HAN_TOM_TAT_VAULT_NGAY = 40


def giac_quan_endnote(tinh_trang=None) -> list[tuple]:
    """THƯ VIỆN ENDNOTE (19/10/2026, bác sĩ: «Hãy làm tất cả 6 việc giúp tôi» — việc 6).

    GIAO DỊCH GHI TREO (03/11/2026) là ưu tiên 0 (🔴): EndNote giữ giao dịch chưa commit quá 30 phút — sự cố 02–03/11 mất ~22 giờ
    thay đổi khi EndNote khởi động lại. Canh (ưu tiên 1): thư viện đang dùng nằm trong thư mục đồng bộ (BH206, 24/12/2026), bản dự
    phòng quá hạn, BẢN SAO XUNG ĐỘT đồng bộ và tệp chỉ còn trên mây; cùng nhóm «_Cho thung rac…» còn bản ghi chờ bác sĩ chuyển vào thùng rác, bản ghi chờ bác sĩ
    kéo vào nhóm ĐÃ có (post không cộng thêm được — đo 24/10/2026) và tên nhóm đang có ≥2 nhóm riêng (ưu tiên 2). Nguồn:
    `tools/endnote_suc_khoe.py` — chỉ đọc cơ sở dữ liệu `sdb.eni`, KHÔNG gửi AppleScript tới EndNote (không bật EndNote; riêng
    khoá kẹt ghi đọc hộp thoại modal qua System Events khi EndNote ĐANG chạy — 15/12/2026). Chưa khai thư viện /
    không đọc được ⇒ giác quan chết (⚪), KHÔNG phải «ổn».

    Trả (ưu tiên, nhãn, mô tả, lệnh). Đưa bản ghi vào nhóm ĐÃ có là 🛎 (25/10/2026): AppleScript không làm được nhưng một phiên
    Claude làm được qua giao diện EndNote — `--cho-vao-nhom "<tên>"` hiện bài chờ → chọn từng dòng → Groups › Add References To ›
    <tên> → chạy lại `--cho-vao-nhom` đo theo group_id (đã làm 11 bản ghi/6 nhóm ngày 25/10). Bác sĩ vẫn kéo tay được."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if tinh_trang is None:
            sp = _ilu_mea.spec_from_file_location("_sk_tdxv", Path(__file__).resolve().parent / "endnote_suc_khoe.py")
            sk = _ilu_mea.module_from_spec(sp)
            sp.loader.exec_module(sk)
            tinh_trang = sk.tinh_trang
        kq = tinh_trang()
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "thư viện EndNote"], f"lỗi {type(exc).__name__}")
        return []
    if not kq.get("do_duoc"):
        _ghi_chet(["", "thư viện EndNote"], str(kq.get("ly_do") or "không đo được")[:120])
        return []
    ra = [(1, "👤", f"Thư viện EndNote: {c}", "python3 tools/endnote_suc_khoe.py") for c in kq.get("canh_bao") or []]
    gd = kq.get("giao_dich_mo") or {}
    if gd.get("treo"):  # 🔴 (03/11/2026): giao dịch treo 22 giờ từng bị cuộn lại khi EndNote khởi động lại
        ra.insert(0, (0, "👤", f"Thư viện EndNote: {gd.get('mo_ta') or 'EndNote giữ giao dịch ghi treo'}",
                      "python3 tools/endnote_suc_khoe.py"))
    # 14/12/2026: phiên EndNote KẸT GHI (lệnh ghi chạy không lỗi mà không lưu — 13/12 và 14/12) do một lượt ghi phát hiện, nhớ qua
    # các lượt ở `~/.ebm-endnote-ket-ghi.json` (`tools/endnote_ket_ghi.py`). Trước đó dấu hiệu chỉ nằm trong lượt rồi mất ⇒ hòm việc
    # im lặng như xanh (KN-06). Khoá vắng (bản cũ) ⇒ không suy gì; `khong_do_duoc` ⇒ giác quan chết, KHÔNG phải «không kẹt».
    kg = kq.get("ket_ghi")
    if isinstance(kg, dict):
        tt = kg.get("trang_thai")
        lenh_kg = kg.get("lenh") or "python3 tools/endnote_ket_ghi.py"
        if tt == "ket_ghi":
            # 15/12/2026: nguyên nhân đọc được từ hộp thoại EndNote đang mở («Database Is Read-Only» khi OneDrive đồng bộ thư
            # viện) ⇒ lệnh đi kèm là phép đo đồng bộ (cách chữa: bác sĩ bấm OK → chờ OneDrive xanh → ⌘Q → mở lại).
            if kg.get("nguyen_nhan") in ("thu_vien_chi_doc", "loi_csdl_ghi"):
                lenh_kg = "python3 tools/sync_safety_check.py  ·  python3 tools/endnote_ket_ghi.py"
            ra.insert(0, (0, "👤", f"Thư viện EndNote: {kg.get('mo_ta') or 'phiên EndNote đang kẹt ghi'}", lenh_kg))
        elif tt == "da_khoi_dong_lai":
            ra.append((1, "🛎", f"Thư viện EndNote: {kg.get('mo_ta') or 'EndNote đã khởi động lại sau lần kẹt ghi'}", lenh_kg))
        elif tt == "khong_do_duoc":
            _ghi_chet(["", "trạng thái kẹt ghi EndNote"], str(kg.get("mo_ta") or "không đo được")[:120])
    for n in kq.get("nhom_cho_thung_rac") or []:
        ra.append((2, "👤", f"Nhóm EndNote «{n['ten']}» còn {n['con_o_thu_vien']}/{n['tong']} bản ghi chờ bác sĩ chuyển vào thùng rác",
                   "bấm đúp «Chuyen Nhom Vao Thung Rac.command» ở gốc repo"))
    ra.extend(dong_cho_vao_nhom(kq.get("cho_vao_nhom") or []))
    for n in kq.get("nhom_trung_ten") or []:
        ds = " + ".join(f"{g['so_ban_ghi']}" for g in n["nhom"])
        # 22/12/2026: gộp = xoá nhóm thừa ⇒ khai TQ-15 (`_TQ_GO_TRUNG`, khai báo dưới) + nêu thao tác người và khả năng khôi phục
        # để đủ bốn trụ NTD-00 — dò chữ xếp nhầm TQ-10 (chữ «EndNote») và luôn sinh dòng 🤖 «hoàn thiện gói duyệt».
        ra.append((2, "👤", f"Nhóm EndNote «{n['ten'][:70]}» đang tách {n['so_nhom']} nhóm cùng tên ({ds} bài) — bác sĩ gộp tay: "
                   "kéo bản ghi từ nhóm ít bài sang nhóm còn lại rồi Groups › Delete Group nhóm đã rỗng; xoá nhóm không xoá "
                   "bản ghi (bản ghi còn trong thư viện) — muốn khôi phục được thì sao lưu thư viện trước; hệ không gộp tự động",
                   "python3 tools/endnote_suc_khoe.py", _TQ_GO_TRUNG))
    return ra


# 22/12/2026: gỡ tệp đính kèm / bỏ nhóm thừa là GỠ DỮ LIỆU ⇒ khai TQ-15 ở phần tử thứ 5 (`nguyen_tac_duyet.tham_quyen_khai`).
# Dò chữ xếp nhầm vào TQ-10 (chữ «EndNote») rồi NTD-00 đòi «thao tác chỉ người làm» ⇒ gói luôn «chưa sẵn sàng quyết».
_TQ_GO_TRUNG = {"tham_quyen": "TQ-15"}
NGUONG_MO_COI_MB = 300      # tệp mồ côi trong thư viện EndNote dưới mức này thì không đáng một dòng hòm việc


def giac_quan_endnote_trung_lap(do_fn=None) -> list[tuple]:
    """TRÙNG LẶP TRONG THƯ VIỆN ENDNOTE (nối dây 21/12/2026 — QĐ-4, bác sĩ: «Duyệt theo khuyến nghị»).

    `tools/endnote_trung_lap.py` (I6, 13/12/2026) đo thứ mà `giac_quan_endnote` không đo: nhóm KHÁC tên mà cùng tập bản ghi, PDF
    đính kèm trùng nội dung, bản ghi trùng mã định danh (22/12/2026) — nhưng không đường nào gọi nó (báo cáo `audit/BAO-CAO-CONG-CU-KHONG-DUONG-KICH-HOAT_20261221.md`,
    trái KN-05/KN-06). Chỉ ĐỌC bản sao tạm `sdb.eni` (~1 giây), không AppleScript, không gỡ gì — gỡ trùng là việc bác sĩ làm trong
    EndNote (KN-03). Nhóm trùng TÊN không lặp lại ở đây (đã có dòng riêng của `giac_quan_endnote`).

    Chưa khai thư viện ⇒ KHÔNG dòng nào, KHÔNG phải giác quan chết (kết nối chưa bật — KN-06). Khai rồi mà không đọc được ⇒ giác quan
    chết (⚪), KHÔNG BAO GIỜ «không có trùng». Trả (ưu tiên, nhãn, mô tả, lệnh) như `giac_quan_endnote`."""
    _SO_GIAC_QUAN["chay"] += 1
    lenh = "python3 tools/endnote_trung_lap.py"
    try:
        if do_fn is None:
            sp = _ilu_mea.spec_from_file_location("_etl_tdxv", Path(__file__).resolve().parent / "endnote_trung_lap.py")
            m = _ilu_mea.module_from_spec(sp)
            sp.loader.exec_module(m)
            do_fn = m.do_theo_cau_hinh
        kq, loi, chua_khai = do_fn()
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "trùng lặp thư viện EndNote"], f"lỗi {type(exc).__name__}")
        return []
    if kq is None:
        if not chua_khai:
            _ghi_chet(["", "trùng lặp thư viện EndNote"], str(loi or "không đo được")[:120])
        return []
    ra: list[tuple] = []
    cum_nhom = kq.get("nhom_trung_thanh_vien") or []
    if cum_nhom:
        mau = " · ".join("=".join(f"#{n['group_id']}" for n in c.get("nhom") or []) for c in cum_nhom[:3])
        ra.append((2, "👤", f"EndNote: {len(cum_nhom)} cụm nhóm KHÁC tên mà chứa cùng một tập bản ghi ({mau}"
                   f"{' …' if len(cum_nhom) > 3 else ''}) — bác sĩ giữ một nhóm, bỏ nhóm thừa trong EndNote; bỏ nhóm không "
                   "xoá bản ghi (bản ghi còn trong nhóm giữ lại) — muốn khôi phục được thì sao lưu thư viện trước; hệ không xoá",
                   lenh, _TQ_GO_TRUNG))
    trung = kq.get("ban_ghi_trung") or []
    if trung:
        mau = " · ".join("=".join(f"#{r}" for r in ds) for ds in trung[:3])
        ra.append((2, "👤", f"EndNote: {len(trung)} bài có ≥ 2 bản ghi cùng mã định danh ({mau}{' …' if len(trung) > 3 else ''}) — "
                   "thường do Sync sau khi EndNote kẹt; một phiên Claude so từng cặp rồi gom bản thừa vào nhóm «_Cho thung rac…», bác sĩ "
                   "chuyển nhóm đó vào thùng rác; khôi phục được từ thùng rác; hệ không xoá", lenh, _TQ_GO_TRUNG))
    cum_pdf = (kq.get("pdf") or {}).get("cum") or []
    if cum_pdf:
        nhieu_ban_ghi = [c for c in cum_pdf if len(c.get("rec") or []) > 1]
        mot_ban_ghi = len(cum_pdf) - len(nhieu_ban_ghi)
        thua_mb = sum((c.get("so_tep", 2) - 1) * c.get("kich_thuoc", 0) for c in cum_pdf) / 1048576
        phan = []
        if mot_ban_ghi:
            phan.append(f"{mot_ban_ghi} bản ghi gắn hai bản PDF giống hệt")
        if nhieu_ban_ghi:
            phan.append(f"{len(nhieu_ban_ghi)} PDF gắn vào ≥ 2 bản ghi khác nhau (ứng viên bản ghi trùng)")
        ra.append((3, "👤", f"EndNote: {' · '.join(phan)} — thừa ≈ {thua_mb:.0f} MB; bác sĩ gỡ tệp đính kèm thừa trong EndNote "
                   f"(mã bản ghi: `{lenh}`); bản còn lại giống hệt từng byte nên không mất nội dung — muốn khôi phục được thì "
                   "sao lưu thư viện trước; hệ không gỡ", lenh, _TQ_GO_TRUNG))
    mo_coi = (kq.get("pdf") or {}).get("mo_coi") or {}
    if mo_coi.get("byte", 0) >= NGUONG_MO_COI_MB * 1048576:
        ra.append((3, "👤", f"EndNote: {mo_coi['so']} tệp PDF ({mo_coi['byte'] / 1048576:.0f} MB) nằm trong thư viện mà không bản ghi nào "
                   "còn trỏ tới (tệp cũ để lại sau mỗi lần thay tệp đính kèm) — bác sĩ quyết xoá hay giữ; bản ghi và tệp đang gắn không "
                   "đổi — muốn khôi phục được thì sao lưu thư viện trước; hệ không tự xoá", lenh, _TQ_GO_TRUNG))
    return ra


def giac_quan_tom_tat_vault(doc=None, bay_gio: dt.datetime | None = None, vault_co=None) -> list[tuple[int, str, str, str]]:
    """KHO TÓM TẮT TIẾNG VIỆT ↔ VAULT OBSIDIAN (nối dây 21/12/2026 — QĐ-4, bác sĩ: «Duyệt theo khuyến nghị»).

    `tools/doi_chieu_tom_tat_vault.py` (I8) xếp MỖI bản tóm tắt và MỖI hồ sơ nguồn vault vào đúng một hàng; một lượt mất ~2 phút nên
    hòm việc KHÔNG gọi trực tiếp: tác vụ `kiem-tra-hoan-thien-he-thong-thang` chạy `--ghi` mỗi tháng, giác quan này chỉ ĐỌC
    `state/doi-chieu-tom-tat-vault.json`. Vault chưa có (Obsidian chưa bật) ⇒ im lặng (KN-06). Tệp vắng / hỏng / cũ hơn
    HAN_TOM_TAT_VAULT_NGAY ngày / lượt cuối không đo được ⇒ giác quan chết (⚪), KHÔNG BAO GIỜ «khớp». Lượt cuối có lệch 🔴 ⇒ 🛎
    ưu tiên 2: một phiên Claude điều tra theo `--json` rồi làm mới vault (`xuat_obsidian.py`) — máy làm được, chưa ai chạy.
    «Hồ sơ đôi» (cùng một bài có khoá PMID và khoá DOI) là ĐÚNG THIẾT KẾ, không thành dòng."""
    _SO_GIAC_QUAN["chay"] += 1
    lenh = "python3 tools/doi_chieu_tom_tat_vault.py --ghi"
    try:
        if vault_co is None:
            khai = Path.home() / ".ebm-obsidian-vault.json"
            vault_co = bool(os.environ.get("EBM_OBSIDIAN_VAULT")) or khai.is_file() or (Path.home() / "Obsidian-EBM").is_dir()
        if not vault_co:
            return []
        if doc is None:
            tep = Path(__file__).resolve().parent.parent / "state" / "doi-chieu-tom-tat-vault.json"
            doc = (lambda: json.loads(tep.read_text(encoding="utf-8"))) if tep.is_file() else (lambda: None)
        bg = doc()
    except Exception as exc:  # noqa: BLE001
        _ghi_chet(["", "kho tóm tắt ↔ vault"], f"tệp trạng thái hỏng ({type(exc).__name__}) — chạy lại: {lenh}")
        return []
    if not isinstance(bg, dict):
        _ghi_chet(["", "kho tóm tắt ↔ vault"], f"chưa có lượt đo nào — chạy: {lenh}")
        return []
    try:
        luc = dt.datetime.fromisoformat(str(bg.get("luc")))
        if luc.tzinfo is None:
            luc = luc.astimezone()
        tuoi = ((bay_gio or dt.datetime.now().astimezone()) - luc).total_seconds() / 86400
    except (TypeError, ValueError):
        _ghi_chet(["", "kho tóm tắt ↔ vault"], f"tệp trạng thái thiếu mốc giờ — chạy lại: {lenh}")
        return []
    if tuoi > HAN_TOM_TAT_VAULT_NGAY:
        _ghi_chet(["", "kho tóm tắt ↔ vault"], f"lượt đo cuối đã {int(tuoi)} ngày (> {HAN_TOM_TAT_VAULT_NGAY}) — chạy lại: {lenh}")
        return []
    if not bg.get("do_duoc"):
        _ghi_chet(["", "kho tóm tắt ↔ vault"], f"lượt cuối không đo được: {str(bg.get('loi') or '?')[:80]}")
        return []
    if bg.get("ma") != 1:
        return []
    phan = [f"{bg.get(k)} {nhan}" for k, nhan in (
        ("ho_so_khong_nhan", "hồ sơ vault không nhận bản đã có"), ("muc_chinh_thieu_ho_so", "nguồn chính thiếu hồ sơ"),
        ("ho_so_khong_ban", "hồ sơ ghi «có bản» mà kho không có"), ("thieu_ve", "cặp Word/PDF thiếu một vế"),
        ("hong", "bản hỏng"), ("loi_cong", "phép cộng kiểm sai")) if bg.get(k)]
    return [(2, "🛎", f"Kho tóm tắt tiếng Việt ↔ vault Obsidian lệch (đo {str(bg.get('luc'))[:10]}): "
             f"{' · '.join(phan) or 'có lệch'} — phiên Claude xem `--json` rồi làm mới vault; không phải mất bản tóm tắt", lenh)]


def duong_dan_cau_hinh_obsidian() -> Path | None:
    """`obsidian.json` của máy này — nơi Obsidian ghi danh sách vault nó BIẾT. `EBM_OBSIDIAN_CAU_HINH` thắng (test / máy lạ).
    Mac `~/Library/Application Support/obsidian` · Windows `%APPDATA%\\obsidian` · Linux `$XDG_CONFIG_HOME|~/.config/obsidian`."""
    env = os.environ.get("EBM_OBSIDIAN_CAU_HINH")
    if env:
        return Path(env).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "obsidian" / "obsidian.json"
    if sys.platform.startswith("win"):
        goc_ung_dung = os.environ.get("APPDATA")
        return Path(goc_ung_dung) / "obsidian" / "obsidian.json" if goc_ung_dung else None
    return Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config")) / "obsidian" / "obsidian.json"


def _duong_dan_chuan(p: Path | str) -> str:
    return os.path.normcase(os.path.realpath(os.path.expanduser(str(p))))


def vault_da_dang_ky_trong_obsidian(vault: Path, cau_hinh: Path | None = None) -> bool | None:
    """Obsidian đã BIẾT thư mục vault này chưa? True = đã · False = chưa (mở Obsidian lên là KHÔNG thấy vault này) · None = không
    đo được (không có/không đọc được/sai cấu trúc `obsidian.json`). Chỉ ĐỌC; so đường dẫn sau khi chuẩn hoá (symlink, `..`, dấu `/`)."""
    cau_hinh = cau_hinh if cau_hinh is not None else duong_dan_cau_hinh_obsidian()
    if cau_hinh is None:
        return None
    try:
        d = json.loads(Path(cau_hinh).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    cac_vault = d.get("vaults") if isinstance(d, dict) else None
    if not isinstance(cac_vault, dict):
        return None
    muc_tieu = _duong_dan_chuan(vault)
    for v in cac_vault.values():
        p = v.get("path") if isinstance(v, dict) else None
        if isinstance(p, str) and p and _duong_dan_chuan(p) == muc_tieu:
            return True
    return False


def dong_nguon_can_doc_lai(td: dict, ng, hom_nay: dt.date) -> list[tuple[int, str, str, str]]:
    """Ba việc của lớp «Nguồn» (`obsidian_nguon.py`), hàm thuần: khuyến cáo còn dựa vào nguồn ĐÃ CÓ BẢN MỚI HƠN (👤, bác sĩ đọc bản mới) ·
    hồ sơ nguồn chưa có bản ghi PubMed (🛎) · bộ hướng dẫn định kỳ đã tới kỳ mà sổ ấn bản chưa có (🛎 khi PubMed hỏi được, 👤 khi phải khai
    tay). `td` = khoá `trich_dan` của manifest; thiếu số đo ⇒ không dòng nào (không suy ra «ổn»)."""
    ra: list[tuple[int, str, str, str]] = []
    if int(td.get("co_ban_moi") or 0):
        ra.append((2, "👤", f"Nguồn đã có bản mới hơn: {td['co_ban_moi']} khuyến cáo hiện hành ({td.get('ap_dung') or 0} đang «Áp dụng ngay») còn "
                   "viết theo bản cũ — trang «Nguồn cần đọc lại» trong Obsidian",
                   "python3 tools/ban_ke_nhiem.py --phieu EBM-Dashboards/derivatives/PHIEU-DOI-CHIEU-NGUON-DA-CO-BAN-MOI.md",
                   {"tham_quyen": ["TQ-04"]}))
    if int(td.get("thieu") or 0):
        ra.append((3, "🛎", f"Obsidian: {td['thieu']} hồ sơ nguồn chưa có trích dẫn từ PubMed", "python3 tools/trich_dan_nguon.py --bo-sung"))
    bkn = getattr(ng, "BKN", None)
    for ten, nam, tu_hoi in (bkn.den_ky(bkn.doc_so(), hom_nay) if bkn is not None else []):
        ra.append((3, "🛎" if tu_hoi else "👤", f"{ten}: tới kỳ ra ấn bản {nam}, sổ ấn bản chưa có" + ("" if tu_hoi else " (khai tay, PubMed không có bộ này)"),
                   "python3 tools/ban_ke_nhiem.py --cap-nhat-so --ghi" if tu_hoi else "mở data/huong-dan-ban-ke-nhiem.json, thêm ấn bản %d" % nam))
    return ra


def giac_quan_obsidian(vault: Path | None = None, goc: Path | None = None, bay_gio: dt.datetime | None = None,
                       xuat=None) -> list[tuple[int, str, str, str]]:
    """BẢN SAO OBSIDIAN (01/12/2026, bác sĩ: «đã hoàn thiện và đạt sự tự động tương tự như Endnote chưa»).

    Bản sao một chiều `tools/xuat_obsidian.py` tự làm mới mỗi phiên (`tu_sua_chua` → `--kiem` → `--phong-nen`, nền, có khoá). Chuyện
    cần canh là lúc cơ chế ấy IM LẶNG hỏng: hook tắt, lượt nền chết giữa chừng, cổng liêm chính lỗi — vault cứ cũ dần mà không ai
    thấy (đúng kiểu EndNote từng treo giao dịch 22 giờ không giác quan nào đo). Bốn tín hiệu (tín hiệu (4) thêm 02/12/2026: bản sao
    đã sinh mà Obsidian CHƯA biết thư mục ⇒ 👤 ưu tiên 2; không đọc được `obsidian.json` ⇒ giác quan chết ⚪, KHÔNG phải «ổn»),
    mọi thứ chỉ ĐỌC (không ghi vault, không ghi cấu hình Obsidian):
    (1) vault tồn tại nhưng bị rào từ chối (nằm trong cây OneDrive/iCloud, ~/Documents… hoặc lồng với repo) ⇒ không bao giờ được
    làm mới — 👤 ưu tiên 2; (2) bản sao CŨ (băm dashboard/cổng/sổ rút bài/khuôn lệch manifest) mà đã ≥ HAN_BAN_SAO_OBSIDIAN_CU_GIO giờ
    kể từ lần sinh cuối và KHÔNG có lượt nền đang chạy, hoặc vault đã khởi tạo mà chưa sinh lần nào — 🛎 ưu tiên 2 (máy làm được,
    chưa ai chạy: `--phong-nen`); (3) sổ xác minh nguồn (rút bài) không đọc được ⇒ vault coi MỌI nguồn là «chưa kiểm rút bài» (an
    toàn nhưng suy giảm) — 🤖 ưu tiên 1 (dựng lại sổ là việc của máy; 26/12/2026: trước ghi 👤, trái danh mục NTD-01).

    Chưa bật Obsidian (không có thư mục vault) hoặc máy không có kho chứng cứ ⇒ KHÔNG dòng nào và KHÔNG phải giác quan chết — cùng phán
    quyết với `--kiem`. Bản sao cũ DƯỚI hạn ân hạn ⇒ không dòng (hook phiên kế tiếp làm mới). Cảm biến tự lỗi ⇒ giác quan chết (⚪),
    KHÔNG phải «ổn». Trả (ưu tiên, nhãn, mô tả, lệnh) như `giac_quan_endnote`."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if xuat is None:
            ten_mod = "_xuat_obsidian_tdxv"
            sp = _ilu_mea.spec_from_file_location(ten_mod, Path(__file__).resolve().parent / "xuat_obsidian.py")
            xuat = _ilu_mea.module_from_spec(sp)
            sys.modules[ten_mod] = xuat  # dataclass trong công cụ cần mô-đun đã đăng ký
            sp.loader.exec_module(xuat)
        vault = Path(vault or xuat.vault_mac_dinh()).expanduser()
        if not vault.is_dir():
            return []  # chưa bật Obsidian: không phải việc, cũng không phải giác quan chết
        goc = Path(goc) if goc else xuat.goc_du_lieu(None)
        bay_gio = bay_gio or dt.datetime.now()
        hop_le, ly_do = xuat.vault_hop_le(vault, goc)
        if not hop_le:
            return [(2, "👤", f"Obsidian: vault {vault} bị từ chối nên KHÔNG bao giờ được làm mới ({str(ly_do)[:90]})",
                     "python3 tools/xuat_obsidian.py --kiem", {"tham_quyen": ["TQ-09"]})]
        if not (goc / "EBM-Dashboards").is_dir():
            return []  # máy này không có kho chứng cứ ⇒ không có gì để sao (như `--kiem`)
        ra: list[tuple[int, str, str, str]] = []
        try:
            json.loads((goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            ra.append((1, "🤖", "Obsidian: sổ xác minh nguồn (rút bài) không đọc được — vault coi MỌI nguồn là «chưa kiểm rút bài»",
                       "python3 tools/so_xac_minh_nguon.py --bao-cao"))
        # (5) MÁY CHỦ GHI VAULT + bản xung đột OneDrive (12/12/2026, nhóm A — bác sĩ: «Làm cả A đến F»): chỉ ĐỌC tên tệp, không xoá/đổi tên.
        mc = xuat.xet_may_chu(vault) if hasattr(xuat, "xet_may_chu") else None
        if mc is not None:
            chu = mc.may_chu or {}
            if mc.trang_thai == "hong":
                ra.append((1, "👤", "Obsidian: tệp đánh dấu máy chủ ghi vault HỎNG — vault KHÔNG được làm mới cho tới khi bác sĩ sửa/xoá tệp",
                           "python3 tools/obsidian_may_chu.py kiem", {"tham_quyen": ["TQ-09"]}))
            elif mc.trang_thai == "may_la":
                ra.append((3, "👤", f"Obsidian: máy này ({mc.may_nay.get('ten_may') or '?'}) KHÔNG phải máy chủ ghi vault "
                           f"(máy chủ: {chu.get('ten_may') or '?'}, khai {chu.get('ngay') or '?'}) — chỉ chạy khô; đổi máy chủ cần lời bác sĩ (TQ-09)",
                           "python3 tools/obsidian_may_chu.py kiem", {"tham_quyen": ["TQ-09"]}))
            elif mc.trang_thai == "chua_khai":
                ra.append((3, "👤", "Obsidian: vault nằm trong OneDrive mà CHƯA khai máy chủ ghi — máy khác cùng ghi sẽ sinh bản xung đột "
                           "(khai = lời bác sĩ, TQ-09)", 'python3 tools/obsidian_may_chu.py khai --loi "<lời bác sĩ>"'))
        mf = xuat.doc_manifest(vault)
        xd = xuat.quet_ban_xung_dot(vault, mf, mc) if hasattr(xuat, "quet_ban_xung_dot") else []
        if xd is None and getattr(xuat, "MC", None) is not None:
            _ghi_chet(["", "bản xung đột OneDrive trong vault"], "không quét được")
        elif xd:
            ra.append(dong_xung_dot_vault(xd))
        if mc is not None and not mc.duoc_ghi:
            return ra  # máy này không ghi vault ⇒ độ cũ của bản sao là việc của máy chủ, không xếp 🛎 ở đây
        if not mf:
            ra.append((2, "🛎", f"Obsidian: vault {vault} đã khởi tạo nhưng CHƯA sinh bản sao lần nào",
                       "python3 tools/xuat_obsidian.py --phong-nen"))
            return ra
        # (6) TỆP LẠ trùng tên tệp hệ (21/12/2026): hệ không ghi đè nên các trang đó đứng yên mãi, mà lượt nền in cảnh báo vào hư không
        # (stdout nền = DEVNULL) và `tao_luc` vẫn mới ⇒ tín hiệu «bản sao cũ» không bao giờ bật. Đo thật: «Bản đồ kết nối chứng cứ»
        # đứng ở dữ liệu 20/12 sau khi OneDrive lùi manifest. Chỉ ĐỌC khoá `la` của manifest.
        la = [r for r in (mf.get("la") or []) if isinstance(r, str)]
        if la:
            ra.append((2, "🛎", f"Obsidian: {len(la)} tệp LẠ trùng tên tệp hệ — hệ không ghi đè nên các trang đó đứng yên "
                       f"({_ds_ngan(la, 3)}); khớp băm manifest sao lưu ⇒ nhận lại, ghi chú của bác sĩ ⇒ đổi tên",
                       "python3 tools/xuat_obsidian.py --ap-dung --nhan-tu-manifest <manifest sao lưu>"))
        # (7)(8)(9) NGUỒN CẦN ĐỌC LẠI (22/12/2026): số đo do lượt dựng vault ghi vào manifest; ở đây không đọc lại dashboard, không gọi mạng.
        ra += dong_nguon_can_doc_lai(mf.get("trich_dan") or {}, getattr(xuat, "NG", None), bay_gio.date())
        # (4) bản sao đã sinh nhưng OBSIDIAN CHƯA BIẾT thư mục này ⇒ bác sĩ mở Obsidian lên chỉ thấy vault rỗng (ca thật 02/12/2026:
        # 2804 ghi chú nằm yên ở ~/Obsidian-EBM, Obsidian chỉ đăng ký hai vault khác). Mọi phép đo trước đo phía SINH, không đo phía NGƯỜI.
        dang_ky = vault_da_dang_ky_trong_obsidian(vault)
        if dang_ky is False:
            ra.append((2, "👤", f"Obsidian: bản sao ở {vault} đã sinh nhưng Obsidian CHƯA biết thư mục này — mở Obsidian bác sĩ sẽ thấy vault RỖNG "
                       "(File ▸ Open Vault… ▸ «Mở» ▸ ⌘⇧G ▸ gõ đường dẫn ▸ «Mở»)",
                       f"open -a Obsidian  # rồi mở thư mục {vault} làm vault", {"tham_quyen": ["TQ-10"]}))
        elif dang_ky is None:
            _ghi_chet(["", "vault đã đăng ký trong Obsidian"], "không đọc được obsidian.json")
        cu, vi_sao = xuat.da_cu(vault, goc, bay_gio)
        if cu and not xuat.khoa_dang_chay():
            try:
                gio = (bay_gio - dt.datetime.fromisoformat(str(mf.get("tao_luc")))).total_seconds() / 3600
            except ValueError:
                gio = None
            if gio is None or gio >= HAN_BAN_SAO_OBSIDIAN_CU_GIO:
                tuoi = "không rõ tuổi" if gio is None else f"{int(gio // 24)} ngày {int(gio % 24)} giờ"
                ra.append((2, "🛎", f"Obsidian: bản sao cũ ({tuoi}) — {vi_sao}; lượt làm mới nền đầu phiên không hoàn tất",
                           "python3 tools/xuat_obsidian.py --phong-nen"))
        return ra
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "bản sao Obsidian"], f"lỗi {type(exc).__name__}")
        return []


def _ds_ngan(ids: list, toi_da: int = 6) -> str:
    ids = [str(i) for i in ids]
    return ", ".join(ids[:toi_da]) + (f" … (+{len(ids) - toi_da})" if len(ids) > toi_da else "")


def giac_quan_vong_khoang_trong(goc: Path | None = None, vkt=None) -> list[tuple[int, str, str, str]]:
    """SỔ VÒNG KHOẢNG TRỐNG (12/12/2026, nhóm G6·G7 — bác sĩ: «với các khoảng trống cũng phải tự động hoàn thiện giúp tôi»).

    CHỈ ĐỌC `state/vong-khoang-trong.json` + `state/hang-cho-governor-khoang-trong.json` (`tools/vong_khoang_trong.py::giac_quan`):
    🛎 bản nối tiếp đã lấp khoảng trống mà nguồn «Áp dụng» chưa đồng bộ EndNote ⇒ nạp ở phiên CÓ NGƯỜI (bước ⑧, KN-08 — máy không
    tự ghi EndNote) · 👤 khung PICO [DỰ THẢO] cho khoảng trống tìm ≥ 2 lượt không có ứng viên (không thay bác sĩ qua G0).
    Cờ `EBM_VONG_KHOANG_TRONG` tắt / chưa có sổ ⇒ im lặng (chưa bật ≠ chết); sổ hỏng/cảm biến lỗi ⇒ giác quan chết ⚪ (KN-06)."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if vkt is None:
            ten_mod = "_vong_khoang_trong_tdxv"
            sp = _ilu_mea.spec_from_file_location(ten_mod, Path(__file__).resolve().parent / "vong_khoang_trong.py")
            vkt = _ilu_mea.module_from_spec(sp)
            sys.modules[ten_mod] = vkt
            sp.loader.exec_module(vkt)
        ra, loi = vkt.giac_quan(Path(goc) if goc else REPO)
        if loi:
            _ghi_chet(["", "vòng khoảng trống"], loi[:120])
            return []
        return list(ra)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "vòng khoảng trống"], f"lỗi {type(exc).__name__}")
        return []


def giac_quan_doi_chieu_ba_noi(anh: dict | None = None, bay_gio: dt.datetime | None = None,
                               da_khai_endnote: bool | None = None,
                               tep: Path | None = None) -> list[tuple[int, str, str, str]]:
    """ĐỐI CHIẾU BA NƠI (02/12/2026, bác sĩ: «Kết nối sao thể hiện đồng bộ các trích dẫn áp dụng trong thực hành lâm sàng trong
    Endnote … Xây dựng cơ chế đồng bộ tự động giữa hệ thống nghiên cứu y khoa và cập nhật chứng cứ với Endnote và Obsidian»).

    Trước đây giác quan EndNote canh SỨC KHOẺ thư viện, giác quan gắn tag canh THẺ ★ — nhưng KHÔNG ai hỏi «nguồn chính của mục ÁP
    DỤNG trong dashboard hiện hành có THẬT trong EndNote không»: một nguồn không nạp được (không lấy được metadata ⇒ «KHÔNG nhập bản
    ghi đó») rơi im lặng. Nguồn: ảnh chụp `state/doi-chieu-ba-noi.json` do `tools/doi_chieu_ba_noi.py` ghi (chỉ ĐỌC ở đây; làm mới
    ở nền bởi `tu_sua_chua`). 🔴/👤 nguồn Áp dụng mang thẻ «⛔ Đã rút bài» · 🛎 nguồn Áp dụng chưa có trong EndNote (chạy khô nạp rồi nạp
    — CHỈ phiên có người, KN-08) · 👤 chỉ còn trong thùng rác (bác sĩ quyết khôi phục) · 🛎 có trong EndNote chưa có toàn văn · 🛎 thiếu hồ
    sơ Obsidian · 🛎 tài liệu tham khảo của đề tài chưa có trong EndNote · 🛎 tài liệu tham khảo của đề tài có trong EndNote nhưng chưa
    gắn toàn văn (03/12/2026) · 🛎 bản ghi chỉ khớp qua DOI có ô Accession Number TRỐNG
    (điền PMID có kiểm soát — 03/12/2026; ô mang mã khác như Web of Science KHÔNG phải việc, ảnh chụp cũ chưa có khoá ⇒ im, không
    nhắc mãi) · 🛎 ảnh chụp cũ ≥ HAN_DOI_CHIEU_BA_NOI_CU_GIO giờ. «Thiếu thẻ ★» đã có
    giác quan `giac_quan_gan_tag_endnote` — không lặp ở đây. Chưa khai EndNote và chưa từng đo ⇒ im lặng (CHƯA BẬT, không phải chết);
    không đọc được dashboard/EndNote ⇒ giác quan chết (⚪), KHÔNG phải «đồng bộ». Trả (ưu tiên, nhãn, mô tả, lệnh) như `giac_quan_endnote`."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_dcbn_tdxv", Path(__file__).resolve().parent / "doi_chieu_ba_noi.py")
        dc = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(dc)
        lam_moi = "python3 tools/doi_chieu_ba_noi.py --phong-nen"
        if anh is None:
            anh = dc.doc_anh_chup(tep)
        if anh is None:
            if da_khai_endnote is None:
                spk = _ilu_mea.spec_from_file_location("_sk_dcbn_tdxv", Path(__file__).resolve().parent / "endnote_suc_khoe.py")
                sk = _ilu_mea.module_from_spec(spk)
                spk.loader.exec_module(sk)
                da_khai_endnote = sk.thu_vien_cau_hinh() is not None
            if not da_khai_endnote:
                return []                      # chưa bật EndNote, chưa từng đo ⇒ im lặng
            return [(2, "🛎", "Đối chiếu ba nơi: CHƯA có ảnh chụp (nguồn «Áp dụng» ↔ EndNote ↔ Obsidian chưa từng được so)", lam_moi)]
        he, en = anh.get("he_chung_cu") or {}, anh.get("endnote") or {}
        if not he.get("do_duoc"):
            _ghi_chet(["", "đối chiếu ba nơi"], str(he.get("ly_do") or "không đo được dashboard")[:120])
            return []
        if en.get("bat") and not en.get("do_duoc"):
            _ghi_chet(["", "đối chiếu ba nơi"], "EndNote: " + str(en.get("ly_do") or "không đọc được")[:110])
            return []
        ra: list[tuple[int, str, str, str]] = []
        tuoi = dc.tuoi_gio(anh, bay_gio)
        if tuoi is None or tuoi >= HAN_DOI_CHIEU_BA_NOI_CU_GIO:
            t = "không rõ tuổi" if tuoi is None else f"{int(tuoi // 24)} ngày {int(tuoi % 24)} giờ"
            ra.append((2, "🛎", f"Đối chiếu ba nơi: ảnh chụp cũ ({t}) — lượt làm mới nền đầu phiên không hoàn tất", lam_moi))
        bang = anh.get("bang") or {}
        hang = bang.get("hang") or []
        if en.get("do_duoc"):
            rut = [h["id"] for h in hang if h.get("trang_thai") == "rut_bai_con_apply"]
            if rut:
                ra.append((0, "👤", f"🔴 {len(rut)} nguồn của mục «Áp dụng» mang thẻ «⛔ Đã rút bài» trong EndNote ({_ds_ngan(rut)}) — "
                           "bác sĩ xem; hệ KHÔNG tự đổi decision", "python3 tools/kiem_rut_bai_endnote.py"))
            theo_dash = bang.get("thieu_endnote_theo_dashboard") or {}
            tong_thieu = sum(len(v) for v in theo_dash.values())
            for dash, ids in list(theo_dash.items())[:3]:
                ra.append((2, "🛎", f"EndNote: {len(ids)} nguồn «Áp dụng» chưa có bản ghi ({_ds_ngan(ids, 4)}) — chạy khô nạp, rồi nạp trong phiên có "
                           f"người (chủ đề {dash[:60]})", f"python3 tools/nap_endnote_chu_de.py --file EBM-Dashboards/{dash}"))
            if len(theo_dash) > 3:
                ra.append((2, "🛎", f"EndNote: còn {sum(len(v) for v in list(theo_dash.values())[3:])} nguồn «Áp dụng» chưa có bản ghi ở {len(theo_dash) - 3} "
                           f"chủ đề khác (tổng {tong_thieu})", "python3 tools/doi_chieu_ba_noi.py"))
            rac = [h["id"] for h in hang if h.get("trang_thai") == "chi_trong_thung_rac"]
            if rac:
                ra.append((2, "👤", f"EndNote: {len(rac)} nguồn «Áp dụng» chỉ còn trong THÙNG RÁC ({_ds_ngan(rac)}) — bác sĩ quyết khôi phục "
                           "(hệ không có công cụ khôi phục/xoá)", "python3 tools/doi_chieu_ba_noi.py"))
            tv = [h["id"] for h in hang if h.get("trang_thai") == "thieu_toan_van"]
            if tv:
                pm = [i.split()[1] for i in tv if i.startswith("PMID ")]
                ra.append((3, "🛎", f"EndNote: {len(tv)} nguồn «Áp dụng» có bản ghi nhưng CHƯA có toàn văn ({_ds_ngan(tv)}) — làn gom OA → làn "
                           "Chrome uỷ quyền", "python3 tools/gom_toan_van_dashboard.py --pmid %s --unpaywall" % " ".join(pm[:6]) if pm
                           else "python3 tools/doi_chieu_ba_noi.py"))
            # chỉ ô Accession Number TRỐNG là việc (công cụ điền không bao giờ ghi đè mã khác); ảnh cũ không có khoá ⇒ im
            can = [str(i) for i in bang["can_dien_pmid"]] if isinstance(bang.get("can_dien_pmid"), list) else []
            for d in bang.get("de_tai") or []:
                if isinstance(d.get("can_dien_pmid"), list):
                    can += [f"{d.get('ma')}: {i}" for i in d["can_dien_pmid"]]
            if can:
                ra.append((3, "🛎", f"EndNote: {len(can)} bản ghi chỉ khớp qua DOI, ô Accession Number TRỐNG ({_ds_ngan(can)}) — điền PMID "
                           "có kiểm soát: chạy khô, rồi --ap-dung trong phiên có người", "python3 tools/dien_pmid_endnote.py"))
        ob = [h["id"] for h in hang if h.get("trang_thai") == "thieu_obsidian"]
        if ob and (anh.get("obsidian") or {}).get("do_duoc"):
            ra.append((3, "🛎", f"Obsidian: {len(ob)} nguồn «Áp dụng» chưa có hồ sơ trong vault ({_ds_ngan(ob)})", "python3 tools/xuat_obsidian.py --phong-nen"))
        for d in bang.get("de_tai") or []:
            if d.get("danh_muc_do_duoc") is False:        # không đọc được danh mục ⇒ đề tài KHÔNG ĐO ĐƯỢC, không phải «đủ»
                ra.append((3, "🛎", f"Đề tài {d['ma']}: không đọc được danh mục tài liệu tham khảo — đối chiếu EndNote không đo được "
                           f"({str(d.get('ly_do_danh_muc') or 'không rõ')[:120]})", "python3 tools/doi_chieu_ba_noi.py"))
        if en.get("do_duoc"):
            for d in bang.get("de_tai") or []:
                if d.get("rut_bai"):
                    ra.append((0, "👤", f"🔴 Đề tài {d['ma']}: {len(d['rut_bai'])} tài liệu tham khảo mang thẻ «⛔ Đã rút bài» trong EndNote "
                               f"({_ds_ngan(d['rut_bai'])})", "python3 tools/kiem_rut_bai_endnote.py"))
                if d.get("thieu"):
                    ra.append((2, "🛎", f"Đề tài {d['ma']}: {len(d['thieu'])}/{d.get('so_tltk')} tài liệu tham khảo chưa có trong EndNote "
                               f"({_ds_ngan(d['thieu'])})",
                               # lệnh nạp ĐÚNG danh mục bộ đối chiếu đã đọc; ảnh chụp cũ (chưa có khoá) ⇒ lệnh cũ
                               str(d.get("lenh_nap") or f"python3 tools/nap_endnote_chu_de.py --de-tai {d['ma']}")))
                # TLTK CÓ trong EndNote mà chưa gắn toàn văn (03/12/2026: C1a 14/57 — trước đây không dòng nào nói ra). Chỉ đọc
                # `chi_tiet` (tệp toàn văn CÒN trên đĩa, PDF tóm tắt không tính); ảnh chụp cũ chưa có khoá ⇒ im, không đoán
                ct = d.get("chi_tiet")
                khong_tv = [str(c.get("id")) for c in ct if isinstance(c, dict) and c.get("trang_thai") == "co" and not c.get("tep")] \
                    if isinstance(ct, list) else []
                if khong_tv:
                    pm = [i for i in khong_tv if i.isdigit()]
                    ra.append((3, "🛎", f"Đề tài {d['ma']}: {len(khong_tv)}/{d.get('co_trong_endnote')} tài liệu tham khảo có trong EndNote "
                               f"nhưng CHƯA có toàn văn ({_ds_ngan(khong_tv)}) — làn gom OA → làn Chrome uỷ quyền",
                               "python3 tools/gom_toan_van_dashboard.py --pmid %s --unpaywall" % " ".join(pm[:6]) if pm
                               else "python3 tools/doi_chieu_ba_noi.py"))
                ra.extend(_dong_nhom_de_tai(d))
        for d in bang.get("de_tai") or []:
            # rút bài TLTK chỉ-DOI theo nền Retraction Watch ngoại tuyến (05/12/2026) — không phụ thuộc EndNote; tín hiệu dương mới nêu
            rw = d.get("rw_chi_doi") if isinstance(d.get("rw_chi_doi"), dict) else {}
            duong = [i for i, v in (rw.get("ket_qua") or {}).items() if isinstance(v, dict) and v.get("ket") in ("rut", "eoc")]
            if duong:
                ra.append((0, "👤", f"🔴 Đề tài {d['ma']}: {len(duong)} tài liệu tham khảo chỉ có DOI mang phán quyết rút bài/quan ngại "
                           f"trong nền Retraction Watch (tải {rw.get('ngay_nen') or '?'}) ({_ds_ngan(duong)}) — bác sĩ xem; hệ KHÔNG "
                           "tự đổi đề cương", "python3 tools/doi_chieu_ba_noi.py", {"tham_quyen": ["TQ-06"]}))
        return ra
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "đối chiếu ba nơi"], f"lỗi {type(exc).__name__}")
        return []


def _dong_nhom_de_tai(d: dict) -> list[tuple[int, str, str, str]]:
    """Nhóm EndNote của đề tài ↔ danh mục TLTK hiện hành (05/12/2026; khoá `nhom` của ảnh chụp đối chiếu ba nơi). Đo thật 05/12:
    nhóm C1a 70 bản ghi = 59 TLTK + 11 bản ghi của TLTK đã thay, BTM thừa 1 — trước đây không dòng nào nói ra. Hệ KHÔNG tự dời/
    xoá bản ghi (KN-08: ghi EndNote chỉ phiên có người, chạy khô trước) ⇒ 🛎. Ảnh chụp cũ chưa có khoá ⇒ im, không đoán."""
    n = d.get("nhom")
    if not isinstance(n, dict):
        return []
    ra: list[tuple[int, str, str, str]] = []
    ten = str(n.get("ten") or "")[:70]
    if not n.get("do_duoc"):
        if "cùng tên" in str(n.get("ly_do") or ""):
            ra.append((3, "🛎", f"Đề tài {d.get('ma')}: {str(n.get('ly_do'))[:160]}", "python3 tools/endnote_suc_khoe.py"))
        return ra
    thua = [str(b.get("rec")) for b in n.get("thua") or [] if isinstance(b, dict)]
    if n.get("so_thua"):
        ra.append((3, "🛎", f"Đề tài {d.get('ma')}: nhóm EndNote «{ten}» còn {n['so_thua']} bản ghi KHÔNG còn là tài liệu tham khảo "
                   f"hiện hành (rec {_ds_ngan(thua, 6)}) — dời sang nhóm «… · TLTK đã thay» (KHÔNG xoá) trong phiên có người, chạy "
                   "khô trước; hệ không tự dời", "python3 tools/doi_chieu_ba_noi.py"))
    ngoai = [str(i) for i in n.get("thieu_khoi_nhom") or []]
    if ngoai or n.get("co_nhom") is False:
        ra.append((3, "🛎", f"Đề tài {d.get('ma')}: {len(ngoai)} tài liệu tham khảo có bản ghi EndNote nhưng nằm NGOÀI nhóm «{ten}»"
                   + ("" if n.get("co_nhom") is not False else " (nhóm chưa có)") + (f" ({_ds_ngan(ngoai)})" if ngoai else "")
                   + " — đưa vào nhóm bằng lượt nạp đề tài (chạy khô trước)",
                   str(d.get("lenh_nap") or f"python3 tools/nap_endnote_de_tai.py --study {d.get('ma')}")))
    return ra


def giac_quan_khoa_nguyen_tac(danh_gia=None) -> list[tuple[int, str, str, str]]:
    """KHOÁ CHỐT NGUYÊN TẮC (01/12/2026, bác sĩ: «… khóa chốt các nguyên tắc và chỉ tôi mới có quyền thay đổi và chỉnh
    sửa.»). Nguồn `tools/khoa_nguyen_tac.py` (chỉ ĐỌC `sync/khoa-nguyen-tac.json`). Bộ 🔴 (đã duyệt mà nội dung đổi, nguyên
    văn lời bác sĩ bị sửa, sổ duyệt gãy) ⇒ ưu tiên 0; bộ ⚪ dự thảo chờ duyệt ⇒ GỘP một dòng TQ-11 (giữ hòm ≤ 12 dòng),
    gói 8 thành phần ở lệnh `goi-duyet`. Không đọc được sổ ⇒ giác quan chết (⚪), KHÔNG phải «ổn»."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if danh_gia is None:
            sp = _ilu_mea.spec_from_file_location("_knt_tdxv", Path(__file__).resolve().parent / "khoa_nguyen_tac.py")
            knt = _ilu_mea.module_from_spec(sp)
            sp.loader.exec_module(knt)

            def danh_gia():
                return knt.danh_gia(knt.nap(knt.TEP_SO), knt.REPO)
        kq = danh_gia()
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "khoá nguyên tắc"], f"lỗi {type(exc).__name__}")
        return []
    ra: list[tuple[int, str, str, str]] = []
    do = [x for x in kq["bo"] if x["trang_thai"] in ("DOI_SAU_DUYET", "LECH_NGUYEN_VAN")]
    if do or kq.get("loi_so"):
        ten = ", ".join(f"{x['ma']} {x['ten_ngan']}" for x in do) or "sổ duyệt"
        ra.append((0, "👤", f"Nguyên tắc ĐÃ DUYỆT bị sửa sau duyệt ({ten}) — lời duyệt hết hiệu lực; hệ trả nội dung về "
                   "bản đã duyệt hoặc trình bác sĩ duyệt lại (sync/khoa-nguyen-tac.json)",
                   "python3 tools/khoa_nguyen_tac.py", {"tham_quyen": ["TQ-11"]}))
    chua = [x for x in kq["bo"] if x["trang_thai"] == "CHUA_DUYET"]
    if chua:
        ds = " · ".join(f"{x['ma']} {x['ten_ngan']}" for x in chua)
        ra.append((2, "👤", f"{len(chua)} bộ nguyên tắc mới (dự thảo) chờ bác sĩ duyệt khoá: {ds} — gói 8 thành phần sẵn",
                   "python3 tools/khoa_nguyen_tac.py goi-duyet"))
    return ra


@_co_the_chay_truoc
def giac_quan_tom_tat_word(hang_cho=None) -> list[tuple[int, str, str]]:
    """TÓM TẮT CHỨNG CỨ WORD cho trích dẫn MỚI có PDF (19/10/2026, bác sĩ: «xây dựng cho những chứng cứ sau này, còn hiện tại
    hãy để nguyên»). Bản ghi thuộc mốc «để nguyên» không tính. Việc cần một phiên Claude (đọc toàn văn → kiểm chéo độc lập →
    Word) ⇒ nhãn 🛎. Chưa có mốc / không đọc được thư viện ⇒ giác quan chết (⚪), KHÔNG phải «không có việc»."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if hang_cho is None:
            sp = _ilu_mea.spec_from_file_location("_ttcc_tdxv", Path(__file__).resolve().parent / "tom_tat_chung_cu_word.py")
            tt = _ilu_mea.module_from_spec(sp)
            sp.loader.exec_module(tt)
            tv = tt.mod("sk").thu_vien_cau_hinh()
            if tv is None:
                _ghi_chet(["", "tóm tắt Word chứng cứ mới"], "chưa khai thư viện EndNote")
                return []

            def hang_cho():
                return tt.hang_cho(Path(tv))
        ds = hang_cho()
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "tóm tắt Word chứng cứ mới"], f"lỗi {type(exc).__name__}")
        return []
    if ds is None:
        _ghi_chet(["", "tóm tắt Word chứng cứ mới"], "chưa có mốc «để nguyên»")
        return []
    if not ds:
        return []
    n_cu = sum(1 for x in ds if x.get("nguon_hang_cho") == "ngoai_le_moc")
    n_moi = len(ds) - n_cu
    phan = ([f"{n_moi} trích dẫn MỚI"] if n_moi else []) + (
        [f"{n_cu} bản ghi CŨ tầng ngoại lệ mốc (bác sĩ chọn tóm tắt — `ngoai-le-moc`)"] if n_cu else [])
    # 08/11/2026: chính sách «chỉ ★» (bác sĩ: «tóm tắt Word tiếng Việt chỉ với các chứng cứ áp dụng cho thực hành lâm sàng với độ
    # tin cậy cao và mới nhất») — hàng chờ đã lọc ở `tom_tat_chung_cu_word.hang_cho`, mục mang `sao=True`.
    sao = " ★ Áp dụng – tin cậy cao (mới nhất trước)" if all(x.get("sao") for x in ds) else ""
    return [(2, " + ".join(phan) + sao + " có PDF chờ tóm tắt chứng cứ Word (đọc toàn văn → kiểm chéo độc lập)",
             "python3 tools/tom_tat_chung_cu_word.py hang-cho  # rồi skill cap-nhat-chung-cu-y-khoa bước ⑨")]


@_co_the_chay_truoc
def giac_quan_gan_tag_endnote(ke_hoach=None) -> list[tuple[int, str, str, str]]:
    """GẮN TAG ENDNOTE (07/11/2026, bác sĩ: «mỗi lần đưa trích dẫn vào Endnote sẽ gắn Tab luôn cho tôi … gắn tab với những
    chứng cứ có độ tin cậy cao và áp dụng cho thực hành lâm sàng»). Nguồn: `tools/gan_tag_endnote.py` (chỉ đọc sdb.eni + dashboard).
    Bản ghi×tag còn thiếu / tag Áp dụng thừa / tag chưa tạo / bản ghi chưa phân loại (không nhóm, không tag) ⇒ 🛎 (phiên
    Claude làm qua giao diện — EndNote không có lệnh AppleScript cho tag); nhóm chưa ánh xạ, tag trùng tên ⇒ 👤 (bác sĩ quyết); bản ghi rời nhóm chủ đề ⇒ 🛎; bài ĐÃ RÚT ⇒ 👤 ưu tiên 0. Không đo
    được ⇒ giác quan chết (⚪), KHÔNG phải «đủ tag».
    Trả (ưu tiên, nhãn, mô tả, lệnh) như `giac_quan_endnote`."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if ke_hoach is None:
            sp = _ilu_mea.spec_from_file_location("_gte_tdxv", Path(__file__).resolve().parent / "gan_tag_endnote.py")
            gt = _ilu_mea.module_from_spec(sp)
            sp.loader.exec_module(gt)
            ke_hoach = gt.ke_hoach_thu_vien
        kh = ke_hoach()
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "gắn tag EndNote"], f"lỗi {type(exc).__name__}")
        return []
    if not kh.get("do_duoc"):
        _ghi_chet(["", "gắn tag EndNote"], str(kh.get("ly_do") or "không đo được")[:120])
        return []
    lenh = "python3 tools/gan_tag_endnote.py  # rồi --huong-dan (phiên Claude kéo-thả, chế độ nền)"
    ra = []
    so = sum(len(v) for v in (kh.get("thieu") or {}).values())
    if so or kh.get("thua_ap_dung"):
        phan = ([f"{so} cặp bản ghi×tag chờ gắn ({len(kh['thieu'])} tag)"] if so else []) + (
            [f"{len(kh['thua_ap_dung'])} bản ghi thừa tag Áp dụng – tin cậy cao"] if kh.get("thua_ap_dung") else [])
        ra.append((2, "🛎", "EndNote: " + " · ".join(phan) + " — phiên Claude kéo-thả qua giao diện", lenh))
    if kh.get("tag_chua_tao"):
        ra.append((2, "🛎", f"EndNote: cần tạo tag {', '.join(kh['tag_chua_tao'])} (Tags › Create Tag…)", lenh))
    if kh.get("nhom_chua_anh_xa"):
        ra.append((3, "👤", f"EndNote: {len(kh['nhom_chua_anh_xa'])} nhóm chưa ánh xạ tag — bác sĩ chọn tag, ghi vào "
                   "sync/endnote-tag-theo-nhom.json", lenh))
    if kh.get("chua_phan_loai"):
        ra.append((2, "🛎", f"EndNote: {len(kh['chua_phan_loai'])} bản ghi chưa phân loại (không nhóm, không tag) — đưa về "
                   "nhóm chủ đề hoặc ghi tag vào sync/endnote-tag-ban-ghi-le.json rồi kéo", lenh))
    if kh.get("roi_nhom"):
        ra.append((2, "🛎", f"EndNote: {len(kh['roi_nhom'])} bản ghi rời nhóm chủ đề (mang khoá chủ đề mà không thuộc nhóm "
                   "nào — vd sau đồng bộ online) — ghi hàng chờ rồi kéo về nhóm",
                   "python3 tools/gan_tag_endnote.py --dua-ve-nhom  # rồi nap_endnote_chu_de.py --cho-vao-nhom"))
    if kh.get("tag_trung"):
        ra.append((3, "👤", f"EndNote: tag trùng tên {', '.join(kh['tag_trung'])} — bác sĩ quyết gộp", lenh))
    ra += _rut_bai_endnote(kh.get("kiem_rut_bai"))
    return ra


def _rut_bai_endnote(rb: dict | None) -> list[tuple[int, str, str, str]]:
    """Phần CANH RÚT BÀI của kế hoạch gắn tag (07/11/2026, bác sĩ chọn «Làm 1 và 2»): bài ĐÃ RÚT trong thư viện ⇒ 👤 ưu tiên 0
    (cùng mức «nguồn rút-bỏ-hẳn đang được trích»); Expression of concern ⇒ 👤; nền Retraction Watch quá hạn ⇒ 🤖 (máy làm mới
    được); không đo được ⇒ giác quan chết (⚪) — KHÔNG BAO GIỜ thành «không có bài rút»."""
    if not rb:
        return []
    if not rb.get("do_duoc"):
        _ghi_chet(["", "rút bài EndNote"], str(rb.get("ly_do") or "không đo được")[:120])
        return []
    lenh = "python3 tools/kiem_rut_bai_endnote.py"
    ra = []
    if rb.get("rut"):
        so = ", ".join(str(m["rec"]) for m in rb["rut"][:15])
        ra.append((0, "👤", f"EndNote: {len(rb['rut'])} bản ghi ĐÃ RÚT (Retraction Watch) — recNum {so}: bác sĩ xem; tag «⛔ Đã "
                   "rút bài» chờ gắn, tag ★ Áp dụng phải gỡ", lenh))
    if rb.get("eoc"):
        ra.append((1, "👤", f"EndNote: {len(rb['eoc'])} bản ghi có Expression of concern — bác sĩ xem", lenh))
    if rb.get("qua_han"):
        tuoi = rb.get("tuoi_ngay")
        ra.append((2, "🤖", f"Nền Retraction Watch {'?' if tuoi is None else f'{tuoi:.0f}'} ngày tuổi (hạn 30) — làm mới để canh "
                   "rút bài cho EndNote và dashboard", "python3 medical-ebm-automation/tools/tai_retraction_watch.py"))
    return ra


def giac_quan_toan_van_the_tuan(queue_dir: Path, dash_dir: Path, hom_nay: dt.date | None = None) -> list[tuple[int, str, str]]:
    """Thẻ của gói duyệt MỚI NHẤT (≤ 35 ngày — nhịp tháng từ 13/11/2026, trước ≤ 14) chỉ có TÓM TẮT vì bài không có bản OA (02/10/2026, bác sĩ yêu cầu).

    Đo W40: 5/7 thẻ «chỉ tóm tắt» ⇒ trần «Cân nhắc». Hầu hết nhà xuất bản chặn truy cập tự động (đo 02/10) nên đường duy nhất là làn
    CÓ NGƯỜI: Claude mở trình duyệt, bác sĩ tự vượt chặn/đăng nhập, Claude trích xuất có cấu trúc (`tools/doc_toan_van_co_nguoi.py`).
    Ngoại tuyến — chỉ soi kho `EBM-Dashboards/toan_van_oa/`. Vắng kho/công cụ hỏng ⇒ giác quan chết (⚪), KHÔNG phải «đủ toàn văn»."""
    _SO_GIAC_QUAN["chay"] += 1
    hom_nay = hom_nay or dt.date.today()
    if not queue_dir.is_dir():
        _ghi_chet(["", "toàn văn thẻ tuần"], "không có queue/ ở cây này")
        return []
    goi = sorted(queue_dir.glob("tuan-*.md"))
    if not goi:
        return []
    moi = goi[-1]
    if (hom_nay - dt.date.fromtimestamp(moi.stat().st_mtime)).days > 35:
        return []
    kho = dash_dir / "toan_van_oa"
    if not kho.is_dir():
        _ghi_chet(["", "toàn văn thẻ tuần"], "không có EBM-Dashboards/toan_van_oa ở cây này")
        return []
    try:
        sp = _ilu_mea.spec_from_file_location("_dtv_tdxv", Path(__file__).resolve().parent / "doc_toan_van_co_nguoi.py")
        dtv = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(dtv)
        pmids = dtv.pmid_cua_queue(moi)
        bp = dtv.bao_phu_cuc_bo(pmids, kho, hom_nay)
        # Bộ trạng thái ĐÃ PHỦ lấy từ chính công cụ (một nguồn sự thật). 03/10/2026: «bac_si_da_doc_truc_tiep» — bác sĩ đã tự đọc
        # bài NXB cấm AI và ghi kết luận ⇒ không còn là việc treo, dù máy vẫn không có toàn văn.
        da_phu = set(dtv.TRANG_THAI_DA_PHU)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "toàn văn thẻ tuần"], f"lỗi {type(exc).__name__}")
        return []
    chua = [pm for pm, t in bp.items() if t not in da_phu and t != "khong_truy_cap"]
    if not chua:
        return []
    return [(3, f"{len(chua)}/{len(pmids)} thẻ gói {moi.stem} chỉ có TÓM TẮT (không có bản OA) — bài của NXB cho phép: Claude mở "
             f"trình duyệt, bác sĩ tự vượt chặn/đăng nhập; bài Elsevier/ADA (điều khoản cấm AI): bác sĩ đọc trực tiếp rồi ghi "
             f"`--bac-si-da-doc <PMID> --ghi-chu \"<kết luận>\" --ghi`; tới lúc đó thẻ giữ trần «Cân nhắc»",
             f"python3 tools/doc_toan_van_co_nguoi.py --queue queue/{moi.name}  # rồi --huong-dan")]


def giac_quan_lich_nen_theo_noi_chay(log_tuan: Path) -> list[tuple[int, str]]:
    """Bọc `giac_quan_lich_nen` theo nơi chạy (26/09/2026).

    Phiên Cloud: log thu thập chỉ nằm trên máy chạy lịch (ngoài git) — vắng tệp ở đây là «KHÔNG ĐO
    ĐƯỢC» (ghi giác quan chết ⇒ ⚪, bảng không in «đủ rồi»), KHÔNG phải «chưa từng chạy» (🔴 giả mỗi
    phiên Cloud). Trên máy thật, hoặc khi tệp CÓ mặt, giữ nguyên phán quyết của hàm gốc.
    """
    if la_phien_cloud() and not log_tuan.exists():
        _ghi_chet(["", "log giám sát tuần"], "phiên Cloud — log chỉ có trên máy chạy lịch")
        return []
    return giac_quan_lich_nen(log_tuan)


def giac_quan_lich_nen(log_tuan: Path,
                       hom_nay: dt.date | None = None,
                       ngay_lich_tuan: int = 0,
                       bay_gio: dt.datetime | None = None) -> list[tuple[int, str]]:
    """Kỳ lịch tuần có NỔ thật không — đọc dòng «KẾT THÚC … tổng thể=PASS» trong log.

    Trả [(ưu tiên, mô tả)]. Ba mức theo tuổi lượt PASS cuối: ≤7 ngày mà kỳ lịch
    tuần vừa qua không nổ → 2 (nhắc, dữ liệu vẫn tươi nhờ watchdog mở-phiên);
    8–10 ngày → 1 (chạy bù); >10 hoặc không đọc được lượt PASS nào → 0.
    Hàm thuần nhận đường log + ngày để chốt BH đột biến được bằng file tạm.

    `ngay_lich_tuan` (thứ trong tuần, T2=0…CN=6) PHẢI khớp cron THẬT của tác vụ
    `thu-thap-tuan-an-toan-thuoc` — mặc định 0 (thứ Hai, cron "0 18 * * 1").
    ĐÍNH CHÍNH 12/09/2026 (BH-lịch-nền): hằng số cũ viết cứng 5 (thứ Bảy) từ
    16/08/2026 — MỘT NGÀY TRƯỚC khi lịch đổi sang thứ Hai (17/08/2026) — và
    chưa từng được cập nhật theo, khiến hàm báo "KHÔNG nổ" GIẢ mỗi thứ Bảy dù
    kỳ thứ Hai thật đã chạy PASS đúng hẹn. Đổi từ hằng số ẩn sang tham số có
    tên, để lần đổi lịch sau chỉ cần sửa MỘT chỗ thay vì một số không giải
    thích được ý nghĩa.

    `bay_gio` (giờ đang chạy): ĐÍNH CHÍNH 26/10/2026 — gọi lúc 17:18 thứ Hai, hàm báo «kỳ thứ Hai vừa qua
    KHÔNG nổ» dù tác vụ 18:00 hôm đó CHƯA tới giờ (lượt 19/10 PASS). Kỳ của CHÍNH ngày lịch chưa đến hạn khi
    ngày đó chưa hết: lượt 18:00 có thể chưa nổ hoặc đang chạy (đo 12/10: 1 giờ 48 phút) ⇒ trong ngày lịch
    xét kỳ TUẦN TRƯỚC. Không truyền `hom_nay` thì lấy giờ máy; chỉ truyền `hom_nay` (chốt BH, test thuần) =
    đánh giá lúc HẾT ngày đó — giữ hành vi cũ.
    """
    if hom_nay is None:
        bay_gio = bay_gio or dt.datetime.now()
        hom_nay = bay_gio.date()
    try:
        dong = log_tuan.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return [(0, "Log giám sát tuần KHÔNG ĐỌC ĐƯỢC — chưa từng chạy trên máy này?")]
    ngay_pass = None
    for ln in reversed(dong):
        if "KẾT THÚC" in ln and "tổng thể=PASS" in ln:
            m = re.search(r"(\d{4}-\d{2}-\d{2})", ln)
            if m:
                ngay_pass = dt.date.fromisoformat(m.group(1))
            break
    if ngay_pass is None:
        return [(0, "Log tuần không có lượt PASS nào — giám sát chưa từng chạy trọn")]
    tuoi = (hom_nay - ngay_pass).days
    # ngày lịch tuần gần nhất đã qua; đúng ngày đó thì chính hôm nay
    ky_gan_nhat = hom_nay - dt.timedelta(days=(hom_nay.weekday() - ngay_lich_tuan) % 7)
    if bay_gio is not None and ky_gan_nhat == hom_nay:
        ky_gan_nhat -= dt.timedelta(days=7)  # ngày lịch chưa hết ⇒ kỳ hôm nay chưa đến hạn
    lo_ky = ngay_pass < ky_gan_nhat <= hom_nay
    if tuoi > 10:
        return [(0, f"Giám sát tuần quá hạn {tuoi} ngày (PASS cuối {ngay_pass}) — chạy bù NGAY")]
    if tuoi > 7:
        return [(1, f"Giám sát tuần {tuoi} ngày tuổi (PASS cuối {ngay_pass}) — kỳ lịch đã lỡ, chạy bù")]
    if lo_ky:
        return [(2, f"Kỳ lịch thứ Hai vừa qua KHÔNG nổ (máy không thức?) — dữ liệu vẫn tươi "
                    f"(PASS {ngay_pass}, {tuoi} ngày), nhưng lịch nền đang không tự chạy")]
    return []


def phan_loai_lich_nen(phat_hien: list[dict]) -> tuple[list[tuple[int, str, str, str]], list[str]]:
    """(việc 🛎, dòng thông tin ⓘ) từ phát hiện của `kiem_lich_nen.kiem()` (02/10/2026, HV-08).

    Kỳ CŨ đã lỡ mà kỳ sau đã chạy lại (uu ≥ 2) KHÔNG phải việc: «Run now» lúc này vô ích (kỳ sau đã chạy, vòng quét dùng con trỏ
    tăng dần nên không hở cửa sổ). Đo: «kỳ 14/09» lặp 28 lần ở 15 phiên. Gộp thành MỘT dòng ⓘ, không tính vào danh sách việc.

    16/12/2026: mức «thieu_tac_vu» (tác vụ đã khai mà CHƯA tạo/đã bị xoá trong app trên máy chạy lịch) là việc 👤 TQ-09 — máy
    không tạo tác vụ thay bác sĩ, «Run now» không có gì để bấm ⇒ không xếp 🛎."""
    viec = [(p["uu"], "👤", p["thong_diep"] + " (TQ-09)",
             f"python3 tools/kiem_lich_nen.py  # tạo tác vụ trong app theo sync/scheduled-tasks/{p.get('id', '<id>')}/SKILL.md",
             {"tham_quyen": ["TQ-09"]})
            if p.get("muc") == "thieu_tac_vu" else
            # 21/12/2026: vùng mù / thiếu nguồn git là việc của MÁY (khai sổ kỳ vọng, chép SKILL vào git qua PR) — không «Run now».
            (p["uu"], "🤖", p["thong_diep"],
             "python3 tools/kiem_lich_nen.py  # khai sync/lich-nen-ky-vong.json + sync/scheduled-tasks/<id>/SKILL.md qua PR")
            if p.get("muc") in ("vung_mu", "thieu_nguon_git") else
            # 22/12/2026: app trỏ tới SKILL.md không còn trên đĩa ⇒ kỳ kế không khởi động được; chép lại từ nguồn git là việc của máy.
            (p["uu"], "🤖", p["thong_diep"], "python3 tools/dong_bo_tac_vu_lich.py --ap-dung")
            if p.get("muc") == "mat_tep" else
            (p["uu"], "🛎", p["thong_diep"], "python3 tools/kiem_lich_nen.py  # rồi list_scheduled_tasks (bị xoá/tắt?) + «Run now»")
            for p in phat_hien if p["uu"] < 2]
    cu = sum(1 for p in phat_hien if p["uu"] >= 2)
    tt = [f"{cu} kỳ lịch nền CŨ đã lỡ nhưng kỳ sau đã chạy lại — không còn việc phải làm "
          "(chi tiết: python3 tools/kiem_lich_nen.py)"] if cu else []
    return viec, tt


def muc_chua_do_lich_nen(khong_do_duoc) -> list[str]:
    """Dòng ⚪ «chưa đo được» từ `khong_do_duoc` của `kiem_lich_nen.kiem()` (14/11/2026, sau thẩm định #356). Thuần.

    Vì sao: bảng chỉ đọc `phat_hien` của cảm biến người chết ⇒ mọi mục «không đo được» (kỳ có KẾT THÚC mà không đọc được mã — trạng
    thái ⚪ mới của #356 —, tác vụ trước mốc dấu vết, máy không có bản chạy, log/thư mục vắng, loại dấu vết lạ) biến mất, và bảng
    vẫn in «🟢 KHÔNG CÒN VIỆC NÀO» — chỉ số gộp đọc thành kết luận về toàn bộ. Nay MỖI mục thành một dòng ⚪ (không phải việc: không
    có lệnh nào làm nó hết ⚪ ngay, nên không đẩy vào danh sách việc 🛎). Kiểu sai (không phải danh sách) ⇒ MỘT dòng ⚪ nói rõ,
    không bao giờ coi là rỗng."""
    if not isinstance(khong_do_duoc, (list, tuple)):
        return [f"lịch nền — khong_do_duoc sai kiểu ({type(khong_do_duoc).__name__}), không đọc được phần chưa đo "
                "(chi tiết: python3 tools/kiem_lich_nen.py)"]
    return [f"lịch nền — {str(x)[:220]}" for x in khong_do_duoc]


def giac_quan_an_toan_thuoc_tuan(tep: Path | None = None, hom_nay: dt.date | None = None) -> list[tuple[int, str, str, str]]:
    """AN TOÀN THUỐC TUẦN (22/12/2026, bác sĩ: «An toàn thuốc hằng tuần: FDA, EMA, MHRA, Bộ Y tế; chỉ báo thuốc dùng ở ngoại trú»).
    CHỈ ĐỌC bản tóm tắt của repo y khoa: 🛎 khi báo cáo quá hạn, cơ quan không đọc được hoặc lượt không có dữ liệu thật · ⓘ số mục
    ngoại trú (nội dung đọc ở Hòm thư) · ⚪ khi chưa có/không đọc được bản tóm tắt."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_attt_tdxv", Path(__file__).resolve().parent / "an_toan_thuoc_tuan.py")
        at = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(at)
        if tep is None:
            goc = at.thu_muc_bao_cao()
            tep = goc / at.TEN_TEP if goc else None
        ra, tt, chua = at.viec(*at.doc(tep), hom_nay or dt.date.today())
    except Exception as _exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "an toàn thuốc tuần"], f"lỗi {type(_exc).__name__}")
        return []
    _THONG_TIN.extend(tt)
    _CHUA_DO.extend(chua)
    return ra


def giac_quan_canh_bao_thuoc_khuyen_cao(state: Path | None = None, hom_nay: dt.date | None = None) -> list[tuple[int, str, str, str]]:
    """CẢNH BÁO THUỐC ↔ KHUYẾN CÁO (23/12/2026). Chỉ đọc ảnh chụp và sổ đối chiếu của `canh_bao_thuoc_khuyen_cao.py`: 👤 khi đã đọc và thấy khuyến
    cáo cần bổ sung · 🛎 khi còn cảnh báo chạm khuyến cáo mà chưa ai đối chiếu · ⚪ khi chưa có ảnh chụp hoặc ảnh, sổ hỏng."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_cbkc_tdxv", Path(__file__).resolve().parent / "canh_bao_thuoc_khuyen_cao.py")
        cb = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(cb)
        ra, tt, chua = cb.viec(state or REPO / "state", hom_nay or dt.date.today())
    except Exception as _exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "cảnh báo thuốc ↔ khuyến cáo"], f"lỗi {type(_exc).__name__}")
        return []
    _THONG_TIN.extend(tt)
    _CHUA_DO.extend(chua)
    return ra


def giac_quan_nhat_quan_lien_bang(state: Path | None = None, hom_nay: dt.date | None = None) -> list[tuple[int, str, str, str]]:
    """CÙNG NGHIÊN CỨU, NHIỀU BẢNG (BH204, 23/12/2026). Chỉ đọc ảnh chụp của `kiem_nhat_quan_lien_bang.py`: 👤 nghiên cứu bị ghi khác nhau ·
    🛎 mục còn dẫn hướng dẫn cũ, bản hướng dẫn mới chưa vào sổ · ⚪ khi chưa đo, đo đã lâu hoặc chưa hỏi được PubMed."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_nqlb_tdxv", Path(__file__).resolve().parent / "kiem_nhat_quan_lien_bang.py")
        nq = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(nq)
        ra, tt, chua = nq.viec(state or REPO / "state", hom_nay or dt.date.today())
    except Exception as _exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "nhất quán giữa các bảng"], f"lỗi {type(_exc).__name__}")
        return []
    _THONG_TIN.extend(tt)
    _CHUA_DO.extend(chua)
    return ra


def giac_quan_bhyt_byt(state: Path | None = None, hom_nay: dt.date | None = None) -> list[tuple[int, str, str, str]]:
    """VĂN BẢN MỚI CỦA BỘ Y TẾ (BH202, 23/12/2026). Chỉ đọc ảnh chụp của `tra_bhyt_byt.py`: 🛎 thông tư về thuốc, bảo hiểm y tế hoặc hướng dẫn
    điều trị chưa vào sổ · ⚪ khi chưa dò, dò hỏng, hoặc hiệu lực danh mục đã lâu chưa kiểm lại."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_bhyt_tdxv", Path(__file__).resolve().parent / "tra_bhyt_byt.py")
        bb = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(bb)
        ra, tt, chua = bb.viec(state or REPO / "state", hom_nay or dt.date.today())
    except Exception as _exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "văn bản mới của Bộ Y tế"], f"lỗi {type(_exc).__name__}")
        return []
    _THONG_TIN.extend(tt)
    _CHUA_DO.extend(chua)
    return ra


def giac_quan_o_an_toan_thuoc(state: Path | None = None, hom_nay: dt.date | None = None) -> list[tuple[int, str, str, str]]:
    """Ô AN TOÀN THEO NHÃN THUỐC (BH203, 23/12/2026). Chỉ đọc ảnh chụp của `o_an_toan_thuoc.py`: 🛎 nhãn FDA đổi làm câu mất căn cứ, ô chép câu
    cũ, mục «Áp dụng» còn trống ô an toàn · ⚪ khi chưa hỏi, hỏi hỏng hoặc hỏi đã lâu."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_oat_tdxv", Path(__file__).resolve().parent / "o_an_toan_thuoc.py")
        oat = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(oat)
        ra, tt, chua = oat.viec(state or REPO / "state", hom_nay or dt.date.today())
    except Exception as _exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "ô an toàn theo nhãn thuốc"], f"lỗi {type(_exc).__name__}")
        return []
    _THONG_TIN.extend(tt)
    _CHUA_DO.extend(chua)
    return ra


def giac_quan_nguoi_chet_lich_nen(kiem_fn=None) -> list[tuple[int, str, str, str]]:
    """⑦f CẢM BIẾN NGƯỜI CHẾT lịch nền (T2-01) — tách khỏi `main()` 14/11/2026 để nối dây kiểm được. CHỈ ĐỌC.

    `phat_hien` ⇒ việc 🛎 + dòng ⓘ qua `phan_loai_lich_nen` (không đổi); `khong_do_duoc` ⇒ dòng ⚪ «chưa đo được» vào `_CHUA_DO`
    qua `muc_chua_do_lich_nen`. Công cụ hỏng / kết quả thiếu khoá ⇒ giác quan chết (⚪), không ghi nửa chừng. `kiem_fn` chỉ để test
    thay phép đo (không đọc log/sổ thật)."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        if kiem_fn is None:
            _sp_kln = _ilu_mea.spec_from_file_location("_kln_tdxv", Path(__file__).resolve().parent / "kiem_lich_nen.py")
            _kln = _ilu_mea.module_from_spec(_sp_kln)
            _sp_kln.loader.exec_module(_kln)
            _kq_kln = _kln.kiem()
        else:
            _kq_kln = kiem_fn()
        _viec, _tt = phan_loai_lich_nen(_kq_kln["phat_hien"])
        _chua = muc_chua_do_lich_nen(_kq_kln["khong_do_duoc"])
    except Exception as _exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra, không được im lặng
        _ghi_chet(["python3", "tools/kiem_lich_nen.py"], f"lỗi {type(_exc).__name__}")
        return []
    _THONG_TIN.extend(_tt)
    _CHUA_DO.extend(_chua)
    return _viec


# ---------------------------------------------------------------------------------------------------------------------
# BỘ CANH NỀN (14/11/2026): ba công cụ chỉ có giá trị khi CHẠY NỀN — không cài thì không ai canh, cài mà hỏng thì im lặng.
# ---------------------------------------------------------------------------------------------------------------------
# Thư mục agent launchd của người dùng — hằng mô-đun, ĐỌC LÚC GỌI (test vá hằng này; không chốt làm mặc định tham số).
LAUNCH_AGENTS = Path.home() / "Library" / "LaunchAgents"
# (tệp công cụ, mô tả ngắn). Nhãn launchd KHÔNG viết lại ở đây: đọc hằng `NHAN_LAUNCHD` trong mã nguồn chính công cụ (ast,
# không import) ⇒ công cụ đổi nhãn thì giác quan đổi theo; không đọc được nhãn ⇒ ⚪, không đoán.
BO_CANH_NEN = (
    ("canh_dia_onedrive.py", "canh đĩa + log OneDrive, mỗi 5 phút"),
    ("canh_mang_vpn.py", "canh mạng/VPN, mỗi phút"),
    ("canh_lich_nen_email.py", "canh lịch nền qua email, mỗi ngày 09:00"),
)
_TEP_CANH_EMAIL = "canh_lich_nen_email.py"


def _nhan_launchd(tep: Path) -> str | None:
    """Giá trị hằng `NHAN_LAUNCHD = "<chuỗi>"` ở cấp mô-đun của một công cụ; None khi thiếu tệp / không phân tích được."""
    try:
        cay = ast.parse(tep.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return None
    for nut in cay.body:
        if (isinstance(nut, ast.Assign) and len(nut.targets) == 1 and isinstance(nut.targets[0], ast.Name)
                and nut.targets[0].id == "NHAN_LAUNCHD" and isinstance(nut.value, ast.Constant)
                and isinstance(nut.value.value, str) and nut.value.value.strip()):
            return nut.value.value
    return None


def _da_cai_plist(thu_muc: Path, nhan: str) -> bool | None:
    """Có tệp `<nhan>.plist` trong thư mục LaunchAgents không — đúng phép đo `da_cai_launchd()` của ba công cụ, nhưng KHÔNG
    nuốt lỗi: `Path.is_file()` trả False cả khi bị từ chối quyền đọc (⇒ «chưa cài» giả). Vắng tệp/vắng thư mục ⇒ False (đo
    được: chưa cài); lỗi khác (quyền, đường dẫn hỏng) ⇒ None = KHÔNG ĐO ĐƯỢC. Tệp `.plist.disabled-*` không tính là đã cài."""
    try:
        return stat.S_ISREG((thu_muc / f"{nhan}.plist").stat().st_mode)
    except FileNotFoundError:
        return False
    except OSError:
        return None


def _bo_dau_trang_thai(dong: str) -> str:
    """Bỏ biểu tượng trạng thái đầu dòng của công cụ (🟢🟡⚪) — bảng tự in 🔴/🟠/🟡 theo ưu tiên."""
    return re.sub(r"^\s*(?:🟢|🟡|⚪|🔴)\s*", "", dong or "")


def giac_quan_quyen_lich_nen(kiem_fn=None) -> list[tuple[int, str, str, str]]:
    """QUYỀN LƯỢT LỊCH (⑦f-bis, 28/10/2026, BH173) — báo TRƯỚC kỳ, CHỈ ĐỌC.

    ⑦f (cảm biến người chết) chỉ thấy SAU khi kỳ đã lỡ; lượt lịch không có ai bấm «cho phép» nên lệnh chưa nằm trong
    permissions.allow cắt ngang lượt mà vẫn ghi «succeeded» (W44). Năm nhánh của `quyen_lich_nen.kiem()`:
      · `thieu_khai` ⇒ 👤 (lệnh SKILL.md chưa khai — khai thêm là quyết định của bác sĩ);
      · `thieu_may` ⇒ 🤖 (quy tắc đã khai mà máy chưa áp — `--ap-dung` chỉ thêm đúng mục đã khai);
      · `thieu_thu` ⇒ 👤 (24/12/2026: lệnh của phần chạy thử có hạn, thiếu thì chỉ bỏ phần thử);
      · `sai_che_do` ⇒ 👤 (28/12/2026: tác vụ khai chạy ở chế độ «auto» mà ứng dụng để chế độ khác);
      · `khong_do` ⇒ ⚪ giác quan chết (14/11/2026): trước đó nhánh này IM — máy không phải nền tảng đã khai, tệp khai/SKILL/
        settings hỏng hay vắng thì bảng không nói gì, đọc như «quyền đủ». «Không đo được» không bao giờ là «đủ» (BH08).
    Công cụ hỏng (ngoại lệ) ⇒ ⚪ như mọi giác quan. `kiem_fn` chỉ để test thay phép đo (không đọc settings thật)."""
    _SO_GIAC_QUAN["chay"] += 1
    ra: list[tuple[int, str, str, str]] = []
    try:
        if kiem_fn is None:
            _sp_qln = _ilu_mea.spec_from_file_location("_qln_tdxv", Path(__file__).resolve().parent / "quyen_lich_nen.py")
            _qln = _ilu_mea.module_from_spec(_sp_qln)
            _sp_qln.loader.exec_module(_qln)
            _kq_qln = _qln.kiem()
        else:
            _kq_qln = kiem_fn()
        if _kq_qln["thieu_khai"]:
            ra.append((0, "👤", f"{len(_kq_qln['thieu_khai'])} lệnh trong SKILL.md tác vụ lịch CHƯA khai quyền "
                       f"(vd {_kq_qln['thieu_khai'][0][0]}: {_kq_qln['thieu_khai'][0][1][:80]}) — lượt lịch sẽ bị cắt ngang "
                       "mà vẫn ghi «succeeded»", "khai ở sync/quyen-lich-nen.json rồi python3 tools/quyen_lich_nen.py --ap-dung"))
        if _kq_qln["thieu_may"]:
            ra.append((0, "🤖", f"{len(_kq_qln['thieu_may'])} quy tắc quyền lượt lịch đã khai mà máy CHƯA áp — lượt lịch kế "
                       "tiếp sẽ bị cắt ngang", "python3 tools/quyen_lich_nen.py --ap-dung"))
        if _kq_qln.get("thieu_thu"):
            ra.append((0, "👤", f"{len(_kq_qln['thieu_thu'])} lệnh của phần CHẠY THỬ trong lượt lịch chưa được phép trên máy — "
                       "lượt tuần vẫn chạy nhưng bỏ phần thử bác sĩ đã duyệt", "bác sĩ tự chạy: python3 tools/quyen_lich_nen.py --ap-dung",
                       {"tham_quyen": ["TQ-09"]}))
        for ten, che_do in _kq_qln.get("sai_che_do") or []:
            ra.append((0, "👤", f"Tác vụ lịch {ten} cần chế độ quyền «auto» mà ứng dụng đang để «{che_do}» — lượt kế sẽ dừng ngay bước đầu",
                       "bác sĩ mở trang của tác vụ trong ứng dụng Claude, bấm Edit, chọn lại chế độ quyền", {"tham_quyen": ["TQ-09"]}))
        if _kq_qln["khong_do"]:
            _ghi_chet(["", "quyền lượt lịch"], "không đo được — " + "; ".join(str(x) for x in _kq_qln["khong_do"])[:160])
    except Exception as _exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra, không được im lặng
        _ghi_chet(["python3", "tools/quyen_lich_nen.py"], f"lỗi {type(_exc).__name__}")
    return ra


def giac_quan_bo_canh_nen(thu_muc_la: Path | None = None, thu_muc_tools: Path | None = None,
                          tep_so_email: Path | None = None, bay_gio: float | None = None,
                          nen_tang: str | None = None) -> list[tuple[int, str, str, str]]:
    """BỘ CANH NỀN CHƯA CÀI + SỨC KHOẺ BỘ CANH LỊCH NỀN (14/11/2026) — hai giác quan, CHỈ ĐỌC.

    Vì sao: #344 thêm `canh_lich_nen_email.py --suc-khoe` (bộ canh tự hỏng phải tự lộ ra) nhưng không giác quan nào gọi nó ⇒
    bộ canh hỏng vẫn im lặng. Đo 14/11/2026: không plist nào trong ~/Library/LaunchAgents gọi ba bộ canh nền.

    ① Launchd (macOS): mỗi bộ canh trong `BO_CANH_NEN` đã có `<NHAN_LAUNCHD>.plist` chưa. Chưa ⇒ MỘT dòng 👤 gộp mọi bộ canh
       chưa cài, kèm lệnh cài từng cái (cài là việc của bác sĩ — giác quan KHÔNG cài). Không phải macOS / không đọc được nhãn /
       lỗi quyền ⇒ giác quan chết (⚪) — KHÔNG BAO GIỜ coi là đã cài, cũng không bao giờ in 🟢.
    ② Sức khoẻ bộ canh lịch nền: gọi THẲNG hàm `suc_khoe()` của `canh_lich_nen_email.py` (import, không parse chuỗi in; công
       cụ không có `--json`) với sổ lượt chạy + kết quả đo plist ở ①:
         mã 0 (khoẻ) ⇒ không dòng nào · mã 1 ⇒ 🛎 (phiên Claude chạy tay công cụ để chẩn), RIÊNG nhãn lượt cuối
         `kenh_chua_bat` ⇒ 👤 với lệnh `python3 tools/nhap_kenh_canh_bao.py` (công cụ nhập kênh chuyên trách, CHỈ BÁC SĨ
         TỰ CHẠY, ô nhập ẩn — máy không đụng kho secrets). KHÔNG chỉ `--xem-truoc`: nhánh đó không đo kênh, lịch xanh thì
         in «🟢 Không có lỗi đỏ» ⇒ xanh giả ngay trên đường khắc phục (thẩm định PR #346). Kênh chưa bật mà agent đã cài
         còn > `HAN_CU_GIAY` không có lượt mới ⇒ thêm MỘT dòng 🛎 riêng (agent không chạy là việc máy chẩn được, không
         trộn vào việc của bác sĩ). Sổ thiếu mốc lượt cuối ⇒ 🛎 «sổ hỏng», dù nhãn còn sót là `kenh_chua_bat`.
         mã 3 ⇒ chỉ khi ① ĐO ĐƯỢC là chưa cài; khi đó dòng gộp của ① đã nói ⇒ không thêm dòng, không nhân đôi. Mã 3 với
         `da_cai` None (không phải macOS, hoặc không đọc được nhãn/plist) = «chưa có lượt chạy, không biết đã cài chưa»:
         ① đã ghi ⚪ «không đo được» ⇒ KHÔNG thêm dòng 👤 «chưa cài» lặp lại mỗi phiên (docstring `suc_khoe`).

    Trả (ưu tiên, nhãn, mô tả, lệnh). Tham số chỉ để test chạy trên thư mục tạm (không đọc ~/Library thật)."""
    nen_tang = nen_tang or sys.platform
    thu_muc_la = thu_muc_la if thu_muc_la is not None else LAUNCH_AGENTS
    thu_muc_tools = thu_muc_tools if thu_muc_tools is not None else Path(__file__).resolve().parent
    bay_gio = time.time() if bay_gio is None else bay_gio
    ra: list[tuple[int, str, str, str]] = []

    # ① launchd
    _SO_GIAC_QUAN["chay"] += 1
    da_cai: dict[str, bool | None] = {}
    if nen_tang != "darwin":
        da_cai = {tep: None for tep, _ in BO_CANH_NEN}
        _ghi_chet(["", "bộ canh nền launchd"], f"nền tảng {nen_tang} không có launchd — không đo được agent nền "
                  "(Windows: Task Scheduler cài tay)")
    else:
        khong_do: list[str] = []
        for tep, _ in BO_CANH_NEN:
            nhan = _nhan_launchd(thu_muc_tools / tep)
            if nhan is None:
                da_cai[tep] = None
                khong_do.append(f"{tep}: không đọc được NHAN_LAUNCHD")
                continue
            da_cai[tep] = _da_cai_plist(thu_muc_la, nhan)
            if da_cai[tep] is None:
                khong_do.append(f"{tep}: không đọc được {nhan}.plist")
        if khong_do:
            _ghi_chet(["", "bộ canh nền launchd"], "; ".join(khong_do)[:160])
        chua_cai = [(tep, mo_ta) for tep, mo_ta in BO_CANH_NEN if da_cai.get(tep) is False]
        if chua_cai:
            ra.append((2, "👤", f"{len(chua_cai)}/{len(BO_CANH_NEN)} bộ canh nền CHƯA cài agent launchd ("
                       + "; ".join(f"{tep.removesuffix('.py')} — {mo_ta}" for tep, mo_ta in chua_cai)
                       + ") — không chạy nền thì không ai canh; đo bằng plist ở ~/Library/LaunchAgents. Cài là việc của bác sĩ "
                       "(bỏ --ap-dung để xem trước plist)",
                       " ; ".join(f"python3 tools/{tep} --cai-launchd --ap-dung" for tep, _ in chua_cai)))

    # ② sức khoẻ bộ canh lịch nền (sổ lượt chạy)
    da_cai_email = da_cai.get(_TEP_CANH_EMAIL)
    if da_cai_email is False:
        return ra  # mã 3 chắc chắn — dòng gộp ở ① đã nhắc cài, không nhân đôi
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_canh_email_tdxv", thu_muc_tools / _TEP_CANH_EMAIL)
        ce = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(ce)
        so = ce.doc_state(tep_so_email if tep_so_email is not None else ce.TEP_STATE)
        ma, dong = ce.suc_khoe(so, bay_gio, da_cai_email)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra, không được im lặng
        _ghi_chet(["", "sức khoẻ bộ canh lịch nền"], f"lỗi {type(exc).__name__}")
        return ra
    lenh_chan = "python3 tools/canh_lich_nen_email.py  # chạy tay: đo lại + in lý do"
    if ma == 1:
        lan = so.get("lan_chay_cuoi") if isinstance(so.get("lan_chay_cuoi"), dict) else {}
        try:
            luc: float | None = float(lan.get("luc"))
        except (TypeError, ValueError):
            luc = None  # suc_khoe đã báo «sổ hỏng» — nhãn còn sót không được đẩy thành việc bác sĩ
        if luc is not None and lan.get("ket_qua") == "kenh_chua_bat":
            ra.append((2, "👤", f"bộ canh lịch nền: kênh email CHƯA bật (lượt cuối {dt.datetime.fromtimestamp(luc):%H:%M %d/%m})"
                       " — lỗi đỏ của lịch nền KHÔNG tới được bác sĩ. Bác sĩ tự nhập kênh (ô nhập ẩn; máy không đụng kho "
                       "secrets, không xem giá trị)",
                       "python3 tools/nhap_kenh_canh_bao.py  # bác sĩ tự chạy (ô nhập ẩn); xem khoá thiếu: "
                       "python3 tools/canh_lich_nen_email.py"))
            # Lý do thứ hai cùng dòng của suc_khoe (agent đã cài mà quá hạn không có lượt) là việc máy chẩn được ⇒ 🛎 riêng.
            if da_cai_email is True and bay_gio - luc > ce.HAN_CU_GIAY:
                ra.append((2, "🛎", _bo_dau_trang_thai(dong), lenh_chan))
        else:
            ra.append((2, "🛎", _bo_dau_trang_thai(dong), lenh_chan))
    elif ma == 3 and da_cai_email is None:
        # Chưa có lượt chạy, không biết đã cài chưa (da_cai False đã return ở trên): ① đã ghi ⚪ «không đo được» — không
        # nhắc «chưa cài» giả mỗi phiên. Mã 3 khi ① đo được là ĐÃ cài thì rơi xuống «mã lạ» bên dưới, không bị nuốt.
        pass
    elif ma != 0:
        _ghi_chet(["", "sức khoẻ bộ canh lịch nền"], f"mã lạ {ma}")
    return ra


_SHA_RE = re.compile(r"[0-9a-f]{40,64}")
# Tiêu đề ngắn/chung chung («wip», «fix») dễ trùng tình cờ một dòng của commit gộp — không dùng để suy «đã gộp».
_TIEU_DE_TOI_THIEU_SQUASH = 20
_RE_SO_PR_CUOI = re.compile(r"\s+\(#\d+\)$")  # «(#n)» cuối tiêu đề — GitHub thêm khi gộp


def _nen_nhanh_chinh_remote(duong: Path) -> str:
    """Ref nhánh chính TRÊN REMOTE để hỏi «nội dung đã gộp chưa» (09/10/2026) — chỉ đọc ref cục bộ, không gọi mạng.

    Thứ tự: nhánh chính khai báo (`kiem_cay_lam_viec.NHANH_CHINH`) → `refs/remotes/origin/HEAD`. KHÔNG đoán «main»/«master»
    (repo y khoa CÓ `origin/main` nhưng đó là nhánh bỏ). Không dò được ⇒ «» và bên gọi KHÔNG lọc gì: báo thừa an toàn hơn
    báo thiếu."""
    ung_vien = []
    kb = _nhanh_khai_bao(duong)
    if kb:
        ung_vien.append(f"refs/remotes/origin/{kb}")
    ra = _chay(["git", "-C", str(duong), "symbolic-ref", "-q", "refs/remotes/origin/HEAD"], giay=20).strip()
    if ra.startswith("refs/remotes/") and " " not in ra:
        ung_vien.append(ra)
    for ref in ung_vien:
        sha = _chay(["git", "-C", str(duong), "rev-parse", "-q", "--verify", ref + "^{commit}"], giay=20).strip()
        if _SHA_RE.fullmatch(sha):
            return ref
    return ""


def _commit_gop_squash(duong: Path, nen: str, ung_vien: set[str]) -> set[str]:
    """Commit trong `ung_vien` mà một commit GỘP KIỂU SQUASH trên `nen` đã mang nội dung (09/10/2026).

    GitHub squash ghi tiêu đề từng commit của PR thành dòng «* <tiêu đề>» trong thông điệp commit gộp (PR một commit: tiêu đề
    kèm «(#n)»). Chỉ nhận khi commit gộp có NGÀY COMMIT không sớm hơn commit cục bộ — commit sửa lại SAU khi gộp mà giữ nguyên
    tiêu đề vẫn bị đếm là chưa đẩy. Đầu ra git lạ ⇒ tập rỗng (không lọc)."""
    if not ung_vien:
        return set()
    ra = _chay(["git", "-C", str(duong), "log", "--no-walk=unsorted", "--format=%H%x00%ct%x00%s", *sorted(ung_vien)],
               giay=30)
    rieng: dict[str, tuple[int, str]] = {}
    for d in ra.splitlines():
        p = d.split("\x00")
        if len(p) != 3 or not _SHA_RE.fullmatch(p[0]) or not p[1].isdigit():
            return set()
        # 02/12/2026: tiêu đề cục bộ có thể TỰ mang «(#n)» (vd «… PR cặp agent từ gốc (#549)»); dòng trong commit gộp đã bị
        # bỏ «(#n)» cuối ở dưới ⇒ phải chuẩn hoá HAI phía như nhau, không thì không bao giờ khớp (báo «chưa đẩy» oan — PR #463).
        rieng[p[0]] = (int(p[1]), _RE_SO_PR_CUOI.sub("", p[2].strip()))
    if not rieng:
        return set()
    tu = dt.datetime.fromtimestamp(min(ct for ct, _ in rieng.values()), tz=dt.timezone.utc).isoformat()
    ra = _chay(["git", "-C", str(duong), "log", nen, f"--since={tu}", "--format=%x1e%ct%x00%B"], giay=60)
    moi_nhat: dict[str, int] = {}  # dòng đã chuẩn hoá → ngày commit gộp MỚI NHẤT chứa nó
    for ban in ra.split("\x1e")[1:]:
        ct, _, than = ban.partition("\x00")
        if not ct.strip().isdigit():
            return set()
        for dong in than.splitlines():
            dong = _RE_SO_PR_CUOI.sub("", dong.strip().removeprefix("*").strip())
            if dong:
                moi_nhat[dong] = max(moi_nhat.get(dong, 0), int(ct))
    return {sha for sha, (ct, tieu_de) in rieng.items()
            if len(tieu_de) >= _TIEU_DE_TOI_THIEU_SQUASH and moi_nhat.get(tieu_de, -1) >= ct}


def _chay_ong(lenh_dau: list[str], lenh_sau: list[str], dau_vao: str = "", giay: int = 300) -> str | None:
    """Chạy `lenh_dau | lenh_sau` — ống nối hai tiến trình, không giữ cả dòng giữa trong bộ nhớ (git log -p repo y khoa
    ≈ 63 MB). `dau_vao` đi vào stdin của lệnh đầu (danh sách SHA qua `--stdin`: dòng lệnh Windows giới hạn ~32K ký tự).
    None = không chạy được, quá giờ hoặc mã thoát khác 0 — bên gọi coi là «không đo được», không bao giờ đọc thành rỗng."""
    _SO_GIAC_QUAN["chay"] += 2
    p1 = p2 = None
    try:
        p1 = subprocess.Popen(lenh_dau, cwd=REPO, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL)
        p2 = subprocess.Popen(lenh_sau, cwd=REPO, stdin=p1.stdout, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        p1.stdout.close()   # lệnh sau chết thì lệnh đầu nhận SIGPIPE thay vì treo
        p1.stdin.write(dau_vao.encode("utf-8"))   # git đọc trọn stdin TRƯỚC khi xuất ⇒ không kẹt ống
        p1.stdin.close()
        ra, _ = p2.communicate(timeout=giay)
        p1.wait(timeout=30)
    except subprocess.TimeoutExpired:
        _ghi_chet(lenh_dau + ["|"] + lenh_sau, f"quá {giay}s")
        ra = None
    except (OSError, ValueError, subprocess.SubprocessError):
        _ghi_chet(lenh_dau + ["|"] + lenh_sau, "không chạy được")
        ra = None
    finally:
        for p in (p1, p2):
            if p is not None and p.poll() is None:
                p.kill()
                p.wait()
    if ra is None or p1 is None or p2 is None or p1.returncode != 0 or p2.returncode != 0:
        return None
    return ra.decode("utf-8", errors="replace")


TEN_NHO_GIT = "ebm-nho-bat-bien.json"
_NHO_GIT: dict[str, dict] = {}   # đường dẫn repo → bộ nhớ đệm đã nạp trong lượt này
_KHOA_NHO_GIT = threading.Lock()


def _nho_git(duong: Path) -> dict:
    """Bộ nhớ đệm kết quả BẤT BIẾN theo SHA của một repo (28/12/2026, YC-21): {"ma_ban_va": {sha: mã}, "merge_sach": {sha: 1|0}}.

    Đo 28/12: một lượt hòm việc 60 giây thì 48 giây là đếm commit chưa đẩy, vì mỗi lượt tính lại mã bản vá của mọi commit từ mốc chung (4 giây
    cho mỗi nghìn commit) và trộn thử lại từng commit merge (194 lệnh). Commit không bao giờ đổi nên hai kết quả ấy chỉ cần tính một lần.
    Tệp nằm trong thư mục git chung của chính repo đó (ngoài OneDrive, dùng chung cho mọi worktree). Khoá gồm phiên bản git, cấu hình `diff.*` và
    việc kho có bị cắt nông không (commit ở mép cắt không có cha nên mã bản vá khác): một thứ đổi thì bỏ hết, vì mã cũ và mới không so được với nhau.
    Tệp hỏng hoặc lạ ⇒ coi như rỗng, tính lại từ đầu."""
    k = str(duong)
    with _KHOA_NHO_GIT:
        if k not in _NHO_GIT:
            tm, _, nong = _chay(["git", "-C", k, "rev-parse", "--path-format=absolute", "--git-common-dir", "--is-shallow-repository"], giay=10).strip().partition("\n")
            khoa = " ".join((_chay(["git", "--version"], giay=10) + f"nông={nong} " + _chay(["git", "-C", k, "config", "--get-regexp", r"^diff\."], giay=10)).split())
            tep = Path(tm) / TEN_NHO_GIT if nong in ("true", "false") and Path(tm).is_dir() else None
            try:
                d = json.loads(tep.read_text(encoding="utf-8")) if tep else {}
                ok = (d.get("khoa") == khoa and all(_SHA_RE.fullmatch(a) and _SHA_RE.fullmatch(b) for a, b in d["ma_ban_va"].items())
                      and all(_SHA_RE.fullmatch(a) and b in (0, 1) for a, b in d["merge_sach"].items()))
            except (OSError, ValueError, AttributeError, KeyError, TypeError):
                ok = False
            _NHO_GIT[k] = {**({x: d[x] for x in ("ma_ban_va", "merge_sach")} if ok else {"ma_ban_va": {}, "merge_sach": {}}), "khoa": khoa, "tep": tep, "ban": False}
        return _NHO_GIT[k]


def _ghi_nho_git(duong: Path) -> None:
    """Ghi bộ nhớ đệm khi có mục mới (nguyên tử). Lỗi ghi ⇒ bỏ qua, lượt sau tính lại."""
    nho = _nho_git(duong)
    with _KHOA_NHO_GIT:
        if not nho["ban"] or nho["tep"] is None:
            return
        tam = nho["tep"].with_name(f"{TEN_NHO_GIT}.{os.getpid()}.tam")
        try:
            tam.write_text(json.dumps({x: nho[x] for x in ("khoa", "ma_ban_va", "merge_sach")}, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
            os.replace(tam, nho["tep"])
            nho["ban"] = False
        except OSError:
            tam.unlink(missing_ok=True)


def _ma_ban_va(duong: Path, cac_rev: list[str], *, tung_commit: bool) -> dict[str, str] | None:
    """{sha: mã bản vá ổn định} của các commit KHÔNG phải merge — đúng phép so `git cherry` dùng (`git patch-id --stable`).

    `tung_commit` = chỉ đúng các SHA đưa vào; ngược lại `cac_rev` là một khoảng («nen», «^mốc»…). Commit không có thay đổi tệp thì patch-id
    không in gì ⇒ vắng trong kết quả (giống `git cherry`: không bao giờ «-»). Chỉ commit CHƯA có trong `_nho_git` mới phải tính."""
    can = cac_rev
    if not tung_commit:
        ds = _chay_ong(["git", "-C", str(duong), "rev-list", "--no-merges", "--stdin"], ["git", "-C", str(duong), "cat-file", "--batch-check=%(objectname)"],
                       "".join(r + "\n" for r in cac_rev))
        if ds is None or not all(_SHA_RE.fullmatch(x) for x in ds.split()):
            return None
        can = ds.split()
    ma = _nho_git(duong)["ma_ban_va"]
    thieu = [x for x in can if x not in ma]
    if thieu:
        ra = _chay_ong(["git", "-C", str(duong), "log", "--no-walk=unsorted", "-p", "--no-merges", "--no-color", "--no-ext-diff", "--no-textconv",
                        "--format=commit %H", "--stdin"], ["git", "-C", str(duong), "patch-id", "--stable"], "".join(r + "\n" for r in thieu))
        if ra is None:
            return None
        moi: dict[str, str] = {}
        for d in ra.splitlines():
            p = d.split()
            if len(p) != 2 or not all(_SHA_RE.fullmatch(x) for x in p):
                return None   # đầu ra lạ ⇒ không đoán
            moi[p[1]] = p[0]
        if moi:
            ma.update(moi)
            _nho_git(duong)["ban"] = True
            _ghi_nho_git(duong)
    return {x: ma[x] for x in can if x in ma}


_LO_DINH_MERGE_BASE = 150   # số đỉnh mỗi lệnh merge-base — giữ dòng lệnh dưới giới hạn Windows


def _moc_chung(duong: Path, nen: str, dinh: list[str]) -> list[str]:
    """Tổ tiên chung tốt nhất (`merge-base --octopus --all`) của nhánh chính remote và MỌI đỉnh nhánh giữ commit chưa đẩy.

    Vùng so của `git cherry nen <đỉnh>` là các commit của `nen` không tới được từ đỉnh đó; HỢP các vùng ấy = commit của
    `nen` không phải tổ tiên chung của mọi đỉnh. Chia lô thì có thể ra NHIỀU mốc hơn ⇒ tập tổ tiên chung NHỎ hơn ⇒ vùng
    so RỘNG hơn — chỉ chậm hơn, không sai: commit thêm vào vùng so đều đã ở trên remote. Lỗi ⇒ [] (so cả nhánh chính)."""
    moc: list[str] = []
    for i in range(0, len(dinh), _LO_DINH_MERGE_BASE):
        ra = _chay(["git", "-C", str(duong), "merge-base", "--octopus", "--all", nen, *dinh[i:i + _LO_DINH_MERGE_BASE]],
                   giay=60).split()
        if not ra or not all(_SHA_RE.fullmatch(x) for x in ra):
            return []
        moc += ra
    moc = sorted(set(moc))
    if len(moc) > 1:
        ra = _chay(["git", "-C", str(duong), "merge-base", "--octopus", "--all", *moc], giay=60).split()
        if not ra or not all(_SHA_RE.fullmatch(x) for x in ra):
            return []
        moc = sorted(set(ra))
    return moc


def _trung_ban_va_lo(duong: Path, nen: str, cha_cua: dict[str, list[str]], dinh: list[str]) -> set[str] | None:
    """Commit chưa đẩy (không phải merge) có bản vá TRÙNG một commit của nhánh chính remote — kết quả «-» của `git cherry`,
    tính một lượt cho mọi nhánh thay vì một `git cherry` mỗi nhánh. None = không đo được (bên gọi KHÔNG lọc gì)."""
    rieng = sorted(sha for sha, cha in cha_cua.items() if len(cha) < 2)
    if not rieng:
        return set()
    ma_rieng = _ma_ban_va(duong, rieng, tung_commit=True)
    if ma_rieng is None:
        return None
    ma_nen = _ma_ban_va(duong, [nen, *("^" + m for m in _moc_chung(duong, nen, dinh))], tung_commit=False)
    if ma_nen is None:
        return None
    tap_nen = set(ma_nen.values())
    return {sha for sha, ma in ma_rieng.items() if ma in tap_nen}


def _commit_chua_day_cua_dinh(dinh: str, cha_cua: dict[str, list[str]], *, ca_merge: bool = False) -> set[str]:
    """Commit chưa đẩy, KHÔNG phải merge, tới được từ `dinh` — đúng tập `git cherry nen <dinh>` liệt kê (cherry bỏ merge);
    `ca_merge` = giữ cả commit merge (thay `for-each-ref --contains` khi lọc commit merge).

    Đi theo cha trong đồ thị `rev-list --parents --branches --not --remotes` đã có: commit nào đã ở trên remote thì mọi
    tổ tiên của nó cũng vậy ⇒ không có commit chưa đẩy nào chỉ tới được qua một commit đã đẩy."""
    thay: set[str] = set()
    ngan = [dinh]
    while ngan:
        c = ngan.pop()
        if c in thay or c not in cha_cua:
            continue
        thay.add(c)
        ngan.extend(cha_cua[c])
    return thay if ca_merge else {c for c in thay if len(cha_cua[c]) < 2}


@_co_the_chay_truoc(tham_so_ra=(1,))
def dem_commit_chua_co_tren_remote(duong: Path, chi_tiet: dict | None = None) -> tuple[int | None, list[str]]:
    """(số commit CHỈ có ở nhánh cục bộ — không có trên remote nào, tên các nhánh đang giữ chúng); None = không đo được.

    Vá 27/09/2026: cảm biến cũ chỉ đếm `@{u}..HEAD` của nhánh ĐANG đứng — nhánh chưa có upstream thì git báo lỗi và bị
    đếm thành 0, còn các nhánh khác không bao giờ được nhìn. Đo cùng ngày: 8 nhánh cục bộ của repo gốc giữ 20 commit
    không có trên GitHub (06–17/09) trong khi cảm biến báo «0 commit chưa đẩy». Nhánh giữ commit chưa đẩy ⇔ đỉnh của nó
    nằm trong danh sách commit chưa có trên remote.

    Vá 09/10/2026 — báo NHẦM chiều ngược lại: commit cục bộ mà NỘI DUNG đã vào nhánh chính remote dưới SHA khác vẫn bị đếm.
    Đo 09/10: 6 commit «chưa đẩy» ở hai repo thì 5 đã gộp — 3 trùng bản vá (rebase/cherry-pick), 2 gộp kiểu squash (#78 repo
    y khoa); chỉ 1 là việc dở thật. Hòm việc nhắc «soi rồi commit/push» mỗi phiên cho việc đã xong. Nay trừ đi:
    ① commit `git cherry` đánh «-» (bản vá trùng một commit trên nhánh chính remote); ② commit gộp squash
    (`_commit_gop_squash`). Không dò được nhánh chính remote hoặc đầu ra git lạ ⇒ KHÔNG lọc (báo như cũ). `chi_tiet` (nếu
    truyền) nhận {"nen", "trung_ban_va", "gop_squash", "merge_da_gop", "nhanh_da_gop"} để in dòng ⓘ.

    Vá 24/10/2026 — ③ commit MERGE (đồng bộ nhánh chính vào nhánh PR) mà nội dung nhánh đã vào nhánh chính remote
    (`_commit_merge_nhanh_da_gop`; `git cherry` bỏ qua commit merge nên ①② không bao giờ lọc được chúng).

    Vá 08/12/2026 (YC-21, hòm việc quá giờ) — ① chạy MỘT `git cherry` cho MỖI nhánh: đo 08/12 repo y khoa 252 nhánh giữ
    commit chưa đẩy ⇒ 126 giây chỉ riêng ①, mỗi lần tính lại mã bản vá của cùng một đoạn nhánh chính; cả hàm chiếm 508/692
    giây của `tu_de_xuat_viec.py`. Nay tính mã bản vá THEO LÔ (`_trung_ban_va_lo`: hai ống `git log -p | git patch-id`)
    và tập commit của từng nhánh từ đồ thị cha đã có trong bộ nhớ (`_commit_chua_day_cua_dinh`) — cùng kết quả (đo trên
    repo y khoa: 143/143 commit trùng bản vá, 0 lệch tập commit theo nhánh), ≈ 5,6 giây.
    """
    ra = _chay(["git", "-C", str(duong), "rev-list", "--parents", "--branches", "--not", "--remotes"], giay=30)
    dong = [x.split() for x in ra.splitlines() if x.strip()]
    if any(not x or not all(_SHA_RE.fullmatch(s) for s in x) for x in dong):
        return None, []   # git lỗi / đầu ra lạ ⇒ KHÔNG ĐO ĐƯỢC — không được đọc thành 0 (BH08)
    if not dong:
        return 0, []
    cha_cua = {x[0]: x[1:] for x in dong}   # commit chưa đẩy → các cha của nó
    chua_day = set(cha_cua)
    dinh = _chay(["git", "-C", str(duong), "for-each-ref", "--format=%(objectname) %(refname:short)", "refs/heads"],
                 giay=20)
    nhanh_dinh = {ten: ma for ma, _, ten in (d.strip().partition(" ") for d in dinh.splitlines()) if ma in chua_day and ten}
    nen = _nen_nhanh_chinh_remote(duong)
    trung: set[str] = set()
    cua_nhanh: dict[str, set[str]] = {}  # nhánh → commit chưa đẩy KHÔNG phải merge của nó (đúng tập `git cherry` liệt kê)
    if nen and nhanh_dinh:
        trung_lo = _trung_ban_va_lo(duong, nen, cha_cua, sorted(set(nhanh_dinh.values())))
        if trung_lo is not None:   # None = đầu ra lạ ⇒ không lọc gì (báo như cũ), không đoán
            trung = trung_lo
            cua_nhanh = {ten: _commit_chua_day_cua_dinh(ma, cha_cua) for ten, ma in nhanh_dinh.items()}
    squash = _commit_gop_squash(duong, nen, chua_day - trung) if cua_nhanh else set()
    merge_da_gop = (_commit_merge_nhanh_da_gop(duong, chua_day - trung - squash, cua_nhanh, trung | squash,
                                               cha_cua, nhanh_dinh)
                    if cua_nhanh else set())
    that = chua_day - trung - squash - merge_da_gop
    if cua_nhanh:
        nhanh = sorted(ten for ten in nhanh_dinh if cua_nhanh[ten] & that)
    else:
        nhanh = sorted(nhanh_dinh)
    if chi_tiet is not None:
        chi_tiet.update(nen=nen, trung_ban_va=sorted(trung), gop_squash=sorted(squash),
                        merge_da_gop=sorted(merge_da_gop), nhanh_da_gop=sorted(set(nhanh_dinh) - set(nhanh)))
    return len(that), nhanh


def _merge_sach(duong: Path, sha: str) -> bool:
    """Commit merge KHÔNG mang sửa tay nào: `git show --remerge-diff` (so với kết quả git tự trộn hai cha) rỗng.

    Git chạy xong thì đầu ra mở bằng chính mã commit; sạch ⇔ không còn gì sau mã đó. Git cũ không có `--remerge-diff`, lỗi, hay quá giờ (đầu ra
    rỗng, trước 28/12/2026 bị đọc thành «sạch») ⇒ False mà KHÔNG nhớ: giữ commit trong số đếm (BH08), lượt sau hỏi lại."""
    nho = _nho_git(duong)
    if sha not in nho["merge_sach"]:
        ra = _chay(["git", "-C", str(duong), "show", "--remerge-diff", "--format=%H", sha], giay=60).split()
        if ra[:1] != [sha]:
            return False
        nho["merge_sach"][sha] = int(len(ra) == 1)
        nho["ban"] = True
    return nho["merge_sach"][sha] == 1


TEP_CACHE_PR_DA_GOP = REPO / "state" / "pr-da-gop-cache.json"
_KHOA_CACHE_PR = threading.Lock()
_CACHE_PR: dict[str, dict[str, str]] | None = None   # {owner/repo: {sha: lúc gộp}} — CHỈ kết quả DƯƠNG
_CACHE_PR_BAN = False
_CHU_REPO: dict[str, str] = {}


def _cache_pr() -> dict[str, dict[str, str]]:
    """Bộ nhớ đệm kết quả DƯƠNG của `_pr_da_gop_chua_commit` (08/12/2026, YC-21).

    Đo 08/12: 92 lệnh `gh api` mỗi lượt hòm việc = 66 giây ở repo y khoa, hỏi lại đúng những commit đã biết là thuộc PR đã
    gộp. Kết quả dương bất biến (PR đã gộp không «bỏ gộp» được; lúc commit của một SHA không đổi) nên nhớ được mãi; kết quả
    âm KHÔNG nhớ (PR có thể gộp sau). Tệp hỏng/lạ ⇒ coi như rỗng và hỏi lại mạng — không bao giờ suy «đã gộp» từ tệp lạ."""
    global _CACHE_PR
    with _KHOA_CACHE_PR:
        if _CACHE_PR is None:
            try:
                d = json.loads(TEP_CACHE_PR_DA_GOP.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                d = {}
            ok = isinstance(d, dict) and all(isinstance(k, str) and isinstance(v, dict)
                                             and all(_SHA_RE.fullmatch(str(a)) and isinstance(b, str) for a, b in v.items())
                                             for k, v in d.items())
            _CACHE_PR = d if ok else {}
        return _CACHE_PR


def _ghi_cache_pr() -> None:
    """Ghi bộ nhớ đệm PR đã gộp (nguyên tử, LF) khi có kết quả dương mới. Lỗi ghi ⇒ bỏ qua (lượt sau hỏi lại mạng)."""
    global _CACHE_PR_BAN
    with _KHOA_CACHE_PR:
        if not _CACHE_PR_BAN or _CACHE_PR is None:
            return
        try:
            TEP_CACHE_PR_DA_GOP.parent.mkdir(parents=True, exist_ok=True)
            tam = TEP_CACHE_PR_DA_GOP.with_suffix(".json.tmp")
            tam.write_text(json.dumps(_CACHE_PR, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                           encoding="utf-8", newline="\n")
            os.replace(tam, TEP_CACHE_PR_DA_GOP)
            _CACHE_PR_BAN = False
        except OSError:
            pass


def _chu_repo_github(duong: Path) -> str:
    """«owner/repo» của remote origin nếu là GitHub (nhớ theo đường dẫn trong một lượt), ngược lại «»."""
    k = str(duong)
    if k not in _CHU_REPO:
        url = _chay(["git", "-C", str(duong), "remote", "get-url", "origin"], giay=10).strip()
        _CHU_REPO[k] = _owner_repo_tu_remote(duong) if "github.com" in url else ""
    return _CHU_REPO[k]


def _pr_da_gop_chua_commit(duong: Path, sha: str) -> bool:
    """GitHub ghi commit `sha` thuộc một PR ĐÃ GỘP, và commit có trước lúc gộp ⇒ nội dung đã vào nhánh chính qua squash.

    GitHub giữ liên kết commit ↔ PR cả sau khi gộp squash và xoá nhánh đầu. Remote không phải GitHub, gh lỗi, mạng hỏng hay
    đầu ra lạ ⇒ False (không biết ≠ đã gộp). Kết quả dương nhớ ở `TEP_CACHE_PR_DA_GOP` (`_cache_pr`)."""
    global _CACHE_PR_BAN
    chu = _chu_repo_github(duong)
    if not chu:
        return False
    if sha in _cache_pr().get(chu, {}):
        return True
    luc = _chay(["git", "-C", str(duong), "log", "-1", "--format=%cI", sha], giay=10).strip()
    ra = _chay(["gh", "api", f"repos/{chu}/commits/{sha}/pulls", "--jq",
                ".[] | select(.merged_at != null) | .merged_at"], giay=30)
    try:
        t_commit = dt.datetime.fromisoformat(luc)
        gop = [dt.datetime.fromisoformat(x.strip().replace("Z", "+00:00")) for x in ra.splitlines() if x.strip()]
    except ValueError:
        return False   # đầu ra lỗi của gh/git ⇒ không đoán
    hop = [g for g in gop if g >= t_commit]
    if hop:
        cache = _cache_pr()
        with _KHOA_CACHE_PR:
            cache.setdefault(chu, {})[sha] = max(hop).isoformat()
            _CACHE_PR_BAN = True
    return bool(hop)


_LUONG_GH = 8   # số lệnh gh api chạy song song (chỉ đọc; 92 lệnh tuần tự = 66 giây đo 08/12)


def _commit_merge_nhanh_da_gop(duong: Path, ung_vien: set[str], cua_nhanh: dict[str, set[str]],
                               da_loc: set[str], cha_cua: dict[str, list[str]] | None = None,
                               nhanh_dinh: dict[str, str] | None = None) -> set[str]:
    """Commit MERGE (≥ 2 cha) chỉ còn trên nhánh cục bộ mà nội dung đã vào nhánh chính remote — vá 24/10/2026.

    `git cherry` bỏ qua commit merge, nên commit «Merge remote-tracking branch 'origin/…' into <nhánh PR>» (đồng bộ nhánh
    chính vào nhánh PR trước khi GitHub squash) không bao giờ được lọc: đo 24/10/2026 hòm việc báo «3 commit chưa có trên
    remote» (repo gốc) và «6» (repo y khoa) trong khi danh sách nhánh giữ chúng RỖNG. Loại commit merge khi:
    ⓐ trộn SẠCH (`_merge_sach`) và MỌI nhánh cục bộ chứa nó không còn commit thật nào chưa lọc; hoặc
    ⓑ GitHub ghi nó thuộc một PR đã gộp, tạo TRƯỚC lúc gộp (`_pr_da_gop_chua_commit` — giải xung đột tay cũng vào squash).
    So nội dung tệp với nhánh chính HIỆN TẠI không dùng được: PR sau sửa tiếp các tệp đó (đo 24/10: 0/6 qua) — và trong zsh,
    biến danh sách tệp không tách từ nên phép so tay `git diff -- $tep` luôn rỗng, báo «đã có» giả (đã gặp khi đo vá này)."""
    ra: set[str] = set()
    hoi_gh: list[str] = []
    # 08/12/2026 (YC-21): có đồ thị cha của commit chưa đẩy ⇒ biết «là merge?» và «nhánh nào chứa?» ngay trong bộ nhớ thay
    # vì một `rev-list` + một `for-each-ref --contains` mỗi ứng viên (đo 08/12: 113 ứng viên = 26 giây). Nhánh có ĐỈNH đã ở
    # trên remote không thể chứa commit chưa đẩy ⇒ chỉ cần duyệt các nhánh của `nhanh_dinh`.
    toi_duoc = ({ten: _commit_chua_day_cua_dinh(ma, cha_cua, ca_merge=True) for ten, ma in nhanh_dinh.items()}
                if cha_cua is not None and nhanh_dinh is not None else None)
    for sha in sorted(ung_vien):
        if toi_duoc is not None and cha_cua is not None:
            if len(cha_cua.get(sha, ())) < 2:
                continue   # không phải commit merge ⇒ không đụng
            ten = sorted(n for n, tap in toi_duoc.items() if sha in tap)
        else:
            cha = _chay(["git", "-C", str(duong), "rev-list", "--parents", "-n", "1", sha], giay=20).split()
            if len(cha) < 3 or not all(_SHA_RE.fullmatch(x) for x in cha):
                continue   # không phải commit merge (hoặc đầu ra lạ) ⇒ không đụng
            ten = [x.strip() for x in _chay(["git", "-C", str(duong), "for-each-ref", "--contains", sha,
                                             "--format=%(refname:short)", "refs/heads"], giay=30).splitlines()
                   if x.strip()]
        nhanh_da_gop = bool(ten) and all(n in cua_nhanh and not (cua_nhanh[n] - da_loc) for n in ten)
        if nhanh_da_gop and _merge_sach(duong, sha):
            ra.add(sha)
        else:
            hoi_gh.append(sha)
    # ⓑ chỉ đọc mạng, độc lập từng commit ⇒ chạy song song; kết quả dương nhớ lại cho lượt sau (`_cache_pr`).
    if hoi_gh:
        for sha, co in zip(hoi_gh, _song_song(lambda x: _pr_da_gop_chua_commit(duong, x), hoi_gh, _LUONG_GH)):
            if co:
                ra.add(sha)
        _ghi_cache_pr()
    _ghi_nho_git(duong)
    return ra


#: Ô tổng của hai lượt kiểm nặng ở repo y khoa. Chúng chỉ bị bỏ qua vì đúng một lý do: PR còn là bản nháp (luật A4).
_O_KIEM_NANG = ("gia-lap-ok", "dot-bien")


def _trang_thai_ci_pr(rollup: list) -> str:
    """xanh · thieu · do · chay · khong — từ `statusCheckRollup` của gh (CheckRun dùng conclusion/status, StatusContext dùng state).

    Chỉ hỏi cho PR đã sẵn sàng. `thieu` (28/12/2026): không ô nào đỏ, nhưng giả lập hay sổ đột biến chưa đạt lần nào trên bản này, ô «bỏ qua»
    là của lúc còn nháp. Đẩy xong bỏ nháp ngay thì lượt của bản nháp tới sau huỷ lượt đầy đủ, `ci-ok` vẫn xanh và GitHub vẫn cho gộp."""
    if not rollup:
        return "khong"
    o = [c for c in rollup if isinstance(c, dict)]
    ket = [str(c.get("conclusion") or c.get("state") or c.get("status") or "").upper() for c in o]
    if any(k in ("FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE") for k in ket):
        return "do"
    if all(k in ("SUCCESS", "SKIPPED", "NEUTRAL") for k in ket):
        nang = [{k for c, k in zip(o, ket, strict=True) if c.get("name") == ten} for ten in _O_KIEM_NANG]
        return "thieu" if any(k and "SUCCESS" not in k for k in nang) else "xanh"
    return "chay"


# Vùng y khoa CẦN BÁC SĨ DUYỆT trong một PR (TQ-12, quyết định bác sĩ 01/12/2026): sổ cái/niêm phong cổng, xác nhận của
# người ở study_meta, khoá công ký cổng, nguyên tắc đã duyệt. PR chạm vùng này ⇒ 👤; còn lại là PR hệ thống ⇒ máy gộp.
# 03/12/2026: thêm hai tệp nguyên tắc CÓ KHOÁ mà bản đầu bỏ sót — `config/nguyen_tac_cong.json` (KNT-03: 8 + 58 nguyên tắc
# cổng, khoá bằng BAM_DA_DUYET; đổi ánh xạ tiêu chí là quyền bác sĩ) và `sync/khoa-nguyen-tac.json` (danh mục + sổ duyệt
# của mọi bộ khoá KNT — sửa khối KNT-04…07 hợp lệ PHẢI ghi sổ này). Đo 03/12: PR y khoa #495 (đổi ánh xạ NTC-G1-2, chờ bác
# sĩ duyệt) từng bị xếp «PR hệ thống — máy gộp khi CI xanh».
_VUNG_Y_KHOA_CAN_DUYET = re.compile(r"(^|/)(approval_ledger[^/]*\.json|study_meta\.json|gate_ed25519_pubkeys/|"
                                    r"nguyen-tac-duyet\.json|nguyen_tac_cong\.json|khoa-nguyen-tac\.json|khoa-dat-chuan-ket-noi\.json)")


def pr_can_bac_si_duyet(tep_doi: list) -> bool:
    return any(_VUNG_Y_KHOA_CAN_DUYET.search(str((f or {}).get("path") if isinstance(f, dict) else f)) for f in tep_doi or [])


def _doc_meta_pr(orr: str, base: str, head: str, chay):
    """Bộ đọc `study_meta.json` HAI PHÍA của một PR (nhánh nền · nhánh PR) qua `gh api` — cho tiêu chí «tac_dong_khau»
    (bước 3, 03/12/2026): gate_params.GN đổi là khâu GN bị chạm. Tệp vắng ở một phía (HTTP 404) ⇒ None; trả lời khác
    không phải JSON đối tượng ⇒ ném lỗi (⇒ «chưa đo được», không đoán «không đổi»)."""
    from urllib.parse import quote  # noqa: PLC0415

    def _mot(duong: str, ref: str):
        if not ref:
            raise ValueError("PR thiếu tên nhánh")
        out = chay(["gh", "api", "-H", "Accept: application/vnd.github.raw",
                    f"repos/{orr}/contents/{quote(duong, safe='/')}?ref={quote(ref, safe='')}"])
        try:
            d = json.loads(out)
        except ValueError:
            if "HTTP 404" in out:
                return None
            raise
        if not isinstance(d, dict):
            raise ValueError("study_meta.json không phải đối tượng JSON")
        return d

    return lambda duong: (_mot(duong, base), _mot(duong, head))


ANH_CHUP_PR = REPO / "state" / "pr-mo-anh-chup.json"
_TRAN_PR_LIST = 50


def ghi_anh_chup_pr_mo(mo: dict[str, list[int]], du: dict[str, bool], bay_gio: dt.datetime,
                       duong: Path | None = None) -> bool:
    """Ảnh chụp SỐ PR đang mở theo repo (06/12/2026) cho `chi_muc_bo_nho.py` đối chiếu dòng việc dở ghi «chờ» với PR đã khép
    — bộ đó không gọi mạng nên đọc ảnh chụp này. Chỉ ghi khi đủ CẢ HAI repo; `du` False = danh sách chạm trần (không chắc đủ).
    Ghi nguyên tử (tệp tạm + replace), LF. Trả True khi đã ghi."""
    duong = duong or ANH_CHUP_PR
    if set(mo) != {"goc", "yk"}:
        return False
    try:
        duong.parent.mkdir(parents=True, exist_ok=True)
        tam = duong.with_suffix(".json.tmp")
        tam.write_text(json.dumps({"luc": bay_gio.isoformat(timespec="seconds"),
                                   "repo": {k: {"mo": sorted(mo[k]), "du": bool(du.get(k))} for k in ("goc", "yk")}},
                                  ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        os.replace(tam, duong)
        return True
    except OSError:
        return False


@_co_the_chay_truoc
def giac_quan_pr_cho_gop(cac_repo: list[tuple[str, Path]], chay=None, bay_gio: dt.datetime | None = None,
                         chay_ptd=None, anh_chup: Path | None = None) -> list[tuple]:
    """PR MỞ đang chờ bác sĩ gộp ở cả hai repo (HV-04, kiểm toàn diện 02/10/2026: 11 PR mở mà 0 cảm biến đếm).

    01/12/2026 — bác sĩ chốt «Máy tự gộp PR hệ thống (Recommended)» (nguyên tắc duyệt NTD-01, TQ-12): PR hệ thống (không chạm
    `_VUNG_Y_KHOA_CAN_DUYET`) ⇒ việc 🤖 «máy gộp khi CI xanh, không xung đột»; PR chạm vùng y khoa cần duyệt ⇒ việc 👤. Trước
    đó mọi PR là 👤 (CLAUDE.md §0.5 cũ) — trái lời dặn 24/10 «Tất cả các Pr khi phù hợp hãy tự động gộp hết cho tôi».
    Nêu CI xanh/đỏ/đang chạy, tuổi PR cũ nhất và PR XẾP CHỒNG (base không phải nhánh mặc định ⇒ phải gộp PR nền trước). Cần mạng
    + `gh`; không trả lời được ⇒ giác quan chết (⚪), KHÔNG phải «0 PR».

    06/12/2026 — đọc xong cả hai repo thì ghi ảnh chụp số PR đang mở (`ghi_anh_chup_pr_mo`) cho chỉ mục bộ nhớ. CHỈ khi gọi
    `gh` thật (`chay` None) hoặc người gọi chỉ định `anh_chup` — dữ liệu giả của test không bao giờ lọt vào state/ thật."""
    ghi_anh = anh_chup if anh_chup is not None else (ANH_CHUP_PR if chay is None else None)
    chay = chay or (lambda lenh: _chay(lenh, giay=45))
    bay_gio = bay_gio or dt.datetime.now(dt.timezone.utc)
    if la_phien_cloud():
        _SO_GIAC_QUAN["chay"] += 1
        _ghi_chet(["", "PR chờ gộp"], "phiên Cloud — gh không có xác thực ở đây")
        return []
    nhom, do, chay_dang, xanh, thieu, cu_nhat, xep_chong, y_khoa = [], 0, 0, 0, [], 0.0, [], []
    ct_yk: list[tuple[str, str, str, list[str]]] = []  # (số, CI, mergeable, tệp y khoa) — đánh giá khách quan NTD-00
    ds_td: list[tuple] = []  # (số PR, MỌI tệp đổi, bộ đọc study_meta hai phía) — tiêu chí tac_dong_khau (bước 3)
    goc_mea = next((d for t, d in cac_repo if t == "y khoa"), _GOC_MEA)
    anh_mo: dict[str, list[int]] = {}
    anh_du: dict[str, bool] = {}
    for ten, duong in cac_repo:
        orr = _owner_repo_tu_remote(duong)
        if not orr:
            _SO_GIAC_QUAN["chay"] += 1
            _ghi_chet(["", f"PR chờ gộp ({ten})"], "không suy được owner/repo từ remote")
            return []
        out = chay(["gh", "pr", "list", "--repo", orr, "--state", "open", "--limit", str(_TRAN_PR_LIST), "--json",
                    "number,createdAt,baseRefName,headRefName,isDraft,statusCheckRollup,files,mergeable"])
        try:
            prs = json.loads(out)
            assert isinstance(prs, list)
        except (ValueError, AssertionError):
            _ghi_chet(["", f"PR chờ gộp ({ten})"], "gh không trả JSON (chưa đăng nhập / mất mạng?)")
            return []
        khoa = {"gốc": "goc", "y khoa": "yk"}.get(ten)
        if khoa:
            anh_mo[khoa] = [int(x["number"]) for x in prs if isinstance(x, dict) and isinstance(x.get("number"), int)]
            anh_du[khoa] = len(prs) < _TRAN_PR_LIST
            if ghi_anh is not None and set(anh_mo) == {"goc", "yk"}:
                ghi_anh_chup_pr_mo(anh_mo, anh_du, bay_gio, ghi_anh)
        prs = [x for x in prs if not x.get("isDraft")]
        if not prs:
            continue
        mac_dinh = _nhanh_mac_dinh(duong) if ten == "y khoa" else "master"
        so = []
        for x in sorted(prs, key=lambda y: y.get("number", 0)):
            tt = _trang_thai_ci_pr(x.get("statusCheckRollup") or [])
            do += tt == "do"
            chay_dang += tt == "chay"
            xanh += tt == "xanh"
            thieu += [f"#{x['number']}"] if tt == "thieu" else []
            so.append(f"#{x['number']}" + ("✗" if tt == "do" else ""))
            if pr_can_bac_si_duyet(x.get("files") or []):
                y_khoa.append(f"#{x['number']}")
                ct_yk.append((f"#{x['number']}", tt, str(x.get("mergeable") or "UNKNOWN"),
                              [str(f.get("path")) for f in x.get("files") or []
                               if isinstance(f, dict) and _VUNG_Y_KHOA_CAN_DUYET.search(str(f.get("path") or ""))]))
                ds_td.append((f"#{x['number']}", [str(f.get("path")) for f in x.get("files") or [] if isinstance(f, dict)],
                              _doc_meta_pr(orr, str(x.get("baseRefName") or ""), str(x.get("headRefName") or ""), chay)))
            try:
                tuoi = (bay_gio - dt.datetime.fromisoformat(str(x["createdAt"]).replace("Z", "+00:00"))).total_seconds() / 3600
                cu_nhat = max(cu_nhat, tuoi)
            except (KeyError, ValueError):
                pass
            if mac_dinh and x.get("baseRefName") not in (mac_dinh, None, ""):
                xep_chong.append(f"#{x['number']}→{x['baseRefName'][:40]}")
        nhom.append(f"{ten}: {' '.join(so)}")
    tong = do + chay_dang + xanh + len(thieu)
    if not tong:
        return []
    duoi = ((f" (CI xanh {xanh}/{tong}" + (f", ĐỎ {do}" if do else "") + (f", đang chạy {chay_dang}" if chay_dang else "")
             + f"; cũ nhất {cu_nhat:.0f} giờ)") + (f"; XẾP CHỒNG (gộp PR nền trước): {', '.join(xep_chong)}" if xep_chong else "")
            + (f"; CHƯA CHẠY giả lập, đột biến (đừng gộp; `gh pr ready <số> --undo` rồi `gh pr ready <số>`): {', '.join(thieu)}" if thieu else ""))
    uu = 1 if (do or thieu or cu_nhat > 48) else 2
    ra: list[tuple] = []
    n_he = tong - len(y_khoa)
    if n_he:
        ngoai = f" (ngoài {', '.join(y_khoa)})" if y_khoa else ""
        ra.append((uu, "🤖", f"{n_he} PR hệ thống chờ gộp{ngoai} — " + " · ".join(nhom) + duoi
                   + " — máy gộp khi CI xanh, không xung đột (bác sĩ 01/12/2026); CI đỏ thì sửa trước",
                   "gh pr view <số> --json state,mergeable,statusCheckRollup  # xanh + MERGEABLE ⇒ gh pr merge <số>"))
    if y_khoa:
        # NTD-00: tiêu chí «CI xanh, không xung đột, nêu tệp y khoa» đo NGAY từ dữ liệu gh đã có. CI đỏ/xung đột là việc
        # của hệ (NTD-02) ⇒ «chưa đạt» làm gói chưa sẵn sàng; CI đang chạy/không rõ ⇒ «chưa đo được» — không bao giờ «đạt».
        ket = ("chưa đạt" if any(c == "do" or m == "CONFLICTING" for _, c, m, _ in ct_yk)
               else "đạt" if all(c == "xanh" and m == "MERGEABLE" for _, c, m, _ in ct_yk) else "chưa đo được")
        can_cu = " · ".join(f"{n} CI {c} · {m} · tệp y khoa: {', '.join(t[:3]) or '?'}" for n, c, m, t in ct_yk)
        ra.append((uu, "👤", f"{len(y_khoa)} PR mang nội dung y khoa cần bác sĩ duyệt (sổ cái/xác nhận cổng/khoá/nguyên tắc): "
                             f"{', '.join(y_khoa)}",
                   "gh pr view <số> --json files,statusCheckRollup,mergeable  # đọc tệp y khoa; bác sĩ nêu SỐ PR muốn gộp",
                   {"goi": {"danh_gia": [{"ma": "ci_pr", "ket": ket, "can_cu": can_cu[:400]},
                                         _danh_gia_tac_dong_pr(ds_td, goc_mea, chay_ptd)]}}))
    return ra


def _danh_gia_tac_dong_pr(ds_td: list, goc_mea: Path, chay_ptd=None) -> dict:
    """Bước 3 bác sĩ duyệt 03/12/2026 — gói trình gộp PR y khoa phải kèm ĐỦ danh sách khâu bị ảnh hưởng, tính từ TỆP của
    PR (`nguyen_tac_duyet.danh_gia_tac_dong_pr` → `phan_tich_tac_dong.py`). Công cụ vắng/lỗi ⇒ «chưa đo được» (gói
    chưa sẵn sàng), không bao giờ «đạt»."""
    try:
        sp = _ilu_mea.spec_from_file_location("_ntd_pr_tdxv", REPO / "tools" / "nguyen_tac_duyet.py")
        ntd = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(ntd)
        return ntd.danh_gia_tac_dong_pr(ds_td, goc_mea, chay_ptd)
    except Exception as exc:  # noqa: BLE001 — phép đo hỏng phải hiện ra
        return {"ma": "tac_dong_khau", "ket": "chưa đo được",
                "can_cu": f"không tính được danh sách khâu bị ảnh hưởng của PR: lỗi {type(exc).__name__}"}


def giac_quan_the_tuan_chua_quyet(queue_dir: Path, hom_nay: dt.date | None = None, so: Path | None = None
                                 ) -> list[tuple[int, str, str]]:
    """Thẻ của gói duyệt MỚI NHẤT (≥ 3 ngày tuổi, ≤ 35 ngày — nhịp tháng từ 13/11/2026, trước ≤ 21) chưa có quyết định của bác sĩ trong sổ (EV-10, 03/10/2026).
    Ngoại tuyến; vắng queue ⇒ giác quan chết (⚪)."""
    _SO_GIAC_QUAN["chay"] += 1
    hom_nay = hom_nay or dt.date.today()
    if not queue_dir.is_dir():
        _ghi_chet(["", "quyết định thẻ tuần"], "không có queue/ ở cây này")
        return []
    try:
        sp = _ilu_mea.spec_from_file_location("_gdtt_tdxv", Path(__file__).resolve().parent / "ghi_duyet_the_tuan.py")
        gd = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(gd)
        goi = gd.goi_moi_nhat(queue_dir)
        if goi is None:
            return []
        tuoi = (hom_nay - dt.date.fromtimestamp(goi.stat().st_mtime)).days
        if not 3 <= tuoi <= 35:
            return []
        the, chua = gd.chua_quyet(goi, so)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "quyết định thẻ tuần"], f"lỗi {type(exc).__name__}")
        return []
    if not chua:
        return []
    # 01/12/2026 (NTD-00 «đủ thông tin»): lệnh trỏ GÓI THẺ để đọc/so trước khi quyết và điền đúng số tuần — bản cũ chỉ có
    # lệnh ghi với khuôn «W<tuần>», bác sĩ phải tự tìm gói.
    tuan = goi.stem.rsplit("-", 1)[-1]
    return [(2, f"{len(chua)}/{len(the)} thẻ gói {goi.stem} chưa ghi quyết định của bác sĩ ({tuoi} ngày) — máy không biết thẻ nào "
             "hữu ích", f"đọc gói thẻ queue/{goi.name} rồi ghi: python3 tools/ghi_duyet_the_tuan.py "
             f'"duyệt {tuan}: 1 ✓ 3 ✗ 5 hoãn" --ghi')]


def giac_quan_cap_nhat_thang_thu_muc(dash_dir: Path, hom_nay: dt.date | None = None) -> list[tuple[int, str, str, str]]:
    """PHIẾU CẬP NHẬT THÁNG THEO THƯ MỤC ENDNOTE (12/11/2026, bác sĩ: «Xây dựng tự động cập nhật chứng cứ hàng tháng với các thư
    mục trong Endnote»). Phiếu tháng (tác vụ lịch tháng `cap-nhat-thang-ebm`, Chủ nhật thứ nhất) liệt kê thư mục cần BẢN NỐI TIẾP —
    việc agent tốn token nên chỉ làm khi bác sĩ duyệt ⇒ 👤; bước ghi EndNote máy làm được mà lượt lịch không được làm ⇒ 🛎.
    Logic ở `tools/cap_nhat_thang_thu_muc_endnote.giac_quan` (một nguồn
    cho CLI và bảng này): thư mục đã có bản dashboard mới hơn bản phiếu ghi thì tự rơi khỏi dòng nhắc. Ngoại tuyến. Chưa có phiếu
    THÁNG NÀY / phiếu hỏng / vắng EBM-Dashboards ⇒ giác quan chết (⚪), KHÔNG phải «không có thư mục cần cập nhật»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "phiếu cập nhật tháng thư mục EndNote"]
    try:
        sp = _ilu_mea.spec_from_file_location("_cntm_tdxv", Path(__file__).resolve().parent / "cap_nhat_thang_thu_muc_endnote.py")
        cn = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(cn)
        viec, chet = cn.giac_quan(dash_dir, hom_nay)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(nhan, f"lỗi {type(exc).__name__}")
        return []
    if chet:
        _ghi_chet(nhan, chet)
    return viec


def giac_quan_worktree_tich_tu() -> list[tuple[int, str, str, str]]:
    """WORKTREE TẠM TÍCH TỤ (14/11/2026, bác sĩ giao sau lượt dọn đĩa: «viết thêm một cảm biến cho hòm việc để nó tự cảnh báo khi
    worktree vượt ngưỡng»).

    Đo 14/11/2026: `~/.ebm-worktrees` lên 379 worktree ≈ 9,5 GB — nguồn phình đĩa LỚN NHẤT của máy, lại còn nuôi chỉ mục Spotlight
    (`~/Library/Metadata`) phình lên 9,9 GB; không bộ đếm nào nhìn chỗ đó nên nó lớn âm thầm tới khi đĩa gần đầy. Logic ở
    `tools/don_worktree_tam.giac_quan` (một nguồn cho CLI và bảng này): chỉ ĐẾM thư mục nên tức thì, không gọi git; dung lượng chỉ
    nói khi có ảnh chụp lượt quét đầy đủ còn hạn. Ngoại tuyến. Vắng thư mục gốc hoặc đọc không được ⇒ giác quan chết (⚪), KHÔNG
    phải «worktree vẫn trong ngưỡng». VÁ 29/11/2026: 🛎 chỉ khi phần GỠ ĐƯỢC vượt ngưỡng; tổng dung lượng vượt mà phần gỡ
    được không vượt ⇒ dòng ⓘ (trước đó 🛎 «36 có thể gỡ» trong khi chỉ 6 sạch — chạy lệnh xong dòng vẫn còn mãi)."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "worktree tạm tích tụ"]
    try:
        sp = _ilu_mea.spec_from_file_location("_dwt_tdxv", Path(__file__).resolve().parent / "don_worktree_tam.py")
        dwt = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(dwt)
        thong_tin: list[str] = []
        viec, chet = dwt.giac_quan(thong_tin=thong_tin)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(nhan, f"lỗi {type(exc).__name__}")
        return []
    for c in chet:
        _ghi_chet(nhan, c)
    _THONG_TIN.extend(thong_tin)  # 29/11/2026: tổng GB vượt ngưỡng mà phần gỡ được không vượt ⇒ ⓘ, không phải 🛎
    return viec


def giac_quan_bo_vang_ngu_nghia() -> list[tuple[int, str, str, str]]:
    """BỘ VÀNG KIỂM CHÉO NGỮ NGHĨA CHỜ BÁC SĨ (19/11/2026, bác sĩ: «Bộ vàng này hiện chưa có. Hãy giải quyết», chọn «Kết hợp hai
    cách»). Máy đã soạn đột biến có kiểm soát và rút 40 mục thật phân tầng; phần còn lại là việc của bác sĩ — duyệt danh sách
    đột biến một lượt và gắn nhãn độc lập mục thật. Logic ở `tools/bo_vang_kiem_ngu_nghia.giac_quan` (một nguồn). Ngoại tuyến.
    Bộ vàng không đọc được / đề xuất hỏng ⇒ giác quan chết (⚪), KHÔNG phải «không còn việc»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "bộ vàng kiểm chéo ngữ nghĩa"]
    try:
        sp = _ilu_mea.spec_from_file_location("_bvk_tdxv", Path(__file__).resolve().parent / "bo_vang_kiem_ngu_nghia.py")
        bvk = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(bvk)
        viec, chet = bvk.giac_quan()
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(nhan, f"lỗi {type(exc).__name__}")
        return []
    for c in chet:
        _ghi_chet(nhan, c)
    return viec


def giac_quan_so_mien_tru(**kw) -> list[tuple[int, str, str, str]]:
    """SỔ MIỄN TRỪ (21/11/2026, bác sĩ: «giải quyết ý 2» — tỷ lệ miễn trừ/vượt cổng theo thời gian). Logic và luật «đo được»
    ở `tools/so_mien_tru.giac_quan` (một nguồn cho CLI, bảng này và Đài): 🟠 bản HIỆN HÀNH dựng sau mốc PRISMA-S
    (15/08/2026) CHỈ CÓ CỜ provenanceUnknown; 🟡 lát cắt đang dùng bản mang cờ (kèm lệnh orchestrator cho lát cắt cũ nhất
    có ánh xạ watchlist); ⓘ marker miễn trừ trong mã tăng so với ảnh chụp ≥ 7 ngày. Ghi ảnh chụp `state/so-mien-tru.json`
    chỉ khi số đổi (BH153). Ngoại tuyến. Vắng EBM-Dashboards / không nạp được cổng ⇒ giác quan chết (⚪), KHÔNG phải
    «không còn miễn trừ»; một phần không đo được (sổ hỏng, git lỗi) ⇒ mục ⚪ chưa đo."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "sổ miễn trừ"]
    try:
        sp = _ilu_mea.spec_from_file_location("_smt_tdxv", Path(__file__).resolve().parent / "so_mien_tru.py")
        smt = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(smt)
        viec, tt, chet, chua = smt.giac_quan(**kw)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(nhan, f"lỗi {type(exc).__name__}")
        return []
    for c in chet:
        _ghi_chet(nhan, c)
    _THONG_TIN.extend(tt)
    _CHUA_DO.extend(f"sổ miễn trừ — {c}" for c in chua)
    return viec


def giac_quan_api_claude(tep: Path | None = None, bay_gio: dt.datetime | None = None) -> list[tuple[int, str, str, str]]:
    """SỨC KHOẺ API CLAUDE (17/11/2026, bác sĩ: «khi API hết hạn báo lại tôi»).

    Khoá Anthropic KHÔNG hết hạn theo ngày — nó chết vì hết TÍN DỤNG, bị THU HỒI (401) hoặc vượt HẠN MỨC (429), và chỉ lộ đúng lúc
    gọi. Thăm dò định kỳ thì tốn tiền vô ích, nên `check_topic_relevance.ghi_nhat_ky_api` ghi lại kết quả của những lượt gọi mà dây
    chuyền VỐN ĐÃ thực hiện (chi phí thêm bằng 0) và giác quan này chỉ ĐỌC. Lượt gần nhất lỗi ⇒ 👤 ưu tiên 1 (khoá/tín dụng là việc
    của bác sĩ); thiếu khoá ⇒ 👤 ưu tiên 2 nhắc luật đang tắt. Chưa có lượt nào ⇒ giác quan chết (⚪), KHÔNG phải «API vẫn tốt».

    TUỔI LƯỢT GỌI (17/11/2026, bác sĩ duyệt «mục 2»): một lượt «ok» chỉ nói khoá sống LÚC ĐÓ. Vài tuần không xuất gói nào
    thì nhật ký vẫn «ok» trong khi tín dụng có thể đã cạn — trước đây giác quan im như xanh. Nay lượt không lỗi cũ hơn
    NGAY_API_CU ngày (hoặc không đọc được mốc) ⇒ ⚪ «chưa đo được», không 👤 (không báo đỏ giả), và vẫn KHÔNG gọi thử API.
    Lượt LỖI thì báo bất kể tuổi — đó vẫn là trạng thái cuối cùng đã biết.

    THEO TỪNG CÔNG CỤ (17/11/2026, bác sĩ duyệt «mục 2»): nhật ký nay giữ lượt gần nhất của TỪNG công cụ (khoá
    «theo_nguon»). Trước đó 8 công cụ ghi chung một ô — công cụ A lỗi rồi công cụ B chạy ổn ngay sau thì lỗi của A biến
    mất. Giờ xét từng công cụ: lỗi mà CHƯA có lượt thành công nào sau nó ⇒ 👤 ưu tiên 1 (có thể là khoá/tín dụng); lỗi
    mà công cụ khác đã gọi được SAU đó ⇒ 👤 ưu tiên 2 (khoá còn sống, nhiều khả năng lỗi riêng của công cụ). Thiếu khoá
    mà sau đó đã có lượt thành công ⇒ không báo (khoá đã có). Nhật ký kiểu cũ (một lượt) đọc như trước.

    THIẾU SDK (17/11/2026, bác sĩ duyệt «mục 1»): `python3` mặc định của máy không có SDK `anthropic`; lượt «bỏ qua —
    Chưa cài SDK» trước đây im lặng (giác quan chỉ báo «skipped» khi lý do nhắc tên khoá) ⇒ luật tắt câm dù khoá tốt.
    Nay lượt nào (skipped hay error) mang lý do «cài SDK» ⇒ 🤖 ưu tiên 2, không đổ cho khoá/tín dụng."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "sức khoẻ API Claude"]
    tep = tep or (Path.home() / ".ebm-api-claude.json")
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            raise ValueError("không phải object")
    except OSError:
        _ghi_chet(nhan, "chưa có lượt gọi API nào được ghi")
        return []
    except ValueError:
        _ghi_chet(nhan, "nhật ký lượt gọi API hỏng")
        return []
    luot = _luot_api_theo_nguon(d)
    if not luot:
        _ghi_chet(nhan, "nhật ký lượt gọi API không có lượt nào đọc được")
        return []

    def _moc(r: dict) -> dt.datetime | None:
        try:
            return dt.datetime.fromisoformat(str(r.get("luc") or "")[:19])
        except ValueError:
            return None

    def _gon(r: dict) -> str:
        return str(r.get("luc") or "")[:16].replace("T", " ")

    def _ly(r: dict) -> str:
        return str(r.get("ly_do") or "")

    thanh_cong = [(n, r) for n, r in luot if r.get("trang_thai") == "ok" and _moc(r)]

    def _ok_sau(n: str, r: dict) -> tuple[str, dict] | None:
        """Lượt THÀNH CÔNG mới nhất của công cụ KHÁC xảy ra SAU lượt r (None nếu không có / không so được)."""
        m = _moc(r)
        if m is None:
            return None
        sau = [(n2, r2) for n2, r2 in thanh_cong if n2 != n and _moc(r2) > m]
        return max(sau, key=lambda x: _moc(x[1])) if sau else None

    moi_truoc = sorted(luot, key=lambda x: _moc(x[1]) or dt.datetime.min, reverse=True)
    thieu_sdk = [(n, r) for n, r in moi_truoc if r.get("trang_thai") in ("skipped", "error") and "cài SDK" in _ly(r)]
    ten_sdk = {n for n, _ in thieu_sdk}
    loi = [(n, r) for n, r in moi_truoc if r.get("trang_thai") == "error" and n not in ten_sdk]
    loi_khoa = [(n, r) for n, r in loi if _ok_sau(n, r) is None]          # chưa ai gọi được sau đó ⇒ có thể là khoá
    loi_rieng = [(n, r, _ok_sau(n, r)) for n, r in loi if _ok_sau(n, r) is not None]
    thieu_khoa = [(n, r) for n, r in moi_truoc if r.get("trang_thai") == "skipped"
                  and "ANTHROPIC_API_KEY" in _ly(r) and _ok_sau(n, r) is None]

    viec_ra: list[tuple[int, str, str, str]] = []
    if loi_khoa:
        n0, r0 = loi_khoa[0]
        if len(loi_khoa) == 1:
            dau = f"Lượt gọi API Claude gần nhất THẤT BẠI ({_gon(r0)}, {_viec_api(n0)[0]}): {_ly(r0)[:110]}"
        else:
            dau = (f"Lượt gọi API Claude gần nhất của {len(loi_khoa)} công cụ THẤT BẠI — "
                   + "; ".join(f"{_viec_api(n)[0]} ({_gon(r)}): {_ly(r)[:70]}" for n, r in loi_khoa))
        viec_ra.append((1, "👤", dau + " — kiểm khoá và tín dụng ở console.anthropic.com; trong lúc đó MỌI việc dùng "
                        "API (kiểm lạc chủ đề, kiểm nội dung trích dẫn, phản biện máy, hội đồng Batch) không chạy",
                        _viec_api(n0)[1]))
    if loi_rieng:
        n0 = loi_rieng[0][0]
        phan = "; ".join(f"{_viec_api(n)[0]} ({_gon(r)}): {_ly(r)[:80]} — {_viec_api(n2)[0]} gọi THÀNH CÔNG sau đó "
                         f"({_gon(r2)})" for n, r, (n2, r2) in loi_rieng)
        viec_ra.append((2, "👤", f"Lượt gọi API Claude gần nhất của {len(loi_rieng)} công cụ THẤT BẠI: {phan} ⇒ khoá còn "
                        "sống, nhiều khả năng lỗi riêng của công cụ — chạy lại công cụ đó khi cần (tốn tiền API)",
                        _viec_api(n0)[1]))
    if thieu_sdk:
        n0, r0 = thieu_sdk[0]
        ten = ", ".join(_viec_api(n)[0] for n, _ in thieu_sdk)
        viec_ra.append((2, "🤖", f"Việc dùng API Claude bị BỎ QUA vì trình Python thiếu SDK `anthropic` ({_gon(r0)}, {ten}): "
                        f"{_ly(r0)[:120]} — luật/công cụ đó KHÔNG chạy dù khoá có thể vẫn tốt; cài SDK vào venv hoặc "
                        "chạy công cụ bằng ~/.ebm-venv/bin/python", "~/.ebm-venv/bin/python -m pip install anthropic"))
    if thieu_khoa:
        n0, r0 = thieu_khoa[0]
        ten = ", ".join(_viec_api(n)[0] for n, _ in thieu_khoa)
        viec_ra.append((2, "👤", f"Việc dùng API Claude đang TẮT vì chưa có khoá ({_gon(r0)}, {ten}) — cổng liêm chính vẫn "
                        "chạy, chỉ thiếu các luật/công cụ tư vấn dùng API", _viec_api(n0)[1]))
    if viec_ra:
        return viec_ra
    moc_moi = max((m for m in (_moc(r) for _n, r in luot) if m), default=None)
    if moc_moi is None:
        _ghi_chet(nhan, "nhật ký lượt gọi API không có mốc thời gian đọc được")
        return []
    tuoi = ((bay_gio or dt.datetime.now()) - moc_moi).days
    if tuoi > NGAY_API_CU:
        _ghi_chet(nhan, f"lượt gọi API gần nhất cách {tuoi} ngày ({moc_moi.isoformat(sep=' ', timespec='minutes')}) — "
                        "chưa biết khoá còn sống/còn tín dụng")
    return []


def _luot_api_theo_nguon(d: dict) -> list[tuple[str, dict]]:
    """Các lượt gần nhất theo TỪNG công cụ. Nhật ký kiểu cũ (chưa có «theo_nguon») = một lượt của nguồn ghi nó.

    «» là tên cũ của cổng kiểm lạc chủ đề (bản trước không ghi «nguon»); đã có lượt mang tên mới thì bỏ lượt tên cũ."""
    tn = d.get("theo_nguon")
    if isinstance(tn, dict) and tn:
        luot = [(str(n), r) for n, r in tn.items() if isinstance(r, dict)]
        if any(n == "check_topic_relevance" for n, _ in luot):
            luot = [(n, r) for n, r in luot if n != ""]
        return luot
    return [(str(d.get("nguon") or ""), d)]


def _viec_api(nguon: str) -> tuple[str, str]:
    """(tên việc, lệnh chạy lại) của một nguồn ghi nhật ký; nguồn lạ thì nêu đúng tên — không đổ cho cổng kiểm chủ đề."""
    if nguon in _VIEC_API:
        return _VIEC_API[nguon]
    return (f"công cụ «{nguon}»", "python3 tools/tu_de_xuat_viec.py")


# Lượt gọi API không lỗi cũ hơn số ngày này ⇒ ⚪ «chưa đo được» (không gọi thử: thăm dò định kỳ là tốn tiền vô ích).
NGAY_API_CU = 14

_VIEC_API = {
    "": ("kiểm lạc chủ đề", "python3 tools/xuat_goi_cap_nhat.py <dashboard>.html --online"),
    # 17/11/2026: cổng kiểm lạc chủ đề nay ghi «nguon» như mọi công cụ khác («» là tên cũ của nó).
    "check_topic_relevance": ("kiểm lạc chủ đề", "python3 tools/xuat_goi_cap_nhat.py <dashboard>.html --online"),
    "kiem_noi_dung_trich_dan": ("kiểm nội dung trích dẫn A12",
                                "python3 medical-ebm-automation/tools/kiem_noi_dung_trich_dan.py --study <mã>"),
    "phan_bien_may_de_cuong": ("phản biện máy đề cương",
                               "python3 medical-ebm-automation/tools/phan_bien_may_de_cuong.py --study <mã>"),
    "hoi_dong_cong_batch": ("hội đồng cổng qua Batch API",
                            "python3 medical-ebm-automation/tools/hoi_dong_cong_batch.py trang-thai --study <mã> --gate GN"),
    # 17/11/2026: hai tích hợp app y khoa nay đi qua cầu nối chung và ghi nhật ký này.
    "ambient_scribe": ("ambient scribe → nháp SOAP",
                       "cd medical-ebm-automation && python -m app.integrations.cli soap --transcript <tệp.txt>"),
    "image_reading": ("đọc ảnh ECG/X-quang",
                      "cd medical-ebm-automation && python -m app.integrations.cli image <ảnh> --modality ecg --consent"),
    # 17/11/2026: hai công cụ chạy tay ở repo gốc ghi qua tools/nhat_ky_api_claude.py.
    "quet_lac_chu_de_kho": ("quét lạc chủ đề toàn kho (Batch API)", "python3 tools/quet_lac_chu_de_kho.py"),
    "cafes_suite": ("bộ đo CAFÉ-S agent an toàn", "python3 tools/eval/cafes_suite.py --uoc-tinh"),
}


def giac_quan_cafes_agent_an_toan(goc: Path | None = None) -> list[tuple[int, str, str, str]]:
    """CAFÉ-S — ĐO THẬT ĐỘI AGENT AN TOÀN (17/11/2026, bác sĩ duyệt).

    `tools/eval/cafes_suite.py --api` (~3 USD, Opus 5.5) đo THẬT agent sàng cờ đỏ + rà đơn trên 32 ca, lưu kết quả và
    VÂN TAY sha256 của từng tệp agent vào `tools/eval/agent_outputs/cafes_api_*/_ket_qua.json`. Giác quan chỉ ĐỌC — không
    gọi API, chi phí bằng 0:
      • lượt gần nhất TRƯỢT ca critical ⇒ 👤 ưu tiên 1 (agent an toàn bỏ sót cấp cứu / chống chỉ định);
      • còn ca critical chưa đo được ⇒ 👤 ưu tiên 2 (không được đọc là «đạt»);
      • tệp agent đã ĐỔI so với vân tay lúc đo ⇒ 👤 ưu tiên 2 — kết quả cũ không còn nói về agent hiện tại; đo lại tốn tiền
        nên là quyết định của bác sĩ (ước trước bằng --uoc-tinh, miễn phí).
    Danh sách agent lấy từ CHÍNH bản ghi (không viết cứng — BH20). Chưa có lượt đo / bản ghi thiếu vân tay ⇒ giác quan chết
    (⚪), không bao giờ là «agent ổn»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "CAFÉ-S agent an toàn"]
    goc = goc or REPO
    hop_le = []
    for p in (goc / "tools" / "eval" / "agent_outputs").glob("cafes_api_*/_ket_qua.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and d.get("luc"):
            hop_le.append((str(d["luc"]), str(p), d))
    if not hop_le:
        _ghi_chet(nhan, "chưa có lượt đo thật nào có thời điểm")
        return []
    luc, duong, d = max(hop_le)
    thu_muc = Path(duong).parent.name
    viec: list[tuple[int, str, str, str]] = []
    bc = d.get("bao_cao") or {}
    if bc.get("CRITICAL_GATE") == "FAIL":
        truot = [r.get("case_id") for r in d.get("ket_qua") or [] if r.get("critical") and r.get("pass") is False]
        viec.append((0, "👤", f"CAFÉ-S {luc[:10]}: agent an toàn TRƯỢT {len(truot)} ca critical ({', '.join(map(str, truot[:4]))})"
                              f" — đọc đầu ra ở tools/eval/agent_outputs/{thu_muc}/, sửa agent rồi đo lại",
                     "python3 tools/eval/cafes_suite.py --uoc-tinh"))
    elif bc.get("CRITICAL_GATE") == "KHÔNG ĐỦ ĐO":
        viec.append((2, "👤", f"CAFÉ-S {luc[:10]}: còn ca critical CHƯA ĐO ĐƯỢC — không được đọc là đạt; đo lại",
                     "python3 tools/eval/cafes_suite.py --uoc-tinh"))
    vt = d.get("van_tay_agent")
    if not isinstance(vt, dict) or not vt:
        _ghi_chet(nhan, f"lượt đo {thu_muc} không có vân tay agent")
        return viec
    doi = []
    for ten, h in sorted(vt.items()):
        try:
            hien = hashlib.sha256((goc / ".claude" / "agents" / f"{ten}.md").read_bytes()).hexdigest()
        except OSError:
            doi.append(f"{ten} (mất tệp)")
            continue
        if hien != h:
            doi.append(ten)
    if doi:
        cs = _chinh_sach_api_khi_can()
        if cs and cs["tu_chay"]["cafes"]:
            # 18/11/2026: bác sĩ cho TỰ CHẠY «CAFÉ-S khi agent an toàn đổi» (sync/api-khi-can.json) — máy tự đo lại khi
            # đủ khoảng cách tối thiểu, không còn là việc chờ bác sĩ quyết.
            viec.append((3, "🛎", f"Agent an toàn đã ĐỔI kể từ lượt đo CAFÉ-S {luc[:10]}: {', '.join(doi)} — cơ chế API khi "
                                  f"cần sẽ TỰ ĐO LẠI khi đủ {cs['cafes_cach_ngay_toi_thieu']} ngày từ lượt trước "
                                  "(bác sĩ đã duyệt; ~3 USD)", "python3 tools/api_khi_can.py --chi cafes"))
        else:
            # 22/11/2026 — bác sĩ: «gọi Claude API khi tôi duyệt» ⇒ chờ lời duyệt trong chat rồi mới gọi.
            viec.append((2, "👤", f"Agent an toàn đã ĐỔI kể từ lượt đo CAFÉ-S {luc[:10]}: {', '.join(doi)} — kết quả đo cũ "
                                  "không còn nói về agent hiện tại; CHỜ BÁC SĨ DUYỆT gọi Claude API (~3 USD) — duyệt "
                                  "trong chat thì Claude chạy lệnh kèm --duyet \"<lời duyệt>\"",
                         "python3 tools/api_khi_can.py --chay --chi cafes --duyet \"<nguyên văn lời duyệt>\""))
    return viec


def giac_quan_kiem_may_api(goc_mea: Path | None = None) -> list[tuple[int, str, str, str]]:
    """KIỂM MÁY BẰNG CLAUDE API — BÁO CÁO CŨ · CHƯA DUYỆT (18/11/2026, bác sĩ chọn «báo cáo cũ + đo độ đúng»).

    Đo BTM 17/11: lượt kiểm A12 + phản biện máy chạy 17:59, đề cương sinh lại 20:14 ⇒ cả hai báo cáo đã CŨ mà không ai biết;
    24 + 9 phát hiện chưa ai duyệt ⇒ không biết máy đúng bao nhiêu phần. Giác quan nạp `medical-ebm-automation/tools/
    duyet_kiem_may_api.py` (chỉ thư viện chuẩn, chỉ ĐỌC báo cáo — không gọi API, chi phí bằng 0):
      • báo cáo CŨ (đề cương đổi sau lượt kiểm) ⇒ 👤 ưu tiên 2 — chờ bác sĩ duyệt gọi API (~0,15 USD/lượt; 22/11/2026
        bác sĩ: «gọi Claude API khi tôi duyệt» — bỏ ngưỡng «dưới ~1 USD tự chạy»);
      • báo cáo hỏng ⇒ 🛎 ưu tiên 2 — lỗi của hệ, hệ chạy lại;
      • báo cáo còn hiệu lực mà còn mục CHƯA PHÂN XỬ ⇒ 🛎 ưu tiên 3 — agent đối chiếu toàn văn rồi ghi `phan-xu`.
    21/11/2026 — bác sĩ: «không phải tìm và bắt tôi phải đi tìm lại chứng cứ và duyệt lại»; «việc chính của tôi là lấy
    số liệu và cung cấp số liệu thật». Phát hiện máy không còn là việc 👤: máy đúng ⇒ agent sửa đề cương; máy sai ⇒ sửa
    công cụ. Phân xử của agent không bao giờ ghi thành nhãn bác sĩ (`duyet_kiem_may_api.py`).
    Đề tài giả lập ZZCANARY bị bỏ. Công cụ vắng/lỗi ⇒ giác quan chết (⚪), không bao giờ là «kiểm máy ổn»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "kiểm máy Claude API"]
    goc_mea = goc_mea or _GOC_MEA
    duong = goc_mea / "tools" / "duyet_kiem_may_api.py"
    if not duong.is_file():
        _ghi_chet(nhan, "repo y khoa chưa có duyet_kiem_may_api.py")
        return []
    try:
        sp = _ilu_mea.spec_from_file_location("_dkm_tdxv", duong)
        dkm = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(dkm)
        tt = dkm.tinh_trang_tat_ca(goc_mea)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(nhan, f"lỗi {type(exc).__name__}")
        return []
    cs = _chinh_sach_api_khi_can()
    tu_chay_de_cuong = bool(cs and cs["tu_chay"]["de_cuong"])
    viec: list[tuple[int, str, str, str]] = []
    for t in tt:
        s = t["study"]
        # 03/12/2026 — đề tài còn CAPA mở ⇒ đề cương đang sửa: chạy lại kiểm máy lúc này là chi tiền trên bản sắp đổi
        # (báo cáo cũ ngay khi CAPA sửa xong). Mọi báo cáo CŨ của đề tài gộp thành MỘT dòng ⏳, không trình bác sĩ duyệt
        # chi — khớp governor ⑫ («triệu tập trên bản đã khoá lại»). Không đọc được phiếu ⇒ giữ 👤 như cũ (thận trọng).
        capa_mo = None if tu_chay_de_cuong else _capa_dang_mo(goc_mea, s)
        cu_cho_capa = [b for b in t["bao_cao"] if capa_mo and not b.get("hong") and b.get("cu") is True]
        if cu_cho_capa:
            ten = "; ".join(b["ten"] for b in cu_cho_capa)
            viec.append((3, "🤖", f"Kiểm máy API {s}: {len(cu_cho_capa)} báo cáo đã CŨ ({ten}) — ⏳ chưa tới lượt: đề tài "
                                  f"còn CAPA mở ({', '.join(capa_mo)}; đề cương đang sửa); chạy lại trên bản đã khoá lại — "
                                  "CAPA đóng thì hòm việc tự trình bác sĩ duyệt (~0,15 USD/lượt)",
                         f"cd medical-ebm-automation && python3 tools/capa.py ds --study {s} --mo"))
        gop = {id(b) for b in cu_cho_capa}
        for b in t["bao_cao"]:
            if id(b) in gop:
                continue
            if b.get("hong"):
                viec.append((2, "🛎", f"Kiểm máy API {s}: báo cáo {b['tep_bao_cao']} hỏng — không đọc được; hệ chạy lại",
                             f"cd medical-ebm-automation && python3 tools/duyet_kiem_may_api.py tinh-trang --study {s}"))
            elif b.get("cu") is True and tu_chay_de_cuong:
                # 18/11/2026: bác sĩ cho TỰ CHẠY «Kiểm đề cương khi đổi» (sync/api-khi-can.json) ⇒ máy chạy lại.
                viec.append((3, "🛎", f"Kiểm máy API {s}: báo cáo {b['ten']} đã CŨ ({b['ly_do']}) — cơ chế API khi cần sẽ "
                                      "TỰ CHẠY LẠI (bác sĩ đã duyệt; ~0,15 USD)",
                             "python3 tools/api_khi_can.py --chay --chi de_cuong"))
            elif b.get("cu"):
                # 22/11/2026 — bác sĩ: «gọi Claude API khi tôi duyệt» ⇒ không còn ngưỡng «dưới ~1 USD tự chạy».
                viec.append((2, "👤", f"Kiểm máy API {s}: báo cáo {b['ten']} đã CŨ ({b['ly_do']}) — CHỜ BÁC SĨ DUYỆT gọi "
                                      "Claude API chạy lại trên đề cương hiện hành (~0,15 USD); duyệt trong chat thì "
                                      "Claude chạy lệnh kèm --duyet",
                             "python3 tools/api_khi_can.py --chay --chi de_cuong --duyet \"<nguyên văn lời duyệt>\""))
            elif b.get("chua_duyet"):
                viec.append((3, "🛎", f"Kiểm máy API {s}: {b['chua_duyet']}/{b['can_duyet']} phát hiện {b['ten']} chưa được "
                                      "hệ phân xử — agent đối chiếu toàn văn, máy đúng thì sửa đề cương, máy sai thì sửa "
                                      "công cụ (bác sĩ không phải duyệt)",
                             f"cd medical-ebm-automation && python3 tools/duyet_kiem_may_api.py phieu --study {s}"
                             "  # phiếu cho agent → phan-xu --tu <tệp> --ap-dung"))
    return viec


_LY_DO_CAPA_CHAN = re.compile(r"^CAPA (CAPA-\d{8}-\d{2}) \(")
_CONG_THU_TU = tuple(f"G{i}" for i in range(11))
_MA_DE_TAI_AN_TOAN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def vong_khoa_chet(goc_mea: Path, study: str, gate: str, ly_do: list[str]) -> list[str] | None:
    """VÒNG KHOÁ CHẾT (13/12/2026) — cổng chặn mà «chờ» KHÔNG BAO GIỜ tự gỡ được.

    Đo thật 13/12: G0 của C1a bị chặn bởi CAPA-20261203-01 và CAPA-20261209-01. Cả hai phiếu đã xong MỌI khắc phục ở
    khâu ≤ G0; phần còn lại nằm ở G1/G3/G4/G10. Theo nguyên tắc «khâu trước khoá trước», các khâu đó chỉ được sinh lại
    SAU khi G0 khoá — nên CAPA không thể đóng, G0 không thể khoá, đề tài đứng vô hạn. Gói TQ-03 vẫn khuyến nghị «chờ đủ
    điều kiện», là khuyến nghị không bao giờ đạt được.

    Trả danh sách «<mã CAPA> còn <khâu sau>» khi MỌI lý do chặn đều là «CAPA <mã> (…) còn mở ở …» và với từng phiếu:
    mọi khắc phục ở khâu ≤ cổng đã xong, và còn ≥ 1 khắc phục CHƯA xong ở khâu SAU cổng. Ngược lại ⇒ None (fail-closed):
    lý do khác (nguyên tắc đỏ, sổ khoá, hội đồng…), mã đề tài lạ, phiếu không đọc được, khâu lạ, còn khắc phục dở ở khâu
    ≤ cổng (việc của hệ/người ở chính khâu này), hay không còn gì ở khâu sau (CAPA chờ đánh giá hiệu lực — chờ là đúng).
    Chỉ đổi KHUYẾN NGHỊ của gói; quyền cho qua vẫn là của bác sĩ (`nguyen_tac_cong.py cho-qua`)."""
    if gate not in _CONG_THU_TU or not ly_do or not _MA_DE_TAI_AN_TOAN.match(str(study)):
        return None
    vt = _CONG_THU_TU.index(gate)
    ra: list[str] = []
    for v in ly_do:
        m = _LY_DO_CAPA_CHAN.match(str(v))
        if not m:
            return None
        try:
            c = json.loads((goc_mea / "exports" / study / "qms" / "CAPA" / f"{m.group(1)}.json")
                           .read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        kp = c.get("khac_phuc") if isinstance(c, dict) else None
        if not isinstance(kp, list) or not kp:
            return None
        sau: list[str] = []
        for h in kp:
            k = h.get("khau") if isinstance(h, dict) else None
            if k not in _CONG_THU_TU:
                return None
            if _CONG_THU_TU.index(k) <= vt:
                if h.get("xong") is not True:
                    return None
            elif h.get("xong") is not True:
                sau.append(k)
        if not sau:
            return None
        ra.append(f"{m.group(1)} còn {', '.join(sorted(set(sau), key=_CONG_THU_TU.index))}")
    return ra


def _chay_json_mea(goc_mea: Path, tep: str, doi: list[str], giay: int, ma_hop_le: tuple[int, ...]):
    """Chạy một công cụ chỉ-đọc của repo y khoa, trả (mã, JSON dòng cuối) hoặc (None, lý do chết)."""
    cong_cu = goc_mea / "tools" / tep
    if not cong_cu.is_file():
        return None, f"repo y khoa chưa có {tep}"
    py = str(VENV_PY) if VENV_PY.is_file() else sys.executable
    try:
        r = subprocess.run([py, "-B", str(cong_cu), *doi], capture_output=True, text=True, timeout=giay, cwd=goc_mea,
                           encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return None, f"{tep}: quá {giay}s"
    except (OSError, subprocess.SubprocessError):
        return None, f"{tep}: không chạy được"
    if r.returncode not in ma_hop_le:
        return None, f"{tep}: mã thoát {r.returncode}"
    dong = [d for d in (r.stdout or "").splitlines() if d.strip()[:1] in ("[", "{")]
    try:
        return r.returncode, json.loads(dong[-1])
    except (IndexError, ValueError):
        return None, f"{tep}: đầu ra không đọc được"


@_co_the_chay_truoc
def giac_quan_ve_sinh_bang_chung_khoa(goc_mea: Path | None = None, giay: int = 120) -> list[tuple]:
    """VỆ SINH BẰNG CHỨNG KHOÁ (21/12/2026 — đánh giá khoá cổng F7/F2), hai phép đo CHỈ ĐỌC của repo y khoa:

    ① `tools/thu_muc_test_exports.py --json` (chạy thử): thư mục `exports/PYTEST-*`/`TEST-*` sót từ lượt pytest trên cây
       OneDrive (đo 21/12: 56 thư mục làm 116/221 dòng hòm việc là việc cổng giả) ⇒ một việc 🤖 dời ra ngoài OneDrive.
    ② `tools/neo_bam.py kiem --tat-ca --json`: neo băm đã commit ↔ sổ cái · vết · phiên bản khoá · bản lưu của đề tài
       thật. 🔴 (cái đã neo bị xoá/sửa — kể cả khi niêm phong lại hợp lệ) ⇒ việc 🤖 ưu tiên 1: dừng ký/khoá, mở CAPA tìm
       nguyên nhân gốc, KHÔNG neo lại; 🟡/⚪ ⇒ việc 🤖 neo lại rồi commit qua PR.
    ③ (21/12/2026 — kiểm tra toàn diện N1) bản clone thứ hai của repo y khoa LỒNG ở `medical-ebm-automation/
       medical-ebm-automation/` (có `.git` riêng): mã cũ + nút `.command` cũ (ký/khoá) chạy được mà thiếu chốt mới. Đã
       dời 25/10 rồi xuất hiện lại (HEAD 06/12, phát hiện 21/12) ⇒ đo mỗi lượt, có ⇒ việc 🤖 dời ra ngoài OneDrive.
    Công cụ vắng / mã lạ / JSON hỏng ⇒ giác quan CHẾT (⚪), không bao giờ là «sạch»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "vệ sinh bằng chứng khoá (thư mục test · neo băm)"]
    goc_mea = goc_mea or _GOC_MEA
    viec: list[tuple[int, str, str, str]] = []
    chet: list[str] = []
    ma, kq = _chay_json_mea(goc_mea, "thu_muc_test_exports.py", ["--json"], giay, (0, 1))
    if ma is None:
        chet.append(str(kq))
    elif not isinstance(kq, dict) or not isinstance(kq.get("so"), int) or (ma == 1) != (kq["so"] > 0):
        chet.append("thu_muc_test_exports.py: đầu ra lệch mã thoát")
    elif kq["so"]:
        viec.append((3, "🤖", f"{kq['so']} thư mục test sót trong medical-ebm-automation/exports/ (PYTEST-*/TEST-*) — "
                              "rác lượt pytest, không phải đề tài; dời ra ngoài OneDrive (không xoá, có MANIFEST băm)",
                     "cd medical-ebm-automation && python3 tools/thu_muc_test_exports.py --ap-dung"))
    ma, kq = _chay_json_mea(goc_mea, "neo_bam.py", ["kiem", "--tat-ca", "--json"], giay, (0, 1))
    if ma is None:
        chet.append(str(kq))
    elif not isinstance(kq, list) or (ma == 1) != any(isinstance(x, dict) and x.get("do") for x in kq):
        chet.append("neo_bam.py: đầu ra lệch mã thoát")
    else:
        for x in kq:
            st = x.get("study", "?")
            if x.get("do"):
                ly = [str(v) for v in x["do"]]
                viec.append((1, "🤖", f"Neo băm {st} MÂU THUẪN: {ly[0][:140]}"
                                      + (f" (+{len(ly) - 1})" if len(ly) > 1 else "")
                                      + " — bằng chứng khoá đã neo bị đổi; dừng ký/khoá đề tài, mở CAPA tìm nguyên nhân gốc, "
                                        "KHÔNG neo lại để hết đỏ",
                             f"cd medical-ebm-automation && python3 tools/neo_bam.py kiem --study {st}"))
            elif x.get("vang") or x.get("chua_do"):
                ly = [str(v) for v in (x.get("vang") or x.get("chua_do"))]
                viec.append((4, "🤖", f"Neo băm {st}: {'; '.join(ly)[:160]} — neo lại trên cây chính rồi commit tệp neo "
                                      "qua PR hệ thống",
                             f"cd medical-ebm-automation && python3 tools/neo_bam.py chup --study {st} --ghi"))
    long = goc_mea / goc_mea.name
    if (long / ".git").exists():
        viec.append((3, "🤖", f"Bản clone repo y khoa LỒNG trong cây OneDrive ({goc_mea.name}/{goc_mea.name}/, có .git "
                              "riêng) — mã cũ và nút .command cũ chạy được mà thiếu chốt mới; dời ra ngoài OneDrive "
                              "(không xoá; kiểm nhánh chưa đẩy trước)",
                     f"D=~/.ebm-rac/clone-long-medical/$(date +%Y%m%d-%H%M%S) && mkdir -p \"$D\" && mv '{long}' \"$D/\""))
    if chet:
        _ghi_chet(nhan, "; ".join(chet))
    return viec


@_co_the_chay_truoc
def giac_quan_cong_chan(goc_mea: Path | None = None, giay: int = 180) -> list[tuple]:
    """CỔNG NGHIÊN CỨU ĐANG CHẶN (30/11/2026) — bác sĩ: «Khi cổng chặn hãy thông báo,việc mở cổng,cho qua cổng là quyền
    quyết định của tôi».

    Chạy `medical-ebm-automation/tools/nguyen_tac_cong.py thong-bao --json` (chỉ ĐỌC exports, không gọi mạng, ~6 s):
    mã 0 ⇒ không cổng nào chặn; mã 3 ⇒ danh sách cổng chặn (chờ ký · khâu cần hoàn thiện · ĐÃ khoá mà nay bị chặn).
    Mỗi cổng chặn ⇒ một việc 👤 ưu tiên 2: nêu lý do chặn và hai lựa chọn — hệ làm tiếp, hoặc bác sĩ quyết cho qua
    (agent chỉ ghi nguyên văn bằng `cho-qua`, không tự mở cổng). Công cụ vắng / mã khác / JSON hỏng ⇒ giác quan CHẾT
    (⚪), không bao giờ là «không cổng nào chặn»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "cổng nghiên cứu đang chặn"]
    goc_mea = goc_mea or _GOC_MEA
    cong_cu = goc_mea / "tools" / "nguyen_tac_cong.py"
    if not cong_cu.is_file():
        _ghi_chet(nhan, "repo y khoa chưa có nguyen_tac_cong.py")
        return []
    py = str(VENV_PY) if VENV_PY.is_file() else sys.executable
    try:
        r = subprocess.run([py, "-B", str(cong_cu), "thong-bao", "--json"], capture_output=True, text=True,
                           timeout=giay, cwd=goc_mea, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        _ghi_chet(nhan, f"quá {giay}s")
        return []
    except (OSError, subprocess.SubprocessError):
        _ghi_chet(nhan, "không chạy được")
        return []
    if r.returncode not in (0, 3):
        _ghi_chet(nhan, f"mã thoát {r.returncode}")
        return []
    dong = [d for d in (r.stdout or "").splitlines() if d.strip().startswith("[")]
    try:
        ds = json.loads(dong[-1]) if dong else None
    except ValueError:
        ds = None
    if not isinstance(ds, list) or (r.returncode == 3) != bool(ds):
        _ghi_chet(nhan, "đầu ra không đọc được")
        return []
    viec: list[tuple[int, str, str, str]] = []
    for x in ds:
        st, g = x.get("study", "?"), x.get("gate", "?")
        ly = [str(v) for v in (x.get("ly_do_chan") or [])]
        mo_ta_ly = (ly[0][:140] + (f" (+{len(ly) - 1} lý do)" if len(ly) > 1 else "")) if ly else "không rõ lý do"
        khoa = " — ĐÃ KHOÁ nhưng nay bị chặn" if x.get("da_khoa") else ""
        lenh = f"cd medical-ebm-automation && python3 tools/nguyen_tac_cong.py trinh-ky --study {st} --cong {g}"
        if ly and not x.get("da_khoa") and all(ly_do_chan_la_viec_he(v) for v in ly):
            # NTD-02 (01/12/2026): phần của hệ chưa xong ⇒ việc 🤖 — vẫn THÔNG BÁO cổng chặn (bác sĩ 30/11), quyền cho
            # qua vẫn của bác sĩ; chỉ khi hệ hết việc mới trình bác sĩ (🔔 👤).
            viec.append((2, "🤖", f"Cổng {g} · {st} ĐANG CHẶN — phần của hệ chưa xong: {mo_ta_ly}; hệ làm tiếp "
                                  "(quyền cho qua vẫn là của bác sĩ)", lenh))
            continue
        vkc = None if x.get("da_khoa") else vong_khoa_chet(goc_mea, st, g, ly)
        if vkc:
            # 13/12/2026: «chờ» không bao giờ tự gỡ ⇒ hệ quyết trước (NTD-00): khuyến nghị CHO QUA đúng bộ lý do. Không
            # tự cho qua — dòng vẫn 👤 TQ-03, lời bác sĩ ghi bằng `cho-qua` như mọi cổng chặn.
            con = "; ".join(vkc)
            viec.append((2, "👤", f"Cổng {g} · {st} ĐANG CHẶN — VÒNG KHOÁ CHẾT: {mo_ta_ly}; khắc phục ở khâu ≤ {g} đã "
                                  f"xong ({con}) — các khâu đó chỉ được sinh lại SAU khi {g} khoá nên «chờ» không tự gỡ "
                                  "— bác sĩ quyết cho qua đúng bộ lý do (mở/cho qua cổng là QUYỀN CỦA BÁC SĨ)", lenh,
                         {"tham_quyen": ["TQ-03"],
                          "goi": {"khuyen_nghi": f"ĐỀ XUẤT: CHO QUA đúng bộ lý do hiện tại — vòng khoá chết ({con}); "
                                                 f"khắc phục ở khâu ≤ {g} đã xong, chờ không bao giờ tự đủ điều kiện",
                                  "he_qua": f"Cho qua ⇒ {g} được chấm chuẩn khoá lại và khoá phiên bản mới; khâu sau "
                                            "sinh lại, CAPA hoàn tất khắc phục ở khâu sau rồi đánh giá hiệu lực. "
                                            "Chờ ⇒ đề tài đứng vô hạn"}}))
            continue
        viec.append((2, "👤", f"Cổng {g} · {st} ĐANG CHẶN{khoa}: {mo_ta_ly} — bác sĩ quyết cho qua hoặc chờ "
                              "(mở/cho qua cổng là QUYỀN CỦA BÁC SĨ)", lenh))
    return viec


# Lượt governor cũ quá ngần này ngày ⇒ ⚪ (mặc định; hiến chương `nhip.khi_co_van_de.toi_da_ngay` đọc được thì dùng số đó).
NGAY_GOVERNOR_CU = 8
SCHEMA_LUOT_GOVERNOR = "ebm.governor_luot/1"


def _capa_dang_mo(goc_mea: Path, ma: str) -> list[str] | None:
    """Mã các phiếu CAPA CÒN MỞ của đề tài (`exports/<ma>/qms/CAPA/CAPA-*.json`, trạng thái ∉ DONG/HUY — cùng luật
    `capa.py ds --mo`). Không có phiếu nào ⇒ []. Tên đề tài lạ, phiếu hỏng/không đọc được ⇒ None: «không đo được» không
    bao giờ được coi là «không có CAPA mở» lẫn «có CAPA mở» — nơi gọi giữ hành vi cũ."""
    if not ma or any(c in ma for c in "/\\") or ma.startswith("."):
        return None
    thu_muc = goc_mea / "exports" / ma / "qms" / "CAPA"
    if not thu_muc.is_dir():
        return []
    mo: list[str] = []
    for p in sorted(thu_muc.glob("CAPA-*.json")):
        try:
            phieu = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        tt = phieu.get("trang_thai") if isinstance(phieu, dict) else None
        if not isinstance(tt, str) or not tt:
            return None
        if tt not in ("DONG", "HUY"):
            mo.append(str(phieu.get("ma") or p.stem))
    return mo


def _qms_doi_sau(goc_mea: Path, ma: str, luc: dt.datetime) -> str | None:
    """Tệp TRẠNG THÁI QMS của đề tài (sổ khoá `qms/SO_KHOA.json`, phiếu `qms/CAPA/*.json`) sửa SAU mốc lượt ⇒ tên tệp mới
    nhất + giờ sửa; không có/không đọc được ⇒ None. Chỉ hai loại tệp trạng thái đó — sự kiện mở/đóng vỡ khoá đi qua chúng
    (đóng CAPA, chụp lại sổ khoá); vết kiểm toán `VET_KIEM_TOAN.jsonl` không xét (nhật ký, không phải trạng thái).
    Lượt governor chỉ ĐỌC hai loại tệp này nên chạy lượt không tự làm lượt «cũ»."""
    if not ma or any(c in ma for c in "/\\") or ma.startswith("."):
        return None
    qms = goc_mea / "exports" / ma / "qms"
    tep = [qms / "SO_KHOA.json", *sorted((qms / "CAPA").glob("*.json"))] if qms.is_dir() else []
    moi: tuple[float, str] | None = None
    for p in tep:
        try:
            t = p.stat().st_mtime
        except OSError:
            continue
        if moi is None or t > moi[0]:
            moi = (t, p.relative_to(qms).as_posix())
    if moi is None or moi[0] <= luc.timestamp():
        return None
    giu = dt.datetime.fromtimestamp(moi[0], dt.timezone.utc).isoformat(timespec="minutes")
    return f"qms/{moi[1]} ({giu})"


# Trình thông dịch cho lệnh gợi ý governor: venv có `cryptography` (`governor_khi_co_van_de.py` chạy cùng lệnh này).
PY_VENV_GOVERNOR = "~/.ebm-venv/bin/python"

# 05/12/2026 (kiểm toán, việc N1): ba lớp hệ thống của governor (kiểm chứng · giám sát agent · quy chuẩn) đo SỐNG qua
# `governor_nghien_cuu.py lop-he --json` thay cho phần tương ứng của lượt tuần đã lưu. `nguon` = tên công cụ bỏ «.py»
# (governor `do_lop_he`); `tools/obsidian_viec_cho.py` giữ bản sao cùng tập — test đối chiếu.
# 07/12/2026 (R-29): lớp thứ tư — sổ yêu cầu hoàn thiện của bác sĩ (`yeu_cau_hoan_thien`); mục «chờ bác sĩ duyệt» của
# các lớp đến qua `viec_nguoi` (sống) / `viec_nguoi_chung` (lượt tuần) ⇒ dòng 👤 ưu tiên 3, không đổi mã thoát.
NGUON_LOP_HE_GOVERNOR = frozenset({"kiem_chung_he_thong", "giam_sat_agent", "lop_quy_chuan", "yeu_cau_hoan_thien"})
SCHEMA_LOP_HE_GOVERNOR = "ebm.governor_lop_he/1"


def lop_he_governor_song(goc_mea: Path, giay: int = 300) -> dict | None:
    """Đo SỐNG ba lớp hệ thống bằng `medical-ebm-automation/tools/governor_nghien_cuu.py lop-he --json` (chỉ đọc, ~7 s,
    không cần `cryptography`). Phân loại mục nằm DUY NHẤT ở governor (`do_lop_he`) — ở đây chỉ kiểm khuôn.

    Sự cố 05/12/2026 (N1): hòm việc chép «Kiểm chứng hệ thống: 16 mục chưa đo được» từ lượt tuần 04/12 trong khi
    `kiem_chung_he_thong.py kiem --json` sống còn 4 mục chờ đo lại — ảnh chụp tuần không biết lượt nền đã làm tươi.
    Repo y khoa vắng công cụ ⇒ None lặng (bố cục thử nghiệm). Chạy lỗi · quá giờ · JSON sai khuôn · mã thoát lệch danh
    sách mục (lệnh `lop-he` chưa có ở repo y khoa ⇒ mã 3, đầu ra rỗng) ⇒ giác quan CHẾT + None — nơi gọi dùng ảnh chụp
    tuần kèm nhãn tuổi, không bao giờ trình số cũ như số đo hiện hành."""
    cong_cu = goc_mea / "tools" / "governor_nghien_cuu.py"
    if not cong_cu.is_file():
        return None
    nhan = ["", "ba lớp hệ thống đo sống"]
    _SO_GIAC_QUAN["chay"] += 1
    py = str(VENV_PY) if VENV_PY.is_file() else sys.executable
    try:
        r = subprocess.run([py, "-B", str(cong_cu), "lop-he", "--json"], capture_output=True, text=True,
                           timeout=giay, cwd=goc_mea, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        _ghi_chet(nhan, f"quá {giay}s")
        return None
    except (OSError, subprocess.SubprocessError):
        _ghi_chet(nhan, "không chạy được")
        return None
    try:
        kq = json.loads(r.stdout or "")
    except ValueError:
        kq = None
    if (not isinstance(kq, dict) or kq.get("schema") != SCHEMA_LOP_HE_GOVERNOR
            or not isinstance(kq.get("khong_do"), list) or not isinstance(kq.get("viec_he"), list)
            or not all(isinstance(x, dict) for x in kq["khong_do"] + kq["viec_he"])
            or not isinstance(kq.setdefault("viec_nguoi", []), list)
            or not all(isinstance(x, dict) for x in kq["viec_nguoi"])):
        # `viec_nguoi` (07/12/2026) vắng ở repo y khoa cũ ⇒ coi là rỗng; có mà sai khuôn ⇒ không tin cả kết quả.
        _ghi_chet(nhan, f"mã thoát {r.returncode}, đầu ra không đọc được (repo y khoa đã có lệnh lop-he chưa?)")
        return None
    # Mã thoát nói một đằng, danh sách nói một nẻo ⇒ không tin cả hai (fail-closed, không đoán chiều).
    ky_vong = 2 if kq["khong_do"] else (1 if kq["viec_he"] else 0)
    if kq.get("ma_thoat") != r.returncode or ky_vong != r.returncode:
        _ghi_chet(nhan, f"kết quả tự mâu thuẫn (mã {r.returncode}, JSON {kq.get('ma_thoat')!r}, mục suy ra {ky_vong})")
        return None
    return kq


def _khai_bao_nguon(x: object) -> tuple:
    """Phần tử thứ 5 cho dòng 👤 của governor, từ khai báo của NGUỒN (12/12/2026, gốc lỗi NTD-01 gắn nhầm «ngoài danh
    mục» cho 6 YC chờ TQ-11):
      • `tham_quyen` (danh sách không rỗng) ⇒ chuyển nguyên — kiểm mã có thuộc danh mục là việc của
        `nguyen_tac_duyet.tham_quyen_khai`;
      • `du_thao` (danh sách đường dẫn không rỗng) ⇒ ghi đè «căn cứ» của gói: các bản dự thảo + lệnh đo lại — NTD-00 kiểm
        từng tệp mở được (`_dg_can_cu`), nên căn cứ là tệp thật chứ không phải lời tự khai.
    Không có gì để khai ⇒ `()` (dòng 4 trường như cũ)."""
    if not isinstance(x, dict):
        return ()
    d: dict = {}
    tq, du = x.get("tham_quyen"), x.get("du_thao")
    if isinstance(tq, list) and tq:
        d["tham_quyen"] = list(tq)
    if isinstance(du, list) and du and all(isinstance(t, str) and t for t in du):
        lenh = str(x.get("lenh") or "").strip()
        d["goi"] = {"can_cu": f"dự thảo + gói 8 thành phần đã soạn: {', '.join(du[:6])}"
                              + (f" (+{len(du) - 6})" if len(du) > 6 else "") + (f" · đo lại bằng: {lenh}" if lenh else "")}
    return (d,) if d else ()


# Cổng cần CHỮ KÝ theo vai — cùng bộ khoá với `gate_contract._GATE_REQUIRED_STAKEHOLDERS` của repo y khoa (phép thử so hai bên).
CONG_CUNG_NGHIEN_CUU = frozenset({"G2", "G4", "G5", "G8", "G9", "G10"})
# Mục «chờ người» của governor: nguồn ⇒ mã thẩm quyền / ưu tiên. `hoi_dong_cong` xét theo cổng; nguồn khác không có ở đây ⇒ dò chữ.
_TQ_NGUON_GOVERNOR = {"rut_bai_sau_phat_hanh": "TQ-06", "ma_tran_8nt": "TQ-08"}
_UU_NGUON_GOVERNOR = {"rut_bai_sau_phat_hanh": 0, "hoi_dong_cong": 1}


def tham_quyen_muc_governor(x: dict) -> str | None:
    """Mã thẩm quyền của MỘT mục `cho_nguoi` trong lượt governor (26/12/2026); None ⇒ để `chuan_hoa` dò chữ như cũ.

    Governor đã đo «mục này chờ người»; loại thẩm quyền suy từ NGUỒN của phép đo, không đoán theo chữ: governor tự khai
    `tham_quyen` ⇒ dùng nguyên · tiêu chí người ở cổng cứng ⇒ TQ-02 (ký theo vai), cổng khác ⇒ TQ-01 (chủ nhiệm chốt nội dung) ·
    nhất quán xuyên cổng nêu đích danh vai giải quyết (kết cục chính lệch) ⇒ TQ-01 · gói đã phát hành trích bài bị rút ⇒ TQ-06 ·
    triệu tập Hội đồng Khoa học máy có tính phí ⇒ TQ-08."""
    tq = x.get("tham_quyen")
    if isinstance(tq, str) or (isinstance(tq, list) and len(tq) == 1):
        return str(tq if isinstance(tq, str) else tq[0])
    nguon = x.get("nguon")
    if nguon == "hoi_dong_cong":
        m = re.match(r"(G(?:10|[0-9]))\b", str(x.get("mo_ta") or ""))
        return None if not m else ("TQ-02" if m.group(1) in CONG_CUNG_NGHIEN_CUU else "TQ-01")
    if nguon == "nhat_quan_xuyen_cong":
        return "TQ-01" if x.get("vai") else None
    return _TQ_NGUON_GOVERNOR.get(str(nguon))


@_co_the_chay_truoc
def giac_quan_governor_nghien_cuu(goc_mea: Path | None = None, bay_gio: dt.datetime | None = None
                                  ) -> list[tuple]:
    """RESEARCH GOVERNOR — LƯỢT TUẦN (01/12/2026). Bác sĩ (nguyên văn): «Hãy hoàn thiện dieu-phoi-nghien-cuu như một
    "Research Governor Agent" làm trung tâm điều phối toàn bộ 10 cổng.Agent này sẽ thay tôi chịu trách nhiều điều phối
    cả hệ thống nghiên cứu.»

    Chỉ ĐỌC `medical-ebm-automation/state/governor/luot-gan-nhat.json` do `tools/governor_khi_co_van_de.py` ghi khi có dấu hiệu
    (lượt chạy vài phút — không chạy lại ở đây). Mỗi đề tài gộp thành ít dòng để hòm việc ≤ 12 dòng vẫn đọc được:
      - vỡ khoá ⇒ 🤖 ưu tiên 1, mỗi mục một dòng (bước đã khoá mà căn cứ đổi — hệ thay bằng phiên bản mới qua
        CAPA theo P-13; 05/12/2026: trước ghi 👤 «quyền bác sĩ», trái danh mục thẩm quyền đóng NTD-01);
      - hệ còn việc ⇒ MỘT dòng 🤖 ưu tiên 2 (đếm + mục đầu);
      - chờ người có thẩm quyền ⇒ 👤, mỗi loại thẩm quyền MỘT dòng (đếm + vai + mục đầu), nguồn khai mã TQ-xx
        (`tham_quyen_muc_governor`); xác nhận cổng ở khâu cần hoàn thiện chặn tiến độ đề tài ⇒ ưu tiên 1 (NTD-07), gói đã
        phát hành trích bài bị rút ⇒ 0 (NTD-06), còn lại 3 (26/12/2026: trước mọi dòng là 3, không khai mã, nên «chủ nhiệm
        xác nhận lại G1» bị dán «[NTD-01 … — hệ làm]» và nằm gần cuối bảng trong lúc sắp tới ngày nộp Hội đồng);
      - gói ký có ba trục ĐẠT ⇒ 👤 ưu tiên 2 mỗi gói; gói chưa đạt đã nằm trong «hệ còn việc» (NTD-00: hệ quyết trước);
      - mục chưa đo được ⇒ ⚪ (`_CHUA_DO`) — bảng không bao giờ in 🟢 khi còn ⚪.
    Cổng chặn KHÔNG nhắc lại (giác quan «cổng nghiên cứu đang chặn» đã báo). Chưa có lượt / JSON hỏng / sai khuôn ⇒ giác
    quan CHẾT; lượt cũ hơn hạn ⇒ ⚪ «chưa đo được tuần này» và KHÔNG dùng số cũ làm việc hiện hành. Sổ khoá/CAPA của MỘT
    đề tài sửa SAU mốc lượt (`_qms_doi_sau`) ⇒ kết quả lượt của riêng đề tài đó ⇒ ⚪ «chưa đo lại» (03/12/2026: CAPA đã
    đóng mà vẫn in «🔴 VỠ KHOÁ» ưu tiên 1 — báo đỏ giả).
    Ba lớp hệ thống (`nguon` ∈ NGUON_LOP_HE_GOVERNOR) đo SỐNG mỗi lần (`lop_he_governor_song`, 05/12/2026 — N1) và
    thay mục cùng nguồn của lượt tuần; không đo sống được ⇒ dùng mục của lượt tuần kèm nhãn «ảnh chụp lượt tuần …»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "Research Governor lượt tuần"]
    goc_mea = goc_mea or _GOC_MEA
    # venv, KHÔNG python3 hệ thống: thiếu `cryptography` ⇒ chữ ký sổ cái không kiểm được, số đo cổng lệch (03/12/2026 —
    # lượt chạy theo gợi ý cũ ghi đè lượt đúng: C1a 74,7 thay vì 83,3, 2 «cổng chặn» giả). Cùng lệnh với `governor_khi_co_van_de.py`.
    lenh_luot = f"{PY_VENV_GOVERNOR} medical-ebm-automation/tools/governor_nghien_cuu.py luot --ghi"
    # 05/12/2026 (N1): ba lớp hệ thống đo SỐNG — độc lập với lượt tuần, nên vẫn báo khi lượt tuần vắng/cũ/hỏng.
    song = lop_he_governor_song(goc_mea)
    viec_song: list[tuple] = []
    if song is not None:
        gio = str(song.get("luc") or "")[11:16]
        nhan_song = f"Research Governor (đo sống {gio} UTC)" if gio else "Research Governor (đo sống)"
        for x in song["khong_do"]:
            _CHUA_DO.append(f"{nhan_song}: {str(x.get('mo_ta'))[:140]}")
        for x in song["viec_he"]:
            viec_song.append((2, "🤖", f"{nhan_song}: {str(x.get('mo_ta'))[:140]}",
                              str(x.get("lenh") or "python3 tools/governor_nghien_cuu.py lop-he")))
        # 07/12/2026 (R-29): mục đã có dự thảo + gói 8 thành phần, chờ lời duyệt nguyên văn của bác sĩ ⇒ 👤.
        # 12/12/2026: mục mang `tham_quyen` (mã TQ-xx từ sổ) + `du_thao` ⇒ phần tử thứ 5 để NTD-01 xếp đúng loại và
        # gói NTD-00 trỏ tới đúng bản dự thảo.
        for x in song["viec_nguoi"]:
            viec_song.append((3, "👤", f"{nhan_song}: {str(x.get('mo_ta'))[:140]}",
                              str(x.get("lenh") or "python3 tools/governor_nghien_cuu.py lop-he"),
                              *_khai_bao_nguon(x)))
    try:
        kq = json.loads((goc_mea / "state" / "governor" / "luot-gan-nhat.json").read_text(encoding="utf-8"))
    except OSError:
        _ghi_chet(nhan, "chưa có lượt governor nào được lưu — chạy: python3 tools/governor_khi_co_van_de.py --chay")
        return viec_song
    except ValueError:
        _ghi_chet(nhan, "tệp lượt governor hỏng")
        return viec_song
    if not isinstance(kq, dict) or kq.get("schema") != SCHEMA_LUOT_GOVERNOR or not isinstance(kq.get("de_tai"), list):
        _ghi_chet(nhan, "tệp lượt governor sai khuôn")
        return viec_song
    toi_da = NGAY_GOVERNOR_CU
    try:
        hc = json.loads((goc_mea / "config" / "research_governor.json").read_text(encoding="utf-8"))
        v = hc["nhip"]["khi_co_van_de"]["toi_da_ngay"]
        if isinstance(v, int) and not isinstance(v, bool) and v > 0:
            toi_da = v
    except (OSError, ValueError, KeyError, TypeError):
        pass
    try:
        luc = dt.datetime.fromisoformat(str(kq.get("luc")))
        if luc.tzinfo is None:
            luc = luc.replace(tzinfo=dt.timezone.utc)
        tuoi: float | None = ((bay_gio or dt.datetime.now(dt.timezone.utc)) - luc).total_seconds() / 86400
    except (TypeError, ValueError):
        tuoi = None
    if tuoi is None or tuoi > toi_da:
        moc = "không đọc được mốc" if tuoi is None else f"cũ {tuoi:.1f} ngày"
        _CHUA_DO.append(f"Research Governor: lượt gần nhất {moc} (hạn {toi_da} ngày) — chưa đo lại; "
                        f"chạy: {lenh_luot}")
        return viec_song

    def _mo(x: object) -> str:
        return str((x or {}).get("mo_ta") if isinstance(x, dict) else x)[:140]

    def _la_lop_he(x: object) -> bool:
        return isinstance(x, dict) and x.get("nguon") in NGUON_LOP_HE_GOVERNOR

    # Mục ba lớp của lượt tuần: đã đo sống ⇒ bỏ (số sống thay thế); không đo sống được ⇒ giữ, GHI RÕ là ảnh chụp tuần.
    nhan_chup = f" (ảnh chụp lượt tuần {luc.isoformat(timespec='minutes')} — chưa đo sống được)"
    viec: list[tuple] = list(viec_song)
    for x in kq.get("khong_do_chung") or []:
        if _la_lop_he(x) and song is not None:
            continue
        _CHUA_DO.append(f"Research Governor: {_mo(x)}" + (nhan_chup if _la_lop_he(x) else ""))
    for x in kq.get("viec_he_chung") or []:
        if _la_lop_he(x) and song is not None:
            continue
        viec.append((2, "🤖", f"Research Governor: {_mo(x)}" + (nhan_chup if _la_lop_he(x) else ""),
                     str((x or {}).get("lenh") or lenh_luot)))
    for x in kq.get("viec_nguoi_chung") or []:
        if _la_lop_he(x) and song is not None:
            continue
        viec.append((3, "👤", f"Research Governor: {_mo(x)}" + (nhan_chup if _la_lop_he(x) else ""),
                     str((x or {}).get("lenh") or lenh_luot), *_khai_bao_nguon(x)))
    for st in kq["de_tai"]:
        if not isinstance(st, dict):
            continue
        ma = str(st.get("study") or "?")
        lenh_dt = f"{PY_VENV_GOVERNOR} medical-ebm-automation/tools/governor_nghien_cuu.py luot --study {ma}"
        # Sổ khoá / CAPA của đề tài đổi SAU lượt ⇒ kết quả lượt của đề tài này không còn là hiện hành (03/12/2026: CAPA
        # đóng 4 giờ sau lượt mà hòm việc vẫn báo «🔴 VỠ KHOÁ» ưu tiên 1 — báo đỏ giả). ⚪, không dùng số cũ.
        moi = _qms_doi_sau(goc_mea, ma, luc)
        if moi:
            _CHUA_DO.append(f"Research Governor · {ma}: lượt {luc.isoformat(timespec='minutes')} cũ hơn thay đổi "
                            f"{moi} — kết quả của đề tài này chưa đo lại; chạy: {lenh_luot}")
            continue
        for v in st.get("vo_khoa") or []:
            if isinstance(v, dict) and v.get("nguon") == "so_khoa_hieu_luc":
                # Bước 4 bác sĩ duyệt 03/12/2026 (governor ⑮): «Nếu một lỗi hệ thống cùng loại tái diễn thì Research
                # Governor báo đỏ.» Việc phải làm là sửa BIỆN PHÁP của cơ chế hỏng (CAPA hệ thống), KHÔNG phải mở thêm
                # khoá ⇒ không gắn nhãn «mở lại bước đã khoá»; giữ đủ chữ để thấy «TÁI DIỄN».
                viec.append((1, "🤖", f"Research Governor · {ma}: 🔴 {str(v.get('mo_ta'))[:260]} (chỉ tiêu bước 4: "
                                      "0 lần mở khoá do lỗi hệ thống — hệ sửa biện pháp của cơ chế này qua CAPA hệ "
                                      "thống, không mở thêm khoá)", str(v.get("lenh") or lenh_dt)))
                continue
            # 05/12/2026 (kiểm toán, việc M2): «mở lại bước đã khoá» KHÔNG thuộc danh mục thẩm quyền đóng TQ-01..15
            # (NTD-01) — P-13: khâu đã khoá chỉ được THAY bằng phiên bản mới qua CAPA (`so_khoa mo` → sửa tại nguồn →
            # khoá vN+1), đó là việc hệ. Dòng cũ ghi 👤 «là quyền bác sĩ» rồi bị NTD-01 chuyển 🤖 «hệ làm» — hai nhãn
            # ngược nhau trên cùng một dòng. Phần của người giữ đúng chỗ: PI xác nhận CAPA nghiêm trọng (gói ký
            # `capa.py xac-nhan-pi`) và tiêu chí người trên phiên bản mới khi tới lượt.
            viec.append((1, "🤖", f"Research Governor · {ma}: 🔴 VỠ KHOÁ — {_mo(v)} — hệ thay bằng phiên bản mới qua "
                                  "CAPA (P-13: so_khoa mo → sửa tại nguồn → khoá vN+1); PI xác nhận CAPA nghiêm trọng "
                                  "và tiêu chí người trên phiên bản mới khi tới lượt",
                         str((v or {}).get("lenh") or lenh_dt)))
        he = [x for x in (st.get("viec_he") or []) if isinstance(x, dict)]
        if he:
            viec.append((2, "🤖", f"Research Governor · {ma}: hệ còn {len(he)} việc — đầu tiên: {_mo(he[0])}",
                         str(he[0].get("lenh") or lenh_dt)))
        theo_tq: dict[str, list[dict]] = {}
        for x in st.get("cho_nguoi") or []:
            if isinstance(x, dict):
                theo_tq.setdefault(tham_quyen_muc_governor(x) or "", []).append(x)
        for tq, nguoi in theo_tq.items():      # một gói chỉ mang MỘT loại thẩm quyền ⇒ mỗi loại một dòng (26/12/2026)
            vai = sorted({str(x["vai"]) for x in nguoi if x.get("vai")})
            viec.append((min(_UU_NGUON_GOVERNOR.get(str(x.get("nguon")), 3) for x in nguoi), "👤",
                         f"Research Governor · {ma}: {len(nguoi)} việc chờ người có thẩm quyền"
                         + (f" ({', '.join(vai)})" if vai else "") + f" — đầu tiên: {_mo(nguoi[0])}",
                         str(nguoi[0].get("lenh") or lenh_dt), *(({"tham_quyen": [tq]},) if tq else ())))
        for g in st.get("goi_ky") or []:
            if not isinstance(g, dict) or (g.get("ba_truc") or {}).get("ket") != "DAT":
                continue
            # Bước 2 bác sĩ duyệt 03/12/2026: chỉ khoá khi MỌI chuẩn của khâu đã đo và đều đạt ⇒ gói ký mà chuẩn khoá
            # chưa DAT (governor ⑧b) sẽ bị từ chối khoá sau khi ký — không trình (việc hệ đã có dòng 🤖). Lượt governor
            # cũ chưa có trường «chuan_khoa» ⇒ giữ cách cũ (không đoán).
            ck = g.get("chuan_khoa")
            if ck is not None and (not isinstance(ck, dict) or ck.get("ket") != "DAT"):
                continue
            vai_g = "/".join(map(str, g["vai"])) if isinstance(g.get("vai"), list) else str(g.get("vai"))
            viec.append((2, "👤", f"Research Governor · {ma}: gói ký {g.get('gate')} — {vai_g} sẵn sàng trình (ba trục "
                                  "khoa học · đạo đức & nguyên tắc · chất lượng ĐẠT"
                                  + (" · chuẩn khoá ĐẠT" if ck is not None else "")
                                  + "); ký là quyền người có thẩm quyền",
                         f"cd medical-ebm-automation && python3 tools/nguyen_tac_cong.py trinh-ky --study {ma} "
                         f"--cong {g.get('gate')}"))
        kd = st.get("khong_do") or []
        if kd:
            _CHUA_DO.append(f"Research Governor · {ma}: {len(kd)} mục chưa đo được — đầu tiên: {_mo(kd[0])}")
    return viec


# Lý do chặn thuộc phần VIỆC CỦA HỆ (tiền tố do `nguyen_tac_cong.trinh_ky` sinh): hệ còn việc · chờ cổng tiền đề (đã có
# dòng riêng) · bảng phân công lỗi · nguyên tắc chưa đo được. Lý do khác (sổ khoá, CAPA, vết kiểm toán, nguyên tắc ĐỎ…)
# ⇒ giữ 👤 (thận trọng: không giấu một việc có thể cần người).
_LY_DO_VIEC_HE = re.compile(r"^(hệ còn việc:|cổng tiền đề chưa đạt:|bộ chấm phát tiêu chí chưa gán trách nhiệm|"
                            r"nguyên tắc \S+ «.*» chưa đo được)")


def ly_do_chan_la_viec_he(ly_do: str) -> bool:
    return bool(_LY_DO_VIEC_HE.search(str(ly_do).strip()))


def _nap_api_khi_can():
    """Nạp `tools/api_khi_can.py` (cùng repo) — một nguồn duy nhất cho luật đọc chính sách và sổ; lỗi ⇒ None."""
    try:
        sp = _ilu_mea.spec_from_file_location("_akc_tdxv", REPO / "tools" / "api_khi_can.py")
        m = _ilu_mea.module_from_spec(sp)
        sys.modules[sp.name] = m
        sp.loader.exec_module(m)
        return m
    except Exception:  # noqa: BLE001
        return None


def _chinh_sach_api_khi_can() -> dict | None:
    m = _nap_api_khi_can()
    return m.doc_chinh_sach() if m else None


# Cơ chế API khi cần chưa xét quá số ngày này ⇒ ⚪ (hook đầu phiên phóng mỗi 6 giờ; tác vụ tháng là lưới đỡ cuối).
NGAY_API_KHI_CAN_CU = 8
# Báo cáo kiểm lạc chủ đề tự động có mục nghi lạc còn nổi trên hòm việc trong số ngày này (máy không gỡ mục — bác sĩ rà).
NGAY_BAO_CAO_CHU_DE = 14


# Chẩn đoán lỗi một việc của lượt API khi cần từ ĐUÔI nhật ký từng công cụ (20/11/2026: lượt 04:30 lỗi vì NCBI chặn IP —
# công cụ A12 tra PubMed trước khi gọi API — mà hòm việc báo «kiểm khoá/tín dụng/trần ở console», bác sĩ đi tìm sai chỗ).
_LOI_NCBI = re.compile(r"misuse\.ncbi|MÁY CHỦ NCBI|NCBI[^\n]{0,80}(?:chặn|block)|info@ncbi\.nlm\.nih\.gov", re.I)
_LOI_API = re.compile(r"\b(?:401|403)\b|authenticat|api[ _-]?key|credit|billing|HetNganSach|trần chi phí|"
                      r"\b429\b|rate[ _-]?limit|overloaded|\b529\b", re.I)
_LOI_MANG = re.compile(r"timed? ?out|ConnectionError|Connection (?:reset|refused|aborted)|Name or service not known|"
                       r"nodename nor servname|Temporary failure in name resolution|SSLError", re.I)


def chan_doan_loi_api_khi_can(r: dict) -> tuple[int, str]:
    """(ưu tiên, gợi ý) cho một việc LỖI: NCBI chặn IP · lỗi Claude API (khoá/tín dụng/trần/giới hạn tốc độ) · lỗi mạng ·
    không rõ. Đọc `dung` + `duoi` của từng `chi_tiet`. NCBI chặn KHÔNG phải lỗi của API Claude (không tốn tiền, không cần
    console) ⇒ ưu tiên 3 và trỏ đúng cách gỡ."""
    van = " ".join([str(r.get("dung") or "")] + [str((c or {}).get("duoi") or "") for c in (r.get("chi_tiet") or [])
                                                  if isinstance(c, dict) and not c.get("ok", True)])
    if _LOI_NCBI.search(van):
        return 3, ("NCBI chặn IP thoát hiện tại — KHÔNG phải lỗi Claude API: đổi đường mạng/VPN rồi chạy lại, đo bằng "
                   "medical-ebm-automation/tools/do_mang_nguon.py; chặn lâu ⇒ liên hệ info@ncbi.nlm.nih.gov")
    if _LOI_API.search(van):
        return 2, "lỗi Claude API — kiểm khoá/tín dụng/trần ở console.anthropic.com"
    if _LOI_MANG.search(van):
        return 3, "lỗi mạng tạm thời — chạy lại khi mạng ổn"
    return 2, "nguyên nhân chưa rõ — xem ~/.ebm-api-khi-can.json.log"


def giac_quan_api_khi_can(goc: Path | None = None, bay_gio: dt.datetime | None = None) -> list[tuple[int, str, str, str]]:
    """CƠ CHẾ TỰ CHẠY API CLAUDE KHI CẦN (18/11/2026, bác sĩ duyệt) — `tools/api_khi_can.py`, chính sách sync/api-khi-can.json.

    Chỉ ĐỌC chính sách + sổ lượt chạy `~/.ebm-api-khi-can.json` + báo cáo KIEM-CHU-DE-KHI-CAN_*.json — không gọi API:
      • chính sách vắng/hỏng ⇒ ⚪ (cơ chế TẮT — không được đọc thành «đang tự chạy»);
      • chưa xét lần nào / quá NGAY_API_KHI_CAN_CU ngày ⇒ ⚪ (hook đầu phiên chưa áp, hoặc lượt nền chết);
      • lượt gần nhất có việc LỖI ⇒ 👤 kèm chẩn đoán (`chan_doan_loi_api_khi_can`: NCBI chặn IP ưu tiên 3 · lỗi Claude
        API ưu tiên 2 · mạng · chưa rõ);
      • báo cáo kiểm lạc chủ đề tự động ≤ NGAY_BAO_CAO_CHU_DE ngày có mục NGHI LẠC ⇒ 👤 ưu tiên 2 (bác sĩ rà; máy không gỡ).
    Việc «cần chạy» từng loại do hai giác quan CAFÉ-S / kiểm máy báo (🛎 khi chính sách cho tự chạy) — không báo trùng ở đây."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "API Claude khi cần"]
    m = _nap_api_khi_can()
    cs = m.doc_chinh_sach() if m else None
    if cs is None:
        _ghi_chet(nhan, "chính sách sync/api-khi-can.json vắng/hỏng — cơ chế TẮT")
        return []
    if not any(cs["tu_chay"].values()):
        return []
    so = m.doc_so()
    try:
        cuoi = dt.datetime.fromisoformat(str(so.get("lan_xet_cuoi"))[:19])
    except ValueError:
        _ghi_chet(nhan, "chưa xét lần nào — hook đầu phiên chưa áp? (python3 tools/dong_bo_hook_sessionstart.py --ap-dung)")
        return []
    bay_gio = bay_gio or dt.datetime.now()
    if (bay_gio - cuoi).days > NGAY_API_KHI_CAN_CU:
        _ghi_chet(nhan, f"chưa xét {(bay_gio - cuoi).days} ngày (lần cuối {cuoi:%d/%m %H:%M}) — lượt nền có chạy không?")
    viec: list[tuple[int, str, str, str]] = []
    luot = (so.get("luot") or [None])[-1]
    if isinstance(luot, dict):
        for v, r in (luot.get("viec") or {}).items():
            if isinstance(r, dict) and r.get("ket_qua") == "loi":
                ly = r.get("dung") or (f"{r.get('so_loi')} việc lỗi" if r.get("so_loi") else r.get("duoi") or "lỗi")
                uu, goi_y = chan_doan_loi_api_khi_can(r)
                viec.append((uu, "👤", f"API khi cần {str(luot.get('luc'))[:16].replace('T', ' ')}: {m.TEN_VIEC.get(v, v)} "
                                       f"LỖI — {str(ly)[:120]} ({goi_y})",
                             f"python3 tools/api_khi_can.py --chay --chi {v}"))
    for js in sorted(((goc or REPO) / "EBM-Dashboards" / "derivatives").glob("KIEM-CHU-DE-KHI-CAN_*.json"))[-1:]:
        try:
            d = json.loads(js.read_text(encoding="utf-8"))
            luc = dt.datetime.fromisoformat(str(d.get("luc"))[:19])
        except (OSError, ValueError):
            continue
        ket = [k for k in d.get("ket_qua") or [] if isinstance(k, dict)]
        so_lac = sum(len(k.get("off_topic") or []) for k in ket)
        if so_lac and (bay_gio - luc).days <= NGAY_BAO_CAO_CHU_DE:
            n_db = sum(1 for k in ket if k.get("off_topic"))
            viec.append((2, "👤", f"Kiểm lạc chủ đề tự động {luc:%d/%m}: {so_lac} mục NGHI LẠC ở {n_db} dashboard — bác sĩ rà "
                                  "(máy không gỡ mục nào)", f"open {js.with_suffix('.md').relative_to(goc or REPO).as_posix()}"))
    return viec


NHANH_Y_KHOA = "feat/r1-1-2-design-gap-remediation"


def _doc_agent_origin_y_khoa(ten: str) -> bytes | None:
    """Bản `.claude/agents/<ten>` trên origin của nhánh y khoa (đã fetch — không gọi mạng). Lỗi/vắng ⇒ None."""
    try:
        r = subprocess.run(["git", "-C", str(_GOC_MEA), "show", f"origin/{NHANH_Y_KHOA}:.claude/agents/{ten}"],
                           capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def _doc_agent_chieu(ten: str, goc: bytes, y_khoa: bytes) -> str:
    """Bên nào mới hơn (`dong_bo_agent_y_khoa.chieu_lech`): «goc_moi» · «y_khoa_moi» · «khong_ro»."""
    sp = _ilu_mea.spec_from_file_location("_dbay_tdxv", Path(__file__).resolve().parent / "dong_bo_agent_y_khoa.py")
    m = _ilu_mea.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m.chieu_lech(ten, goc, y_khoa, repo=REPO, rev_goc="HEAD", mea=_GOC_MEA, rev_y_khoa=f"origin/{NHANH_Y_KHOA}")


_PR_MO_CACHE: dict[str, list[tuple[int, str, list[str], bool]] | None] = {}


def _pr_mo_cham_agent(orr: str, chay=None) -> list[tuple[int, str, list[str], bool]] | None:
    """PR MỞ của `orr` kèm danh sách tệp: [(số, nhánh head, [đường dẫn], là nháp)] — gọi gh MỘT lần mỗi repo mỗi lượt.

    Phiên Cloud / gh lỗi / JSON lạ ⇒ None (không biết), KHÔNG phải «không có PR»."""
    if orr in _PR_MO_CACHE:
        return _PR_MO_CACHE[orr]
    chay = chay or (lambda lenh: _chay(lenh, giay=45))
    kq = None
    if not la_phien_cloud():
        try:
            prs = json.loads(chay(["gh", "pr", "list", "--repo", orr, "--state", "open", "--limit", "50", "--json",
                                   "number,headRefName,isDraft,files"]))
            if isinstance(prs, list):
                kq = [(int(x["number"]), str(x.get("headRefName") or ""),
                       [str(f.get("path") or "") for f in (x.get("files") or [])], bool(x.get("isDraft")))
                      for x in prs]
        except (ValueError, KeyError, TypeError):
            kq = None
    _PR_MO_CACHE[orr] = kq
    return kq


def _doc_agent_pr_mo(ten: str, chay=None) -> list[tuple[str, int, bool, bytes]] | None:
    """Bản `.claude/agents/<ten>` trong MỌI PR mở (cả hai repo) có chạm tệp đó: [(«gốc»/«y khoa», số PR, nháp, nội dung)].

    Nội dung đọc qua `gh api …/contents?ref=<nhánh head>` (raw). Một repo không đọc được danh sách PR ⇒ None cho cả hàm (không
    biết ⇒ cảm biến giữ hành vi cũ «cần PR cặp», không giấu lệch). Một PR đọc nội dung lỗi ⇒ bỏ riêng PR đó."""
    chay = chay or (lambda lenh: _chay(lenh, giay=45))
    duong_tep = f".claude/agents/{ten}"
    ra = []
    for nhan, duong in (("gốc", REPO), ("y khoa", _GOC_MEA)):
        orr = _owner_repo_tu_remote(duong) if duong.exists() else ""
        if not orr:
            return None
        prs = _pr_mo_cham_agent(orr, chay=chay)
        if prs is None:
            return None
        for so, nhanh, tep, nhap in prs:
            if duong_tep not in tep or not nhanh:
                continue
            try:
                r = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw",
                                    f"repos/{orr}/contents/{duong_tep}?ref={nhanh}"], capture_output=True, timeout=45)
            except (OSError, subprocess.TimeoutExpired):
                continue
            if r.returncode == 0:
                ra.append((nhan, so, nhap, r.stdout))
    return ra


@_co_the_chay_truoc
def giac_quan_agent_lech(goc_agents: Path, mea_agents: Path,
                         doc_origin=None, doc_pr_mo=None, doc_chieu=None) -> list[tuple]:
    """Agent `.claude/agents/*.md` của repo GỐC phải trùng từng byte bản ở repo Y KHOA (PM-15, kiểm toàn diện 02/10/2026).

    Chỉ một tệp doctrine (`_CONNECTOR-CHUNG-CU.md`, BH107) từng được so; cặp PR #77↔#61 cho thấy gộp một bên là hai bản lệch mà không
    chốt nào đỏ — vd agent kê đơn sửa ở một repo, quên repo kia. Không chặn commit (hai PR cặp có thể lệch pha vài giờ) — chỉ nhắc 🤖.
    Vắng repo y khoa ⇒ giác quan chết (⚪).

    VÁ 21/11/2026 — `doc_origin(tên) -> bytes | None` (bản trên origin của nhánh y khoa, đã fetch): tệp lệch mà origin ĐÃ trùng gốc
    là «cây y khoa trên máy chưa kéo», KHÔNG phải «thiếu PR cặp». Đo 21/11: PR cặp y khoa #351 đã gộp mà hòm việc vẫn báo «2 lệch
    nội dung — đồng bộ bằng PR CẶP» vì cây chính sau origin 5 commit (phiên khác giữ thay đổi chồng lấn) — làm theo sẽ mở PR TRÙNG.
    Nay tách hai dòng: cần PR cặp ⇒ `tools/dong_bo_agent_y_khoa.py --ap-dung --mo-pr`; chỉ cần kéo cây ⇒ `git pull --ff-only`.
    Không có `doc_origin` (hoặc đọc origin lỗi cho một tệp) ⇒ coi tệp đó như cần PR cặp — hành vi cũ, không giấu lệch.

    VÁ 29/11/2026 — `doc_pr_mo(tên) -> [(«gốc»/«y khoa», số PR, nháp, nội dung)] | None`: chiều NGƯỢC của vá 21/11. Đo 29/11: PR y
    khoa #444 (bản cặp dao-duc-dang-ky) ĐÃ gộp, PR cặp gốc #518 đã mở và chỉ chờ bác sĩ gộp — mà bảng vẫn báo 🤖 «đồng bộ bằng PR
    CẶP», làm theo là mở PR TRÙNG. Nay tệp lệch mà một PR mở ở repo này mang ĐÚNG nội dung của repo kia (gộp xong là hết lệch) ⇒
    dòng riêng «PR cặp đã mở — chờ gộp» (cờ thứ tư «👤»: gộp là thẩm quyền bác sĩ), không còn ở dòng 🤖. PR mở chạm tệp mà nội dung
    KHÁC bản bên kia ⇒ vẫn là lệch cần xử lý (PR đó chưa đồng bộ). `doc_pr_mo` trả None/ném lỗi ⇒ hành vi cũ.

    VÁ 26/12/2026 — `doc_chieu(tên, bản gốc, bản y khoa)`: tệp mà y khoa mới hơn (hoặc không rõ bên nào mới hơn) KHÔNG được
    khuyên chạy `--ap-dung`. Đo 26/12: 9 agent vừa gộp ở y khoa bị khuyên «PR CẶP», làm theo là xoá nội dung mới. Không có
    `doc_chieu` hoặc nó lỗi ⇒ vẫn báo lệch như cũ (công cụ gương tự xét chiều lần nữa trước khi chép)."""
    _SO_GIAC_QUAN["chay"] += 1
    if not (goc_agents.is_dir() and mea_agents.is_dir()):
        _ghi_chet(["", "agent gốc ↔ y khoa"], "thiếu một trong hai thư mục .claude/agents")
        return []
    goc = {p.name: p for p in goc_agents.glob("*.md")}
    mea = {p.name: p for p in mea_agents.glob("*.md")}
    lech = sorted(n for n in goc.keys() & mea.keys() if goc[n].read_bytes() != mea[n].read_bytes())
    chi_mot = sorted(goc.keys() ^ mea.keys())
    if not lech and not chi_mot:
        return []
    keo_cay = []
    if doc_origin is not None:
        for n in lech:
            try:
                if doc_origin(n) == goc[n].read_bytes():
                    keo_cay.append(n)
            except Exception:  # noqa: BLE001 — đọc origin lỗi ⇒ giữ ở nhóm «cần PR cặp» (không giấu lệch)
                pass
    cho_gop: dict[str, list[str]] = {}
    if doc_pr_mo is not None:
        for n in lech:
            if n in keo_cay:
                continue
            try:
                ban_pr = doc_pr_mo(n)
            except Exception:  # noqa: BLE001 — đọc PR lỗi ⇒ giữ ở nhóm «cần PR cặp» (không giấu lệch)
                ban_pr = None
            for nhan, so, nhap, noi_dung in ban_pr or []:
                ben_kia = mea[n] if nhan == "gốc" else goc[n]
                if noi_dung == ben_kia.read_bytes():
                    cho_gop.setdefault(n, []).append(f"{nhan} #{so}" + (" nháp" if nhap else ""))
    nguoc: dict[str, list[str]] = {"y_khoa_moi": [], "khong_ro": []}
    if doc_chieu is not None:
        for n in lech:
            if n in keo_cay or n in cho_gop:
                continue
            try:
                chieu = doc_chieu(n, goc[n].read_bytes(), (doc_origin(n) if doc_origin else None) or mea[n].read_bytes())
            except Exception:  # noqa: BLE001 — không xét được chiều ⇒ giữ ở nhóm «cần PR cặp» (không giấu lệch)
                continue
            if chieu in nguoc:
                nguoc[chieu].append(n)
    khong_chep = {n for v in nguoc.values() for n in v}
    lech_pr = [n for n in lech if n not in keo_cay and n not in cho_gop and n not in khong_chep]
    ra = []
    mo_ta = []
    if lech_pr:
        mo_ta.append(f"{len(lech_pr)} lệch nội dung ({', '.join(lech_pr[:4])}{'…' if len(lech_pr) > 4 else ''})")
    if chi_mot:
        mo_ta.append(f"{len(chi_mot)} chỉ có ở một bên ({', '.join(chi_mot[:4])}{'…' if len(chi_mot) > 4 else ''})")
    if mo_ta:
        ra.append((2, "Agent gốc ↔ y khoa: " + "; ".join(mo_ta) + " — đồng bộ bằng PR CẶP (cùng nội dung ở cả hai repo)",
                   "python3 tools/dong_bo_agent_y_khoa.py  # rồi --ap-dung --mo-pr" if lech_pr
                   else "diff -rq .claude/agents medical-ebm-automation/.claude/agents"))
    for khoa, mo in (("y_khoa_moi", "bản Y KHOA mới hơn — gương VỀ GỐC bằng PR gốc"),
                     ("khong_ro", "không rõ bên nào mới hơn — xem tay từng tệp")):
        if nguoc[khoa]:
            v = nguoc[khoa]
            ra.append((2, f"Agent gốc ↔ y khoa: {len(v)} tệp {mo}, KHÔNG chép gốc đè lên ({', '.join(v[:4])}"
                          f"{'…' if len(v) > 4 else ''})",
                       "python3 tools/guong_agent_tu_dong.py --chay  # máy tự làm mỗi phiên; lệnh này làm ngay" if khoa == "y_khoa_moi"
                       else "python3 tools/dong_bo_agent_y_khoa.py  # chỉ đọc, xem đủ danh sách"))
    if keo_cay:
        ra.append((3, f"Agent: origin y khoa ĐÃ trùng gốc nhưng cây y khoa trên máy chưa kéo ({len(keo_cay)}: "
                      f"{', '.join(keo_cay[:4])}{'…' if len(keo_cay) > 4 else ''}) — không mở PR cặp trùng",
                   "git -C medical-ebm-automation pull --ff-only  # khi phiên khác không giữ thay đổi chồng lấn"))
    if cho_gop:
        ds = [f"{n} ← {', '.join(v)}" for n, v in sorted(cho_gop.items())]
        ra.append((3, f"Agent gốc ↔ y khoa: {len(ds)} lệch đã có PR cặp MỞ ({'; '.join(ds[:4])}"
                      f"{'…' if len(ds) > 4 else ''}) — máy gộp khi CI xanh (bác sĩ 01/12/2026); không mở PR cặp trùng",
                   "gh pr view <số> --json state,mergeable,statusCheckRollup  # xanh + MERGEABLE ⇒ gh pr merge <số>", "🤖"))
    return ra


# ── BÌNH DUYỆT ĐỘC LẬP TRƯỚC MỐC NỘP/KHOÁ (14/11/2026) ──────────────────────────────────────────────────────────────────
# Thư mục HỆ THỐNG trong exports/ của repo y khoa — khớp `list_studies._THU_MUC_HE_THONG` (không phải đề tài).
_THU_MUC_HE_THONG_EXPORTS = frozenset({"chatgpt_project", "phase_2b"})
# Tệp GÓI nộp/khoá: nội dung nguồn (md). Bản .docx dựng lại từ md (lượt dựng lại đổi byte mà không đổi nội dung) nên KHÔNG
# tính — sửa tay thẳng vào .docx là rủi ro còn lại đã biết.
_TIEN_TO_GOI = ("DE_CUONG_NOP_HOI_DONG", "DE_CUONG_THONG_NHAT")
_HEX64 = re.compile(r"\b[0-9a-f]{64}\b")
# Ngày trong PHẦN ĐẦU bản bình duyệt (chỉ dùng khi tên tệp không mang ngày): «Bình duyệt độc lập ngày 29/10/2026» hoặc dòng
# nhãn «Ngày: …» / «Ngày bình duyệt: …» / «Date: …». Chỉ đọc 1.500 ký tự đầu — thân bài nhắc ngày của sự kiện KHÁC.
_NGAY_BAN_BINH_DUYET = (
    re.compile(r"(?:bình duyệt|phản biện)[^\n]{0,60}?\bngày\s+(\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})", re.IGNORECASE),
    re.compile(r"^[\s>*#_-]*(?:ngày(?:\s+(?:bình duyệt|phản biện))?|date)[\s*_]*[:：][\s*_]*"
               r"(\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})", re.IGNORECASE | re.MULTILINE),
)


def _mau_ban_binh_duyet(ma: str) -> re.Pattern:
    """`PHAN_BIEN_<NHÃN…>_[<YYYYMMDD>_]<mã>.md` — tên thật đo trên exports/ 14/11/2026: agent `binh-duyet` ghi
    `PHAN_BIEN_DE_CUONG_NOP_20261029_<mã>.md`. Nhóm 1 = ngày ở tên (có thể vắng)."""
    return re.compile(rf"PHAN_BIEN_(?:[A-Z]+_)*(?:(\d{{8}})_)?{re.escape(ma)}\.md")


def _ban_binh_duyet(thu_muc: Path, ma: str) -> list[Path]:
    """Mọi bản bình duyệt ĐỘC LẬP của gói: `PHAN_BIEN_*_<mã>.md` + `G8_PEER_REVIEW_REPORT_<mã>.md` (người phản biện thật).

    KHÔNG tính: biên bản hội đồng cổng (`hoi_dong/` — tư vấn, chính nó đã cho gói 29/10 đi qua), `PHAN-HOI-BINH-DUYET_*`
    và `QUYET-DINH-BINH-DUYET_*` (thư phản hồi/quyết định của tác giả, không phải bản bình duyệt)."""
    mau = _mau_ban_binh_duyet(ma)
    g8 = f"G8_PEER_REVIEW_REPORT_{ma}.md"
    return sorted(p for p in thu_muc.iterdir() if p.is_file() and (mau.fullmatch(p.name) or p.name == g8))


def _ngay_ban_binh_duyet(p: Path, ma: str, noi_dung: str) -> dt.date | None:
    """Ngày bình duyệt ghi TRONG tệp (tên `…_<YYYYMMDD>_<mã>.md`, rồi phần đầu nội dung) — không bao giờ đọc mtime
    (OneDrive làm trôi mtime). Không định được ⇒ None."""
    m = _mau_ban_binh_duyet(ma).fullmatch(p.name)
    if m and m.group(1):
        try:
            return dt.datetime.strptime(m.group(1), "%Y%m%d").date()
        except ValueError:
            pass
    dau = noi_dung[:1500]
    for mau in _NGAY_BAN_BINH_DUYET:
        k = mau.search(dau)
        if not k:
            continue
        for dinh_dang in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return dt.datetime.strptime(k.group(1), dinh_dang).date()
            except ValueError:
                continue
    return None


def van_tay_goi(thu_muc: Path) -> dict[str, str]:
    """sha256 từng tệp gói nộp/khoá đang có (tên tệp → hex) — người bình duyệt ghi các dòng này vào bản bình duyệt để cảm
    biến đo theo NỘI DUNG (`--van-tay-goi <mã>`)."""
    ma = thu_muc.name
    goi = [thu_muc / f"{tien_to}_{ma}.md" for tien_to in _TIEN_TO_GOI]
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in goi if p.is_file()}


# Giờ Việt Nam (UTC+7, không đổi giờ theo mùa) — chỉ để HIỂN THỊ mốc trong dòng báo (phiên Cloud chạy theo UTC). Phán quyết
# KHÔNG dùng giờ: 16/12/2026 bỏ hẳn suy luận theo ngày (xem `_xet_goi_g10`).
_GIO_VN = dt.timezone(dt.timedelta(hours=7))


def _ngay_vn(luc: dt.datetime) -> dt.date:
    """Ngày theo giờ VN: mốc có múi ⇒ đổi sang UTC+7; mốc không múi ⇒ coi là giờ máy VN (đúng cách bộ lắp G10 ghi)."""
    return (luc.astimezone(_GIO_VN) if luc.tzinfo else luc).date()


def _manifest_g10(ck: object) -> tuple[dict[str, str], str | None, dt.datetime | None]:
    """(tên tệp → sha256 trong `release_manifest`, `release_manifest.package_sha256`, lúc manifest được VIẾT) từ
    G10_checkpoint.json đã nạp; chỉ đọc.

    Lúc viết: khoá `release_manifest_written_at` (giờ UTC CÓ múi) do `g10_quality_gate.py` ghi CÙNG lượt ghi manifest
    (thêm 16/12/2026). Checkpoint cũ không có khoá này, hoặc giờ không múi ⇒ None (không suy từ `generated_at`: bộ chấm ghi
    đè manifest mà GIỮ `generated_at` — `PF.ghi_checkpoint_giu_moc_sinh`)."""
    if not isinstance(ck, dict):
        return {}, None, None
    rm = ck.get("release_manifest")
    tep = rm.get("files") if isinstance(rm, dict) else None
    manifest: dict[str, str] = {}
    if isinstance(tep, dict):
        for v in tep.values():
            if isinstance(v, dict) and v.get("path") and v.get("sha256"):
                manifest[Path(str(v["path"])).name] = str(v["sha256"]).strip().lower()
    goi = str(rm.get("package_sha256") or "").strip().lower() if isinstance(rm, dict) else ""
    try:
        luc: dt.datetime | None = dt.datetime.fromisoformat(str(ck.get("release_manifest_written_at")))
    except ValueError:
        luc = None
    return manifest, goi or None, (luc if luc is not None and luc.tzinfo else None)


def _van_tay_trong_ban(noi_dung: str, bam: dict[str, str], manifest: dict[str, str]) -> dict[str, set[str]]:
    """Tên tệp gói → tập sha256 bản bình duyệt ghi là ĐÃ ĐỌC (16/12/2026). Hai cách gắn, đều theo NỘI DUNG:

      (1) dòng mang ĐÚNG MỘT tên tệp gói và ≥ 1 chuỗi 64 hex ⇒ các hex đó gắn với tệp ấy — khuôn `--van-tay-goi`
          «sha256 <hex>  <tên tệp>», bảng Markdown «| <tên tệp> | <hex> |» cũng được;
      (2) chuỗi 64 hex TRÙNG băm hiện hành của một tệp gói, hoặc trùng băm của tệp đó trong `release_manifest` G10 ⇒ gắn
          với tệp đó dù dòng không mang tên (bản cũ chỉ dán băm trơ).
    Hex không gắn được tệp nào (băm gói G10, băm tệp khác…) bị bỏ qua — không đoán."""
    gan: dict[str, set[str]] = {}
    tra_nguoc: dict[str, set[str]] = {}
    for ten, h in [*bam.items(), *((t, h) for t, h in manifest.items() if t in bam)]:
        tra_nguoc.setdefault(h, set()).add(ten)
    mau_ten = {ten: re.compile(re.escape(ten) + r"(?!\w)") for ten in bam}
    for dong in noi_dung.splitlines():
        hexes = _HEX64.findall(dong.lower())
        if not hexes:
            continue
        co_ten = [ten for ten, mau in mau_ten.items() if mau.search(dong)]
        if len(co_ten) == 1:
            gan.setdefault(co_ten[0], set()).update(hexes)
        for h in hexes:
            for ten in tra_nguoc.get(h, ()):
                gan.setdefault(ten, set()).add(h)
    return gan


def _dong_van_tay_g8(thu_muc: Path, ma: str) -> str:
    """Bản nhận xét G8 do `phan_bien_doc_lap_api.py` viết đi kèm `G8_PEER_REVIEW_PROVENANCE_<mã>.json` mang
    `ban_thao: {tep, sha256}` (tệp người phản biện đã đọc). Trả dòng khuôn `--van-tay-goi` để gắn như vân tay của bản G8;
    vắng/hỏng ⇒ chuỗi rỗng (bản G8 khi đó chỉ được gắn bằng vân tay ghi trong chính nó)."""
    try:
        ng = json.loads((thu_muc / f"G8_PEER_REVIEW_PROVENANCE_{ma}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    bt = ng.get("ban_thao") if isinstance(ng, dict) else None
    if not isinstance(bt, dict) or not bt.get("tep") or not bt.get("sha256"):
        return ""
    return f"\nsha256 {str(bt['sha256']).strip().lower()}  {Path(str(bt['tep'])).name}\n"


def _nhan_g10(ck: object, luc_viet: dt.datetime | None) -> str:
    """Nhãn hiển thị mốc G10: lúc manifest được viết (có múi) nếu có, không thì ngày lắp `generated_at` (chỉ để đọc)."""
    if luc_viet is not None:
        return f"manifest viết {luc_viet.astimezone(_GIO_VN):%H:%M %d/%m/%Y}"
    try:
        return f"lắp {_ngay_vn(dt.datetime.fromisoformat(str(ck.get('generated_at')))):%d/%m/%Y}"  # type: ignore[union-attr]
    except (AttributeError, ValueError):
        return "chưa rõ mốc lắp"


def _chuan_ten_de_tai(ten: str) -> str:
    """Chuẩn hoá tên đề tài đúng như `gate_contract.is_real_study_denylisted`: bỏ khoảng trắng đầu/cuối, NFC, casefold."""
    return unicodedata.normalize("NFC", (ten or "").strip()).casefold()


def doc_danh_sach_de_tai_that(tep_gate_contract: Path) -> frozenset[str] | None:
    """`REAL_STUDY_DENYLIST` của repo y khoa (đã chuẩn hoá), đọc bằng ast — KHÔNG import engine. Không đọc/không hiểu được
    (vắng tệp, cú pháp lạ, danh sách rỗng) ⇒ None: người gọi phải coi là «không loại trừ được đề tài thật»."""
    try:
        cay = ast.parse(tep_gate_contract.read_text(encoding="utf-8"))
    except (OSError, ValueError, SyntaxError):
        return None
    for nut in cay.body:
        if isinstance(nut, ast.Assign):
            dich, gia_tri = nut.targets, nut.value
        elif isinstance(nut, ast.AnnAssign) and nut.value is not None:
            dich, gia_tri = [nut.target], nut.value
        else:
            continue
        if not any(isinstance(t, ast.Name) and t.id == "REAL_STUDY_DENYLIST" for t in dich):
            continue
        if (isinstance(gia_tri, ast.Call) and getattr(gia_tri.func, "id", "") == "frozenset"
                and len(gia_tri.args) == 1 and not gia_tri.keywords):
            gia_tri = gia_tri.args[0]
        try:
            ten = ast.literal_eval(gia_tri)
        except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
            return None
        if isinstance(ten, (set, frozenset, list, tuple)) and ten and all(isinstance(x, str) for x in ten):
            return frozenset(_chuan_ten_de_tai(x) for x in ten)
        return None
    return None


def xet_binh_duyet_de_tai(thu_muc: Path, danh_sach_that: frozenset[str] | None = None) -> tuple[str, str]:
    """Phán quyết cho MỘT thư mục đề tài: ("bo_qua"|"ok", "") · ("viec", dòng 🟠: chưa bình duyệt / bình duyệt đã cũ theo
    vân tay) · ("chua_rang_buoc", dòng 🟡: có bình duyệt mà không ghi vân tay gói) · ("chet", lý do không đo được ⚪).

    Đề tài thật xác định như repo y khoa (gate_contract, hai lớp): `study_kind=synthetic_test` chỉ được bỏ qua khi tên thư mục
    KHÔNG nằm trong `REAL_STUDY_DENYLIST` (`danh_sach_that`, đã chuẩn hoá). Cờ synthetic trên đề tài trong danh sách (lỗi chép
    study_meta giữa các đề tài) ⇒ vẫn đo như đề tài THẬT và báo kèm cảnh báo cờ; không đọc được danh sách ⇒ không đo được
    (⚪) — không bao giờ bỏ qua im lặng. Luật đo gói: `_xet_goi_g10`."""
    ma = thu_muc.name
    g10 = thu_muc / "G10_checkpoint.json"
    if not g10.is_file():
        return "bo_qua", ""
    try:
        meta = json.loads((thu_muc / "study_meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "chet", "study_meta.json không đọc được — không biết có phải đề tài thật"
    canh_bao = ""
    if isinstance(meta, dict) and str(meta.get("study_kind", "")).strip().casefold() == "synthetic_test":
        if danh_sach_that is None:
            return "chet", ("study_kind=synthetic_test nhưng không đọc được REAL_STUDY_DENYLIST "
                            "(medical-ebm-automation/tools/gate_contract.py) — không loại trừ được đề tài thật")
        if _chuan_ten_de_tai(ma) not in danh_sach_that:
            return "bo_qua", ""
        canh_bao = ("study_kind=synthetic_test trên đề tài nằm trong REAL_STUDY_DENYLIST — cờ đặt nhầm? "
                    "vẫn đo như đề tài THẬT")
    loai, chi_tiet = _xet_goi_g10(thu_muc, ma, g10)
    if not canh_bao:
        return loai, chi_tiet
    if loai in ("viec", "chua_rang_buoc"):
        return loai, f"{chi_tiet} · ⚠ {canh_bao}"
    return "chet", canh_bao + (f"; {chi_tiet}" if chi_tiet else "")


def _xet_goi_g10(thu_muc: Path, ma: str, g10: Path) -> tuple[str, str]:
    """Luật đo gói của một đề tài thật đã lắp G10 — CHỈ theo NỘI DUNG (vân tay sha256), không bao giờ theo giờ (16/12/2026).

    Mỗi tệp gói (`DE_CUONG_NOP_HOI_DONG_<mã>.md`, `DE_CUONG_THONG_NHAT_<mã>.md`) có băm hiện hành h. Vân tay bản bình duyệt
    đã đọc: `_van_tay_trong_ban` (+ nguồn gốc G8 qua `_dong_van_tay_g8`).
      • chưa có bản bình duyệt độc lập nào ⇒ «viec» (🟠);
      • mọi tệp có một bản bình duyệt ghi đúng h ⇒ «ok» (bình duyệt còn hiệu lực cho gói hiện hành);
      • có tệp mà bản bình duyệt gắn vân tay KHÁC h ⇒ «viec» (🟠): bình duyệt ứng với gói CŨ — dòng báo nêu băm đã đọc/hiện
        hành và gói đã đọc có phải đúng manifest G10 không;
      • còn tệp không bản nào gắn vân tay ⇒ «chua_rang_buoc» (🟡): có bản bình duyệt nhưng không biết nó ứng với gói nào.
    Vì sao bỏ suy luận theo ngày (bản 14/11 so ngày bình duyệt với `generated_at` + `G10_QUALITY_REPORT.json`): ngày không
    chứng minh được nội dung đã đọc, và `G10_QUALITY_REPORT.json` bị git bỏ qua (exports/ chỉ theo dõi tệp chọn lọc) nên
    checkpoint G10 commit từ worktree mang manifest mới trong khi báo cáo trên cây chính vẫn của lượt cũ ⇒ C1a ⚪ «không ràng
    buộc được» suốt từ 03/12/2026, dù bản bình duyệt 04/12 đã ghi đủ vân tay."""
    bam = van_tay_goi(thu_muc)
    if not bam:
        return "chet", "đã lắp G10 mà không thấy " + " / ".join(f"{t}_<mã>.md" for t in _TIEN_TO_GOI)
    try:
        ck = json.loads(g10.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        ck = None
    manifest, goi_manifest, luc_viet = _manifest_g10(ck)
    nhan_g10 = _nhan_g10(ck, luc_viet)
    ban = _ban_binh_duyet(thu_muc, ma)
    if not ban:
        return "viec", (f"Đề tài {ma}: đã lắp G10 ({nhan_g10}) mà CHƯA có bản bình duyệt độc lập nào — "
                        "bình duyệt độc lập qua Claude API (`phan_bien_doc_lap_api.py --de-cuong`, ≈1,5 USD/lượt, chi khi bác sĩ duyệt) trước khi nộp")
    doc: list[tuple[dt.date | None, str, dict[str, set[str]]]] = []
    for p in ban:
        noi_dung = p.read_text(encoding="utf-8", errors="replace")
        ngay = _ngay_ban_binh_duyet(p, ma, noi_dung)
        if p.name == f"G8_PEER_REVIEW_REPORT_{ma}.md":
            noi_dung += _dong_van_tay_g8(thu_muc, ma)
        doc.append((ngay, p.name, _van_tay_trong_ban(noi_dung, bam, manifest)))

    def _moi(x: tuple[dt.date | None, str, object]) -> tuple[dt.date, str]:
        return (x[0] or dt.date.min, x[1])

    def _ten_ban(ten_b: str, ngay: dt.date | None) -> str:
        return f"bản {ngay:%d/%m/%Y}" if ngay else ten_b

    def _ngan(ten: str) -> str:                   # DE_CUONG_NOP_HOI_DONG_<mã>.md ⇒ DE_CUONG_NOP_HOI_DONG (dòng hòm việc ngắn)
        return ten.removesuffix(f"_{ma}.md")

    cu: dict[str, tuple[str, str]] = {}          # tệp → (bản bình duyệt mới nhất có vân tay tệp đó, băm nó đã đọc)
    chua: list[str] = []
    for ten, h in sorted(bam.items()):
        if any(h in vt.get(ten, ()) for _, _, vt in doc):
            continue
        co_gan = [x for x in doc if x[2].get(ten)]
        if co_gan:
            ngay, ten_b, vt = max(co_gan, key=_moi)
            cu[ten] = (_ten_ban(ten_b, ngay), sorted(vt[ten])[0])
        else:
            chua.append(ten)
    if not cu and not chua:
        return "ok", ""
    if cu:
        mo = [f"{_ngan(ten)}: {ten_b} đã đọc {h_doc[:12]}…, nay {bam[ten][:12]}…" for ten, (ten_b, h_doc) in cu.items()]
        ung: list[str] = []
        if manifest and all(manifest.get(ten) == h_doc for ten, (_, h_doc) in cu.items()):
            ung.append(f"gói đã đọc = gói G10 {(goi_manifest or '?')[:12]}… ({nhan_g10})")
        lech_g10 = [ten for ten, h in sorted(bam.items()) if manifest.get(ten) and manifest[ten] != h]
        if lech_g10:
            ung.append(f"gói hiện hành cũng lệch manifest G10 ({', '.join(map(_ngan, lech_g10))}) — lắp/chấm lại G10 "
                       "trước khi ký")
        if chua:
            ung.append(f"chưa ràng buộc: {', '.join(map(_ngan, chua))}")
        return "viec", (f"Đề tài {ma}: bình duyệt độc lập ĐÃ CŨ — gói nộp đổi sau bản bình duyệt (so vân tay sha256: "
                        f"{'; '.join(mo)}){'; ' + '; '.join(ung) if ung else ''} — "
                        "bình duyệt độc lập qua Claude API (`phan_bien_doc_lap_api.py --de-cuong`, ≈1,5 USD/lượt, chi khi bác sĩ duyệt) đọc gói hiện hành trước khi nộp")
    ngay, ten_b, _ = max(doc, key=_moi)
    return "chua_rang_buoc", (f"Đề tài {ma}: bản bình duyệt độc lập mới nhất {_ten_ban(ten_b, ngay)} không ghi vân tay "
                              f"sha256 của {', '.join(map(_ngan, chua))} — KHÔNG ràng buộc được với gói hiện hành (không biết bình "
                              "duyệt ứng với gói nào; ngày không thay được vân tay) — bình duyệt lại qua Claude API "
                              "(`phan_bien_doc_lap_api.py --de-cuong` tự ghi vân tay; ≈1,5 USD/lượt) trước khi nộp")


def giac_quan_binh_duyet_doc_lap(exports_dir: Path,
                                 tep_gate_contract: Path | None = None) -> list[tuple[int, str, str]]:
    """BÌNH DUYỆT ĐỘC LẬP TRƯỚC MỐC NỘP/KHOÁ (14/11/2026). Bài học 29/10/2026: MỘT agent `binh-duyet` tìm 4 lỗi 🔴 + 10 🟠 trong
    gói nộp Hội đồng của C1a mà MỌI cổng máy đều cho qua; bác sĩ duyệt cố định bước «bình duyệt độc lập trước mốc nộp/khoá».

    Với mỗi đề tài THẬT trong `exports/` (có study_meta.json, không phải thư mục hệ thống; `study_kind=synthetic_test` chỉ
    được bỏ qua khi tên KHÔNG nằm trong `REAL_STUDY_DENYLIST` của `tep_gate_contract` — mặc định
    `<exports>/../tools/gate_contract.py`) đã lắp G10: chưa có bản bình duyệt nào, hoặc vân tay sha256 bản bình duyệt đã đọc
    KHÁC gói hiện hành ⇒ dòng 🛎 🟠; có bản bình duyệt mà không ghi vân tay gói ⇒ dòng 🛎 🟡 «không ràng buộc được» (máy làm
    được nhưng chưa ai chạy; tốn token nên dòng ghi rõ ước tính). Luật đo ở `xet_binh_duyet_de_tai` / `_xet_goi_g10`.
    Chỉ ĐỌC — không đụng sổ cái, con dấu hay tệp trong manifest G10. Vắng exports/ (phiên Cloud một-repo, CI) hoặc một đề
    tài không đo được ⇒ giác quan chết (⚪), KHÔNG phải «đã bình duyệt».

    Phạm vi đo (giới hạn đã khai): chỉ đo «tệp gói .md trong exports/ có đổi sau bản bình duyệt hay không». KHÔNG đo các phát
    hiện 🔴/🟠 của bản bình duyệt đã được xử lý chưa, KHÔNG canh bản sao nộp ngoài exports/ hay bản .docx."""
    _SO_GIAC_QUAN["chay"] += 1
    if not exports_dir.is_dir():
        _ghi_chet(["", "bình duyệt độc lập gói nộp"], "không có medical-ebm-automation/exports ở cây này")
        return []
    danh_sach_that = doc_danh_sach_de_tai_that(tep_gate_contract or exports_dir.parent / "tools" / "gate_contract.py")
    viec: list[tuple[int, str, str]] = []
    try:
        cac_de_tai = sorted(p for p in exports_dir.iterdir()
                            if p.is_dir() and not p.name.startswith((".", "_")) and p.name not in _THU_MUC_HE_THONG_EXPORTS
                            and (p / "study_meta.json").is_file())
    except OSError as exc:
        _ghi_chet(["", "bình duyệt độc lập gói nộp"], f"lỗi {type(exc).__name__}")
        return []
    for d in cac_de_tai:
        try:
            loai, chi_tiet = xet_binh_duyet_de_tai(d, danh_sach_that)
        except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
            _ghi_chet(["", f"bình duyệt độc lập {d.name}"], f"lỗi {type(exc).__name__}")
            continue
        if loai in ("viec", "chua_rang_buoc"):
            viec.append((1 if loai == "viec" else 2, chi_tiet,
                         # 16/12/2026 — bác sĩ: «… bình duyệt độc lập như đã xây dựng dùng API Claude …» ⇒ đường mặc
                         # định là chế độ --de-cuong (chạy khô ước chi phí; --goi-api khi bác sĩ duyệt chi), tự ghi
                         # PHAN_BIEN_DE_CUONG_NOP_<YYYYMMDD>_<mã>.md kèm vân tay sha256 tệp đã đọc. Tệp gói khác đề
                         # cương nộp (DE_CUONG_THONG_NHAT) vẫn đi đường MỘT agent binh-duyet + --van-tay-goi.
                         f"cd medical-ebm-automation && python3 tools/phan_bien_doc_lap_api.py --study {d.name} "
                         "--de-cuong  # chạy khô ước chi phí; bác sĩ duyệt chi ⇒ thêm --goi-api · tệp gói khác: "
                         f"python3 tools/tu_de_xuat_viec.py --van-tay-goi {d.name} rồi MỘT agent binh-duyet"))
        elif loai == "chet":
            _ghi_chet(["", f"bình duyệt độc lập {d.name}"], chi_tiet)
    return viec


def giac_quan_kiem_cheo_g6(exports_dir: Path, tep_cong_cu: Path | None = None,
                           tep_gate_contract: Path | None = None) -> list[tuple[int, str, str, str]]:
    """KIỂM CHÉO G6 BẰNG PHẦN MỀM THỨ HAI (14/11/2026, gói tự động hoá A–D — bác sĩ giao).

    Với mỗi đề tài THẬT trong `exports/` (cùng luật «đề tài thật» với giác quan bình duyệt: study_meta.json, không phải thư
    mục hệ thống; `study_kind=synthetic_test` chỉ bỏ qua khi tên KHÔNG nằm trong REAL_STUDY_DENYLIST) đã có kết quả Python G6:
    trạng thái đọc bằng CHÍNH hàm `trang_thai` của `medical-ebm-automation/tools/kiem_cheo_g6.py` (chỉ đọc tệp, không chạy
    SPSS/R). Chưa kiểm chéo / CŨ (kết quả Python hoặc dữ liệu khoá đổi sau lượt kiểm chéo) ⇒ 🛎 (máy chạy được — một lệnh);
    LỆCH / lỗi / từ chối ⇒ 👤 (thống kê viên đọc G6_kiem_cheo.md — máy không tự sửa số). Khớp, lệch nhỏ, «không đo được»
    (máy thiếu SPSS/R) ⇒ không thành việc. Không có công cụ / exports ⇒ giác quan chết (⚪), KHÔNG phải «đã kiểm chéo».
    Tư vấn — không mở/chặn cổng G6."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan_gq = ["", "kiểm chéo G6 (SPSS + R)"]
    if not exports_dir.is_dir():
        _ghi_chet(nhan_gq, "không có medical-ebm-automation/exports ở cây này")
        return []
    tep = tep_cong_cu or exports_dir.parent / "tools" / "kiem_cheo_g6.py"
    if not tep.is_file():
        _ghi_chet(nhan_gq, f"chưa có {tep.name} ở repo y khoa (nhánh chưa gộp?)")
        return []
    try:
        spec = _ilu_mea.spec_from_file_location("kiem_cheo_g6_mea", tep)
        kc = _ilu_mea.module_from_spec(spec)
        spec.loader.exec_module(kc)  # type: ignore[union-attr]
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(nhan_gq, f"không nạp được {tep.name}: {type(exc).__name__}")
        return []
    danh_sach_that = doc_danh_sach_de_tai_that(tep_gate_contract or exports_dir.parent / "tools" / "gate_contract.py")
    viec: list[tuple[int, str, str, str]] = []
    for d in sorted(p for p in exports_dir.iterdir()
                    if p.is_dir() and not p.name.startswith((".", "_")) and p.name not in _THU_MUC_HE_THONG_EXPORTS
                    and (p / "study_meta.json").is_file() and (p / "G6_analysis_summary.json").is_file()):
        try:
            meta = json.loads((d / "study_meta.json").read_text(encoding="utf-8"))
            if isinstance(meta, dict) and str(meta.get("study_kind", "")).strip().casefold() == "synthetic_test":
                if danh_sach_that is None or _chuan_ten_de_tai(d.name) not in danh_sach_that:
                    continue
            t = kc.trang_thai(d)
        except Exception as exc:  # noqa: BLE001
            _ghi_chet(["", f"kiểm chéo G6 {d.name}"], f"lỗi {type(exc).__name__}")
            continue
        lenh = f"python3 medical-ebm-automation/tools/kiem_cheo_g6.py chay --study {d.name}"
        if t["trang_thai"] in (kc.CHUA_CHAY, kc.CU):
            viec.append((2, "🛎", f"{d.name}: kiểm chéo G6 bằng SPSS + R — {t['nhan']} ({t.get('ly_do', '')})", lenh))
        elif t["trang_thai"] in (kc.LECH, kc.LOI, kc.TU_CHOI):
            viec.append((1, "👤", f"{d.name}: kiểm chéo G6 {t['nhan']} — thống kê viên đọc "
                         f"exports/{d.name}/G6_kiem_cheo.md (không sửa Python cho khớp phần mềm khác)", lenh))
    return viec


# Kết quả `--json` gần nhất của kiem_san_luong_giam_sat; None ⇒ đúng hằng KET_QUA_GAN_NHAT của chính công cụ đó.
SAN_LUONG_GIAM_SAT: Path | None = None


def giac_quan_chu_de_0_lien(dash_dir: Path, san_luong: Path | None = None
                            ) -> tuple[list[tuple[int, str, str, str]], list[str]]:
    """Chủ đề watchlist 0 ứng viên ≥ 2 lượt tuần LIỀN + đề xuất truy vấn chờ duyệt (03/10/2026) — (việc, dòng ⓘ).

    Đếm thô 03/10: W39 + W40 có 10/47 chủ đề 0 ứng viên mà bộ quét vẫn PASS và tiến con trỏ; đề xuất viết lại truy vấn
    soạn 02/10 nằm chờ; chốt sản lượng không nằm trong dây chuyền tuần ⇒ không ai thấy. Logic và luật «đo được» ở
    `tools/kiem_chuoi_0_ung_vien.py` (một nguồn cho CLI và bảng này): chủ đề PASS_DEGRADED/FAIL, tệp hỏng không bao
    giờ thành «0 ứng viên», lượt không đo được nằm giữa không bắc cầu. Ngoại tuyến. Vắng EBM-Dashboards/surveillance,
    < 2 lượt đọc được, watchlist/đề xuất hỏng, công cụ lỗi ⇒ giác quan chết (⚪), KHÔNG phải «không có chủ đề mù»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "chủ đề 0 ứng viên liền"]
    if not (dash_dir / "surveillance").is_dir():
        _ghi_chet(nhan, "không có EBM-Dashboards/surveillance ở cây này")
        return [], []
    try:
        sp = _ilu_mea.spec_from_file_location("_k0uv_tdxv",
                                              Path(__file__).resolve().parent / "kiem_chuoi_0_ung_vien.py")
        k0 = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(k0)
        pt = k0.phan_tich(dash_dir, san_luong)
        viec, tt = k0.viec_tu_phan_tich(pt)
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(nhan, f"lỗi {type(exc).__name__}")
        return [], []
    if not pt.get("do_duoc"):
        _ghi_chet(nhan, str(pt.get("ly_do")))
        return [], []
    for cb in pt.get("canh_bao") or []:
        _ghi_chet(nhan, cb)
    return viec, tt


def ghi_json(de_xuat: list, chet: list[str], tep: Path, so_giac_quan: int, chua_do: list[str] | None = None,
             giay_chay: float | None = None) -> None:
    """Bảng đề xuất dạng máy đọc cho hòm việc một cửa (`tools/hom_viec_mot_cua.py`) — ghi nguyên tử, ngoài git (state/).

    `chua_do` (14/11/2026): mục ⚪ «chưa đo được» của giác quan còn sống (`_CHUA_DO`) — khoá riêng, KHÔNG trộn vào `chet` (đếm
    giác quan chết). Bảng cũ không có khoá này vẫn đọc được (hòm coi như rỗng).

    `giay_chay` (08/12/2026, YC-21): số giây của cả lượt sinh bảng — phép đo «hòm việc không quá giờ» của sổ yêu cầu hoàn
    thiện (repo y khoa `config/yeu_cau_hoan_thien.json`, trần 120 giây) đọc khoá này. Không đo ⇒ không ghi khoá (vắng ≠ 0)."""
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_name(tep.name + f".tam-{os.getpid()}")
    tam.write_text(json.dumps({"sinh_luc": dt.datetime.now().isoformat(timespec="seconds"), "giac_quan": so_giac_quan,
                               **({"giay_chay": round(giay_chay, 1)} if giay_chay is not None else {}),
                               "chet": chet, "chua_do": list(chua_do or []),
                               "viec": [{"uu": u, "ai": a, "viec": v, "lenh": lenh, **(g[0] if g else {})}
                                        for u, a, v, lenh, *g in de_xuat]},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, tep)


@_co_the_chay_truoc
def loi_duyet_het_hieu_luc(goc_mea: Path) -> tuple[list, list[str]]:
    """Phần NTD-11 của ⑭ — (việc 👤 «lời duyệt hết hiệu lực», lý do không đo được) từ
    `nguyen_tac_duyet.giac_quan_loi_duyet_het_hieu_luc`. Chỉ ĐỌC và không phụ thuộc bảng việc đã dựng, nên được đặt trước ở
    luồng nền (12/12/2026, YC-21: đo trên máy thật phần này 9,6 giây — gọi `buoc_dang_mo.py` — nằm trên đường găng ở CUỐI
    lượt, sau mọi giác quan khác). Lỗi nạp/đo ném ra nguyên vẹn để `ap_nguyen_tac_duyet` ghi giác quan chết như cũ."""
    sp = _ilu_mea.spec_from_file_location("_ntd11_tdxv", REPO / "tools" / "nguyen_tac_duyet.py")
    ntd = _ilu_mea.module_from_spec(sp)
    sp.loader.exec_module(ntd)
    return ntd.giac_quan_loi_duyet_het_hieu_luc(goc_mea=goc_mea)


def ap_nguyen_tac_duyet(de_xuat: list) -> list:
    """Áp nguyên tắc duyệt NTD-00..15 trước khi ghi/in bảng — xem `tools/nguyen_tac_duyet.py`.

    Thêm việc «lời duyệt hết hiệu lực» (NTD-11), rồi `chuan_hoa` (NTD-00/01/02/03: gói 8 thành phần + bốn trụ; gói chưa
    đủ bốn trụ ⇒ dòng 🤖 «hoàn thiện gói duyệt» đi kèm dòng 👤). Công cụ vắng/lỗi ⇒ giác quan CHẾT (⚪) và
    bảng giữ nguyên (không đánh rơi việc), KHÔNG BAO GIỜ coi là «đạt nguyên tắc duyệt»."""
    _SO_GIAC_QUAN["chay"] += 1
    try:
        sp = _ilu_mea.spec_from_file_location("_ntd_tdxv", REPO / "tools" / "nguyen_tac_duyet.py")
        ntd = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(ntd)
        them, chet = loi_duyet_het_hieu_luc(_GOC_MEA)
        for x in chet:
            _ghi_chet(["", "nguyên tắc duyệt"], x)
        moi, bc = ntd.chuan_hoa(list(de_xuat) + list(them))
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(["", "nguyên tắc duyệt"], f"lỗi {type(exc).__name__}")
        return de_xuat
    n_sai = len(bc["ngoai_danh_muc"]) + len(bc["he_con_viec"])
    if n_sai:
        _THONG_TIN.append(f"Nguyên tắc duyệt: {n_sai} dòng 👤 sai vai đã chuyển 🤖 (NTD-01 ngoài danh mục "
                          f"{len(bc['ngoai_danh_muc'])} · NTD-02 phần máy chưa xong {len(bc['he_con_viec'])}) — sửa tại "
                          "nguồn giác quan sinh dòng đó (python3 tools/nguyen_tac_duyet.py kiem-hom)")
    if bc.get("chua_san_sang"):
        _THONG_TIN.append(f"Nguyên tắc duyệt NTD-00: {len(bc['chua_san_sang'])} gói 👤 chưa đủ bốn trụ (thông tin · tiêu "
                          "chí · đánh giá khách quan · tác động) — hệ hoàn thiện theo dòng 🤖 «[NTD-00 hoàn thiện gói "
                          "duyệt]» rồi mới trình")
    return moi


def them_quyet_dinh_cho(de_xuat: list, tep: Path | None = None, hom_nay: dt.date | None = None) -> list:
    """QUYẾT ĐỊNH CHỜ BÁC SĨ (26/12/2026) — câu hỏi đã đủ gói mà không cảm biến nào đo, đọc từ sổ của `tools/quyet_dinh_cho.py`.

    Đứng ĐẦU bảng (cùng ưu tiên thì câu có hạn hiện trước); dòng mời ký cổng của đề tài còn câu phải quyết trước cổng đó ⇒ ⏳ chưa
    tới lượt, không thì gộp thành một dòng do điều phối tổng trình; dòng mời trả tiền đọc lại một đề cương còn sắp đổi, dòng giục khớp đặc tả G6 với kế hoạch phân tích còn sắp đổi cũng vậy.
    Chưa có sổ ⇒ bảng giữ nguyên; sổ hỏng ⇒ giác quan CHẾT (⚪), không bao giờ là «không còn gì chờ quyết»."""
    _SO_GIAC_QUAN["chay"] += 1
    nhan = ["", "quyết định chờ bác sĩ"]
    try:
        sp = _ilu_mea.spec_from_file_location("_qdc_tdxv", REPO / "tools" / "quyet_dinh_cho.py")
        qdc = _ilu_mea.module_from_spec(sp)
        sp.loader.exec_module(qdc)
        muc, loi = qdc.doc(tep)
        if loi:
            _ghi_chet(nhan, loi)
            return qdc.gop_moi_ky(de_xuat, lambda ma: qdc.co_phieu_tham_dinh(_GOC_MEA, ma))
        gop = qdc.gop_moi_ky(qdc.hoan_dong_ky(de_xuat, muc), lambda ma: qdc.co_phieu_tham_dinh(_GOC_MEA, ma))
        return qdc.dong_hom(muc, hom_nay) + qdc.hoan_dong_chi_api(
            qdc.hoan_dong_dac_ta(gop, muc), muc, lambda ma: _capa_dang_mo(_GOC_MEA, ma))
    except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra
        _ghi_chet(nhan, f"lỗi {type(exc).__name__}")
        return de_xuat


def dong_tom_tat(n_viec: int, n_chet: int, n_chua: int) -> list[str]:
    """Dòng tóm tắt đầu bảng khi KHÔNG có việc (thuần, 14/11/2026). Có việc ⇒ [] (bảng tự liệt kê từng dòng).

    «🟢 KHÔNG CÒN VIỆC NÀO» CHỈ khi không việc, không giác quan chết (`n_chet`) VÀ không mục ⚪ chưa đo được (`n_chua`). Còn ⚪ ⇒
    «không có việc đỏ, còn N mục chưa đo được» — trước đó mục ⚪ của giác quan còn sống không được đếm nên dòng xanh vẫn in
    (chỉ số gộp đọc thành kết luận về toàn bộ, BH08/BH27)."""
    if n_viec:
        return []
    n = n_chet + n_chua
    if not n:
        return ["  🟢 KHÔNG CÒN VIỆC NÀO các bộ đếm nhìn thấy — «đủ rồi» là kết quả",
                "     hợp lệ; nghỉ cũng là một trạng thái đúng của hệ."]
    chi_tiet = " · ".join(x for x in (f"{n_chet} giác quan hỏng" if n_chet else "",
                                      f"{n_chua} mục ⚪ của giác quan còn sống" if n_chua else "") if x)
    return [f"  ⚪ Không có việc đỏ, còn {n} mục chưa đo được ({chi_tiet}) — KHÔNG THỂ nói «đủ rồi»:",
            "     im lặng của cảm biến hỏng/chưa đo KHÔNG phải bằng chứng không có việc (BH08/BH27)."]


NGOAI_GIAM_SAT_DA_RA = REPO / "state" / "ngoai-giam-sat-da-ra.json"


def doc_ngoai_giam_sat_da_ra(p: Path) -> dict:
    """Sổ RÀ các lượt điểm-khám «ngoài giám sát» (18/10/2026) — khoá = `luc` của dòng miss trong nhat-ky-tac-dong.jsonl.

    Nhật ký tác động chỉ NỐI THÊM, nên cảm biến ⑦ từng đếm MỌI dòng miss từ xưa tới nay: chạm ngưỡng 3 rồi thì không
    bao giờ gỡ được, kể cả khi máy đã rà xong. Đo 18/10: 3 miss (20/08–13/10) — VKDT leo thang sau MTX ĐÃ có thẻ hub
    nhưng bộ khớp không trúng; CGA và COPD nguy cơ tim phổi có dashboard 13–16/10 CHƯA nạp hub. Mỗi mục:
    {"cau_hoi", "ra_ngay", "ket_qua", "cho_nguoi"} — `cho_nguoi` khác rỗng ⇒ việc tiếp theo thuộc thẩm quyền bác sĩ
    (nạp hub, phiên cập nhật chứng cứ…), vẫn được đếm ở dòng 👤 tới khi được xoá. Sổ vắng/hỏng ⇒ coi như rỗng: mọi
    miss vẫn được đếm, không bao giờ im lặng như xanh. Sổ nằm ở state/ (ngoài git), chỉ chứa câu hỏi lâm sàng, không PII.
    """
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {str(k): v for k, v in d.items() if isinstance(v, dict)} if isinstance(d, dict) else {}


def dem_ngoai_giam_sat(dong: list[dict], da_ra: dict) -> tuple[int, list[str]]:
    """(số lượt miss CHƯA rà, [việc chờ bác sĩ của các lượt ĐÃ rà]).

    «khớp yếu» (có thẻ gần chủ đề, dưới ngưỡng) ≠ khoảng trống giám sát — không dồn vào ngưỡng báo động. Lượt đã có
    trong sổ rà không còn là việc 🤖; nếu sổ ghi `cho_nguoi` thì việc đó hiện thành dòng 👤 riêng.
    """
    miss = sum(1 for r in dong if r.get("miss") and r.get("loai") != "khop_yeu" and str(r.get("luc")) not in da_ra)
    cho = [str(v.get("cho_nguoi")).strip() for v in da_ra.values() if str(v.get("cho_nguoi") or "").strip()]
    return miss, cho


def chi_dashboard_hien_hanh(cac_tep: list[Path]) -> list[Path]:
    """Bỏ dashboard đã bị PHIÊN BẢN NỐI TIẾP thay (cùng lát cắt, ngày cũ hơn) — vá 14/11/2026.

    Đo 13/11/2026: `--phai-sinh-cu` báo 12 dashboard có Word/bản-đọc lỗi thời, nhưng CẢ 12 đã có bản nối tiếp mới hơn
    (vd SuyTim_NguoiCaoTuoi_20261103 đã có 20261107 và 20261113) ⇒ quy trình gói duyệt bảo «xuất lại tối đa 5 bản» là
    xuất lại bản bác sĩ không còn đọc. Luật «cùng lát cắt, ngày mới hơn ⇒ thay bản cũ» lấy từ CHÍNH
    `dat_canh_chung_cu_moi.chi_ban_moi_nhat` + `dang_ky_chu_de.tach_ten` (một nguồn sự thật, không viết luật thứ hai).
    Không nạp được công cụ đó ⇒ GIỮ ĐỦ (báo thừa an toàn hơn im lặng)."""
    try:
        spec = _ilu_mea.spec_from_file_location("_dccm_tdxv", Path(__file__).resolve().parent / "dat_canh_chung_cu_moi.py")
        mod = _ilu_mea.module_from_spec(spec)
        sys.modules["_dccm_tdxv"] = mod
        spec.loader.exec_module(mod)
        return mod.chi_ban_moi_nhat(list(cac_tep), mod._tach_ten_chu_de())
    except Exception:  # noqa: BLE001 — công cụ vắng/hỏng ⇒ không lọc
        return list(cac_tep)


def dem_dashboard_phai_sinh_loi_thoi(dash_dir: Path) -> int:
    """Số dashboard có bản Word/bản-đọc THẬT SỰ lỗi thời (xem `liet_ke_dashboard_phai_sinh_loi_thoi`)."""
    return len(liet_ke_dashboard_phai_sinh_loi_thoi(dash_dir))


def liet_ke_dashboard_phai_sinh_loi_thoi(dash_dir: Path) -> list[Path]:
    """Liệt kê dashboard có bản Word/bản-đọc THẬT SỰ lỗi thời so với nội dung.

    28/10/2026: tách từ hàm đếm để lượt lịch gói tuần lấy được TÊN tệp bằng MỘT lệnh đã khai quyền
    (`--phai-sinh-cu`) — trước đó bước «xuất lại phái sinh» phải tự `ls`/`find`, mà lệnh đó bị chặn ở lượt lịch.

    Ưu tiên so HASH khối `const DATA` (sidecar `<tên>.data-sha256` cạnh file
    `.docx`, ghi bởi `xuat_goi_cap_nhat.py` mỗi lần xuất — xem BH76). Không có
    sidecar (dashboard chưa từng qua cơ chế mới) thì lùi về heuristic MTIME cũ:
    docx thiếu hoặc cũ hơn html."""
    cu: list[Path] = []
    vd = None
    try:
        tools_dir = str(dash_dir / "tools")
        if tools_dir not in sys.path:
            sys.path.insert(0, tools_dir)
        import verify_dashboard as vd  # noqa: PLC0415
    except ImportError:
        vd = None
    for f_db in chi_dashboard_hien_hanh(sorted(dash_dir.glob("WebDashboard_*.html"))):
        if ".bak" in f_db.name:
            continue
        ma = f_db.stem.replace("WebDashboard_EBM_VanDeCuThe_", "").replace("WebDashboard_EBM_", "")
        cac_docx = [dash_dir / "derivatives" / f"{ma}_TaiLieuChiTiet.docx",
                    dash_dir / "derivatives" / f"{f_db.stem}_TaiLieuChiTiet.docx"]
        docx = next((d for d in cac_docx if d.exists()), None)
        if docx is None:
            cu.append(f_db)
            continue
        sidecar = docx.with_suffix(".data-sha256")
        if sidecar.exists() and vd is not None:
            try:
                html = f_db.read_text(encoding="utf-8", errors="replace")
                data_block = vd.extract_data_block(html)
                h_hien_tai = (hashlib.sha256(data_block.encode("utf-8")).hexdigest()
                              if data_block else None)
                h_luc_xuat = sidecar.read_text(encoding="utf-8").strip()
                if h_hien_tai is not None and h_hien_tai != h_luc_xuat:
                    cu.append(f_db)
                continue
            except OSError:
                pass  # đọc lỗi ⇒ lùi về heuristic mtime bên dưới
        if docx.stat().st_mtime < f_db.stat().st_mtime:
            cu.append(f_db)
    return cu


_BAT_DAU_MAIN = time.monotonic()   # main() đặt lại; giá trị nhập mô-đun chỉ để hàm gọi ngoài main không văng


def main() -> int:
    global _BAT_DAU_MAIN
    _BAT_DAU_MAIN = time.monotonic()
    ap = argparse.ArgumentParser(description="Bảng đề xuất việc tự sinh từ bộ đếm sống")
    ap.add_argument("--gon", action="store_true", help="chỉ in bảng, bỏ phần giải thích")
    ap.add_argument("--json", type=Path, default=None, help="ghi bảng dạng máy đọc (cho hom_viec_mot_cua.py)")
    ap.add_argument("--phai-sinh-cu", action="store_true",
                    help="chỉ in đường dẫn dashboard có bản Word/bản-đọc cũ hơn nội dung (lượt lịch gói tuần dùng)")
    ap.add_argument("--van-tay-goi", metavar="MA", default=None,
                    help="in vân tay sha256 tệp gói nộp/khoá của đề tài <MA> (dán NGUYÊN các dòng vào bản bình duyệt độc lập — cảm "
                         "biến so theo vân tay, không theo ngày)")
    a = ap.parse_args()
    if a.van_tay_goi is not None:
        ma = a.van_tay_goi
        thu_muc = _GOC_MEA / "exports" / ma
        if not re.fullmatch(r"[\w][\w.-]*", ma) or not thu_muc.is_dir():
            print(f"✗ không có đề tài '{ma}' trong medical-ebm-automation/exports/", file=sys.stderr)
            return 2
        bam = van_tay_goi(thu_muc)
        if not bam:
            print(f"✗ đề tài '{ma}' chưa có tệp gói nộp/khoá ({' / '.join(_TIEN_TO_GOI)})", file=sys.stderr)
            return 2
        print(f"# Vân tay gói đã đọc — {ma} — dán NGUYÊN các dòng «sha256 …» dưới đây vào bản bình duyệt (mỗi dòng giữ tên "
              "tệp; cảm biến so theo vân tay này, không theo ngày)")
        for ten, h in bam.items():
            print(f"sha256 {h}  {ten}")
        try:
            ck = json.loads((thu_muc / "G10_checkpoint.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            ck = None
        manifest, goi_manifest, luc_viet = _manifest_g10(ck)
        if goi_manifest:
            lech = [t for t, h in bam.items() if manifest.get(t) != h]
            print(f"# manifest G10: package_sha256 {goi_manifest} ({_nhan_g10(ck, luc_viet)})"
                  + (f" — gói hiện hành LỆCH manifest ở {', '.join(lech)}" if lech else " — gói hiện hành khớp manifest"))
        return 0
    if a.phai_sinh_cu:
        for f in liet_ke_dashboard_phai_sinh_loi_thoi(DASH):
            print(f.relative_to(REPO).as_posix() if f.is_relative_to(REPO) else f)
        return 0
    de_xuat: list[tuple[int, str, str, str]] = []  # (ưu tiên, ai, việc+số đo, lệnh)
    _dat_truoc_giac_quan_cham()   # 08/12/2026 (YC-21): giác quan chỉ đọc chậm chạy trước, song song

    # ① Sổ xác minh — độ phủ & rút bài. Sửa 16/08: đọc dòng «Chưa/hết hạn» TRỰC
    # TIẾP thay vì hiệu số tổng−hiệu-lực — hiệu số dính cả ca rút-và-thay (dương
    # tính THẬT phải giữ) và bản ghi lịch sử không còn ai trích ⇒ «còn 2 mục»
    # treo vĩnh viễn dù việc thật = 0 (họ BH32: chỉ số gộp nói sai về tập hợp).
    out = _chay([sys.executable, "tools/so_xac_minh_nguon.py", "--bao-cao"])
    m = re.search(r"Chưa/hết hạn\s*:\s*(\d+)", out)
    if m and int(m.group(1)):
        # Số đo là của TOÀN sổ; `--vong 3` chỉ quét định danh đang nằm trong dashboard — bản ghi mồ côi (cầu NC⇄LS/hub tạo
        # trần) chỉ `--quet-ledger` + `--phu-mo-coi` chạm tới. 27/09/2026: chạy đúng lệnh gợi ý cũ, 125 mục đứng yên nguyên vẹn.
        # 11/10/2026: nối bằng «;», KHÔNG «&&» — lượt quét trả mã 1 (còn thiếu) / 2 (sổ có mục cờ rút, kể cả bản đính chính
        # bác sĩ đã ký) là CHUYỆN THƯỜNG ⇒ «&&» dừng sau bước đầu, `--quet-ledger`/`--phu-mo-coi` không bao giờ chạy và 25
        # thẻ hub-only đứng «chưa/hết hạn» mãi dù máy xác minh được ngay (đo 11/10). Mỗi bước tự chỉ ghi THÀNH CÔNG.
        de_xuat.append((2, "🤖", f"Phủ sổ xác minh: {m.group(1)} mục chưa/hết hạn (đo trên TOÀN sổ)",
                        "~/.ebm-venv/bin/python tools/so_xac_minh_nguon.py --vong 3 ; "
                        "~/.ebm-venv/bin/python tools/so_xac_minh_nguon.py --quet-ledger --vong 3 ; "
                        "~/.ebm-venv/bin/python tools/so_xac_minh_nguon.py --phu-mo-coi --vong 3"))
    # Nguồn «ĐÃ BỊ RÚT» trong sổ gồm CẢ ca thông báo-là-bản-đính-chính (BH109). Tách hai nhóm để dòng «rút-bỏ-hẳn»
    # không cảnh báo sai về ca chỉ cần bác sĩ ký (T4-05: gọi nó «rút-bỏ-hẳn/không dùng» dạy người đọc bỏ qua cảnh báo).
    dem_dinh_chinh = _chay([sys.executable, "tools/mau_ky_rut_bai.py", "--dem"]).strip()
    n_dc = int(dem_dinh_chinh) if dem_dinh_chinh.isdigit() else 0            # CÒN chờ bác sĩ ký
    dem_tat_ca = _chay([sys.executable, "tools/mau_ky_rut_bai.py", "--dem-tat-ca"]).strip()
    n_dc_tong = int(dem_tat_ca) if dem_tat_ca.isdigit() else n_dc           # loại đính chính, đã ký lẫn chưa
    m_rut = re.search(r"ĐÃ BỊ RÚT\s*:\s*(\d+)", out)
    n_rut = int(m_rut.group(1)) if m_rut else 0
    if n_rut - max(n_dc, n_dc_tong) > 0:  # đã ký xong KHÔNG được biến thành «rút-bỏ-hẳn» (P2-03)
        de_xuat.append((0, "👤", "CÓ nguồn rút-bỏ-hẳn đang được trích — xử lý trước "
                        "khi dùng gói chứa nó", "python3 tools/so_xac_minh_nguon.py --bao-cao"))
    # ①-bis (BH109, 20/09/2026): nguồn bị cờ «rút bài» mà thông báo là BẢN ĐÍNH CHÍNH bị rút. Cổng vẫn
    # CHẶN; chỉ bác sĩ ký được. Máy đã dựng mẫu chờ ký — dòng này để việc đó tự hiện ra, khỏi phải
    # đọc terminal rồi tự chép khoá + tập thông báo (chép sai vân tay thì miễn trừ im lặng vô hiệu).
    if n_dc:
        de_xuat.append((0, "👤", f"{n_dc} nguồn bị cờ «rút bài» nhưng thông báo là BẢN ĐÍNH CHÍNH bị rút — "
                        "đọc thông báo + Author Correction rồi ký hoặc hạ mục (máy đã dựng mẫu chờ ký, "
                        "KHÔNG ký thay)", "python3 tools/mau_ky_rut_bai.py"))

    # ② gradeBy tồn kho — ĐÓNG 16/08 theo duyệt bác sĩ: mọi đường máy đã vét
    # (nhóm tổ chức · tra sống pubtype · toàn văn PMC-OA); 'na' là khai báo
    # TRUNG THỰC khi nguồn không phân hạng, cổng đang mức CẢNH BÁO. Chuyển
    # theo dõi thành KIỂM KÊ QUÝ (tháng đầu quý), số sẽ tự giảm khi các phiên
    # cập-nhật-chủ-đề thay nguồn cũ bằng guideline có chấm.
    # 03/10/2026 bác sĩ chọn «5b»: chấp nhận là KHOẢNG TRỐNG ĐÃ BIẾT ⇒ hạ xuống dòng ⓘ, không còn là việc
    # 👤 (cổng verify_dashboard vẫn cảnh báo từng item như cũ; chỉ hòm việc thôi nhắc).
    if dt.date.today().month in (1, 4, 7, 10):
        dong = _dong_kiem_ke_gradeby(_chay([sys.executable, "tools/kiem_phan_hang.py"]))
        if dong:
            _THONG_TIN.append(dong)

    # ③ Hai bản nói ngược
    out = _chay([sys.executable, "tools/dang_ky_chu_de.py"])
    m = re.search(r"(\d+) MỤC HAI BẢN NÓI NGƯỢC", out)
    if m and int(m.group(1)):
        de_xuat.append((0, "👤", f"{m.group(1)} cặp hai-bản-nói-ngược cùng PMID — "
                        "bác sĩ quyết bản đúng", "python3 tools/dang_ky_chu_de.py"))

    # ④ Độ tươi chứng cứ (trung vị + báo động 120 ngày — BH32: không dùng max)
    out = _chay([sys.executable, "tools/kiem_do_tuoi_chung_cu.py"])
    m = re.search(r"trung vị\s*(\d+)", out)
    if m and int(m.group(1)) > 60:
        de_xuat.append((2, "🤖", f"Trung vị tuổi gói {m.group(1)} ngày — chạy cập nhật "
                        "chủ đề lâu nhất (máy làm A2/A4/B2, rồi mở phiên /cap-nhat-chung-cu theo phiếu)",
                        "~/.ebm-venv/bin/python ops/orchestrator.py --cu-nhat 3 --online"))  # python3 hệ thống thiếu thư viện engine (26/10)

    # ⑤ Kho toàn văn + chỉ mục RAG — đo bằng CHÍNH rag_toan_van.chi_muc_lech (29/11/2026: bản cũ chỉ so giờ sửa XML với
    # vec.npy ⇒ PDF/HTML mới vào kho không bao giờ báo, và chỉ mục chỉ phủ XML PMC mà bảng vẫn im như «đủ»).
    kho = DASH / "toan_van_oa"
    if kho.is_dir():
        try:
            sp = _ilu_mea.spec_from_file_location("_rtv_tdxv", Path(__file__).resolve().parent / "rag_toan_van.py")
            rtv = _ilu_mea.module_from_spec(sp)
            sp.loader.exec_module(rtv)
            n_lech, mo_ta = rtv.chi_muc_lech(kho)
        except Exception as exc:  # noqa: BLE001 — cảm biến hỏng phải hiện ra, không im như «khớp»
            _ghi_chet(["", "chỉ mục RAG"], f"lỗi {type(exc).__name__}")
        else:
            if n_lech:
                de_xuat.append((2, "🤖", f"Chỉ mục RAG lệch kho toàn văn ({mo_ta}) — dựng lại",
                                "~/.ebm-venv/bin/python tools/rag_toan_van.py --dung-index"))

    # ⑥ Đề tài thật — việc người gần nhất (đọc readiness C1a)
    out = _chay([str(VENV_PY),
                 str(_GOC_MEA / "tools" / "study_readiness.py"),
                 "--study", "hai-long-benh-nhan-C1a-BVQY175"])
    _so_cc = so_cong_cung_chua_ky(out)
    # 05/12/2026: đo khâu MỘT lần (buoc_dang_mo ~9 s) cho cả dòng G0 lẫn dòng cổng cứng.
    _khau_c1a = khau_can_hoan_thien(_GOC_MEA, C1A) if ("CHƯA được bác sĩ chốt" in out or _so_cc) else None
    if "CHƯA được bác sĩ chốt" in out:
        # 17/10/2026: nút «Chot G0» làm trọn bốn việc (FINER · tính mới · ICTRP · PICO). 05/12/2026: dòng theo khâu đang
        # mở + chỉ nêu tệp có thật — xem viec_g0_c1a.
        _g0 = viec_g0_c1a(_khau_c1a, _GOC_MEA)
        if _g0:
            de_xuat.append(_g0)
    # 04/10/2026: study_readiness nay đếm SÁU cổng cứng theo gate_contract («chữ ký thật: 0/6») thay vì 4 viết tay.
    if _so_cc:
        # 03/12/2026: «bước tiếp» lấy từ phép đo thứ tự khâu (buoc_dang_mo), không suy từ số chữ ký — xem docstring.
        de_xuat.append(viec_cong_cung_c1a(_so_cc, _khau_c1a))

    # ⑥b BÌNH DUYỆT ĐỘC LẬP TRƯỚC MỐC NỘP/KHOÁ (14/11/2026): gói G10 đổi sau bản bình duyệt mới nhất — xem docstring.
    for uu, dong, lenh in giac_quan_binh_duyet_doc_lap(_GOC_MEA / "exports"):
        de_xuat.append((uu, "🛎", dong, lenh))

    # ⑥c KIỂM CHÉO G6 BẰNG SPSS + R (14/11/2026): chưa kiểm chéo / cũ ⇒ 🛎; lệch / lỗi ⇒ 👤 — xem docstring.
    de_xuat += giac_quan_kiem_cheo_g6(_GOC_MEA / "exports")  # đúng khuôn (ưu tiên, nhãn, mô tả, lệnh)

    # ⑦b GIÁC QUAN CI (thêm 16/08 — bài học «CI đỏ 13 tháng không ai nhìn»):
    # đọc phán quyết run mới nhất CỦA TỪNG REPO; đỏ = việc ưu tiên 0. Fail-soft
    # khi thiếu gh/mạng. Sửa cùng ngày: bản đầu chạy gh với cwd repo GỐC cho
    # workflow của repo Y KHOA ⇒ HTTP 404 đội lốt «mạng chập chờn» — dòng nhắc
    # «thấy: HTTP» dai dẳng nhiều lượt bảng thật ra là hỏi NHẦM REPO.
    # Sửa 26/09/2026: CHỈ đọc run của NHÁNH MẶC ĐỊNH (xem `_nhanh_mac_dinh`) — run xanh của nhánh
    # `claude/*` từng che nhánh mặc định đỏ sau mỗi lần merge. Dòng đề xuất in tên nhánh.
    # Sửa 29/11/2026: canh MỌI workflow có run trên nhánh mặc định (tự dò — `workflow_can_canh`), không còn MỘT tên
    # viết cứng mỗi repo; `timed_out`/`startup_failure` cũng là đỏ (`_KET_LUAN_DO`).
    de_xuat += giac_quan_ci((("y khoa", _GOC_MEA), ("gốc", REPO)), co_gh=bool(shutil.which("gh")))
    # 28/12/2026 (BH217): lượt cuối xanh mà lịch đã bị GitHub tắt hay đã lỡ kỳ — xem docstring.
    de_xuat += giac_quan_lich_github((("yk", "y khoa", _GOC_MEA), ("goc", "gốc", REPO)))

    # ⑦c GIÁC QUAN GIT (bài «40 file chưa commit mà tưởng cây sạch»): đếm file
    # bẩn + commit chưa đẩy ở cả hai repo. Chỉ ĐẾM và BÁO — không tự add của ai.
    for ten_repo, duong in (("gốc", REPO), ("y khoa", _GOC_MEA)):
        if not (duong / ".git").exists():
            continue  # máy/cây thiếu repo (CI checkout đơn-repo) — stderr của git
            # sẽ bị _chay gộp vào stdout và đếm nhầm thành "1 file chưa commit"
        st = _chay(["git", "-C", str(duong), "status", "--porcelain"], giay=20)
        n_ban = len([x for x in st.splitlines() if x.strip()])
        chi_tiet_day: dict = {}
        n_chua_day, nhanh_chua_day = dem_commit_chua_co_tren_remote(duong, chi_tiet_day)
        n_da_gop = (len(chi_tiet_day.get("trung_ban_va", [])) + len(chi_tiet_day.get("gop_squash", []))
                    + len(chi_tiet_day.get("merge_da_gop", [])))
        if n_da_gop:
            ng = chi_tiet_day.get("nhanh_da_gop", [])
            _THONG_TIN.append(
                f"Repo {ten_repo}: {n_da_gop} commit cục bộ chưa đẩy nhưng NỘI DUNG đã có trên "
                f"{chi_tiet_day['nen'].removeprefix('refs/remotes/')} (trùng bản vá/gộp squash) — không còn việc"
                + (f"; nhánh cục bộ chỉ còn bản đã gộp: {', '.join(ng[:4])}{'…' if len(ng) > 4 else ''}" if ng else ""))
        if n_chua_day is None:
            de_xuat.append((2, "🤖", f"Repo {ten_repo}: KHÔNG đo được commit chưa có trên remote (git lỗi) — kiểm tay",
                            f"git -C \"{duong.name}\" log --branches --not --remotes --oneline"))
        if n_ban or n_chua_day:
            o_nhanh = ""
            if nhanh_chua_day:
                o_nhanh = (f" (ở {len(nhanh_chua_day)} nhánh cục bộ: {', '.join(nhanh_chua_day[:4])}"
                           f"{'…' if len(nhanh_chua_day) > 4 else ''})")
            de_xuat.append((2, "🤖", f"Repo {ten_repo}: {n_ban} file chưa commit · "
                            f"{n_chua_day or 0} commit chưa có trên remote nào{o_nhanh} — soi rồi commit/push "
                            "(file/nhánh của phiên khác thì ĐỂ NGUYÊN — chỉ đẩy bản sao `rescue/<nhánh>`)",
                            f"git -C \"{duong.name}\" log --branches --not --remotes --oneline"
                            if nhanh_chua_day else f"git -C \"{duong.name}\" status -sb"))

    # ⑦d GIÁC QUAN LỊCH-NỀN (16/08 — ngay kỳ đầu của kiến trúc lịch mới đã LỠ:
    # tác vụ Claude 06:30 T7 không nổ vì máy/app không chạy, nextRunAt nhảy thẳng
    # tuần sau, không lastRunAt — không bộ đếm nào nhìn thấy). Đo ĐẦU RA THẬT
    # trong log (bài học launchd: đăng ký ≠ nổ), không đọc đăng ký lịch.
    # ĐÍNH CHÍNH 12/09/2026: lịch đã đổi sang thứ Hai 18:00 (17/08/2026) và
    # chạy qua mcp scheduled-tasks (cloud, KHÔNG cần máy/phiên local đang mở —
    # khác hẳn launchd cũ) — 4/4 lần chạy gần nhất đều PASS đúng hẹn, không hề
    # lỡ kỳ nào kể từ khi đổi. giac_quan_lich_nen() đã cập nhật theo lịch mới.
    # 13/11/2026 bác sĩ gộp bộ thu thập an toàn thuốc vào tác vụ tháng ⇒ ⑦d (ngưỡng nhịp tuần) KHÔNG được gọi. 22/12/2026 bác sĩ đưa
    # lại NHỊP TUẦN (tác vụ `goi-duyet-tuan-ebm`, thứ Hai 18:30, chạy an toàn thuốc trước rồi dựng gói): kỳ của nó do ⑦f canh theo
    # sync/lich-nen-ky-vong.json, log an toàn thuốc do hook `kiem_do_tuoi_chung_cu.py` canh (10 ngày), nội dung và nguồn hỏng do
    # giác quan ngay dưới đọc. ⑦d vẫn không gọi (trùng việc với ba nơi này); hàm giữ nguyên cho chốt BH.
    de_xuat += giac_quan_an_toan_thuoc_tuan()

    # Cảnh báo đó chạm khuyến cáo nào trong kho, đã có người đọc đối chiếu chưa (23/12/2026).
    de_xuat += giac_quan_canh_bao_thuoc_khuyen_cao()
    de_xuat += giac_quan_nhat_quan_lien_bang()
    de_xuat += giac_quan_bhyt_byt()
    de_xuat += giac_quan_o_an_toan_thuoc()                    # nhãn FDA đổi, ô an toàn còn trống (BH203)

    # ⑦f CẢM BIẾN NGƯỜI CHẾT (T2-01, 20/09/2026): mỗi KỲ lịch nền phải để lại dấu vết đầu ra ĐÚNG HẸN. ⑦d ở trên chỉ so
    # «PASS cuối» nên một lượt chạy tay chen giữa làm kỳ lỡ vô hình (đúng ca 14/09: 3/4 tác vụ bị xoá, không cảm biến nào
    # báo). Nhãn 🛎 = máy làm được (chạy bù) nhưng chưa ai chạy — luôn hiện ở hòm thư bác sĩ (T2-02).
    # 14/11/2026: `khong_do_duoc` của cảm biến (kể cả «KẾT THÚC không đọc được mã») ⇒ dòng ⚪ — xem `giac_quan_nguoi_chet_lich_nen`.
    de_xuat += giac_quan_nguoi_chet_lich_nen()

    # ⑦f-bis QUYỀN LƯỢT LỊCH (28/10/2026, BH173) — xem docstring `giac_quan_quyen_lich_nen`.
    de_xuat += giac_quan_quyen_lich_nen()

    # ⑦f-ter BỘ CANH NỀN (14/11/2026): ba bộ canh chưa cài launchd (👤, gộp một dòng) + bộ canh lịch nền tự hỏng (🛎) — CHỈ
    # ĐỌC plist và sổ lượt chạy; không đo được ⇒ ⚪, không bao giờ 🟢. Xem docstring `giac_quan_bo_canh_nen`.
    de_xuat += giac_quan_bo_canh_nen()

    # ⑦h URL MIỀN CHẶN BOT (02/10/2026): bác sĩ tự vượt kiểm tra chống bot, máy ghi bằng chứng — xem docstring.
    for uu, dong, lenh in giac_quan_url_chan_bot(DASH):
        de_xuat.append((uu, "👤", dong, lenh))

    # ⑦i TOÀN VĂN THẺ TUẦN (02/10/2026): bài không OA ⇒ làn trình duyệt có bác sĩ — xem docstring.
    for uu, dong, lenh in giac_quan_toan_van_the_tuan(_bst_mea.duong_goc("queue", REPO) or (REPO / "queue"), DASH):
        de_xuat.append((uu, "👤", dong, lenh))

    # ⑦k BẢO ĐẢM ĐỌC TOÀN VĂN (04/10/2026): mục apply chưa đọc toàn văn — sổ nợ có hạn, quá hạn cổng chặn — xem docstring.
    for uu, dong, lenh in giac_quan_no_toan_van(DASH):
        de_xuat.append((uu, "👤", dong, lenh))

    # ⑦l SKILL TÀI KHOẢN CLAUDE.AI (04/10/2026, BH163): bộ skill Cowork/claude.ai/Routine nạp cũ hơn repo — xem docstring.
    for uu, dong, lenh in giac_quan_skill_tai_khoan():
        de_xuat.append((uu, "👤", dong, lenh))

    # ⑦l2 SKILL THEO CHUẨN (26/12/2026): câu chữ trong skill trích phiên bản chuẩn đã bị thay — xem docstring.
    de_xuat += giac_quan_skill_theo_chuan()
    de_xuat += giac_quan_chuan_moi()
    de_xuat += giac_quan_may_kia()
    # ⑦l4 NĂNG LỰC AGENT (28/12/2026): tệp agent vừa sửa mà chưa thi lại, hoặc thi chưa đạt — xem docstring.
    de_xuat += giac_quan_nang_luc_agent()
    # ⑦l3 RÀO CẤM AGENT (28/12/2026): bác sĩ đã bật mà cài đặt bị ghi đè thì phải có dòng báo — xem docstring.
    de_xuat += giac_quan_rao_cam()

    # ⑦m THƯ VIỆN ENDNOTE (19/10/2026): bản sao xung đột OneDrive · tệp chỉ còn trên mây · nhóm chờ thùng rác — xem docstring.
    # ⑦m2 KHOÁ CHỐT NGUYÊN TẮC (01/12/2026): bộ đã duyệt bị sửa ⇒ 🔴; bộ dự thảo ⇒ một dòng TQ-11 — xem docstring.
    de_xuat += giac_quan_khoa_nguyen_tac()

    # ⑦m1b TRÙNG LẶP ENDNOTE (21/12/2026, QĐ-4): nhóm khác tên cùng bản ghi · PDF trùng nội dung — xem docstring.
    de_xuat += giac_quan_endnote_trung_lap()

    de_xuat += giac_quan_endnote()  # đã đúng khuôn (ưu tiên, nhãn, mô tả, lệnh) — nhãn do giác quan quyết (🛎 vào nhóm, 👤 còn lại)

    # ⑦m2 BẢN SAO OBSIDIAN (01/12/2026): vault bị rào từ chối · bản sao cũ mà lượt nền không làm mới · sổ rút bài không đọc được — xem docstring.
    de_xuat += giac_quan_obsidian()  # đúng khuôn (ưu tiên, nhãn, mô tả, lệnh)
    # ⑦m2b KHO TÓM TẮT ↔ VAULT (21/12/2026, QĐ-4): đọc trạng thái lượt đo tháng — xem docstring.
    de_xuat += giac_quan_tom_tat_vault()

    # ⑦m3 ĐỐI CHIẾU BA NƠI (02/12/2026): nguồn «Áp dụng» ↔ EndNote ↔ Obsidian ↔ đề tài — xem docstring.
    de_xuat += giac_quan_doi_chieu_ba_noi()

    # ⑦m4 VÒNG KHOẢNG TRỐNG (12/12/2026, G6·G7): lấp mà chưa đồng bộ EndNote ⇒ 🛎 · khung PICO [DỰ THẢO] ⇒ 👤 — xem docstring.
    de_xuat += giac_quan_vong_khoang_trong()

    # ⑦n TÓM TẮT CHỨNG CỨ WORD (19/10/2026): trích dẫn MỚI có PDF chờ phiên Claude tóm tắt — xem docstring.
    for uu, dong, lenh in giac_quan_tom_tat_word():
        de_xuat.append((uu, "🛎", dong, lenh))

    # ⑦o GẮN TAG ENDNOTE (07/11/2026): cặp bản ghi×tag chờ phiên Claude kéo-thả — xem docstring.
    de_xuat += giac_quan_gan_tag_endnote()

    # ⑦p PHIẾU CẬP NHẬT THÁNG THEO THƯ MỤC ENDNOTE (12/11/2026): thư mục cần bản nối tiếp chờ bác sĩ duyệt — xem docstring.
    de_xuat += giac_quan_cap_nhat_thang_thu_muc(DASH)  # đúng khuôn (ưu tiên, nhãn, mô tả, lệnh) — nhãn do giác quan quyết

    # ⑦q WORKTREE TẠM TÍCH TỤ (14/11/2026): ~/.ebm-worktrees vượt ngưỡng — nguồn phình đĩa lớn nhất — xem docstring.
    de_xuat += giac_quan_worktree_tich_tu()  # đúng khuôn (ưu tiên, nhãn 🛎, mô tả, lệnh)

    # ⑦r SỨC KHOẺ API CLAUDE (17/11/2026): lượt gọi gần nhất lỗi ⇒ luật kiểm lạc chủ đề đang không chạy — xem docstring.
    de_xuat += giac_quan_api_claude()  # đúng khuôn (ưu tiên, nhãn 👤, mô tả, lệnh)

    # ⑦r2 BỘ VÀNG KIỂM CHÉO NGỮ NGHĨA (19/11/2026): đột biến chờ duyệt + mục thật chưa nhãn — xem docstring.
    de_xuat += giac_quan_bo_vang_ngu_nghia()  # đúng khuôn (ưu tiên, nhãn 👤, mô tả, lệnh)

    # ⑦r3 SỔ MIỄN TRỪ (21/11/2026): provenanceUnknown ở bản hiện hành + marker miễn trừ trong mã theo thời gian — xem docstring.
    # dash=DASH như mọi giác quan khác: test trỏ DASH vào thư mục tạm thì sổ không đọc/ghi dữ liệu thật.
    de_xuat += giac_quan_so_mien_tru(dash=DASH)  # đúng khuôn (ưu tiên, nhãn 👤, mô tả, lệnh); ⓘ/⚪ do hàm tự nạp

    # ⑦s CAFÉ-S AGENT AN TOÀN (17/11/2026): lượt đo thật trượt critical, hoặc agent đã đổi so với vân tay lúc đo — xem docstring.
    de_xuat += giac_quan_cafes_agent_an_toan()  # đúng khuôn (ưu tiên, nhãn 👤, mô tả, lệnh)

    # ⑦t KIỂM MÁY CLAUDE API (18/11/2026): báo cáo A12/phản biện máy CŨ so với đề cương, hoặc phát hiện chưa duyệt — xem docstring.
    de_xuat += giac_quan_kiem_may_api()  # đúng khuôn (ưu tiên, nhãn 👤, mô tả, lệnh)

    # ⑦t2 CỔNG NGHIÊN CỨU ĐANG CHẶN (30/11/2026): bác sĩ «Khi cổng chặn hãy thông báo…» — xem docstring.
    de_xuat += giac_quan_cong_chan()  # đúng khuôn (ưu tiên, nhãn 👤, mô tả, lệnh)

    # ⑦t2b VỆ SINH BẰNG CHỨNG KHOÁ (21/12/2026): thư mục test sót trong exports/ · neo băm ngoài OneDrive — xem docstring.
    de_xuat += giac_quan_ve_sinh_bang_chung_khoa()  # đúng khuôn (ưu tiên, nhãn 🤖, mô tả, lệnh)

    # ⑦t3 RESEARCH GOVERNOR LƯỢT TUẦN (01/12/2026): vỡ khoá · hệ còn việc · chờ người · gói ký ba trục đạt — xem docstring.
    de_xuat += giac_quan_governor_nghien_cuu()  # đúng khuôn (ưu tiên, nhãn, mô tả, lệnh); ⚪ do hàm tự nạp

    # ⑦u API CLAUDE KHI CẦN (18/11/2026): cơ chế tự chạy chết/lỗi, hoặc kiểm lạc chủ đề tự động có mục nghi lạc — xem docstring.
    de_xuat += giac_quan_api_khi_can()  # đúng khuôn (ưu tiên, nhãn 👤, mô tả, lệnh)

    # ⑦j CHỦ ĐỀ 0 ỨNG VIÊN NHIỀU LƯỢT LIỀN (03/10/2026): «0 ứng viên ≠ không có chứng cứ mới» — xem docstring.
    _viec_0, _tt_0 = giac_quan_chu_de_0_lien(DASH, SAN_LUONG_GIAM_SAT)
    de_xuat += _viec_0
    _THONG_TIN.extend(_tt_0)

    # ⑦g NGUỒN HỎNG KÉO DÀI (01/10/2026, BH145): nguồn hỏng nhiều lượt live liền mà lượt vẫn PASS — xem docstring.
    for uu, dong, lenh in giac_quan_nguon_hong_keo_dai(_GOC_MEA / "data" / "medical_ebm.db"):
        de_xuat.append((uu, "🤖", dong, lenh))

    # ⑦g2 NGUỒN QUÁ HẠN CHƯA QUÉT (22/12/2026): nguồn active mà không ai gọi thì không lỗi nào hiện ra — xem docstring.
    de_xuat += giac_quan_nguon_qua_han()
    de_xuat += giac_quan_so_tra_cham()

    # CHẤM TRA ĐIỂM KHÁM (23/12/2026): bộ câu mẫu tụt trên sổ thật thì phải lộ ra ở đây, vì CI không có sổ — xem docstring.
    de_xuat += giac_quan_cham_tra_diem_kham()

    # ⑦e GIÁC QUAN QUYẾT ĐỊNH ĐÃ DUYỆT (16/08): dashboard sinh lại/sửa hàng loạt
    # có thể lật ngược im lặng quyết định bác sĩ 13–14/08 (đã xảy ra: 5 mục Đau
    # Đầu tái lệch do đợt 12/08). Tái phạm = 🔴 👤 — đổi decision là thẩm quyền.
    out = _chay([sys.executable, "tools/kiem_quyet_dinh_da_duyet.py"], giay=60)
    m = re.search(r"🔴 (\d+) tái phạm", out)
    if m and int(m.group(1)):
        de_xuat.append((0, "👤", f"{m.group(1)} quyết định ĐÃ DUYỆT bị lật ngược trong kho "
                        "— xem chi tiết rồi quyết áp lại hay duyệt lại",
                        "python3 tools/kiem_quyet_dinh_da_duyet.py"))

    # ⑧ Bản ĐẶT-CẠNH mới nhất (16/08): nhắc khi có mục 'apply' mang nguồn tổng
    # hợp mới hơn chưa được bác sĩ so — đọc con số từ chính header bản gần nhất.
    cac_ban = sorted((DASH / "derivatives").glob("DAT-CANH-CHUNG-CU-MOI_*.md"))
    if cac_ban:
        dau = cac_ban[-1].read_text(encoding="utf-8", errors="replace")[:600]
        m = re.search(r"(\d+) mục có tổng quan/guideline", dau)
        if m and int(m.group(1)):
            de_xuat.append((2, "👤", f"{m.group(1)} mục 'apply' có nguồn tổng hợp MỚI HƠN "
                            f"— bản đặt-cạnh sẵn ở {cac_ban[-1].name} (không phán chiều, "
                            "bác sĩ tự so)", f"mở EBM-Dashboards/derivatives/{cac_ban[-1].name}"))

    # ⑨ GIÁC QUAN PLUGIN (16/08 — kho không đứng yên: 2 plugin tự đổi bản giữa
    # một resume; danh mục/trang tra/mốc trôi theo mà không ai thấy). Đọc chốt
    # kiem_plugin_day_du: lệch mốc/đổi bản → nhắc chạy nghi thức MỘT lệnh.
    # Sửa 26/09/2026: phần sinh dòng tách thành `de_xuat_plugin()` — trên Cloud không còn mục 🤖
    # «ghi mốc» (lệnh đó ghi đè danh mục gộp hai máy đang track bằng dữ liệu chỉ-Cloud).
    r_pl = subprocess.run([sys.executable, "tools/kiem_plugin_day_du.py"],
                          capture_output=True, text=True, timeout=60, cwd=REPO,
                          encoding="utf-8", errors="replace")
    de_xuat.extend(de_xuat_plugin(r_pl.returncode, la_phien_cloud()))
    de_xuat += giac_quan_skill_chua_doc()

    # ⑩ PHÁI SINH LỖI THỜI (16/08 — đo được 45/62 bản Word/bản-đọc CŨ HƠN chính
    # dashboard sau các đợt sửa nội dung: bác sĩ đọc bản lỗi thời mà không biết).
    # Sửa 16/08 đêm: tool xuất đặt tên phái sinh theo HAI mẫu — nhóm VanDeCuThe
    # cắt tiền tố, nhóm còn lại (Uptodate/AnToanThuoc…) GIỮ nguyên cả
    # WebDashboard_EBM_ — đếm bằng một mẫu tạo 13 «tồn ảo» bị xuất lại vô ích.
    #
    # VÁ 25/08/2026 (BH76) — MTIME KHÔNG PHÂN BIỆT ĐƯỢC «SỬA NỘI DUNG» VỚI «SỬA VỎ».
    # Đo thật: Sprint 9 task 9.2 reskin THUẦN CSS/HTML cho 66/67 dashboard (đã xác
    # nhận `DATA` byte-for-byte không đổi) bump mtime của CẢ 66 bản cùng lúc ⇒
    # heuristic mtime báo "66 dashboard lỗi thời" trong khi THẬT SỰ chỉ 5 bản có
    # nội dung đổi (đối chiếu DATA-hash với bản backup trước reskin xác nhận đúng
    # 5/66, đã xuất lại). Chạy `xuat_goi_cap_nhat.py --online` cho 61 bản còn lại
    # sẽ lãng phí ~60 lượt gọi PubMed thật cho một thay đổi KHÔNG đụng khoa học.
    # Nay ưu tiên so HASH nội dung khối DATA (sidecar `<tên>.data-sha256`, ghi bởi
    # `xuat_goi_cap_nhat.py` mỗi lần xuất) — chỉ báo lỗi thời khi hash THẬT SỰ khác.
    # Dashboard chưa từng có sidecar (chưa qua cơ chế mới) lùi về heuristic mtime cũ,
    # không đổi hành vi cho dashboard chưa từng chạm. Logic tách hàm riêng
    # `dem_dashboard_phai_sinh_loi_thoi()` để BH76 kiểm được bằng đột biến trên
    # đĩa tạm, không đụng kho dashboard thật.
    n_cu = dem_dashboard_phai_sinh_loi_thoi(DASH)
    if n_cu:
        de_xuat.append((2, "🤖", f"{n_cu} dashboard có bản Word/bản-đọc CŨ HƠN nội dung "
                        "— xuất lại để bác sĩ không đọc bản lỗi thời",
                        "chạy lại tools/xuat_goi_cap_nhat.py cho từng bản (gói tuần tự làm)"))

    # ⑦ Nhật ký tác động — miss dồn cụm (trừ lượt đã rà ở sổ state/ngoai-giam-sat-da-ra.json — 18/10/2026)
    log = REPO / "state" / "nhat-ky-tac-dong.jsonl"
    da_ra = doc_ngoai_giam_sat_da_ra(NGOAI_GIAM_SAT_DA_RA)
    if log.exists():
        try:
            dong = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x]
            miss, _ = dem_ngoai_giam_sat(dong, da_ra)
            if miss >= 3:
                de_xuat.append((1, "🤖", f"{miss} lượt điểm-khám NGOÀI giám sát — rà "
                                "ứng viên mở watchlist",
                                "đọc state/cau-hoi-chua-giam-sat.jsonl trong gói tuần"))
        except (json.JSONDecodeError, OSError):
            pass
    _, cho_nguoi = dem_ngoai_giam_sat([], da_ra)
    if cho_nguoi:
        de_xuat.append((2, "👤", f"{len(cho_nguoi)} câu điểm-khám ngoài giám sát ĐÃ RÀ, chờ việc của bác sĩ — "
                        + "; ".join(cho_nguoi[:3]), "xem state/ngoai-giam-sat-da-ra.json"))

    # ⑪ BÀI TỔNG THUẬT — độ tươi + phủ hòm thư (thêm 20/08: bài là ẢNH TĨNH, không
    # ai canh thì nó cũ đi IM LẶNG — đúng họ lỗi đã vá ở dashboard).
    out = _chay([sys.executable, "tools/dang_ky_tong_thuat.py"])
    m = re.search(r"(\d+)/(\d+) bài quá (\d+) ngày", out)
    if m and int(m.group(1)):
        de_xuat.append((2, "🛎", f"{m.group(1)}/{m.group(2)} bài tổng thuật quá "
                        f"{m.group(3)} ngày — máy rà nguồn mới hơn trước khi dùng lại (kết quả đổi kết luận ⇒ trình "
                        "bác sĩ)",
                        "python3 tools/dang_ky_tong_thuat.py"))
    so_tt = REPO / "EBM-Dashboards" / "tong_thuat" / "so-tong-thuat.json"
    if so_tt.exists():
        try:
            bai = json.loads(so_tt.read_text(encoding="utf-8")).get("bai", [])
            mo_coi = [b for b in bai if not b.get("chu_de")]
            if mo_coi:
                de_xuat.append((2, "🤖", f"{len(mo_coi)} bài tổng thuật CHƯA khớp chủ đề "
                                "danh bạ — bộ dò chứng-cứ-vượt-qua không quét tới",
                                "python3 tools/tra_nguon_chuan.py --danh-sach"))
        except (json.JSONDecodeError, OSError):
            pass

    # ⑫ PR CHỜ GỘP (HV-04) + ⑬ QUYẾT ĐỊNH THẺ TUẦN (EV-10) — 03/10/2026, xem docstring.
    de_xuat += giac_quan_pr_cho_gop([("gốc", REPO), ("y khoa", _GOC_MEA)] if _GOC_MEA.exists() else [("gốc", REPO)])
    for uu, dong, lenh in giac_quan_the_tuan_chua_quyet(_bst_mea.duong_goc("queue", REPO) or (REPO / "queue")):
        de_xuat.append((uu, "👤", dong, lenh))
    for dong_lech in giac_quan_agent_lech(REPO / ".claude" / "agents", _GOC_MEA / ".claude" / "agents",
                                          doc_origin=_doc_agent_origin_y_khoa, doc_pr_mo=_doc_agent_pr_mo, doc_chieu=_doc_agent_chieu):
        uu, dong, lenh = dong_lech[:3]
        de_xuat.append((uu, dong_lech[3] if len(dong_lech) > 3 else "🤖", dong, lenh))
    # ⑬b QUYẾT ĐỊNH CHỜ BÁC SĨ (26/12/2026): câu hỏi đủ gói mà không cảm biến nào đo — xem docstring; phải đứng TRƯỚC ⑭.
    de_xuat = them_quyet_dinh_cho(de_xuat)
    # ⑭ NGUYÊN TẮC DUYỆT (01/12/2026, bác sĩ duyệt nguyên văn 15 NTD): lời duyệt hết hiệu lực quay lại hòm việc (NTD-11),
    # rồi chuẩn hoá MỌI dòng 👤 — ngoài danh mục thẩm quyền/phần máy chưa xong ⇒ 🤖 (NTD-01/02), còn lại kèm gói 8 thành
    # phần (NTD-03). Công cụ: tools/nguyen_tac_duyet.py (nguồn sự thật sync/nguyen-tac-duyet.json).
    de_xuat = ap_nguyen_tac_duyet(de_xuat)
    if a.json:
        de_xuat.sort(key=lambda x: x[0])
        ghi_json(de_xuat, list(_GIAC_QUAN_CHET), a.json, _SO_GIAC_QUAN["chay"], list(_CHUA_DO),
                 giay_chay=time.monotonic() - _BAT_DAU_MAIN)

    hom_nay = dt.date.today().isoformat()
    print("=" * 66)
    print(f"  HỆ TỰ ĐỀ XUẤT VIỆC — {hom_nay} (sinh từ bộ đếm sống, không cảm giác)")
    print("=" * 66)
    n_chay, n_chet, n_chua = _SO_GIAC_QUAN["chay"], len(_GIAC_QUAN_CHET), len(_CHUA_DO)
    print(f"  Giác quan đo được: {n_chay - n_chet}/{n_chay}"
          + (f" — {n_chet} KHÔNG đo được" if n_chet else "")
          + (f" · {n_chua} mục ⚪ chưa đo được" if n_chua else "")
          + (" (xem cuối bảng)" if n_chet or n_chua else ""))
    for _dong_tom in dong_tom_tat(len(de_xuat), n_chet, n_chua):
        print(_dong_tom)
    if de_xuat:
        de_xuat.sort(key=lambda x: x[0])
        for uu, ai, viec, lenh, *_goi in de_xuat:
            print(f"  {'🔴' if uu == 0 else '🟠' if uu == 1 else '🟡'} {ai} {viec}")
            print(f"       → {lenh}")
    for x in _GIAC_QUAN_CHET:
        print(f"  ⚪ giác quan KHÔNG đo được: {x}")
    for x in _CHUA_DO:
        print(f"  ⚪ chưa đo được: {x}")
    for x in _THONG_TIN:
        print(f"  ⓘ {x}")
    if not a.gon:
        print("-" * 66)
        print("  👤 = thẩm quyền bác sĩ, máy không tự làm · 🤖 = máy chạy được ngay")
        print("  🛎 = máy làm được nhưng CHƯA CÓ AI chạy — cần một phiên chạy hộ (luôn hiện ở hòm thư)")
        print("  Mỗi dòng đều có SỐ ĐO đứng sau. Cần bác sĩ kiểm chứng.")
    _dong_chay_truoc()   # dọn việc đặt trước không dùng tới (vd khâu C1a khi không cần)
    return 0


def _dat_truoc_giac_quan_cham() -> None:
    """Đặt trước các giác quan CHỈ ĐỌC chậm nhất (đo 08/12/2026, giây): study_readiness C1a 47 · toàn văn 23 · tóm tắt Word
    19 · cổng chặn 19 · khâu C1a 18 · gắn tag EndNote 15 · commit chưa đẩy 2 repo 16 · Governor 7 · agent lệch 7. Chạy
    tuần tự ≈ 195 giây; song song ≈ thời gian của giác quan chậm nhất. Mỗi lời đặt trước phải TRÙNG hàm + đối số với
    dòng gọi trong main (chốt `test_tu_de_xuat_viec_20261208_chay_truoc_song_song`); lệch thì main chạy lại (đúng, chậm).
    Chỉ chọn giác quan KHÔNG đọc trạng thái toàn cục nhạy thứ tự (giác quan CI dùng `_MANG_GH`, đếm lại
    `len(_GIAC_QUAN_CHET)` ⇒ giữ tuần tự). Đặt SAU main: main gọi hàm này lúc chạy, khi mô-đun đã nạp xong."""
    _chay_truoc(_chay, [str(VENV_PY), str(_GOC_MEA / "tools" / "study_readiness.py"),
                        "--study", "hai-long-benh-nhan-C1a-BVQY175"])
    _chay_truoc(khau_can_hoan_thien, _GOC_MEA, C1A)
    for duong in (REPO, _GOC_MEA):
        if (duong / ".git").exists():
            _chay_truoc(dem_commit_chua_co_tren_remote, duong, {})
    _chay_truoc(giac_quan_no_toan_van, DASH)
    _chay_truoc(giac_quan_tom_tat_word)
    _chay_truoc(giac_quan_cong_chan)
    _chay_truoc(giac_quan_ve_sinh_bang_chung_khoa)
    _chay_truoc(giac_quan_gan_tag_endnote)
    _chay_truoc(giac_quan_governor_nghien_cuu)
    _chay_truoc(giac_quan_agent_lech, REPO / ".claude" / "agents", _GOC_MEA / ".claude" / "agents",
                doc_origin=_doc_agent_origin_y_khoa, doc_pr_mo=_doc_agent_pr_mo, doc_chieu=_doc_agent_chieu)
    # 12/12/2026 (YC-21): ba giác quan chỉ đọc chạy ở NỬA SAU của main — trước đây tuần tự trên đường găng (đo: skill tài
    # khoản 4,5 · PR chờ gộp 2,1 · NTD-11 9,6 giây). Đối số TRÙNG dòng gọi (chốt khớp dòng gọi). Giác quan PR chỉ ghi ảnh
    # chụp state/pr-mo-anh-chup.json (ghi đè, không giác quan nào của lượt đọc lại) nên chạy sớm không đổi kết quả.
    _chay_truoc(giac_quan_skill_tai_khoan)
    _chay_truoc(giac_quan_pr_cho_gop, [("gốc", REPO), ("y khoa", _GOC_MEA)] if _GOC_MEA.exists() else [("gốc", REPO)])
    _chay_truoc(loi_duyet_het_hieu_luc, _GOC_MEA)
    _chay_truoc(giac_quan_skill_chua_doc)
    _chay_truoc(giac_quan_lich_github, (("yk", "y khoa", _GOC_MEA), ("goc", "gốc", REPO)))


if __name__ == "__main__":
    raise SystemExit(main())
