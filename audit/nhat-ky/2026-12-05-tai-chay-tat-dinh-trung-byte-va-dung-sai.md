# 05/12/2026 — Tái chạy tất định G6-AUTO-17: «đầu ra mới» đoán bằng băm bị lừa khi lượt mới trùng byte; dung sai làm tròn quá rộng

Bối cảnh: khối 5 (Đ5a) của gói quyết định cổng G6 (`audit/DANH-GIA-CONG-G6-PHAN-TICH-THONG-KE_20261205.md`, bác sĩ duyệt
phương án (b) nguyên văn 05/12/2026). Công cụ mới `medical-ebm-automation/tools/tai_chay_g6.py` chép mã bộ máy + thư mục
đề tài sang vùng tạm, chạy lại `chay_sap_g6.py chay --khong-ve` ở bản sao rồi so từng số với tóm tắt đã lưu; cổng G6 đọc
biên nhận `G6_tai_chay_tat_dinh.json` (G6-AUTO-17 → NTC-G6-4). Hai lỗi do test của chính khối bắt TRƯỚC khi commit.

## 1. Đoán «lượt tái chạy có ghi chỉ mục không» bằng so băm với bản gốc

- **Triệu chứng:** fixture chập chờn — có lượt biên nhận ra KHONG_DO_DUOC «không có trong lượt tái chạy» dù bản sao chạy
  đúng.
- **Nguyên nhân gốc:** bản sao mang sẵn chỉ mục + tóm tắt của lượt gốc; mã cũ coi «băm chỉ mục bản sao = băm bản gốc» là
  «lượt tái chạy không ghi gì». Nhưng tái chạy TẤT ĐỊNH ghi lại đúng từng byte — và trường giờ chạy trùng nhau khi hai
  lượt rơi vào cùng một giây — nên đúng lúc kết quả tốt nhất (tái lập hoàn hảo) thì bị coi là không đo được.
- **Cách vá:** gỡ chỉ mục và mọi `*_analysis_summary.json` khỏi BẢN SAO trước khi chạy; sau lượt chạy, tệp nào có mặt là
  do lượt tái chạy ghi. Bỏ hẳn phép đoán bằng băm.
- **Bài học chung:** muốn biết một bước có tạo đầu ra hay không thì xoá đầu ra cũ ở vùng làm việc trước khi chạy; không
  suy từ «nội dung có đổi không» — với quy trình tất định, «không đổi» chính là kết quả đúng.

## 2. Dung sai làm tròn

- **Triệu chứng (test tham số):** 0,5 ↔ 0,6 và 1,96 ↔ 1,97 bị coi là khớp; `inf` khớp `1e308`; giá trị 0,0 cho dung sai
  1 đơn vị.
- **Nguyên nhân gốc:** số chữ số lẻ suy từ `repr` của MỘT bên; 0,0 có 1 chữ số lẻ ⇒ «làm tròn tới 1 chữ số» ⇒ nới ±0,1
  (và ±1 với số nguyên dạng thực); giá trị không hữu hạn rơi vào nhánh so tương đối.
- **Cách vá:** d = max(số chữ số lẻ của hai bên); chỉ nới 1 đơn vị ở chữ số lẻ cuối khi 3 ≤ d ≤ 8 (giá trị đã được làm
  tròn có chủ đích); ngoài khoảng đó chỉ dung sai max(1e-6 × |x|, 1e-12); số nguyên bằng hẳn; giá trị không hữu hạn chỉ
  khớp khi bằng hẳn.

## Kiểm hồi quy

- `medical-ebm-automation/tests/test_g6_auto_17_tai_chay_tat_dinh_20261205.py` (45 test: dung sai có tham số gồm các
  cặp trên, tái chạy thật hai lượt khớp, tóm tắt sửa tay ⇒ LỆCH CHẶN, bản sao không ghi chỉ mục ⇒ KHÔNG ĐO ĐƯỢC, tệp thật
  đổi trong lúc chạy ⇒ KHÔNG ĐO ĐƯỢC).
- Giả lập trọn vòng `rct` (đường tiến trình con thật): biên nhận KHỚP 9/9 phân tích + các khối chỉ mục; G6 =
  `PASS_G6_SCRIPTS_CONFIRMED` (đo 05/12/2026).
