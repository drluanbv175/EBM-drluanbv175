# Hoàn thiện và khoá HỆ cổng G7 — viết bản thảo (08/12/2026)

> Phạm vi: khoá **hệ** cổng G7 (bộ chấm `tools/g7_quality_gate.py` hợp đồng `G7-2026.2` + guardrail liêm chính `guardrail_g7`
> trong `tools/run_g7_auto.py`). Khoá G7 **từng đề tài** chưa áp dụng được: chưa đề tài thật nào có dữ liệu khoá ở G5 hay
> phân tích xác nhận ở G6 (đo sống bên dưới). Repo: `medical-ebm-automation`, PR
> [drluanbv175/medical-ebm-automation#567](https://github.com/drluanbv175/medical-ebm-automation/pull/567).
> Cần bác sĩ kiểm chứng.

## Tóm tắt một dòng
Sổ đột biến định kỳ trước đây chỉ có 9 mục trên bộ chấm G7 và 0 mục trên guardrail. Nay phủ mọi dòng quyết định:
**+116 đột biến (101 bộ chấm + 15 guardrail), 116/116 bị bắt** (kiểm chính thức trên HEAD: bộ chấm 110/110 gồm 9 mục cũ,
guardrail 15/15), test riêng 112 ca chạy ≈3 giây ngoại tuyến. Mã cổng không đổi một dòng. Cổng chấm thử trên hai đề tài thật
đều ra `BLOCKED` vì đúng lý do (chưa có kết quả thật), tức là cổng chặn đúng.

## 1. Mục tiêu của cổng G7
- Sinh và chấm **bản thảo IMRAD (artifact A8)** chỉ từ **kết quả THẬT**: G5 đã khoá dữ liệu + G6 đã xác nhận phân tích +
  đầu ra G6 sau thời điểm khoá, N khớp bản thảo (G7-AUTO-03).
- Bám **đúng chuẩn báo cáo theo thiết kế** đã chốt ở G1 (bảng K18 `tools/tieu_chi_ban_thao.py`): CONSORT 2025, CONSORT NI
  2012, CONSORT-SW 2018, STROBE 2007, STROBE-MR 2021, RECORD 2015, STARD 2015, TRIPOD+AI 2024, TREND 2004, CARE 2013,
  COREQ 2007, SRQR 2014, CHEERS 2022, PRISMA 2020, SPIRIT 2025/PRISMA-P 2015 cho bài giao thức.
- Không «spin» ở Tóm tắt/Kết luận (G7-AUTO-10), §5 đủ mọi phân tích độ nhạy SAP cam kết (G7-AUTO-08), không khẳng định
  việc cổng trước chưa có bằng chứng (G7-AUTO-06), trích dẫn đã kiểm chứng A12 (G7-AUTO-07), không ô trống (G7-AUTO-05).
- Liêm chính (G7-AUTO-00 = guardrail): không PII, không số đăng ký tự bịa, không tự nhận LOCKED, giữ nhãn DRAFT khi chưa có
  kết quả thật, không gõ cứng ước lượng hiệu ứng, có câu «Cần bác sĩ kiểm chứng».
- Phần người (G7-HUMAN-01…05): tiêu đề + tác giả, khai báo ICMJE, tạp chí đích, tác giả đọc lại **đúng** toàn văn hiện tại
  (gắn dấu vân tay bản thảo), vai trò + thời điểm chốt.
- G7 **không** thuộc 6 cổng cứng ký sổ cái (đo sống `gate_contract._GATE_REQUIRED_STAKEHOLDERS` = G2, G4, G5, G8, G9, G10).
  Lên `PASS_G7_CONFIRMED` khi 12 tiêu chí máy PASS và 5 xác nhận người đủ ở `study_meta.json → gate_params.G7`.

## 2. Đầu ra cổng đã tạo
| Đầu ra | Nội dung |
|---|---|
| `tests/test_g7_khoa_he_dot_bien_20261208.py` | 112 test nhắm từng dòng quyết định: tiện ích nền, tiền đề sống, đối chiếu G6, §5 độ nhạy, ô chờ, α, spin, 17 tiêu chí, kết luận, `evaluate_study`, guardrail R1–R7 |
| `config/dot_bien_dinh_ky.json` | +101 mục `G7M-*` và +15 mục `G7GR-*` (chỉ chèn thêm; sổ 1433 mục sau khi gộp nhánh gốc, không trùng mã) |
| PR #567 (3 commit: `5f0eab0e`, `bff0fd49`, gộp `524a2830`) | đẩy lên `claude/khoa-he-g7-20261208`, nền `feat/r1-1-2-design-gap-remediation` |
| Đề tài | **không** sinh đầu ra G7 nào — đúng, vì chưa có dữ liệu thật |

## 3. Đầu ra có đáp ứng mục tiêu nghiên cứu không?
- **Mức hệ — có.** Mục tiêu của khoá hệ là: không ai (người hay máy) nới được một luật của G7 mà CI không đỏ. Mỗi dòng sinh
  quyết định PASS/REVIEW/BLOCK của 17 tiêu chí, phần kết luận, `evaluate_study` và 6 luật lỗi của guardrail đều có một
  đột biến trong sổ; đột biến nào sống thì CI đột biến định kỳ đỏ.
- **Mức đề tài — chưa áp dụng.** C1a: G5 = `DRAFT_READY_NEEDS_REAL_DATA`, G6 = `BLOCKED`. BTM: G5 = `BLOCKED`, G6 = `BLOCKED`.
  Cả hai không có tệp `G7_*` nào, không có `DATA_LOCK_manifest.json`, không có `G6_analysis_summary.json`.

## 4. Bằng chứng chứng minh đầu ra đúng
1. **Kiểm chính thức** `tools/kiem_dot_bien_dinh_ky.py --chi <110 mã>` trên HEAD `5f0eab0e`: «KẾT: mọi đột biến bị bắt», mã 0
   (21 phút 48 giây khi máy tải ~70–100).
2. **Chạy thử guardrail** (bản sao riêng, phục hồi nguyên byte): 15/15 `G7GR-*` bị bắt; đối chứng `G7GR-NOOP` sống (chứng tỏ
   phép thử không đỏ vô cớ). Kiểm chính thức 15 mã trên HEAD `524a2830`: «KẾT: mọi đột biến bị bắt», mã 0. CI
   `dot-bien-dinh-ky.yml` (4 mảnh) của PR đo lại toàn sổ.
3. **Test**: 112/112 qua trong ≈3 giây, không mạng, không ghi vào `exports/` thật.
4. **Mọi `cu` của G7 còn khớp đúng 1 chỗ** sau khi gộp #563/#564 (kiểm bằng script, 0 lệch).
5. **Cổng chấm sống hai đề tài** (`g7_quality_gate.py --no-write`): cả hai `BLOCKED`, chặn ở G7-AUTO-00 (guardrail chưa sạch vì
  chưa có bản thảo hợp lệ), G7-AUTO-03 (không có kết quả thật), G7-AUTO-04 (chưa có IMRAD), G7-AUTO-08 (§5 chưa có);
  G7-AUTO-10 báo ⚪ «chưa đo được» thay vì xanh giả.
6. **Chốt trước commit**: quét bí mật/PII xanh (dãy số giả trong test có nhãn `bimat-mien`), bất biến `newline="\n"`, ruff,
  hướng dẫn agent 64/64, dự báo phá khoá 🟢 «không chạm cổng nào đang khoá».

## 5. Nguy cơ, sai lệch hoặc thiếu sót chưa xử lý
- **Đột biến chứng minh test bắt được thay đổi ở từng dòng đã liệt kê**, không chứng minh bộ tiêu chí đủ về mặt khoa học.
  Độ đủ của nội dung chuẩn dựa vào bảng K18 trích nguyên văn chuẩn gốc (đã có từ các vòng trước); vòng này không sửa K18.
- **G7 chưa từng chấm một bản thảo thật**; mọi phép thử dùng fixture tổng hợp. Bản thảo thật đầu tiên là lần đo thực địa
  đầu tiên — nếu lộ lỗi, xử lý bằng CAPA theo P-13, không vá tại chỗ.
- **G7-HUMAN-04** gắn dấu vân tay bản thảo nên phát hiện được «xác nhận cho bản cũ», nhưng lời xác nhận của người không có
  chữ ký mật mã (G7 không phải cổng ký). Đây là thiết kế của hợp đồng, không phải lỗ hổng mới.
- **R6** của guardrail chỉ cảnh báo (không chặn) nên không đưa vào sổ đột biến.
- **Xung đột sổ chung**: các phiên khoá hệ G1–G6, G8–G10 cùng nối vào `config/dot_bien_dinh_ky.json`; lần gộp này tự hoà
  được. Nếu PR khác gộp trước, gộp nhánh gốc vào và giữ cả hai khối.

## 6. Nếu nghiên cứu tiếp tục với đầu ra hiện tại
- Không phát sinh vấn đề cho đề tài: cổng **fail-closed**. Ai cố viết bản thảo C1a/BTM lúc này sẽ bị chặn ở G7-AUTO-03 cho tới
  khi G5 khoá dữ liệu thật và G6 xác nhận phân tích.
- Nếu ai đó gõ tay ước lượng kiểu «HR 0,64; 95%CI…» khi chưa có kết quả thật, R5 chặn (đột biến `G7GR-R5-*` bảo đảm luật này
  không bị nới, kể cả dấu phẩy thập phân kiểu Việt).

## 7. Thay đổi có ảnh hưởng tới cổng khác không?
- **Không đổi mã cổng nào**: chỉ thêm 1 tệp test + 116 mục sổ đột biến.
- CI đột biến định kỳ dài thêm khoảng 116 × ~3 giây chia cho 4 shard.
- G8 (bình duyệt) và G10 (đóng gói) tiêu thụ đầu ra G7; hành vi của chúng không đổi.

## 8. Có vi phạm tiêu chuẩn, quy định hoặc đạo đức không?
Không. Không ký, không ghi sổ cái, không đụng khoá; không đổi `decision`/`gradeLevel`; không nội dung y khoa; fixture tổng
hợp, không PII (chốt quét xanh). Cổng tiếp tục giữ các yêu cầu ICMJE (khai báo, tiêu chí tác giả), chuẩn báo cáo theo thiết
kế và chống spin.

## 9. Có tái lập được kết quả của cổng không?
Có — tất định, ngoại tuyến, trong `medical-ebm-automation/`:
```bash
python -B -m pytest -q tests/test_g7_khoa_he_dot_bien_20261208.py
```
```bash
python -B tools/kiem_dot_bien_dinh_ky.py --chi "$(python -c "import json;print(','.join(i['ma'] for i in json.load(open('config/dot_bien_dinh_ky.json'))['dot_bien'] if i['ma'].startswith(('G7M-','G7GR-'))))")"
```
```bash
python tools/g7_quality_gate.py --study hai-long-benh-nhan-C1a-BVQY175 --no-write
```

## 10. Cổng đã sẵn sàng khoá chưa?
- **Hệ G7: sẵn sàng khoá** — mọi dòng quyết định đã có đột biến bị bắt; khoá có hiệu lực khi PR #567 xanh CI và gộp vào
  nhánh gốc (PR hệ thống, không mang nội dung y khoa ⇒ tự gộp theo luật §0.5).
- **G7 từng đề tài: chưa đến lượt** — mở khi G5 khoá dữ liệu thật và G6 xác nhận; khi đó chạy `run_g7_auto.py`, chấm G7,
  tác giả xác nhận HUMAN-01…05 ở `gate_params.G7`, rồi khoá phiên bản bằng `so_khoa.py` (P-13).

## Thi hành khoá (08/12/2026, theo lời bác sĩ «Với cổng đạt yêu cầu hãy khoá cổng giúp tôi»)
- **Cổng đạt yêu cầu:** chỉ hệ G7. `so_khoa.py chup` (chạy khô) cả hai đề tài: «sổ đã khớp — không có gì ghi» — BTM đã khoá
  G0/G1/G3 (sổ nguyên vẹn); C1a G0/G1/G3 đang mở theo CAPA-20261203-01, không cổng nào đạt sống ⇒ không có khoá đề tài mới.
- **Khoá hệ G7 = gộp PR #567** (head `524a2830`): auto-merge SQUASH đã bật lúc 12:28Z; nhánh gốc bắt buộc check `ci-ok`
  ⇒ GitHub chỉ gộp khi `ci-ok` xanh. Trụ khác đo lại: `khoa_nguyen_tac.py` 7 khoá 🔒, 0 đỏ; NTC-G7 6 nguyên tắc phủ 17/17
  tiêu chí; sổ đột biến 116/116 bắt.

## Đối chiếu phiên bản chuẩn quốc tế (08/12/2026, theo lời bác sĩ «Với cổng G7 đạt các tiêu chuẩn tốt nhất,đạt tiêu chuẩn quốc tế hãy khoá cổng giúp tôi»)
- **Chuẩn lõi đều là bản hiện hành** (tra EQUATOR 08/12): STROBE 2007 (chưa có bản lõi mới; có phần mở rộng STROBE-Equity
  2025), STARD 2015 (bản chung hiện hành; có STARD-AI, Nat Med 9/2025), CARE 2013 v1.1, CONSORT 2025, SPIRIT 2025, TRIPOD+AI
  2024, CHEERS 2022, PRISMA 2020.
- **Khoảng hở:** K17/K18 (`kiem_chuan_de_cuong_theo_muc.CHUAN_DIEU_KIEN`, `tieu_chi_ban_thao.chuan_ap_dung_ban_thao`) chưa
  có phần mở rộng AI (STARD-AI, CONSORT-AI/SPIRIT-AI) và STROBE-Equity. Một bản thảo có cấu phần AI hiện chỉ bị chấm theo
  chuẩn lõi. Hai đề tài thật không có cấu phần AI ⇒ không bị ảnh hưởng. Đã đề xuất phiên riêng: thêm điều kiện kích hoạt
  fail-closed («KHÔNG ĐO ĐƯỢC, không tính là đạt» khi chưa có bảng mục nguyên văn), kiểm `so_khoa.py du-bao` không phá khoá
  BTM, test + đột biến, dạy agent.
- **Khoá hệ G7 không chặn việc bổ sung này:** sổ đột biến canh các dòng hiện có không bị nới; thêm chuẩn mới là thêm luật
  và thêm đột biến, không sửa luật cũ.

## Thi hành chuẩn mở rộng AI/công bằng cho K17/K18 (08/12/2026, theo lời bác sĩ «Thực hiện tác vụ này tại đây: “Chuẩn mở rộng AI/công bằng cho K17/K18 (fail-closed)”»)
- **Đã giao:** `kiem_chuan_de_cuong_theo_muc.CHUAN_THEO_CAU_PHAN` nối vào `chuan_ap_dung` (K17) và qua đó vào
  `chuan_ap_dung_ban_thao` (K18). STARD-AI 2025 (diagnostic; PMID 40954311), SPIRIT-AI 2020 (rct; PMID 32908284) — bài báo
  kết quả đổi sang CONSORT-AI 2020 (PMID 32908283), bài báo giao thức giữ SPIRIT-AI; TRIPOD-LLM 2025 (mọi thiết kế; PMID
  39779929); STROBE-Equity 2025 (cắt ngang/thuần tập/bệnh–chứng; PMID 40903054).
- **Fail-closed:** lý do áp mang tiền tố «thiết kế …» ⇒ chuẩn CƠ SỞ ⇒ chưa có bảng mục nguyên văn thì `loi_k17` báo «CHƯA
  ĐO ĐƯỢC» và CHẶN đề cương; K18 ghi ⚪ chưa đo, không tính đạt.
- **Không bắt nhầm (đo trên văn bản thật):** K17 (thường và `--nop`), K17 bài báo giao thức C1a, K17 bản thảo BTM, K18
  `kiem_ban_thao_tap_chi` của hai đề tài — GIỐNG BYTE-CHO-BYTE trước/sau. Quét mọi tệp Markdown của C1a và BTM (kể cả bản
  sao lưu, `qms/luu_tru/`): 0 kích hoạt. `so_khoa.py du-bao --staged`: 🟢 không chạm cổng đang khoá.
- **Kiểm:** 53 test (`tests/test_k17_k18_chuan_mo_rong_ai_cong_bang_20261208.py`); 35 đột biến `AIEQ-*` trong sổ — kiểm chính
  thức 35/35 bị bắt; toàn sổ 1352 mục, 0 trùng mã, 0 đoạn `cu` lệch. Dạy 4 agent (gốc PR #687).
- **Phát hiện cần quyết định (không sửa trong lượt này vì là ánh xạ nguyên tắc đã duyệt):** cổng G7 KHÔNG chấm K18 —
  G7-AUTO-04 chỉ kiểm có đủ chương IMRAD, và `kiem_ban_thao_tap_chi.py` để chuẩn chưa đo của K18 ở phần ghi chú. Nghĩa là
  chuẩn báo cáo của BÀI BÁO (kể cả CONSORT-AI mới thêm) hiện không chặn ở cổng nào; ánh xạ NTC-G7-2 → AUTO-04/08 trong
  `config/nguyen_tac_cong.json` (bộ đã khoá) không thực sự kiểm K18.
