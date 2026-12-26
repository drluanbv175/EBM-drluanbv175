# 26/12/2026 — Hệ in ra lệnh mà chép chạy thì báo sai cú pháp

**Hiện tượng.** Danh sách việc của cả hai đề tài thật in lệnh xem hồ sơ khắc phục (CAPA) bằng một cờ mà công cụ không
có. Bác sĩ chép lệnh ra chạy sẽ chỉ thấy lỗi cú pháp.

**Đo.** Đọc mọi câu lệnh «python3 tools/X.py …» trong mã nguồn, agent, luật rồi đối chiếu với bộ đọc tham số thật của
công cụ X: repo y khoa 1.695 câu, bảy lỗi; repo gốc 2.245 câu, một lỗi. Lỗi nặng nhất nằm ở cổng G5: ba nơi in lệnh khoá
dữ liệu còn cờ `--approved-by` đã bỏ, và thiếu sáu trong mười cờ xác nhận.

**Nguyên nhân.** Ngày 10/10/2026 đã gặp đúng lỗi `--approved-by` ở tài liệu của một agent. Lần đó sửa tài liệu và dựng
phép kiểm cho tài liệu agent, không quét chuỗi trong mã. Ba bản chép trong mã vì thế sống thêm hai tháng rưỡi. Phép kiểm
cũ cũng chỉ xét cờ có mặt ở đâu đó trong công cụ, không phân biệt lệnh con, nên không thấy lỗi ở lệnh xem CAPA.

**Cách vá.** Repo y khoa:

- `tools/kiem_lenh_in_ra.py` đọc cả câu ghép từ nhiều chuỗi, phân biệt lệnh con, chạy 12 giây; phép thử của CI gọi nó.
- Câu lệnh khoá dữ liệu nay do chính công cụ khoá sinh ra (`lock_analysis_dataset.lenh_mau`), ba nơi in cùng gọi hàm đó.
- `capa.py xem` nhận cả hai cách viết mã CAPA.

Repo gốc: hòm việc in lệnh xem CAPA theo đúng cú pháp.

**Kiểm hồi quy.** `tests/test_kiem_lenh_in_ra_20261226.py` (repo y khoa), mười đột biến đều bị bắt;
`tools/test_hom_viec_tham_quyen_capa_20261205.py` (repo gốc).

**Bài học.** Sửa một câu lệnh sai thì tìm mọi bản chép của câu đó trong mã, không chỉ ở nơi vừa thấy. Câu lệnh mẫu nên do
chính công cụ sinh ra; chép tay thì sớm muộn cũng lệch.
