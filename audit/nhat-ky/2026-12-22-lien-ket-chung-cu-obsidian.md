# 22/12/2026 — Vault Obsidian: chứng cứ liên kết với nhau và nói ra chỗ khác nhau

**Bối cảnh.** Bác sĩ: «Các vấn đề ,các chứng cứ trong Obsidian đã được trình bày tốt nhất,đúng cấu trúc chứng cứ y khoa cho thực hành
lâm sàng,các chứng cứ có sự liên kết.......». Đo trên vault thật trước khi sửa: 176 trang vấn đề, 5.301 khuyến cáo, 3.386 hồ sơ nguồn.

**Đã đạt trước khi sửa.** Mọi trang đủ bảy mục đầu; mọi khuyến cáo có hành động, quyết định, mức chắc chắn, cơ sở phân hạng, mức đọc nguồn, loại
bằng chứng, tài liệu tham khảo, tình trạng rút bài và tài liệu gốc. Obsidian báo 0 liên kết gãy.

**Chỗ hở đo được.**

| Mặt | Chỗ hở |
|---|---|
| Cùng nguồn, khác quyết định | 48 khuyến cáo ở 35 trang dựa trên cùng một chứng cứ mà trang khác quyết định khác; 0 trang nói ra |
| Cùng nguồn ở trang khác | 2.405 khuyến cáo có nguồn được dùng ở vấn đề khác; trang không dẫn sang đó |
| Mã khuyến cáo trong chữ | 639 chỗ dẫn đúng mã của trang khác mà không bấm được |
| Vấn đề liên quan | 22 trang không có đường sang trang nào; 13 trang trong đó có chung một nguồn |
| Khung EtD | 54 trang tiên lượng bỏ mục này mà không nói, người đọc không biết là không có hay bị rơi |
| Chữ máy | `gradeLevel` khoảng 4.570 chỗ, `normativeBasis` 369, `effectText` 205 lọt vào chữ cho người đọc |

**Vá** (`tools/obsidian_van_de.py`, `tools/xuat_obsidian.py`; `VD.PHIEN_BAN` 7 lên 8 để vault tự thành cũ).

1. Hàng «Cùng nguồn ở vấn đề khác» ở mỗi khuyến cáo, dẫn thẳng tới khuyến cáo ở trang kia kèm quyết định ở đó. Khác quyết định thì ghi rõ, và
   đầu trang có dòng «Cần đọc trước». Hai bên chỉ đặt cạnh; máy không phán bên nào đúng, không đổi quyết định.
2. Một hướng dẫn chứa hàng chục khuyến cáo, nên chỉ coi là cùng một điều khi hai tên khuyến cáo trùng từ 60% số từ trở lên.
3. Mã ITEM, PMID và mã dashboard trong mọi ô bấm được. Mã của dashboard khác chỉ nối khi biết chắc trang; không chắc thì giữ chữ.
4. Trang không có vấn đề nào chung hai nguồn thì nhận trang chung một nguồn; không có thì nói rõ là không có.
5. Mục «Khung GRADE Evidence-to-Decision» luôn có. Trang tiên lượng nói rõ dashboard không lập khung này và dẫn tới trang xử trí có khung.
6. Tên trường và mã giá trị của dashboard đổi sang nhãn tiếng Việt ở cửa ra chung; khung YAML, khối mã và đích liên kết giữ nguyên.

**Kiểm.** Dựng thử toàn vault từ dữ liệu thật, không ghi vào vault: 4.538 tệp, 30.009 liên kết nội bộ của trang vấn đề, 0 gãy tệp, 0 gãy tiêu
đề; 3.079 liên kết dẫn thẳng tới khuyến cáo ở trang khác. Đọc 731 chỗ có tên nguồn đứng cạnh mã: 26 chỗ thẻ không chứa tên đó, đọc
từng chỗ đều là cách nhắc hợp lệ. Test mới `tools/test_obsidian_lien_ket_chung_cu_20261222.py`; đột biến 23/23 bị bắt.

**Bài học.** Gắn liên kết theo số ITEM một cách máy móc làm 108 câu trỏ nhầm sang khuyến cáo khác, vì chữ của trang này hay nhắc mã của
trang kia. Với chứng cứ y khoa, trỏ nhầm nguy hiểm hơn không trỏ: phải đo số chỗ trỏ nhầm trên dữ liệu thật, không chỉ đếm số chỗ bấm được.

Bản sửa đầu xếp cảnh báo của cơ quan quản lý chung nhóm với hướng dẫn nhiều khuyến cáo nên bỏ sót ba khuyến cáo an toàn (desogestrel/etonogestrel và
u màng não; thuốc ức chế JAK và ung thư). Test và đột biến đều xanh; chỉ lộ khi đối chiếu số trang nêu ra với số đo độc lập theo PMID.

**Chưa giải.** «An toàn / chuyển tuyến» chỉ có ở 13% khuyến cáo (30% ở nhóm «Áp dụng ngay») vì dashboard không ghi; máy không tự điền. Các
cặp khác quyết định chờ bác sĩ đọc.

**Dọn trùng của hub (bổ sung cùng ngày).** Bước dọn trùng trong `sync_all.py` dời bản dashboard cũ cùng bộ nguồn sang `EBM_MASTER/BACKUPS/`.
Mô phỏng chỉ đọc trên kho thật: 276 trong 605 bản sẽ bị dời. Khi đó chủ đề xuất còn 327 trong 603 (54%), vừa trên chốt chống xoá hàng loạt
50%, nên chốt không chặn: vault ở OneDrive mất 276 ghi chú trong một lượt, và cả 112 trang đang có dòng «Danh mục nguồn đổi lần gần nhất» mất
dòng đó, nên nguồn cũ trông như mới cập nhật.

Nay bộ xuất đọc cả bản đã dời, với ba giới hạn: chỉ đợt dời từ 22/12/2026, chỉ khi còn bản mới hơn cùng lát cắt trong kho (nên bản đã dời
không thành bản hiện hành), và bản không đổi nội dung giữ kết quả cổng cùng ngày đo của lần đo cuối. Đo lại ở BACKUPS sẽ báo đỏ giả vì cổng
tìm sổ chữ ký rút bài cạnh tệp. Dựng lại trên tên tệp thật: đủ 605 bản, 603 chủ đề, 0 bản phải đo cổng lại. Test
`tools/test_xuat_obsidian_ban_da_doi_20261222.py`; đột biến 14/14 bị bắt (một đột biến lọt ở lượt đầu, đã thêm khẳng định).

**Bài học.** Chốt theo tỉ lệ không thấy một lượt xoá lớn nằm ngay trên ngưỡng. Khi công cụ khác dời tệp nguồn, phải đo hệ quả ở nơi tiêu thụ
trước khi chạy.
