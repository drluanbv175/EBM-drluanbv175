# 22/12/2026 — Vault Obsidian: trích dẫn chuẩn, nguồn đã có bản mới, chốt an toàn ghi

**Bối cảnh.** Bác sĩ giao: «Đồng bộ hệ thống,Endnote và Obsidian;Hãy hoàn thiện Obsidian để những chứng cứ được tốt nhất ở
tất cả các mặt từ độ tin cậy,trình bày đúng theo chuẩn,bố cục .....». Đo trước khi sửa trên vault thật (4.537 tệp, 176 trang
vấn đề, 3.396 hồ sơ nguồn).

**Hiện tượng đo được.**

| Mặt | Chỗ hở |
|---|---|
| Nguồn cũ | 41 khuyến cáo hiện hành ở 21 dashboard còn dựa vào ấn bản đã có bản mới (ADA 2026, GOLD 2026, bản Cochrane cũ), 23 đang «Áp dụng ngay». Không nơi nào nói ra |
| Đính chính | 267 bài nguồn có đính chính công bố; vault không nêu |
| Trích dẫn | Hồ sơ nguồn chỉ có PMID, không có tên bài; 9 khuyến cáo ghi tác giả, tập hoặc trang khác PubMed |
| Rút bài | Tín hiệu PubMed chỉ hiện ở hồ sơ nguồn, trang vấn đề vẫn ghi «Chưa kiểm» |
| Mức đọc nguồn | 241 khuyến cáo khai đọc toàn văn mà căn cứ phân hạng ghi chỉ thẩm định trên tóm tắt |
| Chỉ nhầm mục | 32 dashboard có số thứ tự khác mã ITEM; sơ đồ và bảng khoảng trống gọi mục bằng số thứ tự |
| Can thiệp | Trang vấn đề in quần thể, so sánh, kết cục nhưng không in can thiệp: 5.301/5.301 khuyến cáo, 354 khuyến cáo mất liều hoặc thời gian |
| Kết quả chính | 30 khuyến cáo ghi kết quả chính trong ô `ci` của hiệu số; văn hiệu quả nói về kết cục khác nên trang không có số đó |
| Trình bày | 280 bảng 8 cột, 53 tiêu đề trang bị cắt cụt, 97 sơ đồ cắt giữa danh sách, 189 tên alen mất dấu «*» |

**Vá.**

1. Kho trích dẫn `tools/trich_dan_nguon.py` (`state/trich-dan-nguon.json`, tải từ PubMed; bộ năm tự bổ sung ở bước ⑩).
2. Sổ ấn bản `data/huong-dan-ban-ke-nhiem.json` và `tools/ban_ke_nhiem.py`: nối ấn bản cũ với ấn bản mới nhất của đúng chương,
   thêm quan hệ `UpdateIn` của PubMed, lập phiếu đối chiếu, nhắc khi tới kỳ ra ấn bản. Máy chỉ đặt cạnh, không đổi quyết định.
3. Lớp trình bày `tools/obsidian_nguon.py`: trích dẫn kiểu NLM/ICMJE, trang «Nguồn cần đọc lại», trang «Viết tắt và thang phân
   hạng», phần chữ dashboard ghi mà PubMed không có được giữ lại ở «Dashboard ghi thêm».
4. Một bài một hồ sơ: mục chỉ ghi DOI gộp về hồ sơ PMID (10 hồ sơ); ba công cụ đối chiếu ngoài vault hiểu chỗ gộp.
5. Mọi trang gọi khuyến cáo bằng mã ITEM; bảng số còn 7 cột (bản Word giữ 8); tiêu đề trang viết đủ.
6. Hàng can thiệp (kèm liều) theo đúng nhãn loại câu hỏi mà dashboard khai (`frameLabels`: phơi nhiễm, yếu tố tiên lượng, test chỉ
   điểm, chuẩn tham chiếu…), ở cả trang vấn đề lẫn ghi chú chủ đề. Văn hiệu quả thiếu BẤT KỲ con số nào của hiệu số ⇒ đặt hiệu số ở
   trước. Phát hiện nhờ đối chiếu từng con số dashboard ↔ trang vault, không phải nhờ đọc mã.
7. Hàng «Nguồn gốc số liệu»: kết cục chính hay phụ và vị trí con số trong bài (`effect.outcome_role` · `source_location`; 623 khuyến
   cáo có ghi, trước đó không trang nào in).

8. Bỏ nhãn «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» từng làm đổi nghĩa: «đã có mặt trên thị trường một số nước châu Á [Việt Nam CẦN…]» hiện thành
   «… [Việt Nam]», «[CẦN…] sẵn có phế dung kế tại tuyến» hiện thành «Sẵn có phế dung kế tại tuyến», «còn tình trạng lưu hành thì [CẦN…]
   tại Cục Quản lý Dược» hiện thành câu cụt. Đo trên 3.183 chuỗi có nhãn của dashboard hiện hành: 301 chỗ như vậy. Nay thay bằng «chưa
   xác minh» đúng ở các chỗ đó (`_chu_thay_nhan`); câu trọn nghĩa vẫn chỉ bỏ nhãn như bác sĩ dặn 05/12/2026. Chỉ đổi vault.

**Đính chính tại nguồn (ngoài git, thư mục `EBM-Dashboards/`).** Chín dashboard có bản nối tiếp 22/12/2026, qua cổng liêm chính, bộ năm
dựng lại; so từng trường: chỉ khác đúng chỗ đính chính, không đổi quyết định hay mức chứng cứ. Chín trích dẫn sửa theo bản ghi PubMed
(PMID 40570866, 28833980, 38613598, 38599221, 31742631, 42935370, 42120525). Ngưỡng đo độ đàn hồi cho xơ hoá từ F2 ở hai dashboard viêm gan
B còn ghi 7 kPa tại ba chỗ trong khi ITEM-06 đã sửa thành 8 kPa theo toàn văn (PMID 41186418, đối chiếu 07/11/2026): sửa nốt ba chỗ.

**Chốt an toàn ghi (phát hiện nhờ lượt phản biện độc lập).**

- Mã cũ gặp vault do mã mới dựng: trước đây `da_cu` thấy khuôn khác nhau là ghi lại, xoá 45 trang mà mã cũ không biết, rồi mã
  mới phải chờ 30 ngày mới tạo lại được. Nay `khuon_moi_hon` ⇒ không phóng lượt nền, không ghi, mã 3. Chốt chỉ có tác dụng từ
  khi cây chính nhận mã này, nên thứ tự triển khai vẫn là **gộp và cập nhật cây chính trước, `--ap-dung` sau**.
- Kho PubMed hoặc sổ ấn bản không đọc được mà lần trước vault đang có số ⇒ dừng, không ghi «0» (KN-09).
- Kho hỏng ⇒ `--bo-sung` không ghi đè; chỉ lượt tải lại đủ không lỗi mới dựng lại kho.
- Sổ xác minh hỏng không che tín hiệu rút dương tính của PubMed.

**Kiểm.** Test ở `tools/test_lop_nguon_obsidian_20261222.py` và năm tệp test Obsidian sẵn có. Đột biến 127/127 bị bắt. Dựng thử
toàn vault từ dữ liệu thật: 4.529 tệp, quét thông tin định danh rỗng, 3.154/3.154 sơ đồ dựng được, chạy lại không đổi tệp nào.

**Bài học.** Lớp phụ «chỉ đọc» vẫn xoá được dữ liệu khi hai bản mã cùng ghi một vault. Đổi khuôn thì phải hỏi hai chiều: vault cũ
hơn mã, hay mã cũ hơn vault.

**Nguồn EMA (Đợt 1).** Nhãn SRC-048 đứng ở `degraded` 83 ngày sau khi nguồn đã chạy lại vì là nhãn khai tay. Nay có trong
`DIEM_THAM` của `tools/sources_health.py`, tự đo theo lượt thăm.
