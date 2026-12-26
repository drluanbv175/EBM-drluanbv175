# 26/12/2026 — Bộ quét bỏ mất câu tìm phụ đã khai trong danh sách giám sát

**Triệu chứng.** Hai chủ đề mới khai `truy_van_lan_phu` nhưng báo cáo quét ghi câu tìm của làn phụ là `query`.

**Nguyên nhân gốc.** `load_watchlist` dựng lại từng mục và chỉ chép các khoá nó biết. PR 971 thêm khoá `truy_van_lan_phu` ở
hàm chọn câu tìm mà không thêm ở `load_watchlist`, nên khoá mất trước khi tới các làn phụ. Test của PR 971 gọi thẳng
`run_scan` với mục dựng tay, bỏ qua bước đọc tệp, nên vẫn xanh.

**Ảnh hưởng.** 147 chủ đề đã khai câu tìm phụ đều rơi về `truy_van_du_phong`, `query` hoặc tên chủ đề. Bốn tầng PubMed không bị ảnh hưởng.

**Sửa.** `load_watchlist` chép cả hai khoá tuỳ chọn. Test mới đi từ tệp danh sách giám sát tới câu mà từng làn nhận.
