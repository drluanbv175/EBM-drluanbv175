# 03/12/2026 — Sổ rủi ro G1 thiếu khâu phân tích/sai lệch lọt qua G1; khâu mở có kiểm soát bị báo «vỡ khoá»

Bác sĩ (nguyên văn, 03/12/2026): «Làm A,B mở CAPA cho P1;Tiếp tục nâng cấp».

## Sự cố

1. **Sổ rủi ro thiếu khâu (btm-dtd2-ngoai-tru-BVQY175).**
   - Sổ rủi ro G1 (`gate_params.G1.risk_register`) có 9 dòng, toàn rủi ro triển khai.
   - Sổ thiếu hẳn rủi ro của khâu «phân tích số liệu» (dữ liệu thiếu, báo cáo chọn lọc) và khâu «sai lệch» (chọn
     mẫu, người trích xuất).
   - Ma trận 8 nguyên tắc báo `TN-QC-10` ⚪ ở hai ô từ 01/12, nhưng G1 vẫn đạt và đã khoá: bộ chấm G1 chỉ kiểm hình
     thức sổ (có dòng, có mức).
   - Governor không đọc ma trận, nên ô ⚪ không thành việc của ai cho tới khi bác sĩ hỏi.
2. **Khâu mở có kiểm soát bị báo sai.**
   - Mở CAPA-20261203-01 và `so_khoa.py mo` G1 xong, nhưng `buoc_dang_mo` không đọc sổ khoá: G1 vẫn «đã khoá»
     (chấm sống PASS vì nội dung chưa đổi).
   - Vì vậy khâu đang mở báo G2, và gói ký vẫn có G2.
   - `nguyen_tac_cong thong-bao` báo G1/G3 là «ĐÃ KHOÁ nhưng nay bị chặn». Governor xếp chúng vào VỠ KHOÁ, còn hòm
     việc xin bác sĩ «cho qua» cho chính việc sửa bác sĩ vừa ra lệnh.
   - Governor còn ghi dòng tổng «sổ khoá … nguyên vẹn 2 cổng» thành một việc hệ.
3. **Duyệt lại công thức trình trước khâu trước (cùng lớp với #489).**
   - Hòm việc (NTD-11) trình 🟠👤 «duyệt lại công thức PhieuHopLe» cho C1a, dù công thức chỉ dùng ở G6 và G2/G4
     còn chưa ký.

## Nguyên nhân gốc

- Phép đo phủ khâu (`TN-QC-10`) có trong ma trận, nhưng không nằm trên đường quyết định của cổng G1 hay của
  governor.
- Trạng thái «mở có kiểm soát» chỉ nằm ở sổ khoá. Công cụ tính thứ tự khâu (`buoc_dang_mo`), mà mọi bên dùng,
  không đọc nó.
- Giác quan NTD-11 không xét thứ tự khâu.

## Khắc phục

- **CAPA-20261203-01** (BTM, mức chính, đang khắc phục):
  - Mở G1 qua `so_khoa.py mo`.
  - PR y khoa #491 bổ sung R10–R13 vào `gate_params.G1.risk_register`: sai lệch chọn, sai lệch thông tin, dữ liệu
    thiếu MNAR, báo cáo chọn lọc. Xác suất máy ước ghi «(máy ước — chủ nhiệm chỉnh)».
  - Dựng lại A13b; dấu vân tay G1 mới 01bae922182beffc.
  - Trình tự khép:
    1. bác sĩ «Gộp» #491;
    2. PI xác nhận lại G1-HUMAN-08;
    3. `so_khoa.py chup --ghi` khoá lại G1, chấm lại G3;
    4. `capa.py danh-gia` / `dong`.
- **PR y khoa #492:** governor bước ⑫ đọc ma trận 8 nguyên tắc.
  - Mã cổng hoặc mã thuộc khâu sau ⇒ ⏳.
  - `HDKH:` ⇒ một 👤 PI; còn CAPA mở ⇒ ⏳.
  - 🔴 ⇒ 🤖; ⚪ ⇒ một 🤖 gộp.
  - 21 test; đột biến 14/14.
- **PR y khoa #493:** `buoc_dang_mo` đọc sổ khoá.
  - Cổng mở bởi CAPA là khâu cần hoàn thiện, không vào gói ký; chốt thứ tự từ chối ký cổng sau.
  - Sổ hỏng ⇒ không đo được.
  - `so_khoa.chup` dùng `da_khoa_song`.
  - `thong-bao` bỏ cổng chỉ chặn vì CAPA đang giữ khâu mở.
  - Governor bỏ dòng tổng sổ khoá.
  - 17 test; đột biến 13/13; 1553 test liên quan đạt.
- **PR gốc (tệp này):** NTD-11 chỉ trình «duyệt lại công thức biến phái sinh» khi G5 đã khoá. Không đo được G5 ⇒
  vẫn trình, kèm lý do. Đột biến 5/5.
- **Dạy agent:** `ke-hoach-trien-khai` (sổ phải phủ khâu phân tích và khâu sai lệch), `dieu-phoi-g1` (chạy
  TN-QC-10 trước khi trình khoá; trình tự khâu mở có kiểm soát), `dieu-phoi-nghien-cuu` (⑫ + khâu mở có kiểm soát).

## Phòng tái diễn còn chờ duyệt

- Tiêu chí máy G1-AUTO-08 (sổ rủi ro phải phủ khâu «sap» + «sailech») đã viết và có bản vá, nhưng cần ánh xạ vào
  nguyên tắc cổng đã khoá băm (`config/nguyen_tac_cong.json`, đề xuất NTC-G1-2). Đổi nguyên tắc là quyền bác sĩ,
  nên tiêu chí nằm ở PR nháp riêng, trình kèm gói quyết định.

## Đo (03/12/2026, ảnh chụp)

- BTM: ma trận 122✅ / 0🔴 / 22⚪ → kỳ vọng 124 / 0 / 20 sau khi gộp #491.
- C1a: 126 / 1 / 17.
- Sau #493 (đo trên cây chính bằng mã worktree): BTM có khâu mở G1, gói ký rỗng, không còn 🔔 G1/G3.
- NTD-11 trên cây chính: C1a PhieuHopLe hết hiệu lực, G5 chưa khoá ⇒ không trình.

Cần bác sĩ kiểm chứng.
