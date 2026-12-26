# 26/12/2026 — Máy tính đúng nhưng trang kết quả làm người đọc hiểu sai

**Phát hiện.** Chạy trọn một kế hoạch phân tích trên dữ liệu mô phỏng rồi đọc từng trang như người sẽ dùng nó: chỉ mục, mọi trang kết quả, biểu đồ, bản thảo. Mọi phép kiểm tự động đều xanh, vì chúng so con số với con số; không phép nào hỏi người đọc sẽ hiểu ra gì.

| Người đọc thấy | Thực ra |
|---|---|
| «OR 2.345» ở hàng có p rất nhỏ | 2,345. Hàng không có p nhỏ thì in đúng dấu phẩy |
| «p = 0» ở bảng giả định mô hình | p nhỏ hơn 0,001, tóm tắt làm tròn bốn chữ số thành 0 |
| Cột «OR hiệu chỉnh» của mô hình chỉ có phơi nhiễm | OR thô |
| Tỷ số của một phơi nhiễm đo bằng số | Tỷ số cho mỗi k đơn vị, trang không nói k |
| Nhiều dòng cùng in «PR hiệu chỉnh» | Mỗi dòng là của một biến khác nhau; đọc ra như hiệu ứng chính |
| «VIF lớn nhất» nhỏ hơn một số ngay trong bảng | Số đó chỉ tính các biến không có GVIF |
| Bảng có ô rất ít người | Trang nội bộ chưa che; chép thẳng ra báo cáo là phạm quy tắc công bố |
| Phân tích bổ sung: ô ước lượng trống, chỉ có tên khoá máy | Có đủ ước lượng, khoảng tin cậy, p trong tệp gốc |
| Phân tích phụ có p, không có nhãn «thăm dò» | SAP §8 đòi nhãn; chỉ mục không mang p nên bộ gắn nhãn không thấy |
| Trang kết quả là khối JSON cắt ở ký tự 20.000, không báo | Số nằm sau chỗ cắt không truy được từ trang |

**Nguyên nhân gốc của «2.345».** Bộ đổi dấu thập phân phải phân biệt 2.345 (hai phẩy ba) với 712.345 (đồng). Nó tìm trong cùng dòng một số không thể là nhóm nghìn, ví dụ 0.0006. Từ khi giá trị p được in sẵn thành «< 0,001» trước bước đổi, dòng mất bằng chứng duy nhất nên con số bị giữ nguyên. Hai bước đều đúng khi đứng riêng; ghép lại thì hỏng đúng ở những hàng có kết quả mạnh nhất.

**Cách vá** (repo y khoa).

- Bên đổi p nói lại cho bộ đổi dấu là đã thấy bằng chứng; bộ đổi không phải đoán từ dòng đã sửa.
- Mỗi loại phân tích bổ sung có một hàm rút ước lượng cho chỉ mục và một bảng cho bản thảo. Phép thử đỏ khi thêm loại mới mà thiếu một trong hai.
- p bằng 0 in «< 0,001» ở mọi nơi, và cổng G7 so bằng đúng cách viết đó.
- Trang kết quả dựng bảng bằng cùng hàm với bản thảo; số nguyên văn để trọn ở cuối trang.
- Biểu đồ: nhãn ngắn kèm mã tra bảng, thước đo chung nằm ở tên trục, trục vừa với số liệu.
- Ô ước lượng và dòng của biểu đồ đứng tên biến mà con số nói tới. Chỉ mục và trang kết quả tự nói là bản nội bộ, số gửi ra ngoài lấy từ bản thảo.

**Điều rút ra.** Đọc một lượt sản phẩm cuối như người dùng thật tìm ra mười lỗi mà hàng nghìn phép thử không thấy. Phép thử dựng từ mẫu nhỏ cũng bỏ sót: mẫu cũ không có hàng nào vừa có p rất nhỏ vừa có ước lượng ba chữ số thập phân.

**Bẫy khi viết phép thử.** Kho mã là kho công khai. Phép thử viết ngay sau khi đọc kết quả mô phỏng của một đề tài rất dễ chép luôn con số của đề tài đó. Trước khi đẩy phải soi lại phần mới và đổi sang số tự đặt; một tệp mẫu cũ còn giữ nguyên một mệnh đề kế hoạch phân tích, nay đã thay.

**Kiểm hồi quy.** `tests/test_chi_muc_uoc_luong_bo_sung_20261226.py` và sổ `config/dot_bien/chi-muc-ket-qua-g6-20261226.json` (63 đột biến, đều bị bắt) ở repo y khoa.

Cần bác sĩ kiểm chứng.
