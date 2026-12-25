# 25/12/2026 — Tài liệu tham khảo viết dở ở 33 bảng hiện hành

**Hiện tượng.** 44 tài liệu tham khảo ở 33 bảng lộ ô trống của bản ghi: mở đầu bằng dấu chấm, «2026;.», «16():1530549», «doi: . PMID». Tài liệu đều có thật, PMID đúng; chỉ chữ trình bày sai.

**Nguyên nhân.** Câu tham khảo ghép từ các ô của bản ghi PubMed mà không xét ô trống: bài không có tác giả, bài chưa ra bản in, bài không có DOI. Chốt trình bày (BH196) cố ý không đọc `references` nên không thấy.

**Sửa.** Tra lại PubMed ngày 25/12/2026, điền tên tổ chức, tập, số, trang; bài chưa ra bản in ghi «Epub ahead of print». Một bài (PMID 42804222, thử nghiệm CHOICE) nay đã có số in.

**Phòng.** Cảnh báo C11 ở `tools/kiem_trinh_bay_dashboard.py`: chỉ soát chỗ viết dở, không đọc chữ khác của danh mục; đột biến từng nhánh của biểu thức đều bị phép thử bắt. Skill `cap-nhat-chung-cu-y-khoa` v1.77.0 thêm cách viết ô `references`.

**Bẫy.** Bản ghi PubMed có thể mất tóm tắt khi bài chuyển sang số in (PMID 42303374: đọc được ngày 05/11/2026, không còn ngày 25/12/2026; tóm tắt vẫn ở Crossref). Câu ghi nguồn phải nêu ngày đọc.
