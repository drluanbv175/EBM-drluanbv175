# 26/12/2026 — Bản in toàn văn mất sạch bảng khi XML để bảng ở cuối tệp (floats-group)

**Thấy ở đâu.** Lượt soạn tóm tắt chứng cứ của PMID 40418812 báo gói đọc thiếu cả bốn bảng, trong khi thân bài viết «xem Bảng 4» (liều trần
statin theo thuốc kháng virus).

**Nguyên nhân.** `in_pdf_toan_van_kho.jats_sang_html` chỉ in `body` và `back`. Bản thảo tác giả NIH để bảng và hình trong `floats-group`, là con
trực tiếp của `article`, nên khối này bị bỏ mà không báo gì.

**Phạm vi (đo 26/12/2026 trên kho):** 694 trên 4.212 tệp XML có `floats-group`; 558 bản in `_BANIN.pdf` đang thiếu bảng chữ. Bản gắn trong
EndNote là cùng tệp nên cũng thiếu.

**Cách vá.** In `floats-group` ở cuối bản, sau tài liệu tham khảo, dưới đề mục riêng. Đặt cuối để số trang của phần đã in không đổi, vì tóm tắt
chứng cứ dẫn theo số trang. Tệp tải từ PMC bọc `<pmc-articleset>` ngoài `<article>`: phép thử đầu tiên không mô phỏng lớp bọc này nên xanh trong
khi 6 trên 7 bài thật vẫn thiếu bảng; chỉ thấy khi in lại bài thật.

**Kiểm hồi quy.** `test_bang_o_floats_group_duoc_in_o_cuoi` (có cả ca bọc `<pmc-articleset>`); ba đột biến (bỏ khối, in ở đầu, không gỡ lớp bọc)
đều đỏ. In lại 7 bài thật: chữ trong bảng có mặt từ 96% tới 100% (trước đó phần lớn vắng), mọi trang cũ giữ nguyên trừ trang cuối có thêm nội dung.

**Chưa làm ở bản vá này.** Các bản in cũ không tự in lại, vì công cụ bỏ qua bài đã có bản in.
