# Chứng cứ hình ảnh: siêu âm, X-quang, CT, MRI (25/12/2026, BH210)

Bác sĩ 25/12/2026, nguyên văn: «Chứng cứ hình ảnh nên phải luôn có hình ảnh kết hợp đi kèm một cách chi tiết,các hình ảnh phải đảm bảo tính chính xác và
độ sắc nét tốt nhất». Và: «Mỗi dấu hiệu hình ảnh cần làm rõ: Dấu hiệu gì? Mô tả đặc điểm hình ảnh. Xuất hiện ở bệnh nào? Độ tin cậy ra sao? Có bằng chứng
nghiên cứu hay không? Giúp phân biệt bệnh gì? Ảnh hưởng đến quyết định điều trị thế nào?» · «Hình ảnh phải được đặt trong bối cảnh bệnh nhân cụ thể» · «Chuẩn
hóa tiêu chuẩn chẩn đoán».

## 1. Mục nói về một dấu hiệu hình ảnh thì khai thêm hai trường

```js
{id:"ITEM-07", title:"…", pmid:"…", …,
 images:[{file:"thuyen-tac-phoi-ct.jpg", kind:"CT mạch phổi", caption:"Mũi tên: khuyết thuốc trong thân động mạch phổi.", credit:"Tran 2024, PMID 12345678, CC BY"}],
 imaging:{sign:"…", disease:"…", reliability:"…", differential:"…", impact:"…", standard:"…",
          context:{symptoms:"…", history:"…", labs:"…", risks:"…", ddx:"…"}}}
```

| Ô | Viết gì |
|---|---|
| `sign` | dấu hiệu nhìn thấy trên hình: vị trí, hình dạng, đậm độ hay tín hiệu, chỗ cần nhìn |
| `disease` | bệnh nào cho dấu hiệu này |
| `reliability` | độ nhạy, độ đặc hiệu kèm khoảng tin cậy đúng như bài; không có con số thì nói rõ chỉ có loạt ca hay đồng thuận |
| `differential` | bệnh nào dễ nhầm, và chi tiết nào tách được hai bệnh |
| `impact` | thấy dấu hiệu này thì đổi việc gì: chuyển cấp cứu, chọc hút, dùng hay ngừng thuốc, chỉ theo dõi |
| `standard` | tiêu chuẩn xác định, phân loại nguy cơ, mức độ, hệ báo cáo đang dùng (BI-RADS, LI-RADS, Lung-RADS, PI-RADS, TI-RADS…) kèm phiên bản |
| `context` | triệu chứng · tiền sử · xét nghiệm · yếu tố nguy cơ · chẩn đoán phân biệt của người bệnh nên được chụp |

Thiếu một ô, hoặc có `imaging` mà không có `images`, thì cổng `verify_dashboard.py` chặn. Mục về nguyên tắc (ai cần chụp, thuốc cản quang, tia xạ) không mô tả
dấu hiệu nào thì không khai `imaging`; có ảnh phù hợp thì vẫn khai `images`.

## 2. Ảnh nào được dùng

1. Bài có giấy phép CC. Hình ghi «reproduced», «reprinted», «with permission», «courtesy» hoặc lấy từ trang thứ ba thì bỏ, dù bài mang CC BY.
2. Mở từng ảnh ra xem, đọc cạnh chú thích gốc. Ảnh không thấy đúng điều chú thích nói, hoặc chú thích để ngỏ chẩn đoán khác, thì bỏ. Nhiều khung hình trong một
   ảnh ⇒ chú thích tiếng Việt nói rõ khung nào là gì.
   Đọc cả tên bài và kết luận của ca, không chỉ chú thích hình: chú thích ghi «gãy» có thể thuộc một bài báo cáo ca đọc nhầm (BH214). Ca phức tạp hơn mục đang
   minh hoạ, tuổi hoặc giới khác đối tượng của mục, thì nói ra ở chú thích.
3. Có tên người bệnh, số hồ sơ hay ngày sinh trên phim ⇒ cắt hoặc bỏ. Mắt đọc dễ sót chữ nhỏ: `them` tự quét chữ (macOS), dòng lô khai `chu_da_xem` khi chữ
   đó vô hại; quét cả kho: `python3 tools/kho_hinh_anh.py quet-chu`. Máy không quét được thì mở ảnh, phóng to từng góc (BH214).
4. Lấy bản lớn nhất nguồn mở cho phép. Dưới 600 px cổng chặn, dưới 1.000 px cổng nhắc. Không phóng to hay làm nét bằng phần mềm: chi tiết sinh thêm là chi tiết giả.
5. Chú thích và nguồn ghi bằng tiếng Việt; `credit` có tác giả, năm, PMID, giấy phép.

Đưa ảnh vào kho chỉ qua một cửa: `python3 tools/kho_hinh_anh.py them --lo <tệp>.json` (chạy khô), rồi `--ghi`. Công cụ tự đo cỡ ảnh, tính băm, tra rút bài của bài
nguồn; khuôn tệp lô: `python3 tools/kho_hinh_anh.py mau`. Kiểm kho: `python3 tools/kho_hinh_anh.py kiem`.

## 3. Nguồn và mức

- Độ chính xác: tổng quan hệ thống của nghiên cứu chẩn đoán trước, nghiên cứu đơn lẻ sau. Thẩm định bằng QUADAS-3. Tách hai câu hỏi: «hình ảnh có đúng không» và
  «chụp có làm người bệnh khá hơn không»; câu thứ hai cần thử nghiệm.
- Hệ phân loại là văn bản chính thức: `design` mở đầu bằng «Phân loại chính thức» hoặc «Tiêu chuẩn phân loại», `normativeBasis:"official-classification"`. Chỉ
  đọc được tóm tắt ⇒ `partial`, tối đa «cân nhắc».
- Tiêu chuẩn ACR phần lớn chỉ mở tóm tắt; không chép bảng điểm từ trí nhớ.

## 4. Nối vào vấn đề, Obsidian, EndNote và lượt định kỳ

- Bảng nối `sync/hinh-anh-theo-van-de.json`: `noi` ghi vấn đề dùng mục hình ảnh nào; `khong_can` ghi vì sao một vấn đề không cần hình. Dựng vấn đề mới thì thêm vào
  một trong hai. Obsidian đọc tệp này để đặt ảnh vào trang vấn đề; ảnh chép vào `06 Hình ảnh` của vault.
- Lượt tuần và lượt tháng đo trục «hình ảnh» trong sổ độ phủ: chỗ nối gãy, ảnh sai băm, bài nguồn bị rút, vấn đề chưa có hình. Bài nguồn của ảnh được tra rút bài
  hằng tháng cùng tài liệu tham khảo.
- Dựng bảng hình ảnh mới thì khai tên ở khoá `bang` của cùng tệp, trước khi nạp EndNote: `ten` mở đầu «Chẩn đoán hình ảnh — …», `khi` ghi triệu chứng hoặc
  tình huống mở bảng. Obsidian, nhóm EndNote và mặt tiền lấy cùng tên đó; không khai thì bảng nằm lẫn như một bệnh thường (BH213).
- Trong EndNote, bài hình ảnh nằm ở nhóm hình ảnh và cả ở nhóm bệnh đang dùng nó: mở nhóm COPD là thấy bài về hình ảnh của COPD. Sau khi thêm mục hoặc thêm
  chỗ nối, đo bằng `python3 tools/noi_hinh_anh_endnote.py`; còn thiếu thì phiên có người giữ khoá giao diện (`python3 tools/gan_tag_endnote.py --giu-khoa 30`)
  rồi chạy lại với `--ap-dung`; EndNote nằm phía trước suốt lượt, khoảng năm giây một nhóm. Công cụ chỉ thêm bài vào nhóm đã có.
- Độ phủ theo BỆNH: danh mục ở `sync/danh-muc-benh-hinh-anh.json`, đo bằng `python3 tools/do_phu_hinh_anh_theo_benh.py` (bệnh thiếu, mục chưa có ảnh, con trỏ
  gãy, ảnh nhỏ). Dựng mục mới thì đổi `thieu` của bệnh đó thành `muc` trong cùng lượt (BH214).
- Bảng hình ảnh lên bản nối tiếp thì giữ nguyên mã `ITEM-xx` của mục cũ; đổi mã thì sửa bảng nối cùng lúc.
