# Manifest

- Tên gói: `nghien-cuu-y-khoa-chuan-quoc-te`
- Phiên bản nội dung: 6.0
- Ngày chỉnh sửa: 2026-12-26
- Ngôn ngữ: Tiếng Việt
- Phạm vi: Nghiên cứu y khoa đa thiết kế, từ G0 đến G10.

## Thay đổi của bản 6.0 (2026-12-26)

1. Trục cổng thống nhất với hệ agent: G0-G10, Đạo đức = G2, SAP = G4, Phân tích = G6. Bảng quy đổi từ bản 5.x: `CHANGELOG_V11.md`.
2. Thêm `references/05_chuan_hien_hanh_tu_sinh.md`, tự sinh từ sổ quy chuẩn của hệ.
3. Bổ sung ICH E6(R3) Annex 2, STROBE-EPIC 2026, TARGET 2025, STARD-AI 2025, TRIPOD-LLM 2025, PRIOR 2022, CHART 2025 và nhóm văn bản dữ liệu của Việt Nam.

## Thay đổi của bản 5.4 (2026-09-06)

1. `templates/01_mau_de_cuong_tong_the.md` nâng **16 → 18 mục cấp 1**: thêm **§3 Tổng quan tài liệu và khung lý thuyết** (hội đồng trong nước và SPIRIT 2025 "Background and rationale" đều đòi; khung lý thuyết/mô hình khái niệm bắt buộc với đề tài HSR/hành vi/định tính) và **§13 Dự kiến kết quả và khung bảng trống** (quy ước đề cương trong nước; không số liệu — luật R6). Mục cũ "Sai lệch và kiểm soát" thành **§14 Sai lệch, hạn chế và kiểm soát** (thêm phạm vi/hạn chế dự kiến). Toàn bộ tham chiếu "xem mục N" trong template đã đánh số lại; khối kiểm soát nhắc Danh mục chữ viết tắt + Mục lục.
2. Canon máy đọc (`tools/skill_standards.py` của repo y khoa) đồng bộ: `DE_CUONG_SECTIONS` 18 mục, `PROTOCOL_CORE_ITEMS` 20 → 23 (P21 tổng quan · P22 khung lý thuyết · P23 dự kiến kết quả — mã P chỉ thêm cuối, không đánh số lại). G10 lắp ráp lấy số mục qua `de_cuong_heading()`, validator R1/R14 đọc số từ canon. Xem `CHANGELOG_V10.md`.
3. Lý do có thật (đo trên đề tài C1a): bản đề cương viết tay đã có đủ Tổng quan/khung lý thuyết/dự kiến kết quả, bản G10 lắp ráp theo khuôn 16 mục thì không — hai bản "sống" song song, đúng thứ khối kiểm soát của chính template này cảnh báo.

## Thay đổi của bản 5.3 (2026-07-06)

1. Làm giàu `templates/01_mau_de_cuong_tong_the.md` — từ bản chỉ có tiêu đề mục (16 mục + khối kiểm soát + Phụ lục, không nội dung hướng dẫn) thành template có hướng dẫn/bẫy thường gặp dưới mỗi mục, rút ra từ một ca thực tế (đề tài khảo sát hài lòng người bệnh) đã xử lý xong ở hệ agent nghiên cứu song song của dự án.
2. 5 bài học phương pháp được lồng vào đúng mục liên quan: (a) mục 9 — bắt buộc xác minh công cụ thu thập/CRF thật trước khi giả định dùng thang chuẩn quốc gia/quốc tế; (b) mục 7 — ưu tiên mục hỏi trực tiếp/độc lập làm kết cục chính khi công cụ có cả mục theo lĩnh vực lẫn mục hỏi chung (tránh thiên lệch phần-toàn thể); (c) mục 10 — codebook đã tự dựng sẵn là nguồn sự thật, đối chiếu trước khi tự suy luận phương pháp khác; (d) mục 10 — trường định danh nội bộ (vd mã hồ sơ bệnh án) dùng đối soát/chống trùng phải tách khỏi bộ dữ liệu bàn giao phân tích; (e) mục 9 — miền/thang con 1-2 mục không báo cáo Cronbach's alpha như một thang đầy đủ.
3. KHÔNG đổi khung G0-G9, KHÔNG đổi số lượng/tên 16 mục cấp 1 hay cấu trúc Phụ lục — chỉ bổ sung nội dung hướng dẫn dưới các tiêu đề đã có.
4. Hai script kiểm định của skill chạy lại: xem `CHANGELOG_V9.md`.

## Thay đổi của bản 5.2 (2026-06-06)

1. Tái kiểm chứng văn bản pháp luật Việt Nam với nguồn sơ cấp (xem `CHANGELOG_V8.md` và `references/00`):
   Thông tư 43/2024/TT-BYT (hiệu lực 01/02/2025, Điều 22) và Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15
   (hiệu lực 01/01/2026). **Không phát hiện thay đổi nội dung** so với bản 5.1 — chỉ gia hạn độ tươi nguồn.
2. Hai script kiểm định (`validate_skill.py`, `run_static_evaluations.py`) chạy lại: ĐẠT.

## Thay đổi trọng yếu của bản 5.0

1. Tối ưu `description` để Claude phát hiện đúng các yêu cầu nghiên cứu thường gặp; tuân thủ giới hạn chính thức tối đa 1024 ký tự.
2. Rút gọn `SKILL.md` thành bộ điều phối theo progressive disclosure; chi tiết chuyên biệt nằm trong references/workflows/modules/templates/quality.
3. Chuẩn hóa cổng chất lượng G0-G9 và điều kiện kết luận “sẵn sàng”.
4. Cập nhật nguồn kiểm chứng chính thức: Claude Skills, Declaration of Helsinki 2024, ICH E6(R3) 2025, ICMJE 01/2026, Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15, Luật Khám bệnh chữa bệnh 15/2023/QH15, Thông tư 43/2024/TT-BYT.
5. Bổ sung workflow bảo trì/kiểm thử sau khi dùng `skill-creator`.
6. Tách bộ kiểm thử thành checklist cấu trúc và ca kiểm thử đầu ra; thêm script đánh giá tĩnh nội dung.

## Giới hạn kiểm định

Các script trong gói xác nhận cấu trúc, liên kết file và sự hiện diện của các yêu cầu an toàn. Chúng không chứng minh Claude sẽ tạo đáp án đúng trong mọi tình huống; cần kiểm thử sau upload bằng ca thực tế và rà soát chuyên gia.
