# Gói quyết định — làn P2a (06/12/2026): nối tiếp sổ cái 4 chủ đề · 3 mục nhãn «Guideline» nghi không đúng bản chất

> Sinh 06/12/2026 sau làn P2a (4 agent, 59 đơn vị thẩm định trong phiên, `kiem` 59/59; 4 bản nối tiếp `_20261206`
> cổng `--online` PASS 4/4, 0 lỗi cứng). Số liệu dưới là đầu ra NGUYÊN VĂN của công cụ, chạy khô, chưa ghi gì.
> Cần bác sĩ kiểm chứng.

## Q1. Nạp bản nối tiếp `_20261206` vào sổ cái (Cổng B)

### 1. Câu hỏi
Có nạp nội dung thẩm định mới của 4 bản `_20261206` vào sổ cái để `tra_diem_kham.py` trả đúng nội dung không?

### 2. Căn cứ (chạy khô `ingest_dashboard.py`, 06/12/2026)

| Chủ đề | +mới | cập nhật | không đổi | Ghi chú của công cụ | Nhóm |
|---|---|---|---|---|---|
| BenhMachMauNao_HopNhat_20261206 | 0 | 3 (ITEM-05, 09, 16) | 25 | chỉ trường `critical_appraisal.effect_estimate` (hiệu số tuyệt đối mới) | **sạch** |
| VKDT_TongHop_20261206 | 0 | 1 (ITEM-17) | 30 | chỉ `critical_appraisal.effect_estimate` | **sạch** |
| SuyTim_TongHop_20261206 (`--thay-ban` bản 20260914) | 3 | 12 | — | ⚠ ITEM-03 `gradeLevel` mod → na (theo dashboard đã qua cổng); ITEM-89 nhiều trường | cần xem |
| ViemGanB_DieuTri_20261206 | 6 | 10 | 13 | ⚠ ITEM-02 `gradeLevel` low → vlow; EVID-2026-0550 trùng khoá + tiêu đề EVID-2026-4040; 3 «cùng DOI/PMID khác nội dung» (không gộp) | cần xem |

Hai chủ đề «cần xem» vốn đã nằm trong nhóm B của gói K07 (`GOI-QUYET-DINH-K07-NOI-TIEP-THE-DIEM-KHAM_20261205.md` §6). Bản `_20261206` thay
bản 20261113/20261107 ⇒ lệnh nhóm B của hai chủ đề này nay trỏ bản `_20261206`.

### 3. Lựa chọn
| Mã | Lựa chọn |
|---|---|
| **A** | Ghi 2 chủ đề SẠCH (HopNhat, VKDT) — không đổi `decision`/`gradeLevel`, không thẻ mới |
| **B** | A + 2 chủ đề cần xem (bác sĩ đọc các dòng ⚠ ở trên) |
| **C** | Hoãn — điểm khám vẫn trả nội dung cũ (thiếu hiệu số tuyệt đối mới) |
| **D** | Không nạp |

### 4. Khuyến nghị của hệ
**A ngay.** Thay đổi chỉ là hiệu số tuyệt đối do Python tính từ toàn văn (POINT NNT 65 · ATACH-2 NNH 105 · CATALYST NNT 112 ·
TRACE RA NNT 124). B sau khi bác sĩ đọc dòng ⚠ (hạ `gradeLevel` theo dashboard đã qua cổng là chiều an toàn, nhưng bác sĩ phải thấy trước).

### 5. Hệ quả · đảo ngược · chi phí · hạn
Đảo ngược: `EBM_MASTER/BACKUPS/` (sao lưu tự động trước mỗi lần ghi). Chi phí 0 token (Python tất định). Không có hạn cứng.

### 6. Lệnh ghi (máy chạy SAU KHI bác sĩ duyệt; chạy khô lại trước mỗi lệnh, lệch ⇒ dừng)
```
cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_BenhMachMauNao_HopNhat_20261206.html --noi-tiep --ap-dung --today 2026-12-06
cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_VKDT_TongHop_20261206.html --noi-tiep --ap-dung --today 2026-12-06
# nhóm B:
cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_SuyTim_TongHop_20261206.html --thay-ban ../EBM-Dashboards/_backup_go_muc_khong_toan_van_20261018b/WebDashboard_EBM_VanDeCuThe_SuyTim_TongHop_20260914.html --ap-dung --today 2026-12-06
cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_ViemGanB_DieuTri_20261206.html --noi-tiep --ap-dung --today 2026-12-06
```

## Q2. Ba mục mang nhãn «Guideline» nhưng văn bản tự nhận không phải hướng dẫn thực hành

### 1. Câu hỏi
Ba mục `apply` dưới đây dùng nhãn `design` «Guideline» để thoả điều kiện «design thật là Guideline» của luật `normativeBasis`. Toàn văn
cho thấy bản chất là văn bản đồng thuận/tiêu chuẩn phân loại. Xử lý thế nào cho trung thực mà không giảm an toàn?

### 2. Căn cứ (toàn văn trong kho, trích ≤ 15 từ)
| Mục | Nhãn hiện tại | `normativeBasis` | Căn cứ |
|---|---|---|---|
| SuyTim_TongHop ITEM-01 — Định nghĩa toàn cầu thứ hai về suy tim (PMID 42366993) | «Guideline — định nghĩa toàn cầu…» | official-classification | «This document is not a clinical practice guideline» (§7); trường `source` ghi «Expert Consensus Document» |
| VKDT_TongHop ITEM-01 — Tiêu chuẩn phân loại ACR/EULAR 2010 (PMID 20872595) | «Guideline — tiêu chuẩn phân loại…» | official-classification | «deliberately labeled these criteria as "classification criteria"» (§152) |
| ViemGanB_DieuTri ITEM-22 — ART chứa 2 thuốc hoạt tính kép với HBV (PMID 29405329, AASLD 2018) | «Guideline» | guideline-strong-rec | «developed by consensus of an expert panel» (§2) — AASLD gọi đây là *guidance*, không phải *guideline* GRADE |

Luật cổng hiện hành (tầng 2 `chung-cu-chi-tiet.md`): `apply` trên `na` cần `normativeBasis` + design THẬT là Guideline/Nhãn thuốc —
**Consensus không bao giờ đủ**. Đổi nhãn sang họ đồng thuận ⇒ cổng CHẶN ba mục này.

### 3. Lựa chọn
| Mã | Lựa chọn | Hệ quả |
|---|---|---|
| **A** | Giữ nhãn, nối `flag` minh bạch «nhãn Guideline là quy ước khai normativeBasis; bản chất: đồng thuận/tiêu chuẩn phân loại» | Không đổi cổng; nhãn vẫn không đúng bản chất |
| **B** | Hai mục định nghĩa/tiêu chuẩn phân loại: thêm họ thiết kế «Tiêu chuẩn phân loại / định nghĩa chính thức của hội chuyên ngành» mà CHỈ `official-classification` chấp nhận (không mở cho Consensus nói chung); đổi nhãn qua đơn vị `thiet_ke`. ITEM-22: máy tra nguồn GRADE thay thế (ví dụ guideline HIV/HBV có phân hạng) qua dây chuyền cập nhật; không có thì về A | Sửa cổng (4 bản đồng bộ byte) + kiểm đột biến; nhãn đúng bản chất, `decision` giữ |
| **C** | Đổi nhãn sang họ đồng thuận ⇒ bác sĩ hạ `decision` xuống `consider` | Giảm mức hành động của định nghĩa/tiêu chuẩn chẩn đoán đang dùng |
| **D** | Hoãn | Giữ nguyên |

### 4. Khuyến nghị của hệ
**B.** Định nghĩa và tiêu chuẩn phân loại chính thức là văn bản quy phạm. Luật `official-classification` sinh ra cho đúng loại này, nhưng
hiện ép người nhập gắn nhãn «Guideline» không đúng. Mở một họ RIÊNG chỉ cho `official-classification` giữ được chốt «Consensus không bao giờ
đủ» cho các khuyến cáo điều trị. ITEM-22 là khuyến cáo điều trị nên phải tìm nguồn có phân hạng, không mở luật.

### 5. Hệ quả · đảo ngược · chi phí · hạn
B: một PR hệ thống (cổng + test + đột biến + dạy agent) rồi 2 bản nối tiếp đổi nhãn; đảo ngược bằng revert PR + bản trước. Chi phí 0 USD API.
Không có hạn cứng.

### 6. Lệnh ghi
Sau duyệt B: máy mở PR sửa cổng (`EBM-Dashboards/tools/verify_dashboard.py` + bản canonical + 2 bản đồng bộ), rồi
`python3 tools/tham_dinh_trong_phien.py kiem|ap-dung --ghi` với đơn vị `thiet_ke` cho hai mục, cổng `--online`, bộ năm `--khong-api`.

## Việc máy đã làm/làm tiếp (không cần duyệt)
- PR drluanbv175/EBM-drluanbv175#642: RoB 2 bản thử nghiệm cụm (D1b), lệch chéo đặt cạnh, không ghi đè; PR cặp
  drluanbv175/medical-ebm-automation#535. Tự gộp khi CI xanh.
- Sau khi #642 gộp: chấm lại INTERACT3 (HopNhat ITEM-15, đã bỏ ở P2a vì chưa có bản cụm) và Zhang 2004 (ViemGanB ITEM-09, miền 1b đang
  ép vào D1).
- Lệch chéo EMPEROR-Preserved (PMID 34449189), RoB 2 tổng thể:
  - «nguy cơ thấp» ở SuyTim_ChanDoan_DieuTri_DongMac_20261205 ITEM-11: suy che giấu phân bổ từ mù đôi có giả dược.
  - «có quan ngại» ở SuyTim_TongHop_20261206 ITEM-09: bài chính không mô tả cơ chế che giấu ⇒ câu 1.2 «không có thông tin».
  - ĐẶT CẠNH, không đoán bên đúng; cả hai là thẩm định máy, chưa qua người kiểm.

Cần bác sĩ kiểm chứng.

## Quyết định của bác sĩ (06/12/2026, chọn trên thẻ hỏi — nhãn nguyên văn)
- Q1: «B: nạp cả 4 chủ đề»
- Q2: «B: họ riêng cho phân loại (Recommended)»
