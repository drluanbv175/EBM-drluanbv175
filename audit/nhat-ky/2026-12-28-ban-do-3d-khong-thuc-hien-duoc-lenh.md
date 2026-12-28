# 28/12/2026 — Bản đồ 3D: bấm mà không ra lệnh, không xác nhận được

Bác sĩ báo: «Trên bản đồ mô phỏng 3D tôi không thực hiện được lệnh và không xác nhận được», rồi «Tất cả phải được thực hiện chi tiết trên bản đồ 3D
và thực hiện các tác vụ trên đó».

## Nguyên nhân

Do thiết kế của trang, không phải do bác sĩ bấm sai:

1. Trên cảnh chỉ có nút điều khiển hình mô phỏng («Chạy tiếp», «Cả chuỗi»). Bấm thì người trong cảnh đi lại nhưng không có việc nào chạy.
2. Trạm «Giao việc» và trạm «Xác thực» trên sơ đồ mở trang giới thiệu người có thẩm quyền, không có nút nào để làm. Ô giao việc thật nằm cuối khung bên,
   cách đầu khung từ hai tới bảy màn hình.
3. Xác thực phải sang một cửa sổ lệnh khác. Cửa sổ kiểm lại gói một phút rồi mới hỏi, nên nhìn từ bản đồ thì như không có gì xảy ra.
4. Lần trước máy đã báo là dùng được mà chưa thử trong đúng trình duyệt và đúng cỡ màn hình của bác sĩ. Bài kiểm chạy bằng trình duyệt giả nên không thấy
   nút nằm ngoài tầm mắt.

## Cách vá

- Ba nút lệnh thật nằm ngay trên cảnh: giao việc, xác thực gói, trả lời câu hỏi. Hàng điều khiển hình tách riêng, nhỏ hơn. Trạm 1 và trạm 5 mở thẳng khung
  làm việc; nút đứng ngay dưới tiêu đề.
- Xác thực làm trọn trên bản đồ: `ky_mot_lan.py --ky-tren-ban-do` nhận đúng gói bác sĩ vừa đọc, hỏi DONG-Y bằng hộp của hệ điều hành
  (`tools/hop_hoi_may.py`), đo lại sau lời đồng ý, chỉ ghi khi gói trùng từng chữ với bản đã đọc, rồi thuật từng mục trên cảnh.
- Điều kiện cũ «phải có cửa sổ lệnh» nay thay bằng «phải có người ở máy trả lời hộp». Trang và máy chủ bản đồ không có đường nào chuyển lời DONG-Y; bản đồ
  do một phiên Claude mở thì từ chối xác thực; mã `--ky` ở cửa sổ lệnh giữ nguyên điều kiện cũ. Máy Windows chưa có hộp gõ chữ nên vẫn mở cửa sổ của nút.

## Lỗi bắt được khi tập dượt trên bản sao hồ sơ, bài kiểm trước đó vẫn xanh

- Thiếu `--yk` thì công cụ tự tìm cây chính: bản đồ hiện một nơi mà lời xác thực ghi vào nơi khác.
- Hỏi DONG-Y xong mới báo máy chưa đủ điều kiện ghi khoá. Nay đo trước khi hỏi và đo lại sau lời đồng ý.
- Trang mới đặt trùng tên biến với `canh.js` nên không mở được.

## Kiểm hồi quy

- Tập dượt trọn một gói bốn mục trên bản sao, trong trình duyệt của bác sĩ: 1 phút 25 giây từ lúc bấm tới lúc ghi xong; sổ khoá của bản sao có hai cổng khoá
  mới, hồ sơ thật không đổi. Đóng hộp, gõ sai, trả lời câu hỏi, giao việc đều đi đúng nhánh.
- `thu_nut_tron_vong.py` nay thử G4, G7, G10 bằng đường của bản đồ, các cổng khác bằng cửa sổ lệnh, đều với công cụ thật.
- Mười ba đột biến (lời đồng ý, dấu của gói, đo khoá trước và sau, đóng hộp, hết giờ, che mật khẩu, phiên Claude, `--yk`, bấm đúp, quay vòng, trùng tên biến)
  đều bị bài kiểm bắt.
