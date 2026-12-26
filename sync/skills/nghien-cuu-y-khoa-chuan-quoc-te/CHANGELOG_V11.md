# Changelog V11 — bản 6.0 (2026-12-26)

Bác sĩ yêu cầu 26/12/2026: sửa skill theo chuẩn hiện hành và hệ cổng G0-G10.

## Quy đổi cổng từ bản 5.x

Chỉ dùng khi đọc hồ sơ soạn theo bản cũ.

| Bản 5.x | Bản 6.0 (trục của hệ agent) |
|---|---|
| Ý tưởng (G0) | G0 Câu hỏi nghiên cứu |
| Thiết kế (G1) | G1 Thiết kế và đề cương lõi |
| Protocol (G2) | G1; phần cỡ mẫu và biến sang G3, phần phân tích sang G4 |
| Đạo đức/pháp lý/dữ liệu (G3) | G2 Đạo đức và đăng ký |
| Công cụ (G4) | G3 Cỡ mẫu, biến số và công cụ |
| Triển khai (G5) | G5, phần thu thập |
| Dữ liệu (G6) | G5, phần làm sạch và khóa |
| Phân tích (G7) | G6 Phân tích và diễn giải |
| Báo cáo (G8) | G7 Viết bản thảo |
| Chưa có | G8 Bình duyệt độc lập |
| Công bố/ứng dụng (G9) | G9 Liêm chính và công bố; G10 Khóa gói phát hành |

## Nguồn đã đối chiếu

- Vai ký cổng: `tools/gate_contract.py` của repo y khoa.
- ICH E6(R3) Step 4 (06/01/2025), đọc PDF trên database.ich.org ngày 26/12/2026.
- CONSORT 2025: PMID 40228477. SPIRIT 2025: PMID 40294953.
- Các chuẩn và văn bản khác: sổ quy chuẩn `config/lop_quy_chuan.json` của repo y khoa.
