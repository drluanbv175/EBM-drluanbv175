# 18/12/2026 — Claude Duet đọc và ghi Obsidian, EndNote qua hòm thư (cờ tắt)

## Bối cảnh
Bác sĩ yêu cầu (18/12): «giờ giải quyết vấn đề Claude Duet có quyền ghi và đọc Obsidian và Endnote giúp tôi».
Các ràng buộc đã chốt trước đó vẫn giữ nguyên:
- Máy Mac «Dr Luân BV175» là nơi DUY NHẤT ghi vault (12/12).
- EndNote chỉ được ghi trên Mac, có khoá, chạy khô trước.
- Bản đồ vấn đề, khoảng trống và Vòng khoảng trống phải đồng bộ cùng một lượt, không làm lẻ.
- Không có gì tự chạy (14/12).

## Đường đọc (không cần mã mới)
- **Vault:** các tệp `.md` trên OneDrive, đọc qua kết nối Microsoft 365.
- **Trạng thái hệ thống:** `Claude AI/state/*.json` (vòng khoảng trống, đối chiếu ba nơi, cây chuyên khoa EndNote, hòm việc), đọc qua kết nối Microsoft 365.
- **EndNote:** đọc qua ảnh chụp trong `state/`, không bao giờ đọc hay tải `.enl/.Data` lên đám mây.

## Đường ghi
1. **Đám mây (`tools/soan_goi_duet.py`):** dựng gói `ebm.hop_thu_duet/1` và kiểm trước bằng chính hàm `kiem_goi` / `xac_minh` của `nhan_hop_thu_duet.py`.
   - Mã gói băm theo nội dung.
   - Gói có PII bị từ chối và không lặp lại giá trị.
   - PMID/DOI giả bị từ chối.
   - Phần cần danh mục, sổ khoảng trống hoặc mạng được ghi lại là «Mac sẽ xét».
   - Chỉ ghi tệp cục bộ. Việc tải gói lên hòm thư OneDrive cần bác sĩ đồng ý từng lần.
2. **Mac (`Ap Hop Thu Claude Duet.command`):** bác sĩ bấm thì máy chạy theo thứ tự sau.
   - Kiểm an toàn đồng bộ.
   - Hòm thư → vault: chạy khô, hỏi «CO», rồi ghi một lượt (sổ, vault, bản đồ, vòng khoảng trống cùng lượt).
   - Hòm thư → EndNote: chạy khô, hỏi «CO», rồi ghi qua khoá.
   - Nút không đụng git, không bật cờ, không xoá gói.
3. **`nap_endnote_chu_de.py --hop-thu`:** đọc sổ `state/hop-thu-duet.json` (`ebm.so_hop_thu_duet/1`).
   - Chỉ lấy gói `da_nhan`, gom theo chủ đề, khử trùng theo PMID/DOI.
   - Đi qua `nap_nhieu` có sẵn (danh sách loại trừ, khoá, khử trùng với thư viện) vào nhóm «Duet · <chủ đề>».
   - Không gọi tóm tắt (không tốn API). Nhóm đã có không nhận bài mới mà xếp vào hàng chờ kéo tay, như cũ.

## Cờ (đều TẮT)
- `EBM_HOP_THU_DUET` / `hop_thu_duet`: khi tắt, nút dừng sau bước chạy khô và báo rằng việc bật cờ do bác sĩ quyết.
- I0 `so_khoang_trong_hop_nhat`: chưa bật trên Mac (ngày 18/12 chưa có `state/so-khoang-trong.json`), nên mã KT chỉ được xét trên Mac.

## Kiểm
- `tools/test_duet_doc_ghi_20261218.py`: 38 ca đạt.
- Kiểm đột biến 13/13 bị bắt.
  - Ban đầu lọt một ca: «true ||» trước câu hỏi CO ở bước EndNote. Đã thêm chốt: lệnh ghi phải nằm ngay trong khối `if hoi_co "…"; then`.
- 40 tệp test liên quan `nap_endnote_chu_de`: 963 đạt, 2 bỏ qua.
- Các test quét toàn repo: 254 đạt, 1 bỏ qua.
- `nguyen_tac_ket_noi.py kiem`: 24/24 ô đạt, khoá v2 giữ nguyên.

## Còn mở
- Chưa kiểm rút bài (retraction) trong hòm thư (đã ghi từ 13/12).
- Đám mây không gọi được PubMed E-utilities (proxy 403), nên xác minh cuối cùng nằm ở Mac.
- Cách kích hoạt: bác sĩ bấm nút, hoặc cho phép dùng máy tính.
