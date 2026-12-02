# 02/12/2026 — Kết nối ngoài EndNote · Obsidian: luật rải rác, không có chuẩn chung để đo «đã tự động chưa»

**Lệnh bác sĩ (nguyên văn):** «Hãy xây dựng nguyên tắc chuẩn mực cho các kết nối Endnote,Obsidian ,đảm bảo sự tự động tốt nhất và tuân theo các nguyên tắc của hệ thống».

**Nguyên nhân gốc.** Luật của hai kết nối nằm rải trong tầng 2 (§6.2 EndNote, §6.5 Obsidian) và sáu chốt bài học (BH165/167/169/170/177/186): đúng từng chỗ nhưng không có chuẩn chung, nên câu hỏi «kết nối X đã tự động như Y chưa» chỉ trả lời được bằng ấn tượng. Hôm trước (01/12) câu hỏi đó được trả lời «lõi ngang EndNote, giác quan chưa» — đúng, nhưng không phép đo nào bắt được phần còn lại.

**Phép đo làm lộ chỗ hở (02/12/2026, lượt chạy thật có người trông):**
- Bản sao Obsidian đã **cũ ~8 giờ**: sổ rút bài `EBM-Dashboards/.so-xac-minh-nguon.json` đổi 01/12 21:03, vault sinh lần cuối 01/12 20:16, làm mới 02/12 05:06 nhờ bước ⑩ của một lượt bộ năm bác sĩ yêu cầu. Lượt ấy KHÔNG ghi sổ — sổ đổi do tiến trình khác.
- Đường tự làm mới chỉ có hai: 15 hook `SessionStart` (không có `matcher` — bắn lúc mở/nén phiên) và bước ⑩. Trong một phiên dài không đường nào chạy; giác quan hòm việc chỉ báo từ 48 giờ. **Đây là cấu trúc, không phải sự cố ngẫu nhiên.**
- Lý do chính xác vì sao hook không bắn trong khoảng đó: KHÔNG được xác lập bằng phép đo (chỉ suy từ danh sách hook).

**Đã làm.** Bộ 12 nguyên tắc KN-01…KN-12 (§6.6 tầng 2) + sổ gắn chốt `sync/nguyen-tac-ket-noi.json` + công cụ `tools/nguyen_tac_ket_noi.py` (chỉ đọc; `kiem` · `ma-tran` · `tra` · `--chay`) + chốt căn chỉnh `nguyen_tac_ket_noi` (pre-commit/CI) + bộ KNT-07 trong sổ khoá (⚪ chờ bác sĩ duyệt, TQ-11). Chữ nguyên tắc (bác sĩ duyệt/khoá) tách khỏi sổ chốt (thêm chốt cho chặt hơn không cần duyệt lại chữ); số đo, con số hạn và ô chưa đạt nằm ở sổ chốt, KHÔNG nằm trong khối khoá — vì khối khoá chứa số đo sẽ đỏ mỗi lần số đổi.

**Ma trận nguyên tắc × kết nối (đo 02/12/2026): 24 ô = ✅ 21 · 🟠 1 · ⚪ 2 · 🔴 0.**
- 🟠 KN-07/Obsidian — chưa có đường làm mới ngoài phiên. Việc chờ **TQ-09** (tác vụ lịch nền; cấu hình hệ thống, bác sĩ duyệt). Điều kiện thiếu TỰ KIỂM được (`con_thieu`: chưa có chuỗi `xuat_obsidian` trong `sync/scheduled-tasks` + `sync/lich-nen-ky-vong.json`) — khi tác vụ được tạo, ô tự ĐỎ «khẳng định cũ» tới khi chuyển sang ✅ kèm chốt thật.
- ⚪ KN-10 cả hai — chạy thật trên Windows chưa đo (mới có chốt suy giảm giả lập `sys.platform`).
- Trần tự động của EndNote khai thật: phần GHI cần macOS + ứng dụng mở + người có mặt ⇒ không phải khiếm khuyết.

**Kiểm hồi quy.** 57 test mới (`tools/test_nguyen_tac_ket_noi_20261202.py`) + 19 test khoá nguyên tắc đạt; kiểm căn chỉnh toàn bộ PASS (CLAUDE.md 33.550/34.000 ký tự); `--chay` chạy THẬT 67 chốt pytest đã khai: 72 đạt (5,33 giây). Đột biến: **9/9 trên tệp thật** (đổi tên test được chốt, BH khỏi bảng, §6.6 đổi định dạng, skip, xoá chốt của ô, thêm tác vụ lịch Obsidian, TQ sai, chốt mồ côi, hàm test chuyển vào chuỗi) và **18/18 vào mã công cụ + điểm nối căn chỉnh**.
- Lần đầu mã lọt **3/18**: (1) đột biến TƯƠNG ĐƯƠNG — biến `con_dung` thừa (khẳng định cũ đã tự làm ô đỏ qua danh sách lỗi) ⇒ xoá mã thừa; (2) test không kín — biến môi trường `PYTHONPYCACHEPREFIX` kế thừa từ lệnh chạy pytest che mất việc công cụ quên tự đặt ⇒ test nay `delenv`; (3) thiếu test «`run_verification` thật sự gọi chốt» ⇒ thêm.

**Bẫy.** Hook test-tampering báo `@pytest.mark.skip` — báo nhầm: chuỗi nằm trong dữ liệu mẫu của test đột biến, không phải test bị bỏ. Một chốt «không tồn tại ⇒ đỏ» phải khớp DÒNG THI HÀNH (AST), không khớp bình luận hay chuỗi — đã có test cho cả hai.

**Chưa làm (cần bác sĩ):** duyệt khoá KNT-07 (TQ-11) · tác vụ lịch nền Obsidian + hạn tươi (TQ-09, [CẦN BÁC SĨ ẤN ĐỊNH] 24 giờ hay giữ 48) · chạy thật trên Windows.
