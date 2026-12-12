# -*- coding: utf-8 -*-
"""Phép xét «đích có rời máy không» DÙNG CHUNG cho bộ chặn mạng của bộ test kết nối (KN-11, 12/12/2026).

Một nguồn duy nhất cho hai nơi: `tools/conftest.py` (bộ chặn trong tiến trình pytest) và `sitecustomize.py` cùng thư mục
(bộ chặn trong TIẾN TRÌNH CON Python do test sinh ra). Trước đó mỗi nơi tự viết một bản — sửa một bên quên bên kia ⇒ hai
bộ chặn hiểu «nội bộ» khác nhau. Không import gì ngoài thư viện chuẩn; chạy macOS lẫn Windows. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ipaddress


def ten_may_noi_bo(host) -> bool:
    """Tên/địa chỉ KHÔNG rời máy: None/"" (địa chỉ cục bộ), «localhost»/«*.localhost», IP loopback (127/8, ::1, IPv4 ánh
    xạ ::ffff:127.x). Tên kiểu «127.0.0.1.nip.io» là tên miền thật ⇒ KHÔNG nội bộ (không so tiền tố chuỗi)."""
    if host is None:
        return True
    if isinstance(host, (bytes, bytearray)):
        host = bytes(host).decode("ascii", "replace")
    h = str(host).strip().strip("[]").lower().split("%", 1)[0]
    if h in ("", "localhost") or h.endswith(".localhost"):
        return True
    try:
        ip = ipaddress.ip_address(h)
    except ValueError:
        return False
    if ip.is_loopback:
        return True
    anh_xa = getattr(ip, "ipv4_mapped", None)
    return bool(anh_xa is not None and anh_xa.is_loopback)


def dich_noi_bo(dich) -> bool:
    """Đích của connect/create_connection: chuỗi/bytes = socket AF_UNIX (cục bộ); bộ (host, cổng, …) ⇒ xét host."""
    if isinstance(dich, (str, bytes, bytearray)):
        return True
    if not isinstance(dich, tuple) or not dich:
        return False
    return ten_may_noi_bo(dich[0])
