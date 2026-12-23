# 23/12/2026 — Thẻ đầu tra điểm khám trả lời sai câu hỏi; cảnh báo thuốc và khuyến cáo không ai so

Bác sĩ duyệt «Làm cả hai» sau lượt kiểm tra toàn diện hệ chứng cứ 23/12/2026.

## 1. Thẻ đầu đúng bệnh mà sai câu hỏi

**Hiện tượng.** Hỏi «lao tiềm ẩn điều trị thế nào» ra thẻ sàng lọc lao; hỏi thuốc khởi trị tăng huyết áp ra nhãn một thuốc trầm cảm của chủ đề đau đầu.
Bộ câu mẫu vẫn xanh vì chỉ hỏi «có thẻ nào mang từ khoá không», không chấm thẻ ĐẦU.

**Nguyên nhân.**
- Bộ xếp hạng chỉ có chủ đề, không có ý định của câu hỏi (điều trị, đích, theo dõi, ai cần tầm soát…).
- Chữ chỉ ý định và chữ mô tả người bệnh bị tính như tên bệnh («mới chẩn đoán», «trên 85 tuổi»).
- Tên dashboard dạng câu hỏi dài («Ở phòng khám ngoại trú, nhận ra… thế nào») làm mất tên bệnh; dashboard tầm soát nhiều ung thư đặt tiêu đề thẻ bằng tên xét nghiệm.
- Viết tắt hai nghĩa: PE là thuyên tắc phổi hay liệu pháp phơi nhiễm; GAD là lo âu lan toả hay một kháng thể.
- Bộ vàng đỏ trên sổ thật mà không nơi nào báo: CI không có sổ nên ở đó luôn bỏ qua.

**Đã sửa.** `tools/y_dinh_diem_kham.py` xếp theo chủ đề rồi ý định. Không có thẻ đúng ý thì nói ra trước (dòng 🟡, thẻ «▷ khác ý») và dẫn tới dashboard ở khối 🆕.
`tools/cham_tra_diem_kham.py` chấm thẻ đầu trên sổ thật; tụt mốc thì hòm việc báo.

**Đo (23/12/2026).** Bốn bộ câu, 32 đến 55 câu mỗi bộ, mỗi bộ khoá trước một đợt sửa rồi mở một lần. Bộ thứ ba (46 câu, viết từ thẻ bốc ngẫu nhiên, khoá trước đợt sửa cuối):

| | Thẻ đầu đúng | Sổ không có, nói rõ | Có thẻ mà nói «chưa có» | Sai mà không báo |
|---|---|---|---|---|
| Mã cũ | 25 | 1 | 13 | 7 |
| Mã mới | 40 | 2 | 4 | 0 |

Đọc bằng mắt thấy 3 trong 40 câu là đúng oan. Số trên câu đã nhìn luôn đẹp hơn thật.

## 2. Cảnh báo thuốc và khuyến cáo nằm cạnh nhau mà không ai so

**Hiện tượng.** Kênh FDA DSC, EMA DHPC và Trung tâm DI và ADR Quốc gia chưa từng chạy thật: kho không có tin nào từ ba nguồn này. Cảnh báo hiện một lần ở báo cáo tuần rồi thôi; không gì chỉ ra
khuyến cáo nào đang bảo dùng thuốc đó.

**Đã sửa.** Chạy thật lượt thu thập (ba kênh đều trả tin). `tools/canh_bao_thuoc_khuyen_cao.py` đặt mỗi cảnh báo cạnh khuyến cáo ở dashboard hiện hành, tách «đang bảo dùng» khỏi «khuyên tránh», hỏi vấn đề nào chưa nhắc nguy cơ
đó. Nối vào Hòm thư tuần, hòm việc và tự sửa chữa. Kết luận chỉ do người đọc ghi.

**Bẫy.**
- Một thông báo FDA đăng ở hai kênh, tiêu đề khác vài chữ: đếm hai lần nếu so nguyên văn.
- «Glucagon-like peptide» bị nhận là glucagon. Vắc xin phải khớp cả tác nhân, chữ «vắc xin» không đủ.
- Dashboard nhắc nguy cơ của thuốc KHÁC không phải là đã nhắc: phải cùng một mục có cả thuốc lẫn nguy cơ.
- Ô «Lưu ý» (`flag`) hay chứa chống chỉ định; không đọc ô này thì báo «chưa nhắc» oan.
- Thêm lệnh vào `SKILL.md` của tác vụ tuần khi quyền lịch chưa có lệnh đó làm cả lượt dừng ở tiền kiểm. Vì vậy Hòm thư tự đo lại, không thêm lệnh.
- Lượt tuần gọi `python3` của máy, bản đó thiếu gói của repo y khoa: chạy tay bằng `~/.ebm-venv` thì xanh, lượt lịch thì luôn «chưa đo được». Công cụ nay tự chạy lại bằng venv một lần khi thiếu gói.

**Kiểm hồi quy.** `tools/test_y_dinh_diem_kham_20261223.py`, `tools/test_cham_tra_diem_kham_20261223.py`, `tools/test_canh_bao_thuoc_khuyen_cao_20261223.py`; mọi đột biến đã thử đều bị bắt.
