# Nguyên tắc chuẩn mực cho kết nối EndNote · Obsidian — dự thảo trình bác sĩ duyệt (02/12/2026)

**Lệnh của bác sĩ (nguyên văn):** «Hãy xây dựng nguyên tắc chuẩn mực cho các kết nối Endnote,Obsidian ,đảm bảo sự tự động tốt nhất và tuân theo các nguyên tắc của hệ thống».

## 1. Kết luận ngắn

- Đã xây **12 nguyên tắc KN-01…KN-12** cho hai kết nối, mỗi nguyên tắc dẫn về luật gốc của hệ (CLAUDE.md §0, NGUYÊN TẮC TỔNG, BH đã có).
- Mỗi ô «nguyên tắc × kết nối» được **chốt test thật gác** hoặc khai thẳng CHƯA ĐẠT/CHƯA ĐO. Đo ngày 02/12/2026: **24 ô = ✅ 21 đạt · 🟠 1 chưa đạt · ⚪ 2 chưa đo hết · 🔴 0 đỏ.**
- Chuẩn «tự động tốt nhất» được định nghĩa bằng năm bậc đo được (KN-05…KN-09): tự chạy · tự canh · độ tươi có hạn · không vượt thẩm quyền · lỗi lộ ra. **Phép đo đầu tiên chỉ ra một chỗ hở thật:** bản sao Obsidian từng cũ khoảng 8 giờ trong một phiên dài vì chỉ có hook đầu phiên và bước ⑩ làm mới.
- Bộ này **chưa khoá**: đang chờ bác sĩ duyệt (mã KNT-07). ⚪/🟠 không phải «đạt».

## 2. Cách bộ nguyên tắc vận hành

- **Chữ nguyên tắc** nằm ở `.claude/rules/chung-cu-chi-tiet.md` §6.6 — phần bác sĩ duyệt và khoá. Chỉ chứa tiêu chuẩn không đổi theo thời gian.
- **Sổ chốt** `sync/nguyen-tac-ket-noi.json`: ô nào do chốt nào gác, số đo và ô chưa đạt. Thêm chốt cho chặt hơn không cần duyệt lại chữ.
- **Công cụ** `python3 tools/nguyen_tac_ket_noi.py` (chỉ đọc): `kiem` · `ma-tran` · `tra KN-07` · `kiem --chay` (chạy THẬT các chốt). Đã nối vào kiểm căn chỉnh của pre-commit/CI: chốt khai không tồn tại, bị skip, chỉ nằm trong bình luận, ô trống, hay khẳng định «chưa đạt» đã cũ ⇒ commit đỏ.
- Ô 🟠 phải chỉ đúng **việc chờ thuộc thẩm quyền bác sĩ** (mã TQ-xx trong danh mục đóng) và có điều kiện tự kiểm: khi việc được làm, ô tự đỏ «khẳng định cũ» tới khi cập nhật.

## 3. Mười hai nguyên tắc (nguyên văn §6.6)

Kết nối ngoài = công cụ của bác sĩ nằm NGOÀI hệ. Sổ gắn chốt: `sync/nguyen-tac-ket-noi.json`; kiểm `python3 tools/nguyen_tac_ket_noi.py` (`ma-tran` = bảng nguyên tắc × kết nối; `--chay` chạy các chốt test). MỖI ô nguyên tắc × kết nối phải có chốt CÓ THẬT (tệp + hàm test tồn tại, không bị `skip`) hoặc khai CHƯA ĐẠT kèm điều kiện tự kiểm và việc chờ thuộc thẩm quyền bác sĩ — không ô trống, không ô xanh giả; ô còn phần chưa đo nói ra (⚪), không tính là đạt.

- **KN-01 — Hướng dữ liệu và thẩm quyền khai rõ.** Obsidian là gương MỘT CHIỀU hệ → vault, không đọc ngược; EndNote là hệ → thư viện, GHI CÓ CỔNG, chỉ ĐỌC ngược để đo trạng thái. Kết nối không bao giờ ghi vào sổ cái/dashboard/`EBM_MASTER`, không tự phán `decision`/`gradeLevel` (hai bản ngược nhau chỉ đặt cạnh); thứ bác sĩ tự viết trong kết nối không phải nguồn chứng cứ của hệ. (CLAUDE.md §0.5 · §6)
- **KN-02 — Chỉ sản phẩm ĐÃ qua cổng; «không biết» nói ra.** Chỉ dashboard qua `verify_dashboard` sang kết nối; FAIL/không đo được ⇒ không xuất nhưng LIỆT KÊ. Nội dung máy chép mang nhãn trạng thái cổng thật (không ghi «đã qua cổng» khi chưa). Rút bài bất đối xứng: dương tính nêu ngay, «đã kiểm» chỉ khi dấu vết CÒN HẠN, còn lại «chưa kiểm»; không đo được ≠ ổn ≠ lỗi. (§0.2 · §6)
- **KN-03 — Không mất dữ liệu của bác sĩ; huỷ do bác sĩ.** Chỉ ghi đè/xoá thứ hệ tự sinh còn nguyên băm; thứ bác sĩ sửa hay gắn (ghi chú trong vault, PDF/nhóm/tag/loại trừ của bác sĩ) không chạm — tệp sửa tay sao lưu rồi mới ghi đè; hệ KHÔNG có công cụ xoá (EndNote: không AppleScript `delete record`, thùng rác do bác sĩ bấm); số liệu giảm đột ngột ⇒ dừng chờ xác nhận; sao lưu `sdb.eni` trước khi ghi. (§0.5 · TQ-10 · TQ-15)
- **KN-04 — Ghi có kiểm soát.** Mọi lệnh ghi: chạy khô mặc định, `--ap-dung` mới ghi; khoá theo PHẠM VI một thao tác (nhả cả khi lỗi); MỘT máy mở thư viện tại một thời điểm; không ghi khi giao dịch treo hay bác sĩ đang dùng; CHỈ ghi khi đã đo được trạng thái đích — không đo được ⇒ không ghi (EndNote không post vào tên nhóm đã có); đếm lại sau ghi. (§0.7 · BH165/169/170/177)
- **KN-05 — Tự chạy: không ai gọi thì không tồn tại.** Mỗi kết nối có ≥1 đường kích hoạt KHÔNG cần người nhớ, nối vào dây chuyền thật (EndNote: bước ⑧ `xuat_goi_cap_nhat.py` + tác vụ tháng; Obsidian: bước ⑩ + mục `tu_sua_chua`) và có chốt chứng minh `main()` thật sự gọi nó. Công cụ chưa nối coi như chưa có. (§6.2–6.4 · «dạy agent cùng lúc»)
- **KN-06 — Tự canh: im lặng hỏng phải có giác quan.** Mỗi kết nối có giác quan hòm việc chỉ-ĐỌC tách ba trạng thái: CHƯA BẬT (im lặng, không phải chết) · CẢM BIẾN CHẾT/không đo được (⚪, không phải «ổn») · ĐO ĐƯỢC (🔴/🟠 · 🛎 việc máy làm được · 👤 việc của bác sĩ). (§0.2 · §9)
- **KN-07 — Độ tươi có hạn đo được, đường làm mới phủ CẢ khoảng giữa các phiên.** Mỗi kết nối khai hạn tươi bằng con số đo được (EndNote: giao dịch ghi treo; Obsidian: tuổi bản sao) và ≥1 đường làm mới KHÔNG gắn với «phiên mới mở» — hook đầu phiên không bắn trong phiên dài, nên chỉ hook thì chưa đủ. Con số, số đo và ô chưa đạt ghi ở sổ chốt, không ghi ở đây. (NGUYÊN TẮC TỔNG · §0.11)
- **KN-08 — Tự động không vượt thẩm quyền.** Lượt KHÔNG người trông (hook, lịch nền) chỉ chạy lệnh đã khai ở `sync/quyen-lich-nen.json`; bước ghi EndNote CHỈ phiên có người (lượt lịch ghi việc 🛎, BH173); không gọi Claude API/dịch vụ trả phí khi bác sĩ chưa duyệt trong chat; không tự bật/cài/đăng ký vault, plugin, máy chủ MCP, tác vụ lịch — đổi cấu hình thuộc TQ-09. (§0.5–0.6)
- **KN-09 — Lỗi phải LỘ RA; kết nối phụ không chặn dây chuyền chứng cứ trừ khi mất dữ liệu.** Obsidian/EndNote nền lỗi ⇒ hiện ở hòm việc hay nhật ký, không nuốt im lặng, không đổi mã thoát bộ năm; nhưng nhập hụt hay ghi dở làm lệch dữ liệu (EndNote: số bản ghi sau nhập ≠ kỳ vọng) ⇒ mã 2/chặn; cấu hình HỎNG báo «hỏng», không báo «chưa cấu hình». (§0.2 · BH165)
- **KN-10 — Chạy trên Mac LẪN Windows hoặc suy giảm có lời.** Đường dẫn dùng `Path`, UTF-8, rào API chỉ-POSIX; phần chỉ-Mac (EndNote ghi = AppleScript) trên Windows ⇒ ⚪ nói rõ «chỉ chạy trên macOS», không lỗi, không gợi cấu hình sai; vault tái sinh trên mỗi máy, ngoài cây OneDrive/iCloud. Chạy thật trên Windows chưa đo ⇒ ô ⚪. (§0.7 · §0.9)
- **KN-11 — Chốt mới qua kiểm đột biến; chạy lại không đổi gì.** Mỗi chốt: đột biến làm đỏ đúng chỗ rồi phục hồi xanh (`python -B` + `PYTHONPYCACHEPREFIX` ngoài OneDrive); lượt đồng bộ chạy lại phải 0 tệp đổi (idempotent); số đo động đo sống, không trích số cũ. (§0.8 · BH186)
- **KN-12 — Đổi nguyên tắc chỉ qua bác sĩ; bàn giao ngay.** Bộ này khoá theo KNT-07: chỉ bác sĩ duyệt nguyên văn hay sửa (TQ-11); đã duyệt mà đổi chữ ⇒ chốt `khoa_nguyen_tac` đỏ tới khi duyệt lại. Mỗi sự cố kết nối mới = MỘT tệp `audit/nhat-ky/`; xong mỗi việc ghi bàn giao memory. (§0.12–0.13)

- **Trần tự động của từng kết nối (nói thật, không phải khiếm khuyết):** EndNote — phần GHI cần macOS + ứng dụng EndNote đang mở + người có mặt ⇒ «tự động tốt nhất» = máy chuẩn bị mọi thứ (gom OA, in PDF, tóm tắt, hàng chờ) + canh + xếp 🛎 cho phiên Claude có người; không tự bật EndNote. Obsidian — tự động HOÀN TOÀN không cần người được ⇒ phải đạt trọn KN-05…KN-07.
- **Việc KHÔNG làm (cả hai):** không plugin ghi ngược; không MCP Obsidian (vault là Markdown thuần, `--kiem` đã là trạng thái); không đặt vault trong OneDrive; không chép toàn văn NXB; không gọi API để «làm đẹp» kết nối.

## 4. Ma trận nguyên tắc × kết nối (đo 02/12/2026)

✅ đạt · 🟠 chưa đạt (chờ thẩm quyền bác sĩ) · ⚪ chưa đo hết · 🔴 đỏ

| Nguyên tắc | EndNote | Obsidian |
|---|---|---|
| KN-01 Hướng dữ liệu và thẩm quyền khai rõ | ✅ | ✅ |
| KN-02 Chỉ sản phẩm ĐÃ qua cổng; «không biết» nói ra | ✅ | ✅ |
| KN-03 Không mất dữ liệu của bác sĩ; huỷ do bác sĩ | ✅ | ✅ |
| KN-04 Ghi có kiểm soát | ✅ | ✅ |
| KN-05 Tự chạy: không ai gọi thì không tồn tại | ✅ | ✅ |
| KN-06 Tự canh: im lặng hỏng phải có giác quan | ✅ | ✅ |
| KN-07 Độ tươi có hạn đo được, đường làm mới phủ CẢ khoảng giữa các phiên | ✅ | 🟠 |
| KN-08 Tự động không vượt thẩm quyền | ✅ | ✅ |
| KN-09 Lỗi phải LỘ RA; kết nối phụ không chặn dây chuyền chứng cứ trừ khi mất dữ liệu | ✅ | ✅ |
| KN-10 Chạy trên Mac LẪN Windows hoặc suy giảm có lời | ⚪ | ⚪ |
| KN-11 Chốt mới qua kiểm đột biến; chạy lại không đổi gì | ✅ | ✅ |
| KN-12 Đổi nguyên tắc chỉ qua bác sĩ; bàn giao ngay | ✅ | ✅ |

Các ô chưa đạt hoặc chưa đo hết:

- 🟠 **KN-07 / obsidian** — Đường làm mới tự động chỉ có hook đầu phiên (tu_sua_chua) và bước ⑩ sau bộ năm; trong một phiên dài không đường nào chạy. Đo 02/12/2026: bản sao cũ ~8 giờ (sổ rút bài đổi 01/12 21:03, làm mới 02/12 05:06) và giác quan hòm việc chỉ báo từ 48 giờ. Việc chờ **TQ-09**: tác vụ lịch nền nhẹ chạy `xuat_obsidian.py --kiem` rồi `--phong-nen` (khoảng 12 giây khi chỉ làm mới, không API), khai ở sync/lich-nen-ky-vong.json + sync/quyen-lich-nen.json — cấu hình hệ thống do bác sĩ duyệt; kèm hạn tươi ≤ 24 giờ [CẦN BÁC SĨ ẤN ĐỊNH].
- ⚪ **KN-10 / endnote** — Chạy thật trên Windows chưa đo — mới có chốt suy giảm giả lập bằng `sys.platform`.
- ⚪ **KN-10 / obsidian** — Chạy thật trên Windows chưa đo.

## 5. Hai quyết định cần bác sĩ (gói duyệt)

### Quyết định 1 — Duyệt và khoá bộ KN-01…KN-12 (KNT-07, thẩm quyền TQ-11)

- **Câu hỏi:** duyệt nguyên văn 12 nguyên tắc ở §6.6 và khoá để từ nay chỉ bác sĩ được đổi?
- **Căn cứ:** lệnh bác sĩ 02/12/2026; lời bác sĩ 01/12 «chỉ tôi mới có quyền thay đổi và chỉnh sửa» (KNT-01); NGUYÊN TẮC TỔNG; mỗi nguyên tắc đã có chốt test chạy xanh (67 chốt pytest khai trong sổ, 72 test đạt) và đột biến đều bị bắt.
- **Lựa chọn:** (A) duyệt nguyên văn và khoá · (B) bác sĩ chỉnh chữ rồi duyệt bản mới · (C) hoãn — bộ vẫn là dự thảo, công cụ vẫn kiểm chốt nhưng chữ chưa khoá · (D) không duyệt.
- **Khuyến nghị:** A. Mỗi nguyên tắc dẫn về luật gốc đã có; không có nguyên tắc nào mới mâu thuẫn luật cũ; con số và số đo được cố ý để ngoài khối khoá nên không làm khoá đỏ giả.
- **Hệ quả:** A — sửa chữ §6.6 sau này làm pre-commit đỏ tới khi bác sĩ duyệt lại. B/C — không rủi ro vận hành, ô 🟠 và ⚪ vẫn hiện.
- **Đảo ngược / chi phí:** thêm bản ghi duyệt mới nối chuỗi băm (không xoá bản cũ); chi phí token ≈ 0.
- **Hạn:** không có hạn cứng.
- **Lệnh ghi (chỉ chạy khi bác sĩ nói duyệt):** `python3 tools/khoa_nguyen_tac.py ghi-duyet --bo KNT-07 --loi "<nguyên văn bác sĩ>" --ap-dung`

### Quyết định 2 — Làm mới bản sao Obsidian ngoài phiên (ô KN-07/Obsidian, thẩm quyền TQ-09)

- **Câu hỏi:** có bổ sung đường làm mới tự động ngoài phiên không, và hạn tươi của bản sao Obsidian là bao nhiêu?
- **Căn cứ (đo 02/12/2026):** bản sao cũ khoảng 8 giờ (sổ rút bài đổi 01/12 21:03, làm mới 02/12 05:06). Hiện chỉ có hook đầu phiên và bước ⑩; giác quan hòm việc chỉ báo từ 48 giờ. Lịch nền đo sống 02/12/2026 (list_scheduled_tasks): 3 tác vụ THÁNG đang bật, không tác vụ nào chạy hằng ngày; tác vụ tuần Governor đã khai ở tệp kỳ vọng nhưng chưa đăng ký ở runtime (việc đang chờ riêng). Làm mới khi chỉ sổ rút bài đổi mất khoảng 12 giây, không gọi API. Ý nghĩa an toàn: trong khoảng cũ, một bài vừa bị rút có thể vẫn hiện trạng thái rút bài cũ (chưa kiểm, hoặc đã kiểm «ổn») thay vì «đã rút».
- **Lựa chọn:** (A) thêm MỘT tác vụ lịch nền nhẹ chạy mỗi 6 giờ (`--kiem` rồi `--phong-nen`), hạn tươi 24 giờ · (B) gộp vào tác vụ tuần Governor khi nó được đăng ký (không thêm tác vụ riêng; hạn tươi nới thành 7 ngày) · (C) không làm, chấp nhận khoảng hở trong phiên dài (ô giữ 🟠) · (D) hoãn.
- **Khuyến nghị:** A, vì chi phí gần bằng 0 và khoảng hở có thật. B là phương án nếu bác sĩ muốn giữ ít tác vụ như đã dặn 13/11, đổi lại chấp nhận hạn tươi dài và phải đợi tác vụ tuần được đăng ký.
- **Hệ quả:** A thêm một tác vụ; bài học BH173 áp dụng — lệnh phải khai ở `sync/quyen-lich-nen.json` kẻo lượt lịch không ai bấm «cho phép» bị cắt mà vẫn báo thành công. C giữ khoảng hở.
- **Đảo ngược / chi phí:** xoá tác vụ là gỡ được; token ≈ 0.
- **Hạn:** không có hạn cứng.
- **Lệnh ghi:** do phiên Claude có người làm sau khi bác sĩ chọn phương án (tạo tác vụ + khai quyền + cập nhật sổ chốt). Không tự làm khi chưa có lời bác sĩ.

## 6. Đã kiểm gì

- 57 test mới của bộ này + 19 test khoá nguyên tắc đạt; kiểm căn chỉnh toàn bộ PASS.
- `kiem --chay` chạy THẬT 67 chốt pytest đã khai: 72 test đạt.
- Đột biến: **9/9** trên tệp thật (đổi tên test được chốt, BH khỏi bảng, §6.6 đổi định dạng, skip, xoá chốt của ô, thêm tác vụ lịch, TQ sai, chốt mồ côi, hàm test chuyển vào chuỗi) và **18/18** vào mã công cụ và điểm nối. Lần đầu lọt 3/18 (một đột biến tương đương, một test không kín, một test nối dây còn thiếu) — đã sửa và chạy lại.
- **Chưa đo:** chạy thật trên Windows; ô KN-10 của cả hai kết nối vì thế là ⚪.

**Cần bác sĩ kiểm chứng.**
