# 23/12/2026 — Vault Obsidian nhét câu dài vào bảng; câu tiếng Anh nằm lẫn trong thẻ khuyến cáo

Bác sĩ gửi ảnh một bảng bảy cột, mỗi cột vài chữ: «Trình bày trong Obsidian không phù hợp chút nào;Hãy kiểm tra toàn diện đảm bảo cách
trình bày phù hợp nhất,khoa học nhất». Sau đó gửi ảnh một thẻ khuyến cáo có câu «We recommend the use of pirfenidone…»: «Trình bày lỗi ngôn ngữ».

## 1. Bảng dùng sai chỗ

**Hiện tượng.** Ước tính trên cả vault ở khổ đọc 700 px: 7.655 trên 15.227 bảng quá khổ, trong đó 4.931 bảng hỏng nặng (hàng cao hơn 8 dòng, hoặc từ
năm cột mà có ô quá 160 chữ cái). Đo trong Obsidian 1.15.1: Trang «Chuyên khoa · Hô hấp» có 38 trên 55 bảng
như vậy, hàng cao tới 35 dòng. Bảng 125 câu hỏi ở trang «Khoảng trống» rộng 1.057 px. Mỗi khuyến cáo ở trang vấn đề là một bảng hai cột khoảng 20 hàng.

**Nguyên nhân.** Bộ sinh chọn bảng vì dữ liệu có nhiều trường, không vì người đọc cần so theo cột. Các chốt cũ kiểm số cột và chữ cắt giữa từ,
không chốt nào đo chiều cao hàng ở khổ đọc thật.

**Đã sửa.** `tools/obsidian_trinh_bay.py` là nơi duy nhất quyết định bảng hay thẻ. Bảng chỉ cho dữ liệu ngắn so được theo cột; chữ đọc thành câu
thành thẻ, tên đứng trước, mỗi ý một dòng có nhãn. Một khuyến cáo đi theo lớp như GRADE và MAGICapp, cảnh báo nguồn rút đứng ngay dưới tên. Cửa ra ở cuối
`dung_ban_sao` đổi mọi bảng còn quá khổ thành thẻ, giữ nguyên từng chữ và từng liên kết, nên bộ sinh viết sau này không lách được.

**Phép ước tính lần đầu so với Obsidian thật** (182 bảng, phông mặc định; hiệu chuẩn lại ở mục 4): đúng 167 (92 xấu, 75 tốt), báo thừa 14, bỏ sót 1.

## 2. Câu tiếng Anh trong ô người khám đọc

**Nguyên nhân.** Chữ nằm ở DATA của dashboard: khi trích khuyến cáo, câu gốc được chép thẳng vào `effectText` và `gradeSource`. Đổi khuôn trang không chữa được.
Cổng liêm chính đọc nguồn và mức, không đọc ngôn ngữ.

**Đã sửa ở nguồn.** Dịch 385 chỗ ở 78 dashboard hiện hành. Số liệu, chiều, độ mạnh và mức chứng cứ giữ nguyên: so số từng câu, so kết luận «khuyến cáo mạnh»
bằng hàm của cổng, so từng trường DATA trước và sau, chạy cổng hai bản cho kết quả y hệt. Câu gốc lưu ở `meta.nhatKyBienSoan`.
Hai câu ở hai dashboard đã có thẻ trong sổ cái chưa đổi: sửa đè tệp cũ làm lượt nạp nối tiếp so ba bên thành xung đột, nên hai câu đó vào bản mang ngày mới.

## 3. Lỗi chỉ thấy khi mở trang thật

Phép đo báo 0 bảng quá khổ mà trang vẫn khó đọc. Xem từng loại trang trong Obsidian mới thấy:

| Hiện tượng | Nguyên nhân | Sửa |
|---|---|---|
| 6.753 thẻ ở 243 trang có tên chỉ là «1», «2» | Cột số thứ tự viết `\#` nên không được nhận ra | Nhận cả `\#`, lấy cột kế làm tên |
| 5.723 ý in đậm cả đoạn | Ô bảng vốn đậm, dời sang thẻ vẫn đậm | Bỏ đậm khi cả khối hoặc cả cột đậm |
| Trang đề tài, việc đang chờ hiện mã máy | Mã trạng thái chép thẳng ra trang | `doc_ma` đổi sang tiếng Việt, mã lạ giữ nguyên |
| Tra nhanh ở trang đầu là một khối chữ liền | Mọi bệnh của chuyên khoa nối bằng dấu chấm giữa | Mỗi bệnh một dòng, có lối tới từng chuyên khoa |

## 4. Phông chữ

Bác sĩ: «Font chữ bị lỗi,định dạng là font Times New Roman cho tất cả». Vault đã chọn Times New Roman ở cả ba ô phông của Cài đặt từ trước, nên đọc
cài đặt thì không thấy lỗi. Đo phông mà Obsidian thật sự dùng để vẽ thì còn hai chỗ lọt:

| Chỗ | Nguyên nhân | Sửa |
|---|---|---|
| Chữ trong đồ thị | Obsidian viết cứng phông hệ thống, không đọc cài đặt | Khai phông mang đúng tên đó, trỏ về Times New Roman |
| Ký hiệu ⇒ ₂ ⊕ ∅ ① | Times New Roman không có hình chữ, máy mượn phông không chân | Mượn STIX Two Math hoặc Cambria Math cho đúng các khối ký hiệu |

Đã nghi tên tệp lưu dấu tách rời làm lệch dấu; đo bề rộng chữ thì hai cách lưu vẽ giống hệt nhau, nên không phải nguyên nhân.

Khổ đọc hiệu chuẩn lại theo Times New Roman trên 159 bảng đo thật: bắt đủ 10 bảng xấu, đổi thừa 11 bảng. Trang bản đồ kết nối bỏ bảng bảy cột toàn mã
viết tắt, bảng mười hai cột tách đôi, bảng cổng của đề tài xoay lại mỗi đề tài một cột.

## Bài học

- Ảnh bác sĩ gửi kèm chữ «lỗi» chưa đủ để biết lỗi gì: lượt đầu đọc ảnh thứ hai thành lỗi khuôn bảng, trong khi lỗi là ngôn ngữ.
- Câu đã dịch thì không còn là «nguyên văn»; đổi nhãn cùng lúc với đổi chữ.
- Lần đo đầu tìm đoạn tiếng Anh theo một danh sách từ và bỏ sót 7 dashboard; phép nhận theo cấu trúc câu (động từ hoặc đại từ của câu, kèm từ nối) mới tìm đủ.
- Số đo đạt chưa phải là trang đọc được: mỗi loại trang phải mở ra xem ít nhất một lần sau khi đổi khuôn.

- Cài đặt đúng chưa phải là trang đúng: phông phải đo ở chữ đã vẽ.

Chốt: BH197 · `tools/test_obsidian_bang_hay_the_20261223.py` · `tools/test_obsidian_phong_chu_20261223.py` · luật ở tầng 2 §6.7.

## 5. Mở trang thật rồi mới thấy (tối 23/12/2026)

- Tài liệu tham khảo hiện hai dấu đầu dòng («• 1.»): hai biểu thức cùng tên trong `obsidian_trinh_bay.py`, cái khai sau đè cái khai trước nên
  danh sách đánh số bị coi là gạch đầu dòng. Phép kiểm cũ đọc ngược thẻ nên nhận cả hai dạng. Đã đổi tên và kiểm đúng chữ in ra.
- Câu trích «…» có dấu chấm bên trong bị cắt thành hai ý (195 chỗ trên vault thử): `TBO.noi_trich` nối lại ở lớp Obsidian; dấu không khép thì
  giữ cách tách.
- Trang chỉ mục đề tài không đi qua `doc_ma` nên còn mã vai «STATISTICIAN, PI»; dòng Trạng thái ở bản đồ kết nối chỉ có biểu tượng.
