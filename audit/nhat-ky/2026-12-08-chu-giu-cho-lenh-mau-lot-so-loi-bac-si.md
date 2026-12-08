# 08/12/2026 — Chữ giữ chỗ của lệnh mẫu lọt vào sổ «bác sĩ đã đọc trực tiếp»

**Chuyện gì đã xảy ra.** Bài 40905426 (AUA 2025, J Urol) có điều khoản cấm đưa vào công cụ AI. Phiên Claude báo cáo rằng bác sĩ
cần tự đọc bài, kèm lệnh mẫu `python3 tools/doc_toan_van_co_nguoi.py --bac-si-da-doc 40905426 --ghi-chu "<kết luận của bác sĩ>" --ghi`.
Lệnh này được in trong khối `bash` một dòng, nên app gắn nút Run. Bác sĩ bấm chạy nguyên văn.

Hệ quả: `toan_van_oa/trinh_duyet/bac-si-da-doc.jsonl` ghi `"ghi_chu": "<kết luận của bác sĩ>"`. Thẻ của bài này thành «BÁC SĨ ĐÃ ĐỌC
TRỰC TIẾP» và được tính là ĐÃ PHỦ (`TRANG_THAI_DA_PHU`), dù chưa có kết luận nào của bác sĩ.

**Nguyên nhân gốc (hai lớp).**
1. Phiên Claude đặt lệnh còn chữ giữ chỗ vào khối một dòng có nút Run. Lệnh mẫu thành lệnh chạy được.
2. `kiem_ghi_chu_bac_si` chỉ kiểm độ dài (5–300 ký tự) và PII. Chính chuỗi mẫu trong docstring/hướng dẫn của công cụ dài 21 ký tự
   nên lọt qua. Cùng lỗ hổng có ở `--ly-do` của `--khong-truy-cap` (bước kế của `lan_chrome.py` in `--ly-do "…"`) và `--can-cu`
   của `--ghi-uy-quyen`.

**Cách vá (`tools/doc_toan_van_co_nguoi.py`).**
- Thêm `la_chu_giu_cho()` để nhận diện: cả chuỗi là `<…>`; ngoặc nhọn mở đầu bằng chữ và chứa nhiều từ; `…`/`...` đứng một mình;
  nhãn `[CẦN …]`.
- Chặn ở cả ba lối ghi lời bác sĩ: `--ghi-chu`, `--ly-do`, `--can-cu`.
- Ở cả ba chỗ đọc sổ, dòng giữ chỗ bị bỏ qua. Dòng đó không được tính và không ghi đè dòng thật có trước nó. Dòng sự cố vẫn nằm
  trong sổ làm vết, không bị xoá tay (sổ là của bác sĩ).

**Đo trên sổ thật (08/12/2026).** Bản đầu của luật bắt mọi `<chữ…>` và nhận nhầm 2 lý do thật trong `khong-truy-cap.jsonl`
(`/html/<doi>` và `<article> chứa «Get Access»`, của 04/11 và 07/11). Luật đã được siết thành «cả chuỗi» hoặc «nhiều từ trong ngoặc».
Đo lại:
- `_khong_truy_cap` đọc được 424 dòng, bằng mã gốc.
- `_bac_si_da_doc` không còn tính 40905426.

**Kiểm hồi quy.** `tools/test_ghi_chu_giu_cho_20261208.py` (ngoại tuyến):
- Nhận diện và chống nhận nhầm, gồm 2 câu thật ở trên và toán tử quanh số.
- Từ chối ở cả ba lối ghi.
- Lối đọc bỏ dòng giữ chỗ mà giữ dòng thật.

Đột biến:
- Tắt bộ nhận diện ⇒ 12 test đỏ.
- Bỏ chặn ở lối đọc sổ «bác sĩ đã đọc» ⇒ đúng test lối đọc đỏ.
- Phục hồi ⇒ xanh.

**Luật cho phiên Claude.** Lệnh còn chữ giữ chỗ (`<…>`, `…`) KHÔNG đặt trong khối `bash` một dòng (nút Run sẽ chạy nguyên văn). Có
hai cách đúng: in dạng văn xuôi có chỗ trống rõ ràng, hoặc chỉ in lệnh khi đã có giá trị thật.
