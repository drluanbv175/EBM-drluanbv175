# 05/12/2026 — CONSORT 2025 mục 27 «đạt» nhờ tiêu đề §4b của G7 (xanh giả K18)

**Phát hiện:** 04/12/2026 ở kịch bản trọn vòng RCT bắt chéo; tái hiện 05/12/2026 trên khuôn G7 thật.

**Nguyên nhân gốc:** `run_g7_auto._khoi_ton_hai_ket_qua` LUÔN in tiêu đề «**§4b Tác hại theo nhóm — biến cố bất lợi
(CONSORT 2025 mục 27):**». Yếu tố cũ của mục 27 trong K18 (`tieu_chi_ban_thao._CONSORT["27"]`) chỉ là cụm thuật ngữ
«tác hại | biến cố bất lợi | tác dụng phụ | adverse events | harms». Khi dưới tiêu đề có chữ nhưng KHÔNG có số tác hại
nào («Biến cố bất lợi được theo dõi trong suốt nghiên cứu.»), luật `chi_o_nhan` thấy «có nội dung dưới tên mục» và nhận
DÒNG TIÊU ĐỀ làm bằng chứng ⇒ mục 27 «đạt». Mục 27 đòi tác hại/biến cố ngoài ý muốn ở MỖI nhóm — tức là số.

**Cách vá (repo y khoa):**
- `TAC_HAI_CO_SO_BT`: thuật ngữ tác hại ĐI CÙNG số đếm/tỷ lệ trong cùng câu (n/N, n (%), %, «n = …», «n người/ca/biến
  cố»; số đứng trước hoặc sau thuật ngữ), hoặc câu khẳng định không có biến cố ở các nhóm (tiếng Việt và tiếng Anh).
  Khoảng khớp `_CUNG_CAU` (≤ 200 ký tự) không vượt ranh giới câu và không vượt cuối dòng tên mục in đậm («…:**») — tên
  mục không bao giờ là bằng chứng của số bên dưới.
- G7: mô tả SAP §15 không mang thuật ngữ tác hại («Hạ đường huyết nặng») ⇒ nhãn kết cục gắn « — tác hại theo nhóm»
  (dùng chung regex `tieu_chi_ban_thao.TAC_HAI_BT`) để số tác hại THẬT không bị K18 báo thiếu (lỗi ngược chiều).

**Kiểm hồi quy:** `tests/test_consort27_tac_hai_co_so_20261205.py` (5 test: 4 ca âm gồm số ở câu khác; ô chờ ⇒ «chưa
đo» ở chế độ nháp và «thiếu» khi có số liệu; 6 cách viết hợp lệ; khuôn G7 thật với nhãn bổ sung). 8 đột biến định kỳ
C27-* trong `config/dot_bien_dinh_ky.json` — `kiem_dot_bien_dinh_ky.py` trên worktree tạm của HEAD: mọi đột biến bị bắt.
84 tệp test chạm K18/G7: 2074 đạt, 6 bỏ qua (đo 05/12/2026).

**Dạy agent:** `viet-ban-thao` — câu tác hại phải mang số theo nhóm trong cùng câu; giữ nhãn « — tác hại theo nhóm».
