# 23/12/2026 — Bỏ tác vụ lịch tuần «Thư mời hội thảo»

**Lời bác sĩ (23/12/2026).** «“Thư mời hội thảo” không cần nữa».

**Bối cảnh.** Tác vụ `ebm-thu-moi-hoi-thao-tuan` (Chủ nhật 20:00, lập 14/12, vào sổ 21/12) đã biến mất khỏi app trong ngày 23/12 trong khi
nguồn git, sổ kỳ vọng và sổ quyền vẫn còn. Để nguyên thì từ Chủ nhật 27/12 cảm biến `tools/kiem_lich_nen.py` báo lỡ kỳ một tác vụ không
còn tồn tại.

**Đã làm.** Gỡ thư mục nguồn `sync/scheduled-tasks/`, mục trong `sync/lich-nen-ky-vong.json`, khoá trong `sync/quyen-lich-nen.json`; thêm tên
vào `TAC_VU_LICH_DA_BO`. Test sổ thật đổi chiều: tên này không được quay lại sổ kỳ vọng.

**Giữ nguyên.** Dữ liệu đã sinh ở `EBM-Dashboards/surveillance/lich-hoi-thao/`; lệnh `vong_khoang_trong.py --theo-chu-de`; đầu vào
`--lich-hoi-thao` của repo y khoa (cờ mặc định tắt) — vẫn chạy tay được.
