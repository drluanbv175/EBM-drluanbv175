# 29/11/2026 — Tệp khoá của công cụ nền nằm trong OneDrive làm hộp «Remove files from OneDrive?» quay lại mỗi phiên

## Triệu chứng

Sau khi gỡ hộp «Remove 3 files» (do xoá `__pycache__`, xem `2026-11-29-xoa-pycache-hop-remove.md`) và gộp luật mới (#512),
bác sĩ chụp màn hình: menu OneDrive vẫn hiện «Sync Issues 1 — You recently deleted **2** files…». Số tệp đã đổi từ 3 sang 2 ⇒ nguồn khác.

## Nguyên nhân gốc (đo thật 29/11/2026)

- Bản sao `SafeDelete.db` (+`-wal`): hàng mới nhất `Claude AI/state/chot-hoi-quy-nen.khoa` (`notificationTime` 14:56:55, cách lúc đo ~5 phút);
  thêm `Claude AI/state/hom-viec.khoa` (22/11). Cả hai KHÔNG còn trên máy nhưng CÒN bản trên OneDrive web
  («12 phút trước · 5 byte» và «Hôm qua · 0 byte») ⇒ đúng «2 files».
- Hai tệp này là khoá chống chạy chồng của `tools/chot_hoi_quy_nen.py` (`state/chot-hoi-quy-nen.khoa`, sống tới 20 phút) và
  `tools/hom_viec_mot_cua.py` (`state/hom-viec.khoa`, sống tới 10 phút), do hook SessionStart phóng nền. Tạo trong cây OneDrive rồi xoá ở
  khối `finally` ⇒ OneDrive (đang bão hoà CPU, tải lên trễ) kịp tải bản cloud rồi thấy tệp biến mất ⇒ ghi sổ SafeDelete ⇒ hộp «Remove».
  Mỗi lần mã đổi (HEAD) hoặc bảng cũ > 6 giờ, hook phóng lượt mới ⇒ hộp tái phát ở MỌI phiên.
- Công cụ thứ ba cùng lỗi tiềm ẩn: `tools/canh_dung_luong_may.py` (`state/canh-dung-luong-may.khoa`), chưa kịp lộ ra.
- Không phải tệp thật bị mất: khoá chỉ chứa PID (hoặc rỗng), tái sinh ở lượt sau.

## Cách gỡ hộp đã hiện

Xoá đúng hai tệp trên bản cloud (OneDrive web ⇒ `Tệp của tôi › Claude AI › state`, chọn từng tệp, kiểm «1 được chọn» + tên, «Xoá bỏ»);
vào Thùng rác OneDrive 30 ngày. Đo lại bản sao SafeDelete: hai hàng `.khoa` biến mất trong vòng ~1 phút (7250 → 7248).

## Sửa tận gốc

Khoá là của TỪNG MÁY (không có nghĩa khi đồng bộ sang máy khác) ⇒ chuyển cả ba khoá ra `$EBM_KHOA_DIR` hoặc `~/.claude/ebm-khoa/`
(cùng chỗ `tu_khoi_dong.py` đã dùng). Giữ nguyên TÊN thuộc tính (`TEP_KHOA`, `KHOA`) để các test cũ và bộ chốt hồi quy vẫn đo được.
Thêm `mkdir` thư mục khoá trước khi tạo khoá nguyên tử.

## Chốt

`tools/test_khoa_nen_ngoai_onedrive_20261129.py` (10 phép thử, ngoại tuyến): nạp từng công cụ trong tiến trình con sạch với HOME giả ⇒
đường dẫn khoá phải là `~/.claude/ebm-khoa/<tên>` và không nằm trong repo; `$EBM_KHOA_DIR` ghi đè; chạy đường lấy-khoá thật và đo tệp
`.khoa` xuất hiện ở đâu (không được có trong `state/`); quét nguồn không còn khoá khai dưới `state/`.
Kiểm đột biến 6/6 đỏ đúng chỗ (đưa khoá về `state/` ở từng công cụ · bỏ `mkdir` ở hai công cụ · mặc định về repo), phục hồi ⇒ 108 test xanh.

## Bài học

Tệp sống ngắn (khoá, tạm, `.lock`) KHÔNG đặt trong cây OneDrive: cơ chế «đã đồng bộ rồi bị xoá» không phân biệt tệp tạm với tệp thật.
Còn nguồn cùng loại KHÔNG nằm trong tầm sửa của công cụ này: `.claude/sessions/leases/*.lock` và `.claude/sessions/live-sessions/*`
(do hook harness ghi — `.claude/hooks/` được bảo vệ, chỉ bác sĩ sửa). Nếu hộp tái phát với hai loại này ⇒ đo lại `SafeDelete.db` theo `path`
trước khi kết luận.
