# 02/12/2026 — Đề cương không cam kết kiểm tra chéo dù hệ có làm; đề cương C1a khai phần mềm R trong khi phân tích chính chạy bằng Python

**Sự cố.** Bác sĩ giao: «Research Governor Agent đã được xây dựng với các nguyên tắc và sẽ thay tôi chịu trách nhiều điều
phối cả hệ thống nghiên cứu.Tiếp tục nâng cấp và hoàn thiện các vấn đề còn lại». Agent rà các ô ⚪ còn lại của ma trận
8 nguyên tắc (`medical-ebm-automation/tools/tam_nguyen_tac_de_cuong.py`). Ô **TN-QC-08 «kiểm tra chéo kết quả phân tích»**
ở cả hai đề tài thật đều ⚪ «đề cương chưa nêu».

G6 thực ra luôn có bước kiểm chéo bằng phần mềm thứ hai (`tools/kiem_cheo_g6.py`, dùng R `ordinal::clm` và SPSS PLUM), và
`study_readiness` có theo dõi bước này. Chỉ có văn bản nộp hội đồng là không cam kết, nên ô «kiểm soát chất lượng» của phần
phân tích không chứng minh được.

Khi sửa ô này, agent đọc đặc tả G6 của C1a (`G6_DAC_TA_SAP.json`) và thấy một lệch thứ hai:
- Đề cương 2.6.6 khai «**Phần mềm:** R phiên bản 4.3 trở lên.» SAP §10 khai «R ≥ 4.3».
- Đặc tả G6 chạy mô hình logistic thứ tự chính, thống kê mô tả, độ tin cậy và tương quan bằng Python statsmodels
  (`run_stats_analysis.py`, `OrderedModel`).
- R chỉ chạy các loại trong `phan_tich_sap_bo_sung.LOAI_R` và phân tích nhân tố.

Không phép đo nào nối câu phần mềm của đề cương với động cơ thật của đặc tả, nên lệch này không ai thấy. BTM khai đúng
(«Python 3.14.6…»).

**Nguyên nhân gốc.**
- (1) Khuôn §10 của `run_g4_auto.py` không có dòng kiểm tra chéo. Mọi SAP và đề cương sinh từ khuôn này đều không cam kết
  một việc mà hệ có làm.
- (2) Câu «Phần mềm» được viết khi động cơ G6 chưa chốt. Sau đó động cơ của mô hình chính chuyển sang Python mà không ai
  đối chiếu lại câu này. Câu phần mềm là một mệnh đề phương pháp, nhưng chưa có chốt nào kiểm nó với phần mềm thực chạy.

**Cách vá** (PR y khoa drluanbv175/medical-ebm-automation#483):
- **Sửa tại nguồn, khâu G4 của C1a:**
  - SAP §10 khai đúng phần mềm thực chạy và có dòng kiểm tra chéo; lịch sử phiên bản 1.5 ghi rõ không đổi kết cục, mô hình
    chính, tập biến, cỡ mẫu hay hạt giống.
  - Hợp đồng SAP lập lại bằng `hop_dong_sap.py ghi --goc-so-cai`.
  - Đặc tả G6 neo lại `sha256_sap` và giữ CHUA_DUYET.
- **Sửa tại nguồn, đề cương C1a:** câu phần mềm, đoạn «Kiểm tra chéo kết quả», bảng Phụ lục A, dòng dự toán.
- **Sửa tại nguồn, đề cương BTM:** thêm dòng kiểm tra chéo. SAP BTM không đụng vì khâu sau chưa được làm tiếp.
- **Văn bản và sổ đọc:** Word của cả hai đề tài sinh lại. Sổ đọc K21 ghi đủ các đơn vị đổi; phủ 100% cả hai đề tài.
- **Phòng tái diễn:**
  - Khuôn §10 của `run_g4_auto.py` mang dòng «Kiểm tra chéo». Lớp làm sạch của bộ sinh đề cương giữ dòng này và gỡ đường
    dẫn công cụ.
  - Phép đo mới **TN-TT-08** (ô sap × trung thực) so câu «Phần mềm» với động cơ của đặc tả G6. Nguồn động cơ duy nhất là
    `LOAI_R`. Phép đo không đọc «R²» thành phần mềm R. Câu còn chỗ trống, hoặc thiếu đặc tả, thì không tạo kết quả.

**Phát hiện thêm trên CI — chính khuôn là gốc chung.** Lượt CI đầu của PR có 27 kịch bản giả lập vòng đời
(`gia-lap-16-kich-ban`) đỏ ở TN-TT-08, gần như toàn bộ. Câu phần mềm của đề cương giả lập không nêu Python, trong khi đặc tả
G6 chạy 4–9 phân tích bằng Python. Lý do: §10 của `run_g4_auto.py` ở cả ba nhánh đều để ô mời khai một phần mềm mà G6
không chạy:
- nhánh chung: «[CẦN — R v4.x / Stata v18 / SPSS v29]»;
- nhánh gộp: «[CẦN — R v4.x (metafor/meta) / Stata v18 (meta) / RevMan 5.4]», trong khi G6 gộp bằng Python
  `phan_tich_thiet_ke_dac_thu.py` và metafor chỉ chạy lại để kiểm chéo;
- nhánh định tính: chỉ hỏi phần mềm QDA, dù đặc tả có thể có phần định lượng chạy Python.

Như vậy dòng «kiểm tra chéo» thêm vào khuôn ở bản vá đầu chưa đủ. Bản vá đã sửa thêm:
- Khuôn khai đúng động cơ G6 ở cả ba nhánh. Nhánh chung và nhánh gộp không còn ô trống; nhánh định tính giữ ô cho phần
  mềm mã hoá định tính và in sẵn vế Python cho phần định lượng.
- Đồ gá test theo khuôn cũ được cập nhật theo khuôn mới; các đồ gá này có chốt «khuôn đổi hình dạng thì báo».
- Test mới tham số hoá 6 thiết kế: câu phần mềm đã qua lớp làm sạch phải nêu Python. Riêng nhánh gộp phải cam kết R
  metafor ở vai kiểm tra chéo.
- Thông điệp TN-TT-08 đưa ý chính lên đầu, vì K20 cắt cụt phần trích câu khai.

Phép đo mới đã bắt đúng lỗi gốc ở khuôn ngay lượt chạy đầu. Phép đo không cần nới.

**Phát hiện thứ ba — giả lập cục bộ trước khi đẩy.** Agent chạy lại giả lập ở máy cho ba thiết kế đại diện (gộp, định tính,
cohort) trước khi đẩy bản vá khuôn. Gộp và định tính đạt. Cohort đỏ ở K20 «Tính tái lập», do một cụm từ trong câu phần
mềm mới viết của khuôn: «các phân tích phụ». Bộ dò hợp đồng SAP (`hop_dong_sap.menh_de_phan_tich_phu`) đọc mọi mệnh đề
ngoài §9 chứa cụm đó như một lời hứa phân tích phụ. Lời hứa không có mục đặc tả thì `chay_sap_g6` báo lỗi và chặn G6 lẫn
biểu đồ. Bộ dò làm đúng việc của nó — câu khuôn mới là chỗ sai.
- Câu phần mềm viết lại thành «các mô hình đã khai trong kế hoạch này».
- Test tham số hoá 6 thiết kế thêm chốt: §10 của khuôn không chứa mệnh đề phân tích phụ nào.
- Thêm một đột biến đưa lại cụm cũ vào câu khuôn; đột biến này bị bắt.

Sau bản vá, giả lập cohort cục bộ cho «Đề cương nộp … mã 0», biểu đồ G6 vẽ đủ 10. Bài học: một câu khuôn mới phải qua đủ
các bộ đọc văn bản hạ nguồn (hợp đồng SAP, K20, đặc tả G6), không chỉ qua phép đo mà nó được viết ra để làm xanh.

**Kiểm hồi quy.**
- `medical-ebm-automation/tests/test_kiem_cheo_phan_mem_de_cuong_20261202.py`: 18 test (thêm 6 test khuôn theo thiết kế).
- Đột biến 16/16 bị bắt, phục hồi xanh. Trong đó có đột biến gỡ cả hai chỗ cam kết của C1a (gỡ một chỗ thì chỗ kia vẫn
  đủ, đúng thiết kế), các đột biến đưa lại ô mời khai ở ba nhánh khuôn và đột biến đưa lại cụm «các phân tích phụ».
- Giả lập vòng đời chạy cục bộ: gộp, định tính, cohort đều đạt.
- 1837 test liên quan đạt.
- Trên dữ liệu thật: TN-QC-08 ⚪→🟢 ở cả hai đề tài; TN-TT-08 🟢 ở cả hai. Bản đề cương C1a cũ («chỉ R») cho 🔴, có nêu
  Python.

**Bẫy gặp khi vá.**
- Mã đơn vị của sổ đọc K21 gồm cả vị trí (loại:mục:thứ tự). Chèn một câu vào giữa mục làm dời mã mọi câu phía sau: lần đầu
  có 63 đơn vị «đổi». Muốn giữ sổ đọc gọn thì thay đúng số câu, hoặc thêm câu ở cuối mục.
- Sửa SAP làm hợp đồng SAP cũ. Hậu quả: G4-AUTO-13 REVIEW, nhất quán xuyên cổng đỏ, và trục «biến chùm» đọc «(không có)».
  Phải chạy `hop_dong_sap.py ghi --goc-so-cai <cây chính>`; ở worktree, thiếu cờ này thì lệnh từ chối. Sau đó neo lại đặc tả
  G6, vì `chay_sap_g6.py kiem` báo «SAP đã ĐỔI sau khi soạn đặc tả».
- Hệ quả cho người ký: SAP C1a sang bản 1.5 nên thống kê viên/PI ký G4 trên bản mới; đặc tả G6 C1a đổi dấu. Agent không
  ký thay.

**Bài học.**
- Khuôn văn bản phải cam kết đúng những gì hệ làm thật. Hệ làm một bước kiểm soát chất lượng mà văn bản nộp không nêu thì
  với hội đồng, bước đó coi như không có.
- Mọi mệnh đề phương pháp có đối tượng máy đọc được (phần mềm, mô hình, biến) cần một phép đo nối với đối tượng đó. Đối
  tượng thay đổi về sau thì chính phép đo phải báo, không trông vào trí nhớ.

Cần bác sĩ kiểm chứng.
