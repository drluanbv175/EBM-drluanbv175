# Gói quyết định — Hàng chờ bản nối tiếp 87 phiếu và trần token

> Mã thẩm quyền: **TQ-08** (trần chi tiêu: token phiên / Claude API). Đối tượng: `state/hang-cho-ban-noi-tiep.json`
> (sha256 `c2569813…ffde5247`, sinh 15/12/2026) — phần trình duyệt gắn băm danh sách nhóm A
> `eebf8a99…940a9380` (33 chủ đề + PMID ứng viên). Đối tượng đổi ⇒ gói hết hiệu lực, máy lập lại.
> Bản nối tiếp chỉ nối `effectText` / `gradeSource` / `references`; KHÔNG đổi `decision` hay `gradeLevel` (TQ-04 giữ nguyên).
> Cần bác sĩ kiểm chứng.

## 1. Câu hỏi
Duyệt dựng bản nối tiếp cho những phiếu nào trong 87 phiếu hàng chờ, và đặt trần token bao nhiêu?

## 2. Căn cứ
- **Hàng chờ** (`tools/hang_cho_ban_noi_tiep.py --ghi`, 15/12 16:04): 87 phiếu `CHO_BAC_SI_DUYET`. Mỗi phiếu là một chủ đề có
  khoảng trống chứng cứ mà máy đã thấy tổng quan hệ thống / phân tích gộp / guideline MỚI HƠN nguồn đang dùng, rút bài ✓
  (tra 13/12). 121 ứng viên đã phân xử trước đó bị loại khỏi phiếu (sổ `state/ung-vien-khoang-trong-da-xem.json`).
- **Lời dặn bác sĩ còn hiệu lực:** «Làm lần lượt ở đây» (chỉ token phiên, 0 USD API); EndNote/Obsidian «Chỉ khi có bản nối
  tiếp»; API chỉ khi công cụ khác không làm được.
- **Hiệu suất đã đo:** 13/12 đọc 6 phiếu / 7 ứng viên thì phần lớn là ứng viên giả. 14/12 phân xử 98 cặp → 37 PMID dùng được
  (≈ 38 %) → 29 bản nối tiếp, `verify_dashboard` PASS 29/29, bộ năm 29/29.
- **Token đo THẬT lượt 14/12** (phiên `7f62018c`, cộng `usage` các lượt gọi trong khung 13:03–13:58 · 14:01–14:20 · 17:17–17:27
  UTC; 198 lượt gọi):

  | Thành phần | Triệu token |
  |---|---|
  | Đọc lại bộ đệm | 58,05 |
  | Ghi bộ đệm | 0,94 |
  | Ra | 0,17 |
  | Vào (không đệm) | ≈ 0 |
  | **Tổng** | **≈ 59,2** |

  Quy ra: ≈ **0,60 triệu token / cặp** · ≈ 1,6 triệu / chủ đề có bài. Nếu tính theo giá API Opus 5.5 (vào 4, ra 20 USD / triệu
  — đơn giá suy từ sổ chi thật; đọc đệm 0,4, ghi đệm 5 USD / triệu — giả định theo tỉ lệ giá đệm chuẩn) thì ≈ 31 USD, tức
  ≈ 0,32 USD / cặp.
  Giới hạn của số đo: khung giờ có lẫn phần EndNote (14:01–14:20, 7,7 triệu); phiên lúc đó đã dài (trung bình ≈ 293 nghìn token
  ngữ cảnh mỗi lượt gọi) nên con số nghiêng cao — phiên mới ngữ cảnh nhỏ hơn sẽ tốn ít hơn.
- **Ước tính sẵn có của repo** (`UOC_TINH_NOI_TIEP` = 0,5–0,8 triệu / chủ đề, không ghi ngày đo) thấp hơn số đo thật ≈ 2 lần;
  gói này dùng số đo thật.

## 3. Số đo
| Nhóm | Phiếu | Khoảng trống | Lượt ứng viên | Toàn văn trong kho | Không quyền đọc | Chưa có toàn văn |
|---|---|---|---|---|---|---|
| **A — đủ toàn văn** | 33 | 119 | 238 | 171 | 67 | 0 |
| B — một phần | 49 | 267 | 646 | 347 | 157 | 142 |
| C — chưa có | 5 | 5 | 5 | 0 | 3 | 2 |
| **Tổng** | **87** | **391** | **889** | 518 | 227 | 144 |

- 797 PMID duy nhất: kho 466 · không quyền 205 · chưa 126. Theo loại: phân tích gộp 606 · tổng quan hệ thống 229 · guideline 174.
- Nhóm A đứng đầu: Lupus SLE (8 khoảng trống, 17 bài kho) · Đau cân cơ (13, 16) · IBS (7, 12) · PAD (6, 9) · CRPS (9, 9).
  Danh sách đủ 33 chủ đề + PMID: `audit/GOI-QUYET-DINH-BAN-NOI-TIEP-87-PHIEU_20261215_nhom-A.txt` (băm nội dung = băm ở đầu gói).
- **Hàng chờ làn Chrome** (đo 15/12 16:04) — nguồn toàn văn còn thiếu của nhóm B/C:
  - Khoảng trống: 123 bài / 44 chủ đề.
    - Elsevier 95: ScienceDirect hiện «Are you a robot?» ⇒ bác sĩ bấm (TQ-10).
    - Cochrane 7: chờ phiên sau.
    - CMA 3: không kết nối được.
    - Còn lại là NXB cấm AI hoặc chưa rõ điều khoản.
  - Dashboard: 14 bài (AUA 13 cấm AI, Europe PMC 1).

## 4. Lựa chọn
| | Phạm vi | Trần đề xuất | Chi USD |
|---|---|---|---|
| **A (khuyến nghị)** | Nhóm A — 33 phiếu, 171 cặp có toàn văn; 67 cặp không quyền chỉ ghi, không làm căn cứ | **120 triệu token phiên** (ước 103 triệu + 15 %) | 0 |
| B | Nhóm A + B — 82 phiếu, 518 cặp có toàn văn | 370 triệu token phiên (ước 310 triệu + 20 %) | 0 |
| C | Hoãn: giữ nguyên 87 phiếu, chờ làn Chrome lấp toàn văn nhóm B rồi trình lại | — | 0 |
| D | Không làm: đóng hàng chờ, khoảng trống giữ nguyên | — | 0 |
| E | Chạy qua Claude API: phải xây đường API trước, rồi thí điểm 3–5 chủ đề | Trần USD do bác sĩ đặt | Thí điểm 10–20 USD; cả 87 phiếu 100–200 USD (gọn) đến ≈ 330 USD (đọc sâu); quy theo số đo thật 518 cặp × 0,32 ≈ 165 USD |

## 5. Khuyến nghị và lý do
**Chọn A.**
- Nhóm A có toàn văn cho mọi ứng viên, nên mỗi bản nối tiếp làm xong là trọn vẹn, không phải làm lại.
- Đúng lời dặn «Làm lần lượt ở đây» và 0 USD API.
- Trần 120 triệu token dựa trên số đo thật 14/12, không dựa ước tính cũ.

**Không chọn B** vì 142 lượt nhóm B chưa có toàn văn:
- Bản nối tiếp làm bây giờ không dùng được các bài đó làm căn cứ «áp dụng».
- Khi làn Chrome lấy được toàn văn, phải dựng lại bản nối tiếp, tốn token hai lần.

**Không chọn E:** công cụ hiện có làm được việc này mà không tốn tiền.

## 6. Hệ quả
- **A:**
  - Kỳ vọng ≈ 65 PMID dùng được (38 % × 171) và tối đa 33 bản nối tiếp `_YYYYMMDD`.
  - Mỗi bản qua đủ dây chuyền: rút bài → `verify_dashboard` → bộ năm `xuat_goi_cap_nhat.py` → EndNote + Obsidian.
  - Bài mới hơn có thể ngược chiều khuyến cáo đang dùng. Khi đó máy chỉ đặt cạnh hai bản, không đổi `decision`, và trình riêng
    gói TQ-04.
  - Tốn hạn mức phiên Claude Code. Máy chia lô 8–10 phiếu, đo token sau mỗi lô, chạm 80 % trần thì dừng và báo.
  - Các việc khác của phiên sẽ chậm lại trong lúc chạy.
- **B:** phủ thêm 49 chủ đề, nhưng cả 49 phiếu đều còn bài chưa có toàn văn (142/646 lượt ≈ 22 %), nên các bản nối tiếp này sẽ
  phải dựng lại khi toàn văn về.
- **C, D:** 391 khoảng trống vẫn mở; phiếu tiếp tục hiện trong hòm việc. Rút bài tra ngày 13/12 sẽ cũ dần, nên máy tra lại
  trước khi dùng.
- **E:** thêm việc xây đường API và chi tiền thật. Kết quả vẫn phải qua cùng cổng.

## 7. Đảo ngược · chi phí
- Bản nối tiếp là tệp mới; bản cũ giữ nguyên trong chuỗi nối tiếp. Muốn bỏ thì gỡ bản mới, dashboard trước đó vẫn còn.
- Sổ đã xem ghi đè được.
- Bài đã nạp EndNote chỉ gỡ được bằng thao tác thùng rác do bác sĩ bấm.
- Token đã dùng không hoàn lại. A tốn ≈ 103 triệu token phiên, tối đa 120 triệu theo trần.

## 8. Hạn · lệnh ghi
**Hạn:** không có hạn cứng. Gói hết hiệu lực khi danh sách nhóm A đổi băm (`eebf8a99…`), ví dụ khi `--ghi` sinh lại hàng chờ
sau một lượt làn Chrome hay lượt tháng.

**Lời duyệt** (bác sĩ gõ trong chat), ví dụ: «Bản nối tiếp duyệt A, trần 120 triệu token». Có thể đổi số trần hoặc chọn B/C/D/E.

**Máy ghi** (chỉ từ lời bác sĩ, chép nguyên văn) vào `state/hang-cho-ban-noi-tiep.json`:
- `tran_ngan_sach` = «120 triệu token phiên · 0 USD API · nhóm A (33 phiếu)».
- `tran_ngan_sach_trang_thai` = «bác sĩ đã đặt <ngày giờ> — "<nguyên văn>"».
- Mỗi phiếu nhóm A nhận `quyet_dinh_bac_si` = {nguyên văn, thời điểm, băm gói}.
- `gop_voi_cu()` giữ các trường này qua mỗi lần `--ghi`. Phiếu ngoài phạm vi duyệt vẫn ở `CHO_BAC_SI_DUYET`.

**Sau đó:** chạy lần lượt theo skill `cap-nhat-chung-cu-y-khoa`, Cổng A/B nguyên vẹn, rồi báo số đo token thật sau mỗi lô.

Cần bác sĩ kiểm chứng.
