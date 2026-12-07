# 07/12/2026 — MCP EndNote báo nhóm «_Cho thung rac…» đã TRỐNG là việc chờ bác sĩ

**Phát hiện:** khi bác sĩ hỏi «kết nối Obsidian và EndNote đã hoàn thiện tốt nhất chưa», đo sống bằng công cụ MCP
`endnote_trang_thai` thấy `nhom_cho_thung_rac: ["_Cho thung rac 20261114 ban trung viem gan B khong PMID"]`. Kiểm bằng
`endnote_kiem_thung_rac` thì nhóm đó còn **0** bản ghi ở thư viện. Hòm việc (`tools/endnote_suc_khoe.py::tinh_trang`) vẫn
đúng: nó đếm từ cơ sở dữ liệu và chỉ giữ nhóm còn bản ghi, nên bác sĩ không nhận dòng giả.

**Nguyên nhân gốc:** `tools/mcp/endnote_ebm_mcp.py::cc_trang_thai` gọi `tinh_trang()` (đã đếm đúng), rồi GHI ĐÈ khoá
`nhom_cho_thung_rac` bằng tên nhóm lấy từ giao diện EndNote. Danh sách đó không có số đếm, nên nhóm đã trống vẫn hiện ở
thanh bên và bị coi là việc chờ. Hai bề mặt của cùng một kết nối cho hai câu trả lời. Agent nào đọc MCP có thể báo bác sĩ
một thao tác thùng rác không có thật (vi phạm KN-02: «không biết» phải nói ra, không đoán thành việc chờ).

**Cách vá:** MCP giữ nguyên số đo của `tinh_trang()`, là một nguồn chung với hòm việc. Chỉ khi cơ sở dữ liệu không đọc được
(`None`) mới kèm tên nhóm từ giao diện, ở khoá RIÊNG `nhom_thung_rac_chua_dem` (đã khử trùng, chỉ tiền tố thùng rác), nói
rõ là chưa đếm được, không phải việc chờ. Mô tả công cụ MCP được cập nhật theo.

**Kiểm hồi quy:**
- `tools/test_mcp_endnote_nhom_thung_rac_trong_20261207.py`: 5 test. Các ca: đầu–cuối trên thư viện giả, khớp hòm việc,
  danh sách rỗng ≠ không đo được, cơ sở dữ liệu hỏng thì vào khoá riêng, EndNote chưa mở.
- Đột biến tay 5/5 bị bắt: ghi đè cũ, coi rỗng là chưa đo, bỏ lọc tiền tố, bỏ khử trùng, bỏ dự phòng.
- Ba test gắn vào ô KN-02 × EndNote của `sync/nguyen-tac-ket-noi.json` để `nguyen_tac_ket_noi.py kiem --chay` chạy.

**Cùng lượt đo (ảnh chụp 07/12/2026, không phải hiện trạng):**
- Ma trận nguyên tắc kết nối: 24/24 ✅, `--chay` 132 chốt đều đạt.
- Đối chiếu ba nơi: 311/311 nguồn «Áp dụng» đồng bộ EndNote ↔ hệ ↔ Obsidian.
- Hàng chờ vào nhóm: 3 bản ghi (Lão khoa 1, Viêm gan B 2) đã đưa vào nhóm qua menu Groups ở chế độ nền.
- Tag thiếu sau khi vào nhóm: 1 cặp (9663 × «Chronic Hepatitis B») đã gắn bằng kéo-thả nền, có giữ khoá.
- Vault Obsidian: báo «cũ» vì vân tay thư mục đề tài tính cỡ tệp `.docx` (Word C1a dựng lại ở yk #547). Nội dung vault
  không đổi; `--ap-dung` ghi 0 ghi chú và cập nhật manifest.
