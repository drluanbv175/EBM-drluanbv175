# 04/12/2026 — Hồ sơ sau chấp thuận trích TT43 Điều 6 khoản 1 điểm a cho mọi đề tài (sai phạm vi)

**Phát hiện:** lượt rà nguồn chính thức của lớp quy chuẩn (Q5, 03/12/2026 — nhật ký
`2026-12-03-ba-lop-he-thong-kiem-chung-giam-sat-quy-chuan.md`, bài học 2). Việc sửa được tách thành tác vụ riêng; bác
sĩ cho làm trong phiên này (04/12/2026).

## Nguyên nhân gốc

`tools/ho_so_sau_chap_thuan.py` (repo y khoa, 22/11/2026) dựng đơn đề nghị thay đổi đề cương, báo cáo tiến độ và báo
cáo kết quả gửi Hội đồng Đạo đức, ghi «Căn cứ: Thông tư 43/2024/TT-BYT, Điều 6 khoản 1 điểm a; …» cho MỌI đề tài.
Văn bản gốc (vbpl.vn, đọc lại 04/12/2026): Điều 6 khoản 1 điểm a là nhiệm vụ Hội đồng cấp cơ sở thẩm định hồ sơ, thay
đổi đề cương, báo cáo kết quả «đối với nghiên cứu thử nghiệm lâm sàng thuốc, thử nghiệm lâm sàng thiết bị y tế và thử
nghiệm lâm sàng kỹ thuật mới, phương pháp mới … trước khi gửi Hội đồng đạo đức cấp quốc gia». Hai đề tài thật đều là
nghiên cứu cắt ngang quan sát, nên điều này không áp dụng cho chúng. Căn cứ đúng cho mọi đề tài đã có sẵn trong văn bản:
- Điều 7 khoản 1 điểm a: Hội đồng chấp thuận hoặc không chấp thuận bản sửa đổi, bổ sung đề cương và báo cáo kết quả.
- Điều 18 khoản 2–3.
- Điều 19 khoản 2–3: Phụ lục II, III.
- Điều 20 khoản 1: giám sát qua báo cáo tiến độ.
- Điều 6 khoản 1 điểm c.
- Phụ lục I mục 6.

Lúc viết công cụ, căn cứ được chọn theo từ khoá «thay đổi đề cương / báo cáo kết quả». Không ai đọc mệnh đề phạm vi ở
đầu điểm a. Cùng câu sai được chép sang `config/phan_cong_cong_cu.json` và agent `dao-duc-dang-ky`.

## Đã sửa (tại nguồn)

- **Repo y khoa:**
  - `CAN_CU`: căn cứ chung, không có Điều 6 khoản 1 điểm a.
  - `CAN_CU_THU_NGHIEM`: căn cứ chung cộng Điều 6 khoản 1 điểm a và Điều 8 khoản 2.
  - `pham_vi_thu_nghiem()` quyết bằng câu trả lời chủ nhiệm đã khai trong hồ sơ đăng ký:
    - Phụ lục 11 «Thử nghiệm lâm sàng» Có/Không là quyết.
    - Phụ lục 10 C4 Không thì không phải thử nghiệm lâm sàng.
    - Thiết kế quan sát hoặc tổng hợp thì không phải thử nghiệm lâm sàng.
    - Khai mâu thuẫn, hoặc rct/chẩn đoán/chưa chốt mà chưa khai, thì đưa vào dữ kiện cần nhập. Không đoán.
  - Dòng báo cáo và danh mục in phạm vi kèm lý do.
  - Sổ `config/lop_quy_chuan.json` (TT-43): thêm `7.1.a`, `ngay_ra_soat` 04/12, `luu_y_ap_dung` mới.
  - `config/phan_cong_cong_cu.json`.
  - Bản sao agent, manifest.
- **Repo gốc:** `.claude/agents/dao-duc-dang-ky.md` (nguồn).
- Chạy khô hai đề tài thật `hai-long-benh-nhan-C1a-BVQY175` và `btm-dtd2-ngoai-tru-BVQY175`: «Phạm vi Điều 6 khoản 1
  điểm a: không áp dụng (Phụ lục 11: «Thử nghiệm lâm sàng» Không)». Chưa có văn bản sau chấp thuận nào đã dựng ở
  `exports/*/ho_so_hdd/sau_chap_thuan`, nên không có văn bản cần dựng lại.

## Kiểm hồi quy

- `tests/test_ho_so_sau_chap_thuan_can_cu_tt43_20261204.py` (18 ca: hằng căn cứ, 14 tổ hợp phạm vi, ba luồng Word).
- Sổ đột biến thêm 6 mục `KC-TT43-D61A-*`, bắt được 6/6.
- Lớp quy chuẩn Q2/Q3/Q4/Q6 🟢.

**Giới hạn đo được:** mẫu nhận dạng Q3 của TT43 chỉ bắt điều khoản ĐẦU TIÊN sau «Thông tư 43/2024». Các điều tiếp
theo trong cùng chuỗi căn cứ (18.2.đ, 19.2, 20.1, 6.1.c, 8.2) chưa được Q3 đối chiếu với sổ. Việc mở rộng mẫu nhận
dạng được tách thành tác vụ riêng.

Cần bác sĩ kiểm chứng.
