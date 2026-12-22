#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""khoa_ghi_endnote.py — KHOÁ «Claude đang ghi EndNote» (19/10/2026).

Sự cố 18/10/2026: Claude đang chuyển bản ghi vào thùng rác bằng giao diện thì bác sĩ cũng thao tác trên EndNote ⇒ 7 bản ghi
Unfiled bị chuyển vào thùng rác ngoài ý định của Claude. Bác sĩ 19/10/2026: «Hãy làm tất cả 6 việc giúp tôi» (việc 4: khoá ghi).

Mọi lệnh GHI vào EndNote của `nap_endnote_chu_de.EndNoteMac` (nhập, đăng vào nhóm, gắn tệp, ghi trường) gọi `cho_phep_ghi()`
trước. Hàm này:
  1. Chờ khi BÁC SĨ ĐANG DÙNG EndNote (EndNote là ứng dụng đang ở trước VÀ bàn phím/chuột vừa được dùng < NGUONG_RANH giây),
     tối đa CHO_TOI_DA giây; quá hạn ⇒ ném `BacSiDangDungEndNote` — người gọi BỎ lượt ghi và báo, không ghi chen.
  2. Giữ tệp khoá `~/.ebm-endnote-dang-ghi.json` (pid + giờ + lý do); một tiến trình Claude khác đang giữ khoá còn sống ⇒
     chờ rồi ném `DangCoTienTrinhKhacGhi`. Khoá của tiến trình đã chết hoặc quá HAN_KHOA giây ⇒ coi như bỏ. Mỗi lệnh ghi khi
     đang giữ khoá LÀM MỚI `luc_epoch` ⇒ khoá của tiến trình đang ghi dở không bị tiến trình khác coi là treo.
  3. Hiện MỘT thông báo macOS «Claude đang ghi EndNote: <lý do>» cho mỗi LẦN LẤY khoá (không lặp mỗi lệnh ghi).
  0b. (14/12/2026, ngay sau bước 0) một lượt ghi trước đã phát hiện phiên EndNote KẸT GHI và cùng phiên ấy còn chạy
     (`tools/endnote_ket_ghi.py`) ⇒ ném `EndNoteDangKetGhi`, không ghi vô ích — chữa: ⌘Q rồi mở lại EndNote. (15/12/2026)
     EndNote đang mở hộp thoại modal lỗi cơ sở dữ liệu («Database Is Read-Only» · «Database error … write access» — đọc chỉ
     đọc qua System Events) ⇒ cũng ném `EndNoteDangKetGhi`, mang `nguyen_nhan` và cách chữa đã đo: bác sĩ bấm OK, chờ
     OneDrive xanh, ⌘Q rồi mở lại. Máy không bấm nút, không đóng hộp thoại (KN-08).
  0. (03/11/2026, chạy TRƯỚC mọi bước trên) EndNote đang giữ một giao dịch ghi chưa commit quá `NGUONG_TREO_GIAY` của
     `endnote_suc_khoe` (`sdb.nal` còn header, kể cả nhật ký chưa đồng bộ — 22/12/2026) ⇒ ném `GiaoDichEndNoteTreo`, không chờ. Sự cố 02–03/11: giao dịch treo ~22 giờ,
     các phiên vẫn ghi tiếp vào đó, EndNote khởi động lại ⇒ cuộn lại hết. Ghi thêm chỉ làm phình phần có thể mất.

Hai cách giữ khoá (24/10/2026):
  • THEO TIẾN TRÌNH (mặc định — script ngắn như `nap_endnote_chu_de.py`, `xuat_goi_cap_nhat.py` bước ⑧): lấy ở lần ghi đầu,
    nhả bằng `atexit` khi tiến trình thoát.
  • THEO PHẠM VI một thao tác — `with giu_khoa_ghi(...):` — cho tiến trình SỐNG LÂU (máy chủ MCP `endnote-ebm` sống cả phiên
    Claude): khoá lấy trong khối được nhả NGAY khi ra khỏi khối, kể cả khi lỗi. Sự cố đo 24/10/2026: sau MỘT lệnh ghi của
    MCP, khoá bị giữ tới khi quá HAN_KHOA (15 phút) ⇒ bộ năm VKDT_TongHop_20261024 bị bỏ bước ⑧ (`DangCoTienTrinhKhacGhi`:
    pid máy chủ MCP). Trạng thái khoá là biến của mô-đun ⇒ phạm vi chỉ thấy lần ghi đi qua CÙNG bản mô-đun: nạp bằng
    `nap_endnote_chu_de.nap_khoa_ghi()` (một bản cho cả tiến trình), không `spec_from_file_location` riêng.
Đo hoạt động: `lsappinfo` (ứng dụng ở trước — không cần quyền Trợ năng) + `ioreg IOHIDSystem` (giây rảnh). Không đo được ⇒
coi là RẢNH (fail-open có chủ ý: khoá chỉ để không ghi chen khi bác sĩ đang thao tác, không được làm hỏng dây chuyền nền).
Dưới pytest (`PYTEST_CURRENT_TEST`) hàm công khai không đo, không ghi khoá — test gọi hàm lõi với bộ đo giả.
"""
from __future__ import annotations

import atexit
import contextlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

TEP_KHOA = Path.home() / ".ebm-endnote-dang-ghi.json"
NGUONG_RANH = 20       # bàn phím/chuột rảnh ≥ 20 giây ⇒ bác sĩ không đang thao tác
CHO_TOI_DA = 120       # chờ bác sĩ rảnh tối đa 2 phút rồi bỏ lượt ghi
HAN_KHOA = 15 * 60     # khoá quá 15 phút coi là treo
_DANG_GIU = {"pid": None, "tep": None, "thong_bao": False, "pham_vi": 0, "tu_pham_vi": False, "atexit": False}


class BacSiDangDungEndNote(RuntimeError):
    """Bác sĩ đang thao tác trên EndNote — không ghi chen."""


class DangCoTienTrinhKhacGhi(RuntimeError):
    """Một tiến trình Claude khác đang giữ khoá ghi EndNote."""


class GiaoDichEndNoteTreo(RuntimeError):
    """EndNote giữ một giao dịch ghi chưa commit quá ngưỡng — không ghi thêm vào phần có thể bị cuộn lại."""


class EndNoteDangKetGhi(GiaoDichEndNoteTreo):
    """(14/12/2026) Một lượt ghi trước đã phát hiện phiên EndNote KẸT GHI (lệnh ghi chạy không lỗi mà không lưu) và CÙNG phiên
    ấy vẫn đang chạy ⇒ bỏ lượt ghi (KN-04: chỉ ghi khi đã đo được trạng thái đích). Kế thừa `GiaoDichEndNoteTreo` nên mọi chỗ
    đang bắt lỗi «bỏ lượt ghi» vẫn bắt được. `ngan`: câu ngắn không kèm cách chữa (người gọi tự nối cách chữa của mình).
    (15/12/2026) `nguyen_nhan` (khoá `endnote_ket_ghi.NGUYEN_NHAN`) và `cach_chua` — khác None khi nguyên nhân đọc được từ hộp
    thoại EndNote đang mở: người gọi dùng `cach_chua` thay cách chữa chung «⌘Q rồi mở lại»."""

    def __init__(self, mo_ta: str, ngan: str = "", *, nguyen_nhan: str | None = None, cach_chua: str | None = None):
        super().__init__(mo_ta)
        self.ngan = ngan or mo_ta
        self.nguyen_nhan = nguyen_nhan
        self.cach_chua = cach_chua


def _ekg():
    """Mô-đun `tools/endnote_ket_ghi.py` — nạp một lần, chỉ khi cần."""
    m = sys.modules.get("_ekg_khoa_ghi")
    if m is None:
        sp = importlib.util.spec_from_file_location("_ekg_khoa_ghi", Path(__file__).resolve().parent / "endnote_ket_ghi.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        m = sys.modules.setdefault("_ekg_khoa_ghi", m)
    return m


def kiem_ket_ghi(*, danh_gia=None) -> None:
    """Ném `EndNoteDangKetGhi` khi trạng thái là `ket_ghi` (cùng phiên EndNote lúc phát hiện còn chạy). Đã khởi động lại /
    chưa từng phát hiện ⇒ cho ghi (lượt ghi ấy chính là phép xác nhận). Không đo được ⇒ cho qua kèm một dòng cảnh báo
    (fail-open như `kiem_giao_dich_treo`: lần ghi tự đọc lại nên vẫn bắt được kẹt)."""
    try:
        kq = (danh_gia or _ekg().danh_gia)()
    except Exception as e:  # noqa: BLE001 — đo hỏng không được chặn ghi, nhưng phải lộ ra
        print(f"⚠ chưa kiểm được trạng thái kẹt ghi của EndNote ({type(e).__name__}) — ghi tiếp", file=sys.stderr)
        return
    if kq.get("trang_thai") == "ket_ghi":
        nn = kq.get("nguyen_nhan")
        if (kq.get("hop_thoai") or {}).get("mo") and nn in ("thu_vien_chi_doc", "loi_csdl_ghi"):
            m = _ekg()
            nhan = getattr(m, "NGUYEN_NHAN", {}).get(nn, nn)
            noi_dung = str((kq.get("hop_thoai") or {}).get("noi_dung") or "?")[:120]
            ngan = f"EndNote đang mở hộp thoại «{noi_dung}» — {nhan}"
            cach = getattr(m, "CACH_CHUA_HOP_THOAI", None)
            if cach and nn == "loi_csdl_ghi":
                cach += getattr(m, "CACH_CHUA_LOI_CSDL_THEM", "")
            raise EndNoteDangKetGhi(kq.get("mo_ta") or ngan, ngan, nguyen_nhan=nn, cach_chua=cach)
        ngan = f"EndNote đang kẹt ghi từ {kq.get('phat_hien_luc') or '?'} (cùng phiên EndNote, chưa khởi động lại)"
        raise EndNoteDangKetGhi(kq.get("mo_ta") or ngan, ngan, nguyen_nhan=nn)
    if kq.get("trang_thai") == "khong_do_duoc":
        print(f"⚠ {kq.get('mo_ta') or 'không đo được trạng thái kẹt ghi'} — ghi tiếp (lần ghi tự đọc lại)", file=sys.stderr)


def _sk():
    """Mô-đun `tools/endnote_suc_khoe.py` (đọc header `sdb.nal`, tuổi giao dịch) — nạp một lần, chỉ khi cần."""
    m = sys.modules.get("_sk_khoa_ghi")
    if m is None:
        sp = importlib.util.spec_from_file_location("_sk_khoa_ghi", Path(__file__).resolve().parent / "endnote_suc_khoe.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        m = sys.modules.setdefault("_sk_khoa_ghi", m)
    return m


def kiem_giao_dich_treo(thu_vien: Path | None = None, *, sk=None, bay_gio: float | None = None) -> None:
    """Ném `GiaoDichEndNoteTreo` khi EndNote giữ giao dịch ghi treo. Chưa khai thư viện / không đọc được nhật ký ⇒ cho qua kèm
    một dòng cảnh báo (fail-open như phép đo hoạt động — khoá không được làm hỏng dây chuyền nền; giác quan hòm việc và
    `endnote_suc_khoe.py` vẫn báo «không đo được»)."""
    try:
        sk = sk or _sk()
        thu_vien = thu_vien or sk.thu_vien_cau_hinh()
        gd = sk.giao_dich_treo(thu_vien, bay_gio=bay_gio) if thu_vien else None
    except Exception as e:  # noqa: BLE001 — đo hỏng không được chặn ghi, nhưng phải lộ ra
        print(f"⚠ chưa kiểm được giao dịch ghi treo của EndNote ({type(e).__name__}) — ghi tiếp", file=sys.stderr)
        return
    if gd and gd.get("treo"):
        raise GiaoDichEndNoteTreo(gd["mo_ta"])


def _chay(lenh: list[str], cho: int = 5) -> str:
    try:
        return subprocess.run(lenh, capture_output=True, text=True, timeout=cho, encoding="utf-8", errors="replace").stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def ung_dung_phia_truoc() -> str | None:
    """Tên ứng dụng đang ở trước (macOS, không cần quyền Trợ năng) — None nếu không đo được."""
    if sys.platform != "darwin":
        return None
    asn = _chay(["lsappinfo", "front"]).strip()
    if not asn:
        return None
    # Đo 19/10/2026 (macOS 27): dòng đầu dạng `"Claude" ASN:0x0-0x76076: (in front)`; bản cũ ghi `"LSDisplayName"="…"`.
    out = _chay(["lsappinfo", "info", "-only", "name", asn])
    m = re.search(r'"LSDisplayName"\s*=\s*"([^"]+)"', out) or re.match(r'\s*"([^"]+)"\s+ASN:', out)
    return m.group(1) if m else None


def giay_ranh() -> float | None:
    """Số giây bàn phím/chuột chưa được dùng (macOS) — None nếu không đo được."""
    if sys.platform != "darwin":
        return None
    m = re.search(r'"HIDIdleTime"\s*=\s*(\d+)', _chay(["ioreg", "-c", "IOHIDSystem"]))
    return int(m.group(1)) / 1e9 if m else None


def bac_si_dang_dung(ung_dung: str, phia_truoc=ung_dung_phia_truoc, ranh=giay_ranh, nguong: float = NGUONG_RANH) -> bool:
    """EndNote ở trước VÀ người dùng vừa thao tác (< nguong giây). Không đo được ⇒ False (xem docstring mô-đun)."""
    ten = phia_truoc()
    if not ten or not ten.lower().startswith(ung_dung.lower().split()[0]):
        return False
    g = ranh()
    return g is not None and g < nguong


def _pid_song(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except (PermissionError, OSError):
        return True  # có tiến trình nhưng không có quyền gửi tín hiệu ⇒ coi là còn sống (thận trọng)


def doc_khoa(tep: Path | None = None) -> dict | None:
    try:
        d = json.loads((tep or TEP_KHOA).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def khoa_con_hieu_luc(d: dict | None, bay_gio: float | None = None, song=_pid_song) -> bool:
    """Khoá của một tiến trình KHÁC còn sống và chưa quá HAN_KHOA."""
    if not d or not isinstance(d.get("pid"), int) or d["pid"] == os.getpid():
        return False
    bay_gio = bay_gio if bay_gio is not None else time.time()
    if bay_gio - float(d.get("luc_epoch") or 0) > HAN_KHOA:
        return False
    return song(d["pid"])


LY_DO_GIAO_DIEN = "gắn tag EndNote qua giao diện"


def khoa_giao_dien_khac(tep: Path | None = None, song=_pid_song) -> dict | None:
    """Khoá «PHIÊN GIAO DIỆN» (07/11/2026) của một tiến trình KHÁC còn hiệu lực, hoặc None.

    Gắn tag chỉ làm được bằng kéo-thả trong cửa sổ EndNote, qua nhiều lượt công cụ của một phiên Claude. Khoá theo tiến trình
    nhả giữa các lượt ⇒ phiên khác ghi chen được trong khoảng nghỉ ≥ NGUONG_RANH: đo 07/11 một lượt nhập bản ghi giữa lúc kéo làm
    EndNote đổi vùng chọn ⇒ gắn nhầm tag. `tools/gan_tag_endnote.py --giu-khoa` giữ khoá suốt phiên với `ly_do` bắt đầu bằng
    LY_DO_GIAO_DIEN; khi khoá đó còn hiệu lực, show/highlight (`EndNoteMac.hien_ban_ghi`) của phiên khác cũng phải từ chối."""
    d = doc_khoa(tep)
    if khoa_con_hieu_luc(d, song=song) and str(d.get("ly_do") or "").startswith(LY_DO_GIAO_DIEN):
        return d
    return None


def _ghi_khoa(ly_do: str, tep: Path, luc: float) -> None:
    """Ghi NGUYÊN TỬ (tệp tạm + `os.replace`): tiến trình khác đọc giữa lúc làm mới không bao giờ thấy JSON dở dang — JSON
    hỏng bị `doc_khoa` đọc thành «không có khoá» ⇒ hai tiến trình cùng ghi."""
    tam = tep.with_name(f"{tep.name}.{os.getpid()}.tam")
    tam.write_text(json.dumps({"pid": os.getpid(), "luc_epoch": luc, "luc": datetime.fromtimestamp(luc).isoformat(timespec="seconds"),
                               "ly_do": ly_do[:200]}, ensure_ascii=False), encoding="utf-8")
    os.replace(tam, tep)


def _tha_khoa(tep: Path | None = None) -> None:
    tep = tep or TEP_KHOA
    d = doc_khoa(tep)
    if d and d.get("pid") == os.getpid():
        try:
            tep.unlink()
        except OSError:
            pass
        if Path(tep) == _TEP_KHOA_THAT:
            _phong_doi_chieu()
            _phong_anh_chup()


# ── Sự kiện «EndNote vừa được ghi» (02/12/2026) ──
# Bác sĩ 02/12/2026: «…đảm bảo tự động đồng bộ với hệ thống và với Endnote». Đo cùng ngày: đối chiếu ba nơi (hệ ↔ EndNote ↔
# Obsidian) chỉ làm mới lúc MỞ PHIÊN ⇒ nạp/gắn thẻ/gắn tệp giữa phiên không hiện ở vault tới phiên sau. Khoá ghi được NHẢ (tiến trình
# thoát, hoặc hết khối `giu_khoa_ghi` của máy chủ MCP) đúng sau khi có ≥ 1 lệnh ghi thật — chỗ duy nhất mọi đường ghi cùng đi qua.
# Ranh giới: kết nối PHỤ — nuốt mọi lỗi, không đổi kết quả/độ trễ lượt ghi (KN-09); chỉ PHÓNG `doi_chieu_ba_noi.py --phong-nen` (chỉ
# ĐỌC EndNote, có khoá riêng, tự xâu tiếp làm mới vault khi nội dung đổi); chỉ khi nhả ĐÚNG tệp khoá thật (chốt hồi quy/test trỏ khoá
# vào thư mục tạm ⇒ không phóng); dưới pytest/ngoài macOS không phóng; tắt bằng EBM_KHONG_DOI_CHIEU_SAU_GHI=1.
_TEP_KHOA_THAT = TEP_KHOA


def _phong_doi_chieu(spawner=None, bo_qua=None) -> bool:
    """Phóng `doi_chieu_ba_noi.py --phong-nen` ở NỀN, tách tiến trình. True nếu đã phóng. Không bao giờ ném."""
    try:
        if os.environ.get("EBM_KHONG_DOI_CHIEU_SAU_GHI") == "1" or (bo_qua or _bo_qua)():
            return False
        cong_cu = Path(__file__).resolve().with_name("doi_chieu_ba_noi.py")
        if not cong_cu.is_file():
            return False
        lenh = [sys.executable, str(cong_cu), "--phong-nen"]
        if spawner is not None:
            spawner(lenh)
            return True
        subprocess.Popen(lenh, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                         cwd=str(cong_cu.parents[1]), start_new_session=True)
        return True
    except Exception:  # noqa: BLE001 — kết nối phụ: không bao giờ làm hỏng lượt ghi
        return False


def _co_anh_chup() -> bool:
    """Cờ I5 `EBM_ENDNOTE_ANH_CHUP` (TẮT mặc định) — cùng luật `endnote_anh_chup.bat`: biến môi trường thắng; vắng ⇒ khoá
    `endnote_anh_chup` = true trong ~/.ebm-endnote.json. Đọc hỏng ⇒ tắt."""
    v = str(os.environ.get("EBM_ENDNOTE_ANH_CHUP") or "").strip().lower()
    if v:
        return v in {"1", "bat", "on", "true", "yes"}
    try:
        return json.loads((Path.home() / ".ebm-endnote.json").read_text(encoding="utf-8")).get("endnote_anh_chup") is True
    except (OSError, ValueError, AttributeError):
        return False


def _phong_anh_chup(spawner=None, bo_qua=None, co=None) -> bool:
    """I5 (13/12/2026): phóng `endnote_anh_chup.py --phong-nen` ở NỀN sau khi nhả khoá THẬT — ảnh chụp số đếm thư viện (chỉ ĐỌC
    EndNote, ghi `state/endnote-anh-chup.json`, không bao giờ `EBM_MASTER` — KN-01). Cờ TẮT ⇒ không phóng. Không bao giờ ném."""
    try:
        if (bo_qua or _bo_qua)() or not (co or _co_anh_chup)():
            return False
        cong_cu = Path(__file__).resolve().with_name("endnote_anh_chup.py")
        if not cong_cu.is_file():
            return False
        lenh = [sys.executable, str(cong_cu), "--phong-nen"]
        if spawner is not None:
            spawner(lenh)
            return True
        subprocess.Popen(lenh, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                         cwd=str(cong_cu.parents[1]), start_new_session=True)
        return True
    except Exception:  # noqa: BLE001 — kết nối phụ: không bao giờ làm hỏng lượt ghi
        return False


def _tha_khi_thoat() -> None:
    """`atexit` (đăng ký MỘT lần mỗi tiến trình): nhả khoá tiến trình còn giữ."""
    if _DANG_GIU["pid"] == os.getpid() and _DANG_GIU["tep"] is not None:
        _tha_khoa(_DANG_GIU["tep"])


def _thong_bao(noi_dung: str) -> None:
    if sys.platform == "darwin":
        an = noi_dung.replace("\\", "\\\\").replace('"', "'")
        _chay(["osascript", "-e", f'display notification "{an}" with title "EBM · Claude đang ghi EndNote"'])


def cho_phep_ghi_loi(ung_dung: str, ly_do: str, *, tep: Path | None = None, dang_dung=None, ngu=time.sleep,
                     dong_ho=time.monotonic, cho_toi_da: float = CHO_TOI_DA, buoc: float = 5, thong_bao=None,
                     song=_pid_song, bay_gio=time.time, kiem_giao_dich=None) -> None:
    """Lõi của `cho_phep_ghi` (bộ đo/giờ/ngủ tiêm được để test). Ném lỗi khi phải bỏ lượt ghi. `kiem_giao_dich()` chạy TRƯỚC
    mọi bước (ném `GiaoDichEndNoteTreo` khi giao dịch treo) — không chờ, không lấy khoá."""
    if kiem_giao_dich:
        kiem_giao_dich()
    tep, thong_bao = tep or TEP_KHOA, thong_bao or _thong_bao
    dang_dung = dang_dung or (lambda: bac_si_dang_dung(ung_dung))
    het = dong_ho() + cho_toi_da
    while True:
        khac = khoa_con_hieu_luc(doc_khoa(tep), song=song)
        ban = dang_dung()
        if not khac and not ban:
            break
        if dong_ho() >= het:
            if khac:
                raise DangCoTienTrinhKhacGhi(f"tiến trình {doc_khoa(tep).get('pid')} đang ghi EndNote — bỏ lượt ghi này")
            raise BacSiDangDungEndNote(f"bác sĩ đang thao tác trên {ung_dung} — bỏ lượt ghi «{ly_do}», chạy lại sau")
        ngu(buoc)
    d = doc_khoa(tep)
    dang_giu = _DANG_GIU["pid"] == os.getpid() and _DANG_GIU["tep"] == tep and bool(d) and d.get("pid") == os.getpid()
    _ghi_khoa(ly_do, tep, bay_gio())  # lấy khoá mới, hoặc LÀM MỚI luc_epoch khi đang giữ
    if not dang_giu:
        _DANG_GIU.update(pid=os.getpid(), tep=tep, thong_bao=False, tu_pham_vi=_DANG_GIU["pham_vi"] > 0)
        if not _DANG_GIU["atexit"]:
            _DANG_GIU["atexit"] = True
            atexit.register(_tha_khi_thoat)
    if not _DANG_GIU["thong_bao"]:
        _DANG_GIU["thong_bao"] = True
        thong_bao(ly_do)


@contextlib.contextmanager
def pham_vi_ghi():
    """Lõi của `giu_khoa_ghi`: mở PHẠM VI một thao tác. Khoá do `cho_phep_ghi*` lấy TRONG phạm vi được nhả ngay khi khối
    NGOÀI CÙNG kết thúc (kể cả khi lỗi); khoá tiến trình đã giữ từ trước khi vào phạm vi giữ nguyên hành vi cũ (atexit).
    Không lệnh ghi nào trong khối (vd chạy khô) ⇒ không đụng tệp khoá."""
    _DANG_GIU["pham_vi"] += 1
    try:
        yield
    finally:
        _DANG_GIU["pham_vi"] -= 1
        if _DANG_GIU["pham_vi"] == 0 and _DANG_GIU["tu_pham_vi"] and _DANG_GIU["pid"] == os.getpid():
            _tha_khoa(_DANG_GIU["tep"])
            _DANG_GIU.update(pid=None, tep=None, thong_bao=False, tu_pham_vi=False)


def _bo_qua() -> bool:
    return bool(os.environ.get("PYTEST_CURRENT_TEST")) or sys.platform != "darwin"


def cho_phep_ghi(ung_dung: str, ly_do: str, thu_vien: Path | None = None) -> None:
    """Gọi TRƯỚC mỗi lệnh ghi vào EndNote. `thu_vien` (.enl) để đo giao dịch treo — vắng ⇒ thư viện khai ở ~/.ebm-endnote.json.
    Dưới pytest không làm gì (xem docstring mô-đun)."""
    if _bo_qua():
        return
    cho_phep_ghi_loi(ung_dung, ly_do, kiem_giao_dich=lambda: (kiem_giao_dich_treo(thu_vien), kiem_ket_ghi()))


@contextlib.contextmanager
def giu_khoa_ghi(ung_dung: str | None = None, ly_do: str | None = None, thu_vien: Path | None = None):
    """Giữ khoá ghi EndNote theo PHẠM VI một thao tác, nhả ngay khi xong (xem docstring mô-đun và `pham_vi_ghi`).

    Có `ly_do` ⇒ lấy khoá ngay khi vào khối (chờ/ném như `cho_phep_ghi`). Không có ⇒ chỉ mở phạm vi: khoá lấy ở lệnh ghi
    đầu tiên trong khối — công cụ chạy khô không giữ khoá. Dưới pytest / ngoài macOS chỉ mở phạm vi (không đo, không ghi)."""
    with pham_vi_ghi():
        if ly_do:
            cho_phep_ghi(ung_dung or "EndNote", ly_do, thu_vien)
        yield


if __name__ == "__main__":
    d = doc_khoa()
    print("Khoá ghi EndNote:", json.dumps(d, ensure_ascii=False) if d else "không có")
    print("Ứng dụng phía trước:", ung_dung_phia_truoc(), "| giây rảnh:", giay_ranh())
