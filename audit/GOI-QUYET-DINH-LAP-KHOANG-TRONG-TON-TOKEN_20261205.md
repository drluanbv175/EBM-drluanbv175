# GÓI QUYẾT ĐỊNH — Lấp các khoảng trống TỐN TOKEN của «Dòng chảy chứng cứ» (K01 · K02 · K03 · K05 · K10 · K11 · K15) · 05/12/2026

> Sinh từ trang `01 Chỉ mục/Dòng chảy chứng cứ.md` (vault Obsidian). Máy CHƯA chi token nào cho việc lấp. Phạm vi đo trên
> dashboard HIỆN HÀNH bằng chính luật của `tools/obsidian_dong_chay.py`. Mọi chi phí dưới đây là ƯỚC TÍNH theo giả định
> token, CHƯA ĐO — con số thật chỉ có sau lượt thí điểm. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Có chi token để lấp các khoảng trống chỉ lấp được bằng đọc–thẩm định (agent/LLM) không; nếu có thì phạm vi nào, trần bao
nhiêu, theo đường nào (trong phiên Claude, MỘT agent một lúc — hay qua Claude API, có trần USD)?

## 2. Căn cứ (đo 05/12/2026 · 117 chủ đề hiện hành · 3.615 mục · 874 mục «Áp dụng»)

| Mã | Khoảng trống | Tổng | Phạm vi ƯU TIÊN (mục «Áp dụng» / chủ đề có «Áp dụng») |
|---|---|---|---|
| K02 | Nghiên cứu gốc / tổng quan hệ thống chưa có trường thẩm định có cấu trúc (`rob`/`critical_appraisal`) | 1.837 (tổng hợp 918 · RCT 655 · quan sát 263 · chẩn đoán 1) | **117** mục «Áp dụng» (RCT 56 · tổng hợp 47 · quan sát 14) |
| K03 | «Áp dụng» chưa khai mức thẩm định (`appraisalCompleteness`) | 242 | 242 (91 trùng với K02 ưu tiên ⇒ hợp K02∪K03 = **268** mục) |
| K05 | Chủ đề chưa có khối GRADE EtD | 27 | **16** chủ đề có mục «Áp dụng» |
| K10 | «Áp dụng» từ nghiên cứu chưa có hiệu số | 32 | 32 |
| K11 | «Áp dụng» chỉ có hiệu số tương đối (RR/OR/HR/SMD) | 88 | 88 |
| K15 | «Áp dụng» từ khuyến cáo/nhãn chưa kèm hiệu số của chứng cứ nền | 692 (guideline 544 · nhãn/cơ quan quản lý 148) | thí điểm 1 chủ đề |
| K01 | Thiết kế ngoài bảng họ của cổng | 44 (tường thuật 33 · khác 8 · kinh tế 2 · chẩn đoán 1) | **11** (tường thuật là ĐÚNG tên — chỉ là cổng chưa có họ cho nó) |

*Phép đo ưu tiên quét cả dashboard «công cụ hỗ trợ» mà exporter loại (118 so với 117 chủ đề) — sai số ±1 ở cột ưu tiên.*

## 3. Lựa chọn

| Mã | Lựa chọn | Phạm vi | Ước tính (Sonnet 5.5, 2 / 10 USD mỗi triệu token vào/ra) |
|---|---|---|---|
| **T** | **Thí điểm đo giá thật**: EtD cho 1 chủ đề (K05) + thẩm định 10 mục «Áp dụng» (K02∪K03) + quy hiệu số tuyệt đối 5 mục (K11) | 1 chủ đề · 15 mục | ≈ 1–2 USD |
| **U** | Phạm vi ưu tiên: K02∪K03 268 mục · K05 16 chủ đề · K10 32 · K11 88 · K01 11 | ≈ 400 mục + 16 chủ đề | ≈ 26–48 USD (Batch API ≈ một nửa) |
| **V** | U + K15 (692) + K02 ngoài «Áp dụng» (1.720) | ≈ 2.800 mục | ≈ 150–290 USD |
| **H** | Hoãn — giữ trang đo, lấp dần trong các lượt cập nhật nối tiếp tháng (đã có trong skill `cap-nhat-chung-cu-y-khoa`) | 0 | 0 |
| **K** | Không lấp các khoảng trống này | 0 | 0 |

Giả định token mỗi đơn vị (CHƯA đo): thẩm định một mục từ toàn văn 20–40 nghìn token vào, 1,5–3 nghìn ra ⇒ 0,06–0,11 USD;
quy hiệu số tuyệt đối có nguy cơ nền CÓ NGUỒN 0,03–0,08 USD; EtD một chủ đề 0,30–0,50 USD (ngang sàn đo thật của phản biện
máy 02/12/2026: 0,33–0,46 USD/việc); K15 tính như K11; K01 ≈ 0,02 USD/mục. Cộng: U = 268×(0,06–0,11) + 16×(0,30–0,50) + 32×(0,06–0,11) + 88×(0,03–0,08) + 11×0,02 ≈ 26–48 USD; V cộng thêm 692×(0,03–0,08) + 1.720×(0,06–0,11) ≈ 150–290 USD. Chưa tính lượt thẩm tra độc lập (Opus) — nếu bật thì cộng thêm khoảng một nửa đến gấp đôi.

## 4. Khuyến nghị của hệ

**T trước** — đo giá thật trên 15 đơn vị, đối chiếu chất lượng bằng `tham-dinh-dau-ra`, rồi mới trình U với con số thật.
Lý do: ước tính ở bảng là suy từ giả định; quyết định chi 26–48 USD nên dựa trên số đo. **Không khuyến nghị V** lúc này: K15 là
mục khuyến cáo/nhãn — giá trị biên thấp hơn và phần lớn sẽ được lấp tự nhiên khi guideline nguồn được cập nhật nối tiếp.

## 5. Hệ quả · đảo ngược · hạn

- **Hệ quả nếu duyệt:** mục «Áp dụng» có thẩm định có cấu trúc (đúng công cụ theo thiết kế: RoB 2 · ROBINS-I V2/ROBINS-E ·
  QUADAS-3 · AMSTAR-2), hiệu số tuyệt đối cho người bệnh, khối EtD — khâu ②③⑤ của dòng chảy giảm khoảng trống. Mọi kết quả đi
  qua dây chuyền chuẩn (dashboard nối tiếp → cổng `verify_dashboard.py` → bộ năm); KHÔNG đổi `decision`, KHÔNG nâng `gradeLevel`.
- **Hệ quả nếu hoãn:** trang vẫn đo và hiện khoảng trống; không có rủi ro an toàn mới (các mục đã qua cổng hiện hành).
- **Đảo ngược:** mọi thay đổi dashboard đi qua bản nối tiếp có ngày (bản cũ giữ nguyên) — đảo ngược bằng cách giữ bản trước.
  Token đã chi thì không hoàn.
- **Hạn:** không có hạn cứng.

## 6. Lệnh ghi (máy chạy SAU KHI bác sĩ duyệt trong chat, kèm trần — ví dụ «duyệt thí điểm T, tối đa 2 USD»)

- Đường trong phiên (một agent một lúc, §0.6): `tham-dinh-phe-binh` / `tham-dinh-grade-nnt` cho mục, `huong-dan-lam-sang`
  cho EtD, rồi skill `cap-nhat-chung-cu-y-khoa` sinh bản nối tiếp → `python3 tools/xuat_goi_cap_nhat.py <dashboard> --online`.
- Đường Claude API (có trần, ghi sổ chi): `python3 tools/api_khi_can.py --chay --duyet "<nguyên văn lời duyệt>"` — trần trong
  lời duyệt là trần CỨNG, không chi vượt.

Cần bác sĩ kiểm chứng.
