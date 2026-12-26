# 26/12/2026 — Hòm việc chậm dần theo cỡ kho vì ba việc thừa trong mỗi lượt

**Triệu chứng.** Yêu cầu YC-21 (một lượt sinh bảng hòm việc không quá 120 giây) lại đỏ: 137,5 giây ngày 26/12. Ngày 20/12 đã tăng
tốc còn 33–36 giây. Sáu ngày sau kho lớn lên (587 thành 920 dashboard, thêm hàng nghìn tệp toàn văn) và máy có nhiều phiên cùng chạy.

**Nguyên nhân gốc.** Tiến trình chính tự dùng gần 90 giây CPU trên một luồng Python. Các giác quan chạy sau chỉ cần khoảng 1 giây
mỗi cái mà mất 11–20 giây vì phải xếp hàng. Ba việc thừa chiếm phần lớn số CPU đó:

| Chỗ | Việc thừa | Trước | Sau |
|---|---|---|---|
| `kiem_cheo_ngu_nghia.doc_data` | nạp lại ba mô-đun cho từng dashboard, hai giác quan cùng gọi: 5 520 lần mỗi lượt | 13,4 giây CPU mỗi giác quan | 1,8 |
| `doc_toan_van_co_nguoi.bao_phu_cuc_bo` | tách trọn cả những trang HTML đứng cạnh một PDF hoặc XML đã quyết định xong kết quả | 20,6 giây CPU | 6,2 |
| `tom_tat_chung_cu_word.hang_cho` | đọc lại tệp cấu hình cho từng bản ghi, 5 603 lần | 3,6 giây | một lần đọc |

**Sửa.** Nạp mô-đun một lần cho mỗi (đường dẫn, mtime, cỡ), tệp đổi giữa chừng thì nạp lại. Xét tệp không phải HTML trước, theo đúng
thứ tự nguồn; chỉ chạy cổng nội dung HTML khi trang đó còn đổi được kết luận. Tính thư mục bản Word một lần cho cả lượt.

**Kiểm.** Kết quả so trên kho thật giống hệt từng byte: khối DATA của 920 dashboard, trạng thái toàn văn của 6 954 PMID. Phép thử
`tools/test_hom_viec_nap_mot_lan_20261226.py` xét đủ 144 tổ hợp tệp so với công thức cũ. 14/14 đột biến bị bắt.

**Bài học.** Một hàm nhỏ nạp mô-đun rồi trả về, gọi trong vòng lặp theo dashboard, thì chi phí lớn theo cỡ kho mà không phép thử nào
thấy: lần tăng tốc 20/12 nhớ được kết quả tách DATA nhưng vẫn nạp lại bộ tách ở mỗi lần đọc. Đo số lần gọi, không chỉ đo thời gian.
