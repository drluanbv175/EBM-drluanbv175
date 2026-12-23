# 24/12/2026 — Dòng «khớp theo» của công cụ tra điểm khám in chữ sai dấu

**Phát hiện.** Dòng «khớp theo» cho bác sĩ biết thẻ được chọn vì chữ nào trong câu hỏi. Dòng ấy in «thaó», «đaí», «đương̀», «thuoc», «hit», «cáchhồi».

**Nguyên nhân gốc.** Công cụ in thẳng dạng chữ nội bộ dùng để so. Ba phép biến đổi lộ ra: dồn dấu thanh về cuối âm tiết, bỏ dấu, và dán từ ghép thành một từ.

**Cách vá.** `chu_nguoi_hoi()` trong `tools/y_dinh_diem_kham.py` ánh xạ dạng nội bộ về đúng chữ người hỏi gõ; `_TU_DAN` tách lại từ ghép đã dán. Hai chỗ dựng `_khop` đều đi qua hàm này.
Luật chọn thẻ không đổi.

**Kiểm hồi quy.** Lớp `DongKhopTheo` trong `tools/test_tra_diem_kham_bang_tien_luong_20261224.py`, 3 ca; đột biến ở từng chỗ vá đều làm chốt đỏ. Từ dán mới thêm vào `_BUNG` mà chưa có
cách in thì chốt đỏ.

**Bài học.** Chữ đã biến đổi để so khớp không được in ra màn hình; muốn in thì đi qua một hàm đưa về chữ gốc.
