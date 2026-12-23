# 24/12/2026 — Lane Windows của CI gốc bị huỷ vì chạm trần 15 phút, không phải lỗi mã

- **Hiện tượng:** PR gốc 919, commit 57e3d63b: ba lane kia xanh, `kiem-tinh (windows-latest, 3.12)` bị huỷ sau 15 phút 8 giây ở bước «Bộ test tools/»; `ci-ok` đỏ theo với dòng `kiem-tinh: cancelled`. `gh pr checks` in lane bị huỷ là «fail», dễ đọc nhầm thành test đỏ.
- **Đo:** sáu lượt Windows có kết luận gần nhất ngày 24/12/2026 chạy 10,1 tới 14,5 phút, kể cả hai lượt trên master (14,2 và 14,5 phút). Chú thích cũ của tệp workflow ghi «lượt bình thường 0,5–1,5 phút» đã sai.
- **Nguyên nhân:** `tools/` có thêm nhiều bài test, trần `timeout-minutes: 15` thì giữ nguyên.
- **Sửa:** nâng trần lên 30 phút và ghi lại số đo vào chú thích. Không bỏ bài test nào, không nới phép so nào.
- **Cách nhận ra lần sau:** xem `conclusion` của job qua `gh api …/actions/jobs/<id>`; `cancelled` cộng thời lượng đúng bằng trần là hết giờ, `failure` mới là test đỏ.
- **Còn mở:** chưa đo bài test nào chậm trên Windows; muốn rút ngắn thì chạy `pytest --durations=30` ở lane đó.
