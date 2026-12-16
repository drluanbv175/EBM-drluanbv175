# GÓI QUYẾT ĐỊNH CỦA BÁC SĨ — 02/12/2026

> Theo **NTD-00** (bác sĩ duyệt nguyên văn 01/12/2026): «đủ thông tin + tiêu chí rõ ràng + đánh giá khách quan + xem xét
> tác động — hệ quyết trước». Mỗi việc dưới đây đã được hệ đo, đánh giá và soạn sẵn lệnh ghi. Việc của bác sĩ chỉ là
> chọn một phương án. Mỗi việc có đủ **8 thành phần** (câu hỏi · căn cứ · lựa chọn gồm hoãn/không · khuyến nghị · hệ quả ·
> đảo ngược/chi phí · hạn · lệnh ghi) và mang mã thẩm quyền **TQ** thuộc danh mục đóng.
> Kịch bản lệnh ghi nằm ở `audit/goi-quyet-dinh-20261202/`. Mặc định chúng CHẠY KHÔ, chỉ thêm `--ap-dung` sau lời duyệt
> của bác sĩ. Đã chạy khô ngày 02/12: khớp đúng số chỗ.
> Cần bác sĩ kiểm chứng.

## Bảng tóm tắt

| # | Việc | TQ | Khuyến nghị của hệ | Hạn |
|---|---|---|---|---|
| A | BTM — thống nhất tên hội đồng đạo đức (17 đơn vị đề cương + 20 trường study_meta) | TQ-01 | Dùng «Hội đồng Y đức Bệnh viện Quân y 175» | trước 14/12/2026 (ngày nộp Hội đồng) |
| B | BTM — khoảng ngày trích `ngay_trich` ≥ T0 + đồng bộ bảng mã G3 §8 | TQ-04 | Duyệt như đề xuất | trước 14/12/2026 |
| C | BTM — SAP sửa nháp 11 (§1 hồ sơ tập; §11 Hình 1 ô E14) | TQ-02 (vai thống kê/PI) | Áp ngay; lập lại hợp đồng SAP khi sổ cái có bản ghi đầu tiên | trước 14/12/2026 |
| D | API chạy lại 4 báo cáo kiểm máy đã cũ (≈ 0,60 USD) | TQ-08 | Duyệt, chạy MỘT lần sau khi áp A–C | sau A–C |
| E | C1a — ký G4 (gói ký «ĐƯỢC TRÌNH») | TQ-02 | Ký khi đã đọc SAP | không có hạn cứng |
| F | C1a — duyệt lại công thức `PhieuHopLe` (đổi 22/11 sau lần duyệt 15/11) | TQ-04 | Duyệt như hiện hành | trước khi chạy G6 |
| G | BTM — duyệt đặc tả máy đọc G6 | TQ-04 | Duyệt SAU C (C đổi băm SAP) | trước khi chạy G6 |
| H | Khoá 3 bộ nguyên tắc KNT-04/05/06 | TQ-11 | Duyệt nguyên văn hiện hành | không có hạn cứng |
| I | 12 loại vấn đề VD-01…12 + 12 nguyên tắc phần mềm PM-01…12 (PR y khoa #465, gốc #553) | TQ-11 + TQ-12 | Duyệt nguyên văn; máy gỡ xung đột rồi gộp | không có hạn cứng |

---

## A. BTM — tên hội đồng đạo đức · TQ-01

1. **Câu hỏi.** Đề cương BTM gọi hội đồng đạo đức bằng tên nào?
2. **Căn cứ (đã đo 02/12).**
   - `study_meta.json → administrative.irb_name` của **chính BTM** là «Hội đồng Y đức Bệnh viện Quân y 175».
   - C1a có cùng `irb_name`, và đề cương C1a dùng đúng tên này 20 lần.
   - Đề cương BTM lại viết «Hội đồng Đạo đức» (11 lần), «Hội đồng Đạo đức BVQY175» (3 lần), «Hội đồng Khoa học, Đạo đức» (2 lần). Hai tên cho cùng một hội đồng: sổ đọc K21 ghi `can_sua` 17 đơn vị.
   - Các câu này sinh từ trường PI: `gate_params.G0/G1/G2`, `ho_so_don_vi`, `pilot` (20 trường, 22 chỗ). Máy không tự sửa.
3. **Lựa chọn.**
   - (a) «Hội đồng Y đức Bệnh viện Quân y 175» — lần đầu ghi đủ, sau đó «Hội đồng Y đức».
   - (b) Giữ «Hội đồng Đạo đức» và sửa `irb_name` cho khớp.
   - (c) Tên khác (bác sĩ ghi nguyên văn tên chính thức).
   - Hoãn.
   - Không.
4. **Khuyến nghị: (a).** Lý do: khớp trường hành chính PI đã điền cho cả hai đề tài và khớp đề cương C1a cùng đơn vị.
5. **Hệ quả.**
   - (a)/(b)/(c): đề cương BTM nhất quán; sổ đọc còn 1 đơn vị chờ (B15).
   - Hoãn: hồ sơ nộp Hội đồng còn hai tên. Ô TN-QC-09 «Tóm tắt» của ma trận 8 nguyên tắc giữ 🔴.
6. **Đảo ngược / chi phí.** Đảo được bằng quyết định mới (chạy lại kịch bản với bảng thay khác). Không tốn tiền.
7. **Hạn.** Trước 14/12/2026 — ngày nộp Hội đồng Khoa học và Hội đồng Đạo đức theo mục 2.6.2 đề cương. Còn 12 ngày.
8. **Lệnh ghi** (máy chạy theo lời bác sĩ, sau khi PR dữ liệu BTM K21 đã gộp):
   - `python3 audit/goi-quyet-dinh-20261202/b6_ten_hoi_dong_btm.py medical-ebm-automation --ap-dung`
   - Sau đó máy làm tiếp: sinh lại `.docx`, đọc lại K21 17 đơn vị đổi, chạy `nhat_quan_xuyen_cong.py` và ma trận 8 nguyên tắc.

**Bốn trụ.**
- Thông tin: đủ (đếm trên đề cương, study_meta và C1a).
- Tiêu chí: một hội đồng chỉ một tên, khớp trường hành chính.
- Đánh giá: khách quan (đếm máy, không suy diễn).
- Tác động: chỉ đổi câu chữ, không đổi thiết kế, biến hay cỡ mẫu.

## B. BTM — khoảng ngày trích ≥ T0 và đồng bộ G3 §8 · TQ-04

1. **Câu hỏi.** Duyệt sửa bảng biến G3 (người soạn, chủ nhiệm đã duyệt 28/10) ở hai điểm sau không?
2. **Căn cứ.**
   - (1) `ngay_trich` có cận dưới **01/11/2026**: ở từ điển REDCap `_bo-bien-rieng.csv`, ở G3 dòng 34 và ở Phụ lục D đề cương.
     - Đề cương 2.6.2 quy định không truy cập dữ liệu trước T0.
     - Hồ sơ nộp Hội đồng ngày 14/12/2026, nên T0 ≥ 14/12/2026.
     - Hệ quả: phép kiểm khoảng hiện tại không bắt được ngày trích trước T0 (vi phạm đạo đức lọt qua kiểm tra dữ liệu).
   - (2) G3 §8 là nguồn của Phụ lục E đề cương. Đề cương đã sửa ở K21 (B17 tên nhóm mã I13, R80 theo ICD-10 WHO; B18 thêm dòng ATC A10BD cho viên phối hợp thuốc hạ glucose uống). G3 §8 còn bản cũ, nên hai tài liệu lệch nhau.
3. **Lựa chọn.**
   - (a) Duyệt: cận dưới **14/12/2026** + ghi chú «không sớm hơn T0», và đồng bộ G3 §8 như đề cương.
   - (b) Cận dưới = ngày trích thử dự kiến 16/02/2027. Chặt hơn, nhưng sai nếu T0 đến sớm hơn kế hoạch.
   - (c) Giữ 01/11/2026, chỉ thêm luật làm sạch G5 «ngay_trich ≥ T0».
   - Hoãn.
   - Không.
4. **Khuyến nghị: (a).** 14/12/2026 là mốc sớm nhất T0 có thể có (khách quan). Ngày T0 thật vẫn được đối chiếu ở bước làm sạch G5.
5. **Hệ quả.**
   - (a): phép kiểm chặn được mọi ngày trích trước mốc nộp. G3, đề cương và REDCap khớp nhau.
   - Hoãn: giữ lỗ hổng kiểm tra và giữ lệch G3 ↔ Phụ lục E.
6. **Đảo ngược / chi phí.** Đảo được. Không tốn tiền.
7. **Hạn.** Trước 14/12/2026.
8. **Lệnh ghi:**
   - `python3 audit/goi-quyet-dinh-20261202/b15_g3_dong_bo_btm.py medical-ebm-automation --ap-dung` (7 chỗ, mỗi chỗ khớp đúng 1 lần).
   - Sau đó máy làm tiếp: thêm luật G5, sinh lại `.docx/.xlsx`, đọc lại K21 đơn vị Phụ lục D, chạy `doi_chieu_bien_de_cuong.py`.

**Bốn trụ.**
- Thông tin: đủ.
- Tiêu chí: phép kiểm phải chặn vi phạm quy tắc truy cập; G3 phải khớp đề cương.
- Đánh giá: khách quan (mốc ngày từ đề cương).
- Tác động: không đổi biến, kết cục hay cỡ mẫu.

## C. BTM — SAP sửa nháp 11 · TQ-02 (vai thống kê viên/PI)

1. **Câu hỏi.** Áp sửa nháp 11 cho SAP BTM (bản nháp, chưa ký) ngay bây giờ không?
2. **Căn cứ.**
   - SAP §1 viết «Không tính 10 hồ sơ tập trích». Nhưng SOP-TR-01 và đề cương 2.6.1 cho phép tối đa 20 hồ sơ tập khi trích thử vòng hai. Câu tương ứng của đề cương đã sửa ở commit `4fb583ce`.
   - SAP §11 Hình 1 xếp «khung mẫu → chỉ E14». Điều này ngược với chính §1 của SAP («người chỉ có E14 không vào khung mẫu») và với Hình 3.1 đề cương (ô E14 đứng bên cạnh, trước khung mẫu E11).
   - Máy đã thử áp: `hop_dong_sap.py ghi` **từ chối** lập lại hợp đồng SAP vì BTM chưa có sổ cái phê duyệt. Đây là fail-closed đúng thiết kế: máy không suy đoán SAP đã ký hay chưa. Máy đã hoàn tác.
   - **Phát hiện kèm theo:** hợp đồng SAP hiện có (lập 23/11) mang nhãn nguồn `suy_tu_ban_ky` (suy từ bản đã ký), trong khi BTM chưa ký cổng nào. Nhãn này không có sổ cái chứng minh. Luật 01/12 nay đòi sổ cái cho nhãn này, nhưng `hop_dong_sap kiem` chưa soi lại các hợp đồng lập trước ngày đó.
3. **Lựa chọn.**
   - (a) Áp ngay sửa nháp 11. Hợp đồng SAP báo «lệch» cho tới khi sổ cái có bản ghi đầu tiên (ký G2), sau đó máy lập lại hợp đồng trước khi ký G4.
   - (b) Để sửa nháp 11 vào lúc ký G4.
   - Hoãn.
   - Không.
4. **Khuyến nghị: (a).** Lý do: SAP và đề cương nộp cùng hồ sơ nên phải khớp nhau. Hợp đồng hiện có đã mang nhãn nguồn không chứng minh được, nên để «lệch» là trạng thái trung thực hơn.
5. **Hệ quả.**
   - (a): `chay_sap_g6.py kiem` báo ✗ hợp đồng SAP cho tới bước lập lại. G6 chưa chạy được trước G5 nên không chặn việc thật nào. Đặc tả G6 phải duyệt sau C (băm SAP đổi).
   - (b): SAP lệch đề cương hai câu khi nộp Hội đồng.
6. **Đảo ngược / chi phí.** Đảo được (`git revert`). Không tốn tiền.
7. **Hạn.** Trước 14/12/2026.
8. **Lệnh ghi:**
   - `python3 audit/goi-quyet-dinh-20261202/sap_btm_sua_nhap_11.py medical-ebm-automation --ap-dung`
   - Sau đó máy làm tiếp: `xuat_docx_chuan.py --file <SAP>`, cập nhật `sha256_sap` trong `G6_DAC_TA_SAP.json`, chạy `g4_quality_gate.py`.
   - Khi sổ cái BTM có bản ghi đầu tiên: `hop_dong_sap.py ghi --study btm-dtd2-ngoai-tru-BVQY175`.

## D. API chạy lại báo cáo kiểm máy đã cũ · TQ-08

1. **Câu hỏi.** Duyệt chi khoảng 0,60 USD để gọi Claude API chạy lại 4 báo cáo không?
   - BTM: kiểm nội dung trích dẫn A12 + phản biện máy đề cương.
   - C1a: kiểm nội dung trích dẫn A12 + phản biện máy đề cương.
2. **Căn cứ.**
   - `python3 tools/api_khi_can.py` chạy khô ngày 02/12: «4 việc cần · ước ~0.60 USD». Lý do của cả 4: đề cương đã đổi sau lượt kiểm (mã băm khác).
   - Hòm việc còn ghi 2 báo cáo G0-T3/T4 cũ, khoảng 0,15 USD mỗi báo cáo.
3. **Lựa chọn.**
   - (a) Duyệt 4 việc (≈ 0,60 USD).
   - (b) Duyệt cả 6 việc (≤ ≈ 0,90 USD).
   - Hoãn.
   - Không.
4. **Khuyến nghị: (b), nhưng chạy MỘT lần sau khi áp A–C.** Chạy trước A–C thì đề cương BTM lại đổi và báo cáo lại cũ ngay.
5. **Hệ quả.**
   - Duyệt: báo cáo phản biện máy và kiểm trích dẫn khớp bản nộp.
   - Hoãn: báo cáo cũ giữ «chưa đo», không đọc là đạt.
6. **Đảo ngược / chi phí.** Tiền đã chi không hoàn lại được.
7. **Hạn.** Sau A–C, trước 14/12/2026.
8. **Lệnh ghi:** `python3 tools/api_khi_can.py --chay --chi de_cuong --duyet "<nguyên văn lời duyệt của bác sĩ>"`

## E. C1a — ký G4 · TQ-02

1. **Câu hỏi.** Thống kê viên/PI ký G4 của C1a không?
2. **Căn cứ.**
   - `nguyen_tac_cong.py trinh-ky --study hai-long-benh-nhan-C1a-BVQY175 --cong G4` báo «✅ ĐƯỢC TRÌNH — phần của hệ đã hoàn thiện».
   - NTC-G4-2…5 đều 🟢. NTC-G4-1 chờ người: G4-HUMAN-01 (ký) và G4-HUMAN-08 (ghi dấu vân tay PHẦN 3 hiện tại `f3aca650de9773ea` cùng `reviewed_at`).
3. **Lựa chọn.**
   - Ký theo gói ký.
   - Trả về sửa (ghi lý do).
   - Hoãn.
   - Không.
4. **Khuyến nghị:** ký sau khi đọc SAP. Phần của hệ đã đạt.
5. **Hệ quả.**
   - Ký: SAP khoá, chặn HARKing trước khi có dữ liệu.
   - Chưa ký: G5 và G6 của C1a tiếp tục bị chặn (G5-AUTO-05).
6. **Đảo ngược / chi phí.** Chữ ký vào sổ niêm phong; muốn đổi phải ký bản mới. Không tốn tiền.
7. **Hạn.** Không có hạn cứng. Là tiền đề của G5.
8. **Lệnh ghi.** Người có vai tự chạy `approve_gate.py --gate G4 …` và ghi `gate_params.G4.dau_van_tay_chot`. Máy không ký thay.

## F. C1a — duyệt lại công thức `PhieuHopLe` · TQ-04

1. **Câu hỏi.** Duyệt lại công thức biến phái sinh «Phiếu hợp lệ» đã đổi ngày 22/11 không?
2. **Căn cứ.**
   - Lần duyệt cũ: `THONG_KE_VIEN:TKV-C1A-01:2026-11-15:04199f7fda85`.
   - Ngày 22/11 (PR #417, vòng kín QC-HDKH-4.0), tiêu chí loại (3) đổi:
     - Trước: «bỏ trống toàn bộ một lĩnh vực A–F».
     - Sau: «bỏ trống toàn bộ một lĩnh vực **nhiều câu A–E** (bỏ trống F1 — lĩnh vực một câu — không là lý do loại nhưng vẫn tính vào ngưỡng 2)».
   - Dấu mới `1034d6d3d6f3`. `bien_phai_sinh.py kiem` báo HET_HIEU_LUC (11 biến còn lại vẫn DA_DUYET).
   - Lý do đổi: lĩnh vực F chỉ có 1 câu, nên «bỏ trống toàn bộ F» trùng với «bỏ trống 1 câu». Loại phiếu vì đúng 1 câu là quá tay so với ngưỡng 7/30.
3. **Lựa chọn.**
   - Duyệt như hiện hành.
   - Trở lại bản 15/11.
   - Hoãn.
   - Không.
4. **Khuyến nghị:** duyệt như hiện hành (nhất quán với ngưỡng 7/30).
5. **Hệ quả.**
   - Duyệt: G6 tính quần thể phân tích đúng công thức đã duyệt.
   - Hoãn: G6 C1a không chạy được biến này.
6. **Đảo ngược / chi phí.** Đảo được. Không tốn tiền.
7. **Hạn.** Trước khi chạy G6.
8. **Lệnh ghi** (thống kê viên/PI tự chạy): `cd medical-ebm-automation && ~/.ebm-venv/bin/python tools/bien_phai_sinh.py duyet --study hai-long-benh-nhan-C1a-BVQY175 --vai THONG_KE_VIEN --tham-chieu TKV-C1A-01 --bien PhieuHopLe --ap-dung`

## G. BTM — duyệt đặc tả máy đọc G6 · TQ-04

1. **Câu hỏi.** Duyệt đặc tả `G6_DAC_TA_SAP.json` của BTM không?
2. **Căn cứ.** `chay_sap_g6.py kiem` báo «đặc tả CHUA_DUYET», dấu hiện tại `0936a69d4f89`. Đặc tả liệt kê đủ phân tích chính, phụ và ĐN1–ĐN11.
3. **Lựa chọn.**
   - Duyệt.
   - Duyệt kèm sửa.
   - Hoãn.
   - Không.
4. **Khuyến nghị:** duyệt SAU khi áp C. Áp C làm băm SAP đổi, và dấu đặc tả đổi theo.
5. **Hệ quả.**
   - Duyệt: G6 chạy trọn theo SAP khi có dữ liệu đã khoá.
   - Hoãn: G6 từ chối chạy.
6. **Đảo ngược / chi phí.** Đảo được. Không tốn tiền.
7. **Hạn.** Trước khi chạy G6.
8. **Lệnh ghi:** `cd medical-ebm-automation && ~/.ebm-venv/bin/python tools/chay_sap_g6.py duyet --study btm-dtd2-ngoai-tru-BVQY175 --vai PI --tham-chieu <mã người duyệt> --ap-dung`

## H. Khoá 3 bộ nguyên tắc KNT-04/05/06 · TQ-11

1. **Câu hỏi.** Duyệt và KHOÁ ba bộ nguyên tắc ở nguyên văn hiện hành không?
   - KNT-04: 13 luật vận hành, CLAUDE.md §0.
   - KNT-05: khối guardrail bắt buộc của mọi agent.
   - KNT-06: rubric R1–R7 (+R8) / Q1–Q7.
2. **Căn cứ.**
   - `python3 tools/khoa_nguyen_tac.py` báo: 🔒 3 bộ đã khoá (KNT-01/02/03); ⚪ 3 bộ chưa duyệt.
   - ⚪ không phải đã khoá: agent/phiên khác vẫn sửa được ba bộ này mà không có chốt đỏ.
3. **Lựa chọn.**
   - Duyệt nguyên văn cả ba.
   - Duyệt từng bộ.
   - Duyệt kèm sửa.
   - Hoãn.
   - Không.
4. **Khuyến nghị:** duyệt nguyên văn cả ba. Đây là đúng yêu cầu «khoá chốt nguyên tắc, chỉ tôi được sửa».
5. **Hệ quả.**
   - Duyệt: ghim băm; mọi sửa sau đó làm pre-commit/CI đỏ cho tới khi bác sĩ duyệt lại.
   - Hoãn: ba bộ vẫn sửa được mà không cần bác sĩ.
6. **Đảo ngược / chi phí.** Đảo được bằng lời duyệt mới. Không tốn tiền.
7. **Hạn.** Không có hạn cứng.
8. **Lệnh ghi:** `python3 tools/khoa_nguyen_tac.py ghi-duyet --bo KNT-0X --loi "<nguyên văn bác sĩ>" --ap-dung` (X = 4, 5, 6).

## I. 12 loại vấn đề + 12 nguyên tắc phần mềm thống kê · TQ-11 + TQ-12

1. **Câu hỏi.** Duyệt dự thảo VD-01…12 và PM-01…12 rồi cho gộp PR y khoa #465 và PR gốc #553 không?
   - VD-01…12: sai thiết kế, sai cỡ mẫu, thiên lệch, xung đột lợi ích, dữ liệu bất thường, kết quả không phù hợp…
   - PM-01…12: R/RStudio, SPSS, PLS-SEM.
2. **Căn cứ.**
   - Hai PR đang mở, hiện **xung đột** với nhánh chính (máy gỡ được, không cần bác sĩ).
   - Nội dung là nguyên tắc mới, nên cần lời duyệt trước khi nạp vào mã/agent (TQ-11). Theo NTD, PR mang nguyên tắc cần bác sĩ cho gộp (TQ-12).
   - Về SmartPLS: theo quyết định của bác sĩ 23/11, PLS-SEM chạy bằng R (seminr/cSEM). PM-01…12 viết theo hướng này.
3. **Lựa chọn.**
   - Duyệt nguyên văn và cho gộp.
   - Duyệt kèm sửa.
   - Hoãn.
   - Không.
4. **Khuyến nghị:** duyệt nguyên văn. Máy gỡ xung đột (merge nhánh chính vào, không viết lại lịch sử), CI xanh, rồi gộp.
5. **Hệ quả.**
   - Duyệt: mỗi vấn đề nghiên cứu có trình tự xử lý chuẩn (RCA → sửa → đánh giá lại → khoá).
   - Hoãn: dự thảo nằm ngoài nhánh chính.
6. **Đảo ngược / chi phí.** Đảo được bằng PR hoàn tác. Không tốn tiền.
7. **Hạn.** Không có hạn cứng.
8. **Lệnh ghi.** Bác sĩ nêu số PR trong chat, máy gỡ xung đột rồi gộp.

---

### Thứ tự thi công sau khi bác sĩ quyết

1. Gộp PR dữ liệu BTM K21.
2. Áp A, rồi B, rồi C.
3. Đọc lại K21 các đơn vị đổi; chạy chốt (sổ đọc, ma trận 8 nguyên tắc, nhất quán xuyên cổng).
4. Chạy D (API, một lần).
5. Mời duyệt G (đặc tả G6 BTM).
6. Đưa E và F (C1a) cho người có vai.
7. H và I độc lập với các bước trên.

_Gói do hệ soạn ngày 02/12/2026 từ phép đo sống. Không có nội dung nào là quyết định thay bác sĩ. Cần bác sĩ kiểm chứng._
