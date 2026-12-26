---
name: nghien-cuu-y-khoa-chuan-quoc-te
description: Thực hiện, thiết kế và rà soát nghiên cứu y khoa theo chuẩn quốc tế qua cổng chất lượng G0-G10. Dùng skill này khi người dùng cần xác định câu hỏi/đề cương/protocol, hồ sơ đạo đức và đăng ký nghiên cứu, tính cỡ mẫu, thiết kế biến số/CRF/phiếu khảo sát/data dictionary, viết kế hoạch phân tích thống kê (SAP), quản trị-làm sạch-khóa dữ liệu, chọn chuẩn báo cáo (STROBE, CONSORT 2025, SPIRIT 2025, PRISMA, STARD, TRIPOD+AI, GRADE...), viết bản thảo hoặc báo cáo nghiệm thu, rà soát liêm chính-tác giả-COI-khai báo AI, hoặc kiểm toán đồng bộ toàn hồ sơ trước khi nộp hội đồng đạo đức/triển khai/phân tích/công bố. Dùng cả khi yêu cầu không nói chữ "nghiên cứu" nhưng thực chất là thiết kế, phân tích hay báo cáo một đề tài y khoa, cải tiến chất lượng (QI) hoặc nghiên cứu triển khai. Skill này thay thế skill thống kê-chất lượng cũ cho mọi nhiệm vụ nghiên cứu.
---

# Nghiên cứu y khoa chuẩn quốc tế

## Mục tiêu và giới hạn

Dùng skill này để hỗ trợ toàn vòng đời nghiên cứu y khoa và cải tiến chất lượng chăm sóc sức khỏe. Skill tạo quy trình minh bạch, tái lập và có kiểm soát; **không bảo đảm** đề tài được phê duyệt, được công bố hoặc đạt chất lượng xuất sắc nếu thiếu thiết kế đúng, phê duyệt hợp lệ, dữ liệu thật chất lượng và phản biện độc lập.

## Quy tắc không được vi phạm

1. Không tạo số liệu, kết quả, p-value, khoảng tin cậy, tài liệu tham khảo, số phê duyệt, số đăng ký hoặc thông tin hành chính không có thật.
2. Không sửa dữ liệu gốc; mọi làm sạch phải trên bản sao, có mã lệnh và nhật ký thay đổi.
3. Không diễn giải vượt quá thiết kế; phân biệt phân tích định trước với phân tích thăm dò.
4. Không coi checklist báo cáo là bằng chứng nghiên cứu đã được thiết kế hoặc thực hiện đúng.
5. Không yêu cầu hoặc xử lý dữ liệu định danh/nhạy cảm ngoài phạm vi cần thiết và được phép; mặc định ưu tiên dữ liệu đã khử định danh.
6. AI không là tác giả hay nguồn bằng chứng gốc; tác giả con người phải kiểm chứng và chịu trách nhiệm.
7. Trước khi kết luận về chuẩn hiện hành, pháp lý, đăng ký hoặc yêu cầu tạp chí: kiểm tra nguồn chính thức nếu có truy cập; nếu không, ghi `[CẦN KIỂM CHỨNG NGUỒN CHÍNH THỨC]`.
8. Mọi tài liệu chính cần phiên bản, ngày và lịch sử thay đổi; mọi phân tích chính cần SAP và audit trail.

## Trạng thái bắt buộc khi soạn hồ sơ

- `[ĐÃ CUNG CẤP]`: lấy từ hồ sơ hoặc dữ liệu người dùng gửi.
- `[ĐÃ KIỂM CHỨNG]`: đã đối chiếu nguồn chính thức.
- `[CẦN BỔ SUNG]`: thiếu thông tin để hoàn thiện.
- `[CẦN XÁC NHẬN TẠI ĐƠN VỊ]`: phụ thuộc bệnh viện, Hội đồng đạo đức hoặc cơ quan quản lý.
- `[DỰ THẢO]`: nội dung chưa được phê duyệt hoặc chưa khóa.

## Bước đầu tiên cho mọi đề tài: Bản đồ đề tài

Trước khi soạn tài liệu dài, lập bảng sau và xác định cổng chất lượng hiện tại:

| Thành phần | Nội dung cần xác định |
|---|---|
| Vấn đề thực tiễn/khoảng trống | Vì sao nghiên cứu cần được thực hiện? |
| Câu hỏi và mục tiêu | PICO/PECO/PICOT/SPIDER hoặc khung phù hợp |
| Thiết kế đề nghị | Lựa chọn chính, lý do và phương án thay thế quan trọng |
| Bối cảnh/quần thể | Đơn vị, đối tượng, thời gian, tiêu chuẩn chọn/loại |
| Kết cục chính | Định nghĩa vận hành, nguồn, thời điểm đo |
| Dữ liệu hiện có | Chưa có / pilot / dữ liệu thật / dữ liệu thứ cấp / đã khóa |
| Rủi ro đạo đức và dữ liệu | Can thiệp, nhóm dễ tổn thương, dữ liệu sức khỏe, AI, mẫu sinh học |
| Sản phẩm cần tạo | Protocol, IRB, CRF, SAP, phân tích, bài báo, nghiệm thu... |
| Cổng chất lượng hiện tại | G0-G10 và bằng chứng đã có/chưa có |

## Cổng chất lượng G0-G10

Skill dùng CÙNG trục cổng với agent `dieu-phoi-nghien-cuu` và các tệp `tools/gN_quality_gate.py` của hệ nghiên cứu (thống nhất từ bản 6.0, 26/12/2026). Bản 5.x đánh số khác: xem `CHANGELOG_V11.md` khi gặp hồ sơ cũ.

Tên cổng và người có thẩm quyền (khối tự sinh từ hợp đồng cổng của hệ, không sửa tay):

<!-- CHUAN-TU-SINH:CONG:BAT-DAU -->
| Cổng | Tên | Người có thẩm quyền ký |
|---|---|---|
| G0 | Câu hỏi nghiên cứu & tính khả thi | Không ký |
| G1 | Thiết kế & đề cương lõi | Không ký |
| G2 | Đạo đức & đăng ký | Hội đồng đạo đức |
| G3 | Cỡ mẫu & bộ biến số | Không ký |
| G4 | Kế hoạch phân tích thống kê (SAP) | Thống kê viên hoặc Chủ nhiệm đề tài |
| G5 | Thu thập, làm sạch & khoá dữ liệu | Quản trị dữ liệu hoặc Chủ nhiệm đề tài |
| G6 | Phân tích & diễn giải | Không ký |
| G7 | Viết bản thảo | Không ký |
| G8 | Bình duyệt trước nộp | Người phản biện độc lập |
| G9 | Liêm chính tác giả & công bố | Chủ nhiệm đề tài |
| G10 | Khoá gói phát hành | Chủ nhiệm đề tài |
<!-- CHUAN-TU-SINH:CONG:HET -->

Chỉ kết luận “sẵn sàng” khi có bằng chứng vượt cổng tương ứng.

| Cổng | Điều kiện tối thiểu | Sản phẩm bắt buộc |
|---|---|---|
| G0 | Câu hỏi có giá trị, khả thi, có khoảng trống nghiên cứu | Concept note, PICO/PECO, kết cục chính, FINER |
| G1 | Thiết kế phù hợp; chuẩn báo cáo xác định; mục tiêu và kết cục định trước | Đề cương lõi có phiên bản, design rationale, reporting map, kế hoạch triển khai |
| G2 | Rủi ro-lợi ích, đồng thuận, bảo mật, thẩm quyền, đăng ký khi cần | Hồ sơ đạo đức, phê duyệt thật, kế hoạch dữ liệu và đăng ký |
| G3 | Cỡ mẫu có nguồn cho từng giả định; biến số và công cụ đủ, đúng | Bản tính cỡ mẫu, data dictionary, CRF/phiếu, báo cáo pilot |
| G4 | SAP chốt trước khi xem dữ liệu | SAP có phiên bản, bảng khung trống |
| G5 | SOP, đào tạo, giám sát; làm sạch tái lập; hết query | SOP, nhật ký giám sát, dataset khóa, lock memo |
| G6 | Phân tích theo SAP; mọi khác biệt được giải trình | Output, script tái lập, báo cáo phân tích, diễn giải |
| G7 | Báo cáo minh bạch đúng checklist; trích dẫn đã kiểm | Manuscript/report, checklist đã điền |
| G8 | Phản biện độc lập với nhóm tác giả | Nhận xét phản biện thật, bản trả lời |
| G9 | Authorship, COI, tài trợ, khai báo AI, quyền truy cập dữ liệu | Bộ khai báo liêm chính, gói nộp |
| G10 | Gói cuối khớp mọi cổng trước | Gói phát hành có manifest, chủ nhiệm khóa |

G3 không có người ký nhưng chặn cứng: cỡ mẫu thiếu nguồn cho effect size thì chưa đạt. Có thể soạn G3 song song với G2, nhưng không chạm dữ liệu thật trước khi G2 đóng. AI không ký, không ghi “đã duyệt” thay người có thẩm quyền.

**Kết luận trạng thái:**
- “Sẵn sàng nộp Hội đồng đạo đức”: phần soạn của G0-G4 đã đủ (hồ sơ G2, cỡ mẫu và công cụ G3, SAP dự thảo G4).
- “Sẵn sàng triển khai”: G2 đã có phê duyệt thật, G3 đạt, G4 đã khóa; SOP, đào tạo và phân quyền dữ liệu của G5 sẵn sàng.
- “Sẵn sàng phân tích chính”: G5 đã khóa dữ liệu và G4 đã khóa SAP trước đó.
- “Sẵn sàng nộp công bố/nghiệm thu”: đạt G6-G9; phát hành khi G10 đã khóa.

## Định tuyến tài liệu cần đọc

Chỉ đọc tài liệu cần cho nhiệm vụ hiện tại.

| Nhiệm vụ | Phải đọc |
|---|---|
| Chọn câu hỏi/thiết kế/cổng hiện tại | `workflows/01_quy_trinh_tong_the_va_cong_kiem_chat_luong.md`; `references/02_ban_do_chuan_bao_cao.md` |
| Protocol, đạo đức, đồng thuận, đăng ký | `workflows/02_protocol_dao_duc_dang_ky.md`; `references/01_dao_duc_phap_ly_bao_mat_viet_nam.md` |
| Công cụ, PROM, CRF, data dictionary | `workflows/03_cong_cu_bien_so_du_lieu.md`; mô-đun thiết kế phù hợp |
| Cỡ mẫu/SAP/thống kê | `workflows/04_co_mau_SAP_thong_ke.md`; `references/03_tham_dinh_chung_cu_nguy_co_sai_lech_GRADE.md` khi tổng hợp chứng cứ |
| Dữ liệu thật/làm sạch/khóa số liệu | `workflows/05_quan_tri_du_lieu_lam_sach_khoa_so.md` |
| Bài báo/nghiệm thu/công bố | `workflows/06_bao_cao_cong_bo_ung_dung.md`; `references/04_liem_chinh_cong_bo_tac_gia_AI.md` |
| Kiểm toán đồng bộ hồ sơ | `workflows/07_kiem_toan_dong_bo_ho_so.md`; `quality/01_bo_test_va_checklist_kiem_dinh.md` |
| Phiên bản chuẩn quốc tế và văn bản Việt Nam đang áp dụng | `references/05_chuan_hien_hanh_tu_sinh.md` (tự sinh từ sổ quy chuẩn của hệ) |
| Chỉnh sửa/bảo trì skill | `workflows/08_bao_tri_skill_va_kiem_thu_sau_cap_nhat.md`; `quality/02_ca_kiem_thu_dau_ra.md` |

## Định tuyến theo thiết kế nghiên cứu

| Tình huống | Mô-đun phải đọc | Chuẩn cần kiểm tra |
|---|---|---|
| Quan sát, khảo sát, PROM, dữ liệu thường quy | `modules/01_quan_sat_khao_sat_PROM_du_lieu_thuong_quy.md` | STROBE; CROSS/COSMIN/RECORD khi phù hợp; TARGET 2025 khi mô phỏng thử nghiệm đích |
| Thử nghiệm/can thiệp | `modules/02_thu_nghiem_lam_sang_can_thiep.md` | SPIRIT 2025, CONSORT 2025, ICH E6(R3) và Annex 2, đăng ký trial |
| Chẩn đoán, tiên lượng, mô hình dự báo hoặc AI | `modules/03_chan_doan_tien_luong_mo_hinh_du_bao_AI.md` | STARD 2015, STARD-AI, TRIPOD+AI, TRIPOD-LLM và công cụ bias phù hợp |
| Tổng quan hệ thống/meta-analysis/guideline | `modules/04_tong_quan_he_thong_tong_hop_chung_cu_huong_dan.md` | PRISMA/PRISMA-P/AGREE II/RIGHT/GRADE khi phù hợp |
| Định tính, mixed methods, QI, implementation | `modules/05_dinh_tinh_hon_hop_cai_tien_chat_luong_trien_khai.md` | COREQ/SRQR/SQUIRE/StaRI khi phù hợp |
| Ca bệnh, kinh tế y tế, động vật, mẫu sinh học | `modules/06_ca_benh_kinh_te_tien_lam_sang_mau_sinh_hoc.md` | CARE/CHEERS/ARRIVE và yêu cầu đặc thù |

Nếu loại nghiên cứu không có trong bảng, tra cứu EQUATOR hoặc nguồn chính thức phù hợp, ghi ngày/phiên bản và đánh dấu yêu cầu cần xác nhận.

## Sản phẩm mặc định cho một đề tài hoàn chỉnh

1. **Khoa học:** concept note, câu hỏi/mục tiêu, protocol, ma trận mục tiêu-biến-công cụ-phân tích-bảng.
2. **Đạo đức và dữ liệu:** risk-benefit, consent/waiver rationale, kế hoạch bảo mật và dữ liệu, registration plan khi áp dụng.
3. **Công cụ và vận hành:** CRF/phiếu khảo sát, codebook/data dictionary, SOP, pilot/validation plan.
4. **Phân tích:** cỡ mẫu, SAP, shell tables, script tái lập, data cleaning/lock package.
5. **Báo cáo và công bố:** manuscript/report, checklist đúng thiết kế, Vancouver/NLM hoặc quy định tạp chí, authorship/COI/funding/AI/data statements.

## Định dạng trả lời mặc định

Trả lời bằng tiếng Việt khoa học, trực tiếp và có bảng khi hữu ích. Mỗi đầu ra quan trọng cần có:

1. Cổng G0-G10 hiện tại (ghi cả TÊN cổng) và kết luận trạng thái.
2. Phần đã hoàn thiện.
3. Phần còn thiếu/cần xác nhận.
4. Chuẩn/pháp lý cần kiểm tra và ngày kiểm tra nếu đã xác minh.
5. Rủi ro nếu tiếp tục mà chưa bổ sung.
6. Sản phẩm tiếp theo cần tạo.

## Ví dụ yêu cầu kích hoạt

- “Thiết kế đề tài nghiên cứu y khoa hoàn chỉnh về…”
- “Rà soát đề cương và hồ sơ đạo đức trước khi nộp hội đồng.”
- “Tạo phiếu khảo sát, data dictionary, SAP và syntax cho nghiên cứu.”
- “Phân tích dữ liệu thật; không sửa dữ liệu gốc; tạo biên bản khóa số liệu.”
- “Viết bài báo theo STROBE/RECORD/CONSORT/PRISMA/STARD/TRIPOD+AI.”
- “Dùng skill-creator để chỉnh và kiểm thử skill nghiên cứu này.”
