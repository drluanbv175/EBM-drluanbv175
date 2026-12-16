# GÓI QUYẾT ĐỊNH — Cổng B: nạp nối tiếp thẻ điểm khám cho chủ đề chỉ có thẻ của BẢN CŨ (K07) · 05/12/2026

> Sinh từ khoảng trống K07 của trang «Dòng chảy chứng cứ» (vault Obsidian). Máy đã CHẠY KHÔ từng chủ đề; **chưa ghi gì vào sổ cái** (băm `EBM_MASTER.json` trước = sau = `17b9231c6a0d5552`). Ghi sổ cái là Cổng B — chỉ chạy khi bác sĩ duyệt. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Có nạp nối tiếp (cập nhật tại chỗ thẻ cũ + thêm thẻ mới) để thẻ tra cứu tại điểm khám (`tools/tra_diem_kham.py`) khớp BẢN HIỆN HÀNH của 38 chủ đề K07 không — và nếu có thì nhóm nào trước?

## 2. Căn cứ (đo 05/12/2026)

- K07 = 38/117 chủ đề hiện hành: thẻ trong sổ cái ghi nguồn là bản dashboard CŨ hơn cùng lát cắt (đếm theo mục history CUỐI của thẻ, cùng tiêu chí `tra_diem_kham`).
- Chạy khô 37 chủ đề chạy được: **+195 thẻ mới · 213 thẻ cập nhật tại chỗ · 529 mục không đổi · 16 mục biến mất (thẻ GIỮ nguyên)**.
- 3 chủ đề không tự tìm được bản cũ (tệp đã rời thư mục chuẩn) ⇒ dùng `--thay-ban <bản lưu>`; bản lưu được chọn bằng CHÍNH bộ đọc của `ingest_dashboard.py` (các bản lưu trùng băm danh sách mục; Suy tim tổng hợp có hai bản 89/87 mục — chọn bản 87 mục `_backup_go_muc_khong_toan_van_20261018b` vì ít «mục biến mất» hơn: 7 so với 9; cùng +3 mới · 7 cập nhật).
- 1 chủ đề (Đau xơ cơ 20261113) KHÔNG còn bản cũ nào trên đĩa (20261104, 20261112 đều mất HTML); công cụ tự TỪ CHỐI nạp thường bản nối tiếp («nạp thường sẽ giữ nội dung cũ hoặc sinh thẻ song song» — đo trên BẢN SAO sổ cái, sổ thật không đổi).
- Mỗi lần `--ap-dung` công cụ sao lưu `EBM_MASTER/BACKUPS/EBM_MASTER_<ngày>_pre-noi-tiep.json` trước khi ghi.

## 3. Lựa chọn

| Mã | Lựa chọn | Phạm vi |
|---|---|---|
| **A** | Duyệt nhóm SẠCH (không đổi `decision`/`gradeLevel`, không ⛔, không nghi PII, không «cùng DOI khác nội dung») | 10 chủ đề · +22 mới · 94 cập nhật |
| **B** | A + nhóm CẦN XEM (bác sĩ đọc các dòng ở §6 trước) | thêm 25 chủ đề · +173 mới · 119 cập nhật |
| **C** | Hoãn — giữ nguyên; điểm khám tiếp tục trả thẻ theo nội dung bản cũ | 0 |
| **D** | Không nạp nối tiếp; chỉ dùng dashboard hiện hành (không tra được qua `tra_diem_kham`) | 0 |

## 4. Khuyến nghị của hệ

**A ngay, rồi B sau khi bác sĩ đọc §6.** Lý do: nhóm sạch chỉ đưa thẻ về đúng nội dung đã qua cổng của bản hiện hành, không đổi quyết định hay mức chứng cứ; nhóm cần xem có dòng hạ `gradeLevel` về `na` hoặc `apply → consider` THEO dashboard đã qua cổng — đúng chiều an toàn nhưng bác sĩ phải thấy trước (hệ không tự phán).

## 5. Hệ quả · đảo ngược · chi phí · hạn

- **Hệ quả nếu duyệt:** `tra_diem_kham.py` trả nội dung của bản hiện hành; K07 giảm tương ứng ở lượt sinh vault kế tiếp. Thẻ của mục đã biến mất khỏi dashboard được GIỮ (không xoá).
- **Hệ quả nếu hoãn:** điểm khám vẫn trả thẻ theo nội dung bản cũ — với 32 chủ đề có mục cập nhật tại chỗ, nội dung đó đã được thay ở dashboard.
- **Đảo ngược:** phục hồi từ `EBM_MASTER/BACKUPS/` (bản sao lưu tự động trước mỗi lần ghi). **Chi phí:** 0 token (Python tất định). **Hạn:** không có hạn cứng; nên làm TRƯỚC lượt cập nhật tháng kế tiếp để khỏi chồng phiên bản.
- **Thứ tự:** chạy TUẦN TỰ từng lệnh; mỗi lệnh ghi xong thì sổ cái đổi ⇒ con số «Tổng sổ cái sau nạp» của các lệnh sau lệch so với bảng (bình thường). Máy chạy khô lại trước mỗi lệnh ghi; lệch so với bảng ngoài số tổng ⇒ dừng, trình lại.

## 6. Nhóm CẦN XEM — nguyên văn công cụ

### BenhMachVanh_TongHop_20261113 (`WebDashboard_EBM_VanDeCuThe_BenhMachVanh_TongHop_20261113.html`) — +6 mới · 2 cập nhật · 2 cùng DOI/PMID khác nội dung (không gộp)

- 🟡 Nghi PII trong thẻ 'Guideline RỐI LOẠN LIPID MÁU ACC/AHA 2026 (thay guideline ch' (từ WebDashboard_EBM_VanDeCuThe_BenhMachVanh_TongHop_20261113.html): 22/10/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### BenhThanMan_BenhKem_DoiTuongDacBiet_20261113 (`WebDashboard_EBM_VanDeCuThe_BenhThanMan_BenhKem_DoiTuongDacBiet_20261113.html`) — +7 mới · 4 cập nhật · 5 cùng DOI/PMID khác nội dung (không gộp)

- 🟡 Nghi PII trong thẻ 'ESC/ERA 2026 — thuốc giảm nguy cơ suy thận và biến cố tim mạ' (từ WebDashboard_EBM_VanDeCuThe_BenhThanMan_BenhKem_DoiTuongDacBiet_20261113.html): 13/11/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*
- 🟡 Nghi PII trong thẻ 'ESC/ERA 2026 — kháng đông rung nhĩ theo mức lọc cầu thận: DO' (từ WebDashboard_EBM_VanDeCuThe_BenhThanMan_BenhKem_DoiTuongDacBiet_20261113.html): 13/11/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*
- 🟡 Nghi PII trong thẻ 'ESC/ERA 2026 — huyết áp ở bệnh thận mạn: đích huyết áp tâm t' (từ WebDashboard_EBM_VanDeCuThe_BenhThanMan_BenhKem_DoiTuongDacBiet_20261113.html): 13/11/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*
- 🟡 Nghi PII trong thẻ 'ESC/ERA 2026 — rối loạn lipid ở bệnh thận mạn: phác đồ dựa t' (từ WebDashboard_EBM_VanDeCuThe_BenhThanMan_BenhKem_DoiTuongDacBiet_20261113.html): 13/11/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*
- 🟡 Nghi PII trong thẻ 'ESC/ERA 2026 — thuốc cản quang ở bệnh thận mạn: KHÔNG trì ho' (từ WebDashboard_EBM_VanDeCuThe_BenhThanMan_BenhKem_DoiTuongDacBiet_20261113.html): 13/11/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### BenhThanMan_ThieuMau_20261113 (`WebDashboard_EBM_VanDeCuThe_BenhThanMan_ThieuMau_20261113.html`) — +5 mới · 1 cập nhật · 2 cùng DOI/PMID khác nội dung (không gộp)

- 🟡 Nghi PII trong thẻ 'ESC/ERA 2026 — sắt tĩnh mạch CHỦ ĐỘNG liều cao ở người lọc m' (từ WebDashboard_EBM_VanDeCuThe_BenhThanMan_ThieuMau_20261113.html): 13/11/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### BienChungThanKinh_DTD_20261107 (`WebDashboard_EBM_VanDeCuThe_BienChungThanKinh_DTD_20261107.html`) — +4 mới · 3 cập nhật

- ⛔ GIỮ NGUYÊN EVID-2026-0009 ITEM-06.recommendation — sổ cái đã bị sửa ngoài dashboard (sổ «Bệnh thần kinh tự chủ & loại trừ nguyên nhân khác» · bản cũ «Nghĩ tới bệnh thần kinh tự chủ tim mạch (nhịp nhanh khi nghỉ» · bản mới «THAY ĐỔI SO VỚI BẢN 2017: nguồn chính nay là ADA SOC 2026 — »): bác sĩ quyết.

### CapCuuBanau_20261113 (`WebDashboard_EBM_VanDeCuThe_CapCuuBanau_20261113.html`) — +3 mới · 3 cập nhật

- ⛔ GIỮ NGUYÊN EVID-0000-1797 ITEM-16.certainty — sổ cái đã bị sửa ngoài dashboard (sổ «AHA phân hạng theo Class of Recommendation (COR) và Level of» · bản cũ «AHA phân hạng theo Class of Recommendation (COR) và Level of» · bản mới «AHA phân hạng theo Class of Recommendation (COR) và Level of»): bác sĩ quyết.

### DaLieu_HS_20261107 (`WebDashboard_EBM_VanDeCuThe_DaLieu_HS_20261107.html`) — +3 mới · 2 cập nhật · 1 cùng DOI/PMID khác nội dung (không gộp)

- ⛔ GIỮ NGUYÊN EVID-2026-0240 ITEM-02.certainty — sổ cái đã bị sửa ngoài dashboard (sổ «Guideline dựa bằng chứng hiện có (tác giả tự nhận bằng chứng» · bản cũ «Guideline dựa bằng chứng hiện có (tác giả tự nhận bằng chứng» · bản mới «SORT (Strength of Recommendation Taxonomy) của US & Canadian»): bác sĩ quyết.
- ⛔ GIỮ NGUYÊN EVID-2026-0241 ITEM-03.certainty — sổ cái đã bị sửa ngoài dashboard (sổ «Guideline dựa bằng chứng hiện có» · bản cũ «Guideline dựa bằng chứng hiện có · đã kiểm phiên bản 07/11/2» · bản mới «SORT của US & Canadian HS Foundations — đọc toàn văn PMC, Bả»): bác sĩ quyết.

### DauManTinh_TiepCanToanDien_20261113 (`WebDashboard_EBM_VanDeCuThe_DauManTinh_TiepCanToanDien_20261113.html`) — +5 mới · 6 cập nhật

- 🟡 Nghi PII trong thẻ 'Đau thắt lưng ở tuyến ban đầu: CHƯA có yếu tố nào dự báo ĐÁN' (từ WebDashboard_EBM_VanDeCuThe_DauManTinh_TiepCanToanDien_20261113.html): 18/8/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### HoHap_20261114 (`WebDashboard_EBM_VanDeCuThe_HoHap_20261114.html`) — +2 mới · 6 cập nhật · 2 cùng DOI/PMID khác nội dung (không gộp)


### HoiChungRuotKichThich_IBS_20261129 (`WebDashboard_EBM_VanDeCuThe_HoiChungRuotKichThich_IBS_20261129.html`) — +8 mới · 6 cập nhật · 1 cùng DOI/PMID khác nội dung (không gộp)

- 🟡 Nghi PII trong thẻ 'MỚI 2026 — Phân tích gộp mạng 68 RCT: thuốc điều biến thần k' (từ WebDashboard_EBM_VanDeCuThe_HoiChungRuotKichThich_IBS_20261129.html): 08/02/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*
- 🟡 Nghi PII trong thẻ 'MỚI 2026 — Cấy ghép vi khuẩn phân cho IBS: tổng quan 13 RCT,' (từ WebDashboard_EBM_VanDeCuThe_HoiChungRuotKichThich_IBS_20261129.html): 20/02/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### HuyetHoc_ThieuMau_DaHongCau_20261113 (`WebDashboard_EBM_VanDeCuThe_HuyetHoc_ThieuMau_DaHongCau_20261113.html`) — +11 mới · 18 cập nhật · 1 cùng DOI/PMID khác nội dung (không gộp)

- 🟡 Nghi PII trong thẻ 'Thai kỳ: sắt TĨNH MẠCH so với sắt uống khi thiếu máu thiếu s' (từ WebDashboard_EBM_VanDeCuThe_HuyetHoc_ThieuMau_DaHongCau_20261113.html): 06/05/2025 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*
- 🟡 Nghi PII trong thẻ 'Sắt tĩnh mạch ở suy tim kèm thiếu sắt: không thấy tăng nhiễm' (từ WebDashboard_EBM_VanDeCuThe_HuyetHoc_ThieuMau_DaHongCau_20261113.html): 16/04/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### MachMauNao_TiepCanTongQuat_20261107 (`WebDashboard_EBM_VanDeCuThe_MachMauNao_TiepCanTongQuat_20261107.html`) — +1 mới · 2 cập nhật · 1 cùng DOI/PMID khác nội dung (không gộp)


### RA_Than_20261113 (`WebDashboard_EBM_VanDeCuThe_RA_Than_20261113.html`) — +36 mới · 3 cập nhật · 8 cùng DOI/PMID khác nội dung (không gộp)

- 🔶 ✎ EVID-2026-0541 ITEM-01 «NSAID: thận trọng tim mạch và thận; hạn chế ở nhóm nguy cơ»: certainty [bù phần bị cắt cụt], gradeLevel, source.title, criti — ⚠ gradeLevel mod → na (theo dashboard đã qua cổng — bác sĩ xem)
- ⛔ GIỮ NGUYÊN EVID-2026-0542 ITEM-02.certainty — sổ cái đã bị sửa ngoài dashboard (sổ «Đoàn hệ dựa quần thể, ghép điểm xu hướng — nguồn không phân » · bản cũ «NEO drug-label: nhãn methotrexate (openFDA tra sống 15/08): » · bản mới «NEO drug-label: nhãn methotrexate (openFDA tra sống 15/08; đ»): bác sĩ quyết.

### RA_TimMach_20261113 (`WebDashboard_EBM_VanDeCuThe_RA_TimMach_20261113.html`) — +31 mới · 6 cập nhật · 14 cùng DOI/PMID khác nội dung (không gộp)

- 🔶 ✎ EVID-2026-0545 ITEM-02 «Đánh giá nguy cơ tim mạch ≥ mỗi 5 năm và sau đổi lớn thuốc chống thấp;»: topic, pico_question, recommendation, gradeLevel, v — ⚠ gradeLevel mod → na (theo dashboard đã qua cổng — bác sĩ xem)
- ⛔ GIỮ NGUYÊN EVID-2026-0545 ITEM-02.certainty — sổ cái đã bị sửa ngoài dashboard (sổ «Khuyến cáo EULAR (mức bằng chứng theo từng khuyến cáo trong » · bản cũ «Khuyến cáo EULAR (mức bằng chứng theo từng khuyến cáo trong » · bản mới «EULAR — LoE Oxford + SoR A–D NGUYÊN BẢN theo từng khuyến cáo»): bác sĩ quyết.

### SuyTim_ChanDoan_DieuTri_DongMac_20261107 (`WebDashboard_EBM_VanDeCuThe_SuyTim_ChanDoan_DieuTri_DongMac_20261107.html`) — +8 mới · 5 cập nhật · 3 cùng DOI/PMID khác nội dung (không gộp)

- 🔶 ✎ EVID-2026-0689 ITEM-01 «Định nghĩa toàn cầu THỨ HAI về suy tim (2026): bỏ ngưỡng LVEF cứng, cò»: topic, pico_question, recommendation, certainty, gr — ⚠ decision apply → consider (theo dashboard đã qua cổng — bác sĩ xem)
- 🔶 ✎ EVID-2026-0689 ITEM-01 «Định nghĩa toàn cầu THỨ HAI về suy tim (2026): bỏ ngưỡng LVEF cứng, cò»: topic, pico_question, recommendation, certainty, gr — ⚠ gradeLevel high → na (theo dashboard đã qua cổng — bác sĩ xem)
- 🔶 ✎ EVID-2026-0695 ITEM-07 «Khởi trị CÙNG LÚC các thuốc nền (FMT) ngay khi chẩn đoán HFrEF, tăng l»: topic, pico_question, recommendation, certainty, gr — ⚠ gradeLevel high → na (theo dashboard đã qua cổng — bác sĩ xem)
- ⛔ GIỮ NGUYÊN EVID-2026-0690 ITEM-02.certainty — sổ cái đã bị sửa ngoài dashboard (sổ «Đồng thuận HFA-ESC (không phân hạng GRADE)» · bản cũ «NEO guideline-explicit-criteria: thuật toán HFA-PEFF của HFA» · bản mới «NEO guideline-explicit-criteria: thuật toán HFA-PEFF của HFA»): bác sĩ quyết.

### SuyTim_NoiTiet_20261107 (`WebDashboard_EBM_VanDeCuThe_SuyTim_NoiTiet_20261107.html`) — +5 mới · 5 cập nhật · 1 cùng DOI/PMID khác nội dung (không gộp)

- 🔶 ✎ EVID-2026-0229 ITEM-03 «Endocrine Society 2025 — cường aldosteron nguyên phát (PA) sau sàng lọ»: topic, pico_question, recommendation, certainty, gr — ⚠ decision apply → consider (theo dashboard đã qua cổng — bác sĩ xem)
- 🔶 ✎ EVID-2026-0229 ITEM-03 «Endocrine Society 2025 — cường aldosteron nguyên phát (PA) sau sàng lọ»: topic, pico_question, recommendation, certainty, gr — ⚠ gradeLevel mod → low (theo dashboard đã qua cổng — bác sĩ xem)
- 🔶 ✎ EVID-2026-0338 ITEM-04 «MRA — LỢI ÍCH KÉP ở suy tim kèm cường aldosteron nguyên phát (PA): thu»: topic, pico_question, recommendation, certainty, gr — ⚠ gradeLevel high → na (theo dashboard đã qua cổng — bác sĩ xem)
- 🔶 ✎ EVID-2026-0467 ITEM-04 «MRA — LỢI ÍCH KÉP ở suy tim kèm cường aldosteron nguyên phát (PA): thu»: topic, pico_question, recommendation, certainty, gr — ⚠ gradeLevel high → na (theo dashboard đã qua cổng — bác sĩ xem)
- ⛔ GIỮ NGUYÊN EVID-2026-0230 ITEM-05.certainty — sổ cái đã bị sửa ngoài dashboard (sổ «Khuyến cáo mạnh/yếu theo hệ thống nội bộ Endocrine Society; » · bản cũ «Endocrine Society CPG dùng HỆ THỐNG GRADE (Bornstein 2016, d» · bản mới «Endocrine Society CPG dùng HỆ THỐNG GRADE (Bornstein 2016, d»): bác sĩ quyết.

### SuyTim_TongHop_20261113 (`WebDashboard_EBM_VanDeCuThe_SuyTim_TongHop_20261113.html`) — +3 mới · 7 cập nhật · 2 cùng DOI/PMID khác nội dung (không gộp)

- 🔶 ✎ EVID-2026-0804 ITEM-03 «Chẩn đoán suy tim mạn ngoại trú: triệu chứng/dấu hiệu + peptide lợi ni»: topic, pico_question, recommendation, certainty, gr — ⚠ gradeLevel mod → na (theo dashboard đã qua cổng — bác sĩ xem)
- 🟡 Nghi PII trong thẻ 'Lộ trình chẩn đoán suy tim ở TUYẾN BAN ĐẦU theo NT-proBNP (B' (từ WebDashboard_EBM_VanDeCuThe_SuyTim_TongHop_20261113.html): 13/11/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### Than_20261113 (`WebDashboard_EBM_VanDeCuThe_Than_20261113.html`) — +3 mới · 0 cập nhật · 1 cùng DOI/PMID khác nội dung (không gộp)


### TienLuongSuyTim_20261113 (`WebDashboard_EBM_VanDeCuThe_TienLuongSuyTim_20261113.html`) — +7 mới · 8 cập nhật · 4 cùng DOI/PMID khác nội dung (không gộp)


### TimMach_20261113 (`WebDashboard_EBM_VanDeCuThe_TimMach_20261113.html`) — +5 mới · 3 cập nhật · 1 cùng DOI/PMID khác nội dung (không gộp)


### ViemDaDayThanKinh_20261114 (`WebDashboard_EBM_VanDeCuThe_ViemDaDayThanKinh_20261114.html`) — +2 mới · 2 cập nhật · 1 cùng DOI/PMID khác nội dung (không gộp)


### ViemDaDay_TongHop_20261107 (`WebDashboard_EBM_VanDeCuThe_ViemDaDay_TongHop_20261107.html`) — +3 mới · 10 cập nhật

- 🟡 Nghi PII trong thẻ 'Phác đồ ĐÔI vonoprazan–amoxicillin không kém phác đồ bốn thu' (từ WebDashboard_EBM_VanDeCuThe_ViemDaDay_TongHop_20261107.html): 23/12/2025 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### ViemGanB_DieuTri_20261107 (`WebDashboard_EBM_VanDeCuThe_ViemGanB_DieuTri_20261107.html`) — +6 mới · 9 cập nhật · 3 cùng DOI/PMID khác nội dung (không gộp)

- 🔶 ✎ EVID-2026-0550 ITEM-02 «AASLD–IDSA 2025 khuyến cáo 3: pha dung nạp miễn dịch — gợi ý điều trị »: topic, pico_question, recommendation, certainty, gr — ⚠ gradeLevel low → vlow (theo dashboard đã qua cổng — bác sĩ xem)
- 🟡 Nghi PII trong thẻ 'Hiệu quả thuốc kháng virus (NA) theo HBV DNA và ALT nền: tổn' (từ WebDashboard_EBM_VanDeCuThe_ViemGanB_DieuTri_20261107.html): 06/02/2023 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*
- 🟡 Nghi PII trong thẻ 'Diễn tiến tự nhiên viêm gan B mạn chưa điều trị theo HBV DNA' (từ WebDashboard_EBM_VanDeCuThe_ViemGanB_DieuTri_20261107.html): 06/02/2023 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### ViemGanB_TienLuong_BenhKem_DoiTuongDacBiet_20261105 (`WebDashboard_EBM_VanDeCuThe_ViemGanB_TienLuong_BenhKem_DoiTuongDacBiet_20261105.html`) — +7 mới · 3 cập nhật

- 🔶 ✎ EVID-2026-1077 ITEM-08 «Bepirovirsen pha 3 (B-Well 1 và B-Well 2) — chữa khỏi chức năng đạt kh»: certainty, gradeLevel — ⚠ gradeLevel high → na (theo dashboard đã qua cổng — bác sĩ xem)
- 🔶 ✎ EVID-2026-1096 ITEM-27 «DỰ PHÒNG TÁI HOẠT HBV, SAU GHÉP GAN và các nhóm đặc biệt khác — phần E»: certainty, gradeLevel — ⚠ gradeLevel mod → na (theo dashboard đã qua cổng — bác sĩ xem)
- 🟡 Nghi PII trong thẻ 'THYMOSIN-α1 — tổng quan Cochrane 10 RCT (1.349 người): độ ch' (từ WebDashboard_EBM_VanDeCuThe_ViemGanB_TienLuong_BenhKem_DoiTuongDacBiet_20261105.html): 10/06/2026 — RÀ TAY trước khi tin tưởng. — *chuỗi bị bắt là một NGÀY dạng dd/mm/yyyy (bộ dò PII coi như ngày sinh); bác sĩ rà tay — máy không tự gỡ cờ*

### ViemGanB_TiepCanChanDoan_DieuTri_20261107 (`WebDashboard_EBM_VanDeCuThe_ViemGanB_TiepCanChanDoan_DieuTri_20261107.html`) — +0 mới · 2 cập nhật

- 🔶 ✎ EVID-2026-1694 ITEM-06 «KHUNG CHẨN ĐOÁN VÀ CHỈ ĐỊNH mới nhất theo GRADE — AASLD-IDSA 2025, kèm»: topic, pico_question, recommendation, certainty, de — ⚠ decision apply → consider (theo dashboard đã qua cổng — bác sĩ xem)
- ⛔ GIỮ NGUYÊN EVID-2026-1699 ITEM-11.certainty — sổ cái đã bị sửa ngoài dashboard (sổ «Tuyên bố đồng thuận quốc tế (Consensus Statement), phân loại» · bản cũ «Tuyên bố đồng thuận quốc tế (Consensus Statement), phân loại» · bản mới «Tuyên bố đồng thuận quốc tế (Consensus Statement): 272 mệnh »): bác sĩ quyết.

### ViemKhopDangThap_20261113 (`WebDashboard_EBM_VanDeCuThe_ViemKhopDangThap_20261113.html`) — +2 mới · 3 cập nhật

- ⛔ GIỮ NGUYÊN EVID-2026-0157 ITEM-07.date_source — sổ cái đã bị sửa ngoài dashboard (sổ «2025 / 2021» · bản cũ «2022 / 2021» · bản mới «2025 (đăng 2026) / 2021»): bác sĩ quyết.
- ⛔ GIỮ NGUYÊN EVID-2026-0351 ITEM-07.date_source — sổ cái đã bị sửa ngoài dashboard (sổ «2025 / 2021» · bản cũ «2022 / 2021» · bản mới «2025 (đăng 2026) / 2021»): bác sĩ quyết.

## 7. Nhóm KHÔNG ĐỔI GÌ — K07 ở đây là giới hạn của phép đo

Chạy khô cho 0 thẻ mới, 0 cập nhật: nội dung thẻ ĐÃ khớp bản hiện hành, chỉ lịch sử thẻ còn ghi tên bản cũ. `--ap-dung` không đổi gì nên K07 vẫn đếm các chủ đề này — không cần quyết định.

- AnToanThuoc_Orlistat_AKI_FDA_20261020 — 1 mục không đổi
- COPD_TimThanChuyenHoa_20261025 — 9 mục không đổi

## 8. Chưa lấp được — cần bản cũ

- **DauXoCo_Fibromyalgia_20261113**: thẻ sổ cái trỏ bản 20261104 (39 tham chiếu) và 20261112 (2); cả hai tệp HTML không còn. Lối duy nhất giữ đúng nguyên tắc là KHÔI PHỤC tệp `WebDashboard_EBM_VanDeCuThe_DauXoCo_Fibromyalgia_20261112.html` (thùng rác/lịch sử phiên bản OneDrive trên web — bác sĩ thao tác, máy không có quyền vào tài khoản) rồi chạy `--thay-ban <tệp khôi phục>`; không khôi phục được ⇒ giữ nguyên tới lượt nối tiếp kế (lựa chọn C).

## 9. Lệnh ghi (máy chạy SAU KHI bác sĩ duyệt trong chat — ví dụ «duyệt K07 A» hoặc «duyệt K07 B»)

### Nhóm A — sạch (10)

| Chủ đề | +mới | cập nhật | không đổi | biến mất (giữ) | cụm thẻ trùng | Lệnh |
|---|---|---|---|---|---|---|
| BenhDMCanh_DuPhongDotQuy_20261114 | 1 | 19 | 6 | 0 | 10 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_BenhDMCanh_DuPhongDotQuy_20261114.html --noi-tiep --ap-dung --today 2026-12-05` |
| BenhMachMauNao_HopNhat_20261114 | 3 | 33 | 17 | 0 | 9 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_BenhMachMauNao_HopNhat_20261114.html --noi-tiep --ap-dung --today 2026-12-05` |
| BenhRuotViem_IBD_NgoaiTru_20261129 | 5 | 3 | 42 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_BenhRuotViem_IBD_NgoaiTru_20261129.html --noi-tiep --ap-dung --today 2026-12-05` |
| COPD_DoiTuongDacBiet_DaBenh_20261104 | 1 | 3 | 19 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_COPD_DoiTuongDacBiet_DaBenh_20261104.html --noi-tiep --ap-dung --today 2026-12-05` |
| DauThanKinh_TiepCanDieuTri_20261114 | 2 | 0 | 53 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_DauThanKinh_TiepCanDieuTri_20261114.html --noi-tiep --ap-dung --today 2026-12-05` |
| MachMauNao_DongMachCanh_20261114 | 3 | 26 | 5 | 0 | 12 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_MachMauNao_DongMachCanh_20261114.html --thay-ban ../EBM-Dashboards/_reskin_backup/20260916-180017/WebDashboard_EBM_VanDeCuThe_MachMauNao_DongMachCanh_20260610.html --ap-dung --today 2026-12-05` |
| NhiKhoa_SocPhanVe_20261105 | 0 | 2 | 2 | 1 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_NhiKhoa_SocPhanVe_20261105.html --noi-tiep --ap-dung --today 2026-12-05` |
| RA_EULAR2024_20261105 | 3 | 2 | 4 | 0 | 1 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_RA_EULAR2024_20261105.html --noi-tiep --ap-dung --today 2026-12-05` |
| SuyThuongThan_ThuocBenhKem_DoiTuongTienLuong_20261104 | 2 | 6 | 13 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_SuyThuongThan_ThuocBenhKem_DoiTuongTienLuong_20261104.html --noi-tiep --ap-dung --today 2026-12-05` |
| TuanThuDieuTri_20261114 | 2 | 0 | 9 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_TuanThuDieuTri_20261114.html --noi-tiep --ap-dung --today 2026-12-05` |

### Nhóm B — cần xem (25)

| Chủ đề | +mới | cập nhật | không đổi | biến mất (giữ) | cụm thẻ trùng | Lệnh |
|---|---|---|---|---|---|---|
| BenhMachVanh_TongHop_20261113 | 6 | 2 | 48 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_BenhMachVanh_TongHop_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| BenhThanMan_BenhKem_DoiTuongDacBiet_20261113 | 7 | 4 | 21 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_BenhThanMan_BenhKem_DoiTuongDacBiet_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| BenhThanMan_ThieuMau_20261113 | 5 | 1 | 5 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_BenhThanMan_ThieuMau_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| BienChungThanKinh_DTD_20261107 | 4 | 3 | 5 | 0 | 3 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_BienChungThanKinh_DTD_20261107.html --noi-tiep --ap-dung --today 2026-12-05` |
| CapCuuBanau_20261113 | 3 | 3 | 6 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_CapCuuBanau_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| DaLieu_HS_20261107 | 3 | 2 | 5 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_DaLieu_HS_20261107.html --noi-tiep --ap-dung --today 2026-12-05` |
| DauManTinh_TiepCanToanDien_20261113 | 5 | 6 | 13 | 3 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_DauManTinh_TiepCanToanDien_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| HoHap_20261114 | 2 | 6 | 0 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_HoHap_20261114.html --noi-tiep --ap-dung --today 2026-12-05` |
| HoiChungRuotKichThich_IBS_20261129 | 8 | 6 | 17 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_HoiChungRuotKichThich_IBS_20261129.html --noi-tiep --ap-dung --today 2026-12-05` |
| HuyetHoc_ThieuMau_DaHongCau_20261113 | 11 | 18 | 8 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_HuyetHoc_ThieuMau_DaHongCau_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| MachMauNao_TiepCanTongQuat_20261107 | 1 | 2 | 14 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_MachMauNao_TiepCanTongQuat_20261107.html --noi-tiep --ap-dung --today 2026-12-05` |
| RA_Than_20261113 | 36 | 3 | 0 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_RA_Than_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| RA_TimMach_20261113 | 31 | 6 | 0 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_RA_TimMach_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| SuyTim_ChanDoan_DieuTri_DongMac_20261107 | 8 | 5 | 16 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_SuyTim_ChanDoan_DieuTri_DongMac_20261107.html --noi-tiep --ap-dung --today 2026-12-05` |
| SuyTim_NoiTiet_20261107 | 5 | 5 | 2 | 0 | 1 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_SuyTim_NoiTiet_20261107.html --noi-tiep --ap-dung --today 2026-12-05` |
| SuyTim_TongHop_20261113 | 3 | 7 | 73 | 7 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_SuyTim_TongHop_20261113.html --thay-ban ../EBM-Dashboards/_backup_go_muc_khong_toan_van_20261018b/WebDashboard_EBM_VanDeCuThe_SuyTim_TongHop_20260914.html --ap-dung --today 2026-12-05` |
| Than_20261113 | 3 | 0 | 5 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_Than_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| TienLuongSuyTim_20261113 | 7 | 8 | 3 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_TienLuongSuyTim_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| TimMach_20261113 | 5 | 3 | 3 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_TimMach_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |
| ViemDaDayThanKinh_20261114 | 2 | 2 | 3 | 0 | 2 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_ViemDaDayThanKinh_20261114.html --noi-tiep --ap-dung --today 2026-12-05` |
| ViemDaDay_TongHop_20261107 | 3 | 10 | 44 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_ViemDaDay_TongHop_20261107.html --noi-tiep --ap-dung --today 2026-12-05` |
| ViemGanB_DieuTri_20261107 | 6 | 9 | 14 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_ViemGanB_DieuTri_20261107.html --noi-tiep --ap-dung --today 2026-12-05` |
| ViemGanB_TienLuong_BenhKem_DoiTuongDacBiet_20261105 | 7 | 3 | 24 | 0 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_ViemGanB_TienLuong_BenhKem_DoiTuongDacBiet_20261105.html --noi-tiep --ap-dung --today 2026-12-05` |
| ViemGanB_TiepCanChanDoan_DieuTri_20261107 | 0 | 2 | 11 | 5 | 0 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_ViemGanB_TiepCanChanDoan_DieuTri_20261107.html --noi-tiep --ap-dung --today 2026-12-05` |
| ViemKhopDangThap_20261113 | 2 | 3 | 9 | 0 | 7 | `cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_ViemKhopDangThap_20261113.html --noi-tiep --ap-dung --today 2026-12-05` |

*«Cụm thẻ trùng»: công cụ cập nhật CẢ cụm cho khỏi lệch; dọn cụm là việc riêng (`tools/liet_ke_the_trung_hub.py`, chờ bác sĩ duyệt). Chạy khô lại bất kỳ chủ đề nào: bỏ `--ap-dung --today …` khỏi lệnh.*

Cần bác sĩ kiểm chứng.
