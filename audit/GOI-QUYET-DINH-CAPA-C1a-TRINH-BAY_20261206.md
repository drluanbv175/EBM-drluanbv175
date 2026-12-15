# Gói quyết định — C1a (06/12/2026): hai vi phạm trình bày còn lại trong tài liệu đã ký

> Đề tài `hai-long-benh-nhan-C1a-BVQY175`. Hệ đã đo xong, đã quyết phần của hệ và đã gộp vào CAPA-20261203-01 đang mở.
> Số liệu dưới đây là đầu ra nguyên văn của công cụ, đo ngày 06/12/2026. Hệ chưa ghi gì vào tài liệu đã ký.
> Cần bác sĩ kiểm chứng.

## Bối cảnh chung (đo 06/12/2026)

- `so_khoa.py kiem --study hai-long-benh-nhan-C1a-BVQY175`: G0, G1 và G3 đang **mở có kiểm soát** bởi CAPA-20261203-01, mỗi cổng có bản nháp v2.
  Theo P-13, khi CAPA đóng thì G0, G1 và G3 khoá v2. Gói phát hành G10 (gồm `DE_CUONG_NOP_HOI_DONG_*.docx` và `DE_CUONG_THONG_NHAT_*.docx`,
  hai tệp có băm) vì thế đằng nào cũng phải dựng lại và PI ký lại.
- Cả hai vi phạm dưới đây đều nằm trong tài liệu đã ký hoặc đã băm, nên hệ không sửa tại chỗ.

## V1. Mục lục của hai đề cương nộp hiện ra trống

### 1. Câu hỏi
Mục lục trong `DE_CUONG_NOP_HOI_DONG_*.docx` và `DE_CUONG_THONG_NHAT_*.docx` của C1a sẽ trống khi Word cập nhật trường. Sửa theo đường nào?

### 2. Căn cứ (đọc `word/document.xml` và `word/settings.xml`)
| Tệp | Trường TOC | `updateFields` | Đoạn có style Heading | `outlineLvl` trong đoạn |
|---|---|---|---|---|
| DE_CUONG_NOP_HOI_DONG | có (`TOC \o "1-3"`) | có | 0 | 0 |
| DE_CUONG_THONG_NHAT | có | có | 0 | 0 |

**Nguyên nhân gốc:** bộ dựng Word cũ không gắn cấp đề mục cho H1–H3. Vì vậy khi Word cập nhật trường (tự cập nhật khi mở, hoặc bấm F9),
mục lục không có đề mục nào để liệt kê. Nguồn đã được vá: `xuat_docx_chuan.xuat_word` đặt `outlineLvl` cho H1–H3 (PR y khoa #543,
đang chờ CI, đã bật tự gộp; đã dựng thử từ `.md` thật và mục lục có đủ đề mục).

### 3. Lựa chọn
| Mã | Lựa chọn |
|---|---|
| **A** | Gộp vào CAPA-20261203-01: khi CAPA đóng, dựng lại gói G10 bằng bộ sinh đã vá, rồi PI ký lại G10 một lần cho mọi thay đổi |
| **B** | Mở riêng phiên bản G10 v(N+1) ngay để chỉ sửa mục lục, rồi ký lại; sau khi CAPA đóng sẽ phải ký lại thêm một lần nữa |
| **C** | Hoãn, giữ nguyên tệp đã băm (người đọc tự dựng mục lục bằng tay) |
| **D** | Không sửa |

### 4. Khuyến nghị của hệ
**A.** Hệ không dựng lại `DE_CUONG_NOP`/`DE_CUONG_THONG_NHAT` lúc này (luật đứng). Gộp vào CAPA thì PI chỉ phải ký một lần.

### 5. Hệ quả · đảo ngược · chi phí · hạn
- A: tệp nộp hiện hành vẫn có mục lục trống cho tới khi CAPA đóng.
- Đảo ngược: bản lưu băm `qms/luu_tru/` giữ v(N) bất biến.
- Chi phí: 0 token (Python tất định).
- Hạn: theo hạn đóng CAPA-20261203-01.

### 6. Lệnh (máy chạy khi CAPA đóng, sau khi #543 đã gộp; chạy `du-bao` trước, lệch thì dừng)
```
python3 medical-ebm-automation/tools/so_khoa.py du-bao --repo <worktree> --so-voi origin/feat/r1-1-2-design-gap-remediation
~/.ebm-venv/bin/python medical-ebm-automation/tools/run_g10_assemble.py --study hai-long-benh-nhan-C1a-BVQY175   # dựng lại gói phát hành → gói ký G10 cho PI
```

## V2. Hiệu ứng thiết kế «1.38784» có 5 chữ số lẻ

### 1. Câu hỏi
Bộ đo trình bày cho phép tối đa 4 chữ số lẻ (Q3). DE = 1.38784 xuất hiện ở hai nơi: `G3_A4_SAMPLE_SIZE` (bản nháp v2, đang mở theo CAPA) và
`G4_A5_SAP_FINAL` (SAP **đã ký**). Bên nào thắng: luật Q3, hay luật «văn bản ký ghi đúng tham số đã dùng để tính N» (`run_g4_auto._so`, bộ chấm G4 đối chiếu)?

### 2. Căn cứ
- `G3_checkpoint.json` lưu `design_effect: 1.38784`. Công thức Rutterford, Copas & Eldridge 2015, phương trình (17), PMID 26174515:
  DE = 1 + ((CV² + 1)·m̄ − 1)·ICC, với CV 0,14, m̄ 20 và ICC 0,02, cho ra **đúng** 1,38784.
  Đây là kết quả số học chính xác, không làm tròn, không phải một ước lượng mang độ chính xác giả.
- Phản biện ngày 29/10 (`PHAN_BIEN_DE_CUONG_NOP_20261029`) đã soát tay CV, DE và N: khớp giữa bản nộp, SAP §1/§3/§12, `G3_checkpoint.json` và `study_meta`.
- Làm tròn DE thành 1,3878 không đổi N: 385 × 1,3878 = 534,3, làm tròn lên vẫn là 535. Tuy vậy, chuỗi số trong SAP đã ký sẽ lệch khỏi checkpoint G3 mà bộ chấm G4 đối chiếu.

### 3. Lựa chọn
| Mã | Lựa chọn |
|---|---|
| **A** | Giữ 1,38784. Tinh chỉnh luật Q3 của bộ đo: miễn cho **giá trị tính đúng, kèm công thức và đầu vào ngay trong cùng câu** (một loại miễn trừ theo luật, có chốt và đột biến; không phải miễn trừ tay) |
| **B** | Trong CAPA, đổi văn bản G3 v2 thành «1,3878», giữ 1.38784 trong checkpoint; sau đó mở G4 v2 để đổi theo và ký lại SAP |
| **C** | Hoãn, ghi nhận vi phạm trong sổ CAPA |
| **D** | Không làm gì |

### 4. Khuyến nghị của hệ
**A.** Q3 nhắm tới độ chính xác giả của ước lượng. 1,38784 là giá trị chính xác của một phép tính có đầu vào ghi ngay bên cạnh, nên giữ nguyên
là đúng cho khả năng tái lập. A không đụng tài liệu đã ký và không cần ký lại. B buộc ký lại SAP chỉ vì cách trình bày, trong khi N không đổi.

### 5. Hệ quả · đảo ngược · chi phí · hạn
- A: một PR hệ thống (bộ đo, test, đột biến, dạy agent cùng lúc). Đảo ngược bằng revert. Chi phí 0 token. Không có hạn cứng.
- B: thêm một lần ký G4. SAP v1 vẫn giữ nguyên trong bản lưu băm.

### 6. Lệnh (máy làm sau khi bác sĩ chọn)
- A: hệ mở PR sửa bộ đo trình bày, kèm chốt và đột biến; sau đó kiểm lại Word của C1a phải còn 0 vi phạm.
- B: `~/.ebm-venv/bin/python medical-ebm-automation/tools/so_khoa.py mo --study hai-long-benh-nhan-C1a-BVQY175 --cong G4 --capa CAPA-20261203-01 --ly-do "<…>" --vai bac_si --ma <…> --nguyen-nhan quyet_dinh_bac_si --loi-bac-si "<nguyên văn>"` → sửa tại nguồn → `approve_gate.py` (gói ký cho bác sĩ).

---
Ghi quyết định: bác sĩ trả lời theo dạng «V1: A · V2: A». Hệ chép **nguyên văn** câu trả lời vào sổ CAPA-20261203-01, rồi chạy phần lệnh tương ứng.
Cần bác sĩ kiểm chứng.
