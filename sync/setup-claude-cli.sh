#!/usr/bin/env bash
# =============================================================
# setup-claude-cli.sh
# Liên kết bộ nhớ Claude Code với hub OneDrive trên máy mới.
# Chạy được trên: macOS, Linux, Windows (Git Bash). Idempotent.
#
# Phần cài plugin claude-code-harness (clone, chép skill/agent) đã BỎ 22/12/2026
# theo bác sĩ («5 plugin chưa cài không có dùng và không cần thì loại bỏ cho tôi»).
# =============================================================
set -euo pipefail

# Đồng bộ Memory (trí nhớ Claude) qua OneDrive
#    Trỏ ~/.claude/projects/<encoded>/memory -> sync/memory bằng symlink (Mac/Linux).
SYNC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
case "$(uname -s)" in
  Darwin|Linux)
    echo "==> Liên kết Memory -> hub OneDrive..."
    bash "${SYNC_DIR}/link-memory.sh" || echo "    (bỏ qua: link-memory.sh lỗi)"
    ;;
  *)
    echo "==> Windows: hãy bấm đúp 'sync/link-memory.cmd' để liên kết Memory (junction)."
    ;;
esac

echo ""
echo "HOÀN TẤT."
