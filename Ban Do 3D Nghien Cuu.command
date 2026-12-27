#!/bin/bash
# Bác sĩ bấm đúp: mở bản đồ 3D hệ nghiên cứu, có nút «Chạy ngay» (27/12/2026).
# Nút chỉ chạy phép đo chỉ đọc. KHÔNG ký cổng, KHÔNG khoá, KHÔNG commit. Đóng cửa sổ này là tắt.
cd "$(dirname "$0")" || exit 1
PY="$HOME/.ebm-venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3)"
exec "$PY" -B tools/ban_do_3d_nghien_cuu.py --mo
