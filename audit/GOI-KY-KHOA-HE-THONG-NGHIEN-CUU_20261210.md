# GÓI KÝ — Khoá hệ thống nghiên cứu (Research Lock) · 10/12/2026

> Bác sĩ, nguyên văn (10/12/2026): «Hoàn thiện hệ thống nghiên cứu với các vấn đề còn lại sau khi khóa các cổng và sau đó
> Khóa hệ thống nghiên cứu (Study Lock / Research Lock).»
>
> «Khoá hệ thống» ở đây là khoá **bộ máy nghiên cứu**: công cụ, cấu hình, agent và test của repo y khoa. Lệnh dùng là
> `tools/khoa_he_thong.py`, với 8 điều kiện; điều kiện nào ở ⚪ thì không bao giờ được tính là đạt. Đây **không** phải khoá
> đề tài: đề tài khoá bằng `khoa_de_tai.py`, cần đủ năm trục và số liệu thật. Cần bác sĩ kiểm chứng.

## 1. Trạng thái đo (10/12/2026, cây chính repo y khoa HEAD f9e8f077)

Kết luận: **🔴 CHUA_DAT**. Theo luật, máy không được ghi khoá khi kết luận chưa đạt.

| # | Điều kiện | Kết quả | Vì sao / còn gì |
|---|---|---|---|
| 1 | Bốn lớp hệ của Research Governor | 🔴 | kiểm chứng hệ thống 29/29 🟢 · quy chuẩn 7 🟢 · giám sát agent: GS-02 lệch bản sao (tự hết khi #598/#599 gộp) · YC: 17 🟢, 🤖 YC-06 (máy đang làm) + YC-17 (1 engine chờ chi API), 👤 7 mục chờ lời bác sĩ (§3) |
| 2 | Tiêu chuẩn hoàn thiện agent · điều phối · công cụ | 🟢 | agent 64/64 · điều phối 13/13 · công cụ 6/6 |
| 3 | Mọi bộ nguyên tắc đã khoá bằng lời bác sĩ | 🟢 | 8/8 |
| 4 | Không còn CAPA hệ thống mở | 🟢 | 2/2 đã đóng hoặc huỷ |
| 5 | Sổ đột biến hợp lệ | 🟢 | 3429 đột biến, mỗi đoạn mã khớp đúng 1 chỗ |
| 6 | Bản sao agent trùng byte | 🔴 → tự hết | 7 tệp lệch vì gốc #700/#701 đã gộp mà yk #598/#599 chưa gộp; hai PR gộp là hết lệch |
| 7 | Cây sạch, HEAD trùng nhánh theo dõi | 🟢 | |
| 8 | `ci-ok` của HEAD | ⚪ | lượt CI đẩy của HEAD đang xếp hàng; HEAD còn đổi sau các PR §2 |

## 2. Máy đã làm hôm nay (không cần thẩm quyền)

- **yk #598** — `tools/khoa_he_thong.py`: 8 điều kiện, ghi phiên bản khoá, kiểm soát thay đổi sau khoá. Có 54 test và 27 đột
  biến. Bản sửa 10/12 chiều: chạy với `--goc` khác thì đo lớp hệ và tiêu chuẩn bằng công cụ của chính repo đó (trước đó
  đọc nhầm `state/` của worktree, báo «29 mục chưa đo được»). Đã bật tự gộp; kèm gốc #700 dạy agent (ĐÃ GỘP).
- **yk #599** — sáu engine YC-17:
  - Danh sách: câu hỏi PICO/PECO + gọt câu hỏi · điểm tính mới · SMART/điểm khớp/CONSORT · PRISMA tự đếm · REDCap API ·
    điểm sẵn sàng công bố.
  - Kiểm: 73 test, 60/60 đột biến. Sổ yêu cầu đạt 29/30 engine CO.
  - Lượt chạy thật PRISMA lộ hai lỗi và đã sửa tại nguồn: PubMed đếm hit sai bộ lọc; luồng dở bị báo «lỗi số».
  - Kèm gốc #701 dạy sáu agent chủ.
- **yk #600** — đột biến in tiến độ và số giây của từng đột biến vào log CI, để cân mảnh bằng thời gian thật. 7/7 đột biến.
- Gói YC-22 riêng: `audit/GOI-QUYET-DINH-ED1-BAT-BUOC_20261210.md`.
- YC-06 (năm biến thể thiết kế chưa có kịch bản trọn vòng): đã mở một phiên máy riêng, làm tuần tự theo thứ tự scoping →
  umbrella → NMA → MR → N-of-1. N-of-1 cần toàn văn Senn 2019 (PMID 28882093) trước khi viết công thức.

## 3. Quyết định thẩm quyền mà khoá đang phụ thuộc

**Mới hôm nay:**

> **ĐÃ QUYẾT 10/12/2026** — bác sĩ nguyên văn: «YC-22 duyệt A», «YC-17 duyệt A».
> - YC-17: chạy thật engine AI khoảng trống trên hai đề tài, tổng ≈ 0,24 USD (C1a 0,094 · BTM 0,148); câu trả lời đúng
>   khuôn, 9/9 khoảng trống có căn cứ ⇒ sổ yêu cầu 30/30 engine CO (yk #599).
> - YC-22: thi công lựa chọn A ở yk #601 (+ gốc #702 dạy 12 agent điều phối); C1a 11/11 bản ghi ed1 ⇒ 0 cổng bị chặn
>   thêm. PR chạm luật cổng nên chờ lời bác sĩ gộp (§5 gói YC-22).

**(a) YC-22 · TQ-11 — bắt buộc chữ ký `ed1` cho phê duyệt cổng của đề tài thật.**
- Gói đủ 8 thành phần: `audit/GOI-QUYET-DINH-ED1-BAT-BUOC_20261210.md`.
- Khuyến nghị **A** (bật mặc định). Đã đo: C1a 11/11 bản ghi đã ký `ed1`, nên 0 cổng bị chặn thêm. Chi phí 0 USD.
- Trả lời: «YC-22 duyệt A» · «… B» · «… hoãn tới <ngày>» · «… không».

**(b) YC-17 · TQ-08 — chi Claude API cho lượt chạy thật đầu tiên của engine «AI tìm Research Gap».**
1. **Câu hỏi:** có chạy thật `engine_khoang_trong.py ai` trên tóm tắt G0 của hai đề tài không?
2. **Căn cứ:**
   - Engine đã có, máy kiểm lại mọi PMID mô hình trả về, test bằng khách giả đều đạt.
   - Bài học 17/11: tích hợp đọc câu trả lời tự do của mô hình phải chạy thật ít nhất một lượt. Khách giả chỉ kiểm khuôn mà
     người viết test tưởng. Ngay hôm nay, lượt chạy thật PRISMA đã lộ 2 lỗi mà test khách giả không bắt được.
   - Chạy khô ước tính: BTM ≈ 0,20 USD; C1a ≈ 0,16 USD.
3. **Lựa chọn:** A chạy cả hai đề tài, trần 1 USD · B chỉ C1a (≈ 0,16 USD) · hoãn · không.
4. **Khuyến nghị:** **A**. Một lượt đo được cả khuôn câu trả lời lẫn kết quả thật cho hai đề tài.
5. **Hệ quả:**
   - Lượt chạy ổn thì engine lên CO và YC-17 đạt.
   - Lộ lỗi thì sửa tại nguồn, chép đúng khuôn thật vào test hồi quy, rồi mới khai CO.
   - Đầu ra của AI chỉ là ỨNG VIÊN khoảng trống, phải đối chiếu PMID/DOI. Không ghi vào gate_params.
6. **Đảo ngược · chi phí:** không ghi gì ngoài báo cáo `state/`. Chi phí ≤ 1 USD.
7. **Hạn:** không có hạn cứng. Khoá hệ thống phải chờ mục này.
8. **Lệnh** (máy chạy sau lời duyệt): `python3 tools/engine_khoang_trong.py ai --study <mã> --goi-api`
   Trả lời: «chi API engine khoảng trống: duyệt A» (hoặc B / hoãn / không).

**Đã trình 08/12, chờ lời (không nhắc lại nội dung):**
- YC-12: `audit/GOI-QUYET-DINH-VONG-TU-THI-CONG-GOVERNOR_20261208.md`.
- YC-15 · YC-16: `audit/GOI-QUYET-DINH-KHUNG-NGUYEN-TAC-TOI-CAO_20261208.md`.
- YC-19C: `audit/GOI-QUYET-DINH-QUY-TAC-UU-TIEN-CHUAN_20261208.md`.
- YC-05 và YC-10 phụ thuộc các mục trên, nên tự đạt khi các mục đó đạt.

## 4. Bước ghi khoá (sau khi §1 đạt 8/8 🟢)

Lệnh: `python3 tools/khoa_he_thong.py ghi --loi-bac-si "<lời bác sĩ nguyên văn>"`.

- Lệnh ghi phiên bản khoá: bảng kê băm vùng khoá, kết luận 8 điều kiện và lời bác sĩ. Phiên bản cũ không bị sửa.
- Mọi thay đổi sau khoá phải đi qua `khoa_he_thong.py them-thay-doi` (có lý do, căn cứ, và CAPA nếu có). Thay đổi không
  khai ⇒ kiểm khoá đỏ.
- Máy không tự ghi khoá, kể cả khi đủ 8/8.

Cần bác sĩ kiểm chứng.
