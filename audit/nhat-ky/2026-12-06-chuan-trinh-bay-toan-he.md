# 06/12/2026 — Trình bày lệch chuẩn giữa các kênh (dashboard · bộ năm · Word · bản đọc · Obsidian · EndNote): vá từng chuỗi, từng kênh nên lỗi tái diễn và «quên» giữa các phiên

**Bối cảnh.** Bác sĩ phản hồi nhiều lần trong ngày 06/12/2026, nguyên văn:

> «Tôi đã trao đổi và xử lí vấn đề trình bày nhưng việc thực hiện và bộ nhớ thực hiện không đúng,với một vấn đề cập nhật như thế
> nào không chấp nhận được.»

> «Không riêng gì Obsidian mà là vấn đề của hệ thống và phải luôn thể hiện sự đồng bộ từ hệ thống,Endnote,Obsidian.....»

> «…hãy kiểm tra toàn bộ vấn đề trình bày của cả hệ thống,đảm bảo đã được xây dựng đúng chuẩn chứ không thể đi tìm và sửa từng
> vấn đề nhỏ nhặt được»

Mã chốt hồi quy: **BH188**.

## Nguyên nhân gốc

1. **Chuẩn nằm trong trí nhớ, không nằm trong mã và cổng.** Mỗi lần bác sĩ sửa trình bày, phiên đó vá ĐÚNG kênh đang mở: một
   template, một bộ sinh Word, một lớp Obsidian. Kênh khác và phiên sau không biết. Memory ghi lời dặn nhưng không có gì CHẶN
   một bộ sinh mới viết chữ theo kiểu cũ.
2. **Mỗi kênh tự viết luật trình bày riêng, hoặc không có luật.** Có các bản: JS trong template, `_is_vn_shout` trong bản đọc HTML,
   không gì trong `make_derivatives.py` và `build_dashboard_docx.py`. Các bản cho kết quả khác nhau trên cùng dữ liệu.
3. **Chữ do mã bộ sinh viết cứng đi vòng qua mọi chuẩn.** Đo 06/12/2026 thấy hơn 1.000 chuỗi trong 17 tệp, ví dụ «Mục CHƯA kiểm rút
   bài», «ĐIỂM NHẤN CHO THỰC HÀNH». Sửa chuẩn của dữ liệu không đụng tới các chuỗi này.
4. **Không có phép đo tuân thủ xuyên kênh.** Các chốt cũ kiểm từng hàm trên mẫu nhỏ. Không chốt nào sinh thử TOÀN KHO rồi hỏi «tệp
   ra có đúng chuẩn không».

## Lỗi lõi lộ ra khi đo toàn kho (đã sửa ở nguồn chuẩn, cả Python lẫn JS)

- Chèn khoảng trắng sau dấu chấm làm hỏng định danh: DOI, URL, «Tri.Fr». Thêm `_la_dinh_danh` / `laDinhDanh`.
- Từ dính chữ số bị gom vào cụm nhấn mạnh, ra «**và hoặc FEV**1». Thêm `sat_so`.
- Chữ một ký tự có dấu bị tách khỏi cụm, ra «Ý **tưởng tự sát**». Thêm `hoa1`.
- Chữ một ký tự đầu câu đứng cạnh viết tắt tự lập cụm: «Ở EF ≥60%» thành «**Ở EF**», lần chạy sau lại thành «**ở EF**» (không
  luỹ đẳng). Phát hiện ở lượt đo cuối trên vault thử, gặp 5 ghi chú PMID. Cách sửa:
  - điều kiện «có từ tiếng Việt» phải do một từ ≥ 2 chữ thoả;
  - dấu `*` không che việc nhận đầu câu.
- Hàm thoát cắt khoảng trắng biên, ra «**Không**coi». `md_nhan_manh` giữ lại khoảng trắng biên.
- Ngày ISO đứng trước «.» hoặc «:» không được đổi sang dd/mm/yyyy. Sửa lookahead `_RE_ISO` / `RE_ISO`.
- Biểu thức «<1,4 mmol/L … >50%» bị nhận nhầm là thẻ HTML. Thẻ HTML nay phải mở bằng chữ cái.
- Tên tệp có «_» và tên bài trong tài liệu tham khảo bị hạ chữ. Bảo vệ token có «_»; giữ nguyên văn mọi dòng trích dẫn
  (`_RE_TRICH_DAN`).
- Mốc giờ có múi giờ («2026-12-04T05:56:42Z», «…07:03:29+07:00») lọt qua bộ đổi. Phép đo ISO độc lập bắt được ở 3 ghi chú vault.
  Lõi nay đổi các mốc này sang giờ Việt Nam, ghi «(giờ Việt Nam)», theo đúng quy ước có sẵn ở `obsidian_viec_cho.py`.
  `ngay_vn` lấy ngày theo giờ Việt Nam.
- Thứ tự ngày–giờ không thống nhất: «HH:MM dd/mm/yyyy» ở trang việc chờ, «dd/mm/yyyy HH:MM» ở lõi. Đưa về một thứ tự chuẩn
  «dd/mm/yyyy HH:MM».
- Biểu tượng trang trí (⚪ 🔴 ⚠️ ①) che việc nhận đầu câu, đầu ô, đầu tiêu đề callout, ra «> [!warning] ⚪ chưa đo được». Lộ ra ở
  pytest rộng sau khi nối cửa ra vào vault. Thêm `_bo_trang_tri_cuoi` / `boTrangTriCuoi`, dùng chung một tập ký tự cho hai bản.

**Bài học về kiểm thử.** Khẳng định PHỦ ĐỊNH trên chữ hoa («"GHI CHÚ TAY" not in t») sẽ xanh RỖNG khi cửa ra đổi chữ. Đã quét mọi
test đọc đầu ra vault, bộ năm, Word và bản đọc; gặp 5 chỗ như vậy và siết lại bằng so không phân biệt hoa thường hoặc dùng đúng
dạng chuẩn. Khẳng định DƯƠNG trên chữ cũ được đổi sang dạng chuẩn sau khi soi từng ca. Frontmatter và nhãn rút bài vẫn nguyên.

## Cách vá — một nguồn chuẩn, một cửa ra ở điểm ghi tệp

**Nguồn chuẩn duy nhất.**
- Python: `sync/skills/cap-nhat-chung-cu-y-khoa/tools/trinh_bay_chuan.py`. Bản `dark-analyst` trùng byte. Nguồn được đăng ký ở test
  bản sao và ở `audit_ebm_system.py`.
- JS: khối `EBM-TRINH-BAY-CHUAN`, đồng bộ vào 4 template bằng `tools/dong_bo_khoi_trinh_bay.py`.

**Cửa ra chung.** Mọi bộ sinh gọi cửa ra NGAY TRƯỚC lệnh ghi tệp:

| Định dạng | Hàm cửa ra | Bộ sinh |
|---|---|---|
| Markdown | `chuan_hoa_md` | `make_derivatives.py`, `xuat_obsidian.py` |
| Word | `chuan_hoa_docx` | `build_dashboard_docx.py` |
| HTML | `chuan_hoa_html` | `build_ban_doc_chung_cu.py` (xoá bản luật riêng `_is_vn_shout`) |

EndNote đã đi qua nguồn chuẩn từ trước, ở phần tóm tắt tiếng Việt (`tom_tat_endnote_vi.py`).

Đặc tính của cửa ra:
- luỹ đẳng;
- tự kiểm bảo toàn chữ;
- không đụng vùng bảo vệ: frontmatter, khối mã, chú thích, liên kết, thẻ, URL, #tag, nhãn [ ], trích « », token có «_», tài liệu
  tham khảo.

**Bộ kiểm tuân thủ toàn hệ: `tools/kiem_chuan_trinh_bay.py`.**
- Markdown: đo bằng điểm bất động của cửa ra.
- Ngày ISO: đo ĐỘC LẬP bằng một mẫu rộng riêng, để bộ kiểm không mù cùng lỗi với bộ đổi.
- Word/HTML: đo từng dòng.

**Phạm vi.** Tài liệu nghiên cứu (đề cương, luận văn, `md_sang_docx_times.py`) KHÔNG nối cửa ra, vì chuẩn trình bày của chúng cho
phép tiêu đề chương viết hoa.

**Luật thường trực.** Ghi ở `.claude/rules/chung-cu-chi-tiet.md` §6.7, con trỏ ở CLAUDE.md §6.1. Hai SKILL.md dạy agent cùng
lúc.

## Kiểm hồi quy

- **`tools/test_trinh_bay_chuan_20261206.py`:**
  - từng lỗi lõi ở mục trên;
  - cửa ra Markdown/Word/HTML: đúng chuẩn, luỹ đẳng, bảo toàn chữ;
  - chốt Node đối chiếu Python↔JS;
  - `test_bo_sinh_ghi_tep_qua_cua_ra_chung`: cửa ra chạy TRƯỚC write/save trong cả 4 bộ sinh;
  - bộ kiểm đo Markdown bằng điểm bất động.
- **BH188** trong `tools/chot_hoi_quy_bai_hoc.py`: kiểm hành vi trên mã sống.
- **Kiểm đột biến:**
  - N1–N21 (cửa ra, lõi, bộ kiểm, nối bộ sinh): bắt đủ 21/21;
  - 4 đột biến của lần vá «Ở EF» (2 ở Python, 2 ở JS): bắt đủ 4/4;
  - 8 đột biến phần múi giờ (Python, JS, thứ tự giờ của vault): bắt đủ 8/8;
  - 4 đột biến phần biểu tượng trang trí: bắt đủ 4/4;
  - 3 đột biến trên các dòng mới của BH188: bắt đủ 3/3;
  - mọi đột biến phục hồi về xanh.
- **Số đo 06/12/2026:**
  - Python↔JS: 0 lệch trên 58.659 chuỗi của toàn bộ dashboard hiện hành, cùng 3.616 thẻ mục;
  - bộ năm sinh thử toàn kho (118 dashboard, 590 tệp): 0 vi phạm;
  - vault thử (ngoài OneDrive): 3.067 ghi chú hệ sinh, 0 vi phạm theo cả điểm bất động lẫn đo ISO độc lập, 0 dòng còn CHỮ HOA nhấn
    mạnh. 2 dòng «chữ đậm dính» còn lại là dấu `*` chú thích liều có sẵn trong dữ liệu nguồn, nằm trong gói duyệt dời ghi chú khỏi
    dữ liệu nguồn, không phải lỗi cửa ra;
  - pytest `tools/`: 7.568 đạt, 47 bỏ qua (thiếu nguyên liệu ngoài git hoặc python-docx), 0 hỏng.
