# 23/12/2026 — Cột «Hiệu số (nguồn)» tràn ngang ở mọi bảng chứng cứ

**Hiện tượng.** Bác sĩ báo «Sửa cột hiệu số tràn ngang». Đo bằng Chrome headless ở 1.440 px: 176/176 bảng hiện hành tràn, cột hiệu số
rộng nhất 17.886 px; khung chi tiết tràn ở 5 bảng.

**Nguyên nhân.** Mẫu Evidence Workbench đặt `white-space:nowrap` cho mọi cột trừ cột 1. Luật này vô hại khi ô kết quả chỉ có «0.80
(0,73–0,87)», nhưng đợt 22–23/12 lấp ô kết quả của hàng nghìn mục bằng câu đầy đủ (870 ô trống về 0). Đợt lấp chỉ chạy cổng liêm chính —
cổng kiểm DATA, không nhìn giao diện — nên xanh trong khi trang không đọc được.

**Lộ thêm khi nhìn ảnh thật, sửa cùng PR.**
- Gạch đầu dòng ở «Nên làm / Không nên / Cờ đỏ» dùng `display:flex`: mỗi cụm in đậm thành một cột riêng, câu vỡ nát. Có ở cả hai mẫu.
- «Nguồn mới nhất» xếp `dateVersion` theo chữ cái: «KDIGO 2024» đứng trên «2026». Sai ở 183/183 bảng có mục năm 2026.
- 1.555 ô số chỉ ghi con số, không ghi tên chỉ số (HR, RR, OR, chênh lệch…).
- «95% CI» đặt trước trường `ci` là câu chữ; câu kết quả dài bị in cỡ 17 px trong ô số của khung chi tiết.

**Cách vá.** Bảng chứng cứ nhận lớp `bangcc` với bề ngang từng cột đặt trước (`table-layout:fixed`), mọi ô xuống dòng được, nên nội dung dài
tới đâu bảng cũng không vượt khung. Câu kết quả hiện tối đa 5 dòng, đủ chữ ở tooltip và khung chi tiết. Màn hẹp ẩn lần lượt Forest và
RoB, Thiết kế, Mức chứng cứ. Cột không có dữ liệu ở mục nào thì tự ẩn. Không đổi DATA.

**Đo sau vá (bản sao 176 bảng):** 0 bảng tràn ở 1.440, 1.200 và 1.000 px, cả khi đóng và mở khung chi tiết; mẫu 12 bảng ở 1.920, 768 và 390 px
cũng 0.

**Chốt.** `tools/test_bang_chung_cu_khong_tran_ngang_20261223.py`: 13 ca, gồm đo bố cục thật bằng Chrome headless (thiếu Chrome ⇒ skip có lý
do). Kiểm đột biến 17/17 bị bắt; lượt đầu lọt 2 do phép thử đo nhầm mục, đã siết.

**Bài học.** Sửa DATA hàng loạt thì nhìn lại giao diện thật (đo tràn và ít nhất một ảnh chụp) trước khi báo xong: cổng dữ liệu xanh không nói
gì về việc trang có đọc được hay không.

## Bổ sung sau lượt CI đầu của PR 891 (23/12/2026)

- CI Ubuntu đỏ, đúng: mẫu nền tối vẫn tràn 210 px. Trên Mac phép thử xanh vì phông chữ của Mac hẹp hơn phông thay thế của Linux; mẫu nền tối
  khi đó chỉ mới cắt dòng ở ô hiệu số, chưa đặt trước bề ngang cột.
- Sửa ở khuôn, không nới phép thử: mẫu nền tối cũng dùng `table-layout:fixed` với bề ngang cột đặt trước; màn hẹp thu cột về 0 thay vì
  `display:none`, vì hàng chi tiết có `colspan=7` sẽ sinh lại cột trống và bóp cột tên còn 86 px.
- Phép thử nay đo cả hai mẫu ở năm cỡ màn hình, mỗi cỡ hai lần (phông của máy và phông rộng ép sẵn), kèm hai phép đo mới: nhãn không đè sang cột
  bên, cột tên còn ít nhất 180 px. Kiểm đột biến 6/6 bị bắt (một đột biến lọt lượt đầu do dữ liệu thử thiếu nhãn dài, đã thêm).
- Bài học: phép thử bố cục chạy một phông chữ là chưa đo; phải ép thêm một phông rộng.
