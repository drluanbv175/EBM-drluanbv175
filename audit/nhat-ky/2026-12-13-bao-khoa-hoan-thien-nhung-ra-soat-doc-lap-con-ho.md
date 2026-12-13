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
