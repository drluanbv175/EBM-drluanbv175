# 29/12/2026 — Gán biến định danh bằng so khớp trên mã số kéo hệ số về 0, các phép kiểm vẫn xanh

**Phát hiện.** Từ 24/11/2026, bộ gán đa trị của G6 (repo y khoa, `BoGanPMM`) gán MỌI biến bằng so khớp trung bình dự đoán,
kể cả biến định danh từ ba mức. Khi bổ sung cách gán theo loại biến, tôi chạy cả hai cách trên cùng dữ liệu mô phỏng có hệ
số biết trước thì thấy cách cũ lệch.

**Số đo** (150 lần lặp, 300 người, biến định danh bốn mức thiếu khoảng 30 %, 10 bộ gán, đo 29/12/2026; kịch bản là hàm
`mo_phong` của `tests/test_gan_theo_loai_bien_20261229.py`, hạt giống 1000 + i):

| Hệ số | Thật | So khớp trên mã số | Hồi quy đa danh |
|---|---|---|---|
| mức 2 so với mức 1 | 1,0 | 0,84 | 1,01 |
| mức 3 so với mức 1 | −0,7 | −0,54 | −0,74 |
| mức 4 so với mức 1 | 0,7 | 0,64 | 0,75 |

Biến hai mức thì hai cách gần như nhau: hệ số thật 0,8, so khớp ra 0,825, hồi quy logistic ra 0,832.

**Nguyên nhân.** So khớp dự đoán giá trị bằng hồi quy tuyến tính trên mã số rồi lấy người có dự đoán gần nhất. Với biến định
danh, mã số không có thứ tự, nên người được gán nhận mức gần như không theo liên quan thật giữa biến đó và kết cục. Liên quan
bị pha loãng.

**Vì sao các phép kiểm không thấy.** Phép kiểm độ phủ của bộ gán (`test_mi_pmm_do_phu_20261124.py`) chỉ mô phỏng hiệp biến số
bị thiếu; biến định danh chỉ có phép kiểm «ra mã có thật». Đối chiếu Python với R cũng khớp, vì cả hai cùng gán một cách. Hai
phần mềm khớp nhau chứng minh cài đặt giống nhau, không chứng minh cách gán hợp với loại biến.

**Cách vá.** Đặc tả G6 nhận `cach_gan: "theo_loai_bien"`: biến hai mức gán bằng hồi quy logistic, biến định danh từ ba mức bằng
hồi quy đa danh, biến còn lại so khớp như cũ (White, Royston & Wood 2011, PMID 21225900, mục 2.2 và 2.3). Lượt chính chạy bằng
gói mice của R, Python gán lại để so. `chay_sap_g6 kiem` đối chiếu hai chiều với câu của kế hoạch phân tích. Cách mặc định
KHÔNG đổi: kế hoạch không định thì mọi số giữ nguyên, vì đổi cách gán là việc phải định trước khi có dữ liệu.

**Kiểm hồi quy.** Độ phủ của khoảng tin cậy và độ chệch được kiểm riêng cho từng cách gán, ở cả Python lẫn R. Không khai cách gán
thì bảy tình huống phân tích, một lượt chạy trọn kèm R và một mô hình hồi quy thứ tự cho ra đúng 563 số của mã cũ. Có 49 đột
biến ở `config/dot_bien/gan-theo-loai-bien-20261229.json`.

**Bài học.** Mô phỏng kiểm bộ gán phải có một kịch bản cho mỗi LOẠI biến mà bộ gán nhận, với hệ số thật khác 0 và mã số không
xếp theo chiều tác động. Cần bác sĩ kiểm chứng.
