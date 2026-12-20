# GÓI QUYẾT ĐỊNH — Hai luật chuẩn khoá chặn LH-01 và LH-03 trước khi khoá · 20/12/2026

> Thẩm quyền: **TQ-11** (nguyên tắc mới cho cổng) và **TQ-12** (gộp PR chạm luật cổng). Gói theo NTD-03, đủ 8 thành
> phần. Máy đã làm xong phần của mình: dựng chốt, viết test, chạy kiểm đột biến, đo tác động trên dữ liệu thật. Máy
> KHÔNG mở hay khoá cổng nào, KHÔNG sửa sổ khoá, CAPA, sổ cái hay xác nhận. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Bác sĩ có duyệt cho hai luật chuẩn khoá mới có hiệu lực không? Duyệt thì gộp PR yk #722 + gốc #840.

- Luật N5 (G0): nguồn ghi «liên quan trực tiếp» phải có câu neo quần thể là câu **tiêu chuẩn chọn/loại trừ**.
- Chốt lan quyết định (G0–G10): nội dung khoá không được còn câu trái một quyết định bác sĩ đã chốt cho mọi đề tài.

## 2. Căn cứ (đo 20/12/2026, lệnh đo lại ở cuối mục)

**Chỉ tiêu bác sĩ đặt 03/12/2026:** «0 lần mở khoá do lỗi hệ thống».

Đo `so_khoa.py hieu-luc` trên cây chính (HEAD 390ebcdf), kết quả 🔴 KHÔNG ĐẠT:
- sau mốc có 17 lần mở do lỗi hệ thống;
- 7 vòng chưa đóng:
  - 6 lần mở thuộc LH-01, cùng CAPA-20261216-01: G0/G1 của C1a lúc 06:57Z và 13:15Z, G0/G1 của BTM lúc 06:57Z;
  - 1 lần mở thuộc LH-03: BTM G3 lúc 19/12 02:30Z, CAPA-20261219-01.

**Nguyên nhân gốc LH-01.** Có hai lớp:
1. Các lần mở 06:57Z do chốt #677 gây ra; mốc biện pháp của #677 (08:56Z 16/12) bị rơi khi gộp xung đột.
2. Lần mở 13:15Z xảy ra vì bản ghi nguồn doi:10.51298/vmj.v540i1.10302 neo «cùng quần thể» bằng **câu mục tiêu**. Toàn văn của bài chỉ nhận người bệnh «có thực hiện ít nhất 1 chỉ định cận lâm sàng». Chốt #677 không kiểm câu neo thuộc loại câu nào.

**Nguyên nhân gốc LH-03.** Quyết định «không REDCap — nhập liệu cục bộ» (23/11/2026, commit 9f64298a) chỉ được ghi riêng cho từng đề tài. Hệ không có sổ quyết định máy đọc được và không có máy quét câu trái, nên câu «nhập vào một dự án REDCap riêng» nằm lại trong G3 BTM v1/v2.

**Phát lại trên bản lưu bất biến.** Hai luật mới đều chặn đúng các bản đã gây mở khoá:

| Bản lưu | Kết quả với luật mới |
|---|---|
| C1a G0 v7 (bản ghi cũ) | ⚪ N5, không khoá được |
| BTM G3 v2 | 🔴, 2 câu trái |
| BTM G3 v3 | 🟢 |
| BTM G1 v5 | 🔴, 2 câu trái «phương án B» |
| BTM G1 v6 | 🟢 |

**Kiểm chứng.**
- `tests/test_lh01_lh03_chot_truoc_khoa_20261220.py` đạt 52/52.
- Kiểm đột biến (`config/dot_bien/lh01-lh03-chot-truoc-khoa-20261220.json` + 7 đột biến mốc cũ + bộ nội dung G0) đều bị bắt. Kết quả chi tiết nằm ở mô tả PR yk.

**Đo tác động lên khoá hiện hành** (`dot_chuan.py tac-dong`, chỉ đọc):

| Đợt | Kết quả |
|---|---|
| DC-20261220-G0-N5 | C1a G0 v8 ⚪ (9 nguồn trực tiếp) và BTM G0 v5 ⚪ (2 nguồn): giữ khoá; việc của hệ là neo lại bản ghi nguồn, vốn nằm ngoài nội dung khoá |
| DC-20261220-QD-LAN | 6/6 khoá hiện hành 🟢; câu trái chỉ còn ở C1a G5, cổng chưa khoá |
| DC-20261216-G0-NOI-DUNG (đợt cũ) | vẫn 🟢 2/2; phép đo giữ đúng luật đã duyệt |

**Hiệu lực sau khi gộp.** Đo bằng mã của nhánh trên dữ liệu cây chính, kết quả 🟢 ĐẠT: 7 vòng đóng nhờ biện pháp tăng cường SAU lần mở. Chỉ tiêu gốc vẫn in «17 lần — KHÔNG đạt», vì đóng vòng không xoá những lần đã xảy ra.

Lệnh đo lại:
- `python3 tools/so_khoa.py hieu-luc`
- `python3 tools/dot_chuan.py tac-dong --dot DC-20261220-G0-N5`
- `python3 tools/dot_chuan.py tac-dong --dot DC-20261220-QD-LAN`
- `python3 tools/lan_quyet_dinh.py tac-dong`

## 3. Lựa chọn

| Mã | Lựa chọn |
|---|---|
| A | Duyệt cả hai luật: hai đợt chuyển sang «hieu_luc» từ ngày gộp; gộp PR yk + gốc |
| B | Chỉ duyệt chốt lan quyết định (LH-03); gỡ N5 khỏi PR, vòng LH-01 13:15Z vẫn mở |
| C | Chỉ duyệt N5 (LH-01); gỡ chốt lan quyết định, vòng LH-03 vẫn mở |
| H | Hoãn: PR giữ nháp; hiệu lực biện pháp khoá vẫn 🔴 |
| K | Không: đóng PR; tìm biện pháp khác |

## 4. Khuyến nghị của hệ (ĐỀ XUẤT)

Hệ đề xuất **A**, vì bốn lý do:
- Mỗi luật chặn đúng cơ chế đã gây mở khoá, và đã được chứng bằng phát lại trên bản lưu thật.
- Không luật nào mở khoá nào: N5 chỉ ra 🟢 hoặc ⚪; khoá ⚪ được giữ.
- Chốt lan quyết định cho 6/6 khoá 🟢.
- Sổ quyết định chỉ chứa hai quyết định có căn cứ nguyên văn của bác sĩ (23/11 và 19/12).

## 5. Hệ quả

**Người tham gia: không đổi.** Hai luật chỉ đọc nội dung đề cương, không chạm dữ liệu người bệnh hay quy trình nghiên cứu.

**A.**
- Từ ngày gộp, `so_khoa.py chup` từ chối khoá G0 khi còn nguồn «trực tiếp» thiếu câu neo tiêu chuẩn, và từ chối khoá mọi cổng còn câu trái quyết định.
- C1a và BTM giữ khoá G0. Khi cần khoá lại G0, hệ phải neo lại 9 + 2 bản ghi nguồn trước; máy làm được việc này, nhưng có thể lộ nhãn cần sửa.
- Hai nguồn có thể đổi nhãn «trực tiếp → gián tiếp» khi neo bằng tiêu chuẩn. Nếu nhãn đổi, CAPA mở G0 phiên bản mới là quyết định của bác sĩ:
  - doi:10.38148/jhds.0706skpt23-064 (chỉ «hệ dân sự»);
  - doi:10.34071/jmp.2026.5.914 (loại trừ bệnh thận mạn do nguyên nhân khác).
- C1a G5 phải sửa 3 câu nhắc REDCap trước khi khoá G5. Bộ sinh G5 đã sửa tại nguồn.

**B / C.** Một trong hai cơ chế vẫn không có chặn trước khi khoá; hiệu lực biện pháp khoá vẫn 🔴.

**H / K.** Lỗi cùng cơ chế có thể tái diễn ở lần khoá tới.

## 6. Đảo ngược · chi phí

- **Đảo ngược được:** revert PR, hoặc đặt đợt về «du_thao». Không có dữ liệu nào bị ghi đè.
- **Chi phí:** 0 USD API.
  - Neo lại 11 bản ghi nguồn chạy trong phiên Claude (đọc toàn văn có sẵn trong kho), không cần API.
  - Kiểm máy API trước khoá (B1, ≈ 0,25–0,3 USD/lượt) là gói chi riêng, KHÔNG nằm trong gói này.

## 7. Hạn

Không có hạn cứng; theo `feedback-bo-qua-han-quy-dinh-nghien-cuu`, không tính hạn nộp. Chừng nào chưa gộp, `so_khoa.py hieu-luc` còn 🔴 và lần khoá lại G0/G3 kế tiếp không có hai chốt này.

## 8. Lệnh ghi quyết định

Bác sĩ trả lời nguyên văn, ví dụ «Duyệt A». Phiên Claude kế tiếp làm bốn việc:
1. Chép nguyên văn lời duyệt vào trường `duyet` của hai đợt trong `config/dot_chuan_cong.json`.
2. Đổi `trang_thai` thành `"hieu_luc"` và đặt `hieu_luc` là ngày gộp.
3. Đẩy commit đó lên CÙNG PR yk #722.
4. Chờ CI xanh rồi bác sĩ gộp yk #722, sau đó gộp gốc #840 (agent, tài liệu).

Bác sĩ chọn «H» hay «K» thì PR giữ nháp hoặc đóng, và ghi lý do vào đây.

## Quyết định đã ghi

- **20/12/2026 — bác sĩ trả lời nguyên văn «Duyệt A»** (trong phiên Claude, sau khi nhận gói này).
- Đã ghi vào `config/dot_chuan_cong.json` (yk #722, commit 070412e5): hai đợt `DC-20261220-G0-N5` và
  `DC-20261220-QD-LAN` chuyển `trang_thai: "hieu_luc"`, `hieu_luc: "2026-12-20"`, trường `duyet` chép nguyên văn lời duyệt.
- Đo tác động sau khi chuyển hiệu lực (chỉ đọc): đợt N5 ⇒ C1a G0 v8 ⚪, BTM G0 v5 ⚪ (giữ khoá; việc hệ: neo lại bản ghi
  nguồn trước lần khoá lại); đợt lan quyết định ⇒ 6/6 khoá 🟢. Không mở/khoá cổng nào.
- Gộp theo lựa chọn A khi CI xanh trên đúng commit: yk #722 trước, gốc #840 sau.
