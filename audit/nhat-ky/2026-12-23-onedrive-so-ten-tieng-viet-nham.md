# 23/12/2026 — OneDrive trên Mac nhầm hai tên tiếng Việt khác nhau là một rồi tự ngắt (đính chính ba chẩn đoán 20–21/12)

**Đính chính cho** `2026-12-20-onedrive-ket-ten-so-do-lap-luan.md` (đuôi tên), `2026-12-20-onedrive-ngat-o-trung-ten-thu-muc-so-do.md`
(thư mục hỏng) và `2026-12-21-onedrive-tep-tai-che-so-do-lap-luan.md` (xoá rồi tạo lại). Cả ba sửa ở chỗ khác nên lỗi quay lại lần thứ tư.

Bác sĩ, nguyên văn: «Lại phát sinh lỗi đồng bộ Endnote như trước đây», kèm ảnh hộp thoại OneDrive «A File Can't Be Synced — Another file in
the same location has the same name or has different capitalization» trỏ tới một thẻ khám của kho Obsidian. Lỗi không liên quan tới EndNote.

## Đo (nhật ký OneDrive giải mã tại chỗ, bản chép; không ghi gì vào OneDrive)

| Phép đo | Kết quả |
|---|---|
| Lượt mở 17:15 và 17:17 ngày 23/12 | hai lệnh thêm tệp KHÁC NHAU bị gộp làm một: «Tiên lượng — Người loãng xương…» và «Tiên lượng — Người lớn viêm phổi…» ⇒ `FoundSameNamesUnderFolder` ⇒ ngắt đồng bộ |
| Tái hiện bằng `CFStringCompare`, cờ 17 (không phân biệt hoa thường, so theo chữ hiển thị) | hai tên đó: hỏi chiều nào cũng nhận «đứng sau» — phép so tự mâu thuẫn |
| Các sự cố 20/12 và 21/12 | cùng một luật: «…người loãng xương…» với «…người lớn…»; «Thuốc điều trị…» với «Thừa cân…» |
| 681.764 cặp tên trên toàn OneDrive | luật viết bằng Python khớp macOS, 0 lệch |

## Nguyên nhân gốc

Hai tên giống nhau tới một chữ; ở đó một tên có **chữ trơn đứng ngay trước chữ có dấu** («l**oã**ng», «Th**uố**c»), tên kia có **dấu ngay tại
chữ đó** («l**ớ**n», «Th**ừ**a»). Phép so tên của macOS cho cả hai «đứng sau» nhau. OneDrive xếp hàng tệp chờ tải lên theo phép so này nên coi
hai tệp mới là một. Chỉ xảy ra khi **cả hai cùng là tệp mới trong một mẻ**; tệp đã lên từ trước thì cập nhật bình thường.

Lần này do lớp thẻ khám nhanh (PR 896) thêm 175 tệp một lúc, trong đó ba cặp thuộc diện này.

## Sửa

- `tools/ten_tep_onedrive.py` — luật nhầm tên, phép tách tên, lệnh quét chỉ đọc `python3 tools/ten_tep_onedrive.py <thư mục>`.
- Tên trang vấn đề và thẻ khám được tách ngay khi đặt: chèn dấu « · » trước chữ gây nhầm. Tên đang có trên đĩa giữ nguyên, chỉ đổi tên mới.
- Lưới đỡ cho mọi tên khác: hai tệp mới dễ nhầm thì mỗi lượt chỉ tạo một, tệp kia chờ 6 giờ (`cho_tach` trong manifest, có in ra).
- `tools/obsidian_suc_khoe.py` nêu cặp tên dễ nhầm đang cùng chờ lên.
- Chốt BH195; test đối chiếu với chính macOS.

## Bài học

1. Đổi đuôi, đổi thư mục, dời tệp đều làm lỗi *tạm hết* vì mẻ tải lên thay đổi, không vì trúng nguyên nhân. «Hết lỗi» sau một lần sửa chưa
   phải bằng chứng cho chẩn đoán; phải tái hiện được lỗi rồi mới kết luận.
2. Hộp thoại chỉ nêu MỘT tệp. Phải tìm tệp thứ hai trong nhật ký (đối chiếu mã lệnh thêm tệp với tên).
3. Thêm một họ tệp tên tiếng Việt hàng loạt vào OneDrive thì quét cặp tên trước.
4. Dời tệp gây kẹt lúc OneDrive đang tắt: lượt mở ngay sau có thể vẫn thấy tệp cũ (đo: quét kho sớm hơn tin xoá 3 giây) và lỗi thêm một lần.
