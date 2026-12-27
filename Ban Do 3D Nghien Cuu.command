#!/bin/bash
# Bác sĩ bấm đúp: mở bản đồ 3D hệ nghiên cứu, có nút «Chạy ngay» (27/12/2026).
# Trang tự đo lại khi hồ sơ đổi và giao được việc cho agent. Lệnh ký, xác nhận cổng, đọc khoá bị chặn.
# Đóng cửa sổ này là tắt bản đồ và dừng việc đang giao.
cd "$(dirname "$0")" || exit 1
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
# bấm đúp không nạp ~/.zshrc nên phải tự trỏ đúng thư mục cấu hình Claude đang dùng
[ -z "$CLAUDE_CONFIG_DIR" ] && [ -d "$HOME/.claude-sach" ] && export CLAUDE_CONFIG_DIR="$HOME/.claude-sach"
PY="$HOME/.ebm-venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3)"
exec "$PY" -B tools/ban_do_3d_nghien_cuu.py --mo "$@"
