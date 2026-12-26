# 26/12/2026 — Các làn phụ của bộ quét hỏi nguồn tiếng Anh bằng tên chủ đề tiếng Việt

**Triệu chứng.** Lượt W52: 2/145 chủ đề có thử nghiệm lâm sàng, 2/145 có bản tiền in, 36/145 ghi «làn clinicaltrials lỗi: RuntimeError». Đọc báo cáo thì tưởng không có gì mới, còn lỗi thì tưởng là mạng chập chờn.

**Nguyên nhân.** `run_scan` truyền `row["topic"]` («Đái tháo đường type 2 — điều trị») cho bốn làn phụ, trong khi bốn tầng PubMed dùng `query` tiếng Anh. ClinicalTrials trả HTTP 400 với tên có ngoặc, gạch dài; các tên còn lại trả 0. CORE trả bài tiếng Việt lạc chủ đề. Bậc thang dự phòng đã vá đúng lỗi này ngày 27/09/2026 mà không ai soi sang các làn cạnh nó.

**Sửa.**
- `truy_van_lan_phu(row)` chọn câu tiếng Anh; không có thì không gọi làn nào và ghi rõ «CHƯA TÌM».
- `got_tu_chung()` bỏ từ chỉ loại câu hỏi (treatment, guideline, prognosis…): hai nguồn này đòi khớp từng từ. ClinicalTrials còn từ chối câu quá dài («Too complicated query», đo ở 13 từ).
- Bản tiền in: tìm trong tiêu đề và tóm tắt, chỉ nhận tiêu đề nêu thử nghiệm, tổng quan, phân tích gộp hoặc hướng dẫn; gộp các phiên bản; bỏ bản đã rút lại.
- Thử nghiệm: xếp kết quả vừa đăng, pha 3/4, nghiên cứu can thiệp lên trước, vì mốc cập nhật phần lớn là sửa hành chính.
- Lượt tuần nhìn từ lần quét trước (tối thiểu 14 ngày) thay vì 90 ngày.

**Đo.** Cùng 47 chủ đề, 90 ngày. Trước: 0 chủ đề có thử nghiệm (16 lỗi), 0 có bản tiền in. Sau, chỉ sửa mã: 19 và 5, không lỗi. Khai thêm `truy_van_lan_phu` cho các chủ đề gồm nhiều bệnh, đo cả 183 chủ đề có câu tìm: 180 có thử nghiệm, 133 có bản tiền in, không lỗi. Năm chủ đề còn lại theo dõi một tổ chức (Cochrane, NICE, USPSTF, WHO, cảnh báo thuốc) nên làn phụ không áp dụng.

**Bài học.** Một làn trả 0 ở gần như mọi chủ đề là dấu hiệu làn hỏng, không phải dấu hiệu yên ắng. Vá một chỗ gọi nguồn ngoài thì soi luôn mọi chỗ gọi cạnh nó.
