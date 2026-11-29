# 29/11/2026 — Đĩa bị chiếm lặp lại: canh dung lượng máy + tự dọn phần tái sinh được

## Chỉ thị (nguyên văn bác sĩ, 29/11/2026)

- «Dung lượng vẫn còn bị chiếm dụng nhiều và Onedrive không thể sử dụng Remove»
- «Hoàn thiện vấn đề trên để tôi không phải mất thời gian về việc chiếm dung lượng không đúng nữa»

## Số đo (ảnh chụp 29/11/2026 — không trích lại làm hiện trạng)

Ổ chỉ còn ≈58 GiB trống dù dữ liệu y khoa chỉ vài GB. Năm nguồn phình LẶNG LẼ, không bộ đếm nào nhìn:

| Nguồn | Trước dọn | Sau dọn |
|---|---|---|
| Nhật ký Spotlight `~/Library/Metadata/.../PipelineStorage` | ≈5,8 GB (journal tệp thưa, phình theo số tệp OneDrive/worktree đổi) | 0,43 GiB (lượt `--tu-don` đầu tiên) |
| Lịch sử phiên Claude `~/.claude/projects` (riêng `subagents/` ≈3 GB) | 10,6 GB | 6,6 GB |
| Thư mục giả lập/thử `~/.ebm-worktrees` (`gl-*`…) | > 2 GB | đã dọn tay (33 thư mục → Thùng rác) |
| Thùng rác | ≈3,3 GB (dọn xong chỉ chuyển vào Thùng rác) | 0 (bác sĩ làm trống) |
| Mầm hộp «Remove files from OneDrive?» | git trong OneDrive (đã xử lý B1 24/11) + lệnh xoá cũ OneDrive giữ 15.435 | 7.251 |

## Nguyên nhân gốc

Mọi lần trước đều dọn TAY sau khi đĩa đã đầy, và dọn xong không có cơ chế nào canh để nó không phình lại. Spotlight và
`subagents/` tái sinh được nhưng không ai xoá định kỳ; Thùng rác không ai làm trống; «mầm» gây hộp Remove (git thật trong
OneDrive, hàng loạt lệnh xoá) chỉ lộ khi OneDrive đã hỏi bác sĩ.

## Cách vá

`tools/canh_dung_luong_may.py` + hook SessionStart (`sync/hooks-sessionstart.json`, đọc kết quả < 1 giây, im khi 🟢, cũ > 6 giờ
thì tự phóng lượt `--chay --tu-don` ở NỀN, có khoá chống chạy chồng).

- **Đo** 7 mục: đĩa trống · Spotlight · phiên Claude · thư mục tạm/giả lập · Thùng rác · mầm hộp «Remove» (`.git` thật hoặc
  ≥ 5 worktree phiên nằm trong OneDrive) · tốc độ OneDrive giữ lệnh xoá (`SafeDelete.db`, đọc BẢN SAO kèm `-wal`).
  Không đo được ⇒ ⚪, không bao giờ xanh; ⚪ không che được 🟡/🔴 (xếp hạng xanh < ⚪ < vàng < đỏ).
- **Tự dọn CHỈ ba loại tái sinh được:** journal Spotlight ĐÃ ĐÓNG (> 10 phút và không có trong `lsof`; không biết ⇒ không xoá) ·
  `subagents/` của phiên không hoạt động ≥ 14 ngày · thư mục giả lập (`gl-`, `gia-lap`, `tq-gia-lap`, `ci-gia-lap`, `-tmp-`) không `.git`,
  mọi tệp ≥ 14 ngày. Mỗi lần xoá ghi `state/canh-dung-luong-may-nhat-ky.jsonl`.
- **KHÔNG BAO GIỜ đụng:** `memory/`, nhật ký chính `*.jsonl`, `tool-results/`, worktree git (việc của `tools/don_worktree_tam.py`),
  thư mục `_…` (sao lưu EndNote, bản chạy thử cổng), mọi thứ trong OneDrive, Thùng rác (làm trống = xoá vĩnh viễn, của bác sĩ).

## Hai bẫy đo được trong lúc viết (đã vá, có test)

1. **Liên kết cứng làm số phình gấp 4.** Spotlight có 223 tệp nhưng chỉ 69 inode: đo từng tên báo 4,5 GiB trong khi `du` báo 1,1 GiB.
   Lượt dọn thật đầu tiên còn báo «giải phóng 3,32 GiB» trong khi thực giảm ≈0,7 GiB vì tính dung lượng SAU khi xoá tên đầu (số
   liên kết của tên kia tụt về 1, mất dấu «cùng inode»). Vá: mỗi inode tính một lần; dung lượng giải phóng tính TRƯỚC khi xoá.
2. **`os.walk` nuốt lỗi quyền âm thầm** — thư mục không đọc được trông như rỗng ⇒ xanh giả. Vá: mọi lỗi duyệt hạ «đo đầy đủ» ⇒ ⚪.

Và một lỗi thiết kế do chính bộ test bắt: bản đầu xếp ⚪ cao hơn 🔴 nên một mục ⚪ nuốt mất cảnh báo đỏ (mã thoát 3 thay vì 2).

## Kiểm hồi quy

- `tools/test_canh_dung_luong_may_20261129.py` — 42 test trên «home giả» (không đụng home thật), gồm kiểm trọn vòng: dọn xong thì
  `memory/`, nhật ký chính, `tool-results/`, worktree git, `_…` còn nguyên.
- **Kiểm đột biến:** 17 phép (bỏ chốt `.git` · bỏ chốt `_…` · bỏ chốt tuổi · bỏ chốt `memory/` · bỏ chốt phiên còn sống · bỏ chốt
  tác tử phụ vừa ghi · bỏ chốt journal đang mở/còn mới · không biết `lsof` vẫn xoá · bỏ khử liên kết cứng (đo + báo) · nuốt lỗi duyệt
  · đảo xếp hạng · bỏ khoá chống chạy chồng · `--bao-cao` vẫn dọn · luôn dọn · lỗi một mục dừng cả lô) — bắt 17/17. Hai lần đầu lọt
  (chốt `_…` và `--bao-cao`) là LỖ HỔNG CỦA TEST (tên thư mục trong test không khớp mẫu; chưa có test qua `main`), không phải của công cụ
  — đã bổ sung test rồi chạy lại.
- Chốt hook sẵn có `bh_hook_sessionstart` (chạy từng lệnh với trình thông dịch giả, phải gọi đúng một lần) tự phủ mục hook mới.

## Việc còn lại thuộc thẩm quyền bác sĩ

- Gộp PR; làm trống Thùng rác khi 🟡 (máy không tự làm); tự thêm thư mục OneDrive + `~/.ebm-worktrees` vào Quyền riêng tư
  Spotlight nếu muốn cắt tận gốc chỉ mục (cài đặt hệ thống — agent không đổi).
