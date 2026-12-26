# 26/12/2026 — Thẻ phiên mới không khởi động được vì ứng dụng không tạo được worktree

**Sai thế nào.** Một thẻ việc mở phiên mới với `use_worktree: true`. Bác sĩ bấm thì phiên hỏng ngay, chưa nhận việc: «Claude
Desktop could not anchor this repository: this folder's .git is a link … so no worktree was created».

**Vì sao.** `.git` ở cây chính của cả hai kho là tệp trỏ ra `~/.ebm-git/`, dời khỏi OneDrive có chủ ý từ 24/11/2026. Ứng dụng
Claude coi đó là kho không neo được và luôn từ chối tạo worktree. `git worktree add` chạy bình thường; các phiên mở bằng
`use_worktree: false` cũng vậy.

**Đã sửa.** Thẻ thay mở với `use_worktree: false`; đề bài dặn phiên tự `git worktree add` vào `~/.ebm-worktrees/` và không
commit, đổi nhánh hay stash ở cây chính. Luật ghi ở `.claude/rules/dong-bo-may-cloud.md`, dòng `.git` ngoài cây.

**Kiểm.** Đối chiếu tham số của mọi thẻ đã mở trong phiên và nhật ký ứng dụng `~/Library/Logs/Claude/main*.log` (câu lỗi có từ
ít nhất 21/12/2026): thẻ hỏng là thẻ duy nhất có `use_worktree: true`. Đây là hành vi của ứng dụng, repo không có chốt tự động
nào đo được.
