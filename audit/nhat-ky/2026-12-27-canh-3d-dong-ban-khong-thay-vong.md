# 27/12/2026 — Cảnh 3D đông bàn mà không thấy vòng làm việc; nút giao việc trượt khỏi con trỏ

Bác sĩ (nguyên văn): «Với sơ đồ 3D tôi chưa thấy được cách vận hành một cách liền mạch hay quy trình làm việc khép kín;Hãy nâng cấp giúp tôi»,
rồi sau bản nâng cấp đầu: «Điều phối tổng giải quyết tất cả vấn đề đưa thêm các bàn vào chỉ làm rối bản đồ 3D».

**Nguyên nhân.** Bản đầu dựng mỗi bước thành một trạm có bàn riêng: tám trạm, người đi khắp phòng. Đúng nội dung mà sai cách trình bày: mọi bước đó
đều do điều phối tổng lo, nên thêm bàn chỉ giấu mất đầu mối duy nhất.

**Sửa.** Giữa phòng còn MỘT bàn của điều phối tổng; mười một cổng quanh tường, mỗi cổng một agent. Vòng sáu bước: giao việc, điều phối, cổng làm,
thẩm định, xác thực, khoá, rồi cổng sau tự ở bước 2. Chỉ điều phối tổng đi lại, mang một tập hồ sơ. Ba phản biện ngồi ngay bàn đó, phía đối diện;
chốt kiểm và bảy bước thẩm định hiện ở nhãn và câu kể. Quy tắc của vòng nằm ở hàm thuần `ban_do_3d_thu_vien/vong.js`; sơ đồ, làn kẻ sàn và cảnh cùng đọc một nguồn.
Bước THẬT của đề tài lấy từ số đo; chưa đo thì nói chưa đo, không đoán. Cả chuỗi mô phỏng còn 277 giây (bản đầu 470 giây).

**Bỏ bàn mà bỏ luôn người.** Khi gom về một bàn, ba phản biện chỉ còn là chữ trên nhãn. Bác sĩ hỏi ngay (nguyên văn): «Phản biện sao không còn». Phản biện
độc lập là một phần của quy trình, không phải đồ trang trí: bớt bàn thì được, bớt người đang chịu trách nhiệm thì không. Nay ba người có ghế ở bàn điều
phối, hồ sơ được đưa sang trước mặt người đang soát; phép thử đếm đủ ba người và đúng mười hai bàn.

**Lỗi chỉ thấy khi dùng thật.** Giao việc cho agent thật ở đề tài giả lập ra thêm ba chỗ mà phép thử nào cũng xanh:
- bấm «Giao cho điều phối tổng» không ăn: lời giải thích bước dài ngắn khác nhau nên khung bên dưới nhảy vài dòng mỗi lần cảnh đổi bước, nút trượt
  khỏi con trỏ. Nay sáu lời chồng lên nhau, chỉ hiện một, khung đứng yên; nút «Dừng việc này» đứng trước danh sách bước;
- agent không ghi chú lệnh thì trang chỉ hiện «Chạy lệnh» bảy lần liền. Nay máy gọi tên việc theo công cụ thật sự được chạy, dòng lặp thì gộp;
- gói của đề tài mới in bốn dòng lưu ý cùng một ý «chưa đủ để so» và câu «0 điểm khớp». Nay gom một dòng, chưa có gì để xác thực thì không nhắc;
- điều phối tổng trả lỗi về cổng bằng cách nhắn lại agent đã gọi, không mở agent mới. Trang chỉ ghi «Dùng công cụ SendMessage», khúc «trả về, sửa, soát
  lại» biến mất, đúng khúc làm nên vòng khép kín. Nay lượt nhắn ấy hiện thành một lượt trả về cổng, mỗi cổng đếm lượt riêng;
- Claude Code có thể in nhiều dòng kết thúc, dòng cuối rỗng, làm câu trả lời thật bị thay bằng chữ «success». Nay dòng rỗng không xoá câu trả lời đã có;
- tải lại trang giữa một việc dài thì cảnh diễn bù nửa phút rồi mới tới hiện tại. Nay tua thẳng tới chỗ đang làm.

**Kiểm hồi quy.** `test_ban_do_3d_canh_20261227.py` chạy chính trang đã dựng trong node với trình duyệt giả rồi tua nhanh: hồ sơ đi đủ sáu bước, chưa đạt
thì về đúng nơi, chỉ điều phối tổng đi lại, cổng không gặp người có thẩm quyền, đúng mười hai bàn, ba phản biện luôn thấy. Phần dịch sự kiện thử bằng đúng
các dòng Claude Code đã in ra. Mọi đột biến đều bị bắt.
