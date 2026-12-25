# 25/12/2026 — Con số của khuyến cáo phải khớp bài gốc; mọi thư mục EndNote vào lượt rà định kỳ (BH207)

Lời bác sĩ, nguyên văn:
- «- **Tình trạng cập nhật:** ⚪ Chưa được rà soát định kỳ hãy đưa vào tác vụ tháng để không tất cả các vấn đề luôn được cập nhật định kỳ»
- «- **Lợi ích đo được:** Hồ sơ chưa có con số. Phải rõ ràng vì đó là chứng cứ y khoa cho thực hành lâm sàng»
- «Hãy đảm bảo tất cả chứng cứ phải trung thực,có độ tin cậy cao nhất,mới nhất và được trình bày đúng chuẩn từng câu từng chữ và từng con số.»

## Nguyên nhân gốc

1. **«Hồ sơ chưa có con số».** Bộ đọc của trang Obsidian chỉ nhận HR/RR/OR, NNT và câu «trên 1.000 người». Con số viết kiểu khác (tỷ lệ phần trăm, chênh lệch
   trung bình, độ nhạy, con số ở nghiên cứu nền) bị bỏ qua. Chiều ngược lại còn nặng hơn: số nguy cơ (chảy máu, tụt đường huyết) bị in dưới nhãn «Lợi ích đo
   được», và không có bước nào đối chiếu con số với bài gốc.
2. **«Chưa được rà soát định kỳ».** Phiếu rà của tháng 12 lập một lần ngày 01/12. Thư mục EndNote tạo sau ngày đó không có dòng nào trong phiếu. Cùng một nhãn
   ⚪ còn gộp bốn việc khác nhau: thư mục mới, bản tổng hợp chờ lượt quét kế tiếp, thư mục trống, và phiếu không đọc được.

## Đã sửa

- `tools/con_so_khuyen_cao.py`: sổ câu số liệu đã đọc duyệt cho từng khuyến cáo «Áp dụng», mỗi câu có vai (lợi ích · nguy cơ · kết quả so sánh · độ chính xác ·
  con số cần biết). Câu phải có nguyên văn trong hồ sơ; số ca thô của nghiên cứu quan sát, câu không tự khớp, NNT sai đều bị từ chối.
- `tools/doi_chieu_con_so.py`: tìm từng con số trong tóm tắt PubMed và toàn văn của bài gốc; câu máy chưa thấy thì người đọc phải nói đọc ở đâu.
- Obsidian: chỉ viết «Lợi ích đo được» khi câu đã đối chiếu; nghiên cứu quan sát là «Mối liên quan đo được»; không có số thì nêu cơ sở áp dụng và vì sao.
  Không đọc được sổ mà vault đã từng có ⇒ mã 3, không ghi.
- Phiếu rà định kỳ tự đo lại ở mỗi lượt tuần và lượt tháng khi có thư mục mới, có lượt quét mới hơn, hoặc phiếu quá sáu ngày. Nhãn tách đúng việc.
- Chốt: cảnh báo C10 của bộ năm, BH207, ba tệp phép thử mới; dạy skill `cap-nhat-chung-cu-y-khoa` (1.74.0) và luật tầng 2.

## Đo

- 1.751 khuyến cáo «Áp dụng» ở bản hiện hành: 626 có con số ở chính nguồn · 245 có con số ở nghiên cứu nền · 880 nêu cơ sở áp dụng vì hồ sơ chưa có con số.
- 663 câu số liệu đã đối chiếu: máy khớp đủ 524 · đọc toàn văn 31 · nhãn openFDA 28 · đọc tay 80. Ba câu không tìm thấy con số trong nguồn đã bỏ khỏi dòng số liệu.
- 44 mục nghiên cứu quan sát có câu «trên 1.000 người» tính từ số ca thô: trang kèm câu nhắc không đọc thành mức lợi ích.
- Kiểm đột biến: 45 trên 45 bị bắt (lượt đầu 35; mười chỗ lọt đã có phép thử riêng).

## Bẫy đã gặp

- Gọi `do(ds, so)` sai thứ tự tham số bị `except Exception` nuốt thành ⚪: phép thử phải đo ra số thật, không chỉ xem có chạy hay không.
- Tải trang nguồn bằng `User-Agent` giả trình duyệt là trái luật: đã xoá tệp và tải lại với tên công cụ thật; trang chặn truy cập tự động chỉ đọc trong trình duyệt.

Cần bác sĩ kiểm chứng.
