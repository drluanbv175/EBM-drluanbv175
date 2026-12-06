# 06/12/2026 — Sổ đột biến y khoa luôn xung đột giữa các PR song song: `--go-xung-dot` gộp ba chiều theo `ma`

Bác sĩ (nguyên văn, 06/12/2026): «Tự động gộp các PR khi xanh giúp tôi;Với các phiên xây dựng hệ thống nghiên cứu khác nhau
có đảm bảo hệ thống được hoàn thiện tốt nhất và có sự ghi nhớ giữa các phiên»

## Sự cố

- Mọi PR y khoa thêm chốt đều nối mục vào CUỐI mảng `dot_bien` của `config/dot_bien_dinh_ky.json`. Hai PR mở song song vì
  thế sửa cùng mấy dòng đuôi tệp, nên PR gộp sau luôn xung đột khi merge nhánh chính vào. Đây là đúng kiểu điểm nóng mà
  `audit/nhat-ky/README.md` mô tả cho tệp nhật ký chung trước 01/10.
- Đo trong một ngày (06/12/2026), PR y khoa phải gộp nền vì xung đột sổ (kèm registry agent): #540 bốn lần, #537 ba lần,
  #542 một lần. Ba phiên đang làm song song.
- Chưa có công cụ chung. Mỗi phiên tự viết script gộp riêng trong scratchpad (phiên trình bày: `gop_so_dot_bien_3_chieu.py`;
  phiên G6: script «giữ mục cả hai bên»). Kết quả có thể khác nhau: phát lại merge 2df20bdc (#537) cho cùng 533 mục, cùng
  nội dung theo mã, nhưng KHÁC thứ tự so với bản gộp bằng công cụ.
- `--go-xung-dot` (04/12) chỉ gỡ registry/manifest. Hễ sổ cùng xung đột là nó từ chối, nên người chạy phải quay về gỡ tay.

## Nguyên nhân gốc

Cấu trúc «nối cuối một mảng chung» làm hai PR luôn chạm cùng dòng. Không có bộ gộp chung hiểu khoá `ma`, nên mỗi lần gặp
xung đột lại là một quyết định tay mới.

## Cách vá

`tools/dong_bo_agent_y_khoa.py --go-xung-dot <worktree đang merge>` nay gỡ cả `config/dot_bien_dinh_ky.json`:

- **Hàm thuần `gop_so_dot_bien_3_chieu(chung, ours, theirs)`** gộp theo khoá `ma`, từ ba bản điểm chung · HEAD · MERGE_HEAD:
  - mục chỉ một bên thêm, sửa hoặc xoá ⇒ lấy thay đổi đó; hai bên đổi giống nhau ⇒ giữ một bản;
  - hai bên sửa khác nhau, một bên xoá còn bên kia sửa, hoặc hai bên thêm cùng mã khác nhau ⇒ xung đột thật ⇒ mã 1, không
    đụng tệp nào, kể cả registry đang gỡ được;
  - thứ tự: mục theo nhánh chính trước, mục chỉ nhánh PR có nối sau. Khoá cấp trên ngoài `dot_bien` gộp cùng luật.
- **Kiểm trước khi ghi** (`chuan_bi_so_dot_bien`): không phía nào trùng hoặc thiếu `ma`; mỗi `cu` còn ĐÚNG MỘT lần trong
  `tep` của cây đã gộp, đúng luật của `kiem_dot_bien_dinh_ky.py`. Sai ⇒ mã 1, nêu tên mục, không ghi.
- **Định dạng** giữ theo bản MERGE_HEAD (thụt lề, `ensure_ascii=False`, LF cuối tệp). Sau đó `git add`, KHÔNG commit.
- **Mọi điều kiện kiểm xong mới ghi.** Chỉ sổ xung đột thì không đụng registry.

## Kiểm hồi quy

- `tools/test_dong_bo_agent_go_xung_dot_so_dot_bien_20261206.py`: 13 test, gồm hàm thuần (bảng xung đột thật) và merge git
  thật (chỉ sổ · sổ + registry · xung đột thật không đụng tệp · `cu` lệch cây · CLI). Kèm 16 test cũ của `--go-xung-dot`
  và PR cặp: 29/29 đạt.
- Đột biến tay: 12/12 bị bắt, phục hồi xanh. Danh sách: giữ thay đổi từng phía · bỏ qua xung đột thật · thứ tự · chặn trùng
  mã · tập tệp tự gỡ · kiểm `cu` · từ chối không đụng tệp · định dạng JSON · stage · khoá cấp trên · chỉ-sổ-không-đụng-registry.
- Phát lại trên dữ liệu thật (worktree tạm, đã gỡ):
  - merge 7176d1ba (#542): công cụ cho 650 mục, KHỚP BYTE bản phiên G6 gỡ tay;
  - merge 2df20bdc (#537): 533 mục, nội dung theo mã khớp, thứ tự theo luật mới;
  - merge f9d2109e và 3888fcd0 (#540): registry/manifest khớp byte bản đã commit.

Cần bác sĩ kiểm chứng.
