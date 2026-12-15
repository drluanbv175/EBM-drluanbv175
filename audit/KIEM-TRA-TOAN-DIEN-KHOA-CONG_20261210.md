# Kiểm tra toàn diện, trung thực — khoá cổng · khoá đề tài · Study Lock (10/12/2026)

> Yêu cầu của bác sĩ (09/12/2026, nguyên văn): «Sau khi tất cả PR khoá các cổng của hệ thống nghiên cứu y khoa xanh,các
> cổng đã khoa;Hãy kiểm tra lại cho tôi một cách toàn diện trung thực đảm bảo vấn đề đã được hoàn thiện tốt nhất;Một cổng
> được khóa khi đạt chuẩn của cổng đó; một nghiên cứu được khóa khi toàn bộ các cổng đã được khóa và vượt qua kiểm tra cuối
> cùng về tính khoa học, đạo đức, chất lượng, truy vết và khả năng tái lập.Sau đó sẽ là Khóa hệ thống nghiên cứu (Study
> Lock / Research Lock)»
>
> Nền đo: repo y khoa `fa1dab7e` (sau #578), repo gốc `b2c41578`. Mọi số dưới đây đo sống ngày 10/12/2026 (+07).
> Cần bác sĩ kiểm chứng.

## 1. Kết luận theo ba tầng

| Tầng | Định nghĩa của bác sĩ | Kết quả đo | Trạng thái |
|---|---|---|---|
| Khoá **hệ** cổng G0–G10 (năng lực hệ) | bộ chấm của từng cổng đạt chuẩn, có chốt máy | 11/11 PR khoá hệ đã vào nhánh chính (0 PR khoá cổng còn mở ngoài #592); kiểm chứng hệ thống R-01…R-29 **29/29 🟢**; sổ đột biến 3.399 mục, 0 mã trùng | 🟢 đạt — trừ lượt đột biến định kỳ CI trên nền sau #578 (mục 3) |
| Khoá **cổng theo đề tài** | cổng đạt chuẩn của chính nó (`chuan_khoa`) + phiên bản bất biến (`so_khoa`) | C1a: G0/G1/G3 có khoá nhưng **cả ba CHUA_DAT**; BTM: G0 khoá **CHUA_DAT**, G1/G3 ⏳ chờ G0; cả hai **0/6** cổng cứng có chữ ký | 🔴 chưa đạt |
| Khoá **đề tài** (năm trục) | mọi cổng khoá + khoa học · đạo đức · chất lượng · truy vết · tái lập | không đề tài nào có đủ cổng khoá; **chưa có công cụ đo năm trục** | 🔴 chưa đạt · ⚪ chưa đo được |
| Study Lock / Research Lock | sau khi đề tài khoá | chưa tới lượt | — |

**Câu trả lời thẳng:** các PR khoá **hệ** đã xanh và đã gộp, nhưng **chưa có cổng nào của hai đề tài thật đạt chuẩn hiện hành**.
Vì vậy chưa thể nói «các cổng đã khoá» theo định nghĩa của bác sĩ.

## 2. Khoá cổng theo đề tài — chi tiết đo

Lệnh: `python tools/chuan_khoa.py kiem-toan --study <mã>`, `tools/study_readiness.py`, `tools/buoc_dang_mo.py`, `tools/so_khoa.py phien-ban`.

### C1a — `hai-long-benh-nhan-C1a-BVQY175`
| Cổng | Phiên bản khoá | Chấm sống | `chuan_khoa` | Lý do |
|---|---|---|---|---|
| G0 | v2 (08/12 12:54Z, dấu 0b1fb69f…) | DRAFT_READY | CHUA_DAT | T4 còn lược đồ v1 (chuẩn G0-2026.2 đòi v2) · thiếu COMET (G0-HUMAN-09) · CAPA-20261203-01 còn mở ở G0 |
| G1 | v2 | DRAFT_READY | CHUA_DAT | tiền đề G0 chưa đạt (G1-AUTO-01) · CAPA-20261203-01 |
| G3 | v2 | DRAFT | CHUA_DAT | tiền đề G0/G1 (G3-AUTO-01) · CAPA-20261203-01 |
| G4 | — | DRAFT | — | **có chữ ký nhưng hết hiệu lực khi chấm sống** (nội dung đổi sau ký) |
| G2, G5–G10 | — | dự thảo/chưa chạy | — | 0/6 cổng cứng ký |

### BTM — `btm-dtd2-ngoai-tru-BVQY175`
| Cổng | Phiên bản khoá | Chấm sống | `chuan_khoa` | Lý do |
|---|---|---|---|---|
| G0 | v1 (02/12) | PASS_G0_CONFIRMED | CHUA_DAT | T4 lược đồ v1; NTC-G0-2/NTC-G0-6 ⚪ chưa đo được |
| G1 | v2 | PASS | ⏳ | chờ G0 khoá lại theo CAPA |
| G3 | v1 | PASS | ⏳ | chờ G0, G1 |
| G2, G4–G10 | — | dự thảo/chưa chạy | — | 0/6 cổng cứng ký |

**Lệch đo lường (lỗi hệ, đã ghi vào CAPA BTM):** bộ chấm G0 miễn tiến cứu cho BTM (khoá trước ngày hiệu lực ⇒ PASS),
còn `chuan_khoa`/`kiem-toan` áp chuẩn mới ⇒ CHUA_DAT. Theo định nghĩa 09/12 («đạt chuẩn của cổng»), lấy phép đo chặt.

## 3. Đột biến định kỳ trên CI — nguyên nhân thật của lượt đỏ ở #578
- #578 (G5-2026.3) gộp khi «dot-bien mảnh 3» bị **huỷ ở phút 60** (trần job); `ci-ok` (check bắt buộc duy nhất) xanh.
- Đo lại **848/848 đột biến** của đúng mảnh đó trên Mac (worktree dùng một lần, môi trường như CI): **848 bị bắt, 0 sống
  sót, 0 treo**, dài nhất 11,8 s. ⇒ Đỏ là **hết giờ**, không phải lỗ hổng chốt.
- Thời gian thật CI 4 mảnh (#578): 31 · 43 · >60 · 27 phút. Mô hình «giờ chạy cả tệp đo trên Mac» dự báo mảnh 3 là NHẸ ⇒
  mô hình đó **không dự báo được CI**, nên bản cân mảnh theo giờ KHÔNG đưa vào #592 (để ở
  `~/.ebm-worktrees/_banva-can-manh-thoi-gian-20261210/`).
- Gốc: tổng việc đột biến ≈ 4 × 45 phút CI và tăng theo mỗi lần khoá hệ thêm cổng. Sửa bền = thêm mảnh hoặc nâng trần
  `dot-bien-dinh-ky` (đổi workflow ⇒ TQ-09; lời «nâng trần hợp lí» 09/12 chỉ áp cho offline-ci).

## 4. Việc đã làm trong lượt kiểm tra này
1. **CAPA-20261209-01 (VD-07 «thay đổi sau khi khoá», ICH E6(R3))** đã mở cho **cả hai đề tài**, đang **DANG_KHAC_PHUC**:
   nguyên nhân gốc 5 tại sao, ảnh hưởng (người tham gia/dữ liệu/kết quả: không), danh sách khâu do máy tính
   (`phan_tich_tac_dong.py`): G0 gốc → G1, G3 đã khoá phải mở lại; 4 khắc phục + 2 phòng ngừa. Sao lưu QMS trước khi ghi:
   `~/.ebm-worktrees/_saoluu-qms-capa-g0-20261210/`.
2. **T4 lược đồ v2** cho hai đề tài soạn CHỈ từ T3 + T4 v1 (không thêm nguồn ngoài) — `kiem_khoang_trong` **0 lỗi**.
3. **Diễn tập trọn chuỗi trên bản sao** (đã gỡ): sau T4 v2 + dựng lại A1 ⇒ G0 **18/19** tiêu chí, chỉ còn G0-HUMAN-09;
   dán khối COMET ⇒ HUMAN-09 ✅, HUMAN-07 cần PI xác nhận lại (dấu vân tay đổi — đúng thiết kế).
4. #592 (bỏ điểm nóng SHA sổ đăng ký agent) đã gộp nền, đẩy `d2aebb9c`, GitHub báo gộp được, đang chạy CI.
5. Kiểm chứng toàn hệ trên `fa1dab7e`: R-01…R-29 29/29 🟢.

## 5. ĐÃ QUYẾT 10/12/2026 — bác sĩ: «Audit sau sửa chọn A (khuyến nghị)» ⇒ ĐÃ THI HÀNH
- `so_khoa.py mo` đã chạy: C1a G0 v3 · G1 v3 · G3 v3; BTM G0 v2 · G1 v3 · G3 v2 (bản khoá cũ bất biến ở `qms/luu_tru/`).
- T4 v2 ghi vào hồ sơ, A1 dựng lại (chỉ văn bản) ⇒ G0 hai đề tài **18/19**: G0-AUTO-09 ✅, còn G0-HUMAN-09 (gói ký mục 6).
- PR dữ liệu: medical-ebm-automation#593 (6 tệp G0). Lỗi nhãn §3 phát hiện khi dựng lại (nhãn theo cấu hình lúc dựng,
  không theo lượt tra) ⇒ sửa tại nguồn: medical-ebm-automation#594 (12/12 đột biến bị bắt).

_Bản trình gốc (giữ để truy vết):_ Bước kế tiếp của CAPA là mở phiên bản mới G0/G1/G3 (`so_khoa.py mo`) — `buoc_dang_mo.py` ghi đây là «việc HỆ». Lệnh
này trên hồ sơ thật **bị bộ phân loại tự động của Claude Code từ chối**. Máy không lách.
- **Lựa chọn A (khuyến nghị):** cho phép một lần lệnh `so_khoa.py mo` (thêm quyền Bash) ⇒ máy chạy 6 lệnh, ghi T4 v2,
  dựng lại A1, mở PR dữ liệu, chuẩn bị gói ký.
- **Lựa chọn B:** bác sĩ tự chạy 6 lệnh trong thư mục `medical-ebm-automation` (mẫu, thay `<mã>` bằng C1a/BTM, `<GN>`
  bằng G0, G1, G3):
  `~/.ebm-venv/bin/python tools/so_khoa.py mo --study <mã> --cong <GN> --capa CAPA-20261209-01 --ly-do "Thay phiên bản G0 theo chuẩn G0-2026.2 — CAPA-20261209-01 (VD-07)" --vai bac_si --ma PI --nguyen-nhan quyet_dinh_bac_si --loi-bac-si "Với cổng G0 đạt các tiêu chuẩn tốt nhất,đạt tiêu chuẩn quốc tế hãy khoá cổng giúp tôi"`
- **Lựa chọn C:** hoãn — khoá G0 hiện có vẫn là phiên bản hiện hành nhưng **không đạt chuẩn**; mọi cổng sau không được
  trình ký theo nguyên tắc tổng.
- Hệ quả của A/B: G0/G1/G3 của hai đề tài thành «đang mở phiên bản mới» cho tới khi gói ký (mục 6) xong. Đảo ngược: phiên
  bản cũ còn nguyên trong `qms/luu_tru/`. Riêng C1a: khoá lại G0 chỉ được sau khi CAPA-20261203-01 đóng (hạn 20/12).

## 6. Gói ký đã chuẩn bị (TQ-02) — bước 5 đã xong, gói này là bước hiện hành
(1) Bác sĩ xác nhận trong chat khối bộ kết cục cốt lõi dưới đây (máy chép nguyên văn vào `gate_params.G0`);
(2) PI tự chạy `python3 tools/xac_nhan_lai_cong.py --study <mã> --gate G0 --xac-nhan` (gõ DONG-Y);
(3) máy `so_khoa.py chup --ghi`, rồi chấm/khoá lại G1, G3.

| Đề tài | Kết quả tra COMET (08/12) | Bộ gần nhất | Lý do không dùng |
|---|---|---|---|
| C1a | có, không dùng | Poitras 2026, *J Patient Rep Outcomes* 10:205 — doi:10.1186/s41687-026-01159-1 (PMID 43000582) | đo TRẢI NGHIỆM ở CHĂM SÓC BAN ĐẦU; đề tài đo HÀI LÒNG ngoại trú bệnh viện theo QĐ 56/QĐ-BYT |
| BTM | có, không dùng | ICHOM Diabetes Standard Set — Nano 2020, *Diabet Med* 37(12):2009-18 — doi:10.1111/dme.14286 | bộ gồm kết cục sức khoẻ; kết cục chính của đề tài là chỉ số QUÁ TRÌNH (xét nghiệm đủ UACR + creatinin) |

Tệp đầy đủ (kèm «kết cục quan trọng với người bệnh»): `~/.ebm-worktrees/_banva-capa-g0-20261210/t4v2/de_xuat_comet_<mã>.json`.

## 7. Việc hệ máy làm tiếp (không cần thẩm quyền)
- Công cụ **khoá đề tài năm trục** (khoa học · đạo đức · chất lượng · truy vết · tái lập): đòi `chuan_khoa` DAT mọi cổng
  áp dụng, gom chốt hiện có theo trục, ô chưa có phép đo ⇒ ⚪ (không bao giờ xanh). Đây cũng là phòng ngừa #1 của CAPA.
- In tiến độ từng đột biến vào log CI để hiệu chỉnh cân mảnh bằng thời gian THẬT của CI.

## 8. Kiểm chứng trích dẫn
Theo PubMed (10/12/2026) + Crossref; rút bài: `check_citation_retraction.py` chuỗi 3 tầng — 5/5 PMID ✅ không rút.
- PMID 43000582 — Poitras ME và cs. 2026 — [doi:10.1186/s41687-026-01159-1](https://doi.org/10.1186/s41687-026-01159-1)
- Nano J và cs. 2020 (Crossref; idconv không trả PMID) — [doi:10.1111/dme.14286](https://doi.org/10.1111/dme.14286)
- PMID 36272764 — KDIGO 2022 Diabetes in CKD — [doi:10.1016/j.kint.2022.06.008](https://doi.org/10.1016/j.kint.2022.06.008)
- PMID 32992600 — Li Y và cs. 2020 (SR hài lòng ngoại trú, TQ) — [doi:10.3390/ijerph17197070](https://doi.org/10.3390/ijerph17197070)
- PMID 40995744 — Tura MR và cs. 2025 (SR/MA, Ethiopia) — [doi:10.1177/00469580251371387](https://doi.org/10.1177/00469580251371387)
- PMID 41345917 — Albekery MA và cs. 2025 (SR/MA xét nghiệm UACR) — [doi:10.1186/s12882-025-04672-5](https://doi.org/10.1186/s12882-025-04672-5)

## 9. Giới hạn
- PASS kỹ thuật không thay IRB/PI/thống kê viên/phản biện độc lập. Không có chữ ký nào được máy tạo.
- Số đo đột biến lại là trên Mac (nhanh hơn máy CI ≈ ≥ 1,8×); kết luận «0 sống sót» đúng cho mảnh đó, còn thời gian CI
  phải đo trên CI.
- `kiem_chung_he_thong` đo năng lực hệ, không đo tiến độ đề tài.

Cần bác sĩ kiểm chứng.
