# LỊCH CHẠY HỢP NHẤT (bác sĩ duyệt Q2+Q3, 15/08/2026)

## Cơ chế THẬT (đã đo, không phải kỳ vọng)
| Kênh | Trạng thái đo được | Vai trò sau hợp nhất |
|---|---|---|
| launchd weekly/monthly | `runs = 0` — chưa từng nổ (máy không thức đúng giờ) | GIỮ như dự phòng; kích hoạt thật qua tu_khoi_dong |
| Hook `SessionStart` (7 chốt) | chạy MỖI phiên: 47 bài học + canary 10 ca · dong_bo_skill · độ tươi · nguồn thật · kho plugin · tu_khoi_dong · tu_sua_chua | XƯƠNG SỐNG tự động |
| `tu_khoi_dong --phong` | phóng script chủ sở hữu khi QUÁ HẠN lúc mở phiên | bộ kích lịch không-cần-máy-thức |

## Nhịp đã duyệt (Q3)
| Việc | Nhịp | Chủ sở hữu (allowlist tu_khoi_dong) | Đầu ra |
|---|---|---|---|
| Giám sát an toàn thuốc | TUẦN (hạn 10ng) | `weekly_safety.sh` | log + watermark + Antifacts |
| Cập nhật guideline | THÁNG (hạn 35ng) | `monthly_update.sh` | log + watermark |
| Quét chứng cứ BỊ VƯỢT QUA toàn kho | **QUÝ (hạn 92ng) — MỚI** | `quarterly_superseded.sh` | `derivatives/CHUNG-CU-VUOT-QUA_*.txt` + alerts |
| Rút bài toàn sổ | THÁNG (hạn 30ng có sẵn trong sổ xác minh) | `so_xac_minh_nguon --quet` | sổ + alerts |
| Đo độ trễ | MỖI lượt quét (tự động trong báo cáo) | `surveillance_scan` | khối `do_tre` |
| ~~Kiểm rút bài 32 thang điểm verified~~ — **ĐÃ BỎ 13/11/2026** (bác sĩ: «Kiểm rút bài 32 thang điểm lâm sàng đã không còn ý nghĩa») | — | tác vụ `kiem-thang-diem-quy` đã xoá; công cụ `medical-ebm-automation/tools/kiem_do_tuoi_thang_diem.py` giữ để chạy tay | — |

## 6 tác vụ claude.ai web — ĐÃ XOÁ HẾT (13/09/2026)
Bảng dưới đây là TRẠNG THÁI LỊCH SỬ (Q2, 15/08/2026) — giữ lại để biết vì sao từng có 6 tác
vụ này và tại sao bị xoá, KHÔNG phải mô tả hiện trạng.

| Tác vụ web (đã xoá) | Từng trùng vai với | Lý do xoá |
|---|---|---|
| Updateebm | `goi-duyet-tuan-ebm` (tuần, ra thẻ CANDIDATE) | Trùng lặp thu thập — vi phạm nguyên tắc owner duy nhất |
| Guideline | `giam-sat-acc-aha-quy` (quý) + `kiem-tra-hoan-thien-he-thong-thang` (tháng) | Trùng lặp thu thập |
| Updatethuoc | `thu-thap-tuan-an-toan-thuoc` (tuần, chạy `weekly_safety.sh`) | Trùng lặp 100% |
| Thangdiemls | Không trùng — mảng RAG 32 thang điểm không có tác vụ thật nào khác phủ | Bác sĩ chủ động xoá dù không trùng — để lại khoảng trống giám sát mảng thang điểm. **ĐÃ ĐÓNG 13/09/2026:** khoảng trống này khác bản chất với Thangdiemls cũ (đó là tổng hợp RAG/nội dung mới; đây là kiểm RÚT BÀI của nguồn đã có) — xem tác vụ `kiem-thang-diem-quy` ở bảng "Nhịp đã duyệt" phía trên. |
| Tonghopcapnhat | Có thể trùng phần tổng hợp tuần của `goi-duyet-tuan-ebm` | Bác sĩ tự xác nhận trùng, xoá |
| Ebmdakhoa | Không trùng — lựa chọn cá nhân (bản tin đa khoa) | Bác sĩ không còn đọc |

**Trạng thái hiện hành:** tự động hoá chạy DUY NHẤT qua các `scheduled-tasks` nội bộ — danh sách
kỳ vọng ở `sync/lich-nen-ky-vong.json` (nguồn git `sync/scheduled-tasks/`). 13/11/2026 bác sĩ: gộp nhịp tháng
thành MỘT tác vụ `cap-nhat-thang-ebm` — gồm cả bộ thu thập an toàn thuốc (`weekly_safety.sh`, trước là tác vụ tuần
`thu-thap-tuan-an-toan-thuoc`), gói duyệt chứng cứ (quy trình `sync/scheduled-tasks/goi-duyet-tuan-ebm/SKILL.md`, trước là
tác vụ tuần) và phiếu theo thư mục EndNote — và BỎ hai tác vụ giám sát guideline `giam-sat-acc-aha-quy` (quý) ·
`giam-sat-9-tram-web-hoi-tuan` (tuần) — xem
`mcp__scheduled-tasks__list_scheduled_tasks` để đối chiếu trạng thái thật bất kỳ lúc nào.
22/12/2026 bác sĩ đưa lại nhịp TUẦN cho an toàn thuốc và gói duyệt: một tác vụ `goi-duyet-tuan-ebm` (thứ Hai 18:30) chạy
`weekly_safety.sh` rồi dựng gói; tác vụ tháng chỉ dựng gói khi tuần đó chưa có. `thu-thap-tuan-an-toan-thuoc` không tạo lại.
28/12/2026 bác sĩ thêm tác vụ tuần cho hệ nghiên cứu: `bao-tri-va-loi-he-nghien-cuu-tuan` (thứ Ba 18:30) kiểm rồi vá lỗi máy, tối đa ba lỗi mỗi lượt; tác vụ
tháng `kiem-tra-hoan-thien-he-thong-thang` giữ nguyên để kiểm chéo.
Không còn tác vụ nào ở tầng claude.ai web song song với tầng này — nguyên tắc "web = người
tiêu thụ ứng viên, KHÔNG là bộ thu thập thứ hai" nay đơn giản là không còn tầng web nào để áp
dụng nguyên tắc đó nữa.
