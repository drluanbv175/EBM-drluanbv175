# 03/12/2026 — Công cụ dọn worktree xếp chỗ làm của phiên đang chạy vào nhóm «gỡ được»

**Tìm ra:** trong lượt «hoàn thiện các vấn đề còn lại» ngày 03/12/2026. Hòm việc có dòng 🛎 «65 worktree tạm gỡ được».
Trước khi chạy `--ap-dung`, phiên đã chạy khô `python3 tools/don_worktree_tam.py --json …` và so mốc hoạt động của từng
worktree trong nhóm «sạch».

**Số đo (ảnh chụp 03/12/2026, khoảng 07:25 giờ VN):**
- Tổng 191 thư mục; 65 «sạch» (gỡ được); 31 còn việc dở; 2 có PR mở; 41 bản sao lưu; 52 thư mục thường.
- Trong 65 cái «sạch», 39 cái có hoạt động trong 24 giờ qua.
- `ap-dung-da-dinh-danh-20261203` mới hoạt động **0,1 giờ** trước. Đây là chỗ làm của một phiên khác đang chạy: chưa sửa
  gì nên còn sạch, chưa tới bước mở PR nên chốt «PR đang mở» (02/12) không bắt được.
- `tltk-da-dinh-danh-20261203` (2,2 giờ) và `tltk-de-tai-20261203` (2,9 giờ) cũng thuộc phiên đang làm hôm nay.
- `--ap-dung` lúc đó sẽ gỡ mất chỗ làm việc của phiên đang chạy giữa chừng.

**Nguyên nhân gốc:** «gỡ được» chỉ được định nghĩa bằng hai điều kiện: `git status --porcelain` rỗng, và nhánh không có PR
mở. Không điều kiện nào nói worktree đã **xong việc**. Một worktree vừa tạo luôn sạch, và có một khoảng thời gian trước khi
có PR. Chốt 02/12 chỉ vá đúng một khe (PR mở), chưa vá khe «trước khi có PR».

**Cách vá (`tools/don_worktree_tam.py`):**
- Thêm nhóm giữ `moi`. Một worktree sạch, không có PR mở, có **hoạt động git trong `GIU_MOI_HOAT_DONG_GIO` = 24 giờ** thì
  được giữ.
- Mốc hoạt động lấy giá trị lớn nhất trong ba nguồn: thời điểm commit của HEAD, mtime `logs/HEAD` và mtime `HEAD` trong thư
  mục git RIÊNG của worktree. Hai tệp này được ghi khi tạo worktree, checkout, commit hoặc reset.
- **Không** đọc mtime `index`, vì `git status` của chính lượt quét có thể ghi lại index; nếu đọc, mọi worktree sẽ trông như
  vừa hoạt động.
- Không đo được mốc nào ⇒ xếp «chưa đo được», không bao giờ gỡ.
- `don()` kiểm lại mốc ngay trước khi gỡ, không tin danh sách quét trước đó.
- Ảnh chụp cho giác quan hòm việc tính cả nhóm `moi` vào `so_ung_vien`. Nếu quên, các worktree này sẽ bị đếm thành «tạo
  sau lượt quét».
- Bảng in thêm dòng «giữ — hoạt động < 24 giờ».
- Không có cờ dòng lệnh để tắt chốt. Bộ kiểm giả lập «48 giờ sau» qua `_bay_gio`/`bay_gio`.

**Kiểm hồi quy:**
- `tools/test_don_worktree_tam_giu_moi_hoat_dong_20261203.py`, 11 ca, trong đó 3 ca trên git THẬT:
  - worktree vừa tạo được giữ, 48 giờ sau mới gỡ được;
  - worktree tạo bây giờ trên commit năm 2001 vẫn được giữ, nhờ `logs/HEAD`;
  - bảng in đúng nhóm.
- Đồ gá git giả của 2 tệp kiểm cũ được bổ sung mốc commit cũ. Đồ gá cũ thiếu tín hiệu mà hợp đồng mới đòi; không nới
  assertion nào. Các ca git thật cũ giả lập «48 giờ sau».
- Kiểm đột biến 10/10 đỏ đúng chỗ, phục hồi xanh. Mười đột biến:
  - ngưỡng 0 giờ;
  - quét bỏ chốt;
  - `don` bỏ kiểm lại;
  - không đo được mốc ⇒ gỡ được;
  - đọc mtime `index`;
  - chỉ dùng mốc commit;
  - ảnh chụp quên nhóm `moi`;
  - biên `≤`;
  - bảng in bỏ dòng;
  - quét: chưa đo được ⇒ sạch.

**Bài học:** «sạch» chỉ nói worktree đã commit hết. «Không có PR» chỉ nói chưa ai mở PR. Cả hai đều không nói «xong việc».
Một công cụ gỡ chỗ làm việc phải chứng minh chỗ đó đã nguội, chứ không chỉ chứng minh nó gọn. Thiếu bằng chứng thì giữ lại.
