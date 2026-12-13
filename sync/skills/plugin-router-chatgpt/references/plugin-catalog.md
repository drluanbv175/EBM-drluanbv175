# Danh mục plugin và skill đã cài

Tệp được sinh tự động; chỉ đọc mục plugin liên quan, không nạp toàn bộ vào ngữ cảnh.
Tổng số skill duy nhất: **50** trên **4** plugin.

## `humanizer@humanizer`

- Skill tìm thấy: **1**

- `@humanizer:humanizer` — [Viết lách] Xoá dấu vết văn phong máy trong một đoạn văn bản. Dùng khi biên tập bài viết cho tự nhiên hơn. Từ khoá: humanizer, AI-generated writing.

## `claude-code-harness@claude-code-harness-marketplace`

- Skill tìm thấy: **25**

- `@claude-code-harness:agent-browser` — [Lập trình] Điều khiển trình duyệt tự động: mở trang, điền biểu mẫu, chụp màn hình, thu thập dữ liệu. Từ khoá: browser automation.
- `@claude-code-harness:breezing` — [Lập trình] Chế độ chạy theo NHÓM — tên gọi cũ tương đương harness-work có điều phối nhiều agent. Từ khoá: team execution.
- `@claude-code-harness:cc-update-review` — [Lập trình] Chốt chất lượng khi tích hợp bản cập nhật Claude/Codex; bắt trường hợp chỉ thêm tài liệu mà chưa có mã thật. Từ khoá: update review.
- `@claude-code-harness:ci` — [Lập trình] Chữa cháy CI: build đỏ, test hỏng, pipeline lỗi. Từ khoá: CI failure, build error.
- `@claude-code-harness:cursor-ask` — [Lập trình] Hỏi Cursor ở chế độ CHỈ ĐỌC để điều tra, bàn thiết kế, phản biện — không cho sửa file. Từ khoá: cursor ask.
- `@claude-code-harness:cursor-do` — [Lập trình] Giao MỘT việc có sửa file cho Cursor trong nhánh làm việc tách biệt rồi thu kết quả về. Từ khoá: cursor do.
- `@claude-code-harness:cursor-review` — [Lập trình] Nhờ Cursor rà soát như ý kiến thứ hai; kết luận cuối vẫn thuộc về bên chính. Từ khoá: cursor review.
- `@claude-code-harness:cursor-setup` — [Lập trình] Cài và kiểm tra nền Cursor cho harness. Từ khoá: cursor setup.
- `@claude-code-harness:escape-skill`
- `@claude-code-harness:failure-codifier` — [Lập trình] Rút ra các kiểu lỗi LẶP LẠI từ những lần chạy nhiều agent, để lần sau tránh đúng vết cũ. Từ khoá: failure patterns.
- `@claude-code-harness:harness-accept` — [Lập trình] Dựng trang HTML NGHIỆM THU cho người không rành kỹ thuật xem trước khi quyết định phát hành. Từ khoá: acceptance demo.
- `@claude-code-harness:harness-loop` — [Lập trình] Chạy việc DÀI HƠI theo vòng lặp, tự hẹn giờ quay lại với ngữ cảnh mới. Dùng cho việc nhiều giờ. Từ khoá: harness loop.
- `@claude-code-harness:harness-plan` — [Lập trình] Lập KẾ HOẠCH công việc có kiểm chứng, quản lý Plans.md và đồng bộ tiến độ. Dùng khi bắt đầu một hạng mục sửa hệ thống. Từ khoá: harness plan, Plans.md.
- `@claude-code-harness:harness-plan-brief` — [Lập trình] Dựng trang HTML TÓM TẮT KẾ HOẠCH dễ đọc cho người không rành kỹ thuật, trước khi bắt tay làm. Từ khoá: plan brief.
- `@claude-code-harness:harness-progress` — [Lập trình] Dựng trang HTML THEO DÕI TIẾN ĐỘ phiên làm việc để liếc nhanh. Từ khoá: progress tracker.
- `@claude-code-harness:harness-release` — review も release も行わず止めます。
- `@claude-code-harness:harness-review` — [Lập trình] RÀ SOÁT mã nguồn, kế hoạch và phạm vi từ nhiều góc; kiểm bảo mật và chất lượng. Từ khoá: harness review, code review.
- `@claude-code-harness:harness-setup` — [Lập trình] Khởi tạo dự án, cài công cụ, cấu hình agent, dựng bộ nhớ và đồng bộ bản sao skill. Từ khoá: harness setup, init.
- `@claude-code-harness:harness-sync` — [Lập trình] Đối chiếu Plans.md với mã thật, phát hiện lệch, cập nhật mốc và rút kinh nghiệm. Dùng khi hỏi 'đang làm tới đâu'. Từ khoá: harness sync, drift.
- `@claude-code-harness:harness-work` — [Lập trình] THỰC THI các việc trong Plans.md, từ một việc lẻ tới chạy song song cả nhóm. Từ khoá: harness work, implement.
- `@claude-code-harness:japanese-writing-drafter` — [Lập trình] Bắt lúc người dùng sửa cách diễn đạt TIẾNG NHẬT của agent, rồi ghi đề xuất luật văn phong vào proposals.jsonl chờ người duyệt — nơi DUY NHẤT ghi file đó, không đụng rules.jsonl. Dùng khi người dùng nói 表現を直して, 文体を直して, その言い方はNG. KHÔNG dùng để duyệt/liệt kê đề xuất hay quét văn bản theo từ điển sẵn có — đã có script riêng. Từ khoá: writing-rule proposal, writing lint.
- `@claude-code-harness:maintenance` — [Lập trình] Dọn dẹp và lưu trữ file: Plans.md phình to, nhật ký phiên, log cũ. Từ khoá: cleanup, archiving.
- `@claude-code-harness:memory` — [Lập trình] Quản lý bộ nhớ dự án và tìm kiếm xuyên công cụ; giữ decisions.md và patterns.md. Từ khoá: memory, SSOT.
- `@claude-code-harness:session-send` — [Lập trình] Gửi thông điệp liên phiên tới agent khác — dùng khi bác sĩ yêu cầu báo phiên khác, bàn giao phiên, hoặc \"nói với agent kia\". Từ khoá: session send, cross-session message.
- `@claude-code-harness:zz-review-empty`

## `meta-pipe@meta-pipe`

- Skill tìm thấy: **14**

- `@meta-pipe:brainstorm-topic` — [Phân tích gộp — bước 0] Động não tương tác để tìm và gọt chủ đề phân tích gộp. Dùng khi chưa có chủ đề rõ, hoặc muốn thử nhiều hướng trước khi chốt câu hỏi. Từ khoá: brainstorm topic.
- `@meta-pipe:ma-agent-teams` — [Phân tích gộp — điều phối] Lập đội agent cho dây chuyền phân tích gộp: tạo đội, sinh thành viên, quản danh sách việc và bàn giao giữa các chặng. Dùng cho đề tài lớn chạy nhiều chặng song song. Từ khoá: agent team orchestration.
- `@meta-pipe:ma-data-extraction` — [Phân tích gộp — bước 5] Định nghĩa khung trích xuất, bóc dữ liệu từ toàn văn và lưu vào cơ sở dữ liệu có cấu trúc. Dùng khi chuyển từ thu thập toàn văn sang phân tích thống kê. Từ khoá: data extraction.
- `@meta-pipe:ma-end-to-end` — [Phân tích gộp — điều phối] Chạy TRỌN dây chuyền phân tích gộp từ file TOPIC.txt tới bản thảo cuối và thư phản hồi phản biện. Dùng khi đã có chủ đề và muốn đi hết một mạch. LƯU Ý: đề tài chính thức của bác sĩ nên đi qua agent `dieu-phoi-nghien-cuu` để có cổng G0–G10 và chữ ký. Từ khoá: meta-analysis pipeline, end-to-end.
- `@meta-pipe:ma-fulltext-management` — [Phân tích gộp — bước 4] Thu thập và quản lý PDF toàn văn của các nghiên cứu được chọn, ghi vết nguồn gốc, chuẩn bị tài liệu cho khâu trích xuất. Dùng khi chuyển từ sàng lọc sang trích xuất dữ liệu. Từ khoá: fulltext management.
- `@meta-pipe:ma-manuscript-quarto` — [Phân tích gộp — bước 8] Dựng và kết xuất bản thảo theo cấu trúc IMRaD bằng Quarto, nhúng sẵn hình và bảng. Dùng khi chuyển từ kết quả phân tích sang bản thảo. Từ khoá: Quarto, IMRaD manuscript.
- `@meta-pipe:ma-meta-analysis` — [Phân tích gộp — bước 6] Chạy thống kê gộp bằng R (có renv): ước lượng hiệu ứng, tính không đồng nhất, chẩn đoán sai lệch công bố, xuất hình và bảng. Dùng khi đã trích xuất xong dữ liệu từ các nghiên cứu. Từ khoá: meta-analysis, R, renv.
- `@meta-pipe:ma-peer-review` — [Phân tích gộp — bước 9] Đóng vai Phản biện 1 và Phản biện 2 cho bản thảo phân tích gộp: soi tính chặt chẽ, khả năng tái lập và tuân thủ chuẩn báo cáo. Dùng để tự thử trước khi nộp; KHÔNG thay bình duyệt độc lập thật (cổng G8). Từ khoá: peer review simulation.
- `@meta-pipe:ma-publication-quality` — [Phân tích gộp — bước 7] Kiểm chất lượng mức tạp chí lớn: báo cáo PRISMA/MOOSE, chẩn đoán nâng cao (Hartung-Knapp, khoảng dự báo, phân tích ảnh hưởng), bảng GRADE Summary of Findings, rà khẳng định và đối chiếu chéo. Dùng khi chuẩn bị gói nộp cuối. Từ khoá: PRISMA, MOOSE, GRADE SoF.
- `@meta-pipe:ma-screening-quality` — [Phân tích gộp — bước 3] Sàng lọc tiêu đề và tóm tắt, áp tiêu chuẩn chọn/loại, đánh giá chất lượng và nguy cơ sai lệch. Dùng khi chọn nghiên cứu đủ điều kiện đưa vào gộp. Từ khoá: screening, risk of bias.
- `@meta-pipe:ma-search-bibliography` — [Phân tích gộp — bước 2] Tìm y văn bằng Python (qua uv), truy vấn PubMed và các CSDL khác, khử trùng lặp, lưu thư mục tài liệu theo từng vòng tìm. Dùng khi dựng hoặc cập nhật kho chứng cứ. Từ khoá: literature search, PubMed.
- `@meta-pipe:ma-topic-intake` — [Phân tích gộp — bước 1] Nhận chủ đề từ TOPIC.txt, chuyển thành đề cương PICO/PECO, xác định tiêu chuẩn chọn, kết cục và phạm vi tìm kiếm. Dùng khi khởi động một đề tài phân tích gộp mới. Từ khoá: topic intake, PICO.
- `@meta-pipe:module-management` — [Phân tích gộp — bảo trì] Kiểm và cập nhật sổ đăng ký module của dây chuyền. Dùng sau khi thêm script hoặc tính năng mới, để tài liệu và tích hợp không bị lệch. Từ khoá: module registry.
- `@meta-pipe:post-to-discussion` — [Phân tích gộp — chia sẻ] Đăng đề tài đã hoàn thành lên bảng Discussions của kho meta-pipe trên GitHub. Dùng khi muốn chia sẻ kết quả. LƯU Ý: đây là đăng CÔNG KHAI ra ngoài — kiểm kỹ không còn dữ liệu bệnh nhân hay thông tin định danh trước khi gửi. Từ khoá: share project, GitHub Discussions.

## `pubmed-search@pubmed-search`

- Skill tìm thấy: **10**

- `@pubmed-search:pubmed-export-citations` — [PubMed 7] Xuất danh mục trích dẫn ra RIS/BibTeX/EndNote/Zotero/Mendeley. Dùng khi chuyển kết quả tìm sang phần mềm quản lý tài liệu. Xuất xong nên chạy /kiem-trich-dan để xác minh PMID/DOI có thật và chưa bị rút. Từ khoá: xuất trích dẫn, RIS, BibTeX, EndNote, Zotero, danh mục tài liệu.
- `@pubmed-search:pubmed-fulltext-access` — [PubMed 5] Lấy TOÀN VĂN hợp pháp — ưu tiên bản truy cập mở (PMC, Unpaywall), trích hình, gợi ý đường truy cập qua thư viện cơ sở. Chỉ lấy bản được phép; KHÔNG vượt tường phí. Từ khoá: toàn văn, tải PDF, truy cập mở, PMC, xin bài.
- `@pubmed-search:pubmed-gene-drug-research` — [PubMed 8] Tra GENE, HOẠT CHẤT và BIẾN THỂ — search_gene, search_compound, search_clinvar (PubChem, ClinVar). Dùng cho câu hỏi dược lý/di truyền, ví dụ ý nghĩa lâm sàng của một biến thể. KHÔNG thay tư vấn di truyền. Từ khoá: gene, biến thể, ClinVar, hoạt chất, PubChem, ý nghĩa lâm sàng.
- `@pubmed-search:pubmed-mcp-tools-reference` — [PubMed 10] Tra cứu đầy đủ 45 công cụ của MCP pubmed-search — dùng khi không nhớ có công cụ nào hoặc muốn gọi thẳng một công cụ cụ thể. Từ khoá: danh sách công cụ, có những công cụ gì, tra cứu công cụ, tool reference.
- `@pubmed-search:pubmed-multi-source-search` — [PubMed 4] Tìm ĐỒNG THỜI nhiều cơ sở dữ liệu — PubMed, Europe PMC, OpenAlex, CORE, Semantic Scholar. Dùng khi cần độ phủ rộng hơn PubMed đơn thuần, hoặc tìm bài ngoài y sinh (kinh tế y tế, khoa học xã hội). Từ khoá: đa nguồn, nhiều cơ sở dữ liệu, tìm rộng, OpenAlex, Europe PMC.
- `@pubmed-search:pubmed-paper-exploration` — [PubMed 6] Lần theo MỘT bài chốt để mở rộng — bài liên quan, bài trích dẫn nó, danh mục tham khảo của nó, cây trích dẫn. Dùng khi đã có một bài quan trọng và muốn tìm hết vùng lân cận (snowballing). Từ khoá: bài liên quan, ai trích dẫn bài này, tài liệu tham khảo, cây trích dẫn, lần theo.
- `@pubmed-search:pubmed-pico-search` — [PubMed 2] Tìm theo câu hỏi lâm sàng PICO — parse_pico tách P/I/C/O rồi dựng truy vấn chạy được. Dùng cho câu hỏi so sánh điều trị (\"A có tốt hơn B không\"). KHÁC agent cau-hoi-nghien-cuu: agent kia dựng câu hỏi cho ĐỀ TÀI (cổng G0), skill này TÌM BÀI theo PICO đã có. Từ khoá: PICO, câu hỏi lâm sàng, so sánh điều trị, hiệu quả điều trị.
- `@pubmed-search:pubmed-quick-search` — [PubMed 1] Tra y văn NHANH một câu hỏi qua unified_search — gộp kết quả nhiều nguồn, trả PMID/DOI. Dùng khi chỉ cần tìm nhanh vài bài, chưa cần chiến lược tìm bài bản. Từ khoá: tra y văn, tìm bài báo, tìm nhanh, search papers, PubMed.
- `@pubmed-search:pubmed-research-chronicle` — [PubMed 9] Dựng BIÊN NIÊN một chủ đề — lĩnh vực tiến triển ra sao theo thời gian, mốc quan trọng, và có gì mới kể từ lần tra trước (lưu lại được, so được giữa các lần). Từ khoá: diễn tiến nghiên cứu, biên niên, mốc quan trọng, có gì mới, theo dõi chủ đề.
- `@pubmed-search:pubmed-systematic-search` — [PubMed 3] Tìm HỆ THỐNG, đủ độ phủ cho tổng quan — generate_search_queries mở rộng MeSH và từ đồng nghĩa. Dùng ở bước tìm y văn của tổng quan hệ thống/phân tích gộp; chiến lược tìm phải ghi lại được để tái lặp (PRISMA). Từ khoá: tìm hệ thống, tổng quan y văn, MeSH, từ đồng nghĩa, chiến lược tìm.
