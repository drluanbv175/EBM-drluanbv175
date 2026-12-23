# 23/12/2026 — Tiêu đề thẻ được viết lại làm công cụ tra điểm khám mất câu trả lời

**Hiện tượng.** Nạp thử 35 dashboard nối tiếp `_20261223` trên bản sao sổ cái (1.224 thẻ đổi chữ), rồi chấm lại công cụ tra điểm khám: bộ câu vàng 80 → 78/80, nhóm «sai mà không nói» trong 280 câu máy soạn 5 → 9. Tổng cộng 11 câu mất thẻ đúng, dù thẻ vẫn còn trong sổ. Sổ thật chưa đổi.

**Nguyên nhân gốc.** Bản nối tiếp viết lại tiêu đề cho dễ đọc, nên cùng một điều mang tên khác với tên người hỏi dùng. Công cụ so theo chữ, không biết hai tên là một.

| Người hỏi viết | Tiêu đề mới viết |
|---|---|
| sốt xuất huyết | Dengue |
| phân suất tống máu bảo tồn | phân suất tống máu trên 40% |
| nhịp nhanh (suy tim) | nhịp xoang còn từ 70 lần/phút |
| ngưng methotrexate | ngừng methotrexat |
| không triệu chứng | chưa có triệu chứng |
| mổ (động mạch cảnh) | bóc nội mạc |
| đau thắt lưng | đau lưng |

Kèm bốn lỗi xếp thứ tự có sẵn, trước đây bị che: «hẹp từ 70%» bị đọc thành «70 tuổi»; «đánh giá ít nhất mỗi năm» bị coi là chẩn đoán; thẻ động kinh kháng thuốc và trạng thái động kinh đứng đầu câu hỏi chọn thuốc lần đầu; câu có chữ «chống đông» làm công cụ bỏ qua «rung nhĩ», «stent» nằm ngay ở tên dashboard.

**Sửa.** `tools/y_dinh_diem_kham.py` (đưa các tên trên về một dạng ở cả câu hỏi lẫn thẻ; sửa bốn lỗi xếp thứ tự), `tools/tra_diem_kham.py` (chỉ mục cũ nhận tên «sốt xuất huyết» cho thẻ chỉ ghi «Dengue»). Dashboard, sổ cái, `decision`, `gradeLevel` không đổi.

**Hai chỗ sửa ở phía bộ chấm, không phải công cụ.** (1) `cham_tra_diem_kham.py` coi «vắc-xin» và «vắc xin» là một chữ. (2) Nhãn máy soạn của câu «đau lưng cấp thuốc giãn cơ» chỉ nhận dashboard có chữ «đau», nên loại oan thẻ cùng hướng dẫn ACP 2017 ở dashboard «Lý do khám ngoại trú thường gặp»; lý do ghi ở khoá `sua_nhan` của `thu-the-dau.json`. Bộ câu vàng do bác sĩ duyệt giữ nguyên.

| Phép đo | Sổ hiện tại, trước → sau | Sổ sau nạp thử, trước → sau |
|---|---|---|
| Bộ câu vàng (80) | 80 → 80 | 78 → 80 |
| 280 câu: đúng | 232 → 232 | 228 → 236 |
| 280 câu: nói rõ là không có | 12 → 12 | 11 → 12 |
| 280 câu: có thẻ mà nói chưa có | 31 → 31 | 32 → 27 |
| 280 câu: sai mà không nói | 5 → 5 | 9 → 5 |
| 31 câu mới, khoá trước khi sửa: đúng | 21 → 21 | 25 → 27 |

**Bài học.**
- Bản sửa đầu chỉ chặn một chiều: câu «không triệu chứng» hết nhận thẻ của người có triệu chứng, nhưng câu «có triệu chứng, mổ hay đặt stent» lại nhận thẻ CREST-2 của người chưa có triệu chứng. 391 câu chấm đều không bắt được; kiểm đột biến mới lộ ra. Luật phân nhóm người bệnh phải thử cả hai chiều. Trước bản sửa, lỗi chiều «không triệu chứng» đã có sẵn trên sổ thật.
- Bỏ từng luật mà không câu nào đổi chưa chứng tỏ luật thừa: ba luật về động kinh che cho nhau, bỏ cùng lúc thì hỏng. Phải đo cả tổ hợp và trên cả hai sổ.
- Viết lại tiêu đề hàng loạt thì chấm lại công cụ tra điểm khám trên bản sao trước khi nạp.

**Chốt.** `tools/test_tra_diem_kham_tieu_de_viet_lai_20261223.py`; 26 đột biến, mỗi đột biến làm đỏ đúng test của nó. Kết quả tra vẫn cần bác sĩ kiểm chứng.
