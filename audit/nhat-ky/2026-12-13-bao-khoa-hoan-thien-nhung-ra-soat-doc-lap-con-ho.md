# 13/12/2026 — Báo «đã khoá, không còn hở» nhưng rà soát độc lập vẫn tìm ra hở thật

**Lời bác sĩ (13/12/2026, nguyên văn):** «Hãy vá tất cả vấn đề và hoàn thiện hệ thống một cách trung thực thẳng thắn để
không còn vấn đề nào hở nữa vì đã báo là không còn hở gì và đã khoá các cổng»

## Chuyện gì đã xảy ra

- Khoá hệ thống v1 được ghi lúc 10:20Z ngày 13/12 trên commit `fbc2e5ae`. Sổ đo hoàn thiện
  (`medical-ebm-automation/config/yeu_cau_hoan_thien.json`) báo 🟢 cho cả 27 yêu cầu. Bản đồ năm trục
  (`config/nam_truc_khoa.json`) phủ đủ 55 ô (11 cổng × 5 trục).
- Cùng ngày, phiên đám mây chấm từng cổng trên `893b4115` và gửi sang Mac 8 hở. Bác sĩ trả lời «Gửi sang Mac». Đo lại
  trên mã sống ra kết quả sau:

| Hở | Đo trên Mac | Loại lỗi gốc |
|---|---|---|
| G10 chỉ kiểm rút bài lúc ký | ĐÚNG | chốt chỉ chạy một lần, lúc khoá — sau khoá không còn ai đo |
| Trục G7: khai báo ICMJE trong bản thảo | ĐÚNG | lý do ánh xạ ghi «trong bản thảo», mã lại chỉ đọc cờ `gate_params` |
| G2 khoa học, G4 chất lượng | ĐÚNG MỘT PHẦN | ô có phép đo, nhưng chỉ là nguyên tắc xuyên cổng chung, không có tiêu chí riêng |
| G4 đối chiếu SAP ↔ G6 lúc khoá | ĐÚNG | kiểm nhất quán xuyên cổng chạy MUỘN (ở G6, khi đã có dữ liệu) |
| G3: rủi ro chọn mẫu/sai lệch chưa vào gói ký | ĐÚNG | công cụ đo có, nhưng kết quả không tới tay người ký |
| G0: độ lệch AI ↔ agent | ĐÚNG MỘT NỬA | `engine_khoang_trong.py` ghi báo cáo, KHÔNG công cụ nào đọc (đầu ra mồ côi); phần COMET thì sai — đã điền 08/12 |
| G8 ít test (255) | SAI | thực đo 572 hàm test / 31 tệp; G8 đã khoá hệ có kiểm đột biến từ 08/12 |
| Ký theo vai | ⚪ | khoá công Ed25519 đủ 5/5 vai; khoá riêng nằm sau rào bí mật — chưa đo được từ phiên, không phải đỏ |

Ngoài 8 hở: C1a bị **vòng khoá chết**. CAPA-20261203-01 còn mở ở khâu sau (G4, G10) nhưng vẫn chặn cả G0–G3. Phần khắc
phục G4/G10 chỉ làm được sau khi G2 khoá, nên chờ thì không bao giờ tự gỡ.

## Nguyên nhân gốc

1. **«Hoàn thiện» được đo bằng sự HIỆN DIỆN, không đo CHỨC NĂNG.** Các phép đo hỏi «ô có ít nhất một tiêu chí không»,
   «hàm có tồn tại không», «tệp test có không». Chúng không hỏi tiêu chí đó có đo đúng điều lý do ánh xạ tuyên bố hay
   không. Vì vậy 55/55 ô xanh vẫn chứa hở G7.
2. **«Khoá» bị hiểu như «không còn hở».** Khoá chỉ đóng băng một phiên bản đã đạt bộ tiêu chí ĐÃ BIẾT lúc khoá, rồi
   kiểm soát mọi thay đổi sau đó. Khoá không chứng minh rằng không còn hở nằm ngoài bộ tiêu chí. Báo cáo trước đây không
   nêu rõ giới hạn này.
3. **Ba kiểu lỗi cấu trúc mà các phép đo hiện diện không bắt được:** đầu ra mồ côi (G0), chốt chỉ chạy một lần (G10),
   kết quả không tới người ký (G3, G4).

## Cách vá (mã)

- `medical-ebm-automation` PR #641: 532db318 + 522f6567 (G10 rút bài sau phát hành, Governor ⑯) · 10d44b2f + ed2b3898
  + 40a6541b (G2/G4 năm trục, rủi ro G3 trong gói ký) · ac7ee5e9 (G4 ↔ G6 lúc khoá) · 4ac74502 + b1dbd0b6 + b185b836
  (G8) · 6b2ab343 (CAPA chỉ chặn khâu còn khắc phục dở — gỡ vòng khoá chết, TQ-11 «duyệt (a)»).
- PR nháp (bác sĩ gộp — «Gửi sang Mac»): G7-HUMAN-02 đọc mục «KHAI BÁO» của bản thảo · gói ký G0 mang khối «AI đối chiếu
  với agent».

## Phòng tái diễn

- Sổ đo hoàn thiện thêm **YC-24** ghi đủ 8 hở, mỗi hở có phép đo máy. Phép đo nhắm đúng hàm và đúng chuỗi mà bản vá
  đưa vào, nên gỡ bản vá là YC-24 đỏ lại. Hai bản vá còn ở PR nháp hiện «chờ bác sĩ» (TQ-12), không hiện xanh.
- Báo cáo khoá/hoàn thiện từ nay phải ghi rõ: khoá chứng minh **phiên bản đạt bộ tiêu chí đã biết**, không chứng minh
  «không còn hở». Hở mới từ rà soát độc lập đi vào sổ đo, không bị trả lời bằng chữ.

## Kiểm hồi quy

Test và đột biến của từng bản vá nằm trong PR tương ứng: #641 · K14 · G7 · G0. YC-24 chạy bằng
`python3 tools/yeu_cau_hoan_thien.py kiem` (repo y khoa).

## Đo lại K14 bằng Word thật (cùng đêm 13/12)

Luật K14 về độ dài mới thêm trong ngày ước số trang từ ký tự với hằng 2.500 ký tự/trang. Đó là số ước đoán, chưa đo.
Đo thật bằng cách xuất bản .docx khuôn BVQY175 sang PDF bằng Microsoft Word rồi đếm trang:

- Thân BTM là 77 trang thật, trong khi K14 báo «≥ 45». Thân C1a là 97 trang thật. Mật độ thật chỉ 1.415–1.471 ký
  tự/trang.
- Sau khi dời chi tiết sang phụ lục lần đầu, vẫn ước theo ký tự: BTM còn 35 trang, C1a 40 trang. Phần thân còn lại
  nhiều bảng nên ký tự đơn thuần không ước được số trang.
- Mô hình hai thành phần (văn xuôi + hàng bảng) khớp trên 4 bản đo, sai số lớn nhất 3 trang. Sau khi dàn trang bằng
  mô hình này, đo Word thật: **BTM 29 trang, C1a 29 trang**. Khôi phục `khoi_phuc_ban_day_du` khớp từng byte.

Nguyên nhân gốc vẫn như trên: **ước thay cho đo**. Chốt mới phải được hiệu chuẩn trên sản phẩm thật trước khi tin.

Còn mở: phần đặt vấn đề BTM khoảng 2,3 trang, C1a khoảng 2,5 trang. Hướng dẫn chung mục II.5 cho «tối đa là 2 trang»,
tính cả mục tiêu. Nguồn chữ là `gate_params.G1`, ô của bác sĩ, G1 đã khoá. Phần này không dời được nên trình bác sĩ.
