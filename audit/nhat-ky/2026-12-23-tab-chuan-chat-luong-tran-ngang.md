# 23/12/2026 — Tab «Chuẩn & chất lượng» tràn ngang vì cột truy nguyên cấm xuống dòng

- **Thấy gì:** đo giao diện ba dashboard mới (COVID kéo dài, chóng mặt, AI trong phòng khám) ở 1440 và 1100 px: mọi tab nằm gọn, riêng tab «Chuẩn & chất lượng» kéo ngang; ô «PMID · DOI» rộng 251–307 px trong cột 126 px.
- **Nguyên nhân:** mẫu đặt `white-space:nowrap` cho ô truy nguyên, và các ô khác của hàng không ngắt được chuỗi liền (DOI, tên dài không dấu cách). Hai mẫu Evidence Workbench và Dark Analyst cùng lỗi, nên mọi dashboard dựng từ mẫu đều có.
- **Sửa:** bỏ `nowrap`; mọi ô của hàng truy nguyên có `min-width:0` và `overflow-wrap:anywhere`. Chỉ đổi cách trình bày, không đổi `DATA`.
- **Chốt:** `tools/test_bang_chung_cu_khong_tran_ngang_20261223.py` đo thêm tab này trên năm bề rộng; mẫu cũ đỏ 10/10 lượt, mẫu mới 27/27 xanh.
- **Còn lại:** dashboard đã phát hành giữ bố cục cũ cho tới lần dựng lại; không tô lại cả kho vì sẽ làm lệch bộ năm.
