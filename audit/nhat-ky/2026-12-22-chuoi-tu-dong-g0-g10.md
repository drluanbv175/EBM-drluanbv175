# 22/12/2026 — Diễn tập trọn chuỗi G5→G10 trên bản sao: những chỗ chuỗi tự động còn đứt

**Bối cảnh.** Bác sĩ 22/12/2026: «Tất cả vấn đề phải xuyên suốt đồng bộ». Chạy `tools/chay_xuyen_suot.py` (repo y khoa)
trên bản sao hai đề tài C1a và BTM với dữ liệu giả, khoá ký giả; sổ cái thật không chép vào bản sao.

**Chỗ đứt tìm được và cách vá (tại nguồn, không nới chốt nào)**

| Chỗ đứt | Nguyên nhân gốc | Cách vá |
|---|---|---|
| Đã khoá dữ liệu mới biết thiếu tệp mà kế hoạch phân tích đọc thêm | không khâu nào đọc danh sách tệp đi kèm trong đặc tả G6 trước khi khoá | `so_lieu_kem.py`: đòi đủ trước khi khoá, bản khoá ghi SHA-256 từng tệp, dựng sẵn khuôn trống |
| Sơ đồ luồng bắt gõ tay số đã có trong sổ chọn mẫu, số tổng hợp HIS, dữ liệu khoá | sơ đồ không khai nguồn của từng hộp | `so_do_luong_tu_dong.py`: khai nguồn một lần, máy điền; thiếu nguồn để trống, lệch số thì dừng |
| Sơ đồ luồng mâu thuẫn số vẫn đi tiếp | chuỗi chỉ dừng khi thiếu số, bỏ qua trạng thái LỖI | thêm bước dừng `G6.so_do_lech` |
| C1a luôn thiếu hình tỷ lệ bắt buộc | bộ hình chỉ vẽ biến 0/1, bỏ qua ngưỡng SAP của thang điểm | vẽ theo đúng `nguong_ty_le` |
| G8 báo bản thảo BTM không nêu kết cục chính dù có nêu | phép so giữ chú thích mã biến «(biến …)» mà bản thảo không mang | bỏ chú thích mã biến ở cả ba phía trước khi so |
| Cổng kẹt chỉ báo «phụ thuộc cổng trước» | bảng trách nhiệm rút gọn làm rơi mã tiêu chí | in mã tiêu chí hỏng, cổng giữ nguồn và việc phải sửa |
| Đề tài mới dừng ngay ở G0 vì các ô câu hỏi, thiết kế còn trống | không có nơi để agent ĐỀ XUẤT mà không ghi vào ô quyết định của bác sĩ | `de_xuat_g0_g1.py`: agent soạn tệp đề xuất, máy chấm thử cả hai cổng, bác sĩ đọc MỘT phiếu rồi tự chốt bằng lệnh có xác nhận |
| Cổng đã khoá bị báo «cũ» mỗi khi thượng nguồn sinh lại | độ tươi chỉ so giờ tệp, không biết sổ khoá đã đo lại | đo lại chuẩn khoá trên thượng nguồn hiện tại (`so_khoa.py ghi-can-cu`), ĐẠT mới gỡ cảnh báo |
| G10 hỏi lại sai lệch, hạn chế, tiến độ, tóm tắt đã chốt ở G1–G4 | đề cương lắp cuối không đọc quyết định của cổng trước | `quyet_dinh_da_chot.py` lấp từ `gate_params` và SAP; lời chủ nhiệm luôn thắng |
| G10 thiếu điểm đồng thuận và khác nhau của y văn | không khâu nào giao soạn, chỉ phát hiện ở cổng cuối | tệp `DIEM_CHUNG_Y_VAN_<mã>.json` soạn cùng tổng hợp G0, chuỗi đòi trước bản thảo |
| Kinh phí tự túc bị báo thiếu | đơn giá «–» bị đọc là ô trống | gạch ngang ở đơn giá là «không lập đơn giá»; ô trống vẫn là thiếu |
| Nguồn chỉ có DOI không được kiểm rút bài | biên nhận A12 chỉ nhận PMID, chuỗi không gọi bộ kiểm theo mã | chuỗi tự gọi `kiem_rut_bai_trich_dan.py` trước khi mời ký và trước khi lắp gói; chưa kết luận được thì nêu ở chỗ ký |
| G8 chặn C1a là «báo cáo kết quả chọn lọc» dù cùng một kết cục | so cả dấu ngoặc: «(biến X, Phần 3)» khác «(biến X), Phần 3» | dấu ngắt không tham gia so; chữ vẫn phải khớp liền mạch |
| Gói G10 hỏi lại giả thuyết, kế hoạch phổ biến, tài liệu tiếng Việt | đề cương lắp cuối không đọc G0 và đề cương nộp do người viết | `quyet_dinh_da_chot.py` lấy từ hai nguồn đó; bản máy sinh không được làm nguồn |
| Sửa ở nguồn rồi chạy lại vẫn báo G10 chưa đạt trên gói cũ | bước lắp gói chỉ canh ba tệp | canh mọi tài liệu và mã mà bộ lắp đọc |
| Sổ trạng thái thiếu khối của cổng đã ký | khối do agent gõ tay | `clinical_checkpoint.py --noi-cong-da-ky` chép mốc từ sổ phê duyệt |

**Kiểm hồi quy.** Test và sổ đột biến `config/dot_bien/chay-xuyen-suot-20261222.json`,
`so-do-luong-tu-dong-20261222.json`, `de-xuat-g0-g1-20261222.json`, `g10-tu-lap-do-tuoi-khoa-20261222.json`,
`noi-g8-g10-y-van-20261222.json`, `g10-lay-tu-de-cuong-nop-20261222.json` (repo y khoa). Đề tài BTM trên bản sao đã chạy
trọn G5→G10 tới «mọi cổng đã khoá» (dữ liệu giả, khoá ký giả).

**Bài học.** Test từng công cụ đều xanh trong khi chuỗi vẫn đứt ở chỗ NỐI: sau khi thêm một công cụ vào dây chuyền phải
chạy trọn chuỗi trên bản sao đề tài thật, không chỉ chạy test của riêng công cụ đó.
