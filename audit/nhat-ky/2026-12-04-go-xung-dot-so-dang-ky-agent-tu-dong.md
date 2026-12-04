# 04/12/2026 — Hai PR y khoa cùng đổi agent luôn xung đột ở sổ đăng ký: thêm `dong_bo_agent_y_khoa.py --go-xung-dot`

Bác sĩ (nguyên văn, 04/12/2026): «Gộp các PR khi xanh và cho đề xuất nâng cấp hệ thống» — rồi «Thực hiện các đề xuất và tiếp
tục nâng cấp».

## Sự cố

- Repo y khoa ghim cứng băm manifest agent trong hằng `MANIFEST_SELF_CHECK_SHA256` (`runtime/agent_registry.py`). Đây là
  chốt toàn vẹn có chủ ý: bản sao agent lệch nguồn thì `regenerate_agent_manifest.py --check` đỏ.
- Hệ quả phụ: hai PR cùng đổi agent đều sửa đúng dòng hằng đó (và thường cả các dòng kề nhau trong manifest). PR nào gộp
  sau cũng xung đột khi merge nhánh chính vào.
- Phiên 04/12/2026 gỡ tay 7 lần: #495 ×3, #500 ×2, #505 ×2. Mỗi lần gồm 7 bước: fetch, merge `--no-commit`, lấy registry
  và manifest của nhánh chính, sinh lại manifest, dán SHA kèm chú thích, `--check`, `git add`. Dễ sót bước. Hai lần đầu còn
  dính lỗi định dạng chú thích (thừa « #»).

## Nguyên nhân gốc

- Xung đột này là thao tác máy móc, không có quyết định nội dung: SHA đúng luôn là băm của manifest sinh từ agent ĐÃ GỘP.
  Vậy mà chưa có lệnh nào làm việc đó. `dong_bo_agent_y_khoa.py` mới lo chiều «chép agent gốc sang y khoa», chưa lo chiều
  «gộp hai nhánh y khoa».

## Cách vá

- `tools/dong_bo_agent_y_khoa.py --go-xung-dot <worktree đang merge>` (hàm `go_xung_dot_registry`). Công cụ CHỈ tự gỡ khi
  thoả cả ba điều kiện:
  1. Đang có `MERGE_HEAD`. Không hỗ trợ rebase/cherry-pick, vì luật là gộp nhánh chính bằng merge.
  2. Mọi tệp còn xung đột đều thuộc {registry, manifest}. Còn tệp khác xung đột (kể cả agent `.md`) thì mã 1 và không đụng
     tệp nào, vì sinh manifest từ agent còn dấu xung đột là sai.
  3. So với điểm chung, phía nhánh chỉ đổi registry ở dòng hex SHA, chú thích hoặc dòng trống. Đổi khác (vd
     `MINIMUM_AGENT_COUNT`) thì mã 1, vì lấy bản nhánh chính sẽ làm mất thay đổi đó.
- Khi đủ ba điều kiện, công cụ:
  - lấy registry và manifest của `MERGE_HEAD`;
  - sinh lại manifest từ agent đã gộp;
  - thay SHA bằng `cap_nhat_sha` (tự ngắt dòng ≤ 120 ký tự), kèm chú thích ghi gộp tới commit nào;
  - chạy `--check`, rồi `git add` hai tệp.
- KHÔNG commit, KHÔNG đẩy: người chạy test rồi commit (đặt `EBM_WORKSPACE_ROOT` cho pre-commit y khoa).
- Dạy luật tầng 2 `.claude/rules/dong-bo-may-cloud.md`, mục «Đội agent».
- Hằng SHA vẫn ghim cứng, `--check` vẫn chạy: chốt toàn vẹn không bị nới.

## Kiểm

- `tools/test_dong_bo_agent_go_xung_dot_20261204.py`: 6 test trên repo git tạm, dùng bộ sinh manifest giả nhưng có logic
  thật (manifest = băm từng agent; `--check` so manifest và SHA registry). Các ca:
  - merge thật xung đột ⇒ gỡ xong; SHA bằng băm manifest của agent hai phía; giữ chú thích nhánh chính; bản stage là bản đã
    sinh lại; không commit; chạy lại báo «không có tệp xung đột»;
  - thiếu `MERGE_HEAD` ⇒ mã 2;
  - còn xung đột ngoài sổ ⇒ mã 1, tệp không đổi;
  - nhánh đổi registry ngoài SHA ⇒ mã 1;
  - sinh manifest hoặc `--check` hỏng ⇒ mã 3;
  - CLI trả đúng mã.
- Đột biến 9/9 bị bắt, phục hồi xanh: bỏ rào MERGE_HEAD · bỏ rào xung đột ngoài sổ · bỏ rào thay đổi lạ · lấy bản HEAD thay
  MERGE_HEAD · bỏ `git add` · bỏ `--check` · mẫu cho phép quá rộng · tự commit · bỏ nhánh «không còn xung đột».
  - Lần đầu `bỏ git add` SÓT: `git checkout <commit> -- tệp` đã tự đặt bản MERGE_HEAD vào index. Test được thêm chốt «tệp
    không còn thay đổi chưa stage».
- Chạy thử trên phép gộp THẬT của #495 (04/12/2026): 8f3cc99f merge 92ad5f45 trong worktree tạm. Kết quả: mã 0, SHA
  `e46915da…` trùng bản gỡ tay 50f8f743, manifest và mọi tệp khác trùng byte; chỉ dòng chú thích khác chữ. Worktree tạm đã gỡ.
