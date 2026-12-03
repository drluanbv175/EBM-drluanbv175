# 03/12/2026 — Hòm việc xin bác sĩ duyệt chi Claude API chạy lại kiểm máy trên đề cương đang sửa theo CAPA

Bác sĩ (nguyên văn, 03/12/2026): «Làm A,B mở CAPA cho P1;Tiếp tục nâng cấp».

## Sự cố

- Hòm việc sinh lúc 19:51 ngày 03/12 có 6 dòng 👤 «Kiểm máy API <đề tài>: báo cáo … đã CŨ — CHỜ BÁC SĨ DUYỆT gọi
  Claude API chạy lại (~0,15 USD)». Mỗi đề tài BTM và C1a có 3 dòng: A12, phản biện máy, tổng quan G0-T3/T4.
- Lúc đó cả hai đề tài đều có CAPA-20261203-01 ở trạng thái `DANG_KHAC_PHUC`, nghĩa là đề cương đang được sửa.
  Nếu bác sĩ duyệt chi tiền lúc này, báo cáo mới sẽ cũ ngay khi CAPA sửa xong. Kết quả là chi 6 lượt API cho bản
  sắp đổi.
- Governor (bước ⑫, #492) đã xử lý đúng loại việc này: «chưa tới lượt: đề tài còn CAPA mở (đề cương đang sửa);
  triệu tập trên bản đã khoá lại». Giác quan hòm việc thì chưa.

## Nguyên nhân gốc

- `tools/tu_de_xuat_viec.py::giac_quan_kiem_may_api` chỉ đọc `duyet_kiem_may_api.tinh_trang_tat_ca` (báo cáo cũ,
  hỏng hay chưa phân xử). Nó không đọc trạng thái QMS của đề tài.
- Thứ tự khâu (khâu đang mở có kiểm soát ⇒ việc khâu sau chưa tới lượt) đã được dạy cho governor và cho
  `buoc_dang_mo` (#493). Giác quan này là nơi thứ ba trình việc theo đề tài nhưng chưa được dạy.

## Cách vá

- Hàm mới `_capa_dang_mo(goc_mea, ma)` đọc `exports/<ma>/qms/CAPA/CAPA-*.json` và trả mã các phiếu có trạng thái
  ∉ `DONG`/`HUY` (cùng luật với `capa.py ds --mo`).
  - Không có phiếu ⇒ `[]`.
  - Phiếu hỏng, phiếu thiếu `trang_thai` hoặc tên đề tài lạ ⇒ `None` (không đo được).
- Trong `giac_quan_kiem_may_api`, khi đề tài còn CAPA mở thì mọi báo cáo CŨ gộp thành MỘT dòng 🤖 ưu tiên 3: «⏳ chưa
  tới lượt … chạy lại trên bản đã khoá lại». Dòng này nêu mã CAPA, lệnh là `capa.py ds --study <ma> --mo`, và không
  có `--duyet`. CAPA đóng thì dòng 👤 xin duyệt chi tự trở lại.
- Các trường hợp giữ nguyên hành vi cũ:
  - Không đọc được phiếu CAPA ⇒ giữ dòng 👤. «Không đo được» không được giấu việc của bác sĩ.
  - Báo cáo hỏng (🛎) và mục chưa phân xử của báo cáo còn hiệu lực (🛎) vẫn hiện như cũ.
  - Nhánh TỰ CHẠY theo chính sách `sync/api-khi-can.json` không đổi: giác quan không tự đổi chính sách chi tiền.

## Kiểm

- `tools/test_giac_quan_kiem_may_api_20261118.py`: thêm 14 ca (11 → 25 test, đều đạt). Kiểm đột biến 11/11 bị bắt:
  - tắt hẳn nhánh CAPA;
  - bỏ điều kiện tự chạy;
  - coi `HUY` là mở;
  - bỏ qua phiếu hỏng, bỏ qua phiếu thiếu trạng thái;
  - không bỏ dòng trùng;
  - bỏ rào tên đề tài;
  - coi thiếu thư mục là «không đo được»;
  - giấu báo cáo hỏng;
  - gắn nhãn 👤;
  - bỏ mã CAPA khỏi mô tả.
- Các bộ test hòm việc liên quan (26 tệp): 390 đạt, 1 bỏ qua.
- Đo trên dữ liệu thật ngày 03/12, trước khi gộp: 6 dòng 👤 → 2 dòng 🤖 ⏳ (mỗi đề tài một dòng: «3 báo cáo đã CŨ …
  CAPA-20261203-01»). Giác quan không chết.
