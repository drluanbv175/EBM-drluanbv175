# 03/12/2026 — Hòm việc trình việc của khâu sau khi khâu trước đang mở bởi CAPA: xin duyệt chi API kiểm máy trên đề cương đang sửa, và «C1a: bước tiếp là G2 nộp IRB»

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
- Đo trên dữ liệu thật ngày 03/12, trước khi gộp: 6 dòng 👤 → 2 dòng 🤖 ⏳ (mỗi đề tài một dòng: «3 báo cáo đã CŨ …
  CAPA-20261203-01»). Giác quan không chết.

## Cùng lớp lỗi, phát hiện khi đo lại hòm việc: «C1a: bước tiếp là hồ sơ G2 nộp IRB thật» (ưu tiên 1, 👤)

- Khối ⑥ của `tu_de_xuat_viec.py` suy «bước tiếp» từ một con số: study_readiness báo «chữ ký thật: 0/6» thì ghi
  «bước tiếp là hồ sơ G2 nộp IRB thật». Nó không đọc thứ tự khâu.
- Cùng lúc đó, `buoc_dang_mo --json` đo khâu cần hoàn thiện của C1a là **G0**, đang MỞ CÓ KIỂM SOÁT bởi
  CAPA-20261203-01 (trích dẫn khâu trước). Nộp IRB lúc này là nộp đề cương đang sửa.
- **Cách vá:**
  - `khau_can_hoan_thien(goc_mea, ma)` đọc `buoc_dang_mo.py --study <ma> --json`. Đây là cùng phép đo thứ tự khâu mà
    governor, `approve_gate.py` và `thong-bao` dùng.
  - Kết quả đọc được là khâu cần hoàn thiện cùng mã CAPA của đúng khâu đó.
  - Không đọc được ⇒ `None`, ghi giác quan chết (⚪). Các trường hợp không đọc được: công cụ vắng, mã thoát 3, JSON
    hỏng, sai khuôn, hoặc khâu không đúng dạng `G<n>`.
  - Hàm thuần `viec_cong_cung_c1a(so_cc, khau)` quyết định dòng hiện ra:
    - khâu đứng trước G2 ⇒ 🤖 ưu tiên 3 «⏳ hồ sơ G2 nộp IRB chưa tới lượt: khâu cần hoàn thiện là G0 (đang MỞ CÓ
      KIỂM SOÁT bởi …)»;
    - khâu là G2 hay sau G2, hoặc không đo được ⇒ giữ nguyên dòng 👤 cũ (nguyên chữ, bộ phân loại NTD vẫn khớp TQ-02).
- **Kiểm:**
  - `tools/test_hom_viec_c1a_g2_theo_khau_20261203.py`: 17 test.
  - Đột biến 12/12 bị bắt:
    - ngưỡng G2 thành G3, ngưỡng G2 thành G1;
    - luôn trình 👤; nhãn 👤 cho dòng chờ;
    - bỏ mã CAPA; lấy CAPA của khâu khác;
    - mã thoát 3 vẫn đọc; bỏ kiểm khuôn; bỏ rào dạng khâu;
    - không ghi giác quan chết;
    - bỏ đối số `--json`;
    - không nối phép đo vào dòng thi hành.
  - Đo trên dữ liệu thật ngày 03/12: `('G0', 'CAPA-20261203-01')` ⇒ dòng ưu tiên 1 👤 thành ưu tiên 3 🤖 ⏳.

## Cùng đợt đo: PR đổi nguyên tắc có khoá bị xếp «PR hệ thống — máy gộp khi CI xanh»

- Bảng 19:51 ghi: «4 PR hệ thống chờ gộp (ngoài #491, #496) — … y khoa: #491 #494 #495 #496».
- **#495 bị xếp sai.** PR này đổi ánh xạ NTC-G1-2 trong `config/nguyen_tac_cong.json` (KNT-03, khoá băm
  `BAM_DA_DUYET`) và còn chờ bác sĩ duyệt nguyên văn.
- **Nguyên nhân:** bộ lọc `_VUNG_Y_KHOA_CAN_DUYET` (TQ-12) chỉ có sổ cái, `study_meta`, khoá công và
  `sync/nguyen-tac-duyet.json`. Nó thiếu hai tệp nguyên tắc có khoá:
  - `config/nguyen_tac_cong.json`;
  - `sync/khoa-nguyen-tac.json` — danh mục và sổ duyệt mọi bộ KNT. Sửa hợp lệ khối KNT-04…07 bắt buộc ghi sổ này.
- **Tài liệu đã đúng từ trước:** CLAUDE.md §0.5, `dieu-phoi-nghien-cuu` R-15 và `_NGUYEN-TAC-DUYET.md` đều ghi «PR chạm
  khoá/nguyên tắc ⇒ TQ-12». Chỉ mã lệch so với tài liệu.
- **Thêm một sai lệch:** #495 và gốc #596 (PR nháp chờ duyệt) lúc đo không còn là nháp. Đã chuyển lại thành nháp
  bằng `gh pr ready --undo`.
- **Cách vá:** thêm `nguyen_tac_cong\.json` và `khoa-nguyen-tac\.json` vào bộ lọc. Khớp dư theo tiền tố là hành vi sẵn
  có và nghiêng về phía an toàn, nên giữ nguyên.
- **Kiểm:**
  - `tools/test_pr_can_duyet_nguyen_tac_khoa_20261203.py`: 11 test, gồm ca mô phỏng đúng hình dạng #495 ⇒ dòng 👤,
    không lọt vào dòng 🤖.
  - Đột biến 5/5 bị bắt: bỏ từng tệp, bỏ cả hai, nới quá rộng làm mã công cụ thành việc bác sĩ.
  - Đo trên danh sách tệp thật của #495: `pr_can_bac_si_duyet` = True.

## Kiểm chung

- Các bộ test hòm việc + PR liên quan (30 tệp): 431 đạt, 1 bỏ qua. `ruff` sạch.
