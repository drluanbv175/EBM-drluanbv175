# 26/12/2026 — Kịch bản giả lập chạm trần 40 phút trên máy GitHub

**Phát hiện.** PR y khoa [786](https://github.com/drluanbv175/medical-ebm-automation/pull/786) đỏ ở kịch bản PLS-SEM. Bài không sai gì: máy GitHub cắt việc ở phút 40. Nhìn lại bảy lượt CI trong một ngày thì kịch bản này đã sát trần nhiều lượt mà không chỗ nào báo.

| Kịch bản (phút, từ lượt cũ tới lượt mới) | 1 | 2 | 3 | 4 | 5 | 6 | 7 (đã vá PLS-SEM) |
|---|---|---|---|---|---|---|---|
| `cross_sectional_pls_sem` | 23,7 (đỏ vì lỗi khác) | 37,1 | 34,0 | 39,4 | 38,3 | 40,3 (bị cắt) | 22,1 |
| `cohort_cai_tien_chat_luong` | 25,8 | 21,9 | 36,0 | 24,7 | 23,7 | 22,4 | 29,1 |
| `cohort_trien_khai` | 32,9 | 26,9 | 24,1 | 21,4 | 25,6 | 12,4 (dừng giữa chừng) | 29,6 |

**Nguyên nhân gốc.** Hai phép tính nặng chỉ dùng một nhân trong khi máy GitHub có bốn:

- PLS-SEM lấy mẫu lặp 5.000 lần cho bốn mô hình, ở cả hai gói R.
- Bộ tính lực của chuỗi thời gian ngắt quãng mô phỏng khoảng 60 lượt cho một bảng độ nhạy, và mỗi tiến trình tính lại từ đầu.

Thời gian mỗi lượt dao động mạnh theo máy được cấp, nên một kịch bản trung bình 25 phút vẫn có lúc tới 36.

**Cách vá** (repo y khoa). Cả hai chạy tới bốn tiến trình hoặc bốn luồng. Điều kiện giữ: số ra không đổi. PLS-SEM trùng 1.469 trường giữa một và bốn nhân; bộ mô phỏng chuỗi thời gian trùng từng bit, vì chuỗi sai số sinh một lần trước khi chia khối.

**Những lần tự làm sai trong lúc vá.**

- Gói `seminr` khi không mở được cụm tiến trình thì không trả `NULL` mà trả một đối tượng thiếu đường dẫn, nên phép lùi về chạy tuần tự phải hỏi đúng trường đó.
- Phép thử chặn mọi cụm tiến trình làm hỏng cả bước kiểm định chéo, vốn cố ý chạy một nhân để tái lập được.

**Kiểm hồi quy.** `tests/test_pls_sem_nhieu_nhan_20261226.py`, `tests/test_its_mo_phong_nhieu_luong_20261226.py` và bốn mã đột biến ở `config/dot_bien/its-nhieu-luong-20261226.json` (repo y khoa).

**Khi thấy CI đỏ ở một kịch bản:** xem thời gian chạy trước khi tìm lỗi trong bài. Việc bị cắt ở đúng trần thì ghi «cancelled», không có dòng lỗi nào của phép thử.

Cần bác sĩ kiểm chứng.
