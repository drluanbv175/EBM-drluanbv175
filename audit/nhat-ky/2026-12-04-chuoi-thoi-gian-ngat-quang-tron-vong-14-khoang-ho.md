# 04/12/2026 — Chuỗi thời gian ngắt quãng: kịch bản trọn vòng lộ mười bốn khoảng hở từ cỡ mẫu G3 tới bản thảo G7 và gói G10

**Bối cảnh.** Bác sĩ (04/12/2026, nguyên văn): «Thực hiện nâng cấp hệ thống tốt nhất theo đề xuất». Việc (c) của đề
xuất: thêm biến thể chuỗi thời gian ngắt quãng (interrupted time series, ITS) và chạy kịch bản trọn vòng
`thuan_tap_its` (id CI `cohort_its`) trên gia-lap-16. Kịch bản: chương trình chuẩn hoá kiểm soát tăng huyết áp tại
phòng khám ngoại trú, 24 + 24 tháng từ hồ sơ điện tử, kết cục là tỷ lệ kiểm soát huyết áp hằng tháng; nguồn mô phỏng
theo Jaffe 2013 (PMID 23989679). Phương pháp: hồi quy phân đoạn (Bernal 2017, PMID 27283160), sai số AR(1), REML, bậc
tự do Satterthwaite (Turner 2021, PMID 34454418). Nền tảng xây trước ở repo y khoa: bộ tính G3 (dcf6acf0), bộ máy G6
hồi quy phân đoạn + kiểm chéo R nlme/emmeans + SPSS MIXED (103ddb0c), kịch bản (8915af55).

## Khoảng hở 1 — G3 coi điểm thời gian như người (bù bỏ cuộc 20%)

- **Triệu chứng:** A4 in «Tỷ lệ bỏ cuộc 20% [CẦN BÁC SĨ XÁC NHẬN]», «40 người mỗi nhóm», cổng G3-AUTO-08 đòi nguồn tỷ
  lệ bỏ cuộc — với một chuỗi tổng hợp không có người nào bỏ cuộc khỏi một tháng.
- **Nguyên nhân gốc:** `run_g3_auto` chỉ biết đơn vị «người»; biến thể khai `don_vi: diem_thoi_gian` mà A4/checkpoint
  /cổng không đọc.
- **Vá (8915af55):** A4 đếm điểm trước/sau, «bỏ cuộc: không áp dụng», đòi xác nhận σ và ρ của chuỗi; checkpoint
  `dropout: None` + `dropout_khong_ap_dung`; G3-AUTO-08 miễn nguồn bỏ cuộc khi biến thể ITS đã áp; G3-AUTO-09 dùng
  `so_nhom` của bộ tính (cũng đúng cho thiết kế một nhóm). Đề cương nộp: «Chuỗi cần tối thiểu N điểm thời gian».

## Khoảng hở 2 — G4-AUTO-16 so nhãn §18 với văn bản đã chuẩn hoá văn phong

- **Triệu chứng:** SAP có đủ mục §18 nhưng G4-AUTO-16 báo thiếu nhãn.
- **Nguyên nhân gốc:** `clean_generated_prose` đổi «—» trong nhãn; cổng so nhãn nguyên văn của sổ biến thể.
- **Vá (28ea5771):** so với CẢ dạng đã chuẩn hoá (`bien_the_thiet_ke._dang_nhan_sap`) — sửa luôn cho MR/scoping.

## Khoảng hở 3 — định nghĩa thay thế gắn `outcome_type` cho phân tích đặc thù

- **Triệu chứng:** G6 DRAFT, rồi G6.5 sập `KeyError: 'its_muc'`.
- **Nguyên nhân gốc:** `dinh_nghia_thay_the.phan_tich_g6` thêm `outcome_type` vào tham số lượt `chuoi_thoi_gian`;
  `chay_sap_g6` thấy khoá thừa nên từ chối CẢ bộ đặc tả.
- **Vá (faf8db95):** phân tích đặc thù chỉ nhận mục định nghĩa thay thế cùng kiểu (liên tục ↔ chuỗi thời gian), không
  gắn `outcome_type`. Đột biến KC-ITS-DTT-DAC-THU, -CUNG-KIEU.

## Khoảng hở 4 — A7/script còn ô «[xem SAP §5]» cho hiệp biến

- **Triệu chứng:** G6-AUTO-07 đếm ô tham số khuôn ⇒ G6 DRAFT_NEEDS_HUMAN_PARAMETERS.
- **Nguyên nhân gốc:** `_nhan_hiep_bien` không biết mô hình ITS không có hiệp biến (đơn vị phân tích là điểm thời gian).
- **Vá (4d6135f0):** nhãn «Không áp dụng — hồi quy phân đoạn trên chuỗi tổng hợp» cho Covariates; bảng A7 ghi kết cục
  «giá trị tổng hợp của chuỗi tại mỗi thời điểm». Đột biến KC-ITS-G6-HIEP-BIEN, -A7-HIEP-BIEN, -A7-KET-CUC.

## Khoảng hở 5 — SAP §7 cam kết «kiểm định tương tác» không thực hiện được

- **Triệu chứng:** K17 STROBE 7 đòi «biến điều chỉnh tác động» ở đề cương nộp.
- **Nguyên nhân gốc:** khuôn §7 luôn in «Mô hình với interaction term»; bộ máy G6 `chuoi_thoi_gian` khớp đúng một chuỗi.
- **Vá:** khoá `tuong_tac_sap7` của biến thể ITS + `bien_the_thiet_ke.tuong_tac_sap7()` → `run_g4_auto` §7. Đột biến
  KC-ITS-SAP7-TUONG-TAC, KC-ITS-BT-TUONG-TAC.

## Khoảng hở 6 — K17/K18 không nhận từ ngữ của ITS

- **Triệu chứng:** STROBE 3 (mục tiêu «Ước lượng …»), 4 (tên thiết kế), 10 (cỡ mẫu cuối) báo thiếu.
- **Nguyên nhân gốc:** biểu thức chỉ biết «Ước tính», ba thiết kế quan sát cổ điển và đơn vị người/hồ sơ.
- **Vá:** thêm «Ước lượng», «chuỗi thời gian ngắt quãng|interrupted time series», «điểm thời gian» ở
  `kiem_chuan_de_cuong_theo_muc`, `tieu_chi_chuan_de_cuong`, `tieu_chi_ban_thao`. Năm đột biến KC-ITS-K17-*,
  KC-ITS-THIET-KE-QS.

## Khoảng hở 7 — Vancouver bỏ mã bài của bài đăng trước số

- **Triệu chứng:** K13 «thiếu trang/mã bài «:e2624169» theo PubMed».
- **Nguyên nhân gốc:** `_vancouver` chỉ ghi trang khi có tập; bài online-first có e-locator mà chưa có tập.
- **Vá:** NLM «năm:mã bài». Đột biến KC-ITS-VANCOUVER-MA-BAI.

## Khoảng hở 8 — G10 in «Yếu tố nhiễu: [CẦN BỔ SUNG]» cho ITS

- **Triệu chứng:** lượt trọn vòng 4 — G10 dừng `DRAFT_ASSEMBLED_NEEDS_COMPLETION`; G10-AUTO-09 (ô khuôn còn trống) và
  AUTO-06 REVIEW.
- **Nguyên nhân gốc:** `quyet_dinh_da_chot._theo_thiet_ke` rút yếu tố nhiễu từ ma trận G3 của mã chuỗi `cohort`; đơn vị
  phân tích của ITS là điểm thời gian, không có hiệp biến cá thể ⇒ không có gì để rút.
- **Vá (96d77f1e):** khoá `nhieu_g10` của biến thể ITS (kiểm soát nhiễu bằng thiết kế: xu hướng nền trước can thiệp,
  sự kiện đồng thời, thay đổi cách đo) + `bien_the_thiet_ke.nhieu_g10()`; `_theo_thiet_ke` đặt nó TRƯỚC mã chuỗi (`dat`
  giữ giá trị đầu tiên). Đột biến KC-ITS-QD-NHIEU, KC-ITS-BT-NHIEU.

## Khoảng hở 9 — trích dẫn nhiều PMID trong một ngoặc / ngoặc lồng

- **Triệu chứng:** G10-AUTO-11 REVIEW, trục `trich_dan_tong_quan` LỆCH MỀM — đề cương nộp đánh số [13] trước [12];
  câu phương pháp ITS mất Turner 2021.
- **Nguyên nhân gốc:** `TrichDan.thay` xử lý ngoặc TRONG CÙNG trước ⇒ «(Turner 2021, PMID a (… Bernal 2017, PMID b))»
  cho Bernal số nhỏ hơn dù đứng sau; PMID sau «;» trong cùng ngoặc nằm ở phần đuôi và bị bỏ. Nguồn bộ tính ITS
  (`co_mau_bien_the.NGUON_BO_TINH`) tự có ngoặc nên bị bọc thành ngoặc lồng.
- **Vá (96d77f1e):** đánh số theo thứ tự đọc trước khi thay; gộp mọi PMID của ngoặc thành «[k, m]»; nguồn bộ tính
  không lồng ngoặc. Đột biến KC-ITS-TD-THU-TU-DOC, KC-ITS-TD-NHIEU-PMID, KC-ITS-NGUON-LONG.

## Khoảng hở 10 — G6 kiểm hình ITS theo danh mục thuần tập

- **Triệu chứng:** «Biểu đồ G6: thiếu bắt buộc: ['forest_uoc_luong']» dù đã vẽ 4 hình chuỗi thời gian.
- **Nguyên nhân gốc:** `hinh_g6.sinh` chọn danh mục theo mã chuỗi `cohort` (đòi forest ước lượng thô/hiệu chỉnh — ITS
  không có); `ve_bieu_do.HINH` không biết loại `chuoi_thoi_gian` nên `kiem_thu_muc` bỏ qua hình đã vẽ.
- **Vá:** loại hình `chuoi_thoi_gian` + lệnh dòng lệnh `bieu_do_bao_cao.py chuoi-thoi-gian` (β̂ từ đúng hàm phân tích
  G6, cùng luật từ chối; danh mục đòi mỗi hình là một lệnh thật); danh mục thiết kế `its` (bắt buộc sơ đồ luồng + chuỗi
  thời gian — Bernal 2017, PMID 27283160); mẫu sơ đồ luồng trùng thuần tập; khoá `thiet_ke_hinh` của biến thể,
  `hinh_g6` chọn danh mục theo biến thể trước mã chuỗi. Đột biến KC-ITS-HINH-DANH-MUC, -MAU-LUONG, -BT, -G6-CHON,
  -CLI-HE-SO.

## Khoảng hở 11 — Hình 2 của đề cương thống nhất G10 là «Kaplan-Meier/forest plot HR»

- **Triệu chứng:** «Danh mục bảng và hình chuẩn xuất bản» của ITS ghi Hình 2 theo khuôn thuần tập, lệch với hình G6 và
  bản thảo G7.
- **Nguyên nhân gốc:** `run_g10_assemble.build_display_items` chỉ đọc `skill_standards.hinh_theo_thiet_ke(mã chuỗi)`.
- **Vá:** khoá `hinh_2_g10` của biến thể ITS (chuỗi quan sát + hồi quy phân đoạn + phản thực, mốc can thiệp, thay đổi
  mức/độ dốc kèm KTC 95%) đi trước khuôn mã chuỗi. Đột biến KC-ITS-HINH-G10.

## Khoảng hở 12 — bản thảo G7 của ITS viết theo khuôn thuần tập người

- **Triệu chứng:** lượt trọn vòng 5 qua G10 nhưng `kiem_gia_lap_16 --kich-ban cohort_its` đỏ ở K18 — STROBE 6a «cách
  theo dõi», 12d «xử lý mất theo dõi», 14c «thời gian theo dõi», 15 «số biến cố hoặc chỉ số tóm tắt theo thời gian»;
  G1 và các khâu sau (G7/G8/G9/G10) gọi thiết kế «Nghiên cứu Đoàn hệ (Cohort)»; §5 in «N = 40 (bao gồm bù thất lạc
  chưa có thông tin) … Cần 40 người tham gia»; §1 Tuyển chọn «48 người được đưa vào phân tích» cho 48 tháng.
- **Nguyên nhân gốc:** G1 lấy nhãn thiết kế từ mã chuỗi (`nhan_thiet_ke_theo_muc_tieu`); G7 chỉ biết đơn vị người, không
  đọc `bien_the_co_mau` của G3; khối kết quả ITS (`_khoi_dac_thu_g6`) không in số điểm trước/sau và độ dốc từng giai
  đoạn dù tóm tắt G6 có; mẫu K18 STROBE 15 của thuần tập chỉ nhận số biến cố.
- **Vá:** khoá `nhan_thiet_ke` và `ban_thao_g7` (cách theo dõi, xử lý mất theo dõi) của biến thể ITS; G1
  `_ap_chuan_bao_cao_de_tai` dùng nhãn của biến thể; trục TK-01 không đòi «có phân tích» khi nhãn là của biến thể; G7 in
  «Cách theo dõi», «Xử lý mất theo dõi», «Thời gian theo dõi của chuỗi», «Chỉ số tóm tắt theo thời gian» (số chép
  nguyên văn tóm tắt G6), cỡ mẫu và sổ tuyển chọn đếm điểm thời gian (`don_vi_diem_g3`); K18 STROBE 15 thuần tập nhận
  «chỉ số tóm tắt theo thời gian» khi có số ngay sau cụm. 13 đột biến KC-ITS-G1-NHAN, -BT-NHAN, -TK01-NHAN-BT,
  -G7-THEO-DOI, -G7-MAT-THEO-DOI, -BT-BAN-THAO, -G7-TG-THEO-DOI, -G7-CHI-SO-TT, -K18-15-CHI-SO, -G7-CO-MAU,
  -G7-DON-VI-G3, -G7-DON-VI-N, -G7-TUYEN-CHON.

## Khoảng hở 13 — Bảng 1 của ITS toàn «chưa có thông tin»

- **Triệu chứng:** «Bảng 1. Đặc điểm nền người tham gia (N = 48 — G6)», mọi ô «chưa có thông tin», kể cả hàng
  `thang_thu` (chỉ số thứ tự tháng) và `sau_can_thiep` (biến chia giai đoạn).
- **Nguyên nhân gốc:** `phan_tich_thiet_ke_dac_thu.bang1_dac_thu` không nhận loại `chuoi_thoi_gian` ⇒ tóm tắt G6 không có
  `table1` ⇒ G7 chỉ còn khung dựng từ từ điển G5.
- **Vá:** Bảng 1 theo giai đoạn (cột `sau_can_thiep` của đặc tả G6); bỏ cột thời điểm và kết cục chính (so hai giai đoạn
  của kết cục là hồi quy phân đoạn ở Bảng 2 — trung bình thô đặt cạnh dễ bị đọc như hiệu quả); không kiểm định (so
  trung bình hai giai đoạn bỏ qua xu hướng nền và tự tương quan — Bernal 2017, PMID 27283160). G7 đặt tên giai đoạn từ
  từ điển G5, «Số điểm thời gian theo nhóm», tiêu đề «Bảng 1. Đặc điểm của chuỗi theo giai đoạn (N = … điểm thời
  gian)». 9 đột biến KC-ITS-BANG1-LOAI, -NHOM, -BO, -KHONG-KD, -NHAN-KD, KC-ITS-G7-NHAN-GIAI-DOAN, -DV-NHOM,
  -TIEU-DE-BANG1, -TIEU-DE-BANG1-KHUNG.

## Khoảng hở 14 — (lộ trên CI) mốc sinh checkpoint G3 là lúc GHI, không phải lúc ĐỌC thượng nguồn

- **Triệu chứng:** CI PR y khoa #510 (head 633290e8) đỏ ở `gia-lap (cohort_its)`: «⛔ cohort_its G10 = BLOCKED
  ['G10-AUTO-03', 'G10-HUMAN-05']» — `run_g10_assemble` mã 3 «chạy lại mọi cổng stale trước G10». Trên Mac lượt 6
  PASS vì G3 chỉ mới hơn G2 100,9 s (< dung sai cùng đợt 120 s).
- **Nguyên nhân gốc (đo):** bộ giả lập chạy lại G3 sau khi G2 ký (G3 đọc design_code của G2). G3 của ITS mô phỏng
  REML-AR(1) cho N chính + 9 ô bảng độ nhạy — riêng bảng độ nhạy 86 s trên Mac, ô lực 90 % × hiệu ứng 0,8 tìm tới
  186 điểm sau mất 37 s; máy CI chậm ≈ 2,2 lần — rồi mới ghi checkpoint. `pipeline_freshness` coi mtime checkpoint
  là lúc cổng «đọc» thượng nguồn (ngầm giả định bộ sinh chạy tức thì) ⇒ G2 — phụ thuộc HAI CHIỀU G2↔G3 vì nhúng N
  của G3 — bị báo cũ dù G3 đọc G2 sau khi G2 ký. Mốc cuối lượt còn sai theo chiều nguy hiểm: thượng nguồn đổi TRONG
  lúc bộ sinh chạy trông như đã được đọc. Nhớ đệm mô phỏng không cứu được (59/67 lượt mô phỏng là duy nhất).
- **Vá (424b13e3):** `pipeline_freshness.ghi_checkpoint_moc_doc_dau_vao` — checkpoint mang mtime = lúc bộ sinh bắt
  đầu đọc thượng nguồn (mốc ở tương lai ⇒ giữ mtime lúc ghi); `run_g3_auto` lấy mốc ngay sau `parse_args`. Không nới
  `SAME_RUN_TOLERANCE_S`, không miễn trừ. `tests/test_g3_moc_doc_dau_vao_20261205.py` 4 ca (gồm đối chứng tái hiện
  «G2 cũ vì G3» và ca thượng nguồn đổi trong lúc G3 chạy); 4 đột biến KC-G3-MOC-DOC-UTIME, -TUONG-LAI, -GHI, -LUC.

## Dạy agent

`phan-tich-thong-ke` (bản gốc + bản trong repo y khoa, manifest sinh lại): danh mục hình `its` và lệnh
`bieu_do_bao_cao.py chuoi-thoi-gian`.

## Nội dung kịch bản (không phải lỗi hệ thống)

Tên nguồn sai lệch nêu loại (STROBE 9), mã ICD-10 I10 ở kết cục/mẫu số (RECORD 7.1), «Không áp dụng —» cho nhóm nhỏ
(phủ định bộ kiểm nhận), bỏ «phần lớn» không nguồn (K15); neo «định nghĩa thay thế» của bảng đối chiếu sai lệch ↔ SAP
trỏ DÒNG SAP §9 (không phải cụm trơn ở §8). Đột biến KC-ITS-KB-*, KC-ITS-NEO-DNTT.

## Kiểm hồi quy

- Đo 05/12/2026, lượt trọn vòng 6 ngoại tuyến như CI (`USE_MOCK_SOURCES=true GIA_LAP_A12_CHI_KHO=1`): G0→G10 PASS
  (`PASS_G10_RELEASE_PACKAGE_LOCKED`), 0 ô lỗi máy, đề cương nộp mã 0 (K1–K7, 15 trích dẫn), biểu đồ G6 5/5, trục
  xuyên cổng sau G10 26/26 khớp; ô G7 «chưa có hồ sơ» 24 → 4. Lượt trực tuyến 5 (trước vá 12–13) cũng PASS G10.
- `tools/kiem_gia_lap_16.py --kich-ban cohort_its` (repo y khoa) mã 0.
- `tests/test_its_gia_lap_20261204.py` 72 ca; bộ test liên quan 1935 + 1682 + 752 đạt theo từng đợt vá; sổ đột biến
  định kỳ 358 mục, 100 mục KC-ITS-* — mọi mục mới bị bắt.
- Lượt 6 lộ thêm một lỗi trình bày nhỏ (§5/Bàn luận «…thiết kế này., N = 40…» khi mô tả bộ tính kết thúc bằng dấu
  chấm) — vá `bo_cham_cuoi_g7`, 3 đột biến KC-ITS-G7-CHAM-CUOI*.
- Sau khoảng hở 14: lượt trọn vòng 7 ngoại tuyến PASS G10, G3 − G2 = 16,5 s (lượt 6: 100,9 s) — cặp «thượng nguồn
  mới hơn» duy nhất, `find_stale_gates` rỗng; `kiem_gia_lap_16 --kich-ban cohort_its` mã 0; bộ liên quan 675 đạt;
  sổ đột biến 362 mục.
- PR y khoa: drluanbv175/medical-ebm-automation#510.

**Bẫy cho lần sau:** biến thể thiết kế chạy trên mã chuỗi của thiết kế khác (ITS trên `cohort`) thì MỌI khâu đọc mã
chuỗi (nhãn G1, đơn vị G3/G7, Bảng 1 G6, danh mục hình, Hình 2 G10, yếu tố nhiễu G10) phải hỏi biến thể trước — tra
`bien_the_thiet_ke.tra(meta)` trước khi rơi về khuôn của mã chuỗi.

**Bẫy thứ hai:** bộ sinh cổng chạy LÂU (mô phỏng, tải mạng) phải ghi checkpoint bằng mốc ĐỌC đầu vào
(`ghi_checkpoint_moc_doc_dau_vao`) — mốc cuối lượt làm cặp phụ thuộc hai chiều G2↔G3 «cũ» giả trên máy chậm và che
thượng nguồn đổi giữa lượt. Lượt Mac PASS sát ngưỡng (100,9/120 s) không phải bằng chứng CI sẽ PASS — soát khoảng
cách mtime các cặp phụ thuộc sau mỗi lượt trọn vòng.
