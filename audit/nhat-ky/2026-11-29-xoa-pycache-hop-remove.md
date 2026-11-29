# 29/11/2026 — Xoá `__pycache__` trong cây OneDrive làm hiện hộp «Remove files from OneDrive?»

## Triệu chứng

Sau khi gộp công cụ canh dung lượng (#510), menu OneDrive vẫn hiện «Sync Issues 1 — You recently deleted 3 files…». Bác sĩ chụp màn hình gửi lại.

## Nguyên nhân gốc (đo thật 29/11/2026)

Đọc bản sao `SafeDelete.db` (bảng `unvalidated_deletes_displayed_in_ux`, ba mục mới nhất, `notificationTime` = 12:14:01):
`tools/__pycache__` (thư mục) + `khoa_ghi_endnote.cpython-314.pyc` + `endnote_suc_khoe.cpython-314.pyc`. Đó là hai tệp bytecode do máy chủ
EndNote (Python 3.14, không `-B`) sinh ra trong cây OneDrive; OneDrive đã đồng bộ chúng, rồi phiên này chạy
`find tools -maxdepth 1 -name __pycache__ -exec rm -rf {} +` (theo đúng CLAUDE.md §0.8 cũ: «xoá `__pycache__` trước mỗi phép»)
⇒ OneDrive thấy ba mục bị xoá cục bộ ⇒ hộp «Remove».

Cây OneDrive đang có 66 thư mục `__pycache__` (đo 29/11/2026) do nhiều tiến trình khác nhau sinh ra; chỉ việc XOÁ mới gây hộp.

## Cách vá

- CLAUDE.md §0.8: bỏ «xoá `__pycache__`», thay bằng `PYTHONPYCACHEPREFIX=<thư mục ngoài OneDrive>` — Python bỏ qua bytecode cũ mà không đụng `__pycache__` trong cây.
- Luật tầng 2 `dong-bo-may-cloud.md`: KHÔNG xoá `__pycache__` trong cây OneDrive.
- Ba tệp đã bị xoá là bytecode tái sinh được ⇒ bấm «Remove» là an toàn (cloud giữ 30 ngày trong Thùng rác OneDrive).

## Kiểm

Không đổi mã công cụ; kiểm căn chỉnh repo (ngân sách CLAUDE.md, tầng 2, nhật ký) chạy ở pre-commit.
