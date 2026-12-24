# 24/12/2026 — Kiểm rút bài bỏ sót bản đăng song song; tra điểm khám ra thẻ lạc đề; sổ độ phủ thiếu mặt toàn văn

**1. Bản đăng song song.** Hướng dẫn cơ tim phì đại 2026 đăng cùng lúc ở Circulation (PMID 43186068) và J Am Coll Cardiol (43191139). Circulation đăng thông báo
quan ngại (43233291) ngày 23/12/2026; PubMed chỉ gắn thông báo vào bản Circulation, nên bản JACC ra «✅ OK». Trong 29 hướng dẫn lấy mẫu có 18 hướng dẫn có bản cùng
tên ở tạp chí khác. Sửa ở repo y khoa: mỗi PMID «ok» được dò thêm bản cùng tiêu đề đang mang tín hiệu rút hay quan ngại; sổ xác minh ghi PMID bản ấy ở `quan_ngai_qua`.
Đo trên 6.659 PMID đang «ok» của sổ: 2 bài bị báo, 307 bài chưa dò được vì tiêu đề quá ngắn. Một trong hai bài là báo động giả: 42832803 là bản đã sửa và đăng lại của
41911553, số PMID lại nhỏ hơn thông báo rút (42832813) nên phép so số thứ tự sai. PubMed ghi thẳng quan hệ này (`RetractedandRepublishedIn`), nay máy đọc nó.

**2. Thẻ lạc đề.** Trên sổ 5.287 thẻ: «rối loạn cương dương» ra nhãn prazosin của bảng «Rối loạn stress sau sang chấn»; «rối loạn ăn uống» ra thẻ liệt dạ dày; «thuốc
nam và warfarin» ra thẻ gối heparin; «ra máu âm đạo bất thường» ra thẻ viêm âm đạo. Nguyên nhân: chữ chỉ LOẠI bệnh (rối, loạn, hội, chứng, bệnh) được tính như tên
bệnh; «thuốc nam» bị tách thành «thuốc» và «nam»; thẻ thiếu hẳn một từ được hỏi vẫn đứng trên thẻ có đủ. Đo sau sửa: bộ vàng 80/80; 284 câu có 246 đúng, 12 sổ không có
và nói rõ, 26 sổ có mà nói chưa có, 0 sai mà không nói. Luật thử đầu tiên («từ ghép chỉ khớp một vế thì loại») làm lùi ba câu nên đã bỏ.

**3. Toàn văn và bản tiếng Việt.** Bác sĩ 24/12/2026: «Với các chứng cứ áp dụng cho thực hành lâm sàng với độ tin cậy cao nhất và mới nhất phải đảm bảo toàn văn (PDF và
bản dịch tiếng Việt) và luôn phải đảm bảo sự đồng bộ». Ảnh chụp ba nơi có sẵn số liệu, nhưng sổ độ phủ từng vấn đề không có mặt nào nói về nó: một vấn đề vẫn «đủ sáu
mặt» khi nguồn «Áp dụng» chưa có PDF. Đo 14:41: 404 nguồn «Áp dụng» có PMID, 366 có PDF; 375 nguồn đạt luật ★, 292 có bản tiếng Việt. Sổ nay có tám mặt.

**4. Trần danh sách giám sát** 150 → 180 (bác sĩ duyệt 24/12/2026). Tuần W52 quét 145 chủ đề trong 41 phút 21 giây, khoảng 17 giây mỗi chủ đề.

## Quét sổ trung tâm: quan ngại bị ghi thành «đã rút»

`quet_ledger_hub` đặt `da_rut=True` cho mọi trạng thái khác «ok», kể cả Expression of Concern. Bản ghi `da_rut` không được hỏi lại nữa, nên một cảnh báo quan ngại dính thành «đã rút» vĩnh viễn. Đo sổ thật trước khi sửa: 13.112 bản ghi, 0 bản ghi EoC, tức chưa có bài nào bị ghi sai; nhưng từ khi dò được bản đăng song song thì sẽ có. Nay chỉ `retracted` mới đặt `da_rut`; EoC đặt cờ dính `quan_ngai` như ba nhánh ghi kia. Phép thử: `test_quet_ledger_hub_quan_ngai_khong_thanh_da_rut` (đột biến trả lại cách cũ ⇒ đỏ cả PMID lẫn DOI).
