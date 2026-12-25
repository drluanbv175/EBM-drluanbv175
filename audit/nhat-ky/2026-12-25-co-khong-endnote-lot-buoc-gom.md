# 25/12/2026 — Cờ `--khong-endnote` không chặn bước gom toàn văn gắn PDF vào EndNote

**Hiện tượng.** Lúc 18:26 ngày 25/12/2026, một lượt `xuat_goi_cap_nhat.py … --online --khong-endnote` vẫn gắn ba PDF vào thư viện EndNote
đang mở. Phiên chạy lượt đó được dặn không ghi EndNote. Ba PDF khớp đúng mã bài, không bản ghi nào được thêm, nhưng cả ba thuộc chủ đề
khác: phiên khác vừa in chúng vào kho toàn văn dùng chung.

**Nguyên nhân.** Cờ chỉ bỏ bước ⑧. Bước ⑦ gọi `toan_van_theo_chu_de.py`, công cụ này gọi `gom_toan_van_dashboard.py --unpaywall`, và bước
gom gọi `gan_vao_endnote` với mọi PDF mới xuất hiện trong kho. Không tầng nào nhận cờ. Lượt lịch tuần `goi-duyet-tuan-ebm` dùng đúng lệnh
này với ranh giới «lượt lịch không ghi EndNote» (BH173), nên lời hứa đó cũng không được giữ khi EndNote đang mở.

**Cách vá.** Hai công cụ con nhận `--khong-endnote`; bộ năm truyền cờ xuống ⑦, ⑦ truyền tiếp xuống bước gom. Có cờ thì PDF vẫn vào kho,
và bước gom in rõ những PMID chưa gắn. Không có cờ thì hành vi giữ nguyên.

**Kiểm hồi quy.** `tools/test_khong_endnote_chan_buoc_gom_20261225.py` nối ba tầng bằng đúng đối số tầng trên sinh ra. Năm đột biến (main
không đưa cờ · ⑦ không thêm cờ · tầng giữa làm rơi cờ · bước gom lờ cờ · bước gom luôn bỏ gắn) đều làm phép thử đỏ, phục hồi thì xanh.

**Chưa vá, cần xem riêng.** Hai đường gom khác của lượt không người vẫn không có cờ: lệnh `gom_toan_van_dashboard.py --queue queue/tuan-*
--unpaywall` trong `sync/quyen-lich-nen.json` và bước TV của `ops/orchestrator.py`. Đổi chúng là đổi quyền lượt lịch. Ngoài ra, khi không
có cờ, bước gom vẫn gắn cả PDF do phiên khác vừa đặt vào kho trong lúc nó chạy, vì so kho trước và sau chứ không so với danh sách bài của lượt.
