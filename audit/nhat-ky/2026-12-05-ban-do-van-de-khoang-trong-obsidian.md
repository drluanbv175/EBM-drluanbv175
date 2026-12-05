# 05/12/2026 — Bản đồ Obsidian chỉ cho thấy chủ đề chung nguồn, không cho thấy vấn đề nào còn chưa rõ; ba luật «khoảng trống» trực giác là báo đỏ giả

**Bối cảnh.** Bác sĩ yêu cầu, nguyên văn ngày 05/12/2026:

> «Với Obsidian biểu đồ vẫn chưa thể hiện rõ được chi tiết vấn đề,quá ngắn gọn;Từ bản đồ các vấn đề và trích dẫn từ đó giúp tìm
> ra các khoảng trống ,những vấn đề chưa được rõ ràng sau đó giúp đưa ra cho tôi đề xuất cho nghiên cứu và tìm các chứng cứ giúp
> giải quyết các vấn đề áp dụng cho thực hành lâm sàng một cách tốt nhất»

## Nguyên nhân gốc

Bản đồ tổng quan (02/12) chỉ có quan hệ «chủ đề nào chung nguồn với chủ đề nào»:
- nút là tên tệp;
- không có nội dung vấn đề;
- không trang nào nói chỗ nào còn chưa rõ.

Đo thật 05/12 trên 117 chủ đề hiện hành (3.615 mục):
- 396 mục «Chưa đủ thay đổi»;
- 61 mục «Áp dụng» trên chứng cứ Thấp/Rất thấp;
- 2.020 mục có nhãn «[CẦN…]» ở bối cảnh Việt Nam.

Các tín hiệu đó vốn có sẵn trong dashboard đã qua cổng nhưng không được gom lại.

## Ba luật trực giác bị loại sau khi đo (bài học chính)

1. **«Đối nghịch theo nguồn»**: cùng nguồn, chủ đề này «Áp dụng ngay», chủ đề kia «Chưa đủ thay đổi».
   - Bản dựng thử đầu tiên xếp 7/10 khoảng trống đầu bảng vào loại này.
   - Đo lại: 61/61 cặp là các khuyến cáo KHÁC NHAU trong cùng một guideline. Ví dụ AHA/ASA 2024 vừa «Statin cường độ cao», vừa «KHÔNG dùng aspirin dự phòng tiên phát».
   - Không cặp nào trùng vấn đề con: Jaccard từ khoá cao nhất là 0,37. Cặp cao nhất là USPSTF lo âu, gồm «sàng lọc 19–64 tuổi (B)» và «chưa đủ chứng cứ ở ≥65 tuổi (I)», tức hai quần thể khác nhau.
   - Bản đồ tổng quan 02/12 cũng dùng định nghĩa này (`obsidian_ban_do._doi_nghich`). Ở đó nó chỉ ĐẶT CẠNH nên giữ nguyên. Không được đưa nó thành «khoảng trống».
2. **95% CI cắt mốc ở mục «Áp dụng ngay»**: 15/15 là kết quả AN TOÀN hoặc không kém hơn (SUMMIT, TIOSPIR, ngưỡng truyền máu hạn chế, ORAL Surveillance…). Đó là bằng chứng trấn an, không phải bất định. Nay chỉ xét CI cắt mốc ở mục «Cân nhắc».
3. **«Chưa đủ thay đổi» mức Cao/Trung bình**: 53/54 là kết luận phủ định đã chắc (STATCOPE, SERVE-HF, BLOCK-COPD…). Nay xếp vào ✋ «đã khá rõ: chưa/không nên đổi thực hành», trừ khi chính tiêu đề tự ghi chứng cứ chưa đủ.
4. **Gộp theo nguồn** nhập một guideline nhiều khuyến cáo thành một «khoảng trống». Nay gộp theo NGUỒN + VẤN ĐỀ CON: tiêu đề gần trùng, Jaccard ≥ 0,6, tức mục chép y nguyên sang nhiều chủ đề.

Sau khi sửa: 772 khoảng trống. Đầu bảng là các mục chứng cứ Thấp/Rất thấp hoặc tự ghi «chưa đủ chứng cứ»: anticholinergic deprescribing, gabapentin cho đau xơ cơ, TENS, cấy phân cho IBS…

## Tìm ứng viên chứng cứ: liên kết PubMed nhiễu

Liên kết `pubmed_pubmed_reviews` của một guideline trả về các bài cùng khung câu nhưng khác chủ đề:
- «Interventions for preventing falls…» cho nguồn về gánh nặng kháng cholinergic;
- «Screening for Celiac Disease: USPSTF…» cho khuyến cáo tuyến giáp.

Bài học cũ: cosine tiêu đề không tách được lạc/đúng vì trùng khung câu. Cách đã dùng: bỏ khung câu và tên tổ chức trước, rồi đòi CHUNG ≥ 2 TỪ CHỦ ĐỀ (`khop_chu_de`). Có thêm tuyến tìm theo từ chủ đề của tiêu đề nguồn (`cau_tim`, tất định, lưu kèm kết quả).

Đo trên 8 nguồn đầu bảng:
- trước: 4/6 nguồn ra 0 ứng viên đúng chủ đề;
- sau: 7/8 nguồn có ứng viên, nhiều bài lạc chủ đề bị loại và được đếm. Ví dụ RCT 2025 về ngừng thuốc kháng cholinergic ở người cao tuổi khớp đúng khoảng trống của nó.

Từ worktree, CLI rút bài không thấy repo y khoa nên mọi ứng viên rơi về «chưa kiểm» (đúng bất đối xứng, nhưng vô dụng). Đã vá: trỏ `REPO` của mô-đun mượn về thư mục dữ liệu.

## Cách vá

- `tools/obsidian_khoang_trong.py` (thuần, tất định) dựng ba thứ:
  - mục «Bản đồ vấn đề và khoảng trống» trong từng chủ đề: sơ đồ «vấn đề → trạng thái → từng vấn đề con (tiêu đề · P·I·O · mức · hiệu số · PMID)»;
  - trang `01 Chỉ mục/Bản đồ vấn đề và khoảng trống`: theo nhóm, sơ đồ câu hỏi lâm sàng + bảng;
  - trang `01 Chỉ mục/Khoảng trống và đề xuất nghiên cứu` (không đặt ở «02 Nghiên cứu» vì thư mục đó chỉ sinh khi có repo y khoa): bảng điểm công khai, khung đề xuất theo luật, ứng viên.
- `tools/tim_chung_cu_khoang_trong.py`:
  - tìm PubMed qua ba tuyến, kiểm rút bài chuỗi 3 tầng;
  - `--ghi` gộp kết quả vào `state/khoang-trong-ung-vien.json` theo từng nguồn;
  - `--kiem` < 1 giây.
- Mục tự sửa mỗi phiên (`tu_sua_chua`): phóng nền khi kết quả > 30 ngày.

## Lượt thật đầu tiên: «không hỏi được» bị coi là «tươi» 30 ngày

Lượt `--ghi` thật đầu tiên (top 20) rơi đúng lúc NCBI không tới được (`Errno 51 Network is unreachable`; Crossref, Europe PMC, GitHub vẫn trả 200, vài phút sau NCBI trả 200 lại).

- Công cụ đã ghi đúng bất đối xứng: 20/20 «không hỏi được», mã 2, không ghi «0 ứng viên».
- Nhưng `tinh_trang` chỉ xét tuổi tệp, nên `--kiem` báo tươi suốt 30 ngày và mục tự sửa sẽ không thử lại. Đây là kiểu đọng im lặng.
- Đã vá: còn nguồn không hỏi được ⇒ «cũ». Lượt nền sau chỉ tìm lại đúng các nguồn đó (`chon_nguon` bỏ qua nguồn đã hỏi được).

## Kiểm hồi quy

- `tools/test_obsidian_khoang_trong_20261205.py`: 40 test, mạng GIẢ.
- Ca phân loại lấy từ số đo thật: STATCOPE → ✋; SUMMIT → ✅; hai khuyến cáo khác nhau cùng AHA/ASA → không khoảng trống.
- Đột biến 32/32 bị bắt, phục hồi xanh. Gồm cả «trang đề xuất về lại 02 Nghiên cứu» và «lượt có nguồn không hỏi được vẫn tươi».
- `pytest tools/`: 7118 đạt.
- 13 test cũ đỏ ở lượt đầu đã sửa FIXTURE, không nới assertion:
  - fixture «vault vừa sinh» của 5 tệp `da_cu` chưa có hai trang mới;
  - hai phép đếm sơ đồ Mermaid nay khoanh đúng mục. Sơ đồ vấn đề cũng phải qua bộ kiểm cú pháp chặt `kiem_khoi_mm`.
- Trang đề xuất ban đầu đặt ở «02 Nghiên cứu» làm đỏ 2 test của lớp nghiên cứu: thư mục đó chỉ sinh khi có repo y khoa. Đã dời về «01 Chỉ mục».

**Giới hạn còn lại:**
- Ứng viên tìm theo NGUỒN (tiêu đề tiếng Anh của nguồn), chưa theo từng vấn đề con: PICO trong dashboard viết bằng tiếng Việt. Nguồn là guideline nhiều khuyến cáo thì ứng viên chỉ liên quan ở mức chủ đề. Trang ghi rõ «khớp chủ đề: …» và tiêu đề nguồn để bác sĩ loại nhanh.
- Lọc chung từ vẫn để lọt cặp chỉ chung phần can thiệp. Ví dụ omega-3 cho bệnh thần kinh → omega-3 trong thể thao.
- Nguồn chỉ có DOI chưa tìm (cần đổi DOI → PMID).
