# 01/12/2026 — Research Governor: hiến chương P→R→F, chốt ba trục trước khi ký, lớp Research OS và lượt tuần thay `ebm-nckh-qy175`

## Lời bác sĩ (nguyên văn)
- «Hãy hoàn thiện dieu-phoi-nghien-cuu như một "Research Governor Agent" làm trung tâm điều phối toàn bộ 10 cổng.Agent này
  sẽ thay tôi chịu trách nhiều điều phối cả hệ thống nghiên cứu.Xây dựng một cách tốt nhất cho tôi,xây dựng từ bộ nguyên tắc
  (Principles), yêu cầu (Requirements) và chức năng nhiệm vụ rõ ràng.Sau đó hoàn thiện các vấn đề được đề xuất và nâng cấp»
- «Không cho phép bất kỳ nghiên cứu nào chuyển sang bước tiếp theo cho đến khi bước hiện tại đáp ứng đầy đủ các tiêu chuẩn
  khoa học, đạo đức và chất lượng đã được định nghĩa trước, đồng thời mọi quyết định phải có khả năng giải thích và truy vết.»
- «Có cần hoàn thiện Cơ chế đánh giá tác động giữa các cổng (Impact Analysis), hệ thống chấm điểm chất lượng nghiên cứu
  (Scoring Engine) và Data Governance để hệ thống trở thành Research Operating System;Nếu được hãy hoàn thiện giúp tôi»

## Đo trước khi xây (01/12/2026)
- Hệ đã có công cụ cho từng khâu (`buoc_dang_mo`, `so_khoa`, `capa`, `nhat_quan_xuyen_cong`, `hop_dong_sap`,
  `nguyen_tac_cong`, `hoi_dong_cong`), nhưng không có nhịp nào tự rà mọi đề tài thật. Agent chỉ chạy khi bác sĩ mở phiên.
  Ví dụ: hợp đồng SAP của C1a lệch bản SAP (G4-AUTO-13) chỉ lộ khi pytest toàn bộ chạy trong một PR.
- `approve_gate.py` chấm quality gate và thứ tự khâu trước khi ký, nhưng không đòi đủ BA TRỤC (khoa học · đạo đức &
  nguyên tắc · chất lượng). Cụ thể, một gói có thể ký khi trục đạo đức còn ⚪.
- Routine `ebm-nckh-qy175` (rà hồ sơ đề tài QY175) chỉ chạy tay, không cron, không dấu vết máy-đọc-được, phạm vi một đề tài.

## Đã làm
- **Repo y khoa:**
  - `config/research_governor.json`: 12 nguyên tắc (nguyên văn khoá theo KNT-01/NTD-00/KNT-03 và lời 01/12) → 21 yêu cầu
    (mỗi yêu cầu có công cụ đo) → 17 chức năng.
  - `tools/governor_nghien_cuu.py` (`hien-chuong` · `luot` · `bao-cao`) chỉ gọi lệnh trong `LENH_DUOC_GOI` (đọc).
    - Mỗi lệnh để lại dòng vết: lệnh · mã · SHA-256 đầu ra · số giây.
    - Mỗi kết luận có `ly_do_ket_luan`.
    - Hiến chương đỏ khi nhịp tuần lệch sổ lịch nền (`sync/lich-nen-ky-vong.json`) hoặc SKILL không chạy `luot --ghi`.
  - Chốt ba trục trước khi ký: `approve_gate._chot_ba_truc` gọi `nguyen_tac_cong.kiem_ba_truc(ghi_vet=True)`.
    - Chưa đủ thì TỪ CHỐI ký và ghi sự kiện vào sổ QMS.
    - REJECTED và GATE_A/B không xét.
  - Lớp Research OS, cả ba chỉ đọc; ⚪ không bao giờ tính là xanh:
    - `phan_tich_tac_dong.py`: sửa khâu N lan tới khâu đã khoá nào, chữ ký vai nào.
    - `cham_diem_nghien_cuu.py`: thang nội bộ, không phải chuẩn quốc tế.
    - `quan_tri_du_lieu.py`: D1–D6.
  - Agent `dieu-phoi-nghien-cuu` mang trọn hiến chương; bốn công cụ vào `config/phan_cong_cong_cu.json`.
- **Repo gốc:**
  - Tác vụ lịch `ebm-governor-nghien-cuu-tuan` (CN 18:30):
    - `sync/scheduled-tasks/ebm-governor-nghien-cuu-tuan/SKILL.md`;
    - sổ kỳ vọng (dấu vết `state/governor-nghien-cuu-tuan.log` qua `ghi_dau_vet_lich.py`, mốc 06/12/2026);
    - khai quyền ở `sync/quyen-lich-nen.json`.
  - Giác quan hòm việc `giac_quan_governor_nghien_cuu` (`tools/tu_de_xuat_viec.py`) chỉ đọc
    `medical-ebm-automation/state/governor/luot-gan-nhat.json`. Phân loại:
    - vỡ khoá ⇒ 👤 ưu tiên 1;
    - hệ còn việc ⇒ một dòng 🤖;
    - chờ người ⇒ một dòng 👤;
    - gói ký ba trục ĐẠT ⇒ 👤;
    - lượt cũ quá hạn hiến chương ⇒ ⚪.
  - Bỏ routine chạy tay `ebm-nckh-qy175`:
    - xoá `sync/scheduled-tasks/ebm-nckh-qy175/`;
    - thêm `TAC_VU_LICH_DA_BO`;
    - bảng `_ROUTINE-AGENT-WIRING.md` ghi «ĐÃ BỎ», thay bằng lượt tuần.

## Kiểm hồi quy
- Kiểm đột biến (mỗi lượt chạy nền xanh trước):
  - governor 20/20;
  - chốt nhịp tuần ↔ lịch nền 8/8;
  - chốt ba trục 11/11;
  - `phan_tich_tac_dong` 10/10;
  - `cham_diem_nghien_cuu` 11/11;
  - `quan_tri_du_lieu` 12/12;
  - giác quan hòm việc 12/12.
- Lượt sống trên worktree (không có sổ cái thật — tệp ledger bị git bỏ qua): vỡ khoá 1 · việc hệ 8 · chờ người 9 · gói ký 2 ·
  chưa đo 0. Vỡ khoá có sẵn từ trước: C1a G1, hội đồng HỎNG.
  - Trên cây chính, tác động khi sửa G2 của C1a lan tới chữ ký G4 (STATISTICIAN) và G10 (PI).

## Bẫy
- Bộ chạy đột biến phải chạy nền trước. Một test luôn đỏ (hiến chương thật lúc agent chưa đồng bộ) làm MỌI đột biến «đỏ» giả.
- Tác động chỉ có nghĩa khi có khâu ĐÃ KHOÁ đứng sau gốc sửa (`goc_tac_dong`). Chạy trên khâu cuối thì cho kết quả vô ích.
- Thứ tự gộp: PR repo gốc (lịch nền + SKILL) nên vào trước hoặc cùng PR repo y khoa.
  - Nếu PR y khoa vào trước, cây chính có repo gốc mà chưa có tác vụ tuần ⇒ `governor_nghien_cuu.py hien-chuong` đỏ đúng
    (nhịp khai mà lịch nền chưa có).
- Sau khi gộp:
  - bác sĩ chạy `python3 tools/quyen_lich_nen.py --ap-dung`;
  - đăng ký tác vụ runtime trên Mac;
  - giác quan sẽ báo ⚪ «chưa có lượt governor nào được lưu» cho tới lượt đầu.

Cần bác sĩ kiểm chứng.
