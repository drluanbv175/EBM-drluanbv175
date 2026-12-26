# 26/12/2026 — Cỡ mẫu tính 1:1 cho đề cương 2:1, và câu dẫn y văn không nguồn mà cổng vẫn xanh

**Phát hiện.** Sau khi bản gửi đi đã đúng thể lệ, đọc tiếp 59 bài thử như một phản biện: có tính lại được cỡ mẫu không, câu nào dẫn y văn mà không có nguồn, con số này nói về điều gì.

| Lỗi | Số bài | Vì sao không chốt nào thấy |
|---|---|---|
| Đề cương chọn 2 chứng cho 1 ca, hoặc hai nhóm phơi nhiễm không đều, mà cỡ mẫu tính như 1:1. Bài bệnh–chứng: 193 ca và 385 chứng chỉ có lực 78,6%, đúng phải là 201 và 402 | 7 | Cổng cỡ mẫu tính lại đúng công thức mà bộ tính đã dùng, không hỏi tỷ lệ nhóm có khớp thiết kế không |
| Câu dẫn y văn hoặc hướng dẫn mà không có số tham khảo («được nêu trong y văn», «theo hướng dẫn hiện hành») | 26 | Phần Giới thiệu chưa từng được xét; mẫu tìm chỉ biết «nhiều nghiên cứu cho thấy» |
| Phép đo đòi trích dẫn cho số liệu của chính bài | 57 | Luật viết cho đề cương, áp nguyên cho bài đã có kết quả |
| Tóm tắt để nguồn dữ liệu, cách phân bổ, cách xây mô hình, công cụ đánh giá nguy cơ sai lệch sau kết quả | 27 | Chuẩn báo cáo chỉ hỏi có hay không, không hỏi thứ tự |
| Mục Kết cục chính mở bằng «Nhóm chăm sóc thường quy: 57/118 (48,3%)» mà không nói 57 người đạt điều gì | 21 | Không phép đo nào hỏi câu này |
| Thử nghiệm viết «giá trị không có liên quan» cho hiệu số của hai nhóm | 12 | Như trên |
| Câu trỏ tới «Bảng 2b», số của bản nháp, trong khi bài không có bảng đó | 1 | Bộ kiểm chỉ hỏi bảng có được nhắc không, không hỏi chiều ngược lại |
| Tóm tắt bài hỗn hợp mất câu của cấu phần định tính sau khi rút gọn | 1 | Bước rút gọn chỉ giữ câu mang số |

**Nguyên nhân gốc.** Phép đo hỏi «có mục này không» mà không hỏi «người đọc có hiểu, có tính lại được không». Lỗi cỡ mẫu còn sâu hơn: bộ tính và cổng dùng chung một giả định ngầm (hai nhóm bằng nhau), nên tính lại bao nhiêu lần cũng khớp. Hai đề tài thật không dính lỗi này.

**Cách vá** (repo y khoa). Cỡ mẫu lấy tỷ lệ hai nhóm từ thiết kế đã chốt, in số người từng nhóm và cơ sở của từng giả định; cổng báo khi đề cương ghi 2:1 mà phép tính dùng 1:1. Luật trích dẫn có chế độ riêng cho bài đã có kết quả: Giới thiệu xét chặt, Phương pháp và Bàn luận chỉ xét câu nhắc tới tài liệu khác, số của chính bài không đòi nguồn. Cổng bản thảo chấm cả bản gửi đi. Tự kiểm bảng, hình hỏi cả hai chiều. Bài ca–thuần tập nêu chênh lệch tỷ suất tuyệt đối theo STROBE mục 16c (bản giải thích, PMID 17941715: điều người đọc cần là số ca thêm trên mỗi đơn vị thời gian dùng).

**Những lần tự làm sai trong lúc vá.**

- Hai mã đột biến sống sót vì phép thử 2:1 dùng con số vốn đã chia hết cho 3, làm tròn đúng hay sai đều ra một kết quả. Ca thử phải là ca mà hai cách làm cho ra số khác nhau.
- Đổi thứ tự Tóm tắt làm nhãn «Số người được phân bổ» rơi sang phần phương pháp ở bản bốn phần, vì bản đó suy phần theo vị trí. Đổi thứ tự ở nguồn thì tìm mọi nơi đang suy nghĩa từ thứ tự.
- Câu mẫu dẫn khuyến cáo năm 2027 bị bộ giả lập đổi thành 2026: bộ này lùi mọi năm từ 2027 về quá khứ để lịch thu thập đã diễn ra. Năm của tài liệu không phải mốc kế hoạch.
- Báo «32/59 bài» sai thứ tự Tóm tắt, đếm lại còn 27: kịch bản quét tính cả ba bài đặt đúng chỗ và hai bài nó không cắt được chương. Mở vài bài trong danh sách trước khi báo con số.
- Một phép thử cũ soi dòng mã nguồn để kiểm thứ tự, nên đỏ khi đổi cách ráp dù kết quả đúng. Đã thay bằng phép thử trên bản thảo sinh ra.
- 238 mã đột biến được trỏ từ cả tệp sang đúng phép thử bắt nó để giảm tải CI. Hai mã trỏ nhầm: chốt «đề tài tạm» đánh đỏ oan phép thử đầu tiên tạo `exports/` trên bản mới tải, nên mã nào chạy lúc đó cũng thấy đỏ ở đúng phép thử ấy. Chốt đã sửa; trỏ xong thì đo lại bằng chính bộ kiểm đột biến, đừng tin lượt dò.

**Kiểm hồi quy.** Số đo ghi ở mô tả PR của repo y khoa.
