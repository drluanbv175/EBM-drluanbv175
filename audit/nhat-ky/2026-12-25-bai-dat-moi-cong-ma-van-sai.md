# 25/12/2026 — Bài giả lập đạt mọi cổng mà số người và dấu «đã báo cáo» vẫn sai

**Phát hiện.** 60/60 kịch bản giả lập của hệ nghiên cứu đi trọn G0–G10 và đạt. Đọc lại hồ sơ, bản thảo, hình của chính các kịch bản ấy như một phản biện thì vẫn ra
lỗi thật, không cổng nào báo.

| Lỗi | Vì sao cổng không thấy |
|---|---|
| Ca bắt chéo: 894 cửa sổ thời gian của 298 người bệnh bị đếm thành 894 người, ở cả hồ sơ đạo đức | Mọi hồ sơ lấy cùng một số sai nên phép so xuyên cổng thấy khớp |
| Biến cố hiếm: bảng và hình rừng in ước lượng thô thay cho ước lượng phạt mà kế hoạch phân tích định trước | Cổng hỏi «có số không», không hỏi «số của mô hình nào» |
| Dấu «đã báo cáo» đặt trên câu nói chuyện khác: «máy tính bảng» được nhận là cách tạo trình tự ngẫu nhiên | Luật chuẩn khớp một từ, không khớp nội dung của mục |
| Câu «1/3 phân tích độ nhạy cho kết quả khác chiều» rơi khỏi bài nộp | Không chốt nào so bài nộp với bảng tổng hợp |
| Khoảng 45 hình in tên cột của tệp dữ liệu lên trục | Phép thử chỉ soi chữ của bài, không soi chữ trong hình |
| Nhóm có tỷ lệ đúng 0% hay 100% làm mất cả hình | Dữ liệu giả lập ít khi rơi vào hai đầu ấy |
| Câu đếm thử nghiệm ở Giới thiệu dẫn một nghiên cứu thuần tập (18/59 bài) | Nhãn loại bài của PubMed gồm cả phân tích thứ cấp; đề cương đã có luật đọc tên bài, bản thảo chưa dùng |
| «roB 2», «hbA1c» giữa câu | Sáu hàm hạ chữ hoa ở năm tệp, mỗi hàm một luật |
| 30/59 bài khai «không có thay đổi nào so với đề cương» trong khi kết cục phụ đã hứa bị bỏ | Câu khai là câu mẫu, không chốt nào so nó với danh sách kết cục |
| Thử nghiệm giai thừa bỏ phép so sánh giữa các phân nhóm của yếu tố B | Phân tích thiếu mà không báo thì bài chỉ ngắn đi, không có gì để cổng so |
| Đề cương in «EGFR» thay cho «eGFR», «δc/δe» thay cho «ΔC/ΔE», chữ Hy Lạp hoa thay cho «β» | Hơn 50 chỗ tự viết hoa chữ đầu, bốn chỗ hạ chữ hoa, mỗi chỗ một luật; không chốt nào so dạng hoa thường của chữ in ra với hồ sơ nguồn |

**Nguyên nhân gốc.** Cổng kiểm sự có mặt và sự khớp nhau giữa các hồ sơ, không kiểm nội dung đúng với thiết kế. Một nguồn sai chép ra nhiều nơi thì càng «nhất quán».

**Cách vá** (repo y khoa, https://github.com/drluanbv175/medical-ebm-automation/pull/781). Sửa tại nơi sinh số, rồi thêm chốt hỏi đúng câu: đơn vị đếm theo thiết kế; ước lượng lấy theo mô hình đã khai; mẫu bằng
chứng của từng mục chuẩn có câu phải nhận và câu không được nhận; kế hoạch phân tích hứa biến nào thì phải có phân tích tính biến đó; mọi hình đi qua một chỗ đổi tên cột
sang nhãn. Tám agent học các luật tương ứng.

**Bảy lần tự làm sai trong lúc vá, ghi lại để khỏi lặp.**

- Siết luật chuẩn báo cáo mà quên bản thảo mẫu của phép thử, nên lượt chạy lớn có 46 phép thử đỏ và 6 lỗi nạp. Đổi luật chấm thì phải chấm lại mọi bản mẫu trong cùng lượt.
- Siết luật xong thì vài phép thử cũ không còn bắt được đột biến của chính nó: câu thử giờ trượt vì lý do khác. Đổi mẫu khớp thì phải đo lại đột biến của mẫu ấy.
- Luật hạ chữ đầu cho nhãn đứng giữa câu lúc đầu viết thường cả tên riêng («charlson», «việt Nam»). So chữ đủ 60 bài giả lập không lộ ra vì không kịch bản nào có nhãn như vậy. Luật chạm tới chữ của người dùng thì phải thử thêm bằng danh sách ca khó tự soạn, không chỉ bằng dữ liệu sẵn có.
- Hàm nhận tên cột nằm trần trong câu nhầm chữ của câu với tên cột: đề tài có cột `can` (cân nặng) thì «nhóm can thiệp» in ra «nhóm cân nặng thiệp». Thử thêm vài tên hay gặp thì luật cũ của bản nộp cũng sai kiểu đó («hiệu chỉnh chiều cao huyết áp», «nhóm ca bệnh bệnh»). Nơi sinh câu phải đánh dấu tên cột ngay lúc viết; nơi đọc câu không đoán lại.
- Thêm một nguồn mới cho đơn vị đếm mà để lại nhánh dự phòng cũ cho cùng giá trị: nhánh cũ thành mã thừa, đột biến của nó sống sót. Thêm nguồn thì bỏ nhánh cũ và trỏ đột biến về nguồn mới.
- Đồ gá của phép thử trả cùng một từ điển cho mọi lần gọi, hàm được thử ghi thêm vào đó, nên bản hỏng vẫn đọc ra đúng. Đồ gá thay bộ đọc tệp phải trả bản sao như tệp thật.
- Phép thử tìm R ngay lúc nạp tệp, để quyết định có bỏ qua hay không. Máy chủ GitHub không có R nên cả tệp không nạp được và ba mục CI đỏ, trong khi trên máy Mac mọi thứ xanh. Trước khi đẩy phải nạp toàn bộ phép thử trong điều kiện giấu R và SPSS; bước này đang được thêm vào bộ kiểm nhanh trước khi đẩy của repo y khoa.

**Phép quét đáng dùng lại.** Liệt kê mọi từ in ra mà dạng hoa thường của nó không có ở hồ sơ nguồn hay ở mã. Một lượt quét 120 văn bản mất khoảng một phút và lộ cả nhóm lỗi chữ viết tắt, công thức, ký hiệu mà đọc bằng mắt đã bỏ qua (chữ «Β» Hy Lạp hoa trông y hệt chữ B).

**Kiểm hồi quy.** Số đo ngày 25/12/2026 trên commit `578fc4a2` của repo y khoa: 73 tệp phép thử của nhánh có 2.722 phép thử đạt, 30 bỏ qua, 0 đỏ khi giấu R và SPSS; nạp toàn bộ 26.540 phép thử không lỗi; 7.487 mã đột biến đều còn khớp mã nguồn; 60 bài giả lập đi trọn G0–G10; CI 76/76 mục xanh.
