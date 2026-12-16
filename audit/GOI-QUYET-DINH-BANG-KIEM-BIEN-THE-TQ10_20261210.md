# Gói quyết định TQ-10 — bảng kiểm chuẩn báo cáo của 3 biến thể thiết kế (YC-06) · 10/12/2026

**Loại thẩm quyền:** TQ-10 — thao tác chỉ người làm được (vượt chặn bot / đăng nhập nhà xuất bản).

## 1. Câu hỏi
Bác sĩ có mở bốn bài gốc bên dưới trong trình duyệt (tự qua bước xác minh bot / đăng nhập) để máy đọc bảng mục và viết tiêu chí K17 cho ba biến thể `scoping_review`, `network_meta_analysis`, `n_of_1` không?

## 2. Căn cứ (máy đã làm phần mình)
- YC-06 đòi 17/17 biến thể thiết kế chạy trọn vòng G0→G10; ba biến thể này vướng K17 vì chuẩn báo cáo nằm trong `CHUAN_CHUA_CO_NGUON` (⚪ «không đo được», không tính là đạt) — `tools/tieu_chi_chuan_de_cuong.py`.
- Máy đã tra PubMed/PMC: cả bốn bài KHÔNG có bản PMC.
- 10/12/2026 máy mở thử trang BMJ của CENT 2015 bằng trình duyệt tích hợp: HTTP 403, trang «Thực hiện xác minh bảo mật» (chặn bot). Luật hệ: Claude KHÔNG bấm/giải bước chặn bot.

| Chuẩn | Bài gốc | PMID | DOI |
|---|---|---|---|
| CENT 2015 (n_of_1) | Vohra S và cs. BMJ 2015;350:h1738 | 25976398 | [10.1136/bmj.h1738](https://doi.org/10.1136/bmj.h1738) |
| SPENT 2019 (đề cương n_of_1) | Porcino AJ và cs. BMJ 2020;368:m122 | 32107202 | [10.1136/bmj.m122](https://doi.org/10.1136/bmj.m122) |
| PRISMA-ScR 2018 (scoping_review) | Tricco AC và cs. Ann Intern Med 2018;169(7):467-73 | 30178033 | [10.7326/M18-0850](https://doi.org/10.7326/M18-0850) |
| PRISMA-NMA 2015 (network_meta_analysis) | Hutton B và cs. Ann Intern Med 2015;162(11):777-84 | 26030634 | [10.7326/M14-2385](https://doi.org/10.7326/M14-2385) |

## 3. Lựa chọn
- **A.** Bác sĩ mở từng trang trong khung trình duyệt của app (Claude mở sẵn), tự qua bước xác minh/đăng nhập; máy đọc bảng mục, chỉ lưu **mã mục + tên phần + tiêu chí do hệ viết** (như STROBE-MR — không chép nguyên văn khi giấy phép không cho).
- **B.** Bác sĩ tự tải PDF bảng kiểm (hoặc bài gốc) vào một thư mục rồi báo đường dẫn; máy đọc tệp, cùng cách lưu như A.
- **C. Hoãn** — ba biến thể giữ ⚪; YC-06 dừng ở 14/17 (sau khi MR gộp).
- **D. Không làm** — gỡ ba biến thể khỏi mục tiêu YC-06 (cần bác sĩ đổi yêu cầu).

## 4. Khuyến nghị
**A** — nhanh nhất, không lưu tệp có bản quyền vào repo; máy làm toàn bộ phần còn lại (tiêu chí, kịch bản, bộ máy G6, đột biến, CI).

## 5. Hệ quả
- A/B: gỡ ba dòng `CHUAN_CHUA_CO_NGUON`, K17 đo được; mở đường dựng ba kịch bản trọn vòng còn lại.
- C: ba biến thể vẫn «chưa đo được»; chỉ số `do_bien_the_tron_vong` không đạt 17/17.

## 6. Đảo ngược / chi phí
Không tốn tiền. Tiêu chí do hệ viết sửa được bất cứ lúc nào (qua PR + kiểm đột biến). Không có thao tác không đảo ngược.

## 7. Hạn
Không gấp — không đề tài thật nào đang khai ba biến thể này.

## 8. Lệnh ghi (sau khi bác sĩ trả lời)
Bác sĩ nói «TQ-10 bảng kiểm: A» (hoặc B/C/D) trong chat — máy làm theo; với B kèm đường dẫn thư mục.

_Cần bác sĩ kiểm chứng._
