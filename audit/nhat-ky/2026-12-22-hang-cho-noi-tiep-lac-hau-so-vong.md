# 22/12/2026 — Sổ ghi 352 khoảng trống «có ứng viên» còn hàng chờ bản nối tiếp chỉ có 1 phiếu

**Hiện tượng.** Hai con số cùng nói về khoảng trống chứng cứ mà lệch hẳn nhau; không giác quan nào báo.

**Nguyên nhân.** Hai lỗi khác nhau chồng lên nhau:

1. Nhãn «có ứng viên» gộp 299 mục chỉ có thử nghiệm ngẫu nhiên đơn lẻ (theo thiết kế không lập phiếu) với 53 mục đủ điều kiện.
2. Tệp hàng chờ chỉ được tác vụ tháng ghi. Loạt bản nối tiếp 17–18/12 làm danh sách đổi thành 25 phiếu mà tệp ngày 16/12 vẫn
   ghi 1 phiếu, của một bản đã bị thay.

Khi lập lại lộ thêm một lỗi thẩm quyền: trần «tất cả phiếu» bác sĩ đặt cho gói ngày 15/12 sẽ tự gắn sang 25 phiếu mới.

**Vá.** Sổ thêm ô `ung_vien_du_phieu`, cùng một luật với hàng chờ. Hàng chờ có công cụ `tools/lam_moi_hang_cho_noi_tiep.py` đo độ cũ và lập lại ở nền, nối vào `tu_sua_chua.py`.
Hòm việc báo «hàng chờ đã cũ» thay vì đọc số liệu cũ. Trần và quyết định chỉ còn hiệu lực với đúng phiếu bác sĩ đã xem; lời cũ
giữ nguyên văn ở `tran_da_dat` và `quyet_dinh_cu`.

**Kiểm.** `tools/test_hang_cho_khop_so_vong_20261222.py`, 17 test, 33/33 đột biến. Trên dữ liệu thật, sổ và hàng chờ ra cùng 25 chủ
đề, cùng từng PMID.

**Bài học.** Hai tệp cùng mô tả một thứ thì phải có phép so giữa chúng. Lời duyệt gắn với đối tượng đã xem, không gắn với tên tệp.
