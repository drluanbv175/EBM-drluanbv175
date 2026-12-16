# Đánh giá trung thực hệ thống nghiên cứu y khoa G0–G10 — 07/12/2026

Đo sống ngày 07/12/2026 trên cây chính đã khớp origin (gốc `57141391`, y khoa `8bb93216`; `kiem_cay_lam_viec.py` 🟢).
Chỉ đọc: không ký, không ghi sổ cái, không sửa đề tài. Mọi số dưới đây là kết quả lệnh chạy hôm nay, ghi kèm lệnh.

## 1. Kết luận

Kiến trúc, nguyên tắc, agent và bộ chốt kiểm đã đủ và đạt mọi phép đo tự động. Nhưng hệ **chưa hoàn thiện** theo
nghĩa «đã chứng minh trên đề tài thật». Có năm điểm then chốt:

1. **Chưa đề tài thật nào đi hết G0→G10.** 0/6 cổng cứng có chữ ký còn hiệu lực ở cả hai đề tài. G5–G10 mới chỉ được
   chứng minh trên dữ liệu giả lập (39 kịch bản CI).
2. **Cả hai đề tài thật đang đứng ở G0** dưới cùng một CAPA (CAPA-20261203-01) từ 03/12. Riêng BTM bị Governor báo
   🔴 «vỡ khoá».
3. **Research Governor hiện là bộ đo và lập kế hoạch, chưa là bộ thi hành.** Lượt tuần chỉ chạy `luot --ghi`. Việc 🤖
   Governor phát hiện chỉ được làm khi có một phiên Claude nhận việc. Có việc đã tồn từ 04–05/12.
4. **Chốt kiểm vẫn còn lộ lỗi thật với tốc độ cao.** Ít nhất 8 lỗi thật được phát hiện và vá trong 05–07/12.
5. **Độ phủ phương pháp còn khoảng hở:** 7/17 biến thể thiết kế chưa có kịch bản trọn vòng; 17 phương pháp được khai
   «ngoài phạm vi máy».

## 2. Phần đã vững (đo sống)

| Hạng mục | Kết quả | Lệnh |
|---|---|---|
| Hiến chương Governor | 13 nguyên tắc · 28 yêu cầu · 21 chức năng, truy nguyên đủ P→R→F, nguyên văn khớp sổ khoá | `governor_nghien_cuu.py hien-chuong` |
| Ba lớp hệ thống | Kiểm chứng 25 🟢 / 3 ⚪ · Giám sát agent 6 🟢 · Quy chuẩn 7 🟢 · 0 cần sửa | `governor_nghien_cuu.py lop-he` |
| Agent | 64/64 đạt · điều phối 13/13 · công cụ 6/6 (211 công cụ, 0 mồ côi, 0 hai chủ) | `tieu_chuan_hoan_thien.py` |
| Cổng cứng | Nguồn sự thật G2·G4·G5·G8·G9·G10; 100 tệp agent không lệch | `verify_hard_gate_count_consistency.py` |
| CI y khoa | offline-ci-hermetic · gia-lap-16-kich-ban (39 kịch bản) · dot-bien-dinh-ky: xanh | `gh run list` |
| CI gốc | kiem-tinh-da-nen · giam-sat-dinh-ky: xanh | `gh run list` |
| Ngoài phạm vi | 17 phương pháp được khai bằng máy đọc kèm gói R thay thế (không im lặng) | `hop_dong_sap.NGOAI_PHAM_VI` |
| Nhất quán xuyên cổng | C1a: mọi trục 🟢 · BTM: mọi trục 🟢 trừ hợp đồng SAP (xem 3.9) | `study_readiness.py` |

## 3. Vấn đề chưa hoàn thiện (xếp theo mức nặng)

### 3.1 Chưa chứng minh trên đề tài thật — mức nặng nhất

| Đề tài | Cổng xa nhất | Cổng cứng ký còn hiệu lực | Ghi chú |
|---|---|---|---|
| C1a (hài lòng) | G10 (bản lắp nháp) | 0/6 | G4 có chữ ký nhưng không còn hiệu lực khi chấm sống (đề cương đổi sau ký) |
| BTM (bảo vệ thận) | G4 (nháp) | 0/6 | G5–G10 chưa chạy |

G6 bị chặn ở cả hai đề tài, đúng thiết kế vì chưa có dữ liệu thật đã khoá. Hệ quả: khâu thu thập, khoá dữ liệu, phân
tích, viết, phản biện và nộp chưa từng chạy trên dữ liệu bệnh nhân thật. «Đầu ra đạt chuẩn quốc tế» hiện chỉ được chứng
minh trên dữ liệu giả lập, và trên bản nháp G0–G4 của hai đề tài thật.

### 3.2 BTM — Governor báo 🔴 vỡ khoá, mâu thuẫn nội bộ làm đứng 4 ngày

- Governor: G0, G1, G3 «khoá hiện có KHÔNG đạt chuẩn khoá» vì CAPA-20261203-01 còn mở. G1 đã khoá lại v2 (05/12) mà
  bảng điểm chưa đạt ba trục.
- `capa.py xem`: `khau_phai_mo_lai = [G0, G1, G3]`. Nhưng chính hành động khắc phục ghi:
  - G0: «đo xong không lệch ⇒ G0 giữ phiên bản v1 (không sửa)»;
  - G3: «nội dung G3 không phụ thuộc sổ rủi ro».
- Hai thành phần của hệ đưa hai chỉ dẫn trái nhau. `buoc_dang_mo` và hòm việc đòi mở phiên bản mới G0/G3
  (`so_khoa mo`), trong khi kế hoạch khắc phục nói có thể giữ nguyên.
- Lối ra phải là MỘT trong hai đường:
  - (a) hệ mở phiên bản mới G0/G3 rồi khoá lại;
  - (b) người có thẩm quyền ghi `ly_do_khong_mo[G0]`, `ly_do_khong_mo[G3]` (quyết định thuộc danh mục thẩm quyền,
    máy không ghi thay).
- Hòm việc xếp 4 mục «vỡ khoá» này ở ưu tiên 1, nhãn 🤖, nhưng chưa ai chạy.

### 3.3 C1a — G0 phiên bản v2 đang soạn, hạn CAPA 20/12

- Việc hệ (🤖) còn lại:
  - phân xử câu khẳng định ↔ nguồn: 78/188 cặp đã phán, **110 chưa đọc** (TN-KQ-10; có chế độ agent không tốn API:
    `kiem_noi_dung_trich_dan.py xuat-phieu`);
  - toàn văn 22/25 tài liệu được dẫn, 2 vế số liệu chưa đối chiếu được (DC-SO-LIEU-TOAN-VAN);
  - sau đó khoá G0 v2.
- 🔴 duy nhất của ma trận 8 nguyên tắc: DC-PHAI-SINH — công thức PhieuHopLe «hết hiệu lực» (đổi sau khi duyệt). Ô này
  thuộc G6, xếp sau khâu mở.
- Việc người: PI chốt lại PICO trên phiên bản mới (G0-HUMAN-07).
- 62 việc tồn đếm từ tài liệu đề tài (36 ở `_checklist-noi-bo.md`, 15 ở kế hoạch quản lý dữ liệu G5).
- 3 quyết định còn treo trong hồ sơ, gồm câu hỏi đa nghĩa C6/C9 của bộ câu hỏi (từ 07/07/2026).

### 3.4 Governor chưa phải bộ thi hành tự động

- Tham quyền của Governor cho phép mở CAPA, mở khoá có kiểm soát, sửa tại nguồn, sinh lại khâu sau.
- Nhịp duy nhất đã cài là lượt tuần `ebm-governor-nghien-cuu-tuan` (Chủ nhật 18:30), chạy `luot --ghi`, tức chỉ đo.
  Lượt gần nhất 06/12, đúng lịch.
- Không có vòng lặp nào tự nhận việc 🤖 rồi thi công. Việc chỉ được làm khi bác sĩ mở phiên hoặc một phiên Claude gọi
  `dieu-phoi-nghien-cuu`.
- Ví dụ việc đã tồn:
  - BTM «G3 cần chấm sống lại» (từ 05/12);
  - 4 mục vỡ khoá BTM;
  - 110 cặp trích dẫn C1a;
  - 6 báo cáo kiểm máy API đã cũ (chờ CAPA đóng).
- «Governor thay bác sĩ điều phối» hiện đúng ở phần **phát hiện, xếp thứ tự, dựng gói**. Phần **tự làm** vẫn cần một
  phiên chạy.

### 3.5 Chốt kiểm vẫn lộ lỗi thật

Lỗi thật được phát hiện và vá trong 05–07/12/2026 (theo nhật ký `audit/nhat-ky/` và memory):

1. Cox ở G6 lấy biến thời gian làm biến cố trong R và SPSS. Lỗi trúng mọi đề tài sống còn thật (#542).
2. CONSORT 27 xanh giả do tiêu đề §4b (#530).
3. Sơ đồ luồng ITS đếm sai đơn vị (#531).
4. Biến tổn hại lẫn vào Bảng 1 (#533).
5. Kiểm đột biến báo xanh khi 0 đột biến (#546).
6. Ngày khoá dữ liệu lệch khi lượt chạy vắt qua nửa đêm UTC, làm chữ ký G4 thành «ký sau khi khoá» (#548).
7. Bản thảo thiếu GRRAS 2/11/12 và mục 15 chưa có tiêu chí (#549).
8. Hai đột biến sống sót (chốt yếu: vế điều kiện thừa; ca test không phân biệt cách làm tròn) (#549).

Thêm hai bẫy đã ghi: một câu khai khớp tiêu chí GRRAS 11 chỉ do tình cờ; K15 bỏ lọt cụm «còn thấp».

**Nhận định:** nhiều chốt K17/K18/K15 kiểm theo từ khoá và cấu trúc câu, không kiểm ngữ nghĩa. Kiểm đột biến giảm rủi ro
xanh giả nhưng không loại hết. Chất lượng nội dung vẫn cần người đọc hoặc hội đồng. Tốc độ lộ lỗi (~3/ngày) cho thấy hệ
đang trưởng thành, chưa ổn định.

### 3.6 Độ phủ thiết kế và phương pháp

- Sổ biến thể có 17 mã. Có kịch bản trọn vòng: before_after, competing_risks, count_outcome, crossover, ITS,
  method_agreement, propensity_weighting, quasi_experimental, repeated_measures, stepped_wedge (10/17).
- **Chưa có kịch bản trọn vòng (7/17):** single_arm, n_of_1, case_series, mendelian_randomization, scoping_review,
  umbrella_review, network_meta_analysis. Chưa chứng minh được hệ đưa các thiết kế này tới G10.
- Phần còn lại của đánh giá G6 (phương án (b)):
  - hồi quy thứ bậc odds tỷ lệ một phần (partial PO);
  - Cox phân tầng/theo thời gian — SAP khai cách xử lý khi vi phạm giả định, nhưng máy fail-closed nên đề tài thứ bậc
    như C1a sẽ bị chặn nếu vi phạm Brant;
  - truyền nhãn «thăm dò» và p đã hiệu chỉnh đa so sánh sang G7;
  - G6-AUTO-06.
  Đ5b đã hoãn theo quyết định.
- 17 phương pháp ngoài phạm vi máy, gồm: ghép cặp điểm xu hướng (PSM), IPTW kết hợp sống còn/đo lặp, gộp mạng lưới, Bayes,
  zero-inflated/hurdle, nhị thức âm hỗn hợp, Passing–Bablok, Deming, CCC, Bland–Altman đo lặp. Hệ khai minh bạch và chỉ
  đường R, nhưng không chạy được trong dây chuyền.

### 3.7 Độc lập người ký và phản biện

- Khoá công Ed25519 đã có cho 5 vai (PI, STATISTICIAN, IRB, DATA_MANAGER, INDEPENDENT_PEER_REVIEWER), nhưng chữ ký `ed1`
  **chưa bắt buộc**. HMAC đối xứng không chứng minh được người ký độc lập với chủ nhiệm.
- Bác sĩ kiêm mọi vai, nên trong hệ không có cách mật mã nào chứng minh tính độc lập của G8 (phản biện) hay G2 (Hội đồng
  Đạo đức). Độc lập thật chỉ đến từ người ngoài. Hệ đã đòi báo cáo phản biện thật ở G8, đúng hướng.

### 3.8 Hội đồng Khoa học máy chưa có biên bản cho bản hiện hành

4 ô HDKH (tính khoa học) ⚪ ở cả hai đề tài. Triệu tập dùng Batch API, có phí, nên là quyết định của bác sĩ. Việc này xếp
sau khi CAPA đóng, vì phải họp trên bản đã khoá lại.

### 3.9 Hồ sơ và nhất quán — mức nhẹ

- `verify_exports_integrity.py`: 0 lỗi, 23 cảnh báo, gồm:
  - 2 chỗ nghi địa chỉ email trong danh mục hồ sơ Hội đồng Đạo đức BTM (một ở bản lưu `_sao_luu`);
  - khoảng 15 tài liệu BTM thiếu nhãn trạng thái — đi theo làn CAPA BTM, vì G3 khoá v1 (P-13).
- Chỗ trống: C1a 539 (439 nhãn chưa điền), BTM 392 (364). Phần lớn là ô của người: họ tên nhóm, chữ ký, ngày, mã đăng ký.
- BTM: hợp đồng SAP máy đọc cũ hơn SAP (sẽ lập lại khi G4 được sinh lại); α chỉ ghi ở 1 nơi (chưa so được).
- Governor: 3 yêu cầu ⚪ (R-13, R-14, R-16) vì kết quả kiểm chứng cũ, không phải hỏng.
- Lệnh gợi ý sai: hòm việc / `tu_de_xuat_viec.py` (dòng C1a G0) gợi ý `capa.py xem --study … --ma CAPA-…`, nhưng
  `capa.py xem` không có cờ `--ma` (mã CAPA là đối số vị trí). Chạy theo gợi ý ⇒ `unrecognized arguments: --ma`.
- Bảng điểm nội bộ (không phải thang quốc tế): BTM 86,1/100; C1a 74,7/100.

### 3.10 Ranh giới đã chốt (không phải lỗi, nhưng cần nói rõ)

- Kiểm chéo SPSS/R chỉ tư vấn (ranh giới bác sĩ 14/11). Bộ máy Python là nguồn số duy nhất có hiệu lực chặn.
- `clinical_runtime/` chưa phải hệ chạy trên dữ liệu bệnh nhân thật. `chronic-care-clinic-os` tự khoá
  `BLOCKED_FOR_PRODUCTION`.

## 4. Lối ra — ai làm, theo thứ tự

| # | Việc | Ai | Điều kiện |
|---|---|---|---|
| 1 | Gỡ mâu thuẫn BTM G0/G3: hệ mở phiên bản mới rồi khoá lại, HOẶC người ghi `ly_do_khong_mo` | 🤖 / 👤 (gói 8 thành phần) | Trước mọi việc BTM khác |
| 2 | C1a: phân xử 110 cặp trích dẫn (chế độ agent, không API), bổ sung toàn văn, khoá G0 v2 | 🤖 | Trước hạn CAPA 20/12 |
| 3 | C1a: PI chốt lại PICO (G0-HUMAN-07) trên v2 | 👤 gói ký | Sau #2 |
| 4 | Thêm nhịp thi hành cho Governor (lượt tự nhận việc 🤖 an toàn, ngoài thẩm quyền người) | 🤖 (thiết kế cần bác sĩ duyệt) | Có thể làm song song |
| 5 | Partial PO + Cox phân tầng/theo thời gian; nhãn thăm dò sang G7; AUTO-06 | 🤖 | Theo phương án (b) đã duyệt |
| 6 | Kịch bản trọn vòng cho 7 biến thể còn thiếu | 🤖 | Theo nguyên tắc dự thảo (iii) |
| 7 | Bắt buộc `ed1` cho cổng cứng | 👤 quyết định | Cần khoá riêng ra khỏi Mac trước |
| 8 | Hội đồng Khoa học máy trên bản đã khoá lại | 👤 duyệt chi phí | Sau khi CAPA đóng |

## 5. Năm mục báo cáo

1. **Probe:** chạy các bộ đo của chính hệ trên dữ liệu thật hôm nay: `study_readiness`, `buoc_dang_mo`,
   `governor_nghien_cuu luot/lop-he/hien-chuong`, `tam_nguyen_tac_de_cuong` (317 phép đo C1a), `tieu_chuan_hoan_thien`,
   `verify_exports_integrity`, `capa xem`, `gh run list`. Đối chiếu chéo Governor với `capa xem` (lộ mâu thuẫn ở 3.2) và
   sổ biến thể với danh sách kịch bản CI (lộ 7/17 ở 3.6).
2. **Test:** không thêm test (đánh giá chỉ đọc). Bằng chứng test hiện có: CI y khoa xanh trên `8bb93216` (hermetic,
   39 kịch bản giả lập, kiểm đột biến); CI gốc xanh trên `57141391`.
3. **Audit:** chạy lại hôm nay, không dùng kết quả cũ. Không có thay đổi mã nên không có bản «sau khi sửa».
4. **Citation verification:** không áp dụng — đánh giá không đưa PMID/DOI mới. Các PMID trong định nghĩa 8 nguyên tắc
   là của công cụ, không kiểm lại trong lượt này.
5. **Giới hạn còn lại:**
   - Đây là đánh giá bằng máy trên các phép đo hệ đang có. Ô ⚪ không phải đạt.
   - Không đọc lại toàn văn đề cương từng chữ, nên chất lượng ngữ nghĩa nội dung không được chấm.
   - `tu_de_xuat_viec.py` vượt 110 giây khi chạy tiền cảnh. Đã chạy lại ở nền tới hết: các việc nghiên cứu khớp bảng
     hòm việc sinh sẵn.

Cần bác sĩ kiểm chứng.
