# 27/12/2026 — Nâng `pypdf` lên 7.4.2 làm bản đọc sâu bỏ sót câu vì số chú thích dính sau dấu chấm

**Bối cảnh.** Bác sĩ đồng ý nâng `~/.ebm-venv` từ `pypdf` 6.21.4 lên 7.4.2 để đóng cảnh báo bảo mật (PR y khoa 790). Dòng 7.x viết lại phần rút chữ nên đã so 697 PDF của hệ giữa hai bản trước khi nâng.

**Hiện tượng.** Bản 6.x rút «treatment. 20 Prognosis», bản 7.x rút «treatment.20 Prognosis». Hàm `_cau_pdf` của `tools/doc_sau_toan_van.py` chỉ cắt câu khi sau dấu chấm có dấu cách, nên nhiều câu dính thành một khối dài quá 420 ký tự và `_trich_theo` bỏ qua cả khối. Trên 697 PDF, phần hiệu số giảm từ 3.967 xuống 3.933 dòng; 11 bài mất hẳn một nhóm trích (hiệu số, mức khuyến cáo hoặc hạn chế).

**Cách vá.** Mẫu `_HET_CAU_PDF` cắt thêm trước số chú thích dính sau dấu chấm. Chỉ cắt khi trước dấu chấm là chữ cái hoặc dấu đóng ngoặc, nháy, phần trăm, và sau số chú thích là chữ hoa. Vì vậy «p < 0.05 In», «P<.001 Among», «approx.5 mg daily» giữ nguyên. Chỗ cắt rộng bằng không nên không mất ký tự nào của bài.

**Đo lại sau khi vá, cùng 697 PDF:** 4.027 dòng hiệu số với `pypdf` 7.4.2, 4.021 dòng với 6.21.4. Còn ba nhóm trích mất hẳn: một do bản cũ đọc loạn mã, một do bản cũ viết rời «a pproach» nên bị nhận nhầm là mức GRADE A, một mất thật.

**Đã đo và không phải sửa:**
- Phép chọn đoạn của `kiem_ngu_nghia_api.chon_doan`: từ khoá của mục có mặt trong đoạn chọn 82,7 % ở bản cũ, 82,8 % ở bản mới (448 mục, 380 bài).
- `doi_chieu_con_so.py`: 104 con số chưa thấy trong nguồn ở cả hai bản (163 bảng). Cổng định danh PDF: 343/380 ở cả hai bản.

**Kiểm hồi quy.** `tools/test_doc_sau_tach_cau_chu_thich_20261227.py`, 15 phép thử; bảy đột biến đều làm phép thử đỏ đúng chỗ (trả về mẫu cũ, nới ký tự trước dấu chấm, bỏ nhánh dấu đóng ngoặc, không nhận dấu cách trong dãy số, không đòi chữ hoa, nuốt số chú thích, hàm không dùng mẫu mới).

**Mặt kém còn lại của `pypdf` 7.x.** Số chú thích và số mũ có lúc dính vào con số đứng trước («10⁵» thành «105»), một bài bị dính khoảng tin cậy trong bảng. Khi đó công cụ đối chiếu báo «không thấy», không cho qua nhầm.
