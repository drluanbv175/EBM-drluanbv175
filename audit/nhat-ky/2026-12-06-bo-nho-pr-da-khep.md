# 06/12/2026 — Bộ nhớ giữa các phiên ghi «PR chờ gộp» mà PR đã gộp: chỉ mục đối chiếu ảnh chụp PR đang mở

Bác sĩ (nguyên văn, 06/12/2026): «Tự động gộp các PR khi xanh giúp tôi;Với các phiên xây dựng hệ thống nghiên cứu khác nhau
có đảm bảo hệ thống được hoàn thiện tốt nhất và có sự ghi nhớ giữa các phiên»

## Sự cố

- Đo 06/12/2026: 32 dòng việc dở trong MEMORY.md, 19 tham chiếu PR ghi «chờ CI / chờ gộp / lúc ghi chờ CI». Trong đó
  **16 PR thực tế ĐÃ GỘP**.
- Phiên ghi bàn giao lúc PR còn chờ CI. PR gộp sau đó, do GitHub tự gộp, do phiên khác, hoặc do bác sĩ, nên không ai sửa dòng.
- Hệ quả: dòng 🧠 của hòm việc liệt kê việc treo giả; phiên sau đo lại từ đầu, hoặc tưởng còn việc chưa xong.
- `chi_muc_bo_nho.py` cố ý không gọi mạng (hòm việc đọc nó lúc mở phiên), nên chưa có giác quan nào biết PR đã khép.

## Nguyên nhân gốc

Trạng thái PR là dữ kiện ĐỘNG mà bộ nhớ lại ghi như dữ kiện tĩnh. Không có nguồn đo nào nối hai bên.

## Cách vá

- **Phía ghi** — `tu_de_xuat_viec.giac_quan_pr_cho_gop`: giác quan này vốn đã gọi `gh pr list --state open` cho cả hai repo
  ở lượt làm mới nền của hòm việc. Nay nó ghi thêm ảnh chụp `state/pr-mo-anh-chup.json`:
  - nội dung: số PR đang mở theo repo, kể cả PR nháp; cờ `du` = danh sách chưa chạm trần `_TRAN_PR_LIST` (50);
  - ghi nguyên tử, chỉ khi đọc đủ cả hai repo;
  - CHỈ khi gọi `gh` thật (`chay` None) hoặc người gọi chỉ định `anh_chup`. Dữ liệu giả của test không bao giờ lọt vào
    `state/` thật (`state/` bị gitignore).
- **Phía đọc** — `chi_muc_bo_nho.py`, vẫn không gọi mạng:
  - `tham_chieu_pr_cho`: lấy các `#NNN` có ngữ cảnh «chờ / lúc ghi / bật tự gộp / chưa gộp» trong cửa sổ 40 ký tự trước /
    80 ký tự sau; bỏ PR kèm «ĐÃ GỘP»; tiền tố «gốc» / «yk|y khoa» quyết định repo.
  - `pr_da_khep`: MỌI PR chờ của dòng đều không mở ⇒ gắn cờ ⟳. Còn một PR mở ⇒ dòng vẫn dở thật.
  - Ảnh chụp vắng, cũ hơn 24 giờ, ở tương lai, thiếu repo, hoặc chạm trần ⇒ ⚪ không kết luận.
  - Cờ hiện ở `--viec-do` (kèm `--json`) và ở dòng 🧠 của hòm việc. KHÔNG tự sửa nội dung bộ nhớ, vì việc khác trên dòng
    có thể vẫn dở.
- Tầng 2 `dong-bo-may-cloud.md` (mục Bộ nhớ) thêm lời dạy: dòng ⟳ ⇒ đọc tệp chủ đề rồi sửa dòng; gộp PR xong thì sửa dòng NGAY. CLAUDE.md không đổi (vượt ngân sách ký tự và đang dưới khoá nguyên tắc).

## Kiểm hồi quy

- `tools/test_bo_nho_pr_da_khep_20261206.py`: 16 test, gồm trích tham chiếu trên 10 mẫu câu thật · ảnh chụp
  vắng/cũ/tương lai/thiếu/hỏng · tôn trọng tiền tố repo · `do()` + hòm việc + CLI · phía ghi không lọt dữ liệu giả · chạm
  trần · một repo không ghi.
- Trọn 20 tệp test hòm việc / chỉ mục / lời dặn / tu_de_xuat_viec: 338 đạt, 1 bỏ qua.
- Đột biến tay: 11/11 bị bắt, phục hồi xanh.
- Đo thật (gh thật, MEMORY.md thật, 06/12 ~18h):
  - ảnh chụp: gốc mở {655, 656}; y khoa mở {535, 539, 540, 542, 543};
  - 12/32 dòng việc dở được gắn cờ ⟳, đúng các dòng trỏ PR đã gộp;
  - hai dòng còn PR mở thật không bị gắn cờ: «Chuẩn trình bày» (yk #540) và «Đánh giá cổng G6» (#542 + gốc #655 còn mở dù
    #537 và gốc #645 đã gộp).

Cần bác sĩ kiểm chứng.
