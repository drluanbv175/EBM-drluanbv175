# 04/12/2026 — Lớp quy chuẩn Q3 chỉ bắt điều khoản đầu tiên của mỗi câu căn cứ pháp quy

**Phát hiện:** khi sửa căn cứ TT43 của hồ sơ sau chấp thuận (nhật ký
`2026-12-04-tt43-dieu-6-1-a-sai-pham-vi-ho-so-sau-chap-thuan.md`). Lúc đó Q3 vẫn xanh, dù câu căn cứ trích tới sáu
điều khoản. Việc sửa được tách thành tác vụ riêng; bác sĩ cho làm trong phiên này (04/12/2026).

## Nguyên nhân gốc (hai lớp)

1. **Mẫu nhận dạng chỉ bắt một điều khoản mỗi lần.** `tools/lop_quy_chuan.py` (repo y khoa) có
   `MAU["TT-43-2024-BYT"]` (tương tự Luật 91/2025 và NĐ 356/2025) dạng `tiền tố … Điều N [khoản K] [điểm x]`, chạy
   `finditer`. Mỗi lần khớp cần một tiền tố văn bản mới. Vì vậy trong câu «Thông tư 43/2024/TT-BYT, Điều 7 khoản 1
   điểm a; Điều 18 khoản 2 điểm đ; Điều 19 khoản 2; …» chỉ 7.1.a được đối chiếu với sổ. Mẫu cũ còn đọc viết tắt
   «Điều 7.1b» thành «Điều 7». Mã «7» trong sổ chính là dấu vết của lỗi này.
2. **Quét theo từng token chuỗi.** Hằng chuỗi nối ngầm qua nhiều dòng (`"…Điều 19 khoản 2;" " Điều 20 khoản 1; …"`)
   bị tách thành nhiều token. Mảnh thứ hai không chứa tiền tố văn bản, nên 20.1 và 6.1.c (nằm ở mảnh sau) không
   bao giờ được quét, kể cả khi mẫu đã bắt được chuỗi.

## Đã sửa (tại nguồn)

### Repo y khoa

**Bộ quét Q3**
- `chuoi_dieu_khoan()` đọc tiếp qua các dấu nối «;» «,» «và» «·». Cho phép có một chú giải trong ngoặc ngay trước
  dấu nối.
- Dừng khi gặp chữ không phải điều khoản. Ở khe đầu không vượt qua tiền tố của văn bản khác, nên «…; Luật 91/2025
  Điều 23» không bị tính cho Thông tư 43. Được qua một chỗ xuống dòng giữa tiền tố và điều khoản đầu tiên.
- Áp dụng cho Thông tư 43, Luật 91 và Nghị định 356.
- Quy ước mã:
  - `N` · `N.K` · `N.K.x`
  - viết tắt «Điều 7.1b» ⇒ `7.1.b`
  - «Phụ lục I mục 6 khoản 3» ⇒ `PL-I.6.3`
  - Dải được tách từng phần tử: «khoản 2–3», «điểm a–đ» (bảng chữ đặt tên điểm không có f, j, w, z), «Phụ lục I–V».
    Dải không hợp lệ thì chỉ ghi hai đầu.
- `_doan_thi_hanh` lấy chuỗi từ cây cú pháp, nên hằng chuỗi nối ngầm và phần chữ của f-string được quét như một
  chuỗi. Chú thích vẫn lấy theo token.

**Đối chiếu văn bản gốc trước khi đăng ký**
- Thông tư 43 (vbpl.vn): Điều 2.1, 6.1.c, 8.2, 18.2.a–đ, 18.3.a–c, 19.2, 19.3, 20.1.
- Phụ lục I «Giấy chứng nhận chấp thuận đề cương» mục 6 khoản 3–6, và các Phụ lục II–V.
- WHO TRDS v1.3.1 (trang WHO): mục 13 «Intervention(s)», mục 20 «Key Secondary Outcomes».
- Sổ `config/lop_quy_chuan.json` đã thêm các mã trên và gỡ «7».

**Hai mệnh đề sửa tại mã, không đăng ký cho xanh**
- `tools/ho_so_sau_chap_thuan.py` ghi «Phụ lục I–VI là văn bản của Hội đồng». Phụ lục VI là thông báo thành lập
  Hội đồng do tổ chức thành lập gửi Bộ Y tế, nên đã sửa thành «Phụ lục I–V … do Hội đồng ban hành; Phụ lục VI là
  thông báo thành lập Hội đồng».
- `tools/xung_dot_loi_ich.py` trích Phụ lục I mục 6 khoản 3 làm căn cứ cam kết khai bổ sung xung đột lợi ích. Khoản
  này nói về việc báo Hội đồng các thay đổi đề cương, mẫu chấp thuận và tài liệu thông tin trước khi áp dụng. Thông tư
  không có điều riêng buộc khai bổ sung xung đột lợi ích, và docstring nay ghi rõ điều đó. Lời cam kết in ra cho người
  ký không đổi.

**Dạy agent**
- `dieu-phoi-nghien-cuu` biết Q3 bắt cả chuỗi điều khoản.
- Manifest đã sinh lại.

### Repo gốc
- `.claude/agents/dieu-phoi-nghien-cuu.md` (nguồn; bản sao y khoa khớp byte).

## Kiểm hồi quy

- `tests/test_lop_quy_chuan_chuoi_dieu_khoan_20261204.py` (19 ca): chuỗi đủ, chú giải trong ngoặc, dừng đúng chỗ,
  dải và dải ngược, viết tắt, Phụ lục, văn bản khác, Luật 91 / NĐ 356, nối ngầm, f-string, mã sống của
  `CAN_CU`/`CAN_CU_THU_NGHIEM`.
- Sổ đột biến: thêm 7 mục `KC-R24-Q3-CHUOI-*`; mục `KC-R24-QUET-CHU-THICH` viết lại theo mã mới. Bắt được 8/8.
- Lớp quy chuẩn Q1–Q4 và Q6 🟢. Q5 chỉ còn COPE như trước.

**Giới hạn còn lại (đo được):** Q3 chỉ đối chiếu điều khoản nằm trong cùng chuỗi với tiền tố văn bản. Hằng chuỗi
liệt kê điều khoản không kèm tên văn bản (vd `NOI_DUNG_TT43` trong `ho_so_sau_chap_thuan.py`) không được quét. Mỗi
điều trong đó đều đã có trong sổ nhờ các câu căn cứ đầy đủ ở cùng tệp.

Cần bác sĩ kiểm chứng.
