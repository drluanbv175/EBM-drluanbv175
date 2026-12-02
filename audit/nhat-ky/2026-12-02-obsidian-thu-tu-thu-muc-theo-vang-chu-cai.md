# 02/12/2026 — Danh sách tệp Obsidian xếp thư mục theo vần a-b-c (Bằng chứng, Chỉ mục, Chủ đề, …, Nghiên cứu): thứ tự đọc không theo logic

**Lời bác sĩ (nguyên văn).** «Sắp xếp như vậy không khoa học;Giải quyết các vấn đề còn lại giúp tôi» (kèm ảnh chụp danh sách tệp: Bằng chứng · Chỉ mục · Chủ đề · Ghi chú của tôi · Nghiên cứu · 00 Bắt đầu · Chưa đặt tên).

**Đo.** Obsidian xếp thư mục theo TÊN, thư mục trước tệp. Công cụ đặt tên thư mục theo nghĩa (Chủ đề, Bằng chứng, Chỉ mục) và lớp «Nghiên cứu» thêm sau (PR #569) cũng đặt theo nghĩa — không ai hỏi «người đọc sẽ thấy thứ tự nào». Kết quả: hồ sơ nguồn (lá, 2.550 tệp) đứng ĐẦU, đề tài nghiên cứu (mục đích sử dụng) đứng CUỐI.

**Nguyên nhân gốc.** Tên thư mục là hằng số tự đặt, chưa từng được coi là THIẾT KẾ GIAO DIỆN của người đọc; các lượt trước đo nội dung ghi chú, không đo thứ tự người đọc nhìn thấy. «Mọi chốt xanh» ≠ «dễ đọc» — cùng kiểu «xanh giả vì không đo» của ngày 02/12 (vault chưa từng được mở; hệ nghiên cứu chưa từng được nối).

**Đã làm.** Tiền tố số = thứ tự đọc, đi từ điều hướng → ứng dụng → tổng hợp → nguồn gốc: `01 Chỉ mục` · `02 Nghiên cứu` · `03 Chủ đề` · `04 Bằng chứng`; `Ghi chú của tôi` (của bác sĩ) KHÔNG đánh số và nằm cuối (chữ đứng sau chữ số); `00 Bắt đầu.md` là tệp nên Obsidian vẫn xếp sau thư mục.
- Vault đã sinh được CHUYỂN TIẾP: lượt `--ap-dung` đầu tiên đổi tên mỗi thư mục bằng MỘT lệnh `rename` (không chép/xoá từng tệp ⇒ OneDrive thấy một lần đổi tên, không phải ~2.800 tệp mất rồi hiện) và đổi khoá manifest theo, giữ nguyên mã băm (tệp bác sĩ sửa tay vẫn được nhận ra, vẫn được lưu `.bak`).
- Fail-closed: có cả tên cũ lẫn tên mới ⇒ DỪNG (mã 3), không đụng gì; thư mục trùng tên nhưng không do hệ sinh (manifest không có tệp trong đó) và liên kết tượng trưng ⇒ không đụng; chạy thử không đụng đĩa; `--kiem` báo CŨ khi còn tên cũ nên lượt đầu phiên tự chuyển tiếp.
- `Ghi chú của tôi/` vẫn KHÔNG bị ghi: ghi chú/canvas của bác sĩ trỏ bằng ĐƯỜNG DẪN vào tên cũ chỉ bị CẢNH BÁO (liên kết chỉ có TÊN ghi chú như `[[PMID 123]]` không gãy vì Obsidian phân giải theo tên).
- Chốt: `tools/test_obsidian_thu_tu_thu_muc_20261202.py` 16 test; đột biến **21/21** bị bắt (lần đầu 19/20: M10 «đổi khoá manifest cả khi thư mục tên cũ còn» lọt vì điều kiện thừa — đơn giản hoá mã rồi siết test theo hành vi liên kết tượng trưng, KHÔNG nới assertion); phục hồi xanh; 229 test Obsidian đạt.

- Chạy thử trên vault thật cho thấy lỗi trình bày: khi còn thư mục chờ đổi tên, số «mới 2805 · xoá 2805» đo trên đĩa CHƯA đổi tên nghe như sắp xoá hàng loạt ⇒ nay chạy thử KHÔNG in các số đó mà nói «CHƯA tính được» (đột biến M21 chốt).

**Bẫy.**
(a) KHÔNG áp bản mới lên vault thật TRƯỚC khi gộp vào master: mã master cũ chạy lại sẽ coi mọi khoá tên mới là «mồ côi», xoá ~2.800 tệp rồi sinh lại theo tên cũ (rào `giam_manh` đếm tiền tố `Chủ đề/` cũ nên không chặn) ⇒ OneDrive rung dữ dội. Thứ tự đúng: gộp → kéo cây chính → `--ap-dung` trên vault.
(b) Đổi tên/thứ tự thư mục lần nữa ⇒ thêm cặp vào `THU_MUC_TEN_CU` để vault đang dùng được chuyển tiếp.
(c) Trong test, mô phỏng «vault kiểu cũ» phải đổi cả khoá manifest, nếu không phép thử đi qua nhánh khác (chỉ đổi khoá) và đột biến «không đổi khoá» lọt.
(d) CI `windows-latest` đỏ 3 test (xanh trên Mac): test dựng tệp giả có băm ghi vào manifest bằng `Path.write_text`, Windows đổi `\n` → `\r\n` nên băm trên đĩa lệch ⇒ công cụ coi là «sửa tay». Tệp giả mà băm phải khớp manifest thì ghi bằng hàm ghi của công cụ (`ghi_nguyen_tu`, `newline="\n"`). Đo trên Mac xanh KHÔNG đủ cho test đụng băm tệp — CI Windows là phép đo thật.
