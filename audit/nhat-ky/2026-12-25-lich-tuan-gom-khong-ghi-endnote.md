# 25/12/2026 — Lượt lịch tuần gom toàn văn không còn gắn PDF vào EndNote

**Hiện tượng.** Bước 4b của `goi-duyet-tuan-ebm` gõ `gom_toan_van_dashboard.py --queue queue/tuan-<W>.md --unpaywall`. Lệnh này gắn PDF mới
vào EndNote khi thư viện đang mở, trái với ranh giới «lượt lịch không ghi EndNote» (BH173). Phát hiện khi vá cờ của bộ năm
(`2026-12-25-co-khong-endnote-lot-buoc-gom.md`). Chưa thấy lượt lịch nào thật sự đã gắn; đây là đường hở đọc được trong mã.

**Cách vá.** Bác sĩ duyệt nguyên văn: «Thêm cho lịch tuần». Thêm `--khong-endnote` vào lệnh ở SKILL.md và vào mục quyền tương ứng của
`sync/quyen-lich-nen.json`, trong cùng một lần gộp vì quyền phải khớp từng chữ với lệnh.

**Phải làm trên máy sau khi gộp.** `python3 tools/quyen_lich_nen.py --ap-dung` do người chạy. Chưa áp thì bước tiền kiểm của lượt tuần báo
thiếu quyền và dừng lượt có tiếng động; bản SKILL đang chạy vẫn giữ bản cũ cho tới khi quyền đủ (`dong_bo_tac_vu_lich.py`, trạng thái
`cho_quyen`). Quy tắc cũ không cờ vẫn nằm trong `settings.local.json`, vì `--ap-dung` chỉ thêm chứ không xoá.

**Kiểm hồi quy.** `tools/test_lich_nen_gom_khong_ghi_endnote_20261225.py`: quyền khai, mọi SKILL của tác vụ lịch, và độ khớp giữa hai bên.
Bốn đột biến (quyền mất cờ · hướng dẫn mất cờ · cả hai mất cờ · quyền mất hẳn lệnh gom) đều đỏ, phục hồi thì xanh.

**Chưa vá.** Bước `gom` của `cap_nhat_thang_thu_muc_endnote.py --hoan-thien` (lượt tháng) khai `ghi_endnote: False` nhưng gọi cùng công cụ
gom với `--unpaywall` mà không có cờ, nên cũng gắn được PDF khi EndNote đang mở.
