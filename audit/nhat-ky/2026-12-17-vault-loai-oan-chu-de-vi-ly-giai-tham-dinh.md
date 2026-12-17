# 17/12/2026 — Vault Obsidian loại oan hai chủ đề thật vì lời lý giải thẩm định có chữ «placeholder»

**Hiện tượng.** Sau khi ghi 119 bản nối tiếp `_20261217` (thẩm định có cấu trúc do Claude API lập, `tools/hoan_thien_api.py`),
`tools/xuat_obsidian.py --ap-dung` báo «dashboard giả/mẫu (placeholder)» cho `WebDashboard_EBM_VanDeCuThe_CapCuuBanau_20261217.html`
và `WebDashboard_EBM_VanDeCuThe_DauCanCo_MyofascialPain_NgoaiTru_20261217.html` — hai bản trước (20261113, 20261215) vẫn xuất bình thường.

**Nguyên nhân gốc.** `la_mau_gia` quét chuỗi con trên TOÀN khối DATA. Lời lý giải AMSTAR-2 câu 2 (ITEM-15 của cả hai) nêu đúng sự thật về
bài gốc: số đăng ký PROSPERO in trong bài là placeholder «XXXX»/«CRDxxx». Trường `critical_appraisal` mô tả BÀI BÁO, không mô tả
dashboard — bộ nhận diện dashboard giả không được quét nó.

**Hiệu chỉnh + phòng tái diễn.** `TRUONG_MO_TA_BAI_GOC = ("critical_appraisal",)`: `la_mau_gia` bỏ trường này trước khi quét;
mọi trường khác (meta, summary, population, action…) vẫn quét như cũ. Test
`test_tham_dinh_bai_goc_noi_placeholder_khong_lam_dashboard_thanh_gia` (thật ⇒ False; cùng chữ ở summary hoặc population ⇒ True);
đột biến 2/2 bắt (bỏ loại trừ · loại trừ quá rộng). Cùng hàm được `trich_hieu_qua_tuyet_doi.py` và `hoan_thien_api.py` dùng để bỏ
dashboard giả — nay nhất quán.

**Bài học.** Bộ nhận diện theo chuỗi con phải giới hạn ở trường MÔ TẢ ĐỐI TƯỢNG cần nhận diện; trường trích/lý giải về tài liệu
nguồn có thể chứa đúng những chữ đó một cách hợp lệ.
