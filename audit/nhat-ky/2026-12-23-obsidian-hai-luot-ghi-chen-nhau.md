# 23/12/2026 — Hai lượt ghi kho Obsidian chen nhau, đẻ 1.447 bản lưu làm OneDrive ngừng đồng bộ (BH200)

Bác sĩ, nguyên văn: «lại gặp lỗi đồng bộ». OneDrive mở hộp thoại «A File Can't Be Synced — Another file in the same location has the same
name» trỏ tới một tệp `.bak` trong `_ban-sua-tay/` của kho Obsidian. Cùng loại lỗi với BH195 nhưng đi qua cửa BH195 chưa gác.

## Đo

| Phép đo (23/12/2026) | Kết quả |
|---|---|
| Lượt ghi nền thứ nhất | bắt đầu 19:35, máy tải nặng nên chạy gần 2 giờ |
| Khoá của lượt đó | hết hạn sau 20 phút vì chỉ tính theo tuổi tệp, dù lượt vẫn đang chạy |
| Lượt thứ hai | vào lúc 21:27 khi lượt thứ nhất chưa ghi xong |
| Bản lưu «sửa tay» sinh ra | 575 tệp dấu 19:35, 872 tệp dấu 21:27, thêm 3 tệp lúc 21:36 |
| Nội dung bản lưu so với trang hiện tại | 567 tệp giống hệt; phần còn lại xem được chỉ khác chỗ máy sinh, không thấy chữ viết tay |
| Tệp chờ lên OneDrive | 1.369, đều ở `_ban-sua-tay/`; 21 cặp tên OneDrive nhầm là một |

## Nguyên nhân gốc

1. **Khoá tính theo tuổi, không theo lượt còn sống.** Hai lượt cùng ghi, mỗi bên thấy tệp bên kia vừa ghi khác bản ghi của mình nên kết
   luận «bác sĩ sửa tay» và cất bản lưu.
2. **Tên bản lưu giữ nguyên tiếng Việt**, không qua bộ tránh nhầm tên của BH195. Cả loạt là tệp mới trong một thư mục, đúng điều kiện gây lỗi.
3. Lượt xong sau gỡ khoá mà không hỏi khoá còn là của mình không, nên mở cửa cho lượt thứ ba.

## Sửa (`tools/xuat_obsidian.py`)

- Lượt đang chạy chạm khoá mỗi phút; khoá mang dấu của lượt; chỉ gỡ khoá của chính mình; phóng nền lấy khoá nguyên tử.
- Ngay trước khi ghi, hỏi lại khoá và so bản ghi của kho với lúc bắt đầu. Đã đổi thì không ghi, trả mã 3, lượt sau dựng lại.
- Tên bản lưu không dấu, thêm sáu ký tự băm để hai đường dẫn chỉ khác dấu không đè nhau.
- Quá 20 bản lưu trong một lượt thì phần còn lại để ngoài OneDrive và in cảnh báo: hàng trăm tệp «bị sửa» cùng lúc không phải tay người.

## Gỡ kẹt

Dời 1.369 bản lưu OneDrive chưa ghi nhận ra ngoài OneDrive, không xoá tệp nào, có sổ băm đối chiếu. Đo lại bằng
`tools/obsidian_suc_khoe.py`: 0 tệp chờ lên, 0 cặp nhầm tên.

## Kiểm

10 test mới; 11 đột biến đều bị bắt; 1.291 test liên quan kho Obsidian đạt; chốt BH200.

## Bài học

1. Khoá theo tuổi chỉ đúng khi lượt chạy luôn ngắn hơn hạn. Lượt dài phải tự báo còn sống, và phải hỏi lại khoá ngay trước khi ghi.
2. Vá một lỗi tên tệp thì phải liệt kê MỌI chỗ sinh tên trong cùng cây, kể cả bản lưu và tệp phụ.
3. Cơ chế an toàn (cất bản sửa tay) cũng cần trần: chạy nhầm hàng loạt thì chính nó thành sự cố.
