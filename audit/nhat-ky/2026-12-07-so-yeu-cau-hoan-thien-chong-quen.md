# 07/12/2026 — Báo «hoàn thiện» không có phép đo; yêu cầu của bác sĩ bị quên giữa các phiên ⇒ sổ yêu cầu hoàn thiện (R-29)

**Bác sĩ (nguyên văn 07/12/2026):** «Đó là tất cả vấn đề được báo là giao hoàn thiện và báo là hoàn thiện không biết đã
đúng và trung thực chưa» — rồi: «Thực hiện tất cả các vấn đề hoàn thiện cho tôi đảm bảo sự trung thực và đừng để quên sau
đó xây đi xây lại hệ thống mất thời gian;Tất cả đã có nguyên tắc hãy thực hiện đúng trung thực».

## Sự cố (đo 07/12/2026, chỉ đọc — `audit/DOI-CHIEU-YEU-CAU-HOAN-THIEN-HE-NGHIEN-CUU_20261207.md`)

Đối chiếu từng yêu cầu bác sĩ đã giao cho hệ nghiên cứu với mã sống: 13 đạt · 9 một phần · 1 chưa xây. Một số yêu cầu từng
được báo «hoàn thiện» mà chưa có phép đo chứng minh, ví dụ:
- 7/17 biến thể thiết kế chưa có kịch bản trọn vòng;
- G6 phương án (b) còn thiếu PO một phần và Cox phân tầng;
- Governor chỉ đo, không tự thi công;
- khung «1 tối cao + 3–7 vận hành + hướng hoàn thiện» từng cổng chưa xây;
- quy tắc ưu tiên chuẩn chưa có;
- ALCOA+/GRADE chưa vào sổ quy chuẩn.

**Nguyên nhân gốc:** không có NƠI MÁY ĐỌC giữ danh sách yêu cầu của bác sĩ kèm phép đo.
- Trạng thái «hoàn thiện» nằm trong lời báo cáo, bộ nhớ và dòng chỉ mục — tức là chữ người viết, không phải phép đo.
- Phiên sau không tự biết yêu cầu nào còn mở, nên có lúc xây lại thứ đã có, có lúc bỏ sót thứ chưa xây.

## Cách vá

**Repo y khoa** — lớp thứ tư của Research Governor, R-29/F-22:
- Sổ `config/yeu_cau_hoan_thien.json` gồm 26 yêu cầu. Mỗi mục có lời bác sĩ nguyên văn và phép đo máy tất định
  (AST, JSON, kịch bản trọn vòng, khung cổng, sổ engine).
- `tools/yeu_cau_hoan_thien.py kiem [--json]` tự TÍNH trạng thái: DAT · HONG · CHO_BAC_SI · KHONG_DO_DUOC.
  - CHO_BAC_SI chỉ khi dự thảo + gói 8 thành phần (NTD-00) đã có thật.
  - Đóng theo quyết định chỉ khi có lời bác sĩ nguyên văn.
  - Mục đạt có giới hạn thì in giới hạn.
- Governor đo lớp này cùng ba lớp cũ. Mục chờ bác sĩ thành dòng 👤 `viec_nguoi` và không đổi mã thoát của lớp.

**Repo gốc:**
- Hòm việc đọc `viec_nguoi` (sống) và `viec_nguoi_chung` (lượt tuần) thành dòng 👤 ưu tiên 3.
- Trang Obsidian «Việc đang chờ» hiện việc 👤 toàn hệ khi hòm việc không đọc được.
- Agent `dieu-phoi-nghien-cuu` thêm luật: chỉ báo «hoàn thiện» khi phép đo ĐẠT. Yêu cầu mới phải vào sổ NGAY, trước khi
  thi công.

## Số đo lúc gộp (ảnh chụp 07/12/2026 — không trích lại làm hiện trạng)

- 13 đạt · 13 hệ còn việc. Danh sách việc lối ra đầy đủ ở báo cáo đối chiếu §3.
- 30 engine «hướng hoàn thiện»: 16 có · 13 một phần · 1 chưa có (Auto Question Refinement).
- **Đính chính báo cáo đối chiếu:** báo cáo ghi «4 engine chưa xây: chọn mẫu, dự báo sai lệch, bản đồ chứng cứ, đề xuất
  thiết kế». Đo lại cho kết quả:
  - Design Recommendation Engine CÓ (`run_g1_auto.py::infer_study_design`);
  - ba engine kia là MỘT PHẦN;
  - con số đúng: 13 một phần + 1 chưa có.
- **Bài học kiểm chéo:** agent rà mã ghi «E-value = `run_g6_auto.py::evalue_or`». Phép đo AST bắt được rằng hàm đó chỉ
  nằm trong CHUỖI MẪU sinh kịch bản, không phải hàm thật. Ánh xạ đã sửa thành `make_sensitivity_analysis`.
  Ánh xạ của sổ engine là phép đo, không phải lời khai.

## Kiểm hồi quy

- Repo y khoa:
  - `tests/test_yeu_cau_hoan_thien_20261207.py`;
  - test lớp hệ của governor đã cập nhật cho bốn lớp;
  - 18 đột biến R-29 ở `config/dot_bien_dinh_ky.json` — 18/18 bị bắt.
- Repo gốc:
  - `tools/test_hom_viec_yeu_cau_hoan_thien_20261207.py`;
  - 5 đột biến khai ở `dot_bien_goc` của R-29 trong sổ kiểm chứng repo y khoa — 5/5 bị bắt khi thử tay.
