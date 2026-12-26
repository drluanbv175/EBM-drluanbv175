# 26/12/2026 — Kế hoạch phân tích hứa phép mà bộ máy chưa chạy được

**Phát hiện.** Rà các phép mà kế hoạch phân tích thường viết với các phép bộ máy G6 chạy được. Có những câu ký vào là không máy nào làm, và chỉ lộ ra lúc phân tích, khi kế hoạch đã khoá.

| Câu trong kế hoạch | Trước |
|---|---|
| «Luôn trình bày kèm tỷ số chênh theo từng ngưỡng» | Bộ máy chỉ có lối «Brant bác bỏ thì đổi mô hình» |
| «Khoảng tin cậy của tương quan có tính tới cụm» | Fisher z, coi mọi người độc lập. Dữ liệu giả 25 cụm: độ phủ 86% thay vì 95% |
| «Kiểm Box–Tidwell và hiệu chuẩn cho mô hình logistic» | Không loại phân tích nào của G6 chạy được |
| «Mức dưới N người thì gộp» trong bảng đơn biến | Che ô thay vì gộp |
| So trong từng cụm khi có người thiếu mã cụm | Hai chốt đòi hai điều ngược nhau, khai cách nào cũng đỏ |

**Hai luật có thể ngược nhau trong cùng một kế hoạch.** Viết «một phép kiểm duy nhất cho mục tiêu» rồi lại viết «Brant bác bỏ thì đổi sang mô hình khác» là để số liệu chọn phép kiểm. Cách khuyến nghị: giữ tỷ số chênh chung làm phép kiểm duy nhất, luôn in kèm tỷ số chênh theo từng ngưỡng (Long 2025, PMID 40997285, mới đọc tóm tắt).

**Cách vá** ([PR y khoa 789](https://github.com/drluanbv175/medical-ebm-automation/pull/789)). Bộ máy có thêm các phép trên, đối chiếu R tới sáu chữ số. `chay_sap_g6.py kiem` so từng lời hứa của kế hoạch với đặc tả **trước khi khoá**: hứa mà không khai, khai khác, hoặc hai luật ngược nhau đều là lỗi. Năm agent được dạy cùng lúc.

**Điều rút ra.** Kế hoạch phân tích và bộ máy phải được đối chiếu ở khâu G4. Phát hiện ở G6 thì chỉ còn hai đường, đều xấu: làm tay hoặc bỏ phép đã hứa.

**Kiểm hồi quy.** 50 đột biến ở sổ `config/dot_bien` của repo y khoa, đều bị bắt.

Cần bác sĩ kiểm chứng.
