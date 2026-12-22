# 22/12/2026 — Gỡ bốn plugin cài riêng không dùng; giữ hướng dẫn Cochrane và máy chủ MCP `pubmed-search`

Bác sĩ 22/12/2026: «5 plugin chưa cài không có dùng và không cần thì loại bỏ cho tôi».

## Đo trước khi gỡ (bản ghi phiên trên Mac)

| Plugin | Lượt gọi skill/công cụ thật | Lần cuối | Xử lý |
|---|---|---|---|
| claude-code-harness | 2 | 23/08/2026 | Gỡ |
| humanizer | 1 | 07/2026 | Gỡ |
| meta-pipe | 1 | 08/2026 | Gỡ |
| pubmed-search (plugin) | 0 | chưa từng | Gỡ |
| cochrane | 14 | 08/10/2026 | Thôi bắt buộc cài; giữ hướng dẫn `_CONNECTOR-CHUNG-CU.md` §2quater |

Máy chủ MCP `pubmed-search` khai ở `.mcp.json` là thứ khác plugin cùng tên: 87 lượt gọi thật ⇒ giữ nguyên.

## Triệu chứng dẫn tới việc này

Hook đầu phiên báo «BIẾN MẤT khỏi kho» và «trôi dạt, cần cài lại» cho cả năm plugin ở mỗi phiên, dù không việc nào cần tới
chúng. Đỏ lặp lại mà không ai xử lý thì người đọc quen bỏ qua luôn cả những dòng đỏ thật.

## Đã đổi

- `sync/plugin-manifest.json`: năm mục `can_o_may: []` kèm lý do; `tools/moc_chuan_plugin.json`: mốc Mac không còn plugin.
- `tools/orchestrator/plugin_ownership_registry.json` và `worker_inventory.py`: bỏ bốn provider, sáu worker; chủ nội bộ tự làm.
- `plugin-router-chatgpt`: `PLUGIN_IDS` rỗng, catalog rỗng.
- Năm lệnh tiếng Việt trỏ sang agent nội bộ: `/xoa-dau-vet-ai` → `hieu-dinh-song-ngu`, `/gop-tron-goi` → `meta-phan-tich`,
  `/tim-chu-de-gop` → `khoang-trong-nghien-cuu`, `/sang-loc-nghien-cuu` → `tong-quan-y-van`, `/kiem-prisma` → `binh-duyet`.
- Doctrine agent, CLAUDE.md, tài liệu đồng bộ, `setup-claude-cli.sh`; danh mục công cụ sinh lại từ bản chụp Mac.

## Bài học: «khai rỗng» khác «không đọc được»

Bốn chỗ (cổng `verify_plugin_orchestration.py`, chốt BH86, chốt BH141, một test) coi danh sách plugin RỖNG là lỗi, vì trước nay
rỗng chỉ xảy ra khi đọc hỏng. Nới thẳng thành «rỗng cũng được» sẽ che ca hằng `PLUGIN_IDS` bị đổi thành biểu thức động. Nay
`dong_bo_skill_claude_codex.doc_plugin_ids` trả `None` khi không đọc được và `()` khi khai rỗng; chỉ `None` mới đỏ.
Test `test_catalog_reads_claude_code_cache` dùng bộ plugin giả, vì chạy trên bộ thật đã rỗng thì phép thử xanh rỗng.
