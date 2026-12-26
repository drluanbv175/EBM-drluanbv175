# 26/12/2026 — Hook nhắc bàn giao không thấy lần ghi vào bộ nhớ trên máy chủ, nhắc oan ở mỗi lần dừng

**Sai thế nào.** Trong một phiên, sau mỗi lần gộp hay mở PR, bàn giao đã được ghi bằng công cụ bộ nhớ (`memory_append`, kết
quả «Saved»), nhưng hook Stop `tools/nhac_ban_giao_cuoi_luot.py` vẫn chặn lượt với lời «CHƯA ghi bàn giao bộ nhớ», ba lần liền.
Mỗi lần như vậy tốn một lượt trả lời và đẩy phiên ghi thêm một bản bàn giao thừa.

**Vì sao.** Hook chỉ nhận hai cách ghi: Write/Edit vào thư mục `memory/` ở máy, hoặc lệnh Bash nhắm vào đó. Từ 24/12/2026 các
phiên ghi bộ nhớ bằng công cụ trên máy chủ (`mcp__memory__…`); không tệp nào ở máy đổi, nên hook không thấy gì.

**Đã sửa.** Hook nhận thêm ba công cụ `memory_write`, `memory_append`, `memory_str_replace`, và chỉ kể lần ĐÃ LƯU: kết quả thật
trong transcript mở đầu bằng «Saved». Vẫn nhắc khi kết quả là «Not saved» (xung đột phiên bản, bị từ chối), khi không thấy kết
quả, khi chỉ đọc hay liệt kê, và khi đó là lời mời thêm vào tuỳ chọn claude.ai (đối số `store`) vì lời mời không lưu gì. Lời nhắc
nay nêu cả cách ghi trên máy chủ.

**Kiểm hồi quy.** `tools/test_tu_ghi_nho_loi_dan_20261130.py`, phần «bộ nhớ máy chủ». Tám đột biến đều bị bắt: bỏ từng công cụ,
kể cả lần lưu hỏng, kể cả lời mời, không đọc kết quả dạng chuỗi hoặc dạng danh sách, lấy nhầm kết quả của lần gọi khác.

**Điều rút ra.** Thêm một chỗ lưu mới thì mọi chốt đang canh chỗ lưu cũ phải được dạy cùng lúc. Chốt không thấy chỗ mới sẽ báo
thiếu một việc đã làm; người bị nhắc oan nhiều lần sẽ quen bỏ qua, kể cả lần nhắc đúng.
