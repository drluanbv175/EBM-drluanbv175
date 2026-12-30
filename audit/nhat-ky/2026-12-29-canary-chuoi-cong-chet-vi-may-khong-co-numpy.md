# 29/12/2026 — Canary chuỗi cổng chết vì máy không có numpy, chốt lại báo cổng không bắt lỗi (BH72)

**Triệu chứng.** Từ chiều 29/12/2026, mỗi lần mở phiên đều hiện BH72 đỏ với câu «lỗi gài KHÔNG bị cổng nào bắt». Thật ra chưa cổng nào được thử.

**Nguyên nhân gốc.** Bộ chốt chạy canary của repo y khoa (`thu_dau_cuoi_cong_nghien_cuu.py`) bằng Python hệ thống, máy này không có numpy. PR y khoa 813 thêm mô-đun
`gan_theo_loai_bien.py` nhập numpy ngay đầu tệp; canary nạp `run_g4_auto`, rồi `cau_noi_r`, rồi mô-đun đó để lấy tên các cách gán, nên chết lúc nạp. CI của repo y khoa cài
sẵn numpy nên không thấy. Chốt thì chỉ nhìn mã thoát khác 0 rồi kết luận về cổng.

**Vá.**
- Repo y khoa (TD-20261229-v3-43): numpy nhập trong từng hàm tính, không phép tính nào đổi. Phép thử mới `tests/test_nap_khong_numpy_20261229.py` chạy trọn canary bằng Python
  không thấy thư viện cài thêm nào, nên mô-đun khác trên cùng đường nạp mắc lỗi này thì CI cũng thấy.
- Repo gốc: canary không thử được cổng nào thì BH72 nói «KHÔNG ĐO ĐƯỢC» kèm lỗi thật. Chốt vẫn đỏ, vì không đo được không phải là ổn.

**Kiểm.** Canary bằng Python hệ thống: bắt đủ mọi lỗi gài, mã 0. 101 phép thử về gán dữ liệu thiếu, canary và cân mảnh ở repo y khoa đạt. Bốn lỗi cài (hai ở repo y khoa, hai ở
`tools/test_chot_bh72_khong_do_duoc_20261229.py`) đều bị bắt. Chạy trọn bộ chốt trên mã đã sửa của hai repo: BH72 và BH215 xanh; ba chốt BH43, BH50, BH172 đỏ vì cây tạm thiếu
dữ liệu máy, bản nền chưa sửa trong cùng cây tạm cũng đỏ y hệt. Cần bác sĩ kiểm chứng.
