# Gói quyết định — hoàn thiện từng cổng độc lập G0–G10 (13/12/2026)

Lời bác sĩ 13/12/2026 (nguyên văn): «Đây là đo về sự hoàn thiện của các cổng độc lập;Nếu cổng nào chưa đạt 100% hãy hoàn thiện cho đạt 100% giúp tôi».

## 0. Đo sống phần máy từng cổng (sau các nhánh 13/12)

Chỉ số «% tự động» của bản đo `DO-TU-DONG-TUNG-CONG-20261213.md` tính bằng AUTO/(AUTO+HUMAN), trong đó 63/228 tiêu chí là chữ ký hoặc quyết định của người: IRB, PI, thống kê viên, phản biện độc lập, tác giả. Máy không được chuyển các tiêu chí này thành AUTO, vì đó là ranh giới thẩm quyền §0.5 và yêu cầu của ICH-GCP E6(R3), ICMJE và COPE. Vì vậy «100%» được đo trên **phần máy của từng cổng**.

| Cổng | Tiêu chí | Có test | Có đột biến nhắm | Bộ chạy | Năm trục có phép đo RIÊNG của cổng | Gói ký |
|---|---|---|---|---|---|---|
| G0 | 19 | 19 | 19 | run_g0_auto | 5/5 | có |
| G1 | 25 | 25 | 25 | run_g1_auto | 5/5 | có |
| G2 | 18 | 18 | 18 | run_g2_auto | 5/5 (khoa học: G2-AUTO-08, 06b) | có |
| G3 | 27 | 27 | 27 | run_g3_auto | 5/5 | có + rủi ro JBI/ROBINS-E |
| G4 | 25 | 25 | 25 | run_g4_auto | 5/5 (chất lượng: G4-AUTO-13, 03) | có + đo SAP↔G6 |
| G5 | 21 | 21 | 21 | run_g5_auto | 5/5 | có |
| G6 | 19 | 19 | 19 | run_g6_auto | 5/5 | có |
| G7 | 17 | 17 | 17 | run_g7_auto | 5/5 | có |
| G8 | 21 | 21 | 21 | run_g8_auto | 5/5 | có |
| G9 | 20 | 20 | 20 | run_g9_auto | 5/5 | có |
| G10 | 18 | 18 | 18 | run_g10_assemble | 5/5 | có + rút bài sau phát hành |

Lỗ cuối cùng đã lấp hôm nay: G8-HUMAN-02, «Sổ cái có phê duyệt G8 hợp lệ đúng vai phản biện», trước đây chưa test nào nhắc tới. Nay có 5 test và 4 đột biến, bắt được 4/4. G9-HUMAN-07/08 đã có đột biến G9M-A07-01…09 và G9M-A08-01…04; lần đo heuristic trước bỏ sót vì hàm nằm xa dòng tiêu chí.

## 1. TQ-11 — cập nhật chữ `huong_hoan_thien` của `config/nguyen_tac_cong.json` (khoá băm, bác sĩ duyệt 12/12)

**Câu hỏi.** Chữ «hướng hoàn thiện» của khung cổng mô tả các khoảng hở đo ngày 12/12. Phần lớn khoảng hở nay đã được máy làm xong. Bác sĩ có duyệt thay chữ bằng bản dưới đây không?

**Căn cứ.** Mỗi dòng «đã xong» có định danh kiểm được:

| Cổng | Chữ đang khoá | Trạng thái đo 13/12 | Chữ đề xuất |
|---|---|---|---|
| G0 | (1) chạy engine khoảng trống AI, ghi độ lệch AI↔agent · (2) COMET cho mọi đề tài | (1) máy đã có `engine_khoang_trong.py ai`: ghi độ lệch, lệch ≥ 2 bậc thì chuyển PI. Chỉ còn lượt gọi API (mục 2) · (2) ĐÃ CÓ G0-HUMAN-09 | «Chạy `engine_khoang_trong.py ai --goi-api` mỗi khi tập tìm G0 có y văn mới; máy ghi độ lệch tính mới AI ↔ agent, lệch ≥ 2 bậc thì PI xem (tư vấn, không mở/chặn cổng).» |
| G1 | (1) mở rộng biến thể thiết kế · (2) chốt máy trục đạo đức | (1) 17/17 biến thể · (2) ĐÃ CÓ G1-AUTO-00, 02b | «Thêm biến thể thiết kế mới khi đề tài cần; mỗi biến thể mới phải có bộ chấm, test và đột biến như 17 biến thể hiện có.» |
| G2 | (1) quy định nội bộ bệnh viện [CẦN XÁC NHẬN TẠI ĐƠN VỊ] · (2) chốt trục khoa học + tái lập | (1) cần văn bản của đơn vị · (2) ĐÃ CÓ G2-AUTO-08/06b (khoa học), G2-AUTO-04/11 (tái lập) | «Bổ sung quy định nội bộ của bệnh viện và Hội đồng đạo đức cơ sở vào sổ quy chuẩn khi đơn vị cung cấp văn bản [CẦN XÁC NHẬN TẠI ĐƠN VỊ].» |
| G3 | nối điểm chọn mẫu + dự báo thiên lệch vào gói ký | ĐÃ LÀM: `dung_goi_ky.rui_ro_truoc_khoa_g3` (JBI PMID 25197676 · ROBINS-E PMID 38555664) | «Giữ khối rủi ro trước khi khoá trong gói ký G3; cập nhật khi JBI/ROBINS-E ra phiên bản mới.» |
| G4 | (1) chốt trục đạo đức + chất lượng · (2) đo SAP↔G6 lúc khoá | (1) ĐÃ CÓ G4-AUTO-00, HUMAN-06/03 (đạo đức) và G4-AUTO-13/03 (chất lượng) · (2) ĐÃ LÀM: `dung_goi_ky.g6_chay_duoc_sap`; C1a CHAY_DUOC 22 phân tích, BTM CHAY_DUOC 12 | «Giữ phép đo SAP ↔ bộ máy G6 trong gói ký G4; phương pháp ngoài phạm vi phải lộ ngay lúc khoá SAP.» |
| G5 | (1) NTC-G5-6 [CẦN BÁC SĨ DUYỆT] · (2) REDCap trên đề tài thật | (1) ĐÃ QUYẾT 12/12 («Duyệt cả ba»: G5 chọn 7, NTC-G5-6 ngoài nhóm vận hành, vẫn hiệu lực). Nhãn [CẦN BÁC SĨ DUYỆT] đã lạc hậu · (2) cần dữ liệu thật, chưa tới khâu G5 | «NTC-G5-6 (đo sai số nhập liệu) giữ hiệu lực đầy đủ ngoài 7 nguyên tắc vận hành (bác sĩ duyệt 12/12/2026). Chạy REDCap Connector và eCRF Builder trên đề tài thật đầu tiên có dữ liệu.» |
| G6 | (1) 18 phương pháp ngoài phạm vi · (2) chốt trục đạo đức | (1) có chủ ý; nay lộ ngay ở G4 · (2) ĐÃ CÓ G6-AUTO-06, 08 | «18 phương pháp ngoài phạm vi máy tiếp tục khai minh bạch và chỉ đường R; thêm dần khi đề tài cần.» |
| G7 | chốt trục đạo đức (khai AI, COI) | ĐÃ CÓ G7-HUMAN-02, AUTO-00 | «Cập nhật chốt khai AI/COI khi ICMJE hoặc tạp chí đích đổi yêu cầu.» |
| G8 | chốt trục đạo đức + tái lập | ĐÃ CÓ G8-HUMAN-05, AUTO-06/07 (đạo đức) và G8-AUTO-08/05 (tái lập); G8-HUMAN-02 có test + đột biến 13/12 | «Giữ đối chiếu băm A9 ↔ bản nhận xét phản biện thật; cập nhật khi COPE đổi hướng dẫn phản biện.» |
| G9 | chốt trục tái lập | ĐÃ CÓ G9-HUMAN-05, AUTO-07 | «Cập nhật chốt gói dữ liệu và mã khi tạp chí đích đổi chính sách chia sẻ dữ liệu.» |
| G10 | đo rút bài trước và sau phát hành | ĐÃ LÀM: `rut_bai_sau_phat_hanh.py` + Research Governor (QUA_HAN thì máy chạy lại; CO_BAI_RUT thì chuyển PI) | «Giữ biên nhận rút bài A12 trong hạn 30 ngày sau khi G10 khoá; bài bị rút thì PI quyết đính chính.» |

**Lựa chọn.**
- (a) Duyệt nguyên bản đề xuất.
- (b) Duyệt có sửa (bác sĩ ghi chữ sửa).
- (c) Hoãn, giữ chữ 12/12. Chữ khi đó vẫn ghi «chưa» cho việc đã xong; bản đo tự động sau còn báo khoảng hở giả.
- (d) Không đổi.

**Khuyến nghị.** (a). Chữ mới chỉ phản ánh việc đã đo được. Không nới chuẩn nào và không đổi nguyên tắc tối cao hay nguyên tắc vận hành.

**Hệ quả.** Bản đo hoàn thiện từng cổng hết báo «không có máy kiểm» ở các ô đã có phép đo. `khoa_nguyen_tac.py` ghi băm mới.

**Đảo ngược / chi phí.** Đảo được qua phiên bản khoá mới (P-13). Chi phí 0 USD.

**Hạn.** Không gấp; nên duyệt trước lượt đo hoàn thiện tiếp theo.

**Lệnh ghi (chỉ chạy sau lời bác sĩ):** sửa `khung_cong.Gx.huong_hoan_thien` theo bảng → `python3 tools/khoa_nguyen_tac.py ghi-duyet` kèm nguyên văn lời bác sĩ → `python3 tools/khoa_nguyen_tac.py` phải xanh.

## 2. TQ-08 — một lượt engine khoảng trống AI cho hai đề tài thật (Claude API)

**Câu hỏi.** Có chi khoảng 0,36 USD để AI tự đọc tập tìm G0 và độc lập đề xuất khoảng trống cùng mức tính mới không? Máy sẽ kiểm lại định danh và ghi độ lệch so với agent.

**Căn cứ (chạy khô 13/12):**
- C1a: 57 bài + PICO, ~58.448 token vào, ≈ 0,16 USD. Điểm tính mới tất định 50/100, 5/5 phép kiểm nhất quán.
- BTM: 80 bài, ~81.840 token vào, ≈ 0,20 USD. Điểm tính mới tất định 75/100, 5/5 phép kiểm nhất quán.

**Lựa chọn.**
- (a) Chạy cả hai (≈ 0,36 USD).
- (b) Chỉ chạy một đề tài.
- (c) Hoãn đến khi tập tìm G0 có y văn mới.
- (d) Không chạy.

**Khuyến nghị.** (c). Điểm tất định đã đạt 5/5 và engine chỉ là tư vấn, không mở hay chặn cổng. Nên chạy khi tập tìm thay đổi để đo được độ lệch thật.

**Hệ quả.** Có báo cáo AI ↔ agent; lệch ≥ 2 bậc thì PI xem. Không sửa tệp G0, không ghi `gate_params`.

**Đảo ngược / chi phí.** Báo cáo có thể bỏ. Tiền API đã chi thì không hoàn.

**Hạn.** Không có.

**Lệnh ghi:** `python3 tools/api_khi_can.py --chay --duyet "<lời bác sĩ>"`, hoặc `python3 tools/engine_khoang_trong.py ai --study <mã> --goi-api`.

## 3. Ngoài thẩm quyền máy và ngoài khâu hiện tại (không phải khoảng hở phần máy)

- G2: cần văn bản quy định nội bộ của bệnh viện để nạp vào sổ quy chuẩn [CẦN XÁC NHẬN TẠI ĐƠN VỊ].
- G5: REDCap/eCRF chạy trên dữ liệu thật khi đề tài tới khâu G5.
- 63 tiêu chí HUMAN: là gói ký theo đúng vai (TQ-02). Máy đã dựng sẵn gói ký cho từng cổng.

Cần bác sĩ kiểm chứng.

## 4. Quyết định và thi hành (13/12/2026)

Lời bác sĩ (nguyên văn): «TQ-11 duyệt (a);TQ-08 (a) Chạy cả hai (≈ 0,36 USD).»

- **TQ-11 (a):** commit 1654537a trên nhánh `claude/hoan-thien-cong-theo-ban-do-20261213` (repo y khoa). Thay `khung_cong.G0…G10.huong_hoan_thien` đúng nguyên văn cột «Chữ đề xuất», thêm bản ghi thứ hai vào `duyet_khung`, và đổi `BAM_DA_DUYET` thành `0ba92dd1…`. 1081 test liên quan đều xanh. Thay đổi có hiệu lực ở cây chính khi PR của nhánh được gộp.
- **TQ-08 (a):** đã chạy `engine_khoang_trong.py ai --goi-api` cho cả hai đề tài, chi phí thật 0,244 USD (C1a 0,094 · BTM 0,150).
  - C1a: AI đưa ra 4 khoảng trống, tất cả có căn cứ thuộc tập tìm G0. Tính mới: AI xếp «mo_rong_boi_canh», agent khai «nhan_rong_co_kiem_chung», lệch 1 bậc (gần). AI đề xuất thêm đặc trưng `ket_cuc`, nên 1 mục cần PI xem.
  - BTM: AI đưa ra 6 khoảng trống, tất cả có căn cứ. Tính mới trùng khai của agent («mo_rong_boi_canh»). AI đề xuất thêm đặc trưng `so_sanh`, nên 1 mục cần PI xem.
  - Báo cáo nằm ở `exports/<đề tài>/kiem_may_api/G0_AI_KHOANG_TRONG_<đề tài>.md`. Báo cáo chỉ có vai tư vấn: không sửa G0, không mở hay chặn cổng.
