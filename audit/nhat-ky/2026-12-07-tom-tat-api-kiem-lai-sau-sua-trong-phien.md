# 07/12/2026 — Đường API bước ⑨: bài «chưa đạt» không có lối hoàn tất chính thức, phiên phải sửa tay trạng thái

**Bối cảnh:** bác sĩ duyệt nguyên văn «duyệt API tóm tắt 13 bài theo phương án B, tối đa 30 USD». Lô 12 bài
(sau thí điểm) cho kết quả 11 bài «xong». PMID-41081381 (BDA, chế độ ăn trong táo bón mạn) dừng ở «chua_dat»: sau 2 vòng
sửa bằng Sonnet, lượt kiểm chéo thứ 3 của Opus vẫn còn 2 mục «sai», và cả hai lỗi đều có thật:
- `grade_de_xuat[3].ly_do` gộp mọi tuyên bố về kiwi thành «chứng cứ thấp», trong khi tuyên bố 26 là Very low (tr.33);
- `diem_nhan.ket_qua` xếp nước giàu khoáng vào nhóm «lợi ích hạn chế», trong khi cả 5 tuyên bố 30–34 đều là Strong
  (tr.34–36).

**Nguyên nhân gốc:** công cụ `tools/tom_tat_chung_cu_api.py` dừng đúng ở «chua_dat» (không mở vòng sửa thứ ba, có chủ ý),
nhưng không có đường chính thức nào để HOÀN TẤT bài sau khi một người hay agent sửa trong phiên. Phiên phải tự sửa tay
`api/trang_thai.json` (đặt `buoc` = «kiem») để công cụ chạy lại lượt kiểm chéo. Đó là đường tắt không có chốt: phiên sau có
thể sửa xong rồi đổi thêm mà không ghi vết, mở kiểm lại nhiều lần thành vòng sửa trá hình, hoặc bỏ sót mục sai.

**Cách vá:** thêm cửa `mo_kiem_lai` và cờ `--kiem-lai`. Cửa chỉ mở khi đủ mọi điều kiện, thiếu một điều kiện là đóng:
- bài đang «chua_dat»;
- `api/sua_trong_phien.json` có đủ các khoá `nguoi_sua`, `ly_do`, `can_cu`, `sau`, `tom_tat_sha256_sau`, và băm sau
  TRÙNG băm `tom_tat.json` hiện tại;
- bản ghi phủ mọi mục còn «sai», mỗi mục có căn cứ không rỗng;
- bản sửa không còn lỗi cổng `kiem_tom_tat`;
- mỗi bản sửa (tính theo băm) chỉ được mở đúng MỘT lượt kiểm.

Cửa không mở thêm vòng sửa: lượt kiểm lại còn sai thì bài lại «chua_dat». Nếu chạy `--goi-api` mà KHÔNG kèm `--kiem-lai`,
bài «chua_dat» bị bỏ qua, có in hướng dẫn. Cổng `kiem_tom_tat` và `kiem_ket_qua_kiem_cheo` giữ nguyên.

**Kiểm hồi quy:**
- `tools/test_tom_tat_chung_cu_api_20261207.py` thêm 10 test (tổng 28):
  - 1 ca dương: chạy khô không đổi trạng thái; mở một lần; kiểm chéo cũ bị xoá; lượt thứ hai bị chặn;
  - 7 ca bị chặn, trạng thái nguyên vẹn;
  - đầu–cuối: chỉ đúng một batch kiểm, không có batch sửa;
  - CLI: không có `--kiem-lai` thì không gọi lô.
- Đột biến tay 11/11 bị bắt, phục hồi xanh.

**Số đo của lượt (ảnh chụp 07/12/2026):**
- 13/13 bài tầng 1 đã có tóm tắt ⑨ qua API, đều đạt cả hai cổng, có Word + PDF và đã gắn vào EndNote.
- Chi thật 8,46 USD trên trần 30 USD: thí điểm 0,25; lô 12 bài 7,90; kiểm lại 41081381 0,30.
- Với lô 12 bài, công cụ ước 10,22–30,79 USD; thực chi 7,90 USD, thấp hơn cả mức thấp của ước tính. Trần cứng tính theo
  mức cao nên nghiêng về an toàn.
- Lượt kiểm lại 41081381 (sau khi sửa trong phiên): 134 mục, 0 sai.
