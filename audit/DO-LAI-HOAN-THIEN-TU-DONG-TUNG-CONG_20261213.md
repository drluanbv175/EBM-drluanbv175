# Đo lại mức hoàn thiện và tự động từng cổng G0–G10 (13/12/2026, tối)

Bản này đo lại bảng `DO-TU-DONG-TUNG-CONG-20261213.md`, bản đo lúc 09:43Z trên `fbc2e5ae`, bằng bản sao đám mây.

- **Trạng thái được đo:** bản ghép thử của tàu yk #640 (d30bfdc3, gồm #623 và #636–#639) với nhánh `claude/hoan-thien-cong-theo-ban-do-20261213` (1654537a). Đây là trạng thái hệ SAU KHI hai PR này được gộp. Hai nhánh ghép không xung đột, và `BAM_DA_DUYET` khớp.
- **Khoá hệ thống:** đo sống trên cây chính máy Mac.

## 1. Hoàn thiện phần máy: đạt 100% ở cả 11 cổng

| Cổng | AUTO | HUMAN | % máy (cách tính của bản đo) | Bộ chạy | Tiêu chí có test | Tiêu chí có đột biến | Năm trục có phép đo riêng | Lỗ hổng bản đo ghi ⇒ hiện trạng |
|---|---|---|---|---|---|---|---|---|
| G0 | 10 | 9 | 53% | run_g0_auto | 19/19 | 19/19 | 5/5 | COMET: đã có G0-HUMAN-09 · engine khoảng trống AI: ĐÃ CHẠY (TQ-08) |
| G1 | 17 | 8 | 68% | run_g1_auto | 25/25 | 25/25 | 5/5 | trục đạo đức: G1-AUTO-00, 02b |
| G2 | 16 | 2 | 89% | run_g2_auto | 18/18 | 18/18 | 5/5 | khoa học: G2-AUTO-08, 06b · tái lập: G2-AUTO-04, 11 · quy định bệnh viện: cần văn bản của đơn vị |
| G3 | 20 | 7 | 74% | run_g3_auto | 27/27 | 27/27 | 5/5 | gói ký mang rủi ro JBI/ROBINS-E (A1) |
| G4 | 17 | 8 | 68% | run_g4_auto | 25/25 | 25/25 | 5/5 | đạo đức/chất lượng có phép đo riêng · SAP↔G6 đo lúc khoá (A3) |
| G5 | 20 | 1 | 95% | run_g5_auto | 21/21 | 21/21 | 5/5 | NTC-G5-6: đã quyết 12/12 + TQ-11 · REDCap: chờ dữ liệu thật |
| G6 | 18 | 1 | 95% | run_g6_auto | 19/19 | 19/19 | 5/5 | trục đạo đức: G6-AUTO-06, 08 · 18 phương pháp ngoài phạm vi: lộ ngay ở G4 |
| G7 | 12 | 5 | 71% | run_g7_auto | 17/17 | 17/17 | 5/5 | trục đạo đức: G7-HUMAN-02, AUTO-00 |
| G8 | 15 | 6 | 71% | run_g8_auto | 21/21 | 21/21 | 5/5 | đạo đức/tái lập có phép đo riêng · G8-HUMAN-02 có test + đột biến |
| G9 | 8 | 12 | 40% | run_g9_auto | 20/20 | 20/20 | 5/5 | trục tái lập: G9-HUMAN-05, AUTO-07 |
| G10 | 13 | 5 | 72% | **run_g10_assemble** (bản đo đếm sót) | 18/18 | 18/18 | 5/5 | rút bài trước và sau phát hành (A4) |
| **Tổng** | 166 | 64 | **72%** | **11/11** | **230/230** | **230/230** | **55/55** | |

- Sổ đột biến toàn hệ có 4148 đột biến, so với 4048 lúc 09:43Z.
- Cách đo «có test»: có ít nhất một tệp test nhắc mã tiêu chí.
- Cách đo «có đột biến»: có đột biến nhắm đúng đoạn mã quanh tiêu chí, hoặc nhắm hàm mà tiêu chí gọi. Kịch bản đo đặt ở `scratchpad/do/do_phan_may.py` và `bang_cham.py`.

## 2. Khoá hệ thống (cây chính máy Mac, fbc2e5ae): 🟢 DAT 9/9

Bản đo đám mây lúc 09:43Z ghi CHUA_KHOA. Trên máy Mac:
- Bốn lớp Governor đều 🟢: kiểm chứng 30, agent 6, quy chuẩn 8, yêu cầu hoàn thiện 27. Không có mục 🤖, 👤 hay ⚪ nào.
- Agent đạt 64/64, điều phối 13/13.
- 8/8 bộ nguyên tắc đã khoá.
- Bản sao agent trùng byte bản nguồn 100/100.
- Kiểm `ci-ok` thành công.
- Năm trục đều 🟢.
- Kiểm soát thay đổi: SACH.

## 3. Vì sao «% máy» dừng ở 72% và không nên đẩy lên 100%

Có 64 tiêu chí HUMAN. Đó là chữ ký hoặc quyết định mà chuẩn quốc tế buộc phải do đúng người chịu trách nhiệm:
- IRB: Tuyên bố Helsinki, ICH-GCP E6(R3);
- PI và thống kê viên ký SAP: ICH E9;
- phản biện độc lập: COPE;
- từng tác giả: ICMJE 1/2026;
- PI khoá gói phát hành.

Chuyển các tiêu chí này thành AUTO nghĩa là máy ký thay người, vượt ranh giới thẩm quyền của hệ.

Phần máy làm được ở các tiêu chí HUMAN đã tự động. Máy kiểm dữ kiện người khai rồi mới cho PASS. Ví dụ:
- G0-HUMAN-05 đòi đủ 5/5 tiêu chí FINER, mỗi tiêu chí có lý do.
- G8-HUMAN-02 đòi sổ cái có chữ ký đúng vai phản biện, trên đúng bản A9.
- G9-HUMAN-04 chặn cứng (BLOCK) khi dữ liệu nhạy cảm đã bị tải lên AI.

Máy cũng dựng sẵn gói ký theo đúng vai và đúng thứ tự (`buoc_dang_mo.py`).

## 4. Hai đề tài thật (đo sống bằng `buoc_dang_mo.py`)

- **C1a:** G0/G1/G3 đã khoá. Khâu đang mở là **G2**, đạt chuẩn, gói ký IRB đã sẵn (G2-HUMAN-01/02, READY_FOR_IRB_SUBMISSION). Ở G4 còn thiếu dữ kiện thật của PI và thống kê viên: số đăng ký OSF, người thống kê, SOP, §5. Thiếu ở các mục G4-AUTO-10, G4-HUMAN-01 và G4-HUMAN-08.
- **BTM:** G0/G1/G3 đã khoá. Khâu đang mở là **G2**, còn thiếu dữ kiện thật của PI và IRB ở G2-AUTO-05, G2-HUMAN-01 và G2-HUMAN-02.

Cần bác sĩ kiểm chứng.
