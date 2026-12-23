# 23/12/2026 — Gương Cloud tự nuôi 105 commit một ngày, và một chốt tự đỏ theo lịch

Tìm thấy khi kiểm tra toàn diện hệ nghiên cứu theo yêu cầu của bác sĩ. Hai lỗi độc lập, cùng làm bảng trạng thái đỏ mà mã không hỏng.

## 1. Gương Cloud tự nuôi

- **Đo được:** 105 commit `chore(do-song)` trong ngày 22/12 (các ngày trước 1–23), cỡ 8–10 phút một lần. 60 lượt CI gần nhất của repo gốc: 21 đỏ, 21 bị huỷ, 16 xanh. Mọi lượt đỏ trên master đều do làn `kiem-ket-noi-macos` có 0 bước, chú thích của GitHub «The job was not acquired by Runner … Due to capacity constraints».
- **Vì sao:** bảng `tu_de_xuat_viec` trong gương nay chở trạng thái tiến trình (CI đỏ/xanh, PR chờ gộp, commit chưa đẩy, số giác quan). Mỗi phiên bảng ấy lại khác, nên chữ ký ổn định của bản vá 03/10 không còn chặn được. Mỗi lần đẩy sinh một lượt CI trên master; lượt đó thiếu máy macOS thì đỏ; dòng «CI đỏ» lại làm gương đổi, và đẩy tiếp.
- **Sửa:** `xuat_trang_thai_cloud.can_ghi` chia hai hạng. Tin khẩn (quyết định đã duyệt, mã thoát, các bộ đếm khác, dòng đếm chữ ký cổng cứng) ghi ngay. Phần chữ còn lại của bảng việc chỉ làm gương ghi lại khi gương đã quá 6 giờ, tức tối đa 4 lần một ngày.
- **Khoá:** BH153 thêm ca tự nuôi; `tools/test_guong_cloud_khong_tu_nuoi_20261223.py` mô phỏng 150 lượt mở phiên trong 24 giờ.

## 2. BH114 đỏ đúng ngày 23/12

- **Vì sao:** manifest giả của chốt mang tên ngày cứng `20260921`; cổng thật chỉ nhận kết luận «sạch» trong 92 ngày (`HAN_AM_TINH_NGAY`), và 23/12 là ngày thứ 93. Cổng đúng, phép thử hết hạn.
- **Sửa:** ngày trong tên tệp tính lùi từ hôm nay; thêm một ca kiểm rằng manifest quá hạn phải bị từ chối.
- **Dò cả họ:** chạy toàn bộ chốt và 9.600 test của repo gốc với đồng hồ dịch tới 120 ngày. Ngoài BH114 không còn phép thử nào tự hỏng theo lịch; các mục đỏ khác của lượt dò là do giờ tệp thật không dịch theo, hết khi dịch cả giờ tệp.

## Bài học

Gương hay sổ được đẩy tự động không được chứa thứ do chính lượt đẩy làm đổi. Phép thử có so tuổi thì ngày của dữ liệu giả phải tính từ hôm nay.
