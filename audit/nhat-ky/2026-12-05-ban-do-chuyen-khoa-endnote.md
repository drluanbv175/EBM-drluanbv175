# 05/12/2026 — Bản đồ chuyên khoa theo cây nhóm EndNote: ba cách nối «trực giác» là báo giả (khoảng trống phình 3,6 lần, 44 nhóm cũ hiện «chưa tổng hợp», bộ đầu tiên mất chỗ)

**Bối cảnh.** Bác sĩ yêu cầu, nguyên văn ngày 05/12/2026:

> «Với từng vấn đề ,từng chuyên khoa và từng vấn đề trong mỗi chuyên khoa trong Endnote hãy giúp tôi có một bản đồ kết nối,từ
> đó sẽ tìm được khoảng trống cho nghiên cứu và áp dụng cho thực hành lâm sàng,hãy giúp tôi vấn đề này thật tốt»

Lớp «Bản đồ vấn đề và khoảng trống» (PR #617) xếp theo chủ đề dashboard. Thư viện EndNote của bác sĩ lại xếp theo **bộ nhóm**
(Group Set = chuyên khoa) → **nhóm** (vấn đề). Chưa có trang nào đi theo cây đó.

## Đo trước khi dựng (05/12, thư viện thật, chỉ đọc bản sao)

- 11 bộ nhóm. Trong đó:
  - Tim mạch: 13 nhóm, 694 bài;
  - Thần Kinh: 13 nhóm, 796 bài;
  - Tâm thần: 14 nhóm, 386 bài;
  - Khớp: 9 nhóm, 420 bài;
  - Hô hấp: 6 nhóm, 336 bài;
  - các bộ còn lại.
- 85 nhóm có bài (1.949 bài) **không nằm trong bộ nào**, phần lớn là nhóm «EBM · …» do hệ tạo cho từng dashboard.
- 4.060 bản ghi thành viên, 3.644 có PMID.
- Bộ nhóm nằm ở bảng `misc` của `sdb.eni`, không ở bảng `groups`:
  - mã 17 = `<groupset>` (tên, các UUID nhóm);
  - mã 18 = `<setlist>` (thứ tự hiển thị).
- Nhóm khớp với bộ qua UUID trong `groups.spec`.

## Ba cách nối trực giác bị loại sau khi đo (bài học chính)

1. **Regex thứ tự bộ `<set[^>]*>`** khớp luôn thẻ bao `<sets>`, làm bộ đầu tiên «Tim mạch» mất chỗ và rơi xuống cuối.
   - Sửa thành `<set(?:\s[^>]*)?>`.
2. **Chủ đề nối với nhóm qua ≥ 2 nguồn chung kéo về MỌI khoảng trống của chủ đề.**
   - Đo: 3.992 liên kết khoảng trống–nhóm. Ví dụ nhóm Fibromyalgia chỉ chung 8 PMID với chủ đề viêm khớp dạng thấp – tâm thần kinh mà nhận cả 70 khoảng trống của chủ đề đó. Khớp 9 nhóm mà có 225 khoảng trống.
   - Luật mới: vấn đề con thuộc nhóm khi chủ đề được **gắn** với nhóm (phiếu tháng, ánh xạ do người khai), hoặc khi **nguồn của chính mục đó nằm trong nhóm**.
   - Còn 1.098 liên kết; Khớp còn 140.
3. **Phiếu tháng loại (c) bị coi là «chưa tổng hợp».**
   - 70 nhóm (c) gồm:
     - 44 nhóm «EBM · …» của bản dashboard **cũ**;
     - 19 nội dung thật chưa có dashboard;
     - 4 thư mục khung;
     - 3 đề tài nghiên cứu.
   - Ví dụ: nhóm «EBM · COPD … đối tượng đặc biệt» chung 22 nguồn với chủ đề COPD mà vẫn tô xám.
   - Nay đọc đúng phân loại phụ và ghi chú của phiếu. Chỉ tô xám «chưa nối» khi nhóm không có chủ đề **và** không có vấn đề con nào.
   - Sau sửa (đo lại 05/12 trên dữ liệu thật, 169 nhóm có bài): 13 nhóm không gắn và không chung ≥ 2 nguồn với chủ đề nào;
     5 nhóm trong đó vẫn có vấn đề con qua nguồn của chính mục, nên chỉ **8 nhóm thật sự chưa nối được**.
     Danh sách 8 nhóm này là khoảng trống tổng hợp cho thực hành. (Bản nháp đầu ghi «14» là số chưa đo lại — đã đính chính trước khi gộp.)

## Gợi ý chuyên khoa cho nhóm chưa xếp

- 69/85 nhóm chưa xếp có bản ghi chung với các nhóm đã xếp.
- Nhiều trường hợp chung 1–2 bài trong nhóm 40 bài là ngẫu nhiên (vd thiếu máu → «Lão Khoa» 1 bài).
- Luật gợi ý: ≥ 2 bài chung **và** ≥ 25% số bài của nhóm. Còn 45 nhóm được gợi ý, ví dụ:
  - «EBM · Bệnh mạch vành …» → Tim mạch (57/57);
  - «EBM · Bệnh lý mạch máu não …» → Thần Kinh (36/41).
- Chỉ là gợi ý. Máy không ghi vào EndNote; đồng ý thì bác sĩ kéo nhóm vào bộ nhóm.

## Cách vá

- `tools/cay_chuyen_khoa_endnote.py`: ảnh chụp chỉ đọc (qua `ban_sao_csdl`) vào `state/endnote-cay-chuyen-khoa.json`.
  - Không đọc được ⇒ `do_duoc: False`, không bao giờ trả cây rỗng.
  - `--ghi` mà lần này không đọc được ⇒ **giữ** ảnh chụp tốt lần trước.
  - `--kiem` < 1 giây.
  - Mục `VIEC_MAY` trong `tu_sua_chua` chụp lại ở nền khi thư viện đổi hoặc quá 7 ngày.
- `tools/obsidian_chuyen_khoa.py` (thuần, tất định) dựng:
  - trang `01 Chỉ mục/Bản đồ chuyên khoa EndNote`: sơ đồ liên chuyên khoa, bảng chuyên khoa, nhóm chưa có chủ đề, giao thoa liên chuyên khoa, chủ đề nối nhiều chuyên khoa;
  - mỗi chuyên khoa một trang trong `01 Chỉ mục/Chuyên khoa EndNote/`: sơ đồ chuyên khoa → từng vấn đề → giao thoa, nhóm gợi ý, khoảng trống ưu tiên, mục áp dụng được, chi tiết từng vấn đề và việc tiếp theo theo luật.
- `tools/xuat_obsidian.py`:
  - không có ảnh chụp ⇒ lớp TẮT;
  - `da_cu` so vân tay cây + phiếu tháng;
  - trang đầu có liên kết.

## Kiểm hồi quy

- `tools/test_obsidian_chuyen_khoa_20261205.py`: 32 test, SQLite trong bộ nhớ + `es` giả, không mở EndNote thật.
- Mỗi luật ở trên có ca riêng: `<sets>`; luật chặt (mục 555 không vào nhóm «EBM · cũ»); phân loại phụ (c); giao thoa loại cùng chuyên khoa và nhóm chưa xếp; ngưỡng gợi ý.
- Hai bộ nhóm trùng tên (hoặc bộ tên «Chưa xếp chuyên khoa») từng có thể ghi đè trang của nhau ⇒ nay mỗi chuyên khoa được gán tên trang duy nhất trong mô hình («… (2)»), có test.
- Đột biến 39/39 bị bắt, phục hồi xanh. Lượt đầu 2 đột biến sống, cả hai là lỗi PHÉP THỬ, đã sửa:
  - mẫu «nuốt `<sets>`» viết bằng `[^<]*` vẫn ra đúng; lỗi gốc là dạng `(.*?)` + `re.S`;
  - đồ gá không có tên nhóm chứa `|` ⇒ thêm test tên nhóm chứa đủ ký tự cú pháp Mermaid.
- `pytest tools/`: 7150 đạt, 45 bỏ qua, 0 đỏ. Sau bước rút gọn trang «chưa xếp»: 510 test exporter/Obsidian đạt.
- Vault THỬ ngoài OneDrive, dữ liệu thật: 13 trang, 12 sơ đồ hợp cú pháp, 0 liên kết `[[…]]` gãy.
  - Trang «Chưa xếp chuyên khoa» giảm từ 311 KB xuống 187 KB: nhóm đã có gợi ý chỉ còn một dòng trỏ sang trang chuyên khoa.

**Giới hạn còn lại:**
- Ánh xạ nhóm → dashboard («gắn») lấy từ phiếu tháng (người khai). Nhóm nội dung thật chưa khai chỉ nối «qua nguồn chung».
- Trang không chép tiêu đề/tóm tắt bài từ EndNote, chỉ dùng định danh và năm. Tiêu đề vấn đề con lấy từ dashboard đã qua cổng.
