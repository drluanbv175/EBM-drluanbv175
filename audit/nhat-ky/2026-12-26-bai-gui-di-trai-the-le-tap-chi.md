# 26/12/2026 — Bài gửi đi trái thể lệ tạp chí mà mọi cổng vẫn xanh

**Phát hiện.** Đọc 59 bản gửi đi của bài giả lập như một phản biện cầm thể lệ của Tạp chí Y Dược Thực hành 175. Bài nào cũng trái thể lệ ở ít nhất ba điểm, trong khi G7, G9 và lượt chạy xuyên suốt đều xanh.

| Lỗi | Số bài | Vì sao không chốt nào thấy |
|---|---|---|
| Tóm tắt 267–804 từ (thể lệ 250), 9–16 nhãn thay cho bốn phần | 59 | Bộ kiểm thể lệ có từ 19/11/2026 nhưng không cổng nào gọi, lại đọc bản làm việc |
| Không có tên bài, tóm tắt tiếng Anh; tên bài quá 30 từ | 59; 28 | Như trên |
| 519 bảng và 472 hình không câu nào nhắc tới | 59 | Bộ kiểm chỉ hỏi bảng có số thứ tự không |
| Cột p ở Bảng 1, trái STROBE (mục 14a) và CONSORT 2025 (mục 25) | 17 | Một phép thử 29/07/2026 cố ý cho phép ở thiết kế quan sát |
| «KTC» không được giải nghĩa ở thân bài | 56 | Nghĩa có ở chú giải bảng của bản làm việc, mất ở bản gửi đi |
| Một khái niệm hai cách gọi («khoá» và «khóa», «nhóm nhỏ» và «phân nhóm», «mất dấu» và «mất theo dõi») | 59 | Mỗi bộ sinh có chữ riêng |
| Danh sách nguồn sai lệch chép lại nguyên ở Điểm mạnh | 37 | Hai bộ sinh cùng lấy một bảng |

**Nguyên nhân gốc.** Công cụ kiểm có nhưng không nằm trên đường đi của bài: không cổng nào gọi thì với dây chuyền hằng ngày nó không tồn tại. Và mọi phép đo đọc bản làm việc, không đọc tệp sẽ gửi.

**Cách vá** (repo y khoa, PR [784](https://github.com/drluanbv175/medical-ebm-automation/pull/784)). Bản gửi đi được sửa về cách trình bày theo thể lệ: rút Tóm tắt bằng cách bỏ mảnh, đổi cách ghi trích dẫn và đề mục, đưa bảng vượt giới hạn sang tệp bổ sung. Máy không viết lại câu nào của tác giả, không đặt tên bài, không dịch tóm tắt thay; phần đó là ô chờ nêu đúng khoá phải điền. G7, G9 và lượt chạy xuyên suốt đọc cùng một phép đo trên bản gửi đi.

**Những lần tự làm sai trong lúc vá.**

- Rút Tóm tắt theo số từ làm rơi mục chuẩn báo cáo ở vài bài. Nay mỗi lần bỏ một mảnh đều chấm lại chuẩn trước khi nhận.
- Ba đột biến lọt vì phép thử chỉ hỏi kết quả cuối giống nhau; phải thêm ca mà hai cách làm cho ra chữ khác nhau.
- Lượt giả lập trên máy tắt R cho giống máy GitHub, nên bỏ kịch bản PLS-SEM và ghi «59/59». CI có R, chạy kịch bản thứ 60 và đỏ ngay: tiêu chí STROBE 15 chỉ nhận «số ca, tỷ lệ», còn kết cục của bài là điểm trung bình. Máy có đủ gói R để chạy kịch bản đó. Tập hợp thiếu một phần tử đã biết thì phải nêu tên phần tử thiếu, rồi chạy riêng nó.
- Kịch bản cắt ngang gốc được thêm tên bài và tóm tắt tiếng Anh của riêng nó, và bảy kịch bản khác thừa hưởng nguyên. Bài PLS-SEM sập vì câu tiếng Anh ấy đòi số người có huyết áp được kiểm soát. Thêm dữ liệu vào một kịch bản gốc thì đếm ngay bao nhiêu kịch bản khác nhận theo.
- Bộ kiểm nhanh trước khi đẩy xanh mà phép thử cân mảnh đột biến vẫn đỏ (dự báo 36,3 phút, trần 36), vì bộ kiểm nhanh không gọi phép thử đó. Nguyên nhân là 67 đích ghi số tròn ước lúc máy nặng tải; đo lại thì còn 35,0. Nay bộ kiểm nhanh gọi phép thử này.

**Đảo một quyết định cũ.** Phép thử 29/07/2026 cho kiểm định đặc điểm nền ở nghiên cứu quan sát. Đọc lại bản giải thích STROBE (PMID 17941715, mục 14a: không nên dùng kiểm định ý nghĩa trong bảng mô tả) thì quyết định đó trái chuẩn. Đề tài nào cần cột p thì khai trong khung Bảng 1 của SAP trước khi khoá.

**Kiểm hồi quy.** 133 phép thử mới; 181 mã đột biến mới và 11 mã đổi đều bị bắt; 359 tệp phép thử dùng các mô-đun đã đổi, rồi 191 tệp chạy lại sau lần sửa cuối, đều đạt. Bài PLS-SEM chạy trọn vòng với R thật và đạt. Số đo ngày 26/12/2026.
