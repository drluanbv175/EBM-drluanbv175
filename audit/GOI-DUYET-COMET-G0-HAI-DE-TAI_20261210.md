# Gói duyệt — khối bộ kết cục cốt lõi (COMET) G0-HUMAN-09 · hai đề tài · 10/12/2026 (bản 3)

> Thẩm quyền: **TQ-02** (PI xác nhận cổng G0 — khối này nằm trong dấu vân tay G0). Máy đã làm xong phần tra, đánh giá, kiểm rút bài, chạy thử bộ chấm (NTD-02). Quyết định chỉ từ lời bác sĩ, gắn băm (NTD-09, NTD-11). Gói này THAY gói COMET trình 08/12 (không phải trình lặp: đối tượng đã đổi — xem mục 3). Cần bác sĩ kiểm chứng.

## 1. Câu hỏi
Duyệt nguyên văn khối COMET bản 3 dưới đây để máy chép vào `exports/<mã>/study_meta.json → gate_params.G0` (hai khoá `bo_ket_cuc_cot_loi`, `ket_cuc_quan_trong_voi_nguoi_benh`)?

| Đề tài | Băm sha256 khối bản 3 |
|---|---|
| hai-long-benh-nhan-C1a-BVQY175 | `e2af9e46f6292ad0f38bf792dfc550e1bee9c9008aa5616cdb748b21a0b4c375` |
| btm-dtd2-ngoai-tru-BVQY175 | `cf2d5b711121794da74b79158c6eef754d0d82b1d81db9cabf9392a316a62519` |

Bản máy đọc: `~/.ebm-worktrees/_banva-capa-g0-20261210/comet_v2/de_xuat_comet_v2_<mã>.json` (băm = sha256 của JSON hai khoá, `sort_keys`, phân cách `,` `:`). Sửa một chữ ⇒ băm đổi ⇒ lời duyệt hết hiệu lực.

## 2. Căn cứ
- Tiêu chí: G0-HUMAN-09 (NTC-G0-6, bác sĩ duyệt 08/12/2026) theo COMET Handbook v1.0 (Williamson 2017, PMID 28681707) — xét phạm vi bộ theo bệnh, quần thể, can thiệp, bối cảnh, loại kết cục; chất lượng phát triển theo COS-STAD.
- Tra CSDL COMET ngày 08/12/2026 (BTM: Diabetic nephropathy 2 · Chronic kidney disease 10 · Diabetes/Type 2 diabetes 21 bộ; C1a: bộ gần nhất COMET study 3096).
- Tra PubMed bổ sung ngày 10/12/2026, 5 truy vấn (COS × diabetic kidney disease; × diabetes/type 2; × patient satisfaction outpatient hospital; × patient-reported experience measures; tiêu đề COS × satisfaction/experience × outpatient/ambulatory/hospital) — đọc tiêu đề ~60 bản ghi, tóm tắt mọi bộ liên quan; tìm thêm bộ Khunti 2026 (công bố 11/2026).
- Rút bài: chuỗi 3 tầng `check_citation_retraction.py` ngày 10/12/2026 — **✅ OK cả 11 PMID** (43000582, 32124488, 42810354, 39855535, 42474376, 36272764, 32992600, 28681707, 30579710, 31908789, 41158577).
- Bộ chấm chạy thử trên bản sao trong bộ nhớ: G0-HUMAN-09 hai đề tài **REVIEW → PASS**.

### Bảng đánh giá phạm vi (COMET Handbook)
| Bộ | Bệnh/quần thể | Can thiệp | Bối cảnh | Loại kết cục | Khớp đề tài? |
|---|---|---|---|---|---|
| Poitras 2026 PREM (PMID 43000582) | mọi người bệnh | mọi | chăm sóc ban đầu | trải nghiệm (6 cấu trúc) | Không — trải nghiệm ≠ hài lòng; bệnh viện ≠ CSBĐ → C1a `co_khong_dung` (bộ gần nhất) |
| ICHOM Diabetes (PMID 32124488) | ĐTĐ típ 1+2 người lớn | mọi | chăm sóc thường quy | sức khoẻ + PROM | Không chứa chỉ số quá trình → BTM `co_khong_dung` (bộ gần nhất) |
| SCORE-IT (PMID 31908789) | ĐTĐ típ 2 | hạ glucose không phẫu thuật | thử nghiệm ngẫu nhiên | 18 kết cục/5 lĩnh vực | Không — dành cho thử nghiệm |
| Khunti 2026 (PMID 42810354) | ĐTĐ típ 2 | biến đổi tiến trình bệnh | thử nghiệm | 35 kết cục/11 lĩnh vực | Không — dành cho thử nghiệm; danh mục 35 kết cục chưa đọc toàn văn |
| SONG-CKD (PMID 39855535) | BTM trước điều trị thay thế thận | mọi | thử nghiệm | 4 kết cục sức khoẻ | Không — quần thể đã mắc BTM |
| ICHOM CKD (PMID 30579710) | BTM nguy cơ rất cao (G3a/A3+, lọc máu, ghép) | mọi | thực hành | sức khoẻ + PROM | Không — quần thể hẹp hơn |
| CHIEF (PMID 41158577) | ĐTĐ (quần thể) | — | hệ thông tin y tế | 6 chỉ số dịch tễ | Không — chỉ số cấp quần thể |
| Ardavani 2026 (PMID 42474376) | BTM | can thiệp dược sĩ | thử nghiệm | 23 kết cục | Không liên quan (không đưa vào khối) |
| Hamilton 2023 (PMID 37672919) | ĐTĐ | — | thường quy | tổng quan PRO | Chưa phải COS hoàn chỉnh |

## 3. Đổi gì so với bản trình 08/12
- **C1a — bỏ một mệnh đề SAI:** bản 08/12 ghi đề tài «đo theo khung bắt buộc của QĐ 56/QĐ-BYT 2024 để so được với chỉ số quốc gia». Đề cương thống nhất ghi bộ câu hỏi TỰ XÂY, mượn tên 5 lĩnh vực Mẫu số 2 nhưng soạn lại câu, khung chỉ để giải thích, KHÔNG so trực tiếp; QĐ 56 chỉ đặt chỉ tiêu cho cơ sở công lập, khuyến khích y tế bộ ngành.
- C1a — sửa trích PMID 32992600 cho đúng tóm tắt (thấp nhất: vệ sinh bệnh viện và quy trình khám, nhất là thời gian chờ).
- BTM — nêu đủ các bộ đã xét (SCORE-IT, Khunti 2026, SONG-CKD, ICHOM CKD, CHIEF) và vì sao lệch phạm vi; bỏ phân hạng «1A/1B» chưa đối chiếu toàn văn KDIGO, thay bằng đúng tiêu chí chỉ định đề tài dùng ở kết cục phụ 3.
- Thêm PMID vào `ten_bo`; `ngay_tra` giữ 08/12 (ngày tra CSDL COMET). Kết cục chính do PI chốt KHÔNG đổi (TQ-01).

## 4. Nội dung sẽ ghi (nguyên văn)
### hai-long-benh-nhan-C1a-BVQY175
- `ngay_tra`: 2026-12-08
- `ket_qua`: co_khong_dung
- `ten_bo`: A core outcome set of patient-reported experience measures for primary care (Poitras và cs., J Patient Rep Outcomes 2026;10(1), PMID 43000582)
- `nguon`: doi:10.1186/s41687-026-01159-1
- `ly_do_khong_dung`: Tra CSDL COMET ngày 08/12/2026 và PubMed bổ sung ngày 10/12/2026 (core outcome set × satisfaction/experience/PREM × outpatient/hospital): không có bộ kết cục cốt lõi cho HÀI LÒNG của người bệnh ngoại trú tại bệnh viện. Bộ gần nhất (Poitras 2026, COMET study 3096, Delphi theo COS-STAD) đo TRẢI NGHIỆM người bệnh ở CHĂM SÓC BAN ĐẦU với 6 cấu trúc (tiếp cận, liên tục, phối hợp, giao tiếp, toàn diện, người bệnh tham gia): khác cấu trúc đo (trải nghiệm ≠ hài lòng), khác bối cảnh (chăm sóc ban đầu ≠ khoa khám bệnh theo yêu cầu của bệnh viện), và hai cấu trúc liên tục, phối hợp không đo được trong một lần khám cắt ngang. Kết cục chính G1 (hài lòng chung, một câu Likert 5 mức) do PI chốt, giữ nguyên. Hai cấu trúc trùng nghĩa (tiếp cận; giao tiếp) có lĩnh vực tương ứng trong bộ câu hỏi của đề tài (khả năng tiếp cận; thái độ ứng xử của nhân viên y tế) — dùng để đối chiếu khi bàn luận.
- `ket_cuc_quan_trong_voi_nguoi_benh`: Hài lòng là kết cục do chính người bệnh báo cáo về dịch vụ họ trực tiếp trải qua (thủ tục, thời gian chờ, giao tiếp, cơ sở vật chất). Tổng quan hệ thống 35 nghiên cứu ở bệnh viện hạng ba Trung Quốc (Li và cs. 2020, PMID 32992600) ghi người bệnh ngoại trú hài lòng thấp nhất với vệ sinh bệnh viện và quy trình khám, nhất là thời gian chờ — các lĩnh vực đề tài đo và cơ sở có thể cải tiến.

### btm-dtd2-ngoai-tru-BVQY175
- `ngay_tra`: 2026-12-08
- `ket_qua`: co_khong_dung
- `ten_bo`: ICHOM Diabetes Standard Set — A standard set of person-centred outcomes for diabetes mellitus (Nano và cs., Diabet Med 2020;37(12):2009-18, PMID 32124488)
- `nguon`: doi:10.1111/dme.14286
- `ly_do_khong_dung`: Tra CSDL COMET ngày 08/12/2026 (Diabetic nephropathy 2 · Chronic kidney disease 10 · Diabetes/Type 2 diabetes 21 bộ) và PubMed bổ sung ngày 10/12/2026: không bộ nào chứa kết cục chính của đề tài. Bộ gần nhất là ICHOM Diabetes (Nano 2020): kết cục sức khoẻ (kiểm soát đường huyết, biến cố cấp, biến chứng mạn, sử dụng dịch vụ, sống còn) và PROM, đo thường quy từ hồ sơ. Các bộ khác lệch phạm vi: SCORE-IT (PMID 31908789) và bộ biến đổi tiến trình ĐTĐ típ 2 (Khunti 2026, PMID 42810354) dành cho THỬ NGHIỆM can thiệp; SONG-CKD (PMID 39855535) cho thử nghiệm ở người ĐÃ mắc bệnh thận mạn, trước điều trị thay thế thận; ICHOM CKD (PMID 30579710) cho bệnh thận mạn nguy cơ rất cao (từ G3a/A3, gồm lọc máu, ghép thận); CHIEF (PMID 41158577) là chỉ số dịch tễ cấp quần thể. Đề tài là nghiên cứu quan sát hồi cứu, mô tả cắt ngang có phân tích; kết cục chính là CHỈ SỐ QUÁ TRÌNH chăm sóc (được xét nghiệm đủ UACR + creatinin trong 12 tháng theo ADA 2026 mục 11 và KDIGO 2024), không phải kết cục sức khoẻ; PI đã chốt, giữ nguyên. Kết cục phụ 1 (tỷ lệ BTM theo KDIGO 2024) tương ứng nhóm biến chứng mạn của ICHOM Diabetes và miền chức năng thận của SONG-CKD.
- `ket_cuc_quan_trong_voi_nguoi_benh`: Không được xét nghiệm UACR + creatinin thì bệnh thận mạn không được phát hiện, và người bệnh không được xét điều trị bảo vệ thận theo tiêu chí chỉ định KDIGO 2022 (PMID 36272764) mà đề tài dùng ở kết cục phụ 3 (ACEi/ARB khi có tăng huyết áp và albumin niệu; SGLT2i khi có BTM và eGFR từ 20) — nhằm làm chậm tiến triển bệnh thận và giảm biến cố tim mạch, là kết cục người bệnh quan tâm (chức năng thận, tử vong, bệnh tim mạch là ba trong bốn kết cục cốt lõi của SONG-CKD).

## 5. Lựa chọn
- **A — Duyệt cả hai** (khuyến nghị).
- B — Duyệt một đề tài (nêu mã).
- C — Sửa: bác sĩ đọc chữ cần đổi; máy sửa, tính băm mới, trình lại đúng phần đổi.
- D — Không: G0-HUMAN-09 giữ REVIEW ⇒ G0 hai đề tài không khoá lại được; G1, G3 đứng chờ.
- E — Hoãn: giữ nguyên hiện trạng tới khi bác sĩ quyết; không việc nào của máy phụ thuộc thêm.

## 6. Khuyến nghị
**A.** Bốn trụ NTD-00 đủ: thông tin (CSDL COMET + PubMed, 9 bộ đã xét), tiêu chí (phạm vi COMET Handbook), khách quan (bảng trên, mỗi kết luận có PMID/DOI, rút bài OK), tác động (giữ kết cục PI chốt, chỉ thêm đối chiếu).

## 7. Hệ quả · đảo ngược · chi phí · hạn
- A ⇒ máy chép nguyên văn, chấm `g0_quality_gate` (HUMAN-09 ✅, HUMAN-07 🟡 vì dấu vân tay đổi), mở PR dữ liệu ⇒ PI tự chạy lệnh xác nhận lại G0 ⇒ máy chụp khoá G0, chấm và khoá lại G1, G3, đóng CAPA-20261209-01 KP#2–#4. C1a khoá lại sau khi CAPA-20261203-01 đóng (hạn 20/12/2026).
- Đảo ngược: trước khi khoá, sửa được (băm đổi ⇒ PI xác nhận lại); sau khi khoá chỉ thay bằng phiên bản mới qua CAPA (P-13).
- Chi phí: 0 USD API. Hạn đề nghị: trước 20/12/2026.

## 8. Lệnh ghi
- Bác sĩ nói: **«duyệt COMET bản 3 A»** (hoặc B/C/D/E kèm nội dung).
- Máy (sau lời duyệt): chép hai khoá vào `gate_params.G0`, ghi vết, chấm, mở PR.
- PI (tự gõ DONG-Y trong Terminal):
  - `python3 tools/xac_nhan_lai_cong.py --study btm-dtd2-ngoai-tru-BVQY175 --gate G0 --xac-nhan`
  - `python3 tools/xac_nhan_lai_cong.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G0 --xac-nhan`
