# 26/12/2026 — Bộ kiểm luồng dữ liệu giả lập đỏ vì vẫn ký kiểu cũ, CI không thấy

`tools/verify_research_practical_readiness.py` ký dữ liệu giả lập bằng khoá HMAC giả. Cổng G bắt buộc chữ ký ed1 cho đề tài thật (YC-22,
QĐ-6), nên fixture G4 không khoá được (G4-HUMAN-01 REVIEW, không kèm lý do). CI repo gốc không có repo y khoa bên trong nên không chạy phép
thử này; chỉ lượt chạy trên cây chính mới thấy.
Bác sĩ duyệt 26/12/2026: «Làm cách A» — bộ kiểm đặt `EBM_ED1_BAT_BUOC=0` trong ngữ cảnh kiểm thử, như `tests/conftest.py` của repo y khoa, và
trả nguyên biến môi trường khi xong, kể cả khi lỗi. Cổng thật không đổi.
Chốt: `tools/test_research_practical_readiness.py`; 4 đột biến đều bị bắt.
