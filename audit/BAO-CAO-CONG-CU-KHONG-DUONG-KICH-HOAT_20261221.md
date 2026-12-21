# Báo cáo ngân sách độ phức tạp — công cụ `tools/*.py` không có đường kích hoạt (21/12/2026)

> Đề xuất D2 trong đợt nâng cấp 21/12 (bác sĩ duyệt «Làm lần lượt tất cả theo thứ tự ưu tiên»).
> Báo cáo CHỈ ĐỀ XUẤT: không xoá, không dời, không tắt công cụ nào. Cần bác sĩ kiểm chứng.

## Cách đo
- Tập hợp: 239 công cụ `tools/*.py` không phải test (đo ở cây chính `master` 01ebba41).
- «Có đường kích hoạt» = tên công cụ xuất hiện (khớp nguyên từ) trong ít nhất một tệp KHÔNG phải test, KHÔNG thuộc
  `audit/`, của hai repo (`git ls-files`: `.py .sh .md .json .yml .command …`), hoặc trong `settings.json` của
  hai thư mục cấu hình Claude, bản chạy `~/.claude/scheduled-tasks/*/SKILL.md`, tệp `.command` gốc (ngoài git) và
  `~/Library/LaunchAgents/`.
- Test không tính là đường kích hoạt: test chứng minh công cụ ĐÚNG, không chứng minh có ai CHẠY nó trên dữ liệu thật.
- Lịch sử phiên chỉ dùng để tham khảo: 4–21 phiên có nhắc đường dẫn mỗi công cụ, nhưng phần lớn là các lượt liệt kê
  hoặc kiểm toán thư mục `tools/`, không phân biệt được với lượt chạy thật ⇒ không dùng làm bằng chứng «có người dùng».

## Kết quả
- 2/12 ứng viên ban đầu CÓ đường kích hoạt ngoài git: `ecosystem_status` (nút `Cập nhật trạng thái.command`),
  `nhip_tu_keo_nen` (launchd `vn.drluan.ebm-tu-keo-nen`).
- **10 công cụ không có đường kích hoạt nào:**

| Công cụ | Sửa lần cuối | Test | Vai trò (theo docstring) | Đề xuất |
|---|---|---|---|---|
| `endnote_trung_lap` | 16/12 | 2 | Báo trùng nhóm/PDF trong EndNote (I6), chỉ đọc | **Nối dây**: giác quan chỉ-đọc của kết nối EndNote mà hòm việc không gọi — trái KN-05/KN-06 («không ai gọi thì không tồn tại») |
| `doi_chieu_tom_tat_vault` | 13/12 | 1 | Đối chiếu kho tóm tắt tiếng Việt ↔ hồ sơ vault (I8), chỉ đọc | **Nối dây** vào giác quan Obsidian của hòm việc (cùng lý KN-05/KN-06) |
| `verify_dashboard_xss_hardening` | 26/09 | 1 | Kiểm hồi quy lớp chống XSS của bộ sinh HTML | **Nối dây** vào `kiem-tra-hoan-thien-he-thong-thang` hoặc pre-commit; test hiện chỉ kiểm logic của chốt, không chạy chốt trên bộ sinh thật |
| `do_dai_hoan_thien` | 21/11 | 5 | Thu số đo cho trang «Đài hoàn thiện EBM» | Giữ nếu trang còn dùng; ghi lệnh vào chỗ trang hướng dẫn làm mới, nếu không thì lưu trữ |
| `build_antifacts_qv` | 15/08 | 0 | Bản Quick View Antifacts nhúng Live Artifact | Antifacts chỉ chạy khi bác sĩ yêu cầu ⇒ khai vào skill `antifacts`, hoặc lưu trữ |
| `batch_evidence_quality_check` | 25/07 | 1 | Duyệt thẻ chứng cứ, phân lớp Q1–Q7 | Lưu trữ — `tham-dinh-dau-ra` đã giữ lớp Q1–Q7 |
| `validate_traceability` | 10/07 | 0 | Kiểm truy vết A01→A15 | Lưu trữ — chỉ kiểm bộ artifact giả lập `synthetic_end_to_end`; đề tài thật đã có `nhat_quan_xuyen_cong.py` |
| `verify_evidence_pack` | 15/08 | 0 | MRAQ-100 Evidence Pack Verifier V3.2 | Lưu trữ — thế hệ cũ; «MRAQ» nay chỉ còn là tên biến môi trường CI, không dây chuyền nào gọi bộ kiểm này |
| `cach_ly_upw_khong_giay_phep` | 20/11 | 1 | Cách ly MỘT LẦN tệp Unpaywall cũ thiếu giấy phép | Lưu trữ — việc một lần đã làm |
| `sua_abstract_bi_cat_endnote` | 15/10 | 2 | Sửa MỘT LẦN abstract bị cắt trong EndNote | Lưu trữ — việc một lần đã làm |

- Thêm 3 công cụ chỉ được nhắc trong tài liệu `.md` (không tệp thi hành nào gọi): `check_plugin_health`
  (`sync/*LAM-TIEP.md`), `do_nguon_rut_bai` (`ops/runbook.md`), `system_completion_loop` (`AGENTS.md`). Đây là
  công cụ chạy tay theo sổ tay, không phải mồ côi.

## Vì sao chưa thi công
- Chế độ vận hành 17/12/2026 của bác sĩ: hệ chứng cứ chỉ còn tác vụ tháng, phiên mới không tự mở việc xây thêm.
  Nối ba giác quan (dòng 1–3 bảng trên) là việc xây thêm nhỏ, có ích theo KN-05/KN-06 ⇒ trình bác sĩ, chưa tự làm.
- «Lưu trữ» nghĩa là dời sang `tools/_luu_tru/` qua PR kèm test của nó, KHÔNG xoá. Không công cụ nào trong bảng bị
  một chốt hồi quy (`chot_hoi_quy_bai_hoc.py`) gọi tới; trước khi dời phải chạy lại trọn bộ chốt và pytest.

## Đo lại
Kịch bản đo tĩnh đã dùng cho báo cáo này là kịch bản một lần (không đưa vào repo). Đo dài hạn theo tên đã có
`python3 tools/do_su_dung_cong_cu.py --tong-hop`, chạy trong tác vụ `kiem-tra-hoan-thien-he-thong-thang`; công cụ
đó đếm tool/skill/agent/MCP, không đếm script trong `tools/`.
