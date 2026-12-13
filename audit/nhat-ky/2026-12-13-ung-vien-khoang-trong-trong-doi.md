# 13/12/2026 — Ứng viên khoảng trống không có DOI, hàng chờ làn Chrome không chia được theo nhà xuất bản

**Lời bác sĩ (nguyên văn, chat 13/12/2026):** «Làm ở đây». Đây là câu trả lời cho câu hỏi tra DOI ra nhà xuất bản cho 596 ứng viên khoảng trống ngay trong phiên.

**Sự việc.** Sau khi #738 (nối làn Chrome vào vòng khoảng trống) được gộp và lượt gom OA kết thúc, `lan_chrome.py hang-cho --khoang-trong` báo 596 ứng viên chưa có toàn văn. Cả 596 bài đều trỏ về trang PubMed, nên không chạy làn Chrome theo miền được. Làn này có trần 20 bài/miền/phiên và nhịp 60 giây/miền.

**Nguyên nhân gốc (đo 13/12, cây chính ca81a7f7):**
- `state/khoang-trong-ung-vien.json` được ghi lúc 09:35. Mã giữ DOI ứng viên (`tim_chung_cu_khoang_trong.doi_esummary`, #738) gộp sau thời điểm đó. Kết quả: 1910/1910 ứng viên trong tệp trống DOI.
- Lượt tìm chỉ chạy lại một nguồn sau 30 ngày (`HAN_NGAY`). Nếu không có `--lam-lai`, DOI sẽ còn thiếu tới tháng sau.
- Hàng chờ không hề báo tỉ lệ có DOI, nên tệp cũ trông y như dữ liệu đầy đủ.
- Kể cả khi có DOI, URL doi.org vẫn gom mọi bài vào MỘT «miền». Bảng theo host của dashboard vì thế không dùng được cho khoảng trống.

**Hiệu chỉnh:**
- Chạy lại `tim_chung_cu_khoang_trong.py --ghi --lam-lai --top 1000` bằng mã đã gộp, để ghi DOI cho từng ứng viên ngay từ esummary. Không đoán DOI.

**Phòng tái diễn:**
- `lan_chrome.nhom_khoang_trong_theo_nxb` chia ứng viên theo nhà xuất bản:
  - tên nhà xuất bản tra từ tiền tố DOI bằng CÙNG phép tra của `--kiem` (`phien_uy_quyen_chrome.nxb_cua_lan`);
  - phạm vi phiên chỉ ✓ khi nhà xuất bản nằm trong `nxb_duoc_luu`;
  - bài không có DOI xếp vào nhóm riêng, không đoán nhà xuất bản;
  - mỗi bài mang trường `nxb` trước khi ghi JSON.
- Dòng tóm tắt in thêm «có DOI a/b». Khi có ứng viên mà không bài nào mang DOI thì in ⚠ kèm lệnh chạy lại, không im lặng.
- Năm chốt `tools/test_lan_chrome_kt_theo_nxb_20261213.py` được khai ở `sync/nguyen-tac-ket-noi.json`. Kiểm đột biến bắt 7/7.

**Bài học.** Thêm một trường vào tệp trạng thái do lượt nền sinh ra thì phải chạy lại lượt đó bằng mã mới, và cảm biến phải báo tỉ lệ trường mới có mặt. Nếu không, tệp cũ trông như «đã có nhưng rỗng».
