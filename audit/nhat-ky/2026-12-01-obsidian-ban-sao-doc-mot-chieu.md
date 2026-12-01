# 01/12/2026 — Kết nối Obsidian: bản sao ĐỌC MỘT CHIỀU của kho chứng cứ (không phải «sổ tay hai chiều»)

## Chỉ thị (nguyên văn bác sĩ, 01/12/2026)

- «Tôi đang có Obsidian, việc kết nối vào Obsidian có tốt cho hệ thống nghiên cứu và cập nhật chứng cứ của tôi không»
- «Hãy hoàn thiện vấn đề kết nối Obsidian giúp tôi, giúp hệ thống nghiên cứu y khoa và cập nhật chứng cứ y khoa ngày càng hoàn thiện hơn»
- «Với Obsidian thì cách sử dụng và kết nối như thế nào là tốt nhất hãy cho tôi để xuất thực hiện ,vẽ sơ đồ với chứng cứ cũng rất hay khi cập nhật»
- «Vấn đề Obsidian đã hoàn thiện và đạt sự tự động tương tự như Endnote chưa»

## Quyết định thiết kế (và vì sao)

Trả lời câu hỏi đầu: **tốt, nhưng CHỈ khi là gương MỘT CHIỀU, chỉ đọc**. Hai chiều (Obsidian sửa ngược về dashboard/sổ cái) bị loại vì
ghi chú tự viết không qua cổng liêm chính — đưa vào hệ là mở đường cho chứng cứ không kiểm chứng (CLAUDE.md §0.5, §6).

Giá trị Obsidian thêm mà 249 trang HTML rời không có: **liên kết ngược + đồ thị** giữa các chủ đề qua cùng một nguồn, và (từ lượt thứ hai) **sơ đồ
chứng cứ + chuỗi bản cập nhật**. Đo thật trên kho sống (ảnh chụp 01/12/2026, bằng chính công cụ): 247/249 dashboard được xuất = **117 chủ đề**
(lát cắt = tên dashboard bỏ ngày) + 130 bản cũ nối tiếp; 2550 hồ sơ nguồn; **274 nguồn được bản hiện hành của ≥ 2 chủ đề cùng trích**; **139 nguồn
mang `decision`/`gradeLevel` KHÁC nhau giữa các bản hiện hành** (111 khác `decision`, 73 khác mức chứng cứ, 45 khác cả hai) và thêm 10 nguồn chỉ đổi
qua các bản cập nhật. Hệ chỉ ĐẶT CẠNH — không đoán bên nào đúng.

**ĐÍNH CHÍNH (cùng ngày, lượt hai):** bản đầu báo «1384 nguồn ≥ 2 chủ đề / 149 lệch (118 khác `decision`, 97 khác mức)» — SỐ PHÌNH vì đếm cả các bản cũ
của cùng một chủ đề như thể là chủ đề khác (một nguồn có mặt ở 5 bản nối tiếp của MỘT chủ đề không phải «5 chủ đề»). Phát hiện khi làm sơ đồ so sánh bản
(bài học: **đo đúng chỗ — con số này của TẬP HỢP hay của MỘT phần tử?** §0.2). Đừng trích lại 1384/149.

Công cụ: `tools/xuat_obsidian.py` (+ `tools/test_xuat_obsidian_20261201.py`). Luật chi tiết: tầng 2 `chung-cu-chi-tiet.md` §6.5.

## Các bẫy đã lường trước (mỗi bẫy có test)

| Bẫy | Cách chặn |
|---|---|
| Vault trong OneDrive/iCloud: hàng nghìn tệp nhỏ tái sinh → đồng bộ rồi, hộp «Remove» (đã xảy ra 29/11 với tệp tạo-rồi-xoá) | `vault_hop_le` từ chối OneDrive/CloudStorage/iCloud/Dropbox/Google Drive/`~/Documents`/`~/Desktop`/chồng cây repo. Đo 01/12: `~/Documents` máy này BẬT iCloud ⇒ vault cũ `~/Documents/Obsidian Vault` không dùng. Mặc định `~/Obsidian-EBM`. Khoá lượt nền ở `~/.claude/ebm-khoa/` (không ở `state/` — bài học PR #515) |
| Mất ghi chú bác sĩ | manifest băm từng tệp sinh ra; chỉ ghi đè/xoá tệp có trong manifest còn nguyên băm; tệp sửa tay → `_ban-sua-tay/*.bak` rồi mới ghi đè; tệp lạ trùng tên không đụng; `Ghi chú của tôi/` không bao giờ chạm; van an toàn: chủ đề giảm quá nửa ⇒ không xoá |
| Rút bài «xanh giả» | gộp bất đối xứng: dương tính nêu ngay; «đã kiểm» chỉ khi sổ có dấu vết CÒN HẠN; sổ hỏng/vắng ⇒ TOÀN BỘ «chưa kiểm rút bài» + cảnh báo trang đầu. Đo 01/12: 2 nguồn đã rút được nêu (trong đó `PMID 41110921` thuộc dashboard `TienLuongSuyTim_*` qua cổng nhờ miễn trừ bác sĩ ký — vault nêu «sửa lỗi bị rút») |
| Dashboard hỏng lọt vào vault | chỉ xuất khi `verify_dashboard.py` (ngoại tuyến) mã 0; FAIL/không đo được/giả-mẫu/công cụ ⇒ liệt kê ở «Chỉ mục/Không xuất», không vứt âm thầm; cache cổng theo băm dashboard + băm cổng, hết hạn 7 ngày |
| Hook SessionStart chỉ có 60 giây, lần đầu ~4 phút (chạy cổng ~250 dashboard) | kiểm `--kiem` chỉ so băm (nhanh); sửa = `--phong-nen` tách tiến trình, có khoá, `nice`; lượt nền nhả khoá ở MỌI đường thoát |
| Ghi lại không đổi gì vẫn làm Obsidian đánh chỉ mục lại + ghi đĩa | ghi nguyên tử (tmp + `os.replace`, LF); kết xuất tất định (không dấu thời gian lượt chạy); manifest chỉ ghi khi nội dung đổi (test bắt được lỗi này — manifest từng bị ghi mỗi lượt vì `tao_luc`) |

## Nối dây chuyền (không ai gọi thì không tồn tại)

- Bước ⑩ của `xuat_goi_cap_nhat.py`: phóng `--phong-nen` sau bộ năm (best-effort, KHÔNG đổi mã thoát; `--khong-obsidian` tắt; pytest bỏ qua).
- `tu_sua_chua.VIEC_MAY`: kiểm `--kiem`, sửa `--phong-nen`, `cloud=False` — máy chưa `--khoi-tao` không bao giờ bị nhắc.
- Router `tools/orchestrator/intent.py`: câu có «Obsidian» ⇒ `cong_cu` → công cụ; ca lâm sàng vẫn thắng (over-route sang nơi có sàng cờ đỏ là chiều an toàn).

## Sơ đồ chứng cứ + chuỗi bản nối tiếp (lượt hai, cùng ngày)

| Thành phần | Điểm cốt lõi |
|---|---|
| «Sơ đồ chứng cứ» ở mỗi ghi chú chủ đề | Mermaid (lõi Obsidian): câu hỏi → nhóm quyết định → nguồn; màu = mức chứng cứ, `na` xám (≠ yếu), viền đỏ = đã rút/quan ngại; trần 10 mục/nhóm NHƯNG mục đã rút LUÔN được vẽ (không giấu sau trần) |
| «Thay đổi so với bản trước» ở bản mới | sơ đồ + bảng nguồn thêm/bớt/đổi quyết định hoặc mức chứng cứ; từ ngữ trung tính, không «nâng/hạ» |
| Bản cũ | tag `ebm/ban-cu` + khung «Đã có bản nối tiếp MỚI HƠN»; đồ thị mặc định lọc `-tag:#ebm/ban-cu` |
| «Lệch» | CHỈ giữa các bản HIỆN HÀNH; khác biệt chỉ ở bản cũ ⇒ «Đã đổi qua các bản cập nhật» |
| Chỉ mục `Cập nhật nối tiếp` | điểm bắt đầu SAU mỗi lần cập nhật chứng cứ |
| Canvas khởi đầu | `Ghi chú của tôi/Bản đồ của tôi.canvas` (JSON Canvas, tạo bởi `--khoi-tao`; hệ không bao giờ ghi lại) |

Sơ đồ rộng: đo trên mermaid 12.4.0, sơ đồ chủ đề lớn nhất cao 9352 px khi nút hẹp → thêm chỉ thị `%%{init}%%` (nút rộng hơn) + trần 10 mục/nhóm → 3387 px.

## Kiểm hồi quy

- 84 test (`test_xuat_obsidian_20261201.py`): toàn vẹn nội dung ghi chú (safety, `normativeBasis`, RoB, disclaimer, YAML), không tự phán, rút bài bất đối xứng, cổng + cache, bất biến idempotent, không mất dữ liệu, khoá nền, ba điểm nối; + chuỗi bản (3 bản liền kề, lát cắt khác không dán nhãn), so sánh bản trung tính, nhãn Mermaid an toàn (15 mẫu thù địch), cú pháp từng dòng khối Mermaid, mục đã rút luôn được vẽ, lệch chỉ ở bản hiện hành, canvas không bị ghi đè.
- **Đột biến: bắt 58/58 — 49 ở công cụ (22 lượt đầu + 27 lượt hai), 7 ở hai điểm nối (`tu_sua_chua`, `xuat_goi_cap_nhat`), 2 ở router; phục hồi xanh sau mỗi bộ.** Lượt đầu tìm ra một lỗi THẬT (manifest ghi lại mỗi lượt); lượt hai tìm ra hai lỗi thật trong chính công cụ: chuỗi `%%%` còn sót `%%` (mở bình luận Mermaid) sau khi thay một lần, và sơ đồ cao 9352 px.
- **Mermaid thật:** `mermaid.parse` trên TOÀN BỘ 751 khối sinh từ vault thật — mermaid.js 11.17.2 VÀ 12.4.0 (cdnjs, ghim phiên bản): 751/751 qua; 3/3 khối hỏng đối chứng bị từ chối (phép kiểm không «xanh giả»). Dựng thật (render) ba mẫu tiêu biểu và xem bằng mắt.
- **Vault thật** (`~/Obsidian-EBM`, 2803 ghi chú sinh ra): 0 liên kết gãy · 0 YAML lỗi · 0 câu cấm · 0 thiếu «Cần bác sĩ kiểm chứng» · canvas trỏ tệp có thật; lượt hai đổi 0, không tệp nào đổi mtime.
- Test cũ liên quan hai tệp đã sửa: 465 qua · 2 bỏ qua (không đỏ). `ruff` sạch trên hai tệp của việc này. `verify_claude_code_repo_alignment.py` PASS (CLAUDE.md trong ngân sách).

## Mở vault trong Obsidian (một lần, thao tác trong ứng dụng)

Obsidian → «Mở thư mục làm vault» → chọn `~/Obsidian-EBM`. Công cụ cố ý KHÔNG ghi vào cấu hình ứng dụng Obsidian (ranh giới ⑧: không đổi cài đặt ứng dụng/tài khoản). Hai vault cũ của bác sĩ không bị đụng.

## Lượt ba — đo «ngang EndNote chưa» và đóng phần trong thẩm quyền (01/12/2026)

Đo bằng lệnh (không suy ra): LÕI tự làm mới **ngang** EndNote — bước ⑩ của `xuat_goi_cap_nhat.py` + `tu_sua_chua` (`--kiem` → `--phong-nen`, nền, khoá ngoài OneDrive, mã thoát 0/1/2/3), và Obsidian còn không cần ứng dụng mở.
**Chưa ngang** ở ba mắt xích EndNote có: giác quan hòm việc · chốt bài học · máy chủ MCP/tác vụ lịch nền. Hai mắt xích đầu thuộc thẩm quyền máy ⇒ đã làm:
`tu_de_xuat_viec.giac_quan_obsidian` (chỉ đọc; 👤 vault bị rào · 🛎 bản sao cũ ≥ 48 giờ mà lượt nền không làm mới · 👤 sổ rút bài không đọc được; chưa bật ⇒ im lặng) và **BH186**
(sinh vault thật từ ba dashboard giả rồi soi: bản cũ không thành chủ đề, khác biệt giữa các bản của MỘT chủ đề không là «lệch», chạy lại 0 tệp đổi, đổi khuôn ⇒ cũ, `%%%`, mục đã rút luôn được vẽ, vault OneDrive bị từ chối, `main()` gọi giác quan).
Kiểm: 21 test mới; đột biến **24/24** (15 giác quan + 9 công cụ qua BH186) — lần đầu 22/24, hai đột biến sống (`hang_hien_hanh` trả cả bản cũ; lệch tính cả bản cũ) vì kịch bản BH186 thiếu ca «nguồn chỉ đổi QUA các bản» ⇒ thêm PMID 444 rồi bắt đủ. Giác quan trên vault thật: 0 dòng, 0,4 giây.
**Còn lại — cần bác sĩ duyệt cấu hình:** tác vụ lịch nền riêng cho Obsidian và máy chủ MCP (vault là Markdown thuần nên MCP giá trị thấp; `--kiem` đã đóng vai trạng thái). **Chưa đo được:** một chu kỳ tự động THẬT không người trông (từ lúc dashboard đổi tới khi vault tự mới), bác sĩ đã mở vault trong ứng dụng chưa, chạy thật trên Windows.
