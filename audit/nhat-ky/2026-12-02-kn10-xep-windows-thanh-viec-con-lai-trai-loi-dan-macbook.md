# 02/12/2026 — KN-10: xếp «chưa đo máy Windows thật» vào việc còn lại của bác sĩ, trái dặn dò 17/11 «chỉ dùng Macbook»

**Lời bác sĩ (nguyên văn).** 17/11/2026: «Tôi chỉ dùng Macbook là chính» (memory `user-macbook-la-may-chinh`: việc chỉ-Windows không xếp vào việc còn lại). 02/12/2026, sau báo cáo gộp ba PR có dòng «KN-10: cả hai ô vẫn ⚪ vì chưa đo trên máy Windows thật»: «Tôi không sử dụng Windows cho hệ thống và chỉ dùng Macbook». Tôi trình đề xuất sửa MỘT câu của KN-10; bác sĩ trả lời: «duyệt sửa KN-10».

**Triệu chứng.** Ma trận KN-01…KN-12 còn đúng hai ô ⚪ (KN-10/endnote, KN-10/obsidian), lý do «chưa đo trên MÁY Windows của bác sĩ với kho thật» — điều kiện đóng là một việc không bao giờ làm được vì bác sĩ không có/không dùng máy Windows. Tôi đưa nó vào mục «Còn lại» của báo cáo như thể là việc treo của bác sĩ.

**Nguyên nhân gốc (hai lớp).**
1. Khi soạn §6.6 tôi viết câu KN-10 «Chạy thật trên Windows chưa đo ⇒ ô ⚪» và khai `chua_do` cho cả hai ô mà KHÔNG đối chiếu memory về máy làm việc của bác sĩ (đã có từ 17/11). Điều kiện đóng của một ô chưa đo phải do người/máy CÓ THẬT làm được; ở đây không ai làm được ⇒ sổ nợ vĩnh viễn (CLAUDE.md §0.11), và việc treo gán cho bác sĩ (§0.10).
2. Vì câu KN-10 nằm trong khối khoá KNT-07, về sau tôi không thể tự đổi ô sang ✅ mà không sửa chữ khối khoá — nên ⚪ dai dẳng như thể «đúng quy trình» dù sai thực tế.

**Đã làm (sửa tại nguồn, đúng thẩm quyền).**
- Không tự đổi: tôi soạn đề xuất nguyên văn, trình bác sĩ, chờ «duyệt sửa KN-10» (khoá KNT-07 chỉ bác sĩ đổi — KN-12).
- `.claude/rules/chung-cu-chi-tiet.md` §6.6 KN-10: thay «Chạy thật trên Windows chưa đo ⇒ ô ⚪.» bằng «Bác sĩ chỉ dùng MacBook (02/12/2026) nên không có máy Windows thật để đo: Windows được canh bằng CI windows-latest chạy thật mọi chốt (dữ liệu giả; chốt bị bỏ qua thì CI đỏ) và chốt suy giảm giả lập; ô đạt khi hai thứ ấy xanh. Khi bác sĩ dùng Windows với kho thật thì ô trở lại ⚪ cho đến khi đo.» Giữ nguyên phần còn lại của câu và §0.7/§0.9.
- Khoá đỏ đúng cơ chế sau khi sửa chữ (`DOI_SAU_DUYET`) rồi 🔒 lại sau `ghi-duyet --bo KNT-07 --loi "duyệt sửa KN-10"` (bản ghi 4, nối chuỗi băm với bản ghi 3, băm bộ mới `b8b774a9…`). Lời duyệt qua được nhờ bản sửa bộ chữ ở #559 (không có bản sửa đó, «duyệt sửa KN-10» cũng bị từ chối oan vì chỉ có «ệ», «ử»).
- `sync/nguyen-tac-ket-noi.json`: hai ô KN-10 bỏ `chua_do`, thêm `ghi_chu` nêu phạm vi đo thật (CI windows-latest chạy thật mọi chốt bằng dữ liệu giả + chốt suy giảm giả lập; không có máy Windows thật). Ma trận: ✅22 · ⚪2 → **✅24 · 🟠0 · ⚪0 · 🔴0**; `kiem --chay`: 74 chốt, 79 đạt, 0 bị bỏ qua.

**Giới hạn nói thật.** ✅ của KN-10 là «đạt theo phạm vi đã duyệt», không phải «đã chạy trên máy Windows có kho thật»: nếu sau này bác sĩ dùng Windows với kho thật (OneDrive, EndNote Windows, đường dẫn) thì rủi ro ấy chưa từng được đo — chính câu KN-10 mới ghi điều này và buộc ô quay lại ⚪ khi đó. CI windows-latest chỉ phủ dữ liệu giả.

**Phòng tái diễn.** (a) Trước khi khai `chua_do`/việc chờ ở bất kỳ ma trận/checklist nào, đối chiếu điều kiện đóng với memory về máy và công cụ bác sĩ thật sự dùng: điều kiện đóng không ai làm được ⇒ không khai là việc chờ, quyết ngay phạm vi đo (đề xuất cho bác sĩ duyệt nếu nằm trong khối khoá). (b) Một ô ⚪ không có việc chờ đóng được là dấu hiệu sổ nợ vĩnh viễn — rà khi thấy ⚪ lặp qua nhiều báo cáo.

**Bẫy.** (a) Sửa chữ khối khoá làm khoá đỏ NGAY trong cùng nhánh: chỉ đẩy lên khi đã `ghi-duyet` xong, nếu không CI đỏ và Auto-fix có thể «sửa» sai chiều. (b) Hook PreToolUse cảnh báo ghi vào `.claude/rules/` — báo đúng, là chỉnh sửa có chủ đích theo lời duyệt; không tắt hook. (c) Sổ `sync/nguyen-tac-ket-noi.json` định dạng tay: `json.dumps` làm đổi cả tệp ⇒ sửa ở mức văn bản đúng hai dòng (phép dựng lại không khớp byte đã chặn việc ghi đè hàng loạt).
