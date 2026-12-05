# 06/12/2026 — Bản thảo trước–sau thiếu các mục TREND 2004 dù đề cương đạt; ba mục «chưa đo» lặng lẽ qua CI

**Phát hiện:** 06/12/2026, CI `gia-lap (cohort_truoc_sau)` của PR y khoa #534 (K18 cộng chuẩn của biến thể cho bản
thảo) đỏ. Bản thảo G7 thiếu TREND 2, 4, 5, 6, 8, 9, 16, 18, 19; báo cáo tổng hợp nghiệm thu thiếu 4, 6, 8, 9, 16, 18,
19. Cùng đề tài, đề cương nộp đạt đủ các mục này ở K17.

**Nguyên nhân gốc (ba tầng):**
- Bộ sinh G7 (`run_g7_auto.py`) không chép các dữ kiện TREND mà bộ sinh đề cương nộp đã dùng: khung lý thuyết PI,
  điều kiện so sánh và các yếu tố can thiệp G1, câu phân bổ của sổ biến thể, làm mù, bảo đảm chất lượng đo. G7 cũng
  không viết quần thể phân tích (SAP §4), phân tích định trước/thăm dò (đặc tả SAP G6) hay biến cố bất lợi. Báo cáo
  tổng hợp lấy Phương pháp/Kết quả từ bản thảo nên thiếu theo.
- TREND 5 dùng tiêu chí ĐỀ CƯƠNG (dòng liệt kê «Mục tiêu cụ thể» mở bằng động từ) cho bài báo, trong khi bài báo nêu
  mục tiêu bằng câu văn xuôi cuối Giới thiệu.
- Sau khi vá hai tầng trên, trọn vòng XANH nhưng ba mục TREND 1, 20, 22 vẫn «chưa đo». Đây là mục «chỉ áp khi viết bài
  báo»: bảng đề cương không có yếu tố, K18 không có tiêu chí bài báo. `gia_lap_tron_vong._chuan_bao_cao` chỉ đếm mục
  «thiếu», nên mục «chưa đo» cấp từng mục lọt qua chốt `kiem_gia_lap_16` như đạt — trái nguyên tắc «chưa đo được ⇒
  trượt».

**Cách vá (repo y khoa, PR #534):**
- G7 `_khoi_trend_g7` chép đúng nguồn của đề cương nộp. Dữ kiện vắng ⇒ ô [CẦN] cùng dòng nhãn. Tóm tắt có thêm dòng
  «Allocation» chép câu phân bổ của sổ biến thể (TREND 1). Cuối §6 Bàn luận có ba ô diễn giải luôn để trống cho tác
  giả (TREND 20, 22), vì đó là nhận định của nhóm tác giả. Nhãn ô cố ý không có chữ «giả thuyết»: bộ giả lập coi chữ
  đó là trường đã chốt của G0, sẽ điền giả thuyết G0 vào và đếm là «hỏi lại».
- Lời khai tác giả mới `gate_params.G7.adverse_events_actual` (TREND 19) lấy từ sổ biến cố, không suy từ kế hoạch an
  toàn. Khung lý thuyết được PI khai trước G7 (`KHOA_DAC_TA_BAN_THAO`).
- K18 `_GHI_DE`: TREND 5 nhận câu văn xuôi (dùng chung `MUC_TIEU_CU_THE_BT` với STROBE 3), giả thuyết vẫn bắt buộc.
  TREND 1, 20, 22 có tiêu chí theo đúng gạch đầu dòng Bảng 1 bản gốc (Des Jarlais 2004, PMC1448256): mục 20 đủ bốn
  gạch đầu dòng, trong đó chữ «triển khai» trơn không tính là bàn việc triển khai can thiệp; mục 22 đòi cả chứng cứ
  hiện có lẫn lý thuyết hiện hành.
- Kịch bản trước–sau khai biến cố bất lợi và «tác giả» viết ba ô diễn giải.

**Kiểm hồi quy:** `tests/test_trend_ban_thao_20261206.py` (repo y khoa) + 14 mục `K18TR-*` trong
`config/dot_bien_dinh_ky.json`. Trọn vòng `kiem_gia_lap_16 --kich-ban cohort_truoc_sau` mã 0, TREND 22/22 mục đạt trên
bản thảo.

**Việc tách riêng (chip):** đo tĩnh 06/12, chín chuẩn còn mục bài báo không có tiêu chí K18 (STARD 1–2, TRIPOD+AI 1–2,
COREQ 30–32, SRQR S1–S2, SQUIRE 2.0 14 mục, CHEERS 1, 2, 25, CARE 1–3c, PRIOR 2, STROBE-MR 16b). Chốt
`kiem_gia_lap_16` cũng chưa trượt khi còn mục «chưa đo» cấp từng mục. Hai việc này làm cùng nhau trong một PR riêng:
lấp tiêu chí trước, rồi mới bật chốt, để không kịch bản nào đỏ vì chưa có thước đo.
