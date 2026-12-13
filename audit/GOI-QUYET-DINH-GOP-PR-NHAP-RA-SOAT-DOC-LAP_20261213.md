# GÓI QUYẾT ĐỊNH — Gộp 3 PR nháp vá hở của rà soát độc lập 13/12/2026 · 13/12/2026

> Thẩm quyền: **TQ-12** (gộp PR y khoa cần duyệt). Theo lời bác sĩ «Gửi sang Mac», các bản vá cho danh sách hở của phiên
> đám mây đi dưới dạng PR NHÁP, bác sĩ gộp. Sổ hoàn thiện YC-24 ở trạng thái «chờ bác sĩ» cho tới khi cả ba PR được gộp.
> Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Bác sĩ có cho gộp ba PR nháp dưới đây không? Mỗi PR vá một hở đã đo là đúng trên mã sống.

## 2. Căn cứ (đo 13/12/2026)

| PR (nhánh) | Hở | Đo trước khi vá | Bản vá | Kiểm |
|---|---|---|---|---|
| y khoa `claude/g7-khai-bao-trong-ban-thao-20261213` | G7 trục đạo đức | G7-HUMAN-02 chỉ đọc 5 cờ ở `gate_params.G7`; bản thảo bị xoá cả mục khai báo vẫn PASS | `g7_quality_gate.khai_bao_trong_ban_thao` đòi mục «## KHAI BÁO» có đủ 5 nhãn ICMJE (xung đột lợi ích · tài trợ · công cụ AI · đóng góp tác giả · tính có sẵn dữ liệu) và mỗi nhãn có nội dung thật | 591 test G7 + 546 test phụ thuộc đạt · 10/10 đột biến bị bắt |
| gốc `claude/g7-khai-bao-trong-ban-thao-20261213` | (đi kèm PR trên) | agent `dieu-phoi-g7` chưa biết luật mới | dạy agent: chép đúng lời khai vào mục KHAI BÁO | sức khoẻ agent 64/64 |
| y khoa `claude/g0-ai-agent-goi-ky-20261213` | G0 đầu ra mồ côi | `engine_khoang_trong.py` có ghi độ lệch AI ↔ agent, nhưng không công cụ nào đọc nên PI chốt G0 mà không thấy | gói ký G0 thêm khối «AI đối chiếu với agent». Khối này chỉ để thông tin, không chặn ký. Đo thật: BTM khớp bậc tính mới, AI gợi ý thêm «so sánh»; C1a lệch 1 bậc, AI gợi ý thêm «kết cục»; mỗi đề tài có 1 mục cần PI xem | 6 test + 49 test liên quan · 7/7 đột biến |

Không PR nào đổi `config/nguyen_tac_cong.json`, sổ cái, `gate_params` hay khoá. Bản vá G7 nằm trong tiêu chí có sẵn
G7-HUMAN-02, nên không phải sửa nguyên tắc (NTC-G7-5 đã ghi «đủ khai báo ICMJE»).

## 3. Lựa chọn

| Mã | Lựa chọn |
|---|---|
| **A** | Gộp cả ba khi CI xanh |
| **B** | Gộp một phần (bác sĩ nêu PR nào) |
| **C** | Hoãn: hai hở còn nguyên, YC-24 vẫn «chờ bác sĩ» |
| **D** | Không làm: đóng PR, ghi quyết định «không làm» vào YC-24 |

## 4. Khuyến nghị

**A.** Ba PR chỉ thêm phép đo và thêm thông tin vào gói ký. Không PR nào nới chốt cũ.

## 5. Hệ quả

- **A:** từ nay bản thảo phải có đủ mục KHAI BÁO thì mới qua G7-HUMAN-02. Khi bộ sinh bản thảo chạy lại, nó in nhãn
  đúng như cổng đòi (có test khoá nhãn).
- **A:** gói ký G0 hiện độ lệch AI ↔ agent cho PI đọc.
- **C/D:** báo cáo hoàn thiện phải tiếp tục ghi hai hở này là còn mở.

## 6. Đảo ngược · chi phí

- Đảo ngược: revert từng PR.
- Chi phí: 0 USD.

## 7. Hạn

Trước lần ký G0 (bất kỳ đề tài nào) và trước G7 của BTM/C1a.

## 8. Lệnh ghi

Bác sĩ nói trong chat, ví dụ «TQ-12 gộp A». Máy chạy `gh pr ready <số>` rồi `gh pr merge <số> --squash
--match-head-commit <sha>` cho từng PR khi CI xanh.
