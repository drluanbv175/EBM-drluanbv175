# 22/12/2026 — Công cụ ghi cứng `~/.claude` nên báo «mất 5 plugin» giả và không nối skill vào phiên

**Hiện tượng.** Từ 20/12/2026 máy Mac dùng thư mục cấu hình khác qua `CLAUDE_CONFIG_DIR`. Mọi phiên sau đó đều in «0 plugin, 0
skill, 5 plugin biến mất». Skill của repo không được nối vào phiên; phép đếm sử dụng bỏ sót mọi phiên mới.

**Nguyên nhân.** 33 công cụ trong `tools/` viết thẳng `Path.home() / ".claude"`. Biến môi trường đổi thì công cụ vẫn nhìn chỗ cũ.

**Vá.** Một nguồn chung `tools/thu_muc_claude.py`; các công cụ hỏi nguồn này. Đổi thư mục cấu hình ⇒ gộp thành MỘT dòng nhắc;
plugin mất thật vẫn đỏ.

**Kiểm.** `tools/test_thu_muc_claude_20261222.py`, 15/15 đột biến. Có bài quét chặn ghi cứng quay lại.

**Bài học.** Báo đỏ hàng loạt cùng lúc thường là phép đo nhìn sai chỗ. Kiểm nơi đo trước khi kết luận dữ liệu mất.
