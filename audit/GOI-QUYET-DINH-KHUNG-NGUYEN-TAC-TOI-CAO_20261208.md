# GÓI QUYẾT ĐỊNH — Khung «1 tối cao · 3–7 vận hành · hướng hoàn thiện» cho 11 cổng + 5 nguyên tắc xuyên suốt · 08/12/2026

> Việc 7 của `audit/DOI-CHIEU-YEU-CAU-HOAN-THIEN-HE-NGHIEN-CUU_20261207.md` (YC-15 ❌, YC-16 🟡). Thẩm quyền: **TQ-11**
> (duyệt nguyên tắc mới / sửa nguyên tắc đã duyệt). Bộ nguyên tắc cổng đang khoá **KNT-03** (băm `BAM_DA_DUYET` của
> `tools/nguyen_tac_cong.py`, repo y khoa) ⇒ máy KHÔNG tự ghi; gói này là dự thảo, chưa đổi một chữ nào của sổ.
> Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

(a) Mỗi cổng G0–G10 lấy nguyên tắc nào làm **nguyên tắc tối cao**, và có thêm mục **hướng hoàn thiện** không?
(b) Có ghi chính thức bảng **ánh xạ khung G1–G10 của bác sĩ ↔ G0–G10 của hệ** không?
(c) Có thêm **5 nguyên tắc xuyên suốt** (Scientific Validity · Ethical Compliance · Reproducibility · Traceability ·
Transparency) vào sổ, ánh xạ vào 8 nguyên tắc chung, mỗi nguyên tắc kèm phép đo không?

## 2. Căn cứ (đo 08/12/2026)

- Lời bác sĩ (nguyên văn, sổ `config/yeu_cau_hoan_thien.json`): YC-15 «Nếu xây dựng Hệ thống Nghiên cứu Y khoa 10 Cổng,
  tôi khuyên mỗi cổng chỉ nên có: 1 Nguyên tắc tối cao (Supreme Principle) · 3-7 Nguyên tắc vận hành · Hướng hoàn thiện
  (Improvement Path). Như vậy hệ thống sẽ nhất quán và dễ mở rộng.» · YC-16 «5 Nguyên tắc xuyên suốt toàn bộ 10 cổng.
  Mọi cổng đều phải kiểm tra: 1. Scientific Validity 2. Ethical Compliance 3. Reproducibility 4. Traceability 5.
  Transparency».
- `python3 tools/nguyen_tac_cong.py kiem-phu` (repo y khoa): ✅ 59 nguyên tắc riêng / 11 cổng + NTC-XN, 0 ô ⚪. Mỗi
  cổng có 5–6 nguyên tắc (G0 5 · G1 5 · G2 6 · G3 5 · G4 5 · G5 6 · G6 6 · G7 6 · G8 5 · G9 5 · G10 5) — đã nằm trong
  khoảng 3–7. **Không có** trường «tối cao», **không có** «hướng hoàn thiện», **không có** khoá `nguyen_tac_xuyen_suot`.
- `python3 tools/khoa_nguyen_tac.py`: 7 bộ 🔒, KNT-03 = «8 nguyên tắc chung + 59 nguyên tắc riêng 11 cổng + NTC-XN».
  Thêm bất kỳ khoá nào vào `config/nguyen_tac_cong.json` (trừ `mo_ta`) đều đổi băm ⇒ test và pre-commit đỏ cho tới
  khi có lời duyệt mới.
- Nguồn của bảng ánh xạ (§6): danh sách engine bác sĩ gõ theo khung G1–G10 (YC-17, nguyên văn ở sổ) và câu YC-14 gọi
  cổng phân tích là «Gate 9». Hệ **suy** ánh xạ từ hai nguồn đó; bác sĩ chưa duyệt ánh xạ.
- Nguồn hướng hoàn thiện (§5): trường `thieu` của 30 engine trong `config/yeu_cau_hoan_thien.json` (đo bằng mã sống,
  có tệp/hàm/test) và các giới hạn đã khai trong báo cáo đối chiếu 07/12.

## 3. Lựa chọn

| Mã | Lựa chọn | Đổi chữ của nguyên tắc đã duyệt? |
|---|---|---|
| **A** | Chỉ định MỘT nguyên tắc ĐÃ DUYỆT của mỗi cổng làm tối cao (bảng §4), phần còn lại là vận hành (4–5/cổng); thêm hướng hoàn thiện (§5), ánh xạ (§6), 5 nguyên tắc xuyên suốt (§7) | Không — chỉ thêm trường chỉ định và mục mới |
| **B** | Viết câu tối cao MỚI cho từng cổng (bản nháp cột «B» ở §4), giữ nguyên 59 nguyên tắc làm vận hành; thêm §5–§7 | Không đổi 59 câu cũ, nhưng thêm 11 câu mới cần duyệt nguyên văn |
| **C** | Chỉ làm một phần (ví dụ §7 trước, §4–§6 sau) | Tuỳ phần |
| **D** | Hoãn — giữ nguyên; YC-15 ❌ và YC-16 🟡 vẫn đỏ/vàng ở báo cáo | Không |
| **E** | Không làm — bác sĩ coi 59 nguyên tắc hiện tại là đủ | Không; YC-15/16 chuyển «không áp dụng theo quyết định bác sĩ» |

## 4. Nguyên tắc tối cao từng cổng

| Cổng hệ | **A** — chỉ định nguyên tắc đã duyệt | **B** — câu tối cao mới (bản nháp, cần duyệt nguyên văn) | Căn cứ chính |
|---|---|---|---|
| G0 | NTC-G0-1 «Câu hỏi do bác sĩ chốt, máy không thay» | «Chỉ đi tiếp khi câu hỏi có giá trị, trả lời được bằng nghiên cứu, và chưa được trả lời đủ.» | FINER; Lancet REWARD 2014; SPIRIT 2025 |
| G1 | NTC-G1-1 «Thiết kế theo câu hỏi, không theo thói quen» | «Thiết kế là cách hợp lệ nhất còn khả thi để trả lời đúng câu hỏi đã chốt.» | ICH E8(R1); ICH E9(R1) |
| G2 | NTC-G2-1 «Quyền lợi người tham gia trước lợi ích khoa học» | (giữ đúng câu này — đã là nguyên tắc tối cao theo Helsinki) | Helsinki 2024; CIOMS 2016 |
| G3 | NTC-G3-1 «Mọi tham số có nguồn thật — không bịa» | «Cỡ mẫu và bộ biến vừa đủ để trả lời câu hỏi, mọi tham số có nguồn.» | ICH E9; SPIRIT 2025 |
| G4 | NTC-G4-1 «Khoá SAP trước khi nhìn dữ liệu» | (giữ đúng câu này) | ICH E9(R1); Gamble 2017 |
| G5 | NTC-G5-2 «Dữ liệu đạt ALCOA+ — mọi thay đổi có vết» | (giữ đúng câu này) | ICH E6(R3); EMA ALCOA++ 2023 |
| G6 | NTC-G6-1 «Chạy đúng SAP đã khoá trên dữ liệu đã khoá» | Câu YC-14 của chính bác sĩ: «Mọi kết quả thống kê phải xuất phát từ dữ liệu đã được xác thực, sử dụng phương pháp phù hợp với câu hỏi nghiên cứu, kiểm soát sai lệch, có khả năng tái lập và có thể giải thích được về mặt khoa học lẫn lâm sàng.» | YC-14; ICH E9(R1) |
| G7 | NTC-G7-1 «Chỉ viết điều đã có bằng chứng ở cổng trước» | «Bản thảo báo cáo trung thực, đầy đủ theo chuẩn của thiết kế, không nói quá dữ liệu.» | EQUATOR; Boutron 2018 |
| G8 | NTC-G8-1 «Phản biện thật và độc lập» | (giữ đúng câu này) | ICMJE 2026; COPE |
| G9 | NTC-G9-1 «Quyền tác giả đúng đóng góp» | «Mọi khai báo tác giả, đóng góp, xung đột lợi ích và dùng AI đều trung thực, kiểm được.» | ICMJE 2026; CRediT; COPE |
| G10 | NTC-G10-1 «Chỉ phát hành khi mọi cổng trước vẫn đạt» | (giữ đúng câu này) | FAIR 2016; ICMJE 2026 |

Với A, số nguyên tắc vận hành còn lại: G2/G5/G6/G7 = 5; các cổng khác = 4 — đều trong khoảng 3–7.

## 5. Hướng hoàn thiện từng cổng (máy rút từ khoảng hở đã đo, không đặt mới)

| Cổng hệ | Hướng hoàn thiện | Nguồn đo |
|---|---|---|
| G0 | Máy tìm khoảng trống đọc y văn thật (hiện sinh theo luật từ số hit); điểm tính mới; máy dựng cấu trúc PICO từ vấn đề (chỉ đề xuất — câu hỏi vẫn do bác sĩ chốt); phép kiểm riêng cho phơi nhiễm PECO; PRISMA tự điền số từ luồng tìm–loại trùng–sàng lọc; **bản đồ chứng cứ** can thiệp × kết cục × thiết kế | engine G1/G2/G3 khung bác sĩ |
| G1 | Chấm S-M-A-R-T từng mục tiêu; điểm khớp mục tiêu → biến → SAP → bảng giả; **máy đề xuất thiết kế** có xếp hạng và lý do | engine G4/G5 |
| G2 | Áp đúng phạm vi TT 43/2024 Điều 6 khoản 1 điểm a cho `ho_so_sau_chap_thuan.py` (luu_y_ap_dung đã ghi 03/12); đọc lại trang COPE để ghi ngày rà soát (Q5) | nhật ký 03/12 |
| G3 | **Điểm chất lượng chọn mẫu** (tính đại diện, khung mẫu, tỷ lệ đáp ứng) | engine G6 |
| G4 | 17 phương pháp ngoài phạm vi máy chạy (`hop_dong_sap.NGOAI_PHAM_VI`) — khai minh bạch, chỉ đường R | YC-06 |
| G5 | Kết nối API REDCap khi đơn vị có máy chủ (hiện trao đổi qua tệp) | engine G7 |
| G6 | **Dự báo sai lệch** cho từng đề tài (nguy cơ, chiều, độ lớn); chứng minh trên đề tài thật | engine G6; YC-19a |
| G7 | Một điểm sẵn sàng công bố gộp (hiện có kiểm thể lệ tạp chí + điểm 0–100 nội bộ theo cổng) | engine G10 |
| G8 | Hiệu chuẩn hội đồng máy bằng bản sao cài lỗi (`hoi_dong_khoa_hoc.py hieu-chuan`) trước khi tin điểm | công cụ hiện có |
| G9 | — (chưa có khoảng hở đo được ngoài phần ký của người) | — |
| G10 | Chứng minh trọn vòng G5–G10 trên đề tài thật (hiện mới trên giả lập) | YC-06; YC-19a |

Bốn mục **in đậm** đang được thi công ở việc 5 (không chờ gói này); khi xong, dòng tương ứng tự đổi trạng thái.

## 6. Bảng ánh xạ khung G1–G10 của bác sĩ ↔ G0–G10 của hệ (hệ suy, CHƯA duyệt)

| Khung bác sĩ | Engine bác sĩ nêu (YC-17) | Cổng hệ |
|---|---|---|
| G1 | FINER · AI tìm Research Gap · AI đánh giá mức độ mới | G0 |
| G2 | PICO Engine · PECO Engine · Auto Question Refinement | G0 |
| G3 | PubMed Agent · PRISMA Agent · Evidence Mapping | G0 (tổng quan y văn của G0) |
| G4 | SMART Validator · Objective Alignment Score | G1 |
| G5 | STROBE Engine · CONSORT Engine · Design Recommendation Engine | G1 |
| G6 | Sample Size Calculator · Sampling Quality Score · Bias Prediction | G3 (+ phần khống chế sai lệch của G1) |
| G7 | eCRF Builder · REDCap Connector · Cronbach Validator | G3 (bộ biến, công cụ đo) + G5 (thu thập) |
| G8 | Data Governance · Audit Trail · Version Control | G5 (+ lớp xuyên hệ) |
| G9 | Statistical Engine · Auto Model Selection · Reproducible Analysis | G4 + G6 («Gate 9» trong YC-14 = G6 của hệ) |
| G10 | STROBE/CONSORT/PRISMA Checker · Publication Readiness Score | G7 + G8 + G10 |

Cổng hệ có mà khung bác sĩ không tách riêng: **G2 Đạo đức & đăng ký** (khung bác sĩ đặt Ethical Compliance là nguyên
tắc xuyên suốt, YC-16), **G8 Bình duyệt độc lập**, **G9 Liêm chính tác giả**, **G10 Khoá gói phát hành**. Hệ không đề
xuất gộp hay bỏ cổng nào: 6 cổng cứng (G2 · G4 · G5 · G8 · G9 · G10) là nguồn sự thật ở `gate_contract.py`.

## 7. Năm nguyên tắc xuyên suốt (dự thảo khoá `nguyen_tac_xuyen_suot`)

| Khoá | Tên | Ánh xạ 8 nguyên tắc chung | Phép đo đã có (chạy được hôm nay) |
|---|---|---|---|
| SCIENTIFIC_VALIDITY | Tính hợp lệ khoa học | KH · HL | `gN_quality_gate.py` từng cổng; `kiem_chuan_de_cuong_theo_muc.py` (K17) |
| ETHICAL_COMPLIANCE | Tuân thủ đạo đức | DD · TR | `g2_quality_gate.py`; `lop_quy_chuan.py kiem` (Helsinki, CIOMS, TT 43, Luật 91, NĐ 356) |
| REPRODUCIBILITY | Tái lập | TL | `tai_chay_g6.py` (đối chiếu lượt chạy); `run_g3_auto.py` chạy lại ra cùng N |
| TRACEABILITY | Truy vết | TT · CL | `vet_kiem_toan.py kiem --he-thong` (chuỗi băm); `nhat_quan_xuyen_cong.py` |
| TRANSPARENCY | Minh bạch | TT | ô ⚪ «chưa đo được» không bao giờ tính xanh; khai `NGOAI_PHAM_VI`; khai AI ở G9 |

Hiện 8 nguyên tắc chung đã phủ KH/DD/TL/TT, nhưng Traceability chưa có trục chấm mang tên riêng (lý do YC-16 🟡).

## 8. Khuyến nghị của hệ

**A cho §4, kèm §5, §6, §7 trong cùng một lần duyệt.** Lý do: (1) A không đổi một chữ nào trong 59 nguyên tắc bác sĩ
đã duyệt nguyên văn 30/11 — chỉ chỉ định, nên rủi ro lệch nghĩa thấp nhất và lời duyệt ngắn; (2) mỗi cổng sau khi chỉ
định có 4–5 nguyên tắc vận hành, đúng khoảng 3–7 bác sĩ đặt; (3) hướng hoàn thiện lấy từ khoảng hở đã đo bằng mã sống,
không đặt việc mới; (4) một lần đổi KNT-03 thay vì nhiều lần. Ánh xạ §6 nên duyệt cùng, vì báo cáo và agent đang phải
tự dịch «Gate 9» sang G6.

## 9. Hệ quả · đảo ngược · chi phí · hạn

- **Nếu duyệt:** `config/nguyen_tac_cong.json` (repo y khoa) thêm `toi_cao` mỗi cổng, `huong_hoan_thien`,
  `anh_xa_khung_bac_si`, `nguyen_tac_xuyen_suot`; `kiem-phu` thêm phép đo «đúng 1 tối cao · 3–7 vận hành · ≥1 hướng
  hoàn thiện (hoặc khai «—» có lý do)»; YC-15 và YC-16 đo lại tự động; khối dạy agent điều phối cổng nêu nguyên tắc tối
  cao lên đầu.
- **Nếu hoãn/không:** không có gì hỏng; YC-15 ❌ / YC-16 🟡 tiếp tục hiện ở báo cáo đối chiếu.
- **Đảo ngược:** P-13 — KNT-03 v(N+1) thay vN, vN giữ băm trong sổ khoá; quay lại bằng một lần duyệt nữa.
- **Chi phí:** 0 USD (Python tất định, không gọi API). **Hạn:** không có hạn cứng; nên duyệt trước khi thi công thêm
  engine để agent dạy theo khung mới một lần.

## 10. Lệnh ghi (máy chạy SAU khi có lời duyệt nguyên văn)

```bash
# repo y khoa — nhánh làm việc, PR riêng
# 1) thêm 4 khoá trên vào config/nguyen_tac_cong.json theo phương án đã duyệt (§4–§7), không sửa 59 câu cũ
# 2) cập nhật tools/nguyen_tac_cong.py::BAM_DA_DUYET + thêm mục duyet_anh_xa (ngày, phạm vi, lời bác sĩ nguyên văn)
python3 tools/nguyen_tac_cong.py kiem-phu
# repo gốc — ghi lời duyệt vào sổ khoá (KNT-03 phiên bản mới)
python3 tools/khoa_nguyen_tac.py ghi-duyet --bo KNT-03 --loi "<lời bác sĩ nguyên văn>" --ap-dung
```

Cách trả lời gọn: «duyệt A» · «duyệt B» · «duyệt A, sửa G0 thành …» · «hoãn» · «không».

Cần bác sĩ kiểm chứng.
