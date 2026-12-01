# 01/12/2026 — Ma trận 8 nguyên tắc: phép đo báo ĐỎ khi chỉ «không tìm thấy» (CI y khoa #463 đỏ 23 làn) và công cụ mới chưa vào sổ phân công

**Repo:** `medical-ebm-automation` (PR #463, đợt 2b của ma trận 8 nguyên tắc) và repo gốc (PR #549).

## Sự cố 1 — đỏ khi vắng

**Hiện tượng.** PR y khoa #463 thêm các phép đo đợt 2b vào `tools/tam_nguyen_tac_de_cuong.py`, và 23 làn gia-lập CI đỏ với lỗi «đề cương nộp còn lỗi». Cổng K20 chặn khi ma trận có ô ĐỎ.

**Nguyên nhân gốc.** Hai nhóm phép đo trái với luật đã ghi ở `docs/TAM-NGUYEN-TAC-DE-CUONG.md` §6.1 («chỉ ĐỎ khi văn bản hoặc hồ sơ vi phạm tường minh; vắng một cam kết ⇒ ⚪»):
- Đỏ khi chỉ «không tìm thấy»: TN-HL-04, 05, 09 (khung dữ liệu thiếu), 10, 12 (trường hợp không lệch), 13, 14 (bộ câu hỏi chưa dẫn nguồn), TN-TL-04.
- Khớp nhầm câu không vi phạm:
  - TN-HL-02: tên kết cục ở dạng khung đo («thời gian đến gãy xương đầu tiên») so với câu hỏi «nguy cơ tức thời gãy xương».
  - TN-HL-07: dòng tiêu chí của CƠ SỞ (phòng khám) bị đọc như tiêu chí của người; với tổng quan hệ thống, tiêu chuẩn chọn là của nghiên cứu (PRISMA 2020 mục 5).
  - TN-TT-05: «theo định nghĩa của từng thử nghiệm» và «hướng dẫn tại phòng khám» bị coi là chuẩn ngoài.
  - TN-DD-09: «ghi số người từ chối» là đếm tổng hợp, không thu định danh.

**Cách vá.**
- Ghi MỘT luật ranh giới vào §6.1. ĐỎ chỉ khi (a) phép đo chỉ ra được một vị trí có thật mà nội dung sai, hoặc (b) bản nộp bỏ điều mà một bước ĐÃ KHOÁ đã cam kết (G0/G1/G2, thiết kế, ma trận mục tiêu–biến, SAP). Mọi trường hợp còn lại là ⚪ «chưa chứng minh được» — không đỏ, không bao giờ xanh.
- Bộ gỡ khung đo dùng chung một nguồn với cổng G7 (`g7_quality_gate._co_nhac`), không chép lại.
- Fixture gia-lập «tiêu chuẩn ESC» sửa thành «tiêu chuẩn ESC 2021»: chuẩn ngoài thiếu phiên bản là lỗi THẬT của fixture, nên sửa fixture chứ không nới phép đo.

**Kiểm hồi quy.**
- Chốt canh gác `tests/test_ma_tran_8nt_ranh_gioi_do_20261201.py`: chạy MỌI phép đo đã đăng ký trên một đề cương TRUNG TÍNH (giữ tiêu đề, mỗi phần một câu «đang soạn»). Mã nào đỏ phải nằm trong danh mục `DO_CO_CAN_CU` kèm căn cứ (a)/(b). Phép đo mới đỏ-khi-vắng sẽ làm chốt này đỏ.
- Đột biến 14/14 bị bắt.
- 5 đề cương sinh lại từ exports cuối làn đều cho ma=0, loi=0.
- Ma trận của hai đề tài thật C1a và BTM không đổi.
- Kịch bản sr_ma bỏ được một ô xanh giả.

## Sự cố 2 — công cụ mới chưa vào sổ

**Hiện tượng.** `tools/cap_trich_dan.py` được tách ra ở commit trước của #463, để chuỗi cổng không kéo thư viện `anthropic`. Nó chưa có trong `config/phan_cong_cong_cu.json`, nên `tieu_chuan_hoan_thien.py` C1 báo «chưa vào sổ» và 4 test `test_phan_cong_cong_cu` đỏ.

**Cách vá.**
- Đăng ký vào sổ: chủ `kiem-chung-trich-dan`, cổng G7/G10, nhiệm vụ G10-T2.
- Luật C3 đòi agent chủ nhắc công cụ và chốt kiểm, nên sửa NGUỒN agent ở repo gốc (#549) rồi chép bằng `tools/dong_bo_agent_y_khoa.py --vao`.
- Lần chép này đưa luôn 3 agent còn lệch (khối «Nguyên tắc duyệt» của #546) sang bản sao y khoa.

**Luật rút ra.** Công cụ mới ở `tools/` phải vào sổ phân công CÙNG commit tạo ra nó, và agent chủ phải nhắc nó.

## Bẫy đo

- Phải đo ma trận NGOÀI pytest. Dưới pytest, bộ nạp khoá thật ném `KhoaThatKhiKiemThuError`, khiến G4 hiện ⚪ giả.
- Mỗi làn gia-lập mất 10–24 phút. Muốn kiểm nhanh: chép exports cuối làn rồi chạy `sinh_de_cuong_nop_hoi_dong.py --exports-root <bản chép> --ghi --json`.

Cần bác sĩ kiểm chứng.
