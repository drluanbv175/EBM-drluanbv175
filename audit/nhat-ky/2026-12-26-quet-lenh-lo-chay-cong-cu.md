# 26/12/2026 — Đoạn quét tạm lỡ chạy thật công cụ sinh trang

**Hiện tượng.** Lúc 20:13, một đoạn quét viết tạm đi lấy bộ đọc tham số của từng công cụ repo gốc bằng cách chạy tệp công
cụ tới lúc nó đọc tham số rồi dừng. Công cụ nào không đọc tham số thì không có chỗ dừng, nên chạy trọn phần việc của nó:
`build_antifacts.py`, `build_antifacts_qv.py`, `tuyen_bo_do_phu.py`.

**Hậu quả đo được.** Bốn tệp sinh sẵn bị sinh lại từ các dashboard hiện có: `Antifacts.html`, `_antifacts_qv.html`,
`Antifacts-QuickView.html`, `reports/do-phu-hien-hanh.md`. Ba công cụ này không gọi chương trình khác nên nội dung giống
một lượt chạy bình thường. Không tệp nguồn, sổ cái, tệp bí mật hay hồ sơ đề tài nào bị ghi. `nhap_kenh_canh_bao.py` dừng ở
câu hỏi đầu tiên, chưa ghi gì.

**Vì sao không thấy trước.** Bản đầu của phép kiểm chạy trên repo y khoa cho kết quả đúng, vì ở đó gần như mọi công cụ
đều đọc tham số. Mang sang repo gốc mà không xem trước repo gốc có 26 công cụ thuộc loại chạy thẳng.

**Cách vá.** `tools/kiem_lenh_in_ra.py` của repo y khoa nay không chạy tệp nào thiếu lời gọi `parse_args`, và chạy các tệp
còn lại trong khung chỉ đọc: mở tệp để ghi thì chữ vào bộ nhớ rồi bỏ; gọi mạng, gọi chương trình khác, hỏi người dùng đều
bị chặn. Khung không chặn việc xoá tệp: thư viện `tempfile` thử thư mục tạm bằng cách tạo rồi xoá một tệp nhỏ, chặn xoá
thì để lại rác (bản giữa chừng để lại 80 tệp bốn byte, đã dọn đúng các tệp đó).

**Kiểm hồi quy.** Bốn phép thử cho đúng các tình huống trên và ba đột biến, đều bị bắt.

**Bài học.** Muốn đọc thông tin của một công cụ thì không chạy nó như chương trình chính, trừ khi đã chắc nó dừng trước khi
làm việc. Trước khi quét một repo khác, liệt kê loại tệp mà cách quét không hợp rồi mới chạy.
