# -*- coding: utf-8 -*-
"""Bộ chặn mạng cho TIẾN TRÌNH CON Python của bộ test kết nối EndNote · Obsidian (KN-11, 12/12/2026).

VÌ SAO: `tools/conftest.py` chỉ vá socket trong tiến trình pytest; test chạy công cụ bằng `subprocess.run([sys.executable,
"tools/…"])` thì tiến trình con mở mạng thật mà không ai thấy (rủi ro còn lại agent E báo 12/12). Nay bộ chặn của conftest,
khi cài cho một test thuộc phạm vi kín mạng, đặt hai biến môi trường mà tiến trình con thừa kế: `PYTHONPATH` có thư mục này
(Python tự nhập `sitecustomize` lúc khởi động) và `EBM_KIN_MANG_TIEN_TRINH_CON` = đường tệp sổ ghi. Có biến đó ⇒ tệp này vá
socket y như conftest: đích rời máy ⇒ GHI một dòng vào sổ rồi ném OSError — cha đọc sổ và làm test ĐỎ kể cả khi tiến trình
con nuốt lỗi. Không có biến ⇒ KHÔNG làm gì (vô hại với mọi tiến trình khác).
GIỚI HẠN (khai rõ): tiến trình con chạy `python -I`/`-E` (bỏ PYTHONPATH), tiến trình không phải Python (curl…), hoặc test tự
truyền `env=` KHÔNG chép từ `os.environ` thì không được phủ. Có `sitecustomize` khác trên đường dẫn ⇒ vẫn chạy nó sau bộ chặn.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import os
import sys

BIEN_SO = "EBM_KIN_MANG_TIEN_TRINH_CON"
_THU_MUC = os.path.dirname(os.path.abspath(__file__))


def _cai(so: str) -> None:
    import socket

    sys.path.insert(0, _THU_MUC)
    try:
        import _ebm_kin_mang_chung as chung
    finally:
        try:
            sys.path.remove(_THU_MUC)
        except ValueError:
            pass

    def _chan(kieu: str, dich) -> None:
        mo_ta = "tiến trình con %d: %s → %r" % (os.getpid(), kieu, dich)
        try:
            with open(so, "a", encoding="utf-8") as f:
                f.write(mo_ta + "\n")
        except OSError:
            pass
        raise OSError("KÍN MẠNG (tools/_kin_mang_site · KN-11): " + mo_ta)

    goc_connect, goc_connect_ex = socket.socket.connect, socket.socket.connect_ex
    goc_tao, goc_phan_giai = socket.create_connection, socket.getaddrinfo

    def connect(sock, dich, *a, **k):
        if not chung.dich_noi_bo(dich):
            _chan("socket.connect", dich)
        return goc_connect(sock, dich, *a, **k)

    def connect_ex(sock, dich, *a, **k):
        if not chung.dich_noi_bo(dich):
            _chan("socket.connect_ex", dich)
        return goc_connect_ex(sock, dich, *a, **k)

    def create_connection(dich, *a, **k):
        if not chung.dich_noi_bo(dich):
            _chan("socket.create_connection", dich)
        return goc_tao(dich, *a, **k)

    def getaddrinfo(host, *a, **k):
        if not chung.ten_may_noi_bo(host):
            _chan("socket.getaddrinfo", host)
        return goc_phan_giai(host, *a, **k)

    socket.socket.connect, socket.socket.connect_ex = connect, connect_ex
    socket.create_connection, socket.getaddrinfo = create_connection, getaddrinfo
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "*"


def _noi_sitecustomize_goc() -> None:
    """Chạy `sitecustomize` THẬT (nếu có) nằm sau thư mục này trên sys.path — không che cấu hình sẵn có của môi trường."""
    import importlib.machinery
    import importlib.util

    duong = [p for p in sys.path if os.path.abspath(p or os.curdir) != _THU_MUC]
    spec = importlib.machinery.PathFinder.find_spec("sitecustomize", duong)
    if spec is None or spec.loader is None:
        return
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)


_so = os.environ.get(BIEN_SO)
if _so:
    _cai(_so)
_noi_sitecustomize_goc()
