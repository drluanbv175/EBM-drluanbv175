# 20/12/2026 — OneDrive đứng hàng tải lên vì sơ đồ lập luận trùng tên bản dựng tay cũ

**Bối cảnh.** Bác sĩ báo bốn lần hộp thoại OneDrive «A File Can't Be Synced — Another file in the same location has the same name
or has different capitalization»:

- ba lần đầu ở «Ghi chú của tôi/Bản đồ kết nối chứng cứ/Lập luận/Tiên lượng người loãng xương hoặc đã gãy xương do yếu xương theo
  dõi ngoại trú.canvas» (bản dựng tay);
- lần thứ tư ở đúng tên đó trong thư mục của lớp hệ thống «01 Chỉ mục/Lập luận theo vấn đề/».

Bác sĩ nói nguyên văn: «Vẫn là cái lỗi đó,hãy sửa lại tên cho phù hợp và đồng bộ vào Obsidian».

## Đo (chỉ đọc bản chép của CSDL OneDrive)

| Nguồn | Đo được |
|---|---|
| `~/Library/Application Support/OneDrive/settings/Personal/SyncEngineDatabase.db` | `max(lastChange)` = 06:15:43, nghĩa là không tệp nào thay đổi sau 06:15 lên được máy chủ, kể cả 178 hồ sơ vấn đề và 179 tệp của lớp mới. Thư mục cũ chỉ có 9/179 tệp từng lên |
| `~/Library/Group Containers/UBF8T346G9.OneDriveStandaloneSuite/.Dbfs.Dbfs_Personal.noindex/dbfs.db` | Mục cũ 1335567 (tên trên) treo `pending=1`; 177 con của thư mục cũ `pending=1`; 458 mục chờ toàn vault. Trong thư mục mới, `name_hash` không trùng |
| OneDrive web | «01 Chỉ mục» không có «Lập luận theo vấn đề», không có hai trang bản đồ |

- Khởi động lại app OneDrive và xoá thư mục cũ trên web đều KHÔNG gỡ được.
- Các phép chuẩn hoá (casefold, upper, NFKC, bỏ dấu) không tìm ra tên nào trùng tên này trong 176 sơ đồ.
- Kết luận: mục cũ cùng tên còn treo trong hàng chờ của OneDrive, và mọi tệp mang đúng tên đó đều bị chặn. Cơ chế bên trong OneDrive
  không đọc được: đây là suy luận từ hai CSDL, không phải chứng minh.

## Sửa

- `tools/obsidian_ket_noi.py`: thêm `ten_so_do` / `DUOI_SO_DO`. Sơ đồ lập luận nay tên «<tên vấn đề> — lập luận.canvas»: khác tên
  mọi ghi chú/canvas khác, khác cả 177 mục cũ đang treo. Mọi đường dẫn đi qua `duong_lap_luan`, nên liên kết ở hồ sơ vấn đề, bản đồ
  và trang kiểm tra đổi theo.
- Tên tệp được cắt để không vượt 240 byte UTF-8 (tiếng Việt 2–3 byte/ký tự; giới hạn 255 byte của APFS/NTFS/OneDrive).
- Chưa sơ đồ nào lên máy chủ, nên đổi tên không tạo tải lên thừa.

## Chốt

- `test_ten_so_do_khac_ten_van_de_va_trong_tran_byte` và hai khẳng định đường dẫn được cập nhật theo tên mới.
- Đột biến 4/4: bỏ đuôi, bỏ trần byte, bỏ cắt dấu chấm, `duong_lap_luan` không gọi `ten_so_do`.
- Sau khi gộp: chạy `xuat_obsidian.py --ap-dung` rồi khởi động lại OneDrive. Kiểm trên web rằng «Lập luận theo vấn đề» có đủ sơ đồ,
  và kiểm `max(lastChange)` của SyncEngineDatabase đã vượt mốc 06:15.

## Bài học

`ubiquitousItemIsUploaded` của File Provider báo «đã lên» cho tệp mà máy chủ chưa có. Kiểm đồng bộ thật phải đối chiếu máy chủ (web)
hoặc `SyncEngineDatabase.db`, không dựa riêng cờ File Provider.
