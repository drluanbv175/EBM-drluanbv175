# 22/12/2026 — Vault Obsidian: khoảng trống chứng cứ viết bằng nhãn và số đếm, người khám đọc không ra lập luận

**Bối cảnh.** Bác sĩ gửi ảnh trang van tim: «Cách ghi khoảng trống như vậy không thể tư duy được vấn đề gì»; «Cách trình bày vấn đề trên đọc cũng không
hiểu và tư duy được cho thực hành lâm sàng dựa trên chứng cứ»; «Với cách trình bày vấn đề này sẽ không hiểu được chứng cứ đó, không thể hiểu là đang trình
bày gì và khi đọc vào thì thông tin rất mù mờ».

**Nguyên nhân gốc.** Bốn khối trên trang cho người khám được viết cho người quản lý kho: bảng khoảng trống in nhãn phân loại và điểm hạng; «Dòng chảy
chứng cứ» in số đếm sáu khâu; «Thay đổi so với bản trước» in sơ đồ «+0 nguồn mới»; «Chủ đề liên quan» in «Nhóm 19» và tên tệp. Số đúng, nhưng không câu nào nói
đã biết gì, vì sao chưa chắc và lúc này nên làm gì.

**Đã sửa (khuôn 9).**

| Khối | Trước | Sau |
|---|---|---|
| Khoảng trống | nhãn, hạng, loại | câu hỏi lâm sàng · đã biết · vì sao chưa chắc · lúc này nên · quyết định sẽ đổi khi |
| Dòng chảy | bảng đếm sáu khâu | «Chứng cứ của chủ đề mạnh đến đâu»: khuyến cáo, chứng cứ đứng sau, lợi ích đo được, điều cần nhớ |
| Thay đổi | sơ đồ và bảng số | khuyến cáo nào đổi, từ gì sang gì, vì nguồn nào; không đổi thì một câu |
| Chủ đề liên quan | mã nhóm, tên tệp | hai bên cùng dựa chứng cứ nào, kết luận khác nhau ở đâu |

**Lỗi thật bắt được khi viết phép thử.**

1. Hàm tách vế nhận một dấu cách làm dấu tách (`"; | · | | ".split("|")`), câu bị chặt thành từng chữ, nên «vì sao chưa chắc» mất hạn chế mà nguồn đã nêu.
   Đo trên 1.093 mục: số mục chỉ còn câu chung về thiết kế giảm từ 354 xuống 190 sau khi sửa.
2. Điểm mạnh («nguy cơ sai lệch thấp», «đồng thuận 100%») bị liệt kê như lý do chưa chắc.
3. 60 mục đã thẩm định trên toàn văn vẫn bị báo «mới đọc bản tóm tắt» vì chữ cũ còn trong căn cứ phân hạng.
4. Trang chuyên khoa đếm một câu hỏi nhiều lần khi nó nối tới nhiều vấn đề, nên tổng thành phần không khớp tổng.

**Đo.** 1.093 mục của 164 chủ đề được diễn giải; bản dựng thử 4.538 tệp, không lộ thông tin định danh. Kiểm đột biến 49/49 bắt.

**Phòng tái diễn.** Luật ở tầng 2 `chung-cu-chi-tiet.md` §6.5 («Chỗ chưa chắc phải đọc ra được lập luận»): khối mới nói về khoảng trống phải gọi
`tools/dien_giai_khoang_trong.py`; phép thử chặn nhãn máy, số đếm nội bộ và câu bị cắt giữa chừng trên trang cho người khám.
