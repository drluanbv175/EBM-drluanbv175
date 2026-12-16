# GÓI QUYẾT ĐỊNH (Cổng B) — Nạp 16 thẻ còn thiếu của «Rối loạn tương tác não–ruột · vận động» vào sổ cái · 05/12/2026

> Lỗi bộ tách (BH187) làm 16/26 mục của `WebDashboard_EBM_VanDeCuThe_RoiLoanTuongTacNaoRuot_VanDong_20261129.html` vô hình với cổng
> và cầu nạp sổ cái. Máy đã sửa phần của mình (cổng luật 2c — PR drluanbv175/EBM-drluanbv175#624; dữ liệu đưa `id` lên đầu, nội dung
> trùng từng trường). Còn lại một việc ghi sổ cái — Cổng B, chỉ chạy sau lời duyệt của bác sĩ. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Có nạp 16 mục còn thiếu của chủ đề này vào sổ cái EBM_MASTER (thành thẻ chứng cứ, dùng cho tra điểm khám) không?

## 2. Căn cứ (đo 05/12/2026)

- Dashboard 26 mục; sổ cái hiện có **10** thẻ của chủ đề (những mục bộ tách cũ thấy).
- Lần đầu cổng thấy đủ 26 mục: `verify_dashboard.py --strict-sources --online` **PASS, 0 lỗi cứng**; 16 PMID khớp PubMed; 12/12 mục
  «Áp dụng» có bằng chứng đọc toàn văn; 4 mục «Áp dụng» GRADE thấp được miễn đúng luật quy phạm (khuyến cáo MẠNH có bằng chứng văn
  bản trong `gradeSource`). Cảnh báo còn lại: ITEM-06/10/19/26 thẩm định MỘT PHẦN (đã hiện trên bản đọc); cờ «Nghi PII» bắt chuỗi
  ngày (18/08/2026, 29/11/2026), không phải dữ liệu người bệnh.
- Sổ xác minh nguồn: 48/48 định danh có bản ghi còn hiệu lực; các nguồn đã lấy được bản ghi (Crossref · PubMed · Retraction Watch)
  không cho tín hiệu rút bài nào.
- **Xem trước trên BẢN SAO sổ cái** (`--hub` thư mục tạm; băm sổ thật trước = sau = 17b9231c6a0d5552): +16 thẻ mới · 10 trùng (bỏ
  qua) · **0 thẻ cũ bị đổi** · 11 thẻ mới cùng DOI/PMID với thẻ của chủ đề khác nhưng khác nội dung ⇒ không gộp (đúng luật) · tổng
  4.361 → 4.377.

### 16 mục sẽ thành thẻ

| Mục | Quyết định | GRADE | Thiết kế | PMID / DOI | Tiêu đề (rút gọn) |
|---|---|---|---|---|---|
| ITEM-02 | apply | vlow | Guideline (GRADE) | 35798375 / 10.1136/gutjnl-2022-327737 | Chẩn đoán DƯƠNG TÍNH khó tiêu chức năng và ngưỡng nội soi theo tuổi–nguy cơ (BSG 2022) |
| ITEM-04 | apply | high | Guideline (GRADE) | 35798375 / 10.1136/gutjnl-2022-327737 | Bậc 1 khó tiêu chức năng: «test-and-treat» H. pylori, rồi PPI liều thấp nhất hiệu quả nếu … |
| ITEM-05 | apply | mod | Guideline (GRADE) | 35798375 / 10.1136/gutjnl-2022-327737 | Bậc 2 khó tiêu chức năng: thuốc chống trầm cảm ba vòng LIỀU THẤP có chuẩn độ (BSG 2022) |
| ITEM-09 | apply | vlow | Guideline (GRADE) | 35798375 / 10.1136/gutjnl-2022-327737 | Khó tiêu chức năng NẶNG/kháng trị: nhóm đa chuyên ngành, TRÁNH opioid và phẫu thuật, sàng … |
| ITEM-11 | consider | mod | Guideline (UEG/ESNM, đồng thuận Delphi c | 39754724 / 10.1002/ueg2.12711 | Hội chứng nôn chu kỳ (CVS): xử trí theo pha — cắt cơn sớm ở pha tiền triệu, bù dịch trong … |
| ITEM-12 | apply | low | Guideline (UEG/ESNM, đồng thuận Delphi c | 39754724 / 10.1002/ueg2.12711 | Hội chứng nôn do cannabis: hỏi tiền sử cannabis ở MỌI ca nghi nôn chu kỳ; ngưng cannabis l… |
| ITEM-13 | apply | mod | Guideline (UEG/ESNM, đồng thuận Delphi c | 39754724 / 10.1002/ueg2.12711 | Hội chứng nhai lại: thở cơ hoành (± phản hồi sinh học) là điều trị HÀNG ĐẦU |
| ITEM-14 | consider | low | Guideline (UEG/ESNM, đồng thuận Delphi c | 39754724 / 10.1002/ueg2.12711 | Hội chứng buồn nôn–nôn mạn: các nhóm thuốc có chứng cứ THẤP — kháng H1, kháng 5-HT3, ba vò… |
| ITEM-15 | apply | mod | Guideline (GRADE) | 35926490 / 10.14309/ajg.0000000000001874 | Liệt dạ dày: KHÔNG chẩn đoán chỉ dựa triệu chứng — cần đo làm rỗng dạ dày chuẩn với bữa ăn… |
| ITEM-16 | apply | mod | Guideline (GRADE) | 35926490 / 10.14309/ajg.0000000000001874 | Liệt dạ dày (ACG 2022): KHÔNG dùng thuốc điều biến thần kinh trung ương, KHÔNG tiêm botuli… |
| ITEM-17 | apply | low | Guideline (GESA position statement, GRAD | 42235947 / 10.1111/jgh.70456 | Liệt dạ dày vô căn (GESA 2026): đánh giá DINH DƯỠNG cho mọi người, ưu tiên phục hồi đường … |
| ITEM-18 | consider | low | Guideline (GESA position statement, GRAD | 42235947 / 10.1111/jgh.70456 | Liệt dạ dày vô căn (GESA 2026): metoclopramide hoặc domperidone là thuốc đầu tay; thuốc đi… |
| ITEM-20 | apply | mod | Guideline (GRADE) | 37211380 / 10.1053/j.gastro.2023.03.214 | Táo bón mạn vô căn: PEG là thuốc nền; bisacodyl/natri picosulfat ngắn hạn hoặc cứu vãn (AG… |
| ITEM-21 | consider | mod | Guideline (GRADE) | 37211380 / 10.1053/j.gastro.2023.03.214 | Táo bón không đáp ứng thuốc không kê đơn: linaclotide, plecanatide, prucalopride (mạnh/tru… |
| ITEM-23 | consider | na | Consensus (Delphi, có chấm chất lượng ch | 42663077 / 10.5056/jnm26076 | Đồng thuận châu Á 2026 về táo bón mạn: lối sống trước, thuốc nhuận tràng thẩm thấu khởi đầ… |
| ITEM-24 | consider | na | Consensus (Delphi, có chấm chất lượng ch | 42663077 / 10.5056/jnm26076 | Táo bón kháng trị: đo áp lực hậu môn–trực tràng + test tống bóng là thăm dò đầu tiên; phản… |

## 3. Lựa chọn

| Mã | Lựa chọn | Hệ quả |
|---|---|---|
| **A** | Nạp cả 16 thẻ | Sổ cái đủ 26 thẻ của chủ đề; tra điểm khám thấy 16 khuyến cáo (khó tiêu chức năng BSG, nôn mạn UEG/ESNM, liệt dạ dày ACG/GESA, táo bón AGA–ACG/châu Á) |
| **B** | Chỉ nạp 10 mục «Áp dụng» (ITEM-02 04 05 09 12 13 15 16 17 20), bỏ 6 mục «Cân nhắc» | Ít thẻ hơn; mục «Cân nhắc» vẫn chỉ ở dashboard |
| **H** | Hoãn | Không rủi ro an toàn mới (dashboard và bản đọc đã đủ 26 mục); tra điểm khám vẫn thiếu 16 khuyến cáo |
| **K** | Không nạp | Như H, không hẹn lại |

## 4. Khuyến nghị của hệ

**A.** Toàn bộ 16 mục đã qua đủ luật của cổng trực tuyến, nguồn xác minh 48/48, xem trước trên bản sao cho thấy không đụng thẻ cũ.
Thẻ «Cân nhắc» vào sổ với đúng nhãn «Cân nhắc» — không thành khuyến cáo mạnh hơn.

## 5. Hệ quả · đảo ngược · chi phí · hạn

- **Đảo ngược:** công cụ nạp sao lưu sổ cái vào `EBM_MASTER/BACKUPS/` trước khi ghi; gỡ 16 thẻ = khôi phục bản sao lưu (cũng là việc
  Cổng B). **Chi phí:** 0 token (Python tất định). **Hạn:** không có hạn cứng.
- KHÔNG đổi `decision`/`gradeLevel` của mục nào; thẻ mang đúng nhãn của dashboard.

## 6. Lệnh ghi (máy chạy SAU KHI bác sĩ duyệt trong chat — ví dụ «duyệt nạp 16 thẻ não–ruột: A»)

Máy chạy lại xem trước trên bản sao ngay trước khi ghi (số liệu phải trùng mục 2), rồi:

```bash
cd EBM_MASTER && python3 tools/ingest_dashboard.py ../EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_RoiLoanTuongTacNaoRuot_VanDong_20261129.html
```

Lựa chọn B cần bản lọc mục trước khi nạp — máy dựng và trình lại nếu bác sĩ chọn B.

Cần bác sĩ kiểm chứng.
