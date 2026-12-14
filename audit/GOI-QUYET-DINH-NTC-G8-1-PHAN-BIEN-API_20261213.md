# GÓI QUYẾT ĐỊNH — Chữ nguyên tắc G8 theo quyết định «phản biện độc lập dùng Claude API» · 13/12/2026

> Thẩm quyền: **TQ-11** (sửa chữ nguyên tắc đã duyệt). Máy chưa ghi gì vào `config/nguyen_tac_cong.json`; tệp này là dự
> thảo. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Mã cổng G8 đã nhận bản nhận xét do lượt phản biện Claude API viết, kèm tệp nguồn gốc kiểm được (PR #641). Chữ nguyên tắc
đã duyệt NTC-G8-1 vẫn ghi «máy không sinh thay». Bác sĩ có duyệt sửa chữ nguyên tắc cho khớp quyết định không?

## 2. Căn cứ (đo 13/12/2026)

- Lời bác sĩ (13/12/2026, nguyên văn): «phản biện độc lập sẽ dùng API Claude ;PI và thống kê viên ký SAP (ICH E9)…»
- Chữ hiện hành của `config/nguyen_tac_cong.json` (khoá băm `BAM_DA_DUYET` 0ba92dd1…):
  - `cong.G8[0]` NTC-G8-1 «Phản biện thật và độc lập»: «Có bản nhận xét của người phản biện thật (máy không sinh thay);
    người ký G8 khác người ký cổng khác; phản biện khai COI, độc lập, việc dùng AI.»
  - `khung_cong.G8.toi_cao`: «Chỉ nộp bài sau phản biện độc lập thật, khi bài đạt chuẩn và không còn báo cáo chọn lọc
    kết cục.»
  - `khung_cong.G8.huong_hoan_thien[0]`: «Giữ đối chiếu băm A9 ↔ bản nhận xét phản biện thật; cập nhật khi COPE đổi
    hướng dẫn phản biện.»
- Mã sau #641:
  - `tools/phan_bien_doc_lap_api.py` cho hai người phản biện máy chạy độc lập trên hai mô hình khác nhau (A
    `claude-opus-5-5`, B `claude-sonnet-5-5`), sau đó có một lượt thẩm tra và phần tổng hợp tất định.
  - `tools/nguon_goc_phan_bien.py` ghi tệp `G8_PEER_REVIEW_PROVENANCE_<mã>.json` (băm bản thảo, băm bản nhận xét, mô
    hình, mã phản hồi).
  - G8-HUMAN-01/04 và G9-HUMAN-04 đọc tệp này. Chữ ký G8 vẫn dùng khoá vai phản biện của người.
- Mâu thuẫn hiện tại: mã chấp nhận bản nhận xét do máy viết, còn chữ nguyên tắc lại cấm điều đó. Sổ chấm nguyên tắc
  không bắt được chỗ lệch này vì chỉ kiểm mã tiêu chí, không đọc chữ.

## 3. Dự thảo chữ mới (chỉ đổi ba chuỗi, giữ nguyên mã, căn cứ, tiêu chí)

| Chỗ | Chữ mới đề xuất |
|---|---|
| NTC-G8-1 `ten` | Phản biện độc lập có nguồn gốc kiểm được |
| NTC-G8-1 `noi_dung` | Có bản nhận xét phản biện độc lập — của người phản biện thật, hoặc của lượt phản biện Claude API có tệp nguồn gốc kiểm được (≥ 2 người phản biện máy trên mô hình khác nhau + lượt thẩm tra; băm bản thảo và bản nhận xét khớp); máy KHÔNG ký thay — chữ ký G8 là của người; người ký G8 khác người ký cổng khác; phản biện khai COI, độc lập, việc dùng AI. |
| `khung_cong.G8.toi_cao` | Chỉ nộp bài sau phản biện độc lập có nguồn gốc kiểm được, khi bài đạt chuẩn và không còn báo cáo chọn lọc kết cục. |
| `khung_cong.G8.huong_hoan_thien[0]` | Giữ đối chiếu băm A9 ↔ bản nhận xét phản biện (người, hoặc lượt Claude API có tệp nguồn gốc); cập nhật khi COPE/ICMJE đổi hướng dẫn phản biện hoặc dùng AI. |

## 4. Lựa chọn

| Mã | Lựa chọn |
|---|---|
| **A** | Duyệt nguyên văn ba chuỗi ở §3. Máy sửa `nguyen_tac_cong.json`, tính lại `BAM_DA_DUYET`, ghi `them-thay-doi` khoá hệ thống, mở PR |
| **B** | Duyệt nhưng có sửa: bác sĩ ghi rõ dòng nào sửa thành gì |
| **C** | Hoãn: giữ chữ cũ. Mã vẫn nhận phản biện bằng API, nên chữ và mã tiếp tục lệch |
| **D** | Không làm: bỏ đường phản biện bằng API, gỡ phần đó khỏi #641 |

## 5. Khuyến nghị

**A.** Chữ mới chỉ ghi lại đúng quyết định bác sĩ đã nói và đúng những gì mã đang làm. Ranh giới «máy không ký» giữ
nguyên.

## 6. Hệ quả

- **A:** chữ, mã và gói ký G8 nói cùng một điều.
  - Việc dùng AI được khai ở G9 (G9-HUMAN-04 đọc tệp nguồn gốc).
  - Bản nhận xét bằng API là bình duyệt nội bộ trước khi nộp. Nó không thay phản biện của tạp chí.
- **C:** báo cáo hoàn thiện phải tiếp tục ghi «chữ NTC-G8-1 lệch mã».

## 7. Đảo ngược · chi phí

- Đảo ngược: một commit hoàn lại ba chuỗi và băm cũ 0ba92dd1….
- Chi phí: 0 USD. Gói này không gọi API. Mỗi lượt phản biện G8 bằng API vẫn phải duyệt chi phí riêng (TQ-08).

## 8. Hạn · lệnh ghi

- Hạn: trước lượt phản biện G8 bằng API đầu tiên của một đề tài thật.
- Lệnh ghi: chỉ thi hành khi có lời duyệt nguyên văn của bác sĩ trong chat, dạng «TQ-11 G8 duyệt A» hoặc «… duyệt B: …».
  Máy sửa chuỗi, tính lại băm bằng `python3 tools/nguyen_tac_cong.py` (test khoá chữ) và ghi lời duyệt vào sổ khoá
  nguyên tắc.

## 9. Cập nhật 14/12/2026 — đã thi hành phương án A

- Lời bác sĩ (nguyên văn, trong chat): «TQ-11 G8 duyệt A».
- Repo y khoa https://github.com/drluanbv175/medical-ebm-automation/pull/649: bốn chuỗi §3 nguyên văn; vết duyệt ở
  `duyet_anh_xa` (bản ghi thứ 13) và `duyet_khung` (thứ 3); `BAM_DA_DUYET` 855b5fa6…; YC-25 ghi `da_duyet`; mục kiểm
  soát thay đổi TD-20261214-v1-15.
- Repo gốc https://github.com/drluanbv175/EBM-drluanbv175/pull/768: dạy `dieu-phoi-g8` và `binh-duyet`.
- Đo: `nguyen_tac_cong.py kiem-phu` ✅ 62 nguyên tắc riêng, ⚪ 0; YC-25 🟢; 2005 test liên quan đạt.
- Hai PR chờ lời bác sĩ cho gộp.
