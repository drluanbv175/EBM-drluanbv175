# Hoàn thiện và khoá cổng G10 — mức hệ thống và hai đề tài thật (08/12/2026)

> Lệnh của bác sĩ (nguyên văn, 08/12/2026): «Hãy hoàn thiện cổng G10 sau đó khóa lại cho tôi,hãy thực hiện một cách
> trung thực và chuẩn quốc tế gíup dựa trên cơ sở cổng G10 đã được xây dựng nhưng chưa thể khoá được và đã hoàn thiện
> rất nhiều vòng» kèm 10 câu hỏi.
> Cách hiểu: theo tiền lệ G0 cùng ngày (bác sĩ: «Phải khóa về hoàn thiện hệ thống cho tôi»), khoá **mức hệ** là việc
> chính — như khoá hệ G0 (M1, yk #560). Báo cáo đồng thời nói thật trạng thái G10 của hai đề tài thật.
> Mọi số đo dưới đây đo sống ngày 08/12/2026, chấm CHỈ ĐỌC (không ghi checkpoint, không ghi sổ cái, không ký).
> Cần bác sĩ kiểm chứng.

## Tóm tắt một dòng

| Mức | Trạng thái G10 đo sống | Khoá được hôm nay? | Vì sao / còn gì |
|---|---|---|---|
| **Hệ thống** (bộ chấm `g10_quality_gate.py` + cổng con A12) | Quy chuẩn Q1–Q7 7/7 ĐẠT · agent 64/64 · điều phối 13/13 · công cụ 6/6 · 5 nguyên tắc NTC-G10 phủ 18/18 tiêu chí | **Có — khoá hệ M1** khi PR cặp gộp | Trước: sổ đột biến chỉ 1 mục G10, 0 mục A12. Sau: +146 mục, 146/146 bắt (§4) |
| **C1a** (`hai-long-benh-nhan-C1a-BVQY175`) | DRAFT_ASSEMBLED_NEEDS_COMPLETION · 15/18 tiêu chí | **Chưa** | G0 đang mở theo CAPA-20261203-01; G1/G3/G2/G4 phải khoá theo thứ tự trước; PI ký G10 sau cùng |
| **BTM** (`btm-dtd2-ngoai-tru-BVQY175`) | BLOCKED · chưa lắp gói G10 | **Chưa** | Khâu đang mở là G2 (thiếu dữ kiện PI/IRB) |

---

## 1. Mục tiêu của cổng G10

G10 là **cổng cứng cuối cùng**: PI khoá gói phát hành. Cổng làm bốn việc:
- lắp **đề cương thống nhất** từ quyết định đã chốt ở các cổng trước (không sinh nội dung mới);
- chấm **sống** mọi cổng tiền đề theo **mục đích phát hành** — gói trình Hội đồng/cập nhật đăng ký (trước dữ liệu) chỉ
  đòi G0–G4, với G2/G4 ở mức sẵn sàng; mục đích khác đòi đủ G0–G9, với G2/G4/G5/G8/G9 đã khoá;
- gắn **manifest SHA-256** cho từng tệp của gói;
- để **PI tự rà và ký** đúng checkpoint chứa manifest cuối (`approve_gate.py`, vai `PI`).

G10 **không** có nghĩa là đã nộp hay đã được chấp nhận. Bộ chấm có 18 tiêu chí: 13 tiêu chí máy (AUTO-01…12 và 02B)
và 5 tiêu chí người (HUMAN-01…05). Chuẩn làm cơ sở (`STANDARDS_BASIS`): ICMJE 1/2026, EQUATOR, SPIRIT 2025
(PMID 40294953), CONSORT 2025 (PMID 40228833), ICH E6(R3), WHO TRDS v1.3.1, FAIR (PMID 26978244), COPE,
Luật 91/2025/QH15 (bảo vệ dữ liệu cá nhân), TOP 2025.

## 2. Cổng đã tạo ra đầu ra nào?

**Mức hệ — thay đổi hôm nay** (PR cặp: yk «khoá hệ G10 (M1)» + gốc «dạy agent G10»):

| Đầu ra | Nội dung |
|---|---|
| `config/dot_bien_dinh_ky.json` | +146 mục `G10M-*` (sổ 1 312 → 1 458): 122 mục cho `g10_quality_gate.py`, 22 mục cho chuỗi A12 trong `run_g10_assemble.py`, 2 mục cho cờ `--no-write` |
| `tests/test_g10_khoa_he_dot_bien_20261208.py` | 112 test (~5 giây), mỗi test nhắm đúng một dòng quyết định |
| `tools/g10_quality_gate.py` | cờ `--no-write`: chấm CHỈ ĐỌC — không ghi `G10_QUALITY_REPORT.*`, không làm tươi manifest trong `G10_checkpoint.json` |
| Agent `dieu-phoi-g10` (gốc + bản sao yk) | chỉ cách chấm chỉ đọc; manifest agent yk sinh lại |

**Mức đề tài — C1a** (lắp 03/12/2026 19:31; manifest 20 tệp; băm gói `adb100c3f0e1d215`):

| Tệp | Băm (16 ký tự đầu) |
|---|---|
| `DE_CUONG_THONG_NHAT_…md` / `.docx` | be63ecbf117bd51f / 8d99ac42f2cb5623 |
| `DE_CUONG_NOP_HOI_DONG_…md` / `.docx` | 8b4867de7e0a22d9 / baf4e9ed785c1370 |
| `STUDY_SPEC_…json` | 1f8af668826cbe6b |
| `GOI_QUYET_DINH_…md` | 4a105f4d23cbf960 |
| `G10_RELEASE_READINESS.json` (mục đích `ETHICS_SUBMISSION`) | e8f0e0e50a22fcfe |
| `A12_RETRACTION_RECEIPT.json` (43 PMID, sạch, có chữ ký, kiểm 03/12) | 13d0eabced9bfb2a |
| `A12_METADATA_RECEIPT.json` (43 PMID phân giải đủ) | 91bb056016d2ff2f |
| `G2_A3_ETHICS_PACKAGE_…md` · `G4_A5_SAP_FINAL_…md` | 6c4d2341aaf562df · 3ffd6406e94c946f |
| Checkpoint G0 · G1 · G2 · G3 · G4 | f74358ce · c7c1f0de · 90ba04a1 · 94143e25 · b63c767d |

**BTM:** chưa có gói G10 (chưa có `G10_checkpoint.json`, chưa chọn mục đích phát hành).

## 3. Đầu ra có đáp ứng mục tiêu nghiên cứu không?

**Mức hệ: có.** Bộ chấm đo đủ bốn việc ở §1; các lớp đo độc lập đều đạt (§4). Lỗ hổng duy nhất tìm thấy — chốt có thể
bị làm yếu mà CI vẫn xanh — đã được vá bằng sổ đột biến.

**C1a: đáp ứng phần nội dung, chưa đáp ứng phần trình tự.** Đạt 15/18 tiêu chí:
- tiền đề G0–G4 có mặt; `check_de_cuong` chấm lại đạt; StudySpec khớp;
- 59/59 tài liệu tham khảo có toàn văn; biên nhận rút bài và metadata hợp lệ;
- không tự xưng đã nộp; không có PII liên hệ; không còn ô trống hay vết nội bộ; manifest khớp.

Ba tiêu chí chưa đạt đều nằm ngoài tầm sửa của G10:
- **AUTO-02B** — G0/G1/G3 phải xác nhận lại sau CAPA; G2 mới ở mức DRAFT_NEEDS_HUMAN_COMPLETION; G4 chưa READY;
- **AUTO-11** — lệch mềm giữa SAP và đặc tả phân tích G6 (8 lỗi, ví dụ SAP §5 định trước mô hình odds tỷ lệ từng phần
  khi Brant bác bỏ, nhưng đặc tả G6 chưa khai `xu_ly_gia_dinh: ["partial_po"]`);
- **HUMAN-05** — PI chưa ký.

**BTM: chưa** — gói chưa được lắp.

## 4. Bằng chứng chứng minh đầu ra đúng

**Mức hệ**

| Phép đo | Kết quả |
|---|---|
| Lớp quy chuẩn `lop_quy_chuan.py kiem` | Q1–Q7: 7/7 ĐẠT (38 chuẩn, 113 mảnh căn cứ) |
| Chuẩn hoàn thiện agent `tieu_chuan_hoan_thien.py --agent dieu-phoi-g10` | C1–C6 ✅ · tổng agent 64/64, điều phối 13/13, công cụ 6/6 |
| Nguyên tắc cổng `config/nguyen_tac_cong.json` | NTC-G10-1…5 phủ 18/18 tiêu chí |
| Thử đột biến trước khi nạp sổ | 146/146 bắt. Hai đột biến từng **sống sót** là lỗ hổng test thật, đã vá **test** (không nới chốt): `G10M-REAL-NHAN` — ô mẫu «`<username>`», «`exports/<study_name>/…`» chỉ mẫu riêng G10 chặn; `G10M-LL-TUNG-DONG` — ô bảng .docx «1.0⏎2026-11-16 17:34» ghép thành số điện thoại |
| Đo chính thức `kiem_dot_bien_dinh_ky.py --chi <146 mã>` trên commit c55f6554 | **146/146 bắt, mã thoát 0** |
| Bộ test G10/A12/sổ đột biến/agent registry | **822 đạt, 0 hỏng** |
| Gộp thử với nhánh chính mới (#563) | không xung đột · 22 đoạn `cu` A12 vẫn duy nhất · sổ 1 463 mục hợp lệ, 0 mã trùng |
| Kiểm trước commit | ruff sạch · newline vùng ký 0 vi phạm · bí mật/PII 0 · dự báo phá khoá 🟢 (không chạm cổng đang khoá) · manifest agent CHECK PASS |

Sổ đột biến phủ: mục đích phát hành và tiền đề theo mục đích; độ tươi trước dữ liệu; khoá G4/G5/G8/G9; từng tiêu chí
AUTO-01…12, 02B, HUMAN-01…05; vị từ giá trị thật và ngày ISO; dò liên hệ cá nhân; ô trống/vết nội bộ trong .md và
.docx; đường dẫn an toàn; manifest; kết luận trạng thái; lượt ghi không đè checkpoint đã ký. Với A12: chữ ký HMAC và
`pmids_hash` của biên nhận; fail-closed khi máy chưa có khoá; phủ PMID của artifact, đề cương và tệp gói; metadata;
DOI đã rút; hạn 30 ngày (quá hạn · không đọc được · thiếu múi giờ · mốc ở tương lai).

**C1a:** chấm sống 18 tiêu chí (§3) bằng `evaluate_study(write=False)`. Chuẩn khoá G10 (`chuan_khoa.py kiem --cong G10`):
nhất quán xuyên cổng 🟢; trích dẫn (toàn văn · rút bài · loại bỏ) 🟢.

## 5. Nguy cơ, sai lệch hoặc thiếu sót chưa xử lý

**Mức hệ**
- Job CI `dot-bien-dinh-ky` chỉ chạy khi sổ/công cụ đổi và mỗi tuần (03:00 thứ Hai) — không chạy khi chỉ sửa
  `g10_quality_gate.py`. Một lần sửa làm yếu chốt sẽ bị bắt chậm nhất sau một tuần, không bị bắt ngay trên PR đó.
  Đây là thiết kế chung của sổ, không riêng G10.
- Ma trận 8 nguyên tắc (trục ⚪) của mọi đề tài «chưa đo được» vì chưa có biên bản Hội đồng Khoa học cho đúng bản đề
  cương. ⚪ không bao giờ tính là đạt.

**C1a**
- CAPA-20261203-01 (trích dẫn khâu trước) còn mở ở G0, G1, G3, G4, G10.
- AUTO-11: 8 lỗi lệch mềm SAP ↔ đặc tả phân tích G6.
- G10-T4 kiểm máy: K20 «Biến số và kết cục» — một công thức biến phái sinh hết hiệu lực và một ngoài tầng
  (DC-PHAI-SINH: DA_DUYET 11, HET_HIEU_LUC 1, NGOAI_TANG 1).
- Chuẩn chất lượng của nhiệm vụ G10-T4 (viết đề cương nộp Hội đồng) chỉ được bảo đảm bằng kiểm máy cấu trúc —
  đánh giá chéo bằng agent chưa chạy (tốn agent, cần bác sĩ cho phép trước).
- Biên nhận rút bài A12 kiểm 03/12/2026 ⇒ hết hạn 30 ngày vào **02/01/2027**. PI ký sau mốc đó thì phải chạy lại
  `check_citations.py` trước khi ký.

**BTM:** G2 thiếu G2-AUTO-05, G2-HUMAN-01, G2-HUMAN-02 (dữ kiện PI, IRB); G2 sinh trước G0/G1/G3; G4 chưa READY; hợp
đồng SAP máy đọc lệch cứng (`alpha` chưa đủ); chưa có artifact A12.

## 6. Nếu nghiên cứu tiếp tục với đầu ra hiện tại

- **Ký G10 C1a hôm nay: không làm được.** `approve_gate.py` chấm cổng chất lượng trước khi ghi sổ cái, trạng thái chưa
  READY nên lệnh bị chặn. Hệ fail-closed đúng thiết kế.
- **Dùng gói C1a hiện tại để nộp Hội đồng Đạo đức:**
  - đề cương được lắp trên G0/G1/G3 v1, trong khi CAPA đang sửa đúng phần trích dẫn của các khâu đó;
  - SAP và đặc tả phân tích G6 còn 8 điểm lệch.

  Hội đồng sẽ nhận một bản chưa nhất quán. Sửa sau khi nộp nghĩa là phải nộp sửa đổi đề cương (amendment), tốn thời
  gian và làm lệch dấu vết phê duyệt.
- **Mức hệ, nếu không có M1:** một lần sửa mã sau này có thể âm thầm nới G10 (ví dụ chấp nhận biên nhận A12 không chữ
  ký, hoặc bỏ dò số điện thoại) mà toàn bộ test vẫn xanh. Khi đó gói phát hành có thể lọt trích dẫn đã rút hoặc PII.
- **Nếu không có `--no-write`:** mỗi lần «xem trạng thái» là một lần ghi lại báo cáo và manifest trong checkpoint mà
  PI sắp ký. Dấu vết kiểm toán bị nhiễu và khó chứng minh PI ký đúng bản đã rà.

## 7. Có thay đổi nào ảnh hưởng tới cổng khác không?

- `--no-write` chỉ **thêm** cờ, mặc định vẫn ghi như cũ ⇒ không đổi hành vi của cổng nào, kể cả dây chuyền
  `run_g10_assemble` và `study_readiness`. Bộ chặn trước commit: 🟢 «thay đổi không chạm cổng nào đang khoá ở cây
  chính».
- Sổ đột biến thêm 146 mục vào job CI `dot-bien-dinh-ky`. Các mục cùng một tệp test nên rơi vào cùng một mảnh; bộ chia
  LPT xếp nhóm nặng vào mảnh nhẹ nhất, ước +10–15 phút cho mảnh đó, dưới trần 60 phút.
- Không ghi bất kỳ tệp nào trong `exports/` của đề tài thật: không checkpoint, không sổ khoá, không sổ cái.
- Va chạm kỹ thuật dự kiến: yk #562 (nháp) cũng sửa `config/dot_bien_dinh_ky.json` và manifest agent. PR nào gộp
  sau thì gỡ xung đột bằng cách giữ cả hai bộ mục và sinh lại manifest. Không đụng nội dung y khoa.

## 8. Có vi phạm tiêu chuẩn, quy định hoặc nguyên tắc đạo đức nào không?

**Không phát hiện vi phạm.**
- Agent không ký, không ghi sổ cái, không đọc hay chép khoá riêng. Không sửa `approval_ledger*.json` hay `.seal.json`.
  Không dùng `--no-verify`.
- C1a đạt AUTO-07 (không tự xưng đã nộp hay được chấp nhận), AUTO-08 (không PII liên hệ), AUTO-09 (không ô trống,
  vết nội bộ hay PII trong tài liệu gói). Đây là các yêu cầu của ICMJE/COPE và Luật 91/2025/QH15.
- Sổ đột biến dùng khoá **giả** trong `tmp_path` dưới pytest (`EBM_GATE_KEY_PATH`) và tên đề tài giả
  `SYNTH-G10-KHOA-HE`. Không đụng khoá thật hay đề tài thật.
- Chưa có biên bản Hội đồng Khoa học ⇒ ô tương ứng là ⚪ «chưa đo được», không phải vi phạm, và không tính là đạt.

## 9. Có thể tái lập kết quả của cổng không?

**Có.**
- Chấm lại chỉ đọc (sau khi PR gộp): `python3 tools/g10_quality_gate.py --study <mã> --no-write` — in trạng thái và 18
  tiêu chí, không đổi hồ sơ.
- Băm gói tính lại được từ `release_manifest` trong `G10_checkpoint.json`: thuật toán SHA-256, 20 tệp với C1a.
- Đột biến: `python tools/kiem_dot_bien_dinh_ky.py --chi G10M-…` — chạy trên worktree tạm của HEAD rồi tự xoá.
- Test: `pytest tests/test_g10_khoa_he_dot_bien_20261208.py` (112 test, ~5 giây, không cần mạng).

## 10. Cổng đã sẵn sàng khoá chưa?

**Hệ thống: SẴN SÀNG — khoá hệ G10 (M1).** PR cặp: y khoa [#566](https://github.com/drluanbv175/medical-ebm-automation/pull/566) (head c55f6554, đã bật tự gộp — GitHub chờ check bắt buộc `ci-ok` xanh mới gộp; dự báo phá khoá 🟢) · gốc [#682](https://github.com/drluanbv175/EBM-drluanbv175/pull/682) (gộp SAU khi #566 đã gộp, theo quy trình PR cặp). Khi #566 gộp, mọi lần làm yếu một chốt G10/A12 trong sổ sẽ làm job `dot-bien-dinh-ky` ĐỎ.

**C1a: CHƯA.** Thứ tự bắt buộc theo nguyên tắc tổng (sửa đúng khâu rồi khoá, không sửa cổng sau khâu cần hoàn thiện):
1. **Gói ký A** — PI xác nhận lại G0-HUMAN-07 trên nội dung v2 (đã chuẩn bị ở `audit/KHOA-CONG-G0-HAI-DE-TAI_20261208.md`;
   hạn CAPA 20/12/2026) → máy khoá G0 v2.
2. G1 v2, G3 v2 xác nhận lại theo CAPA → khoá.
3. G2 lên `READY_FOR_IRB_SUBMISSION` (dữ kiện PI cho G2-HUMAN) · G4 lên READY.
4. Sinh lại đặc tả phân tích G6 (hết 8 lỗi AUTO-11) → `run_g10_assemble.py` lắp lại gói.
5. **Gói ký G10** (dưới đây) — PI ký trước 02/01/2027, hoặc chạy lại `check_citations.py` nếu ký sau mốc đó.

**BTM: CHƯA.** Khâu đang mở là G2. G10 chỉ được lắp sau G2 → G4 (và G5–G9 nếu mục đích phát hành không phải gói trình
Hội đồng/đăng ký).

---

## Gói ký G10 — C1a (chuẩn bị sẵn; trình khi bộ chấm báo READY_FOR_G10_PI_RELEASE_APPROVAL)

1. **Câu hỏi:** PI có khoá gói phát hành G10 «trình Hội đồng Đạo đức» của C1a, đúng manifest cuối, không?
2. **Căn cứ:** bộ chấm G10 18/18; manifest SHA-256 của gói lắp lại sau bước 4 ở §10; biên nhận A12 còn hạn.
3. **Lựa chọn:**
   - (a) ký;
   - (b) hoãn tới khi Hội đồng Khoa học họp xong — để có ô 8 nguyên tắc đo được;
   - (c) không ký, quay về khâu có lỗi.
4. **Khuyến nghị:** (a) khi và chỉ khi bộ chấm báo READY trên đúng gói đã rà.
5. **Hệ quả:** G10 = PASS_G10_RELEASE_PACKAGE_LOCKED. Mọi sửa sau đó phải mở phiên bản mới qua CAPA (P-13).
6. **Đảo ngược / chi phí:** không xoá được chữ ký; muốn đổi thì mở v2 qua `so_khoa.py mo` → lắp lại → ký lại.
7. **Hạn:** trước 02/01/2027 (hạn biên nhận rút bài A12); ký sau mốc đó ⇒ chạy lại `check_citations.py` trước.
8. **Lệnh ghi** (PI tự chạy, agent KHÔNG chạy):

```
python3 tools/approve_gate.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G10 --artifact exports/hai-long-benh-nhan-C1a-BVQY175/G10_checkpoint.json --reviewer-role PI
```

Cần bác sĩ kiểm chứng.
