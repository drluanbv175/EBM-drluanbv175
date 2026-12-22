# 22/12/2026 — Đặc tả phân tích G6 của BTM lệch SAP mà mọi chốt đồng bộ vẫn im

**Lời bác sĩ (22/12/2026).** «đặc tả BTM lệch kế hoạch phân tích vấn đề này hay xảy ra mặc dù đã xây dựng và báo cáo tất
cả vấn đề phải đồng bộ xuyên cổng.Giải quyết đừng để các vấn đề đã sửa lại bị lặp đi lặp lại»

**Hiện tượng.** Diễn tập G6 trên bộ biến thật cho thấy `G6_DAC_TA_SAP.json` của BTM khác SAP ở tám chỗ: đọc 6/100 ô
creatinin và 4/60 ô UACR, thiếu cụm bác sĩ, thiếu quy tắc ít cụm và người thiếu mã cụm, thiếu biến phụ trợ của mô hình gán.
Trong khi đó `nhat_quan_xuyen_cong` không báo lệch.

**Nguyên nhân gốc.**

| Mã | Nguyên nhân |
|---|---|
| R1 | Khoá chết: SAP sửa ngày 19/12 nhưng `hop_dong_sap.py ghi` từ chối lập lại hợp đồng vì đề tài chưa có sổ cái |
| R2 | Hợp đồng cũ ⇒ hai phép so đặc tả với SAP bị BỎ QUA âm thầm, không báo «chưa đo được» |
| R3 | Không chốt nào chấm hồ sơ đề tài thật lúc commit hoặc trong CI |
| R4 | `sha256_sap` trong đặc tả được «neo lại» bằng tay, không ghi phân tích nào đã được đọc lại |
| R5 | Bộ biến G3 lên biểu mẫu lặp ngày 13/12, đặc tả giữ danh sách ô cũ |
| R6 | Không phép kiểm nào so cụm, quy tắc ít cụm, biến phụ trợ gán giữa đặc tả và SAP §5–§6 |

**Vá (repo y khoa).**

| Chốt | Việc nó làm |
|---|---|
| `tools/neo_xuyen_cong.py` + tệp `G6_NEO_XUYEN_CONG_<mã>.json` | Mỗi phân tích gắn băm của đúng câu SAP và đúng định nghĩa biến đã soát; SAP hay biến đổi ⇒ đỏ đúng mục |
| `chay_sap_g6.kiem_dac_ta` | Thêm phép so số ô biểu mẫu lặp, cụm, biến phụ trợ gán; hợp đồng không đọc được ⇒ lỗi, không bỏ qua |
| `hop_dong_sap.py ghi` | Lập lại được khi chứng minh SAP chưa có chữ ký; đã ký thì vẫn từ chối |
| Pre-commit `neo_xuyen_cong.py kiem --staged` | Chặn commit làm lệch đề tài thật |
| Test đề tài thật trong CI | Chấm chính hồ sơ C1a và BTM, không chỉ đồ gá |

**Kiểm.** 54 đột biến đều bị bắt. Lượt đầu có hai đột biến sống sót vì test chỉ gọi hàm phụ, không đi qua cổng; đã thêm test
đi qua `kiem_dac_ta` và G6-AUTO-04. Sau khi sửa đặc tả, `neo_xuyen_cong.py kiem --tat-ca` trả mã 0 cho cả hai đề tài.

**Bài học.**
- Phép so bị bỏ qua phải in ⚪ hoặc đỏ. Im lặng được người đọc hiểu là «khớp».
- Đồng bộ phải có dấu máy ghi «mục nào đã đọc lại với phiên bản nào». Sửa tay một mã băm chung không chứng minh điều đó.
- Test gọi thẳng hàm phụ không chứng minh hàm đó được nối vào cổng.
