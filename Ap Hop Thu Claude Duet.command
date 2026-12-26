#!/bin/bash
# ÁP HÒM THƯ CLAUDE DUET — đường GHI của Claude Duet vào Obsidian + EndNote, làm TRÊN MAC (18/12/2026).
# Bác sĩ bấm đúp (hoặc cho phép Claude Duet bấm hộ khi dùng máy). Không có lịch nền nào gọi nút này — bác sĩ dặn 14/12/2026:
# «chỉ thực hiện tác vụ khi bác sĩ yêu cầu lúc đó; không tự động».
# Mỗi bước GHI đều chạy khô trước, in kết quả, rồi CHỜ bác sĩ gõ CO mới ghi thật:
#   ⓪ cổng an toàn đồng bộ OneDrive (🔴 ⇒ dừng)
#   ① tools/nhan_hop_thu_duet.py — kiểm · xác minh PMID/DOI · đối chiếu ba nơi · sinh lại vault MỘT lần (bản đồ vấn đề, khoảng trống,
#      vòng khoảng trống cùng một ảnh chụp) — Mac là nơi duy nhất ghi vault («Mac ghi vault», 12/12/2026)
#   ② tools/nap_endnote_chu_de.py --hop-thu — nạp trích dẫn đã nhận vào nhóm «Duet · <chủ đề>» qua khoá ghi EndNote
# Nút KHÔNG commit, KHÔNG push, KHÔNG bật cờ, KHÔNG xoá gói trong hòm thư (sổ hòm thư giữ dấu gói đã nhận; gửi lại là trùng).
# Đầu ra ghi vào ~/.ebm-logs/hop-thu-duet-<ngày-giờ>.log.

GOC="$(cd "$(dirname "$0")" && pwd)"
if [ -x "$HOME/.ebm-venv/bin/python" ]; then
  PY="$HOME/.ebm-venv/bin/python"
else
  PY="$(command -v python3 || command -v python)"
fi
mkdir -p "$HOME/.ebm-logs"
LOG="$HOME/.ebm-logs/hop-thu-duet-$(date '+%Y%m%d-%H%M').log"

chay() {  # chay "<tên>" <lệnh...> — trả mã thoát của lệnh
  local ten="$1"; shift
  echo "" | tee -a "$LOG"
  echo "===== $ten =====" | tee -a "$LOG"
  ( cd "$GOC" && "$@" ) 2>&1 | tee -a "$LOG"
  return "${PIPESTATUS[0]}"
}

hoi_co() {  # hoi_co "<câu hỏi>" — 0 khi bác sĩ gõ đúng CO
  local tl
  read -r -p "$1 Gõ CO để ghi thật, Enter để bỏ qua: " tl
  [ "$tl" = "CO" ] || [ "$tl" = "co" ]
}

dong() { read -r -p "Bấm Enter để đóng..." _; exit "$1"; }

echo "Nhật ký: $LOG"
echo "Python: $PY" | tee -a "$LOG"
if [ ! -f "$GOC/tools/nhan_hop_thu_duet.py" ] || [ ! -f "$GOC/tools/nap_endnote_chu_de.py" ]; then
  echo "✗ Nút phải nằm ở gốc thư mục OneDrive «Claude AI» (cạnh tools/)." | tee -a "$LOG"; dong 1
fi

chay "⓪ An toàn đồng bộ OneDrive" "$PY" tools/sync_safety_check.py
if [ "$?" -eq 2 ]; then
  echo "🔴 DỪNG: đồng bộ OneDrive chưa an toàn — đợi OneDrive xanh rồi bấm lại." | tee -a "$LOG"; dong 2
fi

chay "① Hòm thư → vault · chạy khô" "$PY" tools/nhan_hop_thu_duet.py
RC=$?
if [ "$RC" -eq 2 ] || [ "$RC" -ge 3 ]; then
  echo "🔴 Chạy khô báo lỗi (mã $RC) — không ghi gì. Gửi nhật ký cho Claude đọc." | tee -a "$LOG"; dong "$RC"
fi
if grep -q "Cờ EBM_HOP_THU_DUET TẮT" "$LOG"; then
  echo "⚪ Cờ hòm thư đang TẮT — bật cờ là quyết định của bác sĩ (khoá \"hop_thu_duet\": true trong ~/.ebm-obsidian-vault.json)." \
    | tee -a "$LOG"; dong 0
fi
if hoi_co "① Ghi sổ hòm thư và sinh lại vault một lần?"; then
  chay "① Hòm thư → vault · GHI" "$PY" tools/nhan_hop_thu_duet.py --ap-dung
  RC=$?
  if [ "$RC" -ne 0 ] && [ "$RC" -ne 1 ]; then
    echo "🔴 Ghi hòm thư lỗi (mã $RC) — sổ cũ giữ nguyên; không nạp EndNote." | tee -a "$LOG"; dong "$RC"
  fi
else
  echo "Bỏ qua bước ghi ①." | tee -a "$LOG"
fi

chay "② Hòm thư → EndNote · chạy khô" "$PY" tools/nap_endnote_chu_de.py --hop-thu
RC=$?
if [ "$RC" -eq 0 ] || [ "$RC" -eq 1 ]; then
  if hoi_co "② Nạp các trích dẫn trên vào EndNote (nhóm «Duet · <chủ đề>»)?"; then
    chay "② Hòm thư → EndNote · GHI" "$PY" tools/nap_endnote_chu_de.py --hop-thu --ap-dung
  else
    echo "Bỏ qua bước ghi ②." | tee -a "$LOG"
  fi
else
  echo "⚪ Bước EndNote chưa chạy được (mã $RC) — xem dòng ✗ ở trên." | tee -a "$LOG"
fi

echo "" | tee -a "$LOG"
echo "Xong. Kết quả nhận gói: trang «05 Claude Duet/Hòm thư Claude Duet» trong vault. Cần bác sĩ kiểm chứng." | tee -a "$LOG"
dong 0
