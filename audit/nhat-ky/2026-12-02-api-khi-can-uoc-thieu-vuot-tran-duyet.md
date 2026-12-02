# 02/12/2026 — `api_khi_can.py` ước thiếu chi phí, lượt có duyệt chi vượt trần bác sĩ nêu

**Sự cố.** Bác sĩ duyệt nguyên văn «Duyệt 6 việc, ≤ 0,90 USD (Recommended)» cho việc D (kiểm lại đề cương bằng Claude
API sau khi đề cương BTM/C1a đổi). Chạy khô ước 4 việc ≈ 0,60 USD. Lượt
`python3 tools/api_khi_can.py --chay --chi de_cuong --duyet "…"` chi thật (đọc ở đầu từng báo cáo, đo 02/12/2026 19:50):

| Việc | Chi phí thật |
|---|---|
| Phản biện máy BTM | 0,23 (Sonnet) + 0,10 (thẩm tra Opus) = 0,33 USD |
| Phản biện máy C1a | 0,31 + 0,15 = 0,46 USD |
| A12 BTM (Batch) | 0,32 USD |
| A12 C1a (Batch, đã nộp lúc đo, chưa xong) | lần trước 0,25 USD |

Tổng ≈ 1,36 USD, vượt trần 0,90 USD.

**Nguyên nhân gốc.**
1. Ước `de_cuong` là hằng `0.15 * len(c)`. Hằng này đặt khi phản biện máy chưa có lượt thẩm tra Opus và đề cương còn
   ngắn; nó không đọc chi phí thật mà chính công cụ y khoa ghi ở đầu mỗi báo cáo («≈ N USD»).
2. `--duyet` chỉ ghi NGUYÊN VĂN lời duyệt vào sổ; trần USD nêu trong lời duyệt không được đọc nên không thành rào.

**Vá tại nguồn** (`tools/api_khi_can.py`):
- `chi_phi_bao_cao()` cộng mọi «≈ N USD» ở 12 dòng ĐẦU báo cáo (lượt đọc + lượt thẩm tra), không cộng số trong thân báo cáo.
- `uoc_de_cuong_mot()` = max(lần trước × 1,2; sàn đo thật A12 0,35 · phản biện 0,50).
- Chạy khô in ước TỪNG việc.
- `tran_tu_loi_duyet()` đọc trần trong lời duyệt («≤ 0,90 USD», «tối đa 1 USD», «không quá $2», «trần 3 đô»; nêu nhiều
  trần ⇒ lấy trần chặt nhất).
- `chay_de_cuong(…, tran_usd=…)`: trước mỗi việc, nếu đã chi + ước việc kế > trần ⇒ DỪNG.
  - «Đã chi» = chi phí thật khi báo cáo vừa được ghi lại.
  - Lô Batch mới nộp hay công cụ lỗi ⇒ tính bằng ước, không bao giờ coi là miễn phí.
- Việc khác (quét chủ đề, CAFÉ-S) mà ước riêng đã vượt phần trần còn lại ⇒ không chạy, sổ ghi `vuot_tran`.
- Lời duyệt không nêu trần ⇒ hành vi cũ, không đổi.

Mô phỏng ca thật với trần 0,90: lượt dừng trước A12 C1a, tức chi ~0,65 USD thật và không vượt trần.

**Kiểm hồi quy.**
- `tools/test_api_khi_can_tran_duyet_20261202.py`: 22 test, đột biến 16/16 trên bản sao ngoài OneDrive.
- `tools/test_api_khi_can_20261118.py` và mọi test nhắc `api_khi_can`, hòm việc, tự đề xuất việc: 423 đạt.

**Bài học.** Ước chi phí để trình duyệt phải đọc chi phí THẬT đã ghi, không dùng hằng đặt tay. Trần nêu trong lời duyệt
là một rào, không chỉ là chữ ghi sổ.
