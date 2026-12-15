# Hoàn thiện và khoá cổng G4 — Kế hoạch phân tích thống kê (SAP) — 08/12/2026

> Yêu cầu của bác sĩ (nguyên văn): «Hãy hoàn thiện cổng G4 sau đó khóa lại cho tôi, hãy thực hiện một cách trung thực và
> chuẩn quốc tế giúp dựa trên cơ sở cổng G4 đã được xây dựng nhưng chưa thể khoá được và đã hoàn thiện rất nhiều vòng» —
> kèm 10 câu hỏi kiểm định cổng.
>
> Cách hiểu (theo tiền lệ G0 08/12): «khoá» có HAI tầng. **Tầng HỆ** — bộ chấm G4 (`tools/g4_quality_gate.py`) và rào
> liêm chính (`tools/run_g4_auto.py::guardrail`) được khoá bằng sổ đột biến: gỡ hay đảo bất kỳ dòng quyết định nào thì
> test đỏ. **Tầng ĐỀ TÀI** — G4 của từng đề tài thật chỉ khoá khi SAP đạt chuẩn và người có vai ký (`approve_gate.py`);
> máy không ký thay. Mọi số dưới đây đo sống ngày 08/12/2026. Cần bác sĩ kiểm chứng.

## Kết luận một dòng

- **Tầng hệ: ĐO ĐẠT trên nhánh PR, CHƯA vào nhánh chính** (20:28 08/12 — chờ CI GitHub rồi gộp) — 155 mục đột biến `G4M-*` phủ mọi dòng quyết định của bộ chấm G4 và rào liêm chính; 155/155 bị test bắt; thêm chốt chiến lược kiểm soát nhiễu theo chuẩn SAP quan sát (Hiemstra 2019). PR [drluanbv175/medical-ebm-automation#579](https://github.com/drluanbv175/medical-ebm-automation/pull/579) + PR cặp [drluanbv175/EBM-drluanbv175#685](https://github.com/drluanbv175/EBM-drluanbv175/pull/685).
- **Tầng đề tài: CHƯA khoá được hôm nay, cho cả hai đề tài** — vì nguyên tắc tổng «chỉ chuyển sang bước tiếp theo khi bước
  hiện tại đã đạt chuẩn»: C1a đang mở G0 theo CAPA-20261203-01 (G1→G4 phải sinh lại sau khi G0 khoá); BTM đang mở G2 (dữ
  kiện PI/IRB). Ký G4 lúc này là ký một SAP sẽ bị sinh lại. Gói ký G4 đã soạn sẵn (mục D), trình đúng lượt.

---

## A. Mười câu hỏi

### 1. Mục tiêu của cổng này là gì?

Khoá kế hoạch phân tích thống kê (SAP) TRƯỚC khi có dữ liệu, để phân tích sau này không bị dẫn dắt bởi kết quả
(chống HARKing, báo cáo chọn lọc). Cụ thể, G4 phải bảo đảm: (i) mỗi mục tiêu có phân tích định trước, kết cục chính khớp
câu hỏi đã chốt; (ii) số liệu ký (alpha, power, N, effect size, margin) khớp G3 đang PASS; (iii) mô hình đa biến có căn
cứ (EPV/VIF, dữ liệu thiếu, biến cố hiếm và — từ hôm nay — chiến lược kiểm soát nhiễu của thiết kế quan sát); (iv)
nhóm nhỏ/đa so sánh tiền định; (v) tái lập được (phần mềm, seed); (vi) chữ ký của thống kê viên + PI gắn đúng nội dung
hiện tại. Căn cứ: ICH E9 (1998) + E9(R1) 2019; Gamble 2017 (nội dung SAP thử nghiệm, PMID 29260229); Hiemstra 2019 (SAP
quan sát, PMID 31818263); SPIRIT 2025; CONSORT 2025; TOP 2025. Năm nguyên tắc cổng NTC-G4-1…5 (bác sĩ duyệt 30/11).

### 2. Cổng đã tạo ra đầu ra nào?

| Đầu ra | C1a (hài lòng người bệnh) | BTM (bệnh thận mạn ở ĐTĐ2) |
|---|---|---|
| SAP `G4_A5_SAP_FINAL_<mã>.md` (+ .docx) | có — bản hiện tại băm `3ffd6406…` | có |
| Hợp đồng SAP máy đọc `G4_SAP_CONTRACT_<mã>.json` | có, khớp | có, **LỆCH** — SAP đổi sau khi lập hợp đồng |
| Báo cáo chất lượng `G4_QUALITY_REPORT.*` | có (tệp 04/12) | có (tệp 21/11 — CŨ, ghi READY; chấm sống hôm nay là DRAFT) |
| Đặc tả chạy G6 `G6_DAC_TA_SAP.json` | có | có |
| Sổ cái ký G4 | có bản ký CŨ (gắn băm `d854c16f…` ≠ hiện tại) | chưa có |

Tầng hệ, phiên này tạo thêm: tệp test đích `tests/test_g4_khoa_he_dot_bien_20261208.py` (88 test); 155 mục `G4M-*` trong `config/dot_bien_dinh_ky.json`; chốt nhiễu trong G4-AUTO-04 + 2 căn cứ trong `STANDARDS_BASIS`; mục 3h dạy agent `thiet-ke-nghien-cuu`; công cụ đo từng mục Gamble 2017 `tools/g4_doi_chieu_gamble.py` + ma trận `config/g4_gamble_2017_ma_tran.json` (31 test, 36 mục đột biến `G4M-GB-*`); báo cáo này.

### 3. Output có đáp ứng mục tiêu nghiên cứu không?

- **C1a — chưa đủ.** Chấm sống: `DRAFT_NEEDS_HUMAN_CONTENT`. Còn 4 tiêu chí: G4-AUTO-10 (§5 còn ô gửi thống kê viên),
  G4-AUTO-12 (G3 chấm sống chưa PASS), G4-HUMAN-01 (bản ký cũ gắn nội dung cũ), G4-HUMAN-08 (dấu vân tay xác nhận đổi).
  Nội dung khoa học của SAP (hồi quy logistic thứ tự, gom cụm theo bàn khám, trọng số thiết kế, biến điều chỉnh chọn theo
  DAG) bám đúng mục tiêu; điểm chưa đạt là quy trình (khâu trước chưa khoá, chữ ký cũ), không phải phương pháp.
- **BTM — chưa đủ.** Chấm sống: `DRAFT_NEEDS_HUMAN_CONTENT`. G4-AUTO-13 (hợp đồng SAP lệch văn bản) + 8 tiêu chí người
  HUMAN-01…08 (chưa ai xác nhận, chưa ký). Phần máy của nội dung (ước lượng tỷ lệ + KTC Wilson cho MT1, Poisson phương sai
  vững → PR cho MT3 thăm dò, HbA1c 3 mức có lý do) đạt mọi tiêu chí tự động khác.

### 4. Có bằng chứng nào chứng minh output đúng?

- Bộ chấm G4 chạy lại được: `python3 tools/g4_quality_gate.py --study <mã> --no-write` (repo y khoa).
- Sổ đột biến: 155/155 đột biến làm đúng test đỏ (bộ thử tại chỗ) và kiểm chính thức `tools/kiem_dot_bien_dinh_ky.py` trên HEAD `baa833c3`: 155/155 bị bắt, mã thoát 0. 72 tệp test liên quan: 1708 passed; 6 tệp sửa fixture chạy lại: 266 passed. Lớp quy chuẩn Q1–Q7: 🟢.
- Đo từng mục Gamble: `python3 tools/g4_doi_chieu_gamble.py [--study <mã>]` — công cụ tự đỏ nếu ma trận tô xanh mục chưa có chốt thật; 36/36 đột biến `G4M-GB-*` bị bắt (kiểm chính thức trên HEAD `1c846657`, mã thoát 0); 42 tệp test liên quan: 794 passed, 11 skipped.
- Đối chiếu chuẩn quốc tế (tra PubMed hôm nay, không dùng trí nhớ): Gamble 2017 ([DOI](https://doi.org/10.1001/jama.2017.18556));
  Kahan 2024 về estimand ([DOI](https://doi.org/10.1136/bmj-2023-076316)); Hiemstra 2019
  ([DOI](https://doi.org/10.1186/s12874-019-0879-5)); VanderWeele 2019 ([DOI](https://doi.org/10.1007/s10654-019-00494-6)).

### 5. Có nguy cơ, sai lệch hoặc thiếu sót nào chưa xử lý không?

**Tầng đề tài — còn mở, đã biết, có chủ:**

| Đề tài | Điểm chưa xử lý | Vì sao chưa | Ai/khâu nào |
|---|---|---|---|
| C1a | G0 mở theo CAPA-20261203-01 (hạn 20/12) ⇒ G1/G3/G4 phải sinh lại | sai thứ tự nếu sửa G4 trước | hệ sửa tại nguồn G0 → PI xác nhận → khoá |
| C1a | G3 chấm sống `DRAFT_NEEDS_HUMAN_PARAMETERS` (G4-AUTO-12) | khâu trước | G3 sau khi G1 khoá |
| C1a | §5 còn MỘT ô của thống kê viên: phân tích trung gian giữ mô phỏng quasi-Bayes (KTC không tính gom cụm) hay chuyển bootstrap phi tham số theo cụm bàn khám | lựa chọn kỹ thuật thuộc vai thống kê viên — máy đã nêu hai phương án và căn cứ (Tingley 2014) | thống kê viên, khi ký |
| C1a | Bản ký G4 cũ gắn băm `d854c16f…`, SAP hiện tại `3ffd6406…` (G4-HUMAN-01/08) | SAP đã sửa sau ký | ký lại sau khi sinh lại |
| BTM | G2 mở: G2-AUTO-05, G2-HUMAN-01/02 thiếu dữ kiện thật (PI, IRB) | dữ kiện chỉ người có | PI/IRB |
| BTM | Hợp đồng SAP máy đọc lệch văn bản (G4-AUTO-13) | G4 ⏸ chờ G2 — chạy `hop_dong_sap.py ghi` khi tới lượt | hệ, đúng lượt |
| BTM | G3 «đã khoá ngoài thứ tự» | khoá trước G2 | kiểm lại khi G2 khoá |
| BTM | HUMAN-04…08 trống (`reviewed_at` null, chưa chọn vai) | chưa ai rà | thống kê viên + PI |

**Tầng hệ — còn mở, nói rõ mức:**

- Chữ ký G4 dùng HMAC đối xứng — không chứng minh được thống kê viên độc lập với chủ nhiệm; Ed25519 có hạ tầng nhưng chưa
  ép bắt buộc (gói quyết định riêng đã có: `audit/GOI-QUYET-DINH-ED1-BAT-BUOC-HDKH-MAY_20261208.md`).
- Đối chiếu từng mục trong 55 mục của Gamble 2017 với khuôn SAP: **đã đo** (mục C2) — RCT 21/55, quan sát 18/53 mục có
  chốt; 19–20 mục khuôn chưa có ô (số đăng ký, phiên bản đề cương, sai lệch đề cương, sơ đồ chọn, rút khỏi/mất theo dõi,
  biến phái sinh, phương án khi giả định không đạt, tài liệu tham chiếu…). Đây là khoảng trống của HỆ — **đã lấp tại
  nguồn bằng §19 (mục C3): RCT 42/55, quan sát 40/53, không còn mục ⚪**.
- Trước hôm nay bộ test G4 cũ bỏ lọt dòng quyết định: trên mẫu 12 đột biến đầu (AUTO-00…AUTO-03) đo trên 10 tệp test
  G4 lõi, **5/12 sống sót** — gồm cả đột biến gỡ phép so power giữa SAP và G3 (`G4M-A03-LECH-POWER`). Nay đã có test
  đích (mục B). Không chạy hết 145 trên bộ cũ vì mỗi đột biến mất ~2–3 phút (≈ 8 giờ); số 5/12 là mẫu, không phải tỉ lệ
  toàn bộ.

### 6. Nếu nghiên cứu tiếp tục với output hiện tại sẽ phát sinh vấn đề gì?

- **C1a:** nếu ký G4 bây giờ: G0 còn mở theo CAPA ⇒ G1/G3 sinh lại ⇒ SAP đổi băm ⇒ chữ ký mất hiệu lực lần nữa (đã xảy ra
  một lần: bản ký `d854c16f…`). G3 chưa PASS ⇒ N ký trong SAP chưa phải N chốt. Chạy G5/G6 trên SAP này là phân tích theo
  một kế hoạch chưa khoá — trái ICH E9 và chính nguyên tắc NTC-G4-1.
- **BTM:** hợp đồng SAP máy đọc lệch văn bản ⇒ G6 có thể chạy theo hợp đồng cũ (khác SAP người đọc). G2 chưa có số chấp
  thuận Hội đồng Đạo đức ⇒ khoá SAP trước đạo đức là sai thứ tự.

### 7. Có thay đổi nào ảnh hưởng đến các cổng khác không?

- **Chốt mới «chiến lược kiểm soát nhiễu» trong G4-AUTO-04:** chỉ áp cho thuần tập, bệnh–chứng, cắt ngang có mô hình đa
  biến (cắt ngang ước lượng tỷ lệ chỉ khi có mục tiêu phụ hồi quy). Đo trên hai SAP thật: C1a đạt (§5 «lập luận nhân quả
  trên DAG»), BTM ngoài phạm vi (cắt ngang ước lượng tỷ lệ, không có giả thuyết phụ) và §5 vẫn khai rõ «không suy nhân
  quả». ⇒ **không đổi trạng thái của đề tài nào.** SAP đã ký trước luật không bị hạ cấp (chỉ hiển thị); bản sửa đổi phải khai.
- **Không đổi khuôn SAP** (`run_g4_auto.py`) ⇒ băm SAP của hai đề tài không đổi ⇒ không chữ ký nào mất hiệu lực vì phiên này.
- **Không đổi ánh xạ nguyên tắc** (`config/nguyen_tac_cong.json`): chốt mới nằm trong G4-AUTO-04, vốn đã gắn NTC-G4-4
  «Dữ liệu thiếu và mô hình đa biến có căn cứ».
- **G6:** không đổi — G6 đọc SAP qua `hop_dong_sap`, định dạng hợp đồng giữ nguyên.
- **Agent:** `thiet-ke-nghien-cuu` được dạy mục 3h (soạn §5 của SAP quan sát phải có lời khai chiến lược nhiễu) — luật cổng
  và lời dạy agent đi cùng lượt.
- **Sổ đột biến:** thêm mục `G4M-*` ⇒ lượt kiểm đột biến định kỳ chạy lâu hơn (mỗi mục chạy một tệp test ~10 giây).

### 8. Có vi phạm tiêu chuẩn, quy định hoặc nguyên tắc đạo đức nào không?

Không thấy vi phạm ở nội dung SAP của hai đề tài: C1a chọn biến điều chỉnh theo DAG, không chọn theo ngưỡng p, không
điều chỉnh biến trung gian/biến sau phơi nhiễm; BTM khai rõ MT3 là thăm dò, không suy nhân quả, đưa toàn bộ biến, không
stepwise; bộ quét bí mật/PII của hệ (`tools/kiem_bi_mat_truoc_commit.py` — số điện thoại, CCCD, email cá nhân, khoá) cho
0 phát hiện ở cả hai SAP (đo 08/12; bộ quét không bắt tên người). Điểm phải giữ: (a) không ký/khoá G4 khi khâu trước còn mở (nếu làm thì vi phạm
nguyên tắc tổng và P-13); (b) chữ ký HMAC là đối xứng — không chứng minh được thống kê viên độc lập với chủ nhiệm
(G4-HUMAN-02/03 nói đúng mức bảo đảm, không nói quá); (c) máy không ký thay, không điền ô xác nhận của người.

### 9. Có thể tái lập kết quả của cổng này không?

Có, ở cả hai tầng. Tầng đề tài: bộ chấm tất định — cùng SAP + cùng `study_meta.json` + cùng checkpoint G3 ⇒ cùng kết
quả; SAP ghi phần mềm + seed (G4-AUTO-08 đạt ở cả hai đề tài). Tầng hệ: sổ đột biến chạy lại được bất kỳ lúc nào bằng `python3 tools/kiem_dot_bien_dinh_ky.py --chi <mã>` (worktree tạm của HEAD, không đụng cây chính); tệp test đích ngoại tuyến, ~5 giây.

### 10. Cổng đã sẵn sàng khoá chưa?

- **Hệ G4:** ĐÃ KHOÁ khi PR [drluanbv175/medical-ebm-automation#579](https://github.com/drluanbv175/medical-ebm-automation/pull/579) và [drluanbv175/EBM-drluanbv175#685](https://github.com/drluanbv175/EBM-drluanbv175/pull/685) gộp (trạng thái gộp ở mục B).
- **C1a:** CHƯA. Thứ tự đúng: khoá G0 (CAPA-20261203-01, hạn 20/12) → sinh lại và khoá G1 → G3 → sinh lại SAP G4
  (`run_g4_auto.py`) → thống kê viên điền ô §5 → `hop_dong_sap.py ghi` → thống kê viên + PI xác nhận lại trên nội dung mới
  → ký (gói D1).
- **BTM:** CHƯA. Thứ tự đúng: điền dữ kiện G2 (PI/IRB: G2-AUTO-05, G2-HUMAN-01/02) → ký G2 → kiểm lại G3 đã khoá ngoài thứ
  tự → `hop_dong_sap.py ghi` → thống kê viên + PI xác nhận HUMAN-04…08 → ký (gói D2).

---

## B. Tầng hệ — khoá bằng sổ đột biến

**Trước phiên này:** sổ `config/dot_bien_dinh_ky.json` có 0 mục cho `tools/g4_quality_gate.py` và cho
`run_g4_auto.guardrail()` — không có bằng chứng bộ test bắt được khi một dòng quyết định của cổng ký SAP bị gỡ hay đảo.
Mẫu 12 đột biến đầu (AUTO-00…AUTO-03) trên 10 tệp test G4 lõi: **5/12 sống sót**.

**Phiên này làm:**

| Hạng mục | Nội dung | Số đo |
|---|---|---|
| Test đích | `tests/test_g4_khoa_he_dot_bien_20261208.py` — mỗi test nhắm đúng một dòng quyết định: AUTO-00…16, HUMAN-01…08, tổng hợp trạng thái, `refresh_checkpoint`, `loai_muc_12`, `ky_sau_khoa_du_lieu`, `doc_ban_ky_theo_vai`, guardrail R3/R4/R7 | 88 passed, ~5 giây, ngoại tuyến |
| Sổ đột biến | 155 mục `G4M-*` (145 phủ mã cũ + 10 cho chốt nhiễu mới); không mục nào phải loại vì «tương đương» | bộ thử tại chỗ: 155/155 bị bắt |
| Kiểm chính thức | `tools/kiem_dot_bien_dinh_ky.py --chi <155 mã G4M>` trên worktree tạm của HEAD nhánh PR | **155/155 bị bắt, mã thoát 0** (HEAD `baa833c3`, 08/12) |
| Chốt chuẩn quốc tế mới | G4-AUTO-04: thuần tập / bệnh–chứng / cắt ngang có mô hình đa biến ⇒ §5 phải nêu chiến lược kiểm soát nhiễu (DAG, biến gây nhiễu chọn theo kiến thức, điểm xu hướng) hoặc khai rõ không suy nhân quả; chữ trong ô «[CẦN …]» không tính; SAP đã ký trước luật chỉ hiển thị | 7 test riêng; 10/10 đột biến bị bắt |
| Fixture | 6 tệp test cũ có §5 SAP quan sát «điền đủ» nhưng không nêu chiến lược nhiễu ⇒ sửa fixture cho hợp lệ (không nới assertion) | 72 tệp liên quan: 1708 passed; 6 tệp sửa chạy lại: 266 passed |
| Dạy agent | `thiet-ke-nghien-cuu` mục 3h (repo gốc + bản sao y khoa, SHA sổ agent cập nhật) | `dong_bo_agent_y_khoa.py --check` 🟢 |
| Lớp quy chuẩn | `tools/lop_quy_chuan.py kiem` | Q1–Q7 🟢 |

**PR:** [drluanbv175/medical-ebm-automation#579](https://github.com/drluanbv175/medical-ebm-automation/pull/579) (mã + test + sổ
đột biến + bản sao agent) · [drluanbv175/EBM-drluanbv175#685](https://github.com/drluanbv175/EBM-drluanbv175/pull/685) (agent
nguồn). Trạng thái (20:28 08/12): cả hai MERGEABLE, CI GitHub đang xếp hàng (46 + 3 check chờ); CI ngoại tuyến cục bộ đang chạy, chưa lỗi. Gộp tay khi MỌI check xanh — không dùng auto-merge vì `ci-ok` chỉ gộp lane offline-hermetic. PR đo Gamble [drluanbv175/medical-ebm-automation#583](https://github.com/drluanbv175/medical-ebm-automation/pull/583) xếp chồng trên #579.

**Giới hạn nói rõ:** sổ đột biến chứng minh test bắt được khi một dòng quyết định bị gỡ/đảo — không chứng minh mọi luật
G4 là ĐỦ về mặt khoa học (việc đó là đối chiếu chuẩn ở mục C, còn ô ⚪ Gamble 55 mục).

## C. Đối chiếu chuẩn quốc tế

| Chuẩn | Cổng G4 dùng ở đâu | Trạng thái |
|---|---|---|
| ICH E9 (1998) | nguyên tắc thống kê chung, NTC-G4-3/5 | 🟢 có chốt |
| ICH E9(R1) 2019 (estimand) | G4-AUTO-15 đối chiếu 5 thuộc tính estimand ở §4 SAP RCT | 🟢 có chốt (chỉ RCT) |
| Gamble 2017 — nội dung SAP thử nghiệm | mục bắt buộc §1/§2/§4/§5/§9/§10 (+§13–§15 RCT) | 🟡 đã đo từng mục (C2): **21/55 có chốt** (RCT); 19 mục chưa có ô |
| Hiemstra 2019 — SAP nghiên cứu quan sát | **mới 08/12**: G4-AUTO-04 đòi §5 nêu chiến lược kiểm soát nhiễu | 🟢 mục nhiễu có chốt (10/10 đột biến bị bắt); toàn bộ danh mục cho quan sát: 🟡 **18/53 có chốt** (C2) |
| VanderWeele 2019 — chọn biến nhiễu | gợi ý nội dung lời khai (căn cứ nhân quả) | 🟢 căn cứ trong hướng sửa |
| SPIRIT 2025 / CONSORT 2025 | mục SAP RCT, kết cục, đa so sánh | 🟢 có chốt |
| TOP 2025 | tái lập: phần mềm + seed (G4-AUTO-08) | 🟢 có chốt |

Ghi chú trung thực: hai đề tài thật đều là nghiên cứu QUAN SÁT, trong khi hướng dẫn nội dung SAP chính thống (Gamble 2017)
viết cho thử nghiệm. Gamble 2017 có 55 mục (theo tóm tắt PubMed); Hiemstra 2019 đếm theo 32 mục đánh số và cho thấy 30/32 mục áp dụng y nguyên và đề xuất đúng một mục mới — cách hiệu chỉnh nhiễu
— nay đã thành chốt. Việc đối chiếu TỪNG mục nay đã có phép đo (C2) — kết quả là 🟡, không phải xanh.

### C2. Đối chiếu TỪNG mục Gamble 2017 (đo 08/12/2026)

Công cụ `tools/g4_doi_chieu_gamble.py` + ma trận `config/g4_gamble_2017_ma_tran.json` (PR [drluanbv175/medical-ebm-automation#583](https://github.com/drluanbv175/medical-ebm-automation/pull/583), commit `1c846657`). Nguồn danh mục: Bảng 1
của Hiemstra 2019 (PMC6902479), bảng này dựng lại trọn 55 mục Gamble có phép tác giả. Công cụ giữ ma trận trung thực với
mã sống. Tiêu chí ma trận viện dẫn phải là lời gọi `_criterion` có thật. Ô khuôn ma trận viện dẫn phải có thật trong
`run_g4_auto.py`. Nhóm quan sát chỉ được ghi «không áp dụng» đúng 3 mục Hiemstra loại (10, 19a, 19b). Ma trận nói sai
thì test và sổ đột biến đỏ.

| Nhóm | Có chốt (đạt) | Một phần | Có khuôn, chưa chốt | Chưa phủ | Không áp dụng |
|---|---|---|---|---|---|
| RCT (Gamble) | **21/55** | 7 | 8 | 19 | 1 |
| Quan sát (Hiemstra) | **18/53** | 7 | 8 | 20 | 3 |

**Chưa phủ** (khuôn không có ô, bộ chấm không có chốt):
- số đăng ký (1b);
- phiên bản đề cương áp dụng (3);
- chữ ký người soạn SAP (6a);
- tóm tắt bối cảnh (7);
- ngẫu nhiên hoá (10, chỉ RCT);
- phân tích giữa kỳ hoặc lặp lại (13a–c, nhóm quan sát);
- trình bày tuân thủ (19b, chỉ RCT);
- sai lệch đề cương (19c–d);
- dữ liệu sàng lọc (21);
- sơ đồ CONSORT/STROBE (23);
- rút khỏi và mất theo dõi (24a–c);
- cách tính kết cục phái sinh (26c);
- phương án khi giả định không đạt (27d);
- tài liệu tham chiếu (32a–d).

**Đo trên SAP thật** (`--study`):
- C1a còn 31/33 ô khuôn; BTM còn 29/33.
- Chỗ vắng là thật: không khai khung kiểm định (12), không có phân tích bổ sung (29); BTM không khai giả thuyết phụ (8) và
  không có nhãn thời điểm đo (15).
- Có mục khuôn chưa có ô nhưng SAP thật đã tự thêm bằng tay: C1a có ghi chú quan hệ với đề cương (mục 3), BTM có sơ đồ
  chọn STROBE/RECORD (mục 23). Như vậy người soạn đã phải tự bù chỗ khuôn thiếu.

**Hệ đã quyết** (không thuộc TQ, chưa đề tài nào đang chờ): lấp khoảng trống tại nguồn, gồm thêm ô vào khuôn SAP và đưa
vào mục bắt buộc của G4-AUTO-10 kèm mốc ngày để SAP đã ký trước đó không bị hạ cấp. Làm ở PR riêng vì đổi khuôn sinh SAP
và hợp đồng chấm. Hạn: trước khi đề tài đầu tiên tới lượt G4 (C1a sau CAPA G0, hạn 20/12/2026).

### C3. Đã lấp tại nguồn — §19 của khuôn SAP (08/12/2026, bác sĩ chọn «làm tại đây»)

| Thành phần | Thay đổi |
|---|---|
| `tools/g4_khung_gamble.py` (mới) | Một nguồn cho khuôn, chốt ký và ma trận. Gồm 19 dòng §19, mỗi dòng mang nhãn «(Gamble <mã>)», áp cho RCT và quan sát. Máy điền sẵn số đăng ký (từ G2) và câu hỏi nghiên cứu (từ G1) khi đã có. |
| `run_g4_auto.py` | In §19 ở cuối PHẦN 3. PHẦN 6 và checkpoint liệt kê §19. |
| `approve_gate.py` | §19 bắt buộc với RCT và quan sát. Phải đủ từng dòng: xoá một dòng mà giữ tiêu đề vẫn bị bắt. Không còn ô trống. |
| `g4_quality_gate.py` | Mốc 08/12/2026. SAP đã ký trước mốc mà chỉ thiếu §19 thì G4-AUTO-10 ở REVIEW, không hạ cấp. |
| Agent `thiet-ke-nghien-cuu` | Thêm mục 3i (repo gốc), có bản sao ở repo y khoa. |

**Đo lại sau khi lấp:** RCT tăng từ 21/55 lên **42/55** mục có chốt; quan sát tăng từ 18/53 lên **40/53**. Không còn mục ⚪. Còn 🟡 ở các mục sau:
- 1a (tên SAP khớp đề cương, tên viết tắt);
- 2 và 4a–c (phiên bản, lịch sử, lý do và thời điểm sửa SAP);
- 6a (chưa có chữ ký riêng của người soạn);
- 8 (mục tiêu và giả thuyết);
- 12 (khung kiểm định);
- 15 (thời điểm đo kết cục);
- 18 (khoảng tin cậy);
- 25a–b (đặc điểm nền);
- 29 (phân tích bổ sung).

Mỗi mục 🟡 đã ghi rõ lý do trong ma trận.

**Đề tài thật:** trạng thái G4 giữ nguyên `DRAFT_NEEDS_HUMAN_CONTENT` ở cả hai đề tài; không sinh lại SAP nào, không đổi băm.
- C1a: G4-AUTO-10 vốn đã ở REVIEW.
- BTM: G4-AUTO-10 chuyển từ PASS sang REVIEW vì SAP sinh trước mốc nên thiếu §19. BTM sẽ sinh lại SAP khi tới lượt G4 (sau G2), đúng thứ tự «sửa khâu trước rồi mới sinh lại khâu sau».

PR: [drluanbv175/medical-ebm-automation#585](https://github.com/drluanbv175/medical-ebm-automation/pull/585) + agent [drluanbv175/EBM-drluanbv175#689](https://github.com/drluanbv175/EBM-drluanbv175/pull/689).

## D. Gói ký G4 (soạn sẵn — trình đúng lượt, KHÔNG trình hôm nay)

Theo nguyên tắc tổng, đề tài thật trình MỘT gói ký theo thứ tự khâu. G4 chưa phải khâu đang mở của đề tài nào, nên hai
gói dưới đây là bản soạn sẵn; hệ chỉ đưa vào hòm việc khi khâu trước đã khoá và chấm sống G4 = `READY_FOR_SIGNATURE`.

**D1 — C1a (`hai-long-benh-nhan-C1a-BVQY175`)**

1. *Câu hỏi:* thống kê viên và PI có khoá SAP G4 (bản sinh lại sau khi G0/G1/G3 khoá) không?
2. *Căn cứ:* chấm sống G4 tại thời điểm trình; NTC-G4-1…5; ICH E9/E9(R1); Gamble 2017; Hiemstra 2019.
3. *Lựa chọn:* (a) ký; (b) hoãn — trả về sửa mục cụ thể; (c) không ký (REJECTED kèm lý do).
4. *Khuyến nghị:* hôm nay — **hoãn** (khâu trước còn mở). Khi tới lượt — ký nếu chấm sống READY.
5. *Hệ quả:* ký ⇒ G5 được mở thu dữ liệu theo SAP đã khoá; hoãn ⇒ không thu dữ liệu phân tích.
6. *Đảo ngược/chi phí:* sau khi ký, mọi sửa phải qua SAP AMENDMENT/CAPA (P-13), ký lại phiên bản mới.
7. *Hạn:* sau khi CAPA-20261203-01 đóng (hạn CAPA 20/12/2026).
8. *Lệnh (người có vai TỰ chạy, mỗi vai một lần):*
   `python3 tools/approve_gate.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G4 --artifact exports/hai-long-benh-nhan-C1a-BVQY175/G4_A5_SAP_FINAL_hai-long-benh-nhan-C1a-BVQY175.md --reviewer-role <STATISTICIAN|PI> --reviewer-ref <mã người ký>`

**D2 — BTM (`btm-dtd2-ngoai-tru-BVQY175`)**

1. *Câu hỏi:* thống kê viên và PI có khoá SAP G4 không?
2. *Căn cứ:* như D1; thêm hợp đồng SAP ghi lại (`hop_dong_sap.py ghi`) khớp văn bản.
3. *Lựa chọn:* (a) ký; (b) hoãn; (c) không ký.
4. *Khuyến nghị:* hôm nay — **hoãn** (G2 còn mở). Khi tới lượt — rà HUMAN-04…08 (EPV/VIF, cơ chế dữ liệu thiếu, nhóm
   nhỏ tiền định, vai rà, ngày rà) rồi ký.
5. *Hệ quả / 6. Đảo ngược:* như D1.
7. *Hạn:* sau khi G2 có số chấp thuận của Hội đồng Đạo đức và được ký.
8. *Lệnh:* `python3 tools/approve_gate.py --study btm-dtd2-ngoai-tru-BVQY175 --gate G4 --artifact exports/btm-dtd2-ngoai-tru-BVQY175/G4_A5_SAP_FINAL_btm-dtd2-ngoai-tru-BVQY175.md --reviewer-role <STATISTICIAN|PI> --reviewer-ref <mã người ký>`

## E. Việc cần bác sĩ quyết

Không có việc nào thuộc danh mục thẩm quyền cần bác sĩ quyết hôm nay vì phiên này. Phần hệ (test đích, sổ đột biến, chốt
nhiễu, dạy agent) là PR hệ thống — theo quyết định của bác sĩ ngày 01/12 (TQ-12), máy tự gộp khi CI xanh. Hai gói ký G4
(mục D) vào hòm việc đúng lượt. Gói ED1 (ép Ed25519) đã nằm ở tệp riêng, không lặp lại ở đây.

---
*Báo cáo do máy soạn từ số đo sống; không thay chữ ký của thống kê viên, PI hay Hội đồng Đạo đức. Cần bác sĩ kiểm chứng.*
