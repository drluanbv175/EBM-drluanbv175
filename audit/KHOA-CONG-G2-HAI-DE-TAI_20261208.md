# Hoàn thiện và khoá cổng G2 (Đạo đức & đăng ký) — hai đề tài thật (08/12/2026)

> Lệnh của bác sĩ (nguyên văn, 08/12/2026): «Hãy hoàn thiện cổng G2 sau đó khóa lại cho tôi, hãy thực hiện một cách
> trung thực và chuẩn quốc tế giúp dựa trên cơ sở cổng G2 đã được xây dựng nhưng chưa thể khoá được và đã hoàn thiện rất
> nhiều vòng» kèm 10 câu hỏi.
> Khoá có hai mức. **Mức đề tài:** sổ `exports/<mã>/qms/SO_KHOA.json`, ghi bằng `tools/so_khoa.py chup --ghi`.
> **Mức hệ:** sổ đột biến phủ các dòng quyết định của bộ chấm và bộ sinh G2, cộng chuẩn, nguyên tắc và dạy agent.
> Mọi số đo đề tài dưới đây đo sống ngày 08/12/2026 (18:00–19:20) trên cây chính, HEAD c00d33c9, không lạc hậu so với
> origin. Khoá hệ đo chính thức trên nhánh `claude/dot-bien-g2-20261208` (e62260c2, gốc 7bd076f3 — tệp bộ chấm/bộ
> sinh G2 không đổi so với c00d33c9).
> - M1, bộ chấm và bộ sinh: `kiem_dot_bien_dinh_ky.py` ⇒ 124/124 đột biến bị bắt, mã thoát 0.
> - M1b, bảy mô-đun phụ thuộc, đo trên HEAD 071a6ebe lúc 20:02–20:15: 101/101 bị bắt, mã thoát 0.
> - Tổng 225/225, PR drluanbv175/medical-ebm-automation#572.
>
> Lệnh tiếp theo của bác sĩ (nguyên văn): «Hoàn thiện khoá cổng về mặt hệ thống,không liên quan tới BTM» và «Với cổng
> G2 đạt các tiêu chuẩn tốt nhất,đạt tiêu chuẩn quốc tế hãy khoá cổng giúp tôi». Hai lệnh này được hiểu là khoá hệ:
> hoàn thiện khoá hệ rồi gộp #572 khi CI xanh.
> Cần bác sĩ kiểm chứng.

## Tóm tắt

| Đề tài | Chấm sống G2 | Chuẩn khoá 4 trục | Còn gì để khoá |
|---|---|---|---|
| BTM (`btm-dtd2-ngoai-tru-BVQY175`) | DRAFT_NEEDS_HUMAN_COMPLETION · máy 15/16 · người 0/2 | ba trục G2 **ĐỦ** (DUOC_TRINH); chuẩn khoá chỉ còn 🔴 ở 3 tiêu chí người (AUTO-05 [PI], HUMAN-01/02 [IRB]); ma trận 8NT · nhất quán · trích dẫn 🟢 | Gói ký G2-BTM (dưới) — một dòng PI khai về đăng ký trong nước, rồi nộp Hội đồng Đạo đức thật, rồi Hội đồng ký |
| C1a (`hai-long-benh-nhan-C1a-BVQY175`) | DRAFT_NEEDS_HUMAN_COMPLETION · máy 15/16 · người 0/2 | không xét — khâu trước chưa khoá | G0 v2 chờ PI xác nhận (G0-HUMAN-07) → G1 sinh lại và khoá → G2 chấm lại. Theo nguyên tắc «sửa đúng khâu rồi khoá», chưa đụng G2 |

**Hôm nay hệ đã làm xong phần của máy cho BTM.** CAPA-20261203-01 đã ĐÓNG, nên trục chất lượng (QMS) của G2 không còn
chặn. Trước đó CAPA này là lý do duy nhất khiến ba trục của G2 «CHƯA được trình».

---

## 1. Mục tiêu của cổng G2

Bảo đảm **không người tham gia nào bị đụng tới** khi chưa có:
- quyết định thật của Hội đồng Đạo đức (IRB/IEC);
- đăng ký công khai, nếu thiết kế bắt buộc;
- phiếu đồng thuận hoặc quyết định miễn đồng thuận;
- kế hoạch quản trị dữ liệu cá nhân.

Hồ sơ phải khớp **đúng thiết kế và phiên bản** đề cương đã khoá ở G1 và cỡ mẫu G3.

Sáu nguyên tắc cổng (bác sĩ duyệt, `config/nguyen_tac_cong.json`):
- NTC-G2-1: quyền lợi người tham gia đặt trước lợi ích khoa học;
- NTC-G2-2: không đụng người tham gia khi chưa có phê duyệt thật;
- NTC-G2-3: đăng ký công khai trước người tham gia đầu tiên;
- NTC-G2-4: bảo vệ dữ liệu cá nhân ngay từ khâu thiết kế;
- NTC-G2-5: hồ sơ khớp thiết kế và phiên bản hiện hành;
- NTC-G2-6: bảo vệ bổ sung cho nhóm dễ tổn thương.

Cơ sở chuẩn (`STANDARDS_BASIS` của `tools/g2_quality_gate.py`):
- WMA Declaration of Helsinki 2024;
- ICH E6(R3) và Annex 2;
- WHO Trial Registration Data Set 1.3.1;
- CIOMS 2016;
- Thông tư 43/2024/TT-BYT;
- Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP;
- ICMJE (cập nhật 01/2026).

G2 là cổng cứng, vai ký là IRB. Bộ chấm có 18 tiêu chí: 16 tiêu chí máy và 2 tiêu chí người (HUMAN-01 là quyết định có
số, ngày, hiệu lực, phạm vi, phiên bản; HUMAN-02 là sổ cái đúng vai IRB, khớp băm hồ sơ).

## 2. Đầu ra của cổng (SHA-256, 16 ký tự đầu)

| Tệp | BTM | C1a |
|---|---|---|
| `G2_A3_ETHICS_PACKAGE_….md` — hồ sơ Hội đồng (tài liệu 1–9, ICF/đơn xin miễn ICF, DMP, rủi ro, COI, bản WHO TRDS) | 0219b6f32351e1ad (45 164 byte) | 6c4d2341aaf562df (57 437 byte) |
| `G2_A3_ETHICS_PACKAGE_….docx` — bản nộp Word | 2890d09c6b2cbc3d | 6962008d7c21b9c3 |
| `G2_REGISTRATION_DRAFT_….json` — WHO TRDS 1.3.1, 24 mục | 84d9f69787764bfa | 776351ec65828f1a |
| `G2_checkpoint.json` — hợp đồng cho cổng sau | 922bb5ff06905702 | 90ba04a19ea42a26 |
| Dấu đầu vào G2 (`dau_dau_vao_g2`: thiết kế + 15 quyết định G1 + cỡ mẫu G3) | c1608c3bbbae7aac | 9284fcd15fda3033 |

Đo sống từng tiêu chí của BTM (08/12/2026, `g2_quality_gate.evaluate_study`, không ghi):

| Tiêu chí | Kết quả | Bằng chứng máy in ra |
|---|---|---|
| AUTO-01 liêm chính nội dung | PASS | R1/R2/R3/R7 sạch trên nội dung hiện hành |
| AUTO-02 G1 đã chốt (chấm sống) | PASS | G1 chấm sống = PASS_G1_CONFIRMED (G1 v2 sau CAPA) |
| AUTO-02b ICH E6(R3) Annex 2 | PASS | không áp dụng (cắt ngang) |
| AUTO-03 / 03b cấu trúc hồ sơ, ICF | PASS | đủ tài liệu 1–8, DMP, rủi ro, COI; đơn xin miễn ICF ở TÀI LIỆU 9 |
| AUTO-04 WHO TRDS 1.3.1 | PASS | 24/24 mục đúng số và nhãn |
| **AUTO-05 ô trống trước nộp** | **REVIEW** | còn 1 dòng: kết quả tra «đăng ký trong nước» (ô `[CẦN BÁC SĨ TỰ TRA]`); 3 ô sau phê duyệt (số IRB, ngày phê duyệt, chân bản nháp đăng ký) là thông tin |
| AUTO-06 / 06b thiết kế | PASS | `cross_sectional`, hồ sơ G2 và G1 cùng thiết kế |
| AUTO-07 kế hoạch an toàn | PASS | không phải RCT, PI không khai cần kế hoạch riêng |
| AUTO-08 / 08b mục khoa học, mục tự điền | PASS | mục 13/14/19/20 có nội dung; mục 9/12 do PI khai |
| AUTO-09 nguồn mã Hội đồng | PASS | chưa có attestation |
| AUTO-10 phiên bản đề cương/ICF | PASS | `protocol_version=1.0` — máy nhắc PI xác nhận đây là số phiên bản thật sẽ trình |
| AUTO-11 nghĩa vụ đăng ký | PASS | hồi cứu dữ liệu thứ cấp, không thuộc diện bắt buộc đăng ký |
| AUTO-12 nhóm dễ tổn thương | PASS | quần thể G1 không chứa nhóm dễ tổn thương theo bộ sàng lọc CIOMS 15–19 |
| HUMAN-01 quyết định IRB | REVIEW | chưa có phụ lục quyết định IRB có cấu trúc |
| HUMAN-02 sổ cái vai IRB | REVIEW | sổ cái chưa có chữ ký G2 |

## 3. Đầu ra có đáp ứng mục tiêu nghiên cứu không?

**BTM — đáp ứng phần hồ sơ, chưa đáp ứng phần quyết định.** Hồ sơ đúng thiết kế đã khoá: cắt ngang, hồi cứu dữ liệu thứ
cấp, xin miễn phiếu đồng ý kèm lập luận ở TÀI LIỆU 9. Dấu đầu vào G2 khớp G1 v2 và G3 v1; đổi sổ rủi ro G1 (v1→v2) không
làm hồ sơ G2 cũ đi vì dấu đầu vào không gồm sổ rủi ro. Mục tiêu của G2 là «không đụng người tham gia khi chưa có phê duyệt
thật». Mục tiêu đó chỉ đạt khi có quyết định thật của Hội đồng Đạo đức. Máy không tạo ra được quyết định đó, và không được
phép tạo.

**C1a — chưa xét.** G2 chấm 15/16; tiêu chí còn lại (AUTO-02) chờ G1. G1 lại chờ G0 v2 được PI xác nhận. Hồ sơ không có
ô trống trước nộp, còn 8 ô sau phê duyệt.

## 4. Bằng chứng output đúng

1. **Chấm sống** từng tiêu chí (bảng §2) và chuẩn khoá 4 trục: ma trận 8 nguyên tắc 🟢, nhất quán xuyên cổng 🟢, trích
   dẫn 🟢. Chỉ còn 🔴 ở 3 tiêu chí thuộc người: AUTO-05 [PI], HUMAN-01 [IRB], HUMAN-02 [IRB].
2. **Ba trục Research Governor** (`nguyen_tac_cong.py ba-truc`): khoa học 🟢 · đạo đức & nguyên tắc 🟢 · QMS 🟢 ⇒
   DUOC_TRINH.
3. **Sổ khoá** (`so_khoa.py kiem`): 🟢 nguyên vẹn G0 v1 · G1 v2 · G3 v1.
4. **CAPA-20261203-01 đã ĐÓNG đúng vòng đời** (vết ở `qms/VET_KIEM_TOAN.jsonl`):
   - lý do không mở lại G3 có số đo: G1 v1→v2 chỉ khác `risk_register`; G3 không tiêu thụ sổ rủi ro (grep = 0); G3 chấm
     sống PASS_G3_CONFIRMED 20/20 + 7/7; dấu G3 v1 không đổi;
   - 4 lượt đánh giá hiệu lực đều mã 0;
   - bài học đã ghi.
5. **Khoá hệ M1 (đột biến):**
   - đo 124 dòng quyết định (113 của bộ chấm, 11 của bộ sinh): bộ test cũ bắt 70, bỏ lọt 54;
   - thêm 67 phép thử ở `tests/test_g2_khoa_he_dot_bien_20261208.py`: cả 54 đột biến từng sống sót nay đều bị bắt;
   - 124 mục G2M-* vào sổ `config/dot_bien_dinh_ky.json`; từ nay CI đo định kỳ.
6. **Khoá hệ M1b (đột biến các mô-đun G2 phụ thuộc):**
   - bộ chấm G2 gọi bảy mô-đun quyết định. Mỗi mô-đun có dòng quyết định riêng:

     | Mô-đun | Việc | Đột biến |
     |---|---|---|
     | `annex2_quality_gate` | ICH E6(R3) Annex 2 | 17 |
     | `can_cu_dao_duc` | thẻ căn cứ Helsinki/TT43/CIOMS/NĐ356 | 12 |
     | `xung_dot_loi_ich` | COI, tài trợ, chia sẻ dữ liệu | 19 |
     | `ho_so_g2_da_soan` | rào chống đè, TRDS, ô chờ | 14 |
     | `ho_so_hdd_bvqy175` | lệnh kiểm hồ sơ Hội đồng: ICF xor miễn ICF, CIOMS, dấu nguồn, tệp cũ | 21 |
     | `ho_so_sau_chap_thuan` | ô sau chấp thuận, khoá dữ liệu | 8 |
     | `trial_registry` | tra sổ đăng ký: chưa tra ≠ «0 thử nghiệm» | 10 |

   - tổng 101 dòng. Viết 80 phép thử ngoại tuyến ở `tests/test_g2_khoa_he_phu_thuoc_20261208.py`, chạy khoảng 3 giây.
     Mỗi phép thử gây đúng một lỗi rồi khẳng định đúng thông điệp;
   - 101 mục G2P-* vào sổ đột biến (commit 071a6ebe).
   - **Tổng khoá hệ G2: 225 đột biến.** Không đổi một dòng mã công cụ nào và không nới một khẳng định nào.

## 5. Nguy cơ, sai lệch, thiếu sót chưa xử lý

| # | Điều còn lại | Mức | Ai giải quyết |
|---|---|---|---|
| 1 | BTM chưa có quyết định thật của Hội đồng Đạo đức (HUMAN-01/02) | chặn khoá | Hội đồng Đạo đức BVQY175 — gói ký bước (b)–(c) |
| 2 | BTM: kết quả tra «đăng ký trong nước» chưa khai (AUTO-05) | chặn mốc «sẵn sàng nộp» | PI — gói ký bước (a) |
| 3 | BTM: `protocol_version=1.0` có thể là giá trị khuôn gieo trước 04/10/2026 | cần PI xác nhận | PI — cùng bước (a) |
| 4 | Chữ ký cổng dùng HMAC (đối xứng): không chứng minh được người ký độc lập với chủ nhiệm; Ed25519 chưa bắt buộc | giới hạn đã biết | gói quyết định ED1 (`audit/GOI-QUYET-DINH-ED1-BAT-BUOC-HDKH-MAY_20261208.md`) |
| 5 | Bộ chấm kiểm cấu trúc, phiên bản, dấu đầu vào và tính nhất quán. Nó **không** thẩm định thay Hội đồng tính hợp lý đạo đức của lập luận xin miễn ICF hay cân nhắc nguy cơ–lợi ích | giới hạn phạm vi, ghi trong `scope_statement` của báo cáo | Hội đồng Đạo đức |
| 6 | C1a chờ khâu trước (G0 v2 → G1) | chưa tới lượt G2 | PI xác nhận G0-HUMAN-07 |

Không thấy sai lệch nội dung chưa xử lý: R1/R2/R3/R7 sạch, không PII, không có số phê duyệt tự gán, không tự xưng
«đã duyệt/đã khoá».

## 6. Nếu nghiên cứu tiếp tục với output hiện tại

- Thu thập dữ liệu khi chưa có quyết định của Hội đồng sẽ vi phạm Helsinki 2024 §23 và Thông tư 43/2024/TT-BYT. ICMJE
  cũng không nhận công bố dữ liệu thu trước phê duyệt.
- Hệ **chặn sẵn** (fail-closed):
  - G2 chưa đạt hợp đồng phê duyệt ⇒ `gate_contract.g2_quality_contract_satisfied` trả sai. Bộ chấm G5, công cụ khoá
    dữ liệu phân tích `lock_analysis_dataset.py`, bộ chấm G7/G9/G10 đều đòi điều kiện này. Riêng `run_g5_auto.py` vẫn
    cho soạn CRF trước (CRF thường nộp kèm hồ sơ Hội đồng) và in cảnh báo «KHÔNG được thu thập dữ liệu thật»;
  - `approve_gate.py` từ chối ký khi còn ô sau phê duyệt hoặc dấu đầu vào lệch.
- Nếu đề cương/cỡ mẫu đổi SAU khi Hội đồng duyệt: dấu đầu vào lệch ⇒ HUMAN-01 đỏ, phải có sửa đổi đề cương (amendment)
  được Hội đồng duyệt rồi ký lại. Phép thử G2M-VA-DAU-LECH và G2M-VA-OUT-DIR khoá đúng hành vi này.

## 7. Thay đổi có ảnh hưởng cổng khác không?

- **CAPA đóng:** khâu G1 v2 khoá lại; G3 giữ v1 có căn cứ (không tiêu thụ trường bị sửa). Dấu đầu vào G2 không đổi.
- **Khoá hệ M1 + M1b:** chỉ THÊM hai tệp test và 225 mục sổ đột biến. Không đổi một dòng nào của bộ chấm, bộ sinh hay
  bảy mô-đun phụ thuộc, nên hành vi mọi cổng không đổi.
- **G0 BTM mở phiên bản v2** (phiên [Hoàn thiện hệ thống nghiên cứu y khoa trên Macbook] báo 08/12, theo lệnh bác sĩ khoá
  G0 đạt chuẩn G0-2026.2):
  - PICO, kết cục và FINER không đổi; checkpoint G2 không bị «cũ»;
  - nhưng chuẩn khoá đi theo thứ tự G0→G10, nên gói ký G2-BTM dưới đây chờ G0 v2 khoá lại trước;
  - trong lúc G0 mở, phiên G2 không chạy `run_g2_auto.py` và không chấm lại G2 BTM.
- `G3_QUALITY_REPORT.*` và `G3_checkpoint.json` của BTM được làm mới (khi chấm lại G3 để đóng CAPA). Nội dung chấm vẫn
  PASS_G3_CONFIRMED, chưa commit.
- Sổ `config/dot_bien_dinh_ky.json` dùng chung với các phiên đang khoá hệ G1, G3–G10 cùng ngày. Khi gộp, xung đột (nếu
  có) giải bằng merge, không ghi đè mục của phiên khác.

## 8. Có vi phạm tiêu chuẩn, quy định hoặc nguyên tắc đạo đức nào không?

Không phát hiện.
- Không người tham gia nào được tiếp cận: BTM hồi cứu, chưa thu dữ liệu.
- Máy không ghi số IRB, không ghi quyết định, không ký, không ghi `gate_params` thay PI.
- Đăng ký: BTM không thuộc diện bắt buộc (AUTO-11 khớp quy tắc của `approve_gate`). Ô «đăng ký trong nước» vẫn do PI tự
  tra và khai, máy không suy đoán.
- Sáu nguyên tắc NTC-G2 đều 🟢 trên ma trận.

## 9. Có thể tái lập không?

Có.
- Băm SHA-256 của mọi đầu ra ở §2 và dấu đầu vào `c1608c3bbbae7aac` (BTM).
- Chấm lại G2: `python3 tools/g2_quality_gate.py --study <mã> --no-write`.
- Kiểm sổ khoá: `python3 tools/so_khoa.py kiem --study <mã>`.
- Đo lại khoá hệ: `python3 tools/kiem_dot_bien_dinh_ky.py --chi G2M-…,G2P-…` (124 + 101 mục) và
  `pytest tests/test_g2_khoa_he_dot_bien_20261208.py tests/test_g2_khoa_he_phu_thuoc_20261208.py`.

## 10. Cổng đã sẵn sàng khoá chưa?

- **Mức HỆ: đạt chuẩn khoá; khoá xong khi PR khoá hệ G2 #572 được gộp.**
  - 225 mục đột biến (124 G2M + 101 G2P), 0 sống sót trên bộ test khai báo.
  - Sáu nguyên tắc NTC-G2 phủ đủ và đã khoá (`nguyen_tac_cong.py kiem-phu` ✅, `khoa_nguyen_tac.py` 🔒).
  - Lớp quy chuẩn Q1–Q7 🟢.
  - Hai agent G2 (`dao-duc-dang-ky`, `dieu-phoi-g2`) đạt C1–C6.
  - Hợp đồng chất lượng `G2-2026.1`.
- **Mức ĐỀ TÀI, BTM: CHƯA được khoá — và máy không được khoá.** Khoá G2 lúc này là ghi một phê duyệt chưa tồn tại. Phần
  máy đã xong; gói ký dưới đây là con đường duy nhất tới khoá, theo đúng thứ tự.
- **Mức ĐỀ TÀI, C1a: chưa tới lượt.** Theo «sửa đúng khâu rồi khoá», G2 chỉ được chấm lại sau khi G0 v2 rồi G1 khoá.

---

## GÓI KÝ G2 — BTM (`btm-dtd2-ngoai-tru-BVQY175`), theo thứ tự

| Bước | Người | Việc | Máy làm tiếp |
|---|---|---|---|
| (0) | PI | G0 BTM v2 (CAPA mới, chuẩn G0-2026.2) được PI xác nhận lại và khoá, theo gói của phiên G0 | máy chấm lại G2 để kiểm dấu đầu vào; kỳ vọng vẫn khớp, vì PICO, kết cục và FINER không đổi |
| (a) | PI | Ghi kết quả tra «đăng ký trong nước» vào `exports/btm-dtd2-ngoai-tru-BVQY175/study_meta.json → gate_params.G2.tra_dang_ky_khac`: đã tra ở đâu, ngày nào, kết quả; hoặc «không áp dụng» kèm căn cứ. Xác nhận `protocol_version` là số phiên bản thật sẽ trình | sinh lại G2 (`run_g2_auto.py`, có rào chống đè) và chấm lại. Kỳ vọng: AUTO-05 PASS ⇒ READY_FOR_IRB_SUBMISSION |
| (b) | PI nộp; Hội đồng Đạo đức BVQY175 quyết định | Nộp bản `.docx` hồ sơ. Nhận quyết định gồm số, ngày, hiệu lực, phạm vi, phiên bản đề cương được duyệt, quyết định về miễn ICF | điền 3 ô sau phê duyệt (số IRB, ngày phê duyệt, chân bản nháp đăng ký) **từ văn bản quyết định** |
| (c) | Người có thẩm quyền IRB, tự chạy trên terminal | `python3 tools/trinh_ky_cong.py --study btm-dtd2-ngoai-tru-BVQY175 --gate G2` → `approve_gate.py` ghi attestation + sổ cái (HUMAN-01, HUMAN-02) | — |
| (d) | Máy | `python3 tools/g2_quality_gate.py --study btm-dtd2-ngoai-tru-BVQY175` ⇒ PASS_G2_APPROVED, rồi `python3 tools/so_khoa.py chup --study btm-dtd2-ngoai-tru-BVQY175 --ghi --vai he_thong --ma so_khoa` ⇒ **G2 v1 KHOÁ** | — |

`dung_goi_ky.py` (chạy khô) dừng ở khâu 1 vì G2 còn DRAFT. Đó là đúng nguyên tắc: gói ký chỉ được dựng khi hồ sơ đã sẵn
sàng nộp.

> Cần bác sĩ kiểm chứng. Tài liệu này không phải quyết định của Hội đồng Đạo đức và không thay thế quyết định đó.
