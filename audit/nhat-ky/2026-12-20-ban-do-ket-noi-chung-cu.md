# 20/12/2026 — Bản đồ kết nối chứng cứ: chuỗi lập luận của từng vấn đề thành một lớp của vault

**Bối cảnh.** Bác sĩ yêu cầu, nguyên văn ngày 20/12/2026:

> «Các chứng cứ đã được trình bày trong Obsidian đã đúng chuẩn tốt nhất,xây dựng bản đồ kết nối chứng cứ đã hoàn thiện và thể
> hiện được tính tư duy logic và khoa học»

Bản đầu được dựng tay trong «Ghi chú của tôi/Bản đồ kết nối chứng cứ/» bằng một tệp Python đọc lại Markdown của vault. Bác sĩ
duyệt tiếp: «Đưa vào hệ thống».

## Vì sao phải đưa vào hệ thống

- Bản dựng tay chỉ là ảnh chụp: kho sinh lại thì nó cũ, không ai chạy lại (trái KN-05, KN-07).
- Nó đọc ngược Markdown do hệ sinh. Vault là gương MỘT chiều (KN-01), nên đọc ngược dễ lệch khi khuôn trang đổi.
- Nó in ngày chạy, nên mỗi lần chạy lại đều đổi tệp (trái KN-11).

## Cách làm (PR nhánh `feat/obsidian-ban-do-ket-noi-20261220`)

- Thêm lớp `tools/obsidian_ket_noi.py` (hàm thuần, tất định). Đầu vào là `VanDe` của lớp hồ sơ vấn đề, không đọc lại Markdown.
  Lớp dùng lại luật sẵn có của hệ:
  - trạng thái tri thức: `obsidian_khoang_trong.trang_thai`;
  - tầng thiết kế: `obsidian_van_de._loai_thiet_ke`;
  - chỗ đứt sáu khâu: `obsidian_van_de.cho_dut`.
- Lớp sinh các tệp sau trong «01 Chỉ mục»:
  - «Bản đồ kết nối chứng cứ» (.md và .canvas);
  - «Kiểm tra logic chứng cứ.md»;
  - «Lập luận theo vấn đề/<tên vấn đề>.canvas», mỗi vấn đề một tệp.
- Nối vào `xuat_obsidian.py`:
  - nạp bằng `nap_module`; không nạp được hoặc thiếu lớp khoảng trống ⇒ lớp TẮT, không mục nào xuất hiện nửa vời;
  - trang đầu có liên kết tới lớp;
  - hồ sơ vấn đề có liên kết «🗺 Sơ đồ lập luận», nên `obsidian_van_de.PHIEN_BAN` tăng từ 5 lên 6;
  - `da_cu` báo «cũ» khi vault chưa có trang, để lượt nền đầu tiên sau khi gộp tự dựng.
- Thẻ canvas đi qua cùng cửa ra chữ với ghi chú .md (`TBC.chuan_hoa_md` và tên hiển thị chủ đề). Chỉ ngày cập nhật mới nhất của
  dữ liệu được in ra, không in ngày chạy.
- Liên kết tới trang của chính lớp viết bằng đường dẫn, không theo tên. Lý do: bản dựng tay cũ trong «Ghi chú của tôi» trùng tên,
  liên kết theo tên sẽ trỏ mơ hồ.

## Bài học đo trên kho thật

1. **Văn bản nhiều khuyến cáo không phải mâu thuẫn.** Hướng dẫn, đồng thuận và nhãn thuốc là văn bản chứa nhiều khuyến cáo. Đo
   bản tay: 23/23 cặp vấn đề «Áp dụng ngay ↔ Chưa đủ» trên cùng nguồn đều thuộc loại này, và 109/121 nguồn hệ gắn
   `lech_decision` cũng vậy. Vì thế cờ ⚡, cạnh đỏ, B3 và B4 chỉ tính trên nghiên cứu gốc (tổng quan hệ thống/phân tích gộp, RCT,
   quan sát). Văn bản nhiều khuyến cáo được đếm riêng ở B3b và ghi rõ là không mâu thuẫn.
2. **Số thứ tự «### N.» của ghi chú chủ đề không phải mã ITEM.** Bản tay đầu ghép theo số thứ tự và báo 356 «lệch» giả. Lớp hệ
   thống dùng `Muc.ma` của dashboard, nên không cần ghép.
3. **«Không phân hạng» không có nghĩa là yếu.** 3.798/5.270 mục không phân hạng; phần lớn là hướng dẫn, nhãn thuốc hoặc mục «Cân
   nhắc». B5 chỉ đếm nghiên cứu gốc đã dùng để ra quyết định mà chưa gắn GRADE.

Số đo chạy thử trên kho thật (không ghi), mã nhánh này:

| Đo | Giá trị |
|---|---|
| Vấn đề · mục · nguồn PMID/DOI | 176 · 5.270 · 3.327 |
| Tệp mới · đổi · xoá | 179 · 182 · 0 |
| Canvas: lỗi định dạng / id / cạnh hỏng · thẻ chồng nhau | 0 · 0 (177 canvas, 6,2 MB) |
| Liên kết wiki của lớp hỏng · neo tới thẻ khuyến cáo hỏng | 0/15.463 · 0 |
| B1 Áp dụng trên GRADE Thấp/Rất thấp · B2 Chưa đủ trên Cao/TB | 81 · 59 |
| B3 đối nghịch trên nghiên cứu gốc · B3b cặp văn bản nhiều khuyến cáo | 0 · 23 |
| B4 nghiên cứu gốc lệch quyết định giữa vấn đề | 11 (thêm 84 văn bản nhiều khuyến cáo, không tính) |
| B5 · B6 · B7 · B8 | 327 · 19 · 248 · 106 vấn đề đứt khâu |

Các phép kiểm B là phép đo để bác sĩ xem, không phải phán quyết. Hệ không đổi `decision` hay `gradeLevel`.

## Chốt

- `tools/test_obsidian_ket_noi_20261220.py`: 19 test, đột biến 28/28 trên ba tệp (mô-đun, điểm nối `xuat_obsidian`,
  `obsidian_van_de`).
- Dữ liệu giả manifest «tươi» của sáu bộ test `da_cu` cũ được thêm trang mới. Chỉ sửa dữ liệu giả, không nới khẳng định.
- Bộ test Obsidian: 995 đạt, 2 bỏ qua.

## Sự cố OneDrive trên bản dựng tay (bác sĩ báo cùng ngày)

OneDrive hiện hộp thoại «A File Can't Be Synced — Another file in the same location has the same name or has different
capitalization» cho tệp «Ghi chú của tôi/Bản đồ kết nối chứng cứ/Lập luận/Tiên lượng người loãng xương hoặc đã gãy xương do yếu
xương theo dõi ngoại trú.canvas».

Đo bằng `URLResourceValues` của File Provider (`ubiquitousItemIsUploaded`, `ubiquitousItemUploadingError`):

| Đo | Kết quả |
|---|---|
| Toàn vault | 4.568 tệp đã lên OneDrive |
| Lỗi tải lên | 1, ở `.claude/state/session-events.jsonl` (lỗi mạng tạm của nhật ký phiên, không phải nội dung) |
| Thư mục bản dựng tay | 184/184 tệp đã lên; mất đúng 1 tệp: tệp bị báo lỗi, 175/176 sơ đồ còn lại |

- Không có tên nào trùng khi bỏ hoa/thường và chuẩn hoá NFC. Không có biến thể tên nào của tệp này xuất hiện trong lịch sử phiên.
- Nguyên nhân khả dĩ nhất: bản dựng tay ghi đè 179 tệp tại chỗ nhiều lượt liên tiếp trong khi OneDrive còn đang tải lên.
- Lớp hệ thống không có rủi ro này:
  - tên tệp do `obsidian_van_de.dat_ten` đặt, duy nhất theo NFC + không phân biệt hoa/thường;
  - ghi nguyên tử (`ghi_nguyen_tu`);
  - chỉ ghi tệp có đổi theo manifest.
- Thêm khẳng định vào test tích hợp: mọi đường dẫn vault sinh ra phải khác nhau theo NFC + casefold.
- Sau khi ghi vault thật, kiểm trạng thái tải lên của mọi tệp của lớp.

## Còn hở (nói thật)

- Bản dựng tay cũ vẫn nằm trong «Ghi chú của tôi/Bản đồ kết nối chứng cứ/». Hệ không ghi vào thư mục này (KN-03); xoá hay giữ là
  việc của bác sĩ.
- Bố cục canvas đã đo bằng máy (không chồng thẻ, cạnh hợp lệ) nhưng chưa có ai mở trong ứng dụng Obsidian, vì phiên này không
  được phép dùng máy tính.
