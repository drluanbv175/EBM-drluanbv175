# 23/12/2026 — Tác vụ tuần và tháng chưa theo một chuẩn, không ai đo từng vấn đề ở ba nơi (BH199)

Bác sĩ 23/12/2026, nguyên văn: «Hãy đảm bảo việc cập nhật rà soát và bổ sung tất cả các vấn đề trong hệ thống chứng cứ,trong Obsidian và
trong Endnote;Việc cập nhật phải đảm bảo đồng bộ hệ thống,Obsidian và Endnote;Mỗi chứng cứ cập nhật phải đúng chuẩn của hệ thống đã được xậy
dựng;Các tác vụ tuần và các tác vụ liên quan về cập nhật chứng cứ luôn phải thống nhất với tác vụ tháng».

## Đo trước khi sửa (23/12/2026)

- Đối chiếu ba nơi chỉ đếm theo NGUỒN của mục «Áp dụng»; không phép đo nào trả lời «vấn đề nào còn thiếu ở đâu». Đo thử sổ mới: 189 vấn đề
  hiện hành, 47 vấn đề còn nguồn chưa có trong EndNote, 7 vấn đề có giám sát mà chưa có lượt quét đạt trong 35 ngày.
- Thẻ gói tuần: 26 thẻ bác sĩ duyệt ✓, 12 thẻ chưa có trong dashboard nào (W40, W42, W45, W46, W49); không giác quan nào nhắc.
- Tác vụ tuần không có bước ba nơi; tác vụ tháng có. Hai SKILL tự nói phạm vi riêng, không có tệp chung.
- Phiếu tháng không có chỗ cho chủ đề giám sát không gắn thư mục EndNote: 25 chủ đề như vậy đang có ứng viên mạnh mà phiếu không hiện.
- Lượt tháng chỉ quét bù chủ đề gắn với thư mục EndNote. Mười chủ đề giám sát chưa có lượt quét đạt, phần lớn thêm từ giữa tháng 12, không
  bao giờ vào danh sách quét bù nếu không có thư mục.
- Lượt quét 01/12/2026 (111 chủ đề đạt, 1.392 ứng viên) không có tệp `tuan-2026-W49-quet.json`, trong khi con trỏ đã tiến. SKILL dặn chép
  tay tệp báo cáo bằng Read rồi Write; tệp nay hơn 6 MB. Suy luận có căn cứ, chưa có bằng chứng trực tiếp: bước chép tay đã hỏng.

## Cách vá

1. `sync/scheduled-tasks/CHUAN-CHUNG-CHUNG-CU.md`: một chuẩn cho ba tác vụ (tuần, tháng, rút bài; tác vụ hội thảo bác sĩ đã bỏ cùng ngày); `tools/kiem_thong_nhat_nhip_chung_cu.py` đọc chính hai bảng của
   tệp đó rồi đối chiếu SKILL, quyền lượt lịch và hằng số trong mã.
2. `tools/so_do_phu_van_de.py`: mỗi vấn đề một dòng, sáu mặt, bốn trạng thái; sinh lại mỗi lần `doi_chieu_ba_noi.py --ghi`, nêu vấn đề vừa rơi
   và thẻ đã duyệt ✓ mà chưa vào dashboard.
3. Bộ quét tự lưu bản tuần trước khi con trỏ tiến; hai lượt cùng tuần thì hợp.
4. Lượt tháng quét chủ đề chưa có lượt quét đạt trước tiên; phiếu tháng có mục ứng viên của chủ đề không có thư mục EndNote.
5. Tác vụ tuần thêm phần C (ba nơi và từng vấn đề).

## Kiểm

`tools/test_do_phu_van_de_va_nhip_thong_nhat_20261223.py`, chốt BH199 (kiểm hành vi). Ranh giới BH173 giữ nguyên: lượt lịch không ghi EndNote,
không dựng dashboard, không đổi `decision`.
