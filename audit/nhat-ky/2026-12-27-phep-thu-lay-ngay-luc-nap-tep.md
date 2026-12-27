# 27/12/2026 — CI đỏ vì phép thử lấy ngày lúc nạp tệp, công cụ lấy ngày lúc chạy

**Hiện tượng.** PR gốc 1003 đỏ ở lượt Windows, một phép thử duy nhất: `test_nguon_qua_han_20261222.py::test_qua_han_thi_bao_do_ma_1_va_khong_doi_nhan_active` chờ «im 43 ngày», công cụ in «im 44 ngày». Ba lượt CI kia xanh.

**Nguyên nhân.** Phép thử tính `NAY = date.today()` lúc pytest nạp tệp. `sources_health.main()` hỏi `date.today()` lúc chạy. Lượt Windows kéo từ 23:58 ngày 26/12 tới 00:14 ngày 27/12 giờ UTC, nên hai mốc lệch một ngày. Mã của PR không liên quan. Ở Việt Nam lúc đó là 07:00, giờ bác sĩ hay đẩy bài, nên lỗi này còn gặp lại nếu chỉ chạy lại CI.

**Cách vá.** Khuôn `cay` ghim `date` của công cụ vào cùng mốc `NAY`. Phép so giữ nguyên, vẫn đòi đúng «im 43 ngày».

**Đo.** Giả ngày đổi ngay sau khi pytest gom xong: trước khi vá đỏ đúng phép thử trên với đúng câu «im 44 ngày»; sau khi vá đạt 26/26; bỏ dòng ghim thì đỏ lại.

**Rà cùng loại.** Quét cây cú pháp 659 tệp phép thử tìm lời gọi lấy giờ nằm ngoài thân hàm: năm tệp có. Chạy cả năm với ngày đổi giữa chừng: 89/89 đạt, bốn tệp kia không cần sửa.
