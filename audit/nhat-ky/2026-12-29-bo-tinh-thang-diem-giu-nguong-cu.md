# 29/12/2026 — Thẻ đã duyệt đổi điểm cắt mà bộ tính thang điểm vẫn giữ ngưỡng cũ (BH218)

**Chuyện gì.** Thẻ EVID-2026-0080 bác sĩ duyệt theo GOLD 2027 xếp COPD vào nhóm E từ MỘT đợt cấp trung bình hoặc nặng trong 12 tháng. Bộ tính `gold-abe`, thứ agent bắt buộc phải gọi, vẫn xếp từ hai đợt, nên người có đúng một đợt cấp trung bình ra nhóm A và được gợi ý một thuốc giãn phế quản.

**Rà tiếp 37 thang** của sổ `app/clinical_scores/verified.py` với 1.644 thẻ «áp dụng», đo ngày 29/12/2026, thấy thêm bốn chỗ:

| Thang | Bộ tính, sổ cũ | Thẻ đã duyệt |
|---|---|---|
| Nguy cơ tim mạch 10 năm | Pooled Cohort Equations, 5 / 7,5 / 20% | PREVENT, 3 / 5 / 10% (thẻ 5076, 5083, 5556) |
| Chuyển khám thận (KDIGO) | mọi G3b đến G5 hoặc A3 | mức lọc dưới 30, albumin niệu từ 300 mg/g kèm đái máu, trên 700 mg/g… (thẻ 5513) |
| FIB-4 đúng 2,0 ở người trên 65 tuổi | nguy cơ thấp | làm bước hai (thẻ 4045, 4763, 4764) |
| APRI đúng 1,0 | gợi ý xơ hoá đáng kể | gợi ý xơ gan (thẻ 5317) |

**Nguyên nhân gốc.** Thẻ nằm ngoài git (OneDrive), bộ tính nằm trong git của repo y khoa. Không bài kiểm nào của CI thấy cả hai, và không bước nào của dây chuyền nạp thẻ hỏi «thang nào phải đổi theo». Tên nhóm cũng bị mượn làm ngưỡng cho việc khác: hai agent dùng «nhóm E» làm dấu hiệu chuyển sang chăm sóc giảm nhẹ, nên GOLD hạ ngưỡng nhóm E thì ngưỡng ấy tự trượt theo mà không ai định vậy.

**Đã sửa.**
- Repo y khoa: năm chỗ của bộ tính và sổ theo thẻ; thêm `tools/doi_chieu_thang_diem_the.py` so bộ tính, sổ và thẻ bằng cách gọi hàm thật rồi đọc điểm mà nhãn đổi.
- Repo này: chốt BH218 chạy phép so đó trên thẻ thật mỗi lần bộ chốt chạy; hai agent `theo-doi-benh-man`, `cham-soc-giam-nhe` và hai tham chiếu của skill `kham-ngoai-tru-ebm` giữ nguyên con số (từ hai đợt trung bình hoặc một lần nhập viện), bỏ chữ «nhóm E».
- Agent `thang-diem-nguy-co`, `cap-nhat-guideline` được dạy chạy phép so khi thẻ hay hướng dẫn đổi điểm cắt.

**Thẩm quyền.** Đổi điểm cắt là nội dung lâm sàng: hai PR chỉ gộp khi bác sĩ duyệt. Không thẻ, mức chứng cứ hay quyết định nào bị đổi.

**Kiểm.** Phép so chạy trên bộ tính cũ ra mã 1 và nêu đúng mã thẻ, trên bản mới ra mã 0. 19 phép phá công cụ so và 11 phép phá BH218 đều bị bài kiểm bắt. Bài kiểm: `tests/test_thang_diem_khop_the_20261229.py`, `tests/test_doi_chieu_thang_diem_the_20261229.py` (repo y khoa), `tools/test_chot_bh218_diem_cat_theo_the_20261229.py`.

**Giới hạn.** Phép so chỉ thấy con số đứng cạnh tên thang trong cùng một câu, không so việc phải làm ở mỗi mức. 15 điểm cắt chưa có thẻ «áp dụng» nào ghi (PHQ-9, CURB-65, HAS-BLED…), nên với chúng chưa có gì để so.

**Bài học.** Một ngưỡng có hai nơi giữ thì phải có một phép so chạy ở nơi thấy được cả hai. Đừng mượn tên nhóm của một bảng phân loại làm ngưỡng cho việc khác: ghi thẳng con số.
