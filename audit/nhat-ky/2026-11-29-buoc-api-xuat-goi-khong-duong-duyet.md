# 29/11/2026 — Bước kiểm API của bộ năm không có đường nào chạy được, kể cả khi bác sĩ đã duyệt

## Triệu chứng

Bác sĩ bấm «Chạy kiểm API» cho 4 dashboard tiêu hoá ngày 29/11/2026. Chạy `tools/kiem_ngu_nghia_api.py --dashboard <tệp>
--online --goi-api` cho cả 4 tệp đều in «⚪ Bộ kiểm ngữ nghĩa API TẮT — chính sách … false» và «Tổng: không chạy (chính sách
tắt) — không chi tiền». Công cụ không có cờ nào nhận lời duyệt.

## Nguyên nhân gốc

Ngày 22/11/2026 bác sĩ nói «gọi Claude API khi tôi duyệt». PR #492 tắt mọi `tu_chay` trong `sync/api-khi-can.json` và thêm
`--duyet` cho `tools/api_khi_can.py`. Ghi chú trong chính sách viết «Công cụ có `--goi-api` cũng chỉ chạy sau lời duyệt».
Nhưng bước ④-quinquies không thuộc vòng `api_khi_can` (`--chi` chỉ nhận chu_de, de_cuong, cafes), và
`kiem_ngu_nghia_api.chay_buoc_xuat` chặn mọi giá trị khác `true`.

Hệ quả: chính sách đổi từ «tự chạy» sang «chạy khi duyệt», nhưng một trong bốn việc chỉ có nửa đầu là «tắt tự chạy». Nửa
sau, «chạy khi duyệt», không được nối. Đây là cùng họ với BH09: vá ở nơi này không tới được nơi chạy.

## Cách vá

- `tools/kiem_ngu_nghia_api.py`:
  - Thêm `--duyet "<nguyên văn>"`, chỉ đi cùng `--dashboard`.
  - Chính sách false và có lời duyệt ⇒ chạy.
  - Chính sách vắng hoặc hỏng ⇒ vẫn TẮT HẲN.
  - Lời duyệt rỗng ⇒ từ chối.
  - Lượt gọi thật nhờ lời duyệt ⇒ ghi nguyên văn lời duyệt cùng mã kết quả vào `~/.ebm-api-khi-can.json` → `duyet_xuat_goi`.
    Đây là khoá riêng; không nối vào `luot` mà giác quan hòm việc đọc theo tên việc.
  - Khi tắt, công cụ in gợi ý cờ `--duyet`.
- `tools/xuat_goi_cap_nhat.py`: thêm `--duyet-api "<…>"`, chuyển thẳng thành `--duyet`.
- Dạy skill `cap-nhat-chung-cu-y-khoa` (SKILL.md, đoạn ④-quinquies).

## Kiểm hồi quy

- Thêm `tools/test_kiem_ngu_nghia_api_duyet_20261129.py` (7 phép).
- Thêm một phép chuyển lời duyệt trong `tools/test_xuat_goi_cap_nhat_20260926_ngoai_tuyen.py`.
- Tổng 59 phép ở bốn tệp kiểm liên quan đều xanh.
- Kiểm đột biến 8/8 bị bắt rồi phục hồi xanh. Các đột biến:
  - quay về chặn mọi giá trị false;
  - bỏ tắt hẳn khi chính sách vắng/hỏng;
  - không ghi sổ;
  - nhận lời duyệt rỗng;
  - bộ năm không chuyển `--duyet`;
  - ghi vào `luot`;
  - không cắt khoảng trắng lời duyệt;
  - ghi sổ cả khi chạy khô.
- Sổ thật `~/.ebm-api-khi-can.json` không đổi sau khi chạy trọn bộ kiểm.
