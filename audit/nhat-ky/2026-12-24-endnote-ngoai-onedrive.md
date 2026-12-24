# 24/12/2026 — EndNote «Database error» khi nhập: OneDrive chép đè nhật ký giao dịch

- **Lời bác sĩ:** «Vấn đề kết nối Endnote vẫn cha hoàn thiện,vẫn bị lỗi;Hãy giải quyết triệt để vấn đề này».
- **Hiện tượng:** 15:54–15:55, nạp bảng dại: EndNote mở hộp «Database error», 0/17 bài vào thư viện. Cùng ngày lúc OneDrive chạy hụt 4/22 lệnh nhập; lúc thoát hẳn OneDrive thì 12/12 lệnh vào.
- **Nguyên nhân gốc (nhật ký hệ thống macOS, tiến trình `fileproviderd`):** EndNote mở giao dịch và tạo `sdb.nal` lúc 15:54:37; OneDrive coi đó là tệp thường, tải lên, rồi 15:54:41 chép bản đã tải đè ngược xuống đĩa giữa giao dịch. Cơ sở dữ liệu SQLite mất nhật ký ⇒ lệnh ghi hỏng.
- **Vì sao các bản sửa trước không dứt:** chờ rảnh (BH191), đọc bản chép (22/12), chặn khi kẹt (14/12) chỉ giảm số lần trúng; thư viện vẫn nằm trong thư mục đồng bộ. Tài liệu EndNote 2025 ghi không đặt thư viện đang dùng trong thư mục đồng bộ.
- **Sửa:** `tools/endnote_vi_tri.py` — `chuyen` đưa thư viện ra ngoài (kiểm số tệp, cỡ, băm, cấu trúc; giữ mọi khoá cấu hình; bản cũ thành `EndNote/DU-PHONG/`, không xoá), `du-phong` chép phần đổi mỗi 12 giờ khi EndNote rảnh, dừng khi số bài tụt quá 10%. `ghi_cau_hinh` từ chối thư viện trong thư mục đồng bộ; `endnote_suc_khoe.py` báo mọi dịch vụ đồng bộ, trước đây chỉ báo iCloud. Bản tóm tắt tiếng Việt ở lại OneDrive (khoá `kho_tom_tat`).
- **Quyết định:** 24/12/2026 hỏi bác sĩ có chuyển thư viện ra `~/EndNote-EBM` không, bác sĩ chọn «Để sau». Thư viện vẫn ở OneDrive, lỗi còn có thể gặp khi nhập bài lúc OneDrive đang chạy.
- **Suy luận, chưa chứng minh riêng:** hộp «Database Is Read-Only» ngày 14–15/12 có cùng cơ chế.
- **Chốt:** BH206; `tools/test_endnote_vi_tri_20261224.py`.

## Bẫy gặp khi đưa lên CI

- CI Windows đỏ với «[WinError 206] The filename or extension is too long»: `nguyen_tac_ket_noi.py --chay` dồn mọi chốt pytest vào
  một dòng lệnh, thêm 14 phép thử thì vượt 32.767 ký tự. Mac và Linux không thấy vì giới hạn rộng hơn. Đã chia lô (`chia_lo_nodeid`);
  lô hỏng hoặc bị bỏ qua làm cả lượt hỏng.
- BH137 đỏ trên cây chính vì mô-đun `ban_song_song.py` của repo y khoa vào nền mà sổ ánh xạ ở repo gốc chưa khai. CI không thấy vì
  bản sao trần không có repo y khoa. Đã khai về mục SRC-001 (PubMed).
