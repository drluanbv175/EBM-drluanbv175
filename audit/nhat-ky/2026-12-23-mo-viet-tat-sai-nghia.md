# 23/12/2026 — Mở hàng loạt chữ viết tắt làm câu y khoa đổi nghĩa mà mọi cổng vẫn xanh (BH198)

**Hiện tượng.** Chiều 23/12 một lượt thay hàng loạt mở 16.383 chữ viết tắt trên 169 bảng để người khám dễ đọc. Rà lại ba hệ (dashboard, Obsidian, EndNote) thấy câu sai nghĩa đã lan sang hơn mười trang Obsidian:

| Câu gốc | Câu sau khi thay | Loại lỗi |
|---|---|---|
| «XẢY RA NHIỀU HƠN» | «XẢY viêm khớp dạng thấp NHIỀU HƠN» | sai nghĩa: «RA» là phó từ |
| phân loại CGA của KDIGO, ở mục Áp dụng | «phân loại đánh giá lão khoa toàn diện» | sai nghĩa: CGA có hai nghĩa |
| «HFrEF EF <50%» | «suy tim phân suất tống máu giảm phân suất tống máu <50%» | lặp cụm |
| «LoE/GoR», «guideline-strong-rec» | «mức chứng cứ/GoR», «hướng dẫn-strong-rec» | mở dở |

**Nguyên nhân gốc.** Phép thay chỉ nhìn chữ, không nhìn câu. Cổng nguồn không đọc chữ; chốt trình bày (BH196) đọc chữ nhưng không biết nghĩa y khoa. Câu sai vì thế vẫn đúng ngữ pháp và qua hết.

**Cách vá.** Phiên giữ dashboard sửa tại nguồn 56 ô ở 27 bảng (bản trước khi sửa giữ ngoài repo). Thêm `tools/kiem_viet_tat_da_nghia.py` vào bộ năm ở bước ①-quater: ba loại lỗi làm bộ năm dừng mã 3 trước khi sinh tệp. Chốt không đoán nghĩa đúng, chỉ nêu chỗ và nghĩa còn lại.

**Mức chặn đặt SAU khi đo.** Trên 190 bảng hiện hành sau khi sửa: 0 chỗ báo. Trên dữ liệu trước khi sửa: 60 chỗ, gồm đủ các câu sai nghĩa đã đọc bằng mắt. Hai mẫu lặp cụm ban đầu báo nhầm 5 mục (lặp trong ngoặc có thêm ý) nên đã thu hẹp.

**Kiểm hồi quy.** `tools/test_kiem_viet_tat_da_nghia_20261223.py` và chốt BH198 chạy `main()` thật của bộ năm. Đột biến 19/19 bị bắt.

**Giới hạn.** Chốt chỉ bắt những chữ đã khai trong bảng `DA_NGHIA`; chữ mới có hai nghĩa phải thêm dòng. Cần bác sĩ kiểm chứng.
