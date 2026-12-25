# 25/12/2026 — Bảng đã qua cổng mà hồ sơ nguồn vẫn ghi «Chưa kiểm rút bài»

**Lời bác sĩ (25/12/2026):** «Giải quyết cho hoàn thiện».

**Chuyện gì xảy ra.** 364 nguồn trong vault Obsidian, 27 nguồn đang «Áp dụng», hiện «Chưa kiểm rút bài» dù các bảng dùng chúng đã qua cổng `--online` cùng ngày.

**Nguyên nhân.** Cổng tra PubMed trực tiếp lúc xuất rồi thôi, không ghi gì vào sổ xác minh. Sổ chỉ được ghi ở lượt quét định kỳ, nên bảng vừa xuất phải chờ tới lượt sau.
Chạy `--kiem-rut-lai` cho 364 nguồn thì cả 364 trả «ok», không bài nào bị rút, nhưng 350 nguồn vẫn bị xếp «chưa kiểm»: một dấu còn hạn cần cả hai vế, xác minh tồn tại và kiểm rút bài,
lệnh đó chỉ ghi vế sau.

**Cách làm nay.** `so_xac_minh_nguon.py --kiem-rut-bang <bảng>` lấy PMID/DOI của bảng, kể cả tài liệu tham khảo và nguồn ảnh, bỏ qua nguồn còn hạn, ghi đủ hai vế cho phần còn lại.
Không kiểm URL (quét cả một bảng bằng `--quet` mất hơn hai phút). Bộ năm `--online` gọi bước này trước cổng ①, nên một bài vừa bị rút kịp vào sổ và bị cổng chặn ngay ở lượt đó.
Bước này không đổi mã thoát; hỏng thì nói «KHÔNG ĐO ĐƯỢC». Luật bất đối xứng giữ nguyên: không tra được thì vẫn là «chưa kiểm».

**Kiểm.** `tools/test_dau_kiem_rut_bai_khi_xuat_20261225.py`, 11 ca; 15 đột biến đều bị bắt, phục hồi thì xanh.
