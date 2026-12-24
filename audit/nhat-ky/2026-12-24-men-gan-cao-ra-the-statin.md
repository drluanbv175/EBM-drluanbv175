# 24/12/2026 — Hỏi «men gan cao» ra thẻ statin, «dị ứng penicillin dùng cephalosporin» bị báo sổ không có

**Đo được.** Ngay sau khi nạp mười chủ đề mới vào sổ thật (5.128 lên 5.514 thẻ), hỏi thử các câu thường gặp ở phòng khám:

- «men gan cao» ra thẻ «Statin: đo men gan một lần trước khi dùng», rồi thẻ thuốc lao. Thẻ «Men gan bất thường lần đầu: làm luôn bộ tìm nguyên nhân» không hiện.
- «men gan cao không triệu chứng» ra thẻ thuốc lao; «tăng men gan không rõ nguyên nhân» không ra thẻ nào.
- «dị ứng penicillin dùng cephalosporin được không» và «dị ứng paracetamol» bị báo «sổ không có», trong khi sổ có thẻ bảng phản ứng chéo của Bộ Y tế 2026 và thẻ quá mẫn chéo thuốc giảm đau.
- «dị ứng aspirin», «dị ứng ibuprofen dùng gì thay», «dị ứng diclofenac», «dị ứng NSAID» không ra thẻ nào, trong khi sổ có thẻ phân loại phản ứng với thuốc kháng viêm không steroid.

**Vì sao.** Thẻ và người hỏi dùng hai cách gọi. Thẻ viết «men gan bất thường», «dị ứng amoxicillin hoặc ampicillin», «quá mẫn chéo»; người hỏi gõ «men gan cao», «dị ứng penicillin», «dị ứng paracetamol». Bộ chấm 80 câu vàng và 280 câu thẻ đầu không có câu nào thuộc bốn nhóm này, nên vẫn xanh.

**Đã sửa.** Thêm bốn dòng tên khác vào danh sách đóng `_TEN_KEM` của `tools/y_dinh_diem_kham.py`. Đường này chỉ thêm chữ vào tiêu đề dùng để so, không đổi chữ của thẻ trong sổ.

**Cách làm đã thử rồi bỏ.** Thêm luật viết lại câu hỏi «men gan cao» thành «tăng men gan» vào `_BUNG`: thẻ ra đúng, nhưng dòng «khớp theo» in chữ «tăng» mà người hỏi không gõ, và «men gan cao không triệu chứng» mất hết thẻ.

**Đo lại trên sổ thật.** Bộ vàng 80/80; 280 câu thẻ đầu vẫn 241 câu đúng, 0 câu sai mà không nói. Hỏi đích danh «men gan tăng khi dùng statin», «men gan tăng khi uống thuốc lao» vẫn ra thẻ của thuốc đó.

**Lỗi thứ hai, sau khi nạp thêm 597 thẻ (6.111 thẻ).** Hỏi trơ «tăng huyết áp» ra ba thẻ của bảng «Tăng huyết áp khó kiểm soát ở người đái tháo đường», hướng dẫn chung tụt mất. Vì tên bảng có chữ «đái tháo đường», mức trừ «bối cảnh mà câu hỏi không nhắc» lại bị bỏ qua. Nay thẻ của bảng soạn riêng cho một nhóm bị trừ điểm khi câu hỏi không nhắc nhóm ấy (`bang_nhom_rieng`). Câu có nhắc đái tháo đường vẫn ra thẻ của bảng riêng. Sau sửa, 280 câu thẻ đầu giữ 245 câu đúng, 0 câu sai mà không nói; bộ vàng 79/80, câu lệch là «viêm họng liên cầu kháng sinh» vì nhãn ghi «chưa giám sát» trong khi sổ nay đã có thẻ.

**Chốt.** `tools/test_tra_diem_kham_men_gan_di_ung_20261224.py`, mười ba ca; chín đột biến đều làm đỏ đúng ca.

**Đổi kèm theo.** Gõ trơ chữ «ibuprofen» thì thẻ thứ ba nay là thẻ phân loại phản ứng, thay cho thẻ dự phòng đau đầu kiểu căng thẳng.

**Còn hở.** «men gan cao có triệu chứng mệt» chưa ra thẻ nào.
