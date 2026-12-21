# 21/12/2026 — DB engine báo «chỉ đọc» giữa lượt an toàn thuốc, chạy lại thì PASS

**Hiện tượng.** Lượt bù `medical-ebm-automation/scripts/weekly_safety.sh`, do phiên có người chạy lúc 21:11:34, kết thúc lúc 21:34:09:
- KẾT THÚC: «bước (1)=1 (2)=0 (3)=20 (4)=0, tổng thể=CÓ BƯỚC LỖI».
- Bước (1) live-update ngã ở câu `INSERT INTO source_log …` (21:22 giờ máy) với lỗi
  `sqlite3.OperationalError: attempt to write a readonly database`.
- Bước (3) `bridge_to_ebm_master` bị chặn đúng thiết kế (mã 20: live-update không PASS ⇒ không đẩy vào sổ cái).
- Cùng lượt có nhiều lỗi `429` Crossref và timeout CORE. Các lỗi này chỉ là WARNING «BỎ QUA, KHÔNG bịa mock», không làm hỏng bước.

**Số đo (21/12/2026).** Tệp DB `data/medical_ebm.db` nằm trong cây OneDrive, đường dẫn khai bằng `DATABASE_URL` ở kho secrets.
- Tệp KHÔNG bị thay: ngày tạo 13/12 07:37, inode không đổi.
- `mtime` đứng ở 21:11:35, tức là không lần ghi nào sau mốc đó thành công.
- `ctime` (siêu dữ liệu) đổi lúc 21:13:16, hai phút sau khi lượt bắt đầu, mà nội dung không đổi.
- Sau lượt lỗi: ghi thử `BEGIN IMMEDIATE … ROLLBACK` thành công; `lsof` không thấy tiến trình nào khác giữ tệp.
- Chạy lại lúc 21:37 ⇒ KẾT THÚC 21:47:37 «bước (1)=0 (2)=0 (3)=0 (4)=0, tổng thể=PASS»; `mtime` của DB lên 21:37:54.

**Nguyên nhân gốc: CHƯA xác lập.** Giả thuyết mạnh nhất: OneDrive (File Provider) đổi thuộc tính hoặc khoá tệp lúc tải lên
(khớp với `ctime` 21:13), khiến kết nối SQLite đang mở bị từ chối ghi. Đây cũng là kiểu lỗi EndNote từng gặp
(«Database Is Read-Only» khi OneDrive đồng bộ thư viện, 15/12). Chưa có phép đo nào chứng minh giả thuyết này. Lần tái diễn
tới cần ghi lại `stat` cờ/xattr của tệp ngay lúc lỗi.

**Xử lý.** Chạy lại cả lượt — không sửa mã, không động vào DB.
- Fail-closed đã đúng: bước (3) không đẩy dữ liệu dở dang vào sổ cái.
- Bản ghi trạng thái của lượt lỗi mang `status: FAIL`, `release_to_hub_allowed: false`, nên không lượt nào tính nó là xanh.

**Phòng tái diễn (đề xuất, chưa làm).** Dời DB engine ra ngoài OneDrive, giống venv và secrets. Việc này đổi
`DATABASE_URL` (cấu hình máy) và đổi nguyên tắc «dữ liệu → OneDrive» cho đồng bộ Mac↔Windows, nên thuộc quyền bác sĩ. Chỉ trình
khi lỗi tái diễn.

Cần bác sĩ kiểm chứng.
