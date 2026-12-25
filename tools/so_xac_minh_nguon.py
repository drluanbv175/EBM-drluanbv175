#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SỔ XÁC MINH NGUỒN — tích luỹ bằng chứng đã xác minh, chịu được mạng chập chờn.

VÌ SAO CÓ (12/08/2026)
======================
Đo thật trên máy Windows: chạy `verify_dashboard.py --online` BỐN lần liên tiếp
trên CÙNG một dashboard, không sửa gì ở giữa, cho 13 → 3 → 6 → 1 lỗi cứng. Nguyên
nhân là DNS của máy chỉ trỏ một server đang chập chờn (Europe PMC và DailyMed
phân giải 0/5 lần), KHÔNG phải nguồn chứng cứ có vấn đề.

Hệ quả nghiêm trọng: **không có lần chạy nào kết luận được về độ tin cậy**, vì
cổng không nhớ gì giữa các lần — mỗi lần lại hỏi mạng từ đầu, và mạng kém thì
không bao giờ đủ trong MỘT lượt.

NGUYÊN TẮC AN TOÀN (đọc kỹ trước khi sửa)
==========================================
Sổ này KHÁC HẲN việc "chạy lại nhiều lần rồi lấy lần ít lỗi nhất làm bằng chứng"
— cách đó là tự lừa mình và `verify_dashboard.py` đã cảnh báo chống lại. Khác ở
chỗ:

  1. **Chỉ ghi THÀNH CÔNG.** Một lần xác minh thành công là bằng chứng dương tính
     về CHÍNH nguồn đó: PMID này có thật, tiêu đề này khớp. Thất bại thì KHÔNG
     ghi gì cả — "chưa xác minh được" vĩnh viễn không được biến thành "đã xác
     minh". Không có đường nào trong file này ghi một mục là hợp lệ dựa trên việc
     mạng hỏng.
  2. **Ghi từng mục, không ghi kết quả tổng của một lượt chạy.** Lấy "lần ít lỗi
     nhất" là suy ra chất lượng của TOÀN BỘ gói từ một lượt may mắn. Ở đây mỗi
     PMID/DOI/URL có bằng chứng riêng, kèm thời điểm và nguồn xác minh.
  3. **Có hạn dùng, hai mức khác nhau** — điểm an toàn quan trọng nhất:
       • sự TỒN TẠI + metadata: gần như bất biến → hạn dài (mặc định 180 ngày);
       • trạng thái RÚT BÀI: thay đổi bất cứ lúc nào, một bài đang tốt hôm nay
         có thể bị rút ngày mai → hạn NGẮN (mặc định 30 ngày).
     Trộn hai thứ này vào một hạn dùng là lỗi an toàn: sẽ có ngày sổ nói "đã xác
     minh" về một bài đã bị rút từ lâu.
  4. **Không bao giờ thay thế `--online`.** Sổ chỉ trả lời "mục này đã từng được
     xác minh lúc nào, bằng nguồn nào". Quyết định phát hành vẫn là của cổng và
     của bác sĩ.

Dùng
====
    # gom mọi nguồn trong dashboard, xác minh những mục CHƯA có hoặc đã hết hạn
    python tools/so_xac_minh_nguon.py --quet EBM-Dashboards/WebDashboard_*.html

    # chạy lại nhiều vòng cho mạng chập chờn — mỗi vòng nhặt thêm được một ít
    python tools/so_xac_minh_nguon.py --quet <file> --vong 3

    # xem độ phủ hiện tại, không gọi mạng
    python tools/so_xac_minh_nguon.py --bao-cao

Mã thoát: 0 = mọi nguồn của phạm vi đã quét đều còn hiệu lực · 1 = còn thiếu
· 2 = có nguồn ĐÃ BỊ RÚT (nghiêm trọng, phải xử lý trước khi dùng) — HOẶC sổ HỎNG (dòng «[MA] SO_HONG»;
  không ghi gì, khôi phục sổ trước; xem `SoHongLoi`) — HOẶC lượt này vừa thấy dương tính rút bài/EoC MÀ KHÔNG ghi
  được vì khoá (dòng «[MA] DUONG_TINH_CHUA_VAO_SO» kèm danh sách, cộng «[MA] SO_DANG_KHOA»; thêm 14/11/2026: dương
  tính chỉ còn trong đầu ra, chưa vào sổ — coi như nguồn đã rút, chạy lại khi khoá nhả) · 3 = KHÔNG ĐO ĐƯỢC (không
  thấy dashboard nào / chưa có sổ; dòng «[MA] KHONG_DO_DUOC») — không phải rút bài, cũng không phải sạch — HOẶC
  không ghi được vì tiến trình khác giữ KHOÁ GHI quá hạn chờ mà lượt này KHÔNG có dương tính nào chưa vào sổ (dòng
  «[MA] SO_DANG_KHOA»; không ghi gì, chạy lại sau).

Ghi đồng thời (vá 14/11/2026): mọi lần ghi đi qua `ghi_so` — cầm khoá tệp `.so-xac-minh-nguon.json.lock` (flock/msvcrt),
đọc lại sổ trên đĩa, GỘP BA CHIỀU với thay đổi của chính lượt này rồi mới ghi nguyên tử ⇒ hai lượt chạy song song không
còn xoá mất bản ghi của nhau; dương tính rút bài trên đĩa không bao giờ mất.
"""
from __future__ import annotations

import argparse
import atexit
import datetime as dt
import glob
import importlib.util
import json
import re
import sys
import urllib.parse
from pathlib import Path


def _chuyen_sang_venv() -> None:
    """Tự chạy lại bằng venv EBM khi interpreter hiện tại thiếu thư viện.

    Cùng cơ chế đã vá cho tools/kiem_nguon_that.py. Ở ĐÂY hậu quả nặng hơn: thiếu
    `python-dotenv` không làm công cụ chết mà làm bước KIỂM RÚT BÀI im lặng trả
    rỗng, nên 36 PMID trong sổ chưa từng được kiểm lần nào.

    So bằng `sys.prefix`, TUYỆT ĐỐI không dùng `Path(...).resolve()`:
    `~/.ebm-venv/bin/python` là symlink → python3.14 → chính python hệ thống, nên
    resolve() hai bên ra CÙNG một đường dẫn và rào sẽ thoát sớm mà không chuyển.
    """
    import os
    if os.environ.get("_EBM_DA_CHUYEN_VENV"):
        return
    try:
        import dotenv  # noqa: F401, PLC0415
        return
    except ImportError:
        pass
    goc = Path.home() / ".ebm-venv"
    venv = goc / "bin/python"
    if not venv.exists() or Path(sys.prefix) == goc:
        return
    os.environ["_EBM_DA_CHUYEN_VENV"] = "1"
    os.execv(str(venv), [str(venv), *sys.argv])


# CHỈ chuyển venv khi chạy TRỰC TIẾP. Nếu để ở mức module, một tool khác chỉ cần
# `import` file này là os.execv() THAY THẾ luôn tiến trình của nó — mất sạch việc
# đang làm. (Đã vấp đúng lỗi này khi tự kiểm bản vá, 12/08/2026.)
if __name__ == "__main__":
    _chuyen_sang_venv()

# Windows: stdout mặc định là cp1252 → mọi print() tiếng Việt hoặc ký hiệu (✓ ⚠ →)
# ném UnicodeEncodeError và GIẾT tiến trình, thường SAU KHI công việc đã xong. Đo thật
# ngày 12/08/2026 trên dây chuyền cập nhật chứng cứ: bản Word 82 KB đã ghi ra đĩa nhưng
# tool thoát mã 1 ở đúng dòng print cuối ⇒ caller đọc mã thoát, tưởng hỏng, bỏ luôn 2
# bước sau. Cùng lớp lỗi đã vá cho tools/vietnamize/.
# VÁ 13/08/2026 — thêm `line_buffering=True`. Khi chuyển hướng ra file/pipe (chạy nền,
# nohup, hook), Python đệm stdout theo KHỐI ⇒ tiến trình chạy 12 phút mà log vẫn 0 byte.
# Đo thật hôm nay: vòng quét sống, chỉ 5,3 giây CPU trên 12 phút (đang chờ mạng vì NCBI
# chặn) nhưng KHÔNG hiện một dòng nào ⇒ trông y hệt như treo. Với một công cụ đi mạng
# chậm, "không thấy gì" và "đã chết" phải phân biệt được, nếu không người dùng sẽ giết
# nhầm một lượt quét đang chạy đúng.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass


REPO = Path(__file__).resolve().parents[1]
DASH = REPO / "EBM-Dashboards"
SO = DASH / ".so-xac-minh-nguon.json"

# Hạn dùng — xem nguyên tắc 3 ở docstring. KHÔNG gộp hai giá trị này làm một.
HAN_TON_TAI_NGAY = 180
HAN_RUT_BAI_NGAY = 30

# Hai lý do «không có ngày xác minh dùng được» — TÁCH RIÊNG vì cách sửa khác nhau (vá 14/11/2026). Cả hai đều HẾT hiệu lực
# (fail-closed): không ngày thì không bao giờ được tính là còn hạn.
#   • VẮNG ngày (khoá không có / None / chuỗi rỗng): bản ghi TRẦN — cầu NC⇄LS (`cau_noi_nghien_cuu_lam_sang.py`) và
#     `--quet-ledger` tạo bản ghi mà CHƯA xác minh tồn tại. Máy tự sửa được: `--phu-mo-coi`.
#   • CÓ ngày mà không đọc được (chuỗi sai khuôn ISO, kiểu lạ): dữ liệu sổ hỏng/ghi tay — phải xem tay.
LY_DO_CHUA_XAC_MINH_TON_TAI = "chưa xác minh tồn tại lần nào"
LY_DO_NGAY_HONG = "không đọc được ngày xác minh"


def chuan_hoa_khoa(khoa: str) -> str:
    """Dạng CHUẨN của một khoá sổ — hàm DUY NHẤT mà mọi đường GHI lẫn ĐỌC khoá phải đi qua (vá 03/10/2026).

    DOI không phân biệt hoa/thường — tài liệu Crossref «Constructing your DOIs»: hậu tố DOI không phân biệt hoa/thường,
    `10.1006/abc` và `10.1006/ABC` là MỘT trong hệ thống (tiền tố `10.<số>` vốn không có chữ) ⇒ khoá `doi:` = phần giá
    trị viết thường. PMID là chữ số; URL giữ NGUYÊN (đường dẫn URL CÓ phân biệt hoa/thường — hạ chữ là trộn hai trang).

    Vì sao: `lenh_quet` từng ghi khoá DOI đúng như dashboard viết (giữ chữ hoa) trong khi `dinh_danh_da_rut` và
    `pham_vi_kiem_rut_bai` chỉ tra `doi:` + chữ thường, còn `--kiem-rut-lai`/`--quet-ledger` ghi chữ thường ⇒ bản ghi
    ĐÃ RÚT mang khoá viết hoa không được tầng 2 của cổng thấy (dashboard mới trích đúng DOI đó PASS như sạch), bản ghi
    còn hạn bị tầng 3 gọi là «chưa kiểm». Sổ CŨ không bị bắt di cư: đọc khớp mọi biến thể qua `cac_khoa_trong_so`.
    """
    loai, sep, gia_tri = str(khoa).partition(":")
    if sep and loai.strip().lower() == "doi":
        return "doi:" + gia_tri.strip().lower()
    return str(khoa)


def _chi_muc_khoa(muc: dict) -> dict[str, list[str]]:
    """{khoá chuẩn: [các khoá ĐANG CÓ trong sổ cùng định danh]} — khoá đã chuẩn đứng đầu, còn lại theo thứ tự chữ.

    Sổ cũ giữ khoá DOI viết hoa, có cả cặp bản ghi chỉ khác hoa/thường (sổ thật 03/10/2026: 210/837 khoá DOI có chữ
    hoa, 17 cặp trùng) ⇒ tra phải thấy TẤT CẢ để luật bất đối xứng (dương tính từ bất kỳ bản ghi nào là nhận) không bị
    một bản «ok» che mất.
    """
    chi_muc: dict[str, list[str]] = {}
    for k in muc:
        chi_muc.setdefault(chuan_hoa_khoa(k), []).append(k)
    for chuan, ds in chi_muc.items():
        ds.sort(key=lambda k, c=chuan: (k != c, k))
    return chi_muc


def cac_khoa_trong_so(muc: dict, khoa: str, chi_muc: dict[str, list[str]] | None = None) -> list[str]:
    """Mọi khoá ĐANG CÓ trong `muc` trỏ CÙNG định danh với `khoa`; rỗng = VẮNG SỔ (chưa kiểm), không bao giờ là «sạch».

    Truyền `chi_muc` (từ `_chi_muc_khoa`) khi tra nhiều định danh trên cùng một sổ; vắng thì quét sổ một lượt.
    """
    chuan = chuan_hoa_khoa(khoa)
    if chi_muc is not None:
        return list(chi_muc.get(chuan, []))
    if not chuan.startswith("doi:"):
        return [chuan] if chuan in muc else []
    return sorted((k for k in muc if chuan_hoa_khoa(k) == chuan), key=lambda k: (k != chuan, k))


def _nguon_chuan(nguon: dict[str, set[str]]) -> dict[str, set[str]]:
    """Gộp các khoá nguồn chỉ khác hoa/thường về khoá chuẩn (hợp tập dashboard) — chịu được cả caller đưa khoá thô."""
    ra: dict[str, set[str]] = {}
    for k, tep in nguon.items():
        ra.setdefault(chuan_hoa_khoa(k), set()).update(tep or ())
    return ra


def _nap_verify_dashboard():
    """Nạp verify_dashboard.py để dùng lại đúng bộ xác minh của cổng.

    Cố ý KHÔNG viết lại logic gọi PubMed/Crossref: hai bản sẽ trôi khỏi nhau và
    sổ sẽ nói khác cổng — đúng lớp lỗi 'ba bản tool lệch nhau' đã gặp.
    """
    p = DASH / "tools" / "verify_dashboard.py"
    spec = importlib.util.spec_from_file_location("vd_for_so", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SoHongLoi(RuntimeError):
    """Tệp sổ CÓ trên đĩa nhưng không đọc được thành sổ hợp lệ — KHÁC hẳn «chưa có sổ».

    Thêm 26/09/2026 (phát hiện #3). Bản cũ gộp hai trạng thái: sổ hỏng JSON (OneDrive cắt cụt/ghi xung đột,
    hoặc Ctrl-C giữa lúc ghi không nguyên tử) bị đọc thành sổ RỖNG ⇒ mọi dương tính rút bài biến mất khỏi
    cổng (PASS mã 0 với DOI đã rút), và lượt `--quet`/`--vong` kế tiếp GHI ĐÈ sổ rỗng lên tệp hỏng — mất
    vĩnh viễn (EBM-Dashboards nằm ngoài git). Nay: sổ hỏng là LỖI, không ai được ghi đè; khôi phục chỉ qua
    cờ tường minh `--cuu-so-hong`."""


_HUONG_DAN_CUU_SO = (
    "Khôi phục TRƯỚC khi phát hành: (1) nếu là tệp giữ chỗ 0 byte của OneDrive (Files On-Demand) thì đợi "
    "OneDrive xanh rồi chạy lại; (2) lấy bản trước qua lịch sử phiên bản OneDrive hoặc chép từ máy kia; "
    "(3) chỉ khi không còn bản nào: `python tools/so_xac_minh_nguon.py --cuu-so-hong` (giữ nguyên bản hỏng, "
    "cứu các dương tính rút bài bằng regex). KHÔNG xoá tệp hỏng.")


class SoDangKhoaLoi(RuntimeError):
    """Hết hạn chờ KHOÁ GHI sổ — một tiến trình khác đang giữ khoá quá `HAN_CHO_KHOA_GIAY` giây (thêm 14/11/2026).

    Lượt này KHÔNG ghi gì (không bao giờ ghi khi chưa cầm khoá — ghi lúc đó là đúng lỗ «người ghi sau đè mất bản ghi
    của người ghi trước» mà khoá sinh ra để chặn). CLI in «[MA] SO_DANG_KHOA» và thoát mã 3 (không đo/không ghi được —
    không phải rút bài, cũng không phải sạch). Khoá là khoá HỆ ĐIỀU HÀNH (flock/msvcrt): tiến trình giữ khoá chết thì
    khoá tự nhả, nên KHÔNG BAO GIỜ xoá tệp khoá bằng tay.

    `duong_tinh_chua_vao_so` (thêm 14/11/2026, thẩm định #355): `ghi_so` gắn danh sách (khoá, nhãn) các dương tính rút
    bài/EoC đang có trong sổ BỘ NHỚ mà sổ trên đĩa chưa mang. Trước đó một lượt vừa thấy «🔴 ĐÃ BỊ RÚT» rồi hết hạn chờ
    khoá chỉ ra mã 3 + ⚪ «khoá bận» ⇒ dương tính mới mất im lặng. Nay `in_loi_khoa` in danh sách + «[MA]
    DUONG_TINH_CHUA_VAO_SO» và trả mã 2."""

    duong_tinh_chua_vao_so: tuple = ()


# Hạn chờ khoá ghi (giây). Một lần ghi giữ khoá rất ngắn (đọc sổ trên đĩa + gộp + ghi nguyên tử, cỡ dưới 1 giây với sổ
# ~4 MB); chờ quá hạn này nghĩa là tiến trình kia treo giữa lúc ghi — báo ra thay vì chờ vô hạn.
HAN_CHO_KHOA_GIAY = 60.0


class _SoDaDoc(dict):
    """Sổ do `doc_so()` trả về, kèm ẢNH GỐC = đúng các byte trên đĩa lúc đọc (b"" khi tệp vắng).

    `ghi_so` dùng ảnh gốc để GỘP BA CHIỀU với sổ trên đĩa lúc ghi (vá 14/11/2026): chỉ những gì CHÍNH tiến trình này đổi
    so với lúc đọc mới đè lên đĩa; mọi thứ tiến trình khác đã ghi trong lúc ta chạy mạng được giữ nguyên. Là `dict`
    thật (json, so sánh, `.get` dùng như cũ)."""

    __slots__ = ("_anh_goc",)


def _phan_tich_so(tho: bytes) -> dict:
    """Byte → sổ hợp lệ, hoặc ném `SoHongLoi` (dùng chung cho đọc thường và cho lần đọc lại dưới khoá lúc ghi)."""
    if not tho.strip():
        raise SoHongLoi(f"Sổ xác minh nguồn HỎNG — {SO} RỖNG ({len(tho)} byte). {_HUONG_DAN_CUU_SO}")
    try:
        so = json.loads(tho.decode("utf-8"))
    except UnicodeDecodeError as e:
        raise SoHongLoi(f"Sổ xác minh nguồn HỎNG — {SO} không phải UTF-8 ({e}). {_HUONG_DAN_CUU_SO}") from e
    except json.JSONDecodeError as e:
        raise SoHongLoi(f"Sổ xác minh nguồn HỎNG — {SO} không phải JSON hợp lệ ({e}). {_HUONG_DAN_CUU_SO}") from e
    if not isinstance(so, dict) or not isinstance(so.get("muc"), dict):
        raise SoHongLoi(f"Sổ xác minh nguồn HỎNG — {SO} sai cấu trúc (cần đối tượng có khoá 'muc' là đối "
                        f"tượng). {_HUONG_DAN_CUU_SO}")
    return so


def doc_so() -> dict:
    """Đọc sổ. Tệp VẮNG ⇒ sổ rỗng (chưa từng quét). Tệp CÓ mà hỏng ⇒ ném `SoHongLoi`, KHÔNG bao giờ trả rỗng.

    Đọc KHÔNG cần khoá: mọi lần ghi đều thay tệp NGUYÊN TỬ (os.replace) nên người đọc luôn thấy một bản trọn vẹn."""
    if not SO.exists():
        so = _SoDaDoc({"phien_ban": 1, "muc": {}})
        so._anh_goc = b""
        return so
    try:
        tho = SO.read_bytes()
    except OSError as e:
        raise SoHongLoi(f"Sổ xác minh nguồn HỎNG — không đọc được {SO} ({e}). {_HUONG_DAN_CUU_SO}") from e
    so = _SoDaDoc(_phan_tich_so(tho))
    so._anh_goc = tho
    return so


def _duong_khoa() -> Path:
    """Tệp khoá CẠNH sổ (cùng thư mục ⇒ mọi tiến trình trỏ cùng sổ dùng cùng khoá; test đổi `SO` là đổi luôn khoá)."""
    return SO.with_name(SO.name + ".lock")


def _thu_khoa(fh) -> bool:
    """Thử cầm khoá ĐỘC QUYỀN không chặn. True = đã cầm; False = tiến trình khác đang giữ. Lỗi khác ⇒ ném ra.

    Chạy được CẢ Mac lẫn Windows (CLAUDE.md §0.9): POSIX dùng `fcntl.flock`, Windows dùng `msvcrt.locking` trên byte
    đầu tệp. Cả hai là khoá của HỆ ĐIỀU HÀNH — tự nhả khi tiến trình chết, không bao giờ để lại khoá «mồ côi»."""
    import errno
    if sys.platform == "win32":
        import msvcrt  # noqa: PLC0415
        try:
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except OSError as e:
            if e.errno in (errno.EACCES, errno.EDEADLK, getattr(errno, "EDEADLOCK", errno.EDEADLK)):
                return False
            raise
    import fcntl  # noqa: PLC0415
    try:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError as e:
        if e.errno in (errno.EWOULDBLOCK, errno.EAGAIN, errno.EACCES):
            return False
        raise


def _nha_khoa(fh) -> None:
    if sys.platform == "win32":
        import msvcrt  # noqa: PLC0415
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl  # noqa: PLC0415
        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


class _KhoaSo:
    """`with _KhoaSo():` — cầm khoá ghi sổ, chờ tối đa `HAN_CHO_KHOA_GIAY`; quá hạn ⇒ `SoDangKhoaLoi` (không ghi gì)."""

    def __init__(self, han_cho: float | None = None):
        self.han_cho = HAN_CHO_KHOA_GIAY if han_cho is None else han_cho
        self._fh = None

    def __enter__(self):
        import time
        duong = _duong_khoa()
        bat_dau = time.monotonic()
        nghi = 0.02
        while True:
            fh = None
            try:
                # "a+b": tạo nếu chưa có, KHÔNG cắt tệp; tệp khoá rỗng, chỉ dùng làm điểm neo khoá.
                fh = open(duong, "a+b")  # noqa: SIM115
                if _thu_khoa(fh):
                    self._fh = fh
                    return self
            except PermissionError:
                pass  # Windows: OneDrive/trình quét có thể giữ tệp chốc lát — coi như đang bận, thử lại
            if fh is not None:
                fh.close()
            if time.monotonic() - bat_dau >= self.han_cho:
                raise SoDangKhoaLoi(
                    f"Sổ xác minh nguồn đang bị tiến trình khác giữ khoá ghi quá {self.han_cho:g} giây ({duong}) — lượt "
                    "này KHÔNG ghi gì vào sổ (bằng chứng vừa thu của lượt này CHƯA vào sổ). Đợi lượt kia xong rồi chạy "
                    "lại. KHÔNG xoá tệp khoá: khoá của hệ điều hành tự nhả khi tiến trình giữ nó thoát.")
            time.sleep(nghi)
            nghi = min(nghi * 2, 0.5)

    def __exit__(self, *exc):
        fh, self._fh = self._fh, None
        if fh is not None:
            try:
                _nha_khoa(fh)
            finally:
                fh.close()
        return False


_VANG = object()

# Nhóm trường của MỘT phán quyết rút bài — đi cùng nhau, không trộn trường của hai lượt kiểm khác nhau.
_TRUONG_PHAN_QUYET_RUT = ("da_rut", "rut_va_thay", "ghi_chu_rut", "kiem_rut_luc", "thong_bao_rut_doi", "thong_bao_rut",
                          "thong_bao_ids", "sua_loi_bi_rut")


def _hang_nghiem_trong(bg: dict) -> int:
    """Mức nghiêm trọng của phán quyết rút bài trong MỘT bản ghi — số lớn hơn = nghiêm trọng hơn (thêm 14/11/2026).

    4 rút bỏ hẳn · 3 đã rút nhưng thông báo rút là BẢN ĐÍNH CHÍNH bị rút (cổng vẫn chặn tới khi bác sĩ ký) · 2 rút & đăng
    lại bản sửa (trích dẫn vẫn dùng được) · 1 chỉ có Expression of Concern · 0 không dương tính. Vắng `rut_va_thay` ⇒ coi là
    rút bỏ hẳn (cùng cách `bao_cao` xếp «ĐÃ BỊ RÚT»)."""
    if bg.get("da_rut"):
        if bg.get("rut_va_thay"):
            return 2
        return 3 if bg.get("sua_loi_bi_rut") else 4
    return 1 if _la_eoc(bg) else 0


def _moc_kiem_rut(bg: dict):
    """`kiem_rut_luc` dạng datetime; vắng / không phải chuỗi / sai khuôn ISO ⇒ None (KHÔNG đoán)."""
    giatri = bg.get("kiem_rut_luc")
    if not isinstance(giatri, str) or not giatri:
        return None
    try:
        return dt.datetime.fromisoformat(giatri)
    except ValueError:
        return None


def _ben_thang_khi_ca_hai_duong_tinh(cua_toi: dict, tren_dia: dict) -> str:
    """Cả ta lẫn đĩa cùng DƯƠNG TÍNH mà phán quyết khác nhau ⇒ bên nào giữ NHÓM phán quyết: "toi" hoặc "dia".

    Vá 14/11/2026 (thẩm định #355): docstring cũ nói «phán quyết của ta (mới hơn) thắng» nhưng mã không so mốc nào ⇒ một
    «rút & thay» (`rut_va_thay=True`) CŨ của ta đè được «rút bỏ hẳn» MỚI trên đĩa (hạ mã 2 xuống mã 1). Luật nay:
      a. Một bên «đã rút», bên kia chỉ EoC ⇒ bên «đã rút» thắng BẤT KỂ mốc (bất đối xứng: tín hiệu rút từ bất kỳ nguồn nào
         là nhận; một lần kiểm sau chỉ thấy EoC không gỡ được «đã rút»).
      b. Còn lại so `kiem_rut_luc`: bên MỚI HƠN thắng (lần kiểm sau có thể tinh chỉnh đúng — vd phát hiện bản sửa đăng lại).
      c. Không xác định được bên mới hơn (vắng/hỏng/bằng nhau/không so được) ⇒ giữ bên NGHIÊM TRỌNG hơn
         (`_hang_nghiem_trong`) — không bao giờ hạ mức khi không biết; hai bên bằng mức ⇒ giữ của ta như trước."""
    rut_toi, rut_dia = bool(cua_toi.get("da_rut")), bool(tren_dia.get("da_rut"))
    if rut_toi != rut_dia:
        return "toi" if rut_toi else "dia"
    moc_toi, moc_dia = _moc_kiem_rut(cua_toi), _moc_kiem_rut(tren_dia)
    if moc_toi is not None and moc_dia is not None:
        try:
            if moc_toi > moc_dia:
                return "toi"
            if moc_dia > moc_toi:
                return "dia"
        except TypeError:
            pass  # một bên có múi giờ, bên kia không ⇒ không so được ⇒ luật c
    return "dia" if _hang_nghiem_trong(tren_dia) > _hang_nghiem_trong(cua_toi) else "toi"


def _gop_ban_ghi(goc, cua_toi: dict, tren_dia: dict) -> dict:
    """Gộp MỘT bản ghi khi CẢ tiến trình này lẫn tiến trình khác cùng đổi nó kể từ lúc đọc.

    Luật (theo thứ tự):
      1. Nền là bản trên đĩa; trường nào CHÍNH tiến trình này đổi (so với ảnh gốc) thì lấy giá trị của nó.
      2. `cac_dashboard` gộp TẬP ba chiều: giữ liên kết tiến trình khác thêm, áp liên kết ta thêm/gỡ.
      3. BẤT ĐỐI XỨNG — dương tính trên đĩa KHÔNG BAO GIỜ mất: đĩa dương tính (`da_rut`/EoC) mà bản của ta không ⇒ chép
         NGUYÊN nhóm phán quyết rút bài của đĩa (một «ok» cũ của ta không được đè một «đã rút» mới của người kia); lưới
         cuối: kết quả vẫn thiếu `da_rut` của đĩa ⇒ chép lại; đĩa mang EoC mà kết quả không ⇒ giữ cờ `quan_ngai` (cờ EoC
         dính, như `lenh_quet` đã giữ).
      4. Cả hai cùng dương tính mà nhóm phán quyết khác nhau ⇒ chép NGUYÊN nhóm của bên thắng theo
         `_ben_thang_khi_ca_hai_duong_tinh` («đã rút» thắng EoC; rồi `kiem_rut_luc` mới hơn; không biết bên nào mới hơn ⇒
         bên nghiêm trọng hơn) — sửa 14/11/2026, trước đó «của ta thắng» mà không so mốc."""
    goc = goc if isinstance(goc, dict) else {}
    ra = dict(tren_dia)
    for truong in set(cua_toi) | set(goc):
        if truong == "cac_dashboard":
            continue
        gia_tri = cua_toi.get(truong, _VANG)
        if gia_tri != goc.get(truong, _VANG):
            if gia_tri is _VANG:
                ra.pop(truong, None)
            else:
                ra[truong] = gia_tri
    if any("cac_dashboard" in x for x in (goc, cua_toi, tren_dia)):
        tap_goc = set(goc.get("cac_dashboard") or [])
        tap_toi = set(cua_toi.get("cac_dashboard") or [])
        tap_dia = set(tren_dia.get("cac_dashboard") or [])
        ra["cac_dashboard"] = sorted((tap_dia | (tap_toi - tap_goc)) - (tap_goc - tap_toi))
    def _chep_phan_quyet(nguon: dict, cac_truong) -> None:
        for truong in cac_truong:
            if truong in nguon:
                ra[truong] = nguon[truong]
            else:
                ra.pop(truong, None)

    duong_dia, duong_toi = _la_duong_tinh(tren_dia), _la_duong_tinh(cua_toi)
    if duong_dia and not duong_toi:
        # Phán quyết DƯƠNG TÍNH trên đĩa thắng phán quyết không dương tính của ta — chép NGUYÊN nhóm (kể cả ngày kiểm),
        # không trộn «ghi_chu_rut=retracted» của người kia với «kiem_rut_luc» của lần kiểm «ok» của ta.
        _chep_phan_quyet(tren_dia, _TRUONG_PHAN_QUYET_RUT + ("quan_ngai", "quan_ngai_qua"))
    elif duong_dia and duong_toi and any(ra.get(t, _VANG) != tren_dia.get(t, _VANG) for t in _TRUONG_PHAN_QUYET_RUT):
        # Luật 4: cả hai dương tính, nhóm phán quyết lệch nhau (ta đã đổi nhóm) ⇒ một bên thắng CẢ nhóm — không trộn
        # «rut_va_thay» của lần kiểm này với «kiem_rut_luc»/thông báo của lần kiểm kia. Cờ EoC xử lý riêng (dính) ở dưới.
        ben = _ben_thang_khi_ca_hai_duong_tinh(cua_toi, tren_dia)
        _chep_phan_quyet(tren_dia if ben == "dia" else cua_toi, _TRUONG_PHAN_QUYET_RUT)
    if tren_dia.get("da_rut") and not ra.get("da_rut"):
        _chep_phan_quyet(tren_dia, _TRUONG_PHAN_QUYET_RUT)  # lưới cuối: «đã rút» trên đĩa không bao giờ mất
    if _la_eoc(tren_dia) and not _la_eoc(ra):
        _chep_phan_quyet({**tren_dia, "quan_ngai": True}, ("quan_ngai", "quan_ngai_qua"))
    return ra


def _gop_muc(goc: dict, cua_toi: dict, tren_dia: dict) -> dict:
    """Gộp ba chiều `muc` (khoá → bản ghi). Không có khoá nào bị XOÁ trừ khi chính ta xoá và đĩa không đổi nó;
    bản ghi dương tính không bao giờ rơi khỏi sổ vì tiến trình khác ghi một bản thiếu nó."""
    ra: dict = {}
    for khoa in set(goc) | set(cua_toi) | set(tren_dia):
        b = goc.get(khoa, _VANG)
        m = cua_toi.get(khoa, _VANG)
        d = tren_dia.get(khoa, _VANG)
        if m == b:
            # Ta KHÔNG đổi ⇒ theo đĩa. Đĩa mất bản ghi (ai đó thay sổ) mà bản của ta là dương tính ⇒ giữ (bất đối xứng).
            if d is not _VANG:
                ra[khoa] = d
            elif m is not _VANG and isinstance(m, dict) and _la_duong_tinh(m):
                ra[khoa] = m
        elif d == b:
            # Chỉ ta đổi ⇒ theo ta (kể cả ta xoá).
            if m is not _VANG:
                ra[khoa] = m
        elif m is _VANG:
            # Ta xoá nhưng tiến trình khác vừa đổi ⇒ giữ bản của nó (thận trọng).
            if d is not _VANG:
                ra[khoa] = d
        elif d is _VANG:
            ra[khoa] = m  # tiến trình khác xoá, ta vừa đổi ⇒ giữ bản của ta
        elif isinstance(m, dict) and isinstance(d, dict):
            ra[khoa] = _gop_ban_ghi(None if b is _VANG else b, m, d)
        else:
            ra[khoa] = m
    return ra


def _ap_vao_cho(dich: dict, nguon: dict) -> None:
    """Đặt nội dung `nguon` vào CHÍNH đối tượng `dich` (không thay đối tượng): caller đang giữ `muc = so["muc"]` và
    `bg = muc[k]` — thay đối tượng sẽ làm các bí danh đó trỏ vào bản cũ và lần ghi sau MẤT thay đổi của caller."""
    for k in [k for k in dich if k not in nguon]:
        del dich[k]
    for k, v in nguon.items():
        cu = dich.get(k, _VANG)
        if cu is v:
            continue
        if isinstance(cu, dict) and isinstance(v, dict):
            if cu != v:
                v = dict(v)
                cu.clear()
                cu.update(v)
        else:
            dich[k] = v


def _thay_nguyen_tu(tam: Path, dich: Path) -> None:
    """`os.replace` — trên Windows thử lại ngắn khi tệp đích đang bị một NGƯỜI ĐỌC mở (đọc sổ không cần khoá; `open()` của
    Python trên Windows không cho phép thay tệp đang mở ⇒ PermissionError chốc lát). POSIX thay được tệp đang mở ⇒ một lần."""
    import os
    import time
    so_lan = 20 if sys.platform == "win32" else 1
    for lan in range(so_lan):
        try:
            os.replace(tam, dich)
            return
        except PermissionError:
            if lan == so_lan - 1:
                raise
            time.sleep(0.1)


# ───────────────────────────── làm mới bản sao Obsidian khi sổ rút bài ĐỔI (KN-07, 02/12/2026)
# Ca thật: sổ này đổi lúc 21:03 mà vault Obsidian (gương một chiều, tự động HOÀN TOÀN) chỉ được làm mới lúc 05:06 sáng hôm sau —
# hook đầu phiên không bắn trong phiên dài, còn tiến trình ghi sổ không biết có bản sao nào cần tươi. `ghi_so` là MỘT CỬA ghi
# sổ này, nên đây là chỗ đúng để phát tín hiệu «dữ liệu đổi» — theo SỰ KIỆN, không tốn token, không cần tác vụ lịch.
#
# Ranh giới (đọc trước khi sửa):
#   • Kết nối PHỤ: mọi lỗi ở đây bị nuốt — KHÔNG BAO GIỜ đổi mã thoát, nội dung sổ hay làm chậm việc ghi (KN-09). Việc làm mới
#     chạy ở tiến trình NỀN, tách hẳn, sau khi tiến trình ghi đã xong (atexit) — `ghi_so` chỉ đánh dấu «sổ thật đã đổi».
#   • CHỈ khi ghi ĐÚNG sổ thật (`SO` còn là đường lúc nạp mô-đun; test/hồi quy đổi `SO` sang thư mục tạm thì KHÔNG phóng),
#     NGOÀI test (`pytest` đã nạp ⇒ không), còn dashboard thật VÀ cổng `tools/verify_dashboard.py` cạnh sổ (worktree/bản
#     sao trần/thư mục thử không đủ ⇒ không — đúng điều kiện công cụ xuất cần để làm được việc),
#     và chưa tắt bằng biến môi trường EBM_KHONG_LAM_MOI_OBSIDIAN=1.
#   • Chỉ PHÓNG `xuat_obsidian.py --phong-nen`: công cụ ấy tự bỏ qua khi vault chưa bật, tự so băm (bản sao còn tươi thì
#     KHÔNG làm gì), có khoá chống chạy chồng, và chặn khi số chủ đề giảm mạnh. Không ghi gì ngoài vault; không gọi API.
_SO_THAT = SO
_DA_DANH_DAU_SO_THAT_DOI = False


def _dang_chay_kiem_thu() -> bool:
    import os
    return "pytest" in sys.modules or bool(os.environ.get("PYTEST_CURRENT_TEST"))


def _co_the_lam_moi_obsidian() -> bool:
    import os
    if os.environ.get("EBM_KHONG_LAM_MOI_OBSIDIAN") == "1":
        return False
    if _dang_chay_kiem_thu():
        return False
    return (SO == _SO_THAT and any(DASH.glob("WebDashboard_*.html"))
            and (DASH / "tools" / "verify_dashboard.py").is_file())


def _lam_moi_obsidian_khi_thoat() -> None:
    """Chạy lúc tiến trình thoát: phóng `xuat_obsidian.py --phong-nen` ở NỀN, tách tiến trình. Nuốt mọi lỗi."""
    try:
        import os
        import subprocess
        cong_cu = Path(__file__).resolve().with_name("xuat_obsidian.py")
        if not cong_cu.is_file():
            return
        lenh = [sys.executable, str(cong_cu), "--phong-nen", "--im", "--goc-du-lieu", str(REPO)]
        kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(REPO)}
        if os.name == "nt":
            kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000   # DETACHED | NO_WINDOW | BELOW_NORMAL_PRIORITY
        else:
            kw["start_new_session"] = True
        subprocess.Popen(lenh, **kw)
    except Exception:
        pass


def _ghi_nhan_so_that_da_doi() -> None:
    """Sau một lần ghi sổ THÀNH CÔNG: nếu là sổ thật thì đăng ký MỘT lần việc làm mới Obsidian lúc thoát. Không bao giờ ném."""
    global _DA_DANH_DAU_SO_THAT_DOI
    try:
        if not _DA_DANH_DAU_SO_THAT_DOI and _co_the_lam_moi_obsidian():
            _DA_DANH_DAU_SO_THAT_DOI = True
            atexit.register(_lam_moi_obsidian_khi_thoat)
    except Exception:
        pass


def ghi_so(so: dict, *, ghi_de_so_hong: bool = False) -> None:
    """Ghi sổ dưới KHOÁ, GỘP với sổ trên đĩa, NGUYÊN TỬ.

    1. Cầm khoá ghi (`_KhoaSo`; quá hạn ⇒ `SoDangKhoaLoi`, không ghi gì) — vá 14/11/2026. Trước đó `--quet`/`--vong`,
       `--quet-ledger`, `--phu-mo-coi`, `--kiem-rut-lai` và cầu NC⇄LS cùng ĐỌC cả sổ, chạy mạng nhiều phút, rồi GHI ĐÈ cả
       sổ: hai lượt chạy song song ⇒ lượt ghi sau xoá mất bản ghi của lượt ghi trước, kể cả dương tính rút bài.
    2. Dưới khoá ĐỌC LẠI sổ trên đĩa; nếu nó đã đổi kể từ lúc ta đọc (ảnh gốc của `doc_so`) thì GỘP BA CHIỀU
       (`_gop_muc`): chỉ thay đổi của chính ta đè lên đĩa, dương tính trên đĩa không bao giờ mất. Sổ không qua `doc_so`
       (dict thường) ⇒ ảnh gốc rỗng: mọi bản ghi trên đĩa mà ta không có đều được giữ. Sổ trên đĩa HỎNG lúc ghi ⇒
       `SoHongLoi`, không ghi (trừ `ghi_de_so_hong=True` — chỉ `--cuu-so-hong`).
    3. Ghi NGUYÊN TỬ: tệp tạm CÙNG thư mục → fsync → os.replace (vá 26/09/2026, phát hiện #3) — người đọc chỉ thấy bản cũ
       trọn vẹn hoặc bản mới trọn vẹn.
    Sau khi ghi, `so` (cùng mọi bản ghi con) được cập nhật TẠI CHỖ thành đúng nội dung vừa ghi, và ảnh gốc được làm mới —
    lần ghi kế tiếp của cùng tiến trình gộp từ mốc mới (thiếu bước làm mới này thì bản ghi/trường chính ta vừa XOÁ sau
    lần ghi trước sẽ «hồi sinh» từ đĩa ở lần ghi sau — test `test_so_xac_minh_tiep_20261114d.py` khoá hành vi này).
    Hết hạn chờ khoá ⇒ `SoDangKhoaLoi` mang `duong_tinh_chua_vao_so` (vá 14/11/2026) để CLI không làm mất im lặng
    dương tính rút bài vừa thấy."""
    import os
    khoa_so = _KhoaSo()
    try:
        khoa_so.__enter__()
    except SoDangKhoaLoi as e:
        e.duong_tinh_chua_vao_so = _duong_tinh_chua_vao_so(so)
        raise
    try:
        tren_dia = None
        if SO.exists():
            try:
                tho_dia = SO.read_bytes()
            except OSError as e:
                if not ghi_de_so_hong:
                    raise SoHongLoi(f"Sổ xác minh nguồn HỎNG — không đọc được {SO} lúc ghi ({e}). "
                                    f"{_HUONG_DAN_CUU_SO}") from e
                tho_dia = None
            if tho_dia is not None and tho_dia != getattr(so, "_anh_goc", None):
                try:
                    tren_dia = _phan_tich_so(tho_dia)
                except SoHongLoi:
                    if not ghi_de_so_hong:
                        raise
                    tren_dia = None
        if tren_dia is not None:
            anh_goc = getattr(so, "_anh_goc", None)
            # Ảnh gốc là byte ĐÃ từng đọc hợp lệ ⇒ phân tích lại không thể hỏng; vắng (dict thường/tệp vắng) ⇒ gốc rỗng.
            goc = _phan_tich_so(anh_goc) if anh_goc else {"muc": {}}
            muc_goc = goc.get("muc") or {}
            gop = {"muc": _gop_muc(muc_goc, so.get("muc") or {}, tren_dia.get("muc") or {})}
            for k in set(goc) | set(so) | set(tren_dia):
                if k == "muc":
                    continue
                gia_tri = so.get(k, _VANG)
                if gia_tri != goc.get(k, _VANG):
                    if gia_tri is not _VANG:
                        gop[k] = gia_tri
                elif k in tren_dia:
                    gop[k] = tren_dia[k]
            muc_cho = so.get("muc")
            if not isinstance(muc_cho, dict):
                muc_cho = so["muc"] = {}
            _ap_vao_cho(muc_cho, gop["muc"])
            for k in [k for k in so if k not in gop]:
                del so[k]
            for k, v in gop.items():
                if k != "muc":
                    so[k] = v
        du_lieu = json.dumps(so, ensure_ascii=False, indent=2, sort_keys=True)
        tam = SO.with_name(SO.name + ".tmp")
        try:
            with open(tam, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(du_lieu)
                fh.flush()
                os.fsync(fh.fileno())
            _thay_nguyen_tu(tam, SO)
        except BaseException:
            try:
                tam.unlink()
            except OSError:
                pass
            raise
        if isinstance(so, _SoDaDoc):
            so._anh_goc = du_lieu.encode("utf-8")
        _ghi_nhan_so_that_da_doi()
    finally:
        khoa_so.__exit__(None, None, None)


def _nhan_duong_tinh(bg: dict) -> str:
    """Nhãn người đọc cho một bản ghi dương tính — cùng chữ với các dòng 🔴/🟠 mà các lệnh quét in ra."""
    hang = _hang_nghiem_trong(bg)
    if hang == 4:
        return "ĐÃ BỊ RÚT"
    if hang == 3:
        return "ĐÃ BỊ RÚT (thông báo rút là BẢN ĐÍNH CHÍNH bị rút — cần bác sĩ xem)"
    if hang == 2:
        return "ĐÃ RÚT & ĐĂNG LẠI BẢN SỬA"
    return "EXPRESSION OF CONCERN"


def _duong_tinh_chua_vao_so(so: dict) -> list[tuple[str, str]]:
    """[(khoá, nhãn)] các dương tính rút bài/EoC có trong sổ BỘ NHỚ `so` mà sổ trên đĩa CHƯA mang (thêm 14/11/2026).

    Gọi khi KHÔNG ghi được (hết hạn chờ khoá). So với sổ trên đĩa đọc KHÔNG cần khoá (mọi lần ghi đều thay tệp nguyên tử
    nên luôn đọc được một bản trọn); đĩa không đọc được/hỏng ⇒ so với ảnh gốc lúc `doc_so`; cả hai không có ⇒ coi sổ rỗng
    (liệt kê thừa an toàn hơn bỏ sót). «Chưa mang» = mức nghiêm trọng của ta cao hơn bản trên đĩa (kể cả đĩa vắng bản ghi),
    hoặc ta mang EoC mà đĩa không."""
    muc_dia = None
    try:
        muc_dia = _phan_tich_so(SO.read_bytes())["muc"]
    except (OSError, SoHongLoi):
        anh_goc = getattr(so, "_anh_goc", None)
        if anh_goc:
            try:
                muc_dia = _phan_tich_so(anh_goc)["muc"]
            except SoHongLoi:
                muc_dia = None
    muc_dia = muc_dia if isinstance(muc_dia, dict) else {}
    ra: list[tuple[str, str]] = []
    for khoa, bg in sorted((so.get("muc") or {}).items()):
        if not isinstance(bg, dict) or not _la_duong_tinh(bg):
            continue
        tren = muc_dia.get(khoa)
        tren = tren if isinstance(tren, dict) else {}
        if _hang_nghiem_trong(bg) > _hang_nghiem_trong(tren) or (_la_eoc(bg) and not _la_eoc(tren)):
            ra.append((khoa, _nhan_duong_tinh(bg)))
    return ra


TRAN_IN_DUONG_TINH_CHUA_VAO_SO = 50


def in_loi_khoa(e: SoDangKhoaLoi, file=None) -> int:
    """In thông báo chuẩn khi KHÔNG ghi được sổ vì khoá; trả mã thoát theo hợp đồng của sổ (thêm 14/11/2026).

    Còn dương tính chưa vào sổ ⇒ in danh sách + «[MA] DUONG_TINH_CHUA_VAO_SO» và trả 2 (có nguồn đã rút/EoC mà sổ chưa
    biết — KHÔNG được ra ⚪ «khoá bận»); không có ⇒ trả 3. Dòng «[MA] SO_DANG_KHOA» luôn in. Dùng chung cho `main()` và cầu
    NC⇄LS (`tools/cau_noi_nghien_cuu_lam_sang.py`)."""
    file = file if file is not None else sys.stderr
    print(f"⛔ {e}", file=file)
    ds = list(getattr(e, "duong_tinh_chua_vao_so", ()) or ())
    if ds:
        print(f"🔴 {len(ds)} dương tính rút bài/EoC của lượt này CHƯA VÀO SỔ (không ghi được vì khoá) — coi như đã biết "
              "ngay từ bây giờ, KHÔNG dùng kết luận của các bài «ĐÃ BỊ RÚT»; chạy lại khi lượt kia xong để ghi vào sổ:",
              file=file)
        for khoa, nhan in ds[:TRAN_IN_DUONG_TINH_CHUA_VAO_SO]:
            print(f"   • {khoa} — {nhan}", file=file)
        if len(ds) > TRAN_IN_DUONG_TINH_CHUA_VAO_SO:
            print(f"   … và {len(ds) - TRAN_IN_DUONG_TINH_CHUA_VAO_SO} mục nữa", file=file)
        print("[MA] DUONG_TINH_CHUA_VAO_SO", file=file)
    print("[MA] SO_DANG_KHOA — không ghi gì vào sổ; chạy lại khi lượt kia xong.", file=file)
    return 2 if ds else 3


_KHOA_SO_RE = re.compile(r'"((?:pmid|doi|url):[^"\\]+)"\s*:\s*\{')


def cuu_so_hong() -> int:
    """`--cuu-so-hong`: cứu dương tính rút bài từ một sổ HỎNG — CHỈ khi bác sĩ/người vận hành gọi tường minh.

    Không bao giờ xoá bản hỏng: chép nguyên byte sang `.so-xac-minh-nguon.hong-<thời điểm>.json`, rồi dùng regex
    tìm từng khoá `pmid:/doi:/url:` mà khối của nó mang `"da_rut": true` hoặc dấu EoC, ghi các bản ghi đó vào sổ
    MỚI (nguyên tử). Mọi thứ khác (ngày xác minh, liên kết dashboard, dấu vết «ok») KHÔNG cứu — phải quét lại.
    Trả 0 khi đã cứu và ghi sổ mới; 1 khi sổ không hỏng (không làm gì); 2 khi không đọc được byte nào, hoặc
    tệp rỗng/không có khoá sổ nào (không ghi gì — tránh dựng sổ rỗng hợp lệ đè lên bản thật)."""
    if not SO.exists():
        print(f"Không có sổ tại {SO} — không có gì để cứu.")
        return 1
    try:
        doc_so()
        print("Sổ đọc được bình thường — KHÔNG cứu gì (cờ này chỉ dành cho sổ hỏng).")
        return 1
    except SoHongLoi:
        pass
    try:
        tho = SO.read_bytes()
    except OSError as e:
        print(f"✗ Không đọc được byte nào của sổ ({e}) — không cứu được.", file=sys.stderr)
        return 2
    van = tho.decode("utf-8", errors="replace")
    vi_tri = [(m.start(), m.group(1)) for m in _KHOA_SO_RE.finditer(van)]
    if not tho.strip() or not vi_tri:
        # Vá rà phản biện 26/09/2026: tệp RỖNG (thường là tệp giữ chỗ 0 byte của OneDrive Files On-Demand) hoặc
        # không mang nổi MỘT khoá sổ nào thì KHÔNG có gì để cứu. Ghi một sổ rỗng hợp lệ lúc này là tự dựng lại
        # đúng lỗ fail-open của #3 — và OneDrive sẽ đồng bộ sổ rỗng đó đè lên bản thật trên đám mây.
        print(f"✗ Sổ {SO.name} RỖNG hoặc không nhận ra khoá sổ nào ({len(tho)} byte) — KHÔNG cứu, KHÔNG ghi gì. "
              "Đợi OneDrive xanh (tệp giữ chỗ) hoặc lấy bản trước từ lịch sử phiên bản OneDrive/máy kia.",
              file=sys.stderr)
        return 2
    moc = dt.datetime.now().strftime("%Y%m%dT%H%M%S")
    ban_hong = SO.with_name(f"{SO.stem}.hong-{moc}.json")
    ban_hong.write_bytes(tho)
    muc: dict[str, dict] = {}
    for i, (bat_dau, khoa) in enumerate(vi_tri):
        doan = van[bat_dau:vi_tri[i + 1][0] if i + 1 < len(vi_tri) else len(van)]
        da_rut = re.search(r'"da_rut"\s*:\s*true', doan) is not None
        eoc = (re.search(r'"quan_ngai"\s*:\s*true', doan) is not None
               or re.search(r'"ghi_chu_rut"\s*:\s*"expression_of_concern"', doan) is not None)
        if not (da_rut or eoc):
            continue
        loai, _, gt = khoa.partition(":")
        bg = {"loai": loai, "gia_tri": gt, "cac_dashboard": [], "cuu_tu_so_hong": ban_hong.name}
        if da_rut:
            bg["da_rut"] = True
            if re.search(r'"rut_va_thay"\s*:\s*true', doan):
                bg["rut_va_thay"] = True
        if eoc:
            bg["quan_ngai"] = True
            bg["ghi_chu_rut"] = "expression_of_concern"
        m_gc = re.search(r'"ghi_chu_rut"\s*:\s*"([^"]*)"', doan)
        if m_gc and da_rut:
            bg["ghi_chu_rut"] = m_gc.group(1)
        muc[khoa] = bg
    ghi_so({"phien_ban": 1, "muc": muc}, ghi_de_so_hong=True)
    print(f"Đã giữ nguyên bản hỏng ở {ban_hong.name}.")
    print(f"Cứu được {len(muc)} dương tính rút bài/EoC vào sổ mới:")
    for k in sorted(muc):
        print(f"   • {k}")
    print("⚠ Mọi dấu vết khác (xác minh tồn tại, kiểm rút bài «ok», liên kết dashboard) KHÔNG cứu được —")
    print("  chạy lại `--quet … --vong 3` để tích luỹ lại. Dương tính nằm ở đoạn bị cắt mất thì KHÔNG cứu được.")
    return 0


def _hom_nay() -> dt.date:
    return dt.date.today()


def _tuoi_ngay(iso: str | None) -> int | None:
    """Số ngày từ mốc ISO tới hôm nay; None khi vắng HOẶC không đọc được (caller phải coi None là hết hiệu lực).

    Vá 14/11/2026: giá trị không phải chuỗi (số, danh sách… — sổ ghi tay/hỏng) từng ném TypeError ở `iso[:10]` và làm
    SẬP cả `--bao-cao`; nay trả None như mọi ngày không đọc được (fail-closed, không bao giờ thành «còn hạn»)."""
    if not iso or not isinstance(iso, str):
        return None
    try:
        return (_hom_nay() - dt.date.fromisoformat(iso[:10])).days
    except ValueError:
        return None


def _vang_ngay_xac_minh(bg: dict) -> bool:
    """Bản ghi TRẦN: chưa từng có `xac_minh_luc` (khoá vắng, None hoặc chuỗi trắng) — khác với «có ngày nhưng hỏng».

    Không bao giờ dùng hàm này để coi bản ghi là còn hạn; nó chỉ chọn CÁCH SỬA (`--phu-mo-coi`) cho phần đã hết hiệu lực."""
    x = bg.get("xac_minh_luc")
    return x is None or (isinstance(x, str) and not x.strip())


def _nguon_goc_ban_ghi(bg: dict) -> str:
    """Nhãn NGUỒN GỐC của một bản ghi theo `cac_dashboard` — chỉ để báo cáo đếm (không đổi phán quyết nào)."""
    ds = [str(x) for x in (bg.get("cac_dashboard") or [])]
    if not ds:
        return "không liên kết"
    if all(x == "(hub-only)" for x in ds):
        return "thẻ hub (--quet-ledger)"
    if all(x.startswith("NC:") for x in ds):
        return "đề tài NC (cầu NC⇄LS)"
    return "dashboard"


def con_hieu_luc(ban_ghi: dict) -> tuple[bool, str]:
    """Mục đã xác minh có còn dùng được không? Trả (còn, lý do nếu không)."""
    if ban_ghi.get("da_rut"):
        return False, "ĐÃ BỊ RÚT"
    if _vang_ngay_xac_minh(ban_ghi):
        return False, LY_DO_CHUA_XAC_MINH_TON_TAI
    tuoi = _tuoi_ngay(ban_ghi.get("xac_minh_luc"))
    if tuoi is None:
        return False, LY_DO_NGAY_HONG
    if tuoi > HAN_TON_TAI_NGAY:
        return False, f"xác minh đã {tuoi} ngày (hạn {HAN_TON_TAI_NGAY})"
    tuoi_rut = _tuoi_ngay(ban_ghi.get("kiem_rut_luc"))
    # MỞ RỘNG 14/08/2026 (vòng 4) — DOI cũng phải có dấu vết kiểm rút bài.
    # Trước đó chỉ `pmid` bị đòi, nên 540 DOI trong kho đứng ở trạng thái "còn hiệu
    # lực" mà CHƯA TỪNG được kiểm rút bài lần nào. Đó là một lời bảo đảm rỗng, và nó
    # đã bị chạm vào thật: một mục đổi từ PMID đã rút sang DOI của CHÍNH bài đã rút
    # thì cổng thôi cảnh báo. Một định danh đi kèm bảo đảm nào thì phải chịu đúng
    # phép kiểm của bảo đảm đó — không phụ thuộc nó được ghi bằng kiểu nào (BH24).
    co_doi = ban_ghi.get("loai") == "doi" or ban_ghi.get("doi_rut_tu_url") or ban_ghi.get("doi_trang_dich")
    if ban_ghi.get("loai") == "pmid" or co_doi:
        if tuoi_rut is None:
            return False, "chưa kiểm rút bài lần nào"
        if tuoi_rut > HAN_RUT_BAI_NGAY:
            return False, f"kiểm rút bài đã {tuoi_rut} ngày (hạn {HAN_RUT_BAI_NGAY})"
    return True, ""


def _gan_dau_hieu_thong_bao(bg: dict, info: dict | None) -> None:
    """Ghi vào bản ghi sổ: cờ «THÔNG BÁO BỊ RÚT LÀ BẢN ĐÍNH CHÍNH» + TẬP thông báo rút.

    Thêm 20/09/2026 (ca `TienLuongSuyTim_20260914` ITEM-11: guideline CCS/CHFS 2025 bị cờ «rút bài» vì
    thông báo rút bài gắn vào nó là của MỘT BẢN ĐÍNH CHÍNH trùng lặp). Cờ chỉ đổi thông điệp sang «cần
    bác sĩ xem» và cho phép sổ miễn trừ do bác sĩ ký — trạng thái vẫn `da_rut`, cổng vẫn chặn.
    `thong_bao_ids` là DẤU VÂN TAY của miễn trừ: thêm/đổi một thông báo rút ⇒ vân tay đổi ⇒ miễn trừ
    cũ mất hiệu lực, một vụ rút bài THẬT xuất hiện sau này vẫn bị chặn. Gán theo kết quả MỚI NHẤT
    (không dính): cờ không được sống lâu hơn bằng chứng đã sinh ra nó.
    """
    info = info or {}
    bg["sua_loi_bi_rut"] = bool(info.get("withdrawn_correction_notice"))
    ids = list(info.get("notice_ids") or []) + list(info.get("notice_dois") or [])
    if not ids:
        ids = [x for x in ((info.get("retraction_notice") or {}).get("pmid"),
                           info.get("notice_doi")) if x]
    bg["thong_bao_ids"] = sorted({str(x).strip().lower() for x in ids if str(x).strip()})


def _dat_quan_ngai(bg: dict, info: dict | None) -> str:
    """Đặt cờ Expression of Concern (cờ dính). Tín hiệu đến từ BẢN ĐĂNG SONG SONG ở tạp chí khác (24/12/2026,
    `app/sources/ban_song_song.py`) thì ghi PMID bản đó: chính bản ghi này trên PubMed không mang thông báo nào, không nói rõ
    thì bác sĩ mở ra sẽ tưởng máy báo sai. Trả câu thêm vào dòng in, rỗng khi thông báo gắn thẳng vào bài."""
    info = info or {}
    bg["quan_ngai"] = True
    bss = info.get("ban_song_song")
    if info.get("source") != "ban_song_song" or not isinstance(bss, dict):
        bg.pop("quan_ngai_qua", None)
        return ""
    bg["quan_ngai_qua"] = str(bss.get("pmid") or "")
    return f" [thông báo gắn ở bản đăng song song PMID {bss.get('pmid')}, {bss.get('journal') or 'tạp chí khác'}]"


def nguon_da_rut(ten_file: str) -> list[dict]:
    """Nguồn của MỘT dashboard đã được sổ ghi nhận là ĐÃ RÚT / có quan ngại.

    Thêm 14/08/2026 (vòng lặp kiểm tra–hoàn thiện, vòng 2). Trước đó việc phát hiện
    rút bài chỉ sống trong sổ và chỉ nói ra khi bác sĩ gõ `--bao-cao`; cổng phát hành
    `verify_dashboard.py` CỐ Ý không kết luận trạng thái rút bài, còn trang bản đọc
    thì im lặng hoàn toàn. Kết quả: PMID 30267080 (đã rút 2019, JAMA Oncology) nằm
    trong ViemGanB_DieuTri suốt mà không chỗ nào bác sĩ mở ra thấy được.

    BẤT ĐỐI XỨNG BẮT BUỘC — chỗ dễ sai nhất:
      • Có bản ghi `da_rut` ⇒ DƯƠNG TÍNH, phát ra. Đó là kết luận đã được một nguồn
        SỐNG xác nhận (xem luật gộp ở `app/sources/retraction_chain.py`).
      • VẮNG MẶT trong sổ ⇒ KHÔNG có nghĩa là sạch. Hàm này KHÔNG BAO GIỜ trả tín
        hiệu "đã kiểm, không sao" — nó chỉ trả những gì đã bị bắt. Biến im lặng
        thành lời bảo đảm chính là BH08/BH27, hai bài học đắt nhất của kho này.

    Không phụ thuộc mạng: chỉ đọc sổ, chạy được ở mọi nơi mọi lúc.
    """
    muc = (doc_so() or {}).get("muc", {}) or {}
    ra: list[dict] = []
    for khoa, bg in sorted(muc.items()):
        if not _la_duong_tinh(bg):
            continue
        if ten_file not in (bg.get("cac_dashboard") or []):
            continue
        ra.append(_ban_ghi_cong(khoa, bg))
    return ra


def _la_eoc(bg: dict) -> bool:
    """Bản ghi mang Expression of Concern — theo CỜ hoặc theo phán quyết cuối (cờ từng bị mất khi xác minh lại)."""
    return bool(bg.get("quan_ngai")) or bg.get("ghi_chu_rut") == "expression_of_concern"


def _la_chua_phan_xu(bg: dict) -> bool:
    """Lượt kiểm rút bài KHÔNG lấy được bản ghi («nghi ma» / 'unresolved') — CHƯA có phán quyết.

    Phán quyết MỚI NHẤT (`ghi_chu_rut`) quyết định: một lượt sau trả 'ok' thật thì không còn là chưa phân xử
    dù cờ `nghi_ma` cũ còn sót (cờ này không phải tín hiệu dương nên không «dính» như EoC)."""
    gc = bg.get("ghi_chu_rut")
    if gc:
        return gc == "unresolved"
    return bool(bg.get("nghi_ma"))


def _la_duong_tinh(bg: dict) -> bool:
    """Dương tính mà cổng phải nghe: ĐÃ RÚT (da_rut) hoặc có Expression of Concern.

    Vá 26/09/2026 (phát hiện #2): đường quét chính (`lenh_quet`, DOI, `--kiem-rut-lai`) chỉ ghi `quan_ngai` cho
    EoC, KHÔNG đặt `da_rut` — trong khi các hàm cổng chỉ lọc `da_rut` ⇒ nhánh «CÓ QUAN NGẠI (EoC)» sẵn có của
    verify_dashboard không bao giờ chạy tới từ đường sổ, và cổng còn in ✓. CỐ Ý không đặt `da_rut=True` cho EoC
    (như `quet_ledger_hub`): khi đó `con_hieu_luc`/`bao_cao` sẽ gọi EoC là «ĐÃ BỊ RÚT»."""
    return bool(bg.get("da_rut")) or _la_eoc(bg)


# Phán quyết hợp lệ của một bản ghi `da_rut`. EoC nằm đây vì sổ cũ: tới 24/12/2026 `quet_ledger_hub` đặt `da_rut` cho cả EoC.
TRANG_THAI_PHAN_QUYET_DA_RUT = ("retracted", "expression_of_concern")


def giu_phan_quyet_da_rut(bg: dict, trang_thai: str, luc: str, nguon: str) -> bool:
    """Luật bất đối xứng ở CHỖ GHI — mọi nhánh ghi kết quả kiểm rút bài gọi hàm này trước khi ghi (thêm 30/11/2026).

    Bản ghi đang ĐÃ RÚT (`da_rut`) mà lượt này trả trạng thái KHÁC 'retracted' («ok», «unresolved», EoC) ⇒ trả True và
    KHÔNG chạm nhóm phán quyết (`ghi_chu_rut`, `kiem_rut_luc`…): nguồn không thấy ≠ bài còn nguyên vẹn, và một EoC không
    được hạ phán quyết rút xuống «quan ngại». Lượt kiểm vẫn để dấu vết ở trường NGOÀI nhóm phán quyết
    (`kiem_khong_xac_nhan`); EoC bổ sung thêm cờ dính `quan_ngai`. Máy không bao giờ tự lật dương tính về OK — muốn gỡ
    phải qua sổ ký của bác sĩ.

    Vì sao có: `lenh_quet`, `kiem_rut_bai_theo_doi`, `quet_ledger_hub` (phần PMID) và nhánh EoC của
    `kiem_rut_lai_dich_danh` ghi thẳng `ghi_chu_rut=<trạng thái>` cả khi bản ghi đang `da_rut` ⇒ bản ghi TRỘN `da_rut=True`
    + `ghi_chu_rut='ok'`; `_ban_ghi_cong` trả `tinh_trang='ok'` nên verify_dashboard xếp bài ĐÃ RÚT vào nhánh «CÓ QUAN NGẠI
    (EoC)» và bỏ qua miễn trừ «bản đính chính bị rút» đã ký (đo 30/11/2026: pmid:41110921 làm 4 dashboard FAIL sai nhãn)."""
    if not bg.get("da_rut") or trang_thai == "retracted":
        return False
    bg["kiem_khong_xac_nhan"] = {"luc": luc, "ket_qua": trang_thai, "nguon": nguon}
    if trang_thai == "expression_of_concern":
        bg["quan_ngai"] = True
    return True


def _ban_ghi_cong(khoa: str, bg: dict) -> dict:
    """Khuôn bản ghi dương tính trả cho cổng/bản đọc — EoC chưa rút mang `tinh_trang='expression_of_concern'`.

    Phòng thủ phía đọc (30/11/2026): bản ghi `da_rut` mà `ghi_chu_rut` không phải phán quyết dương tính (sổ cũ bị một lượt
    «ok» ghi đè) ⇒ `tinh_trang='retracted'` — cổng không bao giờ nhận «ok»/«unresolved» cho một bài ĐÃ RÚT."""
    if bg.get("da_rut"):
        gc = bg.get("ghi_chu_rut")
        tinh_trang = gc if gc in TRANG_THAI_PHAN_QUYET_DA_RUT else "retracted"
    else:
        tinh_trang = "expression_of_concern"
    return {
        "khoa": khoa,
        "loai": bg.get("loai", ""),
        "gia_tri": bg.get("gia_tri", ""),
        "tinh_trang": tinh_trang,
        "tieu_de": bg.get("tieu_de") or "",
        "kiem_luc": (bg.get("kiem_rut_luc") or "")[:10],
        "nguon": (bg.get("nguon_xac_minh") or "") + (
            f"; thông báo gắn ở bản đăng song song PMID {bg['quan_ngai_qua']}"
            if bg.get("quan_ngai_qua") and tinh_trang == "expression_of_concern" else ""),
        "rut_va_thay": bool(bg.get("rut_va_thay")),
        "thong_bao": bg.get("thong_bao_rut_doi") or "",
        "sua_loi_bi_rut": bool(bg.get("sua_loi_bi_rut")),
        "thong_bao_ids": list(bg.get("thong_bao_ids") or []),
    }


def dinh_danh_da_rut(cac_dinh_danh: list[str]) -> list[dict]:
    """Dương tính rút bài trong MỘT DANH SÁCH định danh — không cần ánh xạ dashboard.

    Vì sao có (PHA 4 LÔ E, 15/08/2026 — lỗ hổng tìm ra bằng fixture): `nguon_da_rut`
    lọc theo `cac_dashboard`, nên một dashboard MỚI trích đúng DOI đã rút mà chưa
    từng qua vòng quét A4 sẽ đi qua cổng sạch sẽ. Hàm này tra THẲNG từng định danh
    vào sổ: sổ đã biết bài đó bị rút thì bất kỳ file nào trích nó đều phải nghe.
    Giữ nguyên bất đối xứng: chỉ trả DƯƠNG TÍNH; vắng mặt ≠ sạch (BH08/BH27).
    """
    muc = (doc_so() or {}).get("muc", {}) or {}
    chi_muc = _chi_muc_khoa(muc)
    ra: list[dict] = []
    da_phat: set[str] = set()
    for dd in cac_dinh_danh:
        dd = str(dd).strip()
        for khoa in (f"pmid:{dd}", f"doi:{dd}"):
            # Vá 03/10/2026: tra qua `chuan_hoa_khoa` — bản cũ tra `doi:`+lower nên TRƯỢT bản ghi ĐÃ RÚT mang khoá viết
            # hoa (do `lenh_quet` ghi). Phát MỌI biến thể dương tính (cặp trùng cũ: bản «ok» không che bản đã rút);
            # một bản ghi không phát hai lần khi trang viết cùng DOI theo hai kiểu.
            duong = [k for k in cac_khoa_trong_so(muc, khoa, chi_muc) if _la_duong_tinh(muc[k])]
            if duong:
                ra.extend(_ban_ghi_cong(k, muc[k]) for k in duong if k not in da_phat)
                da_phat.update(duong)
                break
    return ra


def pham_vi_kiem_rut_bai(cac_dinh_danh: list[str]) -> dict:
    """Trong danh sách định danh của MỘT gói: cái nào CÓ dấu vết kiểm rút bài còn hạn trong sổ, cái nào CHƯA.

    Vì sao có (21/09/2026, đánh giá hoàn thiện — việc #2a): cổng `verify_dashboard` chạy offline im lặng hoàn toàn
    về rút bài khi sổ không có bản ghi dương tính — mà «sổ im lặng» gồm CẢ «đã kiểm, sạch» LẪN «chưa kiểm lần nào».
    Tái hiện: một dashboard mang PMID 9500320 (Wakefield 1998, đã rút) PASS ngoại tuyến 0 lỗi cứng, không một dòng
    nào nói phạm vi kiểm rút bài. Hàm này tách hai trường hợp đó để cổng NÓI RA con số.

    `co` = có bản ghi trong sổ mà kiểm rút bài CÒN HẠN (hoặc đã biết là bị rút); `chua` = vắng sổ / chưa kiểm /
    quá hạn. Chỉ ĐỌC sổ, không mạng. Vắng mặt ≠ sạch (BH08/BH27) — nên không có nhánh nào trả «sạch»."""
    muc = (doc_so() or {}).get("muc", {}) or {}
    chi_muc = _chi_muc_khoa(muc)
    co: list[str] = []
    chua: list[str] = []
    for dd in cac_dinh_danh:
        dd = str(dd).strip()
        # Vá 03/10/2026: khoá qua `chuan_hoa_khoa` — bản cũ tra `doi:`+lower nên bản ghi còn hạn mang khoá viết hoa bị
        # gọi oan là «chưa kiểm» (sổ thật 03/10: 194 bản ghi). Cặp trùng cũ: một biến thể đủ điều kiện là đủ.
        cac = cac_khoa_trong_so(muc, f"pmid:{dd}", chi_muc) or cac_khoa_trong_so(muc, f"doi:{dd}", chi_muc)
        # «Nghi ma»/'unresolved' = lượt kiểm KHÔNG lấy được bản ghi ⇒ CHƯA có phán quyết rút bài — xếp vào
        # 'chua' (chỉ CẢNH BÁO; 'unresolved' có thể do lỗi tầng API của NCBI nên không chặn cứng). Vá #2, 26/09.
        if any(muc[k].get("da_rut") or (con_hieu_luc(muc[k])[0] and not _la_chua_phan_xu(muc[k])) for k in cac):
            co.append(dd)
        else:
            chua.append(dd)
    return {"co": co, "chua": chua}


_RW_NGOAI_TUYEN: dict = {"chi_muc": None, "da_thu": False}


def _nap_nen_rw_ngoai_tuyen():
    """Nạp (một lần mỗi tiến trình) chỉ mục Retraction Watch NGOẠI TUYẾN của repo y khoa; `None` khi máy không có."""
    if not _RW_NGOAI_TUYEN["da_thu"]:
        _RW_NGOAI_TUYEN["da_thu"] = True
        try:
            import importlib.util as _ilu_rw
            _sp = _ilu_rw.spec_from_file_location("_bst_rw", Path(__file__).resolve().parent / "ban_sao_tran.py")
            _bst = _ilu_rw.module_from_spec(_sp)
            _sp.loader.exec_module(_bst)
            mea = _bst.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")
            if (mea / "app" / "sources" / "retraction_watch.py").exists():
                if str(mea) not in sys.path:
                    sys.path.insert(0, str(mea))
                from app.sources.retraction_watch import RetractionWatchIndex  # noqa: PLC0415
                chi_muc = RetractionWatchIndex()
                _RW_NGOAI_TUYEN["chi_muc"] = chi_muc if chi_muc.san_sang() else None
        except Exception:  # noqa: BLE001 — thiếu nền = CHƯA KIỂM, không được làm chết cổng
            _RW_NGOAI_TUYEN["chi_muc"] = None
    return _RW_NGOAI_TUYEN["chi_muc"]


def rut_bai_retraction_watch_ngoai_tuyen(cac_pmid: list[str]) -> list[dict] | None:
    """Dương tính rút bài từ nền Retraction Watch NGOẠI TUYẾN cho các PMID — không mạng, ~0,5 giây.

    Trả danh sách bản ghi cùng khuôn `dinh_danh_da_rut` (CHỈ dương tính) hoặc `None` khi máy này không có nền
    (thiếu CSV/module) — caller phải đọc `None` là «CHƯA KIỂM», tuyệt đối không phải «sạch». Nền im lặng về một PMID
    KHÔNG có nghĩa PMID sạch (danh mục chỉ ghi cái ĐÃ bị rút) nên hàm này không bao giờ phát tín hiệu âm."""
    if not cac_pmid:
        return []
    chi_muc = _nap_nen_rw_ngoai_tuyen()
    if chi_muc is None:
        return None
    ra: list[dict] = []
    for pm in cac_pmid:
        bg = chi_muc.tra(str(pm).strip())
        if not bg:
            continue
        ly_do = str(bg.get("reason") or "")
        ra.append({
            "khoa": f"pmid:{pm}", "loai": "pmid", "gia_tri": str(pm).strip(),
            "tinh_trang": bg.get("status") or "retracted",
            "tieu_de": "", "kiem_luc": _hom_nay().isoformat(),
            "nguon": "Retraction Watch (nền ngoại tuyến; lý do: %s)" % (ly_do or "?").strip("; ")[:100],
            # «Retract and Replace» = bài rút rồi ĐĂNG LẠI bản sửa: cổng phải xử như đường sổ (ba mức, đòi đối chiếu số liệu bản
            # thay), không được gắn «ĐÃ BỊ RÚT — không dùng» cho một trích dẫn vẫn dùng được (phản biện 21/09).
            "rut_va_thay": bool(re.search(r"retract(ion)?\s+and\s+replace", ly_do, re.I)),
            "thong_bao": bg.get("notice_pmid") or "",
            "sua_loi_bi_rut": False, "thong_bao_ids": [],
        })
    return ra


def rut_bai_retraction_watch_ngoai_tuyen_doi(cac_doi: list[str]) -> list[dict] | None:
    """Dương tính rút bài từ nền Retraction Watch NGOẠI TUYẾN, tra THEO DOI — thêm 26/09/2026 (phát hiện #31).

    Vì sao: nền cũ chỉ khoá theo PMID nên 33.294 dòng chỉ-có-DOI bị bỏ, và một bài có PMID mà gói trích bằng DOI
    không bao giờ được hỏi — cùng một bài đã rút, trích bằng PMID thì bị chặn cứng, trích bằng DOI thì chỉ cảnh báo.
    Hàm MỚI, không đổi chữ ký hàm PMID. Cùng hợp đồng: chỉ phát tín hiệu DƯƠNG; `None` = nền vắng hoặc engine cũ
    chưa có `tra_doi()` ⇒ «CHƯA KIỂM», tuyệt đối không phải «sạch». `gia_tri` giữ NGUYÊN chuỗi caller đưa vào (để
    cổng gạch đúng định danh khỏi danh sách chưa kiểm); `tieu_de` là tiêu đề THEO Retraction Watch — dữ liệu RW có
    hiếm DOI khớp nhiều bài khác nhau, bác sĩ phải đối chiếu được."""
    if not cac_doi:
        return []
    chi_muc = _nap_nen_rw_ngoai_tuyen()
    if chi_muc is None or not hasattr(chi_muc, "tra_doi"):
        return None
    san_sang_doi = getattr(chi_muc, "san_sang_doi", None)
    if callable(san_sang_doi) and not san_sang_doi():
        return None
    ra: list[dict] = []
    for goc in cac_doi:
        goc = str(goc).strip()
        bg = chi_muc.tra_doi(goc)
        if not bg:
            continue
        ly_do = str(bg.get("reason") or "")
        tieu_de = str(bg.get("title") or "").strip()
        ra.append({
            "khoa": chuan_hoa_khoa(f"doi:{goc}"), "loai": "doi", "gia_tri": goc,
            "tinh_trang": bg.get("status") or "retracted",
            "tieu_de": ("tiêu đề theo Retraction Watch: " + tieu_de) if tieu_de else "",
            "kiem_luc": _hom_nay().isoformat(),
            "nguon": "Retraction Watch (nền ngoại tuyến, khớp THEO DOI — đối chiếu tiêu đề; lý do: %s)"
                     % (ly_do or "?").strip("; ")[:100],
            "rut_va_thay": bool(re.search(r"retract(ion)?\s+and\s+replace", ly_do, re.I)),
            "thong_bao": bg.get("notice_doi") or bg.get("notice_pmid") or "",
            "sua_loi_bi_rut": False, "thong_bao_ids": [],
        })
    return ra


def gom_nguon(files: list[Path], vd) -> dict[str, set[str]]:
    """Gom mọi pmid/doi/url từ các dashboard. Trả {khoá CHUẨN: {file đã dùng}}.

    Khoá đi qua `chuan_hoa_khoa` (vá 03/10/2026): cùng một DOI viết hoa ở dashboard này, viết thường ở dashboard kia
    là MỘT nguồn — bản cũ giữ nguyên cách viết nên đẻ hai bản ghi trong sổ và lệch với mọi phép tra chữ thường.
    """
    nguon: dict[str, set[str]] = {}
    for f in files:
        try:
            html = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        db = vd.extract_data_block(html)
        if not db:
            continue
        for ch in vd.split_items(db):
            for loai in ("pmid", "doi", "url"):
                gt = vd.field(ch, loai)
                if not gt:
                    continue
                if loai == "pmid" and not vd.PMID_RE.match(gt):
                    continue
                if loai == "doi" and not vd.DOI_RE.match(gt):
                    continue
                if loai == "url" and not gt.startswith("http"):
                    continue
                nguon.setdefault(chuan_hoa_khoa(f"{loai}:{gt}"), set()).add(f.name)
            # VÁ 26/09/2026 (phát hiện #13) — định danh trong references[] của item cũng là nguồn gói
            # đang trích. Cổng verify_dashboard nay đưa PMID dạng «PMID 12345678» trong references vào
            # tầng 2/3; nếu sổ không gom chúng thì `--quet` không bao giờ kiểm và cổng in mãi một cảnh
            # báo «CHƯA KIỂM» mà bác sĩ không gỡ được. Chỉ đọc references[] qua parser của cổng, không
            # quét cả tệp (ghi chú giải thích việc LOẠI một bài đã rút không phải là trích dẫn).
            # 25/12/2026 (BH210): bài nguồn của ảnh minh hoạ (`images[].credit`) cũng được tái kiểm rút bài hằng tháng như tài liệu tham khảo.
            anh = getattr(vd, "nguon_anh_trong_muc", None)
            for r in list(vd.array_field(ch, "references") or []) + (anh(ch) if anh else []):
                for pm in _PMID_THAM_KHAO.findall(r or ""):
                    if vd.PMID_RE.match(pm):
                        nguon.setdefault(f"pmid:{pm}", set()).add(f.name)
                for d in _DOI_THAM_KHAO.findall(r or ""):
                    d = d.rstrip(".,;'\")”")
                    if vd.DOI_RE.match(d):
                        nguon.setdefault(chuan_hoa_khoa(f"doi:{d}"), set()).add(f.name)
    return nguon


def gom_doi_cung_muc(files: list[Path], vd) -> dict[str, set[str]]:
    """{khoá url CHUẨN: {DOI ở trường `doi` của CÙNG mục}} (thêm 30/11/2026) — để `xac_minh_mot` nhận một URL là trang
    đích Crossref đăng ký cho đúng DOI đó (`_xac_minh_url_qua_doi_cung_muc`). Chỉ cặp url + doi hợp lệ trong MỘT mục."""
    ra: dict[str, set[str]] = {}
    for f in files:
        try:
            html = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        db = vd.extract_data_block(html)
        for ch in (vd.split_items(db) if db else ()):
            u, d = vd.field(ch, "url"), vd.field(ch, "doi")
            if u and u.startswith("http") and d and vd.DOI_RE.match(d):
                ra.setdefault(chuan_hoa_khoa(f"url:{u}"), set()).add(d)
    return ra


_PMID_THAM_KHAO = re.compile(r"\bPMID\s*:?\s*(\d{1,9})\b", re.I)
_DOI_THAM_KHAO = re.compile(r"10\.\d{4,9}/[^\s'\"<>]+")


def dong_bo_lien_ket_dashboard(
    muc: dict[str, dict],
    nguon: dict[str, set[str]],
    ten_da_quet: set[str],
) -> int:
    """Đối soát liên kết nguồn↔dashboard trong đúng phạm vi vừa quét.

    Khi một citation bị loại hoặc thay bằng bản hợp lệ, bản cũ trong sổ không được
    tiếp tục khai dashboard đó đang sử dụng nguồn. Tuy nhiên ``--quet`` có thể chỉ
    nhận một vài dashboard, nên phải giữ nguyên liên kết tới các file KHÔNG thuộc
    lượt quét hiện tại; nếu gán thẳng từ ``nguon`` sẽ làm mất lịch sử của cả kho.

    So khoá qua `chuan_hoa_khoa` (vá 03/10/2026): bản cũ so nguyên văn nên (a) bản ghi chữ thường do `--kiem-rut-lai`/
    `--quet-ledger` ghi không bao giờ được nối với dashboard viết DOI hoa — tầng 1 mù với nó; (b) dashboard đổi cách viết
    DOI là bản ghi ĐÃ RÚT cũ bị GỠ liên kết. Mọi biến thể hoa/thường của cùng định danh đều nhận liên kết.
    """
    nguon = _nguon_chuan(nguon)
    thay_doi = 0
    for khoa, ban_ghi in muc.items():
        cu = set(ban_ghi.get("cac_dashboard") or [])
        moi = (cu - ten_da_quet) | nguon.get(chuan_hoa_khoa(khoa), set())
        moi_sap_xep = sorted(moi)
        if moi_sap_xep != sorted(cu):
            ban_ghi["cac_dashboard"] = moi_sap_xep
            thay_doi += 1
    return thay_doi


def xac_minh_mot(khoa: str, vd, doi_cung_muc: set[str] | None = None) -> dict | None:
    """Xác minh MỘT nguồn. Trả bản ghi khi THÀNH CÔNG, None khi không.

    None nghĩa là "chưa biết" — caller KHÔNG được ghi gì vào sổ. Đây là chỗ duy
    nhất quyết định điều gì được coi là đã xác minh, nên giữ nó thật hẹp.
    """
    loai, _, gt = khoa.partition(":")
    bay_gio = dt.datetime.now().isoformat(timespec="seconds")
    if loai == "pmid":
        ok, tieu_de, nam = vd.verify_pmid_online(gt)
        if ok is not True:
            return None
        return {"loai": "pmid", "gia_tri": gt, "xac_minh_luc": bay_gio,
                "tieu_de": tieu_de, "nam": nam, "nguon_xac_minh": "pubmed"}
    if loai == "doi":
        ok, mo_ta, *_ = _goi_linh_hoat(vd.verify_doi_online, gt)
        if ok is not True:
            return None
        return _gan_nguon_doi({"loai": "doi", "gia_tri": gt, "xac_minh_luc": bay_gio, "tieu_de": mo_ta}, vd, gt)
    if loai == "url":
        # VÁ 14/08/2026 — MỘT DOI GHI DƯỚI DẠNG URL VẪN LÀ DOI.
        # Trước đó mọi mục `url:` chỉ được kiểm "địa chỉ có phản hồi" (`http`), trong
        # khi mục `doi:` được xác minh METADATA qua Crossref. Nghĩa là cùng một nguồn,
        # chỉ khác CÁCH GHI, lại nhận hai mức bảo đảm khác hẳn nhau — và mức yếu hơn
        # không hề được nói ra. Đo thật: **17 định danh** là DOI viết dạng
        # `https://doi.org/10.…` nên đang bị hạ cấp xác minh.
        # Cùng họ với các lỗi hôm nay: hệ đưa ra một bảo đảm THẤP HƠN mức nó ngụ ý,
        # mà không ai được báo.
        m_doi = re.search(r"(?:doi\.org/|/doi/)(10\.\d{4,9}/\S+)", gt)
        if m_doi:
            ok, mo_ta, *_ = _goi_linh_hoat(vd.verify_doi_online, m_doi.group(1))
            if ok is True:
                return _gan_nguon_doi({"loai": "url", "gia_tri": gt, "xac_minh_luc": bay_gio, "tieu_de": mo_ta,
                                       "doi_rut_tu_url": m_doi.group(1)}, vd, m_doi.group(1))
            # Crossref không phân giải được → LÙI về kiểm HTTP, đúng mức bảo đảm cũ.
            # Không tự hạ thành "không xác minh": HTTP vẫn là bằng chứng thật, chỉ yếu hơn.
        ok, mo_ta, *_ = _goi_linh_hoat(vd.verify_url_online, gt)
        if ok is not True:
            # VÁ 27/09/2026 — MIỀN CHẶN KIỂM TỰ ĐỘNG (vd www.fda.gov): cổng nhận bằng chứng đã mở bằng TRÌNH DUYỆT THẬT,
            # còn sổ gọi `verify_url_online` KHÔNG kèm đường dashboard nên không bao giờ tra bằng chứng đó ⇒ mục fda.gov
            # «chưa xác minh» vĩnh viễn, bước A4 của orchestrator đỏ mãi dù cổng B2 cho qua (đo 27/09: Orlistat_AKI_FDA).
            return _xac_minh_bang_trinh_duyet(gt, vd) or _xac_minh_url_qua_doi_cung_muc(gt, vd, doi_cung_muc)
        return {"loai": "url", "gia_tri": gt, "xac_minh_luc": bay_gio,
                "tieu_de": mo_ta, "nguon_xac_minh": "http"}
    return None


def _gan_nguon_doi(bg: dict, vd, doi: str) -> dict:
    """Ghi vào bản ghi DOI ĐƯỜNG mà cổng vừa nhận nó (thêm 30/11/2026): `nguon_xac_minh` «crossref», hoặc «pubmed»
    kèm `pmid_xac_minh` khi Crossref 404 mà PubMed có đúng một PMID mang đúng DOI này
    (`verify_dashboard.nguon_xac_minh_doi`). `vd` cũ/giả không có hàm đó, hoặc trả gì lạ ⇒ «crossref» như trước —
    không đoán PMID."""
    nguon, pmid = "crossref", ""
    ham = getattr(vd, "nguon_xac_minh_doi", None)
    if callable(ham):
        try:
            kq = ham(doi)
        except Exception:  # noqa: BLE001 — hàm phụ không được làm hỏng DOI đã xác minh
            kq = None
        if isinstance(kq, tuple) and len(kq) == 2 and kq[0] == "pubmed" and str(kq[1] or "").strip().isdigit():
            nguon, pmid = "pubmed", str(kq[1]).strip()
    bg["nguon_xac_minh"] = nguon
    if pmid:
        bg["pmid_xac_minh"] = pmid
    return bg


def _chuan_url(u: str) -> str:
    """So hai URL: lược chữ hoa ở scheme/host, dấu «/» cuối và phần «#…»; đường dẫn và query giữ NGUYÊN (có phân biệt
    hoa/thường — cùng lý lẽ `chuan_hoa_khoa`)."""
    t = urllib.parse.urlsplit(str(u or "").strip())
    return urllib.parse.urlunsplit((t.scheme.lower(), t.netloc.lower(), t.path.rstrip("/"), t.query, ""))


def trang_dich_crossref(doi: str, vd) -> tuple[str, str]:
    """(URL trang đích Crossref đăng ký cho DOI — `resource.primary.URL`, tiêu đề). Không lấy được ⇒ ("", "")."""
    mo = getattr(vd, "source_urlopen", None)
    if not callable(mo):
        return "", ""
    try:
        with mo("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe=""), timeout=20) as r:
            m = json.loads(r.read().decode("utf-8")).get("message") or {}
    except Exception:  # noqa: BLE001 — không lấy được = không nhận, không phải lỗi
        return "", ""
    if not isinstance(m, dict):
        return "", ""
    url = ((m.get("resource") or {}).get("primary") or {}).get("URL") or ""
    tieu_de = "; ".join(m.get("title") or [])
    return (url, tieu_de) if isinstance(url, str) else ("", "")


def _xac_minh_url_qua_doi_cung_muc(url: str, vd, cac_doi: set[str] | None) -> dict | None:
    """URL mà kiểm tự động không mở được (vd 403) nhưng ĐÚNG LÀ trang đích Crossref đăng ký cho một DOI ghi ở CÙNG mục
    ⇒ bản ghi «đã xác minh qua DOI cùng mục»; ngược lại None (vẫn «chưa xác minh» như cũ).

    Vì sao có (đo 30/11/2026): mục ADA Standards of Care 2026 §10 ghi URL
    `diabetesjournals.org/care/article/49/…/S216/…` cạnh PMID 41358899 + DOI 10.2337/dc26-S010; diabetesjournals.org trả
    HTTP 403 cho mọi truy cập tự động nên bản ghi URL «chưa xác minh» vĩnh viễn, dù URL trùng TỪNG KÝ TỰ với
    `resource.primary.URL` mà Crossref ghi cho đúng DOI đó (và DOI đó là DOI PubMed ghi cho PMID). Luật nhận hẹp: chỉ
    DOI của CÙNG mục, chỉ trang đích CHÍNH (không nhận `link` toàn văn hay tên miền giống nhau), so sau `_chuan_url`.
    Bản ghi mang `doi_trang_dich` nên phải qua kiểm rút bài của DOI như một DOI (`con_hieu_luc`,
    `kiem_rut_bai_theo_doi`)."""
    for doi in sorted(cac_doi or ()):
        dich, tieu_de = trang_dich_crossref(doi, vd)
        if dich and _chuan_url(dich) == _chuan_url(url):
            ngay = dt.datetime.now().isoformat(timespec="seconds")
            return {"loai": "url", "gia_tri": url, "xac_minh_luc": ngay,
                    "tieu_de": f"trang đích Crossref của DOI {doi} cùng mục — {tieu_de}".rstrip(" —"),
                    "nguon_xac_minh": "crossref_trang_dich", "doi_trang_dich": doi}
    return None


def pmid_xac_minh_cua_doi(bg: dict) -> str:
    """PMID mà PubMed xác nhận cho một bản ghi DOI vắng trên Crossref (`pmid_xac_minh`); rỗng với mọi bản ghi khác.

    Bản ghi DOI có PMID này kiểm rút bài qua CHUỖI 3 TẦNG của PMID (`kiem_rut_doi_qua_pmid`) thay vì Crossref
    `updated-by`: Crossref không có bản ghi nên luôn trả «unresolved» và gắn nhầm cờ «nghi định danh ma» cho một DOI
    PubMed đã xác nhận."""
    if not isinstance(bg, dict) or bg.get("loai") not in ("doi", "url"):
        return ""
    p = str(bg.get("pmid_xac_minh") or "").strip()
    return p if p.isdigit() else ""


def _xac_minh_bang_trinh_duyet(url: str, vd) -> dict | None:
    """Bản ghi «đã xác minh bằng trình duyệt thật» cho URL thuộc miền chặn kiểm tự động; None nếu không đủ điều kiện.

    Dùng CHÍNH hàm của cổng (`mien_chan_tu_dong`, `xac_minh_url_bang_trinh_duyet`) — một nguồn sự thật, không viết lại
    luật (miền nào được nhận, tiêu đề ≥ 10 ký tự, không ngày tương lai, hạn 180 ngày). Ngày xác minh = NGÀY CỦA BẰNG
    CHỨNG, để sổ hết hạn cùng lúc với cổng thay vì kéo dài thêm 180 ngày kể từ lượt quét.
    """
    mien = getattr(vd, "mien_chan_tu_dong", None)
    tra = getattr(vd, "xac_minh_url_bang_trinh_duyet", None)
    ten_so = getattr(vd, "SO_URL_TRINH_DUYET", None)
    if not (mien and tra and ten_so) or not mien(url):
        return None
    ok, info = tra(url, DASH / ten_so)
    m = re.search(r"ngày (\d{4}-\d{2}-\d{2})", info or "")
    if ok is not True or not m:
        return None
    return {"loai": "url", "gia_tri": url, "xac_minh_luc": f"{m.group(1)}T00:00:00", "tieu_de": info,
            "nguon_xac_minh": "trinh_duyet"}


def _goi_linh_hoat(ham, gt):
    """Các hàm verify_* trả tuple độ dài khác nhau tuỳ phiên bản — chuẩn hoá."""
    kq = ham(gt)
    if isinstance(kq, tuple):
        return list(kq) + [None] * (3 - len(kq)) if len(kq) < 3 else list(kq)
    return [kq, "", None]


def kiem_rut_bai_theo_doi(muc: dict, nguon: dict, so: dict) -> None:
    """Tra rút bài cho các DOI (kể cả DOI ghi dạng URL) và ghi thẳng vào sổ.

    VÌ SAO CÓ (14/08/2026, vòng 4): chuỗi 3 tầng chỉ nhận PMID, nên **540 DOI trong
    kho CHƯA TỪNG được kiểm rút bài lần nào** — gần một nửa số định danh, và không
    một dòng nào nói ra điều đó.

    Điểm mù bị chạm vào ngay trong ngày: một mục trích PMID 30267080 (đã rút) được
    sửa thành trích DOI `10.1001/jamaoncol.2018.4070` — mà Crossref ghi rõ DOI đó
    CHÍNH LÀ bài đã rút (`updated-by: retraction`). Cổng vì thế thôi cảnh báo trong
    khi rủi ro còn nguyên: một đèn đỏ tắt đi mà nguy cơ không mất.

    Giữ nguyên luật bất đối xứng: chỉ ghi `da_rut` khi Crossref khẳng định; "không
    hỏi được" giữ trạng thái CHƯA kiểm, không bao giờ thành "sạch".
    """
    nguon_chuan = _nguon_chuan(nguon)
    can = []
    can_pm: list[tuple[str, str]] = []  # (khoá, PMID): DOI vắng Crossref, PubMed xác nhận ⇒ chuỗi 3 tầng
    for khoa, bg in muc.items():
        # Bản ghi ĐÃ đánh dấu rút bài trước đây bị bỏ qua vĩnh viễn, nên khi thêm một
        # trường mới (vd `rut_va_thay`) nó KHÔNG BAO GIỜ được ghi vào các bản ghi cũ —
        # cảnh báo cứ giữ nguyên câu chữ sai. Cho phép hỏi lại ĐÚNG MỘT LẦN khi thiếu
        # trường đó; đã có phán quyết rồi thì không hỏi lại nữa.
        # «Có trong nguồn» so khoá CHUẨN (vá 03/10/2026): nguồn gom về khoá chuẩn, so nguyên văn thì bản ghi cũ khoá
        # viết hoa không bao giờ được kiểm rút bài lại — hết hạn 30 ngày là kẹt «chưa kiểm» vĩnh viễn.
        if chuan_hoa_khoa(khoa) not in nguon_chuan:
            continue
        if bg.get("da_rut") and "rut_va_thay" in bg:
            continue
        # DOI ghi dạng URL cũng là DOI — cùng lý lẽ của BH24.
        doi = bg.get("gia_tri") if bg.get("loai") == "doi" else (bg.get("doi_rut_tu_url") or bg.get("doi_trang_dich"))
        if not doi:
            continue
        t = _tuoi_ngay(bg.get("kiem_rut_luc"))
        # Thiếu `rut_va_thay` ⇒ bản ghi có TRƯỚC khi phân biệt "rút bỏ hẳn" với "rút
        # rồi đăng lại bản sửa" ⇒ phải hỏi lại BẤT KỂ vừa kiểm hôm nay, nếu không câu
        # chữ sai sẽ đóng băng vĩnh viễn.
        if t is None or t > HAN_RUT_BAI_NGAY or "rut_va_thay" not in bg:
            pmid_pm = pmid_xac_minh_cua_doi(bg)
            if pmid_pm:
                can_pm.append((khoa, pmid_pm))
            else:
                can.append((khoa, doi))
    if can_pm:
        # Vá 30/11/2026: DOI vắng Crossref mà PubMed xác nhận — hỏi Crossref chỉ ra «unresolved», gắn nhầm «nghi ma».
        print(f"\n── Tra rút bài cho {len(can_pm)} DOI vắng Crossref qua PMID PubMed xác nhận (chuỗi 3 tầng) ──")
        _ghi_pm, chua_pm = kiem_rut_doi_qua_pmid(muc, can_pm, dt.datetime.now().isoformat(timespec="seconds"))
        if chua_pm:
            print(f"  ⚠ {chua_pm} DOI KHÔNG tra được lần này — giữ nguyên CHƯA kiểm, KHÔNG coi là sạch.")
        ghi_so(so)
    if not can:
        return

    import importlib.util as _ilu_mea
    _sp_mea = _ilu_mea.spec_from_file_location("_bst_sxmn1", Path(__file__).resolve().parent / "ban_sao_tran.py")
    _bst_mea = _ilu_mea.module_from_spec(_sp_mea)
    _sp_mea.loader.exec_module(_bst_mea)
    mea = _bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")
    if not (mea / "app" / "sources" / "crossref_retraction.py").exists():
        print(f"\n⚠ {len(can)} DOI CHƯA kiểm được rút bài: thiếu "
              f"app/sources/crossref_retraction.py — giữ nguyên trạng thái CHƯA kiểm.")
        return
    sys.path.insert(0, str(mea))
    try:
        from app.sources.crossref_retraction import CrossrefRetraction  # noqa: PLC0415
    except ImportError as e:
        print(f"\n⚠ {len(can)} DOI CHƯA kiểm được rút bài (thiếu thư viện: {e}) — "
              f"KHÔNG coi là sạch.")
        return

    print(f"\n── Tra rút bài cho {len(can)} DOI (Crossref) ──")
    import os
    kq = CrossrefRetraction(mailto=os.environ.get("NCBI_EMAIL", "")).check(
        [d for _k, d in can])
    bay_gio = dt.datetime.now().isoformat(timespec="seconds")
    chua = 0
    # WHITELIST ĐÓNG, không phải blacklist mở (vá 14/09/2026, phát hiện qua
    # workflow kiểm tra toàn diện): bản trước chỉ loại trừ đúng 2 chuỗi
    # "unknown_fetch_error"/"" — một trạng thái Crossref LẠ (chưa từng liệt kê)
    # vẫn lọt xuống, được ghi kiem_rut_luc/ghi_chu_rut coi như ĐÃ KIỂM XONG dù
    # không khớp nhánh if/elif nào bên dưới — đúng luật bất đối xứng bị ĐẢO
    # NGƯỢC mà kiem_rut_lai_dich_danh() (khoảng dòng 541-550) đã làm ĐÚNG bằng
    # whitelist đóng. Nay chỉ 4 trạng thái đã biết mới được coi là đã phân xử.
    TRANG_THAI_DOI_DA_BIET = ("ok", "retracted", "expression_of_concern", "unresolved")
    for khoa, doi in can:
        info = kq.get(doi) or {}
        tt = info.get("status", "")
        if tt not in TRANG_THAI_DOI_DA_BIET:
            chua += 1
            continue
        if giu_phan_quyet_da_rut(muc[khoa], tt, bay_gio, "crossref"):
            print(f"  ⚠ {doi}: lượt này trả '{tt}' nhưng sổ đang ĐÃ RÚT — GIỮ phán quyết (luật bất đối xứng).")
            continue
        muc[khoa]["kiem_rut_luc"] = bay_gio
        muc[khoa]["ghi_chu_rut"] = tt
        if tt == "retracted":
            muc[khoa]["da_rut"] = True
            muc[khoa]["thong_bao_rut_doi"] = info.get("notice_doi", "")
            # Phân biệt "rút bỏ hẳn" với "rút rồi ĐĂNG LẠI bản đã sửa" — xem
            # crossref_retraction.la_rut_va_thay(). Gọi chung một tên là nói sai về
            # một trích dẫn hợp lệ, và cảnh báo sai làm hỏng giá trị của cảnh báo đúng.
            muc[khoa]["rut_va_thay"] = bool(info.get("retract_and_replace"))
            _gan_dau_hieu_thong_bao(muc[khoa], info)
            nhan = "ĐÃ RÚT & ĐĂNG LẠI BẢN SỬA" if info.get("retract_and_replace") else "ĐÃ BỊ RÚT"
            print(f"  🔴 {doi}: {nhan} (thông báo {info.get('notice_doi','')})")
        elif tt == "expression_of_concern":
            muc[khoa]["quan_ngai"] = True
            print(f"  🟠 {doi}: có Expression of Concern — bác sĩ đọc lại")
        elif tt == "unresolved":
            muc[khoa]["nghi_ma"] = True
            print(f"  🟠 {doi}: Crossref không có bản ghi (nghi định danh ma) — rà tay")
    if chua:
        print(f"  ⚠ {chua} DOI KHÔNG tra được lần này — giữ nguyên CHƯA kiểm, "
              f"KHÔNG coi là sạch.")
    ghi_so(so)


def kiem_rut_bai(pmids: list[str]) -> dict[str, dict]:
    """Tra CHỦ ĐỘNG trạng thái rút bài qua CHUỖI 3 TẦNG thật của repo y khoa.

    ĐỔI 14/08/2026: trước đây gọi thẳng `PubMedClient` nên NCBI chặn là mất hẳn
    năng lực — đúng thứ đã khiến 562/1146 mục đứng ở "chưa kiểm rút bài". Nay đi
    qua `RetractionChain`: nền Retraction Watch NGOẠI TUYẾN + NCBI + Europe PMC.

    Không có sẵn (thiếu môi trường) → trả {} và caller phải coi là CHƯA kiểm,
    KHÔNG được coi là "không bị rút".
    """
    if not pmids:
        return {}
    import importlib.util as _ilu_mea
    _sp_mea = _ilu_mea.spec_from_file_location("_bst_sxmn2", Path(__file__).resolve().parent / "ban_sao_tran.py")
    _bst_mea = _ilu_mea.module_from_spec(_sp_mea)
    _sp_mea.loader.exec_module(_bst_mea)
    mea = _bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")
    if not (mea / "app" / "sources" / "retraction_chain.py").exists():
        return {}
    sys.path.insert(0, str(mea))
    try:
        from app.sources.retraction_chain import RetractionChain  # noqa: PLC0415
        return RetractionChain().check(pmids) or {}
    except ImportError as e:  # noqa: BLE001
        # THIẾU THƯ VIỆN ≠ MẠNG TRỤC TRẶC. Gộp hai thứ này vào cùng một thông điệp
        # "coi như CHƯA kiểm" là lỗi đã gây hậu quả thật: chạy bằng `python3` hệ
        # thống thì `app.config` cần python-dotenv (chỉ có trong venv) nên NHÁNH
        # NÀY LUÔN nổ, `kiem_rut_bai()` luôn trả {}, và KHÔNG PMID nào từng được
        # kiểm rút bài — sổ có 36 PMID, cả 36 đều ở trạng thái "chưa kiểm lần nào".
        # Tệ hơn: vì cờ `da_rut` không bao giờ được đặt, `bao_cao()` trả mã 1 thay
        # vì 2, và chu_trinh_chung_cu.py dịch mã 1 thành "chạy lại thêm vòng" —
        # một lời khuyên VÔ HIỆU, vì chạy lại không bao giờ cài được module thiếu.
        # Đã kiểm bằng venv cùng ngày: NCBI KHÔNG chặn máy này (PMID 9500320 →
        # retracted, 15042359 → ok), nên đây thuần tuý là lỗi gọi nhầm interpreter.
        print(f"  ⛔ KHÔNG kiểm được rút bài vì SAI TRÌNH THÔNG DỊCH ({e}).")
        print("     Đây KHÔNG phải lỗi mạng và chạy lại thêm vòng sẽ không sửa được.")
        print("     Chạy bằng:  ~/.ebm-venv/bin/python tools/so_xac_minh_nguon.py …")
        return {}
    except Exception as e:  # noqa: BLE001
        print(f"  ⚠ Không tra được rút bài lần này ({e}) — coi như CHƯA kiểm.")
        return {}


TRANG_THAI_RUT_DA_BIET = ("ok", "retracted", "expression_of_concern", "unresolved")


def kiem_rut_doi_qua_pmid(muc: dict, cap: list[tuple[str, str]], bay_gio: str) -> tuple[int, int]:
    """Kiểm rút bài cho DOI mà PubMed xác nhận (Crossref 404) qua CHUỖI 3 TẦNG của PMID; ghi vào bản ghi DOI.

    `cap` = [(khoá DOI trong sổ, PMID)]. Trả (số bản ghi đã ghi phán quyết, số bản ghi CHƯA tra được). Cùng luật nhánh
    PMID của `lenh_quet`: danh sách trạng thái ĐÓNG (`TRANG_THAI_RUT_DA_BIET`) — trạng thái lạ/rỗng giữ «chưa kiểm»,
    không ghi gì; `giu_phan_quyet_da_rut` trước mọi lần ghi (dương tính cũ không bao giờ bị «ok»/«unresolved»/EoC hạ
    xuống); «unresolved» ⇒ `nghi_ma`. «ok» — chuỗi đã lấy được bản ghi — gỡ cờ `nghi_ma` cũ (do Crossref không có bản
    ghi; cờ này KHÔNG phải tín hiệu dương, xem `_la_chua_phan_xu`) và để dấu vết `nghi_ma_da_go`."""
    cap = [(k, p) for k, p in cap if k in muc and str(p).isdigit()]
    if not cap:
        return 0, 0
    kq = kiem_rut_bai(sorted({p for _k, p in cap}))
    da_ghi = chua = 0
    for khoa, pmid in cap:
        bg = muc[khoa]
        info = kq.get(pmid) or {}
        tt = info.get("status", "")
        if tt not in TRANG_THAI_RUT_DA_BIET:
            chua += 1
            continue
        if giu_phan_quyet_da_rut(bg, tt, bay_gio, info.get("source") or "chain"):
            print(f"  ⚠ {khoa} (PMID {pmid}): lượt này trả '{tt}' nhưng sổ đang ĐÃ RÚT — GIỮ phán quyết "
                  f"(luật bất đối xứng).")
            continue
        bg["kiem_rut_luc"] = bay_gio
        bg["ghi_chu_rut"] = tt
        bg["kiem_rut_qua_pmid"] = pmid
        da_ghi += 1
        if tt == "retracted":
            bg["da_rut"] = True
            bg["rut_va_thay"] = bool(info.get("retract_and_replace"))
            _gan_dau_hieu_thong_bao(bg, info)
            nhan = "ĐÃ RÚT & ĐĂNG LẠI BẢN SỬA" if info.get("retract_and_replace") else "ĐÃ BỊ RÚT"
            print(f"  🔴 {khoa} (PMID {pmid}): {nhan}")
        elif tt == "expression_of_concern":
            them = _dat_quan_ngai(bg, info)
            print(f"  🟠 {khoa} (PMID {pmid}): có Expression of Concern — bác sĩ đọc lại{them}")
        elif tt == "unresolved":
            bg["nghi_ma"] = True
            print(f"  🟠 {khoa} (PMID {pmid}): chuỗi rút bài không lấy được bản ghi (nghi định danh ma) — rà tay")
        elif bg.pop("nghi_ma", None):
            bg["nghi_ma_da_go"] = {
                "luc": bay_gio,
                "ly_do": f"PubMed xác nhận PMID {pmid} ghi đúng DOI này; chuỗi rút bài lấy được bản ghi "
                         f"({info.get('source') or 'chain'})"}
    return da_ghi, chua


def kiem_rut_doi(doi_can: list[str]) -> dict[str, dict]:
    """Tra rút bài cho nhóm DOI qua Crossref `updated-by` (CrossrefRetraction của repo y khoa). Lỗi ⇒ {} (mọi DOI giữ
    «chưa kiểm», KHÔNG coi là sạch). Tách thành hàm riêng (08/11/2026) để `--phu-mo-coi` dùng chung và test chặn được mạng."""
    import importlib.util as _ilu_mea
    _sp_mea = _ilu_mea.spec_from_file_location("_bst_sxmn3", Path(__file__).resolve().parent / "ban_sao_tran.py")
    _bst_mea = _ilu_mea.module_from_spec(_sp_mea)
    _sp_mea.loader.exec_module(_bst_mea)
    mea = _bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")
    sys.path.insert(0, str(mea))
    try:
        from app.sources.crossref_retraction import CrossrefRetraction  # noqa: PLC0415
        import os as _os  # noqa: PLC0415
        return CrossrefRetraction(mailto=_os.environ.get("NCBI_EMAIL", "")).check(doi_can)
    except Exception as e:  # noqa: BLE001
        print(f"  ⚠ Không tra được nhóm DOI ({e}) — giữ nguyên, KHÔNG coi là sạch.")
        return {}


def _can_xac_minh_ton_tai(bg: dict) -> bool:
    """Xác minh TỒN TẠI đã quá hạn hoặc không đọc được ngày ⇒ phải gọi lại `xac_minh_mot`. Bản ghi chỉ quá hạn KIỂM RÚT
    BÀI thì không cần (vá 08/11/2026 — trước đó `--phu-mo-coi` xác minh lại tồn tại cho cả nhóm này rồi bỏ sót rút bài)."""
    tuoi = _tuoi_ngay(bg.get("xac_minh_luc"))
    return tuoi is None or tuoi > HAN_TON_TAI_NGAY


def _can_kiem_rut(bg: dict) -> bool:
    """PMID/DOI chưa dương tính, tồn tại còn hạn, mà kiểm rút bài VẮNG hoặc QUÁ HẠN ⇒ cần tái kiểm rút bài."""
    if bg.get("da_rut") or bg.get("loai") not in ("pmid", "doi") or _can_xac_minh_ton_tai(bg):
        return False
    t = _tuoi_ngay(bg.get("kiem_rut_luc"))
    return t is None or t > HAN_RUT_BAI_NGAY


def kiem_rut_lai_dich_danh(ids: list[str]) -> int:
    """Tái kiểm rút bài cho từng định danh CHỈ ĐỊNH TAY — vá lỗ «bản ghi mồ côi».

    Vì sao (đo thật 15/08/2026, ca ITEM-05 ViemGanB): `--quet` chỉ tái kiểm định
    danh mà `gom_nguon` rút được từ TRƯỜNG NGUỒN CHÍNH của item; PMID nằm ở trường
    phụ (`replacesPmid`) có bản ghi trong sổ nhưng `cac_dashboard=[]` nên nhánh
    di trú «da_rut thiếu rut_va_thay ⇒ tra lại» KHÔNG BAO GIỜ chạy tới nó — trong
    khi cổng verify_dashboard (tầng 2) lại quét thấy và chặn cứng vĩnh viễn.
    Hai bộ nhìn hai tập định danh khác nhau ⇒ cần lệnh tái kiểm đích danh.

    Luật bất đối xứng GIỮ NGUYÊN: kết quả mới chỉ được BỔ SUNG cờ/dữ kiện
    (rut_va_thay, thong_bao, thời điểm); dương tính cũ KHÔNG bị xoá kể cả khi
    lượt tra này trả «ok» — nguồn không thấy ≠ bài còn nguyên vẹn (BH08/BH27).
    """
    so = doc_so()
    muc = so["muc"]
    bay_gio = dt.datetime.now().isoformat(timespec="seconds")
    doi_can, pmid_can = [], []
    for raw in ids:
        v = raw.strip()
        if v.lower().startswith("pmid:"):
            pmid_can.append(v.split(":", 1)[1])
        elif v.isdigit():
            pmid_can.append(v)
        else:
            doi_can.append(v.removeprefix("doi:"))
    thay_doi = 0
    if pmid_can:
        kq = kiem_rut_bai(pmid_can)
        for pm in pmid_can:
            khoa = f"pmid:{pm}"
            info = kq.get(pm) or {}
            tt = info.get("status", "")
            bg = muc.setdefault(khoa, {"loai": "pmid", "gia_tri": pm,
                                       "cac_dashboard": []})
            if tt == "retracted":
                bg["kiem_rut_luc"] = bay_gio
                bg["ghi_chu_rut"] = tt
                bg["da_rut"] = True
                bg["rut_va_thay"] = bool(info.get("retract_and_replace"))
                _gan_dau_hieu_thong_bao(bg, info)
                if info.get("retraction_notice"):
                    bg["thong_bao_rut"] = (info["retraction_notice"] or {}).get("pmid", "")
                nhan = ("ĐÃ RÚT & ĐĂNG LẠI BẢN SỬA" if bg["rut_va_thay"] else "ĐÃ BỊ RÚT")
                print(f"  🔴 {khoa}: {nhan} — đã cập nhật bản ghi")
                thay_doi += 1
            elif tt == "expression_of_concern" and giu_phan_quyet_da_rut(bg, tt, bay_gio, "chain"):
                print(f"  ⚠ {khoa}: lượt này trả EoC nhưng sổ đang ĐÃ RÚT — GIỮ phán quyết rút, thêm cờ quan ngại.")
                thay_doi += 1
            elif tt == "expression_of_concern":
                bg["kiem_rut_luc"] = bay_gio
                bg["ghi_chu_rut"] = tt
                them = _dat_quan_ngai(bg, info)
                print(f"  🟠 {khoa}: Expression of Concern — đã cập nhật{them}")
                thay_doi += 1
            elif tt == "ok" and not bg.get("da_rut"):
                bg["kiem_rut_luc"] = bay_gio
                bg["ghi_chu_rut"] = tt
                print(f"  ✓ {khoa}: ok (chuỗi 3 tầng)")
                thay_doi += 1
            elif tt == "ok" and bg.get("da_rut"):
                print(f"  ⚠ {khoa}: lượt này trả 'ok' nhưng sổ đang DƯƠNG TÍNH — "
                      f"GIỮ dương tính (luật bất đối xứng), không xoá.")
            else:
                print(f"  ⚠ {khoa}: chưa tra được ({tt or 'không rõ'}) — giữ nguyên.")
    if doi_can:
        # Vá 30/11/2026: DOI mà sổ ghi PMID PubMed xác nhận (Crossref 404) kiểm qua chuỗi 3 tầng của PMID — Crossref
        # chỉ trả «unresolved» («chưa tra được») nên `--phu-mo-coi` để nhóm này quá hạn kiểm rút bài vĩnh viễn.
        cap_pm, doi_cr = [], []
        for doi in doi_can:
            pm = [(k, pmid_xac_minh_cua_doi(muc[k])) for k in cac_khoa_trong_so(muc, f"doi:{doi}")
                  if pmid_xac_minh_cua_doi(muc[k])]
            if pm:
                cap_pm.extend(pm)
            else:
                doi_cr.append(doi)
        if cap_pm:
            ghi_pm, chua_pm = kiem_rut_doi_qua_pmid(muc, cap_pm, bay_gio)
            thay_doi += ghi_pm
            if chua_pm:
                print(f"  ⚠ {chua_pm} DOI (qua PMID) chưa tra được — giữ nguyên.")
        doi_can = doi_cr
    if doi_can:
        kq_doi = kiem_rut_doi(doi_can)
        for doi in doi_can:
            # Vá 03/10/2026: bản cũ ghi `doi:`+casefold ⇒ đẻ bản ghi chữ thường bên cạnh bản cũ viết hoa. Nay ghi vào
            # MỌI biến thể đang có (vắng sổ thì tạo một bản khoá chuẩn); phán quyết RÚT phủ mọi biến thể.
            cac = cac_khoa_trong_so(muc, f"doi:{doi}") or [chuan_hoa_khoa(f"doi:{doi}")]
            info = kq_doi.get(doi) or {}
            tt = info.get("status", "")
            for khoa in cac:
                bg = muc.setdefault(khoa, {"loai": "doi", "gia_tri": doi, "cac_dashboard": []})
                if tt == "retracted":
                    bg["kiem_rut_luc"] = bay_gio
                    bg["ghi_chu_rut"] = tt
                    bg["da_rut"] = True
                    bg["rut_va_thay"] = bool(info.get("retract_and_replace"))
                    _gan_dau_hieu_thong_bao(bg, info)
                    bg["thong_bao_rut_doi"] = info.get("notice_doi", "")
                    print(f"  🔴 {khoa}: {'ĐÃ RÚT & ĐĂNG LẠI BẢN SỬA' if bg['rut_va_thay'] else 'ĐÃ BỊ RÚT'} — đã cập nhật")
                    thay_doi += 1
                elif tt == "ok" and not bg.get("da_rut"):
                    bg["kiem_rut_luc"] = bay_gio
                    bg["ghi_chu_rut"] = tt
                    print(f"  ✓ {khoa}: ok (Crossref)")
                    thay_doi += 1
                elif tt == "ok" and bg.get("da_rut"):
                    print(f"  ⚠ {khoa}: lượt này 'ok' nhưng sổ DƯƠNG TÍNH — giữ (luật bất đối xứng).")
                else:
                    print(f"  ⚠ {khoa}: chưa tra được ({tt or 'không rõ'}) — giữ nguyên.")
    if thay_doi:
        ghi_so(so)
        print(f"Đã ghi sổ ({thay_doi} bản ghi chạm tới). Chạy lại verify_dashboard để thấy hiệu lực.")
    else:
        print("Không bản ghi nào thay đổi.")
    return 0


def kiem_rut_bang(files: list[Path], vong: int = 2) -> int:
    """Ghi đủ dấu kiểm rút bài cho nguồn PMID/DOI của CHÍNH các bảng này — bộ năm gọi trước cổng (25/12/2026).

    Vì sao (đo 25/12/2026): 364 nguồn, 27 nguồn đang «Áp dụng», không có dấu kiểm trong sổ. Cổng tra PubMed trực tiếp
    lúc xuất nhưng không ghi gì vào sổ, nên hồ sơ Obsidian ghi «Chưa kiểm» tới lượt quét tháng. `--quet` cả bảng thì
    kiểm luôn mọi URL, hơn hai phút mỗi bảng; ở đây chỉ chạm nguồn đang thiếu hoặc quá hạn dấu.

    Dấu còn hạn cần CẢ HAI: xác minh tồn tại và kiểm rút bài (`con_hieu_luc`). Chỉ làm vế sau thì nguồn vẫn là «chưa
    kiểm». Luật bất đối xứng nằm ở `kiem_rut_lai_dich_danh`: không tra được thì giữ «chưa kiểm», không bao giờ «sạch».
    Mã: 0 đủ dấu · 1 còn nguồn chưa kiểm được · 2 có bài bị rút · 3 không đọc được nguồn nào của bảng."""
    vd = _nap_verify_dashboard()
    nguon = gom_nguon(files, vd)
    if not nguon:
        print("⚪ KHÔNG ĐO ĐƯỢC: không đọc được nguồn nào của bảng — KHÔNG phải «đã kiểm là sạch».", file=sys.stderr)
        print("[MA] KHONG_DO_DUOC", file=sys.stderr)
        return 3
    khoa_cua = {k.partition(":")[2]: k for k in sorted(nguon) if k.startswith(("pmid:", "doi:"))}
    chua = pham_vi_kiem_rut_bai(list(khoa_cua))["chua"]
    if chua:
        so = doc_so()
        muc = so["muc"]
        can = [k for dd in chua for k in (cac_khoa_trong_so(muc, khoa_cua[dd]) or [khoa_cua[dd]])
               if _can_xac_minh_ton_tai(muc.get(k) or {})]
        for _ in range(max(1, vong)):
            con_lai = []
            for khoa in can:
                bg = xac_minh_mot(khoa, vd)
                if bg is None:
                    con_lai.append(khoa)
                    continue
                cu = muc.get(khoa) or {}
                bg["cac_dashboard"] = sorted(set(cu.get("cac_dashboard") or []) | nguon.get(chuan_hoa_khoa(khoa), set()))
                for truong in ("kiem_rut_luc", "ghi_chu_rut", "quan_ngai", "nghi_ma"):
                    if truong in cu:
                        bg.setdefault(truong, cu[truong])
                muc[khoa] = bg
            if len(con_lai) < len(can):
                ghi_so(so)
            can = con_lai
            if not can:
                break
        # Nguồn chưa xác minh được tồn tại vẫn đưa đi kiểm: tín hiệu «bị rút» nhận từ bất kỳ nguồn nào.
        kiem_rut_lai_dich_danh([khoa_cua[dd] for dd in chua])
    con = pham_vi_kiem_rut_bai(list(khoa_cua))["chua"]
    duong = dinh_danh_da_rut(list(khoa_cua))
    bi_rut = [d for d in duong if d["tinh_trang"] != "expression_of_concern"]
    print(f"Dấu kiểm rút bài: {len(khoa_cua)} nguồn PMID/DOI · {len(khoa_cua) - len(chua)} đã có dấu còn hạn · "
          f"{len(chua) - len(con)} vừa ghi · {len(con)} chưa kiểm được · {len(bi_rut)} bị rút · {len(duong) - len(bi_rut)} có thông báo quan ngại")
    if con:
        print("  ⚪ Chưa kiểm được (KHÔNG phải sạch): " + ", ".join(con[:12]) + (" …" if len(con) > 12 else ""))
    return 2 if bi_rut else (1 if con else 0)


def lenh_quet(files: list[Path], vong: int) -> int:
    vd = _nap_verify_dashboard()
    so = doc_so()
    muc = so["muc"]
    nguon = gom_nguon(files, vd)
    doi_cung_muc = gom_doi_cung_muc(files, vd)
    print(f"Gom được {len(nguon)} nguồn khác nhau từ {len(files)} dashboard.")

    # Đối soát TRƯỚC khi gọi mạng để việc loại một citation đã rút có hiệu lực ngay,
    # kể cả lượt xác minh online bị gián đoạn sau đó.
    so_lien_ket = dong_bo_lien_ket_dashboard(
        muc,
        nguon,
        {f.name for f in files},
    )
    if so_lien_ket:
        ghi_so(so)
        print(f"Đã đối soát liên kết nguồn↔dashboard: {so_lien_ket} bản ghi thay đổi.")

    can_lam = []
    # Vá 03/10/2026: nguồn gom về khoá CHUẨN; bản ghi cũ có thể mang khoá viết hoa ⇒ tra mọi biến thể. Còn hạn/đã rút ở
    # BẤT KỲ biến thể nào là đủ; phải xác minh lại thì ghi vào ĐÚNG bản ghi cũ (không đẻ bản trùng chỉ khác hoa/thường).
    chi_muc = _chi_muc_khoa(muc)
    khoa_ghi: dict[str, str] = {}
    for khoa in sorted(nguon):
        cac = cac_khoa_trong_so(muc, khoa, chi_muc)
        if cac:
            if any(muc[k].get("da_rut") for k in cac):
                continue  # đã biết bị rút — không xác minh lại, để nguyên cảnh báo
            hieu_luc = [con_hieu_luc(muc[k]) for k in cac]
            if any(con for con, _ in hieu_luc):
                continue
            print(f"  · hết hiệu lực: {cac[0]} ({hieu_luc[0][1]})")
        khoa_ghi[khoa] = cac[0] if cac else khoa
        can_lam.append(khoa)

    print(f"Cần xác minh lần này: {len(can_lam)} "
          f"(đã có sẵn còn hiệu lực: {len(nguon) - len(can_lam)})")

    for v in range(1, vong + 1):
        if not can_lam:
            break
        print(f"\n── Vòng {v}/{vong} — còn {len(can_lam)} mục ──")
        that_bai = []
        for khoa in can_lam:
            dich = khoa_ghi.get(khoa, khoa)
            # Chỉ truyền DOI cùng mục khi CÓ — giữ lời gọi 2 đối số cho mọi bản thay thế `xac_minh_mot` đang dùng.
            dcm = doi_cung_muc.get(khoa)
            ban_ghi = xac_minh_mot(dich, vd, dcm) if dcm else xac_minh_mot(dich, vd)
            if ban_ghi is None:
                that_bai.append(khoa)
                continue
            ban_ghi["cac_dashboard"] = sorted(nguon.get(khoa, []))
            cu = muc.get(dich) or {}
            # giữ lại dấu vết kiểm rút bài cũ nếu có, để không mất lịch sử — kể cả cờ EoC/«nghi ma» (vá #2,
            # 26/09/2026: bản cũ làm MẤT `quan_ngai`/`nghi_ma` sau mỗi lần xác minh lại tồn tại).
            for k in ("kiem_rut_luc", "da_rut", "ghi_chu_rut", "quan_ngai", "nghi_ma"):
                if k in cu and k not in ban_ghi:
                    ban_ghi[k] = cu[k]
            muc[dich] = ban_ghi
            print(f"  ✓ {dich}")
            # VÁ 13/08/2026 — GHI SỔ TỪNG CHẶNG, không đợi hết vòng.
            # Bản cũ chỉ `ghi_so()` sau khi vòng chạy xong. Với mạng chậm (NCBI đang
            # chặn máy này) một vòng ~180 mục kéo dài rất lâu ⇒ phiên đóng, máy ngủ
            # hay Ctrl-C là MẤT TRẮNG toàn bộ bằng chứng vừa thu, dù mỗi mục đã xác
            # minh thành công. Đo thật hôm nay: 12 phút chạy, sổ vẫn đúng 118 mục như
            # lúc bắt đầu. Ghi mỗi 10 mục để công sức luôn được giữ lại.
            if len(muc) % 10 == 0:
                ghi_so(so)
        ghi_so(so)
        print(f"  Vòng {v}: thêm {len(can_lam) - len(that_bai)} · còn thiếu {len(that_bai)}")
        can_lam = that_bai

    kiem_rut_bai_theo_doi(muc, nguon, so)

    # ── kiểm rút bài cho PMID đã xác minh nhưng quá hạn kiểm ────────────────
    can_kiem_rut = []
    for khoa, bg in muc.items():
        if bg.get("loai") != "pmid":
            continue
        if khoa not in nguon:
            continue
        if bg.get("da_rut") and "rut_va_thay" in bg:
            continue  # xem ghi chú cùng lý do ở kiem_rut_bai_theo_doi()
        t = _tuoi_ngay(bg.get("kiem_rut_luc"))
        if t is None or t > HAN_RUT_BAI_NGAY or (bg.get("da_rut") and "rut_va_thay" not in bg):
            can_kiem_rut.append(bg["gia_tri"])
    if can_kiem_rut:
        print(f"\n── Tra rút bài cho {len(can_kiem_rut)} PMID ──")
        kq = kiem_rut_bai(can_kiem_rut)
        bay_gio = dt.datetime.now().isoformat(timespec="seconds")
        chua_tra_duoc = 0
        # Gom lý do THẬT theo từng trạng thái. Trước 12/08/2026 chỗ này chỉ đếm rồi in
        # một câu duy nhất đổ cho "thiếu NCBI_EMAIL hoặc đang bật mock" — nhưng nhánh
        # này bắt CẢ 'unknown_fetch_error' (NCBI CHẶN IP, cần NCBI_API_KEY). Đo thật
        # trên máy Windows hôm đó: cấu hình ĐÚNG (mock tắt, có NCBI_EMAIL) mà vẫn ra
        # câu đó ⇒ bác sĩ bị đẩy đi sửa một cấu hình vốn không sai. Cùng lớp lỗi
        # "không biết bị báo thành có vấn đề" mà chính công cụ này sinh ra để chặn.
        ly_do_chua_tra = {}
        for pmid, info in kq.items():
            khoa = f"pmid:{pmid}"
            if khoa not in muc:
                continue
            trang_thai = (info or {}).get("status", "")

            # DANH SÁCH TRẠNG THÁI LÀ ĐÓNG — xem docstring check_retraction_status().
            # KHÔNG dùng kiểu "khác 'ok' thì coi là bị rút": lần viết đầu của hàm này
            # làm đúng vậy và biến 18 PMID lành thành "ĐÃ BỊ RÚT" chỉ vì máy thiếu
            # NCBI_EMAIL nên PubMed trả 'unknown_mock_or_no_email' (= KHÔNG BIẾT).
            # Đó chính là lỗi "cổng nói sai về dữ liệu đúng" — báo động giả về rút
            # bài còn tệ hơn không kiểm, vì nó khiến người ta mất tin vào cảnh báo thật.
            #
            # VÁ 14/09/2026 (phát hiện qua workflow kiểm tra toàn diện): bản trước
            # là BLACKLIST MỞ — chỉ loại trừ đúng 2 chuỗi "unknown_mock_or_no_email"/
            # "unknown_fetch_error". Một trạng thái LẠ (module RetractionChain thêm
            # loại lỗi mới, hoặc info thiếu hẳn khoá "status" ⇒ "") vẫn lọt xuống,
            # được ghi kiem_rut_luc/ghi_chu_rut coi như ĐÃ KIỂM XONG dù không khớp
            # nhánh if/elif nào bên dưới — đúng luật bất đối xứng bị ĐẢO NGƯỢC, trong
            # khi kiem_rut_lai_dich_danh() (khoảng dòng 541-550, cùng file) đã làm
            # ĐÚNG bằng whitelist đóng từ trước. Nay đổi sang WHITELIST: chỉ 4 trạng
            # thái đã biết ("ok"/"retracted"/"expression_of_concern"/"unresolved")
            # mới được coi là đã phân xử; mọi chuỗi khác (kể cả rỗng, kể cả mã lỗi
            # mới chưa từng đặt tên) đều rơi vào "chưa kiểm", không còn cần liệt kê
            # từng mã lỗi biết trước.
            TRANG_THAI_PMID_DA_BIET = ("ok", "retracted", "expression_of_concern", "unresolved")
            if trang_thai not in TRANG_THAI_PMID_DA_BIET:
                # KHÔNG ghi kiem_rut_luc: mục này vẫn phải tính là CHƯA kiểm.
                chua_tra_duoc += 1
                ly_do_chua_tra[trang_thai] = (info or {}).get("reason", "")
                continue

            if giu_phan_quyet_da_rut(muc[khoa], trang_thai, bay_gio, (info or {}).get("source") or "chain"):
                print(f"  ⚠ {pmid}: lượt này trả '{trang_thai}' nhưng sổ đang ĐÃ RÚT — GIỮ phán quyết (luật bất đối xứng).")
                continue
            muc[khoa]["kiem_rut_luc"] = bay_gio
            muc[khoa]["ghi_chu_rut"] = trang_thai
            if trang_thai == "retracted":
                muc[khoa]["da_rut"] = True
                muc[khoa]["rut_va_thay"] = bool((info or {}).get("retract_and_replace"))
                _gan_dau_hieu_thong_bao(muc[khoa], info)
                nhan = ("ĐÃ RÚT & ĐĂNG LẠI BẢN SỬA"
                        if (info or {}).get("retract_and_replace") else "ĐÃ BỊ RÚT")
                print(f"  🔴 {pmid}: {nhan}")
            elif trang_thai == "expression_of_concern":
                them = _dat_quan_ngai(muc[khoa], info)
                print(f"  🟠 {pmid}: có Expression of Concern — cần bác sĩ đọc lại{them}")
            elif trang_thai == "unresolved":
                # PubMed không trả bản ghi. Mâu thuẫn với việc đã xác minh tồn tại ở
                # trên => phải nói ra, không im lặng bỏ qua.
                muc[khoa]["nghi_ma"] = True
                print(f"  🟠 {pmid}: PubMed không trả bản ghi (nghi trích dẫn ma) — rà tay")

        if chua_tra_duoc:
            print(f"  ⚠ {chua_tra_duoc} PMID KHÔNG tra cứu rút bài được lần này — giữ "
                  f"nguyên trạng thái CHƯA kiểm, KHÔNG coi là sạch.")
            for tt, ly_do in ly_do_chua_tra.items():
                nhan = {
                    "unknown_mock_or_no_email":
                        "đang bật dữ liệu giả hoặc thiếu NCBI_EMAIL — sửa cấu hình ở "
                        "~/.ebm-secrets/medical-ebm-automation.env",
                    "unknown_fetch_error":
                        "gọi được nhưng không đọc được phản hồi (mạng cắt giữa chừng, "
                        "hoặc NCBI trả trang CHẶN)",
                }.get(tt, tt)
                print(f"     · {nhan}")
                if ly_do:
                    print(f"       lý do nguồn trả về: {ly_do}")
        if not kq:
            print("  ⚠ Không tra được lần này — các PMID này vẫn tính là CHƯA kiểm rút bài.")
        ghi_so(so)

    return bao_cao(nguon_pham_vi=set(nguon))


def _dinh_chinh_da_ky(khoa: str, bg: dict) -> bool:
    """Bác sĩ đã ký xem xét «bản đính chính bị rút» cho `khoa` với ĐÚNG tập thông báo hiện có? Dùng hàm của cổng
    verify_dashboard (nguồn chuẩn sync/skills/…); không nạp được / thiếu vân tay ⇒ False (fail-closed: vẫn báo đỏ)."""
    ids = sorted({str(x).strip().lower() for x in (bg.get("thong_bao_ids") or []) if str(x).strip()})
    if not ids:
        return False
    try:
        import importlib.util as _ilu
        duong = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "verify_dashboard.py"
        spec = _ilu.spec_from_file_location("_vd_sxmn_dc", duong)
        cong = _ilu.module_from_spec(spec)
        spec.loader.exec_module(cong)
        ban_ghi = {"khoa": khoa, "loai": bg.get("loai", ""), "gia_tri": bg.get("gia_tri", ""),
                   "tinh_trang": "retracted", "sua_loi_bi_rut": True, "thong_bao_ids": ids}
        return bool(cong._da_xem_xet_thong_bao_dinh_chinh(str(DASH / "a.html"), ban_ghi))
    except Exception:  # noqa: BLE001 — không đối chiếu được chữ ký ⇒ coi như chưa ký
        return False


def bao_cao(nguon_pham_vi: set[str] | None = None) -> int:
    if nguon_pham_vi is None and not SO.exists():
        # VÁ 26/09/2026 (phát hiện #28): sổ VẮNG (bản sao trần/Cloud không có EBM-Dashboards) ⇒ mã 3 «không đo
        # được», KHÔNG phải mã 1 «còn thiếu» — và càng không phải mã 2 «có nguồn rút bỏ hẳn».
        print(f"⚪ KHÔNG ĐO ĐƯỢC: chưa có sổ xác minh (thiếu {SO}) — đây là «chưa đo», KHÔNG phải "
              "«đã thấy bài bị rút» và cũng KHÔNG phải «đã kiểm là sạch».")
        print("[MA] KHONG_DO_DUOC")
        return 3
    so = doc_so()
    muc = so["muc"]
    khoas = sorted(nguon_pham_vi) if nguon_pham_vi is not None else sorted(muc)
    if not khoas:
        print("Sổ trống — chạy --quet trước.")
        return 1

    du, thieu, rut, luu_y = [], [], [], []
    chi_muc = _chi_muc_khoa(muc) if nguon_pham_vi is not None else None
    for khoa in khoas:
        if chi_muc is not None:
            # Vá 03/10/2026: phạm vi quét mang khoá CHUẨN; sổ có thể giữ bản ghi khoá viết hoa hoặc cặp trùng. Dương tính
            # ở BẤT KỲ biến thể là nhận (in đúng khoá của bản dương tính); một biến thể còn hạn là đủ cho cả định danh.
            cac = cac_khoa_trong_so(muc, khoa, chi_muc)
            if not cac:
                thieu.append((khoa, "chưa xác minh lần nào"))
                continue
            duong = [k for k in cac if muc[k].get("da_rut")]
            if duong:
                rut.append((duong[0], muc[duong[0]].get("ghi_chu_rut", "")))
                continue
            con_han = [k for k in cac if con_hieu_luc(muc[k])[0]]
            khoa = (con_han or cac)[0]
        bg = muc.get(khoa)
        if not bg:
            thieu.append((khoa, "chưa xác minh lần nào"))
            continue
        if bg.get("da_rut"):
            rut.append((khoa, bg.get("ghi_chu_rut", "")))
            continue
        if bg.get("quan_ngai"):
            luu_y.append((khoa, "Expression of Concern"))
        elif bg.get("nghi_ma"):
            luu_y.append((khoa, "PubMed không trả bản ghi — nghi trích dẫn ma"))
        con, ly_do = con_hieu_luc(bg)
        (du if con else thieu).append((khoa, ly_do))

    tong = len(khoas)
    print("\n" + "=" * 64)
    print("SỔ XÁC MINH NGUỒN — độ phủ")
    print("=" * 64)
    print(f"  Còn hiệu lực : {len(du)}/{tong} ({len(du) * 100 // max(tong, 1)}%)")
    print(f"  Chưa/hết hạn : {len(thieu)}")

    # VÁ 13/08/2026 — TÁCH LÝ DO, vì cách sửa NGƯỢC NHAU.
    # Trước đó mọi mục "chưa/hết hạn" đều dẫn tới một lời khuyên duy nhất: "chạy lại
    # thêm vòng". Đo thật hôm nay: 562/1146 mục hết hiệu lực, và CẢ 562 là PMID chưa
    # kiểm rút bài được vì NCBI đang chặn máy — chạy lại một trăm vòng cũng KHÔNG đổi
    # được gì. Đẩy bác sĩ đi làm một việc chắc chắn vô ích còn tệ hơn im lặng: nó tiêu
    # thời gian thật và làm mất niềm tin vào mọi lời khuyên khác của công cụ.
    if thieu:
        # VÁ 08/11/2026 — TÁCH «QUÁ HẠN kiểm rút bài» khỏi «CHƯA kiểm được rút bài». Bản cũ gộp hai nhóm dưới một lời khuyên
        # «thêm NCBI_API_KEY». Đo 08/11: 94 mục đều là lần kiểm «ok» đã quá 30 ngày (đã TỪNG kiểm được) — `--kiem-rut-lai`
        # sửa xong 94/94 không cần khoá. Khuyên khoá cho nhóm này là đúng lớp lỗi BH14: lời khuyên chắc chắn lệch đòn bẩy.
        qua_han_rut = [x for x in thieu if "kiểm rút bài đã" in x[1]]
        chua_rut = [x for x in thieu if "chưa kiểm rút bài" in x[1]]
        het_han = [x for x in thieu if "xác minh đã" in x[1]]
        # VÁ 14/11/2026 — TÁCH «bản ghi TRẦN chưa xác minh tồn tại» khỏi «lý do khác / xem tay». Đo 14/11: cả 80/80 mục
        # «[MA] CAN_XEM_TAY — không đọc được ngày xác minh» là bản ghi VẮNG hẳn `xac_minh_luc` (52 thẻ `(hub-only)` do
        # `--quet-ledger` tạo ngày 12–13/11 + 28 PMID `NC:<đề tài>` do cầu NC⇄LS tạo); thử xác minh mẫu cả hai nhóm đều
        # THÀNH CÔNG ngay. `--vong 3` không chạm tới (chỉ tái kiểm định danh gom từ dashboard) còn nhãn «xem tay» đẩy bác
        # sĩ đi rà tay một việc máy làm được — đúng lớp lỗi BH14 (lời khuyên lệch đòn bẩy). URL trần KHÔNG vào nhóm này vì
        # `--phu-mo-coi` chỉ phủ PMID/DOI.
        chua_ton_tai = [x for x in thieu if x[1] == LY_DO_CHUA_XAC_MINH_TON_TAI
                        and (muc.get(x[0]) or {}).get("loai") in ("pmid", "doi")]
        khac = [x for x in thieu
                if x not in chua_rut and x not in het_han and x not in qua_han_rut and x not in chua_ton_tai]
        print("\n  Vì sao hết hiệu lực — CÁCH SỬA KHÁC NHAU, đừng gộp:")
        if qua_han_rut:
            mo_coi_rut = sum(1 for k, _ in qua_han_rut if not (muc.get(k) or {}).get("cac_dashboard"))
            print(f"     • {len(qua_han_rut)} mục: QUÁ HẠN kiểm rút bài (lần kiểm thành công gần nhất đã quá "
                  f"{HAN_RUT_BAI_NGAY} ngày) — đã TỪNG kiểm được, chạy lại SẼ sửa được, không cần khoá API.")
            print("       → `--quet` tái kiểm mục đang được dashboard trích; `--phu-mo-coi` tái kiểm mục mồ côi"
                  + (f" ({mo_coi_rut} mục không dashboard nào trích)" if mo_coi_rut else "")
                  + "; hoặc `--kiem-rut-lai <định danh…>`.")
            print("       [MA] CAN_KIEM_RUT_LAI")
        if chua_rut:
            # ĐỔI 14/08/2026: lời khuyên cũ ("chạy lại KHÔNG sửa được, phải có NCBI_API_KEY")
            # nay SAI, vì kiểm rút bài đã đi qua chuỗi 3 tầng — nền Retraction Watch ngoại
            # tuyến và Europe PMC đều không cần khoá. Chỉ đường tới cách sửa THẬT SỰ có tác
            # dụng, đúng tinh thần BH14 (đừng khuyên việc chắc chắn vô ích).
            import importlib.util as _ilu_mea4
            _sp_mea4 = _ilu_mea4.spec_from_file_location("_bst_sxmn4", Path(__file__).resolve().parent / "ban_sao_tran.py")
            _bst_mea4 = _ilu_mea4.module_from_spec(_sp_mea4)
            _sp_mea4.loader.exec_module(_bst_mea4)
            nen_rw = ((_bst_mea4.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation"))
                      / "data" / "retraction_watch" / "retraction_watch.csv")
            print(f"     • {len(chua_rut)} mục: CHƯA kiểm được RÚT BÀI.")
            if not nen_rw.exists():
                print("       → CHƯA tải nền ngoại tuyến. Tải MỘT LẦN (không cần khoá API):")
                print("           python medical-ebm-automation/tools/tai_retraction_watch.py")
                print("         rồi chạy lại — SẼ sửa được, không phụ thuộc NCBI.")
                print("       [MA] CAN_TAI_RETRACTION_WATCH")
            else:
                print("       → Chạy lại thêm vòng CÓ THỂ sửa được (chuỗi 3 tầng: Retraction")
                print("         Watch ngoại tuyến → NCBI → Europe PMC). Phần còn sót là mục cả")
                print("         ba nguồn đều không kết luận được; thêm `NCBI_API_KEY` vào")
                print("         ~/.ebm-secrets/medical-ebm-automation.env sẽ mở lại tầng NCBI.")
                print("       [MA] CAN_NCBI_API_KEY")
        if het_han:
            print(f"     • {len(het_han)} mục: xác minh tồn tại đã quá {HAN_TON_TAI_NGAY} ngày.")
            print("       → Chạy lại thêm vòng SẼ sửa được.")
            print("       [MA] CAN_CHAY_THEM_VONG")
        if chua_ton_tai:
            nguon_goc: dict[str, int] = {}
            for k, _ in chua_ton_tai:
                ten_goc = _nguon_goc_ban_ghi(muc.get(k) or {})
                nguon_goc[ten_goc] = nguon_goc.get(ten_goc, 0) + 1
            chi_tiet = " · ".join(f"{n} {ten}" for ten, n in sorted(nguon_goc.items(), key=lambda x: (-x[1], x[0])))
            print(f"     • {len(chua_ton_tai)} mục: bản ghi TRẦN — {LY_DO_CHUA_XAC_MINH_TON_TAI} ({chi_tiet}).")
            print("       → Máy tự sửa được, không cần khoá API, KHÔNG phải việc xem tay: "
                  "`python3 tools/so_xac_minh_nguon.py --phu-mo-coi --vong 3` (phủ MỌI bản ghi trần PMID/DOI).")
            # Vá 14/11/2026 (rà #349): câu «`--vong 3` KHÔNG chạm tới nhóm này» từng in VÔ ĐIỀU KIỆN — sai với bản ghi trần
            # có liên kết dashboard: `--vong` gom định danh từ dashboard trên đĩa nên CÓ tái xác minh chúng. Chỉ nói «không
            # chạm tới» cho phần không liên kết dashboard nào (thẻ hub, đề tài NC, không liên kết).
            tu_dashboard = nguon_goc.get("dashboard", 0)
            ngoai_dashboard = len(chua_ton_tai) - tu_dashboard
            if ngoai_dashboard and tu_dashboard:
                print(f"         ({ngoai_dashboard} mục không liên kết dashboard nào: `--vong 3` KHÔNG chạm tới; "
                      f"{tu_dashboard} mục có liên kết dashboard: `--vong 3` cũng phủ được khi dashboard còn trên đĩa.)")
            elif ngoai_dashboard:
                print("         (`--vong 3` KHÔNG chạm tới nhóm này — không mục nào liên kết dashboard.)")
            else:
                print("         (Cả nhóm có liên kết dashboard: `--vong 3` cũng phủ được khi dashboard còn trên đĩa.)")
            print("         Lượt đầy đủ `chu_trinh_chung_cu.py` tự gọi `--phu-mo-coi` sau `--quet-ledger`. Không tra được "
                  "⇒ giữ CHƯA KIỂM, không bao giờ thành «còn hạn».")
            print("       [MA] CAN_PHU_MO_COI")
        if khac:
            # Liệt kê MỌI lý do kèm số đếm (vá 14/11/2026): bản cũ chỉ in lý do của mục ĐẦU TIÊN ⇒ một nhóm lẫn nhiều lý do
            # bị đọc thành một lý do duy nhất.
            ly_do_dem: dict[str, int] = {}
            for _k, ld in khac:
                ly_do_dem[ld or "(không rõ)"] = ly_do_dem.get(ld or "(không rõ)", 0) + 1
            print(f"     • {len(khac)} mục: lý do khác — cần xem tay:")
            for ld, n in sorted(ly_do_dem.items(), key=lambda x: (-x[1], x[0])):
                print(f"         – {n} mục: {ld}")
            print("       [MA] CAN_XEM_TAY")
    # Đếm RIÊNG hai mức: "rút bỏ hẳn" và "rút rồi ĐĂNG LẠI bản đã sửa". Gộp lại thì
    # một trích dẫn HỢP LỆ (bản đã sửa, thường cùng DOI/PMID) bị đọc thành "không được
    # dùng" — cảnh báo sai làm hỏng giá trị của cảnh báo đúng. Xem BH34.
    # CHỈ báo nguồn đang thực sự được MỘT dashboard nào đó trích. Bản ghi mồ côi
    # (đã gỡ khỏi mọi dashboard) không còn là việc phải xử lý — hiện nó lên như báo
    # động đỏ chỉ tạo nhiễu, và nhiễu dạy người ta bỏ qua màu đỏ. Vẫn giữ trong sổ để
    # không mất lịch sử.
    dang_dung = [(k, g) for k, g in rut if muc[k].get("cac_dashboard")]
    mo_coi = len(rut) - len(dang_dung)
    thay = [(k, g) for k, g in dang_dung if muc[k].get("rut_va_thay")]
    han = [(k, g) for k, g in dang_dung if not muc[k].get("rut_va_thay")]
    print(f"  ĐÃ BỊ RÚT    : {len(han)}"
          + (f"  ·  RÚT & ĐĂNG LẠI BẢN SỬA: {len(thay)}" if thay else "")
          + (f"  ·  {mo_coi} bản ghi cũ không còn dashboard nào trích" if mo_coi else ""))
    # VÁ 03/10/2026: «thông báo rút là BẢN ĐÍNH CHÍNH bị rút» mà bác sĩ ĐÃ KÝ xem xét (rut-bai-da-xem-xet.json, đúng vân
    # tay tập thông báo) từng bị in chung dưới «🔴 ĐÃ BỊ RÚT — không dùng kết luận» ⇒ báo động giả xui bỏ một guideline
    # hợp lệ (đo: CCS/CHFS 2025 của TienLuongSuyTim, bác sĩ ký 24/09, cổng PASS). Dòng ĐẾM «ĐÃ BỊ RÚT : N» ở trên GIỮ
    # NGUYÊN nghĩa cũ (tu_de_xuat_viec trừ số ca đính chính khỏi nó — đổi con số sẽ che một ca rút thật); chỉ tách
    # phần LIỆT KÊ. Nhận «đã ký» bằng ĐÚNG hàm của cổng verify_dashboard; không nạp được cổng ⇒ coi như CHƯA ký.
    that, dc_cho, dc_ky = [], [], []
    for khoa, gc in han:
        bg = muc[khoa]
        if not bg.get("sua_loi_bi_rut"):
            that.append((khoa, gc))
        elif _dinh_chinh_da_ky(khoa, bg):
            dc_ky.append((khoa, gc))
        else:
            dc_cho.append((khoa, gc))
    if that:
        print("\n  🔴 NGUỒN ĐÃ BỊ RÚT — không dùng kết luận của các bài này:")
        for khoa, gc in that:
            dash = ", ".join(muc[khoa].get("cac_dashboard", [])[:3])
            print(f"     • {khoa} [{gc}]  ← {dash}")
    if dc_cho:
        print("\n  🔴 CẦN BÁC SĨ XEM — thông báo rút là BẢN ĐÍNH CHÍNH bị rút, CHƯA ký xem xét (cổng vẫn chặn):")
        for khoa, gc in dc_cho:
            dash = ", ".join(muc[khoa].get("cac_dashboard", [])[:3])
            print(f"     • {khoa} [{gc}]  ← {dash}")
        print("     → python3 tools/mau_ky_rut_bai.py (dựng mẫu; CHỈ bác sĩ ký vào rut-bai-da-xem-xet.json)")
    if dc_ky:
        print("\n  ✅ BẢN ĐÍNH CHÍNH bị rút — bác sĩ ĐÃ KÝ xem xét (miễn trừ gắn đúng tập thông báo; trích dẫn vẫn dùng):")
        for khoa, _gc in dc_ky:
            dash = ", ".join(muc[khoa].get("cac_dashboard", [])[:3])
            print(f"     • {khoa}  ← {dash}")
    if thay:
        print("\n  🟠 RÚT & ĐĂNG LẠI BẢN ĐÃ SỬA — trích dẫn VẪN dùng được, nhưng số liệu")
        print("     phải lấy từ BẢN ĐÃ SỬA (thường cùng DOI/PMID), không phải bỏ mục đi:")
        for khoa, _gc in thay:
            dash = ", ".join(muc[khoa].get("cac_dashboard", [])[:3])
            tb = muc[khoa].get("thong_bao_rut_doi") or ""
            print(f"     • {khoa}" + (f"  (thông báo {tb})" if tb else "") + f"  ← {dash}")
    if luu_y:
        print("\n  🟠 CẦN BÁC SĨ ĐỌC LẠI (không phải rút bài, nhưng không bỏ qua được):")
        for khoa, gc in luu_y:
            dash = ", ".join(muc[khoa].get("cac_dashboard", [])[:2])
            print(f"     • {khoa} — {gc}  ← {dash}")
    if thieu:
        print(f"\n  Còn thiếu ({min(len(thieu), 10)} mục đầu):")
        for khoa, ly_do in thieu[:10]:
            print(f"     · {khoa} — {ly_do}")
        if len(thieu) > 10:
            print(f"     … và {len(thieu) - 10} mục nữa")
    print("\n  Sổ chỉ ghi nhận THÀNH CÔNG; mạng hỏng không bao giờ thành 'đã xác minh'.")
    print("  Đây KHÔNG thay cổng --online và không thay bác sĩ duyệt.")
    print("  Cần bác sĩ kiểm chứng.")

    # MÃ THOÁT THEO BA MỨC (vá 15/08/2026 — vòng lặp kiểm tra–hoàn thiện):
    # phần IN đã tách «rút bỏ hẳn» / «rút-và-thay» / «mồ côi» từ BH34, nhưng return
    # vẫn gộp `if rut: return 2` ⇒ một ca rút-và-thay ĐÃ phân xử xong trong gói
    # (verify_dashboard PASS) vẫn làm chu_trinh in «🔴 xử lý trước khi dùng» mãi mãi.
    # Chuông không tắt được dạy người ta bỏ chuông. Nay: đỏ (2) CHỈ khi có bài RÚT
    # BỎ HẲN đang được dashboard trích; rút-và-thay/mồ côi → mức chú ý (1) — thẩm
    # quyền chặn TỪNG GÓI vẫn thuộc verify_dashboard (nó mới biết gói đã khai đủ chưa).
    if han:
        return 2
    if thay or thieu:
        return 1
    return 0



def quet_ledger_hub(vong: int = 1) -> None:
    """Quét RÚT BÀI cho định danh CHỈ-CÓ-TRONG-HUB — lựa chọn A bác sĩ duyệt 15/08/2026.

    Vì sao: quét theo-dashboard không chạm được ~240 thẻ hub tích luỹ nhiều tháng
    mà dashboard gốc không còn trên đĩa ⇒ chúng vĩnh viễn KHÔNG BIẾT dù mạng tốt.
    Chế độ này đọc thẳng EBM_MASTER, gom pmid/doi chưa có phán quyết còn hạn,
    hỏi chuỗi 3 tầng (PMID, lô 50) + tầng Crossref (DOI) rồi ghi sổ — CHỈ ghi
    THÀNH CÔNG, thất bại giữ nguyên KHÔNG BIẾT (bất biến của sổ).
    """
    from datetime import datetime as _dt, timedelta as _td
    import importlib.util as _ilu_qlh
    _sp_qlh = _ilu_qlh.spec_from_file_location(
        "_bst_sxmn_qlh", Path(__file__).resolve().parent / "ban_sao_tran.py")
    _bst_qlh = _ilu_qlh.module_from_spec(_sp_qlh)
    _sp_qlh.loader.exec_module(_bst_qlh)
    # VÁ 08/09/2026: EBM_MASTER là gốc dữ liệu ngoài git (không bao giờ có trên
    # checkout git-only) — trước đây đọc thẳng gây FileNotFoundError thô. Nay báo
    # ⚪ rõ ràng thay vì crash, đúng bất biến "không kiểm được ≠ có vấn đề" của
    # chính sổ này.
    hub_json = _bst_qlh.duong_goc("EBM_MASTER", REPO)
    if hub_json is None or not (hub_json / "EBM_MASTER.json").exists():
        print("⚪ Không tìm thấy EBM_MASTER/EBM_MASTER.json trên máy này — bỏ qua "
              "quét ledger hub (đây là 'chưa kiểm được', KHÔNG phải 'không có gì').")
        return
    hub = json.loads((hub_json / "EBM_MASTER.json").read_text(encoding="utf-8"))
    so = doc_so()
    muc = so.setdefault("muc", {})
    bay_gio = _dt.now().isoformat(timespec="seconds")
    han = (_dt.now() - _td(days=30)).isoformat()

    can_pmid, can_doi = [], []
    for c in hub.get("evidence_cards", []):
        src = c.get("source") or {}
        pm, doi = src.get("pmid"), (src.get("doi") or "").lower()
        if pm:
            bg = muc.get(f"pmid:{pm}")
            # Bản ghi ĐÃ RÚT là phán quyết vĩnh viễn — lượt hub không hỏi lại (hỏi lại chỉ có thể ra «ok»/EoC vốn không được
            # phép đè nó, mà còn kéo PMID này qua mọi vòng vì `kiem_rut_luc` không bao giờ được làm mới). Tái kiểm có chủ
            # đích: `--kiem-rut-lai`.
            if bg and bg.get("da_rut"):
                continue
            if not (bg and bg.get("ghi_chu_rut") and (bg.get("kiem_rut_luc") or "") > han):
                can_pmid.append(str(pm))
        elif doi:
            # Vá 03/10/2026: hub ghi DOI chữ thường, sổ có thể giữ khoá viết hoa ⇒ xét MỌI biến thể.
            cac_k = cac_khoa_trong_so(muc, f"doi:{doi}")
            if any(muc[k].get("da_rut") for k in cac_k):
                continue  # như PMID ở trên: phán quyết rút không hỏi lại trong lượt hub
            if not any(muc[k].get("ghi_chu_rut") and (muc[k].get("kiem_rut_luc") or "") > han for k in cac_k):
                can_doi.append(doi)
    can_pmid, can_doi = sorted(set(can_pmid)), sorted(set(can_doi))
    # Vá 30/11/2026: DOI mà sổ ghi PMID PubMed xác nhận (Crossref 404) đi chuỗi 3 tầng của PMID, không hỏi Crossref.
    cap_pm = []
    for d in list(can_doi):
        pm = [(k, pmid_xac_minh_cua_doi(muc[k])) for k in cac_khoa_trong_so(muc, f"doi:{d}")
              if pmid_xac_minh_cua_doi(muc[k])]
        if pm:
            cap_pm.extend(pm)
            can_doi.remove(d)
    print(f"HUB: cần kiểm {len(can_pmid)} PMID + {len(can_doi)} DOI + {len(cap_pm)} DOI qua PMID "
          f"(chưa có phán quyết còn hạn)")
    khoa_truoc = set(muc)  # để cuối lượt đếm bản ghi TRẦN mới tạo (vá 14/11/2026)

    sys.path.insert(0, str(_bst_qlh.duong_goc("medical-ebm-automation", REPO)
                           or (REPO / "medical-ebm-automation")))
    from app.sources.retraction_chain import RetractionChain  # noqa: PLC0415
    from app.sources.crossref_retraction import CrossrefRetraction  # noqa: PLC0415
    chain, cr = RetractionChain(), CrossrefRetraction()
    ghi = 0
    for _v in range(max(1, vong)):
        for i in range(0, len(can_pmid), 50):
            lo = can_pmid[i:i + 50]
            try:
                kq = chain.check(lo)
            except Exception as exc:  # noqa: BLE001
                print(f"  lô PMID {i//50+1}: lỗi {type(exc).__name__} — giữ KHÔNG BIẾT")
                continue
            for p, v in kq.items():
                tt = v.get("status", "")
                if tt == "ok" or tt in ("retracted", "expression_of_concern"):
                    k = f"pmid:{p}"
                    bg = muc.setdefault(k, {"loai": "pmid", "gia_tri": p,
                                            "cac_dashboard": ["(hub-only)"]})
                    if giu_phan_quyet_da_rut(bg, tt, bay_gio, v.get("source") or "chain"):
                        continue  # luật bất đối xứng: «ok»/EoC không hạ phán quyết rút cũ
                    bg["ghi_chu_rut"] = tt
                    bg["kiem_rut_luc"] = bay_gio
                    bg["nguon_xac_minh"] = v.get("source") or "chain"
                    if tt == "retracted":
                        bg["da_rut"] = True
                        if v.get("retract_and_replace"):
                            bg["rut_va_thay"] = True
                        _gan_dau_hieu_thong_bao(bg, v)
                    elif tt != "ok":  # EoC CHƯA phải rút: cờ dính «quan ngại», như ba nhánh ghi kia (24/12/2026)
                        _dat_quan_ngai(bg, v)
                    ghi += 1
        if cap_pm:
            ghi_pm, _chua_pm = kiem_rut_doi_qua_pmid(muc, cap_pm, bay_gio)
            ghi += ghi_pm
            cap_pm = [(k, p) for k, p in cap_pm if not (muc[k].get("kiem_rut_luc") or "") > han]
        for i in range(0, len(can_doi), 20):
            lo = can_doi[i:i + 20]
            try:
                kq = cr.check(lo)
            except Exception as exc:  # noqa: BLE001
                print(f"  lô DOI {i//20+1}: lỗi {type(exc).__name__} — giữ KHÔNG BIẾT")
                continue
            for d, v in (kq or {}).items():
                tt = (v or {}).get("status", "")
                if tt == "ok" or tt in ("retracted", "expression_of_concern"):
                    for k in (cac_khoa_trong_so(muc, f"doi:{d}") or [chuan_hoa_khoa(f"doi:{d}")]):
                        bg = muc.setdefault(k, {"loai": "doi", "gia_tri": d,
                                                "cac_dashboard": ["(hub-only)"]})
                        if giu_phan_quyet_da_rut(bg, tt, bay_gio, "crossref"):
                            continue  # luật bất đối xứng: «ok»/EoC không hạ phán quyết rút cũ
                        bg["ghi_chu_rut"] = tt
                        bg["kiem_rut_luc"] = bay_gio
                        bg["nguon_xac_minh"] = "crossref"
                        if tt == "retracted":
                            bg["da_rut"] = True
                            if v.get("retract_and_replace"):
                                bg["rut_va_thay"] = True
                            _gan_dau_hieu_thong_bao(bg, v)
                        elif tt != "ok":
                            _dat_quan_ngai(bg, v)
                        ghi += 1
        # các mục đã ghi thành công sẽ bị lọc ở vòng kế nhờ điều kiện còn-hạn
        can_pmid = [p for p in can_pmid
                    if not ((muc.get(f"pmid:{p}") or {}).get("kiem_rut_luc") or "") > han]
        can_doi = [d for d in can_doi
                   if not any((muc[k].get("kiem_rut_luc") or "") > han for k in cac_khoa_trong_so(muc, f"doi:{d}"))]
    ghi_so(so)
    print(f"✓ ghi {ghi} phán quyết vào sổ · còn KHÔNG BIẾT: {len(can_pmid)} PMID + {len(can_doi)} DOI"
          f" + {len(cap_pm)} DOI qua PMID")
    # Lượt này chỉ kiểm RÚT BÀI: định danh hub chưa có trong sổ được tạo dưới dạng bản ghi TRẦN (chưa xác minh tồn tại) ⇒
    # chưa hiệu lực cho tới khi `--phu-mo-coi` chạy. Đo 14/11/2026: 52 bản ghi như vậy (12–13/11) đứng ở «xem tay» vì không
    # lượt nào phủ mồ côi sau `--quet-ledger` chạy lẻ. Nói ra ngay tại đây thay vì để báo cáo sau gọi sai tên.
    # Vá 14/11/2026 (rà #349): KHÔNG đếm bản ghi DƯƠNG TÍNH (`da_rut`) — `--phu-mo-coi` cố ý bỏ qua chúng và `--bao-cao`
    # xếp chúng vào «ĐÃ BỊ RÚT», nên nhắc «chạy --phu-mo-coi để hội tụ» cho chúng là lời khuyên không đổi được gì (BH14).
    moi_tran = [k for k in muc
                if k not in khoa_truoc and _vang_ngay_xac_minh(muc[k]) and not muc[k].get("da_rut")]
    if moi_tran:
        print(f"ℹ {len(moi_tran)} bản ghi hub MỚI chưa xác minh tồn tại — chạy tiếp "
              "`python3 tools/so_xac_minh_nguon.py --phu-mo-coi --vong 3` để sổ hội tụ (chưa phủ thì chúng tính là hết hiệu lực).")

def ban_ghi_phan_quyet_tron(muc: dict) -> list[str]:
    """Khoá các bản ghi TRỘN: `da_rut=True` mà `ghi_chu_rut` không phải phán quyết dương tính (sổ cũ bị lượt «ok» ghi đè)."""
    return sorted(k for k, bg in muc.items()
                  if isinstance(bg, dict) and bg.get("da_rut")
                  and bg.get("ghi_chu_rut") not in TRANG_THAI_PHAN_QUYET_DA_RUT)


def sua_phan_quyet_tron(ap_dung: bool = False) -> int:
    """Khôi phục bản ghi TRỘN về phán quyết rút — CHẠY KHÔ mặc định, `ap_dung=True` mới ghi (thêm 30/11/2026).

    Chỉ làm đúng một việc mà luật bất đối xứng đòi: `ghi_chu_rut` của bản ghi `da_rut` về 'retracted'. Giá trị cũ không bị
    xoá — chuyển sang `kiem_khong_xac_nhan` (cùng khuôn `giu_phan_quyet_da_rut` ghi từ nay). `kiem_rut_luc` GIỮ NGUYÊN: mốc
    kiểm của phán quyết rút gốc đã bị lượt «ok» ghi đè, không đoán lại. Không đụng `da_rut`, `rut_va_thay`, thông báo hay
    liên kết dashboard; ghi qua `ghi_so` (khoá + gộp + nguyên tử). Mã: 0 không có bản ghi trộn / đã sửa · 1 còn bản ghi
    trộn (chạy khô)."""
    so = doc_so()
    muc = so["muc"]
    tron = ban_ghi_phan_quyet_tron(muc)
    if not tron:
        print("✓ Không có bản ghi trộn (da_rut mà ghi_chu_rut không dương tính).")
        return 0
    bay_gio = dt.datetime.now().isoformat(timespec="seconds")
    for k in tron:
        bg = muc[k]
        print(f"  {'↻' if ap_dung else '·'} {k}: ghi_chu_rut={bg.get('ghi_chu_rut')!r} → 'retracted' "
              f"(kiem_rut_luc={bg.get('kiem_rut_luc')!r} giữ nguyên)")
        if not ap_dung:
            continue
        if bg.get("ghi_chu_rut") is not None:
            bg["kiem_khong_xac_nhan"] = {"luc": bg.get("kiem_rut_luc"), "ket_qua": bg.get("ghi_chu_rut"),
                                         "nguon": bg.get("nguon_xac_minh") or ""}
        bg["ghi_chu_rut"] = "retracted"
        bg["phuc_hoi_phan_quyet_luc"] = bay_gio
    if not ap_dung:
        print(f"Chạy khô: {len(tron)} bản ghi trộn. Thêm --ap-dung để ghi.")
        return 1
    ghi_so(so)
    print(f"Đã khôi phục {len(tron)} bản ghi. Chạy lại verify_dashboard cho các dashboard liên quan.")
    return 0


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Sổ xác minh nguồn — tích luỹ qua nhiều vòng")
    ap.add_argument("--quet", nargs="*", help="dashboard cần xác minh (mặc định: tất cả)")
    ap.add_argument("--vong", type=int, default=2,
                    help="số vòng thử lại cho mạng chập chờn (mặc định 2)")
    ap.add_argument("--bao-cao", action="store_true", help="chỉ in độ phủ, không gọi mạng")
    ap.add_argument("--quet-ledger", action="store_true",
                    help="quét rút bài cho định danh CHỈ-CÓ-TRONG-HUB (lựa chọn A, 15/08)")
    ap.add_argument("--phu-mo-coi", action="store_true",
                    help="xác minh nhóm bản ghi MỒ CÔI DASHBOARD (do cầu NC⇄LS/hub tạo "
                         "trần, không có ngày xác minh — 255 mục đo 16/08): --quet chỉ "
                         "tái kiểm định danh gom từ dashboard nên nhóm này đọng vĩnh viễn.")
    ap.add_argument("--kiem-rut-lai", nargs="+", metavar="ID",
                    help="tái kiểm rút bài ĐÍCH DANH (pmid:XXX hoặc DOI) — cho bản ghi "
                         "MỒ CÔI mà --quet không bao giờ chạm tới (định danh chỉ xuất "
                         "hiện ở trường phụ như replacesPmid). Luật bất đối xứng giữ "
                         "nguyên: KHÔNG bao giờ xoá dương tính cũ.")
    ap.add_argument("--kiem-rut-bang", nargs="+", metavar="TEP",
                    help="ghi đủ dấu kiểm rút bài cho PMID/DOI của CHÍNH các bảng này (chỉ nguồn đang thiếu/quá hạn dấu; "
                         "bộ năm tự gọi trước cổng). Mã 0 đủ · 1 còn thiếu · 2 có bài bị rút · 3 không đo được.")
    ap.add_argument("--sua-phan-quyet-tron", action="store_true",
                    help="khôi phục bản ghi da_rut bị lượt «ok» ghi đè ghi_chu_rut về 'retracted' (chạy khô mặc định)")
    ap.add_argument("--ap-dung", action="store_true", help="dùng với --sua-phan-quyet-tron: ghi thật vào sổ")
    ap.add_argument("--cuu-so-hong", action="store_true",
                    help="CHỈ cho sổ HỎNG: giữ nguyên bản hỏng (.hong-<thời điểm>.json) rồi cứu các dương tính "
                         "rút bài bằng regex vào sổ mới. Không bao giờ tự chạy.")
    a = ap.parse_args()

    try:
        if a.cuu_so_hong:
            return cuu_so_hong()
        return _chay_lenh(a)
    except SoHongLoi as e:
        # KHÔNG bắt đầu sổ mới, KHÔNG ghi gì: ghi đè lúc này là xoá vĩnh viễn dương tính rút bài đã tích luỹ.
        print(f"⛔ {e}", file=sys.stderr)
        print("[MA] SO_HONG — không ghi gì vào sổ.", file=sys.stderr)
        return 2
    except SoDangKhoaLoi as e:
        # Vá 14/11/2026: tiến trình khác giữ khoá ghi quá hạn ⇒ lượt này không ghi gì. Mã 3 = không ghi/đo được — KHÔNG
        # phải «còn thiếu» (1) hay sạch (0). Lượt đã thấy dương tính rút bài/EoC mà chưa vào sổ ⇒ mã 2 + «[MA]
        # DUONG_TINH_CHUA_VAO_SO» kèm danh sách (thẩm định #355: trước đó dương tính mới mất im lặng dưới ⚪ «khoá bận»).
        return in_loi_khoa(e)


def _chay_lenh(a) -> int:
    """Thân lệnh CLI — tách khỏi main() để mọi đường ĐỌC/GHI sổ cùng đi qua một rào `SoHongLoi`."""
    if getattr(a, "sua_phan_quyet_tron", False):
        return sua_phan_quyet_tron(bool(getattr(a, "ap_dung", False)))
    if a.phu_mo_coi:
        vd = _nap_verify_dashboard()
        so = doc_so()
        muc = so["muc"]
        het_hieu_luc = [k for k, bg in muc.items()
                        if not bg.get("da_rut") and not con_hieu_luc(bg)[0]
                        and bg.get("loai") in ("pmid", "doi")]
        # VÁ 08/11/2026: chỉ xác minh lại TỒN TẠI khi phần tồn tại thật sự quá hạn. Đo 08/11: 94 bản ghi mồ côi chỉ quá hạn
        # KIỂM RÚT BÀI (lần kiểm «ok» > 30 ngày) — bản cũ xác minh lại tồn tại cả 94 («+94 xác minh») rồi chỉ kiểm rút bài
        # cho PMID CHƯA TỪNG kiểm ⇒ cả 94 vẫn quá hạn, `--bao-cao` lại khuyên NCBI_API_KEY. Chạy `--kiem-rut-lai` cho đúng
        # 94 định danh ⇒ 94/94 «ok», không cần khoá.
        can = [k for k in het_hieu_luc if _can_xac_minh_ton_tai(muc[k])]
        print(f"Phủ mồ côi: {len(het_hieu_luc)} bản ghi hết hiệu lực — {len(can)} cần xác minh lại tồn tại, "
              f"{len(het_hieu_luc) - len(can)} chỉ thiếu/quá hạn kiểm rút bài.")
        thanh = 0
        for v in range(1, max(1, a.vong) + 1):
            if not can:
                break
            print(f"── Vòng {v}/{a.vong} — còn {len(can)} ──")
            con_lai = []
            for khoa in can:
                # URL từng nhận qua trang đích Crossref của DOI cùng mục (30/11/2026): xác minh lại bằng CHÍNH DOI đó.
                dtd = muc[khoa].get("doi_trang_dich")
                bg_moi = xac_minh_mot(khoa, vd, {dtd}) if dtd else xac_minh_mot(khoa, vd)
                if bg_moi is None:
                    con_lai.append(khoa)
                    continue
                # GIỮ liên kết cũ (NC:*/dashboard) — xác minh không được xoá dấu chân
                bg_moi["cac_dashboard"] = muc[khoa].get("cac_dashboard", [])
                # GIỮ phán quyết rút bài đã có (vá 27/09/2026): xac_minh_mot chỉ xác minh TỒN TẠI; thay nguyên bản ghi làm
                # mất `kiem_rut_luc`/`ghi_chu_rut` mà `--quet-ledger` vừa ghi cho DOI chỉ-có-trong-hub ⇒ mục quay về «chưa
                # kiểm rút bài lần nào» (đo 27/09: 10 DOI) và sổ không bao giờ hội tụ. PMID được kiểm lại ngay bên dưới,
                # DOI thì không. Mục dương tính (`da_rut`) không bao giờ vào nhánh này.
                for truong in ("kiem_rut_luc", "ghi_chu_rut"):
                    if truong in muc[khoa] and truong not in bg_moi:
                        bg_moi[truong] = muc[khoa][truong]
                muc[khoa] = bg_moi
                thanh += 1
                if thanh % 25 == 0:
                    ghi_so(so)
                    print(f"  … {thanh} đã xác minh (đã ghi sổ giữa chừng)")
            can = con_lai
        ghi_so(so)
        # Kiểm rút bài cho MỌI PMID/DOI hết hiệu lực mà tồn tại nay còn hạn và kiểm rút bài vắng HOẶC quá hạn — qua đúng
        # `kiem_rut_lai_dich_danh` (whitelist trạng thái đóng, luật bất đối xứng: không bao giờ xoá dương tính cũ). Bản cũ
        # chỉ kiểm PMID chưa từng kiểm ⇒ bản ghi «ok» quá hạn và mọi DOI kẹt «quá hạn» vĩnh viễn ở nhánh này.
        ids_rut = [k for k in het_hieu_luc if k in muc and _can_kiem_rut(muc[k])]
        if ids_rut:
            print(f"Kiểm rút bài cho {len(ids_rut)} định danh thiếu/quá hạn kiểm rút bài…")
            kiem_rut_lai_dich_danh(ids_rut)
        print(f"Xong: +{thanh} xác minh tồn tại · {len(can)} chưa tra được tồn tại (giữ CHƯA KIỂM) · "
              f"{len(ids_rut)} định danh đã đưa đi kiểm rút bài. Chạy --bao-cao xem độ phủ mới.")
        return 0
    if a.kiem_rut_lai:
        return kiem_rut_lai_dich_danh(a.kiem_rut_lai)
    if getattr(a, "kiem_rut_bang", None):
        return kiem_rut_bang([Path(p) for p in a.kiem_rut_bang], a.vong)
    if a.quet_ledger:
        quet_ledger_hub(a.vong)
        return 0
    if a.bao_cao and a.quet is None:
        return bao_cao()

    mau = a.quet if a.quet else [str(DASH / "WebDashboard_*.html")]
    files: list[Path] = []
    for m in mau:
        files.extend(Path(p) for p in glob.glob(m))
    files = sorted({f.resolve() for f in files if f.exists()})
    if not files:
        # VÁ 26/09/2026 (phát hiện #28): trước đây `return 2` — trùng mã «có nguồn ĐÃ BỊ RÚT» nên chu_trinh_chung_cu
        # kéo còi «🔴 CÓ NGUỒN RÚT BỎ HẲN» trên bản sao trần chỉ vì thiếu dashboard. Mã 2 nay chỉ còn nghĩa rút
        # bài (hoặc sổ hỏng, có dòng «[MA] SO_HONG»); «không đo được» là mã 3.
        print("⚪ KHÔNG ĐO ĐƯỢC: Không thấy dashboard nào khớp (thiếu EBM-Dashboards/?) — không nguồn nào được "
              "đọc; KHÔNG phải «đã thấy bài bị rút», cũng KHÔNG phải «đã kiểm là sạch».", file=sys.stderr)
        print("[MA] KHONG_DO_DUOC", file=sys.stderr)
        return 3
    return lenh_quet(files, max(1, a.vong))


if __name__ == "__main__":
    raise SystemExit(main())
