# 22/12/2026 — CSDL 147 MB của engine nằm trong OneDrive, một lượt quét ngã vì tệp thành chỉ đọc

**Hiện tượng.** Lượt quét ngày 21/12/2026 dừng giữa chừng với lỗi CSDL chỉ đọc. Tệp SQLite của engine nằm trong OneDrive,
khoảng 147 MB; mỗi lượt ghi buộc OneDrive tải lại cả tệp.

**Nguyên nhân.** SQLite ghi nhiều lần nhỏ vào một tệp mà ứng dụng đồng bộ cũng giữ. Khi OneDrive khoá tệp, giao dịch đang
chạy hỏng.

**Vá.** Repo y khoa (PR #752), `app/utils/csdl_cuc_bo.py`: `live-update` chụp CSDL sang `~/.ebm-csdl`, ghi ở đó, xong mới trả về
bằng một giao dịch có thử lại và đọc lại. Bản gốc đổi giữa lượt ⇒ không ghi đè. Trả không được ⇒ lượt sau dùng tiếp bản
chưa trả, mã thoát 4. Tắt bằng `EBM_CSDL_CUC_BO=0`.

**Kiểm.** 20 test, 14 đột biến. Diễn tập trên bản sao CSDL thật: lấy 1,3 giây, trả 0,8 giây.

**Bài học.** Tệp ghi liên tục không đặt làm việc trực tiếp trong thư mục đồng bộ: làm trên đĩa máy, trả về một lần.
