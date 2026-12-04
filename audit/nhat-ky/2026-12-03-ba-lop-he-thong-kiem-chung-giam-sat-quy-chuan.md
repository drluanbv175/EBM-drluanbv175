# 03/12/2026 — Ba lớp hệ thống nghiên cứu: kiểm chứng · giám sát agent · quy chuẩn (R-22…R-24)

**Yêu cầu bác sĩ (nguyên văn):** «Research Operating System đã được xây dựng và hoàn thiện ;Hãy tiếp tục hoàn thiện
cho hệ thống giúp tôi với các vấn đề Validation Framework (kiểm chứng hệ thống), Meta-Governance (giám sát Agent), và
Regulatory Layer (gắn chặt với các chuẩn quốc tế).»

## Đã xây (repo y khoa)

- `tools/kiem_chung_he_thong.py` (R-22, F-18) — mỗi R của hiến chương có test + đột biến bắt được; lượt `chay --ghi`
  trên worktree tạm của HEAD, kết quả gắn dấu vân tay blob HEAD.
- `tools/giam_sat_agent.py` (R-23, F-19) — GS-01…GS-06 trên dấu vết thật của đội agent; chỉ đọc.
- `tools/lop_quy_chuan.py` + `config/lop_quy_chuan.json` (R-24, F-20) — Q1…Q6; Q6 mới: sổ ↔ `STANDARDS_BASIS` của
  cổng khớp HAI CHIỀU.
- Governor ⑬: mỗi lượt gọi `kiem --json` của ba công cụ, gom vào `viec_he_chung`/`khong_do_chung` (một dòng mỗi lớp).
- Sổ đột biến thêm 34 mục (KC-R22-*, KC-R23-*, KC-R24-*, KC-LOP-HE-GOV-*): 34/34 bị bắt, phục hồi xanh.

## Bài học / nguyên nhân gốc

1. **Sổ quy chuẩn trôi lệch cổng (đo trước khi có Q6):** sổ không phủ G0/G10; gắn Helsinki cho G1 và Luật 91/NĐ 356
   cho G5 trong khi các cổng đó không khai; ngược lại G2 không khai CIOMS, G5 không khai 21 CFR Part 11/EU GMP
   Annex 11 dù sổ gắn. Sửa tại nguồn: thêm Q6 (regex `khop_co_so` mỗi chuẩn), chỉnh `ap_dung_cong`, bổ sung
   `STANDARDS_BASIS` của G2 (CIOMS 2016) và G5 (Part 11, Annex 11). Phòng tái diễn: Q6 đỏ khi lệch một trong hai chiều;
   đột biến KC-R24-Q6-* chứng minh test bắt được.
2. **Rà nguồn chính thức bằng trình duyệt (Q5):** `vbpl.vn/TW/Pages/vbpq-van-ban-goc.aspx?ItemID=172919` nay chuyển về
   trang chủ — đường dẫn TT43 trong G2 và sổ đổi sang trang chi tiết mới. Đã đọc văn bản gốc TT 43/2024/TT-BYT,
   NĐ 356/2025/NĐ-CP, Luật 91/2025/QH15 và đối chiếu TỪNG điều khoản mã trích. Phát hiện: TT43 Điều 6 khoản 1 điểm a
   chỉ áp dụng thử nghiệm lâm sàng thuốc/TBYT/kỹ thuật mới, nhưng `tools/ho_so_sau_chap_thuan.py` dùng cho mọi đề tài —
   ghi `luu_y_ap_dung` trong sổ, tách việc sửa riêng. COPE: publicationethics.org có lớp xác minh người thật Cloudflare
   Turnstile — máy không bấm; xác minh hai văn bản G9 qua Crossref (DOI 10.24318/ccvrzbms, 10.24318/cope.2019.1.8) nhưng
   KHÔNG ghi `ngay_ra_soat` vì nội dung trang chưa đọc lại (Q5 còn 1 việc).
3. **Lệnh test nền chạy nhầm cả thư mục:** `sed 's#\([^ ]*\)#tests/\1#g'` trên danh sách tệp ngăn bằng dấu cách khớp
   cả chuỗi RỖNG cuối dòng ⇒ chèn thêm `tests/` trơn ⇒ pytest chạy toàn bộ `tests/` (≈ 47 phút) dưới `timeout 1500` —
   lượt chạy bị cắt, kết quả mất. Cách đúng: một tệp mỗi dòng rồi `sed 's#^#tests/#'`. Đo lại: 38 tệp test G2/G5 —
   421 đạt.
4. **Phép thử hợp đồng thật:** monkeypatch `GS.kiem` bằng lambda gọi lại `GS.kiem` ⇒ đệ quy vào chính lambda (TypeError).
   Giữ tham chiếu hàm gốc trước khi thay.

## Kiểm hồi quy

`tests/test_kiem_chung_he_thong_20261203.py` · `tests/test_giam_sat_agent_20261203.py` ·
`tests/test_lop_quy_chuan_20261203.py` · `tests/test_governor_lop_he_20261203.py` (có hợp đồng thật `main()` ↔ governor).
Cần bác sĩ kiểm chứng.
