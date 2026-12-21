# GÓI QUYẾT ĐỊNH — Đóng vòng LH-01 tính từ lần KHOÁ lọt lỗi, không từ lần mở · 20/12/2026

> **Thẩm quyền:** TQ-11 (sửa luật đã duyệt: Q1-D, 14/12/2026). Gói theo NTD-03, đủ 8 thành phần.
>
> **Máy đã xong phần của mình:**
> - mã + 23 test mới;
> - 65/65 đột biến bị bắt;
> - đo trước/sau trên bản chép dữ liệu thật của hai đề tài;
> - mô phỏng lần mở CAPA G0 N5.
>
> **Máy KHÔNG:** mở hay khoá cổng nào; sửa sổ khoá, vết, CAPA hay sổ cái; ghi vào cây OneDrive nào; đẩy nhánh. Cần bác sĩ kiểm chứng.
>
> Gói này nằm ở thư mục ghi chú chung, ngoài OneDrive. Khi OneDrive xanh lại, phiên điều phối chép gói vào `audit/` của repo gốc.

## 1. Câu hỏi

Bác sĩ có cho đổi luật đóng vòng Q1-D cho riêng mã **LH-01** («khoá khi chuẩn của khâu chưa đạt hoặc chưa đo») không?

| | Luật đã duyệt 14/12 | Đề xuất |
|---|---|---|
| Biện pháp được tính là «sau lỗi» khi hiệu lực sau... | **lần MỞ khoá** | **lần KHOÁ đã cho nội dung lỗi lọt qua** (lần ghi khoá cuối của khâu trong vết) |

Các mã khác (LH-02, LH-03, LH-04, LH-05) giữ nguyên luật cũ.

## 2. Căn cứ

### Luật đang áp và chỉ thị gốc

**Luật đang áp.** Gói Q1-D (`audit/GOI-QUYET-DINH-LOI-RA-KHOA_20261214.md`, TQ-11). Bác sĩ duyệt nguyên văn: «duyệt Q1, Q3, Q4, Q5 và lịch hãy bỏ vấn đề thời gian ra cho tôi». Phương án D viết:
- «Lần mở do lỗi hệ thống 🔴 cho tới khi cơ chế của nó có biện pháp hiệu lực SAU lần mở;
- biện pháp đã hiệu lực mà lỗi vẫn xảy ra ⇒ 🔴 tới khi tăng cường…»

**Chỉ thị gốc 03/12.** Lỗi hệ thống được định nghĩa là «mở khoá để sửa điều hệ lẽ ra phải bắt TRƯỚC khi khoá». Với LH-01, lỗi xảy ra **lúc hệ ghi khoá** nội dung chưa đạt. Lần mở chỉ là lúc lỗi được phát hiện.

### Vì sao «SAU lần mở» cho đỏ giả

Một biện pháp chỉ có thể «hỏng» với lỗi xảy ra **khi nó đang hiệu lực**.

Ca cụ thể:
1. Luật N5 (mốc `2026-12-20T00:28:56Z`) chính là biện pháp đã PHÁT HIỆN 3 nhãn sai trong hai bảng G0:
   - bảng G0 C1a v8, khoá `2026-12-16T13:21:22Z` (vết #137);
   - bảng G0 BTM v5, khoá `2026-12-16T10:16:29Z` (vết #135).
2. Cả hai lần khoá đó xảy ra 3–4 ngày TRƯỚC khi N5 tồn tại.
3. Khi CAPA mở G0 để sửa, luật hiện hành thấy N5 có trước lần mở, nên báo «biện pháp đã hiệu lực mà vẫn xảy ra ⇒ 🔴».
4. Lối ra duy nhất luật cũ chừa là THÊM một mốc tăng cường SAU lần mở. Nhưng không có biện pháp mới thật nào để thêm: biện pháp đúng (N5) đã có. Thêm mốc giả để hết đỏ là tạo dấu vết giả (cấm).

### Đo trên bản chép dữ liệu thật

**Nguồn dữ liệu:** bản chép `qms` hai đề tài, sha256 khớp thư mục OneDrive giữ lại 09:45. Chỉ đọc.

**A. Toàn bộ lịch sử: 33 lần mở của hai đề tài (25 sau mốc 03/12, 8 trước mốc).**

| | Mã cũ (HEAD 465ffa70) | Mã nhánh |
|---|---|---|
| Kết luận | KET DAT | KET DAT |
| Vòng đã đóng | 17 | 17 |
| 🔴 | 0 | 0 |
| Chỉ tiêu gốc 03/12 | «17 — KHÔNG đạt» | «17 — KHÔNG đạt» (không đổi) |

- Không lần mở cũ nào đổi kết luận.
- Không lần mở đỏ nào thành xanh (trước đó cũng không có lần đỏ).
- Chỉ 4 lần mở đổi mốc được ghi công: BTM vết #130/#131 và C1a vết #120/#121, mở `2026-12-16T06:57Z`, khoá trước đó `2026-12-15T07:08–07:10Z`.

| | Mã cũ | Mã nhánh |
|---|---|---|
| Mốc «trước» | 15/12 21:52:52 | 14/12 14:26:53 |
| Mốc «sau» | 16/12 08:56:12 (#677) | 15/12 21:52:52 |

Cả 4 lần vẫn đóng vòng.

**B. Mô phỏng lần mở CAPA G0 N5.** Nối MO_KHOA LH-01 lúc `2026-12-20T10:00:00Z` cho C1a G0 v8 và BTM G0 v5 vào bản chép.

| | Mã cũ | Mã nhánh |
|---|---|---|
| Kết luận | **KHONG_DAT** (🔴 giả) | **DAT** |
| Mốc «trước» | [N5] | [#677 16/12 08:56:12] |
| Mốc «sau» | [] | [N5] |
| Chỉ tiêu gốc | 19 — KHÔNG đạt | 19 — KHÔNG đạt |

- Thông điệp mã cũ: «…đã hiệu lực từ 2026-12-20T00:28:56Z mà vẫn xảy ra: CHƯA hiệu lực — tăng cường biện pháp».
- Thông điệp mã nhánh: «lỗi LỌT KHOÁ lúc 2026-12-16T13:21:22Z (lần khoá #137)» (BTM: «…10:16:29Z (lần khoá #135)»), kèm «ĐÃ ĐÓNG VÒNG… sau lần khoá lọt lỗi».
- Ghi chú «TÁI DIỄN cùng loại» vẫn in.

### Vì sao chọn lần ghi khoá CUỐI trong vết

Chọn lần ghi khoá cuối trong vết, không chọn `khoa_luc` của phiên bản trong sổ. Sổ chỉ giữ giờ khoá ĐẦU của phiên bản, trong khi vết còn ghi các lần khoá lại và chấm sống lại sau đó. Mỗi lần đó cũng là một lần hệ cho nội dung qua chuẩn khoá.

Ví dụ: BTM G3 v2 trong sổ khoá 13/12, nhưng lần khoá cuối trong vết là 16/12. Nếu dùng giờ sổ, một biện pháp ra đời giữa 13/12 và 16/12 mà lần chấm 16/12 vẫn để lọt sẽ bị tính là «sau lỗi» ⇒ xanh giả. Dùng lần cuối trong vết thì lần chấm lại để lọt ⇒ 🔴 đúng.

### Mã nào vào tập «lọt khoá»

Chỉ LH-01 vào tập.

| Mã | Vì sao KHÔNG vào |
|---|---|
| LH-02 | ghi đè xảy ra SAU khoá |
| LH-03 | quyết định/thay đổi có thể đến SAU lần khoá |
| LH-05 | toàn văn có thể vào kho SAU lần khoá |
| LH-04 | mã hứng |

Với LH-02, LH-03, LH-05, dùng giờ khoá có thể cho xanh giả, nên các mã này giữ giờ mở. Khi có KHOA_BI_PHA xen giữa, không đọc được lần khoá, hoặc giờ khoá không trước giờ mở thì lùi về giờ mở (chặt hơn).

### Bằng chứng đây là đổi luật, không chỉ sửa lỗi đo

Năm test thời luật Q1-D mã hoá đúng tình huống «khoá trước mốc biện pháp, mở sau mốc ⇒ 🔴»:
- `test_so_khoa_nguyen_nhan_mo_20261203.py`:
  - `test_tai_dien_cung_co_che_tren_de_tai_khac_bao_do`
  - `test_khac_co_che_khong_tinh_tai_dien`
  - `test_mot_capa_mo_nhieu_khau_la_mot_lan_loi`
  - `test_cli_hieu_luc_ma_thoat_theo_ket_luan`
- `test_so_khoa_dong_vong_co_che_20261214.py::test_co_che_co_bien_phap_xay_ra_sau_moc_la_do`

Dưới luật mới, tình huống đó thành 🟢 ở `ket`; chỉ tiêu gốc vẫn đếm. Nhánh nháp giữ nguyên mọi assertion và chỉ thêm vào fixture một mốc LH-01 TRƯỚC lần khoá. Như vậy các test vẫn kiểm nhánh đỏ thật: biện pháp có từ trước khoá mà vẫn lọt.

### Kiểm chứng

| Kiểm | Kết quả |
|---|---|
| Test mới (`tests/test_so_khoa_gio_loi_lot_khoa_20261220.py`) | 23 ca |
| 73 tệp test dùng `so_khoa` | 2390 passed, 1 skipped |
| Đột biến | 65/65 bị bắt: 12 mới GLK-* + 53 cũ nhắm `so_khoa.py` hoặc hai tệp test đổi fixture |
| ruff | sạch |
| Quét bí mật/PII | 🟢 |

**Nhánh:** `fix/so-khoa-hieu-luc-khoa-luc-20261220`, worktree `~/.ebm-worktrees/yk-so-khoa-hieu-luc-20261220`. Một commit cục bộ 5d08cad4 (nền 465ffa70), CHƯA đẩy: chốt trước đẩy đòi mục TD, mà TD phải ghi vết ở cây chính OneDrive. Lưu ý thêm: pre-commit của yk gọi hook repo gốc trên cây OneDrive; lúc OneDrive đang dựng lại, hook treo (giữ `index.lock` của repo gốc) ⇒ chỉ commit tiếp khi OneDrive xanh.

## 3. Lựa chọn

| Mã | Lựa chọn |
|---|---|
| **A** | Duyệt: LH-01 đóng vòng tính từ lần ghi khoá cuối của khâu trong vết (lùi về giờ mở khi không đọc được). Mã khác giữ luật cũ. |
| **B** | Giữ nguyên văn Q1-D, chỉ sửa câu chữ thông điệp. Lần mở CAPA G0 N5 sẽ 🔴 «đã hiệu lực mà vẫn xảy ra». Lối ra hợp lệ duy nhất là một biện pháp tăng cường THẬT mới sau lần mở; hiện không có. |
| **C** | Lai, chặt hơn A: mốc nằm giữa lần khoá và lần mở chỉ đóng vòng khi lần mở mang bằng chứng máy rằng chính biện pháp đó phát hiện lỗi (trường `phat_hien_boi` trỏ đúng mốc + chốt trong sổ). Hệ phải xây thêm, PR nháp mới. |
| **H** | Hoãn: nhánh giữ cục bộ. Lần mở CAPA G0 N5, khi ghi, sẽ đỏ giả như B. |
| **K** | Không: bỏ nhánh. Luật Q1-D giữ nguyên văn. |

## 4. Khuyến nghị của hệ (ĐỀ XUẤT)

Hệ đề xuất **A**, vì bốn lý do:
1. **Đúng định nghĩa bác sĩ đặt 03/12.** Lỗi LH-01 là lỗi «lẽ ra phải bắt TRƯỚC khi khoá», nên thời điểm lỗi là lần khoá. Đánh giá biện pháp phải so với lúc lỗi xảy ra, theo ISO 9001 §10.2.1 d: xem lại hiệu lực của hành động khắc phục đối với lỗi xảy ra khi nó đang áp.
2. **Không làm xanh giả lịch sử.** Đo trên dữ liệu thật: 0 lần mở đổi kết luận, chỉ tiêu gốc không đổi.
3. **Bịt xanh giả kiểu mới.** Chọn lần khoá CUỐI trong vết, và mã LH-02/03/05 giữ giờ mở. 12 đột biến chứng: bỏ từng rào chắn đều làm test đỏ.
4. **Rủi ro còn lại không mới.** Một mốc LH-01 nằm giữa khoá và mở mà nhắm một khiếm khuyết con khác vẫn đóng vòng. Nhưng luật đã duyệt cũng vậy: bất kỳ mốc LH-01 nào sau lần mở đều đóng vòng, vì «cùng loại = cùng CƠ CHẾ», theo chỉ thị 03/12. Lần tái diễn kế tiếp sau mốc vẫn 🔴.

C chặt hơn, nhưng phải xây trường mới và đổi cách ghi mở khoá, trong khi không thay đổi kết quả của bất kỳ lần mở nào đã có.

## 5. Hệ quả

**Người tham gia: không đổi.** Thay đổi chỉ là cách đo hiệu lực biện pháp. Không chạm đề cương, dữ liệu, cổng hay sổ cái.

**A.**
- `so_khoa.py hieu-luc` không còn đỏ giả khi một biện pháp phát hiện lỗi của một lần khoá có trước nó.
- Lần mở CAPA G0 N5 sẽ ra 🟢 đóng vòng (ghi công N5), kèm «TÁI DIỄN».
- Chỉ tiêu gốc vẫn in số thật: 17 hôm nay; 19 sau lần mở N5.
- Năm test thời Q1-D đổi fixture; assertion giữ nguyên.
- Văn bản agent `dieu-phoi-nghien-cuu.md:649` («chỉ hết 🔴 khi… SAU lần mở») cần một PR cặp ở repo gốc.

**B / H.**
- Từ lần mở CAPA G0 N5: `hieu-luc` 🔴, Governor báo đỏ.
- Đỏ đó không có lối ra hợp lệ cho tới khi có một biện pháp LH-01 mới thật.
- Nếu một điều kiện khoá hệ thống đọc `hieu-luc`, khoá hệ thống cũng bị giữ. Hệ chưa đo điều này, nên không kết luận.

**C.** Như A về kết quả hôm nay. Thêm việc xây và kiểm `phat_hien_boi`; ca N5 cần ghi trường này lúc mở.

**K.** Như B, và nhánh bị bỏ.

## 6. Đảo ngược · chi phí

- **Đảo ngược được:** revert một PR, rồi `LOI_LOT_KHOA = frozenset()` trở lại đúng luật cũ. Đột biến GLK-TAP-RONG chứng luật cũ vẫn đo được. Không dữ liệu nào bị ghi đè; vết, sổ khoá và CAPA không đổi.
- **Chi phí:** 0 USD API. Phần còn lại chạy trong phiên Claude: ghi TD, đẩy, CI 40–90 phút, gộp.

## 7. Hạn

Không có hạn cứng; theo `feedback-bo-qua-han-quy-dinh-nghien-cuu`, không tính hạn nộp.

Ảnh hưởng thực tế bắt đầu lúc **lần mở CAPA G0 N5 được ghi vào vết**, vì phiên capa-g0-n5 chưa chạy. Nếu bác sĩ quyết trước lúc đó và chọn A, sẽ không có đỏ giả nào xuất hiện.

## 8. Lệnh ghi quyết định

Bác sĩ trả lời nguyên văn, ví dụ «Duyệt A».

**Phiên Claude kế tiếp, sau khi OneDrive xanh và cây chính có vết:**
1. Trong worktree `~/.ebm-worktrees/yk-so-khoa-hieu-luc-20261220`:
   - trong `tools/so_khoa.py`, khối chú thích «ĐÓNG VÒNG THEO CƠ CHẾ» (câu «…có hiệu lực SAU lần mở đó;») thêm ngoại lệ lọt khoá (`LOI_LOT_KHOA`, `gio_loi`) kèm «bác sĩ duyệt <ngày> nguyên văn «…»»;
   - `git fetch && git rebase origin/feat/r1-1-2-design-gap-remediation`.
2. Ghi TD bằng lệnh dưới (ghi một sự kiện vào vết hệ thống ở cây chính):
   `python3 tools/khoa_he_thong.py them-thay-doi --ly-do "TQ-11 sửa Q1-D: LH-01 đóng vòng tính từ lần khoá lọt lỗi — bác sĩ duyệt nguyên văn «…»" --tep tools/so_khoa.py --tep tests/test_so_khoa_gio_loi_lot_khoa_20261220.py --tep config/dot_bien/so-khoa-gio-loi-lot-khoa-20261220.json --tep tests/test_so_khoa_nguyen_nhan_mo_20261203.py --tep tests/test_so_khoa_dong_vong_co_che_20261214.py --tep config/dot_bien_thoi_gian.json --can-cu commit:<băm HEAD>`
   Sau đó commit tệp TD.
3. Đẩy nhánh. Chốt trước đẩy phải xanh. Mở PR (không nháp).
4. CI xanh đúng commit ⇒ `gh pr merge <số> --merge --match-head-commit <sha>`.
5. Repo gốc, PR cặp:
   - sửa `.claude/agents/dieu-phoi-nghien-cuu.md` dòng 649, thêm ngoại lệ lọt khoá;
   - đồng bộ sang yk (`python3 tools/dong_bo_agent_y_khoa.py`);
   - chép gói này vào `audit/GOI-QUYET-DINH-GIO-LOI-LOT-KHOA-LH01_20261220.md` kèm mục «Quyết định đã ghi».
6. Đo lại `python3 tools/so_khoa.py hieu-luc` trên cây chính sau khi tua nhanh.

**Các lựa chọn khác:**
- **«C»:** hệ dựng `phat_hien_boi` trên nhánh này, bỏ nháp sau khi trình lại.
- **«B», «H» hay «K»:** nhánh giữ cục bộ (H) hoặc bỏ (B/K, gỡ worktree khi bác sĩ cho). Lý do ghi vào gói này.

## Quyết định đã ghi

- **20/12/2026 — bác sĩ trả lời nguyên văn «Duyệt A»** trong chat của phiên mẹ `local_b1739b34-d51c-4e41-b111-69688e7bec50`
  («Hệ thống nghiên cứu y khoa»). Phiên mẹ chuyển nguyên văn sang phiên thi công này.
- Nghĩa: chọn phương án A — LH-01 đóng vòng tính từ lần ghi khoá cuối của khâu trong vết, lùi về giờ mở khi không đọc
  được; LH-02/03/04/05 giữ luật cũ (Q1-D 14/12).
- Thi công theo mục 8, hai đợt:
  - **Đợt NGAY** (không cần OneDrive): ghi mục này; chú thích lời duyệt vào `tools/so_khoa.py`; rebase nhánh lên
    `origin/feat/r1-1-2-design-gap-remediation`; chạy lại test + đột biến. Commit chỉ khi pre-commit không treo trên
    hook repo gốc ở OneDrive.
  - **Đợt sau tin «THƯ MỤC SẴN SÀNG»:** TD `khoa_he_thong.py them-thay-doi` (lý do có nguyên văn «Duyệt A») → commit,
    đẩy, PR (không nháp) → CI xanh trọn ⇒ `gh pr merge <số> --merge --match-head-commit <sha>` → PR cặp repo gốc (dòng
    649 `dieu-phoi-nghien-cuu.md`, `dong_bo_agent_y_khoa.py`, chép gói vào `audit/`) → đo lại `so_khoa.py hieu-luc`.
- **21/12/2026 — thi công:** bác sĩ cho «Commit, push và gộp nhánh so_khoa Duyệt A». yk PR #727 (TD-20261221-v1-89);
  PR cặp repo gốc này sửa `.claude/agents/dieu-phoi-nghien-cuu.md` (ngoại lệ lọt khoá LH-01).
