#!/usr/bin/env python3
"""TÊN TỆP TIẾNG VIỆT MÀ ONEDRIVE TRÊN MAC NHẦM LÀ MỘT (23/12/2026).

Bác sĩ 23/12/2026 (kèm ảnh hộp thoại «A File Can't Be Synced — Another file in the same location has the same name or has different
capitalization»), nguyên văn: «Lại phát sinh lỗi đồng bộ Endnote như trước đây».

NGUYÊN NHÂN (tái hiện được bằng thư viện của macOS)
  OneDrive xếp tên trong một thư mục bằng `CFStringCompare` với hai cờ «không phân biệt hoa thường» và «nonliteral». Với hai tên khác
  nhau đầu tiên ở một chữ mà tên này là chữ gốc trơn và NGAY SAU là một chữ có dấu («lo·ãng», «Thu·ốc»), còn tên kia có dấu đúng ở chữ
  đó («l·ớn», «Th·ừa»), phép so trả «đứng sau» cho CẢ HAI chiều. Không tên nào đứng trước tên nào ⇒ OneDrive coi là cùng tên. Hai tệp như
  vậy cùng được thêm mới trong một mẻ ⇒ `FoundSameNamesUnderFolder` ⇒ `disconnectDrive` ⇒ hộp thoại và ngừng đồng bộ TOÀN BỘ OneDrive.
  Luật ở `cho_nham` khớp thư viện của macOS trên 681.764/681.764 cặp tên thật (0 lệch); test đối chiếu lại khi chạy trên Mac.
  Hai tên đã nằm sẵn trên đám mây thì sửa nội dung không gây lỗi (đo 23/12: 23 cặp trong OneDrive, chỉ cặp mới thêm làm nó dừng).

DÙNG
  python3 tools/ten_tep_onedrive.py <thư mục>     # CHỈ ĐỌC: liệt kê cặp tên dễ nhầm trong từng thư mục. Mã 1 = có cặp
  `xuat_obsidian.py` gọi `tach_ten` khi đặt tên và `cap_de_nham` trước khi tạo tệp; `obsidian_suc_khoe.py kiem` báo cặp đang chờ lên.
Không đổi tên, không ghi, không xoá gì.
"""
from __future__ import annotations

import os
import sys
import unicodedata
from pathlib import Path

DAU_TACH = " · "
TIEN_TO = "Chủ đề" + DAU_TACH          # khi hai tên khác nhau ngay ở từ đầu tiên
VONG_TOI_DA = 20


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def _nfd(s: str) -> str:
    return unicodedata.normalize("NFD", s)


def _tron_truoc_dau(s: str, i: int) -> str:
    """Chữ thứ `i` của `s` ở dạng tách dấu khi NGAY SAU nó là một chữ có dấu; không phải ⇒ rỗng."""
    return _nfd(s[i]).casefold() if i + 1 < len(s) and _nfd(s[i + 1]) != s[i + 1] else ""


def cho_nham(a: str, b: str) -> tuple | None:
    """(vị trí khác nhau đầu tiên, tên mang chữ trơn: 0 = `a`, 1 = `b`) khi macOS không xếp được thứ tự hai tên; phân biệt được ⇒ None."""
    a, b = _nfc(a), _nfc(b)
    i = 0
    while i < len(a) and i < len(b) and (a[i] == b[i] or a[i].casefold() == b[i].casefold()):
        i += 1
    if i >= len(a) or i >= len(b):
        return None
    for thu_tu, (s, t) in enumerate(((a, b), (b, a))):
        x, y = _tron_truoc_dau(s, i), _nfd(t[i]).casefold()
        if x and len(x) < len(y) and y.startswith(x):
            return i, thu_tu
    return None


def de_nham(a: str, b: str) -> bool:
    return cho_nham(a, b) is not None


def cap_de_nham(ten) -> list:
    """[(tên mang chữ trơn, tên có dấu, vị trí)] trong một thư mục, xếp theo tên. Nhóm theo phần đầu chung nên thư mục nghìn tệp vẫn nhanh."""
    ds = sorted({_nfc(t) for t in ten})
    tron: dict = {}
    for s in ds:
        gap = s.casefold() if len(s.casefold()) == len(s) else "".join(c.casefold()[:1] for c in s)
        for i in range(len(s)):
            x = _tron_truoc_dau(s, i)
            if x:
                tron.setdefault((gap[:i], x), []).append(s)
    ra = set()
    for t in ds:
        gap = t.casefold() if len(t.casefold()) == len(t) else "".join(c.casefold()[:1] for c in t)
        for i, c in enumerate(t):
            y = _nfd(c).casefold()
            for n in range(1, len(y)):
                for s in tron.get((gap[:i], y[:n]), ()):
                    k = cho_nham(s, t)
                    if k is not None:
                        ra.add((s, t, k[0]) if k[1] == 0 else (t, s, k[0]))
    return sorted(ra)


def tach(ten: str, vi_tri: int) -> str:
    """Tên mới phân biệt được: chèn « · » trước từ chứa ký tự `vi_tri`; từ đó đứng đầu tên hoặc ngay sau một dấu câu ⇒ thêm «Chủ đề · »."""
    ten = _nfc(ten)
    dau = ten.rfind(" ", 0, vi_tri)
    return ten[:dau] + DAU_TACH + ten[dau + 1:] if dau > 0 and ten[dau - 1].isalnum() else TIEN_TO + ten


def tach_ten(ten_theo_ma: dict, da_co=(), da_dung=()) -> dict:
    """{mã: tên} không còn cặp dễ nhầm. `da_co`: tên đang có trên đĩa ⇒ giữ nguyên, đổi tên bên kia; cả hai đều đã có ⇒ để yên (đã lên đám
    mây, đổi tên lại thành xoá + tạo). Chưa bên nào có ⇒ đổi tên mang chữ trơn. `da_dung`: tên không được trùng. Tất định, không phụ
    thuộc thứ tự đầu vào; gọi lại với kết quả đã ghi cho cùng kết quả."""
    ra = {ma: _nfc(t) for ma, t in ten_theo_ma.items()}
    giu = {_nfc(t) for t in da_co}
    cam = {_nfc(t).casefold() for t in da_dung}
    for _ in range(VONG_TOI_DA):
        doi: dict = {}
        for tron, dau, i in cap_de_nham(list(ra.values()) + list(giu)):
            if tron in giu and dau in giu:
                continue
            ten = dau if tron in giu else tron
            doi.setdefault(ten, tach(ten, i))
        doi = {cu: moi for cu, moi in doi.items() if cu in set(ra.values())}
        if not doi:
            break
        co = {t.casefold() for t in ra.values()} | cam
        for ma, t in sorted(ra.items()):
            if t in doi:
                moi = doi[t] if doi[t].casefold() not in co else TIEN_TO + t
                co.add(moi.casefold())
                ra[ma] = moi
    return ra


def quet(goc: Path) -> list:
    """[(thư mục tương đối, tên a, tên b)] của mọi thư mục dưới `goc`. Không theo liên kết tượng trưng."""
    ra = []
    for d, thu_muc, tep in os.walk(goc):
        thu_muc[:] = sorted(t for t in thu_muc if t != ".git")
        for a, b, _ in cap_de_nham(thu_muc + tep):
            ra.append((os.path.relpath(d, goc).replace(os.sep, "/"), a, b))
    return ra


def main(argv: list | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0].startswith("-") or not Path(argv[0]).expanduser().is_dir():
        print("Dùng: python3 tools/ten_tep_onedrive.py <thư mục>", file=sys.stderr)
        return 2
    kq = quet(Path(argv[0]).expanduser())
    if not kq:
        print("🟢 Không có cặp tên nào OneDrive trên Mac nhầm là một.")
        return 0
    print("🟠 %d cặp tên OneDrive trên Mac nhầm là một (chỉ gây dừng đồng bộ khi cả hai cùng là tệp MỚI thêm):" % len(kq))
    for d, a, b in kq:
        print("  • %s\n      %s\n      %s" % (d, a, b))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
