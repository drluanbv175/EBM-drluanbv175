# 03/12/2026 — Hòm việc báo «🔴 VỠ KHOÁ» từ lượt governor cũ hơn lúc đóng CAPA (báo đỏ giả)

**Sự cố.** Bác sĩ giao: «Research Governor Agent đã được xây dựng với các nguyên tắc và sẽ thay tôi chịu trách nhiều điều
phối cả hệ thống nghiên cứu.Tiếp tục nâng cấp và hoàn thiện các vấn đề còn lại».

Khi rà việc còn lại (03/12, 04:20 giờ máy), hòm việc in hai dòng ưu tiên 1:
> 🔴 VỠ KHOÁ — ĐÃ KHOÁ mà nay bị chặn — cổng G1 (và G3) đang chặn: CAPA CAPA-20261202-01 (chinh, DANG_KHAC_PHUC)

Hai dòng này cho đề tài C1a. Đo sống lúc đó cho kết quả ngược lại:
- `capa.py ds`: CAPA-20261202-01 của C1a ở trạng thái **DONG**.
- `governor_nghien_cuu.py luot`: vỡ khoá **0**.

Giác quan `giac_quan_governor_nghien_cuu` (`tools/tu_de_xuat_viec.py`) chỉ ĐỌC ảnh chụp
`medical-ebm-automation/state/governor/luot-gan-nhat.json`:
- Lượt lưu lúc 2026-12-02T05:30Z.
- CAPA được đóng lúc 09:16Z cùng ngày; CAPA của BTM sửa lúc 14:51Z.
- Giác quan chỉ xét TUỔI lượt (hạn 8 ngày theo hiến chương). Một lượt 16 giờ tuổi vì thế vẫn được coi là hiện hành, và
  vỡ khoá đã hết được in như vấn đề đang có.

Đây là đúng kiểu lỗi mà CLAUDE.md §0.2 cấm: «không đo được» ≠ «có vấn đề» — không báo đỏ giả.

**Nguyên nhân gốc.**
- Lượt governor là ảnh chụp theo TUẦN, còn trạng thái vỡ khoá đổi theo SỰ KIỆN (đóng CAPA, chụp lại sổ khoá).
- Phép kiểm độ tươi chỉ có trục thời gian, thiếu trục sự kiện. Sự kiện QMS xảy ra sau lượt không làm kết quả lượt hết hiệu
  lực.

**Cách vá** (PR gốc, nhánh `fix/giac-quan-governor-luot-cu-hon-qms-20261203`):
- Hàm mới `_qms_doi_sau()` so mốc sửa của tệp TRẠNG THÁI QMS của từng đề tài (`exports/<mã>/qms/SO_KHOA.json` và
  `qms/CAPA/*.json`) với mốc lượt.
- Có tệp sửa sau mốc lượt ⇒ kết quả lượt của RIÊNG đề tài đó thành ⚪ «chưa đo lại» (kèm tên tệp, giờ sửa, lệnh
  `governor_nghien_cuu.py luot --ghi`). Đề tài khác giữ nguyên. Không dùng số cũ làm việc hiện hành.
- Không xét vết kiểm toán `VET_KIEM_TOAN.jsonl`, vì đó là nhật ký chứ không phải trạng thái.
- Đã kiểm: lượt governor chỉ đọc hai loại tệp trạng thái; chạy lượt sống lúc 04:18 không đổi mốc tệp nào. Vì vậy chạy
  lượt không tự làm lượt thành «cũ».
- Mã đề tài lạ (`..`, `/`, bắt đầu bằng `.`, rỗng) không được đi ra ngoài `exports/`.
- Không có thư mục `qms/` ⇒ giữ kết quả lượt. Không có tín hiệu sự kiện thì không tự phát minh ⚪; sổ khoá chưa khởi tạo
  đã có giác quan riêng báo.

**Kiểm hồi quy.**
- `tools/test_giac_quan_governor_qms_doi_sau_20261203.py`: 10 ca, gồm đúng ca 02/12; qms cũ hơn lượt thì VẪN báo 🔴 (không
  giấu vỡ khoá thật); vết kiểm toán không tính; chỉ đề tài có sự kiện thành ⚪; rào mã lạ có tệp mồi.
- Đột biến 8/8 bị bắt: bỏ `continue`; không gọi hàm; bỏ CAPA; bỏ sổ khoá; tính cả vết kiểm toán; đảo so sánh mốc; bỏ rào mã
  lạ; ⚪ cả lượt thay vì riêng đề tài.
- 1378 test của repo gốc có dùng `tu_de_xuat_viec` đạt; căn chỉnh mã 0.
- Trên ảnh chụp thật (chưa chạy lại lượt): bản cũ in 2 dòng 🔴 VỠ KHOÁ; bản mới in 2 dòng ⚪ «chưa đo lại» (C1a, BTM) kèm
  lệnh.

**Bài học.**
- Một ảnh chụp định kỳ chỉ là hiện hành khi không có sự kiện nào đổi chính thứ nó đo. Độ tươi phải xét CẢ tuổi lẫn sự kiện.
- Giác quan đọc ảnh chụp mà bỏ trục sự kiện sẽ biến một vấn đề đã giải quyết thành việc ưu tiên 1 của bác sĩ.

Cần bác sĩ kiểm chứng.
