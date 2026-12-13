---
description: "Đối chiếu bản thảo với TỪNG MỤC chuẩn báo cáo theo thiết kế (STROBE, CONSORT, PRISMA, STARD, TRIPOD+AI…)"
---

Bản thảo cần kiểm: **$ARGUMENTS**

1. Đo bằng máy: `python3 medical-ebm-automation/tools/kiem_chuan_de_cuong_theo_muc.py --study <mã đề tài> --che-do ban_thao --tep <bản thảo .md>` (thêm `--thiet-ke <mã>` khi đề tài chưa khai thiết kế) — đối chiếu từng mục chuẩn báo cáo áp dụng cho thiết kế.
2. Gọi agent `binh-duyet` đọc phần máy chưa đo được; chấm từng mục ĐỦ / THIẾU / MỘT PHẦN. Mục «chưa đo» KHÔNG tính là đạt.
Chạy trước khi nộp; nếu chưa rõ nên theo chuẩn nào thì hỏi loại thiết kế trước. Chủ chuẩn theo CLAUDE.md §1.1 (plugin medsci/ARS/openmed đã gỡ 13/12/2026).
