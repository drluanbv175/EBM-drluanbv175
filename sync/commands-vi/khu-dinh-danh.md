---
description: "Khử định danh bệnh án trước khi đưa vào nghiên cứu — xoá/thay PHI, chạy ngay trên máy"
---

Khử định danh văn bản hoặc dữ liệu bác sĩ cung cấp: **$ARGUMENTS**

1. Khử định danh là việc CÓ CỔNG — chủ duy nhất là agent `quan-ly-du-lieu` (CLAUDE.md §1.1); KHÔNG dùng skill khử định danh của plugin. Mọi bước chạy trên máy, dữ liệu KHÔNG rời máy.
2. Tập dữ liệu CSV của đề tài: `python3 medical-ebm-automation/tools/deidentify_research_dataset.py --study <mã đề tài> --data <tệp CSV>` — không sửa tệp nguồn, bỏ cột định danh trực tiếp, thay email/số điện thoại/CCCD trong ô chữ tự do bằng mã, sinh `study_subject_id` mới; báo cáo không lưu giá trị PII.
3. Văn bản (bệnh án, ghi chú): agent xoá/thay định danh rồi rà lại bằng bộ dò PII dùng chung của repo y khoa (`medical-ebm-automation/tools/pii_van_ban.py`); chỉ báo «đã sạch» khi lượt rà không còn phát hiện.
4. Nghiên cứu cần giữ khoảng cách thời gian giữa các mốc ⇒ dời ngày nhất quán theo từng người thay vì xoá ngày, và ghi cách làm vào nhật ký dữ liệu.
5. Nêu rõ đã xoá/thay những loại định danh nào. Nhắc: quy tắc HIPAA 18 nhóm là chuẩn Mỹ —
   quy định tại Việt Nam và yêu cầu của Hội đồng Đạo đức có thể khác. **Cần bác sĩ kiểm chứng**.
