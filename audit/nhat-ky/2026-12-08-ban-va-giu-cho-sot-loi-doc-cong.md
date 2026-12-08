# 08/12/2026 — Bản vá chữ giữ chỗ (#677) sót lối đọc của cổng `verify_dashboard.py`

**Chuyện gì đã xảy ra.** PR #677 chặn chữ giữ chỗ ở `tools/doc_toan_van_co_nguoi.py`: ba lối ghi và ba lối đọc sổ của chính
công cụ này. Sau khi gộp, lúc dựng bản nối tiếp dashboard nhiễm khuẩn, phiên Claude thấy cổng đọc sổ
`trinh_duyet/bac-si-da-doc.jsonl` bằng hàm riêng. Cổng ở đây là `verify_dashboard._bac_si_da_doc_kho`, có 4 bản đồng bộ byte;
`co_toan_van_trong_kho` và `cach_ly_upw_khong_giay_phep.py` dùng lại hàm này. Hệ quả: cổng vẫn tính 40905426 là «đã đọc toàn
văn» nhờ dòng `"ghi_chu": "<kết luận của bác sĩ>"`.

Còn ba chỗ sót nữa:
- `bang_chung_nguon_chinh_thuc` (dòng `nguon` của cùng sổ).
- `doc_sau_toan_van._bac_si_da_doc` (hàm đọc thứ ba).
- Lối ghi thứ hai `doc_nguon_chinh_thuc.py bac-si-da-doc --ghi-chu`, chỉ kiểm ≥ 10 ký tự.

**Nguyên nhân gốc.** Lần vá đầu tìm lối đọc theo TÊN HÀM trong một tệp, không tìm theo TÊN TỆP SỔ trên toàn repo. Một sổ có
nhiều bên đọc thì vá một bên chưa phải là vá.

**Cách vá.**
- `verify_dashboard.py` thêm `la_chu_giu_cho()`, cùng khuôn với `doc_toan_van_co_nguoi._GIU_CHO`. Có test chốt hai bộ khuôn
  bằng nhau để không trôi lệch.
- Hai lối đọc của cổng bỏ dòng `ghi_chu` còn chữ giữ chỗ. Dòng khuôn cũ không có `ghi_chu` vẫn được tính.
- `doc_sau_toan_van` đọc sổ qua cổng (một nguồn sự thật).
- `doc_nguon_chinh_thuc.bac_si_da_doc` từ chối chữ giữ chỗ.
- Agent `cap-nhat-guideline` và tầng 2 `chung-cu-chi-tiet.md` §6.2 được dạy luật này.

**Kiểm.**
- 4 ca mới trong `tools/test_ghi_chu_giu_cho_20261208.py` (tổng 25). 392 test của các bộ đụng sổ và cổng toàn văn đều đạt.
  Chốt BH161 đạt.
- Đột biến, mỗi lần đều đỏ đúng test:
  - Bỏ chặn lối đọc PMID của cổng ⇒ 2 đỏ.
  - Bỏ chặn dòng `nguon` ⇒ 1 đỏ.
  - `doc_sau` đọc riêng như cũ ⇒ 1 đỏ.
  - Bỏ chặn lối ghi `doc_nguon` ⇒ 1 đỏ.
  - Phục hồi ⇒ xanh.

**Luật.** Vá dữ liệu vào một sổ thì `grep -rn "<tên-tệp-sổ>"` toàn repo (gồm bản vendor `sync/skills/*/tools/`) và vá MỌI bên
đọc lẫn ghi trong cùng PR.
