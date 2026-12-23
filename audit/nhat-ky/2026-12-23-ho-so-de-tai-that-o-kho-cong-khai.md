# 23/12/2026 — Hồ sơ hai đề tài thật nằm trên kho y khoa công khai

- **Việc gì:** kho y khoa để công khai nhưng theo dõi 283 tệp hồ sơ của hai đề tài thật (đề cương, kế hoạch phân tích, hồ sơ đạo đức), dù `.gitignore` đã có `/exports/` từ 04/07/2026. Hồ sơ đề tài thứ nhất được đưa vào git ngày 06/07/2026 bằng `git add -f` theo yêu cầu của bác sĩ (commit y khoa `ef60998f`), đề tài thứ hai ngày 12/11/2026 (`4dbc27c0`); sau đó 23 phép thử dựa vào chính hồ sơ này. Kiểm toàn bộ: không thấy số điện thoại hay email.
- **Gốc:** hai commit đưa hồ sơ vào git không ghi kho đó công khai hay riêng tư, và hệ chưa có chỗ nào khác giữ lịch sử hồ sơ. Luật «hồ sơ không lên git» chỉ nằm ở `.gitignore`, không chốt nào chặn `git add -f`.
- **Quyết định của bác sĩ (23/12/2026):** «Đồng ý, tạo kho riêng».
- **Sửa:** hồ sơ kèm lịch sử chuyển sang kho git riêng tư; `medical-ebm-automation/tools/ho_so_rieng.py` giữ việc kiểm, chụp, lấy lại; pre-commit chặn đưa hồ sơ trở lại; phép thử hành vi dùng đề tài mẫu, phép thử chấm hồ sơ thật chạy mỗi lần chụp. `tu_keo_repo.py` giữ tệp trên đĩa khi kéo bản đã gỡ hồ sơ (xem `2026-12-23-keo-ma-xoa-ho-so-de-tai-roi-kho.md`).
- **Bài học:** trước khi đưa hồ sơ đề tài vào một kho git, nói rõ kho đó công khai hay riêng tư. Một luật cấm chỉ viết trong `.gitignore` thì chưa phải chốt. Phép thử hành vi không được cần hồ sơ thật mới chạy.
- **Còn lại:** lịch sử cũ của kho công khai vẫn xem được; xoá lịch sử là thao tác không đảo ngược, chỉ làm khi bác sĩ quyết riêng.
