# 26/12/2026 — Che ô dưới 5 người mà vẫn để lộ số người còn lại của nhóm

**Phát hiện.** Kế hoạch phân tích có thể đòi áp ngưỡng công bố cho cả phần còn lại của nhóm, vì «17/20 người» cho biết ngay 3 người còn lại. Đem một câu như vậy cho bộ dựng bài đọc thử: máy lấy đúng ngưỡng 5, bỏ qua vế sau, in nguyên «17/20, 85,0%» và cổng G7 báo đạt.

| Lỗi | Vì sao không chốt nào thấy |
|---|---|
| Vế «phần còn lại của nhóm» của quy tắc bị bỏ qua | Bộ dựng và cổng đọc chung một hàm chỉ trả về con số ngưỡng |
| «15,0% (3/20)» bị che thành «15,0% (< 5/20)», nhân lại vẫn ra 3 | Mẫu tìm chỉ nhìn chữ đứng sau phân số |
| Cổng báo sai khi hai nhóm cùng mẫu số bị đoán là «có» và «không» của một nhóm | Phép đoán được trộn vào các phương trình chắc chắn |

**Nguyên nhân gốc.** Hàm đọc quy tắc rút một câu có hai vế thành một con số rồi báo «đọc được». Giới hạn này có ghi ở cuối tài liệu, nhưng khi kế hoạch phân tích đòi đúng điều đó thì không chỗ nào báo.

**Cách vá** (repo y khoa). Hàm đọc quy tắc trả thêm khoá `phan_con_lai`. Kế hoạch đòi thì ô đó ghi «không nêu/20», bỏ tỷ lệ và khoảng tin cậy ở bảng, câu văn, số tiếp cận, bảng chẩn đoán; hình mang số đếm như vậy không được nhúng; bộ giải chống tính ngược coi số người còn lại là một ô ảo nhỏ. Kế hoạch không nói hoặc nói rõ là không xét thì mọi thứ như cũ. Vừa đòi vừa bỏ thì cổng ghi «chưa đo được».

**Những lần tự làm sai trong lúc vá.** Phép liệt kê mọi bảng nhỏ rồi thử tính ngược bắt được ba lỗi mà các phép thử viết tay không thấy:

- Bảng chỉ có một cột «Toàn mẫu» coi số của chính nó là đã in ở nơi khác, nên không che.
- Bảng chéo 17, 2, 1 trên tổng 20: hai ô nhỏ đã che mà ô 17 cạnh tổng 20 vẫn cho biết 3 người.
- Cổng đoán hai hàng cùng mẫu số là bù nhau nên báo sai trên chính bài đã che đúng.

**Điều cần nói với người chọn quy tắc.** Kết cục có tỷ lệ cao thì nhóm nhỏ thường bị ẩn: tỷ lệ 85% và nhóm 20 người thì khoảng 79% khả năng còn lại 1 đến 4 người, nhóm 50 người còn khoảng 11%. Nên định trước cách gộp nhóm nhỏ cùng lúc với chọn quy tắc.

**Kiểm hồi quy.** `tests/test_che_phan_con_lai_20261226.py` (61 phép thử) và sổ `config/dot_bien/che-phan-con-lai-20261226.json` (36 đột biến, đều bị bắt) ở repo y khoa.

Cần bác sĩ kiểm chứng.
