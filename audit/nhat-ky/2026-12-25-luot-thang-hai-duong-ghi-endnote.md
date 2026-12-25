# 25/12/2026 — Lượt lịch tháng còn hai đường gắn PDF vào EndNote

**Hiện tượng.** Hướng dẫn của `cap-nhat-thang-ebm` ghi «Lượt lịch KHÔNG GHI EndNote», nhưng lệnh
`cap_nhat_thang_thu_muc_endnote.py --quet --toi-da 8 --hoan-thien --ghi` có hai đường gắn PDF mới vào thư viện khi EndNote đang mở:

1. `--hoan-thien`, bước `gom`: gọi thẳng `gom_toan_van_dashboard.py --unpaywall`. Bước khai `ghi_endnote: False` nên không qua rào
   kiểm sức khoẻ và khoá ghi.
2. `--quet`: gọi `ops/orchestrator.py --topic … --online`, bước toàn văn của nó gọi `toan_van_theo_chu_de.py`, công cụ này lại gọi
   bước gom.

**Nguyên nhân gốc.** Cờ `ghi_endnote` là lời KHAI của kế hoạch, không phải phép chặn trong tiến trình con. Bước gom tự gắn PDF ở
cuối lượt; muốn chặn thì cờ `--khong-endnote` (có từ PR 953) phải đi hết chuỗi gọi. Đường 2 dễ sót vì tìm theo tên công cụ gom
trong hướng dẫn lịch thì không thấy: nó cách ba lớp gọi.

**Đã sửa.** `ops/orchestrator.py` nhận `--khong-endnote`, truyền xuống bước toàn văn và bộ năm, ghi vào tham số lượt chạy để
`--resume` không làm rơi cờ. Công cụ tháng luôn truyền cờ ở cả lệnh quét bù và bước gom. Không mất việc: PDF vẫn vào kho, và bước
`gan_kho` (có rào) gắn chúng khi phiên có người chạy `--hoan-thien --ghi-endnote --ghi`.

**Chốt.** `test_moi_lenh_khong_khai_ghi_endnote_deu_chan_gan_pdf` (công cụ tháng) và bốn phép thử `khong_endnote` trong
`test_orchestrator_ops.py` (đi xuống hai bước, giữ nếp cũ khi không có cờ, `--resume`, chế độ lô).

Lệnh của lượt lịch không đổi chữ nào nên không cần mở lại quyền.
