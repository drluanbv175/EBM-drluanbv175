# Gói quyết định sau vòng kín Hội đồng Khoa học máy — đề tài btm-dtd2-ngoai-tru-BVQY175 (12/12/2026)

> Người quyết: chủ nhiệm đề tài (kiêm vai thống kê viên khi được phân công). Hội đồng máy là TƯ VẤN — không thay
> Hội đồng Khoa học/Hội đồng Y đức thật, không mở/chặn cổng, không ký.

## Hệ đã làm xong phần của mình

- **Quy chế** QC-HDKH-4.2 (yk #624, gộp 04d040de). Hiệu chuẩn ĐẠT: độ nhạy 7/7, độ chính xác nhận xét 1,0 (đối chứng 11/11).
- **Vòng kín trên đề cương thật**, 4 vòng:
  - Bản đầu `d57fcb5f…` (1200 dòng), qua `34a061ad…` và `9d0f7750…`, tới bản hiện hành `e758d5ee3286…` (1210 dòng).
  - Tổng cộng 42 thay thế đã qua rào liêm chính: không số mới, không trích dẫn mới, không chạm vùng đã khoá.
- **Kết luận vòng 4** (luật cố định): «Thông qua phần thuộc thẩm quyền nhóm soạn thảo — còn dữ kiện/quyết định của người có thẩm quyền».
  - Biên bản: `medical-ebm-automation/exports/btm-dtd2-ngoai-tru-BVQY175/hoi_dong_khoa_hoc/BIEN_BAN_HDKH_btm-dtd2-ngoai-tru-BVQY175_20261212_e758d5ee.md`.
- **Chốt cuối `tham-dinh-dau-ra`: ĐẠT, 0 lỗi đỏ.**
  - R1: 62 TLTK, 51 PMID khớp tiêu đề/DOI/tập/trang.
  - R2: không PII. R3: không vượt cổng. R4: mọi mức khuyến cáo khớp nguyên văn KDIGO 2022/2024, ADA 2026.
  - Chốt máy K1–K22: `dat: true`.
- **Kiểm rút bài 12/12/2026:**
  - 51/51 PMID «ok», PubMed đã lấy được bản ghi, kèm nền Retraction Watch.
  - 11 DOI tạp chí trong nước: Crossref lấy được cả 11 bản ghi, không có quan hệ rút/sửa; không có trong Retraction Watch.
- **Chi phí API:** sổ tháng 16,69/17,94 USD. Vòng 2–4 chạy bằng agent, không tốn API.

## Thứ tự bắt buộc của hệ (đo bằng `buoc_dang_mo.py`)

- Khâu đang mở: **G2**. Còn thiếu G2-AUTO-05, G2-HUMAN-01, G2-HUMAN-02 (dữ kiện PI/IRB).
- G4 và G6 «chưa được làm tiếp» cho tới khi G2 khoá.
- G3 đã khoá ngoài thứ tự.
- Vì vậy mọi thay đổi kế hoạch phân tích (SAP, G4) chỉ được ÁP sau khi G2 khoá. Chủ nhiệm có thể QUYẾT NỘI DUNG ngay để hệ áp đúng lượt.

---

## QĐ-1 · Ngày nộp Hội đồng (F06 — kết quả chấm độ giá trị nội dung) · TQ-01

- **Câu hỏi:** giữ ngày nộp 14/12/2026 (dòng 345) hay lùi đến khi chấm CVI xong?
- **Căn cứ:**
  - `pha_cong_cu/phieu_cvi.csv` có 43 mục × 5 chuyên gia, **0 ô đã chấm**; việc 3.9 ghi «chưa».
  - Đề cương cam kết nộp kèm biên bản chấm CVI.
  - Quyết định G1 ngày 20/11/2026, Q1: «Chạy xong rồi mới nộp».
- **Lựa chọn:**
  - (a) Lùi ngày nộp tới khi 5 chuyên gia chấm xong và hệ tính I-CVI/S-CVI.
  - (b) Nộp 14/12 không kèm CVI. Trái Q1 đã duyệt.
  - (c) Hoãn quyết.
- **Khuyến nghị:** (a). Nên làm QĐ-2 TRƯỚC khi gửi phiếu chấm, vì sửa phiếu làm đổi tập mục cần chấm.
- **Hệ quả:**
  - (a): lùi mốc nộp; phải sửa dòng 343 và 345. Máy sửa sau khi có ngày mới.
  - (b): Hội đồng nhận đề cương thiếu phần đã cam kết, nguy cơ trả lại.
- **Đảo ngược/chi phí:** đảo được; không tốn API.
- **Hạn:** trước 14/12/2026.
- **Lệnh ghi:** bác sĩ nói ngày nộp mới; máy sửa dòng 343 và 345 qua vòng biên tập, rồi chấm CVI khi `phieu_cvi.csv` có điểm.

## QĐ-2 · Một CAPA mở G3 phiên bản 2 cho phiếu trích (F02 + F05a) · TQ-01 + TQ-04

- **Câu hỏi:** có mở G3 (đã khoá v1) qua MỘT CAPA để sửa phiếu thu thập và bảng biến cho hai vấn đề sau không?
  - **F02:** phiếu chỉ giữ 6 ô creatinin và 4 ô UACR, nên mất kết quả ở giữa. Quy tắc xếp nhóm ở Bảng 2.1 lại cần «2 kết quả bất thường cách nhau ≥ 90 ngày».
  - **F05a:** cần trường mã giả danh bác sĩ phụ trách chính để tính sai số chuẩn theo cụm bác sĩ.
- **Căn cứ:**
  - Biên bản HĐKH vòng 1 (F02, F05).
  - F02 đảo quyết định B1 chủ nhiệm duyệt 28/10/2026, nằm trong bộ biến G3 v1 (bản lưu `qms/luu_tru/G3/v1`).
  - Luật P-13: cổng đã khoá chỉ thay bằng phiên bản mới qua CAPA.
- **Lựa chọn:**
  - (a) Ghi MỌI kết quả creatinin/UACR năm 2026 dạng dài (một dòng mỗi kết quả; máy tính eGFR từng kết quả), cộng trường mã giả danh bác sĩ.
  - (b) Giữ 6/4 ô, thêm khối phụ cho các kết quả vượt số ô, cộng trường mã giả danh bác sĩ.
  - (c) Không mở G3: giữ nguyên, nêu hạn chế ở mục 3.7. Chiều lệch: xếp thiếu nhóm nghi/xác nhận bệnh thận mạn ở người được xét nghiệm nhiều lần.
  - (d) Hoãn.
- **Khuyến nghị:** (a). Xếp nhóm đúng định nghĩa KDIGO cần mọi cặp kết quả; dạng dài đơn giản hơn khối phụ. Gộp F05a vào cùng CAPA để chỉ mở G3 một lần.
- **Hệ quả:**
  - Sinh lại phiếu (Phụ lục C), bảng biến (Phụ lục D) và các biến phái sinh egfr_k, phan_loai_btm và biến chỉ định.
  - Đổi số trường cần chấm CVI («43 trong 77 trường»). Vì vậy phải làm trước QĐ-1.
  - SAP mục «Cụm» đổi ở G4 (xem QĐ-3).
- **Đảo ngược/chi phí:** bản v1 giữ nguyên trong lưu trữ băm; không tốn API.
- **Hạn:** trước khi gửi phiếu chấm CVI.
- **Lệnh ghi:** bác sĩ nói «QĐ-2: (a)/(b)/(c)». Máy mở CAPA (`python3 tools/capa.py mo --study btm-dtd2-ngoai-tru-BVQY175 …`), rồi `python3 tools/so_khoa.py mo --study btm-dtd2-ngoai-tru-BVQY175 --cong G3 --capa <mã> …`, sửa tại nguồn G3, kiểm, khoá v2.

## QĐ-3 · Nội dung thay đổi kế hoạch phân tích (F11, F20, F22, F10) · TQ-04

- **Câu hỏi:** duyệt nội dung bốn thay đổi SAP dưới đây để hệ áp khi tới lượt G4 (sau khi G2 khoá)?

| Mã | Thay đổi đề xuất | Căn cứ | Khuyến nghị |
|---|---|---|---|
| F11 | Giữ trong mẫu số Phụ 3b người đang có SGLT2i trong đơn mà eGFR gần nhất < 20; báo riêng số người này | KDIGO 2022 [40], điểm thực hành 1.3.6 (đã đối chiếu toàn văn): tiếp tục SGLT2i khi eGFR < 20 trừ khi không dung nạp hoặc đã điều trị thay thế thận | Chấp nhận |
| F20 | Phương pháp gán dữ liệu thiếu: biến liên tục giữ PMM; biến nhị phân dùng logistic; biến định danh nhiều mức (nhóm đối tượng, phòng khám chính) dùng đa danh; phần mềm gói mice của R | Lý do chọn PMM ở dòng 439 sai về phương pháp. PMM trên mã số nguyên của biến định danh ngầm coi mã có thứ tự | Chấp nhận |
| F22 | Thêm phân tích độ nhạy ĐN12: Phụ 1 chỉ trên người có đủ cả UACR và creatinin, kèm KTC 95% Wilson | Mẫu số Phụ 1 hiện bất đối xứng; chiều lệch đã khai ở dòng 381 và 792. ĐN12 là thống kê mô tả, không thêm biến | Chấp nhận |
| F10 | Mức tối thiểu: đếm người đang dùng ACEi/ARB mà mọi UACR năm 2026 đều < 30 mg/g, tách theo hai biến gộp sẵn có (`ma_btm_ghi_nhan`, `ma_than_mo_rong`). KHÔNG mở rộng phạm vi trích trước 2026 | KDIGO 2022 [40]: ACEi/ARB làm giảm albumin niệu, nên tỷ lệ điều trị bị ước lượng thấp. Tách riêng từng mã E11.2/N08.3/R80 thì phải sửa phiếu; dùng UACR trước 2026 thì phải sửa hồ sơ đạo đức | Chấp nhận mức tối thiểu |

- **Lựa chọn:**
  - (a) Duyệt cả bốn như khuyến nghị.
  - (b) Duyệt từng mục.
  - (c) Không đổi SAP: các hạn chế đã khai ở Bảng 2.1/3.7 vẫn đứng.
  - (d) Hoãn tới G4.
- **Khuyến nghị:** (a).
- **Hệ quả:**
  - Sau khi G2 khoá, hệ sinh lại SAP (G4), mục 2.6.5, Phụ lục A, Bảng 3.5/3.6, rồi cột biện pháp ở dòng 381, 383, 787, 792.
  - Nếu Hội đồng Y đức đã duyệt đề cương trước đó thì nộp bản sửa đổi.
- **Đảo ngược/chi phí:** đảo được tới khi ký G4; không tốn API.
- **Hạn:** trước ký G4.
- **Lệnh ghi:** bác sĩ nói «QĐ-3: (a)» hoặc từng mã. Máy ghi nguyên văn vào `hoi_dong_khoa_hoc/QUYET_DINH_CHU_NHIEM_HDKH_20261212.md`, theo lệ tệp `QUYET_DINH_CHU_NHIEM_N2_01_20261122.md`.

## QĐ-4 · Nghĩa chữ «phòng» trong quyết định B6 (N2_04) · TQ-01

- **Câu hỏi:** quy tắc B6 (28/10/2026) «Phòng có nhiều lượt nhất; bằng nhau thì lấy lượt cuối» đếm theo NHÓM phòng (nội tiết / nội chung / khác) hay theo TỪNG mã phòng?
- **Căn cứ:**
  - Biến `phong_kham_chinh` chỉ có ba mức (câu 21, Phụ lục C).
  - Đề cương vòng 3 đã viết theo nghĩa nhóm (dòng 331, ghi chú dưới Bảng E.1).
  - `SOP_TRICH_HO_SO_btm-dtd2-ngoai-tru-BVQY175.md` mục 6.3 B (dòng 110) vẫn ghi «phòng có nhiều lượt khám nhất».
- **Lựa chọn:** (a) nhóm phòng; (b) từng mã phòng; (c) hoãn.
- **Khuyến nghị:** (a), vì khớp biến ba mức và không phải sửa phiếu đã khoá.
- **Hệ quả:**
  - (a): máy đồng bộ SOP mục 6.3 B.
  - (b): máy sửa một cụm ở dòng 331 và SOP.
- **Đảo ngược/chi phí:** đảo được, chi phí thấp.
- **Hạn:** trước khi khoá SOP.
- **Lệnh ghi:** bác sĩ nói «QĐ-4: (a)/(b)».

## QĐ-5 · Dữ kiện tổ chức thật (không phải lựa chọn — chỉ chủ nhiệm có) · TQ-01

| Dữ kiện | Dùng ở | Hạn | Chặn nộp? |
|---|---|---|---|
| Họ tên, đơn vị của 4 vai trong danh sách cán bộ (dòng 48–51 còn «………»); ưu tiên người ngoài Khoa C1a cho vai người trích lại và vai quản lý dữ liệu (biện pháp 6, dòng 497) | Danh sách cán bộ; Hội đồng thẩm định tính độc lập | Trước nộp | Có |
| Văn bản xác nhận của đơn vị bảo mật về phạm vi dữ liệu nhóm quân nhân (F27) | Điều kiện tiên quyết mục 2.2, bước 7 | Trước lập khung mẫu | Không (đề cương đã ghi: chưa có thì không lập khung mẫu) |
| Danh mục mã khoa và mã phòng khám trên eHospital của Khoa Khám bệnh; Khoa này có trùng Khoa Khám bệnh C1a không (F47) | Sổ khung mẫu; bảng ánh xạ ba nhóm phòng (Phụ lục E) | Trước xuất danh sách | Không |

---

## Việc máy tự làm tiếp (không cần quyết)

- **R5 (🟡):** chú giải ký hiệu mức khuyến cáo (KDIGO: số = độ mạnh, chữ = độ chắc chứng cứ; ADA: chữ = mức chứng cứ). Đưa vào vòng biên tập tới, vùng mở ở mục 1.3.
- **Tên tệp hình:** `bieu-bang/hinh-5-1.png` và `bieu-do-5-1…5-4.png` còn mang số chương cũ. Hai dòng 508 và 715 nằm trong vùng khoá, nên sửa cùng lượt sinh lại Chương 3 sau G4.
- **Sau QĐ-1…QĐ-4:** sinh lại đúng thứ tự G2 → (G3 v2 nếu QĐ-2) → G4, rồi chạy lại hội đồng máy trên bản mới.

Cần bác sĩ kiểm chứng.
