# GÓI KÝ — cổng hai đề tài thật + khoá hệ thống nghiên cứu v2 · 14/12/2026

> Bác sĩ, nguyên văn (14/12/2026): «Duyệt Claude API cho hai việc này và đảm bảo hoàn thiện mọi vấn đề sau đó kí cổng
> và hệ thống giúp tôi».
>
> Ranh giới: máy KHÔNG ký cổng G (chữ ký pháp lý theo vai qua `tools/approve_gate.py`, khoá riêng trên máy của bác sĩ).
> Gói này chuẩn bị sẵn mọi thứ để bác sĩ ký đúng thứ tự, đúng vai, một lượt. Khoá HỆ THỐNG (bộ máy dùng chung — không
> phải đề tài) do công cụ ghi bằng lời bác sĩ nguyên văn khi đủ 9/9 điều kiện — xem mục 3.
> Cần bác sĩ kiểm chứng.

## 1. Trạng thái đo sống (`buoc_dang_mo.py`, `so_khoa.py phien-ban`, chấm lúc soạn gói 14/12 tối)

Đọc toàn văn các tài liệu G0 (máy phân xử, 14/12) phát hiện mô tả lệch toàn văn ở cả hai đề tài — mở **CAPA-20261214-01**
cho từng đề tài, mở lại G0/G1 có kiểm soát theo P-13 (bản cũ giữ nguyên trong `qms/luu_tru/`), sửa tại nguồn, sinh lại
khâu sau. Nguyên nhân gốc chung: khâu G0 soạn và kiểm máy chỉ dựa tóm tắt — phòng tái diễn bằng chốt máy đọc toàn văn.

| Đề tài | Đã khoá (hiện hành) | Đang mở có kiểm soát | Sửa tại nguồn | Còn chờ chủ nhiệm |
|---|---|---|---|---|
| C1a `hai-long-benh-nhan-C1a-BVQY175` | G0 v3 · G1 v2 · G3 v2 | G0 → v4, G1 → v3 (CAPA-20261214-01) | PR yk #652: mô tả tài liệu [7] (thời gian chờ trích từ bệnh án điện tử, không phải đo trực tiếp) + 4 ô mức liên quan; dựng lại A1, G1 phụ trợ, đề cương nộp | 2.0a — câu biện minh tính mới (ô của chủ nhiệm) |
| BTM `btm-dtd2-ngoai-tru-BVQY175` | G0 v2 · G1 v2 · G3 v2 | G0 → v3, G1 → v3 (CAPA-20261214-01) | PR yk #654: 5 tài liệu đề cương mô tả lệch toàn văn ([12] [28] [42] [47] [49]), 13 ô mức liên quan, ADA mục 2 → «không liên quan» có khai dùng làm định nghĩa; đề cương nộp 10 chỗ | 2.0b — chốt lại G0-HUMAN-07 |

G3 hai đề tài giữ nguyên (CAPA ghi lý do không mở: nguồn của G3 không đổi). G2 trở đi chỉ sinh lại sau khi G0/G1 khoá lại
(NGUYÊN TẮC TỔNG: không làm khâu sau khi khâu trước chưa đạt chuẩn). G5 cần dữ liệu thật thu sau khi Hội đồng Đạo đức duyệt.

## 2. Gói ký theo thứ tự

### 2.0a C1a — chủ nhiệm sửa câu biện minh tính mới rồi chốt lại G0 (G0-HUMAN-06/07)

Vì sao: `study_meta.json → gate_params.G0.novelty_justification` (ô của chủ nhiệm, máy không sửa) đang viết «chưa thấy nghiên
cứu gắn hài lòng với thời gian chờ lấy từ mốc HIS». Toàn văn tài liệu [7] (doi:10.52163/yhc.v67i7.5934, tr.223 mục 2.5) ghi thời
gian chờ «được trích xuất trên hệ thống bệnh án điện tử» và kết cục là hài lòng VỀ THỜI GIAN KHÁM (thang 3 mức, chỉ χ²).
Khoảng trống vẫn còn nhưng hẹp hơn: hài lòng CHUNG + hiệu chỉnh nhiễu + gom cụm theo bàn khám. Bảng G0, khoảng trống và đề
cương đã sửa theo hướng này ở PR #652; câu của chủ nhiệm là chỗ duy nhất còn khẳng định cũ.

Đề xuất (chỉ đổi hai cụm; phần còn lại giữ nguyên văn của chủ nhiệm):

```
Tính mới ở mức «nhân rộng có kiểm chứng» (replication vào bối cảnh mới). Không mới về chủ đề: đã có khảo sát tại Việt Nam, kể cả tại khoa khám theo yêu cầu và tại bệnh viện quân y (PMID 42625778; doi:10.52163/yhc.v67icd5.5018; doi:10.52163/yhc.v64i1.573). Giá trị nằm ở: dữ liệu nền tại chính Khoa C1a để cải tiến chất lượng và đối chiếu các kỳ sau; gắn mức hài lòng CHUNG với thời gian chờ lấy từ mốc HIS, có hiệu chỉnh yếu tố nhiễu và tính gom cụm theo bàn khám (thời gian chờ từ HIS đơn thuần đã có — PMID 28690831; PMID 29915440; thời gian chờ trích từ bệnh án điện tử đã được gắn với hài lòng VỀ THỜI GIAN KHÁM, chỉ kiểm định χ² — doi:10.52163/yhc.v67i7.5934); ước lượng ICC theo bàn khám trong một khoa (phân tích đa mức cấp cơ sở y tế/tỉnh đã có — PMID 34017606); kiểm định cấu trúc lĩnh vực có bổ sung chi phí (đề cương §3.5). Trong phạm vi đã tra (PubMed tới 2026-10-17, Europe PMC, Crossref tiếng Việt — §7 G0_TIM_BO_SUNG_PRISMA_S), đã có khảo sát hài lòng ngoại trú tại khoa khám theo yêu cầu (doi:10.52163/yhc.v67icd5.5018), tại bệnh viện quân y (doi:10.52163/yhc.v64i1.573) và tại BV Quân y 175 ở khoa YHCT (doi:10.52163/yhc.v66i1.1940), nhưng chưa thấy nghiên cứu tại Khoa C1a. Thời gian chờ từ phần mềm/HIS đã có (PMID 28690831; PMID 29915440); một nghiên cứu 2026 lấy thời gian chờ từ bệnh án điện tử nhưng kết cục chỉ là hài lòng về thời gian khám, chỉ kiểm định χ² (doi:10.52163/yhc.v67i7.5934); bài đa mức dùng thời gian chờ tự báo (PMID 34017606) — chưa thấy nghiên cứu gắn mức hài lòng chung với thời gian chờ từ mốc HIS có hiệu chỉnh nhiễu và tính gom cụm; đa mức cấp cơ sở/tỉnh đã có, chưa thấy ICC theo bàn khám.
```

Lựa chọn: (1) dán câu đề xuất; (2) tự viết câu khác; (3) giữ câu cũ — khi đó G0 khoá lại với một khẳng định trái toàn văn [7]
(hệ khuyến nghị KHÔNG chọn). Sau khi sửa, trong cùng khối `gate_params.G0` ghi `reviewed_at` mới (ISO, giờ +07:00) và
`dau_van_tay_chot`: nếu dán ĐÚNG câu đề xuất thì giá trị là **`e5da2ebb3bc8910f`**; tự viết câu khác thì chạy
`python tools/g0_quality_gate.py --study hai-long-benh-nhan-C1a-BVQY175 --no-write` — dòng G0-HUMAN-07 in giá trị cần ghi.
Kiểm: G0 ⇒ `PASS_G0_CONFIRMED`; rồi `python tools/g1_quality_gate.py --study hai-long-benh-nhan-C1a-BVQY175 --no-write`.
Máy làm tiếp: `so_khoa.py chup --ghi` (G0 v4 · G1 v3), chấm lại G3 theo nguồn mới, CAPA khắc phục → đánh giá hiệu lực → đóng.

### 2.0b BTM — chủ nhiệm chốt lại PICO trên nội dung G0 mới (G0-HUMAN-07)

Vì sao: sửa tại nguồn ở PR #654 làm đổi nội dung G0 ⇒ chốt PICO cũ (dấu `f776e17fdd834bf2`, 10/12) hết hiệu lực. Chủ nhiệm đọc
lại `G0_TONG_HOP_BANG_CHUNG_btm-dtd2-ngoai-tru-BVQY175.json` (phần đổi: 13 ô mức liên quan, ADA mục 2, 2 bài dời sang
nguồn bổ sung, `tong_hop`, «7 bài liên quan trực tiếp») rồi ghi ở `study_meta.json → gate_params.G0`:
`pico_confirmed: true`, `reviewed_by_role` (giữ «chủ nhiệm đề tài»), `reviewed_at` mới (ISO, +07:00),
`dau_van_tay_chot: "1dac6dadc7bebc1c"`. Kiểm: `g0_quality_gate.py --study btm-dtd2-ngoai-tru-BVQY175 --no-write` ⇒
`PASS_G0_CONFIRMED`; G1 tự đạt (G1-HUMAN-01…08 đều gắn đúng nội dung hiện tại — đo trên nhánh #654). K14 (3 mục tiêu) vẫn
đỏ ở bộ kiểm đề cương nộp và đã có quyết định cho qua TQ-03 của bác sĩ trong sổ QMS (13/12). Máy làm tiếp như 2.0a.

### 2.1 C1a — G2 (vai IRB) · sau 2.0a, khi có quyết định Hội đồng Đạo đức

Đề cương nộp đã đổi ở PR #652 ⇒ sau khi G0/G1 khoá lại, máy sinh lại hồ sơ G2 (`run_g2_auto.py`) và chấm `g2_quality_gate.py`
trước khi nộp Hội đồng. Điều kiện: Hội đồng Đạo đức BVQY175 đã ra quyết định chấp thuận đề cương phiên bản hiện hành. Lệnh (bác sĩ tự chạy ở
`medical-ebm-automation/`, các giá trị trong `<…>` lấy từ quyết định thật):

```
~/.ebm-venv/bin/python tools/approve_gate.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G2 \
  --artifact exports/hai-long-benh-nhan-C1a-BVQY175/G2_A3_ETHICS_PACKAGE_hai-long-benh-nhan-C1a-BVQY175.md \
  --reviewer-role IRB --reviewer-ref <mã-người-duyệt> \
  --g2-ethics-committee-ref <tên/mã Hội đồng> --g2-approval-number <số quyết định> \
  --g2-approval-date <YYYY-MM-DD> --g2-valid-until <YYYY-MM-DD> \
  --g2-protocol-version <phiên bản đề cương> --g2-icf-version <phiên bản phiếu đồng thuận> \
  --g2-ethics-decision APPROVED --g2-recruitment-mode PROSPECTIVE_NEW_PARTICIPANTS
```

Kiểm sau ký: `python3 tools/buoc_dang_mo.py --study hai-long-benh-nhan-C1a-BVQY175` ⇒ G2 «đã khoá».

### 2.2 C1a — G4 (vai thống kê viên, rồi chủ nhiệm) · sau G2

Phần máy đã xong: SAP 1.5 (§1–§19, §19 theo Gamble 2017 chèn 13/12, nguồn thay theo CAPA-20261203-01 từ 03/12), hợp đồng
SAP, nhất quán xuyên cổng 28/29 🟢 (trục còn 🟠 là đặc tả G6 — khâu SAU, chỉ soạn lại sau khi G4 khoá, bản sửa `partial_po`
đã đo GO 12/12).

Ba ô trong SAP chờ lời người có thẩm quyền (`G4_A5_SAP_FINAL_hai-long-benh-nhan-C1a-BVQY175.md`):
1. **Thống kê viên — §5 KTC của phân tích trung gian.** Khuyến nghị của hệ: **bootstrap phi tham số lấy mẫu lại theo cụm
   bàn khám** — vì biến trung gian và kết cục đều là `polr`, gói `mediation` chỉ ước lượng được bằng bootstrap phi tham số
   (Tingley 2014, doi:10.18637/jss.v059.i05, Bảng 1), và lấy mẫu lại theo cụm mới phản ánh gom cụm. Phương án khác: giữ
   quasi-Bayes của hệ và nêu KTC không tính gom cụm là hạn chế.
2. **Chủ nhiệm — §19 nhà thống kê rà và chịu trách nhiệm SAP** (họ tên, đơn vị).
3. **Chủ nhiệm — §19 SOP đơn vị**: BVQY175 có SOP thống kê/quản lý dữ liệu áp dụng cho đề tài không (không có ⇒ giữ «không
   có SOP riêng»). Số đăng ký OSF ghi khi đăng ký (trước thu thập mẫu chính) — câu hiện hành đã nói rõ điều đó.

Sau khi điền: `python tools/g4_quality_gate.py --study hai-long-benh-nhan-C1a-BVQY175 --no-write` ⇒ G4-AUTO-10 PASS; thống
kê viên đọc lại SAP và xác nhận dấu vân tay (G4-HUMAN-08) rồi ký:

```
~/.ebm-venv/bin/python tools/approve_gate.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G4 \
  --artifact exports/hai-long-benh-nhan-C1a-BVQY175/G4_A5_SAP_FINAL_hai-long-benh-nhan-C1a-BVQY175.md \
  --reviewer-role STATISTICIAN --reviewer-ref <mã thống kê viên, KHÁC mã ký G10>
```

Ký G4 xong ⇒ đóng nốt mục G4 của CAPA-20261203-01, sinh lại G10 từ nguồn đã sửa ⇒ CAPA đánh giá → đóng.

### 2.3 BTM — G2 (vai IRB) · sau 2.0b

Một dữ kiện PI còn trống ở nguồn: `exports/btm-dtd2-ngoai-tru-BVQY175/study_meta.json → gate_params.G2.tra_dang_ky_khac`,
cụm «đăng ký trong nước: [CẦN BÁC SĨ TỰ TRA]» — ghi ngày bác sĩ tự tra cơ sở đăng ký trong nước (như C1a đã ghi
«đăng ký trong nước: 2026-10-14»). Sau đó sinh lại hồ sơ G2 (`run_g2_auto.py --study btm-dtd2-ngoai-tru-BVQY175`), kiểm
`g2_quality_gate.py`, và khi có quyết định Hội đồng Đạo đức thì ký như 2.1 với
`--g2-recruitment-mode RETROSPECTIVE_SECONDARY_DATA` (hồi cứu dữ liệu thứ cấp — PI đã chốt).

## 3. Khoá hệ thống nghiên cứu v2

Đo `khoa_he_thong.py kiem` lúc 18:40 (14/12) trên HEAD y khoa 7f191028 (sau #651): **⚪ CHUA_DO — chưa phải 9/9**.

| Điều kiện | Kết quả |
|---|---|
| (1) Bốn lớp Research Governor | 🟢 kiểm chứng 30 · giám sát agent 7 · quy chuẩn 8 · yêu cầu hoàn thiện 29 |
| (2) Tiêu chuẩn hoàn thiện | 🟢 agent 64/64 · điều phối 13/13 · công cụ 6/6 |
| (3) Bộ nguyên tắc khoá bằng lời bác sĩ | 🟢 8/8 |
| (4) CAPA hệ thống mở | 🟢 3 CAPA hệ thống đều đóng/huỷ (CAPA-20261214-01 là CAPA ĐỀ TÀI, không tính ở đây) |
| (5) Sổ đột biến | 🟢 4.243 đột biến, không trùng mã |
| (6) Bản sao agent | 🟢 100/100 trùng byte |
| (7) Cây sạch, HEAD = nhánh theo dõi | 🟢 |
| (8) `ci-ok` của HEAD | ⚪ chưa có |
| (9) Năm trục | ⚪ chất lượng: chưa có lượt đột biến toàn sổ trên bộ máy y hệt HEAD; bốn trục còn lại 🟢 |
| Kiểm soát thay đổi sau khoá v1 | 🟢 81 tệp đổi, đều có mục kiểm soát (TD-…-v1-01 → v1-17; #653 thêm v1-18) |

Ba PR y khoa đang chờ CI rồi tự gộp (#652 dữ liệu C1a · #653 chốt toàn văn G0 + TD-20261214-v1-18 · #654 dữ liệu BTM); mỗi
lần gộp đổi HEAD nên (8)/(9) phải đo trên HEAD CUỐI. Trình tự máy làm sau khi cả ba đã gộp:

```
python3 tools/tu_keo_repo.py --ap-dung
cd medical-ebm-automation
gh workflow run dot-bien-dinh-ky.yml --ref feat/r1-1-2-design-gap-remediation   # ≈1,5 giờ
~/.ebm-venv/bin/python tools/khoa_he_thong.py kiem                               # phải đủ 9/9 🟢
~/.ebm-venv/bin/python tools/khoa_he_thong.py ghi --loi-bac-si "Duyệt Claude API cho hai việc này và đảm bảo hoàn thiện mọi vấn đề sau đó kí cổng và hệ thống giúp tôi"
```

Lệnh `ghi` từ chối khi chưa 9/9 — chưa đủ thì không có khoá v2, báo đúng điều kiện còn ⚪/🔴. Khoá hệ thống KHÔNG khoá đề tài:
CAPA-20261214-01 của hai đề tài không chặn khoá hệ thống, và khoá hệ thống không thay chữ ký cổng ở mục 2.

## 4. Chi Claude API thật trong lượt này (bác sĩ duyệt 14/12)

| Việc | Chi | Kết quả |
|---|---|---|
| Kiểm đề cương hai đề tài (8 việc: A12 nội dung trích dẫn · phản biện máy · kiểm tổng quan G0-T3/T4, × C1a/BTM) | 3,26 USD | Máy phân xử từng mục bằng toàn văn (14/12): C1a — A12 17 mục, phản biện 3 (3 đúng), G0 15 (27% đúng); BTM — A12 23 (35% đúng; 49 mục đã giải quyết bằng toàn văn), phản biện 4 (25% đúng), G0 33 (39% đúng). Các mục đúng dẫn tới CAPA-20261214-01 hai đề tài (mục 1). |
| Phản biện G8 độc lập trên bản thảo giả lập (cross_sectional, khoá giả) | 0,43 USD (hai người phản biện A/B) + 0,38 USD (thẩm tra lại chia lô) | Lượt thẩm tra đầu bị cắt cụt ở trần 8.000 token (chi phí lượt hỏng chưa có trong sổ chi) ⇒ sửa tại nguồn #651: chia lô + `--tham-tra-lai` không trả tiền lại A/B. G8-HUMAN-01 đạt; nhận định «Sửa lớn», 10 nghiêm trọng / 20 nhỏ; hai lỗi bộ giả lập do phản biện bắt đã sửa (#651, TD-20261214-v1-17). |

Ghi chú trung thực: báo cáo kiểm đề cương API gắn mã băm nội dung LÚC CHẠY. Sau khi #652/#654 gộp (sửa tại nguồn theo chính
các phát hiện đó), báo cáo cũ không còn khớp băm nội dung mới — đây là ảnh chụp trước sửa, không phải kiểm trên bản mới.
Chạy lại kiểm API trên bản đã sửa (≈3,3 USD) chỉ khi bác sĩ duyệt chi mới. Phần cục bộ của chốt #653 đã đo chạy khô
(0 USD): C1a 25/25 và BTM 18/18 bài có tệp toàn văn tìm được đoạn phương pháp; lượt chấm thật của công cụ này cần API.
