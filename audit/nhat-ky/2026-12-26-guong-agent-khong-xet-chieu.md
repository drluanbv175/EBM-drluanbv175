# 26/12/2026 — Công cụ gương agent suýt xoá nội dung y khoa mới hơn; phiên mới không tạo được worktree

**Gương agent.** `tools/dong_bo_agent_y_khoa.py --ap-dung --mo-pr` coi mọi agent lệch là «gốc mới hơn». PR y khoa 784 đã gộp trước khi gốc
nhận gương, nên công cụ dựng commit xoá nội dung mới của 9 agent. Bộ kiểm nhanh trước khi đẩy chặn được; chưa có gì lên GitHub.
Nay công cụ xét chiều bằng lịch sử git hai repo (`chieu_lech`): chỉ chép khi bản y khoa đang giữ là một bản cũ của gốc. Y khoa mới hơn ⇒
báo «gương VỀ GỐC»; hai bên cùng đổi hoặc lịch sử không đủ ⇒ «xem tay». `--vao` và dòng hòm việc theo cùng luật.
Chốt: `tools/test_dong_bo_agent_xet_chieu_20261226.py`; 12 đột biến đều bị bắt.

**Phiên mới có worktree riêng không khởi động.** Nhật ký ứng dụng Claude ghi `worktree_backlink_broken` từ 22:45 ngày 25/12/2026: ứng dụng
không nhận repo có `.git` là tệp trỏ ra `~/.ebm-git` (`.git` dời khỏi OneDrive ngày 24/11/2026). Lần tạo worktree gần nhất còn thấy trong nhật ký
là ngày 21/12/2026. KHÔNG đưa `.git` trở lại OneDrive để chữa lỗi này. Phiên cần cây riêng thì mở phiên thường ở thư mục gốc rồi tạo worktree bằng
`git worktree add ~/.ebm-worktrees/<tên>`.
