# 14/12/2026 — EndNote kẹt ghi lần hai trong hai ngày, ~6 giờ không giác quan nào báo

**Bác sĩ báo:** «Cổng kết nối hệ thống với Endnote và Obsidian bị lỗi hãy kiểm tra và hoàn thiện;Vấn đề này đã được khoá cổng».

## Đo được

- Bước ⑧ của bộ năm (`xuat_goi_cap_nhat.py` cho dashboard suy thượng thận 20261214, 19:01):
  - NHẬP HỤT 2/2 bài (PMID 41874506 · 36149449);
  - 24 lần ghi Abstract «đọc lại không khớp»;
  - bản ghi tổng hợp chủ đề `loi_ghi`.
- Bản sao chỉ đọc của `sdb.eni`: bản ghi được lưu sau cùng lúc **13:33:21**; sau đó không lần ghi nào được lưu.
- Tiến trình EndNote pid 23633 đã chạy từ 04:58 cùng ngày.
- Hiện tượng giống sự cố 13/12 (`2026-12-13-gan-endnote-phien-ket-ghi.md`): lệnh AppleScript chạy không báo lỗi nhưng không lưu gì.
- Sáng 14/12 lúc 04:50 cũng đã có một lần như vậy («Database Is Read-Only», ghi Abstract 42 bản đều không khớp). Lần đó hết sau
  khi khởi động lại EndNote.
- Các phép đo đều xanh, nên không ai biết đang kẹt:
  - `nguyen_tac_ket_noi.py kiem --chay`: 312 chốt, 369 test đạt;
  - `endnote_suc_khoe` không cảnh báo (`giao_dich_mo` null);
  - hòm việc không có dòng nào;
  - `doi_chieu_ba_noi.py --kiem` mã 0.
- Phía Obsidian chạy đúng: `xuat_obsidian.py --kiem` mã 0, vault đã có ghi chú bản 20261214.

## Nguyên nhân gốc phía hệ

Ở đây cổng báo xanh trong khi đang hỏng. Kiểu hỏng «phiên EndNote kẹt ghi» chỉ được phát hiện bên trong một lượt ghi, bằng
cách đọc lại sau khi ghi. Kết quả phát hiện mất theo tiến trình, vì ba lý do:

1. **Không nhớ (KN-06).** Không có tệp trạng thái nào lưu lại. `endnote_suc_khoe`, máy chủ MCP và hòm việc không có cách
   biết. Chốt KN-06 chỉ phủ «giao dịch treo» (`sdb.nal`); kiểu kẹt này không để lại dấu vết ở đó.
2. **Không chặn (KN-04).** Lượt sau vẫn ghi vào phiên đang kẹt, ghi vô ích rồi phải dọn PDF.
3. **Thông điệp dẫn sai hướng (KN-09).** Khi nhập hụt, dòng đầu vẫn khuyên «Đóng cửa sổ phụ/hộp thoại». Chẩn đoán này đã bị bác
   bỏ ngày 13/12 (hai cửa sổ Preferences ẩn có ở mọi phiên). Cách chữa đã đo (⌘Q rồi mở lại) chỉ hiện ở cuối, sau chữ «Vẫn hụt».

Bộ 312 chốt đều xanh vì chúng chỉ kiểm hành vi trên EndNote giả lập. Không chốt nào đòi kết quả phát hiện phải được nhớ lại.

## Sửa tại nguồn

- `tools/endnote_ket_ghi.py` (mới), tệp trạng thái `~/.ebm-endnote-ket-ghi.json`:
  - lưu dấu hiệu kẹt kèm pid và giờ khởi động của tiến trình EndNote lúc phát hiện;
  - phân loại thành `khong` · `ket_ghi` · `da_khoi_dong_lai` · `khong_do_duoc`;
  - một lần ghi đọc lại khớp ⇒ hết kẹt; đặt lại tay phải ghi lý do;
  - dưới pytest không bao giờ chạm tệp thật.
- `nap_endnote_chu_de.EndNoteMac` ghi nhận dấu hiệu kẹt ở các điểm sau:
  - gắn tệp hoặc thêm tệp mà đọc lại không thấy tệp;
  - cả lô ≥ 2 lần ghi trường đều đọc lại không khớp (lệch một bản lẻ là lỗi nội dung, không tính);
  - nhập mà 0 bài vào thư viện.

  Khi ghi được thì xác nhận hết kẹt. Khi nhập hụt cả lô, thông điệp nói KẸT GHI và cách chữa trước; lời khuyên đóng cửa sổ
  chỉ in khi có hộp thoại đang hiện. Cuối lượt in một dòng 🔴 nếu vẫn còn kẹt.
- `khoa_ghi_endnote.cho_phep_ghi` (bước 0b): nếu cùng phiên EndNote còn kẹt thì ném `EndNoteDangKetGhi` và bỏ lượt ghi.
  `ghi_truong` trả lý do cho từng bản ghi mà không gửi lệnh.
- `endnote_suc_khoe.tinh_trang()` có thêm khoá `ket_ghi`; mô-đun hỏng ⇒ «không đo được», không bao giờ «không kẹt». Máy chủ
  MCP `endnote_trang_thai` tự có khoá này.
- `tu_de_xuat_viec.giac_quan_endnote` xếp kẹt ghi vào 🔴 ưu tiên 0; «đã khởi động lại» là 🛎 chạy lại; «không đo được» là
  giác quan chết.
- Chốt: `tools/test_endnote_ket_ghi_20261214.py` (32 test), đăng ký vào KN-04 · KN-06 · KN-09 phía EndNote. Kiểm đột biến
  17/17.

## Phòng tái diễn và giới hạn

- Máy KHÔNG tự thoát hay khởi động EndNote của bác sĩ (KN-08). Cách chữa vẫn là bác sĩ ⌘Q rồi mở lại; nay hệ báo ngay từ lượt
  ghi đầu tiên phát hiện, và mọi lượt sau đều thấy.
- Nguyên nhân phía EndNote (vì sao phiên kẹt) chưa biết. Giác quan này bắt HẬU QUẢ, không bắt nguyên nhân.
- Khoá đạt chuẩn kết nối vẫn ở phiên bản 2 (24/24 ô). Luật khoá cho phép thêm chốt. Khoá lại phiên bản 3 chỉ làm khi có lời
  bác sĩ (`nguyen_tac_ket_noi.py khoa --loi "<nguyên văn>"`).
