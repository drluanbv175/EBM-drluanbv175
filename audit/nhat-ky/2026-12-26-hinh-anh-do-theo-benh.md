# 26/12/2026 — Hình ảnh đủ theo vấn đề mà còn thiếu theo bệnh, và một phim lộ mã người bệnh

**Bác sĩ, nguyên văn:** «Tất cả các hình ảnh phải sắc nét,rõ ràng và vấn đề chẩn đoán hình ảnh phải phủ đầy đủ các bệnh,việc trình bày đúng chuẩn để việc đọc,tiếp cận và áp dụng một cách dễ dàng;Vấn đề trình bày phải đảm bảo tính tư duy rõ ràng.» Mã chốt: BH214.

**Nguyên nhân:** sổ độ phủ đếm theo vấn đề của hệ, nên báo đủ khi mỗi vấn đề có một hình. Không phép đo nào hỏi «bệnh này đã có hình chưa». Danh mục 267 bệnh lập hôm nay cho thấy trước đợt bổ sung có 149 bệnh chưa có, trong đó nhiều bệnh thường gặp: thủng tạng rỗng, trật khớp vai, gãy cổ tay, áp xe gan, lao cột sống.

**Đã làm:** mười bảng bổ sung (bảng thứ mười, `HinhAnh_BoSung6_BenhItGap_NgoaiTru`, phủ 27 bệnh ít gặp hơn; buồng trứng đa nang có thêm ảnh), đo lại 267/267 bệnh có mục kèm ảnh; `sync/danh-muc-benh-hinh-anh.json` và `tools/do_phu_hinh_anh_theo_benh.py` đo theo bệnh; bệnh chưa có mục phải ghi mức và lý do. `kho_hinh_anh.py them` quét chữ trên ảnh, thêm lệnh `quet-chu`.

**Bẫy:**
- **Quét chữ nguyên khổ bỏ sót chữ nhỏ.** Một phim cột sống lọt qua lượt đọc nguyên khổ dù in mã người bệnh và tuổi; chia ảnh thành bốn ô, phóng gấp đôi thì thấy. Đã cắt phim và ghi đè. Sau đó quét 389 ảnh: ba ảnh bị nêu, mở xem đều là thông số máy, vạch trục, nhãn của bài báo.
- **Chú thích hình đúng nguyên văn vẫn có thể sai bệnh.** Hình ghi «fracture at the base of the fifth metatarsal» thuộc một ca xương phụ bị đọc nhầm là gãy; điều đó chỉ nằm ở kết luận của bài. Người thẩm định độc lập bắt được, máy không bắt được. Phải đọc cả tên bài và kết luận.
- **Ảnh của ca nặng hơn mục đang nói:** phim «sỏi bàng quang» có khí trong thận, là viêm thận bể thận sinh hơi. Không nói ra là bỏ mất một cấp cứu trên chính hình dạy học.
- Bản lớn hơn thường nằm trong PDF của bài, không nằm ở tệp ảnh rời. Tạp chí có khi in đổi hai hình cho nhau; so nội dung ảnh trước khi thay.
- **Ca trong hình khác nhóm người của mục:** phình động mạch khoeo ở trẻ 14 tuổi bị xơ cứng củ, dị vật ở trẻ em, huyết khối thất trái do viêm cơ tim. Chú thích hình không nói; chỉ thấy khi mở tên và phần đầu của bài. Phải nêu ra ở chú thích.
- **Cùng một dấu nguy hiểm mà ngưỡng khác nhau giữa tóm lược đầu bảng và mục** (bướu cổ khó thở khi nằm): mọi cổng máy vẫn xanh, người thẩm định độc lập bắt được.

**Kiểm:** `tools/test_do_phu_hinh_anh_theo_benh_20261226.py`, chốt BH214, kiểm đột biến. Danh mục do máy lập từ thực hành ngoại trú người lớn, không phải danh sách của một hội nào; ảnh chưa có bác sĩ chẩn đoán hình ảnh đọc lại.
