# 22/12/2026 — Rà đề tài hằng tuần không nêu hạn nào vì không đọc sổ tiến độ

**Hiện tượng.** Bác sĩ giao: «Rà đề tài hằng tuần: chỉ đọc, báo cổng G0–G9 nào kẹt, thiếu gì, hạn nào gần.» Báo cáo của `governor_nghien_cuu.py bao-cao` ngày 22/12/2026 in đủ phép đo nhưng không có bảng theo cổng, và hạn duy nhất nó in là hạn CAPA nằm giữa một câu dài. Sổ tiến độ của đề tài BTM ghi 15 việc đã quá hạn (từ 06/11 tới 14/12/2026) mà không dòng nào của báo cáo nhắc tới.

**Nguyên nhân.** `governor_nghien_cuu.py` chỉ đo trạng thái cổng. Sổ `exports/<mã>/tien_do/TIEN_DO_<mã>.json` chỉ có trang Antifacts đọc, mà trang đó chỉ dựng khi bác sĩ yêu cầu.

**Đã sửa.** `tools/tom_tat_de_tai_tuan.py` (chỉ đọc, không gọi công cụ khác, không gọi mạng) ghép ba nguồn: lượt governor vừa lưu, CAPA chưa đóng, sổ tiến độ. Mỗi đề tài ra một bảng cổng G0–G9 (trạng thái, còn thiếu, hạn giai đoạn) và một bảng việc quá hạn hoặc tới hạn trong 30 ngày. SKILL `ebm-governor-nghien-cuu-tuan` gọi ở bước 3b và đặt bản này lên đầu tin nhắn cuối. Không sửa `governor_nghien_cuu.py`.

**Ranh giới.** Không ký, không cho qua cổng, không đổi sổ tiến độ. Đề tài chưa có sổ tiến độ (C1a) hoặc sổ lâu không cập nhật (BTM, 21/11/2026) thì in «⚪ Hạn chưa chắc», không suy hạn và không tính là lượt đo hỏng.

**Chốt.** `tools/test_tom_tat_de_tai_tuan_20261222.py` (17 test) và kiểm đột biến.

**Phải làm sau khi gộp.** Lệnh mới đã khai ở `sync/quyen-lich-nen.json`. Tiền kiểm bước 0 sẽ dừng lượt nếu máy chưa có quy tắc đó, nên bác sĩ chạy `python3 tools/quyen_lich_nen.py --ap-dung` trước kỳ Chủ nhật.
