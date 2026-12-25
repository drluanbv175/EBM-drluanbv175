# 25/12/2026 — Chứng cứ hình ảnh không có hình nào đi kèm

**Lời bác sĩ (25/12/2026):** «Chứng cứ hình ảnh nên phải luôn có hình ảnh kết hợp đi kèm một cách chi tiết,các hình ảnh phải đảm bảo tính chính xác và độ sắc nét
tốt nhất», «Nếu được hãy hợp nhất và các vấn đề của tôi trong hệ thống chứng cứ,Endnote và Obsidian;Và việc hợp nhất sẽ được xây dựng đồng bộ vào hệ thống,vào tác
vụ cập nhật định kỳ», và khuôn «Mỗi dấu hiệu hình ảnh cần làm rõ …».

**Đo trước khi làm.** 223 chủ đề, 7.508 mục, 243 mục nói về siêu âm, X-quang, CT hay MRI, rải ở hơn 70 bảng. Không mục nào có hình. Hệ không có trường chứa ảnh,
cổng không kiểm được ảnh, Obsidian không chép được ảnh, và không lượt định kỳ nào hỏi vấn đề nào còn thiếu hình.

**Rủi ro riêng của ảnh.** Ảnh gắn sai bệnh nguy hiểm hơn thiếu ảnh. Khi xem tay ảnh lấy theo chú thích đã gặp: ảnh lộ tên người bệnh, ảnh chép lại từ nơi khác dù bài
mang CC BY, chú thích nói một bệnh mà hình là bệnh khác, và tên tệp đặt theo truy vấn tìm nên sai với hình thật.

**Cách làm nay.** Mục hình ảnh khai `images` và `imaging` (mười một ô). Cổng `verify_dashboard.kiem_hinh_anh` chặn khi thiếu ô, thiếu ảnh, ảnh không hồ sơ, sai băm,
giấy phép kín, chưa mở xem, bài nguồn bị rút, cạnh dài dưới 600 px. Ảnh vào kho chỉ qua `tools/kho_hinh_anh.py`. Bảng, bản đọc, Word và Obsidian cùng đọc một nguồn
`trinh_bay_chuan.hinh_anh_muc`. `sync/hinh-anh-theo-van-de.json` nối hình vào vấn đề hoặc ghi vì sao không cần; sổ độ phủ của lượt tuần và lượt tháng có thêm mặt đo
thứ chín. PMID nguồn ảnh đi cùng đường tra rút bài hằng tháng với tài liệu tham khảo.

**Bẫy.** (1) `gom_nguon` chỉ đọc `references`, nên bài cho ảnh bị rút sẽ không ai biết: phải đọc thêm `images[].credit`. (2) Ảnh là tệp nhị phân, không đi qua
`ghi_ban_sao`; công cụ giữ sổ riêng `.ebm-hinh-anh.json` để không ghi đè, không xoá ảnh bác sĩ đặt vào. (3) Bảng hình ảnh lên bản mới mà đổi mã mục thì chỗ nối gãy
im lặng; trục «hình ảnh» nêu tên chỗ gãy.

**Chốt.** BH210; `tools/test_hinh_anh_chung_cu_20261225.py`, `tools/test_obsidian_hinh_anh_20261225.py`, `tools/test_kho_hinh_anh_20261225.py`; đột biến 17/17 và 27/27 bị bắt.
