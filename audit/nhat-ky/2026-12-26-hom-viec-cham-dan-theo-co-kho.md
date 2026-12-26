# 26/12/2026 — Hòm việc chậm dần theo cỡ kho vì ba việc thừa trong mỗi lượt

**Triệu chứng.** Yêu cầu YC-21 (một lượt sinh bảng hòm việc không quá 120 giây) lại đỏ: 137,5 giây ngày 26/12, đo lúc máy nặng. Ngày
20/12 đã tăng tốc còn 33–36 giây. Sáu ngày sau, kho lớn từ 587 lên 920 dashboard, thêm hàng nghìn tệp toàn văn, và máy có nhiều
phiên cùng chạy.

**Nguyên nhân gốc.** Tiến trình chính tự dùng 51,9 giây CPU trên một luồng Python, nên các giác quan khác phải xếp hàng sau. Ba việc
thừa chiếm gần nửa số đó:

- `doc_toan_van_co_nguoi.bao_phu_cuc_bo` tách trọn cả những trang HTML đứng cạnh một PDF hoặc XML đã quyết định xong kết quả: 1 027
  trong 1 492 trang.
- `tom_tat_chung_cu_word.hang_cho` đọc lại tệp cấu hình cho từng bản ghi, 5 603 lần.
- `kiem_cheo_ngu_nghia.doc_data` nạp lại ba mô-đun cho từng dashboard, hai giác quan cùng gọi: 5 520 lần.

**Sửa.** Xét tệp không phải HTML trước, theo đúng thứ tự nguồn; chỉ chạy cổng nội dung HTML khi trang đó còn đổi được kết luận. Tính
thư mục bản Word một lần cho cả lượt. Nạp mô-đun một lần cho mỗi (đường dẫn, mtime, cỡ); tệp đổi giữa chừng thì nạp lại.

**Đo.** Hai lượt liền nhau ngày 26/12, tải máy 13, giây:

| | Trước | Sau |
|---|---|---|
| Cả lượt, giờ đồng hồ | 61,3 | 46,8 |
| CPU của tiến trình chính | 51,9 | 28,8 |
| CPU giác quan nợ toàn văn | 24,9 | 8,5 |
| CPU giác quan tóm tắt Word | 10,2 | 5,5 |
| CPU giác quan gắn tag EndNote | 8,0 | 6,2 |

**Kiểm.** Kết quả so trên kho thật giống hệt từng byte: khối DATA của 920 dashboard, trạng thái toàn văn của 6 954 PMID. Phép thử
`tools/test_hom_viec_nap_mot_lan_20261226.py` xét đủ 144 tổ hợp tệp so với công thức cũ. 14/14 đột biến bị bắt.

**Bài học.**

- Việc thừa trong vòng lặp theo dashboard hay theo bản ghi lớn dần theo cỡ kho mà không phép thử nào thấy. Đếm số lần gọi, không chỉ
  đo thời gian.
- Lần đo đầu của tôi chạy bằng `python -B` với kho bytecode trống nên phần nạp mô-đun nặng gấp nhiều lần thật (13,4 giây thay vì 2,8).
  Đo hiệu năng phải chạy đúng cách máy chạy thật, rồi so hai lượt liền nhau.
