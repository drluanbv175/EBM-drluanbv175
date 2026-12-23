# 23/12/2026 — Tác vụ kỹ thuật tháng chạy đủ mảng mà vẫn đo nhầm chỗ; ba tác vụ tháng dồn vào bốn ngày đầu tháng

**Bối cảnh.** Bác sĩ hỏi nên chỉnh gì cho tác vụ `kiem-tra-hoan-thien-he-thong-thang`, và dặn: «mỗi tác vụ tháng vào một chủ nhật để phòng
hạn mức không đủ». Đọc lại bản ghi lượt lịch 03/12/2026 (30 phút, «succeeded», KẾT THÚC mã 1) rồi đo từng mảng trên máy thật.

**Lộ ra (đo 23/12).**
- Mảng ⑥ kết luận «không thấy nhánh mồ côi» vì chỉ nhìn 20 nhánh mới nhất, đều sinh trong một ngày, và chỉ ở repo gốc. Đối chiếu tên nhánh
  với danh sách PR: 16 nhánh repo gốc và 39 nhánh repo y khoa có commit riêng mà chưa từng mở PR.
- SKILL dặn dùng công cụ Grep; phiên lịch trả «No such tool available: Grep». Mảng ③ bỏ dở.
- Mảng ⑤ lấy ba lượt CI mới nhất của mọi nhánh. Lúc đo, cả ba ở repo y khoa đều `queued`; ở `master` 36/58 lượt đã xong là `cancelled`.
- Mảng ④ chạy thường nên đầu ra 10 nghìn ký tự bị cắt giữa, mất đúng dòng 🔴; mã thoát 2 (có 🔴) không được giải thích trong SKILL.
- Mảng ③ và ⑦ rà bản vá theo ngày trong CLAUDE.md, nhưng các khối đó đã dời sang `audit/nhat-ky/` từ 01/10.
- Báo cáo chỉ nằm trong phiên đã lưu trữ, nên không có gì để so tháng sau. Mảng ② «đổi ngẫu nhiên» mà không ghi tháng nào soi cổng nào.
- Canary mất 24 phút nhưng chạy sau cùng.
- Lịch: ngày 1, 3 và 4 hằng tháng; kỳ 04/01/2027 còn trùng giờ gói duyệt tuần thứ Hai.

**Cách vá.**
- `tools/nhanh_chua_vao_chinh.py` (chỉ đọc, hai repo): bỏ nhánh có PR ở mọi trạng thái và nhánh có bản vá đã vào nhánh chính; mã 2 khi không
  đọc được danh sách PR.
- SKILL viết lại: canary phóng đầu tiên, lệnh dài chạy nền rồi đọc tệp, CI lọc nhánh chính và bỏ `cancelled`, luật cổng mới lấy từ
  `git log`, bảng luân phiên bốn tháng phủ 11 cổng, báo cáo lưu `state/kiem-tra-hoan-thien-he-thong/<YYYY-MM>.md` và so với tháng trước.
- Lịch: cập nhật chứng cứ Chủ nhật thứ nhất, kỹ thuật Chủ nhật thứ hai, tái kiểm rút bài Chủ nhật thứ ba.

**Bẫy cron.** `0 18 8-14 * 0` nghĩa là «ngày 8–14 HOẶC Chủ nhật». Muốn «VÀ» thì trường thứ phải mở đầu bằng `*`: `0 18 8-14 * */7`. App
Claude và `kiem_lich_nen.cac_ky` cùng hiểu như vậy (app trả kỳ tới 03/01, 10/01, 17/01/2027).

**Chốt.** `tools/test_tac_vu_ky_thuat_thang_20261223.py`: 10 ca; kiểm đột biến 17/17 bị bắt.

**Bài học.** Lượt lịch «succeeded» và có dòng KẾT THÚC chỉ nói phiên đã đi hết, không nói nó đo đúng tập hợp. Sau lượt thật đầu tiên của một
tác vụ, đọc lại bản ghi: công cụ nào báo lỗi, đầu ra nào bị cắt, danh sách nào bị giới hạn số dòng.
