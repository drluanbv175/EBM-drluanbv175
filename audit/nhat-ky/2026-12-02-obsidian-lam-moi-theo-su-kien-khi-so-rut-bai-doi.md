# 02/12/2026 — Obsidian: vault cũ ~8 giờ vì không có đường làm mới theo SỰ KIỆN; móc vào `ghi_so` của sổ rút bài

**Lệnh bác sĩ (nguyên văn, chọn trong câu hỏi hoàn thiện):** «Móc vào việc ghi sổ rút bài (Khuyến nghị)». Bối cảnh: «Xây dựng kết nối Endnote và Obsidian đã hoàn thiện chưa,chưa hãy hoàn thiện tốt nhất cho tôi».

**Triệu chứng.** Ma trận KN-01…KN-12 còn đúng một ô 🟠: KN-07/Obsidian. Đo 02/12: sổ rút bài `EBM-Dashboards/.so-xac-minh-nguon.json` đổi 01/12 21:03, vault chỉ được làm mới 02/12 05:06 nhờ bước ⑩ của một lượt bộ năm khác. Hook đầu phiên không bắn trong phiên dài; tiến trình ghi sổ không biết có bản sao nào cần tươi.

**Nguyên nhân gốc.** Obsidian là kết nối phải tự động HOÀN TOÀN (KN-05…KN-07) nhưng chỉ có hai đường làm mới: hook đầu phiên (`tu_sua_chua`) và bước ⑩ sau bộ năm — cả hai gắn với «phiên» hay «một lượt», không gắn với việc DỮ LIỆU ĐỔI.

**Các hướng đã cân nhắc (đo chi phí, không đoán).**
1. Tác vụ lịch nền riêng: mỗi lần chạy là MỘT phiên agent ⇒ ước ~8–12k token/lần (CHƯA đo) ⇒ mỗi ngày ≈ 0,3 triệu, mỗi 6 giờ ≈ 1,2 triệu token/tháng; thêm cấu hình hệ thống (TQ-09). Gộp vào tác vụ tuần Governor: 0 token thêm nhưng hạn tươi 7 ngày.
2. Hook `UserPromptSubmit`: cấu hình máy (TQ-09), thêm độ trễ mỗi lượt gõ.
3. **Móc vào `ghi_so`** (đã chọn): mọi lần ghi sổ rút bài đi qua MỘT hàm; 0 token; làm mới trong vài giây sau khi tiến trình ghi thoát.

**Đã làm.** `tools/so_xac_minh_nguon.py`: sau một lần `ghi_so` THÀNH CÔNG (sau `_thay_nguyen_tu`), nếu điều kiện đủ thì đăng ký MỘT lần (atexit) việc phóng `xuat_obsidian.py --phong-nen --im --goc-du-lieu <gốc>` ở nền, tách tiến trình. Công cụ ấy tự bỏ qua khi vault chưa bật, tự so băm (tươi thì không làm gì), có khoá chống chạy chồng, chặn khi số chủ đề giảm mạnh, chỉ ghi vault.
Rào chắn (mỗi cái có đột biến riêng): chỉ khi ghi ĐÚNG sổ thật (`SO == _SO_THAT`; test/hồi quy đổi `SO` sang thư mục tạm ⇒ không) · ngoài test (`pytest` đã nạp ⇒ không) · còn dashboard thật VÀ cổng `tools/verify_dashboard.py` cạnh sổ · chưa tắt bằng `EBM_KHONG_LAM_MOI_OBSIDIAN=1` · một lần mỗi tiến trình · mọi lỗi bị nuốt (KN-09: không đổi mã thoát, nội dung sổ, hay làm chậm việc ghi).

**Kiểm.** 17 test mới (`tools/test_so_xac_minh_lam_moi_obsidian_20261202.py`); đột biến **14/14** bị bắt (bỏ từng rào, đổi `--phong-nen` thành `--ap-dung`, bỏ `--goc-du-lieu`, không tách tiến trình, gọi đánh dấu trước khi ghi xong, không nuốt lỗi…); trọn `pytest tools/` bằng Python không PyYAML: 6199 đạt · 0 hỏng; bộ chốt BH: không bài nào tái phát (lần đầu 🔴 vì chính test mới thiếu `encoding=` ở lệnh con — đã vá). **Đo đầu-cuối ngoài pytest** (thư mục thử, bản sao 3 tệp công cụ): ghi sổ ⇒ tiến trình thoát ⇒ nhật ký chuỗi cho thấy `--phong-nen --im --goc-du-lieu …` rồi `--ap-dung --im --trong-nen …` chạy THẬT. Ma trận: KN-07/Obsidian 🟠 → ✅ (ghi chú nêu chỗ hở còn lại); tổng ✅22 · 🟠0 · ⚪2 · 🔴0.

**CÒN HỞ (nói thật).** Sửa TAY dashboard giữa một phiên dài (không qua bộ năm, không ghi sổ rút bài) chỉ được làm mới ở đầu phiên kế tiếp; hòm việc canh từ 48 giờ. Tác vụ lịch nền (TQ-09) nếu bác sĩ muốn phủ cả trường hợp này vẫn làm được sau.

**Bẫy.** (a) Lần thử đầu-cuối đầu tiên của tôi để hook dùng vault MẶC ĐỊNH (`~/Obsidian-EBM` thật) với dữ liệu thử — vault thật KHÔNG đổi (manifest vẫn 05:06) chỉ vì thư mục thử thiếu cổng nên công cụ từ chối xuất đúng thiết kế; đã thêm rào «phải có `verify_dashboard.py`» và dọn thư mục thử. Thử đầu-cuối phải đặt `--vault` về thư mục thử, không để mặc định. (b) `pytest` đã nạp ⇒ hook không bao giờ phóng trong test; test dương tính phải vá `_dang_chay_kiem_thu`. (c) `ghi_so` còn nhiều chỗ gọi giữa vòng — vì thế đánh dấu một lần rồi phóng lúc thoát, KHÔNG phóng tại `ghi_so`.
