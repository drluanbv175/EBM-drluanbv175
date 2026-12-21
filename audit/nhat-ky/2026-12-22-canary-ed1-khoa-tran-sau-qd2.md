# 22/12/2026 — Canary ed1 (BH43) đỏ vì khoá thử không mật khẩu sau khi QĐ-2 có hiệu lực

- **Hiện tượng:** lượt chốt hồi quy nền 22/12 04:51 báo BH43 tái phát: «ed1: ký khoá riêng tạm → verify CHỈ bằng khoá công; sửa nội dung → trượt». Đo lại bằng venv: đỏ. Bằng python3 hệ thống: ⚪ bỏ qua có khai báo vì thiếu `cryptography`, nên chạy tay bằng python3 không thấy lỗi.
- **Nguyên nhân gốc:** medical-ebm-automation#734 (21/12) thi hành QĐ-2: ngoài kiểm thử, khoá riêng Ed25519 chưa mã hoá bị từ chối ký. Canary ở repo gốc vẫn ghi khoá thử bằng `NoEncryption()` nên hàm ký trả `None`. Cổng chặt hơn, không hở; phép thử lạc hậu.
- **Sửa:** `tools/thu_dau_cuoi_chung_cu.py` mã hoá khoá thử bằng mật khẩu ngẫu nhiên, đặt nguồn mật khẩu, giả lập ngữ cảnh vận hành để lượt dưới pytest không rẽ sang nhánh nhận khoá trần. Thêm một phép thử âm: khoá trần, thiếu mật khẩu, sai mật khẩu đều không ký được. Không nới phép thử cũ.
- **Kiểm:** canary chạy đơn trên venv 15/15. Năm đột biến `gate_contract` trong bộ nhớ (nhận khoá trần · bỏ qua thiếu mật khẩu · sai mật khẩu vẫn nạp · xác minh luôn đúng · mất hàm nguồn mật khẩu) đều làm đỏ đúng dòng ed1.
- **Bài học:** đổi luật ký ở repo y khoa thì chạy `~/.ebm-venv/bin/python tools/thu_dau_cuoi_chung_cu.py` ở repo gốc cùng lúc; CI repo y khoa không chạy canary này. Chạy nhiều lượt canary song song làm NCBI trả 429 và dòng «PMID 30267080» đỏ giả.
