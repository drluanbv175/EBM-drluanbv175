---
paths:
  - "medical-ebm-automation/exports/**"
  - "medical-ebm-automation/tools/g*_quality_gate.py"
  - "medical-ebm-automation/tools/gate_contract.py"
  - "medical-ebm-automation/tools/approve_gate.py"
  - "medical-ebm-automation/tools/run_g*.py"
  - "medical-ebm-automation/tools/hoi_dong_cong.py"
  - "medical-ebm-automation/tools/study_readiness.py"
  - "medical-ebm-automation/tools/nhat_quan_xuyen_cong.py"
  - "medical-ebm-automation/tools/tieu_chuan_hoan_thien.py"
  - "tools/nap_endnote_de_tai.py"
  - ".claude/agents/dieu-phoi-g*.md"
  - ".claude/agents/dieu-phoi-nghien-cuu.md"
  - ".claude/workflows/hoi-dong-cong.js"
---
# Tầng 2 — Hệ nghiên cứu G0–G10 chi tiết (CLAUDE.md §1 trích + §8)

> Dời NGUYÊN VĂN khỏi CLAUDE.md ngày 29/11/2026 (bác sĩ: «Làm tất cả vấn đề đảm bảo sử dụng token hiệu quả, đảm bảo hệ thống hoạt động tốt nhất và không bị quên giữa các phiên»). Luật ở đây có hiệu lực NGANG CLAUDE.md; CLAUDE.md chỉ giữ bất biến + con trỏ. Sửa luật chi tiết: sửa tại đây. Số mục (§) giữ nguyên để các tham chiếu «CLAUDE.md §x» cũ vẫn tra được.

## 1 (trích) — Hội đồng cổng · trách nhiệm cổng · tiêu chuẩn hoàn thiện
- **HỘI ĐỒNG CỔNG G0–G10** (`_HOI-DONG-CONG.md`): mỗi cổng một điều phối cổng `dieu-phoi-gN` dưới `dieu-phoi-nghien-cuu`; đầu ra mỗi nhiệm vụ được đánh giá chéo (người chấm chuyên môn + `giam-khao-cong`, rubric RQ1–RQ8) và điểm quyết định được tranh biện (`phan-bien-tranh-bien` ↔ điều phối cổng, `trong-tai-tranh-bien` phán, ≤2 vòng) trước kết luận. Danh mục + biên bản máy-kiểm-được: `medical-ebm-automation/tools/hoi_dong_cong.py`; workflow `.claude/workflows/hoi-dong-cong.js`. TƯ VẤN — không mở/chặn cổng; triệu tập phải hỏi bác sĩ. **Họp tiết kiệm** (§5): ước tính trước bằng `hoi_dong_cong.py uoc-tinh --study <mã> --gate GN|ALL` (0 agent), họp với `args.ho_so` = `ho-so --json` — chỉ chấm/tranh biện phần chưa có biên bản còn hiệu lực, gom giám khảo ≤4 đầu ra. **Lịch họp hằng ngày ĐÃ HUỶ** — `lich-hop`, `bai-hoc`, `bai_hoc_he_thong` chỉ dùng TAY khi bác sĩ gọi.
- **TRÁCH NHIỆM CỔNG:** điều phối cổng chịu trách nhiệm kết quả mọi nhiệm vụ của cổng mình; mọi tiêu chí bộ chấm gán đúng một bên (`hoi_dong_cong.PHAN_CONG`: agent · người · cổng tiền đề). «Phần agent hoàn chỉnh» CHỈ khi `python3 medical-ebm-automation/tools/hoi_dong_cong.py trach-nhiem --study <mã> --gate GN [--ghi]` mã 0 (toàn đề tài: `--gate ALL`); mã 1 ⇒ trả về đúng điều phối cổng. Chỉ đọc, không tốn agent; không đổi ranh giới ký/cờ.
- **TIÊU CHUẨN HOÀN THIỆN:** `python3 medical-ebm-automation/tools/tieu_chuan_hoan_thien.py [--agent <tên>]` đo MỌI agent (A1–A7, A7 = nhiệm vụ + tiêu chí kết quả + người kiểm) + điều phối (D1–D3, L1, N1–N2); mã 0 = tất cả ĐẠT, test chốt không lùi. Hoàn thiện agent = làm theo danh sách công cụ in ra, KHÔNG rà mở lại từ đầu (tốn token).

## 8. Hệ nghiên cứu G0–G10 (`medical-ebm-automation/`)
- Mỗi đề tài có thư mục riêng `exports/<study>/` dùng xuyên suốt. Cổng cứng và vai: nguồn sự thật DUY NHẤT `tools/gate_contract.py::_GATE_REQUIRED_STAKEHOLDERS` (doctrine đếm khớp: `tools/verify_hard_gate_count_consistency.py`). Bác sĩ điền xác nhận ở `exports/<study>/study_meta.json → gate_params.Gx`, KHÔNG ở tệp `.md` (bị ghi đè khi chạy lại).
- **Cả 11 cổng có `tools/gN_quality_gate.py`;** `approve_gate.py` chấm quality gate của cổng TRƯỚC khi ghi ledger. Tên artifact là HỢP ĐỒNG — không đổi (vd `G8_A9_PRESUBMISSION_<study>.md` bị băm trong chữ ký; tên «A9» lệch crosswalk là lệch ĐÃ BIẾT).
- G0 (`BLOCKED` · `DRAFT_READY_NEEDS_HUMAN_REVIEW` · `PASS_G0_CONFIRMED`): tra ClinicalTrials.gov tự động; R5 (chặn chỉ thị lâm sàng lồng trong câu hỏi) đã hẹp phạm vi — câu mệnh lệnh diễn đạt lại có thể lọt (đánh đổi có chủ ý).
- G2: G5–G10 chỉ nhận G2 có attestation trong gói ĐÃ KÝ; xét theo checkpoint chỉ còn cho phê duyệt ký trước 28/07/2026 (`gate_contract.G2_MOC_HOP_DONG_PHIEN_BAN`, mốc lấy từ sổ cái đã ký).
- G3: KHÔNG phải cổng ký nhưng CHẶN CỨNG (quality BLOCKED hoặc lớp chấm crash ⇒ mã thoát 3). Thiết kế mô tả tính theo độ chính xác: `--prevalence` + `--precision` (không nhét p vào `--effect-size`). Effect size phải có nguồn (PMID/DOI/MCID) — không bịa.
- G4: SAP được KÝ và KHOÁ; `G4-AUTO-03` đọc §12 so với `G3_checkpoint.json` SỐNG; SAP ghi N HIỆU LỰC (`confirmed_n`) cho mọi thiết kế; SAP vắng sạch mục bắt buộc bị chặn. RCT có thêm §13–§15 (giữa kỳ & quy tắc dừng · DMC · tổn hại/ngừng/tuân thủ) nối SAU §12 — không đánh số lại §1–§12.
- G5: `G5-AUTO-03` đòi nội dung thật dưới từng nhãn DMP (không chỉ có nhãn).
- G8: nhãn đạt là `PASS_G8_REVIEW_RECORDED` (KHÔNG mang chữ «ĐỘC LẬP» vì HMAC đối xứng); đòi `G8_PEER_REVIEW_REPORT_<study>.md` do người phản biện THẬT viết (máy không sinh); kiểm ICMJE 1/2026 Mục V.A/V.B, III.L, IV.B; đối chiếu `reviewer_ref` giữa các cổng.
- G9: `READY_FOR_G9_PI_APPROVAL` đòi đủ nhóm tiêu chí người thật (ICMJE 4 tiêu chí, CRediT, COI, khai AI, Data Availability, xác nhận thể chế…).
- **Điều phối thống nhất:** `tools/nhat_quan_xuyen_cong.py --study <mã>` đối chiếu N · α · power · thiết kế · kết cục chính · quần thể · loại giả thuyết · sai số d ở mọi cổng giữ bản sao — lệch cứng ⇒ G10-AUTO-11 CHẶN, kết cục chính lệch ⇒ PI giải trình (outcome switching). Khoá SAP đòi §1/§2/§4/§5/§9/§10 hết «[CẦN»; thiết kế ghim ngoài 8 mã ⇒ G1-AUTO-02c chặn; mọi công cụ đếm cổng cứng từ `gate_contract` (sáu cổng).
- Biên nhận guardrail lâm sàng (`clinical_checkpoint`) có ba mức: không dẫn (tự khai của mô hình) · dẫn id CÓ THẬT trong `observability/APPRAISALS.jsonl` · dẫn id KHÔNG CÓ ⇒ vi phạm. Cố ý chưa bắt buộc biên nhận.
- **Annex 2 (ICH E6(R3)):** `tools/annex2_quality_gate.py` dùng ở G1/G2; tiêu chí là chuẩn QUY PHẠM — agent KHÔNG tự bịa để «cho có cổng».
- **Chấm sống ở MỌI nơi:** đài kiểm soát, `study_readiness`, `kiem_chi_tiet_he_nghien_cuu` và tín hiệu đời thực `skill_standards` đọc trạng thái cổng bằng `cong_song.trang_thai_song` — không đọc `quality_gate.status` lưu; «không đo được» không bao giờ là «đạt». G10 theo MỤC ĐÍCH phát hành: `ETHICS_SUBMISSION`/`REGISTRY_UPDATE` (gói trình Hội đồng, trước dữ liệu) chỉ đòi G0–G4 (G2/G4 ở mức READY); mục đích khác hoặc chưa chọn đòi đủ G0–G9.
- **Đề cương G10 dựng từ quyết định ĐÃ CHỐT:** StudySpec đọc `gate_params.G0/G1` (khoá cấp cao của `study_meta` chỉ để ghi đè có chủ ý) — không bắt PI khai lại. Sửa luật cổng/StudySpec/bộ lắp G10 ⇒ chạy test đầu–cuối G10 đủ 8 thiết kế (`test_chung_h_dau_cuoi_g10_toi_ready_khoa_va_rang_buoc`): một thiết kế đại diện che khuôn riêng (biên NI, PRISMA-P, QDA).
- Khuôn đề cương 18 mục / 24 thành phần lõi; đánh số qua khoá bền `skill_standards.DE_CUONG_SECTION_KEYS` (`de_cuong_heading()`), không viết cứng số mục. Checklist SPIRIT 2025 và PRISMA-P 2015 nguyên văn tiếng Anh trong `tools/protocol_checklist_items.py` (sinh tự động — không gõ tay, không dịch); G10 không tự tick. RCT có §6.2–§6.5 (TIDieR, ngẫu nhiên hoá/làm mù, lịch trình, PPI).
- Lệnh: `python3 tools/study_readiness.py --study <mã>` (việc CHƯA làm, quyết định treo, chỗ trống; cố ý bi quan, không in «sẵn sàng») · `python3 tools/list_studies.py` · `python3 tools/kiem_chi_tiet_he_nghien_cuu.py --study <mã>` (11 cổng × 5 trục; mã 0/1/2/3) · `python3 tools/verify_exports_integrity.py` (pre-commit; bắt placeholder bị sửa nhầm) · `python3 tools/g<N>_quality_gate.py --study <mã>`.
- Sửa văn bản hàng loạt phải bảo vệ placeholder (dấu `—` vừa là dấu ngắt vừa là ô trống bảng); đối chiếu số lượng với bản git trước khi commit. Fixture không thay được một đề tài thật đi hết dây chuyền. Xuất Word mặc định vào `exports/<đề tài>/` sau mỗi cấu phần nghiên cứu.
- **TLTK đề tài → EndNote:** `python3 tools/nap_endnote_de_tai.py --study <mã> [--gom-toan-van] [--ap-dung]` — mục TLTK của đề cương nộp → nhóm đã ghi nhớ của đề tài (khoá `DE-TAI_<mã>`, chung `--de-tai`; chưa có ⇒ «NC · <mã>»), nhãn «TLTK n», metadata PubMed/Crossref (không định danh: tách từ câu Vancouver khi khuôn phủ trọn câu), KHÔNG tóm tắt; độ phủ toàn văn đo trên thư viện thật, thiếu ⇒ tên tệp cần đặt vào `exports/<mã>/toan_van_tltk/`; lệch tiêu đề/năm chỉ BÁO.
- **Trích dẫn đề tài chỉ giữ bài có toàn văn và phù hợp nhất:** thử hết OA → làn Chrome vẫn thiếu toàn văn, hoặc lệch kết cục đề tài ⇒ chuyển sang `loai_bo` (kèm lý do) của `exports/<mã>/DANH_MUC_TRICH_DAN_<mã>.json` + gỡ khỏi nhóm EndNote đề tài (không thùng rác); nhật ký sàng lọc G0 giữ nguyên. KHÁC kho chứng cứ (§6.2: giữ dạng abstract).
- **Số liệu có nguồn thật; trình bày đúng chuẩn:** số ở đặt vấn đề/tổng quan/bàn luận không có nguồn trong danh mục ⇒ LOẠI (K10); số, ngày, ngoặc kép, chữ viết tắt kiểu Việt Nam, mỗi mức một dòng (K11, K9) — `kiem_de_cuong_nop_hoi_dong.py`, `kiem_ban_thao_tap_chi.py`; đề cương: mỗi tài liệu một câu, TLTK Vancouver từ A12 (K12, K13), số↔toàn văn `kiem_so_lieu_toan_van.py`; lỗi lặp sửa ở bộ sinh.
- Đề tài thật: `hai-long-benh-nhan-C1a-BVQY175` · `btm-dtd2-ngoai-tru-BVQY175` — tiến độ: `study_readiness.py`.
