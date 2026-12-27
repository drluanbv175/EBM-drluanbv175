# 27/12/2026 — Kiểm nhanh trước khi đẩy vẫn xanh mà CI đỏ cả ba máy vì một câu trong tệp quy trình

**Chuyện gì xảy ra.** PR gốc 1013 thêm một câu vào `.claude/agents/_TU-CHINH-SUA-PROTOCOL.md`, viết tên công cụ là
`tools/tham_dinh_ket_luan.py`. Công cụ đó nằm ở kho y khoa, không có ở kho gốc. Phép thử
`test_tham_dinh_truoc_ket_luan_20261224.py` đòi mọi công cụ viết dạng `tools/…` trong mục này phải có thật, nên lượt CI
52120864717 đỏ ở cả ba máy: 1 phép thử đỏ, 12.467 phép thử xanh.

**Vì sao không thấy sớm.** Bước `thu_doi` của lượt kiểm trước khi đẩy chỉ chạy tệp phép thử vừa đổi. Lần này chỉ có chữ
trong tệp chỉ dẫn đổi, tệp phép thử đọc nó thì không. Người sửa cũng không chạy tệp đó, vì tên nó không gợi gì tới câu
vừa thêm.

**Sửa.**
- Câu trong tệp quy trình ghi đủ `medical-ebm-automation/tools/tham_dinh_ket_luan.py`. Không nới phép thử.
- Bước `thu_doi` chạy thêm mọi tệp phép thử ghi thẳng đường dẫn của một tệp chỉ dẫn vừa đổi (`.claude/agents`,
  `.claude/rules`, `CLAUDE.md`). Với PR 1013, luật này kéo vào 3 tệp ở kho gốc và 12 tệp ở kho y khoa, có đúng tệp đã đỏ.

**Giới hạn.** Phép thử ghép đường dẫn từ tên agent (`f"{ten}.md"`) hoặc quét cả thư mục thì luật này không nhận ra; CI
vẫn là nơi bắt cuối cùng.
