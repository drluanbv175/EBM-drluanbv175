# 07/12/2026 — Gộp nền vào chuỗi M2–M5: xung đột giả do squash khâu dưới và ba va chạm ngữ nghĩa không có xung đột chữ

**Hiện tượng (đo 07/12/2026):** chuỗi PR xếp chồng M2–M5 của đánh giá cổng G6 (phương án (b), bác sĩ duyệt 05/12/2026)
được làm trên nhánh chứa commit M1 gốc. Nhánh chính y khoa đã gộp M1 bằng squash (#537) cùng nhiều PR song song (#533,
#538, #540–#543, #542). `git merge` nhánh chính vào chuỗi báo 23 tệp xung đột. Lệnh gỡ xung đột sổ đột biến
(`dong_bo_agent_y_khoa.py --go-xung-dot`) từ chối vì 4 mục bị coi là sửa khác nhau ở hai phía.

**Nguyên nhân gốc:**
- Squash tạo một commit mới, không có quan hệ tổ tiên với M1 gốc. Git lấy điểm chung là commit TRƯỚC M1. Mọi dòng M1
  thêm vào vì thế hiện ở cả hai phía như hai thay đổi khác nhau. Phần lớn 23 «xung đột» là cùng một thay đổi.
- Ba PR song song mở rộng phạm vi một chốt: «mọi biến tổn hại mang vai `ton_hai`» (#533), «mọi mục bản thảo của mọi
  chuẩn có yếu tố đo» (#538) và «K18 áp chuẩn riêng của biến thể cho bản thảo» (#534). Dữ liệu mới của chuỗi rơi vào
  phạm vi đó nhưng không chạm cùng dòng, nên git gộp chữ sạch mà test và trọn vòng đỏ.

**Cách gộp (PR y khoa chuỗi M2–M5):**
- Gộp từng tệp bằng `git merge-file` với điểm chung THẬT là M1 gốc của chuỗi. Sổ đột biến gộp ba chiều theo mã với
  cùng điểm chung, rồi sửa trường `cu` của 3 mục cho khớp mã đã gộp. Registry agent gỡ bằng `--go-xung-dot`.
- Cox theo ma trận (#542) và nguy cơ cạnh tranh (M2) cùng ghi `su_kien_col` nhưng không chồng nhau: `ap_su_kien_cox`
  bỏ qua khi có cạnh tranh, còn `ap_canh_tranh` ghi mã 0/1/2; bảng biến A7 xét nhánh cạnh tranh trước.
- Va chạm 1: kịch bản kho `rct_do_lap` và `rct_nhi_thuc_am` khai biến biến cố bất lợi với vai `mo_ta` ⇒ đổi sang
  `ton_hai`.
- Va chạm 2: GRRAS 2011 mục 15 («Auxiliary material») chưa có tiêu chí bản thảo K18 ⇒ thêm tiêu chí «kết quả chi tiết
  ở tài liệu bổ sung/trực tuyến». Chuẩn ghi «if possible» nên thiếu chỉ là cảnh báo, như SRQR S1.
- Va chạm 3: trước gộp, GRRAS chưa từng được đo trên bản thảo của chuỗi (K18 của chuỗi chưa áp chuẩn biến thể). Sau
  gộp, trọn vòng `cross_sectional_dong_thuan` qua đủ cổng nhưng `kiem_gia_lap_16` trượt vì bản thảo thiếu GRRAS 2, 11,
  12; bản thảo cũ chấm lại bằng K18 mới cũng thiếu đúng ba mục. Sửa tại bộ sinh G7, không nới tiêu chí: Phương pháp
  chép nguyên văn khối biến thể G1 (tên và mô tả từng phương pháp đo trên một dòng); Kết quả chép lời khai tác giả về
  người đo THỰC TẾ (`gate_params.G7.measurement_conduct_actual`), không chép số đã định thành số đã thực hiện.

**Kiểm hồi quy:** pytest đầy đủ sau gộp chữ: 17371 đạt, 1 đỏ (GRRAS 15, đã vá). Sau vá, 323 test K18/bản thảo đạt.
Test mới `test_k18_grras_15_ket_qua_chi_tiet_bo_sung_chi_canh_bao`; đột biến `K18-GRRAS15-CHAN`, `K18-GRRAS15-CHUONG`,
`K18-GRRAS15-NOI` chạy trên bản sao tar: 3/3 bị bắt. Vá G7 có 4 test mới (khối GRRAS, biến thể khác không áp, kịch
bản kho khai lời tác giả, đường thật `khoi_chuan_bao_cao_g7`) và 4 đột biến bị bắt (`G7-GRRAS-NOI`, `G7-GRRAS-MUC2`,
`G7-GRRAS-THUC-TE`, `KB-DT-THUC-TE`). Trọn vòng 3 kịch bản bị chạm (`rct_do_lap`, `rct_nhi_thuc_am`,
`cross_sectional_dong_thuan`) qua `kiem_gia_lap_16` 3/3; kịch bản đồng thuận khoá gói G10, 0 ô lỗi máy.

**Bẫy phụ:** câu khai đầu tiên của kịch bản chỉ khớp tiêu chí GRRAS 11 nhờ cụm «không thay người đo» — khớp do
tình cờ. Viết lại câu khai để số người đo và số lần đo đứng gần nhau đúng như tiêu chí đòi, rồi mới tính là đạt.

**CI đột biến của PR chuỗi (đo 07/12/2026, y khoa #549):** mảnh 3 và mảnh 4 đỏ vì hai đột biến sống sót, cả hai
là chốt yếu chứ không phải lỗi mã:
- `COX-SK-CANH-TRANH` (của #542): sau gộp, `_dac_thu(v)` của M2 trả nhánh riêng cho cờ `canh_tranh`, nên vế
  `v.get("canh_tranh")` trong `ap_su_kien_cox` thừa và đột biến bỏ vế đó là tương đương. Đã bỏ vế thừa, mục sổ
  trỏ vào nhánh `canh_tranh` của `_dac_thu` (giữ mã, không xoá khỏi sổ).
- `TV1-CM-TRON-LEN` (trọn vòng đo lặp của chuỗi, CI chưa từng chạy vì chuỗi chưa có PR): mọi ca test có phần lẻ
  ≥ 0,5 nên làm tròn thường cũng ra cùng số. Thêm test bất biến «n nhỏ nhất đạt lực» với ca phần lẻ < 0,5.

**Bài học:** khi khâu dưới của một chuỗi PR xếp chồng được gộp bằng squash, lúc gộp nhánh chính vào chuỗi phải lấy
commit gốc của khâu dưới làm điểm chung, không gỡ tay từng dòng. Gộp chữ sạch chưa phải là gộp xong: PR song song thêm
chốt phủ toàn tập sẽ bắt dữ liệu mới của chuỗi mà không có xung đột chữ nào báo trước, nên phải chạy pytest đầy đủ và
trọn vòng các kịch bản bị chạm trước khi đẩy. Hai đường gộp lại có thể làm một vế chặn thành thừa — chỉ
sổ đột biến đầy đủ trên CI bắt được, nên chuỗi xếp chồng lâu không có PR là chuỗi chưa được đo đột biến.

Cần bác sĩ kiểm chứng.
