# 02/12/2026 — CI đỏ cả ba môi trường: thêm một chốt vào `run_verification()` mà quên hai tập tên check kỳ vọng

**Triệu chứng.** PR #555 (commit 6fcfddd8): bốn check CI đỏ (`kiem-tinh` ubuntu 3.11 · ubuntu 3.14 · windows 3.12 + `ci-ok`). Cả ba môi trường hỏng ĐÚNG hai test, không test nào khác: `test_claude_code_repo_alignment_overall_passes` và `test_tap_check_run_verification_khop_chinh_xac_va_khong_trung` (6051 đạt · 2 hỏng).

**Nguyên nhân gốc.** Commit đã thêm `check_nguyen_tac_ket_noi()` vào `run_verification()`. Hai test trên khoá tập tên check bằng so BẰNG CHÍNH XÁC (đúng ý đồ vá 26/09/2026 — so tập con làm yếu chốt) nên đỏ khi tập thật có thêm `nguyen_tac_ket_noi`. Đây là LẶP LẠI đúng kiểu trôi 24/09 (`claude_md_budget`) và 01/12 (`khoa_nguyen_tac`): chốt hoạt động nhưng bộ test khoá tập tên không được cập nhật cùng lúc.

**Vì sao không bắt được trước khi đẩy.** Trước khi đẩy tôi chạy bài kiểm căn chỉnh (PASS), bộ test riêng của chốt mới (57 đạt) và đột biến — nhưng KHÔNG chạy trọn `tools/`. Hai test khoá tập tên nằm ngoài bộ test của chốt mới nên không lọt vào lượt nào đã chạy. Pre-commit chạy bài kiểm căn chỉnh chứ không chạy hai test này.

**Đã làm.** Sửa tại nguồn: thêm `nguyen_tac_ket_noi` vào CẢ HAI tập (không nới assertion — vẫn so bằng) ⇒ commit 745d7fac. Chạy trọn `python -m pytest tools/` như CI: **6085 đạt · 0 hỏng**.

**Phòng tái diễn.** Quy trình khi thêm một chốt vào `run_verification()`: (1) `grep -rn "<tên chốt cuối cùng đã thêm>" tools/test_*.py` để tìm mọi nơi khoá tập tên; (2) trước khi đẩy chạy TRỌN `python -m pytest tools/` — không chỉ test của chốt mới, vì chốt căn chỉnh chạm một tệp mà nhiều test khoá cùng đọc. Hai tập đã nằm đủ trong `test_claude_code_repo_alignment.py` và `test_claude_code_repo_alignment_20260926_tap_check.py`.

**Bẫy.** Một chốt khoá-tập-bằng-nhau là CÓ CHỦ Ý làm đỏ khi thêm chốt mà quên cập nhật — đó là chốt đang làm việc, không phải chốt hỏng. Sửa tập kỳ vọng, KHÔNG nới sang so tập con.
