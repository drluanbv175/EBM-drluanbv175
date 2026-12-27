#!/bin/bash
# Bác sĩ bấm đúp khi hệ báo đã làm xong: xem trọn gói, gõ DONG-Y MỘT lần để thông qua (27/12/2026).
# Agent còn việc ở đề cương hay hồ sơ nộp Hội đồng thì nút không hỏi. Không gõ DONG-Y thì không ghi gì.
cd "$(dirname "$0")" || exit 1
PY="$HOME/.ebm-venv/bin/python"; [ -x "$PY" ] || PY="$(command -v python3)"
"$PY" -B tools/ky_mot_lan.py --ky "$@"
read -r -p "Nhấn Enter để đóng…"
