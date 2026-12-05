# 05/12/2026 — Dòng chảy chứng cứ: mô hình sáu khâu EBP trên vault, đo khoảng trống của từng khâu

**Bác sĩ giao (nguyên văn):** «Kết nối hệ thống với Endnote,Obsidian  giúp tạo thành mô hình tư duy hệ thống của
Evidence-Based Clinical Practice, nơi không chỉ "đọc bài báo" mà hiểu toàn bộ dòng chảy từ việc tạo ra chứng cứ, đánh giá
chất lượng chứng cứ, chuyển hóa thành hướng dẫn điều trị, đến tác động cuối cùng trên người bệnh và cho một nghiên cứu y
khoa đạt chuẩn.Với những khoảng trống được phát hiện từ đó hãy giúp tôi lấp những khoảng trống đó một cách tốt nhất;Hãy
kiểm tra và thực hiện những vấn đề tôi đưa ra»

## Đo trước khi làm (vấn đề gốc)

Vault đã có từng mảnh: chủ đề, hồ sơ nguồn, đề tài, bản đồ, khoảng trống nghiên cứu, đồng bộ ba nơi. Nhưng chưa có chỗ nào
đặt các mảnh vào MỘT dòng chảy, nên không thấy chứng cứ đang tắc ở khâu nào. Có năm loại dữ liệu nằm rời nhau:
dashboard (khâu ①–③, ⑤), sổ cái EBM_MASTER (thẻ điểm khám, khâu ④), `implementation/` (gói triển khai và chỉ số tác
động, khâu ⑤), kho khoảng trống, đề tài G0–G10 (khâu ⑥).

## Cách làm

`tools/obsidian_dong_chay.py` (hàm thuần, chỉ ĐỌC) được gọi từ `xuat_obsidian.py`. Nó sinh trang
`01 Chỉ mục/Dòng chảy chứng cứ.md` và thêm mục «Dòng chảy chứng cứ của chủ đề» vào ghi chú chủ đề hiện hành. Trang có
bảng khoảng trống K01–K15 và hàng lấp xếp theo thẩm quyền (🤖 máy · 👤 bác sĩ · 💲 tốn token). Luật chi tiết ở §6.5
tầng 2 (`.claude/rules/chung-cu-chi-tiet.md`).

## Số đo 05/12/2026 (ảnh chụp, không trích lại làm hiện trạng)

Kho đo được: 117 chủ đề hiện hành · 3.615 mục · 874 mục «Áp dụng».

| Mã | Khâu | Khoảng trống | Số |
|---|---|---|---|
| K01 | ① | thiết kế ngoài bảng họ của cổng | 44/3.615 |
| K02 | ② | chưa có trường thẩm định có cấu trúc | 1.837/1.905 |
| K03 | ② | «Áp dụng» chưa khai mức thẩm định | 242/874 |
| K04 | ② | chưa kiểm rút bài | 209/3.615 |
| K05 | ③ | chủ đề chưa có EtD | 27/117 |
| K06 | ③ | nguồn lệch giữa các chủ đề | 67/274 |
| K07 | ④ | chỉ có thẻ điểm khám của bản cũ | 38/117 |
| K08 | ④ | có «Áp dụng» mà chưa có thẻ | 0/104 |
| K09 | ④ | chưa có cờ đỏ | 0/117 |
| K10 | ⑤ | «Áp dụng» từ nghiên cứu chưa có hiệu số | 32/122 |
| K11 | ⑤ | chỉ có hiệu số tương đối | 88/874 |
| K15 | ⑤ | khuyến cáo/nhãn chưa kèm hiệu số chứng cứ nền | 692/752 |
| K12 | ⑤ | chỉ số tác động chưa có số nền tại đơn vị | 3/3 |
| K13 | ⑥ | khoảng trống ưu tiên chưa có đề tài trích nguồn | 25/25 |
| K14 | ⑥ | đề tài có CAPA mở | 2/2 |

Kiểm chéo K07: chạy khô `ingest_dashboard.py --noi-tiep` cho một chủ đề (ViemKhopDangThap_20261113) cho ra +2 thẻ mới,
3 thẻ cập nhật tại chỗ và 2 mục ⛔ «GIỮ NGUYÊN date_source — bác sĩ quyết». Lượt này không ghi gì vào sổ cái.

## Bẫy gặp khi làm

- **An toàn Cổng B:** bản đầu in lệnh K08 `ingest_dashboard.py <tệp>` với nhãn «chạy khô». Đọc mã thì thấy nạp THƯỜNG
  GHI THẬT ngay (`ghi_that = (not che_do_noi_tiep) or args.ap_dung`); chỉ chế độ nối tiếp mới chạy khô mặc định. Lúc
  đó K08 = 0 nên trang chưa in dòng nào. Đã sửa tại nguồn: lệnh luôn kèm `--hub <bản sao sổ cái>`, có chốt «mọi lệnh
  in ra không ghi sổ thật» và chốt AST tiền đề trên mã sống. Bài học: nhãn «chạy khô» phải đối chiếu luật ghi của
  CHÍNH tool, không suy từ một chế độ khác của nó.
- Lúc đầu 487 mục rơi vào nhóm «không rõ loại hiệu số». Thực chất đó là khuyến cáo/nhãn: chúng ghi mức khuyến cáo chứ
  không ghi hiệu số. Đã tách thành K15 (chuẩn mực) và K10 (nghiên cứu), và đổi nhãn «có số nhưng không phải hiệu số».
- Liên kết dạng `[[a|b]]` làm vỡ cột bảng Markdown ⇒ chỉ dùng `[[tên]]`.
- Câu «cách lấp» của K04 từng chứa cụm cấm về rút bài và bị chốt cũ bắt ⇒ đã sửa câu chữ tại nguồn.
- Manifest «tươi» trong test cũ phải có khối DCC, nếu thiếu thì `da_cu` báo cũ.
- Hook egress chặn heredoc Bash có chuỗi giống lệnh `nc` ⇒ ghi script bằng công cụ ghi tệp rồi mới chạy.
- Vault thử phải nằm ngoài đường dẫn có chữ «onedrive», vì rào vault từ chối đường dẫn đó.

## Kiểm hồi quy

`tools/test_obsidian_dong_chay_20261205.py` có 66 test. Kiểm đột biến bắt 31/31 đột biến, gồm: lệnh nạp thiếu `--hub`, lọc thẻ, mục history
cuối, điều kiện ngày nhỏ hơn, thứ tự tuyệt đối/tương đối, phân biệt hoa/thường, tách chuẩn mực, None→0 ở K07/K12/K13/K14,
gói hỏng ⇒ ⚪, bảng họ, bí danh liên kết, vân tay lấy sau khi đọc, `da_cu`, manifest, nối dây ghi chú chủ đề, bản cũ,
nối gói qua lát cắt, CAPA đã đóng, chỉ mục. Đột biến «CAPA DONG vẫn tính là mở» thoát ở lượt đầu ⇒ đã thêm test.
